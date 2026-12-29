"""3.12 流水线处理器：五级流水时空图、冒险与转发、完整数据通路。"""

from pathlib import Path

import matplotlib.patches as mp
import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    dot_graph,
    flow_nodes,
    heatmap,
    panel_grid,
    save,
    timing,
)

CHAPTERS = ["3.12"]

STAGE_COLORS = {
    "IF": OKABE_ITO["sky_blue"],
    "ID": OKABE_ITO["orange"],
    "EX": OKABE_ITO["vermillion"],
    "MEM": OKABE_ITO["blue"],
    "WB": OKABE_ITO["bluish_green"],
}

ROWS = [
    ("lw  x1, 0(x2)", 5.0, [(1, "IF"), (2, "ID"), (3, "EX"), (4, "MEM"), (5, "WB")]),
    ("add x3, x1, x4", 4.0, [(2, "IF"), (3, "ID"), (4, "停顿"), (5, "EX"), (6, "MEM"), (7, "WB")]),
    ("sub x5, x3, x6", 3.0, [(3, "IF"), (4, "IF 冻结"), (5, "ID"), (6, "EX"), (7, "MEM"), (8, "WB")]),
    ("and x7, x5, x8", 2.0, [(5, "IF"), (6, "ID"), (7, "EX"), (8, "MEM"), (9, "WB")]),
]


def _five_stage_hazard_timing(output_dir: Path | None) -> Path:
    """原有图：五级流水线 load-use 停顿与转发时空图（保留不动）。"""
    global plt
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.0, 5.4))

    width, height = 0.9, 0.62
    for label, y, cells in ROWS:
        ax.text(-0.15, y + height / 2, label, ha="right", va="center", fontsize=9.5,
                family="monospace")
        for cycle, stage in cells:
            x = cycle - 1 + 0.05
            if stage in STAGE_COLORS:
                face, text, hatch = STAGE_COLORS[stage], "black", None
                alpha = 0.85
            elif stage == "停顿":
                face, text, hatch, alpha = "#F2F2F2", SECONDARY, "///", 1.0
            else:  # IF 冻结
                face, text, hatch, alpha = "#F2F2F2", OKABE_ITO["grey"], "///", 1.0
            ax.add_patch(
                plt.Rectangle((x, y), width, height, facecolor=face, edgecolor="white",
                              linewidth=1.2, alpha=alpha, hatch=hatch)
            )
            ax.text(x + width / 2, y + height / 2, stage, ha="center", va="center",
                    fontsize=8.5, color=text if stage not in STAGE_COLORS else "white")

    # 气泡行
    ax.text(-0.15, 1.0 + height / 2, "气泡", ha="right", va="center", fontsize=9.5)
    ax.add_patch(
        plt.Rectangle((4 - 1 + 0.05, 1.0), width, height, facecolor="#F2F2F2",
                      edgecolor=SECONDARY, linewidth=1.2, hatch="///")
    )
    ax.text(4 - 0.5, 1.0 + height / 2, "EX 空转", ha="center", va="center",
            fontsize=8, color=SECONDARY)

    # 转发箭头
    def arrow(start, end, text, text_xy):
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops=dict(
                arrowstyle="-|>", color=ACCENT, linewidth=1.6,
                connectionstyle="arc3,rad=0.18",
            ),
        )
        ax.text(
            text_xy[0],
            text_xy[1],
            text,
            ha="center",
            fontsize=7.8,
            color=ACCENT,
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"),
        )

    arrow((3.5, 5.0), (4.5, 4.0 + height), "MEM/WB→EX 转发 42", (4.35, 4.79))
    arrow((4.5, 4.0), (5.5, 3.0 + height), "EX/MEM→EX 转发 50", (5.15, 3.79))

    # 周期刻度
    for c in range(1, 11):
        ax.text(c - 0.5, 5.95, str(c), ha="center", fontsize=9, color=OKABE_ITO["grey"])
        ax.plot([c - 0.5, c - 0.5], [0.7, 5.85], color=OKABE_ITO["grey"],
                linewidth=0.5, linestyle=":")

    ax.text(0.4, 6.3, "周期", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(-0.2, 10.0)
    ax.set_ylim(0.5, 6.55)
    ax.axis("off")
    ax.set_title("五级流水线：load-use 停顿 1 拍，其余 RAW 靠转发", fontsize=12, pad=14)

    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=STAGE_COLORS[s], edgecolor="none")
        for s in ("IF", "ID", "EX", "MEM", "WB")
    ]
    ax.legend(handles, ["IF 取指", "ID 译码", "EX 执行", "MEM 访存", "WB 写回"],
              loc="lower left", ncol=5, frameon=False, fontsize=8.5,
              bbox_to_anchor=(0.0, -0.04))
    ax.text(6.0, 0.62, "稳态吞吐：除气泡外每周期完成一条，IPC ≈ 1",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "3.12", "five-stage-hazard-timing", output_dir)


# ---------------------------------------------------------------------------
# 新增通用小工具（时空格、方框、箭头）
# ---------------------------------------------------------------------------

STAGE_NAMES = {"IF": "IF 取指", "ID": "ID 译码", "EX": "EX 执行", "MEM": "MEM 访存", "WB": "WB 写回"}


def _kind_style(kind: str):
    if kind in STAGE_COLORS:
        return STAGE_COLORS[kind], "white", None, "white"
    if kind == "stall":
        return "#EFEFEF", "#555555", "///", "#999999"
    if kind == "bubble":
        return "#F7F7F7", "#555555", "///", "#999999"
    if kind == "freeze":
        return "#FFF4D6", "#7A5C00", "..", "#E69F00"
    if kind == "flush":
        return "#FCE4D6", "#B34700", "xx", "#D55E00"
    if kind == "conflict":
        return "#F8D7DA", "#9B1C1C", "xx", "#D55E00"
    if kind == "hold":
        return "#E8F5EE", "#1F6B4A", None, "#009E73"
    if kind == "bit1":
        return "#D9EFE5", "#1F6B4A", None, "#009E73"
    if kind == "bit0":
        return "#F0F0F0", "#555555", None, "#999999"
    return "#FFFFFF", "#333333", None, "#CCCCCC"


def _draw_spacetime(
    ax,
    rows,
    n_cycles,
    *,
    cell_w=1.0,
    row_h=0.85,
    fontsize=8.5,
    label_fontsize=9.5,
    left_pad=1.0,
    title=None,
):
    """rows: [{"label": str, "cells": [(cycle, text, kind[, fontsize]), ...]}]。"""
    n = len(rows)
    for i, row in enumerate(rows):
        y = (n - 1 - i) * row_h
        ax.text(-0.1, y + row_h / 2, row["label"], ha="right", va="center",
                fontsize=label_fontsize)
        for item in row["cells"]:
            cycle, text, kind = item[0], item[1], item[2]
            fs = item[3] if len(item) > 3 else fontsize
            x = (cycle - 1) * cell_w + 0.04
            w = cell_w - 0.08
            h = row_h - 0.14
            face, tcolor, hatch, edge = _kind_style(kind)
            ax.add_patch(mp.Rectangle((x, y + 0.07), w, h, facecolor=face, edgecolor=edge,
                                      linewidth=1.0, hatch=hatch, zorder=2))
            ax.text(x + w / 2, y + 0.07 + h / 2, text, ha="center", va="center",
                    fontsize=fs, color=tcolor, zorder=3, linespacing=1.05)
    for c in range(1, n_cycles + 1):
        ax.plot([(c - 1) * cell_w, (c - 1) * cell_w], [-0.04, n * row_h - 0.04],
                color="#DDDDDD", lw=0.6, ls=":", zorder=1)
        ax.text((c - 0.5) * cell_w, n * row_h + 0.08, str(c), ha="center", va="bottom",
                fontsize=9, color=GREY)
    ax.plot([n_cycles * cell_w, n_cycles * cell_w], [-0.04, n * row_h - 0.04],
            color="#DDDDDD", lw=0.6, ls=":", zorder=1)
    ax.text(-0.1, n * row_h + 0.08, "周期", ha="right", va="bottom", fontsize=9, color=GREY)
    ax.set_xlim(-left_pad, n_cycles * cell_w + 0.08)
    ax.set_ylim(-0.06, n * row_h + 0.5)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11)


def _cell_center(cycle, row_index, n_rows, cell_w=1.0, row_h=0.85):
    y = (n_rows - 1 - row_index) * row_h + row_h / 2
    return (cycle - 0.5) * cell_w, y


