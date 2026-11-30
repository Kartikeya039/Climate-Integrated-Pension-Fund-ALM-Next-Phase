"""Chronic physical damage functions, applied to NGFS GSAT paths.

NGFS Phase V chronic-damage variables rest on Kotz, Levermann & Wenz (2024, Nature), retracted
on 3 December 2025, and no NGFS replacement had been published when this code was written.
CI-SALM therefore uses an ENSEMBLE of published damage functions applied to the GSAT path of
each scenario. Damages are measured relative to 2025 warming, because damage already realised
is part of today's GDP and prices.

D(T) is the fractional GDP LEVEL loss relative to a no-further-warming counterfactual.

Coefficients (VERIFY against the original papers before publication; see docs/METHODOLOGY.md):
  dice2023        D = a T^2, a = 0.003467        Barrage & Nordhaus (2024, PNAS), DICE-2023
  howard_sterner  D = a T^2, a = 0.007438        Howard & Sterner (2017, Env. Res. Econ.), preferred
                                                  non-catastrophic specification
  bilal_kanzig    D = 1 - exp(-b dT), b = 0.12   Bilal & Kanzig (2024, NBER WP 32450): ~12% GDP per +1K
                                                  global temperature, treated as a permanent level loss
                                                  (an upper bound; the paper's estimate is contested)
  zero            no chronic damage (transition-only comparison with paper v1)
"""
import numpy as np

DAMAGE_FUNCTIONS = {
    "zero": lambda T, T0: np.zeros_like(T),
    "dice2023": lambda T, T0: 0.003467 * (T ** 2 - T0 ** 2),
    "howard_sterner": lambda T, T0: 0.007438 * (T ** 2 - T0 ** 2),
    "bilal_kanzig": lambda T, T0: 1 - np.exp(-0.12 * (T - T0)),
}


def damage_path(gsat: np.ndarray, fn: str, region_mult: float = 1.0) -> np.ndarray:
    """Fractional GDP level loss path relative to 2025 warming, floored at 0 and capped at 0.9."""
    T0 = gsat[0]
    d = DAMAGE_FUNCTIONS[fn](gsat, T0) * region_mult
    return np.clip(d, 0.0, 0.9)
