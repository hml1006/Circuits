"""4.28 形式验证（五）：收敛闭环与状态空间规模。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.28"]

CONVERGE = r"""
digraph converge {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="从规格抽出属性\nassert / assume / cover"];
  shrink [label="缩小问题\n不变式、假设、黑盒、抽象", fillcolor="#FFF4E0", color="#D55E00"];
  engine [label="形式引擎\nBMC / k-归纳 / 模型检查"];
  decide [label="判定", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  proved [label="性质证明成立", fillcolor="#E8F5EE", color="#009E73"];
  cex [label="得到反例\n（波形 / 轨迹）"];
  analyze [label="反例分析：真 bug 还是抽象过度？", fillcolor="#F2F2F2", color="#777777"];
  fix [label="修 RTL / 补假设 / 精化抽象", fillcolor="#FFF4E0", color="#D55E00"];
  signoff [label="形式覆盖率检查 → 签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> shrink -> engine -> decide;
  decide -> proved [label=" 证明"];
  decide -> cex [label=" 反例"];
  cex -> analyze;
  analyze -> fix [label=" 抽象过度"];
  fix -> shrink [style=dashed, label=" 再来一轮"];
  analyze -> spec [label=" 真 bug", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  proved -> signoff;
}
"""


def _state_growth(output_dir: Path | None) -> Path:
    """状态数随状态变量指数增长，标注各方法的可处理区间。"""
    plt = setup_matplotlib()

    n = np.arange(1, 201)
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.semilogy(n, 2.0 ** n, color=PRIMARY, lw=2.0, label="状态数 $2^{n_v}$")

    ax.axvspan(0, 40, color="#E8F5EE", alpha=0.55)
    ax.axvspan(40, 100, color="#FFF4E0", alpha=0.55)
    ax.axvspan(100, 200, color="#F5E6F0", alpha=0.45)

    ax.text(18, 1e3, "模型检查\n可直接穷举", fontsize=9, color=ACCENT, ha="center")
    ax.text(70, 1e3, "需要抽象 / 黑盒\n/ 不变式", fontsize=9, color=SECONDARY, ha="center")
    ax.text(150, 1e3, "定理证明或\n分而治之", fontsize=9,
            color=OKABE_ITO["reddish_purple"], ha="center")

    for nv in (30, 50, 100):
        ax.axvline(nv, color=OKABE_ITO["grey"], ls=":", lw=1.0)
        ax.text(nv + 2, 8, f"$n_v$={nv}\n$2^{{{nv}}}$",
                fontsize=8, color=OKABE_ITO["grey"], va="bottom")

    ax.set_xlabel("状态变量数 $n_v$")
    ax.set_ylabel("状态数（对数坐标）")
    ax.set_xlim(0, 200)
    ax.set_ylim(1, 1e30)
    ax.grid(True, which="major", ls="--")
    ax.legend(loc="lower right", frameon=False)
    ax.set_title("状态空间爆炸：变量每加一个，状态翻一倍", fontsize=11,
                 fontweight="bold", color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.28", "state-space-growth", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CONVERGE, "4.28", "formal-converge-loop", output_dir),
        _state_growth(output_dir),
    ]
