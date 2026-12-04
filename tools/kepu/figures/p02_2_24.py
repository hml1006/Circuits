"""2.24 电机驱动：H 桥四开关与 BLDC 六步换相波形。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["2.24"]


def _h_bridge(output_dir: Path | None) -> Path:
    """H 桥：四只开关，对角导通实现正反转。"""
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.SourceV().at((-2.2, 0)).up().to((-2.2, 5)).label("$V_{dc}$")
    d += elm.Line().at((-2.2, 5)).to((0, 5))
    d += elm.Line().at((-2.2, 0)).to((0, 0))

    d += elm.Switch().at((0, 5)).down().to((0, 3))
    d += elm.Switch().at((0, 3)).down().to((0, 0))
    d += elm.Dot().at((0, 3))

    d += elm.Line().at((0, 5)).to((4, 5))
    d += elm.Switch().at((4, 5)).down().to((4, 3))
    d += elm.Switch().at((4, 3)).down().to((4, 0))
    d += elm.Dot().at((4, 3))
    d += elm.Line().at((0, 0)).to((4, 0))

    d += elm.Motor().at((0, 3)).right().to((4, 3)).label("M")

    d += elm.Label().at((-0.45, 4.2)).label("S1")
    d += elm.Label().at((-0.45, 1.5)).label("S2")
    d += elm.Label().at((4.45, 4.2)).label("S3")
    d += elm.Label().at((4.45, 1.5)).label("S4")
    d += elm.Label().at((2, 5.75)).label("正转：S1、S4 通\n反转：S2、S3 通")
    d += elm.Label().at((2, -0.55)).label("制动：下管全通，电机能量回馈")
    return save_schemdraw(d, "2.24", "h-bridge", output_dir)


def _six_step(output_dir: Path | None) -> Path:
    """BLDC 三相反电动势与六步换相电流。"""
    plt = setup_matplotlib()
    theta = np.linspace(0, 360, 3000)
    r = np.radians(theta)

    eA = np.sin(r)
    eB = np.sin(r - 2 * np.pi / 3)
    eC = np.sin(r + 2 * np.pi / 3)

    deg = theta % 360
    iA = np.select(
        [(deg < 60), (deg < 120), (deg >= 180) & (deg < 240)],
        [1.0, 1.0, -1.0],
        default=0.0,
    )
    iB = np.select(
        [(deg >= 120) & (deg < 240), (deg < 120) | (deg >= 300)],
        [1.0, -1.0],
        default=0.0,
    )
    iC = np.select(
        [(deg < 60) | ((deg >= 120) & (deg < 180)), (deg >= 240)],
        [-1.0, 1.0],
        default=0.0,
    )

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.4, 5.0), sharex=True, gridspec_kw={"height_ratios": [1, 1]}
    )

    for k in range(7):
        for ax in (ax1, ax2):
            ax.axvline(k * 60, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.7)
        if k < 6:
            ax1.text(k * 60 + 30, 1.18, f"{k + 1}", ha="center", fontsize=9,
                     color=OKABE_ITO["grey"])

    ax1.plot(theta, eA, color=PRIMARY, label="$e_A$")
    ax1.plot(theta, eB, color=SECONDARY, label="$e_B$")
    ax1.plot(theta, eC, color=ACCENT, label="$e_C$")
    ax1.axhline(0, color="black", linewidth=0.6)
    ax1.set_ylabel("反电动势（标幺）")
    ax1.set_ylim(-1.35, 1.35)
    ax1.set_title("BLDC 六步换相：每 60° 切换一次导通相")
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="lower left", ncol=3, fontsize=8)

    ax2.step(theta, iA, where="post", color=PRIMARY, label="$i_A$")
    ax2.step(theta, iB, where="post", color=SECONDARY, label="$i_B$")
    ax2.step(theta, iC, where="post", color=ACCENT, label="$i_C$")
    ax2.axhline(0, color="black", linewidth=0.6)
    ax2.set_xlabel("电角度 (°)")
    ax2.set_ylabel("相电流（标幺）")
    ax2.set_ylim(-1.35, 1.35)
    ax2.set_xlim(0, 360)
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="lower left", ncol=3, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.24", "bldc-six-step", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_h_bridge(output_dir), _six_step(output_dir)]
