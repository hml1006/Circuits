"""1.21 电路基本概念与定律：参考方向、KCL 与 KVL。"""

from pathlib import Path

from matplotlib.patches import Circle, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.21"]


def _reference_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(Rectangle((4.2, 2.8), 1.6, 2.4, fill=False, edgecolor=PRIMARY, lw=2.4))
    ax.plot([5.0, 5.0], [7.2, 5.2], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [2.8, 1.4], color="black", lw=1.4)
    ax.annotate("", xy=(5.0, 6.2), xytext=(5.0, 7.0),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
    ax.text(5.25, 6.6, "$i$", color=SECONDARY, fontsize=13)

    ax.annotate("", xy=(7.0, 5.2), xytext=(7.0, 2.8),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8))
    ax.text(6.75, 5.35, "$+$", color=ACCENT, fontsize=14)
    ax.text(6.75, 2.5, "$-$", color=ACCENT, fontsize=14)
    ax.text(7.2, 4.0, "$u$", color=ACCENT, fontsize=13)

    ax.text(5.0, 0.7, "关联参考方向：电流从电压“+”端流入\n$P=ui>0$ 表示吸收功率",
            ha="center", fontsize=10)
    ax.set_title("（a）参考方向与功率符号", fontsize=11, pad=8)


def _kcl_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(Circle((5.0, 4.2), 0.18, facecolor="black"))
    ax.annotate("", xy=(4.85, 4.2), xytext=(1.6, 4.2),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=(5.0, 4.4), xytext=(5.0, 7.0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=(8.4, 4.2), xytext=(5.15, 4.2),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax.text(2.6, 4.55, "$i_1$", color=PRIMARY, fontsize=12)
    ax.text(5.2, 6.2, "$i_2$", color=PRIMARY, fontsize=12)
    ax.text(7.4, 4.55, "$i_3$", color=SECONDARY, fontsize=12)

    ax.text(5.0, 1.6, "$i_1+i_2-i_3=0$\n流入之和 = 流出之和",
            ha="center", fontsize=11)
    ax.set_title("（b）KCL：节点电流代数和为零", fontsize=11, pad=8)


def _kvl_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.plot([2.0, 2.0], [2.0, 6.0], color="black", lw=1.6)
    ax.plot([2.0, 4.0], [6.0, 6.0], color="black", lw=1.6)
    ax.plot([6.0, 8.0], [6.0, 6.0], color="black", lw=1.6)
    ax.plot([8.0, 8.0], [6.0, 2.0], color="black", lw=1.6)
    ax.plot([2.0, 8.0], [2.0, 2.0], color="black", lw=1.6)
    ax.add_patch(Rectangle((4.0, 5.65), 2.0, 0.7, facecolor="white", edgecolor=PRIMARY, lw=2.0))
    ax.add_patch(Rectangle((7.65, 3.6), 0.7, 1.8, facecolor="white", edgecolor=PRIMARY, lw=2.0))
    ax.text(5.0, 6.45, "$R_1$", ha="center", color=PRIMARY, fontsize=10)
    ax.text(8.65, 4.5, "$R_2$", color=PRIMARY, fontsize=10)

    ax.add_patch(Circle((2.0, 4.0), 0.55, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(2.0, 4.45, "$+$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(2.0, 3.55, "$-$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(1.35, 4.0, "$u_S$", ha="right", color=SECONDARY, fontsize=10)

    for xy, xytext in (
        ((5.5, 5.3), (4.6, 5.3)),
        ((7.2, 3.3), (7.2, 4.3)),
        ((4.5, 2.5), (5.4, 2.5)),
        ((2.7, 4.7), (2.7, 3.7)),
    ):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=1.8))
    ax.text(5.0, 4.15, "绕行方向", ha="center", color=OKABE_ITO["orange"], fontsize=9)
    ax.text(5.0, 0.7, "沿同一绕行方向：$\\sum u_k=0$", ha="center", fontsize=11)
    ax.set_title("（c）KVL：回路电压代数和为零", fontsize=11, pad=8)


def _reference_kcl_kvl(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.9))
    _reference_panel(axes[0])
    _kcl_panel(axes[1])
    _kvl_panel(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.21", "reference-kcl-kvl", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_reference_kcl_kvl(output_dir)]
