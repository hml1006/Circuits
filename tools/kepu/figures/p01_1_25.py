"""1.25 二阶电路暂态：三种阻尼响应与特征根分布。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.25"]


def _responses(output_dir: Path | None):
    plt = setup_matplotlib()
    L, C = 1.0, 0.25
    w0 = 1.0 / np.sqrt(L * C)
    t = np.linspace(0, 6, 800)

    fig, (ax_t, ax_s) = plt.subplots(1, 2, figsize=(10.6, 4.3))

    cases = [
        ("过阻尼 $R=8\\,\\Omega$", 8.0, OKABE_ITO["sky_blue"]),
        ("临界阻尼 $R=4\\,\\Omega$", 4.0, ACCENT),
        ("欠阻尼 $R=0.5\\,\\Omega$", 0.5, SECONDARY),
    ]
    poles = {}
    for label, R, color in cases:
        alpha = R / (2 * L)
        disc = alpha**2 - w0**2
        if disc > 0:
            root = np.sqrt(disc)
            s1, s2 = -alpha + root, -alpha - root
            a1 = -s2 / (s1 - s2)
            a2 = s1 / (s1 - s2)
            u = a1 * np.exp(s1 * t) + a2 * np.exp(s2 * t)
            poles[label] = [s1, s2]
        elif abs(disc) < 1e-12:
            u = (1 + alpha * t) * np.exp(-alpha * t)
            poles[label] = [-alpha, -alpha]
        else:
            wd = np.sqrt(-disc)
            u = np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t))
            poles[label] = [complex(-alpha, wd), complex(-alpha, -wd)]
        ax_t.plot(t, u, color=color, label=label, lw=1.9)

    ax_t.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_t.set_xlim(0, 6)
    ax_t.set_ylim(-0.9, 1.08)
    ax_t.set_xlabel("时间 $t$ (s)")
    ax_t.set_ylabel("电容电压 $u_C$ (V)")
    ax_t.set_title("同一初值下三种阻尼的 $u_C(t)$", fontsize=11)
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper right", frameon=False, fontsize=9)

    ax_s.axhline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax_s.axvline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax_s.set_xlim(-9, 1.2)
    ax_s.set_ylim(-2.4, 2.4)
    ax_s.set_xlabel("实部 $\\sigma$ (s$^{-1}$)")
    ax_s.set_ylabel("虚部 $j\\omega$ (rad/s)")
    ax_s.set_title("特征根在复平面上的位置", fontsize=11)
    ax_s.grid(True, linestyle="--")

    colors = {
        "过阻尼 $R=8\\,\\Omega$": OKABE_ITO["sky_blue"],
        "临界阻尼 $R=4\\,\\Omega$": ACCENT,
        "欠阻尼 $R=0.5\\,\\Omega$": SECONDARY,
    }
    for label, ps in poles.items():
        color = colors[label]
        for p in ps:
            ax_s.plot([p.real], [p.imag], "x", color=color, ms=8, mew=2.2)

    ax_s.annotate("过阻尼", xy=(-0.536, 0), xytext=(-0.4, 1.25),
                  fontsize=9, color=colors["过阻尼 $R=8\\,\\Omega$"])
    ax_s.annotate("临界阻尼", xy=(-2.0, 0), xytext=(-2.3, -1.05),
                  fontsize=9, color=colors["临界阻尼 $R=4\\,\\Omega$"])
    ax_s.annotate("欠阻尼", xy=(-0.25, 1.98), xytext=(0.15, 2.12),
                  fontsize=9, color=colors["欠阻尼 $R=0.5\\,\\Omega$"])

    ax_s.add_patch(Circle((0, 0), 0.12, facecolor="black"))
    ax_s.text(0.18, -0.3, "原点", fontsize=9, color=OKABE_ITO["grey"])
    ax_s.text(-8.4, 1.9, "越靠左：衰减越快", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "1.25", "rlc-damping-poles", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_responses(output_dir)]
