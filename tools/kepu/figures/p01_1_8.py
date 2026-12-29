"""1.8 串联与并联：等效电阻与分流比。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.8"]


def _equivalent_divider(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    r1 = 1.0  # kΩ
    r2 = np.logspace(-1.0, 1.0, 300)  # 0.1 到 10 kΩ
    series = r1 + r2
    parallel = r1 * r2 / (r1 + r2)

    fig, (ax_r, ax_i) = plt.subplots(1, 2, figsize=(8.8, 3.8))

    ax_r.semilogx(r2, series, color=PRIMARY, label=r"串联：$R_1+R_2$")
    ax_r.semilogx(r2, parallel, color=SECONDARY, label=r"并联：$R_1R_2/(R_1+R_2)$")
    ax_r.axhline(r1, color=OKABE_ITO["grey"], ls=":", lw=1.0, label=r"$R_1=1\,\mathrm{k\Omega}$")
    ax_r.set_xlim(0.1, 10)
    ax_r.set_ylim(0, 12)
    ax_r.set_xticks([0.1, 1.0, 10.0])
    ax_r.set_xticklabels(["0.1", "1", "10"])
    ax_r.set_xlabel(r"$R_2$ (kΩ)")
    ax_r.set_ylabel("等效电阻 (kΩ)")
    ax_r.set_title("串联越加越大，并联总小于最小支路")
    ax_r.grid(True, linestyle="--")
    ax_r.legend(loc="upper left", fontsize=9)

    ratio = r2 / r1
    fraction_r1 = ratio / (1.0 + ratio)
    fraction_r2 = 1.0 / (1.0 + ratio)
    ax_i.semilogx(ratio, fraction_r1, color=PRIMARY, label=r"$I_1/I$（$R_1$ 支路）")
    ax_i.semilogx(ratio, fraction_r2, color=SECONDARY, label=r"$I_2/I$（$R_2$ 支路）")
    ax_i.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_i.axhline(0.5, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_i.annotate(
        r"$R_2=R_1$ 时平分",
        xy=(1.0, 0.5),
        xytext=(1.4, 0.35),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax_i.text(4.0, 0.93, r"$I_1/I$（$R_1$ 支路）", color=PRIMARY, fontsize=9)
    ax_i.text(4.0, 0.04, r"$I_2/I$（$R_2$ 支路）", color=SECONDARY, fontsize=9)
    ax_i.set_xlim(0.1, 10)
    ax_i.set_ylim(0, 1.0)
    ax_i.set_xticks([0.1, 1.0, 10.0])
    ax_i.set_xticklabels(["0.1", "1", "10"])
    ax_i.set_xlabel(r"$R_2/R_1$")
    ax_i.set_ylabel("电流占比")
    ax_i.set_title("分流：电阻越小，分到的电流越大")
    ax_i.grid(True, linestyle="--")

    fig.suptitle("串联分压、并联分流：等效电阻与电流分配")
    fig.tight_layout()
    return save_svg(fig, "1.8", "series-parallel-equivalent", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.8）：公式配图
# ---------------------------------------------------------------------------

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, circuit, dot_graph, panel_grid, save


def _series_potential(output_dir: Path | None) -> Path:
    """串联：一条路电流相同，电势沿回路一阶阶下降。

    取值依据：正文算例，U=10 V，R1=2 kΩ、R2=3 kΩ，I=2 mA，U1=4 V、U2=6 V。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.15, 1.0])

    def loop(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U=10$ V", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.5, 1.8))
        d += elm.Resistor().at((0.5, 1.8)).right().length(1.8).label("$R_1=2$ kΩ\n$U_1=4$ V", loc="bottom")
        d += elm.Dot().at((2.3, 1.8))
        d += elm.Resistor().at((2.3, 1.8)).right().length(1.8).label("$R_2=3$ kΩ\n$U_2=6$ V", loc="bottom")
        d += elm.Line().at((4.1, 1.8)).to((4.6, 1.8))
        d += elm.Line().at((4.6, 1.8)).to((4.6, 0))
        d += elm.Line().at((4.6, 0)).to((0, 0))

    circuit(ax1, loop)
    for x0, x1 in ((0.1, 0.45), (1.95, 2.25), (4.15, 4.55)):
        ax1.annotate("", xy=(x1, 2.28), xytext=(x0, 2.28),
                     arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8, mutation_scale=12))
    ax1.text(2.3, 2.42, "$I=2$ mA 处处相同", ha="center", fontsize=9, color=PRIMARY)
    ax1.set_xlim(-1.0, 5.0)
    ax1.set_ylim(-1.1, 3.0)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("串联回路：只有一条路，电流箭头一样粗", fontsize=10)

    xs = [0.0, 0.4, 1.4, 2.4, 2.8]
    ys = [10.0, 10.0, 6.0, 0.0, 0.0]
    ax2.plot(xs, ys, color=PRIMARY, lw=2.0)
    for x in (0.4, 1.4, 2.4):
        ax2.axvline(x, color=GREY, ls=":", lw=0.8)
    for y in (0, 6, 10):
        ax2.axhline(y, color=GREY, ls=":", lw=0.8)
    ax2.annotate("R1 段：降 $U_1=IR_1=4$ V", xy=(0.9, 8.0), xytext=(0.05, 11.2), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("R2 段：降 $U_2=IR_2=6$ V", xy=(1.9, 3.0), xytext=(0.55, 1.2), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(-0.2, 3.15)
    ax2.set_ylim(-1.2, 12.2)
    ax2.set_xticks([0.2, 0.9, 1.9, 2.6], ["电源 +", "$R_1$ 段", "$R_2$ 段", "回电源 -"])
    ax2.set_yticks([0, 6, 10], ["0", "6", "10"])
    ax2.set_xlabel("沿回路的位置")
    ax2.set_ylabel("电势 (V)")
    ax2.set_title("电势阶梯：$10=4+6$ V", fontsize=10)
    fig.suptitle("串联分压：电流处处相等，电压按电阻分摊")
    return save(fig, "1.8", "series-potential-stairs", output_dir)


def _series_field_density(output_dir: Path | None) -> Path:
    """串联微观解释：同一电流密度 J 下，电阻率越大，电场 E=ρJ 越强、压降越大。

    取值依据：两段导体长度、截面相同，ρ2=3ρ1（对应 2 kΩ 与 3 kΩ 的定性关系），
    所以 E2=3E1、U2=3U1；图中电场线密度 6 条对 2 条表示 E 的 3 倍关系。
    """
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    y0, h = 1.35, 1.5
    ax.add_patch(mp.Rectangle((0.7, y0), 2.1, h, fc=SKY, alpha=0.18, ec=GREY, lw=1.2))
    ax.add_patch(mp.Rectangle((4.1, y0), 2.1, h, fc=ORANGE, alpha=0.18, ec=GREY, lw=1.2))
    ax.plot([0.1, 0.7], [y0 + h / 2, y0 + h / 2], color="black", lw=1.4)
    ax.plot([2.8, 4.1], [y0 + h / 2, y0 + h / 2], color="black", lw=1.4)
    ax.plot([6.2, 6.8], [y0 + h / 2, y0 + h / 2], color="black", lw=1.4)
    ax.annotate("", xy=(6.75, y0 + h + 0.62), xytext=(0.15, y0 + h + 0.62),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8, mutation_scale=14))
    ax.text(3.45, y0 + h + 0.78, "同一电流 $I$，同一截面 $S$ $\\to$ $J=I/S$ 相同", ha="center", fontsize=9, color=PRIMARY)
    for yy in (y0 + h * 0.32, y0 + h * 0.68):
        ax.annotate("", xy=(2.62, yy), xytext=(0.88, yy),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4, mutation_scale=11))
    for yy in np.linspace(y0 + h * 0.16, y0 + h * 0.84, 6):
        ax.annotate("", xy=(6.02, yy), xytext=(4.28, yy),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4, mutation_scale=11))
    ax.text(1.75, y0 + h + 0.24, "低电阻率（小电阻）", ha="center", fontsize=9, color="#333333")
    ax.text(5.15, y0 + h + 0.24, "高电阻率（大电阻）", ha="center", fontsize=9, color="#333333")
    ax.text(1.75, y0 - 0.32, "$E_1=\\rho_1 J$ 较小，$U_1=E_1L$ 较小", ha="center", fontsize=8.5, color="#333333")
    ax.text(5.15, y0 - 0.32, "$E_2=\\rho_2 J=3E_1$，$U_2=3U_1$", ha="center", fontsize=8.5, color="#333333")
    ax.text(3.45, 0.28, "电场线越密 $\\to$ 同样电流需要更强的电场推动 $\\to$ 两端电压降更大", ha="center", fontsize=8.5, color=GREY)
    ax.set_xlim(0, 6.9)
    ax.set_ylim(0.0, y0 + h + 1.05)
    ax.axis("off")
    ax.set_title("串联微观图像：$J$ 相同，$E=\\rho J$ 随电阻率增大", fontsize=10)
    return save(fig, "1.8", "series-field-density", output_dir)


