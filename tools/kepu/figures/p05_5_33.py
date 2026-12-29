"""5.33 控制系统工程应用：数字 Buck 环路与伺服三环链路。"""

from pathlib import Path

import numpy as np

from common import PRIMARY, SECONDARY, save_dot, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, bode, dot_graph, flow_nodes, panel_grid, save, timing

CHAPTERS = ["5.33"]


def _buck_loop(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph buckloop {
  rankdir=LR;
  graph [label="数字 Buck 环路：采样 → 误差 → 数字 PID → PWM → 功率级 → 输出", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=11.5, margin="0.11,0.06"];
  edge [fontsize=10];

  REF [label="Vref"];
  S [shape=circle, label="+", width=0.4, fixedsize=true];
  PID [label="数字 PID\\n（增量式）"];
  PWM [label="PWM\\n占空比 d"];
  PWR [label="功率级\\nL / C / 开关管"];
  OUT [label="Vout"];
  ADC [label="ADC 采样\\n周期 T"];

  REF -> S;
  S -> PID [label="误差 e(k)"];
  PID -> PWM;
  PWM -> PWR;
  PWR -> OUT;
  OUT -> ADC [constraint=false];
  ADC -> S [constraint=false, label="反馈"];
}
"""
    return save_dot(dot_source, "5.33", "digital-buck-loop", output_dir)


def _servo_cascade(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph servocascade {
  rankdir=LR;
  graph [label="伺服三环级联：位置环（最外、最慢）→ 速度环 → 电流环（最内、最快）→ 电机", labelloc=t, fontsize=13];
  node [shape=box, style="rounded", fontsize=11.5, margin="0.11,0.06"];
  edge [fontsize=10];

  CMD [label="位置指令"];
  POS [label="位置环\\nP + 前馈\\n带宽最低"];
  VEL [label="速度环\\nPI\\n带宽中"];
  CUR [label="电流环\\n增量 PI\\n带宽最高"];
  MOT [label="电机\\n电枢 + 负载"];
  ENC [label="编码器 / 霍尔"];

  CMD -> POS;
  POS -> VEL [label="速度指令"];
  VEL -> CUR [label="电流指令"];
  CUR -> MOT [label="PWM"];
  MOT -> ENC;
  ENC -> POS [constraint=false, label="位置反馈"];
  ENC -> VEL [constraint=false, label="速度反馈"];
  ENC -> CUR [constraint=false, label="电流反馈", style=dashed];
}
"""
    return save_dot(dot_source, "5.33", "servo-cascade", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.33）：对象 Bode、III 型补偿、三环带宽、LDO、负载跳变与流程
# ---------------------------------------------------------------------------


def _buck_gvd_bode(output_dir: Path | None = None) -> Path:
    """Buck 功率级 G_vd：电解（ESR 零点低）vs 陶瓷（ESR 零点远）。f0=10 kHz，Q=2。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 6.4), sharex="col")
    f = np.logspace(1, 6, 700)
    f0, q = 10e3, 2.0
    denom = 1 - (f / f0) ** 2 + 1j * f / (q * f0)
    cases = [
        (3e3, "电解电容（大 ESR）：ESR 零点 $f_z$=3 kHz", "零点在 $f_0$ 附近，把斜率托回 -20 dB/dec"),
        (300e3, "陶瓷电容（小 ESR）：ESR 零点 $f_z$=300 kHz", "零点远离 $f_0$，$f_0$ 后长期 -40 dB/dec 下滑"),
    ]
    for col, (fz, title, note) in enumerate(cases):
        g = (1 + 1j * f / fz) / denom
        mag = 20 * np.log10(np.abs(g))
        phase = np.degrees(np.angle(g))
        axm, axp = axes[0, col], axes[1, col]
        bode(
            axm, axp, f, mag, phase,
            events=((fz, "$f_z$ %.0fk" % (fz / 1e3)), (f0, "$f_0$ 10k")),
            mag_lim=(-80, 20), phase_lim=(-200, 10),
        )
        axm.set_title(title, fontsize=10)
        axm.text(0.03, 0.08, note, transform=axm.transAxes, fontsize=9, color="#333333")
        axp.set_ylim(-200, 10)
    fig.suptitle("Buck 功率级 $G_{vd}$：LC 双极点在 10 kHz，ESR 零点位置决定高频斜率", fontsize=11)
    return save(fig, "5.33", "buck-gvd-bode", output_dir)


def _type3_response(f, fc, fz1, fz2, fp2, fp3):
    """III 型补偿器归一化响应（在 fc 处 0 dB）：原点极点 + 双零点 + 双高频极点。"""
    raw = (1 + 1j * f / fz1) * (1 + 1j * f / fz2) / (
        (1j * f / fc) * (1 + 1j * f / fp2) * (1 + 1j * f / fp3)
    )
    raw_fc = (1 + 1j * fc / fz1) * (1 + 1j * fc / fz2) / (
        (1j * fc / fc) * (1 + 1j * fc / fp2) * (1 + 1j * fc / fp3)
    )
    scale = 1.0 / np.abs(raw_fc)
    return raw * scale


def _comp_type3(output_dir: Path | None = None) -> Path:
    """III 型补偿器电路与 Bode：R1/R2 分压、反馈 (Rz+Cz)||Cp、输入前馈 Rf/Cf。"""
    import schemdraw.elements as elm

    from primitives import circuit

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 7.2))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.35, 1.0, 0.85])
    ax_c = fig.add_subplot(gs[0])
    axm = fig.add_subplot(gs[1])
    axp = fig.add_subplot(gs[2], sharex=axm)

    def build(d):
        d += elm.Dot(open=True).at((0.0, 2.625)).label("$V_{out}$", loc="left")
        d += elm.Line().at((0.0, 2.625)).right().length(0.3)
        d += elm.Resistor().at((0.3, 2.625)).right().length(1.2).label("$R_1$", loc="bottom")
        d += elm.Dot().at((1.5, 2.625))
        d += elm.Line().at((1.5, 2.625)).right().to((4.0, 2.625))
        d += elm.Resistor().at((1.5, 2.625)).down().length(1.1).label("$R_2$", loc="bottom")
        d += elm.Ground().at((1.5, 1.525))
        # 前馈支路 Rf + Cf（提供第二零点）
        d += elm.Line().at((0.0, 2.625)).up().length(0.825)
        d += elm.Line().at((0.0, 3.45)).right().length(0.3)
        d += elm.Resistor().at((0.3, 3.45)).right().length(0.9).label("$R_f$", loc="top")
        d += elm.Capacitor().at((1.2, 3.45)).right().length(0.9).label("$C_f$", loc="top")
        d += elm.Line().at((2.1, 3.45)).right().length(0.4)
        d += elm.Line().at((2.5, 3.45)).down().to((2.5, 2.625))
        d += elm.Dot().at((2.5, 2.625))
        # 误差放大器
        d += elm.Opamp().at((4.0, 2.0)).label("EA", loc="center")
        d += elm.Line().at((4.0, 1.375)).down().length(0.4)
        d += elm.Ground().at((4.0, 0.975))
        # 反馈支路 1：(Rz + Cz) 串联
        d += elm.Dot().at((6.165, 2.0))
        d += elm.Line().at((6.165, 2.0)).up().length(2.55)
        d += elm.Line().at((6.165, 4.55)).left().length(0.35)
        d += elm.Resistor().at((5.815, 4.55)).left().length(1.0).label("$R_z$", loc="top")
        d += elm.Capacitor().at((4.815, 4.55)).left().length(1.0).label("$C_z$", loc="top")
        d += elm.Line().at((3.815, 4.55)).left().to((3.3, 4.55))
        d += elm.Line().at((3.3, 4.55)).down().to((3.3, 2.625))
        # 反馈支路 2：Cp 并联
        d += elm.Line().at((6.165, 4.0)).left().length(0.45)
        d += elm.Capacitor().at((5.715, 4.0)).left().length(1.0).label("$C_p$", loc="top")
        d += elm.Line().at((4.715, 4.0)).left().to((3.3, 4.0))
        d += elm.Dot().at((3.3, 4.0))
        d += elm.Dot().at((3.3, 2.625))
        d += elm.Dot(open=True).at((6.165, 2.0)).label("$V_c$", loc="right")

    circuit(ax_c, build)
    ax_c.set_title(
        "III 型补偿：$R_1/R_2$ 分压进 EA，反馈 $(R_z+C_z)\\,||\\,C_p$，输入前馈 $R_f+C_f$",
        fontsize=10,
    )
    ax_c.text(0.02, 0.05, "反馈零点 $f_{z1}$（$R_z C_z$）与 $C_p$ 配出高频极点 $f_{p2}$；前馈 $R_f C_f$ 提供第二零点 $f_{z2}$",
              transform=ax_c.transAxes, fontsize=8.5, color="#333333")

    f = np.logspace(1, 6, 700)
    fc = 50e3
    fz1, fz2, fp2, fp3 = 10e3, 5e3, 150e3, 250e3
    g = _type3_response(f, fc, fz1, fz2, fp2, fp3)
    mag = 20 * np.log10(np.abs(g))
    phase = np.degrees(np.angle(g))
    bode(
        axm, axp, f, mag, phase,
        events=((fz2, "$f_{z2}$ 5k"), (fz1, "$f_{z1}$ 10k"), (fp2, "$f_{p2}$ 150k"), (fp3, "$f_{p3}$ 250k")),
        mag_lim=(-40, 60), phase_lim=(-100, 70),
    )
    axp.set_ylim(-100, 70)
    axp.set_yticks([-90, -45, 0, 45])
    axp.axhline(0, color=GREY, lw=0.8)
    axm.set_title("III 型补偿器 Bode：原点极点 -20 dB/dec，双零点抬相位，双高频极点压噪声", fontsize=10)
    return save(fig, "5.33", "comp-type3", output_dir)


def _type3_placement(output_dir: Path | None = None) -> Path:
    """数值例：对象（LC 双极点 10 kHz）+ III 型补偿 → 环路在 50 kHz 穿越，PM≈60°。"""
    fig, (axm, axp) = panel_grid(2, ncols=1, width=8.4, height=6.2, sharex=True)
    f = np.logspace(1, 6, 800)
    f0, q, fz_esr = 10e3, 1.5, 300e3
    plant = (1 + 1j * f / fz_esr) / (1 - (f / f0) ** 2 + 1j * f / (q * f0))
    fc = 50e3
    fz1, fz2, fp2, fp3 = 10e3, 5e3, 150e3, 250e3
    comp = _type3_response(f, fc, fz1, fz2, fp2, fp3)
    plant_fc = (1 + 1j * fc / fz_esr) / (1 - (fc / f0) ** 2 + 1j * fc / (q * f0))
    k = 1.0 / np.abs(plant_fc)
    loop = plant * comp * k

    plant_db = 20 * np.log10(np.abs(plant))
    comp_db = 20 * np.log10(np.abs(comp))
    loop_db = 20 * np.log10(np.abs(loop))
    plant_ph = np.degrees(np.angle(plant))
    comp_ph = np.degrees(np.angle(comp))
    loop_ph = np.degrees(np.angle(loop))
    pm = 180 + float(np.interp(fc, f, loop_ph))

    axm.semilogx(f, plant_db, color=SKY, lw=1.6, label="对象 $G_{vd}$（LC 双极点 10 kHz）")
    axm.semilogx(f, comp_db, color=ORANGE, lw=1.6, ls="--", label="补偿器 $G_c$（零点 5/10 kHz，极点 150/250 kHz）")
    axm.semilogx(f, loop_db, color=GREEN, lw=2.2, label="环路 $T=G_{vd}G_c$（穿越 50 kHz）")
    axm.axhline(0, color=GREY, lw=0.8)
    axm.axvline(f0, color=GREY, ls=":", lw=1.0)
    axm.axvline(fc, color=ORANGE, ls="--", lw=1.0)
    axm.plot([fc], [0], "o", color=GREEN, ms=6)
    axm.text(f0, 72, "$f_0$=10k", ha="center", fontsize=8.5, color="#555555")
    axm.text(fc, 72, "$f_c$=50k", ha="center", fontsize=8.5, color=ORANGE)
    axm.set_ylim(-60, 80)
    axm.set_ylabel("增益 (dB)")
    axm.set_title("数值例：LC 双极点 10 kHz + III 型补偿，环路在 50 kHz 穿越（归一化 0 dB）", fontsize=10)
    axm.grid(True, which="both", ls="--")
    axm.legend(loc="lower left", frameon=False, fontsize=8.5)

    axp.semilogx(f, plant_ph, color=SKY, lw=1.6)
    axp.semilogx(f, comp_ph, color=ORANGE, lw=1.6, ls="--")
    axp.semilogx(f, loop_ph, color=GREEN, lw=2.2)
    axp.axhline(-180, color=GREY, ls="--", lw=0.8)
    axp.axvline(fc, color=ORANGE, ls="--", lw=1.0)
    ph_fc = float(np.interp(fc, f, loop_ph))
    axp.annotate(
        "", xy=(fc, -180), xytext=(fc, ph_fc),
        arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3),
    )
    axp.text(fc * 1.12, (-180 + ph_fc) / 2, "PM$\\approx$%.0f°" % pm, color=GREEN, fontsize=9.5, va="center")
    axp.plot([fc], [ph_fc], "o", color=GREEN, ms=5)
    axp.set_ylim(-200, 60)
    axp.set_yticks([-180, -135, -90, -45, 0, 45])
    axp.set_ylabel("相位 (°)")
    axp.set_xlabel("频率 (Hz)")
    axp.set_title("相位：双零点把相位顶回，50 kHz 处离 -180° 约 %.0f°" % pm, fontsize=10)
    axp.grid(True, which="both", ls="--")
    return save(fig, "5.33", "type3-placement", output_dir)


def _servo_bandwidth(output_dir: Path | None = None) -> Path:
    """伺服三环开环幅频：电流 5 kHz、速度 500 Hz、位置 50 Hz，内环快 5~10 倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.55, 1.0])
    f = np.logspace(1, 5, 500)
    loops = [
        (5e3, PRIMARY, "电流环 5 kHz（最内、最快）"),
        (500.0, SKY, "速度环 500 Hz（中）"),
        (50.0, GREEN, "位置环 50 Hz（最外、最慢）"),
    ]
    for bw, c, lab in loops:
        ax1.semilogx(f, 20 * np.log10(bw / f), color=c, lw=1.9, label=lab)
        ax1.plot([bw], [0], "o", color=c, ms=6)
    ax1.axhline(0, color=GREY, lw=0.8)
    for bw, c, txt in ((500, SKY, "10×"), (5000, PRIMARY, "10×")):
        ax1.annotate(
            "", xy=(bw, 0), xytext=(bw / 10, 0),
            arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2),
        )
        ax1.text(np.sqrt(bw * bw / 10), 4, txt, ha="center", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(10, 1e5)
    ax1.set_ylim(-70, 60)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("开环增益 (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("三环开环幅频：带宽依次降低", fontsize=10)

    names = ["位置环", "速度环", "电流环"]
    bws = [50, 500, 5000]
    colors = [GREEN, SKY, PRIMARY]
    ax2.barh(range(3), bws, color=colors, height=0.55, alpha=0.85)
    ax2.set_xscale("log")
    ax2.set_yticks(range(3))
    ax2.set_yticklabels(names)
    for i, bw in enumerate(bws):
        ax2.text(bw * 1.15, i, "5 kHz" if bw >= 1000 else "%d Hz" % bw, va="center", fontsize=9)
    ax2.set_xlim(10, 5e4)
    ax2.set_xlabel("带宽 (Hz，对数刻度)")
    ax2.set_title("内环必须快于外环 5~10 倍", fontsize=10)
    ax2.grid(True, axis="x", which="both", ls="--")
    return save(fig, "5.33", "servo-bandwidth", output_dir)


def _ldo_stability(output_dir: Path | None = None) -> Path:
    """LDO 环路 Bode：陶瓷（ESR 零点远、PM 不足）vs 电解（ESR 零点补相位）。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 6.4), sharex="col")
    f = np.logspace(1, 6, 700)
    fp1, fp2 = 100.0, 2e3
    a0 = np.abs(1 + 1j * 20e3 / fp1) * np.abs(1 + 1j * 20e3 / fp2)
    cases = [
        (3e6, "陶瓷电容（ESR 小）：ESR 零点 3 MHz 太远"),
        (15e3, "电解电容（ESR 大）：ESR 零点 15 kHz 补相位"),
    ]
    for col, (fz, title) in enumerate(cases):
        l = a0 / ((1 + 1j * f / fp1) * (1 + 1j * f / fp2)) * (1 + 1j * f / fz)
        mag = 20 * np.log10(np.abs(l))
        phase = np.degrees(np.angle(l))
        axm, axp = axes[0, col], axes[1, col]
        events = ((fp2, "$f_{p2}$ 2k"),) if fz > 1e6 else ((fp2, "$f_{p2}$ 2k"), (fz, "$f_z$ 15k"))
        bode(axm, axp, f, mag, phase, events=events, mag_lim=(-40, 80), phase_lim=(-200, 10))
        idx = np.where(np.diff(np.sign(mag)))[0]
        fc = float(f[idx[0]]) if len(idx) else float(f[-1])
        ph_fc = float(np.interp(fc, f, phase))
        pm = 180 + ph_fc
        axm.plot([fc], [0], "o", color=GREEN, ms=6)
        axm.axvline(fc, color=GREEN, ls=":", lw=1.0)
        axp.plot([fc], [ph_fc], "o", color=GREEN, ms=5)
        axp.annotate(
            "", xy=(fc, -180), xytext=(fc, ph_fc),
            arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2),
        )
        if pm < 25:
            axp.annotate(
                "PM$\\approx$%.0f°" % pm, xy=(fc, ph_fc), xytext=(10, 18),
                textcoords="offset points", color=GREEN, fontsize=9,
            )
        else:
            axp.text(fc * 1.12, (-180 + ph_fc) / 2, "PM$\\approx$%.0f°" % pm, color=GREEN, fontsize=9, va="center")
        axm.set_title(title, fontsize=10)
        verdict = "PM$\\approx$%.0f°：不足，需内部补偿" % pm if pm < 45 else "PM$\\approx$%.0f°：满足 $\\geq$45°" % pm
        axm.text(0.03, 0.08, verdict, transform=axm.transAxes, fontsize=9,
                 color=SECONDARY if pm < 45 else GREEN)
        axp.set_ylim(-200, 10)
    fig.suptitle("LDO 稳定性：输出极点 2 kHz，ESR 零点位置决定相位裕度", fontsize=11)
    return save(fig, "5.33", "ldo-stability", output_dir)


def _buck_load_step(output_dir: Path | None = None) -> Path:
    """走一遍：负载 5→10 A 跳变经过数字 Buck 环路（fs=500 kHz，fc=50 kHz）。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.4)

    def vout_fn(t):
        return np.where(t < 10, 1.2, 1.2 - 0.08 * np.exp(-(t - 10) / 12.0))

    def duty_fn(t):
        return np.where(t < 14, 0.10, 0.22)

    def il_fn(t):
        return np.where(t < 10, 5.0, 5.0 + 5.0 * (1 - np.exp(-(t - 10) / 10.0)))

    rows = [
        {"name": "负载电流 (A)", "kind": "analog", "fn": lambda t: np.where(t < 10, 5.0, 10.0),
         "ylim": (0, 12), "color": SECONDARY},
        {"name": "Vout (V)", "kind": "analog", "fn": vout_fn, "ylim": (1.10, 1.22), "color": PRIMARY},
        {"name": "ADC 采样时钟", "kind": "clk", "t0": 0, "t1": 60, "period": 2},
        {"name": "占空比 d", "kind": "analog", "fn": duty_fn, "ylim": (0.05, 0.27), "color": ORANGE},
        {"name": "电感电流 (A)", "kind": "analog", "fn": il_fn, "ylim": (4, 11), "color": GREEN,
         "xlabel": "时间 (μs)"},
    ]
    timing(
        ax, rows, t_max=60,
        marks=[(10, "t=10 $\\mu$s 负载 5$\\to$10 A"), (45, "约 45 $\\mu$s 恢复")],
        phases=[(0, 10, "稳态"), (10, 45, "采样 $\\to$ PID $\\to$ PWM 调节"), (45, 60, "新稳态")],
    )
    ax.text(4.0, -0.30, "5 A", fontsize=8.5, color=SECONDARY, ha="center")
    ax.text(22.0, 0.31, "10 A", fontsize=8.5, color=SECONDARY, ha="center")
    ax.set_title("一次负载跳变经过数字 Buck 环路：ADC 每 2 μs 采样，PID 下一拍更新占空比", fontsize=10)
    return save(fig, "5.33", "buck-load-step", output_dir)


def _control_flow(output_dir: Path | None = None) -> Path:
    """综合设计流程五步：每步旁标对应章节号，校验不足回到补偿设计。"""
    nodes = flow_nodes([
        ("m1", "1 建对象模型\n求 G(s)、确认型别\n(5.25 / 5.26)", "start"),
        ("m2", "2 选穿越频率与裕度\n由超调/调节时间推带宽与 PM\n(5.26 / 5.28)"),
        ("m3", "3 选/设计补偿\nII/III 型、超前滞后、数字 PID\n(5.29)"),
        ("m4", "4 校验\n频域 Bode/奈奎斯特\n时域阶跃、非线性饱和、鲁棒\n(5.28 / 5.32)"),
        ("m5", "5 离散化与实现\n采样保持、差分方程\n(5.30)", "end"),
    ])
    edges = [
        ("m1", "m2"),
        ("m2", "m3"),
        ("m3", "m4"),
        ("m4", "m5"),
        ("m4", "m3", "裕度不足 -> 重选补偿", {"constraint": "false", "style": "dashed", "color": ORANGE}),
    ]
    source = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "label": "综合设计流程：模型 -> 指标 -> 补偿 -> 校验 -> 实现",
            "labelloc": "t", "fontsize": 14, "fontname": "WenQuanYi Zen Hei",
        },
    )
    return save_dot(source, "5.33", "control-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _buck_loop(output_dir),
        _servo_cascade(output_dir),
        _buck_gvd_bode(output_dir),
        _comp_type3(output_dir),
        _type3_placement(output_dir),
        _servo_bandwidth(output_dir),
        _ldo_stability(output_dir),
        _buck_load_step(output_dir),
        _control_flow(output_dir),
    ]
