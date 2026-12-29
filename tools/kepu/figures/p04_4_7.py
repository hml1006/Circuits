"""4.7 RTL 综合与 FPGA：综合三子步与 FPGA 可编程结构。"""

from pathlib import Path

from common import OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.7"]

SYN_DOT = r"""
digraph syn {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  rtl  [label="RTL\n寄存器 + 组合逻辑", fillcolor="#FFF4E0", color="#E69F00"];
  opt  [label="逻辑优化\n布尔化简 / 资源共享"];
  map  [label="技术映射\n映射到标准单元"];
  tim  [label="时序驱动优化\n关键路径优先"];
  net  [label="门级网表\n.area / .sdc 报告", fillcolor="#E8F5EE", color="#009E73"];

  sdc  [label="SDC 约束\n时钟 / IO 延迟", fillcolor="#F3E8F2", color="#CC79A7"];
  lib  [label="Liberty 库\n延迟 / 面积 / 功耗", fillcolor="#F3E8F2", color="#CC79A7"];

  rtl -> opt -> map -> tim -> net;
  sdc -> tim [style=dashed, label="目标"];
  lib -> map [style=dashed, label="选材"];
  tim -> opt [style=dashed, color="#D55E00", label="负裕量回炉"];
}
"""


def _fpga_fabric(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.5, 8)
    ax.axis("off")
    ax.set_title("FPGA 可编程结构（示意）", fontsize=13, fontweight="bold", pad=10)

    n = 6
    size = 0.82
    gap = 0.16
    x0, y0 = 1.5, 1.2

    # 可编程互连网格
    for i in range(n + 1):
        x = x0 - gap / 2 + i * (size + gap)
        ax.plot([x, x], [y0 - gap / 2, y0 + n * (size + gap) - gap / 2],
                color="#C8C8C8", linewidth=0.8, zorder=1)
        y = y0 - gap / 2 + i * (size + gap)
        ax.plot([x0 - gap / 2, x0 + n * (size + gap) - gap / 2], [y, y],
                color="#C8C8C8", linewidth=0.8, zorder=1)

    bram_cols = {1, 4}
    dsp_cols = {2}
    for r in range(n):
        for c in range(n):
            x = x0 + c * (size + gap)
            y = y0 + (n - 1 - r) * (size + gap)
            if c in bram_cols and r in (1, 4):
                fc, ec, label = "#DDF0E8", "#009E73", "BRAM"
            elif c in dsp_cols and r in (2, 3):
                fc, ec, label = "#FBE3D6", "#D55E00", "DSP"
            else:
                fc, ec, label = "#DCEBF7", "#0072B2", "CLB"
            ax.add_patch(
                FancyBboxPatch((x, y), size, size, boxstyle="round,pad=0.01",
                               facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=2)
            )
            ax.text(x + size / 2, y + size / 2, label, ha="center", va="center",
                    fontsize=6.8, zorder=3)

    # IO 边框
    for c in range(n):
        x = x0 + c * (size + gap)
        for y in (y0 - size - gap, y0 + n * (size + gap)):
            ax.add_patch(Rectangle((x, y), size, size, facecolor="#F3E8F2",
                                   edgecolor="#CC79A7", linewidth=1.0))
            ax.text(x + size / 2, y + size / 2, "IOB", ha="center", va="center", fontsize=6.5)
    for r in range(n):
        y = y0 + r * (size + gap)
        for x in (x0 - size - gap, x0 + n * (size + gap)):
            ax.add_patch(Rectangle((x, y), size, size, facecolor="#F3E8F2",
                                   edgecolor="#CC79A7", linewidth=1.0))
            ax.text(x + size / 2, y + size / 2, "IOB", ha="center", va="center", fontsize=6.5)

    ax.text(5.0, -0.22, "灰色横竖线：可编程互连把 CLB、BRAM、DSP 与 IOB 按配置连起来",
            ha="center", va="center", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(8.7, 6.3, "图例", fontsize=9, fontweight="bold", color="#333333")
    for i, (label, fc, ec) in enumerate(
        [("CLB：LUT+触发器", "#DCEBF7", "#0072B2"),
         ("BRAM：块存储", "#DDF0E8", "#009E73"),
         ("DSP：乘法累加", "#FBE3D6", "#D55E00")]
    ):
        y = 5.8 - i * 0.45
        ax.add_patch(Rectangle((8.7, y), 0.22, 0.22, facecolor=fc, edgecolor=ec))
        ax.text(9.02, y + 0.11, label, fontsize=8.3, va="center")

    return save_svg(fig, "4.7", "fpga-fabric", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.7）：抽象层次、综合约束、Testbench、FPGA 与参数化
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save, timing


def _rect(p, w, h, **kw):
    import matplotlib.patches as mp

    return mp.Rectangle(p, w, h, **kw)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9, lw=1.3, color="#111111", rounding=0.08):
    import matplotlib.patches as mp

    ax.add_patch(
        mp.FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={rounding}",
            facecolor=fc, edgecolor=ec, lw=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.3)
    return (x + w / 2, y + h / 2)


def _arr(ax, p0, p1, text=None, color=ORANGE, lw=1.5, fs=8.5, rad=0.0, tpos=0.5, toff=(0, 0.12), ls="-", style="-|>"):
    import matplotlib.patches as mp

    conn = f"arc3,rad={rad}" if rad else "arc3"
    ax.add_patch(
        mp.FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=11, color=color, lw=lw,
            linestyle=ls, connectionstyle=conn, shrinkA=1, shrinkB=1,
        )
    )
    if text:
        mx = p0[0] + (p1[0] - p0[0]) * tpos + toff[0]
        my = p0[1] + (p1[1] - p0[1]) * tpos + toff[1]
        ax.text(mx, my, text, ha="center", va="bottom", fontsize=fs, color=color)


def _code_box(ax, x, y, w, h, lines, fs=8.0, fc="#F7F7F7", ec=GREY):
    _box(ax, x, y, w, h, "", fc=fc, ec=ec, lw=1.0, rounding=0.06)
    step = min(0.36, (h - 0.3) / max(len(lines), 1))
    for i, line in enumerate(lines):
        ax.text(
            x + 0.15, y + h - 0.24 - i * step, line, ha="left", va="center",
            fontsize=fs, color="#222222",
        )


def _blank(ax, xlim, ylim, title=None, fs=10.5):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _badge(ax, x, y, n, color=PRIMARY, fs=8.0):
    ax.text(
        x, y, str(n), ha="center", va="center", fontsize=fs, color="white",
        bbox=dict(boxstyle="circle,pad=0.28", fc=color, ec="none"),
    )


