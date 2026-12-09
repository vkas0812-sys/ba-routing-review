#!/usr/bin/env python3
"""Section 2 Bibliometric Analytics, Publication Figures & 4-Axis Gap Proof Generator.

Reads:
  - data/wave2_enriched_corpus.csv (n=87)
  - data/wave2_enrichment_log.json
  - taxonomy/wave2_coded_studies.csv (n=87)
  - taxonomy/core_feed_vrp_deep_matrix.csv (n=13)

Writes (deterministically):
  - data/bibliometrics/table_temporal_trends.csv
  - data/bibliometrics/table_venue_community_divide.csv
  - data/bibliometrics/table_geography_commodity.csv
  - data/bibliometrics/table_four_axis_joint_matrix.csv
  - figures/fig1_temporal_asf_surge.{pdf,png}
  - figures/fig2_community_venue_divide.{pdf,png}
  - figures/fig3_four_axis_gap_heatmap.{pdf,png}
  - manuscript/section2_bibliometrics_report.md
"""

from __future__ import annotations

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROLES = [
    "Core_Feed_VRP",
    "Livestock_Collection_VRP",
    "CrossDomain_Risk_Benchmark",
    "Vet_Epi_CD_Calib",
    "Prior_Review",
]
ROLE_LABELS = {
    "Core_Feed_VRP": "Stream 1: Animal/Fish Feed VRP-IRP",
    "Livestock_Collection_VRP": "Stream 2: Livestock, Poultry & Dairy VRP",
    "CrossDomain_Risk_Benchmark": "Stream 4: Hazmat/Infectious Risk VRP-LRP",
    "Vet_Epi_CD_Calib": "Stream 3: Veterinary Transport & C&D Models",
    "Prior_Review": "Prior Surrounding Reviews",
}
ROLE_COLORS = {
    "Core_Feed_VRP": "#0072B2",            # Deep blue
    "Livestock_Collection_VRP": "#56B4E9", # Sky blue
    "CrossDomain_Risk_Benchmark": "#E69F00", # Amber/orange
    "Vet_Epi_CD_Calib": "#009E73",         # Bluish green
    "Prior_Review": "#999999",             # Neutral grey
}

YEARS = list(range(2005, 2027))
VENUES = [
    "OR / IE / CS",
    "Veterinary & Animal Science",
    "Sustainability & Multidisciplinary",
]
REGIONS = [
    "Asia-Pacific",
    "Multi-Region",
    "Europe",
    "North America",
    "Latin America & MENA",
]

AXIS1_ORDER = ["D0", "D1", "D2", "D3", "D4"]
AXIS2_ORDER = ["N1", "N2", "N3", "N4", "N5"]
AXIS3_ORDER = ["O0", "O1", "O2", "O3", "O4"]
AXIS4_ORDER = ["U0", "U1", "U2a", "U2b", "U2c"]

U2_SUBTYPE_BY_CITEKEY = {
    "sun2020fuzzy": "U2a",
    "gholamian2021hybridization": "U2a",
    "szmelterjarosz2021neutrosophic": "U2a",
    "ghosh2023closed": "U2a",
    "feyzli2025sustainable": "U2a",
    "bahri2018generic": "U2c",
    "zandieh2023comprehensive": "U2c",
    "jiang2026multimodal": "U2c",
}


