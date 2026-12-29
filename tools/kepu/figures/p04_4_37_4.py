"""4.37.4 NOR Flash：并联 NOR 与串联 NAND 的单元连接和读取路径对比。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37.4"]


def _cell(ax, x, y, w, h, facecolor, edgecolor, linewidth=1.2):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.01",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=linewidth,
        )
    )


def _parallel_nor(ax):
    ax.set_xlim(0, 7.0)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    bl_x, sl_x = 2.5, 4.3
    ax.plot([bl_x, bl_x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.plot([sl_x, sl_x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.text(bl_x - 0.28, 6.35, "BL", fontsize=10, color="#333333", ha="center")
    ax.text(sl_x + 0.28, 6.35, "SL", fontsize=10, color="#333333", ha="center")

    ys = [1.35, 2.55, 3.75, 4.95]
    for i, y in enumerate(ys):
        selected = i == 2
        face = "#FFF4E0" if selected else "#EAF2F8"
        edge = SECONDARY if selected else PRIMARY
        _cell(ax, bl_x, y, sl_x - bl_x, 0.52, face, edge,
              linewidth=1.8 if selected else 1.2)
        # 栅极引线：从单元上沿向左引出，接 WL
        ax.plot([bl_x, bl_x], [y + 0.52, y + 0.72], color=edge, linewidth=1.2)
        ax.plot([0.55, bl_x], [y + 0.72, y + 0.72], color=edge, linewidth=1.2)
        ax.text(0.28, y + 0.72, f"WL{i}", fontsize=8.8, color=edge,
                ha="right", va="center")

        if selected:
            ax.plot([bl_x, sl_x], [y + 0.26, y + 0.26], color=SECONDARY,
                    linewidth=3.0, linestyle="--", alpha=0.9)
            ax.annotate(
                "选中 WL：\n电流直接经该格",
                xy=(sl_x, y + 0.26), xytext=(4.6, 2.6),
                fontsize=8.4, color=SECONDARY, ha="left",
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
            )

    ax.text(3.4, 0.36, "并联：每个单元独立接入 BL/SL", ha="center",
            fontsize=9.2, color=PRIMARY)
    ax.text(3.4, 0.02, "选中一条 WL 就能直接读该行", ha="center",
            fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(3.4, 6.72, "NOR：并联随机访问", ha="center",
            fontsize=11, fontweight="bold", color="#333333")


def _series_nand(ax):
    ax.set_xlim(0, 7.0)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    x = 3.3
    ax.plot([x, x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.text(x - 0.28, 6.35, "BL", fontsize=10, color="#333333", ha="center")
    ax.text(x - 0.28, 0.72, "SL", fontsize=10, color="#333333", ha="right")

    _cell(ax, x - 0.55, 5.45, 1.1, 0.42, "#F2F2F2", "#777777")
    ax.text(x, 5.66, "SSL", ha="center", va="center", fontsize=8.2)
    _cell(ax, x - 0.55, 0.85, 1.1, 0.42, "#F2F2F2", "#777777")
    ax.text(x, 1.06, "GSL", ha="center", va="center", fontsize=8.2)

    ys = [1.65, 2.65, 3.65, 4.65]
    for i, y in enumerate(ys):
        selected = i == 2
        face = "#FFF4E0" if selected else "#EAF2F8"
        edge = SECONDARY if selected else PRIMARY
        _cell(ax, x - 0.55, y, 1.1, 0.46, face, edge,
              linewidth=1.8 if selected else 1.2)
        ax.plot([x + 0.55, x + 1.25], [y + 0.23, y + 0.23],
                color=edge, linewidth=1.2)
        ax.text(x + 1.35, y + 0.23, f"WL{i}", fontsize=8.8, color=edge,
                ha="left", va="center")

    ax.plot([x, x], [1.27, 4.65], color=SECONDARY, linewidth=3.0,
            linestyle="--", alpha=0.85)
    ax.annotate(
        "读一位也要整串导通",
        xy=(x, 3.88), xytext=(4.8, 6.35),
        fontsize=8.4, color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(5.0, 3.4, "其余 WL 加\n$V_{pass}$ 导通", fontsize=8.2,
            color=PRIMARY, ha="center")

    ax.text(3.3, 0.36, "串联：单元首尾相接，只在一端接 BL", ha="center",
            fontsize=9.2, color=PRIMARY)
    ax.text(3.3, 0.02, "按页读，未选 WL 必须全部打开", ha="center",
            fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(3.3, 6.72, "NAND：串联高密度", ha="center",
            fontsize=11, fontweight="bold", color="#333333")


def _floorplan(output_dir: Path | None) -> Path:
    """NOR 芯片 floorplan：阵列、译码、灵敏放大、高压与 XIP 读出通路。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, ax = plt.subplots(figsize=(12.4, 7.2))
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.4)
    ax.axis("off")

    def box(x, y, w, h, face, edge, lw=1.2, dashed=False, z=2):
        ax.add_patch(
            Rectangle(
                (x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                linestyle="--" if dashed else "-", zorder=z,
            )
        )

    def arrow(p0, p1, color="#444444", style="-|>", dashed=False, lw=1.2):
        ax.add_patch(
            FancyArrowPatch(
                p0, p1, arrowstyle=style, color=color, linewidth=lw,
                mutation_scale=9, linestyle="--" if dashed else "solid",
                zorder=6,
            )
        )

    # 标题与层级说明
    ax.text(0.45, 7.12, "NOR 芯片 floorplan：阵列、译码、灵敏放大与高压",
            fontsize=12.5, fontweight="bold", color="#333333")
    ax.text(0.45, 6.78,
            "层级：Die → Block（含多个 Sector）→ Sector（典型 4–128 KB）→ 字 / 页",
            fontsize=8.8, color=OKABE_ITO["grey"])

    # Die 外框
    box(0.45, 0.6, 9.55, 6.0, "none", "#333333", lw=1.6, z=1)
    ax.text(0.6, 6.47, "Die（单颗 NOR 芯片）", fontsize=8.2,
            color=OKABE_ITO["grey"], ha="left", va="center")

    # 行译码
    box(1.45, 5.95, 6.0, 0.42, "#EAF2F8", PRIMARY)
    ax.text(4.45, 6.16, "行译码 X-decoder（选中整条字线）",
            ha="center", va="center", fontsize=8.2, color=PRIMARY)

    # 阵列与 Block / Sector
    box(1.45, 2.55, 6.0, 3.35, "#F7FAFC", "#666666", lw=1.1)
    blocks = [(1.58, "Block 0"), (4.62, "Block 1")]
    for bx, label in blocks:
        box(bx, 2.62, 2.8, 3.18, "#FDFEFF", PRIMARY, lw=1.3, z=3)
        ax.text(bx + 1.4, 5.64, label, ha="center", va="center",
                fontsize=8.6, fontweight="bold", color=PRIMARY, zorder=7)
        for i in range(5):
            sy = 2.70 + i * 0.56
            box(bx + 0.06, sy, 2.68, 0.52,
                "#F4F8FB" if i % 2 == 0 else "#EAF2F8",
                "#B8C6D1", lw=0.6, z=4)
            # 细竖线示意并联单元列
            tx = bx + 0.20
            while tx < bx + 2.68:
                ax.plot([tx, tx], [sy + 0.06, sy + 0.46],
                        color="#C9D6E0", linewidth=0.45, zorder=5)
                tx += 0.18

    # 选中字线（整行）与选中单元
    y_wl = 4.38 + 0.26
    ax.plot([1.45, 7.45], [y_wl, y_wl], color=SECONDARY, linewidth=1.8,
            linestyle="--", alpha=0.9, zorder=6)
    ax.add_patch(
        Rectangle((2.64, 4.44), 0.18, 0.44, facecolor="#FFF4E0",
                  edgecolor=SECONDARY, linewidth=1.6, zorder=7)
    )
    ax.plot([2.73, 2.73], [4.44, 2.44], color=SECONDARY, linewidth=1.0,
            linestyle=":", zorder=6)
    ax.text(5.55, 4.80, "选中字线（整行）", ha="center", va="center",
            fontsize=7.8, color=SECONDARY,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85,
                  "pad": 1.2}, zorder=8)
    ax.text(2.88, 3.45, "选中列", ha="left", va="center", fontsize=7.4,
            color=SECONDARY,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85,
                  "pad": 1.0}, zorder=8)

    # 列 MUX 与灵敏放大器
    box(1.45, 1.9, 3.0, 0.5, "#EAF2F8", PRIMARY)
    ax.text(2.95, 2.15, "列译码 / 列 MUX", ha="center", va="center",
            fontsize=8.0, color=PRIMARY)
    box(4.55, 1.9, 2.9, 0.5, "#EAF2F8", PRIMARY)
    ax.text(6.0, 2.15, "灵敏放大器 SA", ha="center", va="center",
            fontsize=8.0, color=PRIMARY)
    arrow((3.6, 2.56), (3.6, 2.42), color=PRIMARY, lw=1.1)
    arrow((4.47, 2.15), (4.53, 2.15), color=PRIMARY, lw=1.1)

    # 可选页缓冲
    box(1.45, 0.95, 2.9, 0.45, "#EAF2F8", PRIMARY, dashed=True)
    ax.text(2.9, 1.175, "SRAM 页缓冲（可选）", ha="center", va="center",
            fontsize=7.6, color=PRIMARY)

    # 电荷泵、状态机、I/O
    box(8.15, 4.65, 1.7, 1.55, "#FFF4E0", SECONDARY)
    ax.text(9.0, 5.86, "电荷泵", ha="center", va="center", fontsize=8.6,
            fontweight="bold", color=SECONDARY)
    ax.text(9.0, 5.28, "Vpp ≈ 10–12 V\n（编程 / 擦除）", ha="center",
            va="center", fontsize=7.4, color=SECONDARY)
    box(8.15, 3.1, 1.7, 1.3, "#E8F5EE", ACCENT)
    ax.text(9.0, 3.75, "状态机 /\n命令接口\n读·写·擦·保护", ha="center",
            va="center", fontsize=7.6, color="#1D6B50")
    box(8.15, 1.9, 1.7, 0.9, "#F2F2F2", "#777777")
    ax.text(9.0, 2.35, "I/O 缓冲\n与焊盘", ha="center", va="center",
            fontsize=7.8)

    # 高压与数据通路
    arrow((8.15, 5.45), (7.49, 5.45), color=SECONDARY, lw=1.3)
    ax.text(7.82, 5.58, "Vpp", fontsize=7.2, color=SECONDARY,
            ha="center", va="bottom")
    arrow((7.47, 2.15), (8.13, 2.15), color=PRIMARY, lw=1.2)
    ax.text(7.80, 2.26, "数据", fontsize=7.0, color=PRIMARY,
            ha="center", va="bottom")

    # 地址 / 控制总线：状态机 → 行译码、列 MUX
    ax.plot([8.15, 7.95, 7.95, 7.49], [4.3, 4.3, 6.16, 6.16],
            color="#555555", linewidth=1.0, linestyle="--", zorder=5)
    arrow((7.52, 6.16), (7.47, 6.16), color="#555555", lw=1.0)
    ax.text(7.84, 5.25, "地址 / 命令", rotation=90, fontsize=7.0,
            color="#555555", ha="center", va="center")
    ax.plot([8.15, 7.98, 7.98, 3.0], [3.55, 3.55, 1.7, 1.7],
            color="#555555", linewidth=1.0, linestyle="--", zorder=5)
    arrow((3.0, 1.7), (3.0, 1.88), color="#555555", lw=1.0)
    ax.text(5.6, 1.55, "地址 / 控制", fontsize=7.0, color="#555555",
            ha="center", va="top")

    # XIP 通路小插图
    box(10.3, 2.35, 2.3, 4.0, "#F7FBFF", "#9DB8CC")
    ax.text(11.45, 6.08, "XIP 读出通路", ha="center", va="center",
            fontsize=9.0, fontweight="bold", color=PRIMARY)
    steps = [
        (5.62, "CPU 取指地址"),
        (5.02, "行 / 列译码"),
        (4.42, "灵敏放大判决"),
        (3.82, "输出缓冲"),
        (3.22, "XIP 总线 → CPU"),
    ]
    for cy, text in steps:
        box(10.45, cy - 0.21, 2.0, 0.42, "#EAF2F8", PRIMARY, lw=1.0, z=4)
        ax.text(11.45, cy, text, ha="center", va="center", fontsize=7.2,
                zorder=6)
    for (y0, _), (y1, _) in zip(steps, steps[1:]):
        arrow((11.45, y0 - 0.23), (11.45, y1 + 0.23), color=PRIMARY, lw=1.0)
    ax.text(11.45, 2.66, "SRAM 缓存 / 预取\n可隐藏后续读延迟", ha="center",
            va="center", fontsize=6.8, color=OKABE_ITO["grey"])
    arrow((9.9, 2.35), (10.27, 3.3), color="#777777", dashed=True, lw=1.0)

    ax.text(0.45, 0.22,
            "floorplan 仅示意相对位置：行译码在一侧，列 MUX 与灵敏放大器在另一侧；"
            "电荷泵为编程/擦除提供高压，SRAM 页缓冲为可选模块。",
            fontsize=7.6, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "4.37.4", "nor-chip-floorplan", output_dir)


