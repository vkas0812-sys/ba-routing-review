# Four Formal Structural Modeling Pitfalls in Biosecurity-Aware Routing

> **Extended Manuscript Section & Numerical Verification:** Full derivations, Propositions 1–4, worked numerical counterexamples, and solver implications appear in [`manuscript/section4_formal_modeling_pitfalls.md`](../manuscript/section4_formal_modeling_pitfalls.md), with exact rational arithmetic assertions verified in [`scripts/verify_section3_4_theory.py`](../scripts/verify_section3_4_theory.py).

This document specifies the **four recurring mathematical formulation pitfalls** critiqued in Section 4 of the review manuscript, together with minimal counterexamples and formal repairs (machine-checked in Lean 4 in companion repositories `vkas0812-sys/ba-vrp` and `vkas0812-sys/ba-lrp`).

---

## Pitfall 1 — Additive Risk Masking (`Sum-vs-Max` Catastrophe Failure)

- **Naive Formulation:** Minimizes total route exposure $\min \sum_{(i,j) \in E} R_{ij} x_{ij}$.
- **Failure Mechanism:** Because viral incursion into a single clean breeding farm triggers 100% herd culling, risk is **non-compensatory**. Under $\sum R_{ij}$, a route containing one catastrophic arc ($R = 90$) plus three ultra-clean arcs ($R = 1, 1, 1$; sum $= 93$) strictly beats a uniformly safe route with four moderate arcs ($R = 25, 25, 25, 25$; sum $= 100$).
- **Formal Repair:** Replace additive exposure with the **catastrophe-avoiding bottleneck objective** $\Omega(x) = \max_{(i,j): x_{ij}=1} R_{ij}(\rho_i)$ paired with exact hard caps $\Omega(x) \le \varepsilon$.

---

## Pitfall 2 — Non-Monotone "Green-Farm Washing" Bug

- **Naive Formulation:** Updates vehicle contamination after visiting farm $j$ via a weighted/convex average $\rho_j = \theta \rho_{\text{arr}} + (1 - \theta) s_j$ (or resets contamination to the last visited node's risk tier $s_j$).
- **Failure Mechanism:** Whenever a contaminated truck ($\rho_{\text{arr}} = 0.80$) visits a clean ("green") farm ($s_j = 0.10$), a convex-combination update **strictly lowers** truck contamination ($\rho_j < \rho_{\text{arr}}$), creating a perverse mathematical incentive for the optimizer to **"wash" a dirty truck by infecting a clean farm** rather than paying for a C&D wash detour!
- **Formal Repair:** Enforce **monotone, bounded algebraic-sum accumulation**:
  $$\rho_j = \rho_{\text{arr}} \oplus s_j = s_j + (1 - s_j)\,\rho_{\text{arr}} \in [\max(\rho_{\text{arr}}, s_j),\, 1]$$
  so visiting *any* farm with $s_j \ge 0$ can never reduce truck contamination; only transit decay ($e^{-\lambda d_{ij}}$) and explicit C&D station attenuation ($\rho_w = \delta_w \rho_{\text{arr}}$, $\delta_w \in (0,1)$) can reduce $\rho$.

---

## Pitfall 3 — Right $\alpha$-Cut Sign-Reversal Trap on C&D Effectiveness

- **Naive Formulation:** Applies a uniform conservative upper $\alpha$-cut $U_\alpha(\tilde{z}) = z^R - \alpha(z^R - z^M)$ directly to *all* uncertain parameters, including fuzzy C&D wash **effectiveness** $\tilde{e}_h = (e_h^L, e_h^M, e_h^R)$.
- **Failure Mechanism:** Higher effectiveness $e_h$ means *less* post-wash contamination. Taking the upper $\alpha$-cut $U_\alpha(\tilde{e}_h) \in [e_h^M, e_h^R]$ therefore assumes an **optimistic** wash performance, *underestimating* residual viral carryover!
- **Formal Repair:** Parameterize washing strictly by **residual contamination fraction** $\tilde{\delta}_h = 1 - \tilde{e}_h = (1 - e_h^R,\; 1 - e_h^M,\; 1 - e_h^L)$ before applying the right $\alpha$-cut $U_\alpha(\tilde{\delta}_h) = \delta_h^R - \alpha(\delta_h^R - \delta_h^M) = 1 - L_\alpha(\tilde{e}_h)$, and pair pre-MIP crispification with an **ex-post 3-point TFN spread audit** $[\Omega_L, \Omega_M, \Omega_R]$ across $\alpha \in [0, 1]$.

---

## Pitfall 4 — MTZ Subtour & Node-Revisit Collapse Under Shared C&D Wash Stations

- **Naive Formulation:** Models each physical C&D station $w \in W$ as a single graph vertex inside a compact arc-flow MILP with Miller–Tucker–Zemlin (MTZ) arrival-time or load subtour-elimination constraints $u_j \ge u_i + q_j - M(1 - x_{ij})$.
- **Failure Mechanism:** A single physical station $w$ visited twice on the same route (e.g., `depot → red1 → w → red2 → w → depot`) or concurrently by multiple trucks creates a directed cycle passing through $w$, making standard single-node MTZ constraints infeasible or collapsing vehicle-specific time/contamination states.
- **Formal Repair:** Either (a) expand each physical station $w \in W$ into slot-indexed virtual wash copies $w^{(1)}, \dots, w^{(\text{ws\_cap})}$ in the operational arc-flow specification, or (b) lift all nonlinear path-dependent contamination and multi-wash dynamics into a **Set-Partitioning / ESPPRC route formulation** ($x_r \in \{0,1\}$) where each elementary route column $r$ tracks exact visit counts $w_{hr}$ without MTZ distortion.
