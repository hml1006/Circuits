"""4.23 UVM 实战：testbench 架构与一条 test 的运行流程。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.23"]

TB_DOT = r"""
digraph tb {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  top [label="tb_top（module）\n时钟 / 复位 / run_test", fillcolor="#FFF4E0", color="#D55E00"];
  ifc [label="axi_if\nclocking block", fillcolor="#FFF9E8", color="#B8860B"];
  dut [label="DUT\naxi_slave_dut", fillcolor="#E8F5EE", color="#009E73"];
  test [label="axi_basic_test\nraise / drop objection"];
  env [label="my_env\n组装 agent + scoreboard"];
  mst [label="master agent\n发激励"];
  slv [label="slave agent\n回响应"];
  scb [label="scoreboard\n比对读写数据"];
  cov [label="coverage\n功能覆盖点", fillcolor="#F5E6F0", color="#CC79A7"];

  top -> ifc [label="例化 + 连接"];
  ifc -> dut [label="引脚"];
  top -> test [label="run_test()", style=dashed];
  test -> env [style=dotted, label="build"];
  env -> mst;
  env -> slv;
  env -> scb;
  env -> cov;
  mst -> ifc [label="vif 驱动", style=dashed];
  slv -> ifc [label="vif 响应", style=dashed];
  ifc -> scb [label="monitor 采样", style=dashed];
}
"""


def _runflow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    steps = [
        (4.25, "run_test()\n选 test 类型", "#FFF4E0", SECONDARY),
        (3.45, "build_phase\n建 env / agent / scoreboard", "#EAF2F8", PRIMARY),
        (2.65, "connect_phase\n接 TLM + 下发 vif", "#EAF2F8", PRIMARY),
        (1.85, "run_phase\nraise_objection", "#FFF4E0", SECONDARY),
        (1.05, "wr_seq / rd_seq\nstart 到 sequencer", "#FFF9E8", "#B8860B"),
        (0.25, "比对 + drop_objection\ncheck/report", "#E8F5EE", ACCENT),
    ]
    for i, (y, text, fc, ec) in enumerate(steps):
        ax.add_patch(
            FancyBboxPatch(
                (1.1, y), 4.6, 0.55,
                boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, linewidth=1.3,
            )
        )
        ax.text(3.4, y + 0.275, text, ha="center", va="center", fontsize=8.6)
        if i < len(steps) - 1:
            ax.add_patch(
                FancyArrowPatch(
                    (3.4, y - 0.02), (3.4, steps[i + 1][0] + 0.57),
                    arrowstyle="-|>", mutation_scale=10, color="#333333", linewidth=1.2,
                )
            )

    ax.add_patch(
        FancyBboxPatch(
            (6.35, 1.05), 3.65, 2.0,
            boxstyle="round,pad=0.04", facecolor="#F7F9FB", edgecolor="#999999",
            linewidth=1.1, linestyle="dashed",
        )
    )
    ax.text(8.175, 2.82, "run_phase 内部并行", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#333333")
    lanes = [
        "master driver：取 item 拉 AXI 信号",
        "slave driver：回 B/R 响应",
        "monitor：采事务送 scoreboard",
    ]
    for i, line in enumerate(lanes):
        ax.text(6.55, 2.35 - i * 0.42, "· " + line, ha="left", va="center", fontsize=8.4)

    ax.annotate(
        "objection 归零，run_phase 才结束",
        xy=(5.72, 1.32), xytext=(6.6, 0.62),
        fontsize=8.6, color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(0.3, 4.78, "一条 axi_basic_test 从启动到报告",
            fontsize=11, fontweight="bold", color="#333333")
    ax.text(5.2, 0.02, "先建树、再连线、最后跑时间；顺序颠倒会出现空句柄或未连接端口",
            ha="center", va="bottom", fontsize=8.4, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.23", "test-run-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(TB_DOT, "4.23", "uvm-tb-architecture", output_dir), _runflow(output_dir)]
