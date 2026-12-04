"""1.22 电阻电路的一般分析方法：节点法、网孔法与受控源。"""

from pathlib import Path

from matplotlib.patches import Circle, Polygon, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.22"]


def _res_v(ax, x, y0, y1, label, color=PRIMARY, side="right"):
    ax.plot([x, x], [y0, (y0 + y1) / 2 - 0.6], color="black", lw=1.4)
    ax.plot([x, x], [(y0 + y1) / 2 + 0.6, y1], color="black", lw=1.4)
    ax.add_patch(Rectangle((x - 0.28, (y0 + y1) / 2 - 0.6), 0.56, 1.2,
                           facecolor="white", edgecolor=color, lw=2.0))
    dx = 0.42 if side == "right" else -0.42
    ax.text(x + dx, (y0 + y1) / 2, label, ha="left" if side == "right" else "right",
            va="center", color=color, fontsize=10)


def _res_h(ax, x0, x1, y, label, color=PRIMARY):
    ax.plot([x0, (x0 + x1) / 2 - 0.6], [y, y], color="black", lw=1.4)
    ax.plot([(x0 + x1) / 2 + 0.6, x1], [y, y], color="black", lw=1.4)
    ax.add_patch(Rectangle(((x0 + x1) / 2 - 0.6, y - 0.28), 1.2, 0.56,
                           facecolor="white", edgecolor=color, lw=2.0))
    ax.text((x0 + x1) / 2, y + 0.45, label, ha="center", color=color, fontsize=10)


def _source(ax, x, y, label, up=True):
    ax.add_patch(Circle((x, y), 0.55, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.annotate("", xy=(x, y + 0.35), xytext=(x, y - 0.35),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0)) if up else None
    ax.text(x + 0.75, y, label, ha="left", va="center", color=SECONDARY, fontsize=10)


def _node_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 底部参考节点
    ax.plot([1.2, 8.3], [2.0, 2.0], color="black", lw=1.4)
    for x in (3.0, 6.5):
        ax.plot([x - 0.35, x + 0.35], [1.7, 1.7], color="black", lw=1.6)
        ax.plot([x - 0.22, x + 0.22], [1.5, 1.5], color="black", lw=1.4)

    _res_v(ax, 3.0, 2.0, 5.0, "$6\\,\\Omega$")
    _res_h(ax, 3.0, 6.5, 5.0, "$3\\,\\Omega$")
    _res_v(ax, 6.5, 2.0, 5.0, "$2\\,\\Omega$", side="right")

    for x, node_x, label in ((1.2, 3.0, "$1\\,\\mathrm{A}$"), (8.3, 6.5, "$3\\,\\mathrm{A}$")):
        _source(ax, x, 3.5, label)
        ax.plot([x, x], [2.0, 2.95], color="black", lw=1.4)
        ax.plot([x, x], [4.05, 5.0], color="black", lw=1.4)
        ax.plot([x, node_x], [5.0, 5.0], color="black", lw=1.4)

    for x, label in ((3.0, "$a$"), (6.5, "$b$")):
        ax.add_patch(Circle((x, 5.0), 0.12, facecolor="black"))
        ax.text(x + 0.18, 5.2, label, fontsize=12)

    ax.text(5.0, 0.45,
            "$G_{aa}=\\frac{1}{6}+\\frac{1}{3}$, $G_{bb}=\\frac{1}{3}+\\frac{1}{2}$, $G_{ab}=-\\frac{1}{3}$ S",
            ha="center", fontsize=9)
    ax.set_title("（a）节点法：先写自电导、互电导", fontsize=11, pad=8)


def _mesh_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 外框与公共支路
    ax.plot([1.0, 9.0], [6.0, 6.0], color="black", lw=1.4)
    ax.plot([1.0, 9.0], [2.0, 2.0], color="black", lw=1.4)
    ax.plot([1.0, 1.0], [2.0, 3.45], color="black", lw=1.4)
    ax.plot([1.0, 1.0], [4.55, 6.0], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [2.0, 3.4], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [4.6, 6.0], color="black", lw=1.4)
    ax.plot([9.0, 9.0], [2.0, 6.0], color="black", lw=1.4)

    _res_h(ax, 1.0, 5.0, 6.0, "$R_1=2\\,\\Omega$")
    _res_h(ax, 5.0, 9.0, 6.0, "$R_2=4\\,\\Omega$")

    # 电压源
    ax.add_patch(Circle((1.0, 4.0), 0.55, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(1.0, 4.42, "$+$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(1.0, 3.55, "$-$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(0.15, 3.1, "$12\\,\\mathrm{V}$", ha="left", va="center", color=SECONDARY, fontsize=9)

    # 受控电压源（菱形）
    ax.add_patch(Polygon([[5.0, 3.3], [5.45, 4.0], [5.0, 4.7], [4.55, 4.0]],
                         closed=True, fill=False, edgecolor=OKABE_ITO["orange"], lw=2.0))
    ax.text(5.0, 4.35, "$+$", ha="center", color=OKABE_ITO["orange"], fontsize=9)
    ax.text(5.0, 3.62, "$-$", ha="center", color=OKABE_ITO["orange"], fontsize=9)
    ax.text(5.0, 4.95, "$r\\,i_1$", ha="center", color=OKABE_ITO["orange"], fontsize=9,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))

    # 网孔电流方向（顺时针）
    for xy, xytext in (
        ((2.8, 5.2), (2.0, 5.2)), ((4.35, 4.5), (4.35, 3.6)),
        ((2.0, 2.6), (2.8, 2.6)), ((1.95, 4.5), (1.95, 3.6)),
        ((7.0, 5.2), (6.2, 5.2)), ((8.4, 4.5), (8.4, 3.6)),
        ((6.2, 2.6), (7.0, 2.6)), ((5.65, 3.6), (5.65, 4.5)),
    ):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(3.0, 4.0, "$i_1$", color=ACCENT, fontsize=12)
    ax.text(7.0, 4.0, "$i_2$", color=ACCENT, fontsize=12)

    ax.text(5.0, 0.45, "无伴受控源：先按独立源列方程，再把控制量换成网孔电流",
            ha="center", fontsize=9)
    ax.set_title("（b）网孔法与受控源", fontsize=11, pad=8)


def _node_mesh(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4))
    _node_panel(ax1)
    _mesh_panel(ax2)
    fig.tight_layout()
    return save_svg(fig, "1.22", "node-mesh-controlled", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_node_mesh(output_dir)]