def _abstraction_levels(output_dir: Path | None) -> Path:
    """1.1 五层抽象金字塔：描述对象、时序粒度与代表工具。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    _blank(ax, (0, 14), (0, 5.6), "数字设计的五个抽象层次：越往下越接近硅片，时序信息越具体")
    layers = [
        ("算法 / 系统级", "功能算法，无硬件结构", "无时序", "C / Python / SystemC 建模", "#FFF4E0", ORANGE),
        ("寄存器传输级 RTL", "寄存器 + 组合逻辑", "时钟沿，周期级", "Verilator / Yosys", "#EAF2F8", PRIMARY),
        ("门级", "逻辑门互连网表", "门延迟（ns）", "静态时序分析 STA", "#E8F5EE", GREEN),
        ("电路级", "晶体管级电路", "晶体管 I-V 与寄生", "SPICE 电路仿真", "#F3E8F2", PURPLE),
        ("版图级", "物理掩模版图", "走线电阻 / 电容", "布局布线（Innovus / Vivado）", "#FBE3D6", SECONDARY),
    ]
    for i, (name, desc, tinfo, tool, fc, ec) in enumerate(layers):
        y_top = 5.0 - i * 0.9
        w = 2.4 + i * 0.9
        x0 = 3.7 - w / 2
        ax.add_patch(
            _rect(
                (x0, y_top - 0.78), w, 0.78, facecolor=fc, edgecolor=ec, lw=1.4
            )
        )
        ax.text(3.7, y_top - 0.39, name, ha="center", va="center", fontsize=8.8, color="#111111")
        ax.text(7.2, y_top - 0.22, "对象：" + desc, ha="left", va="center", fontsize=8.0, color="#222222")
        ax.text(7.2, y_top - 0.58, "时序：" + tinfo + "；工具：" + tool, ha="left", va="center", fontsize=8.0, color="#333333")
    _arr(ax, (0.32, 0.55), (0.32, 5.0), color=GREY, lw=1.2)
    ax.text(0.12, 2.75, "越往上越抽象", rotation=90, ha="center", va="center", fontsize=8.0, color=GREY)
    ax.text(7.2, 0.22, "越往下，延迟和寄生参数越具体：仿真更慢，也更接近真实芯片", ha="left", va="center",
            fontsize=8.0, color="#555555")
    return save(fig, "4.7", "abstraction-levels", output_dir)


def _rtl_design_flow(output_dir: Path | None) -> Path:
    """1.2 RTL 设计流程七步：带工具标注与回环（替代旧的无 caption 外部图）。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.4)
    _blank(ax, (0, 13.2), (0, 5.5), "RTL 设计流程：七步闭环，每一步都有对应的 EDA 工具")
    boxes = [
        (0.4, 3.35, "规格定义", "输出：规格文档 + 指标"),
        (3.7, 3.35, "架构设计", "输出：模块划分与接口框图"),
        (7.0, 3.35, "RTL 编码", "Verilog / SystemVerilog"),
        (10.3, 3.35, "功能仿真", "Icarus / Verilator / Vivado Sim"),
        (10.3, 1.15, "逻辑综合", "Yosys / Vivado / Quartus"),
        (7.0, 1.15, "形式验证", "等价性检查：Formality"),
        (3.7, 1.15, "物理设计", "布局布线：Innovus / Vivado"),
    ]
    for x, y, name, tool in boxes:
        _box(ax, x, y, 2.6, 1.0, name, fs=9.2, lw=1.4)
        ty = y - 0.26 if y > 3 else y + 1.26
        ax.text(x + 1.3, ty, tool, ha="center", va="center", fontsize=7.2, color="#444444")
    _arr(ax, (3.0, 3.85), (3.7, 3.85), color=PRIMARY, lw=1.6)
    _arr(ax, (6.3, 3.85), (7.0, 3.85), color=PRIMARY, lw=1.6)
    _arr(ax, (9.6, 3.85), (10.3, 3.85), color=PRIMARY, lw=1.6)
    _arr(ax, (11.6, 3.35), (11.6, 2.15), color=PRIMARY, lw=1.6)
    _arr(ax, (10.3, 1.65), (9.6, 1.65), color=PRIMARY, lw=1.6)
    _arr(ax, (7.0, 1.65), (6.3, 1.65), color=PRIMARY, lw=1.6)
    _arr(ax, (11.6, 4.35), (8.3, 4.35), color=SECONDARY, lw=1.4, ls="--", rad=0.4)
    ax.text(9.95, 5.0, "功能不对：回改 RTL", ha="center", va="bottom", fontsize=8.0, color=SECONDARY)
    _arr(ax, (5.0, 1.15), (11.6, 1.15), color=SECONDARY, lw=1.4, ls="--", rad=0.3)
    ax.text(8.3, 0.28, "时序不收敛：回炉优化", ha="center", va="center", fontsize=8.0, color=SECONDARY)
    return save(fig, "4.7", "rtl-design-flow", output_dir)


