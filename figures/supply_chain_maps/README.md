# Supply Chain Maps Archive (`SCM01`–`SCM20`)

This directory archives all **20 publication-grade Supply Chain Map figures** (`PDF` vector `pdf.fonttype=42` + `300 DPI` `PNG`) engineered for `ba-routing-review` and companion research deliverables (`BA-VRP`, `BA-LRP`, `2E-BA-LRP`, conference/defense slides).

---

## 1. Canonical Manuscript Figures (Promoted to `figures/`)

Three macro-scale Group D maps were selected for direct inclusion in the main review manuscript (`main.pdf` and all four journal-tailored samples: `COMPAG`, `AGSY`, `ITOR`, `CAIE`):

| Map ID | Canonical Manuscript Figure | Placement | Core Scientific Message |
| :--- | :--- | :--- | :--- |
| **`SCM19`** | `figures/fig28_macro_tonnage_leverage_sankey.{pdf,png}` | **Section 1.1** (`\label{fig:macro_sankey_leverage}`) | 1.00M ton/yr 5-stage Sankey flow vs. biosecurity leverage paradox: `8%` GGP/GP tonnage carries `68%` genetic loss exposure, while `30%` smallholder + return flow generates `82%` fomite shedding. |
| **`SCM18`** | `figures/fig29_multiscale_biosecurity_zoom.{pdf,png}` | **Section 3.2** (`\label{fig:multiscale_zoom}`) | Three-scale fractal architecture (`Macro 300 km -> Meso 40 km -> Micro 50 m`) linking port-to-mill sourcing (`N2`), district `2E-BA-LRP` siting (`N3/N4/N5`), and Line-of-Separation airlock mechanics. |
| **`SCM17`** | `figures/fig30_interprovincial_multimill_network.{pdf,png}` | **Section 6.1** (`\label{fig:interprovincial_network}`) | 3-province 40+-node GIS spatial network (`2` ports, `4` mills, `6` C&D bays, `4` 2E hubs, `2` vet checkpoints, `3` abattoirs, `34` tiered farms) decoupling Southern delta ASF hotspots from Northern GGP sanctuaries. |

---

## 2. Reserved Supply Chain Maps (17 Maps Kept for Reuse)

### Group A — Structural Concepts & Formal Pitfalls (`SCM01`–`SCM05`)
- `scm01_dual_flow_feed_pathogen.{pdf,png}` — Forward economic feed flow vs. reverse mechanical fomite counter-flow (`Paper 1 BA-VRP` Intro / defense slides).
- `scm02_genetic_pyramid_barriers.{pdf,png}` — Vertical breeding pyramid vulnerability asymmetry ($\nu \in \{5\dots 100\}$) & C&D valves $\delta_w$ (`Paper 1/2` motivation).
- `scm03_western_vs_sea_hybrid.{pdf,png}` — Western bulk-silo VRP vs. SEA/Vietnam hybrid 3F + smallholder rural lanes (`Paper 1/2` context).
- `scm04_five_echelon_n1_n5.{pdf,png}` — Visual comparison across all 5 facility/network architectures `N1–N5` (`Online Appendix` / tutorial slides).
- `scm05_pitfall_annotated_map.{pdf,png}` — Physical-route mapping of all 4 proved mathematical formulation pitfalls + 22 Lean 4 theorems (`Paper 1` theory summary).

### Group B — Advanced Dynamics, Perimeter & Governance (`SCM06`–`SCM10`)
- `scm06_multifleet_coupled_network.{pdf,png}` — Four-fleet cross-contamination junctions (`OP6`: Feed, Live-Hog, Rendering, 3PL Spot Backhaul).
- `scm07_spatiotemporal_drytime_irp.{pdf,png}` — Spatio-temporal 24–72 h TADD C&D dry-time quarantine vs. farm silo stockout dynamics (`OP5 BA-IRP`).
- `scm08_concentric_perimeter_hub.{pdf,png}` — Concentric biosecurity zoning + 2E bag cross-docking (`OP4`: GGP risk `-99.5%`, `69.1 -> 0.36`).
- `scm09_epistemic_uncertainty_map.{pdf,png}` — Swab-to-solver SVNS/TFN epistemic calibration (`OP3` & `U2b` Proposition 3 vs. `U2a`/`U2c`).
- `scm10_three_layer_governance.{pdf,png}` — Three-layer Physical, Financial-Contract & Digital-Twin architecture.

### Group C — Q1 Iconic Supply-Chain Archetypes (`SCM11`–`SCM15`)
- `scm11_iconic_end_to_end_sc.{pdf,png}` — Pure-vector iconic 6-echelon physical, pathogen & cyber telemetry map (*TRE / IJPE* style).
- `scm12_spatial_routing_corridor_map.{pdf,png}` — Spatial road-network comparison: `O0` Cost-Only vs. Exact `2E-BA-LRP` (*EJOR / COR* style).
- `scm13_circular_clsc_biosecurity.{pdf,png}` — Circular closed-loop biosecurity map with 4 decontamination intercept gates (*JCLP / IJPE* CLSC style).
- `scm14_scor_disruption_ripple_map.{pdf,png}` — SCOR 5-process flow, ASF disruption ripple cascade & proactive OR buffers (*IJPR / Omega* style).
- `scm15_cyber_physical_digital_twin_sc.{pdf,png}` — 3-column Cyber-Physical Digital Twin & Branch-and-Price Pareto dashboard (*COMPAG / CAIE* style).

### Group D — Macro-Scale Extensions (`SCM16`, `SCM20`)
- `scm16_macro_end_to_end_9tier_sc.{pdf,png}` — Full 9-tier global-to-fork mega livestock & feed supply chain architecture (`10,000 km` to farm gate).
- `scm20_multi_integrator_ecosystem_network.{pdf,png}` — National multi-integrator ecosystem (`3F Mega-Firms` vs. `Smallholders` vs. `Public Governance` across 4 shared-infrastructure bottlenecks).

---

## 3. Reproducible Generator Scripts

All maps are deterministically regenerated from `scripts/`:
- Group A & B (`SCM01`–`SCM10`): `/opt/homebrew/opt/python@3.14/bin/python3.14 scripts/build_10_supply_chain_maps.py`
- Group C (`SCM11`–`SCM15`): `/opt/homebrew/opt/python@3.14/bin/python3.14 scripts/build_group_c_iconic_maps.py`
- Group D (`SCM16`–`SCM20`): `/opt/homebrew/opt/python@3.14/bin/python3.14 scripts/build_group_d_macro_scale_maps.py`
