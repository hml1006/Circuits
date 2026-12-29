"""3.8 可编程逻辑器件：PLA/PAL 与阵列、FPGA 结构。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save, timing

CHAPTERS = ["3.8"]


def _array_panel(ax, title, or_programmable, note):
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(title, fontsize=11, pad=6)

    # 输入缓冲器
    for i, x in enumerate((1.0, 1.9, 2.8)):
        ax.add_patch(plt.Rectangle((x - 0.22, 4.95), 0.44, 0.5, facecolor="white",
                                   edgecolor=PRIMARY, linewidth=1.0))
        ax.plot([x, x], [2.1, 4.95], color=PRIMARY, linewidth=1.1)
        ax.plot([x - 0.13, x + 0.13], [5.75, 5.75], color=PRIMARY, linewidth=1.1)
        ax.text(x, 5.95, f"$x_{i}$", ha="center", fontsize=9)

    # 两条乘积线
    for y in (4.2, 3.3):
        ax.plot([0.7, 3.15], [y, y], color=OKABE_ITO["black"], linewidth=1.1)
    ax.text(0.2, 4.2, "P1", fontsize=9, va="center")
    ax.text(0.2, 3.3, "P2", fontsize=9, va="center")

    # 与阵列可编程点
    for (x, y) in [(1.0, 4.2), (2.8, 4.2), (1.9, 3.3), (2.8, 3.3)]:
        ax.plot(x, y, "o", color=SECONDARY, markersize=6)
    ax.text(0.5, 2.55, "与阵列可编程", fontsize=8.5, color=SECONDARY,
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))

    # 或阵列
    for x in (3.7, 4.35):
        ax.plot([x, x], [2.15, 4.2], color=PRIMARY, linewidth=1.1)
        ax.plot([x - 0.12, x + 0.12], [2.15, 2.15], color=PRIMARY, linewidth=1.1)
        ax.text(x, 1.9, "F" + ("1" if x < 4 else "2"), ha="center", fontsize=9)

    for y in (4.2, 3.3):
        ax.plot([3.15, 4.7], [y, y], color=OKABE_ITO["black"], linewidth=1.1)

    hits = [(3.7, 4.2), (4.35, 3.3)]
    if or_programmable:
        for (x, y) in hits:
            ax.plot(x, y, "o", color=SECONDARY, markersize=6)
        ax.text(3.3, 2.55, "或阵列可编程", fontsize=8.5, color=SECONDARY,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
    else:
        for (x, y) in hits:
            ax.plot(x, y, "x", color=OKABE_ITO["black"], markersize=6, mew=1.6)
        ax.text(3.3, 2.55, "或阵列固定", fontsize=8.5, color=OKABE_ITO["black"],
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))

    ax.text(2.5, 1.0, note, ha="center", fontsize=9, color=OKABE_ITO["grey"])


def _fpga(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("FPGA：LUT + 触发器 + 可编程互联", fontsize=11, pad=6)

    # 3x3 CLB 阵列
    for r in range(3):
        for c in range(3):
            x, y = 0.6 + c * 1.35, 1.6 + r * 1.35
            ax.add_patch(plt.Rectangle((x, y), 0.95, 0.95, facecolor="#EAF2F8",
                                       edgecolor=PRIMARY, linewidth=1.2))
            ax.text(x + 0.475, y + 0.475, "CLB", ha="center", va="center", fontsize=8,
                    color=PRIMARY)
    # 互联
    for k in range(4):
        xx = 0.2 + k * 1.35
        ax.plot([xx, xx], [1.3, 5.75], color=OKABE_ITO["grey"], linewidth=1.0, linestyle=":")
        yy = 1.25 + k * 1.35
        ax.plot([0.15, 4.3], [yy, yy], color=OKABE_ITO["grey"], linewidth=1.0, linestyle=":")
    ax.text(2.1, 0.75, "可编程互联矩阵", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])
    for x, y in ((0.45, 5.72), (4.05, 5.72), (0.45, 0.95), (4.05, 0.95)):
        ax.text(x, y, "IOB", ha="center", fontsize=7.5, color=ACCENT)

    # LUT 细节
    ax.add_patch(plt.Rectangle((4.85, 0.85), 5.0, 4.5, facecolor="white",
                               edgecolor=OKABE_ITO["grey"], linewidth=1.0, linestyle="--"))
    ax.text(7.35, 5.0, "一个 CLB 内部", ha="center", fontsize=9,
            color=OKABE_ITO["grey"])

    # 16 位 SRAM 真值表
    ax.add_patch(plt.Rectangle((5.2, 3.3), 1.65, 1.05, facecolor="#FDF2E3",
                               edgecolor=SECONDARY, linewidth=1.2))
    for r in range(4):
        for c in range(4):
            ax.add_patch(plt.Rectangle((5.34 + c * 0.36, 3.42 + r * 0.22), 0.28, 0.15,
                                       facecolor="white", edgecolor=SECONDARY, linewidth=0.6))
    ax.text(6.02, 4.68, "16×SRAM（真值表）", ha="center", fontsize=7.8, color=SECONDARY)

    # MUX 与 FF
    ax.add_patch(plt.Polygon([[7.45, 3.4], [8.35, 3.4], [8.1, 4.2], [7.7, 4.2]],
                             closed=True, facecolor="white", edgecolor=PRIMARY, linewidth=1.2))
    ax.text(7.9, 3.8, "MUX", ha="center", va="center", fontsize=8, color=PRIMARY)
    ax.plot([6.85, 7.45], [3.95, 3.95], color=OKABE_ITO["black"], linewidth=1.0)
    ax.add_patch(plt.Rectangle((8.55, 3.4), 0.62, 0.8, facecolor="white",
                               edgecolor=ACCENT, linewidth=1.2))
    ax.text(8.86, 3.8, "FF", ha="center", va="center", fontsize=9, color=ACCENT)
    ax.annotate("", xy=(8.55, 3.8), xytext=(8.35, 3.8),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.1))
    ax.annotate("", xy=(7.9, 3.4), xytext=(7.9, 2.85),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=1.1))
    ax.text(7.05, 2.65, "4 位输入当地址", fontsize=8, color=PRIMARY)
    ax.text(5.05, 2.15, "4 输入 LUT = 16 位 SRAM + 16 选 1 MUX", fontsize=8.0,
            color=OKABE_ITO["black"])
    ax.text(5.05, 1.55, "输入变，地址变，输出即真值表对应项", fontsize=8.3,
            color=OKABE_ITO["grey"])


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.8）：PAL/GAL 结构、LUT 查表、HDL 与综合
# ---------------------------------------------------------------------------


def _box(ax, cx, cy, w, h, text, color=PRIMARY, fill="#EAF2F8", fontsize=9.5, lw=1.3):
    """圆角方框 + 居中文字。"""
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor=fill,
            edgecolor=color,
            linewidth=lw,
        )
    )
    if text:
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color="#000000")


def _arr(ax, x0, y0, x1, y1, color="#000000", lw=1.4, style="-|>", ls="-"):
    ax.add_patch(
        FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=12, color=color, lw=lw, linestyle=ls)
    )


def _mono(ax, x, y, lines, fontsize=8.4):
    """等宽字体的代码框（只放 ASCII，中文说明写在外面）。"""
    ax.text(
        x,
        y,
        "\n".join(lines),
        ha="left",
        va="top",
        fontsize=fontsize,
        family="monospace",
        color="#111111",
        linespacing=1.45,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F7F7", edgecolor=GREY, lw=0.9),
    )


def _dot_array(ax, title, or_programmable):
    """点阵记号：圆点 = 可编程连接，x = 固定连接。"""
    ax.set_xlim(0, 7.6)
    ax.set_ylim(0, 6.1)
    ax.axis("off")
    ax.set_title(title, fontsize=10.5, pad=6)

    lit_x = [1.0, 1.65, 2.3, 2.95, 3.6, 4.25]
    lit_lab = ["$a$", "$\\bar{a}$", "$b$", "$\\bar{b}$", "$c$", "$\\bar{c}$"]
    row_y = [4.6, 3.75, 2.9]
    row_lab = ["$P_1$", "$P_2$", "$P_3$"]

    for x, lab in zip(lit_x, lit_lab):
        ax.plot([x, x], [2.45, 4.95], color=PRIMARY, lw=1.0)
        ax.text(x, 5.03, lab, ha="center", va="bottom", fontsize=8.5, color=PRIMARY)
    for y, lab in zip(row_y, row_lab):
        ax.plot([0.55, 4.65], [y, y], color="#000000", lw=1.0)
        ax.text(0.42, y, lab, ha="right", va="center", fontsize=8.5)

    # 与阵列可编程点：P1 = ab，P2 = b'c，P3 = a'c
    for c, r in ((0, 0), (2, 0), (3, 1), (4, 1), (1, 2), (4, 2)):
        ax.plot(lit_x[c], row_y[r], "o", color=SECONDARY, ms=5.5)
    ax.text(2.5, 2.22, "与阵列：可编程（圆点 = 接通）", ha="center", fontsize=8.4, color=SECONDARY)

    or_x = [5.35, 6.2]
    for x, lab in zip(or_x, ["$F_1$", "$F_2$"]):
        ax.plot([x, x], [2.55, 4.95], color=PRIMARY, lw=1.0)
        ax.text(x, 5.03, lab, ha="center", va="bottom", fontsize=8.5, color=PRIMARY)
    for y in row_y:
        ax.plot([4.65, 6.65], [y, y], color="#000000", lw=1.0)

    if or_programmable:
        for (x, y) in ((or_x[0], row_y[0]), (or_x[0], row_y[1]), (or_x[1], row_y[0]), (or_x[1], row_y[2])):
            ax.plot(x, y, "o", color=SECONDARY, ms=5.5)
        ax.add_patch(
            Ellipse((5.775, row_y[0]), 1.45, 0.52, fill=False, edgecolor=ORANGE, lw=1.3, ls="--")
        )
        ax.text(3.8, 1.72, "$F_1=P_1+P_2$，$F_2=P_1+P_3$", ha="center", fontsize=9.0)
        ax.text(3.8, 1.18, "或阵列也可编程：P1 能同时送给 F1、F2（共享）", ha="center", fontsize=8.3, color=SECONDARY)
        ax.text(3.8, 0.55, "灵活，但乘积项数量有限、成本高", ha="center", fontsize=8.3, color=GREY)
    else:
        for (x, y) in ((or_x[0], row_y[0]), (or_x[0], row_y[1]), (or_x[1], row_y[2])):
            ax.plot(x, y, "x", color="#000000", ms=6, mew=1.7)
        ax.text(3.8, 1.72, "$F_1=P_1+P_2$，$F_2=P_3$", ha="center", fontsize=9.0)
        ax.text(3.8, 1.18, "或阵列固定（x = 焊死）：F2 借不到 P1", ha="center", fontsize=8.3, color="#333333")
        ax.text(3.8, 0.55, "速度快、成本低，但每个输出能用的乘积项数固定", ha="center", fontsize=8.3, color=GREY)


def _pla_vs_pal(output_dir: Path | None) -> Path:
    """PAL：或阵列固定使乘积项不能共享；附 PAL 四种输出结构。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.6, 5.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1.0], hspace=0.3, wspace=0.12)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])
    _dot_array(ax1, "PLA：与阵列、或阵列都可编程", True)
    _dot_array(ax2, "PAL：与阵列可编程，或阵列固定", False)

    ax3.set_xlim(0, 10.4)
    ax3.set_ylim(0, 2.6)
    ax3.axis("off")
    ax3.set_title("PAL 的四种常用输出结构", fontsize=10.5, pad=4)
    items = [
        ("专用输出", "与-或结果直接送引脚\n纯组合逻辑"),
        ("可编程 I/O", "经三态门到引脚\n引脚可反馈回与阵列"),
        ("寄存器输出", "结果先进 D 触发器再输出\n反馈取 Q，适合做状态机"),
        ("异或输出", "两路与-或送异或门\n便于做计数与比较"),
    ]
    for i, (head, body) in enumerate(items):
        cx = 1.3 + i * 2.6
        _box(ax3, cx, 1.45, 2.3, 1.05, "", color=PRIMARY, fill="#F7FBFF")
        ax3.text(cx, 1.82, head, ha="center", va="center", fontsize=9.0, color=PRIMARY)
        ax3.text(cx, 1.28, body, ha="center", va="center", fontsize=7.8, color="#222222")
    ax3.text(5.2, 0.3, "GAL 在此基础上把输出结构做成可配置的 OLMC（见第 4 节）", ha="center", fontsize=8.2, color=GREY)
    return save(fig, "3.8", "pld-pla-pal-dot", output_dir)


