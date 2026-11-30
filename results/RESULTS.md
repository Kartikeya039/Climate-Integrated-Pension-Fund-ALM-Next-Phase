# CI-SALM v2 results


All funding-ratio quantities are real, market-consistent and in percent. Gaps are scenario minus the climate-blind reference on common random numbers; positive = worse for the fund.

## 1. Validation

| ESG moment | Model | Target range | Within? | Source |
|---|---|---|---|---|
| equity_real_geo_mean | 0.0412 | 0.035-0.065 | True | Dimson-Marsh-Staunton (UBS Global Investment Returns Yearbook): world equities ~5% real p.a. since 1900 |
| equity_vol | 0.1771 | 0.14-0.22 | True | MSCI ACWI / DMS world index annual volatility ~15-20% |
| real_short_mean | 0.0111 | 0.0-0.025 | True | DMS real bill returns ~1% p.a.; r* estimates 0.5-1.5% |
| real_10y_mean | 0.0156 | 0.005-0.03 | True | US TIPS / UK index-linked 10y real yields 2000-2026 range |
| nominal_10y_mean | 0.0382 | 0.025-0.055 | True | G7 10y government yields, 2000-2026 range |
| inflation_mean | 0.0203 | 0.015-0.03 | True | inflation-targeting regimes, 2% targets |
| inflation_sd_annual | 0.0114 | 0.008-0.025 | True | G7 annual CPI inflation s.d. post-1990 |
| nominal_bond_real_return | 0.0216 | 0.0-0.035 | True | DMS world bonds ~2% real p.a. |
| p_negative_real_short | 0.2585 | None-None | None | diagnostic |

| Liability check | Value |
|---|---|
| life_expectancy_at_retirement | 21.815 |
| macaulay_duration | 17.297 |
| short_rate_sensitivity_years | 5.189 |
| actives_share_of_liability | 0.562 |
| normal_cost_pct_payroll | 23.805 |
| pensioner_share_of_members | 0.350 |

## 2. Scenario inputs (harmonised to 2025, relative to Current Policies)

| Model / scenario | gdp_loss_2035_pct | gdp_loss_2050_pct | reported_policy_loss_2050_pct | carbon_burden_2035_pct | carbon_price_excess_2035 | fossil_rel_2050 | gsat_2055 | gsat_2100 | damage_2055_pct | dr_star_trans_2035_bp | recognition_window |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GCAM|NZ2050 | 3.05 | 6.67 | 11.12 | 3.28 | 198.31 | 0.20 | 1.63 | 1.41 | 0.54 | -23.33 | (2025, 2027) |
| GCAM|B2C | 2.15 | 2.83 | 4.53 | 2.52 | 128.24 | 0.46 | 1.73 | 1.57 | 0.79 | -7.17 | (2025, 2027) |
| GCAM|DT | 0.04 | 4.44 | 7.24 | 1.80 | 76.19 | 0.42 | 1.79 | 1.60 | 0.95 | -34.85 | (2030, 2032) |
| GCAM|NDC | 0.45 | 0.89 | 1.40 | 1.03 | 38.28 | 0.88 | 1.94 | 2.50 | 1.38 | -3.53 | (2026, 2028) |
| GCAM|CP | 0.00 | 0.00 | -0.00 | 0.00 | 0.00 | 1.00 | 2.02 | 2.89 | 1.60 | 0.00 | (-1, -1) |
| MESSAGE|NZ2050 | 1.04 | 1.23 | 1.25 | 3.55 | 275.69 | 0.21 | 1.67 | 1.45 | 0.66 | -1.96 | (2025, 2027) |
| MESSAGE|B2C | 0.38 | 0.54 | 0.54 | 0.96 | 52.03 | 0.41 | 1.78 | 1.69 | 0.94 | -1.33 | (2026, 2028) |
| MESSAGE|DT | 0.23 | 0.51 | 0.51 | 1.04 | 48.08 | 0.45 | 1.84 | 1.75 | 1.11 | -2.32 | (2031, 2033) |
| MESSAGE|NDC | 0.21 | 0.33 | 0.33 | 0.92 | 40.62 | 0.61 | 1.87 | 2.03 | 1.18 | -1.11 | (2026, 2028) |
| MESSAGE|CP | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 2.01 | 2.75 | 1.60 | 0.00 | (-1, -1) |
| REMIND|NZ2050 | 2.68 | 3.56 | 3.69 | 3.78 | 284.79 | 0.19 | 1.57 | 1.36 | 0.34 | -10.98 | (2025, 2027) |
| REMIND|B2C | 0.46 | 0.95 | 0.96 | 0.93 | 38.58 | 0.45 | 1.78 | 1.75 | 0.85 | -5.27 | (2027, 2029) |
| REMIND|DT | 0.09 | 2.41 | 2.47 | 2.76 | 88.74 | 0.38 | 1.81 | 1.72 | 0.92 | -22.56 | (2030, 2032) |
| REMIND|NDC | 0.88 | 0.91 | 0.92 | 1.81 | 72.55 | 0.59 | 1.93 | 2.28 | 1.26 | -1.97 | (2025, 2027) |
| REMIND|CP | 0.00 | 0.00 | -0.00 | 0.00 | 0.00 | 1.00 | 2.16 | 3.00 | 1.93 | 0.00 | (-1, -1) |

