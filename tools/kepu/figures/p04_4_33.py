"""4.33 混合信号IC：信号链、衬底噪声路径与隔离手段。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.33"]


def plt_rect(x, y, w, h, **kwargs):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kwargs)


def _signal_chain(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.4)
    ax.axis("off")

    blocks = [
        (0.15, "传感器/\n天线", OKABE_ITO["orange"]),
        (2.05, "模拟前端\nAFE", PRIMARY),
        (3.95, "ADC", PRIMARY),
        (5.85, "数字处理\nDSP", OKABE_ITO["sky_blue"]),
        (7.75, "DAC", PRIMARY),
        (9.35, "执行器/\n发射", OKABE_ITO["orange"]),
    ]
    for x, text, color in blocks:
        ax.add_patch(
            plt_rect(
                x,
                1.25,
                0.85 if x < 9 else 0.6,
                0.75,
                facecolor=color,
                edgecolor="#333333",
                linewidth=1.2,
                alpha=0.75,
            )
        )
        ax.text(x + (0.425 if x < 9 else 0.3), 1.625, text, ha="center", va="center", fontsize=9)

    for x in (1.0, 2.9, 4.8, 6.7, 8.6):
        ax.annotate(
            "",
            xy=(x + 0.25, 1.625),
            xytext=(x, 1.625),
            arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.3},
        )

    ax.text(4.2, 0.65, "时钟", fontsize=9, color=SECONDARY)
    ax.annotate(
        "",
        xy=(4.3, 1.2),
        xytext=(4.2, 0.85),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.2, "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(6.2, 1.2),
        xytext=(4.6, 0.85),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.2, "ls": "--"},
    )
    ax.text(7.2, 0.45, "电源管理 PMU", fontsize=9, color=ACCENT)
    ax.annotate(
        "",
        xy=(2.5, 1.2),
        xytext=(7.0, 0.65),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.set_title("混合信号信号链：模拟→数字→模拟，时钟与电源贯穿", fontsize=10)


def _substrate(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    ax.add_patch(
        plt_rect(0.2, 0.2, 9.6, 3.4, facecolor="#F2F2F2", edgecolor="#666666", linewidth=1.2)
    )
    ax.text(0.35, 3.25, "P 型衬底", fontsize=9, color="#555555")

    ax.add_patch(
        plt_rect(0.8, 1.5, 2.6, 1.5, facecolor=OKABE_ITO["orange"], edgecolor="#333333",
                 alpha=0.55, linewidth=1.1)
    )
    ax.text(2.1, 2.25, "数字开关区\n$I_{switch}$", ha="center", va="center", fontsize=9)
    ax.add_patch(
        plt_rect(6.6, 1.5, 2.6, 1.5, facecolor=PRIMARY, edgecolor="#333333",
                 alpha=0.45, linewidth=1.1)
    )
    ax.text(7.9, 2.25, "敏感模拟区\n$V_{sub}$", ha="center", va="center", fontsize=9)

    for x in (4.35, 5.65):
        ax.plot([x, x], [1.5, 3.0], color=ACCENT, linewidth=5, solid_capstyle="butt")
    ax.text(5.0, 1.15, "保护环 / 深 N 阱", ha="center", fontsize=9, color=ACCENT)

    ax.annotate(
        "",
        xy=(6.5, 3.05),
        xytext=(3.5, 3.05),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.5,
                    "connectionstyle": "arc3,rad=-0.25"},
    )
    ax.text(5.0, 3.45, "$V_{sub}=I_{switch}\\,Z_{sub}(f)$", ha="center", fontsize=10,
            color=SECONDARY)
    ax.set_title("衬底噪声沿共享地基传播", fontsize=10)


def _isolation(ax):
    labels = ["单保护环", "双保护环", "三环+DNW", "深 N 阱", "SOI"]
    values = [15, 25, 35, 30, 50]
    colors = [OKABE_ITO["orange"], OKABE_ITO["yellow"], ACCENT, PRIMARY,
              OKABE_ITO["reddish_purple"]]

    y = np.arange(len(labels))
    ax.barh(y, values, color=colors, alpha=0.8, edgecolor="#333333", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    for yi, v in zip(y, values):
        ax.text(v + 1, yi, f"{v} dB", va="center", fontsize=9, color="#333333")
    ax.set_xlim(0, 58)
    ax.set_xlabel("典型隔离度 (dB)")
    ax.grid(True, axis="x", linestyle="--", alpha=0.6)
    ax.set_title("隔离手段的典型衰减（数量级）", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig = plt.figure(figsize=(11.6, 6.6))
    gs = fig.add_gridspec(
        2, 2, height_ratios=[0.95, 1.35], width_ratios=[1.25, 1.0],
        hspace=0.32, wspace=0.24,
    )
    _signal_chain(fig.add_subplot(gs[0, :]))
    _substrate(fig.add_subplot(gs[1, 0]))
    _isolation(fig.add_subplot(gs[1, 1]))

    return [save_svg(fig, "4.33", "mixed-signal-chain-isolation", output_dir)]
