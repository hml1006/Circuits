"""4.8 SystemVerilog 与 Chisel：语言定位与 Chisel 生成 Verilog 的流水线。"""

from pathlib import Path

import numpy as np

from common import PRIMARY, SECONDARY, save_dot
from primitives import GREEN, GREY, ORANGE, SKY, heatmap, panel_grid, save, timing

CHAPTERS = ["4.8"]

MAP_DOT = r"""
digraph langmap {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  v   [label="Verilog\n门与寄存器级描述", fillcolor="#FFF4E0", color="#E69F00"];
  sv  [label="SystemVerilog\nVerilog 超集", fillcolor="#FFF4E0", color="#E69F00"];
  ch  [label="Chisel\nScala 嵌入式硬件构建语言", fillcolor="#FFF4E0", color="#E69F00"];

  vfeat [label="可综合子集\nassign / always / module"];
  svfeat [label="design + verification\ninterface · assert · class · covergroup"];
  chfeat [label="elaboration\n参数化 · 函数生成 · Bundle"];

  eda [label="EDA 工具链\n仿真 / 综合 / 布局布线", fillcolor="#E8F5EE", color="#009E73"];
  uvm [label="UVM / 断言 / 覆盖率\n验证方法学", fillcolor="#F3E8F2", color="#CC79A7"];

  v -> vfeat -> eda;
  sv -> svfeat -> eda;
  svfeat -> uvm [style=dashed];
  ch -> chfeat -> vout [label="生成"];
  vout [label="Verilog 源码", fillcolor="#DCEBF7"];
  vout -> eda;
}
"""

