#!/usr/bin/env python3
"""Reproducible OpenAlex PRISMA 2020 Corpus Harvester for ba-routing-review.

Executes the four standardized stream queries (S1-S4) defined in protocol/prisma_protocol.md,
deduplicates by normalized DOI and title, and exports a screening-ready CSV table.

Usage:
    python3 scripts/fetch_openalex_corpus.py --out data/openalex_raw_corpus.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

STREAM_FILTERS: list[tuple[str, str]] = [
    (
        "S1_Feed_VRP",
        'title_and_abstract.search:("animal feed" OR "livestock feed" OR "poultry feed" OR "swine feed" OR "fish feed" OR "compound feed"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing" OR "inventory routing" OR "multi-compartment"),'
        "publication_year:2005-2026,type:article",
    ),
    (
        "S2_Livestock_Routing",
        'title_and_abstract.search:("livestock" OR "swine" OR "poultry" OR "cattle"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing"),'
        "publication_year:2005-2026,type:article",
    ),
    (
        "S3_Vet_Epi_CD",
        'title_and_abstract.search:("swine" OR "pig" OR "livestock" OR "animal feed"),'
        'title_and_abstract.search:("cleaning and disinfection" OR "vehicle movement" OR "feed truck"),'
        'title_and_abstract.search:("rerouting" OR "routing" OR "biosecurity"),'
        "publication_year:2010-2026,type:article",
    ),
    (
        "S4_CrossDomain_Risk",
        'title_and_abstract.search:("medical waste" OR "infectious" OR "hazmat" OR "hazardous material"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing"),'
        'title_and_abstract.search:("epsilon-constraint" OR "min-max" OR "neutrosophic" OR "branch-and-price"),'
        "publication_year:2015-2026,type:article",
    ),
]


def reconstruct_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pairs = [(idx, word) for word, idxs in inv.items() for idx in idxs]
    pairs.sort()
    return " ".join(w for _, w in pairs)


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def fetch_stream(stream_id: str, flt: str, per_page: int, max_pages: int, email: str) -> list[dict]:
    rows: list[dict] = []
    for page in range(1, max_pages + 1):
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": flt,
            "per-page": per_page,
            "page": page,
            "sort": "cited_by_count:desc",
        })
        req = urllib.request.Request(url, headers={"User-Agent": f"mailto:{email}"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        results = payload.get("results", [])
        if not results:
            break
        for w in results:
            src = (w.get("primary_location") or {}).get("source") or {}
            authors = "; ".join(
                a["author"]["display_name"]
                for a in w.get("authorships", [])[:8]
                if a.get("author") and a["author"].get("display_name")
            )
            rows.append({
                "stream": stream_id,
                "openalex_id": w.get("id", ""),
                "year": w.get("publication_year", ""),
                "title": w.get("title", ""),
                "authors": authors,
                "journal": src.get("display_name", ""),
                "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                "cited_by_count": w.get("cited_by_count", 0),
                "is_oa": (w.get("open_access") or {}).get("is_oa", False),
                "abstract": reconstruct_abstract(w.get("abstract_inverted_index")),
                "screening_status": "pending",
                "exclusion_code": "",
            })
        if len(results) < per_page:
            break
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data/openalex_raw_corpus.csv", help="Output CSV path")
    parser.add_argument("--per-page", type=int, default=50, help="OpenAlex results per page")
    parser.add_argument("--max-pages", type=int, default=2, help="Max pages per stream")
    parser.add_argument("--email", default="research@example.com", help="Polite-pool contact email")
    args = parser.parse_args()

    dedup: dict[str, dict] = {}
    raw_count = 0
    for stream_id, flt in STREAM_FILTERS:
        items = fetch_stream(stream_id, flt, args.per_page, args.max_pages, args.email)
        raw_count += len(items)
        print(f"  {stream_id}: fetched {len(items)} records")
        for row in items:
            key = row["doi"].lower() if row["doi"] else norm_title(row["title"])
            if not key:
                continue
            if key in dedup:
                existing_streams = dedup[key]["stream"].split("|")
                if stream_id not in existing_streams:
                    dedup[key]["stream"] = "|".join(existing_streams + [stream_id])
            else:
                dedup[key] = row

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "stream", "openalex_id", "year", "title", "authors", "journal", "doi",
        "cited_by_count", "is_oa", "abstract", "screening_status", "exclusion_code",
    ]
    rows_sorted = sorted(dedup.values(), key=lambda r: (-(int(r["year"]) if r["year"] else 0), -int(r["cited_by_count"])))
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_sorted)
    print(f"Total raw={raw_count}, deduplicated={len(rows_sorted)} -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
