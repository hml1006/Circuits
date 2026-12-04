"""4.43 数据转换器校准与时间交织：M 通道架构与分相采样时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.43"]

TI_DOT = r"""
digraph ti {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.2, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  vin [label="Vin\n宽带输入", fillcolor="#FFF4E0", color="#D55E00"];
  clk [label="分相时钟\nφ0 … φM-1", shape=box, fillcolor="#F5E6F0", color="#CC79A7"];
  s0  [label="子 ADC 0\nfs/M"];
  s1  [label="子 ADC 1\nfs/M"];
  s2  [label="子 ADC 2\nfs/M"];
  s3  [label="子 ADC M-1\nfs/M"];
  mux [label="复接器\n按 φ 顺序拼接"];
  out [label="D[N-1:0]\nfs,total = M · fs/M", fillcolor="#E8F5EE", color="#009E73"];

  vin -> s0; vin -> s1; vin -> s2; vin -> s3;
  clk -> s0 [style=dashed]; clk -> s1 [style=dashed];
  clk -> s2 [style=dashed]; clk -> s3 [style=dashed];
  s0 -> mux; s1 -> mux; s2 -> mux; s3 -> mux;
  mux -> out;

  { rank=same; s0; s1; s2; s3; }
  s0 -> s1 [style=invis];
  s1 -> s2 [style=invis];
  s2 -> s3 [style=invis];
}
"""


def _phase_timeline(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(9.6, 4.6))

    m = 4
    ts = 1.0
    colors = [PRIMARY, SECONDARY, ACCENT, OKABE_ITO["orange"]]
    names = ["通道 0", "通道 1", "通道 2", "通道 3"]

    for ch in range(m):
        y = ch
        for k in range(5):
            t0 = k * ts + ch * ts / m
            if t0 > 4.0:
                continue
            ax.add_patch(
                Rectangle((t0, y + 0.18), 0.92 * ts, 0.64,
                          facecolor=colors[ch], edgecolor="white",
                          linewidth=1.0, alpha=0.28)
            )
            ax.plot([t0], [y + 0.5], marker="o", markersize=6,
                    color=colors[ch], zorder=3)
            ax.text(t0 + 0.03, y + 0.5, f"S{ch}", fontsize=7.6,
                    color=colors[ch], va="center")

    for t in [i * ts / m for i in range(17)]:
        ax.axvline(t, color="#dddddd", linewidth=0.8, zorder=0)
    for t in range(5):
        ax.axvline(t, color=OKABE_ITO["grey"], linewidth=1.0,
                   linestyle="--", zorder=0)
        ax.text(t, -0.42, f"{t} ns", ha="center", fontsize=8.2,
                color="#555555")

    ax.set_xlim(-0.15, 4.15)
    ax.set_ylim(-0.7, 4.35)
    ax.set_yticks([i + 0.5 for i in range(m)])
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xticks([])
    ax.set_xlabel("时间：每 0.25 ns 有一个通道采样，4 个通道轮流填满 4 GS/s")
    ax.tick_params(axis="y", length=0)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)

    ax.annotate(
        "",
        xy=(1.0, 3.92), xytext=(0.0, 3.92),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.5, 4.02, "单通道周期 $T_s=1$ ns", ha="center", fontsize=9,
            color="#333333")
    ax.annotate(
        "",
        xy=(0.25, -0.25), xytext=(0.0, -0.25),
        arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(0.32, -0.25, "总采样间隔 $T_s/M=0.25$ ns", va="center",
            fontsize=9, color=SECONDARY)
    ax.text(2.05, 4.2, "彩色块：该通道的采样与转换窗口", fontsize=9,
            color="#555555")
    ax.set_title("时间交织：4 个 1 GS/s 子 ADC 拼出 4 GS/s", fontsize=11.5,
                 fontweight="bold", color="#333333", pad=10)

    fig.tight_layout()
    return save_svg(fig, "4.43", "ti-adc-phase-timeline", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TI_DOT, "4.43", "ti-adc-architecture", output_dir),
        _phase_timeline(output_dir),
    ]
