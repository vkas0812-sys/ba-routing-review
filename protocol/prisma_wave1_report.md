# Wave-1 PRISMA 2020 Screening & Preliminary 4-Axis Taxonomy Report

> **Baseline Harvest Timestamp (UTC):** `2026-12-09T04:01:34.762487+00:00`  
> **Scope:** Automated OpenAlex Streams `S1–S4` + BibTeX Seeds & Forward Snowballing (`S0_Seed_Snowball`)  
> **Evidence Discipline:** Seeded key anchors retain `verified_level = full_text` from `taxonomy/coding_matrix_template.csv`; all newly identified records are coded at `verified_level = abstract_only` with unstated sub-features marked `unspecified_in_abstract` pending Wave-2 full-text review.

---

## 1. PRISMA 2020 Wave-1 Flow Diagram

```mermaid
flowchart TD
    DB["Database Search OpenAlex S1-S4 (n = 171)"]
    S0["BibTeX Seeds 19 + Forward Snowball 35 (n = 54)"]
    RAW["Total Identified Records (n = 225)"]
    DUP["Duplicates Removed via DOI & Title (n = 18)"]
    SCR["Unique Records Screened Title/Abstract (n = 207)"]
    EXC["Excluded Total (n = 120)"]
    EC1["EC1 Biological / Clinical / On-Farm Only (n = 35)"]
    EC2["EC2 Qualitative / Macro / Software / Editorial (n = 27)"]
    EC3["EC3 Out-of-Scope Crop / Retail / Generic VRP (n = 46)"]
    EC4["EC4 Non-English / Missing DOI / Unverified (n = 12)"]
    INC["Wave-1 Included Corpus (n = 87)"]
    DB --> RAW
    S0 --> RAW
    RAW --> DUP
    DUP --> SCR
    SCR --> EXC
    EXC --> EC1
    EXC --> EC2
    EXC --> EC3
    EXC --> EC4
    SCR --> INC
```

---

## 2. Reconciled Identification & Screening Accounting

| PRISMA Stage | Metric | Count | Verification Identity |
| :--- | :--- | ---: | :--- |
| Database Queries (`S1–S4`) | `S1_Feed_VRP` raw | 25 | `type:article\|review`, 2005–2026 |
| Database Queries (`S1–S4`) | `S2_Livestock_Routing` raw | 75 | `type:article\|review`, 2005–2026 |
| Database Queries (`S1–S4`) | `S3_Vet_Epi_CD` raw | 42 | `type:article\|review`, 2010–2026 |
| Database Queries (`S1–S4`) | `S4_CrossDomain_Risk` raw | 29 | `type:article\|review`, 2015–2026 |
| **Subtotal Databases** | `db_raw` | **171** | Sum of `S1–S4` |
| Other Methods (`S0`) | Verified BibTeX seeds (`seed_references.bib`) | 19 | `fallbacks = 0` |
| Other Methods (`S0`) | Forward-citing snowball (`4` anchors, capped) | 35 | `--snowball-limit 35` |
| **Total Identified** | `total_raw` | **225** | `171 + 54` |
| Deduplication | `duplicates_removed` | **-18** | Normalized DOI + alphanumeric title |
| **Unique Screened** | `total_unique_screened` | **207** | Target window `150–250` satisfied |
| Excluded | `EC1` Bio/Nutritional/Clinical/On-farm only | 35 | Violates `IC2`/`IC3` |
| Excluded | `EC2` Macro Trade/Qualitative/Policy/SW/Editorial | 27 | Violates `IC1`/`IC3` |
| Excluded | `EC3` Crop/Retail Dairy/Generic non-biosecure VRP | 46 | Violates `IC2` scope |
| Excluded | `EC4` Non-English / Missing DOI / Archive Preprint | 12 | Violates `IC1`/`IC4` (`0` unverified DOIs included) |
| **Total Excluded** | `excluded_total` | **120** | `35 + 27 + 46 + 12` |
| **Wave-1 Included** | `included_total` | **87** | `207 - 120 = 87` |

**Accounting Identity Check:** `171 + 54 - 18 = 207 = 87 + 35 + 27 + 46 + 12` (exact balance verified).

---

## 3. Included Corpus Breakdown by Study Role & Evidence Level

