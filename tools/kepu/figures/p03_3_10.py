"""3.10 数字系统设计基础：自顶向下流程、FSM、时序约束与测试结构。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, dot_graph, panel_grid, save, timing

CHAPTERS = ["3.10"]

DOT = r"""
digraph design_flow {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.42;
  fontsize=11;

  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8",
        color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65, fontsize=9];

  subgraph cluster_flow {
    label="自顶向下：从需求到版图";
    color="#BBBBBB";
    style="rounded,dashed";
    fontsize=10;
    margin=10;

    req  [label="需求分析\n功能/性能/约束"];
    sys  [label="系统划分\n确定模块与接口"];
    rtl  [label="RTL 设计\n寄存器 + 组合逻辑"];
    syn  [label="逻辑综合\n门级网表"];
    pnr  [label="布局布线\n物理实现"];
    sta  [label="时序签核\n建立/保持检查"];

    req -> sys -> rtl -> syn -> pnr -> sta;
    sta -> rtl [label="时序不满足\n回改 RTL", style=dashed, color="#D55E00",
                fontcolor="#D55E00", constraint=false];
  }

  subgraph cluster_fsm {
    label="FSM 三件套：状态怎么走、输出怎么来";
    color="#BBBBBB";
    style="rounded,dashed";
    fontsize=10;
    margin=10;

    xin  [label="输入 X", fillcolor="#FDF2E3", color="#E69F00"];
    next [label="次态逻辑\nS' = F(S, X)"];
    reg  [label="状态寄存器\n时钟沿更新", fillcolor="#FDE8D7", color="#D55E00"];
    out  [label="输出逻辑\nMoore: Y = G(S)\nMealy: Y = G(S, X)"];
    yout [label="输出 Y", fillcolor="#E8F6F0", color="#009E73"];

    xin -> next;
    next -> reg;
    reg -> next [style=dashed, color="#0072B2", constraint=false];
    reg -> out;
    xin -> out [style=dashed, color="#E69F00"];
    out -> yout;
  }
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


def _clock_wave(ax, y, x0, x1, first_rise, period, h=0.3, color=PRIMARY, lw=1.6):
    level = y - h
    xs, ys = [x0], [level]
    t = first_rise
    while t <= x1:
        new = y + h if level == y - h else y - h
        xs += [t, t]
        ys += [level, new]
        level = new
        t += period / 2
    xs.append(x1)
    ys.append(level)
    ax.plot(xs, ys, color=color, lw=lw)


def _bus(ax, x0, x1, y, changes, h=0.22, color=PRIMARY, lw=1.5):
    xs = [x0] + list(changes) + [x1]
    for i in range(len(xs) - 1):
        a = xs[i] + (0.08 if i > 0 else 0.0)
        b = xs[i + 1] - (0.08 if i < len(xs) - 2 else 0.0)
        ax.plot([a, b], [y + h, y + h], color=color, lw=lw)
        ax.plot([a, b], [y - h, y - h], color=color, lw=lw)
    for x in changes:
        ax.plot([x - 0.08, x + 0.08], [y + h, y - h], color=color, lw=lw * 0.8)
        ax.plot([x - 0.08, x + 0.08], [y - h, y + h], color=color, lw=lw * 0.8)


def _blank(ax, xlim, ylim, title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)


# ---------------------------------------------------------------------------
# 1.2 自底向上设计
# ---------------------------------------------------------------------------


def _bottomup(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=3.7, height=3.5)
    names = ["系统需求", "系统级划分", "模块级设计", "逻辑级设计", "物理版图"]
    ys = [8.1, 6.5, 4.9, 3.3, 1.7]
    for ax, title, seq, top_down in (
        (ax1, "自顶向下：从需求拆到电路", names, True),
        (ax2, "自底向上：从单元搭到系统", names[::-1], False),
    ):
        _blank(ax, (0, 10), (0, 10), title)
        for y, name in zip(ys, seq):
            fc = "#EAF2F8" if top_down else "#E8F5EE"
            ec = PRIMARY if top_down else GREEN
            _box(ax, 1.1, y - 0.45, 7.8, 0.9, name, fc=fc, ec=ec, fs=9)
        for i in range(4):
            if top_down:
                _arr(ax, (5.0, ys[i] - 0.45), (5.0, ys[i + 1] + 0.45), color=PRIMARY)
            else:
                _arr(ax, (5.0, ys[i + 1] + 0.45), (5.0, ys[i] - 0.45), color=GREEN)
        note = "先定全局架构，再逐层细化" if top_down else "底层单元先验证，再逐层组合"
        ax.text(5.0, 0.55, note, ha="center", fontsize=9, color="#333333")
    return save(fig, "3.10", "design-bottomup", output_dir)


# ---------------------------------------------------------------------------
# 2.2 模块化设计
# ---------------------------------------------------------------------------


def _modular_design(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.0, height=3.6)
    _blank(ax, (0, 10), (0, 8), "模块化：高内聚、低耦合、接口清晰")
    _box(ax, 0.4, 1.1, 9.2, 6.4, "", fc="#F7FBFF", ec=GREY, lw=1.2, rounding=0.18)
    ax.text(0.7, 7.05, "系统（顶层）", fontsize=9, color="#555555")
    for x, name, fc, ec in (
        (0.9, "模块 A\n输入/输出接口", "#EAF2F8", PRIMARY),
        (3.95, "模块 B\n输入/输出接口", "#E8F5EE", GREEN),
        (7.0, "模块 C\n输入/输出接口", "#FFF4E0", ORANGE),
    ):
        _box(ax, x, 4.3, 2.1, 1.9, name, fc=fc, ec=ec, fs=9)
    _arr(ax, (3.0, 5.25), (3.95, 5.25), "接口", color=ORANGE, fs=8, toff=(0.0, 0.14))
    _arr(ax, (6.05, 5.25), (7.0, 5.25), "接口", color=ORANGE, fs=8, toff=(0.0, 0.14))
    ax.text(5.0, 2.8, "高内聚：每个模块只做一件完整的事", ha="center", fontsize=9, color=GREEN)
    ax.text(5.0, 1.9, "低耦合：模块之间只通过定义好的接口通信", ha="center", fontsize=9, color=PRIMARY)
    return save(fig, "3.10", "modular-design", output_dir)


# ---------------------------------------------------------------------------
# 3.1 数据通路
# ---------------------------------------------------------------------------


