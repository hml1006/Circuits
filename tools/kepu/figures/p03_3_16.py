"""3.16 虚拟内存与存储管理：地址转换路径与缺页处理流程。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot

CHAPTERS = ["3.16"]

TRANSLATION = r"""
digraph translate {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.34;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  va [label="虚拟地址 VA\nVPN | 页内偏移", fillcolor="#FFF4E0", color="#D55E00"];
  split [label="拆分\nVPN / Offset", shape=diamond, fillcolor="#FFF9E8", color="#B8860B"];
  tlb [label="TLB 查找\nVPN → PPN", fillcolor="#E8F5EE", color="#009E73"];
  hit [label="TLB 命中？", shape=diamond, fillcolor="#E8F5EE", color="#009E73"];
  walk [label="页表遍历 Page Walk\n（多级页表，可能查 walk cache）", fillcolor="#F5E6F0", color="#CC79A7"];
  pte [label="PTE：PPN + 权限\n检查 R/W/X、U/S", fillcolor="#F5E6F0", color="#CC79A7"];
  pa [label="物理地址 PA\nPPN | 页内偏移"];
  l1 [label="L1 Cache\n物理标签比较", fillcolor="#E8F5EE", color="#009E73"];
  dmem [label="主存 / 下一级", fillcolor="#F2F2F2", color="#777777"];

  va -> split;
  split -> tlb [label="VPN"];
  tlb -> hit;
  hit -> pa [label="是：命中"];
  hit -> walk [label="否：未命中"];
  walk -> pte;
  pte -> pa [label="得到 PPN"];
  pte -> tlb [label="填充 TLB", style=dashed, constraint=false];
  split -> l1 [label="Offset 并行索引", style=dashed, constraint=false];
  pa -> l1;
  l1 -> dmem [label="缺失"];
}
"""

FAULT = r"""
digraph page_fault {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  ins  [label="执行 LDR x1, [x0]\nVA = 0x0000_2000", fillcolor="#FFF4E0", color="#D55E00"];
  chk  [label="MMU 查 PTE\nV=0 或权限不符", fillcolor="#F5E6F0", color="#CC79A7"];
  trap [label="触发缺页异常\ntrap 进入内核", fillcolor="#F5E6F0", color="#CC79A7"];
  legal[label="检查地址是否合法\n（属于进程映射？）"];
  alloc[label="分配物理页帧\n（或从页缓存取页）"];
  disk [label="从磁盘 / 文件读入\n4 KiB 数据"];
  upd  [label="更新 PTE：PPN、V=1、权限\n失效 TLB（TLBI / INVLPG）", fillcolor="#E8F5EE", color="#009E73"];
  ret  [label="返回用户态\n重新执行同一条 LDR", fillcolor="#E8F5EE", color="#009E73"];
  done [label="LDR 成功：x1 得到数据", fillcolor="#E8F5EE", color="#009E73"];

  ins -> chk -> trap -> legal -> alloc -> disk -> upd -> ret -> done;
  legal -> kill [label="非法：SIGSEGV", style=dashed, color="#D55E00"];
  kill [label="终止进程", fillcolor="#F2F2F2", color="#777777"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.16）：位域、访存路径、时序与机制图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, bitfield, heatmap, panel_grid, save, timing

TWO_PROCS = r"""
digraph two_procs {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.22;
  ranksep=0.75;
  label="程序看到连续虚拟地址，物理页帧却分散；同一物理页可被两个进程共享";
  labelloc=t;
  fontsize=11;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_a {
    label="进程 A 的虚拟地址空间（连续）";
    fontsize=10; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    a0 [label="VA 0x0000\n代码页"];
    a1 [label="VA 0x1000\n数据页"];
    a2 [label="VA 0x2000\n共享库页", fillcolor="#FFF4E0", color="#D55E00"];
  }
  subgraph cluster_b {
    label="进程 B 的虚拟地址空间（连续）";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    b0 [label="VA 0x0000\n代码页"];
    b1 [label="VA 0x1000\n数据页"];
    b2 [label="VA 0x2000\n共享库页", fillcolor="#FFF4E0", color="#D55E00"];
  }
  subgraph cluster_pa {
    label="物理内存（页帧分散）";
    fontsize=10; fontcolor="#999999"; style="rounded,dashed"; color="#999999";
    p1 [label="页帧 0x0A\nA 代码", fillcolor="#F2F2F2", color="#777777"];
    p2 [label="页帧 0x13\nB 代码", fillcolor="#F2F2F2", color="#777777"];
    p3 [label="页帧 0x2C\n共享库（只读）", fillcolor="#FFF4E0", color="#D55E00"];
    p4 [label="页帧 0x35\nA 数据", fillcolor="#F2F2F2", color="#777777"];
    p5 [label="页帧 0x41\nB 数据", fillcolor="#F2F2F2", color="#777777"];
  }
  a0 -> p1;
  a1 -> p4;
  a2 -> p3;
  b0 -> p2;
  b1 -> p5;
  b2 -> p3;
}
"""

TLB_PATH = r"""
digraph tlb_path {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_hit {
    label="TLB 命中：只要 1 次访存";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    h0 [label="查 TLB\nVPN 命中", fillcolor="#FFF4E0", color="#D55E00"];
    h1 [label="访存 1/1\n读出数据", fillcolor="#E8F5EE", color="#009E73"];
    h0 -> h1 [label="PPN + offset"];
  }
  subgraph cluster_miss {
    label="TLB 未命中：page walk 2 次 + 读数据 1 次 = 3 次访存";
    fontsize=10; fontcolor="#CC79A7"; style="rounded,dashed"; color="#CC79A7";
    m0 [label="查 TLB\n未命中", fillcolor="#FFF4E0", color="#D55E00"];
    m1 [label="访存 1/3\n读一级 PTE", fillcolor="#F5E6F0", color="#CC79A7"];
    m2 [label="访存 2/3\n读二级 PTE", fillcolor="#F5E6F0", color="#CC79A7"];
    m3 [label="访存 3/3\n读出数据", fillcolor="#E8F5EE", color="#009E73"];
    m0 -> m1 [label="一级索引"];
    m1 -> m2 [label="二级索引"];
    m2 -> m3 [label="得到 PPN"];
  }
}
"""

VIPT_PIPT = r"""
digraph vipt_pipt {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.22;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.09,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_vipt {
    label="VIPT：用 VA 低位索引 Cache，与 TLB 并行";
    fontsize=10; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    v0 [label="VA"];
    v1 [label="TLB 翻译\nVPN 到 PPN", fillcolor="#FFF4E0", color="#D55E00"];
    v2 [label="Cache 索引\n用 VA 低 12 位", fillcolor="#FFF4E0", color="#D55E00"];
    v3 [label="比较物理标签", fillcolor="#E8F5EE", color="#009E73"];
    v4 [label="命中给出数据", fillcolor="#E8F5EE", color="#009E73"];
    v0 -> v1 [label="VPN"];
    v0 -> v2 [label="offset 低位"];
    v1 -> v3 [label="物理标签"];
    v2 -> v3 [label="读出的标签与数据"];
    v3 -> v4 [label="相等"];
  }

  subgraph cluster_pipt {
    label="PIPT：先翻译，再查 Cache（串行）";
    fontsize=10; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    p0 [label="VA"];
    p1 [label="TLB 翻译\nVPN 到 PPN", fillcolor="#FFF4E0", color="#D55E00"];
    p2 [label="物理地址 PA"];
    p3 [label="Cache 索引\n读标签与数据"];
    p4 [label="比较物理标签", fillcolor="#E8F5EE", color="#009E73"];
    p0 -> p1 -> p2 -> p3 -> p4;
  }
}
"""

COW = r"""
digraph cow {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.25;
  ranksep=0.6;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_after {
    label="父进程写入之后：触发写保护，复制出新页";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    pa1 [label="父进程 VA 0x2000"];
    cb1 [label="子进程 VA 0x2000"];
    pg1 [label="物理页 0x1B\n新副本，可写", fillcolor="#E8F5EE", color="#009E73"];
    pg2 [label="物理页 0x0A\n仍只读，归子进程", fillcolor="#FFF4E0", color="#D55E00"];
    pa1 -> pg1 [label="改页表指向新页"];
    cb1 -> pg2 [label="不变"];
  }

  subgraph cluster_before {
    label="fork 之后：父子共享同一物理页，PTE 都标只读";
    fontsize=10; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    pa0 [label="父进程 VA 0x2000"];
    cb0 [label="子进程 VA 0x2000"];
    pg0 [label="物理页 0x0A\n只读，引用计数 = 2", fillcolor="#FFF4E0", color="#D55E00"];
    pa0 -> pg0 [label="读：直接共享"];
    cb0 -> pg0 [label="读：直接共享"];
  }
}
"""

MMAP = r"""
digraph mmap {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.25;
  ranksep=0.7;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_va {
    label="进程虚拟地址空间（mmap 映射区）";
    fontsize=10; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    v0 [label="VA 0x4000_0000\n映射页 0"];
    v1 [label="VA 0x4000_1000\n映射页 1"];
    v2 [label="VA 0x4000_2000\n映射页 2（尚未读入）", fillcolor="#FFF4E0", color="#D55E00"];
    v3 [label="VA 0x4000_3000\n映射页 3"];
  }
  subgraph cluster_file {
    label="文件 libfoo.so（按页存放）";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    f0 [label="文件页 0", fillcolor="#F2F2F2", color="#777777"];
    f1 [label="文件页 1", fillcolor="#F2F2F2", color="#777777"];
    f2 [label="文件页 2", fillcolor="#F2F2F2", color="#777777"];
    f3 [label="文件页 3", fillcolor="#F2F2F2", color="#777777"];
  }
  v0 -> f0 [label="页表项"];
  v1 -> f1 [label="页表项"];
  v2 -> f2 [label="缺页时读入", style=dashed, color="#D55E00"];
  v3 -> f3 [label="页表项"];
}
"""

ASID = r"""
digraph asid {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.25;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.6, fontsize=8.5];

  subgraph cluster_no {
    label="没有 ASID：每次切进程都清空 TLB";
    fontsize=10; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    n0 [label="TLB 里全是进程 A 的翻译"];
    n1 [label="切换到 B：写 CR3\nTLB 全部失效", fillcolor="#F2F2F2", color="#777777"];
    n2 [label="B 的每次访存都 page walk", fillcolor="#F5E6F0", color="#CC79A7"];
    n0 -> n1 [label="切进程"];
    n1 -> n2;
  }

  subgraph cluster_yes {
    label="有 ASID / PCID：TLB 项带地址空间标签";
    fontsize=10; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    y0 [label="TLB 项 = ASID + VPN + PPN\nA: 0x80401 到 0x00A3C\nB: 0x80401 到 0x00B10"];
    y1 [label="切换时只改当前 ASID\n旧项保留不失效"];
    y2 [label="切回 A：直接命中", fillcolor="#E8F5EE", color="#009E73"];
    y0 -> y1 [label="切进程"];
    y1 -> y2 [label="切回"];
  }
}
"""


def _two_procs(output_dir: Path | None) -> Path:
    """1. 虚拟内存：两个进程各自连续 VA 映射到分散物理页，共享库页共用。"""
    return save_dot(TWO_PROCS, "3.16", "vm-two-procs", output_dir)


def _addr_split(output_dir: Path | None) -> Path:
    """2.1 地址拆分：VPN 查表换成 PPN，offset 原样保留（例 0x8040_1234 到 0x00A3_C234）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.8, height=2.2)
    bitfield(
        ax1,
        [
            {"name": "虚拟页号 VPN（20 位）", "hi": 31, "lo": 12, "val": "0x80401", "color": PRIMARY},
            {"name": "页内偏移 offset（12 位）", "hi": 11, "lo": 0, "val": "0x234", "color": SKY},
        ],
        width=32, y=0.0, h=0.8, bit_ticks=False,
    )
    ax1.set_title("虚拟地址 0x8040_1234：高位是页号，低 12 位是页内偏移", fontsize=10)
    ax1.set_ylim(-0.95, 1.5)
    ax1.text(16, -0.68, "VPN 当页表索引，查出 PPN；offset 的 12 位不翻译，原样复制到物理地址", ha="center", fontsize=8.5)
    bitfield(
        ax2,
        [
            {"name": "物理页号 PPN（20 位）", "hi": 31, "lo": 12, "val": "0x00A3C", "color": GREEN},
            {"name": "页内偏移 offset（12 位，不变）", "hi": 11, "lo": 0, "val": "0x234", "color": SKY},
        ],
        width=32, y=0.0, h=0.8, bit_ticks=False,
    )
    ax2.set_title("物理地址 0x00A3_C234：PPN x 4096 + 0x234", fontsize=10)
    ax2.set_ylim(-0.95, 1.5)
    ax2.text(16, -0.68, "0x00A3C x 0x1000 = 0x00A3_C000，再加偏移 0x234 得到 0x00A3_C234", ha="center", fontsize=8.5)
    return save(fig, "3.16", "vm-addr-split", output_dir)


def _tlb_path(output_dir: Path | None) -> Path:
    """2.2 TLB 命中 1 次访存 vs 未命中 page walk 2 次 + 数据 1 次。"""
    return save_dot(TLB_PATH, "3.16", "vm-tlb-path", output_dir)


def _split_32bit(output_dir: Path | None) -> Path:
    """2.3 32 位地址在 4 KiB 页、两级页表下的 10 | 10 | 12 划分（例 0x8040_1234）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=2.1)
    bitfield(
        ax,
        [
            {"name": "一级页号（10 位）", "hi": 31, "lo": 22, "val": "0x201", "color": PRIMARY},
            {"name": "二级页号（10 位）", "hi": 21, "lo": 12, "val": "0x001", "color": SKY},
            {"name": "页内偏移 offset（12 位）", "hi": 11, "lo": 0, "val": "0x234", "color": GREEN},
        ],
        width=32, y=0.0, h=0.8, bit_ticks=False,
    )
    ax.set_title("32 位虚拟地址 0x8040_1234：10 位 | 10 位 | 12 位", fontsize=10)
    ax.set_ylim(-0.95, 1.5)
    ax.text(16, -0.68, "每级 2^10 = 1024 项，每项 4 B，一张表 4 KiB；12 位偏移对应 2^12 = 4096 B 页", ha="center", fontsize=8.5)
    return save(fig, "3.16", "vm-32bit-split", output_dir)


def _walk_example(output_dir: Path | None) -> Path:
    """走一遍：0x8040_1234 的两级页表翻译，四步标出查表地址、PTE 内容与 PA 拼接。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.4)
    bitfield(
        ax,
        [
            {"name": "一级索引", "hi": 31, "lo": 22, "val": "0x201", "color": PRIMARY},
            {"name": "二级索引", "hi": 21, "lo": 12, "val": "0x001", "color": SKY},
            {"name": "偏移", "hi": 11, "lo": 0, "val": "0x234", "color": GREEN},
        ],
        width=32, y=3.2, h=0.8, bit_ticks=False,
    )
    ax.text(16, 4.25, "VA = 0x8040_1234：先拆成三段，索引乘以 4 就是表内字节偏移", ha="center", fontsize=9)
    boxes = [
        (0.6, "1 拆分", "一级索引 = 0x201\n二级索引 = 0x001\n偏移 = 0x234", "#EAF2F8", PRIMARY),
        (8.6, "2 查一级页表", "基址 0x0010_0000\n+ 0x201 x 4\n= 0x0010_0804\nPTE -> 二级表 0x0025_0000", "#EAF2F8", PRIMARY),
        (16.6, "3 查二级页表", "0x0025_0000 + 0x001 x 4\n= 0x0025_0004\nPTE: PPN = 0x00A3C\nV = 1（有效）", "#F5E6F0", PURPLE),
        (24.6, "4 拼物理地址", "0x00A3C x 0x1000\n= 0x00A3_C000\n+ 偏移 0x234\nPA = 0x00A3_C234", "#E8F5EE", GREEN),
    ]
    for x, head, body, fc, ec in boxes:
        ax.add_patch(Rectangle((x, -0.2), 7.2, 2.2, facecolor=fc, edgecolor=ec, lw=1.2))
        ax.text(x + 3.6, 1.72, head, ha="center", va="center", fontsize=9.5, color=ec)
        ax.text(x + 3.6, 0.72, body, ha="center", va="center", fontsize=8.2)
    for x in (7.8, 15.8, 23.8):
        arrow(ax, (x + 0.05, 0.9), (x + 0.75, 0.9), color=GREY, lw=1.2)
    ax.text(16, -0.75, "TLB 未命中：2 次页表访存 + 1 次数据访存 = 3 次；TLB 命中：只剩最后 1 次数据访存",
            ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(-0.5, 32.5)
    ax.set_ylim(-1.4, 4.9)
    ax.set_title("走一遍：VA 0x8040_1234 经两级页表变成 PA 0x00A3_C234", fontsize=10)
    return save(fig, "3.16", "vm-walk-example", output_dir)


def _multilevel_table(output_dir: Path | None) -> Path:
    """3.1 单级页表整张分配 vs 两级页表只分配用到的子树（32 位、4 KiB 页、4 B 表项）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.2)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.add_patch(Rectangle((1.0, 2.6), 8.0, 2.4, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(5.0, 4.35, "单级页表", ha="center", va="center", fontsize=10)
    ax1.text(5.0, 3.35, "2^20 项 x 4 B = 4 MiB\n连续内存，必须整张分配", ha="center", va="center", fontsize=8.5)
    ax1.text(5.0, 1.75, "哪怕只用几页，也要为\n整个 4 GiB 空间建表", ha="center", va="center", fontsize=9, color="#555555")
    ax1.text(5.0, 0.55, "占用：4 MiB", ha="center", fontsize=10, color=SECONDARY)
    ax1.set_title("单级页表：整张表常驻", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 7)
    ax2.axis("off")
    ax2.add_patch(Rectangle((1.0, 4.6), 8.0, 1.2, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax2.text(5.0, 5.2, "一级页表 1024 项 = 4 KiB（常驻）", ha="center", va="center", fontsize=9)
    for i in range(2):
        x = 0.5 + i * 3.0
        ax2.add_patch(Rectangle((x, 2.2), 2.6, 1.2, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
        ax2.text(x + 1.3, 2.8, "二级表 #%d\n4 KiB" % i, ha="center", va="center", fontsize=8.5)
        arrow(ax2, (x + 1.3, 4.6), (x + 1.3, 3.4), color=GREY, lw=1.0)
    ax2.add_patch(Rectangle((6.5, 2.2), 3.0, 1.2, facecolor="#F2F2F2", edgecolor=GREY, lw=1.0, ls="--"))
    ax2.text(8.0, 2.8, "其余 1022 项\n不分配，不占内存", ha="center", va="center", fontsize=8)
    ax2.text(5.0, 1.2, "占用：4 KiB + 2 x 4 KiB = 12 KiB", ha="center", fontsize=10, color=GREEN)
    ax2.text(5.0, 0.4, "代价：多走一级页表，靠 TLB 与 page walk cache 补偿", ha="center", fontsize=8, color="#555555")
    ax2.set_title("两级页表：只保留用到的子树", fontsize=10)
    return save(fig, "3.16", "vm-multilevel-table", output_dir)


def _huge_page(output_dir: Path | None) -> Path:
    """3.2 大页：同样 64 项 TLB，页越大能覆盖的内存越多（64 x 页大小）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.2)
    labels = ["4 KiB 页", "2 MiB 大页", "1 GiB 大页"]
    cover_mib = [64 * 4 / 1024, 64 * 2, 64 * 1024]
    txt = ["256 KiB", "128 MiB", "64 GiB"]
    colors = [GREY, PRIMARY, GREEN]
    y = np.arange(3)
    ax.barh(y, cover_mib, color=colors, height=0.5)
    ax.set_xscale("log")
    for i, (v, t) in enumerate(zip(cover_mib, txt)):
        ax.text(v * 1.3, i, t, va="center", fontsize=9)
    ax.set_yticks(y, labels)
    ax.set_xticks([0.25, 1, 4, 16, 64, 256, 1024, 4096, 16384, 65536],
                  ["0.25", "1", "4", "16", "64", "256", "1K", "4K", "16K", "64K"])
    ax.minorticks_off()
    ax.set_xlim(0.05, 2e6)
    ax.set_xlabel("64 项 TLB 能覆盖的内存（MiB，对数刻度）")
    ax.set_title("页越大，同样多的 TLB 项覆盖越多地址", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "3.16", "vm-huge-page", output_dir)


def _pte_format(output_dir: Path | None) -> Path:
    """3.3 典型 32 位 PTE 位域示意：PPN + V/R/W/X/U/S/A/D/C。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=2.2)
    bitfield(
        ax,
        [
            {"name": "PPN（物理页号）", "hi": 31, "lo": 12, "val": "0x00A3C", "color": PRIMARY},
            {"name": "C", "hi": 11, "lo": 10, "color": ORANGE},
            {"name": "D", "hi": 9, "lo": 9, "color": PURPLE},
            {"name": "A", "hi": 8, "lo": 8, "color": PURPLE},
            {"name": "U/S", "hi": 7, "lo": 7, "color": GREEN},
            {"name": "R/W/X", "hi": 6, "lo": 4, "color": SKY},
            {"name": "V", "hi": 3, "lo": 3, "color": ORANGE},
            {"name": "保留", "hi": 2, "lo": 0, "color": GREY},
        ],
        width=32, y=0.0, h=0.8, bit_ticks=False,
    )
    ax.set_title("典型 32 位 PTE（示意）：高位放 PPN，低位放权限与状态位", fontsize=10)
    ax.text(16, -0.42, "V 无效触发缺页；R/W/X、U/S 由 MMU 检查；A 访问位、D 脏位供换页算法（LRU 近似）", ha="center", fontsize=8.5)
    return save(fig, "3.16", "vm-pte-format", output_dir)


def _clock_algo(output_dir: Path | None) -> Path:
    """4.2 Clock 置换算法：环形指针扫描，R=1 清零后跳过，遇到 R=0 换出。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=5.2)
    ax.set_xlim(-2.9, 2.9)
    ax.set_ylim(-2.7, 2.9)
    ax.set_aspect("equal")
    ax.axis("off")
    pages = [("页 3", 1), ("页 7", 1), ("页 1", 0), ("页 5", 0), ("页 2", 1), ("页 9", 0), ("页 4", 1), ("页 8", 0)]
    n = len(pages)
    radius = 1.6
    pts = []
    for k in range(n):
        ang = np.deg2rad(90 - k * 360 / n)
        pts.append((radius * np.cos(ang), radius * np.sin(ang)))
    for k, ((name, r), (x, y)) in enumerate(zip(pages, pts)):
        if k == 2:
            fc, ec = "#FBE5E0", SECONDARY
        elif r == 1:
            fc, ec = "#FFF4E0", ORANGE
        else:
            fc, ec = "#E8F5EE", GREEN
        ax.text(x, y, "%s\nR=%d" % (name, r), ha="center", va="center", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.32", facecolor=fc, edgecolor=ec, lw=1.3))
    a0, a1 = np.deg2rad(128), np.deg2rad(52)
    ax.annotate("", xy=(2.25 * np.cos(a1), 2.25 * np.sin(a1)), xytext=(2.25 * np.cos(a0), 2.25 * np.sin(a0)),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4, connectionstyle="arc3,rad=-0.35"))
    ax.text(0, 2.5, "扫描方向（顺时针）", ha="center", fontsize=9, color="#555555")
    ax.annotate("", xy=(0.95, 0.0), xytext=(0.0, 0.0), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(0.55, 0.16, "指针", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0, -2.5, "第 3 个框 R=0：换出该页，装入新页并置 R=1，指针前移一格", ha="center", fontsize=8.5)
    ax.set_title("Clock 算法：R=1 的页清零后给第二次机会，R=0 的页被换出", fontsize=9.5)
    return save(fig, "3.16", "vm-clock", output_dir)


def _thrashing(output_dir: Path | None) -> Path:
    """4.3 抖动：并发进程数超过物理内存能装下的工作集后，CPU 利用率骤降（示意曲线）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.4)
    x = np.arange(1, 11)
    y = np.array([22, 44, 62, 76, 85, 88, 74, 48, 28, 16])
    ax.plot(x, y, color=PRIMARY, lw=2.0, marker="o", ms=5, label="CPU 利用率")
    ax.axvspan(6.5, 10.5, color="#FBE5E0", lw=0)
    ax.axvline(6.2, color=SECONDARY, ls="--", lw=1.2)
    ax.text(6.05, 97, "拐点：工作集刚好装下", ha="right", color=SECONDARY, fontsize=9)
    ax.text(8.3, 82, "抖动区\n工作集 > 可用物理内存\nCPU 大部分时间在等磁盘", ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0.5, 10.5)
    ax.set_ylim(0, 108)
    ax.set_xlabel("同时驻留的进程数（多道程序度）")
    ax.set_ylabel("CPU 利用率（%）")
    ax.set_title("进程不是越多越好：塞过头就进入抖动", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "3.16", "vm-thrashing", output_dir)


def _vipt_pipt(output_dir: Path | None) -> Path:
    """5.1 PIPT 串行路径 vs VIPT 并行路径。"""
    return save_dot(VIPT_PIPT, "3.16", "vm-vipt-pipt", output_dir)


def _alias(output_dir: Path | None) -> Path:
    """5.2 别名：索引位越过页内偏移进入 VPN（bit 12）时，同一物理页进入两个 Cache 组。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.0, height=2.2)
    bitfield(
        ax1,
        [
            {"name": "VPN 低位", "hi": 15, "lo": 12, "val": "0x1", "color": ORANGE},
            {"name": "页内偏移 [11:5]", "hi": 11, "lo": 5, "val": "0x11", "color": SKY},
            {"name": "行内 [4:0]", "hi": 4, "lo": 0, "val": "0x14", "color": GREEN},
        ],
        width=16, y=0.0, h=0.8, bit_ticks=False,
    )
    ax1.set_title("VA1 = 0x8040_1234 的低 16 位：bit 12 在 VPN 里，值为 1", fontsize=10)
    ax1.text(8, -0.45, "8 KiB Cache（32 B 行）用 bit [12:5] 做索引：索引 = 0x91", ha="center", fontsize=8.5, color=SECONDARY)
    bitfield(
        ax2,
        [
            {"name": "VPN 低位", "hi": 15, "lo": 12, "val": "0x0", "color": ORANGE},
            {"name": "页内偏移 [11:5]", "hi": 11, "lo": 5, "val": "0x11", "color": SKY},
            {"name": "行内 [4:0]", "hi": 4, "lo": 0, "val": "0x14", "color": GREEN},
        ],
        width=16, y=0.0, h=0.8, bit_ticks=False,
    )
    ax2.set_title("VA2 = 0x9000_0234 的低 16 位：同一物理页，但 bit 12 为 0", fontsize=10)
    ax2.text(8, -0.45, "索引 = 0x11：与 VA1 不同组，同一份数据在 Cache 里存了两份 -> 别名", ha="center", fontsize=8.5, color=SECONDARY)
    return save(fig, "3.16", "vm-alias", output_dir)


def _vipt_timing(output_dir: Path | None) -> Path:
    """5.3 VIPT 访存时序：TLB 翻译与 Cache 索引并行，之后才比较物理标签。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.2)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 4.5, "period": 1},
        {"name": "TLB 查 VPN", "kind": "levels", "levels": [(0, 1.0, 1), (1.0, 4.5, 0)], "color": PRIMARY},
        {"name": "Cache 索引（VA 低位）", "kind": "levels", "levels": [(0, 1.0, 1), (1.0, 4.5, 0)], "color": SECONDARY},
        {"name": "物理标签比较", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 2.4, 1), (2.4, 4.5, 0)], "color": GREEN},
        {"name": "数据返回", "kind": "levels", "levels": [(0, 2.4, 0), (2.4, 3.4, 1), (3.4, 4.5, 0)], "color": ORANGE,
         "xlabel": "时间（周期）"},
    ]
    timing(
        ax,
        rows,
        t_max=4.5,
        phases=[(0, 1.0, "并行：TLB + 索引"), (1.0, 2.4, "比较标签"), (2.4, 3.4, "返回数据")],
    )
    for t, label in ((1.0, "两路同时完成"), (2.4, "标签命中")):
        ax.axvline(t, color=ORANGE, ls="--", lw=1.0)
        ax.text(t, 0.68, label, ha="center", va="bottom", fontsize=9, color=ORANGE)
    ax.set_ylim(-5.6, 1.25)
    ax.set_title("VIPT 时序：翻译与索引并行，标签比较在后", fontsize=10)
    return save(fig, "3.16", "vm-vipt-timing", output_dir)


