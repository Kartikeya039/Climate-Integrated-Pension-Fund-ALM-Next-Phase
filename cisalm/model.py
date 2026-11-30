"""Simulation engine: one ALM run for one set of climate paths on one set of random draws.

Every scenario, including the climate-blind reference, is run on the SAME draws
(common random numbers), including the draws for recognition dates and acute events.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .climate import ClimatePaths, equity_factors
from .config import Config, START_YEAR
from .esg import TermStructure
from .liabilities import Plan

MAX_ACUTE = 8


@dataclass
class Draws:
    eps: np.ndarray       # (N, H, 4) correlated innovations: equity, rate, inflation, wage
    uT: np.ndarray        # (N,) transition recognition
    uP: np.ndarray        # (N,) physical recognition
    uA: np.ndarray        # (N, H) acute event counts
    zA: np.ndarray        # (N, H, MAX_ACUTE) acute severities

    @classmethod
    def generate(cls, cfg: Config, seed: int) -> "Draws":
        N, H = cfg.sim.n_paths, cfg.sim.horizon
        rng = np.random.default_rng(seed)
        L = np.linalg.cholesky(np.asarray(cfg.market.corr, float))
        eps = rng.standard_normal((N, H, 4)) @ L.T
        return cls(eps, rng.random(N), rng.random(N), rng.random((N, H)),
                   rng.standard_normal((N, H, MAX_ACUTE)))


def _poisson_count(u: np.ndarray, lam: float) -> np.ndarray:
    if lam <= 0:
        return np.zeros_like(u, dtype=int)
    k = np.arange(MAX_ACUTE + 1)
    logpmf = -lam + k * np.log(lam) - np.cumsum(np.r_[0.0, np.log(k[1:])])
    cdf = np.cumsum(np.exp(logpmf))
    return np.minimum(np.searchsorted(cdf, u), MAX_ACUTE)


def _rec_year(u: np.ndarray, window) -> np.ndarray:
    lo, hi = window
    if lo < 0:
        return np.full(len(u), 10 ** 6)
    return lo + np.minimum((u * (hi - lo + 1)).astype(int), hi - lo)


def simulate(cfg: Config, cp: ClimatePaths, draws: Draws, ts: TermStructure | None = None,
             plan: Plan | None = None, keep_paths: bool = True) -> dict:
    m, f, tr, ph = cfg.market, cfg.fund, cfg.transition, cfg.physical
    N, H, K = cfg.sim.n_paths, cfg.sim.horizon, cfg.sim.max_maturity
    ch = cfg.channels
    ts = ts or TermStructure(m, K)
    plan = plan or Plan.build(f, m, K)

    tauT, tauP = _rec_year(draws.uT, cp.tau_T), _rec_year(draws.uP, cp.tau_P)
    eqf = equity_factors(cp, cfg)

    # believed-anchor and believed-inflation terms (precomputed per year)
    CT = np.array([ts.anchor_conv(cp.dr_star_trans, t) for t in range(H + 1)])
    CP_ = np.array([ts.anchor_conv(cp.dr_star_phys, t) for t in range(H + 1)])
    IT = np.array([ts.impulse_cum(cp.infl_trans, t) for t in range(H + 1)])
    IP = np.array([ts.impulse_cum(cp.infl_phys, t) for t in range(H + 1)])

    # liabilities: cash-flow weights, possibly year-specific because of heat mortality
    mort = cp.mort_mult if "mortality" in ch else np.ones(H + 1)
    cache = {}
    def vec(t):
        key = round(float(mort[t]), 6)
        if key not in cache:
            cache[key] = plan.vectors(key)
        return cache[key]
    n_p = plan.pensioner_path(mort, H)
    n_act = plan.n_active

    r = np.full(N, m.r0)
    core = np.full(N, m.pi0)
    W = np.ones(N)
    pen = plan.initial_pensions(N)
    kick = np.zeros(N)
    decay = 0.5 ** (1 / tr.vol_halflife)
    turb = "turbulence" in ch
    lw = cp.l_wage

    def state_terms(t, recT, recP):
        Cx = recT[:, None] * CT[t] + recP[:, None] * CP_[t]
        Ix = recT[:, None] * IT[t] + recP[:, None] * IP[t]
        return Cx, Ix

    def liab(t, r, Cx, W, pen):
        ActCF, NCCF, SP = vec(t)
        P = np.exp(ts.log_real(r, Cx[:, : K + 1]))[:, :K]
        Lact = W * (P @ ActCF)
        ann = P @ SP.T
        Lpen = (ann * pen) @ n_p[t]
        return Lact + Lpen, W * (P @ NCCF)

    def eq_level(t, recT, recP):
        out = {}
        for name, (pre, post, which) in eqf.items():
            rec = recT if which == "T" else recP
            out[name] = np.where(rec, post[t], pre[t])
        return out

    def bond_logp(r, core, Cx, Ix, M):
        lr = ts.log_real(r, Cx[:, [M]], taus=np.array([M]))[:, 0]
        ln = lr - ts.exp_infl(core, Ix[:, [M]], [M])[:, 0] - m.infl_risk_premium * M
        return lr, ln

    fr = np.zeros((N, H + 1))
    rc_all = np.zeros((N, H))
    defl = np.ones(N)
    pv_rc = np.zeros(N)
    cuts = np.zeros(N)
    A = None

    recT = START_YEAR >= tauT
    recP = START_YEAR >= tauP
    for t in range(H + 1):
        Cx, Ix = state_terms(t, recT, recP)
        L, NC = liab(t, r, Cx, W, pen)
        if A is None:
            A = f.fr0 * L
            L0 = L.copy()
        fr[:, t] = A / L
        if t == H:
            break
        B = pen @ n_p[t]
        payroll = W * n_act
        RC = np.clip((L - A) / f.recovery_years, 0, f.contribution_cap * payroll)
        holiday = np.clip((A - f.surplus_threshold * L) / f.recovery_years, 0, NC)
        rc_all[:, t] = RC
        pv_rc += defl * RC
        A = A + NC - holiday + RC - B

        # ── market step t -> t+1 ──
        e = draws.eps[:, t, :]
        yr1 = START_YEAR + t + 1
        recT1, recP1 = yr1 >= tauT, yr1 >= tauP
        anchor = m.r_bar + cp.dr_star_trans[t + 1] + cp.dr_star_phys[t + 1]
        r1 = r + m.kappa * (anchor - r) + m.sigma_r * e[:, 1]
        core1 = m.pi_bar + m.phi_pi * (core - m.pi_bar) + m.sigma_pi * e[:, 2]
        pi1 = core1 + cp.infl_trans[t + 1] + cp.infl_phys[t + 1]
        Cx1, Ix1 = state_terms(t + 1, recT1, recP1)

        # equities
        lv0, lv1 = eq_level(t, recT, recP), eq_level(t + 1, recT1, recP1)
        d = {k: lv1[k] - lv0[k] for k in lv0}
        lam = cp.acute_lambda[t + 1]
        if lam > 0:
            cnt = _poisson_count(draws.uA[:, t], lam)
            sev = np.exp(np.log(ph.acute_median) + ph.acute_sigma * draws.zA[:, t, :])
            mask = np.arange(MAX_ACUTE)[None, :] < cnt[:, None]
            acute = np.log1p(-np.minimum((sev * mask).sum(1) * ph.acute_concentration, 0.5))
        else:
            acute = 0.0
        sig = m.sigma_e * (1 + tr.vol_kick * kick) if turb else m.sigma_e
        base = r + m.erp - 0.5 * sig ** 2 + sig * e[:, 0]
        clim_b = d["broad"] + d["phys"] + d["nature"] + acute
        clim_f = d["fossil"] + d["phys"] + acute
        fs = f.fossil_share
        R_eq = (1 - fs) * np.exp(base + clim_b) + fs * np.exp(base + clim_f) - 1
        eq_clim = np.log((1 - fs) * np.exp(clim_b) + fs * np.exp(clim_f))
        kick = kick * decay + np.maximum(-eq_clim, 0)

        # bonds: buy maturity M at t, value at M-1 at t+1
        def ret_real(M):
            lr0, _ = bond_logp(r, core, Cx, Ix, M)
            lr1, _ = bond_logp(r1, core1, Cx1, Ix1, M - 1)
            return np.exp(lr1 - lr0) - 1

        def ret_nom(M):
            _, ln0 = bond_logp(r, core, Cx, Ix, M)
            _, ln1 = bond_logp(r1, core1, Cx1, Ix1, M - 1)
            return ln1 - ln0 - pi1

        R_il = ret_real(f.mat_index_linked) if f.w_index_linked > 0 else 0.0
        R_nom = np.exp(ret_nom(f.mat_nominal)) - 1 if f.w_nominal > 0 else 0.0
        if f.w_credit > 0:
            closs = tr.credit_beta * np.maximum(-(d["broad"] + d["phys"] + d["nature"]), 0) if "credit" in ch else 0.0
            R_cr = np.exp(ret_nom(f.mat_credit) + m.credit_spread - m.credit_exp_loss) * (1 - closs) - 1
        else:
            R_cr = 0.0
        R = f.w_equity * R_eq + f.w_nominal * R_nom + f.w_index_linked * R_il + f.w_credit * R_cr
        A = A * (1 + R)
        defl = defl * np.exp(-r)

        # wages, pensions
        W = W * np.exp(m.g_w - 0.5 * m.sigma_w ** 2 + m.sigma_w * e[:, 3]) * (1 - lw[t + 1]) / (1 - lw[t])
        if f.indexation == "conditional":
            cut = fr[:, t] < f.cond_index_threshold
            pen = np.where(cut[:, None], pen * np.exp(-np.maximum(pi1, 0))[:, None], pen)
            cuts += cut
        pen = np.concatenate([np.full((N, 1), f.accrual * (f.retire_age - f.entry_age)) * W[:, None],
                              pen[:, :-1]], axis=1)
        r, core, recT, recP = r1, core1, recT1, recP1

    out = {"fr": fr if keep_paths else fr[:, [0, 10, 20, H]], "fr_T": fr[:, -1], "fr_min": fr.min(1),
           "pv_rc": pv_rc / L0, "rc": rc_all.sum(1) / L0, "cuts": cuts,
           "years_under_100": (fr[:, 1:] < 1).sum(1)}
    return out
