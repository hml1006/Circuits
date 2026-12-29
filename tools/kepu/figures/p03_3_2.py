"""3.2 逻辑代数基础：三变量卡诺图与化简流程。"""

from pathlib import Path

from matplotlib.patches import FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.2"]


def _kmap_and_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.0, 4.4), gridspec_kw={"width_ratios": [1.15, 1]}
    )

    # 左：Y = Σm(0,1,2,3,5,7) 的三变量卡诺图。
    ax1.set_xlim(-0.9, 4.5)
    ax1.set_ylim(-0.9, 2.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title(r"三变量卡诺图：$Y=\sum m(0,1,2,3,5,7)$", fontsize=12.5, pad=8)

    cols = ["00", "01", "11", "10"]
    rows = ["A=0", "A=1"]
    values = [
        ["1", "1", "1", "1"],
        ["0", "1", "1", "0"],
    ]
    for j, label in enumerate(cols):
        ax1.text(j + 0.5, 2.18, "BC=" + label, ha="center", fontsize=10)
    for i, label in enumerate(rows):
        ax1.text(-0.12, 1.5 - i, label, ha="right", va="center", fontsize=10)

    for i in range(2):
        for j in range(4):
            rect = plt.Rectangle(
                (j, 1 - i), 1, 1, facecolor="white", edgecolor=OKABE_ITO["grey"]
            )
            ax1.add_patch(rect)
            ax1.text(
                j + 0.5,
                1.5 - i,
                values[i][j],
                ha="center",
                va="center",
                fontsize=13,
                color=PRIMARY if values[i][j] == "1" else OKABE_ITO["grey"],
            )

    # A=0 整行：\bar A
    ax1.add_patch(
        plt.Rectangle(
            (-0.04, 0.96), 4.08, 1.08, fill=False, edgecolor=ACCENT, linewidth=2.4
        )
    )
    ax1.text(2.0, 2.56, r"圈整行 → $\overline{A}$", ha="center", fontsize=10.5, color=ACCENT)

    # BC=01 与 BC=11 两列：C=1
    for j in (1, 2):
        ax1.add_patch(
            plt.Rectangle(
                (j + 0.08, -0.12), 0.84, 2.24, fill=False, edgecolor=SECONDARY, linewidth=2.4
            )
        )
    ax1.text(2.0, -0.42, r"圈两列 → $C$", ha="center", fontsize=10.5, color=SECONDARY)
    ax1.text(
        2.0,
        -0.72,
        r"结果：$Y=\overline{A}+C$",
        ha="center",
        fontsize=11,
        color=OKABE_ITO["black"],
    )

    # 右：化简流程框图。
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("卡诺图化简流程", fontsize=12.5, pad=8)

    steps = [
        ("真值表 / 最小项", PRIMARY),
        ("按格雷码填入卡诺图", PRIMARY),
        ("圈 2^k 个相邻的 1", ACCENT),
        ("每个圈写一个乘积项", ACCENT),
        ("相加得到最简与或式", SECONDARY),
    ]
    top, height, gap = 8.6, 1.15, 0.48
    for k, (text, color) in enumerate(steps):
        y = top - k * (height + gap)
        box = FancyBboxPatch(
            (0.8, y - height),
            8.4,
            height,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor="white",
            edgecolor=color,
            linewidth=1.8,
        )
        ax2.add_patch(box)
        ax2.text(5.0, y - height / 2, text, ha="center", va="center", fontsize=10.5, color=color)
        if k < len(steps) - 1:
            ax2.annotate(
                "",
                xy=(5.0, y - height - 0.04),
                xytext=(5.0, y - height - gap + 0.04),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=1.2),
            )
    ax2.text(
        5.0,
        0.5,
        "圈越大、圈越少，乘积项越短",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    fig.tight_layout()
    return save_svg(fig, "3.2", "kmap-and-simplify", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.2）：开关/门符号/真值表、通用门、异或、规则、卡诺图等
# ---------------------------------------------------------------------------

from matplotlib.patches import Arc, Circle, PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402

from primitives import GREY, ORANGE, heatmap, panel_grid, save, timing  # noqa: E402


def _gate_and(ax, x, y, h=0.9, color=PRIMARY, bubble=False, lw=1.5, w=None):
    """与门（可选输出气泡组成与非门），返回输出端 x 坐标。"""
    w = w or h
    ax.plot([x, x], [y - h / 2, y + h / 2], color=color, lw=lw)
    ax.plot([x, x + w / 2], [y + h / 2, y + h / 2], color=color, lw=lw)
    ax.plot([x, x + w / 2], [y - h / 2, y - h / 2], color=color, lw=lw)
    ax.add_patch(Arc((x + w / 2, y), w, h, theta1=-90, theta2=90, color=color, lw=lw))
    ox = x + w
    if bubble:
        ax.add_patch(Circle((ox + 0.1, y), 0.1, facecolor="white", edgecolor=color, lw=lw))
        ox += 0.2
    return ox


def _gate_or(ax, x, y, h=0.9, w=None, color=PRIMARY, bubble=False, xor=False, lw=1.5):
    """或门（xor=True 画异或门的双弧线，bubble=True 画或非门），返回输出端 x 坐标。"""
    w = w or h * 1.15
    verts = [
        (x, y + h / 2), (x + 0.35 * w, y), (x, y - h / 2),
        (x + 0.55 * w, y - h / 2), (x + w, y),
        (x + 0.55 * w, y + h / 2), (x, y + h / 2),
    ]
    codes = [
        MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3, MplPath.CURVE3,
        MplPath.CURVE3, MplPath.CURVE3, MplPath.CURVE3,
    ]
    ax.add_patch(PathPatch(MplPath(verts, codes), facecolor="white", edgecolor=color, lw=lw))
    if xor:
        verts2 = [(x - 0.12, y + h / 2), (x - 0.12 + 0.35 * w, y), (x - 0.12, y - h / 2)]
        ax.add_patch(PathPatch(MplPath(verts2, [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3]),
                               facecolor="none", edgecolor=color, lw=lw))
    ox = x + w
    if bubble:
        ax.add_patch(Circle((ox + 0.1, y), 0.1, facecolor="white", edgecolor=color, lw=lw))
        ox += 0.2
    return ox


def _gate_not(ax, x, y, h=0.8, color=PRIMARY, lw=1.5):
    """非门（三角 + 输出气泡），返回输出端 x 坐标。"""
    ax.plot([x, x], [y - h / 2, y + h / 2], color=color, lw=lw)
    ax.plot([x, x + 0.75 * h], [y + h / 2, y], color=color, lw=lw)
    ax.plot([x, x + 0.75 * h], [y - h / 2, y], color=color, lw=lw)
    ax.add_patch(Circle((x + 0.85 * h, y), 0.1, facecolor="white", edgecolor=color, lw=lw))
    return x + 0.95 * h


def _box(ax, x, y, w, h, edge, text, fontsize=10, face="white", color=None, lw=1.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                                facecolor=face, edgecolor=edge, linewidth=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=color or edge)


def _cell_table(ax, x0, y_top, rows, col_ws, row_h, fills=None, colors=None, fontsize=9.5):
    """画带表头的简单表格，fills/colors 为 {(行, 列): 颜色}。"""
    for r, row in enumerate(rows):
        x = x0
        for c, val in enumerate(row):
            w = col_ws[c]
            y = y_top - (r + 1) * row_h
            fc = "#F2F2F2" if r == 0 else "white"
            if fills and (r, c) in fills:
                fc = fills[(r, c)]
            ax.add_patch(Rectangle((x, y), w, row_h, facecolor=fc, edgecolor="#555555", lw=0.7))
            tc = "#000000"
            if colors and (r, c) in colors:
                tc = colors[(r, c)]
            ax.text(x + w / 2, y + row_h / 2, val, ha="center", va="center",
                    fontsize=fontsize, color=tc)
            x += w
    return y_top - len(rows) * row_h


def _kmap3(ax, values, colors=None, show_index=True, x0=0.0, y0=0.0, cell=1.0, fontsize=13):
    """三变量卡诺图：行 A=0/1，列 BC 按格雷码 00、01、11、10。"""
    idx = [["m0", "m1", "m3", "m2"], ["m4", "m5", "m7", "m6"]]
    cols = ["BC=00", "BC=01", "BC=11", "BC=10"]
    for j, lab in enumerate(cols):
        ax.text(x0 + (j + 0.5) * cell, y0 + 2 * cell + 0.28, lab, ha="center", va="bottom", fontsize=9)
    for i, lab in enumerate(["A=0", "A=1"]):
        ax.text(x0 - 0.12, y0 + (1.5 - i) * cell, lab, ha="right", va="center", fontsize=9.5)
    for i in range(2):
        for j in range(4):
            x = x0 + j * cell
            y = y0 + (1 - i) * cell
            ax.add_patch(Rectangle((x, y), cell, cell, facecolor="white", edgecolor="#666666", lw=0.9))
            tc = "#000000"
            if colors and colors[i][j]:
                tc = colors[i][j]
            ax.text(x + 0.5 * cell, y + 0.5 * cell, values[i][j], ha="center", va="center",
                    fontsize=fontsize, color=tc)
            if show_index:
                ax.text(x + 0.93 * cell, y + 0.12 * cell, "$" + idx[i][j] + "$",
                        ha="right", va="bottom", fontsize=7.5, color="#777777")


def _switch_circuit(ax, kind, color):
    """在 (0..10, 8..12) 区域画串联/并联/常闭开关灯电路。"""
    black = OKABE_ITO["black"]

    def wire(pts):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=black, lw=1.3)

    def switch(x1, x2, y, label, label_xy):
        ax.plot([x1, x2], [y, y], "o", color=black, ms=4)
        ax.plot([x1, x2 - 0.1], [y, y + 0.32], color=color, lw=1.8)
        ax.text(label_xy[0], label_xy[1], label, ha="center", va="bottom", fontsize=10.5, color=color)

    def battery(x, y):
        ax.plot([x - 0.22, x + 0.22], [y, y], color=black, lw=2.0)
        ax.plot([x - 0.12, x + 0.12], [y + 0.14, y + 0.14], color=black, lw=1.4)

    def lamp(x, y):
        ax.add_patch(Circle((x, y), 0.32, facecolor="white", edgecolor=color, lw=1.5))
        ax.plot([x - 0.2, x + 0.2], [y - 0.2, y + 0.2], color=color, lw=1.1)
        ax.plot([x - 0.2, x + 0.2], [y + 0.2, y - 0.2], color=color, lw=1.1)

    if kind == "and":
        wire([(1.2, 8.7), (1.2, 9.7)])
        battery(1.2, 9.8)
        wire([(1.2, 9.95), (1.2, 11.0), (2.3, 11.0)])
        switch(2.3, 3.1, 11.0, "A", (2.7, 11.42))
        wire([(3.1, 11.0), (4.5, 11.0)])
        switch(4.5, 5.3, 11.0, "B", (4.9, 11.42))
        wire([(5.3, 11.0), (6.98, 11.0)])
        lamp(7.3, 11.0)
        ax.text(7.3, 11.45, "灯", ha="center", va="bottom", fontsize=9, color=color)
        wire([(7.62, 11.0), (8.8, 11.0), (8.8, 8.7), (1.2, 8.7)])
        ax.text(5.0, 8.25, "A、B 都闭合，灯才亮", ha="center", fontsize=8.8, color="#555555")
    elif kind == "or":
        wire([(1.0, 8.8), (1.0, 10.3)])
        battery(1.0, 10.4)
        wire([(1.0, 10.55), (1.0, 11.2), (2.3, 11.2)])
        wire([(2.3, 11.2), (2.3, 9.6), (3.3, 9.6)])
        wire([(2.3, 11.2), (3.3, 11.2)])
        switch(3.3, 4.1, 11.2, "A", (3.7, 11.62))
        switch(3.3, 4.1, 9.6, "B", (3.7, 9.05))
        wire([(4.1, 11.2), (6.5, 11.2)])
        wire([(4.1, 9.6), (6.5, 9.6), (6.5, 11.2)])
        wire([(6.5, 11.2), (8.6, 11.2), (8.6, 10.82)])
        lamp(8.6, 10.5)
        ax.text(9.05, 10.5, "灯", ha="left", va="center", fontsize=9, color=color)
        wire([(8.6, 10.18), (8.6, 8.8), (1.0, 8.8)])
        ax.text(5.0, 8.25, "A、B 任一闭合，灯就亮", ha="center", fontsize=8.8, color="#555555")
    else:
        wire([(1.2, 8.7), (1.2, 9.7)])
        battery(1.2, 9.8)
        wire([(1.2, 9.95), (1.2, 11.0), (3.5, 11.0)])
        # 常闭按钮：两触点由横杆短接，按下 A 后断开
        ax.plot([3.5, 5.5], [11.0, 11.0], "o", color=black, ms=4)
        ax.plot([3.5, 3.5], [11.0, 11.22], color=color, lw=1.8)
        ax.plot([5.5, 5.5], [11.0, 11.22], color=color, lw=1.8)
        ax.plot([3.5, 5.5], [11.22, 11.22], color=color, lw=1.8)
        ax.plot([4.5, 4.5], [11.22, 11.72], color=black, lw=1.4)
        ax.plot([4.1, 4.9], [11.75, 11.75], color=black, lw=1.8)
        ax.text(4.5, 11.9, "A", ha="center", va="bottom", fontsize=10.5, color=color)
        wire([(5.5, 11.0), (6.98, 11.0)])
        lamp(7.3, 11.0)
        ax.text(7.3, 11.45, "灯", ha="center", va="bottom", fontsize=9, color=color)
        wire([(7.62, 11.0), (8.8, 11.0), (8.8, 8.7), (1.2, 8.7)])
        ax.text(5.0, 8.25, "A=0 闭合灯亮；A=1 按下断开灯灭", ha="center", fontsize=8.8, color="#555555")


def _switch_gate_table(output_dir: Path | None) -> Path:
    """与/或/非三联图：开关电路、门符号、真值表一一对应。"""
    fig, axes = panel_grid(3, width=3.5, height=4.3)
    specs = [
        ("and", "与（AND）：开关串联", PRIMARY, r"$Y=A\cdot B$",
         [["A", "B", "Y"], ["0", "0", "0"], ["0", "1", "0"], ["1", "0", "0"], ["1", "1", "1"]],
         {(4, 0): "#E8F5EE", (4, 1): "#E8F5EE", (4, 2): "#E8F5EE"}, {(4, 2): ACCENT}),
        ("or", "或（OR）：开关并联", SECONDARY, r"$Y=A+B$",
         [["A", "B", "Y"], ["0", "0", "0"], ["0", "1", "1"], ["1", "0", "1"], ["1", "1", "1"]],
         {(r, c): "#FDEEE6" for r in (2, 3, 4) for c in (0, 1, 2)},
         {(r, 2): SECONDARY for r in (2, 3, 4)}),
        ("not", "非（NOT）：常闭开关反相", ACCENT, r"$Y=\overline{A}$",
         [["A", "Y"], ["0", "1"], ["1", "0"]],
         {(1, 0): "#E8F5EE", (1, 1): "#E8F5EE"}, {(1, 1): ACCENT}),
    ]
    for ax, (kind, title, color, formula, rows, fills, colors) in zip(axes, specs):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12.2)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10.5, pad=4)
        _switch_circuit(ax, kind, color)
        black = OKABE_ITO["black"]
        if kind == "and":
            ax.plot([1.0, 3.0], [6.65, 6.65], color=black, lw=1.3)
            ax.plot([1.0, 3.0], [5.95, 5.95], color=black, lw=1.3)
            ax.text(0.85, 6.65, "A", ha="right", va="center", fontsize=10)
            ax.text(0.85, 5.95, "B", ha="right", va="center", fontsize=10)
            ox = _gate_and(ax, 3.0, 6.3, h=1.4, color=color)
        elif kind == "or":
            ax.plot([1.0, 3.15], [6.65, 6.65], color=black, lw=1.3)
            ax.plot([1.0, 3.15], [5.95, 5.95], color=black, lw=1.3)
            ax.text(0.85, 6.65, "A", ha="right", va="center", fontsize=10)
            ax.text(0.85, 5.95, "B", ha="right", va="center", fontsize=10)
            ox = _gate_or(ax, 3.0, 6.3, h=1.4, color=color)
        else:
            ax.plot([1.0, 3.0], [6.3, 6.3], color=black, lw=1.3)
            ax.text(0.85, 6.3, "A", ha="right", va="center", fontsize=10)
            ox = _gate_not(ax, 3.0, 6.3, h=1.4, color=color)
        ax.plot([ox, 7.9], [6.3, 6.3], color=black, lw=1.3)
        ax.text(8.05, 6.3, "Y", ha="left", va="center", fontsize=10)
        ax.text(5.0, 5.25, formula, ha="center", fontsize=11.5, color=color)
        ncol = len(rows[0])
        col_w = 1.4 if ncol == 3 else 1.5
        x0 = 5.0 - col_w * ncol / 2
        y_top = 4.35 - (5 - len(rows)) * 0.62 / 2
        _cell_table(ax, x0, y_top, rows, [col_w] * ncol, 0.62, fills=fills, colors=colors)
    return save(fig, "3.2", "switch-gate-table", output_dir)


