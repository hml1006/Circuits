"""2.12 稳压电源：线性稳压环路、Buck 拓扑、线性与开关效率对比。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.12"]


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=8.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=color,
                           lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=3)


def _arrow(ax, p0, p1, color="#333333", style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11,
                                 color=color, lw=1.1, linestyle=ls, zorder=4))


def _linear(ax):
    _box(ax, 0.02, 0.62, 0.16, 0.22, "V_ref\n(齐纳)", color=OKABE_ITO["grey"],
         fc="#F2F2F2")
    _box(ax, 0.26, 0.62, 0.18, 0.22, "误差放大")
    _box(ax, 0.50, 0.62, 0.20, 0.22, "调整管\n(线性区)", color=SECONDARY,
         fc="#FCE9D6")
    _box(ax, 0.22, 0.20, 0.24, 0.20, "取样 R1 / R2", color=OKABE_ITO["grey"],
         fc="#F7F7F7")

    _arrow(ax, (0.10, 0.62), (0.10, 0.46))
    _arrow(ax, (0.10, 0.46), (0.22, 0.30))
    _arrow(ax, (0.84, 0.32), (0.46, 0.30))
    _arrow(ax, (0.34, 0.40), (0.34, 0.62))
    _arrow(ax, (0.18, 0.73), (0.26, 0.73))
    _arrow(ax, (0.44, 0.73), (0.50, 0.73))
    _arrow(ax, (0.70, 0.73), (0.84, 0.73))
    ax.text(0.86, 0.79, "V_out", fontsize=9)
    ax.text(0.56, 0.89, "V_in", fontsize=8)
    _arrow(ax, (0.60, 0.88), (0.60, 0.84))
    _arrow(ax, (0.84, 0.66), (0.84, 0.34))
    ax.text(0.77, 0.42, "负载", fontsize=8)
    ax.text(0.50, 0.10, "多余压差全部变成热：$P=(V_{in}-V_{out})I$",
            ha="center", fontsize=8, color=SECONDARY)
    ax.set_xlim(0, 0.98)
    ax.set_ylim(0.06, 0.92)
    ax.axis("off")
    ax.set_title("(a) 线性稳压：调整管当可调电阻", fontsize=10)


def _buck(ax):
    _box(ax, 0.04, 0.62, 0.16, 0.22, "开关管\nPWM")
    _box(ax, 0.40, 0.62, 0.20, 0.22, "电感 L\n(储能)", color=ACCENT,
         fc="#E3F1E9")
    _box(ax, 0.66, 0.20, 0.16, 0.18, "C_out", color=OKABE_ITO["grey"],
         fc="#F7F7F7")
    _box(ax, 0.24, 0.20, 0.18, 0.18, "续流\n二极管", color=OKABE_ITO["grey"],
         fc="#F7F7F7")
    _box(ax, 0.42, 0.10, 0.20, 0.14, "PWM 控制", color=OKABE_ITO["grey"],
         fc="#F2F2F2", fs=8)

    _arrow(ax, (0.20, 0.73), (0.40, 0.73))
    _arrow(ax, (0.60, 0.73), (0.78, 0.73))
    ax.text(0.83, 0.78, "V_out", fontsize=9)
    _arrow(ax, (0.78, 0.66), (0.78, 0.38), color=SECONDARY, style="-")
    _arrow(ax, (0.30, 0.73), (0.30, 0.38), color=SECONDARY, style="-")
    ax.text(0.33, 0.47, "开关节点", fontsize=8, color=SECONDARY)
    ax.text(0.52, 0.38, "占空比 D", fontsize=8, color=OKABE_ITO["grey"])
    ax.text(0.50, 0.03, "$V_{out}=D\\,V_{in}$，电感把开关脉冲“抹平”",
            ha="center", fontsize=8, color=PRIMARY)
    ax.set_xlim(0, 0.98)
    ax.set_ylim(0.0, 0.92)
    ax.axis("off")
    ax.set_title("(b) Buck：开关 + 电感 + 电容", fontsize=10)


def _efficiency(ax):
    vin = np.linspace(5.5, 24, 400)
    vout = 5.0
    linear = 100 * vout / vin
    buck = 0.90 * 100 * np.ones_like(vin)
    ax.plot(vin, linear, color=SECONDARY, label="线性（5 V 输出）")
    ax.plot(vin, buck, color=PRIMARY, label="开关（典型 90%）")
    ax.set_xlabel("输入电压 $V_{in}$ (V)")
    ax.set_ylabel("效率 (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(5.5, 24)
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.annotate("压差越大，线性电源越亏", xy=(20, 25), xytext=(10.5, 55),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("(c) 效率：小压差线性可接受，大压差选开关", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.7))
    _linear(axes[0])
    _buck(axes[1])
    _efficiency(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.12", "regulator-topologies", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_panels(output_dir)]