def _box(ax, x, y, w, h, text, face="#EAF2F8", edge=PRIMARY, fontsize=8.5, lw=1.2,
         text_color="#222222", zorder=2):
    ax.add_patch(mp.Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw, zorder=zorder))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=text_color, zorder=zorder + 1, linespacing=1.15)


def _arrow(ax, p1, p2, color="#333333", lw=1.3, ls="-", rad=0.0, ms=10, zorder=1):
    ax.annotate("", xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                                connectionstyle=f"arc3,rad={rad}", mutation_scale=ms),
                zorder=zorder)


def _poly_arrow(ax, pts, color="#333333", lw=1.3, ls="-", zorder=1):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=zorder)
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                                mutation_scale=10),
                zorder=zorder)


def _stage_legend(ax, loc="lower left", ncol=5, fontsize=8.5, bbox=(0.0, -0.06)):
    handles = [
        mp.Patch(facecolor=STAGE_COLORS[s], edgecolor="none",
                 label=f"{STAGE_NAMES[s]}（{d}）")
        for s, d in (("IF", 2), ("ID", 1), ("EX", 2), ("MEM", 4), ("WB", 1))
    ]
    ax.legend(handles=handles, loc=loc, ncol=ncol, frameon=False, fontsize=fontsize,
              bbox_to_anchor=bbox)


# ---------------------------------------------------------------------------
# 1.1 切成五段
# ---------------------------------------------------------------------------


def _five_stage_spacetime(output_dir: Path | None) -> Path:
    """五级时空图：各段延迟 2/1/2/4/1，时钟周期由最慢段 MEM=4 决定（替换 4 级旧图）。"""
    plt = setup_matplotlib()
    fig, (ax_d, ax_t) = plt.subplots(
        2, 1, figsize=(11.5, 5.8), gridspec_kw={"height_ratios": [1.0, 3.0]}
    )

    # 上：各段延迟条
    delays = [("IF", 2), ("ID", 1), ("EX", 2), ("MEM", 4), ("WB", 1)]
    x = 0.0
    for stage, d in delays:
        ax_d.add_patch(mp.Rectangle((x, 0.35), d, 0.5, facecolor=STAGE_COLORS[stage],
                                    edgecolor="white", lw=1.4))
        ax_d.text(x + d / 2, 0.6, f"{stage}  {d}", ha="center", va="center",
                  fontsize=9.5, color="white")
        x += d
    ax_d.text(7.0, 1.02, "最慢段 MEM = 4 -> 时钟周期取 4", ha="center", va="bottom",
              fontsize=9.5, color=SECONDARY)
    ax_d.text(5.0, 0.05, "五段延迟之和 = 10（单周期时钟）", ha="center", va="bottom",
              fontsize=9, color="#555555")
    ax_d.set_xlim(-0.2, 10.2)
    ax_d.set_ylim(0.0, 1.28)
    ax_d.axis("off")
    ax_d.set_title("五级切分：每段延迟 2 / 1 / 2 / 4 / 1，节拍由最慢的访存段决定", fontsize=11)

    # 下：五级时空图
    rows = []
    for i in range(1, 5):
        cells = [(c, s, s) for c, s in zip(range(i, i + 5), ("IF", "ID", "EX", "MEM", "WB"))]
        rows.append({"label": f"指令{i}", "cells": cells})
    _draw_spacetime(ax_t, rows, 9, cell_w=1.0, row_h=0.85, fontsize=8.5,
                    label_fontsize=10, left_pad=0.9)
    # 满载标注
    ax_t.annotate("充满后每周期完成一条（IPC = 1）",
                  xy=(7.5, 0.9), xytext=(5.8, -0.45), fontsize=9, color=ACCENT,
                  arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2))
    ax_t.text(1.2, -0.45, "第 5 拍起五段全满", fontsize=9, color="#555555")
    _stage_legend(ax_t, loc="upper right", bbox=(0.0, 1.06))
    fig.tight_layout()
    return save(fig, "3.12", "five-stage-spacetime", output_dir)


# ---------------------------------------------------------------------------
# 1.2 性能计算
# ---------------------------------------------------------------------------


def _stage_delay_clock(output_dir: Path | None) -> Path:
    """各段延迟柱状图与时钟周期对比：max=4，单周期=10。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.7)

    stages = ["IF", "ID", "EX", "MEM", "WB"]
    vals = [2, 1, 2, 4, 1]
    bars = ax1.bar(stages, vals, color=[STAGE_COLORS[s] for s in stages], width=0.62)
    ax1.axhline(4, color=SECONDARY, ls="--", lw=1.4)
    ax1.text(4.35, 4.12, "时钟周期 = 4", color=SECONDARY, ha="right", fontsize=9)
    ax1.annotate("瓶颈：访存段 4", xy=(3, 4), xytext=(1.4, 4.75), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.1, str(v), ha="center", fontsize=9)
    ax1.set_ylim(0, 5.4)
    ax1.set_xlabel("流水段")
    ax1.set_ylabel("延迟（相对单位）")
    ax1.set_title("各段延迟：最慢段决定节拍", fontsize=10)
    ax1.grid(True, axis="y", ls="--")

    ax2.bar([0, 1], [10, 4], color=[GREY, PRIMARY], width=0.55)
    ax2.text(0, 10.2, "10", ha="center", fontsize=10)
    ax2.text(1, 4.2, "4", ha="center", fontsize=10)
    ax2.set_xticks([0, 1], ["单周期", "流水线"])
    ax2.set_ylim(0, 12.6)
    ax2.set_ylabel("时钟周期（相对单位）")
    ax2.set_title("时钟周期：10 降到 4", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.text(0.5, 11.6, "理想加速比上限 = 10 / 4 = 2.5", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(0.5, 10.75, "段越均衡，越接近段数 5", ha="center", fontsize=8.5, color="#555555")
    return save(fig, "3.12", "stage-delay-clock", output_dir)


# ---------------------------------------------------------------------------
# 1.3 流水线寄存器
# ---------------------------------------------------------------------------


def _pipeline_registers(output_dir: Path | None) -> Path:
    """五段之间四个流水线寄存器各锁存什么。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.8, 4.4))
    stages = [("IF", "IF 取指"), ("ID", "ID 译码"), ("EX", "EX 执行"),
              ("MEM", "MEM 访存"), ("WB", "WB 写回")]
    xs = [1.1, 3.9, 6.7, 9.5, 12.3]
    for (key, label), x in zip(stages, xs):
        _box(ax, x - 0.75, 2.55, 1.5, 0.95, label, face=STAGE_COLORS[key], edge="white",
             fontsize=9.5, text_color="white")
    regs = [
        (2.45, "IF/ID", "指令字\nPC+4"),
        (5.25, "ID/EX", "寄存器数据\n立即数、控制"),
        (8.05, "EX/MEM", "ALU 结果\n写数据、访存控制"),
        (10.85, "MEM/WB", "加载数据 / ALU 结果\n写回目标 rd"),
    ]
    for x, name, content in regs:
        ax.add_patch(mp.Rectangle((x - 0.22, 2.2), 0.44, 1.65, facecolor="#FFF4E0",
                                  edgecolor=ORANGE, lw=1.4, zorder=3))
        ax.text(x, 3.98, name, ha="center", va="bottom", fontsize=9.5, color=ORANGE)
        ax.text(x, 1.55, content, ha="center", va="center", fontsize=8.5, color="#333333",
                bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF9EF", edgecolor=ORANGE, lw=0.8))
    for i in range(4):
        _arrow(ax, (xs[i] + 0.75, 3.02), (regs[i][0] - 0.22, 3.02), color="#555555", lw=1.3)
        _arrow(ax, (regs[i][0] + 0.22, 3.02), (xs[i + 1] - 0.75, 3.02), color="#555555", lw=1.3)
    ax.text(6.7, 4.55, "数据与控制信号一起被段间寄存器锁存，逐段向右传", ha="center",
            fontsize=10.5, color="#333333")
    ax.set_xlim(0.1, 13.3)
    ax.set_ylim(0.95, 4.8)
    ax.axis("off")
    return save(fig, "3.12", "pipeline-registers", output_dir)


# ---------------------------------------------------------------------------
# 2.1 结构冒险
# ---------------------------------------------------------------------------


def _structural_hazard(output_dir: Path | None) -> Path:
    """单端口存储器 IF/MEM 冲突 vs 哈佛结构分离 I/D 存储器。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.2))

    rows_a = [
        {"label": "指令1", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
                                    (4, "MEM 冲突", "conflict"), (5, "WB", "WB")]},
        {"label": "指令2", "cells": [(2, "IF", "IF"), (3, "ID", "ID"), (4, "EX", "EX"),
                                    (5, "MEM", "MEM"), (6, "WB", "WB")]},
        {"label": "指令3", "cells": [(3, "IF", "IF"), (4, "IF 冲突", "conflict"),
                                    (5, "ID", "ID"), (6, "EX", "EX")]},
    ]
    _draw_spacetime(ax1, rows_a, 6, left_pad=0.9, title="单端口存储器：周期4 IF 与 MEM 冲突", fontsize=8)
    ax1.set_ylim(-0.06, 3.35)
    ax1.annotate("同抢一个存储器", xy=(3.45, 2.45), xytext=(2.35, 3.05), fontsize=9,
                 color=SECONDARY, ha="center",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1))

    rows_b = [
        {"label": "指令1", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
                                    (4, "MEM\nD-mem", "hold"), (5, "WB", "WB")]},
        {"label": "指令2", "cells": [(2, "IF", "IF"), (3, "ID", "ID"), (4, "EX", "EX"),
                                    (5, "MEM", "MEM"), (6, "WB", "WB")]},
        {"label": "指令3", "cells": [(3, "IF", "IF"), (4, "IF\nI-mem", "hold"),
                                    (5, "ID", "ID"), (6, "EX", "EX")]},
    ]
    _draw_spacetime(ax2, rows_b, 6, left_pad=0.9, title="哈佛结构：I-mem / D-mem 分开，各走各的", fontsize=8)
    ax2.set_ylim(-0.06, 3.35)
    ax2.text(2.95, 3.05, "周期4 两条同时访存，不再冲突", fontsize=9, color=GREEN, ha="center")
    fig.tight_layout()
    return save(fig, "3.12", "structural-hazard", output_dir)


# ---------------------------------------------------------------------------
# 2.2 数据冒险：转发通路与无停顿时空图
# ---------------------------------------------------------------------------


def _forwarding_paths(output_dir: Path | None) -> Path:
    """两个旁路 MUX 各有三个来源：默认读值、EX/MEM、MEM/WB。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.9)
    for ax, mux, out_label, default_label in (
        (ax1, "旁路 MUX 1", "ALU 输入 1", "read_data1（rs1）"),
        (ax2, "旁路 MUX 2", "ALU 输入 2", "read_data2（rs2）"),
    ):
        srcs = [
            ("EX/MEM.ALU 结果\n（1 拍前）", 2.55, ORANGE),
            ("MEM/WB 结果\n（2 拍前）", 1.55, GREEN),
            (f"{default_label}\n（默认读值）", 0.55, PRIMARY),
        ]
        for label, y, color in srcs:
            _box(ax, 0.1, y, 1.75, 0.7, label, face="#FFFFFF", edge=color, fontsize=8)
            _arrow(ax, (1.85, y + 0.35), (2.55, 1.6), color=color, lw=1.3, rad=0.05)
        _box(ax, 2.55, 1.15, 1.15, 0.9, mux, face="#FFF4E0", edge=ORANGE, fontsize=9)
        _box(ax, 4.15, 1.2, 1.05, 0.8, out_label, face="#EAF2F8", edge=PRIMARY, fontsize=8.5)
        _arrow(ax, (3.7, 1.6), (4.15, 1.6), color="#333333", lw=1.4)
        ax.text(3.12, 0.72, "由转发单元选通", ha="center", fontsize=8.5, color=ORANGE)
        ax.set_xlim(0.0, 5.35)
        ax.set_ylim(0.3, 3.5)
        ax.axis("off")
        ax.set_title(f"{mux}：三选一", fontsize=10)
    return save(fig, "3.12", "forwarding-paths", output_dir)


