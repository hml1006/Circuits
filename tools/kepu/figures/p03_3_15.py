"""3.15 现代 CPU 实现分析：前端—乱序引擎—后端通用骨架。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.15"]

DOT = r"""
digraph cpu_skeleton {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.28;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_front {
    label="前端（按序） 4~10 条/周期";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    bp   [label="分支预测\nTAGE + BTB/RAS", fillcolor="#FFF4E0", color="#D55E00"];
    ifch [label="取指 IF\nL1 I-cache"];
    uop  [label="μop Cache\n命中则绕过解码", fillcolor="#FFF9E8", color="#B8860B"];
    dec  [label="解码 / 预解码\n→ μop"];
    ren  [label="重命名\nRAT + 物理寄存器"];
    bp -> ifch -> dec -> ren;
    uop -> dec [style=dashed];
  }

  subgraph cluster_ooo {
    label="乱序引擎";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    iq  [label="发射队列\nIssue Queue", fillcolor="#FFF4E0", color="#D55E00"];
    sch [label="调度器\n选就绪 μop", fillcolor="#FFF4E0", color="#D55E00"];
    ex  [label="执行单元组\nALU / FP / LSU", fillcolor="#E8F5EE", color="#009E73"];
    iq -> sch -> ex;
  }

  subgraph cluster_back {
    label="后端（按序提交）";
    fontsize=11; fontcolor="#CC79A7"; style="rounded,dashed"; color="#CC79A7";
    wb  [label="写回\n物理寄存器 + CDB"];
    rob [label="ROB\n记录完成、排队提交"];
    cm  [label="提交 Commit\n架构状态生效"];
    wb -> rob -> cm;
  }

  dcache [label="L1 D-cache\n物理标签", fillcolor="#F2F2F2", color="#777777"];

  ren -> iq [label="按序"];
  ex -> wb;
  ex -> dcache [dir=both, style=dashed, label="访存"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.15）：四家微架构结构图、对比图与公式配图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save

C_FRONT = "#EAF2F8"
C_ISSUE = "#FFF4E0"
C_EXEC = "#E8F5EE"
C_ROB = "#F5E6F0"
C_GREY = "#F2F2F2"
C_INTEL = "#0072B2"
C_AMD = "#D55E00"
C_ARM = "#009E73"
C_APPLE = "#CC79A7"


def _box(ax, x, y, w, h, text, fc=C_FRONT, ec=C_INTEL, fs=9, lw=1.2, tc="#222222", weight="normal"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0,rounding_size=%.2f" % (min(w, h) * 0.12),
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            zorder=3, fontweight=weight, linespacing=1.35)


def _arrow(ax, p0, p1, text=None, color="#555555", lw=1.3, ls="-", fs=8.5, rad=0.0, off=(0, 0), style="-|>"):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=11, color=color, linewidth=lw,
            linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad, shrinkA=1.5, shrinkB=1.5, zorder=1,
        )
    )
    if text:
        ax.text(
            (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text,
            ha="center", va="center", fontsize=fs, color=color,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9), zorder=4,
        )


def _canvas(width, height, xmax=100, ymax=60, title=None):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10.5, color="#333333", pad=8)
    return fig, ax


def _ladder(rows, highlight=None, note=None, width=9.4):
    """四列演进阶梯：年份 / 代际 / 工艺 / 关键改进（rows 自上而下）。"""
    n = len(rows)
    step, h, top = 6.8, 5.2, 4 + 6.8 * n
    fig, ax = _canvas(width, 0.48 * n + 1.9, 100, top + 4.5)
    ax.text(5, top + 1.6, "年份", ha="center", fontsize=8.5, color="#555555")
    ax.text(22, top + 1.6, "代际 / 微架构", ha="center", fontsize=8.5, color="#555555")
    ax.text(41, top + 1.6, "工艺", ha="center", fontsize=8.5, color="#555555")
    ax.text(74, top + 1.6, "关键改进", ha="center", fontsize=8.5, color="#555555")
    for i, (year, name, node, feat, color) in enumerate(rows):
        y = top - (i + 1) * step + (step - h) / 2
        hl = highlight is not None and i == highlight
        _box(ax, 1, y, 8, h, year, fc="white", ec=GREY, fs=9)
        _box(ax, 11, y, 22, h, name, fc=C_ISSUE if hl else C_FRONT,
             ec=ORANGE if hl else color, fs=9, weight="bold" if hl else "normal")
        _box(ax, 35, y, 12, h, node, fc="white", ec=GREY, fs=9)
        _box(ax, 49, y, 49, h, feat, fc=C_ISSUE if hl else "white", ec=ORANGE if hl else GREY, fs=9)
    if note:
        ax.text(1, 1.0, note, ha="left", fontsize=8.2, color="#555555")
    return fig


def _intel_evolution(output_dir: Path | None) -> Path:
    """1.1 代际阶梯：替代 8086 照片，给出 2006-2024 演进与工艺节点。"""
    rows = [
        ("2024", "Lion Cove", "Intel 3", "全新微架构设计", C_INTEL),
        ("2022", "Raptor Cove", "Intel 7", "优化频率，L2 增大", C_INTEL),
        ("2021", "Golden Cove", "Intel 7", "6 发射，改进分支预测（本章 1.2 主角）", C_INTEL),
        ("2019", "Sunny Cove", "10nm", "深缓存，改进乱序", C_INTEL),
        ("2015", "Skylake", "14nm", "改进前端，完整 AVX-512", C_INTEL),
        ("2013", "Haswell", "22nm", "8 发射，AVX2，FMA", C_INTEL),
        ("2011", "Sandy Bridge", "32nm", "环形总线，$\\mu$op Cache，AVX", C_INTEL),
        ("2008", "Nehalem", "45nm", "集成内存控制器，QPI，SMT", C_INTEL),
        ("2006", "Core 2 Conroe", "65nm", "统一 L2，4 发射", C_INTEL),
    ]
    fig = _ladder(
        rows, highlight=2,
        note="注：发射宽度 4 条 -> 8 条 -> 6 条反复权衡；$\\mu$op Cache 自 Sandy Bridge 引入，Golden Cove 用更深 ROB 换宽度。",
    )
    return save(fig, "3.15", "intel-evolution", output_dir)


