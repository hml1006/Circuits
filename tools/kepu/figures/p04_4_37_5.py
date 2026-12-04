"""4.37.5 存储器可靠性与测试：MBIST 修复流程与四类故障模型。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.37.5"]

FLOW_DOT = r"""
digraph repair {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.2, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  mbist  [label="MBIST\n跑 March C-", fillcolor="#FFF4E0", color="#D55E00"];
  log    [label="记录失效地址\n(row, col)"];
  map    [label="失效图分析\n行失效 / 列失效"];
  alloc  [label="冗余分配\n行/列覆盖"];
  fuse   [label="编程熔丝\n改道备用行/列", fillcolor="#E8F5EE", color="#009E73"];
  retest [label="复测\nMarch C- 再跑"];
  ok     [label="修复通过\n出货", fillcolor="#E8F5EE", color="#009E73"];
  fail   [label="仍失效\n降级/报废", fillcolor="#FDECEA", color="#B03A2E"];

  mbist -> log -> map -> alloc -> fuse -> retest;
  retest -> ok [label=" 通过"];
  retest -> fail [label=" 失败"];
}
"""


def _fault_models(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, axes = plt.subplots(2, 2, figsize=(9.2, 7.0))
    names = [
        ("固定故障 SAF：某格永远读同一个值", "SAF"),
        ("转换故障 TF：0→1 或 1→0 翻不动", "TF"),
        ("耦合故障 CF：邻居一写，它跟着变", "CF"),
        ("邻域敏感 NPSF：结果取决于周围图案", "NPSF"),
    ]
    n = 4

    for idx, (ax, (title, kind)) in enumerate(zip(axes.ravel(), names)):
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=9.6, pad=8)
        for spine in ax.spines.values():
            spine.set_color("#cccccc")

        for r in range(n):
            for c in range(n):
                ax.add_patch(
                    Rectangle((c + 0.04, r + 0.04), 0.92, 0.92,
                              facecolor="#F4F8FB", edgecolor="#B8C6D1",
                              linewidth=0.8)
                )

        if kind == "SAF":
            ax.add_patch(Rectangle((1.04, 2.04), 0.92, 0.92,
                                   facecolor="#FDECEA", edgecolor=SECONDARY,
                                   linewidth=1.6))
            ax.text(1.5, 2.5, "0/1", ha="center", va="center",
                    fontsize=9, color=SECONDARY, fontweight="bold")
        elif kind == "TF":
            ax.add_patch(Rectangle((2.04, 1.04), 0.92, 0.92,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY,
                                   linewidth=1.6))
            ax.text(2.5, 1.5, "0→1\n卡住", ha="center", va="center",
                    fontsize=7.6, color=SECONDARY, fontweight="bold")
        elif kind == "CF":
            for c in (1, 2):
                ax.add_patch(Rectangle((c + 0.04, 1.04), 0.92, 0.92,
                                       facecolor="#FFF4E0", edgecolor=SECONDARY,
                                       linewidth=1.6))
            ax.annotate(
                "写入\n影响邻居",
                xy=(2.0, 1.5), xytext=(1.5, 2.62),
                ha="center", fontsize=8.4, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.3},
            )
        else:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    ax.add_patch(Rectangle((1 + dc + 0.04, 1 + dr + 0.04), 0.92, 0.92,
                                           facecolor="#EAF2F8", edgecolor=PRIMARY,
                                           linewidth=1.0))
            ax.add_patch(Rectangle((1.04, 1.04), 0.92, 0.92,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY,
                                   linewidth=1.8))
            ax.text(1.5, 1.5, "受害", ha="center", va="center", fontsize=8.2,
                    color=SECONDARY)

    fig.suptitle("四类存储器故障模型：测试图案要分别针对", fontsize=12.2,
                 fontweight="bold", color="#333333")
    fig.text(0.5, 0.015,
             "March C- 用固定读写序列覆盖 SAF/TF，CF 覆盖大部分；NPSF 需要专门的邻域图案。",
             ha="center", fontsize=8.8, color=OKABE_ITO["grey"])
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    return save_svg(fig, "4.37.5", "memory-fault-models", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(FLOW_DOT, "4.37.5", "memory-test-flow", output_dir),
        _fault_models(output_dir),
    ]
