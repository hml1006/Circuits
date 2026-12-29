"""4.5 RTL 基础：同一份 RTL 代码在仿真与综合中的两条去向。"""

from pathlib import Path

from common import PRIMARY, SECONDARY, save_dot
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save, timing

CHAPTERS = ["4.5"]

ROUTES_DOT = r"""
digraph routes {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  code [label="RTL 源码\nmodule / assign / always", fillcolor="#FFF4E0", color="#E69F00"];
  tb   [label="Testbench\n时钟 · 激励 · 检查", fillcolor="#FFF4E0", color="#E69F00"];

  sim  [label="仿真器\n事件驱动求值"];
  wave [label="波形 / 断言\n覆盖率报告", fillcolor="#E8F5EE", color="#009E73"];
  syn  [label="综合器\n布尔优化 + 技术映射"];
  net  [label="门级网表\n触发器 + 标准单元", fillcolor="#E8F5EE", color="#009E73"];

  code -> sim [label="层次展开"];
  tb   -> sim [style=dashed, label="灌激励"];
  sim  -> wave [label="逐拍记录"];

  code -> syn [label="可综合子集"];
  syn  -> net [label="受时钟约束"];
}
"""


# ---------------------------------------------------------------------------
# 通用绘图辅助
# ---------------------------------------------------------------------------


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
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color)
    return (x + w / 2, y + h / 2)


def _arr(ax, p0, p1, text=None, color=ORANGE, lw=1.5, fs=8.5, rad=0.0, tpos=0.5, toff=(0, 0.12), ls="-"):
    import matplotlib.patches as mp

    style = f"arc3,rad={rad}" if rad else "arc3"
    ax.add_patch(
        mp.FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw,
            linestyle=ls, connectionstyle=style, shrinkA=1, shrinkB=1,
        )
    )
    if text:
        mx = p0[0] + (p1[0] - p0[0]) * tpos + toff[0]
        my = p0[1] + (p1[1] - p0[1]) * tpos + toff[1]
        ax.text(mx, my, text, ha="center", va="bottom", fontsize=fs, color=color)


def _code_box(ax, x, y, w, h, lines, fs=8.2, fc="#F7F7F7", ec=GREY):
    _box(ax, x, y, w, h, "", fc=fc, ec=ec, lw=1.0, rounding=0.06)
    for i, line in enumerate(lines):
        ax.text(x + 0.16, y + h - 0.26 - i * 0.38, line, ha="left", va="center", fontsize=fs, color="#222222")


def _blank(ax, xlim, ylim, title=None, fs=10):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _wave(ax, y, levels, color=PRIMARY, h=0.28, lw=1.6):
    xs, ys, cur = [], [], None
    for t0, t1, lv in levels:
        yy = y + h if lv in (1, "1", True) else y - h
        if cur is None:
            xs += [t0, t1]
            ys += [yy, yy]
        elif yy == cur:
            xs[-1] = t1
        else:
            xs += [t0, t0, t1]
            ys += [cur, yy, yy]
        cur = yy
    if xs:
        ax.plot(xs, ys, color=color, lw=lw)


def _step(ax, y, segs, vmin, vmax, color=PRIMARY, h=0.32, lw=1.6):
    xs, ys, cur = [], [], None
    for t0, t1, v in segs:
        yy = y - h + 2 * h * (v - vmin) / (vmax - vmin)
        if cur is None:
            xs += [t0, t1]
            ys += [yy, yy]
        elif yy == cur:
            xs[-1] = t1
        else:
            xs += [t0, t0, t1]
            ys += [cur, yy, yy]
        cur = yy
    if xs:
        ax.plot(xs, ys, color=color, lw=lw)


# ---------------------------------------------------------------------------
# 2.1 模块与端口
# ---------------------------------------------------------------------------


