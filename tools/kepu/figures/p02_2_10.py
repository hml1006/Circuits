"""2.10 信号处理：调理链框图、四种滤波响应、采样保持时序。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.10"]


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=9):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=color,
                           lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=3)


def _arrow(ax, p0, p1, color="#333333", style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11,
                                 color=color, lw=1.1, zorder=4))


def _chain(ax):
    blocks = [
        ("传感器\n/ 前端", 0.02),
        ("抗混叠\n低通", 0.24),
        ("可编程增益\n/ 缓冲", 0.46),
        ("采样保持\n(模拟开关)", 0.68),
        ("ADC", 0.90),
    ]
    for text, x in blocks:
        _box(ax, x, 0.38, 0.18, 0.34, text, fs=8.3)
    for i in range(len(blocks) - 1):
        _arrow(ax, (blocks[i][1] + 0.18, 0.55), (blocks[i + 1][1], 0.55))
    ax.text(0.59, 0.20, "时钟控制开关", ha="center", fontsize=8.2,
            color=OKABE_ITO["grey"])
    _arrow(ax, (0.77, 0.24), (0.77, 0.36), color=OKABE_ITO["grey"], style="-|>")
    ax.set_xlim(0, 1.09)
    ax.set_ylim(0.12, 0.82)
    ax.axis("off")
    ax.set_title("(a) ADC 前的信号调理链", fontsize=10)


def _filters(ax):
    w = np.logspace(-1.2, 1.2, 800)
    lpf = 1 / np.sqrt(1 + w**2)
    hpf = w / np.sqrt(1 + w**2)
    band = lpf * hpf * 2
    q = 1.8
    notch = np.abs((1 - w**2) / (1 - w**2 + 1j * w / q))
    ax.semilogx(w, 20 * np.log10(lpf), color=PRIMARY, label="低通")
    ax.semilogx(w, 20 * np.log10(hpf), color=SECONDARY, label="高通")
    ax.semilogx(w, 20 * np.log10(band), color=ACCENT, label="带通")
    ax.semilogx(w, 20 * np.log10(notch), color=OKABE_ITO["reddish_purple"],
                ls="--", label="带阻")
    ax.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.axhline(-3, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.text(1.08, -3.6, "-3 dB", fontsize=8, color=OKABE_ITO["grey"])
    ax.set_xlim(10**-1.2, 10**1.2)
    ax.set_ylim(-45, 5)
    ax.set_xlabel("归一化频率 $f/f_c$")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8, ncol=2)
    ax.set_title("(b) 四种基本滤波响应的分工", fontsize=10)


def _sample_hold(ax):
    fs = 12e3
    f = 1.1e3
    t = np.linspace(0, 2.0e-3, 4000)
    vin = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t)
    ts = np.arange(0, 2.0e-3, 1 / fs)
    vs = np.sin(2 * np.pi * f * ts) + 0.35 * np.sin(2 * np.pi * 4 * f * ts)
    t_edges = np.arange(len(vs) + 1) / fs
    ax.plot(t * 1e3, vin, color=OKABE_ITO["grey"], lw=1.0, label="输入")
    ax.step(t_edges * 1e3, np.r_[vs, vs[-1]], where="post", color=PRIMARY,
            lw=1.3, label="保持输出")
    ax.plot(ts * 1e3, vs, "o", ms=3.2, color=SECONDARY, label="采样点")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-1.6, 1.7)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=3)
    ax.annotate("孔径时间", xy=(0.165, 1.15), xytext=(0.03, 1.40),
                fontsize=8, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.8))
    ax.set_title("(c) 采样保持：采一下、顶一拍", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.7))
    _chain(axes[0])
    _filters(axes[1])
    _sample_hold(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.10", "signal-chain-filter-sh", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_panels(output_dir)]
