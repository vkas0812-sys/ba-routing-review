# Section 2: PRISMA Methodology and Quantitative Bibliometric Landscape

## 2.1 PRISMA 2020 Search, Deduplication, and Screening Protocol

To capture the fragmented literature across agricultural operations research, hazardous/infectious-waste routing, and veterinary epidemiology without survivorship or venue bias, we executed a systematic review adhering strictly to the **PRISMA 2020** guidelines (`page2021prisma`). Four structured boolean search streams (`S1–S4`) were queried programmatically via the OpenAlex bibliographic REST API (`2005–2026`), supplemented by manual BibTeX seed harvesting and bidirectional backward/forward snowballing:

- **Stream `S1` (Animal & Aquaculture Feed VRP / IRP):** Targeting `"animal feed"`, `"feed mill"`, `"livestock feed"`, `"aquafeed"`, or `"poultry feed"` combined with `"vehicle routing"`, `"multi-compartment"`, `"inventory routing"`, or `"location-routing"` (`n = 25` raw OpenAlex hits).
- **Stream `S2` (Livestock, Live-Animal, Milk, & Agro-Industrial Routing):** Broadening to `"swine"`, `"pig"`, `"poultry"`, `"dairy"`, `"raw milk"`, and `"slaughterhouse"` vehicle/production routing (`n = 75` raw hits).
- **Stream `S3` (Veterinary Epidemiology & C&D Transport Calibration):** Capturing empirical network transmission, transport fomite risk, truck washing, cleaning and disinfection, and biosecurity compliance (`n = 42` raw hits).
- **Stream `S4` (Cross-Domain Infectious Risk, Hazmat, Min-Max, & Neutrosophic VRP/LRP):** Retrieving exact and multi-objective methodological benchmarks featuring bottleneck risk caps, location-routing hubs, and SVNS/fuzzy epistemic uncertainty (`n = 29` raw hits).

Combining database queries (`171` raw records) with curated BibTeX seeds (`19` records) and citation snowballing (`35` records; `54` external records total) yielded `225` gross records. Exact DOI and normalized-title deduplication removed `18` duplicates (`171 + 54 - 18 = 207` unique records screened). Applying four explicit exclusion rules (`EC1–EC4`) excluded `120` records: `EC1 = 35` (non-transport biology, genetics, or feed nutrition chemistry); `EC2 = 27` (non-routing agricultural supply/policy studies without explicit vehicle paths or epidemiological contact graphs); `EC3 = 46` (off-domain passenger/urban e-commerce VRPs lacking infectious risk, biosecurity, multi-compartment feed, or epistemic fuzzy structure); and `EC4 = 12` (unverified abstracts, errata, or duplicates surviving automated matching). **Exactly `87` studies** passed full eligibility screening (`207 - 120 = 87`), partitioned into five analytical roles summarized in **Table 2.1**.

### Table 2.1 PRISMA 2020 Screening Ledger and Corpus Partition (`n = 87`)

