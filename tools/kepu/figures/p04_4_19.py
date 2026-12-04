"""4.19 UVM 概述与核心组件：组件树与 phase/事务流水时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.19"]

DOT = r"""
digraph uvm {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7];

  test  [label="uvm_test\n一条测试用例", fillcolor="#FFF4E0", color="#D55E00"];
  env   [label="uvm_env\n验证环境"];
  axi   [label="AXI Agent\n（一个接口一套）", fillcolor="#DCEBF7"];
  apb   [label="APB Agent", fillcolor="#DCEBF7"];
  scb   [label="uvm_scoreboard\n参考模型 + 比对", fillcolor="#E8F5EE", color="#009E73"];
  cov   [label="uvm_subscriber\n覆盖率收集", fillcolor="#E8F5EE", color="#009E73"];
  ral   [label="uvm_reg_block\nRAL 寄存器模型", fillcolor="#F5E6F0", color="#CC79A7"];

  axid [label="driver\nitem → 引脚波形"];
  axim [label="monitor\n引脚 → item"];
  axis [label="sequencer\n仲裁并转发"];
  apbd [label="driver"];
  apbm [label="monitor"];
  apbs [label="sequencer"];

  seq  [label="sequence\n（uvm_object，不在组件树里）", style="rounded,dashed", fillcolor="#FFF9E8", color="#B8860B"];
  dut  [label="DUT（不是 UVM 组件）", style="rounded,filled,dashed", fillcolor="#F2F2F2", color="#777777"];

  test -> env;
  env -> axi;
  env -> apb;
  env -> scb;
  env -> cov;
  env -> ral;
  axi -> axid [style=dotted, label="包含"];
  axi -> axim [style=dotted];
  axi -> axis [style=dotted];
  apb -> apbd [style=dotted, label="包含"];
  apb -> apbm [style=dotted];
  apb -> apbs [style=dotted];

  seq -> axis [style=dashed, label="start_item"];
  axis -> axid [style=dashed, constraint=false, label="item"];
  axid -> dut [style=dashed, label="驱动"];
  dut -> axim [style=dashed, label="采样"];
  axim -> scb [style=dashed, label="analysis_port"];
}
"""


def _tree(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.19", "uvm-component-tree", output_dir)


def _phase_timeline(output_dir: Path | None) -> Path:
    """上：phase 顺序与遍历方向；下：一次事务的组件流水。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax_ph, ax_tx) = plt.subplots(
        2, 1, figsize=(10.2, 5.4), gridspec_kw={"height_ratios": [1.0, 1.05], "hspace": 0.18}
    )

    phases = [
        ("build\n建树", "#EAF2F8", PRIMARY),
        ("connect\n连线", "#EAF2F8", PRIMARY),
        ("elab\n收尾", "#EAF2F8", PRIMARY),
        ("start_sim\n预启动", "#EAF2F8", PRIMARY),
        ("run\n跑仿真", "#FFF4E0", SECONDARY),
        ("extract\n提取", "#E8F5EE", ACCENT),
        ("check\n检查", "#E8F5EE", ACCENT),
        ("report\n报告", "#E8F5EE", ACCENT),
        ("final\n清理", "#E8F5EE", ACCENT),
    ]
    width = 0.92
    gap = 0.12
    y0, h = 0.95, 0.62

    ax_ph.set_xlim(-0.2, len(phases) * (width + gap))
    ax_ph.set_ylim(0, 2.55)
    ax_ph.axis("off")

    for i, (label, fc, ec) in enumerate(phases):
        x = i * (width + gap)
        ax_ph.add_patch(
            FancyBboxPatch(
                (x, y0), width, h,
                boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, linewidth=1.3,
            )
        )
        ax_ph.text(x + width / 2, y0 + h / 2, label, ha="center", va="center", fontsize=8.5)

    def bracket(x0, x1, y, text, color):
        ax_ph.add_patch(
            FancyArrowPatch(
                (x0, y), (x1, y), arrowstyle="<->", color=color, linewidth=1.2,
                mutation_scale=9,
            )
        )
        ax_ph.text((x0 + x1) / 2, y + 0.12, text, ha="center", va="bottom",
                   fontsize=9, color=color)

    bracket(0, 4 * (width + gap) - gap, 2.05, "自顶向下：父组件先建、先连", PRIMARY)
    bracket(4 * (width + gap), 5 * (width + gap) - gap, 2.05,
            "并行执行，时间在这里流逝", SECONDARY)
    bracket(5 * (width + gap), 9 * (width + gap) - gap, 2.05,
            "自底向上：先收子组件结果", ACCENT)

    run_x = 4 * (width + gap) + width / 2
    ax_ph.plot([run_x, run_x], [0.25, y0], color=SECONDARY, linestyle=":", linewidth=1.2)
    ax_ph.text(run_x, 0.12, "objection: raise → drop 决定 run 何时结束",
               ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax_ph.text(-0.15, 2.55, "UVM Phase 骨架", fontsize=11, fontweight="bold", color="#333333")

    ax_tx.set_xlim(0, 10)
    ax_tx.set_ylim(0, 3.4)
    ax_tx.axis("off")
    tx = [
        (0.1, "sequence\n产生 item\n（约束随机）", "#FFF4E0", SECONDARY),
        (1.85, "sequencer\n仲裁并转发", "#EAF2F8", PRIMARY),
        (3.6, "driver\n取 item 拉波形", "#EAF2F8", PRIMARY),
        (5.35, "DUT\n被驱动 / 产生响应", "#F2F2F2", "#777777"),
        (7.1, "monitor\n采样并还原 item", "#EAF2F8", PRIMARY),
        (8.85, "scoreboard\n比对期望与实测", "#E8F5EE", ACCENT),
    ]
    bw, bh = 1.15, 0.78
    centers = []
    for x, label, fc, ec in tx:
        ax_tx.add_patch(
            FancyBboxPatch(
                (x, 1.55), bw, bh,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec,
                linewidth=1.3, linestyle="dashed" if "DUT" in label else "solid",
            )
        )
        ax_tx.text(x + bw / 2, 1.55 + bh / 2, label, ha="center", va="center", fontsize=8)
        centers.append(x + bw / 2)

    for i in range(len(tx) - 1):
        ax_tx.add_patch(
            FancyArrowPatch(
                (tx[i][0] + bw + 0.02, 1.55 + bh / 2),
                (tx[i + 1][0] - 0.03, 1.55 + bh / 2),
                arrowstyle="-|>", color="#333333", linewidth=1.3, mutation_scale=10,
            )
        )

    ax_tx.annotate(
        "get_next_item / item_done",
        xy=(centers[2], 1.5),
        xytext=(centers[2], 0.62),
        fontsize=8.5, color=PRIMARY, ha="center",
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0},
    )
    ax_tx.annotate(
        "analysis_port：只写不阻塞",
        xy=(centers[5] - 0.35, 2.36),
        xytext=(centers[5] - 1.6, 2.98),
        fontsize=8.5, color=ACCENT, ha="center",
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0},
    )
    ax_tx.text(0.1, 3.15, "run_phase 内的一次事务流水", fontsize=11,
               fontweight="bold", color="#333333")
    ax_tx.text(5.0, 0.12, "driver 必须完成握手并 item_done，sequence 才能发下一条",
               ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.19", "uvm-phase-timeline", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_tree(output_dir), _phase_timeline(output_dir)]
