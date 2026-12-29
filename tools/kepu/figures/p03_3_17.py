"""3.17 特权架构与系统寄存器：特权级对照与系统寄存器全景。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.17"]

PRIVILEGE = r"""
digraph privilege {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_x86 {
    label="x86：Ring 0–3";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x0 [label="Ring 0\n内核 / hypervisor", fillcolor="#FFF4E0", color="#D55E00"];
    x3 [label="Ring 3\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    x0 -> x3 [label="syscall / 中断门\n返回 sysret / iret"];
  }

  subgraph cluster_arm {
    label="ARMv8-A：EL0–EL3";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    el3 [label="EL3\n安全监控", fillcolor="#F5E6F0", color="#CC79A7"];
    el2 [label="EL2\nHypervisor", fillcolor="#FFF4E0", color="#D55E00"];
    el1 [label="EL1\n内核 / 固件", fillcolor="#EAF2F8", color="#0072B2"];
    el0 [label="EL0\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    el3 -> el2 [label="SCR_EL3.NS\nSMC"];
    el2 -> el1 [label="HVC"];
    el1 -> el0 [label="SVC / IRQ\n返回 ERET"];
  }

  subgraph cluster_rv {
    label="RISC-V：M / S / U";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    m [label="M-mode\n固件 / OpenSBI", fillcolor="#F5E6F0", color="#CC79A7"];
    s [label="S-mode\n内核", fillcolor="#EAF2F8", color="#0072B2"];
    u [label="U-mode\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    m -> s [label="mret\n（delegation）"];
    s -> u [label="sret / ecall"];
  }
}
"""

CSR = r"""
digraph csr {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.08", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  core [label="当前特权级\nCurrentEL / CPL / MPP\n决定能访问哪些寄存器", fillcolor="#FFF4E0", color="#D55E00"];

  subgraph cluster_arm {
    label="ARMv8-A 系统寄存器";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    arm [label="异常与状态：VBAR_EL1、ESR_EL1、ELR_EL1、SPSR_EL1\n内存：SCTLR_EL1、TTBR0/1_EL1、TCR_EL1、MAIR_EL1\n中断：DAIF、PSTATE\n计时：CNTPCT_EL0、PMCCNTR_EL0", fillcolor="#EAF2F8"];
  }

  subgraph cluster_rv {
    label="RISC-V CSR";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    rv [label="异常与状态：mstatus、mtvec、mepc、mcause、mtval\n内存：satp、pmpcfg0、pmpaddr0\n中断：mie、mip、mideleg\n计时：mcycle、minstret、mhartid", fillcolor="#E8F5EE", color="#009E73"];
  }

  subgraph cluster_x86 {
    label="x86 控制寄存器 / MSR";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x86 [label="控制：CR0、CR2、CR3、CR4、IA32_EFER\n异常：IDT、TSS.RSP0\n状态：RFLAGS、RIP、RSP\n性能：IA32_PERFCTR、IA32_PERFEVTSEL", fillcolor="#FFF4E0", color="#D55E00"];
  }

  core -> arm [lhead=cluster_arm, style=dashed];
  core -> rv [lhead=cluster_rv, style=dashed];
  core -> x86 [lhead=cluster_x86, style=dashed];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.17）：流程、位域、状态与对照图
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import PRIMARY, SECONDARY, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, bitfield, heatmap, panel_grid, save

C_FRONT = "#EAF2F8"
C_ISSUE = "#FFF4E0"
C_EXEC = "#E8F5EE"
C_ROB = "#F5E6F0"
C_WARN = "#FBE4E0"
C_GREY = "#F2F2F2"


def _pbox(ax, x, y, w, h, text, fc=C_FRONT, ec=PRIMARY, fs=9, lw=1.2, tc="#222222", weight="normal", z=2):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0,rounding_size=%.2f" % (min(w, h) * 0.12),
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            zorder=z + 1, fontweight=weight, linespacing=1.35)


def _parrow(ax, p0, p1, text=None, color="#555555", lw=1.3, ls="-", fs=8.2, rad=0.0,
            off=(0, 0), tpos=0.5, style="-|>", z=1):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=11, color=color, linewidth=lw,
            linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad, shrinkA=1.5, shrinkB=1.5,
            zorder=z,
        )
    )
    if text:
        ax.text(
            p0[0] + (p1[0] - p0[0]) * tpos + off[0],
            p0[1] + (p1[1] - p0[1]) * tpos + off[1],
            text, ha="center", va="center", fontsize=fs, color=color,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
            zorder=z + 1,
        )


def _pcanvas(width, height, xmax=100, ymax=60, title=None):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11, color="#333333", pad=8)
    return fig, ax


