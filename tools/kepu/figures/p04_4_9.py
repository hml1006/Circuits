"""4.9 功能验证：验证平台数据流与覆盖率收敛/回归流程。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.9"]

TB_DOT = r"""
digraph tb {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  seq [label="激励生成器\n定向 + 约束随机", fillcolor="#FDF2E0", color="#E69F00"];
  drv [label="Driver\n按时钟摆引脚"];
  dut [label="DUT\n4 位 ALU", fillcolor="#E8F5EE", color="#009E73"];
  mon [label="Monitor\n采样接口事务"];
  ref [label="参考模型\nsum_ref = a + b", fillcolor="#FDF2E0", color="#E69F00"];
  sb  [label="Scoreboard\n逐拍比对"];
  cov [label="Coverage Collector\nbin / cross", fillcolor="#F3E8F2", color="#CC79A7"];
  chk [label="Checker / 断言\n协议与时序规则", fillcolor="#F3E8F2", color="#CC79A7"];

  seq -> drv [label="事务"];
  drv -> dut [label="a / b / op"];
  dut -> mon [label="sum / carry / zero"];
  seq -> ref [style=dashed, label="同一事务"];
  mon -> sb [label="observed"];
  ref -> sb [label="expected"];
  mon -> cov [style=dashed];
  dut -> chk [style=dashed];
}
"""

COV_DOT = r"""
digraph cov {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  plan [label="验证计划\n功能点 + 覆盖率目标"];
  sim  [label="运行仿真\n定向 + 约束随机"];
  rep  [label="覆盖率报告\n找出未命中 bin"];
  gap  [label="有缺口？", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  add  [label="补激励 / 补覆盖点"];
  done [label="覆盖率收敛"];
  reg  [label="全量回归\n所有用例重跑"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  plan -> sim;
  sim -> rep;
  rep -> gap;
  gap -> add [label="是"];
  add -> sim [label="下一轮"];
  gap -> done [label="否"];
  done -> reg;
  reg -> add [label="有失败", style=dashed];
  reg -> sign [label="全绿"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.9）：验证计划、仿真流程、Testbench、覆盖率、断言、
# 形式验证、等价性检查、UVM 与软硬件协同验证
# ---------------------------------------------------------------------------

import numpy as np

from common import OKABE_ITO, PRIMARY, SECONDARY
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    YELLOW,
    dot_graph,
    flow_nodes,
    heatmap,
    panel_grid,
    save,
    timing,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.6, lw=1.3, color="#111111", rounding=0.06):
    import matplotlib.patches as mp

    ax.add_patch(
        mp.FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={rounding}",
            facecolor=fc, edgecolor=ec, lw=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.35)
    return (x + w / 2, y + h / 2)


def _arr(ax, p0, p1, text=None, color=ORANGE, lw=1.4, fs=8.0, rad=0.0, tpos=0.5, toff=(0, 0.1), ls="-", style="-|>"):
    import matplotlib.patches as mp

    conn = f"arc3,rad={rad}" if rad else "arc3"
    ax.add_patch(
        mp.FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=10, color=color, lw=lw,
            linestyle=ls, connectionstyle=conn, shrinkA=1, shrinkB=1,
        )
    )
    if text:
        mx = p0[0] + (p1[0] - p0[0]) * tpos + toff[0]
        my = p0[1] + (p1[1] - p0[1]) * tpos + toff[1]
        ax.text(mx, my, text, ha="center", va="bottom", fontsize=fs, color=color)


def _blank(ax, xlim, ylim, title=None, fs=10.0):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _bus_segments(ax, y, segments, color=PRIMARY, fc="#EAF2F8", level=0.36, fs=8.6):
    import matplotlib.patches as mp

    for t0, t1, label in segments:
        ax.add_patch(
            mp.Rectangle((t0, y - level), t1 - t0, 2 * level, facecolor=fc,
                         edgecolor=color, lw=1.1, zorder=3)
        )
        ax.text((t0 + t1) / 2, y, label, ha="center", va="center", fontsize=fs, zorder=4, color="#111111")


def _bus_cells(ax, y, values, dt=10, t0=0, color=PRIMARY, fc="#EAF2F8", level=0.36, fs=8.6):
    segs = [(t0 + i * dt, t0 + (i + 1) * dt, v) for i, v in enumerate(values)]
    _bus_segments(ax, y, segs, color=color, fc=fc, level=level, fs=fs)


def _code_coverage_types(output_dir: Path | None) -> Path:
    """7 代码覆盖率：同一段 if/case 代码上的六种覆盖率计数位置。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, gridspec_kw={"width_ratios": [1.0, 1.3]})
    _blank(ax1, (0, 10), (0, 10), "(a) 同一段代码上的计数位置")
    _box(ax1, 0.3, 2.3, 6.5, 7.1, "", fc="#F7F7F7", ec=GREY, lw=1.0)
    lines = [
        "always_comb begin",
        "  if (en && mode)",
        "    y = a + b;",
        "  else",
        "    y = a - b;",
        "  case (state)",
        "    S0: z = y;",
        "    S1: z = ~y;",
        "  endcase",
        "end",
    ]
    for i, line in enumerate(lines):
        ax1.text(0.5, 9.05 - i * 0.66, line, ha="left", va="center", fontsize=7.8, color="#222222")
    badges = [
        (7.05, 9.05 - 2 * 0.66, "1", PRIMARY),
        (7.05, 9.05 - 4 * 0.66, "2", SECONDARY),
        (7.05, 9.05 - 1 * 0.66, "3", ORANGE),
        (7.05, 9.05 - 5 * 0.66, "4", PURPLE),
    ]
    for x, y, n, c in badges:
        ax1.text(x, y, n, ha="center", va="center", fontsize=7.4, color="white",
                 bbox=dict(boxstyle="circle,pad=0.22", fc=c, ec="none"))
    ax1.text(0.35, 1.5, "5", ha="center", va="center", fontsize=7.4, color="white",
             bbox=dict(boxstyle="circle,pad=0.22", fc=GREEN, ec="none"))
    ax1.text(0.75, 1.5, "翻转：a / b / y 的 0->1 与 1->0 都出现吗", ha="left", va="center", fontsize=7.8)
    ax1.text(0.35, 0.7, "6", ha="center", va="center", fontsize=7.4, color="white",
             bbox=dict(boxstyle="circle,pad=0.22", fc=GREY, ec="none"))
    ax1.text(0.75, 0.7, "路径：en=1,mode=1 与 en=1,mode=0 都走通吗", ha="left", va="center", fontsize=7.8)

    headers = ["编号", "类型", "问什么", "本段例子"]
    rows = [
        ["#1", "行覆盖", "每行执行过吗", "y=a+b、y=a-b 都跑到"],
        ["#2", "分支覆盖", "if/else 都走过吗", "两个分支都命中"],
        ["#3", "条件覆盖", "子条件组合都试过吗", "en && mode 四种组合"],
        ["#4", "状态机覆盖", "状态与跳转都走到吗", "S0、S1 与跳转"],
        ["#5", "翻转覆盖", "0->1 与 1->0 都出现吗", "a/b/y 两种跳变"],
        ["#6", "路径覆盖", "组合路径都走通吗", "两条输入路径"],
    ]
    data = [headers] + rows
    colors = ["#FFF4E0"] * 4 + [c for i in range(6) for c in ["#EAF2F8" if i % 2 == 0 else "#FFFFFF"] * 4]
    heatmap(ax2, [[0] * 4 for _ in data], texts=data, cell_colors=colors, fontsize=7.4)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("(b) 六种代码覆盖率各问什么", fontsize=9.6)
    ax2.set_xlabel("控制流看行/分支/状态机/路径，表达式看条件，信号看翻转", fontsize=8.0)
    return save(fig, "4.9", "verif-code-coverage", output_dir)


def _plan_trace(output_dir: Path | None) -> Path:
    """2.1 验证计划：规格特性 -> 用例 -> 覆盖点 -> 回归 -> 缺陷 的追溯矩阵。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.3)
    cols = ["测试用例", "覆盖点 / bin", "回归通过", "缺陷记录"]
    rows = ["F1 复位释放", "F2 计数使能", "F3 8 位溢出回绕", "F4 valid/ready 握手", "F5 错误注入", "F6 门控时钟"]
    table = [
        ["2 条", "1 个", "是", "0"],
        ["3 条", "2 个", "是", "1"],
        ["2 条", "1 个", "是", "0"],
        ["1 条", "2 个", "否", "1"],
        ["0 条", "0 个", "未跑", "0"],
        ["1 条", "0 个", "否", "0"],
    ]
    green, orange, red, grey = "#DDF2E6", "#FFF4E0", "#FBE5E0", "#F2F2F2"
    colors = [
        green, green, green, green,
        green, green, green, orange,
        green, green, green, green,
        green, green, orange, orange,
        red, red, red, grey,
        green, red, orange, grey,
    ]
    heatmap(ax, [[0] * len(cols) for _ in rows], rows=rows, cols=cols, texts=table,
            cell_colors=colors, fontsize=9)
    ax.set_title("验证计划追溯矩阵：每条规格特性都要追到用例、覆盖点与回归结果", fontsize=10)
    ax.set_xlabel("红格 = 缺口（F5 还没有用例与覆盖点，F6 缺 bin）；黄格 = 未通过或已有缺陷", fontsize=8.6)
    return save(fig, "4.9", "verif-plan-trace", output_dir)


def _sim_flow(output_dir: Path | None) -> Path:
    """3.2 仿真流程：编译 -> 优化 -> 仿真 三步及各自产物。"""
    nodes = flow_nodes([
        ("src", r"设计文件\ntop.v / dut.v / tb_counter.sv", "start"),
        ("comp", r"编译 vlog\n语法检查，生成 work 库"),
        ("opt", r"优化 vopt\n展平层次、加速仿真"),
        ("sim", r"仿真 vsim\nrun -all 推进时间"),
        ("out", r"输出\n波形 + 日志", "end"),
    ])
    nodes.append(("tb", r"Testbench\n时钟与激励",
                  {"shape": "box", "style": "rounded,filled,dashed", "fillcolor": "#FFF9E8", "color": ORANGE}))
    edges = [
        ("src", "comp"),
        ("tb", "comp"),
        ("comp", "opt", "无语法错"),
        ("opt", "sim"),
        ("sim", "out"),
        ("sim", "src", "报错回改", {"style": "dashed", "color": "#D55E00"}),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR")
    return save_dot(dot, "4.9", "verif-sim-flow", output_dir)


def _tb_simple_wave(output_dir: Path | None) -> Path:
    """4.1 简单 Testbench：按代码里的 #delay 画出 clk / rst_n / en / count 波形。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=3.8)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 120, "period": 10},
        {"name": "rst_n", "kind": "levels", "levels": [(0, 20, 0), (20, 120, 1)]},
        {"name": "en", "kind": "levels", "levels": [(0, 30, 0), (30, 120, 1)]},
        {"name": "count[7:0]", "kind": "levels", "levels": [(0, 120, 0)]},
    ]
    timing(
        ax, rows, t_max=120,
        phases=[(0, 20, "复位：count = 00"), (20, 30, "en = 0：保持"),
                (30, 120, "en = 1：每个上升沿加 1")],
    )
    ax.axvline(20, color=ORANGE, ls="--", lw=1.0)
    ax.axvline(30, color=ORANGE, ls="--", lw=1.0)
    ax.text(19, 0.72, "20 ns：rst_n = 1", ha="right", va="center", fontsize=8.4, color=ORANGE)
    ax.text(31, 0.72, "30 ns：en = 1", ha="left", va="center", fontsize=8.4, color=ORANGE)
    segs = [(0, 35, "00")]
    for k in range(1, 10):
        t0 = 35 + (k - 1) * 10
        t1 = min(t0 + 10, 120)
        segs.append((t0, t1, "%02X" % k))
    _bus_segments(ax, -3, segs, color=PRIMARY, fc="#EAF2F8", fs=8.4)
    ax.text(72, 1.08, "en = 1 后第一个上升沿（35 ns）采到 en = 1，count 由 00 变 01；此后每 10 ns 加 1",
            ha="center", va="center", fontsize=8.4, color="#555555")
    ax.set_ylim(-5.15, 1.3)
    ax.set_xlabel("仿真时间 (ns)")
    ax.set_title("简单 Testbench 波形：20 ns 释放复位，30 ns 拉高 en，count 每个上升沿加 1", fontsize=10)
    return save(fig, "4.9", "verif-tb-simple-wave", output_dir)


def _tb_selfcheck(output_dir: Path | None) -> Path:
    """4.2 自检查 Testbench：16 x 16 穷举 + 逐组比对 + 错误计数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, gridspec_kw={"width_ratios": [1.55, 1.0]})
    _blank(ax1, (0, 11), (0, 10), "(a) 自检查流程：每组激励都比对期望值")
    _box(ax1, 0.6, 8.4, 5.2, 1.2, "i = 0..15, j = 0..15\n共 16 x 16 = 256 组", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax1, 0.6, 6.5, 5.2, 1.2, "驱动 a = i, b = j\n#10 等加法器输出稳定", fs=8.0)
    _box(ax1, 0.6, 4.6, 5.2, 1.2, "比对：sum !== a + b ?", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax1, 6.6, 4.6, 3.9, 1.2, "不相等：\\$error\n打印并 errors++", fc="#FBE5E0", ec=SECONDARY, fs=7.8)
    _box(ax1, 0.6, 2.7, 5.2, 1.2, "256 组跑完：errors == 0 ?", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax1, 0.6, 0.6, 2.5, 1.2, "全部通过\nAll tests passed!", fc="#DDF2E6", ec=GREEN, fs=7.8)
    _box(ax1, 3.3, 0.6, 2.5, 1.2, "有失败\nFailed %0d tests", fc="#FBE5E0", ec=SECONDARY, fs=7.8)
    _arr(ax1, (3.2, 8.4), (3.2, 7.7), color=GREY)
    _arr(ax1, (3.2, 6.5), (3.2, 5.8), color=GREY)
    _arr(ax1, (5.8, 5.2), (6.6, 5.2), text="是", color=SECONDARY, toff=(0, 0.08))
    _arr(ax1, (3.2, 4.6), (3.2, 3.9), text="否（相等）", color=GREY, toff=(1.0, -0.1))
    _arr(ax1, (1.85, 2.7), (1.85, 1.8), text="是", color=GREEN, toff=(0.3, -0.1))
    _arr(ax1, (4.55, 2.7), (4.55, 1.8), text="否", color=SECONDARY, toff=(0.3, -0.1))
    ax1.text(6.9, 2.9, "循环回到下一组\n直到 256 组跑完", fontsize=8.0, color="#555555", ha="center", va="center")
    ax2.imshow(np.ones((16, 16)), origin="lower", cmap="Blues", vmin=0, vmax=1.7, extent=(-0.5, 15.5, -0.5, 15.5))
    for i in range(1, 16):
        ax2.axhline(i - 0.5, color="white", lw=0.4)
        ax2.axvline(i - 0.5, color="white", lw=0.4)
    ax2.set_xticks([0, 5, 10, 15])
    ax2.set_yticks([0, 5, 10, 15])
    ax2.set_xlabel("b = j (0..15)")
    ax2.set_ylabel("a = i (0..15)")
    ax2.set_title("(b) 256 组全部穷举\n不靠随机碰运气", fontsize=9.5)
    return save(fig, "4.9", "verif-tb-selfcheck", output_dir)


def _direct_random(output_dir: Path | None) -> Path:
    """5.2 随机测试：定向打边界、约束随机扫合法区、约束切掉非法区。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, gridspec_kw={"width_ratios": [1.15, 1.0]})
    hit = np.ones((16, 16))
    hit[0:5, 0:5] = 0.0
    ax1.imshow(hit, origin="lower", cmap="Blues", vmin=0, vmax=1.7, extent=(-0.5, 15.5, -0.5, 15.5))
    ax1.add_patch(Rectangle((-0.5, -0.5), 5, 5, fill=False, edgecolor=SECONDARY, lw=1.8))
    for b, a, label, off, ha in ((1, 15, "15 + 1：进位", (8, -14), "left"),
                                 (15, 15, "15 + 15", (-8, -18), "right"),
                                 (0, 0, "缺口：0 + 0 待补", (10, 10), "left")):
        ax1.plot([b], [a], marker="*", ms=11, color=ORANGE, mec="black", zorder=4)
        ax1.annotate(label, xy=(b, a), xytext=off, textcoords="offset points", fontsize=7.6,
                     color="#333333", ha=ha)
    ax1.set_xticks([0, 5, 10, 15])
    ax1.set_yticks([0, 5, 10, 15])
    ax1.set_xlabel("b（第二个操作数）0..15")
    ax1.set_ylabel("a（第一个操作数）0..15")
    ax1.set_title("(a) 4 位加法输入空间：随机覆盖 231/256，定向打边界", fontsize=9.3)

    rows = ["data = 0", "data != 0"]
    cols = ["addr%4=0", "addr%4=1", "addr%4=2", "addr%4=3"]
    table = [["切掉", "切掉", "切掉", "切掉"], ["合法", "切掉", "切掉", "切掉"]]
    red, green = "#FBE5E0", "#DDF2E6"
    colors = [red, red, red, red, green, red, red, red]
    heatmap(ax2, [[0] * 4 for _ in range(2)], rows=rows, cols=cols, texts=table, cell_colors=colors, fontsize=8.4)
    ax2.set_title("(b) 约束切掉非法区：addr 对齐 4 字节且 data 非零", fontsize=9.3)
    ax2.set_xlabel("绿 = 约束放行；红 = 被约束切掉，随机永远采不到", fontsize=8.0)
    fig.suptitle("直接测试与约束随机测试：一个打边界，一个扫合法区", fontsize=10.5, y=1.03)
    return save(fig, "4.9", "verif-direct-random", output_dir)


def _cover_cross(output_dir: Path | None) -> Path:
    """6.1 功能覆盖率模型：fifo_level 与 (wr_en, rd_en) 的交叉覆盖网格。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.4)
    rows = ["low [0:3]", "mid [4:11]", "high [12:15]", "full 16"]
    cols = ["wr=0, rd=0", "wr=0, rd=1", "wr=1, rd=0", "wr=1, rd=1"]
    hit = [
        [1, 1, 1, 0],
        [1, 1, 1, 1],
        [1, 1, 1, 1],
        [1, 1, 1, 0],
    ]
    green, red = "#DDF2E6", "#FBE5E0"
    texts = [["命中" if v else "缺口" for v in row] for row in hit]
    colors = [green if v else red for row in hit for v in row]
    heatmap(ax, hit, rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=9)
    ax.set_title("fifo_level 与 (wr_en, rd_en) 的交叉覆盖：14/16 命中，2 格有 bin 但未命中", fontsize=10)
    ax.set_xlabel("行 = fifo_level 的四个 bin（low/mid/high/full），列 = 写使能与读使能的四种组合", fontsize=8.6)
    return save(fig, "4.9", "verif-cover-cross", output_dir)


