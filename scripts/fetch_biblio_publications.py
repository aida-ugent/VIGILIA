#!/usr/bin/env python3
"""Fetch VIGILIA publications from UGent Biblio into _data/publications.yml.

Every public Biblio record linked to the VIGILIA project (grant 101142229) is fetched.
When Biblio holds several versions of the same work (for example an arXiv preprint and
the published paper), only one entry is written: the published version if there is one.
Each entry keeps the Biblio IDs of all its versions in `ids`, so that the website can
hide it when any of these IDs is listed in _data/publications_exclude.yml.

The output file is overwritten on every run; do not edit it by hand.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_FILE = REPO_ROOT / "_data" / "publications.yml"
SEARCH_URL = "https://biblio.ugent.be/publication"
QUERY = "project = vigilia"
GRANT_ID = "101142229"
PROJECT_TOKEN = "vigilia"
PAGE_SIZE = 100

TYPE_LABELS = {
    "journalArticle": "Journal article",
    "conference": "Conference paper",
    "book": "Book",
    "bookChapter": "Book chapter",
    "bookEditor": "Edited book",
    "issueEditor": "Edited journal issue",
    "dissertation": "PhD thesis",
    "misc": "Other publication",
}


def fetch(url: str) -> str:
    req = Request(url, headers={"User-Agent": "VIGILIA-site-bot/2.0"})
    with urlopen(req, timeout=60) as resp:  # nosec B310
        return resp.read().decode("utf-8", errors="replace")


def fetch_records() -> list[dict]:
    """All Biblio records returned for the VIGILIA project query."""
    records: list[dict] = []
    start = 0
    while True:
        url = (
            f"{SEARCH_URL}?format=json&q={quote(QUERY)}"
            f"&sort=year.desc&limit={PAGE_SIZE}&start={start}"
        )
        data = json.loads(fetch(url))
        hits = data.get("hits") or data.get("results") or []
        records.extend(h for h in hits if isinstance(h, dict))
        total = int(data.get("total") or 0)
        start += len(hits)
        if not hits or start >= total:
            return records


def is_vigilia(record: dict) -> bool:
    """Keep only records whose project or funding metadata mention VIGILIA."""
    if GRANT_ID in json.dumps(record, ensure_ascii=False):
        return True
    fields = [record.get(k) for k in ("project", "projects", "funding", "grants") if record.get(k)]
    return PROJECT_TOKEN in json.dumps(fields, ensure_ascii=False).lower()


def clean(text: object) -> str:
    """Collapse white space and write Biblio's 'Title : subtitle' as 'Title: subtitle'."""
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    return re.sub(r"\s+:\s+", ": ", text)


def title_key(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def authors_of(record: dict) -> str:
    names = []
    for a in record.get("author") or []:
        if isinstance(a, dict):
            name = a.get("name") or " ".join(
                p for p in (a.get("first_name"), a.get("last_name")) if p
            )
            if name:
                names.append(clean(name))
    return ", ".join(names)


def year_of(record: dict) -> int | None:
    match = re.search(r"(19|20)\d{2}", str(record.get("year") or ""))
    return int(match.group(0)) if match else None


def is_preprint(record: dict) -> bool:
    return record.get("type") == "misc" and (
        record.get("misc_type") in (None, "", "preprint")
    )


def venue_of(record: dict) -> str:
    rtype = record.get("type") or ""
    parent = clean((record.get("parent") or {}).get("title"))
    conference = record.get("conference") or {}
    conf_name = clean(conference.get("name")) if isinstance(conference, dict) else ""

    if is_preprint(record):
        if record.get("arxiv_id") or "arxiv" in parent.lower():
            venue = "Preprint (arXiv)"
        elif parent:
            venue = f"Preprint ({parent})"
        else:
            venue = "Preprint"
    elif rtype == "conference":
        # The conference name is usually the most readable; for workshop papers the
        # proceedings title names the workshop, which is more precise.
        if parent and "workshop" in parent.lower() and "workshop" not in conf_name.lower():
            venue = parent
        else:
            venue = conf_name or parent or TYPE_LABELS["conference"]
    else:
        venue = parent or TYPE_LABELS.get(rtype, "")

    if record.get("publication_status") in ("accepted", "inpress"):
        venue = f"{venue} (to appear)" if venue else "To appear"
    return venue


def url_of(record: dict) -> str:
    dois = record.get("doi") or []
    if isinstance(dois, str):
        dois = [dois]
    if dois:
        return f"https://doi.org/{dois[0].strip()}"
    if record.get("arxiv_id"):
        return f"https://arxiv.org/abs/{str(record['arxiv_id']).strip()}"
    if record.get("handle"):
        return str(record["handle"]).strip()
    return f"https://biblio.ugent.be/publication/{record.get('biblio_id', '')}"


def rank(record: dict) -> tuple:
    """Higher is better when choosing which version of a work to show."""
    return (
        not is_preprint(record),
        record.get("publication_status") == "published",
        year_of(record) or 0,
        str(record.get("date_updated") or ""),
    )


def build_entries(records: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for record in records:
        if not record.get("biblio_id") or not is_vigilia(record):
            continue
        groups.setdefault(title_key(clean(record.get("title"))), []).append(record)

    entries = []
    for versions in groups.values():
        versions.sort(key=rank, reverse=True)
        best = versions[0]
        entries.append(
            {
                "id": best["biblio_id"],
                "ids": [v["biblio_id"] for v in versions],
                "title": clean(best.get("title")) or "Untitled",
                "authors": authors_of(best),
                "venue": venue_of(best),
                "year": year_of(best),
                "url": url_of(best),
            }
        )
    entries.sort(key=lambda e: (-(e["year"] or 0), e["title"].lower()))
    return entries


def to_yaml(entries: list[dict]) -> str:
    q = lambda s: json.dumps(s, ensure_ascii=False)  # a JSON string is a valid YAML scalar
    lines = [
        "# Generated by scripts/fetch_biblio_publications.py from UGent Biblio.",
        "# Do not edit by hand: this file is overwritten. To hide a record, add its id",
        "# to _data/publications_exclude.yml.",
    ]
    for e in entries:
        lines.append(f"- id: {q(e['id'])}")
        lines.append(f"  ids: [{', '.join(q(i) for i in e['ids'])}]")
        lines.append(f"  title: {q(e['title'])}")
        lines.append(f"  authors: {q(e['authors'])}")
        lines.append(f"  venue: {q(e['venue'])}")
        lines.append(f"  year: {e['year'] if e['year'] is not None else 'null'}")
        lines.append(f"  url: {q(e['url'])}")
    return "\n".join(lines) + "\n"


def main() -> int:
    records = fetch_records()
    entries = build_entries(records)
    if not entries:
        # Never replace the list with an empty one because of a Biblio hiccup.
        print(f"No VIGILIA records found ({len(records)} returned); file left unchanged.")
        return 1
    with open(OUT_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(to_yaml(entries))
    print(f"Wrote {len(entries)} publication(s) from {len(records)} Biblio record(s) to {OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
