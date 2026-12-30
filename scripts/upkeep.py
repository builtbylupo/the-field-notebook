#!/usr/bin/env python3
"""Find what has gone out of date in the guides and write one report.

The guides name AI models and code packages. Those get retired after a guide
ships, and no pull request ever touches the page, so the normal checks stay
green while the advice goes bad. This script looks for that.

    python3 scripts/upkeep.py                  read the live pages, print the report
    python3 scripts/upkeep.py --offline        skip the network
    python3 scripts/upkeep.py --links FILE     add broken links from a lychee report
    python3 scripts/upkeep.py --out FILE       write the report to a file

.github/workflows/upkeep.yml runs it every week. upkeep/README.md says what to
do with the result. Python 3 standard library only.
"""

import argparse
import datetime as dt
import html
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
FACTS = ROOT / "upkeep" / "facts.json"
SOON = 90  # days

CLAUDE_URL = "https://platform.claude.com/docs/en/about-claude/model-deprecations.md"
GEMINI_URL = "https://ai.google.dev/gemini-api/docs/deprecations"
GEMINI_TEXT = GEMINI_URL + ".md.txt"  # the page itself needs a browser to draw it

CLAUDE_ID = re.compile(r"\bclaude-(?:[a-z]+-\d[\w-]*|\d[\w-]*)", re.I)
GEMINI_ID = re.compile(r"\bgemini-\d[\w.-]*\w", re.I)
DATE = re.compile(r"[A-Z][a-z]+ \d{1,2}, \d{4}")


def guides(root=ROOT):
    return sorted(p.relative_to(root).as_posix() for p in root.glob("20*/*.html"))


def visible(text):
    """Page text without tags, so a model name split by a <span> still matches."""
    text = re.sub(r"<style\b.*?</style>", " ", text, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def find_date(text):
    match = DATE.search(text or "")
    if not match:
        return None
    try:
        return dt.datetime.strptime(match.group(), "%B %d, %Y").date()
    except ValueError:
        return None


def claude_table(markdown):
    """{model id: (state, date)} from Anthropic's status table."""
    rows = {}
    for line in markdown.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].startswith("claude-"):
            rows[cells[0]] = (cells[1].lower(), find_date(cells[3]))
    return rows


def gemini_table(page):
    """{model id: (shutdown date or None, replacement)} from Google's tables.

    Reads the plain-text copy (rows of | cells |) and the web page (<tr>).
    """
    rows = {}
    lines = [re.split(r"(?<!\\)\|", x.strip().strip("|")) for x in page.splitlines() if x.strip().startswith("|")]
    lines += [
        re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", row, re.S | re.I)
        for row in re.findall(r"<tr\b.*?</tr>", page, re.S | re.I)
    ]
    for cells in lines:
        cells = [" ".join(visible(c).replace("`", "").replace("*", "").split()) for c in cells]
        if len(cells) < 3:
            continue
        match = GEMINI_ID.search(cells[0])
        if match:
            swap = GEMINI_ID.search(cells[3]) if len(cells) > 3 else None
            rows[match.group()] = (find_date(cells[2]), swap.group() if swap else "")
    return rows


def judge_claude(name, table, today):
    """(level, sentence) or None when the model is fine."""
    row = table.get(name) or next(
        (v for k, v in table.items() if re.fullmatch(re.escape(name) + r"-\d{8}", k)), None
    )
    if row is None:
        return "look", "is not in Anthropic's status table. Check the spelling."
    state, when = row
    if state == "retired":
        return "broken", f"was retired on {when}. Calls to it fail." if when else "is retired."
    if state == "deprecated":
        return "soon", f"is deprecated and retires on {when or 'a date not announced yet'}."
    if when and when <= today:
        return "soon", f"still works, but its guaranteed life ended on {when}."
    if when and (when - today).days <= SOON:
        return "soon", f"works now. It is only guaranteed until {when}."
    return None