def _data_hazard_forwarding(output_dir: Path | None) -> Path:
    """add 的结果经 EX/MEM→EX 转发给紧跟的 sub，无需停顿。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.6, 3.6))
    rows = [
        {"label": "add x1,x2,x3", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
                                           (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "sub x4,x1,x5", "cells": [(2, "IF", "IF"), (3, "ID", "ID"), (4, "EX", "EX"),
                                           (5, "MEM", "MEM"), (6, "WB", "WB")]},
    ]
    _draw_spacetime(ax, rows, 6, left_pad=2.5, fontsize=8.5, label_fontsize=9)
    ax.annotate("EX/MEM 转发 x1", xy=(3.5, 0.82), xytext=(2.2, 2.0), fontsize=8.5,
                color=ACCENT, ha="center",
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3,
                                connectionstyle="arc3,rad=0.15"))
    ax.text(0.15, -0.35, "add 在周期3末算出 x1；sub 周期3在 ID 读到的旧值不用，周期4 的 EX 直接取旁路值",
            fontsize=8.5, color="#555555")
    ax.text(4.9, -0.35, "无停顿：CPI 不受影响", fontsize=9, color=ACCENT)
    ax.set_ylim(-0.65, 2.35)
    return save(fig, "3.12", "data-hazard-forwarding", output_dir)


def _bubble_insertion(output_dir: Path | None) -> Path:
    """load-use 停一拍：左时空图 + 右三条硬件动作。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.0),
                                   gridspec_kw={"width_ratios": [1.75, 1.0]})
    rows = [
        {"label": "lw x1,0(x2)", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
                                          (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "add x3,x1,x4", "cells": [(2, "IF", "IF"), (3, "ID", "ID"),
                                           (4, "停顿", "stall"), (5, "EX", "EX"),
                                           (6, "MEM", "MEM"), (7, "WB", "WB")]},
        {"label": "气泡", "cells": [(4, "EX 空转", "bubble")]},
    ]
    _draw_spacetime(ax1, rows, 7, left_pad=2.4, fontsize=8, label_fontsize=9)
    ax1.set_ylim(-0.06, 3.2)
    ax1.annotate("冻结 PC 与 IF/ID", xy=(3.55, 1.72), xytext=(4.5, 2.95), fontsize=8.5,
                 color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1))

    ax2.axis("off")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 4)
    steps = [
        ("冻结 PC", "下周期仍取同一条指令"),
        ("冻结 IF/ID", "使用指令留在 ID，不被重复译码"),
        ("清零 ID/EX 控制位", "EX 段塞入气泡，RegWrite=0"),
    ]
    for i, (head, sub) in enumerate(steps):
        y = 3.1 - i * 1.05
        _box(ax2, 0.2, y - 0.35, 3.55, 0.75, f"{head}\n{sub}", face="#FFF4E0", edge=ORANGE,
             fontsize=8.5)
    ax2.set_title("周期4 冒险检测单元同时做三件事", fontsize=10)
    fig.tight_layout()
    return save(fig, "3.12", "bubble-insertion", output_dir)


def _load_use_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：lw→add→sub 的 load-use 停顿、转发与结果值。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(13.0, 5.2))
    rows = [
        {"label": "lw x1,0(x2)", "cells": [
            (1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
            (4, "MEM\n读 42", "MEM", 7.5), (5, "WB\nx1=42", "WB", 7.5)]},
        {"label": "add x3,x1,x4", "cells": [
            (2, "IF", "IF"), (3, "ID", "ID"), (4, "停顿\n停 1 拍", "stall", 7.5),
            (5, "EX\n42+8=50", "EX", 7.5), (6, "MEM", "MEM"), (7, "WB\nx3=50", "WB", 7.5)]},
        {"label": "sub x5,x3,x6", "cells": [
            (3, "IF", "IF"), (4, "冻结", "freeze", 7.5), (5, "ID", "ID"),
            (6, "EX\n50-2=48", "EX", 7.5), (7, "MEM", "MEM"), (8, "WB\nx5=48", "WB", 7.5)]},
    ]
    _draw_spacetime(ax, rows, 8, left_pad=2.4, fontsize=8, label_fontsize=9)
    ax.annotate("MEM/WB 转发 42", xy=(4.5, 1.68), xytext=(3.2, 2.95), fontsize=8.5,
                color=ACCENT, ha="center",
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3,
                                connectionstyle="arc3,rad=-0.15"))
    ax.annotate("EX/MEM 转发 50", xy=(5.5, 0.86), xytext=(6.35, 2.95), fontsize=8.5,
                color=ACCENT, ha="center",
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3,
                                connectionstyle="arc3,rad=0.15"))
    ax.text(0.05, -0.42, "周期4 只多花 1 个气泡周期；最终 x1=42、x3=50、x5=48",
            fontsize=9, color="#333333")
    ax.text(5.5, -0.42, "若漏判：add 读到旧 x1=0，得到 x3=8（错）", fontsize=9, color=SECONDARY)
    ax.set_ylim(-0.75, 3.15)
    return save(fig, "3.12", "load-use-walkthrough", output_dir)


