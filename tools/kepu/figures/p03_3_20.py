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


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.20）：位域、对照矩阵、时序与走查
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import PRIMARY, SECONDARY
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, bitfield, heatmap, panel_grid, save

C_FRONT = "#EAF2F8"
C_ISSUE = "#FFF4E0"
C_EXEC = "#E8F5EE"
C_WARN = "#FBE4E0"
C_GREY = "#F2F2F2"


def _box(ax, x, y, w, h, text, fc=C_FRONT, ec=PRIMARY, fs=9, lw=1.2, tc="#222222", z=2):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0,rounding_size=%.2f" % (min(w, h) * 0.12),
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            zorder=z + 1, linespacing=1.35)


def _arr(ax, p0, p1, text=None, color="#555555", lw=1.3, ls="-", fs=8.2, off=(0, 0),
         tpos=0.5, style="-|>", z=1, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=11, color=color, linewidth=lw,
            linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad, shrinkA=1.5, shrinkB=1.5,
            zorder=z,
        )
    )
    if text:
        mx = p0[0] + (p1[0] - p0[0]) * tpos + off[0]
        my = p0[1] + (p1[1] - p0[1]) * tpos + off[1]
        ax.text(mx, my, text, color=color, fontsize=fs, ha="center", va="center", zorder=z + 1)


def _armv8_va_split(output_dir: Path | None) -> Path:
    """ARMv8 48 位 VA 的 5 段拆分（2.1 配图）：例 0x0000_1234_5678_9ABC。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=2.8)
    bitfield(ax, [
        {"name": "L0 索引", "hi": 47, "lo": 39, "val": "000100100", "color": PRIMARY},
        {"name": "L1 索引", "hi": 38, "lo": 30, "val": "011010001", "color": SKY},
        {"name": "L2 索引", "hi": 29, "lo": 21, "val": "010110011", "color": GREEN},
        {"name": "L3 索引", "hi": 20, "lo": 12, "val": "110001001", "color": ORANGE},
        {"name": "页内偏移", "hi": 11, "lo": 0, "val": "1010 1011 1100", "color": PURPLE},
    ], width=48, y=1.0, h=0.9, bit_ticks=False)
    ax.set_ylim(-1.9, 3.4)
    ax.set_title("ARMv8 48 位虚拟地址：4 个 9 位索引 + 12 位页内偏移", fontsize=10.5)
    ax.text(24, 0.55, "每段 9 位 -> 512 个表项；每项 8 字节 -> 512 x 8 B = 4KB，正好一页",
            ha="center", va="top", fontsize=8.6, color="#333333")
    ax.text(24, -0.45,
            "例：VA = 0x0000_1234_5678_9ABC  ->  L0=36 (0x024)，L1=209 (0x0D1)，L2=179 (0x0B3)，L3=393 (0x189)，偏移=0xABC\n"
            "查表：TTBR0_EL1 指向 L0 表 -> 用 L0 索引取 L1 表基址 -> 再查 L1、L2、L3 -> L3 表项给出 4KB 物理页基址 -> 加偏移得物理地址",
            ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.6)
    return save(fig, "3.20", "armv8-va-split", output_dir)


def _armv8_desc_bits(output_dir: Path | None) -> Path:
    """ARMv8 64 位页表描述符位域（2.2 配图）：分高、低两个 32 位条。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=4.4)
    bitfield(ax, [
        {"name": "忽略", "hi": 63, "lo": 55, "color": GREY},
        {"name": "UXN", "hi": 54, "lo": 54, "color": ORANGE},
        {"name": "PXN", "hi": 53, "lo": 53, "color": ORANGE},
        {"name": "C", "hi": 52, "lo": 52, "color": SKY},
        {"name": "DBM", "hi": 51, "lo": 51, "color": SKY},
        {"name": "忽略", "hi": 50, "lo": 48, "color": GREY},
        {"name": "输出地址 [47:32]", "hi": 47, "lo": 32, "color": GREEN},
    ], width=64, y=1.8, h=0.8, bit_ticks=False)
    bitfield(ax, [
        {"name": "输出地址 [31:12]", "hi": 31, "lo": 12, "color": GREEN},
        {"name": "nG", "hi": 11, "lo": 11, "color": PURPLE},
        {"name": "AF", "hi": 10, "lo": 10, "color": PURPLE},
        {"name": "SH", "hi": 9, "lo": 8, "color": SKY},
        {"name": "AP", "hi": 7, "lo": 6, "color": SKY},
        {"name": "NS", "hi": 5, "lo": 5, "color": ORANGE},
        {"name": "AttrIndx", "hi": 4, "lo": 2, "color": ORANGE},
        {"name": "T", "hi": 1, "lo": 1, "color": PRIMARY},
        {"name": "V", "hi": 0, "lo": 0, "color": PRIMARY},
    ], width=32, y=0.0, h=0.8, bit_ticks=False)
    ax.set_xlim(-6.8, 32.8)
    ax.set_ylim(-1.95, 3.45)
    ax.text(-0.8, 2.2, "位 63..32", ha="right", va="center", fontsize=8.6, color="#333333")
    ax.text(-0.8, 0.4, "位 31..0", ha="right", va="center", fontsize=8.6, color="#333333")
    ax.set_title("ARMv8 64 位页表描述符：低 12 位决定怎么翻译，高位决定能不能执行", fontsize=10.5)
    ax.text(-6.5, -0.42,
            "低位 [11:0]：V[0] 有效；T[1] Table/Block，1 指向下一级表、0 块映射；AttrIndx[4:2] 选 MAIR 属性；NS[5] 安全/非安全；AP[7:6] 读写与 EL0 权限\n"
            "SH[9:8] 共享域；AF[10] 访问标志，为 0 触发 Access Flag fault；nG[11] 非全局（按 ASID 区分）；高位：UXN[54] 用户态不可执行，PXN[53] 特权态不可执行\n"
            "C[52] 连续表项提示（减少 TLB 项），DBM[51] 脏位管理；输出地址 [47:12] 共 36 位给出下一级表或物理页基址（低 12 位隐含为 0）",
            ha="left", va="top", fontsize=8.0, color="#333333", linespacing=1.6)
    return save(fig, "3.20", "armv8-desc-bits", output_dir)


