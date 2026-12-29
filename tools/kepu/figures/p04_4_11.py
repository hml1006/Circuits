"""4.11 物理设计：流程闭环与 H 树时钟分配。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.11"]


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)


def _arrow(ax, x0, y0, x1, y1, color="#444444", rad=0.0):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1,
                        connectionstyle=f"arc3,rad={rad}"),
    )


def _flow(ax):
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    stages = [
        (0.2, "布图规划\n面积 / 宏单元"),
        (2.2, "标准单元布局\n全局 + 合法化"),
        (4.2, "时钟树综合\n降 skew"),
        (6.2, "布线\n全局 + 详细"),
        (8.2, "物理验证\nDRC / LVS"),
    ]
    for x, text in stages:
        _box(ax, x, 2.3, 1.7, 0.95, text)
    for i in range(len(stages) - 1):
        _arrow(ax, stages[i][0] + 1.7, 2.78, stages[i + 1][0], 2.78)

    _arrow(ax, 9.05, 2.25, 6.7, 2.25, SECONDARY, rad=-0.45)
    ax.text(7.6, 0.95, "时序/拥塞不收敛 → 回到布局或 CTS", ha="center",
            fontsize=8.5, color=SECONDARY)
    ax.text(0.2, 3.55, "物理设计主线：每一步都在为时序和布线资源还债",
            ha="left", fontsize=10)


def _h_tree(ax):
    from matplotlib.patches import Circle

    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.0)
    ax.axis("off")

    def line(x0, y0, x1, y1):
        ax.plot([x0, x1], [y0, y1], color=PRIMARY, linewidth=1.6)

    # 时钟源与主干
    ax.add_patch(Circle((5.25, 3.55), 0.18, facecolor=SECONDARY, edgecolor=SECONDARY))
    ax.text(5.25, 3.9, "时钟源 (PLL)", ha="center", fontsize=9)
    line(5.25, 3.37, 5.25, 3.05)

    # 一级：2 个分支
    level1 = (3.1, 7.4)
    line(5.25, 3.05, 3.1, 3.05)
    line(5.25, 3.05, 7.4, 3.05)
    # 二级：4 个分支
    level2 = (2.0, 4.2, 6.3, 8.5)
    for parent, children in zip(level1, ((2.0, 4.2), (6.3, 8.5))):
        line(parent, 3.05, parent, 2.55)
        for child in children:
            line(parent, 2.55, child, 2.55)
    # 叶子：8 个触发器
    leaves = (1.4, 2.6, 3.6, 4.8, 5.9, 7.1, 8.1, 9.3)
    for parent, children in zip(level2, ((1.4, 2.6), (3.6, 4.8), (5.9, 7.1), (8.1, 9.3))):
        line(parent, 2.55, parent, 2.1)
        for leaf in children:
            line(parent, 2.1, leaf, 2.1)
            _box(ax, leaf - 0.32, 1.6, 0.64, 0.42, "FF", "#E8F5EE", ACCENT)

    ax.text(0.2, 0.95, "H 树：分支长度逐级相等，源到各 FF 的路径近似等长，skew 小",
            ha="left", fontsize=8.5)
    ax.annotate("", xy=(9.85, 2.95), xytext=(9.85, 3.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(9.7, 3.25, "latency", ha="right", va="center", fontsize=8,
            color=SECONDARY)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.11）：物理设计各阶段图解
# ---------------------------------------------------------------------------

import numpy as np

from common import save_dot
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
    point,
    save,
)


def _rect(ax, x, y, w, h, fc="#EAF2F8", ec=PRIMARY, lw=1.0, alpha=1.0, ls="-", z=2):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, alpha=alpha, ls=ls, zorder=z)
    )


def _rbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=8.5, z=4):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02",
            facecolor=fc, edgecolor=ec, linewidth=1.1, zorder=z,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, zorder=z + 1)


def _frame(ax, xlim, ylim, title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)


def _darrow(ax, x0, y0, x1, y1, text=None, color="#333333", offset=(0.0, 0.12), fontsize=8.5):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.0),
    )
    if text:
        ax.text(
            (x0 + x1) / 2 + offset[0], (y0 + y1) / 2 + offset[1], text,
            ha="center", va="center", fontsize=fontsize, color=color,
        )


def _clk(ax, y, period, delay=0.0, t0=0.0, t1=3.0, color=PRIMARY, lw=1.6, amp=0.3, ls="-"):
    ts = np.linspace(t0, t1, 2400)
    v = (((ts - delay) % period) < period / 2).astype(float)
    ax.plot(ts, y + amp * v, color=color, lw=lw, ls=ls)


def _pd_floorplan_anatomy(output_dir: Path | None) -> Path:
    """布图规划俯视：芯片尺寸、I/O 环、宏单元沿边、标准单元行。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.4)
    _frame(ax, (0, 10), (0, 7.0), "芯片俯视：先划地块，再摆宏单元，给标准单元留连续区域")
    _rect(ax, 0.4, 0.5, 9.2, 5.8, fc="#F7F7F7", ec="#333333", lw=1.6)
    _rect(ax, 1.2, 1.15, 7.6, 4.5, fc="#FFFFFF", ec=PRIMARY, lw=1.3, ls="--")
    for x in np.arange(1.0, 8.7, 0.6):
        _rect(ax, x, 5.95, 0.32, 0.25, fc="#FFF4E0", ec=ORANGE, lw=0.8)
        _rect(ax, x, 0.6, 0.32, 0.25, fc="#FFF4E0", ec=ORANGE, lw=0.8)
    for y in np.arange(1.1, 5.6, 0.6):
        _rect(ax, 0.45, y, 0.25, 0.32, fc="#FFF4E0", ec=ORANGE, lw=0.8)
        _rect(ax, 9.3, y, 0.25, 0.32, fc="#FFF4E0", ec=ORANGE, lw=0.8)
    for x, y, w, h in ((1.3, 3.7, 1.6, 1.7), (1.3, 1.35, 1.6, 1.6), (7.0, 3.1, 1.6, 2.4)):
        _rect(ax, x - 0.1, y - 0.1, w + 0.2, h + 0.2, fc="none", ec=PURPLE, lw=0.9, ls=":", z=3)
        _rect(ax, x, y, w, h, fc="#E8E0F0", ec=PURPLE, lw=1.2, z=4)
        ax.text(x + w / 2, y + h / 2, "SRAM", ha="center", va="center", fontsize=8.5, color=PURPLE, zorder=5)
    for i, y in enumerate(np.arange(1.45, 5.35, 0.45)):
        ax.plot([3.15, 6.75], [y, y], color=GREY, lw=0.8, zorder=2)
        for j in range(9):
            if (i * 3 + j * 5) % 4 < 3:
                _rect(ax, 3.2 + j * 0.4, y + 0.03, 0.34, 0.36, fc="#DCEBF7", ec=SKY, lw=0.6, z=3)
    ax.text(5.0, 6.55, "芯片面积（die）：宽 x 高", ha="center", fontsize=9, color="#333333")
    ax.text(1.15, 6.5, "I/O pad 环", ha="left", fontsize=8.5, color=ORANGE)
    ax.annotate("", xy=(1.3, 6.22), xytext=(1.3, 6.42),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("宏单元沿边放，核心留连续标准单元区", xy=(2.95, 4.6), xytext=(5.0, 5.73),
                ha="center", fontsize=7.5, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.annotate("标准单元行", xy=(6.7, 2.35), xytext=(7.6, 1.95),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    _darrow(ax, 8.82, 1.8, 9.28, 1.8, "核心间距", color="#333333", offset=(-0.55, -0.3), fontsize=8)
    ax.annotate("宏间距（halo 虚线）", xy=(2.9, 1.42), xytext=(2.35, 1.0), ha="center",
                fontsize=7, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.text(0.4, 0.05, "利用率 = 标准单元面积 / 核心面积（典型 60%~80%）：宏单元靠边，核心区才连成整片",
            ha="left", fontsize=8.5, color="#333333")
    return save(fig, "4.11", "pd-floorplan-anatomy", output_dir)


def _pd_floorplan_params(output_dir: Path | None) -> Path:
    """布图参数：宏间距、行高、核心间距三个尺寸 + 利用率甜区。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.25, 1.0])
    _frame(ax1, (0, 6.4), (0, 5.2), "三个尺寸参数")
    _rect(ax1, 0.5, 3.6, 1.7, 1.1, fc="#E8E0F0", ec=PURPLE)
    _rect(ax1, 2.9, 3.6, 1.7, 1.1, fc="#E8E0F0", ec=PURPLE)
    ax1.text(1.35, 4.15, "宏", ha="center", va="center", fontsize=9, color=PURPLE)
    ax1.text(3.75, 4.15, "宏", ha="center", va="center", fontsize=9, color=PURPLE)
    _darrow(ax1, 2.2, 4.15, 2.9, 4.15, "宏单元间距", offset=(0, 0.68), fontsize=8.5)
    ax1.plot([0.5, 5.0], [2.9, 2.9], color=PRIMARY, lw=1.8)
    ax1.plot([0.5, 5.0], [1.8, 1.8], color=PRIMARY, lw=1.8)
    ax1.text(0.55, 2.98, "VDD 轨", fontsize=8, color=PRIMARY)
    ax1.text(0.55, 1.6, "VSS 轨", fontsize=8, color=PRIMARY)
    for j in range(8):
        if j % 3 != 2:
            _rect(ax1, 0.62 + j * 0.52, 1.86, 0.46, 0.98, fc="#DCEBF7", ec=SKY, lw=0.7)
    _darrow(ax1, 5.2, 1.8, 5.2, 2.9, "行高", offset=(0.42, 0), fontsize=8.5)
    ax1.plot([4.2, 4.2], [0.2, 1.3], color="#333333", lw=1.2, ls="--")
    ax1.text(4.2, 1.45, "核心边界", ha="center", fontsize=7.5, color="#333333")
    _rect(ax1, 5.3, 0.25, 0.8, 0.85, fc="#FFF4E0", ec=ORANGE)
    ax1.text(5.7, 0.67, "pad", ha="center", va="center", fontsize=8, color="#8a5a00")
    _darrow(ax1, 4.25, 0.7, 5.25, 0.7, "核心间距", offset=(0, -0.32), fontsize=8)

    ax2.set_title("利用率 60%~80% 是甜区", fontsize=10)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 1.8)
    for x0, x1, c, lab in (
        (0, 50, "#F6D5CB", "偏空"),
        (50, 60, "#FCE9B8", "过渡"),
        (60, 80, "#CBE8D8", "甜区"),
        (80, 100, "#F6C0B4", "拥塞/IR Drop"),
    ):
        _rect(ax2, x0, 0.6, x1 - x0, 0.5, fc=c, ec="none")
        ax2.text((x0 + x1) / 2, 0.85, lab, ha="center", va="center", fontsize=8)
    ax2.axvline(65, color="#333333", ls="--", lw=1.1)
    ax2.annotate("65%（走一遍算例）", xy=(65, 1.15), xytext=(8, 1.42), fontsize=8.5,
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.set_xlabel("芯片利用率（%）")
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.11", "pd-floorplan-params", output_dir)


def _pd_macro_placement(output_dir: Path | None) -> Path:
    """宏单元三种放法对比：居中切碎核心 vs 沿边 vs 分组。"""
    fig, axes = panel_grid(3, width=3.0, height=3.3)
    titles = ["错误：宏单元居中", "沿芯片边缘放置", "分组放置"]
    notes = [
        "核心被切成碎片，\n标准单元区和布线通道都不够",
        "宏靠边、贴近 I/O，\n核心留出连续区域",
        "相关宏单元相邻，\n数据总线短、延时小",
    ]
    marks = [("X", SECONDARY), ("OK", GREEN), ("OK", GREEN)]
    for k, ax in enumerate(axes):
        _frame(ax, (0, 3.4), (-0.9, 3.4), titles[k])
        _rect(ax, 0.2, 0.35, 3.0, 2.8, fc="#F7F7F7", ec="#333333", lw=1.2)
        _rect(ax, 0.3, 0.45, 2.8, 2.6, fc="#EAF2F8", ec="none")
        if k == 0:
            _rect(ax, 1.05, 1.2, 0.8, 1.3, fc="#E8E0F0", ec=PURPLE, z=3)
            _rect(ax, 1.55, 1.5, 0.8, 1.3, fc="#E8E0F0", ec=PURPLE, z=3)
            ax.plot([0.5, 2.7], [0.85, 2.65], color=SECONDARY, lw=1.0, ls=":")
            ax.plot([2.7, 0.5], [0.85, 2.65], color=SECONDARY, lw=1.0, ls=":")
        elif k == 1:
            _rect(ax, 0.35, 1.3, 0.7, 1.6, fc="#E8E0F0", ec=PURPLE, z=3)
            _rect(ax, 2.35, 1.0, 0.7, 1.9, fc="#E8E0F0", ec=PURPLE, z=3)
            ax.text(0.7, 2.1, "SRAM", ha="center", va="center", fontsize=7, color=PURPLE, rotation=90, zorder=4)
            ax.text(2.7, 1.95, "SRAM", ha="center", va="center", fontsize=7, color=PURPLE, rotation=90, zorder=4)
            _arrow(ax, 0.1, 2.1, 0.33, 2.1, ORANGE)
            _arrow(ax, 3.1, 1.95, 3.06, 1.95, ORANGE)
        else:
            _rect(ax, 0.35, 2.0, 0.8, 0.9, fc="#E8E0F0", ec=PURPLE, z=3)
            _rect(ax, 1.25, 2.0, 0.8, 0.9, fc="#E8E0F0", ec=PURPLE, z=3)
            _arrow(ax, 1.16, 2.45, 1.24, 2.45, GREEN)
            _rect(ax, 0.35, 0.6, 0.8, 0.9, fc="#E8E0F0", ec=PURPLE, z=3)
            _rect(ax, 2.2, 1.0, 0.7, 1.0, fc="#E8E0F0", ec=PURPLE, z=3)
        ax.text(0.26, 3.12, marks[k][0], fontsize=12, color=marks[k][1], ha="left", va="center")
        ax.text(1.7, -0.05, notes[k], ha="center", va="top", fontsize=8, color="#333333")
    return save(fig, "4.11", "pd-macro-placement", output_dir)


def _pd_power_grid(output_dir: Path | None) -> Path:
    """电源网络：剖面（bump 到电源轨）与俯视（宽线 + 网格 + 电源轨）。"""
    from matplotlib.patches import Circle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8)
    _frame(ax1, (0, 6.0), (0, 6.2), "剖面：电流从 bump 逐级分到电源轨")
    ax1.add_patch(Circle((3.0, 5.6), 0.34, facecolor="#FCE9B8", edgecolor=ORANGE, lw=1.2))
    ax1.text(3.0, 5.6, "C4\nbump", ha="center", va="center", fontsize=7)
    _rect(ax1, 0.6, 4.55, 4.8, 0.42, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    ax1.text(3.0, 4.76, "顶层：宽金属线（电阻小）", ha="center", va="center", fontsize=8)
    for y in (3.5, 2.9, 2.3):
        ax1.plot([0.6, 5.4], [y, y], color=PRIMARY, lw=2.2)
    ax1.text(3.0, 3.95, "中间层：网格状电源线（横竖交错）", ha="center", fontsize=8,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    ax1.plot([0.6, 5.4], [1.35, 1.35], color=GREEN, lw=2.6)
    ax1.plot([0.6, 5.4], [1.0, 1.0], color=GREY, lw=2.6)
    ax1.text(3.0, 0.62, "底层：标准单元电源轨 VDD（绿）/ VSS（灰）", ha="center", fontsize=8)
    for x in (1.4, 2.4, 3.4, 4.4):
        ax1.plot([x, x], [2.3, 1.45], color="#333333", lw=1.0)
        ax1.plot([x, x], [3.5, 2.9], color="#333333", lw=1.0)
        ax1.plot([x, x], [4.55, 3.5], color="#333333", lw=1.0)
        ax1.plot([x], [2.9], "s", color="#333333", ms=3)
    ax1.annotate("", xy=(3.0, 4.95), xytext=(3.0, 5.22),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2))
    ax1.annotate("", xy=(5.0, 2.0), xytext=(5.0, 2.25),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2))
    ax1.text(5.55, 2.9, "通孔", fontsize=8, color="#333333", va="center")
    ax1.text(0.2, 3.95, "电流\n向下", fontsize=7.5, color=SECONDARY, ha="left")

    _frame(ax2, (0, 6.0), (-0.5, 6.2), "俯视：宽线在上、网格在中、电源轨在下")
    for y in np.arange(0.8, 5.6, 0.6):
        ax2.plot([0.5, 5.5], [y, y], color=GREEN, lw=1.0, alpha=0.8)
    for y in np.arange(1.0, 5.6, 1.0):
        ax2.plot([0.5, 5.5], [y, y], color=ORANGE, lw=1.6, alpha=0.8)
    for x in np.arange(0.9, 5.6, 1.0):
        ax2.plot([x, x], [0.5, 5.5], color=ORANGE, lw=1.2, alpha=0.6)
    for x in (1.4, 3.0, 4.6):
        ax2.plot([x, x], [0.5, 5.5], color=PRIMARY, lw=5.0, alpha=0.35, solid_capstyle="butt")
    for x, y in ((1.4, 3.0), (3.0, 2.0), (4.6, 4.0), (3.0, 4.0)):
        ax2.plot([x], [y], "o", color="#333333", ms=4)
    ax2.text(0.5, -0.35, "绿：底层电源轨；橙：中间层网格；浅蓝粗条：顶层宽线；黑点：通孔",
             fontsize=8, color="#333333")
    return save(fig, "4.11", "pd-power-grid", output_dir)


def _pd_ir_drop(output_dir: Path | None) -> Path:
    """IR Drop：不同电源电阻下压降随电流线性上升，3%~5% 是允许范围。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    i = np.linspace(0, 4, 200)
    for r, c, lab in (
        (0.005, GREEN, r"$R$ = 5 m$\Omega$"),
        (0.010, PRIMARY, r"$R$ = 10 m$\Omega$"),
        (0.015, ORANGE, r"$R$ = 15 m$\Omega$"),
        (0.020, SECONDARY, r"$R$ = 20 m$\Omega$"),
    ):
        ax.plot(i, i * r * 1000, color=c, lw=1.8, label=lab)
    ax.axhspan(27, 45, color=GREEN, alpha=0.15, lw=0)
    ax.text(0.08, 51, "允许范围：0.9 V 的 3%~5% = 27~45 mV", fontsize=8.5, color=GREEN,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    ax.axvline(2.0, color=GREY, ls=":", lw=1.0)
    ax.text(2.05, 3, "算例电流 2 A", fontsize=8, color="#555555")
    ax.plot([2.0], [30.0], "o", color=ORANGE, ms=5)
    ax.plot([2.0], [40.0], "o", color=SECONDARY, ms=5)
    ax.annotate(r"2 A x 15 m$\Omega$ = 30 mV（3.3%）", xy=(2.0, 30.0), xytext=(0.12, 36),
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate(r"2 A x 20 m$\Omega$ = 40 mV（4.4%）", xy=(2.0, 40.0), xytext=(2.2, 64),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 85)
    ax.set_xlabel("电流 I (A)")
    ax.set_ylabel("电压降 $\\Delta V$ (mV)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title("IR Drop：电流越大、电源线电阻越大，压降越大", fontsize=10)
    return save(fig, "4.11", "pd-ir-drop", output_dir)


def _pd_voltage_domains(output_dir: Path | None) -> Path:
    """多电压域平面：核心、存储、模拟、I/O 与边界电平转换器。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    _frame(ax, (0, 10), (0, 6.2), "多电压域：不同区域用不同电压，跨域信号必须过电平转换器")
    _rect(ax, 0.4, 0.5, 9.2, 5.2, fc="#FDF2E0", ec=ORANGE, lw=1.4)
    ax.text(0.55, 5.4, "I/O 域 1.8~3.3 V（接口）", fontsize=8.5, color="#8a5a00")
    _rect(ax, 1.0, 1.15, 8.0, 3.9, fc="#EAF2F8", ec=PRIMARY, lw=1.2)
    ax.text(5.0, 4.75, "核心域 0.6~0.9 V（走一遍算例取 0.8 V）", ha="center", fontsize=8.5, color=PRIMARY)
    _rect(ax, 1.25, 2.9, 2.3, 1.5, fc="#EFE6F2", ec=PURPLE, lw=1.2)
    ax.text(2.4, 3.65, "存储器\n0.8~1.0 V", ha="center", va="center", fontsize=8.5, color=PURPLE)
    _rect(ax, 6.4, 1.4, 2.3, 1.5, fc="#E3F2EA", ec=GREEN, lw=1.2)
    ax.text(7.55, 2.15, "模拟域\n特定电压", ha="center", va="center", fontsize=8.5, color=GREEN)
    for x, y in ((3.55, 3.6), (8.3, 1.15), (2.0, 5.05), (6.35, 2.2)):
        _rect(ax, x - 0.22, y - 0.16, 0.44, 0.32, fc="#FFF4E0", ec=ORANGE, lw=1.0, z=5)
        ax.text(x, y, "LS", ha="center", va="center", fontsize=7.5, color="#8a5a00", zorder=6)
    ax.text(5.0, 0.78, "LS = 电平转换器：把 0/1 摆到对方电压域能识别的电平", ha="center",
            fontsize=8.5, color="#8a5a00")
    return save(fig, "4.11", "pd-voltage-domains", output_dir)


def _pd_voltage_island(output_dir: Path | None) -> Path:
    """电压岛：常开 / 可关断 / 保留域与边界单元；header/footer 开关切断供电。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.8)
    _frame(ax1, (0, 5.2), (0, 4.4), "平面划分：常开域 / 可关断域 / 保留域")
    _rect(ax1, 0.2, 0.3, 4.8, 3.6, fc="#F7F7F7", ec="#333333", lw=1.2)
    _rect(ax1, 0.45, 0.55, 1.8, 1.5, fc="#E3F2EA", ec=GREEN, lw=1.2)
    ax1.text(1.35, 1.3, "常开域 AON\n(一直供电)", ha="center", va="center", fontsize=8.5, color=GREEN)
    _rect(ax1, 2.75, 0.55, 2.0, 1.5, fc="#FDF2E0", ec=ORANGE, lw=1.2)
    ax1.text(3.75, 1.3, "可关断域 PG\n(睡眠时断电)", ha="center", va="center", fontsize=8.5, color="#8a5a00")
    _rect(ax1, 0.45, 2.4, 4.3, 1.25, fc="#EFE6F2", ec=PURPLE, lw=1.2)
    ax1.text(2.6, 3.02, "保留域 RET\n(断电前存状态，上电恢复)", ha="center", va="center", fontsize=8.5, color=PURPLE)
    _rect(ax1, 2.5, 1.0, 0.5, 0.4, fc="#FFF4E0", ec=ORANGE, lw=1.0, z=4)
    ax1.text(2.75, 1.2, "ISO", ha="center", va="center", fontsize=7, color="#8a5a00", zorder=5)
    _rect(ax1, 0.6, 2.15, 0.5, 0.35, fc="#FFF4E0", ec=ORANGE, lw=1.0, z=4)
    ax1.text(0.85, 2.32, "LS", ha="center", va="center", fontsize=7, color="#8a5a00", zorder=5)
    _rect(ax1, 3.9, 2.15, 0.5, 0.35, fc="#FFF4E0", ec=ORANGE, lw=1.0, z=4)
    ax1.text(4.15, 2.32, "SW", ha="center", va="center", fontsize=7, color="#8a5a00", zorder=5)
    ax1.text(2.6, 0.12, "边界上放：ISO 隔离单元 / LS 电平转换器 / SW header-footer 开关",
             ha="center", fontsize=8)

    _frame(ax2, (0, 5.2), (0, 4.4), "供电开关：header / footer 切断电源")
    ax2.plot([0.4, 4.8], [3.8, 3.8], color=PRIMARY, lw=2.4)
    ax2.text(0.45, 4.02, "VDD（常开）", fontsize=8, color=PRIMARY)
    ax2.plot([0.9, 0.9], [3.33, 3.8], color="#333333", lw=1.0)
    ax2.plot([0.9, 1.4], [3.33, 3.33], color="#333333", lw=1.0)
    _rbox(ax2, 1.4, 3.1, 0.9, 0.45, "Header\nPMOS", fc="#FDF2E0", ec=ORANGE, fontsize=7.5)
    ax2.plot([2.3, 3.0], [3.33, 3.33], color=PRIMARY, lw=2.0)
    ax2.plot([3.0, 3.0], [2.9, 3.33], color=PRIMARY, lw=1.4)
    ax2.text(3.05, 3.55, "VDD_sw\n（虚拟电源）", fontsize=7.5, color=PRIMARY)
    _rbox(ax2, 1.3, 2.0, 2.0, 0.9, "可关断域逻辑\n(断电时 0 电流)", fc="#FDF2E0", ec=ORANGE, fontsize=8)
    ax2.plot([2.3, 2.3], [1.55, 2.0], color="#333333", lw=1.0)
    _rbox(ax2, 1.85, 1.1, 0.9, 0.45, "Footer\nNMOS", fc="#FDF2E0", ec=ORANGE, fontsize=7.5)
    ax2.plot([2.3, 2.3], [0.9, 1.1], color="#333333", lw=1.0)
    ax2.plot([0.9, 3.2], [0.9, 0.9], color=GREY, lw=2.0)
    ax2.text(3.25, 0.85, "VSS", fontsize=8, color="#555555")
    ax2.text(0.4, 0.35, "断电：开关关断，虚拟电源悬空；唤醒：先上电，再撤隔离", fontsize=8)
    return save(fig, "4.11", "pd-voltage-island", output_dir)


def _pd_place_flow(output_dir: Path | None) -> Path:
    """布局三步俯视：全局布局（可重叠）→ 合法化（对齐到行）→ 详细布局（微调）。"""
    fig, axes = panel_grid(3, width=3.0, height=3.4)
    titles = ["全局布局：先粗摆", "合法化：对齐到行", "详细布局：微调"]
    notes = [
        "单元可重叠、可越界，\n只求线长大致最短",
        "吸附到标准单元行，\n消除重叠、不越界",
        "局部交换与挪动（橙箭头），\n把关键路径拉短",
    ]
    rng = np.random.default_rng(11)
    rows = np.arange(0.75, 2.85, 0.42)
    cells = []
    for r, y in enumerate(rows):
        for c in range(7):
            if (r * 3 + c * 5) % 4 < 3:
                cells.append((0.42 + c * 0.4, y))
    for k, ax in enumerate(axes):
        _frame(ax, (0, 3.5), (-0.85, 3.3), titles[k])
        _rect(ax, 0.2, 0.45, 3.0, 2.65, fc="#F7F7F7", ec="#333333", lw=1.1)
        for y in rows:
            ax.plot([0.25, 3.15], [y + 0.34, y + 0.34], color=GREY, lw=0.6, ls="--")
        for x, y in cells:
            if k == 0:
                dx, dy = rng.uniform(-0.08, 0.08), rng.uniform(-0.2, 0.2)
                _rect(ax, x + dx, y + dy, 0.36, 0.36, fc="#DCEBF7", ec=SKY, lw=0.6)
            else:
                _rect(ax, x, y, 0.32, 0.32, fc="#DCEBF7", ec=SKY, lw=0.6)
        if k == 2:
            a, b = cells[2], cells[-3]
            ax.annotate("", xy=(b[0] + 0.16, b[1] + 0.16), xytext=(a[0] + 0.16, a[1] + 0.16),
                        arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1,
                                        connectionstyle="arc3,rad=-0.25"))
        ax.text(1.7, -0.05, notes[k], ha="center", va="top", fontsize=8)
    return save(fig, "4.11", "pd-place-flow", output_dir)


def _pd_place_density(output_dir: Path | None) -> Path:
    """place_opt 前后：局部密度 1.0 超过 0.7 上限 → 摊开成 0.7。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=2.8)
    for ax, title in (
        (ax1, "约束前：一行 10 格塞满（密度 1.0）"),
        (ax2, "place_opt 后：每格最多 0.7（密度 0.7）"),
    ):
        _frame(ax, (0, 14), (-1.1, 2.6), title)
    for i in range(10):
        _rect(ax1, i, 0.6, 1.0, 1.0, fc="#F6D5CB", ec=SECONDARY, lw=0.8)
    _darrow(ax1, 0, 1.95, 10, 1.95, "局部密度 = 1.0 > 0.7", color=SECONDARY, offset=(0, 0.28))
    ax1.text(5.0, -0.35, "set_placement_density -local_density 0.7", ha="center", fontsize=8.5, color="#333333")
    ax1.text(5.0, -0.85, "每个局部小格最多放 70% 的单元", ha="center", fontsize=8, color="#555555")
    for i in range(7):
        _rect(ax2, i, 0.6, 1.0, 1.0, fc="#CBE8D8", ec=GREEN, lw=0.8)
    for i in range(3):
        _rect(ax2, 10.6 + i, 0.6, 1.0, 1.0, fc="#DCEBF7", ec=SKY, lw=0.8)
    _darrow(ax2, 0, 1.95, 7, 1.95, "局部密度 = 0.7", color=GREEN, offset=(0, 0.28))
    for i in range(3):
        _arrow(ax2, 7.15, 1.25, 10.55 + i, 1.25, ORANGE, rad=-0.25)
    ax2.text(8.6, 2.35, "超限的 3 个单元被推到隔壁", ha="center", fontsize=8, color=ORANGE)
    ax2.text(7.0, -0.35, "place_opt -congestion -timing", ha="center", fontsize=8.5, color="#333333")
    ax2.text(7.0, -0.85, "摊开高密度区，同时压拥塞、修时序", ha="center", fontsize=8, color="#555555")
    return save(fig, "4.11", "pd-place-density", output_dir)


def _pd_cts_structures(output_dir: Path | None) -> Path:
    """三种时钟树结构对比：H 树 / 网格 / 平衡二叉树。"""
    fig, axes = panel_grid(3, width=3.1, height=3.4)
    titles = ["H 树", "网格（mesh）", "平衡二叉树"]
    notes = [
        "分支逐级等长，skew 小\n功耗中、布线量中",
        "多条路径冗余，skew 最小\n功耗大、占布线资源多",
        "级数少、延迟可控\n分支负载不等时 skew 变差",
    ]
    ax = axes[0]
    _frame(ax, (0, 3.1), (-0.8, 3.5), titles[0])
    ax.plot([1.55], [3.2], "o", color=SECONDARY, ms=6)
    ax.text(1.55, 3.4, "时钟源", ha="center", fontsize=7.5)
    for (x0, y0), (x1, y1) in (
        ((1.55, 3.1), (1.55, 2.75)),
        ((0.85, 2.75), (2.25, 2.75)),
        ((0.85, 2.75), (0.85, 2.1)),
        ((2.25, 2.75), (2.25, 2.1)),
        ((0.5, 2.1), (1.2, 2.1)),
        ((1.9, 2.1), (2.6, 2.1)),
        ((0.5, 2.1), (0.5, 1.61)),
        ((1.2, 2.1), (1.2, 1.61)),
        ((1.9, 2.1), (1.9, 1.61)),
        ((2.6, 2.1), (2.6, 1.61)),
    ):
        ax.plot([x0, x1], [y0, y1], color=PRIMARY, lw=1.4)
    for x in (0.5, 1.2, 1.9, 2.6):
        _rbox(ax, x - 0.2, 1.25, 0.4, 0.36, "FF", fc="#E8F5EE", ec=ACCENT, fontsize=7.5)
    ax.text(1.55, -0.05, notes[0], ha="center", va="top", fontsize=8)

    ax = axes[1]
    _frame(ax, (0, 3.1), (-0.8, 3.5), titles[1])
    xs = [0.45, 1.05, 1.65, 2.25, 2.8]
    ys = [0.9, 1.5, 2.1, 2.7]
    for x in xs:
        ax.plot([x, x], [0.9, 2.7], color=PRIMARY, lw=1.3)
    for y in ys:
        ax.plot([0.45, 2.8], [y, y], color=PRIMARY, lw=1.3)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            if (i + j) % 2 == 0:
                ax.plot([x], [y], "s", color=ACCENT, ms=4)
    ax.plot([1.55], [3.2], "o", color=SECONDARY, ms=6)
    ax.plot([1.55, 1.55], [3.1, 2.7], color=SECONDARY, lw=1.4)
    ax.text(1.55, 3.4, "时钟源", ha="center", fontsize=7.5)
    ax.text(1.55, -0.05, notes[1], ha="center", va="top", fontsize=8)

    ax = axes[2]
    _frame(ax, (0, 3.1), (-0.8, 3.5), titles[2])
    ax.plot([1.55], [3.2], "o", color=SECONDARY, ms=6)
    ax.text(1.55, 3.4, "时钟源", ha="center", fontsize=7.5)
    ax.plot([1.55, 1.55], [3.1, 2.85], color=PRIMARY, lw=1.4)
    for p, cs in ((1.55, (0.95, 2.15)), (0.95, (0.5, 1.2)), (2.15, (1.9, 2.6))):
        y0 = 2.85 if p == 1.55 else 2.6
        y1 = 2.6 if p == 1.55 else 2.05
        ax.plot([p, cs[0]], [y0, y1], color=PRIMARY, lw=1.3)
        ax.plot([p, cs[1]], [y0, y1], color=PRIMARY, lw=1.3)
    for x in (0.5, 1.2, 1.9, 2.6):
        ax.plot([x, x], [2.05, 1.61], color=PRIMARY, lw=1.3)
        _rbox(ax, x - 0.18, 1.25, 0.36, 0.36, "FF", fc="#E8F5EE", ec=ACCENT, fontsize=7.5)
    ax.text(1.55, -0.05, notes[2], ha="center", va="top", fontsize=8)
    return save(fig, "4.11", "pd-cts-structures", output_dir)


def _pd_cts_params(output_dir: Path | None) -> Path:
    """CTS 四个参数：latency、skew、jitter、占空比失真。"""
    fig, axes = panel_grid(4, ncols=2, width=3.6, height=2.4)

    ax = axes[0]
    _frame(ax, (0, 3.0), (-0.15, 1.78), "latency：源到触发器的总延迟")
    _clk(ax, 1.1, 2.0, delay=0.0, t1=3.0, color=GREY)
    _clk(ax, 0.25, 2.0, delay=0.35, t1=3.0, color=PRIMARY)
    ax.text(0.02, 1.5, "时钟源", fontsize=8, color="#555555")
    ax.text(0.02, 0.64, "触发器时钟", fontsize=8, color=PRIMARY)
    for t in (2.0, 2.35):
        ax.plot([t, t], [0.2, 1.45], color=ORANGE, lw=0.9, ls=":")
    _darrow(ax, 2.0, 0.72, 2.35, 0.72, None, color=ORANGE)
    ax.text(2.5, 0.75, "latency\n0.35 ns", fontsize=8, color=ORANGE, ha="left", va="center")

    ax = axes[1]
    _frame(ax, (1.85, 2.85), (-0.15, 1.78), "skew：两个触发器时钟的固定差")
    _clk(ax, 1.1, 2.0, delay=0.31, t0=1.85, t1=2.85, color=PRIMARY)
    _clk(ax, 0.25, 2.0, delay=0.39, t0=1.85, t1=2.85, color=ACCENT)
    ax.text(1.87, 1.5, "FF_i 时钟", fontsize=8, color=PRIMARY)
    ax.text(1.87, 0.64, "FF_j 时钟", fontsize=8, color=ACCENT)
    for t in (2.31, 2.39):
        ax.plot([t, t], [0.2, 1.45], color=ORANGE, lw=0.9, ls=":")
    _darrow(ax, 2.31, 0.72, 2.39, 0.72, None, color=ORANGE)
    ax.text(2.35, 1.62, "skew 0.08 ns", fontsize=8, color=ORANGE, ha="center")

    ax = axes[2]
    _frame(ax, (0, 1.5), (-0.25, 1.78), "jitter：每个沿的随机晃动")
    _clk(ax, 1.0, 1.0, delay=0.0, t1=1.5, color=GREY, amp=0.25, ls="--")
    rng = np.random.default_rng(5)
    jit = rng.normal(0, 0.025, 4)
    e0, e1, e2 = 0.0 + jit[0], 0.5 + jit[1], 1.0 + jit[2]
    ax.plot([e0, e1, e1, e2, e2, 1.5], [0.8, 0.8, 0.3, 0.3, 0.8, 0.8], color=PRIMARY, lw=1.5)
    for t in (0.0, 0.5, 1.0, 1.5):
        ax.axvspan(t - 0.045, t + 0.045, color=ORANGE, alpha=0.22, lw=0)
    ax.text(0.02, 1.42, "理想时钟（虚线）", fontsize=8, color="#555555")
    ax.text(0.02, 0.05, "实际时钟：阴影是沿的可能范围", fontsize=8, color=ORANGE)

    ax = axes[3]
    _frame(ax, (0, 3.0), (-0.3, 1.78), "占空比失真：高/低宽度不等")
    _clk(ax, 1.05, 2.0, delay=0.0, t1=3.0, color=GREY, amp=0.25, ls="--")
    ax.plot([0.0, 1.1, 1.1, 2.0, 2.0, 3.0], [0.75, 0.75, 0.25, 0.25, 0.75, 0.75], color=PRIMARY, lw=1.5)
    ax.text(0.55, 0.92, "高 1.1 ns", ha="center", fontsize=8, color=PRIMARY)
    ax.text(1.55, 0.12, "低 0.9 ns", ha="center", fontsize=8, color=PRIMARY)
    ax.text(0.02, 1.45, "理想 50%（虚线）", fontsize=8, color="#555555")
    return save(fig, "4.11", "pd-cts-params", output_dir)


def _pd_skew_formula(output_dir: Path | None) -> Path:
    """时钟偏移：两条路径延迟之差（算例：0.39 - 0.31 = 0.08 ns）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.2, width_ratios=[1.25, 1.0])
    _frame(ax1, (0, 6.0), (0, 4.2), "两条时钟路径的延迟")
    _rbox(ax1, 0.25, 1.8, 1.0, 0.8, "PLL\n时钟源", fc="#FFF4E0", ec=ORANGE, fontsize=8)
    ax1.plot([1.25, 1.6], [2.2, 2.2], color="#333333", lw=1.3)
    ax1.plot([1.6, 1.6], [1.3, 3.0], color="#333333", lw=1.3)
    ax1.plot([1.6, 4.7], [3.0, 3.0], color=PRIMARY, lw=1.5)
    ax1.plot([1.6, 4.7], [1.3, 1.3], color=PRIMARY, lw=1.5)
    for x in (2.4, 3.5):
        _rbox(ax1, x, 2.8, 0.6, 0.4, "BUF", fc="#EAF2F8", ec=PRIMARY, fontsize=7.5)
        _rbox(ax1, x, 1.1, 0.6, 0.4, "BUF", fc="#EAF2F8", ec=PRIMARY, fontsize=7.5)
    _rbox(ax1, 4.7, 2.75, 0.9, 0.5, "FF_i", fc="#E8F5EE", ec=ACCENT, fontsize=8)
    _rbox(ax1, 4.7, 1.05, 0.9, 0.5, "FF_j", fc="#E8F5EE", ec=ACCENT, fontsize=8)
    ax1.text(3.1, 3.28, r"$T_{clk_i}$ = 0.39 ns", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(3.1, 0.75, r"$T_{clk_j}$ = 0.31 ns", ha="center", fontsize=8.5, color=PRIMARY)

    ax2.barh([1.6], [0.39], color=PRIMARY, height=0.35)
    ax2.barh([0.8], [0.31], color=ACCENT, height=0.35)
    ax2.set_yticks([1.6, 0.8], ["FF_i 路径", "FF_j 路径"])
    ax2.set_xlim(0, 0.5)
    ax2.set_ylim(0.3, 2.9)
    ax2.set_xlabel("时钟到达时间 (ns)")
    ax2.set_title("差 0.08 ns 就是 skew", fontsize=10)
    ax2.axvline(0.39, color=PRIMARY, ls=":", lw=1.0)
    ax2.axvline(0.31, color=ACCENT, ls=":", lw=1.0)
    ax2.annotate("", xy=(0.39, 1.2), xytext=(0.31, 1.2),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax2.text(0.35, 1.31, r"$T_{skew}$ = 0.39 - 0.31 = 0.08 ns", ha="center", fontsize=8, color=ORANGE)
    ax2.text(0.02, 2.45, "latency 取两条路径平均约 0.35 ns", fontsize=8, color="#555555")
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.11", "pd-skew-formula", output_dir)


def _pd_cts_flow(output_dir: Path | None) -> Path:
    """CTS 命令与效果：时钟周期与 uncertainty、CTS 前后 skew/hold。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.0)
    _frame(ax1, (-0.5, 13.5), (-0.25, 1.9), "create_clock -period 10：周期 10 ns")
    _clk(ax1, 0.3, 10.0, delay=0.0, t0=-0.5, t1=13.5, color=PRIMARY, amp=0.5, lw=1.6)
    ax1.axvspan(9.8, 10.2, color=ORANGE, alpha=0.35, lw=0)
    ax1.axvspan(-0.1, 0.1, color=GREEN, alpha=0.35, lw=0)
    ax1.annotate("setup uncertainty 0.2 ns", xy=(10.0, 0.95), xytext=(5.6, 1.35),
                 fontsize=8, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.annotate("hold uncertainty 0.1 ns", xy=(0.05, 0.95), xytext=(0.6, 1.35),
                 fontsize=8, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    for t in (0, 5, 10):
        ax1.text(t, -0.18, str(t), ha="center", fontsize=7.5, color="#555555")
    ax1.text(13.4, -0.18, "时间 (ns)", ha="right", fontsize=8)

    ax2.set_title("clock_opt + route_clock_nets 的效果（算例）", fontsize=10)
    ax2.barh([2.2, 1.4], [0.15, 0.08], color=[GREY, GREEN], height=0.45)
    ax2.set_yticks([2.2, 1.4], ["CTS 前 skew", "CTS 后 skew"])
    ax2.set_xlim(0, 0.2)
    ax2.set_ylim(0.2, 2.8)
    ax2.set_xlabel("skew (ns)")
    ax2.text(0.157, 2.2, "0.15 ns", va="center", fontsize=8.5)
    ax2.text(0.087, 1.4, "0.08 ns", va="center", fontsize=8.5)
    ax2.text(0.01, 0.5, "hold 违例：修前 120 处 -> 修后 0 处\n时钟缓冲器：约 8000 个", fontsize=8.5, color="#333333")
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.11", "pd-cts-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9.2, 7.2))
    _flow(top)
    _h_tree(bottom)
    return [
        save_svg(fig, "4.11", "pd-flow-cts", output_dir),
        _pd_floorplan_anatomy(output_dir),
        _pd_floorplan_params(output_dir),
        _pd_macro_placement(output_dir),
        _pd_power_grid(output_dir),
        _pd_ir_drop(output_dir),
        _pd_voltage_domains(output_dir),
        _pd_voltage_island(output_dir),
        _pd_place_flow(output_dir),
        _pd_place_density(output_dir),
        _pd_cts_structures(output_dir),
        _pd_cts_params(output_dir),
        _pd_skew_formula(output_dir),
        _pd_cts_flow(output_dir),
        _pd_2ghz_walkthrough(output_dir),
        _pd_skew_sources(output_dir),
        _pd_jitter(output_dir),
        _pd_route_flow(output_dir),
        _pd_metal_stack(output_dir),
        _pd_congestion_cause(output_dir),
        _pd_congestion_fix(output_dir),
        _pd_drc_rules(output_dir),
        _pd_lvs_flow(output_dir),
        _pd_antenna(output_dir),
        _pd_antenna_fix(output_dir),
        _pd_metal_fill(output_dir),
    ]


def _pd_2ghz_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：2 GHz 模块的时序预算堆叠与 WNS 轨迹。"""
    from matplotlib.patches import Patch

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    parts = [
        ("T_cq", SKY),
        ("T_logic", PRIMARY),
        ("T_setup", ORANGE),
        ("T_skew", PURPLE),
    ]
    bars = [
        (0, [0.06, 0.30, 0.03, 0.08], "0.47"),
        (1, [0.06, 0.34, 0.03, 0.08], "0.51"),
        (2, [0.06, 0.30, 0.03, 0.08], "0.47"),
    ]
    for x, vals, total in bars:
        bottom = 0.0
        for (_, c), v in zip(parts, vals):
            ax1.bar(x, v, bottom=bottom, width=0.55, color=c, edgecolor="white", lw=0.8)
            bottom += v
        ax1.text(x, bottom + 0.012, total, ha="center", fontsize=8.5, color="#333333")
    ax1.axhline(0.50, color=SECONDARY, ls="--", lw=1.3)
    ax1.text(2.62, 0.50, "时钟周期 0.50 ns", ha="right", va="center", fontsize=8.5, color=SECONDARY,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    ax1.set_xlim(-0.6, 2.7)
    ax1.set_ylim(0, 0.66)
    ax1.set_xticks([0, 1, 2], ["初始（CTS 后）", "布线后", "ECO 后"])
    ax1.set_ylabel("时间 (ns)")
    ax1.set_title("时序预算：四项耗时之和 vs 周期 0.50 ns", fontsize=10)
    ax1.annotate("余量 0.03", xy=(0.3, 0.49), xytext=(0.5, 0.28), fontsize=8, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.text(1.32, 0.56, "超 0.01（slack -0.01）", ha="left", fontsize=7.5, color=SECONDARY)
    handles = [Patch(facecolor=c, label=n) for n, c in parts]
    ax1.legend(handles=handles, loc="upper left", ncol=4, frameon=False, fontsize=7)
    ax1.grid(True, axis="y", ls="--")

    steps = ["布图", "布局", "CTS", "布线", "ECO"]
    wns = [0.03, 0.03, 0.03, -0.01, 0.03]
    cols = [GREEN if v > 0 else SECONDARY for v in wns]
    ax2.bar(range(5), wns, color=cols, width=0.55)
    ax2.axhline(0, color="#333333", lw=1.0)
    ax2.set_xticks(range(5), steps)
    ax2.set_ylabel("WNS (ns)")
    ax2.set_ylim(-0.065, 0.08)
    ax2.set_title("WNS 轨迹：布线掉到负，ECO 补回", fontsize=10)
    for i, v in enumerate(wns):
        ax2.text(i, v + (0.004 if v > 0 else -0.011), "%+.2f" % v, ha="center", fontsize=8)
    ax2.annotate("绕行 +0.04 ns", xy=(3, -0.012), xytext=(1.3, -0.045), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("换大一档驱动 -0.04 ns", xy=(4, 0.022), xytext=(1.1, 0.062), fontsize=8, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.text(0.0, -0.058, "另：拥塞 1.2% -> 0.4%，skew 0.15 -> 0.08 ns", fontsize=7.5, color="#555555")
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "4.11", "pd-2ghz-walkthrough", output_dir)


def _pd_skew_sources(output_dir: Path | None) -> Path:
    """skew 的四个来源与各自贡献（算例合计 0.08 ns）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.2)
    _frame(ax1, (0, 6.0), (0, 4.0), "四类变化让两条路径不再等长")
    _rbox(ax1, 0.25, 1.7, 1.0, 0.7, "PLL", fc="#FFF4E0", ec=ORANGE, fontsize=8)
    ax1.plot([1.25, 1.8], [2.05, 2.05], color="#333333", lw=1.2)
    ax1.plot([1.8, 1.8], [1.3, 2.8], color="#333333", lw=1.2)
    ax1.plot([1.8, 5.0], [2.8, 2.8], color=PRIMARY, lw=1.4)
    ax1.plot([1.8, 5.0], [1.3, 1.3], color=PRIMARY, lw=1.4)
    _rbox(ax1, 5.0, 2.55, 0.75, 0.5, "FF_i", fc="#E8F5EE", ec=ACCENT, fontsize=8)
    _rbox(ax1, 5.0, 1.05, 0.75, 0.5, "FF_j", fc="#E8F5EE", ec=ACCENT, fontsize=8)
    ax1.text(3.4, 3.05, "路径 i：0.35 + 0.04 ns", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(3.4, 0.85, "路径 j：0.35 - 0.04 ns", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(0.2, 0.3, "工艺 P、温度 T、电压 V、负载 L 不同 -> 两条路径延迟不同", fontsize=8, color="#333333")

    items = ["工艺变化 P", "温度差异 T", "电压差异 V", "负载差异 L"]
    vals = [0.03, 0.02, 0.02, 0.01]
    ax2.barh(range(4), vals, color=[PRIMARY, ORANGE, SECONDARY, SKY], height=0.55)
    ax2.set_yticks(range(4), items)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 0.045)
    for i, v in enumerate(vals):
        ax2.text(v + 0.001, i, "%.2f ns" % v, va="center", fontsize=8)
    ax2.set_xlabel("对 skew 的贡献 (ns)")
    ax2.set_title("各因素对 skew 的贡献（合计 0.08 ns）", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.11", "pd-skew-sources", output_dir)


def _pd_jitter(output_dir: Path | None) -> Path:
    """skew 是固定偏移，jitter 是随机晃动；RJ 高斯、DJ 有界。"""
    fig, axes = panel_grid(3, width=3.2, height=2.8)

    ax = axes[0]
    _frame(ax, (0, 1.5), (-0.25, 1.78), "skew：两条时钟固定错开")
    _clk(ax, 1.0, 1.0, delay=0.0, t1=1.5, color=PRIMARY, amp=0.3)
    _clk(ax, 0.25, 1.0, delay=0.08, t1=1.5, color=ACCENT, amp=0.3)
    ax.text(0.02, 1.45, "FF_i 时钟", fontsize=8, color=PRIMARY)
    ax.text(0.02, 0.7, "FF_j 时钟", fontsize=8, color=ACCENT)
    for t in (0.0, 0.08):
        ax.plot([t, t], [0.15, 1.35], color=ORANGE, lw=0.8, ls=":")
    _darrow(ax, 0.0, 0.88, 0.08, 0.88, None, color=ORANGE)
    ax.text(0.42, 0.88, "固定偏移 0.08 ns", fontsize=8, color=ORANGE, va="center")

    ax = axes[1]
    _frame(ax, (0, 1.5), (-0.25, 1.78), "jitter：每个沿随机晃动")
    _clk(ax, 1.0, 1.0, delay=0.0, t1=1.5, color=GREY, amp=0.25, ls="--")
    rng = np.random.default_rng(5)
    jit = rng.normal(0, 0.03, 4)
    e0, e1, e2 = 0.0 + jit[0], 0.5 + jit[1], 1.0 + jit[2]
    ax.plot([e0, e1, e1, e2, e2, 1.5], [0.78, 0.78, 0.28, 0.28, 0.78, 0.78], color=PRIMARY, lw=1.5)
    for t in (0.0, 0.5, 1.0, 1.5):
        ax.axvspan(t - 0.05, t + 0.05, color=ORANGE, alpha=0.22, lw=0)
    ax.text(0.02, 1.45, "理想时钟（虚线）", fontsize=8, color="#555555")
    ax.text(0.02, -0.16, "实际时钟：阴影是沿的可能范围", fontsize=8, color=ORANGE,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))

    ax = axes[2]
    x = np.linspace(-0.25, 0.25, 400)
    rj = np.exp(-x ** 2 / (2 * 0.05 ** 2)) / (0.05 * np.sqrt(2 * np.pi))
    dj = np.where(np.abs(x) <= 0.07, 1 / 0.14, 0.0)
    ax.plot(x, rj, color=PRIMARY, lw=1.8, label="RJ：高斯，尾部无限")
    ax.plot(x, dj, color=ORANGE, lw=1.6, ls="--", label="DJ：有界，宽度有限")
    ax.set_xlim(-0.25, 0.25)
    ax.set_ylim(0, 9.2)
    ax.set_xlabel("沿的时间偏移 (ns)")
    ax.set_ylabel("概率密度")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax.set_title("RJ 与 DJ 的形状不同", fontsize=10)
    return save(fig, "4.11", "pd-jitter", output_dir)


def _pd_route_flow(output_dir: Path | None) -> Path:
    """布线三步：全局布线、详细布线、后布线优化。"""
    fig, axes = panel_grid(3, width=3.1, height=3.4)

    ax = axes[0]
    _frame(ax, (0, 4.6), (-0.8, 4.6), "全局布线：在 gcell 网格上规划路径")
    for i in range(5):
        ax.plot([0.3, 4.3], [0.4 + i * 0.85, 0.4 + i * 0.85], color=GREY, lw=0.7)
        ax.plot([0.3 + i * 1.0, 0.3 + i * 1.0], [0.4, 3.8], color=GREY, lw=0.7)
    path = [(0.8, 0.8), (1.8, 0.8), (1.8, 2.5), (2.8, 2.5), (2.8, 3.4), (3.8, 3.4)]
    ax.plot([p[0] for p in path], [p[1] for p in path], color=PRIMARY, lw=2.6, solid_joinstyle="round")
    ax.plot([0.8], [0.8], "o", color=SECONDARY, ms=6)
    ax.plot([3.8], [3.4], "o", color=ACCENT, ms=6)
    ax.text(0.45, 0.5, "源", fontsize=8, color=SECONDARY)
    ax.text(3.45, 3.6, "终点", fontsize=8, color=ACCENT)
    ax.text(2.3, -0.35, "只定经过哪些网格，不确定具体轨道", ha="center", fontsize=8)

    ax = axes[1]
    _frame(ax, (0, 4.6), (-0.8, 4.6), "详细布线：定轨道、通孔与金属层")
    for y in np.arange(0.5, 4.0, 0.45):
        ax.plot([0.3, 4.3], [y, y], color="#DCEBF7", lw=0.8)
    for x in np.arange(0.5, 4.3, 0.45):
        ax.plot([x, x], [0.3, 4.0], color="#FCE9B8", lw=0.8)
    ax.plot([0.8, 1.7], [0.95, 0.95], color=PRIMARY, lw=2.4)
    ax.plot([1.7, 1.7], [0.95, 2.3], color=SECONDARY, lw=2.4)
    ax.plot([1.7, 3.4], [2.3, 2.3], color=PRIMARY, lw=2.4)
    ax.plot([1.7], [0.95], "s", color="#333333", ms=5)
    ax.plot([1.7], [2.3], "s", color="#333333", ms=5)
    ax.text(2.3, -0.35, "蓝：M1 横向；橙：M2 纵向；方块：通孔", ha="center", fontsize=8)

    ax = axes[2]
    _frame(ax, (0, 4.6), (-0.8, 4.6), "后布线优化：修 DRC 与时序")
    ax.text(1.1, 4.05, "修复前", ha="center", fontsize=8.5)
    ax.plot([0.3, 2.0], [3.0, 3.0], color=PRIMARY, lw=2.2)
    ax.plot([0.3, 2.0], [2.78, 2.78], color=SECONDARY, lw=2.2)
    ax.plot([1.15], [2.89], "x", color=SECONDARY, ms=8, mew=2.0)
    ax.text(1.1, 2.45, "间距不足（DRC 违例）", ha="center", fontsize=7.5, color=SECONDARY)
    _arrow(ax, 2.1, 2.9, 2.4, 2.9, "#333333")
    ax.text(3.3, 4.05, "修复后", ha="center", fontsize=8.5)
    ax.plot([2.5, 4.3], [3.0, 3.0], color=PRIMARY, lw=2.2)
    ax.plot([2.5, 2.9], [2.78, 2.78], color=SECONDARY, lw=2.2)
    ax.plot([2.9, 2.9], [2.78, 2.4], color=SECONDARY, lw=2.2)
    ax.plot([2.9, 4.3], [2.4, 2.4], color=SECONDARY, lw=2.2)
    ax.plot([3.4], [2.7], "o", color=GREEN, ms=6)
    ax.text(3.3, 1.95, "绕开并重布：间距合规、时序满足", ha="center", fontsize=7.5, color=GREEN)
    ax.text(2.3, -0.35, "修 DRC 违例，同时把关键路径拉短", ha="center", fontsize=8)
    return save(fig, "4.11", "pd-route-flow", output_dir)


def _pd_metal_stack(output_dir: Path | None) -> Path:
    """多层金属堆叠：M1~M3 局部、M4~M6 中间、M7~M10 全局，方向逐层交替。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.6)
    _frame(ax, (0, 11.6), (0, 6.7), "金属堆叠剖面：越往上越粗越厚，相邻层走线方向交替")
    layers = [
        ("M1", "H", 0.20, "#DCEBF7", PRIMARY),
        ("M2", "V", 0.20, "#DCEBF7", PRIMARY),
        ("M3", "H", 0.22, "#DCEBF7", PRIMARY),
        ("M4", "V", 0.30, "#FCE9B8", ORANGE),
        ("M5", "H", 0.30, "#FCE9B8", ORANGE),
        ("M6", "V", 0.32, "#FCE9B8", ORANGE),
        ("M7", "H", 0.42, "#B9D6EC", "#1F5A8A"),
        ("M8", "V", 0.44, "#B9D6EC", "#1F5A8A"),
        ("M9", "H", 0.46, "#B9D6EC", "#1F5A8A"),
        ("M10", "V", 0.50, "#B9D6EC", "#1F5A8A"),
    ]
    y = 0.35
    ys = {}
    for name, direction, th, fc, ec in layers:
        _rect(ax, 1.6, y, 7.4, th, fc=fc, ec=ec, lw=0.9)
        ax.text(1.45, y + th / 2, name, ha="right", va="center", fontsize=8.5, color="#333333")
        ax.text(5.3, y + th / 2, direction, ha="center", va="center", fontsize=8, color="#333333")
        ys[name] = (y, th)
        y += th + 0.28
    for label, lo, hi in (
        ("局部互连 M1~M3", "M1", "M3"),
        ("中间互连 M4~M6", "M4", "M6"),
        ("全局互连 M7~M10+", "M7", "M10"),
    ):
        y0 = ys[lo][0]
        y1 = ys[hi][0] + ys[hi][1]
        ax.annotate("", xy=(9.15, y0), xytext=(9.15, y1),
                    arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
        ax.text(9.3, (y0 + y1) / 2, label, ha="left", va="center", fontsize=8, color="#333333")
    for x in (3.2, 6.0):
        ylo = ys["M1"][0] + ys["M1"][1] / 2
        yhi = ys["M10"][0] + ys["M10"][1] / 2
        ax.plot([x, x], [ylo, yhi], color="#333333", lw=1.0, ls=":")
        ax.text(x, ys["M10"][0] + ys["M10"][1] + 0.12, "通孔堆叠", ha="center", fontsize=7.5,
                color="#333333")
    ax.text(0.1, 0.02, "H = 横向走线，V = 纵向走线：同一层只走一个方向，跨层靠通孔；上层粗厚，电阻小，跑时钟与长线",
            ha="left", fontsize=8, color="#333333")
    return save(fig, "4.11", "pd-metal-stack", output_dir)


def _congestion_before():
    return np.array([
        [0.45, 0.50, 0.55, 0.75, 0.85, 0.80, 0.50, 0.45],
        [0.40, 0.40, 0.95, 0.70, 0.60, 0.55, 0.40, 0.40],
        [0.40, 0.40, 0.95, 0.65, 0.55, 0.50, 0.40, 0.40],
        [0.45, 0.45, 0.90, 0.85, 0.80, 0.60, 0.45, 0.45],
        [0.45, 0.50, 0.85, 0.90, 0.85, 0.80, 0.45, 0.45],
        [0.40, 0.40, 0.60, 0.75, 0.75, 0.95, 0.40, 0.40],
        [0.40, 0.40, 0.50, 0.60, 0.65, 0.90, 0.40, 0.40],
        [0.45, 0.45, 0.45, 0.50, 0.55, 0.50, 0.45, 0.45],
    ])


def _pd_congestion_cause(output_dir: Path | None) -> Path:
    """gcell 拥塞热力图：宏单元旁与高密度区发红。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=4.4)
    g = _congestion_before()
    heatmap(ax, g, cmap="YlOrRd", vmin=0.3, vmax=1.0, texts=[[""] * 8 for _ in range(8)], cbar=True)
    _rect(ax, -0.5, 0.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.2, alpha=0.9, z=4)
    _rect(ax, 5.5, 4.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.2, alpha=0.9, z=4)
    ax.text(0.5, 1.5, "宏单元", ha="center", va="center", fontsize=8.5, color="#333333", zorder=5)
    ax.text(6.5, 5.5, "宏单元", ha="center", va="center", fontsize=8.5, color="#333333", zorder=5)
    bbox_w = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2)
    ax.annotate("宏单元旁：需求 0.95\n资源只有 1.0 -> 热点", xy=(2.0, 1.0), xytext=(2.7, 2.8),
                fontsize=8.5, color=SECONDARY, zorder=6, bbox=bbox_w,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("高密度标准单元区", xy=(3.6, 0.1), xytext=(0.4, 0.15), fontsize=8.5, color=PRIMARY,
                zorder=6, bbox=bbox_w, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax.annotate("宏单元挡住布线通道", xy=(5.5, 5.2), xytext=(1.6, 6.9), fontsize=8.5, color="#333333",
                zorder=6, bbox=bbox_w, arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0))
    ax.set_xlabel("gcell 列（横向）")
    ax.set_ylabel("gcell 行（纵向）")
    ax.set_title("布线拥塞热力图：颜色越深，需求越接近或超过资源（算例 SRAM 旁热点 1.2%）", fontsize=9.5)
    return save(fig, "4.11", "pd-congestion-cause", output_dir)


def _pd_congestion_fix(output_dir: Path | None) -> Path:
    """缓解前后对比：摊开单元、加金属层后热点 1.2% -> 0.4%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6)
    g0 = _congestion_before()
    g1 = np.array([
        [0.45, 0.50, 0.55, 0.65, 0.70, 0.65, 0.50, 0.45],
        [0.40, 0.40, 0.72, 0.62, 0.55, 0.55, 0.40, 0.40],
        [0.40, 0.40, 0.70, 0.60, 0.52, 0.50, 0.40, 0.40],
        [0.45, 0.45, 0.68, 0.66, 0.62, 0.55, 0.45, 0.45],
        [0.45, 0.50, 0.65, 0.66, 0.64, 0.68, 0.45, 0.45],
        [0.40, 0.40, 0.55, 0.62, 0.66, 0.72, 0.40, 0.40],
        [0.40, 0.40, 0.50, 0.55, 0.62, 0.70, 0.40, 0.40],
        [0.45, 0.45, 0.45, 0.50, 0.55, 0.50, 0.45, 0.45],
    ])
    blank = [[""] * 8 for _ in range(8)]
    heatmap(ax1, g0, cmap="YlOrRd", vmin=0.3, vmax=1.0, texts=blank)
    heatmap(ax2, g1, cmap="YlOrRd", vmin=0.3, vmax=1.0, texts=blank)
    _rect(ax1, -0.5, 0.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.0, alpha=0.9, z=4)
    _rect(ax1, 5.5, 4.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.0, alpha=0.9, z=4)
    _rect(ax2, -0.5, 0.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.0, alpha=0.9, z=4)
    _rect(ax2, 5.5, 4.5, 2.0, 2.0, fc="#CCCCCC", ec="#555555", lw=1.0, alpha=0.9, z=4)
    ax1.set_title("缓解前：SRAM 旁热点 1.2%", fontsize=9.5)
    ax2.set_title("缓解后：热点 0.4%", fontsize=9.5)
    ax1.set_xlabel("摊开前：单元挤在热点区")
    ax2.set_xlabel("摊开单元 / 加金属层 / 调电源网格 / 扩面积")
    for ax in (ax1, ax2):
        ax.set_xticks([])
        ax.set_yticks([])
    return save(fig, "4.11", "pd-congestion-fix", output_dir)


def _pd_drc_rules(output_dir: Path | None) -> Path:
    """DRC 五条规则：最小宽度、间距、包围、延伸、密度。"""
    fig, axes = panel_grid(5, ncols=3, width=2.9, height=2.5)

    ax = axes[0]
    _frame(ax, (0, 4), (0, 3.2), "最小宽度")
    _rect(ax, 0.4, 2.05, 3.2, 0.45, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    ax.text(2.0, 2.75, "W >= W_min：合规", ha="center", fontsize=8, color=GREEN)
    _rect(ax, 0.4, 0.75, 1.3, 0.45, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _rect(ax, 1.7, 0.95, 0.6, 0.08, fc="#F6C0B4", ec=SECONDARY, lw=1.0)
    _rect(ax, 2.3, 0.75, 1.3, 0.45, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    ax.plot([2.0], [0.99], "x", color=SECONDARY, ms=9, mew=2.0)
    ax.text(2.0, 0.3, "窄颈 W < W_min：违例", ha="center", fontsize=8, color=SECONDARY)

    ax = axes[1]
    _frame(ax, (0, 4), (0, 3.2), "最小间距")
    _rect(ax, 0.6, 2.1, 3.0, 0.35, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _rect(ax, 0.6, 1.4, 3.0, 0.35, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _darrow(ax, 0.3, 1.75, 0.3, 2.1, None, color=SECONDARY)
    ax.text(0.42, 1.92, "S < S_min", fontsize=7.5, color=SECONDARY, ha="left", va="center")
    ax.plot([2.0], [1.92], "x", color=SECONDARY, ms=9, mew=2.0)
    ax.text(2.0, 2.75, "两线太近：违例", ha="center", fontsize=8, color=SECONDARY)
    _rect(ax, 0.6, 0.25, 3.0, 0.3, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    ax.text(2.0, 0.72, "拉开到 S >= S_min：合规", ha="center", fontsize=7.5, color=GREEN)

    ax = axes[2]
    _frame(ax, (0, 4), (0, 3.3), "最小包围")
    _rect(ax, 1.0, 1.9, 1.4, 1.0, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _rect(ax, 1.5, 2.2, 0.6, 0.6, fc="#777777", ec="#333333", lw=0.8)
    ax.text(2.0, 3.1, "金属包住接触孔", ha="center", fontsize=8, color="#333333")
    ax.text(2.0, 1.62, "包围 >= 下限：合规", ha="center", fontsize=8, color=GREEN)
    _rect(ax, 1.2, 0.35, 1.0, 0.8, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _rect(ax, 1.7, 0.55, 0.6, 0.6, fc="#777777", ec="#333333", lw=0.8)
    ax.plot([2.3], [0.85], "x", color=SECONDARY, ms=9, mew=2.0)
    ax.text(2.0, 0.1, "一侧包围不足：违例", ha="center", fontsize=8, color=SECONDARY)

    ax = axes[3]
    _frame(ax, (0, 4), (0, 3.2), "最小延伸")
    _rect(ax, 1.1, 2.0, 1.8, 0.7, fc="#E6E6E6", ec="#666666", lw=0.9)
    ax.text(1.38, 2.35, "有源区", ha="center", va="center", fontsize=7.5, color="#555555")
    _rect(ax, 1.75, 2.2, 0.5, 1.0, fc="#F6C0B4", ec=SECONDARY, lw=0.9)
    ax.text(2.0, 1.68, "多晶硅超出有源区 >= 下限：合规", ha="center", fontsize=7.5, color=GREEN)
    _rect(ax, 1.1, 0.35, 1.8, 0.7, fc="#E6E6E6", ec="#666666", lw=0.9)
    _rect(ax, 1.75, 0.35, 0.5, 0.7, fc="#F6C0B4", ec=SECONDARY, lw=0.9)
    ax.plot([2.0], [1.08], "x", color=SECONDARY, ms=9, mew=2.0)
    ax.text(2.0, 0.1, "多晶硅齐平无延伸：违例", ha="center", fontsize=7.5, color=SECONDARY)

    ax = axes[4]
    _frame(ax, (0, 4), (0, 3.2), "密度规则")
    _rect(ax, 0.4, 0.5, 3.2, 2.2, fc="#F7F7F7", ec="#333333", lw=1.0)
    for x, y in ((0.7, 1.9), (2.4, 1.6), (1.1, 1.0), (2.8, 0.8)):
        _rect(ax, x, y, 0.5, 0.3, fc="#B9D6EC", ec=PRIMARY, lw=0.8)
    ax.text(2.0, 2.95, "金属密度 < 下限：违例", ha="center", fontsize=8, color=SECONDARY)
    ax.text(2.0, 0.2, "靠金属填充把密度补够", ha="center", fontsize=8, color="#333333")
    return save(fig, "4.11", "pd-drc-rules", output_dir)


def _pd_lvs_flow(output_dir: Path | None) -> Path:
    """LVS：版图提取网表与原理图网表比对，一致才通过。"""
    nodes = flow_nodes([
        ("gds", "版图 GDS\n（几何图形）", "io"),
        ("ext", "提取\n器件类型 + 尺寸 + 连接", "box"),
        ("neta", "版图网表 A", "box"),
        ("sch", "原理图\n（电路连接）", "io"),
        ("netb", "原理图网表 B", "box"),
        ("cmp", "比较\n（图同构）", "decision"),
        ("ok", "一致\nLVS 通过", "end"),
        ("bad", "不一致\n查器件 / 连接 / 端口", "box"),
    ])
    edges = [
        ("gds", "ext"),
        ("ext", "neta"),
        ("sch", "netb"),
        ("neta", "cmp"),
        ("netb", "cmp"),
        ("cmp", "ok", "一致"),
        ("cmp", "bad", "不一致"),
        ("bad", "gds", "修正后重跑", {"style": "dashed", "color": "#D55E00"}),
    ]
    return save_dot(dot_graph(nodes, edges, rankdir="LR"), "4.11", "pd-lvs-flow", output_dir)


def _pd_antenna(output_dir: Path | None) -> Path:
    """天线效应：刻蚀时长金属收集电荷击穿栅氧；AR = A_metal / A_gate。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6)
    _frame(ax1, (0, 5.6), (0, 4.6), "刻蚀时：长金属收集电荷，冲进栅氧")
    _rect(ax1, 0.4, 0.35, 4.8, 0.85, fc="#E6E6E6", ec="#666666", lw=1.0)
    ax1.text(2.8, 0.78, "硅衬底", ha="center", va="center", fontsize=8, color="#555555")
    _rect(ax1, 1.5, 1.2, 0.55, 0.32, fc="#CBE8D8", ec=GREEN, lw=0.9)
    _rect(ax1, 2.75, 1.2, 0.55, 0.32, fc="#CBE8D8", ec=GREEN, lw=0.9)
    _rect(ax1, 2.05, 1.2, 0.7, 0.08, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    _rect(ax1, 2.1, 1.28, 0.6, 0.62, fc="#F6C0B4", ec=SECONDARY, lw=1.0)
    ax1.text(2.4, 1.59, "栅", ha="center", va="center", fontsize=7.5)
    ax1.plot([2.4, 2.4], [1.9, 2.35], color="#333333", lw=1.4)
    _rect(ax1, 0.7, 2.35, 4.2, 0.22, fc="#B9D6EC", ec=PRIMARY, lw=1.0)
    ax1.text(0.55, 2.8, "长金属线（A_metal）", ha="left", fontsize=8, color=PRIMARY,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    _rect(ax1, 0.5, 3.35, 4.6, 0.9, fc="#EFE6F2", ec=PURPLE, lw=0.8, alpha=0.6)
    ax1.text(2.8, 4.02, "等离子体刻蚀：电荷被金属收集", ha="center", fontsize=8, color=PURPLE)
    for x in (1.9, 2.8, 3.6, 4.3):
        ax1.annotate("", xy=(x, 2.62), xytext=(x, 3.3),
                     arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=0.9))
    ax1.annotate("", xy=(2.4, 2.0), xytext=(2.4, 2.3),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2))
    ax1.plot([2.4], [1.24], "*", color=SECONDARY, ms=13)
    ax1.annotate("栅氧化层击穿", xy=(2.45, 1.24), xytext=(3.3, 0.75), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.45, 0.08, "A_gate = 栅面积；A_metal = 连到栅的金属面积", fontsize=8, color="#333333")

    length = np.linspace(0, 25, 200)
    ar = 0.1 * length / (0.1 * 0.05)
    ax2.plot(length, ar, color=PRIMARY, lw=1.8)
    ax2.axhline(300, color=SECONDARY, ls="--", lw=1.2)
    ax2.fill_between(length, 300, 600, color=SECONDARY, alpha=0.12, lw=0)
    ax2.text(0.5, 320, "工艺上限（示意）300", fontsize=8, color=SECONDARY)
    ax2.plot([10], [200], "o", color=GREEN, ms=5)
    ax2.plot([15], [300], "o", color=ORANGE, ms=5)
    ax2.plot([20], [400], "o", color=SECONDARY, ms=5)
    ax2.annotate("L=10 um -> AR=200", xy=(10, 200), xytext=(0.8, 230), fontsize=8, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.annotate("L=20 um -> AR=400 超限", xy=(20, 400), xytext=(3.2, 455), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 25)
    ax2.set_ylim(0, 560)
    ax2.set_xlabel("连到栅的金属线长度 L (um)")
    ax2.set_ylabel("天线比率 AR")
    ax2.set_title("AR = A_metal / A_gate（栅 0.1 um x 0.05 um，金属宽 0.1 um）", fontsize=9)
    ax2.grid(True, ls="--")
    return save(fig, "4.11", "pd-antenna", output_dir)


def _pd_antenna_fix(output_dir: Path | None) -> Path:
    """天线效应三种修法：跳线、插二极管、插缓冲器。"""
    fig, axes = panel_grid(3, width=3.1, height=3.2)
    titles = ["跳线法：长线改走高层", "插二极管：泄放到地", "插缓冲器：拆短长线"]
    notes = [
        "长金属移到高层，栅只连着下层短段",
        "电荷经反偏二极管流到地，不冲栅氧",
        "缓冲器把长金属与栅断开",
    ]
    for k, ax in enumerate(axes):
        _frame(ax, (0, 4.2), (-0.75, 3.6), titles[k])
        _rect(ax, 0.3, 0.4, 3.6, 0.5, fc="#E6E6E6", ec="#666666", lw=0.9)
        if k == 0:
            _rect(ax, 1.6, 0.9, 0.5, 0.3, fc="#F6C0B4", ec=SECONDARY, lw=0.9)
            ax.plot([1.85, 1.85], [1.2, 1.6], color="#333333", lw=1.2)
            ax.plot([0.5, 1.85], [1.6, 1.6], color=PRIMARY, lw=2.2)
            ax.plot([1.85, 2.1], [1.6, 2.6], color="#333333", lw=1.0, ls=":")
            ax.plot([2.1, 3.7], [2.6, 2.6], color=SECONDARY, lw=2.2)
            ax.plot([2.1], [2.6], "s", color="#333333", ms=5)
            ax.text(2.9, 2.9, "高层 M2（长线）", fontsize=7.5, color=SECONDARY, ha="center")
            ax.text(1.2, 1.85, "M1 只剩短段", fontsize=7.5, color=PRIMARY)
        elif k == 1:
            _rect(ax, 0.9, 0.9, 0.5, 0.3, fc="#F6C0B4", ec=SECONDARY, lw=0.9)
            ax.plot([1.15, 1.15], [1.2, 1.9], color="#333333", lw=1.2)
            ax.plot([1.15, 3.8], [1.9, 1.9], color=PRIMARY, lw=2.2)
            ax.plot([2.6, 2.6], [1.9, 1.45], color="#333333", lw=1.2)
            ax.plot([2.4, 2.8], [1.45, 1.45], color="#333333", lw=1.4)
            ax.fill([2.4, 2.8, 2.6], [1.4, 1.4, 1.1], color=SKY)
            ax.plot([2.4, 2.8], [1.1, 1.1], color="#333333", lw=1.4)
            ax.plot([2.6, 2.6], [1.1, 0.9], color="#333333", lw=1.0)
            ax.text(3.05, 1.25, "反偏二极管", fontsize=7.5, color=PRIMARY)
        else:
            _rect(ax, 0.6, 0.9, 0.5, 0.3, fc="#F6C0B4", ec=SECONDARY, lw=0.9)
            ax.plot([0.85, 0.85], [1.2, 1.7], color="#333333", lw=1.2)
            ax.plot([0.85, 1.7], [1.7, 1.7], color=PRIMARY, lw=2.2)
            _rbox(ax, 1.7, 1.45, 0.7, 0.5, "BUF", fc="#EAF2F8", ec=PRIMARY, fontsize=8)
            ax.plot([2.4, 3.8], [1.7, 1.7], color=PRIMARY, lw=2.2)
            ax.text(3.0, 2.05, "长线只剩后半段", fontsize=7.5, color=PRIMARY, ha="center")
        ax.text(2.1, -0.1, notes[k], ha="center", va="top", fontsize=8)
    return save(fig, "4.11", "pd-antenna-fix", output_dir)


def _pd_metal_fill(output_dir: Path | None) -> Path:
    """金属填充：把密度补到下限以上，CMP 才磨得平。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.2)
    _frame(ax1, (0, 10), (0, 4.2), "金属填充：把密度补到工艺下限以上")
    _rect(ax1, 0.3, 0.6, 4.3, 2.8, fc="#F7F7F7", ec="#333333", lw=1.0)
    _rect(ax1, 5.4, 0.6, 4.3, 2.8, fc="#F7F7F7", ec="#333333", lw=1.0)
    orig = [(0.6, 1.2, 0.9, 0.35), (2.1, 2.4, 0.7, 0.3), (3.0, 1.0, 0.6, 0.4), (1.0, 2.7, 0.8, 0.25)]
    for x, y, w, h in orig:
        _rect(ax1, x, y, w, h, fc="#B9D6EC", ec=PRIMARY, lw=0.8)
        _rect(ax1, x + 5.1, y, w, h, fc="#B9D6EC", ec=PRIMARY, lw=0.8)
    for x, y in ((0.7, 0.75), (1.9, 0.8), (2.9, 1.75), (3.9, 2.6), (1.4, 1.9), (2.4, 1.3), (0.8, 3.0), (3.8, 1.2)):
        _rect(ax1, x + 5.1, y, 0.5, 0.25, fc="#E3EEF7", ec=SKY, lw=0.6, ls="--")
    ax1.text(2.45, 3.65, "无填充：密度约 30%", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(7.55, 3.65, "加虚拟金属：密度约 50%", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(5.0, 0.15, "虚线小块 = 虚拟金属（浮空填充，不接任何网络）", ha="center", fontsize=7.5, color="#555555")

    x = np.linspace(0.4, 9.6, 400)
    flat = 2.6 + 0.02 * np.sin(x * 2)
    wavy = 2.6 - 0.28 * np.exp(-((x - 3.2) / 0.9) ** 2) - 0.22 * np.exp(-((x - 7.0) / 1.2) ** 2)
    ax2.fill_between(x, 0.8, flat, color="#DCEBF7", alpha=0.5, lw=0)
    ax2.plot(x, flat, color=GREEN, lw=1.8, label="有填充：表面平坦")
    ax2.plot(x, wavy, color=SECONDARY, lw=1.8, ls="--", label="无填充：局部凹陷")
    ax2.text(0.6, 3.25, "CMP 后的表面轮廓（剖面）", fontsize=8.5, color="#333333")
    ax2.legend(frameon=False, fontsize=8, loc="lower left")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.6, 3.6)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("密度均匀，磨出来才平", fontsize=10)
    return save(fig, "4.11", "pd-metal-fill", output_dir)
