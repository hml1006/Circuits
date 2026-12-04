"""4.24 形式验证概述与等价性：等价性检查流程与各阶段检查点。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.24"]

EC_DOT = r"""
digraph ec {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  gold [label="Golden\n参考设计（RTL）", fillcolor="#E8F5EE", color="#009E73"];
  rev  [label="Revised\n待验证（网表/新 RTL）", fillcolor="#FFF4E0", color="#D55E00"];
  read [label="读入 + set_top\n约束扫描/时钟"];
  match [label="match\n比较点配对"];
  unm  [label="未映射点\nreport_unmatched", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  cone [label="逻辑锥展开\n向后追到寄存器/输入"];
  sat  [label="SAT / BDD 求解\nD1(x) == D2(x) ?"];
  ok   [label="等价\n（可签核）", fillcolor="#E8F5EE", color="#009E73"];
  bad  [label="不等价\n最小反例", fillcolor="#FBE3E0", color="#D55E00"];

  gold -> read;
  rev -> read;
  read -> match;
  match -> unm;
  unm -> match [label="手动补配对", style=dashed];
  unm -> cone [label="全部映射"];
  cone -> sat;
  sat -> ok [label="恒等"];
  sat -> bad [label="存在反例"];
}
"""


def _stages(output_dir: Path | None) -> Path:
    """设计阶段与对应的等价性检查对象。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.4, 4.2))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    stages = [
        (0.2, "RTL\n手写 / 重构", "#EAF2F8", PRIMARY),
        (2.65, "综合\nRTL → 门级", "#FFF4E0", SECONDARY),
        (5.1, "布局布线\n门级 → 物理网表", "#FFF4E0", SECONDARY),
        (7.55, "ECO / 工艺替换\n局部改网表", "#F5E6F0", "#CC79A7"),
    ]
    for x, text, fc, ec in stages:
        ax.add_patch(
            FancyBboxPatch(
                (x, 2.55), 2.3, 0.95,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        ax.text(x + 1.15, 3.025, text, ha="center", va="center", fontsize=8.8)
    for i in range(len(stages) - 1):
        ax.add_patch(
            FancyArrowPatch(
                (stages[i][0] + 2.32, 3.025), (stages[i + 1][0] - 0.03, 3.025),
                arrowstyle="-|>", mutation_scale=11, color="#333333", linewidth=1.3,
            )
        )

    checks = [
        (0.35, "RTL vs RTL\n功能 ECO / 重定时"),
        (2.8, "RTL vs Gate\n综合后必做"),
        (5.25, "Gate vs Gate\n布局布线后"),
        (7.7, "Gate vs Gate\nECO 前后"),
    ]
    for x, text in checks:
        ax.add_patch(
            FancyBboxPatch(
                (x, 1.15), 2.3, 0.8,
                boxstyle="round,pad=0.03", facecolor="#E8F5EE", edgecolor=ACCENT,
                linewidth=1.3,
            )
        )
        ax.text(x + 1.15, 1.55, text, ha="center", va="center", fontsize=8.4)
        ax.add_patch(
            FancyArrowPatch(
                (x + 1.15, 2.52), (x + 1.15, 1.98),
                arrowstyle="-|>", mutation_scale=9, color=ACCENT, linewidth=1.2,
                linestyle="dashed",
            )
        )

    ax.text(0.2, 4.18, "每个设计阶段都留下一份「功能快照」，用等价性检查对账",
            fontsize=10.8, fontweight="bold", color="#333333", va="top")
    ax.text(5.2, 0.35, "检查对象始终是两个版本；变化的是粒度，不变的是逐比较点等价",
            ha="center", va="center", fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(0.2, 0.72, "虚线箭头：该阶段结束后立即对账，越早发现越便宜",
            fontsize=8.4, color=ACCENT)

    return save_svg(fig, "4.24", "ec-stages", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(EC_DOT, "4.24", "ec-flow", output_dir), _stages(output_dir)]
