"""2.2 二极管：伏安特性、整流波形与钳位波形。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.2"]


def _diode_overview(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_iv, ax_rect, ax_clamp) = plt.subplots(
        1, 3, figsize=(12.6, 3.6), gridspec_kw={"width_ratios": [1.0, 1.15, 1.0]}
    )

    # (a) 伏安特性：正向指数、反向饱和与击穿
    vf = np.linspace(0.0, 0.8, 400)
    isat = 1e-12
    vt = 0.026
    i_f = isat * (np.exp(vf / vt) - 1.0) * 1e3  # mA
    vr = np.linspace(-6.0, 0.0, 400)
    i_r = -isat * 1e3 * np.ones_like(vr)
    breakdown = vr < -5.0
    i_r = np.where(breakdown, -(-vr - 5.0) * 25.0, i_r)

    ax_iv.plot(vf, i_f, color=PRIMARY)
    ax_iv.plot(vr, i_r, color=PRIMARY)
    ax_iv.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_iv.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_iv.axvline(0.5, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_iv.axvline(0.7, color=ACCENT, linestyle="--", linewidth=0.9)
    ax_iv.annotate("死区约 0.5 V", xy=(0.5, 40), xytext=(-2.4, 210),
                   fontsize=9, color=SECONDARY,
                   arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.8))
    ax_iv.annotate("导通约 0.7 V", xy=(0.7, 190), xytext=(-3.0, 288),
                   fontsize=9, color=ACCENT,
                   arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.8))
    ax_iv.annotate("反向击穿", xy=(-5.4, -35), xytext=(-5.9, 120),
                   fontsize=9, color=PRIMARY)
    ax_iv.set_xlim(-6.5, 1.55)
    ax_iv.set_ylim(-80, 320)
    ax_iv.set_xlabel("端电压 $v_D$ (V)")
    ax_iv.set_ylabel("电流 $i_D$ (mA)")
    ax_iv.set_title("(a) 伏安特性：单向导通")
    ax_iv.grid(True, linestyle="--")

    # (b) 半波与全波整流波形
    theta = np.linspace(0, 4 * np.pi, 1200)
    vin = 5.0 * np.sin(theta)
    half = np.maximum(vin, 0.0)
    full = np.abs(vin)
    ax_rect.plot(theta / np.pi, vin, color=OKABE_ITO["grey"], linestyle=":",
                 linewidth=1.0, label="输入交流")
    ax_rect.plot(theta / np.pi, half, color=PRIMARY, label="半波整流")
    ax_rect.plot(theta / np.pi, full, color=SECONDARY, label="全波/桥式")
    ax_rect.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_rect.set_xlim(0, 4)
    ax_rect.set_ylim(-5.8, 6.2)
    ax_rect.set_xlabel("相位 $\\omega t/\\pi$")
    ax_rect.set_ylabel("电压 (V)")
    ax_rect.set_title("(b) 整流：只留单向脉动")
    ax_rect.grid(True, linestyle="--")
    ax_rect.legend(loc="lower center", frameon=False, fontsize=8, ncol=3)

    # (c) 钳位：输出整体上移，最低点被钉在 0 V 附近
    vout = vin + 5.0
    ax_clamp.plot(theta / np.pi, vin, color=OKABE_ITO["grey"], linestyle=":",
                  linewidth=1.0, label="输入")
    ax_clamp.plot(theta / np.pi, vout, color=ACCENT, label="钳位输出")
    ax_clamp.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_clamp.annotate("最低点≈0 V", xy=(1.5, 0), xytext=(1.7, 1.6),
                      fontsize=9, color=ACCENT)
    ax_clamp.set_xlim(0, 4)
    ax_clamp.set_ylim(-6.2, 11.2)
    ax_clamp.set_xlabel("相位 $\\omega t/\\pi$")
    ax_clamp.set_ylabel("电压 (V)")
    ax_clamp.set_title("(c) 钳位：平移直流电平")
    ax_clamp.grid(True, linestyle="--")
    ax_clamp.legend(loc="lower right", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.2", "diode-iv-rectify-clamp", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_diode_overview(output_dir)]
