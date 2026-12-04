"""4.5 RTL 基础：同一份 RTL 代码在仿真与综合中的两条去向。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.5"]

ROUTES_DOT = r"""
digraph routes {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  code [label="RTL 源码\nmodule / assign / always", fillcolor="#FFF4E0", color="#E69F00"];
  tb   [label="Testbench\n时钟 · 激励 · 检查", fillcolor="#FFF4E0", color="#E69F00"];

  sim  [label="仿真器\n事件驱动求值"];
  wave [label="波形 / 断言\n覆盖率报告", fillcolor="#E8F5EE", color="#009E73"];
  syn  [label="综合器\n布尔优化 + 技术映射"];
  net  [label="门级网表\n触发器 + 标准单元", fillcolor="#E8F5EE", color="#009E73"];

  code -> sim [label="层次展开"];
  tb   -> sim [style=dashed, label="灌激励"];
  sim  -> wave [label="逐拍记录"];

  code -> syn [label="可综合子集"];
  syn  -> net [label="受时钟约束"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(ROUTES_DOT, "4.5", "rtl-to-circuit-sim", output_dir)]
