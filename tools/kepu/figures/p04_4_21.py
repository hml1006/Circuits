"""4.21 UVM RAL 与覆盖率：前门/后门访问路径与 CDV 闭环。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.21"]

RAL_DOT = r"""
digraph ral {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  tc  [label="test / sequence\nreg.write() / update()", fillcolor="#FFF4E0", color="#D55E00"];
  blk [label="uvm_reg_block\nctrl / status / data"];
  fld [label="uvm_reg_field\n位域 + 访问策略", fillcolor="#DCEBF7"];
  map [label="uvm_reg_map\n基地址 + 偏移"];
  adp [label="uvm_reg_adapter\nreg2bus / bus2reg", fillcolor="#FFF9E8", color="#B8860B"];
  bus [label="Bus Agent\nAPB / AXI-Lite"];
  dut [label="DUT 寄存器\n（真实触发器）", fillcolor="#E8F5EE", color="#009E73"];
  pre [label="uvm_reg_predictor\n更新镜像值", fillcolor="#F5E6F0", color="#CC79A7"];

  tc -> blk [label="按名字选寄存器"];
  blk -> fld [style=dotted, label="包含"];
  blk -> map [label="地址翻译"];
  map -> adp [label="生成总线事务"];
  adp -> bus [label="前门：走协议"];
  bus -> dut [label="真实读写"];
  bus -> pre [style=dashed, label="监听事务"];
  pre -> blk [style=dashed, label="同步镜像", color="#CC79A7"];
  blk -> dut [style=dashed, label="后门：poke / peek\n绕过总线", color="#D55E00"];
}
"""

CDV_DOT = r"""
digraph cdv {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  sim [label="跑仿真\n定向 + 约束随机", fillcolor="#FFF4E0", color="#D55E00"];
  col [label="收集覆盖率\ncovergroup / 代码覆盖"];
  gap [label="找空洞\n未命中的 bin / 交叉", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  fix [label="补定向激励\n或放宽约束"];
  upd [label="更新约束 / 种子\n下一轮仿真"];
  done [label="覆盖率收敛\n进入签核", fillcolor="#E8F5EE", color="#009E73"];

  sim -> col;
  col -> gap;
  gap -> fix [label="有空洞"];
  fix -> upd;
  upd -> sim [label="再跑一轮"];
  gap -> done [label="无空洞"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(RAL_DOT, "4.21", "ral-access-path", output_dir),
        save_dot(CDV_DOT, "4.21", "cdv-loop", output_dir),
    ]
