"""3.22 调试、跟踪、性能监控与低功耗：CoreSight、低功耗状态与 PMU。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.22"]

CORESIGHT = r"""
digraph coresight {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  dbg [label="调试主机\nGDB / IDE", fillcolor="#FFF4E0", color="#D55E00"];
  jtag [label="JTAG / SWD\nTCK/TMS/TDI/TDO\n或 SWCLK/SWDIO"];
  dap [label="DAP\nDP + AP"];
  bus [label="系统总线\nAHB-AP / APB-AP"];
  cpu [label="CPU 核", fillcolor="#F5E6F0", color="#CC79A7"];
  mem [label="内存 / 外设"];
  etm [label="ETM\n指令跟踪"];
  itm [label="ITM / STM\n软件消息"];
  etb [label="ETB / ETF\n片上跟踪缓冲", fillcolor="#E8F5EE", color="#009E73"];
  tpiu [label="TPIU\n导出到调试器"];

  dbg -> jtag -> dap -> bus;
  bus -> cpu;
  bus -> mem;
  cpu -> etm [label="指令流"];
  cpu -> itm [label="printf / 事件"];
  etm -> etb;
  itm -> etb;
  etb -> tpiu -> dbg [style=dashed, label="跟踪数据"];
}
"""

LOW_POWER = r"""
digraph lowpower {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  run [label="Run\n全时钟、全电源", fillcolor="#E8F5EE", color="#009E73"];
  sleep [label="Sleep\nCPU 时钟门控\n外设可运行"];
  deep [label="Deep Sleep\n电源域关闭\nretention 可选"];
  off [label="Off\n仅 always-on 域", fillcolor="#F2F2F2", color="#777777"];
  wake [label="唤醒源\nIRQ / 事件 / RTC / GPIO", fillcolor="#FFF4E0", color="#D55E00"];

  run -> sleep [label="WFI / WFE"];
  sleep -> deep [label="更深 idle"];
  deep -> off [label="PSCI CPU_OFF"];
  wake -> run [style=dashed, label="中断 / 事件唤醒"];
  sleep -> run [style=dashed, label="唤醒"];
  deep -> run [style=dashed, label="唤醒"];
}
"""

PMU = r"""
digraph pmu {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  ev [label="事件选择\nPMEVTYPERx\n（周期、指令、缓存缺失）", fillcolor="#FFF4E0", color="#D55E00"];
  cnt [label="计数器\nPMEVCNTRx / PMCCNTR\nmcycle / minstret"];
  ov [label="溢出\n计数到阈值触发中断"];
  rd [label="读取 / 采样\nperf、固件统计", fillcolor="#E8F5EE", color="#009E73"];

  ev -> cnt -> ov -> rd;
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.22）：拓扑、流程、时序与公式配图
# ---------------------------------------------------------------------------

import numpy as np

from common import PRIMARY, SECONDARY
from primitives import (GREEN, GREY, ORANGE, PURPLE, arrow, dot_graph, flow_nodes,
                        panel_grid, save, timing)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=None, fontsize=9, lw=1.2, tcolor="#000000"):
    """圆角方框 + 居中文字。"""
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.08",
                       facecolor=fc, edgecolor=ec or PRIMARY, lw=lw)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color=tcolor)


