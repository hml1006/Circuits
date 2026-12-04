"""5.24 控制系统基本概念：反馈控制环与扰动注入点。"""

from pathlib import Path

from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.24"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=10):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=4)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.5):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=10,
                                 color=color, linewidth=lw, zorder=2))


def _sum_point(ax, x, y, sign_top="+", sign_bottom="-"):
    ax.add_patch(Circle((x, y), 0.28, facecolor="white", edgecolor=PRIMARY,
                        linewidth=1.4, zorder=4))
    ax.text(x, y, "Σ", ha="center", va="center", fontsize=11, zorder=5)
    ax.text(x - 0.38, y + 0.30, sign_top, fontsize=11, color=PRIMARY)
    ax.text(x - 0.38, y - 0.42, sign_bottom, fontsize=11, color=SECONDARY)


def _feedback_loop(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.4, 5.8))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.text(0.15, 3.6, "参考 $r$", ha="left", va="center", fontsize=10)
    _arrow(ax, (0.95, 3.6), (1.72, 3.6))

    _sum_point(ax, 2.0, 3.6)
    ax.text(2.55, 4.30, "$e=r-Hy$", fontsize=8.6, color=OKABE_ITO["grey"])

    _arrow(ax, (2.28, 3.6), (2.9, 3.6))
    _box(ax, 2.9, 3.25, 1.55, 0.7, "控制器\n$G_c(s)$")
    _arrow(ax, (4.45, 3.6), (5.0, 3.6))

    _sum_point(ax, 5.25, 3.6, "+", "+")
    _arrow(ax, (5.53, 3.6), (6.15, 3.6))
    _box(ax, 6.15, 3.25, 1.55, 0.7, "被控对象\n$G(s)$")
    _arrow(ax, (7.7, 3.6), (8.5, 3.6))
    ax.text(8.6, 3.6, "输出 $y$", ha="left", va="center", fontsize=10)

    # 扰动
    ax.text(4.65, 5.65, "扰动 $d$", ha="center", fontsize=9.5, color=SECONDARY)
    _arrow(ax, (5.25, 5.4), (5.25, 3.9), color=SECONDARY)

    # 反馈通路
    ax.plot([8.05, 8.05], [3.6, 1.35], color=ACCENT, lw=1.4)
    ax.plot([8.05, 2.0], [1.35, 1.35], color=ACCENT, lw=1.4)
    _box(ax, 4.55, 1.0, 1.6, 0.7, "反馈网络\n$H(s)$", fc="#DFF1EA", ec=ACCENT)
    ax.plot([2.0, 2.0], [1.35, 3.32], color=ACCENT, lw=1.4)
    ax.text(3.05, 1.5, "反馈量 $Hy$", fontsize=8.5, color=ACCENT)

    ax.text(5.5, 6.05,
            "反馈控制环：比较 → 修正 → 作用 → 检测",
            ha="center", fontsize=12)
    ax.text(5.5, 0.45,
            "闭环增益 $\\Phi = \\frac{G_cG}{1+G_cGH}$：环路增益越大，误差越小，但相位裕度也越小",
            ha="center", fontsize=9.5)
    ax.text(5.5, -0.12,
            "稳定性看闭环极点：全部落在 $s$ 左半平面才收敛；工程上还要留足稳定裕度",
            ha="center", fontsize=8.8, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.24", "feedback-loop", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_feedback_loop(output_dir)]