| PRISMA Stage / Stream Role | Raw / Screened Count | Excluded / Breakdown | Final Included (`n = 87`) | Primary Function in Taxonomy & Synthesis |
| :--- | ---: | :--- | ---: | :--- |
| Database queries (`S1–S4`) | 171 | `S1=25, S2=75, S3=42, S4=29` | — | Algorithmic recall across OR & veterinary domains |
| Seed BibTeX + Snowballing | 54 | `19` BibTeX seeds + `35` snowball | — | Closes journal indexing gaps (e.g., *INFORMS J. Appl. Anal.*) |
| Deduplicated screened pool | **207** | `-18` exact DOI/title duplicates | — | Full Wave-1 title/abstract screening corpus |
| Excluded records (`EC1–EC4`) | `-120` | `EC1=35, EC2=27, EC3=46, EC4=12` | — | Deterministic audit logged in PRISMA ledger |
| **Role 1:** `Core_Feed_VRP` | — | Deep-coded 13-study matrix | **13** (`14.9%`) | Direct feed-mill bulk/bagged/aquafeed VRP & IRP (`2017–2026`) |
| **Role 2:** `Livestock_Collection_VRP` | — | Structural agricultural MCVRP/VRP | **25** (`28.7%`) | Live-animal, milk, cold-chain, and rural multi-compartment OR models |
| **Role 3:** `Vet_Epi_CD_Calib` | — | Biological fomite & C&D calibration | **18** (`20.7%`) | ASF/PRRS/PEDV GPS contact networks, ABM, & experimental wash efficacy |
| **Role 4:** `CrossDomain_Risk_Benchmark` | — | Algorithmic & Pareto benchmarks | **27** (`31.0%`) | Hazmat, infectious-waste LRP, Min-Max risk, B&P, and SVNS/fuzzy models |
| **Role 5:** `Prior_Review` | — | Comparative survey positioning | **4** (`4.6%`) | Adjacent 2014–2026 reviews excluded from primary `n = 83` tallies |
| **Primary Quantitative Corpus (`1–4`)** | — | `65` OR optimization + `18` Vet-Epi | **83** (`95.4%`) | Denominator for all `D × N × O × U` contingency matrices |

![PRISMA 2020 Two-Track Screening Flow Diagram](../figures/fig0_prisma2020_flow.png)

---

## 2.2 Wave-2 Metadata Enrichment, Provenance Hygiene, and Temporal ASF Surge

Because several commercial publishers withhold abstracts from OpenAlex, Wave 2 systematically audited and enriched all `87` included papers without inventing synthetic summaries (`enrich_wave2_corpus.py`):
- **Verbatim API Abstracts (`67/87`, `77.0%`):** `63` OpenAlex inverted-index reconstructions (including `raba2022digital`) plus `4` full verbatim abstracts recovered via EuropePMC (`galvis2024role`, `sykes2025identifying`, `hassanpour2023infectious`, `sethanan2016differential`).
- **Full-Text PDF Anchors & Verified Publisher Notes (`20/87`, `23.0%`):** `3` key closed-API benchmark studies verified from full-text PDFs (`galvis2025mitigating`, `wang2023routing`, `ghosh2023closed`), and `17` records annotated strictly via verified publisher/RePEc/PubMed bibliographic metadata stored in dedicated fields (`0` fabricated abstracts).
- **Affiliation & Open-Access Completeness:** `87/87` (`100.0%`) geographic/affiliation coverage (`84` via OpenAlex + `3` verified records), with `59/87` (`67.8%`) Open Access (`Gold 18, Hybrid 13, Green 12, Diamond 10, Bronze 6`) versus `28` closed-access works.

![Temporal Publication Surge After the 2018 ASF Emergence](../figures/fig1_temporal_asf_surge.png)

**Figure 2.1** (reproduced from `fig1_temporal_asf_surge.pdf`) demonstrates a sharp epidemiological inflection aligned with the 2018 global ASF panzootic (`table_temporal_trends.csv`):
- **Pre-ASF Era (`2005–2017`, 13 years):** Only **`15`** studies appeared across all streams (`1.15` papers/year; `17.2%` of corpus), dominated by deterministic Norwegian/Danish/Dutch livestock routing (`tarantilis2005flexible`, `claassen2006application`, `gribkovskaia2006optimization`, `oppen2007tabu`, `oppen2010exact`).
- **Post-ASF Era (`2018–2026`, 9 years):** Output surged to **`72`** studies (`8.00` papers/year; **`82.8%`** of corpus)—a **`6.93x`** jump in annual publication velocity, with **`57`** studies (`65.5%`) published between `2021` and `2026`, peaking in `2025` (`13` studies) following concurrent surges in ASF fomite simulation (`galvis2025mitigating`, `martinez2025truck`, `sykes2025identifying`) and post-COVID medical-waste LRP (`feyzli2025sustainable`, `rowley2025homehealthcare`).

---

## 2.3 Disciplinary Silos, Core Feed Depth, and Research Gap Map

Despite sharing identical physical fleets and biological hazards, OR optimization authors and veterinary epidemiologists publish in non-overlapping venues and model incompatible abstractions of vehicle contamination (**Table 2.2**; **Figure 2.2**).

