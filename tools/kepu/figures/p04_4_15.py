"""4.15 可测性设计：扫描链移位/捕获与 ATPG/MISR 闭环。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.15"]


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)


def _arrow(ax, x0, y0, x1, y1, color="#444444", style="-|>", ls="-", rad=0.0):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle=style, color=color, lw=1.1, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}"),
    )


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.9))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    y = 3.0
    _box(ax, 0.2, y - 0.42, 1.35, 0.84, "ATPG\n生成向量", "#FDF2E0", OKABE_ITO["orange"])
    _box(ax, 1.95, y - 0.42, 1.15, 0.84, "SFF 1\nSI / D / Q")
    _box(ax, 3.5, y - 0.42, 1.15, 0.84, "SFF 2\nSI / D / Q")
    _box(ax, 5.05, y - 0.42, 1.15, 0.84, "SFF 3\nSI / D / Q")
    _box(ax, 7.05, y - 0.42, 1.35, 0.84, "MISR\n签名压缩", "#F3E8F2", OKABE_ITO["reddish_purple"])
    _box(ax, 8.95, y - 0.42, 1.55, 0.84, "与金标准\n签名比对", "#E8F5EE", ACCENT)

    for x0, x1, label in (
        (1.55, 1.95, "向量"),
        (3.1, 3.5, "移位"),
        (4.65, 5.05, "移位"),
        (6.2, 7.05, "SO 移出"),
        (8.4, 8.95, "签名"),
    ):
        _arrow(ax, x0, y, x1, y)
        ax.text((x0 + x1) / 2, y + 0.14, label, ha="center", fontsize=7.5)
    ax.text(2.05, y - 0.65, "SI", ha="center", fontsize=7.5)
    ax.text(6.1, y - 0.65, "SE=1：整条链当移位寄存器", ha="center", fontsize=7.8)

    # 捕获通路：Q -> 组合逻辑 -> 下一级 D
    _box(ax, 2.25, 4.25, 1.35, 0.55, "组合逻辑 C1", "#EEEEEE", "#777777")
    _box(ax, 3.8, 4.25, 1.35, 0.55, "组合逻辑 C2", "#EEEEEE", "#777777")
    _arrow(ax, 3.0, y + 0.42, 2.68, 4.25, SECONDARY, ls="--")
    _arrow(ax, 2.95, 4.25, 3.95, y + 0.42, SECONDARY, ls="--")
    _arrow(ax, 4.55, y + 0.42, 4.2, 4.25, SECONDARY, ls="--")
    _arrow(ax, 4.45, 4.25, 5.5, y + 0.42, SECONDARY, ls="--")
    ax.text(3.0, 5.0, "SE=0：D 端捕获组合逻辑响应", ha="center", fontsize=7.8,
            color=SECONDARY)

    # SE 扇出总线，避免连线交叉
    _box(ax, 0.2, 1.15, 1.35, 0.62, "SE\n1 移位 / 0 捕获", "#FFF6CC", OKABE_ITO["orange"])
    ax.plot([1.55, 5.6], [1.46, 1.46], color=OKABE_ITO["orange"], linewidth=1.1,
            linestyle=":")
    for xc in (2.52, 4.07, 5.62):
        ax.plot([xc, xc], [1.46, y - 0.42], color=OKABE_ITO["orange"],
                linewidth=1.0, linestyle=":")
    ax.text(1.6, 1.65, "SE 同时送到每个 SFF", ha="left", fontsize=7.5,
            color=OKABE_ITO["orange"])

    ax.text(0.2, 0.25, "ATPG 向量经 SI 移入；捕获一拍后，响应再沿链移出，压成签名与金标准比对",
            ha="left", fontsize=8.2)
    return [save_svg(fig, "4.15", "scan-atpg", output_dir)]
