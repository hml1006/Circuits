"""1.27 耦合电感：互感、同名端与 T 型等效。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.27"]


def _coil(ax, x, y0, y1, color=PRIMARY, turns=6):
    ys = np.linspace(y0, y1, 240)
    xs = x + 0.24 * np.sin((ys - y0) / (y1 - y0) * turns * np.pi)
    ax.plot(xs, ys, color=color, lw=2.0)


def _dot(ax, x, y, color=SECONDARY):
    ax.add_patch(Circle((x, y), 0.11, facecolor=color, edgecolor=color))


def _arrow(ax, start, end, color=ACCENT, lw=1.6):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=12))


def _panel_mutual(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）互感与同名端", fontsize=11, pad=8)

    _coil(ax, 3.0, 2.0, 5.8)
    _coil(ax, 6.6, 2.0, 5.8, color=SECONDARY)
    ax.plot([3.0, 3.0], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([3.0, 3.0], [5.8, 6.6], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [5.8, 6.6], color="black", lw=1.3)
    _dot(ax, 3.0, 6.15)
    _dot(ax, 6.6, 6.15)

    _arrow(ax, (3.0, 7.3), (3.0, 6.55), PRIMARY)
    ax.text(2.55, 7.35, "$i_1$", color=PRIMARY, fontsize=10)
    _arrow(ax, (6.6, 7.3), (6.6, 6.55), SECONDARY)
    ax.text(6.95, 7.35, "$i_2$", color=SECONDARY, fontsize=10)

    ax.annotate("", xy=(5.9, 4.1), xytext=(4.0, 4.1),
                arrowprops=dict(arrowstyle="<|-|>", color=OKABE_ITO["orange"], lw=1.5))
    ax.text(4.95, 4.35, "$M$", color=OKABE_ITO["orange"], fontsize=11, ha="center")
    ax.text(5.0, 0.6, "两电流都从同名端流入：互感项取正",
            ha="center", fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_polarity(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）同名端定互感电压极性", fontsize=11, pad=8)

    _coil(ax, 3.0, 2.0, 5.6)
    _coil(ax, 6.6, 2.0, 5.6, color=SECONDARY)
    _dot(ax, 3.0, 5.9)
    _dot(ax, 6.6, 5.9)
    ax.plot([3.0, 3.0], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([3.0, 3.0], [5.6, 6.4], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [5.6, 6.4], color="black", lw=1.3)

    ax.text(2.6, 6.7, "+", fontsize=12, color=PRIMARY)
    ax.text(2.6, 0.9, "-", fontsize=12, color=PRIMARY)
    ax.text(7.0, 6.7, "+", fontsize=12, color=SECONDARY)
    ax.text(7.0, 0.9, "-", fontsize=12, color=SECONDARY)

    ax.text(5.0, 5.0, "$u_2$ 的“+”在\n同名端一侧", ha="center", va="center",
            fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.0, 3.7, "$u_1=L_1\\frac{di_1}{dt}\\pm M\\frac{di_2}{dt}$",
            ha="center", fontsize=9.5)


def _inductor_h(ax, x0, x1, y, label):
    ax.plot([x0, (x0 + x1) / 2 - 0.45], [y, y], color="black", lw=1.3)
    ax.plot([(x0 + x1) / 2 + 0.45, x1], [y, y], color="black", lw=1.3)
    ys = np.linspace(-0.35, 0.35, 80)
    xs = (x0 + x1) / 2 + 0.3 * np.sin(ys / 0.35 * 3 * np.pi)
    ax.plot(xs, y + ys, color=PRIMARY, lw=1.8)
    ax.text((x0 + x1) / 2, y + 0.6, label, ha="center", fontsize=10, color=PRIMARY)


def _inductor_v(ax, x, y0, y1, label):
    ax.plot([x, x], [y0, (y0 + y1) / 2 - 0.45], color="black", lw=1.3)
    ax.plot([x, x], [(y0 + y1) / 2 + 0.45, y1], color="black", lw=1.3)
    ys = np.linspace(-0.35, 0.35, 80)
    xs = x + 0.3 * np.sin(ys / 0.35 * 3 * np.pi)
    ax.plot(xs, (y0 + y1) / 2 + ys, color=PRIMARY, lw=1.8)
    ax.text(x + 0.55, (y0 + y1) / 2, label, fontsize=10, color=PRIMARY, va="center")


def _panel_tequiv(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）T 型去耦等效", fontsize=11, pad=8)

    ax.plot([1.0, 2.0], [5.6, 5.6], color="black", lw=1.3)
    _inductor_h(ax, 2.0, 4.2, 5.6, "$L_a$")
    ax.plot([4.2, 5.0], [5.6, 5.6], color="black", lw=1.3)
    _inductor_h(ax, 5.0, 7.2, 5.6, "$L_b$")
    ax.plot([7.2, 8.2], [5.6, 5.6], color="black", lw=1.3)
    _inductor_v(ax, 5.0, 3.0, 5.6, "$L_c$")
    ax.plot([5.0, 8.2], [3.0, 3.0], color="black", lw=1.3)
    ax.plot([1.0, 1.0], [3.0, 5.6], color="black", lw=1.3)
    ax.plot([8.2, 8.2], [3.0, 5.6], color="black", lw=1.3)

    ax.plot([1.0], [5.6], "o", color=SECONDARY, ms=6)
    ax.text(0.75, 5.95, "1", fontsize=11)
    ax.plot([8.2], [5.6], "o", color=SECONDARY, ms=6)
    ax.text(8.35, 5.95, "2", fontsize=11)
    ax.plot([1.0], [3.0], "o", color=SECONDARY, ms=6)
    ax.text(0.75, 2.55, "1′", fontsize=11)
    ax.plot([8.2], [3.0], "o", color=SECONDARY, ms=6)
    ax.text(8.35, 2.55, "2′", fontsize=11)

    ax.text(2.95, 4.95, "$L_a=L_1\\mp M$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(6.0, 4.95, "$L_b=L_2\\mp M$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.55, 2.15, "$L_c=\\pm M$", fontsize=9, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.3))
    _panel_mutual(axes[0])
    _panel_polarity(axes[1])
    _panel_tequiv(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.27", "mutual-dots-tequivalent", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_build(output_dir)]
