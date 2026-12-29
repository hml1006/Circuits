"""4.10 逻辑综合：转换、优化、工艺映射与约束反馈。"""

from pathlib import Path

import numpy as np

from common import PRIMARY, SECONDARY, save_dot
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, dot_graph, flow_nodes, panel_grid, save

CHAPTERS = ["4.10"]

SYNTH_DOT = r"""
digraph synth {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  rtl  [label="RTL\nVerilog / VHDL", fillcolor="#FDF2E0", color="#E69F00"];
  gtech [label="转换\nGTECH 布尔网表"];
  opt  [label="逻辑优化\n布尔化简 / 重构"];
  map  [label="工艺映射\n选单元 + 驱动强度"];
  net  [label="门级网表\n.v + .sdc", fillcolor="#E8F5EE", color="#009E73"];
  lib  [label="Liberty 库\n时序 / 功耗 / 面积", shape=cylinder, fillcolor="#F3E8F2", color="#CC79A7"];
  cons [label="约束\n时钟 / IO 延迟 / 面积", shape=note, fillcolor="#FFF6CC", color="#E69F00"];
  qor  [label="QoR 报告\nWNS / TNS / 面积 / 功耗", fillcolor="#F3E8F2", color="#CC79A7"];

  rtl -> gtech [label="读入"];
  gtech -> opt [label="等价变换"];
  opt -> map [label="映射"];
  map -> net;
  lib -> map [style=dashed, label="可用单元"];
  cons -> map [style=dashed, label="目标"];
  net -> qor [style=dashed];
  qor -> opt [label="未达标\n再优化", style=dashed, constraint=false, color="#D55E00"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.10）：画图辅助与新增图
# ---------------------------------------------------------------------------


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9, lw=1.2, color="#222222"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, linewidth=lw
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.35)


def _arr(ax, x0, y0, x1, y1, color="#444444", lw=1.2, style="-|>", ls="-"):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls),
    )


def _rect(ax, x, y, w, h, fc, alpha=1.0, ec="white", lw=0.8):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, alpha=alpha))


def _txt(ax, x, y, s, fs=9, color="#333333", ha="center", va="center"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=fs, color=color)


def _gtech(output_dir: Path | None) -> Path:
    """2.2 转换：RTL 代码 -> 语法树 -> GTECH 通用门（与工艺无关）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.3)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.7)
    ax.axis("off")

    _box(ax, 0.1, 2.2, 3.0, 1.6, "", fc="#FDF2E0", ec=ORANGE)
    ax.text(0.3, 3.55, "Verilog RTL", fontsize=9, color=ORANGE, va="center")
    ax.text(0.3, 2.95, "assign y = (a & b) | c;", fontsize=8.5, family="monospace", va="center")
    ax.text(0.3, 2.45, "行为级：只说算什么，不说用哪个门", fontsize=8, color="#555555", va="center")

    _arr(ax, 3.2, 3.0, 3.75, 3.0)
    ax.text(3.48, 3.22, "解析", fontsize=8, ha="center", color="#444444")

    ax.text(5.25, 4.35, "语法树", ha="center", fontsize=9, color="#444444")
    _box(ax, 4.95, 3.30, 0.6, 0.45, "|", fc="white", ec=GREY, fs=9)
    _box(ax, 4.25, 2.40, 0.6, 0.45, "&", fc="white", ec=GREY, fs=9)
    _box(ax, 5.65, 2.40, 0.6, 0.45, "c", fc="white", ec=GREY, fs=9)
    _box(ax, 3.90, 1.50, 0.6, 0.45, "a", fc="white", ec=GREY, fs=9)
    _box(ax, 4.60, 1.50, 0.6, 0.45, "b", fc="white", ec=GREY, fs=9)
    for x0, y0, x1, y1 in (
        (5.25, 3.30, 4.55, 2.85),
        (5.25, 3.30, 5.95, 2.85),
        (4.55, 2.40, 4.20, 1.95),
        (4.55, 2.40, 4.90, 1.95),
    ):
        ax.plot([x0, x1], [y0, y1], color=GREY, lw=1.0)

    _arr(ax, 6.45, 2.3, 7.2, 2.42)
    ax.text(6.78, 2.05, "通用门", fontsize=8, ha="center", color="#444444")

    ax.text(9.6, 4.35, "GTECH 网表（工艺无关）", ha="center", fontsize=9, color="#444444")
    _box(ax, 7.35, 2.6, 1.7, 0.8, "GTECH_AND2", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax, 9.85, 2.6, 1.7, 0.8, "GTECH_OR2", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    ax.text(7.05, 3.55, "a", fontsize=8.5)
    ax.text(7.05, 3.05, "b", fontsize=8.5)
    _arr(ax, 7.2, 3.5, 7.5, 3.3)
    _arr(ax, 7.2, 3.0, 7.5, 3.0)
    _arr(ax, 9.05, 3.0, 9.85, 3.0)
    _arr(ax, 10.7, 2.15, 10.7, 2.6)
    ax.text(10.88, 2.2, "c", fontsize=8.5)
    _arr(ax, 11.55, 3.0, 12.0, 3.0)
    ax.text(12.1, 3.15, "y", fontsize=8.5)

    ax.text(6.0, 0.55, "GTECH 只描述布尔关系，不含单元尺寸、驱动与延迟；到工艺映射才换成具体单元",
            ha="center", fontsize=9, color="#555555")
    ax.set_title("转换（Translation）：RTL 变成与工艺无关的 GTECH 布尔网表", fontsize=10.5)
    return save(fig, "4.10", "synth-gtech", output_dir)


def _bool_opt(output_dir: Path | None) -> Path:
    """2.3 逻辑优化：进位式提取公因式并共用 XOR。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 8)
        ax.set_ylim(0, 6)
        ax.axis("off")

    ax1.set_title("优化前：3 个 AND2 + OR3", fontsize=9.5)
    for y, lab in ((4.0, "AND2(a,b)"), (3.0, "AND2(a,ci)"), (2.0, "AND2(b,ci)")):
        _box(ax1, 0.3, y, 2.5, 0.7, lab, fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax1, 4.3, 2.8, 2.4, 1.1, "OR3\ncarry", fc="#FFF4E0", ec=ORANGE, fs=9)
    for yy in (4.35, 3.35, 2.35):
        _arr(ax1, 2.8, yy, 4.3, 3.35)
    ax1.text(4.0, 1.15, "carry = ab + a ci + b ci\n4 门，且 3 个 AND2 各自为政", ha="center", fontsize=8.5)

    ax2.set_title("优化后：2 个 AND2 + OR2 + 共用 XOR2", fontsize=9.5)
    _box(ax2, 0.3, 3.9, 2.9, 0.8, "XOR2：p = a XOR b", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax2, 0.3, 1.9, 2.9, 0.8, "AND2：g = ab", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax2, 3.9, 1.9, 2.2, 0.8, "AND2：p ci", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax2, 4.4, 3.5, 2.5, 0.9, "OR2：g + p ci\n= carry", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _arr(ax2, 3.2, 4.3, 5.0, 2.7)
    _arr(ax2, 3.2, 2.3, 4.4, 3.7)
    _arr(ax2, 6.1, 2.3, 5.7, 3.5)
    ax2.text(4.0, 1.05, "AND2 从 3 个减到 2 个，OR3 换成 OR2\np 同时送给求和 XOR2，门数和面积一起降", ha="center", fontsize=8.5)

    return save(fig, "4.10", "synth-bool-opt", output_dir)


def _adder_netlist(output_dir: Path | None) -> Path:
    """3.1 转换示例：4 位加法器网表与重组后的进位链。"""
    from common import setup_matplotlib

    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.4, 6.2), gridspec_kw={"height_ratios": [1.0, 1.15]})

    ax1.set_xlim(0, 10.4)
    ax1.set_ylim(0, 4.7)
    ax1.axis("off")
    ax1.set_title("映射结果：4 位行波进位加法器，进位链串联 4 级（关键路径）", fontsize=10.5)
    ax1.text(10.25, 4.35, "RTL: assign {co, s} = a + b + ci;", ha="right", fontsize=8.5,
             family="monospace", color="#555555")

    xs = [0.8, 3.1, 5.4, 7.7]
    for i, x in enumerate(xs):
        _box(ax1, x, 1.4, 1.9, 1.5, "第 %d 位\nXOR2 x 2\nAND2 x 3\nOR3 x 1" % i, fc="#EAF2F8", ec=PRIMARY, fs=7.8)
        _arr(ax1, x + 0.95, 3.55, x + 0.95, 2.9)
        ax1.text(x + 0.95, 3.72, "$a_%d$, $b_%d$" % (i, i), ha="center", fontsize=8, color="#333333")
        _arr(ax1, x + 0.95, 1.4, x + 0.95, 0.8)
        ax1.text(x + 0.95, 0.55, "$s_%d$" % i, ha="center", fontsize=8, color="#333333")
        if i < 3:
            _arr(ax1, x + 1.9, 2.15, xs[i + 1], 2.15, color=SECONDARY, lw=2.2)
    _arr(ax1, 0.15, 2.15, 0.8, 2.15, color=SECONDARY, lw=2.2)
    ax1.text(0.35, 2.42, "$ci$", ha="center", fontsize=8, color=SECONDARY)
    _arr(ax1, 9.6, 2.15, 10.2, 2.15, color=SECONDARY, lw=2.2)
    ax1.text(9.95, 2.42, "$co$", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(5.2, 4.02, "关键路径：进位链 $ci \\to c_1 \\to c_2 \\to c_3 \\to co$，每级 2 级门、4 位串联",
             ha="center", fontsize=9, color=SECONDARY)

    ax2.set_xlim(0, 10.4)
    ax2.set_ylim(0, 4.3)
    ax2.axis("off")
    ax2.set_title("优化后：重组进位链，$p_i=a_i\\oplus b_i$，$g_i=a_i b_i$，$c_{i+1}=g_i+p_i c_i$", fontsize=10.5)
    _box(ax2, 0.4, 2.7, 2.3, 0.95, "XOR2\n$p_i=a_i\\oplus b_i$", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax2, 0.4, 1.1, 2.3, 0.95, "AND2\n$g_i=a_i b_i$", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax2, 3.4, 1.1, 2.1, 0.95, "AND2\n$p_i\\,c_i$", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax2, 6.1, 1.8, 2.4, 0.95, "OR2\n$c_{i+1}=g_i+p_i c_i$", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _arr(ax2, 2.7, 3.17, 4.45, 2.05)
    _arr(ax2, 2.7, 2.05, 6.1, 2.35)
    _arr(ax2, 5.5, 1.57, 7.3, 1.8)
    _arr(ax2, 2.75, 1.57, 3.4, 1.57)
    ax2.text(3.05, 1.85, "$c_i$", fontsize=8.5, color="#333333")
    _arr(ax2, 8.5, 2.28, 9.1, 2.28)
    ax2.text(9.55, 2.28, "$c_{i+1}$", fontsize=8.5, color="#333333")
    ax2.text(5.2, 0.4, "每位进位：AND2 3 个 + OR3 1 个 $\\to$ AND2 2 个 + OR2 1 个；$p_i$ 同时给求和 XOR2",
             ha="center", fontsize=9, color="#333333")
    return save(fig, "4.10", "synth-adder-netlist", output_dir)


def _clk_def(output_dir: Path | None) -> Path:
    """4.2 时钟定义：周期 10 ns，转换时间 0.1 ns，不确定度 0.2 / 0.1 ns。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.0)
    t = np.linspace(0, 30, 3001)
    clk = ((t % 10) < 5).astype(float)
    ax1.plot(t, clk, color=PRIMARY, lw=1.6)
    ax1.annotate("", xy=(10, 1.32), xytext=(0, 1.32), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax1.text(5, 1.42, "period = 10 ns", ha="center", fontsize=9, color=ORANGE)
    ax1.set_xlim(-0.5, 30.5)
    ax1.set_ylim(-0.3, 1.7)
    ax1.set_xticks([0, 10, 20, 30])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_ylabel("电平")
    ax1.set_yticks([0, 1], ["低", "高"])
    ax1.grid(True, ls="--")
    ax1.set_title("时钟定义：每 10 ns 一个周期", fontsize=10)

    t2 = np.linspace(9.65, 10.4, 800)
    y2 = np.clip((t2 - 9.95) / 0.1, 0, 1)
    ax2.plot(t2, y2, color=PRIMARY, lw=1.8)
    ax2.axvspan(9.8, 10.0, color=ORANGE, alpha=0.22, lw=0)
    ax2.axvspan(10.0, 10.1, color=PURPLE, alpha=0.22, lw=0)
    ax2.annotate("setup 不确定度 0.2 ns", xy=(9.9, 1.0), xytext=(9.67, 1.52), fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("hold 不确定度 0.1 ns", xy=(10.05, 0.2), xytext=(10.12, 0.35), fontsize=8, color=PURPLE,
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax2.annotate("转换时间 0.1 ns", xy=(10.0, 0.55), xytext=(10.06, 1.05), fontsize=8, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(9.65, 10.4)
    ax2.set_ylim(-0.3, 1.7)
    ax2.set_xticks([9.7, 9.9, 10.1, 10.3])
    ax2.set_xlabel("时间 (ns)")
    ax2.set_yticks([0, 1], ["低", "高"])
    ax2.grid(True, ls="--")
    ax2.set_title("放大时钟沿：转换时间与不确定度", fontsize=10)
    return save(fig, "4.10", "synth-clk-def", output_dir)


def _input_delay(output_dir: Path | None) -> Path:
    """4.3 输入延迟：外部数据在时钟沿后 0.5 ~ 2.0 ns 之间到达。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.1)
    t = np.linspace(0, 25, 2001)
    clk = ((t % 10) < 5).astype(float)
    ax.plot(t, 2.1 + 0.6 * clk, color=PRIMARY, lw=1.6)

    ax.fill_between([0, 0.5], 0.65, 1.45, color=GREY, alpha=0.35, lw=0)
    ax.fill_between([0.5, 2.0], 0.65, 1.45, facecolor=ORANGE, alpha=0.18, hatch="//", edgecolor=ORANGE, lw=0)
    ax.plot([2.0, 25], [1.35, 1.35], color=SECONDARY, lw=1.8)
    ax.plot([-0.0, 0.5], [0.75, 0.75], color=GREY, lw=1.4)
    ax.axvline(0, color=PRIMARY, ls="--", lw=1.0)
    ax.axvline(0.5, color=GREEN, ls=":", lw=1.0)
    ax.axvline(2.0, color=SECONDARY, ls=":", lw=1.0)

    ax.annotate("", xy=(0.5, 0.45), xytext=(0, 0.45), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
    ax.text(0.25, 0.27, "min 0.5", ha="center", fontsize=8, color=GREEN)
    ax.annotate("", xy=(2.0, 0.9), xytext=(0, 0.9), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(1.0, 1.0, "max 2.0", ha="center", fontsize=8, color=SECONDARY)
    ax.text(11.5, 1.55, "窗口内数据可能变化；2.0 ns 后必须稳定", fontsize=9, color="#444444")
    ax.text(-0.6, 2.4, "clk", ha="right", fontsize=9)
    ax.text(-0.6, 1.05, "data_in", ha="right", fontsize=9)
    ax.set_xlim(-0.6, 25)
    ax.set_ylim(0.1, 2.95)
    ax.set_yticks([])
    ax.set_xlabel("时间 (ns)")
    ax.grid(True, axis="x", ls="--", alpha=0.6)
    ax.set_title("输入延迟：外部信号相对发射沿在 0.5 ~ 2.0 ns 之间到达", fontsize=10)
    return save(fig, "4.10", "synth-input-delay", output_dir)


def _output_delay(output_dir: Path | None) -> Path:
    """4.4 输出延迟：输出在捕获沿前 3.0 ns 稳定，沿后保持 0.5 ns。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.1)
    t = np.linspace(0, 25, 2001)
    clk = ((t % 10) < 5).astype(float)
    ax.plot(t, 2.1 + 0.6 * clk, color=PRIMARY, lw=1.6)

    ax.plot([0, 7.0], [0.75, 0.75], color=GREY, lw=1.4)
    ax.plot([7.0, 10.5], [1.35, 1.35], color=SECONDARY, lw=1.8)
    ax.plot([10.5, 25], [0.75, 0.75], color=GREY, lw=1.4)
    ax.plot([7.0, 7.0], [0.75, 1.35], color=SECONDARY, lw=1.2)
    ax.plot([10.5, 10.5], [1.35, 0.75], color=SECONDARY, lw=1.2)
    ax.fill_between([7.0, 10.0], 0.65, 1.45, facecolor=ORANGE, alpha=0.16, lw=0)
    ax.fill_between([10.0, 10.5], 0.65, 1.45, facecolor=PURPLE, alpha=0.18, lw=0)
    ax.axvline(10.0, color=PRIMARY, ls="--", lw=1.0)

    ax.annotate("", xy=(10.0, 1.62), xytext=(7.0, 1.62),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(8.5, 1.73, "output_delay -max 3.0", ha="center", fontsize=8.5, color=ORANGE)
    ax.annotate("", xy=(10.5, 0.45), xytext=(10.0, 0.45),
                arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.2))
    ax.text(11.1, 0.45, "min 0.5", ha="left", fontsize=8.5, color=PURPLE)
    ax.text(13.5, 1.5, "输出要在捕获沿前 3.0 ns 稳定，并保持到沿后 0.5 ns", fontsize=9, color="#444444")
    ax.text(-0.6, 2.4, "clk", ha="right", fontsize=9)
    ax.text(-0.6, 1.05, "data_out", ha="right", fontsize=9)
    ax.set_xlim(-0.6, 25)
    ax.set_ylim(0.1, 2.95)
    ax.set_yticks([])
    ax.set_xlabel("时间 (ns)")
    ax.grid(True, axis="x", ls="--", alpha=0.6)
    ax.set_title("输出延迟：外部逻辑要求输出提前 3.0 ns 稳定、沿后保持 0.5 ns", fontsize=10)
    return save(fig, "4.10", "synth-output-delay", output_dir)


def _area_limit(output_dir: Path | None) -> Path:
    """4.5 面积约束：set_max_area 1000 是上限，初始 1200 压到 960。"""
    fig, (ax,) = panel_grid(1, width=6.2, height=3.3)
    xs = [0, 1]
    vals = [1200, 960]
    ax.bar(xs, vals, width=0.55, color=[SECONDARY, GREEN], alpha=0.85)
    ax.axhline(1000, color=ORANGE, ls="--", lw=1.5)
    ax.text(1.42, 1070, "set_max_area = 1000（上限）", ha="right", fontsize=9, color=ORANGE)
    for x, v in zip(xs, vals):
        ax.text(x, v + 30, str(v), ha="center", fontsize=9)
    ax.text(0.5, 1340, "面积优化：1200 $\\to$ 960（-20%）", ha="center", fontsize=9, color="#555555")
    ax.set_xticks(xs, ["初始映射", "面积优化后"])
    ax.set_ylim(0, 1450)
    ax.set_ylabel("面积（示意单位）")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("面积约束：上限 1000，超过就要继续做面积优化", fontsize=10)
    return save(fig, "4.10", "synth-area-limit", output_dir)


def _power_limit(output_dir: Path | None) -> Path:
    """4.6 功耗约束：动态 112 -> 85 mW（限 100），漏电 12 -> 8 mW（限 10）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.2)
    for ax, vals, limit, ylab, title in (
        (ax1, [112, 85], 100, "动态功耗 (mW)", "动态功耗：限值 100 mW"),
        (ax2, [12, 8], 10, "漏电功耗 (mW)", "漏电功耗：限值 10 mW"),
    ):
        ax.bar([0, 1], vals, width=0.55, color=[SECONDARY, GREEN], alpha=0.85)
        ax.axhline(limit, color=ORANGE, ls="--", lw=1.4)
        ax.text(1.42, limit * 1.04, "limit = %d mW" % limit, ha="right", fontsize=8.5, color=ORANGE)
        for x, v in zip([0, 1], vals):
            ax.text(x, v + limit * 0.03, str(v), ha="center", fontsize=9)
        ax.set_xticks([0, 1], ["优化前", "优化后"])
        ax.set_ylim(0, limit * 1.35)
        ax.set_ylabel(ylab)
        ax.grid(True, axis="y", ls="--")
        ax.set_title(title, fontsize=9.5)
    return save(fig, "4.10", "synth-power-limit", output_dir)


def _setup_timeline(output_dir: Path | None) -> Path:
    """5.1 建立时间检查时间轴：10 ns 周期内四项耗时与 slack 0.15 ns。"""
    from common import setup_matplotlib

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(8.8, 5.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.1], hspace=0.42)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    t = np.linspace(-0.5, 10.5, 4001)
    clk = np.where(t < 0, 0.0, ((t % 10) < 5).astype(float))
    ax1.plot(t, 2.7 + 0.6 * clk, color=PRIMARY, lw=1.6)
    ax1.plot(t, 1.5 + 0.6 * (t >= 0.35), color=SKY, lw=1.8)
    ax1.plot(t, 0.5 + 0.6 * (t >= 9.55), color=SECONDARY, lw=1.8)
    ax1.axvline(0, color=ORANGE, ls="--", lw=1.0)
    ax1.axvline(10, color=ORANGE, ls="--", lw=1.0)
    ax1.text(0, 3.5, "发射沿", ha="center", fontsize=9, color=ORANGE)
    ax1.text(10, 3.5, "捕获沿", ha="center", fontsize=9, color=ORANGE)
    ax1.annotate("", xy=(0.35, 2.28), xytext=(0, 2.28),
                 arrowprops=dict(arrowstyle="<->", color=SKY, lw=1.2))
    ax1.annotate("", xy=(9.55, 2.28), xytext=(0.35, 2.28),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.annotate("$T_{cq}$=0.35", xy=(0.17, 2.30), xytext=(1.05, 2.44), fontsize=8.5, color=SKY,
                 arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    ax1.text(4.9, 2.42, "$T_{logic}$=9.2 ns", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(6.9, 3.5, "最后 0.6 ns 放大见下图", fontsize=8.5, color="#555555")
    ax1.text(-0.6, 3.0, "CLK", ha="right", fontsize=9)
    ax1.text(-0.6, 1.8, "Q（发射端）", ha="right", fontsize=9)
    ax1.text(-0.6, 0.8, "D（捕获端）", ha="right", fontsize=9)
    ax1.set_xlim(-0.6, 10.5)
    ax1.set_ylim(-0.1, 3.85)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ns)")
    ax1.grid(True, axis="x", ls="--", alpha=0.5)
    ax1.set_title("建立时间检查：一个周期里要装下 $T_{cq}+T_{logic}+T_{setup}+T_{skew}$", fontsize=10)

    ax2.set_xlim(9.48, 10.12)
    ax2.set_ylim(-0.05, 2.55)
    segs = [
        (9.55, 9.70, GREEN, "Slack 0.15 ns：数据早到，余量"),
        (9.70, 9.88, ORANGE, "$T_{setup}$ 0.18 ns：沿前必须稳定"),
        (9.88, 10.00, PURPLE, "$T_{skew}$ 0.12 ns：时钟偏移"),
    ]
    for x0, x1, c, _ in segs:
        _rect(ax2, x0, 0.6, x1 - x0, 0.5, c, alpha=0.85, lw=1.0)
    for i, (_, _, c, lab) in enumerate(segs):
        ax2.text(9.52, 1.3 + i * 0.42, lab, ha="left", fontsize=8.5, color=c)
    ax2.axvline(9.55, color=SECONDARY, ls="--", lw=1.0)
    ax2.axvline(10.0, color=ORANGE, ls="--", lw=1.0)
    ax2.text(9.55, 0.32, "到达 9.55", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(10.0, 0.32, "捕获 10.0", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(9.52, 0.05, "9.55 + 0.15 + 0.18 + 0.12 = 10.0 ns，余量只剩 0.15 ns", ha="left", fontsize=8.5, color="#444444")
    ax2.set_xticks([9.55, 9.70, 9.88, 10.0], ["9.55", "9.70", "9.88", "10.00"])
    ax2.set_yticks([])
    ax2.set_xlabel("时间 (ns)")
    ax2.grid(True, axis="x", ls="--", alpha=0.4)
    ax2.set_title("放大：slack 0.15 ns 是唯一可压缩的余量", fontsize=10)
    return save(fig, "4.10", "synth-setup-timeline", output_dir)


def _hold_timeline(output_dir: Path | None) -> Path:
    """5.2 保持时间检查：最快到达 0.80 ns 晚于要求守住 0.22 ns。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.4)
    t = np.linspace(-0.05, 1.0, 1200)
    clk = np.where(t < 0, 0.0, 1.0)
    ax.plot(t, 3.0 + 0.35 * clk, color=PRIMARY, lw=1.6)
    ax.plot(t, 2.2 + 0.3 * (t < 0.80), color=SKY, lw=1.8)
    ax.axvline(0, color=ORANGE, ls="--", lw=1.0)
    ax.text(0, 3.55, "发射沿 0", ha="center", fontsize=9, color=ORANGE)
    ax.text(-0.05, 3.15, "CLK", ha="right", fontsize=9)
    ax.text(-0.05, 2.35, "新数据", ha="right", fontsize=9)

    _rect(ax, 0, 1.55, 0.35, 0.3, SKY, alpha=0.9)
    _rect(ax, 0.35, 1.55, 0.45, 0.3, PRIMARY, alpha=0.85)
    ax.text(0.175, 1.70, "$T_{cq}$", ha="center", fontsize=8.5, color="#222222")
    ax.text(0.575, 1.70, "$T_{logic}$(min)", ha="center", fontsize=8, color="#222222")
    _rect(ax, 0, 0.65, 0.10, 0.3, ORANGE, alpha=0.9)
    _rect(ax, 0.10, 0.65, 0.12, 0.3, PURPLE, alpha=0.9)
    ax.text(0.0, 0.38, "必须守住 0.22 ns：$T_{hold}$ 0.10 + $T_{skew}$ 0.12", ha="left", fontsize=8.5, color="#444444")
    ax.annotate("", xy=(0.80, 1.25), xytext=(0.22, 1.25),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.4))
    ax.text(0.51, 1.34, "保持裕量 0.58 ns", ha="center", fontsize=9, color=GREEN)
    ax.text(0.80, 2.62, "最早到达 0.80 ns", ha="left", fontsize=8.5, color=SECONDARY)
    ax.axvline(0.22, color=PURPLE, ls=":", lw=1.0)
    ax.text(0.42, 3.55, "示意值：$T_{cq}$ 0.35，$T_{logic}$(min) 0.45，$T_{hold}$ 0.10，$T_{skew}$ 0.12",
            ha="left", fontsize=7.5, color="#666666")
    ax.set_xlim(-0.07, 1.0)
    ax.set_ylim(0.0, 3.75)
    ax.set_yticks([])
    ax.set_xlabel("时间 (ns)")
    ax.grid(True, axis="x", ls="--", alpha=0.5)
    ax.set_title("保持时间检查：最快到达 0.80 ns 必须晚于 0.22 ns", fontsize=10)
    return save(fig, "4.10", "synth-hold-timeline", output_dir)


def _slack_bar(output_dir: Path | None) -> Path:
    """5.3 时序裕量：到达早于要求为正 slack，晚于要求为负 slack。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    ax.barh([1], [9.55], height=0.42, color=PRIMARY, alpha=0.55)
    ax.barh([1], [0.15], left=[9.55], height=0.42, color=GREEN, alpha=0.9)
    ax.barh([0], [9.70], height=0.42, color=PRIMARY, alpha=0.55)
    ax.barh([0], [0.90], left=[9.70], height=0.42, color=SECONDARY, alpha=0.85)
    ax.axvline(9.70, color=ORANGE, ls="--", lw=1.4)
    ax.text(9.70, 1.62, "$T_{required}$ = 9.70 ns", ha="center", fontsize=9, color=ORANGE)
    ax.annotate("Slack = +0.15 ns（满足）", xy=(9.625, 1.22), xytext=(6.4, 1.45), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax.annotate("Slack = -0.90 ns（违反）", xy=(10.15, -0.22), xytext=(6.2, -0.55), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.set_yticks([1, 0], ["路径 A：到达 9.55 ns", "路径 B：到达 10.60 ns"])
    ax.set_xlim(0, 11.4)
    ax.set_ylim(-0.85, 1.85)
    ax.set_xlabel("时间 (ns)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("时序裕量：Slack = $T_{required}$ - $T_{arrival}$", fontsize=10)
    return save(fig, "4.10", "synth-slack-bar", output_dir)


def _adder_walk(output_dir: Path | None) -> Path:
    """走一遍：五步流程与关键数字 Tlogic 9.2 -> 8.4、slack 0.15 -> 0.95。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7, width_ratios=[1.15, 1.0])
    ax1.set_xlim(0, 3.9)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    steps = [
        ("1 转换：4 个全加器 GTECH", "#EAF2F8", PRIMARY),
        ("2 优化：重组进位链", "#EAF2F8", PRIMARY),
        ("3 映射：小驱动，$T_{logic}$=9.2，slack 0.15", "#FFF4E0", ORANGE),
        ("4 再优化：大驱动 + 复制，$T_{logic}$=8.4，slack 0.95", "#E8F5EE", GREEN),
        ("5 交付：网表 + SDC + 等价性", "#EAF2F8", PRIMARY),
    ]
    ys = [4.15, 3.2, 2.25, 1.3, 0.35]
    for (lab, fc, ec), y in zip(steps, ys):
        _box(ax1, 0.15, y, 3.55, 0.68, lab, fc=fc, ec=ec, fs=7.8)
        if y > 0.4:
            _arr(ax1, 1.92, y, 1.92, y - 0.27)
    ax1.set_title("走一遍：五步从 RTL 到可交付网表", fontsize=9.5)

    x = np.arange(2)
    before = [9.2, 0.15]
    after = [8.4, 0.95]
    ax2.bar(x - 0.17, before, width=0.32, color=SECONDARY, alpha=0.85, label="映射后（第 3 步）")
    ax2.bar(x + 0.17, after, width=0.32, color=GREEN, alpha=0.85, label="再优化后（第 4 步）")
    for xi, v in zip(x - 0.17, before):
        ax2.text(xi, v + 0.25, ("%.2f" % v).rstrip("0").rstrip("."), ha="center", fontsize=8.5)
    for xi, v in zip(x + 0.17, after):
        ax2.text(xi, v + 0.25, ("%.2f" % v).rstrip("0").rstrip("."), ha="center", fontsize=8.5)
    ax2.set_xticks(x, ["$T_{logic}$ (ns)", "Slack (ns)"])
    ax2.set_ylim(0, 11.5)
    ax2.set_ylabel("时间 (ns)")
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(loc="center right", frameon=False, fontsize=8)
    ax2.text(0.5, 10.85, "面积 +6%，换 0.8 ns 余量", ha="center", fontsize=8.5, color="#555555")
    ax2.set_title("关键数字：9.2 $\\to$ 8.4 ns，0.15 $\\to$ 0.95 ns", fontsize=9.5)
    return save(fig, "4.10", "synth-adder-walk", output_dir)


