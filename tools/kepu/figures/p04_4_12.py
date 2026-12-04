"""4.12 时序分析：建立/保持窗口与时钟路径。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.12"]


def _waveform(ax):
    t = np.linspace(0, 1.45, 3000)
    t_launch = 0.08
    t_capture = 1.12
    t_data = 0.17
    t_arrive = 0.77
    t_setup = 0.05
    t_hold = 0.04

    launch = 3.2 + 0.3 * ((t >= t_launch) & (t < t_launch + 0.5))
    capture = 2.2 + 0.3 * ((t >= t_capture) & (t < t_capture + 0.5))
    data = 0.9 + 0.3 * (t >= t_data)

    ax.step(t, launch, where="post", color=PRIMARY, linewidth=1.4)
    ax.step(t, capture, where="post", color=PRIMARY, linewidth=1.4)
    ax.step(t, data, where="post", color=ACCENT, linewidth=1.8)

    ax.axvline(t_capture, color=SECONDARY, linestyle="--", linewidth=1.0)
    ax.axvspan(t_capture - t_setup, t_capture, color=OKABE_ITO["orange"], alpha=0.25)
    ax.axvspan(t_capture, t_capture + t_hold, color=OKABE_ITO["reddish_purple"], alpha=0.25)

    ax.text(-0.04, 3.35, "发射时钟", ha="right", va="center", fontsize=9)
    ax.text(-0.04, 2.35, "捕获时钟", ha="right", va="center", fontsize=9)
    ax.text(-0.04, 1.05, "数据 D", ha="right", va="center", fontsize=9)

    def arrow(x0, x1, y, text, color="#444444"):
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="<->", color=color, lw=1.0))
        ax.text((x0 + x1) / 2, y + 0.09, text, ha="center", fontsize=8, color=color)

    arrow(t_launch, t_data, 1.55, "$T_{cq}$")
    arrow(t_data, t_arrive, 1.55, "$T_{logic}$")
    arrow(t_arrive, t_capture - t_setup, 0.55, "建立裕量 0.30 ns", ACCENT)

    ax.text((t_capture - t_setup + t_capture) / 2, 2.75, "建立窗", ha="center", fontsize=8)
    ax.text((t_capture + t_capture + t_hold) / 2, 1.45, "保持窗", ha="center", fontsize=8)
    ax.set_xlim(0, 1.45)
    ax.set_ylim(0.2, 3.9)
    ax.set_xlabel("时间 (ns)")
    ax.set_yticks([])
    ax.set_title("建立/保持检查：数据到达时间与捕获沿的时间关系", fontsize=11)
    ax.grid(True, axis="x", linestyle="--", alpha=0.5)


def _clock_path(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    def box(x, y, w, h, text, color="#EAF2F8", edge=PRIMARY):
        from matplotlib.patches import FancyBboxPatch

        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                    facecolor=color, edgecolor=edge, linewidth=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)

    def arrow(x0, y0, x1, y1, color="#444444", text=None, tx=None, ty=None):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1))
        if text:
            ax.text(tx if tx is not None else (x0 + x1) / 2,
                    ty if ty is not None else (y0 + y1) / 2 + 0.12,
                    text, ha="center", fontsize=8, color=color)

    box(0.3, 1.75, 1.5, 0.8, "时钟源")
    box(2.7, 3.0, 1.7, 0.8, "发射触发器")
    box(6.0, 3.0, 1.8, 0.8, "捕获触发器")
    box(4.7, 3.0, 1.0, 0.8, "组合逻辑", "#FFF4E0", SECONDARY)
    box(2.65, 1.35, 0.7, 0.55, "缓冲器", "#EEEEEE", "#777777")
    box(6.8, 1.35, 0.7, 0.55, "缓冲器", "#EEEEEE", "#777777")

    arrow(1.8, 2.15, 3.55, 3.0, PRIMARY, "$T_{launch}$", 2.55, 2.62)
    arrow(1.8, 2.15, 6.8, 1.62, PRIMARY)
    arrow(7.15, 1.9, 6.9, 3.0, PRIMARY, "$T_{capture}$", 7.45, 2.48)
    arrow(4.4, 3.4, 4.7, 3.4, ACCENT, "$T_{cq}$", 4.55, 3.95)
    arrow(5.7, 3.4, 6.0, 3.4, SECONDARY, "$T_{logic}$", 5.85, 3.95)

    ax.text(5.0, 0.55, "发射与捕获时钟各走一条时钟树：路径延迟差 $T_{capture}-T_{launch}$ 直接进入建立/保持不等式",
            ha="center", fontsize=9, color="#444444")
    ax.set_title("时钟路径：同一时钟源，两条不同的到达路径", fontsize=11)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(9.2, 6.6))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.15, 1.0], hspace=0.38)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    _waveform(ax1)
    _clock_path(ax2)
    fig.tight_layout()

    return [save_svg(fig, "4.12", "setup-hold-clock-path", output_dir)]
