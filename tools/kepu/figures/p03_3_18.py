"""3.18 异常、中断与中断控制器：入口动作、控制器拓扑与 NVIC 时序。"""

from pathlib import Path

from common import OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["3.18"]

ENTRY = r"""
digraph entry {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_arm {
    label="ARMv8-A：从 EL0 陷入 EL1";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    a0 [label="异常 / IRQ 发生", fillcolor="#FFF4E0", color="#D55E00"];
    a1 [label="PSTATE→SPSR_EL1\nPC→ELR_EL1\n原因→ESR_EL1"];
    a2 [label="切换 EL、SP_EL1\n屏蔽 DAIF"];
    a3 [label="取向量\nVBAR_EL1 + 偏移", fillcolor="#E8F5EE", color="#009E73"];
    a0 -> a1 -> a2 -> a3;
  }

  subgraph cluster_rv {
    label="RISC-V：U/S → M/S";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="异常 / 中断发生", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="PC→mepc\ncause→mcause\ntval→mtval"];
    r2 [label="MPP←当前模式\nMPIE←MIE"];
    r3 [label="取向量\nmtvec", fillcolor="#E8F5EE", color="#009E73"];
    r0 -> r1 -> r2 -> r3;
  }

  subgraph cluster_m {
    label="Cortex-M：硬件自动压栈";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    m0 [label="异常 / IRQ 发生", fillcolor="#FFF4E0", color="#D55E00"];
    m1 [label="压栈 8 字\nxPSR/PC/LR/R12/R3–R0"];
    m2 [label="生成 EXC_RETURN\n更新 IPSR"];
    m3 [label="取向量\nVTOR + 4×异常号", fillcolor="#E8F5EE", color="#009E73"];
    m0 -> m1 -> m2 -> m3;
  }
}
"""

CONTROLLERS = r"""
digraph controllers {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_gic {
    label="ARM GICv3";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    g0 [label="外设\nSPI 32–1019", fillcolor="#FFF4E0", color="#D55E00"];
    g1 [label="Distributor\n优先级 / 分组 / 路由"];
    g2 [label="Redistributor\nPPI 16–31 / SGI 0–15 / LPI"];
    g3 [label="CPU 接口 ICC_*\nACK / EOI / DIR", fillcolor="#E8F5EE", color="#009E73"];
    g4 [label="CPU 核", fillcolor="#F5E6F0", color="#CC79A7"];
    g0 -> g1 -> g2 -> g3 -> g4;
  }

  subgraph cluster_rv {
    label="RISC-V PLIC + CLINT";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="外设中断源", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="PLIC\ngateway / 优先级 / 阈值"];
    r2 [label="claim / complete\nMMIO 寄存器", fillcolor="#E8F5EE", color="#009E73"];
    r3 [label="CPU 核", fillcolor="#F5E6F0", color="#CC79A7"];
    c0 [label="CLINT\nmsip / mtimecmp / mtime", fillcolor="#FFF4E0", color="#D55E00"];
    r0 -> r1 -> r2 -> r3;
    c0 -> r3 [style=dashed, label="定时器 / IPI"];
  }

  subgraph cluster_nvic {
    label="Cortex-M NVIC";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    n0 [label="外设 / SysTick\nIRQ 0–N", fillcolor="#FFF4E0", color="#D55E00"];
    n1 [label="NVIC\nenable / pending / priority"];
    n2 [label="异常号\nIPSR / EXC_RETURN", fillcolor="#E8F5EE", color="#009E73"];
    n3 [label="CPU 核", fillcolor="#F5E6F0", color="#CC79A7"];
    n0 -> n1 -> n2 -> n3;
  }
}
"""