def judge_gemini(name, table, today):
    if name not in table:
        return "look", "is not in Google's table. Check the spelling."
    when, swap = table[name]
    then = f" Google suggests `{swap}`." if swap else ""
    if when and when <= today:
        return "broken", f"passed its shutdown date, {when}. Calls may fail or go to another model.{then}"
    if when and (when - today).days <= SOON:
        return "soon", f"can shut down from {when}.{then}"
    return None


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (upkeep check)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def load_table(name, urls, parse, problems):
    """Try each address in turn. If none works, that is a problem to report,
    never a quiet pass."""
    why = ""
    for url in urls:
        try:
            page = fetch(url)
        except Exception as error:  # any network or decode failure
            why = f"could not open it ({error})"
            continue
        table = parse(page)
        if table:
            return table
        why = "opened it but found no model table. The layout may have changed"
        # For the run log, so whoever fixes the parser can see what came back.
        print(f"No table at {url}. It starts: {page[:300]!r}", file=sys.stderr)
    problems.append(f"[{name}]({urls[-1]}): {why}.")
    return None


def scan(texts, facts, claude, gemini, today):
    """{level: {sentence: [guides]}}"""
    found = {"broken": {}, "soon": {}, "look": {}}

    def add(level, sentence, page):
        pages = found[level].setdefault(sentence, [])
        if page not in pages:
            pages.append(page)

    for page, text in texts.items():
        for pattern, table, judge in (
            (CLAUDE_ID, claude, judge_claude),
            (GEMINI_ID, gemini, judge_gemini),
        ):
            for name in sorted({m.lower() for m in pattern.findall(text)}):
                verdict = judge(name, table, today) if table else None
                if verdict:
                    add(verdict[0], f"`{name}` {verdict[1]}", page)
        for item in facts["watch"]:
            if item["match"] in text:
                add(item["level"], f"`{item['match']}`: {item['say']} [Source]({item['source']})", page)
    return found


def next_guide(reviewed, found):
    """Longest without a fact check goes first. Ties go to the one with most problems."""
    hits = {}
    for group in found.values():
        for pages in group.values():
            for page in pages:
                hits[page] = hits.get(page, 0) + 1
    return min(reviewed, key=lambda p: (reviewed[p] or "", -hits.get(p, 0), p))


def broken_links(path):
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if re.match(r"\s*\* \[", line)]


def report(found, problems, links, reviewed, today):
    pick = next_guide(reviewed, found)
    done = sum(1 for d in reviewed.values() if d)
    out = [
        "<!-- upkeep-report -->",
        f"Checked on {today}. This issue is rewritten every week by `scripts/upkeep.py`.",
        "",
        "**How to use it:** fix one thing per pull request, top section first. "
        "The steps are in `upkeep/README.md`.",
    ]
    for level, title in (
        ("broken", "Broken now"),
        ("soon", "Going away"),
        ("look", "Needs a look"),
    ):
        if found[level]:
            out += ["", f"## {title}", ""]
            for sentence, pages in sorted(found[level].items()):
                out.append(f"- [ ] {sentence}")
                out += [f"  - `{page}`" for page in pages]
    if links:
        out += ["", "## Broken links", ""] + links
    if problems:
        out += ["", "## Could not check", ""] + [f"- {p}" for p in problems]
    if not (any(found.values()) or links or problems):
        out += ["", "Nothing is out of date."]
    last = reviewed[pick] or "never"
    out += [
        "",
        "## Next guide to fact-check",
        "",
        f"`{pick}` (last fact-checked: {last}). {done} of {len(reviewed)} guides have been through it.",
        "",
    ]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Report what has gone out of date.")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--links")
    parser.add_argument("--out")
    args = parser.parse_args()

    today = dt.date.today()
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    problems, claude, gemini = [], None, None
    if args.offline:
        problems.append("Ran offline, so no model names were checked.")
    else:
        claude = load_table("Anthropic's model page", [CLAUDE_URL], claude_table, problems)
        gemini = load_table("Google's model page", [GEMINI_TEXT, GEMINI_URL], gemini_table, problems)

    links = []
    if args.links:
        try:
            links = broken_links(args.links)
        except OSError as error:
            problems.append(f"Could not read the link report: {error}")

    texts = {g: visible((ROOT / g).read_text(encoding="utf-8")) for g in guides()}
    found = scan(texts, facts, claude, gemini, today)
    text = report(found, problems, links, facts["reviewed"], today)
    if args.out:
        pathlib.Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
