# Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock & Animal-Feed Supply Chains

> **Theoretical Review & Mathematical Taxonomy Repository** — *Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Animal-Feed Supply Chains: A Systematic Review, Unified Mathematical Taxonomy, and Structural Modeling Critique*  
> **Author:** Vương Khả Anh Sơn (`vkas0812-sys`, IEM-IU, VNU-HCMC)  
> **Keywords:** `biosecurity-aware vehicle routing`; `location-routing problem`; `livestock supply chain`; `animal-feed distribution`; `contamination dynamics`; `systematic review`

| Companion Ecosystem | Role & Scope |
| :--- | :--- |
| **`vkas0812-sys/ba-routing-review` (This Repo — Review Paper)** | PRISMA 2020 systematic review (`100–130+` peer-reviewed studies across 4 integrated streams), **Unified 4-Axis Mathematical Taxonomy**, **4 Formal Formulation Pitfalls** (backed by machine-checked counterexamples), algorithmic synthesis, and an emerging-market biosecurity research agenda. |
| **`vkas0812-sys/ba-vrp` (Paper 1 & M.Eng. Thesis)** | Fixed-Station Biosecurity-Aware VRP ($y_w = \bar{y}$), continuous contamination memory $\rho \in [0,1]$, SVNS $\to$ TFN $\to$ right $\alpha$-cut + ex-post TFN spread audit, exact zero-MILP **`A2-Profile`**, 64-bit **`A2-Beam-VRP`**, and 22 Lean 4 theorems. |
| **`vkas0812-sys/ba-lrp` (Paper 2 Extension)** | Endogenous C&D Location-Routing Problem ($y_w \in \{0,1\}$), persistent-pool Column Generation with zero-state 3-farm Subset-Row cuts (**`A2-CG-SR`**), Exact Branch-and-Price, and **`A2-CG-Beam`**. |
| **`vkas0812-sys/ba-vrp-thesis` (Original Archive)** | Original combined monorepo preserving full git history of both phases. |

---

## Target Q1 Venues & Positioning Against Prior Reviews

**Primary Target Journals:** *Computers and Electronics in Agriculture* (Elsevier, Q1), *European Journal of Operational Research* (Elsevier, Q1), *Annals of Operations Research* (Springer), *Agricultural Systems* (Elsevier, Q1).

