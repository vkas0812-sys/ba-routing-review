# Section 5: Algorithmic Synthesis — Exact Solvers, Column Generation, and Pareto Frameworks

## 5.1 Solver Landscape Across the 65 OR Optimization Studies

While Sections 3 and 4 established *what* constraints and uncertainty mappings make biosecurity-aware routing mathematically valid, an equally decisive hurdle governs *how* those formulations can be solved. Across the `65` primary operations research studies (`13` `Core_Feed_VRP` + `25` `Livestock_Collection_VRP` + `27` `CrossDomain_Risk_Benchmark`), **Table 5.1** classifies solver paradigms (`exact_or_approx` and algorithmic families parsed verbatim from `taxonomy/wave2_coded_studies.csv`).

### Table 5.1 Distribution of Solution Paradigms Across Primary OR Optimization Studies (`n = 65`)

| Solver Classification | `Core_Feed_VRP` (`13`) | `Livestock_Collection_VRP` (`25`) | `CrossDomain_Risk_Benchmark` (`27`) | Total OR (`65`) | Share (`%`) | Characteristic Algorithmic Mechanisms |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`exact` (Guaranteed Global / Exact Pareto)** | 1 | 9 | 9 | **19** | 29.2% | Compact MILP (`sessomboon2024pickup`, `yldrm2026heterogeneous`, `louati2021mixed`), Branch-and-Price (`oppen2010exact`, `hassanpour2023infectious`), $\varepsilon$-constraint / AUGMECON (`rowley2025homehealthcare`, `govindan2022green`) |
| **`both` (Exact Small + Matheuristic/Metaheuristic Large)** | 2 | 3 | 9 | **14** | 21.5% | Exact $\varepsilon$-constraint MIP benchmark (`n <= 55`) paired with NSGA-II, split heuristics, ALNS, or ILS (`wang2023routing`, `wang2017biobjective`, `zhang2023routing`, `feyzli2025sustainable`, `brekke2022fish`) |
| **`approx` (Heuristic / Metaheuristic Only)** | 10 | 12 | 6 | **28** | 43.1% | Biased-Randomized Savings (`raba2022digital`, `tordecilla2021agile`, `raba2020reactive`), ALNS/VNS (`celikdin2023fleet`, `gheisariha2023scheduling`), DE/PSO/GWO (`buttayothee2026sustainability`, `sessomboon2025multi`), TOPSIS/GP (`ghosh2023closed`) |
| **`unspecified_in_abstract` (Unverified Engine)** | 0 | 1 | 3 | **4** | 6.2% | Mathematical optimization framework (`dorcheh2023greenhouse`, `cui2025hazardous`, `hassanpour2021timedependent`, `liu2017routing`) without explicit solver label |

Three operational patterns stand out from **Table 5.1**:
1. **Core Feed Routing Relies Heavily on Metaheuristics (`10/13 = 76.9%` `approx`-only):** Because industrial feed-mill instances span `25–325` farm silos, multi-compartment bins, and heterogenous road limits (`raba2022digital`, `guitian2019routing`), only `1/13` solves exclusively with exact MILP (`sessomboon2024pickup`) and `2/13` couple MIP baselines with ALNS or Memetic matheuristics (`brekke2022fish`, `bjelland2025maritime`). **Zero** `Core_Feed_VRP` studies deploy Column Generation or Branch-and-Price (`0/13`).
2. **Exact Column Generation Remains Scarce Across All Livestock & Cross-Domain Streams (`2/65 = 3.1%`):** Only `oppen2010exact` (exact Column Generation for livestock collection) and `hassanpour2023infectious` (Branch-and-Price for infectious-waste LRPTW) implement Dantzig–Wolfe route decomposition (`desrochers1992`).
3. **Exact Multi-Objective Exploration Concentrates Inside Cross-Domain Risk (`18/27` use `exact` or `both`):** Among the `17` studies deploying $\varepsilon$-constraint (`13`) or AUGMECON variants (`4`, following `mavrotas2009effective`), almost all originate in hazardous-material or medical-waste routing (`wang2023routing`, `wang2017biobjective`, `zhang2018biobjective`, `govindan2022green`, `luo2022collaborative`, `gamchi2020novel`, `sun2020fuzzy`). Meanwhile, **NSGA-II** (`4`), **Differential Evolution** (`3`), **Simulated Annealing** (`3`), **Biased-Randomized Savings** (`3`), and **ALNS** (`3`) dominate large-scale non-exact scaling.

---

## 5.2 Why Compact Arc-Based MILPs Collapse Under Imperfect C&D (`D3`) and Repeatable Washes

