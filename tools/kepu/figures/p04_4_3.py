"""4.3 CMOS 器件物理：NMOS 剖面与输出特性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.3"]

COLORS = [OKABE_ITO["sky_blue"], ACCENT, PRIMARY, SECONDARY]


def _rect(x, y, w, h, face, edge, alpha=1.0):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=0.9, alpha=alpha)


def _cross_section(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.2, 5.0)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.5, 0.5, 9.0, 2.2, "#e6e6e6", "#555555"))
    ax.add_patch(_rect(1.2, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(6.3, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(2.7, 2.2, 3.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(2.7, 2.3, 3.6, 0.85, "#b07aa1", "#5b3a5b"))
    ax.plot([2.7, 6.3], [2.27, 2.27], color=SECONDARY, linestyle="--", linewidth=1.4)
    ax.annotate("沟道", xy=(4.5, 2.22), xytext=(4.5, 0.95), ha="center", fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))

    for x in (1.95, 6.15):
        ax.add_patch(_rect(x - 0.09, 2.3, 0.18, 0.7, "#333333", "#111111"))
    for x in (1.95, 6.15, 4.5):
        ax.plot([x, x], [3.0, 4.1], color="#333333", linewidth=1.2)
    ax.text(1.95, 4.22, "S", ha="center", fontsize=11)
    ax.text(4.5, 4.22, "G", ha="center", fontsize=11)
    ax.text(6.15, 4.22, "D", ha="center", fontsize=11)
    ax.plot([0.8, 0.8], [0.5, -0.5], color="#333333", linewidth=1.2)
    ax.text(0.8, -0.72, "B", ha="center", fontsize=11)

    ax.annotate("", xy=(2.7, 3.55), xytext=(6.3, 3.55),
                arrowprops=dict(arrowstyle="<->", color="#666666", lw=1.0))
    ax.text(4.5, 3.66, "沟道长度 L", ha="center", fontsize=9, color="#444444")
    ax.text(8.2, 1.30, "P 型衬底", ha="center", fontsize=9, color="#444444")
    ax.text(1.95, 1.75, "N+ 源", ha="center", fontsize=8, color="#2f5f4b")
    ax.text(7.05, 1.75, "N+ 漏", ha="center", fontsize=8, color="#2f5f4b")
    ax.set_title("NMOS 剖面：栅压把表面翻型成 N 沟道", fontsize=11)


def _output_curves(ax):
    vth = 0.4
    kn = 1.0e-3
    lam = 0.05
    vds = np.linspace(0, 1.5, 600)
    for vgs, color in zip((0.8, 1.0, 1.2, 1.4), COLORS):
        vov = vgs - vth
        ids = np.where(
            vds < vov,
            kn * (vov * vds - 0.5 * vds**2),
            0.5 * kn * vov**2 * (1 + lam * (vds - vov)),
        )
        ax.plot(vds, ids * 1e3, color=color, label=f"$V_{{GS}}$={vgs:.1f} V")
        ax.plot([vov], [0.5 * kn * vov**2 * 1e3], "o", color=color, markersize=4)

    boundary_v = np.linspace(0.4, 1.0, 100)
    boundary_i = 0.5 * kn * boundary_v**2 * 1e3
    ax.plot(boundary_v, boundary_i, color=OKABE_ITO["grey"], linestyle="--",
            linewidth=1.1, label="$V_{DS}=V_{GS}-V_{TH}$")

    ax.axvspan(0, 0.4, color=OKABE_ITO["grey"], alpha=0.10)
    ax.text(0.18, 0.32, "截止", ha="center", fontsize=9)
    ax.text(0.16, 0.50, "线性区", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8))
    ax.text(0.98, 0.30, "饱和区", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8))
    ax.set_xlabel("漏源电压 $V_{DS}$ (V)")
    ax.set_ylabel("漏极电流 $I_{DS}$ (mA)")
    ax.set_title("输出特性：以 $V_{DS}=V_{GS}-V_{TH}$ 分界", fontsize=11)
    ax.set_xlim(0, 1.5)
    ax.set_ylim(0, 0.62)
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.4), gridspec_kw={"wspace": 0.28})
    _cross_section(ax1)
    _output_curves(ax2)
    fig.tight_layout()

    return [save_svg(fig, "4.3", "mosfet-cross-iv", output_dir)]
