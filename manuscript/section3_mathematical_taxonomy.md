# 3. Unified Four-Axis Mathematical Taxonomy

To bridge two disconnected literatures—Operations Research (OR) vehicle/location routing and veterinary transport epidemiology—we replace narrative grouping with a **unified four-axis mathematical taxonomy**. Every primary study in our Wave-2 corpus ($n_{\text{primary}} = 83$: $65$ OR/optimization formulations across Streams 1, 2, and 4 plus $18$ quantitative veterinary transport-risk and C&D models in Stream 3; excluding $4$ surrounding prior reviews) maps uniquely onto four orthogonal axes: **(1) Contamination & Transmission Dynamics (`D0–D4`)**, **(2) Network & Facility Architecture (`N1–N5`)**, **(3) Risk Functional & Multi-Objective Structure (`O0–O4`)**, and **(4) Uncertainty & Defuzzification Paradigm (`U0–U2`, stratified into `U2a/U2b/U2c`)**.

Section 3.0 establishes a common graph-theoretic and dual arc-flow/set-partitioning notation. Sections 3.1–3.4 formalize each axis, derive its key structural properties, and reconcile exact Wave-2 counts. Section 3.5 presents the complete 44-row Master Classification Table pairing 42 representative studies across Streams 1–4 with the target synthesis formulations `ba_vrp_target` and `ba_lrp_target`.

---

## 3.0 Unified Graph, Fleet, and Dual Decision Notation

Let $\mathcal{G} = (\mathcal{V}, \mathcal{A})$ denote a directed biosecure logistics network partitioned as $\mathcal{V} = \mathcal{D} \cup \mathcal{F} \cup \mathcal{W}$, where $\mathcal{D}$ is the set of feed mills, abattoirs, or collection depots, $\mathcal{F} = \{1, \dots, n\}$ is the set of livestock farms or waste generation sites, and $\mathcal{W}$ is the set of Cleaning & Disinfection (C&D) wash stations, transfer hubs, or disposal facilities. A heterogeneous vehicle fleet $k \in \mathcal{K}$ exhibits payload capacities $Q_k$, compartment partitions $c \in \mathcal{C}_k$ for segregating medicated vs. unmedicated feeds (`raba2022digital`, `guitian2019routing`, `tordecilla2021agile`), and rural road-access restrictions forbidding heavy trucks on narrow-lane farms $i \in \mathcal{F}_{\text{small}} \subset \mathcal{F}$ (i.e., `V_small`). Every farm $i \in \mathcal{F}$ has demand $q_i \ge 0$, service time window $[a_i, b_i]$, pathogen shedding propensity $s_i \in [0, 1]$, and downstream vulnerability weight $\nu_i \ge 0$ (measuring herd value, nucleus/GGP tier priority, or susceptible population size). Each arc $(i, j) \in \mathcal{A}$ carries distance $d_{ij} \ge 0$, travel duration $\tau_{ij} \ge 0$, and transport cost $c_{ijk}$.

Because compact arc-flow Mixed-Integer Linear Programs (MILPs) and Set-Partitioning / Elementary Shortest-Path Problem with Resource Constraints (ESPPRC) column-generation formulations dominate different branches of the corpus (`oppen2010exact`, `hassanpour2023infectious`, `ba_vrp_target`, `ba_lrp_target`), **Table 3.1** establishes a unified bi-formulation dictionary used throughout Sections 3–4.

### Table 3.1 — Unified Mathematical Notation Dictionary Across Streams 1–4

| Symbol | Domain / Type | Interpretation Across Taxonomic Models |
| :--- | :--- | :--- |
| $\mathcal{D}, \mathcal{F}, \mathcal{W}$ | Vertex sets | Depots/feed mills ($\mathcal{D}$), farms/waste nodes ($\mathcal{F}$), candidate or fixed C&D/transfer/disposal stations ($\mathcal{W}$). |
| $\mathcal{K}, \mathcal{F}_{\text{small}}$ | Fleet & access sets | Heterogeneous trucks $k \in \mathcal{K}$ with capacities $Q_k$; narrow-road smallholder subset $\mathcal{F}_{\text{small}} \subset \mathcal{F}$ barred to heavy vehicles. |
| $s_j \in [0,1],\; \nu_j \ge 0$ | Biosecurity node data | On-farm shedding/hazard infectivity level $s_j$ and downstream herd/tier vulnerability weight $\nu_j$. |
| $\rho^{\text{arr}}_{jk}, \rho^{\text{dep}}_{jk} \in [0,1]$ | Continuous state | Vehicle $k$ contamination load upon arrival at and departure from node $j$ (`D3` dynamics). |
| $\lambda \ge 0,\; \delta_w \in [0,1)$ | Decay & wash factors | En-route exponential pathogen attenuation rate $\lambda$ ($e^{-\lambda d_{ij}}$); post-C&D residual contamination fraction $\delta_w = 1 - e_w$ at station $w \in \mathcal{W}$ (degenerate complete reset: $\delta_w = 0$). |
| $x_{ijk} \in \{0,1\}$ | Arc-flow variable | Equals $1$ iff vehicle $k$ traverses arc $(i,j) \in \mathcal{A}$ (`N1–N5` compact MILP). |
| $y_w \in \{0,1\}$ (or $\bar{y}_w$) | Facility state | Fixed exogenous parameter $\bar{y}_w$ (`N3` VRP) vs. endogenous binary station opening variable $y_w$ with fixed cost $f_w$ and wash capacity $\kappa_w$ (`N4` LRP). |
| $u_{ik} \ge 0,\; t_{ik}$ | Scheduling state | MTZ cumulative load/sequence label $u_{ik}$ and service arrival timestamp $t_{ik} \in [a_i, b_i]$. |
| $r \in \mathcal{R},\; \lambda_r \in \{0,1\}$ | Route-column variable | Feasible elementary or wash-augmented route $r$ selected in Set-Partitioning / Branch-and-Price master problem, with farm cover $a_{ir} \in \{0,1\}$, wash visits $b_{wr} \in \mathbb{Z}_{\ge 0}$, cost $c_r$, and peak route risk $\Omega_r$. |
| $\Omega,\; \varepsilon$ | Risk objective & bound | System-wide catastrophe bottleneck $\Omega = \max_e R_e$ constrained by $\varepsilon$-constraint threshold $\Omega \le \varepsilon$ (`O2`). |
| $\tilde{z} = (z^L, z^M, z^R)$ | Epistemic TFN parameter | Triangular Fuzzy Number induced from Single-Valued Neutrosophic Set $\langle T, I, F \rangle$; $\alpha$-cut bounds $[L_\alpha(\tilde{z}), U_\alpha(\tilde{z})]$. |

