"""1.26 正弦稳态：相量、阻抗与功率三角形。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.26"]

THETA = np.deg2rad(53.13)


def _arrow(ax, start, end, color, label, label_xy, lw=2.0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=14))
    ax.text(*label_xy, label, color=color, fontsize=10)


def _panel_phasor(ax):
    ax.set_xlim(-2.2, 3.2)
    ax.set_ylim(-2.6, 2.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）相量：长度与夹角", fontsize=11, pad=8)

    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=-53, theta2=0,
                     color=OKABE_ITO["grey"], lw=1.0, ls="--"))
    _arrow(ax, (0, 0), (2.4, 0), SECONDARY, "$\\dot U=220\\angle0^\\circ$", (0.7, 0.18))
    _arrow(ax, (0, 0), (0.72, -0.96), PRIMARY, "$\\dot I=22\\angle-53.1^\\circ$", (-0.9, -1.35))
    ax.text(1.1, -0.45, "$\\theta=53.1^\\circ$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(0, -2.95, "电流滞后电压，夹角即功率因数角", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])


def _panel_impedance(ax):
    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.5, 9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）阻抗：邻边 $R$、对边 $X$", fontsize=11, pad=8)

    ax.plot([0, 6], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([6, 6], [0, 8], color=ACCENT, lw=2.4)
    ax.plot([0, 6], [0, 8], color=PRIMARY, lw=2.4)
    ax.text(3.0, -0.55, "$R=6\\,\\Omega$", ha="center", fontsize=10, color=SECONDARY)
    ax.text(6.3, 4.0, "$X=8\\,\\Omega$", fontsize=10, color=ACCENT)
    ax.text(2.0, 4.4, "$|Z|=10\\,\\Omega$", fontsize=10, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 3.2, 3.2, theta1=0, theta2=53.13,
                     color=OKABE_ITO["grey"], lw=1.1))
    ax.text(1.7, 0.55, "$53.1^\\circ$", fontsize=9, color=OKABE_ITO["grey"])


def _panel_power(ax):
    ax.set_xlim(-0.5, 6.2)
    ax.set_ylim(-0.5, 5.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）功率：邻边 $P$、对边 $Q$", fontsize=11, pad=8)

    ax.plot([0, 3.0], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([3.0, 3.0], [0, 4.0], color=ACCENT, lw=2.4)
    ax.plot([0, 3.0], [0, 4.0], color=PRIMARY, lw=2.4)
    ax.text(1.5, -0.55, "$P=2904$ W", ha="center", fontsize=9, color=SECONDARY)
    ax.text(3.2, 2.0, "$Q=3872$ var", fontsize=9, color=ACCENT)
    ax.text(0.1, 2.9, "$S=4840$ VA", fontsize=9, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=0, theta2=53.13,
                     color=OKABE_ITO["grey"], lw=1.0))
    ax.text(0.95, 0.4, "$53.1^\\circ$", fontsize=8.5, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.4))
    _panel_phasor(axes[0])
    _panel_impedance(axes[1])
    _panel_power(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.26", "phasor-impedance-power", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_build(output_dir)]
