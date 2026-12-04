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
    return [save_svg(fig, "5.14", "am-fm", output_dir)]