## 3. Instantaneous stress (EIOPA-comparable)

EIOPA (2022): assets -12.9% (all IORPs), DB funding ratio -2.9pp (common methodology).

| Model / scenario / channels | Assets % | Equity % | Liabilities % | FR change pp |
|---|---|---|---|---|
| GCAM|NZ2050|transition | -5.72 | -10.09 | 2.19 | -7.74 |
| GCAM|NZ2050|transition+physical | -5.86 | -10.42 | 2.38 | -8.04 |
| GCAM|B2C|transition | -5.12 | -8.48 | 1.43 | -6.46 |
| GCAM|B2C|transition+physical | -5.33 | -8.95 | 1.72 | -6.93 |
| GCAM|DT|transition | -4.26 | -7.75 | 2.39 | -6.50 |
| GCAM|DT|transition+physical | -4.49 | -8.30 | 2.77 | -7.06 |
| GCAM|NDC|transition | -2.38 | -3.78 | 0.36 | -2.72 |
| GCAM|NDC|transition+physical | -2.96 | -4.94 | 0.93 | -3.85 |
| GCAM|CP|transition | 0.00 | 0.00 | 0.00 | 0.00 |
| GCAM|CP|transition+physical | -0.79 | -1.53 | 0.68 | -1.46 |
| MESSAGE|NZ2050|transition | -6.21 | -9.44 | 0.31 | -6.50 |
| MESSAGE|NZ2050|transition+physical | -6.38 | -9.83 | 0.53 | -6.87 |
| MESSAGE|B2C|transition | -2.81 | -4.40 | 0.17 | -2.98 |
| MESSAGE|B2C|transition+physical | -3.08 | -5.00 | 0.52 | -3.58 |
| MESSAGE|DT|transition | -2.41 | -3.79 | 0.24 | -2.65 |
| MESSAGE|DT|transition+physical | -2.71 | -4.49 | 0.68 | -3.37 |
| MESSAGE|NDC|transition | -2.07 | -3.20 | 0.13 | -2.20 |
| MESSAGE|NDC|transition+physical | -2.46 | -4.05 | 0.61 | -3.04 |
| MESSAGE|CP|transition | 0.00 | 0.00 | 0.00 | 0.00 |
| MESSAGE|CP|transition+physical | -0.72 | -1.43 | 0.68 | -1.39 |
| REMIND|NZ2050|transition | -5.80 | -9.59 | 1.12 | -6.84 |
| REMIND|NZ2050|transition+physical | -5.93 | -9.83 | 1.21 | -7.05 |
| REMIND|B2C|transition | -2.76 | -4.51 | 0.41 | -3.16 |
| REMIND|B2C|transition+physical | -3.04 | -5.11 | 0.73 | -3.74 |
| REMIND|DT|transition | -4.17 | -6.95 | 1.18 | -5.29 |
| REMIND|DT|transition+physical | -4.43 | -7.57 | 1.54 | -5.88 |
| REMIND|NDC|transition | -3.25 | -5.03 | 0.22 | -3.46 |
| REMIND|NDC|transition+physical | -3.74 | -6.03 | 0.73 | -4.43 |
| REMIND|CP|transition | 0.00 | 0.00 | 0.00 | 0.00 |
| REMIND|CP|transition+physical | -0.91 | -1.78 | 0.83 | -1.72 |

## 4. Headline

### Levels, 2055

