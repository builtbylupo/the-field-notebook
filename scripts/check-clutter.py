#!/usr/bin/env python3
"""Keep the pages calm. Fails when old clutter comes back:

- a thick colored stripe down the left of a box
- the code font, or forced capitals, on anything that isn't code
- label rows above a title, chip rows, or pills inside headings and contents lists
- a subtitle over 30 words
- em dashes in the text (the "—Lupo" sign-off is fine)
- slogans and slang ("in an afternoon", "ten moves", "vibes"), also in the title and link preview
- a title or link preview that doesn't match the page's own subtitle

    python3 scripts/check-clutter.py

Code samples inside <pre> are ignored. Python 3 standard library only.
"""

import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
STYLE = re.compile(r"<style[^>]*>(.*?)</style>", re.S)
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
STRIPE = re.compile(r"border-(?:left|inline-start)(?:-width)?:\s*(?:[2-9]|\d\d)(?:\.\d+)?px|border-left-color:")
CODE = re.compile(r"(^|[\s,>(])(code|pre|kbd)\b|\.(?:terminal|diff|raw|dbody|snap|trow)\b")
LABELS = re.compile(r'class="(?:[^"]* )?(crumbs|eyebrow|kicker|sbadge|badges)(?: [^"]*)?"')
PILL = r'<span class="(?:pill|tag|entry-tag)\b'
SUBTITLE = re.compile(r'<p class="(?:deck|dek|lede)">(.*?)</p>', re.S)
MAX_SUBTITLE = 30
SLANG = re.compile(
    r"in (?:an|one) (?:afternoon|weekend|evening)|(?:five|six|seven|eight|nine|ten|eleven|twelve|thirteen) moves"
    r"|\bvibes?\b|\bslop\b|no fluff|\bhype\b|rabbit hole|over coffee|wish I knew|moves that compound|nobody tells"
    r"|game.chang|supercharg|superpower|level up|deep dive|under the hood|\bAI tells\b|nail(?:s|ed) it|cosplay"
    r"|adversarially|secret sauce|magic(?:al)?\b|effortless|harness\b",
    re.I,
)
META = re.compile(r'<meta (?:name|property)="(description|og:description)" content="([^"]*)"')


def visible(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def check(rel, text):
    css = re.sub(r"/\*.*?\*/", "", "\n".join(STYLE.findall(text)), flags=re.S)
    body = re.sub(r"<(pre|code|script|style|svg)\b.*?</\1>", " ", text[text.find("<body"):], flags=re.S)
    for selector, rule in RULE.findall(css):
        name = " ".join(selector.split())
        if STRIPE.search(rule):
            yield f"{name} has a colored left stripe. Use a dashed box to try, a soft wash to warn, or a full hairline"
        if "mono" in rule.lower() and not name.startswith(":root") and not CODE.search(name):
            yield f"{name} uses the code font, and it isn't code"
        if "uppercase" in rule:
            yield f"{name} forces capitals. Write the label in sentence case"
    if "border-left" in body:
        yield "an inline style draws a left stripe"
    if re.search(r'style="[^"]*mono', body, re.I):
        yield "an inline style uses the code font"
    for label in sorted(set(LABELS.findall(body))):
        yield f'"{label}" is back. Start with the title and put facts in the line under it'
    words = " ".join([visible(body), visible(" ".join(re.findall(r"<title>.*?</title>", text, re.S)))])
    words += " " + " ".join(html.unescape(value) for _, value in META.findall(text))
    for phrase in sorted({found.lower() for found in SLANG.findall(words)}):
        yield f'"{phrase}" is slang or hype. Say it in plain words'
    if rel == "index.html":
        return
    if re.search(rf"<h[23][^>]*>(?:(?!</h[23]>).)*{PILL}", body, re.S):
        yield "a heading has a pill in it"
    if re.search(rf"<li>(?:\s*<span[^>]*>)*\s*{PILL}[^>]*>[^<]*</span>\s*<a href=\"#", body):
        yield "the contents list has pills. They push each link into a narrow column"
    subtitle = SUBTITLE.search(body)
    if subtitle and len(visible(subtitle[1]).split()) > MAX_SUBTITLE:
        yield f"the subtitle is {len(visible(subtitle[1]).split())} words. Keep it to {MAX_SUBTITLE}"
    for name, value in META.findall(text):
        if subtitle and " ".join(html.unescape(value).split()) != visible(subtitle[1]):
            yield f"{name} doesn't match the subtitle. Copy the subtitle into it"
    dashes = re.findall(r".{0,30}—(?!\s?Lupo).{0,20}", visible(body))
    if dashes:
        yield f"{len(dashes)} em dashes in the text, first one: {dashes[0].strip()!r}"


def main():
    pages = [ROOT / "index.html", *sorted(ROOT.glob("20*/*.html"))]
    errors = [
        f"{page.relative_to(ROOT)}: {problem}"
        for page in pages
        for problem in check(page.relative_to(ROOT).as_posix(), page.read_text(encoding="utf-8"))
    ]
    if errors:
        print("clutter check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"clutter check ok ({len(pages)} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
