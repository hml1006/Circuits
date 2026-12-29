"""3.13 超标量 CPU 微架构：乱序执行流水线与 ROB 按序提交时间线。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["3.13"]

DOT = r"""
digraph ooo {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.13,0.06", fontsize=11];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7];

  subgraph cluster_front {
    label="前端：按程序顺序";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    ifch [label="取指\nIF"];
    dec  [label="解码\nDec"];
    ren  [label="重命名\nRename"];
    { rank=same; ifch; dec; ren; }
    ifch -> dec -> ren [constraint=false];
  }

  iq [label="发射队列\nIssue Queue\n等待操作数就绪", fillcolor="#FFF4E0", color="#D55E00"];
  sch [label="调度器\n选就绪指令", fillcolor="#FFF4E0", color="#D55E00"];

  subgraph cluster_ex {
    label="执行：乱序";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    alu0 [label="ALU0"];
    alu1 [label="ALU1"];
    lsu  [label="加载/存储\nLSU"];
    { rank=same; alu0; alu1; lsu; }
  }

  wb  [label="写回\nWB", fillcolor="#E8F5EE", color="#009E73"];
  rob [label="重排序缓冲 ROB\n按序排队、记录完成", fillcolor="#F5E6F0", color="#CC79A7"];
  cm  [label="提交 Commit\n按序生效", fillcolor="#F5E6F0", color="#CC79A7"];

  ren -> iq [label="按序入队"];
  iq -> sch [label="操作数齐"];
  sch -> alu0;
  sch -> alu1;
  sch -> lsu;
  alu0 -> wb;
  alu1 -> wb;
  lsu -> wb;
  wb -> rob [label="只标记完成"];
  rob -> cm [label="头部完成才提交"];
  cm -> rob [style=dashed, label="回收物理寄存器", constraint=false];
}
"""


def _pipeline(output_dir: Path | None) -> Path:
    return save_dot(DOT, "3.13", "ooo-pipeline", output_dir)


def _rob_timeline(output_dir: Path | None) -> Path:
    """五条指令：执行可以越过，提交必须排队。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    stages = {
        "IF": "#EAF2F8",
        "ID": "#DCEBF7",
        "EX": "#FFF4E0",
        "WB": "#E8F5EE",
        "CM": "#F5E6F0",
    }
    rows = [
        ("I1  lw（L1 缺失）", [(1, 1, "IF"), (2, 1, "ID"), (3, 6, "EX"), (9, 1, "WB"), (10, 1, "CM")]),
        ("I2  add", [(2, 1, "IF"), (3, 1, "ID"), (4, 1, "EX"), (5, 1, "WB"), (11, 1, "CM")]),
        ("I3  add", [(3, 1, "IF"), (4, 1, "ID"), (5, 1, "EX"), (6, 1, "WB"), (12, 1, "CM")]),
        ("I4  add（依赖 I1）", [(4, 1, "IF"), (5, 1, "ID"), (9, 1, "EX"), (10, 1, "WB"), (13, 1, "CM")]),
    ]

    fig, ax = plt.subplots(figsize=(10.4, 4.4))
    ax.set_xlim(0.3, 14.2)
    ax.set_ylim(-2.1, len(rows) + 1.25)
    ax.axis("off")

    for x in range(1, 15):
        ax.plot([x, x], [0.55, len(rows) + 0.2], color="#e6e6e6", linewidth=0.6, zorder=0)
        ax.text(x, -1.5, f"cyc {x}", ha="center", va="top", fontsize=7.5, color=OKABE_ITO["grey"])

    for r, (label, blocks) in enumerate(rows):
        y = len(rows) - r
        ax.text(0.2, y, label, ha="right", va="center", fontsize=9.5)
        for start, span, stage in blocks:
            ax.add_patch(
                Rectangle(
                    (start - 0.46, y - 0.32), span * 0.92, 0.64,
                    facecolor=stages[stage], edgecolor="#555555", linewidth=0.8, zorder=2,
                )
            )
            ax.text(
                start + (span - 1) / 2, y, stage,
                ha="center", va="center", fontsize=8.2, zorder=3,
            )

    ax.annotate(
        "I2/I3 越过 I1 先执行完（乱序）",
        xy=(5.55, 3.0), xytext=(8.0, 3.0),
        fontsize=9, color=SECONDARY, ha="center",
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.1},
    )
    ax.annotate(
        "I1 未完成 → I2/I3 不能提交（按序）",
        xy=(11.0, 2.68), xytext=(11.2, 0.05),
        fontsize=9, color=PRIMARY, ha="center",
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.1},
    )
    ax.add_patch(
        FancyArrowPatch(
            (9.4, -1.0), (13.4, -1.0), arrowstyle="->", color="#CC79A7",
            linewidth=1.4, mutation_scale=10,
        )
    )
    ax.text(11.3, -0.92, "提交顺序：I1 → I2 → I3 → I4", ha="center", va="bottom",
            fontsize=9, color="#CC79A7")
    ax.text(0.2, len(rows) + 0.9, "四条指令的执行 / 提交时间线（I1 为长延迟加载）",
            fontsize=11, fontweight="bold", color="#333333")

    return save_svg(fig, "3.13", "rob-timeline", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.13）：结构图、流程图与公式配图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, bitfield, panel_grid, save

C_FRONT = "#EAF2F8"
C_ISSUE = "#FFF4E0"
C_EXEC = "#E8F5EE"
C_ROB = "#F5E6F0"
C_WARN = "#FBE4E0"
C_GREY = "#F2F2F2"


def _kbox(ax, x, y, w, h, text, fc=C_FRONT, ec=PRIMARY, fs=9, lw=1.2, tc="#222222", weight="normal", z=2):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0,rounding_size=%.2f" % (min(w, h) * 0.12),
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            zorder=z + 1, fontweight=weight, linespacing=1.35)


def _karrow(ax, p0, p1, text=None, color="#555555", lw=1.3, ls="-", fs=8.5, rad=0.0,
            off=(0, 0), tpos=0.5, z=1, style="-|>"):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=11, color=color, linewidth=lw,
            linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad, shrinkA=1.5, shrinkB=1.5,
            zorder=z,
        )
    )
    if text:
        ax.text(
            p0[0] + (p1[0] - p0[0]) * tpos + off[0],
            p0[1] + (p1[1] - p0[1]) * tpos + off[1],
            text, ha="center", va="center", fontsize=fs, color=color,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
            zorder=z + 1,
        )


def _kcanvas(width, height, xmax=100, ymax=50, title=None):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11, color="#333333", pad=8)
    return fig, ax


