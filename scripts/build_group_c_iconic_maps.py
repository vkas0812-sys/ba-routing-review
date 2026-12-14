#!/opt/homebrew/opt/python@3.14/bin/python3.14
"""Generate Group C Iconic Supply Chain Maps (scm11-scm15) for ba-routing-review.

Styled after visual conventions in leading supply chain & OR journals
(TRE, IJPE, EJOR, IJPR, JCLP, COMPAG, CAIE) using crisp pure-vector Matplotlib
pictograms on a 1:1 equal-aspect coordinate grid.

Outputs both vector .pdf (pdf.fonttype=42) and 300-DPI .png into:
  figures/supply_chain_maps/scm11_iconic_end_to_end_sc.{pdf,png}
  ...
  figures/supply_chain_maps/scm15_cyber_physical_digital_twin_sc.{pdf,png}
"""

from __future__ import annotations

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Wedge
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
LIGHT_GREY = "#E2E8F0"
LIGHT_BG = "#F8FAFC"


def set_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.0,
        "axes.titlesize": 11.4,
        "axes.titleweight": "bold",
        "savefig.dpi": 300,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.facecolor": "white",
    })


def new_canvas(w: float, h: float) -> tuple[plt.Figure, plt.Axes]:
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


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
    fc: str = "#FFFFFF",
    ec: str = SLATE,
    lw: float = 1.4,
    ls: str = "-",
    zorder: int = 2,
    rounding: float = 0.12,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(p)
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
    zorder: int = 4,
    z: int | None = None,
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
        zorder=z if z is not None else zorder,
    )
    ax.add_patch(arr)


# ==============================================================================
# Pure-Vector Supply Chain Icon Library (1:1 equal-aspect safe, no emojis)
# ==============================================================================

def draw_silo(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_BLUE, ec: str = NAVY, z: int = 6) -> None:
    """Grain / feed storage silo with conical cap, fill ribs, and side ladder."""
    bw, bh = 0.42 * s, 0.48 * s
    bx, by = cx - bw / 2, cy - 0.34 * s
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    cone = Polygon(
        [(bx - 0.03 * s, by + bh), (cx, by + bh + 0.24 * s), (bx + bw + 0.03 * s, by + bh)],
        closed=True, facecolor=ec, edgecolor=ec, lw=1.2, zorder=z + 1,
    )
    ax.add_patch(cone)
    # Horizontal storage ribs
    for frac in (0.30, 0.58, 0.82):
        ax.plot([bx + 0.02 * s, bx + bw - 0.02 * s], [by + bh * frac, by + bh * frac], color=ec, lw=0.9, alpha=0.65, zorder=z + 1)
    # Side ladder rails + rungs
    lx = bx + bw + 0.06 * s
    ax.plot([lx, lx], [by, by + bh], color=SLATE, lw=1.1, zorder=z + 1)
    ax.plot([lx + 0.06 * s, lx + 0.06 * s], [by, by + bh], color=SLATE, lw=1.1, zorder=z + 1)
    for ry in np.linspace(by + 0.07 * s, by + bh - 0.05 * s, 4):
        ax.plot([lx, lx + 0.06 * s], [ry, ry], color=SLATE, lw=0.9, zorder=z + 1)


def draw_factory(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_BLUE, ec: str = NAVY, z: int = 6) -> None:
    """Industrial feed mill with sawtooth roof, smokestack, and twin mini silos."""
    x0, y0 = cx - 0.44 * s, cy - 0.32 * s
    # Main sawtooth mill hall
    poly = Polygon(
        [
            (x0, y0),
            (x0, y0 + 0.36 * s),
            (x0 + 0.20 * s, y0 + 0.52 * s),
            (x0 + 0.20 * s, y0 + 0.36 * s),
            (x0 + 0.40 * s, y0 + 0.52 * s),
            (x0 + 0.40 * s, y0 + 0.36 * s),
            (x0 + 0.60 * s, y0 + 0.36 * s),
            (x0 + 0.60 * s, y0),
        ],
        closed=True, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z,
    )
    ax.add_patch(poly)
    # Smokestack
    ax.add_patch(Rectangle((x0 + 0.45 * s, y0 + 0.36 * s), 0.10 * s, 0.26 * s, facecolor=SLATE, edgecolor=ec, lw=1.0, zorder=z - 1))
    # Windows
    for wx in (x0 + 0.10 * s, x0 + 0.32 * s):
        ax.add_patch(Rectangle((wx, y0 + 0.12 * s), 0.14 * s, 0.13 * s, facecolor="white", edgecolor=ec, lw=1.0, zorder=z + 1))
    # Adjacent attached bulk silo on right
    ax.add_patch(Rectangle((x0 + 0.64 * s, y0), 0.22 * s, 0.48 * s, facecolor="#CBD5E1", edgecolor=ec, lw=1.2, zorder=z))
    ax.add_patch(Wedge((x0 + 0.75 * s, y0 + 0.48 * s), 0.11 * s, 0, 180, facecolor=ec, edgecolor=ec, lw=1.0, zorder=z + 1))


def draw_bulk_truck(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = BLUE, ec: str = NAVY, z: int = 6) -> None:
    """Heavy V_large multi-compartment bulk feed tanker with 3 wheels."""
    x0, y0 = cx - 0.50 * s, cy - 0.16 * s
    # Tank trailer (rounded cylinder)
    rbox(ax, x0, y0, 0.66 * s, 0.34 * s, fc=LIGHT_BLUE, ec=ec, lw=1.4, zorder=z, rounding=0.06)
    # 2 compartment divider seams (3 compartments)
    for dx in (0.22 * s, 0.44 * s):
        ax.plot([x0 + dx, x0 + dx], [y0 + 0.02 * s, y0 + 0.32 * s], color=ec, lw=1.2, ls="--", zorder=z + 1)
    # Tractor cab
    cab = Polygon(
        [(x0 + 0.68 * s, y0), (x0 + 0.68 * s, y0 + 0.30 * s), (x0 + 0.88 * s, y0 + 0.30 * s), (x0 + 0.98 * s, y0 + 0.14 * s), (x0 + 0.98 * s, y0)],
        closed=True, facecolor=fc, edgecolor=ec, lw=1.3, zorder=z,
    )
    ax.add_patch(cab)
    # Windshield
    ws = Polygon(
        [(x0 + 0.75 * s, y0 + 0.16 * s), (x0 + 0.75 * s, y0 + 0.26 * s), (x0 + 0.86 * s, y0 + 0.26 * s), (x0 + 0.92 * s, y0 + 0.16 * s)],
        closed=True, facecolor="white", edgecolor=ec, lw=0.9, zorder=z + 1,
    )
    ax.add_patch(ws)
    # 3 wheels
    for wx in (x0 + 0.14 * s, x0 + 0.50 * s, x0 + 0.84 * s):
        ax.add_patch(Circle((wx, y0 - 0.02 * s), 0.085 * s, facecolor=SLATE, edgecolor="white", lw=0.8, zorder=z + 2))
        ax.add_patch(Circle((wx, y0 - 0.02 * s), 0.032 * s, facecolor="white", zorder=z + 3))


def draw_bag_truck(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = AMBER, ec: str = SLATE, z: int = 6) -> None:
    """Light V_small flatbed/rural truck loaded with 25-50 kg feed bags."""
    x0, y0 = cx - 0.42 * s, cy - 0.16 * s
    # Flatbed base
    ax.add_patch(Rectangle((x0, y0), 0.52 * s, 0.08 * s, facecolor=SLATE, edgecolor=ec, lw=1.0, zorder=z))
    # Stacked feed sacks (2x2 rounded pills)
    for row, dx_off in [(0.09 * s, 0.03 * s), (0.21 * s, 0.08 * s)]:
        for k in range(2):
            rbox(ax, x0 + dx_off + k * 0.21 * s, y0 + row, 0.19 * s, 0.10 * s, fc=LIGHT_AMBER, ec=RED, lw=1.1, zorder=z + 1, rounding=0.04)
    # Light pickup cab
    cab = Polygon(
        [(x0 + 0.54 * s, y0), (x0 + 0.54 * s, y0 + 0.26 * s), (x0 + 0.72 * s, y0 + 0.26 * s), (x0 + 0.82 * s, y0 + 0.13 * s), (x0 + 0.82 * s, y0)],
        closed=True, facecolor=fc, edgecolor=ec, lw=1.3, zorder=z,
    )
    ax.add_patch(cab)
    ax.add_patch(Rectangle((x0 + 0.59 * s, y0 + 0.14 * s), 0.12 * s, 0.09 * s, facecolor="white", edgecolor=ec, lw=0.9, zorder=z + 1))
    for wx in (x0 + 0.16 * s, x0 + 0.68 * s):
        ax.add_patch(Circle((wx, y0 - 0.02 * s), 0.08 * s, facecolor=SLATE, edgecolor="white", lw=0.8, zorder=z + 2))
        ax.add_patch(Circle((wx, y0 - 0.02 * s), 0.03 * s, facecolor="white", zorder=z + 3))


