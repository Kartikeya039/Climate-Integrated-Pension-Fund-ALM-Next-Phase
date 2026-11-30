"""Economic scenario generator: real term structure and inflation expectations.

Real short rate (P):  r_{t+1} = r_t + kappa (m_{t+1} - r_t) + sigma_r e
Real short rate (Q):  the same with anchor m + delta, delta set by the 10y term premium.
Closed-form real zero-coupon bond price for a deterministic anchor path m:

  log P(t, tau) = -B_tau r_t - kappa * sum_{i=1}^{tau-1} B_{tau-i} m^Q_{t+i} + 0.5 sigma_r^2 sum_{k=1}^{tau-1} B_k^2
  B_k = (1 - (1-kappa)^k) / kappa

The anchor path is the market's BELIEF: the reference r* before climate recognition, the
scenario's r* path after it. Bonds and liabilities are both priced from this curve, so their
rate sensitivities are mutually consistent (no stand-alone duration approximations).

Inflation: pi_t = core_t + climate impulse_t, core AR(1). Expected cumulative inflation
  E_t sum_{j=1}^{tau} pi_{t+j} = tau pi_bar + (core_t - pi_bar) phi (1-phi^tau)/(1-phi) + believed impulses
Nominal log price = real log price - expected cumulative inflation - irp * tau
(inflation convexity is ignored; it is below 1bp at these volatilities).
"""
from __future__ import annotations

import numpy as np

from .config import Market


class TermStructure:
    def __init__(self, m: Market, K: int):
        self.m, self.K = m, K
        k = np.arange(K + 1)
        self.phi = 1 - m.kappa
        self.B = (1 - self.phi ** k) / m.kappa
        B2 = np.r_[0.0, np.cumsum(self.B[1:] ** 2)]                 # sum_{j=1}^{k} B_j^2
        self.conv = 0.5 * m.sigma_r ** 2 * np.r_[0.0, B2[:-1]]       # sum_{j=1}^{k-1}
        sB = np.r_[0.0, np.cumsum(self.B[1:])]                       # sum_{j=1}^{k} B_j
        self.sumB = np.r_[0.0, sB[:-1]]                             # sum_{j=1}^{k-1} B_j
        tau = 10
        self.delta = (m.term_premium_10y * tau + self.conv[tau]) / (m.kappa * self.sumB[tau])
        self.C_ref = m.kappa * (m.r_bar + self.delta) * self.sumB    # constant-anchor part
        pk = self.phi_pi = m.phi_pi
        self.infl_persist = pk * (1 - pk ** k) / (1 - pk)

    def anchor_conv(self, dm: np.ndarray, t: int) -> np.ndarray:
        """kappa * sum_{i=1}^{tau-1} B_{tau-i} dm_{t+i}, for tau = 0..K (dm indexed by year from 0)."""
        a = np.zeros(self.K + 1)
        seg = dm[t + 1: t + 1 + self.K]
        a[1:1 + len(seg)] = seg
        if len(seg) < self.K:
            a[1 + len(seg):] = dm[-1]
        return self.m.kappa * np.convolve(a, self.B)[: self.K + 1]

    def impulse_cum(self, c: np.ndarray, t: int) -> np.ndarray:
        """sum_{i=1}^{tau} c_{t+i}, tau = 0..K."""
        seg = np.zeros(self.K)
        s = c[t + 1: t + 1 + self.K]
        seg[: len(s)] = s
        return np.r_[0.0, np.cumsum(seg)]

    def log_real(self, r, C_extra, taus=None):
        """log real ZCB prices. r: (N,), C_extra: (N, K+1) or (K+1,) believed-anchor term."""
        B = self.B if taus is None else self.B[taus]
        Cr = self.C_ref if taus is None else self.C_ref[taus]
        cv = self.conv if taus is None else self.conv[taus]
        return -np.outer(r, B) - Cr - C_extra + cv

    def exp_infl(self, core, I_extra, taus):
        m = self.m
        taus = np.asarray(taus)
        return taus * m.pi_bar + np.outer(core - m.pi_bar, self.infl_persist[taus]) + I_extra
