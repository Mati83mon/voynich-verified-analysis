"""Automated check of the series-26 annotation tool in headless Chromium (R29 §10 step 2; no VMS shapes are analysed).

    python -m tools.s26_tool_check --html /path/to/voynich_s26_annotator.html [--shots DIR]

Drives the real UI: phase A clicks for all 276 lines (one skip and one correction), phase B boxes for 15 tasks, two
skips, one revisit, a reload (autosave), an export (validated with methods/s26_annot.py), and an import of a complete
synthetic file followed by a second export that must pass strict validation unchanged. Writes
results/series26/tool_check.json. The clicks are mechanical positions, not real line starts or glyphs.
"""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

from analysis.paths import RESULTS
from methods import s26_annot as A
from methods import s26_glyphs as G

OUT = RESULTS / "series26" / "tool_check.json"


def check(html: Path, shots: Path | None) -> dict:
    design = G.design()
    sha = G.REGISTERED_DESIGN_SHA256
    rep: dict = {"html": html.name, "steps": []}
    errors: list[str] = []
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True,
                            device_scale_factor=2 if shots else 1)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.on("dialog", lambda d: d.accept())
        pg.goto(html.resolve().as_uri())
        if not pg.is_visible("#viewHelp"):
            raise AssertionError("help view not shown on first start")
        if shots:
            pg.screenshot(path=str(shots / "s26_help.png"))
        rep["steps"].append("help view")

        # ---- phase A ----
        pg.click("#tabA")
        for page in G.PAGES:
            w, h = G.SCANS[page][1]
            pg.click(f"#pagesA button:has-text('{page} ')")
            pg.evaluate("__s26.settled()")
            lines = [ln for ln in design["lines"] if ln["page"] == page]
            for i, ln in enumerate(lines):
                if page == "f58v" and i == 5:
                    pg.click("#btnSkipLine")
                    continue
                y = 0.08 * h + i * (0.85 * h / len(lines))
                xy = pg.evaluate(f"__s26.pageToClientA({0.2 * w}, {y})")
                pg.mouse.click(xy["x"], xy["y"])
                pg.evaluate("__s26.settled()")
            pg.wait_for_timeout(200)
        st = pg.evaluate("__s26.state()")
        if len(st["line_starts"]) != len(design["lines"]):
            raise AssertionError(f"phase A did not record every line: {len(st['line_starts'])} {sorted(set(ln['line_id'] for ln in design['lines']) - set(st['line_starts']))[:8]}")
        lid = [ln["line_id"] for ln in design["lines"] if ln["page"] == "f58r"][3]
        before = st["line_starts"][lid]["y"]
        pg.click("#pagesA button:has-text('f58r ')")
        pg.evaluate("__s26.settled()")
        pg.click(f"#linesA div:nth-child(4)")
        pg.evaluate("__s26.settled()")
        xy = pg.evaluate(f"__s26.pageToClientA(600, {before + 7})")
        pg.mouse.click(xy["x"], xy["y"])
        after = pg.evaluate(f"__s26.state().line_starts['{lid}'].y")
        if not abs(after - (before + 7)) < 3.0:   # one CSS pixel at fit-width zoom is about 2.7 scan pixels
            raise AssertionError(f"correction of a line start failed: {before} -> {after}")
        if shots:
            pg.screenshot(path=str(shots / "s26_phaseA.png"))
        rep["steps"].append("phase A: 276 lines, 1 skip, 1 correction")

        # ---- phase B ----
        pg.click("#tabB")
        pg.evaluate("__s26.settled()")
        done = 0
        while done < 15:
            st = pg.evaluate("__s26.state()")
            t = design["tasks"][pg.evaluate("__s26.taskIndex()")]
            ls = st["line_starts"][t["line_id"]]
            if ls.get("skip"):
                pg.keyboard.press("1")
                pg.evaluate("__s26.settled()")
                continue
            cx = ls["x"] + 300
            xy = pg.evaluate(f"__s26.pageToClientOverview({cx}, {ls['y']})")
            pg.mouse.click(xy["x"], xy["y"])
            pg.evaluate("__s26.settled()")
            a = pg.evaluate(f"__s26.pageToClientDetail({cx - 12}, {ls['y'] - 14})")
            c = pg.evaluate(f"__s26.pageToClientDetail({cx + 12}, {ls['y'] + 16})")
            pg.mouse.move(a["x"], a["y"])
            pg.mouse.down()
            pg.mouse.move((a["x"] + c["x"]) / 2, (a["y"] + c["y"]) / 2)
            pg.mouse.move(c["x"], c["y"])
            pg.mouse.up()
            if shots and done == 0:
                pg.screenshot(path=str(shots / "s26_phaseB.png"))
            pg.keyboard.press("Enter")
            pg.evaluate("__s26.settled()")
            got = pg.evaluate(f"__s26.state().boxes['{t['task']}']")
            if not (abs(got["x0"] - (cx - 12)) < 1.5 and abs(got["y1"] - (ls["y"] + 16)) < 1.5):
                raise AssertionError(f"box recorded wrongly: {got}")
            done += 1
        pg.keyboard.press("1")
        pg.keyboard.press("3")
        pg.keyboard.press("z")
        i_back = pg.evaluate("__s26.taskIndex()")
        pg.keyboard.press("2")
        st = pg.evaluate("__s26.state()")
        if st["boxes"][design["tasks"][i_back]["task"]].get("skip") != 2:
            raise AssertionError("revisit and re-answer failed")
        n_answered = len(st["boxes"])
        rep["steps"].append(f"phase B: {n_answered} tasks answered (15 boxes + skips + revisit)")

        pg.reload()
        pg.evaluate("__s26.settled()")
        st2 = pg.evaluate("__s26.state()")
        if st2["boxes"] != st["boxes"] or st2["line_starts"] != st["line_starts"]:
            raise AssertionError("autosave did not survive a reload")
        rep["steps"].append("reload: state restored from browser storage")

        with pg.expect_download() as dl:
            pg.click("#btnExport")
        exp = Path(tmp) / "partial.json"
        dl.value.save_as(exp)
        part = A.load(exp, design, sha, strict=False)
        try:
            A.load(exp, design, sha, strict=True)
            raise AssertionError("strict validation accepted an incomplete file")
        except ValueError:
            pass
        rep["partial_export"] = {"lines": len(part.line_starts), "tasks": len(part.boxes),
                                 "counts": part.raw["counts"]}

        # complete synthetic file -> import -> export -> strict validation, unchanged content
        rng = np.random.default_rng(26)
        full = {"schema": A.SCHEMA, "design_sha256": sha, "tool": "synthetic", "started": "x", "updated": "x",
                "line_starts": {ln["line_id"]: {"x": 300.0, "y": float(200 + 50 * k)}
                                for page in G.PAGES
                                for k, ln in enumerate(x for x in design["lines"] if x["page"] == page)},
                "boxes": {}}
        for t in design["tasks"]:
            if rng.random() < 0.05:
                full["boxes"][t["task"]] = {"skip": int(rng.integers(1, 4)), "ms": 1, "at": "x"}
            else:
                x0, y0 = float(rng.integers(300, 2000)), float(rng.integers(300, 3000))
                full["boxes"][t["task"]] = {"x0": x0, "y0": y0, "x1": x0 + 25, "y1": y0 + 30, "ms": 1, "at": "x"}
        src = Path(tmp) / "complete.json"
        src.write_text(json.dumps(full), encoding="utf-8")
        pg.set_input_files("#fileImport", str(src))
        pg.wait_for_function("Object.keys(__s26.state().boxes).length === %d" % len(design["tasks"]))
        with pg.expect_download() as dl:
            pg.click("#btnExport")
        exp2 = Path(tmp) / "complete_export.json"
        dl.value.save_as(exp2)
        back = A.load(exp2, design, sha, strict=True)
        if back.boxes != full["boxes"] or back.line_starts != full["line_starts"]:
            raise AssertionError("import/export changed the content")
        rep["steps"].append("import of a complete file and strict re-export: identical")
        b.close()
    if errors:
        raise AssertionError(f"browser errors: {errors}")
    rep["browser_errors"] = 0
    rep["passed"] = True
    return rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True, type=Path)
    ap.add_argument("--shots", type=Path)
    a = ap.parse_args()
    if a.shots:
        a.shots.mkdir(parents=True, exist_ok=True)
    rep = check(a.html, a.shots)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
