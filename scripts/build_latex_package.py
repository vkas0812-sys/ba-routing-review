#!/usr/bin/env python3
"""Build 100%-DOI review_bibliography.bib (97 entries) and table_master_44.tex from verified sources."""

from __future__ import annotations

import argparse
import csv
import re
import unicodedata
from pathlib import Path


CLASSIC_METHODOLOGY_ENTRIES: list[dict[str, str]] = [
    {
        "citekey": "miller1960integer",
        "year": "1960",
        "authors": "C. E. Miller; Albert William Tucker; R. A. Zemlin",
        "title": "Integer Programming Formulation of Traveling Salesman Problems",
        "journal": "Journal of the ACM",
        "volume": "7",
        "issue": "4",
        "pages": "326--329",
        "doi": "10.1145/321043.321046",
    },
    {
        "citekey": "zimmermann1978",
        "year": "1978",
        "authors": "Hans-J\u00fcrgen Zimmermann",
        "title": "Fuzzy programming and linear programming with several objective functions",
        "journal": "Fuzzy Sets and Systems",
        "volume": "1",
        "issue": "1",
        "pages": "45--55",
        "doi": "10.1016/0165-0114(78)90031-3",
    },
    {
        "citekey": "solomon1987",
        "year": "1987",
        "authors": "Marius M. Solomon",
        "title": "Algorithms for the Vehicle Routing and Scheduling Problems with Time Window Constraints",
        "journal": "Operations Research",
        "volume": "35",
        "issue": "2",
        "pages": "254--265",
        "doi": "10.1287/opre.35.2.254",
    },
    {
        "citekey": "desrochers1992",
        "year": "1992",
        "authors": "Martin Desrochers; Jacques Desrosiers; Marius M. Solomon",
        "title": "A New Optimization Algorithm for the Vehicle Routing Problem with Time Windows",
        "journal": "Operations Research",
        "volume": "40",
        "issue": "2",
        "pages": "342--354",
        "doi": "10.1287/opre.40.2.342",
    },
    {
        "citekey": "lai1993possibilistic",
        "year": "1993",
        "authors": "Young-Jou Lai; C. L. Hwang",
        "title": "Possibilistic linear programming for managing interest rate risk",
        "journal": "Fuzzy Sets and Systems",
        "volume": "54",
        "issue": "2",
        "pages": "135--146",
        "doi": "10.1016/0165-0114(93)90271-i",
    },
    {
        "citekey": "liu2002expected",
        "year": "2002",
        "authors": "Baoding Liu; Yian-Kui Liu",
        "title": "Expected value of fuzzy variable and fuzzy expected value models",
        "journal": "IEEE Transactions on Fuzzy Systems",
        "volume": "10",
        "issue": "4",
        "pages": "445--450",
        "doi": "10.1109/tfuzz.2002.800692",
    },
    {
        "citekey": "jimenez2007linear",
        "year": "2007",
        "authors": "Mariano Jim\u00e9nez; Mar Arenas-Parra; Amelia Bilbao-Terol; M. Victoria Rodr\u00edguez",
        "title": "Linear programming with fuzzy parameters: An interactive method resolution",
        "journal": "European Journal of Operational Research",
        "volume": "177",
        "issue": "3",
        "pages": "1599--1609",
        "doi": "10.1016/j.ejor.2005.10.002",
    },
    {
        "citekey": "jepsen2008subset",
        "year": "2008",
        "authors": "Mads Kehlet Jepsen; Bj\u00f8rn Petersen; Simon Spoorendonk; David Pisinger",
        "title": "Subset-Row Inequalities Applied to the Vehicle-Routing Problem with Time Windows",
        "journal": "Operations Research",
        "volume": "56",
        "issue": "2",
        "pages": "497--511",
        "doi": "10.1287/opre.1070.0449",
    },
    {
        "citekey": "mavrotas2009effective",
        "year": "2009",
        "authors": "George Mavrotas",
        "title": "Effective implementation of the $\\varepsilon$-constraint method in Multi-Objective Mathematical Programming problems",
        "journal": "Applied Mathematics and Computation",
        "volume": "213",
        "issue": "2",
        "pages": "455--465",
        "doi": "10.1016/j.amc.2009.03.037",
    },
    {
        "citekey": "page2021prisma",
        "year": "2021",
        "authors": (
            "Matthew James Page; Joanne E. McKenzie; Patrick M. Bossuyt; Isabelle Boutron; "
            "Tammy Hoffmann; Cynthia D. Mulrow; Larissa Shamseer; Jennifer Tetzlaff; Elie A. Akl; "
            "Sue Brennan; Roger Chou; Julie Glanville; Jeremy Grimshaw; Asbj\u00f8rn Hr\u00f3bjartsson; "
            "Manoj Mathew Lalu; Tianjing Li; Elizabeth Loder; Evan Mayo-Wilson; Steve J. McDonald; "
            "Luke Aidan McGuinness; Lesley A. Stewart; James Thomas; Andrea C. Tricco; "
            "Vivian Andrea Welch; Penny F. Whiting; David Moher"
        ),
        "title": "The PRISMA 2020 statement: an updated guideline for reporting systematic reviews",
        "journal": "BMJ",
        "volume": "372",
        "issue": "",
        "pages": "n71",
        "doi": "10.1136/bmj.n71",
    },
]

