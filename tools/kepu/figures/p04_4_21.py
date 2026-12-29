"""4.21 UVM RAL 与覆盖率：前门/后门访问路径与 CDV 闭环。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.21"]

RAL_DOT = r"""
digraph ral {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  tc  [label="test / sequence\nreg.write() / update()", fillcolor="#FFF4E0", color="#D55E00"];
  blk [label="uvm_reg_block\nctrl / status / data"];
  fld [label="uvm_reg_field\n位域 + 访问策略", fillcolor="#DCEBF7"];
  map [label="uvm_reg_map\n基地址 + 偏移"];
  adp [label="uvm_reg_adapter\nreg2bus / bus2reg", fillcolor="#FFF9E8", color="#B8860B"];
  bus [label="Bus Agent\nAPB / AXI-Lite"];
  dut [label="DUT 寄存器\n（真实触发器）", fillcolor="#E8F5EE", color="#009E73"];
  pre [label="uvm_reg_predictor\n更新镜像值", fillcolor="#F5E6F0", color="#CC79A7"];

  tc -> blk [label="按名字选寄存器"];
  blk -> fld [style=dotted, label="包含"];
  blk -> map [label="地址翻译"];
  map -> adp [label="生成总线事务"];
  adp -> bus [label="前门：走协议"];
  bus -> dut [label="真实读写"];
  bus -> pre [style=dashed, label="监听事务"];
  pre -> blk [style=dashed, label="同步镜像", color="#CC79A7"];
  blk -> dut [style=dashed, label="后门：poke / peek\n绕过总线", color="#D55E00"];
}
"""

CDV_DOT = r"""
digraph cdv {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  sim [label="跑仿真\n定向 + 约束随机", fillcolor="#FFF4E0", color="#D55E00"];
  col [label="收集覆盖率\ncovergroup / 代码覆盖"];
  gap [label="找空洞\n未命中的 bin / 交叉", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  fix [label="补定向激励\n或放宽约束"];
  upd [label="更新约束 / 种子\n下一轮仿真"];
  done [label="覆盖率收敛\n进入签核", fillcolor="#E8F5EE", color="#009E73"];

  sim -> col;
  col -> gap;
  gap -> fix [label="有空洞"];
  fix -> upd;
  upd -> sim [label="再跑一轮"];
  gap -> done [label="无空洞"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(RAL_DOT, "4.21", "ral-access-path", output_dir),
        save_dot(CDV_DOT, "4.21", "cdv-loop", output_dir),
        _ral_stack(output_dir),
        _ral_classes(output_dir),
        _ctrl_reg_fields(output_dir),
        _frontdoor_walk(output_dir),
        _cross_coverage(output_dir),
        _code_cov_six(output_dir),
        _cov_merge(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.21）：按小节补齐图解
# ---------------------------------------------------------------------------

from common import PRIMARY, SECONDARY  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    bitfield,
    heatmap,
    panel_grid,
    plt_rect,
    save,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, lw=1.1, color="#222222"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=color, linespacing=1.25)


def _arr(ax, p0, p1, color="#444444", lw=1.2, ls="-", rad=0.0, style="-|>"):
    ax.annotate(
        "", xy=p1, xytext=p0,
        arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls,
                        connectionstyle="arc3,rad=%.2f" % rad, shrinkA=0, shrinkB=0),
    )


def _blank(ax, xlim, ylim, title=None, fs=10):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _ral_stack(output_dir: Path | None) -> Path:
    """1.1 RAL 模型分层（替换原 ASCII 示意图）：用例层 -> 模型层 -> 适配/预测层 -> 总线层。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=5.0)
    _blank(ax, (0, 10.4), (0, 8.0),
           "RAL 分层：用例按寄存器名访问，adapter 翻成总线事务，predictor 同步镜像", fs=10.5)

    bands = [
        (6.9, 7.8, "#FFF9E8", "#B8860B", "用例层"),
        (4.0, 6.55, "#EAF2F8", PRIMARY, "RAL 模型层"),
        (2.0, 3.6, "#FFF4E0", ORANGE, "适配 / 预测层"),
        (0.25, 1.6, "#E8F5EE", GREEN, "总线层"),
    ]
    for y0, y1, fc, ec, name in bands:
        ax.add_patch(plt_rect(0.1, y0, 10.2, y1 - y0, facecolor=fc, edgecolor=ec, lw=0.9, alpha=0.5))
        ax.text(0.25, (y0 + y1) / 2, name, ha="left", va="center", fontsize=8.5,
                color=ec, fontweight="bold")

    # 用例层
    _box(ax, 1.55, 7.06, 2.3, 0.55, "Test Sequence", fc="#FFFFFF", ec="#B8860B", fs=8.5)
    _box(ax, 4.15, 7.06, 5.75, 0.55, "reg_model.ctrl_reg.write(status, 0x1)",
         fc="#FFFFFF", ec="#B8860B", fs=8.2)

    # RAL 模型层
    _box(ax, 1.55, 5.15, 2.15, 0.72, "ctrl_reg\nuvm_reg", fc="#FFFFFF", ec=PRIMARY, fs=8.2)
    _box(ax, 3.95, 5.15, 2.15, 0.72, "stat_reg\nuvm_reg", fc="#FFFFFF", ec=PRIMARY, fs=8.2)
    _box(ax, 6.35, 5.15, 2.15, 0.72, "data_reg\nuvm_reg", fc="#FFFFFF", ec=PRIMARY, fs=8.2)
    _box(ax, 2.7, 4.25, 5.2, 0.68, "uvm_reg_map：基地址 + 偏移", fc="#FFFFFF", ec=PRIMARY, fs=8.4)

    # 适配 / 预测层
    _box(ax, 1.55, 2.3, 3.1, 0.8, "uvm_reg_adapter\nreg2bus() / bus2reg()",
         fc="#FFFFFF", ec=ORANGE, fs=8.2)
    _box(ax, 6.1, 2.3, 3.1, 0.8, "uvm_reg_predictor\npredict()", fc="#FFFFFF", ec=PURPLE, fs=8.2)

    # 总线层
    _box(ax, 1.55, 0.5, 7.65, 0.7, "Bus Agent（APB / AXI-Lite）：monitor 采到每笔总线事务",
         fc="#FFFFFF", ec=GREEN, fs=8.2)

    # 箭头
    _arr(ax, (5.2, 6.9), (5.2, 6.55), color="#B8860B")
    ax.text(5.35, 6.72, "按寄存器名选目标", ha="left", va="center", fontsize=7.8, color="#B8860B")

    _arr(ax, (2.6, 5.15), (3.5, 4.93), color=GREY, lw=1.0)
    _arr(ax, (5.0, 5.15), (5.1, 4.93), color=GREY, lw=1.0)
    _arr(ax, (7.4, 5.15), (6.9, 4.93), color=GREY, lw=1.0)

    _arr(ax, (2.9, 4.25), (2.9, 3.1), color=ORANGE)
    ax.text(3.05, 3.8, "reg2bus：寄存器事务 -> 总线事务", ha="left", va="center",
            fontsize=7.8, color=ORANGE)

    _arr(ax, (2.5, 2.3), (2.5, 1.2), color=PRIMARY)
    ax.text(2.4, 1.78, "写事务下行", ha="right", va="center", fontsize=7.6, color=PRIMARY)
    _arr(ax, (3.8, 1.2), (3.8, 2.3), color=PRIMARY)
    ax.text(3.9, 1.78, "读回上行", ha="left", va="center", fontsize=7.6, color=PRIMARY)

    _arr(ax, (7.4, 1.2), (7.4, 2.3), color=PURPLE, ls="--")
    ax.text(7.55, 1.78, "monitor 广播事务", ha="left", va="center", fontsize=7.6, color=PURPLE)
    _arr(ax, (6.4, 3.1), (6.4, 4.25), color=PURPLE, ls="--")
    ax.text(6.55, 3.8, "predict() 更新镜像", ha="left", va="center", fontsize=7.8, color=PURPLE)

    return save(fig, "4.21", "ral-stack", output_dir)


def _ral_classes(output_dir: Path | None) -> Path:
    """1.2 RAL 核心类：左图模型嵌套关系，右图 desired / mirrored 两个值各由谁改。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.4, width_ratios=[1.0, 1.05])

    # ---- 左：块 -> 寄存器 -> 字段，map 记基地址与偏移 ----
    _blank(ax1, (0, 10), (0, 7.6), "模型里有什么：块 -> 寄存器 -> 字段", fs=9.8)
    ax1.add_patch(plt_rect(0.15, 2.5, 9.7, 4.95, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax1.text(0.4, 7.1, "uvm_reg_block：my_reg_block（寄存器的容器）", ha="left", va="center",
             fontsize=8.2, color=PRIMARY, fontweight="bold")

    ax1.add_patch(plt_rect(0.45, 4.4, 3.3, 2.45, facecolor="#FFFFFF", edgecolor=PRIMARY, lw=1.0))
    ax1.text(2.1, 6.58, "ctrl_reg（uvm_reg）", ha="center", va="center", fontsize=8.2)
    for yy, txt, c in ((5.95, "enable  [0]  RW  复位 0", ORANGE),
                       (5.32, "mode  [2:1]  RW  复位 00", SKY),
                       (4.69, "int_mask [10:3] RW 复位 8'hFF", GREEN)):
        ax1.add_patch(plt_rect(0.62, yy, 2.96, 0.42, facecolor=c, edgecolor="#666666", lw=0.8, alpha=0.3))
        ax1.text(2.1, yy + 0.21, txt, ha="center", va="center", fontsize=7.2)

    _box(ax1, 4.1, 5.6, 2.5, 0.85, "status（uvm_reg）\nRO，偏移 0x04", fc="#FFFFFF", ec=PRIMARY, fs=7.8)
    _box(ax1, 6.95, 5.6, 2.5, 0.85, "data（uvm_reg）\nRW，偏移 0x08", fc="#FFFFFF", ec=PRIMARY, fs=7.8)
    _box(ax1, 0.45, 2.8, 9.0, 1.05,
         "uvm_reg_map：default_map（地址翻译表）\n基地址 0x0000_0000 + 偏移：ctrl 0x00、status 0x04、data 0x08",
         fc="#FFFFFF", ec=PRIMARY, fs=7.8)

    _arr(ax1, (2.1, 4.4), (2.6, 3.85), color=GREY, lw=1.0)
    _arr(ax1, (5.35, 5.6), (4.9, 3.85), color=GREY, lw=1.0)
    _arr(ax1, (8.2, 5.6), (7.4, 3.85), color=GREY, lw=1.0)

    ax1.text(5.0, 2.05, "add_reg(reg, 偏移, 权限)：每个寄存器带着偏移登记进 map",
             ha="center", va="center", fontsize=7.6, color="#555555")
    ax1.text(5.0, 1.55, "字段用 configure(this, size, lsb, access, reset, ...) 声明位宽与最低位",
             ha="center", va="center", fontsize=7.6, color="#555555")

    # ---- 右：desired / mirrored 与各方法 ----
    _blank(ax2, (0, 10), (0, 7.6), "两个值：desired（想写的）与 mirrored（以为 DUT 里是）", fs=9.2)
    _box(ax2, 0.25, 6.25, 1.4, 0.8, "set()", fc="#FFFFFF", ec=ORANGE, fs=8.2)
    _box(ax2, 2.0, 6.2, 2.5, 0.9, "desired 期望值\nset() 只改这里", fc="#FFF4E0", ec=ORANGE, fs=7.8)
    _box(ax2, 4.9, 6.2, 2.5, 0.9, "update()\n把 desired 变成\n一笔总线写事务",
         fc="#FFFFFF", ec=ORANGE, fs=7.4)
    _arr(ax2, (1.65, 6.65), (2.0, 6.65), color=ORANGE)
    _arr(ax2, (4.5, 6.65), (4.9, 6.65), color=ORANGE)

    _box(ax2, 4.9, 4.55, 2.5, 1.0, "uvm_reg_adapter\nreg2bus：写事务\nbus2reg：读回值",
         fc="#FFF9E8", ec="#B8860B", fs=7.4)
    _box(ax2, 7.75, 4.55, 2.1, 1.0, "Bus Agent\nAPB / AXI-Lite", fc="#FFFFFF", ec=PRIMARY, fs=7.6)
    _box(ax2, 7.75, 2.95, 2.1, 1.0, "DUT 寄存器\n真实触发器", fc="#E8F5EE", ec=GREEN, fs=7.6)
    _box(ax2, 5.0, 2.95, 1.9, 1.0, "monitor\nanalysis_port", fc="#DCEBF7", ec=SKY, fs=7.6)
    _box(ax2, 0.4, 2.95, 2.7, 1.1, "uvm_reg_predictor\npredict()：bus2reg\n更新镜像",
         fc="#F5E6F0", ec=PURPLE, fs=7.4)
    _box(ax2, 0.4, 4.55, 2.7, 1.0, "mirrored 镜像值\npredictor 写它；\nread()/mirror() 也改它",
         fc="#F5E6F0", ec=PURPLE, fs=7.4)

    _arr(ax2, (6.15, 6.2), (6.15, 5.55), color=ORANGE)
    _arr(ax2, (7.4, 5.05), (7.75, 5.05), color="#B8860B")
    ax2.text(7.57, 5.85, "总线事务", ha="center", va="center", fontsize=7.0, color="#B8860B")
    _arr(ax2, (8.8, 4.55), (8.8, 3.95), color=PRIMARY)
    ax2.text(8.9, 4.25, "总线读写", ha="left", va="center", fontsize=7.0, color=PRIMARY)
    _arr(ax2, (8.1, 4.55), (6.8, 3.95), color=PURPLE, ls="--")
    ax2.text(7.05, 4.32, "监听事务", ha="center", va="center", fontsize=7.0, color=PURPLE)
    _arr(ax2, (5.0, 3.45), (3.1, 3.45), color=PURPLE)
    ax2.text(4.05, 3.64, "analysis_port", ha="center", va="center", fontsize=6.4, color=PURPLE)
    _arr(ax2, (1.75, 4.05), (1.75, 4.55), color=PURPLE)
    ax2.text(1.9, 4.3, "更新镜像", ha="left", va="center", fontsize=7.2, color=PURPLE)

    ax2.add_patch(plt_rect(0.4, 0.45, 9.45, 1.95, facecolor="#F7F7F7", edgecolor=GREY, lw=0.8))
    ax2.text(0.6, 1.75, "read() / mirror()：前门读回，返回值写进 mirrored，可与 desired 比对",
             ha="left", va="center", fontsize=7.4, color="#333333")
    ax2.text(0.6, 1.15, "poke() / peek()：后门直接读写 DUT，绕过 adapter，不自动更新 mirrored",
             ha="left", va="center", fontsize=7.4, color="#333333")
    ax2.text(0.6, 0.72, "镜像值只有在 predictor 收到总线事务或显式 mirror() 后才同步",
             ha="left", va="center", fontsize=7.4, color=SECONDARY)

    return save(fig, "4.21", "ral-classes", output_dir)


def _ctrl_reg_fields(output_dir: Path | None) -> Path:
    """1.3 寄存器模型定义：ctrl_reg 位域条与 default_map 地址表（数值取自正文 configure/add_reg）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.9, width_ratios=[1.0, 1.05])

    bitfield(
        ax1,
        [
            {"name": "int_mask", "hi": 10, "lo": 3, "val": "8'hFF", "color": GREEN},
            {"name": "", "hi": 2, "lo": 1, "val": "00", "color": SKY},
            {"name": "", "hi": 0, "lo": 0, "val": "0", "color": ORANGE},
        ],
        width=11, y=2.75, h=1.15, bit_ticks=False,
    )
    ax1.set_xlim(-0.9, 11.7)
    ax1.set_ylim(0.0, 5.2)
    ax1.axis("off")
    ax1.annotate("enable", xy=(10.5, 3.95), xytext=(10.5, 4.65), ha="center", fontsize=8.2,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.annotate("mode", xy=(9.0, 3.95), xytext=(8.1, 4.65), ha="center", fontsize=8.2,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    ax1.text(5.4, 4.95, "ctrl_reg 共 32 位，图中放大 bit[10:0]", ha="center", va="center",
             fontsize=8.0, color="#555555")
    rows = [
        (ORANGE, "enable：bit0，RW，复位 1'b0"),
        (SKY, "mode：bit[2:1]，RW，复位 2'b00"),
        (GREEN, "int_mask：bit[10:3]，RW，复位 8'hFF"),
        (GREY, "bit[31:11]：保留，读回 0、写入无效"),
    ]
    for i, (c, txt) in enumerate(rows):
        y = 2.05 - i * 0.5
        ax1.text(-0.75, y, "■", color=c, fontsize=8, va="center")
        ax1.text(-0.3, y, txt, fontsize=7.8, va="center", color="#222222")
    ax1.set_title("ctrl_reg 位域：三个字段都是 RW", fontsize=9.8)

    _blank(ax2, (0, 10), (0, 5.2), "default_map 地址表：基地址 0x0000_0000 + 偏移", fs=9.8)
    cols = [(0.3, 1.8), (2.1, 2.9), (5.0, 1.5), (6.5, 3.3)]
    header = ["偏移", "寄存器", "权限", "绝对地址"]
    table = [
        ["0x00", "ctrl（ctrl_reg）", "RW", "0x0000_0000"],
        ["0x04", "status", "RO", "0x0000_0004"],
        ["0x08", "data", "RW", "0x0000_0008"],
    ]
    for (x, w), txt in zip(cols, header):
        ax2.add_patch(plt_rect(x, 3.7, w, 0.55, facecolor="#D6E4F5", edgecolor="#666666", lw=0.8))
        ax2.text(x + w / 2, 3.975, txt, ha="center", va="center", fontsize=8.2, fontweight="bold")
    for r, row in enumerate(table):
        y = 3.0 - r * 0.62
        fc = "#FFFFFF" if r % 2 == 0 else "#F4F7FA"
        for (x, w), txt in zip(cols, row):
            ax2.add_patch(plt_rect(x, y, w, 0.55, facecolor=fc, edgecolor="#999999", lw=0.7))
            ax2.text(x + w / 2, y + 0.275, txt, ha="center", va="center", fontsize=7.8)
    ax2.text(0.3, 1.05, "create_map(\"default_map\", 32'h0000_0000, 4, UVM_LITTLE_ENDIAN)",
             ha="left", va="center", fontsize=7.2, color="#333333")
    ax2.text(0.3, 0.55, "add_reg(ctrl, 32'h0000, \"RW\")：偏移按字节递增，每个占 4 字节",
             ha="left", va="center", fontsize=7.4, color="#555555")

    return save(fig, "4.21", "ctrl-reg-fields", output_dir)


def _frontdoor_walk(output_dir: Path | None) -> Path:
    """走一遍：前门写 ctrl_reg 再读回的五泳道时序（数值取自正文：偏移 0x00，写入 0x7FD）。"""
    fig, (ax,) = panel_grid(1, width=11.2, height=4.6)
    _blank(ax, (0, 12.5), (0.05, 5.3), "前门写 ctrl_reg 再读回：五条泳道各做什么", fs=10.5)

    lanes = [
        (4.6, "sequence", "#FFF9E8", "#B8860B"),
        (3.6, "adapter", "#FFF4E0", ORANGE),
        (2.6, "bus agent", "#EAF2F8", PRIMARY),
        (1.6, "DUT", "#E8F5EE", GREEN),
        (0.6, "predictor", "#F5E6F0", PURPLE),
    ]
    for yc, name, fc, ec in lanes:
        ax.add_patch(plt_rect(0.05, yc - 0.33, 12.4, 0.66, facecolor=fc, edgecolor=ec, lw=0.8, alpha=0.45))
        ax.text(0.15, yc, name, ha="left", va="center", fontsize=8.6, color=ec, fontweight="bold")

    # sequence 泳道
    _box(ax, 1.45, 4.29, 1.5, 0.62, "set(enable=1)\nset(mode=2)", fc="#FFFFFF", ec="#B8860B", fs=7.2)
    _box(ax, 3.2, 4.29, 1.3, 0.62, "update(status)", fc="#FFFFFF", ec="#B8860B", fs=7.4)
    _box(ax, 7.05, 4.29, 1.45, 0.62, "read(status, v)", fc="#FFFFFF", ec="#B8860B", fs=7.4)
    _box(ax, 9.15, 4.25, 2.9, 0.7, "比对点：v == mirrored ?\nstatus == UVM_IS_OK",
         fc="#FFF4E0", ec=ORANGE, fs=7.3)

    # adapter 泳道
    _box(ax, 3.2, 3.29, 2.15, 0.62, "reg2bus：写\naddr 0x00, data 0x7FD",
         fc="#FFFFFF", ec=ORANGE, fs=7.1)
    _box(ax, 7.05, 3.29, 1.8, 0.62, "reg2bus：读\naddr 0x00", fc="#FFFFFF", ec=ORANGE, fs=7.2)
    _box(ax, 9.35, 3.29, 2.6, 0.62, "bus2reg：\n把读回值译成 0x7FD", fc="#FFFFFF", ec=ORANGE, fs=7.2)

    # bus agent 泳道
    _box(ax, 3.4, 2.29, 2.45, 0.62, "APB 写：PSEL=1, PEN=1\nPADDR=0x00, PWDATA=0x7FD",
         fc="#FFFFFF", ec=PRIMARY, fs=7.0)
    _box(ax, 7.3, 2.29, 2.3, 0.62, "APB 读：PADDR=0x00\n等 PREADY=1",
         fc="#FFFFFF", ec=PRIMARY, fs=7.1)

    # DUT 泳道
    _box(ax, 3.4, 1.29, 2.45, 0.62, "地址译码 + 写时序\nctrl_reg 存下 0x7FD",
         fc="#FFFFFF", ec=GREEN, fs=7.0)
    _box(ax, 7.3, 1.29, 2.3, 0.62, "读回 0x7FD\n（int_mask 仍为 8'hFF）",
         fc="#FFFFFF", ec=GREEN, fs=7.0)

    # predictor 泳道
    _box(ax, 3.5, 0.29, 3.15, 0.62, "monitor 事务 -> bus2reg\nmirrored 更新为 0x7FD",
         fc="#FFFFFF", ec=PURPLE, fs=7.1)

    # 写路径箭头
    _arr(ax, (2.95, 4.6), (3.2, 4.6), color="#B8860B")
    _arr(ax, (3.85, 4.29), (3.85, 3.91), color="#B8860B")
    _arr(ax, (4.25, 3.29), (4.25, 2.91), color=ORANGE)
    _arr(ax, (4.45, 2.29), (4.45, 1.91), color=PRIMARY)
    _arr(ax, (5.8, 2.29), (6.5, 0.91), color=PURPLE, ls="--")
    ax.text(6.42, 1.5, "monitor", ha="left", va="center", fontsize=6.8, color=PURPLE)

    # 读回路径箭头
    _arr(ax, (7.75, 4.29), (7.75, 3.91), color="#B8860B")
    _arr(ax, (8.3, 3.29), (8.3, 2.91), color=ORANGE)
    _arr(ax, (8.45, 2.29), (8.45, 1.91), color=PRIMARY)
    _arr(ax, (9.6, 1.6), (9.9, 3.29), color=PRIMARY)
    ax.text(9.95, 2.5, "读回 0x7FD", ha="left", va="center", fontsize=6.9, color=PRIMARY)
    _arr(ax, (10.4, 3.91), (10.4, 4.25), color="#B8860B")

    ax.text(3.9, 5.08, "① 写：set 改 desired，update 走前门", ha="center", va="center",
            fontsize=8.5, color=ORANGE)
    ax.text(9.4, 5.08, "② 读回：read 再比对镜像", ha="center", va="center",
            fontsize=8.5, color=PRIMARY)

    return save(fig, "4.21", "frontdoor-walk", output_dir)


def _cross_coverage(output_dir: Path | None) -> Path:
    """2.1 功能覆盖率：cx_burst 交叉网格与 cp_addr_transition 的转移 bin（命中状态为教学示例）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.9, width_ratios=[1.15, 1.0])

    rows = ["fixed", "incr", "wrap"]
    cols = ["len_1", "len_4", "len_8", "len_16", "len_other"]
    hits = [
        [1, 1, 1, 1, 0],
        [0, 1, 1, 1, 1],
        [1, 0, 0, 1, 0],
    ]
    n_hit = sum(sum(r) for r in hits)
    grid = [[0] * 5 for _ in range(3)]
    texts = [["命中" if v else "空洞" for v in r] for r in hits]
    colors = ["#CFEBD9" if v else "#FDE6DC" for r in hits for v in r]
    heatmap(ax1, grid, rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=8.5,
            row_label="burst_type（cp_burst_type）")
    ax1.tick_params(labelsize=8.5)
    ax1.set_xlabel("burst_len（cp_burst_len）\n绿 = 已命中，橙 = 空洞", fontsize=8.2)
    ax1.set_title("cx_burst 交叉覆盖：%d/15 = %.0f%%" % (n_hit, 100 * n_hit / 15), fontsize=9.8)

    _blank(ax2, (0, 10), (0, 6.4), "cp_addr_transition：记连续两笔的地址跳变", fs=9.4)
    ax2.text(0.4, 5.75, "写法：bins 名字 = (上一笔 => 这一笔)", ha="left", va="center",
             fontsize=7.8, color="#555555")
    ax2.text(1.15, 5.2, "上一笔", ha="center", va="center", fontsize=7.6, color="#555555")
    ax2.text(3.95, 5.2, "这一笔", ha="center", va="center", fontsize=7.6, color="#555555")
    rows_t = [
        (4.55, "4", "sequential", "命中", GREEN),
        (3.15, "0x10", "same_page", "空洞", ORANGE),
        (1.75, "0x1000", "random_acc", "空洞", ORANGE),
    ]
    for yc, tgt, name, state, c in rows_t:
        _box(ax2, 0.4, yc - 0.33, 1.5, 0.66, "0", fc="#FFFFFF", ec="#666666", fs=8.4)
        _arr(ax2, (1.95, yc), (3.1, yc), color=c, lw=1.4)
        _box(ax2, 3.15, yc - 0.33, 1.6, 0.66, tgt, fc="#FFFFFF", ec=c, fs=8.4)
        ax2.text(4.95, yc + 0.12, "bins %s" % name, ha="left", va="center", fontsize=8.0, color="#222222")
        ax2.text(4.95, yc - 0.2, "%s（0 => %s）" % (state, tgt), ha="left", va="center",
                 fontsize=7.6, color=c)
    ax2.text(5.0, 0.88, "报告：cx_burst %d/15、cp_addr_transition 1/3" % n_hit,
             ha="center", va="center", fontsize=7.6, color="#333333")
    ax2.text(5.0, 0.45, "其它覆盖点：burst_type 3/3、burst_len 5/5、addr_range 2/3、data_size 3/3",
             ha="center", va="center", fontsize=7.0, color="#777777")

    return save(fig, "4.21", "cross-coverage", output_dir)


def _code_cov_six(output_dir: Path | None) -> Path:
    """2.2 代码覆盖率：同一段小 RTL 上的六种覆盖（命中数为教学示例，目标值取自正文表格）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.2, width_ratios=[1.2, 1.0])

    _blank(ax1, (0, 10), (0, 9.0), "同一段 RTL：行都走到了，分支还缺一格", fs=9.6)
    code = [
        (1, "always_ff @(posedge clk) begin", ""),
        (2, "  if (!rst_n) state <= IDLE;", "复位/正常都走过"),
        (3, "  else case (state)", ""),
        (4, "    IDLE: if (start && !busy) state <= RUN;", "两种结果都走过"),
        (5, "    RUN : if (done) state <= DONE;", "只走 done=1，缺 done=0"),
        (6, "    DONE: state <= IDLE;", "走过"),
        (7, "    default: state <= IDLE;", "走过（非法状态）"),
        (8, "  endcase", ""),
        (9, "end", ""),
    ]
    for i, (num, text, note) in enumerate(code):
        y = 8.35 - i * 0.72
        ax1.text(0.3, y, str(num), ha="right", va="center", fontsize=7.4, color=GREY, family="monospace")
        ax1.text(0.5, y, text, ha="left", va="center", fontsize=7.0, family="monospace", color="#222222")
        if note:
            col = ORANGE if "缺" in note else GREEN
            ax1.text(5.9, y, note, ha="left", va="center", fontsize=7.2, color=col)
    ax1.text(0.2, 1.45, "第 2、4、5、6、7 行都执行过：行覆盖率 5/5 = 100%",
             ha="left", va="center", fontsize=7.6, color="#333333")
    ax1.text(0.2, 0.85, "但第 5 行只走了 done=1，if 的 false 分支没走：分支 9/10",
             ha="left", va="center", fontsize=7.6, color=ORANGE)

    names = ["行", "分支", "条件", "状态机", "翻转", "路径"]
    vals = [100, 90, 75, 80, 25, 63]
    targets = [95, 95, 90, 95, 80, 70]
    notes = ["达标", "缺 1 条分支", "缺 busy=1、done=0", "转移 4/5", "done 缺 1->0", "缺 3 条路径"]
    ys = list(range(len(names)))[::-1]
    for y, v, t, nt in zip(ys, vals, targets, notes):
        c = GREEN if v >= t else ORANGE
        ax2.barh(y, v, height=0.58, color=c, alpha=0.78, edgecolor=c)
        ax2.plot([t], [y], marker="|", color=SECONDARY, ms=16, mew=2.2)
        ax2.text(v - 2.5, y, "%d%%" % v, ha="right", va="center", fontsize=7.6, color="#FFFFFF")
        ax2.text(106, y, nt, ha="left", va="center", fontsize=6.8, color="#555555")
    ax2.set_yticks(ys, names)
    ax2.set_xlim(0, 160)
    ax2.set_xlabel("覆盖率（%）；红色竖线 = 正文典型目标", fontsize=8)
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("六种覆盖率：行 100%，分支只有 90%", fontsize=9.6)

    return save(fig, "4.21", "code-cov-six", output_dir)


def _cov_merge(output_dir: Path | None) -> Path:
    """2.3 覆盖率合并：三个测试各自 60%~70%，逐格取并集后 90%（bins 分布为教学示例）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=2.7)

    miss = {
        "test1": {(0, 0), (0, 1), (1, 2), (2, 0), (3, 3), (1, 4), (2, 3)},
        "test2": {(0, 0), (3, 0), (3, 1), (3, 3), (2, 1), (1, 2), (0, 3), (2, 4)},
        "test3": {(0, 0), (3, 3), (0, 2), (1, 1), (2, 2), (3, 4)},
    }
    merged_miss = miss["test1"] & miss["test2"] & miss["test3"]
    rows = ["bin 0-4", "bin 5-9", "bin 10-14", "bin 15-19"]
    cols = ["0", "1", "2", "3", "4"]
    panels = [
        ("test1", miss["test1"]),
        ("test2", miss["test2"]),
        ("test3", miss["test3"]),
        ("合并（并集）", merged_miss),
    ]
    for ax, (name, ms) in zip(axes, panels):
        grid = [[0] * 5 for _ in range(4)]
        texts = []
        colors = []
        hit = 0
        for r in range(4):
            row_t, row_c = [], []
            for c in range(5):
                if (r, c) in ms:
                    row_t.append("空洞")
                    row_c.append("#FDE6DC")
                else:
                    hit += 1
                    row_t.append("命中")
                    row_c.append("#CFEBD9")
            texts.append(row_t)
            colors += row_c
        heatmap(ax, grid, rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=7.5)
        ax.tick_params(labelsize=7.6)
        ax.set_title("%s：%d/20 = %.0f%%" % (name, hit, 100 * hit / 20), fontsize=9.2)
    axes[3].set_xlabel("并集：任一测试命中即算命中\n三个百分比取平均只有 65%", fontsize=7.8)

    fig.suptitle("覆盖率合并：三个测试的 bin 集合取并集", fontsize=10.5)
    return save(fig, "4.21", "cov-merge", output_dir)
