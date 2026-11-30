"""Instantaneous stress: the scenario recognised in full at 31 Dec 2025, balance sheet revalued.

This is the like-for-like comparator for the EIOPA (2022) IORP climate stress test, which
applied an instantaneous NGFS-based shock to assets and liabilities and reported the change
in assets (-12.9% all IORPs) and in the DB funding ratio (-2.9pp, common methodology).
"""
from __future__ import annotations

import numpy as np

from .climate import ClimatePaths, equity_factors
from .config import Config
from .esg import TermStructure
from .liabilities import Plan


def instantaneous(cfg: Config, cp: ClimatePaths, physical_too: bool = True) -> dict:
    m, f, tr = cfg.market, cfg.fund, cfg.transition
    K = cfg.sim.max_maturity
    ts, plan = TermStructure(m, K), Plan.build(f, m, K)
    r, core = np.array([m.r0]), np.array([m.pi0])
    ActCF, _, SP = plan.vectors()
    pen = plan.initial_pensions(1)

    def balance(recT, recP):
        Cx = recT * ts.anchor_conv(cp.dr_star_trans, 0) + recP * ts.anchor_conv(cp.dr_star_phys, 0)
        Ix = recT * ts.impulse_cum(cp.infl_trans, 0) + recP * ts.impulse_cum(cp.infl_phys, 0)
        P = np.exp(ts.log_real(r, Cx[None, :]))[0]
        L = P[:K] @ ActCF + (P[:K] @ SP.T * pen[0]) @ plan.n_pens0
        lp = lambda M: np.log(P[M])
        ln = lambda M: lp(M) - ts.exp_infl(core, np.array([[Ix[M]]]), [M])[0, 0] - m.infl_risk_premium * M
        eqf = equity_factors(cp, cfg)
        lev = {k: (post[0] if (recT if w == "T" else recP) else pre[0]) for k, (pre, post, w) in eqf.items()}
        fs = f.fossil_share
        eq = (1 - fs) * np.exp(lev["broad"] + lev["phys"] + lev["nature"]) + fs * np.exp(lev["fossil"] + lev["phys"])
        broad_loss = 1 - np.exp(lev["broad"] + lev["phys"] + lev["nature"])
        cr = np.exp(ln(f.mat_credit)) * (1 - tr.credit_beta * max(broad_loss, 0))
        A = {"equity": f.w_equity * eq, "nominal": f.w_nominal * np.exp(ln(f.mat_nominal)),
             "index_linked": f.w_index_linked * np.exp(lp(f.mat_index_linked)), "credit": f.w_credit * cr}
        return A, L

    A0, L0 = balance(0, 0)
    A1, L1 = balance(1, 1 if physical_too else 0)
    a0, a1 = sum(A0.values()), sum(A1.values())
    fr0 = cfg.fund.fr0
    fr1 = fr0 * (a1 / a0) / (L1 / L0)
    return {"asset_change_pct": 100 * (a1 / a0 - 1),
            "equity_change_pct": 100 * (A1["equity"] / A0["equity"] - 1) if A0["equity"] else 0.0,
            "liability_change_pct": 100 * (L1 / L0 - 1),
            "fr_change_pp": 100 * (fr1 - fr0)}
