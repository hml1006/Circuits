"""3.11 从逻辑门到单周期处理器：单周期数据通路与控制信号流向。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.11"]

DOT = r"""
digraph single_cycle {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7];

  pc     [label="PC\n寄存器"];
  imem   [label="指令存储器\nInst[31:0]"];
  rf     [label="寄存器堆\n2 读 1 写"];
  imm    [label="立即数\n生成器"];
  alu    [label="ALU\n加/减/与/或"];
  dmem   [label="数据存储器\n读/写"];
  wbmux  [label="写回\n多路选择器", shape=diamond, fillcolor="#FDF2E3"];
  pcmux  [label="PC 选择\n多路选择器", shape=diamond, fillcolor="#FDF2E3"];
  ctrl   [label="控制单元\nopcode → 控制信号", fillcolor="#FDE8D7", color="#D55E00"];

  pc -> imem [label="地址"];
  imem -> rf [label="rs1 / rs2"];
  imem -> imm [label="imm"];
  rf -> alu [label="读数据1"];
  rf -> dmem [label="rs2 写数据"];
  imm -> alu [label="立即数"];
  alu -> dmem [label="地址"];
  alu -> wbmux [label="运算结果"];
  dmem -> wbmux [label="读出数据"];
  wbmux -> rf [label="写回数据"];
  alu -> pcmux [label="Zero"];
  imem -> pcmux [label="PC+4"];
  pcmux -> pc [label="下一 PC"];

  imem -> ctrl [label="opcode", style=dashed, color="#D55E00"];
  ctrl -> rf [label="RegWrite", style=dashed, color="#D55E00"];
  ctrl -> alu [label="ALUOp / ALUSrc", style=dashed, color="#D55E00"];
  ctrl -> dmem [label="MemRead / MemWrite", style=dashed, color="#D55E00"];
  ctrl -> wbmux [label="MemtoReg", style=dashed, color="#D55E00"];
  ctrl -> pcmux [label="Branch", style=dashed, color="#D55E00"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(DOT, "3.11", "single-cycle-datapath", output_dir)]