| `study_role` | Description | Count | Share of Included |
| :--- | :--- | ---: | ---: |
| `Core_Feed_VRP` | Animal & aquaculture feed VRP / IRP / Production-Routing (Stream 1) | 13 | 14.9% |
| `Livestock_Collection_VRP` | Live-animal, poultry, vet-service & farm raw-milk collection VRP/LIRP (Stream 2) | 25 | 28.7% |
| `Vet_Epi_CD_Calib` | Quantitative veterinary transport-network risk, rerouting & C&D models (Stream 3) | 18 | 20.7% |
| `CrossDomain_Risk_Benchmark` | Hazmat / medical waste / epidemic VRP-LRP risk & fuzzy OR benchmarks (Stream 4) | 27 | 31.0% |
| `Prior_Review` | Prior surrounding systematic reviews & taxonomies | 4 | 4.6% |
| **Total Included** | Full Wave-1 synthesized corpus | **87** | **100.0%** |

- **Verification Depth:** `full_text = 4` (`raba2022digital`, `wang2023routing`, `ghosh2023closed`, `galvis2025mitigating`), `abstract_only = 83` (`21` of which had empty abstracts in OpenAlex and require Wave-2 PDF verification).

---

## 4. Preliminary 4-Axis Taxonomy & Research Gap Findings

Across the **83 primary studies** (`65` OR/Optimization models + `18` Quantitative Veterinary/C&D studies; excluding `4` Prior Reviews):

| Axis | Code Breakdown Across All Primary Studies (`n = 83`) | Code Breakdown Across OR Routing/LRP Subset (`n = 65`) |
| :--- | :--- | :--- |
| **Axis 1 (Contamination Dynamics)** | `D0`: 50, `D1`: 2, `D2`: 18, `D3`: 6, `D4`: 7 | `D0`: 45, `D1`: 2, `D2`: 17, `D4`: 1 |
| **Axis 2 (Network Architecture)** | `N1`: 44, `N2`: 9, `N3`: 12, `N4`: 14, `N5`: 2, `unspecified_in_abstract`: 2 | `N1`: 36, `N2`: 9, `N3`: 2, `N4`: 14, `N5`: 2, `unspecified_in_abstract`: 2 |
| **Axis 3 (Risk Objective)** | `O0`: 43, `O1`: 14, `O2`: 4, `O3`: 4, `O4`: 18 | `O0`: 43, `O1`: 13, `O2`: 4, `O3`: 4, `O4`: 1 |
| **Axis 4 (Uncertainty Paradigm)** | `U0`: 59, `U1`: 16, `U2`: 8 | `U0`: 50, `U1`: 7, `U2`: 8 |

### Structural Void Demonstrated by Wave-1 Coding
1. **Disconnection Between C&D Biology (`D3`/`D4`) and OR Routing (`S1`/`S2`/`S4`):** Within the `65` mathematical VRP/LRP optimization studies, **`0`** incorporate path-dependent residual contamination memory (`D3`: `rho` with imperfect C&D `delta_h > 0`) and **`0`** model explicit C&D wash-station stops (`cd_wash = yes`). All `13` studies capturing path contamination decay or C&D residuals come exclusively from veterinary epidemiology (`Vet_Epi_CD_Calib`).
2. **Empty Target Cell (`D3 × N1/N2/N3/N4 × O2 × U2`):** Across all `87` Wave-1 included studies, **`0`** studies simultaneously combine path-dependent residual contamination (`D3`), catastrophe-averse Min-Max peak route risk (`O2`), and Neutrosophic/Fuzzy epistemic modeling (`U2`).

---

## 5. Wave-2 Action Checklist (Before Manuscript Finalization)

