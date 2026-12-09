# PRISMA 2020 Systematic Review Protocol

**Working Title:** *Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Animal-Feed Supply Chains: A Systematic Review, Unified Mathematical Taxonomy, and Structural Modeling Critique*

---

## 1. Review Research Questions

- **RQ1 (Bibliometric & Community Divide):** How have vehicle routing (VRP/MCVRP/IRP) and location-routing (LRP) studies in livestock and animal-feed logistics evolved from 2005 to 2026, and where does the structural divide lie between Operations Research (OR) optimization models and Veterinary Epidemiology transport-risk studies?
- **RQ2 (Unified Mathematical Taxonomy):** How can existing formulations across animal-feed routing, live-animal biosecure transport, veterinary C&D rerouting, and infectious-waste/hazmat VRP–LRP be systematically organized along **four orthogonal mathematical axes** (contamination dynamics, facility/network architecture, risk functional, and uncertainty paradigm)?
- **RQ3 (Structural Formulation Pitfalls):** What recurring mathematical modeling defects (e.g., sum-vs-max catastrophe masking, non-monotone contamination updates, α-cut sign-reversal on C&D efficacy, and MTZ failure under repeated C&D visits) invalidate naive biosecure routing formulations, and how can they be formally repaired?
- **RQ4 (Algorithmic & Emerging-Market Agenda):** Which exact and matheuristic architectures (Set-Partitioning/ESPPRC, Branch-and-Price, Subset-Row cuts, route-skyline joins) best bridge laboratory benchmarks and real-world emerging-market livestock networks (e.g., Southeast Asian smallholder + 3F systems under endemic ASF)?

---

## 2. Four Integrated Literature Streams (Target Corpus: 100–130 Studies)

1. **Stream 1 — Animal-Feed VRP, MCVRP & Inventory Routing:** Multi-compartment trucks, bulk silos, multi-depot mills, selective backhauling, farm road-access limits, and static visit-order rules (e.g., Oppen et al., 2010; Guitián de Frutos & Casas-Méndez, 2019; Raba et al., 2022; Sessomboon et al., 2025; Bjelland et al., 2025; Buttayothee et al., 2026).
2. **Stream 2 — Live-Animal & Biosecure Livestock Routing:** Breeding-pyramid visit ordering (GGP → GP → PS → commercial), animal welfare/loading restrictions, and multi-site livestock movement optimization.
3. **Stream 3 — Veterinary Epidemiological Transport Rerouting & C&D Protocols:** Agent-based and contact-network evaluations of fomite/feed-truck transmission (ASF, PRRSV, PEDV), imperfect C&D attenuation, and GIS exposure routing (e.g., Dee et al., 2018, 2020; Galvis et al., 2022, 2024, 2025; Martinez et al., 2025; Foroutan et al., 2025).
4. **Stream 4 — Cross-Domain Transfer from Infectious-Waste & Hazmat VRP/LRP:** Catastrophe-avoiding Min–Max risk objectives, fixed-facility vs. endogenous-station LRP, exact $\varepsilon$-constraint / Branch-and-Price, and fuzzy–neutrosophic uncertainty modeling (e.g., Wang et al., 2023; Ghosh & Roy, 2023; Zandieh & Ghannadpour, 2023; Zhang et al., 2024, 2025; Duan et al., 2025; Wang et al., 2026).

---

## 3. Database Search Queries (2005–2026)

### 3.1 Scopus (`TITLE-ABS-KEY`)

- **Query S1 (Stream 1 — Animal-Feed VRP/LRP/IRP):**
  ```text
  TITLE-ABS-KEY(("animal feed" OR "livestock feed" OR "poultry feed" OR "swine feed" OR "compound feed" OR "bulk feed" OR "fish feed" OR "feed mill") AND ("vehicle routing" OR "location-routing" OR "location routing" OR "inventory routing" OR "multi-compartment")) AND PUBYEAR > 2004 AND PUBYEAR < 2027
  ```