![Disciplinary Venue Divide and Geographic Distribution](../figures/fig2_community_venue_divide.png)

### Table 2.2 Disciplinary Silo Between OR Optimization and Veterinary Epidemiology (`n = 87`)

| Venue Domain | Total Studies | `D0` (No Biosecurity) | `D1–D2` (Static / Dist Risk) | `D3–D4` (Path Memory / C&D) | Review (`N/A`) | Infectious C&D (`D3/D4` + Wash) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **OR / IE / CS** | **56** | 38 | 15 | 1 | 2 | 0 |
| **Veterinary & Animal Science** | **18** | 5 | 1 | 12 | 0 | 9 |
| **Sustainability & Multidisciplinary** | **13** | 7 | 4 | 0 | 2 | 0 |
| **Total Corpus** | **87** | **50** | **20** | **13** | **4** | **9** |

*(Source: `data/bibliometrics/table_venue_community_divide.csv`; primary subset $n = 83$ excludes the 4 `Prior_Review` studies.)*

Three empirical structural findings emerge from **Table 2.2**, the `13`-paper `Core_Feed_VRP` audit, and **Figure 2.3** (`table_four_axis_joint_matrix.csv`):

1. **The Venue–Dynamics Dichotomy (`D2 | D3` Frontier):** Under the harmonized four-axis schema (`D3` = path-dependent vehicle carryover $\rho \in [0,1]$ with imperfect C&D $\delta_w > 0$; `D4` = coupled multi-farm ABM or SIR outbreak dynamics), **`12/13` (`92.3%`)** of all `D3–D4` studies—and **`6/6` (`100.0%`)** of `D3` vehicle-carryover models plus **`9/9` (`100.0%`)** of `D3–D4 + Wash` studies—reside inside **Veterinary & Animal Science** venues (led by *Preventive Veterinary Medicine* [`9`] and *Transboundary and Emerging Diseases* [`2`]) relying on fixed-route simulations or clinical swab trials (`galvis2025mitigating`, `parker2025evaluation`, `urbaniec2025disinfection`, `bolo2025decontamination`, `gebhardt2021sampling`, `thakur2017modelling`). Conversely, **`64/65` (`98.5%`)** of mathematical VRP/LRP optimization studies stop at `D0–D2` (`45` `D0`, `2` `D1`, `17` `D2`), only `1/65` (`gamchi2020novel`) couples population SIR vaccine demand (`D4`, `O4`) without C&D, and `sethanan2016differential` prices a fixed `D0` sanitizing fee without carryover—leaving **`0/65` OR studies formulating `D3` vehicle contamination state $\rho_{vk} \in [0, 1]$ attenuated by $\delta_w \in (0, 1)$.**
2. **Economic Tunnel Vision in `Core_Feed_VRP` (`n = 13`):** Among all `13` core animal and aquafeed routing papers (`2017–2026`), **`11/13` (`84.6%`)** ignore biosecurity completely (`D0`); only **`2/13`** (`raba2022digital`, `tordecilla2021agile`) enforce static farm visit priorities (`D1`); **`0/13`** model C&D wash stations (`cd_wash = no`) or `D3` carryover; **`13/13` (`100.0%`)** optimize purely economic objectives (`O0`); and only **`3/13`** (`guitian2019routing`, `tordecilla2021agile`, `raba2022digital`) capture farm road-width fleet bans (`V_small`). Meanwhile, Southeast Asian feed VRPs (`buttayothee2026sustainability`, `sessomboon2025multi`, `sessomboon2024pickup`, `sriwana2022design`) address multi-depot backhauling and third-party rentals in endemic ASF regions (`Asia-Pacific = 29`, `33.3%`) without any biosecurity constraints.
3. **Empty Joint Cells in the Four-Axis Gap Matrix (`n = 83`):** Cross-tabulating Axes `(D, N, O, U)` (**Figure 2.3**) confirms five unoccupied cells below the `D2 | D3` frontier: **`GAP 1`** (`D3/D4 × N4` endogenous C&D LRP = `0`), **`GAP 2`** (`D3 × Exact B&P` = `0`, whereas the sole `D4` exact model is non-C&D vaccine VRP `gamchi2020novel`), **`GAP 3`** (`D3/D4 × N5` two-echelon transfer hubs = `0`), **`GAP 4*`** (`D3/D4 × U1` stochastic OR optimization = `0` vs. `8` Vet-Epi simulations), and **`GAP 5`** (`D3/D4 × U2a–U2c` = `0`, including **`0`** in `D3 × O2 × U2`).

