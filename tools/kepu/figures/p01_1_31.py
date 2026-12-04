"""1.31 傅里叶变换：方波谐波叠加与频谱衰减。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.31"]


def _partial_sum(t, n_terms):
    total = np.zeros_like(t)
    for k in range(1, 2 * n_terms, 2):
        total += np.sin(2 * np.pi * k * t) / k
    return 4.0 / np.pi * total


def _square_wave(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    t = np.linspace(0.0, 2.0, 4000)
    ideal = np.sign(np.sin(2 * np.pi * t))

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.plot(t, ideal, color=OKABE_ITO["grey"], lw=1.0, ls="--", label="理想方波")
    styles = [
        (1, SECONDARY, "N=1（仅基波）"),
        (3, ACCENT, "N=3"),
        (9, PRIMARY, "N=9"),
    ]
    for n_terms, color, label in styles:
        ax.plot(t, _partial_sum(t, n_terms), color=color, lw=1.8, label=label)

    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
    ax.annotate("边沿过冲约 9%", xy=(0.5, 1.09), xytext=(0.62, 1.28),
                fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.45, 1.55)
    ax.set_xlabel("时间 $t/T$")
    ax.set_ylabel("归一化幅度")
    ax.set_title("方波由奇次谐波叠加：项数越多，边沿越陡")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="upper right", fontsize=8, ncol=2, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.31", "square-harmonics", output_dir)


def _spectrum(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    n = np.arange(1, 20, 2)
    square = 4.0 / (np.pi * n)
    triangle = 8.0 / (np.pi**2 * n**2)

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    stem_sq = ax.stem(n - 0.18, square, linefmt="-", markerfmt="o", basefmt=" ",
                      label="方波：$4A/(\\pi n)$，按 $1/n$ 衰减")
    stem_tri = ax.stem(n + 0.18, triangle, linefmt="-", markerfmt="s", basefmt=" ",
                       label="三角波：$8A/(\\pi^2 n^2)$，按 $1/n^2$ 衰减")
    for container, color in ((stem_sq, PRIMARY), (stem_tri, SECONDARY)):
        container.markerline.set_color(color)
        container.stemlines.set_color(color)

    ax.set_xlim(0, 19)
    ax.set_ylim(0, 1.35)
    ax.set_xticks(n)
    ax.set_xlabel("谐波次数 $n$（仅奇次）")
    ax.set_ylabel("幅度 $A_n/A$")
    ax.set_title("离散频谱：边沿越陡，高次谐波越强")
    ax.grid(True, axis="y", ls="--", lw=0.6)
    ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.31", "square-spectrum", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_square_wave(output_dir), _spectrum(output_dir)]
