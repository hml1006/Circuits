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


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TRANSLATION, "3.16", "va-translation", output_dir),
        save_dot(FAULT, "3.16", "page-fault-flow", output_dir),
    ]
