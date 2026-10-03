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


def test_registration_is_append_only(tmp_path):
    """A later series may append sections; nothing recorded at a TRAIN stage may change."""
    import hashlib

    from analysis.paths import registration_intact
    reg = tmp_path / "PRE_REGISTRATIONS.md"
    old = "# R1\nthreshold E >= 3\n\n# R2\nalpha 0.01\n"
    recorded = hashlib.sha256(old.encode()).hexdigest()
    reg.write_text(old)
    assert registration_intact(reg, recorded)
    reg.write_text(old + "\n# SERIA 2\nnew hypothesis\n")
    assert registration_intact(reg, recorded)                    # appended: the recorded text is untouched
    reg.write_text(old.replace("E >= 3", "E >= 2") + "\n# SERIA 2\nnew hypothesis\n")
    assert not registration_intact(reg, recorded)                # an edit inside the recorded text is caught
    reg.write_text(old[:-1])
    assert not registration_intact(reg, recorded)                # truncation is caught


def test_recorded_registrations_of_all_series_are_intact():
    from analysis.paths import RESULTS, ROOT, registration_intact
    for stage in ("train", "series2/train", "series3/train"):
        man = json.loads((RESULTS / stage / "manifest.json").read_text(encoding="utf-8"))
        assert registration_intact(ROOT / "PRE_REGISTRATIONS.md", man["prereg_sha256"]), stage