# ---------------------------------------------------------------------------
# 2.3 控制冒险
# ---------------------------------------------------------------------------


def _beq_mispredict(output_dir: Path | None) -> Path:
    """beq 在 EX 才知方向，误预测时已取的两条指令被 flush。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.1))
    rows = [
        {"label": "beq x1,x2,target", "cells": [
            (1, "IF", "IF"), (2, "ID", "ID"), (3, "EX\n方向确定", "EX", 7.5),
            (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "下一条（错路径）", "cells": [
            (2, "IF", "IF"), (3, "ID 作废", "flush", 7.5)]},
        {"label": "再下一条（错路径）", "cells": [(3, "IF 作废", "flush", 7.5)]},
        {"label": "target", "cells": [
            (4, "IF", "IF"), (5, "ID", "ID"), (6, "EX", "EX"), (7, "MEM", "MEM")]},
    ]
    _draw_spacetime(ax, rows, 7, left_pad=2.9, fontsize=8, label_fontsize=8.5)
    ax.text(4.0, 1.7, "误预测代价 = 2 拍\n（两条被 flush）", ha="left", va="center",
            fontsize=9, color=SECONDARY)
    _arrow(ax, (3.95, 2.0), (3.05, 2.12), color=SECONDARY, lw=1.1)
    _arrow(ax, (3.95, 1.4), (3.05, 1.28), color=SECONDARY, lw=1.1)
    ax.text(0.05, -0.4, "分支方向在周期3 的 EX 末才知道；周期2、3 已取入的两条指令必须作废",
            fontsize=8.5, color="#555555")
    ax.set_ylim(-0.7, 3.35)
    return save(fig, "3.12", "beq-mispredict", output_dir)


# ---------------------------------------------------------------------------
# 3.1 分支判定移到 ID 段
# ---------------------------------------------------------------------------


def _branch_in_id(output_dir: Path | None) -> Path:
    """分支在 EX 解析（代价 2 拍）vs 在 ID 解析（代价 1 拍）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.4, 6.2))
    rows_ex = [
        {"label": "beq", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX\n解析", "EX", 7.5),
                                   (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "指令2", "cells": [(2, "IF", "IF"), (3, "ID 作废", "flush", 7.5)]},
        {"label": "指令3", "cells": [(3, "IF 作废", "flush", 7.5)]},
        {"label": "target", "cells": [(4, "IF", "IF"), (5, "ID", "ID"), (6, "EX", "EX")]},
    ]
    _draw_spacetime(ax1, rows_ex, 6, left_pad=1.2, fontsize=8, label_fontsize=9,
                    title="经典：分支在 EX 解析，误预测代价 2 拍")
    rows_id = [
        {"label": "beq", "cells": [(1, "IF", "IF"), (2, "ID\n解析", "ID", 7.5),
                                   (3, "EX", "EX"), (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "指令2", "cells": [(2, "IF", "IF"), (3, "ID 作废", "flush", 7.5)]},
        {"label": "target", "cells": [(3, "IF", "IF"), (4, "ID", "ID"), (5, "EX", "EX")]},
    ]
    _draw_spacetime(ax2, rows_id, 6, left_pad=1.2, fontsize=8, label_fontsize=9,
                    title="3.1 改良：ID 段加专用比较器，误预测代价降到 1 拍")
    fig.tight_layout()
    return save(fig, "3.12", "branch-in-id", output_dir)


# ---------------------------------------------------------------------------
# 3.3 更深的流水线
# ---------------------------------------------------------------------------


def _deeper_pipeline(output_dir: Path | None) -> Path:
    """流水线深度与误预测代价、相对时钟周期的趋势（示意值，用于说明趋势）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    depth = ["5 级", "10 级", "20 级", "31 级（P4）"]
    penalty = [2, 4, 8, 12]
    period = [1.0, 0.60, 0.35, 0.25]
    x = np.arange(len(depth))
    bars = ax.bar(x, penalty, width=0.5, color=SKY, alpha=0.85, label="误预测代价（拍，示意）")
    for b, v in zip(bars, penalty):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.2, str(v), ha="center", fontsize=9, color=PRIMARY)
    ax.set_xticks(x, depth)
    ax.set_xlabel("流水线级数")
    ax.set_ylabel("误预测代价（拍）")
    ax.set_ylim(0, 15)
    ax.grid(True, axis="y", ls="--")
    ax2 = ax.twinx()
    ax2.plot(x, period, "o-", color=SECONDARY, lw=1.8, label="相对时钟周期")
    for xi, p in zip(x, period):
        ax2.text(xi + 0.12, p + 0.04, f"{p:.2f}", fontsize=8.5, color=SECONDARY)
    ax2.set_ylabel("相对时钟周期（示意）")
    ax2.set_ylim(0, 1.25)
    ax.set_title("流水线越深：主频上去，误预测代价也上去", fontsize=10)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=8.5)
    ax.text(2.9, 13.2, "寄存器开销占比上升", ha="center", fontsize=8.5, color="#555555")
    return save(fig, "3.12", "deeper-pipeline", output_dir)


# ---------------------------------------------------------------------------
# 4.1 异常与中断
# ---------------------------------------------------------------------------


def _exception_vs_interrupt(output_dir: Path | None) -> Path:
    """同步异常绑定指令，异步中断在指令边界采样。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.8, 3.7))
    insts = [("I1 add", 0.3), ("I2 div", 2.3), ("I3 lw", 4.3), ("I4 add", 6.3)]
    for label, x in insts:
        _box(ax, x, 2.55, 1.5, 0.65, label, face="#EAF2F8", edge=PRIMARY, fontsize=9)
    # 同步异常：I2 在 EX 触发
    _arrow(ax, (3.05, 2.55), (3.05, 1.75), color=SECONDARY, lw=1.4)
    ax.text(3.05, 1.55, "异常：I2 自身触发（同步）\n绑定 I2，I2 之后作废", ha="center", va="top",
            fontsize=8.5, color=SECONDARY)
    # 异步中断：I3 执行期间到达，I3 完成后采样
    _arrow(ax, (5.4, 3.55), (5.4, 2.95), color=ORANGE, lw=1.4)
    ax.text(5.4, 3.65, "中断请求随时到达（异步）", ha="center", va="bottom", fontsize=8.5, color=ORANGE)
    _arrow(ax, (5.4, 2.55), (5.4, 1.75), color=ORANGE, lw=1.4, ls="--")
    ax.text(5.4, 1.55, "在指令边界采样：I3 执行完后响应", ha="center", va="top",
            fontsize=8.5, color=ORANGE)
    ax.set_xlim(0.0, 8.2)
    ax.set_ylim(0.35, 4.15)
    ax.axis("off")
    ax.set_title("同步异常 vs 异步中断：绑在指令上，还是落在指令边界", fontsize=10)
    return save(fig, "3.12", "exception-vs-interrupt", output_dir)


# ---------------------------------------------------------------------------
# 4.2 精确异常
# ---------------------------------------------------------------------------


def _precise_exception(output_dir: Path | None) -> Path:
    """div 在 EX 出错时的流水线快照：lw 已写回，add/or 必须作废。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.4, 3.9))
    stages = ["IF", "ID", "EX", "MEM", "WB"]
    xs = [0.3, 2.3, 4.3, 6.3, 8.3]
    for s, x in zip(stages, xs):
        ax.text(x + 0.85, 3.35, STAGE_NAMES[s], ha="center", fontsize=9.5, color="#555555")
        ax.add_patch(mp.Rectangle((x, 0.9), 1.7, 2.15, facecolor="#FAFAFA", edgecolor="#DDDDDD", lw=0.8))
    cells = [
        (4, "lw x1,0(x2)\n已写回 x1=42\n（已生效）", "#E8F5EE", GREEN, "#1F6B4A", "生效"),
        (3, "（空）", "#FAFAFA", "#DDDDDD", "#999999", ""),
        (2, "div x3,x4,x0\n除零异常\n（出错点）", "#FCE4D6", SECONDARY, "#9B1C1C", "异常"),
        (1, "add x5,x6,x7\n后续指令：作废", "#FFF4D6", ORANGE, "#7A5C00", "flush"),
        (0, "or x8,x9,x10\n后续指令：作废", "#FFF4D6", ORANGE, "#7A5C00", "flush"),
    ]
    for col, text, face, edge, tcolor, tag in cells:
        x = xs[col] + 0.1
        ax.add_patch(mp.Rectangle((x, 1.15), 1.5, 1.65, facecolor=face, edgecolor=edge, lw=1.4))
        ax.text(x + 0.75, 1.98, text, ha="center", va="center", fontsize=8.2, color=tcolor,
                linespacing=1.2)
        if tag:
            ax.text(x + 0.75, 0.82, tag, ha="center", va="center", fontsize=8.5, color=edge)
    ax.text(4.95, 0.35, "精确异常点：div 之前的 lw 生效，div 之后的 add / or 全部作废",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_xlim(0.1, 10.2)
    ax.set_ylim(0.1, 3.65)
    ax.axis("off")
    ax.set_title("div 在 EX 出错时，后续指令已经进入流水线", fontsize=10.5)
    return save(fig, "3.12", "precise-exception-snapshot", output_dir)


# ---------------------------------------------------------------------------
# 4.3 异常处理流程
# ---------------------------------------------------------------------------


def _exception_flow(output_dir: Path | None) -> Path:
    """异常处理五步流程图（替换 ASCII 流程块）。"""
    items = flow_nodes([
        ("detect", "检测到异常", "start"),
        ("stall", "1. 暂停流水线\n冻结 PC 与各级寄存器"),
        ("flush", "2. 作废（flush）后续指令\n保证尚未写回"),
        ("save", "3. 保存 EPC / mepc\n异常指令地址"),
        ("jump", "4. 跳转异常向量\nPC = 基址 + 编号 x 偏移"),
        ("handler", "处理例程\n读原因/编号 -> 处理"),
        ("ret", "5. 从 EPC 恢复\n重执行原指令或返回", "end"),
    ])
    edges = [
        ("detect", "stall"),
        ("stall", "flush"),
        ("flush", "save"),
        ("save", "jump"),
        ("jump", "handler"),
        ("handler", "ret"),
    ]
    src = dot_graph(items, edges, rankdir="LR",
                    graph_attrs={"nodesep": "0.28", "ranksep": "0.42", "bgcolor": "transparent"})
    return save_dot(src, "3.12", "exception-flow", output_dir)


# ---------------------------------------------------------------------------
# 5.1 数据在五段间流动
# ---------------------------------------------------------------------------


def _five_stage_dataflow(output_dir: Path | None) -> Path:
    """主数据流单向前进，旁路把 EX/MEM、MEM/WB 的结果回头送到 EX。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.0))
    stages = [("IF", "IF 取指"), ("ID", "ID 译码"), ("EX", "EX 执行"),
              ("MEM", "MEM 访存"), ("WB", "WB 写回")]
    xs = [1.0, 3.0, 5.0, 7.0, 9.0]
    for (key, label), x in zip(stages, xs):
        _box(ax, x - 0.65, 1.6, 1.3, 0.9, label, face=STAGE_COLORS[key], edge="white",
             fontsize=9, text_color="white")
    for i in range(4):
        _arrow(ax, (xs[i] + 0.65, 2.05), (xs[i + 1] - 0.65, 2.05), color="#555555", lw=1.4)
        rx = (xs[i] + xs[i + 1]) / 2
        ax.add_patch(mp.Rectangle((rx - 0.1, 1.8), 0.2, 0.5, facecolor="#FFF4E0",
                                  edgecolor=ORANGE, lw=1.2))
        ax.text(rx, 2.55, ["IF/ID", "ID/EX", "EX/MEM", "MEM/WB"][i], ha="center", fontsize=8.5,
                color=ORANGE)
    ax.text(5.0, 0.55, "主数据流：单向向后（IF -> WB）", ha="center", fontsize=9.5, color="#333333")
    # 旁路回送：从 EX/MEM、MEM/WB 寄存器底部绕回 EX 底部的 ALU 输入
    _poly_arrow(ax, [(6.0, 1.8), (6.0, 1.38), (5.0, 1.38), (5.0, 1.6)], color=ORANGE, lw=1.5)
    _poly_arrow(ax, [(8.0, 1.8), (8.0, 1.12), (5.2, 1.12), (5.2, 1.6)], color=GREEN, lw=1.5)
    ax.text(6.12, 1.38, "EX/MEM（1 拍前）", ha="left", va="center", fontsize=7.8, color=ORANGE)
    ax.text(8.12, 1.12, "MEM/WB（2 拍前）", ha="left", va="center", fontsize=7.8, color=GREEN)
    ax.text(5.0, 3.35, "旁路：EX/MEM 与 MEM/WB 的结果回头送到 EX 的 ALU 输入", ha="center",
            fontsize=9, color=ACCENT)
    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(0.3, 3.7)
    ax.axis("off")
    ax.set_title("单向主数据流 + 回头旁路", fontsize=10.5)
    return save(fig, "3.12", "five-stage-dataflow", output_dir)