def _golden_cove(output_dir: Path | None) -> Path:
    """1.2 Golden Cove：6 宽前端 -> 512 ROB -> 12 端口执行 -> L1/L2/L3。"""
    fig, ax = _canvas(10.4, 6.3, 110, 64,
                      "Golden Cove（第 12/13 代 P-core）：6 宽前端 + 512 条目 ROB + 12 个执行端口")
    for y0, y1, name in ((44, 61, "前端（按序）"), (22, 41, "乱序执行引擎"), (2, 20, "存储子系统")):
        ax.add_patch(Rectangle((1, y0), 108, y1 - y0, facecolor="#F7FAFD" if y0 > 40 else "#FBFBFB",
                               edgecolor="#D5DEE8", linewidth=0.9, linestyle="--", zorder=0))
        ax.text(2.5, y1 - 1.2, name, ha="left", va="top", fontsize=8.5, color="#555555", zorder=1)

    _box(ax, 3, 47, 22, 11, "分支预测\nTAGE + ITTAGE + BTB\nL1 1.5K / L2 2.5K", fc=C_ISSUE, ec=ORANGE, fs=8)
    _box(ax, 28, 47, 23, 11, "取指 32B/周期\nL1 I-cache 32KB 8 路", fs=8.3)
    _box(ax, 54, 47, 23, 11, "解码 6 宽\n4K $\\mu$op Cache 旁路", fs=8.3)
    _box(ax, 80, 47, 26, 11, "重命名 6 宽\n280 整数 + 224 浮点\n物理寄存器", fs=8.3)
    _arrow(ax, (25, 52.5), (28, 52.5))
    _arrow(ax, (51, 52.5), (54, 52.5))
    _arrow(ax, (77, 52.5), (80, 52.5))

    _box(ax, 3, 25, 19, 12, "发射队列\nIssue Queue\n选就绪 $\\mu$op", fc=C_ISSUE, ec=ORANGE, fs=8.3)
    _box(ax, 25, 25, 42, 12,
         "12 个执行端口\n5 整数 ALU / 3 加载 LSU / 2 存储\n2 个 512-bit FMA/向量（AVX-512）\n1 个分支单元",
         fc=C_EXEC, ec=GREEN, fs=8)
    _box(ax, 70, 25, 36, 12, "ROB 512 条目\n写回只标记完成\n按序提交 6 宽", fc=C_ROB, ec=PURPLE, fs=8.3)
    _arrow(ax, (22, 31), (25, 31))
    _arrow(ax, (67, 31), (70, 31), "写回", fs=8)
    _arrow(ax, (93, 47), (93, 37), "分配条目", fs=8, off=(6, 0))
    _arrow(ax, (80, 48.5), (12, 37.2), "按序送入", fs=8, rad=0.12)

    _box(ax, 8, 6, 27, 10, "48KB L1 D-cache 12 路\nL1 命中 5 周期", fc=C_GREY, ec="#777777", fs=8.3)
    _box(ax, 41, 6, 27, 10, "1.25MB L2（每核心）\n命中 12~14 周期", fc=C_GREY, ec="#777777", fs=8.3)
    _box(ax, 74, 6, 27, 10, "共享 L3\n通过环形总线连接", fc=C_GREY, ec="#777777", fs=8.3)
    _arrow(ax, (35, 11), (41, 11), style="<|-|>")
    _arrow(ax, (68, 11), (74, 11), style="<|-|>")
    _arrow(ax, (46, 25), (28, 16), "访存", fs=8, rad=-0.1)

    ax.text(2, 0.6, "关键指标：流水线 14 级整数 / 17 级浮点；L1 命中 5 周期；分支预测错误惩罚 19~20 周期",
            ha="left", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "golden-cove", output_dir)


def _gracemont(output_dir: Path | None) -> Path:
    """1.3 Gracemont：2 组 3 宽解码、256 ROB、单线程紧凑设计。"""
    fig, ax = _canvas(10.0, 5.4, 100, 54,
                      "Gracemont（E-core）：2 组 x 3 宽解码 + 256 条目 ROB，面积小、每瓦性能高")
    cols = [
        (3, 22, "前端\n64KB L1 I-cache\n2 组 x 3 宽解码\n共 6 宽/周期", C_FRONT, C_INTEL),
        (27, 22, "重命名 / 分配\n6 宽\nROB 256 条目\n（适中乱序深度）", C_ROB, PURPLE),
        (51, 22, "执行单元\n4 整数 ALU\n2 加载单元", C_EXEC, GREEN),
        (75, 22, "提交\n按序生效\n单线程\n不支持 SMT", C_ISSUE, ORANGE),
    ]
    for x, w, text, fc, ec in cols:
        _box(ax, x, 29, w, 15, text, fc=fc, ec=ec, fs=8.6)
    for x0, x1 in ((25, 27), (49, 51), (73, 75)):
        _arrow(ax, (x0, 36.5), (x1, 36.5))

    _box(ax, 12, 8, 26, 11, "32KB L1 D-cache\n（每核心）", fc=C_GREY, ec="#777777", fs=8.4)
    _box(ax, 44, 8, 28, 11, "2MB L2\n（4 核共享）", fc=C_GREY, ec="#777777", fs=8.4)
    _box(ax, 78, 8, 19, 11, "共享 L3", fc=C_GREY, ec="#777777", fs=8.4)
    _arrow(ax, (62, 29), (40, 19), "访存", fs=8, rad=-0.1)
    _arrow(ax, (38, 13.5), (44, 13.5), style="<|-|>")
    _arrow(ax, (72, 13.5), (78, 13.5), style="<|-|>")
    ax.text(2, 2.0, "设计取向：砍掉 SMT 与部分乱序深度，把面积压小；每瓦性能更高，适合与 P-core 搭配做混合架构",
            ha="left", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "gracemont", output_dir)


def _zen_evolution(output_dir: Path | None) -> Path:
    """2.1 Zen 演进阶梯。"""
    rows = [
        ("2024", "Zen 5", "4nm", "双 4 宽解码、8 宽派发、6 ALU", C_AMD),
        ("2022", "Zen 4", "5nm", "AVX-512，分支预测改进（本章 2.2 主角）", C_AMD),
        ("2020", "Zen 3", "7nm", "统一 CCX，IPC 提升 19%", C_AMD),
        ("2019", "Zen 2", "7nm", "分离式 I/O，L3 增大", C_AMD),
        ("2017", "Zen 1", "14nm", "CCX 结构，SMT，8 发射", C_AMD),
    ]
    fig = _ladder(rows, highlight=1,
                  note="注：Zen 3 起 8 核共享一个 CCD 的 L3，跨 CCX 通信延迟明显下降。")
    return save(fig, "3.15", "zen-evolution", output_dir)


