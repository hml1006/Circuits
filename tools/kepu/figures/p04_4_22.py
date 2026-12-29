"""4.22 UVM VIP、回归与低功耗：VIP 拓扑与回归/电源状态流程。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.22"]

VIP_DOT = r"""
digraph vip {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  test [label="uvm_test\n用例 / sequence", fillcolor="#FFF4E0", color="#D55E00"];
  env  [label="uvm_env\n集成 VIP 与自建组件"];

  subgraph cluster_mst {
    label="AXI Master VIP（买来的）";
    fontsize=10; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    md [label="driver"];
    mm [label="monitor"];
    ms [label="sequencer"];
  }
  subgraph cluster_slv {
    label="AXI Slave VIP（买来的）";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    sd [label="driver"];
    sm [label="monitor"];
    ss [label="sequencer"];
  }

  chk [label="protocol checker\n协议规则", fillcolor="#F5E6F0", color="#CC79A7"];
  scb [label="自建 scoreboard\n参考模型 + 比对", fillcolor="#E8F5EE", color="#009E73"];
  cov [label="自建 coverage\n功能覆盖点", fillcolor="#F5E6F0", color="#CC79A7"];
  dut [label="DUT", style="rounded,filled,dashed", fillcolor="#F2F2F2", color="#777777"];

  test -> env [style=dashed];
  test -> ms [style=dashed, label="start"];
  md -> dut [label="驱动"];
  sd -> dut [label="响应"];
  dut -> sm [label="采样"];
  sm -> scb [label="analysis_port"];
  sm -> cov [label="广播", style=dashed];
  mm -> chk [label="analysis_port", style=dashed];
}
"""


def _flow(output_dir: Path | None) -> Path:
    """上：回归漏斗；下：低功耗状态与检查动作。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax_r, ax_p) = plt.subplots(
        2, 1, figsize=(10.4, 5.6), gridspec_kw={"height_ratios": [1.0, 1.1], "hspace": 0.35}
    )

    ax_r.set_xlim(0, 10.4)
    ax_r.set_ylim(0, 2.1)
    ax_r.axis("off")
    ax_r.text(0.1, 1.95, "回归：每层只回答一个问题——这次改动有没有弄坏已通过的功能",
              fontsize=10.5, fontweight="bold", color="#333333", va="top")

    stages = [
        (0.15, "提交前\n冒烟 10~50 例\n<30 分钟", "#EAF2F8", PRIMARY),
        (2.65, "每日\n完整回归 1000+\n数小时", "#FFF4E0", SECONDARY),
        (5.15, "覆盖率导向\n补空洞 500+\n4~12 小时", "#F5E6F0", "#CC79A7"),
        (7.65, "签核\n全绿 + 目标覆盖\n冻结 RTL", "#E8F5EE", ACCENT),
    ]
    for x, text, fc, ec in stages:
        ax_r.add_patch(
            FancyBboxPatch(
                (x, 0.55), 2.35, 0.95,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        ax_r.text(x + 1.175, 1.025, text, ha="center", va="center", fontsize=8.6)
    for i in range(3):
        ax_r.add_patch(
            FancyArrowPatch(
                (stages[i][0] + 2.37, 1.025), (stages[i + 1][0] - 0.03, 1.025),
                arrowstyle="-|>", mutation_scale=11, color="#333333", linewidth=1.3,
            )
        )
    ax_r.text(5.2, 0.22, "失败用例必须带 seed 复现；修完先重跑冒烟，再全量回归",
              ha="center", va="center", fontsize=8.4, color=OKABE_ITO["grey"])

    ax_p.set_xlim(0, 10.4)
    ax_p.set_ylim(0, 2.5)
    ax_p.axis("off")
    ax_p.text(0.1, 2.42, "低功耗：掉电前后，隔离与保持必须各就各位",
              fontsize=10.5, fontweight="bold", color="#333333", va="top")

    states = [
        (0.2, "ACTIVE\n全电源", "#E8F5EE", ACCENT),
        (2.15, "保存状态\n写 retention 寄存器", "#FFF4E0", SECONDARY),
        (4.1, "开隔离\nisolation = 1", "#FFF4E0", SECONDARY),
        (6.05, "SLEEP\n主电源关", "#F5E6F0", "#CC79A7"),
        (8.0, "WAKE\n恢复电源 + 释放隔离", "#E8F5EE", ACCENT),
    ]
    for x, text, fc, ec in states:
        ax_p.add_patch(
            FancyBboxPatch(
                (x, 1.05), 1.75, 0.85,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, linewidth=1.3,
            )
        )
        ax_p.text(x + 0.875, 1.475, text, ha="center", va="center", fontsize=8.2)
    for i in range(len(states) - 1):
        ax_p.add_patch(
            FancyArrowPatch(
                (states[i][0] + 1.77, 1.475), (states[i + 1][0] - 0.03, 1.475),
                arrowstyle="-|>", mutation_scale=10, color="#333333", linewidth=1.2,
            )
        )
    ax_p.annotate(
        "检查点：隔离输出为确定值（0/1），保持寄存器读回原值",
        xy=(6.9, 1.02), xytext=(5.2, 0.42),
        fontsize=8.6, color=SECONDARY, ha="center",
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
    )
    ax_p.text(8.85, 0.28, "未开隔离就掉电 → 后级收到 X/漏电",
              ha="center", va="center", fontsize=8.4, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.22", "regression-lowpower", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.22）：VIP 结构、种子矩阵、结果流程、UPF 电源域、
# 隔离单元、保持寄存器与低功耗上下电顺序
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath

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
    plt_rect,
    save,
    timing,
)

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


def _rbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, lw=1.2, color="#111111", ls="-"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fc, edgecolor=ec, lw=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=color, linespacing=1.35)
    return (x + w / 2, y + h / 2)


def _wire(ax, pts, color=WIRE, lw=1.3):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, solid_capstyle="round")