def _kdiamond(ax, cx, cy, hw, hh, text, fc=C_ISSUE, ec=ORANGE, fs=8.6):
    ax.add_patch(Polygon([(cx, cy + hh), (cx + hw, cy), (cx, cy - hh), (cx - hw, cy)],
                         closed=True, facecolor=fc, edgecolor=ec, lw=1.2, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=3)


def _isa_microarch(output_dir: Path | None) -> Path:
    """同一 ISA 对应多种微架构实现。"""
    fig, ax = _kcanvas(9.2, 4.4, 100, 50, "ISA 是契约，微架构是实现：同一套指令可以有很多种硬件")
    _kbox(ax, 22, 39, 56, 8, "软件 / 编译器：只认 ISA 指令", fc=C_FRONT, fs=9.5)
    _karrow(ax, (50, 39), (50, 33), "编译")
    _kbox(ax, 12, 23, 76, 10, "ISA（指令集架构）契约\n指令格式 · 寄存器 · 内存模型 · 异常", fc=C_ISSUE, ec=ORANGE, fs=9.5)
    impls = [
        (2, "Intel Core\nx86_64"),
        (26, "AMD Zen\nx86_64"),
        (50, "ARM Cortex-X\nAArch64"),
        (74, "Apple Firestorm\nAArch64"),
    ]
    for x, label in impls:
        _kbox(ax, x, 6, 22, 9, label, fc=C_EXEC, ec=GREEN, fs=9)
        _karrow(ax, (x + 11, 23), (x + 11, 15))
    ax.text(50, 2.2, "微架构 = 具体硬件实现：流水线深度、发射宽度、ROB 大小、缓存层次都可以不同",
            ha="center", fontsize=8.5, color="#555555")
    return save(fig, "3.13", "isa-microarch", output_dir)


def _issue_limits(output_dir: Path | None) -> Path:
    """发射限制因素与依赖链对宽度的压缩。"""
    fig, axes = panel_grid(2, width=4.9, height=4.2)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    ax.set_title("什么在限制每周期能发射几条", fontsize=10)
    ax.text(24, 53, "硬件限制", ha="center", fontsize=9.5, color=PRIMARY, fontweight="bold")
    for i, t in enumerate(["解码宽度", "发射队列大小", "功能单元数量", "寄存器文件端口"]):
        _kbox(ax, 3, 42 - i * 10, 42, 7.5, t, fc=C_FRONT, fs=8.8)
    ax.text(76, 53, "软件限制", ha="center", fontsize=9.5, color=SECONDARY, fontweight="bold")
    for i, t in enumerate(["ILP（指令级并行度）", "数据依赖链"]):
        _kbox(ax, 55, 42 - i * 10, 42, 7.5, t, fc=C_ISSUE, ec=ORANGE, fs=8.8)
    _kbox(ax, 18, 2, 64, 8, "实际 IPC：被最短的那块板卡住", fc=C_EXEC, ec=GREEN, fs=9)
    _karrow(ax, (24, 12), (36, 10))
    _karrow(ax, (76, 32), (64, 10))

    ax = axes[1]
    ax.set_xlim(-1.8, 6.4)
    ax.set_ylim(-0.9, 5.8)
    ax.axis("off")
    ax.set_title("依赖链把 4 宽压成 1 宽", fontsize=10)
    for c in range(1, 6):
        ax.text(c + 0.46, 5.2, "第 %d 拍" % c, ha="center", fontsize=8.5, color="#555555")
    rows = [("互不依赖的 4 条", None, C_FRONT), ("连续依赖的 4 条", [1, 2, 3, 4], C_ISSUE)]
    for r, (label, cols, fc) in enumerate(rows):
        y = 3.9 - r * 2.0
        ax.text(-0.15, y, label, ha="right", va="center", fontsize=8.8)
        if cols is None:
            for k in range(4):
                ax.add_patch(Rectangle((1.0 + k * 0.235, y - 0.32), 0.215, 0.64, facecolor=fc,
                                       edgecolor="#555555", lw=0.7))
                ax.text(1.0 + k * 0.235 + 0.107, y, "I%d" % (k + 1), ha="center", va="center", fontsize=6.0)
        else:
            for k, c in enumerate(cols):
                ax.add_patch(Rectangle((c, y - 0.32), 0.92, 0.64, facecolor=fc, edgecolor="#555555", lw=0.8))
                ax.text(c + 0.46, y, "I%d" % (k + 1), ha="center", va="center", fontsize=8.5)
    ax.text(3.6, 0.2, "每拍最多发 4 条；依赖链上的指令必须等前一条结果", ha="center", fontsize=8.3, color="#555555")
    return save(fig, "3.13", "issue-limits", output_dir)


def _branch_cost(output_dir: Path | None) -> Path:
    """无预测/有预测时空图与平均分支损失（分支频率 20%、惩罚 17 周期）。"""
    fig, axes = panel_grid(2, width=5.0, height=4.2)
    ax = axes[0]
    ax.set_xlim(-2.4, 13.4)
    ax.set_ylim(-1.2, 4.6)
    ax.axis("off")
    ax.set_title("无预测 vs 有预测：前端会不会停", fontsize=10)
    for c in range(0, 14):
        ax.plot([c, c], [0.2, 3.9], color="#e6e6e6", lw=0.6, zorder=0)
        ax.text(c + 0.5, -0.15, str(c), ha="center", fontsize=7.0, color=GREY)
    ax.text(6.5, -0.75, "周期", ha="center", fontsize=8.2, color=GREY)

    def bar(y, x0, x1, text, fc, fs=7.0):
        ax.add_patch(Rectangle((x0, y - 0.32), x1 - x0, 0.64, facecolor=fc, edgecolor="#555555", lw=0.8, zorder=2))
        ax.text((x0 + x1) / 2, y, text, ha="center", va="center", fontsize=fs, zorder=3)

    ax.text(-0.15, 3.0, "无预测", ha="right", va="center", fontsize=9)
    bar(3.0, 0, 1, "IF", C_FRONT)
    ax.add_patch(Rectangle((1, 2.68), 9, 0.64, facecolor="#F2F2F2", edgecolor=GREY, hatch="///", lw=0.8, zorder=2))
    ax.text(5.5, 3.55, "等待分支方向 10~19 周期", ha="center", fontsize=7.8, color="#555555")
    bar(3.0, 10, 11.7, "定方向", C_ISSUE)
    bar(3.0, 11.7, 13.3, "继续取指", C_FRONT)
    ax.text(-0.15, 1.5, "有预测", ha="right", va="center", fontsize=9)
    bar(1.5, 0, 1, "IF", C_FRONT)
    bar(1.5, 1, 2.4, "预测", C_ISSUE)
    bar(1.5, 2.4, 5.0, "立即继续取指", C_EXEC)
    ax.plot([10, 10], [0.2, 3.9], color=SECONDARY, ls="--", lw=1.0)
    ax.text(10, 4.08, "后端验证", ha="center", fontsize=8, color=SECONDARY)
    ax.text(6.4, 0.55, "预测正确：零开销；预测错误：冲刷流水线并重启", ha="center", fontsize=8.0, color="#555555")

    ax = axes[1]
    rates = [1, 5, 20, 100]
    vals = [0.2 * r / 100 * 17 for r in rates]
    texts = ["0.034 周期", "0.17 周期", "0.68 周期", "3.4 周期"]
    colors = [GREEN, PRIMARY, ORANGE, SECONDARY]
    y = np.arange(len(rates))
    ax.barh(y, vals, color=colors, height=0.55)
    ax.set_yticks(y, ["误预测率 %d%%" % r for r in rates])
    ax.set_xscale("log")
    ax.set_xlim(0.025, 12)
    ax.minorticks_off()
    ax.set_xticks([0.034, 0.1, 1, 10])
    ax.set_xticklabels(["0.034", "0.1", "1", "10"])
    for yi, v, t in zip(y, vals, texts):
        ax.text(v * 1.15, yi, t, va="center", fontsize=8.5)
    ax.set_xlabel("平均每条指令损失（周期，对数刻度）")
    ax.set_title("分支开销 = 分支频率 × 误预测率 × 惩罚", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    ax.text(0.5, -0.27, "取分支频率 20%、惩罚 17 周期；无预测（100%）慢 3 倍以上",
            transform=ax.transAxes, ha="center", fontsize=7.6, color="#555555")
    return save(fig, "3.13", "branch-cost", output_dir)


def _branch_hierarchy(output_dir: Path | None) -> Path:
    """多级预测器在流水线中的位置。"""
    fig, ax = _kcanvas(8.8, 5.2, 100, 72, "多级预测器在流水线中的位置：越早越快，越晚越准")
    items = [
        (58, "IF 早期：L0 BTB + 简单方向预测\n0 周期延迟，覆盖下一条取指", C_FRONT, PRIMARY),
        (45, "IF 后期：L1 BTB + 完整方向预测\n1~2 周期延迟，可修正早期预测", C_FRONT, PRIMARY),
        (32, "预解码 / 解码：L2 BTB + TAGE 类预测\n3+ 周期，发现更多分支并修正", C_ISSUE, ORANGE),
        (19, "执行阶段：分支单元验证预测\n正确 → 无事发生", C_EXEC, GREEN),
        (6, "误预测 → 冲刷流水线\n从正确地址重启前端", C_WARN, SECONDARY),
    ]
    for y, text, fc, ec in items:
        _kbox(ax, 20, y, 60, 9, text, fc=fc, ec=ec, fs=8.8)
    for i in range(len(items) - 1):
        _karrow(ax, (50, items[i][0]), (50, items[i + 1][0] + 9))
    ax.text(8, 36, "越早越快，但越不准确", ha="center", va="center", rotation=90, fontsize=9, color=PRIMARY)
    ax.text(92, 36, "越晚越准，但越慢", ha="center", va="center", rotation=270, fontsize=9, color=SECONDARY)
    return save(fig, "3.13", "branch-hierarchy", output_dir)


def _branch_2bit(output_dir: Path | None) -> Path:
    """2 位饱和计数器状态机与循环分支预测记录。"""
    fig, axes = panel_grid(2, width=5.1, height=4.4)
    ax = axes[0]
    ax.set_xlim(-8, 108)
    ax.set_ylim(0, 62)
    ax.axis("off")
    ax.set_title("2 位饱和计数器：预测 = 最高位", fontsize=10)
    states = [(12, "00\n强不跳转", "#DCEBF7", PRIMARY), (37, "01\n弱不跳转", "#EAF2F8", PRIMARY),
              (63, "10\n弱跳转", "#FFF1DC", ORANGE), (88, "11\n强跳转", "#FFE4BF", ORANGE)]
    for x, label, fc, ec in states:
        _kbox(ax, x - 9, 26, 18, 12, label, fc=fc, ec=ec, fs=8.8)
    for x0, x1 in ((12, 37), (37, 63), (63, 88)):
        _karrow(ax, (x0 + 9, 35), (x1 - 9, 35), color=GREEN, rad=-0.35)
        ax.text((x0 + x1) / 2, 44, "T (+1)", ha="center", fontsize=7.8, color=GREEN)
    for x0, x1 in ((37, 12), (63, 37), (88, 63)):
        _karrow(ax, (x0 - 9, 29), (x1 + 9, 29), color=SECONDARY, rad=-0.35)
        ax.text((x0 + x1) / 2, 20, "N (-1)", ha="center", fontsize=7.8, color=SECONDARY)
    _karrow(ax, (3, 35), (3, 29), color=SECONDARY, rad=1.4)
    _karrow(ax, (97, 35), (97, 29), color=GREEN, rad=1.4)
    ax.text(0, 34, "N", ha="right", fontsize=7.8, color=SECONDARY)
    ax.text(100, 34, "T", ha="left", fontsize=7.8, color=GREEN)
    ax.text(24, 53, "预测不跳转（最高位 0）", ha="center", fontsize=8.6, color=PRIMARY)
    ax.text(76, 53, "预测跳转（最高位 1）", ha="center", fontsize=8.6, color=ORANGE)
    ax.text(50, 10, "实际跳转 T → 计数器 +1（饱和在 11）\n实际不跳转 N → 计数器 -1（饱和在 00）\n需要连续两次反方向才翻转预测",
            ha="center", fontsize=8.1, color="#333333", linespacing=1.5)

    ax = axes[1]
    ax.set_xlim(-3.2, 21)
    ax.set_ylim(-1.2, 5.7)
    ax.axis("off")
    ax.set_title("循环分支（9 次 T 后 1 次 N）的预测记录", fontsize=10)
    seq = ["T"] * 9 + ["N"] + ["T"] * 9 + ["N"]
    pred1 = []
    state = "T"
    for s in seq:
        pred1.append(state)
        state = s
    pred2 = []
    cnt = 3
    for s in seq:
        pred2.append("T" if cnt >= 2 else "N")
        cnt = min(3, cnt + 1) if s == "T" else max(0, cnt - 1)
    for r, (label, vals) in enumerate([("实际结果", seq), ("1 位预测", pred1), ("2 位预测", pred2)]):
        y = 3.7 - r * 1.5
        ax.text(-0.3, y + 0.35, label, ha="right", va="center", fontsize=8.4)
        for i, v in enumerate(vals):
            fc = "#DCEBF7" if v == "T" else "#FFF1DC"
            ax.add_patch(Rectangle((i + 0.05, y), 0.9, 0.7, facecolor=fc, edgecolor="#888888", lw=0.5))
            ax.text(i + 0.5, y + 0.35, v, ha="center", va="center", fontsize=6.8)
            if r > 0 and v != seq[i]:
                ax.text(i + 0.5, y + 0.98, "X", ha="center", va="center", fontsize=9,
                        color=SECONDARY, fontweight="bold")
    ax.text(10, -0.75, "1 位：退出 N 错一次，下一轮第一个 T 又错一次\n2 位：单个 N 只把 11 降到 10，下一轮第一个 T 立刻恢复",
            ha="center", fontsize=8.0, color="#333333", linespacing=1.5)
    return save(fig, "3.13", "branch-2bit-fsm", output_dir)


def _bht_lookup(output_dir: Path | None) -> Path:
    """BHT/PHT 用 PC 低位索引。"""
    fig, ax = _kcanvas(9.4, 4.6, 100, 56, "BHT / PHT：用 PC 低位索引 2 位计数器表")
    _kbox(ax, 2, 34, 24, 12, "分支指令地址\n0x7fff1234", fc=C_FRONT, fs=9)
    _karrow(ax, (26, 40), (37, 40), "索引 = PC[11:2]", off=(0, 3), fs=8.5)
    x0, y0, w, h = 37, 8, 32, 42
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="white", edgecolor=PRIMARY, lw=1.4))
    ax.add_patch(Rectangle((x0, y0 + h - 9), w, 9, facecolor=C_FRONT, edgecolor=PRIMARY, lw=1.2))
    ax.text(x0 + w / 2, y0 + h - 4.5, "PHT（2 位计数器表）", ha="center", va="center", fontsize=9)
    entries = [("[0]", "10 (T)"), ("[1]", "00 (N)"), ("[2]", "11 (T)  <- 命中"), ("[3]", "01 (N)"), ("...", "4K~16K 条目")]
    for i, (idx, val) in enumerate(entries):
        yy = y0 + h - 9 - (i + 0.5) * 6.6
        if i == 2:
            ax.add_patch(Rectangle((x0 + 1, yy - 2.6), w - 2, 5.2, facecolor=C_EXEC, edgecolor=GREEN, lw=1.0, zorder=1))
        ax.text(x0 + 5, yy, idx, ha="center", va="center", fontsize=8.5, zorder=2)
        ax.text(x0 + w / 2 + 4, yy, val, ha="center", va="center", fontsize=8.5, zorder=2)
    _karrow(ax, (69, 29), (80, 29), "读最高位", off=(0, 3), fs=8.5)
    _kbox(ax, 80, 23, 18, 12, "方向预测\n跳转 T", fc=C_EXEC, ec=GREEN, fs=9)
    ax.text(50, 4.5, "别名冲突：不同分支映射到同一计数器会互相污染 → 增大 PHT、加标签、历史散列", ha="center", fontsize=8.3, color="#333333")
    ax.text(50, 1.0, "准确率约 90~95%（对行为稳定的分支）", ha="center", fontsize=8.3, color="#555555")
    return save(fig, "3.13", "bht-lookup", output_dir)