| Run | p5 FR | Median FR | ES5 | P(min<90%) | E[PV contrib.] %L0 |
|---|---|---|---|---|---|
| Climate-blind reference | 88.94 | 146.67 | 78.21 | 44.69 | 4.68 |
| GCAM|NZ2050 | 88.19 | 147.53 | 77.02 | 56.37 | 5.83 |
| GCAM|B2C | 87.35 | 145.18 | 76.36 | 55.34 | 5.84 |
| GCAM|DT | 86.04 | 143.76 | 74.83 | 54.17 | 6.28 |
| GCAM|NDC | 86.78 | 143.74 | 75.93 | 51.70 | 5.60 |
| GCAM|CP | 87.39 | 144.43 | 76.65 | 46.26 | 4.95 |
| MESSAGE|NZ2050 | 86.96 | 144.28 | 76.03 | 55.49 | 5.87 |
| MESSAGE|B2C | 86.29 | 143.21 | 75.45 | 52.40 | 5.68 |
| MESSAGE|DT | 85.94 | 142.79 | 75.07 | 48.96 | 5.43 |
| MESSAGE|NDC | 87.03 | 144.15 | 76.21 | 50.52 | 5.43 |
| MESSAGE|CP | 87.50 | 144.64 | 76.75 | 46.15 | 4.93 |
| REMIND|NZ2050 | 88.27 | 146.97 | 77.26 | 54.39 | 5.55 |
| REMIND|B2C | 86.86 | 144.07 | 75.98 | 51.64 | 5.61 |
| REMIND|DT | 86.17 | 143.58 | 75.09 | 52.14 | 5.91 |
| REMIND|NDC | 87.64 | 145.15 | 76.78 | 50.40 | 5.31 |
| REMIND|CP | 87.14 | 144.10 | 76.38 | 46.51 | 5.00 |

### Climate gaps, 2055 and path-based

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| GCAM|NZ2050 | 0.75 (0.05) | 1.19 (0.01) | -0.87 (0.05) | 11.67 (0.07) | 1.16 (0.00) | 2.21 (0.04) |
| GCAM|B2C | 1.59 (0.04) | 1.85 (0.01) | 1.49 (0.04) | 10.65 (0.06) | 1.17 (0.00) | 2.51 (0.04) |
| GCAM|DT | 2.90 (0.04) | 3.38 (0.02) | 2.91 (0.04) | 9.48 (0.07) | 1.60 (0.00) | 3.80 (0.03) |
| GCAM|NDC | 2.16 (0.04) | 2.28 (0.01) | 2.92 (0.02) | 7.01 (0.07) | 0.92 (0.00) | 2.18 (0.03) |
| GCAM|CP | 1.55 (0.03) | 1.56 (0.01) | 2.24 (0.02) | 1.57 (0.03) | 0.28 (0.00) | 0.84 (0.03) |
| MESSAGE|NZ2050 | 1.98 (0.04) | 2.18 (0.01) | 2.39 (0.04) | 10.80 (0.06) | 1.19 (0.00) | 2.64 (0.03) |
| MESSAGE|B2C | 2.65 (0.03) | 2.76 (0.01) | 3.46 (0.02) | 7.70 (0.07) | 1.00 (0.00) | 2.38 (0.03) |
| MESSAGE|DT | 3.00 (0.04) | 3.14 (0.01) | 3.88 (0.03) | 4.27 (0.05) | 0.75 (0.00) | 2.09 (0.03) |
| MESSAGE|NDC | 1.91 (0.03) | 1.99 (0.01) | 2.52 (0.03) | 5.83 (0.06) | 0.75 (0.00) | 1.81 (0.02) |
| MESSAGE|CP | 1.44 (0.03) | 1.45 (0.01) | 2.02 (0.02) | 1.46 (0.02) | 0.26 (0.00) | 0.77 (0.02) |
| REMIND|NZ2050 | 0.67 (0.05) | 0.94 (0.01) | -0.31 (0.05) | 9.70 (0.06) | 0.87 (0.00) | 1.62 (0.04) |
| REMIND|B2C | 2.08 (0.03) | 2.23 (0.01) | 2.60 (0.02) | 6.95 (0.07) | 0.93 (0.00) | 2.25 (0.03) |
| REMIND|DT | 2.77 (0.05) | 3.11 (0.02) | 3.09 (0.04) | 7.45 (0.06) | 1.23 (0.00) | 3.08 (0.03) |
| REMIND|NDC | 1.30 (0.03) | 1.42 (0.01) | 1.52 (0.03) | 5.71 (0.04) | 0.63 (0.00) | 1.45 (0.03) |
| REMIND|CP | 1.80 (0.04) | 1.82 (0.01) | 2.57 (0.02) | 1.82 (0.03) | 0.32 (0.00) | 0.98 (0.02) |

## 5. Physical risk: damage-function and climate-sensitivity ensemble

