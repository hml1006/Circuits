"""2.14 电流源：基本镜像、Wilson 与共源共栅三种拓扑。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, OKABE_ITO, save_schemdraw

CHAPTERS = ["2.14"]


def _bases_bus(d, xoff: float, x1: float, x2: float):
    """把两只管子的基极用下方母线连起来，避开器件符号。"""
    d += elm.Line().at((xoff + x1, 1.2)).to((xoff + x1, -0.6))
    d += elm.Line().at((xoff + x1, -0.6)).to((xoff + x2, -0.6))
    d += elm.Line().at((xoff + x2, -0.6)).to((xoff + x2, 1.2))


def _diode_connect(d, q):
    """把基极与集电极短接，形成二极管连接。"""
    base = q.absanchors["base"]
    coll = q.absanchors["collector"]
    d += elm.Dot().at(base)
    d += elm.Line().at(base).to((base[0], coll[1]))
    d += elm.Line().at((base[0], coll[1])).to(coll)
    d += elm.Dot().at(coll)


def _ground_pair(d, q1, q2):
    for q in (q1, q2):
        e = q.absanchors["emitter"]
        d += elm.Line().at(e).to((e[0], 0))
        d += elm.Ground().at((e[0], 0))


def _ref_branch(d, coll):
    d += elm.Line().at(coll).to((coll[0], 3.0))
    d += elm.Resistor().at((coll[0], 3.0)).to((coll[0], 3.9)).label("R")
    d += elm.Label().at((coll[0], 4.14)).label("$V_{CC}$")
    d += elm.Label().at((coll[0] + 0.16, 2.3)).label("$I_{REF}$", color=OKABE_ITO["grey"])


def _output(d, q3):
    out = q3.absanchors["collector"]
    d += elm.Line().at(out).to((out[0], 3.9))
    d += elm.Arrow().at((out[0], 3.9)).to((out[0], 4.35)).label("$I_{OUT}$")


def _pair(d, xoff: float):
    q1 = d.add(elm.BjtNpn(circle=True).at((xoff + 0.7, 1.2)).label("$Q_1$", loc="left"))
    q2 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 1.2)).label("$Q_2$", loc="right"))
    _bases_bus(d, xoff, 0.7, 2.3)
    _diode_connect(d, q1)
    return q1, q2


def _basic(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    _ref_branch(d, q1.absanchors["collector"])
    _output(d, q2)
    _ground_pair(d, q1, q2)
    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(a) 基本镜像")


def _wilson(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    q3 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 2.7)))
    d += elm.Label().at((xoff + 1.95, 2.28)).label("$Q_3$")

    # Q3 发射极正对 Q2 集电极
    d += elm.Line().at(q3.absanchors["emitter"]).to(q2.absanchors["collector"])
    d += elm.Dot().at(q2.absanchors["collector"])

    # Q3 基极接 Q1 集电极
    c1 = q1.absanchors["collector"]
    d += elm.Line().at(c1).to((c1[0], 2.7))
    d += elm.Line().at((c1[0], 2.7)).to(q3.absanchors["base"])
    d += elm.Dot().at((c1[0], 2.7))
    _ref_branch(d, c1)
    _output(d, q3)
    _ground_pair(d, q1, q2)

    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(b) Wilson")


def _cascode(d, xoff: float):
    q1, q2 = _pair(d, xoff)
    q3 = d.add(elm.BjtNpn(circle=True).at((xoff + 2.3, 2.7)))
    d += elm.Label().at((xoff + 1.95, 2.28)).label("$Q_3$")

    d += elm.Line().at(q3.absanchors["emitter"]).to(q2.absanchors["collector"])
    d += elm.Dot().at(q2.absanchors["collector"])

    b3 = q3.absanchors["base"]
    d += elm.Line().at(b3).to((b3[0] - 0.45, b3[1]))
    d += elm.Label().at((b3[0] - 0.5, b3[1] + 0.32)).label("$V_{BIAS}$", loc="right")

    _ref_branch(d, q1.absanchors["collector"])
    _output(d, q3)
    _ground_pair(d, q1, q2)

    d += elm.Label().at((xoff + 1.55, -1.05)).label("基极互连", color=OKABE_ITO["grey"])
    d += elm.Label().at((xoff + 1.6, 4.7)).label("(c) Cascode")


def build(output_dir: Path | None = None) -> list[Path]:
    d = schemdraw.Drawing()
    d.config(fontsize=10, font=FONT_FAMILY)
    _basic(d, 0.0)
    _wilson(d, 4.4)
    _cascode(d, 8.8)
    return [save_schemdraw(d, "2.14", "current-source-topologies", output_dir)]