def _nvic_timeline(output_dir: Path | None) -> Path:
    """Cortex-M 的尾链与迟到中断时间线。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.4))

    colors = {
        "stack": "#FFF4E0",
        "isr": "#E8F5EE",
        "tail": "#F5E6F0",
        "idle": "#F2F2F2",
    }

    def panel(ax, title, rows, note):
        ax.set_title(title, fontsize=11, color="#333333", pad=8)
        ax.set_xlim(0, 16.5)
        ax.set_ylim(-0.7, len(rows) + 0.1)
        ax.axis("off")
        for x in range(0, 17):
            ax.plot([x, x], [-0.35, len(rows) - 0.25], color="#e8e8e8", linewidth=0.5, zorder=0)
        ax.text(0, -0.55, "周期 →", fontsize=8, color=OKABE_ITO["grey"])
        for idx, (label, blocks) in enumerate(rows):
            y = len(rows) - 1 - idx
            ax.text(-0.2, y + 0.5, label, ha="right", va="center", fontsize=9)
            for start, span, kind, text in blocks:
                ax.add_patch(
                    Rectangle(
                        (start, y), span, 0.85,
                        facecolor=colors[kind], edgecolor="#666666", linewidth=0.8, zorder=2,
                    )
                )
                ax.text(start + span / 2, y + 0.42, text, ha="center", va="center",
                        fontsize=8, zorder=3)
        ax.text(0.2, -0.72, note, fontsize=8.5, color="#555555", ha="left")

    panel(
        axes[0],
        "(a) 尾链：连续异常省去重复压栈/出栈",
        [
            ("IRQ A", [(1, 2, "stack", "pending"), (3, 5, "isr", "ISR A"), (8, 1, "tail", "尾链")]),
            ("IRQ B", [(8.5, 3, "isr", "ISR B")]),
            ("CPU", [(0, 3, "stack", "压栈"), (3, 5, "isr", "执行 A"), (8, 1, "tail", "切换"),
                     (9, 3, "isr", "执行 B")]),
        ],
        "B 在 A 处理期间挂起；A 返回时直接取 B 向量，典型尾链约 6 周期，而不是完整 12 周期出入栈。",
    )

    panel(
        axes[1],
        "(b) 迟到中断：压栈期间到达的更高优先级请求",
        [
            ("IRQ A", [(1, 8, "isr", "挂起 / 等待"), (8, 4, "isr", "ISR A")]),
            ("IRQ B", [(2, 2, "stack", "高优先级到达"), (4, 3, "isr", "ISR B")]),
            ("CPU", [(0, 3, "stack", "为 A 压栈"), (3, 1, "tail", "改取 B"),
                     (4, 3, "isr", "执行 B"), (7, 1, "tail", "尾链"), (8, 4, "isr", "执行 A")]),
        ],
        "B 在 A 的压栈阶段到达；压栈完成后先取 B 的向量，B 结束后再尾链到 A。",
    )

    fig.tight_layout()
    return save_svg(fig, "3.18", "nvic-timeline", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.18）：同步/异步、向量表、生命周期、嵌套、栈帧与延迟
# ---------------------------------------------------------------------------

import numpy as np

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PRIMARY,
    PURPLE,
    SKY,
    YELLOW,
    bitfield,
    panel_grid,
    save,
    timing,
)


def _exc_sync_async(output_dir: Path | None) -> Path:
    """同步异常绑定某条指令，异步中断只在指令边界采样（五级流水线示意）。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(2, width=5.1, height=3.5)
    stages = ["IF", "ID", "EX", "MEM", "WB"]

    def draw(ax, mode, title):
        ax.set_title(title, fontsize=10, pad=8)
        ax.set_xlim(-0.7, 11.0)
        ax.set_ylim(-0.85, 5.0)
        ax.axis("off")
        for t in range(0, 9):
            ax.plot([t, t], [-0.25, 3.95], color="#e8e8e8", lw=0.5, zorder=0)
        ax.text(0, -0.62, "周期（每格 1 拍）", fontsize=8.5, color=GREY)
        for i in range(4):
            y = 3 - i
            ax.text(-0.15, y + 0.38, "I%d" % (i + 1), ha="right", va="center", fontsize=9.5)
            for s, st in enumerate(stages):
                x = i + s
                face, edge = "#EAF2F8", "#666666"
                label = st
                if mode == "sync" and i == 2 and s == 2:
                    face, edge, label = "#FDE0C5", ORANGE, "异常"
                ax.add_patch(Rectangle((x, y), 1, 0.75, facecolor=face, edgecolor=edge, lw=0.8, zorder=2))
                ax.text(x + 0.5, y + 0.375, label, ha="center", va="center", fontsize=7.5, zorder=3)
        if mode == "sync":
            flush_rows = [(2, 3, 4), (3, 0, 4)]
            line_x = 4
            line_label = "I3 在 EX 报告异常"
            note = "I1、I2 完成\nI3 未生效\nELR -> I3\n可重试同一条"
        else:
            flush_rows = [(3, 0, 4)]
            line_x = 7
            line_label = "指令边界采样"
            note = "IRQ 在 t=7\n边界采样\nI1-I3 完成\nELR -> I4"
        for i, s0, s1 in flush_rows:
            y = 3 - i
            for s in range(s0, s1 + 1):
                x = i + s
                ax.add_patch(Rectangle((x, y), 1, 0.75, facecolor="#FFFFFF", edgecolor=GREY, lw=0.8,
                                       hatch="///", alpha=0.82, zorder=4))
        ax.axvline(line_x, color=ORANGE, ls="--", lw=1.2, zorder=1)
        ax.text(line_x, 4.15, line_label, ha="center", fontsize=8.2, color=ORANGE)
        if mode == "async":
            ax.annotate("", xy=(4.2, 3.98), xytext=(4.2, 4.38),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
            ax.text(4.2, 4.45, "IRQ 到来", ha="center", fontsize=8.2, color=SECONDARY)
        ax.text(8.25, 1.7, note, fontsize=8.0, color="#333333", va="center", ha="center",
                bbox=dict(boxstyle="round,pad=0.35", fc="#F7F7F7", ec="#CCCCCC", lw=0.6))

    draw(axes[0], "sync", "(a) 同步异常：绑定 I3 这条指令")
    draw(axes[1], "async", "(b) 异步中断：只在指令边界采样")
    return save(fig, "3.18", "exc-sync-async", output_dir)


def _armv8_vbar_map(output_dir: Path | None) -> Path:
    """ARMv8-A 向量表偏移与硬件最小现场保存。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    entries = [
        ("0x000", "Current EL, SP0：同步异常"),
        ("0x080", "Current EL, SP0：IRQ / FIQ"),
        ("0x200", "Current EL, SPx：同步异常"),
        ("0x280", "Current EL, SPx：IRQ / FIQ"),
        ("0x400", "Lower EL, AArch64：同步异常"),
        ("0x480", "Lower EL, AArch64：IRQ（本例 EL0）"),
        ("0x600", "Lower EL, AArch32：同步异常"),
        ("0x680", "Lower EL, AArch32：IRQ / FIQ"),
    ]
    ax.set_xlim(-1.3, 10.2)
    ax.set_ylim(-0.7, 7.6)
    ax.axis("off")
    for idx, (off, desc) in enumerate(entries):
        y = 7 - idx
        hi = off == "0x480"
        ax.add_patch(Rectangle((0, y - 0.3), 1.1, 0.62, facecolor="#FDE0C5" if hi else "#EAF2F8",
                               edgecolor=ORANGE if hi else PRIMARY, lw=1.8 if hi else 1.1))
        ax.text(0.55, y + 0.01, off, ha="center", va="center", fontsize=9.5, family="monospace",
                color=ORANGE if hi else "#222222")
        ax.text(1.28, y + 0.01, desc, ha="left", va="center", fontsize=9.2,
                color=ORANGE if hi else "#333333")
    ax.text(0.0, 7.42, "偏移", fontsize=9, color=GREY)
    ax.text(1.28, 7.42, "入口用途", fontsize=9, color=GREY)
    info = (
        "每槽 0x80 字节\n= 128 字节 = 32 条指令\n\n"
        "硬件入口动作（EL0 -> EL1）\n"
        "PSTATE -> SPSR_EL1\n"
        "PC -> ELR_EL1\n"
        "原因 -> ESR_EL1\n"
        "切到 EL1，选择 SP_EL1\n"
        "DAIF.I = 1，屏蔽同级 IRQ\n"
        "再跳到 VBAR_EL1 + 0x480"
    )
    ax.text(5.6, 3.3, info, fontsize=8.6, va="center", ha="left",
            bbox=dict(boxstyle="round,pad=0.45", fc="#F7F7F7", ec="#CCCCCC", lw=0.7))
    ax.set_title("ARMv8-A 向量表：VBAR_EL1 加偏移决定入口", fontsize=10.5)
    return save(fig, "3.18", "armv8-vbar-map", output_dir)


def _gic_lifecycle(output_dir: Path | None) -> Path:
    """GICv3 中断生命周期状态机：ACK / EOI / DIR 触发的转换。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(-0.95, 6.0)
    ax.axis("off")

    def state(cx, cy, text, face, edge):
        ax.add_patch(FancyBboxPatch((cx - 1.05, cy - 0.42), 2.1, 0.84,
                                    boxstyle="round,pad=0.04,rounding_size=0.16",
                                    facecolor=face, edgecolor=edge, lw=1.5, zorder=3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=10, zorder=4)

    state(1.7, 3.1, "inactive", "#F2F2F2", GREY)
    state(4.8, 5.0, "pending", "#FFF4E0", ORANGE)
    state(4.8, 1.2, "active", "#E8F5EE", GREEN)
    state(8.3, 3.1, "active and\npending", "#F5E6F0", PURPLE)

    def edge(p0, p1, rad, color, label, lx, ly, ha="center", fs=8.4):
        ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle="arc3,rad=%s" % rad, arrowstyle="-|>",
                                     mutation_scale=12, color=color, lw=1.3, zorder=2))
        ax.text(lx, ly, label, fontsize=fs, color=color, ha=ha, va="center", zorder=5)

    edge((2.6, 3.5), (3.95, 4.65), -0.18, ORANGE, "外设置位", 2.45, 4.55, ha="right")
    edge((4.25, 4.55), (2.75, 3.25), 0.18, GREY, "撤销 / 清 pending", 0.75, 3.78, ha="left")
    edge((4.8, 4.55), (4.8, 1.65), 0.0, PRIMARY, "读 IAR（ACK）\npending -> active", 4.95, 3.1, ha="left")
    edge((5.85, 1.05), (7.25, 2.7), -0.15, ORANGE, "处理中再次置位", 6.5, 0.7, ha="left")
    edge((7.35, 3.45), (5.9, 1.45), -0.15, GREY, "外设撤销", 7.35, 2.15, ha="left")
    edge((7.8, 3.55), (5.9, 4.65), -0.15, GREEN, "写 DIR（清 active）", 7.35, 4.55, ha="left")
    edge((3.75, 1.05), (2.75, 2.75), 0.18, GREEN, "EOI + DIR 完成\n-> inactive", 1.25, 1.75, ha="left")
    ax.text(0.2, -0.55,
            "EOI（写 ICC_EOIR1_EL1）只降低运行优先级、允许高优先级抢占，不改变 pending/active 状态；\n"
            "DIR（写 ICC_DIR_EL1）才清除 active。两者分开，可在已降优先级但 ISR 未收尾的窗口里阻止同一中断重入。",
            fontsize=8.5, color="#333333", va="center")
    ax.set_title("GICv3 中断生命周期：pending / active 状态机", fontsize=10.5)
    return save(fig, "3.18", "gic-lifecycle", output_dir)


