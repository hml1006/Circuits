"""3.5 触发器：SR 锁存器、边沿 D 触发器与建立/保持窗口。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, heatmap, panel_grid, save, timing

CHAPTERS = ["3.5"]


def _box(ax, xy, w, h, text, color):
    ax.add_patch(
        plt.Rectangle(xy, w, h, facecolor="white", edgecolor=color, linewidth=1.8)
    )
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=10.5, color=color)


def _sr_latch(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title("SR 锁存器：正反馈记住最后一次置位/复位", fontsize=11, pad=6)

    _box(ax, (1.0, 5.4), 3.0, 2.1, "或非门\nA", PRIMARY)
    _box(ax, (6.0, 3.4), 3.0, 2.1, "或非门\nB", PRIMARY)

    # 输入 S、R。
    ax.annotate("", xy=(1.0, 7.0), xytext=(0.0, 7.0),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.3))
    ax.text(-0.15, 7.0, "S", ha="right", va="center", fontsize=11)
    ax.annotate("", xy=(6.0, 5.0), xytext=(5.1, 5.0),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.3))
    ax.text(4.95, 5.0, "R", ha="right", va="center", fontsize=11)

    # Q 输出与到 B 的反馈。
    ax.plot([4.0, 5.2], [6.4, 6.4], color=SECONDARY, linewidth=1.6)
    ax.plot([5.2, 5.2], [6.4, 4.2], color=SECONDARY, linewidth=1.6)
    ax.plot([5.2, 6.0], [4.2, 4.2], color=SECONDARY, linewidth=1.6)
    ax.plot([5.2], [6.4], "o", color=SECONDARY, markersize=4)
    ax.text(5.35, 6.62, "$Q$", fontsize=11, color=SECONDARY)

    # Q' 输出与到 A 的反馈。
    ax.plot([9.0, 9.7], [4.4, 4.4], color=ACCENT, linewidth=1.6)
    ax.plot([9.7, 9.7], [4.4, 8.3], color=ACCENT, linewidth=1.6)
    ax.plot([9.7, 0.4], [8.3, 8.3], color=ACCENT, linewidth=1.6)
    ax.plot([0.4, 0.4], [8.3, 6.0], color=ACCENT, linewidth=1.6)
    ax.plot([0.4, 1.0], [6.0, 6.0], color=ACCENT, linewidth=1.6)
    ax.plot([9.7], [4.4], "o", color=ACCENT, markersize=4)
    ax.text(9.8, 4.4, "$\\overline{Q}$", fontsize=11, color=ACCENT, va="center")

    ax.text(5.0, 1.4,
            "S=1,R=0 → Q=1（置位）    S=0,R=1 → Q=0（复位）    S=R=1 禁止",
            ha="center", fontsize=9.5, color=OKABE_ITO["grey"])


def _edge_dff(ax):
    plt = setup_matplotlib()
    t = np.linspace(0, 4, 1600)
    edges = [0.5, 1.5, 2.5, 3.5]
    clk = np.where((np.mod(t, 1.0) >= 0.5), 1.0, 0.0)
    d = np.select(
        [(t < 0.8), (t < 1.6), (t < 2.6), (t < 3.6)],
        [0.0, 1.0, 0.0, 1.0],
        default=0.0,
    )
    q = np.zeros_like(t)
    value = 0.0
    for edge in edges:
        value = float(np.interp(edge - 1e-6, t, d))
        q[t >= edge] = value

    ax.plot(t, clk + 3.3, color=PRIMARY, drawstyle="steps-post", linewidth=1.7)
    ax.plot(t, d + 1.9, color=OKABE_ITO["orange"], drawstyle="steps-post", linewidth=1.7)
    ax.plot(t, q + 0.5, color=SECONDARY, drawstyle="steps-post", linewidth=2.0)
    for edge in edges:
        ax.axvline(edge, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)

    ax.text(-0.06, 3.45, "CLK", ha="right", va="center", fontsize=10, color=PRIMARY)
    ax.text(-0.06, 2.05, "D", ha="right", va="center", fontsize=10, color=OKABE_ITO["orange"])
    ax.text(-0.06, 0.65, "Q", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax.annotate("↑ 沿采样", xy=(2.5, 3.3), xytext=(2.7, 3.85), fontsize=9,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=1.0))
    ax.text(2.0, 1.2, "D 在沿间变化，Q 不变", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(-0.3, 4)
    ax.set_ylim(0, 4.4)
    ax.set_xlabel("时间")
    ax.set_yticks([])
    ax.set_title("边沿 D 触发器：只在↑采样", fontsize=11, pad=6)
    ax.grid(True, axis="x", linestyle="--")


def _setup_hold(ax):
    ax.set_xlim(-1.0, 1.5)
    ax.set_ylim(-0.2, 3.9)
    ax.axis("off")
    ax.set_title("建立/保持窗口：数据要提前站稳", fontsize=11, pad=6)

    # 时钟：t=0 上升。
    ax.plot([-1.0, 0.0, 0.0, 1.5], [0.6, 0.6, 1.5, 1.5], color=PRIMARY, linewidth=1.8)
    ax.text(-0.95, 0.35, "CLK", fontsize=10, color=PRIMARY)

    # 数据：在 -0.4 变化，之后跨越时钟沿保持稳定。
    ax.plot([-1.0, -0.4, -0.4, 1.5], [2.2, 2.2, 3.0, 3.0], color=OKABE_ITO["orange"], linewidth=1.8)
    ax.text(-0.95, 2.45, "D", fontsize=10, color=OKABE_ITO["orange"])

    ax.axvspan(-0.45, 0.0, color=SECONDARY, alpha=0.12)
    ax.axvspan(0.0, 0.3, color=ACCENT, alpha=0.12)
    ax.annotate("", xy=(-0.4, 3.35), xytext=(0.0, 3.35),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, linewidth=1.2))
    ax.text(-0.2, 3.42, "$t_{su}$", ha="center", fontsize=10, color=SECONDARY)
    ax.annotate("", xy=(0.0, 1.05), xytext=(0.3, 1.05),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.2))
    ax.text(0.15, 0.75, "$t_h$", ha="center", fontsize=10, color=ACCENT)
    ax.axvline(0.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.text(0.03, 0.15, "有效沿", fontsize=9, color=OKABE_ITO["grey"])


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.5）：新增图解
# ---------------------------------------------------------------------------


def _nbox(ax, xy, w, h, text, color=PRIMARY, fs=9.5, fc="white", lw=1.6):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle(xy, w, h, facecolor=fc, edgecolor=color, linewidth=lw, zorder=2))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=fs, color=color, zorder=3)


def _wire(ax, pts, color="#333333", lw=1.4, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=1)


def _arr(ax, p0, p1, color="#333333", lw=1.4):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=color, lw=lw, zorder=1))


def _wire_arrow(ax, pts, color="#333333", lw=1.4):
    if len(pts) > 2:
        _wire(ax, pts[:-1], color=color, lw=lw)
    _arr(ax, pts[-2], pts[-1], color=color, lw=lw)


def _ff_overview_tree(output_dir: Path | None) -> Path:
    """时序逻辑的反馈回路与锁存器/触发器分类。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.set_title("时序逻辑 = 组合逻辑 + 存储元件", fontsize=10.5)
    _nbox(ax1, (1.2, 4.2), 2.6, 1.4, "组合逻辑", PRIMARY)
    _nbox(ax1, (6.2, 4.2), 2.6, 1.4, "存储元件\n锁存器 / 触发器", SECONDARY)
    _arr(ax1, (0.2, 4.9), (1.2, 4.9))
    ax1.text(0.2, 5.25, "输入", fontsize=9)
    _arr(ax1, (3.8, 4.9), (6.2, 4.9))
    ax1.text(4.55, 5.25, "次态", fontsize=9)
    _arr(ax1, (8.8, 4.9), (9.6, 4.9))
    ax1.text(9.65, 4.9, "输出", fontsize=9, va="center")
    _wire_arrow(ax1, [(7.5, 4.2), (7.5, 2.6), (2.5, 2.6), (2.5, 4.2)], color=SECONDARY)
    ax1.text(5.0, 2.2, "现态反馈回组合逻辑", ha="center", fontsize=8.5, color="#333333")
    ax1.text(5.0, 1.0, "存储元件由时钟或使能决定何时更新", ha="center", fontsize=8.5, color=GREY)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 7)
    ax2.axis("off")
    ax2.set_title("两类存储元件：电平触发 vs 边沿触发", fontsize=10.5)
    _nbox(ax2, (0.3, 4.1), 4.2, 1.8,
          "锁存器（Latch）\n电平 / 使能触发，异步\n使能有效期间跟着输入变", PRIMARY, fs=8.5)
    _nbox(ax2, (5.4, 4.1), 4.2, 1.8,
          "触发器（Flip-Flop）\n时钟边沿触发，同步\n只在时钟跳变沿采样", SECONDARY, fs=8.5)
    ax2.text(2.4, 3.35, "SR / D / JK / T", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(7.5, 3.35, "SR / JK / D / T", ha="center", fontsize=9, color=SECONDARY)
    ax2.plot([0.5, 0.5, 4.5, 4.5], [2.0, 2.4, 2.4, 2.0], color=PRIMARY, lw=1.5)
    ax2.text(2.5, 1.65, "使能=1 期间透明", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.plot([5.6, 5.6, 6.8, 6.8, 8.0, 8.0, 9.2, 9.2],
             [1.8, 2.5, 2.5, 1.8, 1.8, 2.5, 2.5, 1.8], color=SECONDARY, lw=1.5)
    ax2.annotate("只在跳变沿采样", xy=(6.8, 2.5), xytext=(6.9, 2.95), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(5.0, 0.65, "锁存器省电但怕空翻；触发器只在约定时刻更新", ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.5", "ff-overview-tree", output_dir)


def _latch_panel(ax, title, gate, s_name, r_name, active_low, bottom):
    from matplotlib.patches import Circle

    ax.set_xlim(-0.6, 10.2)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title(title, fontsize=10.5, pad=4)
    _nbox(ax, (1.4, 3.9), 2.6, 1.7, gate + "\nA", PRIMARY)
    _nbox(ax, (5.8, 2.1), 2.6, 1.7, gate + "\nB", PRIMARY)
    ax.text(-0.15, 5.1, s_name, ha="right", va="center", fontsize=10.5)
    _arr(ax, (0.1, 5.1), (1.4, 5.1))
    ax.text(4.35, 3.4, r_name, ha="right", va="center", fontsize=10.5)
    _arr(ax, (4.5, 3.4), (5.8, 3.4))
    if active_low:
        ax.add_patch(Circle((1.25, 5.1), 0.1, facecolor="white", edgecolor="#333333", lw=1.0, zorder=3))
        ax.add_patch(Circle((5.65, 3.4), 0.1, facecolor="white", edgecolor="#333333", lw=1.0, zorder=3))
    _wire(ax, [(4.0, 5.2), (4.8, 5.2), (4.8, 2.6), (5.8, 2.6)], color=SECONDARY)
    ax.plot([4.8], [5.2], "o", color=SECONDARY, ms=4)
    ax.text(4.95, 5.45, "$Q$", fontsize=10.5, color=SECONDARY)
    _wire(ax, [(8.4, 3.0), (9.0, 3.0), (9.0, 6.4), (0.8, 6.4), (0.8, 4.3), (1.4, 4.3)], color=ACCENT)
    ax.plot([9.0], [3.0], "o", color=ACCENT, ms=4)
    ax.text(9.05, 3.0, "$\\overline{Q}$", fontsize=10.5, color=ACCENT, va="center")
    ax.text(5.0, 0.75, bottom, ha="center", fontsize=8.3, color="#333333")


def _sr_latch_nand_nor(output_dir: Path | None) -> Path:
    """或非门（高有效）与与非门（低有效）SR 锁存器并排对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    _latch_panel(ax1, "或非门版：高有效", "或非门", "$S$", "$R$", False,
                 "S=1,R=0 置位；S=0,R=1 复位\nS=R=0 保持；S=R=1 禁止")
    _latch_panel(ax2, "与非门版：低有效", "与非门", "$\\overline{S}$", "$\\overline{R}$", True,
                 "$\\overline{S}$=0,$\\overline{R}$=1 置位；$\\overline{S}$=1,$\\overline{R}$=0 复位\n"
                 "$\\overline{S}=\\overline{R}=1$ 保持；$\\overline{S}=\\overline{R}=0$ 禁止")
    return save(fig, "3.5", "sr-latch-nand-nor", output_dir)


def _d_latch_transparent(output_dir: Path | None) -> Path:
    """D 锁存器：EN=1 透明、EN=0 锁存。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.0)
    timing(ax, [
        {"name": "EN", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)]},
        {"name": "D", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.2, 0), (1.2, 1.8, 1), (1.8, 2.6, 0), (2.6, 3.3, 1), (3.3, 4.1, 0),
                    (4.1, 4.8, 1), (4.8, 5.6, 0), (5.6, 6.4, 1), (6.4, 7.2, 0), (7.2, 8, 1)]},
        {"name": "Q", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1.2, 0), (1.2, 1.8, 1), (1.8, 2.6, 0), (2.6, 3.3, 1), (3.3, 4.1, 0),
                    (4.1, 4.8, 1), (4.8, 8, 0)]},
    ], t_max=8, phases=[(1, 5, "透明：Q 跟随 D"), (5, 8, "锁存：Q 保持")],
        marks=[(5, "EN 变低：锁住")])
    ax.set_title("D 锁存器：门开着 Q 跟着 D，门关上 Q 停住", fontsize=10.5)
    return save(fig, "3.5", "d-latch-transparent", output_dir)