def _jtag_swd(output_dir: Path | None) -> Path:
    """JTAG 四线菊花链 vs SWD 两线点对点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)

    _box(ax1, 0.2, 2.2, 2.2, 1.1, "调试器\nJTAG 主机", fc="#FFF4E0", ec=ORANGE)
    _box(ax1, 3.5, 2.2, 2.1, 1.1, "器件 1\nTAP 状态机")
    _box(ax1, 6.8, 2.2, 2.1, 1.1, "器件 2\nTAP 状态机")
    arrow(ax1, (2.4, 3.0), (3.5, 3.0), text="TDI", color=PRIMARY, lw=1.4, text_offset=(0, 0.16))
    arrow(ax1, (5.6, 3.0), (6.8, 3.0), text="TDI", color=PRIMARY, lw=1.4, text_offset=(0, 0.16))
    arrow(ax1, (6.8, 2.5), (5.6, 2.5), text="TDO", color=SECONDARY, lw=1.4, text_offset=(0, -0.2))
    arrow(ax1, (3.5, 2.5), (2.4, 2.5), text="TDO", color=SECONDARY, lw=1.4, text_offset=(0, -0.2))
    ax1.plot([1.3, 1.3], [3.3, 4.0], color=GREEN, lw=1.2)
    ax1.plot([1.3, 7.85], [4.0, 4.0], color=GREEN, lw=1.2)
    arrow(ax1, (4.55, 4.0), (4.55, 3.3), color=GREEN, lw=1.2)
    arrow(ax1, (7.85, 4.0), (7.85, 3.3), color=GREEN, lw=1.2)
    ax1.text(4.6, 4.14, "TCK / TMS 并联广播到每个 TAP", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(0.2, 1.55, "4 线：TDI / TDO / TCK / TMS（可选 TRST）\n"
                        "TMS 引导 TAP 状态机：Idle -> Select-DR -> Shift-DR\n"
                        "多芯片串联：一条扫描链访问全部器件",
             fontsize=8.2, va="top", color="#333333")
    ax1.text(4.6, 0.3, "JTAG：通用、可菊花链，引脚多", ha="center", fontsize=9, color=PRIMARY)
    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0, 4.7)
    ax1.axis("off")
    ax1.set_title("JTAG：四线 + 菊花链", fontsize=10)

    _box(ax2, 0.4, 2.3, 2.4, 1.1, "调试器\nSWD 主机", fc="#FFF4E0", ec=ORANGE)
    _box(ax2, 4.6, 2.3, 2.6, 1.1, "目标芯片\nDP + AP")
    arrow(ax2, (2.8, 3.05), (4.6, 3.05), text="SWCLK", color=PRIMARY, lw=1.4, text_offset=(0, 0.16))
    arrow(ax2, (2.8, 2.6), (4.6, 2.6), text="SWDIO（双向）", color=SECONDARY, lw=1.4,
          style="<|-|>", text_offset=(0, -0.22))
    ax2.text(0.4, 1.55, "2 线：SWCLK + SWDIO\n"
                        "点对点，不能菊花链\n"
                        "引脚少，适合 MCU；带宽低于 JTAG",
             fontsize=8.2, va="top", color="#333333")
    ax2.text(3.8, 0.3, "SWD：两线、点对点，MCU 首选", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_xlim(0, 9.0)
    ax2.set_ylim(0, 4.7)
    ax2.axis("off")
    ax2.set_title("SWD：两线 + 点对点", fontsize=10)
    return save(fig, "3.22", "jtag-swd", output_dir)


def _hw_breakpoint(output_dir: Path | None) -> Path:
    """硬件断点：取指阶段地址比较器并行比较，命中进调试异常。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.9)

    stages = ["IF 取指", "ID 译码", "EX 执行", "MEM 访存", "WB 写回"]
    x0, w, gap, y = 2.6, 1.45, 0.25, 3.95
    for i, name in enumerate(stages):
        x = x0 + i * (w + gap)
        _box(ax, x, y, w, 0.62, name, fc="#EAF2F8", ec=PRIMARY, fontsize=9)
        if i:
            arrow(ax, (x - gap, y + 0.31), (x, y + 0.31), color=GREY, lw=1.2)
    arrow(ax, (0.5, y + 0.31), (x0, y + 0.31), text="取指地址 PC", color=PRIMARY, lw=1.5,
          text_offset=(0, 0.18))

    ifc = x0 + w / 2
    ax.plot([ifc, ifc], [y, 3.32], color=PRIMARY, lw=1.2)
    ax.plot([1.15, 4.75], [3.32, 3.32], color=PRIMARY, lw=1.2)
    comp_x = [0.7, 1.9, 3.1, 4.3]
    for i, cx in enumerate(comp_x):
        arrow(ax, (cx + 0.45, 3.32), (cx + 0.45, 3.02), color=PRIMARY, lw=1.2)
        _box(ax, cx, 2.3, 0.9, 0.72, "C%d\nA%d" % (i, i), fc="#E8F5EE", ec=GREEN, fontsize=8.5)
        ax.plot([cx + 0.45, cx + 0.45], [2.3, 1.75], color=GREY, lw=1.0)
    ax.plot([1.15, 4.75], [1.75, 1.75], color=GREY, lw=1.0)
    arrow(ax, (4.75, 1.75), (6.2, 1.75), color=GREY, lw=1.2)
    _box(ax, 6.2, 1.4, 1.5, 0.7, "任一命中\n（或门）", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    arrow(ax, (7.7, 1.75), (8.3, 1.75), color=ORANGE, lw=1.5)
    _box(ax, 8.3, 1.34, 2.4, 0.82, "产生调试异常\nCPU 停在调试状态", fc="#FFF4E0", ec=ORANGE, fontsize=9)

    ax.text(0.5, 1.15, "C0-C3：FPB / DBGBVR 比较器，A0-A3 为断点地址，可单独使能",
            fontsize=8.5, color="#333333")
    ax.text(0.5, 0.65, "命中时不改写代码，适合 Flash 与只读代码；比较器个数决定可同时设置的硬件断点数（Cortex-M 典型 2-8 个）",
            fontsize=8.5, color="#333333")
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0.35, 4.95)
    ax.axis("off")
    ax.set_title("硬件断点：取指阶段地址比较器并行比较，命中即进调试异常", fontsize=10)
    return save(fig, "3.22", "hw-breakpoint", output_dir)


