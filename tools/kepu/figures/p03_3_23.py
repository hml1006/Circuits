"""3.23 可靠性与安全：RAS 路径、TrustZone 与虚拟化。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.23"]

RAS = r"""
digraph ras {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.38;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  src [label="错误源\nSRAM/缓存 ECC\n总线 parity\n锁步比较器", fillcolor="#FFF4E0", color="#D55E00"];
  det [label="检测与纠正\nCE：纠正并计数\nUE：不可纠正"];
  rep [label="上报\nSError / MCE\nRAS 错误记录"];
  fw [label="固件优先处理\n记录、隔离、通知 OS"];
  act [label="动作\n重试 / 隔离页\n复位 / 降级", fillcolor="#E8F5EE", color="#009E73"];

  src -> det -> rep -> fw -> act;
}
"""

TRUSTZONE = r"""
digraph tz {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_ns {
    label="非安全世界（Normal World）";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    n0 [label="EL0 应用"];
    n1 [label="EL1 OS"];
    n2 [label="EL2 Hypervisor"];
    n0 -> n1 -> n2;
  }

  subgraph cluster_s {
    label="安全世界（Secure World）";
    fontsize=10.5; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    s0 [label="S-EL0 可信应用"];
    s1 [label="S-EL1 可信 OS"];
    s2 [label="EL3 Secure Monitor", fillcolor="#F5E6F0", color="#CC79A7"];
    s0 -> s1 -> s2;
  }

  n2 -> s2 [label="SMC", style=dashed, constraint=false];
  s2 -> n1 [label="返回 NS", style=dashed, constraint=false];
  mem [label="TZASC / TZPC\n内存与外设分区", fillcolor="#FFF9E8", color="#B8860B"];
  s2 -> mem [style=dashed, label="配置安全属性"];
}
"""

VIRT = r"""
digraph virt {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.11,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  guest [label="Guest VM\nEL0 / EL1", fillcolor="#FFF4E0", color="#D55E00"];
  hv [label="Hypervisor\nEL2 / VMX root", fillcolor="#E8F5EE", color="#009E73"];
  s2 [label="stage-2 翻译\nVTTBR + VMID"];
  pa [label="物理内存", fillcolor="#F2F2F2", color="#777777"];
  dev [label="设备 DMA\nSMMU / IOMMU", fillcolor="#F5E6F0", color="#CC79A7"];

  guest -> hv [label="HVC / 异常"];
  hv -> s2 [label="stage-2"];
  s2 -> pa [label="IPA→PA"];
  dev -> s2 [style=dashed, label="DMA"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(RAS, "3.23", "ras-path", output_dir),
        save_dot(TRUSTZONE, "3.23", "trustzone", output_dir),
        save_dot(VIRT, "3.23", "virtualization", output_dir),
    ]
