"""4.4 标准单元库：单元库视图与标准单元版图解剖。"""

from pathlib import Path

from common import OKABE_ITO, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.4"]

VIEWS_DOT = r"""
digraph views {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  cell [label="一个标准单元\n例如 INV_X1", fillcolor="#FFF4E0", color="#E69F00"];

  lib  [label="Liberty .lib\n时序 / 功耗 / 约束"];
  lef  [label="LEF\n尺寸 / 引脚 / 布线障碍"];
  gds  [label="GDSII\n版图掩模图形"];
  vlog [label="Verilog 模型\n功能行为"];

  syn  [label="逻辑综合\n算延迟、选单元"];
  pnr  [label="布局布线\n摆位置、连导线"];
  tape [label="DRC / LVS\n流片"];
  sim  [label="仿真 / 形式验证\n功能比对"];

  cell -> lib  [label="时序视图"];
  cell -> lef  [label="抽象视图"];
  cell -> gds  [label="物理视图"];
  cell -> vlog [label="行为视图"];

  lib  -> syn;
  lef  -> pnr;
  gds  -> tape;
  vlog -> sim;

  syn  -> pnr [style=dashed, label="网表"];
  pnr  -> tape [style=dashed, label="版图"];
}
"""


def _layout_anatomy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.set_xlim(0, 8.7)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("标准单元版图解剖（示意）", fontsize=13, fontweight="bold", pad=10)

    # 单元外框
    ax.add_patch(
        Rectangle((0.8, 0.7), 6.4, 3.6, facecolor="#FAFAFA", edgecolor="#555555",
                  linewidth=1.4, linestyle="--")
    )
    ax.text(7.35, 3.62, "单元边界", fontsize=9, color="#555555", ha="left")

    # 电源轨
    ax.add_patch(Rectangle((0.8, 4.05), 6.4, 0.25, facecolor="#E69F00", edgecolor="none", alpha=0.85))
    ax.add_patch(Rectangle((0.8, 0.7), 6.4, 0.25, facecolor="#0072B2", edgecolor="none", alpha=0.85))
    ax.text(7.35, 4.17, "VDD 轨", fontsize=9, color="#B36B00", va="center")
    ax.text(7.35, 0.82, "VSS 轨", fontsize=9, color="#005A8C", va="center")

    # N 阱与衬底
    ax.add_patch(Rectangle((0.8, 2.5), 6.4, 1.55, facecolor="#DCEBF7", edgecolor="none", alpha=0.65))
    ax.add_patch(Rectangle((0.8, 0.95), 6.4, 1.55, facecolor="#F7E6D8", edgecolor="none", alpha=0.55))
    ax.text(1.0, 3.72, "N 阱（PMOS 区）", fontsize=9, color="#005A8C")
    ax.text(1.0, 1.08, "P 衬底（NMOS 区）", fontsize=9, color="#9A4A00")

    # 有源区
    for y in (2.65, 1.65):
        ax.add_patch(Rectangle((1.5, y), 4.9, 0.55, facecolor="#009E73", edgecolor="none", alpha=0.45))
    ax.text(6.55, 2.92, "有源区", fontsize=9, color="#006B4F", va="center")
    ax.text(6.55, 1.92, "有源区", fontsize=9, color="#006B4F", va="center")

    # 多晶硅栅
    for x in (2.6, 4.1, 5.6):
        ax.add_patch(Rectangle((x, 1.45), 0.28, 2.1, facecolor="#CC79A7", edgecolor="none", alpha=0.8))
    ax.text(4.25, 3.78, "多晶硅栅（垂直跨过有源区）", fontsize=9, color="#8E3D6B", ha="center")

    # 接触孔与金属
    for x in (1.75, 3.3, 4.8, 6.05):
        ax.add_patch(Rectangle((x, 2.82), 0.12, 0.12, facecolor="#333333", edgecolor="none"))
        ax.add_patch(Rectangle((x, 1.82), 0.12, 0.12, facecolor="#333333", edgecolor="none"))
    ax.plot([1.81, 1.81, 0.95], [2.88, 4.0, 4.0], color="#555555", linewidth=1.2)
    ax.plot([3.36, 3.36, 3.95], [1.88, 0.82, 0.82], color="#555555", linewidth=1.2)
    ax.text(7.35, 2.2, "接触孔与\n金属互连", fontsize=9, color="#333333", va="center")

    ax.text(4.0, 0.25, "同高不同宽：所有单元并排拼成逻辑行，电源轨上下贯通",
            fontsize=9, color=OKABE_ITO["grey"], ha="center")

    return save_svg(fig, "4.4", "cell-layout-anatomy", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.4）：单元结构、时序单元、特殊单元、表征与多电压域
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from common import PRIMARY, SECONDARY
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save, timing


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.6, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                                facecolor=fc, edgecolor=ec, linewidth=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _arr(ax, x0, y0, x1, y1, color="#444444", lw=1.1, ls="-", text=None, txy=None, fs=7.8):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls))
    if text is not None:
        ax.text(txy[0] if txy is not None else (x0 + x1) / 2,
                txy[1] if txy is not None else (y0 + y1) / 2 + 0.12,
                text, ha="center", va="center", fontsize=fs, color=color)


def _wave(ax, levels, y, color=PRIMARY, level=0.28, lw=1.6):
    xs, ys = [], []
    prev = None
    for t0, t1, lv in levels:
        yy = y + level if lv else y - level
        if prev is None:
            xs.append(t0)
            ys.append(yy)
        else:
            xs.extend([t0, t0])
            ys.extend([prev, yy])
        xs.append(t1)
        ys.append(yy)
        prev = yy
    ax.plot(xs, ys, color=color, lw=lw)