def _compound_overview(output_dir: Path | None) -> Path:
    """六种基本/复合运算的真值表对照：绿色格就是输出为 1 的行。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    rows = [
        r"与  $Y=A\cdot B$", r"或  $Y=A+B$", r"与非  $Y=\overline{A\cdot B}$",
        r"或非  $Y=\overline{A+B}$", r"异或  $Y=A\oplus B$", r"同或  $Y=A\odot B$",
    ]
    cols = [r"$AB=00$", r"$AB=01$", r"$AB=10$", r"$AB=11$"]
    outs = [[0, 0, 0, 1], [0, 1, 1, 1], [1, 1, 1, 0], [1, 0, 0, 0], [0, 1, 1, 0], [1, 0, 0, 1]]
    texts = [[str(v) for v in row] for row in outs]
    colors = []
    for row in outs:
        for v in row:
            colors.append("#BFE3CF" if v else "#F4F4F4")
    heatmap(ax, outs, rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=12)
    ax.tick_params(axis="both", length=0)
    ax.set_xlabel("输入组合（A、B 的四种取值）\n与非/或非 = 先与/或再整体翻面；异或 = 不同；同或 = 相同", fontsize=9)
    ax.set_title("六种基本与复合运算：绿色格就是输出为 1 的行", fontsize=10.5)
    return save(fig, "3.2", "compound-ops-overview", output_dir)


def _nand_universal(output_dir: Path | None) -> Path:
    """只用与非门搭出非、与、或、异或，说明“通用门”。"""
    fig, axes = panel_grid(4, ncols=2, width=4.6, height=3.3)
    black = OKABE_ITO["black"]

    def wire(ax, pts):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=black, lw=1.3)

    def setup(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.5)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10.5)

    # 非
    ax = axes[0]
    setup(ax, "非：1 个与非门")
    ax.text(0.4, 3.3, "A", ha="right", va="center", fontsize=11)
    wire(ax, [(0.55, 3.3), (1.8, 3.3)])
    ax.plot([1.8, 1.8], [2.975, 3.625], color=black, lw=1.3)
    wire(ax, [(1.8, 3.625), (2.6, 3.625)])
    wire(ax, [(1.8, 2.975), (2.6, 2.975)])
    ax.plot([1.8], [3.3], "o", color=black, ms=4)
    ox = _gate_and(ax, 2.6, 3.3, h=1.3, bubble=True)
    wire(ax, [(ox, 3.3), (6.6, 3.3)])
    ax.text(6.75, 3.3, "Y", ha="left", va="center", fontsize=11)
    ax.text(5.0, 1.2, r"$Y=\overline{A\cdot A}=\overline{A}$", ha="center", fontsize=11)

    # 与
    ax = axes[1]
    setup(ax, "与：2 个与非门")
    ax.text(0.4, 4.6, "A", ha="right", va="center", fontsize=11)
    ax.text(0.4, 2.4, "B", ha="right", va="center", fontsize=11)
    wire(ax, [(0.55, 4.6), (1.2, 4.6), (1.2, 3.875), (2.0, 3.875)])
    wire(ax, [(0.55, 2.4), (1.2, 2.4), (1.2, 3.325), (2.0, 3.325)])
    ox1 = _gate_and(ax, 2.0, 3.6, h=1.1, bubble=True)
    wire(ax, [(ox1, 3.6), (4.0, 3.6)])
    ax.plot([4.0, 4.0], [3.325, 3.875], color=black, lw=1.3)
    wire(ax, [(4.0, 3.875), (4.7, 3.875)])
    wire(ax, [(4.0, 3.325), (4.7, 3.325)])
    ox2 = _gate_and(ax, 4.7, 3.6, h=1.1, bubble=True)
    wire(ax, [(ox2, 3.6), (7.6, 3.6)])
    ax.text(7.75, 3.6, "Y", ha="left", va="center", fontsize=11)
    ax.text(5.0, 1.3, r"$Y=\overline{\overline{A\cdot B}}=A\cdot B$", ha="center", fontsize=11)

    # 或
    ax = axes[2]
    setup(ax, "或：3 个与非门")
    ax.text(0.4, 5.6, "A", ha="right", va="center", fontsize=11)
    ax.text(0.4, 1.6, "B", ha="right", va="center", fontsize=11)
    wire(ax, [(0.55, 5.6), (1.2, 5.6)])
    ax.plot([1.2, 1.2], [5.35, 5.85], color=black, lw=1.3)
    wire(ax, [(1.2, 5.85), (1.6, 5.85)])
    wire(ax, [(1.2, 5.35), (1.6, 5.35)])
    ox1 = _gate_and(ax, 1.6, 5.6, h=1.0, bubble=True)
    wire(ax, [(0.55, 1.6), (1.2, 1.6)])
    ax.plot([1.2, 1.2], [1.35, 1.85], color=black, lw=1.3)
    wire(ax, [(1.2, 1.85), (1.6, 1.85)])
    wire(ax, [(1.2, 1.35), (1.6, 1.35)])
    ox2 = _gate_and(ax, 1.6, 1.6, h=1.0, bubble=True)
    wire(ax, [(ox1, 5.6), (4.2, 5.6), (4.2, 3.875), (5.2, 3.875)])
    wire(ax, [(ox2, 1.6), (4.2, 1.6), (4.2, 3.325), (5.2, 3.325)])
    ox3 = _gate_and(ax, 5.2, 3.6, h=1.1, bubble=True)
    wire(ax, [(ox3, 3.6), (8.0, 3.6)])
    ax.text(8.15, 3.6, "Y", ha="left", va="center", fontsize=11)
    ax.text(5.0, 0.4, r"$Y=\overline{\overline{A}\cdot\overline{B}}=A+B$", ha="center", fontsize=11)

    # 异或
    ax = axes[3]
    setup(ax, "异或：4 个与非门")
    ax.text(0.3, 4.85, "A", ha="right", va="center", fontsize=11)
    ax.text(0.3, 1.65, "B", ha="right", va="center", fontsize=11)
    wire(ax, [(0.45, 4.85), (5.0, 4.85)])
    ax.plot([1.4], [4.85], "o", color=black, ms=4)
    wire(ax, [(1.4, 4.85), (1.4, 3.45), (2.3, 3.45)])
    wire(ax, [(0.45, 1.65), (5.0, 1.65)])
    ax.plot([1.4], [1.65], "o", color=black, ms=4)
    wire(ax, [(1.4, 1.65), (1.4, 2.95), (2.3, 2.95)])
    ox1 = _gate_and(ax, 2.3, 3.2, h=1.0, bubble=True)
    wire(ax, [(ox1, 3.2), (4.1, 3.2)])
    ax.plot([4.1], [3.2], "o", color=black, ms=4)
    wire(ax, [(4.1, 3.2), (4.1, 4.35), (5.0, 4.35)])
    wire(ax, [(4.1, 3.2), (4.1, 2.15), (5.0, 2.15)])
    ox2 = _gate_and(ax, 5.0, 4.6, h=1.0, bubble=True)
    ox3 = _gate_and(ax, 5.0, 1.9, h=1.0, bubble=True)
    wire(ax, [(ox2, 4.6), (6.8, 4.6), (6.8, 3.45), (7.4, 3.45)])
    wire(ax, [(ox3, 1.9), (6.8, 1.9), (6.8, 2.95), (7.4, 2.95)])
    ox4 = _gate_and(ax, 7.4, 3.2, h=1.0, bubble=True)
    wire(ax, [(ox4, 3.2), (9.3, 3.2)])
    ax.text(9.45, 3.2, "Y", ha="left", va="center", fontsize=11)
    ax.text(5.0, 0.4, r"$Y=A\oplus B$", ha="center", fontsize=11)
    return save(fig, "3.2", "nand-universal", output_dir)


def _xor_controlled_invert(output_dir: Path | None) -> Path:
    """异或门与真值表，以及 A⊕0=A 直通、A⊕1=Ā 可控反相的波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.7, width_ratios=[1, 1.35])
    black = OKABE_ITO["black"]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("异或门与真值表", fontsize=10.5)
    ax1.text(0.85, 7.925, "A", ha="right", va="center", fontsize=11)
    ax1.text(0.85, 7.275, "B", ha="right", va="center", fontsize=11)
    ax1.plot([1.0, 3.25], [7.925, 7.925], color=black, lw=1.3)
    ax1.plot([1.0, 3.25], [7.275, 7.275], color=black, lw=1.3)
    ox = _gate_or(ax1, 3.0, 7.6, h=1.3, color=PRIMARY, xor=True)
    ax1.plot([ox, 6.9], [7.6, 7.6], color=black, lw=1.3)
    ax1.text(7.05, 7.6, "Y", ha="left", va="center", fontsize=11)
    ax1.text(5.0, 5.95, r"$Y=A\oplus B=\overline{A}B+A\overline{B}$", ha="center", fontsize=11)
    rows = [["A", "B", "Y"], ["0", "0", "0"], ["0", "1", "1"], ["1", "0", "1"], ["1", "1", "0"]]
    fills = {(r, c): "#E8F5EE" for r in (2, 3) for c in range(3)}
    colors = {(2, 2): ACCENT, (3, 2): ACCENT}
    _cell_table(ax1, 2.6, 4.9, rows, [1.45, 1.45, 1.45], 0.62, fills=fills, colors=colors, fontsize=10)
    ax1.text(5.0, 1.0, "Y=1 的两行：A 与 B 不同", ha="center", fontsize=9, color=GREY)

    seq_a = [0, 1, 0, 1, 1, 0, 1, 0]
    rows_t = [
        {"name": "$A$", "kind": "levels", "levels": [(i, i + 1, v) for i, v in enumerate(seq_a)]},
        {"name": "$Y$（B=0）", "kind": "levels", "levels": [(i, i + 1, v) for i, v in enumerate(seq_a)]},
        {"name": "$Y$（B=1）", "kind": "levels", "levels": [(i, i + 1, 1 - v) for i, v in enumerate(seq_a)]},
    ]
    phases = [(0, 4, r"B=0：直通 $Y=A$"), (4, 8, r"B=1：反相 $Y=\overline{A}$")]
    timing(ax2, rows_t, phases=phases)
    ax2.set_title("B 控制输出：0 直通、1 反相", fontsize=10.5)
    return save(fig, "3.2", "xor-controlled-invert", output_dir)