def _jk_latch_structure(output_dir: Path | None) -> Path:
    """JK 锁存器：SR 锁存器加输出反馈。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("JK 锁存器：用输出反馈把 S=R=1 变成翻转", fontsize=10.5, pad=4)
    _nbox(ax, (2.6, 4.1), 1.6, 1.4, "与门\nJ*Q'*E", PRIMARY, fs=8.2)
    _nbox(ax, (2.6, 1.8), 1.6, 1.4, "与门\nK*Q*E", PRIMARY, fs=8.2)
    _nbox(ax, (5.6, 2.0), 2.4, 2.6, "SR 锁存器\n（带使能 E）", SECONDARY, fs=9)
    ax.text(0.15, 5.15, "$J$", ha="right", va="center", fontsize=10.5)
    _arr(ax, (0.3, 5.15), (2.6, 5.15))
    ax.text(0.15, 2.85, "$K$", ha="right", va="center", fontsize=10.5)
    _arr(ax, (0.3, 2.85), (2.6, 2.85))
    ax.text(0.15, 0.6, "$E$", ha="right", va="center", fontsize=10.5)
    _wire(ax, [(0.3, 0.6), (3.4, 0.6), (3.4, 1.7)], color=PRIMARY)
    _arr(ax, (3.4, 1.55), (3.4, 1.8), color=PRIMARY)
    ax.plot([1.4], [0.6], "o", color=PRIMARY, ms=4)
    _wire(ax, [(1.4, 0.6), (1.4, 5.8), (3.4, 5.8), (3.4, 5.6)], color=PRIMARY)
    _arr(ax, (3.4, 5.72), (3.4, 5.5), color=PRIMARY)
    _arr(ax, (4.2, 4.8), (5.6, 4.2))
    ax.text(4.7, 4.75, "$S$", fontsize=9.5, color=PRIMARY)
    _arr(ax, (4.2, 2.5), (5.6, 3.1))
    ax.text(4.7, 2.45, "$R$", fontsize=9.5, color=PRIMARY)
    _arr(ax, (8.0, 4.3), (8.9, 4.3), color=SECONDARY)
    ax.text(8.95, 4.55, "$Q$", fontsize=10.5, color=SECONDARY)
    _arr(ax, (8.0, 2.9), (8.9, 2.9), color=ACCENT)
    ax.text(8.95, 3.15, "$\\overline{Q}$", fontsize=10.5, color=ACCENT)
    _wire(ax, [(8.7, 4.3), (9.4, 4.3), (9.4, 1.2), (1.2, 1.2), (1.2, 2.25)], color=SECONDARY)
    _arr(ax, (1.2, 2.25), (2.6, 2.25), color=SECONDARY)
    ax.plot([8.7], [4.3], "o", color=SECONDARY, ms=4)
    ax.text(5.4, 1.0, "Q 反馈到 K 门", ha="center", fontsize=8.2, color=SECONDARY)
    _wire(ax, [(8.7, 2.9), (9.8, 2.9), (9.8, 6.4), (1.2, 6.4), (1.2, 4.55)], color=ACCENT)
    _arr(ax, (1.2, 4.55), (2.6, 4.55), color=ACCENT)
    ax.plot([8.7], [2.9], "o", color=ACCENT, ms=4)
    ax.text(5.4, 6.55, "$\\overline{Q}$ 反馈到 J 门", ha="center", fontsize=8.2, color=ACCENT)
    ax.text(5.0, 0.2, "J=K=1 且 E=1：S=Q'、R=Q，输出翻转一次，不再有禁止态",
            ha="center", fontsize=8.3, color=GREY)
    return save(fig, "3.5", "jk-latch-structure", output_dir)


def _t_latch_toggle(output_dir: Path | None) -> Path:
    """T 锁存器：T=1 每次使能翻转，T=0 保持。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=2.8)
    e_levels = [(0, 0.5, 0), (0.5, 1.0, 1), (1.0, 1.8, 0), (1.8, 2.3, 1), (2.3, 3.0, 0),
                (3.0, 3.5, 1), (3.5, 4.2, 0), (4.2, 4.7, 1), (4.7, 6, 0)]
    timing(ax1, [
        {"name": "E", "kind": "levels", "levels": e_levels},
        {"name": "T", "kind": "levels", "color": ORANGE, "levels": [(0, 6, 1)]},
        {"name": "Q", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1.0, 0), (1.0, 2.3, 1), (2.3, 3.5, 0), (3.5, 4.7, 1), (4.7, 6, 0)]},
    ], t_max=6)
    ax1.set_title("T=1：每个使能脉冲翻转一次", fontsize=10)
    timing(ax2, [
        {"name": "E", "kind": "levels", "levels": e_levels},
        {"name": "T", "kind": "levels", "color": ORANGE, "levels": [(0, 6, 0)]},
        {"name": "Q", "kind": "levels", "color": SECONDARY, "levels": [(0, 6, 0)]},
    ], t_max=6)
    ax2.set_title("T=0：保持原状态", fontsize=10)
    return save(fig, "3.5", "t-latch-toggle", output_dir)