def _cell_row_tiling(output_dir: Path | None) -> Path:
    """2.1 基本概念：同高不同宽的标准单元并排拼成逻辑行。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.4)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    ax.set_title("同高不同宽：标准单元像瓷砖一样拼成行", fontsize=11)
    cells = [
        ("INV_X1", 1.0, "#EAF2F8"),
        ("NAND2_X1", 1.6, "#E8F5EE"),
        ("DFF_X1", 2.4, "#FFF4E0"),
        ("AOI21_X1", 1.8, "#F3E8F2"),
    ]
    row_w = 8.8
    for row_y in (2.35, 0.75):
        ax.add_patch(Rectangle((0.5, row_y + 1.24), row_w, 0.12, facecolor=ORANGE, alpha=0.85, lw=0))
        ax.add_patch(Rectangle((0.5, row_y - 0.12), row_w, 0.12, facecolor=PRIMARY, alpha=0.85, lw=0))
        x = 0.5
        for name, w, fc in cells:
            ax.add_patch(Rectangle((x, row_y), w, 1.2, facecolor=fc, edgecolor="#555555", lw=1.1))
            ax.text(x + w / 2, row_y + 0.6, name, ha="center", va="center", fontsize=7.8)
            x += w
        ax.add_patch(Rectangle((x, row_y), 0.5 + row_w - x, 1.2, facecolor="#F7F7F7",
                               edgecolor="#AAAAAA", lw=0.9, linestyle="--"))
        ax.text((x + 0.5 + row_w) / 2, row_y + 0.6, "其他单元", ha="center", va="center",
                fontsize=7.8, color="#777777")
    ax.annotate("", xy=(0.28, 2.35), xytext=(0.28, 3.55),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(0.1, 2.95, "行高 H", rotation=90, ha="center", va="center", fontsize=8)
    ax.text(9.4, 3.65, "VDD 轨", fontsize=8, color="#B36B00", va="center", ha="left")
    ax.text(9.4, 2.29, "VSS 轨", fontsize=8, color=PRIMARY, va="center", ha="left")
    ax.text(4.9, 0.15, "所有单元等高、宽可不同；电源轨上下对齐贯通，自动布局工具把上万个单元拼成行",
            ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.4", "cell-row-tiling", output_dir)


def _cell_basic_gates(output_dir: Path | None) -> Path:
    """3.1 基本逻辑单元：六种常用门符号与布尔表达式。"""
    import schemdraw.elements as elm
    import schemdraw.logic as lg

    fig, axes = panel_grid(6, ncols=3, width=2.9, height=1.9)
    specs = [
        ("反相器 INV", "Y = !A", "not"),
        ("与非门 NAND2", "Y = !(A & B)", "nand"),
        ("或非门 NOR2", "Y = !(A | B)", "nor"),
        ("与门 AND2", "Y = A & B", "and"),
        ("或门 OR2", "Y = A | B", "or"),
        ("异或门 XOR2", "Y = A ^ B", "xor"),
    ]
    for ax, (title, expr, kind) in zip(axes, specs):
        def builder(d, kind=kind):
            if kind == "not":
                d += lg.Not()
                g = d.elements[-1]
                d += elm.Line().at(g.in1).left().length(0.6).label("A", loc="left", ofst=(-0.1, 0.12))
                d += elm.Line().at(g.out).right().length(0.6).label("Y", loc="right", ofst=(0.1, 0.12))
            else:
                gate = {"nand": lg.Nand(2), "nor": lg.Nor(2), "and": lg.And(2),
                        "or": lg.Or(2), "xor": lg.Xor(2)}[kind]
                d += gate
                g = d.elements[-1]
                d += elm.Line().at(g.in1).left().length(0.45).label("A", loc="left")
                d += elm.Line().at(g.in2).left().length(0.45).label("B", loc="left")
                d += elm.Line().at(g.out).right().length(0.45).label("Y", loc="right")
        circuit(ax, builder, fontsize=8.5)
        ax.set_title(f"{title}：{expr}", fontsize=9)
    return save(fig, "4.4", "cell-basic-gates", output_dir)


def _cell_aoi_oai(output_dir: Path | None) -> Path:
    """3.2 复合逻辑单元：AOI21、OAI21 与 MUX2 的门级构成。"""
    fig, axes = panel_grid(3, width=3.2, height=2.8)
    for ax in axes:
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 3.4)
        ax.axis("off")
    ax = axes[0]
    ax.set_title("AOI21（与或非）", fontsize=9.5)
    _box(ax, 1.2, 2.2, 1.2, 0.8, "AND2")
    _box(ax, 3.4, 1.75, 1.2, 0.95, "NOR2", "#E8F5EE", GREEN)
    _arr(ax, 0.2, 2.8, 1.2, 2.8)
    _arr(ax, 0.2, 2.4, 1.2, 2.4)
    ax.text(0.15, 2.98, "A", fontsize=8)
    ax.text(0.15, 2.58, "B", fontsize=8)
    _arr(ax, 2.4, 2.6, 3.4, 2.45)
    _arr(ax, 0.2, 2.1, 3.4, 2.1)
    ax.text(0.15, 2.28, "C", fontsize=8)
    _arr(ax, 4.6, 2.22, 5.7, 2.22)
    ax.text(5.75, 2.22, "Y", fontsize=8.5, va="center")
    ax.text(2.8, 0.8, "Y = !((A & B) | C)", ha="center", fontsize=9)

    ax = axes[1]
    ax.set_title("OAI21（或与非）", fontsize=9.5)
    _box(ax, 1.2, 2.2, 1.2, 0.8, "OR2")
    _box(ax, 3.4, 1.75, 1.2, 0.95, "NAND2", "#E8F5EE", GREEN)
    _arr(ax, 0.2, 2.8, 1.2, 2.8)
    _arr(ax, 0.2, 2.4, 1.2, 2.4)
    ax.text(0.15, 2.98, "A", fontsize=8)
    ax.text(0.15, 2.58, "B", fontsize=8)
    _arr(ax, 2.4, 2.6, 3.4, 2.45)
    _arr(ax, 0.2, 2.1, 3.4, 2.1)
    ax.text(0.15, 2.28, "C", fontsize=8)
    _arr(ax, 4.6, 2.22, 5.7, 2.22)
    ax.text(5.75, 2.22, "Y", fontsize=8.5, va="center")
    ax.text(2.8, 0.8, "Y = !((A | B) & C)", ha="center", fontsize=9)

    ax = axes[2]
    ax.set_title("MUX2（二选一）", fontsize=9.5)
    _box(ax, 2.0, 2.0, 1.6, 1.0, "MUX2", "#FFF4E0", ORANGE)
    _arr(ax, 0.4, 2.7, 2.0, 2.7)
    _arr(ax, 0.4, 2.3, 2.0, 2.3)
    ax.text(0.3, 2.88, "A", fontsize=8)
    ax.text(0.3, 2.48, "B", fontsize=8)
    _arr(ax, 2.8, 1.45, 2.8, 2.0)
    ax.text(2.85, 1.3, "S", fontsize=8)
    _arr(ax, 3.6, 2.5, 5.6, 2.5)
    ax.text(5.65, 2.5, "Y", fontsize=8.5, va="center")
    ax.text(2.8, 1.0, "S=0 选 A，S=1 选 B", ha="center", fontsize=8)
    ax.text(2.8, 0.55, "Y = S ? B : A", ha="center", fontsize=9)
    return save(fig, "4.4", "cell-aoi-oai", output_dir)


def _cell_drive_strength(output_dir: Path | None) -> Path:
    """3.3 驱动能力分级：INV_X1/X2/X4/X8 同高不同宽；驱动、输入电容、面积与延迟的权衡。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.set_title("版图并排：同高、宽度随驱动强度增加", fontsize=9.5)
    names = ["INV_X1", "INV_X2", "INV_X4", "INV_X8"]
    widths = [1.2, 1.9, 2.8, 3.7]
    x = 0.5
    for i, (name, w) in enumerate(zip(names, widths)):
        ax1.add_patch(Rectangle((x, 1.4), w, 1.8, facecolor="#EAF2F8", edgecolor="#555555", lw=1.1))
        ax1.text(x + w / 2, 2.35, name, ha="center", va="center", fontsize=8)
        ax1.text(x + w / 2, 0.95, "X%d" % (2 ** i), ha="center", va="center", fontsize=8, color="#555555")
        x += w + 0.25
    ax1.add_patch(Rectangle((0.5, 3.24), x - 0.75, 0.12, facecolor=ORANGE, alpha=0.85, lw=0))
    ax1.add_patch(Rectangle((0.5, 1.24), x - 0.75, 0.12, facecolor=PRIMARY, alpha=0.85, lw=0))
    ax1.text(x - 0.65, 3.5, "VDD", fontsize=8, color="#B36B00")
    ax1.text(x - 0.65, 0.98, "VSS", fontsize=8, color=PRIMARY)
    ax1.text(5.0, 0.35, "宽度增加约与 X 成正比（示意，不按比例）", ha="center", fontsize=8)

    X = np.array([1, 2, 4, 8], dtype=float)
    ax2.plot(X, X, "o-", color=PRIMARY, label="驱动电流 / 输入电容 / 面积")
    ax2.plot(X, 1.0 / X, "s--", color=SECONDARY, label="带同一负载时的本级延迟")
    ax2.set_xscale("log", base=2)
    ax2.set_yscale("log")
    from matplotlib.ticker import NullFormatter

    ax2.set_xticks(X)
    ax2.set_xticklabels(["X1", "X2", "X4", "X8"])
    ax2.set_yticks([0.125, 0.25, 0.5, 1, 2, 4, 8])
    ax2.set_yticklabels(["0.125", "0.25", "0.5", "1", "2", "4", "8"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("驱动强度 X")
    ax2.set_ylabel("相对值（X1 = 1）")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, fontsize=7.5, loc="lower left")
    ax2.set_title("本级更快，但前级负载也更大", fontsize=9.5)
    ax2.text(1.1, 5.5, "输入电容、驱动电流、面积都随 X 增大", fontsize=7.8, color="#333333")
    return save(fig, "4.4", "cell-drive-strength", output_dir)


def _cell_master_slave_dff(output_dir: Path | None) -> Path:
    """4.1 触发器类型：主从两级锁存器构成上升沿 DFF（CLK/D/Q 时序为示意）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 4.2)
    ax1.axis("off")
    ax1.set_title("主从结构：只在时钟上升沿更新 Q", fontsize=9.5)
    _box(ax1, 1.4, 2.3, 2.0, 1.0, "主锁存器\nCLK=0 透明", "#EAF2F8")
    _box(ax1, 4.7, 2.3, 2.0, 1.0, "从锁存器\nCLK=1 透明", "#FFF4E0", ORANGE)
    _arr(ax1, 0.3, 2.8, 1.4, 2.8)
    ax1.text(0.25, 3.0, "D", fontsize=9)
    _arr(ax1, 3.4, 2.8, 4.7, 2.8)
    _arr(ax1, 6.7, 2.8, 7.7, 2.8)
    ax1.text(7.65, 3.0, "Q", fontsize=9)
    ax1.plot([1.0, 3.9], [1.1, 1.1], color=PRIMARY, lw=1.1)
    ax1.text(0.85, 1.1, "CLK", ha="right", va="center", fontsize=8.5, color=PRIMARY)
    ax1.add_patch(Circle((2.4, 1.1), 0.12, facecolor="white", edgecolor=PRIMARY, lw=1.1))
    ax1.text(2.58, 1.36, "反相", ha="left", fontsize=7, color=PRIMARY)
    _arr(ax1, 2.4, 1.22, 2.4, 2.3, color=PRIMARY)
    _arr(ax1, 3.9, 1.1, 3.9, 2.3, color=PRIMARY)
    ax1.text(4.0, 0.35, "上升沿前主锁存器采样 D，上升沿后从锁存器把它送到 Q；沿之间 Q 保持不变",
             ha="center", fontsize=7.8)

    ax2.set_xlim(0, 6.2)
    ax2.set_ylim(0.2, 4.0)
    for y, name in ((3.0, "CLK"), (2.0, "D"), (1.0, "Q")):
        ax2.text(-0.15, y, name, ha="right", va="center", fontsize=8.5)
    _wave(ax2, [(0, 1, 0), (1, 2, 1), (2, 3, 0), (3, 4, 1), (4, 5, 0), (5, 6, 1)], 3.0, PRIMARY)
    _wave(ax2, [(0, 1.6, 0), (1.6, 4.2, 1), (4.2, 6, 0)], 2.0, PRIMARY)
    _wave(ax2, [(0, 3.3, 0), (3.3, 6, 1)], 1.0, SECONDARY)
    ax2.axvline(3, color=ORANGE, ls="--", lw=1.0)
    ax2.text(3.05, 3.62, "上升沿采样", fontsize=7.8, color=ORANGE)
    ax2.annotate("", xy=(3.3, 1.4), xytext=(3.0, 1.4),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=0.9))
    ax2.text(3.55, 1.36, "$T_{cq}$", fontsize=8, color=SECONDARY)
    ax2.set_xlabel("时间 (ns)", fontsize=8.5)
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--", alpha=0.5)
    ax2.set_title("沿采样波形", fontsize=9.5)
    for spine in ("left", "right"):
        ax2.spines[spine].set_visible(False)
    return save(fig, "4.4", "cell-master-slave-dff", output_dir)


def _cell_transparent_latch(output_dir: Path | None) -> Path:
    """4.2 锁存器：EN=1 透明跟随、EN=0 交叉耦合反相器保持。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4, width_ratios=[1.3, 1.1])
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 4.0)
    ax1.axis("off")
    ax1.set_title("透明锁存器：开关 + 交叉耦合反相器", fontsize=9.5)
    _box(ax1, 1.2, 2.3, 1.8, 0.9, "传输门 TG\nEN=1 导通", "#EAF2F8")
    _box(ax1, 3.7, 2.3, 1.5, 0.9, "存储节点", "#FFF4E0", ORANGE)
    _box(ax1, 3.6, 0.9, 1.7, 0.8, "交叉耦合反相器\nEN=0 时保持", "#E8F5EE")
    _arr(ax1, 0.3, 2.75, 1.2, 2.75)
    ax1.text(0.25, 2.95, "D", fontsize=9)
    _arr(ax1, 3.0, 2.75, 3.7, 2.75)
    _arr(ax1, 5.2, 2.75, 6.5, 2.75)
    ax1.text(6.55, 2.75, "Q", fontsize=9, va="center")
    _arr(ax1, 4.15, 2.3, 4.15, 1.7, color=GREEN)
    _arr(ax1, 4.85, 1.7, 4.85, 2.3, color=GREEN)
    _arr(ax1, 0.8, 1.5, 2.1, 2.3, color=PRIMARY)
    ax1.text(0.65, 1.7, "EN", fontsize=8, color=PRIMARY)
    ax1.text(4.0, 0.3, "EN=1 时 Q 跟随 D；EN=0 时反馈环锁住当前值", ha="center", fontsize=8)

    ax2.set_xlim(0, 6.2)
    ax2.set_ylim(0.2, 3.6)
    for y, name in ((3.0, "EN"), (2.0, "D"), (1.0, "Q")):
        ax2.text(-0.15, y, name, ha="right", va="center", fontsize=8.5)
    _wave(ax2, [(0, 3, 1), (3, 6, 0)], 3.0, PRIMARY)
    _wave(ax2, [(0, 1, 0), (1, 2.5, 1), (2.5, 4, 0), (4, 5, 1), (5, 6, 0)], 2.0, PRIMARY)
    _wave(ax2, [(0, 1, 0), (1, 2.5, 1), (2.5, 6, 0)], 1.0, SECONDARY)
    ax2.axvline(3, color=GREY, ls="--", lw=1.0)
    ax2.text(1.5, 0.45, "透明：跟随 D", ha="center", fontsize=7.8, color=GREEN)
    ax2.text(4.5, 0.45, "保持：D 变 Q 不变", ha="center", fontsize=7.8, color=SECONDARY)
    ax2.set_xlabel("时间 (ns)", fontsize=8.5)
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--", alpha=0.5)
    ax2.set_title("电平透明波形", fontsize=9.5)
    for spine in ("left", "right"):
        ax2.spines[spine].set_visible(False)
    return save(fig, "4.4", "cell-transparent-latch", output_dir)


