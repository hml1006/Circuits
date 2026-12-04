"""5.5 快速傅里叶变换：8 点 DIT 蝶形流图与奇偶分解频谱。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.5"]

_N = 8
_BITREV = [0, 4, 2, 6, 1, 5, 3, 7]


def _dit_butterfly(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    colors = [OKABE_ITO["grey"], PRIMARY, SECONDARY, ACCENT]
    stage_names = ["位反转输入", "第 1 级", "第 2 级", "第 3 级（输出）"]

    for x in range(4):
        for i in range(_N):
            ax.add_patch(
                Circle((x, _N - 1 - i), 0.07, facecolor="white",
                       edgecolor=OKABE_ITO["black"], linewidth=1.0, zorder=4)
            )

    for s in range(3):
        span = 2 ** s
        for group in range(0, _N, 2 * span):
            for i in range(group, group + span):
                j = i + span
                y1, y2 = _N - 1 - i, _N - 1 - j
                for (ya, yb) in ((y1, y1), (y1, y2), (y2, y1), (y2, y2)):
                    ax.plot([s, s + 1], [ya, yb], color=colors[s + 1],
                            linewidth=1.1, alpha=0.75, zorder=2)

    for i in range(_N):
        ax.text(-0.22, _N - 1 - i, f"$x[{_BITREV[i]}]$",
                ha="right", va="center", fontsize=9)
        ax.text(3.22, _N - 1 - i, f"$X[{i}]$",
                ha="left", va="center", fontsize=9)

    for x, name in enumerate(stage_names):
        ax.text(x, -1.05, name, ha="center", va="top", fontsize=10)

    ax.annotate("每个蝶形：\n$A=P+WQ$\n$B=P-WQ$",
                xy=(2.5, 3.5), xytext=(3.45, 1.6), fontsize=9.5,
                color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.2))
    ax.text(1.5, -0.45, "跨距 1", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(2.5, -0.45, "跨距 2", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(3.5, -0.45, "跨距 4", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])

    ax.set_xlim(-0.95, 4.35)
    ax.set_ylim(-1.55, 7.65)
    ax.axis("off")
    ax.set_title("8 点按时间抽取 FFT：输入位反转，3 级蝶形，输出自然序")
    fig.tight_layout()

    return save_svg(fig, "5.5", "fft-butterfly-flow", output_dir)


def _spectrum_split(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    x = np.arange(1, 9, dtype=float)
    n = np.arange(_N)
    X = np.array([np.sum(x * np.exp(-1j * 2 * np.pi * k * n / _N)) for k in range(_N)])
    even, odd = x[0::2], x[1::2]
    k4 = np.arange(4)
    E = np.array([np.sum(even * np.exp(-1j * 2 * np.pi * k * k4 / 4)) for k in range(4)])
    O = np.array([np.sum(odd * np.exp(-1j * 2 * np.pi * k * k4 / 4)) for k in range(4)])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.4))

    m1, s1, _ = ax1.stem(n[0::2], even, basefmt=" ", label="偶序列 $x[0,2,4,6]$")
    m1.set_color(PRIMARY)
    s1.set_color(PRIMARY)
    s1.set_linewidth(1.6)
    m2, s2, _ = ax1.stem(n[1::2], odd, basefmt=" ", label="奇序列 $x[1,3,5,7]$")
    m2.set_color(SECONDARY)
    s2.set_color(SECONDARY)
    s2.set_linewidth(1.6)
    ax1.legend(loc="upper left", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})
    ax1.set_xticks(n)
    ax1.set_xlim(-0.6, _N - 0.4)
    ax1.set_ylim(0, 9.5)
    ax1.set_xlabel("样本序号 $n$")
    ax1.set_ylabel("$x[n]$")
    ax1.set_title("时域：偶数下标 $x[0,2,4,6]$ 与奇数下标 $x[1,3,5,7]$ 各成一路")
    ax1.grid(True, axis="y", linestyle="--")
    for i, v in enumerate(x):
        ax1.text(i, v + 0.3, f"{v:.0f}", ha="center", fontsize=8.5)
    ax1.text(4.35, 8.7, "两路各做 $N/2=4$ 点 DFT，再用蝶形合并",
             fontsize=9, color=OKABE_ITO["grey"])

    m, s, _ = ax2.stem(k4 - 0.12, np.abs(E), basefmt=" ",
                       label="$|E[k]|$：偶序列 4 点 DFT")
    m.set_color(PRIMARY)
    s.set_color(PRIMARY)
    m, s, _ = ax2.stem(k4 + 0.12, np.abs(O), basefmt=" ",
                       label="$|O[k]|$：奇序列 4 点 DFT")
    m.set_color(SECONDARY)
    s.set_color(SECONDARY)
    m, s, _ = ax2.stem(k4 + 0.34, np.abs(X[:4]) * 0.62, basefmt=" ",
                       label="$|X[k]|$（归一化显示）")
    m.set_color(ACCENT)
    s.set_color(ACCENT)
    s.set_linewidth(1.2)
    ax2.set_xticks(k4)
    ax2.set_xlim(-0.6, 3.7)
    ax2.set_ylim(0, 24)
    ax2.set_xlabel("子频谱序号 $k$")
    ax2.set_ylabel("幅度")
    ax2.set_title("频域：$X[k]=E[k]+W_8^kO[k]$，$X[k+4]=E[k]-W_8^kO[k]$")
    ax2.grid(True, axis="y", linestyle="--")
    ax2.legend(loc="upper right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})
    ax2.annotate("同一个 $E[k],O[k]$ 算出两个输出频点",
                 xy=(0.12, 20), xytext=(1.05, 21.5), fontsize=9,
                 color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.1))
    fig.tight_layout()

    return save_svg(fig, "5.5", "fft-spectrum-split", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _dit_butterfly(output_dir),
        _spectrum_split(output_dir),
    ]