---

## 3.1 Axis 1 — Contamination & Transmission Dynamics (`D0–D4`)

Axis 1 classifies how—if at all—a study models biological or chemical hazard state evolution along vehicle trajectories. Across the $83$ primary studies, **Figure 3 (`fig3_four_axis_gap_heatmap`)** in Section 2 shows a sharp dichotomy: $45/65$ OR studies sit at `D0`, $19/65$ sit at `D1–D2`, $1/65$ reaches `D4`, and **`0/65` OR studies formulate `D3`**. By contrast, $12/18$ veterinary epidemiology studies operate at `D3` ($6$) or `D4` ($6$).

### Tier `D0` — Pathogen-Agnostic Logistics (`50/83` primary: `45` OR, `5` Vet)
No pathogen state variable or infection penalty enters the optimization problem: routing minimizes travel cost, distance, fleet size, outsourcing expenditure, or $\text{CO}_2$ emissions (`sessomboon2025multi`, `buttayothee2026sustainability`, `brekke2022fish`, `bjelland2025maritime`). Notably, `11/13` core feed-routing studies and `8/8` representative Stream 2 livestock/dairy-collection benchmarks belong to `D0`. Even when `sethanan2016differential` models explicit truck/tank cleaning and sanitizing costs in multi-compartment raw milk collection, that cleaning ensures food-quality grade separation across tanks rather than attenuating infectious farm-to-farm pathogen carryover ($\delta_w \rho$), leaving infection dynamics absent (`D0`).

### Tier `D1` — Static Visit-Order Precedence (`2/83` primary: `2` OR, `0` Vet)
Tier `D1` enforces clean-before-dirty topological ordering using an exogenous farm health tier $g_i \in \{1, \dots, G\}$ (e.g., GGP nucleus $\prec$ multiplier $\prec$ commercial finisher):
$$g_i \le g_j \quad \forall (i, j) \in \mathcal{A}:\; x_{ijk} = 1.$$
Implemented exclusively by `tordecilla2021agile` and `raba2022digital` in Spanish/European swine feed cooperatives, `D1` prevents naive reverse ordering within a single unwashed route at zero extra continuous variables. However, `D1` is strictly binary-ordinal: it cannot trade off a short contaminated detour against a C&D wash stop (`cd_wash = no`), yields no quantitative risk measure $\Omega$, and becomes overly restrictive or infeasible when time windows $[a_i, b_i]$ conflict with ascending tier order.

### Tier `D2` — Memoryless Static, Distance-, Load-, or Time-Dependent Arc Risk (`18/83` primary: `17` OR, `1` Vet)
Common in hazardous materials (hazmat) and medical-waste VRPs (`wang2017biobjective`, `zhang2018biobjective`, `wang2023routing`, `feyzli2025sustainable`, `jiang2026multimodal`) and GIS road-exposure scoring (`foroutan2025gis`), tier `D2` evaluates exposure on each arc $(i,j)$ strictly as a local function of edge attributes, departure time $t_i$, or onboard payload $L_{ij}$:
$$R_{ij}^{\text{D2}} = p_{ij}(t_i) \cdot \psi(L_{ij}) \cdot \text{Pop}_{ij},$$
where $p_{ij}$ is an incident or aerosol dispersion rate and $\text{Pop}_{ij}$ is exposed population or roadside livestock density (`foroutan2025gis`). Crucially, $R_{ij}^{\text{D2}}$ satisfies **Markov independence across visited customers**: serving an infected farm $u$ before arc $(i,j)$ does *not* alter hazard $R_{ij}^{\text{D2}}$ unless an aggregate onboard medical-waste load variable increases linearly. Hence, `D2` cannot capture fomite hitchhiking on empty or returning feed trucks (`parker2025evaluation`, `gebhardt2021sampling`).

