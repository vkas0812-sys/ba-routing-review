# AGENTS.md — Repository Governance (`vkas0812-sys/ba-routing-review`)

## 1. Git & Pull Request Rules (Human Merge Only)
- **Never push directly to `main`.** All work must go through descriptive feature branches (`feat/...`, `docs/...`, `data/...`, `fix/...`) and Pull Requests.
- **Never merge Pull Requests.** Only the human repository owner (`vkas0812-sys`) reviews and merges PRs.

## 2. Scientific & Bibliographic Integrity (Zero Fabrication)
- **Every cited paper must have a verified DOI or stable archival URL** checked against CrossRef, OpenAlex, or the publisher PDF before entering `references/` or `taxonomy/`.
- **Never fabricate or infer unverified paper claims:** Objectives, constraints, solvers, dataset sizes, and quantitative results coded into `taxonomy/coding_matrix_template.csv` (or its populated table) must be verified from the full-text PDF or verbatim abstract (flagged explicitly as `verified_level = full_text` vs `abstract_only`).
- **Maintain PRISMA 2020 auditability:** Keep raw search exports, screening logs (`included` / `excluded` with exact `EC` reason codes), and deduplication scripts reproducible under `scripts/` and `data/`.

## 3. Cross-Repo Scope Discipline
- Keep `ba-routing-review` strictly focused on the **Systematic Review, Unified Mathematical Taxonomy, and Structural Modeling Critique** paper.
- Solver benchmarks and original formulations belong in `vkas0812-sys/ba-vrp` (Paper 1) and `vkas0812-sys/ba-lrp` (Paper 2); reference them explicitly when citing machine-checked Lean 4 counterexamples or original algorithms.
