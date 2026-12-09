# 4. Structural Modeling Critique: Four Formal Formulation Pitfalls

Extending standard OR vehicle routing or cross-domain hazmat models (`D0–D2`, `N1–N4`, `O0–O1`, `U0–U2a`) to biosecurity-aware livestock and animal-feed logistics (`D3`, `O2`, `U2b`) introduces structural pitfalls that standard solver diagnostics cannot detect. When an integer program compiles and solves to zero MIP optimality gap, silent structural defects in the *objective functional*, *contamination state operator*, *uncertainty crispification direction*, or *subtour-elimination graph topology* can still produce routes that mathematically certify "optimal safety" while causing catastrophic farm infections in deployment.

Below we formalize **four recurring mathematical formulation pitfalls** identified across the Wave-2 literature bridge, pairing each with a minimal worked numerical counterexample (verified deterministically to exact rational precision in [`scripts/verify_section3_4_theory.py`](../scripts/verify_section3_4_theory.py)), a self-contained **Proposition & Formal Repair**, and algorithmic implications for exact Branch-and-Price and heuristic solvers. All four repair theorems have also been independently machine-checked in Lean 4 within companion repositories `ba-vrp` and `ba-lrp`.

```mermaid
flowchart LR
    P1N["Pitfall 1: Additive Risk Min Sum R_ij"] --> P1F["Failure: Masks single 72.0 GGP spike under 78.156 sum"]
    P1F --> P1R["Repair: Min-Max bottleneck Omega <= eps + O(1) ESPPRC pruning"]

    P2N["Pitfall 2: Memoryless Reset or Convex Avg State"] --> P2F["Failure: Clean farm cuts rho by 47.1% to 94.1% (green washing)"]
    P2F --> P2R["Repair: Monotone algebraic sum rho (+) s = s + (1-s)rho"]

    P3N["Pitfall 3: Upper alpha-Cut on Wash Efficacy e_w"] --> P3F["Failure: Optimistic delta=0.09 gives 7.20 vs true 19.20 risk"]
    P3F --> P3R["Repair: Dual residual TFN delta_w = 1 - e_w + 3-pt TFN audit"]

    P4N["Pitfall 4: Single-Node MTZ on Shared Wash w"] --> P4F["Failure: Cycle w->F2->F3->w yields impossible u_w >= u_w + 3"]
    P4F --> P4R["Repair: Slot copies w^(m) or Set-Partitioning / ESPPRC columns"]
```

---

## 4.1 Pitfall 1 — Additive Risk Masking (`Sum-vs-Max` Catastrophe Failure)

### Naive Formulation and Occurrence
Nearly every risk-minimizing OR routing model in Streams 3 and 4 (`13/83` primary studies classify as `O1`, e.g., `sun2020fuzzy`, `zhou2021half`, `govindan2022green`, `zhang2023routing`, `liu2024route`, `feyzli2025sustainable`, `foroutan2025gis`) aggregates edge or node risk linearly across the fleet:
$$\min \; Z_{\text{risk}}^{\text{sum}}(x) = \sum_{k \in \mathcal{K}} \sum_{j \in \mathcal{F}} R_j\bigl(\rho^{\text{arr}}_{jk}\bigr) \qquad (\text{`O1` additive objective}). \tag{4.1}$$
Additive risk assumes perfect **compensatory substitutability**: an extra $50$ units of viral exposure at one high-value breeding farm can be compensated by saving $51$ units across three low-priority legs. While mathematically natural in industrial hazmat (where minor spills do not self-replicate), viral livestock incursion into a clean Great-Grandparent (GGP) or nucleus sow farm triggers **non-compensatory** $100\%$ depopulation and downstream pyramid collapse.

### Worked Numerical Counterexample (Verified in `verify_section3_4_theory.py`)
Consider $1$ truck serving $4$ farms from depot $0$ with uniform per-leg transit survival $e^{-\lambda d} = 0.90$, starting clean ($\rho^{\text{dep}}_0 = 0$):
- Farm $F_1$ is an infected finisher ($s_1 = 0.80$, vulnerability $\nu_1 = 5$).
- Farm $F_2$ is a clean high-value GGP nucleus sow farm ($s_2 = 0$, $\nu_2 = 100$).
- Farms $F_3, F_4$ are clean commercial finishers ($s_3 = s_4 = 0$, $\nu_3 = \nu_4 = 5$).