def _sw_breakpoint_flow(output_dir: Path | None) -> Path:
    """软件断点：写入陷阱指令、命中、恢复、单步、写回的流程。"""
    nodes = flow_nodes([
        ("write", "调试器把目标指令替换成陷阱指令\nBKPT / EBREAK / INT3 (0xCC)\n（原指令保存在调试器）", "start"),
        ("hit", "CPU 执行到该地址，触发调试异常"),
        ("restore", "调试器恢复原指令\n并把 PC 指回该地址"),
        ("step", "设置单步，执行这一条原指令"),
        ("rewrite", "重新写回陷阱指令，清除单步"),
        ("go", "继续运行（下次还会在此停下）", "end"),
    ])
    edges = [
        ("write", "hit"), ("hit", "restore"), ("restore", "step"),
        ("step", "rewrite"), ("rewrite", "go"),
        ("go", "hit", "再次运行到此处", {"style": "dashed", "color": GREY, "constraint": "false"}),
    ]
    src = dot_graph(nodes, edges, rankdir="TB", graph_attrs={"nodesep": "0.3", "ranksep": "0.32"})
    return save_dot(src, "3.22", "sw-breakpoint-flow", output_dir)


def _watchpoint_singlestep(output_dir: Path | None) -> Path:
    """观察点（数据地址比较器）与单步时序。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    _box(ax1, 0.3, 3.1, 2.3, 0.95, "CPU 核\nload / store", fc="#F5E6F0", ec=PURPLE)
    _box(ax1, 7.2, 3.1, 2.3, 0.95, "SRAM / 外设")
    arrow(ax1, (2.6, 3.58), (7.2, 3.58), text="数据地址 + 读/写 + 数据", color=PRIMARY, lw=1.5,
          text_offset=(0, 0.2))
    ax1.plot([4.6, 4.6], [3.5, 2.65], color=PRIMARY, lw=1.2)
    _box(ax1, 3.3, 1.7, 2.6, 0.95, "数据地址比较器\nDWT 观察点", fc="#E8F5EE", ec=GREEN)
    _box(ax1, 0.3, 1.7, 2.4, 0.95, "监视地址寄存器\n0x2000_0010")
    arrow(ax1, (2.7, 2.17), (3.3, 2.17), color=PRIMARY, lw=1.3)
    arrow(ax1, (5.9, 2.17), (7.2, 2.17), color=ORANGE, lw=1.5)
    _box(ax1, 7.2, 1.7, 2.4, 0.95, "命中：进入调试异常\n报告读/写与 PC", fc="#FFF4E0", ec=ORANGE)
    ax1.text(0.3, 1.15, "可限定只比较读、只比较写或两者；不改代码，适合抓“谁改了这个变量”",
             fontsize=8.3, color="#333333")
    ax1.set_xlim(0, 10.0)
    ax1.set_ylim(0.6, 4.25)
    ax1.axis("off")
    ax1.set_title("观察点：数据总线上的地址比较器", fontsize=10)

    timing(
        ax2,
        [
            {"name": "STEP 位", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 3.0, 1), (3.0, 8, 0)]},
            {"name": "CPU 执行", "kind": "levels", "levels": [(0, 3.0, 1), (3.0, 5.0, 0), (5.0, 8, 1)]},
            {"name": "调试异常", "kind": "levels", "levels": [(0, 3.0, 0), (3.0, 5.0, 1), (5.0, 8, 0)]},
        ],
        t_max=8,
        marks=[(1.0, "置 STEP"), (3.0, "执行 1 条"), (5.0, "清 STEP")],
        phases=[(1.0, 3.0, "单步执行 1 条"), (3.0, 5.0, "调试异常")],
    )
    ax2.set_title("单步：执行一条指令后进调试异常", fontsize=10, pad=16)
    return save(fig, "3.22", "watchpoint-singlestep", output_dir)


def _etm_compress(output_dir: Path | None) -> Path:
    """完整地址流 vs ETM 只记分支与同步点。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.7, height=4.2)
    exec_stream = [
        ("0x1000  MOV", False),
        ("0x1004  ADD", False),
        ("0x1008  CMP", False),
        ("0x100C  BNE -> 0x1018", True),
        ("0x1018  LDR", False),
        ("0x101C  ADD", False),
        ("0x1020  B -> 0x1004", True),
        ("0x1004  ADD", False),
    ]
    max_n = 8

    def draw_rows(ax, items, title, note):
        n = len(items)
        top = (max_n - n) / 2.0
        for i, (txt, hot) in enumerate(items):
            y = (top + (n - 1 - i)) * 1.1
            ax.add_patch(Rectangle((0.4, y), 9.2, 0.85,
                                   facecolor="#FFF4E0" if hot else "#EAF2F8",
                                   edgecolor=ORANGE if hot else PRIMARY, lw=1.1))
            ax.text(0.7, y + 0.42, txt, va="center", fontsize=8.5,
                    color=SECONDARY if hot else "#222222")
        ax.text(5.0, -0.25, note, ha="center", va="top", fontsize=8.3, color="#333333")
        ax.set_xlim(0, 10)
        ax.set_ylim(-1.6, max_n * 1.1)
        ax.axis("off")
        ax.set_title(title, fontsize=10)

    draw_rows(ax1, exec_stream, "实际执行（8 条指令）", "每条都要记地址：带宽大")
    draw_rows(
        ax2,
        [("同步点 0x1000", False), ("分支 0x100C 跳转 -> 0x1018", True), ("分支 0x1020 跳转 -> 0x1004", True)],
        "ETM 记录（只记分支与同步）",
        "非分支指令不记，地址按顺序推算",
    )
    draw_rows(ax3, exec_stream, "调试器重建（同样 8 条）", "从 0x1000 起顺序走，遇分支按记录跳")
    return save(fig, "3.22", "etm-compress", output_dir)


