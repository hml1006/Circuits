"""4.45 LNA 与混频器：源极电感负反馈 cascode LNA 的拓扑与匹配关系。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.45"]

LNA_DOT = r"""
digraph lna {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  input [label="RF 输入\nRs = 50 Ω", fillcolor="#FFF4E0", color="#D55E00"];
  lg    [label="串联电感 Lg\n抵消 Cgs 的容抗"];
  m1    [label="共源管 M1\ngm 把电压变成电流"];
  ls    [label="源极电感 Ls\nZin ≈ ωT·Ls"];
  gnd   [label="地", shape=ellipse, fillcolor="#F2F2F2", color="#777777"];
  m2    [label="共栅管 M2\n屏蔽 Miller、提高隔离"];
  load  [label="Lload ∥ C\n谐振负载"];
  vdd   [label="VDD", shape=ellipse, fillcolor="#F2F2F2", color="#777777"];
  out   [label="输出 Vout", fillcolor="#E8F5EE", color="#009E73"];
  vb    [label="偏置 Vbias", fillcolor="#F2F2F2", color="#777777"];

  input -> lg -> m1 [label="栅极"];
  m1 -> ls [label="源极"];
  ls -> gnd;
  m1 -> m2 [label="漏极 → 源极"];
  m2 -> load [label="漏极"];
  load -> vdd;
  m2 -> out [label="漏极"];
  vb -> m2 [label="栅极", style=dashed];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(LNA_DOT, "4.45", "cascode-lna", output_dir)]