Evaluate two candidate schedules:
1. **Unwashed Masked Route $P_{\text{mask}} = (0 \to F_1 \to F_2 \to F_3 \to F_4 \to 0)$:**
   - At $F_1$: $\rho^{\text{arr}}_{F_1} = 0 \implies R_{F_1} = 5(0) = 0$; departure $\rho^{\text{dep}}_{F_1} = 0.80$.
   - At $F_2$: $\rho^{\text{arr}}_{F_2} = 0.90(0.80) = 0.72 \implies R_{F_2} = 100(0.72) = \mathbf{72.00}$ *(catastrophic GGP incursion!)*; $\rho^{\text{dep}}_{F_2} = 0.72$.
   - At $F_3$: $\rho^{\text{arr}}_{F_3} = 0.90(0.72) = 0.648 \implies R_{F_3} = 5(0.648) = 3.24$; $\rho^{\text{dep}}_{F_3} = 0.648$.
   - At $F_4$: $\rho^{\text{arr}}_{F_4} = 0.90(0.648) = 0.5832 \implies R_{F_4} = 5(0.5832) = 2.916$.
   - **Totals:** Additive risk $\sum R(P_{\text{mask}}) = 0 + 72.00 + 3.24 + 2.916 = \mathbf{78.156}$, while bottleneck peak risk is $\Omega(P_{\text{mask}}) = \mathbf{72.00}$.
2. **Risk-Balanced Schedule $P_{\text{safe}}$** (split fleet or washed sequencing incurring $R_j = 20.00$ across each of the $4$ farm stops):
   - **Totals:** Additive risk $\sum R(P_{\text{safe}}) = 4 \times 20.00 = \mathbf{80.00}$, while bottleneck peak risk is $\Omega(P_{\text{safe}}) = \mathbf{20.00}$.

Comparing $P_{\text{mask}}$ and $P_{\text{safe}}$ exposes the paradox:
$$Z_{\text{risk}}^{\text{sum}}(P_{\text{mask}}) = 78.156 < 80.00 = Z_{\text{risk}}^{\text{sum}}(P_{\text{safe}}), \qquad \text{yet} \qquad \Omega(P_{\text{mask}}) = 72.00 = 3.60 \times \Omega(P_{\text{safe}}).$$
Any solver minimizing `O1` strictly rejects the uniformly safe plan $P_{\text{safe}}$ in favor of $P_{\text{mask}}$, concentrating $92.1\%$ of total fleet risk onto the nucleus sow farm $F_2$.

### Proposition 1 (Non-Compensatory Min–Max Bottleneck Repair)
> **Proposition 1.** *Let $c(P_{\text{mask}}) = c(P_{\text{safe}})$ denote equal logistics costs, or suppose $Z_{\text{risk}}^{\text{sum}}(P_{\text{safe}}) - Z_{\text{risk}}^{\text{sum}}(P_{\text{mask}}) > 0$. Then: (i) there exists a biosecurity threshold $\varepsilon \in [\Omega(P_{\text{safe}}), \Omega(P_{\text{mask}}))$ for which $P_{\text{safe}}$ is feasible while $P_{\text{mask}}$ is infeasible under the bottleneck objective `O2` ($\min \Omega = \max_j R_j(\rho^{\text{arr}}_j)$ subject to $\Omega \le \varepsilon$); and (ii) for any additive objective (4.1), minimizing $Z_{\text{risk}}^{\text{sum}}$ admits instances of arbitrarily small node count ($n = 4$) whose chosen schedule violates any catastrophe cap $\varepsilon < 72.00$ achieved by $P_{\text{safe}}$.*
>
> *Proof.* Part (i) follows directly by choosing $\varepsilon = \Omega(P_{\text{safe}}) = 20.00$: then $\max_j R_j(P_{\text{safe}}) = 20.00 \le \varepsilon$, whereas $R_{F_2}(P_{\text{mask}}) = 72.00 > \varepsilon$. Part (ii) is established constructively by the 4-farm instance above, where $Z_{\text{risk}}^{\text{sum}}(P_{\text{mask}}) = 78.156 < 80.00 = Z_{\text{risk}}^{\text{sum}}(P_{\text{safe}})$ while $\Omega(P_{\text{mask}}) = 72.00$. $\square$

*Remark (Mitigating "Tyranny of the Max" via Lexicographic Tie-Breaking).* A pure Min–Max objective `O2` guards against single-arc catastrophes but can become indifferent among non-bottleneck legs whenever one unavoidable red-farm transition pins $\Omega$: for instance, two plans with peaks $35.0$ and remaining legs $(1, 1, 1)$ versus $(34.9, 34.9, 34.9)$ share identical $\Omega = 35.0$ despite sharply different cumulative outbreak probabilities $1 - \prod_e (1 - p_e)$. In deployment, `O2` should therefore serve as the primary catastrophe ceiling ($\Omega \le \varepsilon$), optionally coupled with a small lexicographic secondary term $\epsilon_{\text{lex}} \sum_j R_j$ (or log-survival $-\sum_e \ln(1 - p_e)$) to compress residual tail risk across non-bottleneck legs.

