"""Series 20 (R24 §4): profiles H20 / W20 (series-18 profiles plus F19), thresholds from the series-20 pilot,
20 TRAIN replicates per configuration."""
from __future__ import annotations

from analysis import s16_tournament as T

PROFILES = {"H20": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18, 19)),
            "W20": tuple(f"F{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18, 19))}
MIN_ADEQ = {"H20": 13, "W20": 10}
MARGIN = T.MARGIN
N_TRAIN_REPS, N_TEST_REPS = 20, 40


class Reps(T.Reps):
    PROFILE_KEYS = PROFILES
    MIN_ADEQ_MAP = MIN_ADEQ
    N_TRAIN = N_TRAIN_REPS
    N_TEST = N_TEST_REPS


count95 = T.count95
