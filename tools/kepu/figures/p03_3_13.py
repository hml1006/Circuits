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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_pipeline(output_dir), _rob_timeline(output_dir)]
