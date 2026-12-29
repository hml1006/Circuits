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


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.37.3）：地址映射、两次走一遍、干扰漂移、GC 与控制器
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, bitfield, panel_grid, save


def _address_map(output_dir: Path | None) -> Path:
    """2.2 地址位域：40 位逻辑地址分段 + 各字段对应的层级（位宽 = log2 下一级数量）。"""
    from matplotlib.patches import FancyBboxPatch

    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.4, 5.8))
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 10.4)
    ax.axis("off")

    ax.text(0.2, 9.9, "NAND 地址位域：从 Die 到页内字节，一层层分段",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.2, 9.35,
            "示例：40 位逻辑地址；字段位宽 = log2(下一级数量)（8 Die=3 位、4 Plane=2 位、"
            "2048 Block=11 位、1024 Page=10 位、16 KiB=14 位）。",
            fontsize=8.2, color=GREY)

    fields = [
        {"name": "Die/LUN", "hi": 39, "lo": 37, "color": PRIMARY},
        {"name": "Plane", "hi": 36, "lo": 35, "color": SKY},
        {"name": "Block", "hi": 34, "lo": 24, "color": GREEN},
        {"name": "Page", "hi": 23, "lo": 14, "color": ORANGE},
        {"name": "Byte", "hi": 13, "lo": 0, "color": PURPLE},
    ]
    bitfield(ax, fields, width=40, y=6.75, h=0.95, bit_ticks=False)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 10.4)
    ax.text(0, 8.35, "高位 MSB", fontsize=8.0, color="#555555")
    ax.text(40, 8.35, "低位 LSB", fontsize=8.0, color="#555555", ha="right")

    levels = [
        (1.5, "Die / LUN（×8）", "3 位 · 独立片选与命令队列", "多 Die 可交错命令",
         "粒度：整颗 Die 一起选", PRIMARY, "#EAF2F8"),
        (4.0, "Plane（×4）", "2 位 · 独立块阵列与页缓冲", "各 Plane 可并行操作",
         "粒度：一个 Plane", SKY, "#EAF6FB"),
        (10.5, "Block（×2048）", "11 位 · 擦除的最小单位", "写入前目标块必须已擦除",
         "粒度：整块一起擦除", GREEN, "#E8F5EE"),
        (21.0, "Page（×1024）", "10 位 · 读 / 编程的最小单位", "同一条 WL 上的全部单元",
         "粒度：一页，典型 16 KiB", ORANGE, "#FFF4E0"),
        (33.0, "页内字节（×16384）", "14 位 · 页内字节偏移", "列地址，决定从哪一字节读",
         "16 KiB = 16384 字节", PURPLE, "#F6EDF3"),
    ]
    centers = [4.1, 11.1, 18.1, 25.1, 32.1]
    bw, bh, by = 6.6, 2.45, 2.15
    for (fx, name, l1, l2, l3, color, fill), cx in zip(levels, centers):
        ax.add_patch(FancyBboxPatch((cx - bw / 2, by), bw, bh,
                                    boxstyle="round,pad=0.02,rounding_size=0.15",
                                    facecolor=fill, edgecolor=color, lw=1.2))
        ax.plot([fx, cx], [6.2, by + bh + 0.03], color=color, lw=0.9, ls="--")
        ax.text(cx, by + bh - 0.42, name, ha="center", va="center", fontsize=9.4,
                color=color, fontweight="bold")
        ax.text(cx, by + bh - 0.95, l1, ha="center", va="center", fontsize=8.2, color="#222222")
        ax.text(cx, by + bh - 1.38, l2, ha="center", va="center", fontsize=8.2, color="#222222")
        ax.text(cx, by + 0.42, l3, ha="center", va="center", fontsize=8.0, color="#555555")

    ax.text(0.2, 1.15,
            "越靠左（高位）越粗：动一位就跨过整个 Die 或 Plane；越靠右越细，最后落到页内某一个字节。",
            fontsize=8.4, color="#444444")
    ax.text(0.2, 0.55,
            "读 / 编程按页寻址，要一路选到 Page；擦除按块寻址，只要选到 Block，同一块里的所有页一起被擦掉。",
            fontsize=8.4, color="#444444")

    fig.tight_layout()
    return save(fig, "4.37.3", "nand-address-map", output_dir)