def _rs_race_waveform(output_dir: Path | None) -> Path:
    """R'=S'=0 同时释放后的竞争波形。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    timing(ax, [
        {"name": "$\\overline{R}$", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 1, 1), (1, 3, 0), (3, 6, 1)]},
        {"name": "$\\overline{S}$", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 1, 1), (1, 3, 0), (3, 6, 1)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1, 0), (1, 3, 1), (3, 6, "x")]},
        {"name": "$\\overline{Q}$", "kind": "levels", "color": ACCENT,
         "levels": [(0, 1, 1), (1, 3, 1), (3, 6, "x")]},
    ], t_max=6, phases=[(1, 3, "禁止态：Q=Q'=1"), (3, 6, "同时释放：两门赛跑，结果不确定")],
        marks=[(1, "$\\overline{R}=\\overline{S}=0$"), (3, "同时回到 1")])
    ax.set_title("禁止态与释放竞争：两门同时放开后 Q 不确定", fontsize=10.5)
    return save(fig, "3.5", "rs-race-waveform", output_dir)


def _state_panel(ax, title, eq, loops, fwd, back, note=None):
    from matplotlib.patches import Circle, FancyArrowPatch

    ax.set_xlim(0, 5)
    ax.set_ylim(-0.15, 3.95)
    ax.axis("off")
    ax.set_title(title, fontsize=10.5, pad=4)
    for x, lab in ((1.1, "0"), (3.9, "1")):
        ax.add_patch(Circle((x, 1.75), 0.4, facecolor="white", edgecolor=PRIMARY, lw=1.8, zorder=2))
        ax.text(x, 1.75, lab, ha="center", va="center", fontsize=11, color=PRIMARY, zorder=3)
    ax.add_patch(FancyArrowPatch((1.42, 2.08), (3.58, 2.08), connectionstyle="arc3,rad=-0.25",
                                 arrowstyle="-|>", mutation_scale=12, color=SECONDARY, lw=1.4, zorder=1))
    ax.text(2.5, 2.62, fwd, ha="center", va="center", fontsize=8.2, color=SECONDARY)
    ax.add_patch(FancyArrowPatch((3.58, 1.42), (1.42, 1.42), connectionstyle="arc3,rad=-0.25",
                                 arrowstyle="-|>", mutation_scale=12, color=ACCENT, lw=1.4, zorder=1))
    ax.text(2.5, 0.88, back, ha="center", va="center", fontsize=8.2, color=ACCENT)
    for x, text in ((1.1, loops[0]), (3.9, loops[1])):
        ax.add_patch(FancyArrowPatch((x - 0.22, 2.1), (x + 0.22, 2.1), connectionstyle="arc3,rad=-1.7",
                                     arrowstyle="-|>", mutation_scale=9, color=PRIMARY, lw=1.2, zorder=1))
        ax.text(x, 2.95, text, ha="center", va="center", fontsize=7.8, color="#333333")
    if note:
        ax.text(2.5, 0.18, note, ha="center", va="center", fontsize=8.2, color=GREY)
    if eq:
        ax.text(2.5, 3.55, eq, ha="center", va="center", fontsize=9.5, color=PRIMARY)


def _rs_state_diagram(output_dir: Path | None) -> Path:
    """基本 RS 触发器状态转换图。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=3.8)
    _state_panel(ax, "基本 RS 触发器状态转换图", "$Q_{n+1}=S+\\overline{R}\\,Q_n$",
                 ("S=0,R=0", "S=0,R=0"), "S=1,R=0 置位", "S=0,R=1 复位",
                 "S=R=1 禁止：Q 与 Q' 同时为 1，释放后不确定")
    return save(fig, "3.5", "rs-state-diagram", output_dir)