![Four-Axis Community Research Gap Heatmap](../figures/fig3_four_axis_gap_heatmap.png)

---

## 2.4 Stream-Level PRISMA Attrition, Citation Velocity, and Open-Access Provenance

Beyond raw publication counts, auditing why candidate records enter or exit each stream reveals the structural boundary between animal health and industrial routing (**Figure 8**). Across all `207` deduplicated screening records (`data/prisma_screened_corpus.csv`), overall inclusion yield is `87/207` (`42.0%`), but attrition signatures diverge sharply by query stream:
- **Stream 1 (`S1_Feed_VRP`: `12/25 = 48.0%` included primary hit; `13` total `Core_Feed_VRP` after resolving multi-stream matches):** Eight exclusions fail `EC1` because feed-mill scheduling or grain-blending studies omit truck routing, while zero fail `EC3` (generic perishables).
- **Stream 2 (`S2_Livestock_Routing`: `26/71 = 36.6%` primary yield):** Exclusions concentrate heavily in `EC3` (`28/45` exclusions) due to cold-chain, chilled meat, and generic agri-food urban VRP papers that model shelf-life decay without live-animal biosecurity or C&D rules, plus `9` `EC4` conceptual surveys.
- **Stream 3 (`S3_Vet_Epi_CD`: `12/42 = 28.6%` primary yield):** Nearly three-quarters of exclusions (`24/30`) fail `EC1`—serological field surveys, barn-level ASF biosecurity checklists, or static contact-network analyses lacking explicit transport itineraries or truck-wash stations.
- **Stream 4 (`S4_CrossDomain_Risk`: `25/29 = 86.2%` yield):** High screening precision reflects targeted mathematical benchmarks transferring Min–Max risk (`O2`), Branch-and-Price (`N4`), and Neutrosophic-Fuzzy (`U2`) formulations. Across time, screening volume doubled from `52` records (`<=2017`, `28.8%` included) and `53` (`2018–2021`, `50.9%`) to `102` records (`2022–2026`, `44.1%` included).

![Stream-Level PRISMA Attrition and Temporal Yield](../figures/fig8_prisma_stream_attrition_matrix.png)

Citation-velocity mining (`cited_by_count / (2027 - year)`, totaling `2,416` citations across `n = 87`, median `15.0` citations) uncovers a striking academic reward asymmetry (**Figure 9**):
- **`CrossDomain_Risk_Benchmark` leads impact (`n = 27`, `961` citations, median `5.50/yr`, mean `6.28/yr`):** Anchored by `govindan2022green` (`136` citations; `27.20/yr`), `hassanpour2023infectious` (`53`; `13.25/yr`), `szmelterjarosz2021neutrosophic` (`68`; `11.33/yr`), `wang2023routing` (`41`; `10.25/yr`), `zandieh2023comprehensive` (`36`; `9.00/yr`), `bula2018biobjective` (`79`; `8.78/yr`), and `ghosh2023closed` (`34`; `8.50/yr`).
- **`Vet_Epi_CD_Calib` draws rapid post-ASF uptake (`n = 18`, `322` citations, median `3.94/yr`, mean `4.11/yr`):** Led by `galvis2024role` (`9.33/yr`), `galvis2022modelling` (`9.20/yr`), and `yoo2021transmission` (`9.00/yr`).
- **`Core_Feed_VRP` lags in scholarly velocity (`n = 13`, `100` citations, median `0.83/yr`, mean `1.50/yr`, median `2.0` citations):** Whereas `Livestock_Collection_VRP` classics (`tarantilis2005flexible` `105`, `sethanan2016differential` `96`, `oppen2010exact` `96`, `oppen2007tabu` `91`) reach median `3.00/yr`, `Core_Feed_VRP` remains predominantly industrial/cost-only (`O0`), limiting cross-disciplinary visibility beyond domain practitioners.

