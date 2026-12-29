"""4.16 SoC 设计：主设备、AXI 互连、存储与外设总线。"""

from pathlib import Path

import numpy as np

from common import save_dot

CHAPTERS = ["4.16"]

SOC_DOT = r"""
digraph soc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.8];

  cpu  [label="CPU 核\n取指 / 数据", fillcolor="#FDF2E0", color="#E69F00"];
  dma  [label="DMA\n搬数据", fillcolor="#FDF2E0", color="#E69F00"];
  gpu  [label="GPU / NPU\n高带宽", fillcolor="#FDF2E0", color="#E69F00"];
  axi  [label="AXI 互连\n5 通道 / 乱序", fillcolor="#D6E4F5", color="#0072B2"];
  sram [label="片上 SRAM\n低延迟", fillcolor="#E8F5EE", color="#009E73"];
  ddrc [label="DDR 控制器\n大容量", fillcolor="#E8F5EE", color="#009E73"];
  apb  [label="AXI-APB 桥\n降速 / 低功耗", fillcolor="#F3E8F2", color="#CC79A7"];
  uart [label="UART", fillcolor="#F4F4F4", color="#777777"];
  spi  [label="SPI", fillcolor="#F4F4F4", color="#777777"];
  i2c  [label="I2C", fillcolor="#F4F4F4", color="#777777"];
  gpio [label="GPIO", fillcolor="#F4F4F4", color="#777777"];
  intc [label="中断控制器", shape=note, fillcolor="#FFF6CC", color="#E69F00"];

  cpu -> axi [label="AXI"];
  dma -> axi [label="AXI"];
  gpu -> axi [label="AXI"];
  axi -> sram;
  axi -> ddrc;
  axi -> apb [label="降速"];
  apb -> uart;
  apb -> spi;
  apb -> i2c;
  apb -> gpio;
  uart -> intc [style=dashed, label="IRQ"];
  spi -> intc [style=dashed];
  gpio -> intc [style=dashed];
  intc -> cpu [style=dashed, label="中断", constraint=false, color="#D55E00"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.16）：按小节补齐图解
# ---------------------------------------------------------------------------

from common import ACCENT, PRIMARY, SECONDARY  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    YELLOW,
    bitfield,
    dot_graph,
    flow_nodes,
    panel_grid,
    plt_rect,
    point,
    save,
    timing,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9, lw=1.2, color="#222222"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                                facecolor=fc, edgecolor=ec, linewidth=lw))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fs, color=color, linespacing=1.3)


def _arr(ax, p0, p1, color="#444444", lw=1.2, rad=0.0, ls="-", style="-|>"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls,
                                connectionstyle="arc3,rad=%.2f" % rad))


def _blank(ax, xlim, ylim, title=None, fs=10):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _label(ax, y, t0, t1, text, fs=8, color="#222222"):
    ax.text((t0 + t1) / 2, y + 0.02, text, ha="center", va="center", fontsize=fs, color=color)


# 2.2 架构设计原则 -----------------------------------------------------------


def _design_principles(output_dir: Path | None) -> Path:
    """2.2 设计原则：层次化总线分快慢域，多电压/时钟域按需开关。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9)

    _blank(ax1, (0, 7.6), (0, 6.7), "层次化总线：快慢分域")
    _box(ax1, 0.4, 5.7, 1.6, 0.6, "CPU", fc="#FDF2E0", ec=ORANGE, fs=9)
    _box(ax1, 2.2, 5.7, 1.6, 0.6, "DMA", fc="#FDF2E0", ec=ORANGE, fs=9)
    _box(ax1, 4.0, 5.7, 1.6, 0.6, "GPU", fc="#FDF2E0", ec=ORANGE, fs=9)
    _box(ax1, 2.6, 4.7, 3.0, 0.6, "AXI 互连（高带宽）", fc="#D6E4F5", ec=PRIMARY, fs=8.5)
    for x in (1.2, 3.0, 4.8):
        _arr(ax1, (x, 5.7), (3.2 + (x - 3.0) * 0.4, 5.3), color=GREY, lw=1.0)
    _box(ax1, 0.6, 3.6, 1.8, 0.6, "片上 SRAM", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(ax1, 5.3, 3.6, 1.8, 0.6, "DDR 控制器", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(ax1, (3.2, 4.7), (1.5, 4.2), color=GREY, lw=1.0)
    _arr(ax1, (4.0, 4.7), (6.2, 4.2), color=GREY, lw=1.0)
    _box(ax1, 2.6, 2.6, 3.0, 0.6, "AXI-APB 桥（降速）", fc="#F3E8F2", ec=PURPLE, fs=8.5)
    _arr(ax1, (4.1, 4.7), (4.1, 3.2), color=GREY, lw=1.0)
    _box(ax1, 2.6, 1.6, 3.0, 0.6, "APB（低功耗、单主）", fc="#D6E4F5", ec=PRIMARY, fs=8.5)
    _arr(ax1, (4.1, 2.6), (4.1, 2.2), color=GREY, lw=1.0)
    for i, name in enumerate(["UART", "SPI", "I2C", "GPIO"]):
        _box(ax1, 0.5 + i * 1.75, 0.6, 1.35, 0.5, name, fc="#F4F4F4", ec=GREY, fs=8)
        _arr(ax1, (4.1, 1.6), (1.18 + i * 1.75, 1.1), color=GREY, lw=0.9)
    ax1.text(3.8, 0.05, "高频主设备与低速外设分开走，互不拖慢", ha="center", fontsize=8, color="#555555")

    _blank(ax2, (0, 7.6), (0, 6.7), "功耗与时钟域：按需开关")
    rows = [
        ("CPU 域", "1.0 V / 500 MHz", "电源门控：可整域断电", "#FDF2E0", ORANGE),
        ("互连 + 存储域", "0.9 V / 500 MHz", "常开：保数据与通路", "#EAF2F8", PRIMARY),
        ("外设域", "0.8 V / 50 MHz", "时钟门控：空闲关时钟", "#E8F5EE", GREEN),
        ("模拟 / IO 域", "1.8 V", "独立供电、低噪声", "#F3E8F2", PURPLE),
    ]
    for i, (name, vf, note, fc, ec) in enumerate(rows):
        y = 5.2 - i * 1.25
        _box(ax2, 0.4, y, 6.8, 0.9, "", fc=fc, ec=ec, lw=1.1)
        ax2.text(0.6, y + 0.62, name, ha="left", va="center", fontsize=9, color=ec)
        ax2.text(0.6, y + 0.24, note, ha="left", va="center", fontsize=8, color="#333333")
        ax2.text(6.85, y + 0.45, vf, ha="right", va="center", fontsize=8.5, color="#333333")
    ax2.text(3.8, 0.55, "原则落地：模块化复用、常用数据就近放、\n多电压域与门控按需开关、同架构衍生不同配置",
             ha="center", va="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "soc-design-principles", output_dir)


# 3.2 AHB / 3.3 APB / 3.5 AXI 时序 ------------------------------------------


def _ahb_timing(output_dir: Path | None) -> Path:
    """3.2 AHB 流水：地址相与数据相重叠，数值为示意拍数。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    rows = [
        {"name": "HCLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "HADDR", "kind": "levels", "levels": [(0, 6, 1), (6, 8, 0)], "color": PRIMARY},
        {"name": "HWDATA", "kind": "levels", "levels": [(0, 2, 0), (2, 8, 1)], "color": PURPLE},
    ]
    timing(ax, rows, t_max=8,
           phases=[(0, 2, "T1：地址 A1"), (2, 4, "T2：地址 A2 + 数据 D1"),
                   (4, 6, "T3：地址 A3 + 数据 D2"), (6, 8, "数据 D3")])
    for i, a in enumerate(["A1", "A2", "A3"]):
        _label(ax, -1, 2 * i, 2 * i + 2, a, fs=8.5, color=PRIMARY)
    for i, d in enumerate(["D1", "D2", "D3"]):
        _label(ax, -2, 2 * i + 2, 2 * i + 4, d, fs=8.5, color=PURPLE)
    ax.set_xlabel("时间（拍）")
    ax.set_title("AHB 流水：下一笔地址在上一笔传数据时已发出", fontsize=10.5)
    return save(fig, "4.16", "ahb-pipeline-timing", output_dir)


def _apb_timing(output_dir: Path | None) -> Path:
    """3.3 APB：Setup 建立相 + Access 访问相，PREADY=1 才结束。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    rows = [
        {"name": "PCLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "PSEL", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)], "color": PRIMARY},
        {"name": "PENABLE", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 8, 0)], "color": ORANGE},
        {"name": "PADDR", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)], "color": PURPLE},
        {"name": "PWDATA", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)], "color": PURPLE},
        {"name": "PREADY", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 8, 0)], "color": GREEN},
    ]
    timing(ax, rows, t_max=8,
           phases=[(0, 1, "空闲"), (1, 3, "Setup 建立相"), (3, 5, "Access 访问相"), (5, 8, "空闲")])
    _label(ax, -3, 1, 5, "0x4000_1000", fs=8, color=PURPLE)
    _label(ax, -4, 1, 5, "写数据（全程保持）", fs=8, color=PURPLE)
    _label(ax, -5, 3, 5, "1：无等待", fs=8, color=GREEN)
    ax.set_xlabel("时间（拍）")
    ax.set_title("APB 两拍：先 Setup 建立，再 Access 访问", fontsize=10.5)
    return save(fig, "4.16", "apb-setup-access-timing", output_dir)