def _cover_metrics(output_dir: Path | None) -> Path:
    """6.2 覆盖率指标：bin / 交叉 / 转换三种覆盖率的分子分母。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.2, height=3.3)
    green, red = "#DDF2E6", "#FBE5E0"
    heatmap(ax1, [[0], [0], [0], [0]], rows=["low [0:3]", "mid [4:11]", "high [12:15]", "full 16"],
            cols=["命中次数"], texts=[["12 次"], ["40 次"], ["9 次"], ["3 次"]],
            cell_colors=[green] * 4, fontsize=8.8)
    ax1.set_title("Bin 覆盖率：4/4 = 100%", fontsize=9.6)
    heatmap(ax2, [[0, 0], [0, 0]], rows=["wr=0", "wr=1"], cols=["rd=0", "rd=1"],
            texts=[["命中", "命中"], ["命中", "缺口"]],
            cell_colors=[green, green, green, red], fontsize=8.8)
    ax2.set_title("交叉覆盖率：3/4 = 75%", fontsize=9.6)
    heatmap(ax3, [[0], [0], [0], [0]], rows=["wr 0->1", "wr 1->0", "rd 0->1", "rd 1->0"],
            cols=["是否出现"], texts=[["命中"], ["命中"], ["命中"], ["缺口"]],
            cell_colors=[green, green, green, red], fontsize=8.8)
    ax3.set_title("转换覆盖率：3/4 = 75%", fontsize=9.6)
    fig.suptitle("三种覆盖率指标：分母是计划里的格子，分子是仿真真正采到的", fontsize=10.5, y=1.03)
    return save(fig, "4.9", "verif-cover-metrics", output_dir)


def _alu_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：4 位 ALU 加法测试的激励、采样、比对与覆盖率缺口（231/256 = 90.2%）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8, gridspec_kw={"width_ratios": [2.0, 1.0]})
    rows = [
        {"name": "clk", "kind": "clk", "t0": -5, "t1": 50, "period": 10},
        {"name": "a[3:0]", "kind": "levels", "levels": [(0, 50, 0)]},
        {"name": "b[3:0]", "kind": "levels", "levels": [(0, 50, 0)]},
        {"name": "op", "kind": "levels", "levels": [(0, 50, 0)]},
        {"name": "sum[3:0]", "kind": "levels", "levels": [(0, 50, 0)]},
        {"name": "carry", "kind": "levels", "levels": [(0, 50, 0)]},
        {"name": "scoreboard", "kind": "levels", "levels": [(0, 50, 0)]},
    ]
    timing(ax1, rows, t_max=50, marks=[(10, "monitor 在下一上升沿采样")],
           phases=[(0, 10, "定向：F + 1"), (10, 50, "约束随机事务")])
    _bus_cells(ax1, -1, ["F", "3", "9", "C", "2"])
    _bus_cells(ax1, -2, ["1", "4", "2", "F", "5"])
    _bus_cells(ax1, -3, ["ADD", "ADD", "SUB", "ADD", "ADD"], fs=7.4)
    _bus_cells(ax1, -4, ["0", "7", "7", "B", "7"])
    _bus_cells(ax1, -5, ["1", "0", "0", "1", "0"])
    _bus_cells(ax1, -6, ["一致", "一致", "一致", "一致", "一致"], color=GREEN, fc="#E8F5EE", fs=7.6)
    ax1.add_patch(Rectangle((0, -5.4), 10, 4.9, fill=False, edgecolor=ORANGE, lw=1.4, zorder=5))
    ax1.set_xlabel("仿真时间 (ns)，每格 10 ns = 1 拍")
    ax1.set_title("(a) 激励到比对：F+1 进位，随后随机事务逐拍比对", fontsize=9.3)

    hit = np.ones((16, 16))
    hit[0:5, 0:5] = 0.0
    ax2.imshow(hit, origin="lower", cmap="Blues", vmin=0, vmax=1.7, extent=(-0.5, 15.5, -0.5, 15.5))
    ax2.add_patch(Rectangle((-0.5, -0.5), 5, 5, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax2.plot([1], [15], marker="*", ms=11, color=ORANGE, mec="black", zorder=4)
    ax2.annotate("定向 15+1", xy=(1, 15), xytext=(4.5, 13.0), fontsize=7.8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xticks([0, 5, 10, 15])
    ax2.set_yticks([0, 5, 10, 15])
    ax2.set_xlabel("b 0..15")
    ax2.set_ylabel("a 0..15")
    ax2.set_title("(b) a x b 交叉覆盖\n231/256 = 90.2%\n缺口 25 格在 a=0, b=0 附近", fontsize=9.2)
    return save(fig, "4.9", "verif-alu-walkthrough", output_dir)


def _sva_window(output_dir: Path | None) -> Path:
    """8.1 SVA 并发断言：req |=> ##[1:5] ack 的窗口与通过/失败/空成功。"""
    fig, axes = panel_grid(3, ncols=1, width=9.0, height=1.9)

    def draw(ax, req_levels, ack_levels, title, color, extra_marks=()):
        rows = [
            {"name": "clk", "kind": "clk", "t0": -0.5, "t1": 8.5, "period": 1},
            {"name": "req", "kind": "levels", "levels": req_levels},
            {"name": "ack", "kind": "levels", "levels": ack_levels},
        ]
        ax.axvspan(3, 8, color="#FFF4E0", alpha=0.55, lw=0, zorder=0)
        timing(ax, rows, t_max=8.5, marks=list(extra_marks))
        ax.text(5.5, -2.65, "ack 允许窗口：第 3~7 拍", ha="center", va="center", fontsize=8.2, color=ORANGE)
        ax.set_title(title, fontsize=9.2, color=color, loc="left")
        ax.set_xlabel("")

    draw(axes[0],
         [(0, 1, 0), (1, 2, 1), (2, 8.5, 0)],
         [(0, 3, 0), (3, 4, 1), (4, 8.5, 0)],
         "(a) 通过：req 第 1 拍有效，ack 第 3 拍出现，落在窗口内", GREEN,
         extra_marks=[(1, "req"), (3, "ack")])
    draw(axes[1],
         [(0, 1, 0), (1, 2, 1), (2, 8.5, 0)],
         [(0, 8.5, 0)],
         "(b) 失败：第 3~7 拍 ack 一直为 0，窗口结束时判失败", SECONDARY,
         extra_marks=[(1, "req"), (7, "窗口结束")])
    draw(axes[2],
         [(0, 8.5, 0)],
         [(0, 8.5, 0)],
         "(c) 空成功：req 从未有效，断言判通过，但其实什么也没检查", ORANGE)
    axes[-1].set_xlabel("时钟拍数（每格 1 拍）")
    fig.suptitle("req |=> ##[1:5] ack：|=> 等价于 |-> ##1，所以 req 第 1 拍有效后，ack 允许落在第 3~7 拍",
                 fontsize=10.2, y=1.02)
    return save(fig, "4.9", "verif-sva-window", output_dir)