def _page_read_walk(output_dir: Path | None) -> Path:
    """走一遍：一次页读在 die 内的 4 步路径与检查点。"""
    from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.8, 6.0))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    ax.text(0.25, 6.3, "走一遍：一次页读在 Die 内走过的 4 步",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.25, 5.95,
            "控制器给命令与地址；行译码把选中 WL 拉到 $V_{ref}$、其余 WL 拉到 $V_{pass}$；"
            "页缓冲一次锁存整页；再经 ECC 送出。",
            fontsize=8.4, color=GREY)

    steps = [
        ("命令 / 地址", ["I/O 焊盘送入读命令与地址", "命令/状态寄存器锁存", "行地址指向目标 Block 与 WL"],
         "I/O 焊盘 + 命令/状态寄存器", PRIMARY, "#EAF2F8"),
        ("行译码", ["选中 WL 加 $V_{ref}$", "同块其余 WL 加 $V_{pass}$", "SSL / GSL 导通（$V_{on}$）"],
         "行译码器 → WL 偏置", SKY, "#EAF6FB"),
        ("页缓冲感测", ["整页 BL 预充约 1 V", "各位线同时比较电流", "感测放大器锁存 0/1"],
         "页缓冲 / 感测放大器", ORANGE, "#FFF4E0"),
        ("ECC 与输出", ["页数据连同 spare 区送 ECC", "校验纠错后经数据通路", "I/O 缓冲输出给控制器"],
         "ECC 引擎 + 数据通路", GREEN, "#E8F5EE"),
    ]
    xs = [0.3, 3.5, 6.7, 9.9]
    bw, bh, by = 2.85, 1.95, 3.45
    for i, (x, (title, lines, where, color, fill)) in enumerate(zip(xs, steps)):
        ax.add_patch(FancyBboxPatch((x, by), bw, bh,
                                    boxstyle="round,pad=0.015,rounding_size=0.08",
                                    facecolor=fill, edgecolor=color, lw=1.3))
        ax.add_patch(Circle((x + 0.4, by + bh - 0.32), 0.22, facecolor=color, edgecolor="none"))
        ax.text(x + 0.4, by + bh - 0.32, str(i + 1), ha="center", va="center",
                fontsize=9.5, color="white", fontweight="bold")
        ax.text(x + 0.74, by + bh - 0.32, title, ha="left", va="center",
                fontsize=9.8, color=color, fontweight="bold")
        for k, line in enumerate(lines):
            ax.text(x + 0.18, by + bh - 0.85 - k * 0.36, line, ha="left", va="center",
                    fontsize=8.2, color="#333333")
        ax.text(x + bw / 2, by - 0.3, where, ha="center", va="center", fontsize=8.0, color=color)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + bw + 0.02, by + bh / 2), (xs[i + 1] - 0.03, by + bh / 2),
                                         arrowstyle="-|>", color="#555555", lw=1.3, mutation_scale=11))

    ax.add_patch(FancyBboxPatch((0.3, 0.45), 12.4, 2.1,
                                boxstyle="round,pad=0.02,rounding_size=0.1",
                                facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=1.0))
    ax.text(0.6, 2.28, "检查点", fontsize=9.6, color=ORANGE, fontweight="bold", va="center")
    checks = [
        "地址必须落在有效 Block（非坏块）；坏块表由控制器避开。",
        "$V_{pass}$ 不足会让整串读不出电流：串联通路有一节截止，位线就看不到电流。",
        "ECC 失败触发读重试：换一组 $V_{ref}$ 偏移再读，仍失败则报不可纠错。",
        "读只检测电流、不改写电荷，所以不需要回写；但 $V_{pass}$ 反复施加会弱编程未选 WL（读干扰）。",
    ]
    for k, text in enumerate(checks):
        ax.text(1.55, 2.28 - k * 0.45, text, fontsize=8.4, color="#333333", va="center")

    fig.tight_layout()
    return save(fig, "4.37.3", "nand-page-read-walk", output_dir)