# ---------------------------------------------------------------------------
# 5.2 转发单元
# ---------------------------------------------------------------------------


def _forwarding_unit(output_dir: Path | None) -> Path:
    """EX 段两个旁路 MUX 与转发单元的连接（替换 ASCII 块图）。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.8))
    # 三个来源
    _box(ax, 0.1, 3.9, 1.9, 0.7, "EX/MEM.ALU 结果\n（1 拍前）", face="#FFF9EF", edge=ORANGE, fontsize=8.5)
    _box(ax, 0.1, 2.75, 1.9, 0.7, "MEM/WB 结果\n（2 拍前）", face="#F2FBF7", edge=GREEN, fontsize=8.5)
    _box(ax, 0.1, 1.1, 1.9, 0.8, "ID/EX 读出的\nrs1 / rs2（默认）", face="#F2F8FC", edge=PRIMARY, fontsize=8.5)
    # 两个 MUX
    _box(ax, 2.9, 3.75, 1.3, 0.8, "旁路 MUX 1", face="#FFF4E0", edge=ORANGE, fontsize=9)
    _box(ax, 2.9, 1.35, 1.3, 0.8, "旁路 MUX 2", face="#FFF4E0", edge=ORANGE, fontsize=9)
    _box(ax, 4.9, 3.75, 1.5, 0.8, "ALU 输入 1", face="#EAF2F8", edge=PRIMARY, fontsize=9)
    _box(ax, 4.9, 1.35, 1.5, 0.8, "ALU 输入 2", face="#EAF2F8", edge=PRIMARY, fontsize=9)
    # 连线
    _arrow(ax, (2.0, 4.2), (2.9, 4.15), color=ORANGE, lw=1.4)
    _arrow(ax, (2.0, 4.0), (2.9, 1.75), color=ORANGE, lw=1.2, rad=0.08)
    _arrow(ax, (2.0, 3.05), (2.9, 4.0), color=GREEN, lw=1.2, rad=0.08)
    _arrow(ax, (2.0, 2.85), (2.9, 1.55), color=GREEN, lw=1.4)
    _arrow(ax, (2.0, 1.55), (2.9, 1.55), color=PRIMARY, lw=1.2)
    _arrow(ax, (2.0, 1.45), (2.9, 3.85), color=PRIMARY, lw=1.0, rad=0.1)
    _arrow(ax, (4.2, 4.15), (4.9, 4.15), color="#333333", lw=1.4)
    _arrow(ax, (4.2, 1.75), (4.9, 1.75), color="#333333", lw=1.4)
    # 转发单元：放在两个 MUX 之间的空隙，选通线不穿过别的框
    _box(ax, 2.55, 2.45, 2.0, 0.95,
         "转发单元\n就近优先（EX/MEM 优先）", face="#E8F5EE", edge=GREEN, fontsize=8.3)
    _arrow(ax, (3.0, 3.4), (3.0, 3.75), color=GREEN, lw=1.2, ls="--")
    _arrow(ax, (3.0, 2.45), (3.0, 2.15), color=GREEN, lw=1.2, ls="--")
    ax.text(6.75, 3.35, "转发单元比较 rd 与 rs1/rs2\n就近优先：EX/MEM 优先于 MEM/WB\n控制线：0=默认，1=EX/MEM，2=MEM/WB",
            fontsize=8.3, color="#333333", va="top", linespacing=1.4)
    ax.set_xlim(0.0, 9.5)
    ax.set_ylim(-0.1, 4.85)
    ax.axis("off")
    ax.set_title("转发单元与两个旁路 MUX", fontsize=10.5)
    return save(fig, "3.12", "forwarding-unit", output_dir)


# ---------------------------------------------------------------------------
# 5.3 冒险检测单元
# ---------------------------------------------------------------------------


def _hazard_detection_signals(output_dir: Path | None) -> Path:
    """load-use 时冒险检测单元在周期4 冻结 PC/IF-ID、清零 ID/EX。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.6, 5.4),
                                   gridspec_kw={"height_ratios": [1.9, 1.0]})
    rows = [
        {"label": "lw x1,0(x2)", "cells": [(1, "IF", "IF"), (2, "ID", "ID"), (3, "EX", "EX"),
                                          (4, "MEM", "MEM"), (5, "WB", "WB")]},
        {"label": "add x3,x1,x4", "cells": [(2, "IF", "IF"), (3, "ID", "ID"),
                                           (4, "停顿", "stall"), (5, "EX", "EX"),
                                           (6, "MEM", "MEM"), (7, "WB", "WB")]},
        {"label": "sub x5,x3,x6", "cells": [(3, "IF", "IF"), (4, "冻结", "freeze"),
                                           (5, "ID", "ID"), (6, "EX", "EX"), (7, "MEM", "MEM")]},
    ]
    _draw_spacetime(ax1, rows, 8, left_pad=2.4, fontsize=8, label_fontsize=9)
    ax1.text(0.05, -0.35, "周期4：ID 看到 ID/EX.MemRead=1 且 rd 命中 rs1/rs2 -> 停一拍；周期5 add 进 EX，由 MEM/WB 转发 42",
             fontsize=8.5, color="#555555")
    ax1.set_ylim(-0.6, 2.4)

    t_rows = [
        {"name": "PC 更新使能", "kind": "levels",
         "levels": [(0, 3, 1), (3, 4, 0), (4, 8, 1)]},
        {"name": "IF/ID 写使能", "kind": "levels",
         "levels": [(0, 3, 1), (3, 4, 0), (4, 8, 1)]},
        {"name": "ID/EX 清零", "kind": "levels",
         "levels": [(0, 3, 0), (3, 4, 1), (4, 8, 0)]},
    ]
    timing(ax2, t_rows, t_max=8, marks=[(3.5, "周期4：冻结 + 插气泡", SECONDARY)], lane_h=0.95)
    ax2.set_xlabel("周期（与上图对齐）")
    ax2.set_title("冒险检测单元输出的三条控制线", fontsize=10)
    fig.tight_layout()
    return save(fig, "3.12", "hazard-detection-signals", output_dir)