### MESSAGEix, by damage function and GSAT percentile

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| NZ2050|zero|p50 | 2.02 (0.07) | 2.18 (0.02) | 2.57 (0.06) | 10.72 (0.08) | 1.18 (0.01) | 2.64 (0.05) |
| NZ2050|dice2023|p50 | 2.00 (0.06) | 2.17 (0.02) | 2.50 (0.06) | 10.77 (0.08) | 1.18 (0.01) | 2.63 (0.05) |
| NZ2050|howard_sterner|p50 | 1.98 (0.06) | 2.17 (0.02) | 2.41 (0.06) | 10.85 (0.07) | 1.18 (0.01) | 2.62 (0.05) |
| NZ2050|bilal_kanzig|p50 | 1.97 (0.05) | 2.27 (0.02) | 1.68 (0.06) | 11.55 (0.08) | 1.23 (0.01) | 2.58 (0.05) |
| NZ2050|howard_sterner|p5 | 1.77 (0.05) | 1.94 (0.02) | 2.21 (0.06) | 10.70 (0.08) | 1.16 (0.01) | 2.54 (0.05) |
| NZ2050|howard_sterner|p95 | 2.72 (0.05) | 2.91 (0.02) | 3.24 (0.07) | 11.46 (0.08) | 1.31 (0.01) | 2.91 (0.05) |
| DT|zero|p50 | 2.88 (0.07) | 2.96 (0.01) | 3.83 (0.05) | 3.88 (0.07) | 0.68 (0.00) | 1.88 (0.04) |
| DT|dice2023|p50 | 2.94 (0.06) | 3.04 (0.01) | 3.85 (0.05) | 4.11 (0.07) | 0.71 (0.00) | 1.96 (0.04) |
| DT|howard_sterner|p50 | 3.01 (0.06) | 3.14 (0.01) | 3.87 (0.05) | 4.38 (0.07) | 0.75 (0.00) | 2.05 (0.04) |
| DT|bilal_kanzig|p50 | 3.64 (0.05) | 3.93 (0.01) | 4.08 (0.04) | 6.26 (0.08) | 1.05 (0.00) | 2.69 (0.04) |
| DT|howard_sterner|p5 | 2.68 (0.05) | 2.77 (0.01) | 3.50 (0.04) | 3.99 (0.06) | 0.69 (0.00) | 1.90 (0.04) |
| DT|howard_sterner|p95 | 3.96 (0.06) | 4.13 (0.02) | 5.01 (0.05) | 5.40 (0.07) | 0.95 (0.00) | 2.58 (0.05) |
| CP|zero|p50 | 0.63 (0.04) | 0.59 (0.01) | 0.75 (0.03) | 0.16 (0.02) | 0.02 (0.00) | 0.07 (0.02) |
| CP|dice2023|p50 | 1.02 (0.05) | 0.99 (0.01) | 1.32 (0.03) | 0.77 (0.02) | 0.13 (0.00) | 0.38 (0.02) |
| CP|howard_sterner|p50 | 1.48 (0.05) | 1.45 (0.01) | 2.01 (0.03) | 1.50 (0.03) | 0.26 (0.00) | 0.73 (0.03) |
| CP|bilal_kanzig|p50 | 3.79 (0.08) | 3.95 (0.02) | 5.08 (0.05) | 5.77 (0.07) | 1.01 (0.00) | 2.66 (0.05) |
| CP|howard_sterner|p5 | 0.81 (0.04) | 0.81 (0.01) | 1.06 (0.02) | 0.79 (0.01) | 0.13 (0.00) | 0.37 (0.02) |
| CP|howard_sterner|p95 | 3.10 (0.07) | 3.07 (0.01) | 4.36 (0.04) | 3.29 (0.06) | 0.59 (0.00) | 1.65 (0.05) |

### Shapley decomposition, MESSAGE DT

Exact Shapley values over channel groups (2^7 runs). They sum to the total gap. Sequential columns show the contribution of the same group when channels are added in forward or reverse order, i.e. how misleading a one-order decomposition can be.

| Channel group | Shapley p5 | Shapley pv_rc_mean | Shapley p_min_below_90 | Forward p5 | Reverse p5 |
|---|---|---|---|---|---|
| Transition repricing (equity, fossil, credit) | 2.08 | 0.56 | 3.13 | 1.73 | 2.48 |
| Turbulence | 0.46 | 0.08 | 0.64 | 0.57 | 0.26 |
| Neutral-rate response | 0.10 | 0.07 | 0.28 | 0.06 | 0.15 |
| Inflation impulse | 0.11 | 0.05 | 0.27 | 0.10 | 0.13 |
| Wage-linked liabilities | -0.31 | -0.10 | -0.43 | -0.16 | -0.45 |
| Physical damage (chronic + acute) | 0.83 | 0.14 | 0.84 | 0.97 | 0.67 |
| Heat mortality | -0.17 | -0.05 | -0.24 | -0.18 | -0.16 |
| **Total** | **3.09** | **0.75** | **4.48** | | |

### One-at-a-time sensitivity of the p5 gap (central 2.89)