UNICODE_LATEX_MAP: dict[str, str] = {
    "\u00e1": r"{\'a}", "\u00c1": r"{\'A}",
    "\u00e0": r"{\`a}", "\u00c0": r"{\`A}",
    "\u00e2": r"{\^a}", "\u00c2": r"{\^A}",
    "\u00e4": r'{\"a}', "\u00c4": r'{\"A}',
    "\u00e3": r"{\~a}", "\u00c3": r"{\~A}",
    "\u00e5": r"{\aa}", "\u00c5": r"{\AA}",
    "\u00e6": r"{\ae}", "\u00c6": r"{\AE}",
    "\u00e7": r"{\c{c}}", "\u00c7": r"{\c{C}}",
    "\u00e9": r"{\'e}", "\u00c9": r"{\'E}",
    "\u00e8": r"{\`e}", "\u00c8": r"{\`E}",
    "\u00ea": r"{\^e}", "\u00ca": r"{\^E}",
    "\u00eb": r'{\"e}', "\u00cb": r'{\"E}',
    "\u00ed": r"{\'i}", "\u00cd": r"{\'I}",
    "\u00ec": r"{\`i}", "\u00cc": r"{\`I}",
    "\u00ee": r"{\^i}", "\u00ce": r"{\^I}",
    "\u00ef": r'{\"i}', "\u00cf": r'{\"I}',
    "\u00f1": r"{\~n}", "\u00d1": r"{\~N}",
    "\u00f3": r"{\'o}", "\u00d3": r"{\'O}",
    "\u00f2": r"{\`o}", "\u00d2": r"{\`O}",
    "\u00f4": r"{\^o}", "\u00d4": r"{\^O}",
    "\u00f6": r'{\"o}', "\u00d6": r'{\"O}',
    "\u00f5": r"{\~o}", "\u00d5": r"{\~O}",
    "\u00f8": r"{\o}", "\u00d8": r"{\O}",
    "\u00fa": r"{\'u}", "\u00da": r"{\'U}",
    "\u00f9": r"{\`u}", "\u00d9": r"{\`U}",
    "\u00fb": r"{\^u}", "\u00db": r"{\^U}",
    "\u00fc": r'{\"u}', "\u00dc": r'{\"U}',
    "\u00fd": r"{\'y}", "\u00dd": r"{\'Y}",
    "\u00df": r"{\ss}",
    "\u0105": r"{\k{a}}", "\u0107": r"{\'c}", "\u010d": r"{\v{c}}", "\u010c": r"{\v{C}}",
    "\u0111": r"{\dj}", "\u011b": r"{\v{e}}",
    "\u011f": r"{\u{g}}", "\u011e": r"{\u{G}}",
    "\u0131": r"{\i}", "\u0130": r"{\.{I}}",
    "\u0142": r"{\l}", "\u0141": r"{\L}",
    "\u0144": r"{\'n}", "\u0148": r"{\v{n}}",
    "\u0159": r"{\v{r}}", "\u015b": r"{\'s}", "\u015f": r"{\c{s}}", "\u015e": r"{\c{S}}",
    "\u0161": r"{\v{s}}", "\u0160": r"{\v{S}}", "\u016f": r"{\r{u}}",
    "\u017a": r"{\'z}", "\u017c": r"{\.{z}}", "\u017e": r"{\v{z}}", "\u017d": r"{\v{Z}}",
    "\u2010": "-", "\u2013": "--", "\u2014": "---",
    "\u2018": "`", "\u2019": "'", "\u201c": "``", "\u201d": "''",
    "\u00a0": " ",
}


