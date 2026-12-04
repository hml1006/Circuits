"""1.12 多用电表：同一只表头改装成电压表、电流表和欧姆表的三种接法。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm
from schemdraw.segments import Segment, SegmentCircle

from common import FONT_FAMILY, save_schemdraw

CHAPTERS = ["1.12"]


class Galvo(elm.Element2Term):
    """圆形表头符号：一只带指针的灵敏电流计。"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        radius = 0.5
        self.segments.append(Segment([(0, 0), (0.5 - radius, 0)]))
        self.segments.append(SegmentCircle((0.5, 0), radius))
        self.segments.append(Segment([(0.5, 0), (0.5 + 0.32, 0.32)]))
        self.segments.append(Segment([(0.5 + radius, 0), (1, 0)]))


def _three_meters(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    # 左：电压表——表头串联大电阻分压。
    d += elm.Line().at((0.0, 0.0)).to((0.6, 0.0))
    d += elm.Resistor().at((0.6, 0.0)).to((2.2, 0.0)).label("$R$ 分压", loc="top")
    d += elm.Line().at((2.2, 0.0)).to((2.8, 0.0))
    d += Galvo().at((2.8, 0.0)).to((3.8, 0.0))
    d += elm.Label().at((3.3, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((3.8, 0.0)).to((4.6, 0.0))
    d += elm.Dot().at((0.0, 0.0))
    d += elm.Dot().at((4.6, 0.0))
    d += elm.Label().at((2.3, 1.25)).label("电压表：串大电阻分压")

    # 中：电流表——表头并联小电阻分流。
    d += elm.Line().at((6.5, 0.0)).to((7.1, 0.0))
    d += Galvo().at((7.1, 0.0)).to((8.1, 0.0))
    d += elm.Label().at((7.6, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((8.1, 0.0)).to((9.0, 0.0))
    d += elm.Line().at((7.1, 0.0)).down().to((7.1, -1.5))
    d += elm.Resistor().at((7.1, -1.5)).theta(0).to((8.1, -1.5)).label("$R$ 分流", loc="bottom")
    d += elm.Line().at((8.1, -1.5)).up().to((8.1, 0.0))
    d += elm.Dot().at((7.1, 0.0))
    d += elm.Dot().at((8.1, 0.0))
    d += elm.Dot().at((6.5, 0.0))
    d += elm.Dot().at((9.0, 0.0))
    d += elm.Label().at((7.8, 1.25)).label("电流表：并小电阻分流")

    # 右：欧姆表——内部电源加调零电阻，把 $R_x$ 变成电流。
    d += elm.Line().at((12.0, 0.0)).to((12.5, 0.0))
    d += elm.Battery().at((12.5, 0.0)).to((13.5, 0.0)).label("$E,\\,r$", loc="bottom")
    d += elm.Resistor().at((13.5, 0.0)).to((14.7, 0.0)).label("$R_0$ 调零", loc="top")
    d += Galvo().at((14.7, 0.0)).to((15.7, 0.0))
    d += elm.Label().at((15.2, -0.32)).label("G", fontsize=9)
    d += elm.Line().at((15.7, 0.0)).to((16.6, 0.0))
    d += elm.Dot().at((12.0, 0.0))
    d += elm.Dot().at((16.6, 0.0))
    d += elm.Label().at((14.2, 1.25)).label("欧姆表：内部电源 + 调零")

    d += elm.Label().at((8.3, -3.0)).label("同一只表头（满偏 $I_g$、内阻 $R_g$），三种外接方式", fontsize=11)

    return save_schemdraw(d, "1.12", "multimeter-conversion", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_three_meters(output_dir)]
