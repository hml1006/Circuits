"""3.14 存储层次与缓存一致性：MESI 状态机与嗅探/目录两种一致性组织。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.14"]

MESI = r"""
digraph mesi {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.45;
  ranksep=0.6;
  node [shape=circle, style="filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.5, fontsize=13, margin="0.04,0.02"];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7, fontsize=10];

  M [label="M\n已修改", fillcolor="#F5E6F0", color="#CC79A7"];
  E [label="E\n独占", fillcolor="#E8F5EE", color="#009E73"];
  S [label="S\n共享", fillcolor="#EAF2F8", color="#0072B2"];
  I [label="I\n无效", fillcolor="#F2F2F2", color="#999999"];

  I -> E [label="本地读 / 无他核副本"];
  I -> S [label="本地读 / 他核有副本"];
  I -> M [label="本地写 / RFO"];
  E -> M [label="本地写 / 不再通知"];
  E -> S [label="收到 BusRd"];
  E -> I [label="被驱逐"];
  S -> M [label="本地写 / BusUpgrade"];
  S -> I [label="收到 BusRdX"];
  M -> S [label="收到 BusRd / 写回并转发"];
  M -> I [label="收到 BusRdX / 写回"];
}
"""

ORGANIZATION = r"""
digraph coherence_org {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_snoop {
    label="嗅探式：广播到总线，人人自查";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    c0 [label="Core0\nL1/L2"];
    c1 [label="Core1\nL1/L2"];
    c2 [label="Core2\nL1/L2"];
    bus [label="共享总线 / 互连\n广播 Read、Invalidate", fillcolor="#FFF4E0", color="#D55E00"];
    mem0 [label="主存 / 共享 L3", fillcolor="#F2F2F2", color="#777777"];
    c0 -> bus [dir=both];
    c1 -> bus [dir=both];
    c2 -> bus [dir=both];
    bus -> mem0 [dir=both];
  }

  subgraph cluster_dir {
    label="目录式：查目录，只通知持有者";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    d0 [label="Core0\nL1/L2"];
    d1 [label="Core1\nL1/L2"];
    d2 [label="Core2\nL1/L2"];
    dir [label="目录 Directory\n记录每行的持有者与状态", fillcolor="#E8F5EE", color="#009E73"];
    mem1 [label="主存 / 共享 L3", fillcolor="#F2F2F2", color="#777777"];
    d0 -> dir [dir=both, label="查询/应答"];
    d1 -> dir [dir=both];
    d2 -> dir [dir=both];
    dir -> mem1 [dir=both];
  }
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(MESI, "3.14", "mesi-fsm", output_dir),
        save_dot(ORGANIZATION, "3.14", "coherence-organization", output_dir),
    ]
