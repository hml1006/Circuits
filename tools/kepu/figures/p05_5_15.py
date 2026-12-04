"""5.15 模拟信号数字化：抽样、量化与 PCM 编码三步。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.15"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fs = 8.0
    t = np.linspace(0.0, 1.2, 2000)
    analog = 0.5 + 0.34 * np.sin(2 * np.pi * 1.0 * t) + 0.08 * np.sin(2 * np.pi * 3.0 * t)
    tn = np.arange(0.0, 1.2, 1 / fs)
    xn = 0.5 + 0.34 * np.sin(2 * np.pi * 1.0 * tn) + 0.08 * np.sin(2 * np.pi * 3.0 * tn)

    bits = 3
    levels = 2**bits
    qn = np.round(np.clip(xn, 0, 1) * (levels - 1)) / (levels - 1)
    codes = [format(int(round(v * (levels - 1))), f"0{bits}b") for v in qn]

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(8.8, 7.2), sharex=True,
        gridspec_kw={"height_ratios": [1.25, 1.0, 0.55]},
    )

    ax1.plot(t, analog, color=PRIMARY, lw=1.8, label="连续信号 $m(t)$")
    markerline, stemlines, baseline = ax1.stem(tn, xn, basefmt=" ")
    markerline.set_color(SECONDARY)
    stemlines.set_color(SECONDARY)
    stemlines.set_linestyle(":")
    baseline.set_visible(False)
    ax1.set_ylabel("幅度 (V)")
    ax1.set_title("第 1 步 抽样：每隔 $T_s$ 取一个样本")
    ax1.set_ylim(-0.02, 1.08)
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=9)
    ax1.annotate("", xy=(tn[1], 1.02), xytext=(tn[0], 1.02),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.1))
    ax1.text((tn[0] + tn[1]) / 2, 1.03, "$T_s$", ha="center",
             fontsize=9, color=ACCENT)

    for lev in np.linspace(0, 1, levels):
        ax2.axhline(lev, color=OKABE_ITO["grey"], lw=0.6, linestyle="--")
    ax2.step(tn, qn, where="post", color=SECONDARY, lw=1.6, label="量化后电平")
    ax2.plot(tn, qn, "o", color=SECONDARY, ms=5)
    ax2.set_ylabel("量化电平")
    ax2.set_title("第 2 步 量化：把连续幅度吸附到 $N=2^b$ 个台阶")
    ax2.set_ylim(-0.06, 1.06)
    ax2.grid(True, axis="x", linestyle="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=9)
    ax2.annotate("量化间隔 $\\Delta$", xy=(0.82, 6 / 7), xytext=(0.92, 0.42),
                 fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax3.set_ylim(-0.2, 1.2)
    ax3.set_yticks([])
    ax3.set_xlabel("时间 (s)")
    ax3.set_title("第 3 步 编码：每个电平写成 3 位二进制码字")
    for x0, code in zip(tn, codes):
        ax3.text(x0, 0.5, code, ha="center", va="center", fontsize=8.5,
                 color=OKABE_ITO["black"],
                 bbox=dict(boxstyle="round,pad=0.18", facecolor="#EAF2F8",
                           edgecolor=PRIMARY, linewidth=0.8))
    ax3.axhline(0.5, color=OKABE_ITO["grey"], lw=0.8, zorder=0)
    ax3.set_xlim(0, 1.2)

    fig.tight_layout()
    return [save_svg(fig, "5.15", "sampling-quantization", output_dir)]
