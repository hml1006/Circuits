"""1.15 电感：自感、互感与磁场储能。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.15"]


def _coil(ax, x0, y0, turns=5, pitch=0.3, radius=0.16, color=PRIMARY, vertical=False):
    from matplotlib.patches import Arc

    ax.plot([x0, x0 + turns * pitch], [y0, y0], color=color, lw=1.2)
    for i in range(turns):
        if vertical:
            center = (x0, y0 + i * pitch + radius)
            arc = Arc(center, 2 * radius, 2 * radius, theta1=-90, theta2=90)
        else:
            center = (x0 + i * pitch + radius, y0)
            arc = Arc(center, 2 * radius, 2 * radius, theta1=0, theta2=180)
        ax.add_patch(arc)
        arc.set_color(color)
        arc.set_linewidth(1.8)


def _self_mutual_energy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.6, 3.9))

    # 左：自感——电流变化时，感应电动势总与变化趋势相反。
    _coil(ax1, 0.25, 1.0, turns=5)
    ax1.add_patch(
        FancyArrowPatch((0.35, 1.82), (1.25, 1.82), arrowstyle="->", color=ACCENT,
                        lw=2.0, mutation_scale=13)
    )
    ax1.text(0.8, 1.95, "电流 $i$ 增大", color=ACCENT, ha="center", fontsize=10)
    ax1.add_patch(
        FancyArrowPatch((1.45, 0.62), (0.55, 0.62), arrowstyle="->", color=SECONDARY,
                        lw=2.0, mutation_scale=13)
    )
    ax1.text(1.0, 0.38, "$e_L$ 阻碍电流增大", color=SECONDARY, ha="center", fontsize=10)
    ax1.text(0.9, 2.55, "$e_L = -L\\,\\mathrm{d}i/\\mathrm{d}t$", ha="center", fontsize=13,
             color=PRIMARY)
    ax1.set_xlim(-0.15, 2.1)
    ax1.set_ylim(0.0, 2.85)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("自感：电磁惯性，阻碍电流变化")

    # 中：互感——一个线圈的磁通穿过另一个线圈。
    _coil(ax2, 0.35, 0.35, turns=5, pitch=0.32, vertical=True)
    _coil(ax2, 1.45, 0.35, turns=5, pitch=0.32, vertical=True, color=SECONDARY)
    for y in (0.75, 1.25, 1.75):
        ax2.add_patch(
            FancyArrowPatch((0.62, y), (1.25, y), arrowstyle="->", color=ACCENT,
                            lw=1.3, mutation_scale=10)
        )
    ax2.plot([0.35], [2.1], "o", color=PRIMARY, ms=6)
    ax2.plot([1.45], [2.1], "o", color=SECONDARY, ms=6)
    ax2.text(0.3, 2.2, "同名端", fontsize=9, ha="left", color=OKABE_ITO["black"])
    ax2.text(0.9, 0.05, "磁通 $\\Phi_{21}$", color=ACCENT, ha="center", fontsize=10)
    ax2.text(0.95, 2.55, "$M = k\\sqrt{L_1L_2}$", ha="center", fontsize=13, color=PRIMARY)
    ax2.set_xlim(-0.1, 2.0)
    ax2.set_ylim(-0.1, 2.85)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("互感：变化的磁通“隔空传话”")

    # 右：储能与电流的平方成正比。
    current = np.linspace(0.0, 2.0, 300)
    energy = 0.5 * current ** 2
    ax3.plot(current, energy, color=PRIMARY, lw=2.0)
    ax3.plot([1.0, 2.0], [0.5, 2.0], "o", color=SECONDARY)
    ax3.annotate("$I_0$：$\\frac{1}{2}LI_0^2$", xy=(1.0, 0.5), xytext=(1.05, 0.15),
                 fontsize=9, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.annotate("$2I_0$：能量变 4 倍", xy=(2.0, 2.0), xytext=(0.85, 1.55),
                 fontsize=9, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.set_xlim(0, 2.15)
    ax3.set_ylim(0, 2.2)
    ax3.set_xlabel("电流 $I$")
    ax3.set_ylabel("磁场能 $W$")
    ax3.set_title("储能：$W = \\frac{1}{2}LI^2$")
    ax3.grid(True, linestyle="--")

    fig.suptitle("电感三件事：自感抗变化、互感传磁通、储能看电流平方")
    fig.tight_layout()
    return save_svg(fig, "1.15", "inductor-self-mutual", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_self_mutual_energy(output_dir)]