def _compare(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10.6, 5.8))
    _parallel_nor(ax_l)
    _series_nand(ax_r)
    fig.suptitle("同样的存储单元，连接方式决定访问方式", fontsize=12.5,
                 fontweight="bold", color="#333333", y=0.99)
    fig.tight_layout()
    return save_svg(fig, "4.37.4", "nor-vs-nand-access", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.37.4）：补齐清单与缺口小节
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, heatmap, panel_grid, point, save, timing


def _rbox(ax, x, y, w, h, text="", face="#EAF2F8", edge=PRIMARY, fontsize=8.6,
          lw=1.2, bold=False, color="#222222", dashed=False, z=2):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=face, edgecolor=edge, linewidth=lw,
            linestyle="--" if dashed else "-", zorder=z,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, color=color,
                fontweight="bold" if bold else "normal", zorder=z + 1)


def _arr(ax, p0, p1, color="#444444", lw=1.2, style="-|>", dashed=False,
         rad=0.0, z=5):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, color=color, linewidth=lw,
            mutation_scale=10, linestyle="--" if dashed else "solid",
            connectionstyle=f"arc3,rad={rad}", zorder=z,
        )
    )


def _cell_structure(output_dir: Path | None) -> Path:
    """NOR 单元剖面与 NAND 串对比，以及四种 NOR 单元结构（清单 1.2 条目）。"""
    from matplotlib.patches import Rectangle

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.6, 7.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 0.95], hspace=0.26, wspace=0.12)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # (a) NOR 单元剖面
    ax1.set_xlim(0, 7.0)
    ax1.set_ylim(0, 4.4)
    ax1.axis("off")
    ax1.text(3.5, 4.2, "NOR 单元剖面：每格独占 BL 接触", ha="center",
             fontsize=10.5, fontweight="bold", color="#333333")
    ax1.add_patch(Rectangle((0.4, 0.55), 6.2, 1.15, facecolor="#F2F2F2",
                            edgecolor="#777777", lw=1.0))
    ax1.text(3.5, 0.85, "P 衬底", ha="center", va="center", fontsize=8.5, color="#555555")
    ax1.add_patch(Rectangle((0.85, 1.45), 1.1, 0.28, facecolor="#D6EAF8",
                            edgecolor=PRIMARY, lw=1.0))
    ax1.add_patch(Rectangle((3.95, 1.45), 1.1, 0.28, facecolor="#D6EAF8",
                            edgecolor=PRIMARY, lw=1.0))
    ax1.text(1.4, 1.59, "n+ 源", ha="center", va="center", fontsize=7.4)
    ax1.text(4.5, 1.59, "n+ 漏", ha="center", va="center", fontsize=7.4)
    ax1.add_patch(Rectangle((1.95, 1.52), 2.0, 0.2, facecolor="#EAF4FB",
                            edgecolor="#9DB8CC", lw=0.7))
    ax1.text(2.95, 1.62, "沟道", ha="center", va="center", fontsize=7.2, color="#33556B")
    ax1.add_patch(Rectangle((1.95, 1.74), 2.0, 0.14, facecolor="#E3E8ED",
                            edgecolor="#777777", lw=0.6))
    ax1.add_patch(Rectangle((2.0, 1.88), 1.9, 0.4, facecolor="#FFF4E0",
                            edgecolor=SECONDARY, lw=1.1))
    ax1.text(2.95, 2.08, "浮栅 FG", ha="center", va="center", fontsize=8.0, color="#8A4B00")
    ax1.add_patch(Rectangle((1.95, 2.28), 2.0, 0.12, facecolor="#E3E8ED",
                            edgecolor="#777777", lw=0.6))
    ax1.add_patch(Rectangle((1.9, 2.4), 2.1, 0.4, facecolor="#EAF2F8",
                            edgecolor=PRIMARY, lw=1.1))
    ax1.text(2.95, 2.6, "控制栅 CG（WL）", ha="center", va="center",
             fontsize=7.8, color=PRIMARY)
    ax1.add_patch(Rectangle((4.3, 1.73), 0.28, 0.85, facecolor="#C9C9C9",
                            edgecolor="#666666", lw=0.8))
    ax1.plot([4.44, 4.44], [2.58, 3.35], color="#333333", lw=1.4)
    ax1.plot([4.44, 5.55], [3.35, 3.35], color="#333333", lw=1.4)
    ax1.text(5.62, 3.35, "BL", ha="left", va="center", fontsize=9.5, color="#333333")
    ax1.add_patch(Rectangle((1.05, 1.73), 0.28, 0.85, facecolor="#C9C9C9",
                            edgecolor="#666666", lw=0.8))
    ax1.plot([1.19, 1.19], [2.58, 2.85], color="#333333", lw=1.4)
    ax1.plot([1.19, 0.55], [2.85, 2.85], color="#333333", lw=1.4)
    ax1.text(0.5, 2.85, "SL", ha="right", va="center", fontsize=9.5, color="#333333")
    ax1.plot([2.95, 2.95], [2.8, 3.08], color=PRIMARY, lw=1.4)
    ax1.plot([2.95, 0.55], [3.08, 3.08], color=PRIMARY, lw=1.4)
    ax1.text(0.5, 3.08, "WL", ha="right", va="center", fontsize=9.5, color=PRIMARY)
    ax1.annotate("每个单元独占一个 BL 接触", xy=(4.44, 2.2), xytext=(5.1, 2.3),
                 fontsize=8.0, color=SECONDARY,
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax1.text(3.5, 0.34, "接触 + 单元间距 -> 单元面积大，密度低于 NAND", ha="center",
             fontsize=8.2, color="#555555")
    ax1.text(3.5, 0.1, "叠层自下而上：沟道 - 隧穿氧化层 - 浮栅 - 阻挡氧化层 - 控制栅",
             ha="center", fontsize=7.4, color="#777777")

    # (b) NAND 串剖面
    ax2.set_xlim(0, 7.0)
    ax2.set_ylim(0, 4.4)
    ax2.axis("off")
    ax2.text(3.5, 4.2, "NAND 串剖面：整串只在两端接触", ha="center",
             fontsize=10.5, fontweight="bold", color="#333333")
    ax2.add_patch(Rectangle((0.4, 0.55), 6.2, 1.15, facecolor="#F2F2F2",
                            edgecolor="#777777", lw=1.0))
    ax2.text(3.5, 0.85, "P 衬底", ha="center", va="center", fontsize=8.5, color="#555555")
    ax2.add_patch(Rectangle((0.95, 1.45), 5.0, 0.26, facecolor="#D6EAF8",
                            edgecolor=PRIMARY, lw=1.0))
    ax2.text(3.45, 1.58, "共享扩散区（中间不引出接触）", ha="center", va="center",
             fontsize=7.3)
    for i, cx in enumerate([1.75, 2.85, 3.95, 5.05]):
        ax2.add_patch(Rectangle((cx - 0.3, 1.71), 0.6, 0.12, facecolor="#E3E8ED",
                                edgecolor="#777777", lw=0.6))
        ax2.add_patch(Rectangle((cx - 0.28, 1.83), 0.56, 0.34, facecolor="#FFF4E0",
                                edgecolor=SECONDARY, lw=1.0))
        ax2.add_patch(Rectangle((cx - 0.3, 2.17), 0.6, 0.1, facecolor="#E3E8ED",
                                edgecolor="#777777", lw=0.6))
        ax2.add_patch(Rectangle((cx - 0.32, 2.27), 0.64, 0.36, facecolor="#EAF2F8",
                                edgecolor=PRIMARY, lw=1.0))
        ax2.text(cx, 2.83, f"WL{i}", ha="center", va="center", fontsize=7.4, color=PRIMARY)
    ax2.add_patch(Rectangle((0.85, 1.71), 0.24, 0.8, facecolor="#C9C9C9",
                            edgecolor="#666666", lw=0.8))
    ax2.add_patch(Rectangle((5.81, 1.71), 0.24, 0.8, facecolor="#C9C9C9",
                            edgecolor="#666666", lw=0.8))
    ax2.plot([0.97, 0.97], [2.51, 2.85], color="#333333", lw=1.4)
    ax2.plot([0.97, 0.55], [2.85, 2.85], color="#333333", lw=1.4)
    ax2.text(0.5, 2.85, "SL", ha="right", va="center", fontsize=9.5, color="#333333")
    ax2.plot([5.93, 5.93], [2.51, 3.15], color="#333333", lw=1.4)
    ax2.plot([5.93, 6.5], [3.15, 3.15], color="#333333", lw=1.4)
    ax2.text(6.55, 3.15, "BL", ha="left", va="center", fontsize=9.5, color="#333333")
    ax2.annotate("只在串两端引出接触", xy=(1.0, 2.55), xytext=(1.55, 3.5),
                 fontsize=8.0, color=ACCENT,
                 arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax2.text(3.5, 0.34, "接触少 -> 单元面积小、密度高", ha="center",
             fontsize=8.2, color="#555555")
    ax2.text(3.5, 0.1, "自下而上：共享扩散区 - 隧穿氧化层 - 浮栅 - 阻挡氧化层 - 控制栅",
             ha="center", fontsize=7.4, color="#777777")

    # (c) 四种常见结构
    ax3.set_xlim(0, 12.4)
    ax3.set_ylim(0, 3.3)
    ax3.axis("off")
    ax3.text(0.15, 3.05, "四种常见 NOR 单元结构", fontsize=10.5,
             fontweight="bold", color="#333333")
    cards = [
        ("标准浮栅 NOR", "工艺成熟；\n编程效率与读电流较好"),
        ("虚拟地（Virtual Ground）", "减少位线接触、提高密度；\n编解码与干扰更复杂"),
        ("分栅（Split-Gate）", "控制栅与存储栅分离；\n抗过擦除、编程效率高"),
        ("SONOS / 电荷俘获", "氮化硅存储层；\n适合嵌入式与低电压工艺"),
    ]
    for i, (name, desc) in enumerate(cards):
        x0 = 0.15 + i * 3.05
        y0 = 0.2
        w, h = 2.85, 2.55
        ax3.add_patch(
            Rectangle((x0, y0), w, h, facecolor="#FDFEFF", edgecolor="#B8C6D1", lw=1.1)
        )
        ax3.text(x0 + w / 2, y0 + 2.28, name, ha="center", va="center",
                 fontsize=8.8, fontweight="bold", color=PRIMARY)
        ax3.text(x0 + w / 2, y0 + 0.52, desc, ha="center", va="center",
                 fontsize=7.5, color="#333333")
        # 小剖面：衬底
        ax3.add_patch(Rectangle((x0 + 0.35, y0 + 1.12), 2.15, 0.2,
                                facecolor="#F2F2F2", edgecolor="#777777", lw=0.7))
        if i == 0:
            ax3.add_patch(Rectangle((x0 + 0.82, y0 + 1.32), 1.2, 0.06,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 0.86, y0 + 1.38), 1.12, 0.19,
                                    facecolor="#FFF4E0", edgecolor=SECONDARY, lw=0.8))
            ax3.add_patch(Rectangle((x0 + 0.82, y0 + 1.57), 1.2, 0.05,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 0.78, y0 + 1.62), 1.28, 0.2,
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.8))
            ax3.text(x0 + 1.42, y0 + 1.72, "CG", ha="center", va="center", fontsize=6.3)
            ax3.text(x0 + 1.42, y0 + 1.47, "FG", ha="center", va="center", fontsize=6.3)
        elif i == 1:
            for cx in (x0 + 0.95, x0 + 1.9):
                ax3.add_patch(Rectangle((cx - 0.28, y0 + 1.32), 0.56, 0.05,
                                        facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
                ax3.add_patch(Rectangle((cx - 0.26, y0 + 1.37), 0.52, 0.18,
                                        facecolor="#FFF4E0", edgecolor=SECONDARY, lw=0.8))
                ax3.add_patch(Rectangle((cx - 0.28, y0 + 1.55), 0.56, 0.05,
                                        facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
                ax3.add_patch(Rectangle((cx - 0.3, y0 + 1.6), 0.6, 0.2,
                                        facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.8))
            ax3.add_patch(Rectangle((x0 + 1.23, y0 + 1.32), 0.39, 0.14,
                                    facecolor="#D6EAF8", edgecolor=PRIMARY, lw=0.6))
            ax3.add_patch(Rectangle((x0 + 0.45, y0 + 1.32), 0.2, 0.3,
                                    facecolor="#C9C9C9", edgecolor="#666666", lw=0.6))
            ax3.add_patch(Rectangle((x0 + 2.2, y0 + 1.32), 0.2, 0.3,
                                    facecolor="#C9C9C9", edgecolor="#666666", lw=0.6))
            ax3.text(x0 + 1.42, y0 + 1.25, "共享扩散", ha="center", fontsize=6.2, color="#33556B")
        elif i == 2:
            ax3.add_patch(Rectangle((x0 + 0.62, y0 + 1.32), 0.95, 0.05,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 0.66, y0 + 1.37), 0.87, 0.18,
                                    facecolor="#FFF4E0", edgecolor=SECONDARY, lw=0.8))
            ax3.add_patch(Rectangle((x0 + 1.42, y0 + 1.55), 0.05, 0.12,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 1.2, y0 + 1.65), 0.95, 0.2,
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.8))
            ax3.text(x0 + 1.1, y0 + 1.47, "FG", ha="center", va="center", fontsize=6.3)
            ax3.text(x0 + 1.68, y0 + 1.75, "CG", ha="center", va="center", fontsize=6.3)
            ax3.text(x0 + 0.9, y0 + 1.25, "存储栅", ha="center", fontsize=6.0, color="#8A4B00")
        else:
            ax3.add_patch(Rectangle((x0 + 0.82, y0 + 1.32), 1.2, 0.05,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 0.86, y0 + 1.37), 1.12, 0.17,
                                    facecolor="#F3D9E8", edgecolor=PURPLE, lw=0.8))
            ax3.text(x0 + 1.42, y0 + 1.45, "SiN", ha="center", va="center", fontsize=6.0)
            ax3.add_patch(Rectangle((x0 + 0.82, y0 + 1.54), 1.2, 0.05,
                                    facecolor="#E3E8ED", edgecolor="#777777", lw=0.5))
            ax3.add_patch(Rectangle((x0 + 0.78, y0 + 1.59), 1.28, 0.2,
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.8))
            ax3.text(x0 + 1.42, y0 + 1.69, "CG", ha="center", va="center", fontsize=6.3)

    fig.tight_layout()
    return save(fig, "4.37.4", "nor-cell-structure", output_dir)


def _che_band(output_dir: Path | None) -> Path:
    """CHE 编程能带图与 FN 隧穿路径对比（清单 2.1 条目）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=3.9)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0.2, 6.2)
        ax.axis("off")

    # (a) CHE
    ax1.set_title("CHE 编程：漏端强电场加速，电子越过势垒注入", fontsize=9.8)
    x_ch = np.linspace(0.4, 3.1, 200)
    ec_ch = np.where(x_ch < 1.7, 2.0, 2.0 - 0.6 * (x_ch - 1.7) / 1.4)
    ax1.plot(x_ch, ec_ch, color=PRIMARY, lw=2.0)
    ax1.plot(x_ch, ec_ch - 0.9, color=PRIMARY, lw=1.2, ls="--")
    ax1.text(1.05, 3.05, "沟道导带", fontsize=8.0, color=PRIMARY)
    ax1.fill([3.1, 3.1, 4.7, 4.7], [0.3, 4.8, 4.8, 0.3], color="#E3E8ED", alpha=0.55, lw=0)
    ax1.plot([3.1, 3.1, 4.7, 4.7], [2.0, 4.8, 4.8, 2.6], color="#666666", lw=1.6)
    ax1.text(3.9, 5.05, "氧化层势垒", ha="center", fontsize=8.0, color="#555555")
    ax1.fill([4.7, 4.7, 7.3, 7.3], [0.3, 2.6, 2.6, 0.3], color="#FFF4E0", alpha=0.55, lw=0)
    ax1.plot([4.7, 7.3], [2.6, 2.6], color=SECONDARY, lw=2.0)
    ax1.plot([4.7, 7.3], [1.5, 1.5], color=SECONDARY, lw=1.2, ls="--")
    ax1.text(6.0, 3.05, "浮栅 / 电荷俘获层", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(6.0, 2.22, "注满电子后 $V_{th}$ 升高", ha="center", fontsize=7.5, color="#8A4B00")
    ax1.fill([7.3, 7.3, 8.6, 8.6], [0.3, 4.9, 4.9, 0.3], color="#E3E8ED", alpha=0.55, lw=0)
    ax1.plot([7.3, 7.3, 8.6, 8.6], [2.6, 4.9, 4.9, 2.1], color="#666666", lw=1.6)
    ax1.text(7.95, 5.18, "阻挡氧化层", ha="center", fontsize=7.6, color="#555555")
    ax1.plot([8.6, 9.8], [2.1, 2.1], color=PRIMARY, lw=2.0)
    ax1.text(9.25, 2.62, "控制栅\n$V_{pp}$ 10-12 V", ha="center", fontsize=7.6, color=PRIMARY)
    ax1.plot([2.2], [2.08], "o", color="#333333", ms=5)
    ax1.annotate("", xy=(5.6, 2.72), xytext=(2.6, 2.25),
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.8,
                             "connectionstyle": "arc3,rad=-0.32"})
    ax1.text(3.85, 3.85, "热电子越过势垒注入", fontsize=8.0, color=SECONDARY,
             bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.78, "pad": 1.2})
    ax1.annotate("", xy=(2.95, 1.72), xytext=(1.6, 2.28),
                 arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.3})
    ax1.text(0.55, 1.28, "源 0 V", fontsize=7.8, color="#555555")
    ax1.text(2.8, 1.02, "漏 5-7 V", fontsize=7.8, color="#555555")
    ax1.text(0.45, 0.3, "沟道电流大（约 mA 级）-> 只能按字 / 字节写", fontsize=8.0, color="#333333")

    # (b) FN 隧穿
    ax2.set_title("FN 隧穿：强电场把氧化层能带拉成三角", fontsize=9.8)
    ax2.fill([0.4, 3.0, 3.0, 0.4], [0.3, 0.3, 2.4, 2.4], color="#FFF4E0", alpha=0.55, lw=0)
    ax2.plot([0.4, 3.0], [2.4, 2.4], color=SECONDARY, lw=2.0)
    ax2.plot([0.4, 3.0], [1.3, 1.3], color=SECONDARY, lw=1.2, ls="--")
    ax2.text(1.7, 2.85, "浮栅 / 存储层", ha="center", fontsize=8.2, color=SECONDARY)
    ax2.text(1.7, 1.78, "控制栅 0 V 或负压", ha="center", fontsize=7.6, color="#555555")
    ax2.fill([3.0, 3.0, 4.4, 4.4], [0.3, 4.7, 2.5, 0.3], color="#E3E8ED", alpha=0.55, lw=0)
    ax2.plot([3.0, 3.0, 4.4], [2.4, 4.7, 2.5], color="#666666", lw=1.6)
    ax2.text(3.7, 4.98, "氧化层", ha="center", fontsize=8.0, color="#555555")
    ax2.fill([4.4, 8.6, 8.6, 4.4], [0.3, 0.3, 2.5, 2.5], color="#EAF2F8", alpha=0.5, lw=0)
    ax2.plot([4.4, 8.6], [2.5, 2.5], color=PRIMARY, lw=2.0)
    ax2.plot([4.4, 8.6], [1.4, 1.4], color=PRIMARY, lw=1.2, ls="--")
    ax2.text(6.5, 2.95, "沟道 / 源极", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.text(6.5, 1.78, "源极 / 沟道加 $V_{ers}$ 10-12 V", ha="center", fontsize=7.6, color="#555555")
    ax2.plot([2.4], [2.45], "o", color="#333333", ms=5)
    ax2.annotate("", xy=(4.7, 2.45), xytext=(2.6, 2.45),
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.8})
    ax2.text(2.55, 3.45, "电子直接穿过薄势垒", fontsize=8.0, color=SECONDARY)
    ax2.text(0.45, 0.42, "电流小、可整块并行：NAND 编程 / NOR 擦除", fontsize=8.0, color="#333333")
    return save(fig, "4.37.4", "nor-che-band", output_dir)


def _program_verify(output_dir: Path | None) -> Path:
    """编程脉冲次数与 Vth 上升：目标窗口与过编程（清单 2.2 条目）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    n = np.arange(0, 11)
    vth = np.array([1.5, 2.8, 3.9, 4.8, 5.5, 6.05, 6.45, 6.75, 7.0, 7.2, 7.35])
    ax.axhspan(5.5, 6.5, color="#E8F5EE", zorder=0)
    ax.axhspan(6.5, 8.7, color="#FBEAE7", zorder=0)
    ax.axhline(1.5, color=GREY, ls=":", lw=1.0)
    ax.text(0.15, 1.64, "擦除态 $V_{th}$ 约 1.5 V", fontsize=8.2, color="#555555")
    ax.text(0.15, 5.7, "目标编程窗口 5.5-6.5 V", fontsize=8.2, color="#1D6B50")
    ax.text(0.15, 8.15, "过编程区：$V_{th}$ 过高，读窗口缩小", fontsize=8.2, color=SECONDARY)
    ax.step(n[:7], vth[:7], where="post", color=PRIMARY, lw=1.8,
            label="每次脉冲后读回 $V_{th}$")
    ax.step(n[6:], vth[6:], where="post", color=SECONDARY, lw=1.6, ls="--",
            label="继续加脉冲 -> 过编程")
    ax.plot(n[:7], vth[:7], "o", color=PRIMARY, ms=4)
    ax.plot(n[7:], vth[7:], "o", color=SECONDARY, ms=4)
    point(ax, 6, 6.45, "校验通过：停止加脉冲", dx=-115, dy=34, color="#1D6B50")
    point(ax, 9, 7.2, "未停：越界过编程", dx=-100, dy=-32, color=SECONDARY)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(1.0, 8.8)
    ax.set_xticks(range(0, 11))
    ax.set_xlabel("编程脉冲次数（每次脉冲后读回校验）")
    ax.set_ylabel("阈值电压 $V_{th}$ (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.0)
    ax.set_title("编程校验：进入目标窗口就停，继续加脉冲会过编程", fontsize=10.0)
    return save(fig, "4.37.4", "nor-program-verify", output_dir)


def _byte_program_walk(output_dir: Path | None) -> Path:
    """走一遍：按字节编程一个 NOR 单元（流程 + 偏置）。"""
    from matplotlib.patches import Rectangle

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.8, 5.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[0.85, 1.15], hspace=0.16)
    ax_top = fig.add_subplot(gs[0, 0])
    ax_bot = fig.add_subplot(gs[1, 0])

    ax_top.set_xlim(0, 12)
    ax_top.set_ylim(0, 2.6)
    ax_top.axis("off")
    ax_top.text(0.15, 2.38, "走一遍：把地址 0x1234 的字节写成 0xA5（扇区已擦除）",
                fontsize=10.5, fontweight="bold", color="#333333")
    steps = [
        ("1 写使能", "状态机进入可编程状态", "#EAF2F8", PRIMARY),
        ("2 选格", "送编程命令 / 地址 / 数据\n行译码选 WL，列译码选 BL", "#EAF2F8", PRIMARY),
        ("3 注入", "WL=$V_{pp}$ 10-12 V\nBL=5-7 V，SL=0 V", "#FFF4E0", SECONDARY),
        ("4 校验", "读回该字节\n未到目标再加脉冲", "#EAF2F8", PRIMARY),
        ("5 完成", "字节 = 0xA5\n同扇区其他字节不变", "#E8F5EE", ACCENT),
    ]
    bw, bh, gap, x0 = 2.0, 1.05, 0.38, 0.2
    centers = []
    for i, (title, desc, face, edge) in enumerate(steps):
        x = x0 + i * (bw + gap)
        ax_top.add_patch(
            Rectangle((x, 0.62), bw, bh, facecolor=face, edgecolor=edge, lw=1.3)
        )
        ax_top.text(x + bw / 2, 1.43, title, ha="center", va="center",
                    fontsize=9.0, fontweight="bold", color=edge)
        ax_top.text(x + bw / 2, 0.98, desc, ha="center", va="center",
                    fontsize=7.3, color="#333333")
        centers.append(x + bw / 2)
        if i < len(steps) - 1:
            _arr(ax_top, (x + bw + 0.02, 1.145), (x + bw + gap - 0.02, 1.145),
                 color="#555555")
    ax_top.annotate("", xy=(centers[2], 0.56), xytext=(centers[3], 0.56),
                    arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.2,
                                "connectionstyle": "arc3,rad=0.45"})
    ax_top.text((centers[2] + centers[3]) / 2, 0.14, "未达目标：再加脉冲",
                ha="center", fontsize=7.8, color=ORANGE)

    ax_bot.set_xlim(0, 12)
    ax_bot.set_ylim(0, 4.3)
    ax_bot.axis("off")
    ax_bot.add_patch(Rectangle((0.8, 0.75), 4.8, 1.05, facecolor="#F2F2F2",
                               edgecolor="#777777", lw=1.0))
    ax_bot.text(3.2, 0.55, "P 衬底 / 体 = 0 V", ha="center", fontsize=7.8, color="#555555")
    ax_bot.add_patch(Rectangle((1.15, 1.55), 1.0, 0.24, facecolor="#D6EAF8",
                               edgecolor=PRIMARY, lw=1.0))
    ax_bot.add_patch(Rectangle((4.05, 1.55), 1.0, 0.24, facecolor="#D6EAF8",
                               edgecolor=PRIMARY, lw=1.0))
    ax_bot.text(1.65, 1.67, "源", ha="center", va="center", fontsize=7.4)
    ax_bot.text(4.55, 1.67, "漏", ha="center", va="center", fontsize=7.4)
    ax_bot.add_patch(Rectangle((2.2, 1.79), 1.8, 0.12, facecolor="#E3E8ED",
                               edgecolor="#777777", lw=0.6))
    ax_bot.add_patch(Rectangle((2.25, 1.91), 1.7, 0.36, facecolor="#FFF4E0",
                               edgecolor=SECONDARY, lw=1.1))
    ax_bot.text(3.1, 2.09, "浮栅", ha="center", va="center", fontsize=7.8, color="#8A4B00")
    ax_bot.add_patch(Rectangle((2.2, 2.27), 1.8, 0.11, facecolor="#E3E8ED",
                               edgecolor="#777777", lw=0.6))
    ax_bot.add_patch(Rectangle((2.15, 2.38), 1.9, 0.38, facecolor="#EAF2F8",
                               edgecolor=PRIMARY, lw=1.1))
    ax_bot.text(3.1, 2.57, "控制栅（选中 WL）", ha="center", va="center",
                fontsize=7.6, color=PRIMARY)
    ax_bot.plot([3.1, 3.1], [2.76, 3.2], color=PRIMARY, lw=1.4)
    ax_bot.text(3.1, 3.42, "WL = $V_{pp}$（约 10-12 V）", ha="center",
                fontsize=8.4, color=PRIMARY)
    ax_bot.plot([4.55, 4.55], [1.79, 3.05], color=SECONDARY, lw=1.4)
    ax_bot.plot([4.55, 5.75], [3.05, 3.05], color=SECONDARY, lw=1.4)
    ax_bot.text(5.82, 3.05, "BL = 5-7 V", ha="left", va="center",
                fontsize=8.4, color=SECONDARY)
    ax_bot.plot([1.65, 1.65], [1.55, 2.9], color="#333333", lw=1.4)
    ax_bot.plot([1.65, 0.55], [2.9, 2.9], color="#333333", lw=1.4)
    ax_bot.text(0.5, 2.9, "SL = 0 V", ha="right", va="center",
                fontsize=8.4, color="#333333")
    ax_bot.annotate("热电子从漏端附近注入浮栅", xy=(3.95, 2.12), xytext=(4.75, 2.38),
                    fontsize=7.6, color=SECONDARY,
                    arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax_bot.text(0.25, 0.12, "偏置：控制栅 $V_{pp}$、漏极 5-7 V、源极 0 V；编程粒度：字 / 字节",
                fontsize=8.0, color="#555555")

    _rbox(ax_bot, 6.5, 0.55, 5.25, 3.1, "", face="#F7FBFF", edge="#9DB8CC", lw=1.2)
    ax_bot.text(6.75, 3.42, "检查点", fontsize=9.2, fontweight="bold", color=PRIMARY)
    lines = [
        "- 编程前必须已擦除：NOR 不能把 0 直接改回 1",
        "- 同扇区其他字节保持原值，只改目标字节",
        "- 脉冲过大会过编程：$V_{th}$ 过高，读窗口缩小",
        "- 擦除过深会过擦除：耗尽态导致位线漏电，需软编程",
        "- 校验读回是闭环：没到目标就继续加脉冲",
    ]
    for i, line in enumerate(lines):
        ax_bot.text(6.75, 3.02 - i * 0.5, line, fontsize=8.1, color="#333333")

    fig.tight_layout()
    return save(fig, "4.37.4", "nor-byte-program-walk", output_dir)


def _erase_vth_dist(output_dir: Path | None) -> Path:
    """擦除后 Vth 分布：过擦除尾部与软编程恢复（清单 3 条目）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.7)
    x = np.linspace(-2.5, 8.5, 800)

    def gauss(mu, sig, amp=1.0):
        return amp * np.exp(-0.5 * ((x - mu) / sig) ** 2)

    prog = gauss(6.2, 0.45)
    for ax, title in ((ax1, "(a) 擦除后：部分单元过擦除"),
                      (ax2, "(b) 软编程后：尾部拉回目标区间")):
        ax.axvline(4.8, color=GREY, ls="--", lw=1.0)
        ax.axvline(0.0, color="#555555", ls=":", lw=0.8)
        ax.text(4.9, 0.1, "$V_{read}$ 4.8 V", fontsize=7.9, color="#555555")
        ax.text(0.08, 1.13, "$V_{th}=0$", fontsize=7.6, color="#555555")
        ax.set_xlim(-2.5, 8.5)
        ax.set_ylim(0, 1.25)
        ax.set_xlabel("阈值电压 $V_{th}$ (V)")
        ax.set_ylabel("相对单元数")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=9.8)

    er_a = gauss(0.9, 0.45) + gauss(-0.8, 0.32, 0.42)
    ax1.plot(x, er_a, color=PRIMARY, lw=1.9, label="擦除态分布")
    ax1.plot(x, prog, color=SECONDARY, lw=1.9, label="编程态分布")
    ax1.fill_between(x, 0, er_a, where=(x < 0), color=SECONDARY, alpha=0.35, lw=0)
    ax1.text(-2.35, 0.72, "过擦除：$V_{th}<0$\n耗尽态 -> 位线漏电",
             fontsize=7.9, color=SECONDARY)
    ax1.annotate("", xy=(2.2, 0.52), xytext=(5.0, 0.52),
                 arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.2})
    ax1.text(3.6, 0.57, "读窗口", ha="center", fontsize=8.2, color="#1D6B50")
    ax1.legend(loc="upper center", frameon=False, fontsize=7.8)

    er_b = gauss(1.3, 0.45) + gauss(0.55, 0.25, 0.12)
    ax2.plot(x, er_b, color=PRIMARY, lw=1.9, label="擦除态分布")
    ax2.plot(x, prog, color=SECONDARY, lw=1.9, label="编程态分布")
    ax2.annotate("", xy=(2.35, 0.52), xytext=(5.0, 0.52),
                 arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.2})
    ax2.text(3.65, 0.57, "读窗口恢复", ha="center", fontsize=8.2, color="#1D6B50")
    ax2.text(-2.35, 0.72, "无 $V_{th}<0$ 单元\n位线漏电消失", fontsize=7.9, color="#1D6B50")
    ax2.legend(loc="upper center", frameon=False, fontsize=7.8)
    return save(fig, "4.37.4", "nor-erase-vth-dist", output_dir)


def _xip_map(output_dir: Path | None) -> Path:
    """XIP 地址映射直接取指 vs 先搬到 RAM 再执行（清单 4.2 条目）。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=11.4, height=5.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(0.15, 5.72, "XIP：CPU 把 NOR 当代码区，直接按地址取指",
            fontsize=11.5, fontweight="bold", color="#333333")

    _rbox(ax, 0.3, 3.95, 1.75, 1.15, "CPU\nPC=0x0800_1234", face="#EAF2F8",
          edge=PRIMARY, fontsize=8.4)
    _rbox(ax, 3.35, 3.95, 2.0, 1.15, "NOR Flash\nXIP 映射区", face="#E8F5EE",
          edge=ACCENT, fontsize=8.4)
    _arr(ax, (2.1, 4.42), (3.3, 4.42), color=PRIMARY, lw=1.4)
    ax.text(2.7, 4.28, "地址总线", ha="center", fontsize=7.8, color=PRIMARY)
    _arr(ax, (3.35, 4.95), (2.1, 4.95), color=ACCENT, lw=1.4, rad=-0.28)
    ax.text(2.7, 5.28, "指令直接返回", ha="center", fontsize=7.8, color="#1D6B50")

    ax.text(6.0, 5.15, "CPU 地址映射（示意）", fontsize=8.8, color="#333333")
    ax.add_patch(Rectangle((6.0, 4.45), 5.6, 0.5, facecolor="#E8F5EE",
                           edgecolor=ACCENT, lw=1.0))
    ax.text(8.8, 4.7, "0x0800_0000 起：NOR 代码区（XIP）", ha="center", va="center",
            fontsize=7.8, color="#1D6B50")
    ax.add_patch(Rectangle((6.0, 3.85), 5.6, 0.5, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.0))
    ax.text(8.8, 4.1, "0x2000_0000 起：SRAM 数据区", ha="center", va="center",
            fontsize=7.8, color=PRIMARY)
    ax.text(0.3, 3.58, "省掉搬运步骤：上电后 CPU 可直接从 NOR 取指执行",
            fontsize=8.4, color="#1D6B50")

    ax.plot([0.15, 11.85], [3.25, 3.25], color="#CCCCCC", lw=1.0, ls="--")
    ax.text(0.15, 2.95, "对照：先搬到 RAM 再执行（NAND 常见做法）",
            fontsize=10.2, fontweight="bold", color="#333333")
    boxes = [
        (0.3, "上电 / 复位", "#EAF2F8", PRIMARY),
        (2.65, "Boot ROM\n从 NAND 读代码", "#FFF4E0", SECONDARY),
        (5.0, "NAND Flash\n按页读出", "#FFF4E0", SECONDARY),
        (7.35, "复制到 RAM\n（占用 RAM、耗时）", "#EAF2F8", PRIMARY),
        (9.7, "CPU 从 RAM\n取指执行", "#E8F5EE", ACCENT),
    ]
    for x, text, face, edge in boxes:
        _rbox(ax, x, 1.55, 2.0, 1.05, text, face=face, edge=edge, fontsize=8.0)
    for i in range(len(boxes) - 1):
        _arr(ax, (boxes[i][0] + 2.02, 2.07), (boxes[i + 1][0] - 0.02, 2.07),
             color="#555555")
    ax.text(0.3, 1.08,
            "多一步整页搬运：启动慢、占 RAM；NOR 的代价则是受读延迟、总线宽度、等待周期与缓存影响。",
            fontsize=8.2, color="#555555")
    return save(fig, "4.37.4", "nor-xip-map", output_dir)


def _xip_read_walk(output_dir: Path | None) -> Path:
    """走一遍：一次 XIP 随机读的五阶段时序（约 70 ns）。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=5.0)

    def bl_erased(t):
        return np.interp(t, [0, 25, 35, 50, 70], [0.2, 0.2, 1.0, 0.35, 0.35])

    def bl_prog(t):
        return np.interp(t, [0, 25, 35, 70], [0.2, 0.2, 1.0, 1.0])

    rows = [
        {"name": "WL（选中行）", "kind": "levels", "levels": [(0, 10, 0), (10, 70, 1)]},
        {"name": "列 MUX", "kind": "levels", "levels": [(0, 25, 0), (25, 70, 1)]},
        {"name": "BL 电压（擦除态）", "kind": "analog", "fn": bl_erased, "ylim": (0, 1.2)},
        {"name": "BL 电压（编程态）", "kind": "analog", "fn": bl_prog, "ylim": (0, 1.2)},
        {"name": "SA 使能", "kind": "levels", "levels": [(0, 45, 0), (45, 62, 1), (62, 70, 0)]},
        {"name": "数据输出 D", "kind": "levels", "levels": [(0, 62, 0), (62, 70, 1)]},
    ]
    timing(ax, rows, t_max=70,
           phases=[(0, 10, "地址锁存"), (10, 25, "行译码"), (25, 45, "列 MUX / 位线"),
                   (45, 62, "灵敏放大"), (62, 70, "输出")],
           marks=[(70, "约 70 ns 完成")])
    ax.set_title("走一遍：CPU 从 0x0800_1234 取指，一次 XIP 随机读的五段时序",
                 fontsize=10.2)
    ax.set_xlabel("时间 (ns)")
    ax.text(1.0, 0.86, "地址 0x0800_1234 有效", fontsize=8.0, color=ORANGE)
    return save(fig, "4.37.4", "nor-xip-read-walk", output_dir)


def _command_seq(output_dir: Path | None) -> Path:
    """扇区/块层级与典型操作序列（5.1 小节）。"""
    from matplotlib.patches import Rectangle

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.8, 5.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], wspace=0.08)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.text(0.1, 5.95, "扇区 / 块层级：擦除的最小单位是 Sector",
             fontsize=10.4, fontweight="bold", color="#333333")
    _rbox(ax1, 0.15, 0.9, 5.85, 4.55, "", face="#F7FAFC", edge="#666666", lw=1.4)
    ax1.text(0.35, 5.22, "Die（整颗芯片）", fontsize=8.4, color="#555555")
    for bi, bx in enumerate((0.4, 3.05)):
        _rbox(ax1, bx, 1.15, 2.45, 3.85, "", face="#FDFEFF", edge=PRIMARY, lw=1.2)
        ax1.text(bx + 1.22, 4.78, f"Block {bi}", ha="center",
                 fontsize=8.6, fontweight="bold", color=PRIMARY)
        for si in range(3):
            sy = 1.35 + si * 1.08
            hl = (bi == 0 and si == 1)
            ax1.add_patch(
                Rectangle((bx + 0.12, sy), 2.21, 0.92,
                          facecolor="#FFF4E0" if hl else "#EAF2F8",
                          edgecolor=SECONDARY if hl else "#9DB8CC",
                          lw=1.6 if hl else 0.8)
            )
            label = "Sector 1：最小擦除单位" if hl else f"Sector {si}"
            ax1.text(bx + 1.22, sy + 0.46, label, ha="center", va="center",
                     fontsize=7.5 if hl else 8.0,
                     color=SECONDARY if hl else PRIMARY)
    ax1.text(3.07, 0.42, "Block 含多个 Sector；Sector 典型 4-128 KB；编程可按字节 / 字 / 页",
             ha="center", fontsize=7.9, color="#555555")

    ax2.set_xlim(0, 6.0)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.text(0.05, 5.95, "典型操作序列：命令 + 地址 + 状态轮询",
             fontsize=10.4, fontweight="bold", color="#333333")
    steps = [
        ("1 发送写使能命令", "#EAF2F8", PRIMARY),
        ("2 发送编程 / 擦除命令与地址", "#EAF2F8", PRIMARY),
        ("3 写入数据（编程）/ 确认擦除", "#FFF4E0", SECONDARY),
        ("4 轮询状态寄存器或等待就绪", "#FFF4E0", SECONDARY),
        ("5 校验结果（读回 / 擦除校验）", "#E8F5EE", ACCENT),
    ]
    bw, bh = 4.05, 0.66
    ys = [4.95, 3.95, 2.95, 1.95, 0.95]
    for (text, face, edge), y in zip(steps, ys):
        _rbox(ax2, 0.35, y, bw, bh, text, face=face, edge=edge, fontsize=8.3)
    for y0, y1 in zip(ys, ys[1:]):
        _arr(ax2, (2.37, y0 - 0.01), (2.37, y1 + bh + 0.01), color="#555555")
    ax2.annotate("", xy=(4.62, 2.46), xytext=(4.62, 2.0),
                 arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.1,
                             "connectionstyle": "arc3,rad=0.9"})
    ax2.text(4.68, 2.23, "未就绪\n继续轮询", fontsize=7.0, color=ORANGE, va="center")

    fig.tight_layout()
    return save(fig, "4.37.4", "nor-command-seq", output_dir)


def _reliability(output_dir: Path | None) -> Path:
    """P/E 循环后 Vth 分布展宽、读窗口缩小与主要退化机理（6.1 小节）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.0)
    x = np.linspace(-2.5, 8.5, 800)

    def gauss(mu, sig, amp=1.0):
        return amp * np.exp(-0.5 * ((x - mu) / sig) ** 2)

    er0, pg0 = gauss(1.2, 0.35), gauss(6.2, 0.35)
    er1 = gauss(0.5, 0.72) + gauss(-0.6, 0.35, 0.2)
    pg1 = gauss(5.8, 0.78)
    ax.plot(x, er0, color=PRIMARY, lw=1.8, label="初态擦除分布")
    ax.plot(x, pg0, color=SECONDARY, lw=1.8, label="初态编程分布")
    ax.plot(x, er1, color=PRIMARY, lw=1.6, ls="--", label="多次 P/E 后擦除分布")
    ax.plot(x, pg1, color=SECONDARY, lw=1.6, ls="--", label="多次 P/E 后编程分布")
    ax.axvline(4.8, color=GREY, ls=":", lw=1.0)
    ax.text(4.88, 0.05, "$V_{read}$ 4.8 V", fontsize=7.9, color="#555555")
    ax.annotate("", xy=(1.9, 0.78), xytext=(5.5, 0.78),
                arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.2})
    ax.text(3.7, 0.83, "初态读窗口", ha="center", fontsize=8.0, color="#1D6B50")
    ax.annotate("", xy=(1.7, 0.42), xytext=(4.75, 0.42),
                arrowprops={"arrowstyle": "<->", "color": ORANGE, "lw": 1.2})
    ax.text(3.2, 0.47, "循环后窗口缩小", ha="center", fontsize=8.0, color=ORANGE)
    ax.set_xlim(-2.5, 12.6)
    ax.set_ylim(0, 1.4)
    ax.set_xlabel("阈值电压 $V_{th}$ (V)")
    ax.set_ylabel("相对单元数")
    ax.grid(True, ls="--")
    ax.set_title("多次 P/E 后 Vth 分布展宽：过擦除尾进入负区，读窗口被压缩",
                 fontsize=10.2)
    ax.legend(loc="upper left", frameon=False, fontsize=7.4, ncol=2,
              bbox_to_anchor=(0.0, 1.03))
    _rbox(ax, 8.7, 0.18, 3.7, 0.95, "", face="#F7FBFF", edge="#9DB8CC", lw=1.0)
    mech = [
        "过擦除 -> 位线漏电、误读",
        "编程干扰 -> 邻近单元 $V_{th}$ 漂移",
        "读干扰 -> 弱编程、保持变差",
        "电荷损失 -> 高温放置丢数据",
    ]
    for i, m in enumerate(mech):
        ax.text(8.85, 0.98 - i * 0.2, m, fontsize=7.1, color="#333333", va="center")
    return save(fig, "4.37.4", "nor-reliability", output_dir)


