"""4.37 存储器：SRAM 阵列/灵敏放大器与读访问时序。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=8.5):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _array(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")

    _rect(ax, 1.5, 7.15, 6.2, 0.6, "预充电路（BL/BLB → VDD）", color="#FFF4E0",
          edge="#D55E00", fontsize=9)

    for x in (2.3, 3.7, 5.5, 6.9):
        ax.plot([x, x], [7.15, 1.4], color=PRIMARY, linewidth=1.4)
    ax.text(2.3, 6.98, "BL", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(3.7, 6.98, "BLB", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(5.5, 6.98, "BL", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(6.9, 6.98, "BLB", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})

    for y in (5.4, 3.4):
        ax.plot([0.5, 8.3], [y, y], color=SECONDARY, linewidth=1.6)
    ax.text(0.35, 5.4, "WL0", fontsize=9, color=SECONDARY, ha="right", va="center")
    ax.text(0.35, 3.4, "WL1", fontsize=9, color=SECONDARY, ha="right", va="center")

    for y in (5.4, 3.4):
        for x in (3.0, 6.2):
            _rect(ax, x - 1.0, y - 0.6, 2.0, 1.2, "6T\n单元", color="#EAF2F8",
                  edge="#0072B2", fontsize=8.5)

    _rect(ax, 1.5, 0.35, 3.0, 0.8, "灵敏放大器 SA", color="#E8F5EE", edge="#009E73",
          fontsize=9)
    ax.annotate("", xy=(2.3, 1.15), xytext=(2.3, 1.4),
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})
    ax.annotate("", xy=(3.7, 1.15), xytext=(3.7, 1.4),
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})
    ax.annotate("", xy=(5.1, 0.75), xytext=(4.5, 0.75),
                arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.4})
    ax.text(4.55, 0.9, "Dout", fontsize=9, va="bottom")

    _rect(ax, 5.5, 0.35, 3.5, 0.8, "列选择 / 写驱动", color="#EAF2F8", edge="#0072B2",
          fontsize=8.5)
    for x in (5.5, 6.9):
        ax.annotate("", xy=(x, 1.15), xytext=(x, 1.4),
                    arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})

    ax.text(4.8, 7.95, "SRAM 阵列：字线点名、位线传差分、SA 锁存", fontsize=10,
            ha="center")
    ax.text(0.4, 1.0, "行译码\n选 WL", fontsize=8.5, color="#555555")


def _timing(axs):
    t = np.linspace(0, 6, 1200)
    t_wl, t_sa, t_out = 1.0, 3.0, 3.3

    pre = np.where(t < t_wl, 1.0, 0.0)
    wl = np.where((t >= t_wl) & (t < 5.0), 1.0, 0.0)
    bl = np.where(t < t_wl, 1.0, 1.0 - 0.15 * np.clip((t - t_wl) / 1.0, 0, 1))
    blb = np.ones_like(t)
    sae = np.where((t >= t_sa) & (t < 4.0), 1.0, 0.0)
    dout = np.where(t >= t_out, 1.0, 0.0)

    axs[0].step(t, pre, where="post", color=PRIMARY)
    axs[0].set_ylabel("预充")
    axs[0].set_ylim(-0.1, 1.3)

    axs[1].step(t, wl, where="post", color=SECONDARY)
    axs[1].set_ylabel("WL")
    axs[1].set_ylim(-0.1, 1.3)

    axs[2].plot(t, blb, color=PRIMARY, linewidth=1.6, label="BLB")
    axs[2].plot(t, bl, color=SECONDARY, linewidth=1.6, label="BL")
    axs[2].set_ylabel("位线 (V)")
    axs[2].set_ylim(0.8, 1.05)
    axs[2].set_yticks([0.85, 0.95, 1.0])
    axs[2].set_yticklabels(["0.85", "0.95", "1.0"])
    axs[2].legend(loc="lower left", frameon=False, prop={"size": 8})
    axs[2].annotate(
        "",
        xy=(t_sa + 0.35, 0.85),
        xytext=(t_sa + 0.35, 1.0),
        arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.0},
    )
    axs[2].text(t_sa + 0.45, 0.89, "ΔVBL≈150 mV", fontsize=8, color=ACCENT)

    axs[3].step(t, sae, where="post", color=ACCENT)
    axs[3].set_ylabel("SAE")
    axs[3].set_ylim(-0.1, 1.3)

    axs[4].step(t, dout, where="post", color=OKABE_ITO["orange"])
    axs[4].set_ylabel("Dout")
    axs[4].set_ylim(-0.1, 1.3)
    axs[4].set_xlabel("时间 (ns)")

    for ax in (axs[0], axs[1], axs[3], axs[4]):
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["0", "1"])
        for x in (t_wl, t_sa, 4.0, 5.0):
            ax.axvline(x, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    axs[2].grid(True, linestyle="--", alpha=0.6)
    for x in (t_wl, t_sa, 4.0, 5.0):
        axs[2].axvline(x, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)

    axs[1].text(t_wl + 0.05, 1.12, "$t_{WL}$", fontsize=8, color="#555555")
    axs[2].text(t_wl + 0.8, 0.90, "$t_{dev}$", fontsize=8, color="#555555")
    axs[3].text(t_sa + 0.05, 1.12, "$t_{SA}$", fontsize=8, color="#555555")
    axs[4].text(t_out + 0.05, 1.12, "$t_{out}$", fontsize=8, color="#555555")
    axs[0].set_xlim(0, 6)
    axs[0].set_title("SRAM 读访问时序：预充→字线→位线建立→灵敏放大→输出", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1, ax = plt.subplots(figsize=(8.6, 6.2))
    _array(ax)
    fig1.tight_layout()

    fig2, axs = plt.subplots(
        5, 1, figsize=(8.2, 6.4), sharex=True,
        gridspec_kw={"hspace": 0.12},
    )
    _timing(axs)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.37", "sram-array-sa", output_dir),
        save_svg(fig2, "4.37", "sram-timing", output_dir),
    ]
