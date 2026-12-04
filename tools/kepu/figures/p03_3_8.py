"""3.8 可编程逻辑器件：PLA/PAL 与阵列、FPGA 结构。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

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


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.4, 4.5))
    _array_panel(ax1, "PLA：与、或阵列都可编程", True, "灵活但乘积项有限、成本高")
    _array_panel(ax2, "PAL：与阵列可编程，或阵列固定", False, "速度快、便宜，乘积项固定")
    _fpga(ax3)
    fig.tight_layout()
    return [save_svg(fig, "3.8", "pld-fpga-structure", output_dir)]
