"""Deterministic climate paths for one scenario, and how the market prices them.

Every channel is expressed as a fractional LEVEL loss path l_t relative to the climate-blind
reference (Current Policies, no physical damage). Pricing follows one rule for every channel
and every scenario, so Orderly and Disorderly differ only through the NGFS data:

  before recognition  the market prices the realised level: log((1-p)(1 - l_t) + p M_t)
  after recognition   the market prices the whole expected path: log(M_t)
  M_t = PV-weighted average of (1 - l_s) for s >= t, discount (1+g)/(1+r_bar+erp)

p is the share of the scenario already priced (Transition.prior_priced). The jump at
recognition is therefore an outcome of the data and of p, not a free "surprise" multiplier.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import Config, START_YEAR
from .data import ScenarioInputs, recognition_year
from .physical import damage_path


@dataclass
class ClimatePaths:
    name: str
    years: np.ndarray
    l_broad: np.ndarray      # broad equity profit loss (transition)
    l_fossil: np.ndarray     # fossil-sleeve volume loss
    l_phys: np.ndarray       # chronic physical damage (GDP level), region-adjusted
    l_nature: np.ndarray     # nature-loss level shift
    l_wage: np.ndarray       # real wage level loss (realised, all channels on)
    dr_star_trans: np.ndarray
    dr_star_phys: np.ndarray
    infl_trans: np.ndarray   # inflation impulse (price-level change per year)
    infl_phys: np.ndarray
    gsat: np.ndarray
    tau_T: tuple             # (first, last) transition recognition year, (-1,-1) = never
    tau_P: tuple
    acute_lambda: np.ndarray
    mort_mult: np.ndarray    # multiplier on q_x for pensioners

    @staticmethod
    def zero(cfg: Config, n_years: int = 161) -> "ClimatePaths":
        z = np.zeros(n_years)
        return ClimatePaths("reference", np.arange(START_YEAR, START_YEAR + n_years), z, z, z, z, z, z, z, z, z,
                            z, (-1, -1), (-1, -1), z, np.ones(n_years))


def pv_avg(x: np.ndarray, q: float) -> np.ndarray:
    """M_t = sum_{s>=t} q^(s-t) x_s / sum q^(s-t), with x held flat after the last point."""
    n = len(x)
    out = np.empty(n)
    tail = q / (1 - q)
    acc_num, acc_den = x[-1] * (1 + tail), 1 + tail
    out[-1] = acc_num / acc_den
    for t in range(n - 2, -1, -1):
        acc_num = x[t] + q * acc_num
        acc_den = 1 + q * acc_den
        out[t] = acc_num / acc_den
    return out


def ramsey_dr(l_gdp: np.ndarray, ies_inv: float, window: int = 10) -> np.ndarray:
    """Neutral-rate change from the Ramsey rule, using expected growth over the next decade."""
    lg = np.log(np.clip(1 - l_gdp, 1e-6, None))
    fwd = np.r_[lg[window:], np.full(window, lg[-1])]
    return ies_inv * (fwd - lg) / window


def build(cfg: Config, inp: ScenarioInputs | None) -> ClimatePaths:
    if inp is None:
        return ClimatePaths.zero(cfg)
    tr, ph, na = cfg.transition, cfg.physical, cfg.nature
    ch = cfg.channels
    n = len(inp.years)
    yrs = inp.years

    # Transition: profit loss = macro channel + carbon payments borne by shareholders
    l_broad = tr.eps_gdp_profit * inp.gdp_loss + tr.theta_E * inp.burden / tr.profit_share
    l_fossil = np.clip(1 - inp.fossil_rel, -0.5, 0.99)

    # Physical (chronic), on the chosen GSAT percentile path
    gsat = inp.gsat[ph.gsat_pctl]
    D = damage_path(gsat, ph.damage_fn, ph.region_mult)

    # Nature: World Bank level loss reached by 2030, then permanent (a LEVEL, not a growth drag)
    ramp = np.clip((yrs - START_YEAR) / 5.0, 0, 1)
    overlap = na.overlap_with_physical if "chronic" in ch and ph.damage_fn != "zero" else 0.0
    l_nat = na.level_2030 * (1 - overlap) * ramp

    use = lambda c, x: x if c in ch else np.zeros(n)
    l_broad_u, l_fossil_u = use("repricing", l_broad), use("fossil", l_fossil)
    D_u, l_nat_u = use("chronic", D), use("nature", l_nat)

    l_gdp_trans = inp.gdp_loss
    l_wage = use("wages", tr.eps_gdp_wage * l_gdp_trans + ph.eps_wage * D_u + l_nat_u)

    # Neutral real rate
    if tr.rate_channel == "ramsey":
        dr_T = ramsey_dr(l_gdp_trans, tr.ies_inv)
        dr_P = ramsey_dr(D_u + l_nat_u, tr.ies_inv)
    elif tr.rate_channel == "zero":
        dr_T, dr_P = np.zeros(n), np.zeros(n)
    elif tr.rate_channel == "fixed_chi":
        dr_T, dr_P = tr.chi * inp.burden, np.zeros(n)
    elif tr.rate_channel == "nigem":
        if inp.real_rate_nigem is None:
            raise ValueError("NiGEM real-rate channel is only available for the India region")
        dr_T, dr_P = inp.real_rate_nigem, ramsey_dr(D_u + l_nat_u, tr.ies_inv)
    else:
        raise ValueError(tr.rate_channel)
    dr_T, dr_P = use("rates", dr_T), use("rates", dr_P)

    # Inflation impulses: price level rises with the carbon cost share and with damages
    burden_level = np.clip(inp.burden, 0, None)
    infl_T = use("inflation", tr.infl_passthrough * np.diff(np.r_[0.0, burden_level]))
    infl_P = use("inflation", ph.infl_passthrough * np.diff(np.r_[0.0, D_u]))

    # Recognition windows
    det = recognition_year(inp, tr.recog_threshold)
    tau_T = (-1, -1) if det < 0 else (max(START_YEAR, det - tr.recog_halfwidth), det + tr.recog_halfwidth)
    tau_P = ph.recog_window if ("chronic" in ch or "nature" in ch) else (-1, -1)

    # Only the EXCESS frequency caused by warming since 2025: disasters at today's climate are
    # already part of the historical return distribution used by the reference ALM.
    dT = np.clip(gsat - gsat[0], 0, None)
    lam = use("acute", ph.acute_lambda0 * (2 ** (ph.acute_double_per_K * dT) - 1))
    mort = 1 + (ph.heat_mort_per_K * np.clip(gsat - gsat[0], 0, None) if "mortality" in ch else 0)

    return ClimatePaths(inp.key, yrs, l_broad_u, l_fossil_u, D_u, l_nat_u, l_wage, dr_T, dr_P,
                        infl_T, infl_P, gsat, tau_T, tau_P, lam, np.asarray(mort, float) * np.ones(n))


def equity_factors(cp: ClimatePaths, cfg: Config):
    """Log price factors (pre-, post-recognition) for each equity component, by year.

    Returns dict name -> (pre, post, which_recognition), arrays over cp.years.
    """
    mk = cfg.market
    q = (1 + mk.g_div) / (1 + mk.r_bar + mk.erp)
    out = {}
    specs = {"broad": (cp.l_broad, "T", cfg.transition.prior_priced),
             "fossil": (cp.l_fossil, "T", cfg.transition.prior_priced),
             "phys": (cp.l_phys, "P", cfg.physical.prior_priced),
             "nature": (cp.l_nature, "P", cfg.physical.prior_priced)}
    for name, (l, which, p) in specs.items():
        keep = np.clip(1 - l, 0.01, None)
        M = pv_avg(keep, q)
        pre = np.log((1 - p) * keep + p * M)
        post = np.log(M)
        out[name] = (pre, post, which)
    return out
