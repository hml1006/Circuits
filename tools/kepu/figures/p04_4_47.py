"""4.47 RFIC 发射机与版图：发射链路与版图分区。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.47"]

DOT = r"""
digraph tx {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.36;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7];

  dac [label="DAC\n数字→模拟", fillcolor="#FFF4E0", color="#D55E00"];
  lpf [label="基带滤波\n去采样镜像"];
  iq  [label="I/Q 上变频\n×cos / ×(-sin)", fillcolor="#E8F5EE", color="#009E73"];
  sum [label="Σ", shape=circle, style="filled", fillcolor="#E8F5EE", color="#009E73", width=0.46, fixedsize=true];
  vga [label="可变增益\nVGA"];
  pa  [label="PA\n功率放大", fillcolor="#FDE8D7", color="#D55E00"];
  ant [label="匹配网络\n→ 天线", fillcolor="#F2F2F2", color="#777777"];
  lo  [label="LO = f_RF", shape=ellipse, style="filled", fillcolor="#F5E6F0", color="#CC79A7"];

  dac -> lpf -> iq -> sum -> vga -> pa -> ant;
  lo -> iq [style=dashed, label="正交本振"];
  iq -> sum [label="I"];
  iq -> sum [label="Q", style=dashed];
}
"""


def _chain(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.47", "tx-chain", output_dir)


def _layout(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.4, 5.6))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(
        Rectangle((0.3, 0.55), 9.9, 5.5, facecolor="#FAFAFA", edgecolor="#444444", linewidth=1.5)
    )
    ax.text(0.45, 6.2, "芯片版图分区（俯视）", fontsize=12, fontweight="bold", color="#333333")

    zones = [
        (0.55, 3.45, "RF 区", "#FDE8D7", SECONDARY),
        (3.75, 2.35, "模拟/偏置", "#EAF2F8", PRIMARY),
        (6.35, 3.55, "数字/基带", "#E8F5EE", ACCENT),
    ]
    for x, w, label, fc, ec in zones:
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.8), w, 4.9, boxstyle="round,pad=0.02",
                facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        label_y = 5.05 if label.startswith("RF") else 5.36
        ax.text(x + w / 2, label_y, label, ha="center", va="center", fontsize=10, color=ec)

    ax.add_patch(
        Rectangle((0.72, 0.98), 3.05, 4.52, fill=False, edgecolor=SECONDARY,
                  linewidth=1.2, linestyle="--")
    )
    ax.text(2.24, 1.14, "保护环 + 深 N 阱", ha="center", fontsize=8.5, color=SECONDARY)

    # 片上螺旋电感（示意）
    import numpy as np

    theta = np.linspace(0, 4.6 * np.pi, 240)
    r = 0.12 + 0.115 * theta / np.pi
    ax.plot(1.55 + r * np.cos(theta), 3.45 + r * np.sin(theta), color=PRIMARY, linewidth=1.4)
    ax.text(1.55, 2.42, "螺旋电感", ha="center", fontsize=8.5, color=PRIMARY)

    blocks = [
        (2.72, 3.85, "PA", SECONDARY),
        (2.72, 2.35, "匹配", "#666666"),
        (0.95, 1.45, "VCO", PRIMARY),
    ]
    for x, y, label, ec in blocks:
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.38, y - 0.22), 0.76, 0.44, boxstyle="round,pad=0.02",
                facecolor="white", edgecolor=ec, linewidth=1.2,
            )
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=9, color=ec)

    # 键合盘
    for x in (1.1, 3.0, 5.2, 7.4, 9.3):
        ax.add_patch(Rectangle((x - 0.18, 6.12), 0.36, 0.22, facecolor="#DDDDDD",
                               edgecolor="#777777", linewidth=0.9))
    ax.text(5.3, 6.55, "键合盘 / 电源地", ha="center", fontsize=8.5, color="#666666")

    ax.add_patch(
        FancyArrowPatch((3.05, 4.10), (3.0, 6.08), arrowstyle="-|>", color=SECONDARY,
                        linewidth=1.4, mutation_scale=11)
    )


    ax.add_patch(
        FancyArrowPatch((7.0, 3.3), (4.35, 3.3), arrowstyle="-|>", color=ACCENT,
                        linewidth=1.2, linestyle="--", mutation_scale=10)
    )
    ax.text(5.68, 3.1, "数字噪声", fontsize=8.5, color=ACCENT, ha="center")
    ax.text(5.68, 2.72, "被保护环/地屏蔽挡住", fontsize=8, color="#666666", ha="center")

    ax.text(0.45, 0.2, "原则：RF 区靠边、模拟居中、数字远离；大电流走线按 Jmax 加宽。",
            fontsize=8.5, color="#555555")

    return save_svg(fig, "4.47", "rfic-layout", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_chain(output_dir), _layout(output_dir)]