| Parameter | Low | High | Range |
|---|---|---|---|
| Fossil share of equity | 2.26 | 5.35 | 3.10 |
| Post-jump vol kick | 2.12 | 3.74 | 1.62 |
| GSAT percentile | 2.58 | 3.84 | 1.26 |
| Acute severity | 2.54 | 3.68 | 1.14 |
| Acute frequency | 2.56 | 3.67 | 1.12 |
| Rate channel (categorical) | 1.84 | 2.72 | 0.88 |
| Damage function | 2.80 | 3.52 | 0.72 |
| Shareholder incidence theta_E | 2.75 | 3.16 | 0.41 |
| Heat mortality per K | 2.70 | 3.10 | 0.40 |
| Share already priced | 2.50 | 2.89 | 0.40 |
| 1/IES (Ramsey) | 2.80 | 3.09 | 0.29 |
| Profit share of GDP | 2.81 | 2.98 | 0.17 |
| Carbon-cost inflation pass-through | 2.79 | 2.95 | 0.16 |
| Profit elasticity to GDP loss | 2.82 | 2.97 | 0.15 |
| Credit beta | 2.88 | 2.93 | 0.05 |
| Recognition half-width (years) | 2.94 | 2.91 | 0.03 |

### Shapley decomposition, MESSAGE CP

Exact Shapley values over channel groups (2^7 runs). They sum to the total gap. Sequential columns show the contribution of the same group when channels are added in forward or reverse order, i.e. how misleading a one-order decomposition can be.

| Channel group | Shapley p5 | Shapley pv_rc_mean | Shapley p_min_below_90 | Forward p5 | Reverse p5 |
|---|---|---|---|---|---|
| Transition repricing (equity, fossil, credit) | 0.01 | 0.00 | 0.01 | 0.00 | 0.01 |
| Turbulence | 0.23 | 0.03 | 0.21 | 0.00 | 0.48 |
| Neutral-rate response | 0.14 | 0.06 | 0.24 | 0.00 | 0.28 |
| Inflation impulse | 0.03 | 0.01 | 0.07 | 0.00 | 0.05 |
| Wage-linked liabilities | -0.26 | -0.06 | -0.25 | 0.00 | -0.52 |
| Physical damage (chronic + acute) | 1.46 | 0.26 | 1.42 | 1.62 | 1.30 |
| Heat mortality | -0.25 | -0.05 | -0.27 | -0.25 | -0.25 |
| **Total** | **1.36** | **0.26** | **1.44** | | |

### One-at-a-time sensitivity of the p5 gap (central 1.42)

| Parameter | Low | High | Range |
|---|---|---|---|
| Damage function | 0.96 | 3.64 | 2.68 |
| GSAT percentile | 0.73 | 2.94 | 2.21 |
| Acute severity | 0.89 | 2.30 | 1.42 |
| Acute frequency | 0.94 | 2.21 | 1.27 |
| Post-jump vol kick | 0.92 | 1.92 | 0.99 |
| Heat mortality per K | 1.15 | 1.68 | 0.52 |
| 1/IES (Ramsey) | 1.27 | 1.70 | 0.43 |
| Credit beta | 1.40 | 1.45 | 0.04 |
| Fossil share of equity | 1.42 | 1.42 | 0.00 |
| Shareholder incidence theta_E | 1.42 | 1.42 | 0.00 |
| Profit share of GDP | 1.42 | 1.42 | 0.00 |
| Share already priced | 1.42 | 1.42 | 0.00 |
| Carbon-cost inflation pass-through | 1.42 | 1.42 | 0.00 |
| Recognition half-width (years) | 1.42 | 1.42 | 0.00 |
| Profit elasticity to GDP loss | 1.42 | 1.42 | 0.00 |
| Rate channel (categorical) | 1.11 | 1.11 | 0.00 |

### Global sensitivity (Latin hypercube, standardised rank regression), Delayed Transition

**p5** gap: 5th-95th percentile over the parameter cube 2.04 to 6.69 (median 4.38); rank R^2 0.94

| Parameter | SRRC |
|---|---|
| fund__fossil_share | +0.61 |
| transition__vol_kick | +0.55 |
| physical__acute_lambda0 | +0.27 |
| physical__acute_median | +0.24 |
| physical__dmg_coef | +0.22 |
| transition__prior_priced | -0.09 |
| physical__heat_mort_per_K | -0.09 |
| transition__ies_inv | +0.06 |
| transition__infl_passthrough | +0.06 |
| transition__theta_E | +0.06 |
| transition__profit_share | -0.02 |
| transition__credit_beta | -0.01 |
| transition__eps_gdp_profit | -0.01 |

