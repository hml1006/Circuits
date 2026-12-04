"""4.2 集成电路设计流程：从规格到流片的主干与回流路径。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.2"]

FLOW_DOT = r"""
digraph icflow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  spec [label="规格书\n功能 / 性能 / 功耗", fillcolor="#FFF4E0", color="#E69F00"];
  arch [label="架构设计\n模块划分 / 数据通路"];
  rtl  [label="RTL 编码\nVerilog / SystemVerilog"];
  sim  [label="功能验证\n仿真 / 断言 / 覆盖率"];
  syn  [label="逻辑综合\nRTL → 门级网表"];
  dft  [label="DFT 插入\n扫描链 / 测试架构"];
  eqv  [label="等价性检查\nRTL ↔ 网表"];
  pd   [label="物理设计\n布局 / 时钟树 / 布线"];
  pex  [label="寄生提取\nRC 参数"];
  sign [label="签核\nSTA / DRC / LVS / 功耗", fillcolor="#E8F5EE", color="#009E73"];
  tape [label="流片\nGDSII 交付", fillcolor="#F3E8F2", color="#CC79A7"];
  pkg  [label="封装与测试\nCP / FT", fillcolor="#F3E8F2", color="#CC79A7"];

  spec -> arch -> rtl -> sim -> syn -> dft -> eqv -> pd -> pex -> sign -> tape -> pkg;

  sim -> rtl  [style=dashed, color="#D55E00", label="有 bug"];
  sign -> pd  [style=dashed, color="#D55E00", label="不收敛"];
  eqv -> rtl  [style=dashed, color="#D55E00", label="不一致"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(FLOW_DOT, "4.2", "ic-design-flow", output_dir)]
