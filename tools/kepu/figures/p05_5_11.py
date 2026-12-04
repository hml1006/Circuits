"""5.11 DSP 硬件结构：哈佛结构 MAC 通路与四级流水线时序。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.11"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fontsize=9.5):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.3,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize)


def _arrow(ax, start, end, color=OKABE_ITO["grey"], style="-|>",
           lw=1.2, rad=0.0, ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle=style,
            mutation_scale=10,
            color=color,
            linewidth=lw,
            linestyle=ls,
            connectionstyle=f"arc3,rad={rad}",
        )
    )


def _mac_harvard(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.0, 6.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.15, 1.0], hspace=0.32)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.7, 4.9)
    ax.axis("off")

    _box(ax, 0.2, 3.5, 1.8, 0.78, "指令存储器")
    _box(ax, 2.6, 3.5, 1.5, 0.78, "控制器")
    _box(ax, 0.2, 2.0, 1.8, 0.78, "数据存储器")
    _box(ax, 2.6, 2.0, 1.5, 0.78, "寄存器堆")
    _box(ax, 4.9, 2.45, 1.4, 0.78, "乘法器", fc="#FBE3D6",
         ec=SECONDARY)
    _box(ax, 6.8, 2.45, 1.5, 0.78, "累加器", fc="#FBE3D6",
         ec=SECONDARY)
    _box(ax, 8.8, 2.45, 1.1, 0.78, "输出", fc="#E3F2E8", ec=ACCENT)

    _arrow(ax, (2.0, 3.89), (2.6, 3.89))
    ax.text(2.3, 4.38, "指令总线", ha="center", fontsize=8.0,
            color=OKABE_ITO["grey"])
    _arrow(ax, (2.0, 2.39), (2.6, 2.39))
    ax.text(2.3, 1.84, "数据总线", ha="center", fontsize=8.0,
            color=OKABE_ITO["grey"])

    _arrow(ax, (4.1, 2.55), (4.9, 2.75))
    _arrow(ax, (4.1, 2.2), (4.9, 2.55))
    ax.text(4.45, 2.22, "$A/B$", fontsize=9, color=SECONDARY)

    _arrow(ax, (6.3, 2.84), (6.8, 2.84))
    _arrow(ax, (8.3, 2.84), (8.8, 2.84))
    _arrow(ax, (7.55, 2.45), (7.55, 1.85), color=SECONDARY, rad=0.0)
    ax.text(7.62, 1.95, "ACC += A×B", fontsize=8.5, color=SECONDARY)

    _arrow(ax, (3.35, 3.5), (3.35, 2.78), color=PRIMARY, lw=1.0, ls="--")
    ax.text(3.42, 3.05, "控制", fontsize=8.5, color=PRIMARY)

    ax.plot([0.1, 9.9], [3.25, 3.25], color=OKABE_ITO["grey"],
            linewidth=0.8, linestyle=":")
    ax.text(5.05, 4.62, "哈佛结构：指令与数据各走各的总线，MAC 就地累加",
            ha="center", fontsize=12)
    ax.text(0.25, 1.62, "系数 / 样本由双数据总线同拍送入乘法器",
            fontsize=8.8, color=OKABE_ITO["grey"])

    ax2 = fig.add_subplot(gs[1])
    ax2.set_xlim(0.4, 7.8)
    ax2.set_ylim(-0.4, 4.4)
    stages = ["IF", "ID/R", "MAC", "WB"]
    colors = ["#DCEEF8", "#E3F2E8", "#FBE3D6", "#F3E6F2"]
    for i in range(4):
        for j, stage in enumerate(stages):
            x = i + j + 0.08
            y = 3.2 - i * 0.85
            ax2.add_patch(
                Rectangle((x, y), 0.84, 0.62, facecolor=colors[j],
                          edgecolor=OKABE_ITO["grey"], linewidth=0.9)
            )
            ax2.text(x + 0.42, y + 0.31, stage, ha="center", va="center",
                     fontsize=8.5)
        ax2.text(0.42, 3.2 - i * 0.85 + 0.31, f"I{i + 1}", ha="right",
                 va="center", fontsize=9.5)
    ax2.axvline(4.5, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax2.text(4.56, 3.95, "第 4 拍：4 条指令各占一段", fontsize=9,
             color=SECONDARY)
    ax2.set_xticks([1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5])
    ax2.set_xticklabels(["1", "2", "3", "4", "5", "6", "7"])
    ax2.set_xlabel("时钟周期")
    ax2.set_yticks([])
    ax2.set_title("流水线：填满后每个时钟仍完成一条指令", fontsize=11)
    for spine in ax2.spines.values():
        spine.set_visible(False)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.6)

    return save_svg(fig, "5.11", "mac-harvard-pipeline", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_mac_harvard(output_dir)]
