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
    return [save_svg(fig, "5.1", "sampling-spectrum", output_dir)]