### Tier `D3` — Path-Dependent Vehicle Carryover & Imperfect C&D (`6/83` primary: **`0` OR**, `6` Vet)
Tier `D3` tracks cumulative vehicle surface contamination $\rho \in [0, 1]$ along an ordered vehicle sequence $r = (v_0, v_1, \dots, v_m, v_{m+1})$ with depot $v_0 = v_{m+1} \in \mathcal{D}$. After leaving node $i$ with departure load $\rho^{\text{dep}}_i$, pathogen decay during transit of distance $d_{ij}$ (or duration $\tau_{ij}$) yields arrival load:
$$\rho^{\text{arr}}_j = e^{-\lambda d_{ij}}\, \rho^{\text{dep}}_i, \qquad \lambda \ge 0. \tag{3.1}$$
*(Physically, viral inactivation on vehicle surfaces depends primarily on elapsed transit time $\tau_{ij}$, ambient temperature, and UV exposure; distance-based decay $e^{-\lambda d_{ij}}$ represents the standard constant-speed operational approximation.)*
Risk incurred at farm $j \in \mathcal{F}$ depends jointly on incoming vehicle load and farm vulnerability:
$$R_j\bigl(\rho^{\text{arr}}_j\bigr) = \nu_j\, \phi\bigl(\rho^{\text{arr}}_j\bigr), \quad \text{typically linear } R_j = \nu_j \rho^{\text{arr}}_j. \tag{3.2}$$
Upon servicing farm $j$ (with shedding intensity $s_j \in [0,1]$) or undergoing cleaning and disinfection at station $w \in \mathcal{W}$ (with residual contamination fraction $\delta_w = 1 - e_w \in [0,1)$), the departure load updates via a **hybrid algebraic-sum / multiplicative attenuation operator**:
$$\rho^{\text{dep}}_v = \begin{cases} \rho^{\text{arr}}_v \oplus s_v = s_v + (1 - s_v)\,\rho^{\text{arr}}_v, & v \in \mathcal{F} \text{ (farm visit)}, \\ \delta_v \, \rho^{\text{arr}}_v, & v \in \mathcal{W} \text{ (C\&D station visit)}. \end{cases} \tag{3.3}$$
At return to the home mill/depot $v_{m+1} \in \mathcal{D}$, biosecurity closure requires $\rho^{\text{arr}}_{v_{m+1}} \le z^{\max}$ (dirty-depot blocking $z_k = 1$ triggers mandatory end-of-shift or pre-mill C&D). Note that classical binary clean/dirty rules represent the degenerate limit $s_j \in \{0,1\}$, $\lambda = 0$, $\delta_w = 0$.

Equation (3.3) obeys four structural properties essential for algorithm design:
1. **Unit-Interval Invariance:** $\rho^{\text{arr}}_v, s_v \in [0,1] \implies \rho^{\text{dep}}_v \in [\max(\rho^{\text{arr}}_v, s_v), 1] \subseteq [0,1]$.
2. **Strict Monotonicity:** Partial derivatives $\partial \rho^{\text{dep}}_v / \partial \rho^{\text{arr}}_v = 1 - s_v \ge 0$ and $\partial \rho^{\text{dep}}_v / \partial s_v = 1 - \rho^{\text{arr}}_v \ge 0$ guarantee that visiting any farm never reduces contamination (*Pitfall 2*).
3. **Associativity of Pure Farm Chains:** Ignoring decay ($\lambda=0$), $(\rho \oplus s_1) \oplus s_2 = 1 - (1-\rho)(1-s_1)(1-s_2)$.
4. **Non-Commutativity Under Decay & C&D:** Because $\delta_w (s_i + (1-s_i)\rho) \neq s_i + (1-s_i)\delta_w \rho$ whenever $\delta_w < 1$ and $s_i > 0$, farm sequencing and C&D placement are strictly order-dependent.

Empirically, Stream 3 proves both that `D3` carryover governs real livestock outbreaks and that $\delta_w > 0$ holds in field practice: `thakur2017modelling` estimates a median $0.525$ end-of-day PRRSV truck contamination probability without washing and $>99\%$ reduction ($\delta_w < 0.01$) only when washing + disinfection + drying are combined; `sterchi2019pig` shows sequential truck contamination elevates Swiss pig-farm network connectivity far beyond animal movement logs; `gebhardt2021sampling` detects ASFV surface contamination directly on feed trucks and feed mills in Vietnam; `parker2025evaluation` samples $2{,}004$ swabs at $3$ North Carolina C&D sites confirming residual PEDV RNA after washing on feed and swine trucks; and `urbaniec2025disinfection` and `bolo2025decontamination` confirm nonzero post-disinfection bacterial persistence on trailers. Yet **`0/65` OR studies optimize routes under Equation (3.3)**.

### Tier `D4` — Coupled Multi-Farm / Population Outbreak Dynamics (`7/83` primary: `1` OR, `6` Vet)
Tier `D4` embeds vehicle contacts into multi-farm compartmental (SEIR/SIR) or stochastic agent-based epidemic simulators (`galvis2022modelling`, `sykes2022estimating`, `galvis2024role`, `martinez2025truck`, `galvis2025mitigating`, `sykes2025identifying`) or links a SIR ODE trajectory inside an exact VRP (`gamchi2020novel` for vaccine distribution). While `D4` captures multi-week epidemic wave emergence—proving feed trucks connect up to $2{,}151$ of $6{,}363$ farms (`galvis2024role`) and combining C&D with rerouting slashes contacts up to $100\%$ (`galvis2025mitigating`)—its non-convex stochastic feedback makes daily exact VRP/LRP optimization intractable without decoupling single-horizon vehicle risk (`D3`) from multi-period farm-state evolution (`D4`).

---

## 3.2 Axis 2 — Network & Facility Architecture (`N1–N5`)

Axis 2 captures depot multiplicity and intermediate facility decisions (`N1 = 45`, `N2 = 9`, `N3 = 12`, `N4 = 15`, `N5 = 2` across $n_{\text{primary}} = 83$). Formally, fixed-facility models (`N1–N3`) clamp facility statuses $y_w = \bar{y}_w$, whereas endogenous Location-Routing (`N4–N5`) optimizes $y_w \in \{0,1\}$ jointly with route variables $\lambda_r$ (or $x_{ijk}$).