CHISEL_DOT = r"""
digraph chisel {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  src [label="Scala 源文件\nclass MyModule extends Module", fillcolor="#FFF4E0", color="#E69F00"];
  elab [label="elaboration\n执行 Scala，生成硬件图"];
  firrtl [label="FIRRTL\n中间表示"];
  verilog [label="Verilog\n可读、可综合"];
  syn [label="综合 / 布局布线\n标准 EDA 流程", fillcolor="#E8F5EE", color="#009E73"];
  out [label="网表 / 比特流 / GDS", fillcolor="#F3E8F2", color="#CC79A7"];

  src -> elab -> firrtl -> verilog -> syn -> out;
  param [label="参数 width=8\n循环 / 函数生成结构", fillcolor="#FFF9E8", color="#B8860B", style="rounded,filled,dashed"];
  param -> elab [style=dashed, label="构建时决定"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.8）：语法对应图形、Chisel 生成硬件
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


def _blank(ax, xlim, ylim, title=None, fs=10):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _code_box(ax, x, y, w, h, lines, fs=8.0, fc="#F7F7F7", ec=GREY, lh=0.36):
    _box(ax, x, y, w, h, "", fc=fc, ec=ec, lw=1.0, rounding=0.06)
    for i, line in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.24 - i * lh, line, ha="left", va="center", fontsize=fs, color="#222222")


def _cells(ax, x0, y, w, h, items, fs=8.4):
    """items: [(text, width, facecolor, edgecolor), ...]，从左向右排一行格子。"""
    import matplotlib.patches as mp

    x = x0
    for text, wu, fc, ec in items:
        ax.add_patch(mp.Rectangle((x, y), wu, h, facecolor=fc, edgecolor=ec, lw=1.1))
        ax.text(x + wu / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)
        x += wu
    return x


def _wave(ax, y, levels, color=PRIMARY, h=0.3, lw=1.6):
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


def _bus(ax, y, segs, h=0.3, color=PRIMARY, fs=8.0, idle_color=GREY):
    for t0, t1, label in segs:
        c = idle_color if label in ("", "空闲", "0") else color
        ax.plot([t0, t1], [y + h, y + h], color=c, lw=1.4)
        ax.plot([t0, t1], [y - h, y - h], color=c, lw=1.4)
        ax.plot([t0, t0], [y - h, y + h], color=c, lw=1.4)
        if label:
            ax.text((t0 + t1) / 2, y, label, ha="center", va="center", fontsize=fs, color="#222222")
    for k in range(len(segs) - 1):
        t = segs[k][1]
        ax.plot([t, t], [y - h, y + h], color=GREY, lw=1.0)
    if segs:
        ax.plot([segs[-1][1], segs[-1][1]], [y - h, y + h], color=GREY, lw=1.0)


def _and_gate(ax, x, y, w=1.6, h=1.1, color=PRIMARY, fc="#EAF2F8"):
    import matplotlib.patches as mp

    th = np.linspace(-np.pi / 2, np.pi / 2, 40)
    cx = x + w * 0.5
    pts = [(x, y - h / 2), (cx, y - h / 2)] + [
        (cx + w * 0.5 * np.cos(t), y + h * 0.5 * np.sin(t)) for t in th
    ] + [(x, y + h / 2)]
    ax.add_patch(mp.Polygon(pts, closed=True, facecolor=fc, edgecolor=color, lw=1.4))
    ax.text(x + w * 0.38, y, "&", ha="center", va="center", fontsize=11, color=color)


# ---------------------------------------------------------------------------
# 1. SystemVerilog
# ---------------------------------------------------------------------------


def _sv_data_types(output_dir: Path | None) -> Path:
    """1.1 新增数据类型：整数位宽、enum 编码、struct 字段排布与 union 重叠。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=9.6, height=6.0)
    _blank(ax, (0, 15), (0, 14), "SystemVerilog 新增数据类型：位宽、编码、字段与重叠关系", fs=11)

    ax.text(0.2, 13.35, "1) 整数类型位宽（每格 1 位，按比例画）", fontsize=9.5, color=PRIMARY, va="center")
    scale = 0.115
    rows = [
        ("bit [7:0]", 8, "8 位，二值 0/1", PRIMARY, "#EAF2F8"),
        ("byte", 8, "8 位有符号", PRIMARY, "#EAF2F8"),
        ("shortint", 16, "16 位有符号", SKY, "#E6F3FB"),
        ("int", 32, "32 位有符号", GREEN, "#E8F5EE"),
        ("longint", 64, "64 位有符号", ORANGE, "#FFF4E0"),
    ]
    y = 12.55
    for name, bits, note, ec, fc in rows:
        ax.text(2.45, y + 0.24, name, ha="right", va="center", fontsize=8.8)
        ax.add_patch(mp.Rectangle((2.75, y), bits * scale, 0.48, facecolor=fc, edgecolor=ec, lw=1.1))
        ax.text(2.75 + bits * scale + 0.15, y + 0.24, note, ha="left", va="center", fontsize=8.3, color="#333333")
        y -= 0.7

    ax.text(0.2, 8.85, "2) typedef enum logic [1:0] { IDLE, READ, WRITE } state_t：2 位编码", fontsize=9.5, color=PRIMARY, va="center")
    _cells(ax, 2.75, 7.55, 0.6, 0.7, [
        ("00  IDLE", 2.0, "#EAF2F8", PRIMARY),
        ("01  READ", 2.0, "#E6F3FB", SKY),
        ("10  WRITE", 2.0, "#E8F5EE", GREEN),
        ("11  未用", 2.0, "#F2F2F2", GREY),
    ], fs=8.6)
    ax.text(2.75, 7.3, "枚举让状态名直接参与比较；综合器仍按 2 位二进制编码存进寄存器", fontsize=8.3, color="#555555", va="center")

    ax.text(0.2, 6.6, "3) typedef struct { addr[31:0]; data[31:0]; rw; } packet_t：字段按顺序排布，共 65 位", fontsize=9.5, color=PRIMARY, va="center")
    end_x = _cells(ax, 2.75, 5.3, 0.42, 0.7, [
        ("addr [31:0]", 4.4, "#EAF2F8", PRIMARY),
        ("data [31:0]", 4.4, "#E6F3FB", SKY),
        ("rw", 0.9, "#FFF4E0", ORANGE),
    ], fs=8.6)
    ax.text(end_x + 0.2, 5.65, "32 + 32 + 1 = 65 位", fontsize=8.4, color="#333333", va="center")

    ax.text(0.2, 4.35, "4) union packed { word[31:0]; bytes[3:0][7:0]; } data_word：同一段 32 位的两种看法", fontsize=9.5, color=PRIMARY, va="center")
    _cells(ax, 2.75, 3.25, 0.42, 0.65, [("word [31:0]", 6.72, "#FFF4E0", ORANGE)], fs=8.8)
    _cells(ax, 2.75, 2.25, 0.42, 0.65, [
        ("bytes[3]", 1.68, "#E8F5EE", GREEN),
        ("bytes[2]", 1.68, "#E8F5EE", GREEN),
        ("bytes[1]", 1.68, "#E8F5EE", GREEN),
        ("bytes[0]", 1.68, "#E8F5EE", GREEN),
    ], fs=8.4)
    for k in range(1, 4):
        xx = 2.75 + k * 1.68
        ax.plot([xx, xx], [2.25, 3.9], color=GREY, ls="--", lw=0.9)
    ax.text(9.75, 3.3, "写 word 一次 = 同时改了 4 个 byte\n读 bytes[0] = word 的最低 8 位", fontsize=8.3, color="#333333", va="center")

    ax.text(0.2, 1.1, "logic = 四态(0/1/X/Z)且自动推断 wire/reg；bit = 二值(0/1)；string = 可变长字符串", fontsize=8.3, color="#555555", va="center")
    return save(fig, "4.8", "sv-data-types", output_dir)


