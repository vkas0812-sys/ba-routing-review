# Manuscript Outline (6-Section Q1 Systematic Review & Tutorial)

**Working Title:** *Biosecurity-Aware Vehicle Routing and Location-Routing in Livestock and Animal-Feed Supply Chains: A Systematic Review, Unified Mathematical Taxonomy, and Structural Modeling Critique*

---

## Section 1 — Introduction & Motivation (~1,500 words)
- **1.1 Epidemiological & Economic Stakes:** Feed and livestock trucks as indirect contact vectors (9.2%–12% of between-farm swine infections; mandatory 100% herd culling under ASF/FMD/HPAI).
- **1.2 The Community Divide:** Why OR feed-VRP models optimize cost without pathogen dynamics while veterinary epidemiology models simulate C&D rerouting without exact mathematical optimization.
- **1.3 Comparison Against Prior Reviews:** Concise table contrasting Rodríguez et al. (2014), Ostermeier et al. (2021), Cislaghi et al. (2023), and Bublik & Hess (2026) to prove the exact theoretical niche.
- **1.4 Research Questions & Contributions:** Summary of the 4-axis taxonomy, 4 formal formulation pitfalls, algorithmic synthesis, and emerging-market agenda.

## Section 2 — PRISMA 2020 Methodology & Bibliometric Landscape (~1,500 words)
- **2.1 Search Strategy & 4 Integrated Streams:** Scopus, WoS, and OpenAlex Boolean strings (`S1–S4`), eligibility criteria (`IC1–IC4`, `EC1–EC4`), and PRISMA 2020 flow diagram.
- **2.2 Bibliometric Profile (2005–2026):** Publication surge post-2018 ASF wave, venue split (OR/IE vs. Veterinary Medicine), species/commodity coverage (swine, poultry, cattle, aquaculture, infectious waste), and geographic skew (EU/US vs. Asia-Pacific).

## Section 3 — Unified 4-Axis Mathematical Taxonomy (~3,000 words)
- **3.1 Axis 1 — Contamination & Transmission Dynamics:** Memoryless static arc risk ($R_{ij}$) vs. static visit-order priority ($g_i$) vs. continuous path-dependent carryover ($\rho_{j} = s_j + (1-s_j)\rho_{\text{arr}}$, decay $e^{-\lambda d_{ij}}$, imperfect C&D $\rho_w = \delta_w \rho_{\text{arr}}$, dirty-depot blocking $z$).
- **3.2 Axis 2 — Network & Facility Architecture:** Single/multi-depot feed VRP & MCVRP, Fixed-Station Biosecure VRP ($y_w = \bar{y}$), Endogenous C&D / Transfer-Hub LRP ($y_w \in \{0,1\}$), Multi-Trip & Multi-Period / IRP extensions.
- **3.3 Axis 3 — Risk Functional & Multi-Objective Trade-offs:** Additive sum ($\sum R$), catastrophe-avoiding Min–Max bottleneck ($\Omega = \max R$), CVaR/tail risk, and joint infection probability ($1 - \prod (1 - p_e)$).
- **3.4 Axis 4 — Uncertainty & Defuzzification Paradigms:** Deterministic vs. Stochastic/Robust vs. Fuzzy/Neutrosophic $(T,I,F)$ — explicit contrast between **pre-defuzzification** (average/PERT vs. conservative right $\alpha$-cut + ex-post TFN spread audit) and **post-defuzzification / in-solver fuzzy dominance**.
- **3.5 Master Classification Tables:** Synthesized comparative matrices across Streams 1–4.

## Section 4 — Structural Modeling Critique: Four Formal Formulation Pitfalls (~2,500 words)
*Signature theoretical section elevating the paper from descriptive survey to tutorial-grade critique:*
- **Pitfall 1 — Additive Risk Masking (`Sum-vs-Max` Failure):** Counterexample showing how $\min \sum R_{ij}$ approves catastrophic red-to-clean arcs masked by long low-risk legs, and formal repair via bottleneck $\Omega = \max R$.
- **Pitfall 2 — Non-Monotone "Green-Farm Washing" Bug:** Counterexample showing how convex-combination or average contamination updates let a truck "dilute" contamination by visiting a clean farm; formal repair via algebraic-sum accumulation $\rho \oplus s = s + (1-s)\rho$.
- **Pitfall 3 — Right $\alpha$-Cut Sign-Reversal Trap on C&D Efficacy:** Proof that applying a conservative upper $\alpha$-cut directly to wash *effectiveness* $\tilde{e}_h$ yields an *optimistic* (unsafe) bound, whereas mapping $\tilde{\delta}_h = 1 - \tilde{e}_h$ (residual contamination) restores conservatism.
- **Pitfall 4 — MTZ Subtour & Node-Revisit Collapse under Shared C&D Stations:** Demonstration of how single-node MTZ constraints forbid multi-visit/repeated washing at shared stations $w \in W$, and formal repair via virtual wash-slot copies or ESPPRC / Set-Partitioning path formulations.

## Section 5 — Algorithmic Synthesis & Cross-Domain Solution Transfer (~2,500 words)
- **5.1 Exact Formulations & Tractability Boundaries:** Compact arc-flow MILP LP-gap collapse vs. Set-Partitioning / ESPPRC pricing, route-skyline pruning, tight-fleet `TC-Exact` / meet-in-the-middle joins, and Branch-and-Price with Subset-Row cuts (`BA-LRP` station-coupling gap).
- **5.2 Multi-Objective Frontier Generation:** Pitfalls of single-point scalarization (TOPSIS/NGP/weighted sum), fixed-grid `A0` weak dominance, weighted `A1` $\theta$-scaling distortion, and zero-MILP exact Pareto profile joins vs. scalable matheuristics (`A2-Beam-VRP`, ALNS, VNS, NSGA-II).
- **5.3 Benchmark & Verification Standards:** Why the field needs standardized biosecure benchmark suites, independent zero-import validators, and formal proof-carrying verification (Lean 4).

## Section 6 — Emerging-Market Biosecurity Agenda & Open Research Problems (~1,500 words)
- **6.1 Western Bulk-Silo Models vs. Emerging-Market Realities:** Smallholder + integrated 3F networks, narrow rural road access ($V_{\text{small}}$), mixed bagged/bulk multi-compartment trucks, and scarce shared C&D infrastructure.
- **6.2 Seven Open Research Directions:**
  1. Endogenous multi-period C&D station location-routing under epidemic waves.
  2. Spatially correlated & real-time telemetry-driven epistemic risk updating.
  3. Exact Branch-and-Price with continuous path-dependent nonlinear contamination states.
  4. Coupling multi-day epidemiological S–I transmission feedback with daily routing.
  5. Game-theoretic & cost-sharing contracts for shared provincial C&D hubs.
  6. Multi-compartment cross-contamination & medicated-feed flush sequencing.
  7. Standardized open-source biosecurity VRP/LRP benchmark library.