def _synthesis_constraints(output_dir: Path | None) -> Path:
    """1.4 五条 SDC 约束逐条映射到时序路径上。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=5.0)
    _blank(ax, (0, 16), (0, 8.6), "综合约束落在时序路径的哪里：6 个编号与下方命令一一对应")
    # 路径元件
    _box(ax, 0.75, 5.95, 0.9, 0.9, "FF", fs=8.5, fc="#FFF4E0", ec=ORANGE)
    _box(ax, 3.15, 6.15, 0.9, 0.5, "data_in", fs=7.8, fc="#F4F4F4", ec=GREY)
    _box(ax, 5.55, 5.95, 0.9, 0.9, "FF", fs=8.5)
    _box(ax, 7.35, 5.9, 1.9, 1.0, "组合逻辑\n(a&b)|(c&d)", fs=7.8)
    _box(ax, 10.15, 5.95, 0.9, 0.9, "FF", fs=8.5)
    _box(ax, 12.55, 6.15, 0.9, 0.5, "data_out", fs=7.8, fc="#F4F4F4", ec=GREY)
    _box(ax, 14.55, 5.95, 0.9, 0.9, "FF", fs=8.5, fc="#FFF4E0", ec=ORANGE)
    ax.text(1.2, 5.72, "外部寄存器", ha="center", va="center", fontsize=7.4, color="#555555")
    ax.text(6.0, 5.72, "内部寄存器 A", ha="center", va="center", fontsize=7.4, color="#555555")
    ax.text(10.6, 5.72, "内部寄存器 B", ha="center", va="center", fontsize=7.4, color="#555555")
    ax.text(15.0, 5.72, "外部寄存器", ha="center", va="center", fontsize=7.4, color="#555555")
    for x0, x1 in ((1.65, 3.15), (4.05, 5.55), (6.45, 7.35), (9.25, 10.15), (11.05, 12.55), (13.45, 14.55)):
        _arr(ax, (x0, 6.4), (x1, 6.4), color=PRIMARY, lw=1.6)
    # 1 / 2 时钟周期与不确定性
    _arr(ax, (6.2, 7.35), (10.4, 7.35), color=PRIMARY, lw=1.5, style="<|-|>")
    _badge(ax, 6.0, 7.35, 1, PRIMARY)
    _badge(ax, 10.6, 7.35, 2, PRIMARY)
    ax.text(8.3, 7.55, "1 个时钟周期 = 10 ns", ha="center", va="bottom", fontsize=8.2, color=PRIMARY)
    # 3 输入延迟
    _arr(ax, (1.2, 5.35), (3.6, 5.35), color=SECONDARY, lw=1.5, style="<|-|>")
    _badge(ax, 2.4, 5.35, 3, SECONDARY)
    ax.text(2.4, 5.02, "片外已占 2.0 ns", ha="center", va="center", fontsize=7.8, color=SECONDARY)
    # 4 输出延迟
    _arr(ax, (13.0, 5.35), (15.0, 5.35), color=SECONDARY, lw=1.5, style="<|-|>")
    _badge(ax, 14.0, 5.35, 4, SECONDARY)
    ax.text(14.0, 5.02, "片外预留 3.0 ns", ha="center", va="center", fontsize=7.8, color=SECONDARY)
    # 6 多周期
    _arr(ax, (6.0, 5.35), (10.6, 5.35), color=PURPLE, lw=1.5, style="<|-|>")
    _badge(ax, 8.3, 5.35, 6, PURPLE)
    ax.text(8.3, 5.02, "允许 2 个周期（20 ns）", ha="center", va="center", fontsize=7.8, color=PURPLE)
    # 5 伪路径
    _box(ax, 0.75, 4.05, 0.9, 0.5, "rst_n", fs=7.8, fc="#FFF4E0", ec=ORANGE)
    ax.plot([1.2, 5.55], [4.75, 4.75], color=ORANGE, ls="--", lw=1.3)
    _arr(ax, (5.55, 4.75), (5.55, 5.95), color=ORANGE, lw=1.3, ls="--")
    _badge(ax, 0.45, 4.3, 5, ORANGE)
    ax.text(1.85, 4.3, "复位路径：不做时序检查", ha="left", va="center", fontsize=7.8, color=ORANGE)
    ax.plot([0.2, 15.8], [3.85, 3.85], color=GREY, ls=":", lw=1.0)
    # 命令对照列表
    items = [
        (1, PRIMARY, "create_clock -name clk -period 10：规定时钟周期 10 ns（内部寄存器 A 到 B 的时限）"),
        (2, PRIMARY, "set_clock_uncertainty -setup 0.2：时钟沿抖动 / 偏差预留 0.2 ns，可用时间变 9.8 ns"),
        (3, SECONDARY, "set_input_delay -clock clk -max 2.0：片外寄存器到 data_in 端口已用掉 2 ns"),
        (4, SECONDARY, "set_output_delay -clock clk -max 3.0：data_out 到片外寄存器捕获沿预留 3 ns"),
        (5, ORANGE, "set_false_path -from rst_n：复位不是同步数据路径，不做时序检查"),
        (6, PURPLE, "set_multicycle_path -setup 2：A 到 B 这条路径放宽到 2 个周期（20 ns）"),
    ]
    for k, (n, c, text) in enumerate(items):
        y = 3.45 - k * 0.58
        _badge(ax, 0.38, y, n, c, fs=7.4)
        ax.text(0.72, y, text, ha="left", va="center", fontsize=8.1, color="#222222")
    return save(fig, "4.7", "synthesis-constraints", output_dir)


def _rtl_to_gate_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：RTL 表达式到通用网表再到技术映射（AOI22+INV / 3 NAND2）。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=4.0)
    _blank(ax, (0, 15.8), (0, 6.4), "走一遍 y = (a & b) | (c & d)：从 RTL 到门级网表，再到两种技术映射")
    ax.text(2.15, 5.95, "1 读入 RTL", ha="center", va="center", fontsize=9.2, color=PRIMARY, fontweight="bold")
    _code_box(
        ax, 0.15, 2.6, 4.0, 2.9,
        [
            "assign y = (a & b) | (c & d);",
            "",
            "// a,b 相与；c,d 相与",
            "// 两个结果再相或",
            "// 输入 a/b/c/d 已寄存",
        ],
        fs=7.6,
    )
    ax.text(0.2, 1.75, "目标周期 10 ns", ha="left", va="center", fontsize=7.8, color="#333333")
    ax.text(0.2, 1.25, "优化不能改变真值表（等价性检查确认）", ha="left", va="center", fontsize=7.6, color="#555555")
    ax.text(6.1, 5.95, "2 通用网表：2 个 AND2 + 1 个 OR2", ha="center", va="center", fontsize=9.2,
            color=PRIMARY, fontweight="bold")
    _box(ax, 5.0, 4.0, 1.0, 0.7, "AND2", fs=7.8)
    _box(ax, 5.0, 2.2, 1.0, 0.7, "AND2", fs=7.8)
    _box(ax, 6.5, 3.1, 1.0, 0.7, "OR2", fs=7.8)
    for txt, yy, y_to in (("a", 4.55, 4.5), ("b", 4.15, 4.2)):
        ax.text(4.45, yy, txt, ha="center", va="center", fontsize=8.2)
        _arr(ax, (4.62, yy), (5.0, y_to), color=PRIMARY, lw=1.2)
    for txt, yy, y_to in (("c", 2.75, 2.7), ("d", 2.35, 2.4)):
        ax.text(4.45, yy, txt, ha="center", va="center", fontsize=8.2)
        _arr(ax, (4.62, yy), (5.0, y_to), color=PRIMARY, lw=1.2)
    _arr(ax, (6.0, 4.35), (6.5, 3.55), color=PRIMARY, lw=1.2)
    _arr(ax, (6.0, 2.55), (6.5, 3.35), color=PRIMARY, lw=1.2)
    _arr(ax, (7.5, 3.45), (8.2, 3.45), color=PRIMARY, lw=1.4)
    ax.text(8.3, 3.45, "y", ha="left", va="center", fontsize=8.2)
    ax.text(6.1, 1.35, "3 个单元 / 延迟约 0.65 ns（示意）", ha="center", va="center", fontsize=8.0, color="#333333")
    ax.text(12.4, 5.95, "3 技术映射：两种候选", ha="center", va="center", fontsize=9.2,
            color=PRIMARY, fontweight="bold")
    # AOI22 + INV
    for txt, yy in (("a", 5.15), ("b", 4.85), ("c", 4.45), ("d", 4.15)):
        ax.text(8.9, yy, txt, ha="center", va="center", fontsize=8.0)
        _arr(ax, (9.05, yy), (9.5, 4.525 + (yy - 4.65) * 0.3), color=PRIMARY, lw=1.0)
    _box(ax, 9.5, 4.05, 1.35, 0.95, "AOI22", fs=8.2, fc="#E8F5EE", ec=GREEN)
    _arr(ax, (10.85, 4.525), (11.15, 4.525), color=PRIMARY, lw=1.2)
    _box(ax, 11.15, 4.25, 0.85, 0.55, "INV", fs=7.8, fc="#E8F5EE", ec=GREEN)
    _arr(ax, (12.0, 4.525), (12.5, 4.525), color=PRIMARY, lw=1.2)
    ax.text(12.6, 4.525, "y", ha="left", va="center", fontsize=8.0)
    ax.text(9.4, 3.7, "AOI22 + INV：2 个单元，延迟 0.42 ns（满足 10 ns 周期）", ha="left", va="center",
            fontsize=8.0, color=GREEN)
    # 3 NAND2
    _box(ax, 9.5, 2.4, 1.0, 0.6, "NAND2", fs=7.4)
    _box(ax, 9.5, 1.2, 1.0, 0.6, "NAND2", fs=7.4)
    _box(ax, 11.0, 1.8, 1.0, 0.6, "NAND2", fs=7.4)
    for txt, yy, y_to in (("a", 2.85, 2.8), ("b", 2.55, 2.6)):
        ax.text(8.9, yy, txt, ha="center", va="center", fontsize=7.8)
        _arr(ax, (9.02, yy), (9.5, y_to), color=PRIMARY, lw=1.0)
    for txt, yy, y_to in (("c", 1.65, 1.6), ("d", 1.35, 1.4)):
        ax.text(8.9, yy, txt, ha="center", va="center", fontsize=7.8)
        _arr(ax, (9.02, yy), (9.5, y_to), color=PRIMARY, lw=1.0)
    _arr(ax, (10.5, 2.7), (11.0, 2.2), color=PRIMARY, lw=1.0)
    _arr(ax, (10.5, 1.5), (11.0, 2.0), color=PRIMARY, lw=1.0)
    _arr(ax, (12.0, 2.1), (12.5, 2.1), color=PRIMARY, lw=1.2)
    ax.text(12.6, 2.1, "y", ha="left", va="center", fontsize=8.0)
    ax.text(9.4, 0.75, "3 个 NAND2：3 个单元，延迟约 0.50 ns（示意）", ha="left", va="center",
            fontsize=8.0, color=PRIMARY)
    return save(fig, "4.7", "rtl-to-gate-walkthrough", output_dir)


def _testbench_structure(output_dir: Path | None) -> Path:
    """2.1 Testbench 框图 + 时间轴（0 ns 复位、20 ns 释放、每 10 ns 换数据）。"""
    fig, (ax0, ax1) = panel_grid(2, ncols=1, width=9.4, height=2.8)
    _blank(ax0, (0, 14), (0, 5.2), "基本 Testbench：时钟 + 激励 + DUT + 检查")
    ax0.add_patch(
        _rect(
            (0.15, 0.35), 10.9, 4.5, facecolor="none", edgecolor=GREY, lw=1.0, ls="--"
        )
    )
    ax0.text(0.35, 4.62, "testbench 顶层（不综合成硬件，只在仿真器里跑）", ha="left", va="center",
             fontsize=7.8, color="#555555")
    _box(ax0, 0.45, 3.25, 3.1, 1.15, "时钟生成 initial\nclk = 0;\nforever #5 clk = ~clk", fs=7.6,
         fc="#FFF4E0", ec=ORANGE)
    _box(ax0, 0.45, 1.15, 3.1, 1.45, "激励 initial\n#20 rst_n = 1;\n#10 data_in = 8'hA5;\n#10 8'h5A; #10 8'hFF",
         fs=7.2, fc="#FFF4E0", ec=ORANGE)
    _box(ax0, 4.9, 1.8, 2.4, 1.9, "DUT：my_module\nclk / rst_n\ndata_in[7:0]\ndata_out[7:0]", fs=8.0)
    _box(ax0, 8.3, 1.95, 2.45, 1.6, "结果检查\n\\$display / \\$monitor\n对比期望值", fs=8.0,
         fc="#E8F5EE", ec=GREEN)
    _arr(ax0, (3.55, 3.8), (4.9, 3.3), text="clk", color=PRIMARY, lw=1.4, fs=7.4, toff=(-0.2, 0.06))
    _arr(ax0, (3.55, 1.95), (4.9, 2.45), text="rst_n/data_in", color=PRIMARY, lw=1.4, fs=6.8, toff=(0.0, -0.2))
    _arr(ax0, (7.3, 2.75), (8.3, 2.75), text="data_out", color=PRIMARY, lw=1.4, fs=7.0, toff=(0, 0.08))
    ax0.text(5.4, 0.72, "testbench 没有输入输出端口：时钟和激励全靠 initial 块自己产生",
             ha="center", va="center", fontsize=8.0, color="#555555")
    timing(
        ax1,
        [
            {"name": "clk", "kind": "clk", "t0": 0, "t1": 70, "period": 10},
            {"name": "rst_n", "kind": "levels", "levels": [(0, 20, 0), (20, 70, 1)]},
            {"name": "data_in", "kind": "levels",
             "levels": [(0, 30, "x"), (30, 40, 1), (40, 50, 1), (50, 70, 1)]},
        ],
        t_max=70,
        marks=[(20, "20 ns 释放"), (30, "30 ns A5"), (40, "40 ns 5A"), (50, "50 ns FF")],
        phases=[(0, 20, "复位保持"), (20, 30, "等待"), (30, 40, "送 8'hA5"), (40, 50, "送 8'h5A"),
                (50, 70, "8'hFF，之后 #100 结束")],
    )
    ax1.set_xlabel("仿真时间 (ns)")
    ax1.set_title("时间轴：0 ns 复位，20 ns 释放，之后每 10 ns 换一个数据", fontsize=10)
    return save(fig, "4.7", "testbench-structure", output_dir)


def _testbench_selfcheck(output_dir: Path | None) -> Path:
    """2.2 自检测 Testbench：4 组 {a,b} 逐拍 assert 比对。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=3.2)
    timing(
        ax,
        [
            {"name": "clk", "kind": "clk", "t0": 0, "t1": 40, "period": 10},
            {"name": "a", "kind": "bits", "dt": 10, "seq": "0011"},
            {"name": "b", "kind": "bits", "dt": 10, "seq": "0101"},
            {"name": "y（正确：a&b）", "kind": "bits", "dt": 10, "seq": "0001"},
            {"name": "y（写错：a|b）", "kind": "bits", "dt": 10, "seq": "0111"},
        ],
        t_max=40,
        marks=[(10, "assert"), (20, "assert"), (30, "assert")],
        phases=[(0, 10, "{a,b}=00"), (10, 20, "01"), (20, 30, "10"), (30, 40, "11")],
    )
    for t0, ok_text, err in (
        (5, "期望 0 得 0：通过", False),
        (15, "期望 0 得 0：通过", True),
        (25, "期望 0 得 0：通过", True),
        (35, "期望 1 得 1：通过", False),
    ):
        ax.text(t0, -3, ok_text, ha="center", va="center", fontsize=6.8, color=GREEN)
        if err:
            ax.text(t0, -4, "期望 0 得 1：\\$error", ha="center", va="center", fontsize=6.8, color=SECONDARY)
        else:
            ax.text(t0, -4, "期望 0 得 0：通过" if t0 == 5 else "期望 1 得 1：通过", ha="center", va="center",
                    fontsize=6.8, color=GREEN)
    ax.set_xlabel("仿真时间 (ns)")
    ax.set_title("自检测 Testbench：每 10 ns 送一组 {a,b}，立刻 assert 比对 y 与 a & b", fontsize=10)
    return save(fig, "4.7", "testbench-selfcheck", output_dir)


