"""Experiments reported in the paper. Every number in the paper is produced here."""
from __future__ import annotations

import itertools
import math

import numpy as np

from . import climate, data, metrics
from .config import CHANNEL_GROUPS, Config, default_config, india_config
from .esg import TermStructure
from .liabilities import Plan
from .model import Draws, simulate
from .stress import instantaneous

HEADLINE_SCENARIOS = ["NZ2050", "B2C", "DT", "NDC", "CP"]


def _ref_key(cfg: Config):
    return repr((cfg.market, cfg.fund, cfg.sim))


def run_set(specs, n_seeds: int, seed0: int = 1042, log=print) -> dict:
    """specs: list of (label, cfg, ScenarioInputs). Same draws for every spec within a seed."""
    rows = {lab: {"scen": [], "gap": [], "ref": []} for lab, _, _ in specs}
    for s in range(n_seeds):
        refs, tools = {}, {}
        for lab, cfg, inp in specs:
            k = _ref_key(cfg)
            if k not in tools:
                K = cfg.sim.max_maturity
                ts, plan = TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K)
                dr = Draws.generate(cfg, seed0 + s)
                tools[k] = (ts, plan, dr)
                refs[k] = metrics.summarise(simulate(cfg, climate.build(cfg, None), dr, ts, plan, keep_paths=False))
            ts, plan, dr = tools[k]
            sm = metrics.summarise(simulate(cfg, climate.build(cfg, inp), dr, ts, plan, keep_paths=False))
            rows[lab]["scen"].append(sm)
            rows[lab]["ref"].append(refs[k])
            rows[lab]["gap"].append(metrics.gap(refs[k], sm))
        log(f"    seed {s + 1}/{n_seeds} done")
    return {lab: {part: metrics.seed_stats(v) for part, v in d.items()} for lab, d in rows.items()}


# ── 1. Headline: three IAMs x five scenarios ────────────────────────────────
def headline(cfg=None, n_seeds=20, region="World", scenarios=HEADLINE_SCENARIOS, log=print):
    cfg = cfg or default_config()
    specs = [(f"{m}|{s}", cfg, data.load(m, s, region)) for m in data.available(region) for s in scenarios]
    return run_set(specs, n_seeds, log=log)


# ── 2. Damage-function and climate-sensitivity ensemble ─────────────────────
def damage_ensemble(cfg=None, n_seeds=10, model="MESSAGE", scenarios=("NZ2050", "DT", "CP"), log=print):
    cfg = cfg or default_config()
    specs = []
    for s in scenarios:
        inp = data.load(model, s)
        for fn in ["zero", "dice2023", "howard_sterner", "bilal_kanzig"]:
            specs.append((f"{s}|{fn}|p50", cfg.copy(physical__damage_fn=fn), inp))
        for p in ["5.0", "95.0"]:
            specs.append((f"{s}|howard_sterner|p{p[:-2]}", cfg.copy(physical__gsat_pctl=p), inp))
    return run_set(specs, n_seeds, log=log)


