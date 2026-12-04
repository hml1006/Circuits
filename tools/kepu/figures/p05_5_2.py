"""5.2 离散时间信号与系统：卷积图解法与一阶递归稳定性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.2"]


def _stem(ax, n, v, color):
    markerline, stemlines, _ = ax.stem(n, v, basefmt=" ")
    markerline.set_color(color)
    stemlines.set_color(color)
    stemlines.set_linewidth(1.4)
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
    ax.grid(True, linestyle="--", axis="y")


def _convolution(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    x = np.array([1.0, 2.0, 0.5])
    h = np.array([1.5, -0.5])
    nx = np.arange(0, 3)
    nh = np.arange(0, 2)
    y = np.convolve(x, h)
    ny = np.arange(0, len(y))

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 5.8))

    _stem(axes[0, 0], nx, x, PRIMARY)
    axes[0, 0].set_title("① 输入 $x[k]$", fontsize=10.5)
    axes[0, 0].set_xlim(-1, 5)
    axes[0, 0].set_ylim(-0.6, 2.4)

    _stem(axes[0, 1], np.arange(-1, 1), h[::-1], ACCENT)
    axes[0, 1].set_title("② 折叠：$h[-k]$", fontsize=10.5)
    axes[0, 1].set_xlim(-3, 3)
    axes[0, 1].set_ylim(-0.6, 2.4)

    n_show = 2
    h_shift = np.zeros(6)
    for k in range(len(h)):
        idx = n_show - k
        if 0 <= idx < len(h_shift):
            h_shift[idx] = h[k]
    _stem(axes[1, 0], np.arange(6), h_shift, SECONDARY)
    axes[1, 0].set_title("③ 平移 $n=2$：$h[2-k]$", fontsize=10.5)
    axes[1, 0].set_xlim(-1, 5)
    axes[1, 0].set_ylim(-0.6, 2.4)

    _stem(axes[1, 1], ny, y, PRIMARY)
    for i in ny:
        axes[1, 1].text(i, y[i] + 0.12, "%.2f" % y[i], ha="center", fontsize=8.5)
    axes[1, 1].set_title("④ 逐点相乘求和：$y[n]=x*h$", fontsize=10.5)
    axes[1, 1].set_xlim(-1, 5)
    axes[1, 1].set_ylim(-0.6, 3.4)

    for ax in axes.flat:
        ax.set_xlabel("样本序号")
        ax.set_ylabel("幅度")

    fig.suptitle("线性卷积：反折 → 平移 → 相乘 → 累加", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "5.2", "convolution-steps", output_dir)


def _recursion(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    n = np.arange(0, 21)
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    cases = [
        (0.6, PRIMARY, "稳定：$|a|<1$，逐渐衰减"),
        (1.0, OKABE_ITO["orange"], "临界：$|a|=1$，等幅保持"),
        (1.08, SECONDARY, "发散：$|a|>1$，越走越大"),
    ]
    for a, color, label in cases:
        ax.plot(n, a ** n, "o-", color=color, ms=3.8, lw=1.5, label=label)

    ax.axhline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax.set_xlim(0, 20)
    ax.set_ylim(-0.1, 5.2)
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("$h[n]=a^n$")
    ax.set_title("一阶递归 $y[n]=a\\,y[n-1]+(1-a)x[n]$ 的冲激响应")
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.text(1.0, 2.45, "极点大小 $|a|$ 决定衰减还是发散",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.2", "recursion-stability", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_convolution(output_dir), _recursion(output_dir)]
