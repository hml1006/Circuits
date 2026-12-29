"""1.33 信号与系统：卷积的重叠面积与 LTI 三域框图。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.33"]


def _convolution(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    tau = np.linspace(-0.2, 3.6, 800)

    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.0), sharey=True)
    for ax, t0 in zip(axes, (0.8, 2.0)):
        x = np.where((tau > 0) & (tau < 1.0), 1.0, 0.0)
        h = np.where(tau <= t0, np.exp(-(t0 - tau)), 0.0)
        overlap = x * h

        ax.plot(tau, x, color=SECONDARY, lw=1.8, label="$x(\\tau)$")
        ax.plot(tau, h, color=PRIMARY, lw=1.8, label="$h(t-\\tau)$")
        ax.fill_between(tau, 0, overlap, color=ACCENT, alpha=0.30)
        ax.axvline(t0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
        ax.text(0.05, 1.10, f"$t={t0}$", fontsize=9, color=OKABE_ITO["grey"])
        ax.set_xlim(-0.2, 3.6)
        ax.set_ylim(0, 1.25)
        ax.set_xlabel("$\\tau$ (s)")
        ax.set_title(("（a）重叠区 0～t" if t0 < 1 else "（b）脉冲已完全进入") +
                     "：阴影面积即 $y(t)$", fontsize=10)
        ax.grid(True, ls="--", lw=0.6)

    axes[0].set_ylabel("幅度")
    axes[0].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    return save_svg(fig, "1.33", "convolution-overlap", output_dir)


def _box(ax, x, y, w, h, text, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                fc="white", ec=color, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=10, color=color)


def _arrow(ax, start, end, color=OKABE_ITO["grey"]):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=1.4, mutation_scale=12))


def _lti_block(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("LTI 系统：时域卷积，变换域相乘", fontsize=12)

    _box(ax, 0.5, 4.7, 1.6, 0.9, "$x(t)$", SECONDARY)
    _box(ax, 3.7, 4.7, 2.6, 0.9, "冲激响应 $h(t)$", PRIMARY)
    _box(ax, 7.8, 4.7, 1.6, 0.9, "$y(t)$", SECONDARY)
    _arrow(ax, (2.1, 5.15), (3.7, 5.15))
    _arrow(ax, (6.3, 5.15), (7.8, 5.15))
    ax.text(5.0, 4.15, "$y(t)=x(t)*h(t)$", ha="center", fontsize=10, color=PRIMARY)

    _box(ax, 0.5, 2.3, 2.0, 0.85, "$X(j\\omega)$", ACCENT)
    _box(ax, 3.7, 2.3, 2.6, 0.85, "$\\times\\ H(j\\omega)$", ACCENT)
    _box(ax, 7.8, 2.3, 1.6, 0.85, "$Y(j\\omega)$", ACCENT)
    _arrow(ax, (2.5, 2.72), (3.7, 2.72), ACCENT)
    _arrow(ax, (6.3, 2.72), (7.8, 2.72), ACCENT)
    ax.text(5.0, 1.85, "频域：$Y(j\\omega)=X(j\\omega)H(j\\omega)$", ha="center",
            fontsize=9.5, color=ACCENT)

    _box(ax, 0.5, 0.2, 2.0, 0.85, "$X(s)$", SECONDARY)
    _box(ax, 3.7, 0.2, 2.6, 0.85, "$\\times\\ H(s)$", SECONDARY)
    _box(ax, 7.8, 0.2, 1.6, 0.85, "$Y(s)$", SECONDARY)
    _arrow(ax, (2.5, 0.62), (3.7, 0.62), SECONDARY)
    _arrow(ax, (6.3, 0.62), (7.8, 0.62), SECONDARY)
    ax.text(5.0, 1.25, "s 域：$Y(s)=X(s)H(s)$", ha="center", fontsize=9.5,
            color=SECONDARY)

    ax.text(0.5, 3.55, "同一个系统，三种等价描述", fontsize=9,
            color=OKABE_ITO["grey"])
    fig.tight_layout()
    return save_svg(fig, "1.33", "lti-three-domains", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.33）：信号波形、系统响应与采样配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, pole_zero, save


def _energy_power(output_dir: Path | None) -> Path:
    """单个脉冲（宽 1 s、高 1）E=1 有限；周期正弦（幅值 1）P=1/2 有限。"""
    fig, axes = panel_grid(2, width=4.4, height=3.5)
    t = np.linspace(-2.5, 2.5, 2000)

    ax = axes[0]
    pulse = np.where(np.abs(t) <= 0.5, 1.0, 0.0)
    ax.plot(t, pulse, color=PRIMARY, lw=1.8, label="$x(t)$")
    ax.fill_between(t, 0, pulse ** 2, color=PRIMARY, alpha=0.25, label="$|x(t)|^2$")
    ax.text(-2.35, 1.12, "阴影面积 $E=1$，有限", fontsize=9, color="#333333")
    ax.text(-2.35, -0.32, "时间拉长到无穷，平均功率趋于 0", fontsize=8.5, color=GREY)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-0.45, 1.4)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅度")
    ax.set_title("（a）单个脉冲：能量信号", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)

    ax = axes[1]
    x = np.sin(2 * np.pi * t)
    ax.plot(t, x, color=SECONDARY, lw=1.6, label="$x(t)$")
    ax.plot(t, x ** 2, color=SKY, lw=1.0, label="$x^2(t)$")
    ax.axhline(0.5, color=ORANGE, ls="--", lw=1.2)
    ax.text(-2.35, 0.62, "平方的均值 $P=1/2$，有限", fontsize=9, color=ORANGE,
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
    ax.text(-2.35, 1.42, "面积（能量）随时间无限累积", fontsize=8.5, color=GREY)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-1.15, 1.8)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅度")
    ax.set_title("（b）周期正弦：功率信号", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5, ncol=2)
    return save(fig, "1.33", "energy-vs-power", output_dir)


def _signal_ops(output_dir: Path | None) -> Path:
    """平移、反转、尺度变换：原信号为居中在 t=1 的三角脉冲。"""
    fig, axes = panel_grid(4, ncols=2, width=4.2, height=2.9)
    t = np.linspace(-2.6, 3.4, 1200)

    def tri(u):
        return np.clip(1 - np.abs(u - 1), 0, 1)

    cases = [
        (tri(t), "（a）原信号 $x(t)$：中心在 $t=1$", ""),
        (tri(t - 1), "（b）平移 $x(t-1)$：整体右移 1 s", "右移 1 s"),
        (tri(-t), "（c）反转 $x(-t)$：以纵轴翻转", "中心移到 $t=-1$"),
        (tri(2 * t), "（d）尺度 $x(2t)$：时间压成一半", "宽度减半、中心 $t=0.5$"),
    ]
    for ax, (y, title, note) in zip(axes, cases):
        ax.plot(t, y, color=PRIMARY, lw=1.8)
        ax.axvline(0, color=GREY, ls=":", lw=1.0)
        ax.set_xlim(-2.6, 3.4)
        ax.set_ylim(-0.12, 1.32)
        ax.set_xlabel("时间 t (s)")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")
        if note:
            ax.text(-2.4, 1.08, note, fontsize=8.5, color="#333333")
    axes[0].set_ylabel("幅度")
    return save(fig, "1.33", "signal-ops", output_dir)


def _step_impulse(output_dir: Path | None) -> Path:
    """u(t)、δ(t)、u[n]、δ[n] 四幅波形；冲激用带箭头竖线表示，标面积为一。"""
    fig, axes = panel_grid(4, ncols=2, width=4.2, height=3.0)
    ax = axes[0]
    ax.plot([-1.5, 0], [0, 0], color=PRIMARY, lw=2.0)
    ax.plot([0, 1.5], [1, 1], color=PRIMARY, lw=2.0)
    ax.plot([0], [1], "o", color=PRIMARY, ms=5)
    ax.text(-1.45, 0.12, "$t<0$：0", fontsize=9, color="#333333")
    ax.text(0.1, 0.84, "$t\\geq 0$：1", fontsize=9, color="#333333")
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.25, 1.45)
    ax.set_xlabel("t (s)")
    ax.set_title("（a）连续单位阶跃 $u(t)$", fontsize=10)

    ax = axes[1]
    ax.annotate("", xy=(0, 1.05), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax.fill_between([-0.06, 0.06], [0, 0], [1.05, 1.05], color=SECONDARY, alpha=0.2, lw=0)
    ax.text(0.14, 0.78, "宽度 $\\to 0$、高度无穷大", fontsize=9, color="#333333")
    ax.text(0.14, 0.42, "面积恒为 1", fontsize=10, color=SECONDARY)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.25, 1.45)
    ax.set_xlabel("t (s)")
    ax.set_title("（b）连续单位冲激 $\\delta(t)$", fontsize=10)

    n = np.arange(-3, 4)
    ax = axes[2]
    u = (n >= 0).astype(float)
    ax.vlines(n, 0, u, color=PRIMARY, lw=1.6)
    ax.plot(n, u, "o", color=PRIMARY, ms=5)
    ax.set_xlabel("n（整数序号）")
    ax.set_title("（c）离散单位阶跃 $u[n]$", fontsize=10)
    ax.set_xticks(n)
    ax.set_yticks([0, 1])

    ax = axes[3]
    d = (n == 0).astype(float)
    ax.vlines(n, 0, d, color=SECONDARY, lw=1.6)
    ax.plot(n, d, "o", color=SECONDARY, ms=5)
    ax.text(0.45, 0.72, "$\\delta[0]=1$，其余为 0", fontsize=9, color="#333333")
    ax.set_xlabel("n（整数序号）")
    ax.set_title("（d）离散单位冲激 $\\delta[n]$", fontsize=10)
    ax.set_xticks(n)
    ax.set_yticks([0, 1])

    for ax in axes:
        ax.axhline(0, color=GREY, lw=0.8)
        ax.grid(True, ls="--")
    return save(fig, "1.33", "step-impulse-four", output_dir)


def _causal_stable(output_dir: Path | None) -> Path:
    """因果/非因果与稳定/不稳定四组冲激响应。"""
    fig, axes = panel_grid(4, ncols=2, width=4.2, height=3.0)
    t = np.linspace(-1.5, 3.5, 1200)

    ax = axes[0]
    ax.plot(t, np.where(t >= 0, np.exp(-t), 0.0), color=PRIMARY, lw=1.8)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.text(-1.45, 0.55, "$t<0$ 时恒为 0", fontsize=9, color="#333333")
    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-0.08, 1.15)
    ax.set_title("（a）因果：$h(t)=e^{-t}u(t)$", fontsize=10)

    ax = axes[1]
    ax.plot(t, np.where(t <= 0, np.exp(t), 0.0), color=SECONDARY, lw=1.8)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.text(-1.45, 1.14, "$t<0$ 已有响应：非因果", fontsize=9, color="#333333")
    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-0.08, 1.42)
    ax.set_title("（b）非因果：$h(t)=e^{t}u(-t)$", fontsize=10)

    ax = axes[2]
    t2 = np.linspace(0, 4, 800)
    h = np.exp(-t2)
    ax.plot(t2, h, color=PRIMARY, lw=1.8)
    ax.fill_between(t2, 0, h, color=PRIMARY, alpha=0.25)
    ax.text(1.3, 0.68, "阴影面积 $\\int|h|dt=1$", fontsize=9, color="#333333")
    ax.text(1.3, 0.48, "有限：稳定", fontsize=9, color=PRIMARY)
    ax.set_xlim(0, 4)
    ax.set_ylim(-0.08, 1.15)
    ax.set_title("（c）稳定：绝对面积有限", fontsize=10)

    ax = axes[3]
    t3 = np.linspace(0, 4, 800)
    h = np.exp(0.6 * t3)
    ax.plot(t3, h, color=SECONDARY, lw=1.8)
    ax.fill_between(t3, 0, h, color=SECONDARY, alpha=0.18)
    ax.text(0.1, 10.2, "面积随上限无限增大", fontsize=9, color="#333333")
    ax.text(0.1, 8.8, "输入有界，输出发散", fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 4)
    ax.set_ylim(-0.8, 12.0)
    ax.set_title("（d）不稳定：$h(t)=e^{0.6t}u(t)$", fontsize=10)

    for ax in axes:
        ax.set_xlabel("t (s)")
        ax.grid(True, ls="--")
    axes[0].set_ylabel("幅度")
    axes[2].set_ylabel("幅度")
    return save(fig, "1.33", "causal-stable", output_dir)


def _rc_impulse_step(output_dir: Path | None) -> Path:
    """RC 低通：上为归一化冲激响应 h(t)，下为归一化阶跃响应 y(t)，横轴以 τ 为单位。"""
    fig, axes = panel_grid(2, ncols=1, width=7.0, height=2.8)
    t = np.linspace(0, 5, 600)

    ax = axes[0]
    h = np.exp(-t)
    ax.plot(t, h, color=PRIMARY, lw=2.0)
    ax.fill_between(t, 0, h, color=PRIMARY, alpha=0.15)
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.plot([1], [np.exp(-1)], "o", color=PRIMARY)
    ax.annotate("$h(\\tau)=0.368/\\tau$", xy=(1, np.exp(-1)), xytext=(1.35, 0.5), fontsize=9,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(2.6, 0.66, "峰值 $1/\\tau$ 在 $t=0$，之后按 $e^{-t/\\tau}$ 衰减", fontsize=9, color="#333333")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("$h(t)$（归一化）")
    ax.set_title("（上）冲激响应：$h(t)=\\frac{1}{\\tau}e^{-t/\\tau}u(t)$", fontsize=10)

    ax = axes[1]
    y = 1 - np.exp(-t)
    ax.plot(t, y, color=SECONDARY, lw=2.0)
    ax.axhline(1, color=GREY, ls="--", lw=1.0)
    for k, v in ((1, 0.632), (3, 0.950), (5, 0.993)):
        ax.axvline(k, color=GREY, ls=":", lw=1.0)
        ax.plot([k], [v], "o", color=SECONDARY)
        if k < 5:
            ax.text(k + 0.06, v - 0.13, "$%d\\tau$：%.1f%%" % (k, 100 * v), fontsize=8.5, color=SECONDARY)
        else:
            ax.text(k - 0.06, v - 0.16, "$5\\tau$：99.3%%", fontsize=8.5, color=SECONDARY, ha="right")
    ax.text(1.4, 0.28, "每一点的斜率 = 上图同一点的 $h$ 值（$h=ds/dt$）", fontsize=9, color="#333333")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("时间（以 $\\tau$ 为单位）")
    ax.set_ylabel("$y(t)$（归一化）")
    ax.set_title("（下）阶跃响应：$y(t)=(1-e^{-t/\\tau})u(t)$", fontsize=10)

    for ax in axes:
        ax.grid(True, ls="--")
    return save(fig, "1.33", "rc-impulse-step", output_dir)


def _rc_step_numbers(output_dir: Path | None) -> Path:
    """算例数值：R=1 kΩ、C=1 μF、τ=1 ms，1 V 阶跃在 1/3/5 ms 处的输出。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    tau_ms = 1.0
    t = np.linspace(0, 6, 600)
    y = 1 - np.exp(-t / tau_ms)
    ax.plot(t, y, color=PRIMARY, lw=2.0, label="$y(t)=1-e^{-t/\\tau}$ (V)")
    ax.axhline(1, color=GREY, ls="--", lw=1.0)
    ax.text(5.95, 1.06, "终值 1 V", ha="right", fontsize=9, color="#555555")
    for k, v, dx, dy in ((1, 0.632, 10, -20), (3, 0.950, 10, -20), (5, 0.993, -78, 12)):
        ax.axvline(k, color=GREY, ls=":", lw=1.0)
        ax.plot([k], [v], "o", color=SECONDARY, ms=5)
        ax.annotate("%d ms：%.3f V" % (k, v), xy=(k, v), xytext=(dx, dy), textcoords="offset points",
                    fontsize=9, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(0.12, 1.09, "$\\tau=RC=1\\,\\mathrm{k\\Omega}\\times1\\,\\mu\\mathrm{F}=1\\,\\mathrm{ms}$",
            fontsize=9.5, color="#333333")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 1.2)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("输出电压 (V)")
    ax.set_title("RC 低通阶跃响应：1 V 输入、$\\tau=1$ ms，5τ 后达到 99.3%", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False)
    return save(fig, "1.33", "rc-step-numbers", output_dir)


