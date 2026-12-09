# Unified 4-Axis Mathematical Taxonomy Schema

Every included study in [`coding_matrix_template.csv`](coding_matrix_template.csv) is classified across **four orthogonal mathematical axes** plus operational and algorithmic descriptors.

---

## Axis 1 — Contamination & Transmission Dynamics (`axis1_dynamics`)

| Code | Label | Mathematical Structure | Typical Representative |
| :---: | :--- | :--- | :--- |
| `D0` | **None (Cost/Logistics Only)** | No pathogen, infection, or biosecurity state variable. | Sessomboon et al. (2025); Buttayothee et al. (2026) |
| `D1` | **Static Visit-Order Rule** | Precedence/tier constraint $g_i \le g_j$ (clean before dirty); no quantitative risk score. | Raba et al. (2022) |
| `D2` | **Memoryless Static Arc Risk** | Pairwise arc exposure $R_{ij}$ or load-dependent incident risk $I_{ij}(L)$; resets/independent across consecutive visits. | Wang et al. (2023); Foroutan et al. (2025) |
| `D3` | **Discrete Contamination State** | Binary/categorical truck status (clean vs. dirty) reset completely (`100%`) at a wash station or depot. | Classical biosecure livestock heuristics |
| `D4` | **Continuous Path-Dependent Carryover + Imperfect C&D** | Continuous load $\rho \in [0,1]$, accumulation $\rho \oplus s$, transit decay $e^{-\lambda d}$, imperfect wash $\delta_h \rho$ ($\delta_h > 0$), hard dirty-depot barrier $z$. | Galvis et al. (2024, 2025) *(sim)*; `BA-VRP` / `BA-LRP` *(exact opt)* |

---

## Axis 2 — Network & Facility Architecture (`axis2_architecture`)

| Code | Label | Structural Decision Variables |
| :---: | :--- | :--- |
| `N1` | **Single-Depot VRP / MCVRP** | Route variables $x_{ij}^k$ (or $x_r$); no intermediate wash/disposal stations. |
| `N2` | **Multi-Depot / Multi-Period VRP / IRP** | Multiple feed mills ($|D| \ge 1$) and/or multi-day inventory balance; no C&D facilities. |
| `N3` | **Fixed-Station Facility-Assisted VRP** | Exogenous active wash stations / disposal centers ($y_w = \bar{y}$ fixed, capacity `ws_cap`). |
| `N4` | **Endogenous Location-Routing Problem (LRP)** | Joint binary facility opening ($y_w \in \{0,1\}$, fixed cost $f_w y_w$) + routing ($x_r \le y_w$). |
| `N5` | **Two-Echelon / Closed-Loop Multi-Echelon Network** | Forward + reverse flows across transfer stations, hubs, and treatment/processing plants. |

---

## Axis 3 — Risk Functional & Multi-Objective Structure (`axis3_risk_obj`)

| Code | Label | Mathematical Form | Behavior Under Catastrophic Tail Events |
| :---: | :--- | :--- | :--- |
| `O0` | **Single-Objective Economic / Green** | $\min Z_{\text{cost}}$ (or $+\,\text{CO}_2$ / distance). | Ignores disease-transmission tail risk. |
| `O1` | **Additive Risk (`Min–Sum`)** | $\min \sum_{(i,j)} R_{ij} x_{ij}$. | Vulnerable to masking a single catastrophic arc via many low-risk legs. |
| `O2` | **Catastrophe-Avoiding Bottleneck (`Min–Max`)** | $\min \Omega = \max_{(i,j): x_{ij}=1} R_{ij}(\rho_i)$. | Directly bounds the worst single-arc incursion risk. |
| `O3` | **Tail Risk (`CVaR` / Chance-Constrained)** | $\min \text{CVaR}_\beta(R)$ or $\Pr(R \le \varepsilon) \ge 1-\alpha$. | Bounds tail distribution when probability laws exist. |
| `O4` | **Joint Survival / Outbreak Probability** | $\min \bigl(1 - \prod_{e \in P}(1 - p_e)\bigr)$ or ABM infection count. | Epidemiologically exact under independent-event assumptions; non-linear in MIP. |

---

## Axis 4 — Uncertainty & Defuzzification Paradigm (`axis4_uncertainty`)

| Code | Label | Mechanism |
| :---: | :--- | :--- |
| `U0` | **Deterministic** | Crisp point parameters; no epistemic or aleatoric uncertainty layer. |
| `U1` | **Stochastic / Scenario-Based / Robust** | Known probability distributions, Monte Carlo scenarios, or uncertainty sets. |
| `U2` | **Fuzzy / Neutrosophic — Average Pre-Defuzzification** | Type-1 TFN or TNHFN collapsed before optimization via expected/PERT/average ranking (non-conservative). |
| `U3` | **Fuzzy / Neutrosophic — Conservative $\alpha$-Cut + Ex-Post Audit** | SVNS/TFN mapped via conservative right $\alpha$-cut ($U_\alpha = z^R - \alpha(z^R - z^M)$) with ex-post $[\Omega_L, \Omega_M, \Omega_R]$ interval auditing. |
| `U4` | **In-Solver Fuzzy / Post-Defuzzification** | Fuzzy arithmetic / credibility / fuzzy Pareto dominance retained inside search (metaheuristic) with final ranking after optimization. |