# ---------------------------------------------------------------------------
# 5.4 完整数据通路
# ---------------------------------------------------------------------------


def _full_pipeline_datapath(output_dir: Path | None) -> Path:
    """完整五级流水线：ALU 两个转发 MUX、转发单元、冒险检测单元与冻结/flush 线。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(14.2, 8.8))

    # 阶段背景带
    bands = [("IF 取指", 0.1, 2.9), ("ID 译码", 3.4, 2.9), ("EX 执行", 6.6, 3.4),
             ("MEM 访存", 10.2, 2.9), ("WB 写回", 13.4, 3.0)]
    for name, x, w in bands:
        ax.add_patch(mp.Rectangle((x, 5.0), w, 4.6, facecolor="#F7F9FB", edgecolor="#E3E8EE", lw=1.0, zorder=0))
        ax.text(x + w / 2, 9.95, name, ha="center", va="center", fontsize=10.5, color="#555555", zorder=1)

    # 主通路部件
    _box(ax, 0.25, 6.95, 0.95, 0.8, "PC", face="#EAF2F8", edge=PRIMARY, fontsize=9.5)
    _box(ax, 1.45, 6.95, 1.35, 0.8, "指令\n存储器", face="#EAF2F8", edge=PRIMARY, fontsize=8.5)
    _box(ax, 3.55, 6.75, 1.35, 1.15, "寄存器堆\n读 rs1 / rs2", face="#EAF2F8", edge=PRIMARY, fontsize=8.5)
    _box(ax, 5.05, 6.95, 0.95, 0.8, "控制\n单元", face="#FDE8D7", edge=ORANGE, fontsize=8.5)
    _box(ax, 6.72, 7.25, 0.95, 0.65, "旁路\nMUX 1", face="#FFF4E0", edge=ORANGE, fontsize=8)
    _box(ax, 6.72, 6.05, 0.95, 0.65, "旁路\nMUX 2", face="#FFF4E0", edge=ORANGE, fontsize=8)
    _box(ax, 7.85, 6.3, 1.15, 1.15, "ALU", face="#EAF2F8", edge=PRIMARY, fontsize=9.5)
    _box(ax, 10.3, 6.95, 1.45, 0.8, "数据\n存储器", face="#EAF2F8", edge=PRIMARY, fontsize=8.5)
    _box(ax, 13.45, 6.95, 1.35, 0.8, "写回\nMUX", face="#EAF2F8", edge=PRIMARY, fontsize=8.5)

    # 流水线寄存器
    regs = [(3.15, "IF/ID"), (6.35, "ID/EX"), (10.0, "EX/MEM"), (13.2, "MEM/WB")]
    for x, name in regs:
        ax.add_patch(mp.Rectangle((x - 0.12, 5.35), 0.24, 3.35, facecolor="#FFF4E0",
                                  edgecolor=ORANGE, lw=1.4, zorder=4))
        ax.text(x - 0.16, 8.85, name, ha="right", va="bottom", fontsize=8.5, color=ORANGE, zorder=5)

    # 主数据流箭头
    flow = [
        ((1.2, 7.35), (1.45, 7.35)),
        ((2.8, 7.35), (3.15, 7.35)),
        ((3.27, 7.35), (3.55, 7.35)),
        ((4.9, 6.88), (6.35, 6.88)),
        ((6.47, 7.35), (6.72, 7.55)),
        ((6.47, 7.1), (6.72, 6.35)),
        ((7.67, 7.6), (7.85, 7.35)),
        ((7.67, 6.4), (7.85, 6.6)),
        ((9.0, 7.35), (10.0, 7.35)),
        ((10.12, 7.35), (10.3, 7.35)),
        ((11.75, 7.35), (13.2, 7.35)),
        ((13.32, 7.35), (13.45, 7.35)),
    ]
    for p1, p2 in flow:
        _arrow(ax, p1, p2, color="#555555", lw=1.3)
    _arrow(ax, (6.0, 7.35), (6.35, 7.35), color=ORANGE, lw=1.1, ls="--")

    # 写回路径
    _poly_arrow(ax, [(14.1, 6.95), (14.1, 4.55), (4.2, 4.55), (4.2, 6.75)], color=GREEN, lw=1.4)
    ax.text(9.1, 4.32, "写回（结果 + rd）", ha="center", fontsize=8.5, color=GREEN)

    # 旁路：EX/MEM -> MUX1/MUX2（橙）
    _poly_arrow(ax, [(10.0, 8.7), (10.0, 9.25), (7.2, 9.25), (7.2, 7.9)], color=ORANGE, lw=1.5)
    _poly_arrow(ax, [(10.0, 5.35), (10.0, 5.75), (7.2, 5.75), (7.2, 6.05)], color=ORANGE, lw=1.5)
    ax.text(8.5, 9.37, "EX/MEM.ALU 结果（1 拍前）", ha="center", fontsize=8, color=ORANGE,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))
    # 旁路：MEM/WB -> MUX1/MUX2（绿）
    _poly_arrow(ax, [(13.2, 8.7), (13.2, 9.55), (7.45, 9.55), (7.45, 7.9)], color=GREEN, lw=1.5)
    _poly_arrow(ax, [(13.2, 5.35), (13.2, 4.95), (7.45, 4.95), (7.45, 6.05)], color=GREEN, lw=1.5)
    ax.text(10.6, 9.67, "MEM/WB 结果（2 拍前）", ha="center", fontsize=8, color=GREEN,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))

    # 转发单元
    _box(ax, 6.9, 2.55, 2.75, 1.0,
         "转发单元\n比较 rd 与 rs1/rs2\n就近优先", face="#E8F5EE", edge=GREEN, fontsize=8)
    _arrow(ax, (7.5, 3.55), (7.15, 6.05), color=GREEN, lw=1.1, ls="--")
    _arrow(ax, (7.9, 3.55), (7.3, 7.25), color=GREEN, lw=1.1, ls="--")
    _arrow(ax, (6.4, 5.35), (6.9, 3.2), color="#555555", lw=1.0, ls="--")
    _arrow(ax, (10.0, 5.35), (9.3, 3.2), color="#555555", lw=1.0, ls="--")
    _arrow(ax, (13.2, 5.35), (9.65, 3.0), color="#555555", lw=1.0, ls="--")
    ax.text(8.3, 2.28, "输入：ID/EX.rs1/rs2、EX/MEM.rd/RegWrite、MEM/WB.rd/RegWrite",
            ha="center", fontsize=7.8, color="#555555")

    # 冒险检测单元
    _box(ax, 2.75, 2.45, 3.3, 1.15,
         "冒险检测单元\nID/EX.MemRead 且 rd == rs1/rs2\n-> 冻结 PC、冻结 IF/ID、清零 ID/EX\n分支解析到 -> flush IF/ID",
         face="#FFF4E0", edge=ORANGE, fontsize=7.6)
    # 冻结 PC
    _poly_arrow(ax, [(2.75, 3.25), (0.75, 3.25), (0.75, 6.95)], color=SECONDARY, lw=1.3, ls="--")
    ax.text(0.85, 5.9, "冻结 PC", fontsize=8, color=SECONDARY)
    # 冻结 IF/ID
    _arrow(ax, (3.6, 3.6), (3.15, 5.35), color=SECONDARY, lw=1.3, ls="--")
    ax.text(2.55, 5.25, "冻结 IF/ID", ha="right", fontsize=8, color=SECONDARY)
    # 清零 ID/EX
    _arrow(ax, (5.0, 3.6), (6.35, 5.35), color=SECONDARY, lw=1.3, ls="--")
    ax.text(4.55, 4.85, "清零 ID/EX（插气泡）", ha="right", fontsize=8, color=SECONDARY)

    # 控制信号下传提示
    ax.text(11.4, 8.45, "控制信号随各级寄存器下传（见第 6 节）", ha="center", fontsize=8.2,
            color="#555555", bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none"))
    ax.set_xlim(0.0, 16.6)
    ax.set_ylim(2.05, 10.2)
    ax.axis("off")
    ax.set_title("完整五级流水线：转发单元与冒险检测单元自动驾驶", fontsize=12)
    return save(fig, "3.12", "full-pipeline-datapath", output_dir)


# ---------------------------------------------------------------------------
# 6. 控制信号的逐段传递
# ---------------------------------------------------------------------------


def _control_signal_pass(output_dir: Path | None) -> Path:
    """控制信号在各级寄存器中的位置与消费段（表格热力图）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.4)
    rows = ["RegWrite", "MemWrite / MemRead", "MemtoReg", "ALUOp / ALUsel",
            "Branch / Jump", "RegDst / rd 来源"]
    cols = ["ID 生成", "ID/EX", "EX 消费", "EX/MEM", "MEM 消费", "MEM/WB", "WB 消费"]
    table = [
        ["生成", "携带", "-", "携带", "-", "携带", "消费"],
        ["生成", "携带", "-", "携带", "消费", "-", "-"],
        ["生成", "携带", "-", "携带", "-", "携带", "消费"],
        ["生成", "携带", "消费", "-", "-", "-", "-"],
        ["生成", "携带", "消费", "-", "-", "-", "-"],
        ["生成", "携带", "-", "携带", "-", "携带", "消费"],
    ]
    palette = {"生成": "#FDE8D7", "携带": "#E3F0FA", "消费": "#DDF2E9", "-": "#FFFFFF"}
    grid = [[0 for _ in cols] for _ in rows]
    colors = [palette[t] for row in table for t in row]
    heatmap(ax, grid, rows=rows, cols=cols, texts=table, cell_colors=colors, fontsize=9)
    for lbl in ax.get_xticklabels():
        lbl.set_fontsize(8.5)
        lbl.set_rotation(0)
    for lbl in ax.get_yticklabels():
        lbl.set_fontsize(8.5)
    ax.set_title("控制信号：ID 一次译码，随数据同进同退逐段下传", fontsize=10.5)
    ax.text(0.5, -0.26, "橙=生成  蓝=随寄存器携带  绿=本段消费    stall 时 ID/EX 控制位整体清零 -> 空窗",
            transform=ax.transAxes, ha="center", va="top", fontsize=8.5, color="#555555")
    return save(fig, "3.12", "control-signal-pass", output_dir)


