# Section 1: Introduction

## Title

**Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Feed Supply Chains: A Systematic Review, Unified Mathematical Taxonomy, and Structural Modeling Critique**

## Abstract

Transboundary animal diseases such as African Swine Fever (ASF) and Highly Pathogenic Avian Influenza spread rapidly along agricultural transport networks when feed-delivery trucks, live-animal haulers, and farm-collection fleets visit premises of heterogeneous health status without intermediate cleaning and disinfection (C&D). Despite a 6.93-fold post-2018 surge in annual research output across feed routing, livestock logistics, infectious-risk routing, and veterinary epidemiology (`72/87` studies in `2018–2026`), operations research (OR) and veterinary science remain isolated behind a methodological wall. Following PRISMA 2020 across `207` deduplicated records (`87` included: `83` primary studies and `4` prior reviews), this systematic review synthesizes `65` OR optimization models and `18` veterinary epidemiology studies under a **unified four-axis mathematical taxonomy**: infection dynamics (`D0–D4`), network architecture (`N1–N5`), risk objectives (`O0–O4`), and epistemic or stochastic uncertainty (`U0–U2`). Quantitative bibliometric mapping proves a structural void: `12/13` (`92.3%`) `D3–D4` contamination-carryover and epidemic-network studies—and `6/6` (`100.0%`) path-dependent vehicle-carryover and C&D models (`D3`)—sit inside veterinary simulation venues, whereas `64/65` (`98.5%`) OR optimization studies remain confined to `D0–D2` memoryless or static proximity models (`1/65` couples macroscopic `D4` SIR vaccine demand without C&D, `0/65` model `D3` continuous vehicle carryover $\rho \in [0, 1]$ with imperfect disinfection $\delta_w > 0$, and `13/13` core feed VRP studies omit C&D stations). We isolate and prove four structural formulation pitfalls—Min-Sum risk masking of catastrophic spikes, non-monotone green-farm washing under convex or reset updates, right $\alpha$-cut sign reversal on disinfection efficiency, and single-node Miller–Tucker–Zemlin (MTZ) collapse under repeated wash visits—providing closed-form algebraic repairs and worked rational counterexamples. Finally, we synthesize exact Set-Partitioning, Elementary Shortest Path Problem with Resource Constraints (ESPPRC), Subset-Row cuts, and $\varepsilon$-constraint algorithms, and establish a seven-point research agenda (`OP1–OP7`) tailored to hybrid three-tier 3F/smallholder supply chains in Southeast Asia and Vietnam.

## Highlights

- PRISMA 2020 review (n = 87) bridging livestock VRP/LRP and veterinary epidemiology
- Post-2018 ASF emergence triggered a 6.93x annual surge (82.8% of corpus, 2018-2026)
- Four-axis mathematical taxonomy (D, N, O, U) unifies 42 flagship models + 2 targets
- 100% of D3 path-memory C&D studies sit in vet venues; 0/65 in OR optimization
- Four formal modeling pitfalls proved via rational counterexamples and exact repairs

## Keywords

`biosecurity vehicle routing`; `location-routing problem`; `animal feed supply chain`; `contamination memory`; `cleaning and disinfection`; `exact Pareto optimization`

---

## 1.1 The Transport-Mediated Biosecurity Paradox

Modern intensive livestock and aquaculture production relies on tightly synchronized logistics connecting feed mills, breeding pyramids (Great-Grandparent `GGP` $\to$ Grandparent `GP` $\to$ Parent Stock `PS` $\to$ commercial grower/finisher farms), slaughterhouses, and rendering plants. Within this network, vehicles act simultaneously as indispensable economic lifelines and high-efficiency mechanical vectors (`galvis2022modelling`, `galvis2024role`, `sykes2025identifying`). Feed trucks routinely serve 4–12 geographically clustered farms per shift across mixed herd ownership, carrying dust, fecal matter, and manure-borne pathogens on wheels, undercarriages, cab interiors, and pneumatic auger hoses.

Following the 2018 panzootic emergence of African Swine Fever Virus (ASFV) across China, Southeast Asia, and Eastern Europe (`gebhardt2021sampling`, `yoo2021dynamics`), veterinary contact-network studies established that shared transport vehicles rival direct pig movements as primary drivers of between-farm transmission (`galvis2022modelling`, `sykes2022estimating`, `martinez2025truck`). Cleaning and disinfection (C&D) protocols—comprising dry cleaning, detergent wash, thermal drying, and chemical sanitization at dedicated truck washes—can depress pathogen load by $70\%$–$99.9\%$, yet field trials confirm that real-world C&D is **imperfect** ($\delta_w \in (0, 1)$, `thakur2017modelling`, `parker2025evaluation`, `urbaniec2025disinfection`, `bolo2025decontamination`), sensitive to organic matter soiling, ambient temperature, and driver dwell-time compliance (`galvis2025mitigating`).