def _zen4_chiplet(output_dir: Path | None) -> Path:
    """2.2 Zen 4：CCD + I/O Die 的 Chiplet 结构，以及 4 宽解码核心框图。"""
    fig, ax = _canvas(11.6, 6.2, 120, 62,
                      "Zen 4：CCD（8 核 + 32MB L3）经 Infinity Fabric 连 I/O Die；核心 4 宽解码 + 320 ROB")
    ax.text(26, 57.5, "Chiplet 结构", ha="center", fontsize=9.5, color=C_AMD, fontweight="bold")
    ax.add_patch(Rectangle((2, 22), 48, 34, facecolor="#FDF6F1", edgecolor=C_AMD,
                           linewidth=1.0, linestyle="--", zorder=0))
    ax.text(4, 54.5, "CCD（Core Complex Die）", ha="left", va="top", fontsize=8.6, color=C_AMD, zorder=1)
    for i in range(8):
        col, row = i % 4, i // 4
        x = 3.5 + col * 11.4
        y = 42 - row * 10
        _box(ax, x, y, 10, 8, "Core %d\nL1+L2" % i, fc=C_FRONT, ec=C_INTEL, fs=7.4)
    _box(ax, 3.5, 24.5, 44.2, 5.5, "32MB L3（8 核共享）", fc=C_ISSUE, ec=ORANGE, fs=8.4)
    for col in range(4):
        xc = 3.5 + col * 11.4 + 5
        _arrow(ax, (xc, 32), (xc, 30))
    _box(ax, 3.5, 4, 44.2, 11, "I/O Die\n内存控制器 / PCIe / Infinity Fabric 接口",
         fc=C_GREY, ec="#777777", fs=8.4)
    _arrow(ax, (26, 22), (26, 15), "Infinity Fabric\n双向 32~64 GB/s", fs=8, off=(12, 0), style="<|-|>")

    ax.text(89, 57.5, "Zen 4 核心微架构", ha="center", fontsize=9.5, color=C_AMD, fontweight="bold")
    _box(ax, 59, 45, 60, 11,
         "前端：4 宽解码 / 32KB L1I 8 路 / 6.75K $\\mu$op Cache\n分支预测：TAGE + 感知机辅助 / BTB L1 1.5K、L2 7K",
         fc=C_FRONT, ec=C_INTEL, fs=7.8)
    _box(ax, 59, 31, 60, 11,
         "乱序：224 整数 + 192 浮点物理寄存器\n320 条目 ROB / 6 宽派发 / 整数调度器约 96 条目",
         fc=C_ROB, ec=PURPLE, fs=7.8)
    _box(ax, 59, 17, 60, 11,
         "执行：5 整数 ALU + 3 AGU / 3 加载端口、2 存储端口\n2 个 256-bit FMA（AVX-512 双泵）/ 1 分支单元",
         fc=C_EXEC, ec=GREEN, fs=7.8)
    _box(ax, 59, 4, 60, 10,
         "存储：32KB L1D 8 路（命中 4 周期）\n1MB L2（每核心）-> 32MB L3（每 CCD 共享）",
         fc=C_GREY, ec="#777777", fs=7.8)
    for y0, y1 in ((45, 42), (31, 28), (17, 14)):
        _arrow(ax, (89, y0), (89, y1))
    ax.text(89, 1.2, "关键指标：19 级整数流水线 / 分支预测错误惩罚 15~17 周期",
            ha="center", fontsize=8.0, color="#555555")
    return save(fig, "3.15", "zen4-chiplet", output_dir)


def _cortex_x_evolution(output_dir: Path | None) -> Path:
    """3.1 Cortex-X 演进阶梯。"""
    rows = [
        ("2023", "Cortex-X4", "3nm", "10 发射，流水线优化（本章 3.2 主角）", C_ARM),
        ("2022", "Cortex-X3", "4nm", "6 发射，增大 ROB", C_ARM),
        ("2021", "Cortex-X2", "4nm", "改进分支预测", C_ARM),
        ("2020", "Cortex-X1", "5nm", "5 发射，大 L2", C_ARM),
    ]
    fig = _ladder(rows, highlight=0,
                  note="注：Cortex-X 是 ARM 的定制高性能核，发射宽度从 5 条一路加到 10 条。")
    return save(fig, "3.15", "cortex-x-evolution", output_dir)


def _cortex_x4(output_dir: Path | None) -> Path:
    """3.2 Cortex-X4：10 宽派发核心框图。"""
    fig, ax = _canvas(10.8, 6.0, 108, 60,
                      "Cortex-X4：10 宽派发 + 384 条目 ROB/MCQ + 8 整数 ALU，约 10 级浅流水线")
    _box(ax, 3, 39, 24, 18,
         "前端\n64KB L1 I-cache\n分支预测：TAGE + 多级 BTB\n10 宽派发\n重新设计取指通路",
         fc=C_FRONT, ec=C_ARM, fs=8.0)
    _box(ax, 30, 39, 25, 18,
         "重命名 / 派发\n10 宽\n物理寄存器未公开\n384 条目 ROB/MCQ\n按序提交",
         fc=C_ROB, ec=PURPLE, fs=8.0)
    _box(ax, 58, 39, 25, 18,
         "整数执行\n8 整数 ALU\n（6 简单 + 2 复杂）\n4 AGU（1 通用 + 2 加载\n+ 1 存储）\n2 整数 MAC",
         fc=C_EXEC, ec=GREEN, fs=7.8)
    _box(ax, 86, 39, 20, 18,
         "浮点 / 分支\n3 浮点/向量\n（NEON/SVE2）\n3 分支单元",
         fc=C_EXEC, ec=GREEN, fs=7.9)
    _arrow(ax, (27, 48), (30, 48))
    _arrow(ax, (55, 48), (58, 48))
    _arrow(ax, (83, 48), (86, 48))

    _box(ax, 20, 18, 30, 12, "64KB L1 D-cache\n4 路，带 ECC\n命中约 3~4 周期", fc=C_GREY, ec="#777777", fs=8.3)
    _box(ax, 53, 18, 26, 12, "最大 2MB L2\n（每核心）", fc=C_GREY, ec="#777777", fs=8.3)
    _box(ax, 82, 18, 24, 12, "共享 L3\n（大小取决于 SoC）", fc=C_GREY, ec="#777777", fs=8.3)
    _arrow(ax, (70, 39), (46, 30), "访存", fs=8, rad=-0.1)
    _arrow(ax, (50, 24), (53, 24), style="<|-|>")
    _arrow(ax, (79, 24), (82, 24), style="<|-|>")
    ax.text(3, 10, "关键指标：流水线约 10 级（浅，误预测代价小）；分支预测错误惩罚 10 周期",
            ha="left", fontsize=8.3, color="#555555")
    ax.text(3, 5.5, "看点：四家最宽的 10 宽派发，靠宽前端 + 3 分支单元 + 4 AGU 撑起并行度",
            ha="left", fontsize=8.3, color="#555555")
    return save(fig, "3.15", "cortex-x4", output_dir)