def _gal_olmc(output_dir: Path | None) -> Path:
    """GAL 的 OLMC：内部结构 + 寄存器 / 组合 / 三态三种配置。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.8, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.3, 1.0], wspace=0.08)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    # 左：OLMC 内部结构
    ax1.set_xlim(0, 10.6)
    ax1.set_ylim(0, 6.7)
    ax1.axis("off")
    ax1.set_title("OLMC 内部：输出级可以按配置位换接法", fontsize=10.5, pad=6)
    _box(ax1, 1.05, 3.4, 1.45, 4.0, "与阵列\n（可编程）", color=PRIMARY, fill="#EAF2F8", fontsize=8.8)
    _arr(ax1, 1.8, 4.2, 2.65, 4.2)
    ax1.text(2.2, 4.42, "乘积项", ha="center", fontsize=7.8, color="#333333")
    _box(ax1, 3.2, 4.2, 1.05, 0.95, "或门\n（固定）", color=PRIMARY, fill="#EAF2F8", fontsize=8.2)
    _arr(ax1, 3.75, 4.2, 4.3, 4.2)
    _box(ax1, 4.85, 4.2, 1.05, 0.95, "XOR\n极性", color=SECONDARY, fill="#FFF4E0", fontsize=8.2)
    ax1.text(4.85, 4.88, "极性配置位", ha="center", fontsize=7.6, color=SECONDARY)
    _arr(ax1, 5.4, 4.45, 5.62, 4.48)
    ax1.add_patch(
        Polygon([[5.6, 3.65], [6.9, 3.95], [6.9, 4.45], [5.6, 4.75]], closed=True,
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4)
    )
    ax1.text(6.22, 4.2, "MUX", ha="center", va="center", fontsize=8.0)
    ax1.text(6.25, 4.95, "组合/寄存器选择", ha="center", fontsize=7.6, color=PRIMARY)

    # 触发器与反馈
    _box(ax1, 6.25, 1.75, 1.35, 0.95, "D 触发器\nFF", color=ACCENT, fill="#E8F5EE", fontsize=8.2)
    ax1.plot([5.45, 5.45], [4.2, 1.75], color="#000000", lw=1.2)
    _arr(ax1, 5.45, 1.75, 5.55, 1.75, lw=1.2)
    ax1.plot([6.92, 7.45], [1.75, 1.75], color="#000000", lw=1.2)
    ax1.plot([7.45, 7.45], [1.75, 3.4], color="#000000", lw=1.2)
    ax1.plot([7.45, 5.32], [3.4, 3.4], color="#000000", lw=1.2)
    ax1.plot([5.32, 5.32], [3.4, 3.92], color="#000000", lw=1.2)
    _arr(ax1, 5.32, 3.92, 5.62, 3.95, lw=1.2)

    # 三态门与引脚
    _arr(ax1, 6.9, 4.2, 7.48, 4.2)
    _box(ax1, 8.0, 4.2, 1.0, 0.85, "三态门", color=PRIMARY, fill="#EAF2F8", fontsize=8.2)
    _arr(ax1, 8.0, 5.2, 8.0, 4.65, color=PRIMARY)
    ax1.text(8.0, 5.4, "OE 使能", ha="center", fontsize=7.8, color=PRIMARY)
    ax1.plot([8.5, 9.45], [4.2, 4.2], color="#000000", lw=1.2)
    ax1.add_patch(Circle((9.55, 4.2), 0.12, facecolor="white", edgecolor="#000000", lw=1.2))
    ax1.text(10.05, 4.2, "I/O\n引脚", ha="center", va="center", fontsize=8.4)

    # 反馈回路
    ax1.plot([9.55, 9.55], [4.08, 0.55], color=SKY, lw=1.3, ls="--")
    ax1.plot([9.55, 1.05], [0.55, 0.55], color=SKY, lw=1.3, ls="--")
    _arr(ax1, 1.05, 0.55, 1.05, 1.38, color=SKY, lw=1.3, ls="--")
    ax1.plot([6.25, 6.25], [1.27, 0.55], color=SKY, lw=1.3, ls="--")
    ax1.text(3.85, 0.82, "反馈回与阵列（可选 FF 的 Q 或 I/O 引脚）", ha="center", fontsize=7.8, color=SKY,
             bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
    ax1.text(5.2, 0.15, "配置位存在 EEPROM 里：电可擦除、可重复编程，改写配置位就能换模式",
             ha="center", fontsize=8.0, color="#333333")

    # 右：三种配置
    ax2.set_xlim(0, 8.7)
    ax2.set_ylim(0, 6.7)
    ax2.axis("off")
    ax2.set_title("三种配置：只改配置位，不改连线", fontsize=10.5, pad=6)
    rows = [
        (5.6, "寄存器模式", ["或-异或", "FF", "三态门", "I/O"], "反馈取 FF 的 Q：适合状态机、计数器", True),
        (3.5, "组合逻辑模式", ["或-异或", "旁路 FF", "三态门", "I/O"], "反馈取引脚：适合纯组合译码", True),
        (1.4, "三态输出模式", ["或-异或", "三态门", "I/O"], "OE 关断时输出高阻，引脚可当输入用", False),
    ]
    for y, head, chain, note, fb in rows:
        ax2.text(0.15, y + 0.72, head, ha="left", fontsize=9.4, color=PRIMARY)
        xs = [1.05 + i * 2.05 for i in range(len(chain))]
        for i, (cx, txt) in enumerate(zip(xs, chain)):
            if txt == "FF":
                color, fill = ACCENT, "#E8F5EE"
            elif txt == "三态门":
                color, fill = SECONDARY, "#FFF4E0"
            else:
                color, fill = PRIMARY, "#EAF2F8"
            _box(ax2, cx, y, 1.62, 0.62, txt, color=color, fill=fill, fontsize=8.2)
            if i < len(chain) - 1:
                _arr(ax2, cx + 0.84, y, xs[i + 1] - 0.84, y, lw=1.2)
        if fb:
            ax2.plot([xs[-1], xs[-1]], [y - 0.31, y - 0.62], color=SKY, lw=1.2, ls="--")
            ax2.plot([xs[-1], xs[0]], [y - 0.62, y - 0.62], color=SKY, lw=1.2, ls="--")
            _arr(ax2, xs[0], y - 0.62, xs[0], y - 0.32, color=SKY, lw=1.2, ls="--")
            ax2.text((xs[0] + xs[-1]) / 2, y - 0.47, "反馈到与阵列", ha="center", fontsize=7.4, color=SKY,
                     bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
        ax2.text(0.15, y - 0.98, note, ha="left", fontsize=7.9, color="#333333")
    return save(fig, "3.8", "pld-gal-olmc", output_dir)


def _blocking_vs_nonblocking(output_dir: Path | None) -> Path:
    """同一 always 块交换两个寄存器：阻塞赋值塌成一个值，非阻塞赋值完成交换。"""
    fig, axes = panel_grid(2, ncols=1, width=8.2, height=2.7)
    rows_block = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "a", "kind": "levels", "levels": [(0, 1, 1), (1, 8, 0)], "color": PRIMARY},
        {"name": "b", "kind": "levels", "levels": [(0, 8, 0)], "color": SECONDARY},
    ]
    timing(axes[0], rows_block, t_max=8, marks=[(1, "第 1 个时钟沿")])
    axes[0].set_xlabel("时间 (ns)")
    axes[0].set_title("阻塞赋值  a = b;  b = a;  ：沿后 a、b 都变成 0，交换失败", fontsize=10)

    rows_nb = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "a", "kind": "levels",
         "levels": [(0, 1, 1), (1, 3, 0), (3, 5, 1), (5, 7, 0), (7, 8, 1)], "color": PRIMARY},
        {"name": "b", "kind": "levels",
         "levels": [(0, 1, 0), (1, 3, 1), (3, 5, 0), (5, 7, 1), (7, 8, 0)], "color": SECONDARY},
    ]
    timing(axes[1], rows_nb, t_max=8, marks=[(1, "第 1 个时钟沿")])
    axes[1].set_xlabel("时间 (ns)")
    axes[1].set_title("非阻塞赋值  a <= b;  b <= a;  ：每个时钟沿同时取旧值，a、b 互换", fontsize=10)
    return save(fig, "3.8", "pld-blocking-vs-nonblocking", output_dir)


def _hdl_comb_synth(output_dir: Path | None) -> Path:
    """assign 综合成门电路；always @(*) + case 综合成多路器。"""
    fig, (ax1, ax2) = panel_grid(2, width=6.1, height=4.6)

    ax1.set_xlim(0, 8.5)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    ax1.set_title("assign：两个与门 + 一个或门", fontsize=10.5, pad=6)
    _mono(ax1, 0.2, 6.9, ["assign y = (a & b) | (c & d);"], fontsize=8.6)
    for lab, y, target in (("$a$", 4.5, 4.25), ("$b$", 3.85, 4.0)):
        ax1.text(0.45, y, lab, ha="center", va="center", fontsize=10)
        _arr(ax1, 0.75, y, 1.9, target, lw=1.3)
    _box(ax1, 2.65, 4.12, 1.5, 1.05, "AND1", color=PRIMARY, fill="#EAF2F8", fontsize=9)
    for lab, y, target in (("$c$", 2.55, 2.3), ("$d$", 1.9, 2.05)):
        ax1.text(0.45, y, lab, ha="center", va="center", fontsize=10)
        _arr(ax1, 0.75, y, 1.9, target, lw=1.3)
    _box(ax1, 2.65, 2.17, 1.5, 1.05, "AND2", color=PRIMARY, fill="#EAF2F8", fontsize=9)
    _arr(ax1, 3.4, 4.12, 4.6, 3.45, lw=1.3)
    _arr(ax1, 3.4, 2.17, 4.6, 2.85, lw=1.3)
    _box(ax1, 5.3, 3.15, 1.4, 1.3, "OR", color=PRIMARY, fill="#EAF2F8", fontsize=10)
    _arr(ax1, 6.0, 3.15, 7.0, 3.15, lw=1.3)
    ax1.text(7.3, 3.15, "$y$", ha="center", va="center", fontsize=11)
    ax1.text(4.25, 0.7, "代码里的 & 变与门、| 变或门，一一对应", ha="center", fontsize=8.6, color="#333333")

    ax2.set_xlim(0, 8.5)
    ax2.set_ylim(0, 7.2)
    ax2.axis("off")
    ax2.set_title("always @(*) + case：4 选 1 多路器", fontsize=10.5, pad=6)
    _mono(ax2, 0.2, 6.9, [
        "always @(*) begin",
        "  case (sel)",
        "    2'b00: y = a;",
        "    2'b01: y = b;",
        "    2'b10: y = c;",
        "    2'b11: y = d;",
        "  endcase",
        "end",
    ], fontsize=7.6)
    ax2.add_patch(
        Polygon([[3.1, 0.95], [3.1, 4.15], [5.3, 3.35], [5.3, 1.75]], closed=True,
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4)
    )
    ax2.text(3.95, 2.55, "4 选 1\nMUX", ha="center", va="center", fontsize=8.4)
    for lab, y in (("$a$", 3.85), ("$b$", 3.15), ("$c$", 2.45), ("$d$", 1.75)):
        c = ORANGE if lab == "$c$" else "#000000"
        ax2.text(0.55, y, lab, ha="center", va="center", fontsize=10, color=c)
        _arr(ax2, 0.85, y, 3.1, y, color=c, lw=2.0 if lab == "$c$" else 1.2)
    _arr(ax2, 5.3, 2.55, 6.5, 2.55, lw=1.3)
    ax2.text(6.78, 2.55, "$y$", ha="center", va="center", fontsize=11)
    _arr(ax2, 4.2, 0.35, 4.2, 1.32, lw=1.3)
    ax2.text(4.45, 0.68, "sel[1:0]", ha="left", fontsize=8.6)
    ax2.text(6.0, 3.8, "sel = 2'b10\n选中 c", ha="left", va="top", fontsize=8.4, color=ORANGE)
    ax2.text(6.0, 1.65, "综合结果：一个 4 选 1\n多路器；用 LUT 也能\n实现同样的查表", ha="left", va="top",
             fontsize=8.2, color="#333333")
    return save(fig, "3.8", "pld-hdl-comb-synth", output_dir)


def _fsm_verilog(output_dir: Path | None) -> Path:
    """Moore 型 FSM：状态图与三段 Verilog 代码一一对应。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.8, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.28], wspace=0.08)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    ax1.set_xlim(0, 7.6)
    ax1.set_ylim(0.8, 4.7)
    ax1.axis("off")
    ax1.set_title("状态转移图：IDLE $\\to$ RUN $\\to$ DONE $\\to$ IDLE", fontsize=10.5, pad=6)
    for name, x, out, color, fill in (
        ("IDLE", 1.45, "输出 0", PRIMARY, "#EAF2F8"),
        ("RUN", 3.8, "输出 0", PRIMARY, "#EAF2F8"),
        ("DONE", 6.15, "输出 1", ACCENT, "#E8F5EE"),
    ):
        ax1.add_patch(Circle((x, 2.6), 0.62, facecolor=fill, edgecolor=color, lw=1.5))
        ax1.text(x, 2.78, name, ha="center", va="center", fontsize=9.2)
        ax1.text(x, 2.32, out, ha="center", va="center", fontsize=7.9, color="#333333")
    _arr(ax1, 2.07, 2.72, 3.18, 2.72, lw=1.4)
    ax1.text(2.62, 2.92, "start=1", ha="center", fontsize=8.2)
    _arr(ax1, 4.42, 2.72, 5.53, 2.72, lw=1.4)
    ax1.text(4.97, 2.92, "done=1", ha="center", fontsize=8.2)
    ax1.add_patch(
        FancyArrowPatch((1.14, 3.14), (1.76, 3.14), connectionstyle="arc3,rad=-2.6",
                        arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.3)
    )
    ax1.text(1.45, 3.78, "start=0", ha="center", fontsize=8.2)
    ax1.add_patch(
        FancyArrowPatch((3.49, 3.14), (4.11, 3.14), connectionstyle="arc3,rad=-2.6",
                        arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.3)
    )
    ax1.text(3.8, 3.78, "done=0", ha="center", fontsize=8.2)
    ax1.add_patch(
        FancyArrowPatch((5.61, 2.29), (1.99, 2.29), connectionstyle="arc3,rad=-0.28",
                        arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.3)
    )
    ax1.text(3.8, 1.38, "无条件返回", ha="center", fontsize=8.2)
    _arr(ax1, 0.15, 2.6, 0.81, 2.6, lw=1.3)
    ax1.text(0.45, 2.95, "复位", ha="center", fontsize=8.2)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.set_title("三段代码各管一件事", fontsize=10.5, pad=6)
    blocks = [
        (5.35, 1.35, "(1) 状态寄存器（时序块）", "always @(posedge clk) state <= next_state;",
         "综合成触发器组：记住当前是哪个状态"),
        (3.35, 1.55, "(2) 次态逻辑（组合块）", "always @(*) case (state) ... next_state = ...",
         "综合成组合逻辑（门或 LUT）：对应左图每条箭头"),
        (1.25, 1.35, "(3) 输出逻辑（Moore）", "assign output = (state == DONE);",
         "只看当前状态：DONE 输出 1，其余输出 0"),
    ]
    for cy, h, head, code, note in blocks:
        _box(ax2, 5.0, cy, 9.2, h, "", color=PRIMARY, fill="#F7FBFF")
        ax2.text(0.75, cy + h / 2 - 0.3, head, ha="left", va="center", fontsize=8.8, color=PRIMARY)
        ax2.text(0.75, cy + 0.05, code, ha="left", va="center", fontsize=8.0, family="monospace")
        ax2.text(0.75, cy - h / 2 + 0.28, note, ha="left", va="center", fontsize=8.2, color="#333333")
    _arr(ax2, 5.0, 4.67, 5.0, 4.14, lw=1.2)
    _arr(ax2, 5.0, 2.57, 5.0, 1.94, lw=1.2)
    return save(fig, "3.8", "pld-fsm-verilog", output_dir)