1. **Multi-Database Triangulation (`protocol/prisma_protocol.md` §3.1–3.2):** Export native Scopus and Web of Science Core Collection CSV/BibTeX batches using the aligned `S1–S4` query strings and merge into `data/` before deduplication.
2. **Full-Text PDF Acquisition & Elevation (`83` pending studies):** Retrieve full-text PDFs—prioritizing the **21 included studies whose OpenAlex abstract field was empty**—and promote verified fields from `abstract_only` / `unspecified_in_abstract` to `verified_level = full_text`:
   - [1] `cui2025hazardous` (2025, `10.1016/j.cor.2025.107187`) — *A hazardous materials vehicle routing problem with time-dependent arc capacity*
   - [2] `martinez2025truck` (2025, `10.1016/j.prevetmed.2025.106539`) — *Truck cleaning and disinfection, and the risk of PRRSV dissemination in multi-site pig production systems in the United States: A network-epidemiological model approach*
   - [3] `sykes2025identifying` (2025, `10.1016/j.prevetmed.2025.106598`) — *Identifying control strategies to eliminate African swine fever from the United States swine industry in under 12 months*
   - [4] `galvis2024role` (2024, `10.1016/j.prevetmed.2024.106168`) — *The role of vehicle movement in swine disease dissemination: Novel method accounting for pathogen stability and vehicle cleaning effectiveness uncertainties*
   - [5] `dorcheh2023greenhouse` (2023, `10.1007/s41660-023-00339-6`) — *Greenhouse Gas Emissions Optimization for Distribution and Vehicle Routing Problem in a Poultry Meat Supply Chain in Two Phases: a Case Study in Iran*
   - [6] `hassanpour2023infectious` (2023, `10.1016/j.cie.2023.109066`) — *Infectious waste management during a pandemic: A stochastic location-routing problem with chance-constrained time windows*
   - [7] `sykes2022estimating` (2022, `10.1016/j.prevetmed.2023.105962`) — *Estimating the effectiveness of control actions on African swine fever transmission in commercial swine populations in the United States*
   - [8] `zandieh2022comprehensive` (2022, `10.1016/j.ejor.2022.06.007`) — *A comprehensive risk assessment view on interval type-2 fuzzy controller for a time-dependent HazMat routing problem*
   - [9] `gholamian2021hybridization` (2021, `10.1016/j.cie.2021.107282`) — *Hybridization of an interactive fuzzy methodology with a lexicographic min-max approach for optimizing a multi-period multi-product multi-echelon sustainable closed-loop supply chain network*
   - [10] `hassanpour2021timedependent` (2021, `10.1016/j.jclepro.2021.128951`) — *A time-dependent location-routing problem of hazardous material transportation with edge unavailability and time window*
   - [11] `gamchi2020novel` (2020, `10.1007/s00291-020-00609-6`) — *A novel vehicle routing problem for vaccine distribution using SIR epidemic model*
   - [12] `bahri2018generic` (2018, `10.1016/j.swevo.2018.02.002`) — *A generic fuzzy approach for multi-objective optimization under uncertainty*
   - [13] `bula2018biobjective` (2018, `10.1016/j.jclepro.2018.09.228`) — *Bi-objective vehicle routing problem for hazardous materials transportation*
   - [14] `sethanan2016differential` (2016, `10.1016/j.compag.2015.12.021`) — *Differential evolution algorithms for scheduling raw milk transportation*
   - [15] `dechampai2015differential` (2015, `10.1007/s10845-015-1055-3`) — *A differential evolution algorithm for the capacitated VRP with flexibility of mixing pickup and delivery services and the maximum duration of a route in poultry industry*
   - [16] `talarico2015kdissimilar` (2015, `10.1016/j.ejor.2015.01.019`) — *The k-dissimilar vehicle routing problem*
   - [17] `rodrguez2013new` (2013, `10.1007/s10479-013-1465-6`) — *New opportunities in operations research to improve pork supply chain efficiency*
   - [18] `oppen2009solving` (2009, `10.1016/j.cor.2009.09.014`) — *Solving a rich vehicle routing and inventory problem using column generation*
   - [19] `oppen2007tabu` (2007, `10.1016/j.cor.2007.02.021`) — *A tabu search approach for the livestock collection problem*
   - [20] `claassen2006application` (2006, `10.1016/j.ejor.2006.03.042`) — *An application of Special Ordered Sets to a periodic milk collection problem*
   - [21] `tarantilis2005flexible` (2005, `10.1016/j.ejor.2005.03.059`) — *A flexible adaptive memory-based algorithm for real-life transportation operations: Two case studies from dairy and construction sector*
3. **Dual Independent Reviewer Sign-Off:** Complete second-author calibration pass on borderline `Livestock_Collection_VRP` (dairy vs. live-animal biosecurity) and `CrossDomain_Risk_Benchmark` (`O1` vs. `O2` exact Min-Max) records.
4. **Formal Modeling Pitfalls Cross-Check:** Map each Wave-2 `full_text` Stream 1/4 formulation against the 4 Lean 4 structural pitfalls in [`pitfalls/formal_modeling_pitfalls.md`](../pitfalls/formal_modeling_pitfalls.md).