**pv_rc_mean** gap: 5th-95th percentile over the parameter cube 0.53 to 1.67 (median 0.99); rank R^2 0.89

| Parameter | SRRC |
|---|---|
| fund__fossil_share | +0.54 |
| physical__dmg_coef | +0.46 |
| transition__vol_kick | +0.43 |
| transition__ies_inv | +0.22 |
| transition__theta_E | +0.21 |
| physical__acute_lambda0 | +0.14 |
| physical__acute_median | +0.14 |
| transition__profit_share | -0.13 |
| physical__heat_mort_per_K | -0.09 |
| transition__prior_priced | -0.09 |
| transition__infl_passthrough | +0.03 |
| transition__eps_gdp_profit | +0.02 |
| transition__credit_beta | +0.01 |

## 6. Fund design and management actions

### MESSAGEix

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| central|DT | 3.01 (0.06) | 3.14 (0.01) | 3.87 (0.05) | 4.38 (0.07) | 0.75 (0.00) | 2.05 (0.04) |
| central|CP | 1.48 (0.05) | 1.45 (0.01) | 2.01 (0.03) | 1.50 (0.03) | 0.26 (0.00) | 0.73 (0.03) |
| central|NZ2050 | 1.98 (0.06) | 2.17 (0.02) | 2.41 (0.06) | 10.85 (0.07) | 1.18 (0.01) | 2.62 (0.05) |
| conditional indexation|DT | 2.15 (0.04) | 2.15 (0.01) | 3.51 (0.03) | 4.15 (0.06) | 0.52 (0.00) | 1.74 (0.03) |
| conditional indexation|CP | 1.09 (0.03) | 1.08 (0.01) | 1.99 (0.04) | 1.39 (0.03) | 0.18 (0.00) | 0.66 (0.02) |
| conditional indexation|NZ2050 | 1.21 (0.04) | 1.26 (0.01) | 1.61 (0.03) | 8.50 (0.08) | 0.67 (0.00) | 1.76 (0.05) |
| recovery 7y|DT | 2.92 (0.06) | 3.11 (0.01) | 3.65 (0.06) | 4.40 (0.07) | 0.79 (0.00) | 2.07 (0.02) |
| recovery 7y|CP | 1.42 (0.04) | 1.46 (0.01) | 1.98 (0.05) | 1.54 (0.03) | 0.27 (0.00) | 0.75 (0.02) |
| recovery 7y|NZ2050 | 1.84 (0.05) | 2.11 (0.02) | 2.20 (0.07) | 10.81 (0.09) | 1.23 (0.01) | 2.55 (0.05) |
| recovery 15y|DT | 3.19 (0.03) | 3.16 (0.01) | 4.33 (0.03) | 4.29 (0.06) | 0.69 (0.00) | 2.13 (0.03) |
| recovery 15y|CP | 1.54 (0.06) | 1.44 (0.01) | 2.15 (0.04) | 1.46 (0.03) | 0.24 (0.00) | 0.78 (0.02) |
| recovery 15y|NZ2050 | 2.15 (0.05) | 2.25 (0.02) | 2.77 (0.05) | 10.92 (0.08) | 1.09 (0.01) | 2.68 (0.07) |
| low hedge (IL 10%, nominal 10%, equity 70%)|DT | 4.71 (0.07) | 4.30 (0.02) | 7.98 (0.07) | 4.12 (0.04) | 0.97 (0.00) | 1.85 (0.04) |
| low hedge (IL 10%, nominal 10%, equity 70%)|CP | 2.35 (0.06) | 2.05 (0.01) | 4.27 (0.05) | 1.55 (0.03) | 0.36 (0.00) | 0.73 (0.03) |
| low hedge (IL 10%, nominal 10%, equity 70%)|NZ2050 | 3.41 (0.10) | 3.22 (0.03) | 5.27 (0.10) | 9.86 (0.10) | 1.42 (0.01) | 2.40 (0.05) |
| high hedge (IL 45%, nominal 15%, equity 30%)|DT | 1.57 (0.03) | 1.49 (0.01) | 1.35 (0.02) | 3.43 (0.07) | 0.42 (0.00) | 1.56 (0.02) |
| high hedge (IL 45%, nominal 15%, equity 30%)|CP | 0.58 (0.02) | 0.56 (0.01) | 0.52 (0.01) | 0.85 (0.03) | 0.12 (0.00) | 0.48 (0.02) |
| high hedge (IL 45%, nominal 15%, equity 30%)|NZ2050 | 0.97 (0.03) | 0.92 (0.01) | 0.74 (0.01) | 8.24 (0.08) | 0.76 (0.00) | 1.95 (0.05) |
| initial FR 90%|DT | 3.10 (0.04) | 3.24 (0.01) | 3.61 (0.04) | 2.58 (0.05) | 0.89 (0.00) | 1.77 (0.04) |
| initial FR 90%|CP | 1.44 (0.02) | 1.46 (0.01) | 1.84 (0.04) | 0.84 (0.04) | 0.30 (0.00) | 0.68 (0.03) |
| initial FR 90%|NZ2050 | 2.18 (0.05) | 2.40 (0.02) | 2.34 (0.05) | 9.63 (0.10) | 1.30 (0.00) | 2.04 (0.04) |
| initial FR 110%|DT | 2.96 (0.05) | 3.06 (0.01) | 4.45 (0.05) | 4.70 (0.06) | 0.59 (0.00) | 2.19 (0.03) |
| initial FR 110%|CP | 1.42 (0.03) | 1.45 (0.01) | 2.34 (0.05) | 1.60 (0.03) | 0.20 (0.00) | 0.79 (0.02) |
| initial FR 110%|NZ2050 | 1.89 (0.03) | 2.07 (0.02) | 2.74 (0.07) | 7.92 (0.09) | 0.85 (0.01) | 2.75 (0.08) |
| no contribution holiday|DT | 3.50 (0.04) | 3.47 (0.01) | 8.67 (0.09) | 4.20 (0.05) | 0.74 (0.00) | 2.04 (0.04) |
| no contribution holiday|CP | 1.55 (0.04) | 1.56 (0.01) | 4.15 (0.06) | 1.33 (0.03) | 0.25 (0.00) | 0.72 (0.03) |
| no contribution holiday|NZ2050 | 2.45 (0.08) | 2.53 (0.02) | 6.44 (0.10) | 11.19 (0.07) | 1.20 (0.01) | 2.63 (0.06) |

