"""5.17 数字调制：星座图对比与眼图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.17"]


def _constellation(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4))

    # BPSK
    ax = axes[0]
    ax.plot([-1, 1], [0, 0], "o", ms=11, color=PRIMARY)
    for x0, lab in [(-1, "0"), (1, "1")]:
        ax.text(x0, 0.1, lab, ha="center", fontsize=10)
    ax.annotate("", xy=(-1, -0.22), xytext=(1, -0.22),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(0, -0.33, "最小距离 $2A$", ha="center", fontsize=9, color=SECONDARY)
    ax.set_title("BPSK：2 点，1 bit/符号")

    # QPSK
    ax = axes[1]
    s = 1 / np.sqrt(2)
    pts = [(s, s, "00"), (-s, s, "01"), (-s, -s, "11"), (s, -s, "10")]
    theta = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(theta), np.sin(theta), "--", color=OKABE_ITO["grey"], lw=0.8)
    for x0, y0, lab in pts:
        ax.plot(x0, y0, "o", ms=11, color=PRIMARY)
        ax.text(x0 * 1.22, y0 * 1.22, lab, ha="center", va="center", fontsize=9)
    ax.plot([s, s], [s, s - np.sqrt(2)], ":", color=SECONDARY, lw=1.0)
    ax.text(0.42, 0.06, "$\\sqrt{2}A$", fontsize=9, color=SECONDARY)
    ax.set_title("QPSK：4 点，2 bit/符号")

    # 16-QAM
    ax = axes[2]
    amps = [-3, -1, 1, 3]
    for i, y0 in enumerate(amps):
        for j, x0 in enumerate(amps):
            ax.plot(x0, y0, "o", ms=8, color=PRIMARY)
            if i == 3 and j == 3:
                ax.text(x0, y0 + 0.28, "1111", ha="center", fontsize=8)
            elif i == 0 and j == 0:
                ax.text(x0, y0 - 0.32, "0000", ha="center", fontsize=8)
    ax.annotate("", xy=(1, 3), xytext=(3, 3),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(2, 3.22, "$2A$", ha="center", fontsize=9, color=SECONDARY)
    ax.set_title("16-QAM：16 点，4 bit/符号")

    for ax in axes:
        ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
        ax.axvline(0, color=OKABE_ITO["grey"], lw=0.7)
        ax.set_xlim(-4.2, 4.2)
        ax.set_ylim(-4.2, 4.2)
        ax.set_aspect("equal")
        ax.set_xlabel("同相 $I$")
        ax.set_ylabel("正交 $Q$")
        ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.17", "constellation-compare", output_dir)


def _eye_diagram(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    rng = np.random.default_rng(7)
    sps = 24
    n_sym = 240
    bits = rng.integers(0, 2, n_sym) * 2.0 - 1.0

    # 根升余弦脉冲（滚降 0.35）
    span = 6
    beta = 0.35
    t = np.arange(-span * sps, span * sps + 1) / sps
    h = np.sinc(t) * np.cos(np.pi * beta * t) / (1 - (2 * beta * t) ** 2 + 1e-12)
    h /= np.sqrt(np.sum(h**2))

    up = np.zeros(n_sym * sps)
    up[::sps] = bits
    wave = np.convolve(up, h, mode="same")

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    seg = 2 * sps
    for start in range(2 * sps, len(wave) - seg, sps):
        ax.plot(np.arange(seg) / sps, wave[start:start + seg],
                color=PRIMARY, lw=0.55, alpha=0.28)
    ax.axvline(0.5, color=SECONDARY, lw=1.4, linestyle="--")
    ax.axvline(1.5, color=SECONDARY, lw=1.4, linestyle="--")
    ax.axhline(1, color=OKABE_ITO["grey"], lw=0.7, linestyle=":")
    ax.axhline(-1, color=OKABE_ITO["grey"], lw=0.7, linestyle=":")
    ax.annotate("最佳采样时刻\n眼张开最大", xy=(0.5, 0.55), xytext=(0.68, 1.72),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("", xy=(1.5, -0.62), xytext=(1.5, 0.62),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.3))
    ax.text(1.56, 0, "眼高", fontsize=9, color=ACCENT, va="center")
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.9, 2.1)
    ax.set_xlabel("时间（以符号周期 $T_s$ 计）")
    ax.set_ylabel("归一化幅度")
    ax.set_title("眼图：轨迹越张开，判决余量越大")
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.17", "eye-diagram", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _constellation(output_dir),
        _eye_diagram(output_dir),
    ]
