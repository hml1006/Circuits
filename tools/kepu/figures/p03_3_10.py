"""3.10 数字系统设计基础：自顶向下流程与 FSM 三件套。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.10"]

DOT = r"""
digraph design_flow {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.42;
  fontsize=11;

  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8",
        color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65, fontsize=9];

  subgraph cluster_flow {
    label="自顶向下：从需求到版图";
    color="#BBBBBB";
    style="rounded,dashed";
    fontsize=10;
    margin=10;

    req  [label="需求分析\n功能/性能/约束"];
    sys  [label="系统划分\n确定模块与接口"];
    rtl  [label="RTL 设计\n寄存器 + 组合逻辑"];
    syn  [label="逻辑综合\n门级网表"];
    pnr  [label="布局布线\n物理实现"];
    sta  [label="时序签核\n建立/保持检查"];

    req -> sys -> rtl -> syn -> pnr -> sta;
    sta -> rtl [label="时序不满足\n回改 RTL", style=dashed, color="#D55E00",
                fontcolor="#D55E00", constraint=false];
  }

  subgraph cluster_fsm {
    label="FSM 三件套：状态怎么走、输出怎么来";
    color="#BBBBBB";
    style="rounded,dashed";
    fontsize=10;
    margin=10;

    xin  [label="输入 X", fillcolor="#FDF2E3", color="#E69F00"];
    next [label="次态逻辑\nS' = F(S, X)"];
    reg  [label="状态寄存器\n时钟沿更新", fillcolor="#FDE8D7", color="#D55E00"];
    out  [label="输出逻辑\nMoore: Y = G(S)\nMealy: Y = G(S, X)"];
    yout [label="输出 Y", fillcolor="#E8F6F0", color="#009E73"];

    xin -> next;
    next -> reg;
    reg -> next [style=dashed, color="#0072B2", constraint=false];
    reg -> out;
    xin -> out [style=dashed, color="#E69F00"];
    out -> yout;
  }
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(DOT, "3.10", "design-flow-and-fsm", output_dir)]
