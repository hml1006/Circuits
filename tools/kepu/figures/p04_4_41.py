"""4.41 SAR 与流水线 ADC：逐次逼近流程与流水线时空图。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.41"]

DOT = r"""
digraph sar {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  sample [label="采样\nVin 到 CDAC"];
  init   [label="置当前位=1\n其余低位=0"];
  dac    [label="CDAC 输出\nVDAC"];
  cmp    [label="比较器\nVin > VDAC ?"];
  keep   [label="保留该位 = 1", fillcolor="#E8F5EE", color="#009E73"];
  clear  [label="该位清零", fillcolor="#FDECEA", color="#B03A2E"];
  next   [label="移到下一位"];
  done   [label="N 位完成\n输出 D[N-1:0]", fillcolor="#FFF4E0", color="#D55E00"];

  sample -> init -> dac -> cmp;
  cmp -> keep  [label="是"];
  cmp -> clear [label="否"];
  keep -> next;
  clear -> next;
  next -> dac [label="还有位", style=dashed];
  next -> done [label="N 次后"];
}
"""


def _pipeline_timing(output_dir: Path | None) -> Path:
    """5 级流水线：每个时钟推进一级，延迟 5 拍、吞吐 1 拍/样本。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(8.4, 3.8))

    n_stages = 5
    n_cycles = 10
    colors = [PRIMARY, SECONDARY, ACCENT, OKABE_ITO["orange"], OKABE_ITO["reddish_purple"]]

    for sample in range(6):
        for stage in range(n_stages):
            cycle = sample + stage
            if cycle >= n_cycles:
                continue
            ax.add_patch(
                Rectangle(
                    (cycle + 0.05, n_stages - stage - 0.9), 0.9, 0.8,
                    facecolor=colors[sample % len(colors)], edgecolor="white",
                    linewidth=1.0, alpha=0.85,
                )
            )
            ax.text(
                cycle + 0.5, n_stages - stage - 0.5,
                f"S{sample + 1}", ha="center", va="center", fontsize=8.5, color="white",
            )

    ax.set_xlim(0, n_cycles)
    ax.set_ylim(0, n_stages + 0.5)
    ax.set_xticks(range(n_cycles + 1))
    ax.set_yticks([i + 0.5 for i in range(n_stages)])
    ax.set_yticklabels([f"第 {n_stages - i} 级" for i in range(n_stages)])
    ax.set_xlabel("时钟周期")
    ax.set_title("流水线时空图：同一拍各级都在处理不同样本")
    ax.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax.tick_params(axis="y", length=0)

    ax.annotate(
        "", xy=(5.0, 5.18), xytext=(0.0, 5.18),
        arrowprops={"arrowstyle": "<->", "color": OKABE_ITO["grey"], "lw": 1.0},
    )
    ax.text(2.5, 5.28, "单样本延迟 5 拍", ha="center", fontsize=9, color="#555555")
    ax.text(0.25, 0.12, "之后每拍吐出一个结果", fontsize=9, color="#555555")

    fig.tight_layout()
    return save_svg(fig, "4.41", "pipeline-timing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "4.41", "sar-successive-approximation", output_dir),
        _pipeline_timing(output_dir),
    ]