def _module_anatomy(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.6)
    _blank(ax, (0, 13), (0, 8), "模块就是一个带端口名的黑盒：端口是它和外部的唯一接口")
    _code_box(
        ax, 0.2, 1.4, 5.4, 4.4,
        [
            "module module_name (",
            "  input  wire       clk,",
            "  input  wire       rst_n,",
            "  input  wire [7:0] data_in,",
            "  output reg  [7:0] data_out",
            ");",
            "  // 模块内部逻辑",
            "endmodule",
        ],
        fs=8.4,
    )
    _box(ax, 7.0, 1.4, 4.2, 4.4, "", fc="#F7FBFF", ec=PRIMARY, lw=1.5, rounding=0.14)
    ax.text(9.1, 5.45, "module_name", ha="center", fontsize=10, color=PRIMARY)
    ports_in = [("clk", 4.4), ("rst_n", 3.5), ("data_in[7:0]", 2.4)]
    for name, yy in ports_in:
        ax.text(7.25, yy, name, ha="left", va="center", fontsize=8.5, color="#222222")
        _arr(ax, (6.0, yy), (7.0, yy), color=PRIMARY, lw=1.4)
    ax.text(10.95, 2.4, "data_out[7:0]", ha="right", va="center", fontsize=8.5, color="#222222")
    _arr(ax, (11.2, 2.4), (12.2, 2.4), color=GREEN, lw=1.4)
    ax.text(9.1, 1.85, "内部逻辑（组合 / 时序）", ha="center", fontsize=8, color="#555555")
    ax.text(3.0, 0.55, "端口列表里的每个名字 = 盒子上的一个接线柱", ha="center", fontsize=8.5, color="#333333")
    ax.text(9.2, 0.55, "input 箭头进、output 箭头出", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.5", "rtl-module-anatomy", output_dir)


# ---------------------------------------------------------------------------
# 2.2 端口类型与方向
# ---------------------------------------------------------------------------


def _port_directions(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=2.9)
    _blank(ax, (0, 12), (0, 6.2), "三种端口方向：信号只能按箭头方向走")
    cases = [
        (0.4, "input", "只进不出\n外部驱动，内部只能读", PRIMARY, "#EAF2F8", False),
        (4.4, "output", "只出不进\n内部驱动外部", GREEN, "#E8F5EE", False),
        (8.4, "inout", "双向（三态）\n可分时收和发", ORANGE, "#FFF4E0", True),
    ]
    for x, name, desc, ec, fc, bidir in cases:
        _box(ax, x, 2.2, 3.0, 2.0, name, fc=fc, ec=ec, fs=10)
        if bidir:
            _arr(ax, (x - 0.4, 3.5), (x, 3.5), color=ec, lw=1.5)
            _arr(ax, (x, 2.9), (x - 0.4, 2.9), color=ec, lw=1.5)
            _arr(ax, (x + 3.0, 3.5), (x + 3.4, 3.5), color=ec, lw=1.5)
            _arr(ax, (x + 3.4, 2.9), (x + 3.0, 2.9), color=ec, lw=1.5)
        else:
            xs = (x - 0.4, x) if name == "input" else (x + 3.0, x + 3.35)
            _arr(ax, (xs[0], 3.2), (xs[1], 3.2), color=ec, lw=1.5)
        ax.text(x + 1.5, 1.35, desc, ha="center", va="center", fontsize=8.4, color="#333333")
    ax.text(6.0, 0.45, "同一根线不能既当输入又当输出；双向口需要三态门分时驱动", ha="center", fontsize=8.3, color="#555555")
    return save(fig, "4.5", "rtl-port-directions", output_dir)


# ---------------------------------------------------------------------------
# 2.4 模块实例化
# ---------------------------------------------------------------------------


def _instance_connect(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.7)

    def draw(ax, title, parent_sigs, wrong=False):
        _blank(ax, (0, 10), (0, 10), title)
        _box(ax, 4.4, 1.2, 5.2, 7.4, "", fc="#F7FBFF", ec=PRIMARY, lw=1.4, rounding=0.14)
        ax.text(7.0, 8.1, "my_module u_inst", ha="center", fontsize=9, color=PRIMARY)
        port_ys = [6.8, 5.6, 4.4, 3.2]
        ports = ["clk", "rst_n", "data_in", "data_out"]
        for p, yy in zip(ports, port_ys):
            ax.text(4.65, yy, p, ha="left", va="center", fontsize=8.3, color="#222222")
        for i, (sig, yy) in enumerate(zip(parent_sigs, port_ys)):
            _box(ax, 0.2, yy - 0.32, 1.9, 0.64, sig, fc="#FFF4E0", ec=ORANGE, fs=7.8, rounding=0.05)
            bad = wrong and i >= 2
            ec = SECONDARY if bad else PRIMARY
            _arr(ax, (2.1, yy), (4.4, yy), color=ec, lw=1.5)
            if bad:
                ax.plot([3.0], [yy], marker="x", color=SECONDARY, ms=9, mew=2.0)
        if wrong:
            ax.text(5.0, 2.0, "第 3、4 根线对调：data_out 接进输入口，\ndata_in 接到输出口", ha="center",
                    fontsize=8, color=SECONDARY)
        else:
            ax.text(5.0, 2.0, "每个 .端口名(信号名) 一眼对得上", ha="center", fontsize=8, color=GREEN)
        ax.text(5.0, 0.45, "按名连接" if not wrong else "按顺序连接", ha="center", fontsize=8.8,
                color=GREEN if not wrong else SECONDARY)

    draw(ax1, "按端口名连接（推荐）", ["clk", "rst_n", "data_in", "data_out"], wrong=False)
    draw(ax2, "按端口顺序连接（易接错）", ["clk", "rst_n", "data_out", "data_in"], wrong=True)
    return save(fig, "4.5", "rtl-instance-connect", output_dir)


# ---------------------------------------------------------------------------
# 3.1 wire 类型
# ---------------------------------------------------------------------------


def _wire_role(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=3.1)
    _blank(ax, (0, 12), (0, 6.6), "wire 只是一根导线：不存值，输入一变输出跟着变")
    _code_box(ax, 0.2, 3.2, 4.6, 2.3, ["wire [7:0] sum;", "assign sum = a + b;"], fs=9)
    _box(ax, 6.0, 3.6, 2.2, 1.5, "加法器\n+", fc="#EAF2F8", ec=PRIMARY)
    _arr(ax, (5.2, 4.75), (6.0, 4.75), "a, b", color=PRIMARY, fs=8, toff=(0, 0.12))
    ax.plot([8.2, 10.4], [4.35, 4.35], color=PRIMARY, lw=1.8)
    ax.text(9.3, 4.62, "wire [7:0] sum", ha="center", fontsize=8.3, color=PRIMARY)
    _arr(ax, (10.4, 4.35), (11.3, 4.35), color=GREEN, lw=1.5)
    ax.text(10.85, 3.95, "输出", ha="center", fontsize=8, color=GREEN)
    ax.text(6.0, 2.1, "默认值 Z（高阻）：没人驱动时像断开的线\n只能在 assign 里赋值，不能放进 always 左值",
            ha="center", fontsize=8.4, color="#333333")
    ax.text(6.0, 0.6, "它没有存储单元，输入变化经过门延迟就直接传到输出", ha="center", fontsize=8.5, color=PRIMARY)
    return save(fig, "4.5", "rtl-wire-role", output_dir)


# ---------------------------------------------------------------------------
# 3.2 reg 类型
# ---------------------------------------------------------------------------


def _reg_not_ff(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    # 左：组合逻辑
    _blank(ax1, (0, 10), (0, 10), "always @(*) 里的 reg -> 组合逻辑（连线）")
    _code_box(ax1, 0.3, 7.2, 9.2, 2.2, ["reg [7:0] y;", "always @(*) y = a + b;"], fs=8.3)
    _box(ax1, 2.6, 3.2, 4.6, 1.9, "组合逻辑\n加法器", fc="#EAF2F8", ec=PRIMARY)
    _arr(ax1, (0.8, 4.5), (2.6, 4.5), "a, b", color=PRIMARY, fs=8, toff=(0, 0.1))
    _arr(ax1, (7.2, 4.5), (9.2, 4.5), "y", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax1.text(5.0, 1.6, "没有时钟沿：输入一变，输出跟着变", ha="center", fontsize=8.5, color=GREEN)
    # 右：时序逻辑
    _blank(ax2, (0, 10), (0, 10), "always @(posedge clk) 里的 reg -> DFF")
    _code_box(ax2, 0.3, 7.2, 9.2, 2.2, ["reg [7:0] q;", "always @(posedge clk) q <= d;"], fs=8.3)
    _box(ax2, 3.0, 3.2, 4.0, 1.9, "DFF\n寄存器", fc="#FDE8D7", ec=SECONDARY)
    _arr(ax2, (0.8, 4.5), (3.0, 4.5), "d", color=PRIMARY, fs=8.5, toff=(0, 0.1))
    _arr(ax2, (7.0, 4.5), (9.2, 4.5), "q", color=GREEN, fs=8.5, toff=(0, 0.1))
    _arr(ax2, (5.0, 1.9), (5.0, 3.2), "clk", color=ORANGE, fs=8.5, toff=(0.45, 0.0))
    ax2.text(5.0, 1.2, "只在时钟上升沿采样，输出保持到下一拍", ha="center", fontsize=8.5, color=SECONDARY)
    fig.suptitle("同一个关键字 reg：写在组合块里是连线，写在时序块里才是触发器", fontsize=11)
    return save(fig, "4.5", "rtl-reg-not-ff", output_dir)


# ---------------------------------------------------------------------------
# 3.3 integer 类型
# ---------------------------------------------------------------------------


def _integer_unroll(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=3.3)
    _blank(ax, (0, 13), (0, 6.8), "for 循环不是转圈执行：综合时被展开成多份并行的硬件")
    _code_box(
        ax, 0.2, 2.4, 4.4, 3.0,
        ["integer i;", "for (i = 0; i < 16; i = i + 1)", "  sum = sum + data[i];"],
        fs=8.4,
    )
    xs = [5.6 + i * 0.46 for i in range(16)]
    for i, x in enumerate(xs):
        fc = "#E8F5EE" if i % 2 == 0 else "#EAF2F8"
        ec = GREEN if i % 2 == 0 else PRIMARY
        _box(ax, x, 3.0, 0.36, 1.4, "", fc=fc, ec=ec, lw=1.0, rounding=0.03)
    for i in range(15):
        _arr(ax, (xs[i] + 0.36, 3.7), (xs[i + 1], 3.7), color=GREY, lw=0.9)
    _arr(ax, (5.2, 3.7), (5.6, 3.7), color=PRIMARY, lw=1.2)
    _arr(ax, (12.98, 3.7), (13.4, 3.7), color=GREEN, lw=1.2)
    ax.text(9.3, 2.45, "展开后：16 份加法器 / 寄存器排成一条链", ha="center", fontsize=8.5, color="#333333")
    ax.text(9.3, 1.2, "硬件不会“循环 16 次”，而是把 16 份逻辑同时摆出来；\n循环次数越多，面积越大",
            ha="center", fontsize=8.4, color="#555555")
    return save(fig, "4.5", "rtl-integer-unroll", output_dir)


# ---------------------------------------------------------------------------
# 3.4 parameter / localparam
# ---------------------------------------------------------------------------


def _param_override(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=3.2)
    _blank(ax, (0, 12), (0, 6.8), "parameter 像出厂默认值，实例化时可以改；localparam 只能内部用")
    _box(ax, 0.4, 3.4, 3.4, 2.4, "my_module\nparameter DATA_WIDTH = 8\nlocalparam DEPTH = 16",
         fc="#F7FBFF", ec=PRIMARY, fs=8.2)
    _box(ax, 4.6, 4.2, 3.2, 1.2, "默认实例：DATA_WIDTH=8\n数据总线 8 位", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _arr(ax, (3.8, 4.8), (4.6, 4.8), color=PRIMARY, lw=1.4)
    _box(ax, 8.5, 4.2, 3.2, 1.2, "覆盖实例：\n#(.DATA_WIDTH(16)) -> 16 位", fc="#E8F5EE", ec=GREEN, fs=8.2)
    ax.plot([3.9, 4.1, 8.6], [4.2, 3.5, 3.5], color=GREEN, lw=1.4)
    _arr(ax, (8.6, 3.5), (8.6, 4.2), color=GREEN, lw=1.4)
    ax.text(6.3, 3.2, "实例化时覆盖", ha="center", fontsize=8, color=GREEN)
    _box(ax, 4.6, 1.4, 7.1, 1.1, "localparam DEPTH：模块内部固定常量，外部改不了", fc="#F2F2F2", ec=GREY, fs=8.4)
    ax.text(6.0, 0.55, "parameter 让同一份代码适配不同位宽；localparam 用来写内部常量", ha="center",
            fontsize=8.4, color="#555555")
    return save(fig, "4.5", "rtl-param-override", output_dir)


# ---------------------------------------------------------------------------
# 3.5 常用常量表示
# ---------------------------------------------------------------------------


def _const_bitwidth(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=3.2)
    _blank(ax, (0, 13), (0, 6.8), "常量的三种写法：位宽决定几根线，进制只是记法")

    def bits(ax, x0, y, seq, color):
        for i, b in enumerate(seq):
            fc = "#EAF2F8" if b == "1" else "#F7F7F7"
            _box(ax, x0 + i * 0.62, y, 0.56, 0.72, b, fc=fc, ec=color, fs=9, rounding=0.04)
        for i in range(len(seq)):
            ax.text(x0 + i * 0.62 + 0.28, y - 0.22, str(len(seq) - 1 - i), ha="center", fontsize=7, color=GREY)

    bits(ax, 0.6, 4.3, "10101010", PRIMARY)
    ax.text(0.6, 3.55, "8'b10101010  =  8'hAA  =  8'd170  =  170", ha="left", fontsize=9, color="#222222")
    ax.text(0.6, 2.75, "位宽 8：占 8 根线；三种进制写的是同一个值", ha="left", fontsize=8.3, color="#555555")
    bits(ax, 0.6, 1.5, "1111", GREEN)
    ax.text(3.8, 1.86, "4'd15 = 4'b1111 = 4'hF", ha="left", fontsize=8.8, color="#222222")
    bits(ax, 7.6, 1.5, "1", ORANGE)
    ax.text(8.4, 1.86, "1'b1：1 位高电平", ha="left", fontsize=8.8, color="#222222")
    ax.text(0.6, 0.55, "格式：[位宽]'[进制][数值]；位宽漏写会按 32 位处理，容易埋下截断隐患", ha="left",
            fontsize=8.4, color=SECONDARY)
    return save(fig, "4.5", "rtl-const-bitwidth", output_dir)


# ---------------------------------------------------------------------------
# 4. 连续赋值（assign）
# ---------------------------------------------------------------------------


def _assign_to_circuit(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.8, height=4.8)
    _blank(ax, (0, 12), (0, 10), "连续赋值 assign：一行代码就是一个一直连通的组合电路")
    # 行 1：加法器
    _code_box(ax, 0.2, 6.7, 4.8, 1.5, ["assign sum = a + b;", "// 4 位加 4 位 -> 5 位和"], fs=8.4)
    _box(ax, 6.2, 6.7, 2.2, 1.5, "加法器\n+", fc="#EAF2F8", ec=PRIMARY)
    _arr(ax, (5.2, 7.8), (6.2, 7.8), "a, b", color=PRIMARY, fs=8, toff=(0, 0.1))
    _arr(ax, (5.2, 7.1), (6.2, 7.1), "4 位", color=GREY, fs=7.5, toff=(0, 0.1))
    _arr(ax, (8.4, 7.45), (9.8, 7.45), "sum", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(11.2, 7.45, "组合逻辑", ha="center", va="center", fontsize=8.5, color=GREEN)
    # 行 2：多路选择器
    _code_box(ax, 0.2, 1.8, 4.8, 1.5, ["assign y = sel ? d1 : d0;", "// sel=1 选 d1，sel=0 选 d0"], fs=8.4)
    ax.add_patch(mp.Polygon([[6.2, 1.8], [8.6, 2.5], [8.6, 3.5], [6.2, 4.2]], closed=True,
                            facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax.text(7.45, 3.0, "MUX\n2 选 1", ha="center", va="center", fontsize=8.5)
    _arr(ax, (5.2, 3.75), (6.2, 3.75), "d1", color=PRIMARY, fs=8, toff=(0, 0.1))
    _arr(ax, (5.2, 2.25), (6.2, 2.25), "d0", color=PRIMARY, fs=8, toff=(0, 0.1))
    _arr(ax, (7.4, 1.0), (7.4, 2.1), "sel", color=ORANGE, fs=8.5, toff=(0.4, 0.0))
    _arr(ax, (8.6, 3.0), (9.8, 3.0), "y", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(5.9, 0.55, "输入一变，输出立即跟着变；没有时钟，也不存值。左值必须是 wire，多条 assign 并行执行",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-assign-to-circuit", output_dir)


# ---------------------------------------------------------------------------
# 5.1 always 块
# ---------------------------------------------------------------------------


def _always_to_circuit(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.8, height=5.0)
    _blank(ax, (0, 12), (0, 10.4), "always 块：敏感列表写时钟 -> 触发器；写 @(*) -> 组合逻辑")
    # 时序
    _code_box(ax, 0.2, 6.4, 5.8, 2.4,
              ["always @(posedge clk or negedge rst_n)", "  if (!rst_n) q <= 1'b0;", "  else       q <= d;"], fs=8.1)
    _box(ax, 7.4, 6.6, 2.0, 2.0, "DFF", fc="#FDE8D7", ec=SECONDARY, fs=10)
    _arr(ax, (6.3, 8.0), (7.4, 8.0), "d", color=PRIMARY, fs=8.5, toff=(0, 0.1))
    _arr(ax, (9.4, 8.0), (10.5, 8.0), "q", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.add_patch(mp.Polygon([[7.4, 6.95], [7.75, 7.15], [7.4, 7.35]], closed=True, facecolor=SECONDARY, edgecolor=SECONDARY))
    _arr(ax, (6.3, 7.15), (7.4, 7.15), "clk", color=ORANGE, fs=8.2, toff=(-0.1, 0.12))
    ax.plot([8.4], [6.55], marker="o", mfc="white", mec=SECONDARY, ms=6)
    _arr(ax, (8.4, 5.7), (8.4, 6.55), "rst_n", color=PURPLE, fs=8.2, toff=(0.42, 0.0))
    ax.text(10.8, 8.7, "时钟沿才换值\n异步复位立刻清零", ha="center", fontsize=8, color=SECONDARY)
    # 组合
    _code_box(ax, 0.2, 0.9, 5.8, 3.0,
              ["always @(*) begin", "  case (sel)", "    2'b00: y = a;  2'b01: y = b;", "    2'b10: y = c;  default: y = d;", "  endcase", "end"], fs=8.1)
    _box(ax, 7.0, 1.2, 2.4, 2.4, "MUX\n4 选 1", fc="#FFF4E0", ec=ORANGE, fs=9)
    for k, name in enumerate(["a", "b", "c", "d"]):
        yy = 3.1 - k * 0.5
        _arr(ax, (6.3, yy), (7.0, yy), name, color=PRIMARY, fs=7.5, toff=(-0.12, 0.06))
    _arr(ax, (8.2, 0.4), (8.2, 1.2), "sel[1:0]", color=ORANGE, fs=8, toff=(0.35, 0.0))
    _arr(ax, (9.4, 2.4), (10.5, 2.4), "y", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(10.9, 1.9, "输入一变就更新", ha="center", fontsize=8, color=ORANGE)
    return save(fig, "4.5", "rtl-always-to-circuit", output_dir)


# ---------------------------------------------------------------------------
# 5.2 敏感列表
# ---------------------------------------------------------------------------


def _sensitivity_missing(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=3.5)
    rows = [
        {"name": "a", "kind": "levels", "levels": [(0, 8, 1), (8, 10, 0)]},
        {"name": "b", "kind": "levels", "levels": [(0, 10, 0)]},
        {"name": "c", "kind": "levels", "levels": [(0, 5, 0), (5, 10, 1)], "color": ORANGE},
        {"name": "y（@(*)）", "kind": "levels", "levels": [(0, 5, 0), (5, 10, 1)], "color": GREEN},
        {"name": "y（@(a or b)）", "kind": "levels", "levels": [(0, 8, 0), (8, 10, 1)], "color": SECONDARY},
    ]
    timing(ax, rows, t_max=10, marks=[(5, "c 从 0 变 1（a、b 没动）"), (8, "a 变化才补算")])
    ax.set_ylim(-5.6, 1.15)
    ax.annotate("漏写 c：c 变了但组合块不重新求值，输出卡在 0", xy=(6.5, -4.0), xytext=(0.4, -5.25),
                fontsize=8.4, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("敏感列表漏信号：@(a or b) 漏掉 c，输出要等 a 或 b 变化才对；@(*) 自动包含全部输入", fontsize=9.2)
    return save(fig, "4.5", "rtl-sensitivity-missing", output_dir)


# ---------------------------------------------------------------------------
# 5.3 initial 块
# ---------------------------------------------------------------------------


def _initial_timeline(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=2.9)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 120, "period": 20},
        {"name": "rst_n", "kind": "levels", "levels": [(0, 100, 0), (100, 120, 1)], "color": ORANGE},
    ]
    timing(
        ax, rows, t_max=120,
        marks=[(100, "#100：rst_n = 1")],
        phases=[(0, 100, "initial 在 0 时刻执行一次：clk=0、rst_n=0"), (100, 120, "释放复位")],
    )
    ax.set_ylim(-3.4, 1.1)
    ax.set_xlabel("仿真时间")
    ax.text(50, -3.15, "initial 块只用于仿真（testbench），不可综合；时间推进靠 #delay",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("initial 块：0 时刻执行一次，靠 #100 让时间往前走", fontsize=9.8)
    return save(fig, "4.5", "rtl-initial-timeline", output_dir)


# ---------------------------------------------------------------------------
# 6.1 阻塞赋值
# ---------------------------------------------------------------------------


def _blocking_wave(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.5)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "a", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1), (8, 10, 0), (10, 12, 1)]},
        {"name": "b（=a）", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 7, 0), (7, 9, 1), (9, 11, 0), (11, 12, 1)],
         "color": PRIMARY},
        {"name": "c（=b）", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 7, 0), (7, 9, 1), (9, 11, 0), (11, 12, 1)],
         "color": GREEN},
    ]
    timing(ax, rows, t_max=12, marks=[(3, "上升沿：a=1"), (5, "上升沿：a=0")])
    ax.set_ylim(-4.4, 1.15)
    ax.annotate("沿上 b=a 立刻生效，c=b 读到的是刚写入的新值 -> c 与 b 同拍变化",
                xy=(3.3, -3.0), xytext=(3.6, -4.15), fontsize=8.3, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_title("阻塞赋值 =：顺序执行，c 当拍就等于 a（两行之间没有时间间隔）", fontsize=9.6)
    return save(fig, "4.5", "rtl-blocking-wave", output_dir)


# ---------------------------------------------------------------------------
# 6.2 非阻塞赋值
# ---------------------------------------------------------------------------


def _nonblocking_wave(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.5)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "a", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1), (8, 10, 0), (10, 12, 1)]},
        {"name": "b（<=a）", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 7, 0), (7, 9, 1), (9, 11, 0), (11, 12, 1)],
         "color": PRIMARY},
        {"name": "c（<=b）", "kind": "levels", "levels": [(0, 5, 0), (5, 7, 1), (7, 9, 0), (9, 11, 1), (11, 12, 0)],
         "color": SECONDARY},
    ]
    timing(ax, rows, t_max=12, marks=[(3, "沿：读旧值 b=0"), (5, "下一沿：c 才拿到 1")])
    ax.set_ylim(-4.4, 1.15)
    ax.annotate("同一时钟沿：先读旧值，再统一写新值 -> c 比 b 晚一拍",
                xy=(4.6, -3.0), xytext=(4.8, -4.15), fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("非阻塞赋值 <=：所有赋值同时完成，c 是 b 延后一拍的值", fontsize=9.6)
    return save(fig, "4.5", "rtl-nonblocking-wave", output_dir)


# ---------------------------------------------------------------------------
# 6.4 常见错误示例
# ---------------------------------------------------------------------------


def _multidriver(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    _blank(ax1, (0, 10), (0, 9), "错误：同一信号被两个 always 驱动")
    _box(ax1, 0.4, 5.8, 3.6, 1.6, "always @(posedge clk)\n  q <= a;", fc="#FDE8D7", ec=SECONDARY, fs=7.8)
    _box(ax1, 0.4, 3.0, 3.6, 1.6, "always @(posedge clk)\n  q <= b;", fc="#FDE8D7", ec=SECONDARY, fs=7.8)
    _arr(ax1, (4.0, 6.6), (6.4, 5.2), color=SECONDARY, lw=1.5)
    _arr(ax1, (4.0, 3.8), (6.4, 5.2), color=SECONDARY, lw=1.5)
    _box(ax1, 6.4, 4.5, 2.4, 1.4, "q\n两个驱动源", fc="#F2F2F2", ec=SECONDARY, fs=8.2)
    ax1.plot([7.6], [3.3], marker="x", color=SECONDARY, ms=10, mew=2.2)
    ax1.text(5.0, 1.9, "综合报多驱动错误；\n即使仿真通过，结果也不确定", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(5.0, 0.55, "一个信号只能有一个驱动源", ha="center", fontsize=8.4, color="#333333")
    _blank(ax2, (0, 10), (0, 9), "正确：一个 always 内部用 if/else 选源")
    _code_box(ax2, 0.3, 6.2, 9.2, 2.0,
              ["always @(posedge clk)", "  if (sel) q <= a; else q <= b;"], fs=8.0)
    _box(ax2, 1.2, 3.4, 2.4, 1.4, "MUX\nsel ? a : b", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax2, 5.2, 3.4, 2.2, 1.4, "DFF", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax2, (3.6, 4.1), (5.2, 4.1), color=PRIMARY, lw=1.4)
    _arr(ax2, (7.4, 4.1), (9.0, 4.1), "q", color=GREEN, fs=8.5, toff=(0, 0.1))
    _arr(ax2, (6.3, 2.2), (6.3, 3.4), "clk", color=ORANGE, fs=8.2, toff=(0.4, 0.0))
    ax2.text(5.0, 1.1, "只有一个驱动源，综合成 1 个 DFF", ha="center", fontsize=8.3, color=GREEN)
    return save(fig, "4.5", "rtl-multidriver", output_dir)


# ---------------------------------------------------------------------------
# 7.1 寄存器（D 触发器）
# ---------------------------------------------------------------------------


def _reset_sync_async(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.0)
    # 同步复位
    _blank(ax1, (0, 10), (0, 10), "同步复位：复位接在 D 前的 MUX 上")
    _code_box(ax1, 0.2, 7.6, 9.6, 1.9, ["always @(posedge clk)", "  if (!rst_n) q <= 0; else q <= d;"], fs=7.8)
    _box(ax1, 1.8, 4.0, 1.8, 1.8, "MUX", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax1, 5.4, 4.0, 2.0, 1.8, "DFF", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax1, (0.4, 5.4), (1.8, 5.4), "d", color=PRIMARY, fs=8.2, toff=(0, 0.1))
    _arr(ax1, (0.4, 6.5), (2.7, 5.8), "rst_n", color=PURPLE, fs=8.0, toff=(-0.5, 0.15))
    _arr(ax1, (2.7, 3.0), (2.7, 4.0), "0", color=GREY, fs=8.2, toff=(0.25, 0.0))
    _arr(ax1, (3.6, 4.9), (5.4, 4.9), color=PRIMARY, lw=1.4)
    _arr(ax1, (6.4, 3.1), (6.4, 4.0), "clk", color=ORANGE, fs=8.2, toff=(0.35, 0.0))
    _arr(ax1, (7.4, 4.9), (8.9, 4.9), "q", color=GREEN, fs=8.4, toff=(0, 0.1))
    ax1.text(5.0, 1.7, "rst_n 先被 MUX 选通，\n要等时钟沿才把 0 写进去", ha="center", fontsize=8.2, color="#333333")
    # 异步复位
    _blank(ax2, (0, 10), (0, 10), "异步复位：复位直接接 DFF 的 CLR 端")
    _code_box(ax2, 0.2, 7.6, 9.6, 1.9, ["always @(posedge clk or", "          negedge rst_n)", "  if (!rst_n) q <= 0; else q <= d;"],
              fs=7.4)
    _box(ax2, 4.0, 4.0, 2.2, 1.8, "DFF\nCLR", fc="#FDE8D7", ec=SECONDARY, fs=8.8)
    _arr(ax2, (0.4, 5.4), (4.0, 5.4), "d", color=PRIMARY, fs=8.2, toff=(0, 0.1))
    _arr(ax2, (6.2, 5.4), (8.9, 5.4), "q", color=GREEN, fs=8.4, toff=(0, 0.1))
    _arr(ax2, (0.4, 3.2), (4.6, 4.0), "clk", color=ORANGE, fs=8.0, toff=(-0.6, -0.1))
    ax2.plot([5.6], [3.8], marker="o", mfc="white", mec=PURPLE, ms=6)
    _arr(ax2, (5.6, 2.4), (5.6, 3.8), "rst_n", color=PURPLE, fs=8.0, toff=(0.38, 0.0))
    ax2.text(5.0, 1.4, "rst_n=0 立刻清零，\n不等时钟沿", ha="center", fontsize=8.2, color="#333333")
    fig.suptitle("两种复位写法的电路区别：MUX 进 D 端（同步） vs 接 CLR 端（异步）", fontsize=10.5)
    return save(fig, "4.5", "rtl-reset-sync-async", output_dir)


# ---------------------------------------------------------------------------
# 7.2 计数器
# ---------------------------------------------------------------------------


def _counter_circuit(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.6)
    _blank(ax, (0, 12), (0, 8.4), "模 16 计数器 = 4 个 DFF + 1 个 4 位加法器 + 比较 / 选择逻辑")
    _box(ax, 0.6, 4.0, 2.6, 1.8, "cnt 寄存器\n4 个 DFF", fc="#FDE8D7", ec=SECONDARY, fs=8.6)
    _box(ax, 4.2, 4.0, 2.0, 1.8, "加法器\n+1", fc="#EAF2F8", ec=PRIMARY, fs=8.6)
    _box(ax, 7.2, 4.0, 2.4, 1.8, "MUX\nen=1 加 / en=0 保持", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _arr(ax, (3.2, 4.9), (4.2, 4.9), "cnt", color=PRIMARY, fs=8.0, toff=(0, 0.12))
    _arr(ax, (6.2, 4.9), (7.2, 4.9), "cnt+1", color=PRIMARY, fs=8.0, toff=(0, 0.12))
    ax.plot([9.6, 9.6, 1.9], [5.8, 7.2, 7.2], color=ORANGE, lw=1.5)
    _arr(ax, (1.9, 7.2), (1.9, 5.8), "D（反馈）", color=ORANGE, fs=8.2, toff=(1.0, 0.0))
    _box(ax, 3.6, 1.4, 2.8, 1.2, "比较器\ncnt == 15 ?", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _arr(ax, (1.9, 4.0), (3.6, 2.0), color=GREEN, lw=1.3)
    _arr(ax, (6.4, 2.0), (8.4, 4.0), "回绕清零", color=GREEN, fs=8.0, toff=(0.9, -0.3))
    _arr(ax, (1.4, 1.6), (1.4, 4.0), "clk", color=ORANGE, fs=8.2, toff=(0.35, 0.0))
    _arr(ax, (0.6, 3.0), (0.6, 4.0), "rst_n", color=PURPLE, fs=8.0, toff=(0.35, 0.0))
    ax.text(6.0, 0.55, "每个时钟上升沿：加法器算出下一值，en 决定写回还是保持，到 15 下一拍回 0",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-counter-circuit", output_dir)


# ---------------------------------------------------------------------------
# 走一遍：模 16 计数器
# ---------------------------------------------------------------------------


def _counter_walk(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=9.4, height=4.8)
    ax.set_xlim(0, 36)
    ax.set_ylim(-0.3, 7.6)
    ax.axis("off")
    ax.set_title("走一遍：模 16 计数器从复位到回绕（含一次 en=0 保持）", fontsize=10)
    lanes = [("clk", 6.1), ("rst_n", 5.1), ("en", 4.2), ("cnt[3:0]", 3.0), ("加法器输出", 1.7), ("cnt==15", 0.55)]
    for name, y in lanes:
        ax.text(-0.4, y, name, ha="right", va="center", fontsize=8.5, color="#333333")
        ax.axhline(y - 0.42, color="#d9d9d9", lw=0.6)
    # 时钟：周期 2，上升沿在 1,3,...,35
    clk_levels = []
    t = 0
    while t < 36:
        clk_levels.append((t, t + 1, 0))
        clk_levels.append((t + 1, t + 2, 1))
        t += 2
    _wave(ax, 6.1, clk_levels, color=PRIMARY)
    _wave(ax, 5.1, [(0, 1.2, 0), (1.2, 36, 1)], color=PURPLE)
    _wave(ax, 4.2, [(0, 10, 1), (10, 12, 0), (12, 36, 1)], color=ORANGE)
    # cnt 阶梯：复位 0；沿 3->1、5->2、7->3、9->4；11 保持 4；13->5 ... 33->15；35->0
    cnt_segs = [(0, 3, 0), (3, 5, 1), (5, 7, 2), (7, 9, 3), (9, 11, 4), (11, 13, 4),
                (13, 15, 5), (15, 17, 6), (17, 19, 7), (19, 21, 8), (21, 23, 9), (23, 25, 10),
                (25, 27, 11), (27, 29, 12), (29, 31, 13), (31, 33, 14), (33, 35, 15), (35, 36, 0)]
    _step(ax, 3.0, cnt_segs, 0, 16, color=SECONDARY)
    add_segs = [(t0, t1, v + 1) for t0, t1, v in cnt_segs]
    _step(ax, 1.7, add_segs, 0, 16, color=PRIMARY)
    _wave(ax, 0.55, [(0, 33, 0), (33, 35, 1), (35, 36, 0)], color=GREEN)
    # 关键值标注
    for t0, t1, v, lab in [(3, 5, 1, "1"), (5, 7, 2, "2"), (9, 11, 4, "4"), (33, 35, 15, "15"), (35, 36, 0, "0")]:
        yy = 3.0 - 0.32 + 2 * 0.32 * v / 16
        ax.text((t0 + t1) / 2, yy + 0.14, lab, ha="center", fontsize=7.5, color=SECONDARY)
    ax.text(12.0, 3.0 + 0.32 + 0.2, "保持 4", ha="center", fontsize=7.5, color=ORANGE)
    ax.text(34.0, 1.7 - 0.32 + 0.02, "16 被 MUX 挡掉", ha="center", fontsize=7.2, color=PRIMARY)
    # 竖线与事件标签
    events = [(1.0, "复位", 7.05), (3.0, "第 1 拍 =1", 6.55), (5.0, "第 2 拍 =2", 7.05),
              (11.0, "en=0 保持", 6.55), (33.0, "cnt=15", 7.05), (35.0, "回绕 0", 6.55)]
    for x, lab, yy in events:
        ax.axvline(x, color=GREY, ls=":", lw=0.8)
        ax.text(x, yy, lab, ha="center", va="bottom", fontsize=7.3, color=ORANGE)
    ax.text(18.0, -0.15, "时间（每格 1 个时间单位，时钟周期 = 2）", ha="center", fontsize=8.2, color="#555555")
    return save(fig, "4.5", "rtl-counter-walk", output_dir)


# ---------------------------------------------------------------------------
# 7.3 移位寄存器
# ---------------------------------------------------------------------------


def _shift_register(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=3.0)
    _blank(ax, (0, 13), (0, 6.6), "移位寄存器 = 8 个 DFF 串成一条链，每个时钟沿前进一格")
    xs = [1.0 + i * 1.4 for i in range(8)]
    for i, x in enumerate(xs):
        _box(ax, x, 2.8, 1.0, 1.4, f"FF{i}", fc="#FDE8D7", ec=SECONDARY, fs=8.0)
    _arr(ax, (0.2, 3.5), (1.0, 3.5), "data_in", color=PRIMARY, fs=8.0, toff=(0, 0.12))
    for i in range(7):
        _arr(ax, (xs[i] + 1.0, 3.5), (xs[i + 1], 3.5), color=PRIMARY, lw=1.3)
    _arr(ax, (xs[-1] + 1.0, 3.5), (xs[-1] + 1.8, 3.5), "Q", color=GREEN, fs=8.5, toff=(0, 0.12))
    ax.plot([0.6, 11.9], [2.2, 2.2], color=ORANGE, lw=1.4)
    ax.text(6.2, 1.75, "clk：所有 DFF 共用同一个时钟", ha="center", fontsize=8.3, color=ORANGE)
    for i, x in enumerate(xs):
        _arr(ax, (x + 0.5, 2.2), (x + 0.5, 2.8), color=ORANGE, lw=1.0)
    ax.text(6.5, 4.75, "shift_reg <= {shift_reg[6:0], data_in}", ha="center", fontsize=8.5, color="#222222")
    ax.text(6.5, 0.8, "新数据从左边进，旧数据依次往右挪；8 个触发器同时翻转", ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-shift-register", output_dir)


# ---------------------------------------------------------------------------
# 7.4 带加载的寄存器
# ---------------------------------------------------------------------------


def _load_register(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=3.3)
    _blank(ax, (0, 12), (0, 6.8), "带加载的寄存器：load 选 data_in，否则从 Q 反馈保持原值")
    _box(ax, 3.0, 3.0, 2.0, 1.8, "MUX\nload ?", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax, 6.2, 3.0, 2.0, 1.8, "DFF", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax, (0.6, 4.4), (3.0, 4.4), "data_in", color=PRIMARY, fs=8.2, toff=(0, 0.12))
    _arr(ax, (1.6, 2.2), (3.6, 3.0), "load", color=ORANGE, fs=8.2, toff=(-0.4, -0.15))
    _arr(ax, (5.0, 3.9), (6.2, 3.9), "D", color=PRIMARY, fs=8.2, toff=(0, 0.12))
    _arr(ax, (8.2, 3.9), (9.8, 3.9), "data_reg", color=GREEN, fs=8.4, toff=(0, 0.12))
    ax.plot([9.0, 9.0, 1.9, 1.9], [3.9, 1.2, 1.2, 3.4], color=ORANGE, lw=1.5)
    _arr(ax, (1.9, 3.4), (3.0, 3.4), color=ORANGE, lw=1.4)
    ax.text(5.4, 0.7, "无 else 分支 = 保持原值：反馈路径把 Q 送回 MUX 的 0 输入",
            ha="center", fontsize=8.4, color=ORANGE)
    ax.text(5.4, 5.7, "load=1 装载 data_in；load=0 保持旧值（时序块里这是反馈，不是锁存器）",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-load-register", output_dir)


# ---------------------------------------------------------------------------
# 8.1 使用 assign
# ---------------------------------------------------------------------------


def _combo_assign_gates(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.3)
    _blank(ax, (0, 12), (0, 6.6), "assign 写布尔表达式：与门、或门直接连出来")
    _code_box(ax, 0.2, 4.5, 4.9, 1.6, ["assign y = (a & b) | (c & d);"], fs=8.8)
    _box(ax, 6.2, 4.8, 1.3, 0.9, "AND", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax, 6.2, 2.4, 1.3, 0.9, "AND", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax, 8.8, 3.6, 1.3, 0.9, "OR", fc="#E8F5EE", ec=GREEN, fs=8.4)
    _arr(ax, (5.2, 5.4), (6.2, 5.25), "a, b", color=PRIMARY, fs=8.0, toff=(0.2, 0.12))
    _arr(ax, (5.2, 2.8), (6.2, 2.85), "c, d", color=PRIMARY, fs=8.0, toff=(0.2, 0.12))
    _arr(ax, (7.5, 5.25), (8.8, 4.15), color=PRIMARY, lw=1.3)
    _arr(ax, (7.5, 2.85), (8.8, 3.95), color=PRIMARY, lw=1.3)
    _arr(ax, (10.1, 4.05), (11.2, 4.05), "y", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(6.0, 1.4, "括号先算与，再把两个与的结果或起来；\n综合器会把它优化成最省的标准单元",
            ha="center", fontsize=8.3, color="#333333")
    return save(fig, "4.5", "rtl-combo-assign-gates", output_dir)


# ---------------------------------------------------------------------------
# 8.2 使用 always @(*)
# ---------------------------------------------------------------------------


def _combo_case_mux(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    _blank(ax, (0, 12), (0, 7.0), "always @(*) + case：查表开关，综合成多路选择器")
    _code_box(ax, 0.2, 3.4, 5.4, 3.0,
              ["always @(*) begin", "  case (sel)", "    2'b00: y = a;  2'b01: y = b;", "    2'b10: y = c;  2'b11: y = d;", "  endcase", "end"],
              fs=8.0)
    ax.add_patch(mp.Polygon([[6.6, 2.0], [9.2, 2.8], [9.2, 4.2], [6.6, 5.0]], closed=True,
                            facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax.text(7.8, 3.5, "MUX\n4 选 1", ha="center", va="center", fontsize=8.6)
    for k, name in enumerate(["a", "b", "c", "d"]):
        yy = 4.55 - k * 0.7
        _arr(ax, (5.9, yy), (6.6, yy), f"sel=0{k}", color=PRIMARY, fs=7.0, toff=(0.0, 0.1))
    _arr(ax, (7.8, 1.1), (7.8, 2.3), "sel[1:0]", color=ORANGE, fs=8.0, toff=(0.38, 0.0))
    _arr(ax, (9.2, 3.5), (10.4, 3.5), "y", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(9.8, 1.4, "输入一变就重新查表", ha="center", fontsize=8.2, color=ORANGE)
    return save(fig, "4.5", "rtl-combo-case-mux", output_dir)


# ---------------------------------------------------------------------------
# 8.3 全加器
# ---------------------------------------------------------------------------


def _full_adder(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=9.0, height=3.8)
    _blank(ax, (0, 13.4), (0, 7.4), "全加器：s 用两级异或，cout 用“两与一或”")
    _code_box(ax, 0.2, 5.4, 4.8, 1.4,
              ["assign s    = a ^ b ^ cin;", "assign cout = (a & b) | (a ^ b) & cin;"], fs=7.6)
    _box(ax, 6.0, 5.4, 1.2, 0.8, "XOR1", fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _box(ax, 8.8, 5.4, 1.2, 0.8, "XOR2", fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _box(ax, 6.0, 2.9, 1.2, 0.8, "AND1", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax, 8.8, 2.9, 1.2, 0.8, "AND2", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax, 10.6, 1.5, 1.2, 0.8, "OR", fc="#E8F5EE", ec=GREEN, fs=8.4)
    _arr(ax, (5.1, 6.1), (6.0, 5.9), "a, b", color=PRIMARY, fs=7.8, toff=(0.25, 0.12))
    _arr(ax, (7.2, 5.8), (8.8, 5.8), "a^b", color=PRIMARY, fs=7.8, toff=(0, 0.1))
    _arr(ax, (9.4, 4.6), (9.4, 5.4), "cin", color=PRIMARY, fs=7.8, toff=(0.3, 0.0))
    _arr(ax, (10.0, 5.8), (11.2, 5.8), "s", color=GREEN, fs=8.5, toff=(0, 0.1))
    _arr(ax, (5.1, 3.3), (6.0, 3.3), "a, b", color=PRIMARY, fs=7.8, toff=(0.25, 0.12))
    ax.plot([8.0, 8.0], [5.8, 3.3], color=ORANGE, lw=1.3)
    _arr(ax, (8.0, 3.3), (8.8, 3.3), "a^b", color=ORANGE, fs=7.6, toff=(0.0, 0.12))
    _arr(ax, (9.4, 2.0), (9.4, 2.9), "cin", color=PRIMARY, fs=7.8, toff=(0.3, 0.0))
    ax.plot([7.2, 7.6, 7.6, 11.2], [3.3, 3.3, 1.0, 1.0], color=ORANGE, lw=1.3)
    _arr(ax, (11.2, 1.0), (11.2, 1.5), color=ORANGE, lw=1.3)
    ax.plot([10.0, 11.2], [3.3, 3.3], color=ORANGE, lw=1.3)
    _arr(ax, (11.2, 3.3), (11.2, 2.3), color=ORANGE, lw=1.3)
    _arr(ax, (11.8, 1.9), (12.8, 1.9), "cout", color=GREEN, fs=8.5, toff=(0, 0.1))
    ax.text(6.0, 0.35, "1 + 1 + 1 = 11：s = 1、cout = 1", ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-full-adder", output_dir)


# ---------------------------------------------------------------------------
# 8.4 组合逻辑电路
# ---------------------------------------------------------------------------


def _combo_mux_adder(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=3.2)
    _blank(ax, (0, 12.8), (0, 6.4), "组合逻辑两大常用件：多路选择器选数据，加法器做运算")
    _box(ax, 1.4, 2.4, 4.2, 2.4, "多路选择器 MUX\nsel=0 选 d0，sel=1 选 d1", fc="#FFF4E0", ec=ORANGE, fs=8.3)
    _arr(ax, (0.5, 4.1), (1.4, 4.1), "d0, d1", color=PRIMARY, fs=7.8, toff=(0.0, 0.12))
    _arr(ax, (3.5, 1.5), (3.5, 2.4), "sel", color=ORANGE, fs=8.0, toff=(0.35, 0.0))
    _arr(ax, (5.6, 3.6), (6.4, 3.6), "y", color=GREEN, fs=8.4, toff=(0, 0.1))
    _box(ax, 7.4, 2.4, 4.0, 2.4, "加法器\nsum = a + b", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(ax, (6.4, 4.2), (7.4, 4.2), "a, b", color=PRIMARY, fs=7.8, toff=(0, 0.1))
    _arr(ax, (11.4, 3.6), (12.4, 3.6), "sum", color=GREEN, fs=8.4, toff=(0, 0.1))
    ax.text(6.4, 1.2, "组合逻辑没有时钟：输入一变，输出经过门延迟后跟着变；\n要按时钟保存结果，必须在后面接寄存器",
            ha="center", fontsize=8.3, color="#333333")
    return save(fig, "4.5", "rtl-combo-mux-adder", output_dir)


# ---------------------------------------------------------------------------
# 8.5 避免锁存器（Latch）
# ---------------------------------------------------------------------------


def _latch_infer(output_dir: Path | None) -> Path:
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=2.9)
    ax1, ax2, ax3, ax4 = axes
    # 1 锁存器电路
    _blank(ax1, (0, 10), (0, 8.6), "缺 else：综合成锁存器（MUX + 反馈保持）", fs=9.2)
    _box(ax1, 2.0, 3.6, 2.4, 1.8, "MUX", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax1, 6.0, 3.6, 2.0, 1.8, "q", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax1, (0.4, 4.9), (2.0, 4.9), "d", color=PRIMARY, fs=8.2, toff=(0, 0.1))
    _arr(ax1, (1.2, 2.6), (2.8, 3.6), "en", color=ORANGE, fs=8.2, toff=(-0.35, -0.15))
    _arr(ax1, (4.4, 4.5), (6.0, 4.5), color=PRIMARY, lw=1.3)
    ax1.plot([7.0, 7.0, 1.0, 1.0], [4.5, 1.4, 1.4, 4.1], color=ORANGE, lw=1.5)
    _arr(ax1, (1.0, 4.1), (2.0, 4.1), color=ORANGE, lw=1.3)
    ax1.text(5.0, 0.55, "en=0 时 q 自己喂自己：电平敏感，会一直锁住", ha="center", fontsize=8.0, color=SECONDARY)
    # 2 锁存波形
    rows2 = [
        {"name": "en", "kind": "levels", "levels": [(0, 3, 1), (3, 6, 0), (6, 9, 1)], "color": ORANGE},
        {"name": "d", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1), (8, 9, 0)]},
        {"name": "q", "kind": "levels", "levels": [(0, 2, 0), (2, 8, 1), (8, 9, 0)], "color": SECONDARY},
    ]
    timing(ax2, rows2, t_max=9, marks=[(3, "en=0"), (6, "en=1")])
    ax2.set_ylim(-3.4, 1.05)
    ax2.set_title("en=0 期间 q 保持旧值 1（d 变了也不跟）", fontsize=9.0)
    # 3 纯组合电路
    _blank(ax3, (0, 10), (0, 8.6), "补全 else：纯组合逻辑（MUX，无反馈）", fs=9.2)
    _box(ax3, 2.2, 3.6, 2.4, 1.8, "MUX", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax3, 6.2, 3.6, 2.0, 1.8, "q", fc="#E8F5EE", ec=GREEN, fs=9)
    _arr(ax3, (0.4, 4.9), (2.2, 4.9), "d", color=PRIMARY, fs=8.2, toff=(0, 0.1))
    _arr(ax3, (1.4, 2.6), (3.0, 3.6), "en", color=ORANGE, fs=8.2, toff=(-0.35, -0.15))
    _arr(ax3, (3.0, 2.2), (3.0, 3.6), "0", color=GREY, fs=8.2, toff=(0.22, 0.0))
    _arr(ax3, (4.6, 4.5), (6.2, 4.5), color=PRIMARY, lw=1.3)
    ax3.text(5.0, 0.55, "所有分支都有赋值：没有反馈，输出只由输入决定", ha="center", fontsize=8.0, color=GREEN)
    # 4 纯组合波形
    rows4 = [
        {"name": "en", "kind": "levels", "levels": [(0, 3, 1), (3, 6, 0), (6, 9, 1)], "color": ORANGE},
        {"name": "d", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1), (8, 9, 0)]},
        {"name": "q", "kind": "levels", "levels": [(0, 2, 0), (2, 3, 1), (3, 6, 0), (6, 8, 1), (8, 9, 0)], "color": GREEN},
    ]
    timing(ax4, rows4, t_max=9, marks=[(3, "en=0"), (6, "en=1")])
    ax4.set_ylim(-3.4, 1.05)
    ax4.set_title("en=0 时 q 被强制为 0，不再保持旧值", fontsize=9.0)
    fig.suptitle("同一个 if：缺 else 会锁住旧值，补全 else 才是纯组合逻辑", fontsize=10.8)
    return save(fig, "4.5", "rtl-latch-infer", output_dir)


# ---------------------------------------------------------------------------
# 9.2 结构化建模
# ---------------------------------------------------------------------------


def _structural_hierarchy(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    _blank(ax, (0, 12), (0, 7.6), "结构化建模：顶层用 wire 把子模块实例拼起来")
    _box(ax, 0.4, 0.8, 11.2, 5.6, "", fc="#F7FBFF", ec=PRIMARY, lw=1.3, rounding=0.18)
    ax.text(1.0, 5.85, "module top", fontsize=8.8, color=PRIMARY)
    _box(ax, 1.4, 3.4, 2.8, 1.5, "reg_8bit\nu_reg_a", fc="#FDE8D7", ec=SECONDARY, fs=8.2)
    _box(ax, 1.4, 1.5, 2.8, 1.5, "reg_8bit\nu_reg_b", fc="#FDE8D7", ec=SECONDARY, fs=8.2)
    _box(ax, 6.6, 2.5, 2.8, 1.8, "adder_8bit\nu_adder", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _arr(ax, (0.2, 4.2), (1.4, 4.2), "a[7:0]", color=PRIMARY, fs=7.8, toff=(0, 0.12))
    _arr(ax, (0.2, 2.2), (1.4, 2.2), "b[7:0]", color=PRIMARY, fs=7.8, toff=(0, 0.12))
    _arr(ax, (4.2, 4.15), (6.6, 3.7), "a_reg", color=GREEN, fs=8.0, toff=(0.2, 0.25))
    _arr(ax, (4.2, 2.25), (6.6, 3.1), "b_reg", color=GREEN, fs=8.0, toff=(0.2, -0.3))
    _arr(ax, (9.4, 3.4), (10.9, 3.4), "sum[8:0]", color=PRIMARY, fs=7.8, toff=(0, 0.12))
    ax.text(6.0, 0.35, "每个子模块实例有自己的端口连接；顶层只负责连线与例化",
            ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.5", "rtl-structural-hierarchy", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(ROUTES_DOT, "4.5", "rtl-to-circuit-sim", output_dir),
        _module_anatomy(output_dir),
        _port_directions(output_dir),
        _instance_connect(output_dir),
        _wire_role(output_dir),
        _reg_not_ff(output_dir),
        _integer_unroll(output_dir),
        _param_override(output_dir),
        _const_bitwidth(output_dir),
        _assign_to_circuit(output_dir),
        _always_to_circuit(output_dir),
        _sensitivity_missing(output_dir),
        _initial_timeline(output_dir),
        _blocking_wave(output_dir),
        _nonblocking_wave(output_dir),
        _multidriver(output_dir),
        _reset_sync_async(output_dir),
        _counter_circuit(output_dir),
        _counter_walk(output_dir),
        _shift_register(output_dir),
        _load_register(output_dir),
        _combo_assign_gates(output_dir),
        _combo_case_mux(output_dir),
        _full_adder(output_dir),
        _combo_mux_adder(output_dir),
        _latch_infer(output_dir),
        _structural_hierarchy(output_dir),
    ]
