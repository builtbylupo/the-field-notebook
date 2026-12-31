#!/usr/bin/env python3
"""Keep the catalog honest: every guide listed, every count right, feed and
sitemap current, and no links to the site's old address.

    python3 scripts/check-catalog.py           check
    python3 scripts/check-catalog.py --write   rebuild feed.xml and sitemap.xml

The cards on index.html are the source. Python 3 standard library only.
"""

import html
import pathlib
import posixpath
import re
import sys
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = "https://builtbylupo.github.io/the-field-notebook/"
OLD_SITES = ("localwolfpackai.github.io",)
CARD = re.compile(
    r'<article class="entry" data-vol="(\d+)" data-date="(\d{4}-\d\d-\d\d)">.*?<a href="([^"]+)">(.*?)</a>'
    r'.*?<p>(.*?)</p>.*?</article>',
    re.S,
)
CHAPTER = re.compile(r'<section class="chapter" id="[^"]+"[^>]*>(.*?)</section>', re.S)


def plain(text):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", text)).split())


def cards(index):
    """Newest first for the feed. The index lists them in reading order."""
    found = [
        {"date": date, "vol": int(vol), "href": href, "title": plain(title), "text": plain(text)}
        for vol, date, href, title, text in CARD.findall(index)
    ]
    return sorted(found, key=lambda i: (i["date"], i["vol"]), reverse=True)


def feed(items):
    out = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        "  <title>The Field Notebook</title>",
        "  <subtitle>You built something with AI. Now what?</subtitle>",
        f'  <link href="{SITE}" />',
        f'  <link rel="self" href="{SITE}feed.xml" />',
        f"  <id>{SITE}</id>",
        f"  <updated>{max(i['date'] for i in items)}T00:00:00Z</updated>",
        "  <author><name>Lupo</name></author>",
    ]
    for item in items:
        out += [
            "  <entry>",
            f"    <title>{escape(item['title'])}</title>",
            f'    <link href="{SITE}{item["href"]}" />',
            f"    <id>{SITE}{item['href']}</id>",
            f"    <updated>{item['date']}T00:00:00Z</updated>",
            f"    <summary>{escape(item['text'])}</summary>",
            "  </entry>",
        ]
    return "\n".join(out + ["</feed>", ""])


def items_in_order(index):
    """The guides in the order the index lists them."""
    return [match[2] for match in CARD.findall(index)]


def sitemap(items):
    out = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{SITE}</loc></url>",
    ]
    out += [f"  <url><loc>{SITE}{i['href']}</loc></url>" for i in items]
    return "\n".join(out + ["</urlset>", ""])


def main():
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    items = cards(index)
    files = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("20*/*.html"))
    total, errors = len(files), []

    listed = [i["href"] for i in items]
    for page in files:
        if listed.count(page) != 1:
            errors.append(f"index.html: {page} has {listed.count(page)} cards, should be 1")
    for page in sorted(set(listed) - set(files)):
        errors.append(f"index.html: card links to {page}, which does not exist")
    for item in items:
        stamp = re.search(r"\d{4}-\d\d-\d\d", item["href"].split("/")[-1])
        if stamp and stamp.group() != item["date"]:
            errors.append(f"index.html: card says {item['date']} but the file is {item['href']}")

    for block in CHAPTER.findall(index):
        said, real = re.search(r'class="count">(\d+)', block), len(CARD.findall(block))
        if not said or int(said.group(1)) != real:
            errors.append(f"index.html: a chapter says {said and said.group(1)} guides but has {real}")
    for item, after in zip(items_in_order(index), items_in_order(index)[1:] + ["index.html"]):
        page = (ROOT / item).read_text(encoding="utf-8") if (ROOT / item).exists() else ""
        link = re.search(r'class="end">(?:Next: )?<a href="([^"]+)"', page)
        got = posixpath.normpath(posixpath.join(posixpath.dirname(item), link.group(1))) if link else "nothing"
        if got != after:
            errors.append(f"{item}: the link at the end goes to {got}, the index says {after} is next")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    docs = (ROOT / "DOCS.md").read_text(encoding="utf-8")
    for name, text, pattern in (
        ("index.html", index, r"(\d+) step-by-step guides"),
        ("README.md", readme, r"(\d+) step-by-step guides"),
        ("README.md", readme, r"lists all (\d+)"),
        ("DOCS.md", docs, r"^(\d+) entries,"),
    ):
        said = re.search(pattern, text, re.M)
        if not said:
            errors.append(f"{name}: could not find the guide count ({pattern})")
        elif int(said.group(1)) != total:
            errors.append(f"{name}: says {said.group(1)} guides, there are {total}")
    rows = len(re.findall(r"^\| \d+ \| \d\d-\d\d \|", docs, re.M))
    if rows != total:
        errors.append(f"DOCS.md: the catalog tables have {rows} rows, there are {total} guides")

    for page in [*ROOT.rglob("*.html"), *ROOT.rglob("*.md")]:
        for old in OLD_SITES:
            if old in page.read_text(encoding="utf-8"):
                errors.append(f"{page.relative_to(ROOT)}: links to the old address {old}")

    for name, want in (("feed.xml", feed(items)), ("sitemap.xml", sitemap(items))):
        path = ROOT / name
        if "--write" in sys.argv:
            path.write_text(want, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != want:
            errors.append(f"{name} is out of date. Run: python3 scripts/check-catalog.py --write")

    if errors:
        print("catalog check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"catalog check ok ({total} guides)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