def _sync_rs_timing(output_dir: Path | None) -> Path:
    """同步 RS 触发器：CP=1 响应，CP=0 保持。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.2)
    timing(ax, [
        {"name": "CP", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "S", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.2, 0), (1.2, 1.8, 1), (1.8, 2.2, 0), (2.2, 2.8, 1), (2.8, 8, 0)]},
        {"name": "R", "kind": "levels", "color": ACCENT,
         "levels": [(0, 4.2, 0), (4.2, 4.8, 1), (4.8, 6.2, 0), (6.2, 6.6, 1), (6.6, 8, 0)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1.2, 0), (1.2, 4.2, 1), (4.2, 8, 0)]},
    ], t_max=8, phases=[(1, 2, "响应"), (2, 3, "保持"), (3, 4, "响应"), (4, 5, "保持"),
                        (5, 6, "响应"), (6, 7, "保持"), (7, 8, "响应")])
    ax.set_title("同步 RS：CP=1 时才看 S、R；CP=0 保持", fontsize=10.5)
    return save(fig, "3.5", "sync-rs-timing", output_dir)


def _sync_d_block(output_dir: Path | None) -> Path:
    """同步 D 触发器的门控结构。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("同步 D 触发器：反相器消除 SR 的禁止态", fontsize=10.5, pad=4)
    _nbox(ax, (3.0, 4.0), 1.6, 1.4, "与门", PRIMARY, fs=9)
    _nbox(ax, (3.0, 1.8), 1.6, 1.4, "与门", PRIMARY, fs=9)
    _nbox(ax, (5.8, 2.2), 2.4, 2.4, "SR 锁存器", SECONDARY, fs=9.5)
    ax.text(0.15, 5.05, "$D$", ha="right", va="center", fontsize=10.5)
    _wire(ax, [(0.4, 5.05), (3.0, 5.05)])
    _arr(ax, (2.7, 5.05), (3.0, 5.05))
    ax.plot([1.2], [5.05], "o", color="#333333", ms=4)
    _wire(ax, [(1.2, 5.05), (1.2, 2.85)])
    _arr(ax, (1.2, 2.85), (1.4, 2.85))
    _nbox(ax, (1.4, 2.5), 0.9, 0.7, "非", ACCENT, fs=9)
    _arr(ax, (2.3, 2.85), (3.0, 2.85), color=ACCENT)
    ax.text(2.6, 3.2, "$\\overline{D}$", fontsize=9.5, color=ACCENT)
    ax.text(0.15, 1.2, "CP", ha="right", va="center", fontsize=10.5)
    _wire(ax, [(0.4, 1.2), (2.7, 1.2), (2.7, 4.45)], color=PRIMARY)
    _arr(ax, (2.7, 4.45), (3.0, 4.45), color=PRIMARY)
    _arr(ax, (2.7, 2.25), (3.0, 2.25), color=PRIMARY)
    ax.plot([2.7], [2.25], "o", color=PRIMARY, ms=4)
    ax.text(2.7, 0.85, "CP", ha="center", fontsize=8.5, color=PRIMARY)
    _arr(ax, (4.6, 4.7), (5.8, 4.0))
    ax.text(4.95, 4.65, "$S$", fontsize=9.5, color=PRIMARY)
    _arr(ax, (4.6, 2.5), (5.8, 3.1))
    ax.text(4.95, 2.45, "$R$", fontsize=9.5, color=PRIMARY)
    _arr(ax, (8.2, 4.0), (9.2, 4.0), color=SECONDARY)
    ax.text(9.25, 4.0, "$Q$", fontsize=10.5, color=SECONDARY, va="center")
    _arr(ax, (8.2, 3.0), (9.2, 3.0), color=ACCENT)
    ax.text(9.25, 3.0, "$\\overline{Q}$", fontsize=10.5, color=ACCENT, va="center")
    ax.text(5.0, 0.35, "CP=1：S=D、R=D'，Q 跟随 D；CP=0：S=R=0，Q 保持",
            ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.5", "sync-d-block", output_dir)


def _sync_race_waveform(output_dir: Path | None) -> Path:
    """电平触发空翻：CP=1 期间 Q 跟着 D 多次翻转。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.2)
    timing(ax, [
        {"name": "CP", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)]},
        {"name": "D", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.2, 0), (1.2, 1.8, 1), (1.8, 2.6, 0), (2.6, 3.4, 1), (3.4, 4.2, 0),
                    (4.2, 5.5, 1), (5.5, 6.5, 0), (6.5, 7.2, 1), (7.2, 8, 0)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1.2, 0), (1.2, 1.8, 1), (1.8, 2.6, 0), (2.6, 3.4, 1), (3.4, 4.2, 0),
                    (4.2, 5, 1), (5, 8, 1)]},
    ], t_max=8, phases=[(1, 5, "CP=1：Q 跟着 D 多次翻转（空翻）"), (5, 8, "CP=0：保持")],
        marks=[(1, "CP 上升沿"), (5, "CP 下降沿")])
    ax.set_title("电平触发：CP 高电平期间 Q 多次翻转（空翻）", fontsize=10.5)
    return save(fig, "3.5", "sync-race-waveform", output_dir)


def _master_slave_rs(output_dir: Path | None) -> Path:
    """主从 RS 触发器结构框图与波形。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.55)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5)
    ax1.axis("off")
    ax1.set_title("主从 RS 结构：两级锁存器接力", fontsize=10.5, pad=4)
    _nbox(ax1, (1.8, 2.0), 2.6, 2.0, "主触发器\n（CP=1 透明）", PRIMARY, fs=8.8)
    _nbox(ax1, (5.6, 2.0), 2.6, 2.0, "从触发器\n（CP=0 透明）", SECONDARY, fs=8.8)
    ax1.text(0.2, 3.4, "$S$", fontsize=10.5, va="center")
    _arr(ax1, (0.55, 3.4), (1.8, 3.4))
    ax1.text(0.2, 2.6, "$R$", fontsize=10.5, va="center")
    _arr(ax1, (0.55, 2.6), (1.8, 2.6))
    _arr(ax1, (4.4, 3.4), (5.6, 3.4))
    _arr(ax1, (4.4, 2.6), (5.6, 2.6))
    _arr(ax1, (8.2, 3.4), (9.2, 3.4), color=SECONDARY)
    ax1.text(9.25, 3.4, "$Q$", fontsize=10.5, color=SECONDARY, va="center")
    _arr(ax1, (8.2, 2.6), (9.2, 2.6), color=ACCENT)
    ax1.text(9.25, 2.6, "$\\overline{Q}$", fontsize=10.5, color=ACCENT, va="center")
    ax1.text(0.2, 0.8, "CP", fontsize=9.5, va="center", color=PRIMARY)
    _wire(ax1, [(0.55, 0.8), (4.9, 0.8)], color=PRIMARY)
    _arr(ax1, (3.1, 0.8), (3.1, 2.0), color=PRIMARY)
    ax1.plot([3.1], [0.8], "o", color=PRIMARY, ms=4)
    _nbox(ax1, (4.9, 0.45), 0.9, 0.7, "非", PRIMARY, fs=9)
    _wire(ax1, [(5.8, 0.8), (6.9, 0.8)], color=PRIMARY)
    _arr(ax1, (6.9, 0.8), (6.9, 2.0), color=PRIMARY)
    ax1.text(6.2, 1.05, "CP'", fontsize=8.5, color=PRIMARY)
    ax1.text(5.0, 0.08, "CP=1：主接收、从封锁；CP 下降沿：从接管、主封锁",
             ha="center", fontsize=8.3, color=GREY)
    timing(ax2, [
        {"name": "CP", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 9, 0)]},
        {"name": "S", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.5, 0), (1.5, 2.0, 1), (2.0, 9, 0)]},
        {"name": "$Q_{M}$", "kind": "levels", "color": SKY,
         "levels": [(0, 1.5, 0), (1.5, 9, 1)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY, "levels": [(0, 5, 0), (5, 9, 1)]},
    ], t_max=9, phases=[(1, 5, "CP=1：主透明、从保持"), (5, 9, "CP=0：从透明、主封锁")],
        marks=[(1, "CP 上升沿"), (5, "CP 下降沿：从接管")])
    ax2.set_title("主从 RS 波形：主只记第一次置位，从在下降沿更新", fontsize=10)
    return save(fig, "3.5", "master-slave-rs", output_dir)