def to_latex_text(raw: str, is_title: bool = False) -> str:
    txt = unicodedata.normalize("NFC", (raw or "").strip())
    if is_title and "$\\varepsilon$" in txt:
        # Preserve inline math cleanly before escaping
        txt = txt.replace("$\\varepsilon$", "__EPS_MATH__")
    else:
        txt = txt.replace("\\", "")
    # Escape LaTeX metacharacters carefully
    txt = txt.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")
    out: list[str] = []
    for ch in txt:
        if ch in UNICODE_LATEX_MAP:
            out.append(UNICODE_LATEX_MAP[ch])
        elif ord(ch) > 127:
            # Strip leftover combining accents safely to ASCII fallback
            decomposed = "".join(c for c in unicodedata.normalize("NFKD", ch) if not unicodedata.combining(c))
            out.append(decomposed or " ")
        else:
            out.append(ch)
    res = re.sub(r"\s+", " ", "".join(out)).strip()
    if is_title:
        res = res.replace("__EPS_MATH__", "$\\varepsilon$")
    return res


VERIFIED_FULL_AUTHORS_OVERRIDE: dict[str, str] = {
    "buttayothee2026sustainability": (
        "Wanchai Buttayothee; Punyawich Sessomboon; Ming-Lang Tseng; "
        "Ming Kim Lim; Shunichi Ohmori; Krisanarach Nitisiri; Kanchana Sethanan"
    ),
    "bjelland2025maritime": (
        "Anders Bjelland; Aksel Borgen; Sjur Wold; Kjetil Fagerholt; "
        "Dimitri J. Papageorgiou; Kristian Thun; Simen Tung Vadseth"
    ),
    "foroutan2025gis": "Ehsan Foroutan; Hongbo Yu; Jeremiah T. Saliki; Akhilesh Ramachandran",
    "galvis2025mitigating": "Jason A. Galvis; Cesar A. Corzo; Gustavo Machado",
    "martinez2025truck": (
        "Natalia Martinez; Cesar A. Corzo; Gustavo Machado; Abel Bulamu Ekiri; "
        "I\u00f1aki Deza-Cruz; Joaqu\u00edn M. Prada"
    ),
    "sessomboon2025multi": "Punyawich Sessomboon; Kanchana Sethanan; Ming Kim Lim; Krisanarach Nitisiri",
    "ghosh2023closed": "Shyamali Ghosh; Sankar Kumar Roy",
    "wang2023routing": "Nengmin Wang; Wei Cui; Meng Zhang; Qi Jiang",
    "raba2022digital": "David Raba; Rafael D. Tordecilla; Pedro Copado; Angel Alejandro Juan; Daniel Mount",
    "guitian2019routing": "{Guiti\u00e1n de Frutos}, Roque M.; Balbina {Casas-M\u00e9ndez}",
}


VERIFIED_JOURNAL_OVERRIDE: dict[str, str] = {
    "yldrm2026heterogeneous": "Gazi University Journal of Science",
    "kasanah2024integration": "Jurnal Infotel",
    "szmelterjarosz2021neutrosophic": "Journal of Risk and Financial Management",
    "tordecilla2021agile": "Transportation Research Procedia",
    "yoo2021transmission": "Emerging Infectious Diseases",
    "amiama2018spatial": "Journal of Research in Engineering Sciences",
}