def _dynamiq_cluster(output_dir: Path | None) -> Path:
    """3.3 DynamIQ：大中小核共享 DSU 与统一 L3。"""
    fig, ax = _canvas(10.0, 5.6, 100, 56,
                      "DynamIQ 集群：大中小核共享 DSU 与统一 L3，一致性由硬件维护")
    _box(ax, 4, 38, 27, 12, "高性能核心\nCortex-X 系列\n（3~4 个）", fc=C_ISSUE, ec=ORANGE, fs=8.5)
    _box(ax, 36, 38, 27, 12, "能效核心\nCortex-A700 系列\n（A720 / A725）", fc=C_EXEC, ec=GREEN, fs=8.5)
    _box(ax, 68, 38, 27, 12, "低功耗核心\nCortex-A500 系列\n（A520 / A525）", fc=C_FRONT, ec=C_INTEL, fs=8.5)
    _box(ax, 8, 19, 84, 13,
         "DSU（DynamIQ Shared Unit）\n统一 L3 缓存 / 缓存一致性协议（MOPa / MOESI）/ 核心间通信",
         fc=C_ROB, ec=PURPLE, fs=8.5)
    _box(ax, 18, 4, 64, 10, "共享 L3 缓存 / 内存接口", fc=C_GREY, ec="#777777", fs=8.5)
    _arrow(ax, (17.5, 38), (30, 32))
    _arrow(ax, (49.5, 38), (49.5, 32))
    _arrow(ax, (81.5, 38), (70, 32))
    _arrow(ax, (50, 19), (50, 14), "L3 / 内存", fs=8, off=(10, 0))
    ax.text(2, 1.2, "从 big.LITTLE 演进到 DynamIQ：同一集群内不同性能核共享一致性与 L3，任务可在大中小核之间迁移",
            ha="left", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "dynamiq-cluster", output_dir)


def _apple_evolution(output_dir: Path | None) -> Path:
    """4.1 Apple Silicon 演进阶梯（P 核 / E 核更替）。"""
    rows = [
        ("M4", "Donan", "Brava", "2024", "3nm", C_APPLE),
        ("M3", "Coll", "Cwm", "2023", "3nm", C_APPLE),
        ("M2", "Avalanche", "Blizzard", "2022", "5nm", C_APPLE),
        ("M1", "Firestorm", "Icestorm", "2020", "5nm", C_APPLE),
    ]
    n = len(rows)
    step, h, top = 6.8, 5.2, 4 + 6.8 * n
    fig, ax = _canvas(9.8, 0.48 * n + 1.9, 100, top + 4.5)
    ax.text(5, top + 1.6, "代际", ha="center", fontsize=8.5, color="#555555")
    ax.text(23, top + 1.6, "高性能核心", ha="center", fontsize=8.5, color="#555555")
    ax.text(49, top + 1.6, "能效核心", ha="center", fontsize=8.5, color="#555555")
    ax.text(69, top + 1.6, "发布年份", ha="center", fontsize=8.5, color="#555555")
    ax.text(84, top + 1.6, "工艺", ha="center", fontsize=8.5, color="#555555")
    for i, (gen, pcore, ecore, year, node, color) in enumerate(rows):
        y = top - (i + 1) * step + (step - h) / 2
        hl = i == n - 1
        _box(ax, 1, y, 8, h, gen, fc=C_ISSUE if hl else "white", ec=ORANGE if hl else GREY, fs=9.5,
             weight="bold" if hl else "normal")
        _box(ax, 11, y, 24, h, pcore, fc=C_ISSUE if hl else C_FRONT, ec=ORANGE if hl else color, fs=9)
        _box(ax, 37, y, 24, h, ecore, fc=C_EXEC, ec=GREEN, fs=9)
        _box(ax, 63, y, 12, h, year, fc="white", ec=GREY, fs=9)
        _box(ax, 77, y, 14, h, node, fc="white", ec=GREY, fs=9)
    ax.text(1, 1.0, "注：M1 的 Firestorm（高性能核）/ Icestorm（能效核）是本章 4.2 节的主角。",
            ha="left", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "apple-evolution", output_dir)


def _firestorm(output_dir: Path | None) -> Path:
    """4.2 Firestorm：8 宽 + 约 630 ROB + 巨型缓存，9 级浅流水线，宽而浅。"""
    fig, ax = _canvas(11.0, 6.4, 112, 64,
                      "Firestorm（M1 P-core）：8 宽 + 约 630 条目 ROB + 巨型缓存，流水线仅 9 级（宽而浅）")
    _box(ax, 3, 41, 26, 17,
         "前端\n8 宽解码\n192KB L1 I-cache\n（业界最大）\n大量分支预测资源\n多级预测器",
         fc=C_FRONT, ec=C_APPLE, fs=7.9)
    _box(ax, 31, 41, 27, 17,
         "重命名 / ROB\n每周期重命名 8 条\nROB 约 630 条目（业界最大之一）\n发射队列 >200 条目\n物理寄存器 >400 个\n（均为第三方推算）",
         fc=C_ROB, ec=PURPLE, fs=7.6)
    _box(ax, 60, 41, 27, 17,
         "执行单元\n6~8 整数 ALU\n3 加载单元 / 2 存储单元\n2 分支单元\n3 浮点/向量（NEON/SVE）",
         fc=C_EXEC, ec=GREEN, fs=7.8)
    _box(ax, 89, 41, 20, 17, "提交\n按序提交\n不依赖 SMT\n靠单线程性能", fc=C_ISSUE, ec=ORANGE, fs=8.0)
    _arrow(ax, (29, 49.5), (31, 49.5))
    _arrow(ax, (58, 49.5), (60, 49.5))
    _arrow(ax, (87, 49.5), (89, 49.5))

    _box(ax, 3, 20, 33, 14,
         "128KB L1 D-cache（业界最大）\n物理标签缓存\nL1 命中约 3 周期",
         fc=C_GREY, ec="#777777", fs=8.2)
    _box(ax, 39, 20, 34, 14,
         "12MB L2（共享）\nM1 Max 可达 48MB\n注意：不是 L3",
         fc=C_GREY, ec="#777777", fs=8.2)
    _box(ax, 76, 20, 33, 14,
         "统一内存架构（UMA）\n高带宽 Fabric\nCPU 与 GPU 共享内存",
         fc=C_GREY, ec="#777777", fs=8.2)
    _arrow(ax, (73, 41), (45, 34), "访存", fs=8, rad=-0.1)
    _arrow(ax, (36, 27), (39, 27), style="<|-|>")
    _arrow(ax, (73, 27), (76, 27), style="<|-|>")
    ax.text(3, 11.5, "关键指标：流水线 9 级（浅，误预测代价小）/ 分支预测错误惩罚约 11 周期 / L1 命中约 3 周期",
            ha="left", fontsize=8.2, color="#555555")
    ax.text(3, 6.0, "设计取向：不追极限频率，用极宽资源 + 巨型缓存换 IPC；宽而浅让误预测代价远低于 19 级的对手",
            ha="left", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "firestorm", output_dir)


