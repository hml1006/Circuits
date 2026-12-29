"""4.6 RTL 进阶：三级流水线的时空图与 FSM、流水线、FIFO、跨时钟域、复位图解。"""

from pathlib import Path

import numpy as np

from common import OKABE_ITO, PRIMARY, SECONDARY, ACCENT, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, heatmap, panel_grid, save, timing

CHAPTERS = ["4.6"]


def _pipeline_spacetime(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    cycles = 7
    stages = ["第 1 级\n输入寄存", "第 2 级\n部分和", "第 3 级\n最终和"]
    colors = [PRIMARY, SECONDARY, ACCENT]
    fills = ["#DCEBF7", "#FBE3D6", "#DDF0E8"]

    ax.set_xlim(0, cycles + 1.2)
    ax.set_ylim(0, len(stages) + 1.5)
    ax.axis("off")
    ax.set_title("三级流水线时空图：4 个数据依次流过", fontsize=13, fontweight="bold", pad=10)

    for c in range(cycles):
        ax.text(c + 0.5, len(stages) + 0.95, f"C{c + 1}", ha="center", va="center", fontsize=10)
        if c > 0:
            ax.plot([c, c], [0.25, len(stages) + 0.25], color=OKABE_ITO["grey"],
                    linewidth=0.6, linestyle=":")

    for r, (name, ec, fc) in enumerate(zip(stages, colors, fills)):
        y = len(stages) - 1 - r
        ax.text(-0.15, y + 0.5, name, ha="right", va="center", fontsize=9.5)

    # 每个数据在 3 个连续周期依次经过 3 级
    for item in range(4):
        label = chr(ord("A") + item)
        for s in range(3):
            c = item + s
            y = len(stages) - 1 - s
            ax.add_patch(
                FancyBboxPatch((c + 0.08, y + 0.1), 0.84, 0.8,
                               boxstyle="round,pad=0.02", facecolor=fills[s],
                               edgecolor=colors[s], linewidth=1.2)
            )
            ax.text(c + 0.5, y + 0.5, f"{label}{s + 1}", ha="center", va="center", fontsize=9)

    ax.annotate("", xy=(3.05, 0.02), xytext=(0.08, 0.02),
                arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.2})
    ax.text(1.55, -0.18, "延迟 = 3 个周期（同一数据从进到出）",
            ha="center", va="top", fontsize=9, color=SECONDARY)

    ax.annotate("", xy=(7.0, 3.18), xytext=(3.0, 3.18),
                arrowprops={"arrowstyle": "<->", "color": PRIMARY, "lw": 1.2})
    ax.text(5.0, 3.36, "稳态后每个周期出一个结果",
            ha="center", va="bottom", fontsize=9, color=PRIMARY)

    ax.text(cycles + 0.55, 0.45, "A1/B1… 表示\n数据 A 的第 1/2/3 级",
            fontsize=8.5, color=OKABE_ITO["grey"], ha="left", va="center")

    return save_svg(fig, "4.6", "pipeline-spacetime", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.6）：FSM / 流水线 / FIFO / 跨时钟域 / 复位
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


def _fsm_encoding(output_dir: Path | None) -> Path:
    """1.1 状态编码：二进制 2 位 vs 独热 3 位。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.2)
    _blank(ax, (0, 15.2), (0, 7.6), "状态编码：二进制 2 位 vs 独热 3 位", fs=10.5)
    ax.text(0.2, 6.25, "二进制编码\n(2 位/状态)", fontsize=9.2, color=PRIMARY, va="center")
    for (name, bits), x in zip([("IDLE", "00"), ("READ", "01"), ("WRITE", "10")], [2.4, 5.4, 8.4]):
        ax.text(x + 0.42, 7.0, name, ha="center", fontsize=9)
        for i, b in enumerate(bits):
            _box(ax, x + i * 0.9, 5.85, 0.82, 0.75, b, fc="#EAF2F8", ec=PRIMARY, fs=10)
    ax.text(11.2, 6.2, "省寄存器面积\n多一个译码器", fontsize=8.6, color="#333333", va="center")
    ax.text(0.2, 2.6, "独热编码\n(1 位/状态)", fontsize=9.2, color=SECONDARY, va="center")
    for (name, bits), x in zip([("IDLE", "001"), ("READ", "010"), ("WRITE", "100")], [2.4, 5.4, 8.4]):
        ax.text(x + 1.3, 3.35, name, ha="center", fontsize=9)
        for i, b in enumerate(bits):
            fc = "#FDE8D7" if b == "1" else "#F7F7F7"
            ec = SECONDARY if b == "1" else GREY
            _box(ax, x + i * 0.9, 2.2, 0.82, 0.75, b, fc=fc, ec=ec, fs=10)
    ax.text(11.2, 2.55, "每位直接是状态标志\n译码快，FPGA 常用", fontsize=8.6, color="#333333", va="center")
    ax.text(7.0, 0.55, "同一个状态用 2 位还是 3 位表示：位数、译码复杂度和翻转功耗之间的取舍",
            ha="center", fontsize=8.6, color="#555555")
    return save(fig, "4.6", "fsm-encoding", output_dir)


def _fsm_state_three_block(output_dir: Path | None) -> Path:
    """1.2 三段式 FSM：真状态转移图 + 三段式结构框。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.0)
    _blank(ax1, (0, 10), (0, 8), "真状态转移图：边上条件，节点内输出", fs=10)
    _box(ax1, 1.0, 5.2, 2.4, 1.4, "IDLE\ndata_out=0\nvalid=0", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax1, 6.6, 5.2, 2.4, 1.4, "READ\ndata_out=data_in\nvalid=0", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax1, 3.8, 1.6, 2.4, 1.4, "WRITE\nvalid=1", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _arr(ax1, (0.2, 6.9), (1.0, 6.1), "rst_n=0", color=ORANGE, fs=8.2, toff=(0, 0.12))
    _arr(ax1, (3.4, 5.9), (6.6, 5.9), "start=1", color=PRIMARY, fs=8.4, toff=(0, 0.12))
    _arr(ax1, (7.0, 5.2), (5.8, 3.0), "done=1", color=PRIMARY, fs=8.4, toff=(0.15, 0.1))
    _arr(ax1, (4.2, 3.0), (2.8, 5.2), "done=1", color=PRIMARY, fs=8.4, toff=(-0.15, 0.1))
    _arr(ax1, (7.0, 6.65), (8.6, 6.65), "done=0", color=GREY, fs=8.0, rad=-1.1, toff=(0, 0.3))
    _arr(ax1, (5.4, 1.5), (4.6, 1.5), "done=0", color=GREY, fs=8.0, rad=-1.1, toff=(0, -0.55))
    ax1.text(5.0, 0.35, "自环：done=0 时保持原状态", ha="center", fontsize=8.2, color="#555555")

    _blank(ax2, (0, 10), (0, 8), "三段式结构：寄存器 / 次态组合 / 输出时序", fs=10)
    _box(ax2, 1.0, 4.6, 2.3, 1.8, "次态逻辑\n(组合)\ncase(state)", fc="#FFF4E0", ec=ORANGE, fs=8.3)
    _box(ax2, 4.6, 4.6, 2.8, 1.8, "状态寄存器\n(DFF)\nclk / rst_n", fc="#EAF2F8", ec=PRIMARY, fs=8.3)
    _box(ax2, 4.6, 1.4, 2.8, 1.8, "输出逻辑\n(时序, 寄存)\n无毛刺", fc="#E8F5EE", ec=GREEN, fs=8.3)
    _arr(ax2, (0.1, 6.0), (1.0, 6.0), "start\ndone", color=PRIMARY, fs=7.2, toff=(0, 0.2))
    _arr(ax2, (3.3, 5.5), (4.6, 5.5), "next_state", color=PRIMARY, fs=7.8, toff=(0, 0.12))
    _arr(ax2, (4.6, 4.9), (3.3, 4.9), "state", color=PRIMARY, fs=7.8, rad=0.25, toff=(0, -0.35))
    _arr(ax2, (6.0, 4.6), (6.0, 3.2), "state", color=PRIMARY, fs=7.8, toff=(0.35, 0.0))
    _arr(ax2, (3.3, 4.6), (4.6, 2.3), "next_state", color=ORANGE, fs=7.8, rad=0.2, toff=(0.2, 0.1))
    _arr(ax2, (7.4, 2.3), (8.6, 2.3), "data_out\nvalid", color=GREEN, fs=7.8, toff=(0, 0.35))
    _arr(ax2, (6.0, 7.4), (6.0, 6.4), "clk", color=ORANGE, fs=7.8, toff=(0.35, 0.0))
    _arr(ax2, (6.0, 0.8), (6.0, 1.4), "clk", color=ORANGE, fs=7.8, toff=(0.35, 0.0))
    ax2.text(5.0, 0.2, "状态寄存器只记当前状态；输出逻辑用寄存器，避免组合毛刺",
             ha="center", fontsize=8.0, color="#555555")
    return save(fig, "4.6", "fsm-state-three-block", output_dir)


def _fsm_glitch(output_dir: Path | None) -> Path:
    """1.3 两段式组合输出与三段式寄存输出的毛刺对比。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=3.8)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 14, "period": 2},
        {"name": "state", "kind": "levels", "levels": [(0, 4, 0), (4, 8, 1), (8, 12, 0), (12, 14, 0)]},
        {"name": "组合输出 valid", "kind": "levels",
         "levels": [(0, 4.0, 0), (4.0, 4.1, 1), (4.1, 8.0, 0), (8.0, 11.9, 1),
                    (11.9, 12.0, 0), (12.0, 12.1, 1), (12.1, 14, 0)],
         "color": SECONDARY},
        {"name": "寄存输出 valid", "kind": "levels",
         "levels": [(0, 8, 0), (8, 12, 1), (12, 14, 0)], "color": GREEN},
    ]
    timing(ax, rows, t_max=14, marks=[(8, "进入 WRITE"), (12, "离开 WRITE")], lane_h=1.35)
    ax.set_ylim(-6.6, 1.5)
    for x0, x1, txt in ((0, 4, "IDLE"), (4, 8, "READ"), (8, 12, "WRITE"), (12, 14, "IDLE")):
        ax.text((x0 + x1) / 2, -1.35 + 0.52, txt, ha="center", va="bottom", fontsize=8.5, color="#333333")
    ax.annotate("毛刺：状态切换时多条路径延迟不同", xy=(4.05, -2.7 + 0.36), xytext=(0.3, -5.0),
                fontsize=8.4, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("寄存输出：干净，无毛刺", xy=(10.0, -4.05 + 0.36), xytext=(8.2, -5.65),
                fontsize=8.4, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_title("两段式组合输出 vs 三段式寄存输出：state 跳变时的毛刺对比", fontsize=9.8)
    return save(fig, "4.6", "fsm-glitch-wave", output_dir)


def _pipeline_structure(output_dir: Path | None) -> Path:
    """2.1 流水线结构：寄存器把长组合路径切成 3 段。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=3.6)
    _blank(ax, (0, 16.2), (0, 8), "流水线结构：用寄存器把长组合路径切成 3 段短路径", fs=10.5)
    _box(ax, 0.3, 4.2, 1.3, 1.2, "输入", fc="#F7F7F7", ec=GREY, fs=9)
    for x, txt in ((1.9, "组合逻辑\n1/3 长"), (6.2, "组合逻辑\n1/3 长"), (10.5, "组合逻辑\n1/3 长")):
        _box(ax, x, 4.0, 2.8, 1.6, txt, fc="#FFF4E0", ec=ORANGE, fs=8.8)
    regs = [4.85, 9.15, 13.45]
    for x in regs:
        _box(ax, x, 3.9, 0.9, 1.8, "寄存器", fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _arr(ax, (1.6, 4.8), (1.9, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (4.7, 4.8), (4.85, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (5.75, 4.8), (6.2, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (9.0, 4.8), (9.15, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (10.05, 4.8), (10.5, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (13.3, 4.8), (13.45, 4.8), color=PRIMARY, lw=1.4)
    _arr(ax, (14.35, 4.8), (14.9, 4.8), "输出", color=GREEN, fs=8.6, toff=(0, 0.12))
    for x, lab in ((2.9, "第 1 级"), (7.2, "第 2 级"), (11.5, "第 3 级")):
        ax.text(x, 6.0, lab, ha="center", fontsize=9, color=ORANGE)
    ax.plot([4.2, 14.2], [2.9, 2.9], color=ORANGE, lw=1.2)
    for x in regs:
        _arr(ax, (x + 0.45, 2.9), (x + 0.45, 3.9), color=ORANGE, lw=1.0)
    ax.text(4.1, 2.65, "clk", ha="right", fontsize=8.5, color=ORANGE)
    ax.plot([1.9, 13.3], [1.5, 1.5], color=SECONDARY, lw=6, solid_capstyle="butt", alpha=0.25)
    ax.text(7.6, 1.5, "原关键路径：3 段组合延迟串在一起", ha="center", va="center", fontsize=8.6, color=SECONDARY)
    for x0, x1 in ((1.9, 5.6), (5.6, 9.3), (9.3, 13.3)):
        ax.plot([x0, x1], [0.6, 0.6], color=GREEN, lw=6, solid_capstyle="butt", alpha=0.3)
    ax.text(7.6, 0.15, "切分后：每级只有 1 段组合逻辑 + 寄存器开销，时钟周期可以缩短",
            ha="center", fontsize=8.4, color=GREEN)
    return save(fig, "4.6", "pipeline-structure", output_dir)


def _pipeline_adder_datapath(output_dir: Path | None) -> Path:
    """2.2 三级流水线加法器的数据通路。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    _blank(ax, (0, 14.6), (0, 8.6), "三级流水线加法器数据通路：每级寄存器之间只有一级加法器", fs=10.2)
    for x in (4.1, 8.4):
        ax.plot([x, x], [0.4, 7.8], color=GREY, ls="--", lw=1.0)
    ax.text(2.0, 7.4, "第 1 级：输入寄存", ha="center", fontsize=9, color=PRIMARY)
    ax.text(6.25, 7.4, "第 2 级：部分和", ha="center", fontsize=9, color=PRIMARY)
    ax.text(10.7, 7.4, "第 3 级：最终和", ha="center", fontsize=9, color=PRIMARY)
    for i, name in enumerate(["a", "b", "c", "d"]):
        y = 6.0 - i * 0.7
        ax.text(0.25, y, name, fontsize=9, va="center", color="#333333")
        _arr(ax, (0.55, y), (1.3, y), color=PRIMARY, lw=1.1)
    _box(ax, 1.3, 3.5, 2.2, 3.1, "输入寄存器\na_reg\nb_reg\nc_reg\nd_reg", fc="#EAF2F8", ec=PRIMARY, fs=8.3)
    _box(ax, 4.5, 4.9, 1.9, 1.2, "加法器\na_reg + b_reg", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax, 4.5, 3.3, 1.9, 1.2, "加法器\nc_reg + d_reg", fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _box(ax, 6.7, 5.0, 1.4, 1.0, "sum1\n寄存器", fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _box(ax, 6.7, 3.4, 1.4, 1.0, "sum2\n寄存器", fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _arr(ax, (3.5, 5.7), (4.5, 5.5), "a_reg,b_reg", color=PRIMARY, fs=7.0, toff=(0, 0.25))
    _arr(ax, (3.5, 4.4), (4.5, 3.9), "c_reg,d_reg", color=PRIMARY, fs=7.0, toff=(0, -0.45))
    _arr(ax, (6.4, 5.5), (6.7, 5.5), color=PRIMARY, lw=1.2)
    _arr(ax, (6.4, 3.9), (6.7, 3.9), color=PRIMARY, lw=1.2)
    _box(ax, 8.8, 4.2, 2.0, 1.5, "加法器\nsum1 + sum2", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _box(ax, 11.2, 4.3, 1.5, 1.3, "result\n寄存器", fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _arr(ax, (8.1, 5.5), (8.8, 5.2), "sum1", color=PRIMARY, fs=7.5, toff=(0, 0.2))
    _arr(ax, (8.1, 3.9), (8.8, 4.7), "sum2", color=PRIMARY, fs=7.5, toff=(0, -0.45))
    _arr(ax, (10.8, 4.95), (11.2, 4.95), color=PRIMARY, lw=1.2)
    _arr(ax, (12.7, 4.95), (13.8, 4.95), "result", color=GREEN, fs=7.8, toff=(0, 0.2))
    ax.text(5.45, 2.65, "组合延迟：1 个 8 位加法器", ha="center", fontsize=8.0, color=ORANGE)
    ax.text(9.8, 3.45, "组合延迟：1 个加法器", ha="center", fontsize=8.0, color=ORANGE)
    ax.text(6.5, 1.3, "每级之间只放一级加法器；输入 a/b/c/d 到 result 共经过 3 个时钟沿",
            ha="center", fontsize=8.5, color="#333333")
    ax.text(6.5, 0.65, "第 1 级把输入锁存，第 2 级并行算两组部分和，第 3 级汇总",
            ha="center", fontsize=8.3, color="#555555")
    return save(fig, "4.6", "pipeline-adder-datapath", output_dir)


def _pipeline_tradeoff(output_dir: Path | None) -> Path:
    """2.3 流水线设计的权衡：归一化指标对比。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    labels = ["关键路径延迟", "最大时钟频率", "单次延迟（周期）", "吞吐（结果/秒）", "面积"]
    no_pipe = [1.0, 1.0, 1.0, 1.0, 1.0]
    pipe = [1 / 3, 3.0, 3.0, 3.0, 1.5]
    x = np.arange(len(labels))
    w = 0.36
    b1 = ax.bar(x - w / 2, no_pipe, w, color=PRIMARY, label="无流水线（归一化 = 1）")
    b2 = ax.bar(x + w / 2, pipe, w, color=SECONDARY, label="3 级流水线")
    for rect, v in list(zip(b1, no_pipe)) + list(zip(b2, pipe)):
        txt = "1/3" if abs(v - 1 / 3) < 1e-6 else (f"{v:g}")
        ax.text(rect.get_x() + rect.get_width() / 2, v + 0.08, txt,
                ha="center", va="bottom", fontsize=8.2)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 3.9)
    ax.set_ylabel("相对无流水线的倍数")
    ax.axhline(1, color=GREY, ls=":", lw=1.0)
    ax.grid(True, axis="y", ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title("流水线的权衡：延迟变大、频率与吞吐提高、面积增加", fontsize=9.8)
    return save(fig, "4.6", "pipeline-tradeoff", output_dir)


def _fifo_structure(output_dir: Path | None) -> Path:
    """3.1 同步 FIFO 结构框与指针回绕四种情形。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.2, height=3.5)
    _blank(ax1, (0, 15.5), (0, 8.6), "同步 FIFO 结构：存储阵列 + 多 1 位读写指针 + 空满比较", fs=9.8)
    _box(ax1, 0.4, 6.8, 2.8, 1.1, "wr_ptr[4:0]\n(多 1 位 MSB)", fc="#EAF2F8", ec=PRIMARY, fs=7.9)
    _box(ax1, 0.4, 0.9, 2.8, 1.1, "rd_ptr[4:0]\n(多 1 位 MSB)", fc="#EAF2F8", ec=PRIMARY, fs=7.9)
    _box(ax1, 4.2, 2.8, 3.8, 3.2, "存储阵列 mem[0:15]\n16 个 8 位单元\n写：mem[wr_ptr[3:0]]\n读：mem[rd_ptr[3:0]]",
         fc="#FFF4E0", ec=ORANGE, fs=7.9)
    _arr(ax1, (0.3, 4.6), (4.2, 4.6), "data_in", color=PRIMARY, fs=8.0, toff=(0, 0.12))
    _arr(ax1, (3.2, 7.3), (4.6, 6.0), "写地址", color=PRIMARY, fs=7.6, toff=(0, 0.1))
    _arr(ax1, (3.2, 1.45), (4.6, 3.0), "读地址", color=PRIMARY, fs=7.6, toff=(0, -0.35))
    _box(ax1, 9.2, 5.0, 4.6, 2.1, "空满比较逻辑\nfull = (wr[4]!=rd[4])\n       && (wr[3:0]==rd[3:0])\nempty = (wr == rd)",
         fc="#E8F5EE", ec=GREEN, fs=7.4)
    _box(ax1, 9.2, 1.2, 2.6, 1.6, "data_out\n寄存器", fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _arr(ax1, (8.0, 3.7), (9.2, 2.4), "读数据", color=PRIMARY, fs=7.6, toff=(0, 0.1))
    ax1.plot([1.8, 1.8, 11.5], [7.9, 8.15, 8.15], color=PRIMARY, lw=1.1)
    _arr(ax1, (11.5, 8.15), (11.5, 7.1), color=PRIMARY, lw=1.1)
    ax1.plot([1.8, 1.8, 12.0], [0.9, 0.35, 0.35], color=PRIMARY, lw=1.1)
    _arr(ax1, (12.0, 0.35), (12.0, 5.0), color=PRIMARY, lw=1.1)
    _arr(ax1, (13.8, 6.4), (15.2, 6.4), "full", color=GREEN, fs=8.0, toff=(0, 0.12))
    _arr(ax1, (13.8, 5.6), (15.2, 5.6), "empty", color=GREEN, fs=8.0, toff=(0, 0.12))
    ax1.text(4.2, 2.25, "wr_en && !full 才写", fontsize=7.8, color="#555555")
    ax1.text(9.2, 0.7, "rd_en && !empty 才读", fontsize=7.8, color="#555555")

    _blank(ax2, (0, 15.5), (0, 6.2), "指针回绕的四种情形：看 MSB 与低 4 位即可判断空满", fs=9.8)
    cols = [(0.3, 2.0, "情形"), (2.5, 2.4, "wr_ptr[4:0]"), (5.1, 2.4, "rd_ptr[4:0]"),
            (7.7, 2.0, "空满"), (9.9, 5.0, "含义")]
    for x, w, txt in cols:
        _box(ax2, x, 4.9, w, 0.75, txt, fc="#F2F2F2", ec=GREY, fs=8.4)
    rows = [
        ("空", "0 0000", "0 0000", "empty=1", "两指针完全相同", "#E8F5EE", GREEN),
        ("写了 3 个", "0 0011", "0 0000", "都不为 1", "低位不同：不空不满", "#F7FBFF", PRIMARY),
        ("写满 16 个", "1 0000", "0 0000", "full=1", "MSB 不同、低 4 位相同", "#FDE8D7", SECONDARY),
        ("读走 1 个", "1 0000", "0 0001", "都不为 1", "回绕后低位不同：不空不满", "#F7FBFF", PRIMARY),
    ]
    for i, (case, wr, rd, flag, note, fc, ec) in enumerate(rows):
        y = 4.0 - i * 0.95
        for (x, w, _), txt in zip(cols, (case, wr, rd, flag, note)):
            _box(ax2, x, y, w, 0.8, txt, fc=fc, ec=ec, fs=8.0)
    ax2.text(7.7, 0.55, "多 1 位的意义：低位相同无法区分空和满，MSB 不同就说明多绕了一圈",
             ha="center", fontsize=8.4, color="#555555")
    return save(fig, "4.6", "fifo-structure", output_dir)


def _fifo_timing(output_dir: Path | None) -> Path:
    """3.2 同步 FIFO 读写波形：full 时写无效，empty 时读无效。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.0)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "wr_en", "kind": "levels", "levels": [(0, 2, 0), (2, 12, 1)], "color": PRIMARY},
        {"name": "rd_en", "kind": "levels", "levels": [(0, 6, 0), (6, 8, 1), (8, 10, 0), (10, 12, 1)], "color": PRIMARY},
        {"name": "full", "kind": "levels", "levels": [(0, 10, 0), (10, 12, 1)], "color": SECONDARY},
        {"name": "empty", "kind": "levels", "levels": [(0, 4, 1), (4, 12, 0)], "color": GREEN},
        {"name": "wr_ptr", "kind": "bits", "t0": 0, "dt": 2, "seq": "001234", "color": PURPLE},
        {"name": "rd_ptr", "kind": "bits", "t0": 0, "dt": 2, "seq": "000011", "color": PURPLE},
    ]
    timing(ax, rows, t_max=12.8, marks=[(4, "empty 清零"), (10, "full=1")])
    ax.set_ylim(-8.6, 1.5)
    ax.text(6.5, -8.2, "full=1 期间 wr_en=1：写不进去；t=12 读走一个后 full 清零",
            ha="center", fontsize=8.4, color=SECONDARY)
    ax.set_title("同步 FIFO 读写波形：full 时写无效，empty 时读无效", fontsize=9.8)
    return save(fig, "4.6", "fifo-timing-wave", output_dir)


def _fifo_depth(output_dir: Path | None) -> Path:
    """3.3 FIFO 深度计算：写 1.0/周期、读 0.6/周期、突发 20 周期 -> 深度 8。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.8)
    t = np.linspace(0, 20, 201)
    w_rate, r_rate, burst = 1.0, 0.6, 20.0
    w = w_rate * t
    r = r_rate * t
    ax.plot(t, w, color=PRIMARY, lw=2.0, label="累计写入 = 1.0 x t")
    ax.plot(t, r, color=GREEN, lw=2.0, label="累计读出 = 0.6 x t")
    ax.fill_between(t, r, w, color=SECONDARY, alpha=0.18, lw=0, label="积压（水位）")
    ax.plot([burst], [w_rate * burst], "o", color=PRIMARY, ms=6)
    ax.plot([burst], [r_rate * burst], "o", color=GREEN, ms=6)
    ax.annotate("", xy=(20, 20), xytext=(20, 12), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax.text(11.0, 17.6, "积压峰值\n= 20 x (1 - 0.6/1) = 8", ha="left", va="center", fontsize=8.8, color=SECONDARY)
    ax.axvline(burst, color=GREY, ls=":", lw=1.0)
    ax.axhline(12, color=GREY, ls=":", lw=0.8)
    ax.axhline(20, color=GREY, ls=":", lw=0.8)
    ax.set_xlim(0, 21.5)
    ax.set_ylim(0, 22.5)
    ax.set_xlabel("突发持续时间（周期）")
    ax.set_ylabel("累计数据量（个）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.3)
    ax.set_title("FIFO 深度：突发期间写入比读出多出来的“水位”", fontsize=10)
    return save(fig, "4.6", "fifo-depth", output_dir)


def _metastability(output_dir: Path | None) -> Path:
    """4.1 亚稳态波形 + 双级同步器再等一拍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.0)
    rows = [
        {"name": "clk_dst", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "data_in", "kind": "levels", "levels": [(0, 3.85, 0), (3.85, 12, 1)], "color": PRIMARY},
        {"name": "Q1（第一级）", "kind": "levels", "levels": [(0, 4, 0), (4, 5.6, "x"), (5.6, 12, 1)], "color": SECONDARY},
        {"name": "Q2（同步后）", "kind": "levels", "levels": [(0, 6, 0), (6, 12, 1)], "color": GREEN},
    ]
    timing(ax1, rows, t_max=12, marks=[(4, "采样沿")])
    ax1.axvspan(3.65, 4.35, color=ORANGE, alpha=0.18, lw=0)
    ax1.set_ylim(-5.4, 1.35)
    ax1.annotate("阴影 = 建立/保持窗口：data_in 在窗口内变化，\nQ1 停在中间电平，过不确定时间才随机稳定",
                 xy=(4.0, -2.0), xytext=(6.2, -4.85), fontsize=8.0, color=SECONDARY, ha="center",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_title("亚稳态：采样撞上建立/保持窗口", fontsize=9.8)

    _blank(ax2, (0, 10.4), (0, 8.2), "双级同步器：多等一拍再使用", fs=9.8)
    _box(ax2, 0.8, 4.6, 2.2, 1.4, "第一级 DFF\n可能亚稳态", fc="#FDE8D7", ec=SECONDARY, fs=8.2)
    _box(ax2, 4.0, 4.6, 2.2, 1.4, "第二级 DFF\n再等一拍", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _box(ax2, 7.0, 4.6, 2.6, 1.4, "下游逻辑\n稳定后才使用", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _arr(ax2, (0.1, 5.3), (0.8, 5.3), "异步\n输入", color=PRIMARY, fs=7.2, toff=(0.15, 0.35))
    _arr(ax2, (3.0, 5.3), (4.0, 5.3), color=PRIMARY, lw=1.3)
    _arr(ax2, (6.2, 5.3), (7.0, 5.3), color=GREEN, lw=1.3)
    ax2.plot([1.0, 8.2], [3.6, 3.6], color=ORANGE, lw=1.2)
    _arr(ax2, (1.9, 3.6), (1.9, 4.6), color=ORANGE, lw=1.0)
    _arr(ax2, (5.1, 3.6), (5.1, 4.6), color=ORANGE, lw=1.0)
    ax2.text(0.95, 3.35, "clk_dst", ha="left", fontsize=8.0, color=ORANGE)
    ax2.text(5.0, 1.9, "两级之间不插组合逻辑；\n第一级留给亚稳态恢复，第二级输出才可用",
             ha="center", fontsize=8.1, color="#333333")
    ax2.text(5.0, 0.75, "多等一拍，失效概率按指数下降；只能降低，不能消除",
             ha="center", fontsize=8.0, color=SECONDARY)
    return save(fig, "4.6", "metastability-wave", output_dir)


def _cdc_two_stage(output_dir: Path | None) -> Path:
    """4.2 双级同步器：电路与两拍延迟波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.8)
    _blank(ax1, (0, 10.4), (0, 8), "双级同步器电路：同一目标时钟连打两拍", fs=9.8)
    _box(ax1, 0.4, 4.8, 2.2, 1.6, "源时钟域\n寄存器", fc="#F7F7F7", ec=GREY, fs=8.2)
    _box(ax1, 3.6, 4.8, 2.2, 1.6, "DFF1\n第一级", fc="#FDE8D7", ec=SECONDARY, fs=8.4)
    _box(ax1, 6.8, 4.8, 2.2, 1.6, "DFF2\n第二级", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _arr(ax1, (2.6, 5.6), (3.6, 5.6), "data_in", color=PRIMARY, fs=7.6, toff=(0, 0.12))
    _arr(ax1, (5.8, 5.6), (6.8, 5.6), color=PRIMARY, lw=1.3)
    _arr(ax1, (9.0, 5.6), (9.8, 5.6), "data_out", color=GREEN, fs=7.6, toff=(0, 0.12))
    ax1.plot([3.0, 8.6], [3.8, 3.8], color=ORANGE, lw=1.2)
    _arr(ax1, (4.7, 3.8), (4.7, 4.8), color=ORANGE, lw=1.0)
    _arr(ax1, (7.9, 3.8), (7.9, 4.8), color=ORANGE, lw=1.0)
    ax1.text(2.9, 3.55, "clk_dst", ha="right", fontsize=8.0, color=ORANGE)
    ax1.text(5.0, 2.2, "第 1 级可能停在中间电平", ha="center", fontsize=8.0, color=SECONDARY)
    ax1.text(5.0, 1.4, "第 2 级再等一拍，输出稳定", ha="center", fontsize=8.0, color=PRIMARY)
    ax1.text(5.0, 0.5, "两级之间不插任何组合逻辑", ha="center", fontsize=8.2, color="#333333")

    rows = [
        {"name": "clk_dst", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "data_in", "kind": "levels", "levels": [(0, 3.2, 0), (3.2, 5.2, 1), (5.2, 12, 0)], "color": PRIMARY},
        {"name": "Q1", "kind": "levels", "levels": [(0, 4, 0), (4, 5.0, "x"), (5.0, 6, 1), (6, 12, 0)], "color": SECONDARY},
        {"name": "Q2", "kind": "levels", "levels": [(0, 6, 0), (6, 8, 1), (8, 12, 0)], "color": GREEN},
    ]
    timing(ax2, rows, t_max=12, marks=[(4, "第 1 拍"), (6, "第 2 拍")])
    ax2.set_ylim(-4.8, 1.4)
    ax2.text(6.0, -4.35, "输出比输入晚两拍：第 1 拍给亚稳态恢复，第 2 拍输出才可用",
             ha="center", fontsize=8.2, color="#333333")
    ax2.set_title("同步延迟：输出比输入晚两拍", fontsize=9.8)
    return save(fig, "4.6", "cdc-two-stage", output_dir)


def _cdc_single_bit(output_dir: Path | None) -> Path:
    """4.3 单比特同步方案：电平 / 脉冲 / 握手。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.6, height=3.6)
    rows1 = [
        {"name": "clk_dst", "kind": "clk", "t0": 0, "t1": 10, "period": 2},
        {"name": "data_in", "kind": "levels", "levels": [(0, 2.5, 0), (2.5, 10, 1)], "color": PRIMARY},
        {"name": "Q1", "kind": "levels", "levels": [(0, 4, 0), (4, 10, 1)], "color": SECONDARY},
        {"name": "Q2", "kind": "levels", "levels": [(0, 6, 0), (6, 10, 1)], "color": GREEN},
    ]
    timing(ax1, rows1, t_max=10, marks=[(4, "第1拍"), (6, "第2拍")])
    ax1.set_ylim(-5.0, 1.4)
    ax1.text(5.0, -4.55, "电平持续多个周期：\n打两拍即可稳定使用", ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("电平信号：双级同步器", fontsize=9.4)

    rows2 = [
        {"name": "clk_slow", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "窄脉冲", "kind": "levels", "levels": [(0, 2.2, 0), (2.2, 2.5, 1), (2.5, 12, 0)], "color": SECONDARY},
        {"name": "展宽电平", "kind": "levels", "levels": [(0, 2.2, 0), (2.2, 7.0, 1), (7.0, 12, 0)], "color": ORANGE},
        {"name": "同步后", "kind": "levels", "levels": [(0, 6, 0), (6, 10, 1), (10, 12, 0)], "color": GREEN},
    ]
    timing(ax2, rows2, t_max=12, marks=[(4, "采样"), (8, "边沿检测")])
    ax2.set_ylim(-5.0, 1.4)
    ax2.text(6.0, -4.55, "窄脉冲可能被慢时钟漏采：\n先展宽成电平，再同步取边沿", ha="center", fontsize=8.0, color="#333333")
    ax2.set_title("脉冲信号：先展宽再同步", fontsize=9.4)

    rows3 = [
        {"name": "req", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 7.0, 1), (7.0, 12, 0)], "color": ORANGE},
        {"name": "ack", "kind": "levels", "levels": [(0, 3.0, 0), (3.0, 8.0, 1), (8.0, 12, 0)], "color": PRIMARY},
        {"name": "数据", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 8.0, 1), (8.0, 12, 0)], "color": GREEN},
    ]
    timing(ax3, rows3, t_max=12, marks=[(1.2, "req 拉高"), (8.0, "ack 后撤销")])
    ax3.set_ylim(-4.0, 1.4)
    ax3.text(6.0, -3.55, "快时钟到慢时钟：请求保持到应答回来，\n期间数据不动", ha="center", fontsize=8.0, color="#333333")
    ax3.set_title("快时钟到慢时钟：握手机制", fontsize=9.4)
    return save(fig, "4.6", "cdc-single-bit", output_dir)


def _gray_code(output_dir: Path | None) -> Path:
    """4.4 二进制指针与格雷码指针：4 位同时变 vs 只变 1 位。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)
    _blank(ax1, (0, 10), (0, 7.6), "指针 7 -> 8：二进制 vs 格雷码", fs=9.8)

    def bits_row(y, label, val, changed, ec):
        ax1.text(0.2, y + 0.35, label, fontsize=8.5, va="center")
        for i, b in enumerate(val):
            fc = "#FDE8D7" if i in changed else "#EAF2F8"
            _box(ax1, 2.5 + i * 1.1, y, 1.0, 0.7, b, fc=fc, ec=SECONDARY if i in changed else ec, fs=10)

    bits_row(5.6, "二进制 7", "0111", set(), PRIMARY)
    bits_row(4.5, "二进制 8", "1000", {0, 1, 2, 3}, PRIMARY)
    _arr(ax1, (6.5, 5.55), (6.5, 5.25), color=SECONDARY, lw=1.2)
    ax1.text(6.8, 5.35, "4 位同时翻转", fontsize=8.4, color=SECONDARY, va="center")
    bits_row(2.1, "格雷码 7", "0100", set(), GREEN)
    bits_row(1.0, "格雷码 8", "1100", {0}, GREEN)
    _arr(ax1, (6.5, 2.05), (6.5, 1.75), color=SECONDARY, lw=1.2)
    ax1.text(6.8, 1.85, "只变 1 位", fontsize=8.4, color=SECONDARY, va="center")
    ax1.text(5.0, 0.15, "多位同时变化时，各比特到达时间不同步，\n逐位同步可能采到错误的中间码",
             ha="center", fontsize=7.8, color="#555555")

    gray = ["0000", "0001", "0011", "0010", "0110", "0111", "0101", "0100"]
    grid = [[int(c) for c in code] for code in gray]
    heatmap(ax2, grid, rows=[str(i) for i in range(8)], cols=["b3", "b2", "b1", "b0"],
            cmap="Blues", vmin=0, vmax=2.2, texts=[[c for c in code] for code in gray], fontsize=8.2,
            row_label="十进制", col_label="格雷码位")
    ax2.set_title("0 到 7 的格雷码序列：相邻两行只差 1 格", fontsize=9.6)
    return save(fig, "4.6", "gray-code-compare", output_dir)


def _reset_sync(output_dir: Path | None) -> Path:
    """5.1 同步复位：只在时钟沿检查复位。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.2)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "rst_n", "kind": "levels", "levels": [(0, 3.2, 1), (3.2, 6.5, 0), (6.5, 12, 1)], "color": ORANGE},
        {"name": "d", "kind": "levels", "levels": [(0, 12, 1)], "color": PRIMARY},
        {"name": "q（同步复位）", "kind": "levels", "levels": [(0, 4, 1), (4, 8, 0), (8, 12, 1)], "color": GREEN},
    ]
    timing(ax, rows, t_max=12, marks=[(3.2, "拉低"), (4, "沿"), (6.5, "释放"), (8, "恢复")])
    ax.set_ylim(-5.5, 1.6)
    ax.text(6.0, -4.45, "复位信号只在时钟上升沿被检查：拉低后要等下一个沿 q 才清零\n脉冲太短可能被错过",
            ha="center", va="top", fontsize=8.2, color="#333333")
    ax.set_title("同步复位：复位要等时钟沿", fontsize=9.8)
    return save(fig, "4.6", "reset-sync-wave", output_dir)