def _mair_bits(output_dir: Path | None) -> Path:
    """MAIR_EL1 的 8 个 8 位字段与 AttrIndx 选择（2.3 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.2, width_ratios=[1.15, 1.0])
    bitfield(ax1, [
        {"name": "Attr7", "hi": 63, "lo": 56, "val": "00000000", "color": GREY},
        {"name": "Attr6", "hi": 55, "lo": 48, "val": "00000000", "color": GREY},
        {"name": "Attr5", "hi": 47, "lo": 40, "val": "00000000", "color": GREY},
        {"name": "Attr4", "hi": 39, "lo": 32, "val": "00000000", "color": GREY},
    ], width=64, y=1.7, h=0.85, bit_ticks=False)
    bitfield(ax1, [
        {"name": "Attr3", "hi": 31, "lo": 24, "val": "11111111", "color": GREEN},
        {"name": "Attr2", "hi": 23, "lo": 16, "val": "01000100", "color": SKY},
        {"name": "Attr1", "hi": 15, "lo": 8, "val": "00000100", "color": ORANGE},
        {"name": "Attr0", "hi": 7, "lo": 0, "val": "00000000", "color": PURPLE},
    ], width=32, y=0.0, h=0.85, bit_ticks=False)
    ax1.set_xlim(-5.5, 32.8)
    ax1.set_ylim(-2.4, 3.35)
    ax1.text(-0.8, 2.1, "位 63..32", ha="right", va="center", fontsize=8.4)
    ax1.text(-0.8, 0.4, "位 31..0", ha="right", va="center", fontsize=8.4)
    ax1.set_title("MAIR_EL1：8 个 8 位属性字段，AttrIndx 选第几个", fontsize=10)
    ax1.text(16, -1.35,
             "Attr0 = 0x00 Device-nGnRnE     Attr1 = 0x04 Device-nGnRE\n"
             "Attr2 = 0x44 Normal Non-cacheable     Attr3 = 0xFF Normal Write-Back\n"
             "高 32 位 Attr4..Attr7 本例未用（写 0）",
             ha="center", va="top", fontsize=7.9, color="#333333", linespacing=1.55)

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")
    ax2.set_title("属性从哪来：描述符 AttrIndx -> MAIR 字段", fontsize=10)
    _box(ax2, 4, 80, 92, 11, "描述符里的 AttrIndx[4:2] = 001", fc=C_FRONT, ec=PRIMARY, fs=8.4)
    _arr(ax2, (50, 80), (50, 72))
    _box(ax2, 4, 60, 92, 12, "MAIR_EL1.Attr1 = 0x04 = 0000_0100", fc=C_ISSUE, ec=ORANGE, fs=8.4)
    _arr(ax2, (50, 60), (50, 52))
    _box(ax2, 4, 40, 92, 12, "该页属性：Device-nGnRE（不缓存、可提前写应答）", fc=C_EXEC, ec=GREEN, fs=8.2)
    ax2.text(50, 32,
             "Device 属性名里的三个字母：\n"
             "G = Gather 合并（多次访问并成一次）\n"
             "R = Reorder 乱序（访问顺序可重排）\n"
             "E = Early ack 提前写应答（不等外设收到就回 ack）\n"
             "字母前加 n 表示禁止：nGnRnE 三项全禁（最严格），\n"
             "nGnRE 允许提前应答，nGRE 允许乱序与提前应答",
             ha="center", va="top", fontsize=8.0, color="#333333", linespacing=1.55)
    return save(fig, "3.20", "mair-bits", output_dir)


def _sv39_va_split(output_dir: Path | None) -> Path:
    """RISC-V Sv39 39 位 VA 的 4 段拆分（3.1 配图）：例 0x3F_8000_1234。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=2.8)
    bitfield(ax, [
        {"name": "VPN[2]", "hi": 38, "lo": 30, "val": "011111110", "color": PRIMARY},
        {"name": "VPN[1]", "hi": 29, "lo": 21, "val": "000000000", "color": SKY},
        {"name": "VPN[0]", "hi": 20, "lo": 12, "val": "000000001", "color": GREEN},
        {"name": "页内偏移", "hi": 11, "lo": 0, "val": "0010 0011 0100", "color": ORANGE},
    ], width=39, y=1.0, h=0.9, bit_ticks=False)
    ax.set_ylim(-1.9, 3.4)
    ax.set_title("RISC-V Sv39：39 位虚拟地址 = 3 个 9 位 VPN + 12 位页内偏移", fontsize=10.5)
    ax.text(19.5, 0.55, "每级 512 项 x 8 字节 = 4KB；Sv48 / Sv57 在更高一级再加 9 位索引",
            ha="center", va="top", fontsize=8.6, color="#333333")
    ax.text(19.5, -0.45,
            "例：VA = 0x0000_003F_8000_1234  ->  VPN[2]=0xFE，VPN[1]=0x000，VPN[0]=0x001，偏移=0x234\n"
            "查表：satp.PPN 指向根表（L2）-> 用 VPN[2] 索引到 L1 表 -> 用 VPN[1] 索引到 L0 表 -> 用 VPN[0] 索引到 PTE -> 4KB 物理页 + 偏移",
            ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.6)
    return save(fig, "3.20", "sv39-va-split", output_dir)