def _inversion_duality(output_dir: Path | None) -> Path:
    """同一函数 Y=AB+C̄ 的反演与对偶逐步对照，标出变量是否取反。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    def box(x, y, w, h, edge, lines, sizes=(11.5, 8.5)):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.15",
                                    facecolor="white", edgecolor=edge, linewidth=1.6))
        if len(lines) == 1:
            ax.text(x + w / 2, y + h / 2, lines[0], ha="center", va="center",
                    fontsize=sizes[0], color=edge)
        else:
            ax.text(x + w / 2, y + h * 0.66, lines[0], ha="center", va="center",
                    fontsize=sizes[0], color=edge)
            ax.text(x + w / 2, y + h * 0.28, lines[1], ha="center", va="center",
                    fontsize=sizes[1], color="#333333")

    ax.text(1.95, 7.72, "原函数", ha="center", fontsize=10, color="#333333")
    box(0.3, 6.3, 3.3, 1.1, PRIMARY, [r"$Y=A\cdot B+\overline{C}$"], sizes=(13,))
    box(4.3, 6.1, 4.0, 1.5, GREY, [
        r"第一步：$(A+B)\cdot\overline{C}$",
        r"$\cdot$ 与 $+$ 互换，$0$ 与 $1$ 互换，变量先不动",
    ], sizes=(11.5, 8.5))
    ax.text(6.3, 7.9, "反演与对偶的第一步完全相同", ha="center", fontsize=9, color=GREY)
    ax.annotate("", xy=(4.3, 6.85), xytext=(3.6, 6.85),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.plot([6.3, 6.3], [6.1, 5.6], color=GREY, lw=1.3)
    ax.plot([3.0, 9.6], [5.6, 5.6], color=GREY, lw=1.3)
    ax.annotate("", xy=(3.0, 5.1), xytext=(3.0, 5.6),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.annotate("", xy=(9.6, 5.1), xytext=(9.6, 5.6),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.text(6.3, 5.68, "第二步开始分叉", ha="center", va="bottom", fontsize=8.5, color=GREY,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    box(0.6, 3.6, 4.8, 1.5, ACCENT, [
        r"反演：$(\overline{A}+\overline{B})\cdot C$",
        "第二步：每个变量都取反，0/1 不变",
    ], sizes=(11.5, 9))
    box(6.6, 3.6, 5.0, 1.5, SECONDARY, [
        r"对偶：$(A+B)\cdot\overline{C}$",
        "第二步：变量保持不变",
    ], sizes=(11.5, 9))
    ax.annotate("", xy=(3.0, 2.85), xytext=(3.0, 3.6),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.annotate("", xy=(9.6, 2.85), xytext=(9.6, 3.6),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    box(0.6, 1.75, 4.8, 1.1, ACCENT, [r"$\overline{Y}=(\overline{A}+\overline{B})\cdot C$"], sizes=(12.5,))
    box(6.6, 1.75, 5.0, 1.1, SECONDARY, [r"$Y^{D}=(A+B)\cdot\overline{C}$"], sizes=(12.5,))
    ax.text(6.0, 0.9, "两者只差“变量是否取反”：对偶式里每个变量取反，就得到反函数。",
            ha="center", fontsize=9.5)
    ax.text(6.0, 0.25, "注意：交换运算后要按原运算顺序补括号，否则结果会错。",
            ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.2", "inversion-duality", output_dir)


def _truth_table_minterm(output_dir: Path | None) -> Path:
    """三变量真值表：每行标注 m_i 与 M_i，Y=1 行相加得 Σm，Y=0 行相乘得 ΠM。"""
    fig, (ax,) = panel_grid(1, width=10.8, height=5.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("三变量真值表：Y=1 的行相加得最小项之和，Y=0 的行相乘得最大项之积",
                 fontsize=11, pad=6)
    col_ws = [0.62, 0.62, 0.62, 0.62, 1.1, 1.1]
    x0, y_top, row_h = 0.35, 9.25, 0.86
    ones = {0, 1, 2, 3, 5, 7}
    rows = [["A", "B", "C", "Y", "最小项", "最大项"]]
    fills, colors = {}, {}
    for i in range(8):
        a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
        yv = 1 if i in ones else 0
        rows.append([str(a), str(b), str(c), str(yv), f"$m_{i}$", f"$M_{i}$"])
        r = i + 1
        fill = "#E8F5EE" if yv else "#FDEEE6"
        for col in range(6):
            fills[(r, col)] = fill
        colors[(r, 3)] = ACCENT if yv else SECONDARY
        colors[(r, 4)] = ACCENT if yv else GREY
        colors[(r, 5)] = GREY if yv else SECONDARY
    _cell_table(ax, x0, y_top, rows, col_ws, row_h, fills=fills, colors=colors, fontsize=10)

    def rbox(x, y, w, h, edge, title, lines):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                                    facecolor="white", edgecolor=edge, linewidth=1.6))
        ax.text(x + 0.2, y + h - 0.35, title, ha="left", va="center", fontsize=10.5, color=edge)
        yy = y + h - 0.95
        for line, fs in lines:
            ax.text(x + 0.2, yy, line, ha="left", va="center", fontsize=fs, color="#000000")
            yy -= 0.52 if fs >= 10 else 0.44

    rbox(5.9, 6.3, 5.9, 3.0, ACCENT, "Y=1 的 6 行：最小项相加", [
        (r"$Y=\sum m(0,1,2,3,5,7)$", 11),
        (r"$=m_0+m_1+m_2+m_3+m_5+m_7$", 10),
        (r"$m_5=A\cdot\overline{B}\cdot C$（取 1 写原变量，取 0 写反变量）", 8.5),
    ])
    rbox(5.9, 3.0, 5.9, 3.0, SECONDARY, "Y=0 的 2 行：最大项相乘", [
        (r"$Y=\prod M(4,6)=M_4\cdot M_6$", 11),
        (r"$M_4=\overline{A}+B+C$（取 0 写原变量，取 1 写反变量）", 8.5),
        (r"$M_6=\overline{A}+\overline{B}+C$", 10),
    ])
    ax.text(8.85, 1.85, r"两种写法描述同一张表：$\sum m(0,1,2,3,5,7)=\prod M(4,6)$",
            ha="center", fontsize=9.5, color="#333333")
    ax.text(8.85, 1.15, "Y=1 的行用最小项相加；Y=0 的行用最大项相乘",
            ha="center", fontsize=9, color=GREY)
    return save(fig, "3.2", "truth-table-minterm", output_dir)


def _kmap_layouts(output_dir: Path | None) -> Path:
    """二变量与三变量卡诺图的格子编号（替换正文 ASCII 示意图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.9, width_ratios=[0.85, 1.3])
    # 二变量
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 8)
    ax1.axis("off")
    ax1.set_title("二变量卡诺图", fontsize=10.5)
    x0, y0, cell = 2.2, 2.2, 1.7
    for j, lab in enumerate(["B=0", "B=1"]):
        ax1.text(x0 + (j + 0.5) * cell, y0 + 2 * cell + 0.25, lab, ha="center", va="bottom", fontsize=10)
    for i, lab in enumerate(["A=0", "A=1"]):
        ax1.text(x0 - 0.15, y0 + (1.5 - i) * cell, lab, ha="right", va="center", fontsize=10)
    vals2 = [["$m_0$", "$m_1$"], ["$m_2$", "$m_3$"]]
    for i in range(2):
        for j in range(2):
            x = x0 + j * cell
            y = y0 + (1 - i) * cell
            ax1.add_patch(Rectangle((x, y), cell, cell, facecolor="white", edgecolor="#666666", lw=0.9))
            ax1.text(x + 0.5 * cell, y + 0.5 * cell, vals2[i][j], ha="center", va="center", fontsize=12.5)
    ax1.text(3.9, 1.2, "相邻格只差一个变量（A 或 B）", ha="center", fontsize=8.8, color="#555555")
    ax1.text(3.9, 0.5, "下标 = 行号 x 2 + 列号", ha="center", fontsize=8.8, color="#555555")

    # 三变量
    ax2.set_xlim(0, 11.5)
    ax2.set_ylim(0, 8)
    ax2.axis("off")
    ax2.set_title("三变量卡诺图", fontsize=10.5)
    vals3 = [
        ["$m_0$", "$m_1$", "$m_3$", "$m_2$"],
        ["$m_4$", "$m_5$", "$m_7$", "$m_6$"],
    ]
    _kmap3(ax2, vals3, show_index=False, x0=1.9, y0=1.5, cell=2.0, fontsize=12.5)
    ax2.text(5.9, 0.85, "列按格雷码 00、01、11、10 排列：相邻列只变一位", ha="center", fontsize=8.8, color="#555555")
    ax2.text(5.9, 0.3, "左右两端（BC=00 与 BC=10）也相邻；上下两行（A=0 与 A=1）相邻",
             ha="center", fontsize=8.8, color="#555555")
    return save(fig, "3.2", "kmap-layouts", output_dir)


