"""1.23 电路定理：叠加、戴维南与诺顿等效。"""

from pathlib import Path

from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.23"]


def _panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")


def _box(ax, x, y, w, h, text, color=PRIMARY):
    ax.add_patch(
        Rectangle((x, y), w, h, fill=False, edgecolor=color, lw=1.6, ls="--")
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=10, color=color)


def _vsource(ax, x, y, label, color=SECONDARY):
    ax.add_patch(Circle((x, y), 0.42, fill=False, edgecolor=color, lw=1.8))
    ax.text(x, y + 0.16, "+", ha="center", va="center", fontsize=10, color=color)
    ax.text(x, y - 0.16, "-", ha="center", va="center", fontsize=10, color=color)
    ax.text(x - 0.55, y, label, ha="right", va="center", fontsize=10, color=color)


def _isource(ax, x, y, label, color=ACCENT):
    ax.add_patch(Circle((x, y), 0.42, fill=False, edgecolor=color, lw=1.8))
    ax.annotate("", xy=(x, y + 0.28), xytext=(x, y - 0.28),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8))
    ax.text(x - 0.55, y, label, ha="right", va="center", fontsize=10, color=color)


def _res(ax, x, y, label, color=PRIMARY, vertical=True, dy=0.48):
    if vertical:
        ax.add_patch(Rectangle((x - 0.22, y - 0.55), 0.44, 1.1,
                               facecolor="white", edgecolor=color, lw=1.8))
        ax.text(x + 0.38, y, label, ha="left", va="center", fontsize=10, color=color)
    else:
        ax.add_patch(Rectangle((x - 0.55, y - 0.22), 1.1, 0.44,
                               facecolor="white", edgecolor=color, lw=1.8))
        ax.text(x, y + dy, label, ha="center", va="bottom", fontsize=10, color=color)


def _arrow(ax, xy, xytext, color=OKABE_ITO["grey"], style="-|>", lw=1.3, ls="-"):
    ax.add_patch(FancyArrowPatch(xytext, xy, arrowstyle=style, color=color,
                                 lw=lw, linestyle=ls, mutation_scale=12))


def _panel_superposition(ax):
    _panel(ax)
    ax.set_title("（a）叠加：各源单独作用再相加", fontsize=11, pad=8)

    _box(ax, 4.0, 3.1, 2.4, 1.9, "线性\n网络")
    _vsource(ax, 1.1, 4.65, "$u_{s1}$")
    ax.plot([1.52, 4.0], [4.65, 4.65], color="black", lw=1.3)
    _arrow(ax, (7.3, 4.65), (6.4, 4.65), color=PRIMARY)
    ax.text(7.45, 4.65, "$u_1$", color=PRIMARY, fontsize=10, va="center")

    _isource(ax, 1.1, 3.55, "$i_{s2}$")
    ax.plot([1.52, 4.0], [3.55, 3.55], color="black", lw=1.3)
    _arrow(ax, (7.3, 3.55), (6.4, 3.55), color=ACCENT)
    ax.text(7.45, 3.55, "$u_2$", color=ACCENT, fontsize=10, va="center")

    ax.text(5.2, 1.6, "$u=u_1+u_2$", ha="center", fontsize=11, color=SECONDARY)
    ax.text(5.2, 0.9, "其余独立源置零；受控源保留", ha="center",
            fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_thevenin(ax):
    _panel(ax)
    ax.set_title("（b）戴维南：电压源串联电阻", fontsize=11, pad=8)

    _box(ax, 0.4, 3.0, 3.4, 2.4, "含源\n一端口")
    ax.plot([3.8, 4.6], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([3.8, 4.6], [3.5, 3.5], color="black", lw=1.3)
    _arrow(ax, (5.5, 4.2), (4.7, 4.2), lw=1.5)

    ax.plot([5.6, 6.1], [4.2, 4.2], color="black", lw=1.3)
    _vsource(ax, 6.5, 4.2, "")
    ax.text(6.5, 4.85, "$u_{oc}$", ha="center", fontsize=10, color=SECONDARY)
    ax.plot([6.92, 7.3], [4.2, 4.2], color="black", lw=1.3)
    _res(ax, 7.7, 4.2, "$R_{eq}$", vertical=False, dy=-0.75)
    ax.plot([8.25, 8.9], [4.2, 4.2], color="black", lw=1.3)

    ax.plot([8.9, 8.9], [3.4, 5.0], color="black", lw=1.3)
    ax.plot([8.9, 9.3], [5.0, 5.0], color="black", lw=1.3)
    ax.plot([8.9, 9.3], [3.4, 3.4], color="black", lw=1.3)
    ax.text(9.4, 5.0, "a", fontsize=11, va="center")
    ax.text(9.4, 3.4, "b", fontsize=11, va="center")


def _panel_norton(ax):
    _panel(ax)
    ax.set_title("（c）诺顿：电流源并联电阻", fontsize=11, pad=8)

    _box(ax, 0.4, 3.0, 3.4, 2.4, "含源\n一端口")
    ax.plot([3.8, 4.6], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([3.8, 4.6], [3.5, 3.5], color="black", lw=1.3)
    _arrow(ax, (5.5, 4.2), (4.7, 4.2), lw=1.5)

    ax.plot([5.6, 6.0], [4.2, 4.2], color="black", lw=1.3)
    ax.plot([6.0, 6.0], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 7.5], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([8.9, 8.9], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 8.9], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 8.9], [3.5, 3.5], color="black", lw=1.3)

    _isource(ax, 6.0, 4.2, "")
    ax.text(5.55, 4.68, "$i_{sc}$", ha="right", va="center", fontsize=10, color=ACCENT)
    _res(ax, 7.5, 4.2, "$R_{eq}$", vertical=True)
    ax.text(8.9, 5.05, "a", fontsize=11, ha="center")
    ax.text(8.9, 3.15, "b", fontsize=11, ha="center")


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.4))
    _panel_superposition(axes[0])
    _panel_thevenin(axes[1])
    _panel_norton(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.23", "thevenin-norton-overlay", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_build(output_dir)]
