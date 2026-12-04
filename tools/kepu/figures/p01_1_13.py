"""1.13 电路分析基础：原电路与戴维南等效的对照。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import FONT_FAMILY, save_schemdraw

CHAPTERS = ["1.13"]


def _thevenin(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    # 左：两条含源支路在节点 A 汇合。
    d += elm.SourceV().at((0.0, 0.0)).to((0.0, 3.4))
    d += elm.Label().at((-0.95, 1.7)).label("10 V", fontsize=10)
    d += elm.Line().at((0.0, 3.4)).to((0.5, 3.4))
    d += elm.Resistor().at((0.5, 3.4)).to((2.0, 3.4)).label("2 $\\Omega$", loc="top")
    d += elm.Resistor().at((2.0, 0.0)).to((2.0, 3.4))
    d += elm.Label().at((2.62, 1.65)).label("6 $\\Omega$", fontsize=10)
    d += elm.Resistor().at((2.0, 3.4)).to((3.6, 3.4)).label("3 $\\Omega$", loc="top")
    d += elm.SourceV().at((3.6, 0.0)).to((3.6, 3.4))
    d += elm.Label().at((4.55, 1.7)).label("6 V", fontsize=10)
    d += elm.Dot().at((2.0, 3.4))
    d += elm.Label().at((2.0, 3.82)).label("A", fontsize=13)
    d += elm.Ground().at((0.0, 0.0))
    d += elm.Ground().at((2.0, 0.0))
    d += elm.Ground().at((3.6, 0.0))
    d += elm.Label().at((1.8, -1.15)).label("原电路：先列 KCL，再求开路电压", fontsize=10)

    # 右：对外等效为一条电压源串电阻支路。
    d += elm.SourceV().at((6.4, 0.0)).to((6.4, 3.4))
    d += elm.Label().at((5.45, 1.7)).label("7 V", fontsize=10)
    d += elm.Resistor().at((6.4, 3.4)).to((7.7, 3.4)).label("1 $\\Omega$", loc="top")
    d += elm.Line().at((7.7, 3.4)).to((8.4, 3.4))
    d += elm.Dot().at((8.4, 3.4))
    d += elm.Label().at((8.58, 3.4)).label("A", fontsize=13)
    d += elm.Ground().at((6.4, 0.0))
    d += elm.Label().at((7.4, -0.95)).label("戴维南等效", fontsize=10)
    d += elm.Label().at((7.4, -1.5)).label("$U_{oc}=7$ V，$R_{eq}=1\\ \\Omega$", fontsize=10)

    d += elm.Label().at((4.2, 5.0)).label("复杂网络对外电路，只表现为“电压源 + 内阻”", fontsize=11)

    return save_schemdraw(d, "1.13", "thevenin-node", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_thevenin(output_dir)]