def _plic_claim_flow(output_dir: Path | None) -> Path:
    """RISC-V PLIC：gateway 去重 -> 仲裁 -> claim -> ISR -> complete。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.6)
    rows = [
        {"name": "source 请求", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.0, 0), (1.0, 7.8, 1), (7.8, 8.8, 0)]},
        {"name": "gateway 输出", "kind": "levels", "color": GREEN,
         "levels": [(0, 1.0, 0), (1.0, 8.4, 1), (8.4, 8.8, 0)]},
        {"name": "PLIC -> CPU", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 3.0, 0), (3.0, 4.2, 1), (4.2, 8.8, 0)],
         "xlabel": "时间（示例：priority = 5，threshold = 3）"},
    ]
    timing(
        ax, rows, t_max=8.8,
        marks=[(3.0, "仲裁通过"), (4.2, "claim 读号"), (7.4, "complete 归还")],
        phases=[(0, 1.5, "gateway 去重"), (1.5, 3.0, "仲裁"), (3.0, 4.2, "送达"),
                (4.2, 7.4, "ISR 处理"), (7.4, 8.6, "归还")],
    )
    ax.set_title("RISC-V PLIC：只有 priority > threshold 才送达 CPU", fontsize=10, pad=18)
    return save(fig, "3.18", "plic-claim-flow", output_dir)


def _gpio_irq_walk(output_dir: Path | None) -> Path:
    """走一遍：一次 GPIO 按键中断从外设到 ERET 的完整路径。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    def box(cx, cy, text, face="#EAF2F8", edge=PRIMARY):
        ax.add_patch(FancyBboxPatch((cx - 0.8, cy - 0.72), 1.6, 1.44,
                                    boxstyle="round,pad=0.04,rounding_size=0.12",
                                    facecolor=face, edgecolor=edge, lw=1.3, zorder=2))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=7.8, zorder=3)

    def arr(p0, p1):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11,
                                     color=GREY, lw=1.2, zorder=1))

    top_y, bot_y = 3.38, 0.95
    xs = [0.95, 3.0, 5.05, 7.1, 9.15]
    box(xs[0], top_y, "1 GPIO 按键\n下降沿置位\npending", "#FFF4E0", ORANGE)
    box(xs[1], top_y, "2 Distributor\n比较优先级\n选目标核")
    box(xs[2], top_y, "3 Redistributor\n转发目标核\n拉高 IRQ")
    box(xs[3], top_y, "4 CPU 采样\n指令边界检查\nPSTATE.I = 0")
    box(xs[4], top_y, "5 硬件入口\n存 PSTATE/PC\n切 EL1，屏蔽 IRQ\n跳 VBAR+0x480", "#E8F5EE", GREEN)
    box(xs[4], bot_y, "6 读 IAR\nICC_IAR1_EL1\n得 INTID\npending -> active", "#F5E6F0", PURPLE)
    box(xs[3], bot_y, "7 执行 ISR\n清 GPIO pending\n处理按键")
    box(xs[2], bot_y, "8 写 EOI\nICC_EOIR1_EL1\n降优先级", "#F5E6F0", PURPLE)
    box(xs[1], bot_y, "9 写 DIR\nICC_DIR_EL1\nactive -> inactive", "#F5E6F0", PURPLE)
    box(xs[0], bot_y, "10 恢复寄存器\nERET 返回", "#E8F5EE", GREEN)
    for i in range(4):
        arr((xs[i] + 0.86, top_y), (xs[i + 1] - 0.86, top_y))
        arr((xs[i + 1] - 0.86, bot_y), (xs[i] + 0.86, bot_y))
    arr((xs[4], top_y - 0.76), (xs[4], bot_y + 0.76))
    ax.text(0.15, 4.28, "硬件：外设 -> 控制器 -> 入口", fontsize=9, color=PRIMARY)
    ax.text(0.15, 2.02, "软件：读中断号 -> ISR -> 结束返回", fontsize=9, color=GREEN)
    ax.set_title("走一遍：一次 GPIO 按键中断（ARM GICv3）", fontsize=10.5)
    return save(fig, "3.18", "gpio-irq-walk", output_dir)


