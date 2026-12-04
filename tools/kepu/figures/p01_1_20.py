"""1.20 磁场与磁路：磁滞回线与含气隙磁路。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.20"]


def _hysteresis(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.2, 4.6))

    hm = 400.0
    hc = 100.0
    bs = 1.45
    h0 = 120.0
    h = np.linspace(-hm, hm, 800)
    b_up = bs * np.tanh((h - hc) / h0)
    b_down = bs * np.tanh((h + hc) / h0)

    ax.fill_between(h, b_up, b_down, color=SECONDARY, alpha=0.12)
    ax.plot(h, b_up, color=PRIMARY, lw=2.0, label="H 增大（上行支）")
    ax.plot(h, b_down, color=ACCENT, lw=2.0, label="H 减小（下行支）")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)

    br = bs * np.tanh(hc / h0)
    ax.plot([0], [br], "o", color=ACCENT, ms=6)
    ax.annotate("剩磁 $B_r$", xy=(0, br), xytext=(-170, 1.35),
                fontsize=10, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax.plot([-hc], [0], "o", color=SECONDARY, ms=6)
    ax.annotate("矫顽力 $H_c$", xy=(-hc, 0), xytext=(40, -1.05),
                fontsize=10, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.plot([hm], [b_up[-1]], "o", color=PRIMARY, ms=6)
    ax.annotate("饱和 $B_s$", xy=(hm, b_up[-1]), xytext=(230, 1.3),
                fontsize=10, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.text(-380, 0.55, "回线面积 ∝\n每周期单位体积损耗", fontsize=9, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
    ax.set_xlim(-hm * 1.1, hm * 1.1)
    ax.set_ylim(-1.8, 1.8)
    ax.set_xlabel("磁场强度 $H$ (A/m)")
    ax.set_ylabel("磁感应强度 $B$ (T)")
    ax.set_title("磁滞回线：窄而高宜做铁芯，宽而胖宜做永磁")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "1.20", "hysteresis-loop", output_dir)


def _magnetic_circuit(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.8, 5.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_aspect("equal")

    core_color = OKABE_ITO["grey"]
    ax.add_patch(Rectangle((2, 1.0), 6.0, 4.5, facecolor=core_color, edgecolor="none"))
    ax.add_patch(Rectangle((3, 2.0), 4.0, 2.5, facecolor="white", edgecolor="none"))
    ax.add_patch(Rectangle((7.2, 2.5), 1.1, 1.0, facecolor="white", edgecolor="none"))

    # 线圈
    for y in np.linspace(2.0, 4.5, 6):
        ax.add_patch(Ellipse((2.35, y), 0.85, 0.32, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(0.55, 3.25, "线圈 $N$ 匝\n电流 $I$", ha="center", fontsize=10, color=SECONDARY)

    # 磁通方向
    for x in (3.4, 4.6, 5.8):
        ax.annotate("", xy=(x + 0.7, 5.0), xytext=(x, 5.0),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(4.6, 5.5, "磁通 $\\Phi$", ha="center", color=PRIMARY, fontsize=10)

    # 气隙
    ax.annotate("", xy=(9.4, 3.45), xytext=(9.4, 2.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.6))
    ax.text(9.6, 3.0, "气隙 $\\delta$", color=SECONDARY, fontsize=10)
    ax.text(9.1, 4.35, "气隙磁阻\n远大于铁芯", color=SECONDARY, fontsize=9)

    # 平均磁路长度
    ax.plot([2.5, 7.5, 7.5, 2.5, 2.5], [1.5, 1.5, 5.0, 5.0, 1.5],
            color=OKABE_ITO["orange"], lw=1.2, ls="--")
    ax.text(5.6, 1.25, "平均磁路长度 $l$", ha="center", color=OKABE_ITO["orange"], fontsize=9,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))

    ax.text(5.5, 0.15,
            "$\\Phi=\\dfrac{NI}{l/(\\mu S)+\\delta/(\\mu_0 S)}$：气隙虽短，磁阻却常占主导",
            ha="center", fontsize=10)
    ax.set_title("含气隙磁路：铁芯导磁，气隙限流", fontsize=12, pad=6)
    fig.tight_layout()
    return save_svg(fig, "1.20", "magnetic-circuit", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_hysteresis(output_dir), _magnetic_circuit(output_dir)]
