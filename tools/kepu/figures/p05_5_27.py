"""5.27 根轨迹法：二阶系统闭环极点随增益移动。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.27"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    K = np.linspace(0.0, 40.0, 1600)
    disc = 4.0 - K + 0j
    root = np.sqrt(disc)
    s1 = -2.0 + root
    s2 = -2.0 - root

    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(-2, color=ACCENT, lw=1.0, linestyle="--", alpha=0.8)

    ax.plot(s1.real, s1.imag, color=PRIMARY, lw=2.0, label="分支 1（$s_1$）")
    ax.plot(s2.real, s2.imag, color=SECONDARY, lw=2.0, label="分支 2（$s_2$）")

    # 开环极点
    for p in (0.0, -4.0):
        ax.plot(p, 0, "x", color=OKABE_ITO["black"], ms=11, mew=2.2, zorder=5)
    ax.annotate("开环极点 $p=0$", xy=(0, 0), xytext=(-1.4, 0.85),
                fontsize=9.5, arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.annotate("开环极点 $p=-4$", xy=(-4, 0), xytext=(-4.9, 0.85),
                fontsize=9.5, arrowprops=dict(arrowstyle="->", lw=0.9))

    # 分离点与会合方向
    ax.plot(-2, 0, "o", color=ACCENT, ms=8, zorder=6)
    ax.annotate("分离点 $s=-2$（$K=4$）", xy=(-2, 0), xytext=(-1.75, 1.35),
                fontsize=9.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.1))

    # 增益增大方向
    ax.annotate("", xy=(-2, 2.35), xytext=(-2, 1.55),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(-1.85, 2.55, "$K\\uparrow$", color=PRIMARY, fontsize=10)
    ax.annotate("", xy=(0, 0.35), xytext=(-0.55, 0.12),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.4))
    ax.annotate("", xy=(-4, 0.35), xytext=(-3.45, 0.12),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))

    ax.set_xlim(-5.2, 1.0)
    ax.set_ylim(-3.4, 3.4)
    ax.set_xlabel("实部 $\\sigma$")
    ax.set_ylabel("虚部 $j\\omega$")
    ax.set_title("二阶系统 $G=K/(s(s+4))$ 的根轨迹\n两极点相向而行，在 $-2$ 分离后沿垂线上升",
                 fontsize=11.5)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()

    return [save_svg(fig, "5.27", "root-locus-gain", output_dir)]
