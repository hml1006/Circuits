"""4.29 运算放大器设计：设计闭环与拓扑取舍。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.29"]

DESIGN_FLOW = r"""
digraph opamp {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.34;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="1 明确规格\n增益 / 带宽 / 摆幅 / 功耗 / 噪声", fillcolor="#FFF4E0", color="#D55E00"];
  topo [label="2 选拓扑\n两级 / 套筒 cascode / 折叠 cascode"];
  hand [label="3 手算尺寸\n用平方律与电流预算"];
  sim  [label="4 SPICE 仿真\nDC / AC / 瞬态 / 噪声"];
  ok   [label="5 全部指标达标？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  layout [label="6 版图\n匹配、对称、寄生"];
  post [label="7 后仿真\n提取寄生后复核"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> topo -> hand -> sim -> ok;
  ok -> layout [label=" 是"];
  ok -> hand [label=" 否：改尺寸 / 换拓扑", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  layout -> post -> sign;
  post -> hand [label=" 不达标", style=dashed, color="#D55E00", fontcolor="#D55E00", constraint=false];
}
"""


def _topology_radar(output_dir: Path | None) -> Path:
    """三种常见运放拓扑的定性取舍（1–5 分，分数仅作相对示意）。"""
    plt = setup_matplotlib()

    labels = ["开环增益", "输出摆幅", "带宽", "功耗效率", "噪声"]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    series = [
        ("两级米勒", [4, 5, 3, 4, 3], SECONDARY),
        ("套筒 cascode", [4.6, 2, 4, 3, 4], PRIMARY),
        ("折叠 cascode", [4, 3, 4, 3, 4], ACCENT),
    ]

    fig, ax = plt.subplots(figsize=(5.6, 5.0), subplot_kw={"polar": True})
    for name, values, color in series:
        vals = values + values[:1]
        ax.plot(angles, vals, color=color, lw=1.8, label=name)
        ax.fill(angles, vals, color=color, alpha=0.10)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.tick_params(axis="x", pad=10)
    ax.set_ylim(0, 5.6)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=7, color=OKABE_ITO["grey"])
    ax.set_title("拓扑选择是取舍，不是找“最好”\n（定性示意，实际以仿真为准）",
                 fontsize=10.5, fontweight="bold", color="#333333", pad=18)
    ax.legend(loc="upper right", bbox_to_anchor=(1.14, 1.10), fontsize=8.5, frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.29", "opamp-topology-tradeoff", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.29）：指标读图、阶跃/FPBW、CMRR/PSRR 测法、走一遍原理图
# ---------------------------------------------------------------------------


def _bode_metrics(output_dir: Path | None) -> Path:
    """开环 Bode 图上读出 A_v0、GBW、PM、GM。

    取值依据：三点两极点模型，A_v0=80 dB，主极点 100 Hz，次极点 3 MHz、10 MHz；
    由此 GBW 约 0.95 MHz，相位裕度约 67°，增益裕度约 22 dB（与正文指标表 60~100 dB / >=60° / >=10 dB 对应）。
    """
    from primitives import GREY, ORANGE, GREEN, SECONDARY, bode, panel_grid, point, save

    fig, (axm, axp) = panel_grid(
        2, ncols=1, width=6.8, height=2.5, gridspec_kw={"height_ratios": [1.45, 1.0]}
    )
    f = np.logspace(1, 9, 2000)
    A0, p1, p2, p3 = 1e4, 100.0, 3e6, 10e6
    H = A0 / ((1 + 1j * f / p1) * (1 + 1j * f / p2) * (1 + 1j * f / p3))
    mag_db = 20 * np.log10(np.abs(H))
    phase = np.degrees(np.unwrap(np.angle(H)))
    logf = np.log10(f)

    fc = 10 ** np.interp(0.0, mag_db[::-1], logf[::-1])
    pm = 180.0 + np.interp(np.log10(fc), logf, phase)
    fg = 10 ** np.interp(-180.0, phase[::-1], logf[::-1])
    gm = -np.interp(np.log10(fg), logf, mag_db)

    bode(
        axm, axp, f, mag_db, phase,
        events=[(fc, ""), (fg, "")],
        mag_lim=(-60, 105), phase_lim=(-270, 10),
    )

    axm.annotate("", xy=(p1, 80), xytext=(20, 80), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    axm.text(25, 88, "$A_{v0}$ = 80 dB：低频平台（开环增益）", fontsize=9, color=PRIMARY)
    point(axm, fc, 0.0, "GBW = $f_T$ 约 %.2f MHz" % (fc / 1e6), dx=-118, dy=-24, color=SECONDARY, fontsize=8.5)
    axm.annotate("", xy=(fg, 0), xytext=(fg, -gm), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    axm.text(fg * 1.18, -gm / 2, "GM = %.0f dB" % gm, ha="left", va="center", fontsize=8.5, color=ORANGE)
    axm.text(fc, -55, "$f_T$", ha="center", fontsize=8.5, color=ORANGE)
    axm.text(fg, -55, "$f_{180}$", ha="center", fontsize=8.5, color=ORANGE)
    axm.set_title("开环 Bode 图：小信号指标都在这两条曲线上读出来", fontsize=10.5)

    axp.annotate("", xy=(fc, -180), xytext=(fc, -180 + pm),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    axp.text(fc * 0.55, -180 + pm / 2 + 4, "PM = %.0f°" % pm, ha="center", va="center", fontsize=8.5, color=GREEN)
    axp.text(1.5e1, -176, "相位 -180° 基准线", fontsize=8.5, color=GREY, va="bottom")
    axp.text(1.5e1, -252, "相位越低越危险；-180° 处还剩多少 dB 就是 GM", fontsize=8.5, color="#555555")
    return save(fig, "4.29", "opamp-bode-metrics", output_dir)


def _step_fpbw(output_dir: Path | None) -> Path:
    """阶跃响应（SR 爬升 + 指数建立 + 过冲）与 f>FPBW 时的正弦削顶。

    取值依据：SR=1 V/us，终值 1 V；建立段按 tau=0.2 us、周期 0.35 us 的欠阻尼示意，进入 +-2% 带约 1.25 us。
    右图：V_p=1 V 时 FPBW=SR/(2pi V_p) 约 159 kHz，取 f=250 kHz 演示被 SR 限速。
    """
    from primitives import GREEN, GREY, ORANGE, SECONDARY as RED, panel_grid, point, save

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)

    SR, Vf, t0 = 1.0, 1.0, 0.75
    t = np.linspace(0, 2.4, 2000)
    y = np.where(t < t0, SR * t, Vf - 0.25 * np.exp(-(t - t0) / 0.2) * np.cos(2 * np.pi * (t - t0) / 0.35))
    eps = 0.02 * Vf
    outside = np.where(np.abs(y - Vf) > eps)[0]
    ts = float(t[outside[-1] + 1]) if len(outside) else 0.0
    ipk = int(np.argmax(y))
    overshoot = (y[ipk] - Vf) / Vf * 100

    ax1.fill_between(t, Vf - eps, Vf + eps, color=GREEN, alpha=0.18, lw=0)
    ax1.plot(t, y, color=PRIMARY, lw=2.0)
    ax1.plot([0, t0], [0, SR * t0], "--", color=ORANGE, lw=1.5)
    ax1.axhline(Vf, color=GREY, ls=":", lw=1.0)
    ax1.text(1.35, 1.055, "$\\pm$2% 误差带", fontsize=8.5, color=GREEN)
    ax1.text(0.03, 0.30, "斜率 = SR = 1 V/μs\n（大信号爬升段）", fontsize=8.5, color=ORANGE)
    ax1.text(1.42, 0.56, "指数建立段\n（小信号，快慢由 GBW 定）", fontsize=8.5, color=PRIMARY)
    point(ax1, t[ipk], y[ipk], "过冲 %.0f%%" % overshoot, dx=10, dy=4, color=RED, fontsize=8.5)
    point(ax1, ts, Vf, "$t_s$ 约 %.2f μs" % ts, dx=6, dy=-32, color=GREEN, fontsize=8.5)
    ax1.set_xlim(0, 2.4)
    ax1.set_ylim(0, 1.28)
    ax1.set_xlabel("时间 (μs)")
    ax1.set_ylabel("输出 (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 阶跃响应：先按 SR 爬升，再指数收敛", fontsize=9.5)

    f_sin, Vp = 250e3, 1.0
    fp = 1e6 / (2 * np.pi * Vp)
    t2 = np.linspace(0, 4 / f_sin, 4000)
    ideal = Vp * np.sin(2 * np.pi * f_sin * t2)
    dt = t2[1] - t2[0]
    out = np.zeros_like(ideal)
    for k in range(1, len(t2)):
        out[k] = out[k - 1] + np.clip(ideal[k] - out[k - 1], -1e6 * dt, 1e6 * dt)
    ax2.plot(t2 * 1e6, ideal, "--", color=GREY, lw=1.3, label="想要的正弦")
    ax2.plot(t2 * 1e6, out, color=PRIMARY, lw=1.8, label="实际输出（被 SR 限速）")
    ax2.set_xlim(0, 4 / f_sin * 1e6)
    ax2.set_ylim(-1.6, 1.6)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("输出 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper center", ncol=2, frameon=False, fontsize=8)
    ax2.text(0.2, -1.46, "FPBW = SR/(2π$V_p$) = 1 V/μs / (2π x 1 V) 约 %.0f kHz" % (fp / 1e3),
             fontsize=8.5, color="#333333")
    ax2.set_title("(b) f = 250 kHz > FPBW：正弦被削成三角状", fontsize=9.5)
    return save(fig, "4.29", "opamp-step-fpbw", output_dir)


def _cmrr_psrr(output_dir: Path | None) -> Path:
    """CMRR / PSRR 的三种测量接法：差模、共模、电源激励分别测 A_dm、A_cm、A_ps。"""
    from matplotlib.patches import Polygon

    from primitives import GREEN, GREY, SECONDARY as RED, panel_grid, save

    fig, axes = panel_grid(3, width=3.0, height=3.3)

    def amp(ax, title):
        ax.set_xlim(0, 5.4)
        ax.set_ylim(0, 4.4)
        ax.axis("off")
        ax.add_patch(Polygon([(1.7, 1.5), (1.7, 3.1), (3.5, 2.3)], closed=True,
                             facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
        ax.text(2.05, 2.72, "+", fontsize=13, ha="center", va="center", color=PRIMARY)
        ax.text(2.05, 1.88, "-", fontsize=14, ha="center", va="center", color=PRIMARY)
        ax.annotate("", xy=(4.35, 2.3), xytext=(3.5, 2.3),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5))
        ax.text(4.42, 2.3, "$V_{out}$", fontsize=9.5, va="center", color=PRIMARY)
        ax.set_title(title, fontsize=9.5)

    # (a) 差模激励
    ax = axes[0]
    amp(ax, "(a) 差模激励：测 $A_{dm}$")
    ax.annotate("", xy=(1.68, 2.78), xytext=(0.55, 2.78),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax.text(0.55, 3.0, "$+V_{dm}/2$", fontsize=9, color=SECONDARY)
    ax.annotate("", xy=(1.68, 1.82), xytext=(0.55, 1.82),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax.text(0.55, 1.32, "$-V_{dm}/2$", fontsize=9, color=SECONDARY)
    ax.text(2.7, 0.85, "$V_{out}=A_{dm}V_{dm}$", fontsize=9.5, ha="center", color="#333333")
    ax.text(2.7, 0.30, "差模增益，希望大", fontsize=8.5, ha="center", color="#555555")

    # (b) 共模激励
    ax = axes[1]
    amp(ax, "(b) 共模激励：测 $A_{cm}$")
    ax.plot([1.0, 1.0], [1.82, 2.78], color="#333333", lw=1.3)
    ax.plot([1.0, 1.68], [2.78, 2.78], color="#333333", lw=1.3)
    ax.plot([1.0, 1.68], [1.82, 1.82], color="#333333", lw=1.3)
    ax.plot([1.0], [2.3], "o", color="#333333", ms=3.5)
    ax.annotate("", xy=(1.0, 2.3), xytext=(0.35, 2.3),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax.text(0.32, 2.52, "$V_{cm}$", fontsize=9, color=SECONDARY)
    ax.text(2.7, 0.85, "$V_{out}=A_{cm}V_{cm}$", fontsize=9.5, ha="center", color="#333333")
    ax.text(2.7, 0.30, "CMRR = $A_{dm}/A_{cm}$（60~100 dB）", fontsize=8.5, ha="center", color=GREEN)

    # (c) 电源激励
    ax = axes[2]
    amp(ax, "(c) 电源激励：测 $A_{ps}$")
    ax.plot([1.0, 1.0], [1.82, 2.78], color="#333333", lw=1.3)
    ax.plot([1.0, 1.68], [2.78, 2.78], color="#333333", lw=1.3)
    ax.plot([1.0, 1.68], [1.82, 1.82], color="#333333", lw=1.3)
    ax.text(0.15, 1.30, "输入固定不动（差模 = 0）", fontsize=8, color="#555555")
    ax.annotate("", xy=(2.55, 3.05), xytext=(2.55, 3.95),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax.text(2.68, 3.55, "$V_{DD}+v_p$", fontsize=9, color=SECONDARY)
    ax.text(2.7, 0.85, "$V_{out}=A_{ps}v_p$", fontsize=9.5, ha="center", color="#333333")
    ax.text(2.7, 0.30, "PSRR = $A_{dm}/A_{ps}$（60~80 dB）", fontsize=8.5, ha="center", color=GREEN)

    for a in axes:
        for sp in a.spines.values():
            sp.set_visible(False)
    return save(fig, "4.29", "opamp-cmrr-psrr", output_dir)


def _two_stage_values(output_dir: Path | None) -> Path:
    """走一遍：两级米勒运放初值落到元件上。

    数值取自正文：V_DD=1.8 V，总电流约 0.55 mA（<=1 mW），输入对每管 20 uA，
    g_m1 = 2*pi*10 MHz*2 pF 约 126 uS，C_C=2 pF，C_L=2 pF。
    """
    import schemdraw.elements as elm

    from primitives import ORANGE, circuit, panel_grid, save

    fig, (ax,) = panel_grid(1, width=8.0, height=4.8)

    def build(d):
        rail_y = 6.2
        d += elm.SourceV().at((-0.9, 0.0)).up().to((-0.9, rail_y)).label("$V_{DD}$=1.8 V", loc="bottom")
        d += elm.Ground().at((-0.9, 0.0))
        d += elm.Line().at((-0.9, rail_y)).to((10.2, rail_y))
        # 第一级：M1/M2 输入对，M3/M4 电流镜负载
        m3 = d.add(elm.PFet().at((1.9, 5.1)))
        m4 = d.add(elm.PFet().at((4.1, 5.1)).reverse())
        m1 = d.add(elm.NFet().at((1.9, 2.5)).reverse())
        m2 = d.add(elm.NFet().at((4.1, 2.5)))
        d += elm.Line().at(m3.absanchors["source"]).to((1.9, rail_y))
        d += elm.Line().at(m4.absanchors["source"]).to((4.1, rail_y))
        d += elm.Dot().at((1.9, rail_y))
        d += elm.Dot().at((4.1, rail_y))
        g3 = m3.absanchors["gate"]
        d += elm.Line().at(g3).to(m4.absanchors["gate"])
        d += elm.Line().at(g3).to((g3[0], 3.6))
        d += elm.Line().at((g3[0], 3.6)).to(m3.absanchors["drain"])
        d += elm.Dot().at(m3.absanchors["drain"])
        d += elm.Line().at(m3.absanchors["drain"]).to(m1.absanchors["drain"])
        d += elm.Line().at(m4.absanchors["drain"]).to(m2.absanchors["drain"])
        nx = m2.absanchors["drain"]
        d += elm.Dot().at(nx)
        # 输入端口
        g1 = m1.absanchors["gate"]
        d += elm.Line().at(g1).left().to((0.35, g1[1]))
        d += elm.Dot(open=True).at((0.35, g1[1]))
        d += elm.Label().at((0.15, g1[1] + 0.32)).label("$v_{in+}$", fontsize=9.5)
        g2 = m2.absanchors["gate"]
        d += elm.Line().at(g2).right().to((5.0, g2[1]))
        d += elm.Line().at((5.0, g2[1])).down().to((5.0, 1.55))
        d += elm.Dot(open=True).at((5.0, 1.55))
        d += elm.Label().at((5.15, 1.85)).label("$v_{in-}$", fontsize=9.5)
        # 尾电流源 I5
        s1, s2 = m1.absanchors["source"], m2.absanchors["source"]
        d += elm.Line().at(s1).down().to((s1[0], 1.15))
        d += elm.Line().at(s2).down().to((s2[0], 1.15))
        d += elm.Line().at((s1[0], 1.15)).to((s2[0], 1.15))
        d += elm.Dot().at((3.0, 1.15))
        d += elm.SourceI().at((3.0, 1.15)).down().to((3.0, 0.35))
        d += elm.Ground().at((3.0, 0.35))
        d += elm.Label().at((3.15, 0.55)).label("$I_5$=40 μA", halign="left", fontsize=8.5)
        # 节点 X 接到第二级 M6 栅极
        d += elm.Line().at(nx).right().to((7.4, nx[1]))
        d += elm.Line().at((7.4, nx[1])).down().to((7.4, 2.5))
        m6 = d.add(elm.NFet().at((8.7, 2.5)).reverse())
        d += elm.Line().at((7.4, 2.5)).to(m6.absanchors["gate"])
        d += elm.Label().at((6.2, nx[1] - 0.42)).label("X（第一级输出）", halign="center", fontsize=8.5)
        # 第二级：M6 共源 + M7 电流源
        m7 = d.add(elm.PFet().at((8.7, 5.1)))
        d += elm.Line().at(m7.absanchors["source"]).to((8.7, rail_y))
        d += elm.Dot().at((8.7, rail_y))
        g7 = m7.absanchors["gate"]
        d += elm.Line().at(g7).right().to((9.55, g7[1]))
        d += elm.Dot(open=True).at((9.55, g7[1]))
        d += elm.Label().at((9.70, g7[1] + 0.30)).label("$V_{bias}$", fontsize=9)
        out_y = 4.1
        d += elm.Line().at(m7.absanchors["drain"]).to((8.7, out_y))
        d += elm.Line().at(m6.absanchors["drain"]).to((8.7, out_y))
        d += elm.Dot().at((8.7, out_y))
        d += elm.Line().at((8.7, out_y)).right().to((10.1, out_y))
        d += elm.Dot(open=True).at((10.1, out_y))
        d += elm.Label().at((10.2, out_y + 0.28)).label("$V_{out}$", fontsize=9.5)
        # 负载电容 C_L
        d += elm.Dot().at((9.7, out_y))
        d += elm.Line().at((9.7, out_y)).down().to((9.7, 3.2))
        d += elm.Capacitor().at((9.7, 3.2)).down().to((9.7, 2.1))
        d += elm.Ground().at((9.7, 2.1))
        d += elm.Label().at((9.85, 2.65)).label("$C_L$=2 pF", halign="left", fontsize=8.5)
        d += elm.Line().at(m6.absanchors["source"]).down().to((8.7, 0.35))
        d += elm.Ground().at((8.7, 0.35))
        # 密勒补偿电容 C_C：跨接 X 与输出节点
        d += elm.Dot().at((5.6, nx[1]))
        d += elm.Line().at((5.6, nx[1])).up().to((5.6, out_y))
        d += elm.Capacitor().at((5.6, out_y)).right().to((7.7, out_y))
        d += elm.Line().at((7.7, out_y)).to((8.7, out_y))
        d += elm.Label().at((6.65, out_y + 0.28)).label("$C_C$=2 pF", halign="center", fontsize=8.5)
        # 器件角色标注
        d += elm.Label().at((1.45, 4.35)).label("$M_3$", fontsize=9.5)
        d += elm.Label().at((4.55, 4.35)).label("$M_4$", fontsize=9.5)
        d += elm.Label().at((1.45, 1.80)).label("$M_1$", fontsize=9.5)
        d += elm.Label().at((4.55, 1.80)).label("$M_2$", fontsize=9.5)
        d += elm.Label().at((8.25, 1.75)).label("$M_6$", fontsize=9.5)
        d += elm.Label().at((8.15, 4.55)).label("$M_7$", fontsize=9.5)

    circuit(ax, build, fontsize=9)
    ax.text(3.0, 6.75, "第一级：差分对 + 电流镜负载", fontsize=9, color=PRIMARY, ha="center")
    ax.text(8.7, 6.75, "第二级：共源放大", fontsize=9, color=PRIMARY, ha="center")
    ax.text(-0.85, 7.2, "总电流约 0.55 mA（1 mW / 1.8 V）", fontsize=8.5, color="#555555", ha="left")
    ax.text(0.0, 0.55, "输入对每管 20 μA\n$g_{m1}$ 约 126 μS：定 W/L",
            fontsize=8.2, color=ORANGE, ha="left", va="center")
    ax.set_title("走一遍初值：GBW=10 MHz、$C_C$=2 pF、$C_L$=2 pF 落到两级米勒运放上", fontsize=10)
    return save(fig, "4.29", "opamp-two-stage-values", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DESIGN_FLOW, "4.29", "opamp-design-flow", output_dir),
        _topology_radar(output_dir),
        _bode_metrics(output_dir),
        _step_fpbw(output_dir),
        _cmrr_psrr(output_dir),
        _two_stage_values(output_dir),
    ]