def _privilege_checkpoints(output_dir: Path | None) -> Path:
    """硬件在四个检查点现场判断，越权直接触发异常（1.1 表格配图）。"""
    fig, ax = _pcanvas(9.8, 4.8, 100, 58, "特权级不是软件约定：CPU 在四个检查点现场把关")
    _pbox(ax, 2, 46, 96, 8,
          "操作系统要的三件事都不能靠用户自觉：隔离（内存互不可见）· 兜底（出错能切回内核）· 资源控制（谁能关中断 / 改页表 / 碰设备）",
          fc=C_GREY, ec=GREY, fs=8.3, tc="#333333")
    checks = [
        (2, "① 指令译码\n当前特权级是否允许\n执行该指令", "越权 -> 非法指令异常\n/ 一般保护错误", C_FRONT, PRIMARY),
        (26, "② 访存\nMMU / MPU 权限位：\n读 / 写 / 执行、用户 / 内核", "越权 -> 缺页\n或保护异常", C_ISSUE, ORANGE),
        (50, "③ 系统寄存器访问\n当前级是否达到该寄存器\n要求的最低级", "越权 -> 非法指令\n/ 陷阱", C_EXEC, GREEN),
        (74, "④ 异常入口\n目标级、栈、屏蔽位\n由硬件设置", "不依赖软件正确性\n（入口天然可信）", C_ROB, PURPLE),
    ]
    for x, head, res, fc, ec in checks:
        _pbox(ax, x, 27, 24, 15, head, fc=fc, ec=ec, fs=8.2)
        _pbox(ax, x, 11, 24, 9, res, fc="white", ec=ec, fs=7.8, tc=ec)
        _parrow(ax, (x + 12, 27), (x + 12, 20), color=ec)
    ax.text(50, 4.0, "每条指令、每次访存、每次寄存器访问都现场检查；越权由硬件直接触发异常，不等人为守规矩",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "3.17", "privilege-checkpoints", output_dir)


def _privilege_state_transition(output_dir: Path | None) -> Path:
    """当前特权级是硬件状态：只能经受控入口改变（1.2 配图）。"""
    fig, ax = _pcanvas(9.4, 4.4, 100, 54, "特权级是硬件状态位：只能刷卡进门，不能自己改等级")
    _pbox(ax, 6, 28, 32, 14, "EL0 用户态\nCurrentEL = 0\n不能碰系统寄存器 / 特权指令", fc=C_EXEC, ec=GREEN, fs=8.8)
    _pbox(ax, 62, 28, 32, 14, "EL1 内核态\nCurrentEL = 1\n页表、缓存、中断控制", fc=C_FRONT, ec=PRIMARY, fs=8.8)
    _parrow(ax, (38, 38), (62, 38), "异常 / svc / ecall\n硬件升级 + 存旧状态", color=SECONDARY, fs=7.8, off=(0, 6.5))
    _parrow(ax, (62, 32), (38, 32), "eret / mret / sret\n恢复 PC 与 PSTATE", color=PRIMARY, fs=7.8, off=(0, -6.5))
    _pbox(ax, 6, 7, 88, 9,
          "普通指令直接写 CurrentEL / CPL / 当前模式：不存在这条指令；越权访问高特权级寄存器 -> 硬件触发异常",
          fc=C_WARN, ec=SECONDARY, fs=8.2, tc="#333333")
    ax.text(50, 49.5, "软件只能写“下一次异常返回时用哪一级”（如 SPSR / MPP），由返回指令一次性生效",
            ha="center", fontsize=8.3, color="#555555")
    return save(fig, "3.17", "privilege-state-transition", output_dir)


