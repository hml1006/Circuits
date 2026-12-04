"""4.1 半导体工艺基础：光刻四步与 N 阱 CMOS 剖面。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.1"]

SUB = "#d9d9d9"
SUB_EDGE = "#555555"
RESIST = "#E69F00"
RESIST_EXPOSED = "#F6D08A"
MASK = "#4d4d4d"
NWELL = "#cfe3f5"
PWELL = "#f4d7d2"
NPLUS = "#9fd8c2"
PPLUS = "#f2b6c8"
POLY = "#b07aa1"
OXIDE = "#f0c808"
STI = "#bdbdbd"


def _litho_step(ax, step):
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.7, 6.8)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.4, 0.4, 9.2, 2.8, SUB, SUB_EDGE))
    windows = ((2.0, 3.6), (6.2, 7.8))

    if step == 1:
        ax.add_patch(_rect(0.4, 3.2, 9.2, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        ax.text(5, 4.9, "① 涂胶", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "旋涂感光胶", ha="center", va="bottom", fontsize=7)
        ax.text(8.0, 3.55, "光刻胶", ha="left", va="center", fontsize=7)
        return

    if step == 2:
        ax.add_patch(_rect(0.4, 3.2, 9.2, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        for x0, x1 in windows:
            ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST_EXPOSED, SUB_EDGE))
        ax.add_patch(_rect(0.4, 5.4, 9.2, 0.55, MASK, "#222222"))
        for x0, x1 in windows:
            ax.add_patch(_rect(x0, 5.4, x1 - x0, 0.55, "white", "white"))
        for x in (2.8, 7.0):
            ax.annotate("", xy=(x, 4.7), xytext=(x, 6.25),
                        arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.2))
        ax.text(5, 6.25, "② 曝光", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "掩模挡光", ha="center", va="bottom", fontsize=7)
        return

    if step == 3:
        for x0, x1 in ((0.4, 2.0), (3.6, 6.2), (7.8, 9.6)):
            ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        ax.text(5, 4.9, "③ 显影", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "洗掉曝光的胶", ha="center", va="bottom", fontsize=7)
        return

    for x0, x1 in windows:
        ax.add_patch(_rect(x0, 1.3, x1 - x0, 1.9, "white", "white"))
        ax.add_patch(_rect(x0, 1.3, x1 - x0, 0.08, SUB_EDGE, SUB_EDGE))
    for x0, x1 in ((0.4, 2.0), (3.6, 6.2), (7.8, 9.6)):
        ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST, SUB_EDGE, alpha=0.85))
    ax.text(5, 4.9, "④ 刻蚀", ha="center", va="bottom", fontsize=9)
    ax.text(5, -0.18, "图形进入衬底", ha="center", va="bottom", fontsize=7)


def _cmos(ax):
    ax.set_xlim(-0.3, 10.3)
    ax.set_ylim(-1.1, 4.2)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.2, 0.3, 9.6, 2.5, SUB, SUB_EDGE))
    ax.add_patch(_rect(5.6, 1.3, 4.0, 1.5, NWELL, "#7aa6c2"))

    # STI
    ax.add_patch(_rect(4.6, 2.35, 0.7, 0.45, STI, SUB_EDGE))
    ax.add_patch(_rect(0.2, 2.35, 0.2, 0.45, STI, SUB_EDGE))
    ax.add_patch(_rect(9.6, 2.35, 0.2, 0.45, STI, SUB_EDGE))

    # NMOS 源漏
    ax.add_patch(_rect(1.2, 2.35, 1.0, 0.45, NPLUS, "#3f7f63"))
    ax.add_patch(_rect(2.9, 2.35, 1.0, 0.45, NPLUS, "#3f7f63"))
    # PMOS 源漏
    ax.add_patch(_rect(6.3, 2.35, 0.9, 0.45, PPLUS, "#a34d6d"))
    ax.add_patch(_rect(7.9, 2.35, 0.9, 0.45, PPLUS, "#a34d6d"))

    # 栅氧与多晶硅栅
    ax.add_patch(_rect(2.2, 2.35, 0.7, 0.08, OXIDE, "#8a6d00"))
    ax.add_patch(_rect(2.2, 2.43, 0.7, 0.65, POLY, "#5b3a5b"))
    ax.add_patch(_rect(7.2, 2.35, 0.7, 0.08, OXIDE, "#8a6d00"))
    ax.add_patch(_rect(7.2, 2.43, 0.7, 0.65, POLY, "#5b3a5b"))

    # 侧墙
    for x in (2.08, 2.9, 7.08, 7.9):
        ax.add_patch(_rect(x, 2.43, 0.12, 0.55, "#d0d0d0", "#777777"))

    # 接触孔
    for x, y in ((1.55, 2.8), (3.25, 2.8), (2.45, 3.08), (6.6, 2.8), (8.25, 2.8), (7.45, 3.08)):
        ax.add_patch(_rect(x - 0.07, y - 0.08, 0.14, 0.5, "#333333", "#111111"))

    ax.text(2.55, 3.62, "G", ha="center", va="bottom", fontsize=10)
    ax.text(1.55, 2.62, "S", ha="center", va="top", fontsize=10)
    ax.text(3.25, 2.62, "D", ha="center", va="top", fontsize=10)
    ax.text(6.6, 2.62, "D", ha="center", va="top", fontsize=10)
    ax.text(8.25, 2.62, "S", ha="center", va="top", fontsize=10)
    ax.text(7.55, 3.62, "G", ha="center", va="bottom", fontsize=10)

    ax.text(3.1, 0.85, "P 衬底", ha="center", fontsize=10)
    ax.text(7.6, 0.85, "N 阱", ha="center", fontsize=10)
    ax.text(4.95, 3.55, "STI", ha="center", fontsize=8)
    ax.text(2.55, 1.35, "NMOS", ha="center", fontsize=10, color="#2f5f4b")
    ax.text(7.55, 1.35, "PMOS", ha="center", fontsize=10, color="#7a3350")
    ax.text(1.7, 2.1, "N+", ha="center", fontsize=8)
    ax.text(3.4, 2.1, "N+", ha="center", fontsize=8)
    ax.text(6.75, 2.1, "P+", ha="center", fontsize=8)
    ax.text(8.35, 2.1, "P+", ha="center", fontsize=8)
    ax.text(5.0, 3.95, "N 阱 CMOS 剖面：栅氧只留栅下，源漏注入落在各自阱内", ha="center", fontsize=10)


def _rect(x, y, w, h, face, edge, alpha=1.0):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=0.8, alpha=alpha)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.2, 7.2))
    gs = GridSpec(2, 4, figure=fig, height_ratios=[1.0, 1.35], hspace=0.18, wspace=0.05)
    for i in range(4):
        ax = fig.add_subplot(gs[0, i])
        _litho_step(ax, i + 1)
    ax_cmos = fig.add_subplot(gs[1, :])
    _cmos(ax_cmos)
    fig.suptitle("从光刻到 CMOS 剖面：图形与掺杂逐层叠加", fontsize=13)

    return [save_svg(fig, "4.1", "cmos-litho-cross-section", output_dir)]