def _sim_system_tasks(output_dir: Path | None) -> Path:
    """2.3 仿真系统函数按仿真生命周期归类。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=3.8)
    _blank(ax, (0, 14), (0, 6.6), "仿真常用系统函数：按仿真开始、运行中、结束三个阶段归类")
    cards = [
        (0.3, 4.5, "仿真开始：打开波形记录", ORANGE, "#FFF4E0", [
            '\\$dumpfile("sim.vcd")：指定波形文件名',
            "\\$dumpvars(0, testbench)：登记要记录",
            "的全部信号",
            "",
            "结果：生成 VCD 波形文件，供",
            "GTKWave / Vivado 等工具查看",
        ]),
        (4.9, 4.4, "运行中：打印与读时间", PRIMARY, "#EAF2F8", [
            "\\$display(...)：在调用点打印一行",
            "",
            "\\$monitor(...)：被监测信号一变就打印",
            "",
            "\\$time：返回当前仿真时刻",
            "",
            "典型用法：assert 失败时打印 a / b / y",
        ]),
        (9.7, 4.0, "仿真结束：停机", GREEN, "#E8F5EE", [
            "\\$finish：立刻停止仿真",
            "",
            "走到这里后不再执行后面的语句",
        ]),
    ]
    for x, w, head, ec, fc, lines in cards:
        _box(ax, x, 1.35, w, 4.35, "", fc=fc, ec=ec, lw=1.2, rounding=0.06)
        ax.add_patch(
            _rect(
                (x, 5.15), w, 0.55, facecolor=ec, edgecolor=ec, lw=0
            )
        )
        ax.text(x + w / 2, 5.42, head, ha="center", va="center", fontsize=8.4, color="white")
        for i, line in enumerate(lines):
            ax.text(x + 0.18, 4.75 - i * 0.42, line, ha="left", va="center", fontsize=7.6, color="#222222")
    _arr(ax, (0.5, 0.75), (13.5, 0.75), color=GREY, lw=1.3)
    ax.text(7.0, 0.35, "仿真时间从 0 往后走，遇到 \\$finish 结束；这些系统任务不可综合，不会变成电路",
            ha="center", va="center", fontsize=7.8, color="#555555")
    return save(fig, "4.7", "sim-system-tasks", output_dir)


def _toolchain_compare(output_dir: Path | None) -> Path:
    """3.1 开源与两套商业工具链逐环节对照。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.2)
    _blank(ax, (0, 14), (0, 7.4), "三类工具链逐环节对照：开源、Xilinx/AMD、Intel/Altera")
    cols = [
        (0.15, 1.8, "环节", "#EAF2F8", PRIMARY),
        (2.05, 3.9, "开源方案", "#E8F5EE", GREEN),
        (6.05, 3.8, "商业：Xilinx / AMD", "#EAF2F8", PRIMARY),
        (9.95, 3.9, "商业：Intel / Altera", "#FFF4E0", ORANGE),
    ]
    for x, w, head, fc, ec in cols:
        _box(ax, x, 6.55, w, 0.55, head, fc=fc, ec=ec, fs=8.6, lw=1.2)
    rows = [
        ("仿真", ["Icarus Verilog / Verilator", "Vivado Simulator", "ModelSim / Questa"]),
        ("综合", ["Yosys", "Vivado Synthesis", "Quartus Synthesis"]),
        ("布局布线", ["nextpnr", "Vivado Implementation", "Quartus Fitter"]),
        ("时序分析", ["nextpnr 报告", "Vivado Timing", "Quartus TimeQuest"]),
        ("烧写", ["openFPGALoader", "Vivado Hardware Manager", "Quartus Programmer"]),
    ]
    for r, (stage, cells) in enumerate(rows):
        y = 5.65 - r * 1.05
        _box(ax, 0.15, y, 1.8, 0.85, stage, fc="#F7F7F7", ec=GREY, fs=8.6, lw=1.0)
        for c, val in enumerate(cells):
            x, w, _, fc, ec = cols[c + 1]
            _box(ax, x, y, w, 0.85, val, fc=fc, ec=ec, fs=8.0, lw=1.0)
    ax.text(0.2, 0.72, "开源链在 iCE40 / ECP5 / Gowin 上全流程可用：", ha="left", va="center",
            fontsize=8.2, color="#333333")
    ax.text(0.2, 0.32, r"yosys（综合）$\to$ nextpnr（布局布线）$\to$ icepack（打包）$\to$ openFPGALoader（烧写）",
            ha="left", va="center", fontsize=8.2, color=GREEN)
    return save(fig, "4.7", "toolchain-compare", output_dir)


