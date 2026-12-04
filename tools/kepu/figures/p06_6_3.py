"""6.3 射频天线与传播：方向图/匹配带宽与链路预算/路径损耗。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.3"]


def _pattern_and_vswr(output_dir: Path | None) -> Path:
    """左：偶极子与贴片方向图；右：|S11|<-10 dB 定义的带宽。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 4.4))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    ax2 = fig.add_subplot(1, 2, 2)

    theta = np.linspace(-np.pi, np.pi, 1441)
    dipole = np.abs(np.cos(np.pi / 2 * np.cos(theta)) / np.maximum(np.sin(theta), 1e-6))
    dipole = dipole / dipole.max()
    patch = np.abs(np.cos(theta)) ** 1.5
    patch = patch / patch.max()

    ax1.plot(theta, dipole, color=PRIMARY, lw=1.8, label="半波偶极子（全向）")
    ax1.plot(theta, patch, color=SECONDARY, lw=1.8, label="微带贴片（宽边）")
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_ylim(0, 1.05)
    ax1.set_yticks([0.5, 1.0])
    ax1.set_yticklabels(["", ""])
    ax1.set_title("方向图：能量往哪里去", pad=14)
    ax1.legend(loc="lower left", bbox_to_anchor=(-0.18, -0.18), fontsize=8)

    f = np.linspace(2.2, 2.7, 800)
    s11 = -28 + 18 * ((f - 2.45) / 0.12) ** 2
    s11 = np.minimum(s11, -2)
    ax2.plot(f, s11, color=PRIMARY, lw=1.8)
    ax2.axhline(-10, color=SECONDARY, ls="--", lw=1.0)
    ax2.fill_between(f, -30, s11, where=(s11 < -10), color=ACCENT, alpha=0.15)
    ax2.text(2.3, -9.0, "|S11| = -10 dB", color=SECONDARY, fontsize=8.5)
    ax2.annotate("带宽 = 曲线低于 -10 dB 的频段", xy=(2.45, -20), xytext=(2.5, -24),
                 fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.set_xlim(2.2, 2.7)
    ax2.set_ylim(-30, -2)
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("|S11| (dB)")
    ax2.set_title("匹配带宽：工程上以 -10 dB 为界")
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.3", "6-3-pattern-vswr", output_dir)


def _link_and_path(output_dir: Path | None) -> Path:
    """左：链路预算瀑布；右：自由空间与地面两径的路径损耗。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.4))

    # (a) 链路预算瀑布
    levels = [0, 20, 25, 27, -73, -76]
    names = ["Pt\n+20", "Gt\n+5", "Gr\n+2", "路径\n-100", "馈线\n-3"]
    for i in range(5):
        lo, hi = sorted((levels[i], levels[i + 1]))
        color = PRIMARY if levels[i + 1] >= levels[i] else SECONDARY
        ax1.bar(i + 0.5, hi - lo, bottom=lo, width=0.62, color=color, alpha=0.35,
                edgecolor=color)
        if i < 4:
            ax1.plot([i + 0.81, i + 1.19], [levels[i + 1], levels[i + 1]],
                     color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax1.axhline(-96, color=SECONDARY, ls="--", lw=1.2)
    ax1.axhline(-76, color=ACCENT, ls="--", lw=1.0, alpha=0.8)
    ax1.annotate("", xy=(5.55, -76), xytext=(5.55, -96),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.4))
    ax1.text(5.7, -88, "裕量\n20 dB", color=ACCENT, fontsize=9, va="center")
    ax1.text(-0.25, -96, "灵敏度 -96 dBm", color=SECONDARY, fontsize=8, va="bottom")
    ax1.text(-0.25, -76, "Pr = -76 dBm", color=ACCENT, fontsize=8, va="bottom")
    ax1.set_xticks(np.arange(5) + 0.5)
    ax1.set_xticklabels(names, fontsize=8.5)
    ax1.set_xlim(-0.3, 6.4)
    ax1.set_ylim(-110, 35)
    ax1.set_ylabel("功率 (dBm)")
    ax1.set_title("链路预算：逐项加减，最后看裕量")
    ax1.grid(True, axis="y", ls="--")

    # (b) 路径损耗
    d = np.logspace(0, 3, 600)
    lam = 0.125
    fspl = 20 * np.log10(4 * np.pi * d / lam)
    h1, h2 = 3.0, 1.0
    dbreak = 4 * np.pi * h1 * h2 / lam
    tworay = np.where(d <= dbreak, fspl, fspl + 20 * np.log10(d / dbreak))
    ax2.semilogx(d, fspl, color=PRIMARY, lw=1.8, label="自由空间：20 dB/decade")
    ax2.semilogx(d, tworay, color=SECONDARY, lw=1.8, label="地面两径：约 40 dB/decade")
    ax2.axvline(dbreak, color=OKABE_ITO["grey"], ls="--", lw=1.0)
    ax2.text(dbreak * 1.1, 58, "断点", color=OKABE_ITO["grey"], fontsize=8.5)
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(30, 120)
    ax2.set_xlabel("距离 d (m)")
    ax2.set_ylabel("路径损耗 (dB)")
    ax2.set_title("传播：视距 d²，地面反射叠加后接近 d⁴")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(True, which="both", ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.3", "6-3-link-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_pattern_and_vswr(output_dir), _link_and_path(output_dir)]