def _ghr_pht_gshare(output_dir: Path | None) -> Path:
    """两级自适应预测器与 gshare 索引、历史上下文示例。"""
    fig, axes = panel_grid(2, width=5.0, height=4.4)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")
    ax.set_title("两级自适应 + gshare：历史当索引", fontsize=10)
    for i, b in enumerate(["1", "0", "1", "1", "0", "1", "0", "1"]):
        x = 8 + i * 6
        ax.add_patch(Rectangle((x, 44), 6, 7, facecolor=C_FRONT if b == "1" else "white", edgecolor=PRIMARY, lw=0.9))
        ax.text(x + 3, 47.5, b, ha="center", va="center", fontsize=8.5)
    ax.text(32, 53.5, "全局历史寄存器 GHR（N 位，每分支 1 bit）", ha="center", fontsize=8.6)
    _karrow(ax, (4, 47.5), (8, 47.5), "新结果", off=(-2, 4), fs=8)
    _kbox(ax, 4, 26, 22, 9, "PC[N+1:2]", fc=C_ISSUE, ec=ORANGE, fs=8.8)
    ax.add_patch(Circle((50, 32), 5.5, facecolor="white", edgecolor=PRIMARY, lw=1.3))
    ax.text(50, 32, "$\\oplus$", ha="center", va="center", fontsize=13)
    _karrow(ax, (26, 30.5), (44.5, 32), "PC", off=(0, 2.5), fs=8)
    _karrow(ax, (40, 44), (48, 37.5), "GHR[N-1:0]", off=(6, 0), fs=8)
    _kbox(ax, 64, 12, 32, 38, "", fc="white", ec=PRIMARY, lw=1.3)
    ax.text(80, 46, "PHT", ha="center", fontsize=9, color=PRIMARY)
    for i, v in enumerate(["10", "01", "11", "00", "..."]):
        yy = 40 - i * 6.3
        ax.text(68, yy, "[%d]" % i if i < 4 else "...", ha="center", fontsize=7.8)
        ax.text(82, yy, v, ha="center", fontsize=8)
    _karrow(ax, (55.5, 32), (64, 32), "index", off=(0, 2.5), fs=8)
    ax.text(50, 4, "gshare：index = PC[N+1:2] XOR GHR[N-1:0]\n只 GHR = GAg；PC 选表 + GHR 索引 = PAg",
            ha="center", fontsize=8.1, color="#333333", linespacing=1.5)

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")
    ax.set_title("同一分支在不同历史下行为不同", fontsize=10)
    ax.text(50, 54, "结果序列：N T T N T T N T T ...（周期 3）", ha="center", fontsize=8.6)
    for i, (ctx, nxt) in enumerate([("NN", "N"), ("NT", "T"), ("TT", "N"), ("TN", "T")]):
        y = 41 - i * 10
        _kbox(ax, 12, y, 26, 7.5, "前 2 个结果 = " + ctx, fc=C_FRONT, fs=8.5)
        _karrow(ax, (38, y + 3.75), (56, y + 3.75), "下次", fs=8)
        _kbox(ax, 56, y, 26, 7.5, "结果 = " + nxt, fc=C_EXEC if nxt == "T" else C_ISSUE,
              ec=GREEN if nxt == "T" else ORANGE, fs=8.5)
    ax.text(50, 2.5, "每种上下文对应唯一结果 → 100% 准确\n只看自身倾向只能学到约 67%",
            ha="center", fontsize=8.3, color="#333333", linespacing=1.5)
    return save(fig, "3.13", "ghr-pht-gshare", output_dir)


def _tournament_21264(output_dir: Path | None) -> Path:
    """Alpha 21264 锦标赛预测器结构。"""
    fig, ax = _kcanvas(9.8, 4.4, 100, 56, "Alpha 21264（1998）：让两个预测器竞争，选择器挑当前最准的")
    _kbox(ax, 2, 24, 13, 10, "PC", fc=C_FRONT, fs=10)
    _kbox(ax, 26, 40, 38, 11, "全局预测器\n12 位全局历史 → 预测 A", fc=C_FRONT, fs=8.8)
    _kbox(ax, 26, 10, 38, 11, "局部预测器\n每分支 10 位局部历史 → 预测 B", fc=C_FRONT, fs=8.8)
    _kbox(ax, 70, 22, 27, 15, "选择器 Chooser\n2 位计数器 / 分支\n比较 A 和 B 最近谁更准", fc=C_ISSUE, ec=ORANGE, fs=8.6)
    _kbox(ax, 70, 44, 27, 8, "最终预测", fc=C_EXEC, ec=GREEN, fs=9.5)
    _karrow(ax, (15, 32), (26, 45), "PC", fs=8)
    _karrow(ax, (15, 26), (26, 15), "PC", fs=8)
    _karrow(ax, (64, 45), (70, 32), "预测 A", off=(1, 2), fs=8)
    _karrow(ax, (64, 15), (70, 27), "预测 B", off=(1, -2), fs=8)
    _karrow(ax, (83.5, 37), (83.5, 44))
    ax.text(50, 3.5, "循环多 → 局部预测器胜出；分支关联强 → 全局预测器胜出；选择器自动切换",
            ha="center", fontsize=8.5, color="#333333")
    return save(fig, "3.13", "tournament-21264", output_dir)


