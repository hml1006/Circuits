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


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(ENTRY, "3.18", "exception-entry", output_dir),
        save_dot(CONTROLLERS, "3.18", "interrupt-controllers", output_dir),
        _nvic_timeline(output_dir),
    ]
