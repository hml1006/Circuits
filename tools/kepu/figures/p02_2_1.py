"""2.1 半导体物理基础：能带与掺杂、PN 结耗尽层、载流子随温度。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.1"]


def _bands(ax):
    """三种半导体的能带、费米能级与杂质能级。"""
    columns = [
        ("本征", 0.75, None),
        ("N 型", 1.16, "donor"),
        ("P 型", 0.34, "acceptor"),
    ]
    for i, (name, ef, dopant) in enumerate(columns):
        cx = 0.55 + i * 1.05
        ax.add_patch(
            Rectangle((cx - 0.30, 0.28), 0.60, 0.92, facecolor="#EAF2F8",
                      edgecolor="none", zorder=1)
        )
        ax.plot([cx - 0.30, cx + 0.30], [0.28, 0.28], color=PRIMARY, lw=2.0)
        ax.plot([cx - 0.30, cx + 0.30], [1.20, 1.20], color=PRIMARY, lw=2.0)
        ax.plot([cx - 0.34, cx + 0.34], [ef, ef], color=SECONDARY, lw=1.2, ls="--")
        ax.text(cx + 0.36, ef, "$E_F$", color=SECONDARY, va="center", fontsize=9)

        if dopant == "donor":
            ax.plot([cx - 0.14, cx + 0.14], [1.06, 1.06], color=ACCENT, lw=1.4)
            ax.text(cx + 0.16, 1.06, "施主", color=ACCENT, va="center", fontsize=8.5)
        elif dopant == "acceptor":
            ax.plot([cx - 0.14, cx + 0.14], [0.42, 0.42], color=ACCENT, lw=1.4)
            ax.text(cx + 0.16, 0.42, "受主", color=ACCENT, va="center", fontsize=8.5)

        ax.text(cx, 0.10, name, ha="center", fontsize=10)

    ax.annotate("", xy=(0.12, 1.20), xytext=(0.12, 0.28),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.0))
    ax.text(0.16, 0.74, "$E_g$≈1.12 eV", rotation=90, va="center",
            color=OKABE_ITO["grey"], fontsize=8.5)
    ax.text(0.13, 1.26, "$E_c$", color=PRIMARY, fontsize=9)
    ax.text(0.13, 0.21, "$E_v$", color=PRIMARY, fontsize=9)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 1.45)
    ax.axis("off")
    ax.set_title("(a) 掺杂把费米能级推向导带或价带", fontsize=10)


def _pn_junction(ax):
    """PN 结空间电荷区、扩散与漂移。"""
    ax.add_patch(Rectangle((0.08, 0.22), 0.60, 0.66, facecolor="#FCE9D6",
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.68, 0.22), 0.44, 0.66, facecolor="#E3F1E9",
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.52, 0.22), 0.16, 0.66, facecolor="#E8E8E8",
                           edgecolor=OKABE_ITO["grey"], lw=0.8, zorder=1))
    ax.text(0.22, 0.94, "P 区（多空穴）", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0.90, 0.94, "N 区（多电子）", ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.60, 0.94, "耗尽层", ha="center", fontsize=8.5, color="black")

    rng = np.random.default_rng(3)
    for _ in range(9):
        x, y = 0.12 + rng.random() * 0.36, 0.30 + rng.random() * 0.50
        ax.add_patch(plt_circle(x, y, 0.026, facecolor="white",
                                edgecolor=SECONDARY, lw=1.1, zorder=3))
    for _ in range(10):
        x, y = 0.86 + rng.random() * 0.22, 0.30 + rng.random() * 0.50
        ax.plot(x, y, "o", color=PRIMARY, ms=3.8, zorder=3)

    for y in (0.42, 0.58, 0.74):
        ax.text(0.55, y, "-", ha="center", va="center", color=SECONDARY, fontsize=13)
        ax.text(0.65, y, "+", ha="center", va="center", color=PRIMARY, fontsize=12)

    ax.annotate("", xy=(1.18, 0.80), xytext=(0.40, 0.80),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax.text(0.76, 0.87, "空穴扩散", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(0.40, 0.34), xytext=(1.18, 0.34),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(0.76, 0.38, "电子扩散", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(0.50, 0.62), xytext=(0.70, 0.62),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
    ax.text(0.44, 0.66, "内建电场 $E$", ha="right", fontsize=8.5, color=ACCENT)

    ax.set_xlim(0.02, 1.30)
    ax.set_ylim(0.16, 1.02)
    ax.axis("off")
    ax.set_title("(b) 扩散留下离子，漂移与之平衡", fontsize=10)


def plt_circle(x, y, r, **kwargs):
    """小圆辅助函数（避免在模块级导入 Circle）。"""
    from matplotlib.patches import Circle

    return Circle((x, y), r, **kwargs)


def _carriers(ax):
    """N 型硅中多子、少子与本征浓度随温度变化。"""
    temp = np.linspace(250, 800, 500)
    k = 8.617e-5
    eg = 1.12
    ni300 = 1.0e10
    ni = ni300 * (temp / 300.0) ** 1.5 * np.exp(-eg / (2 * k) * (1 / temp - 1 / 300))
    nd = 1.0e16
    n = 0.5 * (nd + np.sqrt(nd**2 + 4 * ni**2))
    p = ni**2 / n

    ax.semilogy(temp, ni, color=OKABE_ITO["grey"], ls="--", label="$n_i$（本征）")
    ax.semilogy(temp, n, color=PRIMARY, label="多子 $n_n$")
    ax.semilogy(temp, p, color=SECONDARY, label="少子 $p_n$")
    ax.axvline(300, color=ACCENT, lw=0.9, ls=":")
    ax.axhline(nd, color=PRIMARY, lw=0.8, ls=":")
    ax.text(305, nd * 1.5, "$N_D=10^{16}$ cm$^{-3}$", color=PRIMARY, fontsize=8.5)
    ax.annotate("本征激发接管\n掺杂失效", xy=(710, 2e16), xytext=(520, 2e13),
                fontsize=8.5, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.9))
    ax.set_xlabel("温度 (K)")
    ax.set_ylabel("载流子浓度 (cm$^{-3}$)")
    ax.set_xlim(250, 800)
    ax.set_ylim(1e3, 1e18)
    ax.grid(True, which="both", ls="--", alpha=0.5)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("(c) 少子随温度暴涨，高温下不再“听话”", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.7))
    _bands(axes[0])
    _pn_junction(axes[1])
    _carriers(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.1", "pn-band-carrier", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_panels(output_dir)]
