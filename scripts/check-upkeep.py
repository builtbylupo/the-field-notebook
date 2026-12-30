#!/usr/bin/env python3
"""Test the upkeep script and its fact file, offline.

A watcher that breaks quietly looks the same as a site with no problems, so
this feeds upkeep.py small samples with known answers.
"""

import contextlib
import datetime as dt
import importlib.util
import io
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("upkeep", ROOT / "scripts" / "upkeep.py")
upkeep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(upkeep)

TODAY = dt.date(2027, 1, 1)
CLAUDE = """
| API model name | Current state | Deprecated | Tentative retirement date |
| :---- | :---- | :---- | :---- |
| claude-new-9 | Active | N/A | Not sooner than December 21, 2028 |
| claude-near-4-6 | Active | N/A | Not sooner than February 17, 2027 |
| claude-dated-4-5-20251001 | Active | N/A | Not sooner than October 15, 2026 |
| claude-going-4-5 | Deprecated | November 23, 2026 | January 22, 2027 |
| claude-gone-4 | Retired | April 14, 2026 | June 15, 2026 |
"""
GEMINI = """<table><tr><th>Model</th><th>Release date</th><th>Shutdown date</th><th>Replacement</th></tr>
<tr><td><code>gemini-1.0-gone</code></td><td>June 17, 2025</td><td>October 16, 2026</td><td>gemini-9-flash</td></tr>
<tr><td><code>gemini-9-flash</code></td><td>May 1, 2026</td><td>No shutdown date announced</td><td></td></tr></table>"""


def main():
    errors = []

    def expect(what, got, want):
        if got != want:
            errors.append(f"{what}: expected {want!r}, got {got!r}")

    text_copy = "| Model | Release date | Shutdown date | Replacement |\n|---|---|---|---|\n" \
        "| `gemini-1.0-gone` | June 17, 2025 | October 16, 2026 | `gemini-9-flash` |\n"
    expect("Gemini plain-text row", upkeep.gemini_table(text_copy),
           {"gemini-1.0-gone": (dt.date(2026, 10, 16), "gemini-9-flash")})
    claude, gemini = upkeep.claude_table(CLAUDE), upkeep.gemini_table(GEMINI)
    expect("Claude rows read", len(claude), 5)
    expect("Gemini rows read", len(gemini), 2)
    for name, want in (
        ("claude-new-9", None),
        ("claude-near-4-6", "soon"),
        ("claude-dated-4-5", "soon"),
        ("claude-going-4-5", "soon"),
        ("claude-gone-4", "broken"),
        ("claude-typo-1", "look"),
    ):
        verdict = upkeep.judge_claude(name, claude, TODAY)
        expect(name, verdict and verdict[0], want)
    for name, want in (("gemini-1.0-gone", "broken"), ("gemini-9-flash", None), ("gemini-0-typo", "look")):
        verdict = upkeep.judge_gemini(name, gemini, TODAY)
        expect(name, verdict and verdict[0], want)

    page = upkeep.visible('<b>model</b>: "<span>claude-gone</span>-4"')
    found = upkeep.scan({"a.html": page}, {"watch": []}, claude, gemini, TODAY)
    expect("retired model found inside tags", list(found["broken"].values()), [["a.html"]])

    problems = []
    upkeep.fetch = lambda url: "<p>new layout</p>"
    with contextlib.redirect_stderr(io.StringIO()):
        upkeep.load_table("page", ["x"], upkeep.gemini_table, problems)
    expect("an unreadable page is reported", len(problems), 1)

    facts = json.loads(upkeep.FACTS.read_text(encoding="utf-8"))
    pages, listed = set(upkeep.guides()), set(facts["reviewed"])
    for page in sorted(pages - listed):
        errors.append(f"upkeep/facts.json: add {page} to reviewed, with null as the date")
    for page in sorted(listed - pages):
        errors.append(f"upkeep/facts.json: {page} is listed but the file is gone")
    dates = list(facts["reviewed"].items()) + [(w["match"], w["checked"]) for w in facts["watch"]]
    for name, day in dates:
        try:
            if day is not None and dt.date.fromisoformat(day) > dt.date.today() + dt.timedelta(days=1):
                errors.append(f"upkeep/facts.json: {name} has a date in the future, {day}")
        except ValueError:
            errors.append(f"upkeep/facts.json: {name} has a bad date, {day!r}")
    for item in facts["watch"]:
        if item["level"] not in ("broken", "soon", "look") or not item["source"].startswith("https://"):
            errors.append(f"upkeep/facts.json: {item['match']} needs a level and an https source")

    if errors:
        print("upkeep check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"upkeep check ok ({len(listed)} guides tracked, {len(facts['watch'])} facts watched)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