def _axi_five_channels(output_dir: Path | None) -> Path:
    """3.5 AXI 五通道结构与 VALID/READY 两种先后情形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)

    _blank(ax1, (0, 10), (0, 6.6), "五通道：读和写各走各的路")
    _box(ax1, 0.3, 2.2, 1.9, 2.4, "主设备\nCPU / DMA", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(ax1, 7.8, 2.2, 1.9, 2.4, "从设备\nSRAM / DDR", fc="#E8F5EE", ec=GREEN, fs=8.5)
    chans = [
        (5.1, "AW 写地址：AWADDR / AWLEN", PRIMARY, "right"),
        (4.3, "W 写数据：WDATA / WSTRB / WLAST", PURPLE, "right"),
        (3.5, "B 写响应：BRESP", SECONDARY, "left"),
        (2.7, "AR 读地址：ARADDR / ARLEN", PRIMARY, "right"),
        (1.9, "R 读数据：RDATA / RRESP / RLAST", PURPLE, "left"),
    ]
    for y, lab, c, direction in chans:
        p0, p1 = ((2.3, y), (7.7, y)) if direction == "right" else ((7.7, y), (2.3, y))
        _arr(ax1, p0, p1, color=c, lw=1.4)
        ax1.text(5.0, y + 0.14, lab, ha="center", va="bottom", fontsize=7.5, color=c)

    rows = [
        {"name": "ACLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "VALID（先到）", "kind": "levels", "levels": [(0, 1, 0), (1, 6, 1), (6, 8, 0)]},
        {"name": "READY（后到）", "kind": "levels", "levels": [(0, 3, 0), (3, 6, 1), (6, 8, 0)], "color": GREEN},
        {"name": "VALID（后到）", "kind": "levels", "levels": [(0, 3, 0), (3, 6, 1), (6, 8, 0)]},
        {"name": "READY（先到）", "kind": "levels", "levels": [(0, 1, 0), (1, 6, 1), (6, 8, 0)], "color": GREEN},
    ]
    timing(ax2, rows, t_max=8, marks=[(5, "握手沿：两边都为 1")])
    ax2.set_xlabel("时间（拍）")
    ax2.set_title("握手：谁先到都得等另一方", fontsize=10)
    return save(fig, "4.16", "axi-five-channels", output_dir)


def _axi_write_4beats(output_dir: Path | None) -> Path:
    """走一遍：64 位 AXI 从 0x1000 写 4 拍、每拍 4 字节，16 B / 8 ns = 2 GB/s。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=5.0)
    rows = [
        {"name": "ACLK", "kind": "clk", "t0": 0, "t1": 14, "period": 2},
        {"name": "AWVALID", "kind": "levels", "levels": [(0, 1, 0), (1, 3, 1), (3, 14, 0)]},
        {"name": "AWREADY", "kind": "levels", "levels": [(0, 1, 0), (1, 3, 1), (3, 14, 0)], "color": GREEN},
        {"name": "WVALID", "kind": "levels", "levels": [(0, 3, 0), (3, 11, 1), (11, 14, 0)]},
        {"name": "WREADY", "kind": "levels", "levels": [(0, 3, 0), (3, 11, 1), (11, 14, 0)], "color": GREEN},
        {"name": "WDATA", "kind": "levels", "levels": [(0, 3, 0), (3, 11, 1), (11, 14, 0)], "color": PURPLE},
        {"name": "WLAST", "kind": "levels", "levels": [(0, 9, 0), (9, 11, 1), (11, 14, 0)], "color": ORANGE},
        {"name": "BVALID", "kind": "levels", "levels": [(0, 11, 0), (11, 13, 1), (13, 14, 0)]},
        {"name": "BREADY", "kind": "levels", "levels": [(0, 11, 0), (11, 13, 1), (13, 14, 0)], "color": GREEN},
    ]
    timing(ax, rows, t_max=14,
           phases=[(1, 3, "AW 地址 0x1000"), (3, 11, "W 4 拍数据（16 B）"), (11, 13, "B 响应 OKAY")])
    _label(ax, -1, 1, 3, "AWADDR=0x1000 AWLEN=3", fs=7.5)
    for i in range(4):
        _label(ax, -5, 3 + 2 * i, 5 + 2 * i, "W%d=0x%04X" % (i, 0x1000 + 4 * i), fs=7.5, color=PURPLE)
    _label(ax, -6, 9, 11, "WLAST=1", fs=7.5, color=ORANGE)
    _label(ax, -7, 11, 13, "BRESP=OKAY", fs=7.5)
    ax.set_xlabel("时间（拍；1 拍 = 2 ns @ 500 MHz）")
    ax.set_title("AXI 写 4 拍：AW 1 拍 -> W 4 拍（最后一拍 WLAST）-> B 1 拍", fontsize=10.5)
    return save(fig, "4.16", "axi-write-4beats", output_dir)


# 4.1 ARM 产品线 -------------------------------------------------------------