def _priority_group_bitfield(output_dir: Path | None) -> Path:
    """优先级分组：8 位字段切成抢占位与子优先级位，数值越小越高。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    bitfield(ax, [{"name": "抢占", "hi": 7, "lo": 4, "color": PRIMARY},
                  {"name": "子优先级", "hi": 3, "lo": 0, "color": SKY}],
             width=8, y=1.7, h=0.72, row_label="分组 A", bit_ticks=False)
    bitfield(ax, [{"name": "抢占", "hi": 7, "lo": 6, "color": PRIMARY},
                  {"name": "子优先级", "hi": 5, "lo": 0, "color": SKY}],
             width=8, y=0.25, h=0.72, row_label="分组 B", bit_ticks=False)
    ax.set_xlim(-2.2, 15.2)
    ax.set_ylim(-0.75, 3.1)
    ax.axis("off")
    ax.text(0.0, 2.55, "bit 7", fontsize=7.5, color=GREY)
    ax.text(7.4, 2.55, "bit 0", fontsize=7.5, color=GREY)
    ax.text(8.9, 2.45,
            "8 位优先级字段（NVIC_IPR / GIC 类似）\n"
            "高位的抢占位决定能否打断别人；\n"
            "低位子优先级只在同时挂起时排队。",
            fontsize=8.4, va="top", ha="left")
    ax.text(8.9, 1.15,
            "数值越小，优先级越高：\n"
            "0x40（抢占 4）高于 0x80（抢占 8）\n"
            "抢占位相同时不能互相抢占，\n"
            "子优先级只决定谁先执行。",
            fontsize=8.4, va="top", ha="left")
    ax.set_title("优先级分组：8 位字段切成抢占位与子优先级位", fontsize=10.5)
    return save(fig, "3.18", "priority-group-bitfield", output_dir)


def _nvic_nesting_timeline(output_dir: Path | None) -> Path:
    """Cortex-M 嵌套：B（0x40）抢占 A（0x80），尾链回 A 再出栈。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.8, height=3.9)
    colors = {"thread": "#F2F2F2", "idle": "#FAFAFA", "isr": "#E8F5EE",
              "wait": "#F5E6F0", "stack": "#FFF4E0", "tail": "#F5E6F0"}
    rows = [
        ("线程", [(0, 1, "thread", "运行"), (1, 14, "idle", "被抢占")]),
        ("ISR A (0x80)", [(2, 6, "isr", "ISR A 执行"), (6, 11, "wait", "挂起"), (11, 13, "isr", "继续执行 A")]),
        ("ISR B (0x40)", [(6, 7, "wait", "等待"), (7, 10, "isr", "ISR B 执行")]),
        ("硬件 / 栈", [(1, 2, "stack", "压栈"), (6, 7, "stack", "再压栈"),
                       (10, 11, "tail", "尾链"), (13, 14, "stack", "出栈")]),
    ]
    ax.set_xlim(0, 14.6)
    ax.set_ylim(-1.15, 4.35)
    ax.axis("off")
    for x in range(0, 15):
        ax.plot([x, x], [-0.3, 4.0], color="#e8e8e8", lw=0.5, zorder=0)
    ax.text(0, -0.62, "周期（示意）", fontsize=8.5, color=GREY)
    for idx, (label, blocks) in enumerate(rows):
        y = 3 - idx
        ax.text(-0.15, y + 0.41, label, ha="right", va="center", fontsize=9.5)
        for start, end, kind, text in blocks:
            ax.add_patch(Rectangle((start, y), end - start, 0.82, facecolor=colors[kind],
                                   edgecolor="#666666", lw=0.8, zorder=2))
            ax.text((start + end) / 2, y + 0.41, text, ha="center", va="center", fontsize=8.2, zorder=3)
    ax.axvline(6, color=ORANGE, ls="--", lw=1.2, zorder=4)
    ax.text(5.85, 4.12, "B（0x40）到来，抢占 A", ha="right", fontsize=8.5, color=ORANGE)
    ax.axvline(10, color=GREEN, ls=":", lw=1.1, zorder=4)
    ax.text(10, 4.12, "B 结束", ha="center", fontsize=8.5, color=GREEN)
    ax.text(0.1, -1.0,
            "抢占条件：B 的抢占优先级更高且未被屏蔽；B 结束时 A 的现场仍在栈上，尾链直接恢复 A，不再重复压栈/出栈。",
            fontsize=8.4, color="#333333")
    ax.set_title("Cortex-M 嵌套：ISR B（0x40）抢占 ISR A（0x80）", fontsize=10.5)
    return save(fig, "3.18", "nvic-nesting-timeline", output_dir)


