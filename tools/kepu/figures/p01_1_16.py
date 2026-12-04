"""1.16 交流电：峰值与有效值、R/L/C 的电流相位。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.16"]


def _rms_phasor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Arc, FancyArrowPatch

    fig, (ax_w, ax_p) = plt.subplots(1, 2, figsize=(9.4, 3.9))

    # 左：220 V 市电的峰值、有效值与平均值。
    f = 50.0
    t_ms = np.linspace(0.0, 40.0, 1200)
    peak = 311.0
    wave = peak * np.sin(2 * np.pi * f * t_ms * 1e-3)
    ax_w.plot(t_ms, wave, color=PRIMARY, label="$u(t)=311\\sin\\omega t$")
    ax_w.axhline(peak, color=SECONDARY, ls="--", lw=1.2)
    ax_w.axhline(-peak, color=SECONDARY, ls="--", lw=1.2)
    ax_w.axhline(220.0, color=ACCENT, ls="--", lw=1.2)
    ax_w.axhline(-220.0, color=ACCENT, ls="--", lw=1.2)
    ax_w.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_w.text(41.0, peak, "峰值 311 V", color=SECONDARY, va="center", fontsize=9,
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
    ax_w.text(41.0, 220.0, "有效值 220 V", color=ACCENT, va="center", fontsize=9,
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
    ax_w.fill_between(t_ms, -220.0, 220.0, color=ACCENT, alpha=0.07)
    ax_w.set_xlim(0, 68)
    ax_w.set_ylim(-380, 380)
    ax_w.set_xlabel("时间 $t$ (ms)")
    ax_w.set_ylabel("电压 $u$ (V)")
    ax_w.set_title("220 V 市电：峰值 311 V，有效值 220 V")
    ax_w.grid(True, linestyle="--")
    ax_w.legend(loc="lower right", fontsize=9)

    # 右：同一电压相量下，R/L/C 电流的相位。
    ax_p.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_p.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_p.add_patch(FancyArrowPatch((0, 0), (1.0, 0), arrowstyle="->", color=PRIMARY, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.72, 0), arrowstyle="->", color=ACCENT, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.0, -0.72), arrowstyle="->", color=SECONDARY, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.0, 0.72), arrowstyle="->", color=OKABE_ITO["orange"],
                                   lw=2.0, mutation_scale=13))
    ax_p.add_patch(Arc((0, 0), 0.62, 0.62, theta1=-90, theta2=0, color=SECONDARY, lw=1.0))
    ax_p.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=90, color=OKABE_ITO["orange"], lw=1.0))
    ax_p.text(1.04, 0.14, "$U$", color=PRIMARY, fontsize=12)
    ax_p.text(0.42, -0.16, "$I_R$（同相）", color=ACCENT, fontsize=9)
    ax_p.text(0.10, -0.92, "$I_L$（滞后 90°）", color=SECONDARY, fontsize=9)
    ax_p.text(0.10, 0.86, "$I_C$（超前 90°）", color=OKABE_ITO["orange"], fontsize=9)
    ax_p.set_xlim(-0.25, 1.3)
    ax_p.set_ylim(-1.05, 1.05)
    ax_p.set_aspect("equal")
    ax_p.set_xlabel("实轴（与电压同相）")
    ax_p.set_ylabel("虚轴（正交分量）")
    ax_p.set_title("同一电压下：电感电流滞后，电容电流超前")
    ax_p.grid(True, linestyle="--")

    fig.suptitle("交流电的两种读法：波形上的有效值，相量图上的相位")
    fig.tight_layout()
    return save_svg(fig, "1.16", "ac-rms-phasor", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_rms_phasor(output_dir)]
