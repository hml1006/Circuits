"""2.13 噪声分析：噪声谱密度与运放等效输入噪声模型。"""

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

CHAPTERS = ["2.13"]


def _spectrum(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    f = np.logspace(1, 6, 1200)
    fc = 1e3
    en_white = 5.0
    en = en_white * np.sqrt(1.0 + fc / f)

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.loglog(f, en, color=PRIMARY)
    ax.axvline(fc, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.axhline(en_white, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.plot([fc], [en_white * np.sqrt(2)], "o", color=SECONDARY, markersize=6)

    ax.annotate(
        "1/f 噪声段\n低频处迅速上升",
        xy=(30, en_white * np.sqrt(1 + fc / 30)),
        xytext=(12, 60),
        fontsize=8.5,
        color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9),
    )
    ax.annotate(
        "白噪声平台\n$e_n$ 与频率无关",
        xy=(2e5, en_white),
        xytext=(6e4, 14),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.annotate(
        "拐角频率 $f_c$\n1/f 与白噪声相等",
        xy=(fc, en_white * np.sqrt(2)),
        xytext=(1.6e3, 22),
        fontsize=8.5,
        color=OKABE_ITO["black"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.set_xlim(10, 1e6)
    ax.set_ylim(4, 80)
    ax.set_xticks([10, 100, 1e3, 1e4, 1e5, 1e6])
    ax.set_xticklabels(["10", "100", "1k", "10k", "100k", "1M"])
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("输入噪声电压密度 $e_n$ (nV/$\\sqrt{\\mathrm{Hz}}$)")
    ax.set_title("运放噪声谱：低频看 1/f，高频看白噪声")
    ax.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.13", "noise-spectrum", output_dir)


def _model(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    op = d.add(elm.Opamp().at((0, 0)).label("$A$"))

    # 反相输入端与 i_n-
    d.add(elm.Line().at(op.in1).left().to((-2.0, 0.625)))
    d.add(elm.SourceI().at((-2.0, 0.625)).down().to((-2.0, -0.3)).label("$i_{n-}$", loc="bottom"))
    d.add(elm.Ground().at((-2.0, -0.3)))

    # 同相输入端经 en 与 i_n+ 到地
    d.add(elm.Line().at(op.in2).left().to((-0.9, -0.625)))
    d.add(elm.Line().at((-0.9, -0.625)).down().to((-0.9, -1.4)))
    d.add(elm.Line().at((-0.9, -1.4)).left().to((-3.4, -1.4)))
    d.add(elm.SourceV().at((-3.4, -1.4)).right().to((-2.4, -1.4)).label("$e_n$"))
    d.add(elm.Dot().at((-0.9, -1.4)))
    d.add(elm.SourceI().at((-0.9, -1.4)).down().to((-0.9, -2.5)).label("$i_{n+}$", loc="bottom"))
    d.add(elm.Ground().at((-0.9, -2.5)))

    # 输出
    d.add(elm.Line().at(op.out).right().to((3.3, 0)))
    d.add(elm.Dot(open=True).at((3.3, 0)))
    d.add(elm.Label().at((3.55, 0.3)).label("$v_o$"))

    d.add(elm.Label().at((0.15, -2.55)).label("噪声源均等效到输入端", loc="right", color=OKABE_ITO["grey"]))
    d.add(elm.Label().at((0.15, -2.9)).label("$e_n$ 为电压源，$i_{n\\pm}$ 为电流源", loc="right", color=OKABE_ITO["grey"]))

    return save_schemdraw(d, "2.13", "opamp-noise-model", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_spectrum(output_dir), _model(output_dir)]
