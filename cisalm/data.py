"""NGFS Phase V inputs, put on a consistent annual and unit basis.

Design choices (each answers a referee point):
* Every transition variable is measured RELATIVE TO CURRENT POLICIES of the same model and
  region. Current Policies is the climate-blind reference the market is assumed to price.
* The policy GDP loss is 1 - GDP_MER(scenario) / GDP_MER(Current Policies). Numerator and
  denominator are both at market exchange rates. The reported 'Policy Cost|GDP Loss' variable
  is not used for the model because its sign convention differs across IAMs (MESSAGEix reports
  losses as positive numbers, GCAM and REMIND as negative numbers); it is kept for a check.
* Carbon payments are (carbon price - Current Policies carbon price) x the scenario's own
  energy-and-industry CO2 (the emissions carbon prices actually fall on), divided by GDP at
  MER. They are transfers that the IAM recycles, so they are NOT part of the IAM's GDP loss
  (which is the macro cost of abatement); the two terms do not overlap.
* Every series is base-year harmonised: up to 2025 all scenarios take the Current Policies
  values, so all scenarios start from the same observed 2025.
* Five-year (and ten-year after 2060) points are linearly interpolated to annual values.
  Values after 2100 are held flat; the PV weight beyond 2100 is reported in results.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from .config import START_YEAR

DATA = Path(__file__).resolve().parents[1] / "data"
REFERENCE = "Current Policies"
MODELS = {"GCAM": "GCAM 6.0 NGFS", "MESSAGE": "MESSAGEix-GLOBIOM 2.0-M-R12-NGFS",
          "REMIND": "REMIND-MAgPIE 3.3-4.8"}
SCENARIOS = {"NZ2050": "Net Zero 2050", "B2C": "Below 2°C", "DT": "Delayed transition",
             "NDC": "Nationally Determined Contributions (NDCs)", "CP": "Current Policies",
             "FW": "Fragmented World", "LD": "Low demand"}
LAST_YEAR = START_YEAR + 160
YEARS = np.arange(START_YEAR, LAST_YEAR + 1)
GSAT = "AR6 climate diagnostics|Surface Temperature (GSAT)|MAGICCv7.5.3|{}th Percentile"


@dataclass
class ScenarioInputs:
    model: str
    region: str
    scenario: str
    years: np.ndarray
    gdp_loss: np.ndarray        # 1 - GDP_s / GDP_CP  (MER/MER)
    burden: np.ndarray          # incremental carbon payments / GDP  (MER/MER)
    carbon_price_excess: np.ndarray  # US$2010/t over Current Policies
    fossil_rel: np.ndarray      # fossil primary energy, scenario / Current Policies
    gsat: dict                  # percentile -> GSAT path (K above pre-industrial)
    reported_policy_loss: np.ndarray  # sign-normalised NGFS 'Policy Cost|GDP Loss' / GDP_MER (check only)
    real_rate_nigem: np.ndarray | None = None  # NiGEM long-term real rate deviation, pp/100

    @property
    def key(self):
        return f"{self.model}|{self.region}|{self.scenario}"


@lru_cache(maxsize=None)
def _iam() -> pd.DataFrame:
    from .download import check, ensure
    ensure()
    check()
    df = pd.read_csv(DATA / "ngfs_iam.csv", encoding="utf-8")
    df["Scenario"] = df["Scenario"].str.replace("?", "°", regex=False)
    return df


@lru_cache(maxsize=None)
def _nigem() -> pd.DataFrame:
    from .download import has_nigem
    _iam()
    if not has_nigem():
        raise FileNotFoundError("NiGEM data not present (needed only for rate_channel='nigem'). "
                                "Run `python -m cisalm.download` or import a NiGEM export.")
    df = pd.read_csv(DATA / "ngfs_nigem.csv", encoding="utf-8")
    df["Scenario"] = df["Scenario"].str.replace("?", "°", regex=False)
    return df


def _series(df, model, scenario, region, variable, years=YEARS):
    row = df[(df.Model == model) & (df.Scenario == scenario) & (df.Region == region) & (df.Variable == variable)]
    if row.empty:
        raise KeyError(f"missing {model} / {scenario} / {region} / {variable}")
    cols = [c for c in df.columns if c[:1].isdigit()]
    s = row[cols].iloc[0].astype(float).dropna()
    x = s.index.astype(int).to_numpy()
    return np.interp(years, x, s.to_numpy())          # flat beyond the last data point


def _series_h(df, model, scenario, region, variable, base_year=START_YEAR):
    """Base-year harmonised series: values up to `base_year` are taken from Current Policies,
    so every scenario starts from the same observed 2025 and diverges afterwards."""
    cols = [c for c in df.columns if c[:1].isdigit()]
    pick = lambda sc: df[(df.Model == model) & (df.Scenario == sc) & (df.Region == region) & (df.Variable == variable)]
    rs, rc = pick(scenario), pick(REFERENCE)
    if rs.empty or rc.empty:
        raise KeyError(f"missing {model} / {scenario} / {region} / {variable}")
    s = rs[cols].iloc[0].astype(float)
    c = rc[cols].iloc[0].astype(float)
    early = s.index.astype(int) <= base_year
    s[early] = c[early]
    s = s.dropna()
    return np.interp(YEARS, s.index.astype(int).to_numpy(), s.to_numpy())


def region_name(model: str, region: str) -> str:
    return "World" if region == "World" else f"{MODELS[model]}|{region}"


def load(model: str = "MESSAGE", scenario: str = "DT", region: str = "World") -> ScenarioInputs:
    df = _iam()
    m, s, reg = MODELS[model], SCENARIOS[scenario], region_name(model, region)
    # Base-year harmonisation: 2025 has happened and is common to every scenario, but some
    # IAMs already let scenarios diverge at their 2025 point (e.g. REMIND Net Zero 2050 has a
    # US$98/t carbon price in 2025 against US$11/t under Current Policies).
    get = lambda sc, v, r=reg: _series_h(df, m, sc, r, v)
    gdp_s = get(s, "GDP|MER|Counterfactual without damage")
    gdp_c = get(REFERENCE, "GDP|MER|Counterfactual without damage")
    em = "Emissions|CO2|Energy and Industrial Processes"
    price_x = get(s, "Price|Carbon") - get(REFERENCE, "Price|Carbon")
    # additional carbon payments caused by the scenario's higher price, on its own emissions
    pay_x = price_x * np.maximum(get(s, em), 0) / 1000                      # US$bn
    fossil = lambda sc: sum(get(sc, f"Primary Energy|{f}") for f in ("Coal", "Oil", "Gas"))
    rep = _series(df, m, s, reg, "Policy Cost|GDP Loss")
    rep = rep if model == "MESSAGE" else -rep        # normalise to "positive = loss"
    gsat = {p: _series(df, m, s, "World", GSAT.format(p)) for p in ("5.0", "50.0", "95.0")}
    out = ScenarioInputs(
        model=model, region=region, scenario=scenario, years=YEARS,
        gdp_loss=1 - gdp_s / gdp_c,
        burden=pay_x / gdp_s,
        carbon_price_excess=price_x,
        fossil_rel=fossil(s) / fossil(REFERENCE),
        gsat=gsat,
        reported_policy_loss=rep / gdp_s,
    )
    from .download import has_nigem
    if region == "India" and has_nigem():
        out.real_rate_nigem = nigem_real_rate(model, scenario)
    return out


def nigem_real_rate(model: str, scenario: str) -> np.ndarray:
    """NiGEM India long-term real rate, transition-only deviation from baseline (decimal)."""
    if scenario == "CP":
        return np.zeros(len(YEARS))
    df = _nigem()
    return _series(df, f"NiGEM NGFS v1.24.2[{MODELS[model]}]", SCENARIOS[scenario],
                   "NiGEM NGFS v1.24.2|India", "Long term real interest rate ; %(transition)") / 100


def available(region: str = "World"):
    df = _iam()
    out = []
    for mk, m in MODELS.items():
        regs = set(df[df.Model == m].Region)
        if region_name(mk, region) in regs:
            out.append(mk)
    return out


def recognition_year(inp: ScenarioInputs, threshold: float) -> int:
    """First year the incremental carbon price exceeds `threshold` US$/t (data-driven)."""
    idx = np.nonzero(inp.carbon_price_excess > threshold)[0]
    return int(inp.years[idx[0]]) if len(idx) else -1
