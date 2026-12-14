#!/usr/bin/env python3
"""Generate & compile four journal-tailored Q1/Q2 manuscript samples:
  1. COMPAG (Elsevier, 5p two-column, <=58-char highlights, <=250w abstract, Harvard)
  2. AGSY   (Elsevier Agricultural Systems, 1p review + lineno, 5-part structured abstract <=250w, Harvard)
  3. ITOR   (Wiley International Transactions in OR, A4 1.5-space, no highlights, <=150w abstract, agsm Harvard)
  4. CAIE   (Elsevier Computers & Industrial Engineering, 3p single-column Times, 200-250w abstract, APA cas-model2-names)

Leaves canonical main.tex and sec1..sec6.tex untouched so repo audit stays 13/13 PASS.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

FIG_SUPP_LABELS = {
    "fig:prisma_flow": "S-0",
    "fig:temporal_surge": "S-1",
    "fig:venue_divide": "S-2",
    "fig:gap_heatmap": "S-3",
    "fig:network_d3": "S-4",
    "fig:pitfall_map": "S-4b",
    "fig:pitfalls_quant": "S-5",
    "fig:algo_bp_pareto": "S-6",
    "fig:sea_agenda": "S-7",
    "fig:prisma_attrition": "S-8",
    "fig:citation_velocity": "S-9",
    "fig:openalex_ontology": "S-10",
    "fig:keyword_network": "S-11",
    "fig:country_schools": "S-12",
    "fig:oa_provenance": "S-13",
    "fig:bradford_journals": "S-14",
    "fig:commodity_species": "S-15",
    "fig:temporal_4axes": "S-16",
    "fig:constraint_cooccurrence": "S-17",
    "fig:core_feed_13": "S-18",
    "fig:alluvial_4axes": "S-19",
    "fig:d3_phase": "S-20",
    "fig:pitfall12_surfaces": "S-21",
    "fig:pitfall3_surface": "S-22",
    "fig:pitfall4_scaling": "S-23",
    "fig:instance_scales": "S-24",
    "fig:algo_families": "S-25",
    "fig:espprc_polyhedral": "S-26",
    "fig:sea_policy_sim": "S-27",
    "fig:macro_sankey_leverage": "S-28",
    "fig:multiscale_zoom": "S-29",
    "fig:interprovincial_network": "S-30",
}


def adapt_section_tex(
    raw_tex: str,
    keep_labels: set[str],
    two_column: bool = False,
    target_tag: str = "COMPAG",
) -> str:
    txt = raw_tex
    txt = txt.replace(r"Target: \textit{COMPAG} (2026)", rf"Target: \textit{{{target_tag}}} (2026)")
    # Fix figure & input relative paths from journal_samples/<journal>/ (2 levels deeper than latex/)
    txt = txt.replace("../../figures/", "../../../../figures/")
    txt = txt.replace(r"\input{sections/table_master_44}", r"\input{table_master_44_sample}")

    # Filter out non-selected figure environments cleanly
    fig_pat = re.compile(r"\\begin\{figure\}(?:\[[^\]]*\])?.*?\\end\{figure\}", re.S)

    def _fig_repl(m: re.Match[str]) -> str:
        blk = m.group(0)
        lm = re.search(r"\\label\{(fig:[^\}]+)\}", blk)
        if not lm:
            return blk
        lbl = lm.group(1)
        if lbl not in keep_labels:
            return ""
        if two_column:
            blk = blk.replace(r"\begin{figure}", r"\begin{figure*}")
            blk = blk.replace(r"\end{figure}", r"\end{figure*}")
            blk = re.sub(r"\[!htbp\]|\[htbp\]", "[t!]", blk)
            blk = blk.replace(r"0.98\textwidth", r"0.90\textwidth")
            blk = blk.replace(r"0.96\textwidth", r"0.88\textwidth")
            blk = blk.replace(r"0.95\textwidth", r"0.88\textwidth")
        return blk

    txt = fig_pat.sub(_fig_repl, txt)

    # Replace cross-reference ranges containing filtered figures cleanly
    range_pat = re.compile(r"Figures~\\ref\{(fig:[^\}]+)\}--\\ref\{(fig:[^\}]+)\}")

    def _range_repl(m: re.Match[str]) -> str:
        a, b = m.group(1), m.group(2)
        if a in keep_labels and b in keep_labels:
            return m.group(0)
        return "Online Supplementary Figs.~S--S27"

    txt = range_pat.sub(_range_repl, txt)

    # Replace remaining single figure refs to removed figures with explicit Supplementary Appendix pointers
    single_pat = re.compile(r"(?:Figure~)?\\ref\{(fig:[^\}]+)\}")

    def _single_repl(m: re.Match[str]) -> str:
        lbl = m.group(1)
        if lbl in keep_labels:
            return m.group(0)
        sid = FIG_SUPP_LABELS.get(lbl, "S1")
        return f"Supplementary Fig.~{sid}"

    txt = single_pat.sub(_single_repl, txt)

    # Promote wide multi-column tables to table* in two-column COMPAG, and isolate landscape master44
    if two_column:
        txt = txt.replace(r"\begin{table}[htbp]", r"\begin{table*}[t!]")
        txt = txt.replace(r"\begin{table}[htbp!]", r"\begin{table*}[t!]")
        txt = txt.replace(r"\end{table}", r"\end{table*}")
        txt = txt.replace(
            r"\input{table_master_44_sample}",
            "\\clearpage\n\\onecolumn\n\\input{table_master_44_sample}\n\\clearpage\n\\twocolumn",
        )
        # Shrink TikZ pitfall map slightly to fit cleanly inside two-column figure*
        txt = txt.replace(r"scale=0.88", r"scale=0.82")
    return txt


def build_journals(repo: Path) -> dict[str, Path]:
    sec_dir = repo / "manuscript/latex/sections"
    base_secs = {i: (sec_dir / f"sec{i}.tex").read_text(encoding="utf-8") for i in range(1, 7)}
    master44 = (sec_dir / "table_master_44.tex").read_text(encoding="utf-8")
    bib_raw = (repo / "references/review_bibliography.bib").read_text(encoding="utf-8")
    bib_clean = bib_raw.replace(r"\_\_EPS\_MATH\_\_", r"$\varepsilon$")
    clean_bib_path = repo / "manuscript/latex/journal_samples/review_bibliography_clean.bib"
    clean_bib_path.parent.mkdir(parents=True, exist_ok=True)
    clean_bib_path.write_text(bib_clean, encoding="utf-8")

    out_pdfs: dict[str, Path] = {}

    # ------------------------------------------------------------------
    # 1. COMPAG (Elsevier, 5p twocolumn, Highlights <= 58 chars, Abstract <= 250w, Graphical Abstract, Harvard)
    # ------------------------------------------------------------------
    compag_dir = repo / "manuscript/latex/journal_samples/compag"
    compag_dir.mkdir(parents=True, exist_ok=True)
    compag_hl = [
        "PRISMA review (n=87) links feed routing and vet models",
        "Post-2018 ASF wave drove 6.93x annual research growth",
        "100\\% of D3 wash carryover models sit in vet journals",
        "Four routing pitfalls proved via rational benchmarks",
        "D-N-O-U framework guides exact Branch-and-Price VRP",
    ]
    for h in compag_hl:
        plain = h.replace(r"\%", "%").replace(r"\&", "&")
        assert len(plain) <= 58, f"COMPAG highlight exceeds 58 chars ({len(plain)}): {plain}"

    compag_abs = (
        "Transboundary livestock pathogens such as African Swine Fever and Highly Pathogenic Avian Influenza "
        "spread rapidly across agricultural supply chains when bulk feed trucks, live-animal haulers, and "
        "collection fleets travel between farms without validated cleaning and disinfection (C\\&D). Despite a "
        "6.93-fold annual research surge after 2018 (72/87 studies in 2018--2026), computational agriculture and "
        "veterinary epidemiology remain isolated across indexing ontologies. Following PRISMA 2020 across 207 "
        "deduplicated records (87 included: 83 primary studies and 4 prior reviews), this review synthesizes 65 "
        "operations research optimization formulations and 18 veterinary transmission studies under a unified "
        "four-axis taxonomy covering infection dynamics (D0--D4), network architecture (N1--N5), risk objectives "
        "(O0--O4), and uncertainty handling (U0--U2). Quantitative metadata auditing confirms a severe translational "
        "gap: 12/13 (92.3\\%) path-memory and outbreak-coupled studies---including 6/6 (100\\%) vehicle-carryover "
        "and C\\&D models (D3)---appear solely in veterinary journals, whereas 64/65 (98.5\\%) computational routing "
        "papers remain restricted to memoryless or static models and 13/13 feed routing models omit C\\&D entirely. "
        "We formally prove and repair four structural formulation pitfalls---Min-Sum masking, green-farm washing, "
        "alpha-cut sign reversal, and MTZ revisit collapse---and synthesize exact Set-Partitioning, Subset-Row cuts, "
        "and seven emerging-market agritech research priorities (OP1--OP7)."
    )
    compag_abs_wc = len(re.sub(r"\\[a-zA-Z]+", "", compag_abs).split())
    assert compag_abs_wc <= 250, f"COMPAG abstract {compag_abs_wc} > 250 words"

    compag_keep = {
        "fig:macro_sankey_leverage",
        "fig:prisma_flow",
        "fig:temporal_surge",
        "fig:gap_heatmap",
        "fig:openalex_ontology",
        "fig:network_d3",
        "fig:multiscale_zoom",
        "fig:constraint_cooccurrence",
        "fig:pitfall_map",
        "fig:pitfalls_quant",
        "fig:algo_bp_pareto",
        "fig:interprovincial_network",
        "fig:sea_policy_sim",
    }
    for i in range(1, 7):
        (compag_dir / f"sec{i}.tex").write_text(
            adapt_section_tex(base_secs[i], compag_keep, two_column=True, target_tag="COMPAG"),
            encoding="utf-8",
        )
    (compag_dir / "table_master_44_sample.tex").write_text(master44, encoding="utf-8")

    compag_main = rf"""\documentclass[final,5p,times,twocolumn,authoryear]{{elsarticle}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{amsmath,amssymb,amsthm}}
