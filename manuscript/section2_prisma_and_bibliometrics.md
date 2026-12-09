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
