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


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.1）：按权展开、编码与运算配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save

FILL_BLUE = "#EAF2F8"
FILL_ORANGE = "#FFF4E0"
FILL_GREEN = "#E8F5EE"
FILL_RED = "#FBE3D6"


def _cells(ax, x0, y, bits, w=0.55, h=0.5, color=PRIMARY, fill=FILL_BLUE, mark=None,
           fontsize=11, edge="#333333", lw=1.0, mark_fill=FILL_RED, mark_edge=SECONDARY):
    """一行二进制格子：mark 为需要高亮的位下标集合。"""
    for i, b in enumerate(bits):
        if b is None:
            continue
        fc = fill
        ec = edge
        lw_i = lw
        if mark and i in mark:
            fc = mark_fill
            ec = mark_edge
            lw_i = 1.8
        ax.add_patch(Rectangle((x0 + i * w, y), w, h, facecolor=fc, edgecolor=ec, lw=lw_i))
        ax.text(x0 + (i + 0.5) * w, y + h / 2, str(b), ha="center", va="center",
                fontsize=fontsize, color=color)


def _box(ax, x, y, w, h, text, fc=FILL_BLUE, ec=PRIMARY, fontsize=10):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _binary_weights(output_dir: Path | None) -> Path:
    """1011.01 的每一位与位权对齐；左：十进制 365 的面额/张数类比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.0)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 8)
    ax1.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.axis("off")

    ax1.set_title("十进制 365：面额与张数", fontsize=11)
    dec = [("100", "3", "300"), ("10", "6", "60"), ("1", "5", "5")]
    for i, (wt, dg, prod) in enumerate(dec):
        x = 1.6 + i * 2.6
        ax1.text(x + 0.5, 6.25, "面额 " + wt, ha="center", fontsize=10, color=GREY)
        ax1.add_patch(Rectangle((x, 4.35), 1.0, 1.25, facecolor=FILL_BLUE, edgecolor=PRIMARY, lw=1.4))
        ax1.text(x + 0.5, 4.98, dg, ha="center", va="center", fontsize=18, color=PRIMARY)
        ax1.text(x + 0.5, 3.72, "张数 " + dg, ha="center", fontsize=10)
        ax1.text(x + 0.5, 2.95, "=" + prod, ha="center", fontsize=10, color=SECONDARY)
    ax1.text(5, 1.55, "$3 \\times 100 + 6 \\times 10 + 5 \\times 1 = 365$", ha="center", fontsize=11)
    ax1.text(5, 0.65, "数码是张数，位权是面额", ha="center", fontsize=10, color="#333333")

    ax2.set_title("二进制 1011.01 的位权展开", fontsize=11)
    bits = ["1", "0", "1", "1", "0", "1"]
    wts = ["8", "4", "2", "1", "0.5", "0.25"]
    prods = ["8", "0", "2", "1", "0", "0.25"]
    x0, w = 1.6, 1.05
    for i, (b, wt, pr) in enumerate(zip(bits, wts, prods)):
        x = x0 + i * w
        ax2.text(x + w / 2, 6.25, wt, ha="center", fontsize=10, color=GREY)
        fc = FILL_BLUE if b == "1" else "#FFFFFF"
        ax2.add_patch(Rectangle((x, 4.35), w, 1.25, facecolor=fc, edgecolor=PRIMARY, lw=1.4))
        ax2.text(x + w / 2, 4.98, b, ha="center", va="center", fontsize=16,
                 color=PRIMARY if b == "1" else GREY)
        ax2.text(x + w / 2, 3.72, pr, ha="center", fontsize=10,
                 color=SECONDARY if b == "1" else GREY)
    ax2.plot([x0 + 4 * w], [4.98], "o", color="#333333", ms=5)
    ax2.annotate("小数点", xy=(x0 + 4 * w, 4.75), xytext=(x0 + 4 * w, 2.95), ha="center",
                 fontsize=9, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.text(5, 1.55, "$8 + 0 + 2 + 1 + 0 + 0.25 = 11.25$", ha="center", fontsize=11)
    ax2.text(5, 0.65, "每向右一位，位权减半；数码为 1 才相加", ha="center", fontsize=10, color="#333333")
    return save(fig, "3.1", "binary-weights", output_dir)


def _signed_number_lines(output_dir: Path | None) -> Path:
    """8 位原码/反码/补码/移码四条数轴：范围、两个 0 与 -128。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    ax.set_xlim(-155, 150)
    ax.set_ylim(0.1, 5.0)
    ax.axis("off")
    ax.set_title("8 位原码 / 反码 / 补码 / 移码：能表示哪些真值", fontsize=11)
    lanes = [
        ("原码", -127, 127, PRIMARY, "两个 0：00000000 与 10000000", "缺 -128", "01111111"),
        ("反码", -127, 127, SKY, "两个 0：00000000 与 11111111", "缺 -128", "01111111"),
        ("补码", -128, 127, SECONDARY, "一个 0", "10000000", "01111111"),
        ("移码", -128, 127, GREEN, "一个 0", "00000000", "11111111"),
    ]
    ys = [4.25, 3.25, 2.25, 1.25]
    for x in (-128, 0, 127):
        ax.plot([x, x], [0.95, 4.7], color=GREY, ls=":", lw=1.0)
    for (name, lo, hi, color, zero_txt, min_txt, max_txt), y in zip(lanes, ys):
        ax.text(-152, y, name, ha="left", va="center", fontsize=12, weight="bold", color=color)
        ax.text(-152, y - 0.28, "范围 %d 到 %d" % (lo, hi), ha="left", va="center",
                fontsize=8.5, color="#555555")
        ax.plot([lo, hi], [y, y], color=color, lw=4.5, solid_capstyle="butt", alpha=0.85)
        ax.text(-128, y + 0.25, min_txt, ha="center", va="bottom", fontsize=8.5,
                color=SECONDARY if min_txt == "缺 -128" else color,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
        ax.text(0, y + 0.25, zero_txt, ha="center", va="bottom", fontsize=8.5,
                color=ORANGE if "两个" in zero_txt else color,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
        ax.text(127, y + 0.25, max_txt, ha="center", va="bottom", fontsize=8.5, color=color,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
        if min_txt == "缺 -128":
            ax.plot([-128], [y], "x", color=SECONDARY, ms=5, mew=1.6)
    for x, lab in ((-128, "-128"), (0, "0"), (127, "+127")):
        ax.text(x, 0.75, lab, ha="center", va="center", fontsize=9, color="#555555")
    ax.text(-152, 0.35,
            "同一串 10000000：在原码里是 -0，在补码里是 -128；移码 = 补码符号位取反，所以 -128 记作 00000000。",
            ha="left", va="center", fontsize=9, color="#333333")
    return save(fig, "3.1", "signed-number-lines", output_dir)


def _complement_neg5(output_dir: Path | None) -> Path:
    """-5 的原码到反码到补码逐位变换，与 +5 对比。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.6)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    ax.set_title("-5 的三步变换：原码 $10000101$ $\\to$ 反码 $11111010$ $\\to$ 补码 $11111011$",
                 fontsize=11)
    x0, w, h = 1.95, 0.55, 0.5

    def row(y, label, bits, mark=None):
        ax.text(x0 - 0.12, y + h / 2, label, ha="right", va="center", fontsize=10)
        for i, b in enumerate(bits):
            fc = FILL_ORANGE if i == 0 else FILL_BLUE
            ec = ORANGE if i == 0 else "#333333"
            lw = 1.4 if i == 0 else 1.0
            if mark and i in mark:
                fc = FILL_RED
                ec = SECONDARY
                lw = 1.8
            ax.add_patch(Rectangle((x0 + i * w, y), w, h, facecolor=fc, edgecolor=ec, lw=lw))
            ax.text(x0 + (i + 0.5) * w, y + h / 2, b, ha="center", va="center",
                    fontsize=11, color=PRIMARY)

    x_end = x0 + 8 * w
    ax.text(0.2, 7.85, "+5（正数）：原码、反码、补码完全相同", fontsize=10.5, color=PRIMARY, weight="bold")
    ax.text(x0 + w / 2, 7.45, "符号位", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(x0 + 4.5 * w, 7.45, "数值位（7 位）", ha="center", fontsize=8.5, color=PRIMARY)
    row(6.55, "原码", "00000101")
    row(5.65, "反码", "00000101")
    row(4.75, "补码", "00000101")
    ax.annotate("", xy=(x_end + 0.45, 5.05), xytext=(x_end + 0.45, 6.95),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.text(x_end + 0.6, 6.0, "正数三者相同", fontsize=9.5, color=PRIMARY, va="center")

    ax.text(0.2, 4.05, "-5（负数）：符号位保持 1，数值位逐位取反，再加 1", fontsize=10.5,
            color=SECONDARY, weight="bold")
    row(3.2, "原码", "10000101")
    row(2.15, "反码", "11111010", mark=set(range(1, 8)))
    row(1.1, "补码", "11111011", mark={7})
    ax.annotate("", xy=(x_end + 0.45, 2.7), xytext=(x_end + 0.45, 3.15),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax.text(x_end + 0.6, 2.92, "数值位逐位取反，符号位不动", fontsize=9.5, color=SECONDARY, va="center")
    ax.annotate("", xy=(x_end + 0.45, 1.65), xytext=(x_end + 0.45, 2.1),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax.text(x_end + 0.6, 1.87, "末位加 1：0 + 1 = 1，无进位", fontsize=9.5, color=SECONDARY, va="center")
    ax.text(0.2, 0.5,
            "验证：$11111011 = -128 + 64 + 32 + 16 + 8 + 2 + 1 = -5$；橙色格是符号位，红色边框是被改动的位。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "complement-neg5", output_dir)


def _complement_5_minus_7(output_dir: Path | None) -> Path:
    """8 位补码计算 5 - 7：竖式、最高位进位与结果还原。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.4,
                                 gridspec_kw={"width_ratios": [1.2, 1.0]})
    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0, 9.2)
    ax1.axis("off")
    ax1.set_title("竖式：$5 + (-7)$ 的补码加法", fontsize=11)
    ax1.text(0.2, 8.5, "求 [-7]补：$00000111$ 取反得 $11111000$，加 1 得 $11111001$",
             fontsize=9.5, color=SECONDARY)
    x0, w, h = 1.85, 0.55, 0.5

    def col(i):
        return x0 + i * w

    ax1.text(x0 - 0.12, 6.55, "进位", ha="right", va="center", fontsize=9.5, color=ORANGE)
    ax1.text(col(7) + w / 2, 6.55, "1", ha="center", va="center", fontsize=9.5, color=ORANGE)
    ax1.text(x0 - 0.12, 6.05, "[5]补", ha="right", va="center", fontsize=9.5)
    _cells(ax1, col(1), 5.8, "00000101", w=w, h=h, fontsize=11)
    ax1.text(x0 - 0.12, 5.35, "[-7]补", ha="right", va="center", fontsize=9.5)
    _cells(ax1, col(1), 5.1, "11111001", w=w, h=h, fontsize=11)
    ax1.plot([col(0), col(9)], [4.95, 4.95], color="#333333", lw=1.2)
    ax1.text(x0 - 0.12, 4.45, "结果", ha="right", va="center", fontsize=9.5, color=PRIMARY)
    _cells(ax1, col(0), 4.2, "0", w=w, h=h, color=GREY, fill="#F2F2F2", fontsize=11)
    for i, b in enumerate("11111110"):
        idx = i + 1
        fc = FILL_ORANGE if idx == 1 else FILL_BLUE
        ec = ORANGE if idx == 1 else "#333333"
        ax1.add_patch(Rectangle((col(idx), 4.2), w, h, facecolor=fc, edgecolor=ec,
                                lw=1.4 if idx == 1 else 1.0))
        ax1.text(col(idx) + w / 2, 4.45, b, ha="center", va="center", fontsize=11, color=PRIMARY)
    ax1.text(col(1) + w / 2, 3.8, "符号位", ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(col(5.5), 3.8, "数值位", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(0.2, 3.2, "最高位进位为 0；若为 1，超出 8 位的进位直接丢弃，只保留低 8 位。",
             fontsize=9.5, color="#333333")
    ax1.text(0.2, 2.55, "符号位是 1：$11111110$ 表示负数（无符号读数 254 是错的）。",
             fontsize=9.5, color="#333333")
    ax1.text(0.2, 1.9, "按权展开验证：$11111110 = -128 + 64 + 32 + 16 + 8 + 4 + 2 = -2$",
             fontsize=9.5, color="#333333")
    ax1.text(0.2, 1.25, "所以 $5 - 7 = -2$，与十进制一致。", fontsize=9.5, color=PRIMARY)

    ax2.set_xlim(0, 5.4)
    ax2.set_ylim(0, 9.2)
    ax2.axis("off")
    ax2.set_title("结果怎么读回真值", fontsize=11)
    _box(ax2, 0.5, 7.4, 4.4, 0.85, "结果 $11111110$", fc=FILL_ORANGE, ec=ORANGE, fontsize=10.5)
    _box(ax2, 0.5, 5.75, 4.4, 0.85, "取反：$00000001$", fontsize=10.5)
    _box(ax2, 0.5, 4.1, 4.4, 0.85, "加 1：$00000010 = 2$", fontsize=10.5)
    _box(ax2, 0.5, 2.45, 4.4, 0.85, "添负号：真值 $= -2$", fc=FILL_GREEN, ec=GREEN, fontsize=10.5)
    for y0, y1, label in ((7.4, 6.6, "符号位 1：是负数，取反"),
                          (5.75, 4.95, "末位加 1"),
                          (4.1, 3.3, "还原为负数")):
        ax2.annotate("", xy=(2.7, y1), xytext=(2.7, y0),
                     arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
        ax2.text(2.85, (y0 + y1) / 2, label, ha="left", va="center", fontsize=9, color=ORANGE)
    ax2.text(2.7, 1.7, "验证：$5 - 7 = -2$", ha="center", fontsize=10, color=PRIMARY)
    ax2.text(2.7, 1.0, "-2 落在 -128 到 127 内，没有溢出", ha="center", fontsize=9.5, color="#333333")
    return save(fig, "3.1", "complement-5-minus-7", output_dir)


def _bcd_369(output_dir: Path | None) -> Path:
    """369 的 8421 BCD（每 4 位一组）与纯二进制并排对比。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 8.0)
    ax.axis("off")
    ax.set_title("8421 BCD 与纯二进制：同样表示 369，位串完全不同", fontsize=11)
    ax.text(0.2, 7.35, "8421 BCD：每 4 位一组表示 1 位十进制数，组内按 8-4-2-1 加权，组间不进位",
            fontsize=10, color=PRIMARY)
    w, h = 0.62, 0.6
    x0 = 0.6
    bcd = "001101101001"
    weights = "8421"
    digits = "369"
    for g in range(3):
        gx = x0 + g * 4 * w
        ax.text(gx + 2 * w, 6.95, digits[g], ha="center", va="center", fontsize=14,
                color=ORANGE, weight="bold")
        for j in range(4):
            cx = gx + j * w
            ax.text(cx + w / 2, 6.32, weights[j], ha="center", va="center", fontsize=8.5, color=GREY)
            bit = bcd[g * 4 + j]
            ax.add_patch(Rectangle((cx, 5.5), w, h, facecolor=FILL_BLUE if bit == "1" else "#FFFFFF",
                                   edgecolor=PRIMARY, lw=1.2))
            ax.text(cx + w / 2, 5.8, bit, ha="center", va="center", fontsize=11, color=PRIMARY)
        ax.text(gx + 2 * w, 5.05, ["0+0+2+1=3", "0+4+2+0=6", "8+0+0+1=9"][g], ha="center",
                fontsize=9, color="#333333")
    for gx in (x0 + 4 * w, x0 + 8 * w):
        ax.plot([gx, gx], [4.95, 7.05], color=GREY, ls="--", lw=1.0)

    ax.text(0.2, 4.25, "369 的纯二进制：$101110001$（9 位），每一位权重翻倍", fontsize=10, color=SECONDARY)
    bin_weights = ["256", "128", "64", "32", "16", "8", "4", "2", "1"]
    bits = "101110001"
    for i, (wt, bit) in enumerate(zip(bin_weights, bits)):
        cx = x0 + i * w
        ax.text(cx + w / 2, 3.62, wt, ha="center", va="center", fontsize=8.5, color=GREY)
        ax.add_patch(Rectangle((cx, 2.75), w, h, facecolor=FILL_BLUE if bit == "1" else "#FFFFFF",
                               edgecolor=PRIMARY, lw=1.2))
        ax.text(cx + w / 2, 3.05, bit, ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(x0, 2.25, "$256 + 64 + 32 + 16 + 1 = 369$", fontsize=10)
    ax.text(0.2, 1.45,
            "注意：把 BCD 位串 $0011\\ 0110\\ 1001$ 当纯二进制读得 $873$（$3 \\times 256 + 6 \\times 16 + 9$），不是 369。",
            fontsize=9, color=SECONDARY)
    ax.text(0.2, 0.75, "BCD 四位中只有 0000 到 1001 有效，1010 到 1111 是无效码。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "bcd-369", output_dir)


def _parity_check(output_dir: Path | None) -> Path:
    """7 位数据 + 1 位校验位：奇校验与偶校验各两例。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.4)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    ax.set_title("奇偶校验：7 位数据 + 1 位校验位，凑成 8 位码字", fontsize=11)
    w, h = 0.62, 0.55
    px = 0.95
    dx = 1.85
    ax.text(px + w / 2, 7.15, "校验位 P", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(dx + 3.5 * w, 7.15, "7 位数据 D6 到 D0", ha="center", fontsize=9.5, color=PRIMARY)
    rows = [
        ("数据 1011001：已有 4 个 1", 6.35, "1011001", [
            ("1", "奇校验：P=1，共 5 个 1（奇数）满足", 5.4),
            ("0", "偶校验：P=0，共 4 个 1（偶数）满足", 4.6),
        ]),
        ("数据 1011000：已有 3 个 1", 3.9, "1011000", [
            ("0", "奇校验：P=0，共 3 个 1（奇数）满足", 2.95),
            ("1", "偶校验：P=1，共 4 个 1（偶数）满足", 2.15),
        ]),
    ]
    for header, hy, data, cases in rows:
        ax.text(0.2, hy, header, fontsize=10.5, color=PRIMARY, weight="bold")
        for pbit, note, y in cases:
            ax.add_patch(Rectangle((px, y), w, h, facecolor=FILL_ORANGE, edgecolor=ORANGE, lw=1.5))
            ax.text(px + w / 2, y + h / 2, pbit, ha="center", va="center", fontsize=11, color=ORANGE)
            _cells(ax, dx, y, data, w=w, h=h, fontsize=11)
            ax.text(dx + 7 * w + 0.35, y + h / 2, note, ha="left", va="center",
                    fontsize=9.5, color="#333333")
    ax.text(0.2, 1.35,
            "规则：校验位只负责把整串中 1 的个数补成奇数（奇校验）或偶数（偶校验）。",
            fontsize=9.5, color="#333333")
    ax.text(0.2, 0.65,
            "接收方重数 1 的个数；奇偶不对就说明传输出错（只能查出奇数个位翻转）。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "parity-check", output_dir)


def _gray_4bit(output_dir: Path | None) -> Path:
    """4 位二进制与格雷码逐行对照，标出相邻行变化的位。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=6.8)
    ax.set_xlim(0, 5.0)
    ax.set_ylim(0.4, 17.9)
    ax.axis("off")
    ax.set_title("4 位二进制 vs 格雷码：相邻码字变化几位", fontsize=11)
    w, h = 0.34, 0.72
    bx, gx = 0.85, 2.85
    ax.text(0.35, 17.35, "十进制", ha="center", va="center", fontsize=9)
    ax.text(bx + 2 * w, 17.35, "二进制", ha="center", va="center", fontsize=9)
    ax.text(2.45, 17.35, "变位", ha="center", va="center", fontsize=9)
    ax.text(gx + 2 * w, 17.35, "格雷码", ha="center", va="center", fontsize=9)
    ax.text(4.45, 17.35, "变位", ha="center", va="center", fontsize=9)
    grays = ["0000", "0001", "0011", "0010", "0110", "0111", "0101", "0100",
             "1100", "1101", "1111", "1110", "1010", "1011", "1001", "1000"]
    prev_b = None
    prev_g = None
    for r in range(16):
        y = 16.35 - r * 0.95
        b = format(r, "04b")
        g = grays[r]
        ax.text(0.35, y + h / 2, str(r), ha="center", va="center", fontsize=9)
        bmark = set()
        if prev_b is not None:
            bmark = {i for i in range(4) if b[i] != prev_b[i]}
        _cells(ax, bx, y, b, w=w, h=h, mark=bmark, fontsize=8.5, lw=0.8)
        if prev_b is None:
            ax.text(2.45, y + h / 2, "-", ha="center", va="center", fontsize=8.5, color=GREY)
        else:
            ax.text(2.45, y + h / 2, str(len(bmark)), ha="center", va="center", fontsize=9,
                    color=SECONDARY if len(bmark) > 1 else "#555555")
        gmark = set()
        if prev_g is not None:
            gmark = {i for i in range(4) if g[i] != prev_g[i]}
        _cells(ax, gx, y, g, w=w, h=h, mark=gmark, fontsize=8.5, lw=0.8,
               mark_fill="#D9F0E6", mark_edge=GREEN)
        ax.text(4.45, y + h / 2, "-" if prev_g is None else "1", ha="center", va="center",
                fontsize=9, color=GREEN)
        prev_b, prev_g = b, g
    # 框出二进制 7 到 8 的跳变（0111 到 1000，四位全变）
    y7 = 16.35 - 7 * 0.95
    y8 = 16.35 - 8 * 0.95
    ax.add_patch(Rectangle((0.15, y8 - 0.08), 4.6, (y7 + h + 0.08) - (y8 - 0.08),
                           fill=False, edgecolor=ORANGE, lw=1.2, ls="--"))
    ax.text(2.5, 1.55,
            "转换：$G_3 = B_3$，$G_i = B_i \\oplus B_{i+1}$；例 $B = 1011$ 得 $G = 1110$",
            ha="center", fontsize=9, color="#333333")
    ax.text(2.5, 0.75,
            "格雷码相邻只变 1 位（像走楼梯一次跨一级），代价是不能直接做加减法。",
            ha="center", fontsize=9, color="#333333")
    return save(fig, "3.1", "gray-4bit", output_dir)


def _ascii_7bit(output_dir: Path | None) -> Path:
    """ASCII 7 位编码：A、a、0 的位串与位权 64 到 1。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.9)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("ASCII：7 位二进制表示 1 个字符，共 $2^7 = 128$ 个", fontsize=11)
    w, h = 0.66, 0.62
    x0 = 1.55
    weights = ["64", "32", "16", "8", "4", "2", "1"]
    for i, wt in enumerate(weights):
        ax.text(x0 + (i + 0.5) * w, 5.45, wt, ha="center", va="center", fontsize=9, color=GREY)
    ax.text(0.75, 5.45, "位权", ha="center", va="center", fontsize=9, color=GREY)
    rows = [("A", "1000001", "= 65（十六进制 41）", 4.45),
            ("a", "1100001", "= 97（十六进制 61）", 3.45),
            ("0", "0110000", "= 48（十六进制 30）", 2.45)]
    for ch, bits, note, y in rows:
        ax.text(0.75, y + h / 2, ch, ha="center", va="center", fontsize=16, color=PRIMARY, weight="bold")
        _cells(ax, x0, y, bits, w=w, h=h, fontsize=11)
        ax.text(x0 + 7 * w + 0.35, y + h / 2, note, ha="left", va="center", fontsize=9.5, color="#333333")
    # 标出大小写只差权重 32 的那一列
    ax.add_patch(Rectangle((x0 + w, 2.35), w, 2.8, fill=False, edgecolor=ORANGE, lw=1.6, ls="--"))
    ax.text(x0 + 1.5 * w, 5.95, "A 与 a 只差 32 这一位", ha="center", fontsize=9, color=ORANGE)
    ax.text(0.2, 1.45, "数字字符 0 到 9：高三位固定 011，低四位正好是 0000 到 1001。",
            fontsize=9.5, color="#333333")
    ax.text(0.2, 0.7, "7 位数据 + 1 位校验位正好 8 位（见 5.4 奇偶校验）；ASCII 只覆盖英文与常用符号。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "ascii-7bit", output_dir)


def _binary_addition(output_dir: Path | None) -> Path:
    """二进制加法示例 1、2 的进位竖式，以及 8 位溢出示例。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.2,
                                 gridspec_kw={"width_ratios": [1.0, 1.1]})
    ax1.set_xlim(0, 8.6)
    ax1.set_ylim(0, 10.2)
    ax1.axis("off")
    ax1.set_title("(a) 两个加法竖式", fontsize=11)
    w, h = 0.55, 0.5

    # 示例 1：11 + 10 = 101
    ax1.text(0.2, 9.55, "$11_2 + 10_2 = 101_2$（$3 + 2 = 5$）", fontsize=10.5, color=PRIMARY)
    x0 = 2.35
    ax1.text(x0 - 0.12, 8.35, "进位", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 + w / 2, 8.35, "1", ha="center", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 - 0.12, 7.65, "11", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 7.4, [None, "1", "1"], w=w, h=h, fontsize=11)
    ax1.text(x0 - 0.12, 6.85, "+ 10", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 6.6, [None, "1", "0"], w=w, h=h, fontsize=11)
    ax1.plot([x0, x0 + 3 * w], [6.45, 6.45], color="#333333", lw=1.2)
    ax1.text(x0 - 0.12, 5.75, "结果", ha="right", va="center", fontsize=10, color=PRIMARY)
    _cells(ax1, x0, 5.5, ["1", "0", "1"], w=w, h=h, fontsize=11)
    ax1.text(x0 + 3 * w + 0.25, 8.35, "1 + 1 产生进位 1", fontsize=9, color=ORANGE, va="center")
    ax1.text(x0 + 3 * w + 0.25, 7.65, "$1 + 0 = 1$", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 3 * w + 0.25, 6.85, "$1 + 1 = 10$：写 0 进 1", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 3 * w + 0.25, 5.75, "进位落到最高位", fontsize=9, color=PRIMARY, va="center")

    # 示例 2：110 + 101 = 1011
    ax1.text(0.2, 4.75, "$110_2 + 101_2 = 1011_2$（$6 + 5 = 11$）", fontsize=10.5, color=PRIMARY)
    x0 = 1.8
    ax1.text(x0 - 0.12, 3.65, "进位", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 + w / 2, 3.65, "1", ha="center", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 - 0.12, 2.95, "110", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 2.7, [None, "1", "1", "0"], w=w, h=h, fontsize=11)
    ax1.text(x0 - 0.12, 2.15, "+ 101", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 1.9, [None, "1", "0", "1"], w=w, h=h, fontsize=11)
    ax1.plot([x0, x0 + 4 * w], [1.75, 1.75], color="#333333", lw=1.2)
    ax1.text(x0 - 0.12, 1.05, "结果", ha="right", va="center", fontsize=10, color=PRIMARY)
    _cells(ax1, x0, 0.8, ["1", "0", "1", "1"], w=w, h=h, fontsize=11)
    ax1.text(x0 + 4 * w + 0.25, 3.65, "最高位 1+1 进位", fontsize=9, color=ORANGE, va="center")
    ax1.text(x0 + 4 * w + 0.25, 2.95, "$0 + 1 = 1$", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 4 * w + 0.25, 2.15, "$1 + 0 = 1$", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 4 * w + 0.25, 1.05, "进位落到最高位", fontsize=9, color=PRIMARY, va="center")

    # 溢出示例：255 + 32
    ax2.set_xlim(0, 10.2)
    ax2.set_ylim(0, 10.2)
    ax2.axis("off")
    ax2.set_title("(b) 8 位加法溢出", fontsize=11)
    ax2.text(0.2, 9.55, "$11111111_2 + 00100000_2$（$255 + 32 = 287$）", fontsize=10.5, color=PRIMARY)
    x0 = 1.75
    w2, h2 = 0.5, 0.5
    ax2.text(x0 - 0.12, 8.25, "进位", ha="right", va="center", fontsize=9, color=ORANGE)
    for idx in (0, 1, 2):
        ax2.text(x0 + (idx + 0.5) * w2, 8.25, "1", ha="center", va="center", fontsize=9, color=ORANGE)
    ax2.text(x0 - 0.12, 7.55, "255", ha="right", va="center", fontsize=10)
    _cells(ax2, x0, 7.3, [None] + list("11111111"), w=w2, h=h2, fontsize=10.5)
    ax2.text(x0 - 0.12, 6.75, "32", ha="right", va="center", fontsize=10)
    _cells(ax2, x0, 6.5, [None] + list("00100000"), w=w2, h=h2, fontsize=10.5)
    ax2.plot([x0, x0 + 9 * w2], [6.35, 6.35], color="#333333", lw=1.2)
    ax2.text(x0 - 0.12, 5.65, "结果", ha="right", va="center", fontsize=10, color=PRIMARY)
    _cells(ax2, x0, 5.4, ["1"] + list("00011111"), w=w2, h=h2, mark={0}, fontsize=10.5)
    ax2.text(x0 + 0.5 * w2, 4.85, "进位 1 被丢弃", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(0.2, 4.15, "低 8 位结果 $00011111 = 31$，与真实值 287 差 256（一个模 $2^8$）。",
             fontsize=9.5, color="#333333")
    ax2.text(0.2, 3.4, "8 位无符号数最大 255；255 + 32 需要 9 位，8 位装不下，这就是溢出。",
             fontsize=9.5, color="#333333")
    ax2.text(0.2, 2.65, "硬件只看低 8 位：最高位有进位，说明无符号结果溢出。",
             fontsize=9.5, color="#333333")
    ax2.text(0.2, 1.9, "有符号数则看符号：两正相加得负、两负相加得正，也是溢出。",
             fontsize=9.5, color="#333333")
    return save(fig, "3.1", "binary-addition", output_dir)


def _binary_subtraction(output_dir: Path | None) -> Path:
    """借位减法竖式（11011 - 110）与补码减法流程。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=4.0)
    ax1.set_xlim(0, 8.6)
    ax1.set_ylim(0, 9.0)
    ax1.axis("off")
    ax1.set_title("(a) 借位减法：$11011_2 - 110_2 = 10101_2$", fontsize=10.5)
    ax1.text(0.2, 8.35, "$27 - 6 = 21$；借 1 当 2", fontsize=9.5, color="#333333")
    w, h = 0.55, 0.5
    x0 = 2.15
    ax1.text(x0 - 0.12, 7.35, "借位", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 + 1.5 * w, 7.35, "-1", ha="center", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 + 2.5 * w, 7.35, "2", ha="center", va="center", fontsize=9, color=ORANGE)
    ax1.text(x0 - 0.12, 6.65, "11011", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 6.4, list("11011"), w=w, h=h, fontsize=11)
    ax1.text(x0 - 0.12, 5.85, "- 110", ha="right", va="center", fontsize=10)
    _cells(ax1, x0, 5.6, list("00110"), w=w, h=h, fontsize=11)
    ax1.plot([x0, x0 + 5 * w], [5.45, 5.45], color="#333333", lw=1.2)
    ax1.text(x0 - 0.12, 4.75, "结果", ha="right", va="center", fontsize=10, color=PRIMARY)
    _cells(ax1, x0, 4.5, list("10101"), w=w, h=h, fontsize=11)
    ax1.text(x0 + 5 * w + 0.2, 7.35, "b2 向 b3 借 1", fontsize=9, color=ORANGE, va="center")
    ax1.text(x0 + 5 * w + 0.2, 6.65, "$1 - 0 = 1$，$1 - 1 = 0$", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 5 * w + 0.2, 5.85, "$2 - 1 = 1$", fontsize=9, color="#333333", va="center")
    ax1.text(x0 + 5 * w + 0.2, 4.75, "$0 - 0 = 0$", fontsize=9, color="#333333", va="center")
    ax1.text(0.2, 3.65, "$0 - 1$ 不够减，向高位借 1 当 2，再算 $2 - 1 = 1$。",
             fontsize=9.5, color="#333333")
    ax1.text(0.2, 2.95, "被借走 1 的那一位要减 1：b3 从 1 变成 0。", fontsize=9.5, color="#333333")
    ax1.text(0.2, 2.25, "减法是逐位借位，高位不够时要一路借上去。", fontsize=9.5, color="#333333")

    ax2.set_xlim(0, 6.0)
    ax2.set_ylim(0, 9.0)
    ax2.axis("off")
    ax2.set_title("(b) 电路里怎么做减法", fontsize=10.5)
    _box(ax2, 0.9, 7.2, 4.2, 0.8, "被减数 $A$ 与减数 $B$", fontsize=10)
    _box(ax2, 0.9, 5.5, 4.2, 0.8, "把 $B$ 取反加 1 得 $(-B)$ 的补码", fc=FILL_ORANGE, ec=ORANGE, fontsize=10)
    _box(ax2, 0.9, 3.8, 4.2, 0.8, "与 $A$ 一起送进加法器相加", fontsize=10)
    _box(ax2, 0.9, 2.1, 4.2, 0.8, "丢弃最高进位，取低 8 位", fc=FILL_GREEN, ec=GREEN, fontsize=10)
    for y0, y1, lab in ((7.2, 6.3, "求相反数"), (5.5, 4.6, "换成加法"), (3.8, 2.9, "按模截断")):
        ax2.annotate("", xy=(3.0, y1), xytext=(3.0, y0),
                     arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
        ax2.text(3.15, (y0 + y1) / 2, lab, ha="left", va="center", fontsize=9, color=ORANGE)
    ax2.text(0.3, 1.35, "减法不需要单独的借位电路，", fontsize=9.5, color="#333333")
    ax2.text(0.3, 0.75, "只多用几个反相器和一次加 1。", fontsize=9.5, color="#333333")
    return save(fig, "3.1", "binary-subtraction", output_dir)


def _binary_multiplication(output_dir: Path | None) -> Path:
    """101 x 11 的竖式：两行部分积与移位相加。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=4.2)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 9.0)
    ax.axis("off")
    ax.set_title("二进制乘法：$101_2 \\times 11_2 = 1111_2$（$5 \\times 3 = 15$）", fontsize=11)
    w, h = 0.55, 0.5
    x0 = 2.3
    ax.text(x0 - 0.12, 7.35, "101", ha="right", va="center", fontsize=10)
    _cells(ax, x0, 7.1, ["0", "1", "0", "1"], w=w, h=h, fontsize=11)
    ax.text(x0 - 0.12, 6.55, "x 11", ha="right", va="center", fontsize=10)
    _cells(ax, x0, 6.3, ["0", "0", "1", "1"], w=w, h=h, fontsize=11)
    ax.plot([x0, x0 + 4 * w], [6.15, 6.15], color="#333333", lw=1.2)
    ax.text(x0 - 0.12, 5.55, "部分积 1", ha="right", va="center", fontsize=9.5)
    _cells(ax, x0, 5.3, ["0", "1", "0", "1"], w=w, h=h, fontsize=11)
    ax.text(x0 - 0.12, 4.75, "部分积 2", ha="right", va="center", fontsize=9.5)
    _cells(ax, x0, 4.5, ["1", "0", "1", "0"], w=w, h=h, fontsize=11)
    ax.plot([x0, x0 + 4 * w], [4.35, 4.35], color="#333333", lw=1.2)
    ax.text(x0 - 0.12, 3.75, "结果", ha="right", va="center", fontsize=10, color=PRIMARY)
    _cells(ax, x0, 3.5, ["1", "1", "1", "1"], w=w, h=h, fontsize=11)
    xr = x0 + 4 * w + 0.35
    ax.text(xr, 7.35, "被乘数 $101$", fontsize=9.5, va="center")
    ax.text(xr, 6.55, "乘数 $11$", fontsize=9.5, va="center")
    ax.text(xr, 5.55, "$101 \\times 1$（乘数最低位 1）", fontsize=9.5, va="center", color="#333333")
    ax.text(xr, 4.75, "$101 \\times 1$ 左移一位（乘数高位 1）", fontsize=9.5, va="center", color="#333333")
    ax.text(xr, 3.75, "$0101 + 1010 = 1111$", fontsize=9.5, va="center", color=PRIMARY)
    ax.text(0.2, 2.55,
            "乘法表只有 $0 \\times 0 = 0$、$0 \\times 1 = 0$、$1 \\times 1 = 1$；每一行部分积要么全 0，要么照抄被乘数。",
            fontsize=9.5, color="#333333")
    ax.text(0.2, 1.75, "左移一位等于乘 2，所以硬件用“移位 + 加法”完成乘法。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "binary-multiplication", output_dir)


def _binary_division(output_dir: Path | None) -> Path:
    """1010 / 10 的长除法竖式与逐步注释。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    ax.set_xlim(0, 9.2)
    ax.set_ylim(0, 9.0)
    ax.axis("off")
    ax.set_title("二进制长除法：$1010_2 \\div 10_2 = 101_2$（$10 \\div 2 = 5$）", fontsize=11)
    lines = [
        "        1 0 1",
        "      --------",
        "1 0 ) 1 0 1 0",
        "      1 0",
        "      ----",
        "        0 1 0",
        "          1 0",
        "          ---",
        "            0",
    ]
    ax.text(0.4, 8.2, "\n".join(lines), family="monospace", fontsize=13, va="top",
            linespacing=1.35, color="#222222")
    ax.text(4.3, 8.0, "商 $101$：每位只写 0 或 1", fontsize=9.5, color=PRIMARY)
    ax.text(4.3, 7.05, "第一步：$10$ 够减 $10$，商 1", fontsize=9.5, color="#333333")
    ax.text(4.3, 6.1, "余 0，落下下一位 1，得 $01$", fontsize=9.5, color="#333333")
    ax.text(4.3, 5.15, "$01 < 10$ 不够减，商 0，再落下一位", fontsize=9.5, color="#333333")
    ax.text(4.3, 4.2, "$010$ 够减 $10$，商 1，余 0", fontsize=9.5, color="#333333")
    ax.text(4.3, 3.25, "每次只判断够不够减，不用试商", fontsize=9.5, color="#333333")
    ax.text(4.3, 2.3, "商 $101_2 = 5$，余数 0", fontsize=9.5, color=PRIMARY)
    ax.text(0.4, 0.9, "被除数 $1010_2 = 10$，除数 $10_2 = 2$，所以 $10 \\div 2 = 5$。",
            fontsize=9.5, color="#333333")
    return save(fig, "3.1", "binary-division", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _radix_and_complement(output_dir),
        _binary_weights(output_dir),
        _signed_number_lines(output_dir),
        _complement_neg5(output_dir),
        _complement_5_minus_7(output_dir),
        _bcd_369(output_dir),
        _parity_check(output_dir),
        _gray_4bit(output_dir),
        _ascii_7bit(output_dir),
        _binary_addition(output_dir),
        _binary_subtraction(output_dir),
        _binary_multiplication(output_dir),
        _binary_division(output_dir),
    ]