def _arm_el_bank_registers(output_dir: Path | None) -> Path:
    """每个 EL 有独立一套 bank 寄存器（2.2 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=3.8)
    rows = ["栈指针", "返回地址", "保存状态", "向量基址"]
    cols = ["EL0 用户态", "EL1 内核 / 固件", "EL2 Hypervisor", "EL3 Secure Monitor"]
    texts = [
        ["SP_EL0", "SP_EL1", "SP_EL2", "SP_EL3"],
        ["-", "ELR_EL1", "ELR_EL2", "ELR_EL3"],
        ["-", "SPSR_EL1", "SPSR_EL2", "SPSR_EL3"],
        ["-", "VBAR_EL1", "VBAR_EL2", "VBAR_EL3"],
    ]
    palette = ["#E8F5EE", "#EAF2F8", "#FFF4E0", "#F5E6F0"]
    colors = []
    for r in range(4):
        for c in range(4):
            colors.append("#F7F7F7" if texts[r][c] == "-" else palette[c])
    heatmap(ax, [[0] * 4 for _ in range(4)], rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=9.5)
    for lbl in ax.get_xticklabels():
        lbl.set_fontsize(9)
    for lbl in ax.get_yticklabels():
        lbl.set_fontsize(9)
    ax.set_title("每个 EL 有独立一套：SP / ELR / SPSR / VBAR 都带 _ELx 后缀", fontsize=10.5)
    ax.text(0.5, -0.30,
            "切换 EL 时硬件自动改用目标级的 bank 寄存器；同名寄存器在不同 EL 是不同物理存储\n"
            "EL3 的 SCR_EL3.NS 与 EL2 的 HCR_EL2 决定下一级看到的是安全 / 非安全世界、是否启用虚拟化",
            transform=ax.transAxes, ha="center", va="top", fontsize=8.3, color="#333333", linespacing=1.5)
    return save(fig, "3.17", "arm-el-bank-registers", output_dir)


def _system_reg_vs_memory(output_dir: Path | None) -> Path:
    """系统寄存器与普通内存的三个区别（3.1 配图）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.2)
    rows = ["权限", "副作用", "按异常级 bank"]
    cols = ["普通内存", "系统寄存器（CPU 控制面板）"]
    texts = [
        ["按页表 / MPU 权限位检查\n用户程序可读写自己的页", "低特权级访问高特权级寄存器\n译码阶段直接触发异常"],
        ["读写只改变数据本身\n值变了，硬件行为不变", "写 SCTLR_EL1.M 立刻改变 MMU 行为\n写 DAIF 立刻改变中断屏蔽"],
        ["同一个地址永远是同一个物理单元", "同名不同 EL 是不同物理寄存器\nSPSR_EL1 与 SPSR_EL2 各存各的"],
    ]
    colors = ["#F2F2F2", "#EAF2F8", "#F2F2F2", "#FFF4E0", "#F2F2F2", "#E8F5EE"]
    heatmap(ax, [[0, 1], [0, 1], [0, 1]], rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=8.8)
    for lbl in ax.get_xticklabels():
        lbl.set_fontsize(9.5)
    for lbl in ax.get_yticklabels():
        lbl.set_fontsize(9.5)
    ax.set_title("系统寄存器不是普通内存：带权限、带副作用、按异常级 bank", fontsize=10.5)
    ax.text(0.5, -0.20, "普通内存可以慢慢搬、搬错再改；系统寄存器的读写当场生效，写错顺序就可能立刻取指异常",
            transform=ax.transAxes, ha="center", va="top", fontsize=8.3, color="#555555")
    return save(fig, "3.17", "system-reg-vs-memory", output_dir)


def _sctlr_el1_bits(output_dir: Path | None) -> Path:
    """SCTLR_EL1 关键位域与开 MMU 的顺序（3.2 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.25, 1.0])
    bitfield(ax1, [
        {"name": "保留", "hi": 31, "lo": 20, "color": GREY},
        {"name": "WXN", "hi": 19, "lo": 19, "color": ORANGE},
        {"name": "保留", "hi": 18, "lo": 13, "color": GREY},
        {"name": "I", "hi": 12, "lo": 12, "color": SKY},
        {"name": "保留", "hi": 11, "lo": 3, "color": GREY},
        {"name": "C", "hi": 2, "lo": 2, "color": GREEN},
        {"name": "A", "hi": 1, "lo": 1, "color": PURPLE},
        {"name": "M", "hi": 0, "lo": 0, "color": SECONDARY},
    ], width=32, y=1.4, h=0.9, bit_ticks=False)
    ax1.set_ylim(-2.2, 3.3)
    ax1.set_title("SCTLR_EL1 关键位（低 20 位示意）", fontsize=10)
    ax1.text(16, 0.55,
             "M (bit 0)：MMU 使能       C (bit 2)：D-cache 使能\n"
             "I (bit 12)：I-cache 使能   A (bit 1)：对齐检查\n"
             "WXN (bit 19)：可写即不可执行（Write implies XN）",
             ha="center", va="top", fontsize=8.4, color="#333333", linespacing=1.55)
    ax1.text(16, -1.75, "其余位控制更多细节；固件最常操作的就是这 5 位",
             ha="center", fontsize=8.0, color="#555555")

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 62)
    ax2.axis("off")
    ax2.set_title("开 MMU 的顺序：先建表、再配属性、最后置 M", fontsize=10)
    steps = [
        (46, "① 建页表：填好各级页表项\n页表基址写入 TTBR0_EL1 / TTBR1_EL1", C_FRONT, PRIMARY),
        (28, "② 配翻译规则：TCR_EL1 定粒度与地址宽度\nMAIR_EL1 定 Device / Normal 内存属性", C_ISSUE, ORANGE),
        (10, "③ 最后置 SCTLR_EL1.M = 1\nMMU 开始翻译", C_EXEC, GREEN),
    ]
    for y, text, fc, ec in steps:
        _pbox(ax2, 4, y, 92, 12, text, fc=fc, ec=ec, fs=8.4)
    _parrow(ax2, (50, 46), (50, 40))
    _parrow(ax2, (50, 28), (50, 22))
    ax2.text(50, 3.5, "顺序颠倒 -> 页表还没准备好就翻译 -> 取指异常", ha="center", fontsize=8.2, color=SECONDARY)
    return save(fig, "3.17", "sctlr-el1-bits", output_dir)


def _csr_encoding_mstatus(output_dir: Path | None) -> Path:
    """CSR 12 位地址编码与 mstatus 的 MIE/MPIE/MPP 影子位（3.3 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.6, height=2.9)
    bitfield(ax1, [
        {"name": "只读", "hi": 11, "lo": 10, "color": SECONDARY},
        {"name": "最低特权级", "hi": 9, "lo": 8, "color": ORANGE},
        {"name": "编号", "hi": 7, "lo": 0, "color": PRIMARY},
    ], width=12, y=1.3, h=0.9, bit_ticks=False)
    ax1.set_ylim(-1.5, 3.1)
    ax1.set_title("CSR 地址 12 位：高位本身就写着权限", fontsize=10)
    ax1.text(6, 0.45,
             "csr[11:10] = 11 表示只读，否则可读写    csr[9:8]：00 用户 / 01 监督 / 11 机器（10 保留）\n"
             "csr[7:0] 编号    常用指令：csrrw 读改写、csrrs 置位、csrrc 清位（加 i 为立即数版本）",
             ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.5)

    bitfield(ax2, [
        {"name": "保留", "hi": 15, "lo": 13, "color": GREY},
        {"name": "MPP", "hi": 12, "lo": 11, "color": ORANGE},
        {"name": "保留", "hi": 10, "lo": 8, "color": GREY},
        {"name": "MPIE", "hi": 7, "lo": 7, "color": SKY},
        {"name": "保留", "hi": 6, "lo": 4, "color": GREY},
        {"name": "MIE", "hi": 3, "lo": 3, "color": GREEN},
        {"name": "保留", "hi": 2, "lo": 0, "color": GREY},
    ], width=16, y=1.3, h=0.9, bit_ticks=False)
    ax2.set_ylim(-1.5, 3.1)
    ax2.set_title("mstatus 的影子位：一次陷入 / 返回，不用软件逐位保存", fontsize=10)
    ax2.text(8, 0.45,
             "陷入时：MPIE <- MIE（存下中断使能）  MPP <- 陷入前的模式  MIE <- 0（关中断）\n"
             "mret 时：MIE <- MPIE，模式 <- MPP（一次性还原，所以只能记一级）",
             ha="center", va="top", fontsize=8.2, color="#333333", linespacing=1.5)
    return save(fig, "3.17", "csr-encoding-mstatus", output_dir)