def _dot(ax, x, y, color=WIRE, size=4):
    ax.plot([x], [y], "o", color=color, ms=size)


def _arrow(ax, p0, p1, color=WIRE, lw=1.3, ls="-", style="-|>", scale=10):
    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=scale, color=color, lw=lw,
                        linestyle=ls, shrinkA=0, shrinkB=0)
    )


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
    if kind in ("nand", "nor"):
        ax.add_patch(Circle((x + w + 0.09, y), 0.09, facecolor="white", edgecolor=color, lw=lw))
        return x + w + 0.18
    return x + w


def _vip_structure(output_dir: Path | None) -> Path:
    """1.1 VIP 结构：两套 agent 与检查/覆盖/RAL/现成序列装进同一个包。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=6.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.add_patch(
        FancyBboxPatch(
            (0.2, 0.35), 11.6, 8.35, boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="#F7FAFC", edgecolor="#333333", lw=1.5,
        )
    )
    ax.text(6.0, 8.42, "VIP 包（买来即可复用的协议验证组件）", ha="center", va="center",
            fontsize=11, fontweight="bold", color="#333333")

    for y0, title, ec, fc in (
        (6.55, "Master Agent（主动发起总线事务）", PRIMARY, "#EAF2F8"),
        (4.75, "Slave Agent（响应总线事务）", ACCENT, "#E8F5EE"),
    ):
        ax.add_patch(
            FancyBboxPatch(
                (0.6, y0), 10.8, 1.5, boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=fc, edgecolor=ec, lw=1.3,
            )
        )
        ax.text(0.85, y0 + 1.24, title, ha="left", va="center", fontsize=9.5, color=ec, fontweight="bold")
        for txt, x0 in (
            ("Driver\n按协议驱动引脚", 1.0),
            ("Monitor\n只看不驱动，采成事务", 4.2),
            ("Sequencer\n排队并仲裁要发的事务", 7.4),
        ):
            _rbox(ax, x0, y0 + 0.16, 2.85, 0.86, txt, fc="white", ec=ec, fs=8.0)

    _rbox(ax, 0.6, 3.5, 5.2, 0.9, "Protocol Checker（协议检查器）\n只看不驱动：检查握手与合法性",
          fc="#F5E6F0", ec=PURPLE, fs=8.4)
    _rbox(ax, 6.2, 3.5, 5.2, 0.9, "Coverage Model（功能覆盖模型）\n记录哪些场景已命中、哪些还是空洞",
          fc="#F5E6F0", ec=PURPLE, fs=8.4)
    _rbox(ax, 0.6, 2.35, 5.2, 0.9, "RAL Model（寄存器抽象模型）\n把寄存器读写变成总线事务",
          fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _rbox(ax, 6.2, 2.35, 5.2, 0.9, "Register Sequences（寄存器序列）\n现成的寄存器读写流程",
          fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _rbox(ax, 0.6, 1.05, 10.8, 1.0,
          "Standard Sequences（现成序列）\nreset / sanity / random / stress 等，直接 start 就能跑",
          fc="#FFF4E0", ec=SECONDARY, fs=8.8)
    ax.text(6.0, 0.62, "集成时只做两件事：给配置（位宽、时序、复位约定） + 把 monitor 的 analysis_port 接出来",
            ha="center", va="center", fontsize=8.6, color="#333333")
    ax.set_title("VIP 里装了什么：两套 agent + 检查器/覆盖模型/RAL/现成序列", fontsize=11)
    return save(fig, "4.22", "vip-structure", output_dir)


def _seed_matrix(output_dir: Path | None) -> Path:
    """2.2 种子管理：12 条用例 × 5 个种子，只有 power_smoke 的 seed 4 失败。"""
    plt = setup_matplotlib()
    tests = ["reset", "sanity", "reg_access", "axi_burst", "axi_outstanding", "irq",
             "dma", "power_smoke", "sleep_wake", "retention", "iso_check", "stress"]
    seeds = ["seed 1", "seed 2", "seed 3", "seed 4", "seed 5"]
    fail_r, fail_c = 7, 3
    grid = [[1] * 5 for _ in tests]
    texts, colors = [], []
    for r in range(len(tests)):
        row_t, row_c = [], []
        for c in range(len(seeds)):
            if r == fail_r and c == fail_c:
                row_t.append("FAIL")
                row_c.append("#F4C7C3")
            else:
                row_t.append("PASS")
                row_c.append("#DFF2E4")
        texts.append(row_t)
        colors.extend(row_c)

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.4), gridspec_kw={"width_ratios": [1.3, 1.0]})
    heatmap(ax, grid, rows=tests, cols=seeds, cell_colors=colors, texts=texts, fontsize=8.2)
    ax.tick_params(labelsize=8.8)
    ax.add_patch(Rectangle((fail_c - 0.5, fail_r - 0.5), 1, 1, fill=False, edgecolor=SECONDARY, lw=2.2))
    ax.set_title("12 条冒烟用例 $\\times$ 5 个种子 = 60 次仿真：59 PASS、1 FAIL", fontsize=10.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.add_patch(
        FancyBboxPatch(
            (0.4, 3.3), 9.2, 6.2, boxstyle="round,pad=0.05,rounding_size=0.2",
            facecolor="#FFF7F0", edgecolor=SECONDARY, lw=1.4,
        )
    )
    ax2.add_patch(Rectangle((0.8, 8.55), 0.55, 0.55, facecolor="#F4C7C3", edgecolor=SECONDARY, lw=1.6))
    ax2.text(1.55, 8.82, "红框 = 唯一失败：power_smoke $\\times$ seed 4", ha="left", va="center",
             fontsize=9.2, color=SECONDARY, fontweight="bold")
    lines = [
        "读回值：0x0000_0000（应为 0xDEAD_BEEF）",
        "同用例其它 4 个种子都 PASS",
        "$\\to$ 不是功能全错，是某个时序窗口被随机命中",
        "复现：锁定同一 seed + 同一 RTL/testbench 版本",
        "$\\to$ 读回值从 0xDEAD_BEEF 变成 0x0000_0000",
        "$\\to$ 日志显示 PWR_SWITCH_CTRL 先写 0，",
        "     ISOLATION_CTRL 仍为 0",
    ]
    for i, line in enumerate(lines):
        ax2.text(0.75, 8.0 - i * 0.66, line, ha="left", va="center", fontsize=8.0, color="#333333")
    ax2.text(5.0, 2.2, "回归的价值在可复现：失败必须带 seed 和版本号", ha="center", fontsize=9.0, color="#333333")
    return save(fig, "4.22", "seed-matrix", output_dir)


def _result_flow(output_dir: Path | None) -> Path:
    """2.3 测试结果分析：仿真完成 -> 日志解析 -> PASS/FAIL/ERROR 三条去向。"""
    nodes = flow_nodes([
        ("sim", "仿真完成\n每个目录一份 sim.log", "start"),
        ("parse", "日志解析\n逐份 grep 关键行", "box"),
        ("cls", "结果分类", "decision"),
        ("pass", "PASS（通过）\n含 TEST PASSED\n计入通过数，继续跑下一条", "end"),
        ("fail", "FAIL（功能失败）\n含 UVM_ERROR / UVM_FATAL\n进 Bug 系统，记录 seed + 版本复现", "box"),
        ("err", "ERROR（环境问题）\n两行都没出现：脚本/编译/超时\n查环境与脚本，单独计数\n不算 FAIL", "io"),
    ])
    edges = [
        ("sim", "parse"),
        ("parse", "cls"),
        ("cls", "pass", "有 TEST PASSED"),
        ("cls", "fail", "否则有 UVM_ERROR / UVM_FATAL"),
        ("cls", "err", "两样都没有"),
        ("err", "sim", "修好后重跑", {"style": "dashed"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "nodesep": "0.3", "ranksep": "0.55",
            "label": "判定规则：先看有没有 TEST PASSED；没有再看 UVM_ERROR/UVM_FATAL；两样都没有才归 ERROR（环境问题，不算 FAIL）",
            "labelloc": "b", "fontsize": "11",
        },
    )
    return save_dot(src, "4.22", "test-result-flow", output_dir)


def _upf_power_domain(output_dir: Path | None) -> Path:
    """3.1 UPF：PD_CORE 可关断、PD_ALWAYS 常开，SW_CORE 把 VDD 切成 VDD_SW。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.2), gridspec_kw={"width_ratios": [1.5, 1.0]})

    ax.set_xlim(0, 8.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("电源域剖面：谁能断电、谁常开、开关在哪", fontsize=10.5)

    # VDD 与 SW_CORE
    ax.plot([0.3, 3.05], [5.75, 5.75], color="#333333", lw=2.0)
    ax.text(0.32, 5.92, "[3] VDD（supply set）", fontsize=8.4, color="#333333")
    _rbox(ax, 2.2, 5.0, 1.7, 0.75, "[6] SW_CORE\n电源开关", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _arrow(ax, (0.35, 5.35), (2.16, 5.35), color=SECONDARY, lw=1.4)
    ax.text(0.35, 5.13, "pwr_ctrl（来自常开域）", fontsize=8.0, color=SECONDARY)
    _arrow(ax, (3.05, 5.0), (3.05, 4.57), color="#333333", lw=1.5)
    ax.plot([0.9, 4.2], [4.55, 4.55], color=ORANGE, lw=2.0)
    ax.text(0.92, 4.75, "[4] VDD_SW（PD_CORE 供电网）", fontsize=8.0, color="#333333")

    # PD_CORE
    ax.add_patch(
        FancyBboxPatch(
            (0.4, 1.1), 3.9, 2.5, boxstyle="round,pad=0.03,rounding_size=0.1",
            facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.5,
        )
    )
    ax.text(0.55, 3.36, "[1] PD_CORE（可关断域）", ha="left", va="center", fontsize=8.8,
            color=SECONDARY, fontweight="bold")
    _rbox(ax, 0.6, 2.0, 1.5, 0.65, "core_logic", fc="white", ec=SECONDARY, fs=8.4)
    _rbox(ax, 2.35, 2.0, 1.75, 0.65, "retention_reg\n保持寄存器", fc="white", ec=SECONDARY, fs=7.8)
    _arrow(ax, (2.0, 4.55), (2.0, 3.63), color=ORANGE, lw=1.4)
    _wire(ax, [(2.0, 3.6), (1.35, 3.6), (1.35, 2.67)], color=ORANGE)
    _arrow(ax, (1.35, 2.75), (1.35, 2.65), color=ORANGE, lw=1.2)
    _wire(ax, [(2.0, 3.6), (3.22, 3.6), (3.22, 2.67)], color=ORANGE)
    _arrow(ax, (3.22, 2.75), (3.22, 2.65), color=ORANGE, lw=1.2)

    # PD_ALWAYS
    ax.add_patch(
        FancyBboxPatch(
            (5.4, 1.1), 2.5, 2.5, boxstyle="round,pad=0.03,rounding_size=0.1",
            facecolor="#E8F5EE", edgecolor=ACCENT, lw=1.5,
        )
    )
    ax.text(5.52, 3.36, "[2] PD_ALWAYS（常开域）", ha="left", va="center", fontsize=8.8,
            color=ACCENT, fontweight="bold")
    _rbox(ax, 5.6, 2.0, 2.1, 0.65, "always_on_inst\n常开逻辑", fc="white", ec=ACCENT, fs=8.0)
    _rbox(ax, 5.6, 1.25, 2.1, 0.55, "pwr_ctrl / ISO_EN", fc="white", ec=ACCENT, fs=7.8)
    ax.plot([5.4, 7.9], [4.55, 4.55], color=ACCENT, lw=2.0)
    ax.text(5.45, 4.3, "[5] VDD_ALWAYS（常开供电）", ha="left", va="center", fontsize=8.0, color="#333333")
    _arrow(ax, (7.6, 4.55), (7.6, 3.63), color=ACCENT, lw=1.4)
    _wire(ax, [(7.6, 3.6), (7.6, 3.0), (6.65, 3.0), (6.65, 2.67)], color=ACCENT)
    _arrow(ax, (6.65, 2.75), (6.65, 2.65), color=ACCENT, lw=1.2)
    _wire(ax, [(7.6, 3.0), (7.6, 1.52)], color=ACCENT)
    _arrow(ax, (7.6, 1.52), (7.72, 1.52), color=ACCENT, lw=1.2)

    # 跨域隔离单元
    _rbox(ax, 4.42, 2.0, 0.86, 0.65, "ISO\n隔离", fc="white", ec=PURPLE, fs=7.6)
    _arrow(ax, (4.1, 2.32), (4.4, 2.32), color=PURPLE, lw=1.3)
    _arrow(ax, (5.28, 2.32), (5.58, 2.32), color=PURPLE, lw=1.3)
    ax.text(4.85, 1.78, "跨域", ha="center", fontsize=7.2, color=PURPLE)

    # 右侧 UPF 语句卡
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.add_patch(
        FancyBboxPatch(
            (0.2, 0.5), 9.6, 9.0, boxstyle="round,pad=0.05,rounding_size=0.2",
            facecolor="#F7FAFC", edgecolor="#333333", lw=1.3,
        )
    )
    ax2.text(5.0, 9.05, "对应的 UPF 语句（IEEE 1801）", ha="center", fontsize=10, fontweight="bold")
    code = [
        "[1] create_power_domain PD_CORE -include_scope",
        "[2] create_power_domain PD_ALWAYS \\",
        "        -elements {always_on_inst}",
        "[3] create_supply_set VDD_CORE -function power",
        "    create_supply_set VSS -function ground",
        "[4] create_supply_net VDD_CORE -domain PD_CORE",
        "[5] create_supply_net VDD_ALWAYS -domain PD_ALWAYS",
        "[6] create_power_switch SW_CORE \\",
        "        -domain PD_CORE \\",
        "        -input_supply_set {vin VDD_CORE} \\",
        "        -output_supply_set {vout VDD_SW} \\",
        "        -control_supply_set {ctrl pwr_ctrl}",
    ]
    for i, line in enumerate(code):
        ax2.text(0.5, 8.35 - i * 0.62, line, ha="left", va="center", fontsize=8.2,
                 family="DejaVu Sans Mono", color="#222222")
    ax2.text(5.0, 0.85, "改功耗意图只改这几行，RTL 不动", ha="center", fontsize=8.6, color="#333333")
    return save(fig, "4.22", "upf-power-domain", output_dir)


def _isolation_cell(output_dir: Path | None) -> Path:
    """3.3 隔离策略：钳位 0（与门）、钳位 1（或门）、保持最后值（锁存器）。"""
    fig, axes = panel_grid(3, width=4.0, height=4.0)
    for ax in axes:
        ax.set_xlim(0, 6.2)
        ax.set_ylim(0, 4.8)
        ax.axis("off")
        ax.axvline(3.25, ymin=0.12, ymax=0.86, color=GREY, ls="--", lw=1.2)
        ax.text(1.55, 0.3, "PD_CORE（可关断）", ha="center", fontsize=8, color=SECONDARY)
        ax.text(4.75, 0.3, "PD_ALWAYS（常开）", ha="center", fontsize=8, color=ACCENT)

    # (a) 钳位 0
    ax = axes[0]
    ax.set_title("钳位 0：与门 + 低有效使能", fontsize=10)
    _arrow(ax, (0.25, 2.75), (2.55, 2.75), color=PRIMARY, lw=1.4)
    ax.text(0.25, 2.95, "data", fontsize=9, color=PRIMARY)
    _arrow(ax, (0.25, 1.1), (1.25, 1.1), color=SECONDARY, lw=1.4)
    ax.text(0.25, 1.3, "ISO_EN", fontsize=9, color=SECONDARY)
    inv_out = _gate(ax, "not", 1.25, 1.1, w=0.5, h=0.4, color=SECONDARY)
    _wire(ax, [(inv_out, 1.1), (2.1, 1.1), (2.1, 2.25), (2.55, 2.25)], color=SECONDARY)
    gate_out = _gate(ax, "and", 2.55, 2.5, w=1.1, h=0.9, color=PRIMARY)
    ax.add_patch(plt_rect(2.38, 1.75, 1.45, 1.25, fill=False, edgecolor=ORANGE, ls="--", lw=1.2))
    ax.text(2.78, 3.25, "隔离单元", ha="center", fontsize=8, color=ORANGE)
    _arrow(ax, (gate_out, 2.5), (5.25, 2.5), color=PRIMARY, lw=1.4)
    ax.text(4.5, 2.15, "隔离时 out = 0", ha="center", fontsize=8.2, color=PRIMARY)
    ax.text(3.1, 0.75, "ISO_EN=1（隔离生效）时输出恒 0", ha="center", fontsize=8.2, color="#333333")

    # (b) 钳位 1
    ax = axes[1]
    ax.set_title("钳位 1：或门 + 高有效使能", fontsize=10)
    _arrow(ax, (0.25, 2.75), (2.55, 2.75), color=PRIMARY, lw=1.4)
    ax.text(0.25, 2.95, "data", fontsize=9, color=PRIMARY)
    _arrow(ax, (0.25, 2.25), (2.55, 2.25), color=SECONDARY, lw=1.4)
    ax.text(0.25, 2.42, "ISO_EN", fontsize=9, color=SECONDARY)
    gate_out = _gate(ax, "or", 2.55, 2.5, w=1.1, h=0.9, color=PRIMARY)
    ax.add_patch(plt_rect(2.38, 1.75, 1.45, 1.25, fill=False, edgecolor=ORANGE, ls="--", lw=1.2))
    ax.text(2.78, 3.25, "隔离单元", ha="center", fontsize=8, color=ORANGE)
    _arrow(ax, (gate_out, 2.5), (5.25, 2.5), color=PRIMARY, lw=1.4)
    ax.text(4.5, 2.15, "隔离时 out = 1", ha="center", fontsize=8.2, color=PRIMARY)
    ax.text(3.1, 0.75, "ISO_EN=1（隔离生效）时输出恒 1", ha="center", fontsize=8.2, color="#333333")

    # (c) 保持最后值
    ax = axes[2]
    ax.set_title("保持最后值：锁存器锁住", fontsize=10)
    _arrow(ax, (0.25, 2.75), (2.35, 2.75), color=PRIMARY, lw=1.4)
    ax.text(0.25, 2.95, "data", fontsize=9, color=PRIMARY)
    _arrow(ax, (0.25, 1.1), (1.2, 1.1), color=SECONDARY, lw=1.4)
    ax.text(0.25, 1.3, "ISO_EN", fontsize=9, color=SECONDARY)
    inv_out = _gate(ax, "not", 1.2, 1.1, w=0.5, h=0.4, color=SECONDARY)
    _wire(ax, [(inv_out, 1.1), (2.05, 1.1), (2.05, 1.7), (2.9, 1.7)], color=SECONDARY)
    ax.text(2.72, 1.48, "EN", fontsize=8, color=SECONDARY)
    _rbox(ax, 2.35, 1.75, 1.6, 1.1, "LATCH\n透明锁存", fc="white", ec=PRIMARY, fs=8.4)
    ax.add_patch(plt_rect(2.25, 1.6, 1.8, 1.4, fill=False, edgecolor=ORANGE, ls="--", lw=1.2))
    ax.text(2.75, 3.25, "隔离单元", ha="center", fontsize=8, color=ORANGE)
    _arrow(ax, (3.95, 2.35), (5.25, 2.35), color=PRIMARY, lw=1.4)
    ax.text(4.55, 2.0, "保持最后值", ha="center", fontsize=8.2, color=PRIMARY)
    ax.text(3.1, 0.75, "ISO_EN=1 时 EN=0，锁住关断前的值", ha="center", fontsize=8.2, color="#333333")

    fig.text(0.5, 0.015, "时序要求：ISO_EN 必须在 VDD_CORE 掉电之前已经有效（隔离先于掉电），"
             "否则掉电瞬间数据变 X，后级收到不确定值",
             ha="center", fontsize=9.2, color=SECONDARY)
    return save(fig, "4.22", "isolation-cell", output_dir)


def _retention_register(output_dir: Path | None) -> Path:
    """3.4 保持寄存器：主寄存器在可关断域，影子锁存在常开域，SAVE / RESTORE 两条路径。"""
    fig, (ax,) = panel_grid(1, width=11.4, height=5.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.set_title("保持寄存器：主寄存器可掉电，影子锁存在常开域保住数据", fontsize=11)

    ax.add_patch(
        FancyBboxPatch(
            (0.4, 0.75), 4.4, 3.8, boxstyle="round,pad=0.03,rounding_size=0.1",
            facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.5,
        )
    )
    ax.text(0.65, 4.3, "PD_CORE（VDD_SW，可关断）", ha="left", va="center", fontsize=9.2,
            color=SECONDARY, fontweight="bold")
    _rbox(ax, 0.9, 2.65, 2.3, 0.95, "主寄存器 FF\n写入 0xDEAD_BEEF", fc="white", ec=PRIMARY, fs=8.4)
    _rbox(ax, 0.9, 1.15, 2.3, 0.85, "恢复 MUX\n正常走 D / 恢复走影子", fc="white", ec=PRIMARY, fs=8.2)
    _arrow(ax, (2.05, 2.0), (2.05, 2.63), color=PRIMARY, lw=1.4)
    ax.text(2.15, 2.3, "D", fontsize=9, color=PRIMARY)

    ax.add_patch(
        FancyBboxPatch(
            (7.2, 0.75), 4.4, 3.8, boxstyle="round,pad=0.03,rounding_size=0.1",
            facecolor="#E8F5EE", edgecolor=ACCENT, lw=1.5,
        )
    )
    ax.text(7.45, 4.3, "PD_ALWAYS（VDD_ALWAYS，常开）", ha="left", va="center", fontsize=9.2,
            color=ACCENT, fontweight="bold")
    _rbox(ax, 7.6, 2.65, 3.6, 0.95, "影子锁存器（retention latch）\n常供电，存 0xDEAD_BEEF",
          fc="white", ec=ACCENT, fs=8.4)
    _rbox(ax, 7.6, 1.15, 3.6, 0.85, "RETENTION_CTRL\n1 = 保存（掉电前）  0 = 释放",
          fc="white", ec=ACCENT, fs=8.2)
    _arrow(ax, (9.4, 2.0), (9.4, 2.63), color=ACCENT, lw=1.3)
    ax.text(9.5, 2.3, "控制", fontsize=8.4, color=ACCENT)

    _arrow(ax, (3.2, 3.2), (7.6, 3.2), color=SECONDARY, lw=1.8)
    ax.text(6.0, 3.42, "SAVE：CTRL=1 抄进影子", ha="center", fontsize=8.2, color=SECONDARY)
    _wire(ax, [(7.6, 2.85), (7.1, 2.85), (7.1, 1.58), (3.3, 1.58)], color=ACCENT, lw=1.8)
    _arrow(ax, (3.3, 1.58), (3.2, 1.58), color=ACCENT, lw=1.8)
    ax.text(6.0, 1.82, "RESTORE：上电后经 MUX 取回", ha="center", fontsize=8.2, color=ACCENT)

    ax.text(6.0, 0.3, "保存点：写 RETENTION_CTRL=1（必须在关电源之前）    恢复点：PWR_CTRL 回到 active 后取回并读回校验 0xDEAD_BEEF",
            ha="center", va="center", fontsize=8.4, color="#333333")
    return save(fig, "4.22", "retention-register", output_dir)


def _lowpower_order(output_dir: Path | None) -> Path:
    """走一遍：错误顺序与正确顺序的上下电时序对比（seed 4 失败 -> 修复后 60/60）。"""
    fig, (ax_bad, ax_good) = panel_grid(2, ncols=1, width=10.6, height=3.3)

    bad_rows = [
        {"name": "ISOLATION_CTRL", "kind": "levels", "levels": [(0, 7.2, 0)], "color": SECONDARY},
        {"name": "PWR_SWITCH_CTRL", "kind": "levels", "levels": [(0, 1.0, 1), (1.0, 7.2, 0)], "color": SECONDARY},
        {"name": "VDD_SW 核心电源", "kind": "levels", "levels": [(0, 1.2, 1), (1.2, 4.8, 0), (4.8, 7.2, 1)],
         "color": PRIMARY},
        {"name": "保持寄存器输入", "kind": "levels", "levels": [(0, 1.2, 1), (1.2, 3.6, "x"), (3.6, 7.2, 0)],
         "color": ORANGE},
        {"name": "唤醒后读回", "kind": "levels", "levels": [(4.8, 7.2, 0)], "color": SECONDARY},
    ]
    timing(ax_bad, bad_rows, t_max=7.2, marks=[(1.2, "掉电先于开隔离：输入变 X", SECONDARY)],
           phases=[(0, 1.2, "写 0xDEAD_BEEF"), (1.2, 4.8, "关电源（隔离仍为 0）"), (4.8, 7.2, "上电读回")])
    ax_bad.text(0.6, -3.0, "0xDEAD_BEEF", ha="center", va="center", fontsize=8.4, color=ORANGE)
    ax_bad.text(2.4, -3.0, "X", ha="center", va="center", fontsize=9.5, color="#555555")
    ax_bad.text(5.2, -3.0, "0", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax_bad.text(6.0, -4.0, "0x0000_0000", ha="center", va="center", fontsize=8.6, color=SECONDARY)
    ax_bad.set_title("错误顺序（power_smoke 的 seed 4 失败）：关电源先于开隔离，读回 0x0000_0000",
                     fontsize=10, color=SECONDARY)

    good_rows = [
        {"name": "写保持寄存器", "kind": "levels", "levels": [(0, 0.8, 1), (0.8, 7.2, 0)], "color": ORANGE},
        {"name": "ISOLATION_CTRL", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 5.2, 1), (5.2, 7.2, 0)],
         "color": ACCENT},
        {"name": "VDD_SW 核心电源", "kind": "levels", "levels": [(0, 1.6, 1), (1.6, 4.6, 0), (4.6, 7.2, 1)],
         "color": PRIMARY},
        {"name": "保持寄存器输入", "kind": "levels", "levels": [(0, 7.2, 1)], "color": ORANGE},
        {"name": "唤醒后读回", "kind": "levels", "levels": [(4.8, 7.2, 1)], "color": ACCENT},
    ]
    timing(ax_good, good_rows, t_max=7.2,
           marks=[(1.6, "隔离已生效才掉电", ACCENT), (4.6, "上电", ACCENT), (5.2, "释放隔离", ACCENT)],
           phases=[(0, 1.0, "写保持"), (1.0, 1.6, "开隔离"), (1.6, 4.6, "关电源"),
                   (4.6, 5.2, "上电"), (5.2, 7.2, "释放隔离 + 恢复")])
    ax_good.text(3.6, -3.0, "0xDEAD_BEEF 一直保持", ha="center", va="center", fontsize=8.4, color=ORANGE)
    ax_good.text(6.0, -4.0, "0xDEAD_BEEF", ha="center", va="center", fontsize=8.8, color=ACCENT)
    ax_good.set_title("正确顺序（修复后 60/60 全绿）：写保持 -> 开隔离 -> 关电源 -> 上电 -> 释放隔离 -> 读回 0xDEAD_BEEF",
                      fontsize=10, color=ACCENT)
    return save(fig, "4.22", "lowpower-order-timing", output_dir)


def _power_domain_states(output_dir: Path | None) -> Path:
    """3.2 电源域验证：四个状态与五个场景各查什么（对应 power_domain_sequence 代码）。"""
    fig, (ax, ax2) = panel_grid(2, width=6.6, height=4.2, gridspec_kw={"width_ratios": [1.45, 1.0]})

    ax.set_xlim(0, 9.0)
    ax.set_ylim(0, 6.0)
    ax.axis("off")
    ax.set_title("四个状态与切换：进睡眠、保持模式、全关", fontsize=10.2)

    _rbox(ax, 3.4, 3.5, 2.2, 0.95, "PD_ACTIVE\n全电源开启", fc="#E8F5EE", ec=ACCENT, fs=8.6)
    _rbox(ax, 0.4, 3.5, 2.2, 0.95, "PD_SLEEP\n隔离开、主电源关", fc="#F5E6F0", ec=PURPLE, fs=8.2)
    _rbox(ax, 6.4, 3.5, 2.2, 0.95, "PD_RETENTION\n只保关键状态", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _rbox(ax, 3.4, 1.3, 2.2, 0.95, "PD_SHUTDOWN\n只留常开域", fc="#F2F2F2", ec=GREY, fs=8.2)

    _arrow(ax, (3.38, 4.15), (2.64, 4.15), color=PURPLE, lw=1.5)
    ax.text(3.01, 4.36, "进入睡眠", ha="center", fontsize=7.6, color=PURPLE)
    _arrow(ax, (2.62, 3.82), (3.38, 3.82), color=ACCENT, lw=1.5)
    ax.text(3.01, 3.56, "唤醒", ha="center", fontsize=7.6, color=ACCENT)
    _arrow(ax, (5.62, 4.15), (6.38, 4.15), color=ORANGE, lw=1.5)
    ax.text(6.0, 4.36, "PWR_CTRL=0x2", ha="center", fontsize=7.2, color=ORANGE)
    _arrow(ax, (6.38, 3.82), (5.62, 3.82), color=ACCENT, lw=1.5)
    ax.text(6.0, 3.56, "PWR_CTRL=0x1", ha="center", fontsize=7.2, color=ACCENT)
    _arrow(ax, (4.2, 3.48), (4.2, 2.28), color=GREY, lw=1.5)
    ax.text(4.05, 2.9, "关全部", ha="right", va="center", fontsize=7.6, color="#333333")
    _arrow(ax, (4.8, 2.28), (4.8, 3.48), color=ACCENT, lw=1.5)
    ax.text(4.95, 2.9, "重新上电", ha="left", va="center", fontsize=7.6, color=ACCENT)

    ax.text(1.5, 3.1, "check_pd_state(PD_SLEEP)\n关核心域后检查隔离输出 0/1", ha="center", va="top",
            fontsize=7.4, color="#333333")
    ax.text(7.5, 3.1, "test_retention_registers\n写 0xDEAD_BEEF，往返后读回校验", ha="center", va="top",
            fontsize=7.4, color="#333333")
    ax.text(4.5, 0.55, "状态枚举 pd_state_e 的四个取值：PD_ACTIVE / PD_SLEEP / PD_RETENTION / PD_SHUTDOWN",
            ha="center", fontsize=7.6, color="#555555")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("五个场景各查什么", fontsize=10.2)
    ax2.add_patch(
        FancyBboxPatch(
            (0.2, 0.5), 9.6, 9.0, boxstyle="round,pad=0.05,rounding_size=0.2",
            facecolor="#F7FAFC", edgecolor="#333333", lw=1.3,
        )
    )
    items = [
        ("enter_sleep_mode", "隔离=1 -> 保持=1 -> 开关=0\n最后 check_pd_state(PD_SLEEP)"),
        ("exit_sleep_mode", "先恢复电源，再释放隔离"),
        ("test_retention_registers", "保持模式往返后读回 0xDEAD_BEEF"),
        ("test_isolation_cells", "关核心域，检查钳位 0 / 1"),
        ("test_power_sequencing", "上下电顺序不违规"),
    ]
    y = 8.7
    for name, desc in items:
        ax2.text(0.55, y, name, ha="left", va="top", fontsize=8.0, color=PRIMARY, family="DejaVu Sans Mono")
        ax2.text(0.55, y - 0.62, desc, ha="left", va="top", fontsize=7.8, color="#333333")
        y -= 1.72
    return save(fig, "4.22", "power-domain-states", output_dir)


def _vip_protocol_check(output_dir: Path | None) -> Path:
    """1.2 标准协议 VIP：左侧协议族与关键特性（对应正文协议表），右侧合规性检查链路。"""
    fig, (ax,) = panel_grid(1, width=11.6, height=6.0)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.95)
    ax.axis("off")
    ax.set_title("标准协议 VIP：按协议族选包 + 合规性检查链路", fontsize=11.5)

    ax.text(0.2, 6.78, "协议家族：VIP 按协议打包，按总线选包", ha="left", va="top",
            fontsize=10, fontweight="bold", color="#333333")
    groups = [
        ("片上总线 AMBA（ARM）", PRIMARY, "#EAF2F8", [
            "AXI / AXI4：突发传输、乱序、多 ID（SoC 内部高速互联）",
            "AXI-Lite：简化版 AXI（寄存器访问）",
            "AXI-Stream：无地址、流控制（数据流传输）",
            "AHB：单一突发、简单仲裁（中低速总线）",
            "APB：简单读写（低速外设）",
        ]),
        ("高速串行（PCI-SIG / USB-IF / MIPI）", SECONDARY, "#FFF4E0", [
            "PCIe：TLP 包、多通道（高速串行互联）",
            "USB：设备枚举、端点（通用串行总线）",
            "MIPI D-PHY：高速差分、低功耗（显示 / 相机）",
        ]),
        ("低速外设（通用 / NXP）", ACCENT, "#E8F5EE", [
            "SPI：主从模式（低速串行外设）",
            "I2C：多主仲裁（两线制低速总线）",
        ]),
    ]
    y_top = 6.55
    for title, ec, fc, lines in groups:
        h = 0.45 + 0.32 * len(lines)
        ax.add_patch(
            FancyBboxPatch(
                (0.2, y_top - h), 6.15, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=fc, edgecolor=ec, lw=1.3,
            )
        )
        ax.text(0.42, y_top - 0.22, title, ha="left", va="center", fontsize=8.8, color=ec, fontweight="bold")
        for i, line in enumerate(lines):
            ax.text(0.45, y_top - 0.55 - i * 0.32, line, ha="left", va="center", fontsize=7.8, color="#222222")
        y_top -= h + 0.2

    ax.text(6.6, 6.78, "合规性检查：driver 发事务，checker 只看不驱动", ha="left", va="top",
            fontsize=10, fontweight="bold", color="#333333")
    steps = [
        ("sequence 测试序列\n决定发什么事务（random / stress）", "#FFF4E0", ORANGE),
        ("master agent driver\n按协议时序驱动总线握手", "#EAF2F8", PRIMARY),
        ("DUT 被测设计\n带 AXI / AHB / APB / SPI / I2C 接口", "#F2F2F2", GREY),
        ("monitor 采样\n把引脚重组成事务，经 analysis_port 广播", "#E8F5EE", ACCENT),
        ("protocol checker 协议检查器\n只看不驱动：逐拍检查协议规则", "#F5E6F0", PURPLE),
        ("判定：合规 PASS / 违规 FAIL\n同时记入 coverage 覆盖模型", "#E8F5EE", ACCENT),
    ]
    bx, bw, bh, gap = 6.6, 5.2, 0.62, 0.18
    y = 6.30 - bh
    ys = []
    for text, fc, ec in steps:
        _rbox(ax, bx, y, bw, bh, text, fc=fc, ec=ec, fs=8.0)
        ys.append(y)
        y -= bh + gap
    for i in range(len(ys) - 1):
        _arrow(ax, (bx + bw / 2, ys[i]), (bx + bw / 2, ys[i + 1] + bh), color="#333333", lw=1.3)

    ax.add_patch(
        FancyBboxPatch(
            (0.2, 0.25), 11.6, 1.0, boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#F7FAFC", edgecolor=GREY, lw=1.2, linestyle="--",
        )
    )
    ax.text(0.45, 0.95,
            "checker 按 VIP 关键特性逐项查：AXI 突发 / 乱序 / 多 ID、AHB 单一突发 / 仲裁、"
            "PCIe TLP 包 / 多通道、USB 设备枚举 / 端点、SPI 主从模式、I2C 多主仲裁",
            ha="left", va="center", fontsize=7.8, color="#333333")
    ax.text(0.45, 0.58,
            "同一协议两侧各一套 agent（master 发起、slave 响应）；protocol checker 只看不驱动，"
            "违规即报 UVM_ERROR，命中情况由 coverage 记录",
            ha="left", va="center", fontsize=7.8, color="#333333")
    return save(fig, "4.22", "vip-protocol-check", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(VIP_DOT, "4.22", "vip-topology", output_dir),
        _flow(output_dir),
        _vip_structure(output_dir),
        _seed_matrix(output_dir),
        _result_flow(output_dir),
        _upf_power_domain(output_dir),
        _isolation_cell(output_dir),
        _retention_register(output_dir),
        _lowpower_order(output_dir),
        _power_domain_states(output_dir),
        _vip_protocol_check(output_dir),
    ]
