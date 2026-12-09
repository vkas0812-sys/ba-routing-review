# Section 2 & Wave-2 Quantitative Bibliometric Landscape (`ba-routing-review`)

> **Corpus Scope:** `87` PRISMA-included studies (`83` primary research + `4` prior surrounding reviews) harvested in Wave 1 and enriched across OpenAlex work metadata + EuropePMC + curated publisher/RePEc verification in Wave 2.  
> **Core Deep Matrix:** `13/13` `Core_Feed_VRP` studies (2017–2026) standardized in [`taxonomy/core_feed_vrp_deep_matrix.csv`](../taxonomy/core_feed_vrp_deep_matrix.csv).

---

## 2.1 Wave-2 Metadata & Abstract Recovery Audit

| Provenance / Quality Dimension | Count (`n = 87`) | Share | Notes |
| :--- | ---: | ---: | :--- |
| Verbatim abstracts (Wave-1 OpenAlex baseline) | 63 | 72.4% | Reconstructed directly from OpenAlex inverted index (includes `raba2022digital`) |
| Newly recovered verbatim abstracts via EuropePMC | 4 | 4.6% | `galvis2024role`, `sykes2025identifying`, `hassanpour2023infectious`, `sethanan2016differential` |
| **Total verbatim API abstracts** | **67** | **77.0%** | Stored in `abstract_enriched` |
| Full-text PDF key anchors (closed API abstract) | 3 | 3.4% | `galvis2025mitigating`, `wang2023routing`, `ghosh2023closed` (+ `raba2022digital` above = `4` total `full_text` in CSV) |
| Verified publisher / RePEc / PubMed secondary summaries | 17 | 19.5% | Stored strictly in `verified_notes` (`0` synthetic abstracts) |
| Geographic & affiliation coverage | 87 | 100.0% | `84` directly from OpenAlex + `3` verified (`TR`, `CN`, `CZ/NO`) |
| Open Access status (`closed` vs. OA variants) | 59 OA / 28 Closed | 67.8% OA | Gold `18`, Hybrid `13`, Green `12`, Diamond `10`, Bronze `6` |

---

## 2.2 Temporal Acceleration After the 2018 Global ASF Panzootic

![Temporal ASF Publication Surge](../figures/fig1_temporal_asf_surge.png)

- **Pre-ASF baseline (`2005–2017`, 13 years):** **`15`** studies (`1.15` studies/year; `17.2%` of total corpus).
- **Post-ASF acceleration (`2018–2026`, 9 years):** **`72`** studies (`8.00` studies/year; **`82.8%`** of total corpus) — a **`6.93x`** increase in annual publication rate following the 2018 Asian/European ASF emergence and subsequent COVID-19 infectious-waste VRP surge (`57` studies in `2021–2026`, `65.5%`).
- Exact annual stream counts are stored in [`data/bibliometrics/table_temporal_trends.csv`](../data/bibliometrics/table_temporal_trends.csv).

---

## 2.3 The Disciplinary Silo: OR/Optimization vs. Veterinary Epidemiology

![Disciplinary Venue Divide and Geography](../figures/fig2_community_venue_divide.png)

| Venue Domain | Total Studies | `D0` (No Biosecurity) | `D1–D2` (Static / Distance Risk) | `D3–D4` (Path Memory / ABM C&D) | Review (`N/A`) | Infectious C&D (`D3/D4` + Wash) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **OR / IE / CS** | **56** | 38 | 15 | 1 | 2 | 0 |
| **Veterinary & Animal Science** | **18** | 5 | 1 | 12 | 0 | 9 |
| **Sustainability & Multidisciplinary** | **13** | 7 | 4 | 0 | 2 | 0 |