def _pte_rv_x86_bits(output_dir: Path | None) -> Path:
    """RISC-V Sv39 PTE 与 x86-64 PTE 的低 16 位并排对照（3.2 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.8, height=4.2)
    bitfield(ax1, [
        {"name": "PPN 低位", "hi": 15, "lo": 10, "color": GREEN},
        {"name": "RSW", "hi": 9, "lo": 8, "color": GREY},
        {"name": "D", "hi": 7, "lo": 7, "color": PURPLE},
        {"name": "A", "hi": 6, "lo": 6, "color": PURPLE},
        {"name": "G", "hi": 5, "lo": 5, "color": SKY},
        {"name": "U", "hi": 4, "lo": 4, "color": ORANGE},
        {"name": "X", "hi": 3, "lo": 3, "color": ORANGE},
        {"name": "W", "hi": 2, "lo": 2, "color": ORANGE},
        {"name": "R", "hi": 1, "lo": 1, "color": ORANGE},
        {"name": "V", "hi": 0, "lo": 0, "color": PRIMARY},
    ], width=16, y=1.4, h=0.85, bit_ticks=False)
    ax1.set_ylim(-2.3, 3.1)
    ax1.set_title("RISC-V Sv39 PTE：低 16 位（权限全在低 8 位）", fontsize=10)
    ax1.text(8, 0.85,
             "高位 [63:16]：保留 [63:54] + PPN 高位 [53:16]\n"
             "V=1 有效；R/W/X 读/写/执行（W=1 且 R=0 是保留组合）\n"
             "U 用户可访问；G 全局（ASID 切换不失效）；A/D 访问/脏\n"
             "RSW[9:8] 留给软件；PPN[53:10] 共 44 位指向下一级表或最终页",
             ha="center", va="top", fontsize=8.0, color="#333333", linespacing=1.55)

    bitfield(ax2, [
        {"name": "物理页基址 [15:12]", "hi": 15, "lo": 12, "color": GREEN},
        {"name": "可用", "hi": 11, "lo": 9, "color": GREY},
        {"name": "G", "hi": 8, "lo": 8, "color": SKY},
        {"name": "PS", "hi": 7, "lo": 7, "color": PURPLE},
        {"name": "D", "hi": 6, "lo": 6, "color": PURPLE},
        {"name": "A", "hi": 5, "lo": 5, "color": PURPLE},
        {"name": "PCD", "hi": 4, "lo": 4, "color": SKY},
        {"name": "PWT", "hi": 3, "lo": 3, "color": SKY},
        {"name": "US", "hi": 2, "lo": 2, "color": ORANGE},
        {"name": "RW", "hi": 1, "lo": 1, "color": ORANGE},
        {"name": "P", "hi": 0, "lo": 0, "color": PRIMARY},
    ], width=16, y=1.4, h=0.85, bit_ticks=False)
    ax2.set_ylim(-2.3, 3.1)
    ax2.set_title("x86-64 PTE：低 16 位（命名不同，位置类似）", fontsize=10)
    ax2.text(8, 0.85,
             "高位 [63:16]：NX [63] + 保留 [62:52] + 物理页基址高位 [51:16]\n"
             "P 存在；RW 0 只读 / 1 可写；US 用户态可访问\n"
             "PWT/PCD 写透与禁缓存；A/D 访问与脏；G 全局页\n"
             "PS[7] 在 PDPT/PD 表示大页（2MB/1GB），在 PTE 里是 PAT",
             ha="center", va="top", fontsize=8.0, color="#333333", linespacing=1.55)
    return save(fig, "3.20", "pte-rv-x86-bits", output_dir)


def _satp_ttbr_cr3_bits(output_dir: Path | None) -> Path:
    """satp、TTBR、CR3 三个根表指针寄存器并排（3.3 配图）。"""
    fig, axes = panel_grid(3, ncols=1, width=9.6, height=1.7)
    bitfield(axes[0], [
        {"name": "MODE", "hi": 63, "lo": 60, "val": "1000", "color": PRIMARY},
        {"name": "ASID", "hi": 59, "lo": 44, "val": "0x0025", "color": SKY},
        {"name": "PPN", "hi": 43, "lo": 0, "val": "0x000_8000_0000", "color": GREEN},
    ], width=64, y=0.8, h=0.65, bit_ticks=False)
    axes[0].set_ylim(-0.5, 1.85)
    axes[0].set_title("satp（RISC-V）：MODE | ASID | PPN", fontsize=10)
    axes[0].text(32, 0.35,
                 "MODE=8 开启 Sv39（0=Bare 物理地址直通，9=Sv48，10=Sv57）；ASID 给 TLB 项打进程标签；PPN 是根表物理页号",
                 ha="center", va="top", fontsize=8.0, color="#333333")

    bitfield(axes[1], [
        {"name": "ASID", "hi": 63, "lo": 48, "val": "0x0025", "color": SKY},
        {"name": "BADDR 页表基址 [47:1]", "hi": 47, "lo": 1, "val": "0x0000_4000_0000", "color": GREEN},
        {"name": "CnP", "hi": 0, "lo": 0, "val": "0", "color": GREY},
    ], width=64, y=0.8, h=0.65, bit_ticks=False)
    axes[1].set_ylim(-0.5, 1.85)
    axes[1].set_title("TTBR0_EL1 / TTBR1_EL1（ARMv8）：ASID | BADDR | CnP", fontsize=10)
    axes[1].text(32, 0.35,
                 "低 48 位是页表基址（4KB 对齐），高 16 位放 ASID（地址空间标识）；TTBR0 管低地址、TTBR1 管高地址",
                 ha="center", va="top", fontsize=8.0, color="#333333")

    bitfield(axes[2], [
        {"name": "保留", "hi": 63, "lo": 52, "color": GREY},
        {"name": "PML4 基址 [51:12]", "hi": 51, "lo": 12, "val": "0x7FF1_2000", "color": GREEN},
        {"name": "PCID", "hi": 11, "lo": 0, "val": "0x00A", "color": ORANGE},
    ], width=64, y=0.8, h=0.65, bit_ticks=False)
    axes[2].set_ylim(-0.5, 1.85)
    axes[2].set_title("CR3（x86-64）：保留 | PML4 基址 | PCID", fontsize=10)
    axes[2].text(32, 0.35,
                 "PML4 基址按 4KB 对齐；低 12 位放 PCID（进程上下文标识），切换进程不必全刷 TLB",
                 ha="center", va="top", fontsize=8.0, color="#333333")
    return save(fig, "3.20", "satp-ttbr-cr3-bits", output_dir)


def _x86_va_split(output_dir: Path | None) -> Path:
    """x86-64 48 位 VA 的 5 段拆分与 5 级分页扩展（4.1 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=2.8)
    bitfield(ax, [
        {"name": "PML4", "hi": 47, "lo": 39, "val": "011111111", "color": PRIMARY},
        {"name": "PDPT", "hi": 38, "lo": 30, "val": "111000100", "color": SKY},
        {"name": "PD", "hi": 29, "lo": 21, "val": "100011010", "color": GREEN},
        {"name": "PT", "hi": 20, "lo": 12, "val": "001010110", "color": ORANGE},
        {"name": "页内偏移", "hi": 11, "lo": 0, "val": "0111 1000 1001", "color": PURPLE},
    ], width=48, y=1.0, h=0.9, bit_ticks=False)
    ax.set_ylim(-1.9, 3.4)
    ax.set_title("x86-64 四级分页：48 位虚拟地址 = 4 个 9 位索引 + 12 位偏移", fontsize=10.5)
    ax.text(24, 0.55, "CR3 指向 PML4 表；每级 512 项 x 8 字节 = 4KB",
            ha="center", va="top", fontsize=8.6, color="#333333")
    ax.text(24, -0.45,
            "例：VA = 0x0000_7FF1_2345_6789  ->  PML4=0xFF，PDPT=0x1C4，PD=0x11A，PT=0x56，偏移=0x789\n"
            "5 级分页（LA57）：在最前面再加一级 PML5，用 VA[56:48] 索引，虚拟地址扩到 57 位；多一级就多一次访存",
            ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.6)
    return save(fig, "3.20", "x86-va-split", output_dir)


