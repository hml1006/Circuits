"""4.17 先进技术：平面、FinFET、GAA 的栅极控制面对比。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.17"]


def _rect(ax, x, y, w, h, fc, ec, lw=1.0):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw))


def _planar(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("平面 MOSFET：1 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.85, "#F2F2F2", "#888888")
    _rect(ax, 0.5, 1.45, 0.9, 0.45, "#CDEBDD", ACCENT)
    _rect(ax, 2.8, 1.45, 0.9, 0.45, "#CDEBDD", ACCENT)
    _rect(ax, 1.55, 1.45, 1.1, 0.07, "#E8D5F2", "#7B4F9D")
    _rect(ax, 1.55, 1.52, 1.1, 0.7, "#F6D5D5", SECONDARY)
    ax.text(2.1, 1.88, "栅极", ha="center", va="center", fontsize=8)
    ax.text(0.95, 1.25, "源", ha="center", fontsize=7.5)
    ax.text(3.25, 1.25, "漏", ha="center", fontsize=7.5)
    ax.text(2.1, 0.25, "沟道只在硅表面，栅极压住一面", ha="center", fontsize=7.8)
    ax.annotate("", xy=(2.1, 2.6), xytext=(2.1, 2.25),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.0))
    ax.text(2.15, 2.7, "控制弱", fontsize=8, color=SECONDARY)


def _finfet(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("FinFET：3 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.7, "#F2F2F2", "#888888")
    _rect(ax, 1.85, 1.3, 0.5, 1.55, "#CDEBDD", ACCENT)
    _rect(ax, 1.75, 2.85, 0.7, 0.18, "#CDEBDD", ACCENT)
    _rect(ax, 1.38, 1.45, 0.35, 1.35, "#F6D5D5", SECONDARY)
    _rect(ax, 2.47, 1.45, 0.35, 1.35, "#F6D5D5", SECONDARY)
    _rect(ax, 1.38, 2.8, 1.44, 0.22, "#F6D5D5", SECONDARY)
    ax.text(2.1, 3.25, "栅极", ha="center", fontsize=8, color=SECONDARY)
    ax.text(2.1, 1.05, "鳍（沟道）", ha="center", fontsize=7.5)
    ax.text(2.1, 0.2, "栅极包住鳍的顶面与两侧，控制更强", ha="center", fontsize=7.8)


def _gaa(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("GAA：4 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.7, "#F2F2F2", "#888888")
    ax.text(2.1, 1.0, "衬底", ha="center", va="center", fontsize=7.5)
    for y in (1.55, 2.05, 2.55):
        _rect(ax, 1.2, y - 0.1, 1.8, 0.32, "#F6D5D5", SECONDARY)
        _rect(ax, 1.42, y, 1.36, 0.12, "#CDEBDD", ACCENT)
    ax.annotate("", xy=(3.25, 1.55), xytext=(3.25, 2.85),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax.text(3.35, 2.2, "3 层\n纳米片", fontsize=7.5, color=PRIMARY)
    ax.text(2.1, 3.3, "栅极", ha="center", fontsize=8, color=SECONDARY)
    ax.text(2.1, 0.2, "每片沟道四面被栅极包围，短沟道控制最好", ha="center", fontsize=7.8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.9))
    _planar(axes[0])
    _finfet(axes[1])
    _gaa(axes[2])
    return [save_svg(fig, "4.17", "finfet-gaa", output_dir)]
