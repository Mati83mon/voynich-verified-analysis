"""A8. Mutation check of tests/test_smoking_guns.py ('SMOKING GUN #1: ytedy is deinde').

The fixture injects Morpheme(glyph='ytedy', historical_notes='deinde', confidence=0.998) and the
test asserts that propose_translation('ytedy') returns 'deinde' with confidence > 0.99. If the
analyzer contains no independent knowledge, injecting any other gloss must 'pass' equally well.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.common import repo_root, write_json  # noqa: E402


def main() -> dict:
    repo = repo_root()
    sys.path.insert(0, str(repo / "src"))
    from voynich_decryption.core import MorphemicAnalyzer
    from voynich_decryption.models import Morpheme, MorphemeType

    out = {}
    for gloss in ["deinde", "banana", "Mateusz", "radix"]:
        an = MorphemicAnalyzer(verbose=False)
        an.add_morpheme(Morpheme(glyph="ytedy", morpheme_id=f"m_{gloss}", morpheme_type=MorphemeType.ROOT,
                                 confidence_score=0.998, historical_notes=gloss))
        r = an.propose_translation("ytedy")
        out[gloss] = {"returned_latin": r["latin"], "confidence": r["confidence"], "evidence": r["evidence"]}
    empty = MorphemicAnalyzer(verbose=False).propose_translation("ytedy")
    out["no_injection"] = {"returned_latin": empty["latin"], "confidence": empty["confidence"]}
    write_json(out, "a8_repo_tests_mutation.json")
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(main(), indent=1, default=str))
