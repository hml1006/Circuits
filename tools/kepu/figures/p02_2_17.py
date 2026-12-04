"""2.17 传输线：分布参数微元模型与反射/驻波包络。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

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

CHAPTERS = ["2.17"]


def _section(d, x0: float, label: str):
    """画一节 R-L 串联、G-C 并联的分布参数微元。"""
    d += elm.Resistor().at((x0, 2)).right().to((x0 + 0.75, 2)).label("$R\\Delta z$")
    d += elm.Line().at((x0 + 0.75, 2)).to((x0 + 0.98, 2))
    d += elm.Inductor().at((x0 + 0.98, 2)).right().to((x0 + 1.8, 2)).label("$L\\Delta z$")
    d += elm.Dot().at((x0 + 0.75, 2))
    d += elm.Line().at((x0 + 0.75, 2)).down().to((x0 + 0.75, 1.75))
    d += elm.Resistor().at((x0 + 0.75, 1.75)).down().to((x0 + 0.75, 1.1)).label("$G\\Delta z$")
    d += elm.Dot().at((x0 + 0.75, 1.1))
    d += elm.Line().at((x0 + 0.75, 1.1)).to((x0 + 0.75, 0.95))
    d += elm.Capacitor().at((x0 + 0.75, 0.95)).down().to((x0 + 0.75, 0.1)).label("$C\\Delta z$")
    d += elm.Line().at((x0 + 0.75, 0.1)).to((x0 + 0.75, 0))
    d += elm.Dot().at((x0 + 0.9, 0))
    d += elm.Label().at((x0 + 0.9, -0.45)).label(label, color=OKABE_ITO["grey"])


def _model(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.Dot(open=True).at((0, 2))
    d += elm.Dot(open=True).at((0, 0))
    d += elm.Label().at((-0.15, 2.28)).label("$v(z)$", loc="left")
    d += elm.Label().at((-0.15, -0.28)).label("$i(z)$", loc="left")

    d += elm.Line().at((0, 2)).to((0.35, 2))
    _section(d, 0.35, "第 1 节 $\\Delta z$")
    _section(d, 2.15, "第 2 节 $\\Delta z$")
    d += elm.Line().at((3.95, 2)).to((4.35, 2))
    d += elm.Line().at((0, 0)).to((4.35, 0))

    d += elm.Dot(open=True).at((4.35, 2))
    d += elm.Dot(open=True).at((4.35, 0))
    d += elm.Label().at((4.5, 2.28)).label("$v(z+\\Delta z)$", loc="right")
    d += elm.Label().at((4.5, -0.28)).label("$i(z+\\Delta z)$", loc="right")

    d += elm.Label().at((2.2, 2.75)).label(
        "把线切成无数 $\\Delta z$：串联 R、L，并联 G、C", color=OKABE_ITO["grey"]
    )
    return save_schemdraw(d, "2.17", "tl-distributed-model", output_dir)


def _standing(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    z = np.linspace(0, 2.0, 2000)
    beta = 2 * np.pi

    cases = [
        (0.0, "匹配 $|\\Gamma|=0$，VSWR=1", PRIMARY),
        (1 / 3, "$|\\Gamma|=1/3$，VSWR=2", ACCENT),
        (2 / 3, "$|\\Gamma|=2/3$，VSWR=5", SECONDARY),
        (1.0, "全反射 $|\\Gamma|=1$", OKABE_ITO["grey"]),
    ]

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for gamma, label, color in cases:
        envelope = np.abs(1 + gamma * np.exp(-1j * 2 * beta * z))
        ax.plot(z, envelope, color=color, label=label)

    ax.axhline(1, color=OKABE_ITO["black"], linewidth=0.8, linestyle=":")
    ax.annotate(
        "波腹：入射与反射同相",
        xy=(0.5, 2.0),
        xytext=(0.58, 2.22),
        fontsize=8.5,
        color=OKABE_ITO["grey"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.annotate(
        "波节：两者反相抵消",
        xy=(0.25, 0.0),
        xytext=(0.3, 0.45),
        fontsize=8.5,
        color=OKABE_ITO["grey"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2.35)
    ax.set_xlabel("沿线位置 $z/\\lambda$")
    ax.set_ylabel("归一化电压幅值 $|V(z)|/|V^+|$")
    ax.set_title("反射越强，驻波起伏越大；匹配时沿线平坦")
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0])
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper right", framealpha=0.9)

    fig.tight_layout()
    return save_svg(fig, "2.17", "tl-standing-wave", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_model(output_dir), _standing(output_dir)]
