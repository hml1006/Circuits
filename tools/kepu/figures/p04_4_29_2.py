"""4.29.2 运放设计流程与进阶专题：设计流程图、拓扑指标折中。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.29.2"]

FLOW = r"""
digraph design {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  spec   [label="规格：Av≥80 dB\nGBW、PM≥60°、SR、摆幅、功耗"];
  topo   [label="选拓扑\n（两级 / 折叠 / 套筒）"];
  cc     [label="补偿电容\n$C_C\\geq0.44C_L$"];
  i5     [label="尾电流\n$I_5=SR\\cdot C_C$"];
  gm1    [label="输入对跨导\n$g_{m1}=2\\pi GBW\\cdot C_C$"];
  size   [label="晶体管尺寸\n$(W/L)$ 与过驱动"];
  gain   [label="验证增益\n$A_{v0}=A_{v1}A_{v2}$"];
  sim    [label="仿真：直流/交流/瞬态\n噪声/蒙特卡洛/工艺角"];
  done   [label="满足规格", fillcolor="#E8F5EE", color="#009E73"];

  spec -> topo -> cc -> i5 -> gm1 -> size -> gain;
  gain -> sim [label="达标"];
  gain -> size [label="不足：增大 L 或电流", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  sim -> done;
  sim -> topo [label="不达标：回退", style=dashed, color="#999999"];
}
"""


def _radar(ax):
    labels = ["增益", "带宽", "输出摆幅", "噪声", "功耗效率"]
    data = {
        "两级密勒": [5, 2, 4, 3, 2],
        "折叠 Cascode": [4, 4, 2, 3, 2],
        "Telescopic": [3, 5, 1, 5, 5],
    }
    colors = [PRIMARY, SECONDARY, ACCENT]
    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    for (name, values), color in zip(data.items(), colors):
        vals = values + values[:1]
        ax.plot(angles, vals, color=color, lw=1.9, label=name)
        ax.fill(angles, vals, color=color, alpha=0.10)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=8, color="#777777")
    ax.set_ylim(0, 5.4)
    ax.grid(color="#d9d9d9", ls="--", lw=0.6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3,
              frameon=False, prop={"family": FONT_FAMILY, "size": 9})
    ax.set_title("没有全能拓扑：加分项与代价同时出现", fontsize=11, pad=16)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(5.6, 5.4), subplot_kw={"projection": "polar"})
    _radar(ax)
    fig.tight_layout()

    return [
        save_dot(FLOW, "4.29.2", "opamp-design-flow", output_dir),
        save_svg(fig, "4.29.2", "opamp-topology-tradeoff", output_dir),
        _rail_input_range(output_dir),
        _complementary_gm(output_dir),
        _constant_gm(output_dir),
        _design_numbers(output_dir),
        _sim_plan(output_dir),
        _fully_diff(output_dir),
        _cmfb_loop(output_dir),
        _cm_sensing(output_dir),
        _offset_def(output_dir),
        _pelgrom_curve(output_dir),
        _chopper_autozero(output_dir),
        _pelgrom_example(output_dir),
        _classab_stage(output_dir),
        _crossover_tradeoff(output_dir),
        _vbe_example(output_dir),
        _input_noise(output_dir),
        _noise_corner(output_dir),
        _layout_match(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.29.2）：轨到轨输入、设计数值链、全差分与 CMFB、
# 失调与斩波、Class-AB、噪声谱与版图匹配
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, circuit, panel_grid, point, save


def _box(ax, cx, cy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9.0, lw=1.3):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, lw=lw,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#222222")


def _link(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0, style="-|>", ms=12):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, linestyle=ls,
            connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0,
        )
    )


def _rail_input_range(output_dir: Path | None) -> Path:
    """1.1 输入共模走廊：NMOS 对 0.9~3.0 V，PMOS 对 0.3~2.0 V，两端各缺 0.3 V。

    数值依据：V_DD=3.3 V、V_SS=0 V、V_THn=0.7 V、|V_THp|=0.8 V、V_OV=0.3 V、
    尾电流源饱和压降 0.2 V，代入 1.1 节四条公式。
    """
    fig, (ax,) = panel_grid(1, width=9.0, height=3.6)
    vdd = 3.3
    n_lo, n_hi = 0.2 + 0.7, vdd - (0.7 + 0.3) + 0.7          # 0.9 ~ 3.0
    p_lo, p_hi = 0.0 + (0.8 + 0.3) - 0.8, vdd - 0.2 - (0.8 + 0.3)  # 0.3 ~ 2.0

    for g0, g1 in ((0.0, p_lo), (n_hi, vdd)):
        ax.axvspan(g0, g1, color="#FBE3D6", lw=0, zorder=0)

    ax.add_patch(plt_rect(n_lo, 3.55, n_hi - n_lo, 0.55, facecolor=PRIMARY, alpha=0.28,
                          edgecolor=PRIMARY, lw=1.3, zorder=2))
    ax.add_patch(plt_rect(p_lo, 2.35, p_hi - p_lo, 0.55, facecolor=GREEN, alpha=0.28,
                          edgecolor=GREEN, lw=1.3, zorder=2))
    ax.text((n_lo + n_hi) / 2, 3.82, "NMOS 对：0.9 ~ 3.0 V（窗口约 2.1 V）", ha="center",
            va="center", fontsize=9, color="#0B3D5C")
    ax.text((p_lo + p_hi) / 2, 2.62, "PMOS 对：0.3 ~ 2.0 V（窗口约 1.7 V）", ha="center",
            va="center", fontsize=9, color="#0B4D38")
    ax.text((n_lo + n_hi) / 2, 3.28, r"下限 $V_{GS5}+V_{TH1}=0.9$ V；上限 $V_{DD}-V_{GS1}+V_{TH1}=3.0$ V",
            ha="center", va="center", fontsize=8.5, color=PRIMARY)
    ax.text((p_lo + p_hi) / 2, 2.08, r"下限 $V_{SS}+V_{GS1}-|V_{TH1}|=0.3$ V；上限 $V_{DD}-|V_{DS,sat5}|-|V_{GS1}|=2.0$ V",
            ha="center", va="center", fontsize=8.5, color="#1B6B4A")

    ax.plot([0, vdd], [4.62, 4.62], color="#333333", lw=1.2)
    for x in (0.0, vdd):
        ax.plot([x, x], [4.55, 4.69], color="#333333", lw=1.2)
    ax.text(0.0, 4.80, r"$V_{SS}=0$ V", ha="left", va="bottom", fontsize=9)
    ax.text(vdd, 4.80, r"$V_{DD}=3.3$ V", ha="right", va="bottom", fontsize=9)

    ax.annotate("下端缺口 0.3 V\n低于 PMOS 下限，\n输入对过驱动被挤掉",
                xy=(0.15, 2.35), xytext=(0.55, 0.72), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("上端缺口 0.3 V\n高于 NMOS 上限，\n输入对进线性区",
                xy=(3.15, 3.55), xytext=(2.45, 0.72), fontsize=8.5, color=SECONDARY, ha="left",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.text(1.45, 1.55, "传统单对只守住一段，两端各缺 0.3 V",
            ha="center", fontsize=8.5, color="#444444")

    ax.set_xlim(-0.12, 3.42)
    ax.set_ylim(0.2, 5.35)
    ax.set_yticks([])
    ax.set_xticks([0, 0.3, 0.9, 1.5, 2.0, 2.6, 3.0, 3.3])
    ax.set_xlabel("输入共模电压 $V_{CM}$ (V)")
    ax.grid(True, axis="x", ls="--", alpha=0.5)
    ax.set_title("输入共模走廊：上下沿各被一个 $V_{GS}$ / 饱和压降顶住", fontsize=10.5)
    return save(fig, "4.29.2", "opamp-rail-input-range", output_dir)


def plt_rect(x, y, w, h, **kw):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kw)


def _complementary_gm(output_dir: Path | None) -> Path:
    """1.2 互补输入对：原理图 + 总跨导随 V_CM 变化（低共模 PMOS、中段两对、高共模 NMOS）。

    取值依据：正文 g_m,n=1.0 mA/V、g_m,p=0.8 mA/V，C_C=3 pF，GBW=g_m/(2*pi*C_C)。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.2, width_ratios=[1.15, 1.0])

    def build(d):
        xl, xr = 2.6, 5.4
        m1 = d.add(elm.NFet().at((xl, 4.2)).left().flip())
        m2 = d.add(elm.NFet().at((xr, 4.2)).right())
        m3 = d.add(elm.PFet().at((xl, 7.2)).right().reverse())
        m4 = d.add(elm.PFet().at((xr, 7.2)).right())
        # 漏极并联到同一对输出节点
        for x in (xl, xr):
            d += elm.Line().at((x, 4.2)).to((x, 5.0))
            d += elm.Line().at((x, 5.7)).to((x, 5.0))
            d += elm.Dot().at((x, 5.0))
        d += elm.Line().at((xl, 5.0)).to((1.7, 5.0))
        d += elm.Line().at((1.7, 5.0)).to((1.7, 1.35))
        d += elm.Dot(open=True).at((1.7, 1.35))
        d += elm.Line().at((xr, 5.0)).to((6.3, 5.0))
        d += elm.Line().at((6.3, 5.0)).to((6.3, 1.35))
        d += elm.Dot(open=True).at((6.3, 1.35))
        # 栅极：左列接 v_in+，右列接 v_in-
        g1, g3 = m1.absanchors["gate"], m3.absanchors["gate"]
        g2, g4 = m2.absanchors["gate"], m4.absanchors["gate"]
        d += elm.Line().at(g1).to((0.6, g1[1]))
        d += elm.Line().at((0.6, g1[1])).to((0.6, g3[1]))
        d += elm.Line().at((0.6, g3[1])).to(g3)
        d += elm.Dot(open=True).at((0.6, 5.0))
        d += elm.Line().at(g2).to((7.4, g2[1]))
        d += elm.Line().at((7.4, g2[1])).to((7.4, g4[1]))
        d += elm.Line().at((7.4, g4[1])).to(g4)
        d += elm.Dot(open=True).at((7.4, 5.0))
        # 尾电流
        s1, s2 = m1.absanchors["source"], m2.absanchors["source"]
        d += elm.Line().at(s1).to((s1[0], 2.7))
        d += elm.Line().at(s2).to((s2[0], 2.7))
        d += elm.Line().at((s1[0], 2.7)).to((s2[0], 2.7))
        d += elm.Dot().at((4.0, 2.7))
        d += elm.SourceI().at((4.0, 2.7)).down().to((4.0, 1.75))
        d += elm.Ground().at((4.0, 1.75))
        t3, t4 = m3.absanchors["source"], m4.absanchors["source"]
        d += elm.Line().at(t3).to((t3[0], 7.2))
        d += elm.Line().at(t4).to((t4[0], 7.2))
        d += elm.Line().at((t3[0], 7.2)).to((t4[0], 7.2))
        d += elm.Dot().at((4.0, 7.2))
        d += elm.SourceI().at((4.0, 7.2)).up().to((4.0, 8.4))
        d += elm.Line().at((0.9, 8.4)).to((7.1, 8.4))

    circuit(ax1, build, fontsize=9)
    ax1.set_xlim(-0.1, 8.1)
    ax1.set_ylim(0.65, 9.4)
    ax1.text(0.9, 8.62, r"$V_{DD}$", ha="left", fontsize=9)
    ax1.text(4.0, 9.1, "PMOS 输入对：低共模时导通", ha="center", fontsize=8.5, color="#1B6B4A")
    ax1.text(4.0, 0.95, "NMOS 输入对：高共模时导通", ha="center", fontsize=8.5, color="#0B3D5C")
    ax1.text(4.2, 3.15, r"$I_n$", ha="left", fontsize=8.5)
    ax1.text(4.2, 7.75, r"$I_p$", ha="left", fontsize=8.5)
    ax1.text(0.45, 5.25, r"$v_{in+}$", ha="right", fontsize=9)
    ax1.text(7.55, 5.25, r"$v_{in-}$", ha="left", fontsize=9)
    ax1.text(1.55, 1.1, r"$V_{out}$", ha="right", fontsize=9)
    ax1.text(6.45, 1.1, r"$V_{out}$", ha="left", fontsize=9)
    ax1.text(0.95, 6.1, r"$M_3$", fontsize=8.5)
    ax1.text(5.65, 6.1, r"$M_4$", fontsize=8.5)
    ax1.text(0.95, 3.3, r"$M_1$", fontsize=8.5)
    ax1.text(5.65, 3.3, r"$M_2$", fontsize=8.5)
    ax1.set_title("(a) 互补输入对：两对漏极并联", fontsize=9.5)

    v = np.linspace(0, 3.3, 600)

    def sig(x, c=0.0, w=0.10):
        return 1.0 / (1.0 + np.exp(-(x - c) / w))

    gm_n = 1.0 * sig(v, 0.9) * sig(3.0 - v)
    gm_p = 0.8 * sig(v, 0.3) * sig(2.0 - v)
    gm_t = gm_n + gm_p
    ax2.plot(v, gm_p, color=GREEN, lw=1.4, ls="--", label=r"$g_{m,p}$（PMOS 对）")
    ax2.plot(v, gm_n, color=PRIMARY, lw=1.4, ls="--", label=r"$g_{m,n}$（NMOS 对）")
    ax2.plot(v, gm_t, color=SECONDARY, lw=2.2, label=r"总跨导 $g_{m,n}+g_{m,p}$")
    ax2.axvline(0.3, color=GREY, ls=":", lw=0.9)
    ax2.axvline(2.0, color=GREY, ls=":", lw=0.9)
    ax2.text(0.12, 1.98, "只 PMOS\n$g_m=0.8$\nGBW=42 MHz", fontsize=7.8, color="#1B6B4A", va="top")
    ax2.text(1.55, 2.12, "两对同开\n$g_m=1.8$\nGBW=95 MHz", fontsize=7.8, color=SECONDARY, ha="center", va="top")
    ax2.text(3.22, 1.72, "只 NMOS\n$g_m=1.0$\nGBW=53 MHz", fontsize=7.8, color=PRIMARY, ha="right", va="top")
    ax2.set_xlim(0, 3.3)
    ax2.set_ylim(0, 2.3)
    ax2.set_xlabel(r"输入共模电压 $V_{CM}$ (V)")
    ax2.set_ylabel(r"总跨导 $g_m$ (mA/V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower center", frameon=False, fontsize=7.8, ncol=1, handlelength=1.6)
    ax2b = ax2.twinx()
    ax2b.set_ylim(0, 2.3 * 1e-3 / (2 * np.pi * 3e-12) / 1e6)
    ax2b.set_ylabel("GBW (MHz)，$C_C=3$ pF", color="#555555")
    ax2b.tick_params(axis="y", labelsize=8, colors="#555555")
    ax2.set_title("(b) 两段接力：中段跨导叠加", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-complementary-gm", output_dir)


def _constant_gm(output_dir: Path | None) -> Path:
    """1.3 恒定跨偏置：跨导不随 V_CM 变 + 电流分配概念图（1:3 电流镜）。

    取值依据：互补对 g_m 在 0.8 / 1.8 / 1.0 mA/V 间跳变，恒定跨偏置把总 g_m 钉在 1.0 mA/V，
    GBW=g_m/(2*pi*3 pF)=53 MHz。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9, width_ratios=[1.25, 1.0])

    v = np.linspace(0, 3.3, 600)

    def sig(x, c=0.0, w=0.10):
        return 1.0 / (1.0 + np.exp(-(x - c) / w))

    gm_t = 1.0 * sig(v, 0.9) * sig(3.0 - v) + 0.8 * sig(v, 0.3) * sig(2.0 - v)
    ax1.plot(v, gm_t, color=SECONDARY, lw=1.9, ls="--", label="互补对：跨导随共模变")
    ax1.plot(v, np.ones_like(v), color=PRIMARY, lw=2.2, label="恒定跨偏置：总跨导钉在 1.0")
    ax1.fill_between(v, 1.0, gm_t, where=gm_t > 1.0, color=SECONDARY, alpha=0.10, lw=0)
    ax1.annotate("中段冲到 1.8 mA/V\nGBW 涨到 95 MHz", xy=(1.55, 1.8), xytext=(0.35, 2.02),
                 fontsize=8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("两端只有 0.8 mA/V\nGBW 掉到 42 MHz", xy=(0.28, 0.55), xytext=(0.55, 0.30),
                 fontsize=8, color="#1B6B4A", arrowprops=dict(arrowstyle="->", color="#1B6B4A", lw=0.9))
    ax1.text(2.55, 1.12, "恒定 1.0 mA/V\nGBW = 53 MHz 不变", fontsize=8, color=PRIMARY)
    ax1.set_xlim(0, 3.3)
    ax1.set_ylim(0, 2.25)
    ax1.set_xlabel(r"输入共模电压 $V_{CM}$ (V)")
    ax1.set_ylabel(r"总跨导 $g_m$ (mA/V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=7.8, handlelength=1.6)
    ax1.set_title("(a) 跨导随共模电压的两种命运", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8.2)
    ax2.axis("off")
    _box(ax2, 5.0, 7.2, 6.4, 1.0, r"$V_{CM}$ 检测（分压 / 比较器）", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax2, 5.0, 5.3, 6.4, 1.2, "电流分配网络\n电流镜 1:3（两路尾电流反相变化）", fs=8.5)
    _box(ax2, 2.5, 2.6, 4.0, 1.5, "NMOS 尾电流 $I_n$\n高共模时抬高", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax2, 7.5, 2.6, 4.0, 1.5, "PMOS 尾电流 $I_p$\n低共模时抬高", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _link(ax2, (5.0, 6.7), (5.0, 5.9), color="#333333")
    _link(ax2, (4.2, 4.7), (2.5, 3.35), color=PRIMARY)
    _link(ax2, (5.8, 4.7), (7.5, 3.35), color=GREEN)
    ax2.text(5.0, 0.85, r"目标：$g_{m,n}+g_{m,p}=$ 常数", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(5.0, 0.25, "镜像比例按两对器件尺寸与迁移率差设定", ha="center", fontsize=7.8, color="#555555")
    ax2.set_title("(b) 恒定跨偏置：用电流换跨导", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-constant-gm", output_dir)


def _design_numbers(output_dir: Path | None) -> Path:
    """2.3 七步设计的数值链：C_C=3 pF、I_6=0.6 mA、I_5=80 uA、(W/L)_1=74、(W/L)_6=250、
    电流源尺寸、增益 71 dB 不达标 -> 加长 L 到 2 um -> 83 dB 达标（数值取自正文 2.3 节）。"""
    fig, (ax,) = panel_grid(1, width=13.0, height=5.2)
    ax.set_xlim(0, 130)
    ax.set_ylim(0, 52)
    ax.axis("off")

    boxes = [
        (16, 40, "① 补偿电容\n$C_C\\geq0.44C_L=2.2$ pF\n取 $C_C=3$ pF", "#EAF2F8", PRIMARY),
        (48, 40, "② 第二级跨导\n$g_{m6}\\geq3.45$ mA/V\n$V_{OV6}=0.3$ V $\\to$ $I_6=0.6$ mA", "#EAF2F8", PRIMARY),
        (80, 40, "③ 尾电流\n$I_5=SR\\cdot C_C=60$ μA\n取 $I_5=80$ μA", "#EAF2F8", PRIMARY),
        (112, 40, "④ 输入对\n$g_{m1}=0.94$ mA/V $\\to (W/L)_1\\approx65$\n取 74（1 μm / 1 μm）", "#EAF2F8", PRIMARY),
        (112, 19, "⑤ 第二级放大管\n$(W/L)_6=247$\n取 250（1 μm / 1 μm）", "#EAF2F8", PRIMARY),
        (80, 19, "⑥ 电流源管\n$(W/L)_5=24$\n$(W/L)_7=80$", "#EAF2F8", PRIMARY),
        (48, 19, "⑦ 验证增益（λ=0.1 V$^{-1}$）\n$A_{v1}=125$，$A_{v2}=28.8$\n$A_{v0}=3600=71$ dB，不达标", "#FBE9DF", SECONDARY),
        (16, 19, "⑧ 加长 $L$ 到 2 μm（λ=0.05）\n$A_{v1}=250$，$A_{v2}=57.5$\n$A_{v0}=14375=83$ dB，达标", "#E8F5EE", GREEN),
    ]
    for cx, cy, txt, fc, ec in boxes:
        _box(ax, cx, cy, 28, 14.5, txt, fc=fc, ec=ec, fs=8.0)

    _link(ax, (30, 40), (34, 40))
    _link(ax, (62, 40), (66, 40))
    _link(ax, (94, 40), (98, 40))
    _link(ax, (112, 32.6), (112, 26.4))
    _link(ax, (98, 19), (94, 19))
    _link(ax, (66, 19), (62, 19))
    # 不达标回退：从 ⑦ 底部绕回 ⑧ 底部的虚线回路
    ax.plot([48, 48], [11.6, 7.6], color=SECONDARY, lw=1.2, ls="--")
    ax.plot([48, 16], [7.6, 7.6], color=SECONDARY, lw=1.2, ls="--")
    _link(ax, (16, 7.6), (16, 11.6), color=SECONDARY, ls="--")
    ax.text(32, 8.4, "71 dB < 80 dB：回退加长 L 到 2 μm", ha="center", fontsize=7.8, color=SECONDARY)
    ax.text(65, 49.6, "从规格到尺寸：每一步只拿一个量去换另一个量", ha="center", fontsize=9.5, color="#444444")
    ax.text(65, 2.6, "实测 GBW = $g_{m1}/(2\\pi C_C)=1.0/(2\\pi\\cdot3\\text{pF})=53$ MHz > 50 MHz；功耗约 3.3 V × (0.08+0.6) mA = 2.2 mW < 5 mW（未计偏置支路）",
            ha="center", fontsize=8, color="#444444")
    return save(fig, "4.29.2", "opamp-design-numbers", output_dir)


def _sim_plan(output_dir: Path | None) -> Path:
    """2.4 六种仿真各看什么：每格一个微型结果图。

    数值依据：设计实例 GBW=53 MHz、A_v0=83 dB、PM=60°、SR=20 V/μs、
    输入对失配 σ=2.2 mV（4.4 节算例）、工艺角增益围绕 83 dB 波动。
    """
    fig, axes = panel_grid(6, ncols=3, width=3.3, height=2.55)

    # (a) 直流：各管 V_DS 与 V_DS,sat
    ax = axes[0]
    names = ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]
    vds = [1.5, 1.5, 1.3, 1.3, 0.25, 1.3, 0.35]
    vsat = [0.1, 0.1, 0.3, 0.3, 0.2, 0.3, 0.3]
    ax.bar(names, vds, color=PRIMARY, alpha=0.45, width=0.6)
    ax.plot(names, vsat, "v", color=SECONDARY, ms=5, label=r"$V_{DS,sat}$")
    ax.set_ylabel("V (V)")
    ax.set_ylim(0, 2.0)
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(True, axis="y", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax.set_title("(a) 直流：每管都在饱和区", fontsize=8.8)

    # (b) 交流：开环增益与 GBW
    ax = axes[1]
    f = np.logspace(2, 9.5, 500)
    a0 = 14375.0
    p1 = 53e6 / a0
    p2 = 2.2 * 53e6
    mag = 20 * np.log10(a0 / np.sqrt((1 + (f / p1) ** 2) * (1 + (f / p2) ** 2)))
    ax.semilogx(f, mag, color=PRIMARY, lw=1.7)
    ax.axhline(0, color=GREY, ls="--", lw=0.8)
    ax.axvline(53e6, color=ORANGE, ls=":", lw=1.0)
    ax.text(1.5e2, 86, "83 dB", fontsize=8, color=PRIMARY)
    ax.text(2.5e2, -30, "GBW 53 MHz\nPM 约 60°", fontsize=7.5, color=ORANGE)
    ax.set_ylim(-40, 100)
    ax.set_xlabel("频率 (Hz)", fontsize=8)
    ax.set_ylabel("增益 (dB)", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, which="both", ls="--")
    ax.set_title("(b) 交流：增益、GBW、PM", fontsize=8.8)

    # (c) 瞬态：摆率段 + 建立段
    ax = axes[2]
    t = np.linspace(0, 0.14, 600)
    v = np.where(t < 0.05, 20 * t, 1 - 0.05 * np.exp(-(t - 0.05) / 0.006))
    ax.plot(t, v, color=SECONDARY, lw=1.8)
    ax.axhline(1.0, color=GREY, ls="--", lw=0.8)
    ax.plot([0.01, 0.05], [0.2, 1.0], color=PRIMARY, lw=1.0, ls=":")
    ax.text(0.006, 0.42, "斜率 = SR\n= 20 V/μs", fontsize=7.5, color=PRIMARY)
    ax.text(0.062, 0.62, "建立段：τ 由 GBW 定", fontsize=7.5, color="#444444")
    ax.set_xlim(0, 0.14)
    ax.set_ylim(0, 1.18)
    ax.set_xlabel("时间 (μs)", fontsize=8)
    ax.set_ylabel("输出 (V)", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, ls="--")
    ax.set_title("(c) 瞬态：摆率与建立时间", fontsize=8.8)

    # (d) 噪声：输入等效噪声谱
    ax = axes[3]
    f2 = np.logspace(0, 8, 500)
    vth = 4.1e-9
    fc = 1e4
    vn = vth * np.sqrt(1 + fc / f2)
    ax.loglog(f2, vn * 1e9, color=PURPLE, lw=1.7)
    ax.axvline(fc, color=GREY, ls=":", lw=0.9)
    ax.text(1.3e0, 120, "1/f 段", fontsize=7.5, color=PURPLE)
    ax.text(3e5, 3.0, "热噪声平台\n4.1 nV/√Hz", fontsize=7.5, color="#444444")
    ax.set_xlabel("频率 (Hz)", fontsize=8)
    ax.set_ylabel("输入噪声 (nV/√Hz)", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, which="both", ls="--")
    ax.set_title("(d) 噪声：1/f 与热噪声", fontsize=8.8)

    # (e) 蒙特卡洛：输入失调分布
    ax = axes[4]
    rng = np.random.default_rng(7)
    samples = rng.normal(0, 2.2, 4000)
    ax.hist(samples, bins=40, color=SKY, alpha=0.7, density=True)
    for k, lab in ((-2, "-2σ"), (2, "2σ")):
        ax.axvline(k * 2.2, color=ORANGE, ls="--", lw=1.0)
        ax.text(k * 2.2, 0.19, lab, ha="center", fontsize=7.5, color=ORANGE)
    ax.set_xlabel("失调电压 $V_{OS}$ (mV)", fontsize=8)
    ax.set_ylabel("概率密度", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, ls="--")
    ax.set_title("(e) 蒙特卡洛：σ=2.2 mV", fontsize=8.8)

    # (f) 工艺角：增益对比
    ax = axes[5]
    corners = ["TT", "FF", "SS", "FS", "SF"]
    gains = [83, 86, 80.6, 82, 84.5]
    cols = [PRIMARY, GREEN, ORANGE, SKY, PURPLE]
    ax.bar(corners, gains, color=cols, alpha=0.7, width=0.6)
    ax.axhline(80, color=SECONDARY, ls="--", lw=1.0)
    ax.text(-0.45, 93.2, "虚线：80 dB 规格下限", fontsize=7.5, color=SECONDARY)
    for i, g in enumerate(gains):
        ax.text(i, g + 0.4, f"{g:g}", ha="center", fontsize=7.5)
    ax.set_ylim(70, 95)
    ax.set_ylabel("$A_{v0}$ (dB)", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, axis="y", ls="--")
    ax.set_title("(f) 工艺角：全角都过 80 dB", fontsize=8.8)

    fig.suptitle("手算之后：六种仿真各看什么", fontsize=10.5)
    return save(fig, "4.29.2", "opamp-sim-plan", output_dir)


def _fully_diff(output_dir: Path | None) -> Path:
    """3.1 单端 vs 全差分：两条输出线与共模/差模定义，摆幅翻倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.4, width_ratios=[1.25, 1.0])

    ax1.set_xlim(0, 12.5)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    # 左：单端
    ax1.text(2.6, 5.9, "单端输出", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.plot([1.6, 2.2], [3.9, 3.9], color="#333333", lw=1.2)
    ax1.text(1.5, 3.9, r"$v_{in+}$", ha="right", fontsize=8.5)
    ax1.plot([1.6, 2.2], [2.9, 2.9], color="#333333", lw=1.2)
    ax1.text(1.5, 2.9, r"$v_{in-}$", ha="right", fontsize=8.5)
    ax1.add_patch(plt_poly([(2.2, 2.3), (2.2, 4.5), (4.0, 3.4)], fc="#EAF2F8", ec=PRIMARY))
    ax1.text(2.85, 3.4, "A", fontsize=10)
    ax1.plot([4.0, 5.3], [3.4, 3.4], color="#333333", lw=1.2)
    ax1.plot([5.3], [3.4], "o", color=PRIMARY, ms=5)
    ax1.text(5.45, 3.4, r"$V_{out}$", fontsize=9, va="center")
    ax1.text(2.6, 1.55, "只有一个输出节点\n摆幅受电源轨限制", ha="center", fontsize=8, color="#444444")

    # 右：全差分
    ax1.text(9.4, 5.9, "全差分输出", ha="center", fontsize=9.5, color=SECONDARY)
    ax1.plot([7.3, 7.9], [4.0, 4.0], color="#333333", lw=1.2)
    ax1.text(7.2, 4.0, r"$v_{in+}$", ha="right", fontsize=8.5)
    ax1.plot([7.3, 7.9], [2.8, 2.8], color="#333333", lw=1.2)
    ax1.text(7.2, 2.8, r"$v_{in-}$", ha="right", fontsize=8.5)
    ax1.add_patch(plt_poly([(7.9, 2.2), (7.9, 4.6), (9.7, 3.4)], fc="#EAF2F8", ec=SECONDARY))
    ax1.text(8.55, 3.4, "A", fontsize=10)
    ax1.plot([9.7, 10.6], [3.4, 3.4], color="#333333", lw=1.2)
    ax1.plot([10.6, 10.6], [3.4, 4.3], color="#333333", lw=1.2)
    ax1.plot([10.6, 10.6], [3.4, 2.5], color="#333333", lw=1.2)
    ax1.plot([10.6], [4.3], "o", color=SECONDARY, ms=5)
    ax1.plot([10.6], [2.5], "o", color=SECONDARY, ms=5)
    ax1.text(10.75, 4.3, r"$V_{out}^{+}$", fontsize=9, va="center")
    ax1.text(10.75, 2.5, r"$V_{out}^{-}$", fontsize=9, va="center")
    ax1.annotate("", xy=(11.9, 4.15), xytext=(11.9, 2.65),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax1.text(12.0, 3.4, "差模\n" + r"$V_{out}^{+}-V_{out}^{-}$", fontsize=7.8, color=PRIMARY, va="center")
    ax1.text(9.4, 1.55, "两个互补输出节点\n共模 $V_{out,cm}=(V^{+}+V^{-})/2$ 需另管",
             ha="center", fontsize=8, color="#444444")
    ax1.set_title("(a) 单端只给一条线，全差分给一正一负两条线", fontsize=9.5)

    # 右图：摆幅对比
    ax2.barh([1.0], [2.9], left=0.2, height=0.42, color=PRIMARY, alpha=0.45, edgecolor=PRIMARY)
    ax2.barh([0.35], [5.8], left=-2.9, height=0.42, color=SECONDARY, alpha=0.35, edgecolor=SECONDARY)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.text(0.2 + 1.45, 1.0, "2.9 Vpp", ha="center", va="center", fontsize=8.5, color="#0B3D5C")
    ax2.text(0, 0.35, "5.8 Vpp（约 2 倍）", ha="center", va="center", fontsize=8.5, color=SECONDARY)
    ax2.set_yticks([1.0, 0.35], ["单端 $V_{out}$", "差分 $V_{out}^{+}-V_{out}^{-}$"])
    ax2.set_xlim(-3.4, 3.4)
    ax2.set_ylim(0.0, 1.72)
    ax2.set_xlabel("输出摆幅 (V)", fontsize=9)
    ax2.grid(True, axis="x", ls="--")
    ax2.text(-3.3, 1.68, "单端：0.2~3.1 V（留饱和余量）\n差分：$-2.9$~$+2.9$ V，理想上限 2×3.3 V",
             fontsize=7.8, color="#444444", va="top")
    ax2.set_title("(b) 同一电源，差分摆幅翻倍", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-fully-diff", output_dir)


def plt_poly(pts, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import Polygon

    return Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, lw=1.3)


def _cmfb_loop(output_dir: Path | None) -> Path:
    """3.2 全差分运放 + CMFB 环路：差模环路与共模环路分开画。"""
    fig, (ax,) = panel_grid(1, width=11.0, height=5.6)
    ax.set_xlim(-0.7, 13.4)
    ax.set_ylim(-0.2, 7.4)
    ax.axis("off")

    # 输入与主放大器
    ax.plot([0.3, 1.2], [4.4, 4.4], color="#333333", lw=1.2)
    ax.text(0.2, 4.4, r"$v_{in+}$", ha="right", va="center", fontsize=9)
    ax.plot([0.3, 1.2], [2.6, 2.6], color="#333333", lw=1.2)
    ax.text(0.2, 2.6, r"$v_{in-}$", ha="right", va="center", fontsize=9)
    ax.add_patch(plt_poly([(1.2, 1.9), (1.2, 5.1), (3.4, 3.5)], fc="#EAF2F8", ec=PRIMARY))
    ax.text(1.95, 3.5, "全差分\n运放 A", ha="center", va="center", fontsize=8.5)

    # 输出两条线
    ax.plot([3.4, 4.3], [3.5, 3.5], color="#333333", lw=1.2)
    ax.plot([4.3, 4.3], [3.5, 5.5], color="#333333", lw=1.2)
    ax.plot([4.3, 9.2], [5.5, 5.5], color="#333333", lw=1.2)
    ax.plot([4.3, 4.3], [3.5, 1.5], color="#333333", lw=1.2)
    ax.plot([4.3, 9.2], [1.5, 1.5], color="#333333", lw=1.2)
    ax.plot([4.3], [3.5], "o", color="#333333", ms=4)
    ax.plot([9.2], [5.5], "o", color=SECONDARY, ms=5)
    ax.plot([9.2], [1.5], "o", color=SECONDARY, ms=5)
    ax.text(9.35, 5.5, r"$V_{out}^{+}$", fontsize=9, va="center")
    ax.text(9.35, 1.5, r"$V_{out}^{-}$", fontsize=9, va="center")

    # 电阻分压检测
    ax.add_patch(plt_rect(9.05, 4.35, 0.3, 0.8, facecolor="white", edgecolor="#333333", lw=1.1))
    ax.add_patch(plt_rect(9.05, 1.85, 0.3, 0.8, facecolor="white", edgecolor="#333333", lw=1.1))
    ax.plot([9.2, 9.2], [5.5, 5.15], color="#333333", lw=1.2)
    ax.plot([9.2, 9.2], [4.35, 3.5], color="#333333", lw=1.2)
    ax.plot([9.2, 9.2], [3.5, 2.65], color="#333333", lw=1.2)
    ax.plot([9.2, 9.2], [1.85, 1.5], color="#333333", lw=1.2)
    ax.plot([9.2], [3.5], "o", color=ORANGE, ms=5)
    ax.text(9.4, 4.75, r"$R_1$", fontsize=8.5, va="center")
    ax.text(9.4, 2.25, r"$R_2$", fontsize=8.5, va="center")
    ax.text(8.95, 3.72, r"$V_{sense}$", fontsize=8.5, ha="right", va="bottom", color=ORANGE)

    # 求和点与误差放大器
    ax.add_patch(plt_circle((7.3, 3.5), 0.26, facecolor="white", edgecolor=PRIMARY, lw=1.2))
    ax.text(7.3, 3.5, "Σ", ha="center", va="center", fontsize=10, color=PRIMARY)
    _link(ax, (9.2, 3.5), (7.6, 3.5), color=ORANGE)
    ax.text(7.3, 4.35, r"$V_{cm,ref}=1.65$ V", ha="center", fontsize=8.5, color=PRIMARY)
    _link(ax, (7.3, 4.15), (7.3, 3.78), color=PRIMARY)
    _box(ax, 6.4, 0.95, 2.6, 0.8, "CMFB 误差放大器", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _link(ax, (7.3, 3.22), (7.3, 1.37), color=ORANGE)
    ax.plot([6.4, 3.0], [0.55, 0.55], color=ORANGE, lw=1.2)
    _link(ax, (3.0, 0.55), (3.0, 1.9), color=ORANGE)
    ax.text(3.6, 0.72, "误差送回内部：调尾电流源 / 负载", ha="center", fontsize=7.8, color=ORANGE)

    # 环路说明
    ax.text(2.3, 6.75, "差模环路：输入决定 $V_{out}^{+}-V_{out}^{-}$", fontsize=8.8, color=PRIMARY)
    ax.text(8.4, 6.75, "共模环路：检测共模、负反馈拉回", fontsize=8.8, color=ORANGE)
    ax.text(0.3, 0.05, "没有 CMFB：两支路电流失配会让 $V_{out,cm}$ 漂移，负载管脱离饱和",
            fontsize=8, color=SECONDARY)
    ax.set_title("全差分运放必须另加一条共模反馈环路", fontsize=10.5)
    return save(fig, "4.29.2", "opamp-cmfb-loop", output_dir)


def plt_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _cm_sensing(output_dir: Path | None) -> Path:
    """3.3 共模检测两种做法：电阻分压 vs 开关电容。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)

    def build_r(d):
        d += elm.Dot(open=True).at((2.4, 5.2))
        d += elm.Line().at((2.4, 5.2)).down().to((2.4, 4.8))
        d += elm.Resistor().at((2.4, 4.8)).down().to((2.4, 3.9)).label("$R_1$", loc="bottom")
        d += elm.Line().at((2.4, 3.9)).down().to((2.4, 3.4))
        d += elm.Dot().at((2.4, 3.4))
        d += elm.Resistor().at((2.4, 3.4)).down().to((2.4, 2.5)).label("$R_2$", loc="bottom")
        d += elm.Line().at((2.4, 2.5)).down().to((2.4, 2.0))
        d += elm.Dot(open=True).at((2.4, 2.0))
        d += elm.Line().at((2.4, 3.4)).right().to((3.9, 3.4))
        d += elm.Dot(open=True).at((3.9, 3.4))

    circuit(ax1, build_r, fontsize=9)
    ax1.set_xlim(0.2, 6.6)
    ax1.set_ylim(1.4, 6.2)
    ax1.text(2.5, 5.35, r"$V_{out}^{+}$", ha="left", fontsize=9)
    ax1.text(2.5, 1.85, r"$V_{out}^{-}$", ha="left", fontsize=9)
    ax1.text(4.05, 3.4, r"$V_{sense}$", ha="left", va="center", fontsize=9, color=ORANGE)
    ax1.text(4.05, 2.95, r"$=(V_{out}^{+}+V_{out}^{-})/2$", ha="left", va="center", fontsize=8, color=ORANGE)
    ax1.text(3.4, 1.0, "简单、无开关噪声；\n但加载输出、拉低增益，电阻要很大",
             ha="center", fontsize=8, color="#444444")
    ax1.set_title("(a) 电阻分压检测", fontsize=9.5)

    def build_sc(d):
        d += elm.Dot(open=True).at((0.4, 5.0))
        d += elm.Switch().at((0.4, 5.0)).right().to((1.7, 5.0)).label(r"$\phi_1$", loc="top")
        d += elm.Line().at((1.7, 5.0)).to((2.6, 5.0))
        d += elm.Capacitor().at((2.6, 5.0)).down().to((2.6, 4.2)).label("$C_1$", loc="bottom")
        d += elm.Line().at((2.6, 4.2)).down().to((2.6, 3.3))
        d += elm.Dot(open=True).at((0.4, 1.6))
        d += elm.Switch().at((0.4, 1.6)).right().to((1.7, 1.6)).label(r"$\phi_1$", loc="top")
        d += elm.Line().at((1.7, 1.6)).to((2.6, 1.6))
        d += elm.Capacitor().at((2.6, 1.6)).up().to((2.6, 2.4)).label("$C_2$", loc="bottom")
        d += elm.Line().at((2.6, 2.4)).up().to((2.6, 3.3))
        d += elm.Dot().at((2.6, 3.3))
        d += elm.Switch().at((2.6, 3.3)).right().to((4.1, 3.3)).label(r"$\phi_2$", loc="top")
        d += elm.Dot(open=True).at((4.1, 3.3))

    circuit(ax2, build_sc, fontsize=9)
    ax2.set_xlim(0.0, 6.6)
    ax2.set_ylim(0.6, 6.2)
    ax2.text(0.35, 5.2, r"$V_{out}^{+}$", ha="left", fontsize=9)
    ax2.text(0.35, 1.85, r"$V_{out}^{-}$", ha="left", fontsize=9)
    ax2.text(2.45, 3.02, r"$V_{sense}$", ha="right", fontsize=9, color=ORANGE)
    ax2.text(4.25, 3.3, r"$\to$ 误差放大器", ha="left", va="center", fontsize=8.5)
    ax2.text(3.4, 0.95, "无直流负载、不降输出阻抗；\n需两相时钟与电容匹配，有开关噪声",
             ha="center", fontsize=8, color="#444444")
    ax2.set_title("(b) 开关电容检测", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-cm-sensing", output_dir)


def _offset_def(output_dir: Path | None) -> Path:
    """4.1 失调定义：V_OS 等效电压源 + 传输曲线零点偏移（示例 V_OS=5 mV）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.05, 1.0])

    def build(d):
        op = d.add(elm.Opamp().at((2.2, 2.0)).right())
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        out = op.absanchors["out"]
        # 同相端串 V_OS 电压源
        d += elm.Dot(open=True).at((0.1, in1[1]))
        d += elm.Line().at((0.1, in1[1])).to((0.7, in1[1]))
        d += elm.SourceV().at((0.7, in1[1])).right().to((1.5, in1[1])).label("$V_{OS}$", loc="top")
        d += elm.Line().at((1.5, in1[1])).to(in1)
        d += elm.Dot(open=True).at((0.1, in2[1]))
        d += elm.Line().at((0.1, in2[1])).to(in2)
        # 反馈：输出回反相端
        d += elm.Line().at(out).right().to((5.2, out[1]))
        d += elm.Dot(open=True).at((5.2, out[1]))
        d += elm.Line().at((4.7, out[1])).down().to((4.7, in2[1]))
        d += elm.Line().at((4.7, in2[1])).to(in2)
        d += elm.Dot().at((4.7, in2[1]))

    circuit(ax1, build, fontsize=9)
    ax1.set_xlim(-0.1, 6.4)
    ax1.set_ylim(0.0, 4.6)
    ax1.text(0.0, 3.85, r"$v_{in+}$", ha="left", fontsize=9)
    ax1.text(0.0, 2.15, r"$v_{in-}$", ha="left", fontsize=9)
    ax1.text(5.35, 3.15, r"$V_{out}$", ha="left", va="center", fontsize=9)
    ax1.text(2.9, 0.3, r"$I_{OS}=|I_{B1}-I_{B2}|$；CMOS 栅极漏电小，$I_{OS}$ 常可忽略",
             ha="center", fontsize=7.8, color="#444444")
    ax1.set_title("(a) 把失调折到输入端：串一个 $V_{OS}$ 电压源", fontsize=9.3)

    x = np.linspace(-8, 8, 600)
    ideal = np.clip(1000 * x * 1e-3, -2.5, 2.5)
    real = np.clip(1000 * (x - 5) * 1e-3, -2.5, 2.5)
    ax2.plot(x, ideal, color=GREY, lw=1.6, ls="--", label="理想：过原点")
    ax2.plot(x, real, color=SECONDARY, lw=2.0, label="实际：零点右移 $V_{OS}$")
    ax2.axhline(0, color=GREY, lw=0.7)
    ax2.axvline(0, color=GREY, lw=0.7)
    ax2.plot([5], [0], "o", color=SECONDARY, ms=6)
    ax2.annotate("$V_{OS}=5$ mV\n输入为 0 时输出不为 0", xy=(5, 0), xytext=(-7.6, 1.2),
                 fontsize=8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("", xy=(0, 0), xytext=(5, 0),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax2.text(2.5, -0.32, "$V_{OS}$", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_xlim(-8, 8)
    ax2.set_ylim(-3.0, 3.0)
    ax2.set_xlabel("差分输入电压 $v_{in+}-v_{in-}$ (mV)")
    ax2.set_ylabel("$V_{out}$ (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=7.8)
    ax2.set_title("(b) 开环传输曲线：典型 $V_{OS}$ 1~10 mV", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-offset-def", output_dir)


def _pelgrom_curve(output_dir: Path | None) -> Path:
    """4.2 Pelgrom 模型：σ_ΔVT = A_VT / sqrt(WL)，A_VT=5 mV·μm。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    area = np.linspace(1, 100, 500)
    sigma = 5.0 / np.sqrt(area)
    ax.plot(area, sigma, color=PRIMARY, lw=2.0, label=r"$\sigma_{\Delta V_T}=A_{VT}/\sqrt{WL}$")
    for a, lab in ((4, "4 μm²\n2.5 mV"), (10, "10 μm²\n1.58 mV")):
        ax.plot([a], [5 / np.sqrt(a)], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(a, 5 / np.sqrt(a)), xytext=(6, 10), textcoords="offset points",
                    fontsize=8, color=SECONDARY)
    ax.plot([40], [5 / np.sqrt(40)], "o", color=SECONDARY, ms=6)
    ax.annotate("面积 ×4 → 标准差 ÷2（平方根律）\n40 μm² 时 0.79 mV", xy=(40, 0.79), xytext=(55, 2.05),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.axvspan(30, 100, color=GREEN, alpha=0.08, lw=0)
    ax.text(65, 2.55, "精密匹配区：\n靠面积换匹配", ha="center", fontsize=8.5, color="#1B6B4A")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 3.2)
    ax.set_xlabel(r"器件面积 $WL$ (μm²)")
    ax.set_ylabel(r"阈值失配标准差 $\sigma_{\Delta V_T}$ (mV)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("失配标准差按面积平方根下降：越大的管子越一致", fontsize=10)
    return save(fig, "4.29.2", "opamp-pelgrom-curve", output_dir)


def _chopper_autozero(output_dir: Path | None) -> Path:
    """4.3 斩波 vs 自动校零：链路框图 + 输出频谱位置（f_chop=100 kHz）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.6, height=2.6)

    # (a) 斩波链路
    ax = axes[0]
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    chain = [
        (1.1, "输入\n$v_{in}$", "#EAF2F8", PRIMARY),
        (3.1, "调制 ×方波\n$f_{chop}$", "#FFF4E0", ORANGE),
        (5.3, "放大 A\n叠加 $V_{OS}$、1/f", "#EAF2F8", PRIMARY),
        (7.5, "解调 ×方波\n$f_{chop}$", "#FFF4E0", ORANGE),
        (9.6, "LPF\n低通", "#E8F5EE", GREEN),
    ]
    for i, (cx, txt, fc, ec) in enumerate(chain):
        _box(ax, cx, 1.7, 1.75, 1.25, txt, fc=fc, ec=ec, fs=7.6)
        if i:
            _link(ax, (chain[i - 1][0] + 0.88, 1.7), (cx - 0.88, 1.7), lw=1.1, ms=10)
    ax.text(5.3, 0.35, "先搬到高频，再解调回来：失调被留在 $f_{chop}$ 附近", ha="center", fontsize=7.8, color="#444444")
    ax.set_title("(a) 斩波：调制 → 放大 → 解调 → 低通", fontsize=9.3)

    # (b) 自动校零链路
    ax = axes[1]
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    az = [
        (1.7, "$\\phi_1$ 采样相\n把失调存进 $C_{az}$", "#FFF4E0", ORANGE),
        (5.3, "$\\phi_2$ 放大相\n输入减去 $C_{az}$ 上的失调", "#EAF2F8", PRIMARY),
        (8.9, "输出\n只剩信号", "#E8F5EE", GREEN),
    ]
    for i, (cx, txt, fc, ec) in enumerate(az):
        _box(ax, cx, 1.7, 3.0, 1.35, txt, fc=fc, ec=ec, fs=7.8)
        if i:
            _link(ax, (az[i - 1][0] + 1.5, 1.7), (cx - 1.5, 1.7), lw=1.1, ms=10)
    ax.text(5.3, 0.35, "两相轮换：周期性把失调归零，代价是 kTC 噪声折叠", ha="center", fontsize=7.8, color="#444444")
    ax.set_title("(b) 自动校零：采样存失调，放大相扣除", fontsize=9.3)

    # (c) 斩波后频谱：信号在基带，失调与 1/f 被搬到 f_chop
    ax = axes[2]
    f = np.logspace(1, 7, 800)
    floor = 4.0
    noise = floor + 30 / np.sqrt(f / 1e2 + 1)
    ax.loglog(f, noise, color=PURPLE, lw=1.6, label="剩余噪声")
    ax.vlines(1e3, 0, 60, color=PRIMARY, lw=2.0)
    ax.plot([1e3], [60], "o", color=PRIMARY, ms=5)
    ax.text(1.3e3, 55, "信号", fontsize=7.8, color=PRIMARY)
    ax.vlines(1e5, 0, 150, color=ORANGE, lw=2.0)
    ax.plot([1e5], [150], "o", color=ORANGE, ms=5)
    ax.text(1.1e5, 115, "失调 + 1/f\n被搬到 $f_{chop}$", fontsize=7.6, color=ORANGE)
    lpf = 70 / (1 + (f / 5e4) ** 3)
    ax.loglog(f, lpf, color=GREEN, lw=1.3, ls="--")
    ax.text(2.2e5, 8, "LPF 截止\n把搬走的\n失调滤掉", fontsize=7.4, color="#1B6B4A")
    ax.set_xlim(1e1, 1e7)
    ax.set_ylim(1, 400)
    ax.set_xlabel("频率 (Hz)", fontsize=8)
    ax.set_ylabel("幅度（示意）", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, which="both", ls="--")
    ax.set_title("(c) 斩波后：失调在 $f_{chop}$ 附近", fontsize=9.3)

    # (d) 自动校零后频谱：失调归零，但 kTC 噪声折叠抬高带内噪底
    ax = axes[3]
    f = np.logspace(1, 7, 800)
    base = 4.0 + 20 / np.sqrt(f / 1e2 + 1)
    folded = 18 + 0 * f
    ax.loglog(f, base, color=PURPLE, lw=1.6, label="1/f + 热噪声")
    ax.loglog(f, np.maximum(base, folded), color=SECONDARY, lw=1.5, ls="--", label="叠加 kTC 噪声折叠")
    ax.vlines(1e3, 0, 55, color=PRIMARY, lw=2.0)
    ax.plot([1e3], [55], "o", color=PRIMARY, ms=5)
    ax.text(1.3e3, 50, "信号", fontsize=7.8, color=PRIMARY)
    ax.text(2e1, 95, "失调几乎归零，\n但带内噪底被抬高", fontsize=7.8, color=SECONDARY)
    ax.set_xlim(1e1, 1e7)
    ax.set_ylim(1, 400)
    ax.set_xlabel("频率 (Hz)", fontsize=8)
    ax.set_ylabel("幅度（示意）", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.2)
    ax.set_title("(d) 自动校零后：带内噪底抬高", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-chopper-autozero", output_dir)


def _pelgrom_example(output_dir: Path | None) -> Path:
    """算一遍：A_VT=5 mV·μm、W/L=10 μm/1 μm -> 1.58 mV -> 差分 2.2 mV -> 3σ 6.7 mV；
    面积 40 μm² 时 0.79 mV。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.2, width_ratios=[1.55, 1.0])

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 34)
    ax1.axis("off")
    boxes = [
        (12.5, 21, "已知\n$A_{VT}=5$ mV·μm\n$W/L=10\\ \\mu m/1\\ \\mu m$\n$WL=10$ μm²", "#EAF2F8", PRIMARY),
        (37.5, 21, "单管失配\n$\\sigma=A_{VT}/\\sqrt{WL}$\n$=5/\\sqrt{10}$\n$=1.58$ mV", "#EAF2F8", PRIMARY),
        (62.5, 21, "差分对失调\n$\\sqrt{2}\\times1.58$\n$=2.2$ mV", "#FFF4E0", ORANGE),
        (87.5, 21, "3σ 上限\n$3\\times2.2=6.7$ mV\n落在 1~10 mV\n典型范围", "#E8F5EE", GREEN),
    ]
    for cx, cy, txt, fc, ec in boxes:
        _box(ax1, cx, cy, 22, 17, txt, fc=fc, ec=ec, fs=8.0)
    for x in (23.5, 48.5, 73.5):
        _link(ax1, (x, 21), (x + 3.5, 21), lw=1.1, ms=10)
    ax1.text(50, 6.2, "合理性检查：面积增到 40 μm² 时 $5/\\sqrt{40}=0.79$ mV，按面积平方根缩小（×4 面积 → ÷2）",
             ha="center", fontsize=8, color="#444444")
    ax1.set_title("(a) Pelgrom 估算链：从工艺系数到 3σ 失调", fontsize=9.5)

    area = np.linspace(2, 60, 400)
    ax2.plot(area, 5.0 / np.sqrt(area), color=PRIMARY, lw=1.8)
    for a, c in ((10, SECONDARY), (40, GREEN)):
        ax2.plot([a], [5 / np.sqrt(a)], "o", color=c, ms=6)
    ax2.annotate("10 μm²\n1.58 mV", xy=(10, 1.58), xytext=(13, 2.72), fontsize=7.8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("40 μm²\n0.79 mV", xy=(40, 0.79), xytext=(42, 1.35), fontsize=7.8, color="#1B6B4A",
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.axhline(2.2, color=ORANGE, ls="--", lw=1.0)
    ax2.text(1.5, 2.34, "差分对 σ=2.2 mV", fontsize=7.8, color=ORANGE)
    ax2.set_xlim(0, 60)
    ax2.set_ylim(0, 3.4)
    ax2.set_xlabel(r"面积 $WL$ (μm²)")
    ax2.set_ylabel(r"$\sigma_{\Delta V_T}$ (mV)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 两点验证：面积 ×4，σ 减半", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-pelgrom-example", output_dir)


def _classab_stage(output_dir: Path | None) -> Path:
    """5.1 Class-AB 推挽输出级 + V_bias 设定 + 三类输出级传输特性对比。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.0, 1.05])

    def build(d):
        rail = 6.6
        d += elm.Line().at((1.0, rail)).to((6.2, rail))
        d += elm.Line().at((1.0, 0.4)).to((6.2, 0.4))
        mp = d.add(elm.PFet().at((2.6, rail)).right())
        mn = d.add(elm.NFet().at((2.6, 2.8)).right())
        d += elm.Line().at(mp.absanchors["drain"]).to((2.6, 4.2))
        d += elm.Line().at(mn.absanchors["drain"]).to((2.6, 4.2))
        d += elm.Dot().at((2.6, 4.2))
        d += elm.Line().at((2.6, 4.2)).right().to((6.0, 4.2))
        d += elm.Dot(open=True).at((6.0, 4.2))
        d += elm.Line().at((5.4, 4.2)).down().to((5.4, 3.3))
        d += elm.Resistor().at((5.4, 3.3)).down().to((5.4, 2.4)).label("$R_L$", loc="bottom")
        d += elm.Ground().at((5.4, 2.4))
        d += elm.Line().at(mn.absanchors["source"]).down().to((2.6, 0.4))
        # 两管栅极之间：V_BE 倍增器偏置块
        gp, gn = mp.absanchors["gate"], mn.absanchors["gate"]
        d += elm.Line().at(gp).to((4.2, gp[1]))
        d += elm.Line().at(gn).to((4.2, gn[1]))
        d += elm.Resistor().at((4.2, gp[1])).down().to((4.2, 4.5)).label("$V_{BE}$\n倍增器", loc="bottom")
        d += elm.Line().at((4.2, 4.5)).to((4.2, gn[1]))

    circuit(ax1, build, fontsize=8.5)
    ax1.set_xlim(0.2, 7.8)
    ax1.set_ylim(-0.3, 8.2)
    ax1.text(0.85, 6.85, r"$V_{DD}$", fontsize=9, ha="left")
    ax1.text(6.2, 4.35, r"$V_{out}$", ha="left", fontsize=9)
    ax1.text(2.25, 5.35, "上管 PMOS\n供出电流", ha="right", fontsize=7.8, color="#1B6B4A")
    ax1.text(2.25, 2.35, "下管 NMOS\n吸收电流", ha="right", fontsize=7.8, color="#0B3D5C")
    ax1.text(5.05, 5.45, "两栅之间 $V_{bias}$≈1.45 V", fontsize=7.5, color=ORANGE)
    ax1.text(4.0, -0.15, "静态时两管微导通：静态电流小，大信号时一侧全力供流", ha="center",
             fontsize=7.8, color="#444444")
    ax1.set_title("(a) 推挽输出级与低偏置", fontsize=9.3)

    v = np.linspace(-1.0, 1.0, 800)
    ib = np.where(v > 0.7, 5 * ((v - 0.7) / 0.3) ** 2, 0) - np.where(v < -0.7, 5 * ((-v - 0.7) / 0.3) ** 2, 0)
    iab = np.where(v > -0.15, 5 * ((v + 0.15) / 1.15) ** 2, 0) - np.where(v < 0.15, 5 * ((0.15 - v) / 1.15) ** 2, 0)
    ia = 5 * (1 + v)
    ax2.plot(v, ia, color=GREY, lw=1.6, ls=":", label="Class-A：静态电流大")
    ax2.plot(v, ib, color=SECONDARY, lw=1.8, ls="--", label="无偏置（Class-B）")
    ax2.plot(v, iab, color=PRIMARY, lw=2.2, label="Class-AB：微导通")
    ax2.axvspan(-0.7, 0.7, color=SECONDARY, alpha=0.08, lw=0)
    ax2.axhline(0, color=GREY, lw=0.7)
    ax2.axvline(0, color=GREY, lw=0.7)
    ax2.text(-0.66, 3.6, "交越失真区\n（无偏置时）", fontsize=7.8, color=SECONDARY)
    ax2.annotate("微导通区：过零处\n$g_m$ 不塌陷，$I_q$ 约几十 μA", xy=(0.0, 0.0), xytext=(0.12, 4.3),
                 fontsize=7.6, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(-1.0, 1.0)
    ax2.set_ylim(-5.5, 9.0)
    ax2.set_xlabel("$V_{in}$ (V)")
    ax2.set_ylabel("$I_{out}$ (mA)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.4)
    ax2.set_title("(b) 传输特性：无偏置有死区，微导通接上", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-classab-stage", output_dir)


def _crossover_tradeoff(output_dir: Path | None) -> Path:
    """5.2 偏置点折中：过低有死区、适中无死区、过高退化成 Class-A；失真降、功耗升。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    v = np.linspace(-1.0, 1.0, 800)

    def pp(v, iq_ov, k):
        return (np.where(v > -iq_ov, k * ((v + iq_ov) / (1 + iq_ov)) ** 2, 0)
                - np.where(v < iq_ov, k * ((iq_ov - v) / (1 + iq_ov)) ** 2, 0))

    ax1.plot(v, pp(v, 0.0, 5), color=SECONDARY, lw=1.6, ls="--", label="偏置过低：死区 ±0.7 V")
    ax1.plot(v, pp(v, 0.15, 5), color=PRIMARY, lw=2.2, label="偏置适中：$I_q$ 约 85 μA")
    ax1.plot(v, 5 * (1 + v), color=GREY, lw=1.6, ls=":", label="偏置过高：退化成 Class-A")
    ax1.axhline(0, color=GREY, lw=0.7)
    ax1.axvline(0, color=GREY, lw=0.7)
    ax1.annotate("死区：过零处两管都不导通\n交越失真", xy=(0.0, 0.0), xytext=(-0.95, 4.2),
                 fontsize=7.8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-1.0, 1.0)
    ax1.set_ylim(-5.5, 9.0)
    ax1.set_xlabel("$V_{in}$ (V)")
    ax1.set_ylabel("$I_{out}$ (mA)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=7.2)
    ax1.set_title("(a) 三种偏置的传输曲线", fontsize=9.3)

    iq = np.logspace(0, 3.7, 400)  # μA
    thd = 8.0 / (iq ** 0.45)
    pq = 6.6 * iq * 1e-3  # mW（两管静态电流之和）
    ax2.loglog(iq, thd, color=SECONDARY, lw=1.8, label="交越失真（相对值）")
    ax2.set_xlabel(r"静态电流 $I_q$ (μA)")
    ax2.set_ylabel("交越失真（相对值）", color=SECONDARY)
    ax2.tick_params(axis="y", colors=SECONDARY)
    ax2.grid(True, ls="--")
    ax2b = ax2.twinx()
    ax2b.loglog(iq, pq, color=PRIMARY, lw=1.8, label="静态功耗")
    ax2b.set_ylabel("静态功耗 (mW)", color=PRIMARY)
    ax2b.tick_params(axis="y", colors=PRIMARY)
    # 刻度放在最后设置，避免 loglog 重置格式化器后出现负指数
    ax2.set_yticks([0.2, 0.5, 1, 2, 5])
    ax2.set_yticklabels(["0.2", "0.5", "1", "2", "5"])
    ax2.set_xticks([1, 10, 100, 1000])
    ax2.set_xticklabels(["1", "10", "100", "1000"])
    ax2b.set_yticks([0.01, 0.1, 1, 10])
    ax2b.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax2.minorticks_off()
    ax2b.minorticks_off()
    ax2.axvline(85, color=GREEN, ls="--", lw=1.1)
    ax2.text(95, 4.2, "工程取点：刚好\n消除死区的最小偏置", fontsize=7.8, color="#1B6B4A")
    ax2.set_title("(b) 失真降、功耗升：偏置点就是折中", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-crossover-tradeoff", output_dir)


def _vbe_example(output_dir: Path | None) -> Path:
    """算一遍：V_BE 倍增器。R2 在集电极-基极、R1 在基极-发射极，
    V_bias=V_BE(1+R2/R1)=0.65*(1+1.23)=1.45 V，R1=10 kΩ、R2=12.3 kΩ。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6, width_ratios=[1.0, 1.35])

    def build(d):
        b = d.add(elm.BjtNpn().at((2.4, 2.6)).right())
        base = b.absanchors["base"]
        col = b.absanchors["collector"]
        emi = b.absanchors["emitter"]
        # 集电极 -> 上端
        d += elm.Line().at(col).up().to((col[0], 4.8))
        d += elm.Dot(open=True).at((col[0], 4.8))
        # R2：集电极-基极
        d += elm.Dot().at((col[0], 4.2))
        d += elm.Line().at((col[0], 4.2)).left().to((1.2, 4.2))
        d += elm.Resistor().at((1.2, 4.2)).down().to((1.2, 2.6)).label("$R_2$", loc="bottom")
        d += elm.Dot().at((1.2, 2.6))
        d += elm.Line().at((1.2, 2.6)).right().to(base)
        # R1：基极-发射极
        d += elm.Line().at((1.2, 2.6)).left().to((0.5, 2.6))
        d += elm.Resistor().at((0.5, 2.6)).down().to((0.5, 1.2)).label("$R_1$", loc="bottom")
        # 发射极 -> 下端，与 R1 下端相连
        d += elm.Line().at(emi).down().to((emi[0], 1.2))
        d += elm.Dot(open=True).at((emi[0], 1.2))
        d += elm.Line().at((emi[0], 1.2)).left().to((0.5, 1.2))

    circuit(ax1, build, fontsize=8.5)
    ax1.set_xlim(-0.1, 6.2)
    ax1.set_ylim(0.4, 5.8)
    ax1.text(2.7, 5.25, "上端 → 上管栅极", ha="left", fontsize=7.8, color="#444444")
    ax1.text(2.7, 0.65, "下端 → 下管栅极", ha="left", fontsize=7.8, color="#444444")
    ax1.annotate("", xy=(4.9, 4.8), xytext=(4.9, 1.2),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(5.0, 3.0, "$V_{bias}$\n1.45 V", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax1.text(0.05, 4.75, r"$R_2$：集电极-基极", ha="left", fontsize=7.8, color=PRIMARY)
    ax1.text(0.05, 0.85, r"$R_1$：基极-发射极", ha="left", fontsize=7.8, color=PRIMARY)
    ax1.set_title("(a) $V_{BE}$ 倍增器：用电阻比设定偏压", fontsize=9.3)

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 34)
    ax2.axis("off")
    boxes = [
        (12.5, 21, "目标\n$V_{bias}=0.70+0.75$\n$=1.45$ V\n$V_{BE}\\approx0.65$ V", "#EAF2F8", PRIMARY),
        (37.5, 21, "电阻比\n$R_2/R_1=V_{bias}/V_{BE}-1$\n$=1.45/0.65-1$\n$=1.23$", "#EAF2F8", PRIMARY),
        (62.5, 21, "取整\n$R_1=10$ kΩ\n$R_2=1.23\\times10$\n$=12.3$ kΩ", "#FFF4E0", ORANGE),
        (87.5, 21, "验算\n$0.65\\times(1+1.23)$\n$=1.45$ V\n恰好微导通", "#E8F5EE", GREEN),
    ]
    for cx, cy, txt, fc, ec in boxes:
        _box(ax2, cx, cy, 22, 17, txt, fc=fc, ec=ec, fs=7.8)
    for x in (23.5, 48.5, 73.5):
        _link(ax2, (x, 21), (x + 3.5, 21), lw=1.1, ms=10)
    ax2.text(50, 7.0, "温漂：$V_{BE}$ 约 -2 mV/°C，倍增后 $V_{bias}$ 约 -4.5 mV/°C，仍能微导通",
             ha="center", fontsize=7.8, color="#444444")
    ax2.text(50, 2.8, "温漂过大时再加自适应偏置补足", ha="center", fontsize=7.8, color="#444444")
    ax2.set_title("(b) 算一遍：从 1.45 V 反推 R2/R1", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-vbe-example", output_dir)


def _input_noise(output_dir: Path | None) -> Path:
    """6.1 输入等效噪声模型：v_n 串联 + i_n 并联，随源阻抗此消彼长。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.0, 1.05])

    def build(d):
        op = d.add(elm.Opamp().at((3.4, 2.2)).right())
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        out = op.absanchors["out"]
        d += elm.Dot(open=True).at((0.1, in1[1]))
        d += elm.Resistor().at((0.1, in1[1])).right().to((1.3, in1[1])).label("$R_s$", loc="top")
        d += elm.SourceV().at((1.3, in1[1])).right().to((2.3, in1[1])).label("$v_{n,in}$", loc="top")
        d += elm.Line().at((2.3, in1[1])).to(in1)
        d += elm.Dot().at((2.8, in1[1]))
        d += elm.SourceI().at((2.8, in1[1])).down().to((2.8, 1.0))
        d += elm.Ground().at((2.8, 1.0))
        d += elm.Line().at(out).right().to((6.2, out[1]))
        d += elm.Dot(open=True).at((6.2, out[1]))
        d += elm.Line().at((5.7, out[1])).down().to((5.7, in2[1]))
        d += elm.Line().at((5.7, in2[1])).left().to(in2)

    circuit(ax1, build, fontsize=8.5)
    ax1.set_xlim(0.0, 6.9)
    ax1.set_ylim(0.0, 4.4)
    ax1.text(0.05, 3.45, "源", ha="left", fontsize=8.5)
    ax1.text(6.3, 3.15, r"$V_{out}$", ha="left", fontsize=9)
    ax1.text(2.45, 1.85, r"$i_{n,in}$", ha="right", fontsize=8.5)
    ax1.text(3.45, 0.3, "输入端短路时测得 $v_{n,in}$；高阻源时 $i_{n,in}$ 流过 $R_s$ 变成噪声电压",
             ha="center", fontsize=7.5, color="#444444")
    ax1.set_title("(a) 把噪声折到输入端", fontsize=9.3)

    rs = np.logspace(3, 7, 500)
    vn = 10e-9
    inn = 0.1e-12
    ax2.loglog(rs, vn * np.ones_like(rs) * 1e9, color=PRIMARY, lw=1.6, ls="--", label=r"$v_{n,in}=10$ nV/√Hz")
    ax2.loglog(rs, inn * rs * 1e9, color=GREEN, lw=1.6, ls="--", label=r"$i_{n,in}\cdot R_s$")
    ax2.loglog(rs, np.hypot(vn, inn * rs) * 1e9, color=SECONDARY, lw=2.2, label="总输入噪声")
    ax2.axvline(1e5, color=GREY, ls=":", lw=1.0)
    ax2.annotate("交叉点 $R_s=v_{n,in}/i_{n,in}$\n$=100$ kΩ：两边贡献相等", xy=(1e5, 14), xytext=(2.2e3, 150),
                 fontsize=7.8, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.text(2e3, 4.0, "低阻源：\n电压噪声主导", fontsize=7.8, color=PRIMARY)
    ax2.text(2.0e6, 2.2, "高阻源：\n电流噪声主导", fontsize=7.8, color="#1B6B4A", ha="center")
    ax2.set_xlim(1e3, 1e7)
    ax2.set_ylim(1, 2000)
    ax2.set_xlabel(r"源阻抗 $R_s$ (Ω)")
    ax2.set_ylabel("输入等效噪声 (nV/√Hz)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=7.4)
    ax2.set_title("(b) 源阻抗决定谁主导", fontsize=9.3)
    return save(fig, "4.29.2", "opamp-input-noise", output_dir)


def _noise_corner(output_dir: Path | None) -> Path:
    """6.2 输入噪声谱：1/f 段 + 热噪声平台，交点即转折频率 f_c=10 kHz。

    取值依据：g_m=1 mA/V 时热噪声平台 4kT/g_m 折合约 4.1 nV/√Hz，取 f_c=10 kHz；
    面积 ×4 使 1/f 减半（f_c 降到 2.5 kHz），g_m ×4 使平台减半到 2.05 nV/√Hz。
    """
    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    f = np.logspace(0, 8, 700)
    vth = 4.1
    fc = 1e4
    ax.loglog(f, vth * np.sqrt(1 + fc / f), color=PRIMARY, lw=2.0, label="基准：平台 4.1 nV/√Hz，$f_c=10$ kHz")
    ax.loglog(f, vth * np.sqrt(1 + fc / 4 / f), color=GREEN, lw=1.7, ls="--", label="面积 ×4：1/f 段减半，$f_c$ 降到 2.5 kHz")
    ax.loglog(f, vth / 2 * np.sqrt(1 + fc / f), color=ORANGE, lw=1.7, ls=":", label=" $g_m$ ×4：平台减半到 2.05 nV/√Hz")
    ax.axvline(fc, color=GREY, ls=":", lw=1.0)
    ax.plot([fc], [vth], "o", color=PRIMARY, ms=6)
    ax.annotate("转折频率 $f_c$：\n1/f 与热噪声相等", xy=(fc, vth), xytext=(1.5e5, 0.55),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(2.0, 400, "低频 1/f 段：斜率 -1/2\n（平方密度斜率 -1）", fontsize=8, color="#444444")
    ax.annotate("", xy=(3.0, 70), xytext=(3.0, 300), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(3.4, 110, "加大面积 $W\\cdot L$", fontsize=8, color="#1B6B4A")
    ax.annotate("", xy=(2.0e7, 2.6), xytext=(2.0e7, 5.2), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax.text(1.3e7, 1.2, "加大 $g_m$", fontsize=8, color=ORANGE, ha="right")
    ax.text(1.0e5, 6.0, "热噪声平台 $4kT/g_m$（白噪声）", fontsize=8, color="#444444")
    ax.set_xlim(1, 1e8)
    ax.set_ylim(0.5, 1000)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("输入噪声谱密度 (nV/√Hz)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.8)
    ax.set_title("输入噪声谱：低频 1/f 斜线 + 高频热噪声平台，交点是转折频率", fontsize=10)
    return save(fig, "4.29.2", "opamp-noise-corner", output_dir)


def _layout_match(output_dir: Path | None) -> Path:
    """6.3 版图匹配：共质心交叉指 + dummy，以及保护环隔离与就近去耦。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.1, 1.0])

    ax1.set_xlim(0, 10.4)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    labels = ["D", "A", "B", "B", "A", "D"]
    cols = {"A": PRIMARY, "B": GREEN, "D": GREY}
    for i, lab in enumerate(labels):
        x = 0.7 + i * 1.5
        ax1.add_patch(plt_rect(x, 2.6, 1.35, 1.4, facecolor=cols[lab], alpha=0.35, edgecolor=cols[lab], lw=1.3))
        ax1.text(x + 0.675, 3.3, lab, ha="center", va="center", fontsize=11, color="#222222")
    ax1.text(0.7 + 0 * 1.5 + 0.675, 4.25, "dummy", ha="center", fontsize=7.5, color=GREY)
    ax1.text(0.7 + 5 * 1.5 + 0.675, 4.25, "dummy", ha="center", fontsize=7.5, color=GREY)
    ax1.annotate("", xy=(9.9, 5.6), xytext=(0.4, 5.6),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(5.1, 5.85, "工艺梯度（掺杂 / 温度 / 应力）", ha="center", fontsize=8, color=ORANGE)
    ax1.plot([5.125], [2.2], "v", color=PRIMARY, ms=8)
    ax1.plot([5.125], [2.2], "v", color=GREEN, ms=4)
    ax1.text(5.2, 1.65, "A 与 B 的几何中心重合（都在阵列中心）", ha="center", fontsize=8, color="#333333")
    ax1.text(5.2, 0.85, "交叉指 + dummy：梯度被平均，边缘刻蚀环境一致", ha="center", fontsize=8, color="#444444")
    ax1.set_title("(a) 共质心交叉指布局", fontsize=9.5)

    ax2.set_xlim(0, 10.4)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.add_patch(plt_rect(0.4, 0.8, 5.6, 4.4, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.6))
    ax2.add_patch(plt_rect(0.9, 1.3, 2.6, 2.4, facecolor="white", edgecolor=PRIMARY, lw=1.1))
    ax2.text(2.2, 2.5, "输入差分对\n（共质心）", ha="center", va="center", fontsize=7.8)
    ax2.add_patch(plt_rect(3.8, 1.3, 1.7, 1.1, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.1))
    ax2.text(4.65, 1.85, "去耦\n电容", ha="center", va="center", fontsize=7.5)
    ax2.text(3.2, 4.55, "保护环（Guard Ring）环绕", ha="center", fontsize=7.8, color=PRIMARY)
    ax2.add_patch(plt_rect(7.2, 1.0, 2.6, 3.6, facecolor="#F2F2F2", edgecolor=GREY, lw=1.2, ls="--"))
    ax2.text(8.5, 2.8, "数字 / 开关\n暂跳区", ha="center", va="center", fontsize=7.8, color="#555555")
    ax2.annotate("", xy=(6.1, 3.0), xytext=(7.1, 3.0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax2.text(6.6, 3.35, "衬底耦合", ha="center", fontsize=7.3, color=SECONDARY)
    ax2.text(5.2, 0.3, "敏感模拟区与数字区隔开，电源/地就近去耦，高阻走线尽量短",
             ha="center", fontsize=7.8, color="#444444")
    ax2.set_title("(b) 隔离与去耦", fontsize=9.5)
    return save(fig, "4.29.2", "opamp-layout-match", output_dir)