- **Query S2 (Stream 2 — Live-Animal & Livestock Biosecure Routing):**
  ```text
  TITLE-ABS-KEY(("livestock" OR "swine" OR "pig" OR "poultry" OR "cattle") AND ("vehicle routing" OR "location-routing" OR "routing problem") AND ("biosecurity" OR "disease" OR "infection" OR "sanitation" OR "disinfection" OR "collection" OR "slaughterhouse")) AND PUBYEAR > 2004 AND PUBYEAR < 2027
  ```
- **Query S3 (Stream 3 — Veterinary Transport Rerouting & C&D):**
  ```text
  TITLE-ABS-KEY(("swine" OR "pig" OR "livestock" OR "poultry" OR "animal feed") AND ("cleaning and disinfection" OR "truck wash" OR "vehicle movement" OR "feed truck") AND ("rerouting" OR "routing" OR "biosecurity" OR "transmission")) AND PUBYEAR > 2010 AND PUBYEAR < 2027
  ```
- **Query S4 (Stream 4 — Infectious-Waste & Hazmat Risk/Fuzzy VRP–LRP Transfer):**
  ```text
  TITLE-ABS-KEY(("medical waste" OR "infectious" OR "hazardous material" OR "hazmat" OR "epidemic") AND ("vehicle routing" OR "location-routing") AND ("min-max" OR "peak risk" OR "epsilon-constraint" OR "neutrosophic" OR "fuzzy" OR "branch-and-price" OR "column generation")) AND PUBYEAR > 2014 AND PUBYEAR < 2027
  ```

### 3.2 Web of Science (`TS=`)
Mirror Queries `S1–S4` replacing `TITLE-ABS-KEY(...)` with `TS=(...)` and restricting `PY=(2005-2026)`, Document Type = `Article` or `Review`, Language = `English`.

### 3.3 OpenAlex (Automated Reproducible Baseline)
Automated via [`scripts/fetch_openalex_corpus.py`](../scripts/fetch_openalex_corpus.py) using `title_and_abstract.search` filters mirroring `S1–S4`, deduplicating on normalized DOI + lowercase title.

---

## 4. Eligibility Criteria

### Inclusion Criteria (`IC`)
- **`IC1`:** Peer-reviewed journal article (or seminal INFORMS/LNCS/IEEE full conference paper if foundational to an exact method or benchmark).
- **`IC2`:** Explicitly addresses routing, rerouting, inventory-routing, or location-routing in Streams 1–4.
- **`IC3`:** Reports an explicit mathematical optimization formulation, algorithmic framework, or quantitative transport-risk / C&D evaluation model.
- **`IC4`:** Published in English between 2005 and 2026 (with snowballing allowed for pre-2005 theoretical anchors such as Lai & Hwang, 1992; Liu & Liu, 2002).

### Exclusion Criteria (`EC`)
- **`EC1`:** Purely biological, nutritional, or metabolic papers using "route of administration / exposure" or "multi-compartment gut/bioreactor" terminology without transport logistics.
- **`EC2`:** Macro-level trade, policy, or qualitative commentary without routing/network modeling.
- **`EC3`:** General crop/harvesting/fresh-produce routing without transferable biosecurity, multi-compartment feed, or C&D structure.
- **`EC4`:** Duplicate records, non-peer-reviewed blog posts, or inaccessible abstracts lacking verifiable metadata.

---

## 5. Screening & Coding Workflow

1. **Identification:** Export Scopus + WoS + OpenAlex records into `data/raw/` (timestamped).
2. **Deduplication:** Automated DOI + normalized title deduplication (`scripts/`).
3. **Title/Abstract Screening:** Dual-pass screening logging exact `EC1–EC4` exclusion reasons.
4. **Full-Text Eligibility & Snowballing:** Backward/forward citation chasing on core Stream 1–3 anchors.
5. **Structured Extraction:** Code every included paper into [`taxonomy/coding_matrix_template.csv`](../taxonomy/coding_matrix_template.csv) with explicit `verified_level` (`full_text` vs. `abstract_only`).