Yet when farm managers turn to vehicle routing optimization to cut freight spend (`celikdin2023fleet`, `sriwana2022design`, `sessomboon2025multi`), classical cost-minimizing Vehicle Routing Problems (VRPs) pack spatially adjacent farms onto the same route regardless of epidemiological risk—maximizing contact between infected (Red/Amber) and naïve high-value breeding (Green) premises. Conversely, epidemiological Agent-Based Models (ABMs) simulate detailed within-route fomite decay and C&D interventions (`galvis2025mitigating`, `martinez2025truck`) over fixed observed GPS trajectories (`yoo2021transmission`, `galvis2026multinetwork`), without jointly optimizing fleet dispatch, multi-compartment feed loading, or wash-station siting (`N4` LRP). This disconnect leaves practitioners without mathematically sound, biosecurity-aware routing tools. At macro scale, this structural asymmetry creates a stark leverage paradox: high-value `GGP/GP` breeding nuclei account for just `8%` of annual regional feed tonnage yet carry `68%` of genetic loss exposure, whereas smallholder and unwashed return-trailer streams generate `82%` of endemic fomite shedding.

![Macro Proportional Tonnage Flows vs. Genetic Value and Pathogen Leverage Paradox](../figures/fig28_macro_tonnage_leverage_sankey.png)

---

## 1.2 Positioning Against Prior Literature Reviews (`2014–2026`)

No existing systematic review bridges mathematical VRP/LRP formulation, veterinary fomite-memory calibration, and truck-wash facility siting. Four peer-reviewed surveys surround adjacent facets of the problem (`rodriguez2014operations`, `ostermeier2020multicompartment`, `cislaghi2023live`, `bublik2026optimisation`), as positioned in **Table 1.1**.

### Table 1.1 Positioning of This Review Against Prior Adjacent Surveys (`2014–2026`)

| Survey Study | Venue & Year | Scope & Corpus Boundary | Contamination Dynamics (`D0–D4`) | Wash Siting (`N4` LRP) | Exact Risk / Epistemic (`O, U`) | Formal Modeling Pitfalls | Critical Limitation Relative to Biosecure Routing |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `rodriguez2014operations` | *Annals of Operations Research* (`2014`) | OR models across pig supply chains (`> 12` years old; pre-2018 ASF panzootic) | None (`D0` only; biological focus on herd growth) | No | No | No | Predates modern ASF fomite modeling, GPS vehicle contact graphs, and multi-compartment feed routing. |
| `ostermeier2020multicompartment` | *European Journal of Operational Research* (`2020/2021`) | Multi-Compartment VRP (MCVRP) across fuel, waste, and feed distribution | `D0` economic compartment segregation only (no cross-farm contagion) | Partial (depot hubs only, no C&D) | Cost-only (`O0`) focus | No | Treats feed MCVRP purely as compartment packing; ignores external chassis pathogen carryover (`D3–D4`) and C&D wash visits. |
| `cislaghi2023live` | *Rev. Adm. UFSM* (`2023`) | Live-animal transportation management (welfare, stress, legislation) | Qualitative sanitation mention only (`D0/D1` narrative) | No | No | No | Qualitative management review; omits MILP, Set-Partitioning, Branch-and-Price, and multi-objective Pareto theory. |
| `bublik2026optimisation` | *Agricultural Economics* (`2026`) | General agricultural transport optimization (`63` crop/harvest/agri-logistics studies) | `D0` (harvest perishability, zero livestock biosecurity) | General hubs (`N4`), zero C&D | Single/multi-cost (`O0`, rare emissions) | No | Broad agronomic logistics focus; misses feed silos, breeding pyramids, veterinary C&D decay, and infectious risk caps. |
| **This Review** | Target: *COMPAG* / *EJOR* (`2026`) | **`87` PRISMA studies** (`13` feed VRP + `25` livestock/collection VRP + `18` vet-epi C&D + `27` cross-domain risk + `4` reviews) | **Full `D0–D4` axis** (imperfect C&D attenuation $\delta_w > 0$) | **Full `N1–N5`** (`N3` fixed wash, `N4` endogenous LRP, `N5` 2E-hubs) | **Full `O0–O4` & `U0–U2`** (Min-Max bottleneck, SVNS/$\alpha$-cut) | **Yes (4 proved pitfalls + counterexamples)** | First unified OR–epidemiology taxonomy, formal critique of invalid VRP constraints, and SEA smallholder/3F roadmap. |