- **Quantitative Silo Finding:** Under the harmonized four-axis schema (`D3` = path-dependent vehicle carryover $\rho \in [0,1]$ with imperfect C&D $\delta_w > 0$; `D4` = coupled multi-farm/population ABM or SIR outbreak dynamics), **`12/13` (`92.3%`)** of all `D3–D4` contamination-carryover and epidemic-network studies reside inside `Veterinary & Animal Science` (led by *Preventive Veterinary Medicine* and *Transboundary and Emerging Diseases*) using agent-based or empirical network models rather than mathematical VRP/LRP solvers. Conversely, **`64/65` (`98.5%`)** of mathematical VRP/LRP optimization studies (`OR / IE / CS` + `Sustainability`) remain confined to `D0–D2` (`D0 = 45`, `D1–D2 = 19`), only `1/65` (`gamchi2020novel`, population SIR vaccine VRP without C&D) touches `D4`, **`0/65`** model `D3` vehicle-level contamination carryover (`rho` with `delta_w > 0`), and `1/65` (`sethanan2016differential`) prices fixed `D0` dairy-tank sanitizing cost without infectious risk propagation.
- **Top Contributing Journals:** *Preventive Veterinary Medicine* (`9`), *European Journal of Operational Research* (`5`), *Computers & Operations Research* (`4`), *Computers & Industrial Engineering* (`2`), *Computers and Electronics in Agriculture* (`2`), *International Journal of Logistics Systems and Management* (`2`), *IEEE Access* (`2`), *Transboundary and Emerging Diseases* (`2`).
- **Geographic & Emerging-Market Skew:** `Asia-Pacific` (`29`, `33.3%`), `Multi-Region` (`23`, `26.4%`), `Europe` (`19`, `21.8%`), `North America` (`13`, `14.9%`), `Latin America & MENA` (`3`, `3.4%`). Crucially, European bulk-silo VRP studies (`Spain`, `Norway`) lead feed routing and static `D1` tiers (`raba2022digital`, `tordecilla2021agile`, `guitian2019routing`), whereas Southeast Asian feed VRP (`Thailand`, `Indonesia`: `buttayothee2026sustainability`, `sessomboon2025multi`, `sessomboon2024pickup`, `sriwana2022design`) focuses heavily on backhauling and 3PL rentals (`3PL/backhaul`) but completely omits biosecurity and C&D despite high endemic ASF incidence (`gebhardt2021sampling` / *tbed.14335* in Vietnam).

---

## 2.4 Deep Synthesis of the 13 Core Animal & Fish Feed Routing Studies (`Core_Feed_VRP`)

| `citekey` | Year | Case Region | Variant | Axis `(D,N,O,U)` | `V_small` | `D1` Order | `C&D` Wash | Solution Engine | Reported Saving / Highlight |
| :--- | ---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `buttayothee2026sustainability` | 2026 | Thailand | MD-MP-VRP-SB + 3PL Outsourcing | `(D0,N2,O0,U0)` | no | no | no | Hybrid PSO + Cheetah Optimizer (PSO-CO) | -22.64% logistics spend; 98.66% near-optimal |
| `bjelland2025maritime` | 2025 | Norway | Maritime Inventory Routing (MIRP) | `(D0,N2,O0,U0)` | no (sea farms) | no | no | Memetic Algorithm + LP quantity matheuristic | Outperforms MIP on real Norwegian instances |
| `sessomboon2025multi` | 2025 | Thailand | MD-MP-VRP-SB + Precedence + Split | `(D0,N2,O0,U0)` | no | no | no | Extended Adaptive Grey Wolf Optimizer (EAGWO) | -38.1% over current practice; 97.6% toward opt |
| `sessomboon2024pickup` | 2024 | Thailand | Hybrid-Mission PDVRP + 3PL Rental | `(D0,N1,O0,U0)` | no | no | no | None (exact MILP on experimental SME data) | Up to -18.5% vs current practice |
| `celikdin2023fleet` | 2023 | Turkey | FSMVRP + Multi-Day Production Leveling | `(D0,N1,O0,U0)` | no | no | no | Adapted ALNS (vs SA, GA) | +1.39% ALNS / +0.81% GA / +0.45% SA multi-day gain |
| `brekke2022fish` | 2022 | Norway | Production-Routing (FFPRP) + TW | `(D0,N2,O0,U0)` | no (sea vessels) | no | no | Decomposition-based ALNS | Near-optimal on small; outperforms MIP on large |
| `raba2022digital` | 2022 | Spain / UK / Sweden | MD-MCVRP + Static Biosecurity Tiers | `(D1,N2,O0,U0)` | yes (farm road bans) | yes (ascending D1 tier) | no | Biased-Randomized Multi-Start 2-Stage Savings | Real-world KPI improvement across ~325 bins |
| `sriwana2022design` | 2022 | Indonesia | CVRP | `(D0,N1,O0,U0)` | no | no | no | Nearest Neighbor + Simulated Annealing (SA) | -40.04% mileage, -75% time, -49.85% cost |
| `tordecilla2021agile` | 2021 | Spain / Colombia | Rich MCVRP + Visit Priority + Road Bans | `(D1,N1,O0,U0)` | yes (large trucks banned) | yes (farm visit priorities D1) | no | Agile Reactive Biased-Randomized Savings | Outperforms real supply chain cost & distance |
| `raba2020reactive` | 2020 | Spain | Multi-Period Stochastic Silo IRP | `(D0,N1,O0,U1)` | no | no | no | Reactive Biased-Randomized Simheuristic | Outperforms non-reactive static IRP policies |
| `guitian2019routing` | 2019 | Spain | MC-VRPTW + Farm Truck-Access Bans | `(D0,N1,O0,U0)` | yes (restricted farm access) | no | no | Insertion Heuristic + Simulated Annealing | Validated with GUI on cooperative & simulated data |
| `amiama2018spatial` | 2018 | Spain | DSS + Demand Forecast + Route Management | `(D0,N1,O0,U0)` | no | no | no | Spatial DSS + interactive route planner | Savings driven mainly by order leveling |
| `branda2017downstream` | 2017 | Norway | MD-VRPTW + Multi-Use + Inter-Depot | `(D0,N2,O0,U0)` | no (sea vessels) | no | no | Rolling-horizon heuristics & metaheuristics | -30% distance; 60% -> 95% vessel fill-rate |