def _exception_entry_steps(output_dir: Path | None) -> Path:
    """ARMv8 从 EL0 陷入 EL1 的 6 步硬件动作与 16 槽向量表（4.1 配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=5.4, width_ratios=[1.0, 1.15])
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 100)
    ax1.axis("off")
    ax1.set_title("EL0 陷入 EL1：硬件按固定顺序做 6 件事", fontsize=10)
    steps = [
        "① PSTATE -> SPSR_EL1（存旧状态）",
        "② 返回地址 PC -> ELR_EL1",
        "③ 原因 -> ESR_EL1；地址故障 -> FAR_EL1",
        "④ 切到 EL1，栈指针改用 SP_EL1",
        "⑤ 屏蔽 DAIF 中对应的中断",
        "⑥ PC <- VBAR_EL1 + 偏移，跳向量",
    ]
    for i, text in enumerate(steps):
        y = 84 - i * 14
        _pbox(ax1, 3, y, 94, 10.5, text, fc=C_FRONT if i < 3 else C_ISSUE,
              ec=PRIMARY if i < 3 else ORANGE, fs=8.4)
        if i < len(steps) - 1:
            _parrow(ax1, (50, y), (50, y - 3.5))
    ax1.text(50, 2.5, "只存最小可恢复现场：PC、PSTATE、原因\n其余通用寄存器由软件按需保存，入口才够快",
             ha="center", fontsize=8.0, color="#333333", linespacing=1.5)

    slots = [
        ("0x000", "当前 EL，SP0", "同步"), ("0x080", "当前 EL，SP0", "IRQ"),
        ("0x100", "当前 EL，SP0", "FIQ"), ("0x180", "当前 EL，SP0", "SError"),
        ("0x200", "当前 EL，SPx", "同步"), ("0x280", "当前 EL，SPx", "IRQ"),
        ("0x300", "当前 EL，SPx", "FIQ"), ("0x380", "当前 EL，SPx", "SError"),
        ("0x400", "低 EL，AArch64", "同步"), ("0x480", "低 EL，AArch64", "IRQ"),
        ("0x500", "低 EL，AArch64", "FIQ"), ("0x580", "低 EL，AArch64", "SError"),
        ("0x600", "低 EL，AArch32", "同步"), ("0x680", "低 EL，AArch32", "IRQ"),
        ("0x700", "低 EL，AArch32", "FIQ"), ("0x780", "低 EL，AArch32", "SError"),
    ]
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")
    ax2.set_title("向量表 16 槽：每槽 0x80 字节，共 0x800 字节", fontsize=10)
    ax2.add_patch(Rectangle((4, 89), 92, 6, facecolor=C_GREY, edgecolor="#555555", lw=1.0))
    ax2.text(16, 92, "偏移", ha="center", va="center", fontsize=8.5)
    ax2.text(52, 92, "来源", ha="center", va="center", fontsize=8.5)
    ax2.text(86, 92, "类型", ha="center", va="center", fontsize=8.5)
    for i, (off, src, typ) in enumerate(slots):
        y = 83.5 - i * 5.2
        is_svc = off == "0x400"
        fc = "#FDE8D7" if is_svc else ("white" if i % 2 == 0 else "#F7F9FB")
        ec = ORANGE if is_svc else "#BBBBBB"
        ax2.add_patch(Rectangle((4, y), 92, 4.8, facecolor=fc, edgecolor=ec, lw=1.2 if is_svc else 0.7))
        ax2.text(16, y + 2.4, off, ha="center", va="center", fontsize=8.0, family="monospace")
        ax2.text(52, y + 2.4, src, ha="center", va="center", fontsize=8.0)
        ax2.text(86, y + 2.4, typ, ha="center", va="center", fontsize=8.0)
    ax2.text(50, 1.5, "高亮行 0x400：低 EL 的 AArch64 同步异常 -> svc #0 从这里进入",
             ha="center", fontsize=7.8, color=ORANGE)
    return save(fig, "3.17", "exception-entry-steps", output_dir)


def _svc_ecall_return(output_dir: Path | None) -> Path:
    """SVC 与 ecall 的返回地址差异（4.2 配图）。"""
    fig, axes = panel_grid(2, ncols=1, width=8.8, height=2.9)
    cases = [
        (axes[0], "ARM64 SVC：ELR_EL1 = 下一条指令，处理完直接 eret",
         "svc #0\n0x1000", "前一条\n0x0FFC", "下一条\n0x1004",
         "ELR_EL1 = 0x1004（下一条）", (44, 32), (44, 30),
         "处理程序\n直接 eret\nPC <- ELR_EL1 = 0x1004", "不用手动修正返回地址"),
        (axes[1], "RISC-V ecall：sepc = ecall 本身，软件必须先 sepc += 4",
         "ecall\n0x2000", "前一条\n0x1FFC", "下一条\n0x2004",
         "sepc = 0x2000（ecall 本身）", (26, 32), (26, 30),
         "处理程序\n先 sepc += 4\n再 sret -> PC = 0x2004", "不加 4 会再次陷入同一条 ecall"),
    ]
    for ax, title, call, prev, nxt, saved, sp, st, handler, note in cases:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 42)
        ax.axis("off")
        ax.set_title(title, fontsize=9.8)
        _pbox(ax, 2, 20, 14, 10, prev, fc=C_GREY, ec=GREY, fs=8.2)
        _pbox(ax, 18, 20, 16, 10, call, fc=C_ISSUE, ec=ORANGE, fs=8.6)
        _pbox(ax, 36, 20, 16, 10, nxt, fc=C_EXEC, ec=GREEN, fs=8.4)
        _pbox(ax, 60, 20, 38, 10, handler, fc=C_FRONT, ec=PRIMARY, fs=7.8)
        _parrow(ax, (16, 25), (18, 25))
        _parrow(ax, (34, 25), (36, 25))
        sx = 10 if "RISC-V" in title else 30
        _pbox(ax, sx, 32, 42, 7, saved, fc=C_ROB, ec=PURPLE, fs=8.4)
        _parrow(ax, sp, st, color=PURPLE, ls="--")
        # 陷入：从 call 底部绕到处理程序底部，不穿过“下一条”框
        ax.plot([26, 26, 79], [20, 12, 12], color="#555555", lw=1.3, zorder=1)
        _parrow(ax, (79, 12), (79, 20), color="#555555")
        ax.text(52, 12, "陷入（向量入口）", ha="center", va="center", fontsize=7.6, color="#555555",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9), zorder=2)
        # 返回：从处理程序指回下一条指令
        _parrow(ax, (60, 25), (52, 25), color=PRIMARY, fs=7.6)
        ax.text(56, 28.5, "返回", ha="center", fontsize=7.6, color=PRIMARY)
        ax.text(50, 3.0, note, ha="center", fontsize=7.8, color="#555555")
    return save(fig, "3.17", "svc-ecall-return", output_dir)


def _stack_switch(output_dir: Path | None) -> Path:
    """x86 / ARM / RISC-V 三种特权级切换时的栈处理（4.3 配图）。"""
    fig, axes = panel_grid(3, width=3.6, height=4.2)

    # x86：TSS.RSP0 + 硬件压入 5 项
    ax = axes[0]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("x86：Ring3 -> Ring0 硬件压栈", fontsize=9.8)
    ax.add_patch(Rectangle((4, 60), 32, 28, facecolor=C_EXEC, edgecolor=GREEN, lw=1.2))
    ax.text(20, 91, "用户栈（Ring3）", ha="center", fontsize=8.4, color=GREEN)
    ax.text(20, 76, "用户局部数据\n（不可信）", ha="center", va="center", fontsize=8.0)
    ax.add_patch(Rectangle((58, 8), 38, 80, facecolor=C_ISSUE, edgecolor=ORANGE, lw=1.2))
    ax.text(77, 91, "内核栈（Ring0）", ha="center", fontsize=8.4, color=ORANGE)
    pushed = ["RIP", "CS", "RFLAGS", "RSP", "SS"]
    for i, name in enumerate(pushed):
        y = 72 - i * 9
        ax.add_patch(Rectangle((60, y), 34, 8, facecolor="white", edgecolor=ORANGE, lw=0.9))
        ax.text(77, y + 4, name, ha="center", va="center", fontsize=8.4)
    ax.text(77, 25, "内核原有内容", ha="center", fontsize=8.0, color="#555555")
    _pbox(ax, 4, 30, 42, 11, "TSS.RSP0\n内核栈顶指针", fc=C_FRONT, ec=PRIMARY, fs=8.2)
    _parrow(ax, (46, 36), (58, 66), "取内核栈", color=PRIMARY, fs=7.6, off=(0, -7), rad=-0.2)
    _parrow(ax, (36, 74), (60, 76), "硬件自动压 5 项", color=SECONDARY, fs=7.6, off=(0, 6), rad=0.12)
    ax.text(50, 2.5, "压栈顺序：旧 SS / RSP / RFLAGS / CS / RIP", ha="center", fontsize=7.8, color="#555555")

    # ARM：按目标 EL 选 SP_ELx，bank 寄存器保存现场
    ax = axes[1]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("ARM：按目标 EL 自动换 SP_ELx", fontsize=9.8)
    _pbox(ax, 4, 72, 38, 14, "EL0：SP_EL0\n用户栈", fc=C_EXEC, ec=GREEN, fs=8.6)
    _pbox(ax, 58, 72, 38, 14, "EL1：SP_EL1\n内核栈", fc=C_FRONT, ec=PRIMARY, fs=8.6)
    _parrow(ax, (42, 79), (58, 79), "异常进入\nSPSel 自动置 1", color=SECONDARY, fs=7.6, off=(0, 5.5))
    _pbox(ax, 6, 38, 88, 18,
          "ELR_EL1 <- 返回地址\nSPSR_EL1 <- 旧 PSTATE\n（存在 bank 寄存器，不压到栈上）",
          fc=C_ROB, ec=PURPLE, fs=8.2)
    _parrow(ax, (23, 72), (30, 56), color=PURPLE, ls="--")
    ax.text(50, 28, "硬件只换栈指针并写 bank 寄存器\n软件在入口按需保存通用寄存器",
            ha="center", va="top", fontsize=8.0, color="#333333", linespacing=1.5)
    ax.text(50, 2.5, "返回：eret 恢复 PSTATE 与 SP", ha="center", fontsize=7.8, color="#555555")

    # RISC-V：无硬件换栈，软件用 sscratch 交换
    ax = axes[2]
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("RISC-V：硬件不换栈，软件交换", fontsize=9.8)
    _pbox(ax, 4, 74, 42, 12, "sp -> 用户栈", fc=C_EXEC, ec=GREEN, fs=8.6)
    _pbox(ax, 54, 74, 42, 12, "sscratch -> 内核栈", fc=C_FRONT, ec=PRIMARY, fs=8.6)
    _parrow(ax, (46, 80), (54, 80), "交换", color=SECONDARY, fs=7.8, off=(0, 4))
    _pbox(ax, 4, 50, 92, 15,
          "① 入口第一条：csrrw sp, sscratch, sp\n交换后 sp = 内核栈，sscratch = 用户 sp",
          fc=C_ISSUE, ec=ORANGE, fs=8.0)
    _pbox(ax, 4, 30, 92, 13, "② 返回前再交换一次\nsp 回到用户栈，sscratch 存回内核 sp",
          fc=C_FRONT, ec=PRIMARY, fs=8.0)
    _parrow(ax, (50, 74), (50, 65), color=ORANGE)
    _parrow(ax, (50, 50), (50, 43), color=PRIMARY)
    _pbox(ax, 4, 8, 92, 14, "必须先换栈再访存\n不能先用用户 sp 读写内存", fc=C_WARN, ec=SECONDARY, fs=8.0, tc="#333333")
    ax.text(50, 3.0, "mscratch / sscratch 用来暂存内核栈指针", ha="center", fontsize=7.6, color="#555555")
    return save(fig, "3.17", "stack-switch", output_dir)


def _syscall_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：ARM64 Linux 的 write(1, buf, 5) 从 EL0 到 EL1 再返回。"""
    fig, ax = _pcanvas(10.2, 5.6, 100, 68)
    ax.text(50, 65.5, "走一遍：ARM64 Linux 的 write(1, buf, 5) —— svc 陷入、内核执行、eret 返回",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color="#333333")
    _pbox(ax, 2, 46, 30, 13,
          "① EL0 用户态：libc write(1, buf, 5)\nx8 = 64（write）  x0 = 1（stdout）\nx1 = buf  x2 = 5",
          fc=C_EXEC, ec=GREEN, fs=8.2)
    _pbox(ax, 38, 46, 24, 13, "② 执行 svc #0\n陷入 EL1", fc=C_ISSUE, ec=ORANGE, fs=8.8)
    _parrow(ax, (32, 52.5), (38, 52.5), color="#555555")
    _pbox(ax, 38, 21, 24, 18,
          "③ 硬件入口\nSPSR_EL1 <- PSTATE\nELR_EL1 <- svc 下一条\nESR_EL1.EC = 0x15\n切到 EL1，SP -> SP_EL1",
          fc=C_FRONT, ec=PRIMARY, fs=7.8)
    _parrow(ax, (50, 46), (50, 39), color=PRIMARY)
    _pbox(ax, 66, 21, 32, 18,
          "④ 内核分派 + 执行\n保存通用寄存器，读 x8 = 64\n查系统调用表 -> sys_write\n校验用户指针，拷贝 5 字节，驱动输出",
          fc=C_FRONT, ec=PRIMARY, fs=7.8)
    _parrow(ax, (62, 30), (66, 30), color=PRIMARY)
    _pbox(ax, 66, 2, 32, 13,
          "⑤ 返回：x0 = 5\n恢复寄存器，执行 eret\nPSTATE <- SPSR_EL1\nPC <- ELR_EL1（svc 下一条）",
          fc=C_EXEC, ec=GREEN, fs=7.8)
    _parrow(ax, (82, 21), (82, 15), color=GREEN)
    ax.plot([66, 34, 34], [8.5, 8.5, 52.5], color=GREEN, lw=1.4, ls="--", zorder=1)
    _parrow(ax, (34, 52.5), (32, 52.5), color=GREEN)
    ax.text(34, 60, "eret 回 EL0", ha="center", fontsize=8.2, color=GREEN)
    _pbox(ax, 2, 2, 30, 22,
          "检查点\nESR_EL1.EC 是否为 0x15\nELR_EL1 是否指向 svc 下一条\n返回后 x0 是否为写入字节数\n用户指针非法 -> 返回 -EFAULT",
          fc=C_ROB, ec=PURPLE, fs=7.7)
    return save(fig, "3.17", "syscall-walkthrough", output_dir)


