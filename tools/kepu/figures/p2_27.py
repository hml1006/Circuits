"""2.27 整流与 DC-DC：Buck/Boost 两开关状态与伏秒平衡波形。"""

from pathlib import Path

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

CHAPTERS = ["2.27"]


def _buck_state(d, y0: float, on: bool):
    """在给定纵坐标画一个 Buck 电路；on=True 为上管导通状态。"""
    d += elm.Label().at((3, y0 + 4.25)).label("上管导通，D1 截止" if on else "上管关断，D1 续流")
    d += elm.SourceV().at((0, y0)).up().label("$V_{in}$")
    d += elm.Switch(action="close" if on else "open").at((0, y0 + 3)).right().label("Q1")
    d += elm.Line().at((2, y0 + 3)).right().to((3, y0 + 3))
    d += elm.Dot().at((3, y0 + 3))
    d += elm.Diode().at((3, y0)).up().to((3, y0 + 3)).color(
        OKABE_ITO["grey"] if on else OKABE_ITO["black"]
    ).label("D1", loc="bottom")
    d += elm.Inductor().at((3, y0 + 3)).right().to((6, y0 + 3)).label("L")
    d += elm.Dot().at((6, y0 + 3))
    d += elm.Capacitor().at((6, y0 + 3)).down().to((6, y0)).label("C")
    d += elm.Ground().at((6, y0))
    d += elm.Line().at((0, y0)).right().to((6, y0))
    d += elm.Arrow().at((6, y0 + 3)).right().length(0.9).label("$V_o$")


def _boost_state(d, y0: float, on: bool):
    """在给定纵坐标画一个 Boost 电路；on=True 为开关导通状态。"""
    d += elm.Label().at((2.8, y0 + 4.25)).label("开关导通，D1 截止" if on else "开关关断，D1 导通")
    d += elm.SourceV().at((0, y0)).up().label("$V_{in}$")
    d += elm.Inductor().at((0, y0 + 3)).right().to((2.5, y0 + 3)).label("L")
    d += elm.Dot().at((2.5, y0 + 3))
    d += elm.Switch(action="close" if on else "open").at((2.5, y0 + 3)).down().to((2.5, y0)).label("Q1")
    d += elm.Dot().at((2.5, y0))
    d += elm.Diode().at((2.5, y0 + 3)).right().to((5, y0 + 3)).color(
        OKABE_ITO["grey"] if on else OKABE_ITO["black"]
    ).label("D1", loc="bottom")
    d += elm.Dot().at((5, y0 + 3))
    d += elm.Capacitor().at((5, y0 + 3)).down().to((5, y0)).label("C")
    d += elm.Ground().at((5, y0))
    d += elm.Line().at((0, y0)).right().to((5, y0))
    d += elm.Arrow().at((5, y0 + 3)).right().length(0.9).label("$V_o$")


def _buck_states(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)
    _buck_state(d, 6.0, on=True)
    _buck_state(d, 0.0, on=False)
    return save_schemdraw(d, "2.27", "buck-two-states", output_dir)


def _boost_states(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)
    _boost_state(d, 6.0, on=True)
    _boost_state(d, 0.0, on=False)
    return save_schemdraw(d, "2.27", "boost-two-states", output_dir)


def _volt_second(output_dir: Path | None) -> Path:
    """CCM Buck 的 v_L 与 i_L 波形，正负伏秒面积相等。"""
    import numpy as np

    plt = setup_matplotlib()
    vin, vo, io = 24.0, 5.0, 2.0
    duty = vo / vin
    ripple = 0.60
    i_min = io - ripple / 2

    t = np.linspace(0.0, 2.0, 2000)
    phase = np.mod(t, 1.0)
    v_l = np.where(phase < duty, vin - vo, -vo)
    i_l = np.where(
        phase < duty,
        i_min + ripple * phase / duty,
        i_min + ripple * (1.0 - (phase - duty) / (1.0 - duty)),
    )

    fig, (ax_v, ax_i) = plt.subplots(
        2, 1, figsize=(6.4, 4.4), sharex=True, gridspec_kw={"height_ratios": [1, 1.1]}
    )

    ax_v.fill_between(t, 0, v_l, where=(v_l > 0), color=SECONDARY, alpha=0.18)
    ax_v.fill_between(t, 0, v_l, where=(v_l < 0), color=PRIMARY, alpha=0.18)
    ax_v.plot(t, v_l, color=PRIMARY, drawstyle="steps-post")
    ax_v.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_v.annotate(
        "正伏秒\n$(V_{in}-V_o)DT_s$",
        xy=(duty / 2, vin - vo),
        xytext=(duty / 2, vin - vo + 2.5),
        ha="center",
        va="bottom",
        fontsize=9,
        color=SECONDARY,
    )
    ax_v.annotate(
        "负伏秒\n$V_o(1-D)T_s$",
        xy=(duty + (1 - duty) / 2, -vo),
        xytext=(duty + (1 - duty) / 2, -vo - 4.5),
        ha="center",
        va="top",
        fontsize=9,
        color=PRIMARY,
    )
    ax_v.set_ylabel("$v_L$ (V)")
    ax_v.set_ylim(-vo - 9, vin - vo + 7.5)
    ax_v.set_title("CCM Buck：电感电压与电流的伏秒平衡")
    ax_v.grid(True, linestyle="--")

    ax_i.plot(t, i_l, color=ACCENT)
    ax_i.axhline(io, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_i.annotate("$I_o$", xy=(1.96, io), xytext=(2, 6), textcoords="offset points",
                  ha="right", fontsize=9, color=OKABE_ITO["grey"])
    ax_i.annotate(
        "",
        xy=(1.55, io + ripple / 2),
        xytext=(1.55, io - ripple / 2),
        arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.0),
    )
    ax_i.annotate(
        r"$\Delta I_L$",
        xy=(1.55, io + ripple / 2),
        textcoords="offset points",
        xytext=(4, 3),
        ha="left",
        va="bottom",
        fontsize=9,
        color=ACCENT,
    )
    ax_i.set_ylabel("$i_L$ (A)")
    ax_i.set_xlabel("时间 $t/T_s$")
    ax_i.set_xlim(0, 2)
    ax_i.set_ylim(i_min - 0.35, i_min + ripple + 0.5)
    ax_i.grid(True, linestyle="--")

    for ax in (ax_v, ax_i):
        for k in range(3):
            ax.axvline(k, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.7)

    fig.tight_layout()
    return save_svg(fig, "2.27", "buck-volt-second", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _buck_states(output_dir),
        _boost_states(output_dir),
        _volt_second(output_dir),
    ]