| Prior Review | Venue & Year | DOI | Scope & Remaining Gap Closed by This Review |
| :--- | :--- | :--- | :--- |
| **Rodríguez, Plà, & Faulin** | *Annals of Operations Research* (2014) | [10.1007/s10479-013-1465-6](https://doi.org/10.1007/s10479-013-1465-6) | OR models across the pork supply chain — over 12 years old; predates the global 2018–2026 ASF pandemic wave and modern exact C&D/ESPPRC routing. |
| **Ostermeier et al.** | *European Journal of Operational Research* (2021) | [10.1016/j.ejor.2020.11.009](https://doi.org/10.1016/j.ejor.2020.11.009) | Authoritative MCVRP survey treating animal feed as one application alongside fuel/waste; no quantitative biosecurity dynamics, no C&D stations, no LRP. |
| **Cislaghi et al.** | *Rev. Adm. UFSM* (2023) | [10.5902/1983465973406](https://doi.org/10.5902/1983465973406) | Live-animal transport review focused on animal welfare and sustainability; lacks mathematical VRP/LRP optimization formulations and exact solver taxonomy. |
| **Bublik & Hess** | *Agricultural Economics* (2026) | [10.17221/76/2025-AGRICECON](https://doi.org/10.17221/76/2025-AGRICECON) | Broad 63-paper survey of general agricultural logistics (harvesting, crops, produce); omits animal-feed biosecurity, pathogen carryover, and C&D location-routing. |

---

## Core Theoretical Contributions

1. **PRISMA 2020 Cross-Community Synthesis (`4` Integrated Streams):** Bridges two disconnected research communities—**Operations Research (VRP/MCVRP/LRP)** and **Veterinary Epidemiology (transport rerouting & imperfect C&D)**—alongside cross-domain transfers from infectious-waste and hazmat routing.
2. **Unified 4-Axis Mathematical Taxonomy ([`taxonomy/four_axis_schema.md`](taxonomy/four_axis_schema.md)):** Classifies every formulation along:
   - *Axis 1 — Contamination & Transmission Dynamics:* Static arc-risk vs. continuous path-dependent carryover ($\rho \in [0,1]$, imperfect C&D $\delta_w > 0$).
   - *Axis 2 — Network & Facility Architecture:* Fixed-station VRP ($y_w = \bar{y}$) vs. endogenous C&D / transfer-hub LRP ($y_w \in \{0,1\}$) vs. two-echelon/multi-period networks.
   - *Axis 3 — Risk Functional & Multi-Objective Structure:* Additive ($\sum R$) vs. catastrophe-avoiding bottleneck ($\max R$) vs. joint survival probability ($1 - \prod (1 - p_e)$).
   - *Axis 4 — Uncertainty & Defuzzification Paradigm:* Deterministic vs. epistemic fuzzy/neutrosophic pre-/post-defuzzification vs. stochastic/robust spatial risk.
3. **Formal Structural Modeling Critique ([`pitfalls/formal_modeling_pitfalls.md`](pitfalls/formal_modeling_pitfalls.md)):** Documents **4 recurring mathematical formulation pitfalls** with explicit counterexamples and formal repairs (sum-vs-max masking, "green-farm washing" non-monotonicity, right $\alpha$-cut sign-reversal on C&D effectiveness vs. residual $\delta_w$, and MTZ subtour breakage under repeated C&D wash visits).
4. **Emerging-Market Biosecurity Research Agenda:** Contrasts Western bulk-silo infrastructure against Southeast Asian / Vietnamese smallholder-and-3F networks (narrow rural road restrictions, bagged + bulk mixed loads, scarce shared C&D stations).

---

## Repository Architecture

```text
ba-routing-review/
├── README.md                              # Overview, companion ecosystem, positioning
├── AGENTS.md                              # Agent workflow, PR-only & citation integrity rules
├── AI_POLICY.md                           # Transparency & human authorship policy
├── .github/PULL_REQUEST_TEMPLATE.md       # Standardized PR checklist & AI disclosure
├── protocol/
│   ├── prisma_protocol.md                 # PRISMA 2020 RQs, Boolean strings (Scopus/WoS/OpenAlex), IC/EC
│   └── prisma_wave1_report.md             # Wave-1 PRISMA accounting, Mermaid flow diagram & Wave-2 checklist
├── manuscript/
│   ├── outline.md                         # 6-section Q1 Review & Tutorial manuscript blueprint
│   ├── section1_introduction.md           # Section 1: Title, Abstract, Highlights, Positioning & RQs
│   ├── section2_prisma_and_bibliometrics.md # Section 2: PRISMA 2020 protocol, ASF surge, silos & gap map
│   ├── section2_bibliometrics_report.md   # Wave-2 enrichment audit, ASF surge, OR-vs-Vet silo & 4-axis gap report
│   ├── section3_mathematical_taxonomy.md  # Section 3 unified notation, 4-axis mathematical derivations & 44-row master table
│   ├── section4_formal_modeling_pitfalls.md # Section 4 formal critique: 4 structural pitfalls, counterexamples & proofs
│   ├── section5_algorithmic_synthesis.md  # Section 5: exact Set-Partitioning, ESPPRC, SR cuts & Pareto frameworks
│   ├── section6_emerging_markets_and_agenda.md # Section 6: SEA hybrid 3F/smallholder contrast & OP1-OP7 agenda
│   └── latex/                             # Elsevier Q1 elsarticle package (main.tex, sec1..sec6.tex, table_master_44.tex, main.pdf)
├── data/
│   ├── openalex_raw_corpus.csv            # Wave-1 OpenAlex harvest (n=207 deduplicated records)
│   ├── prisma_screened_corpus.csv         # Audited Wave-1 PRISMA decisions (87 included / 120 excluded)
│   ├── wave2_enriched_corpus.csv          # Wave-2 multi-API metadata + EuropePMC abstracts + curated verifications
│   └── bibliometrics/                     # 18 machine-readable Section 2-6 tables (4 core + 14 deep analytics CSVs)
├── figures/                               # 28 manuscript Matplotlib PDF/PNG figures (fig0..fig27) + TikZ + graphical_abstract.{pdf,png}
├── taxonomy/
│   ├── four_axis_schema.md                # Harmonized 4-axis classification schema (D0-D4, N1-N5, O0-O4, U0-U2)
│   ├── coding_matrix_template.csv         # Structured extraction template for PRISMA full-text coding
│   ├── wave1_coded_studies.csv            # Frozen Wave-1 baseline taxonomy coding (n=87)
│   ├── wave2_coded_studies.csv            # Enriched Wave-2 taxonomy coding (n=87)
│   ├── core_feed_vrp_deep_matrix.csv      # Deep 26-column synthesis of 13 Core Animal/Fish Feed VRP studies
│   └── master_classification_table.csv    # 44-row flagship cross-stream table + BA-VRP / BA-LRP targets
├── pitfalls/
│   └── formal_modeling_pitfalls.md        # 4 formal formulation pitfalls summary & Lean 4 reference index
├── references/
│   ├── seed_references.bib                # Verified-DOI seed bibliography (prior reviews + 4 streams)
│   └── review_bibliography.bib            # Master 97-entry 100%-DOI BibTeX database (87 Wave-2 + 10 classics)
└── scripts/
    ├── fetch_openalex_corpus.py           # Reproducible OpenAlex PRISMA corpus harvester & deduplicator
    ├── screen_prisma_corpus.py            # Deterministic PRISMA screening & Wave-1 taxonomy pipeline
    ├── enrich_wave2_corpus.py             # Multi-API Wave-2 enrichment, Scopus/WoS importer & deep feed matrix builder
    ├── build_section2_bibliometrics.py    # Reproducible Section 2 bibliometric CSV, figure & report generator
    ├── build_q1_review_figures.py         # Core Q1 visual suite generator (fig0, fig4..fig7 + Graphical Abstract)
    ├── build_deep_analytics_20_figures.py # Deep 20-figure & 14-CSV analytical atlas generator (fig8..fig27)
    ├── verify_section3_4_theory.py        # Exact rational counterexample verifier, Table 3.3 builder & manuscript auditor
    ├── build_latex_package.py             # Automated BibTeX (97 DOIs) & 44-row LaTeX table generator
    └── audit_review_manuscript.py         # Strict 13-gate parity auditor (PRISMA, CSVs, Figs, MD, BibTeX, LaTeX PDF)
```

---

## Quick Start — Harvest Initial OpenAlex PRISMA Corpus

```bash
python3 scripts/fetch_openalex_corpus.py --out data/openalex_raw_corpus.csv
/opt/homebrew/opt/python@3.14/bin/python3.14 scripts/build_q1_review_figures.py
python3 scripts/build_latex_package.py && make -C manuscript/latex
python3 scripts/audit_review_manuscript.py --strict
```

All changes follow the **PR-only, human-merge-only** workflow defined in [`AGENTS.md`](AGENTS.md).