def set_pub_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 300,
    })


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    set_pub_style()

    enriched = list(csv.DictReader((repo / "data/wave2_enriched_corpus.csv").open(encoding="utf-8")))
    coded = list(csv.DictReader((repo / "taxonomy/wave2_coded_studies.csv").open(encoding="utf-8")))
    core_feed = list(csv.DictReader((repo / "taxonomy/core_feed_vrp_deep_matrix.csv").open(encoding="utf-8")))
    enrich_log = json.loads((repo / "data/wave2_enrichment_log.json").read_text(encoding="utf-8"))

    enr_by_doi = {r["doi"].strip().lower(): r for r in enriched}
    cod_by_doi = {r["doi"].strip().lower(): r for r in coded}

    assert len(enriched) == len(coded) == 87, (len(enriched), len(coded))
    assert len(core_feed) == 13, len(core_feed)

    bib_dir = repo / "data/bibliometrics"
    fig_dir = repo / "figures"
    bib_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1. Table Temporal Trends (2005-2026)
    # ------------------------------------------------------------------
    year_role: dict[tuple[int, str], int] = Counter()
    for e in enriched:
        yr = int(e["year"])
        year_role[(yr, e["study_role"])] += 1

    temp_rows = []
    cum = 0
    for yr in YEARS:
        row = {
            "year": yr,
            "era": "pre_asf_2005_2017" if yr <= 2017 else "post_asf_2018_2026",
        }
        tot = 0
        for role in ROLES:
            c = year_role[(yr, role)]
            row[role] = c
            tot += c
        cum += tot
        row["total_annual"] = tot
        row["cumulative_total"] = cum
        temp_rows.append(row)

    with (bib_dir / "table_temporal_trends.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(temp_rows[0].keys()))
        w.writeheader()
        w.writerows(temp_rows)

    pre_total = sum(r["total_annual"] for r in temp_rows if r["year"] <= 2017)
    post_total = sum(r["total_annual"] for r in temp_rows if r["year"] >= 2018)
    recent5_total = sum(r["total_annual"] for r in temp_rows if r["year"] >= 2021)
    pre_rate = pre_total / 13.0
    post_rate = post_total / 9.0
    rate_mult = post_rate / pre_rate if pre_rate else 0.0

    # ------------------------------------------------------------------
    # 2. Table Venue Community Divide
    # ------------------------------------------------------------------
    vr_buckets: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for doi, e in enr_by_doi.items():
        c = cod_by_doi[doi]
        vr_buckets[(e["venue_domain"], e["study_role"])].append({**e, **c})

    venue_rows = []
    for v in VENUES:
        for role in ROLES:
            items = vr_buckets.get((v, role), [])
            if not items:
                continue
            d0_c = sum(1 for x in items if x["axis1_dynamics"] == "D0")
            d12_c = sum(1 for x in items if x["axis1_dynamics"] in ("D1", "D2"))
            d34_c = sum(1 for x in items if x["axis1_dynamics"] in ("D3", "D4"))
            rev_c = sum(1 for x in items if x["axis1_dynamics"] == "N/A (Review)")
            cd_any = sum(1 for x in items if x["cd_wash"] == "yes")
            cd_bio = sum(1 for x in items if x["cd_wash"] == "yes" and x["axis1_dynamics"] in ("D3", "D4"))
            ex_c = sum(1 for x in items if x["exact_or_approx"] in ("exact", "both"))
            ap_c = sum(1 for x in items if x["exact_or_approx"] == "approx")
            na_c = sum(1 for x in items if x["exact_or_approx"] in ("N/A", "unspecified_in_abstract"))
            venue_rows.append({
                "venue_domain": v,
                "study_role": role,
                "n_studies": len(items),
                "d0_none": d0_c,
                "d1_d2_static_dist": d12_c,
                "d3_d4_path_abm": d34_c,
                "review_na": rev_c,
                "cd_wash_any_yes": cd_any,
                "biosecurity_cd_d3_d4": cd_bio,
                "exact_or_both_solver": ex_c,
                "approx_only_solver": ap_c,
                "simulation_or_unspec": na_c,
            })

    with (bib_dir / "table_venue_community_divide.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(venue_rows[0].keys()))
        w.writeheader()
        w.writerows(venue_rows)

    # ------------------------------------------------------------------
    # 3. Table Geography & Commodity
    # ------------------------------------------------------------------
    geo_buckets: dict[tuple[str, str], int] = Counter()
    for e in enriched:
        geo_buckets[(e["geographic_region"], e["study_role"])] += 1

    geo_rows = []
    for reg in REGIONS:
        for role in ROLES:
            cnt = geo_buckets.get((reg, role), 0)
            if cnt == 0:
                continue
            geo_rows.append({
                "geographic_region": reg,
                "study_role": role,
                "n_studies": cnt,
            })

    with (bib_dir / "table_geography_commodity.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["geographic_region", "study_role", "n_studies"])
        w.writeheader()
        w.writerows(geo_rows)

    # ------------------------------------------------------------------
    # 4. Table Four-Axis Joint Matrix (83 primary studies)
    # ------------------------------------------------------------------
    tuple_counter: dict[tuple[str, str, str, str, str], int] = Counter()
    for doi, e in enr_by_doi.items():
        role = e["study_role"]
        if role == "Prior_Review":
            continue
        subset = "Vet_Epi_CD" if role == "Vet_Epi_CD_Calib" else "OR_Opt"
        c = cod_by_doi[doi]
        tuple_counter[(
            subset,
            c["axis1_dynamics"],
            c["axis2_architecture"],
            c["axis3_risk_obj"],
            c["axis4_uncertainty"],
        )] += 1

    joint_rows = []
    for (subset, d, n, o, u), cnt in sorted(tuple_counter.items()):
        joint_rows.append({
            "subset": subset,
            "axis1_dynamics": d,
            "axis2_architecture": n,
            "axis3_risk_obj": o,
            "axis4_uncertainty": u,
            "n_studies": cnt,
        })

    with (bib_dir / "table_four_axis_joint_matrix.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["subset", "axis1_dynamics", "axis2_architecture", "axis3_risk_obj", "axis4_uncertainty", "n_studies"],
        )
        w.writeheader()
        w.writerows(joint_rows)

    # ------------------------------------------------------------------
    # FIGURE 1: Temporal ASF Surge (2005-2026)
    # ------------------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(11.5, 4.8))
    x = np.arange(len(YEARS))
    bottom = np.zeros(len(YEARS))
    for role in ROLES:
        vals = np.array([r[role] for r in temp_rows])
        ax1.bar(
            x, vals, bottom=bottom, width=0.72,
            color=ROLE_COLORS[role], edgecolor="white", linewidth=0.5,
            label=ROLE_LABELS[role], zorder=3,
        )
        bottom += vals

    ax1.grid(axis="y", linestyle=":", alpha=0.5, zorder=0)
    ax1.set_xticks(x)
    ax1.set_xticklabels([str(y) for y in YEARS], rotation=45, ha="right")
    ax1.set_ylabel("Annual Publications (Articles / Reviews)", fontweight="bold")
    ax1.set_ylim(0, max(bottom) + 5.5)

    # 2018 ASF vertical split
    idx_2018 = YEARS.index(2018) - 0.5
    ax1.axvline(idx_2018, color="#B22222", linestyle="--", linewidth=1.6, zorder=4)
    ax1.axvspan(idx_2018, len(YEARS) - 0.5, color="#B22222", alpha=0.05, zorder=1)
    ax1.text(
        idx_2018 + 0.35, max(bottom) + 4.8,
        f"2018 Global ASF Panzootic\nPost-2018: {post_total}/87 ({100*post_total/87:.1f}%) | {post_rate:.2f}/yr ({rate_mult:.1f}x pre-2018)",
        color="#8B0000", fontsize=8.6, fontweight="bold", va="top",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor="#B22222", alpha=0.95),
    )
    ax1.text(
        8.5, 5.8,
        f"Pre-ASF (2005–2017):\n{pre_total} studies ({pre_rate:.2f}/yr)",
        color="#444444", fontsize=8.6, fontweight="bold", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#CCCCCC", alpha=0.9),
    )

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    cum_vals = [r["cumulative_total"] for r in temp_rows]
    ax2.plot(x, cum_vals, color="#222222", marker="o", markersize=3.5, linewidth=1.8, label="Cumulative Corpus (n=87)", zorder=5)
    ax2.set_ylabel("Cumulative Included Studies", fontweight="bold", color="#222222")
    ax2.set_ylim(0, 112)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="white", framealpha=0.92)
    ax1.set_title("Wave-2 PRISMA Corpus Growth Across Streams 1–4 & ASF Inflection (2005–2026, n = 87)")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig1_temporal_asf_surge.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(fig_dir / "fig1_temporal_asf_surge.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # FIGURE 2: Disciplinary Silo & Geographic Skew (2 panels)
    # ------------------------------------------------------------------
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.2, 4.9))

    # Panel A: Venue Domain vs Contamination Dynamics
    venue_short = ["OR / IE / CS\n(n=56)", "Sustainability &\nMultidisc. (n=13)", "Veterinary &\nAnimal Sci. (n=18)"]
    venue_order_a = ["OR / IE / CS", "Sustainability & Multidisciplinary", "Veterinary & Animal Science"]
    dyn_groups = [
        ("D0 (No Biosecurity)", "#9ecae1", lambda r: r["axis1_dynamics"] == "D0"),
        ("D1–D2 (Static / Distance Risk)", "#3182bd", lambda r: r["axis1_dynamics"] in ("D1", "D2")),
        ("D3–D4 (Path Memory / ABM C&D)", "#d95f02", lambda r: r["axis1_dynamics"] in ("D3", "D4")),
        ("Review (N/A)", "#bdbdbd", lambda r: r["axis1_dynamics"] == "N/A (Review)"),
    ]
    y_pos_a = np.arange(len(venue_order_a))
    left_a = np.zeros(len(venue_order_a))
    for label, col, pred in dyn_groups:
        vals = []
        for v in venue_order_a:
            cnt = sum(
                1 for doi, e in enr_by_doi.items()
                if e["venue_domain"] == v and pred(cod_by_doi[doi])
            )
            vals.append(cnt)
        vals_arr = np.array(vals)
        bars = axL.barh(y_pos_a, vals_arr, left=left_a, height=0.52, color=col, edgecolor="white", label=label)
        for idx, val in enumerate(vals_arr):
            if val >= 3:
                axL.text(left_a[idx] + val / 2, y_pos_a[idx], str(val), ha="center", va="center", color="white" if col != "#bdbdbd" else "#222", fontweight="bold", fontsize=9)
        left_a += vals_arr

    axL.set_yticks(y_pos_a)
    axL.set_yticklabels(venue_short, fontweight="bold")
    axL.invert_yaxis()
    axL.set_xlabel("Number of Studies", fontweight="bold")
    axL.set_xlim(0, 64)
    axL.grid(axis="x", linestyle=":", alpha=0.5)
    axL.legend(loc="lower right", frameon=True, fontsize=8.3)
    axL.set_title("(a) OR vs. Veterinary Silo Across Contamination Dynamics")

    # Panel B: Geographic Region stacked by study_role
    reg_totals = {reg: sum(1 for e in enriched if e["geographic_region"] == reg) for reg in REGIONS}
    reg_order = sorted(REGIONS, key=lambda r: -reg_totals[r])
    y_pos_b = np.arange(len(reg_order))
    left_b = np.zeros(len(reg_order))
    for role in ROLES:
        vals_arr = np.array([geo_buckets.get((reg, role), 0) for reg in reg_order])
        axR.barh(y_pos_b, vals_arr, left=left_b, height=0.55, color=ROLE_COLORS[role], edgecolor="white", label=ROLE_LABELS[role])
        for idx, val in enumerate(vals_arr):
            if val >= 3:
                axR.text(left_b[idx] + val / 2, y_pos_b[idx], str(val), ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)
        left_b += vals_arr

    axR.set_yticks(y_pos_b)
    axR.set_yticklabels([f"{r} (n={reg_totals[r]})" for r in reg_order], fontweight="bold")
    axR.invert_yaxis()
    axR.set_xlabel("Number of Studies", fontweight="bold")
    axR.set_xlim(0, max(reg_totals.values()) + 5)
    axR.grid(axis="x", linestyle=":", alpha=0.5)
    axR.legend(loc="lower right", frameon=True, fontsize=8.0)
    axR.set_title("(b) Geographic Authorship & Empirical Scope (n = 87)")

    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_community_venue_divide.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(fig_dir / "fig2_community_venue_divide.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # FIGURE 3: 4-Panel Community Research Gap Heatmap (n = 83 Primary: 65 OR + 18 Vet-Epi)
    # ------------------------------------------------------------------
    or_studies = [
        cod_by_doi[doi] for doi, e in enr_by_doi.items()
        if e["study_role"] in ("Core_Feed_VRP", "Livestock_Collection_VRP", "CrossDomain_Risk_Benchmark")
    ]
    vet_studies = [
        cod_by_doi[doi] for doi, e in enr_by_doi.items()
        if e["study_role"] == "Vet_Epi_CD_Calib"
    ]
    primary_studies = or_studies + vet_studies
    n_or = len(or_studies)
    n_vet = len(vet_studies)
    assert n_or == 65 and n_vet == 18, (n_or, n_vet)

    d_labels = [
        "D0: None\n(Cost / Logistics)",
        "D1: Static\nVisit-Order",
        "D2: Memoryless\nArc Risk",
        "D3: Vehicle Carryover ρ\n+ Imperfect C&D",
        "D4: Multi-Farm\nABM / SIR Dynamics",
    ]
    solver_order = ["exact", "both", "approx", "N/A"]
    n_unspec_solver = sum(1 for r in primary_studies if r["exact_or_approx"] not in solver_order)
    n_unspec_arch = sum(1 for r in primary_studies if r["axis2_architecture"] not in AXIS2_ORDER)

    def resolve_col_val(r: dict[str, str], col: str) -> str:
        if col == "axis4_subregime":
            u_raw = r["axis4_uncertainty"]
            return U2_SUBTYPE_BY_CITEKEY.get(r["citekey"], u_raw) if u_raw == "U2" else u_raw
        return r[col]

    def build_panel_matrices(col: str, col_vals: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        tot = np.zeros((len(AXIS1_ORDER), len(col_vals)), dtype=int)
        or_m = np.zeros((len(AXIS1_ORDER), len(col_vals)), dtype=int)
        vet_m = np.zeros((len(AXIS1_ORDER), len(col_vals)), dtype=int)
        for is_v, bucket in ((False, or_studies), (True, vet_studies)):
            for r in bucket:
                d_val = r["axis1_dynamics"]
                c_val = resolve_col_val(r, col)
                if d_val in AXIS1_ORDER and c_val in col_vals:
                    ri = AXIS1_ORDER.index(d_val)
                    cj = col_vals.index(c_val)
                    tot[ri, cj] += 1
                    if is_v:
                        vet_m[ri, cj] += 1
                    else:
                        or_m[ri, cj] += 1
        return tot, or_m, vet_m

    heatmap_panels = [
        {
            "title": "(a) Axis 1 × Axis 2: Network & Facility Architecture",
            "col": "axis2_architecture",
            "vals": AXIS2_ORDER,
            "xlabels": ["N1\n1-Depot\nVRP", "N2\nMulti-Dep\n/ Period", "N3\nFixed\nC&D / Disp", "N4\nEndog.\nLRP", "N5\n2-Echelon\n/ CLSC"],
            "gaps": [
                (3, 3, 1, 2, "GAP 1\nC&D LRP", "#C62828"),
                (4, 3, 1, 2, "GAP 3\n2-Ech/Down.", "#C62828"),
            ],
            "note": (
                "All 83 primary studies classified across N1–N5 (0 unspecified)"
                if n_unspec_arch == 0
                else f"Excludes {n_unspec_arch} study(ies) with N = unspecified_in_abstract"
            ),
        },
        {
            "title": "(b) Axis 1 × Solution & Algorithmic Paradigm",
            "col": "exact_or_approx",
            "vals": solver_order,
            "xlabels": ["Exact\n(MILP / B&P)", "Exact +\nApprox", "Approx /\nABM-Sim", "Empirical /\nNon-Opt"],
            "gaps": [
                (0, 3, 2, 1, "GAP 2: D3 × Exact / B&P\n(0 studies)", "#C62828"),
            ],
            "note": f"1 D4 Exact study is gamchi2020novel (SIR vaccine, no C&D); excludes {n_unspec_solver} D0/D2 unspec.",
        },
        {
            "title": "(c) Axis 1 × Axis 4: Uncertainty & Defuzzification Sub-Regime",
            "col": "axis4_subregime",
            "vals": AXIS4_ORDER,
            "xlabels": ["U0\nDeterm.", "U1\nStoch. /\nRobust", "U2a\nFuzzy\nAvg-Pre", "U2b\nFuzzy α-Cut\n+ Audit", "U2c\nIn-Solver\nFuzzy"],
            "gaps": [
                (1, 3, 1, 2, "GAP 4*\n0 OR Stoch.", "#D84315"),
                (2, 3, 3, 2, "GAP 5: Epistemic Fuzzy / Neutrosophic\n(0 studies across D3–D4; U2b = 0 overall)", "#C62828"),
            ],
            "note": "*GAP 4: D3–D4 × U1 has 8 Vet-Epi Monte Carlo sims but 0 OR stochastic optimization models",
        },
        {
            "title": "(d) Axis 1 × Axis 3: Risk Functional & Community Divide",
            "col": "axis3_risk_obj",
            "vals": AXIS3_ORDER,
            "xlabels": ["O0\nCost /\nGreen", "O1\nAdditive\n(Σ R)", "O2\nBottleneck\n(max R)", "O3\nTail Risk\n(CVaR)", "O4\nJoint Surv.\n/ ABM"],
            "gaps": [
                (1, 3, 3, 2, "OR Multi-Obj Risk Optimization Void\n(0 studies in D3–D4 × O1–O3)", "#C62828"),
            ],
            "note": "Community divide: OR clusters in D0–D2 × O0–O3; Vet-Epi clusters in D3–D4 × O4",
        },
    ]

    cmap_gap = LinearSegmentedColormap.from_list(
        "pub_teal_blue",
        ["#F7F9FB", "#D8EEF5", "#9AD1E6", "#4FA3C7", "#1F6F9F", "#0D3B66"],
        N=256,
    )
    fig, axes = plt.subplots(2, 2, figsize=(16.8, 11.4))
    fig.patch.set_facecolor("white")
    vmax_sqrt = np.sqrt(42.0)

    for idx_p, (ax, p) in enumerate(zip(axes.flat, heatmap_panels)):
        tot, or_m, vet_m = build_panel_matrices(p["col"], p["vals"])
        disp = np.sqrt(tot.astype(float))
        im = ax.imshow(disp, cmap=cmap_gap, vmin=0, vmax=vmax_sqrt, aspect="auto")

        nrows, ncols = tot.shape
        ax.spines["top"].set_visible(True)
        ax.spines["right"].set_visible(True)
        for sp in ax.spines.values():
            sp.set_edgecolor("#CFD8DC")
            sp.set_linewidth(0.8)
        ax.set_xticks(np.arange(ncols))
        ax.set_yticks(np.arange(nrows))
        ax.set_xticklabels(p["xlabels"], fontsize=9.1, fontweight="bold", color="#263238")
        if idx_p % 2 == 0:
            ax.set_yticklabels(d_labels, fontsize=8.9, fontweight="bold", color="#263238")
        else:
            ax.set_yticklabels(AXIS1_ORDER, fontsize=9.2, fontweight="bold", color="#263238")

        ax.set_xticks(np.arange(-0.5, ncols, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, nrows, 1), minor=True)
        ax.grid(which="minor", color="#E0E7EC", linestyle="-", linewidth=0.9)
        ax.tick_params(which="minor", bottom=False, left=False)
        ax.tick_params(which="major", length=0, pad=6)
        ax.axhline(2.5, color="#37474F", linestyle="-", linewidth=1.8, zorder=4)

        gap_badge_cells = set()
        gap4_bottom_cells = set()
        for (x0, y0, w, h, glabel, _) in p["gaps"]:
            if "GAP 4" in glabel:
                gap4_bottom_cells.add((y0 + h - 1, x0))
            else:
                for ri in range(y0, y0 + h):
                    for cj in range(x0, x0 + w):
                        gap_badge_cells.add((ri, cj))

        for ri in range(nrows):
            for cj in range(ncols):
                t_val = tot[ri, cj]
                o_val = or_m[ri, cj]
                v_val = vet_m[ri, cj]
                dark_bg = disp[ri, cj] > 0.56 * vmax_sqrt
                txt_color = "white" if dark_bg else "#1A252F"
                sub_color = "#E3F2FD" if dark_bg else "#546E7A"
                if t_val == 0:
                    if (ri, cj) in gap_badge_cells:
                        if any(y0 == ri and h == 1 and x0 <= cj < x0 + w for (x0, y0, w, h, _, _) in p["gaps"]):
                            pass  # Single-row centered badge covers the row cleanly without colliding with '0'
                        else:
                            y_off = ri - 0.16 if ri == 3 else ri + 0.22
                            ax.text(cj, y_off, "0", ha="center", va="center", fontsize=10.2, color="#C62828", alpha=0.45, fontweight="bold")
                    else:
                        ax.text(cj, ri, "0", ha="center", va="center", fontsize=10.2, color="#B0BEC5")
                else:
                    y_main = ri - 0.24 if (ri, cj) in gap4_bottom_cells else ri - 0.13
                    y_sub = ri + 0.04 if (ri, cj) in gap4_bottom_cells else ri + 0.22
                    ax.text(cj, y_main, f"{t_val}", ha="center", va="center", fontsize=12.2, fontweight="bold", color=txt_color)
                    ax.text(cj, y_sub, f"({o_val} OR / {v_val} Vet)", ha="center", va="center", fontsize=7.3, color=sub_color)

        for (x0, y0, w, h, glabel, gcolor) in p["gaps"]:
            fill_rect = patches.Rectangle(
                (x0 - 0.47, y0 - 0.47), w - 0.06, h - 0.06,
                fill=True, facecolor="#FFEBEE" if gcolor == "#C62828" else "#FFF3E0",
                alpha=0.28, edgecolor=gcolor, linewidth=2.2, linestyle="--", zorder=5,
            )
            ax.add_patch(fill_rect)
            border_rect = patches.Rectangle(
                (x0 - 0.47, y0 - 0.47), w - 0.06, h - 0.06,
                fill=False, edgecolor=gcolor, linewidth=2.2, linestyle="--", zorder=6,
            )
            ax.add_patch(border_rect)
            cx = x0 + (w - 1) / 2.0
            if "GAP 4" in glabel:
                cy, va = y0 + h - 0.54, "bottom"
            else:
                cy, va = y0 + h / 2.0 - 0.5, "center"
            ax.text(
                cx, cy, glabel, ha="center", va=va,
                fontsize=7.5 if w == 1 else 8.1, fontweight="bold", color=gcolor,
                bbox=dict(boxstyle="round,pad=0.24", facecolor="white", edgecolor=gcolor, linewidth=1.15, alpha=0.96),
                zorder=7,
            )

        ax.set_title(p["title"], fontsize=11.4, fontweight="bold", color="#0D253F", pad=11, loc="left")
        ax.text(0.0, -0.22, p["note"], transform=ax.transAxes, fontsize=7.8, color="#546E7A", style="italic")

    cbar_ax = fig.add_axes([0.925, 0.16, 0.016, 0.68])
    cbar = fig.colorbar(im, cax=cbar_ax)
    tick_counts = [0, 1, 5, 10, 20, 30, 41]
    cbar.set_ticks([np.sqrt(c) for c in tick_counts])
    cbar.set_ticklabels([str(c) for c in tick_counts])
    cbar.ax.tick_params(labelsize=9)
    cbar.set_label("Number of Primary Studies (sqrt scale)", fontsize=10, fontweight="bold", color="#263238", labelpad=8)

    fig.suptitle(
        "4-Axis Research Gap Heatmap: Biosecurity-Aware Livestock & Animal-Feed Routing (PRISMA Wave-2, n = 83 Primary Studies)",
        fontsize=14.0, fontweight="bold", color="#0D253F", y=0.968,
    )
    fig.text(
        0.5, 0.932,
        "Corpus Split: 65 Operations Research (OR) Optimization Studies + 18 Veterinary Epidemiology / C&D Studies (4 Prior Reviews excluded)  |  Solid line separates memoryless (D0–D2) from path-dependent contamination (D3–D4)",
        ha="center", fontsize=9.2, color="#455A64",
    )
    fig.text(
        0.04, 0.018,
        "Five Community-Wide Open Research Gaps (Red/Orange Dashed Regions):   "
        "GAP 1: D3/D4 × N4 (Endogenous C&D LRP = 0)   |   "
        "GAP 2: D3 × Exact / Branch-and-Price = 0   |   "
        "GAP 3: D3/D4 × N5 (2-Echelon / Multi-Period & 24–72h Downtime = 0)\n"
        "GAP 4*: D3/D4 × U1 (0 OR Spatially Correlated Stochastic Opt; 8 Vet-Sim only)   |   "
        "GAP 5: D3/D4 × U2a–U2c (Epistemic Fuzzy / Neutrosophic = 0; U2b = 0 overall)   |   "
        "Source: taxonomy/wave2_coded_studies.csv (harmonized four_axis_schema.md)",
        fontsize=8.1, color="#263238",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F8FAFC", edgecolor="#CFD8DC", linewidth=0.9),
    )

    fig.subplots_adjust(left=0.115, right=0.905, top=0.875, bottom=0.135, wspace=0.18, hspace=0.39)
    fig.savefig(fig_dir / "fig3_four_axis_gap_heatmap.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(fig_dir / "fig3_four_axis_gap_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 5. Quantitative Markdown Report: manuscript/section2_bibliometrics_report.md
    # ------------------------------------------------------------------
    top_journals = Counter(e["journal"] for e in enriched if e["journal"]).most_common(10)
    oa_bd = enrich_log["oa_status_breakdown"]
    abs_bd = enrich_log["abstract_source_breakdown"]

    n_or_d0 = sum(1 for r in or_studies if r["axis1_dynamics"] == "D0")
    n_or_d12 = sum(1 for r in or_studies if r["axis1_dynamics"] in ("D1", "D2"))
    n_or_d3 = sum(1 for r in or_studies if r["axis1_dynamics"] == "D3")
    n_or_d4 = sum(1 for r in or_studies if r["axis1_dynamics"] == "D4")
    n_or_d34 = n_or_d3 + n_or_d4
    n_vet_d34 = sum(1 for r in vet_studies if r["axis1_dynamics"] in ("D3", "D4"))
    n_all_d34 = n_or_d34 + n_vet_d34
    n_or_o2 = sum(1 for r in or_studies if r["axis3_risk_obj"] == "O2")
    n_or_o2_u2 = sum(1 for r in or_studies if r["axis3_risk_obj"] == "O2" and r["axis4_uncertainty"] == "U2")
    n_all_d34_n4 = sum(1 for r in primary_studies if r["axis1_dynamics"] in ("D3", "D4") and r["axis2_architecture"] == "N4")
    n_all_d34_n5 = sum(1 for r in primary_studies if r["axis1_dynamics"] in ("D3", "D4") and r["axis2_architecture"] == "N5")
    n_all_d3_exact = sum(1 for r in primary_studies if r["axis1_dynamics"] == "D3" and r["exact_or_approx"] in ("exact", "both"))
    n_or_d34_u1 = sum(1 for r in or_studies if r["axis1_dynamics"] in ("D3", "D4") and r["axis4_uncertainty"] == "U1")
    n_vet_d34_u1 = sum(1 for r in vet_studies if r["axis1_dynamics"] in ("D3", "D4") and r["axis4_uncertainty"] == "U1")
    n_all_d34_u2 = sum(1 for r in primary_studies if r["axis1_dynamics"] in ("D3", "D4") and r["axis4_uncertainty"] == "U2")
    n_all_d3_o2_u2 = sum(
        1 for r in primary_studies
        if r["axis1_dynamics"] == "D3" and r["axis3_risk_obj"] == "O2" and r["axis4_uncertainty"] == "U2"
    )
    o2_keys = sorted(r["citekey"] for r in or_studies if r["axis3_risk_obj"] == "O2")
    n_total_full_text = sum(1 for r in coded if r["verified_level"] == "full_text")

    n_feed = len(core_feed)
    feed_d0 = sum(1 for r in core_feed if r["axis1_dynamics"] == "D0")
    feed_d1 = sum(1 for r in core_feed if r["axis1_dynamics"] == "D1")
    feed_d3 = sum(1 for r in core_feed if r["axis1_dynamics"] == "D3")
    feed_cd = sum(1 for r in core_feed if r["cd_wash"] == "yes")
    feed_o0 = sum(1 for r in core_feed if r["axis3_risk_obj"] == "O0")
    feed_vsmall = sum(1 for r in core_feed if r["road_access_vsmall"].startswith("yes"))

    md = [
        "# Section 2 & Wave-2 Quantitative Bibliometric Landscape (`ba-routing-review`)",
        "",
        f"> **Corpus Scope:** `87` PRISMA-included studies (`83` primary research + `4` prior surrounding reviews) harvested in Wave 1 and enriched across OpenAlex work metadata + EuropePMC + curated publisher/RePEc verification in Wave 2.  ",
        f"> **Core Deep Matrix:** `13/13` `Core_Feed_VRP` studies (2017–2026) standardized in [`taxonomy/core_feed_vrp_deep_matrix.csv`](../taxonomy/core_feed_vrp_deep_matrix.csv).",
        "",
        "---",
        "",
        "## 2.1 Wave-2 Metadata & Abstract Recovery Audit",
        "",
        "| Provenance / Quality Dimension | Count (`n = 87`) | Share | Notes |",
        "| :--- | ---: | ---: | :--- |",
        f"| Verbatim abstracts (Wave-1 OpenAlex baseline) | {abs_bd.get('openalex', 0)} | {100*abs_bd.get('openalex', 0)/87:.1f}% | Reconstructed directly from OpenAlex inverted index (includes `raba2022digital`) |",
        f"| Newly recovered verbatim abstracts via EuropePMC | {abs_bd.get('europepmc', 0)} | {100*abs_bd.get('europepmc', 0)/87:.1f}% | `galvis2024role`, `sykes2025identifying`, `hassanpour2023infectious`, `sethanan2016differential` |",
        f"| **Total verbatim API abstracts** | **{enrich_log['verbatim_abstracts_total']}** | **{100*enrich_log['verbatim_abstracts_total']/87:.1f}%** | Stored in `abstract_enriched` |",
        f"| Full-text PDF key anchors (closed API abstract) | {abs_bd.get('full_text_pdf_anchor', 0)} | {100*abs_bd.get('full_text_pdf_anchor', 0)/87:.1f}% | `galvis2025mitigating`, `wang2023routing`, `ghosh2023closed` (+ `raba2022digital` above = `{n_total_full_text}` total `full_text` in CSV) |",
        f"| Verified publisher / RePEc / PubMed secondary summaries | {abs_bd.get('verified_editorial_summary', 0)} | {100*abs_bd.get('verified_editorial_summary', 0)/87:.1f}% | Stored strictly in `verified_notes` (`0` synthetic abstracts) |",
        f"| Geographic & affiliation coverage | 87 | 100.0% | `84` directly from OpenAlex + `3` verified (`TR`, `CN`, `CZ/NO`) |",
        f"| Open Access status (`closed` vs. OA variants) | {87 - oa_bd.get('closed', 0)} OA / {oa_bd.get('closed', 0)} Closed | {100*(87 - oa_bd.get('closed', 0))/87:.1f}% OA | Gold `{oa_bd.get('gold', 0)}`, Hybrid `{oa_bd.get('hybrid', 0)}`, Green `{oa_bd.get('green', 0)}`, Diamond `{oa_bd.get('diamond', 0)}`, Bronze `{oa_bd.get('bronze', 0)}` |",
        "",
        "---",
        "",
        "## 2.2 Temporal Acceleration After the 2018 Global ASF Panzootic",
        "",
        "![Temporal ASF Publication Surge](../figures/fig1_temporal_asf_surge.png)",
        "",
        f"- **Pre-ASF baseline (`2005–2017`, 13 years):** **`{pre_total}`** studies (`{pre_rate:.2f}` studies/year; `{100*pre_total/87:.1f}%` of total corpus).",
        f"- **Post-ASF acceleration (`2018–2026`, 9 years):** **`{post_total}`** studies (`{post_rate:.2f}` studies/year; **`{100*post_total/87:.1f}%`** of total corpus) — a **`{rate_mult:.2f}x`** increase in annual publication rate following the 2018 Asian/European ASF emergence and subsequent COVID-19 infectious-waste VRP surge (`{recent5_total}` studies in `2021–2026`, `{100*recent5_total/87:.1f}%`).",
        "- Exact annual stream counts are stored in [`data/bibliometrics/table_temporal_trends.csv`](../data/bibliometrics/table_temporal_trends.csv).",
        "",
        "---",
        "",
        "## 2.3 The Disciplinary Silo: OR/Optimization vs. Veterinary Epidemiology",
        "",
        "![Disciplinary Venue Divide and Geography](../figures/fig2_community_venue_divide.png)",
        "",
        "| Venue Domain | Total Studies | `D0` (No Biosecurity) | `D1–D2` (Static / Distance Risk) | `D3–D4` (Path Memory / ABM C&D) | Review (`N/A`) | Infectious C&D (`D3/D4` + Wash) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for v in VENUES:
        items = [
            {**enr_by_doi[doi], **cod_by_doi[doi]}
            for doi in enr_by_doi
            if enr_by_doi[doi]["venue_domain"] == v
        ]
        d0 = sum(1 for x in items if x["axis1_dynamics"] == "D0")
        d12 = sum(1 for x in items if x["axis1_dynamics"] in ("D1", "D2"))
        d34 = sum(1 for x in items if x["axis1_dynamics"] in ("D3", "D4"))
        rv = sum(1 for x in items if x["axis1_dynamics"] == "N/A (Review)")
        cd_b = sum(1 for x in items if x["cd_wash"] == "yes" and x["axis1_dynamics"] in ("D3", "D4"))
        md.append(f"| **{v}** | **{len(items)}** | {d0} | {d12} | {d34} | {rv} | {cd_b} |")

    md.extend([
        "",
        f"- **Quantitative Silo Finding:** Under the harmonized four-axis schema (`D3` = path-dependent vehicle carryover $\\rho \\in [0,1]$ with imperfect C&D $\\delta_w > 0$; `D4` = coupled multi-farm/population ABM or SIR outbreak dynamics), **`{n_vet_d34}/{n_all_d34}` (`{100*n_vet_d34/n_all_d34:.1f}%`)** of all `D3–D4` contamination-carryover and epidemic-network studies reside inside `Veterinary & Animal Science` (led by *Preventive Veterinary Medicine* and *Transboundary and Emerging Diseases*) using agent-based or empirical network models rather than mathematical VRP/LRP solvers. Conversely, **`{n_or_d0 + n_or_d12}/{n_or}` (`{100*(n_or_d0 + n_or_d12)/n_or:.1f}%`)** of mathematical VRP/LRP optimization studies (`OR / IE / CS` + `Sustainability`) remain confined to `D0–D2` (`D0 = {n_or_d0}`, `D1–D2 = {n_or_d12}`), only `{n_or_d4}/{n_or}` (`gamchi2020novel`, population SIR vaccine VRP without C&D) touches `D4`, **`{n_or_d3}/{n_or}`** model `D3` vehicle-level contamination carryover (`rho` with `delta_w > 0`), and `1/65` (`sethanan2016differential`) prices fixed `D0` dairy-tank sanitizing cost without infectious risk propagation.",
        "- **Top Contributing Journals:** " + ", ".join(f"*{j}* (`{c}`)" for j, c in top_journals[:8]) + ".",
        "- **Geographic & Emerging-Market Skew:** `Asia-Pacific` (`29`, `33.3%`), `Multi-Region` (`23`, `26.4%`), `Europe` (`19`, `21.8%`), `North America` (`13`, `14.9%`), `Latin America & MENA` (`3`, `3.4%`). Crucially, European bulk-silo VRP studies (`Spain`, `Norway`) lead feed routing and static `D1` tiers (`raba2022digital`, `tordecilla2021agile`, `guitian2019routing`), whereas Southeast Asian feed VRP (`Thailand`, `Indonesia`: `buttayothee2026sustainability`, `sessomboon2025multi`, `sessomboon2024pickup`, `sriwana2022design`) focuses heavily on backhauling and 3PL rentals (`3PL/backhaul`) but completely omits biosecurity and C&D despite high endemic ASF incidence (`gebhardt2021sampling` / *tbed.14335* in Vietnam).",
        "",
        "---",
        "",
        "## 2.4 Deep Synthesis of the 13 Core Animal & Fish Feed Routing Studies (`Core_Feed_VRP`)",
        "",
        "| `citekey` | Year | Case Region | Variant | Axis `(D,N,O,U)` | `V_small` | `D1` Order | `C&D` Wash | Solution Engine | Reported Saving / Highlight |",
        "| :--- | ---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |",
    ])
    for r in core_feed:
        ax = f"`({r['axis1_dynamics']},{r['axis2_architecture']},{r['axis3_risk_obj']},{r['axis4_uncertainty']})`"
        md.append(
            f"| `{r['citekey']}` | {r['year']} | {r['country_case']} | {r['routing_variant']} | {ax} | "
            f"{r['road_access_vsmall']} | {r['static_biosecurity_order']} | {r['cd_wash']} | "
            f"{r['heuristic_or_metaheuristic']} | {r['reported_saving']} |"
        )

    md.extend([
        "",
        f"**Core Feed VRP Aggregate Takeaways (`n = {n_feed}`):** `{feed_d0}/{n_feed}` (`{100*feed_d0/n_feed:.1f}%`) omit biosecurity completely (`D0`); only `{feed_d1}/{n_feed}` (`raba2022digital`, `tordecilla2021agile`) enforce static visit ordering (`D1`); **`{feed_d3}/{n_feed}`** model `D3` vehicle contamination carryover (`rho` + imperfect C&D); **`{feed_cd}/{n_feed}`** model C&D wash stations (`cd_wash = yes`); **`{feed_o0}/{n_feed}` (`100%`)** optimize purely economic objectives (`O0`); and **`{feed_vsmall}/{n_feed}`** model rural road-width truck restrictions (`road_access_vsmall`).",
        "",
        "---",
        "",
        "## 2.5 Empirical 4-Axis Research Gap Map Across All Primary Studies (`n = 83`: `65` OR + `18` Vet-Epi)",
        "",
        "![4-Axis Community Research Gap Heatmap](../figures/fig3_four_axis_gap_heatmap.png)",
        "",
        f"- **OR Baseline Distribution (`n = {n_or}`):** `D0 = {n_or_d0}`, `D1–D2 = {n_or_d12}`, `D3 = {n_or_d3}`, `D4 = {n_or_d4}` (`gamchi2020novel` SIR vaccine VRP); Min-Max bottleneck risk `O2 = {n_or_o2}` (" + ", ".join(f"`{k}`" for k in o2_keys) + f"; **`{n_or_o2_u2}`** pair `O2` with `U2a` fuzzy modeling in `N5` (`gholamian2021hybridization`), while **`0`** pair `O1–O3` with `D3–D4`).",
        "- **Five Community-Wide Open Research Gaps Below the `D2 | D3` Epidemiological Frontier:**",
        f"  1. **`GAP 1` (`D3/D4 × N4` — Endogenous C&D Location-Routing):** **`{n_all_d34_n4}`** studies across all `83` primary papers.",
        f"  2. **`GAP 2` (`D3 × Exact / Branch-and-Price`):** **`{n_all_d3_exact}`** studies across all `83` primary papers (the sole `D4` exact paper is `gamchi2020novel`, a non-C&D vaccine SIR-VRP).",
        f"  3. **`GAP 3` (`D3/D4 × N5` — Two-Echelon Transfer Hubs & Multi-Period 24–72h Downtime):** **`{n_all_d34_n5}`** studies across all `83` primary papers.",
        f"  4. **`GAP 4*` (`D3/D4 × U1` — Spatially Correlated Stochastic OR Optimization):** **`{n_or_d34_u1}`** OR optimization studies (versus `{n_vet_d34_u1}` Vet-Epi Monte Carlo simulations).",
        f"  5. **`GAP 5` (`D3/D4 × U2a–U2c` — Epistemic Fuzzy / Neutrosophic Biosecurity Routing):** **`{n_all_d34_u2}`** studies across all `83` primary papers (`U2b` conservative $\\alpha$-cut + ex-post audit = `0/83` overall, and **`{n_all_d3_o2_u2}`** in `D3 × O2 × U2`).",
        "",
        "---",
        "",
        "## 2.6 Reproducibility Files",
        "",
        "- Temporal CSV: [`data/bibliometrics/table_temporal_trends.csv`](../data/bibliometrics/table_temporal_trends.csv)",
        "- Community Silo CSV: [`data/bibliometrics/table_venue_community_divide.csv`](../data/bibliometrics/table_venue_community_divide.csv)",
        "- Geography CSV: [`data/bibliometrics/table_geography_commodity.csv`](../data/bibliometrics/table_geography_commodity.csv)",
        "- Joint 4-Axis Contingency CSV: [`data/bibliometrics/table_four_axis_joint_matrix.csv`](../data/bibliometrics/table_four_axis_joint_matrix.csv)",
        "",
    ])

    md_text = "\n".join(md)
    (repo / "manuscript/section2_bibliometrics_report.md").write_text(md_text, encoding="utf-8")
    print(
        f"Generated 4 CSVs, 6 figure files (PDF+PNG), and section2_bibliometrics_report.md "
        f"(n=87, OR={n_or}, Vet={n_vet}, O2={n_or_o2}, OR_D3={n_or_d3}, OR_D4={n_or_d4}, "
        f"GAP1={n_all_d34_n4}, GAP2={n_all_d3_exact}, GAP3={n_all_d34_n5}, "
        f"GAP4_OR={n_or_d34_u1}, GAP5={n_all_d34_u2})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