def _riscv_dm_path(output_dir: Path | None) -> Path:
    """RISC-V Debug：调试器 -> JTAG -> DMI -> DM -> 抽象命令 / 总线访问 / 触发器。"""
    nodes = [
        ("dbg", "调试器\nGDB / OpenOCD", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("adapter", "JTAG / SWD 适配器\nTCK/TMS 或 SWCLK/SWDIO", None),
        ("dmi", "DMI\n调试模块接口（寄存器读写）", None),
        ("dm", "DM 调试模块\nhalt / resume 控制", None),
        ("abs", "抽象命令\n读写 GPR / CSR", None),
        ("bus", "系统总线访问\n读写内存 / 外设", None),
        ("trig", "触发器 mcontrol\n硬件断点 / 观察点", None),
        ("ctrl", "dmcontrol / dmstatus\n控制与状态查询", None),
    ]
    edges = [
        ("dbg", "adapter"), ("adapter", "dmi"), ("dmi", "dm"),
        ("dm", "abs", "abstract command"),
        ("dm", "bus", "sbaccess"),
        ("dm", "trig", "mcontrol 配置"),
        ("dm", "ctrl", "halt / resume"),
    ]
    src = dot_graph(nodes, edges, rankdir="LR",
                    clusters=[("dm_cluster", ["dm", "abs", "bus", "trig", "ctrl"], "DM 内部")])
    return save_dot(src, "3.22", "riscv-dm-path", output_dir)


def _pmu_ipc(output_dir: Path | None) -> Path:
    """PMU 溢出扩展计数与由读数算指标。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)

    t = np.linspace(0, 8, 801)
    cnt = (t % 2) / 2
    high = 0.15 + 0.2 * np.floor(t / 2)
    ax1.plot(t, cnt, color=PRIMARY, lw=1.8, label="硬件低位：计到满就回绕")
    ax1.step(t, high, where="post", color=SECONDARY, lw=1.6, label="软件高位：每次溢出 +1")
    for k in (2, 4, 6):
        ax1.axvline(k, color=ORANGE, ls="--", lw=1.0)
        ax1.text(k, 1.06, "溢出中断", ha="center", fontsize=8.3, color=ORANGE)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-0.05, 1.6)
    ax1.set_xlabel("时间")
    ax1.set_ylabel("计数值（归一化）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("计数器位宽有限：溢出中断让软件补高位", fontsize=10)

    ax2.text(0.2, 9.35, "读数示例（一次采样窗口）", fontsize=9.5, color="#333333")
    cards = [
        ("周期数  PMCCNTR = 800,000", PRIMARY),
        ("指令数  PMEVCNTR（选指令退休事件）= 1,000,000", PRIMARY),
        ("IPC = 1,000,000 / 800,000 = 1.25 条/周期", ORANGE),
        ("L1D 缺失率 = 8,400 / 200,000 = 4.2%", GREEN),
        ("分支误预测率 = 3,150 / 150,000 = 2.1%", GREEN),
    ]
    for i, (txt, c) in enumerate(cards):
        yy = 7.6 - i * 1.45
        _box(ax2, 0.3, yy, 9.4, 1.1, txt, fc="#FFF4E0" if c == ORANGE else "#EAF2F8", ec=c,
             fontsize=8.8, tcolor=SECONDARY if c == ORANGE else "#222222")
    ax2.text(5.0, 0.65, "IPC 越高越好；缺失率与误预测率越低越好", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("由两个计数器算出三个指标", fontsize=10)
    return save(fig, "3.22", "pmu-ipc", output_dir)


def _dwt_latency(output_dir: Path | None) -> Path:
    """走一遍：DWT_CYCCNT 测 GPIO 边沿到 ISR 第一条指令的周期数。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.7)
    timing(
        ax,
        [
            {"name": "GPIO 中断引脚", "kind": "levels", "levels": [(0, 1.6, 0), (1.6, 4.4, 1), (4.4, 8, 0)]},
            {"name": "主程序执行", "kind": "levels", "levels": [(0, 2.5, 1), (2.5, 8, 0)]},
            {"name": "ISR 执行", "kind": "levels", "levels": [(0, 3.4, 0), (3.4, 5.6, 1), (5.6, 8, 0)]},
            {"name": "DWT_CYCCNT", "kind": "analog",
             "fn": lambda tt: np.where(tt < 0.8, 0.0, (tt - 0.8) * 1000.0), "ylim": (0, 8000)},
        ],
        t_max=8,
        marks=[(0.8, "清零"), (1.6, "边沿"), (3.4, "读 t1 = 2600")],
        phases=[(0.8, 1.6, "准备"), (1.6, 3.4, "中断延迟（待测）"), (3.4, 5.6, "ISR 执行")],
    )
    ax.set_title("用 DWT_CYCCNT 测 GPIO 边沿到 ISR 第一条指令的周期数", fontsize=10, pad=16)
    return save(fig, "3.22", "dwt-latency", output_dir)