def _read_throughput(output_dir: Path | None) -> Path:
    """随机读吞吐：70 ns 周期 -> 14.3 M 次/s -> 2 B/次得 28.6 MB/s（7.1 算例）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.4)
    for i in range(14):
        ax1.add_patch(
            Rectangle((i * 70, 0.2), 70, 0.5,
                      facecolor="#EAF2F8" if i % 2 == 0 else "#D6EAF8",
                      edgecolor=PRIMARY, lw=0.8)
        )
    ax1.add_patch(Rectangle((14 * 70, 0.2), 20, 0.5, facecolor="#FFF4E0",
                            edgecolor=SECONDARY, lw=0.8, ls="--"))
    ax1.annotate("", xy=(0, 0.9), xytext=(70, 0.9),
                 arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.2})
    ax1.text(85, 0.96, "1 次读 70 ns", ha="left", fontsize=8.4, color=SECONDARY)
    ax1.text(500, 1.32, "$1\\,\\mu s$ 内约 14.3 次", ha="center",
             fontsize=8.8, color=PRIMARY)
    ax1.set_xlim(0, 1020)
    ax1.set_ylim(0, 1.55)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("随机读周期 70 ns", fontsize=10)
    ax1.grid(axis="x", ls="--")

    labels = ["1 B/次", "2 B/次（正文）", "4 B/次"]
    rates = [14.3, 28.6, 57.2]
    colors = [PRIMARY, SECONDARY, SKY]
    y = [0, 1, 2]
    ax2.barh(y, rates, color=colors, height=0.55)
    for yi, r in zip(y, rates):
        ax2.text(r + 1.2, yi, f"{r:.1f} MB/s", va="center",
                 fontsize=8.4, color="#333333")
    ax2.set_yticks(y, labels)
    ax2.set_xlim(0, 72)
    ax2.set_xlabel("理论数据率 (MB/s)")
    ax2.set_title("14.3 M 次/s $\\times$ 每次字节数", fontsize=10)
    ax2.grid(axis="x", ls="--")
    return save(fig, "4.37.4", "nor-read-throughput", output_dir)


def _erase_throughput(output_dir: Path | None) -> Path:
    """擦除开销：64 KiB / 100 ms = 0.64 MB/s，与读吞吐对比（7.2 算例）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.4)
    ax1.add_patch(Rectangle((0, 0.45), 100, 0.5, facecolor="#FFF4E0",
                            edgecolor=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((100, 0.45), 8, 0.5, facecolor="#E8F5EE",
                            edgecolor=ACCENT, lw=1.0))
    ax1.text(50, 1.12, "擦除脉冲 100 ms", ha="center", fontsize=8.4, color=SECONDARY)
    ax1.annotate("", xy=(0, 0.32), xytext=(100, 0.32),
                 arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1})
    ax1.text(50, 0.1, "约 100 ms", ha="center", fontsize=8.0, color=SECONDARY)
    ax1.text(0, 1.45, "扇区大小 64 KiB，一次擦除约 100 ms", fontsize=8.6, color="#333333")
    ax1.text(104, 0.7, "校验", ha="center", va="center", fontsize=7.4, color="#1D6B50")
    ax1.set_xlim(-2, 116)
    ax1.set_ylim(0, 1.65)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ms)")
    ax1.set_title("一个 Sector 的擦除过程", fontsize=10)
    ax1.grid(axis="x", ls="--")

    names = ["NOR 随机读（2 B/次）", "NOR 擦除（等效）"]
    vals = [28.6, 0.64]
    ax2.barh([1, 0], vals, color=[PRIMARY, SECONDARY], height=0.5)
    ax2.text(28.6 + 1.0, 1, "28.6 MB/s", va="center", fontsize=8.4, color="#333333")
    ax2.text(0.64 + 1.0, 0, "0.64 MB/s", va="center", fontsize=8.4, color="#333333")
    ax2.text(13, 0.55, "64 KiB / 100 ms = 0.64 MB/s\n相差约 45 倍", ha="center",
             fontsize=8.2, color="#555555")
    ax2.set_yticks([1, 0], names)
    ax2.set_xlim(0, 38)
    ax2.set_xlabel("等效吞吐 (MB/s)")
    ax2.set_title("擦除吞吐远低于读吞吐", fontsize=10)
    ax2.grid(axis="x", ls="--")
    return save(fig, "4.37.4", "nor-erase-throughput", output_dir)


