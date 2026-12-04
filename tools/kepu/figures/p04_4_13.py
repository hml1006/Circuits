"""4.13 功耗分析：功耗组成与电压缩放。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.13"]

DYN = OKABE_ITO["sky_blue"]
SHORT = OKABE_ITO["orange"]
STATIC = OKABE_ITO["reddish_purple"]


def _breakdown(ax):
    labels = ["高性能\n1.2 V, 1 GHz", "低功耗\n0.9 V, 0.6 GHz"]
    dyn = [65.3, 65.3 * (0.9 / 1.2) ** 2 * 0.6]
    short = [6.8, 6.8 * (0.9 / 1.2) ** 2 * 0.6]
    static = [13.2, 13.2 * (0.9 / 1.2)]

    y = np.arange(len(labels))
    left = np.zeros(len(labels))
    for values, color, name in ((dyn, DYN, "动态"), (short, SHORT, "短路"), (static, STATIC, "静态")):
        ax.barh(y, values, left=left, color=color, edgecolor="white", height=0.45, label=name)
        left = left + np.array(values)

    for yi, total in zip(y, left):
        ax.text(total + 1.5, yi, f"合计 {total:.1f} mW", va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("功耗 (mW)")
    ax.set_xlim(0, 100)
    ax.set_title("功耗组成：按 $V^2f$ 缩放后的两档工作点", fontsize=11)
    ax.legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)
    ax.grid(True, axis="x", linestyle="--")


def _scaling(ax):
    x = np.linspace(0.5, 1.05, 400)
    ax.plot(x, x**2, color=DYN, label="动态，定频 $\\propto V^2$")
    ax.plot(x, x**3, color=PRIMARY, label="动态，频率随电压 $\\propto V^3$")
    ax.plot(x, x, color=STATIC, linestyle="--", label="漏电，近似 $\\propto V$")

    x0 = 0.75
    ax.axvline(x0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    for yv, color in ((x0**2, DYN), (x0**3, PRIMARY), (x0, STATIC)):
        ax.plot([x0], [yv], "o", color=color, markersize=4)
    ax.text(x0 + 0.01, 1.02, "0.9 V / 1.2 V", fontsize=8, color="#555555", va="top")

    ax.set_xlabel("归一化电源电压 $V_{DD}/V_{DD0}$")
    ax.set_ylabel("归一化功耗")
    ax.set_xlim(0.5, 1.05)
    ax.set_ylim(0, 1.1)
    ax.set_title("电压缩放：动态按平方/立方降，漏电近似线性", fontsize=11)
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2), gridspec_kw={"wspace": 0.28})
    _breakdown(ax1)
    _scaling(ax2)
    fig.tight_layout()

    return [save_svg(fig, "4.13", "power-breakdown-dvfs", output_dir)]