def _apple_uma(output_dir: Path | None) -> Path:
    """4.3 Apple Silicon：统一内存（UMA）与 P/E 核硬件调度。"""
    fig, ax = _canvas(10.2, 5.4, 102, 54,
                      "Apple Silicon 的两块拼图：统一内存（UMA）+ 性能核 / 能效核硬件调度")
    ax.text(24, 51, "统一内存架构（UMA）", ha="center", fontsize=9.2, color=C_APPLE, fontweight="bold")
    _box(ax, 4, 34, 18, 10, "CPU\nP 核 + E 核", fc=C_FRONT, ec=C_INTEL, fs=8.6)
    _box(ax, 4, 16, 18, 10, "GPU", fc=C_EXEC, ec=GREEN, fs=8.6)
    _box(ax, 27, 20, 18, 16, "高带宽\nFabric", fc=C_ISSUE, ec=ORANGE, fs=8.6)
    _box(ax, 4, 3, 41, 8, "统一内存：CPU 与 GPU 共享同一物理内存", fc=C_GREY, ec="#777777", fs=8.4)
    _arrow(ax, (22, 39), (27, 34), "无 PCIe 拷贝", fs=7.6, off=(2, 2))
    _arrow(ax, (22, 21), (27, 26), "无 PCIe 拷贝", fs=7.6, off=(2, -2))
    _arrow(ax, (36, 20), (36, 11), style="<|-|>")
    ax.text(24, 0.6, "减少内存拷贝，降低延迟；CPU 与 GPU 不必来回搬数据", ha="center", fontsize=8.0, color="#555555")

    ax.text(75, 51, "性能核 / 能效核分工", ha="center", fontsize=9.2, color=C_APPLE, fontweight="bold")
    _box(ax, 56, 41, 38, 7.5, "任务队列（前台重负载 / 后台轻负载）", fc=C_FRONT, ec=C_INTEL, fs=8.2)
    _box(ax, 56, 29, 38, 8.5, "硬件调度器\n自动分配与核心间迁移", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _box(ax, 54, 12, 19, 12, "性能核\nFirestorm 等\n计算密集任务", fc=C_ROB, ec=PURPLE, fs=8.2)
    _box(ax, 77, 12, 19, 12, "能效核\nIcestorm 等\n后台轻负载", fc=C_EXEC, ec=GREEN, fs=8.2)
    _arrow(ax, (75, 41), (75, 37.5))
    _arrow(ax, (68, 29), (63.5, 24), "重负载", fs=7.8)
    _arrow(ax, (82, 29), (86.5, 24), "轻负载", fs=7.8)
    ax.text(75, 5.5, "异构核 IPC 差异极大：Firestorm 性能约为 Icestorm 的 3~4 倍",
            ha="center", fontsize=8.0, color="#555555")
    return save(fig, "3.15", "apple-uma", output_dir)


def _microarch_compare(output_dir: Path | None) -> Path:
    """5.1 四种微架构的解码宽度、ROB、L1D、流水线深度并排条形图。"""
    names = ["Golden Cove", "Zen 4", "Cortex-X4", "Firestorm"]
    colors = [C_INTEL, C_AMD, C_ARM, C_APPLE]
    data = [
        ("解码宽度（条/周期）", [6, 4, 10, 8], ["6", "4", "10（派发）", "8"], "条/周期"),
        ("ROB 大小（条目）", [512, 320, 384, 630], ["512", "320", "384", "约 630"], "条目"),
        ("L1 D-cache 容量（KB）", [48, 32, 64, 128], ["48", "32", "64", "128"], "KB"),
        ("流水线深度（级）", [14, 19, 10, 9], ["14", "19", "约 10", "9"], "级"),
    ]
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.4)
    for ax, (title, vals, labels, unit) in zip(axes, data):
        bars = ax.bar(range(4), vals, color=colors, width=0.62)
        for rect, lab in zip(bars, labels):
            ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + max(vals) * 0.03, lab,
                    ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(4), names, fontsize=7.6)
        ax.set_ylim(0, max(vals) * 1.22)
        ax.set_ylabel(unit, fontsize=8.5)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, axis="y", ls="--")
    fig.suptitle("四个关键数字并排比：发射宽度不等于整体强弱", fontsize=11)
    return save(fig, "3.15", "microarch-compare", output_dir)


def _design_philosophy(output_dir: Path | None) -> Path:
    """5.2 频率 vs IPC 散点：Intel/AMD 高频、Apple/ARM 低频高 IPC。"""
    fig, axes = panel_grid(1, width=7.6, height=4.9)
    ax = axes[0]
    ax.axvspan(2.8, 4.5, color="#F2F8FD", zorder=0)
    ax.axvspan(4.5, 6.4, color="#FFF7EC", zorder=0)
    ax.axvline(4.5, color=GREY, ls=":", lw=1.0)
    ax.axhline(6.0, color=GREY, ls=":", lw=1.0)
    ax.text(3.65, 7.42, "低频 + 宽而浅", ha="center", fontsize=9, color=C_INTEL)
    ax.text(5.45, 7.42, "高频 + 深流水线", ha="center", fontsize=9, color=C_AMD)

    points = [
        ("Golden Cove", 5.8, 5.25, 0.25, C_INTEL, "流水线 14 级 / 误预测 19~20 拍", (-10, -42), "right"),
        ("Zen 4", 5.7, 5.75, 0.25, C_AMD, "流水线 19 级 / 误预测 15~17 拍", (-10, 22), "right"),
        ("Cortex-X4", 3.4, 5.25, 0.25, C_ARM, "流水线约 10 级 / 误预测 10 拍", (12, -38), "left"),
        ("Firestorm", 3.2, 6.75, 0.25, C_APPLE, "流水线 9 级 / 误预测约 11 拍", (14, 10), "left"),
    ]
    for name, freq, ipc, err, color, note, off, ha in points:
        ax.errorbar([freq], [ipc], yerr=err, fmt="o", color=color, ms=8, capsize=3, lw=1.4, zorder=4)
        ax.annotate("%s\n%s" % (name, note), xy=(freq, ipc), xytext=off, textcoords="offset points",
                    fontsize=8, color=color, ha=ha, va="center")
    ax.set_xlim(2.8, 6.7)
    ax.set_ylim(4.6, 7.65)
    ax.set_xlabel("典型最高频率（GHz）")
    ax.set_ylabel("整数 IPC（SPEC CPU 2017，竖线为区间）")
    ax.set_title("频率 vs IPC：两条路线都能走到高单核性能", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "3.15", "design-philosophy", output_dir)


