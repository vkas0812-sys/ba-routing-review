# Unified 4-Axis Mathematical Taxonomy Schema

Every primary study in [`wave2_coded_studies.csv`](wave2_coded_studies.csv) (`n_primary = 83`: `n_OR = 65` mathematical VRP/LRP models + `n_Vet = 18` quantitative veterinary transport/C&D studies; excluding `4` prior surrounding reviews) is classified across **four orthogonal mathematical axes** plus operational and algorithmic descriptors. Full formal notation and derivations appear in [`manuscript/section3_mathematical_taxonomy.md`](../manuscript/section3_mathematical_taxonomy.md).

---

## Axis 1 — Contamination & Transmission Dynamics (`axis1_dynamics`)

*Empirical Wave-2 distribution (`n_primary = 83`): `D0 = 50` (`45` OR / `5` Vet), `D1 = 2` (`2` OR / `0` Vet), `D2 = 18` (`17` OR / `1` Vet), `D3 = 6` (`0` OR / `6` Vet), `D4 = 7` (`1` OR / `6` Vet).*

| Code | Label | Mathematical Structure | Typical Representative |
| :---: | :--- | :--- | :--- |
| `D0` | **None (Cost / Green Logistics Only)** | No pathogen, infection, or biosecurity state variable (`50/83`). | `sessomboon2025multi`; `buttayothee2026sustainability` |
| `D1` | **Static Visit-Order Rule** | Ordinal precedence/tier constraint $g_i \le g_j$ (clean before dirty); no quantitative risk score (`2/83`). | `raba2022digital`; `tordecilla2021agile` |
| `D2` | **Memoryless Static / Time- or Load-Dependent Arc Risk** | Pairwise arc exposure $R_{ij}$ or load/time hazard $R_{ij}(q, t)$; independent of upstream visited farm states (`18/83`). | `wang2023routing`; `foroutan2025gis`; `zhang2018biobjective` |
| `D3` | **Path-Dependent Vehicle Carryover + Imperfect C&D** | Continuous truck contamination state $\rho \in [0,1]$, monotone accumulation $\rho \oplus s_j = s_j + (1-s_j)\rho_{\text{arr}}$, transit decay $e^{-\lambda d_{ij}}$, imperfect C&D wash $\rho_w = \delta_w \rho_{\text{arr}}$ ($\delta_w \in [0,1)$, where binary `100%` reset $\delta_w = 0$ is the degenerate limit), and hard dirty-depot blocking $z_k$ (`6/83`, all Vet-Epi; **`0/65` OR**). | `thakur2017modelling`; `sterchi2019pig`; `parker2025evaluation` *(empirical)*; `ba_vrp_target` / `ba_lrp_target` *(exact opt)* |
| `D4` | **Coupled Multi-Farm / Population Outbreak Dynamics** | Farm-level SEIR/SIR compartmental outbreak cascades or stochastic ABM transmission feedback across entire contact networks (`7/83`). | `galvis2024role`; `galvis2025mitigating`; `gamchi2020novel` |

---

## Axis 2 — Network & Facility Architecture (`axis2_architecture`)

*Empirical Wave-2 distribution (`n_primary = 83`): `N1 = 45` (`37` OR / `8` Vet), `N2 = 9` (`9` OR / `0` Vet), `N3 = 12` (`2` OR / `10` Vet), `N4 = 15` (`15` OR / `0` Vet), `N5 = 2` (`2` OR / `0` Vet).*

| Code | Label | Structural Decision Variables |
| :---: | :--- | :--- |
| `N1` | **Single-Depot VRP / MCVRP** | Route variables $x_{ijk}$ (or $x_r$); no intermediate wash, cross-dock, or disposal stations (`45/83`). |
| `N2` | **Multi-Depot / Multi-Period VRP / IRP** | Multiple feed mills ($\|D\| \ge 1$) and/or multi-day silo inventory balance; no intermediate biosecurity facilities (`9/83`). |
| `N3` | **Fixed-Station Facility-Assisted VRP** | Exogenous fixed wash stations, cross-docks, or disposal centers ($y_w = \bar{y}_w$, finite capacity $\kappa_w$, C&D slot cap) (`12/83`; only `2/65` OR, **`0` livestock/feed biosecurity C&D**). |
| `N4` | **Endogenous Location-Routing Problem (LRP)** | Joint binary facility siting ($y_w \in \{0,1\}$, fixed investment $f_w y_w$) + routing linking ($\sum_r b_{wr} \lambda_r \le \kappa_w y_w$) (`15/83`, all hazmat/waste/meat cold-storage). |
| `N5` | **Multi-Echelon Closed-Loop Reverse Network** | Integrated forward/reverse flows across collection, transfer, inspection, and disposal/remanufacturing plants (`2/83`). |

