"""2.14 电流源：基本镜像、Wilson 与共源共栅三种拓扑。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, OKABE_ITO, save_schemdraw

CHAPTERS = ["2.14"]


def _bases_bus(d, xoff: float, x1: float, x2: float):
    """把两只管子的基极用下方母线连起来，避开器件符号。"""
    d += elm.Line().at((xoff + x1, 1.2)).to((xoff + x1, -0.6))
    d += elm.Line().at((xoff + x1, -0.6)).to((xoff + x2, -0.6))
    d += elm.Line().at((xoff + x2, -0.6)).to((xoff + x2, 1.2))


def _diode_connect(d, q):
    """把基极与集电极短接，形成二极管连接。"""
    base = q.absanchors["base"]
    coll = q.absanchors["collector"]
    d += elm.Dot().at(base)
    d += elm.Line().at(base).to((base[0], coll[1]))
    d += elm.Line().at((base[0], coll[1])).to(coll)
    d += elm.Dot().at(coll)


def _ground_pair(d, q1, q2):
    for q in (q1, q2):
        e = q.absanchors["emitter"]
        d += elm.Line().at(e).to((e[0], 0))
        d += elm.Ground().at((e[0], 0))


def _ref_branch(d, coll):
    d += elm.Line().at(coll).to((coll[0], 3.0))
    d += elm.Resistor().at((coll[0], 3.0)).to((coll[0], 3.9)).label("R")
    d += elm.Label().at((coll[0], 4.14)).label("$V_{CC}$")
    d += elm.Label().at((coll[0] + 0.16, 2.3)).label("$I_{REF}$", color=OKABE_ITO["grey"])


def _output(d, q3):
    out = q3.absanchors["collector"]
    d += elm.Line().at(out).to((out[0], 3.9))
    d += elm.Arrow().at((out[0], 3.9)).to((out[0], 4.35)).label("$I_{OUT}$")


def _pair(d, xoff: float):
    q1 = d.add(elm.BjtNpn(circle=True).at((xoff + 0.7, 1.2)).label("$Q_1$", loc="left"))
    q2 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 1.2)).label("$Q_2$", loc="right"))
    _bases_bus(d, xoff, 0.7, 2.3)
    _diode_connect(d, q1)
    return q1, q2


def _basic(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    _ref_branch(d, q1.absanchors["collector"])
    _output(d, q2)
    _ground_pair(d, q1, q2)
    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(a) 基本镜像")


def _wilson(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    q3 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 2.7)))
    d += elm.Label().at((xoff + 1.95, 2.28)).label("$Q_3$")

    # Q3 发射极正对 Q2 集电极
    d += elm.Line().at(q3.absanchors["emitter"]).to(q2.absanchors["collector"])
    d += elm.Dot().at(q2.absanchors["collector"])

    # Q3 基极接 Q1 集电极
    c1 = q1.absanchors["collector"]
    d += elm.Line().at(c1).to((c1[0], 2.7))
    d += elm.Line().at((c1[0], 2.7)).to(q3.absanchors["base"])
    d += elm.Dot().at((c1[0], 2.7))
    _ref_branch(d, c1)
    _output(d, q3)
    _ground_pair(d, q1, q2)

    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(b) Wilson")


def _cascode(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    q3 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 2.7)))
    d += elm.Label().at((xoff + 1.95, 2.28)).label("$Q_3$")

    d += elm.Line().at(q3.absanchors["emitter"]).to(q2.absanchors["collector"])
    d += elm.Dot().at(q2.absanchors["collector"])

    b3 = q3.absanchors["base"]
    d += elm.Line().at(b3).to((b3[0] - 0.45, b3[1]))
    d += elm.Label().at((b3[0] - 0.5, b3[1] + 0.32)).label("$V_{BIAS}$", loc="right")

    _ref_branch(d, q1.absanchors["collector"])
    _output(d, q3)
    _ground_pair(d, q1, q2)

    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(c) Cascode")


def build(output_dir: Path | None = None) -> list[Path]:
    d = schemdraw.Drawing()
    d.config(fontsize=10, font=FONT_FAMILY)
    _basic(d, 0.0)
    _wilson(d, 4.4)
    _cascode(d, 8.8)
    return [
        save_schemdraw(d, "2.14", "current-source-topologies", output_dir),
        _isource_iv(output_dir),
        _isource_roles(output_dir),
        _ratio_bjt_mos(output_dir),
        _mos_ratio_unit(output_dir),
        _widlar_circuit(output_dir),
        _widlar_re_curve(output_dir),
        _widlar_example(output_dir),
        _wilson_flow(output_dir),
        _mirror_error_beta(output_dir),
        _wilson_zout(output_dir),
        _cascode_headroom(output_dir),
        _cascode_zout(output_dir),
        _diffpair_tail(output_dir),
        _active_load(output_dir),
        _class_ab_bias(output_dir),
        _output_impedance_slope(output_dir),
        _isource_iv_compare(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.14）：公式配图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.ticker import NullFormatter

from common import PRIMARY, SECONDARY
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#F7F9FC", fs=8.8, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", facecolor=fc,
                                edgecolor=color, lw=lw, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, zorder=3,
            linespacing=1.5)


def _arrow(ax, p0, p1, color="#333333", lw=1.2, rad=0.0, style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11, color=color, lw=lw,
                                 connectionstyle="arc3,rad=%.2f" % rad, zorder=4))


def _bases_bus_low(d, x1: float, x2: float, y: float = -1.4, inset: float = 0.32):
    """基极母线：从基极向左/右引出一点再下到地符号下方，绕开晶体管圆。"""
    d += elm.Line().at((x1, 1.2)).left().to((x1 - inset, 1.2))
    d += elm.Line().at((x1 - inset, 1.2)).to((x1 - inset, y))
    d += elm.Line().at((x1 - inset, y)).to((x2 - inset, y))
    d += elm.Line().at((x2 - inset, y)).to((x2 - inset, 1.2))
    d += elm.Line().at((x2 - inset, 1.2)).right().to((x2, 1.2))


def _ref_branch_clean(d, coll):
    """参考支路：R 接 V_CC，$I_{REF}$ 标在支路右侧空白处。"""
    d += elm.Line().at(coll).to((coll[0], 3.0))
    d += elm.Resistor().at((coll[0], 3.0)).up().to((coll[0], 3.9)).label("$R$", loc="bottom")
    d += elm.Label().at((coll[0], 4.16)).label("$V_{CC}$")
    d += elm.Label().at((coll[0] + 0.62, 2.4)).label("$I_{REF}$", color=OKABE_ITO["grey"], fontsize=9)


def _isource_iv(output_dir: Path | None) -> Path:
    """理想与实际电流源：I_0=1 mA、r_o=100 kΩ，10 V 负载电压只让电流变 100 µA。"""
    fig, (ax_c, ax_v) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.05, 1.0])

    def build(d):
        d += elm.Line().at((0.6, 3.1)).to((4.3, 3.1))
        d += elm.Line().at((0.6, 0.4)).to((4.3, 0.4))
        d += elm.SourceI().at((0.6, 0.4)).up().to((0.6, 3.1)).label("$I_0$=1 mA", loc="bottom")
        d += elm.Resistor().at((2.1, 3.1)).down().to((2.1, 0.4)).label("$r_o$=100 kΩ", loc="bottom")
        d += elm.Resistor().at((3.7, 3.1)).down().to((3.7, 0.4)).label("$R_L$", loc="bottom")
        for p in ((0.6, 3.1), (2.1, 3.1), (3.7, 3.1), (0.6, 0.4), (2.1, 0.4), (3.7, 0.4)):
            d += elm.Dot().at(p)
        d += elm.Ground().at((0.6, 0.4))
        d += elm.Dot(open=True).at((4.3, 3.1))
        d += elm.Label().at((4.55, 3.32)).label("$V_{out}$", fontsize=10)

    circuit(ax_c, build, fontsize=9.5)
    ax_c.set_title("(a) 电流源并上内阻 $r_o$ 再带负载 $R_L$", fontsize=10)

    v = np.linspace(0, 10, 200)
    ax_v.plot(v, np.full_like(v, 1.0), color=PRIMARY, lw=1.9, label="理想：$R_{out}=\\infty$")
    ax_v.plot(v, 1.0 + v / 100.0, color=SECONDARY, lw=1.9, label="实际：$r_o$=100 kΩ")
    ax_v.plot([5, 10], [1.05, 1.05], ls=":", color=GREY, lw=1.0)
    ax_v.plot([10, 10], [1.05, 1.10], ls=":", color=GREY, lw=1.0)
    ax_v.annotate("$\\Delta V$=5 V $\\to$ $\\Delta I$=50 $\\mu$A", xy=(7.5, 1.06), xytext=(0.35, 1.125),
                  fontsize=8.5, color="#333333",
                  arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax_v.text(0.35, 1.072, "斜率 = $1/r_o$ = 10 $\\mu$A/V", fontsize=8.5, color=SECONDARY)
    ax_v.set_xlim(0, 10)
    ax_v.set_ylim(0.97, 1.15)
    ax_v.set_xlabel("$V_{out}$ (V)")
    ax_v.set_ylabel("$I_{out}$ (mA)")
    ax_v.grid(True, ls="--")
    ax_v.legend(loc="lower right", frameon=False, fontsize=7.8)
    ax_v.set_title("(b) 负载电压变，电流几乎不动", fontsize=10)
    return save(fig, "2.14", "isource-iv", output_dir)


def _isource_roles(output_dir: Path | None) -> Path:
    """电流源在模拟集成电路里的四类岗位（定性框图，依据 1.2 节四条列表）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    _box(ax, 0.1, 1.8, 2.5, 1.6, "基准电流源\n电阻 $R$ + 二极管连接管\n定出 $I_{REF}$", PRIMARY)
    _box(ax, 3.1, 1.8, 2.3, 1.6, "电流镜复制\n按 $W/L$ 或 $R_E$ 改比例\n生成多路偏置", SKY)
    roles = [
        (4.0, "差分对尾电流：定静态工作点，抬高 CMRR", SECONDARY),
        (2.85, "有源负载：用高阻电流源当负载，增益 $g_m r_o$", GREEN),
        (1.7, "运放各级的静态工作电流", ORANGE),
        (0.55, "振荡器 / 比较器里的基准电流", PURPLE),
    ]
    for y, text, c in roles:
        _box(ax, 6.2, y, 5.6, 0.95, text, c, fs=8.6)
        _arrow(ax, (5.45, 2.6), (6.15, y + 0.48), color=c, rad=-0.08)
    _arrow(ax, (2.65, 2.6), (3.05, 2.6), color=PRIMARY)
    ax.set_title("同一个基准电流，经镜像复制后同时供给运放的四个位置", fontsize=10.5)
    return save(fig, "2.14", "isource-roles", output_dir)