def _assert_types(output_dir: Path | None) -> Path:
    """8.2 断言类型：立即断言在过程块执行处判，并发断言按时钟沿跨拍判。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, gridspec_kw={"width_ratios": [1.35, 1.0]})
    rows = [
        {"name": "clk", "kind": "clk", "t0": -0.5, "t1": 6.5, "period": 1},
        {"name": "req", "kind": "levels", "levels": [(0, 1, 0), (1, 2, 1), (2, 6.5, 0)]},
        {"name": "ack", "kind": "levels", "levels": [(0, 3, 0), (3, 4, 1), (4, 6.5, 0)]},
    ]
    ax1.axvspan(2.5, 5.5, color="#FFF4E0", alpha=0.55, lw=0, zorder=0)
    timing(ax1, rows, t_max=6.5, marks_bottom=True,
           marks=[(1, "立即：当拍判"), (3, "并发：跨拍判")])
    ax1.set_xlabel("时钟拍数（每格 1 拍）")
    ax1.set_title("(a) 执行点：立即断言在过程块执行处，并发断言按时钟沿跨拍判", fontsize=9.2)

    _blank(ax2, (0, 10), (0, 10), "(b) 四种断言各管什么")
    _box(ax2, 0.3, 5.4, 4.4, 3.6, "立即断言\nassert (expr)\n语句执行处立刻判", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _box(ax2, 5.3, 5.4, 4.4, 3.6, "并发断言\nassert property\n时钟沿按序列判", fc="#DDF2E6", ec=GREEN, fs=8.4)
    _box(ax2, 0.3, 1.0, 4.4, 3.6, "假设断言\nassume property\n约束输入激励", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax2, 5.3, 1.0, 4.4, 3.6, "覆盖断言\ncover property\n记录序列是否发生", fc="#F3E8F2", ec=PURPLE, fs=8.4)
    return save(fig, "4.9", "verif-assert-types", output_dir)


def _formal_space(output_dir: Path | None) -> Path:
    """9.1 形式验证方法：模型检查穷举可达状态 vs 动态仿真只走一条路径。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.8, height=4.8)
    pos = {
        "S0": (0.8, 2.1), "S1": (2.2, 3.5), "S2": (2.2, 0.8),
        "S3": (3.7, 4.3), "S4": (3.7, 2.4), "S5": (3.7, 0.3),
        "S6": (5.2, 3.6), "S7": (5.2, 1.7), "S8": (5.2, -0.2),
        "S9": (6.8, 2.9),
    }
    edges = [
        ("S0", "S1"), ("S0", "S2"), ("S1", "S3"), ("S1", "S4"),
        ("S2", "S4"), ("S2", "S5"), ("S3", "S6"), ("S4", "S7"),
        ("S5", "S7"), ("S5", "S8"), ("S6", "S9"), ("S7", "S9"), ("S8", "S5"),
    ]
    sim_edges = {("S0", "S1"), ("S1", "S4"), ("S4", "S7")}
    for a, b in edges:
        p0, p1 = pos[a], pos[b]
        hot = (a, b) in sim_edges
        ax.add_patch(mp.FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=10,
            color=ORANGE if hot else "#BBBBBB", lw=2.2 if hot else 1.1,
            shrinkA=14, shrinkB=14, connectionstyle="arc3,rad=0.08", zorder=1,
        ))
    for name, (x, y) in pos.items():
        if name == "S9":
            fc, ec = "#FBE5E0", SECONDARY
        elif name == "S0":
            fc, ec = "#FFF4E0", ORANGE
        else:
            fc, ec = "#DDF2E6", GREEN
        ax.add_patch(mp.Circle((x, y), 0.34, facecolor=fc, edgecolor=ec, lw=1.5, zorder=3))
        ax.text(x, y, name, ha="center", va="center", fontsize=8.0, zorder=4, color="#111111")
    ax.text(0.8, 2.62, "复位", ha="center", va="bottom", fontsize=8.2, color=ORANGE)
    ax.text(7.25, 2.9, "P 不成立\n给出反例", ha="left", va="center", fontsize=8.2, color=SECONDARY)
    ax.text(2.95, 3.3, "仿真路径", ha="center", va="center", fontsize=8.0, color=ORANGE)
    ax.text(0.0, -0.95, "橙色粗箭头：动态仿真只走一条输入序列的路径（S0 -> S1 -> S4 -> S7），没碰到 S9",
            fontsize=8.4, color=ORANGE)
    ax.text(0.0, -1.4, "灰色细箭头：模型检查从 S0 出发穷举所有可达状态与转移；绿色圆满足属性 P，红色圆违反 P",
            fontsize=8.4, color="#333333")
    ax.text(0.0, -1.85, "状态数随寄存器位数指数增长（状态爆炸），工程上配合假设、抽象与分解来控制规模",
            fontsize=8.4, color="#555555")
    ax.set_xlim(-0.1, 8.7)
    ax.set_ylim(-2.1, 4.9)
    ax.axis("off")
    ax.set_title("模型检查 vs 动态仿真：穷举可达状态，才能确认每个状态都满足属性 P", fontsize=10)
    return save(fig, "4.9", "verif-formal-space", output_dir)


