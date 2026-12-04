"""2.15 模拟乘法器：Gilbert 单元信号流与四象限乘积符号。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.15"]


def _box(ax, x, y, w, h, text, color):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.15",
            linewidth=1.2,
            edgecolor=color,
            facecolor=color,
            alpha=0.12,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10)


def _arrow(ax, start, end, text=None, color=OKABE_ITO["black"], offset=(0, 0.18)):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.3,
            color=color,
            shrinkA=0,
            shrinkB=0,
        )
    )
    if text:
        ax.text(
            (start[0] + end[0]) / 2 + offset[0],
            (start[1] + end[1]) / 2 + offset[1],
            text,
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=color,
        )


def _gilbert_block(ax):
    _box(ax, 0.9, 1.55, 2.3, 1.35, "下差分对\n$V_x\\to\\Delta I$", PRIMARY)
    _box(ax, 4.0, 1.55, 2.7, 1.35, "上交叉四管\n$V_y$ 控制分配", SECONDARY)
    _box(ax, 7.6, 1.55, 1.8, 1.35, "负载 $R_C$\n$I\\to V$", ACCENT)

    _arrow(ax, (0.1, 2.22), (0.9, 2.22), "$V_x$", color=PRIMARY)
    _arrow(ax, (3.2, 2.22), (4.0, 2.22), "$\\Delta I$", color=PRIMARY)
    _arrow(ax, (6.7, 2.22), (7.6, 2.22), "$\\Delta I_{out}$", color=SECONDARY)
    _arrow(ax, (9.4, 2.22), (10.1, 2.22), "$V_o$", color=ACCENT)
    _arrow(ax, (2.05, 0.55), (2.05, 1.55), "$I_{EE}$", color=OKABE_ITO["grey"])
    _arrow(ax, (5.35, 0.55), (5.35, 1.55), "$V_y$", color=SECONDARY)

    ax.text(
        5.1,
        0.02,
        "一路输入改“总电流”，另一路输入改“电流怎么分”，两件事相乘",
        ha="center",
        va="bottom",
        fontsize=9,
        color=OKABE_ITO["grey"],
    )
    ax.set_xlim(-0.1, 10.4)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("(a) Gilbert 单元：先压控电流，再交叉分配")


def _quadrants(ax):
    colors = {
        (1, 1): ACCENT,
        (-1, 1): SECONDARY,
        (-1, -1): ACCENT,
        (1, -1): SECONDARY,
    }
    names = {
        (1, 1): "$V_o>0$",
        (-1, 1): "$V_o<0$",
        (-1, -1): "$V_o>0$",
        (1, -1): "$V_o<0$",
    }
    for (sx, sy), color in colors.items():
        ax.add_patch(
            Rectangle(
                (0 if sx > 0 else -1, 0 if sy > 0 else -1),
                1,
                1,
                facecolor=color,
                alpha=0.13,
                edgecolor="none",
            )
        )
        ax.text(
            0.5 * sx,
            0.5 * sy,
            names[(sx, sy)],
            ha="center",
            va="center",
            fontsize=11,
            color=color,
        )

    gx, gy = np.meshgrid(np.linspace(-1, 1, 300), np.linspace(-1, 1, 300))
    ax.contour(gx, gy, gx * gy, levels=[-0.6, -0.25, 0.25, 0.6], colors=OKABE_ITO["grey"],
               linewidths=0.7, linestyles="--")
    ax.axhline(0, color=OKABE_ITO["black"], linewidth=1.0)
    ax.axvline(0, color=OKABE_ITO["black"], linewidth=1.0)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlabel("$V_x$（归一化）")
    ax.set_ylabel("$V_y$（归一化）")
    ax.set_aspect("equal")
    ax.set_title("(b) 四象限：输出符号由两输入符号决定")


def _figure(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10.8, 4.0))
    _gilbert_block(ax_a)
    _quadrants(ax_b)
    fig.tight_layout()
    return save_svg(fig, "2.15", "gilbert-four-quadrant", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_figure(output_dir)]
