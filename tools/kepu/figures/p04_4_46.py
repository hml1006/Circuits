"""4.46 PA 与频综：导通角—效率曲线与小数 N 频率综合器框图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.46"]

SYNTH_DOT = r"""
digraph synth {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.15,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  ref [label="参考\nf_ref"];
  pfd [label="鉴频鉴相器\nPFD"];
  cp  [label="电荷泵\nCP"];
  lf  [label="环路滤波器\nLF"];
  vco [label="VCO"];
  out [label="本振输出\nf_out=(N+F)·f_ref", fillcolor="#E8F5EE", color="#009E73"];
  mmd [label="多模分频器\n÷N / ÷(N+1)"];
  sdm [label="ΣΔ 调制器\n小数 F", fillcolor="#FFF4E0", color="#D55E00"];

  ref -> pfd -> cp -> lf -> vco -> out;
  vco -> mmd [label="反馈"];
  mmd -> pfd;
  sdm -> mmd [label="0/1 控制", style=dashed];
}
"""


def _pa_classes(output_dir: Path | None) -> Path:
    """导通角与理论漏极效率：A/B/C 类的折中。"""
    plt = setup_matplotlib()

    half = np.linspace(1e-4, np.pi, 1200)
    eta = 0.25 * (2 * half - np.sin(2 * half)) / (
        np.sin(half) - half * np.cos(half)
    )
    conduction = np.degrees(2 * half)

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.plot(conduction, eta * 100, color=PRIMARY, linewidth=2.0)

    marks = [
        (360, "A 类 50%", (272, 64)),
        (180, "B 类 78.5%", (128, 66)),
        (90, "C 类：更高但失真", (10, 84)),
    ]
    for angle, text, text_xy in marks:
        value = np.interp(angle, conduction, eta * 100)
        ax.plot([angle], [value], "o", color=SECONDARY, markersize=6)
        ax.annotate(
            text,
            xy=(angle, value),
            xytext=text_xy,
            fontsize=9.5,
            color="#333333",
            arrowprops={"arrowstyle": "-", "color": OKABE_ITO["grey"], "lw": 0.9},
        )

    ax.axvspan(180, 360, color=OKABE_ITO["yellow"], alpha=0.22)
    ax.text(232, 45, "线性区（AB / B / A）", fontsize=9.5, color="#555555")

    ax.set_xlim(0, 370)
    ax.set_ylim(40, 102)
    ax.set_xlabel("导通角 $\\theta$ (°)")
    ax.set_ylabel("理论最大漏极效率 (%)")
    ax.set_title("PA 用导通角换效率：越窄越省电，也越失真")
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    return save_svg(fig, "4.46", "pa-conduction-efficiency", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pa_classes(output_dir),
        save_dot(SYNTH_DOT, "4.46", "fractional-n-synthesizer", output_dir),
    ]