def _master_slave_jk(output_dir: Path | None) -> Path:
    """主从 JK 触发器波形：CP 下降沿更新，J=K=1 翻转。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    timing(ax, [
        {"name": "CP", "kind": "levels", "levels": [(0, 1, 0), (1, 4, 1), (4, 5, 0), (5, 8, 1), (8, 9, 0)]},
        {"name": "$J$", "kind": "levels", "color": ORANGE, "levels": [(0, 0.6, 0), (0.6, 4.2, 1), (4.2, 9, 0)]},
        {"name": "$K$", "kind": "levels", "color": ACCENT, "levels": [(0, 0.6, 0), (0.6, 8.2, 1), (8.2, 9, 0)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY, "levels": [(0, 4, 0), (4, 8, 1), (8, 9, 0)]},
    ], t_max=9, phases=[(1, 4, "CP=1：主接收"), (4, 5, "从接管"), (5, 8, "CP=1：主接收"), (8, 9, "从接管")],
        marks=[(4, "下降沿：翻转"), (8, "下降沿：复位")])
    ax.set_title("主从 JK：在 CP 下降沿更新；J=K=1 时翻转", fontsize=10.5)
    return save(fig, "3.5", "master-slave-jk", output_dir)


def _trigger_modes_compare(output_dir: Path | None) -> Path:
    """同一 D 与时钟下，电平 / 主从 / 边沿三种触发方式对比。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=3.8)
    d_levels = [(0, 2.4, 1), (2.4, 2.9, 0), (2.9, 3.4, 1), (3.4, 3.8, 0), (3.8, 4.3, 1),
                (4.3, 5.0, 0), (5.0, 5.6, 1), (5.6, 6.4, 0), (6.4, 7.0, 1), (7.0, 7.5, 0),
                (7.5, 8.4, 1), (8.4, 9.0, 0), (9.0, 9.6, 1), (9.6, 10.5, 0), (10.5, 11.2, 1),
                (11.2, 12, 0)]
    timing(ax, [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 4, "color": PRIMARY},
        {"name": "D", "kind": "levels", "color": ORANGE, "levels": d_levels},
        {"name": "Q 电平", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 2, 0), (2, 2.4, 1), (2.4, 2.9, 0), (2.9, 3.4, 1), (3.4, 3.8, 0),
                    (3.8, 6, 1), (6, 6.4, 0), (6.4, 7, 1), (7, 7.5, 0), (7.5, 10, 1),
                    (10, 10.5, 0), (10.5, 11.2, 1), (11.2, 12, 0)]},
        {"name": "Q 主从", "kind": "levels", "color": SKY,
         "levels": [(0, 4, 0), (4, 12, 1)]},
        {"name": "Q 边沿", "kind": "levels", "color": GREEN,
         "levels": [(0, 2, 0), (2, 6, 1), (6, 10, 0), (10, 12, 1)]},
    ], t_max=12, phases=[(2, 4, "空翻"), (6, 8, "空翻"), (10, 12, "空翻")],
        marks=[(2, "上升沿"), (4, "下降沿"), (6, "上升沿"), (8, "下降沿"), (10, "上升沿")])
    ax.set_title("同一 D 与时钟下：电平触发会空翻，主从只在下降沿、边沿只在上升沿更新", fontsize=10)
    return save(fig, "3.5", "trigger-modes-compare", output_dir)