def _square_harmonics(output_dir: Path | None) -> Path:
    """方波只含奇次谐波：前 1/3/5 次谐波叠加逼近与奇次谐波幅度谱。"""
    fig, axes = panel_grid(2, width=4.6, height=3.5)
    t = np.linspace(0.001, 1.999, 2000)

    ax = axes[0]
    ax.plot(t, np.sign(np.sin(2 * np.pi * t)), color=GREY, lw=2.0, label="方波")
    for kmax, c, lab in ((1, PRIMARY, "前 1 项（基波）"), (3, SKY, "加 3 次谐波"), (5, SECONDARY, "加 5 次谐波")):
        ks = np.arange(1, kmax + 1, 2)
        y = sum(4 / (np.pi * kk) * np.sin(2 * np.pi * kk * t) for kk in ks)
        ax.plot(t, y, color=c, lw=1.4, label=lab)
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.75, 2.25)
    ax.set_xlabel("时间 t（周期 $T_0=1$ s）")
    ax.set_ylabel("幅度")
    ax.set_title("（a）奇次谐波叠加逼近方波", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.5, ncol=2)

    ax = axes[1]
    k = np.arange(1, 10, 2)
    amp = 4 / (np.pi * k)
    ax.vlines(k, 0, amp, color=SECONDARY, lw=1.6)
    ax.plot(k, amp, "o", color=SECONDARY, ms=5)
    ax.set_xticks(np.arange(1, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.55)
    ax.text(1.0, 1.4, "幅度 $4/(k\\pi)$，偶次谐波为 0", fontsize=9, color="#333333")
    ax.set_xlabel("谐波次数 k（只出现在奇数）")
    ax.set_ylabel("正弦分量幅度")
    ax.set_title("（b）幅度谱：只有奇次", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "1.33", "square-odd-harmonics", output_dir)


def _rect_sinc_pair(output_dir: Path | None) -> Path:
    """矩形脉冲（宽 T=1 ms）与 sinc 频谱的第一零点 1/T。"""
    fig, axes = panel_grid(2, width=4.6, height=3.4)
    t = np.linspace(-1.6, 1.6, 1600)

    ax = axes[0]
    ax.plot(t, np.where(np.abs(t) <= 0.5, 1.0, 0.0), color=PRIMARY, lw=1.8)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.1, 1.28)
    ax.text(-1.5, 1.1, "宽 $T=1$ ms、高 1：时域越窄", fontsize=9, color="#333333")
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("幅度")
    ax.set_title("（a）时域：矩形脉冲", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    f = np.linspace(-4, 4, 2000)
    ax.plot(f, np.abs(np.sinc(f)), color=SECONDARY, lw=1.8)
    for z in (-2, -1, 1, 2):
        ax.axvline(z, color=GREY, ls=":", lw=0.9)
    ax.text(1.1, 0.55, "第一零点 $1/T=1$ kHz", fontsize=9, color="#333333")
    ax.set_xlim(-4, 4)
    ax.set_ylim(-0.08, 1.22)
    ax.set_xlabel("频率 (kHz)")
    ax.set_ylabel("$|X|/|X(0)|$")
    ax.set_title("（b）频域：sinc 形，频域越宽", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "1.33", "rect-sinc-pair", output_dir)


def _s_plane_roc(output_dir: Path | None) -> Path:
    """拉普拉斯变换的收敛域：x(t)=e^{-at}u(t)、a=1 时 ROC 为 σ>-1。"""
    fig, (ax,) = panel_grid(1, width=6.2, height=4.2)
    pole_zero(ax, poles=[(-1, 0)], xlim=(-3.2, 2.4), ylim=(-2.2, 2.2),
              labels=[((-1, 0), "$s=-a$")], title="收敛域：极点左侧发散，右侧收敛")
    ax.axvspan(-1, 2.4, color=SKY, alpha=0.18, zorder=0)
    ax.text(0.3, 1.55, "收敛域 $\\sigma>-a$（阴影）", fontsize=10, color=PRIMARY)
    ax.text(0.15, -1.35, "虚轴（$\\sigma=0$）：\n傅里叶变换只看这条线", fontsize=8.5, color="#333333", va="top")
    return save(fig, "1.33", "s-plane-roc", output_dir)


def _pole_stability(output_dir: Path | None) -> Path:
    """极点实部决定稳定性：左半平面衰减、虚轴上等幅、右半平面发散。"""
    fig, axes = panel_grid(2, width=4.6, height=3.6)

    ax = axes[0]
    ax.axvspan(-2.2, 0, color=GREEN, alpha=0.12)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for sig, c in ((-0.5, GREEN), (0.0, ORANGE), (0.25, SECONDARY)):
        ax.plot([sig, sig], [-1, 1], "x", color=c, ms=9, mew=2.0)
    ax.text(-0.5, 1.22, "稳定", ha="center", fontsize=9, color=GREEN)
    ax.text(0.0, 1.5, "临界", ha="center", fontsize=9, color=ORANGE)
    ax.text(0.25, 1.22, "不稳定", ha="left", fontsize=9, color=SECONDARY)
    ax.text(-2.1, -1.8, "阴影：左半平面 = 稳定区", fontsize=8.5, color=GREEN)
    ax.set_xlim(-2.2, 1.6)
    ax.set_ylim(-2.0, 1.9)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("（a）极点位置：一对共轭极点", fontsize=10)
    ax.grid(True, ls=":")

    ax = axes[1]
    t = np.linspace(0, 6, 800)
    for sig, c, lab in ((-0.5, GREEN, "$\\sigma=-0.5$"), (0.0, ORANGE, "$\\sigma=0$"), (0.25, SECONDARY, "$\\sigma=+0.25$")):
        ax.plot(t, np.exp(sig * t) * np.sin(t), color=c, lw=1.5, label=lab)
    ax.set_xlim(0, 6)
    ax.set_ylim(-2.6, 5.2)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("冲激响应 $h(t)$")
    ax.set_title("（b）响应包络：$e^{\\sigma t}$ 决定收敛或发散", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=8.5)
    return save(fig, "1.33", "pole-stability", output_dir)


def _second_order_step(output_dir: Path | None) -> Path:
    """H(s)=wn^2/(s^2+2*zeta*wn*s+wn^2)、wn=1 时不同阻尼比的阶跃响应。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    wn = 1.0
    t = np.linspace(0, 14, 1400)
    ax.axhline(1, color=GREY, ls="--", lw=1.0)
    ax.text(0.2, 1.05, "终值 1", ha="left", fontsize=9, color="#555555")
    cases = [(0.2, SECONDARY, "欠阻尼 $\\zeta=0.2$"), (0.5, PRIMARY, "欠阻尼 $\\zeta=0.5$"),
             (1.0, SKY, "临界阻尼 $\\zeta=1$"), (2.0, GREEN, "过阻尼 $\\zeta=2$")]
    peaks = {}
    for z, c, lab in cases:
        if z < 1:
            wd = wn * np.sqrt(1 - z * z)
            phi = np.arccos(z)
            y = 1 - np.exp(-z * wn * t) / np.sqrt(1 - z * z) * np.sin(wd * t + phi)
            tp = np.pi / wd
            peaks[z] = (tp, 1 + np.exp(-z * wn * tp))
        elif z == 1:
            y = 1 - (1 + wn * t) * np.exp(-wn * t)
        else:
            r = np.sqrt(z * z - 1)
            p1, p2 = -z * wn + wn * r, -z * wn - wn * r
            y = 1 + (p2 * np.exp(p1 * t) - p1 * np.exp(p2 * t)) / (p1 - p2)
        ax.plot(t, y, color=c, lw=1.8, label=lab)
    tp, mp = peaks[0.2]
    ax.annotate("过冲 52.7%", xy=(tp, mp), xytext=(tp + 1.4, 1.6), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    tp5, mp5 = peaks[0.5]
    ax.annotate("过冲 16.3%", xy=(tp5, mp5), xytext=(tp5 + 1.6, 1.32), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 1.78)
    ax.set_xlabel("时间（以 $1/\\omega_n$ 为单位）")
    ax.set_ylabel("输出 $y(t)$")
    ax.set_title("二阶系统阶跃响应：阻尼比 ζ 越小，过冲越大、振铃越久", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    return save(fig, "1.33", "second-order-step", output_dir)


def _sampling_time(output_dir: Path | None) -> Path:
    """理想采样：f0=1 kHz、fs=8 kHz（Ts=0.125 ms）的连续波形与采样值。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.5)
    f0, fs = 1.0, 8.0
    ts = 1 / fs
    t = np.linspace(0, 1.25, 1500)
    ax.plot(t, np.sin(2 * np.pi * f0 * t), color=PRIMARY, lw=1.8, label="连续信号 $x(t)$")
    n = np.arange(0, int(1.25 / ts) + 1)
    vals = np.sin(2 * np.pi * f0 * n * ts)
    ax.vlines(n * ts, 0, vals, color=ORANGE, lw=1.2)
    ax.plot(n * ts, vals, "o", color=ORANGE, ms=5, label="采样值 $x[n]=x(nT_s)$")
    ax.annotate("", xy=(ts, 1.28), xytext=(2 * ts, 1.28),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(1.5 * ts, 1.32, "$T_s=0.125$ ms", ha="center", fontsize=9, color="#333333")
    ax.set_xlim(0, 1.25)
    ax.set_ylim(-1.45, 1.58)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("幅度")
    ax.set_title("理想采样：只在 $nT_s$ 时刻取值（$f_0=1$ kHz，$f_s=8$ kHz）", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    return save(fig, "1.33", "sampling-time", output_dir)


def _nyquist_alias(output_dir: Path | None) -> Path:
    """原频谱与以 fs 为周期搬移的副本：fs 够大不重叠，fs 太小重叠成混叠。"""
    fig, axes = panel_grid(2, width=4.6, height=3.5)
    fmax = 1.0

    def tri(f, fc):
        return np.clip(1 - np.abs(f - fc) / fmax, 0, 1)

    f = np.linspace(-6, 6, 4000)
    for ax, fs, title in (
        (axes[0], 4.0, "（a）$f_s=4$ kHz，大于 $2f_{max}$：副本分开"),
        (axes[1], 1.5, "（b）$f_s=1.5$ kHz，小于 $2f_{max}$：副本重叠"),
    ):
        total = np.zeros_like(f)
        for k in range(-4, 5):
            total += tri(f, k * fs)
        ax.plot(f, total, color=PRIMARY, lw=1.8, label="叠加后的频谱")
        ax.plot(f, tri(f, 0), color=GREY, lw=1.2, ls="--", label="原频谱")
        ax.axvline(fs / 2, color=ORANGE, ls=":", lw=1.2)
        ax.axvline(-fs / 2, color=ORANGE, ls=":", lw=1.2)
        ax.text(fs / 2 + 0.15, 1.15, "$f_s/2$", fontsize=9, color=ORANGE)
        ax.set_xlim(-6, 6)
        ax.set_ylim(0, 1.85)
        ax.set_xlabel("频率 (kHz)")
        ax.set_ylabel("频谱幅度（归一化）")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")
    axes[1].axvspan(0.5, 1.0, color=SECONDARY, alpha=0.25)
    axes[1].axvspan(-1.0, -0.5, color=SECONDARY, alpha=0.25)
    axes[1].annotate("混叠区", xy=(0.75, 0.52), xytext=(2.2, 1.2), fontsize=9, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axes[0].legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "1.33", "nyquist-alias", output_dir)


def _reconstruction(output_dir: Path | None) -> Path:
    """sinc 插值重建与零阶保持阶梯对比（x(t)=sin 2πt，Ts=0.25 s）。"""
    fig, axes = panel_grid(2, width=4.6, height=3.5)
    ts = 0.25
    t = np.linspace(0, 1.5, 1500)
    x = np.sin(2 * np.pi * t)
    n = np.arange(0, 7)
    xs = np.sin(2 * np.pi * n * ts)
    ks = np.arange(-4, 11)
    xk = np.sin(2 * np.pi * ks * ts)
    recon = sum(xk[i] * np.sinc((t - ks[i] * ts) / ts) for i in range(len(ks)))

    ax = axes[0]
    for k in n:
        ax.plot(t, xs[k] * np.sinc((t - k * ts) / ts), color=GREY, lw=0.8, alpha=0.7)
    ax.plot(t, x, color=PRIMARY, lw=2.2, label="原信号")
    ax.plot(t, recon, color=GREEN, lw=1.4, ls="--", label="sinc 插值")
    ax.plot(n * ts, xs, "o", color=SECONDARY, ms=5, label="采样点")
    ax.set_xlim(0, 1.5)
    ax.set_ylim(-1.4, 1.5)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅度")
    ax.set_title("（a）sinc 插值：平滑还原", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=3)

    ax = axes[1]
    edges = np.arange(0, 1.75 + ts, ts)
    ax.plot(t, x, color=GREY, lw=1.4, ls="--", label="原信号")
    ax.step(edges, np.sin(2 * np.pi * edges), where="post", color=SECONDARY, lw=1.8, label="零阶保持")
    ax.set_xlim(0, 1.5)
    ax.set_ylim(-1.4, 1.5)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅度")
    ax.set_title("（b）零阶保持：阶梯输出，需重建滤波", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    return save(fig, "1.33", "reconstruction-sinc-zoh", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _convolution(output_dir),
        _lti_block(output_dir),
        _energy_power(output_dir),
        _signal_ops(output_dir),
        _step_impulse(output_dir),
        _causal_stable(output_dir),
        _rc_impulse_step(output_dir),
        _rc_step_numbers(output_dir),
        _square_harmonics(output_dir),
        _rect_sinc_pair(output_dir),
        _s_plane_roc(output_dir),
        _pole_stability(output_dir),
        _second_order_step(output_dir),
        _sampling_time(output_dir),
        _nyquist_alias(output_dir),
        _reconstruction(output_dir),
    ]
