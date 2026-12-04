"""4.30 带隙基准源：核心信号流、CTAT/PTAT 温度曲线与启动简并点。"""

from pathlib import Path

import numpy as np

from common import ACCENT, PRIMARY, SECONDARY, OKABE_ITO, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.30"]

CORE = r"""
digraph bgr {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  start [label="启动电路\nforce 初始电流", fillcolor="#FFF4E0", color="#D55E00"];
  pair  [label="Q1 : Q2 = 1 : N\n$\\Delta V_{BE}=V_T\\ln N$"];
  res   [label="R1\n$I_{PTAT}=\\Delta V_{BE}/R_1$"];
  mirror[label="运放 + 电流镜\n强制两路等流"];
  sum   [label="$V_{BE}+I_{PTAT}R_2$\nVREF≈1.25 V", fillcolor="#E8F5EE", color="#009E73"];

  pair -> res -> mirror -> sum;
  pair -> sum [label="VBE（CTAT）", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  start -> mirror [label="打破零电流", style=dashed, color="#999999", fontcolor="#777777"];
}
"""


def _temperature(ax):
    t_c = np.linspace(-40, 125, 400)
    t_k = t_c + 273.15

    vbe = 0.65 - 2.0e-3 * (t_k - 300) - 8e-7 * (t_k - 300) ** 2
    vptat = 23 * 8.617e-5 * t_k
    vref = vbe + vptat

    ax.plot(t_c, vbe, color=PRIMARY, lw=2.0, label="$V_{BE}$（CTAT，约 -2 mV/°C）")
    ax.plot(t_c, vptat, color=SECONDARY, lw=2.0, label="$K V_T$（PTAT，约 +2.0 mV/°C）")
    ax.plot(t_c, vref, color=ACCENT, lw=2.4, label="$V_{REF}=V_{BE}+KV_T$")

    i27 = np.argmin(np.abs(t_c - 27))
    ax.plot([27], [vref[i27]], "o", color=ACCENT)
    ax.annotate(f"27 °C：{vref[i27]:.3f} V", xy=(27, vref[i27]), xytext=(45, 1.31),
                fontsize=9, color=ACCENT,
                arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax.text(-38, 1.335, "两条相反斜率的线相加，室温附近最平", fontsize=9, color="#555555")
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("电压 (V)")
    ax.set_xlim(-40, 125)
    ax.set_ylim(0.35, 1.38)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("CTAT 与 PTAT 加权：一阶零温度系数", fontsize=10)


def _startup(ax):
    current = np.linspace(0, 1.6, 400)
    consumed = current
    generated = np.tanh(3.0 * current)

    ax.plot(current, consumed, color=OKABE_ITO["grey"], ls="--", lw=1.4, label="环路消耗 $I$")
    ax.plot(current, generated, color=PRIMARY, lw=2.0, label="电路产生 $I(I)$")
    ax.plot([0], [0], "o", color=SECONDARY, ms=6)
    ax.plot([1.0], [1.0], "o", color=ACCENT, ms=6)
    ax.annotate("零电流简并点\n（上电可能停在这里）", xy=(0.02, 0.02), xytext=(0.18, 0.55),
                fontsize=9, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.annotate("正常工作点", xy=(1.0, 1.0), xytext=(1.05, 0.55), fontsize=9, color=ACCENT,
                arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax.annotate("", xy=(0.72, 0.72), xytext=(0.12, 0.12),
                arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 2.0,
                            "connectionstyle": "arc3,rad=-0.25"})
    ax.text(0.22, 0.80, "启动电路推一把", fontsize=9, color=OKABE_ITO["orange"])
    ax.set_xlabel("归一化偏置电流 $I/I_{op}$")
    ax.set_ylabel("归一化环路电流")
    ax.set_xlim(0, 1.6)
    ax.set_ylim(0, 1.35)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, prop={"size": 9})
    ax.set_title("启动电路：把工作点从 0 推到有源区", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5),
                                   gridspec_kw={"wspace": 0.26, "width_ratios": [1.2, 1.0]})
    _temperature(ax1)
    _startup(ax2)
    fig.tight_layout()

    return [
        save_dot(CORE, "4.30", "bandgap-core", output_dir),
        save_svg(fig, "4.30", "bandgap-temp-startup", output_dir),
    ]
