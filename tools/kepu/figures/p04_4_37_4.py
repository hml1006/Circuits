"""4.37.4 NOR Flash：并联 NOR 与串联 NAND 的单元连接和读取路径对比。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37.4"]


def _cell(ax, x, y, w, h, facecolor, edgecolor, linewidth=1.2):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.01",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=linewidth,
        )
    )


def _parallel_nor(ax):
    ax.set_xlim(0, 7.0)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    bl_x, sl_x = 2.5, 4.3
    ax.plot([bl_x, bl_x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.plot([sl_x, sl_x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.text(bl_x - 0.28, 6.35, "BL", fontsize=10, color="#333333", ha="center")
    ax.text(sl_x + 0.28, 6.35, "SL", fontsize=10, color="#333333", ha="center")

    ys = [1.35, 2.55, 3.75, 4.95]
    for i, y in enumerate(ys):
        selected = i == 2
        face = "#FFF4E0" if selected else "#EAF2F8"
        edge = SECONDARY if selected else PRIMARY
        _cell(ax, bl_x, y, sl_x - bl_x, 0.52, face, edge,
              linewidth=1.8 if selected else 1.2)
        # 栅极引线：从单元上沿向左引出，接 WL
        ax.plot([bl_x, bl_x], [y + 0.52, y + 0.72], color=edge, linewidth=1.2)
        ax.plot([0.55, bl_x], [y + 0.72, y + 0.72], color=edge, linewidth=1.2)
        ax.text(0.28, y + 0.72, f"WL{i}", fontsize=8.8, color=edge,
                ha="right", va="center")

        if selected:
            ax.plot([bl_x, sl_x], [y + 0.26, y + 0.26], color=SECONDARY,
                    linewidth=3.0, linestyle="--", alpha=0.9)
            ax.annotate(
                "选中 WL：\n电流直接经该格",
                xy=(sl_x, y + 0.26), xytext=(4.6, 2.6),
                fontsize=8.4, color=SECONDARY, ha="left",
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
            )

    ax.text(3.4, 0.36, "并联：每个单元独立接入 BL/SL", ha="center",
            fontsize=9.2, color=PRIMARY)
    ax.text(3.4, 0.02, "选中一条 WL 就能直接读该行", ha="center",
            fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(3.4, 6.72, "NOR：并联随机访问", ha="center",
            fontsize=11, fontweight="bold", color="#333333")


def _series_nand(ax):
    ax.set_xlim(0, 7.0)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    x = 3.3
    ax.plot([x, x], [0.7, 6.2], color="#333333", linewidth=1.6)
    ax.text(x - 0.28, 6.35, "BL", fontsize=10, color="#333333", ha="center")
    ax.text(x - 0.28, 0.72, "SL", fontsize=10, color="#333333", ha="right")

    _cell(ax, x - 0.55, 5.45, 1.1, 0.42, "#F2F2F2", "#777777")
    ax.text(x, 5.66, "SSL", ha="center", va="center", fontsize=8.2)
    _cell(ax, x - 0.55, 0.85, 1.1, 0.42, "#F2F2F2", "#777777")
    ax.text(x, 1.06, "GSL", ha="center", va="center", fontsize=8.2)

    ys = [1.65, 2.65, 3.65, 4.65]
    for i, y in enumerate(ys):
        selected = i == 2
        face = "#FFF4E0" if selected else "#EAF2F8"
        edge = SECONDARY if selected else PRIMARY
        _cell(ax, x - 0.55, y, 1.1, 0.46, face, edge,
              linewidth=1.8 if selected else 1.2)
        ax.plot([x + 0.55, x + 1.25], [y + 0.23, y + 0.23],
                color=edge, linewidth=1.2)
        ax.text(x + 1.35, y + 0.23, f"WL{i}", fontsize=8.8, color=edge,
                ha="left", va="center")

    ax.plot([x, x], [1.27, 4.65], color=SECONDARY, linewidth=3.0,
            linestyle="--", alpha=0.85)
    ax.annotate(
        "读一位也要整串导通",
        xy=(x, 3.88), xytext=(4.8, 6.35),
        fontsize=8.4, color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(5.0, 3.4, "其余 WL 加\n$V_{pass}$ 导通", fontsize=8.2,
            color=PRIMARY, ha="center")

    ax.text(3.3, 0.36, "串联：单元首尾相接，只在一端接 BL", ha="center",
            fontsize=9.2, color=PRIMARY)
    ax.text(3.3, 0.02, "按页读，未选 WL 必须全部打开", ha="center",
            fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(3.3, 6.72, "NAND：串联高密度", ha="center",
            fontsize=11, fontweight="bold", color="#333333")


def _compare(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10.6, 5.8))
    _parallel_nor(ax_l)
    _series_nand(ax_r)
    fig.suptitle("同样的存储单元，连接方式决定访问方式", fontsize=12.5,
                 fontweight="bold", color="#333333", y=0.99)
    fig.tight_layout()
    return save_svg(fig, "4.37.4", "nor-vs-nand-access", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_compare(output_dir)]
