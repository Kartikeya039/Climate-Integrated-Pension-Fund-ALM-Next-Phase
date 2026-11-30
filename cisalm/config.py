"""All model parameters, in one place, with their basis.

Every quantity is REAL (in 2025 prices) unless its name says otherwise. Inflation is
modelled explicitly so that nominal assets can be converted to real returns.

Each parameter carries a `basis` tag in PARAMETER_SOURCES:
  "estimated"  taken from data or a published estimate
  "literature" a published range, central value chosen within it
  "judgement"  no adequate evidence; varied in the sensitivity analysis
The table is reproduced in docs/METHODOLOGY.md and results/parameter_table.csv.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field, asdict, replace

START_YEAR = 2025


@dataclass
class Market:
    # Real short rate, discrete-time Vasicek (AR(1)) under P
    r0: float = 0.015            # initial real short rate
    r_bar: float = 0.010         # long-run real neutral rate r*
    kappa: float = 0.15          # mean reversion per year
    sigma_r: float = 0.010       # annual vol of the real short rate
    term_premium_10y: float = 0.005   # real 10y term premium; sets the market price of rate risk
    # Inflation, AR(1)
    pi0: float = 0.025
    pi_bar: float = 0.020
    phi_pi: float = 0.60
    sigma_pi: float = 0.010
    infl_risk_premium: float = 0.0025  # per year of maturity, nominal over real
    # Equity (log returns)
    erp: float = 0.045           # arithmetic equity risk premium over the real short rate
    sigma_e: float = 0.17
    g_div: float = 0.020         # real growth of aggregate dividends (= real GDP growth) for PV weights
    # Real wage growth (productivity)
    g_w: float = 0.010
    sigma_w: float = 0.010
    # Credit
    credit_spread: float = 0.012
    credit_exp_loss: float = 0.003
    # Correlations of the innovations (equity, rate, inflation, wage)
    corr: tuple = ((1.00, -0.10, -0.15, 0.20),
                   (-0.10, 1.00, 0.20, 0.10),
                   (-0.15, 0.20, 1.00, 0.30),
                   (0.20, 0.10, 0.30, 1.00))


@dataclass
class Fund:
    # Portfolio (rebalanced annually)
    w_equity: float = 0.50
    w_nominal: float = 0.15
    w_index_linked: float = 0.25
    w_credit: float = 0.10
    fossil_share: float = 0.045      # share of the equity portfolio in fossil-fuel producers
    mat_nominal: int = 20
    mat_index_linked: int = 20
    mat_credit: int = 10
    # Plan design
    entry_age: int = 25
    retire_age: int = 65
    max_age: int = 110
    accrual: float = 1 / 60
    indexation: str = "cpi"          # "cpi" full indexation; "conditional" Dutch-style
    cond_index_threshold: float = 1.05   # below this funding ratio, indexation is withheld
    salary_projection: bool = True   # projected unit credit (actives' benefits move with wages)
    # Funding policy
    fr0: float = 1.00
    recovery_years: int = 10
    contribution_cap: float = 0.10   # max recovery contribution as a share of payroll
    surplus_threshold: float = 1.20  # above this funding ratio the sponsor takes a contribution holiday
    # (surplus above the threshold is amortised over recovery_years, up to the normal cost)
    # Mortality, Gompertz-Makeham mu_x = A + B c^x
    gm_A: float = 0.0002
    gm_B: float = 0.000008
    gm_c: float = 1.11


@dataclass
class Transition:
    theta_E: float = 0.30            # share of incremental carbon payments borne by shareholders
    profit_share: float = 0.10       # corporate profits / GDP
    eps_gdp_profit: float = 1.0      # elasticity of profits to the policy GDP loss
    eps_gdp_wage: float = 1.0        # elasticity of real wages to the policy GDP loss
    prior_priced: float = 0.0        # share of the scenario already priced before recognition
    recog_threshold: float = 10.0    # US$/tCO2 incremental carbon price that marks recognition
    recog_halfwidth: int = 1         # recognition drawn uniformly in [detected-h, detected+h]
    credit_beta: float = 0.10        # credit value loss per unit equity loss
    vol_kick: float = 2.5            # equity vol multiplier per unit jump: sigma*(1+vol_kick*|J|)
    vol_halflife: float = 1.0        # years
    rate_channel: str = "ramsey"     # "ramsey" | "zero" | "fixed_chi" | "nigem"
    ies_inv: float = 1.0             # 1/IES in the Ramsey rule  dr* = (1/IES) dg
    chi: float = 0.30                # only for rate_channel="fixed_chi" (paper v1 spec)
    infl_passthrough: float = 1.0    # price-level rise per unit carbon cost / GDP


@dataclass
class Physical:
    damage_fn: str = "howard_sterner"   # see physical.DAMAGE_FUNCTIONS
    gsat_pctl: str = "50.0"             # GSAT percentile path: "5.0", "50.0", "95.0"
    eps_profit: float = 1.0
    eps_wage: float = 1.0
    infl_passthrough: float = 0.5       # price-level rise per unit damage
    region_mult: float = 1.0            # regional damage relative to world (India variant > 1)
    recog_window: tuple = (2030, 2040)  # market recognition of chronic damages (uniform)
    prior_priced: float = 0.0
    # Acute: compound Poisson on equity, frequency rising with warming
    acute_lambda0: float = 0.5          # material events per year at 2025 warming; only the
                                        # warming-driven EXCESS, lambda0*(2^(d*dT)-1), is simulated
    acute_double_per_K: float = 1.0     # frequency doubles per +1K
    acute_median: float = 0.003         # median equity loss per event (diversified world portfolio)
    acute_sigma: float = 1.0            # lognormal shape
    acute_concentration: float = 1.0    # home-bias concentration factor
    heat_mort_per_K: float = 0.02       # proportional rise in q_x (x>=65) per +1K above 2025


@dataclass
class Nature:
    level_2030: float = 0.0             # GDP level loss by 2030 (World Bank partial collapse: 0.023)
    overlap_with_physical: float = 0.5  # share of the nature loss already in the damage function


@dataclass
class Sim:
    n_paths: int = 10_000
    horizon: int = 30
    n_seeds: int = 20
    seed0: int = 1042
    max_maturity: int = 90


@dataclass
class Config:
    market: Market = field(default_factory=Market)
    fund: Fund = field(default_factory=Fund)
    transition: Transition = field(default_factory=Transition)
    physical: Physical = field(default_factory=Physical)
    nature: Nature = field(default_factory=Nature)
    sim: Sim = field(default_factory=Sim)
    channels: frozenset = frozenset()   # filled by default_channels()

    def copy(self, **changes) -> "Config":
        c = copy.deepcopy(self)
        for k, v in changes.items():
            block, _, name = k.partition("__")
            if name:
                setattr(getattr(c, block), name, v)
            else:
                setattr(c, block, v)
        return c

    def as_dict(self):
        d = asdict(self)
        d["channels"] = sorted(self.channels)
        return d


ALL_CHANNELS = frozenset({
    "repricing",      # broad equity repricing at transition recognition
    "fossil",         # stranded fossil-fuel volumes
    "credit",         # credit value loss
    "turbulence",     # post-jump volatility
    "rates",          # neutral real rate response
    "inflation",      # climate inflation impulse
    "wages",          # wage-linked liabilities
    "chronic",        # chronic physical damage (profits, wages, growth)
    "acute",          # acute physical shocks
    "mortality",      # heat mortality on pensioners
    "nature",         # nature-loss level shift (off unless Nature.level_2030 > 0)
})

# Channel groups used for the Shapley decomposition (2^7 = 128 runs)
CHANNEL_GROUPS = {
    "Transition repricing (equity, fossil, credit)": {"repricing", "fossil", "credit"},
    "Turbulence": {"turbulence"},
    "Neutral-rate response": {"rates"},
    "Inflation impulse": {"inflation"},
    "Wage-linked liabilities": {"wages"},
    "Physical damage (chronic + acute)": {"chronic", "acute", "nature"},
    "Heat mortality": {"mortality"},
}


def default_config() -> Config:
    return Config(channels=ALL_CHANNELS)


def india_config() -> Config:
    """Stylised Indian DB fund: domestic-debt heavy, Indian macro levels, India IAM region.

    Asset mix is EPFO-like in spirit (mostly government and corporate debt, a small equity
    sleeve via index ETFs). Macro levels follow RBI targets; all values are illustrative.
    """
    c = default_config()
    c.market = replace(c.market, r0=0.025, r_bar=0.020, pi0=0.040, pi_bar=0.040, sigma_pi=0.015,
                       erp=0.050, sigma_e=0.22, g_w=0.030, sigma_w=0.015, credit_spread=0.015,
                       credit_exp_loss=0.004)
    c.fund = replace(c.fund, w_equity=0.15, w_nominal=0.60, w_index_linked=0.0, w_credit=0.25,
                     fossil_share=0.10, mat_nominal=15, mat_credit=7, retire_age=58,
                     gm_A=0.0005, gm_B=0.00005, gm_c=1.10)
    c.physical = replace(c.physical, region_mult=1.6, acute_concentration=4.0, heat_mort_per_K=0.04)
    return c


# ── Parameter provenance (written to docs and results) ───────────────────────
PARAMETER_SOURCES = {
    "market.r_bar": ("estimated", "Holston-Laubach-Williams / NY Fed r* estimates for advanced economies ~0.5-1.5% (2024-26); 30y TIPS ~2.5-3% includes term premium"),
    "market.r0": ("estimated", "US/UK/euro real policy rates 2025 ~1-2%"),
    "market.kappa": ("estimated", "half-life ~4.3 years, typical of annual real-rate AR(1) fits"),
    "market.sigma_r": ("estimated", "annual s.d. of changes in 10y real yields ~0.8-1.2pp"),
    "market.term_premium_10y": ("literature", "ACM / Kim-Wright term premium estimates, 0-1%"),
    "market.pi_bar": ("estimated", "central-bank targets (2%)"),
    "market.phi_pi": ("estimated", "AR(1) of annual CPI inflation in G7, 0.5-0.7"),
    "market.sigma_pi": ("estimated", "annual inflation innovation s.d. ~1pp"),
    "market.infl_risk_premium": ("literature", "breakeven decompositions, 0-0.5%"),
    "market.erp": ("literature", "Dimson-Marsh-Staunton world equity premium over bills ~4-5% arithmetic"),
    "market.sigma_e": ("estimated", "MSCI ACWI annual volatility 15-20%"),
    "market.g_w": ("estimated", "OECD long-run real wage / productivity growth ~1%"),
    "market.credit_spread": ("estimated", "IG corporate OAS ~1-1.5%"),
    "market.credit_exp_loss": ("estimated", "Moody's IG default x LGD ~0.2-0.4%/yr"),
    "fund.w_*": ("judgement", "stylised open DB fund, interest-rate hedge ratio ~55%"),
    "fund.fossil_share": ("estimated", "MSCI ACWI energy sector weight ~4.5% (2026 factsheet)"),
    "fund.gm_*": ("judgement", "Gompertz-Makeham fitted to give e65 ~ 21 years"),
    "fund.recovery_years": ("judgement", "typical regulatory recovery periods 7-15 years"),
    "fund.contribution_cap": ("judgement", "sponsor affordability limit"),
    "transition.theta_E": ("judgement", "cost incidence on shareholders; EU ETS evidence of high pass-through to customers (Hengge et al. 2023; Bushnell et al. 2013)"),
    "transition.profit_share": ("estimated", "corporate profits ~10% of GDP"),
    "transition.eps_gdp_profit": ("judgement", "unit elasticity = constant profit share"),
    "transition.prior_priced": ("judgement", "0 = market prices the climate-blind reference; varied 0-0.5"),
    "transition.recog_threshold": ("judgement", "carbon price signal that markets cannot ignore"),
    "transition.credit_beta": ("judgement", "between PRI IPR (~0.01) and Merton-type IG sensitivity (~0.2-0.3)"),
    "transition.vol_kick": ("judgement", "a 20% equity fall raises vol by ~50% (2008, 2020 realised vol)"),
    "transition.ies_inv": ("literature", "Ramsey rule, 1/IES between 0.5 and 2"),
    "transition.infl_passthrough": ("literature", "carbon cost pass-through to prices close to full (Konradt & Weder di Mauro 2023: small CPI effects)"),
    "physical.damage_fn": ("literature", "ensemble: DICE-2023, Howard-Sterner 2017, Bilal-Kanzig 2024 (see physical.py)"),
    "physical.region_mult": ("judgement", "India: hotter baseline, larger marginal damages (Burke et al. 2015 shape)"),
    "physical.recog_window": ("judgement", "chronic damages recognised as warming becomes evident"),
    "physical.acute_*": ("judgement", "EM-DAT / Swiss Re sigma order of magnitude; IPCC AR6 WG1 ch.11 frequency scaling"),
    "physical.heat_mort_per_K": ("literature", "Carleton et al. 2022 QJE, ~1-2% of elderly mortality per K (world); higher for India"),
    "nature.level_2030": ("literature", "World Bank (Johnson et al. 2021) partial ecosystem collapse: -2.3% world GDP in 2030, a LEVEL loss"),
}