def _sv_interface(output_dir: Path | None) -> Path:
    """1.2 接口：逐根连线 vs 信号组捆成接口，modport 规定方向。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)

    _blank(ax1, (0, 10), (0, 8.2), "Verilog：5 根线逐根连", fs=10)
    _box(ax1, 0.5, 3.2, 2.2, 3.4, "master\n(发起方)", fc="#FFF4E0", ec=ORANGE, fs=9)
    _box(ax1, 7.3, 3.2, 2.2, 3.4, "slave\n(响应方)", fc="#EAF2F8", ec=PRIMARY, fs=9)
    wires = [
        ("addr[31:0]", 6.15, True, PRIMARY),
        ("data[31:0]", 5.65, True, PRIMARY),
        ("rw", 5.15, True, PRIMARY),
        ("valid", 4.65, True, PRIMARY),
        ("ready", 4.15, False, GREEN),
    ]
    for name, yy, to_slave, c in wires:
        if to_slave:
            _arr(ax1, (2.7, yy), (7.3, yy), name, color=c, fs=8.2, tpos=0.5, toff=(0, 0.05))
        else:
            _arr(ax1, (7.3, yy), (2.7, yy), name, color=c, fs=8.2, tpos=0.5, toff=(0, 0.05))
    ax1.text(5.0, 1.8, "每加一根信号，两边端口、每条连线都要改；\n信号多了容易接错、漏接", ha="center", va="center", fontsize=8.4, color="#555555")

    _blank(ax2, (0, 10), (0, 8.2), "SystemVerilog：信号组捆成一个接口", fs=10)
    _box(ax2, 0.2, 3.9, 1.5, 2.2, "master", fc="#FFF4E0", ec=ORANGE, fs=9)
    _box(ax2, 8.3, 3.9, 1.5, 2.2, "slave", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _box(ax2, 2.9, 2.8, 4.4, 4.4, "", fc="#F7F7F7", ec=GREY, lw=1.1)
    lines = [
        "interface bus_if #(WIDTH=32)",
        "  addr, data, rw, valid, ready",
        "  modport master:",
        "    output addr, data, rw, valid",
        "    input  ready",
        "  modport slave:",
        "    input  addr, data, rw, valid",
        "    output ready",
    ]
    for i, line in enumerate(lines):
        ax2.text(3.02, 6.85 - i * 0.47, line, ha="left", va="center", fontsize=7.4, color="#222222")
    _arr(ax2, (1.7, 5.0), (2.9, 5.0), color=ORANGE)
    ax2.text(2.3, 5.15, "bus.master", ha="center", va="bottom", fontsize=6.8, color=ORANGE)
    _arr(ax2, (8.3, 5.0), (7.3, 5.0), color=PRIMARY)
    ax2.text(7.8, 5.15, "bus.slave", ha="center", va="bottom", fontsize=6.8, color=PRIMARY)
    ax2.text(5.0, 1.7, "modport 给每个角色规定方向：master 送 addr/data/rw/valid、收 ready；\nslave 相反。顶层只需把 bus.master / bus.slave 递给两边",
             ha="center", va="center", fontsize=8.0, color="#555555")
    return save(fig, "4.8", "sv-interface", output_dir)


def _sv_assert_window(output_dir: Path | None) -> Path:
    """1.3 断言：valid |=> ##[1:3] ready 的检查窗口与通过/失败两种情形。"""
    fig, axes = panel_grid(2, ncols=1, width=8.8, height=2.5)
    base = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "valid", "kind": "bits", "t0": 0, "dt": 2, "seq": "010000"},
    ]
    timing(
        axes[0],
        base + [{"name": "ready", "kind": "bits", "t0": 0, "dt": 2, "seq": "000010",
                 "xlabel": "时间（每格 = 1 个时钟周期）"}],
        phases=[(6, 12, "检查窗口：第 n+2 ~ n+4 拍")],
        marks=[(3, "valid 采样为 1"), (9, "ready 命中")],
    )
    axes[0].set_title("通过：valid 为 1 后，窗口内 ready 出现一次", fontsize=10)
    timing(
        axes[1],
        base + [{"name": "ready", "kind": "bits", "t0": 0, "dt": 2, "seq": "000000",
                 "xlabel": "时间（每格 = 1 个时钟周期）"}],
        phases=[(6, 12, "检查窗口：第 n+2 ~ n+4 拍")],
        marks=[(3, "valid 采样为 1"), (11, "末拍 ready 仍为 0")],
    )
    axes[1].set_title("失败：窗口内 ready 始终没出现，断言报错", fontsize=10)
    fig.text(
        0.5, 0.005,
        "读法：|=> 先等 1 拍，##[1:3] 再等 1~3 拍，所以 ready 要在 valid 采样后的第 2~4 拍内出现（若写 |-> 则是第 1~3 拍）",
        ha="center", fontsize=8.6, color="#333333",
    )
    return save(fig, "4.8", "sv-assert-window", output_dir)