def _edge_t_div2(output_dir: Path | None) -> Path:
    """边沿 T 触发器：T=1 翻转、T=0 保持，实现二分频。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.0)
    timing(ax, [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "$T$", "kind": "levels", "color": ORANGE, "levels": [(0, 4, 1), (4, 8, 0)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1, 0), (1, 3, 1), (3, 8, 0)]},
    ], t_max=8, phases=[(0, 4, "T=1：每个上升沿翻转"), (4, 8, "T=0：保持")])
    for e in (1, 3, 5, 7):
        ax.axvline(e, color=GREY, ls=":", lw=0.9)
    ax.set_title("边沿 T 触发器：T=1 时每个上升沿翻转，输出二分频", fontsize=10.5)
    return save(fig, "3.5", "edge-t-div2", output_dir)


def _four_state_diagrams(output_dir: Path | None) -> Path:
    """SR / JK / D / T 四个状态转换图 2x2 并排。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=3.1)
    _state_panel(axes[0], "SR 触发器", "$Q_{n+1}=S+\\overline{R}\\,Q_n$",
                 ("S=0,R=0", "S=0,R=0"), "S=1,R=0 置位", "S=0,R=1 复位",
                 "S=R=1 禁止")
    _state_panel(axes[1], "JK 触发器", "$Q_{n+1}=J\\overline{Q_n}+\\overline{K}Q_n$",
                 ("J=0,K=X", "J=X,K=0"), "J=1,K=X 置位", "J=X,K=1 复位",
                 "J=K=1 翻转")
    _state_panel(axes[2], "D 触发器", "$Q_{n+1}=D$",
                 ("D=0", "D=1"), "D=1", "D=0", "无禁止态")
    _state_panel(axes[3], "T 触发器", "$Q_{n+1}=T\\oplus Q_n$",
                 ("T=0", "T=0"), "T=1 翻转", "T=1 翻转", "T=0 保持，T=1 翻转")
    return save(fig, "3.5", "four-state-diagrams", output_dir)


def _jk_kmap(output_dir: Path | None) -> Path:
    """JK 次态表：左列看 J，右列看 K 的反。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=5.6, height=3.4)
    grid = [[0, 1], [0, 0], [1, 1], [1, 0]]
    texts = [["0 保持", "1 保持"], ["0 复位", "0 复位"], ["1 置位", "1 置位"], ["1 翻转", "0 翻转"]]
    colors = ["#EAF2F8", "#EAF2F8", "#FDEBD0", "#FDEBD0", "#D5F5E3", "#D5F5E3", "#E8DAEF", "#E8DAEF"]
    heatmap(ax, grid, rows=["J=0,K=0", "J=0,K=1", "J=1,K=0", "J=1,K=1"],
            cols=["$Q_n=0$", "$Q_n=1$"], texts=texts, cell_colors=colors, fontsize=9.5)
    ax.add_patch(Rectangle((-0.5, 1.5), 1, 2, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.add_patch(Rectangle((0.5, -0.5), 1, 2, fill=False, edgecolor=ACCENT, lw=2.0))
    ax.set_ylim(3.55, -1.15)
    ax.text(0.0, -0.85, "左列（$Q_n=0$）看 J：J=1 就置 1", ha="center", va="center",
            fontsize=8.5, color=SECONDARY)
    ax.text(1.0, -0.85, "右列（$Q_n=1$）看 K：K=0 保持 1", ha="center", va="center",
            fontsize=8.5, color=ACCENT)
    ax.set_title("JK 次态表：$Q_{n+1}=J\\overline{Q_n}+\\overline{K}Q_n$", fontsize=10.5)
    return save(fig, "3.5", "jk-kmap", output_dir)


def _d_ff_register(output_dir: Path | None) -> Path:
    """D 触发器符号与一位延迟波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.0, width_ratios=[0.85, 1.35])
    ax1.set_xlim(0, 5)
    ax1.set_ylim(0, 4.5)
    ax1.axis("off")
    ax1.set_title("D 触发器符号", fontsize=10)
    _nbox(ax1, (1.2, 1.2), 2.4, 2.2, "D\n触发器", PRIMARY, fs=10)
    ax1.text(0.15, 2.8, "$D$", ha="right", va="center", fontsize=10.5)
    _arr(ax1, (0.3, 2.8), (1.2, 2.8))
    ax1.text(0.15, 1.8, "CLK", ha="right", va="center", fontsize=10)
    _arr(ax1, (0.3, 1.8), (1.2, 1.8))
    ax1.plot([1.2, 1.42, 1.2], [1.95, 1.8, 1.65], color="#333333", lw=1.2)
    _arr(ax1, (3.6, 2.8), (4.5, 2.8), color=SECONDARY)
    ax1.text(4.55, 2.8, "$Q$", fontsize=10.5, color=SECONDARY, va="center")
    _arr(ax1, (3.6, 1.8), (4.5, 1.8), color=ACCENT)
    ax1.text(4.55, 1.8, "$\\overline{Q}$", fontsize=10.5, color=ACCENT, va="center")
    ax1.text(2.5, 0.45, "$Q_{n+1}=D$（上升沿采样）", ha="center", fontsize=9, color=GREY)
    timing(ax2, [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
        {"name": "$D$", "kind": "levels", "color": ORANGE,
         "levels": [(0, 1.5, 1), (1.5, 2.5, 0), (2.5, 3.5, 1), (3.5, 4.5, 0),
                    (4.5, 5.5, 1), (5.5, 6.5, 0), (6.5, 7.5, 1), (7.5, 8, 0)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 1, 0), (1, 5, 1), (5, 8, 0)]},
    ], t_max=8)
    for e in (1, 3, 5, 7):
        ax2.axvline(e, color=GREY, ls=":", lw=0.9)
    ax2.set_title("Q 只在上升沿取 D", fontsize=10)
    return save(fig, "3.5", "d-ff-register", output_dir)