**Core Feed VRP Aggregate Takeaways (`n = 13`):** `11/13` (`84.6%`) omit biosecurity completely (`D0`); only `2/13` (`raba2022digital`, `tordecilla2021agile`) enforce static visit ordering (`D1`); **`0/13`** model `D3` vehicle contamination carryover (`rho` + imperfect C&D); **`0/13`** model C&D wash stations (`cd_wash = yes`); **`13/13` (`100%`)** optimize purely economic objectives (`O0`); and **`3/13`** model rural road-width truck restrictions (`road_access_vsmall`).

---

## 2.5 Empirical 4-Axis Research Gap Map Across All Primary Studies (`n = 83`: `65` OR + `18` Vet-Epi)

![4-Axis Community Research Gap Heatmap](../figures/fig3_four_axis_gap_heatmap.png)

- **OR Baseline Distribution (`n = 65`):** `D0 = 45`, `D1–D2 = 19`, `D3 = 0`, `D4 = 1` (`gamchi2020novel` SIR vaccine VRP); Min-Max bottleneck risk `O2 = 5` (`gholamian2021hybridization`, `talarico2015kdissimilar`, `wang2017biobjective`, `wang2023routing`, `zhang2018biobjective`; **`1`** pair `O2` with `U2a` fuzzy modeling in `N5` (`gholamian2021hybridization`), while **`0`** pair `O1–O3` with `D3–D4`).
- **Five Community-Wide Open Research Gaps Below the `D2 | D3` Epidemiological Frontier:**
  1. **`GAP 1` (`D3/D4 × N4` — Endogenous C&D Location-Routing):** **`0`** studies across all `83` primary papers.
  2. **`GAP 2` (`D3 × Exact / Branch-and-Price`):** **`0`** studies across all `83` primary papers (the sole `D4` exact paper is `gamchi2020novel`, a non-C&D vaccine SIR-VRP).
  3. **`GAP 3` (`D3/D4 × N5` — Two-Echelon Transfer Hubs & Multi-Period 24–72h Downtime):** **`0`** studies across all `83` primary papers.
  4. **`GAP 4*` (`D3/D4 × U1` — Spatially Correlated Stochastic OR Optimization):** **`0`** OR optimization studies (versus `8` Vet-Epi Monte Carlo simulations).
  5. **`GAP 5` (`D3/D4 × U2a–U2c` — Epistemic Fuzzy / Neutrosophic Biosecurity Routing):** **`0`** studies across all `83` primary papers (`U2b` conservative $\alpha$-cut + ex-post audit = `0/83` overall, and **`0`** in `D3 × O2 × U2`).

---

## 2.6 Reproducibility Files

- Temporal CSV: [`data/bibliometrics/table_temporal_trends.csv`](../data/bibliometrics/table_temporal_trends.csv)
- Community Silo CSV: [`data/bibliometrics/table_venue_community_divide.csv`](../data/bibliometrics/table_venue_community_divide.csv)
- Geography CSV: [`data/bibliometrics/table_geography_commodity.csv`](../data/bibliometrics/table_geography_commodity.csv)
- Joint 4-Axis Contingency CSV: [`data/bibliometrics/table_four_axis_joint_matrix.csv`](../data/bibliometrics/table_four_axis_joint_matrix.csv)
