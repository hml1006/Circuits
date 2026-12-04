"""4.4 标准单元库：单元库视图与标准单元版图解剖。"""

from pathlib import Path

from common import OKABE_ITO, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.4"]

VIEWS_DOT = r"""
digraph views {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  cell [label="一个标准单元\n例如 INV_X1", fillcolor="#FFF4E0", color="#E69F00"];

  lib  [label="Liberty .lib\n时序 / 功耗 / 约束"];
  lef  [label="LEF\n尺寸 / 引脚 / 布线障碍"];
  gds  [label="GDSII\n版图掩模图形"];
  vlog [label="Verilog 模型\n功能行为"];

  syn  [label="逻辑综合\n算延迟、选单元"];
  pnr  [label="布局布线\n摆位置、连导线"];
  tape [label="DRC / LVS\n流片"];
  sim  [label="仿真 / 形式验证\n功能比对"];

  cell -> lib  [label="时序视图"];
  cell -> lef  [label="抽象视图"];
  cell -> gds  [label="物理视图"];
  cell -> vlog [label="行为视图"];

  lib  -> syn;
  lef  -> pnr;
  gds  -> tape;
  vlog -> sim;

  syn  -> pnr [style=dashed, label="网表"];
  pnr  -> tape [style=dashed, label="版图"];
}
"""


def _layout_anatomy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.set_xlim(0, 8.7)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("标准单元版图解剖（示意）", fontsize=13, fontweight="bold", pad=10)

    # 单元外框
    ax.add_patch(
        Rectangle((0.8, 0.7), 6.4, 3.6, facecolor="#FAFAFA", edgecolor="#555555",
                  linewidth=1.4, linestyle="--")
    )
    ax.text(7.35, 3.62, "单元边界", fontsize=9, color="#555555", ha="left")

    # 电源轨
    ax.add_patch(Rectangle((0.8, 4.05), 6.4, 0.25, facecolor="#E69F00", edgecolor="none", alpha=0.85))
    ax.add_patch(Rectangle((0.8, 0.7), 6.4, 0.25, facecolor="#0072B2", edgecolor="none", alpha=0.85))
    ax.text(7.35, 4.17, "VDD 轨", fontsize=9, color="#B36B00", va="center")
    ax.text(7.35, 0.82, "VSS 轨", fontsize=9, color="#005A8C", va="center")

    # N 阱与衬底
    ax.add_patch(Rectangle((0.8, 2.5), 6.4, 1.55, facecolor="#DCEBF7", edgecolor="none", alpha=0.65))
    ax.add_patch(Rectangle((0.8, 0.95), 6.4, 1.55, facecolor="#F7E6D8", edgecolor="none", alpha=0.55))
    ax.text(1.0, 3.72, "N 阱（PMOS 区）", fontsize=9, color="#005A8C")
    ax.text(1.0, 1.08, "P 衬底（NMOS 区）", fontsize=9, color="#9A4A00")

    # 有源区
    for y in (2.65, 1.65):
        ax.add_patch(Rectangle((1.5, y), 4.9, 0.55, facecolor="#009E73", edgecolor="none", alpha=0.45))
    ax.text(6.55, 2.92, "有源区", fontsize=9, color="#006B4F", va="center")
    ax.text(6.55, 1.92, "有源区", fontsize=9, color="#006B4F", va="center")

    # 多晶硅栅
    for x in (2.6, 4.1, 5.6):
        ax.add_patch(Rectangle((x, 1.45), 0.28, 2.1, facecolor="#CC79A7", edgecolor="none", alpha=0.8))
    ax.text(4.25, 3.78, "多晶硅栅（垂直跨过有源区）", fontsize=9, color="#8E3D6B", ha="center")

    # 接触孔与金属
    for x in (1.75, 3.3, 4.8, 6.05):
        ax.add_patch(Rectangle((x, 2.82), 0.12, 0.12, facecolor="#333333", edgecolor="none"))
        ax.add_patch(Rectangle((x, 1.82), 0.12, 0.12, facecolor="#333333", edgecolor="none"))
    ax.plot([1.81, 1.81, 0.95], [2.88, 4.0, 4.0], color="#555555", linewidth=1.2)
    ax.plot([3.36, 3.36, 3.95], [1.88, 0.82, 0.82], color="#555555", linewidth=1.2)
    ax.text(7.35, 2.2, "接触孔与\n金属互连", fontsize=9, color="#333333", va="center")

    ax.text(4.0, 0.25, "同高不同宽：所有单元并排拼成逻辑行，电源轨上下贯通",
            fontsize=9, color=OKABE_ITO["grey"], ha="center")

    return save_svg(fig, "4.4", "cell-layout-anatomy", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(VIEWS_DOT, "4.4", "cell-views", output_dir),
        _layout_anatomy(output_dir),
    ]