---

## Axis 3 — Risk Functional & Multi-Objective Structure (`axis3_risk_obj`)

*Empirical Wave-2 distribution (`n_primary = 83`): `O0 = 43` (`43` OR / `0` Vet), `O1 = 13` (`12` OR / `1` Vet), `O2 = 5` (`5` OR / `0` Vet), `O3 = 4` (`4` OR / `0` Vet), `O4 = 18` (`1` OR / `17` Vet).*

| Code | Label | Mathematical Form | Behavior Under Catastrophic Tail Events |
| :---: | :--- | :--- | :--- |
| `O0` | **Economic / Green Cost Only** | $\min Z_{\text{cost}}$ (transport, 3PL, production, holding, or $\text{CO}_2$) (`43/83`). | Completely ignores pathogen incursion tail risk (`13/13` `Core_Feed_VRP`). |
| `O1` | **Additive Risk (`Min–Sum`)** | $\min \sum_{(i,j)} R_{ij} x_{ij}$ (`13/83`). | Vulnerable to masking a single catastrophic incursion behind many low-risk legs (*Pitfall 1*). |
| `O2` | **Catastrophe-Avoiding Bottleneck (`Min–Max`)** | $\min \Omega = \max_{(i,j): x_{ij}=1} R_{ij}(\rho_i)$ (`5/83`: `talarico2015kdissimilar`, `wang2017biobjective`, `zhang2018biobjective`, `gholamian2021hybridization`, `wang2023routing`). | Directly bounds worst single-arc incursion risk and enables exact `O(1)` arc/label pruning inside ESPPRC pricing. |
| `O3` | **Tail Risk (`CVaR` / Risk Possibility)** | $\min \text{CVaR}_\beta(R)$ or tail-loss quantile (`4/83`). | Bounds upper quantile when probability laws are calibrated. |
| `O4` | **Joint Outbreak / Network Connectivity Metric** | $\min \bigl(1 - \prod_{e}(1 - p_e)\bigr)$, contact-network connectivity, or simulated infected farm count (`18/83`). | Epidemiologically expressive (`17/18` Vet); nonlinear across multi-farm dependencies in MIP. |

---

## Axis 4 — Uncertainty & Defuzzification Paradigm (`axis4_uncertainty`)

*Empirical Wave-2 distribution (`n_primary = 83`): `U0 = 59` (`50` OR / `9` Vet), `U1 = 16` (`7` OR / `9` Vet), `U2 = 8` (`8` OR / `0` Vet).*

| Code | Sub-Regime | Label & Mathematical Mechanism | Wave-2 Coverage |
| :---: | :---: | :--- | :--- |
| `U0` | — | **Deterministic:** Crisp point parameters without epistemic or aleatoric uncertainty layer. | `59/83` (`50` OR / `9` Vet) |
| `U1` | — | **Stochastic / Scenario / Robust:** Known probability distributions, Monte Carlo scenarios, or chance constraints. | `16/83` (`7` OR / `9` Vet) |
| `U2` | **`U2a`** | **Fuzzy / Neutrosophic — Average / Expected Pre-Defuzzification:** Type-1 TFN or TNHFN collapsed before optimization via expected/PERT/average weighted ranking (`sun2020fuzzy`, `gholamian2021hybridization`, `szmelterjarosz2021neutrosophic`, `ghosh2023closed`, `feyzli2025sustainable`). | `5/83` (`5` OR; non-conservative expected scores) |
| `U2` | **`U2b`** | **Fuzzy / Neutrosophic — Conservative Right $\alpha$-Cut + Ex-Post Audit:** SVNS $\langle T, I, F \rangle \to$ TFN mapped via conservative upper $\alpha$-cut $U_\alpha(\tilde{z}) = z^R - \alpha(z^R - z^M)$ on hazard & residual $\tilde{\delta}_w = 1 - \tilde{e}_w$, paired with ex-post $[\Omega_L, \Omega_M, \Omega_R]$ interval audit (**`BA-VRP` / `BA-LRP` target**). | **`0/83` prior studies** *(target gap)* |
| `U2` | **`U2c`** | **Fuzzy / Neutrosophic — In-Solver Fuzzy / Post-Defuzzification:** Fuzzy arithmetic, type-2 fuzzy controllers, or fuzzy Pareto dominance retained inside solver search (`bahri2018generic`, `zandieh2023comprehensive`, `jiang2026multimodal`). | `3/83` (`3` OR; heuristics/NSGA-II) |