# ── 3. Shapley decomposition over channel groups ────────────────────────────
def shapley(cfg=None, model="MESSAGE", scenario="DT", n_seeds=4, n_paths=5000,
            metric_keys=("p5", "pv_rc_mean", "p_min_below_90"), log=print):
    cfg = (cfg or default_config()).copy(sim__n_paths=n_paths)
    inp = data.load(model, scenario)
    groups = list(CHANNEL_GROUPS)
    subsets = list(itertools.product([0, 1], repeat=len(groups)))
    vals = {sub: {k: 0.0 for k in metric_keys} for sub in subsets}
    for s in range(n_seeds):
        K = cfg.sim.max_maturity
        ts, plan = TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K)
        dr = Draws.generate(cfg, 1042 + s)
        ref = metrics.summarise(simulate(cfg, climate.build(cfg, None), dr, ts, plan, keep_paths=False))
        for sub in subsets:
            chans = frozenset().union(*[CHANNEL_GROUPS[g] for g, on in zip(groups, sub) if on])
            c = cfg.copy(channels=chans)
            g = metrics.gap(ref, metrics.summarise(simulate(c, climate.build(c, inp), dr, ts, plan, keep_paths=False)))
            for k in metric_keys:
                vals[sub][k] += g[k] / n_seeds
        log(f"    shapley seed {s + 1}/{n_seeds}")
    n = len(groups)
    phi = {g: {k: 0.0 for k in metric_keys} for g in groups}
    for i, g in enumerate(groups):
        for sub in subsets:
            if sub[i]:
                continue
            with_i = sub[:i] + (1,) + sub[i + 1:]
            s_ = sum(sub)
            w = math.factorial(s_) * math.factorial(n - s_ - 1) / math.factorial(n)
            for k in metric_keys:
                phi[g][k] += w * (vals[with_i][k] - vals[sub][k])
    total = vals[tuple([1] * n)]
    # two sequential orders, to show how much a one-at-a-time decomposition depends on order
    seq = {}
    for name, order in {"forward": list(range(n)), "reverse": list(range(n))[::-1]}.items():
        cur, prev, out = [0] * n, vals[tuple([0] * n)], {}
        for i in order:
            cur[i] = 1
            v = vals[tuple(cur)]
            out[groups[i]] = {k: v[k] - prev[k] for k in metric_keys}
            prev = v
        seq[name] = out
    return {"shapley": phi, "total": total, "sequential": seq, "model": model, "scenario": scenario}


# ── 4. One-at-a-time sensitivity over documented ranges ─────────────────────
OAT = [  # (label, cfg key, low, high)
    ("Shareholder incidence theta_E", "transition__theta_E", 0.10, 0.60),
    ("Profit share of GDP", "transition__profit_share", 0.15, 0.08),
    ("Share already priced", "transition__prior_priced", 0.50, 0.0),
    ("Credit beta", "transition__credit_beta", 0.01, 0.30),
    ("Post-jump vol kick", "transition__vol_kick", 0.0, 5.0),
    ("1/IES (Ramsey)", "transition__ies_inv", 0.5, 2.0),
    ("Carbon-cost inflation pass-through", "transition__infl_passthrough", 0.0, 1.5),
    ("Recognition half-width (years)", "transition__recog_halfwidth", 0, 2),
    ("Damage function", "physical__damage_fn", "dice2023", "bilal_kanzig"),
    ("GSAT percentile", "physical__gsat_pctl", "5.0", "95.0"),
    ("Acute frequency", "physical__acute_lambda0", 0.25, 1.0),
    ("Acute severity", "physical__acute_median", 0.0015, 0.006),
    ("Heat mortality per K", "physical__heat_mort_per_K", 0.04, 0.0),
    ("Fossil share of equity", "fund__fossil_share", 0.03, 0.10),
    ("Profit elasticity to GDP loss", "transition__eps_gdp_profit", 0.5, 1.5),
    ("Rate channel (categorical)", "transition__rate_channel", "fixed_chi", "zero"),
]


def oat(cfg=None, model="MESSAGE", scenario="DT", n_seeds=5, log=print):
    cfg = cfg or default_config()
    inp = data.load(model, scenario)
    specs = [("central", cfg, inp)]
    for lab, key, lo, hi in OAT:
        specs += [(f"{lab}|low", cfg.copy(**{key: lo}), inp), (f"{lab}|high", cfg.copy(**{key: hi}), inp)]
    return run_set(specs, n_seeds, log=log)


