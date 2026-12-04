"""3.3 基本逻辑门电路：CMOS 反相器结构、传输特性与真值表。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.3"]


def _mosfet(ax, x, y, kind):
    """在 (x, y) 附近画一个简化的增强型 MOSFET 符号。"""
    color = PRIMARY if kind == "PMOS" else SECONDARY
    gate_x = x - 0.45
    # 栅极与沟道
    ax.plot([gate_x, gate_x], [y - 0.55, y + 0.55], color=color, linewidth=1.8)
    ax.plot([x, x], [y - 0.62, y + 0.62], color=color, linewidth=1.8)
    # 源、漏引出线
    ax.plot([x, x + 1.15], [y + 0.62, y + 0.62], color=color, linewidth=1.8)
    ax.plot([x, x + 1.15], [y - 0.62, y - 0.62], color=color, linewidth=1.8)
    # 栅极连线与 PMOS 圆圈
    ax.plot([gate_x - 1.55, gate_x], [y, y], color=color, linewidth=1.8)
    if kind == "PMOS":
        ax.add_patch(Circle((gate_x - 0.1, y), 0.13, facecolor="white", edgecolor=color, linewidth=1.4))
    ax.text(x + 0.58, y + 0.82, kind, ha="center", fontsize=10, color=color)


def _cmos_inverter(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.2, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.25, 1.0, 0.8], wspace=0.3)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # 左：CMOS 反相器结构。
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("CMOS 反相器：上拉 PMOS + 下拉 NMOS", fontsize=11.5, pad=8)

    ax1.plot([2.0, 8.2], [9.0, 9.0], color=OKABE_ITO["black"], linewidth=2.0)
    ax1.text(8.35, 9.0, "$V_{DD}$", va="center", fontsize=11)
    ax1.plot([6.2, 6.2], [8.15, 9.0], color=PRIMARY, linewidth=1.8)
    _mosfet(ax1, 5.0, 7.5, "PMOS")
    ax1.plot([6.2, 6.2], [6.88, 5.2], color=PRIMARY, linewidth=1.8)

    _mosfet(ax1, 5.0, 3.2, "NMOS")
    ax1.plot([6.2, 6.2], [3.82, 5.2], color=SECONDARY, linewidth=1.8)
    ax1.plot([6.2, 6.2], [2.58, 1.75], color=SECONDARY, linewidth=1.8)
    ax1.plot([5.6, 6.8], [1.75, 1.75], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([5.85, 6.55], [1.55, 1.55], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([6.1, 6.3], [1.35, 1.35], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.text(7.0, 1.5, "GND", fontsize=10)

    # 输入 A 同时驱动两个栅极
    ax1.plot([2.4, 2.4], [3.2, 7.5], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([2.4, 3.0], [7.5, 7.5], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([2.4, 3.0], [3.2, 3.2], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.text(2.05, 5.35, "A", fontsize=12)

    # 输出节点
    ax1.plot([6.2, 8.2], [5.2, 5.2], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([6.2], [5.2], "o", color=OKABE_ITO["black"], markersize=5)
    ax1.text(8.35, 5.2, "Y", fontsize=12)

    ax1.add_patch(
        FancyBboxPatch(
            (1.3, 0.9),
            7.4,
            8.5,
            boxstyle="round,pad=0.1,rounding_size=0.2",
            fill=False,
            edgecolor=OKABE_ITO["grey"],
            linewidth=0.8,
            linestyle="--",
        )
    )

    # 中：电压传输特性。
    vin = np.linspace(0, 5, 400)
    vout = 5.0 / (1.0 + np.exp((vin - 2.5) / 0.18))
    ax2.plot(vin, vout, color=ACCENT, linewidth=2.0)
    ax2.axhline(2.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax2.axvline(2.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax2.plot([2.5], [2.5], "o", color=SECONDARY, markersize=5)
    ax2.annotate(
        "$V_{DD}/2$",
        xy=(2.5, 2.5),
        xytext=(8, -12),
        textcoords="offset points",
        fontsize=9,
        color=SECONDARY,
    )
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.15, 5.15)
    ax2.set_xlabel("输入 $v_I$ (V)")
    ax2.set_ylabel("输出 $v_O$ (V)")
    ax2.set_title("电压传输特性", fontsize=11.5, pad=8)
    ax2.grid(True, linestyle="--")
    ax2.text(0.35, 4.55, "输出高", fontsize=9, color=PRIMARY)
    ax2.text(3.9, 0.35, "输出低", fontsize=9, color=SECONDARY)

    # 右：真值表。
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.axis("off")
    ax3.set_title("真值表", fontsize=11.5, pad=8)

    rows = [
        ["输入 A", "输出 Y"],
        ["0", "$V_{DD}$（逻辑 1）"],
        ["$V_{DD}$（逻辑 1）", "0"],
    ]
    x_left, width, cell_h = 0.3, 4.7, 1.5
    for i, row in enumerate(rows):
        y = 8.2 - i * cell_h
        for j, text in enumerate(row):
            ax3.add_patch(
                plt.Rectangle(
                    (x_left + j * width, y - cell_h),
                    width,
                    cell_h,
                    facecolor=OKABE_ITO["grey"] if i == 0 else "white",
                    edgecolor=OKABE_ITO["grey"],
                    alpha=0.25 if i == 0 else 1.0,
                )
            )
            ax3.text(
                x_left + (j + 0.5) * width,
                y - cell_h / 2,
                text,
                ha="center",
                va="center",
                fontsize=9.5,
                color=OKABE_ITO["black"],
            )
    ax3.text(
        5.0,
        2.6,
        "PMOS 与 NMOS\n始终一开一关",
        ha="center",
        va="center",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )

    fig.tight_layout()
    return save_svg(fig, "3.3", "cmos-inverter", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_cmos_inverter(output_dir)]
