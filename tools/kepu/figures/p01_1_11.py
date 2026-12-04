"""1.11 恒定电流：电流的微观图像与电阻定律。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.11"]


def _current_micro(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

    fig, (ax_m, ax_r) = plt.subplots(1, 2, figsize=(9.4, 3.8))

    # 左：导体内的载流子定向漂移。
    ax_m.add_patch(
        Rectangle((0.0, 0.0), 6.0, 1.2, facecolor="#eef4fb", edgecolor=PRIMARY, lw=1.8)
    )
    ax_m.add_patch(
        Ellipse((0.0, 0.6), width=0.28, height=1.2, facecolor="#dbe9f8", edgecolor=PRIMARY, lw=1.4)
    )
    rng = np.random.default_rng(4)
    for _ in range(46):
        x = rng.uniform(0.25, 5.85)
        y = rng.uniform(0.12, 1.08)
        ax_m.plot(x, y, "o", color=SECONDARY, ms=4.2)
        ax_m.add_patch(
            FancyArrowPatch(
                (x, y), (x + 0.32, y), arrowstyle="->", color=SECONDARY, lw=0.7, mutation_scale=7
            )
        )
    ax_m.annotate(
        "",
        xy=(5.3, 1.42),
        xytext=(3.6, 1.42),
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8),
    )
    ax_m.text(4.45, 1.5, r"漂移速度 $v$", color=ACCENT, ha="center", fontsize=10)
    ax_m.annotate(
        "",
        xy=(0.0, -0.18),
        xytext=(0.0, 1.2),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_m.text(-0.16, 0.55, "$S$", ha="right", va="center", fontsize=12)
    ax_m.text(6.0, -0.28, "载流子浓度 $n$，每个电荷 $e$", ha="right", fontsize=9)
    ax_m.text(3.0, -0.62, "$I = n e S v$", ha="center", fontsize=13, color=PRIMARY)
    ax_m.set_xlim(-0.55, 6.35)
    ax_m.set_ylim(-0.85, 1.75)
    ax_m.set_aspect("equal")
    ax_m.axis("off")
    ax_m.set_title("电流的微观图像：单位时间穿过截面的电荷")

    # 右：同材料、同长度下，截面积越大电阻越小。
    length = np.linspace(0.0, 100.0, 300)
    rho = 1.7e-8  # 铜，Ω·m
    for area, color, label in (
        (1.0e-6, PRIMARY, "1 mm²"),
        (2.0e-6, SECONDARY, "2 mm²"),
    ):
        ax_r.plot(length, rho * length / area, color=color, label=f"截面积 {label}")
    ax_r.annotate(
        "截面积加倍\n电阻减半",
        xy=(60.0, rho * 60.0 / 2.0e-6),
        xytext=(38.0, 1.35),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax_r.set_xlim(0, 100)
    ax_r.set_ylim(0, 2.0)
    ax_r.set_xlabel("导线长度 $L$ (m)")
    ax_r.set_ylabel("电阻 $R$ (Ω)")
    ax_r.set_title("铜导线：$R = \\rho L / S$")
    ax_r.grid(True, linestyle="--")
    ax_r.legend(loc="upper left", fontsize=9)

    fig.suptitle("微观看电流，宏观算电阻")
    fig.tight_layout()
    return save_svg(fig, "1.11", "current-micro-resistance", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_current_micro(output_dir)]
