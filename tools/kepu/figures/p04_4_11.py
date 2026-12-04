"""4.11 物理设计：流程闭环与 H 树时钟分配。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.11"]


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)


def _arrow(ax, x0, y0, x1, y1, color="#444444", rad=0.0):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1,
                        connectionstyle=f"arc3,rad={rad}"),
    )


def _flow(ax):
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    stages = [
        (0.2, "布图规划\n面积 / 宏单元"),
        (2.2, "标准单元布局\n全局 + 合法化"),
        (4.2, "时钟树综合\n降 skew"),
        (6.2, "布线\n全局 + 详细"),
        (8.2, "物理验证\nDRC / LVS"),
    ]
    for x, text in stages:
        _box(ax, x, 2.3, 1.7, 0.95, text)
    for i in range(len(stages) - 1):
        _arrow(ax, stages[i][0] + 1.7, 2.78, stages[i + 1][0], 2.78)

    _arrow(ax, 9.05, 2.25, 6.7, 2.25, SECONDARY, rad=-0.45)
    ax.text(7.6, 0.95, "时序/拥塞不收敛 → 回到布局或 CTS", ha="center",
            fontsize=8.5, color=SECONDARY)
    ax.text(0.2, 3.55, "物理设计主线：每一步都在为时序和布线资源还债",
            ha="left", fontsize=10)


def _h_tree(ax):
    from matplotlib.patches import Circle

    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.0)
    ax.axis("off")

    def line(x0, y0, x1, y1):
        ax.plot([x0, x1], [y0, y1], color=PRIMARY, linewidth=1.6)

    # 时钟源与主干
    ax.add_patch(Circle((5.25, 3.55), 0.18, facecolor=SECONDARY, edgecolor=SECONDARY))
    ax.text(5.25, 3.9, "时钟源 (PLL)", ha="center", fontsize=9)
    line(5.25, 3.37, 5.25, 3.05)

    # 一级：2 个分支
    level1 = (3.1, 7.4)
    line(5.25, 3.05, 3.1, 3.05)
    line(5.25, 3.05, 7.4, 3.05)
    # 二级：4 个分支
    level2 = (2.0, 4.2, 6.3, 8.5)
    for parent, children in zip(level1, ((2.0, 4.2), (6.3, 8.5))):
        line(parent, 3.05, parent, 2.55)
        for child in children:
            line(parent, 2.55, child, 2.55)
    # 叶子：8 个触发器
    leaves = (1.4, 2.6, 3.6, 4.8, 5.9, 7.1, 8.1, 9.3)
    for parent, children in zip(level2, ((1.4, 2.6), (3.6, 4.8), (5.9, 7.1), (8.1, 9.3))):
        line(parent, 2.55, parent, 2.1)
        for leaf in children:
            line(parent, 2.1, leaf, 2.1)
            _box(ax, leaf - 0.32, 1.6, 0.64, 0.42, "FF", "#E8F5EE", ACCENT)

    ax.text(0.2, 0.95, "H 树：分支长度逐级相等，源到各 FF 的路径近似等长，skew 小",
            ha="left", fontsize=8.5)
    ax.annotate("", xy=(9.85, 2.95), xytext=(9.85, 3.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(9.7, 3.25, "latency", ha="right", va="center", fontsize=8,
            color=SECONDARY)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9.2, 7.2))
    _flow(top)
    _h_tree(bottom)
    return [save_svg(fig, "4.11", "pd-flow-cts", output_dir)]