def _perm_check(output_dir: Path | None) -> Path:
    """6.1 权限保护：MMU 按 PTE 权限位逐项比对，任一项不符就触发异常。"""
    headers = ["访问尝试", "PTE 中的位", "MMU 检查", "结果"]
    rows = [
        ["用户读自己的数据页", "U=1, R=1", "U/S 匹配，R=1", "允许：正常读出数据"],
        ["用户写只读页（代码段）", "U=1, W=0", "W 位为 0", "异常：写保护错误"],
        ["用户执行 NX 页", "U=1, X=0（NX 置位）", "X 位为 0", "异常：取指被拒绝"],
        ["用户读内核页", "U=0（内核页）", "U/S 不匹配", "异常：特权级不符"],
    ]
    data = [headers] + rows
    nr, nc = len(data), len(headers)
    colors = []
    for r in range(nr):
        for c in range(nc):
            if r == 0:
                colors.append("#FDEBD0")
            elif r == 1:
                colors.append("#E8F5EE")
            else:
                colors.append("#FBE5E0")
    fig, (ax,) = panel_grid(1, width=9.6, height=2.6)
    heatmap(ax, [[0] * nc for _ in range(nr)], texts=data, cell_colors=colors, fontsize=9)
    ax.axis("off")
    ax.set_title("MMU 按 PTE 权限位逐项检查：任何一项不通过就触发异常", fontsize=10)
    return save(fig, "3.16", "vm-perm-check", output_dir)


