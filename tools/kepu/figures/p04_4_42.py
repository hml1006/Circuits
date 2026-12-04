"""4.42 ΣΔ ADC 与 DAC：噪声整形曲线与分段电流舵 DAC 架构。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.42"]

DAC_DOT = r"""
digraph dac {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  code  [label="12 位码字\nD[11:0]"];
  split [label="分段译码", fillcolor="#FFF4E0", color="#D55E00"];
  therm [label="高 6 位\n温度计译码"];
  bin   [label="低 6 位\n二进制"];
  tcell [label="63 个单位电流源\n+ 差分开关"];
  bcell [label="二进制加权电流源\n1,2,4,…,32 I_u"];
  out   [label="差分电流输出\nI_out / I_outB", fillcolor="#E8F5EE", color="#009E73"];

  code -> split;
  split -> therm -> tcell -> out;
  split -> bin -> bcell -> out;
}
"""


def _noise_shaping(output_dir: Path | None) -> Path:
    """一、二、三阶 NTF 的幅频：低频挖坑，高频堆山。"""
    plt = setup_matplotlib()

    osr = 64
    f = np.logspace(-4, np.log10(0.5), 1200)
    fig, ax = plt.subplots(figsize=(7.0, 4.4))

    colors = [PRIMARY, SECONDARY, ACCENT]
    for order, color in zip((1, 2, 3), colors):
        ntf_db = 20 * order * np.log10(2 * np.sin(np.pi * f))
        ax.plot(f, ntf_db, color=color, label=f"{order} 阶 NTF")

    f_b = 1 / (2 * osr)
    ax.axvspan(1e-4, f_b, color=OKABE_ITO["yellow"], alpha=0.35)
    ax.axvline(f_b, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.text(f_b * 1.1, -57, "信号带边界\n$f_B=f_s/128$", fontsize=9, color="#555555")
    ax.text(1.2e-3, -20, "带内：阶数越高，坑越深", fontsize=9.5, color="#333333")
    ax.text(0.04, 13, "带外：噪声被抬高\n再交给抽取滤波器", fontsize=9.5, color="#333333")

    ax.set_xscale("log")
    ax.set_xlim(1e-4, 0.5)
    ax.set_ylim(-60, 25)
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("$|NTF|$ (dB)")
    ax.set_title("ΣΔ 噪声整形：把量化噪声从低频搬到高频")
    ax.grid(True, which="both", linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "4.42", "sigma-delta-noise-shaping", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _noise_shaping(output_dir),
        save_dot(DAC_DOT, "4.42", "current-steering-dac", output_dir),
    ]