def draw_barn(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_GREEN, ec: str = GREEN, z: int = 6) -> None:
    """Livestock barn with gambrel roof, vent cupola, and cross-braced double door."""
    bw, bh = 0.68 * s, 0.34 * s
    x0, y0 = cx - bw / 2, cy - 0.32 * s
    # Body
    ax.add_patch(Rectangle((x0, y0), bw, bh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    # Gambrel roof
    roof = Polygon(
        [(x0 - 0.05 * s, y0 + bh), (x0 + 0.10 * s, y0 + bh + 0.18 * s), (cx, y0 + bh + 0.28 * s),
         (x0 + bw - 0.10 * s, y0 + bh + 0.18 * s), (x0 + bw + 0.05 * s, y0 + bh)],
        closed=True, facecolor=ec, edgecolor=SLATE, lw=1.1, zorder=z + 1,
    )
    ax.add_patch(roof)
    # Barn double door with X-brace
    dw, dh = 0.26 * s, 0.23 * s
    dx = cx - dw / 2
    ax.add_patch(Rectangle((dx, y0), dw, dh, facecolor="white", edgecolor=ec, lw=1.2, zorder=z + 1))
    ax.plot([dx, dx + dw], [y0, y0 + dh], color=ec, lw=1.0, zorder=z + 2)
    ax.plot([dx, dx + dw], [y0 + dh, y0], color=ec, lw=1.0, zorder=z + 2)


def draw_wash_arch(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_GREEN, ec: str = GREEN, z: int = 6) -> None:
    """C&D truck-wash gantry arch with spray nozzles and disinfectant droplets."""
    aw, ah = 0.74 * s, 0.54 * s
    x0, y0 = cx - aw / 2, cy - 0.28 * s
    # Left & right pillars + top beam
    ax.add_patch(Rectangle((x0, y0), 0.11 * s, ah, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    ax.add_patch(Rectangle((x0 + aw - 0.11 * s, y0), 0.11 * s, ah, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    ax.add_patch(Rectangle((x0 - 0.04 * s, y0 + ah - 0.12 * s), aw + 0.08 * s, 0.13 * s, facecolor=ec, edgecolor=SLATE, lw=1.1, zorder=z + 1))
    # Spray streams + blue droplets
    for sx in (cx - 0.15 * s, cx, cx + 0.15 * s):
        ax.plot([sx, sx + (cx - sx) * 0.25], [y0 + ah - 0.14 * s, y0 + 0.16 * s], color=SKY, lw=1.3, ls=":", zorder=z + 2)
        ax.add_patch(Circle((sx + (cx - sx) * 0.20, y0 + 0.12 * s), 0.032 * s, facecolor=BLUE, zorder=z + 2))
    # Mini floor pad
    ax.plot([x0 - 0.06 * s, x0 + aw + 0.06 * s], [y0, y0], color=SLATE, lw=1.6, zorder=z + 1)


def draw_crossdock(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_AMBER, ec: str = AMBER, z: int = 6) -> None:
    """Two-echelon cross-dock warehouse with pitched roof and twin loading bays."""
    w, h = 0.78 * s, 0.36 * s
    x0, y0 = cx - w / 2, cy - 0.28 * s
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    roof = Polygon([(x0 - 0.05 * s, y0 + h), (cx, y0 + h + 0.22 * s), (x0 + w + 0.05 * s, y0 + h)],
                   closed=True, facecolor=ec, edgecolor=SLATE, lw=1.1, zorder=z + 1)
    ax.add_patch(roof)
    # Two loading bays
    for bx in (x0 + 0.10 * s, x0 + 0.44 * s):
        ax.add_patch(Rectangle((bx, y0), 0.24 * s, 0.22 * s, facecolor="white", edgecolor=SLATE, lw=1.0, zorder=z + 1))
        ax.add_patch(Rectangle((bx + 0.04 * s, y0 + 0.02 * s), 0.16 * s, 0.09 * s, facecolor=AMBER, edgecolor=RED, lw=0.8, zorder=z + 2))


def draw_plant(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_RED, ec: str = DARK_RED, z: int = 6) -> None:
    """Slaughterhouse / rendering facility with stepped roof and dock gate."""
    w, h = 0.72 * s, 0.42 * s
    x0, y0 = cx - w / 2, cy - 0.28 * s
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor=fc, edgecolor=ec, lw=1.4, zorder=z))
    ax.add_patch(Rectangle((x0 + 0.08 * s, y0 + h), 0.24 * s, 0.12 * s, facecolor=ec, edgecolor=SLATE, lw=1.0, zorder=z))
    ax.add_patch(Rectangle((x0 + 0.44 * s, y0), 0.20 * s, 0.24 * s, facecolor="white", edgecolor=ec, lw=1.1, zorder=z + 1))
    # Cross/warning stripe on roof vent
    ax.add_patch(Rectangle((x0 + 0.10 * s, y0 + 0.14 * s), 0.24 * s, 0.14 * s, facecolor="white", edgecolor=ec, lw=0.9, zorder=z + 1))


def draw_virus(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, color: str = DARK_RED, z: int = 8) -> None:
    """Clean ASF pathogen icon (core + 8 radial spike pins)."""
    r_core = 0.13 * s
    r_tip = 0.24 * s
    for deg in range(0, 360, 45):
        rad = np.deg2rad(deg)
        x1, y1 = cx + r_tip * np.cos(rad), cy + r_tip * np.sin(rad)
        ax.plot([cx, x1], [cy, y1], color=color, lw=1.4, zorder=z)
        ax.add_patch(Circle((x1, y1), 0.036 * s, facecolor=color, zorder=z + 1))
    ax.add_patch(Circle((cx, cy), r_core, facecolor="#FEE2E2", edgecolor=color, lw=1.4, zorder=z + 1))
    ax.add_patch(Circle((cx, cy), r_core * 0.45, facecolor=color, zorder=z + 2))


def draw_shield(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = GREEN, ec: str = "#065F46", z: int = 8) -> None:
    """Biosecurity shield badge with bold white checkmark."""
    pts = [
        (cx - 0.22 * s, cy + 0.24 * s),
        (cx, cy + 0.30 * s),
        (cx + 0.22 * s, cy + 0.24 * s),
        (cx + 0.20 * s, cy - 0.04 * s),
        (cx, cy - 0.28 * s),
        (cx - 0.20 * s, cy - 0.04 * s),
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, lw=1.3, zorder=z))
    ax.plot([cx - 0.10 * s, cx - 0.02 * s, cx + 0.11 * s],
            [cy + 0.01 * s, cy - 0.09 * s, cy + 0.11 * s],
            color="white", lw=2.0, solid_capstyle="round", zorder=z + 1)


def draw_cloud_iot(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, fc: str = LIGHT_BLUE, ec: str = BLUE, z: int = 7) -> None:
    """Digital Twin cloud icon with wireless broadcast arcs."""
    rbox(ax, cx - 0.30 * s, cy - 0.16 * s, 0.60 * s, 0.22 * s, fc=fc, ec=ec, lw=1.2, zorder=z, rounding=0.08)
    for dx, dy, rad in [(-0.14 * s, 0.04 * s, 0.15 * s), (0.04 * s, 0.09 * s, 0.19 * s), (0.20 * s, 0.01 * s, 0.12 * s)]:
        ax.add_patch(Circle((cx + dx, cy + dy), rad, facecolor=fc, edgecolor=ec, lw=1.1, zorder=z))
    # Mask inner edges
    rbox(ax, cx - 0.24 * s, cy - 0.14 * s, 0.48 * s, 0.18 * s, fc=fc, ec=fc, lw=0.0, zorder=z + 1, rounding=0.06)
    # Signal arcs below cloud
    for r_arc in (0.12 * s, 0.22 * s):
        ax.add_patch(Arc((cx, cy - 0.22 * s), 2 * r_arc, 2 * r_arc, angle=0, theta1=225, theta2=315, color=ec, lw=1.3, zorder=z + 2))


def draw_qr_badge(ax: plt.Axes, cx: float, cy: float, s: float = 1.0, ec: str = NAVY, z: int = 7) -> None:
    """Electronic QR C&D clearance badge."""
    w = 0.36 * s
    x0, y0 = cx - w / 2, cy - w / 2
    ax.add_patch(Rectangle((x0, y0), w, w, facecolor="white", edgecolor=ec, lw=1.3, zorder=z))
    sq = 0.10 * s
    for qx, qy in [(x0 + 0.03 * s, y0 + w - sq - 0.03 * s), (x0 + w - sq - 0.03 * s, y0 + w - sq - 0.03 * s), (x0 + 0.03 * s, y0 + 0.03 * s)]:
        ax.add_patch(Rectangle((qx, qy), sq, sq, facecolor=ec, zorder=z + 1))
    ax.add_patch(Rectangle((x0 + w - sq - 0.03 * s, y0 + 0.03 * s), sq * 0.65, sq * 0.65, facecolor=GREEN, zorder=z + 1))


# ==============================================================================
# 11. Iconic End-to-End Physical, Pathogen & Data SC Map (TRE / IJPE Style)
# ==============================================================================

def build_scm11(out_dir: Path) -> None:
    W, H = 14.0, 7.2
    fig, ax = new_canvas(W, H)

    ax.text(7.0, 6.86, "Supply Chain Map 11: Iconic Multi-Echelon Feed, Pathogen Counter-Flow & Digital-Twin Telemetry (TRE / IJPE Style)",
            ha="center", va="center", fontsize=11.3, fontweight="bold", color=SLATE)
    ax.text(7.0, 6.50, "Integrating physical grain-to-farm flows, mechanical fomite carry-over rho(t), C&D wash gating delta_w, and real-time QR/GPS telemetry",
            ha="center", va="center", fontsize=8.6, color=GREY)

    # Top Digital Twin / Information Telemetry Ribbon (y=5.32..6.16)
    rbox(ax, 0.70, 5.34, 12.60, 0.84, fc="#F0F9FF", ec=SKY, lw=1.4, ls="--", zorder=1, rounding=0.14)
    draw_cloud_iot(ax, 1.38, 5.78, s=0.92)
    ax.text(1.98, 5.78, "CYBER TELEMETRY\n& SILO IOT LAYER", ha="left", va="center", fontsize=7.6, fontweight="bold", color=NAVY)
    ax.text(7.72, 5.88, "Ultrasonic Silo Levels  |  GPS V_large / V_small Trace  |  Electronic C&D QR Clearance",
            ha="center", va="center", fontsize=7.9, fontweight="bold", color=BLUE)
    ax.text(7.72, 5.56, "Feeds exact SVNS/TFN alpha-cut belief fusion (U2b) and BA-IRP / BA-LRP route certification",
            ha="center", va="center", fontsize=7.3, color=SLATE)
    draw_qr_badge(ax, 12.75, 5.76, s=1.00)

    # 6 Echelon Cards along y=2.15..4.65
    # 1. Grain Port / Silos
    rbox(ax, 0.35, 2.35, 1.85, 2.25, fc=LIGHT_BG, ec=NAVY, lw=1.6, zorder=2)
    draw_silo(ax, 1.27, 3.92, s=1.05, fc=LIGHT_BLUE, ec=NAVY)
    ax.text(1.27, 3.00, "1. Grain Silos\n& Raw Inputs", ha="center", va="center", fontsize=8.4, fontweight="bold", color=SLATE)
    ax.text(1.27, 2.58, "Import premix &\nbulk soy/corn", ha="center", va="center", fontsize=7.1, color=GREY)

    # 2. Feed Mill Depot d0
    rbox(ax, 2.55, 2.35, 1.95, 2.25, fc=LIGHT_BLUE, ec=BLUE, lw=1.7, zorder=2)
    draw_factory(ax, 3.52, 3.92, s=1.05, fc="white", ec=BLUE)
    ax.text(3.52, 3.00, "2. Feed Mill\nDepot d0", ha="center", va="center", fontsize=8.4, fontweight="bold", color=NAVY)
    ax.text(3.52, 2.58, "Multi-compartment\nbulk + bagged lines", ha="center", va="center", fontsize=7.1, color=SLATE)

    # 3. Heterogeneous Fleet
    rbox(ax, 4.85, 2.35, 2.15, 2.25, fc="#EFF6FF", ec=BLUE, lw=1.6, zorder=2)
    draw_bulk_truck(ax, 5.92, 4.15, s=0.88, fc=BLUE, ec=NAVY)
    ax.text(5.92, 3.74, "V_large Bulk Tanker", ha="center", va="center", fontsize=7.2, fontweight="bold", color=NAVY)
    draw_bag_truck(ax, 5.92, 3.16, s=0.88, fc=AMBER, ec=SLATE)
    ax.text(5.92, 2.66, "3. Fleet Dispatch\nV_small Rural Truck", ha="center", va="center", fontsize=7.8, fontweight="bold", color=SLATE)

    # 4. C&D Biosecurity Wash Gate w in W
    rbox(ax, 7.35, 2.35, 2.00, 2.25, fc="#ECFDF5", ec=GREEN, lw=2.0, zorder=2)
    draw_wash_arch(ax, 8.20, 3.92, s=1.05, fc=LIGHT_GREEN, ec=GREEN)
    draw_shield(ax, 8.88, 4.18, s=0.72, fc=GREEN)
    ax.text(8.35, 3.00, "4. C&D Wash Gate\nw in W (N3/N4)", ha="center", va="center", fontsize=8.4, fontweight="bold", color="#065F46")
    ax.text(8.35, 2.58, "rho_dep = delta_w * rho_arr\n(y_w in {0,1} or fixed)", ha="center", va="center", fontsize=7.1, color=SLATE)

    # 5. Tiered Livestock Farms (3 stacked barn micro-cards)
    rbox(ax, 9.65, 2.15, 2.28, 2.65, fc=LIGHT_BG, ec=SLATE, lw=1.5, zorder=2)
    ax.text(10.79, 4.62, "5. Tiered Livestock Farms", ha="center", va="center", fontsize=8.1, fontweight="bold", color=SLATE)
    tier_cards = [
        (3.82, LIGHT_GREEN, GREEN, "GGP / GP Core", "nu=40-100 | s=0", False),
        (3.04, LIGHT_AMBER, AMBER, "PS / Commercial", "nu=20 | Mixed", False),
        (2.26, LIGHT_RED, DARK_RED, "Smallholders", "s=0.25-0.85", True),
    ]
    for ty, tfc, tec, ttl, sub, bad in tier_cards:
        rbox(ax, 9.75, ty, 2.08, 0.64, fc=tfc, ec=tec, lw=1.3, zorder=3, rounding=0.07)
        draw_barn(ax, 10.08, ty + 0.34, s=0.52, fc="white", ec=tec, z=6)
        if bad:
            draw_virus(ax, 11.62, ty + 0.44, s=0.36, color=DARK_RED, z=8)
        ax.text(10.42, ty + 0.43, ttl, ha="left", va="center", fontsize=7.1, fontweight="bold", color=SLATE, zorder=6)
        ax.text(10.42, ty + 0.19, sub, ha="left", va="center", fontsize=6.5, color=SLATE, zorder=6)

    # 6. Slaughterhouse & Rendering
    rbox(ax, 12.22, 2.35, 1.48, 2.25, fc="#FFF1F2", ec=DARK_RED, lw=1.7, zorder=2)
    draw_plant(ax, 12.90, 3.92, s=0.92, fc=LIGHT_RED, ec=DARK_RED)
    draw_virus(ax, 13.40, 4.24, s=0.50, color=DARK_RED, z=8)
    ax.text(12.96, 3.00, "6. Slaughter &\nRendering Plant", ha="center", va="center", fontsize=8.1, fontweight="bold", color=DARK_RED)
    ax.text(12.96, 2.58, "High fomite exit\n& return haul", ha="center", va="center", fontsize=7.0, color=SLATE)

    # Forward horizontal arrows between echelons
    for x0, x1, col in [(2.22, 2.53, NAVY), (4.52, 4.83, BLUE), (7.02, 7.33, GREEN), (9.37, 9.63, GREEN), (11.95, 12.20, AMBER)]:
        arrow(ax, (x0, 3.60), (x1, 3.60), color=col, lw=2.3)

    # Telemetry vertical dotted connectors from physical nodes up to Cyber Ribbon
    for tx, col in [(3.52, BLUE), (5.92, BLUE), (8.35, GREEN), (10.79, SKY)]:
        arrow(ax, (tx, 4.66), (tx, 5.32), color=col, lw=1.4, ls=":", ms=10, style="<->")

    # Reverse Fomite Counter-Flow arc along y=1.05..2.12
    arrow(ax, (12.95, 2.32), (10.80, 2.12), color=DARK_RED, lw=2.2, ls="--", rad=-0.20)
    arrow(ax, (10.40, 2.12), (8.35, 2.32), color=DARK_RED, lw=2.3, ls="--", rad=-0.22)
    rbox(ax, 4.95, 1.06, 8.75, 0.58, fc="#FFF5F5", ec=DARK_RED, lw=1.4, zorder=3, rounding=0.08)
    draw_virus(ax, 5.32, 1.35, s=0.52, color=DARK_RED, z=7)
    ax.text(9.62, 1.35, "Reverse Fomite Path: Unwashed return trucks amplify GGP exposure up to R = 100*rho;\nMandatory C&D Wash Gate (Echelon 4) cuts carryover by (1 - delta_w) >= 90%",
            ha="center", va="center", fontsize=7.3, fontweight="bold", color=DARK_RED)
    arrow(ax, (8.35, 2.32), (3.52, 2.32), color=GREEN, lw=2.0, ls="-", rad=-0.16)
    ax.text(2.85, 1.35, "Sanitized\nClean Return", ha="center", va="center", fontsize=7.4, fontweight="bold", color=GREEN,
            bbox={"boxstyle": "round,pad=0.18", "fc": LIGHT_GREEN, "ec": GREEN}, zorder=5)

    # Bottom Publication Legend Bar (y=0.20..0.78)
    rbox(ax, 0.35, 0.20, 13.35, 0.62, fc=LIGHT_BG, ec=GREY, lw=1.1, zorder=2, rounding=0.08)
    leg_items = [
        (1.15, "line", BLUE, "-", "Forward Feed / Clean Flow"),
        (3.85, "line", GREEN, "-", "Certified Post-C&D Dispatch"),
        (6.70, "line", DARK_RED, "--", "Reverse Fomite Load rho(t)"),
        (9.45, "line", SKY, ":", "IoT / GPS / QR Telemetry"),
        (11.75, "icon_virus", DARK_RED, "-", "ASF Shedding s_i > 0"),
    ]
    for lx, kind, col, ls_i, txt in leg_items:
        if kind == "line":
            ax.plot([lx - 0.60, lx - 0.22], [0.51, 0.51], color=col, lw=2.4, ls=ls_i, zorder=5)
        else:
            draw_virus(ax, lx - 0.38, 0.51, s=0.42, color=col, z=7)
        ax.text(lx - 0.14, 0.51, txt, ha="left", va="center", fontsize=7.2, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm11_iconic_end_to_end_sc")


# ==============================================================================
# 12. 2D Spatial Road-Network & Biosecurity Corridor Map (EJOR / COR Style)
# ==============================================================================

def build_scm12(out_dir: Path) -> None:
    W, H = 14.0, 7.2
    fig, ax = new_canvas(W, H)

    ax.text(7.0, 6.86, "Supply Chain Map 12: Spatial Road-Network Topologies & Endogenous C&D Corridor Re-Routing (EJOR / COR Style)",
            ha="center", va="center", fontsize=11.3, fontweight="bold", color=SLATE)
    ax.text(7.0, 6.50, "Comparing Cost-Only VRP (O0, left) against Exact 2E Biosecurity-Aware LRP (D3 x N4/N5 x O2, right) on the same regional road geometry",
            ha="center", va="center", fontsize=8.6, color=GREY)

    panels = [
        (0.35, "A. Classical Cost-Only VRP (O0, No C&D, Mixed Fleets)", "#FFFDFB", SLATE, False),
        (7.15, "B. Exact BA-LRP / 2E-BA-LRP (D3 x N4/N5 x O2, Open w1*)", "#F8FFFE", GREEN, True),
    ]

    for px, ptitle, pfc, pec, is_bio in panels:
        pw, ph = 6.50, 5.15
        py = 1.05
        rbox(ax, px, py, pw, ph, fc=pfc, ec=pec, lw=1.8, zorder=1, rounding=0.14)
        ax.text(px + pw / 2, py + ph - 0.26, ptitle, ha="center", va="center", fontsize=9.2, fontweight="bold", color=SLATE, zorder=5)

        # Geographic zoning patches inside map
        # Top-right: Clean GGP/GP Breeding Core
        rbox(ax, px + 3.55, py + 2.78, 2.80, 1.85, fc="#DCFCE7", ec=GREEN, lw=1.2, ls="--", zorder=2, rounding=0.14, alpha=0.65)
        ax.text(px + 4.95, py + 4.44, "3F Clean Breeding Core (nu=40-100)", ha="center", va="center", fontsize=6.9, fontweight="bold", color="#065F46", zorder=4)

        # Bottom-right: Endemic Rural Smallholder Belt (V_small only)
        rbox(ax, px + 3.45, py + 0.26, 2.90, 2.02, fc="#FEE2E2", ec=RED, lw=1.2, ls="--", zorder=2, rounding=0.14, alpha=0.55)
        ax.text(px + 4.90, py + 0.44, "Smallholder Belt (V_small Narrow Lanes)", ha="center", va="center", fontsize=6.8, fontweight="bold", color=DARK_RED, zorder=4)

        # Underlying highway (Mill -> Center -> Core)
        ax.plot([px + 0.95, px + 3.00, px + 4.65], [py + 2.65, py + 3.30, py + 3.60], color="#CBD5E1", lw=6.0, solid_capstyle="round", zorder=2)
        ax.plot([px + 2.85, px + 4.30], [py + 2.25, py + 1.30], color="#E2E8F0", lw=3.0, ls="--", zorder=2)

        # Spatial Node Coordinates
        mill_pt = (px + 0.85, py + 2.65)
        w1_pt = (px + 2.38, py + 2.35)
        w2_pt = (px + 2.55, py + 3.82)
        ggp_pt = (px + 5.42, py + 3.75)
        gp_pt = (px + 4.25, py + 3.22)
        f4_pt = (px + 4.35, py + 1.70)
        sh_pt = (px + 5.60, py + 1.15)

        # Mill Icon
        draw_factory(ax, mill_pt[0], mill_pt[1] + 0.12, s=0.78, fc=LIGHT_BLUE, ec=NAVY, z=7)
        ax.text(mill_pt[0], mill_pt[1] - 0.36, "Feed Mill d0", ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY, zorder=7)

        # Candidate / Opened C&D + Hub Sites
        if not is_bio:
            draw_wash_arch(ax, w1_pt[0], w1_pt[1] + 0.14, s=0.60, fc=LIGHT_GREY, ec=GREY, z=6)
            ax.text(w1_pt[0], w1_pt[1] - 0.26, "Cand. w1 (y=0)", ha="center", va="center", fontsize=6.8, color=GREY, zorder=7)
            draw_wash_arch(ax, w2_pt[0], w2_pt[1] + 0.08, s=0.58, fc=LIGHT_GREY, ec=GREY, z=6)
            ax.text(w2_pt[0], w2_pt[1] - 0.30, "Cand. w2 (y=0)", ha="center", va="center", fontsize=6.8, color=GREY, zorder=7)
        else:
            rbox(ax, w1_pt[0] - 0.68, w1_pt[1] - 0.48, 1.36, 0.94, fc="white", ec=GREEN, lw=1.8, zorder=5, rounding=0.08)
            draw_wash_arch(ax, w1_pt[0] - 0.28, w1_pt[1] + 0.14, s=0.52, fc=LIGHT_GREEN, ec=GREEN, z=7)
            draw_crossdock(ax, w1_pt[0] + 0.28, w1_pt[1] + 0.12, s=0.48, fc=LIGHT_AMBER, ec=AMBER, z=7)
            ax.text(w1_pt[0], w1_pt[1] - 0.29, "Open C&D + Hub w1*\n(y_w1=1, delta=0.02)", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#065F46", zorder=8)
            draw_wash_arch(ax, w2_pt[0], w2_pt[1] + 0.08, s=0.52, fc=LIGHT_GREY, ec=GREY, z=6)
            ax.text(w2_pt[0], w2_pt[1] - 0.28, "Closed w2 (y=0)", ha="center", va="center", fontsize=6.6, color=GREY, zorder=7)

        # Farm Barn Icons
        draw_barn(ax, ggp_pt[0], ggp_pt[1] + 0.08, s=0.64, fc="white", ec=GREEN, z=7)
        ax.text(ggp_pt[0], ggp_pt[1] - 0.32, "GGP (nu=100)", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#065F46", zorder=7)

        draw_barn(ax, gp_pt[0], gp_pt[1] + 0.08, s=0.60, fc="white", ec=BLUE, z=7)
        ax.text(gp_pt[0], gp_pt[1] - 0.32, "GP (nu=40)", ha="center", va="center", fontsize=6.9, fontweight="bold", color=NAVY, zorder=7)

        draw_barn(ax, f4_pt[0], f4_pt[1] + 0.08, s=0.60, fc="#FEF3C7", ec=AMBER, z=7)
        ax.text(f4_pt[0], f4_pt[1] - 0.32, "Finisher (s=0.6)", ha="center", va="center", fontsize=6.8, fontweight="bold", color="#92400E", zorder=7)

        draw_barn(ax, sh_pt[0], sh_pt[1] + 0.08, s=0.62, fc="#FEE2E2", ec=DARK_RED, z=7)
        draw_virus(ax, sh_pt[0] + 0.35, sh_pt[1] + 0.28, s=0.42, color=DARK_RED, z=8)
        ax.text(sh_pt[0], sh_pt[1] - 0.32, "SH1 (s=0.85)", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DARK_RED, zorder=7)

        # Routing Polylines + Truck Icons
        if not is_bio:
            # Dirty naive cost-minimizing loop: Mill -> SH1 -> Finisher -> GGP -> GP -> Mill
            arrow(ax, (mill_pt[0] + 0.35, mill_pt[1] - 0.22), (sh_pt[0] - 0.35, sh_pt[1] - 0.02), color=DARK_RED, lw=2.3, ls="-", rad=0.25, z=4)
            arrow(ax, (sh_pt[0] - 0.32, sh_pt[1] + 0.18), (f4_pt[0] + 0.30, f4_pt[1]), color=DARK_RED, lw=2.2, ls="-", z=4)
            arrow(ax, (f4_pt[0] + 0.20, f4_pt[1] + 0.32), (ggp_pt[0] - 0.12, ggp_pt[1] - 0.42), color=DARK_RED, lw=2.5, ls="--", z=4)
            arrow(ax, (ggp_pt[0] - 0.35, ggp_pt[1] + 0.10), (gp_pt[0] + 0.32, gp_pt[1] + 0.10), color=DARK_RED, lw=2.1, ls="--", z=4)
            arrow(ax, (gp_pt[0] - 0.32, gp_pt[1] + 0.10), (mill_pt[0] + 0.35, mill_pt[1] + 0.15), color=BLUE, lw=2.0, ls="-", rad=-0.12, z=4)

            draw_virus(ax, px + 5.05, py + 2.48, s=0.58, color=DARK_RED, z=8)
            rbox(ax, px + 0.24, py + 0.28, 2.95, 0.90, fc="#FFF5F5", ec=DARK_RED, lw=1.6, zorder=6, rounding=0.08)
            ax.text(px + 1.71, py + 0.73, "CATASTROPHIC SPIKE\nDirty truck enters Core unwashed!\nGGP Peak Risk R_max = 72.00",
                    ha="center", va="center", fontsize=7.1, fontweight="bold", color=DARK_RED, zorder=7)
        else:
            # Safe 2-Echelon BA-LRP routes:
            # 1) Clean V_large loop: Mill -> GP -> GGP -> Mill
            arrow(ax, (mill_pt[0] + 0.38, mill_pt[1] + 0.18), (gp_pt[0] - 0.32, gp_pt[1] + 0.04), color=BLUE, lw=2.3, rad=-0.10, z=4)
            arrow(ax, (gp_pt[0] + 0.30, gp_pt[1] + 0.14), (ggp_pt[0] - 0.32, ggp_pt[1] + 0.08), color=GREEN, lw=2.2, z=4)
            arrow(ax, (ggp_pt[0] - 0.25, ggp_pt[1] + 0.38), (mill_pt[0] + 0.28, mill_pt[1] + 0.38), color=BLUE, lw=2.0, rad=-0.16, z=4)
            draw_bulk_truck(ax, px + 3.25, py + 4.35, s=0.60, fc=BLUE, ec=NAVY, z=8)

            # 2) Feeder bulk drop Mill -> w1*, then isolated V_small local loop w1* <-> F4 <-> SH1
            arrow(ax, (mill_pt[0] + 0.35, mill_pt[1] - 0.12), (w1_pt[0] - 0.70, w1_pt[1] - 0.05), color=BLUE, lw=2.2, z=4)
            arrow(ax, (w1_pt[0] + 0.70, w1_pt[1] - 0.08), (f4_pt[0] - 0.32, f4_pt[1] + 0.08), color=AMBER, lw=2.2, z=4)
            arrow(ax, (f4_pt[0] + 0.32, f4_pt[1] - 0.08), (sh_pt[0] - 0.32, sh_pt[1] + 0.08), color=AMBER, lw=2.2, z=4)
            arrow(ax, (sh_pt[0] - 0.35, sh_pt[1] - 0.12), (w1_pt[0] + 0.45, w1_pt[1] - 0.50), color=RED, lw=1.9, ls="--", rad=0.22, z=4)
            draw_bag_truck(ax, px + 4.25, py + 0.88, s=0.58, fc=AMBER, ec=SLATE, z=8)

            # Barrier shield on Core boundary
            draw_shield(ax, px + 5.05, py + 2.54, s=0.64, fc=GREEN, z=8)
            rbox(ax, px + 0.24, py + 0.28, 2.95, 0.90, fc="#ECFDF5", ec=GREEN, lw=1.6, zorder=6, rounding=0.08)
            ax.text(px + 1.71, py + 0.73, "BOUNDED EXACT SAFE ZONE\nV_small barred from GGP; w1* washes\nGGP Risk: 72.00 -> 0.36 (-99.5%)",
                    ha="center", va="center", fontsize=7.0, fontweight="bold", color="#065F46", zorder=7)

    # Shared Legend Bar along bottom y=0.22..0.82
    rbox(ax, 0.35, 0.22, 13.30, 0.62, fc=LIGHT_BG, ec=GREY, lw=1.1, zorder=2, rounding=0.08)
    items = [
        (0.55, "road_l", "V_large Clean Highway"),
        (2.95, "road_s", "V_small Rural Lane"),
        (5.30, "dirty", "Contaminated Carryover Edge"),
        (8.15, "wash", "Open C&D + Cross-Dock w1*"),
        (11.00, "shield", "Zero Core Spillover Gate"),
    ]
    for lx, kind, lbl in items:
        if kind == "road_l":
            ax.plot([lx, lx + 0.42], [0.53, 0.53], color=BLUE, lw=2.6, zorder=5)
        elif kind == "road_s":
            ax.plot([lx, lx + 0.42], [0.53, 0.53], color=AMBER, lw=2.4, ls="-", zorder=5)
        elif kind == "dirty":
            ax.plot([lx, lx + 0.42], [0.53, 0.53], color=DARK_RED, lw=2.4, ls="--", zorder=5)
        elif kind == "wash":
            draw_wash_arch(ax, lx + 0.20, 0.52, s=0.42, fc=LIGHT_GREEN, ec=GREEN, z=7)
        else:
            draw_shield(ax, lx + 0.20, 0.52, s=0.48, fc=GREEN, z=7)
        ax.text(lx + 0.50, 0.53, lbl, ha="left", va="center", fontsize=7.2, fontweight="bold", color=SLATE)

    save_map(fig, out_dir, "scm12_spatial_routing_corridor_map")


# ==============================================================================
# 13. Circular Closed-Loop Biosecurity Supply Chain Map (JCLP / IJPE Style)
# ==============================================================================

def build_scm13(out_dir: Path) -> None:
    W, H = 13.6, 7.6
    fig, ax = new_canvas(W, H)

    ax.text(6.8, 7.26, "Supply Chain Map 13: Circular Closed-Loop Livestock Biosecurity & Four Decontamination Intercept Gates (JCLP / IJPE CLSC Style)",
            ha="center", va="center", fontsize=11.1, fontweight="bold", color=SLATE)
    ax.text(6.8, 6.90, "Forward clockwise feed-protein value cycle (outer ring) vs. reverse pathogen recirculation hazard (inner ring) intercepted by C&D valves",
            ha="center", va="center", fontsize=8.5, color=GREY)

    cx, cy = 6.8, 3.65
    R_out = 2.48
    R_in = 1.25

    # Guide circular rings
    ax.add_patch(Circle((cx, cy), R_out, facecolor="none", edgecolor=SKY, lw=2.2, alpha=0.55, zorder=1))
    ax.add_patch(Circle((cx, cy), R_in, facecolor="#FFF5F5", edgecolor=RED, lw=1.8, ls="--", alpha=0.75, zorder=1))

    # 4 Outer Clockwise Forward Ring Arrows (between cardinal cards)
    # Note: clockwise arc segments around circle
    arc_angles = [(62, 22), (338, 298), (242, 202), (158, 118)]
    for a0, a1 in arc_angles:
        p0 = (cx + R_out * np.cos(np.deg2rad(a0)), cy + R_out * np.sin(np.deg2rad(a0)))
        p1 = (cx + R_out * np.cos(np.deg2rad(a1)), cy + R_out * np.sin(np.deg2rad(a1)))
        arrow(ax, p0, p1, color=BLUE, lw=2.6, rad=-0.22, ms=14, z=3)

    # 3 Inner Counter-Clockwise Reverse Hazard Arcs
    for a0, a1 in [(35, 115), (155, 235), (275, 355)]:
        p0 = (cx + R_in * np.cos(np.deg2rad(a0)), cy + R_in * np.sin(np.deg2rad(a0)))
        p1 = (cx + R_in * np.cos(np.deg2rad(a1)), cy + R_in * np.sin(np.deg2rad(a1)))
        arrow(ax, p0, p1, color=DARK_RED, lw=2.2, ls="--", rad=0.28, ms=12, z=3)

    # 4 Outer Cardinal Station Cards
    # Top: Feed Mill
    rbox(ax, cx - 1.40, cy + R_out - 0.42, 2.80, 0.96, fc=LIGHT_BLUE, ec=NAVY, lw=1.7, zorder=4)
    draw_factory(ax, cx - 0.85, cy + R_out + 0.08, s=0.72, fc="white", ec=NAVY, z=6)
    ax.text(cx + 0.35, cy + R_out + 0.16, "FEED MILL & SILOS", ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY, zorder=6)
    ax.text(cx + 0.35, cy + R_out - 0.12, "Clean dispatch rho=0", ha="center", va="center", fontsize=7.2, color=SLATE, zorder=6)

    # Right: Livestock Farms
    rbox(ax, cx + R_out + 0.35, cy - 0.52, 2.85, 1.04, fc=LIGHT_GREEN, ec=GREEN, lw=1.7, zorder=4)
    draw_barn(ax, cx + R_out + 0.88, cy + 0.02, s=0.70, fc="white", ec=GREEN, z=6)
    ax.text(cx + R_out + 2.02, cy + 0.14, "3F FARMS &\nSMALLHOLDERS", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#065F46", zorder=6)
    ax.text(cx + R_out + 2.02, cy - 0.24, "GGP nu=100 vs SH s>0", ha="center", va="center", fontsize=7.0, color=SLATE, zorder=6)
    arrow(ax, (cx + R_out, cy), (cx + R_out + 0.34, cy), color=BLUE, lw=2.2, ms=12, z=4)

    # Bottom: Slaughterhouse & Pork Chain
    rbox(ax, cx - 1.65, cy - R_out - 0.62, 3.30, 0.96, fc=LIGHT_RED, ec=DARK_RED, lw=1.7, zorder=4)
    draw_plant(ax, cx - 1.12, cy - R_out - 0.12, s=0.70, fc="white", ec=DARK_RED, z=6)
    ax.text(cx + 0.32, cy - R_out - 0.04, "SLAUGHTER & LIVE MARKET", ha="center", va="center", fontsize=8.0, fontweight="bold", color=DARK_RED, zorder=6)
    ax.text(cx + 0.32, cy - R_out - 0.34, "High fomite load exit", ha="center", va="center", fontsize=7.1, color=SLATE, zorder=6)

    # Left: Transport Fleet & 3PL Backhaul
    rbox(ax, cx - R_out - 3.20, cy - 0.52, 2.85, 1.04, fc="#EFF6FF", ec=BLUE, lw=1.7, zorder=4)
    draw_bulk_truck(ax, cx - R_out - 2.58, cy + 0.04, s=0.70, fc=BLUE, ec=NAVY, z=6)
    ax.text(cx - R_out - 1.32, cy + 0.14, "SHARED FEED &\n3PL FLEET POOL", ha="center", va="center", fontsize=8.0, fontweight="bold", color=NAVY, zorder=6)
    ax.text(cx - R_out - 1.32, cy - 0.24, "Tires, augers & bag reuse", ha="center", va="center", fontsize=7.0, color=SLATE, zorder=6)
    arrow(ax, (cx - R_out - 0.34, cy), (cx - R_out, cy), color=BLUE, lw=2.2, ms=12, z=4)

    # Center Biosecurity CLSC Objective Core
    rbox(ax, cx - 1.12, cy - 0.44, 2.24, 0.88, fc="white", ec=DARK_RED, lw=1.6, zorder=5, rounding=0.14)
    draw_virus(ax, cx - 0.80, cy, s=0.45, color=DARK_RED, z=7)
    ax.text(cx + 0.24, cy + 0.13, "Reverse Pathogen\nRecirculation Loop", ha="center", va="center", fontsize=7.1, fontweight="bold", color=DARK_RED, zorder=7)
    ax.text(cx + 0.24, cy - 0.22, "Broken by Gates 1-4", ha="center", va="center", fontsize=6.8, color=GREEN, fontweight="bold", zorder=7)

    # 4 Diagonal Intercept Gates blocking reverse-to-forward bleed
    gates = [
        (45, "Gate 1: TADD Wash w*\n(delta_w = 0.02)", "wash"),
        (315, "Gate 2: 2E Bag Cross-Dock\n(No V_sm Return)", "dock"),
        (225, "Gate 3: Isolated Mortality\n& Rendering Bay", "shield"),
        (135, "Gate 4: QR Clean-Seal &\n3PL Backhaul Penalty", "qr"),
    ]
    for deg, gtxt, gkind in gates:
        rad = np.deg2rad(deg)
        gx = cx + 2.90 * np.cos(rad)
        gy = cy + 1.98 * np.sin(rad)
        rbox(ax, gx - 1.38, gy - 0.38, 2.76, 0.76, fc="#ECFDF5", ec=GREEN, lw=1.6, zorder=6, rounding=0.09)
        if gkind == "wash":
            draw_wash_arch(ax, gx - 0.98, gy, s=0.48, fc="white", ec=GREEN, z=8)
        elif gkind == "dock":
            draw_crossdock(ax, gx - 0.98, gy, s=0.46, fc=LIGHT_AMBER, ec=AMBER, z=8)
        elif gkind == "shield":
            draw_shield(ax, gx - 0.98, gy, s=0.54, fc=GREEN, z=8)
        else:
            draw_qr_badge(ax, gx - 0.98, gy, s=0.62, ec=NAVY, z=8)
        ax.text(gx + 0.30, gy, gtxt, ha="center", va="center", fontsize=6.9, fontweight="bold", color="#065F46", zorder=8)

    # Bottom takeaway pill
    ax.text(6.8, 0.30, "CLSC Biosecurity Principle: Closing physical feed/bag/truck loops reduces cost, unless intercepted by Gates 1-4 enforcing O2 max peak risk <= eps.",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color=SLATE,
            bbox={"boxstyle": "round,pad=0.22", "fc": LIGHT_BG, "ec": GREY})

    save_map(fig, out_dir, "scm13_circular_clsc_biosecurity")


# ==============================================================================
# 14. SCOR Biosecurity Operations & Disruption Ripple Map (IJPR / Omega Style)
# ==============================================================================

def build_scm14(out_dir: Path) -> None:
    W, H = 14.0, 7.2
    fig, ax = new_canvas(W, H)

    ax.text(7.0, 6.86, "Supply Chain Map 14: SCOR-Aligned Livestock Supply Chain & Biosecurity Disruption Ripple Mitigation (IJPR / Omega Style)",
            ha="center", va="center", fontsize=11.1, fontweight="bold", color=SLATE)
    ax.text(7.0, 6.50, "Mapping how a single unmitigated red-farm contamination propagates through fleet quarantine into silo stockout, and where OP2/OP4/OP5 sever it",
            ha="center", va="center", fontsize=8.5, color=GREY)

    # Band 1: 5 SCOR Processes (y=4.68..6.12)
    rbox(ax, 0.30, 4.65, 13.40, 1.52, fc="#F0F9FF", ec=NAVY, lw=1.4, zorder=1, rounding=0.12)
    ax.text(0.55, 5.96, "LAYER A — SCOR CORE FEED SUPPLY CHAIN OPERATIONS", ha="left", va="center", fontsize=8.2, fontweight="bold", color=NAVY)
    scor_nodes = [
        (0.50, "1. SOURCE", "Grain Silo &\nBulk Storage", "silo", LIGHT_BLUE, NAVY),
        (3.15, "2. MAKE", "Feed Mill &\nBagging Line", "factory", LIGHT_BLUE, BLUE),
        (5.80, "3. DELIVER", "V_large / V_small\nFeed Trucks", "truck", "#EFF6FF", BLUE),
        (8.45, "4. SANITIZE", "TADD C&D Wash\n& 24-72h Dry", "wash", LIGHT_GREEN, GREEN),
        (11.10, "5. SERVE", "3F Breeding &\nSH Barns", "barn", LIGHT_GREEN, "#065F46"),
    ]
    for sx, ttl, sub, ikind, fc, ec in scor_nodes:
        rbox(ax, sx, 4.78, 2.30, 1.00, fc="white", ec=ec, lw=1.5, zorder=3, rounding=0.08)
        if ikind == "silo":
            draw_silo(ax, sx + 0.50, 5.28, s=0.72, fc=fc, ec=ec, z=6)
        elif ikind == "factory":
            draw_factory(ax, sx + 0.50, 5.28, s=0.72, fc=fc, ec=ec, z=6)
        elif ikind == "truck":
            draw_bulk_truck(ax, sx + 0.52, 5.28, s=0.68, fc=ec, ec=NAVY, z=6)
        elif ikind == "wash":
            draw_wash_arch(ax, sx + 0.50, 5.28, s=0.72, fc=fc, ec=ec, z=6)
        else:
            draw_barn(ax, sx + 0.50, 5.28, s=0.72, fc=fc, ec=ec, z=6)
        ax.text(sx + 1.55, 5.48, ttl, ha="center", va="center", fontsize=8.1, fontweight="bold", color=ec, zorder=6)
        ax.text(sx + 1.55, 5.08, sub, ha="center", va="center", fontsize=7.1, color=SLATE, zorder=6)
    for k in range(4):
        x0 = scor_nodes[k][0] + 2.32
        x1 = scor_nodes[k + 1][0] - 0.02
        arrow(ax, (x0, 5.28), (x1, 5.28), color=BLUE, lw=2.2)

    # Band 2: Disruption Ripple Cascade (y=2.45..4.28)
    rbox(ax, 0.30, 2.45, 13.40, 1.80, fc="#FFF5F5", ec=DARK_RED, lw=1.5, zorder=1, rounding=0.12)
    ax.text(0.55, 4.04, "LAYER B — DISRUPTION RIPPLE CASCADE (Unbuffered Myopic Cost Routing)", ha="left", va="center", fontsize=8.2, fontweight="bold", color=DARK_RED)
    ripples = [
        (0.50, "R1: ASF Shedding", "Red farm s=0.85 seeds\ntruck tires/auger", "virus"),
        (3.15, "R2: 48h Quarantine", "TADD wash & dry locks\ntruck off-road Days 3-4", "wash"),
        (5.80, "R3: -33% Fleet Cap", "Remaining trucks drop\nlow-priority rural routes", "truck"),
        (8.45, "R4: Silo Stockout", "Farm inventory < 20%\nunder delayed delivery", "silo"),
        (11.10, "R5: Forced Bypass!", "Unwashed 3PL cover hits\nGGP -> R_max = 72.00", "virus"),
    ]
    for rx, rttl, rsub, ikind in ripples:
        rbox(ax, rx, 2.62, 2.30, 1.18, fc="white", ec=DARK_RED, lw=1.5, zorder=3, rounding=0.08)
        if ikind == "virus":
            draw_virus(ax, rx + 0.36, 3.22, s=0.46, color=DARK_RED, z=7)
        elif ikind == "wash":
            draw_wash_arch(ax, rx + 0.36, 3.22, s=0.48, fc=LIGHT_AMBER, ec=AMBER, z=7)
        elif ikind == "truck":
            draw_bag_truck(ax, rx + 0.38, 3.22, s=0.48, fc=AMBER, ec=DARK_RED, z=7)
        else:
            draw_silo(ax, rx + 0.36, 3.22, s=0.50, fc=LIGHT_RED, ec=DARK_RED, z=7)
        ax.text(rx + 1.48, 3.45, rttl, ha="center", va="center", fontsize=7.4, fontweight="bold", color=DARK_RED, zorder=6)
        ax.text(rx + 1.48, 2.98, rsub, ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)
    for k in range(4):
        x0 = ripples[k][0] + 2.32
        x1 = ripples[k + 1][0] - 0.02
        arrow(ax, (x0, 3.22), (x1, 3.22), color=DARK_RED, lw=2.3, ls="--")

    # Band 3: Proactive OR Resilience Buffers (y=0.35..2.05)
    rbox(ax, 0.30, 0.35, 13.40, 1.72, fc="#ECFDF5", ec=GREEN, lw=1.6, zorder=1, rounding=0.12)
    ax.text(0.55, 1.88, "LAYER C — PROACTIVE OR BIOSECURITY BUFFERS SEVERING THE RIPPLE", ha="left", va="center", fontsize=8.2, fontweight="bold", color="#065F46")
    buffers = [
        (0.55, 4.00, "Buffer 1 (OP2): Endogenous Wash Bays", "Opening flexible C&D bays y_w cuts queue lag &\navoids bottleneck exposure (delta_w <= 0.05)", "wash", 3.15 + 1.15),
        (4.95, 4.00, "Buffer 2 (OP4): 2E Bag Cross-Dock", "Decouples V_small rural loop from V_large core;\ncaps GGP spillover risk -99.5%", "dock", 5.80 + 1.15),
        (9.35, 4.10, "Buffer 3 (OP5): Biosecure IRP Safety-Stock", "Pre-builds silo stock >20% before red visits;\neliminates forced unwashed 3PL dispatches", "silo", 8.45 + 1.15),
    ]
    for bx, bw, bttl, bsub, ikind, target_x in buffers:
        rbox(ax, bx, 0.50, bw, 1.15, fc="white", ec=GREEN, lw=1.6, zorder=3, rounding=0.09)
        if ikind == "wash":
            draw_wash_arch(ax, bx + 0.42, 0.96, s=0.54, fc=LIGHT_GREEN, ec=GREEN, z=6)
        elif ikind == "dock":
            draw_crossdock(ax, bx + 0.42, 0.96, s=0.54, fc=LIGHT_AMBER, ec=AMBER, z=6)
        else:
            draw_silo(ax, bx + 0.42, 0.96, s=0.56, fc=LIGHT_BLUE, ec=BLUE, z=6)
        draw_shield(ax, bx + 0.62, 1.34, s=0.38, fc=GREEN, z=8)
        ax.text(bx + 2.46, 1.32, bttl, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#065F46", zorder=6)
        ax.text(bx + 2.46, 0.86, bsub, ha="center", va="center", fontsize=6.7, color=SLATE, zorder=6)
        arrow(ax, (target_x, 2.08), (target_x, 2.58), color=GREEN, lw=2.2, ms=13, z=5)

    save_map(fig, out_dir, "scm14_scor_disruption_ripple_map")


# ==============================================================================
# 15. Cyber-Physical Digital Twin & Exact Solver Map (COMPAG / CAIE Style)
# ==============================================================================

def build_scm15(out_dir: Path) -> None:
    W, H = 14.0, 7.2
    fig, ax = new_canvas(W, H)

    ax.text(7.0, 6.86, "Supply Chain Map 15: Cyber-Physical Digital Twin & Exact Branch-and-Price Decision Architecture (COMPAG / CAIE Style)",
            ha="center", va="center", fontsize=11.0, fontweight="bold", color=SLATE)
    ax.text(7.0, 6.50, "Real-time farm, fleet & C&D telemetry drives SVNS/TFN dual crispification and exact Pareto optimization with closed-loop dispatch control",
            ha="center", va="center", fontsize=8.5, color=GREY)

    # Column 1: Physical Livestock & Feed World (x=0.35..4.35, y=1.15..6.10)
    rbox(ax, 0.35, 1.15, 4.00, 4.95, fc="#ECFDF5", ec=GREEN, lw=1.8, zorder=1, rounding=0.14)
    ax.text(2.35, 5.84, "1. PHYSICAL SUPPLY CHAIN", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#065F46")
    c1_rows = [
        (4.65, "Ultrasonic Silo Telemetry", "Live bin levels (Raba '22)\ntriggers OP5 dynamic IRP", "silo"),
        (3.55, "GPS-Tracked Mixed Fleet", "V_large tankers + V_small\nbanished from core", "truck"),
        (2.45, "TADD C&D Arch + QR Gate", "Stamps temp, dwell & delta_w\nbefore clean dispatch", "wash"),
        (1.35, "3F Nucleus & SH Barns", "Strict O2 peak cap eps\nprotects GGP/GP tiers", "barn"),
    ]
    for ry, rttl, rsub, ikind in c1_rows:
        rbox(ax, 0.55, ry, 3.60, 0.92, fc="white", ec=GREEN, lw=1.3, zorder=3, rounding=0.08)
        if ikind == "silo":
            draw_silo(ax, 1.05, ry + 0.46, s=0.68, fc=LIGHT_BLUE, ec=NAVY, z=6)
        elif ikind == "truck":
            draw_bulk_truck(ax, 1.08, ry + 0.46, s=0.66, fc=BLUE, ec=NAVY, z=6)
        elif ikind == "wash":
            draw_wash_arch(ax, 0.96, ry + 0.46, s=0.62, fc=LIGHT_GREEN, ec=GREEN, z=6)
            draw_qr_badge(ax, 1.44, ry + 0.46, s=0.56, ec=NAVY, z=7)
        else:
            draw_barn(ax, 1.05, ry + 0.46, s=0.68, fc=LIGHT_GREEN, ec=GREEN, z=6)
        ax.text(2.85, ry + 0.62, rttl, ha="center", va="center", fontsize=7.9, fontweight="bold", color=SLATE, zorder=6)
        ax.text(2.85, ry + 0.27, rsub, ha="center", va="center", fontsize=6.9, color=GREY, zorder=6)

    # Column 2: Cyber Digital Twin & Epistemic Cloud (x=4.80..9.20, y=1.15..6.10)
    rbox(ax, 4.80, 1.15, 4.40, 4.95, fc="#F0F9FF", ec=BLUE, lw=1.8, zorder=1, rounding=0.14)
    ax.text(7.00, 5.84, "2. DIGITAL TWIN & EPISTEMIC CLOUD", ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY)
    draw_cloud_iot(ax, 7.00, 5.28, s=1.02, fc="white", ec=BLUE, z=6)
    c2_stages = [
        (3.75, "Stage 2A: Vet Calibration Data Feed", "Parker '25 (2,004 swabs) | Urbaniec '25\nBolo '25 | Galvis '24/'25 GPS decay", LIGHT_RED, RED),
        (2.55, "Stage 2B: SVNS / TFN Belief Fusion", "Encodes (T, I, F) & triangular fuzzy\ne_tilde=(0.70,0.85,0.95), s_tilde", LIGHT_AMBER, AMBER),
        (1.35, "Stage 2C: Prop. 3 Dual Alpha-Cut", "U_alpha(delta_w) = 1 - L_alpha(e_w)\nZero Pitfall 3 flip; preserves linear duals", LIGHT_BLUE, BLUE),
    ]
    for ry, sttl, ssub, sfc, sec in c2_stages:
        rbox(ax, 5.02, ry, 3.96, 0.96, fc=sfc, ec=sec, lw=1.4, zorder=3, rounding=0.08)
        ax.text(7.00, ry + 0.68, sttl, ha="center", va="center", fontsize=7.9, fontweight="bold", color=SLATE, zorder=6)
        ax.text(7.00, ry + 0.30, ssub, ha="center", va="center", fontsize=7.0, color=SLATE, zorder=6)
    arrow(ax, (7.00, 4.94), (7.00, 4.73), color=BLUE, lw=1.7, ms=10)
    arrow(ax, (7.00, 3.73), (7.00, 3.53), color=AMBER, lw=1.7, ms=10)
    arrow(ax, (7.00, 2.53), (7.00, 2.33), color=BLUE, lw=1.7, ms=10)

    # Column 3: Exact Optimization Engine & Pareto Dashboard (x=9.65..13.65, y=1.15..6.10)
    rbox(ax, 9.65, 1.15, 4.00, 4.95, fc="#FEFCE8", ec=AMBER, lw=1.8, zorder=1, rounding=0.14)
    ax.text(11.65, 5.84, "3. EXACT OR ENGINE & PARETO UI", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#92400E")

    rbox(ax, 9.85, 4.15, 3.60, 1.38, fc="white", ec=NAVY, lw=1.5, zorder=3, rounding=0.09)
    draw_shield(ax, 10.30, 5.05, s=0.62, fc=NAVY, ec=SLATE, z=7)
    ax.text(11.95, 5.14, "Exact Set-Partitioning B&P\n(A2-Profile / A2-CG-SR)", ha="center", va="center", fontsize=7.9, fontweight="bold", color=NAVY, zorder=6)
    ax.text(11.65, 4.50, "- ESPPRC pricing on (cost, rho) labels\n- Valid Subset-Row (SR) + Wash cuts\n- Ex-post [Omega_L, Omega_M, Omega_R] audit",
            ha="center", va="center", fontsize=6.9, color=SLATE, zorder=6)

    # Embedded Mini Pareto Frontier Plot inside Column 3 bottom card!
    rbox(ax, 9.85, 1.35, 3.60, 2.58, fc="white", ec=AMBER, lw=1.5, zorder=3, rounding=0.09)
    ax.text(11.65, 3.74, "Exact Non-Convex Pareto Dashboard", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#92400E", zorder=6)
    # Mini plot frame in [10.45..13.25] x [1.75..3.45]
    px0, py0, pw, ph = 10.45, 1.78, 2.75, 1.66
    ax.plot([px0, px0, px0 + pw], [py0 + ph, py0, py0], color=SLATE, lw=1.3, zorder=5)
    ax.text(px0 - 0.16, py0 + ph / 2, "Peak Risk O2", ha="center", va="center", rotation=90, fontsize=6.8, fontweight="bold", color=SLATE, zorder=6)
    ax.text(px0 + pw / 2, py0 - 0.18, "Total Logistics & Wash Cost", ha="center", va="center", fontsize=6.8, fontweight="bold", color=SLATE, zorder=6)
    # Pareto points (decreasing non-convex frontier)
    par_x = px0 + np.array([0.28, 0.68, 1.15, 1.65, 2.25, 2.55])
    par_y = py0 + np.array([1.42, 0.92, 0.56, 0.34, 0.18, 0.12])
    ax.plot(par_x, par_y, color=BLUE, lw=2.0, zorder=6)
    ax.scatter(par_x, par_y, s=26, color=BLUE, zorder=7)
    # Highlight Knee-Point Optimal Policy
    ax.scatter([par_x[2]], [par_y[2]], s=72, color=GREEN, marker="*", zorder=8)
    ax.text(par_x[2] + 0.58, par_y[2] + 0.18, "Recommended\nExact Knee Policy", ha="center", va="center", fontsize=6.5, fontweight="bold", color=GREEN, zorder=8)
    # Naive cost-only dominated spike
    ax.scatter([px0 + 0.25], [py0 + 1.48], s=36, color=DARK_RED, marker="X", zorder=8)
    ax.text(px0 + 0.92, py0 + 1.46, "Naive O0 (Spike)", ha="center", va="center", fontsize=6.4, fontweight="bold", color=DARK_RED, zorder=8)

    # Inter-column forward arrows
    arrow(ax, (4.38, 3.65), (4.78, 3.65), color=BLUE, lw=2.5, ms=14)
    arrow(ax, (9.22, 3.65), (9.63, 3.65), color=AMBER, lw=2.5, ms=14)

    # Closed-Loop Feedback Control Arrow along bottom (y=0.35..0.95)
    rbox(ax, 0.35, 0.25, 13.30, 0.64, fc="#F0FDF4", ec=GREEN, lw=1.5, zorder=2, rounding=0.09)
    draw_shield(ax, 1.15, 0.57, s=0.58, fc=GREEN, z=7)
    draw_qr_badge(ax, 12.85, 0.57, s=0.68, ec=NAVY, z=7)
    arrow(ax, (11.65, 1.13), (11.65, 0.90), color=GREEN, lw=2.0, ms=12)
    arrow(ax, (11.65, 0.57), (2.35, 0.57), color=GREEN, lw=2.4, ms=14, z=5)
    arrow(ax, (2.35, 0.90), (2.35, 1.13), color=GREEN, lw=2.0, ms=12)
    ax.text(7.00, 0.57, "CLOSED-LOOP CONTROL: Certified Route Plans, Wash Slot Assignments (w^(m)) & Electronic QR Gate Clearances",
            ha="center", va="center", fontsize=7.4, fontweight="bold", color="#065F46",
            bbox={"boxstyle": "round,pad=0.16", "fc": "white", "ec": GREEN}, zorder=6)

    save_map(fig, out_dir, "scm15_cyber_physical_digital_twin_sc")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository root directory")
    args = parser.parse_args()
    out_dir = Path(args.repo).resolve() / "figures/supply_chain_maps"

    set_style()
    build_scm11(out_dir)
    build_scm12(out_dir)
    build_scm13(out_dir)
    build_scm14(out_dir)
    build_scm15(out_dir)
    print(f"All 5 Group C Iconic Supply Chain Maps written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
