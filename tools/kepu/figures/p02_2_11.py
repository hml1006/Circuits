"""2.11 波形发生：振荡器起振与文氏桥 RC 选频。"""

from pathlib import Path

import numpy as np

from matplotlib.ticker import NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.11"]


def _startup(ax):
    t = np.linspace(0, 12, 4000)
    amp = 1.0 / (1.0 + (1.0 / 0.02 - 1.0) * np.exp(-t / 1.1))
    wave = amp * np.sin(2 * np.pi * 1.5 * t)

    ax.plot(t, wave, color=PRIMARY, linewidth=0.9)
    ax.plot(t, amp, color=SECONDARY, linestyle="--", linewidth=1.2, label="振幅包络")
    ax.plot(t, -amp, color=SECONDARY, linestyle="--", linewidth=1.2)
    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax.axhline(-1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax.annotate(
        "起振：$|AF|>1$\n振幅按指数增长",
        xy=(2.2, 0.55),
        xytext=(0.3, 1.40),
        fontsize=8.5,
        color=PRIMARY,
        va="top",
        arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9),
    )
    ax.annotate(
        "平衡：$|AF|=1$\n稳幅到固定幅度",
        xy=(9.0, 1.0),
        xytext=(6.6, 1.40),
        fontsize=8.5,
        color=SECONDARY,
        va="top",
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.set_xlim(0, 12)
    ax.set_ylim(-1.25, 1.45)
    ax.set_xlabel("时间 $t/\\tau$（归一化）")
    ax.set_ylabel("输出幅度 (归一化)")
    ax.set_title("(a) 起振不是一蹴而就：先放大，再稳幅")
    ax.grid(True, linestyle="--")


def _wien(ax):
    x = np.logspace(-1.2, 1.2, 800)
    f = 1.0 / (3.0 + 1j * (x - 1.0 / x))
    mag = np.abs(f)
    phase = np.degrees(np.angle(f))

    ax.semilogx(x, mag, color=PRIMARY, label="$|F|$")
    ax.axvline(1.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.axhline(1 / 3, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.plot([1.0], [1 / 3], "o", color=SECONDARY, markersize=6)
    ax.annotate(
        "$f_0$ 处 $|F|=1/3$\n相移为 $0^\\circ$",
        xy=(1.0, 1 / 3),
        xytext=(1.35, 0.22),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.set_xlim(10 ** -1.2, 10 ** 1.2)
    ax.set_ylim(0, 0.42)
    ax.set_xlabel("频率 $f/f_0$")
    ax.set_ylabel("反馈系数 $|F|$")
    ax.set_title("(b) 文氏桥选频：只有 $f_0$ 处相移为零")
    ax.grid(True, which="both", linestyle="--")

    ax_p = ax.twinx()
    ax_p.semilogx(x, phase, color=ACCENT, linestyle="-.", linewidth=1.2, label="相移")
    ax_p.axhline(0, color=ACCENT, linewidth=0.8)
    ax_p.set_ylim(-95, 95)
    ax_p.set_ylabel("相移 (°)")
    ax_p.text(0.18, 72, "相移曲线", fontsize=8, color=ACCENT)

    ax.set_xticks([0.1, 1.0, 10.0])
    ax.set_xticklabels(["0.1", "1", "10"])
    ax.xaxis.set_minor_formatter(NullFormatter())


def _rc_oscillator(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10.8, 3.9))

    _startup(ax_a)
    _wien(ax_b)

    fig.tight_layout()
    return save_svg(fig, "2.11", "oscillator-startup-rc", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_rc_oscillator(output_dir)]
