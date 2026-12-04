"""3.9 数模与模数转换：采样保持、量化误差与 SAR ADC 架构。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.9"]


def _sample_hold(ax):
    plt = setup_matplotlib()
    t = np.linspace(0, 2, 1600)
    signal = 1.0 + 0.8 * np.sin(2 * np.pi * 1.0 * t)
    sample_t = np.arange(0, 2.0001, 0.25)
    sample_v = 1.0 + 0.8 * np.sin(2 * np.pi * 1.0 * sample_t)
    held = sample_v[np.searchsorted(sample_t, t, side="right") - 1]

    ax.plot(t, signal, color=OKABE_ITO["grey"], linewidth=1.2, label="模拟输入")
    ax.plot(t, held, color=PRIMARY, drawstyle="steps-post", linewidth=2.0, label="保持输出")
    ax.plot(sample_t, sample_v, "o", color=SECONDARY, markersize=4.5)
    ax.annotate("", xy=(0.75, 0.18), xytext=(0.5, 0.18),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], linewidth=1.0))
    ax.text(0.625, 0.24, "$T_s$", ha="center", fontsize=10)
    ax.text(0.62, 2.02, "取样瞬间记下电压", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2.2)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("电压 (V)")
    ax.set_title("采样保持：按 $T_s$ 取样，其余时间保持", fontsize=11, pad=6)
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper right", fontsize=8.5, frameon=False)


def _quantization(ax):
    plt = setup_matplotlib()
    levels = 8
    x = np.linspace(0, 1, 800)
    q = np.floor(x * levels) / levels + 0.5 / levels
    ax.plot([0, 1], [0, 1], color=OKABE_ITO["grey"], linestyle="--", linewidth=1.1)
    ax.plot(x, q, color=PRIMARY, drawstyle="steps-post", linewidth=2.0)
    ax.axhspan(6 / levels, 7 / levels, color=SECONDARY, alpha=0.12)
    ax.annotate("", xy=(0.88, 6 / levels), xytext=(0.88, 7 / levels),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, linewidth=1.1))
    ax.text(0.9, 6.5 / levels, "LSB", fontsize=10, color=SECONDARY, va="center")
    ax.annotate("", xy=(0.5, 4 / levels), xytext=(0.5, 4.5 / levels),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.1))
    ax.text(0.52, 4.25 / levels, "$\\frac{1}{2}$LSB", fontsize=9, color=ACCENT, va="center")
    ax.text(0.05, 0.93, "量化误差不超过半格", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("输入电压 / $V_{ref}$")
    ax.set_ylabel("量化输出 / $V_{ref}$")
    ax.set_title("量化：阶梯近似，误差 $\\leq\\pm\\frac{1}{2}$LSB", fontsize=11, pad=6)
    ax.grid(True, linestyle="--")


def _sar_arch(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("SAR ADC：DAC 逐位试探，$n$ 个时钟定 $n$ 位", fontsize=11, pad=6)

    boxes = [
        ((0.1, 4.1), 1.5, 1.2, "抗混叠\n低通"),
        ((2.1, 4.1), 1.4, 1.2, "采样\n保持"),
        ((4.0, 4.1), 1.3, 1.2, "比较器"),
        ((6.0, 4.1), 1.7, 1.2, "SAR\n逻辑"),
        ((4.0, 1.9), 1.3, 1.0, "DAC"),
    ]
    for (xy, w, h, text) in boxes:
        ax.add_patch(plt.Rectangle(xy, w, h, facecolor="white", edgecolor=PRIMARY, linewidth=1.6))
        ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center",
                fontsize=10, color=PRIMARY)

    def arrow(start, end, color=OKABE_ITO["black"]):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle="->", color=color, linewidth=1.3))

    arrow((0.0, 4.7), (0.1, 4.7))
    ax.text(-0.05, 4.95, "$V_{in}$", ha="left", fontsize=10)
    arrow((1.6, 4.7), (2.1, 4.7))
    arrow((3.5, 4.7), (4.0, 4.7))
    arrow((5.3, 4.7), (6.0, 4.7), SECONDARY)
    arrow((7.7, 4.7), (8.6, 4.7), ACCENT)
    ax.text(8.65, 4.7, "数字码", va="center", fontsize=10, color=ACCENT)
    arrow((6.6, 4.1), (6.6, 3.3), PRIMARY)
    arrow((6.6, 2.9), (5.3, 2.4), PRIMARY)
    arrow((4.65, 2.9), (4.65, 4.1), PRIMARY)
    ax.text(5.6, 2.05, "反馈试探", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(4.05, 1.45, "$V_{ref}$", fontsize=9, color=OKABE_ITO["grey"])
    ax.annotate("", xy=(4.65, 1.9), xytext=(4.65, 1.55),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=1.0))
    ax.text(0.1, 5.45, "模拟输入", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(2.0, 3.45, "转换期间电压不变，比较才有效", fontsize=9, color=OKABE_ITO["grey"])


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(13.4, 4.4), gridspec_kw={"width_ratios": [1.0, 0.95, 1.15]}
    )
    _sample_hold(ax1)
    _quantization(ax2)
    _sar_arch(ax3)
    fig.tight_layout()
    return [save_svg(fig, "3.9", "sample-quantize-adc", output_dir)]