def _reset_async(output_dir: Path | None) -> Path:
    """5.2 异步复位：立即清零，释放沿靠近时钟沿有风险。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.2)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "rst_n", "kind": "levels", "levels": [(0, 3.2, 1), (3.2, 5.8, 0), (5.8, 12, 1)], "color": ORANGE},
        {"name": "d", "kind": "levels", "levels": [(0, 12, 1)], "color": PRIMARY},
        {"name": "q（异步复位）", "kind": "levels",
         "levels": [(0, 3.2, 1), (3.2, 6, 0), (6, 6.7, "x"), (6.7, 12, 1)], "color": GREEN},
    ]
    timing(ax, rows, t_max=12, marks=[(3.2, "拉低"), (6, "释放靠近沿")])
    ax.set_ylim(-5.5, 1.6)
    ax.text(6.0, -4.45, "拉低时不用等时钟，q 立刻变 0\n释放沿靠近时钟沿时恢复时间不够，可能产生亚稳态",
            ha="center", va="top", fontsize=8.1, color="#333333")
    ax.set_title("异步复位：立即清零，释放沿有亚稳态风险", fontsize=9.8)
    return save(fig, "4.6", "reset-async-wave", output_dir)


def _reset_sync_release(output_dir: Path | None) -> Path:
    """5.3 异步复位、同步释放：recovery/removal 窗口 + 两级 DFF 释放同步器。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.0)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 14, "period": 2},
        {"name": "rst_n", "kind": "levels", "levels": [(0, 3.0, 1), (3.0, 7.8, 0), (7.8, 14, 1)], "color": ORANGE},
        {"name": "Q1", "kind": "levels",
         "levels": [(0, 3.0, 1), (3.0, 8, 0), (8, 8.7, "x"), (8.7, 14, 1)], "color": SECONDARY},
        {"name": "Q2 / rst_sync", "kind": "levels",
         "levels": [(0, 3.0, 1), (3.0, 10, 0), (10, 14, 1)], "color": GREEN},
    ]
    timing(ax1, rows, t_max=14, marks=[(8, "释放沿靠近时钟沿")])
    ax1.axvspan(7.6, 8.4, color=ORANGE, alpha=0.18, lw=0)
    ax1.set_ylim(-5.6, 1.5)
    ax1.text(7.0, -4.55, "恢复/移除窗口内释放：Q1 可能亚稳态\nQ2 到下一个沿才确认，输出干净",
             ha="center", va="top", fontsize=8.0, color="#333333")
    ax1.set_title("异步复位、同步释放的波形", fontsize=9.6)

    _blank(ax2, (0, 10.8), (0, 8), "释放同步器：两级 DFF 串起来", fs=9.8)
    _box(ax2, 2.4, 4.8, 2.6, 1.6, "DFF1\nD=1", fc="#FDE8D7", ec=SECONDARY, fs=8.4)
    _box(ax2, 6.0, 4.8, 2.6, 1.6, "DFF2\nD=Q1", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    ax2.text(0.2, 6.3, "1 (VCC)", fontsize=8.2, color=PRIMARY)
    _arr(ax2, (1.1, 5.9), (2.4, 5.9), color=PRIMARY, lw=1.3)
    _arr(ax2, (5.0, 5.9), (6.0, 5.9), color=PRIMARY, lw=1.3)
    _arr(ax2, (8.6, 5.9), (10.2, 5.9), "rst_n_sync", color=GREEN, fs=7.8, toff=(0, 0.12))
    ax2.plot([1.8, 8.0], [7.2, 7.2], color=ORANGE, lw=1.2)
    _arr(ax2, (3.7, 7.2), (3.7, 6.4), color=ORANGE, lw=1.0)
    _arr(ax2, (7.3, 7.2), (7.3, 6.4), color=ORANGE, lw=1.0)
    ax2.text(1.7, 7.0, "clk", ha="right", fontsize=8.0, color=ORANGE)
    ax2.plot([1.2, 7.3], [2.3, 2.3], color=SECONDARY, lw=1.2)
    _arr(ax2, (3.7, 2.3), (3.7, 4.8), color=SECONDARY, lw=1.0)
    _arr(ax2, (7.3, 2.3), (7.3, 4.8), color=SECONDARY, lw=1.0)
    ax2.text(0.2, 1.75, "rst_n 接两级异步清零端", fontsize=8.0, color=SECONDARY)
    ax2.text(5.2, 1.0, "rst_n 拉低：两级立刻清零\nrst_n 释放：靠 clk 逐级把 1 传过去",
             ha="center", fontsize=8.1, color="#333333")
    return save(fig, "4.6", "reset-sync-release", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pipeline_spacetime(output_dir),
        _fsm_encoding(output_dir),
        _fsm_state_three_block(output_dir),
        _fsm_glitch(output_dir),
        _pipeline_structure(output_dir),
        _pipeline_adder_datapath(output_dir),
        _pipeline_tradeoff(output_dir),
        _fifo_structure(output_dir),
        _fifo_timing(output_dir),
        _fifo_depth(output_dir),
        _metastability(output_dir),
        _cdc_two_stage(output_dir),
        _cdc_single_bit(output_dir),
        _gray_code(output_dir),
        _reset_sync(output_dir),
        _reset_async(output_dir),
        _reset_sync_release(output_dir),
    ]
