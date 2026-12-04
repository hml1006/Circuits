"""2.18 阻抗匹配：Smith 圆图与 L 型匹配网络。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from matplotlib.patches import Circle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["2.18"]


def _smith(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(5.6, 5.4))

    unit = Circle((0, 0), 1, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.2)
    ax.add_patch(unit)

    for r in (0.5, 1.0, 2.0, 5.0):
        circle = Circle(
            (r / (r + 1), 0),
            1 / (r + 1),
            fill=False,
            edgecolor=OKABE_ITO["grey"],
            linewidth=0.9,
        )
        ax.add_patch(circle)
        circle.set_clip_path(unit)
        ax.text(
            (r - 1) / (r + 1) + 0.02,
            -0.1,
            f"$r={r:g}$",
            fontsize=8,
            color=OKABE_ITO["grey"],
            ha="left",
            va="top",
        )

    for x in (0.5, 1.0, 2.0, 5.0):
        for sign in (1, -1):
            circle = Circle(
                (1, sign * 1 / x),
                1 / x,
                fill=False,
                edgecolor=PRIMARY,
                linewidth=0.8,
                alpha=0.75,
            )
            ax.add_patch(circle)
            circle.set_clip_path(unit)

    ax.text(0.08, 0.72, "$x=+1$", fontsize=8, color=PRIMARY)
    ax.text(0.08, -0.82, "$x=-1$", fontsize=8, color=PRIMARY)

    # 关键点
    ax.plot([-1], [0], "o", color=SECONDARY, markersize=5)
    ax.text(-0.96, -0.1, "短路\n$z=0$", ha="left", va="top", fontsize=8.5)
    ax.plot([0], [0], "o", color=SECONDARY, markersize=5)
    ax.text(0.04, 0.12, "匹配\n$z=1$", ha="left", va="bottom", fontsize=8.5)
    ax.plot([1], [0], "o", color=SECONDARY, markersize=5)
    ax.text(0.94, 0.1, "开路\n$z=\\infty$", ha="right", va="bottom", fontsize=8.5)

    # 示例负载 zL = 2 + j1
    zl = 2 + 1j
    gamma_l = (zl - 1) / (zl + 1)
    ax.plot([gamma_l.real], [gamma_l.imag], "o", color=ACCENT, markersize=7)
    ax.annotate(
        "$z_L=2+j1$",
        xy=(gamma_l.real, gamma_l.imag),
        xytext=(gamma_l.real - 0.5, gamma_l.imag + 0.3),
        fontsize=9,
        color=ACCENT,
        arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9),
    )
    ax.annotate(
        "",
        xy=(0, 0),
        xytext=(gamma_l.real, gamma_l.imag),
        arrowprops=dict(arrowstyle="->", color=ACCENT, linestyle="--", linewidth=1.0),
    )

    ax.axhline(0, color=OKABE_ITO["black"], linewidth=0.7)
    ax.axvline(0, color=OKABE_ITO["black"], linewidth=0.7)
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.set_xlabel("$\\Gamma_r$")
    ax.set_ylabel("$\\Gamma_i$")
    ax.set_title("Smith 圆图：等电阻圆与等电抗圆")
    ax.grid(False)

    fig.tight_layout()
    return save_svg(fig, "2.18", "smith-chart", output_dir)


def _l_match(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
    d += elm.Line().at((0, 2)).to((0.4, 2))
    d += elm.Resistor().at((0.4, 2)).right().to((1.4, 2)).label("$R_S=50\\,\\Omega$")
    d += elm.Line().at((1.4, 2)).to((1.7, 2))
    d += elm.Inductor().at((1.7, 2)).right().to((2.7, 2)).label("$L$")
    d += elm.Line().at((2.7, 2)).to((3.4, 2))
    d += elm.Dot().at((3.4, 2))

    d += elm.Capacitor().at((3.4, 2)).down().to((3.4, 0))
    d += elm.Label().at((2.98, 0.75)).label("$C$")
    d += elm.Ground().at((3.4, 0))

    d += elm.Line().at((3.4, 2)).to((4.2, 2))
    d += elm.Resistor().at((4.2, 2)).down().to((4.2, 0)).label("$R_L=10\\,\\Omega$", loc="right")
    d += elm.Ground().at((4.2, 0))

    d += elm.Line().at((0, 0)).to((4.2, 0))
    d += elm.Ground().at((0, 0))

    d += elm.Label().at((2.6, 2.75)).label("低通 L 型：串联 L、并联 C", color=OKABE_ITO["grey"])
    return save_schemdraw(d, "2.18", "l-match-network", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_smith(output_dir), _l_match(output_dir)]