- **`N1` — Single-Depot VRP / MCVRP (`45/83`: `37` OR, `8` Vet):** Vehicles originate and terminate at a single mill, abattoir, or hub (`guitian2019routing`, `tordecilla2021agile`, `oppen2010exact`, `foroutan2025gis`). Rich operational constraints appear here, notably compartment assignment $\sum_{p \in \mathcal{P}} q_{ipk} \le Q_{ck}$ (`gheisariha2023scheduling`) and narrow rural road bans $x_{ijk} = 0$ whenever $j \in \mathcal{F}_{\text{small}}$ and $k \notin \mathcal{K}_{\text{small}}$ (`guitian2019routing`).
- **`N2` — Multi-Depot / Multi-Period VRP & IRP (`9/83`: `9` OR, `0` Vet):** Multiple plants/depots ($|\mathcal{D}| \ge 2$) and/or multi-day farm-silo inventory conservation $I_{i,t} = I_{i,t-1} + \text{deliv}_{i,t} - d_{i,t} \ge I_i^{\min}$ (`raba2022digital`, `brekke2022fish`, `bjelland2025maritime`, `sessomboon2025multi`, `buttayothee2026sustainability`).
- **`N3` — Fixed-Station Facility-Assisted VRP (`12/83`: `2` OR, `10` Vet):** Exogenous intermediate facilities $\bar{y}_w = 1$ (fixed disposal centers in `wang2023routing`; factory cross-docks in `worasan2022multiproduct`; shared veterinary truck-wash stations in `thakur2017modelling`, `galvis2025mitigating`, `martinez2025truck`). In Set-Partitioning notation, shared C&D stations impose finite wash-bay capacity constraints across the fleet:
  $$\sum_{r \in \mathcal{R}} b_{wr}\, \lambda_r \le \kappa_w \bar{y}_w \qquad \forall w \in \mathcal{W}, \tag{3.4}$$
  where $b_{wr} \in \mathbb{Z}_{\ge 0}$ counts how many wash stops route $r$ executes at station $w$. Crucially, **zero livestock or animal-feed OR models** implement `N3` for biosecure washing (`0/13` `Core_Feed_VRP`).
- **`N4` — Endogenous Location-Routing (`15/83`: `15` OR, `0` Vet):** Jointly selects which stations/hubs $w \in \mathcal{W}$ to build or activate ($y_w \in \{0,1\}$, annualized capital cost $f_w y_w$) and routes vehicles through open facilities (`rahbari2021novel`, `hassanpour2023infectious`, `feyzli2025sustainable`, `jiang2026multimodal`). In `ba_lrp_target`, replacing $\bar{y}_w$ in (3.4) with binary $y_w$ yields an aggregate linking cut $\sum_{r \in \mathcal{R}} b_{wr} \lambda_r \le \kappa_w y_w$, whose LP relaxation suffers severe fractional weakness ($y_w^{\text{LP}} = b/\kappa_w \ll 1$) unless tightened by **disaggregated single-route/farm-station variable upper bounds** and **zero-state Subset-Row inequalities**.
- **`N5` — Multi-Echelon Closed-Loop Reverse Networks (`2/83`: `2` OR, `0` Vet):** Synchronizes forward product/supply distribution and reverse waste recovery/remanufacturing across $4$–$5$ facility layers (`gholamian2021hybridization`, `ghosh2023closed`), typically formulated as large-scale multi-objective MILPs without path-level biosecurity states.

![Geometric Network Echelons and Continuous D3 Trajectory](../figures/fig4_network_d3_trajectory.png)

Across physical planning horizons, these network echelons interlock cleanly across three spatial scales (`Macro 300 km -> Meso 40 km -> Micro 50 m`): national port-to-mill grain allocation (`N2`) sizes regional fleet demand, district-level `2E-BA-LRP` decisions (`N3/N4/N5`) place C&D wash stations ($y_w$) and split `V_large` vs. `V_small` routes under $O2$ risk caps, and farm-gate Line-of-Separation airlocks, external silo fill pipes, and isolated 4-compartment tankers govern operational $\delta_w$ and $\rho(t)$ at the meter scale.

![Three-Scale Nested Biosecurity Supply Chain Architecture](../figures/fig29_multiscale_biosecurity_zoom.png)

---

## 3.3 Axis 3 — Risk Functional & Multi-Objective Structure (`O0–O4`)

Axis 3 distinguishes how safety/risk competes with economic logistics cost $Z_{\text{cost}}$:

- **`O0` — Economic / Green Logistics Only (`43/83`: `43` OR, `0` Vet):** Minimizes transport, 3PL, production, inventory, or fuel-emission costs (`13/13` `Core_Feed_VRP` studies).
- **`O1` — Additive Exposure Sum (`13/83`: `12` OR, `1` Vet):** Minimizes total expected path exposure $Z_{\text{risk}}^{\text{sum}} = \sum_{r} \lambda_r \sum_{j \in r} R_j$ (`sun2020fuzzy`, `feyzli2025sustainable`, `foroutan2025gis`). Because one farm infection can force 100% herd culling, `O1` suffers catastrophic risk masking (*Pitfall 1*).
- **`O2` — Catastrophe-Avoiding Min–Max Bottleneck (`5/83`: `5` OR, `0` Vet):** Minimizes the peak exposure over every visited customer or route leg, solved via exact or heuristic $\varepsilon$-constraint frontiers:
  $$\min \;\Omega \quad \text{s.t.}\quad R_e\bigl(\rho^{\text{arr}}_e\bigr) \le \Omega \quad \forall e \in \bigcup_{r:\lambda_r=1} r. \tag{3.5}$$
  Verified solely in 5 Stream 4 benchmarks (`talarico2015kdissimilar`, `wang2017biobjective`, `zhang2018biobjective`, `gholamian2021hybridization`, `wang2023routing`), **`O2` has never been combined with `D3` path carryover**.
  *Theorem-level Algorithmic Synergy:* Under an $\varepsilon$-constraint scan $\Omega \le \varepsilon$, the bottleneck inequality (3.5) decouples route-by-route: a column $r \in \mathcal{R}$ satisfies global feasibility iff every node/arc inside $r$ has $R_j(\rho^{\text{arr}}_j) \le \varepsilon$ and return load $\rho^{\text{arr}}_{v_{m+1}} \le z^{\max}$. Consequently, `O2` adds **zero continuous risk rows to the Set-Partitioning Master LP** and reduces instead to **exact $O(1)$ label pruning inside ESPPRC dynamic programming**—avoiding both Big-M LP weakness and the $\theta$-scaling Pareto distortion common in weighted $\varepsilon$-constraint MILPs (`wang2023routing`).