def _synth_flow(output_dir: Path | None) -> Path:
    """综合流程：HDL -> AST -> 布尔方程 -> 优化 -> 工艺映射 -> 网表，并入 EDA 全流程。"""
    fig, (ax,) = panel_grid(1, width=13.0, height=5.2)
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("综合：把 HDL 代码翻译成门和触发器组成的网表", fontsize=11.5, pad=8)
    centers = [1.05 + i * 2.15 for i in range(6)]
    top = [
        ("解析 Parsing", "检查语法\n建抽象语法树"),
        ("转换 Translation", "写成\n布尔方程"),
        ("逻辑优化", "化简、资源共享\n常数传播"),
        ("工艺映射", "映射到 LUT、触发器\n进位链"),
        ("时序优化", "按约束\n调关键路径"),
        ("门级网表", "基本门 + 触发器\n+ 连线"),
    ]
    for i, (head, body) in enumerate(top):
        _box(ax, centers[i], 4.0, 1.85, 1.45, "", color=PRIMARY, fill="#EAF2F8")
        ax.text(centers[i], 4.42, head, ha="center", va="center", fontsize=8.4, color=PRIMARY)
        ax.text(centers[i], 3.82, body, ha="center", va="center", fontsize=7.6, color="#222222")
        if i < 5:
            _arr(ax, centers[i] + 0.95, 4.0, centers[i + 1] - 0.95, 4.0, lw=1.3)
    ax.text(0.1, 4.95, "RTL 综合五步（综合工具内部）", ha="left", fontsize=9.6, color="#333333")

    bottom = ["设计输入\n(HDL 代码)", "功能仿真", "逻辑综合", "布局布线", "时序分析", "配置 / 编程"]
    for i, txt in enumerate(bottom):
        hi = i == 2
        _box(ax, centers[i], 1.45, 1.85, 1.0, txt, color=ORANGE if hi else PRIMARY,
             fill="#FFF4E0" if hi else "#F7FBFF", fontsize=8.0, lw=1.6 if hi else 1.3)
        if i < 5:
            _arr(ax, centers[i] + 0.95, 1.45, centers[i + 1] - 0.95, 1.45, lw=1.3)
    ax.text(0.1, 2.25, "EDA 全流程（FPGA / CPLD）", ha="left", fontsize=9.6, color="#333333")
    _arr(ax, centers[2], 1.98, centers[2], 3.25, color=ORANGE, lw=1.4, ls="--")
    ax.text(centers[2] + 0.15, 2.62, "展开为上方 5 步", ha="left", fontsize=8.2, color=ORANGE)
    ax.text(6.4, 0.5, "综合只决定“用什么硬件”；布局布线再决定“摆在哪、怎么连”，两者都会影响延迟。",
            ha="center", fontsize=8.6, color="#444444")
    return save(fig, "3.8", "pld-synth-flow", output_dir)