def format_authors(authors_raw: str, citekey: str = "") -> str:
    raw = VERIFIED_FULL_AUTHORS_OVERRIDE.get(citekey, (authors_raw or "").strip())
    if ";" in raw:
        parts = [to_latex_text(p.strip()) for p in raw.split(";") if p.strip()]
    elif "&" in raw or "," in raw:
        normalized = raw.replace(", & ", ",").replace(" & ", ",")
        parts = [to_latex_text(p.strip()) for p in normalized.split(",") if p.strip()]
    else:
        parts = [to_latex_text(raw)] if raw else []
    return " and ".join(parts) if parts else "Unknown"


def format_pages(pages_raw: str) -> str:
    p = (pages_raw or "").strip()
    if not p:
        return ""
    if "-" in p and "--" not in p:
        p = p.replace("-", "--", 1)
    if "--" in p:
        a, b = p.split("--", 1)
        if a.strip() == b.strip():
            return a.strip()
    return p


def build_bibtex(repo: Path) -> int:
    w2_rows = list(csv.DictReader((repo / "data/wave2_enriched_corpus.csv").open(encoding="utf-8")))
    all_entries = list(w2_rows) + CLASSIC_METHODOLOGY_ENTRIES
    seen_keys: set[str] = set()

    lines = [
        "% ============================================================================",
        "% MASTER VERIFIED-DOI BIBLIOGRAPHY — ba-routing-review",
        f"% Auto-generated from data/wave2_enriched_corpus.csv ({len(w2_rows)}) + {len(CLASSIC_METHODOLOGY_ENTRIES)} verified classics",
        "% ============================================================================",
        "",
    ]

    for row in all_entries:
        ck = row["citekey"].strip()
        assert ck not in seen_keys, f"Duplicate citekey in bib: {ck}"
        seen_keys.add(ck)
        doi = (row.get("doi") or "").strip()
        assert doi, f"Missing DOI for {ck}"
        year = str(row.get("year") or "").strip()
        authors = format_authors(row.get("authors") or "", ck)
        title = to_latex_text(row.get("title") or "", is_title=True)
        journal_raw = VERIFIED_JOURNAL_OVERRIDE.get(ck, row.get("journal") or "")
        journal = to_latex_text(journal_raw) or "Working Paper / Preprint"
        volume = to_latex_text(str(row.get("volume") or ""))
        issue = to_latex_text(str(row.get("issue") or ""))
        pages = format_pages(str(row.get("pages") or ""))

        lines.append(f"@article{{{ck},")
        lines.append(f"  author  = {{{authors}}},")
        lines.append(f"  title   = {{{{{title}}}}},")
        lines.append(f"  journal = {{{journal}}},")
        if volume:
            lines.append(f"  volume  = {{{volume}}},")
        if issue:
            lines.append(f"  number  = {{{issue}}},")
        if pages:
            lines.append(f"  pages   = {{{pages}}},")
        lines.append(f"  year    = {{{year}}},")
        lines.append(f"  doi     = {{{doi}}}")
        lines.append("}")
        lines.append("")

    out_bib = repo / "references/review_bibliography.bib"
    out_bib.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(all_entries)} entries (100% DOI) -> {out_bib}")
    return len(all_entries)


def tex_esc_cell(text: str) -> str:
    s = unicodedata.normalize("NFC", (text or "").strip())
    s = s.replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")
    s = s.replace("O(mn^4)", r"$O(mn^4)$")
    return s