- **`O3` — Tail-Risk Quantile / CVaR (`4/83`: `4` OR, `0` Vet):** Minimizes $\text{CVaR}_\beta(R)$ (`liu2017routing`, `liu2026timedependent`, `jiang2026multimodal`) or risk possibility (`jiang2020integrated`), capturing extreme-event severity when probability distributions are calibrated.
- **`O4` — Joint Outbreak Probability / Network Connectivity (`18/83`: `1` OR, `17` Vet):** Evaluates cumulative outbreak size, farm-pair reachability, or survival probability $1 - \prod_{e}(1 - p_e)$ across empirical or simulated contact graphs (`galvis2025mitigating`, `martinez2025truck`, `gamchi2020novel`).

---

## 3.4 Axis 4 — Uncertainty & Defuzzification Paradigms (`U0–U2`)

Axis 4 partitions studies into **Deterministic (`U0`: `59/83` [`50` OR, `9` Vet])**, **Stochastic / Scenario / Robust (`U1`: `16/83` [`7` OR, `9` Vet])**, and **Epistemic Fuzzy / Neutrosophic (`U2`: `8/83` [`8` OR, `0` Vet])**. Under emergent livestock epidemics or rural smallholder feed operations lacking dense historical probability laws, parameter elicitation from veterinary experts naturally yields **Single-Valued Neutrosophic Sets (SVNS)** $\langle T, I, F \rangle \in [0,1]^3$ capturing independent truth ($T$), indeterminacy ($I$), and falsity ($F$) memberships (`ghosh2023closed`, `szmelterjarosz2021neutrosophic`). Standard conversion collapses expert triples onto a Triangular Fuzzy Number (TFN) $\tilde{z} = (z^L, z^M, z^R)$ parameterized by upper/lower $\alpha$-cuts ($\alpha \in [0,1]$):
$$L_\alpha(\tilde{z}) = z^L + \alpha(z^M - z^L), \qquad U_\alpha(\tilde{z}) = z^R - \alpha(z^R - z^M). \tag{3.6}$$

Crucially, the $8$ `U2` studies split into three mathematically distinct uncertainty-handling regimes summarized in **Table 3.2**:

### Table 3.2 — Mathematical Sub-Regimes Within Fuzzy & Neutrosophic Optimization (`U2`, `n = 8`)

| Sub-Regime | Crispification Operator | Worst-Case Tail Protection | Wave-2 Representatives (`Count`) |
| :--- | :--- | :--- | :--- |
| **`U2a` (Expected / Average Pre-Defuzz)** | Collapses $\tilde{z}$ pre-solve via weighted expectation $E(\tilde{z}) = (z^L + 2z^M + z^R)/4$ or Jiménez $(z^L + 4z^M + z^R)/6$ (`jimenez2007linear`, `ghosh2023closed` Eq. 1). | **Non-conservative:** averages away optimistic/pessimistic tails; masks catastrophic upper modes under high indeterminacy $I$. | **`5/8`** (`sun2020fuzzy`, `gholamian2021hybridization`, `szmelterjarosz2021neutrosophic`, `ghosh2023closed`, `feyzli2025sustainable`) |
| **`U2b` (Conservative $\alpha$-Cut + Ex-Post Audit)** | Converts monotone-increasing biosecurity hazards ($s_j$, $d_{ij}$, and **residual** $\tilde{\delta}_w = 1 - \tilde{e}_w$) via upper $\alpha$-cut $U_\alpha(\tilde{z})$ prior to exact MILP/ESPPRC optimization, then audits Pareto routes ex post over $[L_0(\tilde{z}), z^M, U_0(\tilde{z})]$ yielding interval envelope $[\Omega_L, \Omega_M, \Omega_R]$. | **Conservative & exact-pricing compatible:** preserves deterministic/crisp reduced-cost labels per $\alpha$ while exposing epistemic uncertainty width $\Omega_R - \Omega_L$. | **`0/8` prior studies** *(Target: `ba_vrp_target`, `ba_lrp_target`)* |
| **`U2c` (In-Solver / Post-Defuzzification)** | Retains fuzzy arithmetic, type-2 fuzzy rules, or fuzzy Pareto dominance relations inside heuristic search (`lai1993possibilistic`, `liu2002expected`, `bahri2018generic`). | Heuristic dominance ranking only; incompatible with linear dual prices in exact Branch-and-Price (`N3/N4`). | **`3/8`** (`bahri2018generic`, `zandieh2023comprehensive`, `jiang2026multimodal`) |

---

## 3.5 Master Classification Table Across Streams 1–4 (`Table 3.3`)

**Table 3.3** compiles all $13$ `Core_Feed_VRP` studies alongside $29$ flagship Stream 2–4 benchmarks ($42$ Wave-2 verified studies) and the $2$ target companion formulations (`44` rows total, synchronized 1-to-1 with [`taxonomy/master_classification_table.csv`](../taxonomy/master_classification_table.csv)). Columns track Multi-Depot (`MD`), Heterogeneous Fleet (`HF`), Multi-Compartment (`MC`), Time Windows (`TW`), Narrow Road Access `V_small` (`VA`), C&D Wash (`CD`), Split Delivery (`SD`), and Exact vs. Approximate Solver (`E/A`).