def _basepri_mask(output_dir: Path | None) -> Path:
    """全局关中断（PRIMASK）与阈值屏蔽（BASEPRI）对比。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(2, ncols=1, width=7.4, height=2.2)

    def frame(ax, title):
        ax.set_title(title, fontsize=10, pad=6)
        ax.set_xlim(-8, 262)
        ax.set_ylim(-1.0, 1.95)
        ax.axis("off")
        ax.annotate("", xy=(10, 1.55), xytext=(250, 1.55),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1))
        ax.text(130, 1.72, "优先级数值越小，优先级越高", ha="center", fontsize=8.3, color=GREY)
        ax.text(0, -0.18, "0x00", ha="center", fontsize=8, color=GREY)
        for v in (0x40, 0x80, 0xC0):
            ax.text(v, -0.18, hex(v), ha="center", fontsize=8, color=GREY)
        ax.text(255, -0.18, "0xFF", ha="center", fontsize=8, color=GREY)

    ax = axes[0]
    frame(ax, "(a) 全局关中断：PRIMASK = 1")
    ax.add_patch(Rectangle((0, 0), 255, 0.38, facecolor="#FBE3E3", edgecolor=GREY, lw=0.8))
    for v in (0x40, 0x80, 0xC0):
        ax.plot([v], [0.38], "v", color=SECONDARY, ms=7)
        ax.text(v, 0.62, hex(v) + " 被挡", ha="center", va="bottom", fontsize=8.4, color=SECONDARY)
    ax.text(128, -0.62, "所有可屏蔽中断一律挡住（NMI / HardFault 除外）",
            ha="center", fontsize=8.5, color="#333333")

    ax = axes[1]
    frame(ax, "(b) 阈值屏蔽：BASEPRI = 0x60（只挡住 0x60 及更低优先级）")
    ax.add_patch(Rectangle((0, 0), 0x60, 0.38, facecolor="#DDF2E6", edgecolor="none"))
    ax.add_patch(Rectangle((0x60, 0), 255 - 0x60, 0.38, facecolor="#E8E8E8", edgecolor=GREY, lw=0.8))
    ax.plot([0x60, 0x60], [-0.05, 0.8], color=ORANGE, ls="--", lw=1.2)
    ax.text(0x60, 1.05, "BASEPRI = 0x60", ha="center", fontsize=8.4, color=ORANGE)
    ax.plot([0x40], [0.38], "^", color=GREEN, ms=7)
    ax.text(0x40, 0.62, "0x40 可响应", ha="center", va="bottom", fontsize=8.4, color=GREEN)
    for v in (0x80, 0xC0):
        ax.plot([v], [0.38], "v", color=SECONDARY, ms=7)
        ax.text(v, 0.62, hex(v) + " 被屏蔽", ha="center", va="bottom", fontsize=8.4, color=SECONDARY)
    ax.text(128, -0.62, "临界区只挡住 0x60 及更低优先级；0x40 仍能打断，高优先级不被拖住",
            ha="center", fontsize=8.5, color="#333333")
    return save(fig, "3.18", "basepri-mask", output_dir)


def _stack_frame(output_dir: Path | None) -> Path:
    """Cortex-M 异常栈帧：硬件自动压栈 8 字 + 软件保存区。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=7.2, height=4.8)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(-0.2, 9.0)
    ax.axis("off")

    def slot(y, name):
        ax.add_patch(Rectangle((2.6, y), 2.6, 0.66, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.1, zorder=2))
        ax.text(2.45, y + 0.33, name, ha="right", va="center", fontsize=9.5, zorder=3)

    for i, name in enumerate(["R0", "R1", "R2", "R3", "R12", "LR", "PC", "xPSR"]):
        slot(1.55 + i * 0.68, name)
    ax.add_patch(Rectangle((2.6, 7.1), 2.6, 0.9, facecolor="#F2F2F2", edgecolor=GREY, lw=1.0, ls="--"))
    ax.text(3.9, 7.55, "线程栈原有内容", ha="center", va="center", fontsize=8.8, color="#555555")
    ax.add_patch(Rectangle((2.6, 0.78), 2.6, 0.62, facecolor="#F5E6F0", edgecolor=PURPLE, lw=1.1, ls="--"))
    ax.text(3.9, 1.09, "R4-R11 等（软件按需压栈）", ha="center", va="center", fontsize=8.0, color="#333333")
    ax.add_patch(Rectangle((2.6, 0.05), 2.6, 0.62, facecolor="#F5E6F0", edgecolor=PURPLE, lw=1.1, ls="--"))
    ax.text(3.9, 0.36, "S0-S15/FPSCR（惰性，可选）", ha="center", va="center", fontsize=8.0, color="#333333")

    ax.annotate("", xy=(1.0, 0.1), xytext=(1.0, 8.2),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.text(0.55, 4.1, "栈向低地址增长", rotation=90, ha="center", va="center", fontsize=9, color="#555555")
    ax.text(1.0, 8.4, "高地址", ha="center", fontsize=8.5, color=GREY)
    ax.text(1.0, -0.12, "低地址", ha="center", fontsize=8.5, color=GREY)

    ax.annotate("", xy=(5.35, 7.03), xytext=(6.4, 7.03),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1))
    ax.text(6.5, 7.03, "SP_old：异常前栈顶", va="center", fontsize=8.4, color="#333333")
    ax.annotate("", xy=(5.35, 1.55), xytext=(6.4, 1.55),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
    ax.text(6.5, 1.55, "SP_new：硬件压完 8 字\n指向 R0（最低地址）", va="center", fontsize=8.4, color=ORANGE)
    ax.annotate("", xy=(5.35, 0.78), xytext=(6.4, 0.78),
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.1))
    ax.text(6.5, 0.78, "SP_sw：软件压栈后", va="center", fontsize=8.4, color=PURPLE)

    info = (
        "硬件自动压栈 8 字：\n"
        "xPSR -> PC -> LR -> R12\n"
        "-> R3 -> R2 -> R1 -> R0\n"
        "（R0 最后压，地址最低）\n\n"
        "返回：BX LR（LR = EXC_RETURN）\n"
        "硬件按相反顺序出栈并恢复模式"
    )
    ax.text(6.45, 4.3, info, fontsize=8.4, va="center", ha="left",
            bbox=dict(boxstyle="round,pad=0.4", fc="#F7F7F7", ec="#CCCCCC", lw=0.7))
    ax.set_title("Cortex-M 异常栈帧：硬件 8 字 + 软件保存区（MSP/PSP）", fontsize=10.5)
    return save(fig, "3.18", "stack-frame", output_dir)


