"""1.17 变压器与电能传输：互感结构、线路损耗随电压下降。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["1.17"]


def _transformer(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    t = elm.Transformer(t1=8, t2=4).at((3.2, 3.0))
    d += t

    d += elm.SourceV().at((0.6, 3.0)).up().to((0.6, 6.2))
    d += elm.Line().at((0.6, 6.2)).to((3.2, 6.2))
    d += elm.Line().at((0.6, 3.0)).to((3.2, 3.0))

    d += elm.Line().at((4.2, 5.4)).to((6.4, 5.4))
    d += elm.Resistor().at((6.4, 5.4)).down().to((6.4, 3.8)).label("$R_L$", loc="right")
    d += elm.Line().at((6.4, 3.8)).to((4.2, 3.8))

    d += elm.Label().at((1.9, 6.7)).label("原线圈 $N_1$")
    d += elm.Label().at((5.3, 5.95)).label("副线圈 $N_2$")
    d += elm.Label().at((3.05, 5.0)).label("$\\Phi$", fontsize=14)
    d += elm.Label().at((1.55, 4.6)).label("$u_1$")
    d += elm.Label().at((5.5, 3.5)).label("$U_2$")
    d += elm.Label().at((3.55, 2.55)).label("铁芯")

    return save_schemdraw(d, "1.17", "transformer-principle", output_dir)


def _transmission_loss(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    voltage_kv = np.logspace(1.0, 3.0, 500)
    power_w = 100e6
    r_line = 10.0
    loss_w = (power_w / (voltage_kv * 1e3)) ** 2 * r_line
    loss_mw = loss_w / 1e6

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.loglog(voltage_kv, loss_mw, color=PRIMARY, lw=2.0)
    ax.axhline(100.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax.text(30, 300, "输送功率 100 MW", color=OKABE_ITO["grey"], fontsize=9)

    for u_kv, note, color, text_xy in (
        (10.0, "10 kV：1000 MW\n超过输送功率，无法直接输电", SECONDARY, (0.05, 0.60)),
        (100.0, "100 kV：10 MW", ACCENT, (0.55, 0.30)),
        (500.0, "500 kV：0.4 MW", OKABE_ITO["orange"], (0.66, 0.05)),
    ):
        y = (power_w / (u_kv * 1e3)) ** 2 * r_line / 1e6
        ax.plot([u_kv], [y], "o", color=color, ms=6)
        ax.annotate(
            note,
            xy=(u_kv, y),
            xycoords="data",
            xytext=text_xy,
            textcoords="axes fraction",
            fontsize=9,
            color=color,
            arrowprops=dict(arrowstyle="->", color=color, lw=0.9),
        )

    ax.set_xlim(10, 1000)
    ax.set_ylim(0.05, 3e3)
    ax.set_yticks([0.1, 1.0, 10.0, 100.0, 1000.0])
    ax.set_yticklabels(["0.1", "1", "10", "100", "1000"])
    ax.set_xticks([10, 20, 50, 100, 200, 500, 1000])
    ax.set_xticklabels(["10", "20", "50", "100", "200", "500", "1000"])
    ax.set_xlabel("输电电压 $U$ (kV)")
    ax.set_ylabel("线路损耗 (MW)")
    ax.set_title("输送 100 MW、线阻 10 Ω：电压升 10 倍，损耗降 100 倍")
    ax.grid(True, linestyle="--", which="major")

    fig.tight_layout()
    return save_svg(fig, "1.17", "transmission-loss", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_transformer(output_dir), _transmission_loss(output_dir)]
