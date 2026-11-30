"""Reproduce every number, table and figure in the paper.

    python run_all.py            # full run (about 30-45 minutes on a laptop)
    python run_all.py --quick    # smoke run: fewer seeds and paths (about 3 minutes)

Outputs go to results/ (or results_quick/): results.json, RESULTS.md, *.csv, figures/.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from cisalm import climate, data, experiments as ex, report, validation
from cisalm.config import PARAMETER_SOURCES, default_config
from cisalm.esg import TermStructure
from cisalm.liabilities import Plan
from cisalm.model import Draws, simulate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--data", choices=["ask", "iiasa", "local"], default=None,
                    help="how to obtain NGFS data if missing: ask (default), iiasa (auto-download), "
                         "local (use files imported with `python -m cisalm.download --import`)")
    a = ap.parse_args()
    if a.data:
        import os
        os.environ["CISALM_DATA"] = a.data
    q = a.quick
    out_dir = Path(a.out or ("results_quick" if q else "results"))
    out_dir.mkdir(exist_ok=True)
    cfg = default_config()
    if q:
        cfg = cfg.copy(sim__n_paths=3000)
    S = (lambda full, quick: quick if q else full)
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)
    res = {"config": cfg.as_dict()}

    log("validation"); res["validation_esg"] = validation.esg_moments(cfg)
    res["validation_liabilities"] = validation.liability_checks(cfg)
    log("data diagnostics"); res["data"] = ex.data_table(cfg)
    log("instantaneous stress"); res["instant"] = ex.instant(cfg)
    log("headline"); res["headline"] = ex.headline(cfg, n_seeds=S(20, 3), log=log)
    log("damage ensemble"); res["damage"] = ex.damage_ensemble(cfg, n_seeds=S(10, 2), log=log)
    for sc in ("DT", "CP"):
        log(f"shapley {sc}")
        res[f"shapley_{sc}"] = ex.shapley(cfg, scenario=sc, n_seeds=S(4, 1), n_paths=S(5000, 2000), log=log)
        log(f"oat {sc}"); res[f"oat_{sc}"] = ex.oat(cfg, scenario=sc, n_seeds=S(5, 1), log=log)
    log("lhs"); res["lhs_DT"] = ex.lhs(cfg, n_draws=S(120, 24), n_paths=S(4000, 1500), n_seeds=S(2, 1), log=log)
    log("design"); res["design"] = ex.design(cfg, n_seeds=S(10, 2), log=log)
    log("bridge to v1"); res["bridge_v1"] = ex.bridge_v1(cfg, n_seeds=S(10, 2), log=log)
    log("india"); res["india"] = ex.india(n_seeds=S(10, 2), log=log)
    log("long horizon"); res["long_horizon"] = ex.long_horizon(cfg, n_seeds=S(5, 1), log=log)

    log("fan chart paths")
    K = cfg.sim.max_maturity
    ts, plan = TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K)
    dr = Draws.generate(cfg, 1042)
    fan = {"reference": simulate(cfg, climate.build(cfg, None), dr, ts, plan)["fr"]}
    for s in ("NZ2050", "DT", "CP"):
        fan[s] = simulate(cfg, climate.build(cfg, data.load("MESSAGE", s)), dr, ts, plan)["fr"]

    log("writing outputs")
    (out_dir / "results.json").write_text(json.dumps(res, indent=1, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else float(o)))
    for k in ("headline", "damage", "design", "bridge_v1", "india", "long_horizon", "oat_DT", "oat_CP"):
        report.flat_csv(res[k], out_dir / f"{k}.csv")
    with open(out_dir / "parameter_table.csv", "w", encoding="utf-8") as fh:
        fh.write("parameter,basis,source\n")
        for k, (b, s) in PARAMETER_SOURCES.items():
            fh.write(f"{k},{b},\"{s}\"\n")
    report.figures(res, fan, out_dir / "figures")
    write_markdown(res, out_dir, q)
    log("done")


def write_markdown(res, out_dir, quick):
    md = ["# CI-SALM v2 results", "",
          ("**QUICK RUN: few seeds and paths. Do not quote these numbers.**\n" if quick else ""),
          "All funding-ratio quantities are real, market-consistent and in percent. Gaps are scenario minus the climate-blind "
          "reference on common random numbers; positive = worse for the fund.", ""]
    md.append("## 1. Validation\n\n| ESG moment | Model | Target range | Within? | Source |\n|---|---|---|---|---|")
    for k, v in res["validation_esg"].items():
        t = v["target"]
        md.append(f"| {k} | {v['model']:.4f} | {t[0]}-{t[1]} | {v['ok']} | {v['source']} |")
    md.append("\n| Liability check | Value |\n|---|---|")
    for k, v in res["validation_liabilities"].items():
        md.append(f"| {k} | {v:.3f} |")
    md.append("\n## 2. Scenario inputs (harmonised to 2025, relative to Current Policies)\n")
    cols = list(next(iter(res["data"].values())))
    md.append("| Model / scenario | " + " | ".join(cols) + " |")
    md.append("|" + "---|" * (len(cols) + 1))
    for k, v in res["data"].items():
        md.append(f"| {k} | " + " | ".join(f"{x:.2f}" if isinstance(x, float) else str(x) for x in v.values()) + " |")
    md.append("\n## 3. Instantaneous stress (EIOPA-comparable)\n\nEIOPA (2022): assets -12.9% (all IORPs), DB funding ratio -2.9pp (common methodology).\n")
    md.append("| Model / scenario / channels | Assets % | Equity % | Liabilities % | FR change pp |\n|---|---|---|---|---|")
    for k, v in res["instant"].items():
        md.append(f"| {k} | {v['asset_change_pct']:.2f} | {v['equity_change_pct']:.2f} | {v['liability_change_pct']:.2f} | {v['fr_change_pp']:.2f} |")
    md += ["\n## 4. Headline\n", report.level_table(res["headline"], "Levels, 2055"),
           report.gap_table(res["headline"], "Climate gaps, 2055 and path-based")]
    md += ["## 5. Physical risk: damage-function and climate-sensitivity ensemble\n", report.gap_table(res["damage"], "MESSAGEix, by damage function and GSAT percentile")]
    for sc in ("DT", "CP"):
        md.append(report.shapley_table(res[f"shapley_{sc}"]))
        md.append(report.oat_table(res[f"oat_{sc}"])[0])
    md.append("### Global sensitivity (Latin hypercube, standardised rank regression), Delayed Transition\n")
    for k, v in res["lhs_DT"].items():
        md.append(f"**{k}** gap: 5th-95th percentile over the parameter cube {v['p05']:.2f} to {v['p95']:.2f} (median {v['p50']:.2f}); rank R^2 {v['r2_rank']:.2f}\n")
        md.append("| Parameter | SRRC |\n|---|---|")
        for p, b in sorted(v["srrc"].items(), key=lambda x: -abs(x[1])):
            md.append(f"| {p} | {b:+.2f} |")
        md.append("")
    md += ["## 6. Fund design and management actions\n", report.gap_table(res["design"], "MESSAGEix")]
    md += ["## 7. Bridge to paper v1 (transition only)\n", report.gap_table(res["bridge_v1"], "MESSAGEix")]
    md += ["## 8. India variant\n", report.level_table(res["india"], "Indian DB fund, levels 2055"),
           report.gap_table(res["india"], "Indian DB fund, gaps")]
    md += ["## 9. Longer horizon (2075)\n", report.gap_table(res["long_horizon"], "MESSAGEix, 50-year horizon")]
    (out_dir / "RESULTS.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    main()
