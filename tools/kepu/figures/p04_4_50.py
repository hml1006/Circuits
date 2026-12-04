"""4.50 MEMS 执行器与谐振器：梳齿驱动与机械-电学等效。"""

from pathlib import Path

from matplotlib.patches import Rectangle

from common import FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["4.50"]


def _comb_drive(output_dir: Path | None) -> Path:
    """梳齿执行器俯视图：固定齿与可动齿交错，侧向力与位移无关。"""
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")

    fixed_color = PRIMARY
    moving_color = OKABE_ITO["orange"]

    ax.add_patch(Rectangle((0.5, 1.0), 0.35, 4.0, facecolor=fixed_color, edgecolor="none"))
    for y in (1.3, 1.9, 2.5, 3.1, 3.7, 4.3):
        ax.add_patch(Rectangle((0.85, y), 4.35, 0.16, facecolor=fixed_color, edgecolor="none"))

    ax.add_patch(Rectangle((7.8, 1.0), 0.35, 4.0, facecolor=moving_color, edgecolor="none"))
    for y in (1.6, 2.2, 2.8, 3.4, 4.0):
        ax.add_patch(Rectangle((3.7, y), 4.1, 0.16, facecolor=moving_color, edgecolor="none"))

    ax.annotate(
        "", xy=(9.4, 3.0), xytext=(8.3, 3.0),
        arrowprops={"arrowstyle": "-|>", "color": SECONDARY, "lw": 1.8},
    )
    ax.text(9.5, 3.05, "$F_l$", fontsize=11, color=SECONDARY, va="center")

    ax.annotate(
        "", xy=(6.3, 2.2), xytext=(6.3, 2.5),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(6.4, 2.35, "间隙 $g$", fontsize=9.5, color="#555555", va="center")

    ax.annotate(
        "", xy=(8.15, 0.65), xytext=(8.55, 0.65),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(8.6, 0.55, "位移 $x$", fontsize=9.5, color="#555555")

    ax.text(0.35, 5.3, "固定梳齿（接锚点）", fontsize=10, color=fixed_color)
    ax.text(6.6, 5.3, "可动梳齿（弹簧悬挂）", fontsize=10, color=moving_color)
    ax.text(3.0, 0.35, "$N$ 对梳齿，$F_l=N\\varepsilon_0 hV^2/g$，与 $x$ 无关",
            fontsize=10, color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.50", "comb-drive", output_dir)


def _resonator_equivalent(output_dir: Path | None) -> Path:
    """MEMS 谐振器的机械量到 LCR 串联等效映射。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=9)
    d = schemdraw.Drawing()
    d.config(unit=1.0)

    d += elm.Label().at((7.0, 4.3)).label("机械量 → 电学量")
    d += elm.Dot(open=True).at((1.0, 1.0))
    d += elm.Label().at((1.55, 0.6)).label("端口 1")
    d += elm.Line().at((1.0, 1.0)).right().length(1.0)
    d += elm.Resistor().right()
    d += elm.Inductor().right()
    d += elm.Capacitor().right()
    d += elm.Line().right().length(1.0)
    d += elm.Dot(open=True).label("端口 2", loc="right")

    d += elm.Label().at((3.5, 1.55)).label("$R_m \\leftrightarrow c$")
    d += elm.Label().at((6.5, 1.55)).label("$L_m \\leftrightarrow m$")
    d += elm.Label().at((9.5, 1.55)).label("$C_m \\leftrightarrow k$")

    d += elm.Label().at((7.0, 3.5)).label(
        "$f_0=\\dfrac{1}{2\\pi\\sqrt{L_mC_m}}=\\dfrac{1}{2\\pi}\\sqrt{\\dfrac{k}{m}}$"
    )
    d += elm.Label().at((7.0, 2.7)).label(
        "$Q=\\dfrac{1}{R_m}\\sqrt{\\dfrac{L_m}{C_m}}=\\dfrac{\\sqrt{km}}{c}$"
    )

    return save_schemdraw(d, "4.50", "resonator-equivalent", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _comb_drive(output_dir),
        _resonator_equivalent(output_dir),
    ]
