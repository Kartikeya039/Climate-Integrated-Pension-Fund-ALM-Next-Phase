"""Validation of the economic scenario generator and the liability model.

There is no historical record of climate-transition funding outcomes to backtest against, so
validation is done in three layers (as recommended for internal models in insurance):
  1. ESG moments versus long-run historical evidence (this module, `esg_moments`)
  2. liability model versus standard actuarial quantities (`liability_checks`)
  3. instantaneous stress versus the EIOPA (2022) IORP stress test (stress.py)
The targets below are order-of-magnitude benchmarks; their sources are given and should be
re-checked against the latest editions before publication.
"""
from __future__ import annotations

import numpy as np

from .config import Config, default_config
from .esg import TermStructure
from .liabilities import Plan

TARGETS = {  # metric: (low, high, source)
    "equity_real_geo_mean": (0.035, 0.065, "Dimson-Marsh-Staunton (UBS Global Investment Returns Yearbook): world equities ~5% real p.a. since 1900"),
    "equity_vol": (0.14, 0.22, "MSCI ACWI / DMS world index annual volatility ~15-20%"),
    "real_short_mean": (0.00, 0.025, "DMS real bill returns ~1% p.a.; r* estimates 0.5-1.5%"),
    "real_10y_mean": (0.005, 0.030, "US TIPS / UK index-linked 10y real yields 2000-2026 range"),
    "nominal_10y_mean": (0.025, 0.055, "G7 10y government yields, 2000-2026 range"),
    "inflation_mean": (0.015, 0.030, "inflation-targeting regimes, 2% targets"),
    "inflation_sd_annual": (0.008, 0.025, "G7 annual CPI inflation s.d. post-1990"),
    "nominal_bond_real_return": (0.000, 0.035, "DMS world bonds ~2% real p.a."),
}


def esg_moments(cfg: Config | None = None, N=20000, H=30, seed=99) -> dict:
    cfg = cfg or default_config()
    m = cfg.market
    ts = TermStructure(m, cfg.sim.max_maturity)
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(np.asarray(m.corr, float))
    r, core = np.full(N, m.r0), np.full(N, m.pi0)
    eq, rs, y10, n10, inf, bret = [], [], [], [], [], []
    zero = np.zeros((N, 1))
    for t in range(H):
        e = rng.standard_normal((N, 4)) @ L.T
        lr10 = ts.log_real(r, zero, taus=np.array([10]))[:, 0]
        ln10 = lr10 - ts.exp_infl(core, zero, [10])[:, 0] - m.infl_risk_premium * 10
        y10.append(-lr10 / 10); n10.append(-ln10 / 10); rs.append(r.copy())
        eq.append(r + m.erp - 0.5 * m.sigma_e ** 2 + m.sigma_e * e[:, 0])
        r1 = r + m.kappa * (m.r_bar - r) + m.sigma_r * e[:, 1]
        core1 = m.pi_bar + m.phi_pi * (core - m.pi_bar) + m.sigma_pi * e[:, 2]
        lr9 = ts.log_real(r1, zero, taus=np.array([9]))[:, 0]
        ln9 = lr9 - ts.exp_infl(core1, zero, [9])[:, 0] - m.infl_risk_premium * 9
        bret.append(ln9 - ln10 - core1)
        inf.append(core1)
        r, core = r1, core1
    eq, inf = np.array(eq), np.array(inf)
    res = {
        "equity_real_geo_mean": float(eq.mean()), "equity_vol": float(np.exp(eq).std(axis=0).mean()),
        "real_short_mean": float(np.mean(rs)), "real_10y_mean": float(np.mean(y10)),
        "nominal_10y_mean": float(np.mean(n10)), "inflation_mean": float(inf.mean()),
        "inflation_sd_annual": float(inf.std(axis=0).mean()),
        "nominal_bond_real_return": float(np.mean(bret)),
        "p_negative_real_short": float((np.array(rs) < 0).mean()),
    }
    return {k: {"model": v, "target": TARGETS.get(k, (None, None, ""))[:2],
                "ok": (TARGETS[k][0] <= v <= TARGETS[k][1]) if k in TARGETS else None,
                "source": TARGETS.get(k, (None, None, "diagnostic"))[2]} for k, v in res.items()}


def liability_checks(cfg: Config | None = None) -> dict:
    cfg = cfg or default_config()
    K = cfg.sim.max_maturity
    ts, plan = TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K)
    S = plan.survival()
    i65 = cfg.fund.retire_age - cfg.fund.entry_age
    e65 = float(S[i65, 1:].sum())
    ActCF, NCCF, SP = plan.vectors()
    cf = ActCF + plan.n_pens0 * plan.initial_pensions(1)[0] @ SP
    P = np.exp(ts.log_real(np.array([cfg.market.r0]), np.zeros((1, K + 1)))[0, :K])
    k = np.arange(K)
    pv = cf * P
    mac = float((pv * k).sum() / pv.sum())
    eff = float((pv * ts.B[:K]).sum() / pv.sum())        # sensitivity to the short rate
    L = pv.sum()
    act_share = float((ActCF * P).sum() / L)
    nc_rate = float((NCCF * P).sum() / plan.n_active)
    return {"life_expectancy_at_retirement": e65, "macaulay_duration": mac,
            "short_rate_sensitivity_years": eff, "actives_share_of_liability": act_share,
            "normal_cost_pct_payroll": 100 * nc_rate,
            "pensioner_share_of_members": float(plan.n_pens0.sum() / plan.n.sum())}