For standard memoryless routing (`D0`) or additive distance hazards (`D2`), compact arc-flow Mixed-Integer Linear Programs (`x_{ij}^k \in \{0,1\}`) remain attractive because flow conservation is local to each arc `(i, j)`. Under **Pitfalls 1–4**, however, compact MILPs suffer three fatal computational pathologies once continuous vehicle contamination memory (`D3`), imperfect C&D attenuation (`0 < \delta_w < 1`), and Min-Max bottleneck risk (`O2`) interact:

1. **Bilinear McCormick Relaxation Collapse:** Tracking continuous state propagation $\rho_j \ge 1 - (1 - \rho_i)(1 - s_j) - M(1 - x_{ij}^k)$ alongside post-wash attenuation $\rho_j \ge \delta_w \rho_i - M(1 - x_{ij}^k)$ requires Big-$M$ linearization on every arc across multiple wash cycles (`w \in \mathcal{W}`). As shown in companion benchmark analysis (`ba_vrp_target`, Pitfall 4), repeated visits to wash node $w$ mandate either $K$-copy vertex expansion (`w^{(1)}, \dots, w^{(M_{\max})}`) or time-indexed layers, swelling the Big-$M$ formulation so severely that linear programming (LP) lower bounds collapse toward trivial zero-risk relaxations.
2. **Continuous $\theta$ Distortion in Branch-and-Bound:** Under Min-Max bottleneck risk (`O2`: $\min \theta$ subject to $\nu_j \rho_j \le \theta$), every arc branching decision barely alters LP relaxation values because fractional flow spreads contamination load evenly across parallel routes, starving strong cutting-plane separation (`miller1960integer`).
3. **Exponentially Stronger Lower Bounds via Set-Partitioning (`RMP` + `ESPPRC`):** Reformulating the problem into a route-based **Set-Partitioning Master Problem (RMP)**—where each feasible column $r \in \mathcal{R}$ already carries its exact, recursively evaluated **path-dependent bottleneck risk $\Omega(r) = \max_{j \in V(r)} \nu_j \rho_j(r)$**—eliminates **100%** of Big-$M$ contamination linearization constraints from the master problem! Inside a Route-Copy / Set-Partitioning paradigm (`desrochers1992`, `oppen2010exact`, `hassanpour2023infectious`), **Proposition 1 (`Pitfall 1`)**, **Proposition 2 (`Pitfall 2`)**, and **Proposition 4 (`Pitfall 4`)** are enforced **exact and nonlinear inside the column generator (or pricing subproblem)** without introducing a single bilinear variable into the master LP.

---

## 5.3 Decomposition Strategies: Set-Partitioning, ESPPRC Pricing, Subset-Row Cuts, and TC-Exact Dominance

To operationalize route-based exact optimization for `D3 × N3/N4 × O2 × U2b`, four algorithmic building blocks emerge directly from the synthesis of Cross-Domain B&P and recent biosecurity-routing engineering (**Table 5.2** and the architectural synthesis chart below):

![OR Solver Distribution, Big-M-Free Column Generation, and Non-Convex Pareto Frontier](../figures/fig6_algorithmic_bp_pareto.png)

### Table 5.2 Comparative Architectural Blueprint: Compact MILP vs. Route-Based Column Generation Under `D3` Contamination Memory

| Algorithmic Dimension | Compact Arc-Flow MILP (`O2 + D3`) | Exhaustive Profile / `A2-Profile` + `TC-Exact` (`ba_vrp_target`) | Route-Based Column Generation + `SR(S)` (`A2-CG-SR` / `ba_lrp_target`) |
| :--- | :--- | :--- | :--- |
| **Contamination State Handling** | Big-$M$ arc linearization + multi-copy wash nodes; weak LP relaxation | Pre-computed or pruned exact elementary routes with `rho` & exact `delta_w` wash insertion | Evaluated recursively along labels inside pricing **ESPPRC**; zero Big-$M$ in RMP |
| **Bottleneck Objective (`O2`)** | Coupled continuous epigraph variable $\theta$; poor dual feedback (`A1`) | Exact route peak $\Omega(r)$ sorted directly across Pareto caps (`\Omega_r <= \varepsilon`) | Linearized at RMP level via route admissibility filter $\Omega_r \le \varepsilon$ |
| **Road-Access Tiers (`V_small`)** | Fleet-indexed binary flow constraints per vehicle type | Exact vehicle-class resource pruning inside generator | Naturally partitioned per vehicle type $k \in \mathcal{K}$ (`V_small` vs. `V_large`) |
| **Valid Cuts / Tightening** | Standard MTZ (`Pitfall 4` bug unless replicated) or subtour DFJ | **Time-Constraint Exact (`TC-Exact`)** label & budget pruning | **Subset-Row (`SR(S)`) cuts** (`jepsen2008subset`, $S \subseteq \mathcal{F}, |S|=3$) handling non-robust duals inside labeling |
| **Reference Anchors** | `wang2023routing` (`A1`, Solomon $n \le 55$), `yldrm2026heterogeneous` | `ba_vrp_target` (`A2-Profile` + `A2-Beam-VRP`, `XSH-n20-k4`) | `desrochers1992`, `oppen2010exact`, `jepsen2008subset`, `hassanpour2023infectious`, `ba_lrp_target` (`A2-CG-SR` + `A2-CG-Beam`) |