### Algorithmic Implications
Only `5/83` primary studies (`talarico2015kdissimilar`, `wang2017biobjective`, `zhang2018biobjective`, `gholamian2021hybridization`, `wang2023routing`) enforce `O2` minimax risk. Beyond preventing catastrophe masking, `O2` enables **exact label pruning inside ESPPRC pricing** (`ba_vrp_target`, `ba_lrp_target`): any partial route reaching $R_j(\rho^{\text{arr}}_j) > \varepsilon$ is pruned immediately without waiting for downstream compensation, whereas additive `O1` requires Big-M coupling or weak weighted sums (`wang2023routing`) that suffer $\theta$-scaling distortion on non-convex Pareto frontiers.

---

## 4.2 Pitfall 2 — Non-Monotone "Green-Farm Washing" Bug

### Naive Formulation and Occurrence
When translating contamination from static arc risk (`D2`) to sequential routes, practitioners frequently model post-visit truck contamination via one of two intuitive approximations:
1. **Memoryless Last-Node Reset:** $\rho^{\text{dep}}_j = s_j$ (truck inherits the health tier of the most recent farm).
2. **Convex-Combination / Exponential Moving Average:** $\rho^{\text{dep}}_j = \theta\, \rho^{\text{arr}}_j + (1 - \theta)\, s_j$ with $\theta \in (0, 1)$, mimicking mixing or dilution across stops.

Both forms fail fundamental physical monotonicity whenever a dirty truck visits a clean ("green") farm with $s_j < \rho^{\text{arr}}_j$. A closely related static-model variant—**direct-arc depot-ban laundering**—forbids only direct returns $x_{i,0} = 0$ from high-risk farms $i \in \mathcal{F}_{\text{high}}$ to depot $0$, allowing a contaminated truck to return unwashed simply by inserting a clean farm ($0 \to F_{\text{red}} \to F_{\text{green}} \to 0$) unless an inductive binary dirty-state flag $z_k \in \{0,1\}$ propagates across non-wash stops (machine-checked in `ba-vrp` Lean 4 Theorems 3–4).

### Worked Numerical Counterexample (Verified in `verify_section3_4_theory.py`)
Consider $1$ truck ($\lambda = 0$) starting at depot $0$ with path choices to serve Red Farm $F_1$ ($s_1 = 0.85$), Green Farm $F_2$ ($s_2 = 0.05$, $\nu_2 = 10$), and high-value GGP Sow Farm $F_3$ ($s_3 = 0$, $\nu_3 = 100$) under bottleneck cap $\varepsilon = 50.0$. A physical C&D station $w$ offers $\delta_w = 0.10$ ($90\%$ pathogen removal) at detour cost $+15$.
- Suppose after leaving infected farm $F_1$, the vehicle carries $\rho^{\text{dep}}_{F_1} = s_1 = 0.85$ (`arr` at $F_2$ is $\rho^{\text{arr}}_{F_2} = 0.85$).
- **Under Memoryless Reset ($\rho^{\text{dep}}_j = s_j$):** Directly traversing $0 \to F_1 \to F_2 \to F_3$ yields $\rho^{\text{dep}}_{F_2} = 0.05$ (**a spurious $94.1\%$ drop in truck load!**), making risk at GGP farm $F_3$ appear as $R_{F_3} = 100(0.05) = 5.0 \le 50.0$ with zero C&D detour cost.
- **Under Convex Combination ($\theta = 0.5$):** Serving clean farm $F_2$ first gives:
  $$\rho^{\text{dep}}_{F_2} = 0.5(0.85) + 0.5(0.05) = \mathbf{0.45} < 0.85 \implies R_{F_3} = 100(0.45) = \mathbf{45.00} \le 50.0$$
  Again a spurious **$47.1\%$ reduction** in viral load occurs *simply by visiting a clean farm*, so the optimizer skips C&D station $w$ ($0$ detour cost) and routes $(0 \to F_1 \to F_2 \to F_3)$—literally **"washing" an infected truck at Green Farm $F_2$**!
- **Under Repaired Algebraic-Sum Operator (3.3):** Skipping C&D station $w$ along $(0 \to F_1 \to F_2 \to F_3)$ yields:
  $$\rho^{\text{dep}}_{F_2} = 0.05 + (1 - 0.05)(0.85) = \mathbf{0.8575} > 0.85 \implies R_{F_3} = 100(0.8575) = \mathbf{85.75} > 50.0 \quad (\text{Infeasible!}).$$
  To remain feasible under $\varepsilon = 50.0$, the solver is mathematically forced to detour through C&D station $w$ (`0 -> F1 -> w -> F2 -> F3`), producing $\rho^{\text{dep}}_w = 0.10(0.85) = \mathbf{0.085}$, $R_{F_2} = 10(0.085) = 0.85$, $\rho^{\text{dep}}_{F_2} = 0.05 + 0.95(0.085) = \mathbf{0.13075}$, and $R_{F_3} = 100(0.13075) = \mathbf{13.075} \le 50.0$.

