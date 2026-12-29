"""4.34 电源管理 IC（一）：LDO 反馈环、PSRR 与负载瞬态。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.34"]

LOOP_DOT = r"""
digraph ldo {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  vin  [label="VIN"];
  mp   [label="调整管 Mp\nPMOS"];
  vout [label="VOUT\n给负载"];
  div  [label="反馈分压\nR1 / R2", fillcolor="#FFF4E0", color="#D55E00"];
  ea   [label="误差放大器\nEA"];
  vref [label="VREF", fillcolor="#E8F5EE", color="#009E73"];

  vin -> mp [label="I_LOAD"];
  mp -> vout;
  vout -> div [label="VOUT"];
  div -> ea [label="VFB"];
  vref -> ea;
  ea -> mp [label="栅极驱动", style=dashed, constraint=false, color="#D55E00",
            fontcolor="#D55E00"];
}
"""


def _psrr(ax):
    freq = np.logspace(1, 7, 800)
    psrr_lf = 64.0
    f_ea = 30e3
    loop = psrr_lf - 20 * np.log10(np.sqrt(1 + (freq / f_ea) ** 2))
    floor = 20.0
    psrr = np.maximum(loop, floor)

    ax.semilogx(freq, psrr, color=PRIMARY, linewidth=2.2, label="环路 + 馈通")
    ax.axhline(floor, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.1)
    ax.text(15, floor + 2.8, "CGD 馈通地板 ≈ 20 dB", fontsize=8.5,
            color=OKABE_ITO["grey"],
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})
    ax.axvline(1e3, color=ACCENT, linestyle=":", linewidth=1.0)
    ax.text(1.2e3, 55, "1 kHz\n≈ 64 dB", fontsize=8.5, color=ACCENT)
    ax.axvline(1e6, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.text(1.2e6, 45, "1 MHz\n约 30 dB", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("PSRR (dB)")
    ax.set_ylim(0, 70)
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("低频靠环路增益，高频靠低 CGD 与去耦", fontsize=10)


def _load_step(ax):
    t_us = np.linspace(0, 8, 1200)
    t0 = 1.0

    for label, amp, f_bw, color in (
        ("1 μF / 0.5 Ω", 0.130, 200e3, SECONDARY),
        ("4.7 μF / 0.1 Ω", 0.027, 500e3, ACCENT),
    ):
        tau = np.maximum(t_us * 1e-6 - t0 * 1e-6, 0.0)
        wn = 2 * np.pi * f_bw
        zeta = 0.7
        wd = wn * np.sqrt(1 - zeta ** 2)
        shape = np.exp(-zeta * wn * tau) * np.sin(wd * tau)
        shape /= np.max(shape) if np.max(shape) > 0 else 1.0
        vout = 1.2 - amp * shape
        vout[t_us < t0] = 1.2
        ax.plot(t_us, vout, color=color, linewidth=2.0, label=label)

    ax.axvline(t0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.annotate(
        "",
        xy=(1.55, 1.07),
        xytext=(1.55, 1.2),
        arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1},
    )
    ax.text(1.62, 1.13, "≈130 mV", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("时间 (μs)")
    ax.set_ylabel("VOUT (V)")
    ax.set_ylim(1.04, 1.22)
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"size": 9})
    ax.set_title("0.1 A 负载阶跃：ESR 与电容共同决定尖峰", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.34）：LDO 结构、调整管、稳定性、PSRR、瞬态与设计实例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, heatmap, panel_grid, save


def _box(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=8.5, lw=1.2):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=lw))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _wire(ax, pts, color="#333333", lw=1.4, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls)


def _ground(ax, x, y):
    ax.plot([x - 0.18, x + 0.18], [y, y], color="#333333", lw=1.4)
    ax.plot([x - 0.11, x + 0.11], [y - 0.1, y - 0.1], color="#333333", lw=1.2)
    ax.plot([x - 0.05, x + 0.05], [y - 0.2, y - 0.2], color="#333333", lw=1.0)


def _resistor_v(ax, x, y_top, y_bot, label="", color="#333333", label_side="right"):
    n = 6
    ys = np.linspace(y_top, y_bot, n + 1)
    amp = 0.12
    xs = [x] + [x + amp * (1 if i % 2 else -1) for i in range(1, n)] + [x]
    ax.plot(xs, ys, color=color, lw=1.3)
    if label:
        dx = 0.22 if label_side == "right" else -0.22
        ha = "left" if label_side == "right" else "right"
        ax.text(x + dx, (y_top + y_bot) / 2, label, ha=ha, va="center", fontsize=8.5, color=color)


def _cap_v(ax, x, y_top, y_bot, label="", color="#333333"):
    mid = (y_top + y_bot) / 2
    ax.plot([x, x], [y_top, mid + 0.08], color=color, lw=1.4)
    ax.plot([x - 0.22, x + 0.22], [mid + 0.08, mid + 0.08], color=color, lw=2.0)
    ax.plot([x - 0.22, x + 0.22], [mid - 0.08, mid - 0.08], color=color, lw=2.0)
    ax.plot([x, x], [mid - 0.08, y_bot], color=color, lw=1.4)
    if label:
        ax.text(x + 0.28, mid, label, ha="left", va="center", fontsize=8.5, color=color)


def _pmic_tree(output_dir: Path | None) -> Path:
    """2.1 PMIC 在系统中的位置：把一路电池/适配器电源变成多路受控电源。"""
    nodes = [
        ("adp", "适配器\\n5-12 V", {"fillcolor": "#F4F4F4", "color": "#666666"}),
        ("bat", "电池\\n3.7 V", {"fillcolor": "#F4F4F4", "color": "#666666"}),
        ("chg", "充电管理\\nCC-CV", {"fillcolor": "#FFF4E0", "color": "#D55E00"}),
        ("buck", "Buck 0.8 V / 3 A", {"fillcolor": "#EAF2F8", "color": "#0072B2"}),
        ("ldo1", "LDO 1.2 V", {"fillcolor": "#E8F5EE", "color": "#009E73"}),
        ("ldo2", "LDO 1.8 V", {"fillcolor": "#E8F5EE", "color": "#009E73"}),
        ("ldo3", "LDO 3.3 V", {"fillcolor": "#E8F5EE", "color": "#009E73"}),
        ("soc", "SoC 核心", None),
        ("ddr", "DDR 存储器", None),
        ("ana", "模拟 / PLL", None),
        ("io", "IO / 外设", None),
    ]
    edges = [
        ("adp", "chg", "供电"),
        ("chg", "bat", "充电"),
        ("bat", "buck"),
        ("bat", "ldo1"),
        ("bat", "ldo2"),
        ("bat", "ldo3"),
        ("buck", "soc"),
        ("ldo1", "ddr"),
        ("ldo2", "ana"),
        ("ldo3", "io"),
    ]
    src = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={
            "fontname": "WenQuanYi Zen Hei",
            "label": "PMIC：上电时序、过流保护与热关断统一管理多路电源",
            "labelloc": "t",
            "fontsize": "11",
        },
        clusters=[("pmic", ["chg", "buck", "ldo1", "ldo2", "ldo3"], "PMIC（电源管理 IC）")],
    )
    return save_dot(src, "4.34", "pmic-power-tree", output_dir)


def _pmic_tradeoff_matrix(output_dir: Path | None) -> Path:
    """2.3 设计指标与常用手段的权衡矩阵：改善/变差/中性。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    rows = ["压差 V_DO", "PSRR", "负载瞬态", "静态电流 I_Q", "面积 / 成本", "稳定性"]
    cols = ["增大 W/L", "提高 EA 增益", "增大 C_OUT", "降低 R_ESR", "提高带宽", "低阈值器件"]
    table = [
        ["改善", "中性", "中性", "中性", "中性", "改善"],
        ["中性", "改善", "改善", "中性", "改善", "中性"],
        ["改善", "改善", "改善", "改善", "改善", "中性"],
        ["变差", "变差", "中性", "中性", "变差", "变差"],
        ["变差", "中性", "变差", "中性", "中性", "中性"],
        ["变差", "需权衡", "需权衡", "需权衡", "需权衡", "中性"],
    ]
    cmap = {"改善": "#CDEBDC", "变差": "#F7D4C4", "中性": "#EDEDED", "需权衡": "#FCEFC7"}
    colors = [cmap[cell] for row in table for cell in row]
    heatmap(ax, [[0] * len(cols) for _ in rows], rows=rows, cols=cols, texts=table,
            cell_colors=colors, fontsize=8.8)
    ax.tick_params(axis="both", length=0)
    ax.set_xlabel("常用设计手段")
    ax.set_ylabel("设计指标")
    ax.set_title("设计指标之间的权衡：改善一项往往要付出另一项代价\n绿色=改善  橙色=变差  灰色=中性  黄色=需看补偿", fontsize=9.5)
    return save(fig, "4.34", "pmic-tradeoff-matrix", output_dir)


