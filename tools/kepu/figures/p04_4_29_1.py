"""4.29.1 运放频率补偿：密勒等效模型、极点分裂与相位裕度。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.29.1"]


def _amp(ax, x, y, w, h, label, color=PRIMARY, flip=False):
    from matplotlib.patches import Polygon

    if flip:
        tri = [(x, y), (x + w, y + h / 2), (x, y + h)]
    else:
        tri = [(x, y), (x + w, y + h / 2), (x, y + h)]
    ax.add_patch(Polygon(tri, closed=True, facecolor="#EAF2F8", edgecolor=color, linewidth=1.4))
    ax.text(x + w * 0.35, y + h / 2, label, ha="center", va="center", fontsize=10)


def _cap(ax, x, y, label, color=SECONDARY, horizontal=True):
    if horizontal:
        ax.plot([x - 0.28, x - 0.28], [y - 0.32, y + 0.32], color=color, lw=2.2)
        ax.plot([x + 0.28, x + 0.28], [y - 0.32, y + 0.32], color=color, lw=2.2)
        ax.text(x, y + 0.5, label, ha="center", va="bottom", fontsize=10, color=color)
    else:
        ax.plot([x - 0.32, x + 0.32], [y + 0.28, y + 0.28], color=color, lw=2.2)
        ax.plot([x - 0.32, x + 0.32], [y - 0.28, y - 0.28], color=color, lw=2.2)
        ax.text(x + 0.45, y, label, ha="left", va="center", fontsize=10, color=color)


def _miller_model(ax):
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.plot([0.3, 1.1], [3.0, 3.0], color="#333333", lw=1.4)
    ax.text(0.3, 3.25, "$V_{in}$", fontsize=10)
    _amp(ax, 1.1, 2.2, 1.5, 1.6, "$A_{v1}$")
    ax.plot([2.6, 4.6], [3.0, 3.0], color="#333333", lw=1.4)
    ax.plot([4.6], [3.0], "o", color=PRIMARY, ms=4)
    ax.text(4.35, 3.25, "X", fontsize=10, color=PRIMARY)

    ax.plot([4.6, 4.6], [3.0, 1.55], color="#333333", lw=1.2)
    ax.plot([4.25, 4.95], [1.55, 1.55], color="#333333", lw=2.2)
    ax.plot([4.25, 4.95], [1.3, 1.3], color="#333333", lw=2.2)
    ax.plot([4.6, 4.6], [1.3, 0.85], color="#333333", lw=1.2)
    ax.plot([4.15, 5.05], [0.85, 0.85], color="#333333", lw=1.8)

    ax.plot([4.6, 5.4], [3.0, 3.0], color="#333333", lw=1.4)
    _amp(ax, 5.4, 2.2, 1.7, 1.6, "$-A_{v2}$", flip=True)
    ax.plot([7.1, 8.1], [3.0, 3.0], color="#333333", lw=1.4)
    ax.plot([8.1], [3.0], "o", color=SECONDARY, ms=4)
    ax.plot([8.1, 9.0], [3.0, 3.0], color="#333333", lw=1.4)
    ax.text(9.05, 3.0, "$V_{out}$", fontsize=10, va="center")

    ax.annotate("", xy=(8.1, 4.75), xytext=(4.6, 4.75),
                arrowprops={"arrowstyle": "-", "color": SECONDARY, "lw": 1.6})
    ax.plot([4.6, 4.6], [3.0, 4.75], color=SECONDARY, lw=1.6)
    ax.plot([8.1, 8.1], [3.0, 4.75], color=SECONDARY, lw=1.6)
    _cap(ax, 6.35, 4.75, "$C_C$")

    ax.text(5.0, 5.55, "$C_{Miller}=C_C(1+A_{v2})\\approx C_C A_{v2}$",
            fontsize=10, color=SECONDARY)
    ax.text(4.35, 0.45, "$R_1\\parallel C_1$", fontsize=9, color="#333333")
    ax.set_title("两级运放的小信号模型：Cc 跨接在第二级输入与输出之间", fontsize=10)


def _pm_curve(ax):
    ratio = np.logspace(-0.5, 1.2, 500)
    pm = 90 - np.degrees(np.arctan(1 / ratio))
    ax.semilogx(ratio, pm, color=PRIMARY, lw=2.0)
    ax.axhline(60, color=ACCENT, ls="--", lw=1.2)
    ax.axvline(2.2, color=SECONDARY, ls=":", lw=1.3)
    pm22 = 90 - np.degrees(np.arctan(1 / 2.2))
    ax.plot([2.2], [pm22], "o", color=SECONDARY)
    ax.annotate(f"$2.2\\,GBW$\n$PM\\approx{pm22:.0f}^\\circ$",
                xy=(2.2, pm22), xytext=(0.42, 36), fontsize=9, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.text(0.42, 62, "60° 下限", fontsize=9, color=ACCENT, va="bottom")
    ax.set_xlabel("$|p_2|/GBW$")
    ax.set_ylabel("相位裕度 (°)")
    ax.set_ylim(0, 95)
    ax.set_xlim(0.3, 15)
    ax.grid(True, which="both", ls="--")
    ax.set_title("非主极点越远，相位裕度越接近 90°", fontsize=10)


def _pole_splitting(ax_mag, ax_ph):
    freq = np.logspace(1, 9, 1200)

    f_p1_u, f_p2_u, a0 = 1e3, 1e6, 1e5
    f_p1_c, f_p2_c = 1e2, 22e6

    def resp(fp1, fp2):
        s = 1j * freq
        return a0 / ((1 + s / (2 * np.pi * fp1)) * (1 + s / (2 * np.pi * fp2)))

    hu, hc = resp(f_p1_u, f_p2_u), resp(f_p1_c, f_p2_c)

    ax_mag.loglog(freq, np.abs(hu), color=SECONDARY, ls="--", lw=1.6, label="未补偿")
    ax_mag.loglog(freq, np.abs(hc), color=PRIMARY, lw=1.9, label="密勒补偿后")
    ax_mag.axhline(1, color=OKABE_ITO["grey"], lw=1.0)
    ax_mag.axvline(1e7, color=ACCENT, ls=":", lw=1.2)
    ax_mag.text(1.1e7, 1.6e3, "GBW≈10 MHz", fontsize=9, color=ACCENT)
    ax_mag.set_ylabel("开环增益 (V/V)")
    ax_mag.set_ylim(1e-1, 3e5)
    ax_mag.legend(loc="lower left", frameon=False, prop={"family": FONT_FAMILY, "size": 9})
    ax_mag.grid(True, which="both", ls="--")
    ax_mag.set_title("极点分裂：主极点左移、非主极点右移", fontsize=11)

    ax_ph.semilogx(freq, np.angle(hu, deg=True), color=SECONDARY, ls="--", lw=1.6)
    ax_ph.semilogx(freq, np.angle(hc, deg=True), color=PRIMARY, lw=1.9)
    ax_ph.axhline(-180, color=OKABE_ITO["grey"], lw=1.0)
    ax_ph.axvline(1e7, color=ACCENT, ls=":", lw=1.2)
    pm = 180 + np.angle(resp(f_p1_c, f_p2_c)[np.argmin(np.abs(freq - 1e7))], deg=True)
    ax_ph.annotate(f"PM≈{pm:.0f}°", xy=(1e7, np.angle(resp(f_p1_c, f_p2_c)[np.argmin(np.abs(freq - 1e7))], deg=True)),
                   xytext=(2.0e7, -150), fontsize=9, color=ACCENT,
                   arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax_ph.set_ylabel("相位 (°)")
    ax_ph.set_xlabel("频率 (Hz)")
    ax_ph.set_ylim(-190, 0)
    ax_ph.grid(True, which="both", ls="--")


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.8),
                                    gridspec_kw={"wspace": 0.24, "width_ratios": [1.25, 1.0]})
    _miller_model(ax1)
    _pm_curve(ax2)
    fig1.tight_layout()

    fig2, (ax_mag, ax_ph) = plt.subplots(2, 1, figsize=(7.0, 5.6), sharex=True,
                                         gridspec_kw={"hspace": 0.16})
    _pole_splitting(ax_mag, ax_ph)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.29.1", "miller-two-stage", output_dir),
        save_svg(fig2, "4.29.1", "miller-pole-splitting", output_dir),
    ]