def _ec_cones(output_dir: Path | None) -> Path:
    """10 等价性检查：按寄存器切锥，逐锥比较 RTL 与门级网表的锥输出。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    _blank(ax, (0, 12), (0, 6.4), "等价性检查（EC）：按寄存器切锥，逐锥证明 RTL 与门级网表一致")
    ax.text(0.3, 5.75, "RTL（行为描述）", fontsize=9.5, color=PRIMARY, ha="left")
    ax.text(6.2, 5.75, "门级网表（综合后）", fontsize=9.5, color=PRIMARY, ha="left")
    _box(ax, 0.3, 4.5, 1.3, 0.9, "输入\na, b", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _box(ax, 1.9, 4.5, 2.1, 0.9, "组合逻辑锥 1\nf(a, b)", fs=8.4)
    _box(ax, 4.3, 4.5, 1.2, 0.9, "DFF\nR1", fc="#DDF2E6", ec=GREEN, fs=8.4)
    _arr(ax, (1.6, 4.95), (1.9, 4.95), color=GREY, lw=1.2)
    _arr(ax, (4.0, 4.95), (4.3, 4.95), color=GREY, lw=1.2)
    _arr(ax, (5.5, 4.95), (5.9, 4.95), color=GREY, lw=1.2)
    ax.text(5.95, 5.08, "q", fontsize=8.4, color="#333333")

    _box(ax, 6.2, 4.5, 1.2, 0.9, "输入\na, b", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _box(ax, 7.7, 4.5, 2.0, 0.9, "AND2 / OR2\n映射后的门", fs=8.4)
    _box(ax, 10.0, 4.5, 1.2, 0.9, "DFF\nR1'", fc="#DDF2E6", ec=GREEN, fs=8.4)
    _arr(ax, (7.4, 4.95), (7.7, 4.95), color=GREY, lw=1.2)
    _arr(ax, (9.7, 4.95), (10.0, 4.95), color=GREY, lw=1.2)
    _arr(ax, (11.2, 4.95), (11.6, 4.95), color=GREY, lw=1.2)
    ax.text(11.62, 5.08, "q'", fontsize=8.4, color="#333333")

    for x in (4.25, 9.95):
        ax.plot([x, x], [4.35, 5.55], ls="--", color=ORANGE, lw=1.2)
    ax.text(4.25, 5.62, "按寄存器切锥", ha="center", fontsize=8.2, color=ORANGE)

    _box(ax, 1.9, 2.3, 2.1, 0.9, "RTL 锥输出", fs=8.4)
    _box(ax, 5.0, 2.2, 2.0, 1.1, "逐锥 XOR\n恒为 0 ?", fc="#FFF6CC", ec=ORANGE, fs=8.6)
    _box(ax, 7.7, 2.3, 2.0, 0.9, "网表锥输出", fs=8.4)
    _arr(ax, (2.95, 4.5), (2.95, 3.2), color=PRIMARY, lw=1.3)
    _arr(ax, (8.7, 4.5), (8.7, 3.2), color=PRIMARY, lw=1.3)
    _arr(ax, (4.0, 2.75), (5.0, 2.75), color=PRIMARY, lw=1.3)
    _arr(ax, (7.7, 2.75), (7.0, 2.75), color=PRIMARY, lw=1.3)
    ax.text(5.85, 3.55, "同一个寄存器的锥输出一一配对", ha="center", fontsize=8.2, color="#555555")

    _box(ax, 0.5, 0.75, 3.2, 0.9, "1. 按寄存器切锥\nDFF 的 D 端 = 一个锥", fs=8.0)
    _box(ax, 4.1, 0.75, 3.4, 0.9, "2. 一一配对\nRTL 与网表对应寄存器", fs=8.0)
    _box(ax, 7.9, 0.75, 3.5, 0.9, "3. 证明 XOR 恒 0\n不跑激励，直接证等价", fs=8.0)
    _arr(ax, (3.7, 1.2), (4.1, 1.2), color=GREY, lw=1.2)
    _arr(ax, (7.5, 1.2), (7.9, 1.2), color=GREY, lw=1.2)
    ax.text(6.0, 0.3, "EC 不需要测试激励，所以比仿真快；但它只回答“两者等价吗”，不回答“功能是否符合规格”",
            ha="center", fontsize=8.3, color="#555555")
    return save(fig, "4.9", "verif-ec-cones", output_dir)


def _uvm_tree(output_dir: Path | None) -> Path:
    """12.2 UVM 核心组件：test -> env -> agent/scoreboard 的组件树与事务流。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    _blank(ax, (0, 12), (0, 8.2),
           "UVM 核心组件树：env 里放 agent 与 scoreboard，agent 封装 driver / monitor / sequencer")
    _box(ax, 4.7, 7.1, 2.6, 0.75, "my_test\nuvm_test", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax, 4.7, 5.7, 2.6, 0.75, "uvm_env\n验证环境", fs=8.4)
    _box(ax, 1.6, 4.2, 2.6, 0.75, "uvm_agent\n封装一组组件", fs=8.4)
    _box(ax, 6.9, 4.2, 2.8, 0.75, "uvm_scoreboard\n比对期望与实测", fc="#DDF2E6", ec=GREEN, fs=8.2)
    _box(ax, 0.3, 2.7, 2.3, 0.75, "uvm_sequencer\n管理事务序列", fs=8.2)
    _box(ax, 2.9, 2.7, 2.1, 0.75, "uvm_driver\n驱动到 DUT", fs=8.2)
    _box(ax, 5.3, 2.7, 2.1, 0.75, "uvm_monitor\n采样接口", fs=8.2)
    _box(ax, 0.3, 1.0, 2.3, 0.75, "uvm_sequence\n事务序列", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _box(ax, 3.0, 1.0, 2.0, 0.75, "DUT\n被测设计", fc="#DDF2E6", ec=GREEN, fs=8.2)

    for p0, p1 in (
        ((6.0, 7.1), (6.0, 6.45)),
        ((5.4, 5.7), (2.9, 4.95)),
        ((6.6, 5.7), (8.2, 4.95)),
        ((2.9, 4.2), (1.5, 3.45)),
        ((2.9, 4.2), (3.95, 3.45)),
        ((2.9, 4.2), (6.3, 3.45)),
    ):
        _arr(ax, p0, p1, color=GREY, lw=1.1)
    _arr(ax, (1.45, 1.75), (1.45, 2.7), text="item", color=ORANGE, lw=1.4, toff=(0.35, 0.0))
    _arr(ax, (2.6, 3.08), (2.9, 3.08), color=ORANGE, lw=1.4)
    _arr(ax, (4.0, 2.7), (4.0, 1.75), text="引脚", color=ORANGE, lw=1.4, toff=(0.35, -0.05))
    _arr(ax, (5.0, 1.6), (5.5, 2.7), text="采样", color=ORANGE, lw=1.4, toff=(0.35, 0.0))
    _arr(ax, (7.0, 3.45), (7.8, 4.2), text="observed", color=ORANGE, lw=1.4, toff=(0.2, -0.32))
    ax.text(0.0, 0.25, "方框 = uvm_component，由 build_phase 逐层创建成树；橙色箭头 = 事务在组件间流动",
            fontsize=8.4, color="#555555")
    return save(fig, "4.9", "verif-uvm-tree", output_dir)


def _uvm_connect(output_dir: Path | None) -> Path:
    """12.3 UVM 基本结构：build_phase 建子组件，connect_phase 连 TLM 端口。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, gridspec_kw={"width_ratios": [1.0, 1.15]})
    _blank(ax1, (0, 10), (0, 10), "(a) build_phase：逐层创建子组件")
    _box(ax1, 3.0, 7.4, 4.0, 1.0, "my_agent", fc="#EAF2F8", ec=PRIMARY, fs=8.8)
    _box(ax1, 0.4, 4.6, 2.8, 1.0, "my_driver", fs=8.2)
    _box(ax1, 3.6, 4.6, 2.8, 1.0, "my_monitor", fs=8.2)
    _box(ax1, 6.8, 4.6, 2.8, 1.0, "my_sequencer", fs=8.0)
    _arr(ax1, (5.0, 7.4), (1.8, 5.6), text="create", color=GREY, lw=1.1, toff=(0.1, 0.0))
    _arr(ax1, (5.0, 7.4), (5.0, 5.6), color=GREY, lw=1.1)
    _arr(ax1, (5.0, 7.4), (8.2, 5.6), text="create", color=GREY, lw=1.1, toff=(0.1, 0.0))
    ax1.text(5.0, 2.7, "new() 先建父组件\nbuild_phase 里再 create 三个子组件", ha="center", va="center",
             fontsize=8.2, color="#555555")

    _blank(ax2, (0, 12), (0, 10), "(b) connect_phase：把两个端口接起来")
    _box(ax2, 0.6, 5.6, 4.0, 1.6, "my_sequencer\nseq_item_export", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _box(ax2, 7.4, 5.6, 4.0, 1.6, "my_driver\nseq_item_port", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _arr(ax2, (4.6, 6.4), (7.4, 6.4), text="事务 item", color=ORANGE, lw=1.5, toff=(0.0, 0.12))
    ax2.text(6.0, 4.4, "driver.seq_item_port.connect(\nsequencer.seq_item_export)", ha="center", va="center",
             fontsize=7.8, color="#333333")
    ax2.text(6.0, 2.4, "connect 只接线、不创建组件；\n事务从 sequencer 取到 driver，再摆成引脚波形",
             ha="center", va="center", fontsize=8.2, color="#555555")
    return save(fig, "4.9", "verif-uvm-connect", output_dir)


def _uvm_phases(output_dir: Path | None) -> Path:
    """12.4 UVM Phase：九个 phase 的时间顺序、耗时属性与遍历方向。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=3.6)
    _blank(ax, (0, 15), (0, 6.4),
           "UVM Phase 顺序：build 建组件 -> connect 连线 -> run 跑仿真 -> check 比对 -> report 出报告")
    specs = [
        (0.2, 1.4, "build_\nphase\n建组件", "#EAF2F8", PRIMARY),
        (1.75, 1.4, "connect_\nphase\n连端口", "#EAF2F8", PRIMARY),
        (3.3, 1.7, "end_of_\nelaboration\n显示配置", "#EAF2F8", PRIMARY),
        (5.15, 1.7, "start_of_\nsimulation\n仿真前准备", "#EAF2F8", PRIMARY),
        (7.0, 2.4, "run_phase\n主仿真（并行）", "#FFF4E0", ORANGE),
        (9.55, 1.3, "extract_\nphase\n提结果", "#EAF2F8", PRIMARY),
        (11.0, 1.3, "check_\nphase\n查结果", "#EAF2F8", PRIMARY),
        (12.45, 1.3, "report_\nphase\n出报告", "#EAF2F8", PRIMARY),
        (13.9, 0.9, "final_\nphase", "#EAF2F8", PRIMARY),
    ]
    for x, w, text, fc, ec in specs:
        _box(ax, x, 3.0, w, 1.5, text, fc=fc, ec=ec, fs=7.6, lw=1.6 if ec == ORANGE else 1.2)
    ax.plot([0.2, 6.85], [5.05, 5.05], color=GREY, lw=1.0)
    ax.plot([9.55, 14.8], [5.05, 5.05], color=GREY, lw=1.0)
    ax.text(3.5, 5.25, "function phase：不消耗仿真时间", ha="center", fontsize=8.4, color="#555555")
    ax.text(12.1, 5.25, "function phase：不消耗仿真时间", ha="center", fontsize=8.4, color="#555555")
    ax.text(8.2, 5.25, "task phase：唯一消耗仿真时间", ha="center", fontsize=8.4, color=ORANGE)
    ax.text(0.9, 2.55, "遍历：自顶向下", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(2.45, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(4.15, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(6.0, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(8.2, 2.55, "所有组件并行运行", ha="center", fontsize=7.8, color=ORANGE)
    ax.text(10.2, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(11.65, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(13.1, 2.55, "自底向上", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(14.35, 2.55, "自底", ha="center", fontsize=7.4, color=PRIMARY)
    _arr(ax, (0.2, 1.5), (14.8, 1.5), color=GREY, lw=1.3)
    ax.text(7.5, 1.8, "仿真时间轴：只有 run_phase 推进仿真时间，其余 phase 都在同一时刻瞬间完成",
            ha="center", fontsize=8.4, color="#555555")
    return save(fig, "4.9", "verif-uvm-phases", output_dir)


def _coverify(output_dir: Path | None) -> Path:
    """13 软硬件协同验证：硬件加速、虚拟原型、混合仿真三种方式对比。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.0)
    _blank(ax, (0, 15.2), (0, 7.4),
           "软硬件协同验证：三种方式都在流片前把软件跑起来，速度与精度互相取舍")
    groups = [
        (0.4, "硬件加速仿真", "FPGA 原型 / 加速器\nRTL 映射到真实硬件", "#FFF4E0", ORANGE,
         "速度：MHz 级，接近真实硬件\n代价：要综合与移植，调试可见性差"),
        (5.3, "虚拟原型", "虚拟原型\n软件模型模拟硬件", "#EAF2F8", PRIMARY,
         "速度：最快，软件可提前开发\n代价：精度取决于模型，时序不一定真"),
        (10.2, "混合仿真", "关键模块用 RTL\n其余用软件模型", "#F3E8F2", PURPLE,
         "速度：折中，按需选精度\n代价：RTL 与模型之间要做接口适配"),
    ]
    for x, head, model, fc, ec, note in groups:
        _box(ax, x, 6.0, 4.2, 0.85, head, fc=fc, ec=ec, fs=9.0)
        _box(ax, x + 0.1, 4.2, 1.7, 1.1, "软件\n驱动 / OS", fc="#F7F7F7", ec=GREY, fs=8.0)
        _box(ax, x + 2.1, 4.2, 2.0, 1.1, model, fc=fc, ec=ec, fs=7.8)
        _arr(ax, (x + 1.8, 4.75), (x + 2.1, 4.75), color=GREY, lw=1.2)
        ax.text(x + 2.1, 3.0, note, ha="center", va="center", fontsize=7.9, color="#333333", linespacing=1.5)
    ax.text(7.6, 0.8, "越靠真实硬件越慢越贵、越靠软件模型越快越省；按“要验证什么”在三种方式之间取舍",
            ha="center", fontsize=8.6, color="#555555")
    return save(fig, "4.9", "verif-coverify", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TB_DOT, "4.9", "tb-dataflow", output_dir),
        save_dot(COV_DOT, "4.9", "coverage-regression", output_dir),
        _plan_trace(output_dir),
        _sim_flow(output_dir),
        _tb_simple_wave(output_dir),
        _tb_selfcheck(output_dir),
        _direct_random(output_dir),
        _code_coverage_types(output_dir),
        _cover_cross(output_dir),
        _cover_metrics(output_dir),
        _alu_walkthrough(output_dir),
        _sva_window(output_dir),
        _assert_types(output_dir),
        _formal_space(output_dir),
        _ec_cones(output_dir),
        _uvm_tree(output_dir),
        _uvm_connect(output_dir),
        _uvm_phases(output_dir),
        _coverify(output_dir),
    ]