def _tlc_p5_walk(output_dir: Path | None) -> Path:
    """走一遍：TLC 单元从擦除态 P0 编程到 P5（ISPP 步进 + 8 档阶梯）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.3, width_ratios=[1.0, 1.25])

    n_pulse, vth0, dvth = 9, -1.0, 0.5
    vpgm0, dvpgm = 15.0, 0.5
    k = np.arange(1, n_pulse + 1)
    vpgm = vpgm0 + dvpgm * (k - 1)
    vth = vth0 + dvth * k

    ax1_t = ax1.twinx()
    ax1_t.bar(k, vpgm - 14.0, bottom=14.0, width=0.62, color="#F6D98F",
              edgecolor=SECONDARY, linewidth=0.8, alpha=0.75, label="$V_{pgm}$（右轴）")
    ax1_t.set_ylim(14.0, 21.0)
    ax1_t.set_ylabel("$V_{pgm}$ (V)", color=SECONDARY)
    ax1_t.tick_params(axis="y", colors=SECONDARY)

    ax1.set_zorder(ax1_t.get_zorder() + 1)
    ax1.patch.set_visible(False)
    ax1.axhspan(3.1, 3.6, color=ORANGE, alpha=0.18, lw=0)
    ax1.axhline(-1.0, color=GREY, ls="--", lw=1.0)
    ax1.plot(np.r_[0, k], np.r_[vth0, vth], color=PRIMARY, lw=1.8, marker="o", ms=4.5,
             label="$V_{th}$（左轴）")
    ax1.text(0.15, 3.82, "P5 目标窗口 3.1-3.6 V", fontsize=8.0, color=SECONDARY)
    ax1.text(0.15, -1.55, "擦除态 P0：起点 -1.0 V", fontsize=8.0, color="#555555")
    note_bbox = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2)
    ax1.annotate("第 8 次校验：3.0 V < 3.1 V\n未到，继续升压",
                 xy=(8, 3.0), xytext=(4.25, 0.15), fontsize=7.8, color=PRIMARY,
                 bbox=note_bbox, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("第 9 次校验：3.5 V 落入 P5\n到了，停止编程",
                 xy=(9, 3.5), xytext=(1.15, 2.45), fontsize=7.8, color=SECONDARY,
                 bbox=note_bbox, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_t.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="lower right", frameon=False, fontsize=7.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(-1.85, 4.6)
    ax1.set_xlabel("编程脉冲序号")
    ax1.set_ylabel("$V_{th}$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) ISPP：脉冲逐次升压，$V_{th}$ 逐次抬升", fontsize=9.6)

    centers = [-1.0, 0.5, 1.2, 1.9, 2.6, 3.3, 4.0, 4.7]
    widths = [0.72, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42]
    refs = [-0.25, 0.85, 1.55, 2.25, 2.95, 3.65, 4.35]
    names = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]
    for c, w, nm in zip(centers, widths, names):
        if nm == "P0":
            face, edge, hl = "#D9D9D9", "#777777", True
        elif nm == "P5":
            face, edge, hl = "#F6D98F", SECONDARY, True
        else:
            face, edge, hl = "#CFE3F2", PRIMARY, False
        ax2.add_patch(Rectangle((c - w / 2, 0.2), w, 0.7, facecolor=face, edgecolor=edge,
                                lw=1.4 if hl else 0.9))
        ax2.text(c, 1.08, nm, ha="center", va="center", fontsize=8.6, color=edge,
                 fontweight="bold" if hl else "normal")
    ax2.text(-1.0, -0.08, "擦除态", ha="center", va="center", fontsize=7.4, color="#777777")
    for i, r in enumerate(refs):
        ax2.plot([r, r], [-0.35, 1.0], color=GREY, ls="--", lw=0.9)
        ax2.text(r, -0.62, "$V_{ref%d}$" % (i + 1), ha="center", va="center",
                 fontsize=7.4, color="#555555")
    ax2.plot([3.1, 3.1], [-0.35, 1.22], color=ORANGE, lw=1.6)
    ax2.annotate("校验点 3.1 V，到了就停止", xy=(3.1, 1.24), xytext=(3.1, 1.62),
                 ha="center", va="bottom", fontsize=8.0, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(-1.5, -1.05, "读参考线 $V_{ref1}$-$V_{ref7}$ 落在相邻状态之间；P5 窗口 3.1-3.6 V。",
             fontsize=7.8, color=GREY)
    ax2.set_xlim(-1.6, 5.4)
    ax2.set_ylim(-1.3, 2.2)
    ax2.set_yticks([])
    ax2.set_xlabel("阈值电压 $V_{th}$ (V)")
    ax2.set_title("(b) TLC 的 8 个状态：从 P0 擦除态抬到 P5", fontsize=9.6)

    return save(fig, "4.37.3", "nand-tlc-p5-program", output_dir)


def _disturb_drift(output_dir: Path | None) -> Path:
    """3.4 干扰与保持：Vth 分布上移、展宽、越界（TLC 8 态）。"""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.2)
    x = np.linspace(-2.3, 6.0, 300)
    centers = [-1.0, 0.5, 1.2, 1.9, 2.6, 3.3, 4.0, 4.7]
    sigmas = [0.28, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11]
    refs = [-0.25, 0.85, 1.55, 2.25, 2.95, 3.65, 4.35]
    names = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]

    def pdf(mu, s):
        return np.exp(-0.5 * ((x - mu) / s) ** 2) / (s * np.sqrt(2 * np.pi))

    for ax in (ax1, ax2):
        for r in refs:
            ax.axvline(r, color=GREY, ls="--", lw=0.9)
        ax.set_xlim(-2.3, 6.0)
        ax.set_xlabel("阈值电压 $V_{th}$ (V)")
        ax.set_ylabel("概率密度（示意）")
        ax.grid(True, ls=":", lw=0.6)

    for mu, s, nm in zip(centers, sigmas, names):
        y = pdf(mu, s)
        ax1.fill_between(x, 0, y, color="#CFE3F2", lw=0)
        ax1.plot(x, y, color=PRIMARY, lw=1.1)
        ax1.text(mu, y.max() + 0.22, nm, ha="center", va="bottom", fontsize=8.0, color=PRIMARY)
    for i, r in enumerate(refs):
        ax1.text(r, 4.3, "$V_{ref%d}$" % (i + 1), ha="center", va="bottom",
                 fontsize=7.2, color="#555555")
    ax1.set_ylim(0, 4.9)
    ax1.set_title("(a) 初始：擦除态 + 7 个编程态，读参考线在状态之间", fontsize=9.4)

    for mu, s in zip(centers, sigmas):
        ax2.fill_between(x, 0, pdf(mu, s), color="#E6E6E6", lw=0)
    for mu, s in zip(centers, sigmas):
        ax2.plot(x, pdf(mu + 0.20, s), color=ORANGE, lw=1.2, ls="--")
    for mu, s in zip(centers, sigmas):
        ax2.plot(x, pdf(mu - 0.05, s * 1.7), color=GREEN, lw=1.0, ls=":")
    ax2.fill_between(x, 0, pdf(3.65, 0.13), color=SECONDARY, alpha=0.45, lw=0)
    ax2.plot(x, pdf(3.65, 0.13), color=SECONDARY, lw=1.4)

    bbox = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2)
    ax2.annotate("编程 / 读干扰：整条上移", xy=(-0.82, 1.35), xytext=(-2.25, 2.35),
                 fontsize=7.8, color=ORANGE, bbox=bbox,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("电荷保持：展宽、左移", xy=(-1.5, 0.4), xytext=(-2.25, 0.9),
                 fontsize=7.8, color=GREEN, bbox=bbox,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.annotate("过编程：P5 越过 $V_{ref6}$", xy=(3.72, 2.6), xytext=(3.5, 4.45),
                 fontsize=7.8, color=SECONDARY, bbox=bbox,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    handles = [
        Patch(facecolor="#E6E6E6", label="初始分布"),
        Line2D([], [], color=ORANGE, ls="--", lw=1.2, label="编程 / 读干扰（上移）"),
        Line2D([], [], color=GREEN, ls=":", lw=1.1, label="电荷保持（展宽、左移）"),
        Patch(facecolor=SECONDARY, alpha=0.45, label="过编程（越界）"),
    ]
    ax2.legend(handles=handles, loc="upper left", frameon=True, framealpha=0.9, fontsize=7.2)
    ax2.set_ylim(0, 5.3)
    ax2.set_title("(b) 干扰后：上移、展宽、越界，读窗口变窄", fontsize=9.4)

    return save(fig, "4.37.3", "nand-disturb-drift", output_dir)


def _gc_write_amplify(output_dir: Path | None) -> Path:
    """4.2 垃圾回收与写放大：块内有效/无效页、搬运与擦除、WA 定义。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.8, 6.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    ax.text(0.25, 6.5, "垃圾回收（GC）与写放大：不能原位覆盖，只能先搬走、再整块擦",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.25, 6.15,
            "更新一页要写到新页、旧页变无效；块里没有空页时，GC 先把有效页搬到新块，再整块擦除。",
            fontsize=8.4, color=GREY)

    style = {
        "valid": ("#CFE3F2", PRIMARY),
        "copied": ("#FBE3C8", SECONDARY),
        "invalid": ("#D9D9D9", "#888888"),
        "free": ("#FFFFFF", "#BBBBBB"),
    }
    cell_h, gap, cw = 0.30, 0.055, 1.45

    def draw_block(x, y, states, title, sub, edge):
        h = len(states) * (cell_h + gap) - gap
        ax.add_patch(Rectangle((x, y), cw, h, facecolor="#FFFFFF", edgecolor=edge, lw=1.3))
        for i, st in enumerate(states):
            cy = y + h - (i + 1) * cell_h - i * gap
            face, e = style[st]
            ax.add_patch(Rectangle((x + 0.06, cy), cw - 0.12, cell_h,
                                   facecolor=face, edgecolor=e, lw=0.8))
        ax.text(x + cw / 2, y + h + 0.42, title, ha="center", va="center", fontsize=9.0,
                color=edge, fontweight="bold")
        ax.text(x + cw / 2, y + h + 0.14, sub, ha="center", va="center", fontsize=7.6, color="#555555")
        return h

    ax.text(0.6, 5.78, "(a) 块内页状态：搬有效页、擦整块", fontsize=9.4,
            fontweight="bold", color="#333333")
    y0 = 2.0
    h = draw_block(0.6, y0, ["valid", "invalid", "invalid", "valid", "invalid",
                             "invalid", "valid", "invalid"], "源块 A", "3 有效 + 5 无效", SECONDARY)
    draw_block(3.3, y0, ["copied", "copied", "copied", "valid", "valid",
                         "valid", "valid", "free"], "目标块 D", "3 页搬入 + 4 原有 + 1 空", ACCENT)
    draw_block(6.0, y0, ["free"] * 8, "源块 A（擦除后）", "8 页全部可用", PRIMARY)

    ax.add_patch(FancyArrowPatch((2.1, 4.3), (3.25, 4.3), arrowstyle="-|>", color=ORANGE,
                                 lw=1.4, mutation_scale=12))
    ax.text(2.67, 4.52, "搬 3 页", ha="center", va="center", fontsize=7.8, color=ORANGE)
    ax.add_patch(FancyArrowPatch((1.32, 1.82), (6.72, 1.82), arrowstyle="-|>", color=PRIMARY,
                                 lw=1.4, mutation_scale=12,
                                 connectionstyle="arc3,rad=-0.18"))
    ax.text(4.02, 0.98, "整块擦除（GC 收尾）", ha="center", va="center", fontsize=7.8, color=PRIMARY)

    legend_items = [("valid", "有效页"), ("invalid", "无效页"), ("free", "空页"), ("copied", "刚搬入")]
    lx = 0.6
    for st, label in legend_items:
        face, e = style[st]
        ax.add_patch(Rectangle((lx, 0.42), 0.17, 0.17, facecolor=face, edgecolor=e, lw=0.8))
        ax.text(lx + 0.24, 0.505, label, fontsize=7.8, va="center", color="#333333")
        lx += 1.35

    ax.text(8.1, 5.78, "(b) 一次更新的流程", fontsize=9.4, fontweight="bold", color="#333333")
    flow = [
        "① 主机写 1 页：不能原位覆盖，只能写到新页",
        "② 旧页标为无效，块里的空页越用越少",
        "③ 没有空页：GC 挑无效页最多的块下手",
        "④ 把有效页搬到新块，再整块擦除旧块",
    ]
    fx, fw, fh = 8.1, 4.6, 0.72
    ys = [4.72, 3.66, 2.6, 1.54]
    for text, y in zip(flow, ys):
        ax.add_patch(FancyBboxPatch((fx, y), fw, fh,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax.text(fx + 0.18, y + fh / 2, text, fontsize=8.4, va="center", color="#222222")
    for y in ys[:-1]:
        ax.add_patch(FancyArrowPatch((fx + fw / 2, y - 0.02), (fx + fw / 2, y - 0.32),
                                     arrowstyle="-|>", color="#555555", lw=1.2, mutation_scale=10))

    ax.add_patch(FancyBboxPatch((fx, 0.3), fw, 0.98,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.1))
    ax.text(fx + fw / 2, 0.98, "WA = 实际写入介质的数据量 / 主机请求写入的数据量",
            ha="center", va="center", fontsize=8.4, color="#222222")
    ax.text(fx + fw / 2, 0.58, "OP 越大 → WA 越低，但可用容量越小",
            ha="center", va="center", fontsize=8.0, color="#555555")

    fig.tight_layout()
    return save(fig, "4.37.3", "nand-gc-write-amplify", output_dir)


def _ssd_controller(output_dir: Path | None) -> Path:
    """6. SSD 控制器框图：主机接口、FTL、ECC 与坏块、通道调度与 NAND 通道。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(13.0, 5.8))
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.text(0.3, 6.12, "SSD 控制器：NAND 只给三种原语，其余都靠控制器与固件",
            fontsize=12.4, fontweight="bold", color="#333333")
    ax.text(0.3, 5.78,
            "主机命令经接口进入控制器，FTL 把逻辑地址翻成物理页，ECC 与坏块表兜住可靠性，"
            "通道调度把多 Plane、多 Die 叠成带宽。",
            fontsize=8.4, color=GREY)

    ax.add_patch(FancyBboxPatch((0.3, 2.5), 1.75, 2.0,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#F4F4F4", edgecolor=GREY, lw=1.2))
    ax.text(1.175, 4.05, "主机", ha="center", va="center", fontsize=10.0,
            color="#333333", fontweight="bold")
    ax.text(1.175, 3.3, "NVMe / SATA\n/ UFS", ha="center", va="center", fontsize=8.2, color="#555555")

    ax.add_patch(FancyBboxPatch((2.85, 1.5), 6.1, 4.15,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#FDFDFD", edgecolor=PRIMARY, lw=1.5))
    ax.text(3.05, 5.32, "控制器（SSD 主控）", fontsize=10.0, color=PRIMARY,
            fontweight="bold", va="center")
    blocks = [
        (4.45, 0.66, "主机接口与命令队列（NVMe / SATA / UFS）", "#EAF2F8", PRIMARY),
        (3.55, 0.72, "FTL：逻辑地址到物理页映射、GC、磨损均衡", "#FFF4E0", SECONDARY),
        (2.6, 0.72, "ECC / 读重试、坏块表、后台巡检", "#F6EDF3", PURPLE),
        (1.68, 0.66, "通道调度：多 Plane / 多 Die 交错", "#E8F5EE", GREEN),
    ]
    for y, h, text, fill, color in blocks:
        ax.add_patch(FancyBboxPatch((3.05, y), 5.7, h,
                                    boxstyle="round,pad=0.015,rounding_size=0.06",
                                    facecolor=fill, edgecolor=color, lw=1.1))
        ax.text(3.22, y + h / 2, text, fontsize=8.6, va="center", color="#222222")

    ax.add_patch(FancyArrowPatch((2.1, 3.5), (2.8, 3.5), arrowstyle="-|>", color="#555555",
                                 lw=1.3, mutation_scale=11))
    ax.text(2.45, 3.74, "命令 / 数据", ha="center", va="center", fontsize=7.6, color="#555555")

    for ch, (cy, ch_h) in enumerate([(3.5, 1.75), (1.65, 1.75)]):
        ax.add_patch(Rectangle((9.55, cy), 3.55, ch_h, facecolor="#F4FBF7",
                               edgecolor=ACCENT, lw=1.2))
        ax.text(9.7, cy + ch_h - 0.26, "NAND 通道 %d" % ch, fontsize=8.8, color=ACCENT,
                fontweight="bold", va="center")
        for j in range(4):
            dx = 9.7 + (j % 2) * 1.68
            dy = cy + ch_h - 0.95 - (j // 2) * 0.5
            ax.add_patch(Rectangle((dx, dy), 1.55, 0.4, facecolor="#EAF2F8",
                                   edgecolor=PRIMARY, lw=0.8))
            ax.text(dx + 0.775, dy + 0.2, "Die %d · 4 Plane" % j, ha="center", va="center",
                    fontsize=7.2, color="#333333")
        ax.add_patch(FancyArrowPatch((9.0, cy + ch_h / 2), (9.5, cy + ch_h / 2),
                                     arrowstyle="-|>", color="#555555", lw=1.3, mutation_scale=11))

    ax.text(9.25, 3.45, "页读 / 页编程 / 块擦除", rotation=90, ha="center", va="center",
            fontsize=7.6, color="#555555")

    ax.text(0.3, 0.95,
            "NAND 只提供三种原语：页读、页编程、块擦除；它不管纠错、不管坏块、也不管地址映射。",
            fontsize=8.6, color="#333333")
    ax.text(0.3, 0.5,
            "可靠性（ECC、读重试、坏块表）、寿命（磨损均衡、GC）与性能（多 Plane / 多 Die 并行）都由控制器与固件实现。",
            fontsize=8.6, color="#333333")

    fig.tight_layout()
    return save(fig, "4.37.3", "nand-ssd-controller", output_dir)


def _prog_throughput(output_dir: Path | None) -> Path:
    """4.4 编程吞吐：16 KiB / 600 us = 27.3 MB/s，以及多平面/多 Die 并行倍数。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8, width_ratios=[1.15, 1.0])

    t = np.linspace(200, 1200, 400)
    tp = 16.0 * 1024 / (t * 1e-6) / 1e6
    ax1.plot(t, tp, color=PRIMARY, lw=2.0, label="吞吐 = 16 KiB / $t_{PROG}$")
    ax1.plot([600], [27.3], "o", color=SECONDARY, ms=7)
    ax1.annotate("600 $\\mu$s：16 KiB / 600 $\\mu$s\n$\\approx$ 27.3 MB/s",
                 xy=(600, 27.3), xytext=(690, 52), fontsize=8.4, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(200, 1200)
    ax1.set_ylim(0, 90)
    ax1.set_xlabel("页编程时间 $t_{PROG}$ ($\\mu$s)")
    ax1.set_ylabel("单平面吞吐 (MB/s)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.2)
    ax1.set_title("(a) 页越大、编得越快，吞吐越高", fontsize=9.6)

    labels = ["1 平面", "2 平面", "4 平面", "4 平面\n$\\times$4 Die"]
    vals = [27.3, 54.6, 109.2, 436.9]
    ax2.bar(range(4), vals, width=0.62,
            color=["#CFE3F2", "#9CC8E4", "#5FA6D4", "#F6D98F"],
            edgecolor=[PRIMARY, PRIMARY, PRIMARY, SECONDARY])
    for i, v in enumerate(vals):
        ax2.text(i, v + 12, ("%.0f" % v) if v >= 100 else ("%.1f" % v), ha="center",
                 va="bottom", fontsize=8.2, color="#333333")
    ax2.set_xticks(range(4), labels, fontsize=8.2)
    ax2.set_ylim(0, 520)
    ax2.set_ylabel("总吞吐 (MB/s)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 并行度按倍数叠加（理想线性）", fontsize=9.6)
    ax2.set_xlabel("理想叠加值；实际受通道带宽、ECC 与调度限制", fontsize=8.2)

    return save(fig, "4.37.3", "nand-prog-throughput", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _operations(output_dir),
        _chip_floorplan(output_dir),
        _stack_3d(output_dir),
        _address_map(output_dir),
        _page_read_walk(output_dir),
        _tlc_p5_walk(output_dir),
        _disturb_drift(output_dir),
        _gc_write_amplify(output_dir),
        _ssd_controller(output_dir),
        _prog_throughput(output_dir),
    ]
