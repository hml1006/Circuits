"""4.9 功能验证：验证平台数据流与覆盖率收敛/回归流程。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.9"]

TB_DOT = r"""
digraph tb {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  seq [label="激励生成器\n定向 + 约束随机", fillcolor="#FDF2E0", color="#E69F00"];
  drv [label="Driver\n按时钟摆引脚"];
  dut [label="DUT\n4 位 ALU", fillcolor="#E8F5EE", color="#009E73"];
  mon [label="Monitor\n采样接口事务"];
  ref [label="参考模型\nsum_ref = a + b", fillcolor="#FDF2E0", color="#E69F00"];
  sb  [label="Scoreboard\n逐拍比对"];
  cov [label="Coverage Collector\nbin / cross", fillcolor="#F3E8F2", color="#CC79A7"];
  chk [label="Checker / 断言\n协议与时序规则", fillcolor="#F3E8F2", color="#CC79A7"];

  seq -> drv [label="事务"];
  drv -> dut [label="a / b / op"];
  dut -> mon [label="sum / carry / zero"];
  seq -> ref [style=dashed, label="同一事务"];
  mon -> sb [label="observed"];
  ref -> sb [label="expected"];
  mon -> cov [style=dashed];
  dut -> chk [style=dashed];
}
"""

COV_DOT = r"""
digraph cov {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  plan [label="验证计划\n功能点 + 覆盖率目标"];
  sim  [label="运行仿真\n定向 + 约束随机"];
  rep  [label="覆盖率报告\n找出未命中 bin"];
  gap  [label="有缺口？", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  add  [label="补激励 / 补覆盖点"];
  done [label="覆盖率收敛"];
  reg  [label="全量回归\n所有用例重跑"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  plan -> sim;
  sim -> rep;
  rep -> gap;
  gap -> add [label="是"];
  add -> sim [label="下一轮"];
  gap -> done [label="否"];
  done -> reg;
  reg -> add [label="有失败", style=dashed];
  reg -> sign [label="全绿"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TB_DOT, "4.9", "tb-dataflow", output_dir),
        save_dot(COV_DOT, "4.9", "coverage-regression", output_dir),
    ]
