"""2.23 PWM：占空比与平均电压，以及 SPWM 的谐波分布。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.23"]


def _duty(output_dir: Path | None) -> Path:
    """三种占空比的开关波形与平均电压。"""
    plt = setup_matplotlib()

    fig, axes = plt.subplots(3, 1, figsize=(6.8, 4.6), sharex=True)
    duties = [0.25, 0.50, 0.75]
    for ax, d in zip(axes, duties):
        for k in (0, 1):
            ax.axvspan(k, k + d, color=PRIMARY, alpha=0.22)
            ax.hlines(1, k, k + d, color=PRIMARY, linewidth=1.6)
            ax.hlines(0, k + d, k + 1, color=PRIMARY, linewidth=1.6)
            ax.vlines(k, 0, 1, color=PRIMARY, linewidth=1.6)
            ax.vlines(k + d, 0, 1, color=PRIMARY, linewidth=1.6)
        ax.axhline(d, color=SECONDARY, linestyle="--", linewidth=1.2)
        ax.text(1.98, d + 0.10, f"$D={d:.2f}$", ha="right", fontsize=9, color=SECONDARY)
        ax.set_xlim(0, 2.0)
        ax.set_xticks([0, 0.5, 1, 1.5, 2])
        ax.set_ylim(-0.1, 1.25)
        ax.set_yticks([0, 1])
        ax.set_ylabel("$v_g$")
        ax.grid(True, linestyle="--")

    axes[-1].set_xlabel("时间 $t/T_s$")
    axes[0].set_title("占空比就是“开”的时间比例，虚线是其平均值")
    fig.tight_layout()
    return save_svg(fig, "2.23", "pwm-duty", output_dir)


def _spectrum(output_dir: Path | None) -> Path:
    """SPWM 输出频谱：低次谐波很小，谐波成簇出现在载波频率附近。"""
    plt = setup_matplotlib()
    fm, fc, ma = 50.0, 1050.0, 0.8
    fs = 200000.0
    t = np.arange(0, 0.4, 1 / fs)
    vm = ma * np.sin(2 * np.pi * fm * t)
    tri = 2 * np.abs(2 * ((fc * t) % 1.0) - 1) - 1
    vo = np.sign(vm - tri)

    spec = np.fft.rfft(vo * np.hanning(len(vo)))
    freqs = np.fft.rfftfreq(len(vo), 1 / fs)
    amp = np.abs(spec) / (np.abs(spec).max())
    orders = freqs / fm

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    mask = (orders >= 0) & (orders <= 50)
    ax.vlines(orders[mask], 0, amp[mask], color=PRIMARY, linewidth=1.2)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("谐波次数（相对基波频率 $f_m$）")
    ax.set_ylabel("相对幅值")
    ax.set_title("SPWM：低次谐波很小，谐波簇在 $m_f$ 附近")

    ax.annotate("基波 $f_m$", xy=(1, amp[np.argmin(np.abs(orders - 1))]),
                xytext=(4, 0.9), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("$m_f\\approx21$\n载波簇", xy=(21, 0.35), xytext=(24, 0.62),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.annotate("$2m_f\\approx42$", xy=(42, 0.15), xytext=(43, 0.45),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.23", "spwm-spectrum", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_duty(output_dir), _spectrum(output_dir)]
