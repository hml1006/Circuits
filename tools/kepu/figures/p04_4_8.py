"""4.8 SystemVerilog 与 Chisel：语言定位与 Chisel 生成 Verilog 的流水线。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.8"]

MAP_DOT = r"""
digraph langmap {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  v   [label="Verilog\n门与寄存器级描述", fillcolor="#FFF4E0", color="#E69F00"];
  sv  [label="SystemVerilog\nVerilog 超集", fillcolor="#FFF4E0", color="#E69F00"];
  ch  [label="Chisel\nScala 嵌入式硬件构建语言", fillcolor="#FFF4E0", color="#E69F00"];

  vfeat [label="可综合子集\nassign / always / module"];
  svfeat [label="design + verification\ninterface · assert · class · covergroup"];
  chfeat [label="elaboration\n参数化 · 函数生成 · Bundle"];

  eda [label="EDA 工具链\n仿真 / 综合 / 布局布线", fillcolor="#E8F5EE", color="#009E73"];
  uvm [label="UVM / 断言 / 覆盖率\n验证方法学", fillcolor="#F3E8F2", color="#CC79A7"];

  v -> vfeat -> eda;
  sv -> svfeat -> eda;
  svfeat -> uvm [style=dashed];
  ch -> chfeat -> vout [label="生成"];
  vout [label="Verilog 源码", fillcolor="#DCEBF7"];
  vout -> eda;
}
"""

CHISEL_DOT = r"""
digraph chisel {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  src [label="Scala 源文件\nclass MyModule extends Module", fillcolor="#FFF4E0", color="#E69F00"];
  elab [label="elaboration\n执行 Scala，生成硬件图"];
  firrtl [label="FIRRTL\n中间表示"];
  verilog [label="Verilog\n可读、可综合"];
  syn [label="综合 / 布局布线\n标准 EDA 流程", fillcolor="#E8F5EE", color="#009E73"];
  out [label="网表 / 比特流 / GDS", fillcolor="#F3E8F2", color="#CC79A7"];

  src -> elab -> firrtl -> verilog -> syn -> out;
  param [label="参数 width=8\n循环 / 函数生成结构", fillcolor="#FFF9E8", color="#B8860B", style="rounded,filled,dashed"];
  param -> elab [style=dashed, label="构建时决定"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(MAP_DOT, "4.8", "hdl-language-map", output_dir),
        save_dot(CHISEL_DOT, "4.8", "chisel-to-verilog", output_dir),
    ]