## 7. Bridge to paper v1 (transition only)

### MESSAGEix

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| v2 full|B2C | 2.66 (0.04) | 2.75 (0.01) | 3.45 (0.04) | 7.84 (0.09) | 1.00 (0.00) | 2.33 (0.03) |
| v2 full|DT | 3.01 (0.06) | 3.14 (0.01) | 3.87 (0.05) | 4.38 (0.07) | 0.75 (0.00) | 2.05 (0.04) |
| transition only, Ramsey r*|B2C | 2.03 (0.03) | 2.11 (0.01) | 2.75 (0.03) | 7.38 (0.08) | 0.92 (0.00) | 2.14 (0.03) |
| transition only, Ramsey r*|DT | 2.36 (0.05) | 2.40 (0.01) | 3.08 (0.04) | 3.74 (0.06) | 0.65 (0.00) | 1.80 (0.04) |
| transition only, r* unchanged|B2C | 2.00 (0.03) | 2.08 (0.01) | 2.69 (0.03) | 7.23 (0.08) | 0.89 (0.00) | 2.05 (0.03) |
| transition only, r* unchanged|DT | 2.30 (0.05) | 2.34 (0.01) | 2.97 (0.04) | 3.58 (0.06) | 0.61 (0.00) | 1.68 (0.04) |
| transition only, v1 chi=+0.3|B2C | 1.19 (0.03) | 1.43 (0.01) | 0.27 (0.02) | 3.78 (0.07) | 0.30 (0.00) | 0.53 (0.02) |
| transition only, v1 chi=+0.3|DT | 1.43 (0.05) | 1.62 (0.01) | 0.45 (0.03) | 1.96 (0.05) | 0.23 (0.00) | 0.56 (0.02) |

## 8. India variant

### Indian DB fund, levels 2055

| Run | p5 FR | Median FR | ES5 | P(min<90%) | E[PV contrib.] %L0 |
|---|---|---|---|---|---|
| Climate-blind reference | 97.06 | 127.39 | 91.72 | 23.51 | 3.33 |
| GCAM|NZ2050|ramsey | 98.22 | 129.42 | 92.51 | 40.99 | 4.72 |
| GCAM|NZ2050|nigem | 99.33 | 132.05 | 93.23 | 30.10 | 3.27 |
| GCAM|DT|ramsey | 96.57 | 127.25 | 91.25 | 39.81 | 5.58 |
| GCAM|DT|nigem | 97.62 | 129.56 | 92.01 | 32.05 | 4.16 |
| GCAM|NDC|ramsey | 96.08 | 126.33 | 90.80 | 27.75 | 3.93 |
| GCAM|NDC|nigem | 96.41 | 127.09 | 91.03 | 26.07 | 3.57 |
| GCAM|CP|ramsey | 96.50 | 126.83 | 91.15 | 24.77 | 3.55 |
| REMIND|NZ2050|ramsey | 95.82 | 126.22 | 90.51 | 36.58 | 4.51 |
| REMIND|NZ2050|nigem | 96.62 | 128.20 | 91.02 | 29.55 | 3.35 |
| REMIND|DT|ramsey | 95.29 | 125.63 | 90.08 | 33.82 | 4.75 |
| REMIND|DT|nigem | 95.94 | 127.25 | 90.57 | 30.04 | 3.91 |
| REMIND|NDC|ramsey | 95.90 | 126.15 | 90.66 | 32.41 | 4.38 |
| REMIND|NDC|nigem | 96.19 | 126.84 | 90.86 | 29.86 | 3.89 |
| REMIND|CP|ramsey | 96.36 | 126.69 | 91.01 | 25.00 | 3.59 |