def _fpga_design_flow(output_dir: Path | None) -> Path:
    """3.2 FPGA 设计流程六步：回环 + 开源/商业工具映射（替代正文 ASCII 块）。"""
    fig, (ax,) = panel_grid(1, width=10.0, height=4.2)
    _blank(ax, (0, 15.2), (0, 6.6), "FPGA 设计流程六步：开源链与商业链在每一步的对应工具")
    boxes = [
        (0.6, 4.55, "1 RTL 编码", ["写 Verilog / SystemVerilog", "商业：Vivado / Quartus 编辑器"]),
        (4.2, 4.55, "2 仿真验证", ["开源：Icarus / Verilator", "商业：Vivado Sim / ModelSim"]),
        (7.8, 4.55, "3 综合 + 布局布线", ["开源：Yosys + nextpnr", "商业：Vivado / Quartus"]),
        (11.4, 4.55, "4 时序收敛（看 WNS）", ["开源：nextpnr 报告", "商业：Vivado Timing / TimeQuest"]),
        (11.4, 1.85, "5 烧写上板", ["开源：openFPGALoader", "商业：Hardware Manager / Programmer"]),
        (7.8, 1.85, "6 板级调试", ["开源 / 商业：LED / UART", "ILA / VIO 抓内部信号"]),
    ]
    for x, y, name, tools in boxes:
        _box(ax, x, y, 2.9, 1.0, name, fs=8.8, lw=1.4)
        ax.text(x + 1.45, y - 0.24, tools[0], ha="center", va="center", fontsize=7.2, color="#333333")
        ax.text(x + 1.45, y - 0.46, tools[1], ha="center", va="center", fontsize=7.2, color="#555555")
    _arr(ax, (3.5, 5.05), (4.2, 5.05), color=PRIMARY, lw=1.6)
    _arr(ax, (7.1, 5.05), (7.8, 5.05), color=PRIMARY, lw=1.6)
    _arr(ax, (10.7, 5.05), (11.4, 5.05), color=PRIMARY, lw=1.6)
    _arr(ax, (12.85, 4.55), (12.85, 2.85), color=PRIMARY, lw=1.6)
    _arr(ax, (11.4, 2.35), (10.7, 2.35), color=PRIMARY, lw=1.6)
    ax.plot([8.0, 8.0, 0.25, 0.25], [1.85, 0.75, 0.75, 5.05], color=SECONDARY, lw=1.4, ls="--")
    _arr(ax, (0.25, 5.05), (0.6, 5.05), color=SECONDARY, lw=1.4, ls="--")
    ax.text(5.4, 0.42, "发现问题回环：回 RTL 编码 / 重跑仿真", ha="center", va="center",
            fontsize=8.0, color=SECONDARY)
    ax.text(13.05, 3.55, "WNS < 0：回 3 或 1", ha="left", va="center", fontsize=7.2, color=ORANGE)
    return save(fig, "4.7", "fpga-design-flow", output_dir)