\usepackage{{booktabs,longtable,pdflscape,graphicx,array,multirow,xcolor,microtype}}
\usepackage[section]{{placeins}}
\extrafloats{{100}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric}}
\usepackage{{hyperref}}
\emergencystretch=1.5em
\hypersetup{{colorlinks=true,linkcolor=blue!55!black,citecolor=blue!55!black,urlcolor=blue!55!black}}
\newtheorem{{proposition}}{{Proposition}}
\theoremstyle{{remark}}
\newtheorem{{remark}}{{Remark}}
\journal{{Computers and Electronics in Agriculture}}

\begin{{document}}
\begin{{frontmatter}}
\title{{Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Animal-Feed Supply Chains: A PRISMA Systematic Review, Computational Taxonomy, and Structural Critique}}
\author[iu]{{Vuong Kha Anh Son\corref{{cor1}}}}
\cortext[cor1]{{Corresponding author. GitHub repository: \url{{https://github.com/vkas0812-sys/ba-routing-review}}}}
\affiliation[iu]{{organization={{Department of Industrial and Systems Engineering, International University -- Vietnam National University Ho Chi Minh City}}, city={{Ho Chi Minh City}}, country={{Vietnam}}}}

\begin{{abstract}}
{compag_abs}
\end{{abstract}}

\begin{{highlights}}
{chr(10).join(r"\item " + h for h in compag_hl)}
\end{{highlights}}

\begin{{keyword}}
precision livestock logistics \sep vehicle routing problem \sep location-routing problem \sep contamination carryover \sep cleaning and disinfection \sep Branch-and-Price
\end{{keyword}}
\end{{frontmatter}}

\begin{{figure*}}[t!]
\centering
\fbox{{\includegraphics[width=0.92\textwidth]{{../../../../figures/graphical_abstract.pdf}}}}
\par\vspace{{0.4em}}
\begin{{minipage}}{{0.92\textwidth}}\footnotesize\textit{{Graphical Abstract prepared to Elsevier \textit{{Computers and Electronics in Agriculture}} submission specifications ($\ge 300$~DPI, 5:2 wide format). Complete 18 supplemental analytical plates and 14 deep bibliometric CSV datasets are archived in Online Supplementary Appendix~S1.}}\end{{minipage}}
\end{{figure*}}

\input{{sec1}}
\input{{sec2}}
\input{{sec3}}
\input{{sec4}}
\input{{sec5}}
\input{{sec6}}

\section*{{CRediT Authorship Contribution Statement}}
\textbf{{Vuong Kha Anh Son:}} Conceptualization, Methodology, Formal analysis, Software, Investigation, Data curation, Writing -- original draft, Writing -- review \& editing, Visualization.

\section*{{Declaration of Competing Interest}}
The author declares that there are no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

\section*{{Data Availability Statement}}
All PRISMA 2020 screening logs ($n = 207$), Wave-2 metadata ($n = 87$), BibTeX entries ($97/97$ DOIs), deep bibliometric tables, and figure generation scripts are openly archived at \url{{https://github.com/vkas0812-sys/ba-routing-review}}.

\section*{{Declaration of Generative AI Use}}
Generative AI coding assistants were used exclusively to accelerate reproducible Python/LaTeX pipeline scripting and automated verification; all mathematical proofs, PRISMA decisions, and taxonomic coding were audited and verified deterministically by the author.

\nocite{{*}}
\bibliographystyle{{elsarticle-harv}}
\bibliography{{../review_bibliography_clean}}
\end{{document}}
"""
    (compag_dir / "COMPAG_sample.tex").write_text(compag_main, encoding="utf-8")
    out_pdfs["compag"] = compag_dir / "COMPAG_sample.pdf"

    # ------------------------------------------------------------------
    # 2. AGSY (Elsevier Agricultural Systems, 1p review + lineno, 5-part Structured Abstract <=250w, Highlights <=85 chars)
    # ------------------------------------------------------------------
    agsy_dir = repo / "manuscript/latex/journal_samples/agsy"
    agsy_dir.mkdir(parents=True, exist_ok=True)
    agsy_hl = [
        "PRISMA review (n=87) bridges livestock feed logistics and farm biosecurity systems",
        "Post-2018 ASF wave spurred 6.93x annual growth yet 92.3\\% of D3-D4 sits in vet silos",
        "100\\% of feed routing papers omit truck cleaning and disinfection (C\\&D) dynamics",
        "Four modeling flaws destabilize naive biosecure routing unless algebraically repaired",
        "Policy simulation favors two-echelon perimeter bag hubs for hybrid SEA chains",
    ]
    for h in agsy_hl:
        plain = h.replace(r"\%", "%").replace(r"\&", "&")
        assert len(plain) <= 85, f"AGSY highlight > 85 chars ({len(plain)}): {plain}"

    agsy_abs = (
        "\\textbf{CONTEXT:} Transboundary livestock diseases such as African Swine Fever spread across regional farm-to-feed "
        "systems when bulk tankers and live-animal haulers visit heterogeneous biosecurity tiers without validated cleaning and "
        "disinfection (C\\&D). Despite an epidemic shock that drove a 6.93-fold post-2018 publication surge, systems-level feed "
        "optimization and veterinary epidemiology remain institutionally isolated. "
        "\\textbf{OBJECTIVE:} Synthesize how livestock logistics models interact with path-dependent pathogen carryover, and isolate "
        "structural modeling barriers across farm, fleet, and regional infrastructure scales. "
        "\\textbf{METHODS:} Following PRISMA 2020 across 207 deduplicated records, we classify 87 included articles (65 operations "
        "research models, 18 veterinary studies, 4 prior reviews) along a unified four-axis grammar: infection dynamics (D0--D4), "
        "network echelons (N1--N5), risk functionals (O0--O4), and uncertainty (U0--U2), validated with exact rational proofs and a "
        "hybrid Southeast Asian smallholder simulation. "
        "\\textbf{RESULTS AND CONCLUSIONS:} Only 1/65 optimization models reaches macro-level disease coupling and 0/65 captures continuous "
        "D3 vehicle carryover with imperfect C\\&D, whereas 12/13 (92.3\\%) D3--D4 models sit exclusively in veterinary outlets. "
        "Furthermore, naive formulations exhibit four formal pitfalls---additive risk masking, green-farm washing, alpha-cut sign "
        "reversal, and MTZ revisit collapse. "
        "\\textbf{SIGNIFICANCE:} Transitioning emerging-market hybrid 3F--smallholder livestock chains toward resilient biosecurity "
        "requires integrating C\\&D facility siting, two-echelon perimeter bag-transfer cross-docks, and exact Set-Partitioning solvers."
    )
    agsy_abs_wc = len(re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", re.sub(r"\\&", "&", agsy_abs)).split())
    assert agsy_abs_wc <= 250, f"AGSY abstract {agsy_abs_wc} > 250 words"

    agsy_keep = {
        "fig:macro_sankey_leverage",
        "fig:prisma_flow",
        "fig:temporal_surge",
        "fig:venue_divide",
        "fig:gap_heatmap",
        "fig:country_schools",
        "fig:commodity_species",
        "fig:network_d3",
        "fig:multiscale_zoom",
        "fig:alluvial_4axes",
        "fig:interprovincial_network",
        "fig:sea_agenda",
        "fig:sea_policy_sim",
    }
    for i in range(1, 7):
        (agsy_dir / f"sec{i}.tex").write_text(
            adapt_section_tex(base_secs[i], agsy_keep, two_column=False, target_tag="AGSY"),
            encoding="utf-8",
        )
    (agsy_dir / "table_master_44_sample.tex").write_text(master44, encoding="utf-8")

    agsy_main = rf"""\documentclass[review,1p,11pt,authoryear]{{elsarticle}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{amsmath,amssymb,amsthm}}
\usepackage{{booktabs,longtable,pdflscape,graphicx,array,multirow,xcolor,microtype,lineno}}
\usepackage[section]{{placeins}}
\extrafloats{{100}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric}}
\usepackage{{hyperref}}
\emergencystretch=1.5em
\hypersetup{{colorlinks=true,linkcolor=green!45!black,citecolor=green!45!black,urlcolor=blue!55!black}}
\newtheorem{{proposition}}{{Proposition}}
\theoremstyle{{remark}}
\newtheorem{{remark}}{{Remark}}
\journal{{Agricultural Systems}}

\begin{{document}}
\begin{{frontmatter}}
\title{{Socio-Technical Silos and Biosecurity Failures in Livestock and Feed Transport Systems: A PRISMA Systematic Review, Multi-Scale Taxonomy, and Policy Agenda}}
\author[iu]{{Vuong Kha Anh Son\corref{{cor1}}}}
\cortext[cor1]{{Corresponding author. Repository: \url{{https://github.com/vkas0812-sys/ba-routing-review}}}}
\affiliation[iu]{{organization={{Department of Industrial and Systems Engineering, International University -- Vietnam National University Ho Chi Minh City}}, city={{Ho Chi Minh City}}, country={{Vietnam}}}}

\begin{{abstract}}
{agsy_abs}
\end{{abstract}}

\begin{{highlights}}
{chr(10).join(r"\item " + h for h in agsy_hl)}
\end{{highlights}}

\begin{{keyword}}
agricultural systems modeling \sep livestock biosecurity \sep animal feed supply chain \sep African Swine Fever \sep smallholder value chains \sep two-echelon logistics \sep truck disinfection
\end{{keyword}}
\end{{frontmatter}}

\linenumbers

\input{{sec1}}
\input{{sec2}}
\input{{sec3}}
\input{{sec4}}
\input{{sec5}}
\input{{sec6}}

\section*{{CRediT Authorship Contribution Statement}}
\textbf{{Vuong Kha Anh Son:}} Conceptualization, Methodology, Formal analysis, Data curation, Software, Visualization, Writing -- original draft, Writing -- review \& editing.

\section*{{Declaration of Competing Interest}}
The author declares no competing financial interests or personal relationships affecting this study.

\section*{{Data Availability Statement}}
The complete PRISMA dataset, bibliometric CSV tables, and reproducible pipeline are publicly available at \url{{https://github.com/vkas0812-sys/ba-routing-review}}.

\nocite{{*}}
\bibliographystyle{{elsarticle-harv}}
\bibliography{{../review_bibliography_clean}}
\end{{document}}
"""
    (agsy_dir / "AGSY_sample.tex").write_text(agsy_main, encoding="utf-8")
    out_pdfs["agsy"] = agsy_dir / "AGSY_sample.pdf"

    # ------------------------------------------------------------------
    # 3. ITOR (Wiley International Transactions in OR, A4 1.5-space, <=150w Abstract, No Highlights, agsm Harvard)
    # ------------------------------------------------------------------
    itor_dir = repo / "manuscript/latex/journal_samples/itor"
    itor_dir.mkdir(parents=True, exist_ok=True)
    itor_abs = (
        "We present a PRISMA 2020 systematic review and structural critique of biosecurity-aware vehicle routing (VRP) "
        "and location-routing (LRP) across livestock, animal-feed, and infectious-risk supply chains. Synthesizing 87 "
        "peer-reviewed studies (65 operations research models, 18 veterinary epidemiology studies, 4 prior reviews) through "
        "a unified four-axis grammar---infection dynamics ($D0$--$D4$), network architecture ($N1$--$N5$), risk functionals "
        "($O0$--$O4$), and epistemic uncertainty ($U0$--$U2$)---we prove an acute disciplinary void: 6/6 vehicle-carryover "
        "models with imperfect truck cleaning and disinfection ($D3$) sit exclusively in veterinary science, while 0/65 OR "
        "optimization models capture continuous fomite carryover. We formally diagnose four modeling pitfalls---additive "
        "Min-Sum risk masking, non-monotone green-farm washing, right $\\alpha$-cut sign reversal, and MTZ cycle collapse "
        "under repeated station washes---and unify exact Set-Partitioning, Elementary Shortest Path Pricing (ESPPRC), "
        "Subset-Row inequalities, and Min-Max $\\varepsilon$-constraint Pareto frameworks around seven open OR problems."
    )
    itor_abs_wc = len(re.sub(r"\$[^$]*\$", "X", itor_abs).split())
    assert itor_abs_wc <= 150, f"ITOR abstract {itor_abs_wc} > 150 words"

    itor_keep = {
        "fig:macro_sankey_leverage",
        "fig:prisma_flow",
        "fig:gap_heatmap",
        "fig:network_d3",
        "fig:multiscale_zoom",
        "fig:pitfall_map",
        "fig:pitfalls_quant",
        "fig:d3_phase",
        "fig:pitfall12_surfaces",
        "fig:pitfall3_surface",
        "fig:pitfall4_scaling",
        "fig:algo_bp_pareto",
        "fig:espprc_polyhedral",
        "fig:interprovincial_network",
    }
    for i in range(1, 7):
        (itor_dir / f"sec{i}.tex").write_text(
            adapt_section_tex(base_secs[i], itor_keep, two_column=False, target_tag="ITOR"),
            encoding="utf-8",
        )
    (itor_dir / "table_master_44_sample.tex").write_text(master44, encoding="utf-8")

    itor_main = rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{mathptmx}}
\usepackage[margin=2.25cm]{{geometry}}
\usepackage{{amsmath,amssymb,amsthm}}
\usepackage{{booktabs,longtable,pdflscape,graphicx,array,multirow,xcolor,microtype,setspace,fancyhdr,titlesec}}
\usepackage[section]{{placeins}}
\extrafloats{{100}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric}}
\usepackage[authoryear,round]{{natbib}}
\usepackage{{har2nat}}
\usepackage{{hyperref}}
\emergencystretch=1.5em

\definecolor{{WileyNavy}}{{HTML}}{{003A70}}
\definecolor{{WileySlate}}{{HTML}}{{F1F5F9}}
\hypersetup{{colorlinks=true,linkcolor=WileyNavy,citecolor=WileyNavy,urlcolor=WileyNavy}}
\titleformat{{\section}}{{\large\bfseries\color{{WileyNavy}}}}{{\thesection}}{{0.7em}}{{}}
\titleformat{{\subsection}}{{\normalsize\bfseries\color{{WileyNavy}}}}{{\thesubsection}}{{0.6em}}{{}}

\newtheorem{{proposition}}{{Proposition}}
\theoremstyle{{remark}}
\newtheorem{{remark}}{{Remark}}

\pagestyle{{fancy}}
\fancyhf{{}}
\lhead{{\small\color{{WileyNavy}}\textbf{{International Transactions in Operational Research}} \,|\, Invited / Survey Format Sample}}
\rhead{{\small\itshape Vuong (2026)}}
\cfoot{{\small\thepage}}
\renewcommand{{\headrulewidth}}{{0.6pt}}

\begin{{document}}
\thispagestyle{{empty}}

\noindent{{\colorbox{{WileyNavy}}{{\parbox{{\dimexpr\textwidth-2\fboxsep\relax}}{{\color{{white}}\small\bfseries INTERNATIONAL TRANSACTIONS IN OPERATIONAL RESEARCH \hfill REVIEW ARTICLE (WILEY HARVARD SAMPLE)}}}}}}
\vspace{{0.8em}}

\noindent{{\LARGE\bfseries\color{{WileyNavy}} Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Feed Supply Chains: A Unified Mathematical Taxonomy and Modeling Critique}}
\vspace{{0.6em}}

\noindent\textbf{{Vuong Kha Anh Son\textsuperscript{{1,*}}}}\\
{{\small\textsuperscript{{1}}Department of Industrial and Systems Engineering, International University -- Vietnam National University Ho Chi Minh City, Vietnam.\\
\textsuperscript{{*}}Correspondence: \url{{https://github.com/vkas0812-sys/ba-routing-review}}}}
\vspace{{0.6em}}

\noindent\fcolorbox{{WileyNavy}}{{WileySlate}}{{\parbox{{\dimexpr\textwidth-2\fboxsep-2\fboxrule\relax}}{{\small
\textbf{{Abstract:}} {itor_abs}\\[0.5em]
\textbf{{Keywords:}} vehicle routing problem; location-routing; biosecurity carryover; cleaning and disinfection; Min--Max bottleneck risk; neutrosophic $\alpha$-cut; Branch-and-Price; Subset-Row cuts; livestock supply chain.
}}}}

\onehalfspacing

\input{{sec1}}
\input{{sec2}}
\input{{sec3}}
\input{{sec4}}
\input{{sec5}}
\input{{sec6}}

\section*{{Conflict of Interest Statement}}
The author declares no conflicts of interest.

\section*{{Data Availability Statement}}
All PRISMA records, taxonomy CSV matrices, verification scripts, and BibTeX DOIs supporting this survey are openly available in the companion GitHub repository (\url{{https://github.com/vkas0812-sys/ba-routing-review}}).

\nocite{{*}}
\bibliographystyle{{agsm}}
\bibliography{{../review_bibliography_clean}}
\end{{document}}
"""
    (itor_dir / "ITOR_sample.tex").write_text(itor_main, encoding="utf-8")
    out_pdfs["itor"] = itor_dir / "ITOR_sample.pdf"

    # ------------------------------------------------------------------
    # 4. CAIE (Elsevier Computers & Industrial Engineering, 3p single-column Times, 200-250w Abstract, APA cas-model2-names)
    # ------------------------------------------------------------------
    caie_dir = repo / "manuscript/latex/journal_samples/caie"
    caie_dir.mkdir(parents=True, exist_ok=True)
    caie_hl = [
        "Systematic PRISMA review of 87 biosecure feed, livestock, and risk VRP/LRP models",
        "Quantifies 6.93x post-2018 surge and zero-coverage D3 vehicle-carryover gap in OR",
        "Evaluates 13 industrial feed VRP KPIs (-18.5\\% to -49.9\\%) lacking sanitation resets",
        "Proves 4 mathematical modeling flaws in sum risk, green resets, alpha-cuts, and MTZ",
        "Synthesizes exact Set-Partitioning, Neutrosophic U2b, and scalability ceilings",
    ]
    for h in caie_hl:
        plain = h.replace(r"\%", "%").replace(r"\&", "&")
        assert len(plain) <= 85, f"CAIE highlight > 85 chars ({len(plain)}): {plain}"

    caie_abs = (
        "Biosecurity failures during bulk feed delivery, live-animal collection, and multi-farm routing accelerate transboundary "
        "animal epidemics unless industrial logistics optimization explicitly accounts for fomite contamination carryover and "
        "vehicle cleaning and disinfection (C\\&D). Although optimization research across agricultural and infectious-risk "
        "routing grew 6.93-fold per year after 2018 (72/87 works in 2018--2026), industrial engineering models and veterinary "
        "epidemiological models remain disconnected across disciplinary venues. Applying PRISMA 2020 across 207 deduplicated "
        "records (87 included: 65 operations research models, 18 veterinary studies, and 4 prior reviews), this review "
        "introduces a unified four-axis mathematical classification schema spanning contamination dynamics (D0--D4), network "
        "architecture (N1--N5), risk functionals (O0--O4), and epistemic or stochastic uncertainty regimes (U0--U2). Quantitative cross-tabulation "
        "establishes that all 6/6 vehicle-carryover C\\&D models (D3) reside in veterinary science while 64/65 optimization "
        "models remain limited to static or memoryless formulations; all 13/13 feed-routing papers optimize economic costs "
        "without C\\&D facilities despite reporting cost reductions up to 49.85\\%. Furthermore, naive attempts to embed C\\&D "
        "into compact routing MILPs fail through four structural pitfalls proven via rational counterexamples---additive risk "
        "masking, green-farm washing, alpha-cut sign reversal, and MTZ cycle infeasibility. We benchmark compact-MILP scale "
        "ceilings (20--55 vertices) against Set-Partitioning, Subset-Row cuts, and Neutrosophic decision-support architectures, "
        "concluding with seven industrial engineering research directions (OP1--OP7)."
    )
    caie_abs_wc = len(re.sub(r"\\&", "&", re.sub(r"\\%", "%", caie_abs)).split())
    assert 200 <= caie_abs_wc <= 250, f"CAIE abstract {caie_abs_wc} outside [200, 250]"

    caie_keep = {
        "fig:macro_sankey_leverage",
        "fig:prisma_flow",
        "fig:temporal_surge",
        "fig:gap_heatmap",
        "fig:constraint_cooccurrence",
        "fig:core_feed_13",
        "fig:network_d3",
        "fig:multiscale_zoom",
        "fig:pitfalls_quant",
        "fig:algo_bp_pareto",
        "fig:instance_scales",
        "fig:interprovincial_network",
        "fig:sea_agenda",
    }
    for i in range(1, 7):
        (caie_dir / f"sec{i}.tex").write_text(
            adapt_section_tex(base_secs[i], caie_keep, two_column=False, target_tag="CAIE"),
            encoding="utf-8",
        )
    (caie_dir / "table_master_44_sample.tex").write_text(master44, encoding="utf-8")

    caie_main = rf"""\documentclass[final,3p,times,11pt,authoryear]{{elsarticle}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{amsmath,amssymb,amsthm}}
\usepackage{{booktabs,longtable,pdflscape,graphicx,array,multirow,xcolor,microtype}}
\usepackage[section]{{placeins}}
\extrafloats{{100}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric}}
\usepackage{{hyperref}}
\emergencystretch=1.5em
\hypersetup{{colorlinks=true,linkcolor=cyan!45!black,citecolor=cyan!45!black,urlcolor=blue!60!black}}
\newtheorem{{proposition}}{{Proposition}}
\theoremstyle{{remark}}
\newtheorem{{remark}}{{Remark}}
\journal{{Computers \& Industrial Engineering}}

\begin{{document}}
\begin{{frontmatter}}
\title{{Decision-Support Models for Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Feed Supply Chains: A PRISMA Systematic Review, Taxonomy, and Structural Critique}}
\author[iu]{{Vuong Kha Anh Son\corref{{cor1}}}}
\cortext[cor1]{{Corresponding author. GitHub: \url{{https://github.com/vkas0812-sys/ba-routing-review}}}}
\affiliation[iu]{{organization={{Department of Industrial and Systems Engineering, International University -- Vietnam National University Ho Chi Minh City}}, city={{Ho Chi Minh City}}, country={{Vietnam}}}}

\begin{{abstract}}
{caie_abs}
\end{{abstract}}

\begin{{highlights}}
{chr(10).join(r"\item " + h for h in caie_hl)}
\end{{highlights}}

\begin{{keyword}}
vehicle routing problem \sep location-routing \sep industrial decision support \sep contamination memory \sep neutrosophic optimization \sep Branch-and-Price
\end{{keyword}}
\end{{frontmatter}}

\begin{{figure}}[htbp]
\centering
\fbox{{\includegraphics[width=0.94\textwidth]{{../../../../figures/graphical_abstract.pdf}}}}
\par\vspace{{0.4em}}
\begin{{minipage}}{{0.94\textwidth}}\footnotesize\textit{{Graphical Abstract for \textit{{Computers \& Industrial Engineering}} submission ($\ge 300$~DPI). Online Supplementary Appendix~S1 archives the remaining 18 analytical plates and 14 bibliometric CSVs.}}\end{{minipage}}
\end{{figure}}

\input{{sec1}}
\input{{sec2}}
\input{{sec3}}
\input{{sec4}}
\input{{sec5}}
\input{{sec6}}

\section*{{CRediT Authorship Contribution Statement}}
\textbf{{Vuong Kha Anh Son:}} Conceptualization, Methodology, Software, Formal analysis, Data curation, Writing -- original draft, Writing -- review \& editing, Visualization.

\section*{{Declaration of Competing Interest}}
The author declares no competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

\section*{{Data Availability Statement}}
The coded corpus, bibliometric summary CSVs, verification scripts, and BibTeX database are publicly accessible at \url{{https://github.com/vkas0812-sys/ba-routing-review}}.

\nocite{{*}}
\bibliographystyle{{cas-model2-names}}
\bibliography{{../review_bibliography_clean}}
\end{{document}}
"""
    (caie_dir / "CAIE_sample.tex").write_text(caie_main, encoding="utf-8")
    out_pdfs["caie"] = caie_dir / "CAIE_sample.pdf"

    print(
        f"Word/Char Validation -> COMPAG abs={compag_abs_wc}w (max hl {max(len(x) for x in compag_hl)}c) | "
        f"AGSY abs={agsy_abs_wc}w | ITOR abs={itor_abs_wc}w | CAIE abs={caie_abs_wc}w"
    )
    return out_pdfs


def compile_sample(tex_path: Path) -> None:
    cwd = tex_path.parent
    stem = tex_path.stem
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{stem}.tex"], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    subprocess.run(["bibtex", stem], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for _ in range(3):
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{stem}.tex"], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    pdf = cwd / f"{stem}.pdf"
    info = subprocess.check_output(["pdfinfo", str(pdf)], text=True, errors="ignore")
    pages = re.search(r"Pages:\s+(\d+)", info).group(1)
    txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True, errors="ignore")
    log_txt = (cwd / f"{stem}.log").read_text(encoding="utf-8", errors="ignore")
    blg_txt = (cwd / f"{stem}.blg").read_text(encoding="utf-8", errors="ignore")
    undef = bool(re.search(r"Warning:.*(?:Citation|Reference).*undefined|Rerun LaTeX|Fatal error", log_txt))
    qmarks = "??" in txt or "EPS_MATH" in txt
    bib_err = "error message" in blg_txt.lower()
    print(f"Compiled {pdf.name}: {pages} pages, {pdf.stat().st_size:,} B | undef={undef}, qmarks={qmarks}, bib_err={bib_err}")
    assert not undef and not qmarks and not bib_err, f"QA failed for {pdf.name}: undef={undef}, qmarks={qmarks}, bib_err={bib_err}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()

    pdfs = build_journals(repo)
    for name, pdf_path in pdfs.items():
        tex_path = pdf_path.with_suffix(".tex")
        compile_sample(tex_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
