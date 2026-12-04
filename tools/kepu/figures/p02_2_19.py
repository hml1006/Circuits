"""2.19 S 参数：二端口信号流图与回波损耗-驻波比曲线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.19"]


def _flow(output_dir: Path | None) -> Path:
    dot = """
digraph sflow {
  rankdir=TB;
  graph [bgcolor="transparent", pad="0.25", nodesep="2.2", ranksep="1.2"];
  node [shape=circle, style=filled, fillcolor="#eaf2fb", color="#0072B2", fontsize=13, width=0.7];
  edge [color="#333333", fontsize=12];
  label="二端口 S 参数流图";
  labelloc="t";
  fontsize=15;

  a1 [label="a₁"];
  a2 [label="a₂"];
  b1 [label="b₁"];
  b2 [label="b₂"];

  { rank=same; a1; a2; }
  { rank=same; b1; b2; }

  a1 -> b1 [label="S₁₁"];
  a1 -> b2 [label="S₂₁"];
  a2 -> b1 [label="S₁₂"];
  a2 -> b2 [label="S₂₂"];
  b2 -> a2 [label="ΓL", style=dashed, color="#D55E00"];
}
"""
    return save_dot(dot, "2.19", "s-parameter-flow", output_dir)


def _return_loss(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    vswr = np.linspace(1.02, 10, 600)
    gamma = (vswr - 1) / (vswr + 1)
    rl = -20 * np.log10(gamma)

    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.fill_between(vswr, 10, 40, color=ACCENT, alpha=0.10)
    ax.semilogx(vswr, rl, color=PRIMARY)
    ax.axhline(10, color=SECONDARY, linestyle="--", linewidth=1.0)

    ax.plot([2], [9.54], "o", color=SECONDARY, markersize=6)
    ax.annotate(
        "VSWR=2\n$|S_{11}|=1/3$\nRL≈9.5 dB",
        xy=(2, 9.54),
        xytext=(2.5, 17),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.text(1.08, 30, "合格区：RL > 10 dB", fontsize=9, color=ACCENT)

    ax.set_xlim(1, 10)
    ax.set_ylim(0, 40)
    ax.set_xticks([1, 1.5, 2, 3, 5, 10])
    ax.set_xticklabels(["1", "1.5", "2", "3", "5", "10"])
    ax.set_xlabel("电压驻波比 VSWR")
    ax.set_ylabel("回波损耗 RL (dB)")
    ax.set_title("驻波比越大，回波损耗越小，反射越严重")
    ax.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.19", "s-return-loss", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_flow(output_dir), _return_loss(output_dir)]