def _jk_to_d_circuit(output_dir: Path | None) -> Path:
    """JK 触发器转 D 触发器：J=D，K=D'。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.8)
    ax.axis("off")
    ax.set_title("JK 触发器转 D 触发器：J 接 D，K 接 D'", fontsize=10.5, pad=4)
    _nbox(ax, (4.0, 2.0), 2.6, 2.6, "JK\n触发器", PRIMARY, fs=10)
    ax.text(0.2, 3.8, "$D$", ha="right", va="center", fontsize=10.5)
    _wire(ax, [(0.45, 3.8), (2.2, 3.8)])
    ax.plot([2.2], [3.8], "o", color="#333333", ms=4)
    _wire(ax, [(2.2, 3.8), (2.2, 4.25)])
    _arr(ax, (2.2, 4.25), (4.0, 4.25))
    ax.text(3.1, 4.55, "$J=D$", ha="center", fontsize=9, color=SECONDARY)
    _wire(ax, [(2.2, 3.8), (2.2, 2.95), (2.6, 2.95)])
    _nbox(ax, (2.6, 2.6), 0.9, 0.7, "非", ACCENT, fs=9)
    _arr(ax, (3.5, 2.95), (4.0, 2.95), color=ACCENT)
    ax.text(3.75, 3.35, "$K=\\overline{D}$", ha="center", fontsize=9, color=ACCENT)
    _arr(ax, (4.7, 1.0), (4.7, 2.0), color=PRIMARY)
    ax.text(4.7, 0.72, "CP", ha="center", fontsize=9, color=PRIMARY)
    _arr(ax, (6.6, 4.25), (7.8, 4.25), color=SECONDARY)
    ax.text(7.85, 4.25, "$Q$", fontsize=10.5, color=SECONDARY, va="center")
    _arr(ax, (6.6, 2.95), (7.8, 2.95), color=ACCENT)
    ax.text(7.85, 2.95, "$\\overline{Q}$", fontsize=10.5, color=ACCENT, va="center")
    ax.text(5.0, 5.35, "D=1：J=1,K=0 置位；D=0：J=0,K=1 复位，次态等于 D",
            ha="center", fontsize=8.5, color=GREY)
    return save(fig, "3.5", "jk-to-d-circuit", output_dir)


def _setup_time(output_dir: Path | None) -> Path:
    """建立时间：有效沿前数据必须稳定。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=2.9)
    timing(ax, [
        {"name": "CLK", "kind": "levels", "levels": [(0, 3, 0), (3, 6, 1)]},
        {"name": "$D$", "kind": "levels", "color": ORANGE, "levels": [(0, 2.2, 0), (2.2, 6, 1)]},
    ], t_max=6, marks=[(3, "有效沿")], marks_bottom=True)
    ax.axvspan(2.2, 3.0, color=ORANGE, alpha=0.16)
    tr = ax.get_xaxis_transform()
    ax.annotate("", xy=(2.2, 0.86), xytext=(3.0, 0.86), xycoords=tr, textcoords=tr,
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(2.6, 0.89, "$t_{su}$", ha="center", va="bottom", fontsize=10, color=ORANGE, transform=tr)
    ax.text(2.25, -0.92, "D 提前稳定", fontsize=8.5, color=GREY)
    ax.set_title("建立时间：数据要在有效沿前提前站稳 $t_{su}$", fontsize=10.5)
    return save(fig, "3.5", "setup-time", output_dir)


def _hold_time(output_dir: Path | None) -> Path:
    """保持时间：有效沿后数据还要再站稳。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=2.9)
    timing(ax, [
        {"name": "CLK", "kind": "levels", "levels": [(0, 2, 0), (2, 6, 1)]},
        {"name": "$D$", "kind": "levels", "color": ORANGE, "levels": [(0, 2.6, 0), (2.6, 6, 1)]},
    ], t_max=6, marks=[(2, "有效沿")], marks_bottom=True)
    ax.axvspan(2.0, 2.6, color=ACCENT, alpha=0.16)
    tr = ax.get_xaxis_transform()
    ax.annotate("", xy=(2.0, 0.86), xytext=(2.6, 0.86), xycoords=tr, textcoords=tr,
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax.text(2.3, 0.89, "$t_h$", ha="center", va="bottom", fontsize=10, color=ACCENT, transform=tr)
    ax.text(2.7, -0.92, "沿后仍保持", fontsize=8.5, color=GREY)
    ax.set_title("保持时间：时钟沿之后数据还要再站稳 $t_h$", fontsize=10.5)
    return save(fig, "3.5", "hold-time", output_dir)


def _prop_delay(output_dir: Path | None) -> Path:
    """传输延迟：时钟有效沿到 Q 翻转的滞后。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.0)
    timing(ax, [
        {"name": "CLK", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1)]},
        {"name": "$Q$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 3.2, 0), (3.2, 7.0, 1), (7.0, 8, 0)]},
    ], t_max=8, marks=[(2, "有效沿"), (6, "有效沿")], marks_bottom=True)
    ax.axvspan(2.0, 3.2, color=SECONDARY, alpha=0.14)
    ax.axvspan(6.0, 7.0, color=ACCENT, alpha=0.14)
    tr = ax.get_xaxis_transform()
    ax.annotate("", xy=(2.0, 0.86), xytext=(3.2, 0.86), xycoords=tr, textcoords=tr,
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(2.6, 0.89, "$t_{PLH}$", ha="center", va="bottom", fontsize=9.5, color=SECONDARY, transform=tr)
    ax.annotate("", xy=(6.0, 0.86), xytext=(7.0, 0.86), xycoords=tr, textcoords=tr,
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax.text(6.5, 0.89, "$t_{PHL}$", ha="center", va="bottom", fontsize=9.5, color=ACCENT, transform=tr)
    ax.set_title("传输延迟：从时钟有效沿到 Q 翻转的滞后", fontsize=10.5)
    return save(fig, "3.5", "prop-delay", output_dir)


def _fmax_budget(output_dir: Path | None) -> Path:
    """最高时钟频率：一个周期装下建立时间、传输延迟和裕量。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=2.7)
    y = 1.0
    ax.barh(y, 0.5, left=0, height=0.5, color=PRIMARY, edgecolor="white")
    ax.barh(y, 1.5, left=0.5, height=0.5, color=SKY, edgecolor="white")
    ax.barh(y, 0.4, left=2.0, height=0.5, color=ORANGE, edgecolor="white")
    ax.text(0.25, y, "0.5", ha="center", va="center", fontsize=9, color="white")
    ax.text(1.25, y, "1.5", ha="center", va="center", fontsize=9, color="#333333")
    ax.text(2.2, y, "0.4", ha="center", va="center", fontsize=9, color="#333333")
    ax.text(0.25, y + 0.42, "$t_{su}$", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(1.25, y + 0.42, "$t_{pd}$", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(2.2, y + 0.42, "$t_{margin}$", ha="center", fontsize=9.5, color=ORANGE)
    ax.annotate("", xy=(0, y - 0.5), xytext=(2.4, y - 0.5),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.2))
    ax.text(1.2, y - 0.72, "$T_{min}=0.5+1.5+0.4=2.4$ ns", ha="center", fontsize=9.5)
    ax.text(2.65, y, "$\\to f_{max}\\approx 417$ MHz", va="center", fontsize=10, color=SECONDARY)
    ax.set_xlim(0, 3.9)
    ax.set_ylim(0.1, 1.75)
    ax.set_yticks([])
    ax.set_xlabel("时间 (ns)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("最高时钟频率：一个周期装下三段延迟", fontsize=10.5)
    return save(fig, "3.5", "fmax-budget", output_dir)


def _fmax_example(output_dir: Path | None) -> Path:
    """算一遍：2.4 ns 对应 417 MHz，裕量压到 0 时 500 MHz。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.0, width_ratios=[1.15, 1.0])
    y = 1.0
    ax1.barh(y, 0.5, left=0, height=0.5, color=PRIMARY, edgecolor="white")
    ax1.barh(y, 1.5, left=0.5, height=0.5, color=SKY, edgecolor="white")
    ax1.barh(y, 0.4, left=2.0, height=0.5, color=ORANGE, edgecolor="white")
    ax1.text(0.25, y, "0.5", ha="center", va="center", fontsize=9, color="white")
    ax1.text(1.25, y, "1.5", ha="center", va="center", fontsize=9, color="#333333")
    ax1.text(2.2, y, "0.4", ha="center", va="center", fontsize=9, color="#333333")
    ax1.text(0.25, y + 0.42, "$t_{su}$", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(1.25, y + 0.42, "$t_{pd}$", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(2.2, y + 0.42, "$t_{margin}$", ha="center", fontsize=9, color=ORANGE)
    ax1.text(1.2, 0.42, "$T_{min}=2.4$ ns", ha="center", fontsize=9.5)
    ax1.text(1.2, 0.16, "$f_{max}=1/2.4\\,\\mathrm{ns}\\approx 417$ MHz", ha="center",
             fontsize=9, color=SECONDARY)
    ax1.set_xlim(0, 2.6)
    ax1.set_ylim(0, 1.7)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ns)")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("三段相加得最短周期", fontsize=10)

    margin = np.linspace(0, 1.0, 200)
    f = 1.0 / (2.0 + margin)
    ax2.plot(margin, f, color=PRIMARY, lw=1.8)
    ax2.plot([0.4], [1 / 2.4], "o", color=SECONDARY, ms=6)
    ax2.plot([0.0], [0.5], "o", color=GREEN, ms=6)
    ax2.annotate("裕量 0.4 ns：417 MHz", xy=(0.4, 1 / 2.4), xytext=(0.42, 0.465), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("裕量 0：500 MHz", xy=(0.0, 0.5), xytext=(0.12, 0.525), fontsize=8.5,
                 color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0.32, 0.56)
    ax2.set_xlabel("设计裕量 $t_{margin}$ (ns)")
    ax2.set_ylabel("$f_{max}$ (GHz)")
    ax2.grid(True, ls="--")
    ax2.set_title("裕量越小，频率越高", fontsize=10)
    return save(fig, "3.5", "fmax-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(13.2, 4.3), gridspec_kw={"width_ratios": [1.15, 1.0, 0.85]}
    )
    _sr_latch(ax1)
    _edge_dff(ax2)
    _setup_hold(ax3)
    fig.tight_layout()
    outputs = [save_svg(fig, "3.5", "sr-latch-edge-setup", output_dir)]
    outputs += [
        _ff_overview_tree(output_dir),
        _sr_latch_nand_nor(output_dir),
        _d_latch_transparent(output_dir),
        _jk_latch_structure(output_dir),
        _t_latch_toggle(output_dir),
        _rs_race_waveform(output_dir),
        _rs_state_diagram(output_dir),
        _sync_rs_timing(output_dir),
        _sync_d_block(output_dir),
        _sync_race_waveform(output_dir),
        _master_slave_rs(output_dir),
        _master_slave_jk(output_dir),
        _trigger_modes_compare(output_dir),
        _edge_t_div2(output_dir),
        _four_state_diagrams(output_dir),
        _jk_kmap(output_dir),
        _d_ff_register(output_dir),
        _jk_to_d_circuit(output_dir),
        _setup_time(output_dir),
        _hold_time(output_dir),
        _prop_delay(output_dir),
        _fmax_budget(output_dir),
        _fmax_example(output_dir),
    ]
    return outputs
