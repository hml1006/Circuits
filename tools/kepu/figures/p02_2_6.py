"""2.6 频率响应：波特图与密勒效应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.6"]


def _bode(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    f = np.logspace(0, 7, 1200)
    fl, fh = 20.0, 1e5
    gain_mid = 40.0
    mag = gain_mid + 20 * np.log10(f / fl) - 20 * np.log10(np.sqrt(1 + (f / fl) ** 2))
    mag -= 20 * np.log10(np.sqrt(1 + (f / fh) ** 2))
    phase = np.degrees(np.arctan(fl / f) - np.arctan(f / fh))

    fig, (ax_m, ax_p) = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True,
                                     gridspec_kw={"height_ratios": [1.35, 1]})

    ax_m.semilogx(f, mag, color=PRIMARY, label="实际幅频")
    ax_m.axhline(gain_mid - 3, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_m.axvline(fl, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_m.axvline(fh, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_m.annotate("下限 $f_L$", xy=(fl, 5), xytext=(22, 5),
                  fontsize=9, color=SECONDARY)
    ax_m.annotate("上限 $f_H$（主极点）", xy=(fh, 12), xytext=(1.3e5, 12),
                  fontsize=9, color=SECONDARY)
    ax_m.annotate("中频区\n$A_{vm}$=40 dB", xy=(1e3, gain_mid), xytext=(1.2e3, 20),
                  fontsize=9, color=PRIMARY)
    ax_m.annotate("-20 dB/十倍频", xy=(2e2, 18), xytext=(2.4e2, 30),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_m.annotate("-20 dB/十倍频", xy=(4e5, 10), xytext=(4.8e5, 28),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_m.set_ylim(-10, 48)
    ax_m.set_ylabel("增益 (dB)")
    ax_m.set_title("共射放大器波特图：中频平坦，两端各有一个极点")
    ax_m.grid(True, which="both", linestyle="--")
    ax_m.legend(loc="lower center", frameon=False, fontsize=8)

    ax_p.semilogx(f, phase, color=ACCENT)
    ax_p.axvline(fl, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_p.axvline(fh, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_p.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_p.axhline(45, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax_p.axhline(-45, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax_p.annotate("$f_L$ 处约 +45°", xy=(fl, 45), xytext=(22, 72),
                  fontsize=8.5, color=ACCENT)
    ax_p.annotate("$f_H$ 处约 -45°", xy=(fh, -45), xytext=(1.3e5, -72),
                  fontsize=8.5, color=ACCENT)
    ax_p.set_xlim(1, 1e7)
    ax_p.set_ylim(-100, 100)
    ax_p.set_xlabel("频率 $f$ (Hz)")
    ax_p.set_ylabel("相位 (°)")
    ax_p.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.6", "bode-poles", output_dir)


def _miller(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_c, ax_f) = plt.subplots(1, 2, figsize=(10.6, 3.8))

    gain = np.linspace(0, 100, 400)
    cbc = 2.0
    cin = cbc * (1 + gain)
    ax_c.plot(gain, cin, color=PRIMARY)
    ax_c.plot([50], [cbc * 51], "o", color=SECONDARY)
    ax_c.annotate("$|A_v|$=50\n$C_{in}$≈102 pF", xy=(50, 102), xytext=(18, 135),
                  fontsize=9, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax_c.axhline(cbc, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_c.annotate("$C_{b'c}$=2 pF（未放大）", xy=(2, cbc), xytext=(4, 18),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_c.set_xlim(0, 100)
    ax_c.set_ylim(0, 220)
    ax_c.set_xlabel("电压增益 $|A_v|$")
    ax_c.set_ylabel("等效输入电容 $C_{in}$ (pF)")
    ax_c.set_title("(a) 密勒效应：$C_{in}=C_{b'c}(1+|A_v|)$")
    ax_c.grid(True, linestyle="--")

    rs = 1.0  # kΩ
    fh_mhz = 1e3 / (2 * np.pi * rs * cin)  # pF·kΩ -> MHz
    ax_f.semilogy(gain, fh_mhz, color=ACCENT)
    for g, color in ((10, OKABE_ITO["grey"]), (50, SECONDARY), (100, PRIMARY)):
        cin_g = cbc * (1 + g)
        fh_g = 1e3 / (2 * np.pi * rs * cin_g)
        ax_f.plot([g], [fh_g], "o", color=color, markersize=5)
        ax_f.plot([g], [fh_g], "o", color=color, markersize=5)
        if g == 100:
            ax_f.annotate(f"{g}倍 → {fh_g:.1f} MHz", xy=(g, fh_g),
                          xytext=(g - 3, fh_g * 1.6), fontsize=8, color=color,
                          ha="right")
        else:
            ax_f.annotate(f"{g}倍 → {fh_g:.1f} MHz", xy=(g, fh_g),
                          xytext=(g + 3, fh_g * 1.18), fontsize=8, color=color)
    ax_f.set_xlim(0, 100)
    ax_f.set_ylim(0.5, 120)
    ax_f.set_xlabel("电压增益 $|A_v|$")
    ax_f.set_ylabel("上限频率 $f_H$ (MHz)")
    ax_f.set_title("(b) 增益越高，主极点越低\n（$R_s$=1 kΩ）")
    ax_f.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.6", "miller-effect", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_bode(output_dir), _miller(output_dir)]
