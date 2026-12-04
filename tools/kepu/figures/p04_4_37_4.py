"""4.37.4 NOR Flash：并联 NOR 与串联 NAND 的单元连接和读取路径对比。"""

from pathlib import Path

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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_compare(output_dir), _floorplan(output_dir)]
