"""2.8 运算放大器：同相放大接法与虚短虚断。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, OKABE_ITO, PRIMARY, save_schemdraw

CHAPTERS = ["2.8"]


def _noninverting(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    op = d.add(elm.Opamp().at((0, 0)).label("$A$"))

    # 同相输入端接信号源
    d.add(elm.Line().at(op.in2).left().to((-0.4, -0.625)))
    d.add(elm.Line().at((-0.4, -0.625)).down().to((-0.4, -1.3)))
    d.add(elm.Line().at((-0.4, -1.3)).left().to((-2.4, -1.3)))
    d.add(elm.SourceV().at((-2.4, -2.6)).up().to((-2.4, -1.3)).label("$v_i$"))
    d.add(elm.Ground().at((-2.4, -2.6)))

    # 反相输入端经 R1 接地
    d.add(elm.Line().at(op.in1).left().to((-1.2, 0.625)))
    d.add(elm.Dot().at((-1.2, 0.625)))
    d.add(elm.Resistor().at((-1.2, 0.625)).down().to((-1.2, -0.2)).label("$R_1$"))
    d.add(elm.Ground().at((-1.2, -0.2)))

    # 输出与反馈电阻 Rf
    d.add(elm.Line().at(op.out).right().to((4.4, 0)))
    d.add(elm.Dot(open=True).at((4.4, 0)))
    d.add(elm.Label().at((4.7, 0.3)).label("$v_o$"))
    d.add(elm.Line().at((3.6, 0)).up().to((3.6, 2.1)))
    d.add(elm.Line().at((3.6, 2.1)).left().to((-1.2, 2.1)))
    d.add(elm.Resistor().at((-1.2, 2.1)).down().to((-1.2, 0.625)).label("$R_f$"))

    d.add(elm.Label().at((1.1, 3.05)).label("虚短：$v_+\\approx v_-$", color=OKABE_ITO["blue"]))
    d.add(elm.Label().at((1.1, 2.62)).label("虚断：$i_+=i_-=0$", color=OKABE_ITO["blue"]))
    d.add(
        elm.Label()
        .at((1.8, -1.55))
        .label("$v_o=\\left(1+\\dfrac{R_f}{R_1}\\right)v_i$", color=PRIMARY)
    )
    d.add(
        elm.Label()
        .at((2.0, -2.35))
        .label("反馈取自输出电压，与输入串联比较", color=OKABE_ITO["grey"])
    )

    return save_schemdraw(d, "2.8", "opamp-noninverting", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.8）：公式配图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import FancyBboxPatch

from common import ACCENT, SECONDARY, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, save


def _arrow(ax, start, end, color="#333333", lw=1.2):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(arrowstyle="->", color=color, linewidth=lw, shrinkA=0, shrinkB=0),
    )


def _box(ax, xy, wh, text, color, fontsize=9.5, fill="#EAF2F8"):
    ax.add_patch(
        FancyBboxPatch(
            xy,
            wh[0],
            wh[1],
            boxstyle="round,pad=0.06",
            facecolor=fill,
            edgecolor=color,
            linewidth=1.3,
        )
    )
    ax.text(xy[0] + wh[0] / 2, xy[1] + wh[1] / 2, text, ha="center", va="center", fontsize=fontsize)


def _diff_mode_cm_flow(output_dir: Path | None) -> Path:
    """差模/共模输入下两管电流与 R_E 电流的流向对比（β=100，R_C=5kΩ，R_E=10kΩ）。"""
    fig, axes = panel_grid(2, width=4.8, height=3.8)

    def draw(ax, mode):
        info = {}

        def pair(d):
            d += elm.Line().at((0.4, 3.9)).to((5.2, 3.9))
            d += elm.Label().at((5.25, 3.9)).label("$+V_{CC}$", loc="right", fontsize=9)
            q1 = d.add(elm.BjtNpn(circle=True).at((0.9, 1.8)))
            q2 = d.add(elm.BjtNpn(circle=True).at((3.5, 1.8)))
            c1, c2 = q1.absanchors["collector"], q2.absanchors["collector"]
            e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
            b1, b2 = q1.absanchors["base"], q2.absanchors["base"]
            d += elm.Resistor().at((c1[0], 3.9)).down().to(c1).label("$R_C$", loc="bottom", fontsize=8)
            d += elm.Resistor().at((c2[0], 3.9)).down().to(c2).label("$R_C$", loc="bottom", fontsize=8)
            d += elm.Line().at(e1).down().to((e1[0], 0.5))
            d += elm.Line().at(e2).down().to((e2[0], 0.5))
            d += elm.Line().at((e1[0], 0.5)).to((e2[0], 0.5))
            d += elm.Resistor().at((3.0, 0.5)).down().to((3.0, -0.5))
            d += elm.Ground().at((3.0, -0.5))
            d += elm.Line().at(b1).left().to((0.25, 1.8))
            d += elm.Line().at(b2).left().to((2.55, 1.8))
            d += elm.Label().at((0.15, 1.8)).label("$v_{i1}$", loc="top", fontsize=9)
            d += elm.Label().at((2.45, 1.8)).label("$v_{i2}$", loc="top", fontsize=9)
            info.update(c1=c1, c2=c2)

        circuit(ax, pair, fontsize=8)
        c1, c2 = info["c1"], info["c2"]
        ax.text(2.64, 0.05, "$R_E$", ha="right", va="center", fontsize=9)
        if mode == "diff":
            arrow(ax, (c1[0] - 0.28, 3.65), (c1[0] - 0.28, 2.95), text="增", color=SECONDARY, lw=1.5,
                  text_offset=(-0.38, 0.0), fontsize=8.5)
            arrow(ax, (c2[0] - 0.28, 2.95), (c2[0] - 0.28, 3.65), text="减", color=PRIMARY, lw=1.5,
                  text_offset=(-0.38, 0.0), fontsize=8.5)
            ax.text(3.3, 0.15, "$\\Delta i_E=0$", ha="left", va="center", fontsize=9, color=SECONDARY)
            ax.text(3.4, -1.38, "R_E 上信号电流为 0，对差模相当于交流接地", ha="center", fontsize=8.3, color="#333333")
            ax.set_title("(a) 差模输入：两管电流反向变化", fontsize=9.5)
        else:
            arrow(ax, (c1[0] - 0.28, 3.65), (c1[0] - 0.28, 2.95), text="增", color=SECONDARY, lw=1.5,
                  text_offset=(-0.38, 0.0), fontsize=8.5)
            arrow(ax, (c2[0] - 0.28, 3.65), (c2[0] - 0.28, 2.95), text="增", color=SECONDARY, lw=1.5,
                  text_offset=(-0.38, 0.0), fontsize=8.5)
            arrow(ax, (3.35, 0.35), (3.35, -0.35), text="$2\\Delta i$", color=SECONDARY, lw=1.6,
                  text_offset=(0.48, 0.0), fontsize=8.5)
            ax.text(3.4, -1.38, "R_E 上电流加倍，每管等效看到 2R_E，共模被压住", ha="center", fontsize=8.3, color="#333333")
            ax.set_title("(b) 共模输入：两管电流同向变化", fontsize=9.5)
        ax.set_xlim(-0.2, 6.3)
        ax.set_ylim(-1.75, 4.65)

    draw(axes[0], "diff")
    draw(axes[1], "cm")
    return save(fig, "2.8", "diff-mode-cm-flow", output_dir)


def _diff_four_configs(output_dir: Path | None) -> Path:
    """四种输入/输出接法并排：β=100、R_C=5kΩ、R_E=10kΩ、r_be=2kΩ，双端 -250、单端 -125。"""
    fig, axes = panel_grid(4, ncols=2, width=4.3, height=3.0)

    def builder(input_mode, output_mode):
        def build_pair(d):
            d += elm.Line().at((0.4, 3.9)).to((4.4, 3.9))
            d += elm.Label().at((4.45, 3.9)).label("$+V_{CC}$", loc="right", fontsize=8)
            q1 = d.add(elm.BjtNpn(circle=True).at((0.9, 1.8)))
            q2 = d.add(elm.BjtNpn(circle=True).at((3.0, 1.8)))
            c1, c2 = q1.absanchors["collector"], q2.absanchors["collector"]
            e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
            b1, b2 = q1.absanchors["base"], q2.absanchors["base"]
            d += elm.Resistor().at((c1[0], 3.9)).down().to(c1).label("$R_C$", loc="bottom", fontsize=7.5)
            d += elm.Resistor().at((c2[0], 3.9)).down().to(c2).label("$R_C$", loc="bottom", fontsize=7.5)
            d += elm.Line().at(e1).down().to((e1[0], 0.0))
            d += elm.Line().at(e2).down().to((e2[0], 0.0))
            d += elm.Line().at((e1[0], 0.0)).to((e2[0], 0.0))
            d += elm.Resistor().at((3.0, 0.0)).down().to((3.0, -0.9)).label("$R_E$", loc="bottom", fontsize=7.5)
            d += elm.Ground().at((3.0, -0.9))
            d += elm.Line().at(b1).left().to((0.35, 1.8))
            d += elm.Line().at((0.35, 1.8)).down().to((0.35, 0.9))
            d += elm.SourceV().at((0.35, 0.15)).up().to((0.35, 0.9)).label("$v_{i1}$", loc="left", fontsize=8)
            d += elm.Ground().at((0.35, 0.15))
            d += elm.Line().at(b2).left().to((2.35, 1.8))
            d += elm.Line().at((2.35, 1.8)).down().to((2.35, 0.9))
            if input_mode == "double":
                d += elm.SourceV().at((2.35, 0.15)).up().to((2.35, 0.9)).label("$v_{i2}$", loc="left", fontsize=8)
                d += elm.Ground().at((2.35, 0.15))
            else:
                d += elm.Ground().at((2.35, 0.9))
            if output_mode == "double":
                d += elm.Dot(open=True).at(c1)
                d += elm.Dot(open=True).at(c2)
                d += elm.Label().at((c1[0] + 0.22, 2.68)).label("$+$", fontsize=10, color=PRIMARY)
                d += elm.Label().at((c2[0] - 0.22, 2.68)).label("$-$", fontsize=10, color=PRIMARY)
                d += elm.Label().at((2.7, 3.0)).label("$v_o$", fontsize=9, color=PRIMARY)
            else:
                d += elm.Dot(open=True).at(c2)
                d += elm.Line().at(c2).right().to((4.7, c2[1]))
                d += elm.Label().at((4.78, c2[1])).label("$v_o$", loc="right", fontsize=9, color=PRIMARY)

        return build_pair

    configs = [
        ("double", "double", "(a) 双入双出：$A_{vd}=2A_{vd1}=-250$\nCMRR $\\to\\infty$", "双端输出：取两集电极之差"),
        ("double", "single", "(b) 双入单出：$A_{vd}=A_{vd1}=-125$\nCMRR $=500$（54 dB）", "单端输出：只取一管"),
        ("single", "double", "(c) 单入双出：$A_{vd}=2A_{vd1}=-250$\nCMRR $\\to\\infty$", "双端输出：取两集电极之差"),
        ("single", "single", "(d) 单入单出：$A_{vd}=A_{vd1}=-125$\nCMRR $=500$（54 dB）", "单端输出：只取一管"),
    ]
    for ax, (im, om, title, note) in zip(axes, configs):
        circuit(ax, builder(im, om), fontsize=8)
        ax.set_xlim(-0.5, 5.7)
        ax.set_ylim(-2.05, 4.7)
        ax.set_title(title, fontsize=9)
        ax.text(2.6, -1.72, note, ha="center", fontsize=8, color="#555555")
    return save(fig, "2.8", "diff-four-configs", output_dir)


def _diff_four_example(output_dir: Path | None) -> Path:
    """算一遍数值对比：双端 250、单端 125；单端 A_vc=0.25、CMRR=500（约 54 dB）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.3)
    ax1.bar(["双端输出", "单端输出"], [250, 125], color=[PRIMARY, SKY], width=0.55)
    ax1.text(0, 258, "250", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(1, 133, "125", ha="center", fontsize=9.5, color="#333333")
    ax1.text(0.5, 190, "双端 = 2 × 单端", ha="center", fontsize=9, color=SECONDARY)
    ax1.set_ylim(0, 300)
    ax1.set_ylabel("$|A_{vd}|$（倍）")
    ax1.set_title("(a) 差模增益：双端是单端的 2 倍", fontsize=9.5)
    ax1.grid(True, axis="y", ls="--")

    ax2.bar(["双端输出", "单端输出"], [0.0, 0.25], color=[PRIMARY, SKY], width=0.55)
    ax2.text(0, 0.02, "0（完全抵消）", ha="center", fontsize=8.8, color=PRIMARY)
    ax2.text(1, 0.262, "0.25", ha="center", fontsize=9.5, color="#333333")
    ax2.text(0, 0.18, "CMRR $\\to\\infty$", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(1, 0.335, "CMRR $=125/0.25=500$\n$\\approx 54$ dB", ha="center", fontsize=8.3, color=SECONDARY)
    ax2.set_ylim(0, 0.43)
    ax2.set_ylabel("$|A_{vc}|$（倍）")
    ax2.set_title("(b) 共模增益越小，CMRR 越大", fontsize=9.5)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "2.8", "diff-four-example", output_dir)


def _opamp_internal_blocks(output_dir: Path | None) -> Path:
    """集成运放内部四级框图：输入级、中间级、输出级串联，偏置电路贯穿。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    boxes = [
        (1.0, 3.5, 2.8, 1.5, "输入级\n差动放大电路\n高 $R_i$、高 CMRR", PRIMARY),
        (4.6, 3.5, 2.8, 1.5, "中间级\n共射放大电路\n提供高电压增益", SKY),
        (8.2, 3.5, 2.8, 1.5, "输出级\n互补对称 OCL\n低 $R_o$、大摆幅", GREEN),
    ]
    for x, y, w, h, text, color in boxes:
        _box(ax, (x, y), (w, h), text, color, fontsize=9.5)
    _box(ax, (4.6, 1.0), (2.8, 1.3), "偏置电路\n恒流源提供稳定偏置", ORANGE, fontsize=9.5, fill="#FFF4E0")
    _arrow(ax, (0.25, 4.25), (1.0, 4.25))
    ax.text(0.6, 4.55, "输入 $v_i$", ha="center", fontsize=9.5)
    _arrow(ax, (3.8, 4.25), (4.6, 4.25))
    _arrow(ax, (7.4, 4.25), (8.2, 4.25))
    _arrow(ax, (11.0, 4.25), (11.9, 4.25))
    ax.text(12.15, 4.25, "输出 $v_o$", va="center", fontsize=9.5)
    for x in (2.4, 6.0, 9.6):
        _arrow(ax, (6.0, 2.3), (x, 3.5), color=ORANGE, lw=1.2)
    ax.text(6.0, 0.5, "三级串联：输入级只放大差值、压掉共模；中间级补足增益；输出级负责带负载",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(6.0, 5.75, "信号流向：差分输入 $\\to$ 电压放大 $\\to$ 功率输出", ha="center", fontsize=10, color=PRIMARY)
    ax.set_title("集成运放内部四级：三个放大级接力，偏置电流源贯穿", fontsize=10.5)
    return save(fig, "2.8", "opamp-internal-blocks", output_dir)


def _virtual_short_open(output_dir: Path | None) -> Path:
    """虚短虚断：开环特性斜率 A_vo=10^5、饱和 ±10 V，线性区只有 ±0.1 mV 宽。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    vd = np.linspace(-200, 200, 801)
    vo = np.clip(1e5 * vd * 1e-6, -10, 10)
    ax1.plot(vd, vo, color=PRIMARY, lw=1.9)
    ax1.axhline(10, color=GREY, ls=":", lw=0.9)
    ax1.axhline(-10, color=GREY, ls=":", lw=0.9)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.annotate("线性区只有 $\\pm0.1$ mV 宽\n斜率 $A_{vo}=10^5$", xy=(0, 0), xytext=(-190, 5.5),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(-190, 10.8, "饱和 +10 V", fontsize=8, color=GREY)
    ax1.text(-190, -12.0, "饱和 -10 V", fontsize=8, color=GREY)
    ax1.text(8, -8.6, "负反馈把工作点锁在 $v_d\\approx 0$ 附近\n$\\Rightarrow$ 两输入端电压几乎相等（虚短）",
             fontsize=8.3, color="#333333")
    ax1.set_xlim(-200, 200)
    ax1.set_ylim(-13.2, 13.2)
    ax1.set_xlabel("差模输入 $v_+ - v_-$ ($\\mu$V)")
    ax1.set_ylabel("输出 $v_o$ (V)")
    ax1.set_title("(a) 开环特性：增益极大，线性区极窄", fontsize=9.5)
    ax1.grid(True, ls="--")

    def op(d):
        op_el = d.add(elm.Opamp().at((0, 0)))
        d += elm.Line().at(op_el.in1).left().to((-0.8, 0.625))
        d += elm.Label().at((-0.95, 0.625)).label("$v_-$", loc="left", fontsize=10)
        d += elm.Line().at(op_el.in2).left().to((-0.8, -0.625))
        d += elm.Label().at((-0.95, -0.625)).label("$v_+$", loc="left", fontsize=10)
        d += elm.Line().at(op_el.out).right().to((2.8, 0))
        d += elm.Label().at((2.95, 0)).label("$v_o$", loc="right", fontsize=10)
        d += elm.Label().at((1.0, 1.45)).label("虚短：$v_+\\approx v_-$", color=PRIMARY, fontsize=9)
        d += elm.Label().at((1.0, -1.45)).label("虚断：$i_+=i_-\\approx 0$", color=SECONDARY, fontsize=9)

    circuit(ax2, op, fontsize=9)
    ax2.set_xlim(-1.6, 4.0)
    ax2.set_ylim(-2.0, 1.9)
    ax2.set_title("(b) 负反馈下的两条近似：电压相等、电流为零", fontsize=9.5)
    return save(fig, "2.8", "virtual-short-open", output_dir)


def _opamp_gain_ratio(output_dir: Path | None) -> Path:
    """反相/同相闭环增益随 R_f/R_1 的变化：同相 1+x、反相 -x。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    x = np.linspace(0, 8, 300)
    ax.plot(x, 1 + x, color=PRIMARY, lw=1.9, label="同相：$A_{vf}=1+R_f/R_1$")
    ax.plot(x, -x, color=SECONDARY, lw=1.9, label="反相：$A_{vf}=-R_f/R_1$")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.plot([0], [1], "o", color=PRIMARY, ms=6)
    ax.annotate("$R_f=0$：电压跟随器，$v_o=v_i$", xy=(0, 1), xytext=(0.4, 6.8), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([1], [2], "o", color=PRIMARY, ms=5)
    ax.plot([1], [-1], "o", color=SECONDARY, ms=5)
    ax.annotate("$R_f=R_1$：同相 2 倍", xy=(1, 2), xytext=(2.2, 4.2), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("反相 -1 倍（反号）", xy=(1, -1), xytext=(2.0, -4.2), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 8)
    ax.set_ylim(-8.6, 9.4)
    ax.set_xlabel("电阻比 $R_f/R_1$")
    ax.set_ylabel("闭环电压增益 $A_{vf}$ (V/V)")
    ax.set_title("闭环增益只由电阻比决定：同相永远不小于 1，反相带负号")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False)
    return save(fig, "2.8", "opamp-gain-ratio", output_dir)


def _opamp_summing(output_dir: Path | None) -> Path:
    """反相加法器：多路输入经各自电阻汇到虚地节点，电流相加后流过 R_f。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=4.2)

    def summing(d):
        op = d.add(elm.Opamp().at((0, 0)).label("$A$"))
        d += elm.Line().at(op.in2).left().to((-0.5, -0.625))
        d += elm.Line().at((-0.5, -0.625)).down().to((-0.5, -1.5))
        d += elm.Ground().at((-0.5, -1.5))
        d += elm.Line().at(op.in1).left().to((-0.9, 0.625))
        d += elm.Dot().at((-0.9, 0.625))
        for y, res, src in (
            (2.3, "$R_1$", "$v_{i1}$"),
            (0.625, "$R_2$", "$v_{i2}$"),
            (-0.85, "$R_3$", "$v_{i3}$"),
        ):
            d += elm.SourceV().at((-5.2, y - 0.6)).up().to((-5.2, y))
            d += elm.Ground().at((-5.2, y - 0.6))
            d += elm.Label().at((-6.0, y)).label(src, fontsize=9)
            d += elm.Resistor().at((-5.2, y)).right().to((-2.6, y)).label(res, loc="top", fontsize=9)
            d += elm.Line().at((-2.6, y)).right().to((-1.5, y))
        d += elm.Line().at((-1.5, 2.3)).down().to((-1.5, -0.85))
        d += elm.Line().at((-1.5, 0.625)).right().to((-0.9, 0.625))
        d += elm.Line().at((3.3, 0)).up().to((3.3, 3.1))
        d += elm.Line().at((3.3, 3.1)).left().to((-0.9, 3.1))
        d += elm.Resistor().at((-0.9, 3.1)).down().to((-0.9, 0.625)).label("$R_f$", loc="bottom", fontsize=9)
        d += elm.Line().at(op.out).right().to((4.0, 0))
        d += elm.Dot(open=True).at((4.0, 0))
        d += elm.Label().at((4.15, 0.3)).label("$v_o$", fontsize=10)
        d += elm.Label().at((1.9, -2.4)).label(
            "$v_o=-\\left(\\dfrac{R_f}{R_1}v_{i1}+\\dfrac{R_f}{R_2}v_{i2}+\\dfrac{R_f}{R_3}v_{i3}\\right)$",
            fontsize=10, color=PRIMARY)
        d += elm.Label().at((1.2, 3.55)).label("各支路电流在虚地节点相加，全部流过 $R_f$", fontsize=8.5,
                                              color="#555555")

    circuit(ax, summing, fontsize=9)
    ax.annotate("虚地 $v_-\\approx 0$", xy=(-0.9, 0.625), xytext=(0.2, 2.2), fontsize=8.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(-6.8, 5.4)
    ax.set_ylim(-3.1, 4.3)
    ax.set_title("反相加法器：多路电流在虚地汇合，输出电压是加权和的相反数", fontsize=10)
    return save(fig, "2.8", "opamp-summing", output_dir)


def _opamp_subtractor(output_dir: Path | None) -> Path:
    """减法器：v_i1 经 R1 到反相端、R_f 反馈；v_i2 经 R2 到同相端、R3 接地。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=4.0)

    def subtractor(d):
        op = d.add(elm.Opamp().at((0, 0)).label("$A$"))
        d += elm.Line().at(op.in1).left().to((-1.0, 0.625))
        d += elm.Dot().at((-1.0, 0.625))
        d += elm.Resistor().at((-1.0, 0.625)).left().to((-2.8, 0.625)).label("$R_1$", loc="top", fontsize=9)
        d += elm.Line().at((-2.8, 0.625)).left().to((-3.6, 0.625))
        d += elm.SourceV().at((-4.4, 0.625)).to((-3.6, 0.625)).label("$v_{i1}$", loc="top", fontsize=9)
        d += elm.Line().at((-4.4, 0.625)).left().to((-5.4, 0.625))
        d += elm.Line().at((-5.4, 0.625)).down().to((-5.4, 0.0))
        d += elm.Ground().at((-5.4, 0.0))
        d += elm.Line().at((3.2, 0)).up().to((3.2, 2.7))
        d += elm.Line().at((3.2, 2.7)).left().to((-1.0, 2.7))
        d += elm.Resistor().at((-1.0, 2.7)).down().to((-1.0, 0.625)).label("$R_f$", loc="bottom", fontsize=9)
        d += elm.Line().at(op.out).right().to((4.0, 0))
        d += elm.Dot(open=True).at((4.0, 0))
        d += elm.Label().at((4.15, 0.3)).label("$v_o$", fontsize=10)
        d += elm.Line().at(op.in2).left().to((-1.0, -0.625))
        d += elm.Dot().at((-1.0, -0.625))
        d += elm.Resistor().at((-1.0, -0.625)).left().to((-2.6, -0.625)).label("$R_2$", loc="top", fontsize=9)
        d += elm.Line().at((-2.6, -0.625)).left().to((-3.6, -0.625))
        d += elm.SourceV().at((-4.4, -0.625)).to((-3.6, -0.625)).label("$v_{i2}$", loc="top", fontsize=9)
        d += elm.Line().at((-4.4, -0.625)).left().to((-5.4, -0.625))
        d += elm.Line().at((-5.4, -0.625)).down().to((-5.4, -1.6))
        d += elm.Ground().at((-5.4, -1.6))
        d += elm.Resistor().at((-1.0, -0.625)).down().to((-1.0, -1.8)).label("$R_3$", loc="bottom", fontsize=9)
        d += elm.Ground().at((-1.0, -1.8))
        d += elm.Label().at((1.9, -2.55)).label(
            "当 $R_1=R_2$、$R_f=R_3$ 时：$v_o=\\dfrac{R_f}{R_1}(v_{i2}-v_{i1})$", fontsize=10, color=PRIMARY)

    circuit(ax, subtractor, fontsize=9)
    ax.set_xlim(-6.1, 5.0)
    ax.set_ylim(-3.2, 3.3)
    ax.set_title("减法器：两路信号分别进反相端与同相端，输出只留下它们的差", fontsize=10)
    return save(fig, "2.8", "opamp-subtractor", output_dir)


def _opamp_integrator_wave(output_dir: Path | None) -> Path:
    """积分器/微分器波形：RC=1 ms，方波 ±1 V（周期 4 ms）→ 三角波 ±1 V；三角波 → 方波。"""
    fig, axes = panel_grid(4, ncols=2, width=3.8, height=2.3)
    t = np.linspace(0, 8, 1601)
    sq = np.where((t % 4) < 2, 1.0, -1.0)
    w = np.where((t % 4) < 2, t % 4, 4 - (t % 4))
    tri_int = 1.0 - w
    tri_in = np.where((t % 4) < 2, -1 + (t % 4), 3 - (t % 4))
    sq_out = np.where((t % 4) < 2, -1.0, 1.0)

    for ax, y, color, title, ylab in (
        (axes[0], sq, PRIMARY, "(a) 积分器输入：方波 $\\pm1$ V", "输入 $v_i$ (V)"),
        (axes[2], tri_int, SECONDARY, "积分器输出：三角波（每半周一次斜坡）", "输出 $v_o$ (V)"),
        (axes[1], tri_in, PRIMARY, "(b) 微分器输入：三角波", "输入 $v_i$ (V)"),
        (axes[3], sq_out, SECONDARY, "微分器输出：方波（斜率为正时输出 -1 V）", "输出 $v_o$ (V)"),
    ):
        ax.plot(t, y, color=color, lw=1.7)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(0, 8)
        ax.set_ylim(-1.45, 1.85)
        ax.set_yticks([-1, 0, 1])
        ax.set_ylabel(ylab, fontsize=8.5)
        ax.set_title(title, fontsize=8.8)
        ax.grid(True, ls="--")
        ax.tick_params(labelsize=8)
    axes[2].set_xlabel("时间 (ms)", fontsize=8.5)
    axes[3].set_xlabel("时间 (ms)", fontsize=8.5)
    axes[2].text(4.0, 1.48, "RC=1 ms：+1 V 持续 2 ms $\\to$ 输出下降 2 V", ha="center", fontsize=7.8, color="#333333")
    axes[3].text(4.0, 1.48, "上升段斜率 +1 V/ms，下降段 -1 V/ms", ha="center", fontsize=7.8, color="#333333")
    return save(fig, "2.8", "opamp-integrator-wave", output_dir)


def _opamp_log_exp(output_dir: Path | None) -> Path:
    """对数/指数放大器传输特性：V_T=26 mV；对数取 I_S R=1 μV，指数取 I_S R=1 mV。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    vt = 0.026
    vi_log = np.logspace(-5, 1, 400)
    vo_log = -vt * np.log(vi_log / 1e-6)
    ax1.semilogx(vi_log, vo_log, color=PRIMARY, lw=1.9)
    for v in (1e-5, 1e-3, 1e-1):
        ax1.plot([v], [-vt * np.log(v / 1e-6)], "o", color=SECONDARY, ms=4)
    ax1.annotate("输入每乘 10\n输出只降 $V_T\\ln10\\approx 60$ mV", xy=(1e-3, -vt * np.log(1e-3 / 1e-6)),
                 xytext=(2e-5, -0.31), fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(1e-5, 10)
    ax1.set_ylim(-0.42, 0.05)
    ax1.set_xticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10],
                   ["0.01 mV", "0.1 mV", "1 mV", "10 mV", "0.1 V", "1 V", "10 V"])
    ax1.set_xlabel("输入 $v_i$ (V，对数刻度)")
    ax1.set_ylabel("输出 $v_o$ (V)")
    ax1.set_title("(a) 对数放大器：$v_o\\approx -V_T\\ln(v_i/I_SR)$", fontsize=9)
    ax1.grid(True, which="both", ls="--")

    vi_exp = np.linspace(0, 0.26, 400)
    vo_exp = np.clip(-1e-3 * np.exp(vi_exp / vt), -10, 0)
    ax2.plot(vi_exp, vo_exp, color=SECONDARY, lw=1.9)
    ax2.axhline(-10, color=GREY, ls="--", lw=1.0)
    ax2.text(0.01, -9.3, "饱和（电源轨 -10 V）", fontsize=8, color=GREY)
    ax2.plot([0.239], [-10], "o", color=PRIMARY, ms=5)
    ax2.annotate("输入只升到 0.24 V\n输出就撞到 -10 V", xy=(0.239, -10), xytext=(0.055, -6.0), fontsize=8.2,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.145, -2.4, "输入每 +60 mV\n输出幅度 ×10", fontsize=8.3, color="#333333")
    ax2.set_xlim(0, 0.26)
    ax2.set_ylim(-11.2, 0.8)
    ax2.set_xlabel("输入 $v_i$ (V)")
    ax2.set_ylabel("输出 $v_o$ (V)")
    ax2.set_title("(b) 指数放大器：$v_o\\approx -I_SR\\,e^{v_i/V_T}$", fontsize=9)
    ax2.grid(True, ls="--")
    return save(fig, "2.8", "opamp-log-exp", output_dir)


def _opamp_instrumentation(output_dir: Path | None) -> Path:
    """三运放仪表放大器：第一级由 R_G 定增益 1+2R1/R_G，第二级等电阻减法器取差。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=4.6)

    def ia(d):
        a1 = d.add(elm.Opamp().at((-3.0, 2.3)).flip().label("$A_1$", loc="top", fontsize=9))
        a2 = d.add(elm.Opamp().at((-3.0, -1.9)).label("$A_2$", loc="bottom", fontsize=9))
        a3 = d.add(elm.Opamp().at((3.0, 0.2)).label("$A_3$", loc="top", fontsize=9))
        d += elm.Line().at(a1.in2).left().to((-5.4, a1.in2[1]))
        d += elm.SourceV().at((-5.4, 1.8)).up().to((-5.4, a1.in2[1]))
        d += elm.Ground().at((-5.4, 1.8))
        d += elm.Label().at((-6.2, 2.35)).label("$v_{i1}$", fontsize=9)
        d += elm.Line().at(a2.in2).left().to((-5.4, a2.in2[1]))
        d += elm.SourceV().at((-5.4, -3.7)).up().to((-5.4, a2.in2[1]))
        d += elm.Ground().at((-5.4, -3.7))
        d += elm.Label().at((-6.2, -2.6)).label("$v_{i2}$", fontsize=9)
        d += elm.Line().at(a1.in1).left().to((-3.9, a1.in1[1]))
        d += elm.Dot().at((-3.9, a1.in1[1]))
        d += elm.Line().at(a2.in1).left().to((-3.9, a2.in1[1]))
        d += elm.Dot().at((-3.9, a2.in1[1]))
        d += elm.Resistor().at((-3.9, a1.in1[1])).down().to((-3.9, a2.in1[1])).label("$R_G$", loc="bottom", fontsize=9)
        d += elm.Line().at((-3.9, a1.in1[1])).left().to((-6.6, a1.in1[1]))
        d += elm.Line().at((-6.6, a1.in1[1])).up().to((-6.6, 4.1))
        d += elm.Resistor().at((-6.6, 4.1)).right().to((-4.4, 4.1)).label("$R_1$", loc="top", fontsize=9)
        d += elm.Line().at((-4.4, 4.1)).right().to((0.3, 4.1))
        d += elm.Line().at((0.3, 4.1)).down().to((0.3, a1.out[1]))
        d += elm.Line().at(a1.out).right().to((0.3, a1.out[1]))
        d += elm.Line().at((-3.9, a2.in1[1])).left().to((-6.6, a2.in1[1]))
        d += elm.Line().at((-6.6, a2.in1[1])).down().to((-6.6, -4.4))
        d += elm.Resistor().at((-6.6, -4.4)).right().to((-4.4, -4.4)).label("$R_1$", loc="bottom", fontsize=9)
        d += elm.Line().at((-4.4, -4.4)).right().to((0.3, -4.4))
        d += elm.Line().at((0.3, -4.4)).up().to((0.3, a2.out[1]))
        d += elm.Line().at(a2.out).right().to((0.3, a2.out[1]))
        d += elm.Line().at((0.3, a1.out[1])).right().to((0.9, a1.out[1]))
        d += elm.Line().at((0.9, a1.out[1])).down().to((0.9, a3.in1[1]))
        d += elm.Resistor().at((0.9, a3.in1[1])).right().to((2.1, a3.in1[1])).label("$R$", loc="top", fontsize=8.5)
        d += elm.Line().at((2.1, a3.in1[1])).right().to(a3.in1)
        d += elm.Line().at((0.3, a2.out[1])).right().to((0.9, a2.out[1]))
        d += elm.Line().at((0.9, a2.out[1])).up().to((0.9, a3.in2[1]))
        d += elm.Resistor().at((0.9, a3.in2[1])).right().to((2.1, a3.in2[1])).label("$R$", loc="top", fontsize=8.5)
        d += elm.Line().at((2.1, a3.in2[1])).right().to(a3.in2)
        d += elm.Dot().at((2.5, a3.in1[1]))
        d += elm.Line().at((2.5, a3.in1[1])).up().to((2.5, 1.9))
        d += elm.Resistor().at((2.5, 1.9)).right().to((4.3, 1.9)).label("$R_f$", loc="top", fontsize=8.5)
        d += elm.Line().at((4.3, 1.9)).right().to((5.7, 1.9))
        d += elm.Line().at((5.7, 1.9)).down().to((5.7, a3.out[1]))
        d += elm.Line().at(a3.out).right().to((6.3, a3.out[1]))
        d += elm.Dot().at((5.7, a3.out[1]))
        d += elm.Dot(open=True).at((6.3, a3.out[1]))
        d += elm.Label().at((6.45, a3.out[1] + 0.3)).label("$v_o$", loc="right", fontsize=10)
        d += elm.Dot().at((2.4, a3.in2[1]))
        d += elm.Resistor().at((2.4, a3.in2[1])).down().to((2.4, -1.6)).label("$R$", loc="bottom", fontsize=8.5)
        d += elm.Ground().at((2.4, -1.6))
        d += elm.Label().at((-5.35, 0.15)).label("共模：$R_G$ 无电流\n差模：$R_G$ 上有电流", fontsize=8.3, color=PRIMARY)
        d += elm.Label().at((4.4, -1.15)).label("第二级：等电阻减法器", fontsize=8.5, color="#555555")
        d += elm.Label().at((3.6, -2.7)).label(
            "$v_o=\\left(1+\\dfrac{2R_1}{R_G}\\right)(v_{i2}-v_{i1})$", fontsize=10.5, color=PRIMARY)

    circuit(ax, ia, fontsize=8.5)
    ax.set_xlim(-7.4, 7.2)
    ax.set_ylim(-3.4, 5.0)
    ax.set_title("三运放仪表放大器：第一级高阻缓冲并定增益，第二级取差消共模", fontsize=10)
    return save(fig, "2.8", "opamp-instrumentation", output_dir)


def _opamp_single_comparator(output_dir: Path | None) -> Path:
    """单限比较器：V_REF=2 V，V_OH=5 V，V_OL=0 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    v_ref = 2.0
    vi = np.linspace(0, 4, 801)
    vo = np.where(vi > v_ref, 5.0, 0.0)
    ax1.plot(vi, vo, color=PRIMARY, lw=2.0)
    ax1.axvline(v_ref, color=GREY, ls="--", lw=1.0)
    ax1.axhline(5, color=GREY, ls=":", lw=0.8)
    ax1.axhline(0, color=GREY, ls=":", lw=0.8)
    ax1.text(v_ref + 0.08, -0.55, "$V_{REF}$", fontsize=9, color="#333333")
    ax1.text(0.15, 5.25, "$V_{OH}$", fontsize=9, color="#333333")
    ax1.text(0.15, 0.25, "$V_{OL}$", fontsize=9, color="#333333")
    ax1.text(3.1, 3.6, "$v_i>V_{REF}$：高", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(0.9, 2.0, "$v_i<V_{REF}$：低", ha="center", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 4)
    ax1.set_ylim(-0.9, 5.8)
    ax1.set_xlabel("输入 $v_i$ (V)")
    ax1.set_ylabel("输出 $v_o$ (V)")
    ax1.set_title("(a) 单限比较器：一刀切在 $V_{REF}$", fontsize=9.5)
    ax1.grid(True, ls="--")

    t = np.linspace(0, 2, 801)
    vin = 2.0 + 1.4 * np.sin(2 * np.pi * t)
    vout = np.where(vin > v_ref, 5.0, 0.0)
    ax2.plot(t, vin, color=SKY, lw=1.6, label="输入 $v_i$")
    ax2.plot(t, vout, color=PRIMARY, lw=1.8, label="输出 $v_o$")
    ax2.axhline(v_ref, color=GREY, ls="--", lw=1.0)
    ax2.text(0.03, v_ref + 0.12, "$V_{REF}$", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-0.7, 6.9)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("(b) 输入跨过 $V_{REF}$，输出立即翻转", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "2.8", "opamp-single-comparator", output_dir)


def _opamp_hysteresis(output_dir: Path | None) -> Path:
    """滞回比较器：取 R1=10kΩ、Rf=20kΩ、V_REF=2V、V_OH=5V、V_OL=0V，
    得 V_TH=3.0V、V_TL=1.33V、ΔV=1.67V；带噪声慢斜坡验证单限误翻、滞回不误翻。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 4.4))
    gs = fig.add_gridspec(3, 2, width_ratios=[1.0, 1.15], hspace=0.65, wspace=0.28)
    ax_l = fig.add_subplot(gs[:, 0])
    ax_in = fig.add_subplot(gs[0, 1])
    ax_one = fig.add_subplot(gs[1, 1], sharex=ax_in)
    ax_hys = fig.add_subplot(gs[2, 1], sharex=ax_in)

    v_oh, v_ol, v_ref = 5.0, 0.0, 2.0
    v_th, v_tl = 3.0, 4.0 / 3.0
    ax_l.plot([0, v_th], [v_ol, v_ol], color=PRIMARY, lw=2.0)
    ax_l.plot([v_th, v_th], [v_ol, v_oh], color=PRIMARY, lw=2.0)
    ax_l.plot([v_th, 4.5], [v_oh, v_oh], color=PRIMARY, lw=2.0)
    ax_l.plot([4.5, v_tl], [v_oh, v_oh], color=SECONDARY, lw=2.0, ls="--")
    ax_l.plot([v_tl, v_tl], [v_oh, v_ol], color=SECONDARY, lw=2.0, ls="--")
    ax_l.plot([v_tl, 0], [v_ol, v_ol], color=SECONDARY, lw=2.0, ls="--")
    ax_l.axvline(v_ref, color=GREY, ls=":", lw=1.0)
    ax_l.axvline(v_th, color=GREY, ls="--", lw=0.8)
    ax_l.axvline(v_tl, color=GREY, ls="--", lw=0.8)
    ax_l.text(v_ref - 0.08, 5.35, "$V_{REF}$", ha="right", fontsize=9, color=GREY)
    ax_l.text(v_th + 0.08, 5.35, "$V_{TH}$", ha="left", fontsize=9, color=PRIMARY)
    ax_l.text(v_tl - 0.08, 5.35, "$V_{TL}$", ha="right", fontsize=9, color=SECONDARY)
    ax_l.annotate("", xy=(v_th, 2.4), xytext=(v_tl, 2.4),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax_l.text((v_th + v_tl) / 2, 2.58, "$\\Delta V=1.67$ V", ha="center", fontsize=8.5, color=ORANGE)
    ax_l.text(0.12, v_oh + 0.16, "$V_{OH}=5$ V", fontsize=8.5, color="#333333")
    ax_l.text(0.12, v_ol + 0.16, "$V_{OL}=0$", fontsize=8.5, color="#333333")
    ax_l.annotate("", xy=(2.05, 0.02), xytext=(1.3, 0.02),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax_l.annotate("", xy=(v_th + 0.03, 2.9), xytext=(v_th + 0.03, 1.6),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax_l.annotate("", xy=(3.75, 5.02), xytext=(4.35, 5.02),
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax_l.annotate("", xy=(v_tl - 0.03, 1.6), xytext=(v_tl - 0.03, 2.9),
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax_l.text(2.9, 3.75, "上升沿看 $V_{TH}$", ha="right", fontsize=8.5, color=PRIMARY)
    ax_l.text(3.1, 3.75, "下降沿看 $V_{TL}$", ha="left", fontsize=8.5, color=SECONDARY)
    ax_l.set_xlim(0, 4.5)
    ax_l.set_ylim(-0.4, 5.8)
    ax_l.set_xlabel("输入 $v_i$ (V)")
    ax_l.set_ylabel("输出 $v_o$ (V)")
    ax_l.set_title("(a) 传输特性：回线方向决定翻转点", fontsize=9.5)
    ax_l.grid(True, ls="--")

    t = np.linspace(0, 10, 2001)
    v_in = 0.8 + 0.24 * t + 0.20 * np.sin(2 * np.pi * 2.3 * t) + 0.10 * np.sin(2 * np.pi * 4.7 * t + 0.4)
    one = np.where(v_in > v_ref, 1.0, 0.0)
    hys = np.zeros_like(v_in)
    state = 0.0
    for i, v in enumerate(v_in):
        if state == 0.0 and v > v_th:
            state = 1.0
        elif state == 1.0 and v < v_tl:
            state = 0.0
        hys[i] = state
    n_one = int(np.sum(np.abs(np.diff(one)) > 0))
    n_hys = int(np.sum(np.abs(np.diff(hys)) > 0))

    ax_in.plot(t, v_in, color=PRIMARY, lw=1.1)
    ax_in.axhline(v_ref, color=GREY, ls="--", lw=0.9)
    ax_in.axhline(v_th, color=PRIMARY, ls=":", lw=0.9)
    ax_in.axhline(v_tl, color=SECONDARY, ls=":", lw=0.9)
    ax_in.text(9.9, v_ref + 0.08, "$V_{REF}=2$ V", ha="right", fontsize=7.5, color=GREY)
    ax_in.text(9.9, v_th + 0.08, "$V_{TH}=3$ V", ha="right", fontsize=7.5, color=PRIMARY)
    ax_in.text(9.9, v_tl - 0.30, "$V_{TL}=1.33$ V", ha="right", fontsize=7.5, color=SECONDARY)
    ax_in.set_ylim(0.5, 3.5)
    ax_in.set_yticks([1, 2, 3])
    ax_in.set_ylabel("$v_i$ (V)", fontsize=8.5)
    ax_in.tick_params(labelsize=8, labelbottom=False)
    ax_in.set_title("(b) 输入带噪声缓慢上升", fontsize=9)
    ax_in.grid(True, ls="--")

    ax_one.plot(t, one, color=SECONDARY, lw=1.4, drawstyle="steps-post")
    ax_one.set_ylim(-0.2, 1.2)
    ax_one.set_yticks([0, 1], ["低", "高"])
    ax_one.set_ylabel("单限输出", fontsize=8.5)
    ax_one.tick_params(labelsize=8, labelbottom=False)
    ax_one.set_title("单限比较器：在 $V_{REF}$ 附近误翻（%d 次跳变）" % n_one, fontsize=9)
    ax_one.grid(True, ls="--")

    ax_hys.plot(t, hys, color=PRIMARY, lw=1.5, drawstyle="steps-post")
    ax_hys.set_ylim(-0.2, 1.2)
    ax_hys.set_yticks([0, 1], ["低", "高"])
    ax_hys.set_ylabel("滞回输出", fontsize=8.5)
    ax_hys.tick_params(labelsize=8)
    ax_hys.set_title("滞回比较器：回差 1.67 V 盖住噪声，只翻 %d 次" % n_hys, fontsize=9)
    ax_hys.set_xlabel("时间 (ms)", fontsize=9)
    ax_hys.grid(True, ls="--")
    fig.subplots_adjust(left=0.07, right=0.98, top=0.92, bottom=0.12, hspace=0.65, wspace=0.28)
    return save_svg(fig, "2.8", "opamp-hysteresis", output_dir)


def _opamp_window_comparator(output_dir: Path | None) -> Path:
    """窗口比较器：V_L=1.5 V、V_H=3.5 V，窗口内输出高电平。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    v_l, v_h = 1.5, 3.5
    vi = np.linspace(0, 5, 1001)
    vo = np.where((vi > v_l) & (vi < v_h), 5.0, 0.0)
    ax1.plot(vi, vo, color=PRIMARY, lw=2.0)
    ax1.axvline(v_l, color=GREY, ls="--", lw=0.9)
    ax1.axvline(v_h, color=GREY, ls="--", lw=0.9)
    ax1.text(v_l, -0.62, "$V_L$", ha="center", fontsize=9)
    ax1.text(v_h, -0.62, "$V_H$", ha="center", fontsize=9)
    ax1.text((v_l + v_h) / 2, 5.45, "窗口内：输出高", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(0.65, 2.7, "窗口外：低", ha="center", fontsize=8.5, color="#555555")
    ax1.text(4.35, 2.7, "窗口外：低", ha="center", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 5)
    ax1.set_ylim(-1.0, 6.0)
    ax1.set_xlabel("输入 $v_i$ (V)")
    ax1.set_ylabel("输出 $v_o$ (V)")
    ax1.set_title("(a) 传输特性：只有窗口内输出高电平", fontsize=9.5)
    ax1.grid(True, ls="--")

    ax2.set_xlim(0, 8.4)
    ax2.set_ylim(0, 4.6)
    ax2.axis("off")
    ax2.plot([0.5, 0.9], [2.2, 2.2], color="#333333", lw=1.2)
    ax2.plot([0.9, 0.9], [1.2, 3.2], color="#333333", lw=1.2)
    ax2.text(0.25, 2.35, "$v_i$", fontsize=10, va="center")
    _box(ax2, (1.5, 2.7), (2.4, 0.95), "比较器 A\n$v_i > V_H$ 时输出高", PRIMARY, fontsize=8.2)
    _box(ax2, (1.5, 0.75), (2.4, 0.95), "比较器 B\n$v_i < V_L$ 时输出高", PRIMARY, fontsize=8.2)
    _box(ax2, (4.7, 1.5), (2.3, 1.25), "或非门（NOR）\n两路都低才输出高", ORANGE, fontsize=8.2, fill="#FFF4E0")
    _arrow(ax2, (0.9, 3.2), (1.5, 3.15))
    _arrow(ax2, (0.9, 1.2), (1.5, 1.25))
    _arrow(ax2, (3.9, 3.15), (4.7, 2.45))
    _arrow(ax2, (3.9, 1.25), (4.7, 1.85))
    _arrow(ax2, (7.0, 2.15), (7.8, 2.15))
    ax2.text(7.85, 2.15, "$v_o$", fontsize=10, va="center")
    ax2.text(4.2, 0.25, "高电平 $\\Leftrightarrow$ $V_L < v_i < V_H$", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.set_title("(b) 两个单限比较器 + 或非门", fontsize=9.5)
    return save(fig, "2.8", "opamp-window-comparator", output_dir)


def _opamp_nonideal(output_dir: Path | None) -> Path:
    """实际运放：SR=1 V/μs 跟不上 100 kHz、5 V 正弦；闭环增益 10 时 A_vo=100 误差约 9%。"""
    fig, axes = panel_grid(3, width=4.3, height=3.6)

    ax = axes[0]
    t = np.linspace(0, 20, 2001)
    target = 5.0 * np.sin(2 * np.pi * 0.1 * t)
    sr, dt = 1.0, t[1] - t[0]
    out = np.zeros_like(t)
    for i in range(1, len(t)):
        out[i] = out[i - 1] + np.clip(target[i] - out[i - 1], -sr * dt, sr * dt)
    ax.plot(t, target, color=GREY, ls="--", lw=1.2, label="想要的正弦")
    ax.plot(t, out, color=PRIMARY, lw=1.8, label="实际输出")
    ax.text(0.5, -5.9, "要求斜率 $2\\pi fV_p=3.14$ V/$\\mu$s\n大于 SR=1 V/$\\mu$s $\\Rightarrow$ 跟不上",
            fontsize=8, color="#333333")
    ax.set_xlim(0, 20)
    ax.set_ylim(-6.6, 6.4)
    ax.set_xlabel("时间 ($\\mu$s)")
    ax.set_ylabel("输出 (V)")
    ax.set_title("(a) 压摆率受限：正弦被削成三角", fontsize=9.5)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=7.5)

    ax = axes[1]
    a = np.logspace(1, 6, 400)
    ideal = 10.0
    actual = a / (1 + 0.1 * a)
    ax.semilogx(a, actual, color=PRIMARY, lw=1.8)
    ax.axhline(ideal, color=GREY, ls="--", lw=1.0)
    ax.text(1.2e1, 7.8, "理想闭环增益 10（$1/F$）", fontsize=8, color=GREY)
    ax.plot([100.0], [100.0 / 11.0], "o", color=SECONDARY, ms=4)
    ax.annotate("A=100：9.09（低 9%）", xy=(100.0, 100.0 / 11.0), xytext=(1.5e1, 11.2), fontsize=7.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.plot([1e5], [1e5 / 10001.0], "o", color=SECONDARY, ms=4)
    ax.annotate("A=$10^5$：9.999（误差 0.01%）", xy=(1e5, 1e5 / 10001.0), xytext=(8e5, 10.9), ha="right",
                fontsize=7.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.set_xlim(10, 1e6)
    ax.set_ylim(0, 12.3)
    ax.set_xlabel("开环增益 $A_{vo}$")
    ax.set_ylabel("闭环增益 $A_{vf}$")
    ax.set_title("(b) 有限开环增益：实际增益略低", fontsize=9.5)
    ax.grid(True, which="both", ls="--")

    def model(d):
        op = d.add(elm.Opamp().at((0, 0)))
        d += elm.Line().at(op.in1).left().to((-0.7, 0.625))
        d += elm.Dot().at((-0.7, 0.625))
        d += elm.SourceI().at((-0.7, 1.9)).down().to((-0.7, 0.625)).label("$I_B$", loc="bottom", fontsize=8)
        d += elm.SourceV().at((-1.8, 0.625)).to((-0.7, 0.625)).label("$V_{OS}$", loc="top", fontsize=8)
        d += elm.Line().at((-2.3, 0.625)).to((-1.8, 0.625))
        d += elm.Label().at((-2.4, 0.625)).label("$v_-$", loc="left", fontsize=9)
        d += elm.Line().at(op.in2).left().to((-0.7, -0.625))
        d += elm.Dot().at((-0.7, -0.625))
        d += elm.SourceI().at((-0.7, -1.9)).up().to((-0.7, -0.625)).label("$I_B$", loc="top", fontsize=8)
        d += elm.Line().at((-0.7, -0.625)).left().to((-1.5, -0.625))
        d += elm.Label().at((-1.6, -0.625)).label("$v_+$", loc="left", fontsize=9)
        d += elm.Line().at(op.out).right().to((3.1, 0))
        d += elm.Dot(open=True).at((3.1, 0))
        d += elm.Label().at((3.2, 0.3)).label("$v_o$", loc="right", fontsize=9)

    circuit(axes[2], model, fontsize=8)
    axes[2].set_xlim(-3.6, 4.4)
    axes[2].set_ylim(-2.8, 2.4)
    axes[2].text(0.4, -2.35, "$V_{OS}$：mV 级；$I_B$：nA 级；$I_{OS}$ 为两输入 $I_B$ 之差",
                 ha="center", fontsize=8, color="#333333")
    axes[2].set_title("(c) 失调电压与偏置电流等效模型", fontsize=9.5)
    return save(fig, "2.8", "opamp-nonideal", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    setup_matplotlib()
    return [
        _noninverting(output_dir),
        _diff_mode_cm_flow(output_dir),
        _diff_four_configs(output_dir),
        _diff_four_example(output_dir),
        _opamp_internal_blocks(output_dir),
        _virtual_short_open(output_dir),
        _opamp_gain_ratio(output_dir),
        _opamp_summing(output_dir),
        _opamp_subtractor(output_dir),
        _opamp_integrator_wave(output_dir),
        _opamp_log_exp(output_dir),
        _opamp_instrumentation(output_dir),
        _opamp_single_comparator(output_dir),
        _opamp_hysteresis(output_dir),
        _opamp_window_comparator(output_dir),
        _opamp_nonideal(output_dir),
    ]
