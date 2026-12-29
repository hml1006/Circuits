"""4.25 形式验证模型检查：可达状态、坏状态与 BMC 展开反例。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.25"]


def _space_and_bmc(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

    fig, (ax_s, ax_b) = plt.subplots(
        1, 2, figsize=(10.6, 4.6), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.12}
    )

    # 左：状态空间与可达/坏状态
    ax_s.set_xlim(0, 5.2)
    ax_s.set_ylim(0, 4.8)
    ax_s.axis("off")
    ax_s.text(0.1, 4.65, "状态空间：从初态能走到哪里", fontsize=10.8,
              fontweight="bold", color="#333333", va="top")

    ax_s.add_patch(Circle((2.0, 2.55), 1.75, facecolor="#EAF2F8", edgecolor=PRIMARY,
                          linewidth=1.2, linestyle="dashed"))
    ax_s.text(2.0, 4.18, "可达状态 Reach(S0)", ha="center", va="center",
              fontsize=8.6, color=PRIMARY)

    nodes = [(1.5, 2.9), (2.4, 3.15), (2.75, 2.45), (2.2, 1.95), (1.35, 2.15)]
    for i, (x, y) in enumerate(nodes):
        ax_s.add_patch(Circle((x, y), 0.15, facecolor="#FFFFFF", edgecolor=PRIMARY, linewidth=1.2))
        ax_s.text(x, y, f"s{i}", ha="center", va="center", fontsize=7.5)
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)]:
        ax_s.add_patch(
            FancyArrowPatch(nodes[a], nodes[b], arrowstyle="-|>", mutation_scale=8,
                            color="#777777", linewidth=0.9,
                            shrinkA=9, shrinkB=9)
        )

    ax_s.add_patch(Circle((3.95, 1.45), 0.55, facecolor="#FBE3E0", edgecolor=SECONDARY,
                          linewidth=1.5))
    ax_s.text(3.95, 1.45, "Bad\n坏状态", ha="center", va="center", fontsize=8,
              color=SECONDARY)
    ax_s.add_patch(
        FancyArrowPatch((2.85, 1.9), (3.5, 1.6), arrowstyle="-|>", mutation_scale=9,
                        color=SECONDARY, linewidth=1.4)
    )
    ax_s.text(2.95, 0.75, "问题：Reach(S0) ∩ Bad 是否为空？", ha="center",
              fontsize=8.8, color=SECONDARY)

    # 右：BMC 展开
    ax_b.set_xlim(0, 6.6)
    ax_b.set_ylim(0, 4.8)
    ax_b.axis("off")
    ax_b.text(0.1, 4.65, "BMC：只展开前 k 拍找反例", fontsize=10.8,
              fontweight="bold", color="#333333", va="top")

    xs = [0.45, 1.5, 2.55, 3.6, 4.65]
    for i, x in enumerate(xs):
        ec = SECONDARY if i == 4 else PRIMARY
        fc = "#FBE3E0" if i == 4 else "#FFFFFF"
        ax_b.add_patch(
            FancyBboxPatch((x, 2.6), 0.78, 0.62, boxstyle="round,pad=0.02",
                           facecolor=fc, edgecolor=ec, linewidth=1.4)
        )
        ax_b.text(x + 0.39, 2.91, f"s{i}", ha="center", va="center", fontsize=8.5,
                  color=ec)
        if i < len(xs) - 1:
            ax_b.add_patch(
                FancyArrowPatch((x + 0.8, 2.91), (xs[i + 1] - 0.02, 2.91),
                                arrowstyle="-|>", mutation_scale=9,
                                color=SECONDARY if i == 3 else "#333333", linewidth=1.3)
            )

    ax_b.text(4.05, 3.55, "第 k 拍违反性质", ha="center", fontsize=8.3, color=SECONDARY)
    ax_b.text(0.45, 2.15, "I(s0)", fontsize=8, color=OKABE_ITO["grey"])
    ax_b.text(2.55, 2.12, "T(si, si+1)", fontsize=8, color=OKABE_ITO["grey"])

    ax_b.add_patch(
        FancyBboxPatch((0.35, 0.55), 3.75, 0.75, boxstyle="round,pad=0.03",
                       facecolor="#E8F5EE", edgecolor=ACCENT, linewidth=1.2)
    )
    ax_b.text(2.225, 0.925, "SAT？有解 → 这条路径就是最短反例\n无解 → k+1，再试更大边界",
              ha="center", va="center", fontsize=8.4)
    ax_b.add_patch(
        FancyArrowPatch((4.2, 2.55), (3.4, 1.35), arrowstyle="-|>", mutation_scale=9,
                        color=ACCENT, linewidth=1.1, linestyle="dashed")
    )
    ax_b.text(5.35, 0.95, "k 有上限：\n超过仍未找到\n只能报 Unknown",
              ha="center", va="center", fontsize=8, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.25", "model-check-bmc", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.25）：LTL 算子波形、LTL/CTL 树、SVA 窗口、反例形状、
# BDD 可达不动点、算法定位图、走一遍活性 lasso
# ---------------------------------------------------------------------------

import numpy as np
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, panel_grid, point, save, timing


def _rbox(ax, x, y, w, h, text, fc="white", ec=PRIMARY, fs=8.4, lw=1.2, ls="-", color="#333333"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.4)


def _arr(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0, ms=10):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, color=color, linewidth=lw,
                        linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad)
    )


def _wave(ax, y, seq, t0=0.0, dt=1.0, color=PRIMARY, level=0.28, lw=1.7):
    xs, ys = [], []
    prev = None
    for i, ch in enumerate(seq):
        x0, x1 = t0 + i * dt, t0 + (i + 1) * dt
        yy = y + level if ch == "1" else y - level
        if prev is not None and yy != prev:
            xs += [x0, x0]
            ys += [prev, yy]
        else:
            xs.append(x0)
            ys.append(yy)
        xs.append(x1)
        ys.append(yy)
        prev = yy
    ax.plot(xs, ys, color=color, lw=lw)


def _lane_label(ax, y, text, color="#333333", fs=9.2):
    ax.text(-0.02, y, text, transform=ax.get_yaxis_transform(), ha="right", va="center",
            fontsize=fs, color=color)


def _state_row(ax, y, boxes, label="state"):
    """在时序图下方手画一排状态名方框：boxes = [(t0, t1, 文本, fc, ec), ...]。"""
    from matplotlib.patches import Rectangle

    _lane_label(ax, y + 0.2, label, color="#333333", fs=9.0)
    for t0, t1, txt, fc, ec in boxes:
        ax.add_patch(Rectangle((t0, y), t1 - t0, 0.4, facecolor=fc, edgecolor=ec, lw=1.0))
        ax.text((t0 + t1) / 2, y + 0.2, txt, ha="center", va="center", fontsize=8.0, color=ec)


def _timing_ops(output_dir: Path | None) -> Path:
    """1.2 时序逻辑：X/G/F/U 各自检查的时间段，以及 G(req -> F ack) 的响应区域。"""
    fig, (ax1, ax2) = panel_grid(
        2, width=5.1, height=5.0,
        gridspec_kw={"width_ratios": [1.12, 1.0], "wspace": 0.14},
    )

    # 左：四个算子在一条时间轴上的检查范围
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 7.4)
    ax1.axis("off")
    ax1.text(0.0, 7.32, "四个时间算子：各自看哪一段", fontsize=10.4, fontweight="bold",
             color="#333333", va="top")
    for i in range(9):
        ax1.plot([i, i], [0.2, 6.55], color="#E6E6E6", lw=0.6, zorder=0)

    # X：下一拍
    _wave(ax1, 6.05, "01100000", color=PRIMARY)
    _wave(ax1, 5.45, "11000000", color=ORANGE)
    _lane_label(ax1, 6.05, "p", color=PRIMARY)
    _lane_label(ax1, 5.45, "$X\\,p$", color=ORANGE)
    ax1.text(0.12, 6.82, "$X\\,p$：下一拍 p 必须为 1（第 0 拍看第 1 拍）", fontsize=7.8, color=ORANGE, va="center")

    # G：全程
    ax1.fill_between([0, 8], 3.92, 4.72, color=GREEN, alpha=0.12, lw=0)
    _wave(ax1, 4.32, "11111111", color=GREEN)
    _lane_label(ax1, 4.32, "q", color=GREEN)
    ax1.text(0.12, 4.82, "$G\\,q$：从当前时刻起，后面每一拍都要 q=1", fontsize=7.8, color=GREEN, va="center")

    # F：迟早
    ax1.fill_between([0, 5], 2.62, 3.42, color=ORANGE, alpha=0.12, lw=0)
    _wave(ax1, 3.02, "00001000", color=ORANGE)
    _lane_label(ax1, 3.02, "ack", color=ORANGE)
    ax1.text(0.12, 3.52, "$F\\,ack$：从当前时刻起，迟早有一拍 ack=1", fontsize=7.8, color=ORANGE, va="center")
    ax1.annotate("", xy=(4.0, 2.52), xytext=(0.0, 2.52),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.9))
    ax1.text(2.0, 2.28, "等到第 4 拍为止", ha="center", fontsize=7.4, color=ORANGE)

    # U：直到
    ax1.fill_between([1, 4], 0.08, 1.62, color=PURPLE, alpha=0.10, lw=0)
    _wave(ax1, 1.22, "01111000", color=PRIMARY)
    _wave(ax1, 0.58, "00001000", color=ORANGE)
    _lane_label(ax1, 1.22, "req", color=PRIMARY)
    _lane_label(ax1, 0.58, "ack", color=ORANGE)
    ax1.text(0.12, 1.86, "$req\\,U\\,ack$：ack 出现前，req 必须一直为 1", fontsize=7.8, color=PURPLE, va="center")

    # 右：G(req -> F ack)
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 7.4)
    ax2.axis("off")
    ax2.text(0.0, 7.32, "$G(req \\to F\\,ack)$：请求之后最终要有响应", fontsize=10.4,
             fontweight="bold", color="#333333", va="top")
    for i in range(9):
        ax2.plot([i, i], [2.2, 6.25], color="#E6E6E6", lw=0.6, zorder=0)
    ax2.annotate("", xy=(8.0, 6.55), xytext=(0.0, 6.55),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax2.text(4.0, 6.8, "G：整条路径每一拍都要成立", ha="center", fontsize=8.0, color="#555555")

    ax2.fill_between([1, 8], 4.25, 5.35, color=GREEN, alpha=0.10, lw=0)
    _wave(ax2, 5.05, "01100000", color=PRIMARY)
    _wave(ax2, 4.35, "00001000", color=ORANGE)
    _lane_label(ax2, 5.05, "req", color=PRIMARY)
    _lane_label(ax2, 4.35, "ack", color=ORANGE)
    ax2.plot([4.5], [4.35 + 0.28], "o", color=GREEN, ms=6)
    ax2.annotate("第 4 拍 ack 出现 $\\to$ 满足", xy=(4.5, 4.63), xytext=(4.6, 5.95),
                 fontsize=8.0, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.text(0.1, 3.65, "req 置位后，ack 可以在未来任意一拍出现；\n如果永远等不到 ack，就是活性违例。",
             fontsize=8.0, color="#555555", va="top", linespacing=1.5)
    ax2.text(0.1, 2.35, "对应 1.5 节：req 一直为 1、ack 一直为 0，\n反例会停在自环里无限等待。",
             fontsize=7.8, color=SECONDARY, va="top", linespacing=1.5)
    return save(fig, "4.25", "ltl-ops-timeline", output_dir)


def _ltl_ctl_tree(output_dir: Path | None) -> Path:
    """1.2 时序逻辑：LTL 线性路径 vs CTL 分叉树，以及 AF/EF/AG/EG 四个小例。"""
    from matplotlib.patches import Circle, Rectangle

    fig, axes = panel_grid(
        3, width=3.3, height=4.6,
        gridspec_kw={"width_ratios": [1.0, 1.2, 1.35], "wspace": 0.18},
    )
    ax1, ax2, ax3 = axes

    # 左：LTL 线性
    ax1.set_xlim(0, 3.5)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.text(0.05, 4.52, "LTL：时间是一条线", fontsize=10.0, fontweight="bold",
             color="#333333", va="top")
    xs = [0.35, 1.05, 1.75, 2.45, 3.05]
    for i in range(len(xs) - 1):
        _arr(ax1, (xs[i] + 0.2, 2.65), (xs[i + 1] - 0.2, 2.65), color=PRIMARY, lw=1.4, ms=9)
    for i, x in enumerate(xs):
        ax1.add_patch(Circle((x, 2.65), 0.2, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax1.text(x, 2.65, "s%d" % i, ha="center", va="center", fontsize=8.0)
    ax1.text(0.05, 1.95, "每个状态只有一个后继：\n顺着一条路径逐拍检查，\n所有路径都必须满足。",
             fontsize=8.2, color="#555555", va="top", linespacing=1.5)
    ax1.text(0.05, 0.55, "LTL 的量词是隐含的：\n“对所有路径”不需要写出来。", fontsize=7.8, color=PRIMARY, va="top", linespacing=1.5)

    # 中：CTL 分叉树
    ax2.set_xlim(0, 3.7)
    ax2.set_ylim(0, 4.6)
    ax2.axis("off")
    ax2.text(0.05, 4.52, "CTL：时间是一棵分叉树", fontsize=10.0, fontweight="bold",
             color="#333333", va="top")
    nodes = {
        "s0": (1.85, 3.55), "s1": (1.05, 2.65), "s2": (2.65, 2.65),
        "s3": (0.55, 1.7), "s4": (1.45, 1.7), "s5": (2.2, 1.7), "s6": (3.15, 1.7),
    }
    edges = [("s0", "s1"), ("s0", "s2"), ("s1", "s3"), ("s1", "s4"),
             ("s2", "s5"), ("s2", "s6")]
    hot = {("s0", "s1"), ("s1", "s3")}
    for a, b in edges:
        is_hot = (a, b) in hot
        _arr(ax2, nodes[a], nodes[b], color=ORANGE if is_hot else GREY,
             lw=2.4 if is_hot else 1.0, ms=10)
    for name, (x, y) in nodes.items():
        is_hot = name in ("s0", "s1", "s3")
        ax2.add_patch(Circle((x, y), 0.2, facecolor="#FFF4E0" if is_hot else "white",
                             edgecolor=ORANGE if is_hot else PRIMARY, lw=1.3))
        ax2.text(x, y, name, ha="center", va="center", fontsize=7.8)
    ax2.text(0.05, 1.0, "A：所有路径（整棵树）\nE：存在一条路径（橙色高亮）", fontsize=8.0,
             color="#333333", va="top", linespacing=1.5)
    ax2.text(0.05, 0.35, "X / G / F / U 要与 A 或 E 成对使用", fontsize=7.8,
             color=PRIMARY, va="top")

    # 右：AF / EF / AG / EG 四个小例
    ax3.set_xlim(0, 4.0)
    ax3.set_ylim(0, 4.6)
    ax3.axis("off")
    ax3.text(0.05, 4.52, "四个常用 CTL 公式", fontsize=10.0, fontweight="bold",
             color="#333333", va="top")
    examples = [
        ("$AF\\,\\varphi$", "所有路径最终到 $\\varphi$", (1.0, 3.1), "af"),
        ("$EF\\,\\varphi$", "存在一条路径能到 $\\varphi$", (3.0, 3.1), "ef"),
        ("$AG\\,\\varphi$", "所有状态都满足 $\\varphi$", (1.0, 1.15), "ag"),
        ("$EG\\,\\varphi$", "存在一条路径一直满足 $\\varphi$", (3.0, 1.15), "eg"),
    ]
    for formula, note, (cx, cy), kind in examples:
        ax3.text(cx, cy + 1.02, formula, ha="center", fontsize=8.8, color="#333333", fontweight="bold")
        root = (cx, cy + 0.42)
        left = (cx - 0.42, cy - 0.12)
        right = (cx + 0.42, cy - 0.12)
        _arr(ax3, (root[0] - 0.08, root[1] - 0.1), (left[0] + 0.1, left[1] + 0.1), color=GREY, lw=1.0, ms=8)
        _arr(ax3, (root[0] + 0.08, root[1] - 0.1), (right[0] - 0.1, right[1] + 0.1), color=GREY, lw=1.0, ms=8)
        if kind == "ag":
            colors = [GREEN, GREEN, GREEN]
        elif kind == "af":
            colors = [PRIMARY, GREEN, GREEN]
        elif kind == "ef":
            colors = [PRIMARY, GREEN, GREY]
        else:  # eg
            colors = [GREEN, GREEN, SECONDARY]
        for (x, y), c in zip((root, left, right), colors):
            ax3.add_patch(Circle((x, y), 0.14, facecolor=c if c != GREY else "white",
                                 edgecolor=c, lw=1.4))
        if kind == "eg":
            ax3.plot([root[0], left[0]], [root[1], left[1]], color=GREEN, lw=1.8, zorder=0)
        ax3.text(cx, cy - 0.58, note, ha="center", fontsize=7.2, color="#555555")
    ax3.text(0.05, 0.15, "绿色 = 满足 $\\varphi$；红色 = 不满足；灰白 = 不在所考察路径上",
             fontsize=7.0, color="#555555", va="bottom")
    return save(fig, "4.25", "ltl-vs-ctl-tree", output_dir)


def _sva_window(output_dir: Path | None) -> Path:
    """1.3 属性规约：SVA 并发断言的允许窗口与违例点，以及 [*n] / [=n] 的区别。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.8, height=2.9)

    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 16, "period": 2},
        {"name": "req", "kind": "levels",
         "levels": [(0, 1, 0), (1, 2, 1), (2, 8, 0), (8, 9, 1), (9, 16, 0)]},
        {"name": "ack", "kind": "levels",
         "levels": [(0, 4, 0), (4, 5, 1), (5, 16, 0)], "xlabel": "时钟周期（拍）"},
    ]
    timing(ax1, rows, t_max=16)
    ax1.set_ylim(-3.15, 1.25)
    ax1.axvspan(2, 5, color=GREEN, alpha=0.13, lw=0)
    ax1.axvspan(9, 12, color=SECONDARY, alpha=0.13, lw=0)
    ax1.text(3.5, 0.92, "第 1 拍 req 上升 $\\to$ 第 2~4 拍内须有 ack（第 4 拍出现，通过）",
             ha="center", fontsize=8.0, color=GREEN)
    ax1.text(10.5, 0.92, "第 8 拍 req 上升 $\\to$ 第 9~11 拍都没有 ack",
             ha="center", fontsize=8.0, color=SECONDARY)
    ax1.plot([12], [-2], marker="x", color=SECONDARY, ms=10, mew=2.2)
    ax1.text(12.3, -2.65, "第 11 拍窗口结束：违例", fontsize=7.8, color=SECONDARY)
    ax1.plot([4.5], [-2 + 0.36], "o", color=GREEN, ms=5)
    ax1.annotate("第 4 拍 ack", xy=(4.5, -2 + 0.36), xytext=(4.5, -1.15), ha="center", fontsize=7.8,
                 color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.set_xticks(range(0, 17, 2))
    ax1.set_title("SVA 并发断言：$rose(req)$ |-> ##[1:3] ack", fontsize=10.2, loc="left")

    rows2 = [
        {"name": "wr_en[*4]", "kind": "levels",
         "levels": [(0, 1, 0), (1, 5, 1), (5, 10, 0)]},
        {"name": "wr_en[=4]", "kind": "levels",
         "levels": [(0, 1, 0), (1, 3, 1), (3, 4, 0), (4, 6, 1), (6, 10, 0)],
         "xlabel": "时钟周期（拍）"},
    ]
    timing(ax2, rows2, t_max=10)
    ax2.set_ylim(-3.0, 0.9)
    ax2.fill_between([1, 5], -0.45, 0.45, color=GREEN, alpha=0.10, lw=0)
    ax2.fill_between([1, 6], -1.45, -0.55, color=ORANGE, alpha=0.10, lw=0)
    ax2.axvline(5, color=GREEN, ls="--", lw=1.0)
    ax2.axvline(6, color=ORANGE, ls="--", lw=1.0)
    ax2.text(6.35, 0.0, "连续 4 拍 $\\to$ 第 5 拍匹配", fontsize=8.0, color=GREEN, va="center")
    ax2.text(6.35, -1.0, "累计 4 拍 $\\to$ 第 6 拍匹配", fontsize=8.0, color=ORANGE, va="center")
    ax2.text(0.1, -2.35, "两者都要求 wr_en 累计出现 4 拍；[*4] 必须连续，[=4] 中间允许断开",
             fontsize=8.2, color="#555555", va="center")
    ax2.set_xticks(range(0, 11, 2))
    ax2.set_title("连续重复 [*4] vs 非连续重复 [=4]", fontsize=10.2, loc="left")
    return save(fig, "4.25", "sva-concurrent-window", output_dir)


def _cex_shapes(output_dir: Path | None) -> Path:
    """1.5 反例生成：有限反例与循环反例两种形状，配 Clk/req/ack/state 反例波形。"""
    from matplotlib.patches import Circle, FancyArrowPatch

    fig, (ax1, ax2) = panel_grid(
        2, width=5.0, height=4.7,
        gridspec_kw={"width_ratios": [1.0, 1.18], "wspace": 0.12},
    )

    # 左：两种形状
    ax1.set_xlim(0, 4.6)
    ax1.set_ylim(0, 5.0)
    ax1.axis("off")
    ax1.text(0.05, 4.92, "两种反例形状：线段与套索", fontsize=10.4, fontweight="bold",
             color="#333333", va="top")

    ax1.text(0.05, 4.5, "有限反例（安全性）：到达坏状态就停", fontsize=8.8, color=SECONDARY, va="top")
    pts = [(0.45, 3.85), (1.25, 3.85), (2.05, 3.85)]
    for i, (x, y) in enumerate(pts):
        ax1.add_patch(Circle((x, y), 0.24, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax1.text(x, y, "s%d" % i, ha="center", va="center", fontsize=7.8)
    ax1.add_patch(Circle((3.15, 3.85), 0.3, facecolor="#FBE3E0", edgecolor=SECONDARY, lw=1.4))
    ax1.text(3.15, 3.85, "Bad\n坏状态", ha="center", va="center", fontsize=7.4, color=SECONDARY)
    for i in range(len(pts) - 1):
        _arr(ax1, (pts[i][0] + 0.25, 3.85), (pts[i + 1][0] - 0.25, 3.85), color=PRIMARY, lw=1.3, ms=9)
    _arr(ax1, (pts[-1][0] + 0.25, 3.85), (3.15 - 0.32, 3.85), color=SECONDARY, lw=1.5, ms=9)
    ax1.text(0.05, 3.35, "长度 = 初态到坏状态的最短步数；到达坏状态即结束", fontsize=7.6, color="#555555")

    ax1.text(0.05, 2.95, "循环反例（活性）：lasso 套索", fontsize=8.8, color=SECONDARY, va="top")
    ax1.add_patch(Circle((0.55, 2.05), 0.26, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(0.55, 2.05, "s0", ha="center", va="center", fontsize=7.8)
    ax1.add_patch(Circle((1.95, 2.05), 0.32, facecolor="#FBE3E0", edgecolor=SECONDARY, lw=1.5))
    ax1.text(1.95, 2.05, "WAIT", ha="center", va="center", fontsize=7.8, color=SECONDARY)
    _arr(ax1, (0.83, 2.05), (1.6, 2.05), color=SECONDARY, lw=1.5, ms=9)
    ax1.text(1.2, 1.6, "前缀", ha="center", fontsize=7.4, color="#555555")
    ax1.add_patch(
        FancyArrowPatch((1.70, 2.35), (2.20, 2.35), arrowstyle="-|>", mutation_scale=10,
                        color=SECONDARY, linewidth=1.8, connectionstyle="arc3,rad=-1.4")
    )
    ax1.text(2.95, 2.55, "自环：可无限重复", fontsize=7.8, color=SECONDARY)
    ax1.text(2.95, 2.15, "循环里 req=1、ack=0", fontsize=7.6, color="#555555")
    ax1.text(0.05, 0.45, "活性反例必须能闭合；不能闭合的只是有限前缀", fontsize=7.6, color="#555555")

    # 右：反例波形
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 5, "period": 1},
        {"name": "req", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1)]},
        {"name": "ack", "kind": "levels", "levels": [(0, 5, 0)], "xlabel": "时钟周期（拍）"},
    ]
    timing(ax2, rows, t_max=5, lane_h=0.9, level=0.32)
    ax2.set_ylim(-4.05, 1.15)
    ax2.set_xticks(range(0, 6))
    ax2.text(0.05, 0.98, "违例：req 一直为 1，ack 一直为 0", fontsize=8.6, color=SECONDARY, va="center")
    _state_row(ax2, -3.15, [
        (0, 1, "IDLE", "#EAF2F8", PRIMARY),
        (1, 2, "WAIT", "#FBE3E0", SECONDARY),
        (2, 3, "WAIT", "#FBE3E0", SECONDARY),
        (3, 4, "WAIT", "#FBE3E0", SECONDARY),
        (4, 5, "WAIT", "#FBE3E0", SECONDARY),
    ])
    ax2.annotate("", xy=(5.0, -3.55), xytext=(1.0, -3.55),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax2.text(3.0, -3.92, "WAIT 自循环，可无限重复", ha="center", fontsize=7.8, color=SECONDARY)
    ax2.set_title("工具里的反例波形：Clk / req / ack / state", fontsize=10.0, loc="left")
    return save(fig, "4.25", "counterexample-shapes", output_dir)


def _bdd_reach(output_dir: Path | None) -> Path:
    """1.4 模型检查算法：BDD 前向可达迭代到不动点，并与 Bad 集合不相交。"""
    from matplotlib.patches import Ellipse

    fig, (ax1, ax2) = panel_grid(
        2, width=5.0, height=4.0,
        gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.2},
    )

    ax1.set_xlim(0, 6.3)
    ax1.set_ylim(0, 4.3)
    ax1.axis("off")
    ax1.text(0.05, 4.2, "前向可达性：一轮轮把新状态加进来", fontsize=10.2, fontweight="bold",
             color="#333333", va="top")

    def _ellipse(cx, cy, w, h, fc, ec, ls="-", lw=1.3, alpha=1.0):
        ax1.add_patch(Ellipse((cx, cy), w, h, facecolor=fc, edgecolor=ec, lw=lw,
                              linestyle=ls, alpha=alpha))

    _ellipse(1.0, 1.95, 0.65, 0.5, "#EAF2F8", PRIMARY)
    _ellipse(1.45, 1.97, 1.5, 1.05, "#EAF2F8", PRIMARY, alpha=0.55)
    _ellipse(2.35, 2.0, 3.5, 1.7, "#D6E9F5", PRIMARY)
    _ellipse(5.2, 2.0, 1.05, 0.85, "#FBE3E0", SECONDARY)

    ax1.text(1.0, 1.95, "S0", ha="center", va="center", fontsize=8.2, color=PRIMARY)
    ax1.text(1.5, 1.55, "S1", ha="center", va="center", fontsize=8.2, color=PRIMARY)
    ax1.text(2.8, 1.55, "S2 = Reach(S0)", ha="center", va="center", fontsize=8.0, color=PRIMARY)
    ax1.text(5.2, 2.0, "Bad\n坏状态", ha="center", va="center", fontsize=7.6, color=SECONDARY)
    ax1.text(4.45, 2.85, "两集合\n不相交", ha="center", va="center", fontsize=7.4, color=ACCENT, linespacing=1.35)
    ax1.annotate("", xy=(4.45, 2.1), xytext=(4.45, 2.58),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.0))

    ax1.text(0.05, 0.95, "$S_1 = S_0 \\cup \\mathrm{Post}(S_0)$；$S_2 = S_1 \\cup \\mathrm{Post}(S_1)$；$S_3 = S_2$ $\\to$ 不动点",
             fontsize=8.0, color="#333333", va="center")
    ax1.text(0.05, 0.42, "$\\mathrm{Reach}(S_0) \\cap \\mathrm{Bad} = \\emptyset$ $\\to$ 安全",
             fontsize=8.6, color=ACCENT, va="center")

    # 右：集合规模收敛曲线
    it = [0, 1, 2, 3, 4, 5]
    size = [1, 4, 7, 9, 9, 9]
    ax2.plot(it, size, "o-", color=PRIMARY, lw=1.8, ms=5)
    ax2.axhline(9, color=GREY, ls="--", lw=1.0)
    ax2.text(4.15, 9.35, "不动点：集合不再增长", ha="center", fontsize=8.0, color="#555555")
    point(ax2, 3, 9, "S3 = S2，停止", dx=12, dy=-36, color=SECONDARY, fontsize=8.0)
    ax2.set_xlim(-0.2, 5.2)
    ax2.set_ylim(0, 10.6)
    ax2.set_xticks(it)
    ax2.set_xlabel("迭代轮次 i")
    ax2.set_ylabel("集合内状态数 $|S_i|$")
    ax2.set_title("集合规模在第 3 轮收敛到 9", fontsize=10.0)
    ax2.grid(True, ls="--")
    return save(fig, "4.25", "bdd-reach-fixpoint", output_dir)


