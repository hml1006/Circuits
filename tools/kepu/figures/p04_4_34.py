"""4.34 电源管理 IC（一）：LDO 反馈环、PSRR 与负载瞬态。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.34"]

LOOP_DOT = r"""
digraph ldo {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  vin  [label="VIN"];
  mp   [label="调整管 Mp\nPMOS"];
  vout [label="VOUT\n给负载"];
  div  [label="反馈分压\nR1 / R2", fillcolor="#FFF4E0", color="#D55E00"];
  ea   [label="误差放大器\nEA"];
  vref [label="VREF", fillcolor="#E8F5EE", color="#009E73"];

  vin -> mp [label="I_LOAD"];
  mp -> vout;
  vout -> div [label="VOUT"];
  div -> ea [label="VFB"];
  vref -> ea;
  ea -> mp [label="栅极驱动", style=dashed, constraint=false, color="#D55E00",
            fontcolor="#D55E00"];
}
"""


def _psrr(ax):
    freq = np.logspace(1, 7, 800)
    psrr_lf = 64.0
    f_ea = 30e3
    loop = psrr_lf - 20 * np.log10(np.sqrt(1 + (freq / f_ea) ** 2))
    floor = 20.0
    psrr = np.maximum(loop, floor)

    ax.semilogx(freq, psrr, color=PRIMARY, linewidth=2.2, label="环路 + 馈通")
    ax.axhline(floor, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.1)
    ax.text(15, floor + 2.8, "CGD 馈通地板 ≈ 20 dB", fontsize=8.5,
            color=OKABE_ITO["grey"],
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})
    ax.axvline(1e3, color=ACCENT, linestyle=":", linewidth=1.0)
    ax.text(1.2e3, 55, "1 kHz\n≈ 64 dB", fontsize=8.5, color=ACCENT)
    ax.axvline(1e6, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.text(1.2e6, 45, "1 MHz\n约 30 dB", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("PSRR (dB)")
    ax.set_ylim(0, 70)
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("低频靠环路增益，高频靠低 CGD 与去耦", fontsize=10)


def _load_step(ax):
    t_us = np.linspace(0, 8, 1200)
    t0 = 1.0

    for label, amp, f_bw, color in (
        ("1 μF / 0.5 Ω", 0.130, 200e3, SECONDARY),
        ("4.7 μF / 0.1 Ω", 0.027, 500e3, ACCENT),
    ):
        tau = np.maximum(t_us * 1e-6 - t0 * 1e-6, 0.0)
        wn = 2 * np.pi * f_bw
        zeta = 0.7
        wd = wn * np.sqrt(1 - zeta ** 2)
        shape = np.exp(-zeta * wn * tau) * np.sin(wd * tau)
        shape /= np.max(shape) if np.max(shape) > 0 else 1.0
        vout = 1.2 - amp * shape
        vout[t_us < t0] = 1.2
        ax.plot(t_us, vout, color=color, linewidth=2.0, label=label)

    ax.axvline(t0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.annotate(
        "",
        xy=(1.55, 1.07),
        xytext=(1.55, 1.2),
        arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1},
    )
    ax.text(1.62, 1.13, "≈130 mV", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("时间 (μs)")
    ax.set_ylabel("VOUT (V)")
    ax.set_ylim(1.04, 1.22)
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"size": 9})
    ax.set_title("0.1 A 负载阶跃：ESR 与电容共同决定尖峰", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 4.5), gridspec_kw={"wspace": 0.28}
    )
    _psrr(ax1)
    _load_step(ax2)
    fig.tight_layout()

    return [
        save_dot(LOOP_DOT, "4.34", "ldo-feedback-loop", output_dir),
        save_svg(fig, "4.34", "ldo-psrr-transient", output_dir),
    ]
