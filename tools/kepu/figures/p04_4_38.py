"""4.38 封装技术：引线键合与倒装芯片的封装剖面。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.38"]


def _panel_title(ax, text):
    ax.text(0.5, 1.06, text, transform=ax.transAxes, ha="center", va="bottom", fontsize=11)


def _wire_bond(ax):
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.3)
    ax.axis("off")
    _panel_title(ax, "（a）引线键合 BGA：走“明线”")

    # PCB 与基板
    ax.add_patch(Rectangle((0.3, 0.25), 9.4, 0.65, facecolor="#D9EAD3", edgecolor="#666666"))
    ax.text(0.55, 0.58, "PCB", fontsize=9, va="center")
    ax.add_patch(Rectangle((0.8, 0.9), 8.4, 1.0, facecolor="#E8EEF7", edgecolor="#666666"))
    ax.text(1.0, 1.4, "封装基板", fontsize=9, va="center")

    # 焊球
    for x in (1.7, 3.2, 4.7, 6.2, 7.7, 8.8):
        ax.add_patch(Circle((x, 0.45), 0.26, facecolor="#C9C9C9", edgecolor="#555555"))
    ax.text(9.0, 1.15, "焊球", fontsize=8.5, ha="right")

    # 芯片与塑封
    ax.add_patch(Rectangle((2.7, 1.9), 4.6, 1.35, facecolor="#BFBFBF", edgecolor="#333333"))
    ax.text(5.0, 2.57, "裸芯片 Die", fontsize=9, ha="center", va="center")
    ax.add_patch(
        FancyBboxPatch(
            (0.95, 1.75), 8.1, 2.55,
            boxstyle="round,pad=0.02,rounding_size=0.25",
            facecolor="none", edgecolor=SECONDARY, linewidth=1.3, linestyle="--",
        )
    )
    ax.annotate(
        "塑封料", xy=(8.3, 4.28), xytext=(8.55, 4.72),
        fontsize=9, color=SECONDARY, ha="right",
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9},
    )

    # 键合线
    for x_pad, x_sub in ((2.9, 2.1), (4.2, 3.1), (5.8, 6.9), (7.1, 7.9)):
        xs = [x_pad, (x_pad + x_sub) / 2, x_sub]
        ys = [3.25, 4.1, 1.9]
        ax.plot(xs, ys, color=PRIMARY, linewidth=1.4, solid_capstyle="round")
    ax.annotate(
        "键合线 $L_{wire}\\approx1\\sim2$ nH/mm",
        xy=(2.45, 3.9), xytext=(0.35, 4.62),
        fontsize=8.5, color=PRIMARY,
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 0.9},
    )
    ax.text(5.0, 5.02, "互连路径：焊盘 → 引线 → 基板 → 焊球 → PCB", fontsize=8.5, ha="center", color="#555555")


def _flip_chip(ax):
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.3)
    ax.axis("off")
    _panel_title(ax, "（b）倒装芯片：芯片面朝下“贴插座”")

    ax.add_patch(Rectangle((0.3, 0.25), 9.4, 0.65, facecolor="#D9EAD3", edgecolor="#666666"))
    ax.text(0.55, 0.58, "PCB", fontsize=9, va="center")
    ax.add_patch(Rectangle((0.8, 0.9), 8.4, 1.0, facecolor="#E8EEF7", edgecolor="#666666"))
    ax.text(1.0, 1.4, "封装基板", fontsize=9, va="center")
    for x in (1.7, 3.2, 4.7, 6.2, 7.7, 8.8):
        ax.add_patch(Circle((x, 0.45), 0.26, facecolor="#C9C9C9", edgecolor="#555555"))

    # 芯片（有源面朝下）
    ax.add_patch(Rectangle((2.4, 2.75), 5.2, 1.25, facecolor="#BFBFBF", edgecolor="#333333"))
    ax.text(5.0, 3.38, "裸芯片（有源面朝下）", fontsize=9, ha="center", va="center")

    # 凸点
    for x in (2.9, 3.7, 4.5, 5.3, 6.1, 6.9):
        ax.add_patch(
            Polygon(
                [[x - 0.12, 1.95], [x + 0.12, 1.95], [x + 0.08, 2.7], [x - 0.08, 2.7]],
                closed=True, facecolor="#E69F00", edgecolor="#8A5A00",
            )
        )
    ax.annotate(
        "凸点 Bump",
        xy=(6.9, 2.35), xytext=(7.55, 1.65), fontsize=8.5, color="#8A5A00",
        arrowprops={"arrowstyle": "->", "color": "#8A5A00", "lw": 1.0},
    )

    # 底部填充
    ax.add_patch(
        Rectangle((2.45, 1.95), 5.1, 0.55, facecolor=ACCENT, alpha=0.28, edgecolor="none")
    )
    ax.annotate(
        "底部填充 Underfill",
        xy=(2.55, 2.18), xytext=(0.35, 2.55), fontsize=8.5, color=ACCENT,
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0},
    )

    # 散热盖
    ax.add_patch(
        FancyBboxPatch(
            (2.1, 4.15), 5.8, 0.32,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="#F4CCCC", edgecolor="#990000",
        )
    )
    ax.text(5.0, 4.75, "散热盖 / TIM", fontsize=8.5, ha="center", color="#990000")
    ax.annotate(
        "", xy=(5.0, 4.18), xytext=(5.0, 4.62),
        arrowprops={"arrowstyle": "->", "color": "#990000", "lw": 1.1},
    )
    ax.text(5.0, 5.02, "互连路径短：凸点直接落在基板焊盘上", fontsize=8.5, ha="center", color="#555555")


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6))
    _wire_bond(axes[0])
    _flip_chip(axes[1])
    fig.suptitle("封装剖面：同样是把芯片接出去，走线越短寄生越小", fontsize=12)
    fig.tight_layout()
    return [save_svg(fig, "4.38", "package-cross-section", output_dir)]
