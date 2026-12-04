"""4.7 RTL 综合与 FPGA：综合三子步与 FPGA 可编程结构。"""

from pathlib import Path

from common import OKABE_ITO, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.7"]

SYN_DOT = r"""
digraph syn {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  rtl  [label="RTL\n寄存器 + 组合逻辑", fillcolor="#FFF4E0", color="#E69F00"];
  opt  [label="逻辑优化\n布尔化简 / 资源共享"];
  map  [label="技术映射\n映射到标准单元"];
  tim  [label="时序驱动优化\n关键路径优先"];
  net  [label="门级网表\n.area / .sdc 报告", fillcolor="#E8F5EE", color="#009E73"];

  sdc  [label="SDC 约束\n时钟 / IO 延迟", fillcolor="#F3E8F2", color="#CC79A7"];
  lib  [label="Liberty 库\n延迟 / 面积 / 功耗", fillcolor="#F3E8F2", color="#CC79A7"];

  rtl -> opt -> map -> tim -> net;
  sdc -> tim [style=dashed, label="目标"];
  lib -> map [style=dashed, label="选材"];
  tim -> opt [style=dashed, color="#D55E00", label="负裕量回炉"];
}
"""


def _fpga_fabric(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.5, 8)
    ax.axis("off")
    ax.set_title("FPGA 可编程结构（示意）", fontsize=13, fontweight="bold", pad=10)

    n = 6
    size = 0.82
    gap = 0.16
    x0, y0 = 1.5, 1.2

    # 可编程互连网格
    for i in range(n + 1):
        x = x0 - gap / 2 + i * (size + gap)
        ax.plot([x, x], [y0 - gap / 2, y0 + n * (size + gap) - gap / 2],
                color="#C8C8C8", linewidth=0.8, zorder=1)
        y = y0 - gap / 2 + i * (size + gap)
        ax.plot([x0 - gap / 2, x0 + n * (size + gap) - gap / 2], [y, y],
                color="#C8C8C8", linewidth=0.8, zorder=1)

    bram_cols = {1, 4}
    dsp_cols = {2}
    for r in range(n):
        for c in range(n):
            x = x0 + c * (size + gap)
            y = y0 + (n - 1 - r) * (size + gap)
            if c in bram_cols and r in (1, 4):
                fc, ec, label = "#DDF0E8", "#009E73", "BRAM"
            elif c in dsp_cols and r in (2, 3):
                fc, ec, label = "#FBE3D6", "#D55E00", "DSP"
            else:
                fc, ec, label = "#DCEBF7", "#0072B2", "CLB"
            ax.add_patch(
                FancyBboxPatch((x, y), size, size, boxstyle="round,pad=0.01",
                               facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=2)
            )
            ax.text(x + size / 2, y + size / 2, label, ha="center", va="center",
                    fontsize=6.8, zorder=3)

    # IO 边框
    for c in range(n):
        x = x0 + c * (size + gap)
        for y in (y0 - size - gap, y0 + n * (size + gap)):
            ax.add_patch(Rectangle((x, y), size, size, facecolor="#F3E8F2",
                                   edgecolor="#CC79A7", linewidth=1.0))
            ax.text(x + size / 2, y + size / 2, "IOB", ha="center", va="center", fontsize=6.5)
    for r in range(n):
        y = y0 + r * (size + gap)
        for x in (x0 - size - gap, x0 + n * (size + gap)):
            ax.add_patch(Rectangle((x, y), size, size, facecolor="#F3E8F2",
                                   edgecolor="#CC79A7", linewidth=1.0))
            ax.text(x + size / 2, y + size / 2, "IOB", ha="center", va="center", fontsize=6.5)

    ax.text(5.0, -0.22, "灰色横竖线：可编程互连把 CLB、BRAM、DSP 与 IOB 按配置连起来",
            ha="center", va="center", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(8.7, 6.3, "图例", fontsize=9, fontweight="bold", color="#333333")
    for i, (label, fc, ec) in enumerate(
        [("CLB：LUT+触发器", "#DCEBF7", "#0072B2"),
         ("BRAM：块存储", "#DDF0E8", "#009E73"),
         ("DSP：乘法累加", "#FBE3D6", "#D55E00")]
    ):
        y = 5.8 - i * 0.45
        ax.add_patch(Rectangle((8.7, y), 0.22, 0.22, facecolor=fc, edgecolor=ec))
        ax.text(9.02, y + 0.11, label, fontsize=8.3, va="center")

    return save_svg(fig, "4.7", "fpga-fabric", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(SYN_DOT, "4.7", "synthesis-flow", output_dir),
        _fpga_fabric(output_dir),
    ]
