"""1.29 拉普拉斯变换：s 平面极点分布与 RC 阶跃响应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.29"]


def _s_plane(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(6.0, 4.8))

    ax.axvspan(-4.2, 0, color=ACCENT, alpha=0.07)
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)

    ax.scatter([-2.0, -3.0], [0.0, 0.0], marker="x", s=90, lw=2.2,
               color=PRIMARY, label="负实极点：单调衰减", zorder=3)
    ax.scatter([-1.0, -1.0], [2.0, -2.0], marker="x", s=90, lw=2.2,
               color=ACCENT, label="左半共轭极点：衰减振荡", zorder=3)
    ax.scatter([0.8, 0.8], [1.5, -1.5], marker="x", s=90, lw=2.2,
               color=SECONDARY, label="右半极点：发散", zorder=3)

    ax.annotate("$s=-2$", xy=(-2.0, 0.0), xytext=(-2.15, 0.35), fontsize=9,
                color=PRIMARY)
    ax.annotate("$s=-3$", xy=(-3.0, 0.0), xytext=(-3.35, 0.35), fontsize=9,
                color=PRIMARY)
    ax.annotate("$-1\\pm j2$", xy=(-1.0, 2.0), xytext=(-2.65, 1.45), fontsize=9,
                color=ACCENT,
                arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.7))
    ax.annotate("$0.8\\pm j1.5$", xy=(0.8, 1.5), xytext=(0.95, 1.95), fontsize=9,
                color=SECONDARY)

    ax.text(-3.9, 2.65, "左半平面：响应随时间衰减", fontsize=9, color=ACCENT)
    ax.text(0.15, 2.65, "右半平面：响应发散", fontsize=9, color=SECONDARY)
    ax.set_xlim(-4.2, 2.2)
    ax.set_ylim(-3.0, 3.0)
    ax.set_xlabel("实部 $\\sigma$ (s$^{-1}$)")
    ax.set_ylabel("虚部 $j\\omega$ (s$^{-1}$)")
    ax.set_title("s 平面：极点位置决定响应形态")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="lower left", fontsize=8, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.29", "laplace-splane", output_dir)


def _rc_step(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    tau = 1.0  # ms
    t = np.linspace(0.0, 5.0, 500)
    u = 1.0 - np.exp(-t / tau)

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.plot(t, u, color=PRIMARY, lw=2.2, label="$u_C/V_{in}=1-e^{-t/\\tau}$")
    ax.axhline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.axhline(0.632, color=SECONDARY, ls="--", lw=1.0)
    ax.axvline(tau, color=SECONDARY, ls="--", lw=1.0)
    ax.plot([tau], [0.632], "o", color=SECONDARY, ms=5)
    ax.annotate("$t=\\tau$：63.2%", xy=(tau, 0.632), xytext=(1.45, 0.52),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("$t=5\\tau$：99.3%", xy=(5.0, 0.993), xytext=(3.0, 0.80),
                fontsize=9, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.9))

    ax.text(0.15, 0.10, "极点 $s=-1/\\tau=-1000\\,\\mathrm{s^{-1}}$",
            fontsize=9, color=PRIMARY)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("时间 $t$ (ms)")
    ax.set_ylabel("$u_C/V_{in}$")
    ax.set_title("RC 一阶电路阶跃响应（$\\tau=RC=1$ ms）")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "1.29", "rc-step-pole", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_s_plane(output_dir), _rc_step(output_dir)]
