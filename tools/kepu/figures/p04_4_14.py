"""4.14 版图设计：CMOS 剖面层次与共质心匹配。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.14"]


def _rect(ax, x, y, w, h, fc, ec, lw=1.0, ls="-"):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=lw, linestyle=ls))


def _cross_section(ax):
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("CMOS 反相器剖面：从衬底到 M1 的层次", fontsize=10)

    _rect(ax, 0.3, 0.5, 9.6, 1.5, "#F2F2F2", "#888888")
    _rect(ax, 5.4, 1.5, 4.4, 1.0, "#FFF3C4", "#C9A227")
    ax.text(7.6, 1.85, "N 阱", ha="center", va="center", fontsize=8.5)
    ax.text(2.2, 0.9, "P 衬底", ha="center", va="center", fontsize=8.5)

    # 有源区（源/漏）
    for x in (1.2, 3.3, 6.0, 8.1):
        _rect(ax, x, 1.95, 1.0, 0.32, "#CDEBDD", ACCENT)
    ax.text(1.7, 2.11, "N+", ha="center", va="center", fontsize=7.5)
    ax.text(3.8, 2.11, "N+", ha="center", va="center", fontsize=7.5)
    ax.text(6.5, 2.11, "P+", ha="center", va="center", fontsize=7.5)
    ax.text(8.6, 2.11, "P+", ha="center", va="center", fontsize=7.5)

    # 栅氧与多晶硅栅
    for x in (2.35, 7.15):
        _rect(ax, x, 1.95, 0.85, 0.06, "#E8D5F2", "#7B4F9D")
        _rect(ax, x, 2.01, 0.85, 0.72, "#F6D5D5", SECONDARY)
    ax.text(2.78, 2.37, "POLY", ha="center", va="center", fontsize=7.5)
    ax.text(7.58, 2.37, "POLY", ha="center", va="center", fontsize=7.5)

    # 接触孔
    for x in (1.6, 3.7, 6.4, 8.5):
        _rect(ax, x, 2.27, 0.22, 0.6, "#333333", "#333333")
    ax.text(0.35, 2.55, "CONT\n接触孔", ha="left", va="center", fontsize=7)

    # M1（每段只压在接触孔上，避免把源漏短接）
    for x in (1.25, 3.42, 6.05, 8.22):
        _rect(ax, x, 2.95, 0.8, 0.22, "#D6E4F5", PRIMARY)
    ax.text(1.65, 3.3, "M1", ha="center", va="center", fontsize=8)

    # 栅长与 M1 间距标注
    ax.annotate("", xy=(2.35, 3.85), xytext=(3.2, 3.85),
                arrowprops=dict(arrowstyle="<->", color="#444444", lw=1.0))
    ax.text(2.78, 4.02, "L（栅长）", ha="center", fontsize=8)
    ax.annotate("", xy=(4.25, 3.45), xytext=(6.02, 3.45),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["orange"], lw=1.0))
    ax.text(5.14, 3.62, "M1 最小间距", ha="center", fontsize=8,
            color=OKABE_ITO["orange"])

    ax.text(0.3, 4.85, "同一剖面里同时检查：宽度、间距、包围、延伸",
            ha="left", fontsize=8.5)


def _matching(ax):
    from matplotlib.patches import Rectangle

    ax.set_xlim(0, 6.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("共质心 ABBA：把梯度做成对称差", fontsize=10)

    ax.add_patch(Rectangle((0.55, 0.55), 5.0, 5.0, facecolor="#F4F4F4",
                           edgecolor="#999999", linewidth=1.0, linestyle="--"))
    ax.text(0.65, 5.72, "Dummy 环", fontsize=7.5, color="#666666")

    pattern = [
        ["A", "B", "B", "A"],
        ["B", "A", "A", "B"],
        ["B", "A", "A", "B"],
        ["A", "B", "B", "A"],
    ]
    size = 1.0
    x0, y0 = 1.0, 1.0
    colors = {"A": ("#D6E4F5", PRIMARY), "B": ("#FDE7D3", OKABE_ITO["orange"])}
    for row in range(4):
        for col in range(4):
            label = pattern[row][col]
            fc, ec = colors[label]
            ax.add_patch(Rectangle((x0 + col * size, y0 + (3 - row) * size),
                                   size, size, facecolor=fc, edgecolor=ec,
                                   linewidth=1.1))
            ax.text(x0 + col * size + size / 2, y0 + (3 - row) * size + size / 2,
                    label, ha="center", va="center", fontsize=9)

    ax.plot([3.0], [3.0], marker="+", markersize=12, color=SECONDARY, markeredgewidth=1.6)
    ax.text(3.0, 0.15, "A、B 质心重合于芯片中心，线性梯度相互抵消",
            ha="center", fontsize=7.8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 5.6))
    _cross_section(left)
    _matching(right)
    return [save_svg(fig, "4.14", "layout-cross-section", output_dir)]
