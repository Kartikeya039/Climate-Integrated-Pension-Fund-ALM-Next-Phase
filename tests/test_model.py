"""Unit and property tests for CI-SALM v2.  Run:  python -m pytest -q"""
import numpy as np
import pytest

from cisalm import climate, data, experiments, metrics, validation
from cisalm.config import ALL_CHANNELS, default_config
from cisalm.esg import TermStructure
from cisalm.liabilities import Plan
from cisalm.model import Draws, _poisson_count, simulate
from cisalm.stress import instantaneous


@pytest.fixture(scope="module")
def small():
    cfg = default_config().copy(sim__n_paths=1500)
    K = cfg.sim.max_maturity
    return cfg, TermStructure(cfg.market, K), Plan.build(cfg.fund, cfg.market, K), Draws.generate(cfg, 5)


# ── data ────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("model", ["GCAM", "MESSAGE", "REMIND"])
@pytest.mark.parametrize("scen", ["NZ2050", "B2C", "DT", "NDC", "CP"])
def test_harmonised_to_2025(model, scen):
    inp = data.load(model, scen)
    assert abs(inp.gdp_loss[0]) < 1e-12 and abs(inp.burden[0]) < 1e-12
    assert abs(inp.fossil_rel[0] - 1) < 1e-12
    assert np.all(np.abs(inp.burden) < 0.10), "carbon payments above 10% of GDP: unit error?"
    if scen == "CP":
        assert np.allclose(inp.gdp_loss, 0) and np.allclose(inp.burden, 0) and np.allclose(inp.fossil_rel, 1)


def test_policy_loss_sign_normalised():
    """The reported NGFS policy loss, after sign normalisation, agrees with the MER GDP ratio for MESSAGEix."""
    inp = data.load("MESSAGE", "DT")
    i = 2050 - 2025
    assert inp.reported_policy_loss[i] > 0
    assert abs(inp.reported_policy_loss[i] - inp.gdp_loss[i]) < 0.002


def test_recognition_is_data_driven():
    assert data.recognition_year(data.load("MESSAGE", "DT"), 10.0) >= 2030
    assert data.recognition_year(data.load("MESSAGE", "NZ2050"), 10.0) <= 2027
    assert data.recognition_year(data.load("MESSAGE", "CP"), 10.0) == -1


# ── term structure ──────────────────────────────────────────────────────────
def test_zcb_closed_form_matches_monte_carlo():
    cfg = default_config()
    m = cfg.market
    ts = TermStructure(m, 30)
    tau, N = 10, 400_000
    rng = np.random.default_rng(0)
    r = np.full(N, m.r0)
    disc = np.zeros(N)
    mq = m.r_bar + ts.delta
    for _ in range(tau):
        disc += r
        r = r + m.kappa * (mq - r) + m.sigma_r * rng.standard_normal(N)
    mc = np.exp(-disc).mean()
    cf = np.exp(ts.log_real(np.array([m.r0]), np.zeros((1, 31)))[0, tau])
    assert abs(mc / cf - 1) < 2e-3


def test_term_premium_calibrated():
    cfg = default_config()
    m = cfg.market
    ts = TermStructure(m, 30)
    r = np.array([m.r_bar])
    y10 = -ts.log_real(r, np.zeros((1, 31)))[0, 10] / 10
    exp_short = m.r_bar
    assert abs((y10 - exp_short) - m.term_premium_10y) < 1e-4


# ── liabilities and ESG validation ──────────────────────────────────────────
def test_liability_quantities_plausible():
    v = validation.liability_checks()
    assert 18 < v["life_expectancy_at_retirement"] < 25
    assert 12 < v["macaulay_duration"] < 22
    assert v["short_rate_sensitivity_years"] < v["macaulay_duration"]


def test_esg_moments_within_targets():
    v = validation.esg_moments(N=5000)
    bad = [k for k, x in v.items() if x["ok"] is False]
    assert not bad, f"ESG moments outside target ranges: {bad}"


# ── simulation properties ───────────────────────────────────────────────────
def test_no_channels_equals_reference(small):
    cfg, ts, plan, dr = small
    ref = simulate(cfg, climate.build(cfg, None), dr, ts, plan)
    off = cfg.copy(channels=frozenset())
    sc = simulate(off, climate.build(off, data.load("MESSAGE", "NZ2050")), dr, ts, plan)
    assert np.allclose(ref["fr"], sc["fr"])


def test_seed_reproducible(small):
    cfg, ts, plan, _ = small
    a = simulate(cfg, climate.build(cfg, data.load("MESSAGE", "DT")), Draws.generate(cfg, 9), ts, plan)
    b = simulate(cfg, climate.build(cfg, data.load("MESSAGE", "DT")), Draws.generate(cfg, 9), ts, plan)
    assert np.array_equal(a["fr"], b["fr"])


def test_transition_hurts_in_every_model():
    cfg = default_config()
    for m in ("GCAM", "MESSAGE", "REMIND"):
        for s in ("NZ2050", "B2C", "DT"):
            st = instantaneous(cfg, climate.build(cfg, data.load(m, s)), physical_too=False)
            assert st["equity_change_pct"] < 0 and st["fr_change_pp"] < 0, (m, s, st)


def test_acute_excess_is_zero_without_extra_warming():
    cfg = default_config()
    cp = climate.build(cfg, data.load("MESSAGE", "CP"))
    assert cp.acute_lambda[0] == 0.0 and np.all(cp.acute_lambda >= 0)


def test_poisson_counts():
    u = np.random.default_rng(1).random(200_000)
    for lam in (0.05, 0.4, 1.5):
        assert abs(_poisson_count(u, lam).mean() - lam) < 0.02


def test_nature_is_a_level_not_a_growth_drag():
    cfg = default_config().copy(nature__level_2030=0.023)
    cp = climate.build(cfg.copy(channels=ALL_CHANNELS - {"chronic"}), data.load("MESSAGE", "DT"))
    l = cp.l_nature
    assert abs(l[5] - 0.023) < 1e-12 and np.allclose(l[5:], 0.023)


def test_damage_relative_to_2025():
    cfg = default_config()
    cp = climate.build(cfg, data.load("REMIND", "CP"))
    assert cp.l_phys[0] == 0 and cp.l_phys[30] > 0


def test_shapley_efficiency():
    cfg = default_config()
    sh = experiments.shapley(cfg, scenario="DT", n_seeds=1, n_paths=600, metric_keys=("p5",), log=lambda s: None)
    total = sum(v["p5"] for v in sh["shapley"].values())
    assert abs(total - sh["total"]["p5"]) < 1e-9


def test_gap_sign_convention():
    ref = {k: 1.0 for k in metrics.ALL}
    worse = {k: (2.0 if k in metrics.HIGHER_IS_WORSE else 0.5) for k in metrics.ALL}
    assert all(v > 0 for v in metrics.gap(ref, worse).values())
