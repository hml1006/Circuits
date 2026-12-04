"""5.30 采样控制系统：采样-数字-保持环路与零阶保持波形。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["5.30"]


def _loop_diagram(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph samplingloop {
  rankdir=LR;
  graph [label="采样控制系统：连续量 → 离散算法 → 零阶保持 → 连续对象", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=12, margin="0.12,0.06"];
  edge [fontsize=10];

  R [label="r(t)"];
  S1 [shape=circle, label="+", width=0.4, fixedsize=true];
  SAMP [shape=box, label="采样器\\n(ADC)\\n周期 T", style="rounded,dashed"];
  DIG [label="数字控制器\\nPID / 差分方程"];
  ZOH [label="零阶保持\\n(ZOH / PWM)"];
  P [label="连续对象\\nGp(s)"];
  Y [label="y(t)"];

  R -> S1;
  S1 -> SAMP [label="e(t)"];
  SAMP -> DIG [label="e(k)"];
  DIG -> ZOH [label="u(k)"];
  ZOH -> P [label="u(t) 阶梯"];
  P -> Y;
  Y -> S1 [constraint=false, label="反馈"];
}
"""
    return save_dot(dot_source, "5.30", "sampling-loop", output_dir)


def _zoh_wave(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    T = 0.5
    t = np.linspace(0, 5.2, 1200)
    y = np.sin(1.4 * t)
    ks = np.arange(0, 5.2, T)
    yk = np.sin(1.4 * ks)

    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.plot(t, y, color=OKABE_ITO["grey"], lw=1.6, linestyle="--", label="连续信号")
    ax.step(ks, yk, where="post", color=PRIMARY, lw=2.0,
            label="零阶保持输出（阶梯）")
    ax.plot(ks, yk, "o", color=SECONDARY, ms=5.5, label="采样时刻 $kT$")

    for k in ks[:6]:
        ax.axvline(k, color=ACCENT, lw=0.7, linestyle=":", alpha=0.6)
    ax.annotate("", xy=(T, -1.15), xytext=(0, -1.15),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax.text(T / 2, -1.34, "采样周期 $T$", ha="center", fontsize=9.5, color=ACCENT)
    ax.annotate("保持值直到下一拍\n平均滞后约 $T/2$", xy=(2.25, np.sin(1.4 * 2.0)),
                xytext=(3.0, -0.55), fontsize=9.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.set_xlim(0, 5.2)
    ax.set_ylim(-1.5, 1.3)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅值")
    ax.set_title("零阶保持把离散样本变成阶梯信号，代价是 $T/2$ 的平均延迟")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()

    return save_svg(fig, "5.30", "zoh-staircase", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _loop_diagram(output_dir),
        _zoh_wave(output_dir),
    ]