def _cell_dff_timing(output_dir: Path | None) -> Path:
    """4.3 时序单元参数：T_cq、T_setup、T_hold、最小脉宽；同步/异步复位对比。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 5.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.5, wspace=0.25)
    ax_t = fig.add_subplot(gs[0, :])
    ax_c1 = fig.add_subplot(gs[1, 0])
    ax_c2 = fig.add_subplot(gs[1, 1])

    ax_t.set_xlim(-0.5, 8.2)
    ax_t.set_ylim(0.45, 4.35)
    for y, name in ((3.0, "CLK"), (2.0, "D"), (1.0, "Q")):
        ax_t.text(-0.15, y, name, ha="right", va="center", fontsize=9)
    clk = [(0, 1, 0), (1, 2, 1), (2, 3, 0), (3, 4, 1), (4, 5, 0), (5, 6, 1), (6, 7, 0), (7, 8, 1)]
    _wave(ax_t, clk, 3.0, PRIMARY)
    _wave(ax_t, [(0, 2.2, 0), (2.2, 3.4, 1), (3.4, 6.4, 0), (6.4, 8, 1)], 2.0, PRIMARY)
    _wave(ax_t, [(0, 3.35, 0), (3.35, 8, 1)], 1.0, SECONDARY)
    ax_t.axvline(3, color=ORANGE, ls="--", lw=1.0)
    ax_t.text(3.05, 3.98, "采样上升沿", fontsize=8, color=ORANGE)
    ax_t.add_patch(Rectangle((2.5, 1.64), 0.5, 0.72, facecolor=ORANGE, alpha=0.22, lw=0))
    ax_t.add_patch(Rectangle((3.0, 1.64), 0.3, 0.72, facecolor=PURPLE, alpha=0.22, lw=0))
    ax_t.annotate("", xy=(3.0, 2.48), xytext=(2.5, 2.48),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax_t.annotate("", xy=(3.3, 2.48), xytext=(3.0, 2.48),
                  arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.0))
    ax_t.text(2.4, 2.48, "$T_{setup}$", ha="right", va="center", fontsize=8, color=ORANGE)
    ax_t.text(3.42, 2.48, "$T_{hold}$", ha="left", va="center", fontsize=8, color=PURPLE)
    ax_t.annotate("", xy=(3.35, 1.48), xytext=(3.0, 1.48),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax_t.text(3.55, 1.55, "$T_{cq}$ = 0.35 ns", fontsize=8, color=SECONDARY)
    ax_t.annotate("", xy=(2.0, 3.55), xytext=(1.0, 3.55),
                  arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax_t.text(1.5, 3.72, "最小高电平宽度（高/低各 1 ns）", ha="center", fontsize=7.8, color="#333333")
    ax_t.set_xlabel("时间 (ns)", fontsize=9)
    ax_t.set_yticks([])
    ax_t.grid(True, axis="x", ls="--", alpha=0.5)
    ax_t.set_title("DFF 时序：采样沿前的建立窗、沿后的保持窗、沿到输出的 $T_{cq}$", fontsize=10)
    for spine in ("left", "right"):
        ax_t.spines[spine].set_visible(False)

    def _mini_axes(ax, title):
        ax.set_xlim(0, 6.4)
        ax.set_ylim(0.7, 3.6)
        ax.axis("off")
        ax.set_title(title, fontsize=9.5)

    _mini_axes(ax_c1, "同步复位 DFFR_S：复位进 D 端 MUX")
    _box(ax_c1, 1.2, 2.2, 1.3, 0.8, "MUX2", "#EAF2F8")
    _box(ax_c1, 3.7, 2.2, 1.4, 0.8, "DFF", "#FFF4E0", ORANGE)
    _arr(ax_c1, 0.2, 2.8, 1.2, 2.8)
    ax_c1.text(0.18, 2.98, "D", fontsize=8)
    _arr(ax_c1, 0.2, 2.4, 1.2, 2.4)
    ax_c1.text(0.18, 2.58, "0", fontsize=8)
    _arr(ax_c1, 1.85, 1.3, 1.85, 2.2)
    ax_c1.text(1.9, 1.15, "RST 选通", fontsize=7.8)
    _arr(ax_c1, 2.5, 2.6, 3.7, 2.6)
    _arr(ax_c1, 4.4, 1.5, 4.4, 2.2)
    ax_c1.text(4.45, 1.35, "CLK", fontsize=7.8)
    _arr(ax_c1, 5.1, 2.6, 6.0, 2.6)
    ax_c1.text(6.0, 2.6, "Q", fontsize=8, va="center")
    ax_c1.text(3.1, 0.85, "要等下一个时钟沿才清零", ha="center", fontsize=8, color="#333333")

    _mini_axes(ax_c2, "异步复位 DFFR_A：复位直接进 CLR 端")
    _box(ax_c2, 2.2, 2.2, 2.0, 0.9, "DFF\n(CLR)", "#FFF4E0", ORANGE)
    _arr(ax_c2, 0.3, 2.75, 2.2, 2.75)
    ax_c2.text(0.28, 2.93, "D", fontsize=8)
    _arr(ax_c2, 2.8, 1.4, 2.8, 2.2)
    ax_c2.text(2.85, 1.25, "CLK", fontsize=7.8)
    _arr(ax_c2, 3.7, 1.4, 3.7, 2.2, color=SECONDARY)
    ax_c2.text(3.75, 1.25, "RST/CLR", fontsize=7.8, color=SECONDARY)
    _arr(ax_c2, 4.2, 2.75, 5.8, 2.75)
    ax_c2.text(5.8, 2.75, "Q", fontsize=8, va="center")
    ax_c2.text(3.2, 0.85, "不依赖时钟沿，复位有效立即清零", ha="center", fontsize=8, color="#333333")
    return save(fig, "4.4", "cell-dff-timing", output_dir)


def _cell_scan_cell(output_dir: Path | None) -> Path:
    """5.1 扫描单元：D/SI 经 MUX 进 DFF；多个单元首尾级联成扫描链。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.0, 1.25])
    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0.7, 4.0)
    ax1.axis("off")
    ax1.set_title("扫描单元 SFF：MUX 选 D 或 SI", fontsize=9.5)
    _box(ax1, 1.3, 2.1, 1.4, 1.1, "MUX2\nSE 选择", "#EAF2F8")
    _box(ax1, 3.6, 2.1, 1.5, 1.1, "DFF", "#FFF4E0", ORANGE)
    _arr(ax1, 0.2, 2.95, 1.3, 2.95)
    ax1.text(0.18, 3.12, "D", fontsize=8.5)
    _arr(ax1, 0.2, 2.4, 1.3, 2.4, color=SECONDARY)
    ax1.text(0.18, 2.57, "SI", fontsize=8.5, color=SECONDARY)
    _arr(ax1, 2.0, 1.2, 2.0, 2.1)
    ax1.text(2.05, 1.05, "SE", fontsize=8.5)
    _arr(ax1, 2.7, 2.65, 3.6, 2.65)
    _arr(ax1, 4.35, 1.2, 4.35, 2.1)
    ax1.text(4.4, 1.05, "CLK", fontsize=8.5)
    _arr(ax1, 5.1, 2.65, 5.9, 2.65)
    ax1.text(5.92, 2.65, "Q", fontsize=8.5, va="center")
    ax1.text(3.1, 0.72, "SE=0 正常功能选 D；SE=1 测试模式选 SI", ha="center", fontsize=8)

    ax2.set_xlim(0, 10.6)
    ax2.set_ylim(0.6, 4.0)
    ax2.axis("off")
    ax2.set_title("扫描链：SI 进、逐级移位、SO 出", fontsize=9.5)
    xs = [0.6, 3.0, 5.4, 7.8]
    for i, x in enumerate(xs):
        _box(ax2, x, 1.9, 1.7, 1.0, "SFF%d" % (i + 1), "#FFF4E0", ORANGE)
    _arr(ax2, 0.05, 2.4, 0.6, 2.4)
    ax2.text(0.32, 2.62, "SI", ha="center", fontsize=8)
    for i in range(3):
        _arr(ax2, xs[i] + 1.7, 2.4, xs[i + 1], 2.4)
    _arr(ax2, xs[3] + 1.7, 2.4, 10.2, 2.4)
    ax2.text(10.15, 2.62, "SO", ha="right", fontsize=8)
    ax2.plot([0.2, 10.2], [3.35, 3.35], color=PRIMARY, lw=1.1)
    ax2.plot([0.2, 10.2], [1.25, 1.25], color=SECONDARY, lw=1.1)
    for x in xs:
        ax2.plot([x + 0.85, x + 0.85], [3.35, 2.9], color=PRIMARY, lw=0.8, ls=":")
        ax2.plot([x + 0.85, x + 0.85], [1.25, 1.9], color=SECONDARY, lw=0.8, ls=":")
    ax2.text(0.15, 3.52, "CLK", fontsize=8, color=PRIMARY)
    ax2.text(0.15, 1.02, "SE", fontsize=8, color=SECONDARY)
    ax2.text(5.2, 0.7, "SE=1 时整条链当移位寄存器，SI 的数据一拍一拍移到 SO", ha="center", fontsize=8)
    return save(fig, "4.4", "cell-scan-cell", output_dir)


