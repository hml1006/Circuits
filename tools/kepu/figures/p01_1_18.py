"""1.18 电磁感应：法拉第实验与楞次定律的“增反减同”。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.18"]


def _coil(ax, x0: float, y0: float, turns: int = 4):
    """画一个水平放置的螺线管（侧视），返回左右端点。"""
    for k in range(turns):
        ax.add_patch(
            Ellipse(
                (x0 + k * 0.5, y0),
                0.42,
                2.0,
                fill=False,
                edgecolor=ACCENT,
                linewidth=2.0,
            )
        )
    ax.plot([x0 - 0.2, x0 - 0.2], [y0 - 1.0, y0 + 1.0], color=ACCENT, lw=2.0)
    ax.plot(
        [x0 + (turns - 1) * 0.5 + 0.2, x0 + (turns - 1) * 0.5 + 0.2],
        [y0 - 1.0, y0 + 1.0],
        color=ACCENT,
        lw=2.0,
    )


def _magnet(ax, x: float, y: float):
    ax.add_patch(Rectangle((x, y - 0.5), 0.8, 1.0, facecolor=SECONDARY, edgecolor="black"))
    ax.add_patch(Rectangle((x + 0.8, y - 0.5), 0.8, 1.0, facecolor=PRIMARY, edgecolor="black"))
    ax.text(x + 0.4, y, "N", ha="center", va="center", color="white", fontsize=11)
    ax.text(x + 1.2, y, "S", ha="center", va="center", color="white", fontsize=11)


def _lenz_panel(ax, approaching: bool):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_aspect("equal")

    _magnet(ax, 0.7 if approaching else 1.9, 4.6)
    # 磁体运动方向
    if approaching:
        ax.add_patch(
            FancyArrowPatch((0.6, 3.5), (2.6, 3.5), arrowstyle="-|>", mutation_scale=14,
                            color=OKABE_ITO["orange"], lw=2.0)
        )
        ax.text(1.5, 3.1, "插入", ha="center", color=OKABE_ITO["orange"], fontsize=10)
    else:
        ax.add_patch(
            FancyArrowPatch((2.9, 3.5), (1.0, 3.5), arrowstyle="-|>", mutation_scale=14,
                            color=OKABE_ITO["orange"], lw=2.0)
        )
        ax.text(1.9, 3.1, "拔出", ha="center", color=OKABE_ITO["orange"], fontsize=10)

    _coil(ax, 4.6, 4.6)
    # 原磁场方向（向右）
    ax.annotate("", xy=(5.2, 6.1), xytext=(3.2, 6.1),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=1.4))
    ax.text(4.2, 6.35, "$B$ 原磁场", ha="center", color=OKABE_ITO["grey"], fontsize=9)

    # 感应磁场方向：增反（向左）/ 减同（向右）
    if approaching:
        ax.annotate("", xy=(3.6, 7.2), xytext=(5.6, 7.2),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
        ax.text(4.6, 7.45, "感应磁场 $B_{\\mathrm{ind}}$ 反向", ha="center", color=SECONDARY, fontsize=9)
        theta1, theta2 = 0, 180
    else:
        ax.annotate("", xy=(5.6, 7.2), xytext=(3.6, 7.2),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.2))
        ax.text(4.6, 7.45, "感应磁场 $B_{\\mathrm{ind}}$ 同向", ha="center", color=PRIMARY, fontsize=9)
        theta1, theta2 = 180, 360

    # 线圈左端面上的电流环绕方向
    ax.add_patch(Arc((4.6, 4.6), 1.7, 1.7, theta1=theta1, theta2=theta2,
                     color=OKABE_ITO["orange"], lw=2.2))
    if approaching:
        ax.annotate("", xy=(3.75, 4.62), xytext=(3.79, 4.80),
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=2.0))
    else:
        ax.annotate("", xy=(5.45, 4.58), xytext=(5.41, 4.40),
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=2.0))
    ax.text(5.4, 3.0, "感应电流", ha="center", color=OKABE_ITO["orange"], fontsize=9)

    title = "磁铁插入：$\\Phi$ 增大 → 感应磁场反向" if approaching else "磁铁拔出：$\\Phi$ 减小 → 感应磁场同向"
    ax.set_title(title, fontsize=11, color=SECONDARY if approaching else PRIMARY, pad=10)


def _faraday_lenz(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    _lenz_panel(ax1, approaching=True)
    _lenz_panel(ax2, approaching=False)
    fig.suptitle("楞次定律“增反减同”：感应电流总是阻碍磁通量的变化", fontsize=12)
    fig.text(0.5, 0.02, "$e=-N\\,d\\Phi/dt$ 中的负号表示阻碍变化",
             ha="center", fontsize=10, color=OKABE_ITO["black"])
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    return save_svg(fig, "1.18", "faraday-lenz", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_faraday_lenz(output_dir)]