def _datapath(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.2, height=3.6)
    _blank(ax, (0, 10.5), (0, 9), "数据通路：寄存器、ALU、多路选择器和总线")
    _box(ax, 0.4, 4.4, 2.5, 2.2, "寄存器文件\n存储操作数与结果", fc="#EAF2F8", ec=PRIMARY)
    _box(ax, 3.9, 4.4, 2.2, 2.2, "ALU\n算术 / 逻辑运算", fc="#E8F5EE", ec=GREEN)
    _box(ax, 7.1, 4.4, 2.2, 2.2, "多路选择器\n选择数据源", fc="#FFF4E0", ec=ORANGE)
    _box(ax, 1.1, 1.5, 8.2, 1.0, "总线：数据传输通道", fc="#F2F2F2", ec=GREY)
    _box(ax, 7.1, 7.6, 2.2, 0.9, "外部数据", fc="#FDF2E3", ec=ORANGE, fs=8.5)
    _arr(ax, (2.9, 5.5), (3.9, 5.5), "操作数", color=PRIMARY)
    _arr(ax, (6.1, 5.5), (7.1, 5.5), "运算结果", color=GREEN)
    _arr(ax, (8.2, 7.6), (8.2, 6.6), color=ORANGE)
    _arr(ax, (8.2, 4.4), (8.2, 2.5), "写回 / 输出", color=ORANGE, toff=(0.7, 0.0))
    _arr(ax, (2.0, 2.5), (2.0, 4.4), "读写数据", color=PRIMARY, toff=(0.7, 0.0))
    return save(fig, "3.10", "datapath-block", output_dir)


# ---------------------------------------------------------------------------
# 3.2 控制单元
# ---------------------------------------------------------------------------


