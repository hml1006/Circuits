"""1.2 电磁学：点电荷电场线与通电直导线磁感线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.2"]


def _field_lines(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_e, ax_b) = plt.subplots(1, 2, figsize=(8.6, 4.0))

    # 正点电荷的径向电场线
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        r0, r1 = 0.18, 0.98
        ax_e.annotate(
            "",
            xy=(r1 * np.cos(ang), r1 * np.sin(ang)),
            xytext=(r0 * np.cos(ang), r0 * np.sin(ang)),
            arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4),
        )
    ax_e.plot(0, 0, "o", markersize=9, color=SECONDARY)
    ax_e.text(0.07, 0.07, "+Q", fontsize=12, color=SECONDARY)
    ax_e.set_xlim(-1.15, 1.15)
    ax_e.set_ylim(-1.15, 1.15)
    ax_e.set_aspect("equal")
    ax_e.axis("off")
    ax_e.set_title("正点电荷：电场线沿半径向外")

    # 通电直导线的同心圆磁感线（电流流出纸面）
    ax_b.plot(0, 0, "o", markersize=9, color=SECONDARY)
    ax_b.text(0.0, -0.92, "I 流出纸面", ha="center", va="top", fontsize=10, color=SECONDARY)
    for radius in (0.28, 0.52, 0.78):
        ax_b.add_patch(
            plt.Circle((0, 0), radius, fill=False, edgecolor=ACCENT, linewidth=1.4)
        )
        for ang in (0.35, 2.45, 4.55):
            x, y = radius * np.cos(ang), radius * np.sin(ang)
            dx, dy = -np.sin(ang), np.cos(ang)
            ax_b.annotate(
                "",
                xy=(x + 0.07 * dx, y + 0.07 * dy),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3),
            )
    ax_b.set_xlim(-1.0, 1.0)
    ax_b.set_ylim(-1.12, 1.05)
    ax_b.set_aspect("equal")
    ax_b.axis("off")
    ax_b.set_title("通电直导线：磁感线是同心圆")

    fig.suptitle("静电场的“源”与恒定磁场的“环流”")
    fig.tight_layout()
    return save_svg(fig, "1.2", "em-field-lines", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_field_lines(output_dir)]
