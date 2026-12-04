"""5.22 差错与链路预算：误码率瀑布曲线与链路功率预算。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.22"]


def _q(x):
    from math import erfc, sqrt

    return np.array([0.5 * erfc(v / sqrt(2)) for v in np.atleast_1d(x)])


def _ber_waterfall(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    ebn0_db = np.linspace(0, 16, 500)
    ebn0 = 10 ** (ebn0_db / 10)

    pb_bpsk = _q(np.sqrt(2 * ebn0))
    pb_16qam = (4 / 4) * (1 - 1 / 4) * _q(np.sqrt(3 * 4 / 15 * 2 * ebn0))
    pb_64qam = (4 / 6) * (1 - 1 / 8) * _q(np.sqrt(3 * 6 / 63 * 2 * ebn0))

    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    ax.semilogy(ebn0_db, pb_bpsk, color=PRIMARY, lw=2.0, label="BPSK / QPSK")
    ax.semilogy(ebn0_db, pb_16qam, color=ACCENT, lw=2.0, label="16-QAM")
    ax.semilogy(ebn0_db, pb_64qam, color=SECONDARY, lw=2.0, label="64-QAM")

    ax.axhline(1e-5, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax.text(0.4, 1.3e-5, "目标 $P_b=10^{-5}$", fontsize=9, color=OKABE_ITO["grey"])

    def crossing(pb):
        idx = np.argmin(np.abs(np.log10(pb) - np.log10(1e-5)))
        return ebn0_db[idx]

    annotations = [
        (pb_bpsk, PRIMARY, -0.45, 2.2e-5, "right"),
        (pb_16qam, ACCENT, 0.45, 1.4e-4, "left"),
        (pb_64qam, SECONDARY, -0.45, 1.6e-6, "right"),
    ]
    for pb, color, dx, ytext, ha in annotations:
        x0 = crossing(pb)
        ax.plot([x0], [1e-5], "o", ms=5, color=color)
        ax.annotate(
            "%.1f dB" % x0,
            xy=(x0, 1e-5),
            xytext=(x0 + dx, ytext),
            fontsize=8.5,
            color=color,
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color=color, lw=0.8),
        )

    ax.set_xlim(0, 16)
    ax.set_ylim(1e-8, 1)
    ax.set_xlabel("每比特信噪比 $E_b/N_0$ (dB)")
    ax.set_ylabel("误比特率 $P_b$")
    ax.set_title("AWGN 误码率瀑布：阶数越高，门限越右")
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="lower left", frameon=False, fontsize=9)

    fig.tight_layout()
    return save_svg(fig, "5.22", "ber-waterfall", output_dir)


def _link_budget(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    labels = ["发射功率", "+发射\n天线增益", "+接收\n天线增益",
              "-自由空间\n损耗", "-其他损耗", "接收功率"]
    deltas = [20, 10, 10, -100, 0]
    cumulative = [0]
    for d in deltas:
        cumulative.append(cumulative[-1] + d)

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    xs = np.arange(len(labels))
    colors = [PRIMARY, ACCENT, ACCENT, SECONDARY, OKABE_ITO["grey"], PRIMARY]

    for i, d in enumerate(deltas):
        bottom = min(cumulative[i], cumulative[i + 1])
        height = abs(d)
        ax.bar(xs[i], height, bottom=bottom, width=0.58,
               color=colors[i], alpha=0.85)
        ax.text(xs[i], bottom + height + 3,
                ("+%d" % d) if d > 0 else ("%d" % d),
                ha="center", fontsize=9)
        if i < len(deltas) - 1:
            ax.plot([xs[i] + 0.29, xs[i + 1] - 0.29],
                    [cumulative[i + 1], cumulative[i + 1]],
                    color=OKABE_ITO["grey"], lw=0.8, linestyle="--")

    ax.bar(xs[-1], 0.6, bottom=cumulative[-1], width=0.58, color=PRIMARY)
    ax.text(xs[-1], cumulative[-1] + 3, "%d dBm" % cumulative[-1],
            ha="center", fontsize=9)
    for i, v in enumerate(cumulative):
        ax.text(xs[i], v - 5, "%d" % v, ha="center", va="top",
                fontsize=8.5, color=OKABE_ITO["black"])

    ax.axhline(-85, color=SECONDARY, lw=1.3, linestyle="-.")
    ax.text(5.28, -92, "灵敏度 -85 dBm", ha="right", fontsize=9,
            color=SECONDARY)
    ax.annotate("", xy=(4.55, -85), xytext=(4.55, -60),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.4))
    ax.text(4.62, -72, "裕量\n25 dB", fontsize=9, color=ACCENT, va="center")

    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(-110, 55)
    ax.set_ylabel("功率 (dBm)")
    ax.set_title("链路预算：各项增益/损耗逐级相加，余量要覆盖衰落")
    ax.grid(True, axis="y", linestyle="--")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)

    fig.tight_layout()
    return save_svg(fig, "5.22", "link-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _ber_waterfall(output_dir),
        _link_budget(output_dir),
    ]
