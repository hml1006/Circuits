"""2.22 逆变器：全桥 H 桥拓扑与 SPWM 调制波形。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["2.22"]


def _full_bridge(output_dir: Path | None) -> Path:
    """全桥逆变器：四只开关 + 直流母线 + 负载。"""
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

    d += elm.Resistor().at((0, 3)).right().to((4, 3)).label("负载")

    d += elm.Label().at((-0.45, 4.2)).label("S1")
    d += elm.Label().at((-0.45, 1.5)).label("S2")
    d += elm.Label().at((4.45, 4.2)).label("S3")
    d += elm.Label().at((4.45, 1.5)).label("S4")
    d += elm.Label().at((2, 5.75)).label("正半周：S1、S4 通\n负半周：S2、S3 通")
    d += elm.Label().at((2, -0.55)).label("禁止同桥臂上下管同时导通")
    return save_schemdraw(d, "2.22", "full-bridge", output_dir)


def _spwm(output_dir: Path | None) -> Path:
    """正弦调制波、三角载波与全桥输出脉冲。"""
    plt = setup_matplotlib()
    fm, fc = 50.0, 1000.0
    ma, vdc = 0.8, 400.0
    mf = fc / fm

    t = np.linspace(0, 2 / fm, 4000)
    vm = ma * np.sin(2 * np.pi * fm * t)
    phase = np.mod(fc * t, 1.0)
    tri = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)
    gate = (vm > tri).astype(float)
    vo = vdc * (2 * gate - 1)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.0, 4.6), sharex=True, gridspec_kw={"height_ratios": [1.15, 1]}
    )

    ax1.plot(t * 1000, vm, color=PRIMARY, linewidth=1.5, label="调制波 $v_m$")
    ax1.plot(t * 1000, tri, color=OKABE_ITO["orange"], linewidth=0.9, label="三角载波 $v_c$")
    ax1.axhline(0, color=OKABE_ITO["grey"], linewidth=0.6)
    ax1.set_ylabel("归一化电压")
    ax1.set_title("SPWM：调制波与载波的交点决定开关时刻")
    ax1.set_ylim(-1.15, 1.15)
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="upper right", ncol=2)

    ax2.plot(t * 1000, vo, color=SECONDARY, linewidth=1.0)
    ax2.plot(t * 1000, ma * vdc * np.sin(2 * np.pi * fm * t), color=PRIMARY,
             linestyle="--", linewidth=1.2, label="基波 $m_aV_{dc}\\sin\\omega t$")
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("$v_o$ (V)")
    ax2.set_ylim(-1.1 * vdc, 1.1 * vdc)
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.22", "spwm", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_full_bridge(output_dir), _spwm(output_dir)]