### Indian DB fund, gaps

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| GCAM|NZ2050|ramsey | -1.16 (0.04) | -0.79 (0.01) | -2.03 (0.01) | 17.49 (0.11) | 1.39 (0.00) | 2.36 (0.06) |
| GCAM|NZ2050|nigem | -2.27 (0.06) | -1.51 (0.01) | -4.66 (0.02) | 6.59 (0.09) | -0.06 (0.00) | -1.74 (0.05) |
| GCAM|DT|ramsey | 0.50 (0.05) | 0.47 (0.01) | 0.14 (0.02) | 16.30 (0.10) | 2.25 (0.01) | 5.86 (0.04) |
| GCAM|DT|nigem | -0.56 (0.03) | -0.29 (0.01) | -2.17 (0.02) | 8.54 (0.07) | 0.83 (0.00) | 1.90 (0.03) |
| GCAM|NDC|ramsey | 0.98 (0.03) | 0.92 (0.02) | 1.06 (0.02) | 4.24 (0.04) | 0.60 (0.00) | 1.87 (0.03) |
| GCAM|NDC|nigem | 0.65 (0.03) | 0.69 (0.01) | 0.30 (0.01) | 2.56 (0.03) | 0.24 (0.00) | 0.62 (0.03) |
| GCAM|CP|ramsey | 0.57 (0.05) | 0.57 (0.02) | 0.56 (0.02) | 1.26 (0.04) | 0.22 (0.00) | 0.86 (0.03) |
| REMIND|NZ2050|ramsey | 1.25 (0.03) | 1.21 (0.01) | 1.17 (0.01) | 13.07 (0.09) | 1.18 (0.00) | 2.33 (0.05) |
| REMIND|NZ2050|nigem | 0.44 (0.04) | 0.70 (0.01) | -0.81 (0.01) | 6.04 (0.08) | 0.02 (0.00) | -1.15 (0.03) |
| REMIND|DT|ramsey | 1.78 (0.05) | 1.64 (0.01) | 1.76 (0.01) | 10.31 (0.09) | 1.42 (0.00) | 4.09 (0.04) |
| REMIND|DT|nigem | 1.12 (0.04) | 1.14 (0.01) | 0.14 (0.01) | 6.53 (0.06) | 0.58 (0.00) | 1.33 (0.04) |
| REMIND|NDC|ramsey | 1.16 (0.03) | 1.06 (0.01) | 1.24 (0.02) | 8.91 (0.11) | 1.05 (0.00) | 2.64 (0.03) |
| REMIND|NDC|nigem | 0.87 (0.04) | 0.86 (0.01) | 0.55 (0.01) | 6.36 (0.07) | 0.56 (0.00) | 1.16 (0.02) |
| REMIND|CP|ramsey | 0.71 (0.04) | 0.71 (0.02) | 0.70 (0.02) | 1.49 (0.05) | 0.26 (0.00) | 0.98 (0.03) |

## 9. Longer horizon (2075)

### MESSAGEix, 50-year horizon

Mean over seeds (Monte Carlo standard error). Positive = climate makes the fund worse off.

| Run | p5 FR gap (pp) | ES5 gap (pp) | Median gap (pp) | P(min FR<90%) gap (pp) | PV recovery contrib. gap (% L0) | P95 PV recovery contrib. gap (% L0) |
|---|---|---|---|---|---|---|
| NZ2050 | 1.13 (0.07) | 1.29 (0.02) | 2.90 (0.15) | 10.10 (0.21) | 1.33 (0.01) | 3.03 (0.13) |
| DT | 2.71 (0.11) | 2.78 (0.03) | 6.66 (0.19) | 4.34 (0.06) | 1.04 (0.01) | 3.30 (0.08) |
| CP | 2.21 (0.11) | 2.30 (0.02) | 5.33 (0.09) | 1.68 (0.03) | 0.43 (0.01) | 1.51 (0.07) |
