"""4.48 MEMS 概述与工艺：体硅湿法腐蚀与表面微加工释放流程。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.48"]


def _bulk_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, axes = plt.subplots(1, 4, figsize=(11.0, 3.0))
    depths = [0.0, 0.85, 1.7, 2.55]
    titles = ["① 开掩模窗口", "② 腐蚀开始", "③ {111} 面拦住", "④ 自停止成 V 槽"]

    for ax, depth, title in zip(axes, depths, titles):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.add_patch(Rectangle((0.5, 1.0), 9.0, 3.6, facecolor="#E6E6E6",
                               edgecolor="#555555", linewidth=1.0))
        ax.text(5, 0.5, "硅衬底 (100)", ha="center", fontsize=8.5, color="#555555")
        ax.text(5, 5.7, title, ha="center", fontsize=9.5, color="#333333")

        # 掩模层，中间留窗口
        ax.add_patch(Rectangle((0.5, 4.6), 2.9, 0.28, facecolor="#F0E442",
                               edgecolor="#B8860B", linewidth=0.9))
        ax.add_patch(Rectangle((6.6, 4.6), 2.9, 0.28, facecolor="#F0E442",
                               edgecolor="#B8860B", linewidth=0.9))

        if depth > 0:
            ax.add_patch(
                plt.Polygon(
                    [(3.4, 4.6), (5.0, 4.6 - depth * 1.35), (6.6, 4.6)],
                    closed=True, facecolor="white", edgecolor=SECONDARY, linewidth=1.4,
                )
            )

        if depth >= 1.7:
            ax.annotate(
                "54.74°", xy=(5.75, 4.05), xytext=(7.0, 3.4),
                fontsize=8, color=SECONDARY,
                arrowprops={"arrowstyle": "-", "color": SECONDARY, "lw": 0.9},
            )
            ax.text(3.05, 3.4, "{111}\n侧壁", fontsize=7.8, color=SECONDARY, ha="center")

    for i in range(3):
        fig.add_artist(
            FancyArrowPatch(
                (axes[i].get_position().x1 + 0.004, 0.5),
                (axes[i + 1].get_position().x0 - 0.004, 0.5),
                transform=fig.transFigure, arrowstyle="-|>", color="#777777",
                linewidth=1.2, mutation_scale=10,
            )
        )

    fig.text(0.5, 0.02, "腐蚀沿 <100> 快速推进，遇到 {111} 面几乎停止；开口越宽，槽越深。",
             ha="center", fontsize=8.5, color="#555555")
    return save_svg(fig, "4.48", "mems-bulk-flow", output_dir)


def _surface_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, axes = plt.subplots(5, 1, figsize=(7.6, 7.4))
    titles = [
        "① 沉积牺牲层（SiO₂）",
        "② 刻出锚点窗口",
        "③ 沉积结构层（多晶硅）",
        "④ 刻出梁的形状",
        "⑤ 腐蚀牺牲层，结构释放",
    ]

    for i, (ax, title) in enumerate(zip(axes, titles)):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 3.0)
        ax.axis("off")
        ax.text(0.15, 2.62, title, fontsize=9.2, color="#333333")
        ax.add_patch(Rectangle((0.5, 0.45), 9.0, 0.75, facecolor="#E6E6E6",
                               edgecolor="#555555", linewidth=0.9))

        if i in (0, 1, 2, 3):
            # 牺牲层：第 2 步在锚点处开孔
            if i == 1:
                ax.add_patch(Rectangle((0.5, 1.2), 1.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.add_patch(Rectangle((2.1, 1.2), 5.8, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.add_patch(Rectangle((8.5, 1.2), 1.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.annotate(
                    "锚点开孔", xy=(1.8, 1.95), xytext=(2.35, 2.35),
                    fontsize=8, color=SECONDARY,
                    arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9},
                )
            else:
                ax.add_patch(Rectangle((0.5, 1.2), 9.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))

        if i >= 2:
            if i == 2:
                ax.add_patch(Rectangle((0.5, 1.95), 9.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
            elif i == 3:
                ax.add_patch(Rectangle((1.5, 1.95), 7.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
                ax.text(5.0, 2.42, "梁 / 膜", ha="center", fontsize=8, color=PRIMARY)
            else:
                ax.add_patch(Rectangle((1.5, 1.95), 7.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
                ax.add_patch(Rectangle((1.5, 1.2), 0.35, 0.75, facecolor="#CCCCCC",
                                       edgecolor="#555555", linewidth=0.8))
                ax.add_patch(Rectangle((8.15, 1.2), 0.35, 0.75, facecolor="#CCCCCC",
                                       edgecolor="#555555", linewidth=0.8))
                ax.text(5.0, 1.55, "悬空间隙", ha="center", fontsize=8, color=ACCENT)
                ax.annotate("锚点", xy=(1.68, 1.58), xytext=(0.55, 1.78),
                            fontsize=7.8, color="#555555",
                            arrowprops={"arrowstyle": "->", "color": "#777777", "lw": 0.8})
                ax.annotate("锚点", xy=(8.32, 1.58), xytext=(8.62, 1.78),
                            fontsize=7.8, color="#555555",
                            arrowprops={"arrowstyle": "->", "color": "#777777", "lw": 0.8})

    for i in range(4):
        fig.add_artist(
            FancyArrowPatch(
                (0.09, axes[i].get_position().y0 - 0.004),
                (0.09, axes[i + 1].get_position().y1 + 0.004),
                transform=fig.transFigure, arrowstyle="-|>", color="#999999",
                linewidth=1.0, mutation_scale=9,
            )
        )

    fig.text(0.5, 0.01, "最后一步把牺牲层全部腐蚀掉，结构层只靠两端锚点支撑，悬空部分才可动。",
             ha="center", fontsize=8.5, color="#555555")
    return save_svg(fig, "4.48", "mems-surface-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_bulk_flow(output_dir), _surface_flow(output_dir)]
