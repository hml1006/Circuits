"""4.29 运算放大器设计：设计闭环与拓扑取舍。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.29"]

DESIGN_FLOW = r"""
digraph opamp {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.34;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="1 明确规格\n增益 / 带宽 / 摆幅 / 功耗 / 噪声", fillcolor="#FFF4E0", color="#D55E00"];
  topo [label="2 选拓扑\n两级 / 套筒 cascode / 折叠 cascode"];
  hand [label="3 手算尺寸\n用平方律与电流预算"];
  sim  [label="4 SPICE 仿真\nDC / AC / 瞬态 / 噪声"];
  ok   [label="5 全部指标达标？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  layout [label="6 版图\n匹配、对称、寄生"];
  post [label="7 后仿真\n提取寄生后复核"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> topo -> hand -> sim -> ok;
  ok -> layout [label=" 是"];
  ok -> hand [label=" 否：改尺寸 / 换拓扑", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  layout -> post -> sign;
  post -> hand [label=" 不达标", style=dashed, color="#D55E00", fontcolor="#D55E00", constraint=false];
}
"""


def _topology_radar(output_dir: Path | None) -> Path:
    """三种常见运放拓扑的定性取舍（1–5 分，分数仅作相对示意）。"""
    plt = setup_matplotlib()

    labels = ["开环增益", "输出摆幅", "带宽", "功耗效率", "噪声"]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    series = [
        ("两级米勒", [4, 5, 3, 4, 3], SECONDARY),
        ("套筒 cascode", [4.6, 2, 4, 3, 4], PRIMARY),
        ("折叠 cascode", [4, 3, 4, 3, 4], ACCENT),
    ]

    fig, ax = plt.subplots(figsize=(5.6, 5.0), subplot_kw={"polar": True})
    for name, values, color in series:
        vals = values + values[:1]
        ax.plot(angles, vals, color=color, lw=1.8, label=name)
        ax.fill(angles, vals, color=color, alpha=0.10)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.tick_params(axis="x", pad=10)
    ax.set_ylim(0, 5.6)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=7, color=OKABE_ITO["grey"])
    ax.set_title("拓扑选择是取舍，不是找“最好”\n（定性示意，实际以仿真为准）",
                 fontsize=10.5, fontweight="bold", color="#333333", pad=18)
    ax.legend(loc="upper right", bbox_to_anchor=(1.14, 1.10), fontsize=8.5, frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.29", "opamp-topology-tradeoff", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DESIGN_FLOW, "4.29", "opamp-design-flow", output_dir),
        _topology_radar(output_dir),
    ]
