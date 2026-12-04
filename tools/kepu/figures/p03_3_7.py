"""3.7 半导体存储器：存储阵列结构与 DRAM 读时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.7"]


def _array_structure(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("存储阵列：地址拆成行、列，数据从感测放大器取出", fontsize=11, pad=6)

    # 4x4 存储单元
    x0, y0, cw, ch = 3.2, 2.2, 0.95, 0.72
    for r in range(4):
        for c in range(4):
            ax.add_patch(
                plt.Rectangle(
                    (x0 + c * cw, y0 + r * ch),
                    cw * 0.92,
                    ch * 0.82,
                    facecolor="#EAF2F8",
                    edgecolor=PRIMARY,
                    linewidth=0.8,
                )
            )
    ax.text(x0 + 2 * cw, 5.28, "存储阵列", ha="center", va="bottom",
            fontsize=9, color=PRIMARY)

    # 行译码器 / 列译码器 / 感测放大
    ax.add_patch(plt.Rectangle((1.35, 2.2), 1.35, 3.0, facecolor="white",
                               edgecolor=SECONDARY, linewidth=1.5))
    ax.text(2.02, 3.7, "行\n译\n码\n器", ha="center", va="center", fontsize=10,
            color=SECONDARY)

    ax.add_patch(plt.Rectangle((3.2, 0.85), 3.8, 0.75, facecolor="white",
                               edgecolor=SECONDARY, linewidth=1.5))
    ax.text(5.1, 1.22, "列译码器", ha="center", va="center", fontsize=10, color=SECONDARY)

    ax.add_patch(plt.Rectangle((7.55, 2.2), 1.35, 3.0, facecolor="white",
                               edgecolor=ACCENT, linewidth=1.5))
    ax.text(8.22, 3.7, "感测放大\n与数据\n缓冲", ha="center", va="center", fontsize=9.5,
            color=ACCENT)

    def arrow(start, end, color=OKABE_ITO["black"], style="-|>"):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle=style, color=color, linewidth=1.3))

    # 行地址进译码器，列地址进列译码器
    arrow((0.15, 4.9), (1.35, 4.9))
    ax.text(0.1, 5.15, "行地址", fontsize=9, color=OKABE_ITO["grey"])
    arrow((0.15, 1.2), (3.2, 1.2))
    ax.text(0.1, 1.45, "列地址", fontsize=9, color=OKABE_ITO["grey"])
    ax.plot([0.15, 0.15], [1.2, 4.9], color=OKABE_ITO["grey"], linewidth=1.0, linestyle="--")

    # 译码器到阵列
    for yy in (2.9, 3.7, 4.5):
        arrow((2.7, yy), (3.2, yy), SECONDARY, "-")
    for xx in (4.2, 5.15, 6.1):
        arrow((xx, 1.6), (xx, 2.2), SECONDARY, "-")

    # 阵列到感测放大，再到数据总线
    for yy in (3.0, 3.8, 4.6):
        arrow((6.95, yy), (7.55, yy), ACCENT, "-")
    arrow((8.9, 3.7), (9.9, 3.7), ACCENT)
    ax.text(9.6, 3.95, "数据", ha="center", fontsize=9, color=ACCENT)

    ax.text(0.15, 6.55, "2^n 行 × 2^m 列：一次只选中一个单元", fontsize=9,
            color=OKABE_ITO["grey"])


def _read_timing(ax):
    times = [0, 1, 1.8, 2.6, 3.4, 5.2]

    # WL：t=1 拉高，t=5.2 拉低
    ax.plot([0, 1, 1, 5.2, 5.2], [5.0, 5.0, 5.6, 5.6, 5.0], color=SECONDARY, linewidth=1.8)
    # BL / BL'
    bl = [(0, 3.0), (1, 3.0), (1.8, 3.07), (2.6, 3.62), (5.2, 3.62)]
    blb = [(0, 3.0), (1, 3.0), (1.8, 2.93), (2.6, 2.38), (5.2, 2.38)]
    ax.plot(*zip(*bl), color=PRIMARY, linewidth=1.8)
    ax.plot(*zip(*blb), color=OKABE_ITO["sky_blue"], linewidth=1.8, linestyle="--")
    # SAE：t=2.6 使能
    ax.plot([0, 2.6, 2.6, 4.8, 4.8], [1.25, 1.25, 1.65, 1.65, 1.25],
            color=OKABE_ITO["orange"], linewidth=1.6)
    # Dout：t=3.4 后有效
    ax.plot([0, 3.4, 3.4, 5.2], [0.45, 0.45, 0.95, 0.95], color=ACCENT, linewidth=1.8)

    for y, label, color in [
        (5.35, "WL", SECONDARY),
        (3.0, "BL / BL'", PRIMARY),
        (1.45, "SAE", OKABE_ITO["orange"]),
        (0.7, "Dout", ACCENT),
    ]:
        ax.text(-0.15, y, label, ha="right", va="center", fontsize=9.5, color=color)

    ax.text(0.55, 3.22, "预充电 $V_{DD}/2$", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(1.75, 2.05, "电荷共享：$\\Delta V$ 仅几十 mV", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(3.9, 1.95, "感测放大：拉到满摆幅", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(4.45, 0.72, "输出有效", fontsize=8.5, color=ACCENT)

    # 小 ΔV 标注
    ax.annotate("", xy=(2.35, 2.93), xytext=(2.35, 3.07),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], linewidth=0.9))
    ax.text(2.5, 3.0, "$\\Delta V$", fontsize=8.5, va="center")

    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 5.95)
    ax.set_xlabel("时间（相对周期）")
    ax.set_yticks([])
    ax.set_title("DRAM 读时序：预充 → 打开字线 → 电荷共享 → 感测 → 回写", fontsize=11, pad=6)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 4.6), gridspec_kw={"width_ratios": [1.0, 1.05]}
    )
    _array_structure(ax1)
    _read_timing(ax2)
    fig.tight_layout()
    return [save_svg(fig, "3.7", "memory-array-and-timing", output_dir)]
