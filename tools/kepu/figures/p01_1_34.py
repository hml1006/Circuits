"""1.34 实验测量与 SPICE 入门：面包板接线与“手算—仿真—实测”闭环。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["1.34"]

DOT = r"""
digraph measure_loop {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65];

  手算 [label="手算预测\nτ = RC、vC(t)", fillcolor="#E8F5E9", color="#009E73"];
  网表 [label="写 SPICE 网表\n节点 0、单位、.tran"];
  仿真 [label="ngspice 批处理\n.op / .tran / .meas"];
  面包板 [label="面包板接线\n断电查短路后再上电"];
  测量 [label="万用表 / 示波器\n原始读数与波形", fillcolor="#FDF2E3", color="#E69F00"];
  比对 [label="比对与解释\n误差、负载、公差", fillcolor="#FDE8D7", color="#D55E00"];

  安全 [label="上电前口诀\n电压·限流·极性·地·负载·量程", fillcolor="#F2F2F2", color="#999999"];
  记录 [label="记录条件\n网表版本、挡位、探头倍率", fillcolor="#F2F2F2", color="#999999"];

  手算 -> 网表;
  网表 -> 仿真;
  仿真 -> 面包板 [label="先仿真后上电"];
  安全 -> 面包板 [style=dashed, color="#999999"];
  面包板 -> 测量;
  测量 -> 比对;
  记录 -> 比对 [style=dashed, color="#999999"];
  比对 -> 手算 [label="修正模型或重测", style=dashed, color="#D55E00", constraint=false];
}
"""


def _breadboard_and_probe(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.3))

    # 左：面包板孔位规则。
    board = FancyBboxPatch(
        (0.0, 0.0), 6.4, 3.2, boxstyle="round,pad=0.05",
        facecolor="#f7f7f0", edgecolor=OKABE_ITO["grey"], lw=1.2,
    )
    ax1.add_patch(board)
    ax1.plot([0.35, 6.05], [2.9, 2.9], color=SECONDARY, lw=2.0)
    ax1.plot([0.35, 6.05], [0.3, 0.3], color=PRIMARY, lw=2.0)
    ax1.text(0.42, 2.98, "+", color=SECONDARY, fontsize=10)
    ax1.text(0.42, 0.12, "−", color=PRIMARY, fontsize=10)
    ax1.text(5.95, 2.98, "电源轨（可能分段）", color=SECONDARY, fontsize=9, ha="right")
    ax1.text(5.95, 0.12, "电源轨（可能分段）", color=PRIMARY, fontsize=9, ha="right")

    channel = Rectangle((3.05, 0.55), 0.3, 2.1, facecolor="#dcdcd4", edgecolor="none")
    ax1.add_patch(channel)
    ax1.text(3.2, 1.6, "中央凹槽", rotation=90, ha="center", va="center", fontsize=9)

    rows = [1.0, 1.35, 1.7, 2.05, 2.4]
    left_x = [0.55, 0.9, 1.25, 1.6, 1.95]
    right_x = [4.45, 4.8, 5.15, 5.5, 5.85]
    for y in rows:
        for x in left_x + right_x:
            ax1.plot(x, y, "o", color=OKABE_ITO["black"], ms=3.2)
    ax1.add_patch(
        FancyBboxPatch((0.42, 1.57), 1.7, 0.26, boxstyle="round,pad=0.04",
                       facecolor="none", edgecolor=ACCENT, lw=1.6)
    )
    ax1.annotate("同一行五孔\n内部相连", xy=(1.25, 1.7), xytext=(0.55, 0.58),
                 fontsize=9, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax1.annotate("两侧不连通", xy=(3.2, 1.1), xytext=(3.35, 0.62),
                 fontsize=9, color=OKABE_ITO["black"],
                 arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9))
    ax1.set_xlim(-0.2, 6.6)
    ax1.set_ylim(-0.1, 3.3)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("面包板：先断电用蜂鸣挡确认孔位")

    # 右：RC 电路与示波器探头接法。
    from matplotlib.patches import Circle

    ax2.plot([0.3, 0.3], [0.45, 1.32], color=OKABE_ITO["black"], lw=1.4)
    ax2.add_patch(Circle((0.3, 1.6), 0.28, facecolor="white", edgecolor=OKABE_ITO["black"],
                         lw=1.4, zorder=3))
    ax2.text(0.3, 1.72, "+", ha="center", va="center", fontsize=9, zorder=4)
    ax2.text(0.3, 1.48, "−", ha="center", va="center", fontsize=9, zorder=4)
    ax2.plot([0.3, 0.3], [1.88, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([0.3, 1.0], [2.6, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.add_patch(Rectangle((1.0, 2.42), 1.2, 0.36, facecolor="#eef4fb",
                            edgecolor=PRIMARY, lw=1.4))
    ax2.text(1.6, 2.6, "$R_1$ 1 kΩ", ha="center", va="center", fontsize=9)
    ax2.plot([2.2, 3.4], [2.6, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([3.4, 3.4], [1.45, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([3.18, 3.62], [1.45, 1.45], color=PRIMARY, lw=2.4)
    ax2.plot([3.18, 3.62], [1.28, 1.28], color=PRIMARY, lw=2.4)
    ax2.plot([3.4, 3.4], [0.45, 1.28], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([0.3, 4.1], [0.45, 0.45], color=OKABE_ITO["black"], lw=1.4)
    ax2.text(3.45, 1.9, "$C_1$", fontsize=10, color=PRIMARY)
    ax2.text(3.45, 1.12, "1 µF", fontsize=9, color=PRIMARY)
    ax2.text(-0.28, 1.6, "5 V", rotation=90, va="center", ha="right", fontsize=9)
    ax2.text(0.3, 0.28, "0", fontsize=9)
    ax2.plot(3.4, 2.6, "o", color=SECONDARY, ms=5)
    ax2.text(3.4, 2.78, "out", fontsize=9, color=SECONDARY, ha="center")

    # 探头：尖端接 out，地夹接 0。
    ax2.plot([3.4, 4.0, 4.0], [2.6, 2.6, 3.2], color=SECONDARY, lw=1.3)
    ax2.add_patch(Rectangle((4.0, 3.05), 1.5, 0.7, facecolor="#fdf2e3",
                            edgecolor=SECONDARY, lw=1.2))
    ax2.text(4.75, 3.4, "示波器", ha="center", va="center", fontsize=10)
    ax2.text(4.75, 3.2, "×10 探头", ha="center", va="center", fontsize=8)
    ax2.plot([4.0, 3.9, 3.9], [3.1, 3.1, 0.45], color=OKABE_ITO["grey"], lw=1.2, ls="--")
    ax2.text(3.55, 0.2, "地夹先接 0 V 参考", fontsize=8, color=OKABE_ITO["grey"])
    ax2.set_xlim(-0.5, 5.7)
    ax2.set_ylim(0.0, 3.9)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("探头：地夹接参考地，尖端接被测点")

    fig.suptitle("面包板连接规则与 RC 测量接法")
    fig.tight_layout()
    return save_svg(fig, "1.34", "breadboard-probe", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _breadboard_and_probe(output_dir),
        save_dot(DOT, "1.34", "measure-loop", output_dir),
    ]
