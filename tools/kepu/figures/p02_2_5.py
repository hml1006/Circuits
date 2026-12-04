"""2.5 多级放大：级联框图与增益/带宽分配。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.5"]


def _cascade_block(output_dir: Path | None) -> Path:
    dot = r"""
digraph cascade {
  rankdir=LR;
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded", color="#0072B2", fontcolor="#000000", fontsize=11];
  edge [color="#555555", arrowsize=0.8];

  输入 [label="输入\nvi", shape=plaintext, fontcolor="#0072B2"];
  级1 [label="第一级\n共射\nAv1=-58.2\n(-35.3 dB)"];
  级2 [label="第二级\n共射\nAv2=-76.6\n(-37.7 dB)"];
  输入 -> 级1 [label=" Ri=1.97 kΩ"];
  级1 -> 级2 [label=" Ri2=1.97 kΩ\n作为前级负载"];
  级2 -> 输出 [label=" Ro=4.7 kΩ"];
  输出 [label="输出\nAv=4458\n(73 dB)", shape=plaintext, fontcolor="#D55E00"];
}
"""
    return save_dot(dot, "2.5", "cascade-block", output_dir)


def _gain_bandwidth(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_bar, ax_bw) = plt.subplots(
        1, 2, figsize=(11.0, 3.8), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    labels = ["第一级", "第二级", "总增益"]
    values = [35.3, 37.7, 73.0]
    colors = [PRIMARY, SECONDARY, ACCENT]
    bars = ax_bar.bar(labels, values, color=colors, width=0.55)
    for bar, value in zip(bars, values):
        ax_bar.text(bar.get_x() + bar.get_width() / 2, value + 1.5,
                    f"{value:.1f} dB", ha="center", va="bottom", fontsize=9)
    ax_bar.set_ylim(0, 84)
    ax_bar.set_ylabel("电压增益 (dB)")
    ax_bar.set_title("(a) 分贝相加：35.3+37.7≈73 dB")
    ax_bar.grid(True, axis="y", linestyle="--")

    f_ratio = np.logspace(-1, 2, 500)
    single = 1.0 / np.sqrt(1.0 + f_ratio ** 2)
    for n, color, style in ((2, SECONDARY, "-"), (3, ACCENT, "--")):
        fh_total = np.sqrt(2.0 ** (1.0 / n) - 1.0)
        total = (1.0 / np.sqrt(1.0 + (f_ratio / fh_total) ** 2)) ** n
        ax_bw.plot(f_ratio, 20 * np.log10(total), color=color,
                   linestyle=style, label=f"{n} 级级联")
    ax_bw.plot(f_ratio, 20 * np.log10(single), color=PRIMARY, label="单级")
    ax_bw.axhline(-3, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_bw.annotate("单级 -3 dB", xy=(1.0, -3), xytext=(1.15, -1.0),
                   fontsize=8.5, color=PRIMARY)
    ax_bw.annotate("两级 -3 dB\n0.64$f_H$", xy=(0.64, -3), xytext=(0.08, -11),
                   fontsize=8.5, color=SECONDARY,
                   arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.8))
    ax_bw.set_xscale("log")
    ax_bw.set_xlim(0.1, 100)
    ax_bw.set_ylim(-32, 3)
    ax_bw.set_xlabel("频率 $f/f_H$")
    ax_bw.set_ylabel("归一化增益 (dB)")
    ax_bw.set_title("(b) 级数越多，总带宽越窄")
    ax_bw.grid(True, which="both", linestyle="--")
    ax_bw.legend(loc="lower left", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.5", "gain-bandwidth", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_cascade_block(output_dir), _gain_bandwidth(output_dir)]
