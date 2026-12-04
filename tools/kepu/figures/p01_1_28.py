"""1.28 三相电路：Y/Δ 接法、相量图与三相功率。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Circle, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.28"]


def _arrow(ax, start, end, color, label=None, label_xy=None, lw=1.9):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=13))
    if label:
        ax.text(*label_xy, label, color=color, fontsize=9)


def _panel_connection(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）Y 接与 Δ 接", fontsize=11, pad=8)

    # Y 接
    cx, cy, r = 2.3, 4.1, 2.0
    ax.add_patch(Circle((cx, cy), 0.12, facecolor="black"))
    ax.text(cx - 0.05, cy - 0.35, "$N$", fontsize=10, ha="center")
    for ang, name in ((90, "A"), (210, "B"), (330, "C")):
        x = cx + r * np.cos(np.deg2rad(ang))
        y = cy + r * np.sin(np.deg2rad(ang))
        ax.plot([cx, x], [cy, y], color=PRIMARY, lw=1.8)
        ax.add_patch(Circle((x, y), 0.06, facecolor=PRIMARY))
        ax.text(x + 0.15, y + 0.15, name, fontsize=10, color=PRIMARY)
    ax.text(cx, 0.55, "Y：线电压 $\\sqrt{3}$ 相电压", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])

    # Δ 接
    pts = np.array([[7.4, 6.0], [5.8, 3.2], [9.0, 3.2]])
    for i in range(3):
        ax.plot([pts[i, 0], pts[(i + 1) % 3, 0]], [pts[i, 1], pts[(i + 1) % 3, 1]],
                color=SECONDARY, lw=1.8)
    for (x, y), name in zip(pts, ("A", "B", "C")):
        ax.add_patch(Circle((x, y), 0.07, facecolor=SECONDARY))
        ax.text(x + 0.15, y + 0.12, name, fontsize=10, color=SECONDARY)
    ax.text(7.4, 0.55, "Δ：线电压 $=$ 相电压", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])


def _panel_phasor(ax):
    ax.set_xlim(-1.6, 2.7)
    ax.set_ylim(-2.0, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）三相相量与线电压", fontsize=11, pad=8)

    ax.add_patch(Arc((0, 0), 3.4, 3.4, color=OKABE_ITO["grey"], lw=1.0))
    u = np.array([[1.0, 0.0],
                  [-0.5, -0.866],
                  [-0.5, 0.866]])
    names = ["$\\dot U_A$", "$\\dot U_B$", "$\\dot U_C$"]
    colors = [PRIMARY, ACCENT, SECONDARY]
    for vec, name, color in zip(u, names, colors):
        _arrow(ax, (0, 0), tuple(vec), color)
        ax.text(vec[0] * 1.12, vec[1] * 1.12 + 0.05, name, color=color,
                fontsize=9, ha="center")

    _arrow(ax, tuple(u[1]), tuple(u[0]), OKABE_ITO["orange"],
           "$\\dot U_{AB}=\\sqrt{3}U\\angle30^\\circ$", (0.25, -1.45))
    ax.plot([0, 0], [-1.2, 1.2], color=OKABE_ITO["grey"], lw=0.7, ls=":")
    ax.plot([-1.2, 1.2], [0, 0], color=OKABE_ITO["grey"], lw=0.7, ls=":")
    ax.text(0, -1.85, "互差 $120^\\circ$，线电压超前 $30^\\circ$",
            ha="center", fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_power(ax):
    ax.set_xlim(-0.5, 6.2)
    ax.set_ylim(-0.5, 4.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）三相功率三角形", fontsize=11, pad=8)

    ax.plot([0, 3.6], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([3.6, 3.6], [0, 2.7], color=ACCENT, lw=2.4)
    ax.plot([0, 3.6], [0, 2.7], color=PRIMARY, lw=2.4)
    ax.text(1.8, -0.55, "$P=23.2$ kW", ha="center", fontsize=9, color=SECONDARY)
    ax.text(3.8, 1.35, "$Q=17.4$ kvar", fontsize=9, color=ACCENT)
    ax.text(0.2, 2.0, "$S=29.0$ kVA", fontsize=9, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=0, theta2=36.87,
                     color=OKABE_ITO["grey"], lw=1.0))
    ax.text(1.0, 0.42, "$36.9^\\circ$", fontsize=8.5, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.4))
    _panel_connection(axes[0])
    _panel_phasor(axes[1])
    _panel_power(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.28", "y-delta-phasor-power", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_build(output_dir)]
