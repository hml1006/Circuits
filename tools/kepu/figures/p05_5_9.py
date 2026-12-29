"""5.9 谱估计：单段周期图与 Welch 分段平均的方差对比。"""

from pathlib import Path

import numpy as np

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.9"]


def _periodogram_vs_welch(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fs, N, nseg = 1000.0, 1024, 128
    rng = np.random.default_rng(7)
    t = np.arange(N) / fs
    x = (np.sin(2 * np.pi * 100 * t)
         + 0.6 * np.sin(2 * np.pi * 128 * t)
         + 0.7 * rng.standard_normal(N))

    def one_sided(power):
        power = power[: N // 2 + 1]
        return 10 * np.log10(np.maximum(power / power.max(), 1e-6))

    spec = np.abs(np.fft.rfft(x * np.hanning(N))) ** 2
    f_single = np.fft.rfftfreq(N, 1 / fs)
    p_single = one_sided(spec)

    win = np.hanning(nseg)
    segs = N // nseg
    acc = np.zeros(nseg // 2 + 1)
    for i in range(segs):
        seg = x[i * nseg:(i + 1) * nseg] * win
        acc += np.abs(np.fft.rfft(seg)) ** 2
    acc /= segs
    f_seg = np.fft.rfftfreq(nseg, 1 / fs)
    p_seg = one_sided(acc)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.6))

    ax1.plot(f_single, p_single, color=PRIMARY, linewidth=1.0)
    ax1.set_xlim(0, 500)
    ax1.set_ylim(-40, 5)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("功率谱 (dB)")
    ax1.set_title("单段周期图（$N=1024$）：谱线剧烈抖动，方差约等于均值的平方")
    ax1.grid(True, linestyle="--")
    ax1.text(0.42, 0.86, "分辨率 $\\Delta f = f_s/N \\approx 0.98$ Hz",
             transform=ax1.transAxes, fontsize=9, color=SECONDARY)
    ax1.text(0.42, 0.72, "但单次快照的方差 ≈ $P^2$，不随 $N$ 下降",
             transform=ax1.transAxes, fontsize=9, color=OKABE_ITO["grey"])

    ax2.plot(f_seg, p_seg, color=ACCENT, linewidth=1.5)
    ax2.set_xlim(0, 500)
    ax2.set_ylim(-40, 5)
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("功率谱 (dB)")
    ax2.set_title("Welch：8 段 × 128 点平均，抖动约 $1/\\sqrt{8}\\approx35\\%$")
    ax2.grid(True, linestyle="--")
    for f0, ha in ((100, "right"), (128, "left")):
        ax2.annotate(f"{f0} Hz", xy=(f0, -2), xytext=(f0 + (-5 if ha == "right" else 5), -7),
                     fontsize=8.5, ha=ha, color=OKABE_ITO["grey"],
                     arrowprops=dict(arrowstyle="-", color=OKABE_ITO["grey"],
                                     linewidth=0.8))
    ax2.text(0.42, 0.82, "分辨率降到 $\\Delta f = 1000/128 \\approx 7.8$ Hz",
             transform=ax2.transAxes, fontsize=9, color=SECONDARY)
    ax2.text(0.42, 0.68, "两个峰相距 28 Hz，仍能分开",
             transform=ax2.transAxes, fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.9", "periodogram-welch", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.9）：随机过程、白/有色噪声、谱估计流程与 AR 模型
# ---------------------------------------------------------------------------

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    arrow,
    matrix,
    panel_grid,
    pole_zero,
    save,
)


def _box(ax, cx, cy, w, h, text, edge=PRIMARY, face="#EAF2F8", fontsize=8.5):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=face,
            edgecolor=edge,
            lw=1.1,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _random_ensemble(output_dir: Path | None = None) -> Path:
    """1.1：多次实现（集合）、集合均值与“对齐相乘再平均”求自相关。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    N, M = 80, 6
    rng = np.random.default_rng(11)
    n = np.arange(N)
    phases = rng.uniform(0, 2 * np.pi, M)
    X = (
        0.5
        + 0.8 * np.cos(2 * np.pi * 0.06 * n[None, :] + phases[:, None])
        + 0.45 * rng.standard_normal((M, N))
    )
    mu = X.mean(axis=0)

    fig = plt.figure(figsize=(9.6, 5.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.05], hspace=0.5, wspace=0.28)
    ax_top = fig.add_subplot(gs[0, :])
    for i in range(M):
        ax_top.plot(n, X[i], color=SKY, lw=0.8, alpha=0.75)
    ax_top.plot([], [], color=SKY, lw=0.9, label="多次实现 $x_i[n]$（每次实验一条）")
    ax_top.plot(n, mu, color=PRIMARY, lw=2.0, label="集合平均 $\\mu$（各次平均）")
    ax_top.axhline(0.5, color=GREY, ls=":", lw=0.9)
    ax_top.text(1.5, 1.55, "$\\mu \\approx 0.5$（不随 n 变）", ha="left", fontsize=8.5, color=GREY,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.85))
    ax_top.set_xlim(0, N - 1)
    ax_top.set_ylim(-1.2, 2.1)
    ax_top.set_xlabel("样本序号 n")
    ax_top.set_ylabel("幅值")
    ax_top.grid(True, ls="--")
    ax_top.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.9,
                  edgecolor="none", ncol=2, fontsize=8.5)
    ax_top.set_title("随机过程：一次实验给一条样本，多次实验构成“集合”", fontsize=10)

    k = 4
    x = X[0]
    ax_l = fig.add_subplot(gs[1, 0])
    ax_l.plot(n[: N - k], x[: N - k], color=PRIMARY, lw=1.3, label="$x[n]$")
    ax_l.plot(n[: N - k], x[k:], color=SECONDARY, lw=1.1, ls="--", label="$x[n+k]$")
    for j in (10, 30, 50):
        ax_l.plot([j, j], [x[j], x[j + k]], color=GREY, lw=0.9, ls=":")
    ax_l.set_xlim(0, N - k - 1)
    ax_l.set_title("第一步：对齐，把 $x[n]$ 与 $x[n+k]$ 摆到同一时刻", fontsize=9.5)
    ax_l.set_xlabel("n")
    ax_l.set_ylabel("幅值")
    ax_l.grid(True, ls="--")
    ax_l.legend(frameon=True, facecolor="white", framealpha=0.9, edgecolor="none",
                fontsize=8, loc="upper right")

    prod = x[: N - k] * x[k:]
    ax_r = fig.add_subplot(gs[1, 1])
    ax_r.plot(n[: N - k], prod, color=ACCENT, lw=1.1, label="乘积 $x[n]x[n+k]$")
    ax_r.axhline(prod.mean(), color=ORANGE, ls="--", lw=1.5, label="平均 $= r[k]$")
    ax_r.set_xlim(0, N - k - 1)
    ax_r.set_title("第二步：相乘再平均，得到自相关 $r[k]$", fontsize=9.5)
    ax_r.set_xlabel("n")
    ax_r.set_ylabel("乘积值")
    ax_r.grid(True, ls="--")
    ax_r.legend(frameon=True, facecolor="white", framealpha=0.9, edgecolor="none",
                fontsize=8, loc="upper right")
    ax_r.text(
        0.02,
        0.05,
        "$r[%d] \\approx %.2f$" % (k, prod.mean()),
        transform=ax_r.transAxes,
        fontsize=9,
        color=ORANGE,
    )
    return save(fig, "5.9", "random-ensemble", output_dir)


def _white_colored_ar2(output_dir: Path | None = None) -> Path:
    """1.2：白噪声 / 1/f 有色噪声 / AR(2) 的时域、自相关与功率谱三列对比。"""
    plt = setup_matplotlib()

    N = 512
    rng = np.random.default_rng(5)

    x_white = rng.standard_normal(N)

    w = rng.standard_normal(N)
    W = np.fft.rfft(w)
    fbin = np.fft.rfftfreq(N, 1.0)
    W[1:] /= np.sqrt(fbin[1:])
    W[0] = 0.0
    x_1f = np.fft.irfft(W, N)
    x_1f /= x_1f.std()

    r_pole, w0 = 0.95, 2 * np.pi * 0.12
    a1, a2 = -2 * r_pole * np.cos(w0), r_pole**2
    e = rng.standard_normal(N)
    x_ar = np.zeros(N)
    for i in range(2, N):
        x_ar[i] = -a1 * x_ar[i - 1] - a2 * x_ar[i - 2] + e[i]
    x_ar /= x_ar.std()

    cols = [
        ("白噪声", x_white, "$r[k]=\\sigma^2\\delta[k]$", "谱平坦：各频率等功率"),
        ("1/f 有色噪声", x_1f, "$r[k]$ 慢衰减", "低频强、高频弱"),
        ("AR(2) 输出", x_ar, "$r[k]$ 振荡衰减", "共振峰 $f_0=0.12 f_s$"),
    ]

    fig, axes = plt.subplots(3, 3, figsize=(11.4, 6.8))
    k_lags = np.arange(0, 61)
    for j, (name, x, r_note, psd_note) in enumerate(cols):
        ax_t, ax_r, ax_s = axes[0, j], axes[1, j], axes[2, j]
        ax_t.plot(np.arange(128), x[:128], color=PRIMARY, lw=0.9)
        ax_t.set_title(name, fontsize=10)
        ax_t.set_xlim(0, 127)
        ax_t.grid(True, ls="--")
        if j == 0:
            ax_t.set_ylabel("时域 $x[n]$")

        r = np.array([np.dot(x[: N - k], x[k:]) / N for k in k_lags])
        r /= r[0]
        ax_r.plot(k_lags, r, color=SECONDARY, lw=1.4)
        ax_r.axhline(0, color=GREY, lw=0.8)
        ax_r.set_xlim(0, 60)
        ax_r.set_ylim(-1.05, 1.15)
        ax_r.grid(True, ls="--")
        ax_r.text(0.96, 0.86, r_note, transform=ax_r.transAxes, ha="right", fontsize=8.5, color=SECONDARY)
        if j == 0:
            ax_r.set_ylabel("自相关 $r[k]/r[0]$")
            ax_r.set_xlabel("时延 k")

        # Welch 平滑估计（8 段 × 64 点）
        nseg = 64
        win = np.hanning(nseg)
        acc = np.zeros(nseg // 2 + 1)
        segs = N // nseg
        for i in range(segs):
            seg = x[i * nseg : (i + 1) * nseg] * win
            acc += np.abs(np.fft.rfft(seg)) ** 2
        acc /= segs
        f = np.fft.rfftfreq(nseg, 1.0)
        psd_db = 10 * np.log10(np.maximum(acc / acc.max(), 1e-8))
        ax_s.plot(f, psd_db, color=ACCENT, lw=1.4)
        ax_s.set_xlim(0, 0.5)
        ax_s.set_ylim(-35, 5)
        ax_s.grid(True, ls="--")
        ax_s.text(0.96, 0.86, psd_note, transform=ax_s.transAxes, ha="right", fontsize=8.5, color=ACCENT)
        if j == 0:
            ax_s.set_ylabel("功率谱 (dB)")
        ax_s.set_xlabel("归一化频率 $f/f_s$")

    fig.tight_layout()
    return save(fig, "5.9", "white-colored-ar2", output_dir)


def _wiener_khinchin(output_dir: Path | None = None) -> Path:
    """2.1：维纳-辛钦定理——自相关与功率谱是一对 DTFT 变换。"""
    plt = setup_matplotlib()

    fig, axes = plt.subplots(2, 2, figsize=(9.8, 5.6))
    k = np.arange(-40, 41)
    rho, f0 = 0.92, 0.15
    r_col = rho ** np.abs(k) * np.cos(2 * np.pi * f0 * k)
    f = np.linspace(0, 0.5, 800)
    w = 2 * np.pi * f
    denom = np.abs(1 - 2 * rho * np.cos(2 * np.pi * f0) * np.exp(-1j * w) + rho**2 * np.exp(-2j * w))
    S_col = (1 - rho**2) / denom**2
    S_col /= S_col.max()

    ax = axes[0, 0]
    ax.stem(k, r_col, linefmt=SECONDARY, markerfmt="o", basefmt=" ")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-40, 40)
    ax.set_xlabel("时延 k")
    ax.set_ylabel("$r[k]$")
    ax.grid(True, ls="--")
    ax.set_title("有色（AR(2)）：$r[k]$ 振荡衰减", fontsize=10)

    ax = axes[0, 1]
    ax.plot(f, S_col, color=PRIMARY, lw=1.8)
    ax.axvline(f0, color=GREY, ls=":", lw=1.0)
    ax.text(f0 + 0.02, 0.9, "$f_0=0.15 f_s$", fontsize=9, color="#333333")
    ax.set_xlim(0, 0.5)
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("归一化 $S(e^{j\\omega})$")
    ax.grid(True, ls="--")
    ax.set_title("功率谱有峰：$S(e^{j\\omega})=\\sum_k r[k]e^{-j\\omega k}$", fontsize=9.5)

    ax = axes[1, 0]
    r_white = np.zeros_like(k, dtype=float)
    r_white[k == 0] = 1.0
    ax.stem(k, r_white, linefmt=SECONDARY, markerfmt="o", basefmt=" ")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-40, 40)
    ax.set_ylim(-0.1, 1.15)
    ax.set_xlabel("时延 k")
    ax.set_ylabel("$r[k]/\\sigma^2$")
    ax.grid(True, ls="--")
    ax.set_title("白噪声：$r[k]$ 只在 k=0 非零（$r[k]=\\sigma^2\\delta[k]$）", fontsize=9.5)

    ax = axes[1, 1]
    ax.plot(f, np.ones_like(f), color=PRIMARY, lw=1.8)
    ax.set_xlim(0, 0.5)
    ax.set_ylim(0, 1.3)
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("归一化 $S(e^{j\\omega})$")
    ax.grid(True, ls="--")
    ax.set_title("功率谱平坦：所有频率等功率", fontsize=10)

    fig.tight_layout()
    return save(fig, "5.9", "wiener-khinchin", output_dir)


def _welch_flow(output_dir: Path | None = None) -> Path:
    """2.2：Welch（50% 重叠）与 Bartlett（不重叠）分段流程对比。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(9.8, 5.4))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.0, 1.45], hspace=0.35)
    ax_seg = fig.add_subplot(gs[0])
    ax_flow = fig.add_subplot(gs[1])

    L, hop = 256, 128
    ax_seg.set_xlim(-120, 950)
    ax_seg.set_ylim(-0.35, 1.75)
    ax_seg.axis("off")
    welch_starts = [0, 128, 256, 384, 512]
    for i, s in enumerate(welch_starts):
        ax_seg.add_patch(
            plt.Rectangle((s, 0.92), L, 0.5, facecolor=PRIMARY if i % 2 == 0 else SKY,
                          edgecolor="white", lw=1.0, alpha=0.55)
        )
        ax_seg.text(s + L / 2, 1.17, "段 %d" % (i + 1), ha="center", va="center", fontsize=8.5)
    bart_starts = [0, 256, 512]
    for i, s in enumerate(bart_starts):
        ax_seg.add_patch(
            plt.Rectangle((s, 0.15), L, 0.5, facecolor=ORANGE if i % 2 == 0 else "#F3C98B",
                          edgecolor="white", lw=1.0, alpha=0.65)
        )
        ax_seg.text(s + L / 2, 0.4, "段 %d" % (i + 1), ha="center", va="center", fontsize=8.5)
    ax_seg.text(-110, 1.17, "Welch\n50% 重叠", ha="left", va="center", fontsize=8.5, color=PRIMARY)
    ax_seg.text(-110, 0.4, "Bartlett\n不重叠", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax_seg.annotate("", xy=(256, 0.95), xytext=(128, 0.95),
                    arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax_seg.text(192, 1.48, "步长 = L/2", ha="center", fontsize=8.5, color=GREY)
    ax_seg.text(790, 0.4, "同样 768 点：\n5 段 vs 3 段\n段数少、方差大", ha="left", va="center",
                fontsize=8.5, color=ORANGE)
    ax_seg.set_xlabel("样本序号 n（每段 L 点）")
    ax_seg.set_title("切段方式：Welch 允许相邻段重叠一半，同样数据能多分几段", fontsize=10)

    ax_flow.set_xlim(0, 10.2)
    ax_flow.set_ylim(0, 2.3)
    ax_flow.axis("off")
    centers = [0.95, 2.85, 4.75, 6.65, 8.55]
    labels_welch = ["长数据 x[n]", "切段：50% 重叠", "逐段加窗 w[n]", "每段周期图 $|X|^2/L$", "K 段平均"]
    labels_bart = ["长数据 x[n]", "切段：不重叠", "逐段加窗 w[n]", "每段周期图 $|X|^2/L$", "K 段平均（方差较大）"]
    ax_flow.text(0.1, 2.08, "Welch（最常用）", fontsize=9, color=PRIMARY)
    ax_flow.text(0.1, 0.98, "Bartlett", fontsize=9, color=ORANGE)
    for cx, txt in zip(centers, labels_welch):
        _box(ax_flow, cx, 1.6, 1.65, 0.55, txt, edge=PRIMARY, face="#EAF2F8", fontsize=8.3)
    for cx, txt in zip(centers, labels_bart):
        _box(ax_flow, cx, 0.5, 1.65, 0.55, txt, edge=ORANGE, face="#FFF4E0", fontsize=8.3)
    for i in range(len(centers) - 1):
        arrow(ax_flow, (centers[i] + 0.84, 1.6), (centers[i + 1] - 0.84, 1.6), color=PRIMARY, lw=1.2)
        arrow(ax_flow, (centers[i] + 0.84, 0.5), (centers[i + 1] - 0.84, 0.5), color=ORANGE, lw=1.2)
    return save(fig, "5.9", "welch-flow", output_dir)


def _bias_variance_tradeoff(output_dir: Path | None = None) -> Path:
    """2.3：偏置（峰顶压低、谷底抬升）与分段数 K 的方差-分辨率权衡。"""
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0))

    f = np.linspace(80, 150, 700)
    true_psd = 0.08 + np.exp(-0.5 * ((f - 100) / 0.45) ** 2)
    exp_psd = 0.14 + 0.55 * np.exp(-0.5 * ((f - 100) / 3.2) ** 2)
    ax1.plot(f, true_psd, color=PRIMARY, lw=1.9, label="真实功率谱（窄峰）")
    ax1.plot(f, exp_psd, color=SECONDARY, lw=1.9, ls="--", label="周期图的期望（窗卷积后）")
    ax1.fill_between(f, exp_psd, true_psd, where=true_psd >= exp_psd, color=PRIMARY, alpha=0.12)
    ax1.annotate("峰顶被压低", xy=(100, 0.69), xytext=(106, 0.93), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("谷底被抬升", xy=(114, 0.15), xytext=(112, 0.34), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_xlim(80, 150)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("功率谱（线性，任意单位）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax1.set_title("偏置：有限长窗把尖峰抹宽、压低", fontsize=10)

    K = np.linspace(1, 16, 300)
    var = 1.0 / K
    df = 1000.0 * K / 1024.0
    l1, = ax2.plot(K, var, color=PRIMARY, lw=1.8, label="相对方差 $\\propto 1/K$")
    ax2.set_xlabel("分段数 K（每段长 $L=N/K$，$N=1024$）")
    ax2.set_ylabel("相对方差（单段 = 1）", color=PRIMARY)
    ax2.tick_params(axis="y", labelcolor=PRIMARY)
    ax2.set_xlim(1, 16)
    ax2.set_ylim(0, 1.05)
    ax2.grid(True, ls="--")
    ax2b = ax2.twinx()
    l2, = ax2b.plot(K, df, color=SECONDARY, lw=1.8, label="分辨率 $\\Delta f = f_s K/N$ (Hz)")
    ax2b.set_ylabel("频率分辨率 (Hz)", color=SECONDARY)
    ax2b.tick_params(axis="y", labelcolor=SECONDARY)
    ax2b.set_ylim(0, 16)
    ax2.axvline(8, color=GREY, ls=":", lw=1.1)
    ax2.plot([8], [1 / 8], "o", color=PRIMARY, ms=5)
    ax2b.plot([8], [1000 * 8 / 1024], "o", color=SECONDARY, ms=5)
    ax2.text(2.0, 0.95, "K=8：方差降到 1/8（抖动约 $1/\\sqrt{8}\\approx 35\\%$）\n$\\Delta f = f_s K/N \\approx 7.8$ Hz",
             fontsize=8.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.85))
    ax2.legend([l1, l2], [l1.get_label(), l2.get_label()], loc="center right", frameon=False, fontsize=8)
    ax2.set_title("方差随 K 下降，分辨率随 K 变差", fontsize=10)

    fig.tight_layout()
    return save(fig, "5.9", "bias-variance-tradeoff", output_dir)


def _two_tone_segments(output_dir: Path | None = None) -> Path:
    """走一遍：N=1024 双音信号切成 8 段 × 128 点，展示 Δf 与平均后的双峰。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fs, N, nseg = 1000.0, 1024, 128
    rng = np.random.default_rng(7)
    t = np.arange(N) / fs
    x = (
        np.sin(2 * np.pi * 100 * t)
        + 0.6 * np.sin(2 * np.pi * 128 * t)
        + 0.7 * rng.standard_normal(N)
    )

    fig = plt.figure(figsize=(9.6, 5.6))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.0, 2.2], hspace=0.4)
    ax_top = fig.add_subplot(gs[0])
    ax_bot = fig.add_subplot(gs[1])

    segs = N // nseg
    ax_top.set_xlim(0, N)
    ax_top.set_ylim(-0.2, 1.5)
    for i in range(segs):
        ax_top.add_patch(
            plt.Rectangle((i * nseg, 0.1), nseg, 0.55, facecolor=PRIMARY if i % 2 == 0 else SKY,
                          edgecolor="white", lw=1.0, alpha=0.55)
        )
        ax_top.text((i + 0.5) * nseg, 0.38, "段 %d" % (i + 1), ha="center", va="center", fontsize=9)
    ax_top.set_yticks([])
    ax_top.set_xlabel("样本序号 n")
    ax_top.text(N / 2, 1.05, "每段 L=128 点：$\\Delta f = f_s/L = 1000/128 \\approx 7.8$ Hz",
                ha="center", fontsize=9.5, color=SECONDARY)
    ax_top.set_title("走一遍：$f_s=1$ kHz、$N=1024$ 双音（100、128 Hz），分 8 段", fontsize=10)

    win = np.hanning(nseg)
    f = np.fft.rfftfreq(nseg, 1 / fs)
    specs = []
    for i in range(segs):
        seg = x[i * nseg : (i + 1) * nseg] * win
        specs.append(np.abs(np.fft.rfft(seg)) ** 2)
    specs = np.array(specs)
    avg = specs.mean(axis=0)
    scale = avg.max()
    for i in range(segs):
        db = 10 * np.log10(np.maximum(specs[i] / scale, 1e-8))
        ax_bot.plot(f, db, color=GREY, lw=0.6, alpha=0.7)
    ax_bot.plot([], [], color=GREY, lw=0.8, label="单段周期图（8 条）")
    ax_bot.plot(f, 10 * np.log10(np.maximum(avg / scale, 1e-8)), color=ACCENT, lw=2.0, label="8 段平均")
    for f0 in (100, 128):
        ax_bot.axvline(f0, color=ORANGE, ls=":", lw=1.0)
        ax_bot.text(f0, 1.0, "%d Hz" % f0, ha="center", fontsize=8.5, color=ORANGE)
    ax_bot.set_xlim(60, 180)
    ax_bot.set_ylim(-35, 5)
    ax_bot.set_xlabel("频率 (Hz)")
    ax_bot.set_ylabel("功率谱 (dB)")
    ax_bot.grid(True, ls="--")
    ax_bot.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.9,
                  edgecolor="none", fontsize=8.5)
    ax_bot.text(0.02, 0.06, "平均后抖动约 $1/\\sqrt{8}\\approx 35\\%$；峰距 28 Hz $>$ $\\Delta f$ = 7.8 Hz，双峰仍可分",
                transform=ax_bot.transAxes, fontsize=9, color="#333333",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.85))
    return save(fig, "5.9", "two-tone-segments", output_dir)


def _ar_model_block(output_dir: Path | None = None) -> Path:
    """3.1：AR 模型框图（白噪声激励全极点滤波器）与对应谱峰。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec
    from matplotlib.patches import Circle

    fig = plt.figure(figsize=(9.4, 5.8))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.15, 1.0], hspace=0.42)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ax.set_title("AR 模型：白噪声 $e[n]$ 激励全极点滤波器，输出 $x[n]$", fontsize=10)

    ax.add_patch(Circle((1.4, 2.0), 0.16, facecolor="white", edgecolor="#333333", lw=1.2))
    ax.text(1.4, 2.0, "+", ha="center", va="center", fontsize=11)
    arrow(ax, (0.25, 2.0), (1.22, 2.0), color=PRIMARY, lw=1.5)
    ax.text(0.15, 2.42, "$e[n]$：白噪声，方差 $\\sigma_e^2$", fontsize=9, color=PRIMARY)
    arrow(ax, (1.58, 2.0), (2.1, 2.0), color="#333333", lw=1.5)
    _box(ax, 3.2, 2.0, 2.2, 0.95, "", edge=PRIMARY, face="#EAF2F8")
    ax.text(3.2, 2.16, "$\\frac{1}{A(z)}$", ha="center", va="center", fontsize=13)
    ax.text(3.2, 1.73, "全极点滤波器", ha="center", va="center", fontsize=8.5)
    arrow(ax, (4.3, 2.0), (6.1, 2.0), color="#333333", lw=1.5)
    ax.text(5.05, 2.28, "$x[n]$", ha="center", fontsize=10, color=PRIMARY)
    ax.plot([5.0], [2.0], "o", color="#333333", ms=4)

    # 反馈支路：x[n] 经延时链 z^{-1}，各抽头乘 a_k 回送求和
    ax.plot([5.0, 5.0], [2.0, 0.85], color=SECONDARY, lw=1.3)
    ax.plot([5.0, 4.75], [0.85, 0.85], color=SECONDARY, lw=1.3)
    delay_centers = [4.4, 3.4, 2.4]
    for i, cx in enumerate(delay_centers):
        _box(ax, cx, 0.85, 0.65, 0.42, "$z^{-1}$", edge=SECONDARY, face="#FFF4E0", fontsize=8.5)
        if i < len(delay_centers) - 1:
            arrow(ax, (cx - 0.34, 0.85), (delay_centers[i + 1] + 0.34, 0.85), color=SECONDARY, lw=1.1)
    ax.plot([2.06, 1.4], [0.85, 0.85], color=SECONDARY, lw=1.3)
    arrow(ax, (1.4, 0.85), (1.4, 1.82), color=SECONDARY, lw=1.3)
    taps = [(4.07, "$a_1$"), (3.07, "$a_2$"), (2.07, "$a_p$")]
    for tx, lab in taps:
        arrow(ax, (tx, 0.85), (tx, 1.28), color=SECONDARY, lw=1.1)
        ax.text(tx, 1.36, lab, ha="center", fontsize=9, color=SECONDARY)
    ax.text(5.35, 0.35, "反馈支路：延时样本 $x[n-k]$ 乘 $a_k$ 后回送求和", fontsize=8.5, color=SECONDARY)
    ax.text(0.25, 2.95, "$x[n] = -\\sum_{k=1}^{p} a_k x[n-k] + e[n]$", fontsize=9.5, color="#333333")

    ax2 = fig.add_subplot(gs[1])
    fs = 1000.0
    f = np.linspace(0, 500, 900)
    w = 2 * np.pi * f / fs
    f0 = 120.0
    w0 = 2 * np.pi * f0 / fs
    for r, color, lab, lw in (
        (0.8, SKY, "极点半径 r=0.8", 1.4),
        (0.95, PRIMARY, "极点半径 r=0.95", 1.8),
    ):
        a1, a2 = -2 * r * np.cos(w0), r**2
        A = 1 + a1 * np.exp(-1j * w) + a2 * np.exp(-2j * w)
        S = 1.0 / np.abs(A) ** 2
        ax2.plot(f, S / S.max(), color=color, lw=lw, label=lab)
    ax2.axvline(f0, color=GREY, ls=":", lw=1.0)
    ax2.text(165, 0.88, "极点角度决定峰在 $f_0=120$ Hz", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 400)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("归一化功率谱")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax2.text(0.02, 0.88, "$S_{AR}(e^{j\\omega}) = \\frac{\\sigma_e^2}{|A(e^{j\\omega})|^2}$",
             transform=ax2.transAxes, fontsize=10, color=PRIMARY)
    ax2.set_title("全极点谱：极点越靠近单位圆，共振峰越高越尖", fontsize=10)
    return save(fig, "5.9", "ar-model-block", output_dir)


