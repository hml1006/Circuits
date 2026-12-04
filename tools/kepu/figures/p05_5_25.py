"""5.25 控制系统数学模型：反馈方框图与等效单框。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["5.25"]


def build(output_dir: Path | None = None) -> list[Path]:
    dot_source = """
digraph feedback {
  rankdir=LR;
  graph [label="反馈方框图：前向 G(s)、反馈 H(s)，闭环 Φ(s)=G/(1+GH)", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=13, margin="0.14,0.08"];
  edge [fontsize=11];

  R [label="R(s)"];
  S [shape=circle, label="+", width=0.42, fixedsize=true];
  G [label="G(s)"];
  Y [label="Y(s)"];
  H [label="H(s)"];

  R -> S;
  S -> G [label="E(s)"];
  G -> Y;
  Y -> H;
  H -> S [label="−", constraint=false];

  EQ [shape=note, style="filled", fillcolor="#EAF2F8", label="等效单框\\nΦ(s)=G/(1+GH)"];
  G -> EQ [style=dashed, arrowhead=none, constraint=false];
}
"""
    return [save_dot(dot_source, "5.25", "feedback-block", output_dir)]
