# What changed from v1 (SSRN 7688243, ICA 2026 code)

v1 is archived in the original repository (`CI-SALM-ICA2026`). v2 is a rebuild. It is not a patch.

| v1 problem | v2 |
|---|---|
| Closed fund: the terminal funding ratio was the ratio of two compounding indices | Open DB fund with mortality, benefit outgo, normal cost, recovery plan, contribution holiday and optional conditional indexation |
| Durations 14 and 7 applied to short-rate changes | Closed-form term structure prices bonds and liabilities from their cash flows |
| Real rate model with a nominal equity return | All real, with explicit inflation; nominal and index-linked bonds are separate |
| Surprise and turbulence multipliers set differently per scenario | One pricing rule and one turbulence rule for every scenario; recognition date read from the data |
| r* rises with the carbon tax (χ = +0.3) | Ramsey rule: r* falls when growth falls; χ, zero and NiGEM kept as alternatives |
| PPP GDP denominator for MER costs | MER/MER, and every scenario harmonised to Current Policies in 2025 |
| One IAM | GCAM, MESSAGEix and REMIND |
| Nature-loss level calibration applied as a permanent growth drag | Level loss, overlap-adjusted, off by default |
| Fossil sleeve 10%, loss measured against 2025 volumes | 4.5% (MSCI ACWI energy), loss measured against Current Policies volumes |
| No physical risk | Damage-function ensemble on NGFS GSAT paths (the retracted Kotz et al. variables are not used), acute excess events, heat mortality |
| Terminal 5th percentile only | Path minimum, P(ever below 80/90/100%), sponsor recovery-contribution PV |
| Seed-42 tables and an order-dependent decomposition | 20 seeds with standard errors, exact Shapley values, OAT and Latin hypercube |
| `alternative_spec.py`: unpaired random draws, gas omitted | Removed |
| No tests; README claimed it reproduced numbers it did not | 30 tests; `run_all.py` writes every table to `results/` |
| No validation | ESG moments against historical ranges, liability checks, instantaneous stress comparable to EIOPA (2022) |
