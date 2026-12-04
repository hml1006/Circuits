"""5.31 状态空间与现代控制：状态空间框图与能控/能观示意。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["5.31"]


def _block_diagram(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph statespace {
  rankdir=LR;
  graph [label="状态空间框图：B 注入输入、A 决定内部耦合、C 取出输出", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=13, margin="0.13,0.07"];
  edge [fontsize=11];

  U [label="u(t)"];
  B [label="B"];
  S1 [shape=circle, label="+", width=0.42, fixedsize=true];
  I [label="∫"];
  X [label="x(t)"];
  C [label="C"];
  S2 [shape=circle, label="+", width=0.42, fixedsize=true];
  Y [label="y(t)"];
  A [label="A"];
  D [label="D", style="rounded,dashed"];

  U -> B;
  B -> S1;
  S1 -> I;
  I -> X;
  X -> C;
  C -> S2;
  S2 -> Y;
  X -> A [constraint=false];
  A -> S1 [label="A x", constraint=false];
  U -> D [style=dashed, constraint=false];
  D -> S2 [style=dashed, label="D u", constraint=false];
}
"""
    return save_dot(dot_source, "5.31", "state-space-block", output_dir)


def _reachability(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.2))

    def box(ax, xy, text, color):
        ax.add_patch(FancyBboxPatch((xy[0] - 0.42, xy[1] - 0.24), 0.84, 0.48,
                                    boxstyle="round,pad=0.05", linewidth=1.6,
                                    edgecolor=color, facecolor="#EAF2F8"))
        ax.text(xy[0], xy[1], text, ha="center", va="center", fontsize=11)

    def arrow(ax, start, end, color, style="-|>", dashed=False):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style,
                                     mutation_scale=13, linewidth=1.6,
                                     color=color,
                                     linestyle="--" if dashed else "-"))

    for ax in (ax1, ax2):
        ax.set_xlim(-1.4, 5.4)
        ax.set_ylim(-1.1, 1.9)
        ax.axis("off")

    # 可控性：输入逐一驱动所有状态
    ax1.text(2.0, 1.62, "可控性：输入能否驱动每个状态", ha="center", fontsize=12)
    box(ax1, (-0.6, 0.6), "输入 $u$", SECONDARY)
    box(ax1, (0.8, 0.6), "$x_1$", PRIMARY)
    box(ax1, (2.2, 0.6), "$x_2$", PRIMARY)
    box(ax1, (3.6, 0.6), "$x_3$", PRIMARY)
    box(ax1, (4.8, 0.6), "输出 $y$", ACCENT)
    for a, b in [((-0.18, 0.6), (0.38, 0.6)), ((1.22, 0.6), (1.78, 0.6)),
                 ((2.62, 0.6), (3.18, 0.6)), ((4.02, 0.6), (4.38, 0.6))]:
        arrow(ax1, a, b, OKABE_ITO["grey"])
    ax1.text(2.0, -0.25, "判据：$\\mathrm{rank}[B,\\ AB,\\ \\cdots,\\ A^{n-1}B]=n$",
             ha="center", fontsize=10.5)
    ax1.text(2.0, -0.68, "任一状态失去驱动通路，矩阵降秩即不可控",
             ha="center", fontsize=9.5, color=OKABE_ITO["grey"])

    # 可观性：所有状态都能汇入输出
    ax2.text(2.0, 1.62, "可观性：输出能否反映每个状态", ha="center", fontsize=12)
    box(ax2, (0.8, 1.05), "$x_1$", PRIMARY)
    box(ax2, (0.8, 0.35), "$x_2$", PRIMARY)
    box(ax2, (0.8, -0.35), "$x_3$", PRIMARY)
    box(ax2, (3.6, 0.35), "输出 $y$", ACCENT)
    for y0 in (1.05, 0.35, -0.35):
        arrow(ax2, (1.22, y0), (3.18, 0.35), OKABE_ITO["grey"])
    box(ax2, (4.8, 0.35), "观测器 $\\hat{x}$", SECONDARY)
    arrow(ax2, (4.02, 0.35), (4.38, 0.35), OKABE_ITO["grey"])
    ax2.text(2.0, -0.85, "判据：$\\mathrm{rank}[C^{\\mathsf{T}},\\ A^{\\mathsf{T}}C^{\\mathsf{T}},\\ \\cdots]=n$",
             ha="center", fontsize=10.5)

    fig.tight_layout()
    return save_svg(fig, "5.31", "controllability-observability", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _block_diagram(output_dir),
        _reachability(output_dir),
    ]
