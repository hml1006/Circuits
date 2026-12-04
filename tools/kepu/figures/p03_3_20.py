"""3.20 MMU/MPU 与内存属性：页表格式、开启序列与 DMA 一致性。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.20"]

PAGE_TABLE = r"""
digraph pt {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.18;
  ranksep=0.26;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.07,0.04", fontsize=8.5];
  edge [color="#555555", penwidth=0.9, arrowsize=0.6, fontsize=8];

  subgraph cluster_arm {
    label="ARMv8-A：4KB 粒度，48 位 VA，4 级";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    a0 [label="TTBR0_EL1\n页表基址", fillcolor="#FFF4E0", color="#D55E00"];
    a1 [label="L0\nVA[47:39]"];
    a2 [label="L1\nVA[38:30]"];
    a3 [label="L2\nVA[29:21]"];
    a4 [label="L3\nVA[20:12]"];
    a5 [label="4KB 页\nVA[11:0]", fillcolor="#E8F5EE", color="#009E73"];
    a0 -> a1 -> a2 -> a3 -> a4 -> a5;
  }

  subgraph cluster_rv {
    label="RISC-V Sv39：39 位 VA，3 级";
    fontsize=10.5; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="satp\nMODE / ASID / PPN", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="L2\nVA[38:30]"];
    r2 [label="L1\nVA[29:21]"];
    r3 [label="L0\nVA[20:12]"];
    r4 [label="4KB 页\nVA[11:0]", fillcolor="#E8F5EE", color="#009E73"];
    r0 -> r1 -> r2 -> r3 -> r4;
  }

  subgraph cluster_x86 {
    label="x86-64：4KB 页，4 级";
    fontsize=10.5; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x0 [label="CR3\nPML4 基址", fillcolor="#FFF4E0", color="#D55E00"];
    x1 [label="PML4\nVA[47:39]"];
    x2 [label="PDPT\nVA[38:30]"];
    x3 [label="PD\nVA[29:21]"];
    x4 [label="PT\nVA[20:12]"];
    x5 [label="4KB 页\nVA[11:0]", fillcolor="#E8F5EE", color="#009E73"];
    x0 -> x1 -> x2 -> x3 -> x4 -> x5;
  }
}
"""

MMU_ENABLE = r"""
digraph enable {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.25;
  ranksep=0.24;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.13,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  s0 [label="1. 建立页表\n映射代码、栈、MMIO、DRAM", fillcolor="#FFF4E0", color="#D55E00"];
  s1 [label="2. 配置 MAIR\nDevice / Normal 属性"];
  s2 [label="3. 配置 TCR\nT0SZ、TG0、IPS、粒度"];
  s3 [label="4. 写 TTBR0_EL1\n页表基址"];
  s4 [label="5. DSB SY\n确保表项对 page walk 可见"];
  s5 [label="6. 置 SCTLR_EL1.M = 1\n同时按需置 C / I", fillcolor="#E8F5EE", color="#009E73"];
  s6 [label="7. ISB\n清流水线，按新映射取指", fillcolor="#E8F5EE", color="#009E73"];

  s0 -> s1 -> s2 -> s3 -> s4 -> s5 -> s6;
}
"""

DMA = r"""
digraph dma {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_tx {
    label="发送：CPU 写、DMA 读";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    t0 [label="CPU 写缓冲区\n数据可能只在 D-cache", fillcolor="#FFF4E0", color="#D55E00"];
    t1 [label="clean D-cache\nDC CVAC / CLFLUSH"];
    t2 [label="启动 DMA 读"];
    t3 [label="DMA 从内存取数", fillcolor="#E8F5EE", color="#009E73"];
    t0 -> t1 -> t2 -> t3;
  }

  subgraph cluster_rx {
    label="接收：DMA 写、CPU 读";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="DMA 写内存", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="invalidate D-cache\nDC CIVAC / CLFLUSH"];
    r2 [label="CPU 读缓冲区\n不会命中旧行", fillcolor="#E8F5EE", color="#009E73"];
    r0 -> r1 -> r2;
  }

  tx [label="若顺序反了：DMA 读到旧内存", shape=note, fillcolor="#F5E6F0", color="#CC79A7", fontsize=9];
  rx [label="若顺序反了：CPU 读到旧缓存行", shape=note, fillcolor="#F5E6F0", color="#CC79A7", fontsize=9];
  t1 -> tx [style=dashed, arrowhead=none];
  r1 -> rx [style=dashed, arrowhead=none];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PAGE_TABLE, "3.20", "page-table-formats", output_dir),
        save_dot(MMU_ENABLE, "3.20", "mmu-enable", output_dir),
        save_dot(DMA, "3.20", "dma-coherence", output_dir),
    ]
