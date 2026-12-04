"""4.40 数据转换器：采样量化台阶与 StrongARM 比较器拓扑。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["4.40"]


def _quantization(output_dir: Path | None) -> Path:
    """4 位量化：输入—输出台阶与量化误差。"""
    plt = setup_matplotlib()

    nbits = 4
    vfs = 1.0
    lsb = vfs / 2**nbits
    vin = np.linspace(0, vfs, 2000)
    code = np.round(vin / lsb)
    vq = code * lsb
    err_lsb = (vq - vin) / lsb

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.0, 5.2), sharex=True,
        gridspec_kw={"height_ratios": [2.1, 1.0], "hspace": 0.12},
    )
    ax1.plot(vin, vin / lsb, "--", color=OKABE_ITO["grey"], linewidth=1.0, label="理想直线")
    ax1.step(vin, code, where="mid", color=PRIMARY, linewidth=1.5, label="量化输出")
    ax1.set_ylabel("数字码 (LSB)")
    ax1.set_title("采样量化：把连续电压切成 LSB 台阶")
    ax1.set_ylim(-0.5, 2**nbits - 0.5)
    ax1.grid(True, linestyle="--", alpha=0.6)
    ax1.legend(loc="upper left", frameon=False)
    ax1.text(
        0.52, 1.2,
        f"$N={nbits}$，$V_{{FS}}=1$ V\n$V_{{LSB}}=V_{{FS}}/2^N={lsb*1e3:.1f}$ mV",
        fontsize=9.5, color="#333333",
        bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "pad": 3},
    )

    ax2.plot(vin, err_lsb, color=SECONDARY, linewidth=1.2)
    ax2.axhline(0.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax2.axhline(-0.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax2.set_xlabel("输入电压 $V_{in}$ (V)")
    ax2.set_ylabel("误差 (LSB)")
    ax2.set_ylim(-0.8, 0.8)
    ax2.set_yticks([-0.5, 0, 0.5])
    ax2.grid(True, linestyle="--", alpha=0.6)
    ax2.text(0.02, 0.58, "最大误差 ±0.5 LSB", fontsize=9, color="#555555")
    fig.tight_layout()
    return save_svg(fig, "4.40", "sampling-quantization", output_dir)


def _strongarm(output_dir: Path | None) -> Path:
    """StrongARM 锁存比较器：预充 PMOS、交叉耦合 NMOS、输入对与尾开关。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=9)
    d = schemdraw.Drawing()
    d.config(unit=1.2)

    # VDD 轨
    d += elm.Line().at((3.4, 7.6)).to((8.6, 7.6))
    d += elm.Label().at((5.4, 7.95)).label("VDD")

    # 左右两条支路：预充 PMOS → 输出节点 → 锁存 NMOS → 输入 NMOS
    for x in (4.0, 8.0):
        d += elm.PMos(theta=0).at((x, 7.6))
        d += elm.Dot().at((x, 5.6))
        d += elm.NMos(theta=0).at((x, 5.6))
        d += elm.NMos(theta=0).at((x, 3.6))

    # 尾节点与尾开关
    d += elm.Line().at((4.0, 1.6)).to((8.0, 1.6))
    d += elm.Line().at((6.0, 1.6)).down().to((6.0, 1.2))
    d += elm.NMos(theta=0).at((6.0, 1.2))
    d += elm.Ground().at((6.0, -0.8))

    # 预充管栅极：同名为 CLK，短引线标注，避免长线穿过器件
    d += elm.Line().at((3.0, 7.0)).left().to((2.5, 7.0))
    d += elm.Label().at((2.15, 7.2)).label("CLK")
    d += elm.Line().at((7.0, 7.0)).left().to((6.5, 7.0))
    d += elm.Label().at((6.15, 7.2)).label("CLK")

    # 交叉耦合：栅极接对侧输出
    d += elm.Line().at((3.0, 5.0)).to((8.0, 5.6)).color("#777777").linestyle("--")
    d += elm.Line().at((7.0, 5.0)).to((4.0, 5.6)).color("#777777").linestyle("--")

    # 输入对栅极
    d += elm.Line().at((3.0, 3.0)).left().to((1.9, 3.0))
    d += elm.Label().at((1.55, 3.2)).label("$V_{in+}$")
    d += elm.Line().at((7.0, 3.0)).right().to((8.1, 3.0))
    d += elm.Label().at((8.45, 3.2)).label("$V_{in-}$")

    # 尾开关栅极
    d += elm.Line().at((5.0, 1.0)).left().to((4.2, 1.0))
    d += elm.Label().at((3.85, 1.2)).label("CLK")

    # 输出
    d += elm.Line().at((4.0, 5.6)).left().to((3.2, 5.6))
    d += elm.Label().at((2.85, 5.8)).label("OUTP")
    d += elm.Line().at((8.0, 5.6)).right().to((8.8, 5.6))
    d += elm.Label().at((9.15, 5.8)).label("OUTN")

    # 阶段标注
    d += elm.Label().at((9.0, 6.85)).label("预充")
    d += elm.Label().at((9.0, 4.65)).label("锁存")
    d += elm.Label().at((9.0, 2.55)).label("输入")
    d += elm.Label().at((6.9, 0.35)).label("尾开关")

    return save_schemdraw(d, "4.40", "strongarm-comparator", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _quantization(output_dir),
        _strongarm(output_dir),
    ]