def _control_unit(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=3.8, height=3.6)
    # 硬布线
    _blank(ax1, (0, 10), (0, 10), "硬布线控制：组合逻辑直接译码")
    _box(ax1, 1.2, 7.8, 7.6, 1.2, "opcode + 状态标志", fc="#F2F2F2", ec=GREY, fs=9)
    _box(ax1, 1.2, 4.6, 7.6, 1.5, "组合逻辑译码", fc="#EAF2F8", ec=PRIMARY)
    _box(ax1, 1.2, 1.5, 7.6, 1.5, "控制信号\n写使能 / 多路选择 / ALU 操作", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _arr(ax1, (5.0, 7.8), (5.0, 6.1), color=PRIMARY)
    _arr(ax1, (5.0, 4.6), (5.0, 3.0), color=ORANGE)
    ax1.text(5.0, 0.6, "速度快；改指令就要改电路", ha="center", fontsize=8.5, color="#555555")
    # 微程序
    _blank(ax2, (0, 10), (0, 10), "微程序控制：ROM 存微指令序列")
    _box(ax2, 1.0, 8.1, 8.0, 1.0, "opcode", fc="#F2F2F2", ec=GREY, fs=9)
    _box(ax2, 1.0, 6.3, 8.0, 1.0, "微地址", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _box(ax2, 1.0, 4.3, 8.0, 1.2, "ROM 微指令表", fc="#E8F5EE", ec=GREEN, fs=9)
    _box(ax2, 1.0, 2.3, 8.0, 1.2, "微指令寄存器", fc="#FFF4E0", ec=ORANGE, fs=9)
    _box(ax2, 1.0, 0.4, 8.0, 1.1, "控制信号", fc="#FDE8D7", ec=SECONDARY, fs=9)
    for y0, y1 in ((8.1, 7.3), (6.3, 5.5), (4.3, 3.5), (2.3, 1.5)):
        _arr(ax2, (5.0, y0), (5.0, y1), color=PRIMARY)
    return save(fig, "3.10", "control-unit", output_dir)


# ---------------------------------------------------------------------------
# 3.3 数据通路与控制单元的交互
# ---------------------------------------------------------------------------


def _datapath_control(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.2, height=3.6)
    _blank(ax, (0, 10), (0, 9), "控制单元与数据通路：控制信号下行、状态标志上行")
    _box(ax, 1.5, 6.2, 7.0, 1.6, "控制单元（这一拍让谁动）", fc="#FFF4E0", ec=ORANGE, fs=10)
    _box(ax, 1.5, 1.4, 7.0, 2.2, "数据通路（算和搬）\n寄存器文件 / ALU / 多路选择器", fc="#EAF2F8", ec=PRIMARY, fs=10)
    _box(ax, 0.2, 7.4, 1.1, 1.0, "opcode", fc="#F2F2F2", ec=GREY, fs=8)
    _arr(ax, (1.3, 7.9), (1.5, 7.4), color=GREY)
    _box(ax, 8.6, 2.2, 1.3, 1.0, "数据\n输入/输出", fc="#F2F2F2", ec=GREY, fs=8)
    _arr(ax, (8.5, 2.7), (8.6, 2.7), color=GREY)
    _arr(ax, (3.1, 6.2), (3.1, 3.6), "控制信号\n读 / 写 / 选择 / ALU 操作", color=ORANGE, fs=8.5, toff=(-1.55, 0.0))
    _arr(ax, (6.9, 3.6), (6.9, 6.2), "状态标志\n零 / 进位 / 溢出", color=GREEN, fs=8.5, toff=(1.5, 0.0))
    return save(fig, "3.10", "datapath-control", output_dir)


# ---------------------------------------------------------------------------
# 4.3 Moore 与 Mealy 比较
# ---------------------------------------------------------------------------


def _moore_mealy_fsm(output_dir: Path | None) -> Path:
    nodes = [
        ("m0", "S0\nY=0", {"fillcolor": "#EAF2F8"}),
        ("m1", "S1\nY=0", {"fillcolor": "#EAF2F8"}),
        ("m2", "S2\nY=1", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("e0", "A\nY=0", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("e1", "B\nY=0", {"fillcolor": "#FFF4E0", "color": ORANGE}),
    ]
    edges = [
        ("m0", "m1", "X=1"), ("m0", "m0", "X=0"),
        ("m1", "m2", "X=0"), ("m1", "m1", "X=1"),
        ("m2", "m1", "X=1"), ("m2", "m0", "X=0"),
        ("e0", "e1", "1/0"), ("e0", "e0", "0/0"),
        ("e1", "e0", "0/1"), ("e1", "e1", "1/0"),
        ("m2", "e0", "", {"style": "invis"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": "0.45", "ranksep": "0.55", "newrank": "true"},
        node_attrs={"fontsize": "10"},
        edge_attrs={"fontsize": "9"},
        clusters=[
            ("moore", ["m0", "m1", "m2"], "Moore：输出只看当前状态（Y 写在状态里，多一个状态）"),
            ("mealy", ["e0", "e1"], "Mealy：输出看状态+输入（边标 输入/输出，少一个状态）"),
        ],
    )
    return save_dot(src, "3.10", "moore-mealy-fsm", output_dir)


def _moore_mealy_timing(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.2, height=3.2)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 7, "period": 2},
        {"name": "X", "kind": "levels", "levels": [(0, 2, 1), (2, 4, 0), (4, 7, 1)]},
        {"name": "Moore Y", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1), (5, 7, 0)], "color": PRIMARY},
        {"name": "Mealy Y", "kind": "levels", "levels": [(0, 2, 0), (2, 3, 1), (3, 7, 0)], "color": SECONDARY},
    ]
    timing(ax, rows, marks=[(2, "X=0 到达"), (3, "时钟沿采样")])
    ax.set_ylim(-4.4, 1.05)
    ax.set_title("同一序列检测器：Mealy 在 X=0 到达当拍就输出，Moore 等时钟沿进 S2 才输出", fontsize=9.5)
    ax.annotate("Mealy 在 X=0 到达当拍就变高（早一拍）", xy=(2.5, -2.64), xytext=(2.4, -3.95),
                fontsize=8.5, color=SECONDARY, ha="left",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("Moore 等时钟沿进 S2 才变高", xy=(4.0, -1.64), xytext=(4.2, -2.9),
                fontsize=8.5, color=PRIMARY, ha="left",
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    return save(fig, "3.10", "moore-mealy-timing", output_dir)


# ---------------------------------------------------------------------------
# 4.4 ASM 图
# ---------------------------------------------------------------------------


def _asm_chart(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=9.2, height=4.0)
    _blank(ax, (0, 10.4), (0, 10), "ASM 图：状态框 + 判断框 + 条件输出框")
    # 左：符号说明
    ax.text(2.2, 9.45, "三种符号", ha="center", fontsize=9.5, color="#333333")
    _box(ax, 0.4, 7.7, 3.6, 1.3, "状态框\n状态名 / 该状态输出", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    ax.add_patch(mp.Polygon([[2.2, 6.9], [3.9, 5.95], [2.2, 5.0], [0.5, 5.95]], closed=True,
                            facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
    ax.text(2.2, 5.95, "判断框\n条件?", ha="center", va="center", fontsize=8.5)
    _box(ax, 0.4, 2.2, 3.6, 1.3, "条件输出框\n路径上的输出", fc="#E8F5EE", ec=GREEN, fs=8.5, rounding=0.35)
    ax.text(2.2, 0.8, "圆角矩形只挂在转移路径上，\n不是独立状态", ha="center", fontsize=8, color="#555555")
    # 右：示例
    ax.text(7.3, 9.45, "示例：交通灯 S0 的转移", ha="center", fontsize=9.5, color="#333333")
    _box(ax, 5.4, 7.7, 2.6, 1.2, "S0\n主绿 / 支红", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    ax.add_patch(mp.Polygon([[6.7, 7.0], [8.2, 6.1], [6.7, 5.2], [5.2, 6.1]], closed=True,
                            facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
    ax.text(6.7, 6.1, "count=0?", ha="center", va="center", fontsize=8.5)
    _arr(ax, (6.7, 7.7), (6.7, 7.0), color=PRIMARY)
    _arr(ax, (5.2, 6.1), (5.4, 8.3), "否：保持 S0", color=GREY, fs=8, toff=(-1.25, 0.0))
    _arr(ax, (8.2, 6.1), (8.7, 6.1), "是", color=GREEN, fs=8, toff=(0.0, 0.1))
    _box(ax, 8.7, 5.5, 1.5, 1.2, "重装=5", fc="#E8F5EE", ec=GREEN, fs=8.5, rounding=0.35)
    _arr(ax, (9.45, 5.5), (9.45, 4.4), color=GREEN)
    _box(ax, 8.4, 3.2, 2.0, 1.2, "S1\n主黄 / 支红", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    return save(fig, "3.10", "asm-chart", output_dir)


# ---------------------------------------------------------------------------
# 4.5 FSM 分解
# ---------------------------------------------------------------------------


def _fsm_factoring(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6)
    _blank(ax1, (0, 10), (0, 10), "未分解：1 个 FSM，3 x 2 = 6 个状态")
    for r in range(2):
        for c in range(3):
            x, y = 1.4 + c * 2.8, 6.4 - r * 3.0
            ax1.add_patch(mp.Circle((x, y), 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
            ax1.text(x, y, f"A{c}B{r}", ha="center", va="center", fontsize=8.5)
    ax1.text(5.0, 1.2, "状态表大、修改困难、多人协作冲突", ha="center", fontsize=8.5, color="#555555")
    # 分解后
    _blank(ax2, (0, 10), (0, 10), "分解后：FSM A（3 状态）+ FSM B（2 状态）")
    ax2.text(5.0, 8.9, "FSM A：3 个状态", ha="center", fontsize=9, color=PRIMARY)
    for i, x in enumerate((1.8, 4.2, 6.6)):
        ax2.add_patch(mp.Circle((x, 7.4), 0.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax2.text(x, 7.4, f"A{i}", ha="center", va="center", fontsize=8.5)
    _arr(ax2, (2.5, 7.4), (3.5, 7.4), color=PRIMARY)
    _arr(ax2, (4.9, 7.4), (5.9, 7.4), color=PRIMARY)
    ax2.plot([6.6, 6.6, 1.8], [8.1, 8.25, 8.25], color=PRIMARY, lw=1.4)
    _arr(ax2, (1.8, 8.25), (1.8, 8.1), color=PRIMARY)
    ax2.text(5.0, 4.9, "FSM B：2 个状态", ha="center", fontsize=9, color=GREEN)
    for x, name in ((2.4, "B0"), (6.6, "B1")):
        ax2.add_patch(mp.Circle((x, 3.4), 0.7, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
        ax2.text(x, 3.4, name, ha="center", va="center", fontsize=8.5)
    _arr(ax2, (3.1, 3.65), (5.9, 3.65), "启动", color=ORANGE, fs=8)
    _arr(ax2, (5.9, 3.05), (3.1, 3.05), "完成", color=ORANGE, fs=8, toff=(0.0, -0.38))
    ax2.text(5.0, 1.2, "两个小 FSM 用握手信号通信，状态表各自变小", ha="center", fontsize=8.5, color="#555555")
    return save(fig, "3.10", "fsm-factoring", output_dir)


# ---------------------------------------------------------------------------
# 5.1 同步时序电路组成规则
# ---------------------------------------------------------------------------


def _sync_circuit(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.2, height=3.8)
    _blank(ax, (0, 10), (0, 9), "同步电路：寄存器夹着组合逻辑，环路必须经过寄存器，时钟统一")
    _box(ax, 1.3, 5.0, 2.2, 1.8, "寄存器 FF1", fc="#FDE8D7", ec=SECONDARY)
    _box(ax, 4.0, 5.1, 2.2, 1.6, "组合逻辑", fc="#EAF2F8", ec=PRIMARY)
    _box(ax, 6.8, 5.0, 2.2, 1.8, "寄存器 FF2", fc="#FDE8D7", ec=SECONDARY)
    _arr(ax, (3.5, 5.9), (4.0, 5.9), color=PRIMARY)
    _arr(ax, (6.2, 5.9), (6.8, 5.9), color=PRIMARY)
    ax.text(5.0, 7.25, "组合逻辑只夹在寄存器之间", ha="center", fontsize=8.5, color=PRIMARY)
    ax.plot([7.9, 7.9, 2.4], [6.8, 8.1, 8.1], color=ORANGE, lw=1.5)
    _arr(ax, (2.4, 8.1), (2.4, 6.8), color=ORANGE)
    ax.text(5.0, 8.4, "反馈环路也经过寄存器", ha="center", fontsize=8.5, color=ORANGE)
    ax.plot([0.8, 9.2], [2.2, 2.2], color=PRIMARY, lw=1.6)
    ax.text(5.0, 1.55, "同一时钟 CLK：所有寄存器共用", ha="center", fontsize=9, color=PRIMARY)
    _arr(ax, (2.4, 2.2), (2.4, 5.0), color=PRIMARY)
    _arr(ax, (7.9, 2.2), (7.9, 5.0), color=PRIMARY)
    return save(fig, "3.10", "sync-circuit", output_dir)


# ---------------------------------------------------------------------------
# 6.1 建立时间与保持时间窗口
# ---------------------------------------------------------------------------


def _setup_hold(output_dir: Path | None) -> Path:
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    for ax, ok in ((ax1, True), (ax2, False)):
        _blank(ax, (0, 8), (0, 5.4), "正常：数据在窗口内保持不变" if ok else "违反：数据在建立窗口内变化")
        _clock_wave(ax, 4.4, 0, 8, first_rise=3, period=4)
        ax.text(-0.15, 4.4, "CLK", ha="right", va="center", fontsize=9, color=PRIMARY)
        ax.axvline(3, color=GREY, ls="--", lw=1.0)
        ax.axvspan(2.4, 3.0, color="#FDE8D7", alpha=0.8, lw=0)
        ax.axvspan(3.0, 3.6, color="#EAF2F8", alpha=0.8, lw=0)
        ax.text(2.65, 3.25, "$t_{setup}$", ha="center", fontsize=9, color=SECONDARY)
        ax.text(3.35, 3.75, "$t_{hold}$", ha="center", fontsize=9, color=PRIMARY)
        if ok:
            _bus(ax, 0, 8, 2.5, [1.8, 5.4])
            ax.text(3.6, 2.9, "D 稳定", ha="center", fontsize=8.5, color=PRIMARY)
            ax.text(4.0, 0.9, "数据在整个窗口内不变\n采样结果确定", ha="center", fontsize=8.5, color=GREEN)
        else:
            _bus(ax, 0, 8, 2.5, [2.75, 5.4])
            ax.annotate("数据在建立窗口内变化", xy=(2.75, 2.5), xytext=(4.3, 1.9),
                        fontsize=8.5, color=SECONDARY,
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
            ax.add_patch(mp.Rectangle((3.0, 0.5), 1.4, 0.7,
                                      facecolor="#E0E0E0", edgecolor=GREY, lw=0.8))
            ax.text(3.7, 0.85, "Q 可能亚稳态", ha="center", va="center", fontsize=8, color="#333333")
        ax.text(-0.15, 2.5, "DATA", ha="right", va="center", fontsize=9, color=PRIMARY)
        ax.set_xlabel("时间")
    return save(fig, "3.10", "setup-hold-window", output_dir)


# ---------------------------------------------------------------------------
# 6.2 传播延迟与污染延迟
# ---------------------------------------------------------------------------


def _prop_contam(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=7.8, height=3.4)
    _blank(ax, (0, 6), (0, 5.6), "传播延迟 t_pd 与污染延迟 t_cd：最长路径与最短路径")
    # 输入
    ax.plot([0, 1, 1, 6], [3.8, 3.8, 4.4, 4.4], color=PRIMARY, lw=1.8)
    ax.text(-0.1, 4.1, "输入", ha="right", va="center", fontsize=9, color=PRIMARY)
    # 输出：快路径在 1.6 开始变，慢路径在 3.0 稳定
    ax.plot([0, 1.6, 1.6, 6], [1.4, 1.4, 2.0, 2.0], color=GREEN, lw=1.8)
    ax.plot([0, 3.0, 3.0, 6], [1.4, 1.4, 2.0, 2.0], color=ORANGE, lw=1.8, ls="--")
    ax.text(-0.1, 1.7, "输出", ha="right", va="center", fontsize=9, color=PRIMARY)
    ax.axvspan(1.6, 3.0, color="#F2F2F2", alpha=0.9, lw=0)
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.text(1.6, 2.35, "$t_{cd}$：最早开始变（短路径）", ha="left", fontsize=9, color=GREEN)
    ax.text(3.0, 0.75, "$t_{pd}$：最晚稳定（关键路径）", ha="left", fontsize=9, color=ORANGE)
    ax.text(2.3, 2.9, "输出可能处于不确定区", ha="center", fontsize=8.5, color="#555555")
    ax.annotate("", xy=(1, 3.6), xytext=(1, 2.1), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax.set_xlabel("时间")
    return save(fig, "3.10", "prop-contam-delay", output_dir)


# ---------------------------------------------------------------------------
# 6.4 保持时间约束
# ---------------------------------------------------------------------------


def _hold_constraint(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    for ax, cd, title in (
        (ax1, 35, "满足：25 + 35 = 60 ps > 50 ps"),
        (ax2, 20, "违例：25 + 20 = 45 ps < 50 ps"),
    ):
        _blank(ax, (0, 85), (0, 4.6), title)
        ax.axvspan(0, 50, color="#FDE8D7", alpha=0.8, lw=0)
        ax.text(25, 3.6, "$t_{hold}$ = 50 ps 保持窗口", ha="center", fontsize=8.5, color=SECONDARY)
        ax.plot([0, 0], [0.5, 2.6], color=PRIMARY, lw=1.5)
        ax.text(0, 0.2, "时钟沿", ha="center", fontsize=8.5, color=PRIMARY)
        ax.barh(2.0, 25, left=0, height=0.55, color=PRIMARY, alpha=0.75)
        ax.barh(2.0, cd, left=25, height=0.55, color=ORANGE, alpha=0.75)
        ax.text(12.5, 2.65, "$t_{ccq}$=25", ha="center", fontsize=8, color=PRIMARY)
        ax.text(25 + cd / 2, 2.65, "$t_{cd}$=%d" % cd, ha="center", fontsize=8, color=ORANGE)
        ax.plot([25 + cd, 25 + cd], [0.5, 2.6], color=GREEN if cd > 25 else SECONDARY, lw=1.4)
        if cd > 25:
            ax.text(25 + cd, 0.2, "最早到达 60 ps", ha="center", fontsize=8.5, color=GREEN)
            ax.text(42.5, 1.0, "到达晚于 50 ps -> 满足", ha="center", fontsize=8.5, color=GREEN)
        else:
            ax.text(25 + cd, 0.2, "45 ps", ha="center", fontsize=8.5, color=SECONDARY)
            ax.text(62, 0.55, "到达落在保持窗口内 -> 违例", ha="center", fontsize=8.5, color=SECONDARY)
            ax.plot([45, 60], [2.0, 2.0], color=GREY, ls="--", lw=1.2)
            ax.text(53, 1.35, "加缓冲器 +15 ps", ha="center", fontsize=8, color="#555555")
    return save(fig, "3.10", "hold-constraint", output_dir)


# ---------------------------------------------------------------------------
# 6.5 时钟偏移
# ---------------------------------------------------------------------------


def _clock_skew(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    for ax, cap_edge, title in (
        (ax1, 1.5, "正 skew：捕获时钟晚到"),
        (ax2, 0.5, "负 skew：捕获时钟早到"),
    ):
        _blank(ax, (0, 6), (0, 5.8), title)
        _clock_wave(ax, 4.9, 0, 6, first_rise=1.0, period=4, color=PRIMARY)
        _clock_wave(ax, 3.9, 0, 6, first_rise=cap_edge, period=4, color=SECONDARY)
        ax.text(-0.12, 4.9, "CLK1 发射", ha="right", va="center", fontsize=8, color=PRIMARY)
        ax.text(-0.12, 3.9, "CLK2 捕获", ha="right", va="center", fontsize=8, color=SECONDARY)
        ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
        ax.axvline(cap_edge, color=SECONDARY, ls="--", lw=1.0)
        # 数据最早在发射沿后 0.5 变化
        ax.plot([0, 1.5, 1.5, 6], [2.2, 2.2, 2.7, 2.7], color=PRIMARY, lw=1.6)
        ax.text(-0.12, 2.45, "数据最早变化", ha="right", va="center", fontsize=8, color=PRIMARY)
        next_cap = cap_edge + 4
        ax.axvspan(next_cap - 0.4, next_cap, color="#FDE8D7", alpha=0.9, lw=0)
        ax.axvspan(cap_edge, cap_edge + 0.3, color="#EAF2F8", alpha=0.9, lw=0)
        ax.text(next_cap - 0.2, 1.55, "建立窗口", ha="center", fontsize=8, color=SECONDARY)
        ax.text(cap_edge + 0.15, 1.55, "保持窗口", ha="center", fontsize=8, color=PRIMARY)
        ax.annotate("", xy=(cap_edge, 3.35), xytext=(1.0, 3.35),
                    arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
        ax.text((1.0 + cap_edge) / 2, 3.45, "skew", ha="center", fontsize=8.5, color=ORANGE)
        if cap_edge > 1.0:
            ax.text(3.0, 0.65, "建立窗口右移 -> 建立裕量增加\n保持窗口右移 -> 保持裕量减少（更易违例）",
                    ha="center", fontsize=8.2, color="#333333")
        else:
            ax.text(3.0, 0.65, "建立窗口左移 -> 建立裕量减少（更易违例）\n保持窗口左移 -> 保持裕量增加",
                    ha="center", fontsize=8.2, color="#333333")
    return save(fig, "3.10", "clock-skew", output_dir)


# ---------------------------------------------------------------------------
# 7.1 二进制编码
# ---------------------------------------------------------------------------


def _binary_encoding(output_dir: Path | None) -> Path:
    import numpy as np

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    ms = np.arange(2, 17)
    ns = np.ceil(np.log2(ms)).astype(int)
    ax1.bar(ms, ns, color=PRIMARY, alpha=0.7, width=0.75)
    for m, n in ((4, 2), (8, 3), (16, 4)):
        ax1.plot([m], [n], "o", color=SECONDARY, ms=5)
        ax1.text(m, n + 0.18, f"M={m} -> n={n}", ha="center", fontsize=8, color=SECONDARY)
    ax1.set_xlim(1.2, 17)
    ax1.set_xticks([2, 4, 6, 8, 10, 12, 14, 16])
    ax1.set_ylim(0, 5.2)
    ax1.set_xlabel("状态数 M")
    ax1.set_ylabel("触发器数 n")
    ax1.grid(True, axis="y", ls="--")
    ax1.set_title("$n=\\lceil\\log_2 M\\rceil$：用最少的触发器", fontsize=10)
    rows = [
        {"name": "B1", "kind": "levels", "levels": [(0, 2, 0), (2, 6, 1)]},
        {"name": "B0", "kind": "levels", "levels": [(0, 2.3, 1), (2.3, 6, 0)]},
        {"name": "译码 11", "kind": "levels", "levels": [(0, 2, 0), (2, 2.3, 1), (2.3, 6, 0)], "color": SECONDARY},
    ]
    timing(ax2, rows)
    ax2.set_ylim(-3.2, 0.8)
    ax2.text(2.15, -2.65, "两位不同时翻转，译码 11 出现毛刺", ha="center", fontsize=8, color=SECONDARY)
    ax2.set_title("01 -> 10：两位不同时变，译码输出出现毛刺", fontsize=9.5)
    return save(fig, "3.10", "binary-encoding", output_dir)


# ---------------------------------------------------------------------------
# 7.2 格雷码
# ---------------------------------------------------------------------------


def _gray_code(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    _blank(ax1, (0, 10), (0, 10), "二进制与格雷码：每次跳变改几位")
    bin_codes = ["00", "01", "10", "11"]
    gray_codes = ["00", "01", "11", "10"]
    for row, (label, codes, counts, color) in enumerate((
        ("二进制", bin_codes, [0, 1, 2, 1], SECONDARY),
        ("格雷码", gray_codes, [0, 1, 1, 1], GREEN),
    )):
        y = 6.4 - row * 3.2
        ax1.text(0.2, y + 0.45, label, fontsize=9, color=color)
        for i, code in enumerate(codes):
            _box(ax1, 1.8 + i * 1.8, y - 0.35, 1.2, 0.8, code, fc="#F7FBFF", ec=color, fs=9)
            if i < 3:
                _arr(ax1, (3.05 + i * 1.8, y + 0.05), (3.75 + i * 1.8, y + 0.05), color=color)
                ax1.text(3.4 + i * 1.8, y + 0.25, f"{counts[i + 1]}位", ha="center", fontsize=7.5, color=color)
    ax1.text(5.0, 1.2, "二进制 01 -> 10 两位同时翻转；\n格雷码相邻状态只变一位", ha="center", fontsize=8.2, color="#333333")
    g_levels = [
        [(0, 4, 0), (4, 8, 1)],
        [(0, 2, 0), (2, 6, 1), (6, 8, 0)],
        [(0, 1, 0), (1, 3, 1), (3, 5, 0), (5, 7, 1), (7, 8, 0)],
    ]
    rows = [{"name": f"G{k}", "kind": "levels", "levels": g_levels[2 - k], "color": PRIMARY}
            for k in range(3)]
    timing(ax2, rows, t_max=8, marks=[(1, ""), (2, ""), (3, ""), (4, ""), (5, ""), (6, ""), (7, "")])
    ax2.set_xlabel("状态序号")
    ax2.set_title("3 位格雷码 000 -> 001 -> 011 -> 010 -> 110 -> 111 -> 101 -> 100", fontsize=8.5)
    return save(fig, "3.10", "gray-code", output_dir)


# ---------------------------------------------------------------------------
# 7.3 独热码
# ---------------------------------------------------------------------------


def _one_hot(output_dir: Path | None) -> Path:
    import numpy as np

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    _blank(ax1, (0, 10), (0, 10), "同一组 4 个状态：二进制 2 位 vs 独热码 4 位")
    bin_rows = ["00", "01", "10", "11"]
    oh_rows = ["1000", "0100", "0010", "0001"]
    for i in range(4):
        y = 7.4 - i * 1.6
        ax1.text(0.3, y + 0.35, f"S{i}", fontsize=8.5, color="#333333")
        _box(ax1, 1.2, y, 1.4, 0.7, bin_rows[i], fc="#EAF2F8", ec=PRIMARY, fs=8.5)
        _box(ax1, 3.6, y, 2.8, 0.7, oh_rows[i], fc="#E8F5EE", ec=GREEN, fs=8.5)
        ax1.text(6.9, y + 0.35, "直接取第 %d 位" % i, fontsize=7.5, color=GREEN, va="center")
    ax1.text(1.9, 8.9, "二进制（需译码）", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(5.0, 8.9, "独热码（n = M）", ha="center", fontsize=8, color=GREEN)
    ax1.text(5.0, 0.7, "独热码译码简单、速度快；触发器多", ha="center", fontsize=8.2, color="#333333")
    ms = np.array([4, 8, 16])
    binary = np.ceil(np.log2(ms)).astype(int)
    x = np.arange(len(ms))
    ax2.bar(x - 0.18, binary, width=0.36, color=PRIMARY, alpha=0.75, label="二进制 n=ceil(log2 M)")
    ax2.bar(x + 0.18, ms, width=0.36, color=GREEN, alpha=0.75, label="独热码 n=M")
    for i, (b, m) in enumerate(zip(binary, ms)):
        ax2.text(i - 0.18, b + 0.4, str(b), ha="center", fontsize=8, color=PRIMARY)
        ax2.text(i + 0.18, m + 0.4, str(m), ha="center", fontsize=8, color=GREEN)
    ax2.set_xticks(x, ["M=4", "M=8", "M=16"])
    ax2.set_ylabel("触发器数")
    ax2.set_ylim(0, 19)
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax2.set_title("独热码适合状态数较少（M < 16）", fontsize=10)
    return save(fig, "3.10", "one-hot", output_dir)


# ---------------------------------------------------------------------------
# 8.1 交通灯控制器
# ---------------------------------------------------------------------------


def _traffic_fsm(output_dir: Path | None) -> Path:
    nodes = [
        ("s0", "S0\n主绿 / 支红\n30 s", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("s1", "S1\n主黄 / 支红\n5 s", {"fillcolor": "#FFF6D6", "color": ORANGE}),
        ("s2", "S2\n主红 / 支绿\n20 s", {"fillcolor": "#FDE8D7", "color": SECONDARY}),
        ("s3", "S3\n主红 / 支黄\n5 s", {"fillcolor": "#FFF6D6", "color": ORANGE}),
    ]
    edges = [
        ("s0", "s1", "count=0"), ("s1", "s2", "count=0"),
        ("s2", "s3", "count=0"), ("s3", "s0", "count=0"),
        ("s0", "s0", "count>0 保持"),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"label": "交通灯状态机：计数器减到 0 才转移，进入新状态时重装计时值",
                     "labelloc": "t", "fontsize": "11", "nodesep": "0.4", "ranksep": "0.55"},
        node_attrs={"fontsize": "10"},
        edge_attrs={"fontsize": "9"},
    )
    return save_dot(src, "3.10", "traffic-fsm", output_dir)


# ---------------------------------------------------------------------------
# 8.1 走一遍：交通灯从 S0 走到 S1
# ---------------------------------------------------------------------------


def _traffic_walk(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.6)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 14, "period": 2},
        {"name": "状态", "kind": "levels", "levels": [(0, 9, 0), (9, 14, 1)]},
    ]
    timing(ax, rows, marks=[(7, ""), (9, "")])
    ax.set_ylim(-3.3, 1.15)
    ax.annotate("count=0 的那一拍：本拍结束的时钟沿进 S1，并重装 5",
                xy=(9, 0.36), xytext=(3.6, 0.82), fontsize=8.2, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(4.5, -1.6, "S0（主绿 / 支红）", ha="center", fontsize=8, color=PRIMARY)
    ax.text(11.5, -1.6, "S1（主黄 / 支红）", ha="center", fontsize=8, color=PRIMARY)
    ax.text(-0.04, -2.1, "计数器", ha="right", va="center", fontsize=9, transform=ax.get_yaxis_transform())
    vals = [(2.0, "3"), (4.0, "2"), (6.0, "1"), (8.0, "0"), (10.0, "5"), (12.0, "4")]
    for x, v in vals:
        ec = SECONDARY if v == "0" else (GREEN if v == "5" else GREY)
        fc = "#FDE8D7" if v == "0" else ("#E8F5EE" if v == "5" else "#F7FBFF")
        _box(ax, x - 0.8, -2.55, 1.6, 0.85, v, fc=fc, ec=ec, fs=10)
    ax.text(8.0, -2.95, "减到 0", ha="center", fontsize=8, color=SECONDARY)
    ax.text(10.0, -2.95, "重装 5", ha="center", fontsize=8, color=GREEN)
    ax.set_title("走一遍：S0 计数器逐拍递减，count=0 后下一时钟沿进入 S1 并重装 5", fontsize=9.5)
    return save(fig, "3.10", "traffic-walkthrough", output_dir)


# ---------------------------------------------------------------------------
# 8.2 UART 帧格式
# ---------------------------------------------------------------------------


def _uart_frame(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    data_bits = [1, 0, 1, 0, 1, 0, 1, 0]
    levels = [(0, 1, 1), (1, 2, 0)]
    for i, bit in enumerate(data_bits):
        levels.append((2 + i, 3 + i, bit))
    levels += [(10, 11, 0), (11, 12, 1), (12, 13, 1)]
    rows = [
        {"name": "TX", "kind": "levels", "levels": levels},
        {"name": "RX 采样", "kind": "levels", "levels": [(0, 13, 0)], "color": "white"},
    ]
    timing(
        ax, rows, t_max=13,
        phases=[
            (1, 2, "起始位"), (2, 10, "数据位 8 位（LSB 先）"),
            (10, 11, "校验位"), (11, 12, "停止位"),
        ],
    )
    for c in [1.5] + [2.5 + i for i in range(8)] + [10.5, 11.5]:
        ax.plot([c], [-1.0], "o", color=ORANGE, ms=5)
    ax.text(0.3, -1.6, "位中心采样", fontsize=8, color=ORANGE)
    ax.set_xlabel("时间（以 1 位时间为单位）")
    ax.set_title("UART 帧：空闲高 -> 起始位 0 -> 8 位数据（LSB 先）-> 校验位 -> 停止位 1", fontsize=9.5)
    return save(fig, "3.10", "uart-frame", output_dir)


# ---------------------------------------------------------------------------
# 8.3 数字频率计
# ---------------------------------------------------------------------------


def _freq_counter(output_dir: Path | None) -> Path:
    fig, (ax,) = panel_grid(1, width=8.4, height=3.4)
    pulses = []
    t = 0.2
    while t < 5:
        pulses.append((round(t, 2), round(t + 0.2, 2), 1))
        pulses.append((round(t + 0.2, 2), round(t + 0.5, 2), 0))
        t += 0.5
    pulses.append((4.7, 5.0, 0))
    rows = [
        {"name": "闸门", "kind": "levels", "levels": [(0, 1, 0), (1, 4, 1), (4, 5, 0)], "color": ORANGE},
        {"name": "输入脉冲", "kind": "levels", "levels": pulses, "color": PRIMARY},
    ]
    timing(ax, rows, marks=[(1, "闸门开"), (4, "闸门关")])
    ax.set_ylim(-3.3, 1.0)
    ax.text(-0.04, -2.1, "计数", ha="right", va="center", fontsize=9, transform=ax.get_yaxis_transform())
    centers = [1.3, 1.8, 2.3, 2.8, 3.3, 3.8]
    for i, x in enumerate(centers):
        _box(ax, x - 0.2, -2.45, 0.4, 0.7, str(i + 1), fc="#E8F5EE", ec=GREEN, fs=8.5)
    ax.text(2.5, -2.95, "闸门内共数到 N = 6 个脉冲", ha="center", fontsize=8.5, color=GREEN)
    ax.text(2.5, 0.8, "闸门时间 $T_{gate}$ = 1 s", ha="center", fontsize=8.5, color=ORANGE)
    ax.set_xlabel("时间 (s)")
    ax.set_title("数字频率计：固定闸门时间内计数，f = N / T_gate = 6 Hz", fontsize=9.5)
    return save(fig, "3.10", "freq-counter", output_dir)


# ---------------------------------------------------------------------------
# 9.2 扫描链
# ---------------------------------------------------------------------------


def _scan_chain(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    _blank(ax1, (0, 10), (0, 9), "扫描触发器链：MUX 在 D 与 SD 之间切换")
    for x0 in (0.4, 4.9):
        _box(ax1, x0, 5.0, 1.3, 1.3, "MUX\nD / SD", fc="#FFF4E0", ec=ORANGE, fs=8)
        _box(ax1, x0 + 1.7, 5.0, 1.3, 1.3, "DFF", fc="#FDE8D7", ec=SECONDARY, fs=8.5)
        _arr(ax1, (x0 + 1.3, 5.65), (x0 + 1.7, 5.65), color=PRIMARY)
        _arr(ax1, (x0, 6.7), (x0 + 0.4, 6.1), "D", color=PRIMARY, fs=7.5, toff=(-0.45, 0.35))
        _arr(ax1, (x0, 4.2), (x0 + 0.4, 5.2), "SD", color=GREEN, fs=7.5, toff=(-0.5, -0.75))
    _arr(ax1, (3.4, 5.65), (4.9, 5.65), "Q -> SD", color=GREEN, fs=7.5, toff=(0.0, 0.3))
    _arr(ax1, (8.0, 5.65), (9.4, 5.65), "SO", color=PRIMARY, fs=8, toff=(0.0, 0.1))
    ax1.plot([0.9, 8.8], [3.7, 3.7], color=ORANGE, lw=1.4)
    ax1.text(4.8, 3.1, "SE（扫描使能）", ha="center", fontsize=8, color=ORANGE)
    _arr(ax1, (1.05, 3.7), (1.05, 5.0), color=ORANGE)
    _arr(ax1, (5.55, 3.7), (5.55, 5.0), color=ORANGE)
    ax1.plot([2.05, 7.05], [2.5, 2.5], color=PRIMARY, lw=1.4)
    ax1.text(4.55, 2.0, "CLK", ha="center", fontsize=8, color=PRIMARY)
    _arr(ax1, (2.05, 2.5), (2.05, 5.0), color=PRIMARY)
    _arr(ax1, (7.05, 2.5), (7.05, 5.0), color=PRIMARY)
    # 右：三步流程
    rows = [
        {"name": "SE", "kind": "levels", "levels": [(0, 3, 1), (3, 4, 0), (4, 7, 1)], "color": ORANGE},
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 7, "period": 1},
    ]
    timing(
        ax2, rows, t_max=7,
        phases=[(0, 3, "1. 移入"), (3, 4, "2. 捕获"), (4, 7, "3. 移出")],
        marks=[(3, ""), (4, "")],
    )
    ax2.set_title("测试三步：移入向量 -> 捕获响应 -> 移出比较", fontsize=9.5)
    return save(fig, "3.10", "scan-chain", output_dir)


# ---------------------------------------------------------------------------
# 9.4 内建自测试（BIST）
# ---------------------------------------------------------------------------


def _bist(output_dir: Path | None) -> Path:
    nodes = [
        ("tpg", "测试向量生成器 TPG\n（如 LFSR）", {"fillcolor": "#EAF2F8"}),
        ("cut", "被测电路 CUT", {"fillcolor": "#F2F2F2", "color": GREY}),
        ("ora", "输出响应分析器 ORA\n（如 MISR）", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("ctrl", "BIST 控制器", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("res", "通过 / 失败", {"fillcolor": "#FDE8D7", "color": SECONDARY}),
    ]
    edges = [
        ("tpg", "cut", "测试向量"),
        ("cut", "ora", "响应"),
        ("ora", "res", "比较"),
        ("ctrl", "tpg", "启动 / 步进", {"style": "dashed", "color": "#E69F00", "constraint": "false"}),
        ("ctrl", "ora", "期望值", {"style": "dashed", "color": "#E69F00", "constraint": "false"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": "0.4", "ranksep": "0.5"},
        node_attrs={"fontsize": "10"},
        edge_attrs={"fontsize": "9"},
        clusters=[("bist", ["tpg", "cut", "ora", "ctrl"], "芯片内部：BIST 自测试电路")],
    )
    return save_dot(src, "3.10", "bist-structure", output_dir)


# ---------------------------------------------------------------------------
# 9.5 测试覆盖率
# ---------------------------------------------------------------------------


def _test_coverage(output_dir: Path | None) -> Path:
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    _blank(ax1, (0, 10), (0, 10), "常见故障模型")
    ax1.plot([0.5, 5.0], [8.6, 8.6], color=PRIMARY, lw=1.8)
    ax1.plot([2.4, 4.0], [8.6, 8.6], color=SECONDARY, lw=2.4)
    ax1.text(3.2, 9.1, "固定故障：节点固定为 0 或 1", ha="center", fontsize=8, color=SECONDARY)
    ax1.plot([0.5, 5.0], [6.8, 6.8], color=PRIMARY, lw=1.8)
    ax1.plot([0.5, 5.0], [5.8, 5.8], color=PRIMARY, lw=1.8)
    ax1.plot([2.5, 2.5], [5.8, 6.8], color=SECONDARY, lw=1.8)
    ax1.text(3.2, 5.2, "桥接故障：两线短路", ha="center", fontsize=8, color=SECONDARY)
    _box(ax1, 0.8, 2.2, 2.0, 1.0, "组合逻辑", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _arr(ax1, (2.8, 2.7), (4.8, 2.7), color=ORANGE)
    ax1.text(4.0, 3.35, "延迟故障：延迟超过时钟周期", ha="center", fontsize=8, color=ORANGE)
    # 右：覆盖率
    _blank(ax2, (0, 10), (0, 10), "测试覆盖率")
    ax2.barh(7.0, 92, left=0, height=1.0, color=GREEN, alpha=0.8)
    ax2.barh(7.0, 8, left=92, height=1.0, color=SECONDARY, alpha=0.8)
    ax2.text(46, 7.0, "可检测 92", ha="center", va="center", fontsize=8.5, color="white")
    ax2.text(96, 7.0, "8", ha="center", va="center", fontsize=8.5, color="white")
    ax2.text(5.0, 4.8, "测试覆盖率 = 可检测故障数 / 总故障数 x 100%", ha="center", fontsize=8.5, color="#333333")
    ax2.text(5.0, 3.5, "= 92 / 100 = 92%", ha="center", fontsize=10, color=GREEN)
    ax2.text(5.0, 2.0, "覆盖率越高，漏掉的故障越少", ha="center", fontsize=8.2, color="#555555")
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 10)
    return save(fig, "3.10", "test-coverage", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "3.10", "design-flow-and-fsm", output_dir),
        _bottomup(output_dir),
        _modular_design(output_dir),
        _datapath(output_dir),
        _control_unit(output_dir),
        _datapath_control(output_dir),
        _moore_mealy_fsm(output_dir),
        _moore_mealy_timing(output_dir),
        _asm_chart(output_dir),
        _fsm_factoring(output_dir),
        _sync_circuit(output_dir),
        _setup_hold(output_dir),
        _prop_contam(output_dir),
        _hold_constraint(output_dir),
        _clock_skew(output_dir),
        _binary_encoding(output_dir),
        _gray_code(output_dir),
        _one_hot(output_dir),
        _traffic_fsm(output_dir),
        _traffic_walk(output_dir),
        _uart_frame(output_dir),
        _freq_counter(output_dir),
        _scan_chain(output_dir),
        _bist(output_dir),
        _test_coverage(output_dir),
    ]
