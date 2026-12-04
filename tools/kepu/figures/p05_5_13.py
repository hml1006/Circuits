"""5.13 信息论基础：熵、信道容量与编码增益。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.13"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.2, 4.2))

    # (a) 二元熵
    p = np.linspace(1e-4, 1 - 1e-4, 800)
    h = -p * np.log2(p) - (1 - p) * np.log2(1 - p)
    ax1.plot(p, h, color=PRIMARY, lw=2.0)
    ax1.plot([0.5], [1.0], "o", color=SECONDARY, ms=7)
    ax1.annotate("等概率\n$H_{\\max}=1$ bit", xy=(0.5, 1.0), xytext=(0.56, 0.28),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("符号概率 $p$")
    ax1.set_ylabel("熵 $H(p)$ (bit/符号)")
    ax1.set_title("二元信源：越确定，熵越小")
    ax1.grid(True, linestyle="--")

    # (b) 香农容量谱效率
    snr_db = np.linspace(-5, 30, 600)
    eta = np.log2(1 + 10 ** (snr_db / 10))
    ax2.plot(snr_db, eta, color=PRIMARY, lw=2.0)
    ax2.plot([20], [np.log2(1 + 100)], "o", color=SECONDARY, ms=7)
    ax2.annotate("20 dB → 6.66 bit/s/Hz",
                 xy=(20, np.log2(101)), xytext=(2.0, 7.2),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_xlim(-5, 30)
    ax2.set_ylim(0, 10.5)
    ax2.set_xlabel("信噪比 $S/N$ (dB)")
    ax2.set_ylabel("谱效率 $C/B$ (bit/s/Hz)")
    ax2.set_title("香农公式：容量随信噪比对数增长")
    ax2.grid(True, linestyle="--")

    # (c) 编码增益（达到 BER=1e-5 所需 Eb/N0）
    labels = ["未编码 BPSK", "编码后 (R=1/2)", "香农极限"]
    values = [9.6, 4.5, 0.0]
    colors = [SECONDARY, PRIMARY, ACCENT]
    ypos = np.arange(len(labels))[::-1]
    ax3.barh(ypos, values, color=colors, height=0.55, alpha=0.9)
    for y, v in zip(ypos, values):
        ax3.text(v + 0.15, y, "%.1f dB" % v, va="center", fontsize=9)
    ax3.set_yticks(ypos)
    ax3.set_yticklabels(labels, fontsize=9)
    ax3.set_xlim(0, 12)
    ax3.set_ylim(-0.6, 2.95)
    ax3.set_xlabel("达到 BER $=10^{-5}$ 所需 $E_b/N_0$ (dB)")
    ax3.set_title("编码增益：用冗余换约 5 dB")
    ax3.grid(True, linestyle="--", axis="x")
    ax3.annotate("", xy=(9.6, 2.45), xytext=(4.5, 2.45),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.1))
    ax3.text(7.05, 2.60, "约 5.1 dB", ha="center",
             fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return [save_svg(fig, "5.13", "entropy-capacity", output_dir)]
