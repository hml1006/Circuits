"""5.16 数字基带传输：升余弦脉冲的无 ISI 抽样与眼图。"""

from pathlib import Path

import numpy as np

from common import (
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.16"]


def _rc_pulse(t, alpha, ts=1.0):
    t = np.asarray(t, dtype=float)
    den = 1.0 - (2.0 * alpha * t / ts) ** 2
    num = np.sinc(t / ts) * np.cos(np.pi * alpha * t / ts)
    out = np.empty_like(t)
    mask = np.abs(den) > 1e-6
    out[mask] = num[mask] / den[mask]
    out[~mask] = np.pi / 4.0 * np.sinc(1.0 / (2.0 * alpha))
    return out


def _isi_eye(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.8))

    ax = axes[0]
    ts = 1.0
    alpha = 0.35
    t = np.linspace(-3.0, 3.0, 1600)
    for shift, color, label in [(-1, OKABE_ITO["grey"], "$a_{n-1}$"),
                                (0, PRIMARY, "$a_n$"),
                                (1, OKABE_ITO["grey"], "$a_{n+1}$")]:
        ax.plot(t, _rc_pulse(t - shift, alpha, ts), color=color,
                linewidth=1.6, label=label)
    ax.axvline(0, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.plot([0], [_rc_pulse(np.array([0.0]), alpha, ts)[0]], "o",
            color=SECONDARY, markersize=6)
    ax.plot([0, 0], [0, 0], "o", color=SECONDARY, markersize=6)
    ax.annotate("当前码元抽样点", xy=(0, 1.0), xytext=(0.35, 1.25),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY))
    ax.annotate("相邻脉冲在此恰好过零\n→ 无码间串扰",
                xy=(-0.98, 0.02), xytext=(-2.9, -0.55), fontsize=9,
                color=OKABE_ITO["blue"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["blue"]))
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-0.75, 1.45)
    ax.set_xlabel("时间（单位：$T_s$）")
    ax.set_ylabel("幅度")
    ax.set_title("升余弦脉冲：在 $kT_s$ 抽样时邻码为零")
    ax.legend(frameon=False, loc="lower right", ncol=3)
    ax.grid(True, linestyle="--")

    ax = axes[1]
    rng = np.random.default_rng(3)
    os = 16
    nsym = 320
    sym = rng.choice([-1.0, 1.0], size=nsym)
    up = np.zeros(nsym * os)
    up[::os] = sym
    k = np.arange(-4 * os, 4 * os + 1)
    h = _rc_pulse(k / os, alpha, ts=1.0)
    y = np.convolve(up, h, mode="same")
    y = y + rng.normal(0, 0.10, size=y.size)

    seg = np.arange(-os, os + 1)
    xx = seg / os
    for center in range(6 * os, (nsym - 6) * os, 3 * os):
        ax.plot(xx, y[center + seg], color=PRIMARY, linewidth=0.7,
                alpha=0.22)
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.axvline(0, color=SECONDARY, linewidth=0.9, linestyle="--")
    ax.annotate("", xy=(0, 0.78), xytext=(0, -0.78),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY,
                                linewidth=1.2))
    ax.text(0.06, 0.0, "眼高\n（噪声裕量）", fontsize=9, color=SECONDARY,
            va="center")
    ax.annotate("", xy=(-0.55, 1.15), xytext=(0.55, 1.15),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["blue"]))
    ax.text(0.0, 1.22, "眼宽（定时裕量）", ha="center", fontsize=9,
            color=OKABE_ITO["blue"])
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1.45, 1.45)
    ax.set_xlabel("时间（单位：$T_s$）")
    ax.set_ylabel("抽样值")
    ax.set_title("眼图：多段波形叠加，张开越大越抗噪")
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.16", "isi-eyediagram", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.16）：按图解清单补齐公式配图
# ---------------------------------------------------------------------------

import math

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, point, save