Three technical subtleties determine whether Branch-and-Price and exact $\varepsilon$-constraint remain sound when deployed on biosecurity problems:

1. **Exact Label Dominance Under Monotone Contamination (`ESPPRC`):** Inside an Elementary Shortest Path Problem with Resource Constraints (`ESPPRC`), partial path $P_1$ dominates $P_2$ at node $j$ only if $P_1$ uses weakly less cost, time, compartment load, visited customer bitmask (elementarity), **and contamination state $\rho(P_1) \le \rho(P_2)$**. Crucially, **Proposition 2** proves why **Algebraic Sum** $\rho_{\text{dep}} = \rho_{\text{arr}} + s_j - \rho_{\text{arr}} s_j$ preserves dominance monotonicity ($\rho_1 \le \rho_2 \implies \rho_{\text{dep}}(P_1, j) \le \rho_{\text{dep}}(P_2, j)$) whenever clean farms have $s_j \ge 0$, whereas non-monotone resets break labeling correctness! Even stronger: **Time-Constraint Exact (`TC-Exact`)** dominance checks eliminate subpaths whose earliest arrival plus minimum return or wash-insertion detour violates horizon $T_{\max}$ or remaining compartment capacity—accelerating exact profile enumeration (`A2-Profile`) without sacrificing Pareto optimality.
2. **Subset-Row Cuts (`jepsen2008subset`) vs. Route Pricing:** Integer relaxation gaps in Set-Partitioning RMPs frequently stall on fractional triplets of co-visited high-risk farms. Adding rank-1 Chvátal–Gomory **Subset-Row (`SR`) cuts** on customer triplets $S \subset \mathcal{F}$ ($|S| = 3$, multiplier $1/2$):
   $$\sum_{r \in \mathcal{R}} \left\lfloor \frac{|V(r) \cap S|}{2} \right\rfloor \lambda_r \le 1 \qquad (5.1)$$
   dramatically tightens LP bounds, at the cost of tracking an extra binary parity counter for active cut $S$ inside the ESPPRC labeling state (`jepsen2008subset`).
3. **Standard (`A0`) & Weighted (`A1`) $\varepsilon$-Constraint vs. `A2-Profile` / `A2-CG-SR` Exact Pareto Generation:** Cross-domain benchmarks (`wang2023routing`, `wang2017biobjective`, `zhang2023routing`, `govindan2022green`, `feyzli2025sustainable`) explore the Cost–Risk Pareto frontier via $\varepsilon$-constraint sweeps minimizing total logistics + fixed wash/siting spend ($Z_1$) under a peak risk cap $Z_2 = \max_{v, j} R_{vj} \le \varepsilon$. Unlike weighted scalarizations ($w_1 Z_1 + w_2 Z_2$), which miss non-convex supported points common in discrete facility-siting and wash steps, exact $\varepsilon$-constraint sweeps avoid scalarization blindness—though naive standard $\varepsilon$-constraint (`A0`) can retain weakly dominated ties unless tightened via lexicographic AUGMECON (`mavrotas2009effective`, `govindan2022green`, `luo2022collaborative`), while `wang2023routing`'s weighted variant (`A1`) suffers $\theta$-scaling distortion. By filtering route columns on $\Omega_r \le \varepsilon$ inside exact **`A2-Profile`** (`ba_vrp_target`) and **`A2-CG-SR`** (`ba_lrp_target`), and scaling with beam-search (`A2-Beam-VRP`, `A2-CG-Beam`) or ALNS/NSGA-II (`brekke2022fish`, `celikdin2023fleet`) above $n > 50$, practitioners obtain certified small-scale Pareto frontiers alongside tractable industrial scaling.

---

## 5.4 Verification Horizon: Formal Machine-Checked Pitfalls