### Table 3.3 — Master Cross-Stream Four-Axis & Feature Classification (`n = 44` Flagship + Target Rows)

| Stream | `citekey` | Year | Domain / Species | `(D, N, O, U)` | MD | HF | MC | TW | VA | CD | SD | E/A | Primary Solution Engine | Verif. |
| :--- | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| S1 Feed | `branda2017downstream` | 2017 | `Fish_Feed` | `(D0, N2, O0, U0)` | yes | yes | no | yes | no | no | no | approx | MILP + Heuristics & Metaheuristics | abs |
| S1 Feed | `amiama2018spatial` | 2018 | `Animal_Feed` | `(D0, N1, O0, U0)` | no | no | no | no | no | no | no | approx | Spatial DSS + routing heuristic | abs |
| S1 Feed | `guitian2019routing` | 2019 | `Animal_Feed` | `(D0, N1, O0, U0)` | no | yes | yes | yes | yes | no | no | approx | Mathematical programming + Insertion + SA | abs |
| S1 Feed | `raba2020reactive` | 2020 | `Animal_Feed` | `(D0, N1, O0, U1)` | no | no | no | no | no | no | no | approx | Reactive Biased-Randomized Simheuristic | abs |
| S1 Feed | `tordecilla2021agile` | 2021 | `Swine_Feed` | `(D1, N1, O0, U0)` | no | yes | yes | no | yes | no | no | approx | Agile reactive biased-randomized savings | abs |
| S1 Feed | `brekke2022fish` | 2022 | `Fish_Feed` | `(D0, N2, O0, U0)` | yes | yes | no | yes | no | no | no | both | Discrete-time MIP + Decomposition-ALNS | abs |
| S1 Feed | `raba2022digital` | 2022 | `Swine/Dairy_Feed` | `(D1, N2, O0, U0)` | yes | yes | yes | no | yes | no | no | approx | Biased-Randomized Multi-Start Savings | **full** |
| S1 Feed | `sriwana2022design` | 2022 | `Animal_Feed` | `(D0, N1, O0, U0)` | no | no | no | no | no | no | no | approx | Nearest Neighbor + Simulated Annealing | abs |
| S1 Feed | `celikdin2023fleet` | 2023 | `Animal_Feed` | `(D0, N1, O0, U0)` | no | yes | no | no | no | no | no | approx | Adapted ALNS vs SA vs GA | abs |
| S1 Feed | `sessomboon2024pickup` | 2024 | `Animal_Feed` | `(D0, N1, O0, U0)` | no | yes | no | no | no | no | no | exact | Mixed-Integer Linear Programming (MILP) | abs |
| S1 Feed | `bjelland2025maritime` | 2025 | `Fish_Feed` | `(D0, N2, O0, U0)` | yes | yes | yes | no | no | no | yes | both | Discrete-time MIP + Memetic + LP matheuristic | abs |
| S1 Feed | `sessomboon2025multi` | 2025 | `Animal_Feed` | `(D0, N2, O0, U0)` | yes | yes | no | no | no | no | yes | approx | Extended Adaptive Grey Wolf Optimizer | abs |
| S1 Feed | `buttayothee2026sustainability` | 2026 | `Animal_Feed` | `(D0, N2, O0, U0)` | yes | yes | no | no | no | no | yes | approx | MIP (small/med) + Hybrid PSO-Cheetah Opt. | abs |
| S2 Livestk | `gribkovskaia2006optimization` | 2006 | `Livestock_Meat` | `(D0, N1, O0, U0)` | no | yes | no | yes | unspec | no | no | exact | Mixed-Integer Linear Programming (MIP) | abs |
| S2 Livestk | `oppen2010exact` | 2010 | `Livestock_Swine_Meat` | `(D0, N1, O0, U0)` | no | yes | yes | yes | unspec | no | no | exact | Exact Column Generation | abs |
| S2 Livestk | `sethanan2016differential` | 2016 | `Dairy_Milk_Collection` | `(D0, N1, O0, U0)` | unspec | yes | yes | unspec | unspec | yes* | no | approx | 5 Modified DE (reincarnation & survival) | abs |
| S2 Livestk | `frisk2018route` | 2018 | `Cattle` | `(D0, N1, O0, U0)` | no | no | no | yes | unspec | no | no | exact | PDVRP mathematical optimization model | abs |
| S2 Livestk | `rahbari2021novel` | 2021 | `Red_Meat_Livestock` | `(D0, N4, O0, U0)` | yes | yes | no | no | unspec | no | no | exact | MILP (GAMS) | abs |
| S2 Livestk | `worasan2022multiproduct` | 2022 | `Poultry` | `(D0, N3, O0, U0)` | no | no | no | yes | unspec | no | no | approx | Hybrid Bat Algorithm + Disturbance Alg. | abs |
| S2 Livestk | `gheisariha2023scheduling` | 2023 | `Dairy_Milk_Collection` | `(D0, N1, O0, U0)` | no | yes | yes | yes | unspec | no | no | approx | Hybrid VNS + ALNS + blending heuristic | abs |
| S2 Livestk | `yldrm2026heterogeneous` | 2026 | `Livestock_Vet_Service` | `(D0, N1, O0, U0)` | unspec | yes | no | yes | unspec | no | no | exact | MILP (IBM ILOG CPLEX) | abs |
| S3 VetEpi | `thakur2017modelling` | 2017 | `Swine` | `(D3, N3, O4, U1)` | no | no | no | no | unspec | yes | no | approx | Bayesian stochastic risk model | abs |
| S3 VetEpi | `sterchi2019pig` | 2019 | `Swine` | `(D3, N1, O4, U0)` | no | no | no | yes | unspec | unspec | no | N/A | Temporal social network analysis | abs |
| S3 VetEpi | `gebhardt2021sampling` | 2021 | `Swine_Feed` | `(D3, N3, O4, U0)` | no | no | no | no | unspec | yes | no | N/A | Diagnostic rt-PCR field surveillance | abs |
| S3 VetEpi | `galvis2022modelling` | 2022 | `Swine` | `(D4, N1, O4, U1)` | no | yes | no | no | unspec | no | no | approx | Calibrated multi-pathway epi network | abs |
| S3 VetEpi | `galvis2024role` | 2024 | `Swine` | `(D4, N3, O4, U1)` | no | yes | no | no | unspec | yes | no | approx | GPS network + stochastic ASFV simulation | abs |
| S3 VetEpi | `foroutan2025gis` | 2025 | `Livestock` | `(D2, N1, O1, U0)` | no | no | no | no | unspec | no | no | exact | GIS shortest / Time-Based Risk path | abs |
| S3 VetEpi | `martinez2025truck` | 2025 | `Swine` | `(D4, N3, O4, U1)` | no | no | no | no | unspec | yes | no | approx | Monte Carlo contact-network simulation | abs |
| S3 VetEpi | `parker2025evaluation` | 2025 | `Swine` | `(D3, N3, O4, U1)` | no | yes | no | no | unspec | yes | no | N/A | Empirical RT-qPCR pre/post C&D trial | abs |
| S3 VetEpi | `galvis2025mitigating` | 2025 | `Swine` | `(D4, N3, O4, U1)` | no | no | no | no | unspec | yes | no | approx | Stochastic ABM + vehicle rerouting | **full** |
| S4 Cross | `talarico2015kdissimilar` | 2015 | `Hazmat_Security` | `(D2, N1, O2, U0)` | no | no | no | no | unspec | no | no | both | Min-Max MILP + Iterative metaheuristic | abs |
| S4 Cross | `wang2017biobjective` | 2017 | `Hazmat` | `(D2, N1, O2, U0)` | no | no | no | no | unspec | no | no | both | 2-stage exact eps-constraint + approx ratio | abs |
| S4 Cross | `bahri2018generic` | 2018 | `MO_Fuzzy_Benchmark` | `(D0, N1, O0, U2c)` | unspec | unspec | no | unspec | unspec | no | unspec | both | Native TFN multi-objective optimization | abs |
| S4 Cross | `zhang2018biobjective` | 2018 | `Hazmat` | `(D2, N1, O2, U0)` | no | no | no | no | unspec | no | no | both | Improved exact eps-constraint + approx | abs |
| S4 Cross | `gamchi2020novel` | 2020 | `Epidemic_Vaccine` | `(D4, N1, O4, U0)` | no | unspec | no | unspec | unspec | no | unspec | exact | Weighted aug. eps-constraint + SIR + DP | abs |
| S4 Cross | `sun2020fuzzy` | 2020 | `Hazmat_Multimodal` | `(D2, N4, O1, U2a)` | no | yes | no | yes | unspec | no | no | exact | Expected value + Jimenez LP + eps-constraint | abs |
| S4 Cross | `gholamian2021hybridization` | 2021 | `CLSC_Sustainability` | `(D0, N5, O2, U2a)` | yes | unspec | no | no | unspec | no | no | exact | MOMINLP + interactive fuzzy + lex Min-Max | abs |
| S4 Cross | `ghosh2023closed` | 2023 | `Municipal_Waste` | `(D0, N5, O0, U2a)` | yes | no | no | yes | unspec | no | yes | approx | NHFP (Model 4B), NLP, GCM + TOPSIS | **full** |
| S4 Cross | `hassanpour2023infectious` | 2023 | `Medical_Waste` | `(D0, N4, O0, U1)` | unspec | unspec | no | yes | unspec | no | no | exact | MILP LRPTW + Branch-and-Price + eps-constraint | abs |
| S4 Cross | `wang2023routing` | 2023 | `Medical_Waste` | `(D2, N3, O2, U0)` | no | no | no | no | unspec | no | no | both | Weighted eps-constraint MIP + Split + NSGA-II | **full** |
| S4 Cross | `feyzli2025sustainable` | 2025 | `Medical_Waste` | `(D2, N4, O1, U2a)` | unspec | unspec | no | yes | unspec | no | no | both | Eps-constraint (CPLEX) + NSGA-II / MOPSO | abs |
| S4 Cross | `jiang2026multimodal` | 2026 | `Hazmat_Multimodal` | `(D2, N4, O3, U2c)` | no | yes | no | unspec | unspec | no | no | approx | DGS-NSGA-II | abs |
| **Target** | `ba_vrp_target` | 2026 | `Swine_Feed (V_small)` | `(D3, N3, O2, U2b)` | yes | yes | yes | yes | yes | yes | no | both | Exact `A2-Profile` + `A2-Beam-VRP` + Lean 4 | target |
| **Target** | `ba_lrp_target` | 2026 | `Swine_Feed (Siting)` | `(D3, N4, O2, U2b)` | yes | yes | yes | yes | yes | yes | no | both | `A2-CG-SR` Branch-and-Price + `A2-CG-Beam` | target |

