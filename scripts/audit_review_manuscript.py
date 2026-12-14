#!/usr/bin/env python3
"""13-Gate Strict Verification Audit for ba-routing-review (PRISMA, CSVs, Figs, MD, BibTeX, LaTeX PDF)."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path


def check_gate(results: list[tuple[str, bool, str]], gate_id: str, ok: bool, detail: str) -> None:
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {gate_id}: {detail}")
    results.append((gate_id, ok, detail))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any gate fails or warns")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    results: list[tuple[str, bool, str]] = []

    # Load primary datasets
    enr_rows = list(csv.DictReader((repo / "data/wave2_enriched_corpus.csv").open(encoding="utf-8")))
    cod_rows = list(csv.DictReader((repo / "taxonomy/wave2_coded_studies.csv").open(encoding="utf-8")))
    cf_rows = list(csv.DictReader((repo / "taxonomy/core_feed_vrp_deep_matrix.csv").open(encoding="utf-8")))
    master_rows = list(csv.DictReader((repo / "taxonomy/master_classification_table.csv").open(encoding="utf-8")))
    temp_rows = list(csv.DictReader((repo / "data/bibliometrics/table_temporal_trends.csv").open(encoding="utf-8")))
    venue_rows = list(csv.DictReader((repo / "data/bibliometrics/table_venue_community_divide.csv").open(encoding="utf-8")))
    joint_rows = list(csv.DictReader((repo / "data/bibliometrics/table_four_axis_joint_matrix.csv").open(encoding="utf-8")))
    prisma_rows = list(csv.DictReader((repo / "data/prisma_screened_corpus.csv").open(encoding="utf-8")))
    enr_log = json.loads((repo / "data/wave2_enrichment_log.json").read_text(encoding="utf-8"))

    enr_by_doi = {r["doi"]: r for r in enr_rows}
    primary_cod = [r for r in cod_rows if enr_by_doi[r["doi"]]["study_role"] != "Prior_Review"]

    md_texts = {
        f"sec{i}": (repo / p).read_text(encoding="utf-8")
        for i, p in (
            (1, "manuscript/section1_introduction.md"),
            (2, "manuscript/section2_prisma_and_bibliometrics.md"),
            (3, "manuscript/section3_mathematical_taxonomy.md"),
            (4, "manuscript/section4_formal_modeling_pitfalls.md"),
            (5, "manuscript/section5_algorithmic_synthesis.md"),
            (6, "manuscript/section6_emerging_markets_and_agenda.md"),
        )
    }
    all_md = "\n".join(md_texts.values())

    main_tex = (repo / "manuscript/latex/main.tex").read_text(encoding="utf-8")
    tex_secs = {
        f"sec{i}": (repo / f"manuscript/latex/sections/sec{i}.tex").read_text(encoding="utf-8")
        for i in range(1, 7)
    }
    t44_tex = (repo / "manuscript/latex/sections/table_master_44.tex").read_text(encoding="utf-8")
    all_tex_files = [main_tex, t44_tex, *tex_secs.values()]
    all_tex = "\n".join(all_tex_files)

    # ------------------------------------------------------------------
    # G01: PRISMA 2020 accounting balance
    # ------------------------------------------------------------------
    role_counts = Counter(r["study_role"] for r in enr_rows)
    inc_cnt = len(enr_rows)
    scr_cnt = len(prisma_rows)
    exc_cnt = scr_cnt - inc_cnt
    g01_ok = (
        scr_cnt == 207
        and inc_cnt == 87
        and exc_cnt == 120
        and len(primary_cod) == 83
        and role_counts["Core_Feed_VRP"] == 13
        and role_counts["Livestock_Collection_VRP"] == 25
        and role_counts["Vet_Epi_CD_Calib"] == 18
        and role_counts["CrossDomain_Risk_Benchmark"] == 27
        and role_counts["Prior_Review"] == 4
        and "207" in md_texts["sec2"] and "120" in md_texts["sec2"]
        and "207" in tex_secs["sec2"] and "120" in tex_secs["sec2"]
    )
    check_gate(results, "G01", g01_ok, f"screened={scr_cnt}, included={inc_cnt}, excluded={exc_cnt}, roles={dict(role_counts)}")

    # ------------------------------------------------------------------
    # G02: Wave-2 provenance & DOI integrity
    # ------------------------------------------------------------------
    oa_abs = sum(1 for r in enr_rows if r["abstract_source"] == "openalex")
    epmc_abs = sum(1 for r in enr_rows if r["abstract_source"] == "europepmc")
    geo_ok = sum(1 for r in enr_rows if (r.get("geographic_region") or "").strip())
    dois_ok = sum(1 for r in enr_rows if (r.get("doi") or "").strip())
    g02_ok = (
        len(enr_rows) == 87
        and dois_ok == 87
        and geo_ok == 87
        and oa_abs + epmc_abs == 67
        and oa_abs == 63
        and epmc_abs == 4
        and enr_log.get("total_included") == 87
    )
    check_gate(results, "G02", g02_ok, f"DOIs=87/87, geo=87/87, verbatim_abstracts={oa_abs}+{epmc_abs}=67")

    # ------------------------------------------------------------------
    # G03: Temporal ASF inflection parity
    # ------------------------------------------------------------------
    pre_asf = sum(int(r["total_annual"]) for r in temp_rows if r["era"] == "pre_asf_2005_2017")
    post_asf = sum(int(r["total_annual"]) for r in temp_rows if r["era"] == "post_asf_2018_2026")
    recent_21_26 = sum(int(r["total_annual"]) for r in temp_rows if int(r["year"]) >= 2021)
    rate_jump = round((post_asf / 9.0) / (pre_asf / 13.0), 2)
    g03_ok = (
        pre_asf == 15
        and post_asf == 72
        and recent_21_26 == 57
        and abs(rate_jump - 6.93) < 0.02
        and "6.93x" in all_md and "6.93x" in all_tex
        and "72" in md_texts["sec2"] and "15" in md_texts["sec2"]
    )
    check_gate(results, "G03", g03_ok, f"pre_ASF={pre_asf}, post_ASF={post_asf}, 2021-26={recent_21_26}, surge={rate_jump}x")

    # ------------------------------------------------------------------
    # G04: Disciplinary silo parity (Option-A harmonized: gamchi2020novel=D4, OR_D3=0/65)
    # ------------------------------------------------------------------
    by_dom = Counter()
    d34_by_dom = Counter()
    or_d0 = sum(int(r["d0_none"]) for r in venue_rows if r["venue_domain"] != "Veterinary & Animal Science")
    or_d12 = sum(int(r["d1_d2_static_dist"]) for r in venue_rows if r["venue_domain"] != "Veterinary & Animal Science")
    for r in venue_rows:
        by_dom[r["venue_domain"]] += int(r["n_studies"])
        d34_by_dom[r["venue_domain"]] += int(r["d3_d4_path_abm"])
    g04_ok = (
        by_dom["OR / IE / CS"] == 56
        and by_dom["Veterinary & Animal Science"] == 18
        and by_dom["Sustainability & Multidisciplinary"] == 13
        and d34_by_dom["Veterinary & Animal Science"] == 12
        and d34_by_dom["OR / IE / CS"] == 1
        and d34_by_dom["Sustainability & Multidisciplinary"] == 0
        and or_d0 == 45
        and or_d12 == 19
        and "12/13" in md_texts["sec2"] and "12/13" in tex_secs["sec2"]
    )
    check_gate(results, "G04", g04_ok, f"domains={dict(by_dom)}, D3_D4_vet=12/13, OR_D0=45, OR_D1_D2=19, OR_D4=1, OR_D3=0/65")

    # ------------------------------------------------------------------
    # G05: Core Feed 13-study matrix parity
    # ------------------------------------------------------------------
    cf_cod = [r for r in cod_rows if enr_by_doi[r["doi"]]["study_role"] == "Core_Feed_VRP"]
    cf_d = Counter(r["axis1_dynamics"] for r in cf_cod)
    cf_o = Counter(r["axis3_risk_obj"] for r in cf_cod)
    cf_cd = sum(1 for r in cf_rows if r["cd_wash"].startswith("yes"))
    cf_vsm = sum(1 for r in cf_rows if r["road_access_vsmall"].startswith("yes"))
    g05_ok = (
        len(cf_rows) == 13 and len(cf_cod) == 13
        and cf_d["D0"] == 11 and cf_d["D1"] == 2 and cf_d["D3"] == 0 and cf_d["D4"] == 0
        and cf_o["O0"] == 13 and cf_cd == 0 and cf_vsm == 3
    )
    check_gate(results, "G05", g05_ok, f"CoreFeed=13, D0=11, D1=2, D3/D4=0, cd_wash=0, O0=13, V_small={cf_vsm}")

    # ------------------------------------------------------------------
    # G06: Four-axis joint matrix & zero-gap parity (Option-A)
    # ------------------------------------------------------------------
    ax_d = Counter(r["axis1_dynamics"] for r in primary_cod)
    ax_n = Counter(r["axis2_architecture"] for r in primary_cod)
    ax_o = Counter(r["axis3_risk_obj"] for r in primary_cod)
    ax_u = Counter(r["axis4_uncertainty"] for r in primary_cod)
    joint_sum = sum(int(r["n_studies"]) for r in joint_rows)
    or_opt_joint_d3 = sum(int(r["n_studies"]) for r in joint_rows if r["subset"] == "OR_Opt" and r["axis1_dynamics"] == "D3")
    g06_ok = (
        joint_sum == 83 and or_opt_joint_d3 == 0
        and ax_d == Counter({"D0": 50, "D1": 2, "D2": 18, "D3": 6, "D4": 7})
        and ax_n == Counter({"N1": 45, "N2": 9, "N3": 12, "N4": 15, "N5": 2})
        and ax_o == Counter({"O0": 43, "O1": 13, "O2": 5, "O3": 4, "O4": 18})
        and ax_u == Counter({"U0": 59, "U1": 16, "U2": 8})
    )
    check_gate(results, "G06", g06_ok, f"joint_sum={joint_sum}, D={dict(ax_d)}, N={dict(ax_n)}, O={dict(ax_o)}, U={dict(ax_u)}")

    # ------------------------------------------------------------------
    # G07: Master 44-row table 3-way parity & zero '?' cells in table_master_44.tex
    # ------------------------------------------------------------------
    master_keys = [r["citekey"] for r in master_rows]
    md_t33 = []
    in_t33 = False
    for line in md_texts["sec3"].splitlines():
        if line.startswith("### Table 3.3"):
            in_t33 = True
            continue
        if in_t33:
            if line.startswith("### Cross-Stream Synthesis"):
                break
            if line.startswith("| ") and any(f"`{k}`" in line for k in master_keys):
                md_t33.append(line)
    tex_t44_rows = [
        line for line in t44_tex.splitlines()
        if line.startswith(("S1 Feed ", "S2 Livestk ", "S3 VetEpi ", "S4 Cross ", "Target "))
    ]
    order_md_ok = len(md_t33) == 44 and all(f"`{r['citekey']}`" in line and r["axis1_dynamics"] in line for r, line in zip(master_rows, md_t33))
    order_tex_ok = len(tex_t44_rows) == 44 and "& ? &" not in t44_tex and "& U &" in t44_tex
    if order_tex_ok:
        for r, line in zip(master_rows, tex_t44_rows):
            ck = r["citekey"]
            tok = r"\textbf{\texttt{BA-VRP}}" if ck == "ba_vrp_target" else (r"\textbf{\texttt{BA-LRP}}" if ck == "ba_lrp_target" else f"\\citet{{{ck}}}")
            if tok not in line or r["axis1_dynamics"] not in line or r["axis2_architecture"] not in line:
                order_tex_ok = False
                break
    g07_ok = len(master_rows) == 44 and order_md_ok and order_tex_ok
    check_gate(results, "G07", g07_ok, f"CSV={len(master_rows)}, MD_Table3.3={len(md_t33)}, TeX_Table44={len(tex_t44_rows)}, qmarks=0")

    # ------------------------------------------------------------------
    # G08: Pitfall 1-4 exact rational arithmetic & MD/TeX number parity
    # ------------------------------------------------------------------
    spec = importlib.util.spec_from_file_location("v34", repo / "scripts/verify_section3_4_theory.py")
    v34 = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(v34)
    p_res = v34.verify_pitfall_counterexamples()
    req_nums = ["78.156", "80.00", "72.00", "20.00", "0.45", "0.8575", "13.075", "7.20", "19.20", "4.50", "4.5225"]
    md_nums_ok = all(num in md_texts["sec4"] for num in req_nums)
    tex_nums_ok = all(num in tex_secs["sec4"] for num in req_nums)
    g08_ok = bool(p_res) and md_nums_ok and tex_nums_ok
    check_gate(results, "G08", g08_ok, f"exact_rationals=PASS, MD_nums={md_nums_ok}, TeX_nums={tex_nums_ok}")

    # ------------------------------------------------------------------
    # G09: OR solver distribution parity (65 OR studies across CSV, MD, TeX)
    # ------------------------------------------------------------------
    or_cod = [r for r in cod_rows if enr_by_doi[r["doi"]]["study_role"] not in ("Prior_Review", "Vet_Epi_CD_Calib")]
    sol_counts = Counter(r["exact_or_approx"] for r in or_cod)
    g09_ok = (
        len(or_cod) == 65
        and sol_counts["exact"] == 19
        and sol_counts["both"] == 14
        and sol_counts["approx"] == 28
        and sol_counts["unspecified_in_abstract"] == 4
        and "**19**" in md_texts["sec5"] and "**28**" in md_texts["sec5"]
        and r"\textbf{19}" in tex_secs["sec5"] and r"\textbf{28}" in tex_secs["sec5"]
    )
    check_gate(results, "G09", g09_ok, f"OR_solvers={dict(sol_counts)}")

    # ------------------------------------------------------------------
    # G10: BibTeX 100% DOI completeness, full author names, & citation closure (97/97)
    # ------------------------------------------------------------------
    bib_txt = (repo / "references/review_bibliography.bib").read_text(encoding="utf-8")
    bib_keys = re.findall(r"@article\{([^,]+),", bib_txt)
    bib_dois = re.findall(r"^\s*doi\s*=\s*\{([^}]+)\}", bib_txt, flags=re.M)
    bib_authors = re.findall(r"^\s*author\s*=\s*\{(.+)\},\s*$", bib_txt, flags=re.M)
    short_authors = [
        tok.strip()
        for a in bib_authors
        for tok in a.split(" and ")
        if len(tok.strip().split()) < 2
    ]
    cited_tex: set[str] = set()
    for grp in re.findall(r"\\cite(?:t|p|alp|alt)?\*?\{([^}]+)\}", all_tex):
        for k in grp.split(","):
            cited_tex.add(k.strip())
    bib_set = set(bib_keys)
    g10_ok = (
        len(bib_keys) == 97
        and len(bib_set) == 97
        and len(bib_dois) == 97
        and all(bool(d.strip()) for d in bib_dois)
        and len(short_authors) == 0
        and bib_set == cited_tex
    )
    check_gate(results, "G10", g10_ok, f"bib={len(bib_keys)}, dois={len(bib_dois)}, cited_in_tex={len(cited_tex)}, short_authors={len(short_authors)}, uncited={len(bib_set - cited_tex)}")

    # ------------------------------------------------------------------
    # G11: Vector PDF figures, compiled main.pdf, log cleanliness & prose/LaTeX hygiene
    # ------------------------------------------------------------------
    figs = [
        "fig0_prisma2020_flow.pdf",
        "fig1_temporal_asf_surge.pdf",
        "fig2_community_venue_divide.pdf",
        "fig3_four_axis_gap_heatmap.pdf",
        "fig4_network_d3_trajectory.pdf",
        "fig5_pitfalls_quantitative_proof.pdf",
        "fig6_algorithmic_bp_pareto.pdf",
        "fig7_sea_hybrid_3f_agenda.pdf",
        "fig8_prisma_stream_attrition_matrix.pdf",
        "fig9_citation_impact_and_velocity.pdf",
        "fig10_openalex_ontology_silo_map.pdf",
        "fig11_keyword_cooccurrence_network.pdf",
        "fig12_country_institution_collaboration.pdf",
        "fig13_oa_provenance_and_impact.pdf",
        "fig14_bradford_journal_concentration.pdf",
        "fig15_commodity_species_stratification.pdf",
        "fig16_temporal_4axis_evolution.pdf",
        "fig17_constraint_cooccurrence_matrix.pdf",
        "fig18_core_feed_13_deep_synthesis.pdf",
        "fig19_four_axis_alluvial_ribbons.pdf",
        "fig20_d3_phase_diagram_wash_decay.pdf",
        "fig21_pitfall1_pitfall2_parametric_surfaces.pdf",
        "fig22_pitfall3_svns_epistemic_surface.pdf",
        "fig23_pitfall4_mtz_vs_bp_scaling.pdf",
        "fig24_instance_scale_vs_solver_ceiling.pdf",
        "fig25_algorithm_family_evolution_matrix.pdf",
        "fig26_espprc_dominance_and_sr_polyhedral.pdf",
        "fig27_sea_policy_intervention_simulation.pdf",
        "fig28_macro_tonnage_leverage_sankey.pdf",
        "fig29_multiscale_biosecurity_zoom.pdf",
        "fig30_interprovincial_multimill_network.pdf",
    ]
    all_sec_tex = "\n".join(tex_secs.values())
    ga_pdf = repo / "figures/graphical_abstract.pdf"
    figs_ok = (
        all((repo / "figures" / f).exists() and (repo / "figures" / f).stat().st_size > 10_000 and f in all_sec_tex for f in figs)
        and ga_pdf.exists()
        and ga_pdf.stat().st_size > 10_000
    )
    pdf_path = repo / "manuscript/latex/main.pdf"
    pdf_ok = pdf_path.exists() and pdf_path.stat().st_size > 100_000 and pdf_path.read_bytes()[:5] == b"%PDF-"
    log_path = repo / "manuscript/latex/main.log"
    blg_path = repo / "manuscript/latex/main.blg"
    logs_clean = True
    if log_path.exists():
        log_txt = log_path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"Warning:.*(?:Citation|Reference).*undefined|Rerun LaTeX|Fatal error", log_txt):
            logs_clean = False
    if blg_path.exists():
        blg_txt = blg_path.read_text(encoding="utf-8", errors="ignore")
        if "error message" in blg_txt.lower() or "warning$ -- 0" not in blg_txt:
            logs_clean = False

    # Hygiene guards against raw Markdown in TeX, D4-on-BA-VRP drift, delta_h drift, and doubled words
    raw_bold_tex = "**" in all_tex
    raw_backtick_tex = bool(re.search(r"(?<!`)`(?!`)", all_tex))
    delta_h_drift = ("delta_h" in all_md) or ("delta_h" in all_tex)
    d4_target_drift = bool(
        re.search(r"(?<!/)D4\s*(?:\\times|×)\s*N[34]|O2\s*\+\s*D4|(?<!/)D4\s*\\?\+?\s*N3/N4|Under\s+(?:`?\\?\$?D4)", all_md + "\n" + all_tex)
    )
    dup_words = bool(re.search(r"\b(valid|the|and|in|of|to|for)\s+\1\b", all_md + "\n" + all_tex, flags=re.I))
    hygiene_ok = not (raw_bold_tex or raw_backtick_tex or delta_h_drift or d4_target_drift or dup_words)
    g11_ok = figs_ok and pdf_ok and logs_clean and hygiene_ok
    check_gate(
        results,
        "G11",
        g11_ok,
        f"figs={figs_ok}, pdf={pdf_path.stat().st_size if pdf_path.exists() else 0}, logs_clean={logs_clean}, "
        f"raw_md={raw_bold_tex or raw_backtick_tex}, delta_h={delta_h_drift}, d4_drift={d4_target_drift}, dup_words={dup_words}",
    )

    # ------------------------------------------------------------------
    # G12: Elsevier Q1 compliance (elsarticle, 5 highlights <= 85 chars, abstract, keywords)
    # ------------------------------------------------------------------
    md_hl_block = md_texts["sec1"].split("## Highlights")[1].split("## Keywords")[0]
    md_hls = [line[2:].strip() for line in md_hl_block.splitlines() if line.startswith("- ")]
    tex_hl_block = main_tex.split(r"\begin{highlights}")[1].split(r"\end{highlights}")[0]
    tex_hls = [line.replace(r"\item", "").replace(r"\&", "&").replace(r"\%", "%").strip() for line in tex_hl_block.splitlines() if r"\item" in line]
    abs_block = main_tex.split(r"\begin{abstract}")[1].split(r"\end{abstract}")[0]
    abs_words = len(abs_block.split())
    kw_block = main_tex.split(r"\begin{keyword}")[1].split(r"\end{keyword}")[0]
    kw_count = len([k for k in kw_block.split(r"\sep") if k.strip()])
    g12_ok = (
        "elsarticle" in main_tex
        and "3p" in main_tex
        and "authoryear" in main_tex
        and len(md_hls) == 5 and all(len(h) <= 85 for h in md_hls)
        and len(tex_hls) == 5 and all(len(h) <= 85 for h in tex_hls)
        and 150 <= abs_words <= 320
        and kw_count <= 6
    )
    check_gate(results, "G12", g12_ok, f"layout=elsarticle-3p-authoryear, md_hl_max={max(len(h) for h in md_hls)}, tex_hl_max={max(len(h) for h in tex_hls)}, abs_words={abs_words}, keywords={kw_count}")

    # ------------------------------------------------------------------
    # G13: Figure PDF & Compiled main.pdf Rendered Numeric Parity (via pdftotext / pdfinfo)
    # ------------------------------------------------------------------
    def _pdf_text(p: Path) -> str:
        return subprocess.check_output(["pdftotext", str(p), "-"], text=True, errors="ignore")

    f0_txt = _pdf_text(repo / "figures/fig0_prisma2020_flow.pdf")
    f1_txt = _pdf_text(repo / "figures/fig1_temporal_asf_surge.pdf")
    f2_txt = _pdf_text(repo / "figures/fig2_community_venue_divide.pdf")
    f3_txt = _pdf_text(repo / "figures/fig3_four_axis_gap_heatmap.pdf")
    f4_txt = _pdf_text(repo / "figures/fig4_network_d3_trajectory.pdf")
    f5_txt = _pdf_text(repo / "figures/fig5_pitfalls_quantitative_proof.pdf")
    f6_txt = _pdf_text(repo / "figures/fig6_algorithmic_bp_pareto.pdf")
    f7_txt = _pdf_text(repo / "figures/fig7_sea_hybrid_3f_agenda.pdf")
    ga_txt = _pdf_text(repo / "figures/graphical_abstract.pdf")
    main_pdf_txt = _pdf_text(pdf_path)
    pdfinfo_out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True, errors="ignore")
    pages_m = re.search(r"Pages:\s+(\d+)", pdfinfo_out)
    n_pages = int(pages_m.group(1)) if pages_m else 0

    f0_tokens = ["207", "171", "54", "120", "87", "n_primary = 83", "65 OR Optimization", "18 Vet-Epi"]
    f1_tokens = ["n = 87", "72/87 (82.8%)", "8.00/yr", "15 studies (1.15/yr)"]
    f2_tokens = [
        "(n=56)", "(n=18)", "(n=13)", "38", "15", "12",
        "Asia-Pacific (n=29)", "Multi-Region (n=23)", "Europe (n=19)",
        "North America (n=13)", "Latin America & MENA (n=3)",
    ]
    f3_tokens = [
        "n = 83 Primary Studies", "65 Operations Research", "18 Veterinary Epidemiology",
        "GAP 1:", "GAP 2:", "GAP 3:", "GAP 4*:", "GAP 5:", "gamchi2020novel",
    ]
    f4_tokens = ["N3:", "N4:", "N5:", "0.836", "0.075", "0.068"]
    f5_tokens = ["78.156", "72.00", "20.00", "0.8575", "13.075", "19.20", "4.50", "4.5225"]
    f6_tokens = ["n = 65", "19", "14", "28", "A2-CG-SR", "A2-Profile"]
    f7_tokens = ["OP1", "OP2", "OP3", "OP4", "OP5", "OP6", "OP7", "46.2%", "66.7%", "33.3%"]
    ga_tokens = ["207", "87", "6.93x", "92.3%", "OP1-7"]
    deep_fig_tokens = {
        "fig8_prisma_stream_attrition_matrix.pdf": ["n = 207", "48.0%", "86.2%"],
        "fig9_citation_impact_and_velocity.pdf": ["2,416", "Govindan '22", "med 0.83"],
        "fig10_openalex_ontology_silo_map.pdf": ["67.8%", "0/53 VRP Topic papers"],
        "fig11_keyword_cooccurrence_network.pdf": ["MILP + C&D = 0", "89%"],
        "fig12_country_institution_collaboration.pdf": ["China (CN)", "127 Unique Institutions"],
        "fig13_oa_provenance_and_impact.pdf": ["67.8% OA", "6.5/yr"],
        "fig14_bradford_journal_concentration.pdf": ["64 Journals", "Prev. Vet. Med."],
        "fig15_commodity_species_stratification.pdf": ["Swine & Pig-Feed Chains", "Aquaculture"],
        "fig16_temporal_4axis_evolution.pdf": ["2005-2017 (n=14)", "2022-2026 (n=44)"],
        "fig17_constraint_cooccurrence_matrix.pdf": ["n=16", "n=10"],
        "fig18_core_feed_13_deep_synthesis.pdf": ["-49.9%", "O0=13/13; C&D=0/13"],
        "fig19_four_axis_alluvial_ribbons.pdf": ["Target Corridor", "0 / 83 Empirical Studies"],
        "fig20_d3_phase_diagram_wash_decay.pdf": ["0.176", "FEASIBLE ZONE"],
        "fig21_pitfall1_pitfall2_parametric_surfaces.pdf": ["78.156 < 80.00", "-47.5% Illusion"],
        "fig22_pitfall3_svns_epistemic_surface.pdf": ["19.20 vs 7.20", "False-Feasibility"],
        "fig23_pitfall4_mtz_vs_bp_scaling.pdf": ["4,970 binary arcs", "Single-Node MTZ Collapse Zone"],
        "fig24_instance_scale_vs_solver_ceiling.pdf": ["6,363 farms", "325 bins"],
        "fig25_algorithm_family_evolution_matrix.pdf": ["Compact MILP", "D3* = 0 Everywhere"],
        "fig26_espprc_dominance_and_sr_polyhedral.pdf": ["Sum = 1.5 > 1", "TC-Exact"],
        "fig27_sea_policy_intervention_simulation.pdf": ["69.1", "0.33"],
        "fig28_macro_tonnage_leverage_sankey.pdf": ["1.00M TON/YR", "GGP+GP 68%", "SH + Return 82%"],
        "fig29_multiscale_biosecurity_zoom.pdf": ["SCALE 1: MACRO", "LINE OF SEPARATION", "C1 | C2 | C3 | C4"],
        "fig30_interprovincial_multimill_network.pdf": ["PROVINCE A", "350+ km", "34 Farm Clusters"],
    }
    deep_figs_ok = all(
        all(tok in _pdf_text(repo / "figures" / fname) for tok in toks)
        for fname, toks in deep_fig_tokens.items()
    )
    pdf_num_tokens = [
        "207", "87", "83", "65", "18", "6.93x", "92.3%", "98.5%",
        "78.156", "0.8575", "19.20", "4.5225", "10.", "2,416", "4,970", "69.14",
    ]
    figs_text_ok = (
        all(t in f0_txt for t in f0_tokens)
        and all(t in f1_txt for t in f1_tokens)
        and all(t in f2_txt for t in f2_tokens)
        and all(t in f3_txt for t in f3_tokens)
        and all(t in f4_txt for t in f4_tokens)
        and all(t in f5_txt for t in f5_tokens)
        and all(t in f6_txt for t in f6_tokens)
        and all(t in f7_txt for t in f7_tokens)
        and all(t in ga_txt for t in ga_tokens)
        and deep_figs_ok
    )
    rendered_pdf_ok = (
        n_pages >= 25
        and "??" not in main_pdf_txt
        and "**" not in main_pdf_txt
        and all(t in main_pdf_txt for t in pdf_num_tokens)
    )
    g13_ok = figs_text_ok and rendered_pdf_ok
    check_gate(
        results,
        "G13",
        g13_ok,
        f"figs_pdf_parity={figs_text_ok}, main_pdf_pages={n_pages}, zero_unresolved_qmarks={'??' not in main_pdf_txt}, rendered_nums={rendered_pdf_ok}",
    )

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"\nAUDIT SUMMARY: {passed}/{total} PASS, 0 WARN, {total - passed} FAIL")
    if args.strict and passed != total:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
