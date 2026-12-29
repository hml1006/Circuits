"""3.11 从逻辑门到单周期处理器：单周期数据通路与控制信号流向。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.11"]

DOT = r"""
digraph single_cycle {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7];

  pc     [label="PC\n寄存器"];
  imem   [label="指令存储器\nInst[31:0]"];
  rf     [label="寄存器堆\n2 读 1 写"];
  imm    [label="立即数\n生成器"];
  alu    [label="ALU\n加/减/与/或"];
  dmem   [label="数据存储器\n读/写"];
  wbmux  [label="写回\n多路选择器", shape=diamond, fillcolor="#FDF2E3"];
  pcmux  [label="PC 选择\n多路选择器", shape=diamond, fillcolor="#FDF2E3"];
  ctrl   [label="控制单元\nopcode → 控制信号", fillcolor="#FDE8D7", color="#D55E00"];

  pc -> imem [label="地址"];
  imem -> rf [label="rs1 / rs2"];
  imem -> imm [label="imm"];
  rf -> alu [label="读数据1"];
  rf -> dmem [label="rs2 写数据"];
  imm -> alu [label="立即数"];
  alu -> dmem [label="地址"];
  alu -> wbmux [label="运算结果"];
  dmem -> wbmux [label="读出数据"];
  wbmux -> rf [label="写回数据"];
  alu -> pcmux [label="Zero"];
  imem -> pcmux [label="PC+4"];
  pcmux -> pc [label="下一 PC"];

  imem -> ctrl [label="opcode", style=dashed, color="#D55E00"];
  ctrl -> rf [label="RegWrite", style=dashed, color="#D55E00"];
  ctrl -> alu [label="ALUOp / ALUSrc", style=dashed, color="#D55E00"];
  ctrl -> dmem [label="MemRead / MemWrite", style=dashed, color="#D55E00"];
  ctrl -> wbmux [label="MemtoReg", style=dashed, color="#D55E00"];
  ctrl -> pcmux [label="Branch", style=dashed, color="#D55E00"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.11）：位域、框图、数据通路对比与时序
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

from common import ACCENT, PRIMARY, SECONDARY
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, bitfield, dot_graph, panel_grid, save, timing


def _rv32_encoding(output_dir: Path | None) -> Path:
    """R 型 add 与 I 型 lw 的 32 位机器码位域（字段位置固定）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.8, height=2.4)
    bitfield(
        ax1,
        [
            {"name": "funct7", "hi": 31, "lo": 25, "val": "0000000"},
            {"name": "rs2", "hi": 24, "lo": 20, "val": "00111"},
            {"name": "rs1", "hi": 19, "lo": 15, "val": "00110"},
            {"name": "funct3", "hi": 14, "lo": 12, "val": "000"},
            {"name": "rd", "hi": 11, "lo": 7, "val": "00101"},
            {"name": "opcode", "hi": 6, "lo": 0, "val": "0110011"},
        ],
        width=32,
        y=0.0,
        h=0.8,
        bit_ticks=False,
    )
    ax1.set_title("R 型 add x5, x6, x7：0x007302B3（寄存器-寄存器运算）", fontsize=10)
    ax1.text(
        16,
        -0.45,
        "opcode=0110011 判 R 型；rs1=x6、rs2=x7 读出 12 和 30，rd=x5 接收结果",
        ha="center",
        fontsize=8.5,
    )
    bitfield(
        ax2,
        [
            {"name": "imm[11:0]", "hi": 31, "lo": 20, "val": "000000001100", "color": ORANGE},
            {"name": "rs1", "hi": 19, "lo": 15, "val": "00110"},
            {"name": "funct3", "hi": 14, "lo": 12, "val": "010"},
            {"name": "rd", "hi": 11, "lo": 7, "val": "00101"},
            {"name": "opcode", "hi": 6, "lo": 0, "val": "0000011"},
        ],
        width=32,
        y=0.0,
        h=0.8,
        bit_ticks=False,
    )
    ax2.set_title("I 型 lw x5, 12(x6)：0x00C32283（立即数 / 加载）", fontsize=10)
    ax2.text(
        16,
        -0.45,
        "opcode=0000011 判加载；imm=000000001100 即 12，地址 = x6 + 12；rs1=x6，rd=x5",
        ha="center",
        fontsize=8.5,
    )
    return save(fig, "3.11", "rv32-encoding", output_dir)


def _fetch_unit(output_dir: Path | None) -> Path:
    """3.1 取指部件：PC 送地址，PC 下一值在 PC+4 与分支目标中二选一。"""
    nodes = [
        ("pc", "PC 寄存器\n（存下一条指令地址）", {"fillcolor": "#D6EAF8"}),
        ("imem", "指令存储器", None),
        ("inst", "指令字 Inst[31:0]", {"shape": "note", "fillcolor": "#F4F4F4", "color": "#999999"}),
        ("add4", "PC + 4", None),
        ("target", "分支目标\nPC + 立即数偏移", None),
        ("pcmux", "PC 选择\n多路选择器", {"shape": "diamond", "style": "filled", "fillcolor": "#FDF2E3", "color": "#D55E00"}),
    ]
    edges = [
        ("pc", "imem", "地址"),
        ("imem", "inst", "读出"),
        ("pc", "add4", "PC"),
        ("add4", "pcmux", "PC+4"),
        ("target", "pcmux", "分支目标"),
        ("pcmux", "pc", "下一 PC", {"style": "dashed"}),
    ]
    dot = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={
            "label": "取指部件：PC 送地址读出指令；PC 下一值由多路选择器二选一",
            "labelloc": "t",
            "fontsize": "11",
        },
    )
    return save_dot(dot, "3.11", "fetch-unit", output_dir)


def _regfile_port(output_dir: Path | None) -> Path:
    """3.2 寄存器堆：两读一写端口框图与边沿写入时序。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.6, width_ratios=[1.35, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(-0.3, 5.8)
    ax1.axis("off")
    ax1.add_patch(
        FancyBboxPatch((3.4, 1.9), 3.2, 2.6, boxstyle="round,pad=0.06",
                       facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.6)
    )
    ax1.text(5.0, 3.2, "寄存器堆\n32 个 32 位寄存器", ha="center", va="center", fontsize=10)

    ax1.text(0.1, 4.15, "读地址1\nInst[24:20] (rs1)", ha="left", va="center", fontsize=8.5)
    arrow(ax1, (2.7, 4.15), (3.4, 4.05), color=PRIMARY)
    ax1.text(0.1, 3.0, "读地址2\nInst[19:15] (rs2)", ha="left", va="center", fontsize=8.5)
    arrow(ax1, (2.7, 3.0), (3.4, 3.1), color=PRIMARY)

    arrow(ax1, (6.6, 4.05), (7.9, 4.15), color=SECONDARY)
    ax1.text(8.0, 4.15, "读数据1\n(rs1 的值)", ha="left", va="center", fontsize=8.5)
    arrow(ax1, (6.6, 3.1), (7.9, 3.0), color=SECONDARY)
    ax1.text(8.0, 3.0, "读数据2\n(rs2 的值)", ha="left", va="center", fontsize=8.5)

    ax1.text(0.1, 0.6, "写地址 Inst[11:7] (rd)", ha="left", va="center", fontsize=8.5)
    arrow(ax1, (2.5, 0.7), (3.8, 1.9), color=PRIMARY)
    ax1.text(4.3, 0.6, "写数据（写回结果）", ha="left", va="center", fontsize=8.5)
    arrow(ax1, (5.2, 0.7), (5.2, 1.9), color=PRIMARY)
    ax1.text(7.7, 0.6, "写使能 RegWrite\n（来自控制器）", ha="left", va="center", fontsize=8.5, color=ORANGE)
    arrow(ax1, (7.6, 1.0), (6.6, 2.1), color=ORANGE, ls="--")

    ax1.text(5.0, 5.35, "读端口：组合逻辑，地址一变数据立刻跟变", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(5.0, -0.1, "写端口：只在时钟上升沿且 RegWrite=1 时写入", ha="center", fontsize=8.5, color=ORANGE)
    ax1.set_title("两个读端口 + 一个写端口", fontsize=10)

    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "RegWrite", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 8, 0)], "color": ORANGE},
        {"name": "写地址 x5", "kind": "levels", "levels": [(0, 1, "x"), (1, 8, 1)], "color": PRIMARY},
        {"name": "写数据 42", "kind": "levels", "levels": [(0, 1.5, "x"), (1.5, 8, 1)], "color": PRIMARY},
        {"name": "读数据1", "kind": "levels", "levels": [(0, 0.8, "x"), (1.2, 8, 1)], "color": SECONDARY, "xlabel": "时间（格）"},
    ]
    timing(
        ax2,
        rows,
        t_max=8,
        marks=[(2.0, "上升沿")],
        phases=[(0, 1, "无效"), (1, 2, "准备"), (2, 4, "等边沿"), (4, 8, "已写入")],
    )
    ax2.set_title("写端口：上升沿采样，读端口随时可读", fontsize=10)
    return save(fig, "3.11", "regfile-port", output_dir)