def _x86_pf_error_code(output_dir: Path | None) -> Path:
    """x86-64 缺页错误码位域与三个解码示例（4.2 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.2, height=2.5,
                                 gridspec_kw={"height_ratios": [1.0, 1.25]})
    bitfield(ax1, [
        {"name": "保留", "hi": 15, "lo": 5, "color": GREY},
        {"name": "I/D", "hi": 4, "lo": 4, "color": PURPLE},
        {"name": "RSVD", "hi": 3, "lo": 3, "color": ORANGE},
        {"name": "U/S", "hi": 2, "lo": 2, "color": SKY},
        {"name": "W/R", "hi": 1, "lo": 1, "color": SKY},
        {"name": "P", "hi": 0, "lo": 0, "color": PRIMARY},
    ], width=16, y=1.2, h=0.8, bit_ticks=False)
    ax1.set_ylim(-0.9, 2.7)
    ax1.set_title("x86-64 缺页错误码（CR2 存出错地址，错误码说明为什么错）", fontsize=10.5)
    ax1.text(8, 0.55,
             "P[0]=0：页不存在（缺页，要补映射）   P[0]=1：页存在但保护违例（权限 / 保留位）\n"
             "W/R[1]=1：写访问   U/S[2]=1：用户态   RSVD[3]=1：保留位被置 1   I/D[4]=1：取指",
             ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.5)

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 34)
    ax2.axis("off")
    cases = [
        (22, "错误码 0x2 = 0000_0000_0000_0010", "P=0 页不存在，W/R=1 写，U/S=0 内核态",
         "内核态写一个不存在的页 -> 缺页，补映射", C_ISSUE, ORANGE),
        (11, "错误码 0x7 = 0000_0000_0000_0111", "P=1 保护违例，W/R=1 写，U/S=1 用户态",
         "用户态写一个只读页 -> 权限不足", C_WARN, SECONDARY),
        (0, "错误码 0x11 = 0000_0000_0001_0001", "P=1 保护违例，I/D=1 取指，U/S=0 内核态",
         "内核态取指撞上不可执行页（NX） -> 取指缺页", C_EXEC, GREEN),
    ]
    for y, code, bits, mean, fc, ec in cases:
        _box(ax2, 2, y, 96, 9.5, "", fc=fc, ec=ec, lw=1.1)
        ax2.text(4, y + 6.7, code, ha="left", va="center", fontsize=8.2, color="#222222")
        ax2.text(4, y + 2.7, bits + "    ->    " + mean, ha="left", va="center", fontsize=8.0, color="#333333")
    return save(fig, "3.20", "x86-pf-error-code", output_dir)


def _device_normal_matrix(output_dir: Path | None) -> Path:
    """四种内存属性 x 五种行为的允许 / 禁止矩阵（6.1 配图）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.8)
    rows = ["Device-nGnRnE", "Device-nGnRE", "Normal Non-cacheable", "Normal Write-Back"]
    cols = ["缓存", "合并（聚集）", "乱序", "提前写应答", "预取"]
    allow = [
        [0, 0, 0, 0, 0],
        [0, 0, 0, 1, 0],
        [0, 1, 1, 1, 1],
        [1, 1, 1, 1, 1],
    ]
    texts = [["允许" if v else "禁止" for v in row] for row in allow]
    flat = [C_EXEC if v else C_ISSUE for row in allow for v in row]
    heatmap(ax, allow, rows=rows, cols=cols, texts=texts, cell_colors=flat, fontsize=9.5)
    for lbl in ax.get_xticklabels():
        lbl.set_fontsize(9.5)
    for lbl in ax.get_yticklabels():
        lbl.set_fontsize(9.5)
    ax.set_title("四种内存属性允许什么：Device 全部禁止，Normal 全部放开", fontsize=10.5)
    ax.text(0.5, -0.22,
            "MMIO 必须映射为 Device：有副作用的寄存器被缓存、合并、乱序，设备看到的时序就变了\n"
            "Normal Non-cacheable 不缓存但仍允许合并与乱序，不能当作 Device 用",
            transform=ax.transAxes, ha="center", va="top", fontsize=8.4, color="#555555", linespacing=1.5)
    return save(fig, "3.20", "device-normal-matrix", output_dir)


