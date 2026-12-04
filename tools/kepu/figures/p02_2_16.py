"""2.16 AGC：环路框图与增益/输出响应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.16"]

DOT = r"""
digraph agc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  vin  [label="输入\nRF / IF"];
  vga  [label="可变增益放大器\nVGA"];
  vout [label="输出\n幅度稳定"];
  det  [label="峰值检测\n/ 对数检波"];
  err  [label="误差放大\nVdet - Vref", fillcolor="#FCE9D6", color="#D55E00"];
  lf   [label="环路滤波\n(快充慢放)", fillcolor="#E3F1E9", color="#009E73"];
  ref  [label="参考电压\nVref", shape=plaintext, style=""];

  vin -> vga;
  vga -> vout;
  vout -> det [label="取样"];
  det -> err;
  ref -> err;
  err -> lf [label="误差"];
  lf -> vga [label="控制电压 Vc", constraint=false];
}
"""


def _gain_curve(ax):
    """线性 dB 控制的增益曲线（以 AD603 量级为例）。"""
    vc = np.linspace(0, 1.0, 400)
    gmax, slope = 30.0, 40.0
    gain = gmax - slope * vc
    ax.plot(vc, gain, color=PRIMARY, lw=1.8)
    ax.axhline(0, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax.annotate("斜率 40 dB/V\n（线性 dB 控制）", xy=(0.55, 8), xytext=(0.42, -14),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(0.03, -12, "控制电压越高，增益越低", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-14, 34)
    ax.set_xlabel("控制电压 $V_c$ (V)")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.set_title("(a) VGA 的增益控制曲线", fontsize=10)


def _envelope(ax):
    """输入阶跃下，输出包络的建立与释放。"""
    t = np.linspace(0, 14, 3000)
    pin = np.where(t < 1, -80.0, np.where(t < 8, -20.0, -80.0))
    out = np.zeros_like(t)
    out[t < 1] = 0.0
    up = (t >= 1) & (t < 8)
    out[up] = 60.0 * np.exp(-(t[up] - 1.0) / 0.35)
    down = t >= 8
    out[down] = -60.0 * np.exp(-(t[down] - 8.0) / 2.2)
    out = np.clip(out, -85, 65)

    ax.plot(t, pin, color=OKABE_ITO["grey"], ls="--", lw=1.2, label="输入功率")
    ax.plot(t, out, color=PRIMARY, lw=1.5, label="输出包络")
    ax.axhline(0, color=ACCENT, ls=":", lw=0.9)
    ax.annotate("建立时间 $t_{attack}$\n快速压回 0 dBm", xy=(1.35, 8), xytext=(2.1, 32),
                fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("释放时间 $t_{release}$\n慢慢恢复增益", xy=(9.6, -28), xytext=(10.2, -62),
                fontsize=8.2, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.set_xlim(0, 14)
    ax.set_ylim(-88, 68)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("功率 (dBm)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("(b) 输入突变 60 dB，输出被“拉回”设定值", fontsize=10)


def _response(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 3.8))
    _gain_curve(ax1)
    _envelope(ax2)
    fig.tight_layout()
    return save_svg(fig, "2.16", "agc-response", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "2.16", "agc-loop", output_dir),
        _response(output_dir),
    ]
