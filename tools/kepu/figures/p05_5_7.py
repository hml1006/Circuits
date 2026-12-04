"""5.7 IIR 滤波器：反馈结构与零极点稳定性。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Rectangle

from common import (
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.7"]


def _feedback_pz(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.3),
                                   gridspec_kw={"width_ratios": [1.35, 1]})

    # 左：二阶节反馈结构
    ax1.annotate("", xy=(1.05, 1.2), xytext=(0.15, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.4))
    ax1.text(0.1, 1.38, "$x[n]$", fontsize=11)
    ax1.add_patch(Circle((1.3, 1.2), 0.18, facecolor="white",
                         edgecolor=OKABE_ITO["black"], linewidth=1.3,
                         zorder=4))
    ax1.text(1.3, 1.2, "$\\Sigma$", ha="center", va="center", fontsize=11,
             zorder=5)
    ax1.annotate("", xy=(1.93, 1.2), xytext=(1.5, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.3))
    ax1.add_patch(Rectangle((1.95, 0.93), 1.55, 0.54, facecolor="#EAF2F8",
                            edgecolor=PRIMARY, linewidth=1.3))
    ax1.text(2.72, 1.2, "前馈 $b_0,b_1,b_2$\n（零点）", ha="center",
             va="center", fontsize=9.5)
    ax1.annotate("", xy=(4.35, 1.2), xytext=(3.55, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.4))
    ax1.text(4.4, 1.2, "$y[n]$", va="center", fontsize=11)
    ax1.plot([3.75, 3.75], [1.2, 0.3], color=SECONDARY, linewidth=1.3)
    ax1.plot([3.75, 2.72], [0.3, 0.3], color=SECONDARY, linewidth=1.3)
    ax1.add_patch(Rectangle((1.95, 0.03), 1.55, 0.54, facecolor="#FDF2E3",
                            edgecolor=SECONDARY, linewidth=1.3))
    ax1.text(2.72, 0.3, "反馈 $-a_1z^{-1}-a_2z^{-2}$\n（极点）", ha="center",
             va="center", fontsize=9.5)
    ax1.annotate("", xy=(1.3, 0.98), xytext=(1.95, 0.3),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY,
                                 linewidth=1.3,
                                 connectionstyle="angle3,angleA=90,angleB=0"))
    ax1.text(2.7, 1.95, "输出回灌输入：一个窄脉冲也能响很久",
             ha="center", fontsize=9.5, color=OKABE_ITO["grey"])
    ax1.text(2.7, -0.55, "反馈系数决定极点位置，也决定稳定与否",
             ha="center", fontsize=9.5, color=SECONDARY)
    ax1.set_xlim(0, 4.9)
    ax1.set_ylim(-0.8, 2.25)
    ax1.axis("off")
    ax1.set_title("二阶节（biquad）：前馈造零点，反馈造极点", fontsize=11)

    # 右：z 平面零极点
    theta = np.linspace(0, 2 * np.pi, 400)
    ax2.fill(np.cos(theta), np.sin(theta), color="#EAF2F8", alpha=0.55,
             zorder=0)
    ax2.plot(np.cos(theta), np.sin(theta), linestyle="--",
             color=OKABE_ITO["grey"], linewidth=1.2)
    ax2.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax2.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)

    r, ang = 0.72, 0.75
    for sgn in (1, -1):
        px, py = r * np.cos(sgn * ang), r * np.sin(sgn * ang)
        ax2.plot(px, py, marker="x", markersize=10, markeredgewidth=2.2,
                 color=SECONDARY, linestyle="none")
    ax2.plot(-1, 0, marker="o", markersize=8, markerfacecolor="white",
             markeredgewidth=1.8, color=PRIMARY, linestyle="none")

    ax2.annotate("极点 $|p|<1$\n在单位圆内 → 稳定", xy=(r * np.cos(ang),
                 r * np.sin(ang)), xytext=(0.02, 1.22), fontsize=9.5,
                 color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY,
                                 linewidth=1.1))
    ax2.annotate("零点可在圆内外\n只影响形状", xy=(-1, 0), xytext=(-1.45, -1.05),
                 fontsize=9.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY,
                                 linewidth=1.1))
    ax2.text(-1.25, 1.32, "单位圆", fontsize=9, color=OKABE_ITO["grey"])

    ax2.set_xlim(-1.55, 1.55)
    ax2.set_ylim(-1.45, 1.5)
    ax2.set_aspect("equal")
    ax2.set_xticks([-1, 0, 1])
    ax2.set_yticks([-1, 0, 1])
    ax2.set_xlabel("实部")
    ax2.set_ylabel("虚部")
    ax2.set_title("z 平面：极点必须在单位圆内", fontsize=11)

    fig.tight_layout()
    return save_svg(fig, "5.7", "iir-feedback-polezero", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_feedback_pz(output_dir)]
