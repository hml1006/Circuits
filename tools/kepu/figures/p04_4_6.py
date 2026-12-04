"""4.6 RTL 进阶：三级流水线的时空图（延迟与吞吐的差别）。"""

from pathlib import Path

from common import OKABE_ITO, PRIMARY, SECONDARY, ACCENT, save_svg, setup_matplotlib

CHAPTERS = ["4.6"]


def _pipeline_spacetime(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    cycles = 7
    stages = ["第 1 级\n输入寄存", "第 2 级\n部分和", "第 3 级\n最终和"]
    colors = [PRIMARY, SECONDARY, ACCENT]
    fills = ["#DCEBF7", "#FBE3D6", "#DDF0E8"]

    ax.set_xlim(0, cycles + 1.2)
    ax.set_ylim(0, len(stages) + 1.5)
    ax.axis("off")
    ax.set_title("三级流水线时空图：4 个数据依次流过", fontsize=13, fontweight="bold", pad=10)

    for c in range(cycles):
        ax.text(c + 0.5, len(stages) + 0.95, f"C{c + 1}", ha="center", va="center", fontsize=10)
        if c > 0:
            ax.plot([c, c], [0.25, len(stages) + 0.25], color=OKABE_ITO["grey"],
                    linewidth=0.6, linestyle=":")

    for r, (name, ec, fc) in enumerate(zip(stages, colors, fills)):
        y = len(stages) - 1 - r
        ax.text(-0.15, y + 0.5, name, ha="right", va="center", fontsize=9.5)

    # 每个数据在 3 个连续周期依次经过 3 级
    for item in range(4):
        label = chr(ord("A") + item)
        for s in range(3):
            c = item + s
            y = len(stages) - 1 - s
            ax.add_patch(
                FancyBboxPatch((c + 0.08, y + 0.1), 0.84, 0.8,
                               boxstyle="round,pad=0.02", facecolor=fills[s],
                               edgecolor=colors[s], linewidth=1.2)
            )
            ax.text(c + 0.5, y + 0.5, f"{label}{s + 1}", ha="center", va="center", fontsize=9)

    ax.annotate("", xy=(3.05, 0.02), xytext=(0.08, 0.02),
                arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.2})
    ax.text(1.55, -0.18, "延迟 = 3 个周期（同一数据从进到出）",
            ha="center", va="top", fontsize=9, color=SECONDARY)

    ax.annotate("", xy=(7.0, 3.18), xytext=(3.0, 3.18),
                arrowprops={"arrowstyle": "<->", "color": PRIMARY, "lw": 1.2})
    ax.text(5.0, 3.36, "稳态后每个周期出一个结果",
            ha="center", va="bottom", fontsize=9, color=PRIMARY)

    ax.text(cycles + 0.55, 0.45, "A1/B1… 表示\n数据 A 的第 1/2/3 级",
            fontsize=8.5, color=OKABE_ITO["grey"], ha="left", va="center")

    return save_svg(fig, "4.6", "pipeline-spacetime", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_pipeline_spacetime(output_dir)]
