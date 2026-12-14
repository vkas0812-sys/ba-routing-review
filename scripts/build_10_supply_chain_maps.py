#!/opt/homebrew/opt/python@3.14/bin/python3.14
"""Generate 10 Publication-Grade Supply Chain Map Figures (scm01-scm10) for ba-routing-review.

Outputs both vector .pdf (pdf.fonttype=42) and 300-DPI .png into:
  figures/supply_chain_maps/scm01_dual_flow_feed_pathogen.{pdf,png} ... scm10_three_layer_governance.{pdf,png}
"""

from __future__ import annotations

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt
import numpy as np

# Palette aligned with repository figures
NAVY = "#0F4C81"
BLUE = "#0072B2"
SKY = "#56B4E9"
LIGHT_BLUE = "#E0F2FE"
GREEN = "#009E73"
LIGHT_GREEN = "#DCFCE7"
AMBER = "#E69F00"
LIGHT_AMBER = "#FEF3C7"
RED = "#D55E00"
DARK_RED = "#B91C1C"
LIGHT_RED = "#FEE2E2"
PURPLE = "#CC79A7"
LIGHT_PURPLE = "#FCE7F3"
SLATE = "#1E293B"
GREY = "#64748B"
LIGHT_BG = "#F8FAFC"


def set_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.2,
        "axes.titlesize": 11.4,
        "axes.titleweight": "bold",
        "savefig.dpi": 300,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.facecolor": "white",
    })


