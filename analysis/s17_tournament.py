"""Series 17 (R21 §4): the series-16 tournament rule on the profiles H17 / W17 (with F17) and the piloted thresholds."""
from __future__ import annotations

from analysis import s16_tournament as T

PROFILES = {"H17": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17)),
            "W17": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17))}
MIN_ADEQ = {"H17": 12, "W17": 8}
MARGIN = T.MARGIN
N_TRAIN_REPS, N_TEST_REPS = T.N_TRAIN_REPS, T.N_TEST_REPS


class Reps(T.Reps):
    PROFILE_KEYS = PROFILES
    MIN_ADEQ_MAP = MIN_ADEQ


count95 = T.count95
