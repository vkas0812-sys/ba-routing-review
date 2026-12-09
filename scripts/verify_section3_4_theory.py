#!/usr/bin/env python3
"""Deterministic Builder & Numerical Verifier for Section 3 & Section 4 Theory.

Performs two reproducible checks (zero external dependencies):
  1. Builds taxonomy/master_classification_table.csv (44 rows: 42 verified flagship
     studies across Streams 1-4 + 2 synthesis targets ba_vrp_target & ba_lrp_target)
     directly from taxonomy/wave2_coded_studies.csv, data/wave2_enriched_corpus.csv,
     and taxonomy/core_feed_vrp_deep_matrix.csv.
  2. Uses exact rational arithmetic (fractions.Fraction) to verify all four formal
     modeling pitfall counterexamples and propositions in Section 4.
  3. Optionally audits manuscript/section3_mathematical_taxonomy.md and
     manuscript/section4_formal_modeling_pitfalls.md for 1-to-1 Table 3.3 row
     parity, verified citekeys, and Wave-2 count consistency.

Usage:
    python3 scripts/verify_section3_4_theory.py --build-table
    python3 scripts/verify_section3_4_theory.py --audit-manuscript
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

FLAGSHIP_GROUPS: list[tuple[str, list[str]]] = [
    ("Stream_1_Core_Feed_VRP", [
        "branda2017downstream",
        "amiama2018spatial",
        "guitian2019routing",
        "raba2020reactive",
        "tordecilla2021agile",
        "brekke2022fish",
        "raba2022digital",
        "sriwana2022design",
        "celikdin2023fleet",
        "sessomboon2024pickup",
        "bjelland2025maritime",
        "sessomboon2025multi",
        "buttayothee2026sustainability",
    ]),
    ("Stream_2_Livestock_VRP", [
        "gribkovskaia2006optimization",
        "oppen2010exact",
        "sethanan2016differential",
        "frisk2018route",
        "rahbari2021novel",
        "worasan2022multiproduct",
        "gheisariha2023scheduling",
        "yldrm2026heterogeneous",
    ]),
    ("Stream_3_Vet_Epi_CD", [
        "thakur2017modelling",
        "sterchi2019pig",
        "gebhardt2021sampling",
        "galvis2022modelling",
        "galvis2024role",
        "foroutan2025gis",
        "martinez2025truck",
        "parker2025evaluation",
        "galvis2025mitigating",
    ]),
    ("Stream_4_CrossDomain_Risk", [
        "talarico2015kdissimilar",
        "wang2017biobjective",
        "bahri2018generic",
        "zhang2018biobjective",
        "gamchi2020novel",
        "sun2020fuzzy",
        "gholamian2021hybridization",
        "ghosh2023closed",
        "hassanpour2023infectious",
        "wang2023routing",
        "feyzli2025sustainable",
        "jiang2026multimodal",
    ]),
]

U2_SUBTYPE_BY_CITEKEY = {
    "sun2020fuzzy": "U2a (Pre-Defuzz)",
    "gholamian2021hybridization": "U2a (Interactive)",
    "szmelterjarosz2021neutrosophic": "U2a (Pre-Defuzz)",
    "ghosh2023closed": "U2a (Avg Eq.1)",
    "feyzli2025sustainable": "U2a (Chance-TFN)",
    "bahri2018generic": "U2c (In-Solver)",
    "zandieh2023comprehensive": "U2c (Type-2)",
    "jiang2026multimodal": "U2c (In-Solver)",
}

SYNTHESIS_TARGETS: list[dict[str, str]] = [
    {
        "stream_group": "Target_Synthesis",
        "citekey": "ba_vrp_target",
        "year": "2026",
        "doi": "companion:vkas0812-sys/ba-vrp",
        "domain_species": "Swine_Feed (V_small)",
        "axis1_dynamics": "D3",
        "axis2_architecture": "N3",
        "axis3_risk_obj": "O2",
        "axis4_uncertainty": "U2b (Alpha-Cut)",
        "multi_depot": "yes",
        "hetero_fleet": "yes",
        "multi_compartment": "yes",
        "time_windows": "yes",
        "road_access_vsmall": "yes",
        "cd_wash": "yes",
        "split_delivery": "no",
        "exact_or_approx": "both",
        "solution_method": "Exact A2-Profile + A2-Beam-VRP + Lean 4",
        "verified_level": "companion_target",
    },
    {
        "stream_group": "Target_Synthesis",
        "citekey": "ba_lrp_target",
        "year": "2026",
        "doi": "companion:vkas0812-sys/ba-lrp",
        "domain_species": "Swine_Feed (Siting)",
        "axis1_dynamics": "D3",
        "axis2_architecture": "N4",
        "axis3_risk_obj": "O2",
        "axis4_uncertainty": "U2b (Alpha-Cut)",
        "multi_depot": "yes",
        "hetero_fleet": "yes",
        "multi_compartment": "yes",
        "time_windows": "yes",
        "road_access_vsmall": "yes",
        "cd_wash": "yes",
        "split_delivery": "no",
        "exact_or_approx": "both",
        "solution_method": "A2-CG-SR Branch-and-Price + A2-CG-Beam",
        "verified_level": "companion_target",
    },
]

MASTER_FIELDNAMES = [
    "stream_group", "citekey", "year", "doi", "domain_species",
    "axis1_dynamics", "axis2_architecture", "axis3_risk_obj", "axis4_uncertainty",
    "multi_depot", "hetero_fleet", "multi_compartment", "time_windows",
    "road_access_vsmall", "cd_wash", "split_delivery",
    "exact_or_approx", "solution_method", "verified_level",
]

NON_WAVE2_ALLOWED_REFS = {
    "ba_vrp_target", "ba_lrp_target", "ba-vrp", "ba-lrp",
    "lai1993possibilistic", "liu2002expected", "zimmermann1978", "jimenez2007linear",
    "miller1960integer", "solomon1987", "desrochers1992", "jepsen2008subset",
    "mavrotas2009effective", "page2021prisma",
}


def build_master_classification_table(repo: Path) -> list[dict[str, str]]:
    w2_rows = list(csv.DictReader((repo / "taxonomy/wave2_coded_studies.csv").open(encoding="utf-8")))
    cf_rows = list(csv.DictReader((repo / "taxonomy/core_feed_vrp_deep_matrix.csv").open(encoding="utf-8")))

    w2_by_key = {r["citekey"]: r for r in w2_rows}
    cf_by_key = {r["citekey"]: r for r in cf_rows}

    out_rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for group_name, keys in FLAGSHIP_GROUPS:
        for ck in keys:
            if ck not in w2_by_key:
                raise KeyError(f"Flagship citekey {ck!r} not found in taxonomy/wave2_coded_studies.csv")
            if ck in seen:
                raise ValueError(f"Duplicate flagship citekey {ck!r}")
            seen.add(ck)
            r = w2_by_key[ck]
            cf = cf_by_key.get(ck)
            road_access = (
                "yes" if (cf and cf["road_access_vsmall"].startswith("yes"))
                else ("no" if cf else "unspecified_in_abstract")
            )
            ax4 = U2_SUBTYPE_BY_CITEKEY.get(ck, r["axis4_uncertainty"])
            out_rows.append({
                "stream_group": group_name,
                "citekey": ck,
                "year": r["year"],
                "doi": r["doi"],
                "domain_species": r["domain_species"],
                "axis1_dynamics": r["axis1_dynamics"],
                "axis2_architecture": r["axis2_architecture"],
                "axis3_risk_obj": r["axis3_risk_obj"],
                "axis4_uncertainty": ax4,
                "multi_depot": r["multi_depot"],
                "hetero_fleet": r["hetero_fleet"],
                "multi_compartment": r["multi_compartment"],
                "time_windows": r["time_windows"],
                "road_access_vsmall": road_access,
                "cd_wash": r["cd_wash"],
                "split_delivery": r["split_delivery"],
                "exact_or_approx": r["exact_or_approx"],
                "solution_method": r["solution_method"],
                "verified_level": r["verified_level"],
            })

    out_rows.extend(SYNTHESIS_TARGETS)
    out_path = repo / "taxonomy/master_classification_table.csv"
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MASTER_FIELDNAMES)
        w.writeheader()
        w.writerows(out_rows)
    assert len(out_rows) == 44, len(out_rows)
    print(f"Master classification table written ({len(out_rows)} rows: 42 studies + 2 targets) -> {out_path}")
    return out_rows


def verify_pitfall_counterexamples() -> dict:
    # ------------------------------------------------------------------
    # Pitfall 1: Additive Risk Masking (Sum-vs-Max Catastrophe Failure)
    # Tour P_mask: 0 -> F1(s=0.80,nu=5) -> F2(s=0,nu=100) -> F3(s=0,nu=5) -> F4(s=0,nu=5) -> 0
    # Decay factor per leg: exp(-lambda * d) = 9/10
    # ------------------------------------------------------------------
    decay = Fraction(9, 10)
    s1 = Fraction(4, 5)  # 0.80
    nu = [None, Fraction(5), Fraction(100), Fraction(5), Fraction(5)]

    def alg_sum(rho_arr: Fraction, s: Fraction) -> Fraction:
        return s + (1 - s) * rho_arr

    rho_dep_1 = alg_sum(Fraction(0), s1)        # 0.80
    rho_arr_2 = decay * rho_dep_1               # 0.72
    rho_arr_3 = decay * rho_arr_2               # 0.648 (s2=0)
    rho_arr_4 = decay * rho_arr_3               # 0.5832 (s3=0)

    r_mask = [
        nu[1] * Fraction(0),
        nu[2] * rho_arr_2,
        nu[3] * rho_arr_3,
        nu[4] * rho_arr_4,
    ]
    assert len(r_mask) == 4
    sum_mask = sum(r_mask)
    omega_mask = max(r_mask)

    r_safe = [Fraction(20), Fraction(20), Fraction(20), Fraction(20)]
    assert len(r_safe) == 4
    sum_safe = sum(r_safe)
    omega_safe = max(r_safe)

    assert rho_arr_2 == Fraction(18, 25)        # 0.72
    assert r_mask[1] == Fraction(72)            # 72.00 (F2 GGP spike)
    assert r_mask[2] == Fraction(81, 25)        # 3.24 (F3)
    assert r_mask[3] == Fraction(729, 250)      # 2.916 (F4)
    assert sum_mask == Fraction(19539, 250)     # 78.156
    assert sum_mask < sum_safe                  # 78.156 < 80.00 (additive picks masked tour!)
    assert omega_mask == Fraction(72)
    assert omega_safe == Fraction(20)
    assert omega_mask > omega_safe              # 72.00 > 20.00 (3.6x catastrophic peak!)

    # ------------------------------------------------------------------
    # Pitfall 2: Non-Monotone "Green-Farm Washing" Bug
    # s1=0.85 (Red), s2=0.05 (Green, nu2=10), s3=0 (GGP, nu3=100), delta_w=0.10, cap=50
    # ------------------------------------------------------------------
    s_red = Fraction(17, 20)    # 0.85
    s_green = Fraction(1, 20)   # 0.05
    theta = Fraction(1, 2)      # convex combination weight 0.5
    delta_w = Fraction(1, 10)   # residual 0.10 after C&D
    eps_cap = Fraction(50)

    # Naive 1: Memoryless reset rho_dep = s_j -> 0.85 -> 0.05 (94.12% fake wash)
    # Naive 2: Convex average rho_dep = 0.5*rho_arr + 0.5*s_j starting from rho_arr(F2)=0.85
    rho_dep_2_convex = theta * s_red + (1 - theta) * s_green  # 0.45
    r_f3_convex = 100 * rho_dep_2_convex                      # 45.0 <= 50
    assert rho_dep_2_convex == Fraction(9, 20)
    assert rho_dep_2_convex < s_red
    assert r_f3_convex <= eps_cap

    # Repaired algebraic sum without wash: 0 -> F1 -> F2 -> F3
    rho_dep_2_alg = alg_sum(s_red, s_green)                   # 0.8575
    r_f3_alg_nowash = 100 * rho_dep_2_alg                     # 85.75 > 50 (infeasible!)
    assert rho_dep_2_alg == Fraction(343, 400)
    assert rho_dep_2_alg >= max(s_red, s_green)
    assert r_f3_alg_nowash > eps_cap

    # Repaired algebraic sum WITH wash: 0 -> F1 -> w -> F2 -> F3
    rho_after_w = delta_w * s_red                             # 0.085
    r_f2_washed = 10 * rho_after_w                            # 0.85
    rho_dep_2_washed = alg_sum(rho_after_w, s_green)          # 0.13075
    r_f3_washed = 100 * rho_dep_2_washed                      # 13.075 <= 50
    assert rho_after_w == Fraction(17, 200)
    assert r_f2_washed == Fraction(17, 20)
    assert rho_dep_2_washed == Fraction(523, 4000)
    assert r_f3_washed == Fraction(523, 40) <= eps_cap

    # ------------------------------------------------------------------
    # Pitfall 3: Right alpha-Cut Sign-Reversal Trap on C&D Effectiveness
    # e_tilde = (0.70, 0.85, 0.95), alpha = 0.40, rho_arr = 0.80, nu = 100, cap = 16.0
    # ------------------------------------------------------------------
    eL, eM, eR = Fraction(70, 100), Fraction(85, 100), Fraction(95, 100)
    alpha = Fraction(2, 5)      # 0.40
    rho_arr_w = Fraction(4, 5)  # 0.80
    nu_post = Fraction(100)
    cap_p3 = Fraction(16)

    u_alpha_e = eR - alpha * (eR - eM)          # 0.91 -> naive delta = 0.09
    delta_naive = 1 - u_alpha_e
    risk_naive = nu_post * delta_naive * rho_arr_w

    dL, dM, dR = 1 - eR, 1 - eM, 1 - eL         # (0.05, 0.15, 0.30)
    delta_true = dR - alpha * (dR - dM)         # 0.24 = 1 - L_alpha(e)
    risk_true = nu_post * delta_true * rho_arr_w

    assert delta_naive == Fraction(9, 100)
    assert risk_naive == Fraction(36, 5)        # 7.20 <= 16.0
    assert delta_true == Fraction(24, 100)
    assert risk_true == Fraction(96, 5)         # 19.20 > 16.0
    assert risk_true / risk_naive == Fraction(8, 3)

    omega_L = nu_post * dL * rho_arr_w          # 4.00
    omega_M = nu_post * dM * rho_arr_w          # 12.00
    omega_R = nu_post * dR * rho_arr_w          # 24.00
    assert (omega_L, omega_M, omega_R) == (Fraction(4), Fraction(12), Fraction(24))

    # ------------------------------------------------------------------
    # Pitfall 4: Single-Node MTZ Collapse Under Repeated C&D Visits
    # Uniform travel=1, farm service=0, wash service=1:
    # 0(t=0) -> F1(t=1 in [1,2]) -> w(arr=2,dep=3) -> F2(t=4 in [4,5])
    #        -> F3(t=5 in [5,6]) -> w(arr=6,dep=7) -> F4(t=8 in [8,9]) -> 0(t=9)
    # ------------------------------------------------------------------
    t_f1 = 0 + 1
    t_w1_arr, t_w1_dep = t_f1 + 1, t_f1 + 2
    t_f2 = t_w1_dep + 1
    t_f3 = t_f2 + 1
    t_w2_arr, t_w2_dep = t_f3 + 1, t_f3 + 2
    t_f4 = t_w2_dep + 1
    t_end = t_f4 + 1
    assert (t_f1, t_w1_arr, t_w1_dep, t_f2, t_f3, t_w2_arr, t_w2_dep, t_f4, t_end) == (1, 2, 3, 4, 5, 6, 7, 8, 9)
    assert 1 <= t_f1 <= 2 and 4 <= t_f2 <= 5 and 5 <= t_f3 <= 6 and 8 <= t_f4 <= 9
    delta_4 = Fraction(1, 20)   # 0.05
    s_r1, s_r3 = Fraction(9, 10), Fraction(9, 10)
    eps_4 = Fraction(10)

    rho_w1 = delta_4 * s_r1                     # 0.045
    risk_f2 = 100 * rho_w1                      # 4.50 <= 10
    rho_dep_f3 = alg_sum(rho_w1, s_r3)          # 0.90 + 0.10*0.045 = 0.9045
    rho_w2 = delta_4 * rho_dep_f3               # 0.045225
    risk_f4 = 100 * rho_w2                      # 4.5225 <= 10

    assert risk_f2 == Fraction(9, 2)            # 4.50
    assert rho_dep_f3 == Fraction(1809, 2000)   # 0.9045
    assert risk_f4 == Fraction(1809, 400)       # 4.5225
    assert risk_f2 <= eps_4 and risk_f4 <= eps_4
    assert 100 * s_r1 > eps_4                   # Skipping either wash yields 90.0 > 10.0

    res = {
        "pitfall1_sum_mask": float(sum_mask),
        "pitfall1_omega_mask": float(omega_mask),
        "pitfall1_sum_safe": float(sum_safe),
        "pitfall1_omega_safe": float(omega_safe),
        "pitfall2_convex_rho2": float(rho_dep_2_convex),
        "pitfall2_alg_rho2_nowash": float(rho_dep_2_alg),
        "pitfall2_washed_rf3": float(r_f3_washed),
        "pitfall3_delta_naive": float(delta_naive),
        "pitfall3_risk_naive": float(risk_naive),
        "pitfall3_delta_true": float(delta_true),
        "pitfall3_risk_true": float(risk_true),
        "pitfall4_risk_f2": float(risk_f2),
        "pitfall4_risk_f4": float(risk_f4),
    }
    print("PITFALL NUMERICAL VERIFICATION PASSED:", res)
    return res


def audit_manuscripts(repo: Path, master_rows: list[dict[str, str]]) -> None:
    w2_keys = {r["citekey"] for r in csv.DictReader((repo / "taxonomy/wave2_coded_studies.csv").open(encoding="utf-8"))}
    valid_refs = w2_keys | NON_WAVE2_ALLOWED_REFS

    sec3_path = repo / "manuscript/section3_mathematical_taxonomy.md"
    sec4_path = repo / "manuscript/section4_formal_modeling_pitfalls.md"
    for p in (sec3_path, sec4_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing manuscript file: {p}")

    sec3_txt = sec3_path.read_text(encoding="utf-8")
    sec4_txt = sec4_path.read_text(encoding="utf-8")

    # Verify every citekey-like backtick identifier `[a-z]+[0-9]{4}[a-z]+` exists in wave2_coded_studies or allowlist across section1..section6
    citekey_pat = re.compile(r"`([a-z]+[0-9]{4}[a-z]+)`")
    section_files = [
        ("section1", repo / "manuscript/section1_introduction.md"),
        ("section2", repo / "manuscript/section2_prisma_and_bibliometrics.md"),
        ("section3", sec3_path),
        ("section4", sec4_path),
        ("section5", repo / "manuscript/section5_algorithmic_synthesis.md"),
        ("section6", repo / "manuscript/section6_emerging_markets_and_agenda.md"),
    ]
    for label, p in section_files:
        if not p.exists():
            continue
        found = set(citekey_pat.findall(p.read_text(encoding="utf-8")))
        unknown = found - valid_refs
        assert not unknown, f"Unknown citekeys in {label}: {unknown}"

    # Verify Table 3.3 in section3 contains all 44 rows from master_classification_table.csv in exact order
    master_keys = [r["citekey"] for r in master_rows]
    in_t33 = False
    table_lines = []
    for line in sec3_txt.splitlines():
        if line.startswith("### Table 3.3"):
            in_t33 = True
            continue
        if in_t33:
            if line.startswith("### Cross-Stream Synthesis"):
                break
            if line.startswith("| ") and any(f"`{k}`" in line for k in master_keys):
                table_lines.append(line)
    assert len(table_lines) == 44, f"Expected 44 rows in Table 3.3 of section3, found {len(table_lines)}"
    for expected_row, line in zip(master_rows, table_lines):
        ck = expected_row["citekey"]
        assert f"`{ck}`" in line, f"Row order mismatch: expected {ck} in {line}"
        assert expected_row["axis1_dynamics"] in line, f"Axis1 mismatch for {ck}: {expected_row['axis1_dynamics']}"
        assert expected_row["axis2_architecture"] in line, f"Axis2 mismatch for {ck}: {expected_row['axis2_architecture']}"
        assert expected_row["axis3_risk_obj"] in line, f"Axis3 mismatch for {ck}: {expected_row['axis3_risk_obj']}"

    # Verify primary corpus reconciliation totals
    w2_all = list(csv.DictReader((repo / "taxonomy/wave2_coded_studies.csv").open(encoding="utf-8")))
    enr_all = {r["doi"]: r for r in csv.DictReader((repo / "data/wave2_enriched_corpus.csv").open(encoding="utf-8"))}
    primary = [r for r in w2_all if enr_all[r["doi"]]["study_role"] != "Prior_Review"]
    assert len(w2_all) == 87 and len(primary) == 83
    assert Counter(r["axis1_dynamics"] for r in primary)["D3"] == 6
    assert sum(1 for r in primary if enr_all[r["doi"]]["study_role"] != "Vet_Epi_CD_Calib" and r["axis1_dynamics"] == "D3") == 0

    print("MANUSCRIPT AUDIT PASSED: 44/44 Table 3.3 rows synced 1-to-1, 0 unknown citekeys, Wave-2 counts verified.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    parser.add_argument("--build-table", action="store_true", help="Build taxonomy/master_classification_table.csv")
    parser.add_argument("--audit-manuscript", action="store_true", help="Audit section3 & section4 markdown consistency")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    master_rows = build_master_classification_table(repo) if (args.build_table or args.audit_manuscript) else []
    verify_pitfall_counterexamples()
    if args.audit_manuscript:
        audit_manuscripts(repo, master_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
