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


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.22）：算例电路、超节点/超网孔与方法选择
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    dot_graph,
    flow_nodes,
    matrix,
    panel_grid,
    save,
)


def _ground(ax, x, y):
    """接地符号：三条逐渐变短的横线。"""
    for i, half in enumerate((0.42, 0.28, 0.14)):
        yy = y - 0.16 - i * 0.17
        ax.plot([x - half, x + half], [yy, yy], color="black", lw=1.5)


def _isrc(ax, x, y, label, down=False, label_xy=None, color=SECONDARY):
    """竖直电流源：圆圈内画方向箭头，label_xy 指定标签中心。"""
    ax.add_patch(Circle((x, y), 0.55, fill=False, edgecolor=color, lw=2.0))
    tip, tail = ((x, y - 0.35), (x, y + 0.35)) if down else ((x, y + 0.35), (x, y - 0.35))
    ax.annotate("", xy=tip, xytext=tail, arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0))
    tx, ty = label_xy if label_xy is not None else (x + 0.75, y)
    ax.text(tx, ty, label, ha="center", va="center", color=color, fontsize=10)


def _vsrc(ax, x, y, label, plus="top", label_xy=None, color=SECONDARY):
    """电压源：圆圈内标 + / -，plus 指定正极方向（top / bottom / left / right）。"""
    ax.add_patch(Circle((x, y), 0.55, fill=False, edgecolor=color, lw=2.0))
    if plus in ("top", "bottom"):
        upper, lower = ("$+$", "$-$") if plus == "top" else ("$-$", "$+$")
        ax.text(x, y + 0.23, upper, ha="center", va="center", color=color, fontsize=11)
        ax.text(x, y - 0.25, lower, ha="center", va="center", color=color, fontsize=11)
    else:
        left, right = ("$+$", "$-$") if plus == "left" else ("$-$", "$+$")
        ax.text(x - 0.25, y, left, ha="center", va="center", color=color, fontsize=11)
        ax.text(x + 0.27, y, right, ha="center", va="center", color=color, fontsize=11)
    if label_xy is not None:
        ax.text(label_xy[0], label_xy[1], label, ha="center", va="center", color=color, fontsize=10,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))