def _fpga_constraints(output_dir: Path | None) -> Path:
    """3.3 XDC / PCF 三类约束：时钟、引脚、跨时钟域。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    _blank(ax, (0, 14.6), (0, 6.4), "约束文件把代码端口接到板子：时钟、引脚、跨时钟域三类约束")
    _box(ax, 4.9, 1.5, 5.0, 4.1, "", fc="#F4F8FC", ec=PRIMARY, lw=1.4, rounding=0.06)
    ax.text(7.4, 5.32, "FPGA 芯片", ha="center", va="center", fontsize=9.2, color=PRIMARY, fontweight="bold")
    ax.text(7.4, 1.75, "约束文件：XDC（Vivado）/ PCF（开源）", ha="center", va="center", fontsize=7.6, color="#555555")
    # 1 时钟约束
    _box(ax, 0.7, 4.15, 2.9, 0.9, "晶振 100 MHz", fs=8.6, fc="#FFF4E0", ec=ORANGE)
    _arr(ax, (3.6, 4.6), (4.75, 4.6), color=ORANGE, lw=1.6)
    ax.add_patch(
        _rect(
            (4.75, 4.45), 0.3, 0.3, facecolor=PRIMARY, edgecolor=PRIMARY
        )
    )
    ax.text(4.6, 4.6, "clk", ha="right", va="center", fontsize=7.6, color="#333333")
    ax.text(0.4, 6.15, "1 时钟约束", ha="left", va="center", fontsize=8.4, color=PRIMARY, fontweight="bold")
    ax.text(0.4, 5.82, "create_clock -period 10.000 -name sys_clk", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    ax.text(0.4, 5.52, "[get_ports clk]", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    _arr(ax, (2.9, 5.38), (4.6, 4.82), color=PRIMARY, lw=1.0, ls="--")
    # 2 引脚约束
    ax.text(0.3, 1.35, "2 引脚约束", ha="left", va="center", fontsize=8.4, color=ORANGE, fontweight="bold")
    ax.text(0.3, 1.02, "set_property -dict {PACKAGE_PIN A1", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    ax.text(0.3, 0.72, "IOSTANDARD LVCMOS33} [get_ports led]", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    _box(ax, 5.6, 0.2, 2.0, 0.65, "LED（管脚 A1）", fs=8.0, fc="#FFF4E0", ec=ORANGE)
    ax.add_patch(
        _rect(
            (6.45, 1.35), 0.3, 0.3, facecolor=ORANGE, edgecolor=ORANGE
        )
    )
    _arr(ax, (6.6, 1.35), (6.6, 0.85), color=ORANGE, lw=1.4)
    _arr(ax, (4.35, 0.72), (5.6, 0.52), color=ORANGE, lw=1.0, ls="--")
    # 3 跨时钟域约束
    ax.add_patch(
        _rect(
            (5.25, 2.3), 1.75, 2.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0, ls="--"
        )
    )
    ax.add_patch(
        _rect(
            (7.35, 2.3), 1.75, 2.0, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0, ls="--"
        )
    )
    ax.text(6.125, 3.3, "clk_sys\n域", ha="center", va="center", fontsize=8.0)
    ax.text(8.225, 3.3, "clk_uart\n域", ha="center", va="center", fontsize=8.0)
    ax.plot([7.175, 7.175], [2.15, 4.45], color=SECONDARY, ls="--", lw=1.6)
    ax.text(10.2, 4.05, "3 跨时钟域约束", ha="left", va="center", fontsize=8.4, color=PURPLE, fontweight="bold")
    ax.text(10.2, 3.68, "set_clock_groups -asynchronous", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    ax.text(10.2, 3.38, "-group {clk_sys} -group {clk_uart}", ha="left", va="center",
            fontsize=7.4, color="#222222", family="DejaVu Sans Mono")
    ax.text(10.2, 2.95, "含义：两个时钟域互不检查时序", ha="left", va="center", fontsize=7.8, color=PURPLE)
    _arr(ax, (10.1, 3.5), (7.25, 3.3), color=PURPLE, lw=1.1, ls="--")
    return save(fig, "4.7", "fpga-constraints", output_dir)


def _timing_wns(output_dir: Path | None) -> Path:
    """3.4 建立时间路径：到达 vs 要求，WNS 为负与插流水线后转正。"""
    fig, (ax0, ax1) = panel_grid(2, ncols=1, width=9.4, height=2.7)

    def draw(ax, logic_ns, title):
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 3.3)
        ax.grid(True, axis="x", ls=":")
        ax.set_xticks(range(0, 13, 2))
        ax.set_yticks([])
        for s in ("top", "left", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlabel("时间 (ns)")
        ax.set_title(title, fontsize=9.6)
        arrival = 0.8 + logic_ns
        # 发射沿 / 捕获沿
        ax.plot([0, 0], [0.6, 2.45], color=PRIMARY, lw=1.4)
        ax.text(0.1, 2.52, "发射沿", ha="left", va="bottom", fontsize=7.8, color=PRIMARY)
        ax.plot([10, 10], [0.6, 2.45], color=PRIMARY, lw=1.4)
        ax.text(10.1, 2.52, "捕获沿", ha="left", va="bottom", fontsize=7.8, color=PRIMARY)
        # 要求到达
        ax.plot([9.5, 9.5], [0.6, 2.45], color=SECONDARY, ls="--", lw=1.2)
        ax.text(9.4, 2.52, "要求到达 9.5 ns", ha="right", va="bottom", fontsize=7.8, color=SECONDARY)
        # T_cq 与 T_logic
        ax.add_patch(
            _rect(
                (0, 1.15), 0.8, 0.4, facecolor=ORANGE, edgecolor="none"
            )
        )
        ax.text(0.4, 1.72, "T_cq 0.8", ha="center", va="center", fontsize=7.2, color=ORANGE)
        ax.add_patch(
            _rect(
                (0.8, 1.15), logic_ns, 0.4, facecolor=PRIMARY, edgecolor="none", alpha=0.7
            )
        )
        ax.text(0.8 + logic_ns / 2, 1.35, "T_logic %.1f ns" % logic_ns, ha="center", va="center",
                fontsize=7.8, color="white")
        # T_setup
        ax.add_patch(
            _rect(
                (9.5, 1.15), 0.5, 0.4, facecolor=GREY, edgecolor="none", alpha=0.7
            )
        )
        ax.text(9.75, 0.82, "T_setup 0.5", ha="center", va="center", fontsize=6.8, color="#555555")
        # 到达线与裕量
        ax.plot([arrival, arrival], [0.8, 1.9], color=SECONDARY if arrival > 9.5 else GREEN, lw=1.2)
        ax.text(arrival, 0.62, "到达 %.1f ns" % arrival, ha="center", va="center", fontsize=7.2,
                color=SECONDARY if arrival > 9.5 else GREEN)
        if arrival > 9.5:
            ax.add_patch(
                _rect(
                    (9.5, 1.15), arrival - 9.5, 0.4, facecolor=SECONDARY, edgecolor=SECONDARY,
                    alpha=0.25, hatch="//", lw=1.0
                )
            )
            ax.text(7.2, 0.3, "Slack = 9.5 - %.1f = %.1f ns（WNS < 0，违例）" % (arrival, 9.5 - arrival),
                    ha="center", va="center", fontsize=8.0, color=SECONDARY)
            _arr(ax, (8.6, 0.42), (9.8, 1.1), color=SECONDARY, lw=1.0)
        else:
            ax.add_patch(
                _rect(
                    (arrival, 1.15), 9.5 - arrival, 0.4, facecolor=GREEN, edgecolor=GREEN,
                    alpha=0.25, hatch="//", lw=1.0
                )
            )
            ax.text(7.2, 0.3, "Slack = 9.5 - %.1f = +%.1f ns（WNS > 0，收敛）" % (arrival, 9.5 - arrival),
                    ha="center", va="center", fontsize=8.0, color=GREEN)
            _arr(ax, (7.6, 0.42), (7.4, 1.1), color=GREEN, lw=1.0)

    draw(ax0, 10.4, "修复前：组合逻辑太长，数据 11.2 ns 才到，比要求晚 1.7 ns")
    draw(ax1, 4.2, "修复后：插流水线把 T_logic 从 10.4 ns 降到 4.2 ns，WNS 转正")
    return save(fig, "4.7", "timing-wns", output_dir)


def _board_debug(output_dir: Path | None) -> Path:
    """3.5 板级调试四件套：ILA / VIO / LED / UART。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=3.8)
    _blank(ax, (0, 14), (0, 6.2), "板级调试四件套：看内部波形、改内部寄存器、看灯、打串口")
    _box(ax, 4.7, 1.3, 4.6, 4.2, "", fc="#F4F8FC", ec=PRIMARY, lw=1.4, rounding=0.06)
    ax.text(7.0, 5.18, "FPGA", ha="center", va="center", fontsize=9.2, color=PRIMARY, fontweight="bold")
    _box(ax, 5.0, 3.4, 1.7, 1.3, "待测逻辑", fs=8.6)
    _box(ax, 7.1, 3.4, 1.9, 1.3, "ILA 采样核", fs=8.4, fc="#E8F5EE", ec=GREEN)
    _box(ax, 7.1, 1.75, 1.9, 1.1, "VIO 虚拟 IO", fs=8.4, fc="#F3E8F2", ec=PURPLE)
    _arr(ax, (6.7, 4.05), (7.1, 4.05), color=PRIMARY, lw=1.3)
    ax.text(6.9, 4.85, "抓信号", ha="center", va="center", fontsize=6.8, color="#555555")
    _arr(ax, (7.1, 2.3), (5.85, 3.4), color=PURPLE, lw=1.3)
    ax.text(5.75, 2.15, "改写寄存器初值", ha="left", va="center", fontsize=7.0, color=PURPLE)
    _box(ax, 10.5, 3.4, 3.2, 1.3, "PC：Vivado 波形窗口\n（看内部信号波形）", fs=7.8)
    _arr(ax, (9.0, 4.05), (10.5, 4.05), color=PRIMARY, lw=1.3)
    ax.text(9.75, 4.25, "JTAG", ha="center", va="bottom", fontsize=7.4, color=PRIMARY)
    _box(ax, 10.5, 1.75, 3.2, 1.1, "PC：串口终端\n（打印调试信息）", fs=7.8, fc="#FFF4E0", ec=ORANGE)
    _arr(ax, (9.3, 2.3), (10.5, 2.3), color=ORANGE, lw=1.3)
    ax.text(9.9, 2.5, "UART", ha="center", va="bottom", fontsize=7.4, color=ORANGE)
    _box(ax, 0.5, 3.4, 3.1, 1.3, "LED / 七段数码管\n（最低成本状态指示）", fs=7.8, fc="#FFF4E0", ec=ORANGE)
    _arr(ax, (4.7, 4.05), (3.6, 4.05), color=ORANGE, lw=1.3)
    ax.text(4.15, 4.25, "状态输出", ha="center", va="bottom", fontsize=7.4, color=ORANGE)
    _box(ax, 0.5, 1.75, 3.1, 1.1, "按键 / 拨码\n（外部激励）", fs=7.8, fc="#F7F7F7", ec=GREY)
    _arr(ax, (3.6, 2.3), (4.7, 2.3), color=GREY, lw=1.3)
    ax.text(4.15, 2.5, "输入激励", ha="center", va="bottom", fontsize=7.4, color="#555555")
    ax.text(7.0, 0.6, "ILA = 硬件版 \\$dumpvars；VIO = 运行时改内部寄存器；LED = 最便宜的状态灯；UART = 文本打印",
            ha="center", va="center", fontsize=8.0, color="#555555")
    return save(fig, "4.7", "board-debug", output_dir)


