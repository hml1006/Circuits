"""1.13 电路分析基础：原电路与戴维南等效的对照。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, save_schemdraw

CHAPTERS = ["1.13"]


def _thevenin(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    # 左：两条含源支路在节点 A 汇合。
    d += elm.SourceV().at((0.0, 0.0)).to((0.0, 3.4))
    d += elm.Label().at((-0.95, 1.7)).label("10 V", fontsize=10)
    d += elm.Line().at((0.0, 3.4)).to((0.5, 3.4))
    d += elm.Resistor().at((0.5, 3.4)).to((2.0, 3.4)).label("2 $\\Omega$", loc="top")
    d += elm.Resistor().at((2.0, 0.0)).to((2.0, 3.4))
    d += elm.Label().at((2.62, 1.65)).label("6 $\\Omega$", fontsize=10)
    d += elm.Resistor().at((2.0, 3.4)).to((3.6, 3.4)).label("3 $\\Omega$", loc="top")
    d += elm.SourceV().at((3.6, 0.0)).to((3.6, 3.4))
    d += elm.Label().at((4.55, 1.7)).label("6 V", fontsize=10)
    d += elm.Dot().at((2.0, 3.4))
    d += elm.Label().at((2.0, 3.82)).label("A", fontsize=13)
    d += elm.Ground().at((0.0, 0.0))
    d += elm.Ground().at((2.0, 0.0))
    d += elm.Ground().at((3.6, 0.0))
    d += elm.Label().at((1.8, -1.15)).label("原电路：先列 KCL，再求开路电压", fontsize=10)

    # 右：对外等效为一条电压源串电阻支路。
    d += elm.SourceV().at((6.4, 0.0)).to((6.4, 3.4))
    d += elm.Label().at((5.45, 1.7)).label("7 V", fontsize=10)
    d += elm.Resistor().at((6.4, 3.4)).to((7.7, 3.4)).label("1 $\\Omega$", loc="top")
    d += elm.Line().at((7.7, 3.4)).to((8.4, 3.4))
    d += elm.Dot().at((8.4, 3.4))
    d += elm.Label().at((8.58, 3.4)).label("A", fontsize=13)
    d += elm.Ground().at((6.4, 0.0))
    d += elm.Label().at((7.4, -0.95)).label("戴维南等效", fontsize=10)
    d += elm.Label().at((7.4, -1.5)).label("$U_{oc}=7$ V，$R_{eq}=1\\ \\Omega$", fontsize=10)

    d += elm.Label().at((4.2, 5.0)).label("复杂网络对外电路，只表现为“电压源 + 内阻”", fontsize=11)

    return save_schemdraw(d, "1.13", "thevenin-node", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.13）：算例电路、方法流程、叠加、最大功率与 Y-Δ
# ---------------------------------------------------------------------------

import numpy as np

from common import save_dot
from primitives import (
    ACCENT,
    GREEN,
    GREY,
    ORANGE,
    PRIMARY,
    SECONDARY,
    SKY,
    circuit,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
)


def _node_voltage_example(output_dir: Path | None) -> Path:
    """走一遍：10 V-2 Ω、6 Ω 接地、6 V-3 Ω 三支路汇于 A。

    数值取自正文：U_A=7 V，I1=(10-7)/2=1.5 A 流入，I2=7/6=1.17 A 向下，I3=(7-6)/3=0.33 A 流出。
    """
    import schemdraw.elements as elm

    fig, (ax_c, ax_b) = panel_grid(2, width=4.6, height=3.1, width_ratios=[1.7, 1.0])

    def net(d):
        d += elm.SourceV().at((0.0, 0.0)).to((0.0, 2.3))
        d += elm.Line().at((0.0, 2.3)).to((0.45, 2.3))
        d += elm.Resistor().at((0.45, 2.3)).to((1.95, 2.3))
        d += elm.Dot().at((1.95, 2.3))
        d += elm.Resistor().at((1.95, 0.0)).to((1.95, 2.3))
        d += elm.Resistor().at((1.95, 2.3)).to((4.1, 2.3))
        d += elm.SourceV().at((4.1, 0.0)).to((4.1, 2.3))
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Ground().at((1.95, 0.0))
        d += elm.Ground().at((4.1, 0.0))

    circuit(ax_c, net, fontsize=9)
    ax_c.text(-1.08, 1.15, "10 V", ha="center", va="center", fontsize=9)
    ax_c.text(5.15, 1.15, "6 V", ha="center", va="center", fontsize=9)
    ax_c.text(1.2, 1.86, "2 $\\Omega$", ha="center", va="center", fontsize=9)
    ax_c.text(1.72, 0.45, "6 $\\Omega$", ha="right", va="center", fontsize=9)
    ax_c.text(3.0, 1.86, "3 $\\Omega$", ha="center", va="center", fontsize=9)

    # 节点电压
    ax_c.annotate("", xy=(1.95, 2.38), xytext=(1.95, 2.98),
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax_c.text(1.95, 3.05, "$U_A$ = 7 V", ha="center", va="bottom", fontsize=10, color=ORANGE)
    # 三条支路电流
    ax_c.annotate("", xy=(1.7, 2.56), xytext=(0.65, 2.56),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax_c.text(1.05, 2.63, "$I_1$ = 1.5 A", ha="center", va="bottom", fontsize=8.5, color=PRIMARY)
    ax_c.annotate("", xy=(2.35, 0.85), xytext=(2.35, 1.85),
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax_c.text(2.45, 1.35, "$I_2$=1.17 A", ha="left", va="center", fontsize=8.5, color=SECONDARY)
    ax_c.annotate("", xy=(3.4, 2.56), xytext=(2.2, 2.56),
                  arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.5))
    ax_c.text(2.8, 2.63, "$I_3$ = 0.33 A", ha="center", va="bottom", fontsize=8.5, color=ACCENT)
    ax_c.set_xlim(-1.75, 5.45)
    ax_c.set_ylim(-0.62, 3.5)
    ax_c.set_aspect("equal", adjustable="box")
    ax_c.set_title("电路：三条支路汇于节点 A（设地 0 V）", fontsize=10)

    # 右：KCL 平衡条，流入等于流出
    ax_b.barh(0.85, 1.5, height=0.34, color=PRIMARY, alpha=0.85)
    ax_b.text(0.75, 0.85, "$I_1$ = 1.5 A", ha="center", va="center", fontsize=8.5, color="white")
    ax_b.barh(0.3, 7.0 / 6.0, height=0.34, color=SECONDARY, alpha=0.85)
    ax_b.barh(0.3, 1.0 / 3.0, left=7.0 / 6.0, height=0.34, color=ACCENT, alpha=0.85)
    ax_b.text(7.0 / 12.0, 0.3, "$I_2$ = 1.17 A", ha="center", va="center", fontsize=8, color="white")
    ax_b.text(7.0 / 6.0 + 1.0 / 3.0 + 0.04, 0.3, "$I_3$ = 0.33 A", ha="left", va="center",
              fontsize=8, color="#333333")
    ax_b.set_yticks([0.85, 0.3])
    ax_b.set_yticklabels(["流入 A", "流出 A"])
    ax_b.set_xlim(0, 2.15)
    ax_b.set_ylim(-0.3, 1.22)
    ax_b.set_xticks([0, 0.5, 1.0, 1.5])
    ax_b.set_xlabel("电流 (A)")
    ax_b.grid(True, axis="x", ls="--")
    ax_b.set_title("KCL 校验：流入 = 流出", fontsize=10)

    fig.suptitle(
        "节点电压法算例：KCL  $(U_A-10)/2 + U_A/6 + (U_A-6)/3 = 0$  乘 6 得 $6U_A = 42$，$U_A = 7$ V",
        fontsize=10.5,
    )
    return save(fig, "1.13", "node-voltage-example", output_dir)


def _branch_current_steps(output_dir: Path | None) -> Path:
    """支路电流法四步流程：标方向 -> n-1 个 KCL -> b-n+1 个 KVL -> 联立求解。"""
    nodes = flow_nodes([
        ("s", "1. 标方向\n数出支路数 b、节点数 n\n给每条支路电流定参考方向", "start"),
        ("k", "2. 列 KCL\n选 n-1 个独立节点\n流入 = 流出", "box"),
        ("v", "3. 列 KVL\n选 b-n+1 个独立回路\n绕行一周电压和为零", "box"),
        ("e", "4. 联立求解\nb 个方程解出 b 个支路电流", "end"),
    ])
    edges = [("s", "k"), ("k", "v"), ("v", "e")]
    return save_dot(dot_graph(nodes, edges, rankdir="LR"), "1.13", "branch-current-steps", output_dir)


def _superposition(output_dir: Path | None) -> Path:
    """叠加定理三格：原电路 U_A=7 V = 10 V 单独作用 5 V + 6 V 单独作用 2 V。

    5 V 来自 10*(6||3)/(2+6||3)，2 V 来自 6*(6||2)/(3+6||2)，5+2=7 与正文一致。
    """
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=3.4, height=3.3)

    def build_net(left_src: bool, right_src: bool):
        def net(d):
            if left_src:
                d += elm.SourceV().at((0.0, 0.0)).to((0.0, 2.8))
            else:
                d += elm.Line().at((0.0, 0.0)).to((0.0, 2.8))
            d += elm.Line().at((0.0, 2.8)).to((0.4, 2.8))
            d += elm.Resistor().at((0.4, 2.8)).to((2.0, 2.8))
            d += elm.Dot().at((2.0, 2.8))
            d += elm.Resistor().at((2.0, 0.0)).to((2.0, 2.8))
            d += elm.Resistor().at((2.0, 2.8)).to((3.5, 2.8))
            if right_src:
                d += elm.SourceV().at((3.5, 0.0)).to((3.5, 2.8))
            else:
                d += elm.Line().at((3.5, 0.0)).to((3.5, 2.8))
            d += elm.Ground().at((0.0, 0.0))
            d += elm.Ground().at((2.0, 0.0))
            d += elm.Ground().at((3.5, 0.0))

        return net

    specs = [
        (True, True, "① 原电路\n两个电源同时作用", "$U_A$ = 7 V", ORANGE),
        (True, False, "② 10 V 单独作用\n6 V 电压源短路（换成导线）", "$U_A'$ = 5 V", PRIMARY),
        (False, True, "③ 6 V 单独作用\n10 V 电压源短路（换成导线）", "$U_A''$ = 2 V", ACCENT),
    ]
    for ax, (left_src, right_src, title, res, color) in zip(axes, specs):
        circuit(ax, build_net(left_src, right_src), fontsize=9)
        ax.text(-0.98, 1.4, "10 V" if left_src else "短路", ha="center", va="center", fontsize=8.5,
                color="#333333" if left_src else ORANGE)
        ax.text(4.48, 1.4, "6 V" if right_src else "短路", ha="center", va="center", fontsize=8.5,
                color="#333333" if right_src else ORANGE)
        ax.text(1.2, 2.34, "2 $\\Omega$", ha="center", va="center", fontsize=8.5)
        ax.text(1.6, 1.4, "6 $\\Omega$", ha="right", va="center", fontsize=8.5)
        ax.text(2.75, 2.34, "3 $\\Omega$", ha="center", va="center", fontsize=8.5)
        ax.set_xlim(-1.75, 5.25)
        ax.set_ylim(-1.1, 3.45)
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(title, fontsize=9.5)
        ax.text(1.75, -0.95, res, ha="center", va="center", fontsize=10, color=color)

    fig.suptitle(
        "叠加定理：$U_A = U_A' + U_A'' = 5 + 2 = 7$ V（电压源置零 = 短路，电流源置零 = 开路；功率不能叠加）",
        fontsize=10,
    )
    return save(fig, "1.13", "superposition", output_dir)


def _max_power_transfer(output_dir: Path | None) -> Path:
    """最大功率传输：U_oc=7 V、R_s=1 Ω 接负载 R_L，P_L 在 R_L=R_s 处达峰 12.25 W。"""
    import schemdraw.elements as elm

    fig, (ax_c, ax) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.0, 1.5])

    def net(d):
        d += elm.SourceV().at((0.0, 0.0)).to((0.0, 2.6))
        d += elm.Line().at((0.0, 2.6)).to((0.4, 2.6))
        d += elm.Resistor().at((0.4, 2.6)).to((1.6, 2.6))
        d += elm.Line().at((1.6, 2.6)).to((2.6, 2.6))
        d += elm.Dot().at((2.6, 2.6))
        d += elm.Resistor().at((2.6, 0.0)).to((2.6, 2.6))
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Ground().at((2.6, 0.0))

    circuit(ax_c, net, fontsize=9)
    ax_c.text(-0.75, 1.3, "$U_{oc}$\n= 7 V", ha="center", va="center", fontsize=9)
    ax_c.text(1.0, 2.95, "$R_s$ = 1 $\\Omega$", ha="center", va="center", fontsize=9)
    ax_c.text(2.95, 1.3, "$R_L$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax_c.set_xlim(-1.75, 3.55)
    ax_c.set_ylim(-0.7, 3.4)
    ax_c.set_aspect("equal", adjustable="box")
    ax_c.set_title("戴维南等效接负载：7 V 串 1 $\\Omega$", fontsize=10)

    x = np.linspace(0.02, 6.0, 400)
    P = 49.0 * x / (1.0 + x) ** 2  # U_oc=7 V、R_s=1 Ω，横轴为 R_L/R_s
    ax.plot(x, P, color=PRIMARY, lw=2.0, label="$P_L = U_{oc}^2 R_L/(R_s+R_L)^2$")
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.plot([1.0], [12.25], "o", color=SECONDARY, ms=6)
    ax.plot([0.5, 2.0], [49.0 * 0.5 / 2.25, 49.0 * 2.0 / 9.0], "o", color=GREY, ms=4)
    ax.annotate("$R_L = R_s = 1$ $\\Omega$\n$P_{L,\\max} = 7^2/(4\\times1) = 12.25$ W",
                xy=(1.0, 12.25), xytext=(1.7, 13.1), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("偏小或偏大功率都下降：\n$R_L/R_s$ = 0.5 与 2 时同为 10.9 W",
                xy=(2.0, 10.89), xytext=(2.4, 6.2), fontsize=8.5, color="#555555",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
    ax.text(3.1, 1.6, "负载太小（近短路）\n或太大（近开路），功率趋近 0", ha="center", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 16)
    ax.set_xticks([0, 1, 2, 3, 4, 5, 6])
    ax.set_xlabel("负载电阻与内阻之比 $R_L/R_s$")
    ax.set_ylabel("负载功率 $P_L$ (W)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("负载功率在 $R_L=R_s$ 处最大", fontsize=10)
    return save(fig, "1.13", "max-power-transfer", output_dir)


def _kcl_closed_surface(output_dir: Path | None) -> Path:
    """KCL 的物理本质：电荷守恒，对节点成立，对任意闭合面也成立（2 A + 1 A = 3 A）。"""
    import matplotlib.patches as mp

    fig, (ax_n, ax_s) = panel_grid(2, width=4.2, height=3.4)

    # 左：单个节点，两进一出
    ax_n.plot([0], [0], "o", color="#333333", ms=7)
    ax_n.annotate("", xy=(-0.12, 0), xytext=(-1.7, 0),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax_n.annotate("", xy=(0, -0.12), xytext=(0, -1.4),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax_n.annotate("", xy=(1.7, 0), xytext=(0.12, 0),
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax_n.text(-0.95, 0.18, "2 A", ha="center", fontsize=10, color=PRIMARY)
    ax_n.text(0.14, -0.78, "1 A", ha="left", fontsize=10, color=PRIMARY)
    ax_n.text(0.95, 0.18, "3 A", ha="center", fontsize=10, color=SECONDARY)
    ax_n.text(0.0, -1.85, "流入 2 A + 1 A = 流出 3 A", ha="center", fontsize=9.5, color="#333333")
    ax_n.set_xlim(-2.0, 2.0)
    ax_n.set_ylim(-2.15, 1.15)
    ax_n.set_aspect("equal", adjustable="box")
    ax_n.axis("off")
    ax_n.set_title("① 对一个节点：流入 = 流出", fontsize=10)

    # 右：把任意一块电路圈成闭合面
    ax_s.add_patch(mp.FancyBboxPatch((0.5, -1.0), 2.0, 2.0, boxstyle="round,pad=0.12,rounding_size=0.35",
                                     fc="#FFF4E0", ec=ORANGE, lw=1.4, ls="--", alpha=0.9))
    ax_s.annotate("", xy=(0.92, 0.45), xytext=(-1.6, 0.45),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax_s.annotate("", xy=(0.92, -0.45), xytext=(-1.6, -0.45),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax_s.annotate("", xy=(3.5, 0.0), xytext=(2.1, 0.0),
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax_s.text(-1.15, 0.62, "2 A", ha="center", fontsize=10, color=PRIMARY)
    ax_s.text(-1.15, -0.28, "1 A", ha="center", fontsize=10, color=PRIMARY)
    ax_s.text(2.85, 0.18, "3 A", ha="center", fontsize=10, color=SECONDARY)
    ax_s.text(1.5, 0.0, "圈内电荷\n无处堆积", ha="center", va="center", fontsize=8.5, color=ORANGE)
    ax_s.text(1.0, -1.85, "穿进闭合面的电流 = 穿出闭合面的电流", ha="center", fontsize=9.5, color="#333333")
    ax_s.set_xlim(-1.85, 3.7)
    ax_s.set_ylim(-2.15, 1.15)
    ax_s.set_aspect("equal", adjustable="box")
    ax_s.axis("off")
    ax_s.set_title("② 对任意闭合面（KCL 的推广）", fontsize=10)

    fig.suptitle("KCL 的物理本质是电荷守恒：电荷不能在节点或闭合面内堆积", fontsize=10.5)
    return save(fig, "1.13", "kcl-closed-surface", output_dir)


def _kvl_conservative_loop(output_dir: Path | None) -> Path:
    """KVL 的物理本质：保守场绕一圈净变化为零；绕山类比与电路回路对照。"""
    import schemdraw.elements as elm

    fig, (ax_p, ax_c) = panel_grid(2, width=4.3, height=3.5)

    # 左：绕山一圈的海拔剖面，起点与终点同高
    x = np.linspace(0, 10, 400)
    h = 2.2 * np.sin(np.pi * x / 10.0)
    ax_p.plot(x, h, color=PRIMARY, lw=2.0)
    ax_p.fill_between(x, 0, h, color=SKY, alpha=0.25)
    ax_p.axhline(0, color=GREY, lw=0.8)
    ax_p.plot([0, 10], [0, 0], "o", color=SECONDARY, ms=5)
    ax_p.annotate("上坡（升）", xy=(2.5, 2.0), xytext=(0.6, 2.35), fontsize=9, color=GREEN,
                  arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax_p.annotate("下坡（降）", xy=(7.5, 2.0), xytext=(7.0, 2.55), fontsize=9, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_p.text(0.0, -0.42, "起点", ha="center", fontsize=9, color=SECONDARY)
    ax_p.text(10.0, -0.42, "回到起点", ha="center", fontsize=9, color=SECONDARY)
    ax_p.text(5.0, 1.0, "总上升 = 总下降\n净高度变化 = 0", ha="center", fontsize=9, color="#333333")
    ax_p.set_xlim(-0.7, 10.7)
    ax_p.set_ylim(-0.75, 2.95)
    ax_p.set_yticks([0, 1, 2])
    ax_p.set_xticks([])
    ax_p.set_ylabel("海拔高度")
    ax_p.set_xlabel("沿路线走过的距离")
    ax_p.grid(True, ls="--")
    ax_p.set_title("绕山一圈：上升与下降相抵", fontsize=10)

    # 右：电路回路，绕行一周电压升与电压降相抵
    def loop(d):
        d += elm.SourceV().at((0.0, 0.0)).to((0.0, 2.2))
        d += elm.Line().at((0.0, 2.2)).to((0.4, 2.2))
        d += elm.Resistor().at((0.4, 2.2)).to((1.6, 2.2))
        d += elm.Line().at((1.6, 2.2)).to((2.2, 2.2))
        d += elm.Resistor().at((2.2, 0.0)).to((2.2, 2.2))
        d += elm.Line().at((2.2, 0.0)).to((0.0, 0.0))

    circuit(ax_c, loop, fontsize=9)
    from matplotlib.patches import FancyArrowPatch

    start = (1.05 + 0.35 * np.cos(np.deg2rad(210)), 1.25 + 0.35 * np.sin(np.deg2rad(210)))
    end = (1.05 + 0.35 * np.cos(np.deg2rad(30)), 1.25 + 0.35 * np.sin(np.deg2rad(30)))
    ax_c.add_patch(FancyArrowPatch(start, end, connectionstyle="arc3,rad=-1.0", arrowstyle="-|>",
                                   mutation_scale=11, color=ORANGE, lw=1.4))
    ax_c.text(1.62, 0.62, "顺时针", ha="center", va="center", fontsize=8.5, color=ORANGE)
    ax_c.text(-0.62, 1.1, "$E$", ha="center", va="center", fontsize=11)
    ax_c.text(0.45, 1.62, "$+E$", ha="left", va="center", fontsize=9, color=GREEN)
    ax_c.text(1.0, 2.62, "$R_1$", ha="center", va="center", fontsize=9.5)
    ax_c.text(1.0, 1.76, "$-IR_1$", ha="center", va="center", fontsize=9, color=ORANGE)
    ax_c.text(1.85, 1.1, "$R_2$", ha="right", va="center", fontsize=9.5)
    ax_c.text(2.62, 1.1, "$-IR_2$", ha="left", va="center", fontsize=9, color=ORANGE)
    ax_c.text(1.1, -0.72, "顺时针绕一圈：$+E - IR_1 - IR_2 = 0$", ha="center", fontsize=9, color="#333333")
    ax_c.text(1.1, -1.12, "即 $E = IR_1 + IR_2$：升压 = 降压", ha="center", fontsize=9, color=PRIMARY)
    ax_c.set_xlim(-1.0, 3.3)
    ax_c.set_ylim(-1.45, 2.85)
    ax_c.set_aspect("equal", adjustable="box")
    ax_c.set_title("电路：绕行一周，电压升与电压降相抵", fontsize=10)

    fig.suptitle("KVL 的物理本质是能量守恒（保守场）：绕一圈回到原点，净变化为零", fontsize=10.5)
    return save(fig, "1.13", "kvl-conservative-loop", output_dir)


def _branch_current_example(output_dir: Path | None) -> Path:
    """支路电流法示例：两节点三支路电路（10 V-2 Ω、6 Ω 接地、6 V-3 Ω），1 个 KCL + 2 个 KVL。"""
    import schemdraw.elements as elm
    from matplotlib.patches import FancyArrowPatch

    fig, (ax,) = panel_grid(1, width=7.2, height=4.4)

    def net(d):
        d += elm.SourceV().at((0.0, 0.0)).to((0.0, 2.6))
        d += elm.Line().at((0.0, 2.6)).to((0.4, 2.6))
        d += elm.Resistor().at((0.4, 2.6)).to((2.5, 2.6))
        d += elm.Dot().at((2.5, 2.6))
        d += elm.Resistor().at((2.5, 0.0)).to((2.5, 2.6))
        d += elm.Resistor().at((2.5, 2.6)).to((4.2, 2.6))
        d += elm.SourceV().at((4.2, 0.0)).to((4.2, 2.6))
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Ground().at((2.5, 0.0))
        d += elm.Ground().at((4.2, 0.0))

    circuit(ax, net, fontsize=9)
    ax.text(-1.02, 1.3, "10 V", ha="center", va="center", fontsize=9)
    ax.text(5.2, 1.3, "6 V", ha="center", va="center", fontsize=9)
    ax.text(1.45, 2.16, "2 $\\Omega$", ha="center", va="center", fontsize=9)
    ax.text(2.24, 1.3, "6 $\\Omega$", ha="right", va="center", fontsize=9)
    ax.text(3.35, 2.16, "3 $\\Omega$", ha="center", va="center", fontsize=9)
    ax.text(2.62, 2.95, "A", ha="left", va="center", fontsize=11)

    # 三条支路电流的参考方向
    ax.annotate("", xy=(2.1, 2.86), xytext=(0.6, 2.86),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(1.35, 2.94, "$I_1$", ha="center", va="bottom", fontsize=10, color=PRIMARY)
    ax.annotate("", xy=(2.25, 1.0), xytext=(2.25, 2.0),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax.text(2.25, 2.08, "$I_2$", ha="center", va="bottom", fontsize=10, color=SECONDARY)
    ax.annotate("", xy=(3.95, 2.86), xytext=(2.85, 2.86),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.5))
    ax.text(3.4, 2.94, "$I_3$", ha="center", va="bottom", fontsize=10, color=ACCENT)

    # 两个独立回路的绕行方向（顺时针）
    for cx, cy, color, name in ((1.25, 1.3, ORANGE, "回路 1"), (3.35, 1.3, GREEN, "回路 2")):
        r = 0.58
        start = (cx + r * np.cos(np.deg2rad(215)), cy + r * np.sin(np.deg2rad(215)))
        end = (cx + r * np.cos(np.deg2rad(35)), cy + r * np.sin(np.deg2rad(35)))
        ax.add_patch(FancyArrowPatch(start, end, connectionstyle="arc3,rad=-1.0", arrowstyle="-|>",
                                     mutation_scale=11, color=color, lw=1.4))
        ax.text(cx, cy, name, ha="center", va="center", fontsize=8.5, color=color)

    ax.text(1.9, -1.3,
            "b = 3 条支路，n = 2 个节点：1 个 KCL（节点 A）+ 2 个 KVL（回路 1、回路 2）= 3 个方程",
            ha="center", fontsize=9, color="#333333")
    ax.text(1.9, -1.72, "解出三个支路电流：$I_1 = I_2 + I_3$，再由两个回路各列一个 KVL",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(-1.7, 5.6)
    ax.set_ylim(-2.05, 3.7)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title("两节点三支路电路：标电流方向，选 1 个节点和 2 个独立回路", fontsize=10)
    return save(fig, "1.13", "branch-current-example", output_dir)


def _ydelta_bridge(output_dir: Path | None) -> Path:
    """电桥化简三格：桥式电路 -> 把 R1、R3、R5 组成的 Δ 换成 Y -> 串并联化简。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=3.8, height=3.7)

    def source_path(d):
        d += elm.Line().at((0.0, 0.7)).to((0.0, -0.35))
        d += elm.Line().at((0.0, -0.35)).to((1.0, -0.35))
        d += elm.SourceV().at((1.0, -0.35)).right().length(1.8)
        d += elm.Line().at((2.8, -0.35)).to((3.8, -0.35))
        d += elm.Line().at((3.8, -0.35)).to((3.8, 0.7))

    def bridge(d):
        d += elm.Line().at((0.0, 2.7)).to((0.0, 0.7))
        d += elm.Line().at((3.8, 2.7)).to((3.8, 0.7))
        d += elm.Resistor().at((0.0, 2.7)).to((1.9, 2.7))
        d += elm.Resistor().at((1.9, 2.7)).to((3.8, 2.7))
        d += elm.Resistor().at((0.0, 0.7)).to((1.9, 0.7))
        d += elm.Resistor().at((1.9, 0.7)).to((3.8, 0.7))
        d += elm.Resistor().at((1.9, 2.7)).to((1.9, 0.7))
        d += elm.Dot().at((1.9, 2.7))
        d += elm.Dot().at((1.9, 0.7))
        d += elm.Dot().at((0.0, 0.7))
        d += elm.Dot().at((3.8, 0.7))
        source_path(d)

    def replaced(d):
        d += elm.Line().at((0.0, 2.7)).to((0.0, 0.7))
        d += elm.Line().at((3.8, 2.7)).to((3.8, 0.7))
        d += elm.Resistor().at((0.0, 1.7)).to((1.15, 1.7))
        d += elm.Resistor().at((1.15, 1.7)).to((1.9, 2.7))
        d += elm.Resistor().at((1.15, 1.7)).to((1.9, 0.7))
        d += elm.Dot().at((1.15, 1.7))
        d += elm.Resistor().at((1.9, 2.7)).to((3.8, 2.7))
        d += elm.Resistor().at((1.9, 0.7)).to((3.8, 0.7))
        d += elm.Dot().at((1.9, 2.7))
        d += elm.Dot().at((1.9, 0.7))
        d += elm.Dot().at((0.0, 0.7))
        d += elm.Dot().at((3.8, 0.7))
        source_path(d)

    def simplified(d):
        d += elm.Line().at((0.0, 2.7)).to((0.0, 0.7))
        d += elm.Line().at((3.8, 2.7)).to((3.8, 0.7))
        d += elm.Resistor().at((0.0, 1.7)).to((1.15, 1.7))
        d += elm.Dot().at((1.15, 1.7))
        d += elm.Line().at((1.15, 1.7)).to((1.15, 2.7))
        d += elm.Resistor().at((1.15, 2.7)).to((2.22, 2.7))
        d += elm.Resistor().at((2.22, 2.7)).to((3.3, 2.7))
        d += elm.Line().at((3.3, 2.7)).to((3.3, 1.7))
        d += elm.Line().at((1.15, 1.7)).to((1.15, 0.7))
        d += elm.Resistor().at((1.15, 0.7)).to((2.22, 0.7))
        d += elm.Resistor().at((2.22, 0.7)).to((3.3, 0.7))
        d += elm.Line().at((3.3, 0.7)).to((3.3, 1.7))
        d += elm.Dot().at((3.3, 1.7))
        d += elm.Line().at((3.3, 1.7)).to((3.8, 1.7))
        d += elm.Dot().at((0.0, 0.7))
        d += elm.Dot().at((3.8, 0.7))
        source_path(d)

    circuit(axes[0], bridge, fontsize=9)
    axes[0].text(0.95, 3.02, "$R_1$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[0].text(2.85, 3.02, "$R_2$", ha="center", va="center", fontsize=9)
    axes[0].text(0.95, 0.38, "$R_3$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[0].text(2.85, 0.38, "$R_4$", ha="center", va="center", fontsize=9)
    axes[0].text(2.2, 1.7, "$R_5$", ha="left", va="center", fontsize=9, color=ORANGE)
    axes[0].text(3.0, -0.35, "$U$", ha="left", va="center", fontsize=9)
    axes[0].text(1.9, -1.55, "橙色三只（$R_1$、$R_3$、$R_5$）组成一个 Δ", ha="center", fontsize=8.5, color=ORANGE)
    axes[0].set_xlim(-0.85, 4.6)
    axes[0].set_ylim(-1.9, 3.3)
    axes[0].set_aspect("equal", adjustable="box")
    axes[0].set_title("① 桥式电路：没有串并联关系", fontsize=9.5)

    circuit(axes[1], replaced, fontsize=9)
    axes[1].text(0.57, 1.98, "$R_a$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[1].text(1.25, 2.5, "$R_b$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[1].text(1.25, 0.9, "$R_c$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[1].text(2.85, 3.02, "$R_2$", ha="center", va="center", fontsize=9)
    axes[1].text(2.85, 0.38, "$R_4$", ha="center", va="center", fontsize=9)
    axes[1].text(3.0, -0.35, "$U$", ha="left", va="center", fontsize=9)
    axes[1].text(1.9, -1.55, "Δ 换成 Y：三臂 $R_a$、$R_b$、$R_c$ 汇于新节点", ha="center", fontsize=8.5, color=ORANGE)
    axes[1].set_xlim(-0.85, 4.6)
    axes[1].set_ylim(-1.9, 3.3)
    axes[1].set_aspect("equal", adjustable="box")
    axes[1].set_title("② Δ 变 Y", fontsize=9.5)

    circuit(axes[2], simplified, fontsize=9)
    axes[2].text(0.57, 1.98, "$R_a$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[2].text(1.68, 3.02, "$R_b$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[2].text(2.76, 3.02, "$R_2$", ha="center", va="center", fontsize=9)
    axes[2].text(1.68, 0.38, "$R_c$", ha="center", va="center", fontsize=9, color=ORANGE)
    axes[2].text(2.76, 0.38, "$R_4$", ha="center", va="center", fontsize=9)
    axes[2].text(3.0, -0.35, "$U$", ha="left", va="center", fontsize=9)
    axes[2].text(1.9, -1.55, "$R_{eq} = R_a + [(R_b+R_2) \\parallel (R_c+R_4)]$", ha="center",
                 fontsize=8.5, color=GREEN)
    axes[2].set_xlim(-0.85, 4.6)
    axes[2].set_ylim(-1.9, 3.3)
    axes[2].set_aspect("equal", adjustable="box")
    axes[2].set_title("③ 串并联化简", fontsize=9.5)

    fig.suptitle("桥式电路的化简：先把 Δ 换成 Y，剩下就是串并联", fontsize=10.5)
    return save(fig, "1.13", "ydelta-bridge", output_dir)


def _ydelta_labels(output_dir: Path | None) -> Path:
    """Δ 与 Y 的标号对照：R_a 来自接在 a 点的两条边 R_ab、R_ca；对称时 R_Y = R_Δ/3。"""
    fig, (ax_d, ax_y) = panel_grid(2, width=3.7, height=3.5)

    a, b, c = (0.0, 1.5), (-1.25, -0.95), (1.25, -0.95)
    ax_d.plot([a[0], b[0]], [a[1], b[1]], color=ORANGE, lw=2.2)
    ax_d.plot([a[0], c[0]], [a[1], c[1]], color=ORANGE, lw=2.2)
    ax_d.plot([b[0], c[0]], [b[1], c[1]], color=GREY, lw=2.2)
    for pt in (a, b, c):
        ax_d.plot([pt[0]], [pt[1]], "o", color="#333333", ms=6)
    ax_d.text(0.0, 1.72, "a", ha="center", va="center", fontsize=12)
    ax_d.text(-1.45, -1.1, "b", ha="center", va="center", fontsize=12)
    ax_d.text(1.45, -1.1, "c", ha="center", va="center", fontsize=12)
    ax_d.text(-1.0, 0.44, "$R_{ab}$", ha="center", va="center", fontsize=10, color=ORANGE)
    ax_d.text(1.0, 0.44, "$R_{ca}$", ha="center", va="center", fontsize=10, color=ORANGE)
    ax_d.text(0.0, -1.36, "$R_{bc}$", ha="center", va="center", fontsize=10, color="#555555")
    ax_d.text(0.0, -1.9, "橙色两条边都接在 a 点", ha="center", fontsize=8.5, color=ORANGE)
    ax_d.set_xlim(-1.95, 1.95)
    ax_d.set_ylim(-2.3, 2.0)
    ax_d.set_aspect("equal", adjustable="box")
    ax_d.axis("off")
    ax_d.set_title("Δ 形：三条边 $R_{ab}$、$R_{bc}$、$R_{ca}$", fontsize=10)
    ax_d.text(1.03, 0.55, "$\\to$", transform=ax_d.transAxes, ha="center", va="center",
              fontsize=20, color="#333333")

    o = (0.0, 0.0)
    ya, yb, yc = (0.0, 1.5), (-1.15, -0.9), (1.15, -0.9)
    ax_y.plot([o[0], ya[0]], [o[1], ya[1]], color=ORANGE, lw=2.2)
    ax_y.plot([o[0], yb[0]], [o[1], yb[1]], color="#333333", lw=2.2)
    ax_y.plot([o[0], yc[0]], [o[1], yc[1]], color="#333333", lw=2.2)
    for pt in (o, ya, yb, yc):
        ax_y.plot([pt[0]], [pt[1]], "o", color="#333333", ms=6)
    ax_y.text(0.0, 1.72, "a", ha="center", va="center", fontsize=12)
    ax_y.text(-1.35, -1.1, "b", ha="center", va="center", fontsize=12)
    ax_y.text(1.35, -1.1, "c", ha="center", va="center", fontsize=12)
    ax_y.text(0.2, 0.78, "$R_a$", ha="left", va="center", fontsize=10, color=ORANGE)
    ax_y.text(-0.72, -0.3, "$R_b$", ha="right", va="center", fontsize=10)
    ax_y.text(0.72, -0.3, "$R_c$", ha="left", va="center", fontsize=10)
    ax_y.text(0.0, -1.62, "$R_a = R_{ab}R_{ca}/(R_{ab}+R_{bc}+R_{ca})$", ha="center", fontsize=9)
    ax_y.text(0.0, -2.05, "其余两臂轮换下标；三边相等时 $R_Y = R_\\Delta/3$", ha="center", fontsize=8.5)
    ax_y.set_xlim(-1.95, 1.95)
    ax_y.set_ylim(-2.3, 2.0)
    ax_y.set_aspect("equal", adjustable="box")
    ax_y.axis("off")
    ax_y.set_title("Y 形：三条臂 $R_a$、$R_b$、$R_c$", fontsize=10)

    fig.suptitle("Δ 变 Y：每条臂 = 接在该节点的两条边相乘 ÷ 三边之和", fontsize=10.5)
    return save(fig, "1.13", "ydelta-labels", output_dir)


def _ydelta_symmetric(output_dir: Path | None) -> Path:
    """对称情况：9 Ω 的 Δ 等效于 3 Ω 的 Y，任意两端看进去都是 6 Ω。"""
    fig, (ax_d, ax_y) = panel_grid(2, width=3.7, height=3.4)

    a, b, c = (0.0, 1.5), (-1.25, -0.95), (1.25, -0.95)
    for p, q in ((a, b), (b, c), (c, a)):
        ax_d.plot([p[0], q[0]], [p[1], q[1]], color=PRIMARY, lw=2.2)
    for pt in (a, b, c):
        ax_d.plot([pt[0]], [pt[1]], "o", color="#333333", ms=6)
    ax_d.text(0.0, 1.72, "a", ha="center", va="center", fontsize=12)
    ax_d.text(-1.45, -1.1, "b", ha="center", va="center", fontsize=12)
    ax_d.text(1.45, -1.1, "c", ha="center", va="center", fontsize=12)
    ax_d.text(-1.0, 0.44, "9 $\\Omega$", ha="center", va="center", fontsize=10)
    ax_d.text(1.0, 0.44, "9 $\\Omega$", ha="center", va="center", fontsize=10)
    ax_d.text(0.0, -1.36, "9 $\\Omega$", ha="center", va="center", fontsize=10)
    ax_d.text(0.0, -1.9, "从 a、b 两端看：$9 \\parallel (9+9) = 6$ $\\Omega$", ha="center", fontsize=9,
              color=SECONDARY)
    ax_d.set_xlim(-1.95, 1.95)
    ax_d.set_ylim(-2.1, 2.0)
    ax_d.set_aspect("equal", adjustable="box")
    ax_d.axis("off")
    ax_d.set_title("Δ 形：三边都是 9 $\\Omega$", fontsize=10)

    o = (0.0, 0.0)
    ya, yb, yc = (0.0, 1.5), (-1.15, -0.9), (1.15, -0.9)
    for p in (ya, yb, yc):
        ax_y.plot([o[0], p[0]], [o[1], p[1]], color=ACCENT, lw=2.2)
    for pt in (o, ya, yb, yc):
        ax_y.plot([pt[0]], [pt[1]], "o", color="#333333", ms=6)
    ax_y.text(0.0, 1.72, "a", ha="center", va="center", fontsize=12)
    ax_y.text(-1.35, -1.1, "b", ha="center", va="center", fontsize=12)
    ax_y.text(1.35, -1.1, "c", ha="center", va="center", fontsize=12)
    ax_y.text(0.2, 0.78, "3 $\\Omega$", ha="left", va="center", fontsize=10)
    ax_y.text(-0.72, -0.3, "3 $\\Omega$", ha="right", va="center", fontsize=10)
    ax_y.text(0.72, -0.3, "3 $\\Omega$", ha="left", va="center", fontsize=10)
    ax_y.text(0.0, -1.9, "从 a、b 两端看：$3 + 3 = 6$ $\\Omega$", ha="center", fontsize=9, color=SECONDARY)
    ax_y.set_xlim(-1.95, 1.95)
    ax_y.set_ylim(-2.1, 2.0)
    ax_y.set_aspect("equal", adjustable="box")
    ax_y.axis("off")
    ax_y.set_title("Y 形：三臂都是 3 $\\Omega$", fontsize=10)

    fig.suptitle("对称情况：$R_\\Delta = 3R_Y$，9 $\\Omega$ 的 Δ 与 3 $\\Omega$ 的 Y 对外等效", fontsize=10.5)
    return save(fig, "1.13", "ydelta-symmetric", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _thevenin(output_dir),
        _node_voltage_example(output_dir),
        _branch_current_steps(output_dir),
        _superposition(output_dir),
        _max_power_transfer(output_dir),
        _kcl_closed_surface(output_dir),
        _kvl_conservative_loop(output_dir),
        _branch_current_example(output_dir),
        _ydelta_bridge(output_dir),
        _ydelta_labels(output_dir),
        _ydelta_symmetric(output_dir),
    ]