def _sv_constraint_space(output_dir: Path | None) -> Path:
    """1.4 随机化：约束切出的解空间（地址两段、data 非零、rw 70/30 权重）。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=3.4, height=3.6)

    ax = axes[0]
    ax.set_xlim(0, 64)
    ax.set_ylim(0, 2)
    for row, fc, ec in ((0, "#EAF2F8", PRIMARY), (1, "#FFF4E0", ORANGE)):
        ax.add_patch(mp.Rectangle((0, row), 64, 1, facecolor="#F2F2F2", edgecolor=GREY, hatch="//", lw=0.7))
        for lo in (0, 32):
            ax.add_patch(mp.Rectangle((lo, row), 16, 1, facecolor=fc, edgecolor=ec, lw=1.2))
    ax.set_yticks([0.5, 1.5], ["rw=0 (70%)", "rw=1 (30%)"])
    ax.set_xticks([0, 16, 32, 48, 64])
    ax.set_xlabel("addr（放大 0~63 段）")
    ax.set_title("addr 只能落进两条带\n合法 32/256 = 12.5%", fontsize=9.2)

    ax = axes[1]
    ax.set_xlim(0, 256)
    ax.set_ylim(0, 1.6)
    ax.add_patch(mp.Rectangle((0, 0.25), 1, 0.8, facecolor="#FBE3D6", edgecolor=SECONDARY, hatch="xx", lw=1.2))
    ax.add_patch(mp.Rectangle((1, 0.25), 255, 0.8, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
    ax.text(128, 0.65, "合法：1~255 共 255 个值", ha="center", va="center", fontsize=8.6, color="#1a5c42")
    ax.annotate("0 被切掉", xy=(0.5, 1.05), xytext=(26, 1.35), fontsize=8.6, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_yticks([])
    ax.set_xlabel("data 的取值（0~255）")
    ax.set_title("data != 8'h00\n0 被约束排除", fontsize=9.2)

    ax = axes[2]
    rng = np.random.default_rng(7)
    n = 100
    addr = rng.choice(np.r_[np.arange(0, 16), np.arange(32, 48)], size=n)
    rw = (rng.random(n) < 0.30).astype(int)
    jitter = rng.uniform(-0.18, 0.18, size=n)
    ax.axvspan(0, 16, color="#EAF2F8", lw=0)
    ax.axvspan(32, 48, color="#FFF4E0", lw=0)
    ax.scatter(addr, rw + jitter, s=14, alpha=0.85, lw=0,
               c=[PRIMARY if v == 0 else ORANGE for v in rw])
    ax.set_xlim(-2, 66)
    ax.set_ylim(-0.55, 1.55)
    ax.set_yticks([0, 1], ["rw=0", "rw=1"])
    ax.set_xlabel("addr")
    n0, n1 = int((rw == 0).sum()), int((rw == 1).sum())
    ax.set_title("100 次 randomize 的落点\nrw=0: %d 次，rw=1: %d 次" % (n0, n1), fontsize=9.2)
    fig.text(0.5, 0.005, "约束随机不是乱抽：先按约束圈出合法解空间，再按 dist 权重抽样",
             ha="center", fontsize=8.6, color="#333333")
    return save(fig, "4.8", "sv-constraint-space", output_dir)


def _sv_oop_driver(output_dir: Path | None) -> Path:
    """1.5 面向对象编程：Driver 类通过 virtual 接口句柄驱动波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)

    _blank(ax1, (0, 10), (0, 8), "类 = 数据 + 方法打包；virtual 句柄接具体接口", fs=9.4)
    _code_box(ax1, 0.3, 2.7, 9.4, 5.0, [
        "class Driver;",
        "  virtual bus_if vif;",
        "  string name;",
        "  task drive(addr, data);",
        "    @(posedge vif.clk);",
        "    vif.addr <= addr;",
        "    vif.data <= data;",
        "    vif.valid <= 1;",
        "    @(posedge vif.clk);",
        "    vif.valid <= 0;",
        "  endtask",
        "endclass",
    ], fs=7.5, lh=0.36)
    _box(ax1, 0.3, 0.7, 3.4, 1.1, "Driver 实例\nu_master", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _box(ax1, 5.9, 0.7, 3.8, 1.1, "vif 指向 bus_a.master\n换 bus_b.master 即可复用", fc="#EAF2F8", ec=PRIMARY, fs=7.6)
    _arr(ax1, (3.7, 1.25), (5.9, 1.25), "vif", color=ORANGE, fs=8.0, tpos=0.5, toff=(0, 0.12))

    _blank(ax2, (-1.6, 10.4), (-0.4, 6.6), "drive() 的两拍动作（<= 在时钟沿后更新）", fs=9.4)
    clk_levels = [(t, t + 1, t % 2) for t in range(10)]
    _wave(ax2, 5.4, clk_levels, color=PRIMARY, h=0.3)
    ax2.text(-0.2, 5.4, "clk", ha="right", va="center", fontsize=9)
    _wave(ax2, 4.0, [(0, 3, 0), (3, 5, 1), (5, 10, 0)], color=GREEN, h=0.3)
    ax2.text(-0.2, 4.0, "valid", ha="right", va="center", fontsize=9)
    _bus(ax2, 2.4, [(0, 3, "空闲"), (3, 7, "addr=0x10, data=0xAB"), (7, 10, "空闲")], fs=7.8)
    ax2.text(-0.2, 2.4, "addr/data", ha="right", va="center", fontsize=9)
    for t in (1, 3, 5, 7, 9):
        ax2.axvline(t, color=GREY, ls=":", lw=0.7)
    ax2.annotate("第 1 个上升沿：\naddr/data/valid 一起更新", xy=(3, 4.3), xytext=(3.4, 5.9),
                 fontsize=7.8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("第 2 个上升沿：\nvalid 撤 0", xy=(5, 3.7), xytext=(5.6, 1.0),
                 fontsize=7.8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlabel("时间（每格 = 1 个时钟周期）")
    return save(fig, "4.8", "sv-oop-driver", output_dir)


def _sv_covergroup_grid(output_dir: Path | None) -> Path:
    """1.6 功能覆盖率：addr x rw 交叉 bin 的命中网格。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    grid = [[45, 12], [38, 0], [9, 0]]
    texts = [["45", "12"], ["38", "0 缺口"], ["9", "0 缺口"]]
    colors = ["#DDF0E8", "#DDF0E8", "#DDF0E8", "#F7F7F7", "#DDF0E8", "#F7F7F7"]
    heatmap(
        ax, grid,
        rows=["low [0:15]", "mid [16:127]", "high [128:255]"],
        cols=["rw=0（写）", "rw=1（读）"],
        texts=texts, cell_colors=colors, fontsize=10,
    )
    ax.set_title("交叉覆盖：addr_bins x rw_bins 共 6 个 bin，命中 4 个（67%）", fontsize=10)
    ax.set_xlabel("rw coverpoint 的 bin")
    ax.set_ylabel("addr_bins 的 bin")
    fig.text(0.5, 0.005, "绿色 = 至少命中一次；白色 = 有 bin 但一次都没命中，就是验证缺口（mid/high 段没有读过）",
             ha="center", fontsize=8.6, color="#555555")
    return save(fig, "4.8", "sv-covergroup-grid", output_dir)


def _sv_always_blocks(output_dir: Path | None) -> Path:
    """1.7 三种过程块各综合成什么电路：组合逻辑 / DFF / 锁存器。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=3.3, height=3.6)

    # always_comb -> 与门
    ax = axes[0]
    _blank(ax, (0, 8), (0, 8.2), "always_comb：纯组合逻辑", fs=9.6)
    _code_box(ax, 0.2, 6.1, 7.6, 1.7, ["always_comb", "  y = a & b;"], fs=7.8, lh=0.55)
    _and_gate(ax, 2.6, 3.6, w=2.2, h=1.4)
    _arr(ax, (0.4, 4.4), (2.6, 4.0), "a", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (0.4, 2.8), (2.6, 3.2), "b", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (4.8, 3.6), (7.2, 3.6), "y", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    ax.text(4.0, 1.4, "没有存储：a、b 一变，y 跟着变\n敏感列表自动推断，不会漏信号", ha="center", va="center", fontsize=8.0, color="#555555")

    # always_ff -> DFF
    ax = axes[1]
    _blank(ax, (0, 8), (0, 8.2), "always_ff：D 触发器", fs=9.6)
    _code_box(ax, 0.2, 6.1, 7.6, 1.7, ["always_ff @(posedge clk", "  or negedge rst_n)", "  if (!rst_n) q <= 0; else q <= d;"], fs=7.2, lh=0.5)
    _box(ax, 2.3, 2.4, 3.0, 2.2, "DFF\n带异步复位", fc="#EAF2F8", ec=PRIMARY, fs=8.8)
    _arr(ax, (0.4, 4.1), (2.3, 4.1), "d", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (5.3, 3.8), (7.4, 3.8), "q", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (3.8, 0.9), (3.8, 2.4), "clk", color=ORANGE, fs=8.4, tpos=0.5, toff=(0.55, 0.0))
    ax.add_patch(mp.Polygon([(3.55, 2.4), (4.05, 2.4), (3.8, 2.72)], closed=True, facecolor="#EAF2F8", edgecolor=ORANGE, lw=1.1))
    _arr(ax, (3.8, 5.6), (3.8, 4.6), "rst_n", color=SECONDARY, fs=8.4, tpos=0.5, toff=(0.55, 0.0))
    ax.add_patch(mp.Circle((3.8, 4.5), 0.12, facecolor="white", edgecolor=SECONDARY, lw=1.1))
    ax.text(4.0, 1.5, "每个时钟上升沿 q 取 d 的旧值\nrst_n=0 立刻清零（异步）", ha="center", va="center", fontsize=8.0, color="#555555")

    # always_latch -> latch
    ax = axes[2]
    _blank(ax, (0, 8), (0, 8.2), "always_latch：电平敏感锁存器", fs=9.6)
    _code_box(ax, 0.2, 6.1, 7.6, 1.7, ["always_latch", "  if (en) q <= d;"], fs=7.8, lh=0.55)
    _box(ax, 2.3, 2.5, 3.0, 2.1, "LATCH\n电平敏感", fc="#FFF4E0", ec=ORANGE, fs=8.8)
    _arr(ax, (0.4, 4.1), (2.3, 4.1), "d", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (5.3, 3.8), (7.4, 3.8), "q", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax, (0.4, 2.4), (2.3, 3.2), "en", color=ORANGE, fs=8.4, toff=(0, 0.08))
    ax.text(4.0, 1.5, "en=1 时透明跟随 d；en=0 时保持旧值\n缺 else 的 if 会推断出它，通常要避免", ha="center", va="center", fontsize=8.0, color="#555555")
    return save(fig, "4.8", "sv-always-blocks", output_dir)


# ---------------------------------------------------------------------------
# 2. Chisel
# ---------------------------------------------------------------------------


def _chisel_registers(output_dir: Path | None) -> Path:
    """2.4 寄存器与时序逻辑：8 位移位寄存器与 4 位计数器回绕波形。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)

    _blank(ax1, (0, 8.2), (0, 6.8), "移位寄存器：每个时钟沿往高下标推一格", fs=9.6)
    old = ["1", "0", "1", "1", "0", "0", "1", "0"]
    new = ["0", "1", "1", "0", "0", "1", "0", "1"]
    for row, vals, yy, fc in ((0, old, 4.4, "#EAF2F8"), (1, new, 1.8, "#E8F5EE")):
        for i, v in enumerate(vals):
            x = 1.15 + i * 0.82
            ax1.add_patch(mp.Rectangle((x, yy), 0.7, 0.75, facecolor=fc if v == "1" else "#F7F7F7",
                                       edgecolor=PRIMARY if v == "1" else GREY, lw=1.1))
            ax1.text(x + 0.35, yy + 0.375, v, ha="center", va="center", fontsize=9)
            if row == 0:
                ax1.text(x + 0.35, yy + 0.95, "b%d" % (7 - i), ha="center", va="bottom", fontsize=7.8, color="#555555")
    ax1.text(0.9, 4.78, "当前值", ha="right", va="center", fontsize=8.2, color="#333333")
    ax1.text(0.9, 2.18, "下一拍", ha="right", va="center", fontsize=8.2, color="#333333")
    ax1.annotate("", xy=(4.3, 3.3), xytext=(4.3, 4.3), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    ax1.text(4.5, 3.8, "clk 上升沿\nserialIn=1 进 b0", fontsize=7.8, color=ORANGE, va="center")
    ax1.annotate("", xy=(1.5, 1.8), xytext=(1.5, 0.8), arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))
    ax1.text(1.65, 1.25, "serialIn", fontsize=7.8, color=SECONDARY, va="center")
    ax1.text(4.2, 0.35, "shiftReg(i+1) := shiftReg(i)", ha="center", fontsize=7.8, color="#555555")

    ax2.set_xlim(0, 18)
    ax2.set_ylim(-1, 17)
    ax2.set_title("4 位计数器：到 15 回绕到 0", fontsize=9.6)
    vals = list(range(16)) + [0, 1]
    t = np.arange(len(vals) + 1)
    ax2.step(t, vals + [vals[-1]], where="post", color=PRIMARY, lw=1.8)
    ax2.axhline(15, color=GREY, ls="--", lw=0.9)
    ax2.text(0.2, 15.5, "15 = 4 位最大值", fontsize=8.0, color="#555555")
    ax2.annotate("cnt === 15 时下一拍回 0", xy=(16, 0), xytext=(9.8, 3.6), fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.plot([16], [0], "o", color=SECONDARY, ms=5)
    ax2.set_xlim(0, 18)
    ax2.set_ylim(-1, 17)
    ax2.set_xlabel("时钟周期")
    ax2.set_ylabel("cnt（无符号 4 位）")
    ax2.set_yticks([0, 5, 10, 15])
    ax2.grid(True, ls="--")
    ax2.text(0.3, 13.3, "RegInit(0.U(4.W)) 给定复位值；\n否则上电值未定义", fontsize=7.8, color="#555555", va="center")
    return save(fig, "4.8", "chisel-registers", output_dir)


def _chisel_comb_logic(output_dir: Path | None) -> Path:
    """2.5 组合逻辑：Mux 二选一与 when/elsewhen/otherwise 优先级链。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)

    _blank(ax1, (0, 8), (0, 7.6), "Mux(sel, d1, d0)：二选一", fs=9.6)
    ax1.add_patch(mp.Polygon([(2.4, 2.6), (2.4, 5.6), (5.2, 4.7), (5.2, 3.5)], closed=True,
                             facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(3.5, 4.1, "MUX", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    _arr(ax1, (0.4, 5.1), (2.4, 5.1), "d0", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax1, (0.4, 3.2), (2.4, 3.2), "d1", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    _arr(ax1, (3.6, 1.4), (3.6, 3.6), "sel", color=ORANGE, fs=8.4, tpos=0.5, toff=(-0.5, -0.15))
    _arr(ax1, (5.2, 4.1), (7.4, 4.1), "y", color=PRIMARY, fs=8.4, toff=(0, 0.08))
    ax1.text(4.0, 0.8, "sel=0 选 d0；sel=1 选 d1", ha="center", fontsize=8.2, color="#333333")
    ax1.text(4.0, 6.8, "val mux = Mux(io.sel, io.d1, io.d0)", ha="center", fontsize=7.8, color="#555555")

    _blank(ax2, (0, 8.4), (0, 7.6), "when / elsewhen / otherwise：优先级链", fs=9.6)
    _box(ax2, 0.2, 4.9, 4.0, 1.2, "en=1：选 io.a", fc="#FFF4E0", ec=ORANGE, fs=8.6)
    _box(ax2, 0.2, 3.1, 4.0, 1.2, "en=0 且 sel=1：选 io.b", fc="#E6F3FB", ec=SKY, fs=8.6)
    _box(ax2, 0.2, 1.3, 4.0, 1.2, "otherwise：选 0.U", fc="#F2F2F2", ec=GREY, fs=8.6)
    _box(ax2, 5.7, 2.4, 2.3, 2.6, "io.y", fc="#E8F5EE", ec=GREEN, fs=9.4)
    _arr(ax2, (4.2, 5.5), (5.7, 4.4), color=ORANGE)
    _arr(ax2, (4.2, 3.7), (5.7, 3.7), color=SKY)
    _arr(ax2, (4.2, 1.9), (5.7, 3.0), color=GREY)
    ax2.text(4.2, 0.7, "先判断 en，命中就不再往下看；这就是优先级，\n不是并行多路选择", ha="center", fontsize=8.0, color="#555555")
    ax2.text(4.2, 6.9, "when(io.en){...}.elsewhen(io.sel){...}.otherwise{...}", ha="center", fontsize=7.6, color="#555555")
    return save(fig, "4.8", "chisel-comb-logic", output_dir)


def _chisel_fsm(output_dir: Path | None) -> Path:
    """2.6 FSM：ChiselEnum 编码与 switch/is 的 idle/read/write 状态图。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=4.2)
    _blank(ax, (0, 12), (0, 8), "ChiselEnum + switch/is：三状态 FSM 与输出 valid", fs=10.5)
    _box(ax, 0.8, 4.2, 3.2, 1.9, "idle\nState.idle = 0 (2'b00)\n复位后停在这里", fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _box(ax, 6.8, 5.8, 3.2, 1.8, "read\nState.read = 1 (2'b01)", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax, 6.8, 1.4, 3.2, 1.8, "write\nState.write = 2 (2'b10)\nvalid = 1", fc="#E8F5EE", ec=GREEN, fs=8.0)
    _arr(ax, (4.0, 5.5), (6.8, 6.5), "start=1", color=PRIMARY, fs=8.4, toff=(0, 0.1))
    _arr(ax, (8.4, 5.8), (8.4, 3.2), "done=1", color=PRIMARY, fs=8.4, tpos=0.5, toff=(0.4, 0.0))
    _arr(ax, (6.8, 2.1), (4.0, 4.5), "done=1", color=PRIMARY, fs=8.4, tpos=0.5, toff=(-0.15, -0.25))
    _arr(ax, (1.4, 6.1), (3.4, 6.1), "start=0 保持", color=GREY, fs=7.8, rad=-0.9, toff=(0, 0.25))
    _arr(ax, (10.0, 7.1), (10.0, 6.0), "done=0 保持", color=GREY, fs=7.8, rad=-1.2, toff=(0.55, 0.0))
    _arr(ax, (10.0, 2.7), (10.0, 1.6), "done=0 保持", color=GREY, fs=7.8, rad=-1.2, toff=(0.55, 0.0))
    ax.text(5.6, 0.5, "io.valid := (state === State.write)：只有 write 状态输出 1", ha="center", fontsize=8.4, color="#333333")
    return save(fig, "4.8", "chisel-fsm", output_dir)


def _chisel_param_width(output_dir: Path | None) -> Path:
    """2.7 参数化模块：同一个类按 width 参数展开成不同位宽的加法器。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=4.2)
    _blank(ax, (0, 12), (0, 8), "参数化模块：类只写一份，elaboration 时按 width 展开", fs=10.5)
    _code_box(ax, 0.3, 2.5, 5.0, 3.8, [
        "class ParameterizedModule(",
        "    val width: Int) extends Module {",
        "  val io = IO(new Bundle {",
        "    val a = Input(UInt(width.W))",
        "    val b = Input(UInt(width.W))",
        "    val y = Output(UInt(width.W))",
        "  })",
        "  io.y := io.a + io.b",
        "}",
    ], fs=7.3, lh=0.33)
    _box(ax, 6.4, 5.2, 2.8, 1.3, "new ParameterizedModule(8)\n-> 8 位加法器", fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _box(ax, 6.4, 2.2, 2.8, 1.3, "new ParameterizedModule(16)\n-> 16 位加法器", fc="#E8F5EE", ec=GREEN, fs=7.8)
    _arr(ax, (5.3, 4.6), (6.4, 5.6), "elaboration", color=ORANGE, fs=7.8, tpos=0.5, toff=(0, 0.12))
    _arr(ax, (5.3, 3.4), (6.4, 2.9), "elaboration", color=ORANGE, fs=7.8, tpos=0.5, toff=(0, -0.3))
    ax.text(9.4, 5.85, "端口 a/b/y 各 8 位", fontsize=8.0, color="#333333", va="center")
    ax.text(9.4, 2.85, "端口 a/b/y 各 16 位", fontsize=8.0, color="#333333", va="center")
    ax.text(6.0, 0.9, "改参数只需改一行 Scala；Verilog 端口位宽随构建自动变化，不用写 generate 或 ifdef",
            ha="center", fontsize=8.3, color="#555555")
    return save(fig, "4.8", "chisel-param-width", output_dir)


def _chisel_adder_tree(output_dir: Path | None) -> Path:
    """2.8 函数式生成：adderTree 递归对应的 8 输入加法器树。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.6)
    _blank(ax, (0, 13.8), (0, 10), "adderTree(8 个输入)：Scala 递归每一层 = 一层硬件加法器", fs=10.5)
    labels = ["a", "b", "c", "d", "e", "f", "g", "h"]
    xs = [1.8 + i * 1.5 for i in range(8)]
    for x, lab in zip(xs, labels):
        _box(ax, x - 0.42, 0.9, 0.84, 0.6, lab, fc="#FFF4E0", ec=ORANGE, fs=8.8)
    l1_x = [(xs[i] + xs[i + 1]) / 2 for i in range(0, 8, 2)]
    for i, x in enumerate(l1_x):
        _box(ax, x - 0.5, 3.1, 1.0, 0.7, "+", fc="#EAF2F8", ec=PRIMARY, fs=11)
        _arr(ax, (xs[2 * i], 1.5), (x, 3.1), color=GREY, lw=1.0)
        _arr(ax, (xs[2 * i + 1], 1.5), (x, 3.1), color=GREY, lw=1.0)
    l2_x = [(l1_x[0] + l1_x[1]) / 2, (l1_x[2] + l1_x[3]) / 2]
    for i, x in enumerate(l2_x):
        _box(ax, x - 0.5, 5.3, 1.0, 0.7, "+", fc="#EAF2F8", ec=PRIMARY, fs=11)
        _arr(ax, (l1_x[2 * i], 3.8), (x, 5.3), color=GREY, lw=1.0)
        _arr(ax, (l1_x[2 * i + 1], 3.8), (x, 5.3), color=GREY, lw=1.0)
    x3 = (l2_x[0] + l2_x[1]) / 2
    _box(ax, x3 - 0.9, 7.5, 1.8, 0.8, "+ -> sum", fc="#E8F5EE", ec=GREEN, fs=9.2)
    _arr(ax, (l2_x[0], 6.0), (x3, 7.5), color=GREY, lw=1.0)
    _arr(ax, (l2_x[1], 6.0), (x3, 7.5), color=GREY, lw=1.0)
    ax.text(0.2, 1.2, "输入 8 个", fontsize=8.2, color="#333333", va="center")
    ax.text(0.2, 3.45, "第 1 层 4 个", fontsize=8.2, color=PRIMARY, va="center")
    ax.text(0.2, 5.65, "第 2 层 2 个", fontsize=8.2, color=PRIMARY, va="center")
    ax.text(0.2, 7.9, "第 3 层 1 个", fontsize=8.2, color=GREEN, va="center")
    ax.text(6.8, 0.25, "base case：inputs.length == 1 直接返回 inputs.head，不再生成加法器；8 个输入共 7 个加法器，树深 3 级",
            ha="center", fontsize=8.2, color="#555555")
    return save(fig, "4.8", "chisel-adder-tree", output_dir)


def _chisel_add8_flow(output_dir: Path | None) -> Path:
    """走一遍：Add8 从 Scala 源码经 elaboration、FIRRTL、Verilog 到网表。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=5.0)
    _blank(ax, (0, 16), (0, 11), "走一遍：Add8 从 Scala 源码到 8 位加法器网表", fs=11)
    steps = [
        ("Scala 源码\nclass Add8(width=8)", "#FFF4E0", ORANGE),
        ("elaboration\n运行 Scala\n记录 IO 与 :=", "#EAF2F8", PRIMARY),
        ("FIRRTL\n宽度推断\n8+8 -> 9 位", "#E6F3FB", SKY),
        ("Verilog\nmodule Add8\n可读可综合", "#EAF2F8", PRIMARY),
        ("综合 + 验证\n网表 / testbench\nsum === a + b", "#E8F5EE", GREEN),
    ]
    xs = [0.35 + i * 3.1 for i in range(5)]
    for i, (text, fc, ec) in enumerate(steps):
        _box(ax, xs[i], 8.5, 2.55, 1.9, text, fc=fc, ec=ec, fs=7.8)
        if i < 4:
            _arr(ax, (xs[i] + 2.55, 9.45), (xs[i + 1], 9.45), color="#444444", lw=1.2)
    _code_box(ax, 0.35, 0.6, 7.4, 7.2, [
        "class Add8(val width: Int = 8) extends Module {",
        "  val io = IO(new Bundle {",
        "    val a   = Input(UInt(width.W))",
        "    val b   = Input(UInt(width.W))",
        "    val sum = Output(UInt((width+1).W))",
        "  })",
        "  io.sum := io.a + io.b",
        "}",
    ], fs=8.2, lh=0.72)
    ax.text(4.05, 8.0, "Scala 只写一份；width 在构建时决定", ha="center", fontsize=8.0, color="#555555")

    _box(ax, 10.2, 3.3, 2.6, 2.6, "8 位加法器\n+", fc="#EAF2F8", ec=PRIMARY, fs=9.2)
    _arr(ax, (8.4, 5.1), (10.2, 5.1), "a[7:0]", color=PRIMARY, fs=8.4, tpos=0.5, toff=(0, 0.12))
    _arr(ax, (8.4, 3.9), (10.2, 3.9), "b[7:0]", color=PRIMARY, fs=8.4, tpos=0.5, toff=(0, 0.12))
    _arr(ax, (12.8, 4.6), (15.2, 4.6), "sum[8:0]", color=GREEN, fs=8.4, tpos=0.5, toff=(0, 0.12))
    ax.text(13.9, 5.4, "最高位 bit8 = 进位 carry", ha="center", fontsize=8.0, color="#333333")
    ax.text(13.9, 2.6, "width=16 时端口变成 17 位\n改一行 Scala 重新 elaboration", ha="center", fontsize=8.0, color="#555555")
    ax.text(11.6, 7.6, "width = 8 时展开出的硬件", ha="center", fontsize=8.4, color="#333333")
    ax.text(8.0, 0.2, "把生成的 Verilog 交给 Yosys/DC 综合，再对 Verilog 跑 testbench 断言 sum === a + b；调试时看生成的 Verilog 而不是 Scala 源码",
            ha="center", fontsize=8.0, color="#555555")
    return save(fig, "4.8", "chisel-add8-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(MAP_DOT, "4.8", "hdl-language-map", output_dir),
        save_dot(CHISEL_DOT, "4.8", "chisel-to-verilog", output_dir),
        _sv_data_types(output_dir),
        _sv_interface(output_dir),
        _sv_assert_window(output_dir),
        _sv_constraint_space(output_dir),
        _sv_oop_driver(output_dir),
        _sv_covergroup_grid(output_dir),
        _sv_always_blocks(output_dir),
        _chisel_registers(output_dir),
        _chisel_comb_logic(output_dir),
        _chisel_fsm(output_dir),
        _chisel_param_width(output_dir),
        _chisel_adder_tree(output_dir),
        _chisel_add8_flow(output_dir),
    ]
