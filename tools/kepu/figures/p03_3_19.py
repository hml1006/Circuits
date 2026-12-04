"""3.19 复位、启动与安全启动：启动链、信任根与多核启动。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.19"]

BOOT_CHAIN = r"""
digraph boot {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.2;
  ranksep=0.28;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.08,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8];

  subgraph cluster_arm {
    label="ARMv8 + TF-A";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    a0 [label="复位\nRVBAR_EL3", fillcolor="#FFF4E0", color="#D55E00"];
    a1 [label="BootROM\n选启动介质"];
    a2 [label="BL1\n信任根扩展"];
    a3 [label="BL2\n加载并验签"];
    a4 [label="BL31\nEL3 运行时"];
    a5 [label="BL33\nU-Boot/UEFI"];
    a6 [label="OS", fillcolor="#E8F5EE", color="#009E73"];
    a0 -> a1 -> a2 -> a3 -> a4 -> a5 -> a6;
  }

  subgraph cluster_rv {
    label="RISC-V";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="复位\n实现定义地址", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="Mask ROM"];
    r2 [label="FSBL / OpenSBI\nM-mode"];
    r3 [label="U-Boot\nS-mode"];
    r4 [label="Linux\nS-mode", fillcolor="#E8F5EE", color="#009E73"];
    r0 -> r1 -> r2 -> r3 -> r4;
  }

  subgraph cluster_x86 {
    label="x86 + UEFI";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x0 [label="复位\n0xFFFF_FFF0", fillcolor="#FFF4E0", color="#D55E00"];
    x1 [label="SEC / PEI\n早期初始化"];
    x2 [label="DXE\n驱动分发"];
    x3 [label="BDS\n选启动项"];
    x4 [label="OS", fillcolor="#E8F5EE", color="#009E73"];
    x0 -> x1 -> x2 -> x3 -> x4;
  }
}
"""

SECURE_BOOT = r"""
digraph secure {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  fuse [label="eFuse / OTP\n公钥哈希、防回滚计数、调试授权位", fillcolor="#F5E6F0", color="#CC79A7"];
  rom  [label="BootROM（不可修改）\n信任根：用 eFuse 哈希校验公钥", fillcolor="#FFF4E0", color="#D55E00"];
  bl1  [label="BL1\n验签通过才执行"];
  bl2  [label="BL2\n验签 + 防回滚"];
  bl33 [label="BL33 / OS\n逐级验签", fillcolor="#E8F5EE", color="#009E73"];
  bad  [label="验签失败\n停止启动 / 进入恢复模式", fillcolor="#F2F2F2", color="#777777"];
  dbg  [label="调试授权\n未授权则锁调试口", fillcolor="#FFF9E8", color="#B8860B"];

  fuse -> rom [label="上电读取"];
  rom -> bl1 [label="哈希 + 签名"];
  bl1 -> bl2 [label="哈希 + 签名"];
  bl2 -> bl33 [label="哈希 + 签名"];
  rom -> bad [label="失败", style=dashed, color="#D55E00"];
  bl1 -> bad [style=dashed, color="#D55E00"];
  dbg -> rom [style=dashed, label="决定是否开放调试"];
}
"""

MULTICORE = r"""
digraph multicore {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_boot {
    label="Boot core（主核）";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    b0 [label="复位\n最先执行", fillcolor="#FFF4E0", color="#D55E00"];
    b1 [label="初始化时钟 / 内存\n建立栈与页表"];
    b2 [label="写 secondary 入口\n发 SEV / IPI / PSCI CPU_ON"];
    b3 [label="继续启动 OS", fillcolor="#E8F5EE", color="#009E73"];
    b0 -> b1 -> b2 -> b3;
  }

  subgraph cluster_sec {
    label="Secondary core（从核）";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    s0 [label="上电 / 复位\n停在等待循环", fillcolor="#FFF4E0", color="#D55E00"];
    s1 [label="poll release 地址\n或等待 PSCI 命令"];
    s2 [label="读入口地址\n设自己的栈 / MMU"];
    s3 [label="跳 entry\n进入 OS", fillcolor="#E8F5EE", color="#009E73"];
    s0 -> s1 -> s2 -> s3;
  }

  b2 -> s1 [label="release / IPI", style=dashed, constraint=false];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(BOOT_CHAIN, "3.19", "boot-chain", output_dir),
        save_dot(SECURE_BOOT, "3.19", "secure-boot", output_dir),
        save_dot(MULTICORE, "3.19", "multicore-boot", output_dir),
    ]
