"""4.37.3 NAND Flash：三种原语流程、芯片 floorplan 与 3D 堆叠剖面。"""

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


def _chip_floorplan(output_dir: Path | None) -> Path:
    """Die 内部 floorplan：层级树 + 两个 Plane + 共享外围电路。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    plt = setup_matplotlib()
    grey = OKABE_ITO["grey"]

    fig, ax = plt.subplots(figsize=(12.8, 8.0))
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(
        FancyBboxPatch(
            (0.25, 0.25), 13.1, 7.6,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#FDFDFD", edgecolor="#555555", linewidth=1.6,
        )
    )
    ax.text(0.45, 7.52, "一颗 NAND Die 的 floorplan：2 个 Plane 共用外围电路",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.45, 7.2,
            "页级操作只落在某个 Plane 的某个 Block、某条 WL；ECC、电荷泵、命令/状态与 I/O 由整颗 Die 共享。",
            fontsize=8.2, color=grey)

    # 左侧层级树
    ax.text(0.5, 6.9, "层级", fontsize=9.2, color=PRIMARY, fontweight="bold")
    tree = [
        (6.1, "Die / LUN\n独立片选与状态机"),
        (4.9, "Plane ×2–4\n独立块阵列"),
        (3.7, "Block（512–1024 个）\n擦除单位"),
        (2.5, "Page（16 KB + spare）\n读 / 编程单位"),
    ]
    tree_w, tree_h = 2.2, 0.74
    for y, label in tree:
        _box(ax, 0.5, y, tree_w, tree_h, label, "#EAF2F8", PRIMARY, fontsize=7.8)
    for (y0, _), (y1, _) in zip(tree, tree[1:]):
        ax.add_patch(
            FancyArrowPatch(
                (0.5 + tree_w / 2, y0), (0.5 + tree_w / 2, y1 + tree_h),
                arrowstyle="-|>", color="#666666", linewidth=1.1, mutation_scale=9,
            )
        )

    # 共享外围：电荷泵、命令/状态
    _box(ax, 3.0, 6.58, 6.0, 0.58,
         "电荷泵：产生 $V_{pgm}$ / $V_{ers}$ / $V_{pass}$",
         "#FFF4E0", SECONDARY, fontsize=8.6)
    _box(ax, 9.15, 6.58, 4.15, 0.58,
         "命令 / 状态寄存器（CMD、地址、RB）",
         "#F6EDF3", OKABE_ITO["reddish_purple"], fontsize=8.4)
    ax.text(3.0, 6.38,
            "多 Plane 可同时各做一页编程或读；多 Die 再在芯片级交错命令。",
            fontsize=7.8, color=grey)

    # 两个 Plane：行译码器 + Block 阵列 + 页缓冲
    planes = [(3.0, PRIMARY, "#EAF2F8"), (8.1, ACCENT, "#E8F5EE")]
    for idx, (dx, color, fill) in enumerate(planes):
        ax.add_patch(Rectangle((dx, 2.68), 0.4, 3.62,
                               facecolor="#EEEEEE", edgecolor=color, linewidth=0.9))
        ax.text(dx + 0.2, 4.49, "行 译 码", rotation=90, ha="center", va="center",
                fontsize=7.6, color=color, fontweight="bold")

        ax_x, ax_w = dx + 0.5, 4.5
        ax.add_patch(Rectangle((ax_x, 2.68), ax_w, 3.62,
                               facecolor=fill, edgecolor=color, linewidth=1.0))
        ax.text(ax_x + 0.12, 6.15, f"Plane {idx}（Block 阵列）",
                fontsize=8.3, color=color, fontweight="bold")

        cols, rows = 6, 4
        left, top = ax_x + 0.1, 6.02
        bottom, gap = 2.78, 0.05
        bw = (ax_w - 0.2 - (cols - 1) * gap) / cols
        bh = (top - bottom - (rows - 1) * gap) / rows
        for r in range(rows):
            for c in range(cols):
                x = left + c * (bw + gap)
                y = top - (r + 1) * bh - r * gap
                highlight = idx == 0 and r == 0 and c == 0
                ax.add_patch(Rectangle(
                    (x, y), bw, bh,
                    facecolor=fill, edgecolor=SECONDARY if highlight else color,
                    linewidth=1.5 if highlight else 0.6,
                ))
        _box(ax, ax_x, 2.0, ax_w, 0.55,
             "页缓冲 / 感测放大器（整页并行锁存）", fill, color, fontsize=8.0)

    # 底部数据通路：spare/ECC、页数据通路、I/O
    _box(ax, 3.0, 1.12, 3.05, 0.68, "spare 区 + ECC 引擎", "#F6EDF3",
         OKABE_ITO["reddish_purple"], fontsize=8.0)
    _box(ax, 6.05, 1.12, 3.05, 0.68, "页数据通路 / 锁存", "#EAF2F8", PRIMARY, fontsize=8.0)
    _box(ax, 9.1, 1.12, 4.2, 0.68, "I/O 缓冲与焊盘驱动", "#EAF2F8", PRIMARY, fontsize=8.0)
    for x_end in (6.0, 9.05):
        ax.add_patch(
            FancyArrowPatch((x_end - 0.42, 1.46), (x_end, 1.46), arrowstyle="-|>",
                            color="#555555", linewidth=1.1, mutation_scale=8)
        )

    ax.text(3.0, 0.68,
            "页缓冲决定读/编程粒度：一页的位线同时感测、同时锁存，\n所以读写都以页为单位，无法只动一个单元。",
            fontsize=7.8, color="#444444", va="center")

    # I/O 焊盘
    pad_y, pad_w, pad_gap = 0.5, 0.3, 0.12
    pad_x = 9.4
    for _ in range(9):
        ax.add_patch(Rectangle((pad_x, pad_y), pad_w, 0.26,
                               facecolor="#D9D9D9", edgecolor="#666666", linewidth=0.7))
        pad_x += pad_w + pad_gap
    ax.text(9.1, 0.9, "I/O 焊盘：CE、CLE、ALE、DQ、RB",
            fontsize=7.8, color=grey)

    fig.tight_layout()
    return save_svg(fig, "4.37.3", "nand-chip-floorplan", output_dir)


def _stack_3d(output_dir: Path | None) -> Path:
    """3D NAND 堆叠剖面：阶梯、字线层、沟道孔、电荷俘获层与 CuA。"""
    from matplotlib.patches import FancyArrowPatch, Rectangle

    plt = setup_matplotlib()
    grey = OKABE_ITO["grey"]
    oxide_fill, oxide_edge = "#E9F1F8", "#8FB6D6"
    gate_fill, gate_edge = "#F7DFC2", SECONDARY

    fig, ax = plt.subplots(figsize=(11.6, 7.6))
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 7.6)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.6, 7.32, "3D NAND 堆叠剖面：把平面阵列立起来",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.6, 7.02,
            "字线层与绝缘层交替堆叠，沟道孔一次穿透；阶梯区把每层字线逐级引出，外围 CMOS 移到阵列下方。",
            fontsize=8.2, color=grey)

    # 衬底 / CMOS under Array
    ax.add_patch(Rectangle((0.7, 0.72), 10.2, 0.72, facecolor="#EFEFEF",
                           edgecolor="#777777", hatch="//", linewidth=1.0))
    ax.text(2.6, 1.08, "外围 CMOS 移到阵列下方（CuA）",
            fontsize=8.4, ha="center", va="center", color="#333333")
    for x0, label in ((7.6, "行译码"), (8.55, "页缓冲"), (9.65, "电荷泵")):
        w = 0.8 if label != "电荷泵" else 0.95
        ax.add_patch(Rectangle((x0, 0.86), w, 0.44, facecolor="#E4E4E4",
                               edgecolor="#888888", linewidth=0.7))
        ax.text(x0 + w / 2, 1.08, label, fontsize=7.2, ha="center", va="center")

    # 层叠参数
    n_layer, pitch = 9, 0.36
    x0, x1 = 2.0, 7.0
    y_base = 2.0
    step = 0.28
    y_top = y_base + n_layer * pitch

    # 阶梯：底层最长，逐层缩短
    for i in range(n_layer):
        y = y_base + i * pitch
        x_end = x1 + (n_layer - i) * step
        ax.add_patch(Rectangle((x0, y), x_end - x0, 0.15,
                               facecolor=oxide_fill, edgecolor=oxide_edge, linewidth=0.4))
        ax.add_patch(Rectangle((x0, y + 0.15), x_end - x0, 0.21,
                               facecolor=gate_fill, edgecolor=gate_edge, linewidth=0.5))
        # 台阶上的 WL 接触
        xc = x_end - step / 2
        ax.plot([xc, xc], [y + 0.18, 5.85], color="#666666", linewidth=0.6, zorder=4)
        ax.plot([xc], [y + 0.18], marker="o", markersize=2.0, color="#666666", zorder=5)

    ax.add_patch(Rectangle((7.0, 5.88), 2.6, 0.22, facecolor="#E4E4E4",
                           edgecolor="#888888", linewidth=0.8))
    ax.text(8.3, 5.99, "WL 金属引出", fontsize=7.2, ha="center", va="center")

    # 字线层标注
    ax.annotate("", xy=(1.72, 2.0), xytext=(1.72, y_top),
                arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0})
    ax.text(1.28, (2.0 + y_top) / 2, "WL 层与绝缘层交替堆叠（典型 32–200+ 层）",
            rotation=90, fontsize=7.6, ha="center", va="center", color="#555555")

    # 下选择栅 / 上选择栅
    ax.add_patch(Rectangle((x0, 1.52), x1 - x0, 0.44, facecolor="#D6EFE3",
                           edgecolor=ACCENT, linewidth=1.1))
    ax.text(2.95, 1.74, "SGS（下选择栅 / GSL）", fontsize=7.6,
            ha="center", va="center", color="#1E6B50")
    ax.add_patch(Rectangle((x0, y_top + 0.05), x1 - x0, 0.44, facecolor="#D6EFE3",
                           edgecolor=ACCENT, linewidth=1.1))
    ax.text(2.95, y_top + 0.27, "SGD（上选择栅 / SSL）", fontsize=7.6,
            ha="center", va="center", color="#1E6B50")

    # 沟道孔：隧道层/俘获层/沟道
    ch_bottom, ch_top = 1.52, y_top + 0.49
    ax.add_patch(Rectangle((4.18, ch_bottom), 0.98, ch_top - ch_bottom,
                           facecolor="#EAF2F8", edgecolor="#8FB6D6", linewidth=0.7))
    ax.add_patch(Rectangle((4.3, ch_bottom), 0.74, ch_top - ch_bottom,
                           facecolor="#F6D98F", edgecolor=SECONDARY, linewidth=0.7))
    ax.add_patch(Rectangle((4.42, ch_bottom), 0.5, ch_top - ch_bottom,
                           facecolor="#CFEBDD", edgecolor=ACCENT, linewidth=0.7))

    # 位线
    ax.plot([4.67, 4.67], [ch_top, 6.68], color="#555555", linewidth=1.4)
    ax.add_patch(Rectangle((4.05, 6.68), 1.25, 0.2, facecolor="#DCE9F5",
                           edgecolor=PRIMARY, linewidth=1.0))
    ax.text(5.45, 6.78, "BL（位线）", fontsize=8.0, va="center", color=PRIMARY)

    # 关键层标注
    ax.annotate("沟道（多晶硅）", xy=(4.92, 2.9), xytext=(6.05, 2.65),
                fontsize=7.6, color="#1E6B50",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0},
                arrowprops={"arrowstyle": "->", "color": "#1E6B50", "lw": 0.9,
                            "connectionstyle": "arc3,rad=0.15"})
    ax.annotate("电荷俘获层（SiN）", xy=(5.04, 3.7), xytext=(6.05, 4.05),
                fontsize=7.6, color=SECONDARY,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0},
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9,
                            "connectionstyle": "arc3,rad=-0.15"})
    ax.annotate("沟道孔一次刻蚀穿透全部字线层", xy=(4.45, 5.9), xytext=(1.0, 6.52),
                fontsize=7.6, color="#555555",
                arrowprops={"arrowstyle": "->", "color": "#555555", "lw": 0.9})

    # 阶梯区标注
    ax.annotate("阶梯区（staircase）\n每层 WL 逐级引出接金属",
                xy=(9.2, 3.0), xytext=(10.45, 3.35),
                fontsize=7.4, color="#555555", ha="center",
                arrowprops={"arrowstyle": "->", "color": "#555555", "lw": 0.9})

    fig.tight_layout()
    return save_svg(fig, "4.37.3", "3d-nand-stack", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _operations(output_dir),
        _chip_floorplan(output_dir),
        _stack_3d(output_dir),
    ]