def _imm_sign_extend(output_dir: Path | None) -> Path:
    """3.3 立即数生成器：I 型 Inst[31:20] 的符号扩展（例 -4）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.8, height=2.3)
    bitfield(
        ax1,
        [
            {"name": "imm[11:0]", "hi": 31, "lo": 20, "val": "111111111100", "color": ORANGE},
            {"name": "其余字段（rs1 / funct3 / rd / opcode）", "hi": 19, "lo": 0, "val": "", "color": GREY},
        ],
        width=32,
        y=0.0,
        h=0.8,
        bit_ticks=False,
    )
    ax1.set_title("I 型立即数：Inst[31:20] 只有 12 位（示例 1111 1111 1100，即 -4）", fontsize=10)
    ax1.text(
        16,
        -0.45,
        "12 位补码的最高位是符号位；不同指令类型的立即数字段位置不同，由多路选择器按类型拼接",
        ha="center",
        fontsize=8.5,
    )
    bitfield(
        ax2,
        [
            {"name": "符号扩展：20 位全复制符号位 1", "hi": 31, "lo": 12, "val": "11111111111111111111", "color": SKY},
            {"name": "imm[11:0]", "hi": 11, "lo": 0, "val": "111111111100", "color": ORANGE},
        ],
        width=32,
        y=0.0,
        h=0.8,
        bit_ticks=False,
    )
    ax2.set_title("符号扩展后：0xFFFFFFFC（仍然是 -4）", fontsize=10)
    ax2.text(
        16,
        -0.45,
        "符号位为 1 时高位全补 1；符号位为 0 时高位全补 0，正负号保持不变",
        ha="center",
        fontsize=8.5,
    )
    return save(fig, "3.11", "imm-sign-extend", output_dir)


def _datapath_add_lw(output_dir: Path | None) -> Path:
    """4. 同一张数据通路上 add 与 lw 的路径高亮对比。"""
    dot = r"""
