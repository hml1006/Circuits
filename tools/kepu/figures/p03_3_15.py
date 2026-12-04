"""3.15 现代 CPU 实现分析：前端—乱序引擎—后端通用骨架。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.15"]

DOT = r"""
digraph cpu_skeleton {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.28;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_front {
    label="前端（按序） 4~10 条/周期";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    bp   [label="分支预测\nTAGE + BTB/RAS", fillcolor="#FFF4E0", color="#D55E00"];
    ifch [label="取指 IF\nL1 I-cache"];
    uop  [label="μop Cache\n命中则绕过解码", fillcolor="#FFF9E8", color="#B8860B"];
    dec  [label="解码 / 预解码\n→ μop"];
    ren  [label="重命名\nRAT + 物理寄存器"];
    bp -> ifch -> dec -> ren;
    uop -> dec [style=dashed];
  }

  subgraph cluster_ooo {
    label="乱序引擎";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    iq  [label="发射队列\nIssue Queue", fillcolor="#FFF4E0", color="#D55E00"];
    sch [label="调度器\n选就绪 μop", fillcolor="#FFF4E0", color="#D55E00"];
    ex  [label="执行单元组\nALU / FP / LSU", fillcolor="#E8F5EE", color="#009E73"];
    iq -> sch -> ex;
  }

  subgraph cluster_back {
    label="后端（按序提交）";
    fontsize=11; fontcolor="#CC79A7"; style="rounded,dashed"; color="#CC79A7";
    wb  [label="写回\n物理寄存器 + CDB"];
    rob [label="ROB\n记录完成、排队提交"];
    cm  [label="提交 Commit\n架构状态生效"];
    wb -> rob -> cm;
  }

  dcache [label="L1 D-cache\n物理标签", fillcolor="#F2F2F2", color="#777777"];

  ren -> iq [label="按序"];
  ex -> wb;
  ex -> dcache [dir=both, style=dashed, label="访存"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(DOT, "3.15", "cpu-skeleton", output_dir)]
