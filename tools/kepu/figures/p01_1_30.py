"""1.30 双口网络：端口变量与 Z 参数矩阵。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.30"]


def _arrow(ax, start, end, color, lw=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=13))


def _panel_box(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）把内部电路看成黑盒", fontsize=11, pad=8)

    ax.add_patch(FancyBboxPatch((3.2, 1.8), 3.6, 4.2, boxstyle="round,pad=0.1",
                                fc="#eef4fb", ec=PRIMARY, lw=1.8))
    ax.text(5.0, 4.0, "双口\n网络", ha="center", va="center", fontsize=12,
            color=PRIMARY, linespacing=1.4)

    _arrow(ax, (1.2, 5.4), (3.2, 5.4), SECONDARY)
    _arrow(ax, (1.2, 2.4), (3.2, 2.4), ACCENT)
    _arrow(ax, (6.8, 5.4), (8.8, 5.4), SECONDARY)
    _arrow(ax, (8.8, 2.4), (6.8, 2.4), ACCENT)

    ax.text(1.15, 5.7, "$\\dot U_1$", fontsize=11, color=SECONDARY)
    ax.text(1.15, 1.95, "$\\dot I_1$", fontsize=11, color=ACCENT)
    ax.text(8.55, 5.7, "$\\dot U_2$", fontsize=11, color=SECONDARY)
    ax.text(8.55, 1.95, "$\\dot I_2$", fontsize=11, color=ACCENT)
    ax.text(1.1, 3.9, "端口 1", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(8.25, 3.9, "端口 2", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.0, 0.8, "四个端口变量，只需选两个作自变量", ha="center",
            fontsize=9, color=OKABE_ITO["grey"])


def _panel_matrix(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）Z 参数：开路测量的四个阻抗", fontsize=11, pad=8)

    ax.text(1.4, 5.6, "$\\dot U_1$", fontsize=12, color=SECONDARY, ha="center")
    ax.text(1.4, 4.0, "$\\dot U_2$", fontsize=12, color=SECONDARY, ha="center")
    ax.text(2.05, 4.8, "$=$", fontsize=14, ha="center")

    ax.add_patch(FancyBboxPatch((2.7, 3.1), 3.3, 3.3, boxstyle="round,pad=0.08",
                                fc="white", ec=PRIMARY, lw=1.6))
    ax.plot([4.35, 4.35], [3.1, 6.4], color=PRIMARY, lw=1.0)
    ax.plot([2.7, 6.0], [4.75, 4.75], color=PRIMARY, lw=1.0)
    cells = [("$Z_{11}$", 3.5, 5.55), ("$Z_{12}$", 5.2, 5.55),
             ("$Z_{21}$", 3.5, 3.9), ("$Z_{22}$", 5.2, 3.9)]
    for text, x, y in cells:
        ax.text(x, y, text, ha="center", va="center", fontsize=12, color=PRIMARY)

    ax.text(6.55, 5.6, "$\\dot I_1$", fontsize=12, color=ACCENT)
    ax.text(6.55, 4.0, "$\\dot I_2$", fontsize=12, color=ACCENT)

    ax.text(1.2, 2.15, "$Z_{11}=\\dot U_1/\\dot I_1\\,|_{\\dot I_2=0}$", fontsize=9)
    ax.text(1.2, 1.55, "$Z_{21}=\\dot U_2/\\dot I_1\\,|_{\\dot I_2=0}$", fontsize=9)
    ax.text(5.35, 2.15, "$Z_{12}=\\dot U_1/\\dot I_2\\,|_{\\dot I_1=0}$", fontsize=9)
    ax.text(5.35, 1.55, "$Z_{22}=\\dot U_2/\\dot I_2\\,|_{\\dot I_1=0}$", fontsize=9)
    ax.text(1.2, 0.65, "每个元素都靠“让一个口开路”单独测出", fontsize=9,
            color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.6))
    _panel_box(axes[0])
    _panel_matrix(axes[1])
    fig.tight_layout()
    return save_svg(fig, "1.30", "two-port-matrix", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_build(output_dir)]
