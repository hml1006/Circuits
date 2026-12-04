"""5.8 多速率信号处理：2 倍抽取的频谱折叠与多相分解结构。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Rectangle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.8"]


def _decimation_spectrum(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.2))

    ax1.axvspan(0, 2, color=OKABE_ITO["yellow"], alpha=0.18)
    ax1.axvline(2, color=SECONDARY, linestyle="--", linewidth=1.3)
    m, s, _ = ax1.stem([1, 3], [1.0, 0.7], basefmt=" ")
    m.set_color(PRIMARY)
    s.set_color([PRIMARY, OKABE_ITO["grey"]])
    s.set_linewidth(2.0)
    ax1.set_xlim(0, 4.2)
    ax1.set_ylim(0, 1.35)
    ax1.set_xticks([0, 1, 2, 3, 4])
    ax1.set_xlabel("频率 (kHz)，原采样率 $f_s=8$ kHz")
    ax1.set_ylabel("幅度")
    ax1.set_title("抽取前：1 kHz 有用信号与 3 kHz 干扰，先低通到 2 kHz 以内")
    ax1.grid(True, axis="y", linestyle="--")
    ax1.text(2.08, 0.28, "抗混叠低通\n截止 2 kHz", fontsize=9, color=SECONDARY)
    ax1.text(3.0, 0.86, "3 kHz 必须先滤掉", ha="center", fontsize=9,
             color=OKABE_ITO["grey"])
    ax1.text(0.06, 1.18, "通带", fontsize=9, color=OKABE_ITO["grey"])

    m, s, _ = ax2.stem([1], [1.0], basefmt=" ", label="保留的 1 kHz 信号")
    m.set_color(PRIMARY)
    s.set_color(PRIMARY)
    s.set_linewidth(2.0)
    m2, s2, _ = ax2.stem([1.06], [0.7], basefmt=" ",
                         label="3 kHz 折叠到 1 kHz（未滤波）")
    m2.set_color(SECONDARY)
    s2.set_color(SECONDARY)
    s2.set_linewidth(2.0)
    s2.set_linestyle((0, (4, 3)))
    ax2.text(1.18, 0.52, "$3\\,\\mathrm{kHz}\\rightarrow 4-3=1\\,\\mathrm{kHz}$",
             fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 3.2)
    ax2.set_ylim(0, 1.35)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_xlabel("频率 (kHz)，抽取后采样率 4 kHz")
    ax2.set_ylabel("幅度")
    ax2.set_title("抽取后：频谱压缩 2 倍；3 kHz 若无低通就叠到 1 kHz 上")
    ax2.grid(True, axis="y", linestyle="--")
    ax2.legend(loc="lower right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})

    fig.tight_layout()
    return save_svg(fig, "5.8", "decimation-spectrum", output_dir)


def _polyphase(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.annotate("", xy=(0.95, 1.5), xytext=(0.1, 1.5),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(0.05, 1.68, "$x[n]$", fontsize=11)
    ax.add_patch(Circle((1.15, 1.5), 0.18, facecolor="white",
                        edgecolor=OKABE_ITO["black"], linewidth=1.3, zorder=4))
    ax.plot([1.33, 1.62], [1.5, 1.5], color=OKABE_ITO["black"], linewidth=1.2)
    ax.plot([1.62, 1.62], [0.55, 2.45], color=OKABE_ITO["black"],
            linewidth=1.2)
    ax.text(1.15, 1.05, "旋转开关\n（分相）", ha="center", fontsize=9)

    ys = [2.45, 1.5, 0.55]
    labels = ["$E_0(z)$", "$E_1(z)$", "$E_2(z)$"]
    for y, lab in zip(ys, labels):
        ax.annotate("", xy=(2.55, y), xytext=(1.62, y),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY,
                                    linewidth=1.2))
        ax.add_patch(Rectangle((2.55, y - 0.26), 1.05, 0.52,
                               facecolor="#EAF2F8", edgecolor=PRIMARY,
                               linewidth=1.2))
        ax.text(3.08, y, lab, ha="center", va="center", fontsize=10)
        ax.annotate("", xy=(4.55, 1.5), xytext=(3.6, y),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY,
                                    linewidth=1.0,
                                    connectionstyle="arc3,rad=0.08"))
        ax.text(3.85, y + 0.08, "$\\downarrow 3$", fontsize=8.5,
                color=OKABE_ITO["grey"])

    ax.plot([4.55, 4.55], [0.45, 2.55], color=OKABE_ITO["black"],
            linewidth=1.2)
    ax.annotate("", xy=(5.25, 1.5), xytext=(4.55, 1.5),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(5.3, 1.5, "$y[n]$", va="center", fontsize=11)

    ax.text(3.05, 3.05, "先分相，每个子滤波器只处理 1/3 的样本",
            ha="center", fontsize=10, color=ACCENT)
    ax.text(3.05, -0.15, "乘加量约降为原来的 $1/M$，等效于把滤波搬到降采样之后",
            ha="center", fontsize=9.5, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 5.8)
    ax.set_ylim(-0.45, 3.3)
    ax.axis("off")
    ax.set_title("$M=3$ 抽取的多相结构：分相后子滤波器工作在 $f_s/3$")
    fig.tight_layout()

    return save_svg(fig, "5.8", "polyphase-decimation", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _decimation_spectrum(output_dir),
        _polyphase(output_dir),
    ]
