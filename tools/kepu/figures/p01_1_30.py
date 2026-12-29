"""1.30 双口网络：端口变量与 Z 参数矩阵。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.30"]


def _arrow(ax, start, end, color, lw=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=13))


def _panel_box(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）把内部电路看成黑盒", fontsize=11, pad=8)

    ax.add_patch(FancyBboxPatch((3.2, 1.8), 3.6, 4.2, boxstyle="round,pad=0.1",
                                fc="#eef4fb", ec=PRIMARY, lw=1.8))
    ax.text(5.0, 4.0, "双口\n网络", ha="center", va="center", fontsize=12,
            color=PRIMARY, linespacing=1.4)

    _arrow(ax, (1.2, 5.4), (3.2, 5.4), SECONDARY)
    _arrow(ax, (1.2, 2.4), (3.2, 2.4), ACCENT)
    _arrow(ax, (6.8, 5.4), (8.8, 5.4), SECONDARY)
    _arrow(ax, (8.8, 2.4), (6.8, 2.4), ACCENT)

    ax.text(1.15, 5.7, "$\\dot U_1$", fontsize=11, color=SECONDARY)
    ax.text(1.15, 1.95, "$\\dot I_1$", fontsize=11, color=ACCENT)
    ax.text(8.55, 5.7, "$\\dot U_2$", fontsize=11, color=SECONDARY)
    ax.text(8.55, 1.95, "$\\dot I_2$", fontsize=11, color=ACCENT)
    ax.text(1.1, 3.9, "端口 1", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(8.25, 3.9, "端口 2", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.0, 0.8, "四个端口变量，只需选两个作自变量", ha="center",
            fontsize=9, color=OKABE_ITO["grey"])


def _panel_matrix(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）Z 参数：开路测量的四个阻抗", fontsize=11, pad=8)

    ax.text(1.4, 5.6, "$\\dot U_1$", fontsize=12, color=SECONDARY, ha="center")
    ax.text(1.4, 4.0, "$\\dot U_2$", fontsize=12, color=SECONDARY, ha="center")
    ax.text(2.05, 4.8, "$=$", fontsize=14, ha="center")

    ax.add_patch(FancyBboxPatch((2.7, 3.1), 3.3, 3.3, boxstyle="round,pad=0.08",
                                fc="white", ec=PRIMARY, lw=1.6))
    ax.plot([4.35, 4.35], [3.1, 6.4], color=PRIMARY, lw=1.0)
    ax.plot([2.7, 6.0], [4.75, 4.75], color=PRIMARY, lw=1.0)
    cells = [("$Z_{11}$", 3.5, 5.55), ("$Z_{12}$", 5.2, 5.55),
             ("$Z_{21}$", 3.5, 3.9), ("$Z_{22}$", 5.2, 3.9)]
    for text, x, y in cells:
        ax.text(x, y, text, ha="center", va="center", fontsize=12, color=PRIMARY)

    ax.text(6.55, 5.6, "$\\dot I_1$", fontsize=12, color=ACCENT)
    ax.text(6.55, 4.0, "$\\dot I_2$", fontsize=12, color=ACCENT)

    ax.text(1.2, 2.15, "$Z_{11}=\\dot U_1/\\dot I_1\\,|_{\\dot I_2=0}$", fontsize=9)
    ax.text(1.2, 1.55, "$Z_{21}=\\dot U_2/\\dot I_1\\,|_{\\dot I_2=0}$", fontsize=9)
    ax.text(5.35, 2.15, "$Z_{12}=\\dot U_1/\\dot I_2\\,|_{\\dot I_1=0}$", fontsize=9)
    ax.text(5.35, 1.55, "$Z_{22}=\\dot U_2/\\dot I_2\\,|_{\\dot I_1=0}$", fontsize=9)
    ax.text(1.2, 0.65, "每个元素都靠“让一个口开路”单独测出", fontsize=9,
            color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.6))
    _panel_box(axes[0])
    _panel_matrix(axes[1])
    fig.tight_layout()
    return save_svg(fig, "1.30", "two-port-matrix", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _build(output_dir),
        _t_network_z(output_dir),
        _param_compare(output_dir),
        _connection_three(output_dir),
        _loaded_twoport(output_dir),
        _h_param_model(output_dir),
        _param_convert(output_dir),
        _return_function(output_dir),
        _impedance_termination(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.30）：算例配图、参数对照、连接方式与有载分析
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, circuit, matrix, panel_grid, point, save


def _wire(ax, pts, color="#333333", lw=1.6):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, solid_capstyle="round")


def _term(ax, xy, color="#333333"):
    ax.plot([xy[0]], [xy[1]], "o", mfc="white", mec=color, ms=6, mew=1.4, zorder=4)


def _junction(ax, xy, color="#333333"):
    ax.plot([xy[0]], [xy[1]], "o", color=color, ms=4, zorder=4)


def _t_network_z(output_dir: Path | None) -> Path:
    """算一遍：T 型网络 Z1=2、Z2=3、Z3=4；端口2开路得 Z11=6、Z21=4，端口1开路得 Z22=7、Z12=4。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=4.0, height=3.6)

    def tnet(d):
        d += elm.Line().at((0.0, 2.4)).to((0.7, 2.4))
        d += elm.Resistor().right().at((0.7, 2.4)).to((2.3, 2.4)).label("$Z_1=2\\,\\Omega$", loc="top")
        d += elm.Resistor().right().at((2.3, 2.4)).to((4.5, 2.4)).label("$Z_2=3\\,\\Omega$", loc="top")
        d += elm.Resistor().down().at((2.3, 2.4)).to((2.3, 0.4)).label("$Z_3=4\\,\\Omega$", loc="bottom")
        d += elm.Line().at((0.0, 0.4)).to((5.2, 0.4))
        d += elm.Line().at((4.5, 2.4)).to((5.2, 2.4))
        d += elm.Dot().at((2.3, 2.4))
        d += elm.Dot().at((2.3, 0.4))
        d += elm.Dot(open=True).at((0.0, 2.4))
        d += elm.Dot(open=True).at((0.0, 0.4))
        d += elm.Dot(open=True).at((5.2, 2.4))
        d += elm.Dot(open=True).at((5.2, 0.4))

    def ports(ax, drive):
        ax.set_xlim(-1.3, 6.4)
        ax.set_ylim(-1.75, 3.35)
        ax.annotate("", xy=(-0.3, 2.4), xytext=(-0.3, 0.4),
                    arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
        ax.text(-0.45, 1.4, "$\\dot U_1$", ha="right", va="center", fontsize=10, color=PRIMARY)
        ax.annotate("", xy=(5.55, 2.4), xytext=(5.55, 0.4),
                    arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
        ax.text(5.7, 1.4, "$\\dot U_2$", ha="left", va="center", fontsize=10, color=PRIMARY)
        if drive == 1:
            ax.annotate("", xy=(0.62, 2.4), xytext=(0.05, 2.4),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
            ax.text(0.35, 2.72, "$\\dot I_1$", ha="center", fontsize=10, color=SECONDARY)
            ax.text(4.0, 1.7, "开路：$\\dot I_2=0$", ha="center", fontsize=9, color=GREY)
        else:
            ax.annotate("", xy=(4.58, 2.4), xytext=(5.15, 2.4),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
            ax.text(4.85, 2.72, "$\\dot I_2$", ha="center", fontsize=10, color=SECONDARY)
            ax.text(1.25, 1.7, "开路：$\\dot I_1=0$", ha="center", fontsize=9, color=GREY)

    circuit(ax1, tnet)
    ports(ax1, 1)
    ax1.set_title("（a）端口2开路：测 $Z_{11}$、$Z_{21}$", fontsize=9.5)
    ax1.text(2.6, -0.6, "$Z_{11}=Z_1+Z_3=2+4=6\\,\\Omega$", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(2.6, -1.35, "$Z_{21}=Z_3=4\\,\\Omega$", ha="center", fontsize=9, color=ACCENT)

    circuit(ax2, tnet)
    ports(ax2, 2)
    ax2.set_title("（b）端口1开路：测 $Z_{22}$、$Z_{12}$", fontsize=9.5)
    ax2.text(2.6, -0.6, "$Z_{22}=Z_2+Z_3=3+4=7\\,\\Omega$", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(2.6, -1.35, "$Z_{12}=Z_3=4\\,\\Omega$", ha="center", fontsize=9, color=ACCENT)

    ax3.set_xlim(0, 6.4)
    ax3.set_ylim(-1.75, 3.35)
    ax3.axis("off")
    ax3.set_title("（c）把四次测量排成矩阵", fontsize=9.5)
    matrix(ax3, (2.9, 1.95), [["$6$", "$4$"], ["$4$", "$7$"]], fontsize=12.5, col_w=1.1, row_h=0.85,
           cell_colors=[[PRIMARY, SKY], [SKY, PRIMARY]])
    ax3.text(4.55, 1.95, "$\\Omega$", fontsize=12, va="center")
    ax3.text(3.0, 0.55, "互易网络：$Z_{12}=Z_{21}=4\\,\\Omega$", ha="center", fontsize=9, color="#333333")
    ax3.text(3.0, -0.3, "对角线 $Z_{11}=6$、$Z_{22}=7$：两口各自的阻抗", ha="center", fontsize=8.5, color=GREY)
    ax3.text(3.0, -1.1, "两个 4 都来自公共支路 $Z_3$", ha="center", fontsize=8.5, color=GREY)
    return save(fig, "1.30", "t-network-z", output_dir)


def _cell(ax, x, y, w, h, text, fc="white", fs=9.0, color="#222222"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=fc, ec=GREY, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color)


def _param_compare(output_dir: Path | None) -> Path:
    """四种参数对照表：自变量、因变量、测量条件与擅长场景（正文第 1 节）。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=4.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.8)
    ax.axis("off")
    ax.set_title("四种参数对照：同一个黑盒，换一组自变量就换一种矩阵", fontsize=10.5)

    cols = [1.7, 1.7, 1.7, 2.7, 2.0]
    x0, y_top = 0.3, 7.5
    header = ["参数", "选作自变量", "得到的因变量", "测量时另一个口", "最擅长"]
    rows = [
        ("$Z$ 开路阻抗", "$\\dot I_1,\\ \\dot I_2$", "$\\dot U_1,\\ \\dot U_2$", "开路（电流为 0）", "串联：$Z$ 相加", "#EAF2F8"),
        ("$Y$ 短路导纳", "$\\dot U_1,\\ \\dot U_2$", "$\\dot I_1,\\ \\dot I_2$", "短路（电压为 0）", "并联：$Y$ 相加", "#FDF0E3"),
        ("$H$ 混合参数", "$\\dot I_1,\\ \\dot U_2$", "$\\dot U_1,\\ \\dot I_2$", "输出短路 / 输入开路", "晶体管小信号", "#E6F3EC"),
        ("$A$ 传输参数", "$\\dot U_2,\\ -\\dot I_2$", "$\\dot U_1,\\ \\dot I_1$", "输出开路 / 短路", "级联：$A$ 相乘", "#F3EAF6"),
    ]
    x = x0
    for w, txt in zip(cols, header):
        _cell(ax, x, y_top - 0.75, w, 0.75, txt, fc="#D6E6F2", fs=9.5, color="#1F3A55")
        x += w
    y = y_top - 0.75
    for row in rows:
        y -= 0.95
        x = x0
        for k, (w, txt) in enumerate(zip(cols, row[:5])):
            fc = row[5] if k == 0 else "white"
            _cell(ax, x, y, w, 0.95, txt, fc=fc, fs=9.0)
            x += w
    ax.text(5.0, 2.15, "每个系数都对应一次“让某个口开路或短路”的测量；四套参数描述的是同一个网络，可以互相换算。",
            ha="center", va="center", fontsize=9, color="#333333")
    return save(fig, "1.30", "param-compare", output_dir)


def _netbox(ax, cx, cy, w, h, text, color=PRIMARY):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.06",
                                fc="#EAF2F8", ec=color, lw=1.6))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=9.5, color=color, linespacing=1.3)


def _connection_three(output_dir: Path | None) -> Path:
    """级联（A 相乘）、串联（Z 相加）、并联（Y 相加）三格并排（正文第 3 节）。"""
    fig, axes = panel_grid(3, width=3.9, height=3.6)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.set_aspect("equal")
        ax.axis("off")

    # （a）级联：N1 输出口接 N2 输入口
    ax = axes[0]
    ax.set_title("（a）级联：A 矩阵相乘", fontsize=10)
    _netbox(ax, 3.1, 4.6, 2.6, 2.0, "网络 1\n$A_1$")
    _netbox(ax, 6.9, 4.6, 2.6, 2.0, "网络 2\n$A_2$", SECONDARY)
    _wire(ax, [(0.6, 5.3), (1.8, 5.3)])
    _wire(ax, [(0.6, 3.9), (1.8, 3.9)])
    _wire(ax, [(4.4, 5.3), (5.6, 5.3)])
    _wire(ax, [(4.4, 3.9), (5.6, 3.9)])
    _wire(ax, [(8.2, 5.3), (9.4, 5.3)])
    _wire(ax, [(8.2, 3.9), (9.4, 3.9)])
    _term(ax, (0.6, 5.3))
    _term(ax, (0.6, 3.9))
    _term(ax, (9.4, 5.3))
    _term(ax, (9.4, 3.9))
    ax.annotate("", xy=(1.55, 5.3), xytext=(0.8, 5.3),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.annotate("", xy=(8.6, 5.3), xytext=(9.2, 5.3),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.text(1.15, 5.6, "$\\dot I_1$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(8.9, 5.6, "$\\dot I_2$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(0.35, 4.6, "$\\dot U_1$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(9.75, 4.6, "$\\dot U_2$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(5.0, 1.75, "总 $A = A_1\\cdot A_2$", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(5.0, 0.85, "前一级的输出口接后一级的输入口", ha="center", va="center", fontsize=8.5, color=GREY)

    # （b）串联：两口分别串联，电流相同、电压相加
    ax = axes[1]
    ax.set_title("（b）串联：Z 矩阵相加", fontsize=10)
    _netbox(ax, 5.0, 5.8, 3.2, 1.5, "网络 1  $Z_1$")
    _netbox(ax, 5.0, 3.0, 3.2, 1.5, "网络 2  $Z_2$", SECONDARY)
    for y in (6.1, 5.5):
        _wire(ax, [(3.4, y), (2.3, y)])
        _wire(ax, [(6.6, y), (7.7, y)])
    for y in (3.3, 2.7):
        _wire(ax, [(3.4, y), (2.3, y)])
        _wire(ax, [(6.6, y), (7.7, y)])
    _wire(ax, [(2.3, 5.5), (2.3, 3.3)])
    _wire(ax, [(7.7, 5.5), (7.7, 3.3)])
    for xy in ((2.3, 5.5), (2.3, 3.3), (7.7, 5.5), (7.7, 3.3)):
        _junction(ax, xy)
    _wire(ax, [(2.3, 6.1), (1.2, 6.1)])
    _wire(ax, [(2.3, 2.7), (1.2, 2.7)])
    _wire(ax, [(7.7, 6.1), (8.8, 6.1)])
    _wire(ax, [(7.7, 2.7), (8.8, 2.7)])
    _term(ax, (1.2, 6.1))
    _term(ax, (1.2, 2.7))
    _term(ax, (8.8, 6.1))
    _term(ax, (8.8, 2.7))
    ax.annotate("", xy=(2.1, 6.1), xytext=(1.4, 6.1),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.annotate("", xy=(8.0, 6.1), xytext=(8.6, 6.1),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.text(1.75, 6.4, "$\\dot I_1$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(8.3, 6.4, "$\\dot I_2$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(0.9, 4.4, "$\\dot U_1$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(9.1, 4.4, "$\\dot U_2$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(5.0, 1.75, "总 $Z = Z_1 + Z_2$", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(5.0, 0.85, "同一电流流过两个网络，电压相加", ha="center", va="center", fontsize=8.5, color=GREY)

    # （c）并联：两口分别并联，电压相同、电流相加
    ax = axes[2]
    ax.set_title("（c）并联：Y 矩阵相加", fontsize=10)
    _netbox(ax, 5.0, 5.8, 3.2, 1.5, "网络 1  $Y_1$")
    _netbox(ax, 5.0, 3.0, 3.2, 1.5, "网络 2  $Y_2$", SECONDARY)
    for y in (6.1, 5.5):
        _wire(ax, [(3.4, y), (2.3, y)])
        _wire(ax, [(6.6, y), (7.7, y)])
    for y in (3.3, 2.7):
        _wire(ax, [(3.4, y), (2.3, y)])
        _wire(ax, [(6.6, y), (7.7, y)])
    _wire(ax, [(2.3, 6.1), (2.3, 2.7)])
    _wire(ax, [(7.7, 6.1), (7.7, 2.7)])
    for xy in ((2.3, 6.1), (2.3, 5.5), (2.3, 3.3), (2.3, 2.7), (7.7, 6.1), (7.7, 5.5), (7.7, 3.3), (7.7, 2.7)):
        _junction(ax, xy)
    _wire(ax, [(2.3, 6.1), (1.2, 6.1)])
    _wire(ax, [(2.3, 2.7), (1.2, 2.7)])
    _wire(ax, [(7.7, 6.1), (8.8, 6.1)])
    _wire(ax, [(7.7, 2.7), (8.8, 2.7)])
    _term(ax, (1.2, 6.1))
    _term(ax, (1.2, 2.7))
    _term(ax, (8.8, 6.1))
    _term(ax, (8.8, 2.7))
    ax.annotate("", xy=(2.1, 6.1), xytext=(1.4, 6.1),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.annotate("", xy=(8.0, 6.1), xytext=(8.6, 6.1),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.text(1.75, 6.4, "$\\dot I_1$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(8.3, 6.4, "$\\dot I_2$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(0.9, 4.4, "$\\dot U_1$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(9.1, 4.4, "$\\dot U_2$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.text(5.0, 1.75, "总 $Y = Y_1 + Y_2$", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(5.0, 0.85, "两端电压相同，电流相加", ha="center", va="center", fontsize=8.5, color=GREY)
    return save(fig, "1.30", "connection-three", output_dir)


def _loaded_twoport(output_dir: Path | None) -> Path:
    """有载双口网络：左接 Us 与 Zs，右接 ZL，标约束 U2=-ZL*I2、Au 与 Zin（正文第 5 节）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.2)
    ax.set_xlim(0, 19)
    ax.set_ylim(0, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("有载双口网络：左边接信号源，右边接负载，黑盒内部不必知道", fontsize=10.5)

    ytop, ybot = 6.2, 3.4
    ax.add_patch(FancyBboxPatch((7.2, 2.85), 3.8, 3.85, boxstyle="round,pad=0.08",
                                fc="#EAF2F8", ec=PRIMARY, lw=1.6))
    ax.text(9.1, 5.35, "双口网络", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(9.1, 4.15, "$A\\ \\ B$\n$C\\ \\ D$", ha="center", va="center", fontsize=10, color=PRIMARY,
            linespacing=1.4)

    # 信号源与内阻
    ax.add_patch(Circle((1.1, 4.8), 0.55, fc="white", ec=SECONDARY, lw=1.6, zorder=3))
    ax.text(1.1, 4.8, "$\\sim$", ha="center", va="center", fontsize=14, color=SECONDARY)
    ax.text(0.35, 4.8, "$\\dot U_s$", ha="right", va="center", fontsize=10.5, color=SECONDARY)
    _wire(ax, [(1.1, 5.35), (1.1, ytop), (2.2, ytop)])
    ax.add_patch(Rectangle((2.2, ytop - 0.25), 1.4, 0.5, fc="white", ec=SECONDARY, lw=1.6, zorder=3))
    ax.text(2.9, ytop + 0.55, "$Z_s$", ha="center", fontsize=10, color=SECONDARY)
    _wire(ax, [(3.6, ytop), (7.2, ytop)])
    _wire(ax, [(1.1, 4.25), (1.1, ybot), (7.2, ybot)])

    # 端口电流与电压
    ax.annotate("", xy=(5.6, ytop), xytext=(4.5, ytop),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8))
    ax.text(5.05, ytop + 0.35, "$\\dot I_1$", ha="center", fontsize=10, color=ACCENT)
    ax.annotate("", xy=(11.8, ytop), xytext=(12.9, ytop),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8))
    ax.text(12.35, ytop + 0.35, "$\\dot I_2$", ha="center", fontsize=10, color=ACCENT)
    ax.text(6.55, 5.7, "$+$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(6.55, 3.1, "$-$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(6.55, 4.4, "$\\dot U_1$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.text(11.65, 5.7, "$+$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(11.65, 3.1, "$-$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(11.65, 4.4, "$\\dot U_2$", ha="center", va="center", fontsize=10, color=PRIMARY)

    # 负载
    _wire(ax, [(11.0, ytop), (13.3, ytop), (13.3, 5.3)])
    _wire(ax, [(11.0, ybot), (13.3, ybot), (13.3, 4.3)])
    ax.add_patch(Rectangle((13.1, 4.3), 0.4, 1.0, fc="white", ec=SECONDARY, lw=1.6, zorder=3))
    ax.text(13.85, 4.8, "$Z_L$", ha="left", va="center", fontsize=10.5, color=SECONDARY)

    # 底部三组式子
    ax.text(0.3, 1.45, "约束：$\\dot U_2=-Z_L\\dot I_2$", ha="left", va="center", fontsize=10.5, color=ACCENT)
    ax.text(5.0, 1.45, "电压增益：$A_u=\\dfrac{\\dot U_2}{\\dot U_1}=\\dfrac{Z_L}{AZ_L+B}$",
            ha="left", va="center", fontsize=10.5, color="#222222")
    ax.text(11.5, 1.45, "输入阻抗：$Z_{\\rm in}=\\dfrac{\\dot U_1}{\\dot I_1}=\\dfrac{AZ_L+B}{CZ_L+D}$",
            ha="left", va="center", fontsize=10.5, color="#222222")
    return save(fig, "1.30", "loaded-twoport", output_dir)


def _h_param_model(output_dir: Path | None) -> Path:
    """晶体管小信号 H 参数等效电路：输入 H11 串受控源 H12*U2，输出受控源 H21*I1 并 1/H22。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.4)
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("晶体管小信号 H 参数等效电路：输入回路串电阻，输出回路并电流源", fontsize=10.5)

    ytop, ybot = 6.2, 2.2
    _wire(ax, [(0.9, ybot), (13.6, ybot)])
    _term(ax, (0.9, ytop))
    _term(ax, (0.9, ybot))
    _term(ax, (13.6, ytop))
    _term(ax, (13.6, ybot))
    # 输入回路：H11 与受控电压源串联，经竖线回到公共端
    _wire(ax, [(0.9, ytop), (2.2, ytop)])
    ax.add_patch(Rectangle((2.2, ytop - 0.28), 1.7, 0.56, fc="white", ec=PRIMARY, lw=1.6, zorder=3))
    ax.text(3.05, ytop, "$H_{11}$", ha="center", va="center", fontsize=10, color=PRIMARY, zorder=5)
    _wire(ax, [(3.9, ytop), (4.68, ytop)])
    cx, cy, r = 5.3, ytop, 0.62
    ax.add_patch(Polygon([(cx - r, cy), (cx, cy + r), (cx + r, cy), (cx, cy - r)], closed=True,
                         fc="white", ec=ACCENT, lw=1.6, zorder=3))
    ax.text(cx - 0.3, cy, "$+$", ha="center", va="center", fontsize=10, color=ACCENT, zorder=5)
    ax.text(cx + 0.3, cy, "$-$", ha="center", va="center", fontsize=10, color=ACCENT, zorder=5)
    ax.text(cx, cy + 0.95, "$H_{12}\\dot U_2$", ha="center", fontsize=9.5, color=ACCENT)
    _wire(ax, [(5.92, ytop), (6.5, ytop), (6.5, ybot)])
    _junction(ax, (6.5, ybot))
    # 输出回路：受控电流源与 1/H22 并联
    _wire(ax, [(9.0, ytop), (13.6, ytop)])
    _junction(ax, (9.0, ytop))
    _junction(ax, (11.0, ytop))
    _wire(ax, [(9.0, ytop), (9.0, 4.65)])
    ax.add_patch(Circle((9.0, 4.2), 0.45, fc="white", ec=SECONDARY, lw=1.6, zorder=3))
    ax.annotate("", xy=(9.0, 4.0), xytext=(9.0, 4.4),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    _wire(ax, [(9.0, 3.75), (9.0, ybot)])
    _junction(ax, (9.0, ybot))
    ax.text(8.35, 4.2, "$H_{21}\\dot I_1$", ha="right", va="center", fontsize=9.5, color=SECONDARY)
    _wire(ax, [(11.0, ytop), (11.0, 4.7)])
    ax.add_patch(Rectangle((10.72, 3.7), 0.56, 1.0, fc="white", ec=PRIMARY, lw=1.6, zorder=3))
    _wire(ax, [(11.0, 3.7), (11.0, ybot)])
    _junction(ax, (11.0, ybot))
    ax.text(11.5, 4.2, "$1/H_{22}$", ha="left", va="center", fontsize=9.5, color=PRIMARY)
    # 端口变量
    ax.annotate("", xy=(1.85, ytop), xytext=(1.0, ytop),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8))
    ax.text(1.4, ytop + 0.35, "$\\dot I_1$", ha="center", fontsize=10, color=ACCENT)
    ax.annotate("", xy=(12.7, ytop), xytext=(13.5, ytop),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8))
    ax.text(13.1, ytop + 0.35, "$\\dot I_2$", ha="center", fontsize=10, color=ACCENT)
    ax.text(1.2, 5.65, "$+$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(1.2, 2.55, "$-$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(1.55, 4.2, "$\\dot U_1$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.text(13.2, 5.65, "$+$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(13.2, 2.55, "$-$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(14.1, 4.2, "$\\dot U_2$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.text(0.3, 1.25, "输入回路：$H_{11}$ 是输入电阻，$H_{12}\\dot U_2$ 是输出端对输入端的反向电压",
            ha="left", va="center", fontsize=9, color="#333333")
    ax.text(0.3, 0.5, "输出回路：$H_{21}\\dot I_1$ 是受输入电流控制的电流源，$H_{22}$ 是输出导纳（元件画成 $1/H_{22}$）",
            ha="left", va="center", fontsize=9, color="#333333")
    return save(fig, "1.30", "h-param-model", output_dir)


def _param_convert(output_dir: Path | None) -> Path:
    """Z→Y 与 Z→A 的转换公式表（正文第 2 节四个公式块）。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=4.0)
    ax.set_xlim(0, 21)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title("同一组端口关系的两种换算：矩阵求逆得到 Y，代数消元得到 A", fontsize=10.5)

    def panel(x0, w, title, items):
        ax.add_patch(FancyBboxPatch((x0, 2.7), w, 5.6, boxstyle="round,pad=0.08",
                                    fc="white", ec=PRIMARY, lw=1.5))
        ax.add_patch(FancyBboxPatch((x0 + 0.08, 7.3), w - 0.16, 0.9, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc="#EAF2F8", ec=PRIMARY, lw=1.0))
        ax.text(x0 + w / 2, 7.75, title, ha="center", va="center", fontsize=10, color=PRIMARY)
        for tx, ty, s in items:
            ax.text(x0 + tx, ty, s, ha="center", va="center", fontsize=11.5, color="#222222")

    panel(0.3, 9.8, "Z 参数 → Y 参数：$Y=Z^{-1}$（矩阵求逆）",
          [(2.6, 6.3, "$Y_{11}=\\dfrac{Z_{22}}{\\Delta_Z}$"),
           (7.2, 6.3, "$Y_{12}=-\\dfrac{Z_{12}}{\\Delta_Z}$"),
           (2.6, 4.2, "$Y_{21}=-\\dfrac{Z_{21}}{\\Delta_Z}$"),
           (7.2, 4.2, "$Y_{22}=\\dfrac{Z_{11}}{\\Delta_Z}$")])
    panel(10.9, 9.8, "Z 参数 → A 参数：代数消元",
          [(2.6, 6.3, "$A=\\dfrac{Z_{11}}{Z_{21}}$"),
           (7.2, 6.3, "$B=\\dfrac{\\Delta_Z}{Z_{21}}$"),
           (2.6, 4.2, "$C=\\dfrac{1}{Z_{21}}$"),
           (7.2, 4.2, "$D=\\dfrac{Z_{22}}{Z_{21}}$")])
    ax.text(5.2, 1.45, "$\\Delta_Z=Z_{11}Z_{22}-Z_{12}Z_{21}$（矩阵的行列式）",
            ha="center", va="center", fontsize=10, color="#222222")
    ax.text(15.8, 1.45, "口诀：对角线互换、非对角取负、整体除 $\\Delta_Z$",
            ha="center", va="center", fontsize=10, color="#222222")
    return save(fig, "1.30", "param-convert", output_dir)


def _return_function(output_dir: Path | None) -> Path:
    """回输函数 T(s)：输出开路量电压比，输出短路量电流比（正文第 4 节）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4)

    def draw(ax, title, shorted):
        ax.set_xlim(0, 10.2)
        ax.set_ylim(0, 7.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.add_patch(FancyBboxPatch((3.0, 2.6), 3.6, 3.2, boxstyle="round,pad=0.08",
                                    fc="#EAF2F8", ec=PRIMARY, lw=1.6))
        ax.text(4.8, 4.2, "双口\n网络", ha="center", va="center", fontsize=11, color=PRIMARY, linespacing=1.3)
        _wire(ax, [(1.2, 5.3), (3.0, 5.3)])
        _wire(ax, [(1.2, 3.1), (3.0, 3.1)])
        _term(ax, (1.2, 5.3))
        _term(ax, (1.2, 3.1))
        ax.annotate("", xy=(2.35, 5.3), xytext=(1.45, 5.3),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
        ax.text(1.9, 5.62, "$\\dot I_1$", ha="center", fontsize=10, color=SECONDARY)
        ax.text(0.75, 4.2, "$\\dot U_1$", ha="center", va="center", fontsize=10, color=PRIMARY)
        ax.text(0.95, 5.75, "$+$", ha="center", fontsize=10, color=PRIMARY)
        ax.text(0.95, 2.55, "$-$", ha="center", fontsize=10, color=PRIMARY)
        _wire(ax, [(6.6, 5.3), (8.4, 5.3)])
        _wire(ax, [(6.6, 3.1), (8.4, 3.1)])
        if shorted:
            _wire(ax, [(8.4, 5.3), (8.4, 3.1)])
            ax.annotate("", xy=(7.0, 5.3), xytext=(8.0, 5.3),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
            ax.text(7.5, 5.62, "$\\dot I_2$", ha="center", fontsize=10, color=SECONDARY)
            ax.text(9.2, 4.2, "短路\n$U_2=0$", ha="center", va="center", fontsize=8.5, color=GREY)
            ax.text(4.8, 1.2, "$T(s)=\\dfrac{\\dot I_2}{\\dot I_1}\\ (U_2=0)$",
                    ha="center", va="center", fontsize=11)
        else:
            _term(ax, (8.4, 5.3))
            _term(ax, (8.4, 3.1))
            ax.text(9.2, 4.2, "开路\n$I_2=0$", ha="center", va="center", fontsize=8.5, color=GREY)
            ax.text(7.95, 4.2, "$\\dot U_2$", ha="right", va="center", fontsize=10, color=PRIMARY)
            ax.text(7.75, 5.75, "$+$", ha="center", fontsize=10, color=PRIMARY)
            ax.text(7.75, 2.55, "$-$", ha="center", fontsize=10, color=PRIMARY)
            ax.text(4.8, 1.2, "$T(s)=\\dfrac{\\dot U_2}{\\dot U_1}\\ (I_2=0)$",
                    ha="center", va="center", fontsize=11)

    draw(ax1, "（a）输出口开路：量电压比", False)
    draw(ax2, "（b）输出口短路：量电流比", True)
    return save(fig, "1.30", "return-function", output_dir)


def _impedance_termination(output_dir: Path | None) -> Path:
    """端接阻抗对输入/输出阻抗的影响：用算一遍的 T 型网络 Z=[[6,4],[4,7]] 换算
    A=1.5、B=6.5Ω、C=0.25S、D=1.75；曲线两端分别回到 Z11=6Ω 与 Z22=7Ω。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    Z = np.array([[6.0, 4.0], [4.0, 7.0]])
    dz = Z[0, 0] * Z[1, 1] - Z[0, 1] * Z[1, 0]
    A, B, C, D = Z[0, 0] / Z[1, 0], dz / Z[1, 0], 1.0 / Z[1, 0], Z[1, 1] / Z[1, 0]
    z = np.linspace(0, 20, 600)
    zin = (A * z + B) / (C * z + D)
    zout = (D * z + B) / (C * z + A)
    z_match_in = (-(D - A) + np.sqrt((D - A) ** 2 + 4 * C * B)) / (2 * C)
    z_match_out = (-(A - D) + np.sqrt((A - D) ** 2 + 4 * C * B)) / (2 * C)

    ax1.plot(z, zin, color=PRIMARY, lw=2.0, label="$Z_{in}=\\dfrac{AZ_L+B}{CZ_L+D}$")
    ax1.plot(z, z, ls="--", color=ORANGE, lw=1.2, label="$Z_{in}=Z_L$（对角线）")
    ax1.axhline(A / C, color=GREY, ls=":", lw=1.1)
    ax1.text(19.6, A / C + 0.25, "端口2开路：$Z_{in}\\to A/C=6\\,\\Omega$", ha="right", fontsize=8.5, color="#555555")
    ax1.annotate("$Z_L=0$：$Z_{in}=B/D=3.71\\,\\Omega$", xy=(0.05, B / D), xytext=(0.8, 6.9),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    point(ax1, z_match_in, z_match_in, "交点：$Z_L=Z_{in}=4.62\\,\\Omega$", dx=14, dy=-24,
          color=ORANGE, fontsize=8.5)
    ax1.set_xlim(0, 20)
    ax1.set_ylim(0, 8.4)
    ax1.set_xlabel("负载阻抗 $Z_L$ ($\\Omega$)")
    ax1.set_ylabel("从端口1看入 $Z_{in}$ ($\\Omega$)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("（a）输入阻抗随负载变化", fontsize=10)

    ax2.plot(z, zout, color=SECONDARY, lw=2.0, label="$Z_{out}=\\dfrac{DZ_s+B}{CZ_s+A}$")
    ax2.plot(z, z, ls="--", color=ORANGE, lw=1.2, label="$Z_{out}=Z_s$（对角线）")
    ax2.axhline(D / C, color=GREY, ls=":", lw=1.1)
    ax2.text(19.6, D / C + 0.25, "源内阻开路：$Z_{out}\\to D/C=Z_{22}=7\\,\\Omega$", ha="right", fontsize=8.5, color="#555555")
    ax2.annotate("$Z_s=0$：$Z_{out}=B/A=4.33\\,\\Omega$", xy=(0.05, B / A), xytext=(0.8, 7.9),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    point(ax2, z_match_out, z_match_out, "交点：$Z_s=Z_{out}=5.62\\,\\Omega$", dx=14, dy=-24,
          color=ORANGE, fontsize=8.5)
    ax2.set_xlim(0, 20)
    ax2.set_ylim(0, 8.4)
    ax2.set_xlabel("信号源内阻 $Z_s$ ($\\Omega$)")
    ax2.set_ylabel("从端口2看入 $Z_{out}$ ($\\Omega$)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("（b）输出阻抗随源内阻变化", fontsize=10)
    return save(fig, "1.30", "impedance-termination", output_dir)
