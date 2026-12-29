"""1.31 傅里叶变换：方波谐波叠加与频谱衰减。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.31"]


def _partial_sum(t, n_terms):
    total = np.zeros_like(t)
    for k in range(1, 2 * n_terms, 2):
        total += np.sin(2 * np.pi * k * t) / k
    return 4.0 / np.pi * total


def _square_wave(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    t = np.linspace(0.0, 2.0, 4000)
    ideal = np.sign(np.sin(2 * np.pi * t))

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.plot(t, ideal, color=OKABE_ITO["grey"], lw=1.0, ls="--", label="理想方波")
    styles = [
        (1, SECONDARY, "N=1（仅基波）"),
        (3, ACCENT, "N=3"),
        (9, PRIMARY, "N=9"),
    ]
    for n_terms, color, label in styles:
        ax.plot(t, _partial_sum(t, n_terms), color=color, lw=1.8, label=label)

    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
    ax.annotate("边沿过冲约 9%", xy=(0.5, 1.09), xytext=(0.62, 1.28),
                fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.45, 1.55)
    ax.set_xlabel("时间 $t/T$")
    ax.set_ylabel("归一化幅度")
    ax.set_title("方波由奇次谐波叠加：项数越多，边沿越陡")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="upper right", fontsize=8, ncol=2, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.31", "square-harmonics", output_dir)


def _spectrum(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    n = np.arange(1, 20, 2)
    square = 4.0 / (np.pi * n)
    triangle = 8.0 / (np.pi**2 * n**2)

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    stem_sq = ax.stem(n - 0.18, square, linefmt="-", markerfmt="o", basefmt=" ",
                      label="方波：$4A/(\\pi n)$，按 $1/n$ 衰减")
    stem_tri = ax.stem(n + 0.18, triangle, linefmt="-", markerfmt="s", basefmt=" ",
                       label="三角波：$8A/(\\pi^2 n^2)$，按 $1/n^2$ 衰减")
    for container, color in ((stem_sq, PRIMARY), (stem_tri, SECONDARY)):
        container.markerline.set_color(color)
        container.stemlines.set_color(color)

    ax.set_xlim(0, 19)
    ax.set_ylim(0, 1.35)
    ax.set_xticks(n)
    ax.set_xlabel("谐波次数 $n$（仅奇次）")
    ax.set_ylabel("幅度 $A_n/A$")
    ax.set_title("离散频谱：边沿越陡，高次谐波越强")
    ax.grid(True, axis="y", ls="--", lw=0.6)
    ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.31", "square-spectrum", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.31）：时频配对、传递函数、滤波器、混叠与算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, bode, heatmap, panel_grid, point, save


def _three_waves(output_dir: Path | None) -> Path:
    """方波、三角波、锯齿波的时域波形与离散幅度谱（取幅值 A=1，一周期归一化）。"""
    fig, axes = panel_grid(6, ncols=2, width=3.5, height=1.75)
    t = np.linspace(0.0, 2.0, 1200)
    n = np.arange(0, 12)
    square = np.where(np.sin(2 * np.pi * t) >= 0, 1.0, -1.0)
    triangle = 2.0 / np.pi * np.arcsin(np.sin(2 * np.pi * t))
    sawtooth = t % 1.0  # f(t)=A/2-(A/pi)Σsin(nωt)/n 在 0..2π 内就是 0→A 的斜坡
    odd = n % 2 == 1
    k = np.maximum(n, 1)
    waves = [
        ("方波", square, "奇次谐波，按 $1/n$ 衰减",
         np.where(odd, 4.0 / (np.pi * k), 0.0), "只含奇次：n=1, 3, 5, ..."),
        ("三角波", triangle, "奇次谐波，按 $1/n^2$ 衰减",
         np.where(odd, 8.0 / (np.pi ** 2 * k ** 2), 0.0), "高次掉得最快，最接近正弦"),
        ("锯齿波", sawtooth, "含全部整数次谐波与直流",
         np.where(n == 0, 0.5, 1.0 / (np.pi * k)), "直流 0.5 加全部 n=1, 2, 3, ..."),
    ]
    for i, (name, wave, note, amp, spec_note) in enumerate(waves):
        ax_t, ax_s = axes[2 * i], axes[2 * i + 1]
        ax_t.plot(t, wave, color=PRIMARY, lw=1.6)
        ax_t.set_xlim(0, 2)
        ax_t.set_ylim(-1.25, 1.25)
        ax_t.set_xlabel("时间 $t/T$")
        ax_t.set_ylabel("幅值 $f/A$")
        ax_t.grid(True, ls="--")
        ax_t.set_title("%s：%s" % (name, note), fontsize=9.5)
        ax_s.vlines(n, 0, amp, color=SECONDARY, lw=1.3)
        ax_s.plot(n, amp, "o", color=SECONDARY, ms=4)
        ax_s.set_xlim(-0.5, 11.5)
        ax_s.set_ylim(0, 1.35)
        ax_s.set_xticks([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
        ax_s.set_xlabel("谐波次数 $n$（0 为直流）")
        ax_s.set_ylabel("幅度 $A_n/A$")
        ax_s.grid(True, axis="y", ls="--")
        ax_s.set_title(spec_note, fontsize=9.5)
    fig.suptitle("三种周期波形的时域形状与离散幅度谱一一对应", fontsize=11)
    return save(fig, "1.31", "three-wave-spectra", output_dir)


def _series_to_transform(output_dir: Path | None) -> Path:
    """周期 T 增大：脉冲宽 τ=0.2 的周期脉冲串，谱线间距 1/T 变密，包络不变。"""
    fig, axes = panel_grid(3, width=3.4, height=2.8)
    tau = 0.2
    f = np.linspace(-6.0, 6.0, 900)
    env = tau * np.abs(np.sinc(f * tau))  # 包络 τ|sinc(fτ)|，即 T|C_n| 的连续极限
    for ax, T, note in zip(axes, (1.0, 2.0, 4.0),
                           ("T 小：谱线稀疏", "T 中：谱线变密", "T 大：几乎连成一片")):
        step = 1.0 / T
        n = np.arange(-int(5.5 / step), int(5.5 / step) + 1)
        fn = n * step
        cn = tau * np.abs(np.sinc(n * tau / T))  # T|C_n|，与包络同尺度
        ax.vlines(fn, 0, cn, color=PRIMARY, lw=1.1)
        ax.plot(fn, cn, "o", color=PRIMARY, ms=2.5)
        ax.plot(f, env, color=SECONDARY, lw=1.3, ls="--", label="包络 $\\tau|\\mathrm{sinc}(f\\tau)|$")
        ax.set_xlim(-5.5, 5.5)
        ax.set_ylim(0, 0.29)
        ax.set_xlabel("频率 $f$ (Hz)")
        ax.set_ylabel("谱线高度 $T|C_n|$")
        ax.set_title("%s（T=%g s，间距 %g Hz）" % (note, T, step), fontsize=9.5)
        ax.grid(True, ls="--")
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("周期趋于无穷：谱线间距 1/T 趋零，离散求和变成连续积分", fontsize=11)
    return save(fig, "1.31", "series-to-transform", output_dir)


def _ft_detect(output_dir: Path | None) -> Path:
    """傅里叶正变换像逐频率“对表”：探测频率与信号一致时乘积全正、积分有值。"""
    fig, axes = panel_grid(4, ncols=2, width=3.6, height=2.3)
    t = np.linspace(0.0, 1.0, 1500)
    f = np.cos(2 * np.pi * 3 * t)
    cases = [
        (3, "探测频率 = 信号频率 3 Hz：对上了", "乘积恒为正，平均值 0.5"),
        (2, "探测频率 = 2 Hz：对不上", "乘积正负交替，平均值约 0"),
    ]
    for i, (fp, note, res) in enumerate(cases):
        probe = np.cos(2 * np.pi * fp * t)
        ax_t, ax_p = axes[2 * i], axes[2 * i + 1]
        ax_t.plot(t, f, color=PRIMARY, lw=1.5, label="信号 $f(t)$")
        ax_t.plot(t, probe, color=ORANGE, lw=1.3, ls="--", label="探测 $\\cos(2\\pi \\cdot %d\\,t)$" % fp)
        ax_t.set_xlim(0, 1)
        ax_t.set_ylim(-1.65, 1.65)
        ax_t.set_xlabel("时间 $t$ (s)")
        ax_t.set_title(note, fontsize=9.5)
        ax_t.legend(frameon=False, fontsize=8, loc="upper right", ncol=2)
        ax_t.grid(True, ls="--")
        prod = f * probe
        ax_p.plot(t, prod, color=ORANGE, lw=1.4)
        ax_p.fill_between(t, 0, prod, color=ORANGE, alpha=0.20, lw=0)
        ax_p.axhline(0, color=GREY, lw=0.8)
        ax_p.set_xlim(0, 1)
        ax_p.set_ylim(-1.2, 1.4)
        ax_p.set_xlabel("时间 $t$ (s)")
        ax_p.set_ylabel("乘积")
        ax_p.set_title(res, fontsize=9.5)
        ax_p.grid(True, ls="--")
    fig.suptitle("正变换就是拿每个频率的旋转指针去和信号对表，对得上的频率才留下面积", fontsize=10.5)
    return save(fig, "1.31", "ft-inner-product", output_dir)


def _ft_pairs(output_dir: Path | None) -> Path:
    """常见信号：左边时域波形、右边傅里叶变换（幅度谱），四行一一配对。"""
    fig, axes = panel_grid(8, ncols=2, width=3.4, height=1.85)

    def style(ax, xlabel, ylabel, title, ylim=None):
        ax.grid(True, ls="--")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontsize=9.5)
        if ylim:
            ax.set_ylim(*ylim)

    # 行 1：矩形脉冲 <-> sinc
    t = np.linspace(-1.5, 1.5, 1000)
    ax_t, ax_f = axes[0], axes[1]
    ax_t.plot(t, np.where(np.abs(t) <= 0.5, 1.0, 0.0), color=PRIMARY, lw=1.8)
    ax_t.set_xlim(-1.5, 1.5)
    style(ax_t, "时间 $t$", "幅值", "矩形脉冲：宽 $\\tau=1$、高 1", (-0.2, 1.4))
    w = np.linspace(-3 * np.pi, 3 * np.pi, 1500)
    F = np.sinc(w / (2 * np.pi))  # sin(ωτ/2)/(ωτ/2)，τ=1
    ax_f.plot(w, np.abs(F), color=PRIMARY, lw=1.6)
    ax_f.axvline(2 * np.pi, color=GREY, ls=":", lw=1.0)
    ax_f.annotate("第一零点 $\\omega=2\\pi/\\tau$", xy=(2 * np.pi, 0.02), xytext=(0.62 * 2 * np.pi, 0.55),
                  fontsize=8.5, color="#333333",
                  arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax_f.set_xlim(-3 * np.pi, 3 * np.pi)
    ax_f.set_xticks([-2 * np.pi, 0, 2 * np.pi], ["$-2\\pi$", "0", "$2\\pi$"])
    style(ax_f, "角频率 $\\omega$ (rad/s)", "$|F(j\\omega)|$", "矩形脉冲的变换：sinc 形主瓣加旁瓣", (-0.15, 1.35))

    # 行 2：冲激 <-> 常数 1
    ax_t, ax_f = axes[2], axes[3]
    ax_t.annotate("", xy=(0, 1.0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax_t.text(0.1, 0.75, "$\\delta(t)$\n面积 1", fontsize=9, color=PRIMARY)
    ax_t.set_xlim(-1.5, 1.5)
    style(ax_t, "时间 $t$", "幅值", "冲激：只在 0 瞬间有值，面积为 1", (-0.1, 1.3))
    w = np.linspace(-3 * np.pi, 3 * np.pi, 100)
    ax_f.plot(w, np.ones_like(w), color=PRIMARY, lw=1.8)
    ax_f.text(0, 1.12, "$F(j\\omega)=1$：每个频率一样多", ha="center", fontsize=9, color="#333333")
    ax_f.set_xlim(-3 * np.pi, 3 * np.pi)
    ax_f.set_xticks([-2 * np.pi, 0, 2 * np.pi], ["$-2\\pi$", "0", "$2\\pi$"])
    style(ax_f, "角频率 $\\omega$ (rad/s)", "$F(j\\omega)$", "冲激的变换：一条平线", (0, 1.45))

    # 行 3：余弦 <-> 两根谱线
    ax_t, ax_f = axes[4], axes[5]
    t = np.linspace(0, 2, 900)
    ax_t.plot(t, np.cos(2 * np.pi * 2 * t), color=PRIMARY, lw=1.6)
    ax_t.set_xlim(0, 2)
    style(ax_t, "时间（以 $1/f_0$ 为单位）", "幅值", "余弦 $\\cos(\\omega_0 t)$：单一频率", (-1.4, 1.4))
    w = np.linspace(-2.2, 2.2, 100)
    for s in (-1.0, 1.0):
        ax_f.vlines(s, 0, 1.0, color=SECONDARY, lw=2.0)
        ax_f.plot(s, 1.0, "^", color=SECONDARY, ms=7)
    ax_f.text(-1.0, 1.08, "$-\\omega_0$：$\\pi$", ha="center", fontsize=9, color=SECONDARY)
    ax_f.text(1.0, 1.08, "$+\\omega_0$：$\\pi$", ha="center", fontsize=9, color=SECONDARY)
    ax_f.set_xlim(-2.2, 2.2)
    ax_f.set_ylim(0, 1.45)
    ax_f.set_xticks([-1, 0, 1], ["$-\\omega_0$", "0", "$\\omega_0$"])
    style(ax_f, "角频率 $\\omega$", "强度", "余弦的变换：正负频率各一根谱线", (0, 1.45))

    # 行 4：指数衰减 <-> 1/(a+jω)，取 a=1
    ax_t, ax_f = axes[6], axes[7]
    t = np.linspace(0, 4, 800)
    ax_t.plot(t, np.exp(-t), color=PRIMARY, lw=1.8)
    ax_t.set_xlim(0, 4)
    style(ax_t, "时间 $t$（以 $1/a$ 为单位）", "幅值", "$e^{-at}\\varepsilon(t)$：从 1 开始衰减（$a=1$）", (-0.1, 1.25))
    w = np.linspace(-5, 5, 900)
    ax_f.plot(w, 1 / np.sqrt(1 + w ** 2), color=PRIMARY, lw=1.8)
    ax_f.axhline(1 / np.sqrt(2), color=GREY, ls=":", lw=1.0)
    ax_f.plot([1.0], [1 / np.sqrt(2)], "o", color=ORANGE, ms=5)
    ax_f.text(1.25, 0.74, "$\\omega=a$ 处 0.707", fontsize=8.5, color=ORANGE)
    ax_f.set_xlim(-5, 5)
    style(ax_f, "角频率 $\\omega$", "$|F(j\\omega)|$", "指数衰减的变换：$1/\\sqrt{a^2+\\omega^2}$ 单调下降", (0, 1.25))

    fig.suptitle("时域与频域左右配对：越“窄”的波形，频谱越“宽”", fontsize=11)
    return save(fig, "1.31", "ft-pairs", output_dir)


def _h_block_diagram(output_dir: Path | None) -> Path:
    """传递函数把输入频谱逐频率乘一个复数；下方用 RC 低通（ωc=3ω0）看方波谐波被压低的程度。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax_b, ax_s) = panel_grid(2, ncols=1, width=6.8, height=2.7,
                                   gridspec_kw={"height_ratios": [1.0, 1.75]})
    ax_b.set_xlim(0, 10)
    ax_b.set_ylim(0, 2)
    ax_b.axis("off")
    ax_b.add_patch(FancyBboxPatch((4.0, 0.55), 2.0, 0.9, boxstyle="round,pad=0.08",
                                  facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax_b.text(5.0, 1.0, "电路\n$H(j\\omega)$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax_b.text(0.5, 1.0, "输入\n$x(t)$ / $X(j\\omega)$", ha="left", va="center", fontsize=9.5)
    ax_b.text(8.0, 1.0, "输出\n$y(t)$ / $Y(j\\omega)$", ha="left", va="center", fontsize=9.5)
    for x0, x1 in ((2.5, 3.9), (6.1, 7.9)):
        ax_b.annotate("", xy=(x1, 1.0), xytext=(x0, 1.0),
                      arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax_b.text(5.0, 0.12, "频域：$Y(j\\omega)=H(j\\omega)\\cdot X(j\\omega)$，每条正弦各乘一个复数（幅度乘 $|H|$、相位加 $\\angle H$）",
              ha="center", fontsize=9.5, color="#333333")
    ax_b.set_title("传递函数是一个“按频率打分的窗口”", fontsize=10)

    n = np.array([1, 3, 5, 7, 9], dtype=float)
    x_in = 1.0 / n  # 方波奇次谐波相对幅度（4A/πn 归一化）
    h = 1.0 / np.sqrt(1 + (n / 3.0) ** 2)  # 一阶 RC 低通，ωc=3ω0
    x_out = x_in * h
    ax_s.bar(n - 0.18, x_in, width=0.34, color=PRIMARY, label="输入各次谐波 $X$")
    ax_s.bar(n + 0.18, x_out, width=0.34, color=SECONDARY, label="输出各次谐波 $Y=X\\cdot H$")
    for k, (a, b) in enumerate(zip(x_in, x_out)):
        ax_s.text(n[k] + 0.18, b + 0.02, "%.2f" % b, ha="center", fontsize=8, color=SECONDARY)
    ax_s.set_xticks(n)
    ax_s.set_xlabel("谐波次数 $n$（相对基频 $\\omega_0$）")
    ax_s.set_ylabel("相对幅度")
    ax_s.set_ylim(0, 1.25)
    ax_s.grid(True, axis="y", ls="--")
    ax_s.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax_s.set_title("同一方波经过 $\\omega_c=3\\omega_0$ 的低通：基波几乎原样，高次被压低", fontsize=10)
    return save(fig, "1.31", "h-block-diagram", output_dir)


def _mag_phase(output_dir: Path | None) -> Path:
    """幅频管缩放、相频管平移：ω=ωc 的正弦经过一阶低通后幅度乘 0.707、滞后 45°。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.2)
    t = np.linspace(0, 2, 1200)
    x = np.sin(2 * np.pi * t)
    y = np.sqrt(0.5) * np.sin(2 * np.pi * (t - 1.0 / 8.0))
    ax.plot(t, x, color=PRIMARY, lw=1.9, label="输入 $x(t)$：幅度 1，初相 0")
    ax.plot(t, y, color=SECONDARY, lw=1.9, label="输出 $y(t)$：幅度 0.707，相位 $-45^\\circ$")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.plot([0.25], [1.0], "o", color=PRIMARY, ms=5)
    ax.plot([0.375], [np.sqrt(0.5)], "o", color=SECONDARY, ms=5)
    ax.annotate("", xy=(0.375, 1.0), xytext=(0.375, np.sqrt(0.5)),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax.text(0.40, 0.86, "幅度分 $|H|=0.707$", fontsize=9, color=ORANGE)
    ax.annotate("", xy=(0.375, -1.18), xytext=(0.25, -1.18),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax.text(0.31, -1.42, "相位分 $-45^\\circ$：波峰推后 1/8 周期", ha="center", fontsize=9, color=GREEN)
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.6, 1.45)
    ax.set_xlabel("时间 $t$（以信号周期 $T$ 为单位）")
    ax.set_ylabel("电压（归一化）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right", ncol=2)
    ax.set_title("$H=|H|\\cdot e^{j\\angle H}$ 对 ω=ωc 的正弦做两件事：乘 0.707、往后推 45°", fontsize=10)
    return save(fig, "1.31", "mag-phase-response", output_dir)


def _rc_bode(output_dir: Path | None) -> Path:
    """一阶 RC 低通与高通的 Bode 图：ω=ωc 处幅度 -3 dB、相位 ±45°。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.5)
    w = np.logspace(-2, 2, 700)  # 归一化频率 ω/ωc
    low_mag = -10 * np.log10(1 + w ** 2)
    low_ph = -np.degrees(np.arctan(w))
    high_mag = -10 * np.log10(1 + 1 / w ** 2)
    high_ph = 90 - np.degrees(np.arctan(w))
    bode(axes[0], axes[2], w, low_mag, low_ph, events=[(1.0, "$\\omega_c$")], mag_lim=(-45, 5), phase_lim=(-100, 5))
    bode(axes[1], axes[3], w, high_mag, high_ph, events=[(1.0, "$\\omega_c$")], mag_lim=(-45, 5), phase_lim=(-5, 100))
    from matplotlib.ticker import NullFormatter

    for ax in axes:
        ax.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
        ax.xaxis.set_minor_formatter(NullFormatter())
    for ax in (axes[2], axes[3]):
        ax.set_xlabel("归一化频率 $\\omega/\\omega_c$")
    point(axes[0], 1.0, -3.0, "$-3$ dB", dx=12, dy=-16, color=ORANGE, fontsize=8.5)
    point(axes[1], 1.0, -3.0, "$-3$ dB", dx=12, dy=-16, color=ORANGE, fontsize=8.5)
    point(axes[2], 1.0, -45.0, "$-45^\\circ$", dx=14, dy=4, color=ORANGE, fontsize=8.5)
    point(axes[3], 1.0, 45.0, "$+45^\\circ$", dx=14, dy=4, color=ORANGE, fontsize=8.5)
    axes[0].set_title("低通 $H=1/(1+j\\omega RC)$", fontsize=10)
    axes[1].set_title("高通 $H=j\\omega RC/(1+j\\omega RC)$", fontsize=10)
    fig.suptitle("一阶 RC：低于 $\\omega_c=1/RC$ 放行、高于它每十倍频程衰减 20 dB", fontsize=10.5)
    return save(fig, "1.31", "rc-bode", output_dir)


def _roc(output_dir: Path | None) -> Path:
    """拉普拉斯收敛域与虚轴的关系：盖住虚轴才有傅里叶变换。"""
    fig, axes = panel_grid(2, width=3.5, height=3.1)
    cases = [
        (axes[0], -2.0, True, "极点 $-2$：收敛域 $\\sigma>-2$ 盖住虚轴", "虚轴上积分收敛：$F(j\\omega)=1/(2+j\\omega)$"),
        (axes[1], 1.0, False, "极点 $+1$：收敛域 $\\sigma>1$ 不含虚轴", "虚轴上积分发散：$e^{t}$ 越积越大"),
    ]
    for ax, p, ok, title, res in cases:
        ax.axvspan(p, 3.4, color=GREEN if ok else SECONDARY, alpha=0.14, lw=0)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.axvline(0, color=ORANGE, lw=1.8, ls="--")
        ax.plot([p], [0], "x", color=PRIMARY, ms=11, mew=2.4)
        ax.text(p, 0.18, "极点", ha="center", fontsize=9, color=PRIMARY)
        ax.text(0.12, 1.55, "虚轴 $\\sigma=0$", fontsize=9, color=ORANGE)
        ax.text(2.55, 1.25, "收敛域", fontsize=9, ha="center", color=GREEN if ok else SECONDARY)
        ax.text(0.03, 0.06, res, transform=ax.transAxes, fontsize=8.5, color="#333333")
        ax.set_xlim(-3.4, 3.4)
        ax.set_ylim(-1.8, 1.8)
        ax.set_xlabel("实部 $\\sigma$")
        ax.set_ylabel("虚部 $j\\omega$")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls=":")
    return save(fig, "1.31", "roc-imag-axis", output_dir)


def _filter_types(output_dir: Path | None) -> Path:
    """低通、高通、带通、带阻的幅频曲线；绿色为通带（|H| 在 0.707 以上），灰色为阻带。"""
    fig, axes = panel_grid(4, ncols=2, width=3.5, height=2.5)
    w = np.linspace(0.02, 5, 900)
    lp = 1 / np.sqrt(1 + w ** 2)
    hp = w / np.sqrt(w ** 2 + 1)
    w0, bw = 2.0, 1.0
    bp = 1 / np.sqrt(1 + ((w / w0 - w0 / w) / bw) ** 2)
    br = 1 - bp
    specs = [
        (lp, "低通：$\\omega<\\omega_c$ 放行", [(1.0, "$\\omega_c$")], (0.35, 0.55), (3.2, 0.45)),
        (hp, "高通：$\\omega>\\omega_c$ 放行", [(1.0, "$\\omega_c$")], (3.0, 0.55), (0.35, 0.55)),
        (bp, "带通：$\\omega_1<\\omega<\\omega_2$ 放行", [(1.24, "$\\omega_1$"), (3.24, "$\\omega_2$")], (2.2, 0.55), (0.55, 0.55)),
        (br, "带阻：$\\omega_1<\\omega<\\omega_2$ 拦截", [(1.24, "$\\omega_1$"), (3.24, "$\\omega_2$")], (0.55, 0.55), (2.2, 0.55)),
    ]
    for ax, (y, title, marks, pass_at, stop_at) in zip(axes, specs):
        ax.fill_between(w, 0, 1.15, where=(y >= 0.707), color=GREEN, alpha=0.12, lw=0)
        ax.fill_between(w, 0, 1.15, where=(y < 0.707), color=GREY, alpha=0.10, lw=0)
        ax.plot(w, y, color=PRIMARY, lw=1.9)
        ax.axhline(0.707, color=GREY, ls=":", lw=1.0)
        for x, lab in marks:
            ax.axvline(x, color=ORANGE, ls="--", lw=1.0)
            ax.text(x, 1.14, lab, ha="center", fontsize=8.5, color=ORANGE)
        ax.text(pass_at[0], pass_at[1], "通带", fontsize=9.5, color=GREEN, ha="center")
        ax.text(stop_at[0], stop_at[1], "阻带", fontsize=9.5, color="#666666", ha="center")
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 1.3)
        ax.set_xlabel("角频率 $\\omega$ (rad/s)")
        ax.set_ylabel("$|H(j\\omega)|$")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")
    fig.suptitle("四种滤波器的幅频形状：通带接近 1、阻带接近 0，中间有过渡带", fontsize=10.5)
    return save(fig, "1.31", "filter-types", output_dir)


def _ideal_vs_real(output_dir: Path | None) -> Path:
    """理想低通是一刀切，实际用逼近函数；它的冲激响应在 t<0 就有值，所以做不到。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.8, height=3.0)
    w = np.linspace(0, 3, 800)
    ideal = np.where(w <= 1.0, 1.0, 0.0)
    ax1.plot(w, ideal, color=PRIMARY, lw=2.0, label="理想：一刀切")
    for order, color, lab in ((1, SECONDARY, "1 阶逼近"), (2, ORANGE, "2 阶逼近"), (4, GREEN, "4 阶逼近")):
        ax1.plot(w, 1 / np.sqrt(1 + w ** (2 * order)), color=color, lw=1.4, label=lab)
    ax1.axvline(1.0, color=GREY, ls="--", lw=1.0)
    ax1.text(1.05, 0.12, "$\\omega_c$", fontsize=9, color=ORANGE)
    ax1.text(0.06, 0.16, "阶数越高越像矩形\n过渡带仍不为零", fontsize=8.5, color="#333333")
    ax1.set_xlim(0, 3)
    ax1.set_ylim(0, 1.2)
    ax1.set_xlabel("归一化频率 $\\omega/\\omega_c$")
    ax1.set_ylabel("$|H(j\\omega)|$")
    ax1.set_title("幅频：理想 vs 实际逼近", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper right")

    t = np.linspace(-6, 6, 1500)
    h = np.sinc(t / np.pi) / np.pi  # sin(ωc t)/(π t)，取 ωc=1
    ax2.plot(t, h, color=PRIMARY, lw=1.6)
    ax2.axvspan(-6, 0, color=SECONDARY, alpha=0.12, lw=0)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.text(-3.6, 0.31, "$t<0$ 已有响应\n非因果：做不到", ha="center", fontsize=9, color=SECONDARY)
    ax2.text(2.4, 0.26, "$t>0$ 才开始响应", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_xlim(-6, 6)
    ax2.set_ylim(-0.12, 0.42)
    ax2.set_xlabel("时间 $t$（以 $1/\\omega_c$ 为单位）")
    ax2.set_ylabel("冲激响应 $h(t)$")
    ax2.set_title("理想低通的冲激响应：sinc 提前出现", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "1.31", "ideal-vs-real-filter", output_dir)


def _sampling_alias(output_dir: Path | None) -> Path:
    """采样后频谱按 fs 周期搬移：fs>2fm 互不重叠；fs<2fm 副本压进主谱造成混叠。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.8, height=3.0)
    fm = 1.0
    f = np.linspace(-5.5, 5.5, 4000)
    for ax, fs, note in ((ax1, 4.0, "$f_s=4f_m$：副本相隔 $4f_m$，互不重叠"),
                         (ax2, 1.5, "$f_s=1.5f_m$：副本压进主谱，发生混叠")):
        total = np.zeros_like(f)
        for k in range(-3, 4):
            spec = np.clip(1 - np.abs(f - k * fs) / fm, 0, None)
            if k == 0:
                ax.plot(f, spec, color=PRIMARY, lw=1.7, label="原信号频谱（$-f_m$ 到 $f_m$）")
            else:
                ax.plot(f, spec, color=SKY, lw=1.2, ls="--", label="采样产生的副本" if k == 1 else None)
            total += spec
        ax.fill_between(f, 0, total, color=SKY, alpha=0.08, lw=0)
        if fs < 2 * fm:
            ax.fill_between(f, 0, total, where=(total > 1.02), color=SECONDARY, alpha=0.28, lw=0)
        ax.set_xlim(-5.5, 5.5)
        ax.set_ylim(0, 2.45)
        ax.set_xlabel("频率（以 $f_m$ 为单位）")
        ax.set_ylabel("频谱幅度")
        ax.set_title(note, fontsize=9.5)
        ax.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper right")
    ax2.annotate("重叠区：高频分量翻成低频，\n无法与真实低频区分", xy=(0.75, 1.35), xytext=(-5.3, 2.38),
                 va="top", fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    fig.suptitle("采样定理：采样频率不够时，频谱副本重叠成混叠", fontsize=10.5)
    return save(fig, "1.31", "sampling-alias", output_dir)


def _distortion(output_dir: Path | None) -> Path:
    """频谱分析看失真：线性失真只改各谱线比例，非线性失真冒出输入没有的新频率。"""
    fig, axes = panel_grid(3, width=3.3, height=2.7)
    cases = [
        ("输入信号", [(1, 1.0), (3, 0.33)], "只有 1 kHz 与 3 kHz"),
        ("线性幅度失真", [(1, 1.0), (3, 0.10)], "频率不变，高频被压低"),
        ("非线性失真", [(1, 1.0), (2, 0.30), (3, 0.40), (4, 0.12)], "冒出 2 kHz、4 kHz 新谱线"),
    ]
    for ax, (title, comps, note) in zip(axes, cases):
        fs = [c[0] for c in comps]
        amps = [c[1] for c in comps]
        ax.vlines(fs, 0, amps, color=PRIMARY, lw=1.8)
        ax.plot(fs, amps, "o", color=PRIMARY, ms=5)
        for x, a in comps:
            ax.text(x, a + 0.05, "%.2f" % a, ha="center", fontsize=8, color="#333333")
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 1.25)
        ax.set_xticks([1, 2, 3, 4, 5])
        ax.set_xlabel("频率 (kHz)")
        ax.set_ylabel("幅度")
        ax.set_title("%s\n%s" % (title, note), fontsize=9.5)
        ax.grid(True, axis="y", ls="--")
    fig.suptitle("对比输入输出频谱，就能分辨线性失真与非线性失真", fontsize=10.5)
    return save(fig, "1.31", "distortion-spectra", output_dir)


