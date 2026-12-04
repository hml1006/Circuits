"""4.10 逻辑综合：转换、优化、工艺映射与约束反馈。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.10"]

SYNTH_DOT = r"""
digraph synth {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  rtl  [label="RTL\nVerilog / VHDL", fillcolor="#FDF2E0", color="#E69F00"];
  gtech [label="转换\nGTECH 布尔网表"];
  opt  [label="逻辑优化\n布尔化简 / 重构"];
  map  [label="工艺映射\n选单元 + 驱动强度"];
  net  [label="门级网表\n.v + .sdc", fillcolor="#E8F5EE", color="#009E73"];
  lib  [label="Liberty 库\n时序 / 功耗 / 面积", shape=cylinder, fillcolor="#F3E8F2", color="#CC79A7"];
  cons [label="约束\n时钟 / IO 延迟 / 面积", shape=note, fillcolor="#FFF6CC", color="#E69F00"];
  qor  [label="QoR 报告\nWNS / TNS / 面积 / 功耗", fillcolor="#F3E8F2", color="#CC79A7"];

  rtl -> gtech [label="读入"];
  gtech -> opt [label="等价变换"];
  opt -> map [label="映射"];
  map -> net;
  lib -> map [style=dashed, label="可用单元"];
  cons -> map [style=dashed, label="目标"];
  net -> qor [style=dashed];
  qor -> opt [label="未达标\n再优化", style=dashed, constraint=false, color="#D55E00"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(SYNTH_DOT, "4.10", "synth-stages", output_dir)]