def _baseband_waveforms(output_dir: Path | None = None) -> Path:
    """比特 10110 经矩形 NRZ、50% RZ、升余弦脉冲成型后的 s(t) 与 |G(f)|^2。"""
    fig, axes = panel_grid(6, ncols=2, width=4.4, height=2.0)
    bits = [1, 0, 1, 1, 0]
    amps = np.array([1.0 if b else -1.0 for b in bits])
    centers = np.arange(len(bits)) + 0.5
    t = np.linspace(-0.25, 5.25, 2400)

    def rect_s(duty: float) -> np.ndarray:
        s = np.zeros_like(t)
        for k, ak in enumerate(amps):
            t0 = k + (1.0 - duty) / 2.0
            t1 = k + (1.0 + duty) / 2.0
            s = np.where((t >= t0) & (t < t1), ak, s)
        return s

    s_rc = np.zeros_like(t)
    for ak, c in zip(amps, centers):
        s_rc += ak * _rc_pulse(t - c, 0.5, 1.0)

    f = np.linspace(-2.5, 2.5, 1600)

    def rc_spec(fv: np.ndarray, alpha: float = 0.5) -> np.ndarray:
        af = np.abs(fv)
        flat = (1.0 - alpha) / 2.0
        edge = (1.0 + alpha) / 2.0
        h = np.zeros_like(af)
        h[af <= flat] = 1.0
        mid = (af > flat) & (af <= edge)
        h[mid] = 0.5 * (1.0 + np.cos(np.pi / alpha * (af[mid] - flat)))
        return h

    rows = [
        ("矩形 NRZ（占满 $T_s$）", rect_s(1.0), np.sinc(f) ** 2,
         "矩形 NRZ 频谱：主瓣宽 $2/T_s$", "主瓣到 $1/T_s$"),
        ("50% RZ（占半周期）", rect_s(0.5), 0.25 * np.sinc(0.5 * f) ** 2,
         "RZ 频谱：主瓣宽 $4/T_s$，峰值仅 0.25", "主瓣到 $2/T_s$"),
        ("升余弦（$\\alpha=0.5$）", s_rc, rc_spec(f) ** 2,
         "升余弦频谱：平滑滚降到 0", "带宽 $0.75/T_s$"),
    ]
    for i, (name, s_t, spec, spec_title, note) in enumerate(rows):
        ax_t, ax_f = axes[2 * i], axes[2 * i + 1]
        ax_t.axhline(0, color=GREY, lw=0.8)
        for k in range(len(bits) + 1):
            ax_t.axvline(k, color=GREY, ls=":", lw=0.8)
        ax_t.plot(t, s_t, color=PRIMARY, lw=1.7)
        for c, ak in zip(centers, amps):
            ax_t.plot([c], [ak], "o", color=SECONDARY, ms=4)
        ax_t.set_xlim(-0.25, 5.25)
        ax_t.set_ylim(-1.45, 1.45)
        ax_t.set_yticks([-1, 0, 1])
        ax_t.set_xlabel("时间（单位：$T_s$）", fontsize=9)
        ax_t.set_ylabel("s(t)", fontsize=9)
        ax_t.set_title("时域：" + name, fontsize=10)
        ax_t.grid(True, ls="--")

        ax_f.plot(f, spec, color=PRIMARY, lw=1.7)
        ax_f.fill_between(f, 0, spec, color=PRIMARY, alpha=0.12, lw=0)
        ax_f.axvline(0, color=GREY, ls=":", lw=0.8)
        ax_f.set_xlim(-2.5, 2.5)
        ax_f.set_ylim(-0.05, 1.15)
        ax_f.set_xlabel("归一化频率 $f T_s$", fontsize=9)
        ax_f.set_ylabel("$|G(f)|^2$", fontsize=9)
        ax_f.set_title(spec_title, fontsize=10)
        ax_f.grid(True, ls="--")
        ax_f.text(0.02, 0.92, note, transform=ax_f.transAxes, fontsize=8.5,
                  color="#333333", va="top")
    axes[0].set_title("时域：矩形 NRZ（比特 10110）", fontsize=10)
    return save(fig, "5.16", "baseband-waveforms", output_dir)