A recurring vulnerability across mathematical VRP surveys is the transcription of incompatible constraints across papers without machine verification. By embedding algebraic rational counterexamples inside automated verification suites (`verify_section3_4_theory.py`)—and pairing algebraic propositions (Propositions 4.1–4.4) with formal theorem-proving templates (e.g., Lean 4 proofs in companion `ba_vrp_target` / `ba_lrp_target`)—researchers can certify invariance properties ($\rho \in [0, 1]$ monotonicity, $\alpha$-cut antitone complementation, and time-indexed DAG acyclicity) before committing expensive solver implementations.

---

## 5.5 Empirical Instance-Scale Ceilings, Method-Family Evolution, and Polyhedral Pricing Mechanics

Auditing explicit dataset dimensions reported across the `83` primary studies exposes a sharp methodological ceiling alongside widespread reporting gaps (**Figure 24**):
- **Compact-MILP Exactness Ceiling vs. Heuristic & Simulation Scales:** Across `14` studies reporting unambiguous explicit node/farm/bin counts (`table_deep_instance_scales.csv`), pure exact OR formulations anchor around `2–19` nodes (`govindan2022green` `19`, `szmelterjarosz2021neutrosophic` `19`) and hybrid exact+metaheuristic frameworks hit compact-MILP timeouts near `20–55` vertices (`wang2023routing` testing Solomon `11–101` instances). Only metaheuristics and simheuristics scale directly to industrial feed networks (`bula2018biobjective` `<= 100`, `branda2017downstream` `300` fish farms / `3` depots, `raba2022digital` `~325` bins), while veterinary surveillance and agent-based simulations trace regional contact networks of `455` (`prezioso2024network`) to `6,363` swine farms (`galvis2024role`). Meanwhile, `57/83` primary studies (`17` exact, `13` hybrid, `23` approx, `4` unspecified) rely on anonymized case-study descriptions without machine-comparable vertex counts in their abstracts, underscoring the urgency of `OP7` open benchmarks.

![Empirical Instance Scale vs. Solver Regime Frontier and Reporting Transparency](../figures/fig24_instance_scale_vs_solver_ceiling.png)

Classifying all explicit solver mentions across the `65` primary OR optimization papers into eight algorithmic families (**Figure 25**) tracks methodological drift across eras and taxonomic axes:
- **Rise of Metaheuristics & `eps`-Constraint vs. Zero `D3` Coverage:** `Compact MILP / MIP / SOS` (`20` studies), `Exact eps-Constraint / AUGMECON` (`15`), and `Swarm / Physics` heuristics (`11`) lead overall adoption, followed by `Evolutionary Pareto` (`GA / NSGA-II` `9`), `Local / LNS` (`8`), `Simheuristic / Biased-Rand` (`6`), `Fuzzy / Neutrosophic GP` (`5`), and `Exact B&P / Column Gen.` (`2`: `oppen2010exact` in 2010 and `hassanpour2023infectious` in 2023). Cross-tabulating against Axes 1 and 3 confirms **`0` studies across all 8 solver families address `D3` contamination carryover**, leaving exact `B&P` entirely decoupled from both `D3` dynamics and `O2` Min–Max bottleneck frontiers (`0/2` at `O2`).

![Algorithmic Family Evolution Matrix Across Eras, Dynamics, and Objectives](../figures/fig25_algorithm_family_evolution_matrix.png)

Geometric and analytical inspection of Set-Partitioning pricing clarifies how **`A2-CG-SR`** breaks this compact-MILP bottleneck (**Figure 26**):
- **Polyhedral Separation of 3-Farm Cycles:** On any high-risk triplet $S = \{F_1, F_2, F_3\}$, fractional Set-Partitioning solutions assigning $\lambda_{\{F_1,F_2\}} = \lambda_{\{F_1,F_3\}} = \lambda_{\{F_2,F_3\}} = 0.5$ satisfy all farm-covering constraints (`0.5 + 0.5 = 1`) at total objective weight `1.5`. Equation `(5.1)`'s rank-1 Chvátal–Gomory `SR(S)` cut ($\sum_r \lfloor \frac{1}{2}|V(r) \cap S| \rfloor \lambda_r \le 1$) slices off this fractional apex cleanly while preserving every integer vertex. Inside ESPPRC label extension, stacking Proposition 2 monotone $\rho$-dominance, `O2` risk-cap fathoming ($\nu_j \rho^{\text{arr}}_j > \varepsilon$), and `TC-Exact` multi-compartment capacity-profile dominance prunes dominated non-elementary suffixes progressively harder as $\varepsilon$ tightens.

![Polyhedral Subset-Row Separation and Analytical ESPPRC Label Pruning](../figures/fig26_espprc_dominance_and_sr_polyhedral.png)
