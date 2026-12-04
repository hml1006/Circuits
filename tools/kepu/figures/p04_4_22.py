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


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(VIP_DOT, "4.22", "vip-topology", output_dir), _flow(output_dir)]