def _irq_latency_breakdown(output_dir: Path | None) -> Path:
    """六段延迟堆叠条：外设同步 6 + 仲裁 4 + 采样 2 + 压栈 8 + 取向量 4 + prologue 3 = 27 周期。

    取值依据：正文给出 Cortex-M 入口约 12 周期，拆成压栈 8 + 取向量 4；其余各段为示意典型值。
    """
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=7.8, height=3.2)
    segs = [
        ("外设同步", 6, SKY),
        ("控制器仲裁", 4, GREEN),
        ("CPU 采样", 2, YELLOW),
        ("入口压栈", 8, ORANGE),
        ("向量取指", 4, PURPLE),
        ("ISR prologue", 3, PRIMARY),
    ]
    x = 0
    narrow = []
    for name, val, c in segs:
        ax.add_patch(Rectangle((x, 0), val, 0.56, facecolor=c, edgecolor="#FFFFFF", lw=1.2, alpha=0.9))
        if val >= 4:
            ax.text(x + val / 2, 0.28, "%s\n%d 周期" % (name, val),
                    ha="center", va="center", fontsize=8.2)
        else:
            narrow.append((x + val / 2, name, val))
        x += val
    total = x
    for cx, name, val in narrow:
        ax.annotate("%s\n%d 周期" % (name, val), xy=(cx, 0.56), xytext=(cx, 1.0),
                    ha="center", va="bottom", fontsize=8.0,
                    arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))
    ax.annotate("", xy=(12, -0.45), xytext=(20, -0.45),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(16, -0.72, "Cortex-M 入口 12 周期：压栈 8（67%）+ 取向量 4（33%）",
            ha="center", va="top", fontsize=8.5, color=ORANGE)
    ax.text(0, 1.9,
            "示例：Cortex-M，向量表在 Flash，合计 27 周期\n"
            "把向量表移入 TCM 后，取向量可降到 1-2 周期",
            fontsize=8.5, color="#333333", va="center")
    ax.set_xlim(0, total + 1.0)
    ax.set_ylim(-1.35, 2.3)
    ax.set_yticks([])
    ax.set_xlabel("累计延迟（周期，示例值）")
    ax.spines["left"].set_visible(False)
    ax.grid(True, axis="x", ls="--")
    ax.set_title("一次中断延迟的六段组成：每一段都要算进总账", fontsize=10.5)
    return save(fig, "3.18", "irq-latency-breakdown", output_dir)


def _eoi_order_timing(output_dir: Path | None) -> Path:
    """电平触发中断：EOI 与清外设 pending 的先后顺序对重入的影响。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.3)

    rows_bad = [
        {"name": "外设 IRQ（电平）", "kind": "levels", "color": ORANGE,
         "levels": [(0, 0.5, 0), (0.5, 4.6, 1), (4.6, 8.2, 0)]},
        {"name": "ISR 执行", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 1.0, 0), (1.0, 3.4, 1), (3.4, 3.7, 0), (3.7, 5.8, 1), (5.8, 8.2, 0)]},
        {"name": "pending", "kind": "levels", "color": GREEN,
         "levels": [(0, 0.5, 0), (0.5, 1.0, 1), (1.0, 3.4, 0), (3.4, 3.7, 1), (3.7, 8.2, 0)],
         "xlabel": "时间（示意）"},
    ]
    timing(ax1, rows_bad, t_max=8.2,
           marks=[(3.4, "先 EOI"), (4.6, "后清外设")],
           phases=[(1.0, 3.4, "ISR #1"), (3.7, 5.8, "立刻重入 #2")])
    ax1.set_title("(a) 错误：先 EOI，后清外设（重入一次）", fontsize=9.8, pad=16)

    rows_ok = [
        {"name": "外设 IRQ（电平）", "kind": "levels", "color": ORANGE,
         "levels": [(0, 0.5, 0), (0.5, 2.8, 1), (2.8, 8.2, 0)]},
        {"name": "ISR 执行", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 1.0, 0), (1.0, 4.4, 1), (4.4, 8.2, 0)]},
        {"name": "pending", "kind": "levels", "color": GREEN,
         "levels": [(0, 0.5, 0), (0.5, 1.0, 1), (1.0, 8.2, 0)],
         "xlabel": "时间（示意）"},
    ]
    timing(ax2, rows_ok, t_max=8.2,
           marks=[(2.6, "清外设"), (3.6, "EOI")],
           phases=[(1.0, 4.4, "先清外设 -> 再 EOI/DIR")])
    ax2.set_title("(b) 正确：先清外设 pending，再 EOI（不重入）", fontsize=9.8, pad=16)
    return save(fig, "3.18", "eoi-order-timing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(ENTRY, "3.18", "exception-entry", output_dir),
        save_dot(CONTROLLERS, "3.18", "interrupt-controllers", output_dir),
        _nvic_timeline(output_dir),
        _exc_sync_async(output_dir),
        _armv8_vbar_map(output_dir),
        _gic_lifecycle(output_dir),
        _plic_claim_flow(output_dir),
        _gpio_irq_walk(output_dir),
        _priority_group_bitfield(output_dir),
        _nvic_nesting_timeline(output_dir),
        _basepri_mask(output_dir),
        _stack_frame(output_dir),
        _irq_latency_breakdown(output_dir),
        _eoi_order_timing(output_dir),
    ]