### Proposition 2 (Monotone Invariance Under Algebraic-Sum Carryover)
> **Proposition 2.** *(i) Under any convex-combination operator $\rho^{\text{dep}}_j = \theta \rho^{\text{arr}}_j + (1-\theta) s_j$ with $\theta \in [0,1)$, $\rho^{\text{dep}}_j < \rho^{\text{arr}}_j$ holds strictly whenever $s_j < \rho^{\text{arr}}_j$, creating a zero-cost dilution incentive. (ii) Conversely, under the probabilistic-sum $t$-conorm repair $\rho^{\text{dep}}_j = s_j + (1 - s_j)\rho^{\text{arr}}_j$, for all $\rho^{\text{arr}}_j, s_j \in [0,1]$:*
> $$\max\bigl(\rho^{\text{arr}}_j,\; s_j\bigr) \le \rho^{\text{dep}}_j \le 1,$$
> *with equality $\rho^{\text{dep}}_j = \rho^{\text{arr}}_j$ iff $s_j = 0$ or $\rho^{\text{arr}}_j = 1$. Thus, no farm visit can ever strictly decrease contamination; only transit decay ($\lambda > 0$) or physical C&D washing ($\delta_w < 1$) reduces $\rho$.*
>
> *Proof.* For (i), $\rho^{\text{dep}}_j - \rho^{\text{arr}}_j = (1-\theta)(s_j - \rho^{\text{arr}}_j) < 0$ since $1-\theta > 0$ and $s_j < \rho^{\text{arr}}_j$. For (ii), $\rho^{\text{dep}}_j - \rho^{\text{arr}}_j = s_j(1 - \rho^{\text{arr}}_j) \ge 0$, $\rho^{\text{dep}}_j - s_j = \rho^{\text{arr}}_j(1 - s_j) \ge 0$, and $1 - \rho^{\text{dep}}_j = (1 - s_j)(1 - \rho^{\text{arr}}_j) \ge 0$. $\square$

### Algorithmic Implications
Because $\rho^{\text{dep}}_j$ is non-decreasing across every farm stop, contamination forms a valid **monotone ESPPRC resource** (Desrochers-style label dominance): if partial path $P_1$ dominates $P_2$ at node $v$ on cost, time, visited set, and arrival load $\rho^{\text{arr}}(P_1) \le \rho^{\text{arr}}(P_2)$, dominance persists safely through all shared clean and dirty suffixes. Non-monotone convex averaging breaks dominance validity in label-setting algorithms whenever downstream decay or clean visits invert relative load rankings.

---

## 4.3 Pitfall 3 — Right $\alpha$-Cut Sign-Reversal Trap on C&D Effectiveness

### Naive Formulation and Occurrence
When translating uncertain Triangular Fuzzy Numbers $\tilde{z} = (z^L, z^M, z^R)$ from expert SVNS judgments into conservative deterministic inputs (`U2b`), it is standard to map cost and hazard parameters via their upper (right) $\alpha$-cut $U_\alpha(\tilde{z}) = z^R - \alpha(z^R - z^M)$ for confidence level $\alpha \in [0, 1]$ (`zimmermann1978`, `lai1993possibilistic`). However, veterinary disinfection studies (`thakur2017modelling`, `parker2025evaluation`, `bolo2025decontamination`) almost universally report wash performance as **removal efficiency** $\tilde{e}_w \in [0, 1]$ (e.g., $70\%$–$95\%$ pathogen kill) rather than *residual passage* $\tilde{\delta}_w = 1 - \tilde{e}_w$. Blindly applying the upper $\alpha$-cut $U_\alpha(\cdot)$ uniformly to *all* uncertain parameters—including C&D effectiveness $\tilde{e}_w$—silently reverses the inequality direction.

### Worked Numerical Counterexample (Verified in `verify_section3_4_theory.py`)
Suppose C&D station $w$ has uncertain TFN disinfection effectiveness $\tilde{e}_w = (0.70, 0.85, 0.95)$ assessed at conservative certainty level $\alpha = 0.40$. A truck arrives at wash station $w$ with load $\rho^{\text{arr}}_w = 0.80$ before proceeding to a downstream farm ($\nu_j = 100$) constrained by risk threshold $\varepsilon = 16.0$.
- **Naive Uniform Right $\alpha$-Cut on $\tilde{e}_w$:**
  $$e_w^{\text{naive}} = U_{0.40}(\tilde{e}_w) = 0.95 - 0.40(0.95 - 0.85) = \mathbf{0.91} \implies \delta_w^{\text{naive}} = 1 - 0.91 = \mathbf{0.09}.$$
  Predicted downstream farm risk equals $R_j^{\text{naive}} = 100 \times 0.09 \times 0.80 = \mathbf{7.20} \le 16.0$, erroneously certifying the un-revisited route as safely within threshold!