def _arm_cortex_spectrum(output_dir: Path | None) -> Path:
    """4.1 ARM 四条产品线：从微控制器到服务器。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=3.1)
    _blank(ax, (0, 10), (0, 5.2), "ARM 四条产品线：从微控制器到服务器")
    cards = [
        ("Cortex-M", "#E8F5EE", GREEN, "ARMv7-M / v8-M\n微控制器、IoT\n低功耗、裸机 / RTOS"),
        ("Cortex-R", "#FFF4E0", ORANGE, "ARMv7-R / v8-R\n实时控制\n硬实时、低延迟"),
        ("Cortex-A", "#EAF2F8", PRIMARY, "ARMv7-A / v8-A / v9-A\n应用处理器、移动\n跑 Linux / Android"),
        ("Neoverse", "#F3E8F2", PURPLE, "ARMv8-A / v9-A\n服务器、基础设施\n多核、高带宽"),
    ]
    for i, (name, fc, ec, body) in enumerate(cards):
        x = 0.3 + i * 2.4
        _box(ax, x, 1.5, 2.15, 2.6, "", fc=fc, ec=ec, lw=1.2)
        ax.text(x + 1.075, 3.7, name, ha="center", va="center", fontsize=10, color=ec)
        ax.text(x + 1.075, 2.55, body, ha="center", va="center", fontsize=7.8, color="#222222", linespacing=1.45)
    _arr(ax, (0.5, 1.05), (9.5, 1.05), color=GREY, lw=1.2, style="<|-|>")
    ax.text(2.0, 0.72, "$\\leftarrow$ 低功耗 / 实时控制", ha="center", fontsize=8.5, color="#333333")
    ax.text(8.0, 0.72, "应用性能 / 多核 $\\rightarrow$", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.16", "arm-cortex-spectrum", output_dir)


# 5.1 SRAM -------------------------------------------------------------------


def _sram_6t_cell(output_dir: Path | None) -> Path:
    """5.1 SRAM：交叉耦合反相器锁存 1 bit，两个访问管受字线控制。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.3)
    _blank(ax, (0, 10), (-0.25, 6.2), "SRAM 单元：反相器对锁 1 bit，访问管听 WL 指挥")
    ax.plot([1.2, 8.8], [5.1, 5.1], color=ORANGE, lw=2.0)
    ax.text(5.0, 5.45, "WL（字线：拉高 = 选中这一行）", ha="center", fontsize=9, color=ORANGE)
    ax.plot([1.2, 1.2], [0.9, 5.1], color=PRIMARY, lw=2.0)
    ax.plot([8.8, 8.8], [0.9, 5.1], color=PRIMARY, lw=2.0)
    ax.text(1.2, 0.62, "BL 位线", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(8.8, 0.62, "BLB 反位线", ha="center", fontsize=8.5, color=PRIMARY)
    _box(ax, 3.2, 2.2, 3.6, 1.7, "交叉耦合\n反相器对\n锁存 1 bit", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _box(ax, 1.9, 4.0, 1.1, 0.6, "访问管", fc="#FFF4E0", ec=ORANGE, fs=8)
    _box(ax, 7.0, 4.0, 1.1, 0.6, "访问管", fc="#FFF4E0", ec=ORANGE, fs=8)
    ax.plot([1.2, 1.9], [4.3, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([3.0, 3.2], [4.3, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([3.2, 3.2], [3.9, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([8.1, 8.8], [4.3, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([6.8, 7.0], [4.3, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([6.8, 6.8], [3.9, 4.3], color=PRIMARY, lw=1.4)
    ax.plot([2.45, 2.45], [4.6, 5.1], color=ORANGE, lw=1.1, ls="--")
    ax.plot([7.55, 7.55], [4.6, 5.1], color=ORANGE, lw=1.1, ls="--")
    ax.text(5.0, 1.5, "写：外部把 BL 拉高、BLB 拉低，再拉高 WL，就把 1 写进反相器对",
            ha="center", fontsize=8.2, color="#333333")
    ax.text(5.0, 1.05, "读：拉高 WL，BL 与 BLB 出现微小差压，由灵敏放大器读出",
            ha="center", fontsize=8.2, color="#333333")
    ax.text(5.0, 0.12, "6T = 2 个上拉 PMOS + 4 个 NMOS（2 访问 + 2 下拉）；面积大、速度快、不用刷新",
            ha="center", fontsize=8.0, color="#555555")
    return save(fig, "4.16", "soc-sram-6t-cell", output_dir)


# 5.2 Cache 层次与 AMAT ------------------------------------------------------


def _cache_hierarchy_amat(output_dir: Path | None) -> Path:
    """5.2 Cache 层次与 AMAT 算例：T_hit=2 周期、P_miss=5%、T_miss=40 周期 -> AMAT=4 周期。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)

    _blank(ax1, (0, 10), (1.2, 7.2), "Cache 层次：越靠近 CPU 越快越小")
    _box(ax1, 3.5, 6.2, 3.0, 0.6, "CPU 核", fc="#FDF2E0", ec=ORANGE, fs=9)
    levels = [
        (3.0, 5.1, 4.0, "L1 私有 32-64 KB，1-2 周期", "#EAF2F8", PRIMARY),
        (2.3, 4.0, 5.4, "L2 共享 256 KB-2 MB，10-20 周期", "#EAF2F8", PRIMARY),
        (1.5, 2.9, 7.0, "L3 SoC 共享 2-32 MB，30-50 周期", "#E8F5EE", GREEN),
        (0.7, 1.5, 8.6, "DDR 内存：GB 级，100+ 周期", "#F3E8F2", PURPLE),
    ]
    for x, y, w, lab, fc, ec in levels:
        _box(ax1, x, y, w, 0.85, lab, fc=fc, ec=ec, fs=8.2)
    _arr(ax1, (5.0, 6.2), (5.0, 5.95), color=GREY, lw=1.0)
    _arr(ax1, (5.0, 5.1), (5.0, 4.85), color=GREY, lw=1.0)
    _arr(ax1, (5.0, 4.0), (5.0, 3.75), color=GREY, lw=1.0)
    _arr(ax1, (5.0, 2.9), (5.0, 2.35), color=GREY, lw=1.0)
    ax1.annotate("", xy=(0.35, 5.6), xytext=(0.35, 1.6),
                 arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.3))
    ax1.text(0.15, 3.6, "命中即返回", rotation=90, ha="center", va="center", fontsize=8, color=GREEN)
    ax1.annotate("", xy=(9.65, 1.6), xytext=(9.65, 5.6),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.3))
    ax1.text(9.85, 3.6, "缺失下探", rotation=270, ha="center", va="center", fontsize=8, color=SECONDARY)

    p = np.linspace(0, 20, 200)
    amat = 2 + 40 * p / 100.0
    ax2.plot(p, amat, color=PRIMARY, lw=1.9, label="AMAT = 2 + 40 $P_{miss}$")
    ax2.axhline(2, color=GREY, ls="--", lw=1.0)
    ax2.text(0.6, 2.25, "$T_{hit}$ = 2 周期（底线）", fontsize=8.5, color="#555555")
    point(ax2, 5, 4.0, "$P_{miss}$=5% -> AMAT=4 周期", dx=10, dy=-26, color=SECONDARY, fontsize=8.5)
    ax2.text(0.5, 8.6, "AMAT = $T_{hit}$ + $P_{miss} \\times T_{miss}$\n= 2 + 0.05 $\\times$ 40 = 4 周期",
             fontsize=9, color="#333333", va="top")
    ax2.set_xlim(0, 20)
    ax2.set_ylim(1.5, 10.5)
    ax2.set_xlabel("缺失率 $P_{miss}$ (%)")
    ax2.set_ylabel("平均访问时间（周期）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax2.set_title("AMAT：缺失率一涨，平均时间被拉长", fontsize=10)
    return save(fig, "4.16", "cache-hierarchy-amat", output_dir)


# 5.3 ROM 类型对比 -----------------------------------------------------------


def _rom_types_compare(output_dir: Path | None) -> Path:
    """5.3 Mask ROM / OTP / eFuse 的编程方式、可改写次数与用途对比。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=3.5)
    _blank(ax, (0, 10), (0, 4.2), "ROM 三兄弟：从掩模定死到电编程")
    cards = [
        ("Mask ROM", "#EAF2F8", PRIMARY,
         "掩模编程（流片时定死）", "可改写：0 次", "成本：量产后极低", "用途：Boot ROM / 固定固件"),
        ("OTP", "#FFF4E0", ORANGE,
         "一次性编程（熔丝 / 反熔丝）", "可改写：1 次", "成本：低", "用途：密钥 / 校准值"),
        ("eFuse", "#F3E8F2", PURPLE,
         "电编程（通大电流烧断）", "可改写：少量几次", "成本：中", "用途：芯片 ID / 配置 / 修复"),
    ]
    for i, (name, fc, ec, way, times, cost, use) in enumerate(cards):
        x = 0.3 + i * 3.25
        _box(ax, x, 0.4, 2.95, 3.2, "", fc=fc, ec=ec, lw=1.2)
        ax.text(x + 1.475, 3.2, name, ha="center", va="center", fontsize=10.5, color=ec)
        for j, line in enumerate((way, times, cost, use)):
            ax.text(x + 0.2, 2.55 - j * 0.55, line, ha="left", va="center", fontsize=8.2, color="#222222")
    return save(fig, "4.16", "rom-types-compare", output_dir)


# 6.1 外设接口速度谱 ---------------------------------------------------------


def _peripheral_speed_range(output_dir: Path | None) -> Path:
    """6.1 常见外设接口速度范围（对数刻度），数值取自正文表格。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.2)
    ranges = [
        ("I2C", 1e5, 3.4e6, ORANGE),
        ("UART", 1e6, 1e7, ORANGE),
        ("SPI", 1e7, 1e8, ORANGE),
        ("USB 2.0", None, 4.8e8, PRIMARY),
        ("MIPI", 1e9, 1e10, PRIMARY),
        ("USB 3.0", None, 5e9, PRIMARY),
        ("PCIe", 1e9, 3.2e10, PRIMARY),
        ("Ethernet", 1e7, 1e11, PRIMARY),
    ]
    for i, (name, lo, hi, c) in enumerate(ranges):
        if lo is None:
            ax.plot([hi], [i], "D", color=c, ms=7)
            lab = "480 Mbps" if abs(hi - 4.8e8) < 1 else "5 Gbps"
            ax.text(hi * 1.4, i, lab, ha="left", va="center", fontsize=8, color=c)
        else:
            ax.barh(i, hi - lo, left=lo, height=0.42, color=c, alpha=0.55, edgecolor=c)
    ax.set_xscale("log")
    ax.set_xlim(5e4, 5e11)
    ax.set_yticks(range(len(ranges)), [r[0] for r in ranges])
    ax.set_xticks([1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11],
                  ["100 k", "1 M", "10 M", "100 M", "1 G", "10 G", "100 G"])
    ax.set_xlabel("速率（bps，对数刻度）")
    ax.grid(True, axis="x", which="both", ls="--")
    ax.set_title("外设接口速度谱：从 100 kbps 到 100 Gbps", fontsize=10.5)
    return save(fig, "4.16", "peripheral-speed-range", output_dir)


# 6.2 IP 集成流程 ------------------------------------------------------------


def _ip_integration_flow(output_dir: Path | None) -> Path:
    """6.2 IP 集成五步：选择 -> 获取 -> 配置 -> 集成验证 -> 物理实现。"""
    items = flow_nodes([
        ("sel", "1 选择 IP\n评估规格 / 面积 / 功耗", "start"),
        ("get", "2 获取 IP\nRTL / 网表 + 验证模型", "box"),
        ("cfg", "3 IP 配置\n数据宽度 / FIFO 深度", "box"),
        ("ver", "4 集成验证\n连接正确性 + 系统级验证", "box"),
        ("phy", "5 物理实现\n布局布线 / 时序收敛", "box"),
        ("out", "签核输出\nGDSII", "end"),
    ])
    edges = [
        ("sel", "get"), ("get", "cfg"), ("cfg", "ver"), ("ver", "phy"), ("phy", "out"),
        ("ver", "cfg", "连接或配置有误", {"style": "dashed", "color": "#D55E00"}),
        ("phy", "ver", "时序 / 物理问题", {"style": "dashed", "color": "#D55E00"}),
    ]
    src = dot_graph(items, edges, rankdir="LR")
    return save_dot(src, "4.16", "ip-integration-flow", output_dir)


# 7.1 中断控制器 -------------------------------------------------------------


def _intc_arbitration(output_dir: Path | None) -> Path:
    """7.1 中断控制器：多源汇总 -> 屏蔽 -> 优先级仲裁 -> 分发给多核。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.8)
    _blank(ax, (0, 10), (0, 6.6), "中断控制器：先屏蔽，再按优先级排队，最后送到某个核")
    sources = ["UART", "SPI", "GPIO", "定时器", "DMA"]
    for i, name in enumerate(sources):
        y = 5.5 - i * 1.05
        _box(ax, 0.2, y, 1.6, 0.6, name, fc="#F4F4F4", ec=GREY, fs=8.5)
        ax.plot([1.8, 2.15], [y + 0.3, y + 0.3], color=GREY, lw=1.0)
    ax.plot([2.15, 2.15], [1.8, 5.8], color=GREY, lw=1.2)
    _box(ax, 2.4, 1.4, 3.6, 4.7, "", fc="#EAF2F8", ec=PRIMARY, lw=1.2)
    ax.text(4.2, 5.8, "中断控制器", ha="center", fontsize=9.5, color=PRIMARY)
    _box(ax, 2.65, 4.7, 3.1, 0.75, "中断屏蔽（MASK）", fc="white", ec=PRIMARY, fs=8.5)
    _box(ax, 2.65, 3.2, 3.1, 1.0, "优先级仲裁\n例：定时器 prio 7 > UART prio 3", fc="white", ec=ORANGE, fs=7.8)
    _box(ax, 2.65, 1.75, 3.1, 0.75, "分发到多核", fc="white", ec=GREEN, fs=8.5)
    _arr(ax, (2.15, 5.0), (2.65, 5.05), color=GREY, lw=1.0)
    _arr(ax, (4.2, 4.7), (4.2, 4.2), color=GREY, lw=1.0)
    _arr(ax, (4.2, 3.2), (4.2, 2.5), color=GREY, lw=1.0)
    _box(ax, 6.9, 4.3, 1.9, 0.8, "CPU0", fc="#FDF2E0", ec=ORANGE, fs=9)
    _box(ax, 6.9, 2.6, 1.9, 0.8, "CPU1", fc="#FDF2E0", ec=ORANGE, fs=9)
    _arr(ax, (5.75, 2.35), (6.6, 2.9), color=GREY, lw=1.0, rad=-0.15)
    _arr(ax, (5.75, 2.35), (6.6, 4.5), color=GREY, lw=1.0, rad=0.15)
    ax.text(8.0, 1.4, "同一时刻多个中断到达：\n只先响应优先级最高的那个；\n被屏蔽的源不会送出",
            ha="center", va="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "intc-arbitration", output_dir)


# 8.1 DMA 传输模式 -----------------------------------------------------------


def _dma_transfer_modes(output_dir: Path | None) -> Path:
    """8.1 DMA 三种传输模式：单次、突发、链表描述符。"""
    fig, axes = panel_grid(3, width=3.2, height=3.2)

    for ax, title in zip(axes, ("单次传输", "突发传输", "链表传输")):
        _blank(ax, (0, 6.2), (0, 5.2), title, fs=10)

    _box(axes[0], 0.3, 3.6, 2.2, 0.7, "外设", fc="#F4F4F4", ec=GREY, fs=8.5)
    _box(axes[0], 2.0, 2.1, 2.2, 0.7, "DMA", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(axes[0], 3.6, 3.6, 2.2, 0.7, "存储器", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(axes[0], (1.4, 3.6), (2.6, 2.8), color=GREY, lw=1.0)
    _arr(axes[0], (3.4, 2.8), (4.2, 3.6), color=GREY, lw=1.0)
    axes[0].text(3.1, 1.4, "每次请求只搬 1 个数据单元\n搬完要 CPU 重新配置下一次", ha="center", fontsize=8, color="#333333")

    _box(axes[1], 0.3, 3.6, 2.2, 0.7, "外设", fc="#F4F4F4", ec=GREY, fs=8.5)
    _box(axes[1], 2.0, 2.1, 2.2, 0.7, "DMA", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(axes[1], 3.6, 3.6, 2.2, 0.7, "存储器", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(axes[1], (1.4, 3.6), (2.6, 2.8), color=GREY, lw=1.0)
    _arr(axes[1], (3.4, 2.8), (4.2, 3.6), color=GREY, lw=1.0)
    for i in range(4):
        axes[1].add_patch(plt_rect(0.7 + i * 1.2, 0.75, 0.9, 0.35, facecolor=PRIMARY, alpha=0.35, edgecolor=PRIMARY))
        axes[1].text(1.15 + i * 1.2, 0.92, "D%d" % i, ha="center", va="center", fontsize=8)
    axes[1].text(3.1, 1.4, "一次请求连续搬 N 个数据（突发）", ha="center", fontsize=8, color="#333333")

    axes[2].text(3.1, 4.75, "存储器中的描述符表", ha="center", fontsize=8.5, color="#333333")
    descs = [("描述符 1", "源 / 目的 / 长度 / next=2"), ("描述符 2", "源 / 目的 / 长度 / next=3"),
             ("描述符 3", "源 / 目的 / 长度 / next=结束")]
    for i, (head, body) in enumerate(descs):
        y = 3.55 - i * 1.05
        _box(axes[2], 0.5, y, 5.2, 0.75, "", fc="#EAF2F8", ec=PRIMARY, lw=1.0)
        axes[2].text(0.75, y + 0.48, head, ha="left", va="center", fontsize=8, color=PRIMARY)
        axes[2].text(0.75, y + 0.2, body, ha="left", va="center", fontsize=7.5, color="#333333")
        if i < 2:
            _arr(axes[2], (5.7, y + 0.37), (5.7, y - 0.3), color=ORANGE, lw=1.0)
    axes[2].text(3.1, 0.25, "DMA 按 next 自己找下一个任务，CPU 只建表", ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "dma-transfer-modes", output_dir)


# 8.2 DMA 性能 ---------------------------------------------------------------


def _dma_rate_vs_size(output_dir: Path | None) -> Path:
    """8.2 R_DMA 随数据量的变化：T_setup/T_cycle 分别为 100 与 20。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    n = np.logspace(0, 4, 400)
    for k, c, lab in ((100, PRIMARY, "$T_{setup}/T_{cycle}$ = 100"), (20, GREEN, "$T_{setup}/T_{cycle}$ = 20")):
        ax.semilogx(n, n / (n + k), color=c, lw=1.9, label=lab)
    point(ax, 16, 16 / 116.0, "N=16, k=100：只有 14%", dx=8, dy=18, color=PRIMARY, fontsize=8.5)
    point(ax, 1024, 1024 / 1124.0, "N=1024：91%", dx=8, dy=-20, color=PRIMARY, fontsize=8.5)
    ax.text(1.2, 0.78, "$R_{DMA} = N / (T_{setup} + N \\times T_{cycle})$", fontsize=9.5, color="#333333")
    ax.text(1.2, 0.66, "归一化：有效速率 / 峰值 $1/T_{cycle}$", fontsize=8.5, color="#555555")
    ax.set_xlim(1, 1e4)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("单次传输数据量 $N_{data}$（对数）")
    ax.set_ylabel("有效速率 / 峰值")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax.set_title("DMA 速率：小包被设置时间拖垮，大包才接近峰值", fontsize=10)
    return save(fig, "4.16", "dma-rate-vs-size", output_dir)


# 9.1 时钟管理 / 9.2 复位管理 ------------------------------------------------


def _clock_management(output_dir: Path | None) -> Path:
    """9.1 PLL -> 分频/分配 -> 时钟门控 -> 各模块。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    _blank(ax, (0, 10), (0, 5.8), "时钟管理：PLL 造频率，分频分配，门控按需开关")
    _box(ax, 0.2, 2.6, 1.7, 0.8, "外部参考时钟\n25 MHz", fc="#F4F4F4", ec=GREY, fs=8.5)
    _box(ax, 2.3, 2.6, 1.6, 0.8, "PLL\n倍频到 1 GHz", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax, 4.3, 2.6, 1.6, 0.8, "分频 / 分配", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(ax, (1.9, 3.0), (2.3, 3.0), color=GREY, lw=1.1)
    _arr(ax, (3.9, 3.0), (4.3, 3.0), color=GREY, lw=1.1)
    branches = [
        ("CPU 500 MHz", True, 4.9),
        ("AXI 250 MHz", True, 3.7),
        ("APB 50 MHz", True, 2.5),
        ("UART 10 MHz", False, 1.3),
    ]
    ax.plot([5.9, 6.4], [3.0, 3.0], color=GREY, lw=1.0)
    ax.plot([6.4, 6.4], [1.6, 5.2], color=GREY, lw=1.0)
    for lab, on, y in branches:
        _arr(ax, (6.4, y + 0.35), (6.9, y + 0.35), color=GREY, lw=0.9)
        fc = "#E8F5EE" if on else "#F0F0F0"
        ec = GREEN if on else GREY
        _box(ax, 6.9, y, 1.1, 0.7, "门控", fc=fc, ec=ec, fs=8, color="#222222" if on else "#777777")
        _box(ax, 8.2, y, 1.6, 0.7, lab, fc=fc, ec=ec, fs=8, color="#222222" if on else "#777777")
        _arr(ax, (8.0, y + 0.35), (8.2, y + 0.35), color=ec, lw=0.9)
    ax.text(7.75, 0.95, "空闲：时钟关断", ha="center", fontsize=7.8, color=GREY)
    ax.text(5.0, 0.55, "PLL 把一路参考时钟变成多路频率；分频器给不同速度的模块；时钟门控在模块空闲时停掉它的时钟，省动态功耗",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "clock-tree-gating", output_dir)


def _reset_management(output_dir: Path | None) -> Path:
    """9.2 四种复位源汇总后统一分发。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.8)
    _blank(ax, (0, 10), (0, 6.0), "复位管理：四个来源，汇成一条复位线分发给各模块")
    sources = [
        ("上电复位 POR\n上电时自动复位", 4.6, ORANGE),
        ("外部复位引脚\n按键 / 调试器", 3.5, PRIMARY),
        ("看门狗超时\n程序跑飞时复位", 2.4, SECONDARY),
        ("软件复位\n写复位寄存器", 1.3, GREEN),
    ]
    for lab, y, c in sources:
        _box(ax, 0.3, y, 2.5, 0.8, lab, fc="white", ec=c, fs=8.2)
        _arr(ax, (2.8, y + 0.4), (3.5, 2.9), color=c, lw=1.0, rad=-0.08)
    _box(ax, 3.5, 2.2, 1.6, 1.4, "复位汇总\n（或门）", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(ax, (5.1, 2.9), (5.7, 2.9), color=GREY, lw=1.1)
    _box(ax, 5.7, 2.2, 1.5, 1.4, "同步释放\n再分发", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    targets = ["CPU", "片上总线", "外设", "PMU"]
    ax.plot([7.2, 7.55], [2.9, 2.9], color=GREY, lw=1.0)
    ax.plot([7.55, 7.55], [1.5, 4.3], color=GREY, lw=1.0)
    for i, name in enumerate(targets):
        y = 4.0 - i * 0.95
        _arr(ax, (7.55, y + 0.35), (8.0, y + 0.35), color=GREY, lw=0.9)
        _box(ax, 8.0, y, 1.7, 0.7, name, fc="#E8F5EE", ec=GREEN, fs=8.5)
    ax.text(5.0, 0.45, "任一复位源拉高，全芯片都回到确定的初始状态；上电复位保证第一次启动有干净的起点",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "soc-reset-sources", output_dir)


# 10.1 PMU / 10.2 电源模式 ---------------------------------------------------


def _pmu_domains(output_dir: Path | None) -> Path:
    """10.1 PMU：多电压域、电源门控、DVFS、休眠唤醒。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    _blank(ax, (0, 10), (0, 6.2), "PMU：把芯片分成多个电压域，按需供电、调压、关断")
    ax.add_patch(plt_rect(0.3, 0.7, 9.4, 4.9, facecolor="#FAFAFA", edgecolor="#666666", lw=1.2))
    _box(ax, 0.6, 4.7, 2.3, 0.65, "PMU 控制", fc="#FFF4E0", ec=ORANGE, fs=9)
    domains = [
        (0.6, 1.3, 2.3, 2.9, "常开域\nPMU / RTC / 唤醒逻辑\n0.9 V，不断电", "#F3E8F2", PURPLE),
        (3.2, 2.7, 2.9, 1.6, "CPU 域\nDVFS 0.6-1.0 V\n电源门控：可整域断电", "#FDF2E0", ORANGE),
        (6.3, 2.7, 2.9, 1.6, "GPU / NPU 域\n独立电源开关\n空闲时整域断电", "#FDF2E0", ORANGE),
        (3.2, 1.0, 2.9, 1.3, "外设域\n0.8 V，时钟门控", "#E8F5EE", GREEN),
        (6.3, 1.0, 2.9, 1.3, "SRAM / DDR 域\n0.9 V，休眠时保留数据", "#EAF2F8", PRIMARY),
    ]
    for x, y, w, h, lab, fc, ec in domains:
        _box(ax, x, y, w, h, lab, fc=fc, ec=ec, fs=8.3)
    _arr(ax, (2.3, 4.7), (4.6, 4.3), color=ORANGE, lw=1.0, rad=-0.1)
    _arr(ax, (2.3, 4.7), (7.7, 4.3), color=ORANGE, lw=1.0, rad=-0.15)
    ax.text(5.2, 5.15, "开关 / 调压指令", ha="center", fontsize=8, color=ORANGE)
    ax.text(5.0, 0.35, "电源门控：整块断电最省；时钟门控：只停时钟；DVFS：忙时升压升频、闲时降压降频",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "pmu-domains", output_dir)


def _power_modes_fsm(output_dir: Path | None) -> Path:
    """10.2 运行 / 等待 / 休眠 / 关断四态状态图，标注功耗与唤醒时间。"""
    items = [
        ("run", "运行\n电压正常 / 时钟正常\n功耗：高", {"fillcolor": "#FDF2E0", "color": ORANGE}),
        ("wait", "等待\n电压正常 / 时钟门控\n功耗：中\n唤醒：几个周期", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("sleep", "休眠\n电压降低 / 时钟关闭\n功耗：低\n唤醒：几微秒", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("off", "关断\n电压关闭 / 时钟关闭\n功耗：极低\n唤醒：几毫秒", {"fillcolor": "#F3E8F2", "color": PURPLE}),
    ]
    edges = [
        ("run", "wait", "空闲 / WFI"),
        ("wait", "sleep", "深度休眠"),
        ("sleep", "off", "关机"),
        ("wait", "run", "中断唤醒（几个周期）", {"style": "dashed", "constraint": "false"}),
        ("sleep", "run", "唤醒源（几微秒）", {"style": "dashed", "constraint": "false"}),
        ("off", "run", "重新上电（几毫秒）", {"style": "dashed", "constraint": "false", "color": "#D55E00"}),
    ]
    src = dot_graph(items, edges, rankdir="LR")
    return save_dot(src, "4.16", "power-modes-fsm", output_dir)


# 11.1 启动流程 --------------------------------------------------------------


def _boot_flow(output_dir: Path | None) -> Path:
    """11.1 启动流程与安全启动签名校验分支。"""
    items = flow_nodes([
        ("por", "上电复位", "start"),
        ("rom", "从 Boot ROM 取指", "box"),
        ("init", "基本硬件初始化\n时钟 / 内存 / 引脚", "box"),
        ("mode", "检测启动模式\n引脚电平 / 熔丝", "box"),
        ("load", "从选定设备加载 Bootloader\nSPI Flash / eMMC / USB / 网络", "box"),
        ("verify", "验证 Bootloader 签名", "decision"),
        ("jump", "跳转到 Bootloader", "box"),
        ("os", "Bootloader 加载操作系统", "box"),
        ("run", "进入系统", "end"),
        ("fail", "安全启动失败\n停机 / 回退备份镜像", "end"),
    ])
    items[-1] = (items[-1][0], items[-1][1], {"shape": "box", "style": "rounded,filled",
                                             "fillcolor": "#FDECEA", "color": "#D55E00"})
    edges = [
        ("por", "rom"), ("rom", "init"), ("init", "mode"), ("mode", "load"),
        ("load", "verify"), ("verify", "jump", "签名有效"), ("jump", "os"), ("os", "run"),
        ("verify", "fail", "签名无效", {"color": "#D55E00", "style": "dashed"}),
    ]
    src = dot_graph(items, edges, rankdir="LR")
    return save_dot(src, "4.16", "boot-flow", output_dir)


# 12.1 HAL / 12.2 裸机驱动 ---------------------------------------------------


def _hal_layer(output_dir: Path | None) -> Path:
    """12.1 HAL 分层：应用 -> HAL 统一接口 -> 驱动/寄存器 -> 硬件。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.2)
    _blank(ax, (0, 8), (0, 6.2), "HAL：把寄存器细节藏在一层统一函数后面")
    layers = [
        (4.8, "应用程序 / RTOS", "#FDF2E0", ORANGE),
        (3.6, "HAL 统一接口\nHAL_UART_Init / Transmit / Receive", "#EAF2F8", PRIMARY),
        (2.4, "芯片厂商驱动 + 寄存器操作", "#E6F3FB", SKY),
        (1.2, "硬件：UART 外设（波特率、FIFO、状态位）", "#E8F5EE", GREEN),
    ]
    for y, lab, fc, ec in layers:
        _box(ax, 0.5, y, 6.6, 0.85, lab, fc=fc, ec=ec, fs=8.8)
    for y0, y1 in ((4.8, 4.45), (3.6, 3.25), (2.4, 2.05)):
        _arr(ax, (3.8, y0), (3.8, y1), color=GREY, lw=1.1)
    ax.text(3.8, 0.55, "上层只认 HAL 函数名；换一颗芯片时重写驱动层，应用代码不动",
            ha="center", fontsize=8.2, color="#333333")
    return save(fig, "4.16", "hal-layer", output_dir)


def _uart_register_map(output_dir: Path | None) -> Path:
    """12.2 裸机驱动：寄存器映射与轮询发送流程。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)

    bitfield(ax1, [{"name": "数据（8 位）", "hi": 7, "lo": 0, "color": PRIMARY}],
             width=8, y=2.0, h=0.7, row_label="DATA +0x00", bit_ticks=False)
    bitfield(ax1, [{"name": "保留", "hi": 7, "lo": 2, "color": GREY},
                   {"name": "TXE", "hi": 1, "lo": 1, "color": GREEN},
                   {"name": "RXNE", "hi": 0, "lo": 0, "color": ORANGE}],
             width=8, y=0.2, h=0.7, row_label="STATUS +0x04", bit_ticks=False)
    ax1.set_xlim(-4.0, 9.2)
    ax1.set_ylim(-0.7, 3.6)
    ax1.text(4.0, 3.3, "UART_BASE = 0x4000_1000", ha="center", fontsize=9, color="#333333")
    ax1.text(4.0, -0.5, "写 DATA 发 1 字节；读 STATUS 看 bit1（TXE）是否就绪",
             ha="center", fontsize=8, color="#555555")
    ax1.set_title("寄存器映射：基址 + 偏移", fontsize=10)

    _blank(ax2, (0, 6), (0, 6), "轮询发送：等 TXE=1 再写 DATA")
    _box(ax2, 1.2, 4.9, 3.6, 0.7, "读 STATUS 寄存器", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax2, 1.0, 3.4, 4.0, 0.8, "bit1（TXE）= 1 ?", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax2, 0.4, 1.7, 2.4, 0.7, "继续轮询", fc="#F4F4F4", ec=GREY, fs=8.5)
    _box(ax2, 3.2, 1.7, 2.5, 0.7, "写 DATA 发出", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(ax2, (3.0, 4.9), (3.0, 4.2), color=GREY, lw=1.1)
    _arr(ax2, (2.0, 3.4), (1.6, 2.4), color=GREY, lw=1.1)
    _arr(ax2, (4.2, 3.4), (4.4, 2.4), color=GREY, lw=1.1)
    ax2.text(0.9, 2.8, "否", ha="center", fontsize=8, color="#555555")
    ax2.text(4.9, 2.8, "是", ha="center", fontsize=8, color="#555555")
    _arr(ax2, (0.4, 2.05), (0.2, 2.05), color=GREY, lw=1.0)
    ax2.plot([0.2, 0.2], [2.05, 5.25], color=GREY, lw=1.0)
    ax2.plot([0.2, 1.2], [5.25, 5.25], color=GREY, lw=1.0)
    _arr(ax2, (0.2, 5.25), (1.2, 5.25), color=GREY, lw=1.0)
    ax2.text(3.0, 0.8, "while (!(STATUS & 0x2));\nUART_DATA = c;", ha="center", fontsize=8.5,
             family="monospace", color="#333333")
    return save(fig, "4.16", "uart-register-map", output_dir)


# 13.2 RTOS 调度 -------------------------------------------------------------


def _rtos_scheduling(output_dir: Path | None) -> Path:
    """13.2 RTOS 优先级抢占调度示意：H 抢占 L、H 阻塞后 M 运行、ISR 唤醒 H。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.4)
    _blank(ax, (0, 20), (-2.4, 3.0), "RTOS 调度：高优先级一就绪就抢占，阻塞或完成才让出")
    lanes = [("H 高优先级", 2.2), ("M 中优先级", 1.2), ("L 低优先级", 0.2), ("ISR 中断", -0.75)]
    ax.set_yticks([y for _, y in lanes], [n for n, _ in lanes])
    slices = [
        (0, 4, 0.2, PRIMARY, "L"),
        (4, 6, 2.2, SECONDARY, "H"),
        (6, 10, 1.2, GREEN, "M"),
        (10, 10.5, -0.75, ORANGE, "ISR"),
        (10, 13, 2.2, SECONDARY, "H"),
        (13, 14, 1.2, GREEN, "M"),
        (14, 20, 0.2, PRIMARY, "L"),
    ]
    for t0, t1, y, c, lab in slices:
        ax.add_patch(plt_rect(t0, y - 0.28, t1 - t0, 0.56, facecolor=c, alpha=0.75, edgecolor="white"))
        if t1 - t0 > 0.6:
            ax.text((t0 + t1) / 2, y, lab, ha="center", va="center", fontsize=8, color="white")
        else:
            ax.text((t0 + t1) / 2, y - 0.42, lab, ha="center", va="center", fontsize=7, color=ORANGE)
    phases = [
        (0, 4, "L 运行"), (4, 6, "H 抢占"), (6, 10, "H 阻塞 -> M"),
        (10, 13, "ISR 唤醒 H"), (13, 14, "M 收尾"), (14, 20, "L 恢复"),
    ]
    for i, (t0, t1, lab) in enumerate(phases):
        ax.add_patch(plt_rect(t0, -1.95, t1 - t0, 0.55, facecolor=["#FFF4E0", "#EAF2F8", "#E8F5EE"][i % 3],
                              edgecolor="white"))
        ax.text((t0 + t1) / 2, -1.68, lab, ha="center", va="center", fontsize=7.8, color="#333333")
    ax.set_xlim(0, 20)
    ax.set_ylim(-2.2, 2.8)
    ax.set_xlabel("时间（ms，示意）")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("RTOS 调度：高优先级一就绪就抢占，阻塞或完成才让出", fontsize=10.5)
    return save(fig, "4.16", "rtos-scheduling", output_dir)


# 14.1 软硬件划分 ------------------------------------------------------------


def _hw_sw_partition(output_dir: Path | None) -> Path:
    """14.1 软硬件划分：性能/能效与灵活性/开发速度的取舍。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xlabel("灵活性 / 开发速度")
    ax.set_ylabel("性能 / 能效")
    ax.grid(True, ls="--")
    ax.scatter([8.4], [2.6], s=520, color=PRIMARY, alpha=0.35, edgecolor=PRIMARY)
    ax.scatter([2.4], [8.2], s=520, color=SECONDARY, alpha=0.35, edgecolor=SECONDARY)
    ax.scatter([5.2], [6.0], s=220, color=GREEN, alpha=0.4, edgecolor=GREEN)
    ax.text(8.4, 3.4, "软件实现", ha="center", fontsize=10, color=PRIMARY)
    ax.text(8.4, 1.75, "改一行就生效\n但慢、功耗高", ha="center", fontsize=8.3, color="#333333")
    ax.text(2.4, 9.0, "硬件实现", ha="center", fontsize=10, color=SECONDARY)
    ax.text(2.4, 7.2, "快、省电\n但改一版要重新流片", ha="center", fontsize=8.3, color="#333333")
    ax.text(5.2, 6.55, "FPGA 原型 / 可重构", ha="center", fontsize=8.2, color=GREEN)
    _arr(ax, (6.4, 3.5), (3.8, 6.9), color=ORANGE, lw=1.6, rad=0.1)
    ax.text(5.1, 4.4, "把热点循环挪到硬件", ha="center", fontsize=8.5, color=ORANGE, rotation=25)
    ax.set_title("软硬件划分：性能与灵活性的拔河", fontsize=10.5)
    return save(fig, "4.16", "hw-sw-partition", output_dir)


# 15.1 多核 / 15.2 异构 / 15.3 核间通信 --------------------------------------


def _multicore_topologies(output_dir: Path | None) -> Path:
    """15.1 SMP / AMP / big.LITTLE 三种多核拓扑。"""
    fig, axes = panel_grid(3, width=3.2, height=3.3)
    for ax, title in zip(axes, ("SMP 对称多处理", "AMP 非对称多处理", "big.LITTLE 大小核")):
        _blank(ax, (0, 6.2), (0, 5.2), title, fs=9.5)

    for i in range(4):
        x = 0.5 + (i % 2) * 2.8
        y = 3.8 - (i // 2) * 1.1
        _box(axes[0], x, y, 2.3, 0.75, "核 %d（相同）" % i, fc="#FDF2E0", ec=ORANGE, fs=8)
    _box(axes[0], 0.8, 1.55, 4.6, 0.65, "共享总线 / 缓存一致性", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _box(axes[0], 1.3, 0.5, 3.6, 0.65, "共享内存", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(axes[0], (3.1, 2.7), (3.1, 2.2), color=GREY, lw=1.0)
    _arr(axes[0], (3.1, 1.55), (3.1, 1.15), color=GREY, lw=1.0)

    _box(axes[1], 0.4, 3.7, 2.5, 0.8, "核 0\nLinux", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(axes[1], 3.3, 3.7, 2.5, 0.8, "核 1\nRTOS / 裸机", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[1], 1.1, 2.1, 4.0, 0.7, "共享内存", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(axes[1], 1.1, 0.9, 4.0, 0.7, "Mailbox 信箱", fc="#F3E8F2", ec=PURPLE, fs=8.5)
    _arr(axes[1], (1.65, 3.7), (2.2, 2.8), color=GREY, lw=1.0)
    _arr(axes[1], (4.55, 3.7), (4.0, 2.8), color=GREY, lw=1.0)
    axes[1].text(3.1, 0.35, "各干各的任务，用共享内存 / 信箱交换数据", ha="center", fontsize=7.8, color="#333333")

    _box(axes[2], 0.5, 3.6, 2.4, 0.85, "大核 x2\n重负载", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[2], 3.3, 3.6, 2.4, 0.85, "大核 x2\n重负载", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    for i in range(4):
        x = 0.5 + (i % 2) * 2.8
        y = 2.35 - (i // 2) * 0.95
        _box(axes[2], x, y, 2.3, 0.7, "小核 %d" % (i + 1), fc="#E8F5EE", ec=GREEN, fs=8)
    _box(axes[2], 0.6, 0.35, 5.0, 0.65, "调度器：轻活给小核，突发给大核", fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    return save(fig, "4.16", "multicore-topologies", output_dir)


def _hetero_offload(output_dir: Path | None) -> Path:
    """15.2 异构计算：CPU 派发任务，GPU/DSP/NPU/FPGA 分担重活。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.4)
    _blank(ax, (0, 10), (0, 6.4), "异构计算：CPU 管调度，专用加速器干重活")
    _box(ax, 0.4, 2.5, 2.0, 1.2, "共享内存\n任务队列 / 数据缓冲", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(ax, 3.1, 2.5, 2.0, 1.2, "CPU\n控制 + 通用计算", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _arr(ax, (2.4, 3.1), (3.1, 3.1), color=GREY, lw=1.2, style="<|-|>")
    accels = [
        ("GPU 图形 / 并行计算", 5.2, "#EAF2F8", PRIMARY),
        ("DSP 数字信号处理", 4.0, "#EAF2F8", PRIMARY),
        ("NPU 神经网络加速", 2.8, "#F3E8F2", PURPLE),
        ("FPGA 可重构计算", 1.6, "#E8F5EE", GREEN),
    ]
    for lab, y, fc, ec in accels:
        _box(ax, 6.6, y, 3.0, 0.8, lab, fc=fc, ec=ec, fs=8.5)
        _arr(ax, (5.1, 3.1), (6.6, y + 0.4), color=ec, lw=1.1, rad=0.08)
    ax.text(5.85, 4.85, "派发任务 / 收结果", ha="center", fontsize=8, color="#333333")
    ax.text(5.0, 0.65, "CPU 只做控制与调度；计算密集、规则简单的任务交给专用加速器，能效更高",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "hetero-offload", output_dir)


def _ipc_mechanisms(output_dir: Path | None) -> Path:
    """15.3 核间通信：共享内存、Mailbox 消息、硬件同步。"""
    fig, axes = panel_grid(3, width=3.2, height=3.2)
    for ax, title in zip(axes, ("共享内存", "消息传递（Mailbox）", "硬件同步（自旋锁）")):
        _blank(ax, (0, 6.2), (0, 5.2), title, fs=9.5)

    _box(axes[0], 0.5, 3.8, 2.3, 0.7, "核 A", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[0], 3.4, 3.8, 2.3, 0.7, "核 B", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[0], 0.8, 2.0, 4.6, 0.9, "共享 SRAM 缓冲区", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(axes[0], 1.2, 0.7, 3.8, 0.65, "标志位 / 自旋锁", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _arr(axes[0], (1.65, 3.8), (2.2, 2.9), color=GREY, lw=1.0, style="<|-|>")
    _arr(axes[0], (4.55, 3.8), (4.0, 2.9), color=GREY, lw=1.0, style="<|-|>")
    axes[0].text(3.1, 0.25, "写完置标志，读方轮询标志", ha="center", fontsize=7.8, color="#333333")

    _box(axes[1], 0.4, 3.8, 2.3, 0.7, "核 A", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[1], 3.5, 3.8, 2.3, 0.7, "核 B", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[1], 1.3, 2.2, 3.6, 0.8, "Mailbox 寄存器", fc="#F3E8F2", ec=PURPLE, fs=8.5)
    _arr(axes[1], (1.55, 3.8), (2.3, 3.0), color=GREY, lw=1.0)
    _arr(axes[1], (4.65, 3.8), (3.9, 3.0), color=GREY, lw=1.0)
    axes[1].text(1.55, 3.45, "写消息", ha="right", va="center", fontsize=7.5, color="#555555")
    axes[1].text(4.65, 3.45, "中断通知", ha="left", va="center", fontsize=7.5, color="#555555")
    axes[1].text(3.1, 1.3, "信箱放消息头，大数据\n仍走共享内存", ha="center", fontsize=8, color="#333333")

    _box(axes[2], 0.4, 3.8, 2.3, 0.7, "核 A", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[2], 3.5, 3.8, 2.3, 0.7, "核 B", fc="#FDF2E0", ec=ORANGE, fs=8.5)
    _box(axes[2], 1.3, 2.2, 3.6, 0.8, "lock = 0", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(axes[2], (1.55, 3.8), (2.3, 3.0), color=GREY, lw=1.0)
    _arr(axes[2], (4.65, 3.8), (3.9, 3.0), color=GREY, lw=1.0)
    axes[2].text(3.1, 1.25, "原子交换 / CAS：\n拿到 0 的核才进入临界区\n拿不到就原地重试", ha="center", fontsize=8,
                 color="#333333")
    return save(fig, "4.16", "ipc-mechanisms", output_dir)


# 4.2 RISC-V 五级流水线（替换正文 ASCII 块） ---------------------------------


def _riscv_pipeline(output_dir: Path | None) -> Path:
    """4.2 RISC-V 五级流水线：取指 -> 译码 -> 执行 -> 访存 -> 写回。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=3.5)
    _blank(ax, (0, 10.4), (0.4, 4.2), "RISC-V 五级流水线：每拍推进一级")
    stages = [
        ("IF 取指\nPC + ICache", "#FDF2E0", ORANGE),
        ("ID 译码\n读寄存器文件", "#EAF2F8", PRIMARY),
        ("EX 执行\nALU / 分支 / MUL", "#EAF2F8", PRIMARY),
        ("MEM 访存\nDCache", "#E8F5EE", GREEN),
        ("WB 写回\n写寄存器文件", "#F3E8F2", PURPLE),
    ]
    for i, (lab, fc, ec) in enumerate(stages):
        x = 0.3 + i * 2.05
        _box(ax, x, 1.7, 1.75, 1.2, lab, fc=fc, ec=ec, fs=8.2)
        if i < 4:
            _arr(ax, (x + 1.75, 2.3), (x + 2.05, 2.3), color=GREY, lw=1.2)
    _arr(ax, (8.95, 2.9), (8.95, 3.45), color=PURPLE, lw=1.0)
    _arr(ax, (8.95, 3.45), (3.1, 3.45), color=PURPLE, lw=1.0)
    _arr(ax, (3.1, 3.45), (3.1, 2.9), color=PURPLE, lw=1.0)
    ax.text(6.0, 3.65, "写回结果（WB -> ID）", ha="center", fontsize=8, color=PURPLE)
    _arr(ax, (4.7, 1.7), (4.7, 1.05), color=SECONDARY, lw=1.0)
    _arr(ax, (4.7, 1.05), (1.2, 1.05), color=SECONDARY, lw=1.0)
    _arr(ax, (1.2, 1.05), (1.2, 1.7), color=SECONDARY, lw=1.0)
    ax.text(3.0, 0.78, "分支跳转改 PC（EX -> IF）", ha="center", fontsize=8, color=SECONDARY)
    ax.text(5.2, 0.3, "理想情况每拍完成 1 条指令：同一时刻 5 条指令分别占据 5 个阶段",
            ha="center", fontsize=8, color="#333333")
    return save(fig, "4.16", "riscv-5stage-pipeline", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(SOC_DOT, "4.16", "soc-bus-fabric", output_dir),
        _design_principles(output_dir),
        _ahb_timing(output_dir),
        _apb_timing(output_dir),
        _axi_five_channels(output_dir),
        _axi_write_4beats(output_dir),
        _arm_cortex_spectrum(output_dir),
        _sram_6t_cell(output_dir),
        _cache_hierarchy_amat(output_dir),
        _rom_types_compare(output_dir),
        _peripheral_speed_range(output_dir),
        _ip_integration_flow(output_dir),
        _intc_arbitration(output_dir),
        _dma_transfer_modes(output_dir),
        _dma_rate_vs_size(output_dir),
        _clock_management(output_dir),
        _reset_management(output_dir),
        _pmu_domains(output_dir),
        _power_modes_fsm(output_dir),
        _boot_flow(output_dir),
        _hal_layer(output_dir),
        _uart_register_map(output_dir),
        _rtos_scheduling(output_dir),
        _hw_sw_partition(output_dir),
        _multicore_topologies(output_dir),
        _hetero_offload(output_dir),
        _ipc_mechanisms(output_dir),
        _riscv_pipeline(output_dir),
    ]