def _cell_icg(output_dir: Path | None) -> Path:
    """5.2 时钟门控单元：锁存器 + 与门；对比无锁存器直接 AND 产生的窄脉冲。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.6, 4.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.6], hspace=0.55, wspace=0.25)
    ax_c = fig.add_subplot(gs[:, 0])
    ax_w1 = fig.add_subplot(gs[0, 1])
    ax_w2 = fig.add_subplot(gs[1, 1])

    ax_c.set_xlim(0, 7)
    ax_c.set_ylim(0.6, 4.2)
    ax_c.axis("off")
    ax_c.set_title("ICG：锁存器 + 与门", fontsize=10)
    _box(ax_c, 1.4, 2.4, 2.2, 0.9, "锁存器 Latch\nCLK=0 时透明", "#EAF2F8")
    _box(ax_c, 4.3, 2.4, 1.1, 0.9, "AND", "#E8F5EE", GREEN)
    _arr(ax_c, 0.2, 2.85, 1.4, 2.85)
    ax_c.text(0.2, 3.05, "EN", fontsize=8.5)
    _arr(ax_c, 3.6, 2.85, 4.3, 2.85)
    _arr(ax_c, 5.4, 2.85, 6.5, 2.85)
    ax_c.text(6.5, 2.85, "GCLK", fontsize=8.5, va="center")
    _arr(ax_c, 2.5, 1.2, 2.5, 2.4)
    ax_c.text(2.55, 1.05, "CLK", fontsize=8.5)
    ax_c.plot([2.5, 4.85], [1.2, 1.2], color=PRIMARY, lw=1.1)
    _arr(ax_c, 4.85, 1.2, 4.85, 2.4, color=PRIMARY)
    ax_c.text(3.5, 0.8, "EN 在 CLK 低时通过锁存器，\nCLK 高时被挡住", ha="center", fontsize=7.5)

    rows1 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "EN", "kind": "levels", "levels": [(0, 0.5, 0), (0.5, 3.5, 1), (3.5, 8, 0)]},
        {"name": "GCLK", "kind": "levels", "levels": [(0, 1, 0), (1, 2, 1), (2, 3, 0), (3, 4, 1), (4, 8, 0)], "color": SECONDARY},
    ]
    timing(ax_w1, rows1, t_max=8)
    ax_w1.set_title("有锁存器：EN 在 CLK 高时变化，GCLK 脉冲仍完整", fontsize=9)
    rows2 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "GCLK", "kind": "levels", "levels": [(0, 1, 0), (1, 2, 1), (2, 3, 0), (3, 3.5, 1), (3.5, 8, 0)], "color": SECONDARY},
    ]
    timing(ax_w2, rows2, t_max=8, marks=[(3.5, "窄脉冲")])
    ax_w2.set_title("无锁存器：直接 AND，EN 掉下时切出窄脉冲", fontsize=9)
    return save(fig, "4.4", "cell-icg", output_dir)


def _cell_level_shifter(output_dir: Path | None) -> Path:
    """5.3 电平转换单元：0.8 V 逻辑域到 1.8 V 高压域（交叉耦合 PMOS 结构）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0.5, 4.3)
    ax1.axis("off")
    ax1.set_title("LV 到 HV 电平转换（交叉耦合 PMOS）", fontsize=9.5)
    ax1.add_patch(Rectangle((0.2, 0.8), 2.9, 3.1, facecolor="#EAF2F8", edgecolor=PRIMARY,
                            lw=0.9, ls="--", alpha=0.6))
    ax1.add_patch(Rectangle((3.5, 0.8), 5.4, 3.1, facecolor="#FFF4E0", edgecolor=ORANGE,
                            lw=0.9, ls="--", alpha=0.6))
    ax1.text(0.35, 3.7, "LV 域 0.8 V", fontsize=8, color=PRIMARY)
    ax1.text(3.65, 3.7, "HV 域 1.8 V", fontsize=8, color="#B36B00")
    _box(ax1, 0.5, 2.0, 1.4, 0.8, "反相器\n(VDD_L)", "#EAF2F8")
    _box(ax1, 3.8, 2.5, 1.5, 0.7, "NMOS1\n栅=A", "#F4F4F4", "#555555")
    _box(ax1, 3.8, 1.4, 1.5, 0.7, "NMOS2\n栅=!A", "#F4F4F4", "#555555")
    _box(ax1, 5.8, 1.65, 1.9, 1.3, "交叉耦合\nPMOS 对\n(接 VDD_H)", "#E8F5EE", GREEN)
    _arr(ax1, 0.3, 2.8, 0.5, 2.55)
    ax1.text(0.28, 2.95, "A", fontsize=8.5)
    _arr(ax1, 1.2, 2.0, 1.2, 1.5, color=PRIMARY)
    ax1.text(1.2, 1.32, "!A", fontsize=8, color=PRIMARY, ha="center")
    _arr(ax1, 1.9, 2.4, 3.8, 2.85)
    ax1.plot([1.2, 3.0, 3.0], [1.5, 1.5, 1.75], color=PRIMARY, lw=1.0)
    _arr(ax1, 3.0, 1.75, 3.8, 1.75)
    _arr(ax1, 5.3, 2.85, 5.8, 2.5)
    _arr(ax1, 5.3, 1.75, 5.8, 1.95)
    _arr(ax1, 7.7, 2.3, 8.9, 2.3)
    ax1.text(8.9, 2.3, "OUT", fontsize=8.5, va="center")
    ax1.text(4.5, 0.5, "A=1 时 NMOS1 拉低一侧，\n交叉耦合把另一侧拉到 VDD_H，OUT 变 1.8 V",
             ha="center", fontsize=7.5)

    t = np.linspace(0, 4, 400)
    a = 0.8 * ((t % 2) >= 1)
    out = 1.8 * ((t % 2) >= 1.15)
    ax2.plot(t, a, color=PRIMARY, lw=1.8, label="LV 域输入 A")
    ax2.plot(t, out, color=SECONDARY, lw=1.8, label="HV 域输出 OUT")
    ax2.set_yticks([0, 0.8, 1.8])
    ax2.set_ylim(-0.1, 2.7)
    ax2.set_xlim(0, 4)
    ax2.set_xlabel("时间", fontsize=8.5)
    ax2.set_ylabel("电压 (V)", fontsize=8.5)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=2)
    ax2.set_title("逻辑不变，幅度抬高", fontsize=9.5)
    return save(fig, "4.4", "cell-level-shifter", output_dir)