def _perf_trend(output_dir: Path | None) -> Path:
    """5.3 性能趋势：替换 ASCII 条形块，给出整数 IPC 与频率对照。"""
    fig, axes = panel_grid(2, width=4.8, height=3.8)
    ipc = [("Firestorm", 6.75, 0.25, C_APPLE), ("Zen 4", 5.75, 0.25, C_AMD),
           ("Cortex-X4", 5.25, 0.25, C_ARM), ("Golden Cove", 5.25, 0.25, C_INTEL)]
    ax = axes[0]
    y = np.arange(len(ipc))
    for i, (name, mid, err, c) in enumerate(ipc):
        ax.barh(i, mid, color=c, height=0.58)
        ax.errorbar([mid], [i], xerr=err, fmt="none", ecolor="#333333", capsize=3, lw=1.2)
        ax.text(mid + err + 0.12, i, "%.2f（%.1f~%.1f）" % (mid, mid - err, mid + err),
                va="center", fontsize=7.8)
    ax.set_yticks(y, [x[0] for x in ipc], fontsize=8.2)
    ax.invert_yaxis()
    ax.set_xlim(0, 9.2)
    ax.set_xlabel("整数 IPC（典型区间中点）", fontsize=8.5)
    ax.set_title("IPC 趋势：Apple 领先", fontsize=9.8)
    ax.grid(True, axis="x", ls="--")

    freq = [("Golden Cove", 5.8, C_INTEL), ("Zen 4", 5.7, C_AMD),
            ("Cortex-X4", 3.4, C_ARM), ("Firestorm", 3.2, C_APPLE)]
    ax = axes[1]
    for i, (name, val, c) in enumerate(freq):
        ax.barh(i, val, color=c, height=0.58)
        ax.text(val + 0.1, i, "%.1f GHz" % val, va="center", fontsize=8.2)
    ax.set_yticks(np.arange(len(freq)), [x[0] for x in freq], fontsize=8.2)
    ax.invert_yaxis()
    ax.set_xlim(0, 7.0)
    ax.set_xlabel("频率（GHz）", fontsize=8.5)
    ax.set_title("频率趋势：Intel/AMD 领先", fontsize=9.8)
    ax.grid(True, axis="x", ls="--")
    fig.suptitle("IPC 与频率此消彼长：单核性能约等于两者相乘", fontsize=10.5)
    return save(fig, "3.15", "perf-trend", output_dir)


def _smt_shared(output_dir: Path | None) -> Path:
    """6.1 SMT：两线程独立架构状态，共享执行单元与缓存。"""
    fig, ax = _canvas(10.4, 5.4, 104, 54,
                      "SMT：两个线程各有独立的架构状态，却共享同一个核心的执行单元与缓存")
    _box(ax, 3, 33, 30, 12, "线程 0 的架构状态\n寄存器 / PC / 重命名表", fc=C_FRONT, ec=C_INTEL, fs=8.4)
    _box(ax, 3, 16, 30, 12, "线程 1 的架构状态\n寄存器 / PC / 重命名表", fc=C_FRONT, ec=C_INTEL, fs=8.4)
    _box(ax, 42, 37, 58, 12, "共享执行单元\n整数 ALU / 浮点与向量 / 加载存储", fc=C_EXEC, ec=GREEN, fs=8.5)
    _box(ax, 42, 21, 58, 11, "共享重命名 / 物理寄存器 / 发射队列\n两线程的指令混进同一个乱序引擎", fc=C_ROB, ec=PURPLE, fs=8.5)
    _box(ax, 42, 5, 58, 11, "共享 L1 / L2 缓存", fc=C_GREY, ec="#777777", fs=8.5)
    _arrow(ax, (33, 39), (42, 30), "交替取指", fs=7.8, rad=-0.1)
    _arrow(ax, (33, 22), (42, 27), "交替发射", fs=7.8, rad=0.1)
    _arrow(ax, (71, 32), (71, 37), "按就绪发射", fs=8, off=(-12, 0))
    _arrow(ax, (71, 21), (71, 16), style="<|-|>", text="访存", fs=8, off=(8, 0))
    ax.text(18, 8.5, "每核 2 线程\n性能提升 15~30%\n（取决于工作负载）", ha="center", va="center",
            fontsize=8.4, color="#555555")
    ax.text(2, 1.2, "为什么不支持 SMT（Apple / ARM）：额外寄存器与重命名开销、Spectre 类安全风险；宽发射 + 大资源下单线程已能利用硬件",
            ha="left", fontsize=7.9, color="#555555")
    return save(fig, "3.15", "smt-shared", output_dir)


def _hybrid_cores(output_dir: Path | None) -> Path:
    """6.2 混合架构：P-core + E-core + 硬件调度器。"""
    fig, ax = _canvas(10.2, 5.6, 102, 56,
                      "混合架构：P-core 管重负载、E-core 管后台，硬件调度器 + 操作系统协同分活")
    _box(ax, 26, 45, 50, 8, "操作系统任务队列\n前台 / 重负载 / 后台轻负载", fc=C_FRONT, ec=C_INTEL, fs=8.4)
    _box(ax, 12, 31, 78, 10,
         "硬件调度器\nIntel Thread Director / ARM 硬件调度器 / Apple 硬件调度器",
         fc=C_ISSUE, ec=ORANGE, fs=8.4)
    _box(ax, 6, 10, 41, 16,
         "P-core（性能核）\nGolden Cove / Raptor Cove\n宽发射 / 大 ROB / 大缓存\n单线程性能更高\n（Intel 支持 SMT，每核 2 线程）",
         fc=C_ROB, ec=PURPLE, fs=8.2)
    _box(ax, 55, 10, 41, 16,
         "E-core（能效核）\nGracemont / Cortex-A700 / Icestorm\n面积小 / 每瓦性能更高\n不支持 SMT（Intel E-core）\n适合后台与轻负载",
         fc=C_EXEC, ec=GREEN, fs=8.2)
    _arrow(ax, (51, 45), (51, 41))
    _arrow(ax, (36, 31), (26.5, 26), "重负载", fs=7.8)
    _arrow(ax, (66, 31), (75.5, 26), "轻负载", fs=7.8)
    ax.text(2, 3.0, "所有核心共享同一 ISA（如 AArch64）；任务放错核会明显损失性能，所以调度器与操作系统要协作",
            ha="left", fontsize=8.1, color="#555555")
    return save(fig, "3.15", "hybrid-cores", output_dir)