# ---------------------------------------------------------------------------
# 7.1 预测的成本与意义
# ---------------------------------------------------------------------------


def _mispredict_cost(output_dir: Path | None) -> Path:
    """分支占 25% 时，误预测率对 CPI 贡献的影响（与 8.2 算例一致）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.7)
    rate = np.linspace(0.0, 0.30, 301)
    branch_share = 0.25
    for cost, color, label in ((1, GREEN, "代价 1 拍（ID 解析）"),
                               (2, ORANGE, "代价 2 拍（EX 解析）"),
                               (3, SECONDARY, "代价 3 拍（MEM 解析）")):
        y = branch_share * rate * cost
        ax.plot(rate * 100, y, color=color, lw=1.8, label=label)
    for cost, color in ((1, GREEN), (2, ORANGE), (3, SECONDARY)):
        y = branch_share * 0.10 * cost
        ax.plot([10], [y], "o", color=color, ms=5)
        ax.text(10.7, y, f"{y:.3f}", fontsize=8.5, color=color, va="center")
    ax.axvline(10, color=GREY, ls=":", lw=1.0)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 0.24)
    ax.set_xlabel("误预测率（%）")
    ax.set_ylabel("CPI 贡献（周期 / 指令）")
    ax.set_title("分支占 25% 时：误预测率与代价对 CPI 的贡献", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "3.12", "mispredict-cost", output_dir)


# ---------------------------------------------------------------------------
# 7.2 静态预测
# ---------------------------------------------------------------------------


def _static_prediction(output_dir: Path | None) -> Path:
    """BTFNT：向后跳（循环回边）猜跳转，向前跳（if）猜不跳。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4)
    # 向后跳
    _box(ax1, 1.1, 2.0, 1.9, 0.8, "循环体", face="#EAF2F8", edge=PRIMARY, fontsize=9.5)
    _arrow(ax1, (3.0, 2.4), (3.0, 1.1), color=SECONDARY, lw=1.5, rad=-0.5)
    _arrow(ax1, (3.0, 1.1), (1.1, 1.1), color=SECONDARY, lw=1.5)
    _arrow(ax1, (1.1, 1.1), (1.1, 2.0), color=SECONDARY, lw=1.5)
    ax1.text(2.05, 0.72, "向后跳（循环回边）", ha="center", fontsize=8.8, color=SECONDARY)
    _box(ax1, 0.45, 2.95, 3.2, 0.55, "预测：跳转（taken）", face="#DDF2E9", edge=GREEN, fontsize=9)
    ax1.set_xlim(0.2, 4.6)
    ax1.set_ylim(0.45, 3.7)
    ax1.axis("off")
    ax1.set_title("BTFNT：向后猜跳", fontsize=10)

    # 向前跳
    _box(ax2, 0.35, 2.0, 1.6, 0.8, "if 分支", face="#EAF2F8", edge=PRIMARY, fontsize=9.5)
    _box(ax2, 2.55, 2.0, 1.6, 0.8, "if 体", face="#F4F4F4", edge=GREY, fontsize=9.5)
    _arrow(ax2, (1.95, 2.4), (2.55, 2.4), color=PRIMARY, lw=1.5)
    ax2.text(2.25, 2.55, "顺序", ha="center", fontsize=8, color=PRIMARY)
    _arrow(ax2, (1.15, 2.0), (1.15, 1.15), color=SKY, lw=1.5)
    _arrow(ax2, (1.15, 1.15), (3.35, 1.15), color=SKY, lw=1.5)
    _arrow(ax2, (3.35, 1.15), (3.35, 2.0), color=SKY, lw=1.5)
    ax2.text(2.25, 0.78, "向前跳（跳过 if 体）", ha="center", fontsize=8.8, color=PRIMARY)
    _box(ax2, 0.65, 2.95, 3.2, 0.55, "预测：不跳（not taken）", face="#E3F0FA", edge=PRIMARY, fontsize=9)
    ax2.set_xlim(0.2, 4.6)
    ax2.set_ylim(0.45, 3.7)
    ax2.axis("off")
    ax2.set_title("BTFNT：向前猜不跳", fontsize=10)
    return save(fig, "3.12", "static-prediction", output_dir)


