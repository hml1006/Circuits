"""5.16 数字基带传输：升余弦脉冲的无 ISI 抽样与眼图。"""

from pathlib import Path

import numpy as np

from common import (
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.16"]


def _rc_pulse(t, alpha, ts=1.0):
    t = np.asarray(t, dtype=float)
    den = 1.0 - (2.0 * alpha * t / ts) ** 2
    num = np.sinc(t / ts) * np.cos(np.pi * alpha * t / ts)
    out = np.empty_like(t)
    mask = np.abs(den) > 1e-6
    out[mask] = num[mask] / den[mask]
    out[~mask] = np.pi / 4.0 * np.sinc(1.0 / (2.0 * alpha))
    return out


def _isi_eye(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.8))

    ax = axes[0]
    ts = 1.0
    alpha = 0.35
    t = np.linspace(-3.0, 3.0, 1600)
    for shift, color, label in [(-1, OKABE_ITO["grey"], "$a_{n-1}$"),
                                (0, PRIMARY, "$a_n$"),
                                (1, OKABE_ITO["grey"], "$a_{n+1}$")]:
        ax.plot(t, _rc_pulse(t - shift, alpha, ts), color=color,
                linewidth=1.6, label=label)
    ax.axvline(0, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.plot([0], [_rc_pulse(np.array([0.0]), alpha, ts)[0]], "o",
            color=SECONDARY, markersize=6)
    ax.plot([0, 0], [0, 0], "o", color=SECONDARY, markersize=6)
    ax.annotate("当前码元抽样点", xy=(0, 1.0), xytext=(0.35, 1.25),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY))
    ax.annotate("相邻脉冲在此恰好过零\n→ 无码间串扰",
                xy=(-0.98, 0.02), xytext=(-2.9, -0.55), fontsize=9,
                color=OKABE_ITO["blue"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["blue"]))
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-0.75, 1.45)
    ax.set_xlabel("时间（单位：$T_s$）")
    ax.set_ylabel("幅度")
    ax.set_title("升余弦脉冲：在 $kT_s$ 抽样时邻码为零")
    ax.legend(frameon=False, loc="lower right", ncol=3)
    ax.grid(True, linestyle="--")

    ax = axes[1]
    rng = np.random.default_rng(3)
    os = 16
    nsym = 320
    sym = rng.choice([-1.0, 1.0], size=nsym)
    up = np.zeros(nsym * os)
    up[::os] = sym
    k = np.arange(-4 * os, 4 * os + 1)
    h = _rc_pulse(k / os, alpha, ts=1.0)
    y = np.convolve(up, h, mode="same")
    y = y + rng.normal(0, 0.10, size=y.size)

    seg = np.arange(-os, os + 1)
    xx = seg / os
    for center in range(6 * os, (nsym - 6) * os, 3 * os):
        ax.plot(xx, y[center + seg], color=PRIMARY, linewidth=0.7,
                alpha=0.22)
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.axvline(0, color=SECONDARY, linewidth=0.9, linestyle="--")
    ax.annotate("", xy=(0, 0.78), xytext=(0, -0.78),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY,
                                linewidth=1.2))
    ax.text(0.06, 0.0, "眼高\n（噪声裕量）", fontsize=9, color=SECONDARY,
            va="center")
    ax.annotate("", xy=(-0.55, 1.15), xytext=(0.55, 1.15),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["blue"]))
    ax.text(0.0, 1.22, "眼宽（定时裕量）", ha="center", fontsize=9,
            color=OKABE_ITO["blue"])
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1.45, 1.45)
    ax.set_xlabel("时间（单位：$T_s$）")
    ax.set_ylabel("抽样值")
    ax.set_title("眼图：多段波形叠加，张开越大越抗噪")
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.16", "isi-eyediagram", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_isi_eye(output_dir)]
