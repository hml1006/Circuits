"""2.20 微带线与带状线：微带线截面场分布与特征阻抗随 W/h 的变化。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.20"]


def _field(output_dir: Path | None) -> Path:
    """微带线截面：场一部分在空气、一部分在介质中。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.2, 4.0))

    h = 1.0
    half = 3.2
    ax.add_patch(
        Rectangle((-half, -h), 2 * half, h, facecolor="#f0dfc8", edgecolor="none")
    )
    ax.add_patch(
        Rectangle((-half, -h - 0.10), 2 * half, 0.10, facecolor=OKABE_ITO["grey"], edgecolor="k")
    )
    ax.add_patch(
        Rectangle((-0.55, 0), 1.10, 0.10, facecolor=OKABE_ITO["orange"], edgecolor="k")
    )

    # 介质中的场线：从导体带下表面指向地平面
    for x in (-0.42, -0.15, 0.15, 0.42):
        ax.add_patch(
            FancyArrowPatch(
                (x, -0.02),
                (1.7 * x, -h + 0.06),
                connectionstyle="arc3,rad=-0.12",
                arrowstyle="-|>",
                mutation_scale=7,
                color=PRIMARY,
                linewidth=1.0,
                alpha=0.8,
            )
        )
    # 空气中的边缘场：绕到地平面边缘
    for x, rad in ((-0.55, 0.55), (0.55, -0.55)):
        ax.add_patch(
            FancyArrowPatch(
                (x, 0.10),
                (2.6 * np.sign(x), -h + 0.06),
                connectionstyle=f"arc3,rad={rad}",
                arrowstyle="-|>",
                mutation_scale=7,
                color=SECONDARY,
                linewidth=1.0,
                alpha=0.8,
            )
        )

    ax.text(-2.75, -0.50, "介质 $\\varepsilon_r$", fontsize=12, color="#7a4b1e")
    ax.text(2.05, 0.55, "空气 $\\varepsilon_r=1$", fontsize=12, color=SECONDARY)
    ax.text(-2.75, -1.22, "地平面", fontsize=11, color="black")
    ax.text(0.0, 0.28, "导体带", fontsize=11, ha="center")
    ax.annotate("", xy=(-0.55, -0.18), xytext=(0.55, -0.18),
                arrowprops=dict(arrowstyle="<->", color="black", linewidth=1.0))
    ax.text(0.0, -0.38, "$W$", fontsize=11, ha="center")
    ax.annotate("", xy=(1.15, 0), xytext=(1.15, -h),
                arrowprops=dict(arrowstyle="<->", color="black", linewidth=1.0))
    ax.text(1.25, -0.55, "$h$", fontsize=11)

    ax.annotate("电场既走介质，\n又走空气", xy=(1.9, -0.35), xytext=(2.15, -1.55),
                fontsize=9.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))
    ax.text(0.0, 0.92, "微带线截面：空气与介质共同决定 $\\varepsilon_{eff}$",
            fontsize=13, ha="center")
    ax.set_xlim(-3.3, 3.3)
    ax.set_ylim(-1.75, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")

    fig.tight_layout()
    return save_svg(fig, "2.20", "microstrip-field", output_dir)


def _z0(w_over_h: np.ndarray, er: float) -> np.ndarray:
    eeff = (er + 1) / 2 + (er - 1) / 2 / np.sqrt(1 + 12 / w_over_h)
    narrow = 60 / np.sqrt(eeff) * np.log(8 / w_over_h + w_over_h / 4)
    wide = 120 * np.pi / (
        np.sqrt(eeff) * (w_over_h + 1.393 + 0.667 * np.log(w_over_h + 1.444))
    )
    return np.where(w_over_h <= 1, narrow, wide)


def _impedance(output_dir: Path | None) -> Path:
    """特征阻抗随 W/h 变化，并标出 FR-4 上的 50 Ω 设计点。"""
    plt = setup_matplotlib()
    w = np.logspace(np.log10(0.1), np.log10(10), 600)

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    colors = [ACCENT, PRIMARY, SECONDARY]
    for er, color in zip((2.2, 4.4, 6.15), colors):
        ax.semilogx(w, _z0(w, er), color=color, label=f"$\\varepsilon_r$={er}")
    ax.axhline(50, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)

    w50 = 1.911
    ax.plot([w50], [50], "o", color=SECONDARY, markersize=7)
    ax.annotate(
        "FR-4：$W/h\\approx1.91$\n$h=1.6$ mm → $W\\approx3.1$ mm",
        xy=(w50, 50),
        xytext=(2.35, 78),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.text(0.12, 54, "50 $\\Omega$ 目标", fontsize=9, color=OKABE_ITO["grey"])

    ax.set_xlim(0.1, 10)
    ax.set_ylim(20, 160)
    ax.set_xticks([0.1, 0.3, 1, 3, 10])
    ax.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax.set_xlabel("归一化线宽 $W/h$")
    ax.set_ylabel("特征阻抗 $Z_0$ ($\\Omega$)")
    ax.set_title("线越宽阻抗越低；介电常数越大阻抗越低")
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="upper right")

    fig.tight_layout()
    return save_svg(fig, "2.20", "microstrip-impedance", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_field(output_dir), _impedance(output_dir)]
