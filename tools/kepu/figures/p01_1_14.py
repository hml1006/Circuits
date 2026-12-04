"""1.14 电容：平行板结构、RC 充放电曲线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.14"]


def _structure_rc(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch

    fig, (ax_s, ax_c) = plt.subplots(1, 2, figsize=(9.4, 3.9))

    # 左：平行板电容器结构。
    ax_s.plot([0, 0], [-1.0, 1.0], color=PRIMARY, lw=5, solid_capstyle="butt")
    ax_s.plot([1.4, 1.4], [-1.0, 1.0], color=PRIMARY, lw=5, solid_capstyle="butt")
    for y in (-0.75, -0.25, 0.25, 0.75):
        ax_s.text(-0.13, y, "+", color=SECONDARY, fontsize=14, ha="center", va="center")
        ax_s.plot([1.31, 1.49], [y, y], color=PRIMARY, lw=2.2, solid_capstyle="butt")
    for y in (-0.55, 0.0, 0.55):
        ax_s.add_patch(
            FancyArrowPatch((0.12, y), (1.28, y), arrowstyle="->", color=ACCENT, lw=1.3,
                            mutation_scale=10)
        )
    ax_s.annotate(
        "",
        xy=(1.4, -1.28),
        xytext=(0.0, -1.28),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_s.text(0.7, -1.5, "间距 $d$", ha="center", fontsize=10)
    ax_s.annotate(
        "",
        xy=(-0.42, 1.0),
        xytext=(-0.42, -1.0),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_s.text(-0.52, 0.0, "极板面积\n$S$", ha="right", va="center", fontsize=10)
    ax_s.text(0.7, 1.3, "介质 $\\varepsilon_r$", ha="center", fontsize=10, color=ACCENT)
    ax_s.text(0.7, 2.02, "$C = \\varepsilon_r \\varepsilon_0 S / d$", ha="center", fontsize=13,
              color=PRIMARY)
    ax_s.set_xlim(-1.2, 2.1)
    ax_s.set_ylim(-1.7, 2.2)
    ax_s.set_aspect("equal")
    ax_s.axis("off")
    ax_s.set_title("平行板电容器：面积、间距、介质决定电容")

    # 右：RC 充放电曲线。
    x = np.linspace(0.0, 5.0, 400)
    charge = 1.0 - np.exp(-x)
    discharge = np.exp(-x)
    ax_c.plot(x, charge, color=PRIMARY, label="充电 $1-e^{-t/\\tau}$")
    ax_c.plot(x, discharge, color=SECONDARY, label="放电 $e^{-t/\\tau}$")
    ax_c.axhline(0.632, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axhline(0.368, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axvline(5.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.plot([1.0], [0.632], "o", color=PRIMARY)
    ax_c.plot([1.0], [0.368], "o", color=SECONDARY)
    ax_c.annotate("$t=\\tau$：63%", xy=(1.0, 0.632), xytext=(1.55, 0.8), fontsize=9,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_c.annotate("$t=5\\tau$：约 99%", xy=(5.0, 0.993), xytext=(2.75, 0.40), fontsize=9,
                  arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9))
    ax_c.set_xlim(0, 5.3)
    ax_c.set_ylim(-0.03, 1.16)
    ax_c.set_xlabel("时间 $t/\\tau$（$\\tau = RC$）")
    ax_c.set_ylabel("电压比例 $u_C/E$")
    ax_c.set_title("RC 充放电：先快后慢的指数过程")
    ax_c.grid(True, linestyle="--")
    ax_c.legend(loc="lower right", fontsize=9)

    fig.suptitle("电容：结构决定容量，RC 决定快慢")
    fig.tight_layout()
    return save_svg(fig, "1.14", "capacitor-structure-rc", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_structure_rc(output_dir)]
