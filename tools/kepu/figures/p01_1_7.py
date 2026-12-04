"""1.7 安培定律：直导线同心磁场与螺线管磁场。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.7"]


def _field_lines(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_w, ax_s) = plt.subplots(1, 2, figsize=(9.4, 4.0))

    # 左：通电直导线的同心磁场（电流流入纸面）
    cx, cy = 0.34, 0.5
    for radius, color in ((0.11, PRIMARY), (0.19, PRIMARY), (0.27, PRIMARY)):
        theta = np.linspace(0, 2 * np.pi, 200)
        ax_w.plot(cx + radius * np.cos(theta), cy + radius * np.sin(theta),
                  color=color, lw=1.3)
        # 在圆周顶部画顺时针箭头
        ax_w.annotate(
            "",
            xy=(cx + 0.22 * radius, cy + 0.97 * radius),
            xytext=(cx - 0.22 * radius, cy + 0.97 * radius),
            arrowprops=dict(arrowstyle="->", color=color, lw=1.3,
                            mutation_scale=14),
        )
    ax_w.plot(cx, cy, "o", markersize=14, mfc="white", mec="black", mew=1.5)
    ax_w.plot([cx - 0.025, cx + 0.025], [cy - 0.025, cy + 0.025],
              color="black", lw=1.4)
    ax_w.plot([cx - 0.025, cx + 0.025], [cy + 0.025, cy - 0.025],
              color="black", lw=1.4)
    ax_w.text(cx, cy - 0.05, "I", ha="center", va="top", fontsize=10)
    ax_w.text(0.5, 0.92, "电流流入纸面（×）", ha="center", fontsize=10)
    ax_w.text(0.5, 0.035, "拇指指电流，四指绕向即磁感线方向",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_w.set_xlim(0, 1)
    ax_w.set_ylim(0, 1)
    ax_w.set_aspect("equal")
    ax_w.axis("off")
    ax_w.set_title("直导线：同心圆磁场")

    # 右：通电螺线管
    for i, x in enumerate(np.linspace(0.2, 0.8, 6)):
        ell = plt.matplotlib.patches.Ellipse(
            (x, 0.5), 0.07, 0.32, fill=False, edgecolor=PRIMARY, lw=1.3,
        )
        ax_s.add_patch(ell)
    ax_s.annotate(
        "",
        xy=(0.78, 0.5),
        xytext=(0.22, 0.5),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8),
    )
    ax_s.text(0.5, 0.57, "内部 B：S → N", ha="center", fontsize=10, color=SECONDARY,
              bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax_s.text(0.13, 0.5, "S", ha="center", va="center", fontsize=13, color=OKABE_ITO["grey"])
    ax_s.text(0.87, 0.5, "N", ha="center", va="center", fontsize=13, color=OKABE_ITO["grey"])
    ax_s.annotate(
        "",
        xy=(0.74, 0.72),
        xytext=(0.26, 0.72),
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2),
    )
    ax_s.text(0.5, 0.765, "电流绕向", ha="center", fontsize=9, color=ACCENT)
    ax_s.text(0.5, 0.17, "四指顺电流弯曲，拇指所指为 N 极",
              ha="center", fontsize=9)
    ax_s.text(0.5, 0.09, "B = μ0 n I（n 为单位长度匝数）",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_s.set_xlim(0.02, 0.98)
    ax_s.set_ylim(0, 0.9)
    ax_s.axis("off")
    ax_s.set_title("螺线管：外部像条形磁铁")

    fig.suptitle("先定电流绕向，再谈磁场方向：右手螺旋定则")
    fig.tight_layout()
    return save_svg(fig, "1.7", "ampere-right-hand", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_field_lines(output_dir)]
