"""3.4 组合逻辑电路：译码器、多路选择器与竞争冒险波形。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.4"]


def _decoder_mux_hazard(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(12.0, 4.3))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.35], wspace=0.28)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # 左：2 线-4 线译码器。
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("2 线-4 线译码器", fontsize=11.5, pad=8)
    ax1.add_patch(
        plt.Rectangle((3.2, 2.3), 3.8, 5.8, facecolor="white", edgecolor=PRIMARY, linewidth=1.8)
    )
    ax1.text(5.1, 5.2, "译码器\n2→4", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax1.text(5.1, 3.0, "高有效", ha="center", fontsize=8.5, color=OKABE_ITO["grey"])

    for y, name in [(7.0, "A"), (6.0, "B")]:
        ax1.annotate(
            "",
            xy=(3.2, y),
            xytext=(1.4, y),
            arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.4),
        )
        ax1.text(1.15, y, name, va="center", fontsize=11)

    outputs = [
        (7.2, "$Y_0=\\overline{A}\\,\\overline{B}$"),
        (6.2, "$Y_1=\\overline{A}B$"),
        (5.2, "$Y_2=A\\overline{B}$"),
        (4.2, "$Y_3=AB$"),
    ]
    for y, expression in outputs:
        ax1.annotate(
            "",
            xy=(8.4, y),
            xytext=(7.0, y),
            arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.4),
        )
        ax1.text(8.5, y, expression, va="center", fontsize=9.5, color=SECONDARY)
    ax1.text(
        5.0,
        1.2,
        "任一时刻只有一根输出为 1",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    # 中：4 选 1 多路选择器。
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("4 选 1 多路选择器", fontsize=11.5, pad=8)
    ax2.add_patch(
        plt.Polygon(
            [(2.0, 2.2), (6.4, 2.2), (7.6, 8.6), (0.9, 8.6)],
            closed=True,
            facecolor="white",
            edgecolor=PRIMARY,
            linewidth=1.8,
        )
    )
    ax2.text(4.2, 5.4, "MUX\n4→1", ha="center", va="center", fontsize=11, color=PRIMARY)

    for y, name in [(7.8, "I0"), (6.8, "I1"), (5.8, "I2"), (4.8, "I3")]:
        ax2.annotate(
            "",
            xy=(1.5, y),
            xytext=(0.2, y),
            arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], linewidth=1.2),
        )
        ax2.text(0.0, y, name, va="center", fontsize=10)
    for x, name in [(4.3, "S1"), (5.6, "S0")]:
        ax2.annotate(
            "",
            xy=(x, 2.2),
            xytext=(x, 0.9),
            arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=1.4),
        )
        ax2.text(x, 0.55, name, ha="center", fontsize=10, color=ACCENT)
    ax2.annotate(
        "",
        xy=(9.4, 5.8),
        xytext=(7.6, 5.8),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.4),
    )
    ax2.text(9.5, 5.8, "Y", va="center", fontsize=11, color=SECONDARY)
    ax2.text(
        4.2,
        0.15,
        "选择端 S1S0 决定接通哪一路",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    # 右：静态 1 冒险波形。
    t = np.linspace(0, 6, 1200)
    a = np.where((t >= 1.0) & (t < 4.0), 1.0, 0.0)
    a_bar = np.where((t >= 1.25) & (t < 4.25), 0.0, 1.0)
    y = np.maximum(a, a_bar)
    ax3.plot(t, a + 3.0, color=PRIMARY, drawstyle="steps-post", linewidth=1.8)
    ax3.plot(t, a_bar + 1.7, color=SECONDARY, drawstyle="steps-post", linewidth=1.8)
    ax3.plot(t, y + 0.2, color=ACCENT, drawstyle="steps-post", linewidth=2.0)
    ax3.text(-0.08, 3.15, "A", ha="right", va="center", fontsize=11, color=PRIMARY)
    ax3.text(-0.08, 1.85, "$\\overline{A}$", ha="right", va="center", fontsize=11, color=SECONDARY)
    ax3.text(-0.08, 0.35, "$Y=A+\\overline{A}$", ha="right", va="center", fontsize=10, color=ACCENT)

    ax3.axvspan(1.0, 1.25, color=OKABE_ITO["orange"], alpha=0.2)
    ax3.annotate(
        "毛刺",
        xy=(1.12, 0.25),
        xytext=(1.9, 0.55),
        fontsize=10,
        color=OKABE_ITO["orange"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["orange"], linewidth=1.2),
    )
    ax3.text(2.7, 2.35, "两条路径延迟不同\n本应恒为 1 却短暂变 0", fontsize=9.5, color=OKABE_ITO["grey"])
    ax3.set_xlim(0, 6)
    ax3.set_ylim(-0.2, 4.2)
    ax3.set_xlabel("时间")
    ax3.set_yticks([])
    ax3.set_title("静态 1 冒险：竞争产生毛刺", fontsize=11.5, pad=8)
    ax3.grid(True, axis="x", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "3.4", "decoder-mux-hazard", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_decoder_mux_hazard(output_dir)]
