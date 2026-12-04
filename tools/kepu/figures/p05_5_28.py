"""5.28 频域分析法：Bode 图上的穿越频率与相位/幅值裕度。"""

from pathlib import Path

import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.28"]


def _response(w: np.ndarray, k: float = 1.0) -> np.ndarray:
    s = 1j * w
    return k / (s * (s + 1.0) * (0.2 * s + 1.0))


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    w = np.logspace(-2, 2, 4000)
    G = _response(w)
    mag_db = 20 * np.log10(np.abs(G))
    phase = np.degrees(np.unwrap(np.angle(G)))

    # 幅值穿越频率（0 dB）
    idx_gc = int(np.argmin(np.abs(mag_db)))
    w_gc = w[idx_gc]
    pm = 180 + phase[idx_gc]
    # 相位穿越频率（-180°）
    idx_pc = int(np.argmin(np.abs(phase + 180)))
    w_pc = w[idx_pc]
    gm = -mag_db[idx_pc]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 6.0), sharex=True)

    ax1.semilogx(w, mag_db, color=PRIMARY, lw=2.0)
    ax1.axhline(0, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax1.axvline(w_gc, color=SECONDARY, lw=1.1, linestyle=":")
    ax1.axvline(w_pc, color=ACCENT, lw=1.1, linestyle="-.")
    ax1.plot(w_gc, 0, "o", color=SECONDARY, ms=7, zorder=5)
    ax1.annotate("幅值穿越 $\\omega_{gc}$", xy=(w_gc, 0), xytext=(w_gc * 1.6, 12),
                 fontsize=9.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.annotate("$\\mathrm{GM}\\approx%.0f$ dB" % gm, xy=(w_pc, mag_db[idx_pc]),
                 xytext=(w_pc * 0.16, -22), fontsize=9.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_ylim(-60, 40)
    ax1.set_title("Bode 图：幅值穿越点定 PM，相位穿越点定 GM")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)

    ax2.semilogx(w, phase, color=PRIMARY, lw=2.0)
    ax2.axhline(-180, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax2.axvline(w_gc, color=SECONDARY, lw=1.1, linestyle=":")
    ax2.axvline(w_pc, color=ACCENT, lw=1.1, linestyle="-.")
    ax2.plot(w_gc, phase[idx_gc], "o", color=SECONDARY, ms=7, zorder=5)
    ax2.annotate("", xy=(w_gc, -180), xytext=(w_gc, phase[idx_gc]),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax2.text(w_gc * 1.35, -118,
             "PM $\\approx%.0f^\\circ$" % pm, fontsize=9.5, color=SECONDARY)
    ax2.plot(w_pc, -180, "o", color=ACCENT, ms=7, zorder=5)
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.set_ylabel("相位 (°)")
    ax2.set_ylim(-270, -60)
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)

    for ax in (ax1, ax2):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())

    fig.tight_layout()
    return [save_svg(fig, "5.28", "bode-margins", output_dir)]
