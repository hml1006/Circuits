"""1.10 家庭电路：配电链路、火零地与漏电路径。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["1.10"]

DOT = r"""
digraph home_circuit {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65];

  进户线 [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="1">
    <TR><TD><FONT COLOR="#D55E00">L 火线 220 V</FONT></TD></TR>
    <TR><TD><FONT COLOR="#0072B2">N 零线 0 V</FONT></TD></TR>
    <TR><TD><FONT COLOR="#009E73">PE 地线</FONT></TD></TR>
  </TABLE>>];
  电能表 [label="电能表\n计量用电量"];
  总开关 [label="总开关\n全屋通断"];
  漏保 [label="漏电保护器\n比对 L/N 电流", fillcolor="#FDE8D7", color="#D55E00"];
  分路 [label="分路开关\n照明 / 插座分开"];
  照明 [label="照明回路", fillcolor="#FDF2E3"];
  插座 [label="三孔插座\n左零 右火 上地", fillcolor="#FDF2E3"];
  外壳 [label="金属外壳", fillcolor="#F2F2F2", color="#999999"];
  大地 [label="大地", shape=ellipse, fillcolor="#E8F5E9", color="#009E73"];

  进户线 -> 电能表 [label="L / N / PE"];
  电能表 -> 总开关;
  总开关 -> 漏保;
  漏保 -> 分路;
  分路 -> 照明;
  分路 -> 插座;
  插座 -> 外壳 [label="火线碰壳", color="#D55E00", style=bold];
  外壳 -> 大地 [label="漏电流", color="#009E73", style=bold];
  大地 -> 漏保 [label="L/N 差 30 mA\n0.1 s 内跳闸", color="#D55E00", style=dashed, constraint=false];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(DOT, "1.10", "home-circuit-protection", output_dir)]
