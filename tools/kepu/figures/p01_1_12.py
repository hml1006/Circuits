"""1.12 多用电表：同一只表头改装成电压表、电流表和欧姆表的三种接法。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm
from schemdraw.segments import Segment, SegmentCircle

from common import FONT_FAMILY, save_schemdraw

CHAPTERS = ["1.12"]


class Galvo(elm.Element2Term):
    """圆形表头符号：一只带指针的灵敏电流计。"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        radius = 0.5
        self.segments.append(Segment([(0, 0), (0.5 - radius, 0)]))
        self.segments.append(SegmentCircle((0.5, 0), radius))
        self.segments.append(Segment([(0.5, 0), (0.5 + 0.32, 0.32)]))
        self.segments.append(Segment([(0.5 + radius, 0), (1, 0)]))


def _three_meters(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    # 左：电压表——表头串联大电阻分压。
    d += elm.Line().at((0.0, 0.0)).to((0.6, 0.0))
    d += elm.Resistor().at((0.6, 0.0)).to((2.2, 0.0)).label("$R$ 分压", loc="top")
    d += elm.Line().at((2.2, 0.0)).to((2.8, 0.0))
    d += Galvo().at((2.8, 0.0)).to((3.8, 0.0))
    d += elm.Label().at((3.3, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((3.8, 0.0)).to((4.6, 0.0))
    d += elm.Dot().at((0.0, 0.0))
    d += elm.Dot().at((4.6, 0.0))
    d += elm.Label().at((2.3, 1.25)).label("电压表：串大电阻分压")

    # 中：电流表——表头并联小电阻分流。
    d += elm.Line().at((6.5, 0.0)).to((7.1, 0.0))
    d += Galvo().at((7.1, 0.0)).to((8.1, 0.0))
    d += elm.Label().at((7.6, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((8.1, 0.0)).to((9.0, 0.0))
    d += elm.Line().at((7.1, 0.0)).down().to((7.1, -1.5))
    d += elm.Resistor().at((7.1, -1.5)).theta(0).to((8.1, -1.5)).label("$R$ 分流", loc="bottom")
    d += elm.Line().at((8.1, -1.5)).up().to((8.1, 0.0))
    d += elm.Dot().at((7.1, 0.0))
    d += elm.Dot().at((8.1, 0.0))
    d += elm.Dot().at((6.5, 0.0))
    d += elm.Dot().at((9.0, 0.0))
    d += elm.Label().at((7.8, 1.25)).label("电流表：并小电阻分流")

    # 右：欧姆表——内部电源加调零电阻，把 $R_x$ 变成电流。
    d += elm.Line().at((12.0, 0.0)).to((12.5, 0.0))
    d += elm.Battery().at((12.5, 0.0)).to((13.5, 0.0)).label("$E,\\,r$", loc="bottom")
    d += elm.Resistor().at((13.5, 0.0)).to((14.7, 0.0)).label("$R_0$ 调零", loc="top")
    d += Galvo().at((14.7, 0.0)).to((15.7, 0.0))
    d += elm.Label().at((15.2, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((15.7, 0.0)).to((16.6, 0.0))
    d += elm.Dot().at((12.0, 0.0))
    d += elm.Dot().at((16.6, 0.0))
    d += elm.Label().at((14.2, 1.25)).label("欧姆表：内部电源 + 调零")

    d += elm.Label().at((8.3, -3.0)).label("同一只表头（满偏 $I_g$、内阻 $R_g$），三种外接方式", fontsize=11)

    return save_schemdraw(d, "1.12", "multimeter-conversion", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.12）：公式配图
# ---------------------------------------------------------------------------

import numpy as np

from common import save_dot
from primitives import (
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
    point,
    save,
)


def _ohm_scale_curve(output_dir: Path | None) -> Path:
    """欧姆表：I/Ig = RΩ/(RΩ+Rx) 的曲线，下方是对应的左密右疏刻度。

    取值依据：正文 I = E/(RΩ+Rx)，短接时 Ig = E/RΩ，两式相除得 I/Ig = RΩ/(RΩ+Rx)；
    取中值电阻 RΩ = 15 Ω（×1 挡，E = 1.5 V、Ig = 100 mA 时 RΩ = E/Ig = 15 Ω）。
    """
    fig, (ax, ax_s) = panel_grid(
        2, ncols=1, width=6.8, height=2.4, gridspec_kw={"height_ratios": [2.4, 1.0]}
    )
    R_OM = 15.0
    x = np.linspace(0, 6, 500)
    ax.plot(x, 1.0 / (1.0 + x), color=PRIMARY, lw=2.0)
    ax.axhline(1.0, color=GREY, ls=":", lw=0.9)
    ax.axhline(0.5, color=GREY, ls=":", lw=0.9)
    ax.axvline(1.0, color=GREY, ls=":", lw=0.9)
    point(ax, 0, 1.0, "短接 $R_x$ = 0：满偏 $I_g$", dx=14, dy=-16, color=PRIMARY)
    point(ax, 1.0, 0.5, "$R_x$ = $R_\\Omega$ = 15 Ω：半偏 $I_g/2$（中值电阻）", dx=16, dy=14, color=ORANGE)
    point(ax, 5.4, 1 / 6.4, "$R_x\\to\\infty$ 时 $I\\to 0$：指针回左端", dx=-150, dy=26, color=SECONDARY)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel("待测电阻 $R_x$（以中值电阻 $R_\\Omega$ 为单位）")
    ax.set_ylabel("电流 $I$（以满偏电流 $I_g$ 为单位）")
    ax.grid(True, ls="--")
    ax.set_title("欧姆表：待测电阻越大，电流越小（反比关系）", fontsize=10)

    ax_s.plot([0, 1], [0, 0], color="#333333", lw=2.0)
    for r in (0, 5, 10, 15, 20, 30, 50, None):
        f = 0.0 if r is None else 1.0 / (1.0 + r / R_OM)
        ax_s.plot([f, f], [0, -0.16], color="#333333", lw=1.2)
        label = r"$\infty$" if r is None else "%g" % r
        ax_s.text(f, -0.24, label, ha="center", va="top", fontsize=8.5, color="#333333")
    ax_s.plot([0.5, 0.5], [0, 0.18], color=ORANGE, lw=1.8)
    ax_s.text(0.5, 0.26, "中央 15：中值电阻", ha="center", va="bottom", fontsize=8.5, color=ORANGE)
    ax_s.text(0.99, 0.26, "右端 0 Ω", ha="right", va="bottom", fontsize=8.5, color=PRIMARY)
    ax_s.text(0.01, 0.26, "左端 $\\infty$", ha="left", va="bottom", fontsize=8.5, color=SECONDARY)
    ax_s.text(0.02, -0.62, "左密右疏：越靠近 $\\infty$ 一侧，刻度越挤", ha="left", fontsize=8.5, color=SECONDARY)
    ax_s.set_xlim(-0.02, 1.02)
    ax_s.set_ylim(-0.85, 0.55)
    ax_s.set_yticks([])
    ax_s.set_xticks([])
    ax_s.set_xlabel("表盘刻度（从左到右指针偏转越来越大；数字 = 指针示数，读数再乘倍率）")
    for spine in ("left", "right", "top"):
        ax_s.spines[spine].set_visible(False)
    return save(fig, "1.12", "ohm-scale-curve", output_dir)


def _voltmeter_example(output_dir: Path | None) -> Path:
    """算例：1 mA、100 Ω 表头串 2.9 kΩ 扩成 3 V 电压表。

    取值依据：正文「走一遍：改装表头」第 1 步 R = 3 V / 1 mA - 100 Ω = 2.9 kΩ；
    满偏时表头压降 1 mA × 100 Ω = 0.1 V，分压电阻压降 3 V - 0.1 V = 2.9 V。
    """
    fig, (ax, ax2) = panel_grid(2, width=4.4, height=3.3, width_ratios=[1.35, 1.0])

    def meter(d):
        d += elm.Dot().at((-0.9, 0))
        d += elm.Line().at((-0.9, 0)).to((0, 0))
        d += elm.Resistor().at((0, 0)).right().length(1.8).label("$R$ = 2.9 kΩ", loc="top")
        d += elm.Line().right().length(0.4)
        d += Galvo().at((2.2, 0)).to((3.2, 0))
        d += elm.Dot().at((3.7, 0))

    circuit(ax, meter)
    ax.text(2.7, 0.68, "表头 G（100 Ω）", ha="center", fontsize=8.5, color="#333333")
    ax.annotate("", xy=(-0.9, 1.0), xytext=(3.7, 1.0),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(1.4, 1.14, "$U$ = 3 V", ha="center", fontsize=9.5, color=SECONDARY)
    ax.annotate("", xy=(0.0, -0.65), xytext=(1.8, -0.65),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.text(0.9, -1.0, "分压电阻 2.9 V", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(2.2, -0.65), xytext=(3.2, -0.65),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(2.7, -1.0, "表头 0.1 V", ha="center", fontsize=8.5, color=ORANGE)
    ax.annotate("", xy=(-0.05, 0.0), xytext=(-0.85, 0.0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5, mutation_scale=12))
    ax.text(-0.45, 0.26, "$I_g$ = 1 mA", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(-1.3, 4.2)
    ax.set_ylim(-1.25, 1.45)
    ax.set_title("3 V 挡：表头串 2.9 kΩ 分压", fontsize=10)

    ax2.barh(0.5, 3.33, height=0.5, color=ORANGE, alpha=0.9)
    ax2.barh(0.5, 96.67, left=3.33, height=0.5, color=PRIMARY, alpha=0.85)
    ax2.text(52, 0.5, "分压电阻 R：2.9 V（96.7%）", ha="center", va="center", fontsize=9, color="white")
    ax2.annotate("表头 0.1 V（3.3%）", xy=(2.5, 0.76), xytext=(14, 1.12), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 1.45)
    ax2.set_yticks([])
    ax2.set_xlabel("占量程 3 V 的比例 (%)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("表头只承受 1/30 的电压", fontsize=10)
    return save(fig, "1.12", "voltmeter-example", output_dir)


def _ammeter_example(output_dir: Path | None) -> Path:
    """算例：1 mA、100 Ω 表头并 0.167 Ω 分流电阻扩成 0.6 A 电流表。

    取值依据：正文「走一遍：改装表头」第 2 步：满偏压降 1 mA × 100 Ω = 0.1 V，
    旁路电流 0.6 A - 1 mA = 0.599 A，R = 0.1 V / 0.599 A = 0.167 Ω。
    """
    fig, (ax, ax2) = panel_grid(2, width=4.4, height=3.3, width_ratios=[1.35, 1.0])

    def shunt(d):
        d += elm.Dot().at((-0.5, 0))
        d += elm.Line().at((-0.5, 0)).to((0.4, 0))
        d += elm.Line().at((0.4, 0)).to((0.4, 1.0))
        d += elm.Line().at((0.4, 1.0)).to((1.0, 1.0))
        d += Galvo().at((1.0, 1.0)).to((2.0, 1.0))
        d += elm.Line().at((2.0, 1.0)).to((2.6, 1.0))
        d += elm.Line().at((2.6, 1.0)).to((2.6, 0))
        d += elm.Line().at((0.4, 0)).to((0.9, 0))
        d += elm.Resistor().at((0.9, 0)).to((2.1, 0)).label("$R$ = 0.167 Ω", loc="bottom")
        d += elm.Line().at((2.1, 0)).to((2.6, 0))
        d += elm.Line().at((2.6, 0)).to((3.2, 0))
        d += elm.Dot().at((3.2, 0))

    circuit(ax, shunt)
    ax.annotate("", xy=(0.3, 0), xytext=(-0.45, 0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6, mutation_scale=12))
    ax.text(-0.35, -0.38, "总电流 0.6 A", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(1.5, 1.72, "表头 G：1 mA（100 Ω）", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(1.5, -0.78, "分流电阻：599 mA", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(-1.3, 3.6)
    ax.set_ylim(-1.05, 2.05)
    ax.set_title("0.6 A 挡：表头并 0.167 Ω 分流", fontsize=10)

    ax2.barh(0.5, 100, height=0.5, color=PRIMARY, alpha=0.85)
    ax2.text(54, 0.5, "分流电阻：599 mA（99.8%）", ha="center", va="center", fontsize=9, color="white")
    ax2.annotate("表头支路：1 mA（0.2%）\n图上不到 1 个像素", xy=(0.4, 0.76), xytext=(10, 1.1),
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 1.5)
    ax2.set_yticks([])
    ax2.set_xlabel("占总量程 0.6 A 的比例 (%)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("电流几乎全走旁路：1 : 599", fontsize=10)
    return save(fig, "1.12", "ammeter-example", output_dir)


def _multimeter_scales(output_dir: Path | None) -> Path:
    """读数规则：均匀的电压/电流刻度与不均匀的欧姆刻度并排。

    左：0~3 V 挡 30 小格，每小格 0.1 V，指针第 12 格读 1.2 V。
    右：欧姆挡中值 15 Ω（与 ohm-scale-curve 一致），指针落在 25 处，倍率 ×10，读数 250 Ω。
    """
    from matplotlib.patches import Arc

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6)
    R = 1.0
    for ax in (ax1, ax2):
        ax.add_patch(Arc((0, 0), 2 * R, 2 * R, theta1=0, theta2=180, color="#333333", lw=1.6))
        ax.plot([0], [0], "o", color="#333333", ms=6)
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-0.95, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")

    n_div = 30
    for k in range(n_div + 1):
        frac = k / n_div
        ang = np.pi * (1 - frac)
        major = k % 5 == 0
        r0 = R - (0.16 if major else 0.08)
        ax1.plot([r0 * np.cos(ang), R * np.cos(ang)], [r0 * np.sin(ang), R * np.sin(ang)],
                 color="#333333", lw=1.3 if major else 0.7)
        if major:
            ax1.text(0.76 * np.cos(ang), 0.76 * np.sin(ang) - 0.01, "%g" % round(3.0 * frac, 1),
                     ha="center", va="center", fontsize=8, color=PRIMARY)
    ang_p = np.pi * (1 - 0.4)
    ax1.annotate("", xy=(0.94 * np.cos(ang_p), 0.94 * np.sin(ang_p)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0, mutation_scale=12))
    ax1.text(0, -0.28, "0~3 V 挡：30 小格，每小格 0.1 V", ha="center", fontsize=8.5, color="#333333")
    ax1.text(0, -0.56, "指针第 12 格：读数 12 × 0.1 = 1.2 V", ha="center", fontsize=9, color=PRIMARY)
    ax1.set_title("电压 / 电流挡：刻度均匀，按比例读", fontsize=10)

    R_OM = 15.0
    for r in (0, 5, 10, 15, 20, 30, 50, None):
        f = 1.0 if r is None else 1.0 / (1.0 + r / R_OM)
        ang = np.pi * (1 - f)
        r0 = R - 0.16
        ax2.plot([r0 * np.cos(ang), R * np.cos(ang)], [r0 * np.sin(ang), R * np.sin(ang)],
                 color="#333333", lw=1.3)
        label = r"$\infty$" if r is None else "%g" % r
        ax2.text(0.75 * np.cos(ang), 0.75 * np.sin(ang) - 0.01, label,
                 ha="center", va="center", fontsize=8.5, color=PRIMARY)
    ang_p = np.pi * (1 - 1.0 / (1.0 + 25.0 / R_OM))
    ax2.annotate("", xy=(0.94 * np.cos(ang_p), 0.94 * np.sin(ang_p)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0, mutation_scale=12))
    ax2.text(0, -0.28, "欧姆挡：右端 0，左端 $\\infty$，左密右疏", ha="center", fontsize=8.5, color="#333333")
    ax2.text(0, -0.56, "指针落在 25 处，倍率 ×10：读数 25 × 10 = 250 Ω", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_title("欧姆挡：刻度不均匀，乘倍率读", fontsize=10)
    return save(fig, "1.12", "multimeter-scales", output_dir)


def _multimeter_steps(output_dir: Path | None) -> Path:
    """使用步骤：机械调零 -> 选挡 -> 欧姆调零 -> 测量 -> 读数 -> 归位。"""
    nodes = flow_nodes([
        ("s0", "1 机械调零\n看指针是否停在左端 0", "start"),
        ("s1", "2 选挡\n按测量对象选挡位与量程", "box"),
        ("s2", "3 欧姆调零\n短接表笔调到满偏\n换挡后必须重调", "box"),
        ("s3", "4 测量\n表笔接触被测点", "box"),
        ("s4", "5 读数\n按挡位读对应刻度", "box"),
        ("s5", "6 归位\n拨到 OFF 或交流电压最高挡", "end"),
    ])
    nodes[2] = (nodes[2][0], nodes[2][1],
                {"shape": "box", "style": "rounded,filled", "fillcolor": "#FFF4E0", "color": ORANGE})
    edges = [
        ("s0", "s1"),
        ("s1", "s2", "测电阻时（换挡后重来）"),
        ("s1", "s3", "测电压 / 电流", {"style": "dashed"}),
        ("s2", "s3"),
        ("s3", "s4"),
        ("s4", "s5"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.45", "nodesep": "0.4"})
    return save_dot(dot, "1.12", "multimeter-steps", output_dir)


def _ohm_probe_polarity(output_dir: Path | None) -> Path:
    """欧姆挡内部电源极性：黑表笔接内部电源正极，红表笔接负极。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.0, height=3.7)

    def ohmmeter(d):
        d += elm.Dot().at((0, 2.6))
        d += elm.Line().at((0, 2.6)).to((0.5, 2.6))
        d += elm.Battery().at((0.5, 2.6)).to((1.5, 2.6)).label("$E$", loc="bottom")
        d += elm.Line().at((1.5, 2.6)).to((1.9, 2.6))
        d += elm.Resistor().at((1.9, 2.6)).to((3.1, 2.6)).label("$R_0$", loc="top")
        d += elm.Line().at((3.1, 2.6)).to((3.5, 2.6))
        d += Galvo().at((3.5, 2.6)).to((4.5, 2.6))
        d += elm.Line().at((4.5, 2.6)).to((5.2, 2.6))
        d += elm.Dot().at((5.2, 2.6))
        d += elm.Line().at((0, 2.6)).to((0, 1.1))
        d += elm.Line().at((0, 1.1)).to((0.9, 1.1))
        d += elm.Line().at((5.2, 2.6)).to((5.2, 1.1))
        d += elm.Line().at((5.2, 1.1)).to((4.3, 1.1))
        d += elm.Resistor().at((0.9, 1.1)).to((4.3, 1.1)).label("$R_x$（待测电阻）", loc="bottom")

    circuit(ax, ohmmeter)
    ax.add_patch(mp.Rectangle((-0.45, 1.9), 6.1, 1.55, fill=False, ls="--", ec=ORANGE, lw=1.2))
    ax.text(2.6, 3.55, "欧姆表内部（虚线框内）：内部电源就是欧姆挡的测量电源",
            ha="center", fontsize=9, color=ORANGE)
    ax.text(0.5, 3.02, "+", ha="center", va="center", fontsize=14, color=SECONDARY)
    ax.text(1.5, 3.02, "-", ha="center", va="center", fontsize=16, color=PRIMARY)
    ax.text(4.0, 3.24, "G", ha="center", va="center", fontsize=9, color="#333333")
    ax.text(0.1, 1.65, "黑表笔（接内部 +）", ha="left", fontsize=9, color="#333333")
    ax.text(5.1, 1.65, "红表笔（接内部 -）", ha="right", fontsize=9, color="#333333")
    ax.annotate("", xy=(3.1, 1.42), xytext=(1.9, 1.42),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(2.5, 1.5, "$I$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(2.6, 0.35, "电流从黑表笔流出，经过 $R_x$ 回到红表笔", ha="center", fontsize=9, color="#333333")
    ax.set_xlim(-0.6, 5.8)
    ax.set_ylim(0.1, 3.8)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title("欧姆挡内部电源极性：黑表笔接正极、红表笔接负极", fontsize=10)
    return save(fig, "1.12", "ohm-probe-polarity", output_dir)


def _range_resistance(output_dir: Path | None) -> Path:
    """走一遍：1 mA、100 Ω 表头扩量程，所需串 / 并联电阻随量程的变化。

    取值依据：正文「走一遍：改装表头」：电压挡 R = U/Ig - Rg，3 V 时 2.9 kΩ；
    电流挡 R = IgRg/(I - Ig)，0.6 A 时 0.167 Ω。
    """
    Ig, Rg = 1e-3, 100.0
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    U = np.linspace(0.1, 5.0, 300)
    ax1.plot(U, (U / Ig - Rg) / 1000.0, color=PRIMARY, lw=2.0)
    point(ax1, 3.0, 2.9, "3 V 挡：串 2.9 kΩ", dx=14, dy=-26, color=PRIMARY)
    ax1.set_xlim(0, 5)
    ax1.set_ylim(-0.3, 5.3)
    ax1.set_xlabel("电压量程 U (V)")
    ax1.set_ylabel("需串联的电阻 R (kΩ)")
    ax1.grid(True, ls="--")
    ax1.set_title("电压挡：量程越大，串联电阻越大", fontsize=10)

    I = np.linspace(0.01, 1.5, 600)
    ax2.semilogy(I, Ig * Rg / (I - Ig), color=SECONDARY, lw=2.0)
    # 对数刻度标签改用 mathtext，避免 \mathdefault 回退到中文字体缺 U+2212 字形。
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
    ax2.yaxis.set_minor_formatter(NullFormatter())
    point(ax2, 0.6, Ig * Rg / (0.6 - Ig), "0.6 A 挡：并 0.167 Ω", dx=12, dy=18, color=SECONDARY)
    ax2.set_xlim(0, 1.5)
    ax2.set_ylim(0.03, 20)
    ax2.set_xlabel("电流量程 I (A)")
    ax2.set_ylabel("需并联的电阻 R (Ω，对数轴)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("电流挡：量程越大，并联电阻越小", fontsize=10)
    return save(fig, "1.12", "range-resistance", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _three_meters(output_dir),
        _ohm_scale_curve(output_dir),
        _voltmeter_example(output_dir),
        _ammeter_example(output_dir),
        _multimeter_scales(output_dir),
        _multimeter_steps(output_dir),
        _ohm_probe_polarity(output_dir),
        _range_resistance(output_dir),
    ]