def save_map(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_p = out_dir / f"{stem}.pdf"
    png_p = out_dir / f"{stem}.png"
    fig.savefig(pdf_p, format="pdf", bbox_inches="tight", pad_inches=0.14)
    fig.savefig(png_p, format="png", dpi=300, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    print(f"Saved {stem}.pdf ({pdf_p.stat().st_size:,} B) & .png ({png_p.stat().st_size:,} B)")


def rbox(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    fc: str = "#FFFFFF",
    ec: str = SLATE,
    lw: float = 1.4,
    ls: str = "-",
    title_color: str = SLATE,
    sub_color: str = "#334155",
    tf: float = 9.0,
    sf: float = 7.6,
    zorder: int = 3,
    pad: float = 0.01,
    rounding: float = 0.02,
) -> FancyBboxPatch:
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad={pad},rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(p)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center", fontsize=tf, fontweight="bold", color=title_color, zorder=zorder + 1)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=sf, color=sub_color, zorder=zorder + 1)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tf, fontweight="bold", color=title_color, zorder=zorder + 1)
    return p


def arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = BLUE,
    lw: float = 2.0,
    ls: str = "-",
    rad: float = 0.0,
    ms: float = 13,
    style: str = "-|>",
    zorder: int = 2,
) -> None:
    arr = FancyArrowPatch(
        p0,
        p1,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=style,
        mutation_scale=ms,
        linewidth=lw,
        linestyle=ls,
        color=color,
        zorder=zorder,
    )
    ax.add_patch(arr)


# ==============================================================================
# 1. Dual-Flow Feed-Pathogen Supply Chain Map
# ==============================================================================

def build_scm01(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.6, 6.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.55)
    ax.axis("off")

    ax.text(5.0, 5.26, "Supply Chain Map 1: Dual-Flow Feed Logistics & Mechanical Fomite Counter-Flow (Biosecurity Paradox)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color=SLATE)
    ax.text(5.0, 4.92, "Forward economic value chains (feed, breeding stock, live hogs) overlap reverse/cross-tier pathogen carryover rho(t) on shared vehicles",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # 5 primary physical chain stages
    stages = [
        (0.35, 2.38, 1.55, 1.12, "1. Feed Mill\n& Raw Inputs", "Bulk silos & 25-50 kg\nbagged feed (Depot D)", LIGHT_BLUE, BLUE),
        (2.35, 2.38, 1.55, 1.12, "2. GGP / GP\nNucleus Farms", "Highest value (nu=100)\nZero shedding (s=0)", LIGHT_GREEN, GREEN),
        (4.35, 2.38, 1.55, 1.12, "3. PS Multiplier\nHerds", "Medium-high (nu=20-40)\nSusceptible tier", LIGHT_BLUE, NAVY),
        (6.35, 2.38, 1.55, 1.12, "4. Finisher &\nSmallholder Farms", "Mixed 3F + rural lanes\nActive shedding (s>0)", LIGHT_AMBER, AMBER),
        (8.30, 2.38, 1.45, 1.12, "5. Slaughterhouse\n& Rendering", "High fomite density\nReturn-haul contamination", LIGHT_RED, RED),
    ]
    for x, y, w, h, t, s, fc, ec in stages:
        rbox(ax, x, y, w, h, t, s, fc=fc, ec=ec, lw=1.6, tf=8.8, sf=7.3)

    # Top Forward Physical Flows
    ax.text(5.0, 4.46, "FORWARD PHYSICAL & VALUE FLOWS (Classical Cost-Minimization VRP Focus: O0 = 13/13 Feed Papers)",
            ha="center", va="center", fontsize=8.6, fontweight="bold", color=BLUE)
    for x0, x1, lbl in [
        (1.92, 2.33, "Clean Feed"),
        (3.92, 4.33, "GGP Stock"),
        (5.92, 6.33, "Weaned Pigs"),
        (7.92, 8.28, "Market Hogs"),
    ]:
        arrow(ax, (x0, 2.94), (x1, 2.94), color=BLUE, lw=2.4)
        ax.text((x0 + x1) / 2, 3.66, lbl, ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY)

    # Long direct feed delivery bypass arc from Mill -> Multiplier & Mill -> Finisher
    arrow(ax, (1.12, 3.53), (7.12, 3.53), color=BLUE, lw=1.8, ls="-", rad=-0.16)
    ax.text(4.12, 4.02, "Multi-compartment feed truck shifts serving 4-12 clustered farms across mixed tiers",
            ha="center", va="center", fontsize=7.6, color=BLUE, fontweight="bold",
            bbox={"boxstyle": "round,pad=0.18", "fc": "white", "ec": SKY}, zorder=5)

    # Reverse / Cross-tier Mechanical Fomite Carryover Flows
    ax.text(5.0, 0.22, "REVERSE & CROSS-TIER PATHOGEN CARRYOVER FLOWS (Continuous Fomite Load rho in [0,1] on Tires, Undercarriage & Augers)",
            ha="center", va="center", fontsize=8.6, fontweight="bold", color=DARK_RED)

    # Return flow from Slaughterhouse / Smallholders back toward Nucleus without wash (negative rad bends downward for left-pointing arcs)
    arrow(ax, (9.02, 2.34), (7.18, 2.34), color=DARK_RED, lw=2.3, ls="--", rad=-0.25)
    ax.text(8.72, 1.56, "Post-slaughter trailer\nfomite (high viral load)", ha="center", va="center", fontsize=7.4, fontweight="bold", color=DARK_RED)

    arrow(ax, (6.85, 2.34), (3.12, 2.34), color=DARK_RED, lw=2.5, ls="--", rad=-0.16)
    ax.text(4.80, 1.56, "Unwashed multi-stop carryover: rho_dep = s + (1-s)rho_arr -> catastrophic spike R_GGP = 100 * rho_arr",
            ha="center", va="center", fontsize=7.4, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.18", "fc": "#FFF5F5", "ec": DARK_RED}, zorder=4)

    # Wash Station Barrier Gate cleanly centered in bottom-left corridor; green arc sweeps below the red banner
    rbox(ax, 1.35, 0.50, 2.85, 0.68, "C&D Wash Gate w in W", "Imperfect attenuation: rho_dep = delta_w * rho_arr",
         fc="#ECFDF5", ec=GREEN, lw=1.8, tf=8.4, sf=7.1, title_color=GREEN, zorder=5)
    arrow(ax, (6.75, 2.34), (4.22, 0.84), color=GREEN, lw=2.0, ls="-", rad=-0.32, zorder=2)
    arrow(ax, (1.33, 0.84), (1.12, 2.34), color=GREEN, lw=2.0, ls="-", rad=0.14)

    save_map(fig, out_dir, "scm01_dual_flow_feed_pathogen")


# ==============================================================================
# 2. Genetic Pyramid Biosecurity-Barrier Map
# ==============================================================================

def build_scm02(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.2, 6.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    ax.text(5.0, 5.72, "Supply Chain Map 2: Vertical Breeding Pyramid, Vulnerability Asymmetry & C&D Biosecurity Valves",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color=SLATE)
    ax.text(5.0, 5.38, "Clean genetic & feed flows descend the pyramid (left), while C&D valves delta_w block upward pathogen amplification (right)",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # Left downward arrow
    arrow(ax, (0.85, 4.75), (0.85, 0.65), color=BLUE, lw=3.0)
    ax.text(0.45, 2.70, "Downward Clean\nBreeding & Feed\nHierarchy Flow", ha="center", va="center", rotation=90, fontsize=9.0, fontweight="bold", color=NAVY)

    # 4 pyramid tiers stacked (centered around x=4.15 so right column holds unobstructed valves)
    tiers = [
        (2.35, 4.25, 3.60, 0.78, "TIER 1: GGP Nucleus Farms", "nu = 100 | s = 0 | Zero outbreak tolerance", LIGHT_GREEN, GREEN),
        (1.95, 3.10, 4.40, 0.78, "TIER 2: GP Grandparent Multipliers", "Vulnerability nu = 40 | Strict clean-to-dirty routing priority", LIGHT_BLUE, BLUE),
        (1.55, 1.95, 5.20, 0.78, "TIER 3: PS Parent Stock & Sow Units", "Vulnerability nu = 20 | Shared mill & live-animal dock exposure", LIGHT_AMBER, AMBER),
        (1.20, 0.80, 5.90, 0.78, "TIER 4: Commercial Finishers & Smallholders (3F + V_small)", "Vulnerability nu = 5-10 | Endemic shedding s in [0.25, 0.85]", LIGHT_RED, RED),
    ]
    for x, y, w, h, t, s, fc, ec in tiers:
        rbox(ax, x, y, w, h, t, s, fc=fc, ec=ec, lw=1.7, tf=8.8, sf=7.3)

    # Vertical clean transitions inside pyramid
    for y_top, y_bot in [(4.22, 3.92), (3.07, 2.77), (1.92, 1.62)]:
        arrow(ax, (4.15, y_top), (4.15, y_bot), color=NAVY, lw=2.0)

    # Right upward threat + unobstructed C&D Valves
    arrow(ax, (9.22, 0.90), (9.22, 4.70), color=DARK_RED, lw=3.0, ls="--")
    ax.text(9.62, 2.80, "Upward Fomite\nAmplification Threat\n(20x - 100x Peak Risk)", ha="center", va="center", rotation=90, fontsize=8.8, fontweight="bold", color=DARK_RED)

    valves = [
        (6.72, 3.65, "C&D Valve w*\nTADD Wash: delta_w = 0.02\nBlocks 98% fomite ascent", GREEN),
        (7.00, 2.52, "Disinfectant Bay w\nStandard C&D: delta_w = 0.10\nFails if Pitfall 2/3 ignored", BLUE),
        (7.28, 1.38, "2E Bag Cross-Dock Hub\nDrops V_small entry into Tier 1-3\nGGP Risk -99.5% (OP4)", PURPLE),
    ]
    for x, y, txt, col in valves:
        rbox(ax, x, y, 2.15, 0.62, txt, "", fc="white", ec=col, lw=1.8, tf=7.0, zorder=5)

    # Direct bottom-to-top unwashed jump risk callout
    ax.text(5.0, 0.22, "Key Algorithmic Lesson (Section 3.3 & 4.1): Additive Sum (O1) allows a 72.00 infection at Tier 1 GGP to hide behind low Tier 4 scores; Min-Max (O2) caps peak arrival risk.",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color=SLATE,
            bbox={"boxstyle": "round,pad=0.22", "fc": LIGHT_BG, "ec": GREY})

    save_map(fig, out_dir, "scm02_genetic_pyramid_barriers")


# ==============================================================================
# 3. Western Bulk-Silo vs SEA Hybrid 3F-Smallholder Map
# ==============================================================================

def build_scm03(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.8, 6.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    ax.text(5.0, 5.74, "Supply Chain Map 3: Infrastructural Mismatch — Western Bulk-Silo Archetype vs. Southeast Asian Hybrid 3F-Smallholder Network",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)

    # Left Domain Frame: Western Bulk-Silo
    panel_l = FancyBboxPatch((0.25, 0.45), 4.55, 4.95, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor="#F0F9FF", edgecolor=BLUE, linewidth=1.8)
    ax.add_patch(panel_l)
    ax.text(2.52, 5.18, "A. WESTERN / NORDIC INDUSTRIAL ARCHETYPE\n(46.2% of Core Feed Papers: Spain, Norway, UK, USA)", ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY)

    rbox(ax, 0.55, 4.05, 1.65, 0.72, "Automated Feed Mill", "100% Bulk Pneumatic\nTelemetry Silo IRP", fc="white", ec=BLUE, tf=8.2, sf=7.1)
    rbox(ax, 2.75, 4.05, 1.75, 0.72, "Dedicated C&D Hub", "Thermal TADD Bays\nPaved Highway Access", fc=LIGHT_GREEN, ec=GREEN, tf=8.2, sf=7.1)
    rbox(ax, 0.55, 2.40, 1.65, 0.78, "Homogeneous Silo Farms", "Wide Road Access\nAutomated Fill Pipes", fc="white", ec=BLUE, tf=8.2, sf=7.1)
    rbox(ax, 2.75, 2.40, 1.75, 0.78, "V_large Multi-Comp.\nFleet (Owned)", "4-8 Sealed Compartments\nNo Mixed Bags", fc="white", ec=NAVY, tf=8.0, sf=7.1)
    arrow(ax, (2.22, 4.41), (2.73, 4.41), color=GREEN, lw=2.0)
    arrow(ax, (1.37, 4.02), (1.37, 3.22), color=BLUE, lw=2.2)
    arrow(ax, (3.62, 4.02), (3.62, 3.22), color=GREEN, lw=2.0)
    arrow(ax, (2.73, 2.79), (2.22, 2.79), color=NAVY, lw=2.0)

    rbox(ax, 0.55, 0.72, 3.95, 1.22, "Western Model Assumptions (Fail in Emerging Markets):",
         "- Silos eliminate bag unloading labor & village peddler entry\n- Dedicated fleet forbids 3PL cross-owner freight mixing\n- Wide roads avoid V_small vehicle bans (only 3/13 feed papers model it)\n- Literature focus: Raba '22, Branda '17, Bjelland '25, Brekke '22 (all D0/D1)",
         fc="white", ec=SKY, lw=1.2, tf=8.2, sf=7.2)

    # Right Domain Frame: SEA Hybrid 3F-Smallholder
    panel_r = FancyBboxPatch((5.20, 0.45), 4.55, 4.95, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor="#FFF7ED", edgecolor=RED, linewidth=1.8)
    ax.add_patch(panel_r)
    ax.text(7.48, 5.18, "B. SOUTHEAST ASIAN HYBRID 3F + SMALLHOLDER ARCHETYPE\n(Vietnam, Thailand, Indonesia: 30.8% Core Feed, 0% C&D)", ha="center", va="center", fontsize=9.2, fontweight="bold", color=DARK_RED)

    rbox(ax, 5.45, 4.05, 1.85, 0.72, "3F Integrated Mill", "Hybrid Bulk Silos +\n25-50 kg Bagged Feed", fc="white", ec=RED, tf=8.2, sf=7.1)
    rbox(ax, 7.65, 4.05, 1.85, 0.72, "Scarce Public C&D", "Ad-hoc Sprayers Only\n(High delta_w & Soiling)", fc=LIGHT_AMBER, ec=AMBER, tf=8.2, sf=7.1)
    rbox(ax, 5.45, 2.40, 1.85, 0.78, "3F Nucleus + GP\n(V_large Accessible)", "High Biosecurity Tiers\nStrict nu = 40-100", fc=LIGHT_GREEN, ec=GREEN, tf=8.0, sf=7.1)
    rbox(ax, 7.65, 2.40, 1.85, 0.78, "Smallholders & Agents\n(V_small Restricted!)", "Narrow Bridges/Canals\nEndemic Shedding s_SH", fc=LIGHT_RED, ec=DARK_RED, tf=7.9, sf=7.1)

    arrow(ax, (6.37, 4.02), (6.37, 3.22), color=BLUE, lw=2.2)
    arrow(ax, (7.32, 4.25), (8.55, 3.22), color=RED, lw=2.2, ls="--")
    arrow(ax, (7.63, 2.79), (7.32, 2.79), color=DARK_RED, lw=2.2, ls="--")
    ax.text(8.55, 3.65, "3PL Spot Trucks\n& Backhauls\n(Shared Risk!)", ha="center", va="center", fontsize=7.2, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.14", "fc": "white", "ec": DARK_RED})

    rbox(ax, 5.45, 0.72, 4.05, 1.22, "Required SEA Architectural Innovations (OP1-OP7):",
         "- Co-optimize mixed bulk compartments & bagged cross-docking (N5)\n- Enforce V_small fleet split + endogenous C&D siting y_w (N4)\n- Integrate 3PL backhaul wash contracts (Sessomboon '24/'25, Buttayothee '26)\n- Bound worst-case epidemic arrival via Min-Max (O2) & SVNS cuts (U2b)",
         fc="white", ec=RED, lw=1.2, tf=8.2, sf=7.2)

    save_map(fig, out_dir, "scm03_western_vs_sea_hybrid")


# ==============================================================================
# 4. Five-Echelon Network Evolution Map (N1 -> N5)
# ==============================================================================

def build_scm04(out_dir: Path) -> None:
    fig = plt.figure(figsize=(13.8, 6.8))
    fig.suptitle("Supply Chain Map 4: Structural Evolution Across Five Network & Facility Architectures (Axis 2: N1-N5, n = 83)",
                 fontsize=12.0, fontweight="bold", color=SLATE, y=0.98)

    specs = [
        ("N1: Single-Depot Direct VRP\n(45/83 = 54.2% Studies)", LIGHT_BG, GREY, "D0/D2 classic feed & dairy tours.\nNo C&D wash nodes in network.", "n1"),
        ("N2: Multi-Depot / Production IRP\n(9/83 = 10.8% Studies)", LIGHT_BLUE, SKY, "Multi-mill sourcing & multi-day silo\nreplenishment (Branda '17, Raba '22).", "n2"),
        ("N3: Fixed-Station C&D VRP\n(12/83; Target: BA-VRP)", LIGHT_BLUE, BLUE, "Known wash bay set y_w = bar_y.\nMandatory mid-route wash cycles (OP1).", "n3"),
        ("N4: Endogenous C&D Siting LRP\n(15/83; Target: BA-LRP)", LIGHT_AMBER, AMBER, "Joint binary facility siting y_w in {0,1}\nand repeatable wash visits (OP2).", "n4"),
        ("N5: Two-Echelon Cross-Dock Hub\n(2/83; Target: 2E-BA-LRP)", LIGHT_GREEN, GREEN, "Perimeter bag-transfer hubs isolate\nV_large tankers from V_small villages (OP4).", "n5"),
    ]

    # Top row: 3 panels, Bottom row: 2 centered panels
    positions = [
        [0.03, 0.52, 0.29, 0.39],
        [0.355, 0.52, 0.29, 0.39],
        [0.68, 0.52, 0.29, 0.39],
        [0.16, 0.06, 0.31, 0.39],
        [0.53, 0.06, 0.31, 0.39],
    ]

    for pos, (ttl, bg, ec, foot, mode) in zip(positions, specs):
        ax = fig.add_axes(pos)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis("off")
        frame = FancyBboxPatch((0.2, 0.2), 9.6, 7.6, boxstyle="round,pad=0.1,rounding_size=0.35", facecolor=bg, edgecolor=ec, linewidth=1.8)
        ax.add_patch(frame)
        ax.text(5.0, 7.1, ttl, ha="center", va="center", fontsize=9.0, fontweight="bold", color=SLATE)
        ax.text(5.0, 0.95, foot, ha="center", va="center", fontsize=7.6, color=SLATE,
                bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": ec, "lw": 0.9})

        # Draw mini network graph inside [2.0..6.0] vertical band
        if mode == "n1":
            rbox(ax, 1.0, 3.6, 1.8, 1.4, "Mill d0", fc=BLUE, ec=SLATE, title_color="white", tf=8.2)
            for fy, fl in [(5.0, "F1"), (3.7, "F2"), (2.4, "F3")]:
                rbox(ax, 6.8, fy, 1.5, 0.85, fl, fc="white", ec=SLATE, tf=8.0)
            arrow(ax, (2.8, 4.5), (6.8, 5.4), color=BLUE, lw=1.8)
            arrow(ax, (7.55, 5.0), (7.55, 4.55), color=BLUE, lw=1.8)
            arrow(ax, (6.8, 4.0), (2.8, 4.1), color=BLUE, lw=1.8)
        elif mode == "n2":
            rbox(ax, 0.8, 4.7, 1.8, 1.1, "Mill D1", fc=NAVY, ec=SLATE, title_color="white", tf=7.8)
            rbox(ax, 0.8, 2.6, 1.8, 1.1, "Mill D2", fc=BLUE, ec=SLATE, title_color="white", tf=7.8)
            for fy, fl in [(4.9, "Silo 1"), (3.7, "Silo 2"), (2.4, "Silo 3")]:
                rbox(ax, 6.8, fy, 1.7, 0.82, fl, fc="white", ec=BLUE, tf=7.6)
            arrow(ax, (2.6, 5.2), (6.8, 5.3), color=NAVY, lw=1.8)
            arrow(ax, (2.6, 3.2), (6.8, 2.8), color=BLUE, lw=1.8)
            arrow(ax, (2.6, 4.9), (6.8, 4.1), color=SKY, lw=1.6, ls="--")
        elif mode == "n3":
            rbox(ax, 0.7, 3.6, 1.6, 1.3, "Mill d0", fc=NAVY, ec=SLATE, title_color="white", tf=7.8)
            rbox(ax, 4.0, 2.2, 2.1, 1.15, "Fixed C&D w\n(y_w = 1)", fc=GREEN, ec=SLATE, title_color="white", tf=7.5)
            rbox(ax, 7.3, 4.8, 1.8, 0.95, "Red Farm", fc=LIGHT_RED, ec=RED, tf=7.6)
            rbox(ax, 7.3, 2.5, 1.8, 0.95, "GGP Farm", fc=LIGHT_GREEN, ec=GREEN, tf=7.6)
            arrow(ax, (2.3, 4.5), (7.3, 5.2), color=BLUE, lw=1.8)
            arrow(ax, (7.3, 4.8), (6.1, 3.0), color=RED, lw=1.8)
            arrow(ax, (6.1, 2.8), (7.3, 2.9), color=GREEN, lw=2.0)
        elif mode == "n4":
            rbox(ax, 0.7, 3.6, 1.6, 1.3, "Mill d0", fc=NAVY, ec=SLATE, title_color="white", tf=7.8)
            rbox(ax, 3.8, 4.75, 2.35, 1.05, "Open C&D w1\n(y_w1 = 1)", fc=AMBER, ec=SLATE, title_color=SLATE, tf=7.3)
            rbox(ax, 3.8, 2.25, 2.35, 1.05, "Cand. w2 (y=0)", fc="white", ec=GREY, ls="--", tf=7.3)
            rbox(ax, 7.3, 4.75, 1.8, 0.95, "Red F1", fc=LIGHT_RED, ec=RED, tf=7.6)
            rbox(ax, 7.3, 2.40, 1.8, 0.95, "GGP F2", fc=LIGHT_GREEN, ec=GREEN, tf=7.6)
            arrow(ax, (2.3, 4.4), (3.78, 5.20), color=BLUE, lw=1.8)
            arrow(ax, (6.17, 5.40), (7.28, 5.40), color=GREEN, lw=1.9)
            arrow(ax, (7.28, 4.92), (6.17, 4.92), color=RED, lw=1.7, ls="--")
            arrow(ax, (5.75, 4.72), (7.50, 3.38), color=GREEN, lw=2.0)
        elif mode == "n5":
            rbox(ax, 0.6, 3.6, 1.5, 1.3, "Mill d0", fc=NAVY, ec=SLATE, title_color="white", tf=7.6)
            rbox(ax, 3.35, 4.45, 2.75, 1.15, "C&D + Hub h*\n(V_large <-> V_sm)", fc=GREEN, ec=SLATE, title_color="white", tf=7.1)
            rbox(ax, 3.35, 2.30, 2.75, 0.95, "3F GGP Core", fc=LIGHT_GREEN, ec=GREEN, tf=7.5)
            rbox(ax, 7.45, 4.8, 1.75, 0.85, "SH 1 (V_sm)", fc=LIGHT_RED, ec=RED, tf=7.3)
            rbox(ax, 7.45, 2.7, 1.75, 0.85, "SH 2 (V_sm)", fc=LIGHT_RED, ec=RED, tf=7.3)
            arrow(ax, (2.12, 4.5), (3.33, 4.95), color=BLUE, lw=2.1)
            arrow(ax, (2.12, 3.8), (3.33, 2.80), color=BLUE, lw=1.9)
            arrow(ax, (6.12, 5.05), (7.43, 5.20), color=AMBER, lw=1.8)
            arrow(ax, (6.12, 4.65), (7.43, 3.12), color=AMBER, lw=1.8)

    save_map(fig, out_dir, "scm04_five_echelon_n1_n5")


# ==============================================================================
# 5. Pitfall-Annotated Supply Chain Risk Map
# ==============================================================================

def build_scm05(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.6, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5.0, 5.92, "Supply Chain Map 5: Pinpointing All Four Mathematical Formulation Pitfalls on One Canonical Livestock Network",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)
    ax.text(5.0, 5.58, "Every structural modeling error proved in Section 4 corresponds to a concrete physical mechanism along the Mill -> Farm -> Wash -> GGP route",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # Central physical chain
    rbox(ax, 0.40, 2.48, 1.45, 0.95, "Feed Mill d0", "Clean truck rho = 0", fc=NAVY, ec=SLATE, title_color="white", sub_color="#CBD5E1", tf=8.8, sf=7.3)
    rbox(ax, 2.35, 2.48, 1.65, 0.95, "Red Farm F1", "High shedding s = 0.85\nLow nu = 5", fc=LIGHT_RED, ec=RED, lw=1.8, tf=8.8, sf=7.3)
    rbox(ax, 4.55, 2.48, 1.65, 0.95, "Green Farm F2", "Trace s = 0.05\nWait: cleans tires?!", fc=LIGHT_GREEN, ec=GREEN, lw=1.8, tf=8.8, sf=7.3)
    rbox(ax, 6.75, 2.48, 1.45, 0.95, "C&D Station w", "Uncertain wash e_tilde\nRevisit b_wr = 2", fc=LIGHT_AMBER, ec=AMBER, lw=1.8, tf=8.8, sf=7.3)
    rbox(ax, 8.60, 2.48, 1.15, 0.95, "GGP Nucleus", "nu = 100, s = 0\nStrict risk cap", fc=LIGHT_BLUE, ec=BLUE, lw=1.8, tf=8.6, sf=7.1)

    for x0, x1 in [(1.87, 2.33), (4.02, 4.53), (6.22, 6.73), (8.22, 8.58)]:
        arrow(ax, (x0, 2.95), (x1, 2.95), color=SLATE, lw=2.3)

    # Pitfall 4 revisit loop at w (kept low and clear of Pitfall 3 box)
    arrow(ax, (7.30, 3.45), (5.38, 3.45), color=PURPLE, lw=2.0, ls="--", rad=0.28)
    ax.text(5.32, 3.92, "Revisit w twice (w -> F2 -> F3 -> w)", ha="center", va="center", fontsize=7.4, fontweight="bold", color=PURPLE,
            bbox={"boxstyle": "round,pad=0.14", "fc": "white", "ec": PURPLE, "alpha": 0.95}, zorder=5)

    # 4 Pitfall Callout Boxes anchored clearly above/below offending nodes
    # Pitfall 1 -> anchored at GGP (right bottom)
    rbox(ax, 7.15, 0.42, 2.65, 1.42, "PITFALL 1: Additive Masking (O1)",
         "Sum 78.156 < 80.00 picks risky tour\nhiding 72.00 GGP spike (3.60x peak)!\nRepair: O2 Min-Max max R <= eps",
         fc="#FFF5F5", ec=DARK_RED, lw=1.7, tf=8.5, sf=7.4, title_color=DARK_RED)
    arrow(ax, (8.60, 1.86), (9.15, 2.45), color=DARK_RED, lw=1.7, ls="-")

    # Pitfall 2 -> anchored at Green Farm F2 (bottom center)
    rbox(ax, 3.65, 0.42, 2.85, 1.42, "PITFALL 2: Green-Farm Washing",
         "Convex avg drops 0.85 -> 0.45 (-47.1%)\nor reset -> 0.05 without visiting w!\nRepair: s + (1-s)rho => 0.8575 (monotone)",
         fc="#FFF5F5", ec=RED, lw=1.7, tf=8.5, sf=7.4, title_color=RED)
    arrow(ax, (5.35, 1.86), (5.35, 2.45), color=RED, lw=1.7, ls="-")

    # Pitfall 3 -> anchored at C&D w (top right)
    rbox(ax, 6.85, 4.18, 2.90, 1.15, "PITFALL 3: Right Alpha-Cut Reversal",
         "Applying U_alpha to efficacy e_w gives\ndelta=0.09 (7.20) vs true 0.24 (19.20, 2.67x)!\nRepair: Dual U_alpha(delta_w) = 1 - L_alpha(e_w)",
         fc="#FEF3C7", ec=AMBER, lw=1.7, tf=8.4, sf=7.2, title_color="#92400E")
    arrow(ax, (7.80, 4.15), (7.58, 3.46), color=AMBER, lw=1.7, ls="-")

    # Pitfall 4 -> anchored at revisit loop (top left)
    rbox(ax, 0.40, 4.18, 3.30, 1.15, "PITFALL 4: Single-Node MTZ Collapse",
         "Standard arc MTZ on single node w creates\ncontradiction u_w >= u_w + 3 (false infeasible)!\nRepair: Slot copies w^(m) or ESPPRC columns",
         fc="#FCE7F3", ec=PURPLE, lw=1.7, tf=8.4, sf=7.2, title_color="#831843")
    arrow(ax, (3.72, 4.55), (4.85, 4.05), color=PURPLE, lw=1.7, ls="-")

    # Lean 4 / Verification badge bottom left
    rbox(ax, 0.40, 0.55, 2.85, 1.15, "Verified Exact Foundation",
         "All 4 fixes verified numerically in\nverify_section3_4_theory.py &\n22 formal Lean 4 theorems (BA-VRP)",
         fc=LIGHT_GREEN, ec=GREEN, lw=1.5, tf=8.4, sf=7.3, title_color="#065F46")

    save_map(fig, out_dir, "scm05_pitfall_annotated_map")


# ==============================================================================
# 6. Multi-Fleet Coupled Livestock Logistics Map (OP6)
# ==============================================================================

def build_scm06(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.6, 6.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    ax.text(5.0, 5.52, "Supply Chain Map 6: Intersecting Multi-Fleet Livestock Logistics & Hidden Cross-Contamination Junctions (OP6)",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)
    ax.text(5.0, 5.18, "Optimizing feed trucks in isolation misses shared rural corridors, wash bays, and 3PL backhaul handoffs across four concurrent fleets",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # 4 Origin/Destination Fleet Nodes on Left
    rbox(ax, 0.35, 4.00, 1.80, 0.72, "Fleet 1: Feed Trucks", "Bulk silos & 25-50 kg bags", fc=LIGHT_BLUE, ec=BLUE, tf=8.4, sf=7.1)
    rbox(ax, 0.35, 2.95, 1.80, 0.72, "Fleet 2: Live-Pig Haulers", "Weaners & market hogs", fc=LIGHT_GREEN, ec=GREEN, tf=8.4, sf=7.1)
    rbox(ax, 0.35, 1.90, 1.80, 0.72, "Fleet 3: Rendering Trucks", "Dead-stock & carcass pickup", fc=LIGHT_RED, ec=DARK_RED, tf=8.4, sf=7.1)
    rbox(ax, 0.35, 0.85, 1.80, 0.72, "Fleet 4: 3PL Spot Backhaul", "Multi-shipper shared loads", fc=LIGHT_AMBER, ec=AMBER, tf=8.4, sf=7.1)

    # Hidden Cross-Contamination Junctions in Center
    juncs = [
        (3.65, 3.65, 2.25, 0.90, "Junction A: Shared V_small\nRural Access Roads", "Simultaneous wheel-track\nfomite overlap across fleets", "#FFF5F5", DARK_RED),
        (3.65, 2.20, 2.25, 0.90, "Junction B: Bottlenecked\nPublic C&D Station w", "Queueing & dirty effluent;\nmortality trucks mix w/ feed", "#FEF3C7", AMBER),
        (3.65, 0.78, 2.25, 0.90, "Junction C: 3PL Unwashed\nReturn-Haul Switch", "Spot carrier hauls hogs,\nthen backhauls bagged feed", "#FCE7F3", PURPLE),
    ]
    for x, y, w, h, t, s, fc, ec in juncs:
        rbox(ax, x, y, w, h, t, s, fc=fc, ec=ec, lw=1.7, tf=8.2, sf=7.1)

    # Arrows from fleets to junctions
    arrow(ax, (2.17, 4.35), (3.63, 4.15), color=BLUE, lw=2.0)
    arrow(ax, (2.17, 3.30), (3.63, 3.95), color=GREEN, lw=2.0)
    arrow(ax, (2.17, 3.15), (3.63, 2.75), color=GREEN, lw=2.0, ls="--")
    arrow(ax, (2.17, 2.25), (3.63, 2.55), color=DARK_RED, lw=2.2, ls="--")
    arrow(ax, (2.17, 2.05), (3.63, 1.35), color=DARK_RED, lw=2.0, ls="--")
    arrow(ax, (2.17, 1.20), (3.63, 1.15), color=AMBER, lw=2.2)
    arrow(ax, (2.17, 4.15), (3.63, 2.85), color=BLUE, lw=1.6, ls=":")

    # Shared Farm Cluster on Right
    rbox(ax, 7.20, 3.85, 2.40, 0.85, "3F GGP / GP Breeding Cluster", "Strict nu=40-100; vulnerable to\nupstream 3PL & wash spillover", fc=LIGHT_GREEN, ec=GREEN, lw=1.7, tf=8.5, sf=7.2)
    rbox(ax, 7.20, 2.35, 2.40, 0.85, "Commercial Sow / Finisher Zone", "Visited sequentially by Fleets 1-4\nacross weekly production cycles", fc=LIGHT_BLUE, ec=BLUE, lw=1.7, tf=8.5, sf=7.2)
    rbox(ax, 7.20, 0.85, 2.40, 0.85, "Smallholder & Wet-Market Edge", "High fomite density; informal\nhand-off into 3PL backhaul loops", fc=LIGHT_RED, ec=RED, lw=1.7, tf=8.5, sf=7.2)

    arrow(ax, (5.92, 4.10), (7.18, 4.25), color=DARK_RED, lw=2.1, ls="--")
    arrow(ax, (5.92, 2.65), (7.18, 2.75), color=BLUE, lw=2.0)
    arrow(ax, (5.92, 2.80), (7.18, 4.05), color=AMBER, lw=1.9, ls="--")
    arrow(ax, (5.92, 1.25), (7.18, 1.25), color=PURPLE, lw=2.2)
    arrow(ax, (5.92, 1.40), (7.18, 2.55), color=PURPLE, lw=1.8, ls="--")

    ax.text(5.0, 0.22, "OP6 Contract Coordination Requirement: Shared digital C&D clearance ledger + shipper-level penalty enforcing wash separation between Fleets 1-4.",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color=SLATE,
            bbox={"boxstyle": "round,pad=0.22", "fc": LIGHT_BG, "ec": GREY})

    save_map(fig, out_dir, "scm06_multifleet_coupled_network")


# ==============================================================================
# 7. Spatio-Temporal Dry-Time (24-72h) & Silo Inventory Map (OP5)
# ==============================================================================

def build_scm07(out_dir: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.4, 6.6), gridspec_kw={"height_ratios": [1.35, 1.0]})
    fig.subplots_adjust(hspace=0.35)

    # Top Panel: 7-Day Truck Quarantine & Fleet Availability Timeline
    ax1.set_xlim(0.4, 7.6)
    ax1.set_ylim(0.4, 3.9)
    ax1.set_xticks(range(1, 8))
    ax1.set_xticklabels([f"Day {d}" for d in range(1, 8)], fontweight="bold")
    ax1.set_yticks([1.0, 2.0, 3.0])
    ax1.set_yticklabels(["Truck 3 (Reserve\nRe-routed)", "Truck 2 (Clean\nGGP/GP Only)", "Truck 1 (Hits Red\nZone on Day 2)"], fontweight="bold", fontsize=8.5)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    ax1.set_title("Supply Chain Map 7 (OP5): Spatio-Temporal Coupling of 24-72 h C&D Dry-Time Quarantine & Silo Stockouts", pad=10)

    # Timeline blocks (x_start, y_center, width, label, fc, ec)
    blocks = [
        (0.65, 3.0, 0.85, "Normal Route", LIGHT_BLUE, BLUE),
        (1.60, 3.0, 0.90, "RED FARM HIT\nrho -> 0.85", LIGHT_RED, DARK_RED),
        (2.55, 3.0, 2.35, "MANDATORY TADD WASH + 48h DRY-TIME QUARANTINE\n(Truck 1 Unavailable Across Days 3-4!)", LIGHT_AMBER, AMBER),
        (5.00, 3.0, 2.25, "Cleared: Green Fleet\ndelta_w*rho <= cap", LIGHT_GREEN, GREEN),

        (0.65, 2.0, 3.10, "Dedicated Green Loop (GGP + GP)", LIGHT_GREEN, GREEN),
        (3.85, 2.0, 3.40, "Must Absorb Truck 1 Backlog -> Silo Strain", LIGHT_BLUE, BLUE),

        (0.65, 1.0, 1.80, "Idle / Local SH", LIGHT_BG, GREY),
        (2.55, 1.0, 2.40, "3PL Spot Cover or Buffer Rebalance\n(Risk if unwashed 3PL!)", LIGHT_PURPLE, PURPLE),
        (5.05, 1.0, 2.20, "Standard Buffer Duty", LIGHT_BG, GREY),
    ]
    for x, yc, w, lbl, fc, ec in blocks:
        rbox(ax1, x, yc - 0.34, w, 0.68, lbl, "", fc=fc, ec=ec, lw=1.4, tf=7.6)

    # Impact arrow stopping cleanly at top of Truck 3's pink block
    arrow(ax1, (3.72, 2.65), (3.72, 1.38), color=DARK_RED, lw=2.0, ls="--")

    # Bottom Panel: Synchronized Farm Silo Inventory Trajectory
    days = np.linspace(1, 7, 121)
    # Without BA-IRP buffer: drops smoothly till Day 3, Truck 1 quarantined -> misses Day 3-4 delivery -> hits safety stockout zero at Day 4.5!
    silo_naive = np.piecewise(days, [days < 2.2, (days >= 2.2) & (days < 5.0), days >= 5.0],
                              [lambda d: 85 - 18 * (d - 1), lambda d: 63.4 - 26 * (d - 2.2), lambda d: 20 + 18 * (d - 5.0)])
    silo_naive = np.maximum(0.0, silo_naive)
    # With BA-IRP proactive buffer stock before Day 2 + Truck 2 backup: stays strictly above safety threshold (20%)
    silo_bairp = np.piecewise(days, [days < 2.0, (days >= 2.0) & (days < 4.5), days >= 4.5],
                              [lambda d: 85 + 7 * (d - 1), lambda d: 92 - 22 * (d - 2.0), lambda d: 37 + 16 * (d - 4.5)])

    ax2.plot(days, silo_bairp, color=GREEN, linewidth=2.5, label="OP5 Biosecure IRP (Proactive Silo Buffer + Clean-Fleet Reschedule)")
    ax2.plot(days, silo_naive, color=DARK_RED, linewidth=2.3, linestyle="--", label="Myopic Cost VRP (Unbuffered 48 h Truck Quarantine -> Stockout!)")
    ax2.axhline(20, color=AMBER, linestyle="-.", linewidth=1.6, label="Minimum Biosecure Safety Stock Threshold (20%)")
    ax2.axvspan(2.55, 4.90, color=AMBER, alpha=0.14, label="Truck 1 Post-Red 48 h Sanitation Downtime Window")
    ax2.fill_between(days, 0, silo_naive, where=(silo_naive < 20), color=RED, alpha=0.22)
    ax2.annotate(
        "STOCKOUT DANGER\n(Forces emergency unwashed delivery!)",
        xy=(4.75, 2.5),
        xytext=(5.98, 10.5),
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color=DARK_RED,
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": RED, "alpha": 0.96},
        arrowprops={"arrowstyle": "-|>", "color": DARK_RED, "lw": 1.6},
    )

    ax2.set_xlim(0.8, 7.2)
    ax2.set_ylim(0, 108)
    ax2.set_xticks(range(1, 8))
    ax2.set_xticklabels([f"Day {d}" for d in range(1, 8)], fontweight="bold")
    ax2.set_ylabel("Farm Feed Silo Inventory Level (%)")
    ax2.grid(True, linestyle=":", alpha=0.45)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=7.8, ncol=2)

    save_map(fig, out_dir, "scm07_spatiotemporal_drytime_irp")


# ==============================================================================
# 8. Concentric Biosecurity Perimeter & Cross-Dock Map (OP4)
# ==============================================================================

def build_scm08(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(11.4, 7.6))
    ax.set_xlim(-5.3, 5.3)
    ax.set_ylim(-3.95, 4.55)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.0, 4.30, "Supply Chain Map 8: Concentric Biosecurity Perimeter & Two-Echelon Cross-Docking (2E-BA-LRP, OP4)",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)
    ax.text(0.0, 3.94, "Physical zoning decouples 3F breeding nuclei from rural smallholder shedding via corridor C&D stations and bagged cross-docks",
            ha="center", va="center", fontsize=8.6, color=GREY)

    # Outer Ring: Smallholder Periphery (R=3.35)
    c_out = Circle((0, -0.10), 3.35, facecolor="#FFF1F2", edgecolor=DARK_RED, linewidth=2.0, linestyle="--", zorder=1)
    # Middle Ring: Buffer Perimeter + Hubs (R=2.28)
    c_mid = Circle((0, -0.10), 2.28, facecolor="#FEF9C3", edgecolor=AMBER, linewidth=2.0, linestyle="-.", zorder=2)
    # Inner Core: Clean 3F Breeding Zone (R=1.22)
    c_in = Circle((0, -0.10), 1.22, facecolor="#DCFCE7", edgecolor=GREEN, linewidth=2.4, linestyle="-", zorder=3)
    ax.add_patch(c_out)
    ax.add_patch(c_mid)
    ax.add_patch(c_in)

    # Ring Labels cleanly placed in opaque pill badges atop each perimeter arc
    ax.text(0.0, 3.25, "ZONE 3: SMALLHOLDER PERIPHERY (s_SH in [0.20, 0.90])\nNarrow Rural Lanes (V_small) — BARRED From Zone 1!",
            ha="center", va="center", fontsize=7.8, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.22", "fc": "#FFF1F2", "ec": DARK_RED, "alpha": 0.97}, zorder=6)
    ax.text(0.0, 2.22, "ZONE 2: BIOSECURITY BUFFER RING\nEndogenous C&D (y_w) + Bag Cross-Docks (N5)",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#92400E",
            bbox={"boxstyle": "round,pad=0.20", "fc": "#FEF9C3", "ec": AMBER, "alpha": 0.97}, zorder=6)
    ax.text(0.0, 1.15, "ZONE 1: GREEN CORE\nGGP (nu=100) + GP (nu=40) | V_large Clean Only",
            ha="center", va="center", fontsize=7.5, fontweight="bold", color="#065F46",
            bbox={"boxstyle": "round,pad=0.18", "fc": "#DCFCE7", "ec": GREEN, "alpha": 0.97}, zorder=6)

    # Feed Mill outside Mid-Left -> sends V_large bulk truck horizontally below top ring labels
    rbox(ax, -5.15, -0.05, 1.65, 0.88, "Main Feed Mill\n(Clean Depot d0)", "Dispatches V_large\nbulk & bagged tankers", fc=NAVY, ec=SLATE, title_color="white", sub_color="#CBD5E1", tf=7.9, sf=6.8, zorder=5)
    arrow(ax, (-3.48, 0.25), (-2.10, 0.05), color=BLUE, lw=2.0, zorder=5)
    arrow(ax, (-3.48, 0.55), (-0.64, -0.15), color=BLUE, lw=2.2, rad=-0.18, zorder=4)

    # Core nodes
    rbox(ax, -0.62, -0.82, 1.24, 0.86, "GGP + GP\nFarms", "Peak Risk:\n69.1 -> 0.36!", fc="white", ec=GREEN, lw=1.7, tf=7.8, sf=6.8, zorder=6)

    # Two Perimeter Hubs on Zone 2 Circle
    rbox(ax, -2.72, -0.82, 1.42, 0.86, "C&D Bay y_w*\n+ Bag Hub 1", "25-50 kg Transfer\n(delta_w = 0.08)", fc="white", ec=AMBER, lw=1.8, tf=7.3, sf=6.5, zorder=5)
    rbox(ax, 1.32, -0.82, 1.42, 0.86, "C&D Bay y_w*\n+ Bag Hub 2", "Echelon Switch\nV_large -> V_sm", fc="white", ec=AMBER, lw=1.8, tf=7.3, sf=6.5, zorder=5)
    arrow(ax, (-1.28, -0.35), (-0.64, -0.35), color=GREEN, lw=2.0, ls=":", zorder=6)

    # Outer Smallholder Nodes
    sh_pts = [(-4.05, -1.85, "SH 1"), (-1.95, -3.05, "SH 2"), (1.70, -2.95, "SH 3"), (3.70, -1.25, "SH 4")]
    for sx, sy, sl in sh_pts:
        rbox(ax, sx - 0.50, sy - 0.28, 1.00, 0.56, sl, "V_small Only", fc="white", ec=DARK_RED, lw=1.4, tf=7.6, sf=6.5, zorder=5)

    arrow(ax, (-2.35, -0.84), (-3.55, -1.55), color=AMBER, lw=2.0, zorder=5)
    arrow(ax, (-1.85, -0.84), (-1.90, -2.75), color=AMBER, lw=2.0, zorder=5)
    arrow(ax, (1.85, -0.84), (1.75, -2.65), color=AMBER, lw=2.0, zorder=5)
    arrow(ax, (2.45, -0.80), (3.40, -0.95), color=AMBER, lw=2.0, zorder=5)

    # Prohibited red cross line from SH -> Zone 1
    arrow(ax, (-1.50, -2.75), (-0.30, -0.84), color=DARK_RED, lw=1.6, ls="--", zorder=5)
    ax.text(-1.12, -1.82, "BLOCKED\n(No V_small\nin Core!)", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.14", "fc": "#FEE2E2", "ec": DARK_RED}, zorder=6)

    ax.text(0.0, -3.72, "Exact Simulation Result (Section 6.4, Fig. 27): Policy P3 cuts GGP bottleneck risk by -99.5% (69.14 -> 0.36) even when smallholder shedding reaches s_SH = 0.90.",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color="#065F46",
            bbox={"boxstyle": "round,pad=0.22", "fc": LIGHT_GREEN, "ec": GREEN})

    save_map(fig, out_dir, "scm08_concentric_perimeter_hub")


# ==============================================================================
# 9. Vet-to-OR Epistemic Uncertainty Propagation Map (OP3 & U2b)
# ==============================================================================

def build_scm09(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.6, 5.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(5.0, 5.12, "Supply Chain Map 9: Veterinary Swab-to-Solver Epistemic Uncertainty Propagation Pipeline (OP3 & U2b)",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)
    ax.text(5.0, 4.78, "Bridging empirical veterinary diagnostics with Single-Valued Neutrosophic / Triangular Fuzzy dual cuts and ex-post risk auditing",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # 4 chained stages across the figure
    rbox(ax, 0.30, 2.15, 2.05, 1.85, "Stage 1: Vet Field & Lab\nCalibration Trials",
         "- Parker '25: 2,004 swabs,\n  3 C&D wash sites\n- Urbaniec '25: trailer loads\n- Bolo '25: electro-nanospray\n- Galvis '24/'25: GPS decay",
         fc=LIGHT_RED, ec=RED, lw=1.7, tf=8.6, sf=7.3)

    rbox(ax, 2.80, 2.15, 2.25, 1.85, "Stage 2: SVNS / TFN Link\nParameterization (T, I, F)",
         "- Farm shedding s_tilde\n- Transit decay lambda_tilde\n- Wash efficacy e_tilde:\n  (0.70, 0.85, 0.95) governed\n  by mud, temp & dwell time",
         fc=LIGHT_AMBER, ec=AMBER, lw=1.7, tf=8.6, sf=7.3)

    rbox(ax, 5.50, 2.15, 2.05, 1.85, "Stage 3: Proposition 3 Dual\nCrispification (U2b)",
         "Avoids Pitfall 3 sign flip!\nDual residual:\n  U_alpha(delta_tilde) =\n  1 - L_alpha(e_tilde)\nPreserves linear B&P duals",
         fc=LIGHT_BLUE, ec=BLUE, lw=1.7, tf=8.6, sf=7.3)

    rbox(ax, 8.00, 2.15, 1.75, 1.85, "Stage 4: Ex-Post 3-Pt\nRisk Replay Audit",
         "Exact route r* replayed\nacross fuzzy extremes:\n[Omega_L, Omega_M, Omega_R]\n= [4.00, 12.00, 24.00]\nCertified vs. cap eps",
         fc=LIGHT_GREEN, ec=GREEN, lw=1.7, tf=8.6, sf=7.3)

    for x0, x1, lbl in [(2.37, 2.78, "Bayesian\nElicit"), (5.07, 5.48, "SVNS -> TFN\nalpha-Cut"), (7.57, 7.98, "Fixed Route\nEvaluation")]:
        arrow(ax, (x0, 3.07), (x1, 3.07), color=SLATE, lw=2.3)
        ax.text((x0 + x1) / 2, 4.18, lbl, ha="center", va="center", fontsize=7.4, fontweight="bold", color=SLATE)

    # Bottom contrast strip vs U2a & U2c
    rbox(ax, 0.30, 0.45, 9.45, 1.15, "Why Standard OR Uncertainty Paradigms (U2a & U2c) Fail on Imperfect C&D:",
         "- U2a Expected-Value Collapse (5/8 U2 OR studies, e.g., Ghosh & Roy '23; Jimenez '07): Collapses (0.70, 0.85, 0.95) to 0.8375 -> Risk = 13.00 (alpha-blind, misses right-tail failure).\n"
         "- U2c In-Solver Fuzzy Dominance (3/8 U2 OR studies): Incompatible with linear dual prices inside Set-Partitioning Branch-and-Price.\n"
         "- U2b Dual alpha-Cut + Ex-Post Audit (0/8 prior -> BA-VRP / BA-LRP Target): Conservative upper residual guarantee + zero dual distortion.",
         fc=LIGHT_BG, ec=GREY, lw=1.4, tf=8.5, sf=7.4)

    save_map(fig, out_dir, "scm09_epistemic_uncertainty_map")


# ==============================================================================
# 10. Three-Layer Physical-Economic-Digital Governance Map
# ==============================================================================

def build_scm10(out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.6, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5.0, 5.92, "Supply Chain Map 10: Three-Layer Physical, Financial-Policy & Digital-Twin Governance Architecture",
            ha="center", va="center", fontsize=11.4, fontweight="bold", color=SLATE)
    ax.text(5.0, 5.58, "Connecting farm infrastructure, economic biosecurity incentives, and real-time sensor ledgers into exact BA-VRP / BA-LRP decision support",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # 3 horizontal swimlane layers
    layers = [
        (3.85, 1.35, "LAYER 3: DIGITAL TWIN\n& DATA LAYER\n(Telemetry, GPS & Ledger)", LIGHT_BLUE, BLUE),
        (2.15, 1.35, "LAYER 2: FINANCIAL &\nCONTRACT LAYER\n(CAPEX & 3PL Rules)", LIGHT_AMBER, AMBER),
        (0.45, 1.35, "LAYER 1: PHYSICAL\nINFRASTRUCTURE\n(Mills, C&D & Farms)", LIGHT_GREEN, GREEN),
    ]
    for y, h, title, fc, ec in layers:
        band = FancyBboxPatch((0.25, y), 9.50, h, boxstyle="round,pad=0.04,rounding_size=0.08", facecolor=fc, edgecolor=ec, linewidth=1.7, zorder=1)
        ax.add_patch(band)
        ax.text(1.42, y + h / 2, title, ha="center", va="center", fontsize=8.1, fontweight="bold", color=SLATE, zorder=2)

    # Nodes inside Layer 3 (y=4.02..5.00)
    l3_nodes = [
        (2.70, "Silo Ultrasonic Sensors", "Real-time bin levels (Raba '22)\nFeeds dynamic BA-IRP triggers"),
        (5.05, "GPS Fleet Telemetry", "Logs V_large/V_small routes\nDetects cross-zone violations"),
        (7.40, "Electronic C&D Ledger", "Timestamped dwell & temp QR\nCertifies delta_w before GGP gate"),
    ]
    for x, t, s in l3_nodes:
        rbox(ax, x, 4.02, 2.15, 0.98, t, s, fc="white", ec=BLUE, tf=8.1, sf=7.0, zorder=3)

    # Nodes inside Layer 2 (y=2.32..3.30)
    l2_nodes = [
        (2.70, "Public-Private C&D Grants", "Co-funds municipal y_w hubs\nOffsets smallholder wash CAPEX"),
        (5.05, "3PL Wash Compliance Clause", "Tiered freight penalties if\nbackhaul omits certified C&D"),
        (7.40, "Pareto Risk Budget Policy", "Sets enforceable O2 cap eps\nprotecting national GGP nuclei"),
    ]
    for x, t, s in l2_nodes:
        rbox(ax, x, 2.32, 2.15, 0.98, t, s, fc="white", ec=AMBER, tf=8.1, sf=7.0, zorder=3)

    # Nodes inside Layer 1 (y=0.62..1.60)
    l1_nodes = [
        (2.70, "Feed Mills & 2E Cross-Docks", "Bulk tankers -> perimeter bag\ntransfer hubs (N5, OP4)"),
        (5.05, "Regional C&D Wash Bays", "Thermal TADD & disinfectant\nreset stations w in W (N3/N4)"),
        (7.40, "3F Nucleus & Smallholders", "GGP/GP protected cores vs.\nV_small rural farm clusters"),
    ]
    for x, t, s in l1_nodes:
        rbox(ax, x, 0.62, 2.15, 0.98, t, s, fc="white", ec=GREEN, tf=8.1, sf=7.0, zorder=3)

    # Vertical bidirectional governance connectors between layers
    for xc in [3.77, 6.12, 8.47]:
        arrow(ax, (xc, 3.98), (xc, 3.34), color=NAVY, lw=1.7, style="<->", ms=10, zorder=4)
        arrow(ax, (xc, 2.28), (xc, 1.64), color=SLATE, lw=1.7, style="<->", ms=10, zorder=4)

    # Horizontal arrows linking Engine flow in Layer 3 & Layer 1
    arrow(ax, (4.87, 4.51), (5.03, 4.51), color=BLUE, lw=1.8, zorder=4)
    arrow(ax, (7.22, 4.51), (7.38, 4.51), color=BLUE, lw=1.8, zorder=4)
    arrow(ax, (4.87, 1.11), (5.03, 1.11), color=GREEN, lw=1.8, zorder=4)
    arrow(ax, (7.22, 1.11), (7.38, 1.11), color=GREEN, lw=1.8, zorder=4)

    save_map(fig, out_dir, "scm10_three_layer_governance")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    args = parser.parse_args()
    out_dir = Path(args.repo).resolve() / "figures/supply_chain_maps"

    set_style()
    build_scm01(out_dir)
    build_scm02(out_dir)
    build_scm03(out_dir)
    build_scm04(out_dir)
    build_scm05(out_dir)
    build_scm06(out_dir)
    build_scm07(out_dir)
    build_scm08(out_dir)
    build_scm09(out_dir)
    build_scm10(out_dir)
    print(f"All 10 Supply Chain Maps written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