def _interconnect_topology(output_dir: Path | None) -> Path:
    """6.3 核心间互连：Ring / Mesh / Infinity Fabric / CMN 与 Fabric。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=3.3)
    for ax in axes:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("Intel Ring Bus（8~10 核）", fontsize=9.5)
    pts = []
    for k in range(8):
        ang = np.deg2rad(90 - k * 45)
        pts.append((50 + 33 * np.cos(ang), 29 + 18 * np.sin(ang)))
    xs = [p[0] for p in pts] + [pts[0][0]]
    ys = [p[1] for p in pts] + [pts[0][1]]
    ax.plot(xs, ys, color=C_INTEL, lw=1.8, zorder=1)
    for i, (x, y) in enumerate(pts):
        _box(ax, x - 7, y - 3.5, 14, 7, "核+L3", fc=C_FRONT, ec=C_INTEL, fs=6.8)
    ax.text(50, 3, "低延迟，环越长延迟越高", ha="center", fontsize=7.8, color="#555555")

    ax = axes[1]
    ax.set_title("Intel Mesh（Xeon 多核）", fontsize=9.5)
    xs = [14, 38, 62, 86]
    ys = [44, 32, 20, 8]
    for y in ys:
        ax.plot([xs[0], xs[-1]], [y, y], color=C_INTEL, lw=1.2, zorder=0)
    for x in xs:
        ax.plot([x, x], [ys[0], ys[-1]], color=C_INTEL, lw=1.2, zorder=0)
    for x in xs:
        for y in ys:
            _box(ax, x - 8, y - 3.2, 16, 6.4, "核+L3", fc=C_FRONT, ec=C_INTEL, fs=6.4)
    ax.text(50, 1.5, "可扩展，适合多核服务器", ha="center", fontsize=7.8, color="#555555")

    ax = axes[2]
    ax.set_title("AMD Infinity Fabric", fontsize=9.5)
    _box(ax, 4, 34, 38, 15, "CCD 0\n8 核 + 32MB L3", fc=C_FRONT, ec=C_AMD, fs=7.8)
    _box(ax, 4, 10, 38, 15, "CCD 1\n8 核 + 32MB L3", fc=C_FRONT, ec=C_AMD, fs=7.8)
    _box(ax, 60, 19, 34, 22, "I/O Die\n内存 / PCIe", fc=C_GREY, ec="#777777", fs=7.8)
    _arrow(ax, (42, 41), (60, 34), "Fabric", fs=7.2, style="<|-|>")
    _arrow(ax, (42, 17), (60, 26), "Fabric", fs=7.2, style="<|-|>")
    ax.text(50, 3, "Chiplet：小芯片拼接，双向 32~64 GB/s", ha="center", fontsize=7.6, color="#555555")

    ax = axes[3]
    ax.set_title("ARM CMN / Apple Fabric", fontsize=9.5)
    for i in range(4):
        _box(ax, 4 + i * 24, 40, 18, 10, "核 %d" % (i + 1), fc=C_FRONT, ec=C_ARM, fs=7.6)
        _arrow(ax, (13 + i * 24, 40), (50, 30))
    _box(ax, 12, 19, 76, 10, "一致性互连 / 高带宽 Fabric", fc=C_ISSUE, ec=ORANGE, fs=8.0)
    _box(ax, 24, 4, 52, 9, "统一内存 / 共享 L3", fc=C_GREY, ec="#777777", fs=8.0)
    _arrow(ax, (50, 19), (50, 13), style="<|-|>")
    ax.text(50, 1.0, "可配置，适合 SoC；Apple 用 Fabric 连统一内存", ha="center", fontsize=7.6, color="#555555")
    fig.suptitle("核心间互连：Ring、Mesh、Chiplet 与 Fabric 各自适合的规模", fontsize=10.5)
    return save(fig, "3.15", "interconnect-topology", output_dir)


def _ipc_ranges(output_dir: Path | None) -> Path:
    """7.1 典型 IPC 区间（SPEC CPU 2017）。"""
    fig, ax = panel_grid(1, width=7.6, height=3.9)
    ax = ax[0]
    cats = [
        ("Golden Cove", 5.0, 5.5, 5.5, 6.0),
        ("Zen 4", 5.5, 6.0, 6.0, 6.5),
        ("Firestorm", 6.5, 7.0, 7.0, 7.5),
        ("Cortex-X4", 5.0, 5.5, 5.5, 6.0),
    ]
    for i, (name, ilo, ihi, flo, fhi) in enumerate(cats):
        ax.barh(i + 0.18, ihi - ilo, left=ilo, height=0.32, color=C_INTEL, label="整数 IPC" if i == 0 else None)
        ax.barh(i - 0.18, fhi - flo, left=flo, height=0.32, color=ORANGE, label="浮点 IPC" if i == 0 else None)
        ax.text(ihi + 0.06, i + 0.18, "%.1f~%.1f" % (ilo, ihi), va="center", fontsize=8)
        ax.text(fhi + 0.06, i - 0.18, "%.1f~%.1f" % (flo, fhi), va="center", fontsize=8)
    ax.set_yticks(range(len(cats)), [c[0] for c in cats], fontsize=8.8)
    ax.invert_yaxis()
    ax.set_ylim(4.3, -0.7)
    ax.set_xlim(4.5, 8.2)
    ax.set_xlabel("每周期执行的指令数（IPC）", fontsize=8.8)
    ax.set_title("典型 IPC 区间（SPEC CPU 2017）：浮点普遍比整数高约 0.5", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8.2)
    ax.text(4.6, 3.85, "IPC 是结果不是原因：发射宽度、预测命中率、缓存命中率、ROB 深度共同决定",
            fontsize=8.0, color="#555555")
    return save(fig, "3.15", "ipc-ranges", output_dir)


def _perf_formula(output_dir: Path | None) -> Path:
    """7.2 CPU 时间三因子与频率/IPC 小算例。"""
    fig, ax = _canvas(10.6, 4.6, 106, 46,
                      "CPU 时间由三个因子相乘：指令数 x CPI x 周期时间")
    _box(ax, 2, 31, 16, 11, "指令数\n（程序与 ISA）", fc=C_FRONT, ec=C_INTEL, fs=8.0)
    ax.text(19.5, 36.5, "x", ha="center", va="center", fontsize=13, color="#333333")
    _box(ax, 21, 31, 16, 11, "CPI\n（1 / IPC）", fc=C_ISSUE, ec=ORANGE, fs=8.0)
    ax.text(38.5, 36.5, "x", ha="center", va="center", fontsize=13, color="#333333")
    _box(ax, 40, 31, 16, 11, "周期时间\n（1 / 频率）", fc=C_EXEC, ec=GREEN, fs=8.0)
    _arrow(ax, (29, 31), (29, 24), "相乘")
    _box(ax, 6, 12, 44, 11, "CPU 时间 = 指令数 x CPI x 周期时间", fc=C_ROB, ec=PURPLE, fs=9.2, weight="bold")
    ax.text(28, 6.5, "CPI = 1 / IPC；周期时间 = 1 / 频率", ha="center", fontsize=8.2, color="#555555")
    ax.text(28, 2.2, "简化式：性能 = 频率 x IPC（仅单核、忽略访存）", ha="center", fontsize=8.2, color="#555555")

    ax.text(82, 43, "例：同样 12 亿条指令", ha="center", fontsize=9, color="#333333", fontweight="bold")
    _box(ax, 58, 25, 46, 13,
         "CPU A：4 GHz，IPC 2（CPI 0.5）\n12 亿 x 0.5 = 6 亿拍\n6 亿 x 0.25 ns = 0.150 s",
         fc=C_FRONT, ec=C_INTEL, fs=8.2)
    _box(ax, 58, 9, 46, 13,
         "CPU B：3 GHz，IPC 3（CPI 1/3）\n12 亿 / 3 = 4 亿拍\n4 亿 x 0.333 ns = 0.133 s",
         fc=C_EXEC, ec=GREEN, fs=8.2)
    ax.text(81, 3.5, "B 频率低 25%、IPC 高 50%，反而更快：不能只看频率",
            ha="center", fontsize=8.2, color="#555555")
    return save(fig, "3.15", "perf-formula", output_dir)


def _memory_latency(output_dir: Path | None) -> Path:
    """7.3 内存墙：四级延迟阶梯（替换 ASCII 列表）。"""
    fig, ax = panel_grid(1, width=7.8, height=3.7)
    ax = ax[0]
    rows = [
        ("L1 命中", 4, 5, GREEN, "几乎无延迟"),
        ("L2 命中", 12, 15, SKY, "少量停顿"),
        ("L3 命中", 30, 50, ORANGE, "明显停顿"),
        ("主存", 100, 300, "#D55E00", "严重停顿"),
    ]
    for i, (name, lo, hi, color, desc) in enumerate(rows):
        ax.barh(i, hi - lo, left=lo, height=0.5, color=color)
        ax.text(hi * 1.18, i, "%d~%d 周期（%s）" % (lo, hi, desc), va="center", fontsize=8.6)
    ax.set_xscale("log")
    ax.set_xlim(2, 6000)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=9)
    ax.invert_yaxis()
    ax.set_ylim(4.25, -0.65)
    ax.set_xticks([10, 100, 1000], ["10", "100", "1000"])
    ax.set_xlabel("延迟（时钟周期，对数刻度）", fontsize=8.8)
    ax.set_title("内存墙：越往下一级，等待时间按数量级增长", fontsize=10)
    ax.grid(True, which="both", axis="x", ls="--")
    ax.text(2.4, 3.85, "乱序执行、硬件预取与 SMT 都在做同一件事：把等待的周期填满别的有用工作",
            fontsize=8.0, color="#555555")
    return save(fig, "3.15", "memory-latency", output_dir)


def _amdahl_curve(output_dir: Path | None) -> Path:
    """7.4 Amdahl 定律：并行加速比被串行部分封顶。"""
    fig, ax = panel_grid(1, width=7.2, height=4.1)
    ax = ax[0]
    n = np.arange(1, 65)
    cases = [(0.5, SKY, "p = 0.50"), (0.75, GREEN, "p = 0.75"),
             (0.9, ORANGE, "p = 0.90"), (0.95, C_INTEL, "p = 0.95")]
    for p, color, label in cases:
        s = 1.0 / ((1 - p) + p / n)
        ax.plot(n, s, color=color, lw=1.8, label=label)
        cap = 1.0 / (1 - p)
        ax.axhline(cap, color=color, ls="--", lw=0.9, alpha=0.6)
        ax.text(63.0, cap + 0.25, "上限 %.0f" % cap, ha="right", fontsize=8, color=color)
    s16 = 1.0 / (0.1 + 0.9 / 16)
    ax.plot([16], [s16], "o", color=ORANGE, ms=6)
    ax.annotate("p=0.9，n=16：S=6.4（离上限 10 还差）", xy=(16, s16), xytext=(3.5, 11.5),
                fontsize=8.2, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax.set_xlim(1, 64)
    ax.set_ylim(1, 22)
    ax.set_xlabel("并行加速倍数 n（核数 / 并行部分加速倍数）", fontsize=8.8)
    ax.set_ylabel("整体加速比 S", fontsize=8.8)
    ax.set_title("Amdahl 定律：串行那部分决定了天花板", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.2)
    return save(fig, "3.15", "amdahl-curve", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "3.15", "cpu-skeleton", output_dir),
        _intel_evolution(output_dir),
        _golden_cove(output_dir),
        _gracemont(output_dir),
        _zen_evolution(output_dir),
        _zen4_chiplet(output_dir),
        _cortex_x_evolution(output_dir),
        _cortex_x4(output_dir),
        _dynamiq_cluster(output_dir),
        _apple_evolution(output_dir),
        _firestorm(output_dir),
        _apple_uma(output_dir),
        _microarch_compare(output_dir),
        _design_philosophy(output_dir),
        _perf_trend(output_dir),
        _smt_shared(output_dir),
        _hybrid_cores(output_dir),
        _interconnect_topology(output_dir),
        _ipc_ranges(output_dir),
        _perf_formula(output_dir),
        _memory_latency(output_dir),
        _amdahl_curve(output_dir),
    ]