def _ldo_architecture(output_dir: Path | None) -> Path:
    """3.1 LDO 基本架构电路示意（替换原 ASCII 框图与旧 PNG）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.1)
    ax.set_xlim(0, 7.6)
    ax.set_ylim(0.35, 4.35)
    ax.axis("off")

    ax.text(0.15, 3.78, "VIN", fontsize=10)
    _wire(ax, [(0.65, 3.6), (1.4, 3.6)])
    _box(ax, 1.4, 3.2, 1.25, 0.8, "调整管 Mp\nPMOS", fontsize=8.5)
    _wire(ax, [(2.65, 3.6), (5.9, 3.6)])
    ax.plot([4.35], [3.6], "o", color="#333333", ms=4)
    ax.annotate("", xy=(4.15, 3.82), xytext=(3.0, 3.82),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(3.55, 3.92, "$I_{LOAD}$", ha="center", fontsize=9, color=PRIMARY)
    ax.text(6.0, 3.72, "VOUT", fontsize=10)

    _resistor_v(ax, 4.35, 3.6, 2.68, "R1")
    ax.plot([4.35], [2.45], "o", color="#333333", ms=4)
    _resistor_v(ax, 4.35, 2.45, 1.55, "R2")
    _wire(ax, [(4.35, 1.55), (4.35, 1.35)])
    _ground(ax, 4.35, 1.35)

    _box(ax, 0.9, 0.75, 1.3, 1.0, "误差放大器\nEA", color="#FFF4E0", edge="#D55E00", fontsize=8.5)
    ax.text(0.75, 1.48, "+", ha="center", va="center", fontsize=10)
    ax.text(0.75, 1.08, "-", ha="center", va="center", fontsize=10)
    ax.text(0.15, 1.48, "VREF", fontsize=9, va="center")
    _wire(ax, [(0.62, 1.48), (0.9, 1.48)])
    _wire(ax, [(4.35, 2.45), (3.0, 2.45), (3.0, 0.55), (0.55, 0.55), (0.55, 1.08), (0.9, 1.08)])
    ax.text(3.08, 2.55, "VFB", fontsize=8.5, color=SECONDARY)

    _wire(ax, [(2.2, 1.25), (2.55, 1.25), (2.55, 2.75), (2.03, 2.75), (2.03, 3.2)])
    ax.text(2.62, 1.9, "栅极驱动", fontsize=7.5, color=SECONDARY)

    _wire(ax, [(5.0, 3.6), (5.0, 2.8)])
    _cap_v(ax, 5.0, 2.8, 1.8, "COUT")
    _wire(ax, [(5.0, 1.8), (5.0, 1.35)])
    _ground(ax, 5.0, 1.35)

    _wire(ax, [(6.4, 3.6), (6.4, 2.7)])
    _resistor_v(ax, 6.4, 2.7, 1.55, "负载 $R_L$")
    _wire(ax, [(6.4, 1.55), (6.4, 1.35)])
    _ground(ax, 6.4, 1.35)

    ax.set_title("LDO 基本架构：调整管、误差放大器与反馈分压", fontsize=10)
    return save(fig, "4.34", "ldo-architecture", output_dir)


def _pass_pmos_nmos(output_dir: Path | None) -> Path:
    """3.2.1 PMOS 与 NMOS 调整管 LDO 并排对比（压差与栅极驱动）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8)

    def draw(ax, kind):
        ax.set_xlim(0, 6.6)
        ax.set_ylim(0.25, 4.5)
        ax.axis("off")
        ax.text(0.1, 3.78, "VIN", fontsize=9.5)
        _wire(ax, [(0.55, 3.6), (1.4, 3.6)])
        if kind == "pmos":
            _box(ax, 1.45, 3.2, 1.3, 0.8, "Mp\nPMOS", fontsize=8.5)
            ax.text(1.55, 3.3, "S", fontsize=7, color="#555555")
            ax.text(2.55, 3.3, "D", fontsize=7, color="#555555")
            top_note = "栅极驱动范围 0 ~ VIN：拉到地即全开，无需电荷泵"
            bot_note = r"压差区：$V_{SG}\approx V_{IN}$，$V_{DO}=I_{LOAD}R_{on}\approx |V_{DS,sat}|$（0.05~0.3 V）"
            title = "(a) PMOS 调整管：源极接 VIN"
        else:
            _box(ax, 1.45, 3.2, 1.3, 0.8, "Mn\nNMOS", fontsize=8.5)
            ax.text(1.55, 3.3, "D", fontsize=7, color="#555555")
            ax.text(2.55, 3.3, "S", fontsize=7, color="#555555")
            top_note = "栅极需高于 VOUT+VTH：靠电荷泵把驱动抬到 VIN 之上"
            bot_note = r"压差区：$V_{DO}\approx V_{GS}-V_{TH}$（0.3~0.6 V），比 PMOS 大"
            title = "(b) NMOS 调整管：源极接 VOUT"
        ax.text(2.1, 3.06, "G", fontsize=7, color="#555555", ha="center")
        _wire(ax, [(2.75, 3.6), (5.55, 3.6)])
        ax.annotate("", xy=(6.05, 3.6), xytext=(5.55, 3.6),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
        ax.text(5.75, 3.75, "VOUT", fontsize=9.5)
        ax.plot([4.9], [3.6], "o", color="#333333", ms=4)

        _resistor_v(ax, 4.9, 3.6, 2.68, "R1")
        ax.plot([4.9], [2.45], "o", color="#333333", ms=4)
        _resistor_v(ax, 4.9, 2.45, 1.55, "R2")
        _wire(ax, [(4.9, 1.55), (4.9, 1.35)])
        _ground(ax, 4.9, 1.35)

        _box(ax, 0.6, 0.8, 1.3, 0.95, "误差放大器\nEA", color="#FFF4E0", edge="#D55E00", fontsize=8)
        ax.text(0.48, 1.48, "+", ha="center", va="center", fontsize=9)
        ax.text(0.48, 1.08, "-", ha="center", va="center", fontsize=9)
        ax.text(0.05, 1.48, "VREF", fontsize=8.5, va="center")
        _wire(ax, [(0.42, 1.48), (0.6, 1.48)])
        _wire(ax, [(4.9, 2.45), (4.55, 2.45), (4.55, 0.55), (0.3, 0.55), (0.3, 1.08), (0.6, 1.08)])
        ax.text(4.0, 2.55, "VFB", fontsize=8, color=SECONDARY)

        if kind == "pmos":
            _wire(ax, [(1.9, 1.25), (2.4, 1.25), (2.4, 2.75), (2.1, 2.75), (2.1, 3.2)])
        else:
            _wire(ax, [(1.9, 1.25), (2.4, 1.25), (2.4, 1.75)])
            _box(ax, 2.15, 1.75, 1.15, 0.6, "电荷泵\nVg>VOUT+VTH", color="#EAF2F8", edge=PRIMARY, fontsize=7)
            _wire(ax, [(2.4, 2.35), (2.4, 2.75), (2.1, 2.75), (2.1, 3.2)])
        ax.text(0.1, 4.34, top_note, fontsize=8, color="#333333")
        ax.text(0.1, 0.33, bot_note, fontsize=8, color="#333333")
        ax.set_title(title, fontsize=9.5)

    draw(ax1, "pmos")
    draw(ax2, "nmos")
    return save(fig, "4.34", "ldo-pass-pmos-nmos", output_dir)


def _ldo_vout_vin(output_dir: Path | None) -> Path:
    """3.2.2 VOUT 随 VIN 变化：截止区、压差区、线性调整区与 VDO。

    取值依据：3.7 节设计实例 VOUT=1.2 V、100 mA 时 VDO=200 mV；
    10 mA 时按 VDO=I_LOAD*R_on（R_on=2 Ω）取 20 mV；V_TH=0.7 V。
    """
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    vin = np.linspace(0, 3.6, 1500)
    vth, vout_nom = 0.7, 1.2

    def curve(vdo):
        raw = np.maximum(vin - vdo, 0)
        out = np.where(vin < vth, 0.0, raw)
        return np.minimum(out, vout_nom)

    ax.axvspan(0, vth, color="#F2F2F2", lw=0)
    ax.axvspan(vth, vout_nom + 0.2, color="#FFF4E0", lw=0)
    ax.axvspan(vout_nom + 0.2, 3.6, color="#E8F5EE", lw=0)
    ax.plot(vin, vin, color=GREY, ls="--", lw=1.0, label="$V_{OUT}=V_{IN}$ 参考")
    ax.plot(vin, curve(0.2), color=PRIMARY, lw=2.2, label="100 mA（$V_{DO}$=200 mV）")
    ax.plot(vin, curve(0.02), color=SECONDARY, lw=1.8, ls="--", label="10 mA（$V_{DO}$=20 mV）")
    ax.text(0.32, 3.35, "截止区\nVIN<VTH", ha="center", fontsize=8.5, color="#555555")
    ax.text(1.03, 3.35, "压差区", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(2.45, 3.35, "线性调整区（稳压）", ha="center", fontsize=8.5, color=GREEN)

    ax.plot([1.4], [1.2], "o", color=PRIMARY, ms=6)
    ax.annotate("", xy=(1.4, 1.4), xytext=(1.4, 1.2),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text(1.48, 1.32, "$V_{DO}$=0.2 V", fontsize=8.5, color=PRIMARY)
    ax.annotate("拐点 1.4 V（VOUT+V_DO）", xy=(1.4, 1.2), xytext=(1.52, 2.15),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([1.8], [1.2], "o", color=ACCENT, ms=6)
    ax.annotate("工作点 1.8 V：余量 0.4 V", xy=(1.8, 1.2), xytext=(2.05, 1.55),
                fontsize=8.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.plot([1.22], [1.2], "o", color=SECONDARY, ms=5)
    ax.set_xlim(0, 3.6)
    ax.set_ylim(0, 3.75)
    ax.set_xlabel("输入电压 VIN (V)")
    ax.set_ylabel("输出电压 VOUT (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("VOUT 随 VIN 变化：压差区 VOUT=VIN-V_DO，稳压后锁定 1.2 V", fontsize=10)
    return save(fig, "4.34", "ldo-vout-vin", output_dir)


def _ldo_loop_bode(output_dir: Path | None) -> Path:
    """3.3 稳定性：重载/轻载环路 Bode 图，标 p1、p2、z_ESR、fc 与 PM。

    示意参数（与 3.7 节 p1=2.8 kHz、z_ESR=339 kHz 同量级）：
    直流环路增益 42 dB；重载 p1=2.8 kHz、p2=150 kHz；轻载 p1=28 Hz、p2=1 kHz；
    z_ESR=339 kHz。重载 fc≈232 kHz、PM≈68°；轻载 fc≈1.7 kHz、PM≈31°。
    """
    fig, (axm, axp) = panel_grid(
        2, ncols=1, width=7.8, height=2.9, gridspec_kw={"height_ratios": [1.3, 1.0]}
    )
    f = np.logspace(1, 7, 3000)

    def loop(a0_db, fp1, fp2, fz):
        return 10 ** (a0_db / 20) * (1 + 1j * f / fz) / ((1 + 1j * f / fp1) * (1 + 1j * f / fp2))

    def fc_pm(h):
        mag = 20 * np.log10(np.abs(h))
        ph = np.degrees(np.unwrap(np.angle(h)))
        idx = np.where(mag[:-1] * mag[1:] < 0)[0][0]
        fc = np.exp(np.interp(0, [mag[idx], mag[idx + 1]], [np.log(f[idx]), np.log(f[idx + 1])]))
        pm = 180 + np.interp(np.log(fc), np.log(f), ph)
        return fc, pm

    h_heavy = loop(42, 2.8e3, 150e3, 339e3)
    h_light = loop(42, 28, 1e3, 339e3)
    mag_h, mag_l = 20 * np.log10(np.abs(h_heavy)), 20 * np.log10(np.abs(h_light))
    ph_h, ph_l = np.degrees(np.unwrap(np.angle(h_heavy))), np.degrees(np.unwrap(np.angle(h_light)))
    fc_h, pm_h = fc_pm(h_heavy)
    fc_l, pm_l = fc_pm(h_light)

    axm.semilogx(f, mag_h, color=PRIMARY, lw=2.0, label="重载 100 mA")
    axm.semilogx(f, mag_l, color=SECONDARY, lw=1.8, ls="--", label="轻载 1 mA")
    axm.axhline(0, color=GREY, lw=0.9)
    for xv, ls, c in ((2.8e3, ":", PRIMARY), (150e3, "-.", PRIMARY), (28, ":", SECONDARY), (1e3, "-.", SECONDARY), (339e3, "--", GREY)):
        axm.axvline(xv, color=c, ls=ls, lw=0.9)
    axm.text(30, 52, "轻载 $f_{p1}$\n28 Hz", fontsize=7.5, color=SECONDARY)
    axm.text(1.15e3, 62, "轻载 $f_{p2}$\n1 kHz", fontsize=7.5, color=SECONDARY)
    axm.text(3.1e3, 55, "重载 $f_{p1}$\n2.8 kHz", fontsize=7.5, color=PRIMARY)
    axm.text(120e3, 18, "重载 $f_{p2}$\n150 kHz", fontsize=7.5, color=PRIMARY, ha="right")
    axm.text(360e3, 52, "$f_{z,ESR}$\n339 kHz", fontsize=7.5, color="#555555")
    axm.plot([fc_h], [0], "o", color=PRIMARY, ms=5)
    axm.plot([fc_l], [0], "o", color=SECONDARY, ms=5)
    axm.annotate(r"$f_c\approx$%.0f kHz" % (fc_h / 1e3), xy=(fc_h, 0), xytext=(12, 14),
                 textcoords="offset points", fontsize=8, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    axm.annotate(r"$f_c\approx$%.1f kHz" % (fc_l / 1e3), xy=(fc_l, 0), xytext=(-8, -20),
                 textcoords="offset points", fontsize=8, color=SECONDARY, ha="right",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    axm.set_xlim(10, 1e7)
    axm.set_ylim(-55, 75)
    axm.set_ylabel("环路增益 (dB)")
    axm.grid(True, which="both", ls="--")
    axm.tick_params(labelbottom=False)
    axm.legend(loc="lower left", frameon=False, fontsize=8.5)
    axm.set_title("LDO 环路 Bode 图：重载 vs 轻载的极点、零点、穿越频率与相位裕度", fontsize=10)

    axp.semilogx(f, ph_h, color=PRIMARY, lw=2.0)
    axp.semilogx(f, ph_l, color=SECONDARY, lw=1.8, ls="--")
    axp.axhline(-180, color=GREY, ls="--", lw=0.9)
    axp.annotate("", xy=(fc_h, -180), xytext=(fc_h, -180 + pm_h),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    axp.text(fc_h * 1.15, -180 + pm_h / 2, r"PM$\approx$%.0f°" % pm_h, color=PRIMARY, fontsize=8.5, va="center")
    axp.annotate("", xy=(fc_l, -180), xytext=(fc_l, -180 + pm_l),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    axp.text(fc_l * 0.85, -180 + pm_l / 2, r"PM$\approx$%.0f°" % pm_l, color=SECONDARY, fontsize=8.5, ha="right", va="center")
    axp.text(2e3, -18, "重载：ESR 零点在 fc 附近，相位被抬回", fontsize=7.5, color=PRIMARY)
    axp.text(2e3, -31, "轻载：p1 与 p2 向低频靠拢，双极点吃掉相位，PM 下降", fontsize=7.5, color=SECONDARY)
    axp.set_xlim(10, 1e7)
    axp.set_ylim(-200, 10)
    axp.set_yticks([-180, -135, -90, -45, 0])
    axp.set_xlabel("频率 (Hz)")
    axp.set_ylabel("相位 (°)")
    axp.grid(True, which="both", ls="--")
    return save(fig, "4.34", "ldo-loop-bode", output_dir)


def _ldo_esr_window(output_dir: Path | None) -> Path:
    """3.3.2 ESR 稳定窗口：ESR 太小/合适/太大三种情况的环路相位曲线。

    取值依据：C_OUT=4.7 μF、p1=2.8 kHz、p2=150 kHz、高频寄生极点 p3=5 MHz、
    直流环路增益 42 dB；R_ESR=0.01/0.1/10 Ω 对应 z_ESR=3.39 MHz/339 kHz/3.39 kHz。
    """
    fig, axes = panel_grid(3, width=3.9, height=3.4)
    f = np.logspace(1, 7.5, 3000)
    c_out = 4.7e-6
    cases = [
        (0.01, "太小", "0.01 Ω", "零点在 fc 之外，无相位提升", SKY),
        (0.1, "合适", "0.1 Ω", "零点在 fc 附近，提供相位提升", GREEN),
        (10.0, "太大", "10 Ω", "零点过早，fc 冲到寄生极点", SECONDARY),
    ]
    for ax, (r_esr, tag, rtxt, note, color) in zip(axes, cases):
        fz = 1 / (2 * np.pi * r_esr * c_out)
        h = (
            10 ** (42 / 20)
            * (1 + 1j * f / fz)
            / ((1 + 1j * f / 2.8e3) * (1 + 1j * f / 150e3) * (1 + 1j * f / 5e6))
        )
        mag = 20 * np.log10(np.abs(h))
        ph = np.degrees(np.unwrap(np.angle(h)))
        idx = np.where(mag[:-1] * mag[1:] < 0)[0][0]
        fc = np.exp(np.interp(0, [mag[idx], mag[idx + 1]], [np.log(f[idx]), np.log(f[idx + 1])]))
        ph_fc = np.interp(np.log(fc), np.log(f), ph)
        pm = 180 + ph_fc
        ax.semilogx(f, ph, color=color, lw=2.0)
        ax.axhline(-180, color=GREY, ls="--", lw=0.9)
        ax.axvline(fz, color=GREY, ls=":", lw=1.0)
        ax.plot([fc], [ph_fc], "o", color=color, ms=5)
        ax.annotate("", xy=(fc, -180), xytext=(fc, ph_fc),
                    arrowprops=dict(arrowstyle="<->", color=color, lw=1.1))
        ax.text(fc * (1.15 if fc < 1e5 else 0.85), -180 + pm / 2,
                r"PM$\approx$%.0f°" % pm, fontsize=8, color=color,
                ha="left" if fc < 1e5 else "right", va="center")
        fc_txt = (r"$f_c\approx$%.0f kHz" % (fc / 1e3) if fc < 1e6 else r"$f_c\approx$%.1f MHz" % (fc / 1e6))
        ax.annotate(fc_txt, xy=(fc, ph_fc), xytext=(2e4, -35),
                    fontsize=7.5, color=color,
                    arrowprops=dict(arrowstyle="->", color=color, lw=0.8))
        if fz > 1e6:
            ax.text(fz * 0.85, -14, r"$f_z\approx$%.1f MHz" % (fz / 1e6), fontsize=7.5, color="#555555", ha="right")
        else:
            ax.text(fz * 1.15, -14, r"$f_z\approx$%.0f kHz" % (fz / 1e3), fontsize=7.5, color="#555555", ha="left")
        ax.text(0.04, 0.04, note, transform=ax.transAxes, fontsize=7.5, color=color, va="bottom")
        ax.set_xlim(10, 3e7)
        ax.set_ylim(-220, 5)
        ax.set_yticks([-180, -135, -90, -45, 0])
        ax.set_xlabel("频率 (Hz)")
        ax.set_ylabel("相位 (°)")
        ax.grid(True, which="both", ls="--")
        ax.set_title("R_ESR %s（%s）" % (tag, rtxt), fontsize=9.5)
    return save(fig, "4.34", "ldo-esr-window", output_dir)


def _ldo_doublet_step(output_dir: Path | None) -> Path:
    """3.3.3 极点-零点双重t：s 平面 p/z 贴近，阶跃响应出现慢尾。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.0, 1.35])

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    p, z = -1.0, -0.92
    ax1.plot([p], [0], "x", color=ORANGE, ms=11, mew=2.2)
    ax1.plot([z], [0], "o", mfc="none", mec=SKY, ms=11, mew=2.0)
    ax1.annotate("极点 p", xy=(p, 0), xytext=(-0.45, 0.45), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.annotate("零点 z", xy=(z, 0), xytext=(-1.25, -0.5), fontsize=8.5, color=SKY,
                 arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    ax1.annotate("", xy=(p, 0.22), xytext=(z, 0.22),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=0.9))
    ax1.text(-0.96, 0.3, "间距小", ha="center", fontsize=8, color="#333333")
    ax1.text(-1.3, 0.72, "左半平面（稳定）", fontsize=8, color="#555555")
    ax1.set_xlim(-1.35, 0.35)
    ax1.set_ylim(-0.85, 0.85)
    ax1.set_xlabel("实部 (σ/ω_n)")
    ax1.set_ylabel("虚部 (jω/ω_n)")
    ax1.grid(True, ls=":")
    ax1.set_title("极点与零点贴得很近", fontsize=9.5)

    t = np.linspace(1.0, 100, 1500)
    k, tau_f, tau_s = 0.08, 0.2, 20.0
    v = 1.2 * (1 - (1 - k) * np.exp(-t / tau_f) - k * np.exp(-t / tau_s))
    v_fast = 1.2 * (1 - np.exp(-t / tau_f))
    ax2.plot(t, v, color=PRIMARY, lw=2.0, label="含双重t：快建立 + 慢尾")
    ax2.plot(t, v_fast, color=GREY, lw=1.3, ls="--", label="无双重t：只剩快分量")
    ax2.axhline(1.2, color=GREY, lw=0.9, ls="--")
    ax2.axhspan(1.2 * 0.98, 1.2 * 1.02, color=GREEN, alpha=0.14, lw=0)
    t_settle = -tau_s * np.log(0.02 / k)
    ax2.axvline(t_settle, color=ORANGE, ls=":", lw=1.0)
    ax2.annotate("进入 2%% 带：约%.0f μs" % t_settle, xy=(t_settle, 1.2 * 0.98), xytext=(52, 1.218),
                 fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate(r"慢尾 $K\approx$8%（约 91 mV）" + "\n" + r"$\tau_{slow}\approx20$ μs",
                 xy=(30, 1.2 - 1.2 * k * np.exp(-30 / tau_s)), xytext=(42, 1.105),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(3, 1.092, "前 1 μs 快分量已完成，剩下的是慢尾", fontsize=7.5, color="#555555")
    ax2.set_xlim(0, 100)
    ax2.set_ylim(1.08, 1.23)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("VOUT (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("阶跃响应：快建立之后拖出一条慢尾", fontsize=9.5)
    return save(fig, "4.34", "ldo-doublet-step", output_dir)


def _ldo_psrr_breakdown(output_dir: Path | None) -> Path:
    """3.4 PSRR：低频环路增益、EA 带宽滚降与 C_GD 馈通地板，以及改善手段。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.7, width_ratios=[1.25, 1.0])

    f = np.logspace(1, 7, 1000)
    loop = 64 - 20 * np.log10(np.sqrt(1 + (f / 30e3) ** 2))
    feed = 20 + 10 * np.log10(1 + (2e6 / f) ** 2)
    total = np.minimum(loop, feed)
    ax1.semilogx(f, loop, color=PRIMARY, ls="--", lw=1.7, label="环路增益限制（64 dB 后随 EA 带宽滚降）")
    ax1.semilogx(f, feed, color=SECONDARY, ls=":", lw=1.9, label="C_GD 馈通限制（高频地板 20 dB）")
    ax1.semilogx(f, total, color="#333333", lw=2.3, label="总 PSRR（取更弱的一路）")
    ax1.axhline(20, color=GREY, ls="--", lw=0.9)
    ax1.axvline(1e3, color=GREY, ls=":", lw=0.9)
    ax1.axvline(1e6, color=GREY, ls=":", lw=0.9)
    ax1.plot([1e3], [64], "o", color=ACCENT, ms=5)
    ax1.text(1.2e3, 68, "1 kHz：64 dB", fontsize=8.5, color=ACCENT)
    ax1.plot([1e6], [27], "o", color=ACCENT, ms=5)
    ax1.annotate("1 MHz：约 27 dB", xy=(1e6, 27), xytext=(2.5e5, 55),
                 fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.8))
    ax1.text(1.5e3, 24, r"$C_{GD}$ 馈通地板 $\approx$20 dB", fontsize=8, color="#555555")
    ax1.set_xlim(10, 1e7)
    ax1.set_ylim(0, 80)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("PSRR (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax1.set_title("PSRR 随频率下降：三条限制取最弱", fontsize=9.5)

    items = [
        ("提高 EA 增益（功耗↑）", 10, 20, "低频", PRIMARY),
        ("前馈纹波消除（设计复杂）", 10, 15, "中频", SKY),
        ("Cascode 调整管（压差↑）", 10, 10, "高频", GREEN),
        ("RC 滤波 EA 电源（面积↑）", 20, 20, "高频", ORANGE),
        ("双层电源结构（效率↓）", 40, 40, "全频段", SECONDARY),
    ]
    y = np.arange(len(items))
    for i, (name, lo, hi, band, color) in enumerate(items):
        ax2.barh(i, lo, color=color, alpha=0.85, height=0.55)
        if hi > lo:
            ax2.barh(i, hi - lo, left=lo, color=color, alpha=0.35, height=0.55, hatch="//")
        label = "+%d~%d dB\n%s" % (lo, hi, band) if hi > lo else "+%d dB\n%s" % (lo, band)
        ax2.text(hi + 1.2, i, label, va="center", fontsize=8)
    ax2.set_yticks(y, [it[0] for it in items])
    ax2.invert_yaxis()
    ax2.set_xlim(0, 56)
    ax2.set_xlabel("PSRR 改善量 (dB)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("常用改善手段与代价", fontsize=9.5)
    return save(fig, "4.34", "ldo-psrr-breakdown", output_dir)


def _ldo_load_step_decomp(output_dir: Path | None) -> Path:
    """3.5 负载阶跃响应分解：ESR 瞬时跳变 + 电容线性斜坡 + 环路恢复。

    取值依据：算一遍 ΔI=0.1 A、C_OUT=1 μF、R_ESR=0.5 Ω、f_BW,CL=200 kHz：
    ΔV_ESR=50 mV、t_resp=0.8 μs、ΔV_C=80 mV、总尖峰 130 mV。
    """
    from matplotlib.lines import Line2D

    fig, (ax_i, ax_v) = panel_grid(
        2, ncols=1, width=7.8, height=2.8, gridspec_kw={"height_ratios": [1.0, 1.9]}
    )
    t = np.linspace(0, 16, 4000)
    i_load = np.where((t >= 2) & (t < 10), 100.0, 1.0)
    ax_i.plot(t, i_load, color=PRIMARY, lw=1.8, drawstyle="steps-post")
    ax_i.set_xlim(0, 16)
    ax_i.set_ylim(0, 125)
    ax_i.set_yticks([1, 100], ["1 mA", "100 mA"])
    ax_i.set_ylabel("I_LOAD")
    ax_i.grid(True, ls="--")
    ax_i.tick_params(labelbottom=False)
    ax_i.text(6, 110, r"$\Delta I_{LOAD}\approx$0.1 A", ha="center", fontsize=8.5, color=PRIMARY)
    ax_i.set_title(r"负载阶跃 1 mA $\to$ 100 mA（$\Delta I\approx$0.1 A）", fontsize=10)

    t1, t2, t_resp = 2.0, 10.0, 0.8
    v_nom = 1.2
    dv_esr = 0.1 * 0.5
    dv_c = 0.1 / 1e-6 * t_resp * 1e-6
    t_ramp1 = np.linspace(t1, t1 + t_resp, 50)
    v_ramp1 = v_nom - dv_esr - (dv_c / t_resp) * (t_ramp1 - t1)
    t_rec1 = np.linspace(t1 + t_resp, t2, 600)
    v_rec1 = v_nom - (dv_esr + dv_c) * np.exp(-(t_rec1 - (t1 + t_resp)) / t_resp)
    t_ramp2 = np.linspace(t2, t2 + t_resp, 50)
    v_ramp2 = v_nom + dv_esr + (dv_c / t_resp) * (t_ramp2 - t2)
    t_rec2 = np.linspace(t2 + t_resp, 16, 600)
    v_rec2 = v_nom + (dv_esr + dv_c) * np.exp(-(t_rec2 - (t2 + t_resp)) / t_resp)

    ax_v.plot([0, t1], [v_nom, v_nom], color=PRIMARY, lw=1.8)
    ax_v.plot([t1, t1], [v_nom, v_nom - dv_esr], color=ORANGE, lw=2.4)
    ax_v.plot(t_ramp1, v_ramp1, color=GREEN, lw=2.4)
    ax_v.plot(t_rec1, v_rec1, color=PRIMARY, lw=2.0)
    ax_v.plot([t2, t2], [v_nom, v_nom + dv_esr], color=ORANGE, lw=2.4)
    ax_v.plot(t_ramp2, v_ramp2, color=GREEN, lw=2.4)
    ax_v.plot(t_rec2, v_rec2, color=PRIMARY, lw=2.0)
    ax_v.axhline(v_nom, color=GREY, ls="--", lw=0.9)
    ax_v.axhline(v_nom * 1.01, color=GREY, ls=":", lw=0.8)
    ax_v.axhline(v_nom * 0.99, color=GREY, ls=":", lw=0.8)
    ax_v.text(9.4, 1.222, r"$\pm$1% 带", ha="right", fontsize=7.5, color="#555555")

    ax_v.annotate("", xy=(1.7, v_nom - dv_esr), xytext=(1.7, v_nom),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax_v.text(1.62, v_nom - dv_esr / 2, "ΔV_ESR=50 mV", ha="right", va="center", fontsize=8.5, color=ORANGE)
    ax_v.annotate("ΔV_C=80 mV\n斜率 ΔI/C_OUT", xy=(t1 + 0.4, v_nom - dv_esr - dv_c / 2),
                  xytext=(3.5, 1.25), fontsize=8.5, color=GREEN,
                  arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax_v.annotate("", xy=(t1 + t_resp, 1.228), xytext=(t1, 1.228),
                  arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.0))
    ax_v.text(t1 + t_resp / 2, 1.238, "t_resp=0.8 μs", ha="center", fontsize=8, color=GREEN)
    ax_v.plot([t1 + t_resp, 3.1], [v_nom - dv_esr - dv_c, v_nom - dv_esr - dv_c], color=GREY, ls=":", lw=0.8)
    ax_v.annotate("", xy=(3.0, v_nom - dv_esr - dv_c), xytext=(3.0, v_nom),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax_v.text(3.12, 1.065, "下冲 130 mV", va="center", fontsize=8.5, color=SECONDARY)
    ax_v.plot([t2 + t_resp, 15.2], [v_nom + dv_esr + dv_c, v_nom + dv_esr + dv_c], color=GREY, ls=":", lw=0.8)
    ax_v.annotate("", xy=(15.2, v_nom + dv_esr + dv_c), xytext=(15.2, v_nom),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax_v.text(14.1, v_nom + (dv_esr + dv_c) / 2, "过冲 130 mV", ha="right", va="center", fontsize=8.5, color=SECONDARY)
    t_settle = t1 + t_resp + t_resp * np.log((dv_esr + dv_c) / (0.01 * v_nom))
    ax_v.axvline(t_settle, color=GREY, ls=":", lw=0.9)
    ax_v.annotate(r"恢复到 $\pm$1%%：约%.1f μs" % (t_settle - t1), xy=(t_settle, v_nom * 0.99),
                  xytext=(5.0, 1.115), fontsize=8, color="#555555",
                  arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))
    ax_v.text(0.2, 1.355, "尖峰 = ESR 50 mV + 电容斜坡 80 mV = 130 mV（1 μF / 0.5 Ω）",
              fontsize=8.5, bbox=dict(facecolor="white", edgecolor="#CCCCCC", pad=2.5))
    handles = [
        Line2D([0], [0], color=ORANGE, lw=2.4, label="ESR 瞬时跳变"),
        Line2D([0], [0], color=GREEN, lw=2.4, label="电容线性斜坡"),
        Line2D([0], [0], color=PRIMARY, lw=2.0, label="环路恢复"),
    ]
    ax_v.legend(handles=handles, loc="lower right", frameon=False, fontsize=7.5)
    ax_v.set_xlim(0, 16)
    ax_v.set_ylim(1.05, 1.38)
    ax_v.set_xlabel("时间 (μs)")
    ax_v.set_ylabel("VOUT (V)")
    ax_v.grid(True, ls="--")
    ax_v.set_title("VOUT：ESR 跳变 + 电容斜坡 + 环路恢复（1 μF / 0.5 Ω）", fontsize=10)
    return save(fig, "4.34", "ldo-load-step-decomp", output_dir)


def _ldo_iq_efficiency(output_dir: Path | None) -> Path:
    """3.6 轻载效率与静态电流：eta=VOUT*I_LOAD/(VIN*(I_LOAD+I_Q))。

    取值依据：VIN=1.8 V、VOUT=1.2 V（3.7 节实例），I_Q=1/10/100 μA。
    """
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    i_load = np.logspace(-6, -1, 800)
    for iq, color, ls in ((1e-6, PRIMARY, "-"), (10e-6, SECONDARY, "--"), (100e-6, ACCENT, "-.")):
        eta = 1.2 * i_load / (1.8 * (i_load + iq)) * 100
        ax.semilogx(i_load, eta, color=color, lw=1.9, ls=ls, label="$I_Q$=%g μA" % (iq * 1e6))
    ax.axhline(1.2 / 1.8 * 100, color=GREY, ls="--", lw=1.0)
    ax.text(2e-6, 68.5, "理想上限 $V_{OUT}/V_{IN}$=66.7%", fontsize=8.5, color="#555555")
    ax.axvline(1e-4, color=GREY, ls=":", lw=1.0)
    for iq, y, color in ((1e-6, 66.0, PRIMARY), (10e-6, 60.6, SECONDARY), (100e-6, 33.3, ACCENT)):
        ax.plot([1e-4], [y], "o", color=color, ms=5)
    ax.text(1.5e-3, 5, r"100 μA 负载时：" + "\n" + r"1 μA $\to$ 66%" + "\n" + r"10 μA $\to$ 61%" + "\n" + r"100 μA $\to$ 33%",
            fontsize=8, color="#333333", va="bottom")
    ax.set_xlim(1e-6, 1e-1)
    ax.set_ylim(0, 78)
    ax.set_xticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1])
    ax.set_xticklabels(["1 μA", "10 μA", "100 μA", "1 mA", "10 mA", "100 mA"])
    ax.set_xlabel("负载电流 I_LOAD")
    ax.set_ylabel("轻载效率 η (%)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="center right", frameon=False, fontsize=8.5)
    ax.set_title("静态电流 I_Q 决定轻载效率：负载降到 I_Q 量级时效率腰斩", fontsize=10)
    return save(fig, "4.34", "ldo-iq-efficiency", output_dir)


def _ldo_design_example(output_dir: Path | None) -> Path:
    """3.7 1.2 V/100 mA LDO 设计实例：调整管尺寸、极零点位置与尖峰核对。

    取值依据：步骤1 R_on=2 Ω、W/L=5.7×10^3、L=0.5 μm → W≈2.84 mm；
    步骤3 p1=2.8 kHz、fc=200 kHz、z_ESR=339 kHz，1 μF/0.5 Ω 尖峰 130 mV，
    4.7 μF/0.1 Ω 尖峰 10+17≈27 mV，指标 <50 mV。
    """
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.9, height=3.5)

    vdo = np.linspace(0.05, 0.4, 200)
    wl = 0.1 / (80e-6 * vdo * (1.8 - 0.7))
    ax1.axvspan(50, 200, color=GREEN, alpha=0.08, lw=0)
    ax1.plot(vdo * 1000, wl, color=PRIMARY, lw=2.0)
    ax1.axvline(200, color=GREY, ls="--", lw=1.0)
    ax1.plot([200], [5682], "o", color=SECONDARY, ms=6)
    ax1.annotate(r"$V_{DO}$=200 mV" + "\n" + r"$W/L\approx5.7\times10^3$" + "\n" + r"L=0.5 μm $\to$ W$\approx$2.84 mm",
                 xy=(200, 5682), xytext=(232, 13500), fontsize=7.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(62, 3000, "指标区\n$V_{DO}$<200 mV", fontsize=7.5, color=GREEN)
    ax1.set_xlim(50, 400)
    ax1.set_ylim(0, 24000)
    ax1.set_xlabel("压差 $V_{DO}$ (mV)")
    ax1.set_ylabel("所需宽长比 W/L")
    ax1.grid(True, ls="--")
    ax1.set_title("步骤1：压差指标反算调整管尺寸", fontsize=9.5)

    ax2.set_xscale("log")
    ax2.set_xlim(1e3, 1e6)
    ax2.set_ylim(0, 1)
    ax2.axhline(0.5, color="#333333", lw=1.2)
    ax2.plot([2.8e3], [0.5], "x", color=ORANGE, ms=11, mew=2.2)
    ax2.plot([200e3], [0.5], "o", color=GREEN, ms=7)
    ax2.plot([339e3], [0.5], "o", mfc="none", mec=SKY, ms=11, mew=2.0)
    ax2.text(2.8e3, 0.62, "$f_{p1}$=2.8 kHz\n输出极点", ha="center", fontsize=8, color=ORANGE)
    ax2.text(200e3, 0.30, "fc=200 kHz\n穿越频率", ha="center", fontsize=8, color=GREEN)
    ax2.text(339e3, 0.62, "$f_{z,ESR}$=339 kHz\nESR 零点", ha="center", fontsize=8, color=SKY)
    ax2.set_yticks([])
    ax2.set_xlabel("频率 (Hz)")
    ax2.grid(True, which="both", axis="x", ls="--")
    ax2.text(0.03, 0.07, "零点在 fc 之上，提供相位提升\nPM>60°，满足稳定要求",
             transform=ax2.transAxes, fontsize=7.5, color="#333333")
    ax2.set_title("步骤3：极点、零点与穿越频率", fontsize=9.5)

    labels = ["1 μF / 0.5 Ω", "4.7 μF / 0.1 Ω"]
    esr = [50, 10]
    cap = [80, 17]
    x = np.arange(2)
    ax3.bar(x, esr, width=0.5, color=ORANGE, label="ESR 分量")
    ax3.bar(x, cap, width=0.5, bottom=esr, color=GREEN, label="电容分量")
    ax3.axhline(50, color=SECONDARY, ls="--", lw=1.2)
    ax3.text(1.45, 54, "指标 <50 mV", ha="right", fontsize=8, color=SECONDARY)
    for xi, e, c in zip(x, esr, cap):
        ax3.text(xi, e + c + 4, "%d mV" % (e + c), ha="center", fontsize=8.5)
    ax3.set_xticks(x, labels)
    ax3.set_ylabel("尖峰 (mV)")
    ax3.set_ylim(0, 150)
    ax3.grid(True, axis="y", ls="--")
    ax3.legend(loc="upper right", frameon=False, fontsize=8)
    ax3.set_title("步骤3：0.1 A 阶跃尖峰核对", fontsize=9.5)
    return save(fig, "4.34", "ldo-design-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 4.5), gridspec_kw={"wspace": 0.28}
    )
    _psrr(ax1)
    _load_step(ax2)
    fig.tight_layout()

    return [
        save_dot(LOOP_DOT, "4.34", "ldo-feedback-loop", output_dir),
        save_svg(fig, "4.34", "ldo-psrr-transient", output_dir),
        _pmic_tree(output_dir),
        _pmic_tradeoff_matrix(output_dir),
        _ldo_architecture(output_dir),
        _pass_pmos_nmos(output_dir),
        _ldo_vout_vin(output_dir),
        _ldo_loop_bode(output_dir),
        _ldo_esr_window(output_dir),
        _ldo_doublet_step(output_dir),
        _ldo_psrr_breakdown(output_dir),
        _ldo_load_step_decomp(output_dir),
        _ldo_iq_efficiency(output_dir),
        _ldo_design_example(output_dir),
    ]
