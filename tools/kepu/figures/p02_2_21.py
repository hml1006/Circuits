"""2.21 晶闸管：SCR 伏安特性与触发角对输出直流电压的影响。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.21"]


def _characteristics(output_dir: Path | None) -> Path:
    """左：SCR 伏安特性；右：触发角对单相可控整流输出平均值的影响。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3))

    # ---- 左：伏安特性 ----
    ax.plot([-3.4, 0], [-0.05, -0.05], color=OKABE_ITO["grey"], linewidth=1.2)
    ax.plot([-3.4, -3.55], [-0.05, -1.6], color=OKABE_ITO["grey"], linewidth=1.2)
    ax.plot([0, 2.55], [0.03, 0.10], color=PRIMARY, linewidth=1.4)
    ax.plot([2.55, 1.15, 1.05, 1.1, 1.3], [0.10, 0.35, 1.4, 4.5, 8.5],
            color=SECONDARY, linewidth=1.6)
    ax.plot([0, 1.05, 0.95], [0.03, 0.35, 2.0], color=ACCENT,
            linestyle="--", linewidth=1.2)

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)

    ax.annotate("正向转折 $V_{BO}$", xy=(2.55, 0.10), xytext=(1.55, 5.4),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))
    ax.annotate("门极触发后\n提前转折", xy=(0.98, 1.8), xytext=(-0.2, 5.2),
                fontsize=8.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.annotate("导通区\n约 1–2 V", xy=(1.2, 6.0), xytext=(1.9, 8.2),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("维持电流 $I_H$", xy=(1.1, 0.7), xytext=(1.9, 2.3),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("反向阻断", xy=(-2.2, -0.05), xytext=(-2.85, -2.6),
                fontsize=8.5, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9))
    ax.text(-3.4, -0.45, "$V_{RRM}$", fontsize=8.5, color=OKABE_ITO["grey"])

    ax.set_xlim(-3.8, 3.2)
    ax.set_ylim(-3.2, 10)
    ax.set_xlabel("阳极电压 $V_{AK}$ (V)")
    ax.set_ylabel("阳极电流 $I_A$ (A)")
    ax.set_title("(a) 伏安特性：导通后门极失控制")
    ax.grid(True, linestyle="--")

    # ---- 右：触发角 ----
    alpha = np.linspace(0, np.pi, 400)
    half = (1 + np.cos(alpha)) / (2 * np.pi)
    full = (1 + np.cos(alpha)) / np.pi

    ax2.plot(np.degrees(alpha), full, color=PRIMARY, label="单相全波（电阻负载）")
    ax2.plot(np.degrees(alpha), half, color=SECONDARY, label="单相半波（电阻负载）")
    ax2.axvline(90, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)
    ax2.plot([90], [0.318], "o", color=PRIMARY, markersize=6)
    ax2.plot([90], [0.159], "o", color=SECONDARY, markersize=6)
    ax2.annotate("$\\alpha=90°$\n全波 0.318$V_m$", xy=(90, 0.318), xytext=(105, 0.47),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))

    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 0.7)
    ax2.set_xlabel("触发延迟角 $\\alpha$ (°)")
    ax2.set_ylabel("$V_{dc}/V_m$")
    ax2.set_title("(b) 触发越晚，输出直流越低")
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return save_svg(fig, "2.21", "scr-iv-trigger", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_characteristics(output_dir)]