# ── 5. Global sensitivity: Latin hypercube + standardised rank regression ───
LHS = {  # key: (low, high)
    "transition__theta_E": (0.1, 0.6), "transition__profit_share": (0.08, 0.15),
    "transition__prior_priced": (0.0, 0.5), "transition__credit_beta": (0.01, 0.3),
    "transition__vol_kick": (0.0, 5.0), "transition__ies_inv": (0.5, 2.0),
    "transition__infl_passthrough": (0.0, 1.5), "physical__acute_lambda0": (0.25, 1.0),
    "physical__acute_median": (0.0015, 0.006), "physical__heat_mort_per_K": (0.0, 0.04),
    "fund__fossil_share": (0.03, 0.10), "transition__eps_gdp_profit": (0.5, 1.5),
    "physical__dmg_coef": (0.0, 1.0),  # 0 = DICE-2023 ... 1 = Bilal-Kanzig, mapped below
}


def lhs(cfg=None, model="MESSAGE", scenario="DT", n_draws=120, n_paths=4000, n_seeds=2, seed=7, log=print):
    from scipy.stats import qmc, rankdata
    cfg = (cfg or default_config()).copy(sim__n_paths=n_paths)
    inp = data.load(model, scenario)
    keys = list(LHS)
    X = qmc.LatinHypercube(d=len(keys), seed=seed).random(n_draws)
    lo = np.array([LHS[k][0] for k in keys]); hi = np.array([LHS[k][1] for k in keys])
    P = lo + X * (hi - lo)
    fns = ["dice2023", "howard_sterner", "bilal_kanzig"]
    Y = {"p5": np.zeros(n_draws), "pv_rc_mean": np.zeros(n_draws)}
    for s in range(n_seeds):
        K = cfg.sim.max_maturity
        ts, plan = TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K)
        dr = Draws.generate(cfg, 2042 + s)
        ref = metrics.summarise(simulate(cfg, climate.build(cfg, None), dr, ts, plan, keep_paths=False))
        for i in range(n_draws):
            kw = {k: P[i, j] for j, k in enumerate(keys) if k != "physical__dmg_coef"}
            kw["physical__damage_fn"] = fns[min(int(P[i, keys.index("physical__dmg_coef")] * 3), 2)]
            c = cfg.copy(**kw)
            g = metrics.gap(ref, metrics.summarise(simulate(c, climate.build(c, inp), dr, ts, plan, keep_paths=False)))
            for k in Y:
                Y[k][i] += g[k] / n_seeds
        log(f"    lhs seed {s + 1}/{n_seeds}")
    R = np.column_stack([rankdata(P[:, j]) for j in range(len(keys))])
    R = (R - R.mean(0)) / R.std(0)
    out = {}
    for k, y in Y.items():
        ry = rankdata(y); ry = (ry - ry.mean()) / ry.std()
        beta, *_ = np.linalg.lstsq(np.c_[np.ones(n_draws), R], ry, rcond=None)
        pred = np.c_[np.ones(n_draws), R] @ beta
        r2 = 1 - ((ry - pred) ** 2).sum() / (ry ** 2).sum()
        out[k] = {"srrc": dict(zip(keys, map(float, beta[1:]))), "r2_rank": float(r2),
                  "p05": float(np.percentile(y, 5)), "p50": float(np.median(y)), "p95": float(np.percentile(y, 95))}
    return out


# ── 6. Fund design and management actions ───────────────────────────────────
def design(cfg=None, model="MESSAGE", scenarios=("DT", "CP", "NZ2050"), n_seeds=10, log=print):
    cfg = cfg or default_config()
    variants = {
        "central": cfg,
        "conditional indexation": cfg.copy(fund__indexation="conditional"),
        "recovery 7y": cfg.copy(fund__recovery_years=7),
        "recovery 15y": cfg.copy(fund__recovery_years=15),
        "low hedge (IL 10%, nominal 10%, equity 70%)": cfg.copy(fund__w_index_linked=0.10, fund__w_nominal=0.10, fund__w_equity=0.70),
        "high hedge (IL 45%, nominal 15%, equity 30%)": cfg.copy(fund__w_index_linked=0.45, fund__w_nominal=0.15, fund__w_equity=0.30),
        "initial FR 90%": cfg.copy(fund__fr0=0.90),
        "initial FR 110%": cfg.copy(fund__fr0=1.10),
        "no contribution holiday": cfg.copy(fund__surplus_threshold=99.0),
    }
    specs = [(f"{v}|{s}", c, data.load(model, s)) for v, c in variants.items() for s in scenarios]
    return run_set(specs, n_seeds, log=log)


