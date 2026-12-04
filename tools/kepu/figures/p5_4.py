"""5.4 离散傅里叶变换：DTFT 频域采样与圆周卷积卷绕示意。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.4"]


def _dft_sampling(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    N = 8
    n = np.arange(N)
    x = np.array([0.2, 0.9, 0.5, -0.3, 0.8, 0.4, -0.2, 0.1])
    w = np.linspace(0.0, 2 * np.pi, 1200)
    X = np.array([np.sum(x * np.exp(-1j * ww * n)) for ww in w])
    wk = 2 * np.pi * np.arange(N) / N
    Xk = np.array([np.sum(x * np.exp(-1j * ww * n)) for ww in wk])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.6))

    markerline, stemlines, baseline = ax1.stem(n, x)
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    baseline.set_visible(False)
    ax1.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax1.set_xlim(-0.6, N - 0.4)
    ax1.set_ylim(-0.6, 1.15)
    ax1.set_xticks(n)
    ax1.set_xlabel("样本序号 $n$")
    ax1.set_ylabel("$x[n]$")
    ax1.set_title("时域：长度 $N=8$ 的有限长序列")
    ax1.grid(True, axis="y", linestyle="--")

    ax2.plot(w / (2 * np.pi), np.abs(X), color=OKABE_ITO["grey"], linewidth=1.4,
             label="DTFT 连续谱 $|X(e^{j\\omega})|$")
    markerline, stemlines, baseline = ax2.stem(
        wk / (2 * np.pi), np.abs(Xk), basefmt=" "
    )
    markerline.set_color(SECONDARY)
    stemlines.set_color(SECONDARY)
    stemlines.set_linewidth(1.4)
    ax2.set_xlim(-0.02, 1.02)
    ax2.set_ylim(0, np.abs(X).max() * 1.22)
    ax2.set_xticks(np.arange(0, N + 1) / N)
    ax2.set_xticklabels([str(k) for k in range(N + 1)])
    ax2.set_xlabel("归一化频率 $\\omega/(2\\pi)$，刻度数字为频点序号 $k$")
    ax2.set_ylabel("幅度")
    ax2.set_title("频域：在 $\\omega_k=2\\pi k/N$ 处采样，得到 DFT 的 $N$ 个频点")
    ax2.grid(True, linestyle="--")

    y_arrow = np.abs(X).max() * 1.12
    ax2.annotate(
        "",
        xy=(1.0 / N, y_arrow),
        xytext=(2.0 / N, y_arrow),
        arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.2),
    )
    ax2.text(
        1.5 / N,
        y_arrow * 0.88,
        "间隔 $\\Delta\\omega=2\\pi/N$",
        ha="center",
        va="top",
        color=ACCENT,
        fontsize=10,
    )
    ax2.legend(loc="upper right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 9})
    fig.tight_layout()

    return save_svg(fig, "5.4", "dft-sampling", output_dir)


def _circular_convolution(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    N = 8
    angles = np.pi / 2 + 2 * np.pi * np.arange(N) / N
    pos = np.c_[np.cos(angles), np.sin(angles)]

    fig, ax = plt.subplots(figsize=(5.8, 5.4))
    ax.add_patch(
        Circle((0, 0), 1.0, fill=False, linestyle="--",
               linewidth=1.3, color=OKABE_ITO["grey"])
    )

    for i, (px, py) in enumerate(pos):
        ax.add_patch(
            Circle((px, py), 0.115, facecolor="#EAF2F8",
                   edgecolor=PRIMARY, linewidth=1.6, zorder=3)
        )
        ax.text(px, py, str(i), ha="center", va="center",
                fontsize=11, zorder=4)

    for i in range(N):
        start = pos[i] * 1.17
        end = pos[(i + 1) % N] * 1.17
        ax.add_patch(
            FancyArrowPatch(
                start, end, connectionstyle="arc3,rad=-0.16",
                arrowstyle="-|>", mutation_scale=9,
                color=OKABE_ITO["grey"], linewidth=0.9,
            )
        )

    seam = (pos[7] + pos[0]) / 2 * 1.42
    ax.annotate(
        "索引 7 之后接回 0\n（mod 8 卷绕）",
        xy=seam,
        xytext=(-0.98, 1.02),
        fontsize=10,
        color=SECONDARY,
        ha="center",
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.2),
    )

    ax.add_patch(
        FancyArrowPatch(
            pos[5] * 0.58, pos[1] * 0.58,
            connectionstyle="arc3,rad=0.32",
            arrowstyle="-|>", mutation_scale=13,
            color=SECONDARY, linewidth=1.8,
        )
    )
    ax.text(0, 0, "$x_2[(n-m)\\,\\mathrm{mod}\\,N]$\n沿圆环反向滑动",
            ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(0, -0.38, "每个 $n$：对应位置逐格相乘后求和",
            ha="center", va="center", fontsize=9.5)

    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.45, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("$N=8$ 圆周卷积：序列首尾相接，越界样本卷回首部")
    fig.tight_layout()

    return save_svg(fig, "5.4", "circular-convolution", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _dft_sampling(output_dir),
        _circular_convolution(output_dir),
    ]