def build_master_latex_table(repo: Path) -> int:
    rows = list(csv.DictReader((repo / "taxonomy/master_classification_table.csv").open(encoding="utf-8")))
    assert len(rows) == 44, f"Expected 44 rows in master_classification_table.csv, got {len(rows)}"

    stream_short = {
        "Stream_1_Core_Feed_VRP": "S1 Feed",
        "Stream_2_Livestock_VRP": "S2 Livestk",
        "Stream_3_Vet_Epi_CD": "S3 VetEpi",
        "Stream_4_CrossDomain_Risk": "S4 Cross",
        "Target_Synthesis": "Target",
    }
    yn_map = {
        "yes": "Y",
        "no": "--",
        "unspecified": "U",
        "unspecified_in_abstract": "U",
    }

    lines = [
        "% Auto-generated 44-row Master Classification Table (42 Flagships + 2 Companion Targets)",
        "\\begin{landscape}",
        "\\scriptsize",
        "\\setlength{\\tabcolsep}{2.5pt}",
        "\\renewcommand{\\arraystretch}{1.05}",
        "\\begin{longtable}{>{\\raggedright\\arraybackslash}p{1.2cm}>{\\raggedright\\arraybackslash}p{3.15cm}c>{\\raggedright\\arraybackslash}p{2.65cm}lccccccc>{\\raggedright\\arraybackslash}p{5.55cm}}",
        "\\caption{Unified four-axis classification of the 42 flagship literature models across Streams 1--4 plus the two companion biosecurity routing targets (\\texttt{BA-VRP} and \\texttt{BA-LRP}).}\\label{tab:master44}\\\\",
        "\\toprule",
        "Stream & Study & Year & Domain & (D, N, O, U) & MD & HF & MC & TW & V\\textsubscript{sm} & C\\&D & SD & Solver / Paradigm \\\\",
        "\\midrule",
        "\\endfirsthead",
        "\\multicolumn{13}{l}{\\tablename\\ \\thetable{} -- continued from previous page} \\\\",
        "\\toprule",
        "Stream & Study & Year & Domain & (D, N, O, U) & MD & HF & MC & TW & V\\textsubscript{sm} & C\\&D & SD & Solver / Paradigm \\\\",
        "\\midrule",
        "\\endhead",
        "\\bottomrule",
        "\\multicolumn{13}{p{21.0cm}}{\\footnotesize Abbreviations: MD=Multi-Depot; HF=Heterogeneous Fleet; MC=Multi-Compartment; TW=Time Windows; V\\textsubscript{sm}=Rural road limits; C\\&D=Truck wash; SD=Split Delivery; Y=Yes; U=Unspecified.} \\\\",
        "\\endlastfoot",
    ]

    for r in rows:
        sg = stream_short[r["stream_group"]]
        ck = r["citekey"]
        if ck in ("ba_vrp_target", "ba_lrp_target"):
            label = r"\textbf{\texttt{BA-VRP}}" if ck == "ba_vrp_target" else r"\textbf{\texttt{BA-LRP}}"
        else:
            label = f"\\citet{{{ck}}}"
        yr = r["year"]
        dom = tex_esc_cell(r["domain_species"].replace("_", " "))
        u_short = r["axis4_uncertainty"].split(" ", 1)[0]
        dnou = tex_esc_cell(f"({r['axis1_dynamics']}, {r['axis2_architecture']}, {r['axis3_risk_obj']}, {u_short})")
        flags = " & ".join(yn_map[r[k]] for k in (
            "multi_depot", "hetero_fleet", "multi_compartment", "time_windows",
            "road_access_vsmall", "cd_wash", "split_delivery"
        ))
        raw_sol = (r["solution_method"] or "").strip()
        if len(raw_sol) > 48:
            raw_sol = raw_sol[:45].rstrip() + "..."
        sol = tex_esc_cell(raw_sol)
        ex = r["exact_or_approx"]
        if ex != "N/A":
            sol = f"{ex}: {sol}"
        lines.append(f"{sg} & {label} & {yr} & {dom} & {dnou} & {flags} & {sol} \\\\")

    lines.append("\\end{longtable}")
    lines.append("\\end{landscape}")
    lines.append("")

    out_tex = repo / "manuscript/latex/sections/table_master_44.tex"
    out_tex.parent.mkdir(parents=True, exist_ok=True)
    out_tex.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote 44-row LaTeX master table -> {out_tex}")
    return len(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    build_bibtex(repo)
    build_master_latex_table(repo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
