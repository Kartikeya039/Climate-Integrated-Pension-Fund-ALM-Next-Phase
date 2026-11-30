# CI-SALM v2: model specification

This document is the technical appendix for the paper. Every equation is implemented in the module named in brackets. Time is annual. Year *t* = 0 is 2025. The simulation horizon is *H* = 30 years, with a 50-year variant. **All quantities are real (2025 prices)**. Inflation is modelled explicitly, only to convert nominal assets into real returns.

---

## 1. Economic scenario generator (`esg.py`, `model.py`)

**Real short rate.** Discrete-time Vasicek under the real-world measure P:

$$r_{t+1} = r_t + \kappa\,(m_{t+1} - r_t) + \sigma_r\,\varepsilon^r_{t+1}, \qquad m_{t} = \bar r + \Delta r^{*,T}_t + \Delta r^{*,P}_t$$

Real rates can be negative, as they were in 2009–2021. The model gives about 26% of path-years below zero (see `results/RESULTS.md`, validation). This is a feature of a *real* rate model, not a defect.

**Real term structure.** Under Q the anchor is shifted by δ. δ is calibrated so that the 10-year real term premium equals `term_premium_10y`. For the anchor path the market *believes*, $\tilde m$, the zero-coupon price is available in closed form:

$$\log P(t,\tau) = -B_\tau r_t - \kappa\sum_{i=1}^{\tau-1} B_{\tau-i}\,(\tilde m_{t+i}+\delta) + \tfrac12\sigma_r^2\sum_{k=1}^{\tau-1}B_k^2,\qquad B_k=\frac{1-(1-\kappa)^k}{\kappa}$$

A Monte Carlo check of this formula is in `tests/test_model.py::test_zcb_closed_form_matches_monte_carlo`. Before climate recognition, $\tilde m$ is the reference $\bar r$. After it, $\tilde m$ is the scenario path. Bonds and liabilities are priced on the same curve. The fund's rate exposure is therefore a property of its cash flows, not an assumed duration.

**Inflation.** $\pi_t = c_t + \iota^T_t + \iota^P_t$, where the core inflation $c_t$ follows an AR(1) around $\bar\pi$ and the ι terms are climate price-level impulses (§3). Nominal zero-coupon log price = real log price − expected cumulative inflation − `infl_risk_premium`·τ. The real return on a nominal bond is its nominal return minus realised inflation.

**Equities.** The log real return is

$$\log(1+R^e_{t+1}) = r_t + \text{erp} - \tfrac12\sigma_{e,t}^2 + \sigma_{e,t}\,\varepsilon^e_{t+1} + \Delta\phi_{t+1} + a_{t+1}$$

Here Δφ is the change in the climate pricing factor (§3), *a* is the acute loss (§4), and $\sigma_{e,t} = \sigma_e(1+\text{vol\_kick}\cdot k_t)$. The turbulence state $k_t$ decays with a one-year half-life and is raised by the size of any negative climate repricing. **The same rule applies to every scenario**, so v1's scenario-specific turbulence multiplier is gone.

**Wages.** $W_{t+1} = W_t\exp(g_w - \tfrac12\sigma_w^2 + \sigma_w\varepsilon^w_{t+1})\cdot\frac{1-\ell^w_{t+1}}{1-\ell^w_t}$, where $\ell^w$ is the climate wage-level loss.

The innovations (ε^e, ε^r, ε^π, ε^w) are correlated through `Market.corr`.

## 2. Pension fund (`liabilities.py`, `model.py`)

**Membership.** The plan is open and stationary. Members enter at 25 and retire at 65 (58 in the India variant). Mortality is Gompertz–Makeham, $\mu_x = A + Bc^x$, which gives $e_{65}\approx 21.8$ years.

**Benefits.** The benefit is 1/60 of salary per year of service, payable for life from retirement. Pensions in payment are CPI-indexed, so they are constant in real terms. There is an option for Dutch-style **conditional indexation**: indexation is withheld in years when the funding ratio is below 105%.

**Liability.** $L_t$ is the market value of accrued benefits on the real curve:

$$L_t = W_t \sum_k \text{ActCF}_k P(t,k) \;+\; \sum_{x\ge x_R} n_x(t)\,\text{pen}_x(t)\sum_k {}_kp_x\,P(t,k)$$

Actives are valued by projected unit credit (salary projected at *g_w*). This is the **wage-linked share**. It is no longer a parameter: it follows from the membership profile and is about 56% of the liability.

**Cash flows.** At the start of each year:

$$A \leftarrow A + NC_t - \text{Holiday}_t + RC_t - B_t$$