def _ratio_bjt_mos(output_dir: Path | None) -> Path:
    """比例电流源：BJT 用发射极电阻比，MOSFET 用宽长比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9)

    def bjt(d):
        q1 = d.add(elm.BjtNpn(circle=True).at((0.7, 1.2)))
        q2 = d.add(elm.BjtNpn(circle=True).at((2.5, 1.2)))
        d += elm.Label().at((1.02, 2.55)).label("$Q_1$", fontsize=10)
        d += elm.Label().at((2.82, 2.55)).label("$Q_2$", fontsize=10)
        _bases_bus_low(d, 0.7, 2.5, -1.45)
        _diode_connect(d, q1)
        _ref_branch_clean(d, q1.absanchors["collector"])
        _output(d, q2)
        e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
        d += elm.Resistor().at(e1).down().to((e1[0], -0.8)).label("$R_{E1}$", loc="bottom")
        d += elm.Ground().at((e1[0], -0.8))
        d += elm.Resistor().at(e2).down().to((e2[0], -0.8)).label("$R_{E2}$", loc="bottom")
        d += elm.Ground().at((e2[0], -0.8))

    circuit(ax1, bjt, fontsize=9.5)
    ax1.set_title("(a) BJT：$R_{E1}/R_{E2}$ 改写比例", fontsize=10)

    def mos(d):
        m1 = d.add(elm.NFet().at((1.7, 2.4)))
        m2 = d.add(elm.NFet().at((4.2, 2.4)).reverse())
        g1, g2 = m1.absanchors["gate"], m2.absanchors["gate"]
        d += elm.Line().at(g1).to(g2)
        d += elm.Line().at(g1).to((g1[0], 2.4))
        d += elm.Line().at((g1[0], 2.4)).to(m1.absanchors["drain"])
        d += elm.Dot().at(m1.absanchors["drain"])
        d += elm.Resistor().at(m1.absanchors["drain"]).up().to((1.7, 4.0)).label("$R$", loc="bottom")
        d += elm.Label().at((1.7, 4.26)).label("$V_{DD}$")
        d += elm.Label().at((0.72, 2.05)).label("$(W/L)_1$=10/1", color=GREY)
        d += elm.Label().at((5.4, 1.3)).label("$(W/L)_2$=30/1", color=GREY)
        d += elm.Line().at(m2.absanchors["drain"]).to((4.2, 3.0))
        d += elm.Arrow().at((4.2, 3.0)).to((4.2, 3.5)).label("$I_{D2}$")
        for m in (m1, m2):
            s = m.absanchors["source"]
            d += elm.Line().at(s).to((s[0], 0.0))
            d += elm.Ground().at((s[0], 0.0))

    circuit(ax2, mos, fontsize=9.5)
    ax2.set_title("(b) MOSFET：$(W/L)_2/(W/L)_1$ 改写比例", fontsize=10)
    return save(fig, "2.14", "ratio-bjt-mos", output_dir)


def _mos_ratio_unit(output_dir: Path | None) -> Path:
    """MOSFET 比例镜像靠并联单位管：1 份 → 3 份即 3 倍电流（W/L=10/1 为示例）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 10.4)
    ax1.set_ylim(0, 5)
    ax1.axis("off")

    def cell(x, y, w=1.0, h=0.9):
        ax1.add_patch(Rectangle((x, y), w, h, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax1.add_patch(Rectangle((x - 0.18, y - 0.08), 0.18, h + 0.16, facecolor=SKY,
                                edgecolor=PRIMARY, lw=0.9))

    ax1.text(0.1, 4.3, "M1（参考管）：1 个单位管", fontsize=8.8, color="#333333")
    cell(0.7, 3.0)
    ax1.text(1.95, 3.42, "$(W/L)_1$ = 10/1", fontsize=8.8, color=PRIMARY)
    ax1.text(0.1, 2.2, "M2（输出管）：3 个单位管并联", fontsize=8.8, color="#333333")
    for i in range(3):
        cell(0.7 + i * 1.2, 0.95)
    ax1.text(4.55, 1.35, "$(W/L)_2$ = $3\\times$10/1 = 30/1", fontsize=8.8, color=SECONDARY)
    ax1.text(0.1, 0.3, "栅极条并在一起、源漏并在一起：宽长比按份数放大", fontsize=8.2, color="#555555")
    ax1.set_title("(a) 版图：改并联份数就改了宽长比", fontsize=10)

    ax2.bar([0, 1], [1.0, 3.0], width=0.5, color=[PRIMARY, SECONDARY])
    ax2.text(0, 1.08, "1 mA", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(1, 3.08, "3 mA", ha="center", fontsize=9, color=SECONDARY)
    ax2.set_xticks([0, 1], ["M1（1 份）", "M2（3 份）"])
    ax2.set_ylim(0, 3.6)
    ax2.set_ylabel("漏极电流 (mA)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 电流按份数复制：3 倍", fontsize=10)
    return save(fig, "2.14", "mos-ratio-unit", output_dir)


def _widlar_build(d, re_label: str = "$R_E$"):
    q1 = d.add(elm.BjtNpn(circle=True).at((0.7, 1.2)))
    q2 = d.add(elm.BjtNpn(circle=True).at((2.5, 1.2)))
    d += elm.Label().at((1.02, 2.55)).label("$Q_1$", fontsize=10)
    d += elm.Label().at((2.82, 2.55)).label("$Q_2$", fontsize=10)
    _bases_bus_low(d, 0.7, 2.5, -1.45)
    _diode_connect(d, q1)
    _ref_branch_clean(d, q1.absanchors["collector"])
    _output(d, q2)
    e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
    d += elm.Line().at(e1).to((e1[0], -0.8))
    d += elm.Ground().at((e1[0], -0.8))
    d += elm.Resistor().at(e2).down().to((e2[0], -0.8)).label(re_label, loc="bottom")
    d += elm.Ground().at((e2[0], -0.8))
    return q1, q2


def _widlar_circuit(output_dir: Path | None) -> Path:
    """Widlar 电流源：R_E 上几十 mV 压降让 Q2 的 V_BE 变小，电流缩几十倍（0.7/0.6 V 为示例）。"""
    fig, (ax_c, ax_t) = panel_grid(2, width=4.6, height=3.9, width_ratios=[1.0, 1.05])
    circuit(ax_c, _widlar_build, fontsize=9.5)
    ax_c.set_title("(a) Widlar：$Q_2$ 发射极多串一个 $R_E$", fontsize=10)

    ax_t.barh([1.0], [0.70], height=0.42, color=PRIMARY)
    ax_t.barh([0.25], [0.60], height=0.42, color=SECONDARY)
    ax_t.text(0.74, 1.0, "$V_{BE1}$=0.70 V", va="center", fontsize=8.8, color=PRIMARY)
    ax_t.text(0.64, 0.25, "$V_{BE2}$=0.60 V", va="center", fontsize=8.8, color=SECONDARY)
    ax_t.annotate("", xy=(0.82, 0.47), xytext=(0.82, 0.79),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax_t.text(0.88, 0.63, "差 0.10 V", va="center", fontsize=8.5, color=ORANGE)
    ax_t.text(0.0, -0.35, "$0.10\\,\\mathrm{V}=I_{C2}R_E$：就是 $R_E$ 上的压降", fontsize=8.5,
              color="#333333")
    ax_t.text(0.0, -0.82, "$V_{BE}$ 每降 26 mV，电流小 e 倍；\n降 100 mV 就小 $e^{3.9}$ $\\approx$ 50 倍", fontsize=8.5,
              color="#333333")
    ax_t.set_xlim(0, 1.5)
    ax_t.set_ylim(-1.15, 1.4)
    ax_t.set_yticks([])
    ax_t.set_xlabel("基极-发射极电压 (V)")
    ax_t.set_title("(b) 少 100 mV 的 $V_{BE}$，换 50 倍的电流缩小", fontsize=10)
    return save(fig, "2.14", "widlar-circuit", output_dir)


def _widlar_solve(iref: float, re: float, vt: float = 0.026, iters: int = 300) -> float:
    """解超越方程 I=(V_T/R_E)ln(I_REF/I)：固定点迭代（收敛因子 V_T/(R_E I) < 1）。"""
    i = iref * 0.1
    for _ in range(iters):
        i = vt / re * np.log(iref / i)
    return i


def _widlar_re_curve(output_dir: Path | None) -> Path:
    """设计曲线：I_REF=1 mA、V_T=26 mV 时 R_E 与 I_C2 的对数关系（标 5.1 kΩ→20 µA）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    i = np.logspace(np.log10(8e-6), np.log10(900e-6), 400)
    re_k = 0.026 / i * np.log(1e-3 / i) / 1000.0
    ax.plot(re_k, i * 1e6, color=PRIMARY, lw=1.9,
            label="设计曲线 $R_E=\\frac{V_T}{I_{C2}}\\ln\\frac{I_{REF}}{I_{C2}}$")
    for re0, i0, lab, off in ((0.60, 100.0, "100 $\\mu$A：0.60 kΩ", (8, 6)),
                              (5.09, 20.0, "20 $\\mu$A：5.1 kΩ", (8, 4)),
                              (11.97, 10.0, "10 $\\mu$A：12 kΩ", (-20, 14))):
        ax.plot([re0], [i0], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(re0, i0), xytext=off, textcoords="offset points", fontsize=8.8,
                    color=SECONDARY)
    ax.set_yscale("log")
    ax.set_xlim(0, 15)
    ax.set_ylim(7, 1200)
    ax.set_xlabel("$R_E$ (kΩ)")
    ax.set_ylabel("$I_{C2}$ ($\\mu$A，对数刻度)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.text(0.2, 11.5, "$R_E$ 只加到 2.35 倍，电流就掉一半：\n对数关系，不是线性关系", fontsize=8.8,
            color="#333333")
    ax.set_title("固定 $I_{REF}$=1 mA：用 $R_E$ 换电流，越往右越“钝”", fontsize=10)
    return save(fig, "2.14", "widlar-re-curve", output_dir)


def _widlar_example(output_dir: Path | None) -> Path:
    """算一遍：I_REF=1 mA、I_C2=20 µA、V_T=26 mV → 26 mV/20 µA=1.3 kΩ，ln50=3.91，R_E=5.1 kΩ。"""
    fig, (ax_c, ax_s, ax_k) = panel_grid(3, width=3.7, height=3.8, width_ratios=[1.05, 1.2, 1.05])
    circuit(ax_c, lambda d: _widlar_build(d, "$R_E$=5.1 kΩ"), fontsize=8.8)
    ax_c.set_title("(a) 电路：$R_E$=5.1 kΩ", fontsize=9.5)

    ax_s.set_xlim(0, 10)
    ax_s.set_ylim(0, 11)
    ax_s.axis("off")
    steps = [
        (9.3, "$V_T/I_{C2}$ = 26 mV / 20 $\\mu$A\n= 1.3 kΩ", PRIMARY),
        (6.6, "$\\ln(I_{REF}/I_{C2})$ = ln(1 mA / 20 $\\mu$A)\n= ln 50 = 3.91", SKY),
        (3.9, "$R_E$ = 1.3 kΩ $\\times$ 3.91\n$\\approx$ 5.1 kΩ", SECONDARY),
    ]
    for yc, text, c in steps:
        _box(ax_s, 0.2, yc - 0.95, 9.6, 1.9, text, c, fs=8.2)
    for y0, y1 in ((8.28, 7.62), (5.58, 4.92)):
        _arrow(ax_s, (5.0, y0), (5.0, y1))
    ax_s.text(0.2, 1.5, "合理性：$I_{C2}R_E$ = 20 $\\mu$A $\\times$ 5.1 kΩ\n$\\approx$ 102 mV，正好让 $V_{BE}$ 少 102 mV\n$\\to$ 电流缩 $e^{3.91}$ $\\approx$ 50 倍", fontsize=7.6,
              color="#333333", va="center")
    ax_s.set_title("(b) 三步代入", fontsize=9.5)

    iref = np.linspace(0.3e-3, 3.0e-3, 60)
    ic2 = np.array([_widlar_solve(r, 5100.0) for r in iref])
    ax_k.plot(iref * 1e3, ic2 * 1e6, color=PRIMARY, lw=1.9)
    ax_k.plot([1.0], [20.0], "o", color=SECONDARY, ms=6)
    ax_k.plot([2.0], [22.8], "o", color=ORANGE, ms=6)
    ax_k.annotate("1 mA $\\to$ 20 $\\mu$A", xy=(1.02, 19.9), xytext=(1.35, 15.6),
                  fontsize=8.0, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax_k.annotate("2 mA $\\to$ 22.8 $\\mu$A\n只涨 14%", xy=(1.95, 22.9), xytext=(0.42, 24.2),
                  fontsize=7.6, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax_k.set_xlim(0.3, 3.0)
    ax_k.set_ylim(13, 27)
    ax_k.set_xlabel("$I_{REF}$ (mA)")
    ax_k.set_ylabel("$I_{C2}$ ($\\mu$A)")
    ax_k.grid(True, ls="--")
    ax_k.set_title("(c) 灵敏度：$I_{REF}$ 翻倍，电流只涨 14%", fontsize=9.5)
    return save(fig, "2.14", "widlar-design-example", output_dir)


def _wilson_build(d):
    q1 = d.add(elm.BjtNpn(circle=True).at((0.7, 1.2)))
    q2 = d.add(elm.BjtNpn(circle=True).at((2.3, 1.2)))
    d += elm.Label().at((1.0, 0.42)).label("$Q_1$", fontsize=10)
    d += elm.Label().at((2.6, 0.42)).label("$Q_2$", fontsize=10)
    _bases_bus_low(d, 0.7, 2.3, -1.15)
    _diode_connect(d, q1)
    q3 = d.add(elm.BjtNpn(circle=True).at((2.3, 2.7)))
    d += elm.Label().at((2.0, 3.0)).label("$Q_3$", fontsize=10)
    d += elm.Line().at(q3.absanchors["emitter"]).to(q2.absanchors["collector"])
    d += elm.Dot().at(q2.absanchors["collector"])
    c1 = q1.absanchors["collector"]
    d += elm.Line().at(c1).to((c1[0], 2.7))
    d += elm.Line().at((c1[0], 2.7)).to(q3.absanchors["base"])
    d += elm.Dot().at((c1[0], 2.7))
    _ref_branch_clean(d, c1)
    _output(d, q3)
    _ground_pair(d, q1, q2)
    return q1, q2, q3


def _wilson_flow(output_dir: Path | None) -> Path:
    """Wilson：I_REF 节点分流（进 Q3 基极与 Q1）、Q3 发射极电流来自 Q2，负反馈把 I_OUT 钉在 I_REF。"""
    fig, (ax_c, ax_f) = panel_grid(2, width=4.9, height=4.4, width_ratios=[1.35, 1.0])
    circuit(ax_c, _wilson_build, fontsize=9)
    ax_c.set_xlim(-0.4, 5.9)
    ax_c.set_ylim(-1.3, 5.2)
    ax_c.annotate("$I_{REF}$ 分流点", xy=(1.42, 1.95), xytext=(0.25, 2.42), fontsize=7.5,
                  color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_c.annotate("$I_{E3}$ 只能由 $Q_2$\n集电极提供", xy=(3.2, 2.0), xytext=(3.75, 1.05), fontsize=7.5,
                  color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax_c.annotate("负反馈：$I_{OUT}$ 想变大，\n$Q_3$ 的 $V_{CE}$ 变小，把它拉回", xy=(3.4, 3.15),
                  xytext=(3.8, 3.9), fontsize=7.5, color=GREEN,
                  arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))
    ax_c.set_title("(a) 三管环：$I_{OUT}$ 被钉在 $I_{REF}$ 上", fontsize=10)

    ax_f.set_xlim(0, 11)
    ax_f.set_ylim(0, 10)
    ax_f.axis("off")
    steps = [
        (8.8, "$I_{OUT}$ 有变大的趋势", ORANGE),
        (7.0, "Q3 集电极电位被拉低，$V_{CE3}$ 变小", PRIMARY),
        (5.2, "Q3 的 $I_C$ 被压回 $\\alpha I_{E3}$", PRIMARY),
        (3.4, "$I_{E3}=I_{C2}=I_{C1}$，由 $V_{BE1}=V_{BE2}$ 锁定", PRIMARY),
        (1.6, "$I_{OUT}\\approx I_{REF}$：只剩 $2/\\beta^2$ 二级误差", GREEN),
    ]
    for yc, text, c in steps:
        _box(ax_f, 0.2, yc - 0.58, 9.2, 1.16, text, c, fs=8.5)
    for y0, y1 in ((8.22, 7.58), (6.42, 5.78), (4.62, 3.98), (2.82, 2.18)):
        _arrow(ax_f, (4.8, y0), (4.8, y1))
    _arrow(ax_f, (10.1, 8.8), (10.1, 1.6), color=GREEN, rad=-0.22)
    ax_f.text(10.6, 5.2, "负\n反\n馈", fontsize=8, color=GREEN, ha="center", va="center")
    ax_f.set_title("(b) 因果链：跑偏就被压回来", fontsize=10)
    return save(fig, "2.14", "wilson-current-flow", output_dir)


def _mirror_error_beta(output_dir: Path | None) -> Path:
    """镜像相对误差随 beta：基本镜像 2/beta，Wilson 2/beta^2（beta=100 时 2% 与 0.02%）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    beta = np.linspace(20, 500, 400)
    ax.loglog(beta, 200.0 / beta, color=PRIMARY, lw=1.9, label="基本镜像：$2/\\beta$")
    ax.loglog(beta, 200.0 / beta ** 2, color=SECONDARY, lw=1.9, label="Wilson：$2/\\beta^2$")
    for b0 in (50, 100, 200):
        ax.axvline(b0, color=GREY, ls=":", lw=0.9)
    ax.plot([100], [2.0], "o", color=PRIMARY, ms=6)
    ax.plot([100], [0.02], "o", color=SECONDARY, ms=6)
    ax.annotate("$\\beta$=100：2%", xy=(100, 2.0), xytext=(10, 12), textcoords="offset points",
                fontsize=8.8, color=PRIMARY)
    ax.annotate("$\\beta$=100：0.02%\n（差 100 倍）", xy=(100, 0.02), xytext=(-92, 56),
                textcoords="offset points", fontsize=8.8, color=SECONDARY)
    ax.set_xlim(20, 500)
    ax.set_ylim(5e-4, 20)
    ax.set_xticks([20, 50, 100, 200, 500], ["20", "50", "100", "200", "500"])
    ax.set_yticks([0.001, 0.01, 0.1, 1, 10], ["0.001", "0.01", "0.1", "1", "10"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("电流放大倍数 $\\beta$")
    ax.set_ylabel("镜像相对误差 (%)，对数刻度")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("基极电流造成的误差：基本镜像随 $1/\\beta$ 走，Wilson 随 $1/\\beta^2$ 走", fontsize=10)
    return save(fig, "2.14", "mirror-error-beta", output_dir)


def _wilson_zout(output_dir: Path | None) -> Path:
    """BJT 输出电阻阶梯：r_o=0.5 MΩ（V_A=50 V、I_C=100 µA）、beta=100 → Wilson 25 MΩ、Cascode 50 MΩ。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    names = ["基本镜像\n$r_o$", "Wilson\n$\\beta r_o/2$", "Cascode\n$\\beta r_o$"]
    vals = [0.5, 25.0, 50.0]
    colors = [GREY, PRIMARY, GREEN]
    ax.bar([0, 1, 2], vals, width=0.5, color=colors)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.22, "%.1f MΩ" % v, ha="center", fontsize=9, color=colors[i])
    ax.set_yscale("log")
    ax.set_ylim(0.1, 200)
    ax.set_yticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xticks([0, 1, 2], names)
    ax.set_ylabel("输出电阻 $r_{out}$ (MΩ，对数刻度)")
    ax.grid(True, axis="y", which="both", ls="--")
    ax.text(0.03, 0.93, "$V_A$=50 V、$I_C$=100 $\\mu$A $\\to$ $r_o$=0.5 MΩ；$\\beta$=100",
            transform=ax.transAxes, fontsize=8.8, color="#333333")
    ax.set_title("同一条 100 $\\mu$A 支路：Wilson 把输出电阻抬高 $\\beta/2$ 倍", fontsize=10)
    return save(fig, "2.14", "wilson-zout", output_dir)


def _cascode_build(d):
    m1 = d.add(elm.NFet().at((2.2, 2.4)))
    m2 = d.add(elm.NFet().at((4.6, 2.4)).reverse())
    m3 = d.add(elm.NFet().at((4.6, 3.9)).reverse())
    g1, g2 = m1.absanchors["gate"], m2.absanchors["gate"]
    d += elm.Line().at(g2).to(g1)
    d += elm.Line().at(g1).to((g1[0], 2.4))
    d += elm.Line().at((g1[0], 2.4)).to(m1.absanchors["drain"])
    d += elm.Dot().at(m1.absanchors["drain"])
    d += elm.Resistor().at(m1.absanchors["drain"]).up().to((2.2, 4.0)).label("$R$", loc="bottom")
    d += elm.Label().at((2.2, 4.26)).label("$V_{DD}$")
    g3 = m3.absanchors["gate"]
    d += elm.Line().at(g3).to((3.0, g3[1]))
    d += elm.Label().at((3.5, g3[1] + 0.22)).label("$V_{BIAS}$", fontsize=10)
    d += elm.Line().at(m2.absanchors["drain"]).to(m3.absanchors["source"])
    d += elm.Dot().at(m2.absanchors["drain"])
    d += elm.Line().at(m3.absanchors["drain"]).to((4.6, 4.75))
    d += elm.Arrow().at((4.6, 4.75)).to((4.6, 5.15)).label("$I_{OUT}$")
    for m in (m1, m2):
        s = m.absanchors["source"]
        d += elm.Line().at(s).to((s[0], 0.0))
        d += elm.Ground().at((s[0], 0.0))
    d += elm.Label().at((1.55, 2.35)).label("$M_1$", fontsize=10)
    d += elm.Label().at((4.05, 2.35)).label("$M_2$", fontsize=10)
    d += elm.Label().at((4.05, 3.8)).label("$M_3$", fontsize=10)
    return m1, m2, m3


def _cascode_headroom(output_dir: Path | None) -> Path:
    """Cascode：多叠一管换 g_m r_o^2，代价是输出端要两个 V_ov（示例 V_ov=0.2 V）。"""
    fig, (ax_c, ax_h) = panel_grid(2, width=4.6, height=4.1, width_ratios=[1.05, 1.0])
    circuit(ax_c, _cascode_build, fontsize=9)
    ax_c.set_xlim(-0.2, 6.7)
    ax_c.set_ylim(-0.5, 5.9)
    ax_c.annotate("输出端至少\n$2V_{ov}$", xy=(4.68, 4.55), xytext=(4.95, 4.15), fontsize=7.8,
                  color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax_c.set_title("(a) 镜像上再叠一只共栅管 $M_3$：$V_{DS2}$、$V_{DS3}$ 各要 $V_{ov}$", fontsize=8.8)

    ax_h.bar([0], [0.2], width=0.45, color=GREY)
    ax_h.bar([1], [0.2], width=0.45, color=PRIMARY)
    ax_h.bar([1], [0.2], bottom=[0.2], width=0.45, color=SKY)
    ax_h.text(0, 0.225, "1$\\times V_{ov}$=0.2 V", ha="center", fontsize=8.5, color="#555555")
    ax_h.text(1, 0.10, "$V_{DS2}$=0.2 V", ha="center", va="center", fontsize=8, color="white")
    ax_h.text(1, 0.30, "$V_{DS3}$=0.2 V", ha="center", va="center", fontsize=8, color="#333333")
    ax_h.text(1, 0.455, "合计 2$\\times V_{ov}$=0.4 V", ha="center", fontsize=8.5, color=PRIMARY)
    ax_h.set_xticks([0, 1], ["基本镜像", "Cascode"])
    ax_h.set_ylim(0, 0.58)
    ax_h.set_ylabel("输出端最小电压 $V_{out,min}$ (V)")
    ax_h.text(0.02, 0.94, "$V_{ov}=V_{GS}-V_{TH}$：管子刚好饱和的过驱动电压", transform=ax_h.transAxes,
              fontsize=8, color="#333333")
    ax_h.set_title("(b) 电压裕量：Cascode 多花一个 $V_{ov}$", fontsize=10)
    return save(fig, "2.14", "cascode-headroom", output_dir)


def _cascode_zout(output_dir: Path | None) -> Path:
    """Cascode 输出电阻：g_m r_o 倍本征增益（数值 g_m=200 µS、r_o=250 kΩ → 12.5 MΩ）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7, width_ratios=[1.2, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    chain = [
        (8.2, "从输出端看进去：\n$r_{out}=r_{o3}+r_{o2}(1+g_{m3}r_{o3})$", PRIMARY),
        (5.9, "$g_{m3}r_{o3}$ 就是 M3 的“本征增益”，\n本例约 50", SKY),
        (3.7, "所以 $r_{out}\\approx g_{m3}r_{o3}r_{o2}$", PRIMARY),
        (1.5, "BJT 同理：$r_{out}\\approx\\beta r_{o2}$\n（$\\beta$ 顶替了 $g_m r_o$）", GREEN),
    ]
    for yc, text, c in chain:
        _box(ax1, 0.2, yc - 0.75, 9.6, 1.5, text, c, fs=8.2)
    for y0, y1 in ((7.42, 6.68), (5.12, 4.48), (2.92, 2.28)):
        _arrow(ax1, (5.0, y0), (5.0, y1))
    ax1.set_title("(a) 为什么是 $g_m r_o^2$", fontsize=10)

    ax2.bar([0, 1], [0.25, 12.5], width=0.5, color=[GREY, GREEN])
    ax2.text(0, 0.32, "0.25 MΩ", ha="center", fontsize=8.6, color="#555555")
    ax2.text(1, 16, "12.5 MΩ（$\\times$50）", ha="center", fontsize=8.6, color=GREEN)
    ax2.set_yscale("log")
    ax2.set_ylim(0.1, 60)
    ax2.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xticks([0, 1], ["基本镜像\n$r_o$", "Cascode\n$g_m r_o^2$"])
    ax2.set_ylabel("输出电阻 (MΩ，对数刻度)")
    ax2.grid(True, axis="y", which="both", ls="--")
    ax2.text(0.03, 0.94, "$g_m$=200 $\\mu$S、$r_o$=250 kΩ\n$g_m r_o$=50，$g_m r_o^2$=12.5 MΩ",
             transform=ax2.transAxes, fontsize=7.8, color="#333333", va="top")
    ax2.set_title("(b) 数值：抬高 50 倍", fontsize=10)
    return save(fig, "2.14", "cascode-zout", output_dir)


def _diffpair_build(d):
    d += elm.SourceV().at((-0.6, 0.0)).up().to((-0.6, 3.7)).label("$V_{CC}$", loc="bottom")
    d += elm.Ground().at((-0.6, 0.0))
    d += elm.Line().at((-0.6, 3.7)).to((3.35, 3.7))
    d += elm.Resistor().at((1.75, 3.7)).down().to((1.75, 3.0)).label("$R_C$", loc="top")
    d += elm.Resistor().at((3.35, 3.7)).down().to((3.35, 3.0)).label("$R_C$", loc="top")
    q1 = d.add(elm.BjtNpn(circle=True).at((1.0, 2.3)).theta(0))
    q2 = d.add(elm.BjtNpn(circle=True).at((4.1, 2.3)).flip().theta(180))
    d += elm.Label().at((1.3, 1.3)).label("$Q_1$", fontsize=10)
    d += elm.Label().at((2.95, 1.3)).label("$Q_2$", fontsize=10)
    d += elm.Line().at(q1.absanchors["base"]).left().to((0.3, 2.3))
    d += elm.Dot(open=True).at((0.3, 2.3))
    d += elm.Label().at((0.25, 2.62)).label("$v_{i1}$", fontsize=10)
    d += elm.Line().at(q2.absanchors["base"]).right().to((4.8, 2.3))
    d += elm.Dot(open=True).at((4.8, 2.3))
    d += elm.Label().at((4.85, 2.62)).label("$v_{i2}$", fontsize=10)
    d += elm.Line().at((1.75, 3.0)).left().to((1.0, 3.0))
    d += elm.Dot(open=True).at((1.0, 3.0))
    d += elm.Label().at((0.75, 3.3)).label("$v_{o1}$", fontsize=10)
    d += elm.Line().at((3.35, 3.0)).right().to((4.1, 3.0))
    d += elm.Dot(open=True).at((4.1, 3.0))
    d += elm.Label().at((4.15, 3.3)).label("$v_{o2}$", fontsize=10)
    d += elm.Line().at(q1.absanchors["emitter"]).to((1.75, 1.1))
    d += elm.Line().at(q2.absanchors["emitter"]).to((3.35, 1.1))
    d += elm.Line().at((1.75, 1.1)).to((4.2, 1.1))
    d += elm.Dot().at((2.1, 1.1))
    d += elm.Dot().at((3.35, 1.1))
    d += elm.Dot().at((4.2, 1.1))
    d += elm.Line().at((2.1, 1.1)).to((2.1, 1.0))
    d += elm.SourceI().at((2.1, 1.0)).down().to((2.1, 0.2))
    d += elm.Line().at((2.1, 0.2)).to((2.1, 0.0))
    d += elm.Ground().at((2.1, 0.0))
    d += elm.Label().at((1.35, 0.6)).label("$I_{EE}$", fontsize=10)
    d += elm.Resistor().at((4.2, 1.1)).down().to((4.2, 0.0))
    d += elm.Ground().at((4.2, 0.0))
    d += elm.Label().at((4.7, 0.5)).label("$r_{tail}$", fontsize=10)
    return q1, q2


def _diffpair_tail(output_dir: Path | None) -> Path:
    """差分对尾电流：r_tail 越大共模增益越小（g_m=19.2 mS、R_C=10 kΩ、A_dm=192 的 CMRR 数值）。"""
    fig, (ax_c, ax_b) = panel_grid(2, width=4.7, height=4.0, width_ratios=[1.05, 1.0])
    circuit(ax_c, _diffpair_build, fontsize=9)
    ax_c.set_title("(a) 尾电流源就是差分对的公共电阻", fontsize=10)

    rtail = [0.1, 1.0, 10.0]
    a_dm = 19.2e-3 * 10e3
    cmrr = [20 * np.log10(a_dm / (10.0 / (2 * r * 1000.0))) for r in rtail]
    ax_b.bar([0, 1, 2], cmrr, width=0.5, color=[GREY, PRIMARY, GREEN])
    for i, v in enumerate(cmrr):
        ax_b.text(i, v + 2, "%.0f dB" % v, ha="center", fontsize=8.8, color="#333333")
    ax_b.set_ylim(0, 130)
    ax_b.set_xticks([0, 1, 2], ["0.1 MΩ", "1 MΩ", "10 MΩ"])
    ax_b.set_xlabel("尾电流源输出电阻 $r_{tail}$")
    ax_b.set_ylabel("共模抑制比 CMRR (dB)")
    ax_b.grid(True, axis="y", ls="--")
    ax_b.text(0.03, 0.93, "$g_m$=19.2 mS、$R_C$=10 kΩ\nCMRR $\\propto g_m r_{tail}$", transform=ax_b.transAxes,
              fontsize=8.2, color="#333333", va="top")
    ax_b.set_title("(b) $r_{tail}$ 每加 10 倍，CMRR 多 20 dB", fontsize=10)
    return save(fig, "2.14", "diffpair-tail", output_dir)


def _active_load_build(d):
    d += elm.SourceV().at((-0.9, 0.0)).up().to((-0.9, 4.9)).label("$V_{DD}$", loc="bottom")
    d += elm.Ground().at((-0.9, 0.0))
    d += elm.Line().at((-0.9, 4.9)).to((3.6, 4.9))
    m3 = d.add(elm.PFet().at((1.6, 4.6)))
    m4 = d.add(elm.PFet().at((3.6, 4.6)).reverse())
    m1 = d.add(elm.NFet().at((1.6, 2.0)).reverse())
    m2 = d.add(elm.NFet().at((3.6, 2.0)))
    g3 = m3.absanchors["gate"]
    d += elm.Line().at(g3).to(m4.absanchors["gate"])
    d += elm.Line().at(g3).to((g3[0], 3.1))
    d += elm.Line().at((g3[0], 3.1)).to(m3.absanchors["drain"])
    d += elm.Dot().at(m3.absanchors["drain"])
    d += elm.Dot().at((1.6, 4.9))
    d += elm.Dot().at((3.6, 4.9))
    d += elm.Line().at(m3.absanchors["drain"]).to(m1.absanchors["drain"])
    d += elm.Line().at(m4.absanchors["drain"]).to(m2.absanchors["drain"])
    d += elm.Dot().at(m2.absanchors["drain"])
    d += elm.Line().at((3.6, 2.55)).right().to((4.6, 2.55))
    d += elm.Dot(open=True).at((4.6, 2.55))
    d += elm.Label().at((4.85, 2.76)).label("$v_{out}$", fontsize=10)
    d += elm.Line().at(m1.absanchors["gate"]).left().to((-0.35, 1.25))
    d += elm.Dot(open=True).at((-0.35, 1.25))
    d += elm.Label().at((-0.38, 1.52)).label("$v_{i1}$", fontsize=10)
    d += elm.Line().at(m2.absanchors["gate"]).right().to((5.4, 1.25))
    d += elm.Dot(open=True).at((5.4, 1.25))
    d += elm.Label().at((5.45, 1.52)).label("$v_{i2}$", fontsize=10)
    d += elm.Line().at(m1.absanchors["source"]).to((3.6, 0.5))
    d += elm.Dot().at((2.6, 0.5))
    d += elm.SourceI().at((2.6, 0.5)).down().to((2.6, 0.0)).label("$I_{SS}$", loc="bottom")
    d += elm.Ground().at((2.6, 0.0))
    d += elm.Label().at((0.85, 1.85)).label("$M_1$", fontsize=10)
    d += elm.Label().at((4.15, 1.85)).label("$M_2$", fontsize=10)
    d += elm.Label().at((0.85, 3.45)).label("$M_3$", fontsize=10)
    d += elm.Label().at((4.15, 3.45)).label("$M_4$", fontsize=10)
    return m1, m2, m3, m4


def _active_load(output_dir: Path | None) -> Path:
    """有源负载：PMOS 电流镜把一侧电流搬到输出端，双端变单端；增益 g_m(r_o1∥r_o2)。"""
    fig, (ax_c, ax_f) = panel_grid(2, width=4.8, height=4.2, width_ratios=[1.1, 1.05])
    circuit(ax_c, _active_load_build, fontsize=9)
    ax_c.set_title("(a) 差分对 + 电流镜有源负载：$M_3$ 二极管连接，$M_4$ 把电流搬到输出端", fontsize=8.8)

    ax_f.set_xlim(0, 10)
    ax_f.set_ylim(0, 10)
    ax_f.axis("off")
    steps = [
        (8.6, "差分输入让 M1、M2 漏极电流反向变：\n$i_{d1}=-i_{d2}=i_d$", PRIMARY),
        (6.3, "M3 二极管连接，M4 镜像：\n把 M1 支路的 $i_{d1}$ 搬到输出端", SKY),
        (4.0, "输出节点把两路相加：\n$i_{out}=i_{d1}+i_{d2}=2i_d$，双端变单端", ORANGE),
        (1.7, "输出电阻 $r_{o2}\\parallel r_{o4}$，\n$A_v=g_m(r_{o2}\\parallel r_{o4})$", GREEN),
    ]
    for yc, text, c in steps:
        _box(ax_f, 0.2, yc - 0.78, 9.4, 1.56, text, c, fs=8.0)
    for y0, y1 in ((7.8, 7.1), (5.5, 4.8), (3.2, 2.5)):
        _arrow(ax_f, (4.9, y0), (4.9, y1))
    ax_f.set_title("(b) 双端信号如何变成单端", fontsize=10)
    return save(fig, "2.14", "active-load", output_dir)


def _class_ab_build(d):
    d += elm.SourceV().at((-1.9, 0.0)).up().to((-1.9, 4.6)).label("$V_{CC}$", loc="bottom")
    d += elm.Ground().at((-1.9, 0.0))
    d += elm.Line().at((-1.9, 4.6)).to((1.95, 4.6))
    q1 = d.add(elm.BjtNpn(circle=True).at((1.2, 3.0)).theta(0))
    d += elm.Label().at((2.65, 3.1)).label("$Q_1$", fontsize=10)
    d += elm.Line().at(q1.absanchors["collector"]).to((1.95, 4.6))
    d += elm.Dot().at((1.95, 4.6))
    d += elm.Line().at(q1.absanchors["emitter"]).to((1.95, 1.6))
    q2 = d.add(elm.BjtPnp(circle=True).at((1.2, 0.2)).theta(0))
    d += elm.Label().at((2.65, 0.1)).label("$Q_2$", fontsize=10)
    d += elm.Line().at(q2.absanchors["emitter"]).to((1.95, 1.6))
    d += elm.Dot().at((1.95, 1.6))
    d += elm.Line().at(q2.absanchors["collector"]).to((1.95, -1.2))
    d += elm.Line().at((-1.9, -1.2)).to((1.95, -1.2))
    d += elm.Line().at((-1.9, 0.0)).to((-1.9, -1.2))
    d += elm.Dot().at((0.15, 4.6))
    d += elm.SourceI().at((0.15, 4.6)).down().to((0.15, 3.6))
    d += elm.Label().at((-0.75, 4.1)).label("$I_{bias}$", fontsize=9)
    d += elm.Line().at((0.15, 3.6)).to((0.15, 3.0))
    d += elm.Diode().at((0.15, 3.0)).down().to((0.15, 2.2)).label("$D_1$", loc="bottom")
    d += elm.Diode().at((0.15, 2.2)).down().to((0.15, 1.4)).label("$D_2$", loc="bottom")
    d += elm.Line().at((0.15, 1.4)).to((0.15, 0.2))
    d += elm.SourceI().at((0.15, 0.2)).down().to((0.15, -0.8))
    d += elm.Line().at((0.15, -0.8)).to((0.15, -1.2))
    d += elm.Label().at((-0.75, -0.3)).label("$I_{bias}$", fontsize=9)
    d += elm.Dot().at((0.15, 3.0))
    d += elm.Line().at((0.15, 3.0)).to((1.2, 3.0))
    d += elm.Line().at((0.15, 3.0)).left().to((-0.45, 3.0))
    d += elm.Dot(open=True).at((-0.45, 3.0))
    d += elm.Label().at((-0.55, 3.28)).label("$v_i$", fontsize=10)
    d += elm.Dot().at((0.15, 0.2))
    d += elm.Line().at((0.15, 0.2)).to((1.2, 0.2))
    d += elm.Line().at((1.95, 1.6)).right().to((3.1, 1.6))
    d += elm.Dot(open=True).at((3.1, 1.6))
    d += elm.Label().at((3.2, 1.84)).label("$v_o$", fontsize=10)
    return q1, q2


def _class_ab_bias(output_dir: Path | None) -> Path:
    """AB 类输出级：二极管链 + 偏置电流定住两管基极电压，消除过零死区（V_BE 取 0.7 V）。"""
    fig, (ax_c, ax_t) = panel_grid(2, width=4.6, height=4.3, width_ratios=[1.0, 1.05])
    circuit(ax_c, _class_ab_build, fontsize=9)
    ax_c.set_title("(a) 偏置电流流过 $D_1$、$D_2$，把两管基极差定在 2$V_{BE}$", fontsize=9.2)

    v = np.linspace(-2, 2, 600)
    vb = 0.7
    b_cls = np.where(v > vb, v - vb, np.where(v < -vb, v + vb, 0.0))
    ax_t.plot(v, b_cls, color=GREY, lw=1.8, ls="--", label="B 类（无偏置）")
    ax_t.plot(v, v, color=PRIMARY, lw=1.9, label="AB 类（有偏置）")
    ax_t.axvspan(-vb, vb, color=ORANGE, alpha=0.16, lw=0)
    ax_t.text(-0.05, 1.9, "死区 $\\pm$0.7 V：两管都关，\n输出卡在 0 $\\to$ 交越失真", ha="center", fontsize=8.2,
              color=ORANGE)
    ax_t.annotate("偏置后两管微导通，\n接缝被填平", xy=(0.45, 0.45), xytext=(0.55, -1.05),
                  fontsize=8.2, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_t.set_xlim(-2, 2)
    ax_t.set_ylim(-2.2, 2.4)
    ax_t.set_xlabel("$v_i$ (V)")
    ax_t.set_ylabel("$v_o$ (V)")
    ax_t.grid(True, ls="--")
    ax_t.legend(loc="lower right", frameon=False, fontsize=8)
    ax_t.set_title("(b) 传输特性：死区消失", fontsize=10)
    return save(fig, "2.14", "class-ab-bias", output_dir)


def _output_impedance_slope(output_dir: Path | None) -> Path:
    """输出阻抗 = I-V 斜率倒数：ΔV=4 V、ΔI=40 µA → R_out=100 kΩ（I_0=1 mA）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)
    v = np.linspace(0, 10, 200)
    ax1.plot(v, 1.0 + v / 100.0, color=PRIMARY, lw=1.9)
    ax1.plot([4, 8], [1.04, 1.04], ls=":", color=GREY, lw=1.0)
    ax1.plot([8, 8], [1.04, 1.08], ls=":", color=GREY, lw=1.0)
    ax1.plot([4, 8], [1.04, 1.08], "o", color=SECONDARY, ms=5)
    ax1.text(6.0, 1.027, "$\\Delta V$=4 V", ha="center", fontsize=8.5, color="#333333")
    ax1.text(8.2, 1.055, "$\\Delta I$=40 $\\mu$A", fontsize=8.5, color="#333333")
    ax1.text(0.4, 1.088, "$R_{out}=\\Delta V/\\Delta I$\n= 4 V / 40 $\\mu$A = 100 kΩ", fontsize=8.5,
             color=PRIMARY)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(1.0, 1.12)
    ax1.set_xlabel("$V_{out}$ (V)")
    ax1.set_ylabel("$I_{out}$ (mA)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 取一小段算斜率", fontsize=10)

    ax2.plot(v, 1.0 + v / 10.0, color=ORANGE, lw=1.9, label="$R_{out}$=10 kΩ：陡")
    ax2.plot(v, 1.0 + v / 100.0, color=PRIMARY, lw=1.9, label="$R_{out}$=100 kΩ：缓")
    ax2.plot(v, np.full_like(v, 1.0), color=GREEN, lw=1.9, ls="--", label="理想 $R_{out}=\\infty$：平")
    ax2.annotate("越平 $\\to$ $R_{out}$ 越大", xy=(6.0, 1.0), xytext=(2.6, 1.75), fontsize=8.5,
                 color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.9, 2.2)
    ax2.set_xlabel("$V_{out}$ (V)")
    ax2.set_ylabel("$I_{out}$ (mA)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("(b) 曲线越平，越接近理想电流源", fontsize=10)
    return save(fig, "2.14", "output-impedance-slope", output_dir)


def _isource_iv_compare(output_dir: Path | None) -> Path:
    """四类电流源的输出特性：同一 I_0=1 mA、r_o=100 kΩ 基准下 10 V 扰动引起的 ΔI 与 R_out。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.7, width_ratios=[1.15, 1.0])
    v = np.linspace(0, 10, 200)
    curves = [
        ("基本镜像 $r_o$=0.1 MΩ", 0.1, GREY),
        ("比例 / Widlar $(1+g_mR_E)r_o$=1.1 MΩ", 1.1, PRIMARY),
        ("Wilson $\\beta r_o/2$=5 MΩ", 5.0, SECONDARY),
        ("Cascode $g_m r_o^2$=10 MΩ", 10.0, GREEN),
    ]
    for lab, rout, c in curves:
        ax1.plot(v, v / rout, color=c, lw=1.9, label=lab)
    ax1.text(5.4, 86, "10 V 扰动：偏 100 $\\mu$A", fontsize=8.2, color=GREY)
    ax1.text(5.0, 12.5, "10 V 扰动：只偏 1 $\\mu$A", fontsize=8.2, color=GREEN)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 112)
    ax1.set_xlabel("$V_{out}$ 变化量 (V)")
    ax1.set_ylabel("$I_{out}$ 变化量 $\\Delta I$ ($\\mu$A)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=7.6)
    ax1.set_title("(a) 同一条 I-V：越平，$R_{out}$ 越大", fontsize=10)

    names = ["基本镜像", "比例 / Widlar", "Wilson", "Cascode"]
    vals = [0.1, 1.1, 5.0, 10.0]
    colors = [GREY, PRIMARY, SECONDARY, GREEN]
    ax2.bar([0, 1, 2, 3], vals, width=0.55, color=colors)
    for i, val in enumerate(vals):
        ax2.text(i, val * 1.25, "%.1f MΩ" % val, ha="center", fontsize=8.4, color=colors[i])
    ax2.set_yscale("log")
    ax2.set_ylim(0.05, 60)
    ax2.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xticks([0, 1, 2, 3], names, fontsize=8)
    ax2.set_ylabel("输出电阻 $R_{out}$ (MΩ，对数刻度)")
    ax2.grid(True, axis="y", which="both", ls="--")
    ax2.text(0.03, 0.94, "$r_o$=0.1 MΩ、$g_mR_E$=10、$\\beta$=100、$g_mr_o$=100",
             transform=ax2.transAxes, fontsize=7.6, color="#333333", va="top")
    ax2.set_title("(b) 与 8.2 节表格对应的数值", fontsize=10)
    return save(fig, "2.14", "isource-iv-compare", output_dir)
