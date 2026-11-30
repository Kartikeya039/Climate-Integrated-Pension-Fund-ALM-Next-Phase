"""Write results tables (CSV + Markdown) and figures from the experiment outputs."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

KEY_METRICS = [("p5", "p5 FR gap (pp)"), ("es5", "ES5 gap (pp)"), ("p50", "Median gap (pp)"),
               ("p_min_below_90", "P(min FR<90%) gap (pp)"), ("pv_rc_mean", "PV recovery contrib. gap (% L0)"),
               ("pv_rc_p95", "P95 PV recovery contrib. gap (% L0)")]


def fmt(s, k, se=True):
    v = s[k]
    return f"{v['mean']:.2f} ({v['se']:.2f})" if se else f"{v['mean']:.2f}"


def gap_table(res: dict, title: str, labels=None) -> str:
    labels = labels or list(res)
    head = "| Run | " + " | ".join(n for _, n in KEY_METRICS) + " |"
    lines = [f"### {title}", "", "Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.", "",
             head, "|" + "---|" * (len(KEY_METRICS) + 1)]
    for lab in labels:
        g = res[lab]["gap"]
        lines.append(f"| {lab} | " + " | ".join(fmt(g, k) for k, _ in KEY_METRICS) + " |")
    return "\n".join(lines) + "\n"


def level_table(res: dict, title: str, labels=None) -> str:
    labels = labels or list(res)
    cols = [("p5", "p5 FR"), ("p50", "Median FR"), ("es5", "ES5"), ("p_min_below_90", "P(min<90%)"),
            ("pv_rc_mean", "E[PV contrib.] %L0")]
    first = res[labels[0]]["ref"]
    lines = [f"### {title}", "", "| Run | " + " | ".join(c for _, c in cols) + " |", "|" + "---|" * (len(cols) + 1),
             "| Climate-blind reference | " + " | ".join(fmt(first, k, False) for k, _ in cols) + " |"]
    for lab in labels:
        s = res[lab]["scen"]
        lines.append(f"| {lab} | " + " | ".join(fmt(s, k, False) for k, _ in cols) + " |")
    return "\n".join(lines) + "\n"


def flat_csv(res: dict, path: Path):
    rows = []
    for lab, d in res.items():
        for part in ("gap", "scen", "ref"):
            for k, v in d[part].items():
                rows.append([lab, part, k, v["mean"], v["sd"], v["se"], v["min"], v["max"]])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["run", "part", "metric", "mean", "sd", "se", "min", "max"])
        w.writerows(rows)


def shapley_table(sh: dict) -> str:
    keys = list(sh["total"])
    lines = [f"### Shapley decomposition, {sh['model']} {sh['scenario']}", "",
             "Exact Shapley values over channel groups (2^7 runs). They sum to the total gap. "
             "Sequential columns show the contribution of the same group when channels are added in "
             "forward or reverse order, i.e. how misleading a one-order decomposition can be.", "",
             "| Channel group | " + " | ".join(f"Shapley {k}" for k in keys) + " | Forward p5 | Reverse p5 |",
             "|" + "---|" * (len(keys) + 3)]
    for g, v in sh["shapley"].items():
        lines.append(f"| {g} | " + " | ".join(f"{v[k]:.2f}" for k in keys)
                     + f" | {sh['sequential']['forward'][g]['p5']:.2f} | {sh['sequential']['reverse'][g]['p5']:.2f} |")
    lines.append("| **Total** | " + " | ".join(f"**{sh['total'][k]:.2f}**" for k in keys) + " | | |")
    return "\n".join(lines) + "\n"


def oat_table(res: dict, metric="p5") -> tuple[str, list]:
    base = res["central"]["gap"][metric]["mean"]
    rows = {}
    for lab, d in res.items():
        if lab == "central":
            continue
        name, side = lab.rsplit("|", 1)
        rows.setdefault(name, {})[side] = d["gap"][metric]["mean"]
    order = sorted(rows, key=lambda n: -abs(rows[n]["high"] - rows[n]["low"]))
    lines = [f"### One-at-a-time sensitivity of the {metric} gap (central {base:.2f})", "",
             "| Parameter | Low | High | Range |", "|---|---|---|---|"]
    for n in order:
        lo, hi = rows[n]["low"], rows[n]["high"]
        lines.append(f"| {n} | {lo:.2f} | {hi:.2f} | {abs(hi - lo):.2f} |")
    return "\n".join(lines) + "\n", [(n, rows[n]["low"], rows[n]["high"]) for n in order], base


def figures(out: dict, fan: dict, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    path.mkdir(parents=True, exist_ok=True)

    # 1. Fan chart
    fig, ax = plt.subplots(figsize=(7, 4))
    yrs = np.arange(2025, 2025 + fan["reference"].shape[1])
    colors = {"reference": "#555555", "DT": "#c0392b", "CP": "#2471a3", "NZ2050": "#1e8449"}
    for lab, fr in fan.items():
        p5, p50 = np.percentile(fr, 5, 0) * 100, np.percentile(fr, 50, 0) * 100
        ax.plot(yrs, p50, color=colors.get(lab, "k"), lw=1.8, label=f"{lab} median")
        ax.plot(yrs, p5, color=colors.get(lab, "k"), lw=1.2, ls="--", label=f"{lab} 5th pct")
    ax.axhline(100, color="k", lw=0.6)
    ax.set_ylabel("Funding ratio (%)"); ax.set_title("Funding ratio paths, MESSAGEix-GLOBIOM, seed 1042")
    ax.legend(fontsize=7, ncol=2); fig.tight_layout(); fig.savefig(path / "fig1_fan.png", dpi=200); plt.close(fig)

    # 2. Headline gaps
    h = out["headline"]
    labs = list(h)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, (k, name) in zip(axes, [("p5", "p5 funding-ratio gap (pp)"), ("pv_rc_mean", "PV recovery contributions gap (% of L0)")]):
        m = [h[l]["gap"][k]["mean"] for l in labs]; e = [1.96 * h[l]["gap"][k]["se"] for l in labs]
        ax.barh(range(len(labs)), m, xerr=e, color="#5d6d7e")
        ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs, fontsize=7); ax.set_xlabel(name)
        ax.axvline(0, color="k", lw=0.6)
    fig.tight_layout(); fig.savefig(path / "fig2_headline.png", dpi=200); plt.close(fig)

    # 3. Shapley
    for key in ("shapley_DT", "shapley_CP"):
        if key not in out:
            continue
        sh = out[key]["shapley"]
        g = list(sh); v = [sh[x]["p5"] for x in g]
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.barh(range(len(g)), v, color=["#c0392b" if x > 0 else "#1e8449" for x in v])
        ax.set_yticks(range(len(g))); ax.set_yticklabels(g, fontsize=7); ax.axvline(0, color="k", lw=0.6)
        ax.set_xlabel("Shapley contribution to p5 gap (pp)"); ax.set_title(key.replace("_", " "))
        fig.tight_layout(); fig.savefig(path / f"fig3_{key}.png", dpi=200); plt.close(fig)

    # 4. Tornado
    if "oat_DT" in out:
        _, rows, base = oat_table(out["oat_DT"])
        fig, ax = plt.subplots(figsize=(7, 5))
        for i, (n, lo, hi) in enumerate(rows[::-1]):
            ax.plot([lo, hi], [i, i], color="#5d6d7e", lw=6)
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=7)
        ax.axvline(base, color="k", lw=0.8); ax.set_xlabel("p5 gap (pp), Delayed Transition")
        fig.tight_layout(); fig.savefig(path / "fig4_tornado.png", dpi=200); plt.close(fig)