digraph add_lw {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.45;
  splines=spline;
  label="同一张数据通路：add 与 lw 各走哪条路";
  labelloc=t;
  fontsize=11;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.12,0.06", fontname="WenQuanYi Zen Hei", fontsize=10];
  edge [fontname="WenQuanYi Zen Hei", fontsize=9, arrowsize=0.7];

  subgraph cluster_add {
    label="add x5, x6, x7：不访存，ALU 结果直接写回（实际 6 单位）";
    style="dashed"; color="#0072B2"; fontsize=11; rankdir=LR;
    a_pc [label="PC\n0x100"];
    a_imem [label="指令存储器"];
    a_rf [label="寄存器堆\n读出 x6=12、x7=30", fillcolor="#D6EAF8"];
    a_imm [label="立即数生成器", fillcolor="#F5F5F5", color="#BBBBBB", fontcolor="#999999"];
    a_alu [label="ALU\n12 + 30 = 42", fillcolor="#D6EAF8"];
    a_dmem [label="数据存储器", fillcolor="#F5F5F5", color="#BBBBBB", fontcolor="#999999"];
    a_wb [label="写回 MUX", shape=diamond, style="filled", fillcolor="#FDF2E3", color="#D55E00"];
    a_pc -> a_imem [label="地址", color="#0072B2", penwidth=2.0];
    a_imem -> a_rf [label="Inst", color="#0072B2", penwidth=2.0];
    a_rf -> a_alu [label="12、30", color="#0072B2", penwidth=2.0];
    a_imm -> a_alu [style=dashed, color="#CCCCCC"];
    a_alu -> a_dmem [style=dashed, color="#CCCCCC"];
    a_dmem -> a_wb [style=dashed, color="#CCCCCC"];
    a_alu -> a_wb [label="42", color="#0072B2", penwidth=2.0];
    a_wb -> a_rf [label="写回 x5=42", color="#0072B2", penwidth=2.0, constraint=false];
  }

  subgraph cluster_lw {
    label="lw x5, 12(x6)：多经过数据存储器（实际 10 单位，决定时钟周期）";
    style="dashed"; color="#D55E00"; fontsize=11; rankdir=LR;
    l_pc [label="PC\n0x100"];
    l_imem [label="指令存储器"];
    l_rf [label="寄存器堆\n读出 x6=12", fillcolor="#FDE8D7", color="#D55E00"];
    l_imm [label="立即数生成器\nimm=12", fillcolor="#FDE8D7", color="#D55E00"];
    l_alu [label="ALU\n12 + 12 = 24", fillcolor="#FDE8D7", color="#D55E00"];
    l_dmem [label="数据存储器\n读地址 24", fillcolor="#FDE8D7", color="#D55E00"];
    l_wb [label="写回 MUX", shape=diamond, style="filled", fillcolor="#FDF2E3", color="#D55E00"];
    l_pc -> l_imem [label="地址", color="#D55E00", penwidth=2.0];
    l_imem -> l_rf [label="rs1", color="#D55E00", penwidth=2.0];
    l_imem -> l_imm [label="Inst[31:20]", color="#D55E00", penwidth=2.0];
    l_rf -> l_alu [label="12", color="#D55E00", penwidth=2.0];
    l_imm -> l_alu [label="12", color="#D55E00", penwidth=2.0];
    l_alu -> l_dmem [label="地址 24", color="#D55E00", penwidth=2.0];
    l_dmem -> l_wb [label="读出数据", color="#D55E00", penwidth=2.0];
    l_alu -> l_wb [style=dashed, color="#CCCCCC"];
    l_wb -> l_rf [label="写回 x5", color="#D55E00", penwidth=2.0, constraint=false];
  }
}
"""
    return save_dot(dot, "3.11", "datapath-add-vs-lw", output_dir)


def _ctrl_signal_map(output_dir: Path | None) -> Path:
    """5. 控制器：opcode 到 7 个控制信号，再到各自控制的 MUX / 使能端。"""
    nodes = [
        ("op", "指令字段\nopcode + funct3", {"shape": "parallelogram", "style": "filled", "fillcolor": "#FFF4E0", "color": "#D55E00"}),
        ("ctrl", "控制单元\n纯组合逻辑", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_regwrite", "RegWrite", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_alusrc", "ALUSrc", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_memread", "MemRead", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_memwrite", "MemWrite", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_memtoreg", "MemtoReg", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_branch", "Branch", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("s_aluop", "ALUOp", {"fillcolor": "#FDE8D7", "color": "#D55E00"}),
        ("t_rf", "寄存器堆写使能\n1 写、0 不写", None),
        ("t_alusrc", "ALU 第二操作数 MUX\n0 选 rs2，1 选立即数", None),
        ("t_memread", "数据存储器读使能\n1 读、0 不读", None),
        ("t_memwrite", "数据存储器写使能\n1 写、0 不写", None),
        ("t_memtoreg", "写回 MUX\n0 选 ALU，1 选存储器", None),
        ("t_branch", "PC 选择 MUX\n1 允许分支目标", None),
        ("t_aluop", "ALU 运算选择\n加 / 减 / 与 / 或", None),
    ]
    edges = [
        ("op", "ctrl", "指令编码"),
        ("ctrl", "s_regwrite", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_alusrc", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_memread", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_memwrite", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_memtoreg", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_branch", "", {"color": "#D55E00", "style": "dashed"}),
        ("ctrl", "s_aluop", "", {"color": "#D55E00", "style": "dashed"}),
        ("s_regwrite", "t_rf", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_alusrc", "t_alusrc", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_memread", "t_memread", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_memwrite", "t_memwrite", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_memtoreg", "t_memtoreg", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_branch", "t_branch", "", {"color": "#D55E00", "penwidth": "1.6"}),
        ("s_aluop", "t_aluop", "", {"color": "#D55E00", "penwidth": "1.6"}),
    ]
    dot = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={
            "label": "控制单元把操作码翻成 7 个开关信号，每个信号控制一个 MUX 或使能端",
            "labelloc": "t",
            "fontsize": "11",
            "ranksep": "0.55",
            "nodesep": "0.22",
        },
    )
    return save_dot(dot, "3.11", "ctrl-signal-map", output_dir)


def _add_cycle_timeline(output_dir: Path | None) -> Path:
    """走一遍：add 指令在一个周期内的取指、读寄存器、ALU 与写回。"""
    fig, (ax,) = panel_grid(1, width=10.0, height=2.8)
    segs = [
        (0, 2, "取指\nPC=0x100", PRIMARY, "#EAF2F8"),
        (2, 3, "译码/读寄存器\n读出 12、30", GREEN, "#E8F5EE"),
        (3, 5, "ALU\n12+30=42", SKY, "#EAF6FC"),
        (5, 6, "写回\n选 ALU 结果", ORANGE, "#FDF2E3"),
        (6, 10, "空等：lw 的访存段（4 单位）", GREY, "#F2F2F2"),
    ]
    for x0, x1, label, edge, face in segs:
        ax.add_patch(Rectangle((x0, 0.25), x1 - x0, 0.6, facecolor=face, edgecolor=edge, lw=1.4))
        ax.text((x0 + x1) / 2, 0.55, label, ha="center", va="center",
                fontsize=8 if x1 - x0 >= 1.5 else 7.5, color="#333333")
    ax.plot([0, 0, 5, 5, 10, 10], [1.25, 1.65, 1.65, 1.25, 1.25, 1.65], color=PRIMARY, lw=1.6)
    ax.text(-0.15, 1.45, "CLK", ha="right", va="center", fontsize=9)
    ax.text(9.95, 1.95, "t=10 上升沿：x5 <- 42，PC <- 0x104", ha="right", va="center", fontsize=8.5, color=PRIMARY)
    ax.text(6.08, 1.02, "数据在 t=6 就绪，等到上升沿才真正写入", ha="left", va="center", fontsize=8, color=ORANGE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.2)
    ax.set_xticks(range(11))
    ax.set_yticks([])
    ax.set_xlabel("时间（归一化延迟单位；单周期时钟 = 10）")
    ax.set_title("走一遍：add x5, x6, x7 的单周期时间线", fontsize=10)
    return save(fig, "3.11", "add-cycle-timeline", output_dir)


def _single_cycle_bottleneck(output_dir: Path | None) -> Path:
    """6. 单周期瓶颈：lw 用满 10 单位，add 只需 6，浪费 4。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.0)
    stages = [("取指", 2, PRIMARY), ("读寄存器", 1, GREEN), ("ALU", 2, SKY), ("访存", 4, ORANGE), ("写回", 1, PURPLE)]

    left = 0
    for name, w, c in stages:
        ax.barh(1, w, left=left, height=0.55, facecolor=c, alpha=0.55, edgecolor=c, lw=1.2)
        ax.text(left + w / 2, 1, name, ha="center", va="center", fontsize=7.5 if w <= 1 else 8.5, color="#222222")
        left += w
    ax.text(left + 0.2, 1, "= 10（时钟周期）", va="center", fontsize=8.5, color="#333333")

    left = 0
    for name, w, c in stages[:3] + stages[4:]:
        ax.barh(0, w, left=left, height=0.55, facecolor=c, alpha=0.55, edgecolor=c, lw=1.2)
        ax.text(left + w / 2, 0, name, ha="center", va="center", fontsize=7.5 if w <= 1 else 8.5, color="#222222")
        left += w
    ax.barh(0, 4, left=6, height=0.55, facecolor="#F2F2F2", edgecolor=GREY, hatch="//", lw=1.0)
    ax.text(8, 0, "浪费 4：等 lw 的访存段", ha="center", va="center", fontsize=8.5, color="#555555",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5))
    ax.text(10.2, 0, "= 6，浪费 4", va="center", fontsize=8.5, color="#333333")

    ax.set_xlim(0, 13.4)
    ax.set_ylim(-0.6, 1.6)
    ax.set_yticks([1, 0], ["lw", "add"])
    ax.set_xlabel("归一化延迟（表格给定的相对值）")
    ax.set_title("单周期时钟由最慢的 lw 决定：10 单位；add 只需 6", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "3.11", "single-cycle-bottleneck", output_dir)


