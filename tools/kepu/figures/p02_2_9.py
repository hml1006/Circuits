"""2.9 功率放大：乙类交越失真与甲乙类偏置。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.9"]


def _transfer(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_t, ax_w) = plt.subplots(1, 2, figsize=(10.6, 3.9))

    vbe = 0.6
    vi = np.linspace(-1.6, 1.6, 800)
    vo_b = np.where(np.abs(vi) <= vbe, 0.0, vi - np.sign(vi) * vbe)

    ax_t.axvspan(-vbe, vbe, color=SECONDARY, alpha=0.10)
    ax_t.plot(vi, vi, color=PRIMARY, label="甲乙类（加偏置）")
    ax_t.plot(vi, vo_b, color=SECONDARY, linestyle="--", label="乙类（无偏置）")
    ax_t.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.annotate(
        "死区 $\\pm0.6$ V\n两管均截止",
        xy=(0, 0),
        xytext=(-1.45, 0.85),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax_t.set_xlim(-1.6, 1.6)
    ax_t.set_ylim(-1.6, 1.6)
    ax_t.set_xlabel("输入电压 $v_i$ (V)")
    ax_t.set_ylabel("输出电压 $v_o$ (V)")
    ax_t.set_title("(a) 传输特性：偏置把死区填平")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="lower right", frameon=False, fontsize=8)

    t_ms = np.linspace(0, 2, 2000)
    vi_w = 1.2 * np.sin(2 * np.pi * t_ms)
    vo_bw = np.where(np.abs(vi_w) <= vbe, 0.0, vi_w - np.sign(vi_w) * vbe)
    ax_w.plot(t_ms, vi_w, color=OKABE_ITO["grey"], linestyle=":", label="输入 $v_i$")
    ax_w.plot(t_ms, vo_bw, color=SECONDARY, label="乙类输出")
    ax_w.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_w.annotate(
        "交越失真\n（缺口）",
        xy=(1.0, 0.0),
        xytext=(0.18, -1.35),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax_w.set_xlim(0, 2)
    ax_w.set_ylim(-1.5, 1.5)
    ax_w.set_xlabel("时间 $t$ (ms)，$f=1$ kHz")
    ax_w.set_ylabel("电压 (V)")
    ax_w.set_title("(b) 乙类输出在过零处丢失一段波形")
    ax_w.grid(True, linestyle="--")
    ax_w.legend(loc="upper right", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.9", "class-b-crossover", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.9）：推挽波形、效率曲线、选管、自举、BTL、SOA、热阻链
# ---------------------------------------------------------------------------

import schemdraw.elements as elm  # noqa: E402

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save  # noqa: E402


def _push_pull_wave(output_dir: Path | None) -> Path:
    """理想乙类 OCL（V_CC=15 V、R_L=8 Ω）：两管各管半周，负载得到完整正弦。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    t = np.linspace(0, 1, 600)  # 以周期 T 为单位
    s = np.sin(2 * np.pi * t)
    vcc, rl = 15.0, 8.0
    im = vcc / rl
    ax1.axvspan(0, 0.5, color=PRIMARY, alpha=0.08, lw=0)
    ax1.axvspan(0.5, 1, color=SECONDARY, alpha=0.08, lw=0)
    ax1.plot(t, vcc * s, color=PRIMARY, lw=1.9, label="输出 $v_o$")
    ax1.axhline(vcc, color=GREY, ls="--", lw=0.9)
    ax1.axhline(-vcc, color=GREY, ls="--", lw=0.9)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.text(0.25, vcc + 2.4, "NPN 导通（正半周）", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(0.75, vcc + 2.4, "PNP 导通（负半周）", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(0.98, vcc - 2.8, "$+V_{CC}$=15 V", ha="right", fontsize=8, color="#555555")
    ax1.text(0.98, -vcc + 1.2, "$-V_{CC}$=-15 V", ha="right", fontsize=8, color="#555555")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-18.5, 21.5)
    ax1.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax1.set_xlabel("时间（以周期 T 为单位）")
    ax1.set_ylabel("输出电压 $v_o$ (V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="none", framealpha=0.9, fontsize=8)
    ax1.set_title("(a) 两管各管半周，输出合成完整正弦", fontsize=10)

    i1 = np.maximum(s, 0) * im
    i2 = np.minimum(s, 0) * im
    ax2.plot(t, i1, color=PRIMARY, lw=1.9, label="上管 $i_{C1}$")
    ax2.plot(t, i2, color=SECONDARY, lw=1.9, label="下管 $i_{C2}$")
    ax2.plot(t, im * s, color=GREEN, lw=1.5, ls="--", label="负载电流 $i_L=i_{C1}+i_{C2}$")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.text(0.40, im * 0.55, "两管轮流导通\n峰值 1.875 A", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-2.4, 2.4)
    ax2.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax2.set_xlabel("时间（以周期 T 为单位）")
    ax2.set_ylabel("电流 (A)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("(b) 每管只在半个周期有电流", fontsize=10)
    return save(fig, "2.9", "push-pull-wave", output_dir)


def _ocl_power_curves(output_dir: Path | None) -> Path:
    """乙类 OCL：以 P_om 归一化的 P_o、P_V、单管 P_C1 随 V_om/V_CC 变化，以及效率。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    x = np.linspace(0, 1, 400)
    po = x**2
    pv = 4 / np.pi * x
    pc = 0.5 * (pv - po)
    xpk = 2 / np.pi
    ax1.plot(x, po, color=PRIMARY, lw=1.9, label="$P_o/P_{om}=x^2$")
    ax1.plot(x, pv, color=ORANGE, lw=1.9, label="$P_V/P_{om}=(4/\\pi)x$")
    ax1.plot(x, pc, color=SECONDARY, lw=1.9, label="单管 $P_{C1}/P_{om}$")
    ax1.axvline(xpk, color=GREY, ls=":", lw=1.0)
    ax1.plot([xpk], [2 / np.pi**2], "o", color=SECONDARY, ms=6)
    ax1.annotate("管耗峰值：$x=2/\\pi\\approx0.637$\n$P_{C1}\\approx0.2P_{om}$",
                 xy=(xpk, 2 / np.pi**2), xytext=(0.66, 0.26), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([1.0], [1.0], "o", color=PRIMARY, ms=5)
    ax1.annotate("满幅 $x=1$：\n$P_o=P_{om}$，$P_V=1.273P_{om}$", xy=(1.0, 1.0), xytext=(0.56, 1.31),
                 fontsize=8.5, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.45)
    ax1.set_xlabel("输出幅度 $x=V_{om}/V_{CC}$")
    ax1.set_ylabel("功率（以 $P_{om}$ 归一化）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("(a) 输出、电源与单管管耗", fontsize=10)

    eta = np.pi / 4 * x * 100
    ax2.plot(x, eta, color=PRIMARY, lw=1.9)
    ax2.axhline(np.pi / 4 * 100, color=GREY, ls="--", lw=1.0)
    ax2.plot([1.0], [np.pi / 4 * 100], "o", color=PRIMARY, ms=6)
    ax2.annotate("满幅才到 $\\pi/4\\approx78.5\\%$", xy=(1.0, np.pi / 4 * 100), xytext=(0.28, 84),
                 fontsize=9, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.plot([0.5], [np.pi / 8 * 100], "o", color=SECONDARY, ms=6)
    ax2.annotate("半幅 $x=0.5$：只有 39.3%", xy=(0.5, np.pi / 8 * 100), xytext=(0.12, 26),
                 fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 100)
    ax2.set_xlabel("输出幅度 $x=V_{om}/V_{CC}$")
    ax2.set_ylabel("效率 $\\eta$ (%)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 效率随幅度线性上升", fontsize=10)
    return save(fig, "2.9", "ocl-power-curves", output_dir)


def _ocl_example_select(output_dir: Path | None) -> Path:
    """算一遍 15 V / 8 Ω：三项选管条件（计算最低要求 vs 工程推荐值）。"""
    fig, axes = panel_grid(3, width=3.2, height=2.9)
    cases = [
        ("集电极电流 (A)\n需求 $I_{CM}=V_{CC}/R_L$", 1.875, 3.0, "1.875 A", "3 A", "推荐 ×1.6"),
        ("反向击穿电压 (V)\n需求 $2V_{CC}$", 30.0, 50.0, "30 V", "50 V", "推荐 ×1.7"),
        ("允许耗散功率 (W)\n需求 $P_{C1(max)}$", 2.85, 14.06, "2.85 W", "14.06 W", "推荐 ×4.9"),
    ]
    for ax, (title, need, rec, need_txt, rec_txt, margin) in zip(axes, cases):
        ax.barh([1, 0], [need, rec], color=[SKY, ORANGE], height=0.55)
        ax.set_yticks([1, 0])
        ax.set_yticklabels(["计算需求", "推荐选管"], fontsize=8.5)
        ax.set_xlim(0, rec * 1.32)
        ax.text(need + rec * 0.02, 1, need_txt, va="center", fontsize=8.5, color="#333333")
        ax.text(rec + rec * 0.02, 0, rec_txt, va="center", fontsize=8.5, color="#333333")
        ax.text(rec * 0.62, 0, margin, va="center", ha="center", fontsize=8.5, color="white")
        ax.set_title(title, fontsize=9)
        ax.grid(True, axis="x", ls="--")
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", labelsize=8)
    return save(fig, "2.9", "ocl-example-select", output_dir)


def _bootstrap_circuit(d):
    """自举 OTL 上半周等效：R_B 从 V_CC 到偏置点 B，C_B 从 B 接到输出节点。"""
    d += elm.Line().at((0.4, 3.4)).to((3.6, 3.4))
    d += elm.Label().at((0.7, 3.72)).label("$+V_{CC}$")
    d += elm.Resistor().at((0.9, 3.4)).down().to((0.9, 2.4)).label("$R_B$", loc="left")
    d += elm.Dot().at((0.9, 2.4))
    d += elm.Label().at((1.15, 2.14)).label("B", fontsize=9)
    d += elm.Line().at((0.9, 2.4)).right().to((2.0, 2.4))
    q = d.add(elm.BjtNpn(circle=True).at((2.0, 2.4)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.75, 3.4))
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.75, 1.3))
    d += elm.Dot().at((2.75, 1.3))
    d += elm.Label().at((2.85, 1.02)).label("$v_o$")
    d += elm.Capacitor().at((0.9, 2.4)).down().to((0.9, 1.3)).label("$C_B$", loc="left")
    d += elm.Line().at((0.9, 1.3)).right().to((2.75, 1.3))
    d += elm.Line().at((2.75, 1.3)).right().to((3.4, 1.3))
    d += elm.Resistor().at((3.4, 1.3)).down().to((3.4, 0.4)).label("$R_L$", loc="right")
    d += elm.Ground().at((3.4, 0.4))
    d += elm.Label().at((1.35, 2.72)).label("Q1", fontsize=9)


def _bootstrap_wave(output_dir: Path | None) -> Path:
    """自举 OTL：V_CC=12 V，静态输出 6 V；无自举正半周削顶在 11 V，有自举摆到 12 V，偏置点升到 12.7 V。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 3.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.35])
    ax_c = fig.add_subplot(gs[:, 0])
    ax_w = fig.add_subplot(gs[0, 1])
    ax_b = fig.add_subplot(gs[1, 1])

    circuit(ax_c, _bootstrap_circuit)
    ax_c.set_title("(a) 自举电路：$C_B$ 跨在 B 与输出之间", fontsize=10)

    vcc, vq, vbe = 12.0, 6.0, 0.7
    t = np.linspace(0, 1, 800)
    s = np.sin(2 * np.pi * t)
    vo_ideal = vq + vq * s
    vo_clip = np.minimum(vo_ideal, 11.0)
    ax_w.plot(t, vo_clip, color=ORANGE, lw=1.8, ls="--", label="无自举：正半周削顶")
    ax_w.plot(t, vo_ideal, color=PRIMARY, lw=2.0, label="有自举：满摆幅")
    ax_w.axhline(vcc, color=GREY, ls=":", lw=1.0)
    ax_w.axhline(vq, color=GREY, ls=":", lw=0.9)
    ax_w.text(0.99, vcc + 0.3, "$V_{CC}$=12 V", ha="right", fontsize=8, color="#555555")
    ax_w.text(0.99, vq + 0.35, "$V_{CC}/2$=6 V", ha="right", fontsize=8, color="#555555")
    ax_w.annotate("削顶（差约 1 V）", xy=(0.25, 11.0), xytext=(0.30, 12.9), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_w.set_xlim(0, 1)
    ax_w.set_ylim(0, 15.8)
    ax_w.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax_w.set_ylabel("$v_o$ (V)")
    ax_w.grid(True, ls="--")
    ax_w.legend(loc="lower left", frameon=False, fontsize=8)
    ax_w.set_title("(b) 输出波形：自举把正半周撑满", fontsize=10)

    vb_ideal = vq + vbe + vq * s
    vb_clip = np.minimum(vb_ideal, vcc)
    ax_b.plot(t, vb_clip, color=ORANGE, lw=1.8, ls="--", label="无自举：B 点被电源轨钳住")
    ax_b.plot(t, vb_ideal, color=PRIMARY, lw=2.0, label="有自举：B 点高于 $V_{CC}$")
    ax_b.axhline(vcc, color=GREY, ls=":", lw=1.0)
    ax_b.fill_between(t, vcc, vb_ideal, where=vb_ideal > vcc, color=PRIMARY, alpha=0.15, lw=0)
    ax_b.text(0.22, 13.5, "泵升区", ha="center", fontsize=8.5, color=PRIMARY)
    ax_b.text(0.99, vcc - 0.6, "$V_{CC}$=12 V", ha="right", fontsize=8, color="#555555")
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 15.8)
    ax_b.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax_b.set_xlabel("时间（以周期 T 为单位）")
    ax_b.set_ylabel("$v_B$ (V)")
    ax_b.grid(True, ls="--")
    ax_b.legend(loc="lower left", frameon=False, fontsize=8)
    ax_b.set_title("(c) 偏置点电位被电容泵到 $V_{CC}$ 以上", fontsize=10)
    return save(fig, "2.9", "bootstrap-wave", output_dir)


def _btl_wave(output_dir: Path | None) -> Path:
    """BTL：两个输出端反相摆动，负载两端电压为单端两倍，功率为四倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    t = np.linspace(0, 1, 500)
    s = np.sin(2 * np.pi * t)
    ax1.plot(t, s, color=PRIMARY, lw=1.8, label="$v_A$（功放 1 输出）")
    ax1.plot(t, -s, color=SECONDARY, lw=1.8, ls="--", label="$v_B$（功放 2 输出，反相）")
    ax1.plot(t, 2 * s, color=GREEN, lw=2.2, label="$v_L=v_A-v_B$（负载两端）")
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axhline(1, color=GREY, ls=":", lw=0.8)
    ax1.axhline(-1, color=GREY, ls=":", lw=0.8)
    ax1.annotate("单端峰值 1", xy=(0.25, 1.0), xytext=(0.02, 0.55), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("负载峰值 2（翻倍）", xy=(0.25, 2.0), xytext=(0.40, 2.35), fontsize=8.5, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-2.6, 2.8)
    ax1.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax1.set_xlabel("时间（以周期 T 为单位）")
    ax1.set_ylabel("电压（归一化）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("(a) 两端反相摆动，负载电压翻倍", fontsize=10)

    ax2.bar([0, 1], [1, 4], color=[SKY, ORANGE], width=0.55)
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["单端输出", "桥式 BTL"], fontsize=9)
    ax2.text(0, 1.15, "1×", ha="center", fontsize=10, color="#333333")
    ax2.text(1, 4.15, "4×", ha="center", fontsize=10, color="#333333")
    ax2.annotate("峰值电压 ×2\n功率按平方 ×4", xy=(1, 4.0), xytext=(0.12, 2.9), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_ylim(0, 5.2)
    ax2.set_ylabel("相对输出功率（单端 = 1）")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_axisbelow(True)
    ax2.set_title("(b) 同样单端摆幅下功率是四倍", fontsize=10)
    return save(fig, "2.9", "btl-wave", output_dir)


def _soa_trajectory(output_dir: Path | None) -> Path:
    """SOA：I_C(max)=3 A、V_(BR)CEO=50 V、P_C(max)=14 W，二次击穿自 18 V 起收紧；叠画 15 V/8 Ω OCL 负载线。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    v = np.logspace(np.log10(0.4), np.log10(50.0), 600)
    i_dc = np.where(v <= 14.0 / 3.0, 3.0,
                    np.where(v <= 18.0, 14.0 / v, (14.0 / 18.0) * (v / 18.0) ** -3.0))
    i_pulse = np.where(v <= 20.0, 3.0, 60.0 / v)
    ax.fill_between(v, 0.02, i_dc, color=PRIMARY, alpha=0.13, lw=0)
    ax.loglog(v, i_dc, color=PRIMARY, lw=2.3, label="直流边界（$P_C$=14 W）")
    ax.loglog(v, i_pulse, color=ORANGE, lw=1.6, ls="--", label="脉冲边界（60 W）")
    ax.axhline(3.0, color=PRIMARY, lw=1.2, ls=":")
    ax.axvline(50.0, color=SECONDARY, lw=1.6)
    ax.text(52.0, 6.0, "$V_{(BR)CEO}$\n=50 V", fontsize=8.5, color=SECONDARY)
    ax.text(0.45, 3.6, "$I_{C(max)}$=3 A", fontsize=8.5, color=PRIMARY)
    ax.annotate("$P_{C(max)}$=14 W", xy=(9.5, 14.0 / 9.5), xytext=(7.2, 2.1),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("二次击穿：高压下允许电流骤降", xy=(30.0, (14.0 / 18.0) * (30.0 / 18.0) ** -3.0),
                xytext=(1.2, 0.06), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.axvline(30.0, color=GREY, ls=":", lw=1.0)
    ax.text(31.0, 0.34, "$2V_{CC}$=30 V\n（选管下限）", fontsize=8, color="#555555")
    vt = np.logspace(np.log10(0.5), np.log10(15.0), 200)
    it = (15.0 - vt) / 8.0
    ax.loglog(vt, it, color=GREEN, lw=2.0, label="OCL 负载线（15 V / 8 Ω）")
    vpk, ipk = 7.5, 0.9375
    ax.plot([vpk], [ipk], "o", color=GREEN, ms=6)
    ax.annotate("瞬时功耗最大 7.0 W\n（平均值最大 2.85 W）", xy=(vpk, ipk), xytext=(0.55, 0.85),
                fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(0.4, 120)
    ax.set_ylim(0.02, 30)
    ax.set_xticks([0.5, 1, 10, 30, 50, 100], ["0.5", "1", "10", "30", "50", "100"])
    ax.set_yticks([0.03, 0.1, 0.3, 1, 3, 10], ["0.03", "0.1", "0.3", "1", "3", "10"])
    ax.set_xlabel("$v_{CE}$ (V，对数)")
    ax.set_ylabel("$i_C$ (A，对数)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("安全工作区：电流、电压、功耗、二次击穿四道边界", fontsize=10)
    return save(fig, "2.9", "soa-trajectory", output_dir)


def _thermal_chain_circuit(d):
    """热路等效电路：结 T_j -> 壳 T_c -> 散热器 T_s -> 环境 T_a，串联三段热阻。"""
    d += elm.Line().at((0.4, 2.4)).to((0.9, 2.4))
    d += elm.Resistor().at((0.9, 2.4)).right().to((2.1, 2.4)).label("$R_{\\theta jc}$", loc="top")
    d += elm.Line().at((2.1, 2.4)).right().to((2.5, 2.4))
    d += elm.Resistor().at((2.5, 2.4)).right().to((3.7, 2.4)).label("$R_{\\theta cs}$", loc="top")
    d += elm.Line().at((3.7, 2.4)).right().to((4.1, 2.4))
    d += elm.Resistor().at((4.1, 2.4)).right().to((5.3, 2.4)).label("$R_{\\theta sa}$", loc="top")
    d += elm.Line().at((5.3, 2.4)).right().to((5.9, 2.4))
    for x, lab in ((0.4, "$T_j$\n结"), (2.3, "$T_c$\n壳"), (3.9, "$T_s$\n散热器"), (5.9, "$T_a$\n环境")):
        d += elm.Dot().at((x, 2.4))
        d += elm.Label().at((x, 2.9)).label(lab, fontsize=9)
    d += elm.Line().at((0.4, 2.4)).down().to((0.4, 0.9))
    d += elm.Line().at((5.9, 2.4)).down().to((5.9, 0.9))
    d += elm.Line().at((0.4, 0.9)).right().to((5.9, 0.9))
    d += elm.SourceI().at((5.9, 0.9)).left().to((4.2, 0.9)).label("$P_D$", loc="bottom")
    d += elm.Line().at((4.2, 0.9)).left().to((0.4, 0.9))


def _thermal_chain(output_dir: Path | None) -> Path:
    """热阻链：P_D=14 W、T_a=40 °C、R_θsa=5、R_θcs=0.5、R_θjc=1.5 °C/W（典型取值），结温 138 °C。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 3.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0])
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    circuit(ax1, _thermal_chain_circuit)
    ax1.set_title("(a) 热路等效电路：温度当电压、功率当电流、热阻当电阻", fontsize=10)

    ta, pd_ = 40.0, 14.0
    r_sa, r_cs, r_jc = 5.0, 0.5, 1.5
    t_s = ta + pd_ * r_sa
    t_c = t_s + pd_ * r_cs
    t_j = t_c + pd_ * r_jc
    xs = [0, 1, 2, 3]
    ys = [ta, t_s, t_c, t_j]
    labels = ["$T_a$\n环境", "$T_s$\n散热器", "$T_c$\n管壳", "$T_j$\n管芯"]
    ax2.plot(xs, ys, "-o", color=PRIMARY, lw=1.9, ms=6)
    for x, y in zip(xs, ys):
        dy = -16 if x == 3 else 8
        ax2.text(x, y + dy, "%.0f °C" % y, ha="center", va="top" if x == 3 else "bottom",
                 fontsize=8.5, color=PRIMARY)
    for i, d in enumerate((70, 7, 21)):
        ax2.annotate("+%d °C" % d, xy=((xs[i] + xs[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2),
                     xytext=(0, -16), textcoords="offset points", ha="center", fontsize=8, color=SECONDARY)
    ax2.axhline(150, color=GREY, ls="--", lw=1.1)
    ax2.text(0.05, 153, "结温上限 150 °C", fontsize=8, color="#555555")
    ax2.set_xticks(xs)
    ax2.set_xticklabels(labels, fontsize=8.5)
    ax2.set_ylim(0, 170)
    ax2.set_ylabel("温度 (°C)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 算例：$P_D$=14 W 时的温度阶梯", fontsize=10)
    return save(fig, "2.9", "thermal-chain", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _transfer(output_dir),
        _push_pull_wave(output_dir),
        _ocl_power_curves(output_dir),
        _ocl_example_select(output_dir),
        _bootstrap_wave(output_dir),
        _btl_wave(output_dir),
        _soa_trajectory(output_dir),
        _thermal_chain(output_dir),
    ]
