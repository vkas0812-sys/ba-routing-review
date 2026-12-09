#!/usr/bin/env python3
"""Wave-2 OpenAlex & Multi-API Enrichment, Scopus/WoS Importer, and Deep Feed Matrix Builder.

Modes:
  --fetch-openalex   Fetch rich OpenAlex per-work metadata (affiliations, countries,
                     OA status, volume/issue/pages, keywords, topic) for all 87 included DOIs.
  --fetch-external   Fetch open abstracts/metadata (EuropePMC -> PubMed -> Crossref ->
                     Semantic Scholar) for included DOIs lacking an OpenAlex abstract.
  --build            Merge OpenAlex metadata, external API cache, and curated verifications
                     to emit data/wave2_enriched_corpus.csv, data/wave2_enrichment_log.json,
                     taxonomy/wave2_coded_studies.csv, and taxonomy/core_feed_vrp_deep_matrix.csv.
  --scopus-csv PATH  Optional Scopus CSV export to diff against existing corpus into
                     data/external_db_delta_pending.csv.
  --wos-bib PATH     Optional Web of Science BibTeX export to diff against existing corpus.
  --self-test        Run unit checks on Scopus CSV and WoS BibTeX parsers + helpers.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_EMAIL = "sonvka31@mp.hcmiu.edu.vn"

CITEKEY_CANONICAL_MAP = {
    "elikdin2023fleet": "celikdin2023fleet",
    "brekk2022fish": "brekke2022fish",
    "rodrguez2013new": "rodriguez2014operations",
    "frutos2018routing": "guitian2019routing",
}

TEMPLATE_FIELDNAMES = [
    "citekey", "year", "authors", "title", "journal", "doi", "stream",
    "verified_level", "domain_species", "axis1_dynamics", "axis2_architecture",
    "axis3_risk_obj", "axis4_uncertainty", "multi_depot", "hetero_fleet",
    "multi_compartment", "time_windows", "cd_wash", "split_delivery",
    "objectives_summary", "key_constraints_summary", "solution_method",
    "exact_or_approx", "dataset_scale", "notes",
]

CORE_FEED_FIELDS = [
    "citekey", "year", "authors", "journal", "doi", "country_case", "feed_sector",
    "routing_variant", "axis1_dynamics", "axis2_architecture", "axis3_risk_obj",
    "axis4_uncertainty", "multi_depot", "hetero_fleet", "multi_compartment",
    "road_access_vsmall", "static_biosecurity_order", "cd_wash", "backhauling_or_3pl",
    "silo_inventory_coupling", "objective_function", "exact_formulation",
    "heuristic_or_metaheuristic", "dataset_scale", "reported_saving", "verified_level",
]

EUROPE_COUNTRIES = {
    "ES", "NO", "GB", "UK", "SE", "NL", "CH", "DE", "FR", "IT", "BE", "DK", "FI",
    "AT", "PT", "PL", "CZ", "GR", "IE", "HU", "RO", "UA", "RS", "HR", "SK",
}
ASIA_PACIFIC_COUNTRIES = {
    "CN", "KR", "VN", "TH", "ID", "MY", "IN", "IR", "JP", "TW", "AU", "NZ", "SG",
    "PK", "BD", "PH", "TR",
}
NORTH_AMERICA_COUNTRIES = {"US", "CA", "MX"}
LATAM_MENA_COUNTRIES = {"BR", "CO", "TN", "CL", "AR", "PE", "EG", "SA", "AE", "JO", "MA", "NG", "ZA", "ET"}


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


def strip_jats_xml(raw_text: str | None) -> str:
    if not raw_text:
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", raw_text)
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def classify_geographic_region(country_codes: list[str]) -> str:
    if not country_codes:
        return "Unspecified"
    regions: set[str] = set()
    for code in country_codes:
        c = code.upper()
        if c in EUROPE_COUNTRIES:
            regions.add("Europe")
        elif c in ASIA_PACIFIC_COUNTRIES:
            regions.add("Asia-Pacific")
        elif c in NORTH_AMERICA_COUNTRIES:
            regions.add("North America")
        elif c in LATAM_MENA_COUNTRIES:
            regions.add("Latin America & MENA")
        else:
            regions.add("Other")
    if len(regions) == 1:
        return next(iter(regions))
    return "Multi-Region"


def classify_venue_domain(journal: str, oa_meta: dict, study_role: str) -> str:
    j = (journal or "").lower()
    field = (oa_meta.get("field") or "").lower()
    topic = (oa_meta.get("primary_topic") or "").lower()

    if any(k in j for k in (
        "veterinary", "emerging infectious diseases", "transboundary", "swine health",
        "dairy research", "veterinary clinics", "tbed",
    )) or study_role == "Vet_Epi_CD_Calib":
        if "computers and electronics in agriculture" in j:
            return "OR / IE / CS"
        return "Veterinary & Animal Science"

    if any(k in j for k in (
        "operations research", "operational research", "applied analytics", "expert systems",
        "applied soft computing", "industrial engineering", "engineering management",
        "intelligent transportation", "engineering science and technology", "supply chain analytics",
        "logistics", "ifac", "management mathematics", "management science", "transportation",
        "or spectrum", "intelligent manufacturing", "industrial and production",
        "computers and electronics in agriculture", "mathematics", "ieee access",
        "adaptive", "soft computing", "engineering technology", "manufacturing", "food engineering",
        "production research", "systems science", "gazi university", "infotel", "applied sciences",
    )):
        return "OR / IE / CS"

    if any(k in j for k in (
        "cleaner production", "environmental management", "sustainable", "ijerph",
        "cleaner and responsible", "symmetry", "plos one", "scientific reports",
        "agricultural economics", "open innovation", "risk and financial",
        "engineering and technology horizons",
    )):
        return "Sustainability & Multidisciplinary"

    if "veterinary" in field or "agricultural and biological" in field and "veterinary" in topic:
        return "Veterinary & Animal Science"
    if any(k in field for k in ("computer science", "decision sciences", "engineering", "mathematics")):
        return "OR / IE / CS"
    return "Sustainability & Multidisciplinary"


def http_get_json(
    url: str,
    email: str = DEFAULT_EMAIL,
    sleep_sec: float = 0.4,
    max_retries: int = 1,
    timeout_sec: int = 10,
) -> tuple[dict | None, int, str]:
    for attempt in range(max_retries + 1):
        time.sleep(sleep_sec)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": f"ba-routing-review/2.0 (mailto:{email})"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                raw_txt = resp.read().decode("utf-8", errors="replace").strip()
                if not raw_txt:
                    raise ValueError("Empty JSON response body")
                return json.loads(raw_txt), resp.status, ""
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 404):
                return None, exc.code, f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                time.sleep(1.5)
                continue
            return None, exc.code, f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
            if attempt < max_retries:
                time.sleep(1.5)
                continue
            return None, 0, repr(exc)
    return None, 0, "max_retries_exceeded"


def http_get_text(
    url: str,
    email: str = DEFAULT_EMAIL,
    sleep_sec: float = 0.4,
    max_retries: int = 2,
) -> tuple[str | None, int, str]:
    for attempt in range(max_retries + 1):
        time.sleep(sleep_sec)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": f"ba-routing-review/2.0 (mailto:{email})"},
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read().decode("utf-8", errors="replace"), resp.status, ""
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                time.sleep(min(10.0, 1.5 * (2 ** attempt)))
                continue
            return None, exc.code, f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < max_retries:
                time.sleep(min(10.0, 1.5 * (2 ** attempt)))
                continue
            return None, 0, repr(exc)
    return None, 0, "max_retries_exceeded"


def fetch_openalex_metadata(screened_csv: Path, out_json: Path, email: str, sleep_sec: float) -> dict:
    rows = [
        r for r in csv.DictReader(screened_csv.open(encoding="utf-8"))
        if r["screening_status"] == "included"
    ]
    existing = json.loads(out_json.read_text(encoding="utf-8")) if out_json.exists() else {}
    records: dict[str, dict] = existing.get("records", {})

    fetched = 0
    errors: list[str] = []
    for r in rows:
        doi = norm_doi(r["doi"])
        if not doi:
            continue
        if doi in records and records[doi].get("openalex_id"):
            continue
        encoded = urllib.parse.quote(f"https://doi.org/{doi}", safe="/:")
        url = f"https://api.openalex.org/works/{encoded}?mailto={urllib.parse.quote(email)}"
        w, status, err = http_get_json(url, email=email, sleep_sec=sleep_sec)
        if not w:
            errors.append(f"{doi}: {err}")
            continue

        cc_set: set[str] = set()
        inst_names: list[str] = []
        for auth in w.get("authorships", []):
            for c in auth.get("countries") or []:
                if c:
                    cc_set.add(c.upper())
            for inst in auth.get("institutions") or []:
                if inst.get("country_code"):
                    cc_set.add(inst["country_code"].upper())
                if inst.get("display_name") and inst["display_name"] not in inst_names:
                    inst_names.append(inst["display_name"])

        biblio = w.get("biblio") or {}
        first_p = biblio.get("first_page") or ""
        last_p = biblio.get("last_page") or ""
        pages = f"{first_p}-{last_p}" if first_p and last_p and first_p != last_p else first_p
        oa = w.get("open_access") or {}
        pt = w.get("primary_topic") or {}
        subf = pt.get("subfield") or {}
        fld = pt.get("field") or {}

        records[doi] = {
            "doi": doi,
            "openalex_id": w.get("id", ""),
            "publication_year": w.get("publication_year"),
            "country_codes": sorted(cc_set),
            "institution_names": inst_names[:4],
            "oa_status": oa.get("oa_status", "closed"),
            "oa_url": oa.get("oa_url") or "",
            "volume": biblio.get("volume") or "",
            "issue": biblio.get("issue") or "",
            "pages": pages,
            "keywords": "; ".join(k.get("display_name", "") for k in (w.get("keywords") or [])[:8] if k.get("display_name")),
            "primary_topic": pt.get("display_name") or "",
            "subfield": subf.get("display_name") or "",
            "field": fld.get("display_name") or "",
            "referenced_works_count": w.get("referenced_works_count") or 0,
            "cited_by_count": w.get("cited_by_count") or 0,
        }
        fetched += 1

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_cached": len(records),
        "newly_fetched": fetched,
        "errors": errors,
        "records": records,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OpenAlex metadata cached={len(records)} (new={fetched}, errors={len(errors)}) -> {out_json}")
    return payload


def fetch_external_apis(screened_csv: Path, out_json: Path, email: str, sleep_sec: float) -> dict:
    rows = [
        r for r in csv.DictReader(screened_csv.open(encoding="utf-8"))
        if r["screening_status"] == "included" and not (r.get("abstract") or "").strip()
    ]
    existing = json.loads(out_json.read_text(encoding="utf-8")) if out_json.exists() else {}
    records: dict[str, dict] = existing.get("records", {})

    recovered = 0
    s2_429_streak = 0
    for idx, r in enumerate(rows, 1):
        doi = norm_doi(r["doi"])
        if not doi:
            continue
        entry = records.get(doi, {"doi": doi, "title": r["title"]})
        entry["attempts"] = entry.get("attempts", {})

        # 1. EuropePMC
        epmc_url = (
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
            + urllib.parse.urlencode({"query": f'DOI:"{doi}"', "resultType": "core", "format": "json"})
        )
        data, st, err = http_get_json(epmc_url, email=email, sleep_sec=sleep_sec)
        epmc_abs = ""
        if data:
            for item in (data.get("resultList") or {}).get("result") or []:
                if norm_doi(item.get("doi")) == doi and item.get("abstractText"):
                    epmc_abs = strip_jats_xml(item.get("abstractText"))
                    entry["pmid"] = item.get("pmid", "")
                    entry["pmcid"] = item.get("pmcid", "")
                    break
        entry["attempts"]["europepmc"] = {"status": st, "err": err, "found_abstract": bool(epmc_abs)}
        if epmc_abs:
            entry["europepmc_abstract"] = epmc_abs

        # 2. PubMed E-utilities (if no EuropePMC abstract yet)
        pm_abs = ""
        if not epmc_abs:
            esearch_url = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
                + urllib.parse.urlencode({"db": "pubmed", "term": f"{doi}[DOI]", "retmode": "json"})
            )
            es_data, st2, err2 = http_get_json(esearch_url, email=email, sleep_sec=sleep_sec)
            idlist = (es_data or {}).get("esearchresult", {}).get("idlist", [])
            if idlist:
                pmid = idlist[0]
                entry["pmid"] = pmid
                efetch_url = (
                    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
                    + urllib.parse.urlencode({"db": "pubmed", "id": pmid, "retmode": "xml"})
                )
                xml_txt, st_ef, err_ef = http_get_text(efetch_url, email=email, sleep_sec=sleep_sec)
                if xml_txt:
                    try:
                        root = ET.fromstring(xml_txt)
                        parts = ["".join(el.itertext()).strip() for el in root.findall(".//AbstractText")]
                        pm_abs = " ".join(p for p in parts if p)
                    except ET.ParseError:
                        pass
            entry["attempts"]["pubmed"] = {"status": st2, "err": err2, "found_abstract": bool(pm_abs)}
            if pm_abs:
                entry["pubmed_abstract"] = pm_abs

        # 3. Crossref (only if still missing abstract)
        cr_abs = ""
        if not epmc_abs and not pm_abs:
            cr_url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}?mailto={urllib.parse.quote(email)}"
            cr_data, st3, err3 = http_get_json(cr_url, email=email, sleep_sec=sleep_sec)
            if cr_data and (cr_data.get("message") or {}).get("abstract"):
                cr_abs = strip_jats_xml(cr_data["message"]["abstract"])
            entry["attempts"]["crossref"] = {"status": st3, "err": err3, "found_abstract": bool(cr_abs)}
            if cr_abs:
                entry["crossref_abstract"] = cr_abs

        # 4. Semantic Scholar (only if still missing abstract and not rate-limited out)
        s2_abs = ""
        if not epmc_abs and not pm_abs and not cr_abs and s2_429_streak < 2:
            s2_url = (
                f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi, safe='')}"
                "?fields=abstract,tldr,openAccessPdf"
            )
            s2_data, st4, err4 = http_get_json(s2_url, email=email, sleep_sec=max(sleep_sec, 0.8), max_retries=0)
            if st4 == 429:
                s2_429_streak += 1
            elif s2_data:
                s2_429_streak = 0
                s2_abs = (s2_data.get("abstract") or "").strip()
                tldr_obj = s2_data.get("tldr") or {}
                if tldr_obj.get("text"):
                    entry["s2_tldr"] = tldr_obj["text"].strip()
                oa_pdf = s2_data.get("openAccessPdf") or {}
                if oa_pdf.get("url"):
                    entry["s2_oa_url"] = oa_pdf["url"]
            entry["attempts"]["semanticscholar"] = {"status": st4, "err": err4, "found_abstract": bool(s2_abs)}
            if s2_abs:
                entry["semanticscholar_abstract"] = s2_abs

        found_src = next(
            (s for s, k in (("europepmc", "europepmc_abstract"), ("pubmed", "pubmed_abstract"),
                           ("crossref", "crossref_abstract"), ("semanticscholar", "semanticscholar_abstract"))
             if entry.get(k)),
            "none",
        )
        if found_src != "none":
            recovered += 1
        print(f"  [{idx}/{len(rows)}] {doi} -> abstract={found_src}", flush=True)
        records[doi] = entry

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "targets_queried": len(rows),
        "verbatim_abstracts_recovered": recovered,
        "records": records,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"External API check queried={len(rows)}, recovered={recovered} -> {out_json}")
    return payload


def parse_scopus_csv_text(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    records = []
    for row in reader:
        doi = norm_doi(row.get("DOI") or row.get("doi"))
        title = (row.get("Title") or row.get("title") or "").strip()
        if not doi and not title:
            continue
        records.append({
            "source_db": "Scopus",
            "doi": doi,
            "norm_title": norm_title(title),
            "year": (row.get("Year") or "").strip(),
            "title": title,
            "authors": (row.get("Authors") or "").strip(),
            "journal": (row.get("Source title") or "").strip(),
            "abstract": (row.get("Abstract") or "").strip(),
        })
    return records


def parse_wos_bib_text(text: str) -> list[dict]:
    records = []
    pos = 0
    pattern = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,")
    while True:
        m = pattern.search(text, pos)
        if not m:
            break
        cursor = m.end()
        depth = 1
        while cursor < len(text) and depth > 0:
            if text[cursor] == "{":
                depth += 1
            elif text[cursor] == "}":
                depth -= 1
            cursor += 1
        body = text[m.end():cursor - 1]
        pos = cursor
        fields: dict[str, str] = {}
        for fm in re.finditer(r"([A-Za-z_-]+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body):
            k = fm.group(1).lower()
            v = re.sub(r"\s+", " ", fm.group(2).replace("{", "").replace("}", "")).strip()
            fields[k] = v
        doi = norm_doi(fields.get("doi") or fields.get("di"))
        title = fields.get("title") or fields.get("ti") or ""
        if not doi and not title:
            continue
        records.append({
            "source_db": "WoS",
            "doi": doi,
            "norm_title": norm_title(title),
            "year": fields.get("year") or fields.get("py") or "",
            "title": title,
            "authors": fields.get("author") or fields.get("au") or "",
            "journal": fields.get("journal") or fields.get("so") or "",
            "abstract": fields.get("abstract") or fields.get("ab") or "",
        })
    return records


def diff_external_records(
    raw_csv: Path,
    scopus_csv: Path | None,
    wos_bib: Path | None,
    delta_out: Path,
) -> list[dict]:
    existing_rows = list(csv.DictReader(raw_csv.open(encoding="utf-8")))
    seen_dois = {norm_doi(r["doi"]) for r in existing_rows if norm_doi(r["doi"])}
    seen_titles = {norm_title(r["title"]) for r in existing_rows if norm_title(r["title"])}

    incoming: list[dict] = []
    if scopus_csv:
        incoming.extend(parse_scopus_csv_text(scopus_csv.read_text(encoding="utf-8")))
    if wos_bib:
        incoming.extend(parse_wos_bib_text(wos_bib.read_text(encoding="utf-8")))

    delta: list[dict] = []
    for rec in incoming:
        if rec["doi"] and rec["doi"] in seen_dois:
            continue
        if rec["norm_title"] and rec["norm_title"] in seen_titles:
            continue
        if rec["doi"]:
            seen_dois.add(rec["doi"])
        if rec["norm_title"]:
            seen_titles.add(rec["norm_title"])
        delta.append(rec)

    delta_out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["source_db", "doi", "year", "title", "authors", "journal", "abstract"]
    with delta_out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in delta:
            w.writerow({k: r.get(k, "") for k in fields})
    print(f"External DB diff: incoming={len(incoming)}, net_new={len(delta)} -> {delta_out}")
    return delta


def run_self_test() -> int:
    scopus_sample = (
        'Authors,Title,Year,"Source title",DOI,"Cited by",Abstract\n'
        '"Test, A.","Biosecure Feed Routing",2025,"EJOR","10.1016/j.ejor.2099.0001",5,"Sample Scopus abstract"\n'
        '"Dup, B.","The Fish Feed Production Routing Problem",2022,"COR","10.1016/j.cor.2022.105806",10,"Duplicate DOI"\n'
    )
    wos_sample = (
        '@article{WOS:0001,\n'
        'author = {Tester, B.},\n'
        'title = {{Location-Routing for Wash Stations}},\n'
        'journal = {COR},\n'
        'year = {2026},\n'
        'doi = {10.1016/j.cor.2099.0002},\n'
        'abstract = {Sample WoS abstract}\n'
        '}\n'
    )
    sc = parse_scopus_csv_text(scopus_sample)
    ws = parse_wos_bib_text(wos_sample)
    assert len(sc) == 2 and sc[0]["doi"] == "10.1016/j.ejor.2099.0001"
    assert len(ws) == 1 and ws[0]["doi"] == "10.1016/j.cor.2099.0002"
    assert strip_jats_xml("<jats:p>Hello &amp; world</jats:p>") == "Hello & world"
    assert classify_geographic_region(["ES", "GB"]) == "Europe"
    assert classify_geographic_region(["ES", "US"]) == "Multi-Region"
    print("SELF-TEST PASSED: Scopus CSV parser, WoS BibTeX parser, JATS stripper, region classifier.")
    return 0


def build_wave2_outputs(repo: Path) -> dict:
    screened_rows = list(csv.DictReader((repo / "data/prisma_screened_corpus.csv").open(encoding="utf-8")))
    wave1_coded = list(csv.DictReader((repo / "taxonomy/wave1_coded_studies.csv").open(encoding="utf-8")))
    oa_meta_all = json.loads((repo / "data/wave2_openalex_work_meta.json").read_text(encoding="utf-8")).get("records", {})
    ext_cache = (
        json.loads((repo / "data/wave2_external_api_cache.json").read_text(encoding="utf-8")).get("records", {})
        if (repo / "data/wave2_external_api_cache.json").exists()
        else {}
    )
    curated = (
        json.loads((repo / "data/wave2_curated_verifications.json").read_text(encoding="utf-8"))
        if (repo / "data/wave2_curated_verifications.json").exists()
        else {}
    )
    curated_studies: dict[str, dict] = curated.get("by_doi", {})
    core_feed_deep_map: dict[str, dict] = curated.get("core_feed_deep_by_doi", {})

    scr_by_doi = {
        norm_doi(r["doi"]): r
        for r in screened_rows
        if r["screening_status"] == "included"
    }

    enriched_rows: list[dict] = []
    wave2_coded_rows: list[dict] = []
    core_feed_rows: list[dict] = []

    src_counter: Counter[str] = Counter()
    oa_status_counter: Counter[str] = Counter()
    venue_counter: Counter[str] = Counter()
    region_counter: Counter[str] = Counter()
    recovered_via_api = 0
    verified_secondary = 0

    for w1 in wave1_coded:
        doi = norm_doi(w1["doi"])
        sr = scr_by_doi[doi]
        oa_meta = oa_meta_all.get(doi, {})
        ext = ext_cache.get(doi, {})
        cur = curated_studies.get(doi, {})

        citekey = cur.get("canonical_citekey") or CITEKEY_CANONICAL_MAP.get(w1["citekey"], w1["citekey"])
        study_role = sr["study_role"]
        oa_abs = (sr.get("abstract") or "").strip()

        abstract_source = ""
        abstract_enriched = ""
        verified_notes = ""

        if oa_abs:
            abstract_source = "openalex"
            abstract_enriched = oa_abs
        elif ext.get("europepmc_abstract"):
            abstract_source = "europepmc"
            abstract_enriched = ext["europepmc_abstract"]
            recovered_via_api += 1
        elif ext.get("pubmed_abstract"):
            abstract_source = "pubmed"
            abstract_enriched = ext["pubmed_abstract"]
            recovered_via_api += 1
        elif ext.get("crossref_abstract"):
            abstract_source = "crossref"
            abstract_enriched = ext["crossref_abstract"]
            recovered_via_api += 1
        elif ext.get("semanticscholar_abstract"):
            abstract_source = "semanticscholar"
            abstract_enriched = ext["semanticscholar_abstract"]
            recovered_via_api += 1
        elif w1["verified_level"] == "full_text":
            abstract_source = "full_text_pdf_anchor"
            verified_notes = cur.get("verified_summary") or w1["notes"]
            verified_secondary += 1
        elif cur.get("verified_summary"):
            abstract_source = "verified_editorial_summary"
            verified_notes = cur["verified_summary"]
            if ext.get("s2_tldr"):
                verified_notes += f" | S2_TLDR: {ext['s2_tldr']}"
            verified_secondary += 1
        else:
            abstract_source = "unavailable"
            if ext.get("s2_tldr"):
                verified_notes = f"S2_TLDR: {ext['s2_tldr']}"

        if abstract_enriched and cur.get("verified_summary"):
            verified_notes = cur["verified_summary"]

        src_counter[abstract_source] += 1
        ccs = oa_meta.get("country_codes") or []
        if not ccs and cur.get("country_codes"):
            ccs = cur["country_codes"]
        region = classify_geographic_region(ccs)
        venue_domain = classify_venue_domain(w1["journal"], oa_meta, study_role)
        oa_status = oa_meta.get("oa_status") or ("gold" if sr.get("is_oa") == "True" else "closed")
        oa_url = oa_meta.get("oa_url") or ext.get("s2_oa_url") or ""

        oa_status_counter[oa_status] += 1
        venue_counter[venue_domain] += 1
        region_counter[region] += 1

        authors_clean = cur.get("authors") or w1["authors"]
        year_clean = cur.get("year") or w1["year"]

        enriched_rows.append({
            "citekey": citekey,
            "year": year_clean,
            "authors": authors_clean,
            "title": w1["title"],
            "journal": w1["journal"],
            "volume": oa_meta.get("volume", ""),
            "issue": oa_meta.get("issue", ""),
            "pages": oa_meta.get("pages", ""),
            "doi": doi,
            "stream": w1["stream"],
            "study_role": study_role,
            "venue_domain": venue_domain,
            "country_codes": ";".join(ccs),
            "geographic_region": region,
            "oa_status": oa_status,
            "oa_url": oa_url,
            "cited_by_count": sr.get("cited_by_count", 0),
            "referenced_works_count": oa_meta.get("referenced_works_count", 0),
            "keywords": oa_meta.get("keywords", ""),
            "primary_topic": oa_meta.get("primary_topic", ""),
            "abstract_source": abstract_source,
            "abstract_enriched": abstract_enriched,
            "verified_notes": verified_notes,
        })

        # Update taxonomy row cleanly
        w2 = dict(w1)
        w2["citekey"] = citekey
        w2["authors"] = authors_clean
        w2["year"] = year_clean
        coding_patch = cur.get("coding_patch") or {}
        for k, v in coding_patch.items():
            if k in w2 and v:
                w2[k] = v
        wave2_coded_rows.append(w2)

        if study_role == "Core_Feed_VRP":
            deep = core_feed_deep_map.get(doi)
            if not deep:
                raise ValueError(f"Missing deep Core_Feed_VRP coding for {doi}")
            deep_row = {"citekey": citekey, "year": year_clean, "authors": authors_clean, "journal": w1["journal"], "doi": doi}
            for col in CORE_FEED_FIELDS:
                if col not in deep_row:
                    deep_row[col] = deep.get(col) if deep.get(col) is not None else w2.get(col, "unspecified_in_abstract")
            core_feed_rows.append(deep_row)

    # Sort deterministically
    enriched_rows.sort(key=lambda r: (-(int(r["year"]) if str(r["year"]).isdigit() else 0), r["citekey"]))
    wave2_coded_rows.sort(key=lambda r: (-(int(r["year"]) if str(r["year"]).isdigit() else 0), r["citekey"]))
    core_feed_rows.sort(key=lambda r: (-(int(r["year"]) if str(r["year"]).isdigit() else 0), r["citekey"]))

    # Export enriched CSV
    enriched_fields = list(enriched_rows[0].keys())
    with (repo / "data/wave2_enriched_corpus.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=enriched_fields)
        w.writeheader()
        w.writerows(enriched_rows)

    # Export wave2 coded CSV
    with (repo / "taxonomy/wave2_coded_studies.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TEMPLATE_FIELDNAMES)
        w.writeheader()
        w.writerows(wave2_coded_rows)

    # Export Core Feed Deep Matrix CSV
    with (repo / "taxonomy/core_feed_vrp_deep_matrix.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CORE_FEED_FIELDS)
        w.writeheader()
        w.writerows(core_feed_rows)

    # Enrichment log
    oa_ts = json.loads((repo / "data/wave2_openalex_work_meta.json").read_text(encoding="utf-8")).get("generated_at_utc", "")
    log_out = {
        "openalex_meta_timestamp_utc": oa_ts,
        "total_included": len(enriched_rows),
        "core_feed_vrp_count": len(core_feed_rows),
        "abstract_source_breakdown": dict(src_counter),
        "verbatim_abstracts_total": sum(src_counter[s] for s in ("openalex", "europepmc", "pubmed", "crossref", "semanticscholar")),
        "recovered_verbatim_via_external_apis": recovered_via_api,
        "verified_secondary_summaries": verified_secondary,
        "oa_status_breakdown": dict(oa_status_counter),
        "venue_domain_breakdown": dict(venue_counter),
        "geographic_region_breakdown": dict(region_counter),
    }
    (repo / "data/wave2_enrichment_log.json").write_text(
        json.dumps(log_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(log_out, indent=2))
    return log_out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root path")
    parser.add_argument("--email", default=DEFAULT_EMAIL)
    parser.add_argument("--sleep", type=float, default=0.4)
    parser.add_argument("--fetch-openalex", action="store_true")
    parser.add_argument("--fetch-external", action="store_true")
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--scopus-csv", default="")
    parser.add_argument("--wos-bib", default="")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if args.self_test:
        return run_self_test()
    if args.fetch_openalex:
        fetch_openalex_metadata(
            repo / "data/prisma_screened_corpus.csv",
            repo / "data/wave2_openalex_work_meta.json",
            args.email,
            args.sleep,
        )
    if args.fetch_external:
        fetch_external_apis(
            repo / "data/prisma_screened_corpus.csv",
            repo / "data/wave2_external_api_cache.json",
            args.email,
            args.sleep,
        )
    if args.scopus_csv or args.wos_bib:
        diff_external_records(
            repo / "data/openalex_raw_corpus.csv",
            Path(args.scopus_csv) if args.scopus_csv else None,
            Path(args.wos_bib) if args.wos_bib else None,
            repo / "data/external_db_delta_pending.csv",
        )
    if args.build:
        build_wave2_outputs(repo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
