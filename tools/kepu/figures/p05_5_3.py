"""5.3 Z 变换：零极点/收敛域与逆 Z 变换。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.3"]


def _unit_circle(ax):
    ax.add_patch(Circle((0, 0), 1.0, fill=False, ls="--", lw=1.1,
                        edgecolor=OKABE_ITO["grey"]))
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.6)


def _pole_zero(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.3))

    configs = [
        dict(title="因果稳定：$|z|>0.6$",
             poles=[0.6], zeros=[], roc=("out", 0.6), color=PRIMARY),
        dict(title="不稳定：$|z|>2$（含极点 1、2）",
             poles=[1.0, 2.0], zeros=[0.0], roc=("out", 2.0), color=SECONDARY),
        dict(title="双边序列：圆环 $0.4<|z|<1.6$",
             poles=[0.4, 1.6], zeros=[], roc=("ann", 0.4, 1.6), color=ACCENT),
    ]

    for ax, cfg in zip(axes, configs):
        _unit_circle(ax)
        if cfg["roc"][0] == "out":
            r = cfg["roc"][1]
            ax.add_patch(Circle((0, 0), 2.45, facecolor=cfg["color"], alpha=0.14, lw=0))
            ax.add_patch(Circle((0, 0), r, facecolor="white", lw=1.2,
                                edgecolor=cfg["color"], zorder=3))
        else:
            r1, r2 = cfg["roc"][1], cfg["roc"][2]
            ax.add_patch(Circle((0, 0), r2, facecolor=cfg["color"], alpha=0.14, lw=0))
            ax.add_patch(Circle((0, 0), r1, facecolor="white", lw=1.2,
                                edgecolor=cfg["color"], zorder=3))
            ax.add_patch(Circle((0, 0), r2, fill=False, lw=1.2,
                                edgecolor=cfg["color"], zorder=3))

        for p in cfg["poles"]:
            ax.plot([p], [0], "x", ms=10, mew=2.2, color=SECONDARY, zorder=5)
        for z in cfg["zeros"]:
            ax.plot([z], [0], "o", ms=8, mfc="white", mew=1.8,
                    color=PRIMARY, zorder=5)

        ax.set_xlim(-2.55, 2.55)
        ax.set_ylim(-2.3, 2.3)
        ax.set_aspect("equal")
        ax.set_xlabel("实部")
        ax.set_ylabel("虚部")
        ax.set_title(cfg["title"], fontsize=10.5)
        ax.grid(True, linestyle="--", alpha=0.5)

    axes[0].text(0.02, -1.55, "ROC 含单位圆\n→ 频率响应存在", fontsize=8.5,
                 color=PRIMARY)
    axes[1].text(0.02, -1.55, "ROC 不含单位圆\n→ 系统不稳定", fontsize=8.5,
                 color=SECONDARY)
    axes[2].text(-2.45, 2.05, "圆环内不含极点\n→ 双边序列", fontsize=8.5,
                 color=ACCENT, ha="left", va="top")

    fig.suptitle("零极点图与收敛域：$\\times$ 极点，$\\circ$ 零点，虚线为单位圆", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "5.3", "pole-zero-roc", output_dir)


def _inverse_z(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    n = np.arange(0, 6)
    term1 = -np.ones_like(n, dtype=float)
    term2 = 2.0 ** n
    total = term2 + term1

    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.plot(n, term1, "s--", color=OKABE_ITO["grey"], ms=4.5,
            lw=1.2, label="第一项 $-u[n]$")
    ax.plot(n, term2, "^--", color=ACCENT, ms=4.5,
            lw=1.2, label="第二项 $2^n u[n]$")
    markerline, stemlines, _ = ax.stem(n, total, basefmt=" ")
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    stemlines.set_linewidth(1.8)
    ax.plot([], [], "o-", color=PRIMARY, label="合成 $x[n]=(2^n-1)u[n]$")

    for i in n:
        ax.text(i, total[i] + 0.9, "%d" % total[i], ha="center", fontsize=9)

    ax.set_xlim(-0.4, 5.6)
    ax.set_ylim(-2.0, 33)
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("幅度")
    ax.set_title("逆 Z 变换：$\\dfrac{X(z)}{z}=\\dfrac{-1}{z-1}+\\dfrac{1}{z-2}$，ROC $|z|>2$")
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.text(2.1, 24, "两项都取右边序列，相加得 $2^n-1$",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.3", "inverse-z", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_pole_zero(output_dir), _inverse_z(output_dir)]
