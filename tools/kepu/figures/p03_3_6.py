"""3.6 时序逻辑电路：模 4 状态转移与同步计数器时序。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.6"]


def _state_diagram(ax):
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.set_title("模 4 计数器：每个时钟沿走一步", fontsize=11.5, pad=8)

    states = {
        "00": (1.6, 1.5),
        "01": (5.2, 1.5),
        "10": (5.2, 4.8),
        "11": (1.6, 4.8),
    }
    for label, (x, y) in states.items():
        ax.add_patch(plt.Circle((x, y), 0.62, facecolor="white", edgecolor=PRIMARY, linewidth=1.8))
        ax.text(x, y, label, ha="center", va="center", fontsize=12, color=PRIMARY)

    arrows = [
        ("00", "01", 0.15, (3.4, 1.05)),
        ("01", "10", 0.15, (5.75, 3.15)),
        ("10", "11", 0.15, (3.4, 5.25)),
        ("11", "00", 0.15, (1.05, 3.15)),
    ]
    for start, end, rad, label_xy in arrows:
        x0, y0 = states[start]
        x1, y1 = states[end]
        ax.annotate(
            "",
            xy=(x1, y1),
            xytext=(x0, y0),
            arrowprops=dict(
                arrowstyle="->",
                color=SECONDARY,
                linewidth=1.6,
                shrinkA=16,
                shrinkB=16,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )
        ax.text(*label_xy, "↑", fontsize=10, color=SECONDARY, ha="center", va="center")

    ax.text(3.4, 0.25, "计满 11 后回到 00，共 4 个状态", ha="center", fontsize=9.5,
            color=OKABE_ITO["grey"])


def _counter_timing(ax):
    plt = setup_matplotlib()
    t = np.linspace(0, 5.5, 2000)
    edges = [0.5 + k for k in range(6)]
    state = np.zeros_like(t)
    for idx, edge in enumerate(edges):
        state[t >= edge] = idx % 4

    clk = np.where((np.mod(t, 1.0) >= 0.5), 1.0, 0.0)
    q0 = np.mod(state, 2)
    q1 = np.mod(np.floor(state / 2), 2)

    ax.plot(t, clk + 3.4, color=PRIMARY, drawstyle="steps-post", linewidth=1.7)
    ax.plot(t, q0 + 2.0, color=SECONDARY, drawstyle="steps-post", linewidth=1.8)
    ax.plot(t, q1 + 0.6, color=ACCENT, drawstyle="steps-post", linewidth=1.8)
    for edge in edges:
        ax.axvline(edge, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)

    for idx in range(5):
        ax.text(0.5 + idx + 0.5, 0.12, str(idx % 4), ha="center", fontsize=10,
                color=OKABE_ITO["grey"])

    ax.text(-0.1, 3.55, "CLK", ha="right", va="center", fontsize=10, color=PRIMARY)
    ax.text(-0.1, 2.15, "$Q_0$", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax.text(-0.1, 0.75, "$Q_1$", ha="right", va="center", fontsize=10, color=ACCENT)
    ax.set_xlim(-0.2, 5.5)
    ax.set_ylim(0, 4.65)
    ax.set_xlabel("时间 / 时钟周期")
    ax.set_yticks([])
    ax.set_title("同步计数时序：$Q_0$ 二分频，$Q_1$ 四分频", fontsize=11.5, pad=8)
    ax.grid(True, axis="x", linestyle="--")


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 4.4), gridspec_kw={"width_ratios": [0.92, 1.25]}
    )
    _state_diagram(ax1)
    _counter_timing(ax2)
    fig.tight_layout()
    return [save_svg(fig, "3.6", "counter-state-timing", output_dir)]
