#!/opt/homebrew/opt/python@3.14/bin/python3.14
"""Generate Group D Macro-Scale & Multi-Region Supply Chain Maps (scm16-scm20).

Expands visual scale to full 9-tier global-to-fork chains, 3-province 40+ node
GIS corridors, macro-meso-micro fractal zoom views, proportional Sankey flows,
and multi-integrator national ecosystem governance.

Reuses the palette, equal-aspect canvas helpers, and 12 vector icon primitives
from build_group_c_iconic_maps.py without modifying any existing scripts.
"""

from __future__ import annotations

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import argparse
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from matplotlib.patches import Arc, Circle, Polygon, Rectangle, Wedge
import numpy as np

from build_group_c_iconic_maps import (
    AMBER,
    BLUE,
    DARK_RED,
    GREEN,
    GREY,
    LIGHT_AMBER,
    LIGHT_BG,
    LIGHT_BLUE,
    LIGHT_GREEN,
    LIGHT_GREY,
    LIGHT_PURPLE,
    LIGHT_RED,
    NAVY,
    PURPLE,
    RED,
    SKY,
    SLATE,
    arrow,
    draw_bag_truck,
    draw_barn,
    draw_bulk_truck,
    draw_cloud_iot,
    draw_crossdock,
    draw_factory,
    draw_plant,
    draw_qr_badge,
    draw_shield,
    draw_silo,
    draw_virus,
    draw_wash_arch,
    new_canvas,
    rbox,
    save_map,
    set_style,
)


# ==============================================================================
# 5 Additional Macro-Scale Pure-Vector Icons (1:1 equal-aspect safe)
# ==============================================================================

def draw_cargo_ship(ax, cx: float, cy: float, s: float = 1.0, fc: str = NAVY, ec: str = SLATE, z: int = 6) -> None:
    """Ocean bulk grain carrier with cargo hatches, bridge & water wave."""
    hull = Polygon(
        [(cx - 0.50 * s, cy + 0.02 * s), (cx + 0.50 * s, cy + 0.02 * s),
         (cx + 0.36 * s, cy - 0.22 * s), (cx - 0.38 * s, cy - 0.22 * s)],
        closed=True, facecolor=fc, edgecolor=ec, lw=1.3, zorder=z,
    )
    ax.add_patch(hull)
    # Cargo hatches along deck
    for hx in (cx - 0.36 * s, cx - 0.14 * s):
        ax.add_patch(Rectangle((hx, cy + 0.02 * s), 0.17 * s, 0.11 * s, facecolor=AMBER, edgecolor=ec, lw=1.0, zorder=z + 1))
    # Rear bridge / superstructure + funnel
    ax.add_patch(Rectangle((cx + 0.12 * s, cy + 0.02 * s), 0.26 * s, 0.24 * s, facecolor="white", edgecolor=ec, lw=1.1, zorder=z + 1))
    ax.add_patch(Rectangle((cx + 0.24 * s, cy + 0.26 * s), 0.09 * s, 0.12 * s, facecolor=DARK_RED, edgecolor=ec, lw=0.9, zorder=z))
    # Waterline waves
    wx = np.linspace(cx - 0.52 * s, cx + 0.52 * s, 25)
    wy = cy - 0.27 * s + 0.03 * s * np.sin(np.linspace(0, 4 * np.pi, 25))
    ax.plot(wx, wy, color=BLUE, lw=1.5, zorder=z + 2)


def draw_port_crane(ax, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_BLUE, ec: str = NAVY, z: int = 6) -> None:
    """Deep-sea maritime gantry crane with quay slab and grain grab."""
    # Quay concrete deck
    ax.add_patch(Rectangle((cx - 0.45 * s, cy - 0.30 * s), 0.90 * s, 0.10 * s, facecolor="#94A3B8", edgecolor=SLATE, lw=1.0, zorder=z))
    # A-frame legs
    ax.plot([cx - 0.22 * s, cx - 0.04 * s, cx + 0.14 * s], [cy - 0.20 * s, cy + 0.32 * s, cy - 0.20 * s], color=ec, lw=2.2, zorder=z + 1)
    # Horizontal boom extending right over vessel side
    ax.plot([cx - 0.32 * s, cx + 0.44 * s], [cy + 0.24 * s, cy + 0.24 * s], color=DARK_RED, lw=2.4, zorder=z + 2)
    # Cable + grab bucket
    ax.plot([cx + 0.32 * s, cx + 0.32 * s], [cy + 0.24 * s, cy - 0.02 * s], color=SLATE, lw=1.2, ls="--", zorder=z + 2)
    ax.add_patch(Rectangle((cx + 0.24 * s, cy - 0.10 * s), 0.16 * s, 0.10 * s, facecolor=AMBER, edgecolor=SLATE, lw=1.0, zorder=z + 3))


def draw_checkpoint_gate(ax, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_AMBER, ec: str = DARK_RED, z: int = 7) -> None:
    """Provincial veterinary quarantine checkpoint booth + striped barrier arm."""
    # Guard booth
    ax.add_patch(Rectangle((cx - 0.38 * s, cy - 0.24 * s), 0.26 * s, 0.34 * s, facecolor=fc, edgecolor=SLATE, lw=1.2, zorder=z))
    ax.add_patch(Rectangle((cx - 0.41 * s, cy + 0.10 * s), 0.32 * s, 0.07 * s, facecolor=NAVY, edgecolor=SLATE, lw=1.0, zorder=z + 1))
    ax.add_patch(Rectangle((cx - 0.33 * s, cy - 0.05 * s), 0.16 * s, 0.11 * s, facecolor="white", edgecolor=SLATE, lw=0.8, zorder=z + 1))
    # Barrier post + red/white striped boom arm
    ax.add_patch(Rectangle((cx - 0.05 * s, cy - 0.24 * s), 0.08 * s, 0.26 * s, facecolor=SLATE, zorder=z))
    for k, col in enumerate((ec, "white", ec, "white")):
        ax.add_patch(Rectangle((cx + k * 0.11 * s, cy - 0.02 * s), 0.11 * s, 0.07 * s, facecolor=col, edgecolor=SLATE, lw=0.7, zorder=z + 1))
    # Alert beacon
    ax.add_patch(Circle((cx - 0.01 * s, cy + 0.08 * s), 0.055 * s, facecolor=ec, edgecolor="white", lw=0.8, zorder=z + 2))


def draw_retail_market(ax, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_PURPLE, ec: str = PURPLE, z: int = 6) -> None:
    """Downstream retail & cold-chain market stall with striped awning."""
    w, h = 0.68 * s, 0.36 * s
    x0, y0 = cx - w / 2, cy - 0.28 * s
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="white", edgecolor=SLATE, lw=1.3, zorder=z))
    # Awning stripes
    for k in range(4):
        col = ec if k % 2 == 0 else "white"
        ax.add_patch(Rectangle((x0 - 0.04 * s + k * 0.19 * s, y0 + h), 0.19 * s, 0.14 * s, facecolor=col, edgecolor=SLATE, lw=0.9, zorder=z + 1))
    # Display glass + door
    ax.add_patch(Rectangle((x0 + 0.07 * s, y0 + 0.08 * s), 0.28 * s, 0.20 * s, facecolor=LIGHT_BLUE, edgecolor=BLUE, lw=0.9, zorder=z + 1))
    ax.add_patch(Rectangle((x0 + 0.42 * s, y0), 0.18 * s, 0.26 * s, facecolor=fc, edgecolor=SLATE, lw=0.9, zorder=z + 1))


def draw_biogas_plant(ax, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_GREEN, ec: str = GREEN, z: int = 6) -> None:
    """Anaerobic biogas digester & circular waste-valorization unit."""
    ax.add_patch(Rectangle((cx - 0.34 * s, cy - 0.24 * s), 0.68 * s, 0.24 * s, facecolor=fc, edgecolor=ec, lw=1.3, zorder=z))
    ax.add_patch(Wedge((cx, cy), 0.34 * s, 0, 180, facecolor=ec, edgecolor=SLATE, lw=1.1, zorder=z + 1))
    # Circular recycle arrow inside lower rectangle
    ax.add_patch(Arc((cx, cy - 0.12 * s), 0.20 * s, 0.16 * s, angle=0, theta1=30, theta2=310, color="#065F46", lw=1.5, zorder=z + 2))


def draw_sankey_ribbon(
    ax,
    x0: float,
    y0_bot: float,
    y0_top: float,
    x1: float,
    y1_bot: float,
    y1_top: float,
    fc: str,
    alpha: float = 0.45,
    ec: str = "none",
    lw: float = 0.0,
    z: int = 3,
    n_pts: int = 36,
) -> None:
    """Draw a smooth cubic S-curve Sankey flow band between two vertical intervals."""
    t = np.linspace(0.0, 1.0, n_pts)
    ease = 3.0 * t**2 - 2.0 * t**3
    xs = x0 + (x1 - x0) * t
    top_y = y0_top + (y1_top - y0_top) * ease
    bot_y = y0_bot + (y1_bot - y0_bot) * ease
    pts = list(zip(xs, top_y)) + list(zip(xs[::-1], bot_y[::-1]))
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, alpha=alpha, edgecolor=ec, linewidth=lw, zorder=z))


# ==============================================================================
# 16. Mega 9-Tier Global-to-Fork Supply Chain Map
# ==============================================================================