def _tage_structure(output_dir: Path | None) -> Path:
    """TAGE 多表结构：几何级数历史长度并行索引，取最长匹配。"""
    fig, ax = _kcanvas(10.0, 5.4, 100, 64, "TAGE：多张带 Tag 的表，历史长度按几何级数递增，并行查询取最长匹配")
    ax.add_patch(Rectangle((6, 54), 88, 6, facecolor=C_FRONT, edgecolor=PRIMARY, lw=1.2))
    for i in range(10):
        x = 6 + i * 8.8
        ax.plot([x, x], [54, 60], color=PRIMARY, lw=0.7)
        ax.text(x + 4.4, 57, "H%d" % (i + 1) if i < 9 else "...", ha="center", va="center", fontsize=8)
    ax.text(50, 62.2, "全局历史 GHR（最长 194 位）", ha="center", fontsize=9)
    tables = [
        (1, "基础表\n（无历史）\n2 位计数", "PC"),
        (17, "表 1\nTag + 2 位计数\n+ 3 位 u\n历史长度 2", "PC $\\oplus$ H2"),
        (33, "表 2\nTag + 2 位计数\n+ 3 位 u\n历史长度 4", "PC $\\oplus$ H4"),
        (49, "表 3\nTag + 2 位计数\n+ 3 位 u\n历史长度 8", "PC $\\oplus$ H8"),
        (79, "表 N\nTag + 2 位计数\n+ 3 位 u\n历史长度 194", "PC $\\oplus$ H194"),
    ]
    for x, text, idx in tables:
        _kbox(ax, x, 18, 15, 28, text, fc=C_FRONT if x == 1 else C_ISSUE,
              ec=PRIMARY if x == 1 else ORANGE, fs=8.1)
        ax.text(x + 7.5, 12.5, idx, ha="center", va="center", fontsize=7.8, color="#333333")
        ax.plot([x + 7.5, x + 7.5], [46, 54], color=GREY, ls=":", lw=0.9)
    ax.text(71.5, 32, "…", ha="center", va="center", fontsize=16, color=GREY)
    ax.text(50, 6.5, "并行查询所有表 → 检查 Tag → 取历史最长匹配表的预测；全部未命中 → 用基础表",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(50, 2.0, "几何级数历史长度：2, 4, 8, 16, ..., 128, 194", ha="center", fontsize=8.3, color="#555555")
    return save(fig, "3.13", "tage-structure", output_dir)


def _tage_flow(output_dir: Path | None) -> Path:
    """TAGE 预测流程与训练分配流程。"""
    fig, axes = panel_grid(2, width=5.0, height=4.4)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    ax.set_title("预测流程：取历史最长的匹配表", fontsize=10)
    steps = [
        (50, "① 并行查询所有表\n各自用不同历史长度的折叠散列索引", C_FRONT, PRIMARY),
        (37, "② 检查各表 Tag 是否匹配", C_FRONT, PRIMARY),
        (24, "③ 取历史最长的匹配表的预测\n（核心规则）", C_ISSUE, ORANGE),
        (11, "④ 全部未命中 → 用基础表（无历史）的预测", C_GREY, GREY),
    ]
    for y, text, fc, ec in steps:
        _kbox(ax, 3, y, 62, 9, text, fc=fc, ec=ec, fs=8.4)
    for i in range(len(steps) - 1):
        _karrow(ax, (34, steps[i][0]), (34, steps[i + 1][0] + 9))
    _kbox(ax, 68, 17, 30, 28, "为什么取最长历史\n\n长历史能区分更多上下文，\n匹配说明找到精确模式；\n短历史表只作为\n“还没学长历史”时的回退",
          fc=C_ROB, ec=PURPLE, fs=8.0)

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    ax.set_title("训练与分配：错一次只新分配一张表", fontsize=10)
    ax.text(26, 56, "预测错误时", ha="center", fontsize=9.2, color=SECONDARY, fontweight="bold")
    _kbox(ax, 2, 45, 48, 8, "① 找到比当前命中表历史更长的下一张表 T", fc=C_FRONT, fs=7.9)
    _kbox(ax, 2, 33, 23, 9, "② 有闲条目\n→ 直接分配", fc=C_EXEC, ec=GREEN, fs=7.9)
    _kbox(ax, 27, 33, 23, 9, "② 无闲条目\n→ 用 3 位 u 替换", fc=C_ISSUE, ec=ORANGE, fs=7.9)
    _kbox(ax, 2, 22, 48, 8, "u=0 的条目优先替换；全被占用则全部 u 减半再重试", fc=C_GREY, ec=GREY, fs=7.7)
    _kbox(ax, 2, 11, 48, 8, "③ 新条目初始化为弱预测\nTag = 当前 (PC, 历史) 的散列", fc=C_FRONT, fs=7.9)
    _karrow(ax, (26, 45), (14, 42))
    _karrow(ax, (26, 45), (38, 42))
    _karrow(ax, (14, 33), (14, 30))
    _karrow(ax, (38, 33), (38, 30))
    _karrow(ax, (26, 22), (26, 19))
    ax.text(76, 56, "预测正确时", ha="center", fontsize=9.2, color=GREEN, fontweight="bold")
    _kbox(ax, 52, 43, 46, 8, "① 更新命中表的方向计数器", fc=C_EXEC, ec=GREEN, fs=8.0)
    _kbox(ax, 52, 30, 46, 9, "② 更新 u 计数器\n确认条目有效，保护不被替换", fc=C_EXEC, ec=GREEN, fs=8.0)
    _karrow(ax, (75, 43), (75, 39))
    return save(fig, "3.13", "tage-flow", output_dir)


def _perceptron(output_dir: Path | None) -> Path:
    """感知机预测器：历史位加权和与权重含义。"""
    fig, axes = panel_grid(2, width=5.1, height=4.2)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    ax.set_title("把历史当特征，加权求和判方向", fontsize=10)
    xs = ["+1", "-1", "+1", "+1", "-1", "+1"]
    ws = ["0.2", "-0.6", "0.8", "0.1", "-0.2", "0.5"]
    for i in range(6):
        x = 6 + i * 12
        _kbox(ax, x, 44, 10, 8, "x%d=%s" % (i + 1, xs[i]), fc=C_FRONT, fs=7.8)
        _kbox(ax, x, 30, 10, 8, "w%d=%s" % (i + 1, ws[i]), fc=C_ISSUE, ec=ORANGE, fs=7.8)
        _karrow(ax, (x + 5, 44), (x + 5, 38), "×", fs=7.5, color=GREY)
    ax.add_patch(Circle((50, 17), 5.5, facecolor=C_EXEC, edgecolor=GREEN, lw=1.3))
    ax.text(50, 17, "$\\Sigma$", ha="center", va="center", fontsize=13)
    for i in range(6):
        x = 11 + i * 12
        ax.plot([x, x], [30, 20], color=GREY, lw=0.7)
    ax.plot([11, 71], [20, 20], color=GREY, lw=0.7)
    ax.plot([50, 50], [20, 22.5], color=GREY, lw=0.7)
    ax.text(50, 27.5, "+ w0", ha="center", fontsize=8, color=GREEN)
    _karrow(ax, (55.5, 17), (66, 17), "y", off=(0, 2.5), fs=8.5)
    _kbox(ax, 66, 8, 32, 16, "y $\\geq$ 0 → 预测跳转\ny < 0 → 预测不跳转", fc=C_EXEC, ec=GREEN, fs=8.5)
    ax.text(50, 2.0, "$y = w_0 + \\sum_i w_i x_i$，其中 $x_i \\in \\{+1, -1\\}$", ha="center", fontsize=8.8)

    ax = axes[1]
    labels = ["w5 强正相关", "w2 强负相关", "w4 弱正相关", "w6 弱负相关", "w1 几乎不相关"]
    vals = [0.8, -0.6, 0.2, -0.15, 0.03]
    colors = [GREEN if v > 0 else SECONDARY for v in vals]
    y = np.arange(len(vals))
    ax.barh(y, vals, color=colors, height=0.55)
    ax.axvline(0, color="#333333", lw=0.8)
    ax.set_yticks(y, labels)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-0.8, 5.6)
    ax.set_xlabel("训练后的权重 $w_i$")
    ax.set_title("权重 = 该历史位与本分支的相关强度", fontsize=10)
    for yi, v in zip(y, vals):
        ax.text(v + (0.04 if v >= 0 else -0.04), yi, "%+.2f" % v, va="center",
                ha="left" if v >= 0 else "right", fontsize=8.5)
    ax.grid(True, axis="x", ls="--")
    ax.text(0.0, 5.05, "训练：$w_i \\leftarrow w_i + \\eta (t - \\mathrm{sign}(y)) x_i$\n预测正确且 $|y|$ 大 → 不更新",
            ha="center", va="center", fontsize=7.4, color="#555555", linespacing=1.4)
    return save(fig, "3.13", "perceptron", output_dir)