def _testbench_wave(output_dir: Path | None) -> Path:
    """半加器 testbench：a、b 每 10 ns 换一组激励，s、c 跟着变化。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.0)
    rows = [
        {"name": "a", "kind": "levels", "levels": [(0, 20, 0), (20, 40, 1)], "color": PRIMARY},
        {"name": "b", "kind": "levels",
         "levels": [(0, 10, 0), (10, 20, 1), (20, 30, 0), (30, 40, 1)], "color": PRIMARY},
        {"name": "s", "kind": "levels",
         "levels": [(0, 10, 0), (10, 20, 1), (20, 30, 1), (30, 40, 0)], "color": ACCENT},
        {"name": "c", "kind": "levels",
         "levels": [(0, 10, 0), (10, 20, 0), (20, 30, 0), (30, 40, 1)], "color": SECONDARY},
    ]
    phases = [(0, 10, "a=0, b=0"), (10, 20, "a=0, b=1"), (20, 30, "a=1, b=0"), (30, 40, "a=1, b=1")]
    timing(ax, rows, t_max=40, phases=phases)
    ax.set_xlabel("仿真时间 (ns)")
    ax.set_title("半加器 testbench：每 #10 换一组输入，s = a ^ b、c = a & b 随之更新", fontsize=10)
    return save(fig, "3.8", "pld-testbench-wave", output_dir)


def _verilog_module(output_dir: Path | None) -> Path:
    """Verilog 模块端口与电路符号的对应；wire 与 reg 的区别。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.2, 4.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.06)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0, 6.8)
    ax1.axis("off")
    ax1.set_title("module 端口 $\\to$ 电路符号的引脚", fontsize=10.5, pad=6)
    _mono(ax1, 0.15, 6.55, [
        "module and_gate (",
        "    input  wire a,",
        "    input  wire b,",
        "    output wire y",
        ");",
        "    assign y = a & b;",
        "endmodule",
    ], fontsize=8.0)

    # 电路符号
    ax1.add_patch(Rectangle((5.4, 3.3), 2.3, 2.0, facecolor="white", edgecolor=PRIMARY, lw=1.5))
    ax1.text(6.55, 5.55, "and_gate", ha="center", fontsize=8.8, color=PRIMARY)
    ax1.add_patch(
        Polygon([[6.05, 3.95], [6.75, 3.95], [7.05, 4.05], [7.22, 4.25], [7.25, 4.4],
                 [7.22, 4.55], [7.05, 4.75], [6.75, 4.85], [6.05, 4.85]], closed=True,
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2)
    )
    ax1.text(6.5, 4.4, "&", ha="center", va="center", fontsize=11)
    ax1.plot([5.4, 6.05], [4.65, 4.65], color="#000000", lw=1.3)
    ax1.plot([5.4, 6.05], [4.15, 4.15], color="#000000", lw=1.3)
    _arr(ax1, 4.75, 4.65, 5.4, 4.65, lw=1.3)
    _arr(ax1, 4.75, 4.15, 5.4, 4.15, lw=1.3)
    ax1.text(4.5, 4.65, "$a$", ha="center", va="center", fontsize=10)
    ax1.text(4.5, 4.15, "$b$", ha="center", va="center", fontsize=10)
    ax1.plot([7.25, 7.7], [4.4, 4.4], color="#000000", lw=1.3)
    _arr(ax1, 7.7, 4.4, 8.4, 4.4, lw=1.3)
    ax1.text(8.65, 4.4, "$y$", ha="center", va="center", fontsize=10)

    ax1.text(0.3, 2.65, "对应关系：", ha="left", fontsize=8.8, color="#333333")
    ax1.text(0.3, 2.2, "input / output wire  $\\to$  模块边框上的引脚（连线）", ha="left", fontsize=8.4)
    ax1.text(0.3, 1.75, "assign y = a & b;  $\\to$  框里那一个与门", ha="left", fontsize=8.4)
    ax1.text(0.3, 1.3, "reg 变量  $\\to$  能存值的触发器（见右图）", ha="left", fontsize=8.4)
    ax1.text(0.3, 0.55, "端口名和方向都写在括号里，综合后就是这样一个带引脚的黑盒。", ha="left", fontsize=8.2, color=GREY)

    ax2.set_xlim(0, 9.2)
    ax2.set_ylim(0, 6.8)
    ax2.axis("off")
    ax2.set_title("wire 与 reg：一个只是线，一个能存值", fontsize=10.5, pad=6)
    ax2.text(0.25, 6.1, "wire：一根连线", ha="left", fontsize=9.6, color=PRIMARY)
    ax2.text(0.35, 5.1, "$a$", fontsize=10)
    ax2.plot([0.7, 2.0], [5.15, 5.15], color="#333333", lw=1.5)
    _box(ax2, 2.75, 5.15, 1.35, 0.7, "组合逻辑", color=PRIMARY, fill="#EAF2F8", fontsize=8.0)
    ax2.plot([3.45, 4.75], [5.15, 5.15], color="#333333", lw=1.5)
    ax2.text(4.9, 5.1, "$y$", fontsize=10)
    ax2.text(0.3, 4.45, "值随输入立刻变，自己不存值；", ha="left", fontsize=7.9, color="#333333")
    ax2.text(0.3, 4.12, "组合结果、模块之间的连接都用它", ha="left", fontsize=7.9, color="#333333")

    ax2.text(0.25, 3.5, "reg：能存值的寄存器", ha="left", fontsize=9.6, color=ACCENT)
    ax2.text(0.35, 2.5, "$D$", fontsize=10)
    ax2.plot([0.7, 1.7], [2.55, 2.55], color="#333333", lw=1.5)
    ax2.add_patch(Rectangle((1.7, 2.0), 1.5, 1.1, facecolor="#E8F5EE", edgecolor=ACCENT, lw=1.4))
    ax2.text(2.45, 2.72, "FF", ha="center", va="center", fontsize=9.0, color=ACCENT)
    ax2.text(1.95, 2.3, "D", ha="center", va="center", fontsize=7.6)
    ax2.text(2.95, 2.3, "Q", ha="center", va="center", fontsize=7.6)
    ax2.plot([3.2, 4.75], [2.55, 2.55], color="#333333", lw=1.5)
    ax2.text(4.9, 2.5, "$Q$", fontsize=10)
    ax2.plot([2.45, 2.45], [1.5, 2.0], color="#333333", lw=1.2)
    ax2.add_patch(Polygon([[2.45, 2.0], [2.2, 1.76], [2.7, 1.76]], closed=True,
                          facecolor="white", edgecolor="#333333", lw=1.0))
    ax2.text(2.45, 1.28, "clk", ha="center", fontsize=8.2)
    ax2.text(0.3, 0.78, "只在时钟沿（posedge clk）更新；", ha="left", fontsize=7.9, color="#333333")
    ax2.text(0.3, 0.45, "always @(posedge clk) 里赋值的变量要声明成 reg", ha="left", fontsize=7.9, color="#333333")
    ax2.text(0.3, 0.1, "写在 always @(*) 里的 reg 仍综合成组合逻辑", ha="left", fontsize=7.9, color=GREY)
    return save(fig, "3.8", "pld-verilog-module", output_dir)


