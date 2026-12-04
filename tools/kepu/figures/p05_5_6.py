"""5.6 FIR 滤波器：抽头延迟线结构与线性相位频率响应。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.6"]


def _fir_taps(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    h = [0.1, 0.2, 0.4, 0.2, 0.1]
    taps = [0.4, 1.5, 2.6, 3.7, 4.8]
    top, adder = 1.4, -0.55

    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.plot([0.1, 5.9], [top, top], color=OKABE_ITO["black"], linewidth=1.4)
    ax.annotate("", xy=(5.95, top), xytext=(5.75, top),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(0.05, top + 0.2, "$x[n]$", ha="right", fontsize=11)

    for i in range(4):
        cx = (taps[i] + taps[i + 1]) / 2
        ax.add_patch(Rectangle((cx - 0.28, top - 0.22), 0.56, 0.44,
                               facecolor="#EAF2F8", edgecolor=PRIMARY,
                               linewidth=1.2, zorder=3))
        ax.text(cx, top, "$z^{-1}$", ha="center", va="center",
                fontsize=10, zorder=4)
        ax.plot(cx, top - 0.22, marker="v", color=OKABE_ITO["black"],
                markersize=4)

    for i, (x, coeff) in enumerate(zip(taps, h)):
        ax.add_patch(Circle((x, top), 0.055, color=OKABE_ITO["black"],
                            zorder=5))
        ax.plot([x, x], [top - 0.1, 0.35], color=OKABE_ITO["black"],
                linewidth=1.1)
        tri = Polygon([[x - 0.17, 0.28], [x + 0.17, 0.28], [x, 0.02]],
                      closed=True, facecolor="#FDF2E3", edgecolor=SECONDARY,
                      linewidth=1.2, zorder=4)
        ax.add_patch(tri)
        ax.text(x + 0.24, 0.16, f"$h_{i}$", fontsize=10, va="center")
        ax.plot([x, x], [0.0, adder], color=SECONDARY, linewidth=1.1)

    ax.plot([0.4, 5.7], [adder, adder], color=OKABE_ITO["black"], linewidth=1.3)
    for x in taps:
        ax.add_patch(Circle((x, adder), 0.10, facecolor="white",
                            edgecolor=OKABE_ITO["black"], linewidth=1.2,
                            zorder=5))
        ax.text(x, adder, "+", ha="center", va="center", fontsize=9, zorder=6)
    ax.annotate("", xy=(5.95, adder), xytext=(5.75, adder),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(6.0, adder, "$y[n]$", ha="left", va="center", fontsize=11)

    ax.annotate("", xy=(4.8, 2.05), xytext=(0.4, 2.05),
                arrowprops=dict(arrowstyle="<->", color=ACCENT,
                                linewidth=1.1, linestyle="--"))
    ax.text(2.6, 2.18, "$h[k]=h[M-1-k]$：群延迟恒为 $(M-1)/2=2$ 个样本",
            ha="center", fontsize=9, color=ACCENT)
    ax.text(2.6, -1.35, "抽头 5 个、乘法器 5 个；对称系数合并后只需 3 次乘法",
            ha="center", fontsize=9.5)

    ax.set_xlim(-0.55, 6.55)
    ax.set_ylim(-1.6, 2.55)
    ax.axis("off")
    ax.set_title("FIR 横向（抽头延迟线）结构：每个抽头把延迟样本乘系数后相加")
    fig.tight_layout()

    return save_svg(fig, "5.6", "fir-taps", output_dir)


def _fir_response(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    M, wc = 31, 0.4 * np.pi
    n = np.arange(M)
    alpha = (M - 1) / 2
    ideal = wc / np.pi * np.sinc(wc * (n - alpha) / np.pi)
    win = np.hamming(M)
    h = ideal * win
    w = np.linspace(0, np.pi, 1600)
    H = np.array([np.sum(h * np.exp(-1j * ww * n)) for ww in w])
    mag = 20 * np.log10(np.maximum(np.abs(H) / np.abs(H[0]), 1e-6))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.4))

    ax1.plot(w / np.pi, mag, color=PRIMARY, linewidth=1.5)
    ax1.axhline(-53, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax1.text(0.06, -49, "汉明窗阻带约 −53 dB", color=SECONDARY, fontsize=9)
    ax1.axvspan(0.4, 0.5, color=OKABE_ITO["yellow"], alpha=0.18)
    ax1.text(0.455, -12, "过渡带", color=OKABE_ITO["grey"], fontsize=9,
             ha="center")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-85, 8)
    ax1.set_xlabel("归一化频率 $\\omega/\\pi$")
    ax1.set_ylabel("幅度 (dB)")
    ax1.set_title("31 抽头汉明窗低通：主瓣宽度定过渡带，旁瓣高度定阻带")
    ax1.grid(True, linestyle="--")

    phase = np.unwrap(np.angle(H))
    ax2.plot(w / np.pi, phase, color=ACCENT, linewidth=1.6)
    ax2.set_xlim(0, 0.4)
    ax2.set_xlabel("归一化频率 $\\omega/\\pi$（通带内）")
    ax2.set_ylabel("相位 (rad)")
    ax2.set_title("通带内相位是一条直线：斜率 $-\\alpha=-15$ 个样本，波形不失真")
    ax2.grid(True, linestyle="--")
    ax2.annotate("斜率 $=-15$", xy=(0.2, -np.pi * 3), xytext=(0.25, -2.0),
                 fontsize=9.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=1.1))

    fig.tight_layout()
    return save_svg(fig, "5.6", "fir-response", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _fir_taps(output_dir),
        _fir_response(output_dir),
    ]
