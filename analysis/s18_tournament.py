"""Series 18 (R22 §4): the series-16 tournament rule on the profiles H18 / W18 (series-17 profiles plus F18) and the
thresholds fixed by the series-18 pilot (docs/s18_proposal/pilot.json)."""
from __future__ import annotations

from analysis import s16_tournament as T

PROFILES = {"H18": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18)),
            "W18": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18))}
REGISTERED_MIN_ADEQ = {"H18": 12, "W18": 8}
MIN_ADEQ = dict(REGISTERED_MIN_ADEQ)
MARGIN = T.MARGIN
N_TRAIN_REPS, N_TEST_REPS = T.N_TRAIN_REPS, T.N_TEST_REPS


class Reps(T.Reps):
    PROFILE_KEYS = PROFILES
    MIN_ADEQ_MAP = MIN_ADEQ


count95 = T.count95