Rather than compiling a narrow descriptive summary solely of animal-feed papers (`13` studies, insufficient on its own for theoretical synthesis), this review unifies four interlocking research streams: (1) core animal and aquaculture feed routing (`Core_Feed_VRP`); (2) broader livestock, live-animal, raw-milk, and agro-industrial multi-compartment VRPs (`Livestock_Collection_VRP`); (3) quantitative veterinary epidemiology and truck-wash decontamination studies (`Vet_Epi_CD_Calib`); and (4) methodological benchmarks from hazmat and infectious-waste VRP/LRP (`CrossDomain_Risk_Benchmark`).

---

## 1.3 Research Questions and Core Contributions

This review investigates four explicit research questions (`RQ1–RQ4`):

- **`RQ1` (Bibliometric & Epistemic Silo Diagnosis):** How have publications across feed routing, livestock routing, infectious-risk routing, and veterinary epidemiology evolved around the 2018 ASF panzootic, and what quantitative discontinuities separate OR solvers from veterinary epidemiology models?
- **`RQ2` (Unified Mathematical Taxonomy):** What unified multi-axis algebraic formulation classifies path-dependent fomite carryover, C&D network architectures, risk aggregation operators, and epistemic neutrosophic/fuzzy uncertainty across both communities?
- **`RQ3` (Structural Modeling Critique & Algorithmic Synthesis):** Which subtle mathematical pitfalls break naïve combinations of existing VRP/LRP/fuzzy constraints when imperfect C&D is introduced, and which exact vs. metaheuristic solution paradigms (`Set-Partitioning`, `ESPPRC`, `Subset-Row cuts`, $\varepsilon$-constraint) remain valid after repair?
- **`RQ4` (Emerging-Market Adaptation):** Why do European bulk-silo VRP models fail directly in Southeast Asian and Vietnamese hybrid 3F (Feed–Farm–Food) plus smallholder supply chains, and what actionable research agenda resolves this deployment gap?

Across **Sections 2–6**, this paper delivers five main contributions:
1. A reproducible **PRISMA 2020** bibliometric audit (`207` unique records $\to$ `87` included; `77.0%` verbatim abstracts + `3.4%` full-text anchors + `19.5%` curated notes) exposing the **6.93x post-ASF surge** and the disciplinary divide placing `12/13` (`92.3%`) `D3–D4` studies—and `6/6` (`100%`) `D3` vehicle-carryover models—inside veterinary venues versus `0/65` OR `D3` models.
2. A **unified four-axis mathematical taxonomy (`D × N × O × U`)** harmonizing notation across `42` flagship literature models alongside companion `BA-VRP` (`ba_vrp_target`) and `BA-LRP` (`ba_lrp_target`) benchmarks (`master_classification_table.csv`).
3. **Four formal modeling pitfalls** (Section 4), each accompanied by exact rational counterexamples, validity propositions, and Lean-4-compatible algebraic repairs separating linear-cost pricing from nonlinear path-state propagation.
4. A comparative synthesis of **exact vs. approximate solvers** across all `65` OR studies, clarifying why nonlinear $\rho$-state and repeatable C&D visits break compact arc-based MILPs and elevate route-based Set-Partitioning / Column Generation (`desrochers1992`, `jepsen2008subset`) with exact Pareto $\varepsilon$-constraint / AUGMECON exploration (`mavrotas2009effective`).
5. A **seven-problem research agenda (`OP1–OP7`)** co-designed around smallholder truck-width limits (`V_small`), dual bulk/bagged SKUs, scarce public truck washes, and hybrid 3F supply governance in emerging livestock economies.

---

## 1.4 Roadmap of the Paper

**Section 2** details the PRISMA 2020 protocol, metadata provenance, temporal ASF surge, and four-axis research gap map. **Section 3** defines the unified `D × N × O × U` mathematical taxonomy and master `44`-entry classification table. **Section 4** formalizes and repairs the four structural modeling pitfalls with worked counterexamples. **Section 5** evaluates solver architectures across the `65` OR studies, contrasting compact MILP against Branch-and-Price and exact multi-objective $\varepsilon$-constraint schemes. **Section 6** bridges the Southeast Asian operational gap and outlines future research problems `OP1–OP7`.