- **Formal Dual Residual Repair ($\tilde{\delta}_w = 1 - \tilde{e}_w$):** Reversing TFN endpoints gives exact residual TFN $\tilde{\delta}_w = (1 - 0.95,\; 1 - 0.85,\; 1 - 0.70) = (0.05, 0.15, 0.30)$. Applying the right $\alpha$-cut yields:
  $$\delta_w^{\text{true}}(\alpha) = U_{0.40}(\tilde{\delta}_w) = 0.30 - 0.40(0.30 - 0.15) = \mathbf{0.24} = 1 - L_{0.40}(\tilde{e}_w).$$
  True conservative risk at farm $j$ equals $R_j^{\text{true}} = 100 \times 0.24 \times 0.80 = \mathbf{19.20} > 16.0$—showing that the naive sign-reversed cut underestimated conservative viral risk by a factor of $19.20 / 7.20 = \mathbf{8/3 \approx 2.67\times}$ and falsely admitted an infeasible route! Moreover, evaluating the full 3-point ex-post TFN envelope over $[L_0(\tilde{\delta}_w), \delta_w^M, U_0(\tilde{\delta}_w)] = [0.05, 0.15, 0.30]$ exposes an epistemic spread $[\Omega_L, \Omega_M, \Omega_R] = [\mathbf{4.00, 12.00, 24.00}]$ hidden by `U2a` expected averages.

### Proposition 3 (Duality of Conservative $\alpha$-Cuts Under Antitone Transformations)
> **Proposition 3.** *Let $\tilde{e}_w = (e_w^L, e_w^M, e_w^R) \subseteq [0,1]$ represent uncertain C&D wash effectiveness and define the residual contamination fraction $\tilde{\delta}_w = 1 - \tilde{e}_w = (1 - e_w^R,\, 1 - e_w^M,\, 1 - e_w^L)$. Since path risk $R(\delta_w)$ is monotonically increasing in $\delta_w$ and antitone (strictly decreasing) in $e_w$, for every $\alpha \in [0, 1)$ with $e_w^L < e_w^R$:*
> 1. $U_\alpha(\tilde{\delta}_w) = 1 - L_\alpha(\tilde{e}_w)$ *(the conservative upper cut on residual strictly equals the complement of the pessimistic **lower** cut on effectiveness); and*
> 2. $1 - U_\alpha(\tilde{e}_w) = L_\alpha(\tilde{\delta}_w) \le \delta_w^M \le U_\alpha(\tilde{\delta}_w)$, *with strict inequality $1 - U_\alpha(\tilde{e}_w) < U_\alpha(\tilde{\delta}_w)$ for all $\alpha \in [0, 1)$ whenever $e_w^L < e_w^R$.*
>
> *Proof.* Directly from Equation (3.6), $U_\alpha(\tilde{\delta}_w) = (1 - e_w^L) - \alpha\bigl((1 - e_w^L) - (1 - e_w^M)\bigr) = 1 - \bigl(e_w^L + \alpha(e_w^M - e_w^L)\bigr) = 1 - L_\alpha(\tilde{e}_w)$. Meanwhile, $1 - U_\alpha(\tilde{e}_w) = (1 - e_w^R) + \alpha\bigl((1 - e_w^M) - (1 - e_w^R)\bigr) = L_\alpha(\tilde{\delta}_w) \le \delta_w^M \le U_\alpha(\tilde{\delta}_w)$, where $U_\alpha(\tilde{\delta}_w) - L_\alpha(\tilde{\delta}_w) = (1-\alpha)(e_w^R - e_w^L) > 0$. $\square$

### Algorithmic Implications
Pairing dual parameterization ($\tilde{\delta}_w = 1 - \tilde{e}_w$) with `U2b` pre-crispification preserves deterministic linear coefficients inside MILP or ESPPRC pricing while permitting rapid **zero-reoptimization ex-post TFN spread auditing**: any candidate Pareto route $r$ selected at confidence $\alpha$ can be replayed in $O(|r|)$ microseconds at $(z^L, z^M, z^R)$ to report verified uncertainty bands $[\Omega_L, \Omega_M, \Omega_R]$—completely eliminating `U2a` expected-value blindness (`ghosh2023closed`, `sun2020fuzzy`) without paying `U2c` non-linear in-solver overhead.

---

## 4.4 Pitfall 4 — Single-Node MTZ Subtour Collapse Under Shared C&D Stations

### Naive Formulation and Occurrence
To avoid exponential cut generation, compact VRP/LRP MILPs across Streams 1, 2, and 4 routinely enforce subtour elimination and time/load propagation over graph vertices $\mathcal{V} = \mathcal{D} \cup \mathcal{F} \cup \mathcal{W}$ using standard single-node Miller–Tucker–Zemlin (MTZ) inequalities (`miller1960integer`):
$$u_v \ge u_u + 1 - M(1 - x_{uv}) \qquad \forall (u, v) \in (\mathcal{F} \cup \mathcal{W})^2, \quad u \neq v, \tag{4.2}$$
with $t_v \ge t_u + \text{serv}_u + \tau_{uv} - M(1 - x_{uv})$ tracking arrival timestamps on every vertex $v \in \mathcal{F} \cup \mathcal{W}$. Whenever each C&D station $w \in \mathcal{W}$ is modeled as a **single graph vertex**, both in-degree $\le 1$ and MTZ ordering implicitly assume every intermediate facility can be visited **at most once across a route—or at most once globally**.