def _mpu_regions(output_dir: Path | None) -> Path:
    """Cortex-M MPU 区域、重叠优先级与背景区（5.1 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.2, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 100)
    ax1.axis("off")
    ax1.set_title("MPU 把物理地址切成若干区域（示意，不按比例）", fontsize=10)
    bars = [
        (80, 4, 26, "Region 0", "0x0000_0000 起 256KB：Flash，只读、可执行", C_FRONT, PRIMARY),
        (58, 4, 48, "Region 1", "0x2000_0000 起 128KB：SRAM，可读写、不可执行（XN）", C_FRONT, PRIMARY),
        (26, 4, 32, "Region 3", "0x4000_0000 起 64KB：外设，仅特权可读写、不可执行", C_FRONT, PRIMARY),
    ]
    for y, x, w, name, desc, fc, ec in bars:
        ax1.add_patch(Rectangle((x, y), w, 9, facecolor=fc, edgecolor=ec, lw=1.2))
        ax1.text(x + w / 2, y + 4.5, name, ha="center", va="center", fontsize=8.2, color="#222222")
        ax1.text(x + 1.5, y + 11.5, desc, ha="left", va="bottom", fontsize=7.8, color="#333333")
    # Region 2 与 Region 1 同基址、更小、编号更高 -> 优先
    ax1.add_patch(Rectangle((4, 58), 16, 9, facecolor=C_WARN, edgecolor=SECONDARY, lw=1.4, zorder=3))
    ax1.text(12, 62.5, "Region 2", ha="center", va="center", fontsize=7.2, color="#222222", zorder=4)
    ax1.annotate("Region 2：同基址 0x2000_0000 的 4KB，编号高\n-> 覆盖 Region 1 的这 4KB，按特权只读处理",
                 xy=(18, 58), xytext=(4, 52), fontsize=7.6, color=SECONDARY, va="top",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((4, 8), 92, 9, facecolor=C_GREY, edgecolor=GREY, lw=1.1, ls="--"))
    ax1.text(50, 12.5, "背景区 Background region：没被任何区域覆盖的地址按它处理", ha="center", va="center",
             fontsize=7.8, color="#333333")
    ax1.text(4, 2, "编号高的区域优先；未覆盖区域走背景映射", ha="left", va="bottom", fontsize=7.6, color="#555555")

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")
    ax2.set_title("四条规则", fontsize=10)
    rules = [
        "大小必须是 2 的幂：32B、64B、...、4GB",
        "基址按大小对齐：128KB 区域基址低 17 位为 0",
        "区域可重叠：编号高的优先（高编号盖低编号）",
        "未覆盖的地址走背景区，可配为特权可访问",
        "没有地址翻译：任务切换要重配区域\n适合 RTOS 任务隔离与外设保护",
    ]
    for i, r in enumerate(rules):
        y = 88 - i * 17
        _box(ax2, 2, y - 5, 96, 12, r, fc=C_FRONT if i < 4 else C_EXEC,
             ec=PRIMARY if i < 4 else GREEN, fs=7.2)
    return save(fig, "3.20", "mpu-regions", output_dir)


def _pmp_match_modes(output_dir: Path | None) -> Path:
    """RISC-V PMP 的 TOR / NA4 / NAPOT 三种匹配模式（5.2 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    ax.set_xlim(-4.2, 17.4)
    ax.set_ylim(-3.2, 4.9)
    ax.axis("off")
    ax.set_title("RISC-V PMP：同一个 16KB 窗口里，三种匹配模式各圈住哪段地址", fontsize=10.5)
    ax.plot([0, 16], [-0.9, -0.9], color="#333333", lw=1.0)
    for x, lab in [(0, "0x2000_0000"), (4, "0x2000_1000"), (8, "0x2000_2000"),
                   (12, "0x2000_3000"), (16, "0x2000_4000")]:
        ax.plot([x, x], [-0.9, -0.72], color="#333333", lw=1.0)
        ax.text(x, -1.1, lab, ha="center", va="top", fontsize=7.8)

    ax.text(-4.0, 3.35, "TOR", ha="left", va="center", fontsize=9.2, color=PRIMARY)
    ax.add_patch(Rectangle((0, 2.9), 16, 0.55, facecolor=C_FRONT, edgecolor=PRIMARY, lw=1.2))
    ax.text(0.2, 3.62, "pmpaddr0 = 0x0800_0000，pmpaddr1 = 0x0800_1000 -> 区间 [pmpaddr0, pmpaddr1) = 16KB",
            ha="left", va="bottom", fontsize=8.0, color="#333333")

    ax.text(-4.0, 1.75, "NA4", ha="left", va="center", fontsize=9.2, color=ORANGE)
    ax.plot([4.0, 4.0], [1.35, 1.95], color=ORANGE, lw=4.0, solid_capstyle="butt")
    ax.text(4.25, 2.15, "pmpaddr2 = 0x0800_0401 -> 固定 4 字节（1 个字，地址 0x2000_1004）",
            ha="left", va="bottom", fontsize=8.0, color="#333333")

    ax.text(-4.0, 0.35, "NAPOT", ha="left", va="center", fontsize=9.2, color=GREEN)
    ax.add_patch(Rectangle((8, -0.05), 8, 0.55, facecolor=C_EXEC, edgecolor=GREEN, lw=1.2))
    ax.text(8.2, 0.62, "pmpaddr3 = 0x0800_0BFF：末尾 10 个 1 -> 大小 2^(10+3) = 8KB，范围 [0x2000_2000, 0x2000_4000)",
            ha="left", va="bottom", fontsize=8.0, color="#333333")

    ax.text(-4.0, -1.85,
            "pmpaddr 存的是地址除以 4（地址位 [33:2]）；三种匹配模式由 pmpcfg 里 2 位的 A 字段选择",
            ha="left", va="top", fontsize=8.1, color="#333333")
    ax.text(-4.0, -2.35,
            "pmpcfg 每项 8 位：R / W / X 权限 + L 锁定（复位前不可改）；PMP 对 M / S / U 所有模式都生效；S / U 没命中任何条目通常被拒绝",
            ha="left", va="top", fontsize=8.1, color="#333333")
    return save(fig, "3.20", "pmp-match-modes", output_dir)


