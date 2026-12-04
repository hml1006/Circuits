"""2.26 EMC：干扰三要素与传导/辐射耦合路径（含对应抑制手段）。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["2.26"]

DOT = r"""
digraph emc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.75;
  node [shape=box, style="rounded,filled", fontcolor="#000000", penwidth=1.3, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  subgraph cluster_src {
    label="① 干扰源";
    fontsize=11;
    color="#D55E00";
    style="rounded,dashed";
    s1 [label="开关电源\ndV/dt, di/dt", fillcolor="#FCE9D6", color="#D55E00"];
    s2 [label="时钟 / 高速总线", fillcolor="#FCE9D6", color="#D55E00"];
    s3 [label="ESD / 浪涌", fillcolor="#FCE9D6", color="#D55E00"];
  }

  subgraph cluster_path {
    label="② 耦合路径与抑制";
    fontsize=11;
    color="#0072B2";
    style="rounded,dashed";
    p1 [label="传导：差模 DM\n线与线之间\n→ X 电容 + 去耦", fillcolor="#EAF2F8", color="#0072B2"];
    p2 [label="传导：共模 CM\n线与地之间\n→ 共模扼流圈 + Y 电容", fillcolor="#EAF2F8", color="#0072B2"];
    p3 [label="辐射：近场 / 远场\n→ 屏蔽 + 缝隙 < λ/20", fillcolor="#EAF2F8", color="#0072B2"];
  }

  subgraph cluster_vic {
    label="③ 敏感设备";
    fontsize=11;
    color="#009E73";
    style="rounded,dashed";
    v1 [label="模拟前端\n→ 完整地平面 / 单点混合接地", fillcolor="#E3F1E9", color="#009E73"];
    v2 [label="MCU / 通信接口", fillcolor="#E3F1E9", color="#009E73"];
  }

  s1 -> p1 [label="电源线"];
  s1 -> p2 [label="对地寄生"];
  s2 -> p3 [label="走线天线"];
  s3 -> p2 [label="机壳放电"];
  p1 -> v1;
  p2 -> v2;
  p3 -> v1;
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(DOT, "2.26", "emc-coupling", output_dir)]