def build_scm16(out_dir: Path) -> None:
    W, H = 16.5, 8.8
    fig, ax = new_canvas(W, H)

    ax.text(8.25, 8.46, "Supply Chain Map 16: Full 9-Tier Global-to-Fork Mega Livestock & Feed Supply Chain Architecture",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color=SLATE)
    ax.text(8.25, 8.08, "Expanding BA-VRP/BA-LRP into global raw-grain sourcing, regional multi-mill production, dual-fleet biosecurity, slaughter & circular recovery",
            ha="center", va="center", fontsize=8.9, color=GREY)

    # Top Geographic Scale Ruler (y=7.30..7.78)
    scale_bands = [
        (0.35, 4.40, "I. UPSTREAM SOURCING (100 - 10,000 km)", "#EFF6FF", NAVY),
        (4.95, 6.45, "II. MIDSTREAM BIOSECURE ROUTING & FARMING CORE (5 - 150 km)", "#ECFDF5", GREEN),
        (11.60, 4.55, "III. DOWNSTREAM PROTEIN & COLD CHAIN (10 - 300 km)", "#FDF2F8", PURPLE),
    ]
    for sx, sw, sttl, sfc, sec in scale_bands:
        rbox(ax, sx, 7.28, sw, 0.44, fc=sfc, ec=sec, lw=1.4, zorder=2, rounding=0.08)
        ax.text(sx + sw / 2, 7.50, sttl, ha="center", va="center", fontsize=7.4, fontweight="bold", color=sec)

    # Background macro zone containers (y=2.35..7.12)
    rbox(ax, 0.35, 2.35, 4.40, 4.78, fc="#F8FAFC", ec=NAVY, lw=1.5, ls="--", zorder=1, rounding=0.14)
    rbox(ax, 4.95, 2.35, 6.45, 4.78, fc="#F7FEFA", ec=GREEN, lw=1.8, zorder=1, rounding=0.14)
    rbox(ax, 11.60, 2.35, 4.55, 4.78, fc="#FDF9FC", ec=PURPLE, lw=1.5, ls="--", zorder=1, rounding=0.14)

    # ---- ZONE I: 3 Upstream Tiers (x=0.52..4.55) ----
    # Tier -3: Global Grain Shipments
    rbox(ax, 0.50, 3.00, 1.25, 3.85, fc="white", ec=NAVY, lw=1.4, zorder=2)
    draw_cargo_ship(ax, 1.12, 6.00, s=0.90, fc=NAVY, ec=SLATE)
    ax.text(1.12, 4.95, "Tier -3\nGlobal Bulk\nGrain Vessel", ha="center", va="center", fontsize=7.7, fontweight="bold", color=NAVY)
    ax.text(1.12, 3.85, "Soybean meal,\ncorn, amino\n& premix\n(70% import)", ha="center", va="center", fontsize=6.7, color=GREY)

    # Tier -2: Port & Elevators
    rbox(ax, 1.92, 3.00, 1.28, 3.85, fc=LIGHT_BLUE, ec=BLUE, lw=1.4, zorder=2)
    draw_port_crane(ax, 2.56, 6.12, s=0.82, fc=LIGHT_BLUE, ec=NAVY)
    draw_silo(ax, 2.56, 4.92, s=0.76, fc="white", ec=BLUE)
    ax.text(2.56, 4.02, "Tier -2\nPort Terminal\n& Elevators", ha="center", va="center", fontsize=7.6, fontweight="bold", color=NAVY)
    ax.text(2.56, 3.35, "30% local grain\n+ port storage", ha="center", va="center", fontsize=6.6, color=SLATE)

    # Tier -1: Multi-Mill Production Network (3 regional mills)
    rbox(ax, 3.36, 3.00, 1.24, 3.85, fc="white", ec=BLUE, lw=1.5, zorder=2)
    ax.text(3.98, 6.62, "Tier -1\nMulti-Mill Hub", ha="center", va="center", fontsize=7.7, fontweight="bold", color=NAVY)
    for my, mlbl in [(5.78, "M1 North"), (4.62, "M2 Central"), (3.48, "M3 South")]:
        rbox(ax, 3.45, my - 0.34, 1.06, 0.80, fc=LIGHT_BLUE, ec=BLUE, lw=1.1, zorder=3, rounding=0.07)
        draw_factory(ax, 3.98, my + 0.16, s=0.44, fc="white", ec=NAVY, z=6)
        ax.text(3.98, my - 0.18, mlbl, ha="center", va="center", fontsize=6.4, fontweight="bold", color=SLATE, zorder=6)

    arrow(ax, (1.77, 5.20), (1.90, 5.20), color=NAVY, lw=2.0, ms=11)
    arrow(ax, (3.22, 5.20), (3.34, 5.20), color=BLUE, lw=2.0, ms=11)

    # ---- ZONE II: 3 Core OR Routing & Farming Tiers (x=5.12..11.22) ----
    # Tier 0: Dual Fleet + Cross-Dock Hubs
    rbox(ax, 5.12, 2.85, 1.85, 4.05, fc="white", ec=BLUE, lw=1.5, zorder=2)
    ax.text(6.04, 6.65, "Tier 0: Dual Fleet\n& 2E Cross-Docks", ha="center", va="center", fontsize=7.9, fontweight="bold", color=NAVY)
    rbox(ax, 5.24, 5.25, 1.61, 1.05, fc="#EFF6FF", ec=BLUE, lw=1.2, zorder=3)
    draw_bulk_truck(ax, 6.04, 5.92, s=0.72, fc=BLUE, ec=NAVY, z=6)
    ax.text(6.04, 5.45, "V_large Silo Tankers\n(65% Clean Highways)", ha="center", va="center", fontsize=6.6, fontweight="bold", color=NAVY, zorder=6)

    rbox(ax, 5.24, 4.00, 1.61, 1.05, fc=LIGHT_AMBER, ec=AMBER, lw=1.2, zorder=3)
    draw_crossdock(ax, 6.04, 4.65, s=0.68, fc="white", ec=AMBER, z=6)
    ax.text(6.04, 4.20, "2E Bag Hubs H1-H3\n(Echelon Decouple)", ha="center", va="center", fontsize=6.6, fontweight="bold", color="#92400E", zorder=6)

    rbox(ax, 5.24, 2.98, 1.61, 0.88, fc="#FFF7ED", ec=RED, lw=1.2, zorder=3)
    draw_bag_truck(ax, 6.04, 3.55, s=0.64, fc=AMBER, ec=SLATE, z=6)
    ax.text(6.04, 3.16, "V_small Rural Fleet\n(35% Bagged Feed)", ha="center", va="center", fontsize=6.4, fontweight="bold", color=DARK_RED, zorder=6)

    # Tier +1: C&D Network
    rbox(ax, 7.22, 2.85, 1.80, 4.05, fc="#ECFDF5", ec=GREEN, lw=2.0, zorder=2)
    ax.text(8.12, 6.65, "Tier +1: Regional\nC&D Bay Network", ha="center", va="center", fontsize=7.9, fontweight="bold", color="#065F46")
    draw_wash_arch(ax, 7.95, 5.65, s=0.95, fc="white", ec=GREEN, z=6)
    draw_shield(ax, 8.62, 5.92, s=0.62, fc=GREEN, z=8)
    ax.text(8.12, 4.82, "Open Bays W1-W4\n(y_w in {0,1})", ha="center", va="center", fontsize=7.4, fontweight="bold", color="#065F46")
    ax.text(8.12, 4.30, "Imperfect wash:\nrho_dep = delta_w * rho_arr\nTADD 24-72h Dry Lock", ha="center", va="center", fontsize=6.6, color=SLATE)
    draw_qr_badge(ax, 8.12, 3.38, s=0.82, ec=NAVY, z=7)
    ax.text(8.12, 2.98, "Electronic QR Gate", ha="center", va="center", fontsize=6.6, fontweight="bold", color=NAVY)

    # Tier +2: 4-Tier Livestock Network
    rbox(ax, 9.22, 2.60, 2.06, 4.35, fc="white", ec=SLATE, lw=1.5, zorder=2)
    ax.text(10.25, 6.72, "Tier +2: Livestock Tiers", ha="center", va="center", fontsize=7.9, fontweight="bold", color=SLATE)
    farm_rows = [
        (5.65, LIGHT_GREEN, GREEN, "GGP Nuclei", "nu=100 | s=0 | Safe", False),
        (4.68, LIGHT_BLUE, BLUE, "GP Multipliers", "nu=40 | Clean", False),
        (3.71, LIGHT_AMBER, AMBER, "PS Sow Units", "nu=20 | Mixed", False),
        (2.74, LIGHT_RED, DARK_RED, "3F + SH Farms", "s in [0.25, 0.85]", True),
    ]
    for fy, ffc, fec, ftl, fsub, fbad in farm_rows:
        rbox(ax, 9.31, fy, 1.88, 0.80, fc=ffc, ec=fec, lw=1.2, zorder=3, rounding=0.07)
        draw_barn(ax, 9.58, fy + 0.42, s=0.44, fc="white", ec=fec, z=6)
        if fbad:
            draw_virus(ax, 11.02, fy + 0.56, s=0.30, color=DARK_RED, z=8)
        ax.text(9.88, fy + 0.54, ftl, ha="left", va="center", fontsize=6.6, fontweight="bold", color=SLATE, zorder=6)
        ax.text(9.88, fy + 0.24, fsub, ha="left", va="center", fontsize=5.9, color=SLATE, zorder=6)

    arrow(ax, (4.62, 5.20), (5.10, 5.20), color=BLUE, lw=2.3, ms=12)
    arrow(ax, (6.99, 5.05), (7.20, 5.05), color=GREEN, lw=2.2, ms=12)
    arrow(ax, (9.04, 5.05), (9.24, 5.05), color=GREEN, lw=2.2, ms=12)

    # ---- ZONE III: 3 Downstream Protein Tiers (x=11.78..16.00) ----
    # Tier +3: Live-Hog Collectors & Provincial Checkpoints
    rbox(ax, 11.78, 3.00, 1.32, 3.85, fc=LIGHT_AMBER, ec=AMBER, lw=1.4, zorder=2)
    draw_checkpoint_gate(ax, 12.44, 5.88, s=0.88, fc="white", ec=DARK_RED)
    draw_bag_truck(ax, 12.44, 4.78, s=0.72, fc=RED, ec=SLATE)
    ax.text(12.44, 3.92, "Tier +3\nLive-Hog Haul\n& Checkpoints", ha="center", va="center", fontsize=7.3, fontweight="bold", color="#92400E")
    ax.text(12.44, 3.30, "Inter-province\nvet inspection", ha="center", va="center", fontsize=6.4, color=SLATE)

    # Tier +4: Abattoirs & Cold-Chain
    rbox(ax, 13.26, 3.00, 1.30, 3.85, fc=LIGHT_RED, ec=DARK_RED, lw=1.4, zorder=2)
    draw_plant(ax, 13.88, 5.88, s=0.85, fc="white", ec=DARK_RED)
    draw_virus(ax, 14.32, 6.22, s=0.40, color=DARK_RED)
    ax.text(13.91, 4.78, "Tier +4\nIndustrial\nAbattoirs", ha="center", va="center", fontsize=7.4, fontweight="bold", color=DARK_RED)
    ax.text(13.91, 3.65, "Carcass chilling,\nslaughter & high\nfomite exit load", ha="center", va="center", fontsize=6.4, color=SLATE)

    # Tier +5: Retail, Wet Markets & Export
    rbox(ax, 14.72, 3.00, 1.28, 3.85, fc=LIGHT_PURPLE, ec=PURPLE, lw=1.4, zorder=2)
    draw_retail_market(ax, 15.36, 5.88, s=0.88, fc=LIGHT_PURPLE, ec=PURPLE)
    ax.text(15.36, 4.78, "Tier +5\nRetail, Wet\nMarkets & Export", ha="center", va="center", fontsize=7.3, fontweight="bold", color="#831843")
    ax.text(15.36, 3.65, "Cold-chain\nsupermarkets (58%)\n& wet stalls (42%)", ha="center", va="center", fontsize=6.3, color=SLATE)

    arrow(ax, (11.26, 4.95), (11.76, 4.95), color=AMBER, lw=2.2, ms=12)
    arrow(ax, (13.12, 4.95), (13.24, 4.95), color=DARK_RED, lw=2.0, ms=11)
    arrow(ax, (14.58, 4.95), (14.70, 4.95), color=PURPLE, lw=2.0, ms=11)

    # ---- Bottom Circular Recovery & Reverse Fomite Corridor (y=0.98..2.12) ----
    rbox(ax, 0.35, 0.98, 15.80, 1.14, fc="#FFF5F5", ec=DARK_RED, lw=1.5, zorder=2, rounding=0.12)
    ax.text(0.60, 1.92, "CIRCULAR RECOVERY & REVERSE FOMITE CORRIDOR (Must Be Intercepted at Regional C&D Network Tier +1)",
            ha="left", va="center", fontsize=7.6, fontweight="bold", color=DARK_RED)

    # Circular / Reverse Cards inside bottom corridor
    rbox(ax, 11.10, 1.12, 4.85, 0.62, fc="white", ec=DARK_RED, lw=1.3, zorder=3)
    draw_biogas_plant(ax, 11.52, 1.43, s=0.58, fc=LIGHT_GREEN, ec=GREEN, z=6)
    ax.text(13.85, 1.43, "Rendering, Biogas & Slaughter Return\n(High ASF Load -> Blocked From Core)",
            ha="center", va="center", fontsize=6.6, fontweight="bold", color=DARK_RED, zorder=6)

    rbox(ax, 5.15, 1.12, 5.55, 0.62, fc="#ECFDF5", ec=GREEN, lw=1.5, zorder=3)
    draw_wash_arch(ax, 5.58, 1.43, s=0.54, fc="white", ec=GREEN, z=6)
    ax.text(8.22, 1.43, "Reverse Intercept: TADD Thermal Wash + Bag Sanitization\nStops Backhaul Spillover Into Mills M1-M3 & GGP Core",
            ha="center", va="center", fontsize=6.7, fontweight="bold", color="#065F46", zorder=6)

    rbox(ax, 0.55, 1.12, 4.25, 0.62, fc="white", ec=BLUE, lw=1.3, zorder=3)
    draw_shield(ax, 0.96, 1.43, s=0.52, fc=GREEN, z=6)
    ax.text(2.92, 1.43, "Cleared Clean Return to Mills M1-M3\n(Certified rho_dep <= eps)", ha="center", va="center", fontsize=6.8, fontweight="bold", color=NAVY, zorder=6)

    arrow(ax, (13.91, 2.98), (13.91, 1.76), color=DARK_RED, lw=2.2, ls="--", ms=12)
    arrow(ax, (11.08, 1.43), (10.72, 1.43), color=DARK_RED, lw=2.2, ls="--", ms=12)
    arrow(ax, (5.13, 1.43), (4.82, 1.43), color=GREEN, lw=2.2, ms=12)
    arrow(ax, (3.98, 1.76), (3.98, 2.98), color=GREEN, lw=2.2, ms=12)

    # Bottom Scale & Research Gap Footer (y=0.20..0.78)
    rbox(ax, 0.35, 0.20, 15.80, 0.58, fc=LIGHT_BG, ec=GREY, lw=1.1, zorder=2, rounding=0.08)
    ax.text(8.25, 0.49, "Macro Literature Scope: Prior feed VRP papers (13/13) model ONLY Tier -1 -> Tier 0 (bulk) -> Tier +2 (undifferentiated farms);  "
            "Full 9-Tier + Circular Reverse Coupling remains wide open (OP2, OP4, OP6).",
            ha="center", va="center", fontsize=7.3, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm16_macro_end_to_end_9tier_sc")


# ==============================================================================
# 17. Large-Scale Inter-Provincial Multi-Mill Network (40+ Nodes GIS Map)
# ==============================================================================

def build_scm17(out_dir: Path) -> None:
    W, H = 16.5, 9.0
    fig, ax = new_canvas(W, H)

    ax.text(8.25, 8.68, "Supply Chain Map 17: Large-Scale Inter-Provincial Multi-Mill & Multi-Region Biosecure Network (40+ Spatial Nodes)",
            ha="center", va="center", fontsize=11.8, fontweight="bold", color=SLATE)
    ax.text(8.25, 8.30, "Macro-regional topology linking 2 ports, 4 feed mills, 6 C&D bays, 4 cross-docks, 2 vet checkpoints, 3 abattoirs & 34 tiered farm clusters",
            ha="center", va="center", fontsize=8.8, color=GREY)

    # Main GIS Map Frame: x=0.35..12.60, y=0.35..7.95
    mx0, my0, mw, mh = 0.35, 0.35, 12.25, 7.60
    rbox(ax, mx0, my0, mw, mh, fc="#F8FAFC", ec=SLATE, lw=1.8, zorder=1, rounding=0.14)

    # Coastal ocean strip along far right inside map
    rbox(ax, mx0 + mw - 1.35, my0 + 0.08, 1.27, mh - 0.16, fc="#DBEAFE", ec="none", lw=0, zorder=1, rounding=0.08)
    ax.text(mx0 + mw - 0.65, my0 + 3.80, "COASTAL PORT CORRIDOR", ha="center", va="center", rotation=90, fontsize=8.2, fontweight="bold", color=BLUE, zorder=2)

    # 3 Provincial Zones stacked inside map
    # Province A (North): y=5.55..7.82
    rbox(ax, 0.50, 5.58, 10.65, 2.22, fc="#ECFDF5", ec=GREEN, lw=1.2, ls="--", zorder=2, rounding=0.12, alpha=0.60)
    ax.text(0.70, 7.56, "PROVINCE A — NORTHERN UPLAND BIOSECURE CORE (Protected GGP/GP Sanctuaries)", ha="left", va="center", fontsize=7.9, fontweight="bold", color="#065F46", zorder=4)

    # Province B (Central): y=3.05..5.42
    rbox(ax, 0.50, 3.05, 10.65, 2.38, fc="#EFF6FF", ec=BLUE, lw=1.2, ls="--", zorder=2, rounding=0.12, alpha=0.55)
    ax.text(0.70, 5.20, "PROVINCE B — CENTRAL HIGHWAY CORRIDOR (Mills, C&D & Sow Units)", ha="left", va="center", fontsize=7.9, fontweight="bold", color=NAVY, zorder=4)

    # Province C (South): y=0.50..2.90
    rbox(ax, 0.50, 0.50, 10.65, 2.40, fc="#FFF1F2", ec=RED, lw=1.2, ls="--", zorder=2, rounding=0.12, alpha=0.55)
    ax.text(0.70, 0.72, "PROVINCE C — SOUTHERN RIVER-DELTA SMALLHOLDER BELT (Endemic ASF Pressure & 2E Bag Cross-Docks)", ha="left", va="center", fontsize=7.9, fontweight="bold", color=DARK_RED, zorder=4)

    # 2 Deep-Sea Ports
    ports = [(11.65, 6.45, "Port P1"), (11.65, 2.25, "Port P2")]
    for px, py, pl in ports:
        draw_port_crane(ax, px, py + 0.12, s=0.72, fc="white", ec=NAVY, z=7)
        ax.text(px, py - 0.32, pl, ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY, zorder=7)

    # 4 Regional Feed Mills
    mills = [(8.85, 6.20, "M1 North"), (6.50, 4.35, "M2 Central"), (3.15, 4.55, "M3 West"), (8.90, 3.65, "M4 South")]
    for x, y, lbl in mills:
        draw_factory(ax, x, y + 0.10, s=0.66, fc="white", ec=NAVY, z=8)
        ax.text(x, y - 0.30, lbl, ha="center", va="center", fontsize=7.0, fontweight="bold", color=NAVY,
                bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": BLUE, "alpha": 0.9}, zorder=9)

    # Trunk Port -> Mill supply corridors
    for p_pt, m_pt in [(ports[0], mills[0]), (ports[0], mills[3]), (ports[1], mills[3]), (mills[1], mills[1])]:
        arrow(ax, (p_pt[0] - 0.35, p_pt[1]), (m_pt[0] + 0.35, m_pt[1]), color=NAVY, lw=2.3, ms=11, z=3)
    arrow(ax, (mills[1][0] - 0.35, mills[1][1]), (mills[2][0] + 0.35, mills[2][1]), color=NAVY, lw=2.1, ms=11, z=3)

    # 2 Provincial Veterinary Checkpoints along province borders (clear of section headers)
    cps = [(9.20, 5.50, "Vet CP1"), (7.70, 2.98, "Vet CP2")]
    for x, y, lbl in cps:
        draw_checkpoint_gate(ax, x, y + 0.06, s=0.66, fc=LIGHT_AMBER, ec=DARK_RED, z=9)
        ax.text(x, y - 0.28, lbl, ha="center", va="center", fontsize=6.6, fontweight="bold", color=DARK_RED,
                bbox={"boxstyle": "round,pad=0.08", "fc": "white", "ec": DARK_RED, "alpha": 0.9}, zorder=9)

    # 6 C&D Wash Bays (4 Open Emerald + 2 Closed Candidate)
    cd_open = [(5.95, 5.75, "W1*"), (4.70, 4.25, "W2*"), (7.60, 4.15, "W3*"), (6.30, 2.88, "W4*")]
    for x, y, lbl in cd_open:
        draw_wash_arch(ax, x, y + 0.05, s=0.52, fc=LIGHT_GREEN, ec=GREEN, z=8)
        ax.text(x, y - 0.25, lbl, ha="center", va="center", fontsize=6.6, fontweight="bold", color="#065F46", zorder=9)

    cd_closed = [(1.85, 5.65, "W5 (0)"), (2.10, 3.45, "W6 (0)")]
    for x, y, lbl in cd_closed:
        draw_wash_arch(ax, x, y + 0.05, s=0.46, fc=LIGHT_GREY, ec=GREY, z=7)
        ax.text(x, y - 0.24, lbl, ha="center", va="center", fontsize=6.3, color=GREY, zorder=8)

    # 4 Perimeter 2E Cross-Dock Hubs along Northern edge of Province C (y ~ 2.55)
    hubs = [(2.20, 2.65, "H1"), (4.40, 2.58, "H2"), (7.10, 2.45, "H3"), (9.55, 2.52, "H4")]
    for x, y, lbl in hubs:
        draw_crossdock(ax, x, y + 0.06, s=0.50, fc=LIGHT_AMBER, ec=AMBER, z=8)
        ax.text(x, y - 0.23, lbl, ha="center", va="center", fontsize=6.5, fontweight="bold", color="#92400E", zorder=9)

    # 34 Farm Clusters across 4 tiers
    # 4 GGP Sanctuaries in Prov A
    ggps = [(1.55, 6.85), (3.45, 7.05), (5.55, 6.90), (7.45, 6.85)]
    for x, y in ggps:
        draw_barn(ax, x, y, s=0.52, fc=LIGHT_GREEN, ec=GREEN, z=8)
    # 6 GP Multipliers in Prov A/B
    gps = [(2.55, 6.15), (4.55, 6.30), (7.05, 5.95), (9.95, 6.75), (4.20, 4.95), (8.20, 4.85)]
    for x, y in gps:
        draw_barn(ax, x, y, s=0.45, fc=LIGHT_BLUE, ec=BLUE, z=7)
    # 8 PS Sow Units in Prov B
    pss = [(1.40, 4.75), (2.30, 4.10), (3.60, 3.65), (5.35, 3.70), (5.90, 4.85), (7.25, 3.45), (9.80, 4.45), (10.35, 3.55)]
    for x, y in pss:
        ax.scatter([x], [y], s=75, marker="^", facecolor=AMBER, edgecolor=SLATE, lw=1.0, zorder=7)
    # 16 Commercial Finishers & Smallholder Clusters in Prov C + 2 Outbreak Rings
    shs = [
        (1.15, 2.15), (1.70, 1.45), (2.75, 1.85), (3.20, 1.45),
        (4.15, 1.95), (4.85, 1.40), (5.65, 1.80), (6.15, 1.38),
        (6.85, 1.78), (7.55, 1.38), (8.25, 1.85), (8.80, 1.45),
        (9.35, 1.85), (9.85, 1.38), (10.45, 1.95), (10.35, 1.35),
    ]
    for x, y in shs:
        ax.scatter([x], [y], s=58, marker="o", facecolor="#FCA5A5", edgecolor=DARK_RED, lw=1.1, zorder=7)

    # 2 Active ASF Outbreak Hotspots in Prov C (cleanly above Province C bottom header)
    for hx, hy in [(3.20, 1.45), (8.80, 1.45)]:
        ax.add_patch(Circle((hx, hy), 0.50, facecolor="none", edgecolor=DARK_RED, lw=1.5, ls="--", zorder=6))
        draw_virus(ax, hx + 0.32, hy + 0.28, s=0.36, color=DARK_RED, z=9)

    # 3 Abattoirs at peri-urban hubs
    abattoirs = [(10.35, 5.75, "Ab1"), (1.25, 3.40, "Ab2"), (10.45, 2.65, "Ab3")]
    for x, y, lbl in abattoirs:
        draw_plant(ax, x, y + 0.06, s=0.46, fc=LIGHT_RED, ec=DARK_RED, z=8)
        ax.text(x, y - 0.22, lbl, ha="center", va="center", fontsize=6.3, fontweight="bold", color=DARK_RED, zorder=9)

    # Clean V_large Feed Edges (Blue) -> GGP/GP/PS + Hubs
    clean_edges = [
        (mills[0], ggps[3]), (mills[0], gps[3]), (mills[0], cd_open[0]), (cd_open[0], ggps[2]),
        (cd_open[0], ggps[1]), (gps[1], ggps[0]), (mills[2], gps[0]), (mills[2], pss[0]),
        (mills[1], gps[4]), (mills[1], cd_open[1]), (mills[1], hubs[1]), (mills[3], hubs[2]),
        (mills[3], hubs[3]), (mills[2], hubs[0]),
    ]
    for a_pt, b_pt in clean_edges:
        ax.plot([a_pt[0], b_pt[0]], [a_pt[1], b_pt[1]], color=BLUE, lw=1.5, alpha=0.85, zorder=4)

    # Isolated V_small Cross-Dock -> Smallholder Spokes (Amber)
    spoke_edges = [
        (hubs[0], shs[0]), (hubs[0], shs[2]), (hubs[1], shs[4]), (hubs[1], shs[6]),
        (hubs[2], shs[8]), (hubs[2], shs[10]), (hubs[3], shs[12]), (hubs[3], shs[14]),
    ]
    for a_pt, b_pt in spoke_edges:
        ax.plot([a_pt[0], b_pt[0]], [a_pt[1], b_pt[1]], color=AMBER, lw=1.5, ls="-", alpha=0.90, zorder=4)

    # Intercepted High-Risk Return Flow into W4* / W3* (Dashed Crimson)
    for r_pt, w_pt in [(shs[6], cd_open[3]), (shs[10], cd_open[3]), (abattoirs[2], cd_open[2])]:
        arrow(ax, r_pt[:2], w_pt[:2], color=DARK_RED, lw=1.6, ls="--", ms=10, z=5)

    # ---- Right Sidebar (x=12.82..16.15, y=0.35..7.95) ----
    # Box 1: Macro Network Scale Metrics
    rbox(ax, 12.82, 5.42, 3.33, 2.53, fc="#EFF6FF", ec=NAVY, lw=1.6, zorder=2)
    ax.text(14.48, 7.68, "NETWORK SCALE KPI", ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    kpi_lines = [
        "- Span: 3 Provinces (350+ km)",
        "- 2 Deep-Sea Grain Ports",
        "- 4 Regional Feed Mills (M1-M4)",
        "- 6 C&D Bays (4 Open W1*-W4*)",
        "- 4 Perimeter 2E Hubs (H1-H4)",
        "- 34 Farm Clusters (4 GGP, 6 GP,",
        "  8 PS, 16 Commercial + SH)",
        "- 3 Abattoirs & 2 Vet Checkpoints",
    ]
    ax.text(13.00, 6.45, "\n".join(kpi_lines), ha="left", va="center", fontsize=7.3, linespacing=1.45, color=SLATE)

    # Box 2: Symbol & Flow Legend
    rbox(ax, 12.82, 2.02, 3.33, 3.22, fc="white", ec=GREY, lw=1.4, zorder=2)
    ax.text(14.48, 5.00, "SPATIAL LEGEND", ha="center", va="center", fontsize=8.6, fontweight="bold", color=SLATE)
    leg = [
        (4.62, "port", "Port Grain Terminal"),
        (4.24, "mill", "Regional Feed Mill"),
        (3.86, "wash", "Open C&D Wash Bay (W*)"),
        (3.48, "dock", "2E Bag Cross-Dock Hub (H)"),
        (3.10, "ggp", "GGP / GP / PS Breeding Tiers"),
        (2.72, "sh", "Smallholder Cluster & ASF"),
        (2.32, "roads", "Trunk / V_large / V_small / Return"),
    ]
    for ly, kind, txt in leg:
        lx = 13.18
        if kind == "port":
            draw_port_crane(ax, lx, ly, s=0.38, fc="white", ec=NAVY, z=8)
        elif kind == "mill":
            draw_factory(ax, lx, ly, s=0.38, fc=LIGHT_BLUE, ec=NAVY, z=8)
        elif kind == "wash":
            draw_wash_arch(ax, lx, ly, s=0.36, fc=LIGHT_GREEN, ec=GREEN, z=8)
        elif kind == "dock":
            draw_crossdock(ax, lx, ly, s=0.36, fc=LIGHT_AMBER, ec=AMBER, z=8)
        elif kind == "ggp":
            draw_barn(ax, lx, ly, s=0.38, fc=LIGHT_GREEN, ec=GREEN, z=8)
        elif kind == "sh":
            draw_virus(ax, lx, ly, s=0.36, color=DARK_RED, z=8)
        else:
            ax.plot([lx - 0.16, lx + 0.16], [ly + 0.05, ly + 0.05], color=BLUE, lw=2.2, zorder=8)
            ax.plot([lx - 0.16, lx + 0.16], [ly - 0.07, ly - 0.07], color=DARK_RED, lw=1.8, ls="--", zorder=8)
        ax.text(13.52, ly, txt, ha="left", va="center", fontsize=6.9, fontweight="bold", color=SLATE, zorder=8)

    # Box 3: Macro Structural Insight
    rbox(ax, 12.82, 0.35, 3.33, 1.50, fc="#ECFDF5", ec=GREEN, lw=1.6, zorder=2)
    draw_shield(ax, 13.22, 1.48, s=0.48, fc=GREEN, z=8)
    ax.text(14.70, 1.48, "MACRO INSIGHT", ha="center", va="center", fontsize=8.3, fontweight="bold", color="#065F46")
    ax.text(14.48, 0.85, "Inter-provincial Checkpoints,\nOpened Bays W1*-W4*, and\n2E Hubs H1-H4 decouple Prov. C\nASF spikes from Prov. A GGP.",
            ha="center", va="center", fontsize=7.0, color=SLATE)

    save_map(fig, out_dir, "scm17_interprovincial_multimill_network")


# ==============================================================================
# 18. Multi-Scale Fractal Zoom Map: Macro -> Meso -> Micro (500km -> 40km -> 50m)
# ==============================================================================

def build_scm18(out_dir: Path) -> None:
    W, H = 16.5, 8.6
    fig, ax = new_canvas(W, H)

    ax.text(8.25, 8.26, "Supply Chain Map 18: Three-Scale Nested Biosecurity Supply Chain (Macro 300 km -> Meso 40 km -> Micro 50 m)",
            ha="center", va="center", fontsize=11.8, fontweight="bold", color=SLATE)
    ax.text(8.25, 7.88, "Linking national port-to-mill sourcing (Macro) with district 2E-BA-LRP routing (Meso) and farm-gate airlock & compartment mechanics (Micro)",
            ha="center", va="center", fontsize=8.7, color=GREY)

    # Three side-by-side panels at y=1.08..7.52
    # Panel 1: Macro (x=0.35..5.10)
    rbox(ax, 0.35, 1.08, 4.75, 6.42, fc="#F8FAFC", ec=NAVY, lw=1.8, zorder=1, rounding=0.14)
    ax.text(2.72, 7.22, "SCALE 1: MACRO (100 - 500 km)\nNational / Multi-Province Sourcing", ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    draw_port_crane(ax, 4.25, 6.18, s=0.72, fc=LIGHT_BLUE, ec=NAVY, z=6)
    ax.text(4.25, 5.75, "Grain Port", ha="center", va="center", fontsize=6.8, fontweight="bold", color=NAVY)

    m_pts = [(1.35, 6.00, "Mill M1"), (2.60, 4.75, "Mill M2"), (1.40, 2.35, "Mill M3")]
    for mx, my, ml in m_pts:
        draw_factory(ax, mx, my, s=0.68, fc=LIGHT_BLUE, ec=BLUE, z=7)
        ax.text(mx, my - 0.36, ml, ha="center", va="center", fontsize=7.0, fontweight="bold", color=NAVY)
        arrow(ax, (3.85, 6.08), (mx + 0.38, my + 0.12), color=NAVY, lw=1.9, ms=10, z=4)

    draw_checkpoint_gate(ax, 2.60, 3.45, s=0.68, fc=LIGHT_AMBER, ec=DARK_RED, z=7)
    ax.text(1.75, 3.45, "Border\nCheckpoint", ha="center", va="center", fontsize=6.6, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": DARK_RED}, zorder=9)
    arrow(ax, (2.60, 4.35), (2.60, 2.65), color=BLUE, lw=1.8, ls="--", ms=10, z=3)

    # Highlighted Amber Zoom Window around District D2 inside Macro
    zx1, zy1, zw1, zh1 = 1.95, 3.95, 2.85, 1.45
    rbox(ax, zx1, zy1, zw1, zh1, fc="#FEF3C7", ec=AMBER, lw=2.2, ls="--", zorder=2, rounding=0.08, alpha=0.35)
    ax.text(zx1 + zw1 - 0.12, zy1 + 0.20, "Zoom: District D2", ha="right", va="center", fontsize=6.9, fontweight="bold", color="#92400E", zorder=8)
    ax.text(2.72, 1.42, "Decisions: Import volume, Mill allocation,\nProvincial quarantine corridors", ha="center", va="center", fontsize=7.1, color=SLATE,
            bbox={"boxstyle": "round,pad=0.16", "fc": "white", "ec": NAVY})

    # Projection lines Macro -> Meso
    arrow(ax, (zx1 + zw1, zy1 + zh1), (5.55, 7.45), color=AMBER, lw=1.7, ls=":", ms=10, z=5)
    arrow(ax, (zx1 + zw1, zy1), (5.55, 1.12), color=AMBER, lw=1.7, ls=":", ms=10, z=5)

    # Panel 2: Meso (x=5.55..10.75)
    rbox(ax, 5.55, 1.08, 5.20, 6.42, fc="#FFFDF7", ec=AMBER, lw=2.0, zorder=1, rounding=0.14)
    ax.text(8.15, 7.22, "SCALE 2: MESO (10 - 50 km)\nDistrict 2E-BA-LRP Cluster (18 Nodes)", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#92400E")

    # Zone bands inside Meso
    rbox(ax, 5.75, 4.72, 4.80, 2.08, fc="#DCFCE7", ec=GREEN, lw=1.1, ls="--", zorder=2, rounding=0.10, alpha=0.55)
    ax.text(6.85, 6.60, "Clean Core (GGP + GP): V_large Only", ha="center", va="center", fontsize=6.8, fontweight="bold", color="#065F46", zorder=4)
    rbox(ax, 5.75, 1.80, 4.80, 1.92, fc="#FEE2E2", ec=RED, lw=1.1, ls="--", zorder=2, rounding=0.10, alpha=0.45)
    ax.text(8.15, 1.98, "Rural Belt (Smallholders): V_small Only", ha="center", va="center", fontsize=7.0, fontweight="bold", color=DARK_RED, zorder=4)

    # Mill d0 & Hubs w1*, w2* (cleanly in white corridor gap y=3.85..4.58)
    draw_factory(ax, 6.25, 4.30, s=0.58, fc=LIGHT_BLUE, ec=NAVY, z=7)
    ax.text(6.25, 3.92, "Mill d0", ha="center", va="center", fontsize=6.6, fontweight="bold", color=NAVY)
    draw_wash_arch(ax, 7.45, 4.30, s=0.52, fc=LIGHT_GREEN, ec=GREEN, z=7)
    draw_crossdock(ax, 9.15, 4.30, s=0.52, fc=LIGHT_AMBER, ec=AMBER, z=7)
    ax.text(7.45, 3.92, "C&D w1*", ha="center", va="center", fontsize=6.5, fontweight="bold", color="#065F46")
    ax.text(9.15, 3.92, "Hub w2*", ha="center", va="center", fontsize=6.5, fontweight="bold", color="#92400E")

    # 14 Farm points inside Meso
    meso_clean = [(7.00, 5.75), (8.10, 6.02), (9.55, 5.90), (6.75, 5.15), (8.45, 5.20), (9.90, 5.10)]
    for k, (fx, fy) in enumerate(meso_clean):
        draw_barn(ax, fx, fy, s=0.44 if k < 2 else 0.36, fc="white", ec=GREEN if k < 2 else BLUE, z=7)
    ax.plot([6.25, 6.75, 7.00, 8.10, 9.55, 8.45, 6.25], [4.30, 5.15, 5.75, 6.02, 5.90, 5.20, 4.30], color=BLUE, lw=1.7, zorder=4)

    meso_sh = [(6.35, 2.85), (7.25, 2.55), (8.15, 3.10), (8.95, 2.65), (9.75, 3.15), (10.15, 2.48)]
    for fx, fy in meso_sh:
        ax.scatter([fx], [fy], s=55, facecolor="#FCA5A5", edgecolor=DARK_RED, lw=1.1, zorder=7)
    ax.plot([9.15, 8.95, 7.25, 6.35, 8.15, 9.15], [4.30, 2.65, 2.55, 2.85, 3.10, 4.30], color=AMBER, lw=1.7, zorder=4)
    draw_bulk_truck(ax, 9.95, 6.32, s=0.45, fc=BLUE, ec=NAVY, z=8)
    draw_bag_truck(ax, 6.30, 2.45, s=0.45, fc=AMBER, ec=SLATE, z=8)

    # Highlighted Emerald Zoom Box around GGP Gate inside Meso
    zx2, zy2, zw2, zh2 = 7.60, 5.65, 1.02, 0.70
    rbox(ax, zx2, zy2, zw2, zh2, fc="none", ec=GREEN, lw=2.2, ls="--", zorder=8, rounding=0.06)
    ax.text(8.15, 1.42, "Decisions: C&D siting y_w, exact V_large/V_small\ntours, O2 peak cap max R <= eps", ha="center", va="center", fontsize=7.0, color=SLATE,
            bbox={"boxstyle": "round,pad=0.16", "fc": "white", "ec": AMBER})

    # Projection lines Meso -> Micro
    arrow(ax, (zx2 + zw2, zy2 + zh2), (11.20, 7.45), color=GREEN, lw=1.7, ls=":", ms=10, z=5)
    arrow(ax, (zx2 + zw2, zy2), (11.20, 1.12), color=GREEN, lw=1.7, ls=":", ms=10, z=5)

    # Panel 3: Micro (x=11.20..16.15)
    rbox(ax, 11.20, 1.08, 4.95, 6.42, fc="#F0FDF4", ec=GREEN, lw=2.0, zorder=1, rounding=0.14)
    ax.text(13.68, 7.22, "SCALE 3: MICRO (5 - 50 m)\nFarm-Gate Airlock & Truck Compartments", ha="center", va="center", fontsize=8.7, fontweight="bold", color="#065F46")

    # Upper half of Micro: Farm Gate Airlock Diagram (y=4.00..6.75)
    rbox(ax, 11.42, 4.00, 4.50, 2.75, fc="white", ec=GREEN, lw=1.4, zorder=2, rounding=0.10)
    # Red dirty approach zone vs Green clean farm side divided by Line of Separation
    rbox(ax, 11.50, 4.10, 2.00, 2.55, fc="#FFF5F5", ec="none", lw=0, zorder=2, rounding=0.06)
    rbox(ax, 13.70, 4.10, 2.12, 2.55, fc="#ECFDF5", ec="none", lw=0, zorder=2, rounding=0.06)
    ax.plot([13.60, 13.60], [4.12, 6.62], color=DARK_RED, lw=2.4, ls="-.", zorder=5)
    ax.text(13.60, 6.45, "LINE OF SEPARATION", ha="center", va="center", fontsize=6.4, fontweight="bold", color=DARK_RED,
            bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": DARK_RED}, zorder=8)

    draw_wash_arch(ax, 12.05, 5.65, s=0.65, fc=LIGHT_GREEN, ec=GREEN, z=7)
    draw_qr_badge(ax, 12.82, 5.72, s=0.58, ec=NAVY, z=7)
    ax.text(12.22, 5.02, "TADD Bay + QR Lock\nrho_dep = delta_w*rho", ha="center", va="center", fontsize=6.4, fontweight="bold", color="#065F46", zorder=7)
    draw_bulk_truck(ax, 12.35, 4.38, s=0.62, fc=BLUE, ec=NAVY, z=7)

    # External pneumatic feed pipe crossing fence without wheel entry!
    draw_silo(ax, 14.35, 5.15, s=0.82, fc=LIGHT_BLUE, ec=NAVY, z=7)
    draw_barn(ax, 15.32, 5.15, s=0.72, fc="white", ec=GREEN, z=7)
    arrow(ax, (12.95, 4.46), (14.12, 5.45), color=BLUE, lw=2.2, rad=-0.22, ms=11, z=8)
    ax.text(14.78, 4.42, "External Silo Fill Pipe\n(Zero Tire Entry Into Core!)", ha="center", va="center", fontsize=6.6, fontweight="bold", color=NAVY, zorder=7)

    # Lower half of Micro: Enlarged Multi-Compartment Tanker & Fomite Sensors (y=1.80..3.78)
    rbox(ax, 11.42, 1.82, 4.50, 1.98, fc="white", ec=NAVY, lw=1.4, zorder=2, rounding=0.10)
    ax.text(13.68, 3.60, "4-Compartment Tanker & Fomite Checkpoints", ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
    draw_bulk_truck(ax, 13.68, 2.66, s=1.55, fc=BLUE, ec=NAVY, z=6)
    ax.text(13.38, 3.16, "Isolated Feed Compartments: C1 | C2 | C3 | C4", ha="center", va="center", fontsize=6.5, fontweight="bold", color=NAVY, zorder=9)
    draw_virus(ax, 13.00, 2.40, s=0.34, color=DARK_RED, z=9)
    draw_virus(ax, 14.20, 2.40, s=0.34, color=DARK_RED, z=9)
    ax.text(13.68, 2.02, "Swab Zones: Wheel-wells & Discharge Auger rho(t)", ha="center", va="center", fontsize=6.6, fontweight="bold", color=DARK_RED, zorder=9)

    ax.text(13.68, 1.42, "Decisions: Wash temp/dwell delta_w, QR sign-off,\nCompartment loading order", ha="center", va="center", fontsize=7.0, color=SLATE,
            bbox={"boxstyle": "round,pad=0.16", "fc": "white", "ec": GREEN})

    # Unified Bottom Coupling Strip (y=0.22..0.82)
    rbox(ax, 0.35, 0.22, 15.80, 0.62, fc=LIGHT_BG, ec=GREY, lw=1.2, zorder=2, rounding=0.08)
    ax.text(8.25, 0.53, "Multi-Scale Coupling Insight: Macro sourcing sets fleet volume -> Meso BA-LRP places C&D bays y_w & routes -> Micro wash dwell & LOS pipes certify delta_w.",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm18_multiscale_zoom_macro_meso_micro")


# ==============================================================================
# 19. Proportional Tonnage Flow Sankey Map vs. Risk Paradox
# ==============================================================================

def build_scm19(out_dir: Path) -> None:
    W, H = 16.5, 8.6
    fig, ax = new_canvas(W, H)

    ax.text(8.25, 8.26, "Supply Chain Map 19: Macro Proportional Tonnage Flows (Sankey) vs. Genetic Value & Pathogen Leverage Paradox",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color=SLATE)
    ax.text(8.25, 7.88, "1,000,000 ton/yr regional feed flows (left) contrasted with why just 8% of tonnage (GGP/GP) bears 68% of genetic loss risk (right)",
            ha="center", va="center", fontsize=8.7, color=GREY)

    # Left Sankey Panel Container: x=0.35..11.65, y=1.05..7.50
    rbox(ax, 0.35, 1.05, 11.30, 6.45, fc="#FFFFFF", ec=SLATE, lw=1.6, zorder=1, rounding=0.14)
    ax.text(6.00, 7.22, "5-STAGE PROPORTIONAL FEED & PROTEIN TONNAGE FLOW MAP (1.00M TON/YR REGION)", ha="center", va="center", fontsize=8.9, fontweight="bold", color=NAVY)

    # Vertical coordinate helper: scale 100% into y=[1.45, 6.55] minus gaps
    # Stage columns x positions (bar width 0.42)
    # Stage 1 (x=0.75): Raw Grain Sourcing (70% Import Port + 30% Local Maize/Cassava)
    # Total span: 4.5 units height + 0.3 gap = 4.8 -> y in [1.60..6.40]
    s1_blocks = [
        (3.25, 6.40, NAVY, "Import Port\nSoy & Corn\n(70%)"),
        (1.60, 2.95, BLUE, "Domestic\nGrain (30%)"),
    ]
    # Stage 2 (x=3.10): 3 Feed Mills (M1 35%, M2 25%, M3 40%)
    s2_blocks = [
        (4.88, 6.45, BLUE, "Mill M1\nNorth (35%)"),
        (3.52, 4.65, SKY, "Mill M2\nCentral (25%)"),
        (1.50, 3.30, NAVY, "Mill M3\nSouth (40%)"),
    ]
    # Stage 3 (x=5.65): Transport Mode (V_large Bulk 65%, V_small Bagged 35%)
    s3_blocks = [
        (3.48, 6.40, GREEN, "V_large Bulk\nTankers (65%)"),
        (1.55, 3.12, AMBER, "V_small Bagged\n+ 2E Hub (35%)"),
    ]
    # Stage 4 (x=8.35): Livestock Tiers (GGP 2%, GP 6%, PS 14%, 3F Finishers 48%, Smallholders 30%)
    s4_blocks = [
        (6.24, 6.46, "#059669", "GGP (2%)"),
        (5.78, 6.08, GREEN, "GP (6%)"),
        (4.92, 5.56, BLUE, "PS Sow (14%)"),
        (2.85, 4.70, AMBER, "3F Finishers\n(48%)"),
        (1.45, 2.65, DARK_RED, "Smallholders\n(30%)"),
    ]
    # Stage 5 (x=10.85): Retail & Export (58% Cold-Chain Modern, 42% Wet Markets)
    s5_blocks = [
        (3.80, 6.40, NAVY, "Cold-Chain\nRetail (58%)"),
        (1.50, 3.40, PURPLE, "Wet Markets\n& Local (42%)"),
    ]

    bw = 0.38
    # Stage x coordinates shifted slightly inward so white callout pills fit inside frame cleanly
    x_s1, x_s2, x_s3, x_s4, x_s5 = 1.00, 3.25, 5.65, 8.20, 10.65

    # Draw Sankey ribbons first (zorder=2), then stage bars (zorder=5)
    # S1 -> S2
    draw_sankey_ribbon(ax, x_s1 + bw, 4.82, 6.40, x_s2, 4.88, 6.45, NAVY, alpha=0.25)
    draw_sankey_ribbon(ax, x_s1 + bw, 3.70, 4.82, x_s2, 3.52, 4.65, SKY, alpha=0.35)
    draw_sankey_ribbon(ax, x_s1 + bw, 3.25, 3.70, x_s2, 2.65, 3.30, NAVY, alpha=0.25)
    draw_sankey_ribbon(ax, x_s1 + bw, 1.60, 2.95, x_s2, 1.50, 2.65, BLUE, alpha=0.30)

    # S2 -> S3
    draw_sankey_ribbon(ax, x_s2 + bw, 5.20, 6.45, x_s3, 5.20, 6.40, GREEN, alpha=0.32)
    draw_sankey_ribbon(ax, x_s2 + bw, 4.88, 5.20, x_s3, 2.78, 3.12, AMBER, alpha=0.32)
    draw_sankey_ribbon(ax, x_s2 + bw, 3.85, 4.65, x_s3, 4.40, 5.20, GREEN, alpha=0.28)
    draw_sankey_ribbon(ax, x_s2 + bw, 3.52, 3.85, x_s3, 2.45, 2.78, AMBER, alpha=0.30)
    draw_sankey_ribbon(ax, x_s2 + bw, 2.40, 3.30, x_s3, 3.48, 4.40, GREEN, alpha=0.28)
    draw_sankey_ribbon(ax, x_s2 + bw, 1.50, 2.40, x_s3, 1.55, 2.45, AMBER, alpha=0.36)

    # S3 -> S4 (Key Biosecurity Decoupling!)
    draw_sankey_ribbon(ax, x_s3 + bw, 6.18, 6.40, x_s4, 6.24, 6.46, "#059669", alpha=0.45)
    draw_sankey_ribbon(ax, x_s3 + bw, 5.88, 6.18, x_s4, 5.78, 6.08, GREEN, alpha=0.40)
    draw_sankey_ribbon(ax, x_s3 + bw, 5.25, 5.88, x_s4, 4.92, 5.56, BLUE, alpha=0.32)
    draw_sankey_ribbon(ax, x_s3 + bw, 3.48, 5.25, x_s4, 3.10, 4.70, AMBER, alpha=0.28)
    draw_sankey_ribbon(ax, x_s3 + bw, 2.82, 3.12, x_s4, 2.85, 3.10, AMBER, alpha=0.30)
    draw_sankey_ribbon(ax, x_s3 + bw, 1.55, 2.82, x_s4, 1.45, 2.65, DARK_RED, alpha=0.34)

    # S4 -> S5
    draw_sankey_ribbon(ax, x_s4 + bw, 6.24, 6.46, x_s5, 6.18, 6.40, GREEN, alpha=0.35)
    draw_sankey_ribbon(ax, x_s4 + bw, 5.78, 6.08, x_s5, 5.88, 6.18, GREEN, alpha=0.30)
    draw_sankey_ribbon(ax, x_s4 + bw, 4.92, 5.56, x_s5, 5.24, 5.88, BLUE, alpha=0.30)
    draw_sankey_ribbon(ax, x_s4 + bw, 3.25, 4.70, x_s5, 3.80, 5.24, NAVY, alpha=0.24)
    draw_sankey_ribbon(ax, x_s4 + bw, 2.85, 3.25, x_s5, 2.85, 3.40, PURPLE, alpha=0.30)
    draw_sankey_ribbon(ax, x_s4 + bw, 1.45, 2.65, x_s5, 1.50, 2.85, DARK_RED, alpha=0.28)

    stages_meta = [
        (x_s1, "1. Raw Inputs", s1_blocks, False),
        (x_s2, "2. Feed Mills", s2_blocks, False),
        (x_s3, "3. Fleet & 2E Hub", s3_blocks, False),
        (x_s4, "4. Farm Tiers", s4_blocks, True),
        (x_s5, "5. Markets", s5_blocks, False),
    ]
    for sx, sttl, blk_list, is_s4 in stages_meta:
        ax.text(sx + bw / 2, 6.84, sttl, ha="center", va="center", fontsize=7.6, fontweight="bold", color=SLATE, zorder=7)
        for yb, yt, col, lbl in blk_list:
            rbox(ax, sx, yb, bw, yt - yb, fc=col, ec=SLATE, lw=1.1, zorder=5, rounding=0.04)
            if is_s4 and yt - yb < 0.75:
                ax.text(sx + bw + 0.08, (yb + yt) / 2, lbl, ha="left", va="center", fontsize=6.8, fontweight="bold", color=SLATE,
                        bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": col, "alpha": 0.96}, zorder=8)
            else:
                ax.text(sx + bw / 2, (yb + yt) / 2, lbl, ha="center", va="center", fontsize=6.4, fontweight="bold", color=SLATE,
                        bbox={"boxstyle": "round,pad=0.14", "fc": "white", "ec": col, "alpha": 0.94}, zorder=8)

    # C&D + Cross-Dock Isolation Shield sitting cleanly between Stage 3 and Stage 4
    draw_shield(ax, 7.15, 2.22, s=0.55, fc=GREEN, z=8)
    ax.text(7.15, 1.55, "2E Cross-Dock + C&D\nIsolates 35% Bag Stream", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#065F46",
            bbox={"boxstyle": "round,pad=0.14", "fc": "#ECFDF5", "ec": GREEN}, zorder=8)

    # ---- Right Leverage Paradox Panel (x=11.95..16.15, y=1.05..7.50) ----
    rbox(ax, 11.95, 1.05, 4.20, 6.45, fc="#FFFBEB", ec=AMBER, lw=1.8, zorder=1, rounding=0.14)
    ax.text(14.05, 7.20, "BIOSECURITY LEVERAGE PARADOX", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#92400E")
    ax.text(14.05, 6.86, "Volume Share vs. Economic Risk vs. Viral Load", ha="center", va="center", fontsize=7.3, color=SLATE)

    bars = [
        (5.78, "1. Feed Tonnage Share (100%)", [(8, GREEN, "GGP+GP 8%"), (62, BLUE, "PS+3F 62%"), (30, DARK_RED, "SH 30%")]),
        (4.32, "2. Genetic Value Loss Risk (100%)", [(68, GREEN, "GGP+GP 68%"), (24, BLUE, "PS+3F 24%"), (8, DARK_RED, "8%")]),
        (2.86, "3. Endemic Fomite Shedding (100%)", [(2, GREEN, "2%"), (16, BLUE, "16%"), (82, DARK_RED, "SH + Return 82%")]),
    ]
    bx0, b_total_w, bh = 12.25, 3.60, 0.56
    for by, bttl, segs in bars:
        ax.text(12.25, by + 0.78, bttl, ha="left", va="center", fontsize=7.4, fontweight="bold", color=SLATE, zorder=6)
        cur_x = bx0
        for pct, scol, slbl in segs:
            sw = b_total_w * (pct / 100.0)
            ax.add_patch(Rectangle((cur_x, by), sw, bh, facecolor=scol, edgecolor="white", lw=1.2, zorder=5))
            if pct >= 14:
                ax.text(cur_x + sw / 2, by + bh / 2, slbl, ha="center", va="center", fontsize=6.6, fontweight="bold", color="white", zorder=7)
            cur_x += sw

    # Takeaway KPI Box inside Right Panel
    rbox(ax, 12.20, 1.25, 3.70, 1.28, fc="#ECFDF5", ec=GREEN, lw=1.6, zorder=4, rounding=0.10)
    draw_shield(ax, 12.58, 2.15, s=0.48, fc=GREEN, z=7)
    ax.text(14.22, 2.15, "OPTIMAL LEVERAGE", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#065F46", zorder=7)
    ax.text(14.05, 1.60, "Isolating the 30% Smallholder / 35% Bag flow\nvia 2E Hubs + C&D protects 68% of genetic\ncore (-99.5% risk) for +3-6% cost.",
            ha="center", va="center", fontsize=6.9, color=SLATE, zorder=7)

    # Bottom Strip
    rbox(ax, 0.35, 0.20, 15.80, 0.62, fc=LIGHT_BG, ec=GREY, lw=1.1, zorder=2, rounding=0.08)
    ax.text(8.25, 0.51, "Key Takeaway: Proportional tonnage routing ignores vulnerability nu_i; exact Min-Max (O2) + 2E isolation targets high-shedding small flows before they reach GGP/GP.",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm19_macro_tonnage_vs_risk_sankey_map")


# ==============================================================================
# 20. National Multi-Integrators & Shared-Infrastructure Ecosystem Map
# ==============================================================================

def build_scm20(out_dir: Path) -> None:
    W, H = 16.5, 8.8
    fig, ax = new_canvas(W, H)

    ax.text(8.25, 8.46, "Supply Chain Map 20: National Multi-Integrator Livestock Ecosystem & Shared-Infrastructure Contagion Arena (OP6)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color=SLATE)
    ax.text(8.25, 8.08, "Mapping how integrated 3F mega-firms and fragmented smallholders collide on shared public corridors, and where public-private C&D policies intervene",
            ha="center", va="center", fontsize=8.7, color=GREY)

    # Column 1 Top: Integrated 3F Mega-Corporations (x=0.35..4.95, y=4.45..7.62)
    rbox(ax, 0.35, 4.45, 4.60, 3.17, fc="#ECFDF5", ec=GREEN, lw=1.8, zorder=1, rounding=0.14)
    ax.text(2.65, 7.36, "ACTOR 1: INTEGRATED 3F MEGA-FIRMS", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#065F46")
    rbox(ax, 0.55, 6.10, 4.20, 1.00, fc="white", ec=GREEN, lw=1.3, zorder=3)
    draw_factory(ax, 1.10, 6.60, s=0.68, fc=LIGHT_BLUE, ec=NAVY, z=6)
    draw_bulk_truck(ax, 1.98, 6.56, s=0.65, fc=BLUE, ec=NAVY, z=6)
    ax.text(3.55, 6.72, "Private Feed Mills & Silos", ha="center", va="center", fontsize=7.6, fontweight="bold", color=NAVY, zorder=6)
    ax.text(3.55, 6.38, "Dedicated V_large tankers & ERP", ha="center", va="center", fontsize=6.8, color=SLATE, zorder=6)

    rbox(ax, 0.55, 4.65, 4.20, 1.25, fc="white", ec=GREEN, lw=1.3, zorder=3)
    draw_barn(ax, 1.15, 5.28, s=0.70, fc=LIGHT_GREEN, ec=GREEN, z=6)
    draw_shield(ax, 1.72, 5.45, s=0.48, fc=GREEN, z=8)
    ax.text(3.38, 5.50, "Closed GGP -> GP -> PS Pyramids", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#065F46", zorder=6)
    ax.text(3.38, 5.02, "High genetic value (nu=40-100)\nVulnerable at 3PL / road interfaces", ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)

    # Column 1 Bottom: Independent & Smallholder Ecosystem (x=0.35..4.95, y=1.05..4.15)
    rbox(ax, 0.35, 1.05, 4.60, 3.10, fc="#FFF1F2", ec=DARK_RED, lw=1.8, zorder=1, rounding=0.14)
    ax.text(2.65, 3.90, "ACTOR 2: INDEPENDENT & SMALLHOLDER BELT", ha="center", va="center", fontsize=8.7, fontweight="bold", color=DARK_RED)
    rbox(ax, 0.55, 2.55, 4.20, 1.10, fc="white", ec=RED, lw=1.3, zorder=3)
    draw_bag_truck(ax, 1.15, 3.10, s=0.68, fc=AMBER, ec=SLATE, z=6)
    draw_barn(ax, 1.92, 3.10, s=0.58, fc=LIGHT_RED, ec=DARK_RED, z=6)
    ax.text(3.48, 3.28, "Multi-Tier Bagged Dealers", ha="center", va="center", fontsize=7.5, fontweight="bold", color=DARK_RED, zorder=6)
    ax.text(3.48, 2.86, "25-50 kg V_small trucks on\nnarrow lanes; low C&D access", ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)

    rbox(ax, 0.55, 1.25, 4.20, 1.10, fc="white", ec=DARK_RED, lw=1.3, zorder=3)
    draw_retail_market(ax, 1.15, 1.80, s=0.68, fc=LIGHT_RED, ec=DARK_RED, z=6)
    draw_virus(ax, 1.78, 1.96, s=0.44, color=DARK_RED, z=8)
    ax.text(3.38, 1.96, "Informal Traders & Wet Markets", ha="center", va="center", fontsize=7.5, fontweight="bold", color=DARK_RED, zorder=6)
    ax.text(3.38, 1.54, "Endemic shedding s in [0.25, 0.85]\nSpot-market backhaul exposure", ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)

    # Column 2: Shared Infrastructure Coupling Arena (x=5.60..10.90, y=1.05..7.62)
    rbox(ax, 5.60, 1.05, 5.30, 6.57, fc="#FFFBEB", ec=AMBER, lw=2.2, zorder=1, rounding=0.14)
    ax.text(8.25, 7.36, "SHARED-INFRASTRUCTURE CONTAGION ARENA (OP6)", ha="center", va="center", fontsize=8.9, fontweight="bold", color="#92400E")
    ax.text(8.25, 7.04, "Where corporate & smallholder logistics physically collide!", ha="center", va="center", fontsize=7.4, color=DARK_RED, fontweight="bold")

    arena_nodes = [
        (5.65, "1. Shared Provincial & Rural Roads", "Simultaneous wheel-track fomite overlap\nacross Feed, Live-Hog & Rendering fleets", "truck", LIGHT_AMBER, AMBER),
        (4.22, "2. Bottlenecked Public Wash Bays w", "Queueing & dirty effluent cross-contaminate\nincoming clean 3F tankers", "wash", "#FEF3C7", AMBER),
        (2.79, "3. 3PL Spot Backhaul Market", "Carrier hauls live market hogs outbound,\nthen backhauls bagged feed unwashed", "bag", "#FCE7F3", PURPLE),
        (1.36, "4. Shared Regional Abattoirs", "Multi-farm carcass & hog convergence\namplifies trailer rho(t) before return", "plant", LIGHT_RED, DARK_RED),
    ]
    for ay, attl, asub, ikind, afc, aec in arena_nodes:
        rbox(ax, 5.88, ay, 4.74, 1.18, fc="white", ec=aec, lw=1.6, zorder=3, rounding=0.10)
        if ikind == "truck":
            draw_bulk_truck(ax, 6.55, ay + 0.58, s=0.72, fc=BLUE, ec=NAVY, z=6)
        elif ikind == "wash":
            draw_wash_arch(ax, 6.52, ay + 0.58, s=0.70, fc=afc, ec=aec, z=6)
        elif ikind == "bag":
            draw_bag_truck(ax, 6.55, ay + 0.58, s=0.72, fc=AMBER, ec=SLATE, z=6)
        else:
            draw_plant(ax, 6.52, ay + 0.58, s=0.70, fc=afc, ec=aec, z=6)
        draw_virus(ax, 10.35, ay + 0.86, s=0.36, color=DARK_RED, z=8)
        ax.text(8.62, ay + 0.80, attl, ha="center", va="center", fontsize=7.5, fontweight="bold", color=SLATE, zorder=6)
        ax.text(8.72, ay + 0.36, asub, ha="center", va="center", fontsize=6.7, color=GREY, zorder=6)

    # Arrows Actor 1 & Actor 2 -> Center Arena
    for py in (6.40, 5.20):
        arrow(ax, (4.98, py), (5.86, py - 0.15 if py > 6 else py - 0.30), color=BLUE, lw=2.0, ms=12)
    for py in (3.10, 1.85):
        arrow(ax, (4.98, py), (5.86, py + 0.25 if py < 2 else py + 0.20), color=DARK_RED, lw=2.1, ls="--", ms=12)

    # Column 3: Public Veterinary Governance & Co-Funding Interventions (x=11.55..16.15, y=1.05..7.62)
    rbox(ax, 11.55, 1.05, 4.60, 6.57, fc="#EFF6FF", ec=NAVY, lw=1.8, zorder=1, rounding=0.14)
    ax.text(13.85, 7.36, "ACTOR 3: PUBLIC GOVERNANCE\n& CO-FUNDED POLICY LEVERS", ha="center", va="center", fontsize=8.6, fontweight="bold", color=NAVY)

    gov_cards = [
        (5.65, "1. DAH Corridor Checkpoints", "Stops uncertified live/feed movement\nacross provincial risk zones", "cp", LIGHT_BLUE, NAVY),
        (4.22, "2. Public-Private C&D + 2E Grants", "Co-funds municipal bays y_w & bag\ncross-docks for smallholders (OP2/4)", "dock", LIGHT_GREEN, GREEN),
        (2.79, "3. National Swab Cloud (OP3)", "Bayesian SVNS/TFN priors on\ne_w, s_i & decay rates", "cloud", LIGHT_BLUE, BLUE),
        (1.36, "4. QR Biosecurity Passport & O2 Cap", "Enforceable 3PL wash penalty +\nverified Min-Max exposure <= eps", "qr", LIGHT_GREEN, "#065F46"),
    ]
    for gy, gttl, gsub, gkind, gfc, gec in gov_cards:
        rbox(ax, 11.78, gy, 4.14, 1.18, fc="white", ec=gec, lw=1.5, zorder=3, rounding=0.10)
        if gkind == "cp":
            draw_checkpoint_gate(ax, 12.35, gy + 0.58, s=0.72, fc=LIGHT_AMBER, ec=DARK_RED, z=6)
        elif gkind == "dock":
            draw_crossdock(ax, 12.35, gy + 0.58, s=0.70, fc=LIGHT_AMBER, ec=AMBER, z=6)
        elif gkind == "cloud":
            draw_cloud_iot(ax, 12.35, gy + 0.62, s=0.75, fc=LIGHT_BLUE, ec=BLUE, z=6)
        else:
            draw_qr_badge(ax, 12.35, gy + 0.58, s=0.78, ec=NAVY, z=6)
        ax.text(14.32, gy + 0.80, gttl, ha="center", va="center", fontsize=7.5, fontweight="bold", color=gec, zorder=6)
        ax.text(14.32, gy + 0.36, gsub, ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)
        # Intervention arrows from Actor 3 into each corresponding Shared Arena bottleneck
        arrow(ax, (11.76, gy + 0.59), (10.64, gy + 0.59), color=GREEN, lw=2.2, ms=13, z=6)

    # Bottom Synthesis Banner
    rbox(ax, 0.35, 0.22, 15.80, 0.62, fc=LIGHT_BG, ec=GREY, lw=1.2, zorder=2, rounding=0.08)
    ax.text(8.25, 0.53, "Ecosystem Synthesis: Corporate biosecurity fails when externalized 3PL/smallholder lanes share roads and bays; national resilience requires coordinated Actor 1-2-3 C&D infrastructure.",
            ha="center", va="center", fontsize=7.9, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm20_multi_integrator_ecosystem_network")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    args = parser.parse_args()
    out_dir = Path(args.repo).resolve() / "figures/supply_chain_maps"

    set_style()
    build_scm16(out_dir)
    build_scm17(out_dir)
    build_scm18(out_dir)
    build_scm19(out_dir)
    build_scm20(out_dir)
    print(f"All 5 Group D Macro-Scale Supply Chain Maps written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