def _opt_timing(output_dir: Path | None) -> Path:
    """6.1 时序优化：逻辑重构、插缓冲/加大驱动、复制寄存器。"""
    fig, axes = panel_grid(3, width=3.5, height=3.7)
    for ax in axes:
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 5.2)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("（a）逻辑重构", fontsize=9.5)
    ax.text(3, 4.75, "优化前：4 级，0.90 ns", ha="center", fontsize=8.5, color=SECONDARY)
    for i, x in enumerate([0.1, 1.2, 2.3, 3.4]):
        _box(ax, x, 3.3, 0.9, 0.55, "级%d" % (i + 1), fc="#FDECEA", ec=SECONDARY, fs=8)
        if i < 3:
            _arr(ax, x + 0.9, 3.58, x + 1.1, 3.58)
    ax.text(3, 2.72, "优化后：3 级，0.70 ns", ha="center", fontsize=8.5, color=GREEN)
    for i, x in enumerate([0.4, 1.8, 3.2]):
        _box(ax, x, 1.2, 1.1, 0.6, "级%d" % (i + 1), fc="#E8F5EE", ec=GREEN, fs=8)
        if i < 2:
            _arr(ax, x + 1.1, 1.5, x + 1.4, 1.5)
    ax.text(3, 0.55, "级数少一级，延迟降 0.20 ns", ha="center", fontsize=8, color="#555555")

    ax = axes[1]
    ax.set_title("（b）缓冲 / 加大驱动", fontsize=9.5)
    ax.text(3, 4.75, "优化前：1.20 ns", ha="center", fontsize=8.5, color=SECONDARY)
    _box(ax, 0.2, 3.3, 1.3, 0.6, "弱驱动", fc="#FDECEA", ec=SECONDARY, fs=8)
    _box(ax, 3.7, 3.3, 1.9, 0.6, "3 个负载", fc="white", ec=GREY, fs=8)
    _arr(ax, 1.5, 3.6, 3.7, 3.6, lw=1.6)
    ax.text(2.6, 3.78, "长线", ha="center", fontsize=8, color="#555555")
    ax.text(3, 2.72, "优化后：0.75 ns", ha="center", fontsize=8.5, color=GREEN)
    _box(ax, 0.1, 1.2, 1.2, 0.6, "大驱动", fc="#E8F5EE", ec=GREEN, fs=8)
    _box(ax, 1.7, 1.2, 1.1, 0.6, "缓冲器", fc="#E8F5EE", ec=GREEN, fs=8)
    _box(ax, 3.5, 1.2, 2.0, 0.6, "3 个负载", fc="white", ec=GREY, fs=8)
    _arr(ax, 1.3, 1.5, 1.7, 1.5)
    _arr(ax, 2.8, 1.5, 3.5, 1.5)
    ax.text(3, 0.55, "驱动强一点、中途补一级缓冲", ha="center", fontsize=8, color="#555555")

    ax = axes[2]
    ax.set_title("（c）复制寄存器降扇出", fontsize=9.5)
    ax.text(3, 4.75, "优化前：扇出 4，0.80 ns", ha="center", fontsize=8.5, color=SECONDARY)
    _box(ax, 0.2, 3.3, 1.4, 0.6, "1 个 FF", fc="#FDECEA", ec=SECONDARY, fs=8)
    _box(ax, 3.4, 3.3, 2.2, 0.6, "4 个负载", fc="white", ec=GREY, fs=8)
    _arr(ax, 1.6, 3.6, 3.4, 3.6, lw=1.6)
    ax.text(2.5, 3.78, "扇出 4", ha="center", fontsize=8, color="#555555")
    ax.text(3, 2.72, "优化后：扇出 2，0.45 ns", ha="center", fontsize=8.5, color=GREEN)
    _box(ax, 0.1, 1.5, 1.2, 0.55, "FF A", fc="#E8F5EE", ec=GREEN, fs=8)
    _box(ax, 0.1, 0.6, 1.2, 0.55, "FF B", fc="#E8F5EE", ec=GREEN, fs=8)
    _box(ax, 3.4, 0.85, 2.2, 1.0, "各 2 个负载", fc="white", ec=GREY, fs=8)
    _arr(ax, 1.3, 1.78, 3.4, 1.55)
    _arr(ax, 1.3, 0.88, 3.4, 1.15)
    ax.text(3, 0.2, "复制后每个 FF 只带一半负载", ha="center", fontsize=8, color="#555555")
    return save(fig, "4.10", "synth-opt-timing", output_dir)


