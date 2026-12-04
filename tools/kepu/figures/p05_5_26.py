"""5.26 时域分析：一阶与二阶阶跃响应及性能指标。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.26"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.8))

    # (a) 一阶系统
    T = 1.0
    t = np.linspace(0, 5.5, 800)
    y1 = 1 - np.exp(-t / T)
    ax1.plot(t, y1, color=PRIMARY, lw=2.0)
    ax1.axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    ax1.axhline(0.632, color=SECONDARY, lw=0.8, linestyle=":")
    ax1.axvline(T, color=SECONDARY, lw=1.0, linestyle=":")
    ax1.plot([T], [0.632], "o", color=SECONDARY, ms=6)
    ax1.annotate("$t=T$：到达 63.2%", xy=(T, 0.632), xytext=(1.45, 0.36),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.axvspan(3 * T, 5 * T, color=ACCENT, alpha=0.12)
    ax1.text(4.0, 0.20, "$3T\\sim5T$\n进入稳态", ha="center", fontsize=9,
             color=ACCENT)
    ax1.set_xlim(0, 5.5)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("时间 $t$（以 $T$ 计）")
    ax1.set_ylabel("输出 $y(t)$")
    ax1.set_title("一阶系统：单调逼近，无超调")
    ax1.grid(True, linestyle="--")

    # (b) 二阶系统
    zeta, wn = 0.35, 2.0
    wd = wn * np.sqrt(1 - zeta**2)
    beta = np.arccos(zeta)
    t = np.linspace(0, 6, 1600)
    y2 = 1 - np.exp(-zeta * wn * t) / np.sqrt(1 - zeta**2) * np.sin(wd * t + beta)
    tp = np.pi / wd
    mp = np.exp(-np.pi * zeta / np.sqrt(1 - zeta**2))
    ts = 4 / (zeta * wn)

    ax2.plot(t, y2, color=PRIMARY, lw=2.0)
    ax2.axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    ax2.axhspan(0.98, 1.02, color=ACCENT, alpha=0.14)
    ax2.axvline(tp, color=SECONDARY, lw=1.0, linestyle=":")
    ax2.axvline(ts, color=ACCENT, lw=1.2, linestyle="-.")
    ax2.plot([tp], [1 + mp], "o", color=SECONDARY, ms=6)
    ax2.annotate("峰值时间 $t_p$", xy=(tp, 1 + mp), xytext=(tp + 0.35, 1.42),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.annotate("超调 $M_p$", xy=(tp, 1 + mp / 2), xytext=(tp + 0.6, 1.18),
                 fontsize=9, color=SECONDARY)
    ax2.annotate("调节时间 $t_s$（2% 带）", xy=(ts, 0.55), xytext=(3.05, 0.38),
                 fontsize=9, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 1.62)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("二阶系统（$\\zeta=0.35$）：快，但有超调")
    ax2.grid(True, linestyle="--")

    fig.tight_layout()
    return [save_svg(fig, "5.26", "step-response-metrics", output_dir)]
