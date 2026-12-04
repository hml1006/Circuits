"""5.19 同步技术：Costas 载波恢复环与早-迟门定时恢复。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.19"]


def _box(ax, xy, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=10):
    ax.add_patch(
        Rectangle(xy, w, h, facecolor=fc, edgecolor=ec, linewidth=1.3, zorder=3)
    )
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=4)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.4):
    ax.add_patch(
        FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=10,
            color=color, linewidth=lw, zorder=2,
        )
    )


def _costas_loop(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.2, 6.2))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    # 输入与分路
    ax.text(0.12, 3.0, "输入\nBPSK", ha="left", va="center", fontsize=10)
    ax.plot([0.85, 1.9], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 1.9], [1.7, 4.3], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 2.1], [4.3, 4.3], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 2.1], [1.7, 1.7], color=OKABE_ITO["black"], lw=1.4)

    # 两路混频器与低通
    for y in (4.3, 1.7):
        ax.add_patch(Circle((2.35, y), 0.25, facecolor="white",
                            edgecolor=SECONDARY, linewidth=1.5, zorder=4))
        ax.text(2.35, y, "×", ha="center", va="center", fontsize=13,
                color=SECONDARY, zorder=5)
        ax.plot([2.6, 3.2], [y, y], color=OKABE_ITO["black"], lw=1.4)
        _box(ax, (3.2, y - 0.35), 1.1, 0.7, "低通", fc="#FBE3D6", ec=SECONDARY)

    # I/Q 输出支路
    ax.plot([4.3, 5.15], [4.3, 4.3], color=OKABE_ITO["black"], lw=1.4)
    _arrow(ax, (4.9, 4.3), (5.15, 4.3))
    ax.text(5.22, 4.3, "I 路\n数据输出", ha="left", va="center", fontsize=9.5)
    ax.plot([4.3, 5.15], [1.7, 1.7], color=OKABE_ITO["black"], lw=1.4)
    _arrow(ax, (4.9, 1.7), (5.15, 1.7))
    ax.text(5.22, 1.7, "Q 路\n鉴相参考", ha="left", va="center", fontsize=9.5)

    # I×Q 鉴相
    ax.plot([4.6, 4.6], [4.3, 3.45], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 5.25], [3.45, 3.45], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 4.6], [1.7, 2.55], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 5.25], [2.55, 2.55], color=PRIMARY, lw=1.3)
    ax.plot([5.25, 5.25], [2.55, 2.75], color=PRIMARY, lw=1.3)
    ax.plot([5.25, 5.25], [3.25, 3.45], color=PRIMARY, lw=1.3)
    ax.add_patch(Circle((5.5, 3.0), 0.25, facecolor="white",
                        edgecolor=SECONDARY, linewidth=1.5, zorder=4))
    ax.text(5.5, 3.0, "×", ha="center", va="center", fontsize=13,
            color=SECONDARY, zorder=5)
    ax.text(5.5, 2.45, "I×Q 鉴相", ha="center", va="top", fontsize=8.5,
            color=SECONDARY)

    # 环路滤波器与 VCO
    ax.plot([5.75, 6.2], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    _box(ax, (6.2, 2.65), 1.05, 0.7, "环路\n滤波", fc="#FBE3D6", ec=SECONDARY)
    ax.plot([7.25, 7.8], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    _box(ax, (7.8, 2.65), 1.0, 0.7, "VCO", fc="#DCEEF8", ec=PRIMARY)
    ax.text(7.50, 3.55, "误差电压", ha="center", va="bottom", fontsize=8,
            color=OKABE_ITO["grey"])

    # 反馈：0° 到 Q 路
    ax.plot([8.8, 9.45], [3.0, 3.0], color=PRIMARY, lw=1.3)
    ax.plot([9.45, 9.45], [0.65, 3.0], color=PRIMARY, lw=1.3)
    ax.plot([2.35, 9.45], [0.65, 0.65], color=PRIMARY, lw=1.3)
    ax.plot([2.35, 2.35], [0.65, 1.45], color=PRIMARY, lw=1.3)
    ax.text(6.4, 0.78, "反馈载波 0°", ha="center", va="bottom", fontsize=9,
            color=PRIMARY)

    # 反馈：90° 到 I 路
    ax.plot([8.5, 8.5], [3.35, 5.55], color=ACCENT, lw=1.3)
    ax.plot([8.2, 8.5], [5.55, 5.55], color=ACCENT, lw=1.3)
    _box(ax, (7.25, 5.25), 0.95, 0.6, "90°", fc="#DFF1EA", ec=ACCENT, fs=9)
    ax.plot([7.25, 2.35], [5.55, 5.55], color=ACCENT, lw=1.3)
    ax.plot([2.35, 2.35], [4.55, 5.55], color=ACCENT, lw=1.3)
    ax.text(4.7, 5.68, "正交载波（移相 90°）", ha="center", va="bottom",
            fontsize=9, color=ACCENT)

    ax.text(5.0, 6.42, "Costas 环：I 路出数据，I×Q 出相位误差，误差回控 VCO",
            ha="center", fontsize=11.5)
    ax.text(5.0, 0.18,
            "锁定后相位误差趋于 0：I 路幅度最大，Q 路只剩噪声",
            ha="center", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.19", "costas-loop", output_dir)


def _early_late(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    t = np.linspace(-1.6, 1.6, 900)
    pulse = np.exp(-((t / 0.42) ** 2))
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.4, 5.4), sharex=True)

    for ax, shift, title, note in (
        (ax1, 0.0, "定时准确：早门与迟门能量相等，误差 ≈ 0", "误差 0 → 保持"),
        (ax2, 0.38, "时钟偏晚：早门能量 > 迟门能量，误差指向“提前”", "误差 < 0 → 采样相位前移"),
    ):
        ax.plot(t, pulse, color=PRIMARY, lw=2.0)
        ax.axvline(0, color=OKABE_ITO["grey"], ls="--", lw=0.9)
        early, late = -0.38 + shift, 0.38 + shift
        ax.plot([early], [np.exp(-((early / 0.42) ** 2))], "o",
                color=ACCENT, ms=9, zorder=5)
        ax.plot([late], [np.exp(-((late / 0.42) ** 2))], "o",
                color=SECONDARY, ms=9, zorder=5)
        ax.annotate("早门", xy=(early, np.exp(-((early / 0.42) ** 2))),
                    xytext=(early - 0.12, 0.62), fontsize=9, color=ACCENT,
                    ha="center",
                    arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.9))
        ax.annotate("迟门", xy=(late, np.exp(-((late / 0.42) ** 2))),
                    xytext=(late + 0.18, 0.62), fontsize=9, color=SECONDARY,
                    ha="center",
                    arrowprops=dict(arrowstyle="-", color=SECONDARY, lw=0.9))
        ax.text(-1.5, 0.9, title, fontsize=9.5)
        ax.text(1.52, 0.12, note, fontsize=9, ha="right", color=OKABE_ITO["grey"])
        ax.set_ylim(-0.05, 1.18)
        ax.set_ylabel("符号波形")
        ax.grid(True, axis="y", ls="--")
        ax.set_yticks([0, 0.5, 1.0])

    ax2.set_xlabel("以最佳抽样时刻为 0 的时间偏移（符号周期归一化）")
    fig.suptitle("早-迟门定时恢复：比较峰值两侧的能量，误差驱动环路移动采样相位",
                 fontsize=11.5)
    fig.tight_layout()
    return save_svg(fig, "5.19", "early-late-timing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _costas_loop(output_dir),
        _early_late(output_dir),
    ]
