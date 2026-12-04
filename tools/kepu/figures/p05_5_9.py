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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_periodogram_vs_welch(output_dir)]
