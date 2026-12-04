"""3.5 触发器：SR 锁存器、边沿 D 触发器与建立/保持窗口。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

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
    return [save_svg(fig, "3.5", "sr-latch-edge-setup", output_dir)]