def _yule_walker(output_dir: Path | None = None) -> Path:
    """3.2：Yule-Walker 方程的 Toeplitz 矩阵与 Levinson-Durbin 递推。"""
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.2), gridspec_kw={"width_ratios": [1.35, 1.0]})
    ax1.set_xlim(0, 8.2)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.set_title("Yule-Walker 方程（以 p=3 为例）", fontsize=10)
    rows = [
        ["$r[0]$", "$r[1]$", "$r[2]$"],
        ["$r[1]$", "$r[0]$", "$r[1]$"],
        ["$r[2]$", "$r[1]$", "$r[0]$"],
    ]
    colors = [
        [PRIMARY, ORANGE, GREEN],
        [ORANGE, PRIMARY, ORANGE],
        [GREEN, ORANGE, PRIMARY],
    ]
    matrix(ax1, (2.1, 3.3), rows, fontsize=11, col_w=1.05, row_h=0.85, cell_colors=colors)
    matrix(ax1, (4.6, 3.3), [["$a_1$"], ["$a_2$"], ["$a_3$"]], fontsize=11, col_w=0.72, row_h=0.85)
    ax1.text(5.55, 3.3, "=", ha="center", va="center", fontsize=13)
    matrix(ax1, (6.55, 3.3), [["$-r[1]$"], ["$-r[2]$"], ["$-r[3]$"]], fontsize=10.5, col_w=1.0, row_h=0.85)
    ax1.text(4.1, 1.5, "同色 = 同一个 $r[k]$：每条对角线数值相同（Toeplitz 矩阵）",
             ha="center", fontsize=9, color="#333333")
    ax1.text(4.1, 0.9, "解出 $a_k$ 后，再由 $\\sigma_e^2 = r[0] + \\sum_{k=1}^{p} a_k r[k]$ 得激励方差",
             ha="center", fontsize=8.5, color="#333333")
    ax1.text(0.25, 4.9, "■ $r[0]$", fontsize=9, color=PRIMARY)
    ax1.text(1.35, 4.9, "■ $r[1]$", fontsize=9, color=ORANGE)
    ax1.text(2.45, 4.9, "■ $r[2]$", fontsize=9, color=GREEN)

    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.set_title("Levinson-Durbin 递推：逐阶求解", fontsize=10)
    steps = [
        (5.0, "第 1 阶：$a_1^{(1)} = -r[1]/r[0]$，得 $\\sigma_1^2$", PRIMARY),
        (3.65, "第 2 阶：求反射系数 $k_2$，更新 $a_k^{(2)}$", PRIMARY),
        (2.3, "$\\cdots$ 每升一阶只多算一个反射系数", GREY),
        (0.95, "第 p 阶：得到 $a_1,\\ldots,a_p$ 与 $\\sigma_e^2$", ACCENT),
    ]
    for cy, txt, edge in steps:
        _box(ax2, 3.0, cy, 5.2, 0.85, txt, edge=edge, face="#F7F9FB", fontsize=8.5)
    for i in range(len(steps) - 1):
        arrow(ax2, (3.0, steps[i][0] - 0.44), (3.0, steps[i + 1][0] + 0.44), color="#333333", lw=1.2)
    ax2.text(3.0, 0.2, "复杂度 $O(p^2)$（直接解方程是 $O(p^3)$）", ha="center", fontsize=8.5, color=GREY)

    fig.tight_layout()
    return save(fig, "5.9", "yule-walker", output_dir)