*\*Note: In `sethanan2016differential`, `cd_wash = yes` captures fixed dairy-tank sanitation cost for milk-quality hygiene (`D0`), not biosecurity pathogen carryover attenuation (`D3`).*

### Cross-Stream Synthesis
Reading Table 3.3 vertically exposes why no single prior stream resolves biosecure livestock feed logistics:
- **Streams 1 & 2** contribute domain-faithful routing richness (`MD`, `HF`, `MC`, `TW`, `V_small` road access, and exact Column Generation in `oppen2010exact`), yet `38/38` studies remain stuck at `D0` (`36`) or static `D1` (`2`) with economic objective `O0`.
- **Stream 3** establishes the empirical necessity and parameter calibration of `D3`/`D4` carryover and imperfect C&D ($\delta_w > 0$), yet relies on ex-post network descriptives and stochastic simulation rather than exact optimization.
- **Stream 4** supplies the algorithmic building blocks needed to bridge the gap—exact `O2` Min–Max $\varepsilon$-constraint formulations (`talarico2015kdissimilar`, `wang2017biobjective`, `zhang2018biobjective`, `wang2023routing`), Branch-and-Price LRP (`hassanpour2023infectious`), and Neutrosophic/Fuzzy `U2` operators (`ghosh2023closed`, `sun2020fuzzy`, `bahri2018generic`)—but lacks `D3` path-dependent contamination state and C&D wash-revisit dynamics.

