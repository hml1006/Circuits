"""4.31.1 PLL 环路模型与噪声：闭环框图、噪声传递高低通特性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.31.1"]

LOOP = r"""
digraph pll {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.46;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  ref [label="参考\n$\\phi_{ref}$", shape=plaintext, fillcolor="transparent", color="transparent"];
  pfd [label="PFD + CP\n$K_{PD}I_{cp}/2\\pi$"];
  lf  [label="环路滤波器\n$Z_{LF}(s)$"];
  vco [label="VCO\n$K_{VCO}/s$"];
  out [label="输出\n$\\phi_{out}$", shape=plaintext, fillcolor="transparent", color="transparent"];
  div [label="÷N\n$1/N$"];

  ref -> pfd [label="+"];
  pfd -> lf [label="误差电流"];
  lf -> vco [label="$V_{ctrl}$"];
  vco -> out;
  vco -> div [label="分频"];
  div -> pfd [label="−", style=dashed, color="#D55E00", fontcolor="#D55E00"];
}
"""


def _noise_transfer(ax):
    ratio = np.logspace(-2, 2, 800)
    h_vco = ratio / np.sqrt(1 + ratio**2)
    h_ref = 1 / np.sqrt(1 + ratio**2)

    ax.semilogx(ratio, 20 * np.log10(h_vco), color=SECONDARY, lw=2.0,
                label="VCO → 输出（高通）")
    ax.semilogx(ratio, 20 * np.log10(h_ref), color=PRIMARY, lw=2.0,
                label="参考 / PFD-CP → 输出（低通，已除以 N）")
    ax.axvline(1, color=ACCENT, ls="--", lw=1.3)
    ax.axhline(-3, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax.text(1.12, -36, "环路带宽 $\\omega_c$", fontsize=9, color=ACCENT, va="bottom")
    ax.text(0.012, -13, "参考 / PFD/CP 噪声\n低频乘 N、环路内主导",
            fontsize=8.5, color=PRIMARY)
    ax.text(6, -17, "VCO 噪声\n高频直通", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("偏移频率 $\\omega/\\omega_c$")
    ax.set_ylabel("归一化传递幅度 (dB)")
    ax.set_xlim(1e-2, 1e2)
    ax.set_ylim(-42, 3)
    ax.grid(True, which="both", ls="--")
    ax.set_title("两条互补的传递曲线：交点决定最优带宽", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    _noise_transfer(ax)
    fig.tight_layout()

    return [
        save_dot(LOOP, "4.31.1", "pll-loop-model", output_dir),
        save_svg(fig, "4.31.1", "pll-noise-transfer", output_dir),
    ]
