"""Risk metrics: terminal, path-based and sponsor-cost, plus Monte Carlo error."""
from __future__ import annotations

import numpy as np

TERMINAL = ["p5", "p50", "mean", "es5", "p_below_80"]
PATH = ["p_min_below_80", "p_min_below_90", "p_min_below_100", "p5_min", "years_under_100"]
COST = ["pv_rc_mean", "pv_rc_p95", "index_cut_years"]
ALL = TERMINAL + PATH + COST
# metrics where a HIGHER value is worse for the fund (the gap is scenario minus reference)
HIGHER_IS_WORSE = {"p_below_80", "p_min_below_80", "p_min_below_90", "p_min_below_100",
                   "years_under_100", "pv_rc_mean", "pv_rc_p95", "index_cut_years"}


def es(x, p=5):
    q = np.percentile(x, p)
    return float(x[x <= q].mean())


def summarise(out: dict) -> dict:
    f, mn = out["fr_T"], out["fr_min"]
    return {
        "p5": 100 * np.percentile(f, 5), "p50": 100 * np.median(f), "mean": 100 * f.mean(),
        "es5": 100 * es(f), "p_below_80": 100 * (f < 0.8).mean(),
        "p_min_below_80": 100 * (mn < 0.8).mean(), "p_min_below_90": 100 * (mn < 0.9).mean(),
        "p_min_below_100": 100 * (mn < 1.0).mean(), "p5_min": 100 * np.percentile(mn, 5),
        "years_under_100": float(out["years_under_100"].mean()),
        "pv_rc_mean": 100 * out["pv_rc"].mean(), "pv_rc_p95": 100 * np.percentile(out["pv_rc"], 95),
        "index_cut_years": float(out["cuts"].mean()),
    }


def gap(ref: dict, scen: dict) -> dict:
    """Climate gap, signed so that POSITIVE = climate makes the fund worse off."""
    return {k: (scen[k] - ref[k]) if k in HIGHER_IS_WORSE else (ref[k] - scen[k]) for k in ref}


def seed_stats(rows: list[dict]) -> dict:
    """Mean, sd and Monte Carlo standard error across seeds, per metric."""
    keys = rows[0].keys()
    a = {k: np.array([r[k] for r in rows]) for k in keys}
    n = len(rows)
    return {k: {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if n > 1 else 0.0,
                "se": float(v.std(ddof=1) / np.sqrt(n)) if n > 1 else 0.0,
                "min": float(v.min()), "max": float(v.max())} for k, v in a.items()}


def bootstrap_se(ref_T, scen_T, B=500, seed=0):
    """Within-seed bootstrap s.e. of the p5 level and the paired p5 gap (paths resampled jointly)."""
    rng = np.random.default_rng(seed)
    n = len(ref_T)
    lv, gp = [], []
    for _ in range(B):
        i = rng.integers(0, n, n)
        a, b = np.percentile(ref_T[i], 5), np.percentile(scen_T[i], 5)
        lv.append(a)
        gp.append(a - b)
    return 100 * float(np.std(lv, ddof=1)), 100 * float(np.std(gp, ddof=1))