def _wfi_wfe(output_dir: Path | None) -> Path:
    """WFI 唤醒时序与 WFE 事件寄存器时序。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)

    timing(
        ax1,
        [
            {"name": "中断请求", "kind": "levels", "levels": [(0, 2.2, 0), (2.2, 5.2, 1), (5.2, 8, 0)]},
            {"name": "CPU 执行", "kind": "levels", "levels": [(0, 0.6, 1), (0.6, 4.4, 0), (4.4, 8, 1)]},
            {"name": "核心时钟", "kind": "levels", "levels": [(0, 1.2, 1), (1.2, 4.0, 0), (4.0, 8, 1)]},
        ],
        t_max=8,
        marks=[(0.6, "WFI"), (2.2, "中断到达"), (4.0, "时钟恢复")],
        phases=[(0.6, 2.2, "睡眠等中断"), (2.2, 4.0, "唤醒延迟")],
    )
    ax1.set_title("WFI：执行后时钟门控，中断到达再恢复", fontsize=10, pad=16)

    timing(
        ax2,
        [
            {"name": "SEV 指令", "kind": "levels", "levels": [(0, 0.8, 0), (0.8, 1.6, 1), (1.6, 8, 0)]},
            {"name": "事件寄存器", "kind": "levels", "levels": [(0, 0.8, 0), (0.8, 2.8, 1), (2.8, 8, 0)]},
            {"name": "CPU 执行", "kind": "levels", "levels": [(0, 0.8, 1), (0.8, 2.8, 0), (2.8, 8, 1)]},
        ],
        t_max=8,
        marks=[(0.8, "SEV 置事件"), (2.8, "WFE 醒来")],
        phases=[(0.8, 2.8, "WFE 睡眠等事件")],
    )
    ax2.set_title("WFE：等事件寄存器置位，SEV 或中断都能置位", fontsize=10, pad=16)
    return save(fig, "3.22", "wfi-wfe-timing", output_dir)


def _dyn_power_dvfs(output_dir: Path | None) -> Path:
    """P 正比于 C V^2 f：定压 vs DVFS 曲线，以及时钟门控与电源门控对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)

    f = np.linspace(0.25, 1.0, 200)
    ax1.plot(f, f, color=PRIMARY, lw=1.9, label=r"定压：$P \propto f$")
    ax1.plot(f, f ** 3, color=SECONDARY, lw=1.9, label=r"降压调频（V 随 f）：$P \propto V^2 f \propto f^3$")
    ax1.axvline(0.5, color=GREY, ls=":", lw=1.0)
    ax1.plot([0.5], [0.5], "o", color=PRIMARY, ms=5)
    ax1.annotate("频率减半、电压不变：功耗减半", xy=(0.5, 0.5), xytext=(0.28, 0.74),
                 fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.plot([0.5], [0.125], "o", color=SECONDARY, ms=5)
    ax1.annotate("频率减半、电压也减半：功耗 1/8", xy=(0.5, 0.125), xytext=(0.56, 0.05),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0.25, 1.0)
    ax1.set_ylim(0, 1.05)
    ax1.set_xlabel("频率（相对满频）")
    ax1.set_ylabel("动态功耗（相对满频满压）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("DVFS：降频同时降压，功耗按三次方下降", fontsize=10)

    labels = ["Run（全速）", "时钟门控\n（空闲模块）", "电源门控\n（整域断电）"]
    dyn = [1.0, 0.15, 0.03]
    leak = [0.25, 0.25, 0.03]
    x = np.arange(3)
    ax2.bar(x, dyn, width=0.5, color=PRIMARY, label="动态功耗（翻转开关）")
    ax2.bar(x, leak, width=0.5, bottom=dyn, color=ORANGE, label="静态漏电（保持电源）")
    for i in range(3):
        ax2.text(i, dyn[i] + leak[i] + 0.03, "%.2f" % (dyn[i] + leak[i]), ha="center", fontsize=8.5,
                 color="#333333")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.5)
    ax2.set_ylim(0, 1.55)
    ax2.set_ylabel("功耗（相对 Run）")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("时钟门控只省动态功耗，电源门控连漏电一起省", fontsize=10)
    return save(fig, "3.22", "dyn-power-dvfs", output_dir)


def _itm_message(output_dir: Path | None) -> Path:
    """ITM 软件消息通道与 UART printf 的路径、阻塞对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    _box(ax1, 0.2, 3.2, 2.0, 1.0, "CPU 固件\n写 ITM_STIM", fc="#F5E6F0", ec=PURPLE)
    _box(ax1, 2.7, 3.2, 2.0, 1.0, "ITM\n按端口打包")
    _box(ax1, 5.2, 3.2, 2.0, 1.0, "TPIU / SWO\n串行输出")
    _box(ax1, 7.7, 3.2, 2.0, 1.0, "调试器\n解析日志", fc="#E8F5EE", ec=GREEN)
    arrow(ax1, (2.2, 3.7), (2.7, 3.7), color=PRIMARY, lw=1.4)
    arrow(ax1, (4.7, 3.7), (5.2, 3.7), color=PRIMARY, lw=1.4)
    arrow(ax1, (7.2, 3.7), (7.7, 3.7), color=PRIMARY, lw=1.4)

    _box(ax1, 0.2, 1.5, 2.0, 1.0, "printf\n写 UART_DR", fc="#FFF4E0", ec=ORANGE)
    _box(ax1, 2.7, 1.5, 2.0, 1.0, "UART\n逐字节发送")
    _box(ax1, 5.2, 1.5, 2.0, 1.0, "TX 移位\n需等待")
    _box(ax1, 7.7, 1.5, 2.0, 1.0, "外部串口\n占用引脚", fc="#F4F4F4", ec=GREY)
    arrow(ax1, (2.2, 2.0), (2.7, 2.0), color=ORANGE, lw=1.4)
    arrow(ax1, (4.7, 2.0), (5.2, 2.0), color=ORANGE, lw=1.4)
    arrow(ax1, (7.2, 2.0), (7.7, 2.0), color=ORANGE, lw=1.4)
    ax1.text(0.2, 0.9, "上：ITM 走调试通道，写完即返回\n下：UART printf 受波特率限制，要等发送",
             fontsize=8.3, va="top", color="#333333")
    ax1.set_xlim(0, 10.0)
    ax1.set_ylim(0.2, 4.5)
    ax1.axis("off")
    ax1.set_title("ITM 软件消息通道 vs UART printf", fontsize=10)

    timing(
        ax2,
        [
            {"name": "ITM 写入", "kind": "levels",
             "levels": [(0, 0.8, 0), (0.8, 1.0, 1), (1.0, 1.8, 0), (1.8, 2.0, 1), (2.0, 6, 0)]},
            {"name": "ITM 阻塞 CPU", "kind": "levels", "levels": [(0, 6, 0)]},
            {"name": "UART 阻塞 CPU", "kind": "levels",
             "levels": [(0, 0.8, 0), (0.8, 2.3, 1), (2.3, 2.8, 0), (2.8, 4.3, 1), (4.3, 6, 0)]},
        ],
        t_max=6,
        marks=[(0.8, "写 STIM"), (2.8, "printf 第 2 个字符")],
        phases=[(0.8, 2.0, "ITM 立即返回"), (2.8, 4.3, "等待 UART 发完")],
    )
    ax2.set_title("ITM 写入立即返回，UART printf 会阻塞 CPU", fontsize=10, pad=16)
    return save(fig, "3.22", "itm-message", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CORESIGHT, "3.22", "coresight-topology", output_dir),
        save_dot(LOW_POWER, "3.22", "low-power-states", output_dir),
        save_dot(PMU, "3.22", "pmu-path", output_dir),
        _jtag_swd(output_dir),
        _hw_breakpoint(output_dir),
        _sw_breakpoint_flow(output_dir),
        _watchpoint_singlestep(output_dir),
        _etm_compress(output_dir),
        _riscv_dm_path(output_dir),
        _pmu_ipc(output_dir),
        _dwt_latency(output_dir),
        _wfi_wfe(output_dir),
        _dyn_power_dvfs(output_dir),
        _itm_message(output_dir),
    ]