def _mc_algo_map(output_dir: Path | None) -> Path:
    """1.4 模型检查算法：五种算法在“结论强度 x 可处理规模”上的定位。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.8)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10.5)
    ax.axhspan(0, 5, color="#FFF4E0", alpha=0.45, lw=0)
    ax.axhspan(5, 10.5, color="#E8F5EE", alpha=0.45, lw=0)
    ax.axhline(5, color=GREY, ls="--", lw=1.0)
    ax.text(0.25, 9.95, "完整证明区", fontsize=8.6, color=ACCENT, va="top")
    ax.text(0.25, 0.55, "找 bug 区", fontsize=8.6, color=SECONDARY, va="bottom")
    ax.text(5.6, 0.28, "BMC 找到反例就是真反例；跑完无解只说明 k 步内安全，不等于性质成立。",
            ha="center", fontsize=8.2, color=SECONDARY, va="bottom")

    pts = [
        (1.9, 8.3, PRIMARY, "显式状态遍历\n简单直观，怕状态爆炸", (0.05, 0.62)),
        (4.7, 7.9, PRIMARY, "BDD 符号模型检查\n中等规模，变量序敏感", (-0.1, 0.62)),
        (6.6, 6.6, ACCENT, "k-归纳\n需要合适的不变式", (0.0, 0.62)),
        (8.7, 8.5, ACCENT, "IC3/PDR\n大规模安全性证明，实现复杂", (-0.15, -0.95)),
        (4.1, 2.4, SECONDARY, "BMC / SAT\n短反例快；无解不等于安全", (0.1, 0.65)),
    ]
    for x, y, c, label, (dx, dy) in pts:
        ax.plot([x], [y], "o", color=c, ms=10, mec="white", mew=1.2, zorder=3)
        ax.annotate(label, xy=(x, y), xytext=(x + dx, y + dy), fontsize=8.4, color=c,
                    ha="center", va="center", linespacing=1.4,
                    bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=c, alpha=0.9, lw=0.9),
                    arrowprops=dict(arrowstyle="-", color=c, lw=0.9))
    ax.set_xticks([1.7, 5.0, 8.3], ["小", "中", "大"])
    ax.set_yticks([2.5, 7.5], ["只能找 bug", "可完整证明"])
    ax.set_xlabel("可处理的状态空间规模（小 $\\to$ 大）")
    ax.set_ylabel("结论强度")
    ax.set_title("五种模型检查算法的定位：能证明还是只能找反例，能撑多大", fontsize=10.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    return save(fig, "4.25", "mc-algo-positioning", output_dir)


def _liveness_lasso(output_dir: Path | None) -> Path:
    """走一遍：两请求仲裁器活性反例，IDLE 进入 WAIT 后沿自环无限等待。"""
    from matplotlib.patches import Circle, FancyArrowPatch

    fig, (ax1, ax2) = panel_grid(
        2, width=5.0, height=4.7,
        gridspec_kw={"width_ratios": [1.0, 1.15], "wspace": 0.12},
    )

    # 左：状态图
    ax1.set_xlim(0, 4.8)
    ax1.set_ylim(0, 5.0)
    ax1.axis("off")
    ax1.text(0.05, 4.92, "状态图：反例从 IDLE 进入 WAIT 后打转", fontsize=10.0,
             fontweight="bold", color="#333333", va="top")
    idle, wait, grant = (0.8, 2.1), (2.45, 2.85), (4.0, 2.1)
    for (x, y), name, fc, ec in (
        (idle, "IDLE", "#EAF2F8", PRIMARY),
        (wait, "WAIT", "#FBE3E0", SECONDARY),
        (grant, "GRANT", "#E8F5EE", ACCENT),
    ):
        ax1.add_patch(Circle((x, y), 0.34, facecolor=fc, edgecolor=ec, lw=1.5))
        ax1.text(x, y, name, ha="center", va="center", fontsize=7.6, color=ec)
    _arr(ax1, (1.1, 2.35), (2.12, 2.65), color=SECONDARY, lw=2.0, ms=11, rad=-0.12)
    ax1.text(1.3, 2.85, "req0=1", fontsize=7.6, color=SECONDARY)
    ax1.add_patch(
        FancyArrowPatch((2.17, 3.17), (2.73, 3.17), arrowstyle="-|>", mutation_scale=11,
                        color=SECONDARY, linewidth=2.0, connectionstyle="arc3,rad=-1.4")
    )
    ax1.text(2.45, 4.55, "WAIT $\\to$ WAIT 自环", ha="center", fontsize=8.0, color=SECONDARY)
    ax1.text(2.45, 4.15, "req0=1 一直有效，grant0=0", ha="center", fontsize=7.4, color="#555555")
    _arr(ax1, (2.78, 2.65), (3.72, 2.35), color=GREY, lw=1.1, ms=9, ls="--")
    ax1.text(3.15, 2.85, "仲裁选中", fontsize=7.4, color=GREY)
    ax1.add_patch(
        FancyArrowPatch((3.78, 1.9), (1.15, 1.9), arrowstyle="-|>", mutation_scale=9,
                        color=GREY, linewidth=1.0, linestyle="dashed", connectionstyle="arc3,rad=-0.25")
    )
    ax1.text(2.4, 1.3, "授权完成", ha="center", fontsize=7.4, color=GREY)
    ax1.text(0.05, 0.72, "反例路径：IDLE $\\to$ WAIT $\\to$ WAIT $\\to$ WAIT",
             fontsize=7.8, color=SECONDARY, va="center")
    ax1.text(0.05, 0.32, "$\\to$ 回到 WAIT（无限循环）",
             fontsize=7.8, color=SECONDARY, va="center")

    # 右：波形
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 5, "period": 1},
        {"name": "req0", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1)]},
        {"name": "grant0", "kind": "levels", "levels": [(0, 5, 0)], "xlabel": "时钟周期（拍）"},
    ]
    timing(ax2, rows, t_max=5, lane_h=0.9, level=0.32)
    ax2.set_ylim(-4.35, 1.15)
    ax2.set_xticks(range(0, 6))
    ax2.text(0.05, 0.98, "BMC：k=0..3 无解，k=4 找到 SAT 路径", fontsize=8.6,
             color=SECONDARY, va="center")
    _state_row(ax2, -3.15, [
        (0, 1, "IDLE", "#EAF2F8", PRIMARY),
        (1, 2, "WAIT", "#FBE3E0", SECONDARY),
        (2, 3, "WAIT", "#FBE3E0", SECONDARY),
        (3, 4, "WAIT", "#FBE3E0", SECONDARY),
        (4, 5, "WAIT", "#FBE3E0", SECONDARY),
    ])
    ax2.annotate("", xy=(5.0, -3.55), xytext=(1.0, -3.55),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax2.text(3.0, -3.92, "WAIT 自环闭合，反例可无限延伸", ha="center", fontsize=7.8, color=SECONDARY)
    ax2.text(0.05, -4.22, "循环里 req0=1、grant0=0 $\\to$ $G(req0 \\to F\\,grant0)$ 失败",
             fontsize=7.8, color="#555555", va="center")
    ax2.set_title("波形：req0 一直为 1，grant0 一直为 0", fontsize=10.0, loc="left")
    return save(fig, "4.25", "liveness-lasso-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _space_and_bmc(output_dir),
        _timing_ops(output_dir),
        _ltl_ctl_tree(output_dir),
        _sva_window(output_dir),
        _cex_shapes(output_dir),
        _bdd_reach(output_dir),
        _mc_algo_map(output_dir),
        _liveness_lasso(output_dir),
    ]
