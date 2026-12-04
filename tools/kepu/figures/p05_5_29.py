"""5.29 校正与综合：超前/滞后校正前后的 Bode 形态。"""

from pathlib import Path

import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.29"]


def _bode(ax_mag, ax_phase, w, H, color, label, ls="-", lw=2.0):
    mag = 20 * np.log10(np.abs(H))
    phase = np.degrees(np.unwrap(np.angle(H)))
    ax_mag.semilogx(w, mag, color=color, lw=lw, linestyle=ls, label=label)
    ax_phase.semilogx(w, phase, color=color, lw=lw, linestyle=ls)
    return mag, phase


def _plain_log(*axes):
    for ax in axes:
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())


def _lead_compare(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    w = np.logspace(-2, 2, 4000)
    s = 1j * w

    G0 = 2.0 / (s * (s + 1.0))
    Gc = (1 + 2 * s) / (1 + 0.5 * s)          # 零点 0.5，极点 2
    G1 = G0 * Gc

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.8), sharex=True)
    m0, p0 = _bode(ax1, ax2, w, G0, OKABE_ITO["grey"], "校正前 $G_0$", "--", 1.8)
    m1, p1 = _bode(ax1, ax2, w, G1, PRIMARY, "超前校正后 $G_cG_0$")

    i0 = int(np.argmin(np.abs(m0)))
    i1 = int(np.argmin(np.abs(m1)))
    pm0 = 180 + p0[i0]
    pm1 = 180 + p1[i1]

    ax1.axhline(0, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax1.plot(w[i0], 0, "o", color=OKABE_ITO["grey"], ms=6)
    ax1.plot(w[i1], 0, "o", color=PRIMARY, ms=6)
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_title("超前校正：零点先把相位顶起来，穿越频率略右移")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)
    ax1.legend(loc="lower left", frameon=False)

    ax2.axhline(-180, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax2.annotate("", xy=(w[i1], -180), xytext=(w[i1], p1[i1]),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax2.text(0.012, -112, "PM：$%.0f^\\circ\\rightarrow%.0f^\\circ$" % (pm0, pm1),
             fontsize=10, color=SECONDARY)
    ax2.set_ylabel("相位 (°)")
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)
    _plain_log(ax1, ax2)
    fig.tight_layout()

    return save_svg(fig, "5.29", "lead-bode-before-after", output_dir)


def _lead_lag_shape(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    w = np.logspace(-2, 2, 4000)
    s = 1j * w

    lead = (1 + 2 * s) / (1 + 0.5 * s)        # α=4
    lag = (1 + 5 * s) / (1 + 25 * s)          # 高频衰减 1/5

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True)
    ml, pl = _bode(ax1, ax2, w, lead, SECONDARY, "超前网络：相位抬升")
    mg, pg = _bode(ax1, ax2, w, lag, PRIMARY, "滞后网络：低频增益不变、高频压低")

    ax1.axhline(0, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax1.axhline(-20 * np.log10(5), color=OKABE_ITO["grey"], lw=0.9, linestyle=":")
    ax1.text(2.0, -20 * np.log10(5) + 1.5, "滞后高频衰减 $-14$ dB", fontsize=9,
             color=PRIMARY)
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_title("两类校正网络的形态：超前补相位，滞后压高频幅值")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)
    ax1.legend(loc="upper left", frameon=False)

    ax2.axhline(0, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax2.set_ylabel("相位 (°)")
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)
    _plain_log(ax1, ax2)
    fig.tight_layout()

    return save_svg(fig, "5.29", "lead-lag-shape", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _lead_compare(output_dir),
        _lead_lag_shape(output_dir),
    ]
