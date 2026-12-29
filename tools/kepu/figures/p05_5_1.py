"""5.1 从连续到离散：采样、频谱周期延拓与混叠。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.1"]


def _tri(f, fm):
    return np.clip(1.0 - np.abs(f) / fm, 0.0, None)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.2, 4.0))

    # (a) 时域采样
    t = np.linspace(0, 1, 1200)
    x = np.sin(2 * np.pi * 1.0 * t) + 0.5 * np.sin(2 * np.pi * 2.0 * t)
    fs = 6.0
    ts = np.arange(0, 1.0001, 1.0 / fs)
    xs = np.sin(2 * np.pi * 1.0 * ts) + 0.5 * np.sin(2 * np.pi * 2.0 * ts)
    ax1.plot(t, x, color=OKABE_ITO["grey"], lw=1.3, label="连续信号 $x_c(t)$")
    markerline, stemlines, _ = ax1.stem(ts, xs, basefmt=" ")
    markerline.set_color(SECONDARY)
    stemlines.set_color(SECONDARY)
    stemlines.set_linewidth(1.2)
    ax1.annotate("", xy=(1 / fs, -1.55), xytext=(0, -1.55),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax1.text(0.5 / fs, -1.42, "$T_s$", ha="center", fontsize=10, color=PRIMARY)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-1.75, 1.65)
    ax1.set_xlabel("时间 (s)")
    ax1.set_ylabel("幅度 (V)")
    ax1.set_title("采样：每隔 $T_s$ 取一个值，$f_s=6$ Hz")
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)

    # (b) 频谱周期延拓（不重叠）
    f = np.linspace(-6, 6, 3000)
    fm = 1.0
    fs_safe = 3.0
    spec = sum(_tri(f - k * fs_safe, fm) for k in range(-3, 4))
    ax2.plot(f, spec, color=PRIMARY, lw=1.6)
    for k in (-1, 0, 1):
        ax2.text(k * fs_safe, 1.07, "副本 $k=%d$" % k, ha="center",
                 fontsize=8.5, color=PRIMARY)
    ax2.annotate("", xy=(-fm, 0.45), xytext=(-(fs_safe - fm), 0.45),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.1))
    ax2.text(-1.5, 0.10, "间隔 $f_s-2f_m>0$", ha="center", va="bottom",
             fontsize=8.5, color=ACCENT)
    ax2.set_xlim(-6, 6)
    ax2.set_ylim(0, 1.3)
    ax2.set_xlabel("频率 (归一化单位)")
    ax2.set_ylabel("幅度")
    ax2.set_title("$f_s>2f_m$：频谱副本互不重叠")
    ax2.grid(True, linestyle="--")

    # (c) 混叠（重叠）
    fs_bad = 1.4
    alias_spec = sum(_tri(f - k * fs_bad, fm) for k in range(-4, 5))
    ax3.plot(f, alias_spec, color=SECONDARY, lw=1.6, label="采样后频谱")
    ax3.axvspan(0.4, 1.0, color=SECONDARY, alpha=0.18)
    ax3.axvspan(-1.0, -0.4, color=SECONDARY, alpha=0.18)
    ax3.text(0.7, 1.22, "重叠区\n无法分离", ha="center", fontsize=8.5, color=SECONDARY)
    ax3.annotate("", xy=(0.2, 0.55), xytext=(1.2, 0.55),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2,
                                 connectionstyle="arc3,rad=0.25"))
    ax3.text(0.75, 0.42, "$1.2\\to|1.2-1.4|=0.2$", ha="center",
             fontsize=8.5, color=PRIMARY)
    ax3.set_xlim(-3, 3)
    ax3.set_ylim(0, 1.35)
    ax3.set_xlabel("频率 (归一化单位)")
    ax3.set_ylabel("幅度")
    ax3.set_title("$f_s<2f_m$：副本重叠，高频折回")
    ax3.grid(True, linestyle="--")

    fig.tight_layout()
    return [
        save_svg(fig, "5.1", "sampling-spectrum", output_dir),
        _sampling_model(output_dir),
        _sampling_periodize(output_dir),
        _sinc_reconstruct(output_dir),
        _zoh_sinc(output_dir),
        _antialias_oversampling(output_dir),
        _quant_noise_sqnr(output_dir),
        _adc_chain(output_dir),
        _voice_adc_example(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.1）：公式配图、算例配图与 ADC 链路框图
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    dot_graph,
    flow_nodes,
    panel_grid,
    point,
    save,
)


def _sampling_model(output_dir: Path | None) -> Path:
    """时域采样模型：x_c(t) 乘冲激串 p(t) 得加权冲激串 x_s(t)。"""
    fig, axes = panel_grid(3, ncols=1, width=6.8, height=2.0, sharex=True)
    t = np.linspace(0, 3, 1200)
    ts_period = 0.5
    xc = np.sin(2 * np.pi * 0.5 * t) + 0.3 * np.cos(2 * np.pi * 1.0 * t)
    ns = np.arange(0, 3.0001, ts_period)
    xs = np.sin(2 * np.pi * 0.5 * ns) + 0.3 * np.cos(2 * np.pi * 1.0 * ns)

    axes[0].plot(t, xc, color=PRIMARY, lw=1.8)
    axes[0].axhline(0, color=GREY, lw=0.8)
    axes[0].set_title(r"连续信号 $x_c(t)$", fontsize=10)
    axes[0].set_ylabel("幅度")
    axes[0].set_ylim(-1.6, 1.6)
    axes[0].grid(True, ls="--")

    axes[1].vlines(ns, 0, 1.0, color=ORANGE, lw=1.5)
    axes[1].plot(ns, np.ones_like(ns), "^", color=ORANGE, ms=5)
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].set_title(r"冲激串 $p(t)=\sum_n \delta(t-nT_s)$，间隔 $T_s=0.5$ s", fontsize=10)
    axes[1].set_ylabel("强度")
    axes[1].set_ylim(-0.15, 1.3)
    axes[1].grid(True, ls="--")

    axes[2].plot(t, xc, color=GREY, lw=1.1, ls=":", label=r"原信号 $x_c(t)$")
    axes[2].vlines(ns, 0, xs, color=SECONDARY, lw=1.4)
    axes[2].plot(ns, xs, "o", color=SECONDARY, ms=4, label=r"加权冲激 $x_s(t)$")
    axes[2].axhline(0, color=GREY, lw=0.8)
    axes[2].set_title(r"乘积 $x_s(t)=x_c(t)\,p(t)$：脉冲高度等于该时刻采样值", fontsize=10)
    axes[2].set_ylabel("幅度")
    axes[2].set_xlabel("时间 t (s)")
    axes[2].set_xlim(0, 3)
    axes[2].set_ylim(-1.6, 1.6)
    axes[2].grid(True, ls="--")
    axes[2].legend(loc="upper right", frameon=False, fontsize=8.5)

    fig.suptitle("时域看采样：连续信号乘冲激串，只在采样时刻留下加权脉冲", fontsize=11)
    return save(fig, "5.1", "sampling-model", output_dir)


def _sampling_periodize(output_dir: Path | None) -> Path:
    """频域看采样：原频谱与冲激串频谱卷积，得到以 Omega_s 为周期的副本。"""
    fig, axes = panel_grid(3, width=4.3, height=3.3)
    w = np.linspace(-6, 6, 2000)
    fm = 1.0
    ws = 4.0
    xc_spec = np.clip(1 - np.abs(w) / fm, 0, None)

    axes[0].plot(w, xc_spec, color=PRIMARY, lw=1.8)
    axes[0].fill_between(w, 0, xc_spec, color=PRIMARY, alpha=0.12)
    axes[0].annotate("", xy=(-fm, 0.55), xytext=(fm, 0.55),
                     arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    axes[0].text(0, 0.62, r"宽 $2f_{max}$", ha="center", fontsize=9, color=PRIMARY)
    axes[0].set_xlim(-6, 6)
    axes[0].set_ylim(0, 1.35)
    axes[0].set_xlabel(r"角频率 $\Omega$")
    axes[0].set_ylabel("幅度")
    axes[0].set_title(r"原信号频谱 $X_c(j\Omega)$", fontsize=10)
    axes[0].grid(True, ls="--")

    ks = np.arange(-2, 3)
    axes[1].vlines(ks * ws, 0, 1.0, color=ORANGE, lw=1.6)
    axes[1].plot(ks * ws, np.ones_like(ks, dtype=float), "^", color=ORANGE, ms=5)
    axes[1].annotate("", xy=(0, 1.18), xytext=(ws, 1.18),
                     arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    axes[1].text(ws / 2, 1.24, r"间距 $\Omega_s=2\pi f_s$", ha="center", fontsize=9, color=ORANGE)
    axes[1].set_xlim(-6, 6)
    axes[1].set_ylim(0, 1.45)
    axes[1].set_xlabel(r"角频率 $\Omega$")
    axes[1].set_ylabel("强度")
    axes[1].set_title(r"冲激串频谱 $P(j\Omega)$", fontsize=10)
    axes[1].grid(True, ls="--")

    for k in (-2, -1, 0, 1, 2):
        tri = np.clip(1 - np.abs(w - k * ws) / fm, 0, None)
        if k == 0:
            axes[2].plot(w, tri, color=PRIMARY, lw=1.8)
            axes[2].fill_between(w, 0, tri, color=PRIMARY, alpha=0.18)
        else:
            axes[2].plot(w, tri, color=SKY, lw=1.2, ls="--")
    axes[2].annotate("", xy=(0, 1.18), xytext=(ws, 1.18),
                     arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    axes[2].text(ws / 2, 1.24, r"副本间隔 $\Omega_s$", ha="center", fontsize=9, color=SECONDARY)
    axes[2].text(-5.8, 1.42, r"每个副本幅度乘 $1/T_s$", fontsize=8.5, color="#333333")
    axes[2].set_xlim(-6, 6)
    axes[2].set_ylim(0, 1.6)
    axes[2].set_xlabel(r"角频率 $\Omega$")
    axes[2].set_ylabel("幅度")
    axes[2].set_title(r"采样后频谱 $X_s(j\Omega)$：周期延拓", fontsize=10)
    axes[2].grid(True, ls="--")

    fig.suptitle(r"时域相乘 = 频域卷积：采样把频谱按 $\Omega_s$ 周期复制，幅度乘 $1/T_s$", fontsize=11)
    return save(fig, "5.1", "sampling-periodize", output_dir)


def _sinc_reconstruct(output_dir: Path | None) -> Path:
    """sinc 内插重建：每个样本展开成 sinc 基函数，叠加后合成原波形；理想低通取 k=0。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    ts_period = 1.0 / 3.0
    t = np.linspace(0, 1.2, 1200)
    xc = 0.8 * np.sin(2 * np.pi * 0.7 * t) + 0.3 * np.cos(2 * np.pi * 1.0 * t)
    ns = np.arange(-3, 9)
    ts = ns * ts_period
    xs = 0.8 * np.sin(2 * np.pi * 0.7 * ts) + 0.3 * np.cos(2 * np.pi * 1.0 * ts)
    recon = np.zeros_like(t)
    for tn, xval in zip(ts, xs):
        basis = xval * np.sinc((t - tn) / ts_period)
        recon += basis
        if 0 <= tn <= 1.2:
            ax1.plot(t, basis, color=SKY, lw=0.9, ls="--", alpha=0.9)
    ax1.plot(t, xc, color=GREY, lw=1.6, ls=":", label=r"原信号 $x_c(t)$")
    ax1.plot(t, recon, color=PRIMARY, lw=1.8, label="各 sinc 叠加")
    vis = (ts >= 0) & (ts <= 1.2)
    ax1.vlines(ts[vis], 0, xs[vis], color=SECONDARY, lw=1.2)
    ax1.plot(ts[vis], xs[vis], "o", color=SECONDARY, ms=4, label=r"样本 $x[n]$")
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.set_xlim(0, 1.2)
    ax1.set_ylim(-1.5, 1.5)
    ax1.set_xlabel("时间 t (s)")
    ax1.set_ylabel("幅度")
    ax1.set_title(r"每条虚线是一个加权 sinc，实线是总和", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)

    w = np.linspace(-6, 6, 2000)
    fm, ws = 1.0, 3.0
    for k in (-2, -1, 1, 2):
        tri = np.clip(1 - np.abs(w - k * ws) / fm, 0, None)
        ax2.plot(w, tri, color=SKY, lw=1.2, ls="--")
    base = np.clip(1 - np.abs(w) / fm, 0, None)
    ax2.plot(w, base, color=PRIMARY, lw=1.8, label=r"$k=0$ 副本")
    ax2.fill_between(w, 0, base, color=PRIMARY, alpha=0.18)
    ax2.axvspan(-ws / 2, ws / 2, color=GREEN, alpha=0.12, lw=0)
    ax2.axvline(-ws / 2, color=ORANGE, ls="--", lw=1.1)
    ax2.axvline(ws / 2, color=ORANGE, ls="--", lw=1.1)
    ax2.text(0, 1.18, r"理想低通：截止 $f_s/2$", ha="center", fontsize=9, color=ORANGE)
    ax2.set_xlim(-6, 6)
    ax2.set_ylim(0, 1.35)
    ax2.set_xlabel(r"角频率 $\Omega$")
    ax2.set_ylabel("幅度")
    ax2.set_title("理想低通只取出 k=0 副本，其余副本全滤掉", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)

    fig.suptitle("由样本恢复原信号：时域 sinc 内插 = 频域理想低通", fontsize=11)
    return save(fig, "5.1", "sinc-reconstruct", output_dir)