# ---------------------------------------------------------------------------
# 7.4 2 位饱和计数器
# ---------------------------------------------------------------------------


def _sat_counter_fsm(output_dir: Path | None) -> Path:
    """2 位饱和计数器状态图（替换 ASCII 状态图与旧 PNG）。"""
    nodes = [
        ("s00", "强不跳 (00)\n预测不跳", {"fillcolor": "#E3F0FA", "color": PRIMARY}),
        ("s01", "弱不跳 (01)\n预测不跳", {"fillcolor": "#E3F0FA", "color": PRIMARY}),
        ("s10", "弱跳 (10)\n预测跳", {"fillcolor": "#FDE8D7", "color": ORANGE}),
        ("s11", "强跳 (11)\n预测跳", {"fillcolor": "#FDE8D7", "color": ORANGE}),
    ]
    edges = [
        ("s00", "s01", "taken +1"),
        ("s01", "s10", "taken +1"),
        ("s10", "s11", "taken +1"),
        ("s11", "s11", "taken 封顶"),
        ("s11", "s10", "not taken -1"),
        ("s10", "s01", "not taken -1"),
        ("s01", "s00", "not taken -1"),
        ("s00", "s00", "not taken 封底"),
    ]
    src = dot_graph(nodes, edges, rankdir="LR",
                    graph_attrs={"nodesep": "0.5", "ranksep": "0.55", "bgcolor": "transparent"},
                    node_attrs={"fontsize": 10, "margin": "0.16,0.08"},
                    edge_attrs={"fontsize": 9})
    return save_dot(src, "3.12", "sat-counter-fsm", output_dir)


# ---------------------------------------------------------------------------
# 8.1 CPI 公式
# ---------------------------------------------------------------------------


def _cpi_breakdown(output_dir: Path | None) -> Path:
    """CPI 四项组成示意：理想 1 打底，三类停顿逐项加。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.6, 3.0))
    items = [
        ("CPI =", "#FFFFFF", "#333333", 1.0, ""),
        ("理想 1", "#E3F0FA", PRIMARY, 1.55, "稳态每周期完成一条"),
        ("+", "#FFFFFF", "#333333", 0.45, ""),
        ("数据冒险", "#FDE8D7", ORANGE, 1.95, "load-use 次数 / 指令数"),
        ("+", "#FFFFFF", "#333333", 0.45, ""),
        ("控制冒险", "#DDF2E9", GREEN, 2.15, "分支数 x 误预测率 x 代价 / 指令数"),
        ("+", "#FFFFFF", "#333333", 0.45, ""),
        ("结构冒险", "#F2F2F2", GREY, 1.85, "资源冲突停顿 / 指令数（通常 0）"),
    ]
    x = 0.0
    for text, face, edge, w, sub in items:
        if sub:
            _box(ax, x, 1.35, w, 0.85, text, face=face, edge=edge, fontsize=9.5)
            ax.text(x + w / 2, 0.85, sub, ha="center", va="top", fontsize=7.8, color="#555555")
        else:
            ax.text(x + w / 2, 1.78, text, ha="center", va="center", fontsize=13, color=edge)
        x += w + 0.12
    ax.text(x / 2, 2.65, "每一项都是：该类停顿周期数 / 指令数", ha="center", fontsize=9, color="#555555")
    ax.set_xlim(-0.1, x + 0.1)
    ax.set_ylim(0.25, 2.95)
    ax.axis("off")
    return save(fig, "3.12", "cpi-breakdown", output_dir)


# ---------------------------------------------------------------------------
# 8.2 CPI 数字示例
# ---------------------------------------------------------------------------


def _cpi_example(output_dir: Path | None) -> Path:
    """1125 周期堆叠分解（1000 / 100 / 25）与单周期 10000 对照。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.7),
                                   gridspec_kw={"width_ratios": [1.25, 1.0]})
    segs = [("理想 1000", 1000, "#E3F0FA", PRIMARY),
            ("load-use 100", 100, "#FDE8D7", ORANGE),
            ("分支误预测 25", 25, "#DDF2E9", GREEN)]
    left = 0
    for label, v, face, edge in segs:
        ax1.barh([0], [v], left=left, height=0.55, color=face, edgecolor=edge, lw=1.3)
        left += v
    ax1.text(500, 0.0, "理想 1000\n(CPI 1.000)", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax1.annotate("load-use 100\n(CPI 0.100)", xy=(1050, 0.28), xytext=(760, 0.62),
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax1.annotate("分支误预测 25\n(CPI 0.025)", xy=(1112, 0.28), xytext=(930, 0.92),
                 fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax1.text(1125, -0.42, "合计 1125 周期 -> CPI = 1.125", ha="right", fontsize=9.5, color="#333333")
    ax1.set_xlim(0, 1220)
    ax1.set_ylim(-0.65, 1.15)
    ax1.set_yticks([])
    ax1.set_xlabel("周期数")
    ax1.set_title("流水线：1000 + 100 + 25 = 1125", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    ax2.barh([1, 0], [10000, 1125], height=0.5, color=[GREY, PRIMARY])
    ax2.text(10000, 1.0, "10000", ha="right", va="center", fontsize=9, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax2.text(1125, 0.0, "1125", ha="right", va="center", fontsize=9, color="white")
    ax2.set_yticks([1, 0], ["单周期", "流水线"])
    ax2.set_xlim(0, 11500)
    ax2.set_xlabel("周期数")
    ax2.set_title("与单周期对照：加速比 ≈ 8.9x", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    ax2.text(5600, 0.55, "10000 / 1125 ≈ 8.9", ha="center", fontsize=9.5, color=PRIMARY)
    fig.tight_layout()
    return save(fig, "3.12", "cpi-example", output_dir)


# ---------------------------------------------------------------------------
# 9. 五级流水线 vs 现代 CPU
# ---------------------------------------------------------------------------


def _modern_cpu_ipc(output_dir: Path | None) -> Path:
    """经典五级 vs 现代超标量的发射宽度与 IPC 对比。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    cats = ["发射宽度（条 / 拍）", "IPC（条 / 周期）"]
    x = np.arange(len(cats))
    classic = [1, 1]
    modern = [8, 5]
    err = [2, 1]
    ax.bar(x - 0.18, classic, width=0.34, color=PRIMARY, label="经典五级")
    ax.bar(x + 0.18, modern, width=0.34, color=ORANGE, yerr=err, capsize=4, label="现代超标量（6~10 宽 / IPC 4~6）")
    for xi, v in zip(x - 0.18, classic):
        ax.text(xi, v + 0.25, str(v), ha="center", fontsize=9, color=PRIMARY)
    for xi, v, e in zip(x + 0.18, modern, err):
        ax.text(xi, v + e + 0.3, f"{v}", ha="center", fontsize=9, color=ORANGE)
    ax.set_xticks(x, cats)
    ax.set_ylim(0, 12)
    ax.set_ylabel("数值")
    ax.set_title("五级流水线是骨架，超标量在其上长出器官", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    return save(fig, "3.12", "modern-cpu-ipc", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _five_stage_hazard_timing(output_dir),
        _five_stage_spacetime(output_dir),
        _stage_delay_clock(output_dir),
        _pipeline_registers(output_dir),
        _structural_hazard(output_dir),
        _forwarding_paths(output_dir),
        _data_hazard_forwarding(output_dir),
        _bubble_insertion(output_dir),
        _load_use_walkthrough(output_dir),
        _beq_mispredict(output_dir),
        _branch_in_id(output_dir),
        _deeper_pipeline(output_dir),
        _exception_vs_interrupt(output_dir),
        _precise_exception(output_dir),
        _exception_flow(output_dir),
        _five_stage_dataflow(output_dir),
        _forwarding_unit(output_dir),
        _hazard_detection_signals(output_dir),
        _full_pipeline_datapath(output_dir),
        _control_signal_pass(output_dir),
        _mispredict_cost(output_dir),
        _static_prediction(output_dir),
        _sat_counter_fsm(output_dir),
        _cpi_breakdown(output_dir),
        _cpi_example(output_dir),
        _modern_cpu_ipc(output_dir),
    ]
