"""5.14 模拟调制：AM/FM 波形与频谱。"""

from pathlib import Path

import numpy as np

from common import OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.14"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 7.6))

    fc, fm = 20.0, 1.0
    t = np.linspace(0, 1, 4000)
    mod = np.sin(2 * np.pi * fm * t)

    # (a) AM 波形
    ma = 0.6
    am = (1 + ma * mod) * np.cos(2 * np.pi * fc * t)
    axes[0, 0].plot(t, am, color=PRIMARY, lw=0.9, label="$s_{AM}(t)$")
    axes[0, 0].plot(t, 1 + ma * mod, "--", color=SECONDARY, lw=1.4, label="包络")
    axes[0, 0].plot(t, -(1 + ma * mod), "--", color=SECONDARY, lw=1.4)
    axes[0, 0].set_xlim(0, 0.5)
    axes[0, 0].set_ylim(-1.85, 1.85)
    axes[0, 0].set_xlabel("时间 (s)")
    axes[0, 0].set_ylabel("幅度 (V)")
    axes[0, 0].set_title("AM（$m_a=0.6$）：包络随基带变化")
    axes[0, 0].grid(True, linestyle="--")
    axes[0, 0].legend(loc="upper right", frameon=False, fontsize=8.5)

    # (b) AM 频谱
    freqs = [fc - fm, fc, fc + fm]
    amps = [ma / 2, 1.0, ma / 2]
    labels = ["下边带", "载波", "上边带"]
    markerline, stemlines, _ = axes[0, 1].stem(freqs, amps, basefmt=" ")
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    stemlines.set_linewidth(1.8)
    for f0, a, lab in zip(freqs, amps, labels):
        axes[0, 1].text(f0, a + 0.05, lab, ha="center", fontsize=8.5, color=PRIMARY)
    axes[0, 1].annotate("", xy=(fc - fm, 0.72), xytext=(fc + fm, 0.72),
                        arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    axes[0, 1].text(fc, 0.78, "$B_{AM}=2f_m$", ha="center",
                    fontsize=9, color=SECONDARY)
    axes[0, 1].set_xlim(fc - 4, fc + 4)
    axes[0, 1].set_ylim(0, 1.2)
    axes[0, 1].set_xlabel("频率 (Hz)")
    axes[0, 1].set_ylabel("幅度")
    axes[0, 1].set_title("AM 频谱：载波 + 上下边带")
    axes[0, 1].grid(True, linestyle="--")

    # (c) FM 波形
    df = 5.0
    phase = 2 * np.pi * fc * t + df * (1 - np.cos(2 * np.pi * fm * t))
    fm_wave = np.cos(phase)
    axes[1, 0].plot(t, fm_wave, color=PRIMARY, lw=0.9)
    axes[1, 0].plot(t, mod, ":", color=SECONDARY, lw=1.3, label="基带 $f(t)$")
    axes[1, 0].set_xlim(0, 0.5)
    axes[1, 0].set_ylim(-1.35, 1.35)
    axes[1, 0].set_xlabel("时间 (s)")
    axes[1, 0].set_ylabel("幅度 (V)")
    axes[1, 0].set_title("FM（$\\Delta f=5$ Hz, $m_f=5$）：幅度恒定、疏密变化")
    axes[1, 0].grid(True, linestyle="--")
    axes[1, 0].legend(loc="upper right", frameon=False, fontsize=8.5)

    # (d) FM 频谱（数值 FFT）
    fs = 2000.0
    tt = np.arange(0, 2, 1 / fs)
    ph = 2 * np.pi * fc * tt + df * (1 - np.cos(2 * np.pi * fm * tt))
    s = np.cos(ph)
    spec = np.abs(np.fft.fft(s)) / len(tt) * 2
    f_axis = np.fft.fftfreq(len(tt), 1 / fs)
    mask = (f_axis >= 0) & (f_axis <= 40)
    axes[1, 1].plot(f_axis[mask], spec[mask], color=PRIMARY, lw=1.4)
    axes[1, 1].set_xlim(0, 40)
    axes[1, 1].set_ylim(0, 1.05)
    axes[1, 1].set_xlabel("频率 (Hz)")
    axes[1, 1].set_ylabel("幅度")
    axes[1, 1].set_title("FM 频谱：边带展宽到约 $2(\\Delta f+f_m)=12$ Hz")
    axes[1, 1].grid(True, linestyle="--")
    axes[1, 1].annotate("卡森带宽 12 Hz", xy=(32, 0.12), xytext=(24, 0.55),
                        fontsize=9, color=OKABE_ITO["grey"],
                        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=1.0))

    fig.tight_layout()
    return [
        save_svg(fig, "5.14", "am-fm", output_dir),
        _am_mod_index(output_dir),
        _am_envelope_detector(output_dir),
        _am_power_example(output_dir),
        _dsb_sc(output_dir),
        _ssb_vsb_spectra(output_dir),
        _fm_pm_swap(output_dir),
        _fm_threshold(output_dir),
        _mod_snr_bandwidth(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.14）：调幅指数、包络检波、功率算例、DSB/SSB/VSB、
# FM/PM 互换、门限效应、抗噪对比
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save


def _am_mod_index(output_dir: Path | None) -> Path:
    """四种调幅指数的 AM 波形：m_a=0.3/0.7/1.0 可用包络检波，m_a=1.5 过调幅包络反相。"""
    fig, axes = panel_grid(4, ncols=2, width=3.8, height=2.3)
    fc, fm = 20.0, 1.0
    t = np.linspace(0, 1.2, 6000)
    mod = np.sin(2 * np.pi * fm * t)
    cases = [
        (0.3, "$m_a=0.3$：欠调幅，留裕量", GREEN),
        (0.7, "$m_a=0.7$：包络 = 信息形状", PRIMARY),
        (1.0, "$m_a=1.0$：临界，包络刚触零", ORANGE),
        (1.5, "$m_a=1.5$：过调幅，包络反相", SECONDARY),
    ]
    for ax, (ma, title, c) in zip(axes, cases):
        env = 1 + ma * mod
        ax.plot(t, env * np.cos(2 * np.pi * fc * t), color=c, lw=0.55)
        ax.plot(t, env, "--", color=GREY, lw=1.0)
        ax.plot(t, -env, "--", color=GREY, lw=1.0)
        ax.axhline(0, color=GREY, lw=0.6)
        if ma > 1:
            ax.fill_between(t, 0, env, where=env < 0, color=SECONDARY, alpha=0.25, lw=0)
            ax.annotate("包络越过零线：\n相位翻转 180 度", xy=(0.75, -0.25), xytext=(0.04, -2.5),
                        fontsize=8, color=SECONDARY,
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
        if ma == 0.7:
            ax.annotate("$A_{max}$", xy=(0.25, 1.7), xytext=(0.02, 2.2), fontsize=8.5, color=PRIMARY,
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
            ax.annotate("$A_{min}$", xy=(0.75, 0.3), xytext=(0.86, 1.1), fontsize=8.5, color=PRIMARY,
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
        ax.set_xlim(0, 1.2)
        ax.set_ylim(-2.75, 2.75)
        ax.set_xlabel("时间 (s)", fontsize=8.5)
        ax.set_ylabel("幅度 (V)", fontsize=8.5)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--", lw=0.5)
    fig.suptitle("调幅指数 $m_a$ 决定包络深浅：$m_a\\leq1$ 才能包络检波，$m_a>1$ 包络反相失真", fontsize=11)
    return save(fig, "5.14", "am-mod-index", output_dir)


def _am_envelope_detector(output_dir: Path | None) -> Path:
    """二极管包络检波：电路 + 输入输出波形，标时间常数条件 1/f_c << RC << 1/f_m。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=8.8, height=3.4, width_ratios=[1.0, 1.35])

    def det(d):
        d += elm.SourceSin().at((0, 0)).up().length(2.2).label("$u_{AM}$", loc="bottom")
        d += elm.Line().right().length(0.4)
        d += elm.Diode().right().label("$D$", loc="top")
        d += elm.Line().right().length(0.3)
        d += elm.Dot()
        p1 = d.here
        d += elm.Line().right().length(0.9)
        d += elm.Dot()
        p2 = d.here
        d += elm.Line().right().length(0.4)
        d += elm.Label().at(d.here).label("$u_o$", fontsize=11)
        d += elm.Line().at(p1).down().length(0.3)
        d += elm.Capacitor().down().length(1.3).label("$C$", loc="bottom")
        d += elm.Line().down().length(0.6)
        d += elm.Line().at(p2).down().length(0.3)
        d += elm.Resistor().down().length(1.3).label("$R$", loc="bottom")
        d += elm.Line().down().length(0.6)
        d += elm.Line().at(d.here).left().tox(0)

    circuit(ax1, det)
    ax1.set_title("二极管包络检波：$D$ 单向导通，$RC$ 取峰", fontsize=10)

    fc, fm, rc = 30.0, 1.0, 0.2
    t = np.linspace(0, 2, 12000)
    env = 1 + 0.5 * np.sin(2 * np.pi * fm * t)
    s_in = env * np.cos(2 * np.pi * fc * t)
    dt = t[1] - t[0]
    v = np.zeros_like(t)
    for k in range(1, len(t)):
        v[k] = max(s_in[k], v[k - 1] * np.exp(-dt / rc))
    ax2.plot(t, s_in, color=GREY, lw=0.55, label="输入 $u_{AM}$")
    ax2.plot(t, env, ":", color=PRIMARY, lw=1.3, label="理想包络")
    ax2.plot(t, v, color=SECONDARY, lw=1.7, label="输出 $u_o$")
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-1.75, 2.15)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8, ncol=3)
    ax2.set_title("$1/f_c\\ll RC\\ll 1/f_m$：跟得上包络，又放得掉载波", fontsize=9.5)
    ax2.text(0.03, -1.6, "$f_c$=30 Hz，$f_m$=1 Hz，$RC$=0.2 s：$1/f_c$=0.033 s $\\ll$ $RC$ $\\ll$ $1/f_m$=1 s",
             fontsize=8.5, color="#333333")
    return save(fig, "5.14", "am-envelope-detector", output_dir)


def _am_power_example(output_dir: Path | None) -> Path:
    """算一遍：P_c=1 kW、m_a=0.6 -> 边带 180 W、总 1180 W、效率 15.3%。"""
    fig, (ax1, ax2) = panel_grid(2, width=8.8, height=3.3, width_ratios=[1.0, 1.3])
    pc = 1000.0
    ma = 0.6
    ps = pc * ma**2 / 2  # 180 W

    ax1.bar([0], [pc], width=0.5, color=PRIMARY, label="载波 $P_c$ = 1000 W")
    ax1.bar([0], [ps / 2], bottom=[pc], width=0.5, color=ORANGE, label="上边带 90 W")
    ax1.bar([0], [ps / 2], bottom=[pc + ps / 2], width=0.5, color=SECONDARY, label="下边带 90 W")
    ax1.text(0, pc / 2, "载波\n1000 W", ha="center", va="center", color="white", fontsize=9.5)
    ax1.annotate("", xy=(0.31, pc + ps), xytext=(0.31, pc),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax1.text(0.37, pc + ps / 2, "边带 180 W\n效率 15.3%", ha="left", va="center", fontsize=9, color=SECONDARY)
    ax1.set_xlim(-0.55, 1.45)
    ax1.set_ylim(0, 1350)
    ax1.set_xticks([])
    ax1.set_ylabel("功率 (W)")
    ax1.set_title("$P_c$=1 kW、$m_a$=0.6：总功率 1180 W", fontsize=10)
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.grid(True, axis="y", ls="--")

    m = np.linspace(0, 1.5, 301)
    eta = (m**2 / 2) / (1 + m**2 / 2) * 100
    k1 = np.searchsorted(m, 1.0)
    ax2.plot(m[:k1 + 1], eta[:k1 + 1], color=PRIMARY, lw=1.8)
    ax2.plot(m[k1:], eta[k1:], "--", color=GREY, lw=1.4)
    ax2.axvspan(1.0, 1.5, color=SECONDARY, alpha=0.08, lw=0)
    ax2.text(1.25, 22, "过调幅区\n(不可用)", ha="center", fontsize=8.5, color=SECONDARY)
    for x, c, txt, off in ((0.3, GREEN, "典型 0.3：4.3%", (-6, 20)),
                           (0.6, SECONDARY, "本题 0.6：15.3%", (-42, 24)),
                           (1.0, ORANGE, "极限 1.0：33.3%", (-46, 12))):
        yv = (x**2 / 2) / (1 + x**2 / 2) * 100
        ax2.plot([x], [yv], "o", color=c, ms=6)
        ax2.annotate(txt, xy=(x, yv), xytext=off, textcoords="offset points", fontsize=8.5, color=c,
                     arrowprops=dict(arrowstyle="->", color=c, lw=0.8))
    ax2.set_xlim(0, 1.5)
    ax2.set_ylim(0, 42)
    ax2.set_xlabel("调幅指数 $m_a$")
    ax2.set_ylabel("功率效率 (%)")
    ax2.set_title("效率 $\\eta=m_a^2/(2+m_a^2)$：上限 1/3", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.14", "am-power-example", output_dir)


def _dsb_sc(output_dir: Path | None) -> Path:
    """DSB-SC：包络过零相位翻转、无载波频谱、相干解调搬回基带。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 5.8))
    gs = fig.add_gridspec(2, 2)
    axw = fig.add_subplot(gs[0, :])
    axs = fig.add_subplot(gs[1, 0])
    axd = fig.add_subplot(gs[1, 1])

    fc, fm = 20.0, 1.0
    t = np.linspace(0, 2, 8000)
    f = np.sin(2 * np.pi * fm * t)
    s = f * np.cos(2 * np.pi * fc * t)
    axw.plot(t, s, color=PRIMARY, lw=0.55, label="$s_{DSB}(t)=f(t)\\cos\\omega_c t$")
    axw.plot(t, f, ":", color=GREY, lw=1.2, label="$\\pm f(t)$（包络）")
    axw.plot(t, -f, ":", color=GREY, lw=1.2)
    for tz in (0.5, 1.0, 1.5):
        axw.axvline(tz, color=ORANGE, ls="--", lw=0.9)
    axw.annotate("包络过零：\n载波相位翻转 180 度", xy=(0.5, -0.05), xytext=(0.03, -1.95),
                 fontsize=9, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    axw.set_xlim(0, 2)
    axw.set_ylim(-2.0, 1.42)
    axw.set_xlabel("时间 (s)")
    axw.set_ylabel("幅度 (V)")
    axw.set_title("DSB-SC 波形：没有直流底座，包络按 $|f(t)|$ 过零，过零处反相", fontsize=10)
    axw.grid(True, ls="--")
    axw.legend(loc="upper right", frameon=False, fontsize=8.5, ncol=2)

    markerline, stemlines, _ = axs.stem([fc - fm, fc + fm], [0.5, 0.5], basefmt=" ")
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    stemlines.set_linewidth(1.8)
    axs.plot([fc, fc], [0, 0.5], ls="--", color=GREY, lw=1.2)
    axs.plot([fc], [0.5], "_", color=GREY, ms=10, mew=1.8)
    axs.text(fc, 0.62, "载波位置 = 0\n(AM 才有)", ha="center", fontsize=8, color=GREY)
    axs.text(fc - fm - 0.15, 0.30, "下边带\n0.5", ha="right", fontsize=8.5, color=PRIMARY)
    axs.text(fc + fm + 0.15, 0.30, "上边带\n0.5", ha="left", fontsize=8.5, color=PRIMARY)
    axs.annotate("", xy=(fc - fm, 0.82), xytext=(fc + fm, 0.82),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    axs.text(fc, 0.87, "$B=2f_m$", ha="center", fontsize=9, color=SECONDARY)
    axs.set_xlim(fc - 4, fc + 4)
    axs.set_ylim(0, 1.05)
    axs.set_xlabel("频率 (Hz)")
    axs.set_ylabel("幅度")
    axs.set_title("DSB 频谱：无载波冲激，只剩上下边带", fontsize=10)
    axs.grid(True, ls="--")

    markerline, stemlines, _ = axd.stem([fm, 2 * fc - fm, 2 * fc + fm], [0.5, 0.25, 0.25], basefmt=" ")
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    stemlines.set_linewidth(1.8)
    axd.axvspan(0, 1.6 * fm, color=GREEN, alpha=0.13, lw=0)
    axd.text(0.2 * fm, 0.62, "低通保留\n$f(t)/2$", ha="left", fontsize=8.5, color=GREEN)
    axd.text(2 * fc - 4, 0.46, "搬到 $2f_c$ 附近\n低通滤掉", ha="center", fontsize=8.5, color=GREY)
    axd.text(21, 0.82, "$s_{DSB}\\cos\\omega_c t=\\frac{1}{2}f(t)+\\frac{1}{2}f(t)\\cos2\\omega_c t$",
             ha="center", fontsize=8.5, color="#333333")
    axd.set_xlim(0, 2 * fc + 3)
    axd.set_ylim(0, 0.96)
    axd.set_xticks([fm, 2 * fc])
    axd.set_xticklabels(["$f_m$", "$2f_c$"], fontsize=8)
    axd.set_xlabel("频率 (Hz)")
    axd.set_ylabel("幅度")
    axd.set_title("相干解调：乘 $\\cos\\omega_c t$ 后回到基带 + $2f_c$", fontsize=10)
    axd.grid(True, ls="--")
    return save(fig, "5.14", "dsb-sc", output_dir)


def _ssb_vsb_spectra(output_dir: Path | None) -> Path:
    """AM/DSB-SC/SSB/VSB 四种频谱对比：载波有无、边带取舍与带宽。"""
    from matplotlib.patches import Polygon

    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.35)

    def usb(ax):
        ax.add_patch(Polygon([(0, 0), (0, 0.9), (1.0, 0.62), (1.0, 0)], closed=True,
                             facecolor=PRIMARY, alpha=0.35, edgecolor=PRIMARY, lw=1.1))

    def lsb(ax, x0=-1.0, top1=0.62):
        ax.add_patch(Polygon([(0, 0), (0, 0.9), (x0, top1), (x0, 0)], closed=True,
                             facecolor=ORANGE, alpha=0.35, edgecolor=ORANGE, lw=1.1))

    def band(ax, x0, x1, label):
        ax.annotate("", xy=(x0, 1.18), xytext=(x1, 1.18),
                    arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
        ax.text((x0 + x1) / 2, 1.22, label, ha="center", fontsize=8.5, color=GREEN)

    ax = axes[0]
    lsb(ax)
    usb(ax)
    ax.plot([0, 0], [0, 1.0], color=SECONDARY, lw=1.6)
    ax.plot([0], [1.0], "^", color=SECONDARY, ms=6)
    ax.text(0.08, 0.96, "载波", fontsize=7.5, color=SECONDARY)
    band(ax, -1, 1, "$2f_m$")
    ax.set_title("AM：载波 + 双边带", fontsize=9.5)

    ax = axes[1]
    lsb(ax)
    usb(ax)
    ax.plot([0, 0], [0, 0.42], ls="--", color=GREY, lw=1.0)
    ax.text(0, 0.5, "无载波", ha="center", fontsize=8, color=GREY)
    band(ax, -1, 1, "$2f_m$")
    ax.set_title("DSB-SC：只留双边带", fontsize=9.5)

    ax = axes[2]
    usb(ax)
    ax.plot([-1, -1], [0, 0.42], ls="--", color=GREY, lw=1.0)
    ax.text(-0.62, 0.52, "去掉\n下边带", ha="center", fontsize=7.5, color=GREY)
    band(ax, 0, 1, "$f_m$")
    ax.set_title("SSB：只留一个边带", fontsize=9.5)

    ax = axes[3]
    usb(ax)
    lsb(ax, x0=-0.35, top1=0.35)
    ax.plot([-0.35, -0.35], [0, 0.35], ls=":", color=ORANGE, lw=1.0)
    ax.text(-0.78, 0.72, "残留边带\n互补对称", ha="center", fontsize=7.5, color=ORANGE)
    band(ax, -0.35, 1, "略大于 $f_m$")
    ax.set_title("VSB：一个边带 + 残留", fontsize=9.5)

    for ax in axes:
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline(0, color=GREY, lw=0.6, ls=":")
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(0, 1.42)
        ax.set_xticks([-1, 0, 1])
        ax.set_xticklabels(["$f_c{-}f_m$", "$f_c$", "$f_c{+}f_m$"], fontsize=8)
        ax.set_xlabel("频率", fontsize=8.5)
        ax.set_yticks([])
    axes[0].set_ylabel("幅度谱", fontsize=8.5)
    fig.suptitle("四种调幅的频谱：带宽依次为 $2f_m$、$2f_m$、$f_m$、略大于 $f_m$", fontsize=10.5)
    return save(fig, "5.14", "ssb-vsb-spectra", output_dir)


def _fm_pm_swap(output_dir: Path | None) -> Path:
    """FM/PM 互换框图，以及瞬时频率（导数）与瞬时相位（积分）的对应波形。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch

    fig = plt.figure(figsize=(9.2, 5.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0])
    axb = fig.add_subplot(gs[0, :])
    axf = fig.add_subplot(gs[1, 0])
    axp = fig.add_subplot(gs[1, 1])

    axb.set_xlim(0, 10)
    axb.set_ylim(0, 4.3)
    axb.axis("off")

    def box(x, y, w, h, text):
        axb.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                     boxstyle="round,pad=0.02,rounding_size=0.12",
                                     facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.3))
        axb.text(x, y, text, ha="center", va="center", fontsize=9.5)

    def arr(x0, x1, y):
        axb.annotate("", xy=(x1, y), xytext=(x0, y),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))

    y1 = 3.1
    axb.text(0.25, y1, "$f(t)$", ha="center", va="center", fontsize=11, color=PRIMARY)
    arr(0.5, 1.0, y1)
    box(1.75, y1, 1.4, 0.75, "积分器 $\\int$")
    arr(2.45, 2.95, y1)
    box(3.85, y1, 1.7, 0.75, "调相器 PM")
    arr(4.7, 5.2, y1)
    axb.text(6.1, y1, "$s_{FM}(t)$", ha="center", va="center", fontsize=11, color=PRIMARY)
    axb.text(8.4, y1, "= 调频 FM", ha="center", va="center", fontsize=10.5, color=SECONDARY)
    axb.text(0.1, y1 + 0.62, "先积分再调相：相位里出现 $\\int f\\,d\\tau$，正是 FM",
             fontsize=9, color="#333333")

    y2 = 1.0
    axb.text(0.25, y2, "$f(t)$", ha="center", va="center", fontsize=11, color=PRIMARY)
    arr(0.5, 1.0, y2)
    box(1.75, y2, 1.4, 0.75, "微分器 $d/dt$")
    arr(2.45, 2.95, y2)
    box(3.85, y2, 1.7, 0.75, "调频器 FM")
    arr(4.7, 5.2, y2)
    axb.text(6.1, y2, "$s_{PM}(t)$", ha="center", va="center", fontsize=11, color=PRIMARY)
    axb.text(8.4, y2, "= 调相 PM", ha="center", va="center", fontsize=10.5, color=SECONDARY)
    axb.text(0.1, y2 + 0.62, "先微分再调频：频率里出现 $df/dt$，正是 PM",
             fontsize=9, color="#333333")
    axb.set_title("FM 与 PM 互换：二者只差一个积分/微分", fontsize=10.5)

    t = np.linspace(0, 1, 600)
    fdev = np.sin(2 * np.pi * t)
    phi = (1 - np.cos(2 * np.pi * t)) / (2 * np.pi)
    axf.plot(t, fdev, color=PRIMARY, lw=1.8, label="$\\omega(t)-\\omega_c \\propto f(t)$")
    axf.axhline(0, color=GREY, lw=0.8)
    axf.set_xlim(0, 1)
    axf.set_ylim(-1.35, 1.35)
    axf.set_xlabel("时间 (s)")
    axf.set_ylabel("频偏（归一化）")
    axf.grid(True, ls="--")
    axf.legend(loc="upper right", frameon=False, fontsize=8.5)
    axf.set_title("瞬时频率 $\\omega(t)=d\\varphi/dt$：相位曲线的斜率", fontsize=10)
    axf.annotate("", xy=(0.25, 1.0), xytext=(0.25, -0.1),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    axf.text(0.28, 0.55, "斜率最大", fontsize=8.5, color=ORANGE)
    axf.annotate("", xy=(0.75, -1.0), xytext=(0.75, 0.1),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    axf.text(0.4, -0.62, "斜率最负", fontsize=8.5, color=ORANGE)

    axp.plot(t, phi, color=SECONDARY, lw=1.8, label="$\\varphi(t)-\\varphi_c(t)$")
    axp.fill_between(t, 0, phi, color=SECONDARY, alpha=0.15, lw=0)
    axp.axhline(0, color=GREY, lw=0.8)
    axp.set_xlim(0, 1)
    axp.set_ylim(-0.06, 0.56)
    axp.set_xlabel("时间 (s)")
    axp.set_ylabel("相位偏差 (rad)")
    axp.grid(True, ls="--")
    axp.legend(loc="upper left", frameon=False, fontsize=8.5)
    axp.set_title("瞬时相位 $\\varphi(t)=\\int\\omega\\,d\\tau$：频率曲线下的面积", fontsize=10)
    axp.annotate("面积 = 累积相位", xy=(0.62, 0.26), xytext=(0.5, 0.42), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "5.14", "fm-pm-swap", output_dir)


def _fm_threshold(output_dir: Path | None) -> Path:
    """FM 门限效应：m_f=5 时 G_FM=3m_f^2(m_f+1)=450（约 26.5 dB），输入 SNR 低于约 11 dB 后输出急剧下跌。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    x = np.linspace(0, 25, 600)
    mf = 5.0
    g_db = 10 * np.log10(3 * mf**2 * (mf + 1))  # 26.53 dB
    xt = 11.0
    d = np.maximum(xt - x, 0)
    y_fm = x + g_db - d - 0.35 * d**2
    y_am = x + 10 * np.log10(2 / 3)  # ma=1 包络检波
    ax.plot(x, y_fm, color=PRIMARY, lw=2.0, label="宽带 FM（$m_f$=5）")
    ax.plot(x, y_am, color=SECONDARY, lw=1.8, ls="--", label="AM（$m_a$=1，包络检波）")
    ax.axvline(xt, color=ORANGE, ls=":", lw=1.2)
    ax.text(xt + 0.4, -16.5, "门限 $(\\mathrm{SNR}_i)_{min}\\approx11$ dB", fontsize=9, color=ORANGE)
    k20 = np.argmin(np.abs(x - 20))
    ax.annotate("", xy=(20, y_fm[k20]), xytext=(20, y_am[k20]),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax.text(20.5, 32, "增益 $G_{FM}=3m_f^2(m_f+1)$\n$=450\\approx26.5$ dB", fontsize=8.5,
            color=GREEN, va="center")
    ax.text(0.4, 47, "高 SNR 段：$\\mathrm{SNR}_o=\\mathrm{SNR}_i+26.5$ dB", fontsize=8.5, color=PRIMARY)
    ax.text(1.8, -13.5, "低 SNR 段：门限效应，输出急剧恶化", fontsize=8.5, color=PRIMARY)
    ax.text(12.8, 30, "卡森带宽 $B_{FM}=2(\\Delta f+f_m)$\n$=2f_m(1+m_f)=12f_m$", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 25)
    ax.set_ylim(-18, 52)
    ax.set_xlabel("解调输入信噪比 $\\mathrm{SNR}_i$ (dB)")
    ax.set_ylabel("解调输出信噪比 $\\mathrm{SNR}_o$ (dB)")
    ax.set_title("FM 门限效应：输入低于门限，高增益优势突然失效", fontsize=10.5)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    return save(fig, "5.14", "fm-threshold", output_dir)


def _mod_snr_bandwidth(output_dir: Path | None) -> Path:
    """同输入信号功率与噪声谱密度下：四种方式的占用带宽与输出 SNR（相对 AM）。"""
    fig, (ax1, ax2) = panel_grid(2, width=8.6, height=3.4)
    names = ["AM\n($m_a$=1)", "DSB-SC", "SSB", "FM\n($m_f$=5)"]
    bw = [2.0, 2.0, 1.0, 12.0]
    snr = [0.0, 4.8, 4.8, 20.5]
    colors = [SECONDARY, ORANGE, GREEN, PRIMARY]
    bars1 = ax1.bar(names, bw, color=colors, width=0.6)
    for b, v in zip(bars1, bw):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.3, f"{v:g}$f_m$", ha="center", fontsize=9)
    ax1.set_ylim(0, 14.5)
    ax1.set_ylabel("占用带宽（以 $f_m$ 为单位）")
    ax1.set_title("带宽：FM 是 AM 的 6 倍", fontsize=10)
    ax1.grid(True, axis="y", ls="--")
    bars2 = ax2.bar(names, snr, color=colors, width=0.6)
    for b, v in zip(bars2, snr):
        txt = "0 dB\n(基准)" if v == 0 else f"+{v:.1f} dB"
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.6, txt, ha="center", fontsize=8.5)
    ax2.set_ylim(0, 26)
    ax2.set_ylabel("输出 SNR（相对 AM，dB）")
    ax2.set_title("输出信噪比：同样信号功率与噪声谱密度下", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.annotate("带宽 6 倍 $\\to$ 输出 SNR 高 20.5 dB", xy=(3, 21.0), xytext=(0.35, 23.5),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    fig.suptitle("带宽换信噪比：DSB 与 SSB 输出 SNR 相同，宽带 FM 远胜 AM", fontsize=10.5)
    return save(fig, "5.14", "mod-snr-bandwidth", output_dir)