### Worked Numerical Counterexample (Verified in `verify_section3_4_theory.py`)
Consider $1$ truck ($\lambda = 0$) serving $4$ farms with strict time windows (`solomon1987`-style scheduling: uniform travel time $\tau_{uv} = 1$ on every arc, farm service time $\text{serv}_f = 0$, and C&D wash duration $\text{serv}_w = 1$ at station $w$) and a single provincial C&D wash station $w$ ($\delta_w = 0.05$, peak farm risk cap $\varepsilon = 10.0$):
- Red Farm $F_1$: $TW = [1, 2]$, $s_1 = 0.90$, $\nu_1 = 5$
- Clean Farm $F_2$: $TW = [4, 5]$, $s_2 = 0.00$, $\nu_2 = 100$
- Red Farm $F_3$: $TW = [5, 6]$, $s_3 = 0.90$, $\nu_3 = 5$
- Clean Farm $F_4$: $TW = [8, 9]$, $s_4 = 0.00$, $\nu_4 = 100$

Check the **unique biosecure schedule** visiting shared C&D station $w$ twice within the same shift:
$$r^* = (0 \to F_1 \to w \to F_2 \to F_3 \to w \to F_4 \to 0).$$
1. **Temporal Feasibility:** Departing depot $0$ at $t_0 = 0$ with uniform travel $\tau_{uv} = 1$, $\text{serv}_f = 0$, and $\text{serv}_w = 1$ gives exact timestamps $t_{F_1} = 1 \in [1, 2] \to t_{w,1} = 2$ (wash $+1$, depart $3$) $\to t_{F_2} = 4 \in [4, 5] \to t_{F_3} = 5 \in [5, 6] \to t_{w,2} = 6$ (wash $+1$, depart $7$) $\to t_{F_4} = 8 \in [8, 9] \to t_{\text{end}} = 9$: **every time window is satisfied!**
2. **Contamination & Peak Risk Feasibility:**
   - First wash $w$: $\rho^{\text{dep}}_{w,1} = 0.05(0.90) = 0.045 \implies R_{F_2} = 100(0.045) = \mathbf{4.50} \le 10.0$.
   - Red farm $F_3$: $\rho^{\text{dep}}_{F_3} = 0.90 + (1 - 0.90)(0.045) = \mathbf{0.9045}$.
   - Second wash $w$: $\rho^{\text{dep}}_{w,2} = 0.05(0.9045) = 0.045225 \implies R_{F_4} = 100(0.045225) = \mathbf{4.5225} \le 10.0$.
   - Skipping either wash exposes $F_2$ or $F_4$ to $R \ge 100(0.90) = \mathbf{90.0} > 10.0$ (infeasible!).
3. **MTZ Collapse:** Along the valid closed walk $w \to F_2 \to F_3 \to w$, Equation (4.2) forces:
   $$u_{F_2} \ge u_w + 1, \quad u_{F_3} \ge u_{F_2} + 1, \quad u_w \ge u_{F_3} + 1 \implies u_w \ge u_w + 3 \iff 0 \ge 3 \quad (\text{Contradiction!}).$$
   Hence **no vector $(u_{F_1}, u_{F_2}, u_{F_3}, u_{F_4}, u_w) \in \mathbb{R}^5$ satisfies (4.2)**—the compact single-node MTZ MILP falsely declares the entire problem **INFEASIBLE** even though $r^*$ is both time-feasible and biosecure!

