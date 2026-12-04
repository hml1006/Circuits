"""1.19 电动机与发电机：安培力、换向器与能量转换。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.19"]


def _force_panel(ax):
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 垂直纸面向里的磁场
    for x in np.arange(0.8, 7.6, 1.2):
        for y in np.arange(1.2, 7.2, 1.2):
            ax.plot([x - 0.12, x + 0.12], [y - 0.12, y + 0.12], color=OKABE_ITO["grey"], lw=1.0)
            ax.plot([x - 0.12, x + 0.12], [y + 0.12, y - 0.12], color=OKABE_ITO["grey"], lw=1.0)

    ax.plot([1.2, 6.6], [4.0, 4.0], color=PRIMARY, lw=4.0, solid_capstyle="round")
    ax.annotate("", xy=(6.0, 4.0), xytext=(3.6, 4.0),
                arrowprops=dict(arrowstyle="-|>", color="white", lw=2.2))
    ax.text(4.8, 4.45, "电流 $I$", ha="center", color=PRIMARY, fontsize=11,
            bbox=dict(facecolor="white", edgecolor="none"))
    ax.add_patch(FancyArrowPatch((4.0, 4.25), (4.0, 6.6), arrowstyle="-|>",
                                 mutation_scale=16, color=SECONDARY, lw=2.6))
    ax.text(4.35, 5.7, "安培力 $F=BIL$", color=SECONDARY, fontsize=11,
            bbox=dict(facecolor="white", edgecolor="none"))
    ax.text(0.6, 0.35, "磁场 $B$ 垂直纸面向里（×）", color=OKABE_ITO["grey"], fontsize=9)
    ax.set_title("通电导体受力：电流、磁场、力两两垂直", fontsize=11, pad=8)


def _commutator_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 定子磁极
    ax.add_patch(Rectangle((0.5, 4.2), 1.3, 3.0, facecolor=SECONDARY, edgecolor="black"))
    ax.add_patch(Rectangle((8.2, 4.2), 1.3, 3.0, facecolor=PRIMARY, edgecolor="black"))
    ax.text(1.15, 5.7, "N", ha="center", va="center", color="white", fontsize=13)
    ax.text(8.85, 5.7, "S", ha="center", va="center", color="white", fontsize=13)

    # 转子线圈
    ax.add_patch(Rectangle((3.2, 4.4), 3.6, 2.6, fill=False, edgecolor=ACCENT, lw=3.0))
    ax.add_patch(Arc((5.0, 5.7), 4.6, 3.6, theta1=25, theta2=155, color=OKABE_ITO["orange"], lw=1.6))
    ax.text(5.0, 7.75, "线圈在磁场中转动", ha="center", color=OKABE_ITO["orange"], fontsize=9)

    # 转轴
    ax.plot([5.0, 5.0], [3.3, 4.4], color="black", lw=2.5)

    # 换向器：两个半环
    ax.add_patch(Arc((5.0, 2.7), 1.9, 1.9, theta1=20, theta2=160, color=OKABE_ITO["orange"], lw=6))
    ax.add_patch(Arc((5.0, 2.7), 1.9, 1.9, theta1=200, theta2=340, color=OKABE_ITO["orange"], lw=6))
    ax.text(7.2, 2.7, "换向器\n（两个半环）", ha="left", va="center",
            color=OKABE_ITO["orange"], fontsize=9)

    # 电刷
    ax.add_patch(Rectangle((3.65, 2.55), 0.42, 0.3, facecolor="black"))
    ax.add_patch(Rectangle((5.93, 2.55), 0.42, 0.3, facecolor="black"))
    ax.text(2.9, 2.95, "电刷", ha="center", color="black", fontsize=9)

    # 外部直流电源
    ax.plot([3.86, 3.86], [1.6, 2.55], color="black", lw=1.6)
    ax.plot([6.14, 6.14], [1.6, 2.55], color="black", lw=1.6)
    ax.plot([3.86, 4.55], [1.6, 1.6], color="black", lw=1.6)
    ax.plot([5.45, 6.14], [1.6, 1.6], color="black", lw=1.6)
    ax.plot([4.55, 4.55], [1.35, 1.85], color="black", lw=2.2)
    ax.plot([5.45, 5.45], [1.5, 1.7], color="black", lw=3.4)
    ax.text(5.0, 1.05, "直流电源", ha="center", fontsize=9)
    ax.text(5.0, 0.55, "每过一次中性面，电流反向，力矩方向不变",
            ha="center", color=ACCENT, fontsize=9)
    ax.set_title("换向器：让线圈电流周期反向", fontsize=11, pad=8)


def _lorentz_commutator(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.6))
    _force_panel(ax1)
    _commutator_panel(ax2)
    fig.tight_layout()
    return save_svg(fig, "1.19", "lorentz-commutator", output_dir)


def _energy_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, w, h, text, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=color, lw=2.0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=11, color=color)

    box(0.4, 3.7, 3.2, 1.2, "电源输入\n$P_{in}=UI_a$", PRIMARY)
    box(6.3, 3.7, 3.2, 1.2, "机械输出\n$P_{em}=E_bI_a$", ACCENT)
    box(0.7, 1.1, 3.0, 1.0, "电枢铜损 $I_a^2R_a$", SECONDARY)

    ax.add_patch(FancyArrowPatch((3.7, 4.3), (6.2, 4.3), arrowstyle="-|>",
                                 mutation_scale=18, color=ACCENT, lw=2.4))
    ax.add_patch(FancyArrowPatch((2.2, 3.6), (2.2, 2.2), arrowstyle="-|>",
                                 mutation_scale=16, color=SECONDARY, lw=2.0))
    ax.text(2.4, 2.9, "发热", color=SECONDARY, fontsize=10)
    ax.text(5.0, 0.35, "$U=E_b+I_aR_a$：反电动势越大，同样的电压下电流越小",
            ha="center", fontsize=10, color=OKABE_ITO["black"])
    ax.set_title("电动机的能量去向：电功率拆成机械功率与铜损", fontsize=12, pad=6)
    fig.tight_layout()
    return save_svg(fig, "1.19", "motor-energy", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_lorentz_commutator(output_dir), _energy_flow(output_dir)]
