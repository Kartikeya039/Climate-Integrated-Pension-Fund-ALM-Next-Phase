# CI-SALM v2: climate risk in a defined-benefit pension fund

A climate-integrated stochastic asset-liability model (ALM) for an open defined-benefit (DB) pension fund. It takes NGFS Phase V scenarios from three integrated assessment models (GCAM, MESSAGEix and REMIND) and runs them through a market-consistent fund model. The model covers:

- transition risk;
- chronic and acute physical risk;
- heat mortality;
- the sponsor's recovery contributions.

Every scenario uses the same random draws as a climate-blind reference run.

Version 2 rebuilds the code behind Singh (2026), SSRN 7688243. See [`docs/CHANGES_FROM_V1.md`](docs/CHANGES_FROM_V1.md) for what changed.

```
pip install -r requirements.txt
python -m pytest -q          # 30 tests, ~15 s (first run downloads the NGFS data from IIASA)
python run_all.py            # every table and figure -> results/ (~70 min; --quick for a 5-min smoke run)
```

The NGFS data are not stored in this repository. On first use you choose how to get them:

- **Automatic:** downloaded from IIASA through `pyam`.
- **Manual:** export them from the Scenario Explorer website and import them with `python -m cisalm.download --import <file>`.

Either way they are checked for completeness and against a fingerprint of the data behind `results/`. See [`data/README.md`](data/README.md).

## The model in one paragraph

The model works in real terms with stochastic inflation. A Vasicek real term structure prices bonds and liabilities from their cash flows. The fund has an open membership with Gompertz–Makeham mortality, and pays benefits funded by normal cost and recovery contributions; there is a contribution holiday when it is in surplus. Each climate channel is a level-loss path relative to NGFS Current Policies, harmonised to 2025. The market prices that path once, at a recognition date read from the data, and the same rule applies to every scenario. The neutral real rate follows the Ramsey rule, so it falls when growth falls. Physical damage comes from an ensemble of damage functions applied to NGFS temperature paths; the retracted Kotz et al. (2024) damages are not used. Acute risk is the extra disaster frequency caused by warming. Full equations are in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## Headline results

All results are for 2025–2055, use 10,000 paths and are averaged over 20 seeds. Standard errors are at most 0.07pp. A positive number means climate leaves the fund worse off than the climate-blind reference.

| Scenario | Fall in the 5th-percentile funding ratio (pp) | Rise in P(funding ratio ever < 90%) (pp) | Extra recovery contributions (PV, % of initial liabilities) |
|---|---|---|---|
| Net Zero 2050 | 0.7 – 2.0 | **9.7 – 11.7** | 0.9 – 1.2 |
| Below 2°C | 1.6 – 2.7 | 7.0 – 10.7 | 0.9 – 1.2 |
| Delayed Transition | **2.8 – 3.0** | 4.3 – 9.5 | 0.8 – 1.6 |
| NDCs | 1.3 – 2.2 | 5.7 – 7.0 | 0.6 – 0.9 |
| Current Policies | 1.4 – 1.8 | 1.5 – 1.8 | 0.3 |

Each range runs across the three IAMs (central Howard–Sterner damage function, median temperature path).

What stands out:

1. **The answer depends on the metric.** The early, orderly transition does the most damage to the *path* of the funding ratio: it most often pushes the fund below 90% at some point. The delayed transition does the most damage to the *tail at 2055*. A terminal-only measure, as used in v1, misses the first effect.
2. **Within a pension horizon, physical risk is small under standard damage functions and large under the upper bound.** For Current Policies, the 5th-percentile gap is 1.0pp under DICE-2023, 1.5pp under Howard–Sterner and 3.8pp under Bilal–Känzig. It grows to 3.1pp at the 95th-percentile temperature path, and keeps growing after 2055 (2.2pp by 2075).
3. **The v1 interest-rate assumption hid about 40% of the transition gap.** With transition channels only, the Delayed Transition gap is 1.4pp under v1's χ = +0.3, 2.3pp with r* unchanged and 2.4pp with the Ramsey rule.
4. **Fund design matters more than the scenario.** Moving the interest-rate hedge from low to high cuts the Delayed Transition gap from 4.7pp to 1.6pp. Conditional indexation cuts it to 2.2pp.
5. **The instantaneous balance-sheet shock is comparable to EIOPA (2022).** Recognising each scenario in full at end-2025 lowers the funding ratio by 1.4–8.0pp, against EIOPA's −2.9pp.
6. **The largest uncertainties.** For Delayed Transition, the biggest one-at-a-time effects come from the fossil-equity share and post-shock volatility. For Current Policies, they come from the choice of damage function and the temperature percentile. Varying all judgement parameters together gives a Delayed Transition gap of 2.0–6.7pp (5th–95th percentile).
7. **India** (stylised domestic-debt fund, GCAM and REMIND India regions): the 5th-percentile gaps are small (−2.3 to +1.8pp). However, the probability of falling below 90% at some point rises by up to 17pp. Under the NiGEM India real-rate response the gaps are smaller than under the Ramsey rule.

Full tables are in [`results/RESULTS.md`](results/RESULTS.md) and figures in `results/figures/`.

## Layout

| Path | Contents |
|---|---|
| `cisalm/config.py` | All parameters, each tagged estimated / literature / judgement with its source |
| `cisalm/data.py` | NGFS loading, MER units, 2025 harmonisation, IAM sign conventions |
| `cisalm/esg.py`, `liabilities.py` | Term structure and inflation; membership, mortality, cash flows |
| `cisalm/climate.py`, `physical.py` | Climate level-loss paths, pricing rule, Ramsey r*, damage functions |
| `cisalm/model.py` | Simulation engine |
| `cisalm/metrics.py`, `stress.py`, `validation.py` | Metrics, EIOPA-comparable stress, validation |
| `cisalm/experiments.py`, `report.py`, `run_all.py` | Every experiment, table and figure |
| `cisalm/download.py`, `data/` | Fetches NGFS Phase V from IIASA on first run; fingerprint of the published data |

## Caveats

- **A stylised representative fund.** There is no sponsor default.
- **Judgement parameters.** These are the equity incidence of carbon cost, the share of climate risk already priced, post-shock volatility, the acute-risk parameters, heat mortality and the India damage multiplier. All are varied in the sensitivity analysis.
- **Unverified damage coefficients.** The damage-function coefficients in `physical.py` must be checked against the original papers.
- **No scenario probabilities.** NGFS scenarios are not forecasts, so none are assigned.
- **Not advice.** This is not investment or actuarial advice.

## Licence

The code is licensed under MIT (see `LICENSE`). The NGFS/IIASA data are covered by their own terms of use, not by this licence. Please cite NGFS and IIASA. Citation metadata for this code is in `CITATION.cff`.