def _btb_structure(output_dir: Path | None) -> Path:
    """BTB 条目位域与 L0/L1/L2 分层。"""
    fig, axes = panel_grid(2, width=5.1, height=4.2)
    ax = axes[0]
    bitfield(ax, [
        {"name": "Tag", "hi": 31, "lo": 16, "color": PRIMARY},
        {"name": "目标地址", "hi": 15, "lo": 6, "color": SKY},
        {"name": "类型", "hi": 5, "lo": 3, "color": GREEN},
        {"name": "元数据", "hi": 2, "lo": 0, "color": ORANGE},
    ], width=32, y=1.4, h=0.9)
    ax.set_ylim(-1.2, 3.3)
    ax.set_title("BTB 条目：用取指地址直接猜目标", fontsize=10)
    ax.text(16, -0.15, "示意位域：Tag 防别名；目标地址可存全地址或低位 + 隐含高位\n类型 = 条件分支 / 直接跳转 / 间接跳转 / 返回 / 调用\n元数据 = way、LRU、是否跨缓存行等",
            ha="center", va="top", fontsize=7.8, color="#333333", linespacing=1.45)

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")
    ax.set_title("分层 BTB：L0 小而快，L2 大而慢", fontsize=10)
    _kbox(ax, 2, 38, 28, 11, "L0 BTB\n~64 条目\n下一条取指立即用", fc=C_FRONT, fs=8.2)
    _kbox(ax, 36, 24, 28, 11, "L1 BTB\n1.5K~6.5K 条目\n1~2 拍", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _kbox(ax, 70, 10, 28, 11, "L2 BTB\n2.5K~12K+ 条目\n更大覆盖，更慢", fc=C_EXEC, ec=GREEN, fs=8.2)
    _karrow(ax, (30, 43.5), (36, 30), "未命中", fs=7.8, off=(0, 2))
    _karrow(ax, (64, 29.5), (70, 16), "未命中", fs=7.8, off=(0, 2))
    ax.text(50, 2.0, "Skylake 64 / 1.5K / 2.5K+；Zen 4 - / 6.5K / 12K+；Cortex-X4 ~64 / 数百 / 数千\n工作集超出 BTB 容量 → 误预测率骤增",
            ha="center", fontsize=7.6, color="#333333", linespacing=1.5)
    return save(fig, "3.13", "btb-structure", output_dir)


def _x86_predecode(output_dir: Path | None) -> Path:
    """x86 变长指令取指与预解码流程。"""
    fig, ax = _kcanvas(9.8, 4.6, 100, 56, "x86 取指：变长指令必须先预解码，才能知道分支在哪")
    _kbox(ax, 2, 40, 22, 10, "L1 I-cache\n读 16 字节", fc=C_FRONT, fs=8.8)
    _kbox(ax, 28, 40, 25, 10, "预解码器\n扫描指令边界\n(1~2 周期)", fc=C_ISSUE, ec=ORANGE, fs=8.8)
    _kbox(ax, 57, 40, 18, 10, "标记分支", fc=C_FRONT, fs=8.8)
    _kbox(ax, 79, 40, 19, 10, "BTB 配合", fc=C_EXEC, ec=GREEN, fs=8.8)
    _karrow(ax, (24, 45), (28, 45))
    _karrow(ax, (53, 45), (57, 45))
    _karrow(ax, (75, 45), (79, 45))
    _kbox(ax, 2, 22, 42, 11, "对照 AArch64：定长 4 字节\n16 字节必含 4 条指令\n分支一目了然", fc=C_FRONT, fs=8.5)
    _kbox(ax, 48, 24, 50, 9, "对策 ①：I-cache 行附带预解码位\n写行时算一次，命中时直接用", fc=C_EXEC, ec=GREEN, fs=8.3)
    _kbox(ax, 48, 11, 50, 9, "对策 ②：$\\mu$op Cache 直接存解码结果 + 分支信息\n绕过整个预解码流程", fc=C_EXEC, ec=GREEN, fs=8.3)
    _karrow(ax, (50, 40), (73, 33), "预解码结果", fs=7.8, off=(4, 1))
    ax.text(50, 3.0, "x86_64 变长指令（1~15 字节）：必须先预解码才知道边界和分支",
            ha="center", fontsize=8.5, color="#333333")
    return save(fig, "3.13", "x86-predecode", output_dir)


def _ras_stack(output_dir: Path | None) -> Path:
    """返回地址栈 RAS 结构与推测执行回滚。"""
    fig, axes = panel_grid(2, width=5.1, height=4.4)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    ax.set_title("RAS：硬件栈复刻 CALL / RET 的 LIFO", fontsize=10)
    entries = ["ret_5（栈顶）", "ret_4", "ret_3", "ret_2", "ret_1", "...（深度 16~32）"]
    for i, e in enumerate(entries):
        y = 42 - i * 7
        ax.add_patch(Rectangle((28, y), 44, 6.2, facecolor=C_FRONT if i == 0 else "white",
                               edgecolor=PRIMARY, lw=1.0))
        ax.text(50, y + 3.1, e, ha="center", va="center", fontsize=8.3)
    _kbox(ax, 2, 39, 22, 9, "CALL 执行\n压入返回地址", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _kbox(ax, 76, 39, 22, 9, "RET 执行\n弹出预测目标", fc=C_EXEC, ec=GREEN, fs=8.2)
    _karrow(ax, (24, 45), (28, 45), "压栈", off=(0, 2.5), fs=8)
    _karrow(ax, (72, 45), (76, 45), "弹出", off=(0, 2.5), fs=8)
    ax.text(50, 4.5, "为什么有效：函数调用遵循栈式 LIFO，RET 的目标就是最近一次 CALL 的下一条指令",
            ha="center", fontsize=8.2, color="#333333")

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    ax.set_title("推测执行下：弹错栈要能回滚", fontsize=10)
    _kbox(ax, 4, 46, 44, 8, "推测路径：CALL f（压栈）→ RET（弹栈）", fc=C_FRONT, fs=8.1)
    _karrow(ax, (26, 46), (26, 38))
    _kbox(ax, 4, 30, 44, 8, "实际：分支误预测，CALL 从未执行", fc=C_ISSUE, ec=ORANGE, fs=8.1)
    _karrow(ax, (26, 30), (26, 22))
    _kbox(ax, 4, 14, 44, 8, "RAS 被错弹一次 → 后续所有 RET 错位", fc=C_WARN, ec=SECONDARY, fs=8.1)
    _kbox(ax, 52, 38, 46, 14, "对策：检查点 / 快照\n每次 CALL/RET 把旧栈顶指针存入\nROB 条目（或影子 RAS）", fc=C_EXEC, ec=GREEN, fs=8.0)
    _kbox(ax, 52, 18, 46, 14, "误预测冲刷时\n用检查点回滚栈顶指针\n恢复 RAS 状态", fc=C_EXEC, ec=GREEN, fs=8.0)
    _karrow(ax, (75, 38), (75, 32))
    _karrow(ax, (48, 18), (52, 25), "回滚", fs=8, color=GREEN, off=(0, 2.5))
    ax.text(50, 4, "容量溢出：调用深度超过 16~32 时，最早返回地址被挤出\n深递归内层 RET 全部误预测 → 更大 RAS 或 fallback 到 BTB",
            ha="center", fontsize=7.8, color="#333333", linespacing=1.5)
    return save(fig, "3.13", "ras-stack", output_dir)


def _ittage(output_dir: Path | None) -> Path:
    """间接分支多目标与 ITTAGE 结构。"""
    fig, axes = panel_grid(2, width=5.1, height=4.4)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    ax.set_title("间接跳转：同一条指令、多个目标", fontsize=10)
    _kbox(ax, 12, 44, 76, 9, "同一条 JMP（虚函数 obj->draw()）", fc=C_FRONT, fs=8.8)
    for x, t in [(3, "obj 类型 A\n→ draw_A"), (36, "obj 类型 B\n→ draw_B"), (69, "obj 类型 C\n→ draw_C")]:
        _kbox(ax, x, 26, 28, 10, t, fc=C_EXEC, ec=GREEN, fs=8.3)
        _karrow(ax, (50, 44), (x + 14, 36))
    _kbox(ax, 8, 8, 84, 10, "普通 BTB 只能记一个目标\n多态代码频繁切换时全错", fc=C_WARN, ec=SECONDARY, fs=8.6)

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")
    ax.set_title("ITTAGE：把 TAGE 思想用于目标地址", fontsize=10)
    ax.text(50, 52, "索引混入：全局历史 / 路径历史 / 寄存器散列", ha="center", fontsize=8.5)
    for x, t in [(2, "基础表\n目标地址"), (22, "表 1\nTag + 目标"), (42, "表 2\nTag + 目标"), (82, "表 N\nTag + 目标")]:
        _kbox(ax, x, 24, 16, 20, t, fc=C_FRONT if x == 2 else C_ISSUE,
              ec=PRIMARY if x == 2 else ORANGE, fs=7.9)
        ax.plot([x + 8, x + 8], [44, 48], color=GREY, ls=":", lw=0.9)
    ax.text(70, 34, "…", ha="center", va="center", fontsize=16, color=GREY)
    _kbox(ax, 8, 8, 84, 9, "预测：取历史最长 Tag 匹配条目的目标地址", fc=C_EXEC, ec=GREEN, fs=8.6)
    ax.text(50, 2.5, "准确率可达 95~98%（BTB baseline 约 85%）", ha="center", fontsize=8.2, color="#555555")
    return save(fig, "3.13", "ittage", output_dir)


def _spec_exec(output_dir: Path | None) -> Path:
    """推测执行的铁律与提交条件。"""
    fig, ax = _kcanvas(9.8, 4.8, 100, 58, "推测执行的铁律：结果先不算数，猜对才退休")
    for y, t, fc, ec in [
        (46, "① 前端按预测地址取指、解码、重命名（一切照常）", C_FRONT, PRIMARY),
        (35, "② 乱序引擎照常执行推测指令", C_ISSUE, ORANGE),
        (24, "③ 推测结果不能退休：ROB 卡在分支处", C_ROB, PURPLE),
    ]:
        _kbox(ax, 18, y, 64, 8, t, fc=fc, ec=ec, fs=8.8)
    _karrow(ax, (50, 46), (50, 43))
    _karrow(ax, (50, 35), (50, 32))
    _karrow(ax, (50, 24), (50, 20))
    _kbox(ax, 34, 11, 32, 8, "④ 分支执行结果出来", fc=C_GREY, ec=GREY, fs=8.8)
    _kbox(ax, 2, 11, 28, 8, "预测正确 → 分支退休\n后续陆续退休（白赚）", fc=C_EXEC, ec=GREEN, fs=8.2)
    _kbox(ax, 70, 11, 28, 8, "预测错误 → 冲刷\n一切推测状态", fc=C_WARN, ec=SECONDARY, fs=8.2)
    _karrow(ax, (34, 15), (30, 15), "正确", color=GREEN, fs=8, off=(0, 2.5))
    _karrow(ax, (66, 15), (70, 15), "错误", color=SECONDARY, fs=8, off=(0, 2.5))
    ax.text(50, 4, "关键：推测指令可以执行、可以写物理寄存器，但只有分支确认正确后才允许按序提交",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "3.13", "spec-exec", output_dir)


def _mispred_recovery(output_dir: Path | None) -> Path:
    """误预测恢复完整流程。"""
    fig, ax = _kcanvas(10.0, 5.6, 100, 68, "误预测恢复：前端冲刷 + 乱序状态回滚")
    cols = [
        (2, "① 检测与截断", C_ROB, PURPLE, [
            "分支单元执行完 → 标记 ROB 中该分支为误预测",
            "阻止其后所有指令退休（ROB 截断）",
        ]),
        (35, "② 恢复前端", C_FRONT, PRIMARY, [
            "冲刷 IF / 预解码 / 解码 / 重命名各级推测指令",
            "PC 设为正确目标地址（分支单元算出的真值）",
            "从正确地址重新取指（损失 5~10 周期）",
        ]),
        (68, "③ 恢复乱序状态", C_EXEC, GREEN, [
            "冲刷发射队列中比分支新的 $\\mu$op",
            "回滚 RAT：方案 A 遍历 ROB（慢）/ 方案 B 检查点 O(1)（快）",
            "恢复 MOB 中的推测加载 / 存储",
            "回滚 GHR、RAS 栈顶（用检查点）",
        ]),
    ]
    for x, head, fc, ec, items in cols:
        _kbox(ax, x, 58, 30, 7, head, fc=fc, ec=ec, fs=9.2, weight="bold")
        for i, t in enumerate(items):
            _kbox(ax, x, 47 - i * 10, 30, 8, t, fc="white", ec=ec, fs=7.7)
        for i in range(len(items) - 1):
            _karrow(ax, (x + 15, 47 - i * 10), (x + 15, 45 - i * 10))
    _karrow(ax, (32, 61.5), (35, 61.5))
    _karrow(ax, (65, 61.5), (68, 61.5))
    _kbox(ax, 2, 5, 96, 7, "总代价：10~20 周期（浅流水线，如 Apple）到 17~20 周期（Intel / AMD 深流水线）",
          fc=C_ISSUE, ec=ORANGE, fs=8.8)
    ax.text(50, 1.5, "RAT 检查点：重命名阶段分支经过时复制 RAT 快照；误预测时加载检查点，O(1) 恢复（代价：大量触发器）",
            ha="center", fontsize=7.9, color="#555555")
    return save(fig, "3.13", "mispred-recovery", output_dir)


def _spectre_v1(output_dir: Path | None) -> Path:
    """Spectre v1 边界检查绕过与缓存侧信道。"""
    fig, ax = _kcanvas(9.8, 4.8, 100, 58, "Spectre v1：猜错的分支留下了缓存痕迹")
    _kbox(ax, 2, 40, 29, 10, "① 训练：让 if (x < array1_size)\n几乎总是跳转", fc=C_FRONT, fs=8.3)
    _kbox(ax, 35, 40, 29, 10, "② 误训练后传入越界 x\n→ 预测跳转 → 推测执行", fc=C_ISSUE, ec=ORANGE, fs=8.3)
    _kbox(ax, 68, 40, 30, 10, "③ 推测读 array1[x] → y\n再读 array2[y*256] → 污染缓存", fc=C_EXEC, ec=GREEN, fs=8.3)
    _karrow(ax, (31, 45), (35, 45))
    _karrow(ax, (64, 45), (68, 45))
    _kbox(ax, 68, 20, 30, 10, "④ 推测被冲刷，寄存器回滚\n——但缓存痕迹留下", fc=C_ROB, ec=PURPLE, fs=8.3)
    _kbox(ax, 35, 20, 29, 10, "⑤ 计时探测 array2 哪个\n缓存行被加载 → 反推 y → 机密", fc=C_ISSUE, ec=ORANGE, fs=8.3)
    _kbox(ax, 2, 20, 29, 10, "根本原因：架构状态回滚了\n微架构状态（缓存/BTB/RAS）没回滚", fc=C_WARN, ec=SECONDARY, fs=8.0)
    _karrow(ax, (83, 40), (83, 30))
    _karrow(ax, (68, 25), (64, 25))
    _karrow(ax, (35, 25), (31, 25), "侧信道", color=SECONDARY, fs=7.8, off=(0, 2.5))
    ax.text(50, 5, "缓解：编译器插入序列化 / 屏障，或硬件隔离不同上下文的预测状态（IBPB / IBRS / Retpoline）",
            ha="center", fontsize=8.2, color="#333333")
    return save(fig, "3.13", "spectre-v1", output_dir)


def _branch_accuracy(output_dir: Path | None) -> Path:
    """不同分支类型的预测准确率与占比。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    labels = ["循环分支", "if-else 模式", "数据相关分支", "间接跳转（ITTAGE）", "函数返回（RAS）"]
    ranges = [(99, 99.8), (95, 99), (50, 80), (85, 98), (99, 99.8)]
    shares = ["20%", "30%", "10%", "5%", "35%"]
    colors = [GREEN, PRIMARY, SECONDARY, ORANGE, GREEN]
    y = np.arange(len(labels))
    for i, ((lo, hi), c) in enumerate(zip(ranges, colors)):
        ax.barh(i, hi - lo, left=lo, color=c, height=0.55)
        txt = ">99%" if lo == 99 else "%d~%d%%" % (lo, hi)
        ax.text(hi + 0.6, i, "%s（占比 %s）" % (txt, shares[i]), va="center", fontsize=8.5)
    ax.set_yticks(y, labels)
    ax.set_xlim(45, 112)
    ax.set_ylim(-1.1, 5.1)
    ax.set_xlabel("预测准确率 (%)")
    ax.set_title("不同分支类型的可预测性差异很大", fontsize=10)
    ax.axvline(95, color=GREY, ls="--", lw=1.0)
    ax.text(95, 4.75, "现代 CPU 总体 95~99.5%", ha="center", fontsize=8, color="#555555")
    ax.grid(True, axis="x", ls="--")
    ax.text(45.5, -0.95, "数据相关分支由输入数据决定，硬件学不到 → 用谓词执行（CSEL/cmov）把分支变成无分支选择",
            fontsize=8, color=SECONDARY)
    return save(fig, "3.13", "branch-accuracy", output_dir)


def _rename_deps(output_dir: Path | None) -> Path:
    """寄存器重命名前后的依赖图。"""
    fig, axes = panel_grid(2, width=5.2, height=4.4)
    for k, (title, items, fc, ec, show_extra) in enumerate([
        ("重命名前：WAW / WAR 伪依赖挡住并行",
         [(44, "I1  ADD R1, R2, R3  （写 R1）"), (32, "I2  SUB R4, R1, R5  （读 R1）"),
          (20, "I3  MUL R1, R6, R7  （写 R1）"), (8, "I4  ADD R8, R1, R9  （读 R1）")],
         C_FRONT, PRIMARY, False),
        ("重命名后：只剩真依赖，可并行的链分开",
         [(44, "I1  ADD P1, P2, P3"), (32, "I2  SUB P4, P1, P5"),
          (20, "I3  MUL P6, P7, P8"), (8, "I4  ADD P9, P6, P10")],
         C_EXEC, GREEN, True),
    ]):
        ax = axes[k]
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 56)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        for y, t in items:
            _kbox(ax, 26, y, 48, 8, t, fc=fc, ec=ec, fs=8.2)
        _karrow(ax, (26, 44), (26, 40), color=GREEN, rad=0.55)
        _karrow(ax, (26, 20), (26, 16), color=GREEN, rad=0.55)
        ax.text(12, 42, "RAW 真依赖" if not show_extra else "RAW 保留（P1）", ha="center", fontsize=7.6, color=GREEN)
        ax.text(12, 18, "RAW 真依赖" if not show_extra else "RAW 保留（P6）", ha="center", fontsize=7.6, color=GREEN)
        if not show_extra:
            _karrow(ax, (74, 48), (74, 24), color=SECONDARY, rad=-0.4, ls="--")
            _karrow(ax, (74, 36), (74, 24), color=SECONDARY, rad=-0.5, ls="--")
            ax.text(89, 39, "WAW 伪依赖", ha="center", fontsize=7.6, color=SECONDARY)
            ax.text(89, 28, "WAR 伪依赖", ha="center", fontsize=7.6, color=SECONDARY)
        else:
            ax.text(86, 34, "I1→I2 与 I3→I4\n两条链互不依赖\n可并行执行", ha="center", fontsize=7.8,
                    color=PRIMARY, linespacing=1.5)
        ax.text(50, 2.5, "架构寄存器 16~31 个，物理寄存器 200~400 个", ha="center", fontsize=8, color="#555555")
    return save(fig, "3.13", "rename-deps", output_dir)


def _tomasulo(output_dir: Path | None) -> Path:
    """Tomasulo：保留站、RAT 与 CDB 广播。"""
    fig, ax = _kcanvas(10.0, 5.2, 100, 62, "Tomasulo：保留站等操作数，CDB 广播结果")
    _kbox(ax, 2, 44, 15, 10, "指令流\n按程序顺序", fc=C_FRONT, fs=8.3)
    _kbox(ax, 20, 44, 18, 10, "发射 Issue\n分配 RS 条目\n重命名寄存器", fc=C_ISSUE, ec=ORANGE, fs=8.0)
    _kbox(ax, 2, 27, 15, 10, "RAT\n架构→物理", fc=C_ROB, ec=PURPLE, fs=8.0)
    _kbox(ax, 2, 10, 15, 10, "物理\n寄存器", fc=C_EXEC, ec=GREEN, fs=8.0)
    _kbox(ax, 43, 22, 24, 26, "保留站 RS\n\n条目 1：操作数就绪\n条目 2：等待 tag\n条目 3：等待 tag",
          fc=C_ISSUE, ec=ORANGE, fs=8.0)
    _kbox(ax, 70, 45, 22, 8, "功能单元：加减", fc=C_FRONT, fs=8.3)
    _kbox(ax, 70, 33, 22, 8, "功能单元：乘除", fc=C_FRONT, fs=8.3)
    _kbox(ax, 70, 21, 22, 8, "加载 / 存储单元", fc=C_FRONT, fs=8.3)
    _kbox(ax, 26, 4, 72, 8, "CDB 公共数据总线：结果广播给所有等待的指令", fc=C_EXEC, ec=GREEN, fs=8.6)
    _karrow(ax, (17, 49), (20, 49), "① 发射", off=(0, 2.5), fs=7.8)
    _karrow(ax, (29, 44), (9.5, 37), "查/写映射", fs=7.6, off=(-2, 2))
    _karrow(ax, (38, 49), (43, 40), "② 分配 RS", fs=7.8, off=(2, 1))
    _karrow(ax, (67, 44), (70, 49))
    _karrow(ax, (67, 36), (70, 37))
    _karrow(ax, (67, 28), (70, 25))
    _karrow(ax, (92, 49), (96, 49))
    _karrow(ax, (92, 37), (96, 37))
    _karrow(ax, (92, 25), (96, 25))
    ax.plot([96, 96], [49, 12], color=GREEN, lw=1.3)
    ax.text(98.2, 40, "③ 写回", rotation=90, fontsize=7.8, color=GREEN, va="center", ha="center")
    _karrow(ax, (55, 12), (55, 22), "④ 广播 + 唤醒", color=GREEN, fs=7.8, off=(8, 0))
    _karrow(ax, (26, 8), (12, 20), "写结果", color=GREEN, fs=7.8, off=(0, -2))
    ax.text(50, 0.8, "发射条件：RS 有空闲条目、RAT 有空闲物理寄存器、功能单元可用",
            ha="center", fontsize=7.9, color="#555555")
    return save(fig, "3.13", "tomasulo", output_dir)


def _rob_entry(output_dir: Path | None) -> Path:
    """ROB 条目字段与按序提交。"""
    fig, ax = _kcanvas(9.8, 4.8, 100, 64, "ROB：乱序完成，按程序顺序提交")
    x0 = 2
    widths = [8, 30, 20, 12, 24]
    xs = [x0]
    for w in widths[:-1]:
        xs.append(xs[-1] + w)
    headers = ["条目", "指令", "目的 / 旧物理寄存器", "状态", "结果 / 异常"]
    rows = [
        ["0", "I1  lw x5, 0(x10)", "x5 / P20", "完成", "无异常（可提交）"],
        ["1", "I2  add x6, x1, x2", "x6 / P5", "完成", "值就绪，等待提交"],
        ["2", "I3  add x7, x3, x4", "x7 / P6", "完成", "值就绪，等待提交"],
        ["3", "I4  add x8, x5, x9", "x8 / P7", "未完成", "等 P20"],
    ]
    total_w = sum(widths)
    ax.add_patch(Rectangle((x0, 46), total_w, 8, facecolor=C_FRONT, edgecolor=PRIMARY, lw=1.2))
    for x, w, h in zip(xs, widths, headers):
        ax.text(x + w / 2, 50, h, ha="center", va="center", fontsize=7.9)
    for r, row in enumerate(rows):
        y = 37 - r * 9
        fc = C_EXEC if r == 0 else (C_GREY if r == 3 else "white")
        ax.add_patch(Rectangle((x0, y), total_w, 8, facecolor=fc, edgecolor="#999999", lw=0.9))
        for x, w, val in zip(xs, widths, row):
            ax.text(x + w / 2, y + 4, val, ha="center", va="center", fontsize=7.8)
    ax.text(20, 57.5, "head（提交指针）↓ 指向最老的未提交条目", ha="center", fontsize=8.2, color=PRIMARY)
    ax.text(80, 57.5, "tail（分配指针）↓ 下一条新指令入队", ha="center", fontsize=8.2, color=SECONDARY)
    _karrow(ax, (20, 57), (20, 54), color=PRIMARY)
    _karrow(ax, (80, 57), (80, 54), color=SECONDARY)
    ax.text(50, 3.5, "算完 ≠ 生效：完成只标记状态；只有 ROB 头部且无异常才提交并回收旧物理寄存器；异常时清空后续条目",
            ha="center", fontsize=8.2, color="#333333")
    return save(fig, "3.13", "rob-entry", output_dir)


def _precise_exception(output_dir: Path | None) -> Path:
    """ROB 提交循环的三种情形。"""
    fig, ax = _kcanvas(9.6, 5.6, 100, 70, "按序提交循环：完成无异常 / 完成有异常 / 未完成")
    _kbox(ax, 36, 62, 28, 7, "观察 ROB 头部指令 i", fc=C_FRONT, fs=8.8)
    _karrow(ax, (50, 62), (50, 56))
    _kdiamond(ax, 50, 49, 13, 7, "已完成？")
    _karrow(ax, (63, 49), (72, 49))
    _kbox(ax, 72, 45, 26, 8, "等待，阻塞后续所有提交", fc=C_GREY, ec=GREY, fs=8.0)
    _karrow(ax, (85, 53), (65, 64), "下一拍再看", color=GREY, fs=7.6, ls="--", off=(0, 2))
    _karrow(ax, (50, 42), (50, 36))
    ax.text(52.5, 39, "是", fontsize=8, color="#333333")
    _kdiamond(ax, 50, 29, 13, 7, "有异常？")
    _karrow(ax, (37, 29), (30, 29))
    ax.text(33.5, 31.5, "无", fontsize=8, color="#333333")
    _kbox(ax, 2, 24, 28, 10, "提交 i 的结果，i 出列\n提交后回收物理寄存器", fc=C_EXEC, ec=GREEN, fs=8.2)
    _karrow(ax, (16, 34), (36, 65.5), "继续下一条", color=GREY, fs=7.6, ls="--", rad=0.0, off=(-8, 12))
    _karrow(ax, (63, 29), (70, 29))
    ax.text(66.5, 31.5, "有", fontsize=8, color="#333333")
    _kbox(ax, 70, 6, 28, 30,
          "停在异常\n\n保存 i 的 PC 到 EPC/mepc\nflush ROB 中比 i 年轻的指令：\n作废物理寄存器结果、\n回滚 RAT 检查点、回滚预测状态\n按异常向量跳转处理例程",
          fc=C_WARN, ec=SECONDARY, fs=7.5)
    _kbox(ax, 2, 4, 64, 12,
          "提交是唯一生效点：处理器对外状态 = 按程序顺序执行到 ROB 头部的状态；\n异常 / 中断都在指令边界报告 → 天然精确、可恢复",
          fc=C_ROB, ec=PURPLE, fs=8.2)
    return save(fig, "3.13", "precise-exception", output_dir)


def _ooo_stages(output_dir: Path | None) -> Path:
    """乱序 CPU 的九级流水线骨架。"""
    fig, ax = _kcanvas(10.2, 4.2, 100, 50, "现代乱序 CPU 的九级骨架：前端按序 → 发射队列 → 后端乱序")
    for x, w, fc, ec, label in [
        (1, 45, C_FRONT, PRIMARY, "前端（按序）"),
        (47, 22, C_ISSUE, ORANGE, "发射队列（乱序等待）"),
        (70, 29, C_EXEC, GREEN, "执行后端（乱序执行，按序提交）"),
    ]:
        ax.add_patch(FancyBboxPatch((x, 22), w, 21, boxstyle="round,pad=0,rounding_size=1.2",
                                    facecolor=fc, edgecolor=ec, lw=1.0, alpha=0.6, zorder=0))
        ax.text(x + w / 2, 45.5, label, ha="center", fontsize=8.6, color=ec, fontweight="bold")
    front = [(2.5, "取指\nIF"), (13.5, "预解码\nPreDec"), (24.5, "解码\nDec"), (35.5, "重命名\nRename")]
    for x, t in front:
        _kbox(ax, x, 26, 9.8, 10, t, fc="white", ec=PRIMARY, fs=7.6)
    for i in range(3):
        _karrow(ax, (front[i][0] + 9.8, 31), (front[i + 1][0], 31))
    _karrow(ax, (45.3, 31), (48, 32))
    _kbox(ax, 48, 27, 9.5, 10, "发射队列\nIssueQ", fc="white", ec=ORANGE, fs=7.2)
    _kbox(ax, 59, 27, 9.5, 10, "调度\nSchedule", fc="white", ec=ORANGE, fs=7.2)
    _karrow(ax, (57.5, 32), (59, 32))
    _karrow(ax, (68.5, 32), (71, 32))
    back = [(71, "执行\nEX"), (80, "写回\nWB"), (89, "提交\nCommit")]
    for x, t in back:
        _kbox(ax, x, 26, 8, 10, t, fc="white", ec=GREEN, fs=7.6)
    _karrow(ax, (79, 31), (80, 31))
    _karrow(ax, (88, 31), (89, 31))
    ax.text(23.5, 15, "按序取指、译码、重命名", ha="center", fontsize=8.4, color=PRIMARY)
    ax.text(58, 15, "乱序等待操作数就绪", ha="center", fontsize=8.4, color=ORANGE)
    ax.text(84.5, 15, "乱序执行，按序提交", ha="center", fontsize=8.4, color=GREEN)
    ax.text(50, 6, "典型深度：前端 4~6 级 + 后端 4~6 级；误预测损失前端深度 5~10 周期",
            ha="center", fontsize=8.3, color="#333333")
    return save(fig, "3.13", "ooo-stages", output_dir)


def _uop_cache(output_dir: Path | None) -> Path:
    """μop Cache 绕过重复解码。"""
    fig, ax = _kcanvas(9.4, 4.0, 100, 50, "$\\mu$op Cache：把解码结果存起来，循环时不再重复解码")
    _kbox(ax, 2, 30, 18, 11, "x86 指令流", fc=C_FRONT, fs=9)
    _kbox(ax, 28, 36, 36, 10, "解码器\n变长指令，复杂、功耗高", fc=C_ISSUE, ec=ORANGE, fs=8.4)
    _kbox(ax, 28, 16, 36, 10, "$\\mu$op Cache\nIntel 1.5K~2.25K / AMD 4K~6.75K", fc=C_EXEC, ec=GREEN, fs=8.2)
    _kbox(ax, 72, 26, 26, 10, "微操作 $\\mu$ops\n送往后端执行", fc=C_FRONT, fs=8.8)
    _karrow(ax, (20, 37), (28, 41))
    _karrow(ax, (20, 34), (28, 21), color=GREEN)
    _karrow(ax, (64, 41), (72, 33))
    _karrow(ax, (64, 21), (72, 29), color=GREEN)
    ax.text(50, 7, "代码驻留（如循环）时命中 $\\mu$op Cache：IF / Dec 可以关闭，省功耗并提高带宽",
            ha="center", fontsize=8.4, color="#333333")
    ax.text(50, 2.5, "问题：x86_64 变长指令解码复杂、功耗高、每周期解码条数有限 → 缓存解码后的微操作",
            ha="center", fontsize=8.2, color="#555555")
    return save(fig, "3.13", "uop-cache", output_dir)


def _x86_decode(output_dir: Path | None) -> Path:
    """x86 变长指令编码格式与复杂指令拆分。"""
    fig, axes = panel_grid(2, width=5.2, height=4.0)
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")
    ax.set_title("x86_64 指令格式：变长 1~15 字节", fontsize=10)
    segs = [("前缀", 20, "可选 1~4B"), ("操作码", 18, "1~3B"), ("ModR/M", 10, "0~1B"),
            ("SIB", 10, "0~1B"), ("偏移量", 18, "0/1/2/4B"), ("立即数", 16, "0/1/2/4B")]
    x = 4
    colors = [C_FRONT, C_ISSUE, C_EXEC, C_ROB, C_FRONT, C_ISSUE]
    for (name, w, note), fc in zip(segs, colors):
        ax.add_patch(Rectangle((x, 30), w, 10, facecolor=fc, edgecolor="#555555", lw=1.0))
        ax.text(x + w / 2, 35, name, ha="center", va="center", fontsize=7.0)
        ax.text(x + w / 2, 27.5, note, ha="center", va="center", fontsize=6.2, color="#555555")
        x += w
    ax.annotate("", xy=(4, 22), xytext=(96, 22), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.text(50, 19, "总长度 1~15 字节，边界不固定", ha="center", fontsize=8.2, color=PRIMARY)
    _kbox(ax, 8, 8, 84, 8, "必须先预解码才能找到下一条指令边界", fc=C_ISSUE, ec=ORANGE, fs=8.6)
    ax.text(50, 2.5, "对照 AArch64：定长 4 字节，16 字节必含 4 条指令", ha="center", fontsize=8.0, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")
    ax.set_title("一条 x86 指令 → 若干 μop", fontsize=10)
    rows = [
        ("ADD reg, reg", "1 $\\mu$op"),
        ("ADD [mem], reg", "2 $\\mu$ops（加载 + 运算 + 存储）"),
        ("REP MOVS", "多次迭代，每次 2 $\\mu$ops"),
        ("DIV reg", "多个 $\\mu$ops（微码序列）"),
    ]
    for i, (src, dst) in enumerate(rows):
        y = 41 - i * 10
        _kbox(ax, 2, y, 30, 7.5, src, fc=C_FRONT, fs=8.0)
        _karrow(ax, (32, y + 3.75), (38, y + 3.75))
        _kbox(ax, 38, y, 60, 7.5, dst, fc=C_EXEC, ec=GREEN, fs=7.9)
    ax.text(50, 2.5, "复杂指令由微码引擎拆成多个 μop；微码补丁可修复硬件错误", ha="center", fontsize=8.0, color="#555555")
    return save(fig, "3.13", "x86-decode", output_dir)


def _exec_latency(output_dir: Path | None) -> Path:
    """执行单元延迟数量级条形图（数值取自正文 7.2 表）。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    ops = [
        ("整数加法", 1, 1, PRIMARY),
        ("整数乘法", 3, 4, PRIMARY),
        ("整数除法", 10, 40, PRIMARY),
        ("浮点加法", 3, 4, GREEN),
        ("浮点乘法", 4, 5, GREEN),
        ("浮点除法", 10, 20, GREEN),
        ("加载（L1 命中）", 4, 5, ORANGE),
        ("加载（L2 命中）", 12, 15, ORANGE),
        ("加载（L3 命中）", 30, 50, ORANGE),
        ("加载（内存）", 100, 300, SECONDARY),
    ]
    for i, (name, lo, hi, c) in enumerate(ops):
        if lo == hi:
            ax.plot([lo], [i], "o", color=c, ms=7)
            ax.text(lo * 1.25, i, "1 周期", va="center", fontsize=8.5)
        else:
            ax.barh(i, hi - lo, left=lo, color=c, height=0.55, alpha=0.85)
            ax.text(hi * 1.12, i, "%d~%d 周期" % (lo, hi), va="center", fontsize=8.3)
    ax.set_yticks(np.arange(len(ops)), [o[0] for o in ops])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(0.7, 1200)
    ax.set_xlabel("延迟（周期，对数刻度）")
    ax.set_title("不同操作的执行延迟差几个数量级", fontsize=10)
    ax.grid(True, axis="x", which="both", ls="--")
    ax.text(0.02, 0.03, "延迟决定依赖链要等多久；吞吐量决定每周期能做几条", transform=ax.transAxes,
            fontsize=8, color="#555555")
    return save(fig, "3.13", "exec-latency", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pipeline(output_dir),
        _rob_timeline(output_dir),
        _isa_microarch(output_dir),
        _issue_limits(output_dir),
        _branch_cost(output_dir),
        _branch_hierarchy(output_dir),
        _branch_2bit(output_dir),
        _bht_lookup(output_dir),
        _ghr_pht_gshare(output_dir),
        _tournament_21264(output_dir),
        _tage_structure(output_dir),
        _tage_flow(output_dir),
        _perceptron(output_dir),
        _btb_structure(output_dir),
        _x86_predecode(output_dir),
        _ras_stack(output_dir),
        _ittage(output_dir),
        _spec_exec(output_dir),
        _mispred_recovery(output_dir),
        _spectre_v1(output_dir),
        _branch_accuracy(output_dir),
        _rename_deps(output_dir),
        _tomasulo(output_dir),
        _rob_entry(output_dir),
        _precise_exception(output_dir),
        _ooo_stages(output_dir),
        _uop_cache(output_dir),
        _x86_decode(output_dir),
        _exec_latency(output_dir),
    ]
