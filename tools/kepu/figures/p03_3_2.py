"""3.2 逻辑代数基础：三变量卡诺图与化简流程。"""

from pathlib import Path

from matplotlib.patches import FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.2"]


def _kmap_and_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.0, 4.4), gridspec_kw={"width_ratios": [1.15, 1]}
    )

    # 左：Y = Σm(0,1,2,3,5,7) 的三变量卡诺图。
    ax1.set_xlim(-0.9, 4.5)
    ax1.set_ylim(-0.9, 2.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title(r"三变量卡诺图：$Y=\sum m(0,1,2,3,5,7)$", fontsize=12.5, pad=8)

    cols = ["00", "01", "11", "10"]
    rows = ["A=0", "A=1"]
    values = [
        ["1", "1", "1", "1"],
        ["0", "1", "1", "0"],
    ]
    for j, label in enumerate(cols):
        ax1.text(j + 0.5, 2.18, "BC=" + label, ha="center", fontsize=10)
    for i, label in enumerate(rows):
        ax1.text(-0.12, 1.5 - i, label, ha="right", va="center", fontsize=10)

    for i in range(2):
        for j in range(4):
            rect = plt.Rectangle(
                (j, 1 - i), 1, 1, facecolor="white", edgecolor=OKABE_ITO["grey"]
            )
            ax1.add_patch(rect)
            ax1.text(
                j + 0.5,
                1.5 - i,
                values[i][j],
                ha="center",
                va="center",
                fontsize=13,
                color=PRIMARY if values[i][j] == "1" else OKABE_ITO["grey"],
            )

    # A=0 整行：\bar A
    ax1.add_patch(
        plt.Rectangle(
            (-0.04, 0.96), 4.08, 1.08, fill=False, edgecolor=ACCENT, linewidth=2.4
        )
    )
    ax1.text(2.0, 2.56, r"圈整行 → $\overline{A}$", ha="center", fontsize=10.5, color=ACCENT)

    # BC=01 与 BC=11 两列：C=1
    for j in (1, 2):
        ax1.add_patch(
            plt.Rectangle(
                (j + 0.08, -0.12), 0.84, 2.24, fill=False, edgecolor=SECONDARY, linewidth=2.4
            )
        )
    ax1.text(2.0, -0.42, r"圈两列 → $C$", ha="center", fontsize=10.5, color=SECONDARY)
    ax1.text(
        2.0,
        -0.72,
        r"结果：$Y=\overline{A}+C$",
        ha="center",
        fontsize=11,
        color=OKABE_ITO["black"],
    )

    # 右：化简流程框图。
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("卡诺图化简流程", fontsize=12.5, pad=8)

    steps = [
        ("真值表 / 最小项", PRIMARY),
        ("按格雷码填入卡诺图", PRIMARY),
        ("圈 2^k 个相邻的 1", ACCENT),
        ("每个圈写一个乘积项", ACCENT),
        ("相加得到最简与或式", SECONDARY),
    ]
    top, height, gap = 8.6, 1.15, 0.48
    for k, (text, color) in enumerate(steps):
        y = top - k * (height + gap)
        box = FancyBboxPatch(
            (0.8, y - height),
            8.4,
            height,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor="white",
            edgecolor=color,
            linewidth=1.8,
        )
        ax2.add_patch(box)
        ax2.text(5.0, y - height / 2, text, ha="center", va="center", fontsize=10.5, color=color)
        if k < len(steps) - 1:
            ax2.annotate(
                "",
                xy=(5.0, y - height - 0.04),
                xytext=(5.0, y - height - gap + 0.04),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=1.2),
            )
    ax2.text(
        5.0,
        0.5,
        "圈越大、圈越少，乘积项越短",
        ha="center",
        fontsize=9.5,
        color=OKABE_ITO["grey"],
    )

    fig.tight_layout()
    return save_svg(fig, "3.2", "kmap-and-simplify", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_kmap_and_flow(output_dir)]