### Proposition 4 (Impossibility of Single-Node MTZ and Exact Reformulation Repairs)
> **Proposition 4.** *In any single-node compact MILP enforcing MTZ orderings (4.2) over $\mathcal{F} \cup \mathcal{W}$:*
> *(a) Any feasible biosecure walk revisiting a shared C&D station $w \in \mathcal{W}$ ($\text{in-deg}_r(w) \ge 2$) induces an immediate algebraic contradiction $u_w \ge u_w + L$ with cycle length $L \ge 2$.*
> *(b) **Dual Structural Repairs** eliminate this collapse without loss of optimality: (i) **Virtual Wash-Slot Expansion** replicates each station $w \in \mathcal{W}$ into indexed copies $\mathcal{W}_w^{\text{slot}} = \{w^{(1)}, \dots, w^{(\text{ws\_cap}_w)}\}$ inside operational arc-flow MILPs (`ba_vrp_target` validation layer), turning $w \to \dots \to w$ into a simple acyclic transition $w^{(1)} \to \dots \to w^{(2)}$ admitting valid MTZ orderings (e.g., $u = (1, 2, 3, 4, 5, 6)$ above); and (ii) **Set-Partitioning / ESPPRC Route-Column Reformulation** (`ba_vrp_target` / `ba_lrp_target`) removes vertex-indexed MTZ variables entirely, recording exact multi-wash multiplicity $b_{wr} \in \mathbb{Z}_{\ge 0}$ on each generated column $\lambda_r$ (e.g., $b_{w, r^*} = 2$).*
>
> *Proof.* Summing (4.2) along the $L$-edge elementary sub-walk $(w = v_0, v_1, \dots, v_L = w)$ with $x_{v_{t-1}, v_t} = 1$ yields $\sum_{t=1}^L u_{v_t} \ge \sum_{t=1}^L u_{v_{t-1}} + L$, which telescopes identically to $u_w \ge u_w + L > u_w$, proving (a). Under Repair (b-i), mapping visit $m \in \{1, \dots, \text{ws\_cap}_w\}$ onto distinct slot vertices $w^{(m)}$ guarantees every sequence is node-elementary in the expanded graph, so topological indices $u_{v_t} = t$ satisfy (4.2). Under Repair (b-ii), each column $r \in \mathcal{R}$ tracks timestamps and `D3` loads via dynamic-programming label states inside the pricing oracle rather than global MTZ cuts, enforcing wash capacity strictly via (3.4) with exact integer multiplicities $b_{wr}$. $\square$

### Algorithmic Implications
Pitfall 4 explains why naive arc-flow MILPs cannot scale to realistic fixed-station (`N3`) or facility-location (`N4`) biosecurity networks: adding slot copies enlarges the arc-flow graph quadratically in `ws_cap` while weakening Big-M time-window LP bounds, whereas Set-Partitioning + ESPPRC column generation (`hassanpour2023infectious`, `ba_vrp_target`, `ba_lrp_target`) naturally accommodates arbitrary wash revisits $b_{wr} \ge 2$ at linear master-problem complexity.

---

## 4.5 Diagnostic Synthesis Across the Four Pitfalls

**Table 4.1** and the 2×2 quantitative proof chart below consolidate the four formulation traps, observed numerical failure magnitudes, formal mathematical repairs, and downstream solver impacts bridged to Section 5.

![Quantitative Counterexamples for Pitfalls 1-4](../figures/fig5_pitfalls_quantitative_proof.png)

### Table 4.1 — Unified Diagnostic Summary of Structural Modeling Pitfalls

| Pitfall | Naive Modeling Pattern | Verified Counterexample Failure | Formal Mathematical Repair | Algorithmic / Solver Consequence |
| :--- | :--- | :--- | :--- | :--- |
| **1. Additive Risk Masking** | `O1` additive sum $\min \sum R_{ij} x_{ij}$ | Masked tour `78.156 < 80.00` hides `72.00` GGP spike (`3.6x` balanced `20.00`) | `O2` Min–Max bottleneck $\Omega = \max_e R_e \le \varepsilon$ (Proposition 1) | Eliminates master risk coupling via exact $O(1)$ ESPPRC pruning; prevents $\theta$-scaling Pareto gaps |
| **2. Green-Farm Washing** | Memoryless reset $\rho = s_j$ or convex average $\theta\rho + (1-\theta)s_j$ | Clean farm reduces apparent $\rho$ by `47.1%` (`0.45`) or `94.1%` (`0.05`) vs. true `0.8575` | Monotone algebraic sum $\rho \oplus s_j = s_j + (1-s_j)\rho$ (Proposition 2) | Restores monotone dominance in ESPPRC dynamic programming; enforces physical C&D necessity |
| **3. $\alpha$-Cut Sign Reversal** | Applying $U_\alpha(\cdot)$ uniformly to wash efficacy $\tilde{e}_w$ | Naive $\delta = 0.09 \implies 7.20$ risk vs. true $\delta = 0.24 \implies 19.20$ (`2.67x` error) | Dual residual $\tilde{\delta}_w = 1 - \tilde{e}_w$, $U_\alpha(\tilde{\delta}_w) = 1 - L_\alpha(\tilde{e}_w)$ + 3-pt TFN audit (Proposition 3) | Preserves linear reduced-cost pricing under conservative tails without `U2c` nonlinear heuristics |
| **4. Single-Node MTZ Collapse** | Standard arc-flow MTZ $u_v \ge u_u + 1 - M(1-x_{uv})$ on single $w$ | Revisit walk `w->F2->F3->w` yields contradiction $u_w \ge u_w + 3$ (false infeasibility) | Slot copies $w^{(m)}$ (MILP) or ESPPRC Set-Partitioning columns $b_{wr}$ (Proposition 4) | Motivates transition from weak Big-M arc-flow MILPs to exact Set-Partitioning / Branch-and-Price |

---

