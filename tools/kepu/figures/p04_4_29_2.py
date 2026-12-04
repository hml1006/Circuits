"""4.29.2 运放设计流程与进阶专题：设计流程图、拓扑指标折中。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.29.2"]

FLOW = r"""
digraph design {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  spec   [label="规格：Av≥80 dB\nGBW、PM≥60°、SR、摆幅、功耗"];
  topo   [label="选拓扑\n（两级 / 折叠 / 套筒）"];
  cc     [label="补偿电容\n$C_C\\geq0.44C_L$"];
  i5     [label="尾电流\n$I_5=SR\\cdot C_C$"];
  gm1    [label="输入对跨导\n$g_{m1}=2\\pi GBW\\cdot C_C$"];
  size   [label="晶体管尺寸\n$(W/L)$ 与过驱动"];
  gain   [label="验证增益\n$A_{v0}=A_{v1}A_{v2}$"];
  sim    [label="仿真：直流/交流/瞬态\n噪声/蒙特卡洛/工艺角"];
  done   [label="满足规格", fillcolor="#E8F5EE", color="#009E73"];

  spec -> topo -> cc -> i5 -> gm1 -> size -> gain;
  gain -> sim [label="达标"];
  gain -> size [label="不足：增大 L 或电流", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  sim -> done;
  sim -> topo [label="不达标：回退", style=dashed, color="#999999"];
}
"""


def _radar(ax):
    labels = ["增益", "带宽", "输出摆幅", "噪声", "功耗效率"]
    data = {
        "两级密勒": [5, 2, 4, 3, 2],
        "折叠 Cascode": [4, 4, 2, 3, 2],
        "Telescopic": [3, 5, 1, 5, 5],
    }
    colors = [PRIMARY, SECONDARY, ACCENT]
    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    for (name, values), color in zip(data.items(), colors):
        vals = values + values[:1]
        ax.plot(angles, vals, color=color, lw=1.9, label=name)
        ax.fill(angles, vals, color=color, alpha=0.10)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=8, color="#777777")
    ax.set_ylim(0, 5.4)
    ax.grid(color="#d9d9d9", ls="--", lw=0.6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3,
              frameon=False, prop={"family": FONT_FAMILY, "size": 9})
    ax.set_title("没有全能拓扑：加分项与代价同时出现", fontsize=11, pad=16)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(5.6, 5.4), subplot_kw={"projection": "polar"})
    _radar(ax)
    fig.tight_layout()

    return [
        save_dot(FLOW, "4.29.2", "opamp-design-flow", output_dir),
        save_svg(fig, "4.29.2", "opamp-topology-tradeoff", output_dir),
    ]
