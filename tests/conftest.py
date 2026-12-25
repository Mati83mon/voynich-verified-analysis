"""Test session guard: some features sum floats over sets of strings, so their last bits depend on the string hash
seed. Tests that compare with cached features byte for byte need the seed the runners use (PYTHONHASHSEED=0)."""
import os

import pytest


def pytest_configure(config):
    if os.environ.get("PYTHONHASHSEED") != "0":
        pytest.exit("run the tests with PYTHONHASHSEED=0 (e.g. PYTHONHASHSEED=0 python -m pytest -q)", returncode=4)
