"""4.37.1 SRAM 可靠性：6T 单元拓扑与 Vmin 良率分布。"""

from pathlib import Path

import math

import numpy as np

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

CHAPTERS = ["4.37.1"]


def _sram_cell(output_dir: Path | None) -> Path:
    """6T SRAM 单元：两个交叉耦合反相器 + 两个传输管。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=10)

    d = schemdraw.Drawing()
    d.config(unit=1.35)

    # 左右两个反相器：PMOS 上拉 + NMOS 下拉
    for x in (4.0, 8.0):
        d += elm.PMos(theta=0).at((x, 7.2))
        d += elm.NMos(theta=0).at((x, 5.4))

    # 栅极竖线
    d += elm.Line().at((3.167, 6.7)).to((3.167, 4.233))
    d += elm.Line().at((7.167, 6.7)).to((7.167, 4.233))

    # 交叉耦合：用灰色虚线表示“栅极接对侧输出”
    d += elm.Line().at((3.167, 5.9)).to((8.0, 5.4)).color("#777777").linestyle("--")
    d += elm.Line().at((7.167, 5.9)).to((4.0, 5.4)).color("#777777").linestyle("--")

    # 输出节点 Q / QB
    d += elm.Dot().at((4.0, 5.4))
    d += elm.Dot().at((8.0, 5.4))
    d += elm.Label().at((4.45, 6.15)).label("Q")
    d += elm.Label().at((8.45, 6.15)).label("$\\overline{Q}$")
    d += elm.Label().at((6.0, 4.85)).label("交叉耦合")

    # 电源与地
    d += elm.Line().at((4.0, 7.2)).up().length(0.45)
    d += elm.Label().at((4.0, 7.9)).label("VDD")
    d += elm.Line().at((8.0, 7.2)).up().length(0.45)
    d += elm.Label().at((8.0, 7.9)).label("VDD")
    d += elm.Line().at((4.0, 3.733)).down().length(0.35)
    d += elm.Line().at((8.0, 3.733)).down().length(0.35)
    d += elm.Line().at((4.0, 3.383)).to((8.0, 3.383))
    d += elm.Line().at((6.0, 3.383)).down().length(0.35)
    d += elm.Line().at((5.6, 3.033)).to((6.4, 3.033))
    d += elm.Line().at((5.75, 2.883)).to((6.25, 2.883))
    d += elm.Line().at((5.9, 2.733)).to((6.1, 2.733))
    d += elm.Label().at((6.0, 2.42)).label("GND")

    # 传输管：PG1 接 BL 与 Q，PG2 接 QB 与 BLB
    d += elm.NMos(theta=270).at((2.6, 5.4))
    d += elm.Line().at((1.93, 5.4)).left().to((0.8, 5.4))
    d += elm.Label().at((0.55, 5.7)).label("BL")
    d += elm.Line().at((2.6, 5.4)).right().to((4.0, 5.4))

    d += elm.NMos(theta=270).at((9.4, 5.4))
    d += elm.Line().at((8.73, 5.4)).left().to((8.0, 5.4))
    d += elm.Line().at((9.4, 5.4)).right().to((10.5, 5.4))
    d += elm.Label().at((10.75, 5.7)).label("BLB")

    # 字线 WL：两个传输管栅极共线
    d += elm.Line().at((2.43, 6.23)).left().to((1.5, 6.23))
    d += elm.Line().at((1.5, 6.23)).up().to((1.5, 8.7))
    d += elm.Line().at((1.5, 8.7)).right().to((10.1, 8.7))
    d += elm.Line().at((10.1, 8.7)).down().to((10.1, 6.23))
    d += elm.Line().at((10.1, 6.23)).left().to((9.23, 6.23))
    d += elm.Label().at((5.8, 8.98)).label("WL（字线）")

    # 器件与端口标注
    d += elm.Label().at((4.35, 6.85)).label("PU1")
    d += elm.Label().at((4.35, 4.65)).label("PD1")
    d += elm.Label().at((8.35, 6.85)).label("PU2")
    d += elm.Label().at((8.35, 4.65)).label("PD2")
    d += elm.Label().at((2.6, 4.35)).label("PG1")
    d += elm.Label().at((9.4, 4.35)).label("PG2")
    d += elm.Label().at((6.0, 0.55)).label("6T 单元：两个反相器锁存，两个传输管接入位线")
    return save_schemdraw(d, "4.37.1", "sram-6t-cell", output_dir)


def _vmin_yield(output_dir: Path | None) -> Path:
    """Vmin 分布与良率尾部：辅助技术把分布左移，尾部面积缩小。"""
    plt = setup_matplotlib()

    vmin = np.linspace(0.35, 1.05, 1000)
    sigma = 0.018
    pdf = np.exp(-0.5 * ((vmin - 0.70) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))
    pdf_assist = np.exp(-0.5 * ((vmin - 0.64) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))

    vdd = 0.75

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.plot(vmin, pdf, color=PRIMARY, label="无辅助技术")
    ax.plot(vmin, pdf_assist, color=ACCENT, label="负位线/字线下冲")
    ax.fill_between(vmin, pdf, where=vmin > vdd, color=SECONDARY, alpha=0.25)
    ax.axvline(vdd, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax.text(vdd + 0.01, 18.0, "目标工作电压\n$V_{DD}=0.75$ V", fontsize=9, color="#555555")

    tail = 1 - 0.5 * (1 + math.erf((vdd - 0.70) / (sigma * math.sqrt(2))))
    tail_assist = 1 - 0.5 * (1 + math.erf((vdd - 0.64) / (sigma * math.sqrt(2))))
    ax.annotate(
        f"失效尾部\n{tail:.1e} → {tail_assist:.1e}",
        xy=(0.84, 0.25),
        xytext=(0.86, 10.0),
        fontsize=9,
        color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.1},
    )

    ax.set_xlabel("最小工作电压 $V_{min}$ (V)")
    ax.set_ylabel("单元概率密度")
    ax.set_title("SRAM 良率由 Vmin 分布的尾部决定：辅助技术把尾部整体左移")
    ax.set_xlim(0.4, 1.02)
    ax.set_ylim(0, 25.5)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.37.1", "vmin-yield-tail", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _sram_cell(output_dir),
        _vmin_yield(output_dir),
    ]
