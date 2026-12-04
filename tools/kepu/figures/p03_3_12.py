"""3.12 流水线处理器：五级流水时空图与 load-use 冒险。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.12"]

STAGE_COLORS = {
    "IF": OKABE_ITO["sky_blue"],
    "ID": OKABE_ITO["orange"],
    "EX": OKABE_ITO["vermillion"],
    "MEM": OKABE_ITO["blue"],
    "WB": OKABE_ITO["bluish_green"],
}

ROWS = [
    ("lw  x1, 0(x2)", 5.0, [(1, "IF"), (2, "ID"), (3, "EX"), (4, "MEM"), (5, "WB")]),
    ("add x3, x1, x4", 4.0, [(2, "IF"), (3, "ID"), (4, "停顿"), (5, "EX"), (6, "MEM"), (7, "WB")]),
    ("sub x5, x3, x6", 3.0, [(3, "IF"), (4, "IF 冻结"), (5, "ID"), (6, "EX"), (7, "MEM"), (8, "WB")]),
    ("and x7, x5, x8", 2.0, [(5, "IF"), (6, "ID"), (7, "EX"), (8, "MEM"), (9, "WB")]),
]


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.0, 5.4))

    width, height = 0.9, 0.62
    for label, y, cells in ROWS:
        ax.text(-0.15, y + height / 2, label, ha="right", va="center", fontsize=9.5,
                family="monospace")
        for cycle, stage in cells:
            x = cycle - 1 + 0.05
            if stage in STAGE_COLORS:
                face, text, hatch = STAGE_COLORS[stage], "black", None
                alpha = 0.85
            elif stage == "停顿":
                face, text, hatch, alpha = "#F2F2F2", SECONDARY, "///", 1.0
            else:  # IF 冻结
                face, text, hatch, alpha = "#F2F2F2", OKABE_ITO["grey"], "///", 1.0
            ax.add_patch(
                plt.Rectangle((x, y), width, height, facecolor=face, edgecolor="white",
                              linewidth=1.2, alpha=alpha, hatch=hatch)
            )
            ax.text(x + width / 2, y + height / 2, stage, ha="center", va="center",
                    fontsize=8.5, color=text if stage not in STAGE_COLORS else "white")

    # 气泡行
    ax.text(-0.15, 1.0 + height / 2, "气泡", ha="right", va="center", fontsize=9.5)
    ax.add_patch(
        plt.Rectangle((4 - 1 + 0.05, 1.0), width, height, facecolor="#F2F2F2",
                      edgecolor=SECONDARY, linewidth=1.2, hatch="///")
    )
    ax.text(4 - 0.5, 1.0 + height / 2, "EX 空转", ha="center", va="center",
            fontsize=8, color=SECONDARY)

    # 转发箭头
    def arrow(start, end, text, text_xy):
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops=dict(
                arrowstyle="-|>", color=ACCENT, linewidth=1.6,
                connectionstyle="arc3,rad=0.18",
            ),
        )
        ax.text(
            text_xy[0],
            text_xy[1],
            text,
            ha="center",
            fontsize=7.8,
            color=ACCENT,
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"),
        )

    arrow((3.5, 5.0), (4.5, 4.0 + height), "MEM/WB→EX 转发 42", (4.35, 4.79))
    arrow((4.5, 4.0), (5.5, 3.0 + height), "EX/MEM→EX 转发 50", (5.15, 3.79))

    # 周期刻度
    for c in range(1, 11):
        ax.text(c - 0.5, 5.95, str(c), ha="center", fontsize=9, color=OKABE_ITO["grey"])
        ax.plot([c - 0.5, c - 0.5], [0.7, 5.85], color=OKABE_ITO["grey"],
                linewidth=0.5, linestyle=":")

    ax.text(0.4, 6.3, "周期", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(-0.2, 10.0)
    ax.set_ylim(0.5, 6.55)
    ax.axis("off")
    ax.set_title("五级流水线：load-use 停顿 1 拍，其余 RAW 靠转发", fontsize=12, pad=14)

    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=STAGE_COLORS[s], edgecolor="none")
        for s in ("IF", "ID", "EX", "MEM", "WB")
    ]
    ax.legend(handles, ["IF 取指", "ID 译码", "EX 执行", "MEM 访存", "WB 写回"],
              loc="lower left", ncol=5, frameon=False, fontsize=8.5,
              bbox_to_anchor=(0.0, -0.04))
    ax.text(6.0, 0.62, "稳态吞吐：除气泡外每周期完成一条，IPC ≈ 1",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return [save_svg(fig, "3.12", "five-stage-hazard-timing", output_dir)]
