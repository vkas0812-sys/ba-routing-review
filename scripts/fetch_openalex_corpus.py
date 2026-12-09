#!/usr/bin/env python3
"""Reproducible OpenAlex PRISMA 2020 Corpus Harvester for ba-routing-review.

Executes the four calibrated database stream queries (S1-S4) and optional
seed/forward-snowball harvesting (S0_Seed_Snowball) defined in
protocol/prisma_protocol.md, deduplicates by normalized DOI and normalized
title, and writes both the screening-ready CSV table and a machine-readable
PRISMA identification log.

Usage:
    python3 scripts/fetch_openalex_corpus.py \
        --per-page 100 --max-pages 3 \
        --seed-bib references/seed_references.bib \
        --snowball-limit 35 \
        --out data/openalex_raw_corpus.csv \
        --log data/prisma_identification_log.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_EMAIL = "sonvka31@mp.hcmiu.edu.vn"

FORWARD_ANCHOR_DOIS: list[str] = [
    "10.1287/inte.2021.1110",          # Raba et al. (2022)
    "10.1016/j.cor.2009.09.014",        # Oppen et al. (2010)
    "10.1093/imaman/dpy010",            # Guitian de Frutos et al. (2019)
    "10.1016/j.prevetmed.2024.106168",  # Galvis et al. (2024)
]

STREAM_FILTERS: list[tuple[str, str]] = [
    (
        "S1_Feed_VRP",
        'title_and_abstract.search:("animal feed" OR "livestock feed" OR "livestock feeding" OR "poultry feed" OR "swine feed" OR "pig feed" OR "fish feed" OR "compound feed" OR "bulk feed" OR "feed mill" OR "feed delivery" OR "feed distribution"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing" OR "inventory routing" OR "production routing" OR "multi-compartment" OR "routing problem" OR "delivery routes"),'
        "publication_year:2005-2026,type:article|review",
    ),
    (
        "S2_Livestock_Routing",
        'title_and_abstract.search:("livestock" OR "swine" OR "pig" OR "pigs" OR "poultry" OR "broiler" OR "cattle" OR "dairy" OR "slaughterhouse" OR "carcass"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing" OR "inventory routing" OR "multi-compartment vehicle"),'
        "publication_year:2005-2026,type:article|review",
    ),
    (
        "S3_Vet_Epi_CD",
        'title_and_abstract.search:("swine" OR "pig" OR "livestock" OR "poultry" OR "animal feed"),'
        'title_and_abstract.search:("cleaning and disinfection" OR "truck wash" OR "vehicle movement" OR "vehicle movements" OR "feed truck" OR "animal transport"),'
        'title_and_abstract.search:("rerouting" OR "routing" OR "contact network" OR "between-farm"),'
        'title_and_abstract.search:("biosecurity" OR "transmission" OR "african swine fever" OR "prrsv" OR "pedv" OR "foot-and-mouth"),'
        "publication_year:2010-2026,type:article|review",
    ),
    (
        "S4_CrossDomain_Risk",
        'title_and_abstract.search:("medical waste" OR "infectious waste" OR "infectious risk" OR "healthcare waste" OR "hazardous material" OR "hazmat" OR "epidemic" OR "closed-loop"),'
        'title_and_abstract.search:("vehicle routing" OR "location-routing" OR "routing optimization"),'
        'title_and_abstract.search:("infectious risk" OR "min-max" OR "constraint method" OR "neutrosophic" OR "hesitant fuzzy" OR "branch-and-price" OR "column generation" OR "cvar"),'
        "publication_year:2015-2026,type:article|review",
    ),
]


def norm_doi(doi: str | None) -> str:
    if not doi:
        return ""
    s = doi.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:", "DOI:"):
        if s.lower().startswith(prefix.lower()):
            s = s[len(prefix):]
    return s.strip().lower()


def norm_title(title: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def reconstruct_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pairs = [(idx, word) for word, idxs in inv.items() for idx in idxs]
    pairs.sort()
    return " ".join(w for _, w in pairs)


def append_mailto(url: str, email: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    if "mailto" not in params:
        params["mailto"] = [email]
    new_query = urllib.parse.urlencode(params, doseq=True)
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))


def request_json(
    url: str,
    email: str,
    sleep_sec: float = 0.6,
    max_retries: int = 4,
    allow_404: bool = False,
) -> tuple[dict | None, int]:
    full_url = append_mailto(url, email)
    for attempt in range(max_retries + 1):
        time.sleep(sleep_sec)
        req = urllib.request.Request(full_url, headers={"User-Agent": f"mailto:{email}"})
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8")), resp.status
        except urllib.error.HTTPError as exc:
            if allow_404 and exc.code == 404:
                return None, 404
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                delay = float(retry_after) if retry_after and retry_after.isdigit() else min(16.0, 1.2 * (2 ** attempt))
                time.sleep(delay)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < max_retries:
                time.sleep(min(16.0, 1.2 * (2 ** attempt)))
                continue
            raise
    return None, 0


def work_to_row(stream_id: str, w: dict) -> dict:
    src = (w.get("primary_location") or {}).get("source") or {}
    authors = "; ".join(
        a["author"]["display_name"]
        for a in w.get("authorships", [])[:8]
        if a.get("author") and a["author"].get("display_name")
    )
    return {
        "stream": stream_id,
        "openalex_id": w.get("id", "") or "",
        "year": w.get("publication_year", "") or "",
        "title": (w.get("title") or "").strip(),
        "authors": authors,
        "journal": (src.get("display_name") or "").strip(),
        "doi": norm_doi(w.get("doi")),
        "work_type": (w.get("type") or "").strip(),
        "cited_by_count": int(w.get("cited_by_count") or 0),
        "is_oa": bool((w.get("open_access") or {}).get("is_oa", False)),
        "abstract": reconstruct_abstract(w.get("abstract_inverted_index")),
        "screening_status": "pending",
        "exclusion_code": "",
    }


def fetch_stream(
    stream_id: str,
    flt: str,
    per_page: int,
    max_pages: int,
    email: str,
    sleep_sec: float,
) -> tuple[list[dict], int]:
    rows: list[dict] = []
    meta_count = 0
    for page in range(1, max_pages + 1):
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": flt,
            "per-page": per_page,
            "page": page,
            "sort": "cited_by_count:desc",
            "mailto": email,
        })
        payload, _ = request_json(url, email=email, sleep_sec=sleep_sec)
        if not payload:
            break
        if page == 1:
            meta_count = int((payload.get("meta") or {}).get("count") or 0)
        results = payload.get("results", [])
        if not results:
            break
        for w in results:
            rows.append(work_to_row(stream_id, w))
        if len(results) < per_page:
            break
    return rows, meta_count


def _strip_tex(text: str) -> str:
    cleaned = re.sub(r"\\['\"`~^=.uvHc]\{?([A-Za-z])\}?", r"\1", text)
    cleaned = cleaned.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", cleaned).strip()


def parse_seed_bib(bib_path: Path) -> list[dict]:
    content = bib_path.read_text(encoding="utf-8")
    entries: list[dict] = []
    pos = 0
    pattern = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,")
    while True:
        match = pattern.search(content, pos)
        if not match:
            break
        entry_type = match.group(1).lower()
        citekey = match.group(2).strip()
        cursor = match.end()
        depth = 1
        while cursor < len(content) and depth > 0:
            if content[cursor] == "{":
                depth += 1
            elif content[cursor] == "}":
                depth -= 1
            cursor += 1
        body = content[match.end():cursor - 1]
        pos = cursor
        if entry_type in ("comment", "preamble", "string"):
            continue

        fields: dict[str, str] = {"entry_type": entry_type, "citekey": citekey}
        i = 0
        while i < len(body):
            while i < len(body) and body[i] in " \t\r\n,":
                i += 1
            if i >= len(body):
                break
            name_start = i
            while i < len(body) and (body[i].isalnum() or body[i] in "_-"):
                i += 1
            field_name = body[name_start:i].lower()
            while i < len(body) and body[i] != "=":
                i += 1
            if i >= len(body):
                break
            i += 1  # skip '='
            while i < len(body) and body[i].isspace():
                i += 1
            if i >= len(body):
                break
            if body[i] == "{":
                i += 1
                val_start = i
                d = 1
                while i < len(body) and d > 0:
                    if body[i] == "{":
                        d += 1
                    elif body[i] == "}":
                        d -= 1
                    i += 1
                val = body[val_start:i - 1]
            elif body[i] == '"':
                i += 1
                val_start = i
                while i < len(body) and body[i] != '"':
                    i += 1
                val = body[val_start:i]
                i += 1
            else:
                val_start = i
                while i < len(body) and body[i] not in ",\r\n}":
                    i += 1
                val = body[val_start:i]
            if field_name:
                fields[field_name] = _strip_tex(val)
        entries.append(fields)
    return entries


def fetch_seed_and_snowball(
    seed_bib: Path,
    snowball_limit: int,
    email: str,
    sleep_sec: float,
) -> tuple[list[dict], list[dict], list[str], dict]:
    entries = parse_seed_bib(seed_bib)
    seed_rows: list[dict] = []
    seed_by_doi: dict[str, dict] = {}
    fallback_dois: list[str] = []

    for entry in entries:
        doi = norm_doi(entry.get("doi"))
        if not doi:
            continue
        encoded_doi = urllib.parse.quote(f"https://doi.org/{doi}", safe="/:")
        url = f"https://api.openalex.org/works/{encoded_doi}"
        w, status = request_json(url, email=email, sleep_sec=sleep_sec, allow_404=True)
        if w is not None:
            row = work_to_row("S0_Seed_Snowball", w)
            if not row["doi"]:
                row["doi"] = doi
            seed_rows.append(row)
            seed_by_doi[doi] = row
        else:
            fallback_dois.append(doi)
            year_str = entry.get("year", "")
            row = {
                "stream": "S0_Seed_Snowball",
                "openalex_id": "",
                "year": int(year_str) if year_str.isdigit() else "",
                "title": entry.get("title", ""),
                "authors": entry.get("author", ""),
                "journal": entry.get("journal", ""),
                "doi": doi,
                "work_type": entry.get("entry_type", "article"),
                "cited_by_count": 0,
                "is_oa": False,
                "abstract": f"[BibTeX seed record ({entry.get('citekey', '')}); HTTP {status} in OpenAlex DOI lookup]",
                "screening_status": "pending",
                "exclusion_code": "",
            }
            seed_rows.append(row)
            seed_by_doi[doi] = row

    anchor_meta: dict[str, dict] = {}
    per_anchor_lists: list[list[dict]] = []
    for anchor_doi in FORWARD_ANCHOR_DOIS:
        normed = norm_doi(anchor_doi)
        anchor_row = seed_by_doi.get(normed)
        oa_id = anchor_row.get("openalex_id", "") if anchor_row else ""
        if not oa_id:
            encoded_doi = urllib.parse.quote(f"https://doi.org/{normed}", safe="/:")
            w, _ = request_json(f"https://api.openalex.org/works/{encoded_doi}", email=email, sleep_sec=sleep_sec, allow_404=True)
            if w:
                oa_id = w.get("id", "") or ""
        if not oa_id:
            anchor_meta[normed] = {"openalex_id": "", "total_citing_in_openalex": 0, "sampled": 0}
            per_anchor_lists.append([])
            continue
        short_id = oa_id.rstrip("/").split("/")[-1]
        flt = f"cites:{short_id},type:article|review"
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": flt,
            "per-page": min(25, max(5, snowball_limit)),
            "page": 1,
            "sort": "cited_by_count:desc",
            "mailto": email,
        })
        payload, _ = request_json(url, email=email, sleep_sec=sleep_sec)
        results = (payload or {}).get("results", [])
        total_citing = int(((payload or {}).get("meta") or {}).get("count") or 0)
        converted = [work_to_row("S0_Seed_Snowball", w) for w in results]
        per_anchor_lists.append(converted)
        anchor_meta[normed] = {
            "openalex_id": oa_id,
            "total_citing_in_openalex": total_citing,
            "fetched_candidates": len(converted),
            "sampled": 0,
        }

    # Round-robin fair selection across the 4 anchors up to snowball_limit
    snowball_rows: list[dict] = []
    seen_snowball_keys: set[str] = set()
    indices = [0] * len(per_anchor_lists)
    while len(snowball_rows) < snowball_limit:
        progressed = False
        for idx, candidates in enumerate(per_anchor_lists):
            if len(snowball_rows) >= snowball_limit:
                break
            while indices[idx] < len(candidates):
                cand = candidates[indices[idx]]
                indices[idx] += 1
                key = cand["doi"] or norm_title(cand["title"])
                if not key or key in seen_snowball_keys:
                    continue
                seen_snowball_keys.add(key)
                snowball_rows.append(cand)
                anchor_key = norm_doi(FORWARD_ANCHOR_DOIS[idx])
                anchor_meta[anchor_key]["sampled"] += 1
                progressed = True
                break
        if not progressed:
            break

    return seed_rows, snowball_rows, fallback_dois, anchor_meta


def merge_row(existing: dict, incoming: dict) -> None:
    existing_streams = [s for s in existing["stream"].split("|") if s]
    for s in incoming["stream"].split("|"):
        if s and s not in existing_streams:
            existing_streams.append(s)
    existing["stream"] = "|".join(existing_streams)

    if not existing.get("openalex_id") and incoming.get("openalex_id"):
        existing["openalex_id"] = incoming["openalex_id"]
    if not existing.get("journal") and incoming.get("journal"):
        existing["journal"] = incoming["journal"]
    if not existing.get("authors") and incoming.get("authors"):
        existing["authors"] = incoming["authors"]
    if not existing.get("work_type") and incoming.get("work_type"):
        existing["work_type"] = incoming["work_type"]
    if int(incoming.get("cited_by_count") or 0) > int(existing.get("cited_by_count") or 0):
        existing["cited_by_count"] = int(incoming["cited_by_count"])
    if (
        (not existing.get("abstract") or existing["abstract"].startswith("[BibTeX seed record"))
        and incoming.get("abstract")
        and not incoming["abstract"].startswith("[BibTeX seed record")
    ):
        existing["abstract"] = incoming["abstract"]
    if not existing.get("year") and incoming.get("year"):
        existing["year"] = incoming["year"]
    existing["is_oa"] = bool(existing.get("is_oa")) or bool(incoming.get("is_oa"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data/openalex_raw_corpus.csv", help="Output CSV path")
    parser.add_argument("--log", default="data/prisma_identification_log.json", help="Output JSON identification log path")
    parser.add_argument("--per-page", type=int, default=100, help="OpenAlex results per page")
    parser.add_argument("--max-pages", type=int, default=3, help="Max pages per stream")
    parser.add_argument("--email", default=DEFAULT_EMAIL, help="Polite-pool contact email")
    parser.add_argument("--sleep", type=float, default=0.6, help="Seconds to pause between API requests")
    parser.add_argument("--seed-bib", default="", help="Optional BibTeX seed file for S0_Seed_Snowball")
    parser.add_argument("--snowball-limit", type=int, default=35, help="Max forward-citing records harvested from the 4 anchor papers")
    args = parser.parse_args()

    dedup: dict[str, dict] = {}
    db_streams_raw: dict[str, int] = {}
    db_streams_meta_count: dict[str, int] = {}
    db_raw = 0

    for stream_id, flt in STREAM_FILTERS:
        items, meta_count = fetch_stream(
            stream_id, flt, args.per_page, args.max_pages, args.email, args.sleep
        )
        db_streams_raw[stream_id] = len(items)
        db_streams_meta_count[stream_id] = meta_count
        db_raw += len(items)
        print(f"  {stream_id}: fetched {len(items)} records (OpenAlex meta.count={meta_count})")
        for row in items:
            key = row["doi"] if row["doi"] else norm_title(row["title"])
            if not key:
                continue
            if key in dedup:
                merge_row(dedup[key], row)
            else:
                dedup[key] = row

    seed_raw = 0
    snowball_raw = 0
    fallback_dois: list[str] = []
    anchor_meta: dict[str, dict] = {}

    if args.seed_bib:
        seed_path = Path(args.seed_bib)
        seed_rows, snowball_rows, fallback_dois, anchor_meta = fetch_seed_and_snowball(
            seed_path, args.snowball_limit, args.email, args.sleep
        )
        seed_raw = len(seed_rows)
        snowball_raw = len(snowball_rows)
        print(f"  S0_Seed_Snowball: seed={seed_raw}, forward_snowball={snowball_raw}, fallbacks={len(fallback_dois)}")
        for row in seed_rows + snowball_rows:
            key = row["doi"] if row["doi"] else norm_title(row["title"])
            if not key:
                continue
            if key in dedup:
                merge_row(dedup[key], row)
            else:
                dedup[key] = row

    seed_snowball_raw = seed_raw + snowball_raw
    total_raw = db_raw + seed_snowball_raw
    total_unique = len(dedup)
    duplicates_removed = total_raw - total_unique

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "stream", "openalex_id", "year", "title", "authors", "journal", "doi",
        "work_type", "cited_by_count", "is_oa", "abstract", "screening_status", "exclusion_code",
    ]
    rows_sorted = sorted(
        dedup.values(),
        key=lambda r: (-(int(r["year"]) if str(r["year"]).isdigit() else 0), -int(r["cited_by_count"] or 0), r["title"]),
    )
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_sorted)

    if args.log:
        log_path = Path(args.log)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_payload = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "email": args.email,
            "per_page": args.per_page,
            "max_pages": args.max_pages,
            "seed_bib": args.seed_bib,
            "snowball_limit": args.snowball_limit,
            "stream_filters": {sid: flt for sid, flt in STREAM_FILTERS},
            "db_streams_meta_count": db_streams_meta_count,
            "forward_anchors": anchor_meta,
            "bibtex_fallback_dois": fallback_dois,
            "counts": {
                "db_streams_raw": db_streams_raw,
                "db_raw": db_raw,
                "seed_raw": seed_raw,
                "snowball_raw": snowball_raw,
                "seed_snowball_raw": seed_snowball_raw,
                "total_raw": total_raw,
                "duplicates_removed": duplicates_removed,
                "total_unique": total_unique,
            },
        }
        log_path.write_text(json.dumps(log_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Identification log written -> {log_path}")

    print(
        f"Total raw={total_raw} (db={db_raw}, seed_snowball={seed_snowball_raw}), "
        f"duplicates_removed={duplicates_removed}, deduplicated={total_unique} -> {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
