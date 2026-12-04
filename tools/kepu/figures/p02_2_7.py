"""2.7 负反馈放大：闭环框图与四种反馈组态。"""

from pathlib import Path

from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.7"]


def _box(ax, xy, wh, text, color):
    ax.add_patch(
        FancyBboxPatch(
            xy,
            wh[0],
            wh[1],
            boxstyle="round,pad=0.06",
            facecolor="#eef4fb",
            edgecolor=color,
            linewidth=1.3,
        )
    )
    ax.text(xy[0] + wh[0] / 2, xy[1] + wh[1] / 2, text, ha="center", va="center", fontsize=10)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.3):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(arrowstyle="->", color=color, linewidth=lw, shrinkA=0, shrinkB=0),
    )


def _block_diagram(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Circle((2.2, 3.2), 0.34, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.3))
    ax.text(2.05, 3.42, "$+$", fontsize=12, ha="center", va="center")
    ax.text(2.05, 2.93, "$-$", fontsize=12, ha="center", va="center")

    _box(ax, (4.0, 2.6), (2.0, 1.2), "基本放大电路\n$A$", PRIMARY)
    _box(ax, (4.0, 0.9), (2.0, 0.95), "反馈网络\n$F$", SECONDARY)

    _arrow(ax, (0.3, 3.2), (1.86, 3.2))
    ax.text(1.0, 3.4, "$X_i$", fontsize=11, color=OKABE_ITO["black"])
    _arrow(ax, (2.54, 3.2), (4.0, 3.2))
    ax.text(3.28, 3.42, "$X_i-X_f$", fontsize=9.5, ha="center")
    _arrow(ax, (6.0, 3.2), (9.2, 3.2))
    ax.text(8.6, 3.4, "$X_o$", fontsize=11)

    ax.plot([8.0, 8.0], [3.2, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax, (8.0, 1.38), (6.0, 1.38), color=SECONDARY)
    ax.plot([4.0, 1.55], [1.38, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax, (1.55, 1.38), (1.55, 2.9), color=SECONDARY)
    ax.text(3.0, 1.55, "$X_f$", fontsize=11, color=SECONDARY)

    ax.set_title("(a) 负反馈闭环：用误差 $X_i-X_f$ 驱动放大", fontsize=10.5)


def _mini(ax, title, sampling, comparison, effect):
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 2)
    ax.axis("off")
    color = ACCENT if sampling == "电压" else SECONDARY

    ax.text(1.5, 1.88, title, ha="center", va="center", fontsize=9, color=OKABE_ITO["blue"])

    _arrow(ax, (0.08, 1.25), (0.5, 1.25), lw=1.1)
    if comparison == "串联":
        ax.add_patch(Circle((0.62, 1.25), 0.12, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.0))
        ax.text(0.54, 1.36, "$+$", fontsize=7, ha="center")
        ax.text(0.54, 1.1, "$-$", fontsize=7, ha="center")
    else:
        ax.plot([0.62], [1.25], "o", color=OKABE_ITO["black"], markersize=4.5)

    _arrow(ax, (0.76, 1.25), (1.1, 1.25), lw=1.1)
    _box(ax, (1.1, 0.98), (0.85, 0.54), "$A$", PRIMARY)
    _arrow(ax, (1.95, 1.25), (2.9, 1.25), lw=1.1)

    if sampling == "电压":
        ax.plot([2.3, 2.3], [1.25, 0.58], color=color, linewidth=1.1)
        ax.plot([2.3], [1.25], "o", color=color, markersize=4)
    else:
        ax.add_patch(Rectangle((2.18, 1.15), 0.26, 0.2, fill=False, edgecolor=color, linewidth=1.0))
        ax.plot([2.62, 2.62], [1.25, 0.58], color=color, linewidth=1.1)
        ax.plot([2.62], [1.25], "o", color=color, markersize=4)

    ax.add_patch(
        Rectangle((1.15, 0.36), 0.75, 0.26, fill=False, edgecolor=SECONDARY, linewidth=1.1)
    )
    ax.text(1.525, 0.49, "$F$", ha="center", va="center", fontsize=9)
    ax.plot([2.3 if sampling == "电压" else 2.62, 1.9], [0.58, 0.58], color=color, linewidth=1.1)
    ax.plot([1.15, 0.62], [0.49, 0.49], color=color, linewidth=1.1)
    ax.plot([0.62, 0.62], [0.49, 1.13], color=color, linewidth=1.1)

    ax.text(1.5, 0.08, effect, ha="center", va="center", fontsize=7.5, color=OKABE_ITO["black"])


def _configurations(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.2, 4.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.08)

    _block_diagram(fig.add_subplot(gs[0, 0]))

    inner = gs[0, 1].subgridspec(2, 2, wspace=0.04, hspace=0.12)
    panels = [
        ("电压串联", "电压", "串联", "稳定 $v_o$；$R_i\\uparrow$，$R_o\\downarrow$"),
        ("电压并联", "电压", "并联", "稳定 $v_o$；$R_i\\downarrow$，$R_o\\downarrow$"),
        ("电流串联", "电流", "串联", "稳定 $i_o$；$R_i\\uparrow$，$R_o\\uparrow$"),
        ("电流并联", "电流", "并联", "稳定 $i_o$；$R_i\\downarrow$，$R_o\\uparrow$"),
    ]
    for idx, (name, sampling, comparison, effect) in enumerate(panels):
        ax = fig.add_subplot(inner[idx // 2, idx % 2])
        _mini(ax, name, sampling, comparison, effect)

    fig.suptitle("四种负反馈组态：取样决定稳定谁，比较决定输入电阻怎么变", fontsize=11, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return save_svg(fig, "2.7", "feedback-loop-configs", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_configurations(output_dir)]
