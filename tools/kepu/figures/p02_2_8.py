"""2.8 运算放大器：同相放大接法与虚短虚断。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, OKABE_ITO, PRIMARY, save_schemdraw

CHAPTERS = ["2.8"]


def _noninverting(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    op = d.add(elm.Opamp().at((0, 0)).label("$A$"))

    # 同相输入端接信号源
    d.add(elm.Line().at(op.in2).left().to((-0.4, -0.625)))
    d.add(elm.Line().at((-0.4, -0.625)).down().to((-0.4, -1.3)))
    d.add(elm.Line().at((-0.4, -1.3)).left().to((-2.4, -1.3)))
    d.add(elm.SourceV().at((-2.4, -2.6)).up().to((-2.4, -1.3)).label("$v_i$"))
    d.add(elm.Ground().at((-2.4, -2.6)))

    # 反相输入端经 R1 接地
    d.add(elm.Line().at(op.in1).left().to((-1.2, 0.625)))
    d.add(elm.Dot().at((-1.2, 0.625)))
    d.add(elm.Resistor().at((-1.2, 0.625)).down().to((-1.2, -0.2)).label("$R_1$"))
    d.add(elm.Ground().at((-1.2, -0.2)))

    # 输出与反馈电阻 Rf
    d.add(elm.Line().at(op.out).right().to((4.4, 0)))
    d.add(elm.Dot(open=True).at((4.4, 0)))
    d.add(elm.Label().at((4.7, 0.3)).label("$v_o$"))
    d.add(elm.Line().at((3.6, 0)).up().to((3.6, 2.1)))
    d.add(elm.Line().at((3.6, 2.1)).left().to((-1.2, 2.1)))
    d.add(elm.Resistor().at((-1.2, 2.1)).down().to((-1.2, 0.625)).label("$R_f$"))

    d.add(elm.Label().at((1.1, 3.05)).label("虚短：$v_+\\approx v_-$", color=OKABE_ITO["blue"]))
    d.add(elm.Label().at((1.1, 2.62)).label("虚断：$i_+=i_-=0$", color=OKABE_ITO["blue"]))
    d.add(
        elm.Label()
        .at((1.8, -1.55))
        .label("$v_o=\\left(1+\\dfrac{R_f}{R_1}\\right)v_i$", color=PRIMARY)
    )
    d.add(
        elm.Label()
        .at((2.0, -2.35))
        .label("反馈取自输出电压，与输入串联比较", color=OKABE_ITO["grey"])
    )

    return save_schemdraw(d, "2.8", "opamp-noninverting", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_noninverting(output_dir)]