def _generate_loop(output_dir: Path | None) -> Path:
    """4.3 generate for 展开成 8 个 DFF 实例。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=3.4)
    _blank(ax, (0, 15.8), (0, 5.2), "generate for：写一份模板，综合前展开成 8 个并排的 DFF 实例")
    _code_box(
        ax, 0.2, 0.5, 5.6, 4.0,
        [
            "generate",
            "  for (genvar i = 0; i < 8; i++) begin",
            "    DFF dff_inst (",
            "      .clk(clk),",
            "      .d(data_in[i]),",
            "      .q(data_out[i])",
            "    );",
            "  end",
            "endgenerate",
        ],
        fs=7.4,
    )
    _arr(ax, (5.95, 2.65), (6.65, 2.65), color=PRIMARY, lw=2.2)
    ax.text(6.3, 3.02, "data_in[7:0]", ha="center", va="center", fontsize=7.2, color=PRIMARY)
    for i in range(8):
        x = 6.75 + i * 0.89
        _box(ax, x, 2.15, 0.75, 1.0, "DFF", fs=6.8, fc="#EAF2F8", ec=PRIMARY, lw=1.1)
        ax.text(x + 0.375, 1.85, "i=%d" % i, ha="center", va="center", fontsize=7.0, color="#333333")
        ax.plot([x + 0.375, x + 0.375], [3.15, 3.75], color=PRIMARY, lw=1.0)
    ax.plot([6.75, 13.75], [3.75, 3.75], color=PRIMARY, lw=1.4)
    ax.text(13.85, 3.75, "clk", ha="left", va="center", fontsize=7.6, color=PRIMARY)
    _arr(ax, (13.85, 2.65), (14.65, 2.65), color=PRIMARY, lw=2.2)
    ax.text(14.25, 3.02, "data_out[7:0]", ha="center", va="center", fontsize=7.2, color=PRIMARY)
    ax.text(9.6, 1.15, "genvar i 从 0 走到 7：每一轮复制一份 DFF，把下标 i 替换成 0..7",
            ha="center", va="center", fontsize=8.0, color="#333333")
    ax.text(9.6, 0.62, "每个实例：.clk(clk) / .d(data_in[i]) / .q(data_out[i])",
            ha="center", va="center", fontsize=7.6, color="#555555")
    return save(fig, "4.7", "generate-loop", output_dir)


def _mux2_param(output_dir: Path | None) -> Path:
    """5.1 参数化 2:1 多路选择器：WIDTH=8 默认与 #(12) 覆盖。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=9.4, height=3.8)
    _blank(ax, (0, 14), (0, 5.4), "参数化 mux2：同一份代码，用 #(WIDTH) 决定数据总线多少位")

    def draw_mux(x, y, bits, note):
        pts = [(x, y + 1.2), (x, y - 1.2), (x + 2.0, y - 0.55), (x + 2.0, y + 0.55)]
        ax.add_patch(mp.Polygon(pts, closed=True, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.5))
        ax.text(x + 0.95, y, note, ha="center", va="center", fontsize=8.0)
        for name, yy in (("d0[%s]" % bits, y + 0.75), ("d1[%s]" % bits, y - 0.75)):
            ax.text(x - 0.25, yy, name, ha="right", va="center", fontsize=7.8, color=PRIMARY)
            _arr(ax, (x - 0.18, yy), (x, yy), color=PRIMARY, lw=2.2)
        ax.text(x + 1.0, y - 1.72, "s", ha="center", va="center", fontsize=8.0, color=ORANGE)
        _arr(ax, (x + 1.0, y - 1.5), (x + 1.0, y - 0.9), color=ORANGE, lw=1.4)
        _arr(ax, (x + 2.0, y), (x + 2.8, y), color=PRIMARY, lw=2.2)
        ax.text(x + 2.9, y, "y[%s]" % bits, ha="left", va="center", fontsize=7.8, color=PRIMARY)

    ax.text(3.0, 4.75, "默认：WIDTH = 8", ha="center", va="center", fontsize=8.8, color=PRIMARY, fontweight="bold")
    draw_mux(2.1, 2.75, "7:0", "mux2\nWIDTH=8")
    ax.text(10.1, 4.75, "实例化覆盖：mux2 #(12) lowmux", ha="center", va="center", fontsize=8.8,
            color=GREEN, fontweight="bold")
    draw_mux(8.5, 2.75, "11:0", "mux2\nWIDTH=12")
    ax.text(7.0, 0.95, "assign y = s ? d1 : d0：s = 0 选 d0，s = 1 选 d1", ha="center", va="center",
            fontsize=8.0, color="#333333")
    ax.text(7.0, 0.45, "WIDTH 只改总线位宽：8 位就是 8 组 2 选 1 开关并排，电路结构不变",
            ha="center", va="center", fontsize=8.0, color="#555555")
    return save(fig, "4.7", "mux2-param", output_dir)


