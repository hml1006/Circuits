"""4.37.3 NAND Flash：页编程、页读取、块擦除三种原语的流程对照。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37.3"]


def _box(ax, x, y, w, h, text, facecolor, edgecolor, fontsize=8.6):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=1.2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, color="#222222")


def _arrow(ax, x0, x1, y, color="#444444", style="-|>", dashed=False):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            (x0, y), (x1, y), arrowstyle=style, color=color,
            linewidth=1.2, mutation_scale=9,
            linestyle="--" if dashed else "solid",
        )
    )


def _operations(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(11.0, 6.4))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    rows = [
        {
            "y": 5.15,
            "label": "页编程\n粒度：页\nISPP 循环",
            "color": SECONDARY,
            "fill": "#FFF4E0",
            "boxes": [
                "选中 WL\n$V_{pgm}$",
                "选中 BL=0\n沟道接地",
                "FN 隧穿\n注入电子",
                "校验读\n$V_{th}$ 到档？",
                "未到：升压\n到了：停止",
            ],
        },
        {
            "y": 3.15,
            "label": "页读取\n粒度：页\n不改电荷",
            "color": PRIMARY,
            "fill": "#EAF2F8",
            "boxes": [
                "BL 预充\n约 1 V",
                "未选 WL\n$V_{pass}$",
                "选中 WL\n$V_{ref}$",
                "整串电流\n灵敏放大",
                "锁存该页\n输出数据",
            ],
        },
        {
            "y": 1.15,
            "label": "块擦除\n粒度：块\nFN 抽出",
            "color": ACCENT,
            "fill": "#E8F5EE",
            "boxes": [
                "全 WL=0\np-well 高压",
                "FN 隧穿\n抽出电子",
                "整块 $V_{th}$\n回到擦除态",
                "擦除校验",
                "过擦除\n软编程",
            ],
        },
    ]

    bw, bh = 1.78, 0.92
    xs = [2.0, 3.95, 5.9, 7.85, 9.8]

    for row in rows:
        y = row["y"]
        ax.add_patch(
            plt.Rectangle((0.15, y - 0.18), 1.5, bh + 0.36,
                          facecolor=row["fill"], edgecolor=row["color"],
                          linewidth=1.4)
        )
        ax.text(0.9, y + bh / 2, row["label"], ha="center", va="center",
                fontsize=8.4, color=row["color"], fontweight="bold")
        for x, text in zip(xs, row["boxes"]):
            _box(ax, x, y, bw, bh, text, row["fill"], row["color"])
        for i in range(len(xs) - 1):
            _arrow(ax, xs[i] + bw + 0.02, xs[i + 1] - 0.03, y + bh / 2,
                   color=row["color"])

    # ISPP 与擦除校验的回环
    ax.annotate(
        "", xy=(5.9 + bw / 2, rows[0]["y"] + bh + 0.04),
        xytext=(9.8 + bw / 2, rows[0]["y"] + bh + 0.04),
        arrowprops={"arrowstyle": "-|>", "color": SECONDARY, "lw": 1.1,
                    "connectionstyle": "arc3,rad=-0.28"},
    )
    ax.text(8.8, rows[0]["y"] + bh + 0.62, "未达标：升压再来一轮",
            fontsize=8.2, color=SECONDARY, ha="center")

    ax.text(0.15, 6.75, "NAND 三种原语：写按页、读按页、擦按块",
            fontsize=12, fontweight="bold", color="#333333")
    ax.text(0.15, 6.38,
            "同样一条 NAND 串，三种操作给不同节点加偏置；写和擦靠 FN 隧穿改变电子量，读只检测电流。",
            fontsize=8.8, color=OKABE_ITO["grey"])
    ax.text(6.1, 0.32,
            "关键差异：页编程可以逐格停止，块擦除只能整块一起回到擦除态；读虽然按页，未选 WL 仍要全部导通。",
            fontsize=8.8, color="#555555", ha="center")

    fig.tight_layout()
    return save_svg(fig, "4.37.3", "nand-operation-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_operations(output_dir)]