def _node_two_example(output_dir: Path | None) -> Path:
    """算一遍：两节点电路的节点电压。

    与正文算一遍一致：R1=6 Ω（a-地）、R2=3 Ω（a-b）、R3=2 Ω（b-地），
    1 A 流入 a、3 A 流入 b；Gaa=1/2 S、Gbb=5/6 S、Gab=-1/3 S，解得 ua=ub=6 V；
    支路电流 i_R1=1 A（a 到地）、i_R2=0 A、i_R3=3 A（b 到地）。
    """
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.2)
    ax1.set_xlim(0, 10.4)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    ax1.set_aspect("equal")

    ax1.plot([1.2, 8.8], [1.8, 1.8], color="black", lw=1.4)
    _ground(ax1, 5.0, 1.8)
    _res_v(ax1, 3.2, 1.8, 5.2, "$R_1=6\\,\\Omega$")
    _res_h(ax1, 3.2, 6.8, 5.2, "$R_2=3\\,\\Omega$")
    _res_v(ax1, 6.8, 1.8, 5.2, "$R_3=2\\,\\Omega$", side="left")

    # 1 A 流入 a
    ax1.plot([1.2, 1.2], [1.8, 2.95], color="black", lw=1.4)
    ax1.plot([1.2, 1.2], [4.05, 5.2], color="black", lw=1.4)
    ax1.plot([1.2, 3.2], [5.2, 5.2], color="black", lw=1.4)
    _isrc(ax1, 1.2, 3.5, "$1\\,\\mathrm{A}$")
    # 3 A 流入 b
    ax1.plot([8.8, 8.8], [1.8, 2.95], color="black", lw=1.4)
    ax1.plot([8.8, 8.8], [4.05, 5.2], color="black", lw=1.4)
    ax1.plot([6.8, 8.8], [5.2, 5.2], color="black", lw=1.4)
    _isrc(ax1, 8.8, 3.5, "$3\\,\\mathrm{A}$", label_xy=(8.0, 3.5))

    for x, name, vx in ((3.2, "$a$", 2.82), (6.8, "$b$", 7.18)):
        ax1.add_patch(Circle((x, 5.2), 0.12, facecolor="black"))
        ax1.text(vx, 5.35, name, ha="right" if vx < x else "left", fontsize=12)
        ax1.annotate("", xy=(x, 6.15), xytext=(x, 5.4),
                     arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4))
        ax1.text(x, 6.45, "$u_%s=6$ V" % ("a" if x < 5 else "b"), ha="center",
                 fontsize=10, color=ORANGE)

    # 三条支路电流
    ax1.annotate("", xy=(3.2, 4.3), xytext=(3.2, 4.95),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.text(2.82, 4.6, "$1$ A", ha="right", va="center", color=PRIMARY, fontsize=9.5)
    ax1.annotate("", xy=(4.1, 5.2), xytext=(3.45, 5.2),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.text(3.78, 4.85, "$0$ A", ha="center", va="center", color=PRIMARY, fontsize=9.5)
    ax1.annotate("", xy=(6.8, 4.3), xytext=(6.8, 4.95),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.text(7.18, 4.6, "$3$ A", ha="left", va="center", color=PRIMARY, fontsize=9.5)
    ax1.set_title("（a）算一遍电路：$R_1=6\\,\\Omega$，$R_2=3\\,\\Omega$，$R_3=2\\,\\Omega$", fontsize=10)

    # 右：节点方程矩阵
    ax2.set_xlim(0.8, 8.9)
    ax2.set_ylim(0.2, 6.8)
    ax2.axis("off")
    matrix(ax2, (2.7, 4.6), [["$\\frac{1}{2}$", "$-\\frac{1}{3}$"], ["$-\\frac{1}{3}$", "$\\frac{5}{6}$"]],
           fontsize=12, col_w=1.05, row_h=1.0, cell_colors=[[PRIMARY, SKY], [SKY, GREEN]])
    ax2.text(4.4, 4.6, "$\\cdot$", ha="center", va="center", fontsize=14)
    matrix(ax2, (5.35, 4.6), [["$u_a$"], ["$u_b$"]], fontsize=12, col_w=0.8, row_h=1.0)
    ax2.text(6.42, 4.6, "$=$", ha="center", va="center", fontsize=14)
    matrix(ax2, (7.35, 4.6), [["$1$"], ["$3$"]], fontsize=12, col_w=0.8, row_h=1.0)
    ax2.text(4.85, 2.95, "$\\to$  $u_a=6$ V，$u_b=6$ V", ha="center", fontsize=11, color=SECONDARY)
    ax2.text(0.9, 1.75, "对角线 = 自电导（接到本节点的电导之和）", fontsize=9, color="#333333")
    ax2.text(0.9, 1.2, "非对角线 = 互电导（两节点间电导取负）", fontsize=9, color="#333333")
    ax2.text(0.9, 0.65, "右端列 = 流入本节点的电流源", fontsize=9, color="#333333")
    ax2.set_title("（b）填进矩阵：$G_{aa}=\\frac{1}{2}$，$G_{bb}=\\frac{5}{6}$，$G_{ab}=-\\frac{1}{3}$", fontsize=10)

    fig.suptitle("节点方程：解出 $u_a=u_b=6$ V，$R_2$ 两端等电位所以电流为 0", fontsize=10.5)
    return save(fig, "1.22", "node-two-example", output_dir)


def _supernode_example(output_dir: Path | None) -> Path:
    """超节点：a、b 间 10 V 无伴电压源，两端各 6 Ω 到地，3 A 注入 a。

    正文：外边界 KCL ua/6 + ub/6 = 3，端电压 ua - ub = 10，
    解得 ua=14 V、ub=4 V，电压源支路电流 i_s = 2/3 A（a 到 b）。
    """
    fig, (ax,) = panel_grid(1, width=7.8, height=5.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.0)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.plot([1.2, 8.8], [1.7, 1.7], color="black", lw=1.4)
    _ground(ax, 5.3, 1.7)
    _res_v(ax, 3.3, 1.7, 5.6, "$6\\,\\Omega$")
    _res_v(ax, 7.3, 1.7, 5.6, "$6\\,\\Omega$")

    # 10 V 无伴电压源（a 端为 +）
    ax.plot([3.3, 4.75], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([5.85, 7.3], [5.6, 5.6], color="black", lw=1.4)
    _vsrc(ax, 5.3, 5.6, "$10\\,\\mathrm{V}$", plus="left", label_xy=(6.6, 5.92))

    # 3 A 电流源由地注入 a
    ax.plot([1.2, 1.2], [1.7, 2.75], color="black", lw=1.4)
    ax.plot([1.2, 1.2], [3.85, 5.6], color="black", lw=1.4)
    ax.plot([1.2, 3.3], [5.6, 5.6], color="black", lw=1.4)
    _isrc(ax, 1.2, 3.3, "$3\\,\\mathrm{A}$", label_xy=(2.15, 3.3))
    ax.text(1.8, 5.92, "3 A 流入", color=SECONDARY, fontsize=8.5, ha="center")

    for x, name in ((3.3, "$a$"), (7.3, "$b$")):
        ax.add_patch(Circle((x, 5.6), 0.12, facecolor="black"))
        ax.text(x, 5.98, name, ha="center", fontsize=12)

    # 超节点虚线框
    ax.add_patch(Rectangle((2.55, 4.6), 5.35, 2.15, fill=False, edgecolor=ORANGE, lw=1.8, ls="--"))
    ax.text(5.2, 7.2, "超节点：把 a、b 与 10 V 源合成一个整体", ha="center", fontsize=10.5, color=ORANGE)

    # 外边界上的两条支路电流
    for x, lab in ((3.3, "$u_a/6$"), (7.3, "$u_b/6$")):
        ax.annotate("", xy=(x, 4.35), xytext=(x, 4.95),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
        ax.text(x + 0.15, 4.62, lab, color=PRIMARY, fontsize=9.5, ha="left", va="center",
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    # 框内的电压源支路电流
    ax.annotate("", xy=(4.45, 6.05), xytext=(3.65, 6.05),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(4.05, 6.32, "$i_s=2/3$ A", color=ACCENT, fontsize=9, ha="center")

    ax.text(5.0, 1.02, "外边界 KCL：$u_a/6 + u_b/6 = 3$（不出现 10 V 支路的电流）",
            ha="center", fontsize=9.5)
    ax.text(5.0, 0.52, "补充约束：$u_a - u_b = 10$  $\\to$  $u_a = 14$ V，$u_b = 4$ V",
            ha="center", fontsize=9.5)
    ax.text(5.0, 0.06, "电压源支路电流：$i_s = 3 - 14/6 = 2/3$ A（由 a 流向 b）",
            ha="center", fontsize=9.5)
    ax.set_title("超节点：只对虚线外边界数进出电流，再用端电压补一条方程", fontsize=10.5)
    return save(fig, "1.22", "supernode-example", output_dir)


def _supermesh_example(output_dir: Path | None) -> Path:
    """超网孔：公共支路 3 A 无伴电流源，左网孔 12 V 与 R1=2 Ω，右网孔 R2=4 Ω。

    正文：绕开 3 A 支路对超网孔列 KVL 得 12 = 2 i1 + 4 i2，补充 i1 - i2 = 3，
    解得 i1=4 A、i2=1 A，公共支路电流 3 A。
    """
    fig, (ax,) = panel_grid(1, width=7.8, height=5.2)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.set_aspect("equal")

    # 外框与公共支路
    ax.plot([1.6, 8.6], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([1.6, 8.6], [2.2, 2.2], color="black", lw=1.4)
    ax.plot([1.6, 1.6], [2.2, 3.45], color="black", lw=1.4)
    ax.plot([1.6, 1.6], [4.55, 5.6], color="black", lw=1.4)
    ax.plot([5.1, 5.1], [2.2, 3.45], color="black", lw=1.4)
    ax.plot([5.1, 5.1], [4.55, 5.6], color="black", lw=1.4)
    ax.plot([8.6, 8.6], [2.2, 5.6], color="black", lw=1.4)

    _res_h(ax, 1.6, 5.1, 5.6, "$R_1=2\\,\\Omega$")
    _res_h(ax, 5.1, 8.6, 5.6, "$R_2=4\\,\\Omega$")
    _vsrc(ax, 1.6, 4.0, "$12\\,\\mathrm{V}$", plus="top", label_xy=(1.6, 4.98))
    _isrc(ax, 5.1, 4.0, "$3\\,\\mathrm{A}$", down=True, label_xy=(5.1, 3.08))

    # 超网孔外边界（虚线，顺时针）
    ax.add_patch(Rectangle((0.5, 1.45), 9.2, 5.1, fill=False, edgecolor=ORANGE, lw=1.8, ls="--"))
    for xy, xytext in (((5.6, 6.42), (5.0, 6.42)), ((9.55, 3.45), (9.55, 4.05)),
                       ((4.6, 1.58), (5.2, 1.58)), ((0.65, 4.55), (0.65, 3.95))):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    ax.text(5.1, 6.92, "超网孔：沿外边界绕一圈 KVL，避开公共支路的 3 A 源",
            ha="center", fontsize=10, color=ORANGE)

    # 两个网孔的顺时针环流
    for xy, xytext in (
        ((3.15, 4.85), (2.5, 4.85)), ((4.25, 3.9), (4.25, 4.6)),
        ((2.4, 2.85), (3.1, 2.85)), ((2.35, 4.6), (2.35, 3.9)),
        ((6.9, 4.85), (6.2, 4.85)), ((8.2, 4.6), (8.2, 3.9)),
        ((6.2, 2.85), (6.9, 2.85)), ((5.95, 3.9), (5.95, 4.6)),
    ):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(2.95, 4.15, "$i_1$", color=ACCENT, fontsize=12)
    ax.text(7.3, 4.15, "$i_2$", color=ACCENT, fontsize=12)

    ax.text(5.1, 0.85, "超网孔 KVL：$12 = 2i_1 + 4i_2$（绕开公共支路的 3 A 源）",
            ha="center", fontsize=9.5)
    ax.text(5.1, 0.32, "补充约束：$i_1 - i_2 = 3$  $\\to$  $i_1 = 4$ A，$i_2 = 1$ A",
            ha="center", fontsize=9.5)
    ax.set_title("超网孔：把两个网孔并成一个外环，再补电流源约束", fontsize=10.5)
    return save(fig, "1.22", "supermesh-example", output_dir)


def _mesh_two_example(output_dir: Path | None) -> Path:
    """网孔电流法例题：左网孔 5 V 与 R1=2 Ω，右网孔 R3=3 Ω 与 2 V 源，公共支路 R2=1 Ω。

    正文：3 i1 - i2 = 5、-i1 + 4 i2 = 2，解得 i1=2 A、i2=1 A，公共支路 i1-i2=1 A。
    为与 2 V 取“电压升”一致，右网孔顶部的 2 V 源正极朝右（沿顺时针绕行是升）。
    """
    fig, (ax,) = panel_grid(1, width=7.8, height=5.0)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.plot([1.4, 5.0], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([5.0, 6.25], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([7.35, 8.6], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([1.4, 8.6], [2.2, 2.2], color="black", lw=1.4)
    ax.plot([1.4, 1.4], [2.2, 3.45], color="black", lw=1.4)
    ax.plot([1.4, 1.4], [4.55, 5.6], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [2.2, 3.3], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [4.5, 5.6], color="black", lw=1.4)
    ax.plot([8.6, 8.6], [2.2, 3.3], color="black", lw=1.4)
    ax.plot([8.6, 8.6], [4.5, 5.6], color="black", lw=1.4)

    _res_h(ax, 1.4, 5.0, 5.6, "$R_1=2\\,\\Omega$")
    _res_v(ax, 5.0, 2.2, 5.6, "", side="right")
    _vsrc(ax, 6.8, 5.6, "$2\\,\\mathrm{V}$", plus="right", label_xy=(6.8, 6.28))
    _vsrc(ax, 1.4, 4.0, "$5\\,\\mathrm{V}$", plus="top", label_xy=(1.4, 4.98))
    _res_v(ax, 8.6, 2.2, 5.6, "", side="left")
    ax.text(8.2, 3.15, "$R_3=3\\,\\Omega$", ha="right", va="center", color=PRIMARY, fontsize=9.5)
    ax.text(5.0, 3.02, "$R_2=1\\,\\Omega$", ha="center", va="center", color=PRIMARY, fontsize=9.5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax.text(5.0, 2.52, "$i_1-i_2=1$ A", ha="center", va="center", color=ACCENT, fontsize=9.5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    # 两个网孔的顺时针环流
    for xy, xytext in (
        ((3.1, 4.85), (2.45, 4.85)), ((4.2, 3.9), (4.2, 4.6)),
        ((2.4, 2.85), (3.1, 2.85)), ((2.3, 4.6), (2.3, 3.9)),
        ((6.6, 4.85), (5.9, 4.85)), ((8.1, 4.6), (8.1, 3.9)),
        ((5.9, 2.85), (6.6, 2.85)), ((5.8, 3.9), (5.8, 4.6)),
    ):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(3.05, 4.15, "$i_1$", color=ACCENT, fontsize=12)
    ax.text(7.05, 4.15, "$i_2$", color=ACCENT, fontsize=12)

    ax.text(5.0, 1.25, "左网孔：$3i_1 - i_2 = 5$；右网孔：$-i_1 + 4i_2 = 2$", ha="center", fontsize=9.5)
    ax.text(5.0, 0.62, "$\\to$  $i_1 = 2$ A，$i_2 = 1$ A，公共支路电流 $1$ A", ha="center",
            fontsize=9.5, color=SECONDARY)
    ax.set_title("网孔法例题：两个顺时针环流，公共支路电流是两者之差", fontsize=10.5)
    return save(fig, "1.22", "mesh-two-example", output_dir)


def _method_choice(output_dir: Path | None) -> Path:
    """方法选择流程：先看平面性，再比未知量个数（节点法 n-1 个，网孔法 m 个）。"""
    nodes = flow_nodes([
        ("s", "拿到电路\n数节点 n、网孔数 m", "start"),
        ("p", "平面电路？", "decision"),
        ("c", "n-1 < m ？", "decision"),
        ("lp", "回路电流法\n选 b-n+1 个独立回路\n非平面电路只能用回路法", "box"),
        ("nd", "节点电压法\n列 n-1 个 KCL 方程\n节点少、电流源多时省事", "box"),
        ("ms", "网孔电流法\n列 m 个 KVL 方程\n网孔少、电压源多时省事", "box"),
        ("e", "未知量越少，方程越少\n手算与校验都更轻松", "end"),
    ])
    edges = [
        ("s", "p"),
        ("p", "c", "是"),
        ("p", "lp", "否"),
        ("c", "nd", "是"),
        ("c", "ms", "否"),
        ("lp", "e"),
        ("nd", "e"),
        ("ms", "e"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.55", "nodesep": "0.35"})
    return save_dot(dot, "1.22", "method-choice", output_dir)


def _opamp(ax, x, y, w=2.0, h=1.8, color=PRIMARY):
    """运放三角形：左侧上端为反相输入（-）、下端为同相输入（+），右侧为输出。"""
    ax.add_patch(Polygon([[x, y + h / 2], [x, y - h / 2], [x + w, y]],
                         closed=True, fill=False, edgecolor=color, lw=1.8))
    ax.text(x + 0.32, y + 0.45, "$-$", ha="center", va="center", fontsize=11, color=color)
    ax.text(x + 0.32, y - 0.45, "$+$", ha="center", va="center", fontsize=11, color=color)
    return {"in1": (x, y + 0.45), "in2": (x, y - 0.45), "out": (x + w, y)}


def _terminal(ax, x, y, label, side="left"):
    """开路端口：空心圆加电压标签。"""
    ax.add_patch(Circle((x, y), 0.12, fill=False, edgecolor="black", lw=1.4))
    if side == "left":
        ax.text(x - 0.35, y, label, ha="right", va="center", fontsize=10)
    else:
        ax.text(x + 0.35, y, label, ha="left", va="center", fontsize=10)


def _opamp_three(output_dir: Path | None) -> Path:
    """反相、同相、求和三种运放电路：理想运放满足虚短 u+=u-、虚断 i+=i-=0。"""
    fig, axes = panel_grid(3, width=3.6, height=3.8)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis("off")
        ax.set_aspect("equal")

    # （a）反相比例放大器
    ax = axes[0]
    op = _opamp(ax, 5.0, 4.2)
    ax.plot([3.4, 5.0], [4.65, 4.65], color="black", lw=1.4)
    ax.add_patch(Circle((3.4, 4.65), 0.12, facecolor="black"))
    _res_h(ax, 1.5, 3.4, 4.65, "$R_1$")
    ax.plot([1.1, 1.5], [4.65, 4.65], color="black", lw=1.4)
    _terminal(ax, 1.1, 4.65, "$u_i$")
    ax.plot([5.0, 4.2], [3.75, 3.75], color="black", lw=1.4)
    ax.plot([4.2, 4.2], [3.75, 2.9], color="black", lw=1.4)
    _ground(ax, 4.2, 2.9)
    ax.plot([7.0, 8.5], [4.2, 4.2], color="black", lw=1.4)
    _terminal(ax, 8.5, 4.2, "$u_o$", side="right")
    ax.plot([7.8, 7.8], [4.2, 6.5], color="black", lw=1.4)
    ax.add_patch(Circle((7.8, 4.2), 0.12, facecolor="black"))
    ax.plot([7.8, 3.4], [6.5, 6.5], color="black", lw=1.4)
    _res_v(ax, 3.4, 4.65, 6.5, "$R_f$", side="right")
    ax.text(5.0, 7.4, "虚短 $u_+=u_-$，虚断 $i_+=i_-=0$", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_title("（a）反相：$u_o=-(R_f/R_1)\\,u_i$", fontsize=9.5, pad=4)

    # （b）同相比例放大器
    ax = axes[1]
    _opamp(ax, 5.0, 4.2)
    ax.plot([3.5, 5.0], [4.65, 4.65], color="black", lw=1.4)
    ax.add_patch(Circle((3.5, 4.65), 0.12, facecolor="black"))
    _res_v(ax, 3.5, 2.8, 4.65, "$R_1$", side="left")
    _ground(ax, 3.5, 2.8)
    _res_v(ax, 3.5, 4.65, 6.5, "$R_f$", side="left")
    ax.plot([7.8, 7.8], [4.2, 6.5], color="black", lw=1.4)
    ax.add_patch(Circle((7.8, 4.2), 0.12, facecolor="black"))
    ax.plot([7.8, 3.5], [6.5, 6.5], color="black", lw=1.4)
    ax.plot([5.0, 4.2], [3.75, 3.75], color="black", lw=1.4)
    ax.plot([4.2, 4.2], [3.75, 1.7], color="black", lw=1.4)
    ax.plot([4.2, 1.3], [1.7, 1.7], color="black", lw=1.4)
    _terminal(ax, 1.3, 1.7, "$u_i$")
    ax.plot([7.0, 8.5], [4.2, 4.2], color="black", lw=1.4)
    _terminal(ax, 8.5, 4.2, "$u_o$", side="right")
    ax.set_title("（b）同相：$u_o=(1+R_f/R_1)\\,u_i$", fontsize=9.5, pad=4)

    # （c）求和电路
    ax = axes[2]
    _opamp(ax, 5.0, 3.1)
    ax.plot([3.5, 5.0], [3.55, 3.55], color="black", lw=1.4)
    for y, rlab, ulab in ((3.55, "$R_1$", "$u_1$"), (4.5, "$R_2$", "$u_2$"),
                          (5.45, "$R_3$", "$u_3$")):
        _res_h(ax, 1.2, 3.5, y, rlab)
        ax.add_patch(Circle((3.5, y), 0.12, facecolor="black"))
        _terminal(ax, 1.2, y, ulab)
    ax.plot([3.5, 3.5], [3.55, 5.45], color="black", lw=1.4)
    ax.plot([7.8, 7.8], [3.1, 6.9], color="black", lw=1.4)
    ax.add_patch(Circle((7.8, 3.1), 0.12, facecolor="black"))
    ax.plot([7.8, 3.5], [6.9, 6.9], color="black", lw=1.4)
    _res_v(ax, 3.5, 5.45, 6.9, "$R_f$", side="right")
    ax.plot([5.0, 4.2], [2.65, 2.65], color="black", lw=1.4)
    ax.plot([4.2, 4.2], [2.65, 1.9], color="black", lw=1.4)
    _ground(ax, 4.2, 1.9)
    ax.plot([7.0, 8.5], [3.1, 3.1], color="black", lw=1.4)
    _terminal(ax, 8.5, 3.1, "$u_o$", side="right")
    ax.set_title("（c）求和：三路各乘电阻比再反号相加", fontsize=9.5, pad=4)

    fig.suptitle("理想运放：虚短 $u_+=u_-$（两输入端同电位）、虚断 $i_+=i_-=0$（输入端不取电流）",
                 fontsize=10.5)
    return save(fig, "1.22", "opamp-three", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _node_mesh(output_dir),
        _node_two_example(output_dir),
        _supernode_example(output_dir),
        _supermesh_example(output_dir),
        _mesh_two_example(output_dir),
        _method_choice(output_dir),
        _opamp_three(output_dir),
    ]