def _mux4_hierarchy(output_dir: Path | None) -> Path:
    """5.2 mux4 由三个 mux2 搭成两级树，WIDTH 参数逐层传递。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    _blank(ax, (0, 14.2), (0, 6.4), "参数化层次：mux4 用三个 mux2 搭成两级树，WIDTH 逐层传递")
    ax.add_patch(
        _rect(
            (3.9, 0.5), 8.8, 5.6, facecolor="none", edgecolor=GREY, lw=1.1, ls="--"
        )
    )
    ax.text(8.3, 5.85, "mux4 #(WIDTH)（顶层，默认 WIDTH = 8）", ha="center", va="center",
            fontsize=8.4, color=PRIMARY)
    _box(ax, 4.5, 4.1, 2.7, 1.1, "mux2 #(WIDTH)\nlowmux", fs=8.0)
    _box(ax, 4.5, 1.5, 2.7, 1.1, "mux2 #(WIDTH)\nhighmux", fs=8.0)
    _box(ax, 9.0, 2.75, 2.7, 1.1, "mux2 #(WIDTH)\nfinalmux", fs=8.0)
    for name, yy, y_to in (("d0", 4.95, 4.85), ("d1", 4.45, 4.45)):
        ax.text(0.4, yy, name, ha="left", va="center", fontsize=8.0, color=PRIMARY)
        _arr(ax, (0.95, yy), (4.5, y_to), color=PRIMARY, lw=2.0)
    for name, yy, y_to in (("d2", 2.35, 2.35), ("d3", 1.85, 1.85)):
        ax.text(0.4, yy, name, ha="left", va="center", fontsize=8.0, color=PRIMARY)
        _arr(ax, (0.95, yy), (4.5, y_to), color=PRIMARY, lw=2.0)
    ax.plot([5.4, 6.3], [3.35, 3.35], color=ORANGE, lw=1.3)
    ax.text(5.3, 3.35, "s[0]", ha="right", va="center", fontsize=7.8, color=ORANGE)
    _arr(ax, (5.85, 3.35), (5.85, 4.1), color=ORANGE, lw=1.3)
    _arr(ax, (5.85, 3.35), (5.85, 2.6), color=ORANGE, lw=1.3)
    _arr(ax, (7.2, 4.65), (9.0, 3.6), color=PRIMARY, lw=2.0)
    ax.text(8.05, 4.42, "low", ha="center", va="center", fontsize=7.4, color=PRIMARY)
    _arr(ax, (7.2, 2.05), (9.0, 3.0), color=PRIMARY, lw=2.0)
    ax.text(8.05, 2.22, "high", ha="center", va="center", fontsize=7.4, color=PRIMARY)
    ax.text(10.45, 1.25, "s[1]", ha="left", va="center", fontsize=7.8, color=ORANGE)
    _arr(ax, (10.35, 1.35), (10.35, 2.75), color=ORANGE, lw=1.3)
    _arr(ax, (11.7, 3.3), (13.0, 3.3), color=PRIMARY, lw=2.0)
    ax.text(13.1, 3.3, "y[WIDTH-1:0]", ha="left", va="center", fontsize=7.4, color=PRIMARY)
    ax.text(8.3, 0.15, "WIDTH 从顶层一路传给三个子实例：每个实例都写 #(WIDTH)，改一处全树生效",
            ha="center", va="center", fontsize=7.8, color=ORANGE)
    return save(fig, "4.7", "mux4-hierarchy", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(SYN_DOT, "4.7", "synthesis-flow", output_dir),
        _fpga_fabric(output_dir),
        _abstraction_levels(output_dir),
        _rtl_design_flow(output_dir),
        _synthesis_constraints(output_dir),
        _rtl_to_gate_walkthrough(output_dir),
        _testbench_structure(output_dir),
        _testbench_selfcheck(output_dir),
        _sim_system_tasks(output_dir),
        _toolchain_compare(output_dir),
        _fpga_design_flow(output_dir),
        _fpga_constraints(output_dir),
        _timing_wns(output_dir),
        _board_debug(output_dir),
        _generate_loop(output_dir),
        _mux2_param(output_dir),
        _mux4_hierarchy(output_dir),
    ]