def _posted_write_doorbell(output_dir: Path | None) -> Path:
    """posted write 与 doorbell 前屏障的对比（6.2 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.6, height=2.5)
    panels = [
        (ax1, "没有 DSB：CPU 写完配置就发出 doorbell，前序写可能还在写缓冲里",
         [("写配置 A", C_FRONT, PRIMARY), ("写配置 B", C_FRONT, PRIMARY),
          ("写 doorbell", C_WARN, SECONDARY), ("CPU 继续执行", C_GREY, GREY)],
         [(0, 1, "写缓冲：A、B 还在排队，外设尚未收到", C_ISSUE, ORANGE),
          (2, 2, "外设可能先响应 doorbell", C_WARN, SECONDARY)],
         "风险：配置还没生效，设备已经按 doorbell 开始工作"),
        (ax2, "有 DSB：CPU 停在 DSB 等写缓冲排空，然后才写 doorbell",
         [("写配置 A", C_FRONT, PRIMARY), ("写配置 B", C_FRONT, PRIMARY),
          ("DSB SY 等排空", C_ISSUE, ORANGE), ("写 doorbell", C_EXEC, GREEN), ("继续", C_GREY, GREY)],
         [(0, 2, "写缓冲已排空：外设收到 A、B", C_EXEC, GREEN),
          (3, 3, "外设收到 doorbell：配置已生效", C_EXEC, GREEN)],
         "屏障（ARM 的 DSB SY / RISC-V 的 fence o,w / x86 读回或 SFENCE）等的是写缓冲排水"),
    ]
    for ax, title, boxes, notes, foot in panels:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 46)
        ax.axis("off")
        ax.set_title(title, fontsize=9.8)
        n = len(boxes)
        w = 100.0 / n - 2.5
        xs = [i * (100.0 / n) + 1.0 for i in range(n)]
        for x, (txt, fc, ec) in zip(xs, boxes):
            _box(ax, x, 27, w, 11, txt, fc=fc, ec=ec, fs=8.0)
            if x > 1.0:
                _arr(ax, (x - 1.5, 32.5), (x, 32.5))
        for i0, i1, txt, fc, ec in notes:
            x0 = xs[i0]
            x1 = xs[i1] + w
            _box(ax, x0, 9, x1 - x0, 9, txt, fc=fc, ec=ec, fs=7.9, lw=1.1)
            _arr(ax, ((x0 + x1) / 2, 27), ((x0 + x1) / 2, 18), color=ec, lw=1.0, style="-|>")
        ax.text(50, 2, foot, ha="center", va="center", fontsize=7.9, color="#555555")
    return save(fig, "3.20", "posted-write-doorbell", output_dir)


def _why_maint(output_dir: Path | None) -> Path:
    """四种必须做缓存 / TLB 维护的场景（7.1 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.6)
    rows = ["改页表映射", "非相干 DMA 写内存", "自修改代码", "权限降级"]
    cols = ["做了什么", "旧副本留在哪", "不维护的后果"]
    texts = [
        ["换映射：把 VA 指到新的物理页", "TLB 里还留着旧翻译", "CPU 仍访问旧的物理页"],
        ["设备绕过缓存直接写内存", "D-cache 里是旧数据", "CPU 读到旧缓存行"],
        ["CPU 把新指令写进内存", "I-cache 里是旧指令", "CPU 取到旧指令"],
        ["把可写页改成只读", "TLB 旧项仍允许写", "越权写竟然成功"],
    ]
    colors = []
    for _ in range(4):
        colors += [C_GREY, C_ISSUE, C_WARN]
    heatmap(ax, [[0, 1, 2]] * 4, rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=8.8)
    for lbl in ax.get_xticklabels():
        lbl.set_fontsize(9.3)
    for lbl in ax.get_yticklabels():
        lbl.set_fontsize(9.3)
    ax.set_title("为什么必须维护：旧副本藏在 TLB 和缓存里，改了源头不会自动更新", fontsize=10.5)
    ax.text(0.5, -0.24,
            "TLB 是页表的缓存，D-cache / I-cache 是内存的缓存：软件改完源头，必须主动让旧副本失效或写回",
            transform=ax.transAxes, ha="center", va="top", fontsize=8.3, color="#555555")
    return save(fig, "3.20", "why-maint", output_dir)