Transferring Stream 4 exact decomposition into Stream 1/2 `D3` biosecurity without falling into structural formulation errors is nontrivial: naive combinations trigger the four mathematical pitfalls dissected in Section 4.

---

## 3.6 Multi-Era Taxonomic Shift, Feature Orthogonality, Core Feed KPIs, and Alluvial Flow

Stratifying the `83` primary studies across three historical eras—Pre-ASF (`2005–2017`, `n = 14`), ASF Shock (`2018–2021`, `n = 25`), and Recent (`2022–2026`, `n = 44`)—reveals how optimization architectures evolved asymmetrically after the 2018 ASF panzootic (**Figure 16**):
- **Network Complexity Grew Faster Than Contamination Memory:** Multi-depot and C&D-eligible network tiers surged—`N3` climbed from `7.1%` (`1/14`) and `4.0%` (`1/25`) to `22.7%` (`10/44`) in `2022–2026`, while `N4` location-routing climbed from `7.1%` to `20.0%–20.5%` (`N1` fell from `78.6%` to `38.6%`). Yet on Axis 1, `D3` path-dependent carryover stagnated near `7%` (`7.1% -> 8.0% -> 6.8%`, `100%` inside veterinary venues), while `D4` veterinary outbreak simulation expanded (`0% -> 4.0% -> 13.6%`).
- **Peak-Risk Regression & Uncertainty Expansion:** While stochastic optimization (`U1`) rose from `8.0%` (`2018–2021`) to `27.3%` (`12/44` in `2022–2026`) and fuzzy/neutrosophic models (`U2`) reached `9.1%–16.0%`, Axis 3 `O2` Min–Max bottleneck objectives actually *contracted* in relative share (`14.3% -> 8.0% -> 2.3%`) as recent studies reverted toward additive `O1` exposure sums (`0% -> 16.0% -> 20.5%`), magnifying susceptibility to **Pitfall 1** catastrophe masking.

![Four-Axis Temporal Evolution Across Pre-ASF, ASF-Shock, and Recent Eras](../figures/fig16_temporal_4axis_evolution.png)

A `6 × 6` pairwise co-occurrence and Jaccard audit over the `83` primary studies (**Figure 17**) formalizes the operational isolation of biosecurity constraints:
- **Structural Zero Intersections (`C&D` Isolated):** Out of `10` studies incorporating wash stops (`cd_wash = yes`), **`0/10` co-occur with Multi-Depot (`MD ∩ C&D = 0`)**, **`0/10` co-occur with Time Windows (`TW ∩ C&D = 0`)**, **`0/10` co-occur with Split Delivery (`SD ∩ C&D = 0`)**, and only `1/10` co-occurs with `MC` (as non-pathogen cost in `sethanan2016differential`). Across the `42` flagship entries in Table 3.3, narrow-road `V_small` vehicle bans (`3/33` OR) and `C&D` (`6/9` Vet-Epi) exhibit `0%` overlap (`V_small ∩ C&D = 0`).
- **Strictly Nested OR Feature Clusters:** By contrast, OR routing capabilities cluster strongly (`MD ∩ HF = 11`, Jaccard `28%`; `HF ∩ TW = 11`, Jaccard `24%`; `MC ⊆ HF` at `8/8 = 100%`).

![Constraint Co-Occurrence Matrix and Target Requirement Gap](../figures/fig17_constraint_cooccurrence_matrix.png)

Zooming into all `13` `Core_Feed_VRP` papers (`2017–2026`; **Figure 18**) exposes the sharp gap between economic KPI success and biosecurity blindness: five studies quantify substantial `O0` cost or mileage reductions (`sriwana2022design` `-49.85%` cost / `-40.04%` mileage, `sessomboon2025multi` `-38.1%`, `branda2017downstream` `-30.0%` distance with vessel fill-rate lifted `60% -> 95%`, `buttayothee2026sustainability` `-22.64%` spend, `sessomboon2024pickup` `-18.5%`), yet across all `13` feed-VRP models, C&D stations (`0/13`) and dynamic pathogen state (`0/13`) are uniformly absent.

![Core Feed VRP 13-Study Empirical KPIs and Capability Matrix](../figures/fig18_core_feed_13_deep_synthesis.png)

Finally, tracing every primary study across all five structural dimensions via an alluvial ribbon diagram (**Figure 19**) renders the main thesis visual in one glance: OR streams (`65`) flow predominantly along `(D0/D2 -> N1/N4 -> O0/O1 -> U0/U1)`, veterinary studies (`18`) flow along `(D3/D4 -> N3/N1 -> O4 -> U0/U1)`, and the target synthesis corridor **`(OR -> D3 -> N3/N4 -> O2 -> U2b)` remains completely unpopulated (`0/83`)**.

![Multi-Axis Alluvial Ribbon Flow Across All 83 Primary Studies](../figures/fig19_four_axis_alluvial_ribbons.png)