def _zoh_sinc(output_dir: Path | None) -> Path:
    """采样保持：冲激采样拉成零阶保持阶梯；幅频被 sinc 滚降，f_s/2 处 -3.92 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    ts_period = 0.4
    t = np.linspace(0, 2.4, 1000)
    xc = 0.9 * np.sin(2 * np.pi * 0.6 * t) + 0.15
    ns = np.arange(0, 2.4001, ts_period)
    xs = 0.9 * np.sin(2 * np.pi * 0.6 * ns) + 0.15
    ax1.plot(t, xc, color=GREY, lw=1.4, ls=":", label=r"连续信号 $x_c(t)$")
    ax1.vlines(ns, 0, xs, color=ORANGE, lw=1.2)
    ax1.plot(ns, xs, "o", color=ORANGE, ms=4, label="冲激采样")
    ax1.step(ns, xs, where="post", color=PRIMARY, lw=1.8, label=r"零阶保持 $x_{SH}(t)$")
    ax1.set_xlim(0, 2.4)
    ax1.set_ylim(-0.2, 1.5)
    ax1.set_xlabel("时间 t (s)")
    ax1.set_ylabel("幅度")
    ax1.set_title("冲激采样与零阶保持：把尖脉冲拉成平顶台阶", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=8)

    f = np.linspace(0, 1.6, 800)
    db = 20 * np.log10(np.maximum(np.abs(np.sinc(f)), 1e-4))
    ax2.plot(f, db, color=PRIMARY, lw=1.8, label=r"$|\mathrm{sinc}(f/f_s)|$")
    ax2.axhline(-3.92, color=GREY, ls=":", lw=1.0)
    ax2.axvline(0.5, color=ORANGE, ls="--", lw=1.0)
    point(ax2, 0.5, 20 * np.log10(np.sinc(0.5)), r"$f_s/2$ 处 -3.92 dB", dx=12, dy=12,
          color=SECONDARY, fontsize=9)
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.text(1.02, -28, r"$f=f_s$ 处为零点", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 1.6)
    ax2.set_ylim(-40, 3)
    ax2.set_xlabel(r"归一化频率 $f/f_s$")
    ax2.set_ylabel("幅度 (dB)")
    ax2.set_title("零阶保持的幅频：sinc 滚降", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8.5)

    fig.suptitle("采样保持：时域平顶换来的代价是频域 sinc 滚降", fontsize=11)
    return save(fig, "5.1", "zoh-sinc", output_dir)


def _antialias_oversampling(output_dir: Path | None) -> Path:
    """抗混叠滤波对比：临界采样过渡带趋近 0 vs 4 倍过采样过渡带很宽。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.7)

    # 左：fs = 2 fm，副本紧贴基带，过渡带为 0。
    f1 = np.linspace(0, 5, 1500)
    base1 = np.clip(1 - f1 / 1.0, 0, None)
    rep1 = np.clip(1 - np.abs(f1 - 2.0) / 1.0, 0, None)
    rep1b = np.clip(1 - np.abs(f1 - 4.0) / 1.0, 0, None)
    ax1.plot(f1, base1, color=PRIMARY, lw=1.8, label=r"信号基带（最高 $f_{max}$）")
    ax1.fill_between(f1, 0, base1, color=PRIMARY, alpha=0.15)
    ax1.plot(f1, rep1, color=SKY, lw=1.3, ls="--", label=r"频谱副本（中心 $f_s=2f_{max}$）")
    ax1.plot(f1, rep1b, color=SKY, lw=1.3, ls="--")
    filt1 = np.where(f1 <= 0.92, 1.0, np.where(f1 < 1.0, 1.0 - (f1 - 0.92) / 0.08, 0.0))
    ax1.plot(f1, filt1, color=ORANGE, lw=2.0, label="模拟抗混叠滤波要求")
    ax1.annotate("过渡带趋近 0\n需极高阶滤波器", xy=(1.0, 0.42), xytext=(1.2, 0.12),
                 fontsize=9, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.axvline(1.0, color=SECONDARY, ls=":", lw=1.0)
    ax1.text(1.05, 0.93, r"$f_s/2=f_{max}$", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 5)
    ax1.set_ylim(0, 1.32)
    ax1.set_xlabel(r"频率（以 $f_{max}$ 为单位）")
    ax1.set_ylabel("归一化幅度")
    ax1.set_title(r"临界采样 $f_s=2f_{max}$：没有过渡余地", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=7.5)

    # 右：fs = 8 fm，过渡带从 1 到 7 fm，很宽。
    f2 = np.linspace(0, 12, 2000)
    base2 = np.clip(1 - f2 / 1.0, 0, None)
    rep2 = np.clip(1 - np.abs(f2 - 8.0) / 1.0, 0, None)
    ax2.plot(f2, base2, color=PRIMARY, lw=1.8, label=r"信号基带（最高 $f_{max}$）")
    ax2.fill_between(f2, 0, base2, color=PRIMARY, alpha=0.15)
    ax2.plot(f2, rep2, color=SKY, lw=1.3, ls="--", label=r"频谱副本（中心 $f_s=8f_{max}$）")
    rc = 1.0 / np.sqrt(1 + (f2 / 1.2) ** 2)
    ax2.plot(f2, rc, color=ORANGE, lw=2.0, label="一阶 RC 模拟滤波即可起步")
    ax2.axvspan(1.0, 4.0, color=GREEN, alpha=0.15, lw=0)
    ax2.text(2.5, 0.78, "数字滤波区\n（带外残余混叠）", ha="center", fontsize=8.5, color="#1b6b4f")
    ax2.annotate("", xy=(1.0, 1.12), xytext=(7.0, 1.12),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax2.text(4.0, 1.16, r"过渡带宽 $6f_{max}$", ha="center", fontsize=9, color=SECONDARY)
    ax2.axvline(4.0, color=GREY, ls=":", lw=1.0)
    ax2.text(4.15, 0.90, r"$f_s/2$", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 1.32)
    ax2.set_xlabel(r"频率（以 $f_{max}$ 为单位）")
    ax2.set_ylabel("归一化幅度")
    ax2.set_title(r"4 倍过采样 $f_s=8f_{max}$：过渡带宽 $6f_{max}$", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=7.5)

    fig.suptitle("抗混叠滤波：过采样把陡峭过渡带换成平缓过渡带 + 数字滤波", fontsize=11)
    return save(fig, "5.1", "antialias-oversampling", output_dir)


def _quant_noise_sqnr(output_dir: Path | None) -> Path:
    """量化噪声：输入/量化输出、误差锯齿、均匀 PDF、SQNR 随位数直线。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.1)
    delta = 0.25  # 3 位、满量程 [-1, 1]
    t = np.linspace(0, 2, 800)
    x = np.sin(2 * np.pi * t)
    q = np.clip((np.floor((x + 1.0) / delta) + 0.5) * delta - 1.0, -0.875, 0.875)
    axes[0].plot(t, x, color=GREY, lw=1.2, label="输入正弦")
    axes[0].plot(t, q, color=PRIMARY, lw=1.4, label="3 位量化输出")
    axes[0].set_xlim(0, 2)
    axes[0].set_ylim(-1.25, 1.25)
    axes[0].set_xlabel("时间 t (s)")
    axes[0].set_ylabel("幅度")
    axes[0].set_title(r"输入正弦与 3 位量化（$\Delta=0.25$）", fontsize=10)
    axes[0].grid(True, ls="--")
    axes[0].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none", fontsize=8)

    n = np.arange(0, 64)
    xn = np.sin(2 * np.pi * n / 32.0)
    qn = np.clip((np.floor((xn + 1.0) / delta) + 0.5) * delta - 1.0, -0.875, 0.875)
    en = qn - xn
    axes[1].plot(n, en, color=SECONDARY, lw=1.3, marker="o", ms=2.5)
    axes[1].axhline(delta / 2, color=GREY, ls="--", lw=1.0)
    axes[1].axhline(-delta / 2, color=GREY, ls="--", lw=1.0)
    axes[1].text(1, delta / 2 + 0.012, r"$+\Delta/2$", fontsize=8.5, color="#555555")
    axes[1].text(1, -delta / 2 - 0.045, r"$-\Delta/2$", fontsize=8.5, color="#555555")
    axes[1].set_xlim(0, 63)
    axes[1].set_ylim(-0.2, 0.2)
    axes[1].set_xlabel("样本序号 n")
    axes[1].set_ylabel("误差 e[n]")
    axes[1].set_title("量化误差：锯齿状，限在正负半个台阶内", fontsize=10)
    axes[1].grid(True, ls="--")

    e = np.linspace(-delta / 2, delta / 2, 200)
    pdf = np.full_like(e, 1.0 / delta)
    axes[2].plot(e, pdf, color=PRIMARY, lw=1.8)
    axes[2].fill_between(e, 0, pdf, color=PRIMARY, alpha=0.2)
    axes[2].text(0, 1.0 / delta * 0.55, r"高度 $1/\Delta$，面积 = 1", ha="center", fontsize=9, color=PRIMARY)
    axes[2].text(0, 1.0 / delta * 0.28, r"方差 $\sigma_e^2=\Delta^2/12$", ha="center", fontsize=9, color="#333333")
    axes[2].set_xlim(-0.2, 0.2)
    axes[2].set_ylim(0, 1.0 / delta * 1.15)
    axes[2].set_xlabel("误差 e")
    axes[2].set_ylabel("概率密度")
    axes[2].set_title("把误差看成均匀分布白噪声", fontsize=10)
    axes[2].grid(True, ls="--")

    bits = np.arange(4, 17)
    sqnr = 6.02 * bits + 1.76
    axes[3].plot(bits, sqnr, color=PRIMARY, lw=1.8)
    for b, val, col, off in ((8, 49.9, SECONDARY, (8, -18)), (12, 74.0, SECONDARY, (-68, 8))):
        axes[3].plot([b], [6.02 * b + 1.76], "o", color=col, ms=6)
        axes[3].annotate("%d 位 = %.1f dB" % (b, val), xy=(b, 6.02 * b + 1.76), xytext=off,
                         textcoords="offset points", fontsize=8.5, color=col,
                         arrowprops=dict(arrowstyle="->", color=col, lw=0.9))
    axes[3].annotate("", xy=(12, 74.0), xytext=(12, 49.9),
                     arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    axes[3].text(12.5, 58.0, "差 24 dB\n= 4 位 x 6 dB", ha="left", fontsize=8.5, color="#1b6b4f")
    axes[3].set_xlim(4, 16)
    axes[3].set_ylim(20, 105)
    axes[3].set_xlabel("位宽 B (bit)")
    axes[3].set_ylabel("SQNR (dB)")
    axes[3].set_title(r"$\mathrm{SQNR}=6.02B+1.76$ dB：每加 1 位约 6 dB", fontsize=10)
    axes[3].grid(True, ls="--")

    fig.suptitle("量化噪声模型：均匀分布误差与 6 dB/位 的 SQNR 直线", fontsize=11)
    return save(fig, "5.1", "quant-noise-sqnr", output_dir)


def _adc_chain(output_dir: Path | None) -> Path:
    """实际 ADC 链路五级框图，每级标注关键指标与贡献的误差类型。"""
    nodes = flow_nodes([
        ("s", "传感器 / 放大器\n信号调理、增益匹配\n指标：增益、带宽、噪声\n误差：放大器噪声、带宽不足", "start"),
        ("f", "抗混叠滤波器\n抑制带外分量\n指标：截止频率、阶数\n误差：残余混叠（不可逆）", "box"),
        ("sh", "采样保持 S/H\n冻结电压供转换\n指标：孔径抖动、保持稳定度\n误差：采样时刻偏差、电压下垂", "box"),
        ("q", "量化器\n幅度离散化\n指标：位宽 B、满量程\n误差：量化噪声（台阶平方/12）", "box"),
        ("e", "编码器\n生成数字字\n指标：编码方式、过载处理\n误差：削顶失真、谐波", "end"),
    ])
    edges = [
        ("s", "f", "模拟信号"),
        ("f", "sh", "带限信号"),
        ("sh", "q", "冻结电平"),
        ("q", "e", "量化电平"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.45", "nodesep": "0.35",
                     "label": "实际 ADC 链路：五级串联，每级都贡献误差，总信噪比低于任一级单独指标",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
    )
    return save_dot(dot, "5.1", "adc-chain", output_dir)


def _voice_adc_example(output_dir: Path | None) -> Path:
    """算一遍：3.4 kHz 语音、8 kHz 采样、12 位 2 V 满量程的采样余量与 SQNR 校验。"""
    fig, axes = panel_grid(3, width=4.3, height=3.4)

    # 采样余量：fs = 8 kHz，2 fmax = 6.8 kHz，副本从 4.6 kHz 开始。
    f = np.linspace(0, 8, 1600)
    fmax, fs = 3.4, 8.0
    base = np.clip(1 - f / fmax, 0, None)
    rep = np.clip(1 - np.abs(f - fs) / fmax, 0, None)
    axes[0].plot(f, base, color=PRIMARY, lw=1.8, label=r"语音基带 0~3.4 kHz")
    axes[0].fill_between(f, 0, base, color=PRIMARY, alpha=0.15)
    axes[0].plot(f, rep, color=SKY, lw=1.3, ls="--", label=r"首个副本（从 4.6 kHz 起）")
    axes[0].axvline(fs / 2, color=ORANGE, ls="--", lw=1.2)
    axes[0].text(fs / 2 + 0.12, 0.86, r"$f_s/2=4$ kHz", fontsize=8.5, color=ORANGE)
    axes[0].axvspan(fmax, fs - fmax, color=GREEN, alpha=0.25, lw=0)
    axes[0].text((fmax + fs - fmax) / 2, 0.28, "余量\n1.2 kHz", ha="center", fontsize=8.5, color="#1b6b4f")
    axes[0].set_xlim(0, 8)
    axes[0].set_ylim(0, 1.3)
    axes[0].set_xlabel("频率 (kHz)")
    axes[0].set_ylabel("归一化幅度")
    axes[0].set_title(r"采样合格：$2f_{max}=6.8$ kHz $<8$ kHz", fontsize=10)
    axes[0].grid(True, ls="--")
    axes[0].legend(loc="upper left", frameon=True, facecolor="white", edgecolor="none", fontsize=7.5)

    # 量化台阶：2 V / 4096 = 0.488 mV。
    delta_mv = 2000.0 / 4096.0
    levels = np.arange(0, 4) * delta_mv
    xs = np.array([0, 1.5])
    for i in range(len(levels) - 1):
        x0 = i * delta_mv
        axes[1].plot([x0, x0 + delta_mv], [levels[i], levels[i]], color=PRIMARY, lw=1.8)
        if i > 0:
            axes[1].plot([x0, x0], [levels[i - 1], levels[i]], color=PRIMARY, lw=1.2)
    axes[1].plot([0, 0], [0, levels[0]], color=PRIMARY, lw=1.2)
    axes[1].annotate("", xy=(0, levels[2]), xytext=(0, levels[1]),
                     arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    axes[1].text(0.06, (levels[1] + levels[2]) / 2, r"$\Delta=0.488$ mV", fontsize=9, color=SECONDARY)
    axes[1].text(0.75, 1.25, r"$2^{12}=4096$ 级台阶", fontsize=9, color="#333333")
    axes[1].set_xlim(-0.08, 1.55)
    axes[1].set_ylim(-0.08, 1.6)
    axes[1].set_xlabel("输入电压 (mV)")
    axes[1].set_ylabel("量化电平 (mV)")
    axes[1].set_title(r"12 位台阶：$\Delta=2/2^{12}=0.488$ mV", fontsize=10)
    axes[1].grid(True, ls="--")

    # SQNR 校验：12 位 74.0 dB，8 位 49.9 dB。
    bits = [8, 12]
    vals = [6.02 * 8 + 1.76, 6.02 * 12 + 1.76]
    bars = axes[2].bar(bits, vals, width=2.6, color=[SKY, PRIMARY], edgecolor="#333333", lw=0.8)
    for b, v in zip(bits, vals):
        axes[2].text(b, v + 2.0, "%.1f dB" % v, ha="center", fontsize=9, color="#333333")
    axes[2].annotate("", xy=(12, vals[1]), xytext=(12, vals[0]),
                     arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    axes[2].text(9.8, 86.0, "24 dB = 4 位 x 6 dB", ha="center", fontsize=8.5, color=SECONDARY)
    axes[2].set_xticks(bits, ["8 位", "12 位"])
    axes[2].set_xlim(5, 15)
    axes[2].set_ylim(0, 92)
    axes[2].set_xlabel("位宽 B (bit)")
    axes[2].set_ylabel("SQNR (dB)")
    axes[2].set_title(r"SQNR 校验：$6.02\times12+1.76=74.0$ dB", fontsize=10)
    axes[2].grid(True, ls="--", axis="y")

    fig.suptitle("算一遍：3.4 kHz 语音 + 8 kHz 采样 + 12 位 ADC（满量程 2 V）", fontsize=11)
    return save(fig, "5.1", "voice-adc-example", output_dir)