# ── 7. Bridge to paper v1: transition only, fixed chi ───────────────────────
def bridge_v1(cfg=None, model="MESSAGE", n_seeds=10, log=print):
    cfg = cfg or default_config()
    tr_only = cfg.channels - {"chronic", "acute", "mortality", "nature"}
    variants = {
        "v2 full": cfg,
        "transition only, Ramsey r*": cfg.copy(channels=tr_only),
        "transition only, r* unchanged": cfg.copy(channels=tr_only, transition__rate_channel="zero"),
        "transition only, v1 chi=+0.3": cfg.copy(channels=tr_only, transition__rate_channel="fixed_chi"),
    }
    specs = [(f"{v}|{s}", c, data.load(model, s)) for v, c in variants.items() for s in ("B2C", "DT")]
    return run_set(specs, n_seeds, log=log)


# ── 8. India ────────────────────────────────────────────────────────────────
def india(n_seeds=10, log=print):
    base = india_config()
    specs = []
    for m in data.available("India"):
        for s in ("NZ2050", "DT", "NDC", "CP"):
            inp = data.load(m, s, "India")
            specs.append((f"{m}|{s}|ramsey", base, inp))
            if s != "CP" and inp.real_rate_nigem is not None:
                specs.append((f"{m}|{s}|nigem", base.copy(transition__rate_channel="nigem"), inp))
    return run_set(specs, n_seeds, log=log)


# ── 9. Instantaneous (EIOPA-comparable) stress ──────────────────────────────
def instant(cfg=None):
    cfg = cfg or default_config()
    out = {}
    for m in data.available("World"):
        for s in HEADLINE_SCENARIOS:
            cp = climate.build(cfg, data.load(m, s))
            out[f"{m}|{s}|transition"] = instantaneous(cfg, cp, physical_too=False)
            out[f"{m}|{s}|transition+physical"] = instantaneous(cfg, cp, physical_too=True)
    return out


# ── 10. Longer horizon ──────────────────────────────────────────────────────
def long_horizon(cfg=None, model="MESSAGE", n_seeds=5, log=print):
    cfg = (cfg or default_config()).copy(sim__horizon=50)
    specs = [(f"{s}", cfg, data.load(model, s)) for s in ("NZ2050", "DT", "CP")]
    return run_set(specs, n_seeds, log=log)


# ── Data diagnostics written alongside the results ──────────────────────────
def data_table(cfg=None):
    cfg = cfg or default_config()
    rows = {}
    for m in data.available("World"):
        for s in HEADLINE_SCENARIOS:
            inp = data.load(m, s)
            cp = climate.build(cfg, inp)
            i = lambda y: y - 2025
            rows[f"{m}|{s}"] = {
                "gdp_loss_2035_pct": 100 * inp.gdp_loss[i(2035)], "gdp_loss_2050_pct": 100 * inp.gdp_loss[i(2050)],
                "reported_policy_loss_2050_pct": 100 * inp.reported_policy_loss[i(2050)],
                "carbon_burden_2035_pct": 100 * inp.burden[i(2035)],
                "carbon_price_excess_2035": inp.carbon_price_excess[i(2035)],
                "fossil_rel_2050": inp.fossil_rel[i(2050)],
                "gsat_2055": inp.gsat["50.0"][i(2055)], "gsat_2100": inp.gsat["50.0"][i(2100)],
                "damage_2055_pct": 100 * cp.l_phys[i(2055)],
                "dr_star_trans_2035_bp": 1e4 * cp.dr_star_trans[i(2035)],
                "recognition_window": cp.tau_T,
            }
    return rows
