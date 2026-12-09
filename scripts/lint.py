#!/usr/bin/env python3
"""Validate README.md: entry format, ordering, duplicates, and contents table."""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"

ENTRY_RE = re.compile(r"^- \[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\) — (?P<desc>.+)$")
HEADING_RE = re.compile(r"^(?P<level>#{2,3}) (?P<title>.+)$")
TOC_RE = re.compile(r"^- \[(?P<title>[^\]]+)\]\(#(?P<slug>[^)]+)\)$")
NON_ENTRY_SECTIONS = {"Contents", "Contributing", "License"}


def sort_key(name: str) -> str:
    text = unicodedata.normalize("NFKD", name)
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    if text.startswith("the "):
        text = text[4:]
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def url_key(url: str) -> str:
    text = re.sub(r"^https?://", "", url, flags=re.IGNORECASE)
    text = re.sub(r"^www\.", "", text, flags=re.IGNORECASE)
    return text.rstrip("/").lower()


def slugify(title: str) -> str:
    text = re.sub(r"[^\w\s-]", "", title.lower())
    return re.sub(r"\s+", "-", text.strip())


def main() -> int:
    errors = []
    lines = README.read_text(encoding="utf-8").splitlines()
    entries = []
    groups = {}
    sections = []
    toc = []
    section = ""
    subsection = ""
    in_entries = False
    in_toc = False

    for number, line in enumerate(lines, start=1):
        heading = HEADING_RE.match(line)
        if heading:
            level = heading.group("level")
            title = heading.group("title").strip()
            if level == "##":
                section = title
                subsection = ""
                in_entries = title not in NON_ENTRY_SECTIONS
                in_toc = title == "Contents"
                sections.append(title)
            else:
                subsection = title
            continue

        if line.rstrip() != line:
            errors.append("%d: trailing whitespace" % number)
        if "\t" in line:
            errors.append("%d: tab character" % number)

        if in_toc:
            match = TOC_RE.match(line)
            if match:
                toc.append((match.group("title"), match.group("slug"), number))
            continue

        if not in_entries or not line.strip():
            continue

        entry = ENTRY_RE.match(line)
        if not entry:
            errors.append("%d: not a valid entry: %s" % (number, line[:80]))
            continue

        name = entry.group("name").strip()
        url = entry.group("url").strip()
        desc = entry.group("desc").strip()
        entries.append((number, name, url, desc))
        groups.setdefault((section, subsection), []).append((name, number))

        if not desc.endswith("."):
            errors.append("%d: description does not end with a period: %s" % (number, name))
        if "  " in line:
            errors.append("%d: double space in entry: %s" % (number, name))

    seen_urls = {}
    seen_names = {}
    for number, name, url, _desc in entries:
        key = url_key(url)
        if key in seen_urls:
            errors.append("%d: duplicate URL, first seen on line %d: %s" % (number, seen_urls[key], url))
        else:
            seen_urls[key] = number
        name_key = sort_key(name)
        if name_key in seen_names:
            errors.append("%d: duplicate name, first seen on line %d: %s" % (number, seen_names[name_key], name))
        else:
            seen_names[name_key] = number

    for (section_name, subsection_name), items in groups.items():
        label = section_name if not subsection_name else section_name + " > " + subsection_name
        for previous, current in zip(items, items[1:]):
            if sort_key(current[0]) < sort_key(previous[0]):
                errors.append("%d: %s: %r is out of order after %r (line %d)" % (current[1], label, current[0], previous[0], previous[1]))

    content_sections = [title for title in sections if title not in NON_ENTRY_SECTIONS]
    toc_titles = [title for title, _slug, _number in toc]
    if toc_titles != content_sections:
        errors.append("contents table does not match the section headings")
        missing = [title for title in content_sections if title not in toc_titles]
        extra = [title for title in toc_titles if title not in content_sections]
        if missing:
            errors.append("  missing from contents: " + ", ".join(missing))
        if extra:
            errors.append("  listed but not present: " + ", ".join(extra))
    for title, slug, number in toc:
        expected = slugify(title)
        if slug != expected:
            errors.append("%d: anchor %r should be %r for %r" % (number, slug, expected, title))

    if errors:
        print("README.md: %d problem(s)" % len(errors))
        for error in errors:
            print("  " + error)
        return 1

    print("README.md: %d entries in %d sections, all checks passed" % (len(entries), len(content_sections)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