def _parallel_nodes(output_dir: Path | None) -> Path:
    """并联：三条支路接在同一对节点 A、B，电压相同，电流按电阻反比分配。

    取值依据：U_AB=10 V，R1=2 kΩ、R2=3 kΩ、R3=6 kΩ，支路电流 5 mA、3.33 mA、1.67 mA，
    干路 10 mA，等效电阻 1 kΩ；箭头粗细按电流大小成比例。
    """
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.2, height=4.4)
    xa, xb = 1.2, 6.6
    ax.plot([xa, xa], [0.2, 4.0], color="black", lw=1.8)
    ax.plot([xb, xb], [0.2, 4.0], color="black", lw=1.8)
    ax.text(xa, 4.18, "A", ha="center", va="bottom", fontsize=12, fontweight="bold")
    ax.text(xb, 4.18, "B", ha="center", va="bottom", fontsize=12, fontweight="bold")
    branches = [
        (3.5, 5.0, "$R_1=2$ kΩ", "$I_1=5$ mA"),
        (2.5, 3.33, "$R_2=3$ kΩ", "$I_2=3.33$ mA"),
        (1.5, 1.67, "$R_3=6$ kΩ", "$I_3=1.67$ mA"),
    ]
    for y, cur, rlab, ilab in branches:
        ax.plot([xa, xb], [y, y], color="black", lw=1.3, zorder=1)
        ax.add_patch(mp.Rectangle((3.7, y - 0.17), 1.1, 0.34, fc="white", ec="black", lw=1.3, zorder=3))
        lw = 0.8 + 0.6 * cur
        ax.annotate("", xy=(3.35, y), xytext=(1.55, y),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=lw, mutation_scale=8 + 3 * lw),
                    zorder=2)
        ax.text(2.45, y + 0.22, ilab, ha="center", va="bottom", fontsize=8.5, color=PRIMARY)
        ax.text(4.25, y + 0.22, rlab, ha="center", va="bottom", fontsize=8.5)
    ax.plot([xa, xa], [0.2, -0.55], color="black", lw=1.3)
    ax.plot([xa, 3.45], [-0.55, -0.55], color="black", lw=1.3)
    ax.add_patch(mp.Circle((3.75, -0.55), 0.26, fc="white", ec="black", lw=1.4, zorder=3))
    ax.text(3.67, -0.55, "+", ha="center", va="center", fontsize=10)
    ax.text(3.85, -0.55, "-", ha="center", va="center", fontsize=10)
    ax.plot([4.05, xb], [-0.55, -0.55], color="black", lw=1.3)
    ax.plot([xb, xb], [-0.55, 0.2], color="black", lw=1.3)
    ax.annotate("", xy=(2.9, -0.55), xytext=(1.4, -0.55),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=6.8, mutation_scale=22), zorder=2)
    ax.text(3.75, -1.05, "$U=10$ V", ha="center", fontsize=9)
    ax.text(2.15, -0.88, "$I=10$ mA", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(xb, 0.75), xytext=(xa, 0.75),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text((xa + xb) / 2, 0.85, "$U_{AB}=10$ V（各支路相同）", ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax.set_xlim(0.6, 7.6)
    ax.set_ylim(-1.35, 4.65)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title("并联：三条支路接在同一对节点 A、B 上，电压相同；电阻越小，电流箭头越粗", fontsize=10)
    return save(fig, "1.8", "parallel-node-currents", output_dir)


def _example_2k_3k(output_dir: Path | None) -> Path:
    """算一遍配图：2 kΩ 与 3 kΩ 串联、并联的电路与数值。

    取值依据：正文算例，U=10 V。串联 R=5 kΩ、I=2 mA、U1=4 V、U2=6 V；
    并联 R=1.2 kΩ、I=8.33 mA、I1=5 mA、I2=3.33 mA。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)

    def series(d):
        d += elm.SourceV().at((0, 0)).up().length(2.0).label("$U=10$ V", loc="left")
        d += elm.Line().at((0, 2.0)).to((0.5, 2.0))
        d += elm.Resistor().at((0.5, 2.0)).right().length(1.7).label("$R_1=2$ kΩ\n$U_1=4$ V", loc="bottom")
        d += elm.Resistor().at((2.2, 2.0)).right().length(1.7).label("$R_2=3$ kΩ\n$U_2=6$ V", loc="bottom")
        d += elm.Line().at((3.9, 2.0)).to((4.4, 2.0))
        d += elm.Line().at((4.4, 2.0)).to((4.4, 0))
        d += elm.Line().at((4.4, 0)).to((0, 0))

    circuit(ax1, series)
    ax1.annotate("", xy=(0.48, 2.42), xytext=(0.05, 2.42),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6, mutation_scale=12))
    ax1.text(2.2, 2.55, "$I=2$ mA", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(2.2, -0.72, "等效电阻 $R=5$ kΩ", ha="center", fontsize=9, color="#333333")
    ax1.set_xlim(-1.0, 4.8)
    ax1.set_ylim(-1.15, 3.0)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("串联：$R=5$ kΩ，$I=2$ mA，$U_1:U_2=2:3$", fontsize=10)

    def parallel(d):
        d += elm.SourceV().at((0, 0)).up().length(2.4).label("$U=10$ V", loc="left")
        d += elm.Line().at((0, 2.4)).to((0.4, 2.4))
        d += elm.Dot().at((0.4, 2.4))
        d += elm.Line().at((0.4, 2.4)).to((0.9, 2.4))
        d += elm.Resistor().at((0.9, 2.4)).right().length(1.8).label("$R_1=2$ kΩ\n$I_1=5$ mA", loc="top")
        d += elm.Line().at((2.7, 2.4)).to((3.2, 2.4))
        d += elm.Dot().at((3.2, 2.4))
        d += elm.Line().at((0.4, 2.4)).down().length(1.4)
        d += elm.Line().at((0.4, 1.0)).to((0.9, 1.0))
        d += elm.Resistor().at((0.9, 1.0)).right().length(1.8).label("$R_2=3$ kΩ\n$I_2=3.33$ mA", loc="bottom")
        d += elm.Line().at((2.7, 1.0)).to((3.2, 1.0))
        d += elm.Line().at((3.2, 1.0)).to((3.2, 2.4))
        d += elm.Line().at((3.2, 2.4)).to((3.8, 2.4))
        d += elm.Line().at((3.8, 2.4)).to((3.8, 0))
        d += elm.Line().at((3.8, 0)).to((0, 0))
        d += elm.Label().at((0.4, 2.72)).label("A", fontsize=10)
        d += elm.Label().at((3.2, 2.72)).label("B", fontsize=10)

    circuit(ax2, parallel)
    ax2.annotate("", xy=(0.38, 2.85), xytext=(0.05, 2.85),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6, mutation_scale=12))
    ax2.text(1.9, -0.72, "等效电阻 $R=1.2$ kΩ，干路 $I=8.33$ mA", ha="center", fontsize=9, color="#333333")
    ax2.set_xlim(-1.0, 4.4)
    ax2.set_ylim(-1.15, 3.5)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_title("并联：$R=1.2$ kΩ，$I=8.33$ mA，$I_1:I_2=3:2$", fontsize=10)
    fig.suptitle("算一遍：同样的 2 kΩ 与 3 kΩ，串并联结果完全不同")
    return save(fig, "1.8", "example-2k-3k", output_dir)


def _identify_flow(output_dir: Path | None) -> Path:
    """串并联识别：电流路径法、元件拆除法、节点法三条判定路径。"""
    method_attr = {"shape": "box", "style": "rounded,filled", "fillcolor": "#FFF4E0", "color": ORANGE}
    series_attr = {"shape": "box", "style": "rounded,filled", "fillcolor": "#E8F5EE", "color": GREEN}
    parallel_attr = {"shape": "box", "style": "rounded,filled", "fillcolor": "#EAF2F8", "color": PRIMARY}
    nodes = [
        ("m1", "方法一 电流路径法\\n从正极沿电流追到负极", method_attr),
        ("m2", "方法二 元件拆除法\\n拆掉一个用电器", method_attr),
        ("m3", "方法三 节点法\\n找出各元件的连接点", method_attr),
        ("s1", "串联：只有一条路径", series_attr),
        ("p1", "并联：有分支再汇合", parallel_attr),
        ("s2", "串联：其他用电器全不工作", series_attr),
        ("p2", "并联：其他用电器仍工作", parallel_attr),
        ("s3", "串联：首尾相连、无分支", series_attr),
        ("p3", "并联：两端接同一对节点", parallel_attr),
    ]
    invis = {"style": "invis", "constraint": "false"}
    edges = [
        ("m1", "s1"), ("m1", "p1"),
        ("m2", "s2"), ("m2", "p2"),
        ("m3", "s3"), ("m3", "p3"),
        ("m1", "m2", "", invis), ("m2", "m3", "", invis),
        ("s1", "s2", "", invis), ("s2", "s3", "", invis),
        ("p1", "p2", "", invis), ("p2", "p3", "", invis),
    ]
    src = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": "0.22", "ranksep": "0.5"})
    return save_dot(src, "1.8", "identify-flow", output_dir)


def _simplify_rules(output_dir: Path | None) -> Path:
    """电路简化三格变换：原电路 -> 套用规则 -> 等效电路。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.3, height=3.2)

    def raw(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U$", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.4, 1.8))
        d += elm.Switch().at((0.4, 1.8)).right().length(0.8).label("$S$", loc="top")
        d += elm.Line().at((1.2, 1.8)).to((1.5, 1.8))
        d += elm.MeterA().at((1.5, 1.8)).right().length(0.9).label("A", loc="top")
        d += elm.Line().at((2.4, 1.8)).to((2.7, 1.8))
        d += elm.Resistor().at((2.7, 1.8)).right().length(1.1).label("$R_1$", loc="top")
        d += elm.Line().at((3.8, 1.8)).to((4.1, 1.8))
        d += elm.Dot().at((4.1, 1.8))
        d += elm.Resistor().at((4.1, 1.8)).right().length(1.1).label("$R_2$", loc="top")
        d += elm.Line().at((5.2, 1.8)).to((5.6, 1.8))
        d += elm.Line().at((5.6, 1.8)).to((5.6, 0))
        d += elm.Line().at((5.6, 0)).to((0, 0))
        d += elm.Line().at((4.1, 1.8)).down().length(0.9)
        d += elm.MeterV().at((4.1, 0.9)).right().length(0.9).label("V", loc="bottom")
        d += elm.Line().at((5.0, 0.9)).to((5.6, 0.9))
        d += elm.Line().at((5.6, 0.9)).to((5.6, 1.8))

    def applied(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U$", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.4, 1.8))
        d += elm.Switch().at((0.4, 1.8)).right().length(0.8).label("$S$ 闭合", loc="top")
        d += elm.Line().at((1.2, 1.8)).to((2.7, 1.8))
        d += elm.Resistor().at((2.7, 1.8)).right().length(1.1).label("$R_1$", loc="top")
        d += elm.Line().at((3.8, 1.8)).to((4.1, 1.8))
        d += elm.Resistor().at((4.1, 1.8)).right().length(1.1).label("$R_2$", loc="top")
        d += elm.Line().at((5.2, 1.8)).to((5.6, 1.8))
        d += elm.Line().at((5.6, 1.8)).to((5.6, 0))
        d += elm.Line().at((5.6, 0)).to((0, 0))

    def equiv(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U$", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.5, 1.8))
        d += elm.Resistor().at((0.5, 1.8)).right().length(1.6).label("$R_1$", loc="top")
        d += elm.Resistor().at((2.1, 1.8)).right().length(1.6).label("$R_2$", loc="top")
        d += elm.Line().at((3.7, 1.8)).to((4.2, 1.8))
        d += elm.Line().at((4.2, 1.8)).to((4.2, 0))
        d += elm.Line().at((4.2, 0)).to((0, 0))

    circuit(ax1, raw)
    ax1.text(2.8, -0.85, "A 串联在干路，V 并在 $R_2$ 两端", ha="center", fontsize=8.5, color="#333333")
    ax1.set_xlim(-1.0, 6.2)
    ax1.set_ylim(-1.35, 3.0)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("① 原电路", fontsize=10)

    circuit(ax2, applied)
    ax2.text(1.55, 1.28, "A 换成导线", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(4.45, 0.55, "V 拆掉（断路）", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(2.8, -0.85, "开关闭合视为导线", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(-1.0, 6.2)
    ax2.set_ylim(-1.35, 3.0)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_title("② 套用简化规则", fontsize=10)

    circuit(ax3, equiv)
    ax3.text(2.1, -0.85, "只剩 $U$、$R_1$、$R_2$ 串联", ha="center", fontsize=8.5, color=GREEN)
    ax3.set_xlim(-1.0, 5.0)
    ax3.set_ylim(-1.35, 3.0)
    ax3.set_aspect("equal", adjustable="box")
    ax3.set_title("③ 等效电路", fontsize=10)
    fig.suptitle("电路简化：电流表当导线、电压表当断路、导线可合并")
    return save(fig, "1.8", "simplify-rules", output_dir)


def _summary_compare(output_dir: Path | None) -> Path:
    """小结：串联与并联在连接、电流、电压、电阻、分压/分流、开关作用六行对照。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.8, height=4.4)
    cols = [0.25, 2.15, 6.0, 9.85]
    rows = [
        ("连接方式", "首尾相连，只有一条路", "并列接在同一对节点，有多条路"),
        ("电流", "$I=I_1=I_2=\\cdots$ 处处相等", "$I=I_1+I_2+\\cdots$ 干路等于支路之和"),
        ("电压", "$U=U_1+U_2+\\cdots$ 各段分摊", "$U=U_1=U_2=\\cdots$ 各支路相同"),
        ("电阻", "$R=R_1+R_2+\\cdots$ 越串越大", "$1/R=1/R_1+1/R_2+\\cdots$ 越并越小"),
        ("分压 / 分流", "分压：$U\\propto R$", "分流：$I\\propto 1/R$"),
        ("开关作用", "任意位置都控制整个电路", "干路控整体，支路只控本支路"),
    ]
    y_top = 6.45
    header_h = 0.72
    row_h = 0.82
    for j, txt in enumerate(["对比项", "串联", "并联"]):
        ax.add_patch(mp.Rectangle((cols[j], y_top - header_h), cols[j + 1] - cols[j], header_h,
                                  fc="#FFF4E0", ec="#333333", lw=0.9))
        ax.text((cols[j] + cols[j + 1]) / 2, y_top - header_h / 2, txt, ha="center", va="center",
                fontsize=11, fontweight="bold")
    fills = ["#F4F4F4", "#EAF2F8", "#E8F5EE"]
    for i, (name, s_txt, p_txt) in enumerate(rows):
        y = y_top - header_h - (i + 1) * row_h
        for j, txt in enumerate((name, s_txt, p_txt)):
            ax.add_patch(mp.Rectangle((cols[j], y), cols[j + 1] - cols[j], row_h,
                                      fc=fills[j], ec="#333333", lw=0.9))
            ax.text((cols[j] + cols[j + 1]) / 2, y + row_h / 2, txt, ha="center", va="center",
                    fontsize=9.5 if j == 0 else 9.0,
                    fontweight="bold" if j == 0 else "normal")
    ax.set_xlim(0, 10.1)
    ax.set_ylim(0, 6.75)
    ax.axis("off")
    ax.set_title("串联与并联六行对照", fontsize=11)
    return save(fig, "1.8", "summary-compare", output_dir)


def _drawing_rules(output_dir: Path | None) -> Path:
    """电路图绘制规范：左图不规范（斜线、元件压在拐角、布局歪斜），右图规范（横平竖直、直角拐弯）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)

    def bad(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U$", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.4, 1.8))
        d += elm.Resistor().at((0.4, 1.8)).to((1.8, 1.2)).label("$R_1$", loc="bottom")
        d += elm.Line().at((1.8, 1.2)).to((2.1, 1.2))
        d += elm.Lamp().at((2.1, 1.2)).to((3.4, 1.2)).label("L", loc="top")
        d += elm.Line().at((3.4, 1.2)).to((3.8, 1.8))
        d += elm.Resistor().at((3.8, 1.8)).down().length(1.1).label("$R_2$", loc="right")
        d += elm.Line().at((3.8, 0.7)).to((2.9, 0.2))
        d += elm.Switch().at((2.9, 0.2)).to((1.1, 0.0)).label("$S$", loc="top")
        d += elm.Line().at((1.1, 0.0)).to((0, 0))

    def good(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8).label("$U$", loc="left")
        d += elm.Line().at((0, 1.8)).to((0.5, 1.8))
        d += elm.Resistor().at((0.5, 1.8)).right().length(1.4).label("$R_1$", loc="top")
        d += elm.Line().at((1.9, 1.8)).to((2.4, 1.8))
        d += elm.Lamp().at((2.4, 1.8)).right().length(1.0).label("L", loc="top")
        d += elm.Line().at((3.4, 1.8)).to((3.8, 1.8))
        d += elm.Line().at((3.8, 1.8)).down().length(1.8)
        d += elm.Switch().at((3.8, 0)).left().length(0.9).label("$S$", loc="top")
        d += elm.Line().at((2.9, 0)).left().tox(0)

    circuit(ax1, bad)
    ax1.text(2.0, -1.0, "问题：导线斜画、元件压在拐角、回路歪斜", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(-1.0, 4.8)
    ax1.set_ylim(-1.5, 3.2)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("不规范画法", fontsize=10)

    circuit(ax2, good)
    ax2.text(1.9, -1.0, "要点：横平竖直、直角拐弯、元件在直段、布局均匀", ha="center", fontsize=8.5, color=GREEN)
    ax2.set_xlim(-1.0, 4.5)
    ax2.set_ylim(-1.5, 3.2)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_title("规范画法", fontsize=10)
    fig.suptitle("电路图绘制规范：左图反例，右图正例")
    return save(fig, "1.8", "circuit-drawing-rules", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _equivalent_divider(output_dir),
        _series_potential(output_dir),
        _series_field_density(output_dir),
        _parallel_nodes(output_dir),
        _example_2k_3k(output_dir),
        _identify_flow(output_dir),
        _simplify_rules(output_dir),
        _summary_compare(output_dir),
        _drawing_rules(output_dir),
    ]