def _compare_matrix(output_dir: Path | None) -> Path:
    """NOR / NAND / EEPROM 能力定位矩阵（8 节）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=3.8)
    cols = ["随机读 / XIP", "编程粒度", "擦除粒度", "密度 / 成本", "顺序写吞吐"]
    rows = ["NOR Flash", "NAND Flash", "EEPROM"]
    texts = [
        ["强：字/字节，可 XIP", "字 / 字节", "扇区 / 块", "中等", "较慢、功耗高"],
        ["弱：按页读", "页", "块", "最高", "顺序吞吐高"],
        ["中：字节读", "字节 / 页", "字节 / 页", "低", "慢"],
    ]
    scores = [[3, 3, 2, 2, 1], [1, 2, 2, 3, 3], [2, 3, 3, 1, 1]]
    cmap = {3: "#D8F0E3", 2: "#FFF2D6", 1: "#F8DEDB"}
    colors = [cmap[s] for row in scores for s in row]
    heatmap(ax, scores, rows=rows, cols=cols, texts=texts, cell_colors=colors,
            fontsize=8.6)
    ax.set_title("NOR / NAND / EEPROM：能力定位（绿=强，橙=中，红=弱）",
                 fontsize=10.4)
    ax.tick_params(axis="both", length=0)
    return save(fig, "4.37.4", "nor-vs-nand-eeprom", output_dir)


def _protection(output_dir: Path | None) -> Path:
    """NOR 保护机制：块保护、OTP、读保护与硬件写保护各守住哪一块（5.3 小节）。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=11.0, height=4.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.text(0.15, 5.15, "NOR 的保护手段：锁住不该改的区，限制不该读的人",
            fontsize=11.2, fontweight="bold", color="#333333")
    _rbox(ax, 0.2, 2.58, 11.6, 1.72, "", face="#F7FBFF", edge=PRIMARY,
          lw=1.2, dashed=True, z=1)
    ax.text(11.68, 4.42, "虚线框：读保护 / 安全寄存器覆盖范围",
            ha="right", fontsize=7.8, color=PRIMARY, zorder=6)
    regions = [
        (0.35, 2.55, "Boot 启动区\n块保护锁定", "#FFF4E0", SECONDARY, True),
        (3.0, 3.3, "主程序区\n可擦写", "#EAF2F8", PRIMARY, False),
        (6.4, 2.5, "参数 / 配置区\n块保护锁定", "#FFF4E0", SECONDARY, True),
        (9.0, 2.6, "OTP 区\n一次性编程", "#F3D9E8", PURPLE, True),
    ]
    for x, w, text, face, edge, locked in regions:
        ax.add_patch(Rectangle((x, 2.78), w, 1.28, facecolor=face, edgecolor=edge,
                               lw=1.4, hatch="//" if locked else None, zorder=3))
        ax.text(x + w / 2, 3.42, text, ha="center", va="center", fontsize=8.0,
                color="#333333", zorder=4,
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.78, "pad": 1.5})

    cards = [
        (0.3, "块保护（Block Protection）", "锁定启动区或参数区，\n防止误擦写", SECONDARY),
        (3.25, "OTP 区", "一次性编程，存放密钥、\n序列号或校准数据", PURPLE),
        (6.2, "读保护 / 安全寄存器", "限制调试接口或外部读取，\n防止固件被抄走", PRIMARY),
        (9.15, "硬件写保护引脚", "复位或异常时额外锁定\n写操作", ACCENT),
    ]
    for x, title, desc, edge in cards:
        _rbox(ax, x, 0.38, 2.65, 1.75, "", face="#FDFEFF", edge=edge, lw=1.3)
        ax.text(x + 1.32, 1.84, title, ha="center", fontsize=8.2,
                fontweight="bold", color=edge)
        ax.text(x + 1.32, 1.12, desc, ha="center", va="center",
                fontsize=7.7, color="#333333")
    _arr(ax, (1.62, 2.16), (1.6, 2.76), color=SECONDARY)
    _arr(ax, (10.3, 2.16), (10.3, 2.76), color=PURPLE)
    ax.text(0.15, 0.1, "适合存放不能被随意改写的启动代码、安全配置与校准参数",
            fontsize=8.2, color="#555555")
    return save(fig, "4.37.4", "nor-protection", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _compare(output_dir),
        _floorplan(output_dir),
        _cell_structure(output_dir),
        _che_band(output_dir),
        _program_verify(output_dir),
        _byte_program_walk(output_dir),
        _erase_vth_dist(output_dir),
        _xip_map(output_dir),
        _xip_read_walk(output_dir),
        _command_seq(output_dir),
        _reliability(output_dir),
        _read_throughput(output_dir),
        _erase_throughput(output_dir),
        _compare_matrix(output_dir),
        _protection(output_dir),
    ]
