"""5.32 非线性与鲁棒控制：典型非线性特性与鲁棒回路。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["5.32"]


def _nonlinear_shapes(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.2))
    x = np.linspace(-1.2, 1.2, 800)

    # 饱和
    axes[0].plot(x, np.clip(2 * x, -1, 1), color=PRIMARY, lw=2.0)
    axes[0].axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    axes[0].axhline(-1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    axes[0].annotate("限幅", xy=(0.7, 1), xytext=(0.2, 0.55),
                     fontsize=10, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    axes[0].set_title("饱和：超出上下限后增益为零")

    # 死区
    y = np.where(np.abs(x) <= 0.2, 0.0, x - np.sign(x) * 0.2)
    axes[1].plot(x, y, color=PRIMARY, lw=2.0)
    axes[1].axvspan(-0.2, 0.2, color=ACCENT, alpha=0.15)
    axes[1].text(0, 0.28, "死区", ha="center", fontsize=10, color=ACCENT)
    axes[1].set_title("死区：小信号无响应")

    # 滞环
    x_up = np.linspace(-1.2, 1.2, 400)
    x_dn = np.linspace(1.2, -1.2, 400)
    y_up = np.where(x_up > 0.2, 1.0, -1.0)
    y_dn = np.where(x_dn < -0.2, -1.0, 1.0)
    axes[2].plot(x_up, y_up, color=PRIMARY, lw=2.0)
    axes[2].plot(x_dn, y_dn, color=SECONDARY, lw=2.0)
    axes[2].axhline(0, color=OKABE_ITO["grey"], lw=0.6)
    axes[2].annotate("上行开关 $+0.2$", xy=(0.2, 0.6), xytext=(0.35, 0.35),
                     fontsize=9, color=PRIMARY)
    axes[2].annotate("下行开关 $-0.2$", xy=(-0.2, -0.6), xytext=(-1.15, -0.35),
                     fontsize=9, color=SECONDARY)
    axes[2].set_title("滞环：输出还取决于历史方向")

    for ax in axes:
        ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)
        ax.axvline(0, color=OKABE_ITO["grey"], lw=0.6)
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.set_xlabel("输入")
        ax.set_ylabel("输出")
        ax.grid(True, linestyle="--", alpha=0.45)

    fig.tight_layout()
    return save_svg(fig, "5.32", "nonlinear-shapes", output_dir)


def _robust_loop(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph robustloop {
  rankdir=LR;
  graph [label="鲁棒控制回路：标称对象之外再包一层不确定性 Δ", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=12, margin="0.12,0.06"];
  edge [fontsize=10];

  R [label="r"];
  S1 [shape=circle, label="+", width=0.4, fixedsize=true];
  K [label="控制器 K"];
  S2 [shape=circle, label="+", width=0.4, fixedsize=true];
  P [label="标称对象 P"];
  Y [label="y"];
  D [label="Δ\\n不确定性", style="rounded,dashed", fontcolor="#D55E00"];
  DIST [label="d 外扰"];

  R -> S1;
  S1 -> K;
  K -> S2;
  S2 -> P;
  P -> Y;
  Y -> S1 [constraint=false, label="反馈"];
  K -> D [style=dashed, label="u", constraint=false, color="#D55E00"];
  D -> S2 [style=dashed, color="#D55E00"];
  DIST -> S2 [style=dotted];
}
"""
    return save_dot(dot_source, "5.32", "robust-loop", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _nonlinear_shapes(output_dir),
        _robust_loop(output_dir),
    ]