## 4.6 Parametric Sensitivity Surfaces, Phase Boundaries, and Formulation Scaling Laws

While Propositions 1–4 isolate single-point counterexamples, routing practitioners require global parameter domains determining where naive approximations break down and how operational parameters govern feasibility:
- **`D3` Wash-vs-Decay Feasibility Phase Diagram (`Figure 20`):** Solving $R_{\text{GGP}}(\lambda d, \delta_w) = \nu_{\text{GGP}} e^{-\lambda d} \delta_w \rho^{\text{arr}}_w \le \varepsilon$ at $\nu_{\text{GGP}} = 100, \rho^{\text{arr}}_w = 0.85, \varepsilon = 15.0$ partitions the $(\lambda d, \delta_w)$ space along $\delta_w \le 15 / (85 e^{-\lambda d})$. At zero transit bio-decay ($\lambda d = 0$), feasibility enforces $\delta_w \le 15/85 \approx 0.176$, proving that cold-water rinsing ($\delta_w = 0.30$) cannot enter a nucleus farm immediately (`R = 25.5 > 15.0`) unless paired with $\lambda d > 0.53$, whereas standard foaming disinfectant ($\delta_w = 0.10$) and TADD thermal-assisted drying ($\delta_w = 0.02$) remain robust across zero-decay short corridors. Concurrently, Panel (b) confirms that unwashed cumulative contamination $\rho^{(k)} = 1 - (1 - s)^k$ approaches saturation after just `2–4` high-shedding stops ($s \ge 0.50$), confirming that static single-stop rules rapidly lose discriminating power without C&D resets.

![D3 Wash Efficacy vs. Decay Phase Diagram and Unwashed Saturation](../figures/fig20_d3_phase_diagram_wash_decay.png)

- **Parametric Growth of Additive Masking and Green-Farm Washing (`Figure 21`):** Extending Section 4.1 across route lengths $m \in [3, 16]$ and pyramid asymmetry $\nu_{\text{GGP}} / \nu_{\text{fin}} \in [5, 100]$ shows that the masking boundary expands linearly with $m$: longer mixed routes absorb larger `GGP` infection spikes ($3.60\times$ at Section 4.1's $m=4, \nu_{\text{GGP}}/\nu_{\text{fin}}=20$, scaling past $10\times$ for $m \ge 11$) under a smaller additive risk sum. Extending Section 4.2 over convex averaging weights $\theta \in [0, 1]$ and $g \in \{1, 2, 3, 4\}$ clean stops proves that risk underestimation deepens monotonically with $g$ (`-47.5%` illusion at $\theta = 0.5, g = 1$, widening past `-85%` when two or more green farms precede a `GGP` stop at low $\theta$).

![Parametric Sensitivity Domains for Pitfalls 1 and 2](../figures/fig21_pitfall1_pitfall2_parametric_surfaces.png)

- **Epistemic Sign-Reversal Multiplier Surface (`Figure 22`):** Sweeping truth certainty $\alpha \in [0, 1]$ and epistemic disinfection spread $\Delta e_w = e_w^R - e_w^L \in [0.06, 0.44]$ shows that naive right-$\alpha$-cut errors diverge superlinearly in low-$\alpha$, high-indeterminacy corridors (`19.20 vs. 7.20 = 2.67x` at $\alpha = 0.40, \Delta e_w = 0.25$, exceeding `4.0x` when $\Delta e_w \ge 0.35$ and $\alpha \le 0.30$). Panel (b) contrasts `U2a` expected-value blindness (`13.00` independent of $\alpha$, violating $\varepsilon = 16.0$ for all $\alpha < 0.67$) against Proposition 3's monotone dual cut $80 \cdot [1 - L_\alpha(\tilde{e}_w)]$.

![SVNS Epistemic Underestimation Surface and Dual Cut Envelope](../figures/fig22_pitfall3_svns_epistemic_surface.png)

- **Wash-Slot Arc Explosion vs. Set-Partitioning Scaling (`Figure 23`):** Under Proposition 4's repairs, binary arc variables $x_{ij}$ in slot-replicated MILPs grow quadratically as $(n + 1 + |\mathcal{W}|\kappa)(n + |\mathcal{W}|\kappa)$—already `4,970` binary arcs plus $\mathcal{O}(\kappa^2 |\mathcal{W}|^2)$ Big-$M$ wash precedence couplings at $n = 50, |\mathcal{W}| = 5, \kappa = 4$—whereas `A2-CG-SR` Set-Partitioning maintains $\mathcal{O}(n)$ master rows strictly invariant to $\kappa$. Across biosecurity cap $\varepsilon \in (4.5225, 90.0)$, repeated station visits become mandatory and single-node MTZ breaks identically.

![Wash-Slot MILP Scaling vs. Set-Partitioning and MTZ Collapse Regime](../figures/fig23_pitfall4_mtz_vs_bp_scaling.png)