![Citation Impact and Velocity Asymmetry Across Roles](../figures/fig9_citation_impact_and_velocity.png)

Open-Access (OA) stratification (`59/87 = 67.8%` OA overall; **Figure 13**) explains why automated corpus builders often undercount engineering benchmarks: `25/28` (`89.3%`) closed-access records sit inside OR/IE/CS journals (`58.9%` OA overall vs. `83.3%` in Veterinary and `84.6%` in Sustainability venues). Closed-access OR articles exhibit higher editorial abstract omission rates (`12/28` required verified editorial summaries and `2/28` full-text anchors) despite strong mean velocity (`4.53/yr`), behind only `Hybrid` (`6.52/yr`, dominated by flagship veterinary and Elsevier OR journals) and `Green` (`5.99/yr`) OA tiers.

![Open-Access Stratification and Wave-2 Metadata Provenance](../figures/fig13_oa_provenance_and_impact.png)

---

## 2.5 Automated OpenAlex Ontology Bifurcation and Lexical Co-Occurrence Silos

Independently of manual taxonomic coding, OpenAlex automated subject classification exposes the same epistemic fault line (**Figure 10**):
- **Field Concentration (`n = 87`):** `Engineering` captures `59/87` (`67.8%`) of the corpus (`12` `Core_Feed_VRP`, `25` `Livestock_Collection_VRP`, `20` `CrossDomain_Risk_Benchmark`, plus `1` veterinary electrostatic aerosol engineering trial `bolo2025decontamination` and `1` review `ostermeier2020multicompartment`), while `Agricultural & Biological Sciences` accounts for `17/87` (`19.5%`: `15` `Vet_Epi_CD_Calib` + `2` livestock/supply-chain reviews) and `Medicine` covers `5/87` (`5.7%`).
- **Automated Topic vs. `D0–D4` Wall:** Within the `53` papers tagged under `Vehicle Routing Optimization Methods`, **`38` (`71.7%`) sit at `D0`, `2` (`3.8%`) at `D1`, `12` (`22.6%`) at `D2`, `1` (`1.9%`) is a review, and `0/53` (`0.0%`) reach `D3` vehicle carryover**. Conversely, within `Animal Disease Management and Epidemiology` (`n = 15`), `10/15` (`66.7%`) sit at `D3` (`4`) or `D4` (`6`), confirming that citation/indexing recommender engines structurally isolate the two literatures.

![Automated OpenAlex Ontology Field and Topic Wall](../figures/fig10_openalex_ontology_silo_map.png)

Extracting 16 canonical domain and methodological concepts across titles, keywords, abstracts, and coded fields (`n = 87`; **Figure 11**) measures the lexical disconnect quantitatively:
- **Zero-Bridge Vocabulary:** Between primary OR optimization (`n = 65`) and veterinary epidemiology (`n = 18`), `VRP / Routing` appears in `89.2%` (`58/65`) of OR studies vs. `0.0%` (`0/18`) of Vet-Epi studies; `MILP / Exact` (`49.2%` vs. `0.0%`), `Metaheuristic` (`41.5%` vs. `0.0%`), and `Multi-Objective` (`32.3%` vs. `0.0%`) are likewise strictly OR-exclusive.
- **One-Sided Biosecurity Lexicon:** Conversely, `Biosecurity / Pathogen` appears in `100.0%` (`18/18`) of Vet-Epi studies vs. `12.3%` (`8/65`) of OR studies, `Swine / Pig` in `77.8%` vs. `1.5%`, `ASF / PRRS / HPAI` in `38.9%` vs. `0.0%`, `C&D / Disinfection` in `38.9%` vs. `1.5%` (merely dairy-hygiene cost `sethanan2016differential`), and `Contamination Memory` in `33.3%` vs. `0.0%`. Across all `87` papers, co-occurrence between `Multi-Compartment` and `C&D / Disinfection` occurs in only `1/87` studies (narrative mention without joint optimization), and `MILP / Exact + C&D / Disinfection` sits at **`0/87`**.

