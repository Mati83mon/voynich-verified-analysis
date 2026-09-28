"""The TEST stage must refuse to run before TRAIN results exist and match the registered hypotheses."""
import json

import pytest

from analysis import run_all


def test_test_stage_refuses_without_train_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr(run_all, "RESULTS", tmp_path)
    with pytest.raises(RuntimeError, match="manifest.json missing"):
        run_all.check_train_stage_done()


def test_test_stage_refuses_when_preregistration_changed(tmp_path, monkeypatch):
    (tmp_path / "train").mkdir()
    (tmp_path / "train" / "manifest.json").write_text(json.dumps({"prereg_sha256": "0" * 64}))
    monkeypatch.setattr(run_all, "RESULTS", tmp_path)
    with pytest.raises(RuntimeError, match="PRE_REGISTRATIONS.md changed"):
        run_all.check_train_stage_done()