def _matched_filter(output_dir: Path | None = None) -> Path:
    """匹配滤波：g(t) 与 h(t)=g(T_s-t) 时间反转、输出在 t=T_s 达峰，以及等价相关器。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    ts = 1.0
    # 不对称脉冲：前半幅 1.0、后半幅 0.4，方便看出时间反转。
    t = np.linspace(0, 2.0, 2001)
    g = np.where(t <= 0.5, 1.0, np.where(t <= 1.0, 0.4, 0.0))
    h = np.where((t >= 0.0) & (t < 0.5), 0.4, np.where((t >= 0.5) & (t <= 1.0), 1.0, 0.0))
    dt = t[1] - t[0]
    y = np.convolve(g, h) * dt
    ty = np.arange(y.size) * dt
    energy = np.sum(g ** 2) * dt
    ax1.plot(t[t <= 1.0], g[t <= 1.0], color=PRIMARY, lw=2.0)
    ax1.plot(t[t <= 1.0], h[t <= 1.0], color=SECONDARY, lw=1.8, ls="--")
    ax1.plot(ty, y, color=GREEN, lw=2.0)
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0], [energy], "o", color=GREEN, ms=6)
    ax1.annotate("$t=T_s$ 时达峰\n$E=\\int g^2 dt=0.58$",
                 xy=(1.0, energy), xytext=(1.08, 0.78), fontsize=8.5, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.text(0.03, 1.34, "时间反转：$g(t)$ 前高后低，$h(t)$ 前低后高", fontsize=8.5,
             color="#333333")
    ax1.annotate("", xy=(0.25, 1.02), xytext=(0.25, 1.28),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("", xy=(0.75, 0.43), xytext=(0.75, 1.28),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.28, 1.05, "$g(t)$", fontsize=9, color=PRIMARY)
    ax1.text(0.78, 0.28, "$h(t)=g(T_s-t)$", fontsize=8.5, color=SECONDARY)
    ax1.text(1.45, 0.33, "$y(t)$", fontsize=9, color=GREEN)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.set_xlim(-0.05, 2.05)
    ax1.set_ylim(-0.15, 1.5)
    ax1.set_xlabel("时间（单位：$T_s$）")
    ax1.set_ylabel("幅度")
    ax1.set_title("匹配滤波：倒放脉冲去对准回波", fontsize=10)
    ax1.grid(True, ls="--")

    ax2.set_xlim(0, 11.2)
    ax2.set_ylim(0, 5.2)
    ax2.axis("off")

    def box(x0, y0, w, h_, label):
        ax2.add_patch(FancyBboxPatch((x0, y0), w, h_, boxstyle="round,pad=0.08",
                                     fc="#EAF2F8", ec=PRIMARY, lw=1.2))
        ax2.text(x0 + w / 2, y0 + h_ / 2, label, ha="center", va="center", fontsize=9.5)

    def arr(p0, p1, color="#333333"):
        ax2.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12,
                                      color=color, lw=1.3))

    box(1.7, 2.7, 1.3, 0.9, "$\\times$")
    box(4.0, 2.7, 2.5, 0.9, "$\\int_0^{T_s}(\\cdot)\\,dt$")
    box(7.4, 2.7, 2.2, 0.9, "抽样判决\n$t=T_s$")
    ax2.text(0.25, 3.15, "$r(t)$", fontsize=10, va="center")
    arr((0.95, 3.15), (1.7, 3.15))
    arr((3.0, 3.15), (4.0, 3.15))
    arr((6.5, 3.15), (7.4, 3.15))
    arr((9.6, 3.15), (10.2, 3.15))
    ax2.text(10.3, 3.15, "判决", fontsize=9, va="center")
    ax2.text(2.35, 1.4, "本地波形\n$g(t)$", ha="center", va="center", fontsize=9,
             color=SECONDARY)
    arr((2.35, 1.85), (2.35, 2.7), color=SECONDARY)
    ax2.text(5.2, 1.4, "相关器：与匹配滤波\n在 $t=T_s$ 输出相同",
             ha="center", va="center", fontsize=8.5, color="#333333")
    ax2.set_title("等价实现：先相乘再积分", fontsize=10)
    return save(fig, "5.16", "matched-filter", output_dir)


def _optimal_decision(output_dir: Path | None = None) -> Path:
    """最佳判决：两个高斯 PDF 重叠 + 误码率随 E_b/N_0 曲线。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    a_amp, ratio = 1.0, 1.5
    sigma = a_amp / ratio
    x = np.linspace(-3.2, 3.2, 800)

    def gauss(mu: float, s: float) -> np.ndarray:
        return np.exp(-((x - mu) ** 2) / (2 * s ** 2)) / (s * np.sqrt(2 * np.pi))

    p0, p1 = gauss(-a_amp, sigma), gauss(a_amp, sigma)
    ax1.plot(x, p0, color=PRIMARY, lw=1.9)
    ax1.plot(x, p1, color=SECONDARY, lw=1.9)
    m0 = x >= 0
    ax1.fill_between(x[m0], 0, p0[m0], color=PRIMARY, alpha=0.45, lw=0)
    m1 = x <= 0
    ax1.fill_between(x[m1], 0, p1[m1], color=SECONDARY, alpha=0.45, lw=0)
    ax1.axvline(0, color="#333333", ls="--", lw=1.2)
    ax1.text(0.0, 0.83, "判决门限 0", ha="center", fontsize=9, color="#333333")
    ax1.text(-a_amp, 0.7, "发 0 的分布", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(a_amp, 0.7, "发 1 的分布", ha="center", fontsize=9, color=SECONDARY)
    ax1.annotate("阴影 = 误判概率\n$P_e=Q(1.5)\\approx 0.067$", xy=(0.45, 0.16),
                 xytext=(1.5, 0.52), fontsize=8.5, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_xlim(-3.2, 3.2)
    ax1.set_ylim(0, 0.95)
    ax1.set_xlabel("抽样值（归一化）")
    ax1.set_ylabel("概率密度")
    ax1.set_title("$A/\\sigma=1.5$：两个分布的交叠", fontsize=10)
    ax1.grid(True, ls="--")

    def qfunc(v: np.ndarray) -> np.ndarray:
        return np.array([0.5 * math.erfc(float(z) / math.sqrt(2.0)) for z in np.atleast_1d(v)])

    db = np.linspace(0, 12, 400)
    lin = 10 ** (db / 10.0)
    pe_bi = qfunc(np.sqrt(2.0 * lin))
    pe_uni = qfunc(np.sqrt(lin))
    ax2.semilogy(db, pe_bi, color=PRIMARY, lw=1.9, label="双极性：$Q(\\sqrt{2E_b/N_0})$")
    ax2.semilogy(db, pe_uni, color=ORANGE, lw=1.6, ls="--",
                 label="单极性：$Q(\\sqrt{E_b/N_0})$")
    for d0 in (4, 8, 10):
        v = float(qfunc(np.sqrt(2.0 * 10 ** (d0 / 10.0)))[0])
        ax2.plot([d0], [v], "o", color=PRIMARY, ms=4)
        off = (-44, -12) if d0 == 4 else (5, 5)
        ax2.annotate("%.1e" % v, xy=(d0, v), xytext=off, textcoords="offset points",
                     fontsize=8, color=PRIMARY)
    ax2.axhline(1e-3, color=GREY, ls=":", lw=1.0)
    ax2.annotate("", xy=(6.8, 1e-3), xytext=(9.8, 1e-3),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax2.text(8.3, 1.8e-3, "约 3 dB", ha="center", fontsize=9, color=GREEN)
    from matplotlib.ticker import NullFormatter
    ax2.set_xlim(0, 12)
    ax2.set_ylim(1e-7, 1.0)
    yticks = [1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0]
    ax2.set_yticks(yticks)
    ax2.set_yticklabels(["1e-7", "1e-6", "1e-5", "1e-4", "1e-3", "1e-2", "1e-1", "1"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("$E_b/N_0$（dB）")
    ax2.set_ylabel("误码率 $P_e$")
    ax2.set_title("信噪比越高，误码率按指数下降", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, loc="lower left", fontsize=8)
    return save(fig, "5.16", "optimal-decision", output_dir)


def _isi_pulse(output_dir: Path | None = None) -> Path:
    """码间串扰：非奈奎斯特脉冲拖尾使抽样值偏离；升余弦脉冲在 kT_s 过零。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    ts = 1.0
    t = np.linspace(-2.6, 2.6, 2000)
    # 左图：指数拖尾脉冲 exp(-|t|/tau)，三码元 +1,-1,+1 叠加，中心抽样被邻码抬高。
    tau = 0.6
    seq = [(-1.0, 1.0), (0.0, -1.0), (1.0, 1.0)]
    total = np.zeros_like(t)
    for n, ak in seq:
        comp = ak * np.exp(-np.abs(t - n) / tau)
        total += comp
        ax1.plot(t, comp, color=GREY, lw=1.0, ls="--", alpha=0.9)
    tail = float(np.exp(-1.0 / tau))
    ax1.plot(t, total, color=PRIMARY, lw=2.1, label="叠加后的 $r(t)$")
    for n, ak in seq:
        ax1.plot([n], [ak], "o", color=GREY, ms=4)
    sample0 = float(total[np.argmin(np.abs(t))])
    ax1.plot([0.0], [sample0], "o", color=SECONDARY, ms=7)
    ax1.annotate("抽样值 = -1 + 2$\\times$%.3f = %.2f\nISI 项 %.2f" % (tail, sample0, 2 * tail),
                 xy=(0.0, sample0), xytext=(0.35, -1.25), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([-1.0], [tail], "o", color=ORANGE, ms=5)
    ax1.annotate("单脉冲拖尾 %.3f $\\neq$ 0" % tail, xy=(-1.0, tail), xytext=(-2.45, 1.18),
                 fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, ls=":", lw=0.8)
    ax1.set_xlim(-2.5, 2.5)
    ax1.set_ylim(-1.55, 1.45)
    ax1.set_xlabel("时间（单位：$T_s$）")
    ax1.set_ylabel("幅度")
    ax1.set_title("非奈奎斯特脉冲：拖尾糊到邻居", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=8.5)

    # 右图：升余弦 alpha=0.5 脉冲，三码元 +1,-1,+1，在每个 kT_s 恰好只留本码元。
    alpha = 0.5
    total_rc = np.zeros_like(t)
    for n, ak in seq:
        comp = ak * _rc_pulse(t - n, alpha, ts)
        total_rc += comp
        ax2.plot(t, comp, color=SKY, lw=1.0, ls="--", alpha=0.9)
    ax2.plot(t, total_rc, color=PRIMARY, lw=2.1, label="叠加后的 $r(t)$")
    for n, ak in seq:
        ax2.plot([n], [ak], "o", color=SECONDARY, ms=6)
    ax2.axhline(0, color=GREY, lw=0.8)
    for n in (-2, -1, 0, 1, 2):
        ax2.axvline(n, color=GREY, ls=":", lw=0.8)
    ax2.annotate("邻脉冲在此为 0\n抽样仍是干净的 $+1,-1,+1$", xy=(-0.98, 0.0),
                 xytext=(-2.45, -0.75), fontsize=8.5, color=OKABE_ITO["blue"],
                 arrowprops=dict(arrowstyle="->", color=OKABE_ITO["blue"], lw=0.9))
    ax2.set_xlim(-2.5, 2.5)
    ax2.set_ylim(-1.55, 1.45)
    ax2.set_xlabel("时间（单位：$T_s$）")
    ax2.set_ylabel("幅度")
    ax2.set_title("升余弦脉冲：在 $kT_s$ 恰好过零", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8.5)
    return save(fig, "5.16", "isi-pulse", output_dir)


def _nyquist_fold(output_dir: Path | None = None) -> Path:
    """奈奎斯特准则：H(f) 按 1/T_s 平移的副本叠加，折叠和恒为 T_s。"""
    fig, axes = panel_grid(4, ncols=2, width=4.6, height=2.7)
    alpha = 0.5

    def h_rect(fv: np.ndarray) -> np.ndarray:
        return (np.abs(fv) <= 0.5).astype(float)

    def h_rc(fv: np.ndarray) -> np.ndarray:
        af = np.abs(fv)
        flat, edge = (1.0 - alpha) / 2.0, (1.0 + alpha) / 2.0
        h = np.zeros_like(af)
        h[af <= flat] = 1.0
        mid = (af > flat) & (af <= edge)
        h[mid] = 0.5 * (1.0 + np.cos(np.pi / alpha * (af[mid] - flat)))
        return h

    f = np.linspace(-1.5, 1.5, 1600)
    for col, (hfn, title) in enumerate([(h_rect, "理想矩形 $H(f)$（不可实现）"),
                                         (h_rc, "升余弦 $H(f)$，$\\alpha=0.5$（可实现）")]):
        ax = axes[col]
        ax.plot(f, hfn(f), color=PRIMARY, lw=2.0)
        ax.plot(f, hfn(f + 1.0), color=SKY, lw=1.4, ls="--")
        ax.plot(f, hfn(f - 1.0), color=ORANGE, lw=1.4, ls="--")
        ax.text(0.0, 1.12, "$H(f)$", ha="center", fontsize=8.5, color=PRIMARY)
        ax.text(-1.0, 1.12, "$H(f+1/T_s)$", ha="center", fontsize=8, color=SKY)
        ax.text(1.0, 1.12, "$H(f-1/T_s)$", ha="center", fontsize=8, color=ORANGE)
        ax.axvline(0.5, color=GREY, ls=":", lw=0.9)
        ax.axvline(-0.5, color=GREY, ls=":", lw=0.9)
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-0.05, 1.4)
        ax.set_xlabel("$f T_s$")
        ax.set_ylabel("$H(f)/T_s$")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")

    ff = np.linspace(-0.5, 0.5, 1200)
    for col, (hfn, title) in enumerate([(h_rect, "折叠和 = $T_s$：平坦"),
                                         (h_rc, "折叠和 = $T_s$：互补拼接仍平坦")]):
        ax = axes[2 + col]
        folded = hfn(ff) + hfn(ff + 1.0) + hfn(ff - 1.0)
        ax.plot(ff, folded, color=GREEN, lw=2.2)
        ax.axhline(1.0, color=GREY, ls="--", lw=1.0)
        ax.text(-0.47, 1.08, "目标高度 $T_s$", fontsize=8.5, color="#333333")
        if col == 1:
            ax.text(-0.47, 1.22, "滚降段正好互补拼接", fontsize=8.5, color=GREEN)
        ax.set_xlim(-0.5, 0.5)
        ax.set_ylim(-0.05, 1.45)
        ax.set_xlabel("$f T_s$（折叠区间 $|f|\\leq 1/(2T_s)$）")
        ax.set_ylabel("折叠和 / $T_s$")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")
    return save(fig, "5.16", "nyquist-fold", output_dir)


def _rc_time(output_dir: Path | None = None) -> Path:
    """升余弦时域脉冲：alpha=0/0.5/1 都在 kT_s 过零，alpha 越大拖尾衰减越快。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    def rcp(tv: np.ndarray, alpha: float) -> np.ndarray:
        if alpha == 0.0:
            return np.sinc(tv)
        return _rc_pulse(tv, alpha, 1.0)

    t = np.linspace(-4, 4, 4001)
    for alpha, color, lab in [(0.0, PRIMARY, "$\\alpha=0$（sinc）"),
                              (0.5, SECONDARY, "$\\alpha=0.5$"),
                              (1.0, GREEN, "$\\alpha=1$")]:
        ax1.plot(t, rcp(t, alpha), color=color, lw=1.7, label=lab)
    for k in range(-3, 4):
        ax1.plot([k], [0], "o", color="#333333", ms=4)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.annotate("所有 $\\alpha$ 都在 $kT_s$ 过零", xy=(2.0, 0.0), xytext=(1.2, 0.55),
                 fontsize=9, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_xlim(-4, 4)
    ax1.set_ylim(-0.55, 1.15)
    ax1.set_xlabel("时间（单位：$T_s$）")
    ax1.set_ylabel("脉冲幅度 $g(t)$")
    ax1.set_title("时域脉冲：过零点都在整数 $kT_s$", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=8.5)

    tt = np.linspace(1.05, 5.0, 1200)
    for alpha, color, lab in [(0.0, PRIMARY, "$\\alpha=0$：按 $1/t$ 慢衰减"),
                              (0.5, SECONDARY, "$\\alpha=0.5$"),
                              (1.0, GREEN, "$\\alpha=1$：最快")]:
        g = np.abs(rcp(tt, alpha))
        g = np.where(g < 1e-4, np.nan, g)
        ax2.semilogy(tt, g, color=color, lw=1.7, label=lab)
    from matplotlib.ticker import NullFormatter
    ax2.set_xlim(1.0, 5.0)
    ax2.set_ylim(1e-4, 0.5)
    ax2.set_yticks([1e-4, 1e-3, 1e-2, 1e-1])
    ax2.set_yticklabels(["1e-4", "1e-3", "1e-2", "1e-1"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("时间（单位：$T_s$）")
    ax2.set_ylabel("$|g(t)|$（对数刻度）")
    ax2.set_title("拖尾衰减：$\\alpha$ 小更挑定时", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8)
    return save(fig, "5.16", "rc-time", output_dir)


def _rc_walkthrough(output_dir: Path | None = None) -> Path:
    """走一遍：比特 1011（+1,-1,+1,+1）经 alpha=0.5 升余弦链路，在 kT_s 与偏 0.2T_s 抽样。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    bits = [1, 0, 1, 1]
    amps = [1.0 if b else -1.0 for b in bits]
    alpha = 0.5
    t = np.linspace(-0.9, 3.9, 3600)
    total = np.zeros_like(t)
    for n, ak in enumerate(amps):
        comp = ak * _rc_pulse(t - n, alpha, 1.0)
        total += comp
        ax1.plot(t, comp, color=SKY if ak > 0 else ORANGE, lw=1.0, ls="--", alpha=0.85)
    ax1.plot(t, total, color=PRIMARY, lw=2.2, label="$s(t)=\\sum a_n g(t-nT_s)$")
    for n, ak in enumerate(amps):
        ax1.plot([n], [ak], "o", color=SECONDARY, ms=6)
        ax1.text(n, ak + (0.16 if ak > 0 else -0.26), "%+d" % int(ak), ha="center",
                 fontsize=9, color=SECONDARY)
    ax1.axhline(0, color=GREY, lw=0.8)
    for n in range(4):
        ax1.axvline(n, color=GREY, ls=":", lw=0.8)
    ax1.set_xlim(-0.9, 3.9)
    ax1.set_ylim(-1.7, 1.7)
    ax1.set_xlabel("时间（$\\mu$s）")
    ax1.set_ylabel("幅度")
    ax1.set_title("定时准确：在 $kT_s$ 抽样得 $+1,-1,+1,+1$", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8.5)

    def sample_at(t0: float) -> float:
        return float(sum(ak * _rc_pulse(np.array([t0 - n]), alpha, 1.0)[0]
                         for n, ak in enumerate(amps)))

    ax2.plot(t, total, color=PRIMARY, lw=2.0)
    offsets = [0.2, 1.2, 2.2, 3.2]
    vals = [sample_at(x) for x in offsets]
    for x0, v, off in zip(offsets, vals, [(-26, 2), (8, -14), (-8, 8), (8, 6)]):
        ax2.axvline(x0, color=SECONDARY, ls="--", lw=0.9)
        ax2.plot([x0], [v], "o", color=SECONDARY, ms=6)
        ax2.annotate("%.2f" % v, xy=(x0, v), xytext=off, textcoords="offset points",
                     fontsize=8.5, color=SECONDARY)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axhline(1.0, color=GREY, ls=":", lw=0.8)
    ax2.axhline(-1.0, color=GREY, ls=":", lw=0.8)
    ax2.text(0.55, 1.1, "理想 +1", ha="left", fontsize=8, color="#555555")
    ax2.text(0.55, -1.22, "理想 -1", ha="left", fontsize=8, color="#555555")
    ax2.text(-0.8, -1.58, "虚线为偏移后的抽样时刻，数值偏离理想 $\\pm 1$",
             fontsize=8, color=SECONDARY,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax2.set_xlim(-0.9, 3.9)
    ax2.set_ylim(-1.7, 1.7)
    ax2.set_xlabel("时间（$\\mu$s）")
    ax2.set_ylabel("幅度")
    ax2.set_title("采样偏 $0.2T_s$：抽样值被邻码拖偏", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.16", "rc-walkthrough", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _isi_eye(output_dir),
        _baseband_waveforms(output_dir),
        _matched_filter(output_dir),
        _optimal_decision(output_dir),
        _isi_pulse(output_dir),
        _nyquist_fold(output_dir),
        _rc_time(output_dir),
        _rc_walkthrough(output_dir),
    ]