def _firmware_privilege_ladder(output_dir: Path | None) -> Path:
    """TF-A 各阶段的特权级阶梯与 RISC-V / x86 启动降级（第 6 节配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.8, width_ratios=[1.45, 1.0])

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 100)
    ax1.axis("off")
    ax1.set_title("ARM TF-A：启动时最高特权，交接前逐级降级", fontsize=10)
    levels = [(88, "EL3"), (68, "S-EL1"), (48, "EL2 / EL1"), (28, "EL1"), (9, "EL0")]
    for y, name in levels:
        ax1.text(7, y, name, ha="center", va="center", fontsize=8.4, color="#555555", rotation=0)
        ax1.plot([14, 98], [y, y], color="#E3E3E3", ls=":", lw=0.8, zorder=0)
    _pbox(ax1, 16, 82, 24, 12, "BL1\nEL3：复位入口\n信任根、加载 BL2", fc=C_ROB, ec=PURPLE, fs=7.8)
    _pbox(ax1, 44, 82, 26, 12, "BL2\nEL3 或 S-EL1\n加载 BL31/32/33\n校验镜像", fc=C_FRONT, ec=PRIMARY, fs=7.8)
    _pbox(ax1, 74, 82, 24, 12, "BL31\nEL3 常驻\n运行时服务\nPSCI、SMC 分发", fc=C_ISSUE, ec=ORANGE, fs=7.8)
    _pbox(ax1, 44, 62, 26, 12, "BL32\nS-EL1：可信 OS\n如 OP-TEE", fc=C_EXEC, ec=GREEN, fs=7.8)
    _pbox(ax1, 44, 42, 26, 12, "BL33\nEL2 或 EL1\nU-Boot / UEFI", fc=C_FRONT, ec=PRIMARY, fs=7.8)
    _pbox(ax1, 44, 23, 26, 10, "OS 内核（EL1）", fc=C_FRONT, ec=PRIMARY, fs=8.0)
    _pbox(ax1, 44, 4, 26, 10, "用户应用（EL0）", fc=C_EXEC, ec=GREEN, fs=8.0)
    _parrow(ax1, (40, 88), (44, 88))
    _parrow(ax1, (70, 88), (74, 88))
    _parrow(ax1, (57, 82), (57, 74))
    ax1.plot([44, 41, 41], [84, 84, 48], color="#555555", lw=1.2, zorder=1)
    _parrow(ax1, (41, 48), (44, 48))
    _parrow(ax1, (57, 62), (57, 54))
    _parrow(ax1, (57, 42), (57, 33))
    _parrow(ax1, (57, 23), (57, 14))
    ax1.text(50, 1.0, "BL31 常驻 EL3 提供运行时服务；BL33 交给 OS 前要装好向量表、栈、页表",
             ha="center", fontsize=7.4, color="#555555")

    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")
    ax2.set_title("RISC-V 与 x86：同样从最高特权降下来", fontsize=10)
    rv = [(84, "M-mode：OpenSBI\nSBI 服务、委托异常"), (60, "S-mode：U-Boot"),
          (38, "S-mode：Linux 内核"), (14, "U-mode：用户程序")]
    x86 = [(84, "SMM：独立环境\n电源 / 热事件"), (60, "UEFI（Ring0）"),
           (38, "OS 内核（Ring0）"), (14, "用户程序（Ring3）")]
    ax2.text(25, 95, "RISC-V", ha="center", fontsize=9, color=GREEN, fontweight="bold")
    ax2.text(75, 95, "x86", ha="center", fontsize=9, color=SECONDARY, fontweight="bold")
    for (y, t), fc, ec in zip(rv, [C_ROB, C_FRONT, C_FRONT, C_EXEC], [PURPLE, PRIMARY, PRIMARY, GREEN]):
        _pbox(ax2, 2, y - 8, 46, 16, t, fc=fc, ec=ec, fs=7.5)
    for (y, t), fc, ec in zip(x86, [C_ROB, C_FRONT, C_FRONT, C_EXEC], [PURPLE, PRIMARY, PRIMARY, GREEN]):
        _pbox(ax2, 52, y - 8, 46, 16, t, fc=fc, ec=ec, fs=7.5)
    for y0, y1, lab in ((76, 68, "mret"), (52, 46, "mret"), (30, 22, "sret")):
        _parrow(ax2, (25, y0), (25, y1), lab, color=GREEN, fs=7.4, off=(5, 0))
    for y0, y1, lab in ((76, 68, "RSM"), (52, 46, "交接"), (30, 22, "iret")):
        _parrow(ax2, (75, y0), (75, y1), lab, color=SECONDARY, fs=7.4, off=(6, 0))
    ax2.text(50, 1.5, "SMM 由 SMI 进入；复位后都在最高特权，交接前必须降级并关好门",
             ha="center", fontsize=7.4, color="#555555")
    return save(fig, "3.17", "firmware-privilege-ladder", output_dir)


def _bank_register_why(output_dir: Path | None) -> Path:
    """为什么用 bank 寄存器：存内存可被用户破坏，bank 在 CPU 内一步完成（第 7 节配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.0)
    for ax, title, mid, mid_fc, mid_ec, res, res_fc, res_ec, bottom in [
        (ax1, "如果现场存到内存：用户可能先动手脚",
         "把旧 PC 与 PSTATE 写到内存栈\n栈指针 SP 由用户程序控制",
         C_ISSUE, ORANGE,
         "用户事先改掉 SP 或页表 -> 入口读到不可信现场 -> 内核被攻破",
         C_WARN, SECONDARY,
         "存内存还要访存，可能触发缺页或被中断插队"),
        (ax2, "bank 寄存器在 CPU 内部：一步完成、用户碰不到",
         "CPU 内部 bank：\nELR_EL1 <- PC，SPSR_EL1 <- PSTATE",
         C_FRONT, PRIMARY,
         "原子完成、用户不可见 -> 入口拿到可信现场；eret 一次恢复 PC 与 PSTATE",
         C_EXEC, GREEN,
         "权限译码在译码阶段完成，不需要 MMU 参与"),
    ]:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.axis("off")
        ax.set_title(title, fontsize=9.6)
        _pbox(ax, 2, 80, 96, 12, "异常发生的瞬间：必须先存旧 PC 与 PSTATE", fc=C_GREY, ec=GREY, fs=8.4)
        _pbox(ax, 2, 52, 96, 18, mid, fc=mid_fc, ec=mid_ec, fs=8.4)
        _parrow(ax, (50, 80), (50, 70))
        _pbox(ax, 2, 22, 96, 20, res, fc=res_fc, ec=res_ec, fs=8.2)
        _parrow(ax, (50, 52), (50, 42))
        ax.text(50, 8, bottom, ha="center", fontsize=7.9, color="#555555")
    return save(fig, "3.17", "bank-register-why", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PRIVILEGE, "3.17", "privilege-levels", output_dir),
        save_dot(CSR, "3.17", "csr-bank", output_dir),
        _privilege_checkpoints(output_dir),
        _privilege_state_transition(output_dir),
        _arm_el_bank_registers(output_dir),
        _system_reg_vs_memory(output_dir),
        _sctlr_el1_bits(output_dir),
        _csr_encoding_mstatus(output_dir),
        _exception_entry_steps(output_dir),
        _svc_ecall_return(output_dir),
        _stack_switch(output_dir),
        _syscall_walkthrough(output_dir),
        _firmware_privilege_ladder(output_dir),
        _bank_register_why(output_dir),
    ]