def _ar_order_spectra(output_dir: Path | None = None) -> Path:
    """3.3：同一段短数据（N=64，100/250 Hz 双音）的周期图、AR p=4、AR p=12。"""
    plt = setup_matplotlib()

    fs, N = 1000.0, 64
    rng = np.random.default_rng(0)
    t = np.arange(N) / fs
    x = np.sin(2 * np.pi * 100 * t) + 0.8 * np.sin(2 * np.pi * 350 * t) + 0.2 * rng.standard_normal(N)

    def yw_spectrum(p, nfft=4096):
        r = np.array([np.dot(x[: N - k], x[k:]) / N for k in range(p + 1)])
        R = np.array([[r[abs(i - j)] for j in range(p)] for i in range(p)])
        a = np.linalg.solve(R, -r[1 : p + 1])
        sig2 = r[0] + np.dot(a, r[1 : p + 1])
        f = np.fft.rfftfreq(nfft, 1 / fs)
        w = 2 * np.pi * f / fs
        k = np.arange(1, p + 1)
        A = 1 + np.sum(a[None, :] * np.exp(-1j * w[:, None] * k[None, :]), axis=1)
        return f, sig2 / np.abs(A) ** 2

    f_per = np.fft.rfftfreq(4096, 1 / fs)
    spec_per = np.abs(np.fft.rfft(x * np.hanning(N), 4096)) ** 2
    per_db = 10 * np.log10(np.maximum(spec_per / spec_per.max(), 1e-8))

    f4, S4 = yw_spectrum(4)
    db4 = 10 * np.log10(np.maximum(S4 / S4.max(), 1e-8))
    f12, S12 = yw_spectrum(12)
    db12 = 10 * np.log10(np.maximum(S12 / S12.max(), 1e-8))

    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.7), sharey=True)
    panels = [
        (axes[0], f_per, per_db, "周期图（同一段 N=64）", "毛刺多，峰被噪声扭曲", None),
        (axes[1], f4, db4, "AR 模型 p=4", "平滑，只剩两个宽峰", None),
        (axes[2], f12, db12, "AR 模型 p=12", "真峰变尖，但多出假峰", (207.0, -11.6)),
    ]
    for ax, f, db, title, note, fake in panels:
        ax.plot(f, db, color=PRIMARY, lw=1.3)
        for f0 in (100, 350):
            ax.axvline(f0, color=GREY, ls=":", lw=1.0)
        ax.set_xlim(0, 500)
        ax.set_ylim(-35, 5)
        ax.set_xlabel("频率 (Hz)")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=10)
        ax.text(0.96, 0.88, note, transform=ax.transAxes, ha="right", fontsize=8.5, color=SECONDARY)
        if fake is not None:
            ax.annotate("假峰（阶数过高）", xy=fake, xytext=(fake[0] - 60, fake[1] + 13),
                        fontsize=8.5, color=ORANGE,
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    axes[0].set_ylabel("功率谱 (dB，各自归一化)")
    axes[0].text(0.03, 0.06, "虚线：真实频率 100、350 Hz", transform=axes[0].transAxes,
                 fontsize=8.5, color=GREY)
    fig.tight_layout()
    return save(fig, "5.9", "ar-order-spectra", output_dir)


def _spectral_methods_map(output_dir: Path | None = None) -> Path:
    """4.：经典、参数化、子空间三类方法分类图与 AR/MA/ARMA 的零极点示意。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.2, 5.6))
    gs = GridSpec(2, 3, figure=fig, height_ratios=[1.0, 1.1], hspace=0.45, wspace=0.25)
    ax = fig.add_subplot(gs[0, :])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("三类谱估计方法：经典、参数化与子空间", fontsize=10)

    _box(ax, 1.2, 1.7, 1.9, 0.75, "谱估计方法", edge="#333333", face="#F4F4F4", fontsize=9.5)
    cats = [
        (2.75, "经典（非参数）\n周期图 / Bartlett / Welch / 自相关法", "简单稳健；\n分辨率受数据长度限制", PRIMARY, "#EAF2F8"),
        (1.7, "参数化（模型）\nAR 全极点 / MA 全零点 / ARMA 零极点", "短数据高分辨；\n阶数选择敏感、可能生假峰", ACCENT, "#E8F5EE"),
        (0.65, "子空间（超分辨）\nMUSIC / ESPRIT", "正弦叠加可超分辨；\n需要子空间分解", ORANGE, "#FFF4E0"),
    ]
    for y, name, feat, edge, face in cats:
        _box(ax, 4.45, y, 3.1, 0.78, name, edge=edge, face=face, fontsize=8.3)
        _box(ax, 9.55, y, 4.3, 0.78, feat, edge=edge, face="white", fontsize=8.3)
        arrow(ax, (2.17, 1.7), (2.88, y), color=GREY, lw=1.0)
        arrow(ax, (6.02, y), (7.38, y), color=edge, lw=1.1)

    specs = [
        ("AR：全极点（反馈）", [0.85 * np.exp(1j * 0.25 * np.pi), 0.85 * np.exp(-1j * 0.25 * np.pi)], []),
        ("MA：全零点（前馈）", [], [0.85 * np.exp(1j * 0.25 * np.pi), 0.85 * np.exp(-1j * 0.25 * np.pi)]),
        ("ARMA：零极点都有", [0.8 * np.exp(1j * 0.2 * np.pi), 0.8 * np.exp(-1j * 0.2 * np.pi)],
         [0.9 * np.exp(1j * 0.5 * np.pi), 0.9 * np.exp(-1j * 0.5 * np.pi)]),
    ]
    for j, (title, poles, zeros) in enumerate(specs):
        axz = fig.add_subplot(gs[1, j])
        pole_zero(axz, zeros=zeros, poles=poles, unit_circle=True,
                  xlim=(-1.45, 1.45), ylim=(-1.35, 1.35), title=title)
        axz.text(0.5, -1.18, "圆内 = 稳定区域", ha="center", fontsize=8, color=GREY)
        axz.text(0.97, 0.95, "○ 零点   × 极点", transform=axz.transAxes, ha="right", fontsize=8, color="#333333")
    return save(fig, "5.9", "spectral-methods-map", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _periodogram_vs_welch(output_dir),
        _random_ensemble(output_dir),
        _white_colored_ar2(output_dir),
        _wiener_khinchin(output_dir),
        _welch_flow(output_dir),
        _bias_variance_tradeoff(output_dir),
        _two_tone_segments(output_dir),
        _ar_model_block(output_dir),
        _yule_walker(output_dir),
        _ar_order_spectra(output_dir),
        _spectral_methods_map(output_dir),
    ]