def _three_views(output_dir: Path | None) -> Path:
    """同一函数 Y=ĀC+AB 的真值表、表达式、逻辑图三视图对应。"""
    fig, axes = panel_grid(3, width=3.6, height=4.3, width_ratios=[0.95, 0.85, 1.45])
    # ① 真值表
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("① 真值表", fontsize=10.5)
    ones = {1, 3, 6, 7}
    rows = [["A", "B", "C", "Y"]]
    fills, colors = {}, {}
    for i in range(8):
        a, b, c = (i >> 2) & 1, (i >> 1) & 1, i & 1
        yv = 1 if i in ones else 0
        rows.append([str(a), str(b), str(c), str(yv)])
        if yv:
            for col in range(4):
                fills[(i + 1, col)] = "#E8F5EE"
            colors[(i + 1, 3)] = ACCENT
    _cell_table(ax, 1.35, 8.9, rows, [1.35] * 4, 0.74, fills=fills, colors=colors, fontsize=9.5)
    ax.text(5.0, 1.3, "Y=1 的行：m1、m3、m6、m7", ha="center", fontsize=8.5, color=GREY)

    # ② 表达式
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("② 表达式", fontsize=10.5)
    _box(ax, 0.8, 6.4, 8.4, 1.5, PRIMARY, "Y=1 的行写成最小项", fontsize=9.5)
    _box(ax, 0.8, 4.5, 8.4, 1.5, PRIMARY, r"$m_1+m_3=\overline{A}C$", fontsize=11)
    _box(ax, 0.8, 3.2, 8.4, 1.1, PRIMARY, r"$m_6+m_7=AB$", fontsize=11)
    _box(ax, 0.8, 1.4, 8.4, 1.4, ACCENT, r"$Y=\overline{A}C+AB$", fontsize=13)

    # ③ 逻辑图
    ax = axes[2]
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 10.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("③ 逻辑图", fontsize=10.5)
    black = OKABE_ITO["black"]

    def wire(pts):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=black, lw=1.3)

    ax.text(0.35, 9.2, "B", ha="right", va="center", fontsize=11)
    ax.text(0.35, 8.2, "A", ha="right", va="center", fontsize=11)
    ax.text(0.35, 2.5, "C", ha="right", va="center", fontsize=11)
    wire([(0.5, 8.2), (1.4, 8.2)])
    ox_not = _gate_not(ax, 1.4, 8.2, h=0.8)
    ax.plot([0.9], [8.2], "o", color=black, ms=4)
    wire([(0.9, 8.2), (0.9, 9.0), (4.0, 9.0), (4.0, 7.75), (4.6, 7.75)])
    wire([(0.5, 9.2), (4.3, 9.2), (4.3, 7.25), (4.6, 7.25)])
    ox_and1 = _gate_and(ax, 4.6, 7.5, h=1.0)
    wire([(ox_not, 8.2), (3.1, 8.2), (3.1, 5.25), (4.6, 5.25)])
    wire([(0.5, 2.5), (4.0, 2.5), (4.0, 4.75), (4.6, 4.75)])
    ox_and2 = _gate_and(ax, 4.6, 5.0, h=1.0)
    wire([(ox_and1, 7.5), (6.3, 7.5), (6.3, 6.7), (7.35, 6.7)])
    wire([(ox_and2, 5.0), (6.6, 5.0), (6.6, 5.9), (7.35, 5.9)])
    ox_or = _gate_or(ax, 7.2, 6.3, h=1.6, w=1.5)
    wire([(ox_or, 6.3), (10.2, 6.3)])
    ax.text(10.35, 6.3, "Y", ha="left", va="center", fontsize=11)
    ax.text(1.75, 7.45, "非", ha="center", fontsize=8.5, color=GREY)
    ax.text(5.1, 6.72, "与", ha="center", fontsize=8.5, color=GREY)
    ax.text(5.1, 4.22, "与", ha="center", fontsize=8.5, color=GREY)
    ax.text(7.72, 6.3, "或", ha="center", va="center", fontsize=9.5, color=GREY)
    ax.text(5.6, 0.7, r"信号经过：非 $\to$ 与 $\to$ 或，共 3 级", ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.2", "three-views", output_dir)


def _algebra_simplify_gates(output_dir: Path | None) -> Path:
    """示例函数化简前后逻辑图并排：门数 8 -> 1，级数 3 -> 1。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.3, width_ratios=[1.15, 1])
    black = OKABE_ITO["black"]
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("化简前：4 个乘积项相加", fontsize=10.5)
    ax1.text(6.0, 9.35, r"$Y=\overline{A}B+\overline{A}B\overline{C}+A\overline{B}\overline{C}+A\overline{B}C$",
             ha="center", fontsize=9.5)
    terms = [r"$\overline{A}B$", r"$\overline{A}B\overline{C}$", r"$A\overline{B}\overline{C}$", r"$A\overline{B}C$"]
    for term, y in zip(terms, [8.4, 7.0, 5.6, 4.2]):
        ax1.text(0.35, y, term, ha="left", va="center", fontsize=9.5)
        ax1.plot([2.2, 2.5], [y, y], color=black, lw=1.2)
        ox = _gate_and(ax1, 2.5, y, h=0.7)
        ax1.plot([ox, 4.55], [y, y], color=black, lw=1.2)
        ax1.text(2.85, y + 0.48, "与", ha="center", fontsize=7.5, color=GREY)
    ox = _gate_or(ax1, 4.4, 6.3, h=4.8, w=1.5)
    ax1.plot([ox, 6.9], [6.3, 6.3], color=black, lw=1.3)
    ax1.text(7.05, 6.3, "Y", ha="left", va="center", fontsize=11)
    ax1.text(5.15, 6.3, "或", ha="center", va="center", fontsize=9, color=GREY)
    ax1.text(6.0, 2.9, "门数：3 非 + 4 与 + 1 或 = 8 个门", ha="center", fontsize=9.5)
    ax1.text(6.0, 2.0, r"级数：非 $\to$ 与 $\to$ 或，共 3 级", ha="center", fontsize=9.5)
    ax1.text(6.0, 1.1, "输入 A、B、C 先经 3 个非门得到反变量", ha="center", fontsize=8.5, color=GREY)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("化简后：1 个异或门", fontsize=10.5)
    ax2.text(0.55, 6.75, "A", ha="right", va="center", fontsize=11)
    ax2.text(0.55, 6.05, "B", ha="right", va="center", fontsize=11)
    ax2.plot([0.7, 3.25], [6.75, 6.75], color=black, lw=1.3)
    ax2.plot([0.7, 3.25], [6.05, 6.05], color=black, lw=1.3)
    ox = _gate_or(ax2, 3.0, 6.4, h=1.4, color=ACCENT, xor=True)
    ax2.plot([ox, 6.2], [6.4, 6.4], color=black, lw=1.3)
    ax2.text(6.35, 6.4, "Y", ha="left", va="center", fontsize=11)
    ax2.text(5.0, 4.95, r"$Y=\overline{A}B+A\overline{B}$", ha="center", fontsize=10.5)
    ax2.text(5.0, 3.85, "1 个异或门，1 级", ha="center", fontsize=10.5, color=ACCENT)
    ax2.text(5.0, 3.05, "若只用与/或/非展开：2 非 + 2 与 + 1 或 = 5 门，2 级", ha="center", fontsize=8.5)
    ax2.text(5.0, 1.95, r"对比：8 门 / 3 级 $\to$ 1 门 / 1 级", ha="center", fontsize=11, color=PRIMARY)
    ax2.text(5.0, 1.05, "门更少、级更浅，信号走得越快、越省电", ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.2", "algebra-simplify-gates", output_dir)


def _kmap_walkthrough(output_dir: Path | None) -> Path:
    """算一遍：用卡诺图化简 Y=Σm(0,1,2,3,5,7) 的三步走查与检查。"""
    fig, axes = panel_grid(3, width=3.7, height=4.0)
    values = [["1", "1", "1", "1"], ["0", "1", "1", "0"]]

    ax = axes[0]
    ax.set_xlim(-0.8, 4.9)
    ax.set_ylim(-1.6, 3.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(r"① 填图：$\Sigma m$ 对应的格写 1", fontsize=10)
    _kmap3(ax, values, show_index=True, x0=0.0, y0=0.0, cell=1.0, fontsize=13)
    ax.text(2.0, -0.55, r"$\Sigma m(0,1,2,3,5,7)$：这 7 格写 1", ha="center", fontsize=8.5)
    ax.text(2.0, -1.0, "其余 m4、m6 写 0", ha="center", fontsize=8.5, color="#555555")

    ax = axes[1]
    ax.set_xlim(-0.8, 4.9)
    ax.set_ylim(-1.6, 3.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("② 圈两组：每组 4 个 1", fontsize=10)
    _kmap3(ax, values, show_index=True, x0=0.0, y0=0.0, cell=1.0, fontsize=13)
    ax.add_patch(Rectangle((-0.08, 0.92), 4.16, 1.16, fill=False, edgecolor=ACCENT, lw=2.2))
    ax.add_patch(Rectangle((1.06, -0.08), 1.88, 2.16, fill=False, edgecolor=SECONDARY, lw=2.2))
    ax.text(2.0, -0.55, r"绿框：A=0 整行 $\to \overline{A}$", ha="center", fontsize=8.5, color=ACCENT)
    ax.text(2.0, -1.0, r"橙框：C=1 两列 $\to C$", ha="center", fontsize=8.5, color=SECONDARY)

    ax = axes[2]
    ax.set_xlim(-0.8, 4.9)
    ax.set_ylim(-1.6, 3.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("③ 读结果并检查", fontsize=10)
    ax.text(2.0, 1.9, r"$Y=\overline{A}+C$", ha="center", fontsize=15, color=PRIMARY)
    ax.text(2.0, 0.9, r"检查 $m_0$（000）：$\overline{A}=1$，$C=0$ $\to Y=1$", ha="center", fontsize=8.2)
    ax.text(2.0, 0.3, r"检查 $m_4$（100）：$\overline{A}=0$，$C=0$ $\to Y=0$", ha="center", fontsize=8.2)
    ax.text(2.0, -0.4, "与真值表一致；m4、m6 没有被多圈", ha="center", fontsize=8.2, color="#555555")
    ax.text(2.0, -1.0, "圈越大、圈越少，乘积项越短", ha="center", fontsize=8.2, color="#555555")
    return save(fig, "3.2", "kmap-walkthrough", output_dir)


def _dont_care_kmap(output_dir: Path | None) -> Path:
    """无关项 d：只把能扩大圈的取 1，比较 Y=ĀB̄ 与 Y=Ā 两种圈法。"""
    fig, axes = panel_grid(2, width=3.9, height=3.9)
    values = [["1", "1", "d", "d"], ["0", "0", "0", "0"]]
    dcolors = [["#000000", "#000000", ORANGE, ORANGE], [GREY, GREY, GREY, GREY]]
    specs = [
        ("把 d 当 0：只能圈 2 格", (-0.06, 0.94, 2.12, 1.12),
         r"$m_0+m_1 \to Y=\overline{A}\overline{B}$", "乘积项含 2 个变量", SECONDARY),
        ("把 d 当 1：圈整行 4 格", (-0.08, 0.94, 4.16, 1.12),
         r"$m_0+m_1+d_2+d_3 \to Y=\overline{A}$", "乘积项只含 1 个变量", ACCENT),
    ]
    for ax, (title, rect, line1, line2, edge) in zip(axes, specs):
        ax.set_xlim(-0.8, 4.9)
        ax.set_ylim(-1.5, 3.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        _kmap3(ax, values, colors=dcolors, show_index=True, x0=0.0, y0=0.0, cell=1.0, fontsize=13)
        ax.add_patch(Rectangle(rect[:2], rect[2], rect[3], fill=False, edgecolor=edge, lw=2.2))
        ax.text(2.0, -0.55, line1, ha="center", fontsize=9, color=edge)
        ax.text(2.0, -1.05, line2, ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.2", "dont-care-kmap", output_dir)


def _qm_flow(output_dir: Path | None) -> Path:
    """Q-M 化简流程与 Y=Σm(1,3,6,7) 的分组、合并、质蕴含表示例。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.7, width_ratios=[0.85, 1.2])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("Q-M 化简流程", fontsize=10.5)
    steps = [
        ("列出最小项，写成二进制", PRIMARY),
        ("按 1 的个数分组", PRIMARY),
        ("逐级合并相邻项（只差 1 位）", ACCENT),
        ("得到全部质蕴含项", ACCENT),
        ("列质蕴含项表，选最少覆盖", SECONDARY),
        ("写出最简与或式", SECONDARY),
    ]
    top, h, gap = 9.8, 1.0, 0.55
    for k, (text, color) in enumerate(steps):
        y = top - k * (h + gap)
        ax1.add_patch(FancyBboxPatch((0.4, y - h), 9.2, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                     facecolor="white", edgecolor=color, linewidth=1.6))
        ax1.text(5.0, y - h / 2, text, ha="center", va="center", fontsize=9.5, color=color)
        if k < len(steps) - 1:
            ax1.annotate("", xy=(5.0, y - h - gap + 0.04), xytext=(5.0, y - h - 0.04),
                         arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title(r"例：$Y=\sum m(1,3,6,7)$ 的逐步化简", fontsize=10.5)
    ax2.text(0.2, 9.3, "① 二进制与分组", ha="left", fontsize=9.5, color=PRIMARY)
    ax2.text(0.5, 8.75, "1 个 1：001（m1）", ha="left", fontsize=9)
    ax2.text(0.5, 8.25, "2 个 1：011（m3）、110（m6）", ha="left", fontsize=9)
    ax2.text(0.5, 7.75, "3 个 1：111（m7）", ha="left", fontsize=9)
    ax2.text(0.2, 7.05, "② 逐级合并（只差一位，相同位保留、不同位写 -）", ha="left", fontsize=9.5, color=ACCENT)
    ax2.text(0.5, 6.5, r"001 + 011 = 0-1，即 $\overline{A}C$", ha="left", fontsize=9)
    ax2.text(0.5, 6.0, r"110 + 111 = 11-，即 $AB$", ha="left", fontsize=9)
    ax2.text(0.5, 5.5, "011 与 110 差两位，不能合并", ha="left", fontsize=8.5, color=GREY)
    ax2.text(0.2, 4.85, "③ 质蕴含项表（X = 该质蕴含项覆盖此最小项）", ha="left", fontsize=9.5, color=SECONDARY)
    rows = [["最小项", r"$\overline{A}C$", r"$AB$"],
            ["m1 (001)", "X", ""], ["m3 (011)", "X", ""],
            ["m6 (110)", "", "X"], ["m7 (111)", "", "X"]]
    colors = {(r, 1): ACCENT for r in (1, 2)}
    colors.update({(r, 2): ACCENT for r in (3, 4)})
    _cell_table(ax2, 0.5, 4.45, rows, [1.6, 1.0, 1.0], 0.46, fontsize=9, colors=colors)
    ax2.text(0.2, 1.35, r"④ 选最少覆盖：两列都必需 $\to Y=\overline{A}C+AB$",
             ha="left", fontsize=9.5, color=PRIMARY)
    ax2.text(0.2, 0.7, "变量越多，最小项和合并组合呈指数增长", ha="left", fontsize=8.5, color=GREY)
    return save(fig, "3.2", "qm-flow", output_dir)


def _truth_table_2n(output_dir: Path | None) -> Path:
    """n 个输入有 2^n 种组合：3 输入 8 行的二进制计数与 2^n 增长。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.6)
    grid = [[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in range(8)]
    texts = [[str(v) for v in row] for row in grid]
    colors = []
    for row in grid:
        for v in row:
            colors.append("#A8D5F2" if v else "#FFFFFF")
    heatmap(ax1, grid, rows=[f"第 {i} 行" for i in range(8)], cols=["A", "B", "C"],
            texts=texts, cell_colors=colors, fontsize=10)
    ax1.tick_params(axis="both", length=0)
    ax1.set_title("3 个输入 = 8 行（$2^3$）", fontsize=10.5)
    ax1.set_xlabel("低位 C 每行变一次，B 每 2 行变一次，A 每 4 行变一次", fontsize=8.5)

    ns = [1, 2, 3, 4]
    vals = [2, 4, 8, 16]
    bars = ax2.bar([str(n) for n in ns], vals, color=PRIMARY, width=0.55)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center", fontsize=9.5)
    ax2.set_xlabel("输入变量个数 n")
    ax2.set_ylabel("真值表行数")
    ax2.set_ylim(0, 18.5)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("每多 1 个输入，行数翻倍：$2^n$", fontsize=10.5)
    return save(fig, "3.2", "truth-table-2n", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _kmap_and_flow(output_dir),
        _switch_gate_table(output_dir),
        _compound_overview(output_dir),
        _nand_universal(output_dir),
        _xor_controlled_invert(output_dir),
        _inversion_duality(output_dir),
        _truth_table_minterm(output_dir),
        _kmap_layouts(output_dir),
        _three_views(output_dir),
        _algebra_simplify_gates(output_dir),
        _kmap_walkthrough(output_dir),
        _dont_care_kmap(output_dir),
        _qm_flow(output_dir),
        _truth_table_2n(output_dir),
    ]