![Concept Co-Occurrence Network and Disciplinary Vocabulary Asymmetry](../figures/fig11_keyword_cooccurrence_network.png)

---

## 2.6 Global Institutional Research Schools, Bradford Venue Dispersion, and Commodity Stratification

Spatial, institutional, and outlet clustering reveals six largely disconnected regional research schools across `127` unique institutions and `24/87` (`27.6%`) multinational co-authorships (**Figure 12**, **Figure 14**):
- **Country & School Specialization:** `China (16)` concentrates on bi-objective hazmat/medical-waste routing (`15` Stream 4 + `1` review); `USA (15)` leads veterinary swine carryover and C&D calibration (`11` Stream 3, anchored by `North Carolina State Univ.` `8` and `Univ. Minnesota` `3`, `USDA APHIS` `2`); `Iran (11)` drives fuzzy/sustainable livestock and medical-waste LRP (`Univ. Tehran` `6`, `Islamic Azad Univ.` `3`, `Kharazmi Univ.` `3`); `Spain (7)` pioneers European cooperative bulk-silo VRP/IRP (`Univ. Oberta de Catalunya` `3`); `Thailand (7)` leads industrial terrestrial feed MCVRP/3PL backhauling (`Khon Kaen Univ.` `7`); and `Norway (6)` drives maritime aquafeed and exact column generation (`Molde Univ. College` `4`). International co-authorship links (`CN-US=3`, `GB-TH=2`, `CO-ES=2`, `HK-KR=2`) rarely bridge Stream 3 swine epidemiologists with Stream 1/4 OR solvers.
- **Bradford's Law Dispersion (`64` unique journals):** Only `3` core journals (*Preventive Veterinary Medicine* `9`, *EJOR* `5`, *COR* `4`) account for `18/87` (`20.7%`) of the corpus (Zone 1); `11` multi-paper venues (`>=2` papers) account for `34/87` (`39.1%`), whereas `53` singleton journals (`60.9%`) scatter across operations research, agriculture, computing, and sustainability. Notably, **all `10` OR multi-paper venues combined score `0` on `D3` carryover**.

![Country Affiliation and Institutional Research Schools](../figures/fig12_country_institution_collaboration.png)

![Bradford Journal Dispersion and Core Venue Dynamics Mix](../figures/fig14_bradford_journal_concentration.png)

Finally, stratifying the `83` primary studies into `7` species/commodity chains (**Figure 15**) pinpoints where epidemiological modeling pressure actually concentrates:
- **`Swine & Pig-Feed Chains` (`n = 18`):** Captures `5/6` (`83.3%`) of all `D3` vehicle-carryover studies and `6/7` (`85.7%`) of all `D4` multi-farm outbreak models (`11/18 = 61.1%` at `D3–D4`; `44.4%` featuring C&D), driven by post-2018 ASF and PRRSV emergencies.
- **Feed, Dairy, Poultry & Aquafeed Chains (`n = 30` combined):** `11/11` (`100%`) Dairy, `8/8` (`100%`) Terrestrial Feed, `8/8` (`100%`) Poultry, and `3/3` (`100%`) Aquafeed models sit at `D0`, even while deploying rich operational fleets (`HF` up to `100%` in Aquafeed and `62.5%` in Terrestrial Feed; `MC` `33.3%` in Aquafeed, `18.2%` in Dairy, `12.5%` in Terrestrial Feed; `SD` `25.0%` in Terrestrial Feed). Thus, the economic fleet richness already exists in non-swine feed routing, awaiting cross-transfer of swine `D3` C&D physics.

![Commodity and Species Stratification Across Biosecurity Tiers](../figures/fig15_commodity_species_stratification.png)