def _dmem_interface(output_dir: Path | None) -> Path:
    """3.5 数据存储器接口：地址、写入数据、读写控制与读出数据。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(
        FancyBboxPatch((3.8, 1.8), 2.8, 2.4, boxstyle="round,pad=0.06",
                       facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.6)
    )
    ax.text(5.2, 3.0, "数据存储器\n（按地址读 / 写）", ha="center", va="center", fontsize=10)

    ax.text(0.1, 3.9, "地址\n（来自 ALU 结果）", ha="left", va="center", fontsize=8.5)
    arrow(ax, (2.6, 3.9), (3.8, 3.9), color=PRIMARY)
    ax.text(0.1, 2.4, "写入数据\n（rs2 的值）", ha="left", va="center", fontsize=8.5)
    arrow(ax, (2.6, 2.4), (3.8, 2.4), color=PRIMARY)

    ax.text(5.2, 5.2, "MemRead / MemWrite（来自控制器）", ha="center", va="center", fontsize=8.5, color=ORANGE)
    arrow(ax, (5.2, 4.9), (5.2, 4.2), color=ORANGE, ls="--")

    arrow(ax, (6.6, 3.0), (7.8, 3.0), color=SECONDARY)
    ax.text(7.9, 3.0, "读出数据\n（送到写回 MUX\n作为 lw 的写回来源）", ha="left", va="center", fontsize=8.5)

    ax.text(5.0, 0.7, "只有 lw / sw 会读写它：lw 时 MemRead=1，sw 时 MemWrite=1，其他指令两个都为 0",
            ha="center", fontsize=8.5, color="#555555")
    ax.set_title("数据存储器接口：读/写由控制信号决定", fontsize=10)
    return save(fig, "3.11", "dmem-interface", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "3.11", "single-cycle-datapath", output_dir),
        _rv32_encoding(output_dir),
        _fetch_unit(output_dir),
        _regfile_port(output_dir),
        _imm_sign_extend(output_dir),
        _datapath_add_lw(output_dir),
        _ctrl_signal_map(output_dir),
        _add_cycle_timeline(output_dir),
        _single_cycle_bottleneck(output_dir),
        _dmem_interface(output_dir),
    ]
