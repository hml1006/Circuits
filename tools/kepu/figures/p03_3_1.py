"""3.1 数制与编码：十进制-二进制转换与 4 位补码圆环。"""

from pathlib import Path

import numpy as np

from common import FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.1"]


def _radix_and_complement(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.2, 4.4), gridspec_kw={"width_ratios": [1.05, 1]}
    )

    # 左：13.625 的整数与小数转换过程。
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("十进制 13.625 → 二进制 1101.101", fontsize=13, pad=10)
    ax1.text(0.3, 9.1, "整数：除 2 取余", fontsize=11, color=PRIMARY, weight="bold")
    ax1.text(5.3, 9.1, "小数：乘 2 取整", fontsize=11, color=SECONDARY, weight="bold")

    integer_rows = [
        ("13 ÷ 2 = 6 余 1", 8.2),
        ("6 ÷ 2 = 3 余 0", 7.4),
        ("3 ÷ 2 = 1 余 1", 6.6),
        ("1 ÷ 2 = 0 余 1", 5.8),
    ]
    for text, y in integer_rows:
        ax1.text(0.3, y, text, fontsize=11)
    ax1.annotate(
        "",
        xy=(3.55, 5.45),
        xytext=(3.55, 8.35),
        arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=1.4),
    )
    ax1.text(3.7, 5.45, "从下往上读：1101", fontsize=10.5, color=PRIMARY)

    fraction_rows = [
        ("0.625 × 2 = 1.25 → 1", 8.2),
        ("0.25 × 2 = 0.5 → 0", 7.4),
        ("0.5 × 2 = 1.0 → 1", 6.6),
    ]
    for text, y in fraction_rows:
        ax1.text(5.3, y, text, fontsize=11)
    ax1.text(5.3, 5.8, "从上往下读：.101", fontsize=10.5, color=SECONDARY)

    ax1.text(
        0.3,
        3.1,
        "13.625 = 1101.101",
        fontsize=14,
        color=OKABE_ITO["black"],
        weight="bold",
    )
    ax1.text(
        0.3,
        1.9,
        "按权展开：8 + 4 + 0 + 1 + 0.5 + 0 + 0.125 = 13.625",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )
    ax1.text(0.3, 1.1, "每位权重是 2 的幂，小数点右移一位权重减半", fontsize=10)

    # 右：4 位补码圆环，16 个码字按无符号顺序排列。
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("4 位补码：把 0～15 的计数环读成 -8～7", fontsize=13, pad=10)
    theta = np.linspace(0, 2 * np.pi, 400)
    ax2.plot(np.cos(theta), np.sin(theta), color=OKABE_ITO["grey"], linewidth=1.2)

    coords = {}
    for k in range(16):
        angle = np.pi / 2 - 2 * np.pi * k / 16
        x, y = np.cos(angle), np.sin(angle)
        coords[k] = (x, y)
        value = k if k < 8 else k - 16
        color = PRIMARY if k < 8 else SECONDARY
        ax2.plot([x], [y], "o", color=color, markersize=5)
        ax2.text(
            1.18 * x,
            1.18 * y,
            str(value),
            ha="center",
            va="center",
            fontsize=10,
            color=color,
        )

    # 7 → -8 的回绕，以及 -1 → 0 的回绕。
    for start, end, rad, color, label, text_xy in [
        (7, 8, 0.35, OKABE_ITO["orange"], "7+1 回绕到 -8", (1.55, -0.62)),
        (15, 0, -0.35, OKABE_ITO["bluish_green"], "-1+1 回绕到 0", (1.35, 0.62)),
    ]:
        x0, y0 = coords[start]
        x1, y1 = coords[end]
        ax2.annotate(
            "",
            xy=(x1, y1),
            xytext=(x0, y0),
            arrowprops=dict(
                arrowstyle="->",
                color=color,
                linewidth=1.8,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )
        ax2.text(*text_xy, label, ha="center", fontsize=9.5, color=color)

    ax2.text(
        0,
        0.18,
        "同一串比特",
        ha="center",
        va="center",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )
    ax2.text(
        0,
        -0.02,
        "无符号：0…15",
        ha="center",
        va="center",
        fontsize=10,
        color=PRIMARY,
    )
    ax2.text(
        0,
        -0.22,
        "补码：-8…7",
        ha="center",
        va="center",
        fontsize=10,
        color=SECONDARY,
    )
    ax2.set_xlim(-1.75, 1.75)
    ax2.set_ylim(-1.55, 1.45)

    fig.tight_layout()
    return save_svg(fig, "3.1", "radix-and-complement", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_radix_and_complement(output_dir)]