def _opt_area(output_dir: Path | None) -> Path:
    """6.2 面积优化：两个加法器改为共享一个加法器。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 5)
        ax.axis("off")

    ax1.set_title("优化前：两个加法器并行（面积 240）", fontsize=9.5)
    _box(ax1, 0.3, 3.2, 1.9, 0.8, "加法器\na + b", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax1, 0.3, 1.4, 1.9, 0.8, "加法器\nc + d", fc="#FDECEA", ec=SECONDARY, fs=8.5)
    _box(ax1, 3.1, 2.3, 1.5, 0.8, "MUX", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _arr(ax1, 2.2, 3.6, 3.1, 2.85)
    _arr(ax1, 2.2, 1.8, 3.1, 2.55)
    _arr(ax1, 4.6, 2.7, 5.3, 2.7)
    ax1.text(5.5, 2.7, "y", fontsize=9, va="center")
    ax1.text(3.85, 3.55, "sel", ha="center", fontsize=8.5)
    _arr(ax1, 3.85, 3.45, 3.85, 3.1)
    ax1.text(3, 0.55, "两个加法器各算一路，但同一时刻只用一路", ha="center", fontsize=8, color="#555555")

    ax2.set_title("优化后：共享一个加法器（面积 150）", fontsize=9.5)
    _box(ax2, 0.2, 3.2, 1.6, 0.8, "MUX\na / c", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(ax2, 0.2, 1.4, 1.6, 0.8, "MUX\nb / d", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(ax2, 2.5, 2.3, 1.9, 0.8, "共享加法器", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(ax2, 1.8, 3.6, 2.5, 2.85)
    _arr(ax2, 1.8, 1.8, 2.5, 2.55)
    _arr(ax2, 4.4, 2.7, 5.2, 2.7)
    ax2.text(5.4, 2.7, "y", fontsize=9, va="center")
    ax2.text(3, 0.55, "2 个 MUX（30）+ 1 个加法器（120）= 150，省 37%\n代价：同一份数据分两拍算", ha="center", fontsize=8, color="#555555")
    return save(fig, "4.10", "synth-opt-area", output_dir)


def _qor_wns(output_dir: Path | None) -> Path:
    """7.1 评估指标：slack 分布直方图，WNS=-0.42、TNS=-0.91。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.5)
    slacks = np.array([-0.42, -0.31, -0.18, 0.05, 0.12, 0.20, 0.33, 0.41, 0.55, 0.62])
    x = np.arange(len(slacks))
    colors = [SECONDARY if v < 0 else GREEN for v in slacks]
    ax.bar(x, slacks, width=0.62, color=colors, alpha=0.9)
    ax.axhline(0, color="#333333", lw=0.9)
    ax.plot([-0.35, 2.35], [0.58, 0.58], color=SECONDARY, lw=1.0)
    ax.plot([-0.35, -0.35], [0.50, 0.58], color=SECONDARY, lw=1.0)
    ax.plot([2.35, 2.35], [0.50, 0.58], color=SECONDARY, lw=1.0)
    ax.text(1.9, 0.72, "TNS = -0.91 ns：3 条负 slack 之和", ha="center", fontsize=9, color=SECONDARY)
    ax.annotate("WNS = -0.42 ns（最差一条）", xy=(0, -0.42), xytext=(0.5, -0.78), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.text(7.2, 0.72, "最差保持 slack = +0.08 ns", ha="center", fontsize=8.5, color="#555555")
    ax.set_xticks(x, ["P%d" % (i + 1) for i in range(len(slacks))])
    ax.set_xlim(-0.6, 9.6)
    ax.set_ylim(-0.9, 0.95)
    ax.set_xlabel("时序路径（按 slack 从小到大排列）")
    ax.set_ylabel("Slack (ns)")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("QoR 看板：WNS 看最差一条，TNS 看所有负 slack 的总和", fontsize=10)
    return save(fig, "4.10", "synth-qor-wns", output_dir)


def _reports(output_dir: Path | None) -> Path:
    """7.2 综合报告：网表与约束生成四份报告。"""
    nodes = [
        ("net", "门级网表 top_synth.v", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("sdc", "约束 top_synth.sdc", {"shape": "note", "fillcolor": "#FFF6CC", "color": ORANGE}),
        ("timing", "report_timing -nworst 10\n时序报告 timing.rpt", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("area", "report_area\n面积报告 area.rpt", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("power", "report_power\n功耗报告 power.rpt", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("qor", "report_qor\nQoR 汇总 qor.rpt", {"fillcolor": "#F3E8F2", "color": PURPLE}),
    ]
    edges = [
        ("net", "timing"),
        ("net", "area"),
        ("net", "power"),
        ("net", "qor"),
        ("sdc", "timing", "检查依据", {"style": "dashed", "color": ORANGE}),
    ]
    src = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": "0.3", "ranksep": "0.55"})
    return save_dot(src, "4.10", "synth-reports", output_dir)


def _dc_flow(output_dir: Path | None) -> Path:
    """8.1 Design Compiler 脚本：五段命令对应五步动作。"""
    nodes = flow_nodes([
        ("read", "读入与展开\nread_verilog\ncurrent_design / link / uniquify", "start"),
        ("lib", "指定工艺库与线负载\ntarget_library / link_library\nset_wire_load_model"),
        ("clk", "时钟约束\ncreate_clock -period 10"),
        ("comp", "编译优化\ncompile_ultra"),
        ("out", "报告与写出\nreport_timing / report_area\nwrite -f verilog / write_sdc", "end"),
    ])
    edges = [("read", "lib"), ("lib", "clk"), ("clk", "comp"), ("comp", "out")]
    src = dot_graph(nodes, edges, rankdir="TB", graph_attrs={"nodesep": "0.25", "ranksep": "0.28"})
    return save_dot(src, "4.10", "synth-dc-flow", output_dir)


def _liberty(output_dir: Path | None) -> Path:
    """9.1 工艺库依赖性：Liberty 库的四类信息喂给综合工具。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.text(3.5, 4.55, "Liberty 库（.lib / .db）", ha="center", fontsize=10, color=PRIMARY)
    boxes = [
        (0.3, 3.1, "时序模型\n单元延迟、转换时间"),
        (0.3, 1.8, "功耗模型\n内部功耗、漏电功耗"),
        (3.7, 3.1, "面积信息\n每个单元占多少面积"),
        (3.7, 1.8, "约束信息\nsetup / hold 时间"),
    ]
    for x, y, lab in boxes:
        _box(ax, x, y, 3.0, 1.0, lab, fc="#F3E8F2", ec=PURPLE, fs=8.5)
    _box(ax, 8.3, 2.35, 3.4, 1.6, "综合工具\n选单元、算延迟\n按约束做优化", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _arr(ax, 6.9, 2.9, 8.3, 3.1, lw=1.6)
    ax.text(6.0, 0.75, "库里没有的单元，综合工具造不出来；换库就等于换一套延迟、面积、功耗数字",
            ha="center", fontsize=9, color="#555555")
    ax.set_title("工艺库依赖性：综合只能在 Liberty 给出的单元里挑", fontsize=10.5)
    return save(fig, "4.10", "synth-liberty", output_dir)


def _node_wire(output_dir: Path | None) -> Path:
    """9.2 不同工艺库差异：线延迟占比随节点上升，策略分四段（示意值）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.4)
    nodes = ["180 nm", "130 nm", "90 nm", "65 nm", "45 nm", "28 nm", "16 nm", "7 nm"]
    share = [10, 15, 25, 35, 45, 55, 60, 65]
    x = np.arange(len(nodes))
    ax.plot(x, share, "-o", color=PRIMARY, lw=1.8, ms=6)
    ax.fill_between(x, share, color=PRIMARY, alpha=0.08, lw=0)
    for xv in (1.5, 3.5, 5.5):
        ax.axvline(xv, color=GREY, ls=":", lw=1.0)
    for (x0, x1, lab, c) in (
        (-0.35, 1.45, "面积优先", SECONDARY),
        (1.55, 3.45, "时序优先", ORANGE),
        (3.55, 5.45, "功耗-时序平衡", GREEN),
        (5.55, 7.35, "多 Vt 混合", PURPLE),
    ):
        ax.text((x0 + x1) / 2, 78, lab, ha="center", fontsize=8.5, color=c)
    for xi, v in zip(x, share):
        ax.text(xi, v + 3, "%d" % v, ha="center", fontsize=8, color="#444444")
    ax.set_xticks(x, nodes)
    ax.set_ylim(0, 88)
    ax.set_xlabel("工艺节点")
    ax.set_ylabel("线延迟占总延迟比例（示意 %）")
    ax.grid(True, axis="y", ls="--")
    ax.text(0.01, 0.03, "示意值：用来说明趋势，不是某一工艺库的实测数据", transform=ax.transAxes,
            fontsize=8, color="#666666")
    ax.set_title("线延迟占比随节点上升，综合策略跟着换挡", fontsize=10)
    return save(fig, "4.10", "synth-node-wire", output_dir)


def _scan_replace(output_dir: Path | None) -> Path:
    """10.1 综合阶段的 DFT：普通 DFF 换成 SDFF，再串成扫描链。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.0, 1.15])
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    ax1.set_title("触发器替换：DFF 变成带 MUX 的 SDFF", fontsize=9.5)
    _box(ax1, 1.5, 3.5, 1.6, 0.9, "DFF", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _arr(ax1, 0.5, 4.05, 1.5, 4.05)
    _arr(ax1, 0.5, 3.75, 1.5, 3.75)
    _arr(ax1, 3.1, 3.95, 3.9, 3.95)
    ax1.text(0.4, 4.05, "D", ha="right", fontsize=8.5)
    ax1.text(0.4, 3.75, "CK", ha="right", fontsize=8.5)
    ax1.text(4.0, 3.95, "Q", fontsize=8.5)
    ax1.text(3, 3.0, "普通触发器：只有一个数据入口 D", ha="center", fontsize=8, color="#555555")
    _box(ax1, 1.5, 1.0, 2.0, 1.5, "SDFF\n内部 2 选 1 MUX", fc="#E8F5EE", ec=GREEN, fs=8.5)
    for y, lab in ((2.2, "D"), (1.85, "SI"), (1.5, "SE"), (1.15, "CK")):
        _arr(ax1, 0.5, y, 1.5, y)
        ax1.text(0.4, y, lab, ha="right", fontsize=8)
    _arr(ax1, 3.5, 1.75, 4.2, 1.75)
    ax1.text(4.3, 1.75, "Q", fontsize=8.5)
    ax1.text(3, 0.35, "SE=1 走 SI（扫描移位），SE=0 走 D（正常功能）", ha="center", fontsize=7.8, color="#555555")

    ax2.set_xlim(0, 9.2)
    ax2.set_ylim(0, 4.8)
    ax2.axis("off")
    ax2.set_title("扫描链：4 个 SDFF 首尾串起来", fontsize=9.5)
    xs = [0.7, 2.6, 4.5, 6.4]
    for i, x in enumerate(xs):
        _box(ax2, x, 1.7, 1.5, 1.1, "SDFF %d" % i, fc="#E8F5EE", ec=GREEN, fs=8.5)
        if i < 3:
            _arr(ax2, x + 1.5, 2.25, xs[i + 1], 2.25, color=GREEN, lw=1.6)
    _arr(ax2, 0.15, 2.25, 0.7, 2.25, color=GREEN, lw=1.6)
    ax2.text(0.1, 2.55, "scan_in", ha="left", fontsize=8, color=GREEN)
    _arr(ax2, 7.9, 2.25, 8.6, 2.25, color=GREEN, lw=1.6)
    ax2.text(8.65, 2.25, "scan_out", ha="left", fontsize=8, color=GREEN)
    ax2.plot([0.75, 7.25], [3.25, 3.25], color=PRIMARY, lw=1.2)
    for x in xs:
        ax2.plot([x + 0.75, x + 0.75], [3.25, 2.8], color=PRIMARY, lw=1.0)
    ax2.text(0.1, 3.4, "clk", ha="left", fontsize=8, color=PRIMARY)
    ax2.plot([0.75, 7.25], [1.15, 1.15], color=ORANGE, lw=1.2)
    for x in xs:
        ax2.plot([x + 0.75, x + 0.75], [1.15, 1.7], color=ORANGE, lw=1.0)
    ax2.text(0.1, 0.9, "SE（4 个单元共用）", ha="left", fontsize=8, color=ORANGE)
    ax2.text(4.5, 0.25, "测试时 SE=1，数据从 scan_in 逐级移入移出；正常时 SE=0，走 D 端", ha="center",
             fontsize=7.8, color="#555555")
    return save(fig, "4.10", "synth-scan-replace", output_dir)


def _dft_flow(output_dir: Path | None) -> Path:
    """10.2 DFT 综合流程：配置、编译、协议、检查、插链、复查。"""
    nodes = flow_nodes([
        ("cfg", "配置扫描链\nset_scan_configuration\n-chain_count 4\n-style multiplexed_flip_flop", "start"),
        ("comp", "编译并替换触发器\ncompile_ultra -scan"),
        ("proto", "定义测试协议\ncreate_test_protocol"),
        ("drc1", "扫描规则检查\ndft_drc"),
        ("prev", "预览扫描链\npreview_scan"),
        ("ins", "连接扫描链\ninsert_dft"),
        ("drc2", "再次规则检查\ndft_drc", "end"),
    ])
    edges = [
        ("cfg", "comp"), ("comp", "proto"), ("proto", "drc1"),
        ("drc1", "prev"), ("prev", "ins"), ("ins", "drc2"),
    ]
    src = dot_graph(nodes, edges, rankdir="TB", graph_attrs={"nodesep": "0.3", "ranksep": "0.28"})
    return save_dot(src, "4.10", "synth-dft-flow", output_dir)


def _clock_gating(output_dir: Path | None) -> Path:
    """6.3 功耗优化：插入 ICG 与门控前后的时钟波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.3, width_ratios=[1.0, 1.15])
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.set_title("插入时钟门控单元 ICG", fontsize=9.5)
    _box(ax1, 1.5, 2.4, 1.6, 1.4, "ICG\n锁存 + AND", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax1, 3.8, 2.4, 1.9, 1.4, "寄存器组\n4 个 FF", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(ax1, 0.2, 3.7, 1.5, 3.5)
    ax1.text(0.25, 3.95, "clk", fontsize=8.5, color=PRIMARY)
    _arr(ax1, 0.2, 2.6, 1.5, 2.9)
    ax1.text(0.25, 2.3, "EN", fontsize=8.5, color=GREEN)
    _arr(ax1, 3.1, 3.1, 3.8, 3.1)
    ax1.text(3.45, 3.35, "GCLK", ha="center", fontsize=8.5, color=PRIMARY)
    _arr(ax1, 4.75, 1.5, 4.75, 2.4)
    ax1.text(4.9, 1.7, "D", fontsize=8.5)
    ax1.text(3, 0.85, "EN=0 时 GCLK 保持低，整组寄存器不翻转，\n省掉不必要的时钟功耗", ha="center", fontsize=8.2, color="#555555")

    t = np.linspace(0, 12, 2401)
    clk = ((t % 2) < 1).astype(float)
    en = ((t >= 2.5) & (t <= 6.5)).astype(float)
    latched = ((t >= 3) & (t < 7)).astype(float)
    gclk = clk * latched
    ax2.plot(t, 2.55 + 0.55 * clk, color=PRIMARY, lw=1.5)
    ax2.plot(t, 1.55 + 0.55 * en, color=GREEN, lw=1.5)
    ax2.plot(t, 0.55 + 0.55 * gclk, color=ORANGE, lw=1.8)
    ax2.text(-0.3, 2.82, "CLK", ha="right", fontsize=8.5)
    ax2.text(-0.3, 1.82, "EN", ha="right", fontsize=8.5)
    ax2.text(-0.3, 0.82, "GCLK", ha="right", fontsize=8.5)
    ax2.annotate("放行：EN=1", xy=(4.5, 1.1), xytext=(3.6, 0.15), fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("关掉：EN=0", xy=(8.5, 0.62), xytext=(8.9, 0.15), fontsize=8, color=GREY,
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.set_xlim(-0.3, 12)
    ax2.set_ylim(-0.1, 3.35)
    ax2.set_yticks([])
    ax2.set_xlabel("时间 (ns)")
    ax2.grid(True, axis="x", ls="--", alpha=0.5)
    ax2.set_title("门控后：EN 无效时 GCLK 不再翻转", fontsize=9.5)
    return save(fig, "4.10", "synth-clock-gating", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(SYNTH_DOT, "4.10", "synth-stages", output_dir),
        _gtech(output_dir),
        _bool_opt(output_dir),
        _adder_netlist(output_dir),
        _clk_def(output_dir),
        _input_delay(output_dir),
        _output_delay(output_dir),
        _area_limit(output_dir),
        _power_limit(output_dir),
        _setup_timeline(output_dir),
        _hold_timeline(output_dir),
        _slack_bar(output_dir),
        _adder_walk(output_dir),
        _opt_timing(output_dir),
        _opt_area(output_dir),
        _qor_wns(output_dir),
        _reports(output_dir),
        _dc_flow(output_dir),
        _liberty(output_dir),
        _node_wire(output_dir),
        _scan_replace(output_dir),
        _dft_flow(output_dir),
        _clock_gating(output_dir),
    ]