def _rms_harmonics(output_dir: Path | None) -> Path:
    """算一遍数值：i=10+5√2cos(100πt)+2√2cos(300πt) A，有效值平方按分量相加。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.2)
    t = np.linspace(0, 0.04, 2400)
    dc = 10.0
    i1 = 5 * np.sqrt(2) * np.cos(2 * np.pi * 50 * t)
    i3 = 2 * np.sqrt(2) * np.cos(2 * np.pi * 150 * t)
    ax1.plot(t * 1000, dc + i1 + i3, color=PRIMARY, lw=1.8, label="合成 $i(t)$")
    ax1.axhline(dc, color=GREY, ls="--", lw=1.0)
    ax1.plot(t * 1000, dc + i1, color=SECONDARY, lw=1.0, ls=":", label="直流 + 基波")
    ax1.plot(t * 1000, i3, color=GREEN, lw=1.0, ls="-.", label="三次谐波")
    ax1.set_xlim(0, 40)
    ax1.set_ylim(-4, 25)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("电流 (A)")
    ax1.set_title("非正弦波形 = 直流 + 基波 + 三次谐波\n有效值 $I=\\sqrt{10^2+5^2+2^2}=\\sqrt{129}$ 约 11.36 A",
                  fontsize=9.5)
    ax1.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=3)
    ax1.grid(True, ls="--")

    labels = ["直流", "基波", "三次谐波", "平方和"]
    values = [100, 25, 4, 129]
    ax2.bar(range(4), values, color=[PRIMARY, SECONDARY, GREEN, ORANGE], width=0.6)
    for i, v in enumerate(values):
        ax2.text(i, v + 3, str(v), ha="center", fontsize=9, color="#333333")
    ax2.set_xticks(range(4), labels)
    ax2.set_ylim(0, 175)
    ax2.set_ylabel("$I_n^2$ (A$^2$)")
    ax2.set_title("各分量平方相加，再开方", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.text(1.0, 148, "$\\sqrt{129}$ 约 11.36 A\n$P=I^2R=129\\times5=645$ W", ha="center",
             fontsize=9, color="#333333")
    return save(fig, "1.31", "rms-harmonics", output_dir)


def _rms_table(output_dir: Path | None) -> Path:
    """算一遍：逐分量列出有效值、平方、电压与功率，合计行给出 √129 A 与 645 W（R=5 Ω）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=2.9)
    rows = ["直流", "基波 50 Hz", "三次谐波 150 Hz", "合计"]
    cols = ["$I_n$ (A)", "$I_n^2$ (A$^2$)", "$U_n=I_nR$ (V)", "$P_n=I_n^2R$ (W)"]
    texts = [
        ["10", "100", "50", "500"],
        ["5", "25", "25", "125"],
        ["2", "4", "10", "20"],
        ["11.36", "129", "56.8", "645"],
    ]
    grid = [[0.0] * 4 for _ in rows]
    flat = ["#FFF4E0" if r == 3 else "#EAF2F8" for r in range(4) for _ in range(4)]
    heatmap(ax, grid, rows=rows, cols=cols, texts=texts, fontsize=10, cell_colors=flat)
    ax.xaxis.tick_top()
    ax.set_title("逐分量平方相加：有效值 $\\sqrt{129}$ 约 11.36 A，功率 645 W", fontsize=10)
    return save(fig, "1.31", "rms-table", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _square_wave(output_dir),
        _spectrum(output_dir),
        _three_waves(output_dir),
        _series_to_transform(output_dir),
        _ft_detect(output_dir),
        _ft_pairs(output_dir),
        _h_block_diagram(output_dir),
        _mag_phase(output_dir),
        _rc_bode(output_dir),
        _roc(output_dir),
        _filter_types(output_dir),
        _ideal_vs_real(output_dir),
        _sampling_alias(output_dir),
        _distortion(output_dir),
        _rms_harmonics(output_dir),
        _rms_table(output_dir),
    ]