def _lut3_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：3 输入 LUT 实现 y = ab + c'，真值表写入 8 位 SRAM 后按地址查表。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.4, 4.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.55], wspace=0.05)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    bits = [1, 0, 1, 0, 1, 0, 1, 1]

    ax1.set_xlim(0, 6.6)
    ax1.set_ylim(0, 8.8)
    ax1.axis("off")
    ax1.set_title("真值表：$y = ab + \\bar{c}$", fontsize=10.5, pad=6)
    for j, lab in enumerate(["a", "b", "c"]):
        ax1.text(1.0 + j * 0.95, 8.35, lab, ha="center", fontsize=9.2, color="#333333")
    ax1.text(4.15, 8.35, "y", ha="center", fontsize=9.2, color="#333333")
    ax1.plot([0.45, 4.75], [8.1, 8.1], color="#333333", lw=1.0)
    for i in range(8):
        abc = format(i, "03b")
        yv = bits[i]
        y_top = 7.95 - i * 0.86
        yc = y_top - 0.43
        hl = {5: "#E8F5EE", 6: "#FCE9D6"}.get(i)
        if hl:
            ax1.add_patch(Rectangle((0.45, y_top - 0.86), 4.3, 0.86, facecolor=hl, edgecolor="none", lw=0))
        ax1.plot([0.45, 4.75], [y_top - 0.86, y_top - 0.86], color="#DDDDDD", lw=0.7)
        for j, ch in enumerate(abc):
            ax1.text(1.0 + j * 0.95, yc, ch, ha="center", va="center", fontsize=9.0)
        ax1.text(4.15, yc, str(yv), ha="center", va="center", fontsize=9.0, color=ACCENT if yv else SECONDARY)
        if i == 6:
            ax1.text(4.95, yc, "$\\leftarrow$ 地址 6", ha="left", va="center", fontsize=8.0, color=ORANGE)
        if i == 5:
            ax1.text(4.95, yc, "$\\leftarrow$ 地址 5", ha="left", va="center", fontsize=8.0, color=GREEN)

    ax2.set_xlim(0, 13.5)
    ax2.set_ylim(-0.6, 9.2)
    ax2.axis("off")
    ax2.set_title("8 位 SRAM 存答案，输入当地址查表", fontsize=10.5, pad=6)
    centers_y = [8.05 - i * 0.92 for i in range(8)]
    for i in range(8):
        cy = centers_y[i]
        edge = ORANGE if i == 6 else (GREEN if i == 5 else GREY)
        fill = "#FCE9D6" if i == 6 else ("#E8F5EE" if i == 5 else "white")
        lw = 1.8 if i in (5, 6) else 1.0
        ax2.add_patch(Rectangle((0.6, cy - 0.34), 1.8, 0.68, facecolor=fill, edgecolor=edge, lw=lw))
        ax2.text(1.5, cy, "地址 %d : %d" % (i, bits[i]), ha="center", va="center", fontsize=8.2)
        ax2.plot([2.4, 6.0], [cy, cy], color="#BBBBBB", lw=0.9, zorder=1)
    ax2.plot([2.4, 6.0], [centers_y[6], centers_y[6]], color=ORANGE, lw=2.0, zorder=2)
    ax2.plot([2.4, 6.0], [centers_y[5], centers_y[5]], color=GREEN, lw=2.0, zorder=2)
    ax2.add_patch(
        Polygon([[6.0, 1.0], [6.0, 8.9], [7.4, 7.6], [7.4,2.3]], closed=True,
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4, zorder=3)
    )
    ax2.text(6.62, 4.95, "8 选 1\nMUX", ha="center", va="center", fontsize=8.6, zorder=4,
             bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))
    _arr(ax2, 7.4, 4.95, 8.7, 4.95, lw=1.5)
    ax2.text(8.95, 4.95, "$y$", ha="center", va="center", fontsize=11)
    _box(ax2, 4.3, 0.45, 2.0, 0.62, "输入 a、b、c", color=PRIMARY, fill="#EAF2F8", fontsize=8.4)
    _arr(ax2, 5.35, 0.45, 6.38, 0.45, lw=1.3)
    _arr(ax2, 6.4, 0.45, 6.4, 1.34, lw=1.3)
    ax2.text(6.62, 0.45, "3 位地址（a 最高位，c 最低位）", ha="left", va="center", fontsize=8.0, color="#333333")
    ax2.text(8.5, 8.45, "a=1, b=1, c=0", ha="left", va="center", fontsize=8.6, color=ORANGE)
    ax2.text(8.5, 7.95, "$\\to$ 地址 110 = 6，读出 1", ha="left", va="center", fontsize=8.6, color=ORANGE)
    ax2.text(8.5, 7.15, "a=1, b=0, c=1", ha="left", va="center", fontsize=8.6, color=GREEN)
    ax2.text(8.5, 6.65, "$\\to$ 地址 101 = 5，读出 0", ha="left", va="center", fontsize=8.6, color=GREEN)
    return save(fig, "3.8", "pld-lut3-walkthrough", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.4, 4.5))
    _array_panel(ax1, "PLA：与、或阵列都可编程", True, "灵活但乘积项有限、成本高")
    _array_panel(ax2, "PAL：与阵列可编程，或阵列固定", False, "速度快、便宜，乘积项固定")
    _fpga(ax3)
    fig.tight_layout()
    return [
        save_svg(fig, "3.8", "pld-fpga-structure", output_dir),
        _pla_vs_pal(output_dir),
        _gal_olmc(output_dir),
        _blocking_vs_nonblocking(output_dir),
        _hdl_comb_synth(output_dir),
        _fsm_verilog(output_dir),
        _synth_flow(output_dir),
        _testbench_wave(output_dir),
        _verilog_module(output_dir),
        _lut3_walkthrough(output_dir),
    ]
