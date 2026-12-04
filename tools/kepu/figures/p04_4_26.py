"""4.26 形式验证（三）：定理证明链条与一条 SVA 的三种用法。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.26"]

PROOF_CHAIN = r"""
digraph proof {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.42;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.08", fontsize=10.5];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  axiom [label="公理与定义 Γ\n规格、数据类型"];
  rule  [label="推理规则\n归纳 / 重写 / 展开", fillcolor="#FFF4E0", color="#D55E00"];
  lemma [label="中间引理\n每条单独可检"];
  goal  [label="目标 φ\n设计性质成立", fillcolor="#E8F5EE", color="#009E73"];

  kernel [label="证明内核：逐步检查，不接受“显然”", shape=box, style="rounded,filled", fillcolor="#F2F2F2", color="#777777", fontsize=10];

  axiom -> rule -> lemma -> goal;
  kernel -> rule [style=dashed, color="#999999", label="校验"];
  kernel -> lemma [style=dashed, color="#999999"];
  kernel -> goal [style=dashed, color="#999999"];
}
"""


def _sva_three_uses(output_dir: Path | None) -> Path:
    """同一条 SVA 属性在仿真、形式证明与覆盖中的三种角色。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=9):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.04",
                facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(3.55, 2.25, 2.9, 0.85,
        "同一段 SVA 属性\nassert / assume / cover", "#FFF4E0", SECONDARY, 10)
    ax.text(5.0, 4.75, "一条属性，三种用法", fontsize=11.5,
            fontweight="bold", color="#333333", ha="center")

    targets = [
        (0.35, 0.55, "仿真中 assert\n每个时钟沿抽查\n出错即报错", "#EAF2F8", PRIMARY),
        (3.55, 0.55, "形式工具中 assert\n当证明目标\n全空间推到成立", "#E8F5EE", ACCENT),
        (6.75, 0.55, "仿真/形式中 cover\n统计是否发生\n衡量激励是否到位", "#F5E6F0", OKABE_ITO["reddish_purple"]),
    ]
    for x, y, text, fc, ec in targets:
        box(x, y, 2.9, 0.95, text, fc, ec, 8.8)
        ax.add_patch(
            FancyArrowPatch(
                (5.0, 2.2), (x + 1.45, y + 0.98),
                arrowstyle="-|>", color="#555555", linewidth=1.2,
                mutation_scale=11, connectionstyle="arc3,rad=0.05",
            )
        )

    box(0.35, 3.55, 9.3, 0.62,
        "assume 是前提：约束输入空间，但也可能把真 bug 一起挡在门外",
        "#F2F2F2", "#777777", 9)
    ax.text(5.0, 0.15, "写法相同，验证强度不同：抽查、穷举证明、覆盖统计",
            ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "4.26", "sva-three-uses", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PROOF_CHAIN, "4.26", "theorem-proof-chain", output_dir),
        _sva_three_uses(output_dir),
    ]