def _cell_isolation(output_dir: Path | None) -> Path:
    """5.4 隔离单元：AND 型钳位 0、OR 型钳位 1；关断域断电时输出保持已知电平。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.0, 1.4])
    ax1.set_xlim(0, 7)
    ax1.set_ylim(0.6, 4.3)
    ax1.axis("off")
    ax1.set_title("两种隔离单元", fontsize=9.5)
    ax1.text(3.5, 4.05, "隔离使能有效时，输出被钳到已知电平", ha="center", fontsize=7.8)
    _box(ax1, 2.2, 3.0, 1.2, 0.7, "AND", "#E8F5EE", GREEN)
    _box(ax1, 2.2, 1.3, 1.2, 0.7, "OR", "#EAF2F8")
    ax1.text(0.2, 3.35, "关断域信号", fontsize=7.8)
    _arr(ax1, 1.1, 3.35, 2.2, 3.35)
    _arr(ax1, 2.8, 2.5, 2.8, 3.0)
    ax1.text(2.9, 2.4, "ISO_EN=0", fontsize=7.5)
    _arr(ax1, 3.4, 3.35, 4.8, 3.35)
    ax1.text(4.85, 3.35, "OUT=0", fontsize=8, va="center")
    ax1.text(0.2, 1.65, "关断域信号", fontsize=7.8)
    _arr(ax1, 1.1, 1.65, 2.2, 1.65)
    _arr(ax1, 2.8, 0.85, 2.8, 1.3)
    ax1.text(2.9, 0.75, "ISO_EN=1", fontsize=7.5)
    _arr(ax1, 3.4, 1.65, 4.8, 1.65)
    ax1.text(4.85, 1.65, "OUT=1", fontsize=8, va="center")

    rows = [
        {"name": "关断域", "kind": "levels", "levels": [(0, 1.5, 1), (1.5, 3, 0), (3, 4.5, "x"), (4.5, 6, 1)]},
        {"name": "ISO_EN", "kind": "levels", "levels": [(0, 3, 0), (3, 6, 1)], "color": ORANGE},
        {"name": "OUT_AND", "kind": "levels", "levels": [(0, 1.5, 1), (1.5, 3, 0), (3, 6, 0)], "color": GREEN},
        {"name": "OUT_OR", "kind": "levels", "levels": [(0, 1.5, 1), (1.5, 3, 0), (3, 6, 1)], "color": PRIMARY},
    ]
    timing(ax2, rows, t_max=6, marks=[(3, "断电")])
    ax2.set_title("电源关断期间：输出被钳位，不随浮空信号翻转", fontsize=9)
    return save(fig, "4.4", "cell-isolation", output_dir)


def _cell_delay(output_dir: Path | None) -> Path:
    """5.5 延时单元：缓冲链 + 额外电容，用于修 hold 或调相位。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.2, width_ratios=[1.15, 1.0])
    ax1.set_xlim(0, 7.5)
    ax1.set_ylim(0.6, 3.8)
    ax1.axis("off")
    ax1.set_title("延时单元：缓冲链 + 负载电容", fontsize=9.5)
    _box(ax1, 0.8, 2.1, 1.4, 0.8, "反相器1", "#EAF2F8")
    _box(ax1, 3.0, 2.1, 1.4, 0.8, "反相器2", "#EAF2F8")
    _arr(ax1, 0.2, 2.5, 0.8, 2.5)
    ax1.text(0.18, 2.68, "IN", fontsize=8.5)
    _arr(ax1, 2.2, 2.5, 3.0, 2.5)
    _arr(ax1, 4.4, 2.5, 5.8, 2.5)
    ax1.text(5.85, 2.5, "OUT", fontsize=8.5, va="center")
    ax1.plot([2.6, 2.6], [2.1, 1.55], color="#555555", lw=1.1)
    ax1.plot([2.45, 2.75], [1.55, 1.55], color="#555555", lw=1.6)
    ax1.plot([2.45, 2.75], [1.38, 1.38], color="#555555", lw=1.6)
    ax1.text(2.85, 1.3, "额外电容", fontsize=7.5, color="#555555")
    ax1.text(3.6, 0.85, "多出的门延迟 + 电容负载 = 延时 $t_d$，用于修 hold 或调相位",
             ha="center", fontsize=7.8)

    rows = [
        {"name": "IN", "kind": "levels", "levels": [(0, 1, 0), (1, 2, 1), (2, 4, 0)]},
        {"name": "OUT", "kind": "levels", "levels": [(0, 1.4, 0), (1.4, 2.4, 1), (2.4, 4, 0)], "color": SECONDARY},
    ]
    timing(ax2, rows, t_max=4)
    ax2.annotate("", xy=(1.4, -0.5), xytext=(1.0, -0.5),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax2.text(1.2, -0.47, "$t_d$", ha="center", fontsize=8.5, color=ORANGE)
    ax2.set_title("输出边沿整体后移 $t_d$", fontsize=9.5)
    return save(fig, "4.4", "cell-delay", output_dir)


def _cell_timing_lut(output_dir: Path | None) -> Path:
    """6.1 时序表征：7x7 查找表插值点 (30 ps, 5 fF) 得 22 ps，表外为外推区。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.4)
    load = np.linspace(1, 15, 200)
    slew = np.linspace(10, 100, 200)
    C, S = np.meshgrid(load, slew)
    delay = 4 + 0.25 * S + 1.2 * C + 0.03 * S * C
    cf = ax.contourf(C, S, delay, levels=14, cmap="viridis")
    cb = fig.colorbar(cf, ax=ax, fraction=0.046)
    cb.set_label("延迟 (ps)")
    c_nodes = [1, 2, 4, 6, 8, 10, 12]
    s_nodes = [10, 20, 30, 40, 50, 60, 70]
    CC, SS = np.meshgrid(c_nodes, s_nodes)
    ax.plot(CC, SS, "o", color="white", ms=3.2, alpha=0.8)
    ax.plot([1, 12, 12, 1, 1], [10, 10, 70, 70, 10], color="white", ls="--", lw=1.0)
    ax.plot([5], [30], "*", color=ORANGE, ms=15, mec="white", mew=0.8)
    ax.annotate("插值点 (30 ps, 5 fF)\n查表得 22 ps", xy=(5, 30), xytext=(1.6, 50), fontsize=8.5,
                color="black", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.0))
    ax.axvspan(12, 15, color="white", alpha=0.28, hatch="///", lw=0)
    ax.axhspan(70, 100, color="white", alpha=0.28, hatch="///", lw=0)
    ax.text(13.4, 85, "索引越界\n外推区", ha="center", va="center", fontsize=8, color="#333333")
    ax.text(1.4, 90, "白点：7x7 表采样点", fontsize=8, color="#333333")
    ax.set_xlabel("输出负载电容 $C_{load}$ (fF)")
    ax.set_ylabel("输入转换时间 $S_{in}$ (ps)")
    ax.set_title("延迟查找表：slew 与负载二维插值，表外只能外推", fontsize=10)
    return save(fig, "4.4", "cell-timing-lut", output_dir)


def _cell_power_char(output_dir: Path | None) -> Path:
    """6.2 功耗表征：每次翻转能量 E_i 的电流脉冲 + 恒定漏电；内部功耗随频率线性增长。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4, width_ratios=[1.2, 1.0])
    t = np.linspace(0, 4, 1200)
    base = 0.08
    cur = np.full_like(t, base)
    for tc in (1.0, 2.0, 3.0):
        cur += 1.1 * np.exp(-((t - tc) / 0.045) ** 2)
    ax1.plot(t, cur, color=PRIMARY, lw=1.5)
    ax1.fill_between(t, base, cur, color=PRIMARY, alpha=0.18, lw=0)
    for tc in (1.0, 2.0, 3.0):
        ax1.axvline(tc, color=GREY, ls=":", lw=0.8)
    ax1.annotate("脉冲面积 = 翻转能量 $E_i$", xy=(1.0, 1.1), xytext=(0.15, 1.42), fontsize=8,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(0.15, 0.16, "恒定漏电 $I_{leakage}$", fontsize=8, color="#555555")
    ax1.set_xlim(0, 4)
    ax1.set_ylim(0, 1.55)
    ax1.set_xlabel("时间")
    ax1.set_ylabel("电源电流 $i_{DD}$")
    ax1.grid(True, ls="--")
    ax1.set_title("翻转频率 $f_i$ 越高，脉冲越密", fontsize=9.5)

    f = np.linspace(0, 1.0, 100)
    ax2.plot(f, 0.5 * f, color=PRIMARY, lw=1.8, label="内部功耗 $\\propto f$")
    ax2.axhline(0.05, color=SECONDARY, lw=1.8, ls="--", label="漏电功耗（与 f 无关）")
    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 0.55)
    ax2.set_xlabel("翻转频率 f（归一化）")
    ax2.set_ylabel("功耗（归一化）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax2.set_title("内部功耗随频率线性增长，漏电恒定", fontsize=9.5)
    return save(fig, "4.4", "cell-power-char", output_dir)


def _cell_area(output_dir: Path | None) -> Path:
    """6.3 面积表征：单元面积 = Width x Height；行高由轨道数决定（9~12 track）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])
    ax1.set_xlim(0, 6.5)
    ax1.set_ylim(0.4, 4.4)
    ax1.axis("off")
    ax1.set_title("单元面积 = Width x Height", fontsize=9.5)
    ax1.add_patch(Rectangle((1.4, 1.4), 3.2, 2.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    for k in range(1, 6):
        ax1.plot([1.4, 4.6], [1.4 + k * 2.0 / 6, 1.4 + k * 2.0 / 6], color=PRIMARY, lw=0.5, alpha=0.35)
    ax1.text(3.0, 2.4, "单元", ha="center", va="center", fontsize=10)
    ax1.annotate("", xy=(4.6, 1.0), xytext=(1.4, 1.0),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax1.text(3.0, 0.7, "Width（随功能与驱动变化）", ha="center", fontsize=8)
    ax1.annotate("", xy=(1.0, 3.4), xytext=(1.0, 1.4),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax1.text(0.75, 2.4, "Height", rotation=90, ha="center", va="center", fontsize=8)
    ax1.text(5.15, 2.4, "高：\n9~12\ntrack", ha="left", va="center", fontsize=8)

    ax2.set_xlim(0, 5.5)
    ax2.set_ylim(0, 4.4)
    ax2.axis("off")
    ax2.set_title("轨道数决定行高", fontsize=9.5)
    ax2.add_patch(Rectangle((0.6, 1.0), 1.6, 1.8, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
    ax2.add_patch(Rectangle((3.0, 1.0), 1.6, 2.4, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(1.4, 1.9, "9-track", ha="center", va="center", fontsize=8.5)
    ax2.text(3.8, 2.2, "12-track", ha="center", va="center", fontsize=8.5)
    ax2.text(1.4, 0.65, "矮、密度高", ha="center", fontsize=7.8)
    ax2.text(3.8, 0.65, "高、驱动与布线资源多", ha="center", fontsize=7.8)
    ax2.text(2.75, 3.75, "同功能下 12-track 面积更大", ha="center", fontsize=8)
    return save(fig, "4.4", "cell-area", output_dir)


def _cell_inv_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：INV_X1 从 Liberty 查表到 LEF 摆放再到 GDS 版图（数值取自正文）。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=3.6)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("走一遍：INV_X1 从库文件到版图", fontsize=11)
    steps = [
        ("1. 查 Liberty", "用 (30 ps, 5 fF) 在\n7x7 表插值：上升 22 ps\n下降 19 ps；按 PVT\n（工艺/电压/温度）取表", "#EAF2F8", PRIMARY),
        ("2. 算路径", "把 22 ps 计入路径；\n若超时钟周期，\n换 INV_X2 或 LVT", "#FFF4E0", ORANGE),
        ("3. 放 LEF", "按 LEF 宽高摆进\n单元行，引脚落到\n布线网格", "#E8F5EE", GREEN),
        ("4. 连 GDS", "调用单元 GDS，\nDRC 查间距，LVS\n比对版图与网表", "#F3E8F2", PURPLE),
    ]
    xs = [0.3, 2.95, 5.6, 8.25]
    for x, (title, body, fc, ec) in zip(xs, steps):
        _box(ax, x, 2.0, 2.3, 1.55, "", fc, ec)
        ax.text(x + 1.15, 3.3, title, ha="center", va="center", fontsize=8.8, color=ec)
        ax.text(x + 1.15, 2.62, body, ha="center", va="center", fontsize=7.6, color="#222222")
    for x in xs[:-1]:
        _arr(ax, x + 2.3, 2.78, x + 2.65, 2.78)
    _box(ax, 0.3, 0.55, 10.25, 0.85,
         "结果：典型 corner 延迟 22 ps；慢 corner 变 31 ps（多 9 ps），仍在约束内",
         "#FFF6CC", "#B36B00", fs=9)
    ax.text(5.5, 1.55, "检查点：查表前确认 slew/load 单位与表头一致；索引越界会外推；换单元后重跑 STA",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.4", "cell-inv-walkthrough", output_dir)


def _cell_liberty_structure(output_dir: Path | None) -> Path:
    """Liberty 库文件格式：各字段对应综合/仿真/功耗工具的哪一项数据。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    ax.set_title("Liberty 文件结构：每个字段被工具拿去算什么", fontsize=11)
    _box(ax, 0.3, 2.0, 2.0, 1.1, "library\n工艺/电压/温度/单位", "#FFF4E0", ORANGE, fs=8.5)
    fields = [
        ("cell (INV_X1)\narea : 0.5", "面积"),
        ("pin (A)\ndirection / capacitance", "输入电容：算前级负载"),
        ("pin (Y)\nfunction : (!A)", "功能：仿真与综合"),
        ("timing ()\ncell_rise / rise_transition", "时序表：延迟与转换时间"),
        ("leakage_power\nvalue", "漏电功耗"),
    ]
    ys = [4.15, 3.35, 2.55, 1.75, 0.95]
    for (left, right), y in zip(fields, ys):
        _box(ax, 3.1, y, 3.0, 0.62, left, "#EAF2F8", PRIMARY, fs=8)
        _box(ax, 7.1, y, 3.3, 0.62, right, "#E8F5EE", GREEN, fs=8)
        _arr(ax, 2.3, 2.55, 3.1, y + 0.31)
        _arr(ax, 6.1, y + 0.31, 7.1, y + 0.31)
    return save(fig, "4.4", "cell-liberty-structure", output_dir)


def _cell_multi_vt_path(output_dir: Path | None) -> Path:
    """8.2 多阈值电压设计策略：关键路径用 LVT 抢时间，非关键路径用 HVT 省漏电。"""
    fig, (ax,) = panel_grid(1, width=8.0, height=3.2)
    ax.set_xlim(0, 1.15)
    ax.set_ylim(0.0, 3.05)
    ax.barh([2.0], [0.92], left=0, height=0.42, color=SECONDARY, alpha=0.85)
    ax.barh([1.0], [0.45], left=0, height=0.42, color=GREEN, alpha=0.85)
    ax.axvline(1.0, color=PRIMARY, ls="--", lw=1.3)
    ax.text(1.0, 2.86, "时钟周期 $T_{clk}$ = 1.0 ns", ha="right", fontsize=8.5, color=PRIMARY)
    ax.text(0.03, 2.0, "关键路径（LVT）", ha="left", va="center", fontsize=8.5, color="white")
    ax.text(0.03, 1.0, "非关键路径（HVT）", ha="left", va="center", fontsize=8, color="white")
    ax.text(0.48, 1.0, "延迟 0.45 ns，slack 0.55 ns", ha="left", va="center", fontsize=8, color="#333333")
    ax.text(0.94, 2.3, "延迟 0.92 ns，slack 0.08 ns", ha="right", va="center", fontsize=8, color=SECONDARY)
    ax.set_yticks([2.0, 1.0], ["关键路径", "非关键路径"])
    ax.set_xlabel("时间 (ns)")
    ax.set_title("混合阈值：关键路径 LVT 满足时序，非关键路径 HVT 降漏电", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    ax.text(0.55, 0.4, "slack = 时钟周期 - 路径延迟；slack 小 = 关键路径，必须用快单元",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.4", "cell-multi-vt-path", output_dir)


def _cell_vt_tradeoff(output_dir: Path | None) -> Path:
    """8.3 阈值电压对性能的影响：LVT/SVT/HVT 的亚阈值曲线与漏电柱状对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.15, 1.0])
    vgs = np.linspace(0, 0.5, 400)
    cases = [("LVT（低阈值）", 0.25, SECONDARY), ("SVT（标准）", 0.35, PRIMARY), ("HVT（高阈值）", 0.45, GREEN)]
    for name, vth, c in cases:
        i = 1e-4 * 10 ** ((vgs - vth) / 0.1)
        ax1.semilogy(vgs, i, color=c, lw=1.8, label=name)
    ax1.set_xlim(0, 0.5)
    ax1.set_ylim(1e-8, 1e-1)
    from matplotlib.ticker import NullFormatter

    ax1.set_yticks([1e-8, 1e-6, 1e-4, 1e-2, 1e-1])
    ax1.set_yticklabels(["1e-8", "1e-6", "1e-4", "1e-2", "0.1"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("栅源电压 $V_{GS}$ (V)")
    ax1.set_ylabel("漏极电流 $I_{DS}$ (A，对数刻度)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, fontsize=7.5, loc="lower right")
    ax1.text(0.02, 2e-3, "同电压下 LVT 电流最大\n（如 $V_{GS}$=0.4 V）", fontsize=8, color="#333333")
    ax1.set_title("同电压下 LVT 电流大、开启早", fontsize=9.5)

    names = ["HVT", "SVT", "LVT"]
    leak = [1, 10, 100]
    ax2.bar(names, leak, color=[GREEN, PRIMARY, SECONDARY], width=0.55)
    for i, v in enumerate(leak):
        ax2.text(i, v * 1.15, "%dx" % v, ha="center", fontsize=8.5)
    ax2.set_yscale("log")
    ax2.set_ylim(0.5, 250)
    from matplotlib.ticker import NullFormatter

    ax2.set_yticks([1, 10, 100])
    ax2.set_yticklabels(["1", "10", "100"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_ylabel("相对漏电（HVT = 1，对数）")
    ax2.set_xlabel("速度换漏电：LVT 最快但漏电最高", fontsize=8)
    ax2.set_title("$V_{TH}$ 每降 100 mV，漏电约 x10", fontsize=9.5)
    ax2.grid(True, axis="y", which="both", ls="--")
    return save(fig, "4.4", "cell-vt-tradeoff", output_dir)


def _cell_voltage_domains(output_dir: Path | None) -> Path:
    """9.1 多电压域：核心/存储/IO 域与边界上的电平转换、隔离单元。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("多电压域芯片平面：跨域边界要放 LS 与 ISO", fontsize=11)
    ax.add_patch(Rectangle((0.3, 0.9), 9.4, 4.0, facecolor="#FAFAFA", edgecolor="#555555", lw=1.4))
    ax.add_patch(Rectangle((0.7, 1.3), 4.8, 3.2, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax.text(3.1, 2.9, "核心逻辑\n0.6~0.9 V", ha="center", va="center", fontsize=10)
    ax.add_patch(Rectangle((6.6, 3.2), 2.9, 1.3, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax.text(8.05, 3.85, "存储器\n0.8~1.0 V", ha="center", va="center", fontsize=9.5)
    ax.add_patch(Rectangle((6.6, 1.3), 2.9, 1.4, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
    ax.text(8.05, 2.0, "I/O 接口\n1.8 / 2.5 / 3.3 V", ha="center", va="center", fontsize=9.5)
    for y in (3.85, 2.0):
        ax.add_patch(Rectangle((5.9, y - 0.22), 0.4, 0.44, facecolor=PURPLE, edgecolor="white", lw=0.8))
        ax.text(6.1, y + 0.4, "LS+ISO", ha="center", fontsize=7.2, color=PURPLE)
    _arr(ax, 5.5, 3.85, 6.6, 3.85)
    _arr(ax, 5.5, 2.0, 6.6, 2.0)
    ax.text(3.1, 1.55, "核心到存储/IO 的信号都要跨电压域", ha="center", fontsize=8, color="#333333")
    ax.text(0.5, 0.45, "紫块：LS = 电平转换单元（跨域必放）；ISO = 隔离单元（关断域输出钳到已知电平）",
            fontsize=8.2, color="#333333")
    return save(fig, "4.4", "cell-voltage-domains", output_dir)


def _cell_dvfs(output_dir: Path | None) -> Path:
    """9.2 电压缩放：动态功耗与 V^2 f 成正比，同频下降压带来平方级收益。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    f = np.linspace(0.4, 2.0, 300)
    v = 0.6 + 0.2 * f
    p_fixed = f / 2.0
    p_dvfs = (v / 1.0) ** 2 * f / 2.0
    ax.plot(f, p_fixed, color=PRIMARY, lw=1.8, label="只降频：电压保持 1.0 V")
    ax.plot(f, p_dvfs, color=SECONDARY, lw=1.8, label="DVFS：同时降压")
    ax.plot([1.0], [0.5], "o", color=PRIMARY, ms=6)
    ax.plot([1.0], [0.32], "o", color=SECONDARY, ms=6)
    ax.annotate("1 GHz：只降频功耗 50%", xy=(1.0, 0.5), xytext=(1.25, 0.7), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("1 GHz、0.8 V：功耗 32%", xy=(1.0, 0.32), xytext=(1.15, 0.22), fontsize=8,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0.4, 2.0)
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("工作频率 (GHz)")
    ax.set_ylabel("归一化功耗（2 GHz、1.0 V 为 1）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("动态功耗 $P \\propto V^2 f$：降压带来平方级收益", fontsize=10)
    ax.text(1.15, 0.06, "AVS 按 PVT 自动调压；Razor 检测时序错误逼近临界电压", fontsize=7.8, color="#333333")
    return save(fig, "4.4", "cell-dvfs", output_dir)


def _cell_evolution(output_dir: Path | None) -> Path:
    """10 单元库的演化：工艺节点越先进，单元数与特殊版本越多（数值取正文表格）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    nodes = ["180nm", "90nm", "28nm", "7nm", "3nm"]
    counts = [250, 650, 1500, 4000, 5000]
    feats = ["基本逻辑", "多 Vt", "多电压域", "FINFET", "GAA"]
    colors = [SKY, GREEN, PRIMARY, ORANGE, SECONDARY]
    bars = ax.bar(nodes, counts, color=colors, width=0.58, alpha=0.85)
    for i, (b, c) in enumerate(zip(bars, counts)):
        label = "5000+" if i == len(counts) - 1 else str(c)
        ax.text(b.get_x() + b.get_width() / 2, c + 90, label, ha="center", fontsize=8.5)
    ax.set_xticks(range(len(nodes)), [f"{n}\n{f}" for n, f in zip(nodes, feats)])
    ax.set_ylim(0, 5800)
    ax.set_ylabel("单元数（个）")
    ax.set_xlabel("工艺节点")
    ax.set_title("单元库随工艺演进：从几百个基本单元到几千个特殊版本", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "4.4", "cell-evolution", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(VIEWS_DOT, "4.4", "cell-views", output_dir),
        _layout_anatomy(output_dir),
        _cell_row_tiling(output_dir),
        _cell_basic_gates(output_dir),
        _cell_aoi_oai(output_dir),
        _cell_drive_strength(output_dir),
        _cell_master_slave_dff(output_dir),
        _cell_transparent_latch(output_dir),
        _cell_dff_timing(output_dir),
        _cell_scan_cell(output_dir),
        _cell_icg(output_dir),
        _cell_level_shifter(output_dir),
        _cell_isolation(output_dir),
        _cell_delay(output_dir),
        _cell_timing_lut(output_dir),
        _cell_power_char(output_dir),
        _cell_area(output_dir),
        _cell_inv_walkthrough(output_dir),
        _cell_liberty_structure(output_dir),
        _cell_multi_vt_path(output_dir),
        _cell_vt_tradeoff(output_dir),
        _cell_voltage_domains(output_dir),
        _cell_dvfs(output_dir),
        _cell_evolution(output_dir),
    ]