def _cow(output_dir: Path | None) -> Path:
    """6.2 写时复制：fork 后共享只读页，任一方写入才复制新页。"""
    return save_dot(COW, "3.16", "vm-cow", output_dir)


def _mmap(output_dir: Path | None) -> Path:
    """6.3 内存映射文件：VA 映射区的页对应文件页，访问未读入页时缺页读入。"""
    return save_dot(MMAP, "3.16", "vm-mmap", output_dir)


def _asid(output_dir: Path | None) -> Path:
    """7. ASID/PCID：TLB 项带地址空间标签，切进程不必全量刷新。"""
    return save_dot(ASID, "3.16", "vm-asid", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TRANSLATION, "3.16", "va-translation", output_dir),
        save_dot(FAULT, "3.16", "page-fault-flow", output_dir),
        _two_procs(output_dir),
        _addr_split(output_dir),
        _tlb_path(output_dir),
        _split_32bit(output_dir),
        _walk_example(output_dir),
        _multilevel_table(output_dir),
        _huge_page(output_dir),
        _pte_format(output_dir),
        _clock_algo(output_dir),
        _thrashing(output_dir),
        _vipt_pipt(output_dir),
        _alias(output_dir),
        _vipt_timing(output_dir),
        _perm_check(output_dir),
        _cow(output_dir),
        _mmap(output_dir),
        _asid(output_dir),
    ]
