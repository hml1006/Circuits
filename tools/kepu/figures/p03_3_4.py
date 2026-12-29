"""3.4 组合逻辑电路：译码器、多路选择器与竞争冒险波形。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREY, ORANGE, SKY, panel_grid, save, timing

CHAPTERS = ["3.4"]


# ---------------------------------------------------------------------------
# 第二轮整改共用小工具：方框、箭头、逻辑门符号、真值表
# ---------------------------------------------------------------------------

WIRE = "#333333"
OR_CODES = [
    MplPath.MOVETO,
    MplPath.CURVE3,
    MplPath.CURVE3,
    MplPath.CURVE3,
    MplPath.CURVE3,
    MplPath.CURVE3,
    MplPath.CURVE3,
]


def _box(ax, x, y, w, h, text, color=PRIMARY, fontsize=10, fc="white", lw=1.5, ls="-", tc="#222222"):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor=fc, edgecolor=color, lw=lw, linestyle=ls))
    if text:
        ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=tc, linespacing=1.35)


def _arrow(ax, p0, p1, color=WIRE, lw=1.4, ls="-", style="-|>", scale=10):
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle=style,
            mutation_scale=scale,
            color=color,
            lw=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
        )
    )


def _wire(ax, pts, color=WIRE, lw=1.3):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, solid_capstyle="round")


def _dot(ax, x, y, color=WIRE, size=4):
    ax.plot([x], [y], "o", color=color, ms=size)


def _and_pts(x, y, w, h):
    pts = [(x, y + h / 2), (x + w * 0.5, y + h / 2)]
    th = np.linspace(np.pi / 2, -np.pi / 2, 24)
    pts += [(x + w * 0.5 + w * 0.5 * np.cos(t), y + h / 2 * np.sin(t)) for t in th]
    pts += [(x, y - h / 2)]
    return pts


def _or_verts(x, y, w, h):
    return [
        (x, y + h / 2),
        (x + 0.35 * w, y),
        (x, y - h / 2),
        (x + 0.65 * w, y - h / 2),
        (x + w, y),
        (x + 0.65 * w, y + h / 2),
        (x, y + h / 2),
    ]


def _gate(ax, kind, x, y, w=1.0, h=0.8, color=PRIMARY, lw=1.6):
    """在 (x, y) 画逻辑门，左边输入、右边输出；返回输出端 x 坐标。"""
    if kind == "not":
        tri = [(x, y + h / 2), (x, y - h / 2), (x + w, y)]
        ax.add_patch(Polygon(tri, closed=True, facecolor="white", edgecolor=color, lw=lw))
        ax.add_patch(Circle((x + w + 0.09, y), 0.09, facecolor="white", edgecolor=color, lw=lw))
        return x + w + 0.18
    if kind in ("and", "nand"):
        ax.add_patch(Polygon(_and_pts(x, y, w, h), closed=True, facecolor="white", edgecolor=color, lw=lw))
    else:
        ax.add_patch(
            PathPatch(MplPath(_or_verts(x, y, w, h), OR_CODES), facecolor="white", edgecolor=color, lw=lw)
        )
        if kind in ("xor", "xnor"):
            extra = [(x - 0.16 * w, y + h / 2), (x + 0.19 * w, y), (x - 0.16 * w, y - h / 2)]
            ax.add_patch(
                PathPatch(
                    MplPath(extra, [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3]),
                    fill=False,
                    edgecolor=color,
                    lw=lw - 0.2,
                )
            )
    if kind in ("nand", "nor", "xnor"):
        ax.add_patch(Circle((x + w + 0.09, y), 0.09, facecolor="white", edgecolor=color, lw=lw))
        return x + w + 0.18
    return x + w


def _table(ax, x0, y0, cw, rh, headers, rows, highlight=(), fontsize=9.5, header_fc="#EAF2F8", hl_fc="#FFF1DC"):
    """从左上角 (x0, y0) 往下画一个简单表格。"""
    for r, row in enumerate([headers] + rows):
        for c, txt in enumerate(row):
            fc = header_fc if r == 0 else (hl_fc if (r - 1) in highlight else "white")
            ax.add_patch(
                Rectangle((x0 + c * cw, y0 - (r + 1) * rh), cw, rh, facecolor=fc, edgecolor="#999999", lw=0.8)
            )
            ax.text(x0 + (c + 0.5) * cw, y0 - (r + 0.5) * rh, txt, ha="center", va="center", fontsize=fontsize)


def _decoder_mux_hazard(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.0, 4.3))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.35], wspace=0.28)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # 左：2 线-4 线译码器。
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("2 线-4 线译码器", fontsize=11.5, pad=8)
    ax1.add_patch(
        plt.Rectangle((3.2, 2.3), 3.8, 5.8, facecolor="white", edgecolor=PRIMARY, linewidth=1.8)
    )
    ax1.text(5.1, 5.2, "译码器\n2→4", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax1.text(5.1, 3.0, "高有效", ha="center", fontsize=8.5, color=OKABE_ITO["grey"])

    for y, name in [(7.0, "A"), (6.0, "B")]:
        ax1.annotate(
            "",
            xy=(3.2, y),
            xytext=(1.4, y),
            arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.4),
        )
        ax1.text(1.15, y, name, va="center", fontsize=11)

    outputs = [
        (7.2, "$Y_0=\\overline{A}\\,\\overline{B}$"),
        (6.2, "$Y_1=\\overline{A}B$"),
        (5.2, "$Y_2=A\\overline{B}$"),
        (4.2, "$Y_3=AB$"),
    ]
    for y, expression in outputs:
        ax1.annotate(
            "",
            xy=(8.4, y),
            xytext=(7.0, y),
            arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.4),
        )
        ax1.text(8.5, y, expression, va="center", fontsize=9.5, color=SECONDARY)
    ax1.text(
        5.0,
        1.2,
        "任一时刻只有一根输出为 1",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    # 中：4 选 1 多路选择器。
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("4 选 1 多路选择器", fontsize=11.5, pad=8)
    ax2.add_patch(
        plt.Polygon(
            [(2.0, 2.2), (6.4, 2.2), (7.6, 8.6), (0.9, 8.6)],
            closed=True,
            facecolor="white",
            edgecolor=PRIMARY,
            linewidth=1.8,
        )
    )
    ax2.text(4.2, 5.4, "MUX\n4→1", ha="center", va="center", fontsize=11, color=PRIMARY)

    for y, name in [(7.8, "I0"), (6.8, "I1"), (5.8, "I2"), (4.8, "I3")]:
        ax2.annotate(
            "",
            xy=(1.5, y),
            xytext=(0.2, y),
            arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.2),
        )
        ax2.text(0.0, y, name, va="center", fontsize=10)
    for x, name in [(4.3, "S1"), (5.6, "S0")]:
        ax2.annotate(
            "",
            xy=(x, 2.2),
            xytext=(x, 0.9),
            arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=1.4),
        )
        ax2.text(x, 0.55, name, ha="center", fontsize=10, color=ACCENT)
    ax2.annotate(
        "",
        xy=(9.4, 5.8),
        xytext=(7.6, 5.8),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.4),
    )
    ax2.text(9.5, 5.8, "Y", va="center", fontsize=11, color=SECONDARY)
    ax2.text(
        4.2,
        0.15,
        "选择端 S1S0 决定接通哪一路",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    # 右：静态 1 冒险波形。
    t = np.linspace(0, 6, 1200)
    a = np.where((t >= 1.0) & (t < 4.0), 1.0, 0.0)
    a_bar = np.where((t >= 1.25) & (t < 4.25), 0.0, 1.0)
    y = np.maximum(a, a_bar)
    ax3.plot(t, a + 3.0, color=PRIMARY, drawstyle="steps-post", linewidth=1.8)
    ax3.plot(t, a_bar + 1.7, color=SECONDARY, drawstyle="steps-post", linewidth=1.8)
    ax3.plot(t, y + 0.2, color=ACCENT, drawstyle="steps-post", linewidth=2.0)
    ax3.text(-0.08, 3.15, "A", ha="right", va="center", fontsize=11, color=PRIMARY)
    ax3.text(-0.08, 1.85, "$\\overline{A}$", ha="right", va="center", fontsize=11, color=SECONDARY)
    ax3.text(-0.08, 0.35, "$Y=A+\\overline{A}$", ha="right", va="center", fontsize=10, color=ACCENT)

    ax3.axvspan(1.0, 1.25, color=OKABE_ITO["orange"], alpha=0.2)
    ax3.annotate(
        "毛刺",
        xy=(1.12, 0.25),
        xytext=(1.9, 0.55),
        fontsize=10,
        color=OKABE_ITO["orange"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["orange"], linewidth=1.2),
    )
    ax3.text(2.7, 2.35, "两条路径延迟不同\n本应恒为 1 却短暂变 0", fontsize=9.5, color=OKABE_ITO["grey"])
    ax3.set_xlim(0, 6)
    ax3.set_ylim(-0.2, 4.2)
    ax3.set_xlabel("时间")
    ax3.set_yticks([])
    ax3.set_title("静态 1 冒险：竞争产生毛刺", fontsize=11.5, pad=8)
    ax3.grid(True, axis="x", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "3.4", "decoder-mux-hazard", output_dir)


def _comb_design_flow(output_dir: Path | None) -> Path:
    """组合逻辑设计五步流程（对应正文第 2 节 5 个步骤）。"""
    fig, (ax,) = panel_grid(1, width=11.6, height=2.7)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(-0.1, 3.1)
    ax.axis("off")
    steps = [
        ("1 分析功能要求\n定输入输出", PRIMARY),
        ("2 列真值表\n穷举全部输入", PRIMARY),
        ("3 写表达式\n并化简", PRIMARY),
        ("4 画逻辑图\n选门搭电路", PRIMARY),
        ("5 验证设计\n仿真或实验", ACCENT),
    ]
    centers = [1.2, 3.45, 5.7, 7.95, 10.2]
    y = 1.85
    for (txt, c), x in zip(steps, centers):
        _box(ax, x, y, 1.95, 1.0, txt, color=c, fontsize=9.5)
    for x0, x1 in zip(centers[:-1], centers[1:]):
        _arrow(ax, (x0 + 0.98, y), (x1 - 0.98, y), color="#555555", lw=1.5)
    ax.add_patch(
        FancyArrowPatch(
            (centers[-1], y - 0.5),
            (centers[1], y - 0.5),
            connectionstyle="arc3,rad=-0.28",
            arrowstyle="-|>",
            mutation_scale=12,
            color=ORANGE,
            lw=1.5,
            shrinkA=0,
            shrinkB=0,
        )
    )
    ax.text((centers[1] + centers[-1]) / 2, 0.12, "验证不通过：回到真值表修改", ha="center", fontsize=9, color=ORANGE)
    ax.set_title("组合逻辑设计五步：从需求一路推到逻辑图", fontsize=11, pad=6)
    return save(fig, "3.4", "comb-design-flow", output_dir)


def _half_subtractor(output_dir: Path | None) -> Path:
    """半减器门电路与真值表（正文 3.3 的 D 与 Bout 表达式）。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(8.6, 3.2), gridspec_kw={"width_ratios": [1.75, 1.0]}
    )

    ax.set_xlim(0, 8.6)
    ax.set_ylim(0.2, 5.4)
    ax.axis("off")
    ax.text(0.1, 4.18, "A", fontsize=11, va="center")
    ax.text(0.1, 1.0, "B", fontsize=11, va="center")

    # A 送到异或门上输入，并分一路经非门到与门
    _wire(ax, [(0.3, 4.18), (2.5, 4.18)])
    _dot(ax, 0.8, 4.18)
    _wire(ax, [(0.8, 4.18), (0.8, 2.9), (1.7, 2.9)])
    not_out = _gate(ax, "not", 1.7, 2.9, w=0.75, h=0.5, color=SKY)
    _wire(ax, [(not_out, 2.9), (3.35, 2.9), (3.35, 1.98), (4.3, 1.98)])
    # B 送到异或门下输入，并分一路到与门下输入
    _wire(ax, [(0.3, 1.0), (1.2, 1.0), (1.2, 3.82), (2.5, 3.82)])
    _dot(ax, 1.2, 1.62)
    _wire(ax, [(1.2, 1.62), (4.3, 1.62)])

    xor_out = _gate(ax, "xor", 2.5, 4.0, w=1.15, h=0.85, color=PRIMARY)
    and_out = _gate(ax, "and", 4.3, 1.8, w=1.1, h=0.8, color=PRIMARY)
    _arrow(ax, (xor_out, 4.0), (6.9, 4.0), color=SECONDARY, lw=1.5)
    ax.text(7.0, 4.0, "$D = A\\oplus B$", fontsize=10, va="center")
    _arrow(ax, (and_out, 1.8), (6.9, 1.8), color=SECONDARY, lw=1.5)
    ax.text(7.0, 1.8, "$B_{out} = \\overline{A}\\cdot B$", fontsize=10, va="center")
    ax.text(3.08, 3.2, "异或门", ha="center", fontsize=8, color=GREY)
    ax.text(2.15, 2.42, "非门", ha="center", fontsize=8, color=GREY)
    ax.text(4.85, 1.12, "与门", ha="center", fontsize=8, color=GREY)
    ax.set_title("半减器：差用异或，借位用“非 A 与 B”", fontsize=10.5, pad=6)

    ax2.set_xlim(0, 4.6)
    ax2.set_ylim(0, 5.4)
    ax2.axis("off")
    _table(
        ax2,
        0.35,
        4.6,
        0.95,
        0.72,
        ["A", "B", "$D$", "$B_{out}$"],
        [["0", "0", "0", "0"], ["0", "1", "1", "1"], ["1", "0", "1", "0"], ["1", "1", "0", "0"]],
        highlight=(1,),
        fontsize=9.5,
    )
    ax2.text(2.2, 0.72, "只有 0-1 才需要借位", ha="center", fontsize=9, color=ORANGE)
    ax2.set_title("真值表：借位只看 A=0、B=1", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-half-subtractor", output_dir)


def _full_subtractor(output_dir: Path | None) -> Path:
    """全减器 = 两个半减器 + 一个或门（正文 3.4）。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=3.6)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    _box(ax, 3.0, 4.5, 2.4, 1.25, "半减器 1\n(HS1)", color=PRIMARY, fontsize=9.5, fc="#F3F8FC")
    _box(ax, 3.0, 2.2, 2.4, 1.25, "半减器 2\n(HS2)", color=PRIMARY, fontsize=9.5, fc="#F3F8FC")

    ax.text(0.25, 4.8, "A", fontsize=11, va="center")
    ax.text(0.25, 4.2, "B", fontsize=11, va="center")
    ax.text(0.25, 0.95, "$B_{in}$", fontsize=10.5, va="center")
    _arrow(ax, (0.55, 4.8), (1.8, 4.8))
    _arrow(ax, (0.55, 4.2), (1.8, 4.2))
    _wire(ax, [(0.6, 0.95), (1.15, 0.95), (1.15, 1.95)])
    _arrow(ax, (1.15, 1.95), (1.8, 1.95))

    _arrow(ax, (2.5, 3.875), (2.5, 2.825), color=PRIMARY, lw=1.5)
    ax.text(2.63, 3.35, "$D_1$", fontsize=9, va="center")

    _wire(ax, [(4.2, 4.5), (5.4, 4.5), (5.4, 1.2)])
    _arrow(ax, (5.4, 1.2), (6.0, 1.2), color=ORANGE, lw=1.5)
    ax.text(4.28, 4.66, "$B_1$", fontsize=9)

    _arrow(ax, (4.2, 2.5), (5.1, 2.5), color=SECONDARY, lw=1.5)
    ax.text(5.2, 2.5, "$D = A\\oplus B\\oplus B_{in}$", fontsize=9.5, va="center")

    _wire(ax, [(4.2, 1.95), (4.85, 1.95), (4.85, 0.8)])
    _arrow(ax, (4.85, 0.8), (6.0, 0.8), color=ORANGE, lw=1.5)
    ax.text(4.3, 1.72, "$B_2$", fontsize=9)

    or_out = _gate(ax, "or", 6.0, 1.0, w=1.05, h=0.8, color=ORANGE)
    _arrow(ax, (or_out, 1.0), (8.0, 1.0), color=SECONDARY, lw=1.5)
    ax.text(8.1, 1.0, "$B_{out} = B_1 + B_2$", fontsize=9.5, va="center")
    ax.text(6.52, 0.38, "或门", ha="center", fontsize=8, color=GREY)
    ax.text(4.9, 5.42, "先算 A - B 得 D1、B1，再算 D1 - Bin 得 D、B2", ha="center", fontsize=9, color=GREY)
    ax.set_title("全减器 = 两个半减器 + 一个或门（任一借位都要向高位借）", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-full-subtractor", output_dir)


def _rca_critical_path(output_dir: Path | None) -> Path:
    """4 位行波进位加法器的进位链关键路径（正文 3.8 的 n·2D 与 (n+2)·2D）。"""
    fig, (ax,) = panel_grid(1, width=11.8, height=3.6)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0.2, 5.5)
    ax.axis("off")

    centers = [1.9, 4.5, 7.1, 9.7]
    y = 3.4
    for i, cx in enumerate(centers):
        _box(ax, cx, y, 1.7, 1.5, "全加器 %d" % i, color=PRIMARY, fontsize=9.5, fc="#F3F8FC")
        ax.text(cx, 4.42, "$A_%d, B_%d$" % (i, i), ha="center", fontsize=8.5, color=GREY)
        _arrow(ax, (cx, 2.65), (cx, 1.98), color=PRIMARY, lw=1.3)
        ax.text(cx + 0.12, 2.3, "$S_%d$" % i, fontsize=9, va="center", color=PRIMARY)

    ax.text(0.2, y, "$C_{in}=0$", fontsize=9.5, va="center", ha="left")
    _arrow(ax, (0.62, y), (1.05, y), color=ORANGE, lw=2.6, scale=12)
    for i in range(3):
        x0 = centers[i] + 0.85
        x1 = centers[i + 1] - 0.85
        _arrow(ax, (x0, y), (x1, y), color=ORANGE, lw=2.6, scale=12)
        ax.text((x0 + x1) / 2, y + 0.24, "$C_%d$" % i, ha="center", fontsize=9, color=ORANGE)
        ax.text((x0 + x1) / 2, y - 0.34, "%dD" % (2 * (i + 1)), ha="center", fontsize=8.5, color=ORANGE)
    _arrow(ax, (10.55, y), (11.65, y), color=ORANGE, lw=2.6, scale=12)
    ax.text(11.1, y + 0.24, "$C_3$", ha="center", fontsize=9, color=ORANGE)
    ax.text(11.1, y - 0.34, "8D", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(11.78, y, "进位输出", fontsize=9, va="center", color=ORANGE)
    ax.text(0.8, y - 0.34, "0", ha="center", fontsize=8.5, color=ORANGE)

    ax.text(0.6, 5.15, "橙色 = 关键路径（最慢的那条路）", fontsize=9, color=ORANGE, ha="left")
    ax.text(12.9, 5.15, "每级进位 $t_{carry}=2D$", fontsize=9, color=GREY, ha="right")

    ax.text(
        6.6,
        0.82,
        "每级进位要过 2 个门：n 位进位链 $n\\cdot 2D$，和输出再晚两级：$(n+2)\\cdot 2D$\n"
        "n = 4 时：进位链 8D，最坏和输出 12D",
        ha="center",
        fontsize=9.5,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFF6E8", edgecolor=ORANGE, lw=0.8),
    )
    ax.set_title("4 位行波进位：进位要一级一级爬，位数越多越慢", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-rca-critical-path", output_dir)


def _comparator_1bit(output_dir: Path | None) -> Path:
    """1 位比较器三个输出的门电路与真值表（正文 4.1）。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(9.4, 3.4), gridspec_kw={"width_ratios": [1.7, 1.0]}
    )

    ax.set_xlim(0, 7.6)
    ax.set_ylim(0.5, 5.6)
    ax.axis("off")

    # 第一行：同或门 F_{A=B}
    ax.text(0.28, 4.7, "A", fontsize=10, va="center")
    ax.text(0.28, 4.3, "B", fontsize=10, va="center")
    _wire(ax, [(0.52, 4.7), (2.5, 4.7)])
    _wire(ax, [(0.52, 4.3), (2.5, 4.3)])
    xnor_out = _gate(ax, "xnor", 2.5, 4.5, w=1.15, h=0.8, color=PRIMARY)
    _arrow(ax, (xnor_out, 4.5), (5.25, 4.5), color=SECONDARY, lw=1.5)
    ax.text(5.38, 4.5, "$F_{A=B} = \\overline{A\\oplus B}$", fontsize=9.5, va="center")

    # 第二行：A 与 B非 → F_{A>B}
    ax.text(0.28, 3.2, "A", fontsize=10, va="center")
    ax.text(0.28, 2.8, "B", fontsize=10, va="center")
    _wire(ax, [(0.52, 3.2), (2.5, 3.2)])
    _wire(ax, [(0.52, 2.8), (1.25, 2.8)])
    not_b = _gate(ax, "not", 1.25, 2.8, w=0.75, h=0.5, color=SKY)
    _wire(ax, [(not_b, 2.8), (2.5, 2.8)])
    and1 = _gate(ax, "and", 2.5, 3.0, w=1.15, h=0.8, color=PRIMARY)
    _arrow(ax, (and1, 3.0), (5.25, 3.0), color=SECONDARY, lw=1.5)
    ax.text(5.38, 3.0, "$F_{A>B} = A\\cdot\\overline{B}$", fontsize=9.5, va="center")

    # 第三行：A非 与 B → F_{A<B}
    ax.text(0.28, 1.7, "A", fontsize=10, va="center")
    ax.text(0.28, 1.3, "B", fontsize=10, va="center")
    _wire(ax, [(0.52, 1.7), (1.25, 1.7)])
    not_a = _gate(ax, "not", 1.25, 1.7, w=0.75, h=0.5, color=SKY)
    _wire(ax, [(not_a, 1.7), (2.5, 1.7)])
    _wire(ax, [(0.52, 1.3), (2.5, 1.3)])
    and2 = _gate(ax, "and", 2.5, 1.5, w=1.15, h=0.8, color=PRIMARY)
    _arrow(ax, (and2, 1.5), (5.25, 1.5), color=SECONDARY, lw=1.5)
    ax.text(5.38, 1.5, "$F_{A<B} = \\overline{A}\\cdot B$", fontsize=9.5, va="center")

    ax.set_title("1 位比较器：三路输出各管一种大小关系", fontsize=10.5, pad=6)

    ax2.set_xlim(0, 4.7)
    ax2.set_ylim(0, 5.6)
    ax2.axis("off")
    _table(
        ax2,
        0.2,
        4.55,
        0.86,
        0.72,
        ["A", "B", "$F_{A>B}$", "$F_{A=B}$", "$F_{A<B}$"],
        [
            ["0", "0", "0", "1", "0"],
            ["0", "1", "0", "0", "1"],
            ["1", "0", "1", "0", "0"],
            ["1", "1", "0", "1", "0"],
        ],
        highlight=(0, 3),
        fontsize=8.8,
    )
    ax2.text(2.35, 0.78, "三路里只有一路为 1", ha="center", fontsize=9, color=ORANGE)
    ax2.set_title("真值表：三路输出互斥", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-1bit-comparator", output_dir)


def _encoder_8to3(output_dir: Path | None) -> Path:
    """8 线-3 线普通编码器：真值表热力格 + 三个或门（正文 5.2）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 3.7), gridspec_kw={"width_ratios": [1.0, 1.55]}
    )

    from primitives import heatmap

    grid = [[0, 0, 0], [0, 0, 1], [0, 1, 0], [0, 1, 1], [1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]]
    texts = [[str(v) for v in row] for row in grid]
    rows = ["I0 = 1"] + ["I%d = 1" % i for i in range(1, 8)]
    heatmap(
        ax1,
        grid,
        rows=rows,
        cols=["$Y_2$", "$Y_1$", "$Y_0$"],
        cmap="Blues",
        vmin=0,
        vmax=2.6,
        texts=texts,
        fontsize=9.5,
        row_label="当前为 1 的输入",
        col_label="输出编码",
    )
    ax1.set_title("真值表：哪一路输入为 1，就输出它的编号", fontsize=10, pad=6)

    ax2.set_xlim(0, 9.8)
    ax2.set_ylim(0.0, 6.7)
    ax2.axis("off")
    rows_spec = [
        (5.6, ["$I_4$", "$I_5$", "$I_6$", "$I_7$"], "$Y_2 = I_4 + I_5 + I_6 + I_7$"),
        (3.5, ["$I_2$", "$I_3$", "$I_6$", "$I_7$"], "$Y_1 = I_2 + I_3 + I_6 + I_7$"),
        (1.4, ["$I_1$", "$I_3$", "$I_5$", "$I_7$"], "$Y_0 = I_1 + I_3 + I_5 + I_7$"),
    ]
    offsets = [0.44, 0.15, -0.15, -0.44]
    for yc, names, expr in rows_spec:
        for name, dy in zip(names, offsets):
            yy = yc + dy
            ax2.text(1.12, yy, name, ha="right", va="center", fontsize=9.5)
            _wire(ax2, [(1.22, yy), (4.2, yy)])
        out = _gate(ax2, "or", 4.2, yc, w=1.15, h=1.25, color=PRIMARY)
        _arrow(ax2, (out, yc), (5.72, yc), color=SECONDARY, lw=1.5)
        ax2.text(5.84, yc, expr, fontsize=9.5, va="center")
    ax2.text(4.9, 0.25, "限制：同一时刻只允许一个输入为 1，否则输出编码混乱", ha="center", fontsize=8.8, color=ORANGE)
    ax2.set_title("8 线-3 线编码器：每个输出把“该位为 1”的输入或起来", fontsize=10, pad=6)
    return save(fig, "3.4", "comb-8to3-encoder", output_dir)


def _priority_encoder(output_dir: Path | None) -> Path:
    """4 线-2 线优先编码器的优先级链 + 74LS148 框图（正文 5.3）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.2, 3.9), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    ax1.set_xlim(0, 6.4)
    ax1.set_ylim(0, 6.6)
    ax1.axis("off")
    ax1.text(1.75, 6.35, "从最高优先级 I3 往下查", ha="center", fontsize=9, color=ORANGE)
    ys = [5.7, 4.4, 3.1, 1.8]
    codes = ["11", "10", "01", "00"]
    for i, (yy, code) in enumerate(zip(ys, codes)):
        _box(ax1, 1.75, yy, 1.5, 0.7, "$I_%d=1$?" % (3 - i), color=PRIMARY, fontsize=9.5)
        _arrow(ax1, (2.5, yy), (3.85, yy), color=SECONDARY, lw=1.4)
        ax1.text(3.15, yy + 0.18, "是", ha="center", fontsize=8.5, color=SECONDARY)
        _box(ax1, 4.55, yy, 1.35, 0.7, "$Y_1Y_0=%s$" % code, color=SECONDARY, fontsize=9.5, fc="#FFF6EE")
        if i < 3:
            _arrow(ax1, (1.75, yy - 0.35), (1.75, ys[i + 1] + 0.35), color=GREY, lw=1.2)
            ax1.text(1.92, (yy + ys[i + 1]) / 2, "否", fontsize=8.5, color=GREY)
    _arrow(ax1, (1.75, 1.45), (1.75, 1.05), color=GREY, lw=1.2)
    ax1.text(1.92, 1.25, "否", fontsize=8.5, color=GREY)
    _box(ax1, 1.75, 0.65, 2.5, 0.65, "无有效输入（输出 00）", color=GREY, fontsize=8.8, fc="#F7F7F7")
    ax1.text(4.6, 0.65, "优先级：I3 > I2 > I1 > I0", ha="center", fontsize=8.5, color=GREY)
    ax1.set_title("4 线-2 线优先编码器：从高到低逐个查", fontsize=10, pad=6)

    ax2.set_xlim(0, 8.4)
    ax2.set_ylim(0, 6.6)
    ax2.axis("off")
    _box(ax2, 4.0, 3.4, 2.2, 4.0, "74LS148\n8 线-3 线\n优先编码器", color=PRIMARY, fontsize=10, fc="#F3F8FC")
    ys_in = [5.15 - 0.5 * i for i in range(8)]
    for i, yy in enumerate(ys_in):
        ax2.text(2.05, yy, "$\\overline{I_%d}$" % (7 - i), ha="right", va="center", fontsize=9.5)
        _arrow(ax2, (2.15, yy), (2.9, yy), color=WIRE, lw=1.2, scale=8)
    _arrow(ax2, (1.05, 5.3), (1.05, 1.55), color=ORANGE, lw=1.6, scale=12)
    ax2.text(1.05, 5.55, "优先级高", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(1.05, 1.28, "低", ha="center", fontsize=8.5, color=ORANGE)
    for yy, name in zip([4.7, 3.4, 2.1], ["$\\overline{Y_2}$", "$\\overline{Y_1}$", "$\\overline{Y_0}$"]):
        _arrow(ax2, (5.1, yy), (5.85, yy), color=SECONDARY, lw=1.4)
        ax2.text(5.98, yy, name, va="center", fontsize=9.5)
    ax2.text(4.0, 0.95, "输入、输出均为低电平有效（0 = 有效）", ha="center", fontsize=8.6, color=GREY)
    ax2.text(4.0, 0.55, "另有 GS、EO 有效标志输出", ha="center", fontsize=8.6, color=GREY)
    ax2.set_title("74LS148：8 线-3 线优先编码器", fontsize=10, pad=6)
    return save(fig, "3.4", "comb-priority-encoder", output_dir)


def _decoder_application(output_dir: Path | None) -> Path:
    """译码器的两类应用：最小项或起来实现逻辑 + 存储器地址译码（正文 6.4）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    # 左：3 线-8 线译码器 + 或门实现 F = Σm(1,2,4,7)
    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0.4, 6.4)
    ax1.axis("off")
    _box(ax1, 1.9, 3.45, 1.6, 4.9, "3 线-8 线\n译码器", color=PRIMARY, fontsize=10, fc="#F3F8FC")
    for yy, name in zip([4.8, 3.5, 2.2], ["$A_2$", "$A_1$", "$A_0$"]):
        ax1.text(0.55, yy, name, ha="right", va="center", fontsize=9.5)
        _arrow(ax1, (0.68, yy), (1.1, yy), color=WIRE, lw=1.3)
    selected = {1: 3.15, 2: 3.38, 4: 3.62, 7: 3.85}
    lanes = {7: 3.95, 4: 4.15, 2: 4.35, 1: 4.55}
    for i in range(8):
        yy = 1.4 + 0.6 * i
        color = SECONDARY if i in selected else GREY
        ax1.text(2.82, yy, "$Y_%d$" % i, ha="left", va="center", fontsize=8.6, color=color)
        if i in selected:
            lane = lanes[i]
            gy = selected[i]
            _wire(ax1, [(3.42, yy), (lane, yy), (lane, gy), (5.2, gy)], color=SECONDARY, lw=1.5)
    or_out = _gate(ax1, "or", 5.2, 3.5, w=1.1, h=1.0, color=ORANGE)
    _arrow(ax1, (or_out, 3.5), (7.05, 3.5), color=SECONDARY, lw=1.6)
    ax1.text(7.18, 3.5, "$F$", fontsize=11, va="center")
    ax1.text(
        5.85,
        1.45,
        "$F = m_1 + m_2 + m_4 + m_7$\n$= A_2\\oplus A_1\\oplus A_0$",
        ha="center",
        fontsize=9.5,
        color=SECONDARY,
    )
    ax1.text(4.6, 0.62, "奇数个 1 时 F=1（三输入奇校验）", ha="center", fontsize=8.8, color=GREY)
    ax1.set_title("译码器 + 或门：把最小项或起来实现任意函数", fontsize=10, pad=6)

    # 右：存储器地址译码
    ax2.set_xlim(0, 8.4)
    ax2.set_ylim(0.4, 6.4)
    ax2.axis("off")
    _box(ax2, 2.0, 3.8, 1.5, 2.6, "2 线-4 线\n译码器", color=PRIMARY, fontsize=9.5, fc="#F3F8FC")
    for yy, name in zip([4.3, 3.3], ["$A_1$", "$A_0$"]):
        ax2.text(0.55, yy, name, ha="right", va="center", fontsize=9.5)
        _arrow(ax2, (0.68, yy), (1.25, yy), color=WIRE, lw=1.3)
    row_ys = [4.9, 4.2, 3.5, 2.8]
    words = ["1011", "0110", "1101", "0010"]
    for i, yy in enumerate(row_ys):
        hl = i == 2
        _arrow(ax2, (2.75, yy), (3.75, yy), color=ORANGE if hl else WIRE, lw=2.2 if hl else 1.3, scale=12 if hl else 9)
        ax2.text(3.22, yy + 0.18, "$W_%d$" % i, ha="center", fontsize=8.5, color=ORANGE if hl else "#444444")
        ax2.add_patch(
            Rectangle(
                (3.85, yy - 0.25),
                3.55,
                0.5,
                facecolor="#FFF1DC" if hl else "white",
                edgecolor=ORANGE if hl else "#999999",
                lw=1.5 if hl else 0.8,
            )
        )
        ax2.text(4.18, yy, "字 %d" % i, ha="center", va="center", fontsize=8.6, color=ORANGE if hl else "#333333")
        for j, bit in enumerate(words[i]):
            bx = 4.7 + j * 0.65
            ax2.add_patch(
                Rectangle(
                    (bx, yy - 0.19),
                    0.52,
                    0.38,
                    facecolor="#FFE7C2" if hl else "#F5F5F5",
                    edgecolor="#999999",
                    lw=0.6,
                )
            )
            ax2.text(bx + 0.26, yy, bit, ha="center", va="center", fontsize=8.2)
    ax2.text(4.4, 6.05, "$A_1A_0=10$ $\\to$ 只选 $W_2$，读出“字 2”", ha="center", fontsize=9, color=ORANGE)
    ax2.text(4.4, 1.15, "每次只激活一条字线，对应一行存储单元被读写", ha="center", fontsize=8.8, color=GREY)
    ax2.set_title("存储器地址译码：地址选中哪一行，就激活哪条字线", fontsize=10, pad=6)
    return save(fig, "3.4", "comb-decoder-application", output_dir)


def _mux_demux_compare(output_dir: Path | None) -> Path:
    """4 选 1 MUX 与 1 分 4 DEMUX 并排对比（正文 7.5 表）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    # 左：MUX
    ax1.set_xlim(0, 6.4)
    ax1.set_ylim(-0.1, 6.4)
    ax1.axis("off")
    ax1.add_patch(
        Polygon([(1.5, 1.6), (1.5, 5.4), (4.3, 4.7), (4.3, 2.3)], closed=True, facecolor="white", edgecolor=PRIMARY, lw=1.8)
    )
    ax1.text(2.8, 3.5, "MUX\n4 选 1", ha="center", va="center", fontsize=10.5, color=PRIMARY)
    for yy, name in zip([4.9, 4.1, 3.3, 2.5], ["$I_0$", "$I_1$", "$I_2$", "$I_3$"]):
        ax1.text(0.12, yy, name, ha="left", va="center", fontsize=9.5)
        _arrow(ax1, (0.72, yy), (1.5, yy), color=WIRE, lw=1.3)
    _arrow(ax1, (4.3, 3.5), (5.5, 3.5), color=SECONDARY, lw=1.5)
    ax1.text(5.62, 3.5, "$Y$", fontsize=11, va="center")
    _arrow(ax1, (2.3, 0.55), (2.3, 1.78), color=ORANGE, lw=1.5)
    _arrow(ax1, (3.3, 0.55), (3.3, 2.03), color=ORANGE, lw=1.5)
    ax1.text(2.3, 0.22, "$S_1$", ha="center", fontsize=10, color=ORANGE)
    ax1.text(3.3, 0.22, "$S_0$", ha="center", fontsize=10, color=ORANGE)
    ax1.text(2.8, 5.95, "选择端 S1S0 决定接通哪一路", ha="center", fontsize=8.8, color=GREY)
    ax1.set_title("多路选择器（MUX）：多中选一", fontsize=10.5, pad=6)

    # 右：DEMUX
    ax2.set_xlim(0, 6.4)
    ax2.set_ylim(-0.1, 6.4)
    ax2.axis("off")
    ax2.add_patch(
        Polygon([(1.5, 4.7), (1.5, 2.3), (4.3, 1.6), (4.3, 5.4)], closed=True, facecolor="white", edgecolor=PRIMARY, lw=1.8)
    )
    ax2.text(2.8, 3.5, "DEMUX\n1 分 4", ha="center", va="center", fontsize=10.5, color=PRIMARY)
    ax2.text(0.12, 3.5, "$D$", ha="left", va="center", fontsize=11)
    _arrow(ax2, (0.72, 3.5), (1.5, 3.5), color=WIRE, lw=1.3)
    for yy, name in zip([4.9, 4.1, 3.3, 2.5], ["$Y_0$", "$Y_1$", "$Y_2$", "$Y_3$"]):
        _arrow(ax2, (4.3, yy), (5.4, yy), color=SECONDARY, lw=1.4)
        ax2.text(5.52, yy, name, va="center", fontsize=9.5)
    _arrow(ax2, (2.3, 0.55), (2.3, 2.08), color=ORANGE, lw=1.5)
    _arrow(ax2, (3.3, 0.55), (3.3, 1.83), color=ORANGE, lw=1.5)
    ax2.text(2.3, 0.22, "$S_1$", ha="center", fontsize=10, color=ORANGE)
    ax2.text(3.3, 0.22, "$S_0$", ha="center", fontsize=10, color=ORANGE)
    ax2.text(2.8, 5.95, "选择端 S1S0 决定 D 走哪一路", ha="center", fontsize=8.8, color=GREY)
    ax2.set_title("数据分配器（DEMUX）：一分多", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-mux-demux-compare", output_dir)


def _alu_1bit(output_dir: Path | None) -> Path:
    """1 位 ALU：四个运算单元并行 + 4 选 1 MUX 选择（正文 8.2）。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(10.2, 3.6), gridspec_kw={"width_ratios": [1.75, 1.0]}
    )

    ax.set_xlim(0, 8.8)
    ax.set_ylim(-0.35, 6.2)
    ax.axis("off")
    ax.text(1.65, 5.78, "A、B 同时送入四个单元", ha="center", fontsize=8.8, color=GREY)
    units = [
        (5.0, "加法器 SUM"),
        (3.8, "与门 AND"),
        (2.6, "或门 OR"),
        (1.4, "异或门 XOR"),
    ]
    for yy, label in units:
        ax.text(0.3, yy, "A, B", ha="left", va="center", fontsize=9.5)
        _arrow(ax, (0.95, yy), (2.35, yy), color=WIRE, lw=1.3)
        _box(ax, 3.3, yy, 1.9, 0.78, label, color=PRIMARY, fontsize=9.5, fc="#F3F8FC")
        _arrow(ax, (4.25, yy), (5.35, yy), color=SECONDARY, lw=1.4)

    ax.add_patch(
        Polygon([(5.35, 0.95), (5.35, 5.65), (7.35, 4.95), (7.35, 1.65)], closed=True, facecolor="white", edgecolor=PRIMARY, lw=1.8)
    )
    ax.text(6.35, 3.3, "4 选 1\nMUX", ha="center", va="center", fontsize=10, color=PRIMARY)
    _arrow(ax, (7.35, 3.3), (8.3, 3.3), color=SECONDARY, lw=1.6)
    ax.text(8.42, 3.3, "$F$", fontsize=11, va="center")
    _arrow(ax, (6.0, 0.05), (6.0, 1.16), color=ORANGE, lw=1.5)
    _arrow(ax, (6.7, 0.05), (6.7, 1.40), color=ORANGE, lw=1.5)
    ax.text(6.0, -0.22, "$M_0$", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(6.7, -0.22, "$M_1$", ha="center", fontsize=9.5, color=ORANGE)
    ax.set_title("1 位 ALU：四个单元同时算，MUX 按 M0M1 挑一个", fontsize=10.2, pad=6)

    ax2.set_xlim(0, 3.5)
    ax2.set_ylim(0, 5.6)
    ax2.axis("off")
    _table(
        ax2,
        0.3,
        4.8,
        1.0,
        0.72,
        ["$M_0$", "$M_1$", "功能"],
        [["0", "0", "加法 SUM"], ["0", "1", "与 AND"], ["1", "0", "或 OR"], ["1", "1", "异或 XOR"]],
        highlight=(0, 1, 2, 3),
        fontsize=9,
    )
    ax2.text(1.8, 0.78, "选择线对所有位共用", ha="center", fontsize=8.8, color=GREY)
    ax2.set_title("功能表：M0M1 决定选哪一路", fontsize=10.2, pad=6)
    return save(fig, "3.4", "comb-1bit-alu", output_dir)


def _rca_8bit_delay(output_dir: Path | None) -> Path:
    """算一遍：8 位行波进位最坏延迟 7×0.2+0.3=1.7 ns。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)

    bits = np.arange(8)
    arrivals = 0.2 * bits
    ax1.step(bits, arrivals, where="post", color=PRIMARY, lw=1.8)
    ax1.plot(bits, arrivals, "o", color=PRIMARY, ms=4)
    ax1.plot([7], [1.7], "o", color=SECONDARY, ms=6)
    ax1.plot([7, 7], [1.4, 1.7], ls=":", color=SECONDARY, lw=1.0)
    ax1.plot([6.2, 7], [1.7, 1.7], ls=":", color=SECONDARY, lw=1.0)
    ax1.annotate(
        "进位到第 7 位：$7\\times 0.2=1.4$ ns",
        xy=(7, 1.4),
        xytext=(1.8, 1.55),
        fontsize=8.8,
        color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
    )
    ax1.annotate(
        "再算本位和 $+0.3$ ns $\\to$ 1.7 ns",
        xy=(7, 1.7),
        xytext=(2.3, 1.95),
        fontsize=8.8,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(-0.2, 7.4)
    ax1.set_ylim(0, 2.25)
    ax1.set_xticks(bits)
    ax1.set_xlabel("位序号（0 为最低位，7 为最高位）")
    ax1.set_ylabel("时间 (ns)")
    ax1.grid(True, ls="--")
    ax1.set_title("进位逐级爬：每级 0.2 ns", fontsize=10)

    ns = [4, 8, 16]
    ts = [(n - 1) * 0.2 + 0.3 for n in ns]
    bars = ax2.bar([str(n) for n in ns], ts, color=[SKY, PRIMARY, SECONDARY], width=0.55)
    for b, v in zip(bars, ts):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.08, "%.1f" % v, ha="center", fontsize=9.5)
    ax2.plot(range(3), ts, "--", color=GREY, lw=1.2)
    ax2.set_ylim(0, 4.0)
    ax2.set_xlabel("位数 N")
    ax2.set_ylabel("最坏延迟 (ns)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("位数翻倍，延迟近似翻倍（线性）", fontsize=10)
    ax2.text(0.5, 3.55, "$t_{add}=(N-1)\\times 0.2+0.3$ ns", ha="center", fontsize=9, color=GREY)
    return save(fig, "3.4", "comb-rca-8bit-delay", output_dir)


def _carry_bypass(output_dir: Path | None) -> Path:
    """进位旁路加法器：分块 + 旁路 MUX（正文 9.2，N=8、M=4 示例）。"""
    fig, (ax,) = panel_grid(1, width=12.2, height=3.6)
    ax.set_xlim(0, 14.0)
    ax.set_ylim(-0.1, 5.9)
    ax.axis("off")

    _box(ax, 3.6, 2.3, 4.4, 1.8, "4 位块 0\n（4 个全加器）", color=PRIMARY, fontsize=10, fc="#F3F8FC")
    _box(ax, 9.8, 2.3, 4.4, 1.8, "4 位块 1\n（4 个全加器）", color=PRIMARY, fontsize=10, fc="#F3F8FC")

    ax.text(0.15, 2.3, "$C_{in}$", fontsize=10, va="center", ha="left")
    _arrow(ax, (0.68, 2.3), (1.4, 2.3), color=ORANGE, lw=2.2, scale=12)
    _arrow(ax, (5.8, 2.3), (6.05, 2.3), color=ORANGE, lw=2.2, scale=12)
    _box(ax, 6.4, 2.3, 0.7, 1.15, "MUX", color=PRIMARY, fontsize=7.8, fc="#FFF6E8")
    _arrow(ax, (6.75, 2.3), (7.6, 2.3), color=ORANGE, lw=2.2, scale=12)
    _arrow(ax, (12.0, 2.3), (12.25, 2.3), color=ORANGE, lw=2.2, scale=12)
    _box(ax, 12.6, 2.3, 0.7, 1.15, "MUX", color=PRIMARY, fontsize=7.8, fc="#FFF6E8")
    _arrow(ax, (12.95, 2.3), (13.6, 2.3), color=ORANGE, lw=2.2, scale=12)
    ax.text(13.72, 2.3, "$C_{out}$", fontsize=10, va="center")

    # 块 0 旁路
    _dot(ax, 1.0, 2.3, color=ORANGE)
    _wire(ax, [(1.0, 2.3), (1.0, 4.45), (6.4, 4.45), (6.4, 2.9)], color=ORANGE, lw=2.2)
    _arrow(ax, (6.4, 3.05), (6.4, 2.88), color=ORANGE, lw=2.2, scale=12)
    # 块 1 旁路
    _dot(ax, 7.2, 2.3, color=ORANGE)
    _wire(ax, [(7.2, 2.3), (7.2, 4.45), (12.6, 4.45), (12.6, 2.9)], color=ORANGE, lw=2.2)
    _arrow(ax, (12.6, 3.05), (12.6, 2.88), color=ORANGE, lw=2.2, scale=12)

    ax.text(3.7, 4.72, "旁路：块内 P 全为 1 时，进位直接跳过整块", ha="center", fontsize=9, color=ORANGE)
    ax.text(3.6, 1.08, "块内 $4\\times t_{carry}$", ha="center", fontsize=8.8, color=GREY)
    ax.text(9.8, 1.08, "块内 $4\\times t_{carry}$", ha="center", fontsize=8.8, color=GREY)
    ax.text(6.4, 1.35, "P 全 1 选旁路", ha="center", fontsize=8, color=PRIMARY)
    ax.text(12.6, 1.35, "P 全 1 选旁路", ha="center", fontsize=8, color=PRIMARY)
    ax.text(
        7.0,
        0.38,
        "$t_{add} = t_{setup} + M t_{carry} + (N/M - 1) t_{bypass} + (M - 1) t_{carry} + t_{sum}$",
        ha="center",
        fontsize=10,
    )
    ax.text(7.0, 0.03, "取 $M\\approx\\sqrt{N}$ 时总延迟最小", ha="center", fontsize=8.8, color=GREY)
    ax.set_title("进位旁路加法器（N=8，每块 M=4）：P 全 1 就跳过整块", fontsize=10.5, pad=6)
    return save(fig, "3.4", "comb-carry-bypass", output_dir)


def _carry_select(output_dir: Path | None) -> Path:
    """进位选择加法器：线性等宽块与平方根递增块并排（正文 9.3）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    def draw_chain(ax, starts, widths, labels):
        ax.set_xlim(0, 9.3)
        ax.set_ylim(0, 5.6)
        ax.axis("off")
        ax.text(4.6, 5.25, "每块同时算 Cin=0 和 Cin=1 两份结果，再用 MUX 二选一", ha="center", fontsize=8.6, color=GREY)
        ax.text(0.15, 3.05, "$C_{in}$", fontsize=8.6, va="center")
        for i, (bx, bw, lab) in enumerate(zip(starts, widths, labels)):
            _box(ax, bx + bw / 2, 3.1, bw, 2.4, "", color=PRIMARY, fc="#F3F8FC")
            ax.text(bx + bw / 2, 4.05, lab, ha="center", va="center", fontsize=8.6)
            if bw >= 0.9:
                _box(ax, bx + bw / 2, 3.52, bw * 0.82, 0.42, "Cin=0", color=GREY, fontsize=7.2, fc="white", lw=0.8)
                _box(ax, bx + bw / 2, 2.58, bw * 0.82, 0.42, "Cin=1", color=GREY, fontsize=7.2, fc="white", lw=0.8)
            else:
                ax.text(bx + bw / 2, 3.52, "0", ha="center", va="center", fontsize=7.5, color=GREY)
                ax.text(bx + bw / 2, 2.58, "1", ha="center", va="center", fontsize=7.5, color=GREY)
            mx = bx + bw + 0.15
            _box(ax, mx + 0.25, 3.05, 0.5, 1.0, "MUX", color=PRIMARY, fontsize=7.2, fc="#FFF6E8", lw=1.0)
            _arrow(ax, (bx + bw, 3.52), (mx, 3.3), color=GREY, lw=1.0, scale=7)
            _arrow(ax, (bx + bw, 2.58), (mx, 2.8), color=GREY, lw=1.0, scale=7)
            if i == 0:
                _arrow(ax, (0.52, 3.05), (bx, 3.05), color=ORANGE, lw=1.5, scale=9)
            if i < len(starts) - 1:
                _arrow(ax, (mx + 0.5, 3.05), (starts[i + 1], 3.05), color=ORANGE, lw=1.5, scale=9)
            else:
                _arrow(ax, (mx + 0.5, 3.05), (9.15, 3.05), color=ORANGE, lw=1.5, scale=9)
                ax.text(9.18, 3.2, "进位", fontsize=7.8, color=ORANGE)

    starts_a = [0.7 + 2.0 * i for i in range(4)]
    draw_chain(ax1, starts_a, [1.15] * 4, ["块 0", "块 1", "块 2", "块 3"])
    ax1.text(4.6, 1.1, "4 块等宽（每块 M 位）$\\to$ 进位要穿过 4 个 MUX", ha="center", fontsize=8.8, color="#333333")
    ax1.set_title("(a) 线性结构：块宽都是 M", fontsize=10.2, pad=6)

    widths_b = [0.45, 0.9, 1.35, 1.8]
    starts_b = [0.7]
    for w in widths_b[:-1]:
        starts_b.append(starts_b[-1] + w + 0.15 + 0.5 + 0.25)
    draw_chain(ax2, starts_b, widths_b, ["1 位", "2 位", "3 位", "4 位"])
    ax2.text(4.6, 1.1, "块宽 1、2、3、4 递增 $\\to$ 各块几乎同时算完", ha="center", fontsize=8.8, color="#333333")
    ax2.text(4.6, 0.55, "线性：穿过 $N/M$ 个 MUX；平方根：穿过约 $\\sqrt{2N}$ 个 MUX", ha="center", fontsize=8.8, color=GREY)
    ax2.set_title("(b) 平方根结构：块宽递增", fontsize=10.2, pad=6)
    return save(fig, "3.4", "comb-carry-select", output_dir)


def _adder_delay_curves(output_dir: Path | None) -> Path:
    """三种加法器架构延迟随位宽增长的曲线（正文 9.4，归一化 t_carry=t_bypass=t_mux=1D）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    n = np.arange(4, 65, dtype=float)
    rca = n
    m = np.maximum(1.0, np.round(np.sqrt(n)))
    bypass = m + n / m + 2.0
    select = np.sqrt(n) + np.sqrt(2 * n) + 2.0
    cla = np.full_like(n, 4.0)

    ax.plot(n, rca, color=PRIMARY, lw=2.0, label="行波进位 RCA：$O(N)$")
    ax.plot(n, bypass, color=ORANGE, lw=2.0, label="进位旁路：$M+N/M+2$，约 $O(\\sqrt{N})$")
    ax.plot(n, select, color=ACCENT, lw=2.0, ls="--", label="进位选择（平方根结构）：约 $O(\\sqrt{N})$")
    ax.plot(n, cla, color=SECONDARY, lw=2.0, ls="-.", label="超前进位 CLA（理想）：约 $4D$")

    ax.axvline(8, color=GREY, ls=":", lw=1.0)
    ax.axvline(32, color=GREY, ls=":", lw=1.0)
    ax.text(5.8, 66, "$N \\leq 8$\nRCA 够用", ha="center", fontsize=8.5, color="#444444")
    ax.text(20, 66, "$8 < N \\leq 32$\n旁路 / 选择", ha="center", fontsize=8.5, color="#444444")
    ax.text(48, 66, "$N > 32$\nCLA / 树形", ha="center", fontsize=8.5, color="#444444")
    ax.set_xlim(2, 66)
    ax.set_ylim(0, 76)
    ax.set_xlabel("位数 N")
    ax.set_ylabel("延迟（以门延迟 D 为单位）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", bbox_to_anchor=(0.01, 0.80), frameon=False, fontsize=8.5)
    ax.set_title("延迟随位宽增长：RCA 线性，旁路 / 选择约根号，CLA 近常数", fontsize=10.5)
    return save(fig, "3.4", "comb-adder-delay-curves", output_dir)


def _parity_tree(output_dir: Path | None) -> Path:
    """8 位奇偶校验：三级异或树 + 两个算例（正文 10）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.4, 3.7), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )

    ax1.set_xlim(0, 8.4)
    ax1.set_ylim(0.3, 7.0)
    ax1.axis("off")
    in_y = [6.5 - 0.78 * i for i in range(8)]
    for i, yy in enumerate(in_y):
        ax1.text(0.15, yy, "$B_%d$" % i, fontsize=9.5, va="center")
    c1 = [(in_y[0] + in_y[1]) / 2, (in_y[2] + in_y[3]) / 2, (in_y[4] + in_y[5]) / 2, (in_y[6] + in_y[7]) / 2]
    for k, cy in enumerate(c1):
        top_y, bot_y = in_y[2 * k], in_y[2 * k + 1]
        _wire(ax1, [(0.6, top_y), (1.3, top_y), (1.3, cy + 0.14), (2.1, cy + 0.14)])
        _wire(ax1, [(0.6, bot_y), (1.55, bot_y), (1.55, cy - 0.14), (2.1, cy - 0.14)])
        _gate(ax1, "xor", 2.1, cy, w=0.85, h=0.55, color=PRIMARY, lw=1.4)
    c2 = [(c1[0] + c1[1]) / 2, (c1[2] + c1[3]) / 2]
    for k, cy in enumerate(c2):
        top_y, bot_y = c1[2 * k], c1[2 * k + 1]
        _wire(ax1, [(2.95, top_y), (3.35, top_y), (3.35, cy + 0.14), (3.9, cy + 0.14)])
        _wire(ax1, [(2.95, bot_y), (3.6, bot_y), (3.6, cy - 0.14), (3.9, cy - 0.14)])
        _gate(ax1, "xor", 3.9, cy, w=0.85, h=0.55, color=PRIMARY, lw=1.4)
    cy = (c2[0] + c2[1]) / 2
    _wire(ax1, [(4.75, c2[0]), (5.2, c2[0]), (5.2, cy + 0.14), (5.7, cy + 0.14)])
    _wire(ax1, [(4.75, c2[1]), (5.45, c2[1]), (5.45, cy - 0.14), (5.7, cy - 0.14)])
    out = _gate(ax1, "xor", 5.7, cy, w=0.9, h=0.55, color=ORANGE, lw=1.6)
    _arrow(ax1, (out, cy), (7.35, cy), color=SECONDARY, lw=1.6)
    ax1.text(7.48, cy, "$P$", fontsize=11, va="center")
    ax1.text(4.2, 0.55, "串行异或：7 个门串联（7 级）；树形：4+2+1=7 个门，但只有 3 级", ha="center", fontsize=8.8, color="#333333")
    ax1.set_title("8 位奇偶校验：把 8 位异或成一棵树", fontsize=10.2, pad=6)

    ax2.set_xlim(0, 6.2)
    ax2.set_ylim(-0.1, 5.2)
    ax2.axis("off")
    cases = [("10110010", "0", "数据：4 个 1（偶数）", "$\\to\\ P = 0$", 3.8), ("10110011", "1", "数据：5 个 1（奇数）", "$\\to\\ P = 1$", 1.8)]
    for bits, pval, label, res, cy in cases:
        ax2.text(0.35, cy + 0.78, label, ha="left", fontsize=9, color="#333333")
        for j, bit in enumerate(bits):
            bx = 0.35 + j * 0.48
            ax2.add_patch(Rectangle((bx, cy - 0.25), 0.44, 0.5, facecolor="#EAF2F8" if bit == "1" else "white", edgecolor="#999999", lw=0.8))
            ax2.text(bx + 0.22, cy, bit, ha="center", va="center", fontsize=9)
        ax2.add_patch(Rectangle((4.45, cy - 0.25), 0.5, 0.5, facecolor="#FFF1DC", edgecolor=ORANGE, lw=1.4))
        ax2.text(4.7, cy, pval, ha="center", va="center", fontsize=9.5, color=ORANGE)
        ax2.text(4.7, cy + 0.42, "$P$", ha="center", fontsize=9, color=ORANGE)
        ax2.text(0.35, cy - 0.68, res, ha="left", fontsize=9.5, color=SECONDARY)
    ax2.text(0.35, 0.38, "把 P 接在数据后面：整串 1 的总数变成偶数（偶校验）；\n奇校验则把 P 取反。", ha="left", fontsize=8.6, color=GREY)
    ax2.set_title("例：P 就是数据中 1 的个数的奇偶", fontsize=10.2, pad=6)
    return save(fig, "3.4", "comb-parity-tree", output_dir)


def _kmap_cells(ax, values, fill="#DCEBF7"):
    for r in range(2):
        for c in range(4):
            v = values[r][c]
            ax.add_patch(
                Rectangle(
                    (c, 1 - r),
                    1,
                    1,
                    facecolor=fill if v == 1 else "white",
                    edgecolor="#999999",
                    lw=1.0,
                )
            )
            ax.text(c + 0.5, 1 - r + 0.5, str(v), ha="center", va="center", fontsize=11)
    ax.text(-0.12, 1.5, "A=0", ha="right", va="center", fontsize=9.5)
    ax.text(-0.12, 0.5, "A=1", ha="right", va="center", fontsize=9.5)
    for c, lab in enumerate(["BC=00", "BC=01", "BC=11", "BC=10"]):
        ax.text(c + 0.5, 2.12, lab, ha="center", fontsize=8.8)


def _hazard_kmap(output_dir: Path | None) -> Path:
    """卡诺图判断静态 1 冒险：相邻 1 分属两个圈（正文 11.3）。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(10.4, 3.8), gridspec_kw={"width_ratios": [1.25, 1.0]}
    )

    ax.set_xlim(-1.5, 4.8)
    ax.set_ylim(-1.8, 3.0)
    ax.axis("off")
    _kmap_cells(ax, [[0, 1, 1, 0], [0, 0, 1, 1]])
    ax.add_patch(Ellipse((1.5, 1.5), 2.15, 0.72, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(1.5, 2.6, "圈 1：$\\overline{A}C$", ha="center", fontsize=9, color=SECONDARY)
    ax.add_patch(Ellipse((2.5, 0.5), 2.15, 0.72, fill=False, edgecolor=PRIMARY, lw=2.0))
    ax.text(2.5, -0.58, "圈 2：$AB$", ha="center", fontsize=9, color=PRIMARY)
    ax.add_patch(Ellipse((2.5, 1.0), 0.72, 1.9, fill=False, edgecolor=ORANGE, lw=1.8, ls="--"))
    ax.annotate(
        "这两个 1 相邻却分属两圈 $\\to$ 有冒险",
        xy=(2.2, 0.15),
        xytext=(0.15, -1.38),
        fontsize=8.8,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.set_title("卡诺图判断冒险：相邻的 1 不在同一圈", fontsize=10.2, pad=6)

    ax2.set_xlim(0, 7.6)
    ax2.set_ylim(0.3, 5.8)
    ax2.axis("off")
    ax2.text(0.2, 3.0, "A", fontsize=11, va="center")
    _wire(ax2, [(0.55, 3.0), (0.85, 3.0)])
    _dot(ax2, 0.85, 3.0)
    _wire(ax2, [(0.85, 3.0), (0.85, 4.4)])
    _arrow(ax2, (0.85, 4.4), (1.85, 4.4), color=WIRE, lw=1.3)
    _box(ax2, 2.5, 4.4, 1.3, 0.9, "与门\n(和 B)", color=PRIMARY, fontsize=8.8)
    _arrow(ax2, (3.15, 4.4), (5.15, 4.4), color=WIRE, lw=1.3)
    ax2.text(4.6, 4.62, "$AB$", fontsize=9.5, ha="center")
    _wire(ax2, [(0.85, 3.0), (0.85, 1.7)])
    _arrow(ax2, (0.85, 1.7), (1.5, 1.7), color=WIRE, lw=1.3)
    _box(ax2, 1.95, 1.7, 0.9, 0.8, "非门", color=SKY, fontsize=8.8)
    _arrow(ax2, (2.4, 1.7), (2.78, 1.7), color=WIRE, lw=1.3)
    _box(ax2, 3.42, 1.7, 1.3, 0.9, "与门\n(和 C)", color=PRIMARY, fontsize=8.8)
    _arrow(ax2, (4.07, 1.7), (5.15, 1.7), color=WIRE, lw=1.3)
    ax2.text(4.6, 1.46, "$\\overline{A}C$", fontsize=9.5, ha="center")
    _box(ax2, 5.75, 3.0, 1.0, 1.1, "或门", color=ORANGE, fontsize=9, fc="#FFF6E8")
    _wire(ax2, [(5.15, 4.4), (5.15, 3.4)], color=WIRE, lw=1.3)
    _arrow(ax2, (5.15, 3.4), (5.25, 3.4), color=WIRE, lw=1.2, scale=7)
    _wire(ax2, [(5.15, 1.7), (5.15, 2.6)], color=WIRE, lw=1.3)
    _arrow(ax2, (5.15, 2.6), (5.25, 2.6), color=WIRE, lw=1.2, scale=7)
    _arrow(ax2, (6.25, 3.0), (7.0, 3.0), color=SECONDARY, lw=1.5)
    ax2.text(7.12, 3.0, "$Y$", fontsize=11, va="center")
    ax2.text(3.8, 0.65, "当 B=C=1：$Y=A+\\overline{A}$，两条路径延迟不同 $\\to$ 静态 1 冒险", ha="center", fontsize=8.8, color=ORANGE)
    ax2.set_title("代数法：化简成 $A+\\overline{A}$ 就有冒险", fontsize=10.2, pad=6)
    return save(fig, "3.4", "comb-hazard-kmap", output_dir)


def _hazard_remove(output_dir: Path | None) -> Path:
    """加冗余项 BC 消除冒险：卡诺图补圈 + 波形对比（正文 11.4）。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(10.8, 3.5), gridspec_kw={"width_ratios": [1.0, 1.35]}
    )

    ax.set_xlim(-1.5, 4.9)
    ax.set_ylim(-1.7, 3.0)
    ax.axis("off")
    _kmap_cells(ax, [[0, 1, 1, 0], [0, 0, 1, 1]])
    ax.add_patch(Ellipse((1.5, 1.5), 2.15, 0.72, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax.text(1.5, 2.58, "圈 1：$\\overline{A}C$", ha="center", fontsize=8.8, color=SECONDARY)
    ax.add_patch(Ellipse((2.5, 0.5), 2.15, 0.72, fill=False, edgecolor=PRIMARY, lw=1.8))
    ax.text(2.5, -0.58, "圈 2：$AB$", ha="center", fontsize=8.8, color=PRIMARY)
    ax.add_patch(Ellipse((2.5, 1.0), 0.72, 1.9, fill=False, edgecolor=ORANGE, lw=2.0))
    ax.text(4.35, 1.0, "新增\n冗余项\n$BC$", ha="center", va="center", fontsize=8.8, color=ORANGE)
    ax.text(1.7, -1.35, "$Y = AB + \\overline{A}C + BC$", ha="center", fontsize=10)
    ax.set_title("加冗余项 BC：把跨两行的相邻 1 圈在一起", fontsize=10, pad=6)

    rows = [
        {"name": "A", "kind": "levels", "levels": [(0, 3.0, 1), (3.0, 6.0, 0)], "color": PRIMARY},
        {"name": "$\\overline{A}$", "kind": "levels", "levels": [(0, 3.3, 0), (3.3, 6.0, 1)], "color": SECONDARY},
        {"name": "Y 无冗余", "kind": "levels", "levels": [(0, 3.0, 1), (3.0, 3.3, 0), (3.3, 6.0, 1)], "color": ACCENT},
        {"name": "Y 加 BC", "kind": "levels", "levels": [(0, 6.0, 1)], "color": ORANGE},
    ]
    timing(ax2, rows, t_max=6.0, phases=[(3.0, 3.3, "毛刺窗口")])
    ax2.set_title("波形对比：B=C=1 时 A 下降，加 BC 后毛刺消失", fontsize=10, pad=6)
    return save(fig, "3.4", "comb-hazard-remove", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _decoder_mux_hazard(output_dir),
        _comb_design_flow(output_dir),
        _half_subtractor(output_dir),
        _full_subtractor(output_dir),
        _rca_critical_path(output_dir),
        _comparator_1bit(output_dir),
        _encoder_8to3(output_dir),
        _priority_encoder(output_dir),
        _decoder_application(output_dir),
        _mux_demux_compare(output_dir),
        _alu_1bit(output_dir),
        _rca_8bit_delay(output_dir),
        _carry_bypass(output_dir),
        _carry_select(output_dir),
        _adder_delay_curves(output_dir),
        _parity_tree(output_dir),
        _hazard_kmap(output_dir),
        _hazard_remove(output_dir),
    ]
