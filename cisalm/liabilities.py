"""Open, stationary defined-benefit plan with explicit membership and mortality.

Members join at `entry_age`, accrue `accrual` x salary per year of service, retire at
`retire_age` and receive a life pension indexed to prices (full or conditional indexation).
Salaries follow the economy-wide real wage index W_t. Mortality is Gompertz-Makeham; a
multiplier on pensioner q_x carries the heat-mortality channel.

Liabilities are the market value of accrued benefits:
  actives:    projected unit credit (salary projected at the valuation real wage growth g_w)
  pensioners: real pension x life annuity priced on the real zero-coupon curve
so the liability's sensitivity to rates follows from the cash-flow profile, not an assumed
duration. Benefit outgo, normal cost and payroll are produced for the cash-flow roll-forward.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import Fund, Market


def gm_q(f: Fund, ages: np.ndarray) -> np.ndarray:
    c = f.gm_c
    hazard = f.gm_A + f.gm_B * c ** ages * (c - 1) / np.log(c)
    return 1 - np.exp(-hazard)


@dataclass
class Plan:
    ages: np.ndarray
    n: np.ndarray            # stationary membership by age (entry cohort = 1)
    act: np.ndarray          # boolean mask of active ages
    q: np.ndarray
    K: int
    f: Fund
    g_w: float

    @classmethod
    def build(cls, f: Fund, m: Market, K: int) -> "Plan":
        ages = np.arange(f.entry_age, f.max_age + 1)
        q = gm_q(f, ages)
        q[-1] = 1.0
        n = np.r_[1.0, np.cumprod(1 - q[:-1])]
        return cls(ages, n, ages < f.retire_age, q, K, f, m.g_w)

    # survival kpx for every age, k = 0..K-1, with pensioner mortality multiplied by `mult`
    def survival(self, mult: float = 1.0) -> np.ndarray:
        q = self.q.copy()
        q[~self.act] = np.minimum(q[~self.act] * mult, 1.0)
        q[-1] = 1.0
        X = len(self.ages)
        S = np.zeros((X, self.K))
        for i in range(X):
            seg = q[i:]
            surv = np.r_[1.0, np.cumprod(1 - seg)]
            L = min(self.K, len(surv))
            S[i, :L] = surv[:L]
        return S

    def vectors(self, mult: float = 1.0):
        """(ActCF, NCCF, SP): cash-flow weights for actives' accrued benefits, one year's
        accrual (normal cost) and pensioners' annuities, per unit W and per unit pension."""
        f = self.f
        S = self.survival(mult)
        k = np.arange(self.K)
        ActCF = np.zeros(self.K)
        NCCF = np.zeros(self.K)
        for i, x in enumerate(self.ages[self.act]):
            to_ret = f.retire_age - x
            proj = (1 + self.g_w) ** to_ret if f.salary_projection else 1.0
            pay = (k >= to_ret) * S[i]
            ActCF += self.n[i] * f.accrual * (x - f.entry_age) * proj * pay
            NCCF += self.n[i] * f.accrual * proj * pay
        SP = S[~self.act]
        return ActCF, NCCF, SP

    @property
    def n_active(self):
        return self.n[self.act].sum()

    @property
    def n_pens0(self):
        return self.n[~self.act].copy()

    @property
    def q_pens(self):
        return self.q[~self.act]

    def initial_pensions(self, N: int) -> np.ndarray:
        """Real pension per pensioner at t=0: retired at W of their retirement year."""
        f = self.f
        yrs_retired = self.ages[~self.act] - f.retire_age
        pen = f.accrual * (f.retire_age - f.entry_age) * (1 + self.g_w) ** (-yrs_retired)
        return np.tile(pen, (N, 1))

    def pensioner_path(self, mort_mult: np.ndarray, H: int) -> np.ndarray:
        """Deterministic pensioner head-count by age for t = 0..H under a q multiplier path."""
        n0 = self.n_pens0
        new = self.n[self.act][-1] * (1 - self.q[self.act][-1])      # entrants at retirement age
        qp = self.q_pens
        out = np.zeros((H + 1, len(n0)))
        out[0] = n0
        for t in range(H):
            qq = np.minimum(qp * mort_mult[t], 1.0)
            qq[-1] = 1.0
            nxt = np.zeros_like(n0)
            nxt[1:] = out[t][:-1] * (1 - qq[:-1])
            nxt[0] = new
            out[t + 1] = nxt
        return out

    def duration(self, ts, r0: float, C_extra=0.0) -> float:
        """Modified (real) duration of the t=0 liability on the model curve."""
        ActCF, _, SP = self.vectors()
        cf = ActCF + self.n_pens0 * self.initial_pensions(1)[0] @ SP
        lp = ts.log_real(np.array([r0]), C_extra)[0, : self.K]
        P = np.exp(lp)
        k = np.arange(self.K)
        return float((cf * P * k).sum() / (cf * P).sum())
