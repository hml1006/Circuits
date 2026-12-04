"""5.10 定点实现与量化误差：Q1.15 位权布局与舍入误差。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import (
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.10"]


def _q15_layout(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.2, 3.0))
    ax.set_xlim(-0.2, 16.2)
    ax.set_ylim(-2.0, 2.15)
    ax.axis("off")

    for i in range(16):
        bit = 15 - i
        is_sign = bit == 15
        ax.add_patch(
            Rectangle(
                (i, 0),
                1,
                0.9,
                facecolor="#F6D6C8" if is_sign else "#DCEEF8",
                edgecolor=SECONDARY if is_sign else PRIMARY,
                linewidth=1.4,
            )
        )
        ax.text(i + 0.5, 0.45, f"b{bit}", ha="center", va="center", fontsize=9)
        weight = "$-2^{0}$" if is_sign else f"$2^{{-{15 - bit}}}$"
        ax.text(
            i + 0.5,
            -0.3,
            weight,
            ha="center",
            va="center",
            fontsize=7.4,
            color=OKABE_ITO["grey"],
        )

    ax.annotate(
        "",
        xy=(1.02, 0.95),
        xytext=(1.02, 1.45),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.3),
    )
    ax.text(1.18, 1.52, "隐含小数点", ha="left", va="bottom",
            fontsize=9.5, color=SECONDARY)

    ax.text(8, 1.86, "Q1.15（Q15）：1 位符号 + 15 位小数，共 16 位",
            ha="center", va="center", fontsize=12)
    ax.text(8, -1.0,
            "可表示范围 $[-1,\\;1-2^{-15}]$；LSB $=2^{-15}\\approx3.05\\times10^{-5}$",
            ha="center", va="center", fontsize=10.5, color=PRIMARY)
    ax.text(8, -1.55,
            "同一串比特，Q 格式不同则数值不同：格式是约定，不是数据本身",
            ha="center", va="center", fontsize=9.5, color=SECONDARY)

    fig.tight_layout()
    return save_svg(fig, "5.10", "q15-layout", output_dir)


def _rounding_error(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    rng = np.random.default_rng(7)
    lsb = 0.5

    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.2))

    ax = axes[0]
    x = np.linspace(-2.2, 2.2, 1000)
    q = np.round(x / lsb) * lsb
    ax.plot(x, q, color=PRIMARY, linewidth=1.8, label="量化输出")
    ax.plot(x, x, color=OKABE_ITO["grey"], linewidth=1.0,
            linestyle="--", label="$y=x$")
    ax.axvline(0.8, color=SECONDARY, linewidth=0.8, linestyle=":")
    ax.annotate(
        "误差 $\\leq$ LSB/2",
        xy=(0.8, 1.0),
        xytext=(0.15, 1.55),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.0),
    )
    ax.set_xlabel("输入 $x$")
    ax.set_ylabel("量化值 $Q(x)$")
    ax.set_title("就近取格：误差有界")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(True, linestyle="--")

    ax = axes[1]
    n = np.arange(200)
    xin = rng.uniform(-2, 2, size=n.size)
    err = np.round(xin / lsb) * lsb - xin
    ax.plot(n, err, ".", color=PRIMARY, markersize=4)
    ax.axhline(lsb / 2, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.axhline(-lsb / 2, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("误差 $e[n]$")
    ax.set_title("误差波形：限制在 $\\pm$LSB/2")
    ax.set_ylim(-0.42, 0.42)
    ax.grid(True, axis="y", linestyle="--")

    ax = axes[2]
    ax.hist(err, bins=15, density=True, color="#9EC9E2",
            edgecolor=PRIMARY, linewidth=0.8)
    ax.axhline(1 / lsb, color=SECONDARY, linewidth=1.4, linestyle="--",
               label="均匀分布 $1/\\mathrm{LSB}$")
    ax.set_xlabel("误差 $e$")
    ax.set_ylabel("概率密度")
    ax.set_title("方差 $=\\mathrm{LSB}^2/12$")
    ax.legend(frameon=False, loc="upper right")
    ax.grid(True, axis="y", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.10", "quantization-error", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _q15_layout(output_dir),
        _rounding_error(output_dir),
    ]
