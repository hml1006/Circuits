"""1.33 信号与系统：卷积的重叠面积与 LTI 三域框图。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.33"]


def _convolution(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    tau = np.linspace(-0.2, 3.6, 800)

    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.0), sharey=True)
    for ax, t0 in zip(axes, (0.8, 2.0)):
        x = np.where((tau > 0) & (tau < 1.0), 1.0, 0.0)
        h = np.where(tau <= t0, np.exp(-(t0 - tau)), 0.0)
        overlap = x * h

        ax.plot(tau, x, color=SECONDARY, lw=1.8, label="$x(\\tau)$")
        ax.plot(tau, h, color=PRIMARY, lw=1.8, label="$h(t-\\tau)$")
        ax.fill_between(tau, 0, overlap, color=ACCENT, alpha=0.30)
        ax.axvline(t0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
        ax.text(0.05, 1.10, f"$t={t0}$", fontsize=9, color=OKABE_ITO["grey"])
        ax.set_xlim(-0.2, 3.6)
        ax.set_ylim(0, 1.25)
        ax.set_xlabel("$\\tau$ (s)")
        ax.set_title(("（a）重叠区 0～t" if t0 < 1 else "（b）脉冲已完全进入") +
                     "：阴影面积即 $y(t)$", fontsize=10)
        ax.grid(True, ls="--", lw=0.6)

    axes[0].set_ylabel("幅度")
    axes[0].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    return save_svg(fig, "1.33", "convolution-overlap", output_dir)


def _box(ax, x, y, w, h, text, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                fc="white", ec=color, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=10, color=color)


def _arrow(ax, start, end, color=OKABE_ITO["grey"]):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=1.4, mutation_scale=12))


def _lti_block(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("LTI 系统：时域卷积，变换域相乘", fontsize=12)

    _box(ax, 0.5, 4.7, 1.6, 0.9, "$x(t)$", SECONDARY)
    _box(ax, 3.7, 4.7, 2.6, 0.9, "冲激响应 $h(t)$", PRIMARY)
    _box(ax, 7.8, 4.7, 1.6, 0.9, "$y(t)$", SECONDARY)
    _arrow(ax, (2.1, 5.15), (3.7, 5.15))
    _arrow(ax, (6.3, 5.15), (7.8, 5.15))
    ax.text(5.0, 4.15, "$y(t)=x(t)*h(t)$", ha="center", fontsize=10, color=PRIMARY)

    _box(ax, 0.5, 2.3, 2.0, 0.85, "$X(j\\omega)$", ACCENT)
    _box(ax, 3.7, 2.3, 2.6, 0.85, "$\\times\\ H(j\\omega)$", ACCENT)
    _box(ax, 7.8, 2.3, 1.6, 0.85, "$Y(j\\omega)$", ACCENT)
    _arrow(ax, (2.5, 2.72), (3.7, 2.72), ACCENT)
    _arrow(ax, (6.3, 2.72), (7.8, 2.72), ACCENT)
    ax.text(5.0, 1.85, "频域：$Y(j\\omega)=X(j\\omega)H(j\\omega)$", ha="center",
            fontsize=9.5, color=ACCENT)

    _box(ax, 0.5, 0.2, 2.0, 0.85, "$X(s)$", SECONDARY)
    _box(ax, 3.7, 0.2, 2.6, 0.85, "$\\times\\ H(s)$", SECONDARY)
    _box(ax, 7.8, 0.2, 1.6, 0.85, "$Y(s)$", SECONDARY)
    _arrow(ax, (2.5, 0.62), (3.7, 0.62), SECONDARY)
    _arrow(ax, (6.3, 0.62), (7.8, 0.62), SECONDARY)
    ax.text(5.0, 1.25, "s 域：$Y(s)=X(s)H(s)$", ha="center", fontsize=9.5,
            color=SECONDARY)

    ax.text(0.5, 3.55, "同一个系统，三种等价描述", fontsize=9,
            color=OKABE_ITO["grey"])
    fig.tight_layout()
    return save_svg(fig, "1.33", "lti-three-domains", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_convolution(output_dir), _lti_block(output_dir)]