- $B_t$ is benefit outgo.
- $NC_t$ is the normal cost (the value of one year's accrual).
- The **recovery contribution** is $RC_t = \min\{(L_t-A_t)^+/\text{recovery\_years},\ \text{cap}\cdot\text{payroll}_t\}$.
- The **contribution holiday** is $\min\{(A_t-1.2L_t)^+/\text{recovery\_years},\ NC_t\}$.

Assets then earn the portfolio return. The portfolio is rebalanced annually:

| Asset | Weight |
|---|---|
| Equities (4.5% fossil sleeve) | 50% |
| Nominal government zero-coupon bond, 20 years | 15% |
| Index-linked zero-coupon bond, 20 years | 25% |
| IG credit, 10 years | 10% |

**Heat mortality.** Pensioner $q_x$ is multiplied by $1 + h\,\Delta T_t$. This changes both the deterministic pensioner head-count and the survival probabilities used in valuation.

## 3. Transition and chronic physical risk (`data.py`, `climate.py`, `physical.py`)

**Data.** The inputs are NGFS Phase V, fetched from the IIASA Scenario Explorer on first run by `cisalm/download.py` (not redistributed; content fingerprint in `data/FINGERPRINT.json`):

- Three IAMs: GCAM 6.0, MESSAGEix-GLOBIOM 2.0 and REMIND-MAgPIE 3.3.
- Scenarios: Net Zero 2050, Below 2°C, Delayed Transition, NDCs and Current Policies.
- Regions: World, and the GCAM and REMIND India regions.
- Variables: GDP at MER, carbon price, energy-and-industry CO₂, coal/oil/gas primary energy, and GSAT (5th/50th/95th percentiles, MAGICC 7.5.3).

Processing:

- Every series is **harmonised to 2025**: values up to 2025 are taken from Current Policies, so all scenarios share the observed starting point.
- Series are interpolated linearly to annual steps and held flat after 2100.
- The PV weight after 2100 is about 8% with the default discount: $q^{75}$, with q = 1.02/1.055.

| Input | Definition (relative to Current Policies, same IAM and region) |
|---|---|
| Policy GDP loss | $g_t = 1 - \text{GDP}^{MER}_{s,t}/\text{GDP}^{MER}_{CP,t}$ |
| Carbon burden | $b_t = (p_{s,t}-p_{CP,t})\cdot E^{EIP+}_{s,t} / \text{GDP}^{MER}_{s,t}$ |
| Fossil volume | $v_t = \text{FE}_{s,t}/\text{FE}_{CP,t}$ (coal + oil + gas) |
| Chronic damage | $D_t = \text{region\_mult}\cdot[\mathcal D(T_t)-\mathcal D(T_{2025})]$, ensemble of damage functions |

Three notes on these definitions:

- **No double counting between $g$ and $b$.** The IAM GDP loss is the macro cost of abatement. Carbon-tax revenue is a transfer that the IAM recycles (NGFS Technical Documentation v5.0), so it is not in $g$. The burden $b$ counts only payments on *residual* emissions, so it contains no abatement cost.
- **Units are consistent.** Both numerator and denominator are at market exchange rates. The NGFS variable "Policy Cost|GDP Loss" is only a cross-check: its sign convention differs across IAMs. MESSAGEix reports losses as positive and GCAM/REMIND as negative; the code normalises the sign.
- **Damage functions.** These are in `physical.py`, with the coefficients flagged for verification:

| Function | Specification | Source |
|---|---|---|
| DICE-2023 | $0.003467T^2$ | Barrage & Nordhaus 2024 |
| Howard–Sterner (central) | $0.007438T^2$ | Howard & Sterner 2017 |
| Bilal–Känzig (upper bound) | $1-e^{-0.12\Delta T}$ | Bilal & Känzig 2024 |

  The NGFS Phase V damage variables rest on Kotz, Levermann & Wenz (2024), which was retracted on 3 Dec 2025. They are **not** used.

**Level-loss paths.**

| Path | Definition | Applies to |
|---|---|---|
| Broad profit loss | $\ell^b_t = \varepsilon_g g_t + \theta_E b_t/\text{profit\_share}$ | non-fossil equity |
| Fossil | $\ell^f_t = 1 - v_t$ | fossil sleeve |
| Physical | $\ell^P_t = D_t$ | all equity |
| Nature | $\ell^N_t = \text{level\_2030}\cdot(1-\text{overlap})\cdot\min(t/5,1)$ | all equity; a permanent **level** loss reached in 2030, **not** a growth drag |
| Wages | $\ell^w_t = \varepsilon_{gw} g_t + \varepsilon_{Pw}D_t + \ell^N_t$ | real wages |

**One pricing rule.** For each component *j*, define $M^j_t$ as the PV-weighted mean of $1-\ell^j_s$ over $s\ge t$, with weight $q = (1+g_{div})/(1+\bar r+\text{erp})$. The log price factor is

$$\phi^j_t = \begin{cases}\log\big((1-p)(1-\ell^j_t) + pM^j_t\big) & t<\tau\ (\text{not yet recognised})\\ \log M^j_t & t\ge\tau\end{cases}$$

Here *p* = `prior_priced` is the share of the scenario the market already prices. The jump at recognition is therefore determined by the **data and p**. There is no free "surprise factor": what v1 called surprise is now 1 − p, and it is identical across scenarios.

**Recognition dates** are data-driven:

- **Transition:** the first year the extra carbon price exceeds US$10/t, ± `recog_halfwidth`, drawn uniformly per path. The results are 2025–27 for the orderly scenarios and 2030–33 for Delayed Transition.
- **Chronic physical and nature:** uniform over 2030–2040.

Recognition draws are common random numbers across scenarios.

**Neutral rate.** The Ramsey rule gives $\Delta r^*_t = (1/\text{IES})\cdot\overline{\Delta g}_{t,t+10}$, where $\overline{\Delta g}$ is the average change in the growth rate over the next decade caused by $g_t$ (transition) or $D_t+\ell^N_t$ (physical). This **lowers** r* when the transition or damage lowers growth. That is consistent with Jonsson & Nilsson (Riksbank 2025) and the ECB/NGFS 2026 work, and opposite to v1's χ = +0.3.

The alternatives `rate_channel = "zero" | "fixed_chi" | "nigem"` are reported:

- `nigem` uses the NiGEM India real long-rate response and applies to the India variant only.
- `fixed_chi` is the v1 specification, kept for the bridge table.

**Inflation impulses.** $\iota^T_t = \eta_T\,\Delta b^+_t$ and $\iota^P_t = \eta_P\,\Delta D_t$. These are price-level effects, added outside the AR(1) so that they are not amplified by persistence.

**Credit.** The credit value loss is `credit_beta` × the negative part of the broad equity repricing.

## 4. Acute physical risk (`model.py`)

Acute risk is a compound Poisson process on equity:

- The number of events is $N_t \sim \text{Poisson}(\lambda_0(2^{d\,\Delta T_t}-1))$. Only the **warming-driven excess** over 2025 frequency is simulated, because today's disasters are already in historical returns.
- Severities are lognormal (median 0.3%, σ = 1), multiplied by `acute_concentration`: 1 for a global portfolio, 4 for a home-biased Indian portfolio.
- The total loss is capped at 50% a year.
- The counts and severities use common random numbers across scenarios.

## 5. Metrics (`metrics.py`)

| Metric | Definition |
|---|---|
| Terminal | 5th percentile, median, mean, ES₅ and P(FR<80%) in the final year |
| Path-based | P(min FR < 80/90/100%), 5th percentile of the path minimum, mean years below 100% |
| Sponsor cost | PV of recovery contributions, discounted at the realised real short rate, as % of $L_0$: mean and 95th percentile |
| Management | mean years with indexation withheld |

**Climate gap** = scenario − reference on the same draws, signed so that positive means worse for the fund.

Monte Carlo error:

- All headline results are means over 20 seeds (1042–1061) with standard errors.
- `metrics.bootstrap_se` gives the within-seed bootstrap error.
- v1's single-seed (seed 42) tables are gone.

## 6. Decomposition and sensitivity (`experiments.py`)

- **Exact Shapley values** over seven channel groups (2⁷ runs per seed). These replace v1's order-dependent sequential decomposition. The forward and reverse sequential contributions are printed next to the Shapley values to show the order effect.
- **One-at-a-time** low/high values over documented ranges (`experiments.OAT`).
- **Global sensitivity:** a Latin hypercube over 13 parameters (120 draws), with standardised rank regression coefficients and the 5–95% range of the gap over the parameter cube.
- **Model uncertainty:** three IAMs, four damage functions and three GSAT percentiles.

## 7. Validation (`validation.py`, `stress.py`)

There is no historical record of a climate transition to backtest against. Validation therefore has three layers:

1. **ESG moments** against long-run evidence, with target ranges and sources in `validation.TARGETS`, tested in CI.
2. **Liability quantities:** $e_{65}$, Macaulay duration, short-rate sensitivity, normal cost as % of payroll, and actives' share.
3. **Instantaneous stress** comparable to EIOPA (2022). Each scenario is recognised in full at end-2025 and the balance sheet revalued. EIOPA reported assets −12.9% for all IORPs (DB −13.2%) and a DB funding ratio change of −2.9pp (common methodology, 119.9% → 117.0%). Only this instantaneous ΔFR may be compared with EIOPA; the 30-year gaps may not.

## 8. Parameters

See `cisalm/config.py`. `PARAMETER_SOURCES` tags every parameter as estimated, literature or judgement; it is exported to `results/parameter_table.csv`. Every judgement parameter is in both the one-at-a-time and the Latin hypercube analysis.

## 9. Known limitations (state these in the paper)

- **Representative, stylised fund.** There is no sponsor default risk and no regulatory regime.
- **Equal belief across scenarios.** Expectations switch once at recognition, with the same rule for every scenario. There is no Bayesian learning.
- **Equity damages are proportional to GDP damages** (elasticity 1). Sector and regional composition beyond the fossil sleeve is not modelled.
- **Damage-function uncertainty dominates physical risk.** Results are reported per function, not averaged, and no scenario probabilities are assigned (see Trust et al. 2023 on why NGFS scenarios should not be weighted).
- **India variant.** It uses IAM India-region transition paths but global GSAT, with a judgement-based regional damage multiplier of 1.6. NiGEM India has no wage variable.
- **Coefficients to check.** The damage coefficients and several benchmark ranges are flagged *verify* in the code and must be checked against the primary sources before submission.