def _break_before_make(output_dir: Path | None) -> Path:
    """break-before-make 七步时序与 PTE / TLB 状态（7.3 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.3)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 64)
    ax.axis("off")
    ax.set_title("break-before-make：先让旧映射不可见，再安装新映射（7 步）", fontsize=10.5)
    steps = ["1. 改无效\n旧 PTE", "2. DSB\n等完成", "3. TLBI\n失效旧项", "4. DSB\n等完成",
             "5. 写新\nPTE", "6. DSB\n等完成", "7. ISB\n清流水"]
    x0, x_end = 2.0, 98.0
    step_w = (x_end - x0) / 7
    box_w = step_w - 1.4
    xs = [x0 + i * step_w for i in range(7)]
    for i, (x, s) in enumerate(zip(xs, steps)):
        if i == 4:
            fc, ec = C_EXEC, GREEN
        elif i == 2:
            fc, ec = C_ISSUE, ORANGE
        else:
            fc, ec = C_FRONT, PRIMARY
        _box(ax, x, 49, box_w, 10, s, fc=fc, ec=ec, fs=7.7)
        if i < 6:
            _arr(ax, (x + box_w, 54), (x + step_w, 54), lw=1.0)

    b1, b3, b5 = x0 + step_w, x0 + 3 * step_w, x0 + 5 * step_w
    # 轨道 1：页表里的 PTE 状态
    ax.text(2, 41.5, "页表里的 PTE", ha="left", va="center", fontsize=8.4, color="#333333")
    for xa, xb, txt, fc, ec in [
        (x0, b1, "旧 PTE（有效）", C_FRONT, PRIMARY),
        (b1, b5, "无效（空）", C_GREY, GREY),
        (b5, x_end, "新 PTE（有效）", C_EXEC, GREEN),
    ]:
        ax.add_patch(Rectangle((xa, 31), xb - xa, 7, facecolor=fc, edgecolor=ec, lw=1.1))
        ax.text((xa + xb) / 2, 34.5, txt, ha="center", va="center", fontsize=8.0, color="#222222")
    # 轨道 2：TLB 里的翻译状态
    ax.text(2, 23.5, "TLB 里的翻译", ha="left", va="center", fontsize=8.4, color="#333333")
    for xa, xb, txt, fc, ec in [
        (x0, b3, "旧翻译还在", C_ISSUE, ORANGE),
        (b3, x_end, "旧项已失效：之后访问重新查表", C_GREY, GREY),
    ]:
        ax.add_patch(Rectangle((xa, 13), xb - xa, 7, facecolor=fc, edgecolor=ec, lw=1.1))
        ax.text((xa + xb) / 2, 16.5, txt, ha="center", va="center", fontsize=8.0, color="#222222")
    ax.text(50, 6.5,
            "为什么不能直接覆盖：覆盖 PTE 的瞬间，旧 TLB 项与新表项可能同时可见，CPU 会看到前后不一致的翻译",
            ha="center", va="center", fontsize=8.2, color="#555555")
    ax.text(50, 1.5,
            "RISC-V 的 sfence.vma、x86 的 INVLPG 也遵循同样思想：先让旧映射不可见，再安装新映射",
            ha="center", va="center", fontsize=8.2, color="#555555")
    return save(fig, "3.20", "break-before-make", output_dir)


def _dma_coherent_vs_non(output_dir: Path | None) -> Path:
    """相干 DMA 与非相干 DMA 的数据通路对比（8.1 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=4.0)
    for ax, title in [
        (ax1, "相干 DMA（coherent）：硬件 snoop"),
        (ax2, "非相干 DMA（non-coherent）：两条路互不知道"),
    ]:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.axis("off")
        ax.set_title(title, fontsize=9.8)

    _box(ax1, 4, 68, 40, 18, "CPU + D-cache\n缓存里可能存着数据", fc=C_FRONT, ec=PRIMARY, fs=8.2)
    _box(ax1, 56, 68, 40, 18, "DMA 引擎\n设备侧搬运数据", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _box(ax1, 14, 42, 72, 13, "缓存一致性互连：DMA 读写会 snoop CPU 缓存", fc=C_EXEC, ec=GREEN, fs=8.2)
    _box(ax1, 26, 10, 48, 16, "DRAM（内存）", fc=C_GREY, ec=GREY, fs=8.4)
    _arr(ax1, (24, 68), (24, 55), style="<|-|>", color=PRIMARY)
    _arr(ax1, (76, 68), (76, 55), style="<|-|>", color=ORANGE)
    _arr(ax1, (50, 42), (50, 26), style="<|-|>", color="#555555")
    ax1.text(50, 4, "硬件保证一致，软件通常不用 clean / invalidate", ha="center", fontsize=8.0, color="#555555")

    _box(ax2, 4, 68, 40, 18, "CPU + D-cache\n缓存里可能存着旧数据", fc=C_FRONT, ec=PRIMARY, fs=8.2)
    _box(ax2, 56, 68, 40, 18, "DMA 引擎\n设备侧搬运数据", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _box(ax2, 26, 10, 48, 16, "DRAM（内存）", fc=C_GREY, ec=GREY, fs=8.4)
    _arr(ax2, (24, 68), (34, 26), color=PRIMARY, text="读写内存", fs=7.8, off=(8, 2))
    _arr(ax2, (76, 68), (66, 26), color=ORANGE, text="直接读写内存", fs=7.8, off=(8, 2))
    _arr(ax2, (44, 77), (56, 77), color=SECONDARY, ls="--", lw=1.2)
    ax2.text(50, 91, "没有 snoop", ha="center", fontsize=7.8, color=SECONDARY)
    ax2.text(50, 4, "两条路各走各的：交接所有权时必须 clean / invalidate", ha="center", fontsize=8.0, color="#555555")
    return save(fig, "3.20", "dma-coherent-vs-non", output_dir)


def _nic_rx_walk(output_dir: Path | None) -> Path:
    """走一遍：非相干网卡收一帧的双泳道时间线（第 8 节走一遍配图）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.3)
    ax.set_xlim(0, 100)
    ax.set_ylim(-12, 100)
    ax.axis("off")
    ax.set_title("走一遍：非相干网卡收一帧（CPU 与网卡各一条泳道）", fontsize=10.5)
    ax.add_patch(Rectangle((0, 52), 100, 46, facecolor="#F5F9FC", edgecolor="#CCCCCC", lw=0.8, zorder=0))
    ax.add_patch(Rectangle((0, 2), 100, 46, facecolor="#FFF9EF", edgecolor="#CCCCCC", lw=0.8, zorder=0))
    ax.text(2, 94, "CPU（驱动软件）", ha="left", va="center", fontsize=8.6, color=PRIMARY)
    ax.text(2, 44, "网卡（DMA 引擎）", ha="left", va="center", fontsize=8.6, color=ORANGE)
    steps = [
        (0, "1. 准备\nrx_buf", C_FRONT, PRIMARY),
        (1, "2. 写描述符\nDSB\n敲门铃", C_FRONT, PRIMARY),
        (2, "3. DMA 写\nrx_buf\n置完成标志", C_ISSUE, ORANGE),
        (3, "4. 收中断\n读完成标志", C_FRONT, PRIMARY),
        (4, "5. DC CIVAC\ninvalidate\nDSB", C_EXEC, GREEN),
        (5, "6. 读 rx_buf\n拿到新数据", C_FRONT, PRIMARY),
        (6, "7. 重置描述符\n归还网卡", C_GREY, GREY),
    ]
    w = 12.5
    xs = [2 + i * 14 for i in range(7)]
    for (i, txt, fc, ec), x in zip(steps, xs):
        if i == 2:
            _box(ax, x, 12, w, 24, txt, fc=fc, ec=ec, fs=7.7)
        else:
            _box(ax, x, 64, w, 24, txt, fc=fc, ec=ec, fs=7.7)
    _arr(ax, (xs[0] + w, 76), (xs[1], 76), lw=1.1)
    _arr(ax, (xs[1] + w / 2, 64), (xs[2] + w / 2, 36), lw=1.1, color=ORANGE)
    _arr(ax, (xs[2] + w, 24), (xs[3] + w / 2, 64), lw=1.1, color=ORANGE)
    _arr(ax, (xs[3] + w, 76), (xs[4], 76), lw=1.1)
    _arr(ax, (xs[4] + w, 76), (xs[5], 76), lw=1.1)
    _arr(ax, (xs[5] + w, 76), (xs[6], 76), lw=1.1)
    ax.text(50, -4,
            "顺序不能反：先确认 DMA 完成（读到完成标志），再 invalidate；invalidate 之后才读 rx_buf\n"
            "检查点：invalidate 要覆盖整个 rx_buf 与描述符；多核时其他核也要处理同一缓冲区",
            ha="center", va="center", fontsize=8.1, color="#555555", linespacing=1.5)
    return save(fig, "3.20", "nic-rx-walk", output_dir)


def _page_walk_tlb(output_dir: Path | None) -> Path:
    """page walk 路径与 TLB 命中旁路（第 10 节配图）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    ax.set_xlim(0, 100)
    ax.set_ylim(-10, 100)
    ax.axis("off")
    ax.set_title("TLB 命中就旁路；未命中才做最多 4 次访存的 page walk", fontsize=10.5)
    _box(ax, 2, 44, 16, 14, "虚拟地址 VA\n（48 位）", fc=C_FRONT, ec=PRIMARY, fs=8.2)
    _box(ax, 26, 44, 18, 14, "TLB 查表\n每项带 ASID", fc=C_ISSUE, ec=ORANGE, fs=8.2)
    _box(ax, 80, 44, 18, 14, "物理地址 PA\n物理页基址 + 偏移", fc=C_EXEC, ec=GREEN, fs=8.2)
    _arr(ax, (18, 51), (26, 51), lw=1.2)
    # 命中旁路
    ax.plot([35, 35], [58, 74], color=GREEN, lw=1.5)
    ax.plot([35, 89], [74, 74], color=GREEN, lw=1.5)
    _arr(ax, (89, 74), (89, 58), color=GREEN, lw=1.5)
    ax.text(62, 77.5, "命中：TLB 直接给出物理页号，1 步完成", ha="center", va="bottom", fontsize=8.2, color=GREEN)
    # 未命中：page walk
    _arr(ax, (35, 44), (35, 34), text="未命中", off=(6.5, 0), color=SECONDARY, fs=7.9)
    levels = [
        (4, "L0 表\n第 1 次访存\nVA[47:39]"),
        (24, "L1 表\n第 2 次访存\nVA[38:30]"),
        (44, "L2 表\n第 3 次访存\nVA[29:21]"),
        (64, "L3 表\n第 4 次访存\nVA[20:12]"),
    ]
    for x, txt in levels:
        _box(ax, x, 8, 16, 18, txt, fc=C_FRONT, ec=PRIMARY, fs=7.9)
    _arr(ax, (35, 34), (12, 26), color=SECONDARY, lw=1.2)
    for x in (20, 40, 60):
        _arr(ax, (x, 17), (x + 4, 17), lw=1.1)
    _arr(ax, (80, 17), (89, 44), color=GREEN, lw=1.2, text="拿到页基址", fs=7.8, off=(9, 2))
    ax.text(50, -6,
            "page walk 状态机：从 TTBR0 / satp / CR3 取根表，逐级读描述符；每级都可能触发缺页或权限异常\n"
            "大页在 L1 / L2 提前结束；page walk cache 缓存中间级表项；TLB 项带 ASID / VMID，切换地址空间不必全刷",
            ha="center", va="center", fontsize=8.0, color="#555555", linespacing=1.5)
    return save(fig, "3.20", "page-walk-tlb", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PAGE_TABLE, "3.20", "page-table-formats", output_dir),
        save_dot(MMU_ENABLE, "3.20", "mmu-enable", output_dir),
        save_dot(DMA, "3.20", "dma-coherence", output_dir),
        _armv8_va_split(output_dir),
        _armv8_desc_bits(output_dir),
        _mair_bits(output_dir),
        _sv39_va_split(output_dir),
        _pte_rv_x86_bits(output_dir),
        _satp_ttbr_cr3_bits(output_dir),
        _x86_va_split(output_dir),
        _x86_pf_error_code(output_dir),
        _device_normal_matrix(output_dir),
        _mpu_regions(output_dir),
        _pmp_match_modes(output_dir),
        _posted_write_doorbell(output_dir),
        _why_maint(output_dir),
        _break_before_make(output_dir),
        _dma_coherent_vs_non(output_dir),
        _nic_rx_walk(output_dir),
        _page_walk_tlb(output_dir),
    ]
