"""2.20 微带线与带状线：微带线截面场分布与特征阻抗随 W/h 的变化。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.20"]


def _field(output_dir: Path | None) -> Path:
    """微带线截面：场一部分在空气、一部分在介质中。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.2, 4.0))

    h = 1.0
    half = 3.2
    ax.add_patch(
        Rectangle((-half, -h), 2 * half, h, facecolor="#f0dfc8", edgecolor="none")
    )
    ax.add_patch(
        Rectangle((-half, -h - 0.10), 2 * half, 0.10, facecolor=OKABE_ITO["grey"], edgecolor="k")
    )
    ax.add_patch(
        Rectangle((-0.55, 0), 1.10, 0.10, facecolor=OKABE_ITO["orange"], edgecolor="k")
    )

    # 介质中的场线：从导体带下表面指向地平面
    for x in (-0.42, -0.15, 0.15, 0.42):
        ax.add_patch(
            FancyArrowPatch(
                (x, -0.02),
                (1.7 * x, -h + 0.06),
                connectionstyle="arc3,rad=-0.12",
                arrowstyle="-|>",
                mutation_scale=7,
                color=PRIMARY,
                linewidth=1.0,
                alpha=0.8,
            )
        )
    # 空气中的边缘场：绕到地平面边缘
    for x, rad in ((-0.55, 0.55), (0.55, -0.55)):
        ax.add_patch(
            FancyArrowPatch(
                (x, 0.10),
                (2.6 * np.sign(x), -h + 0.06),
                connectionstyle=f"arc3,rad={rad}",
                arrowstyle="-|>",
                mutation_scale=7,
                color=SECONDARY,
                linewidth=1.0,
                alpha=0.8,
            )
        )

    ax.text(-2.75, -0.50, "介质 $\\varepsilon_r$", fontsize=12, color="#7a4b1e")
    ax.text(2.05, 0.55, "空气 $\\varepsilon_r=1$", fontsize=12, color=SECONDARY)
    ax.text(-2.75, -1.22, "地平面", fontsize=11, color="black")
    ax.text(0.0, 0.28, "导体带", fontsize=11, ha="center")
    ax.annotate("", xy=(-0.55, -0.18), xytext=(0.55, -0.18),
                arrowprops=dict(arrowstyle="<->", color="black", linewidth=1.0))
    ax.text(0.0, -0.38, "$W$", fontsize=11, ha="center")
    ax.annotate("", xy=(1.15, 0), xytext=(1.15, -h),
                arrowprops=dict(arrowstyle="<->", color="black", linewidth=1.0))
    ax.text(1.25, -0.55, "$h$", fontsize=11)

    ax.annotate("电场既走介质，\n又走空气", xy=(1.9, -0.35), xytext=(2.15, -1.55),
                fontsize=9.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))
    ax.text(0.0, 0.92, "微带线截面：空气与介质共同决定 $\\varepsilon_{eff}$",
            fontsize=13, ha="center")
    ax.set_xlim(-3.3, 3.3)
    ax.set_ylim(-1.75, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")

    fig.tight_layout()
    return save_svg(fig, "2.20", "microstrip-field", output_dir)


def _z0(w_over_h: np.ndarray, er: float) -> np.ndarray:
    eeff = (er + 1) / 2 + (er - 1) / 2 / np.sqrt(1 + 12 / w_over_h)
    narrow = 60 / np.sqrt(eeff) * np.log(8 / w_over_h + w_over_h / 4)
    wide = 120 * np.pi / (
        np.sqrt(eeff) * (w_over_h + 1.393 + 0.667 * np.log(w_over_h + 1.444))
    )
    return np.where(w_over_h <= 1, narrow, wide)


def _impedance(output_dir: Path | None) -> Path:
    """特征阻抗随 W/h 变化，并标出 FR-4 上的 50 Ω 设计点。"""
    plt = setup_matplotlib()
    w = np.logspace(np.log10(0.1), np.log10(10), 600)

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    colors = [ACCENT, PRIMARY, SECONDARY]
    for er, color in zip((2.2, 4.4, 6.15), colors):
        ax.semilogx(w, _z0(w, er), color=color, label=f"$\\varepsilon_r$={er}")
    ax.axhline(50, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)

    w50 = 1.911
    ax.plot([w50], [50], "o", color=SECONDARY, markersize=7)
    ax.annotate(
        "FR-4：$W/h\\approx1.91$\n$h=1.6$ mm → $W\\approx3.1$ mm",
        xy=(w50, 50),
        xytext=(2.35, 78),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.text(0.12, 54, "50 $\\Omega$ 目标", fontsize=9, color=OKABE_ITO["grey"])

    ax.set_xlim(0.1, 10)
    ax.set_ylim(20, 160)
    ax.set_xticks([0.1, 0.3, 1, 3, 10])
    ax.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax.set_xlabel("归一化线宽 $W/h$")
    ax.set_ylabel("特征阻抗 $Z_0$ ($\\Omega$)")
    ax.set_title("线越宽阻抗越低；介电常数越大阻抗越低")
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="upper right")

    fig.tight_layout()
    return save_svg(fig, "2.20", "microstrip-impedance", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.20）：结构、设计流程、色散、不连续性与损耗
# ---------------------------------------------------------------------------

import matplotlib.patches as mp
from matplotlib.ticker import NullFormatter

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, save


def _eeff_vp(output_dir: Path | None) -> Path:
    """有效介电常数是空气与介质的折中；相速度随它开平方反比下降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    er = 4.4
    e_mid = (er + 1) / 2
    e_fr4 = 3.33

    ax1.add_patch(mp.Rectangle((1.0, 0.34), e_mid - 1.0, 0.32, facecolor=SKY, alpha=0.35, edgecolor="none"))
    ax1.add_patch(mp.Rectangle((e_mid, 0.34), er - e_mid, 0.32, facecolor=ORANGE, alpha=0.28, edgecolor="none"))
    ax1.plot([1.0, er], [0.50, 0.50], color="#333333", lw=1.2)
    for x in (1.0, e_mid, er):
        ax1.plot([x, x], [0.42, 0.58], color="#333333", lw=1.2)
    ax1.plot([e_fr4], [0.50], "o", color=SECONDARY, ms=7)
    ax1.text(1.0, 0.68, "空气 1", ha="center", fontsize=9)
    ax1.text(er, 0.68, "$\\varepsilon_r$=4.4", ha="center", fontsize=9)
    ax1.text(1.52, 0.50, "空气成分", ha="center", va="center", fontsize=8, color="#1f5f8b")
    ax1.text(3.85, 0.50, "介质成分", ha="center", va="center", fontsize=8, color="#8a5a00")
    ax1.text(e_mid, -0.10, "窄线极限\n$(\\varepsilon_r+1)/2=2.7$", ha="center", va="top", fontsize=8.5, color=PRIMARY)
    ax1.text(er, -0.10, "宽带极限", ha="center", va="top", fontsize=8.5, color=SECONDARY)
    ax1.annotate(
        "FR-4 常用线宽\n$W/h$=1.9：$\\varepsilon_{eff}$=3.33",
        xy=(e_fr4, 0.50),
        xytext=(1.45, 0.95),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(0.75, 4.8)
    ax1.set_ylim(-0.55, 1.15)
    ax1.set_yticks([])
    ax1.set_xticks([1, 2, 3, 4])
    ax1.set_xlabel("有效介电常数 $\\varepsilon_{eff}$")
    ax1.set_title("折中：夹在 1 与 $\\varepsilon_r$ 之间", fontsize=10)

    eps = np.linspace(1, 10, 400)
    vp = 3e8 / np.sqrt(eps) / 1e8
    ax2.plot(eps, vp, color=PRIMARY, lw=1.8)
    for e, v, lab, off in (
        (1.0, 3.0, "空气：3.0", (10, -2)),
        (2.25, 2.0, "典型量级 2.0", (10, 8)),
        (3.33, 1.64, "FR-4：1.64", (12, -2)),
    ):
        ax2.plot([e], [v], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(e, v), xytext=off, textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(1, 10)
    ax2.set_ylim(0.8, 3.4)
    ax2.set_xlabel("有效介电常数 $\\varepsilon_{eff}$")
    ax2.set_ylabel("相速度 $v_p$ ($10^8$ m/s)")
    ax2.grid(True, ls="--")
    ax2.set_title("介电常数越大，相速度越慢", fontsize=10)
    return save(fig, "2.20", "eeff-vp", output_dir)


def _microstrip_design(output_dir: Path | None) -> Path:
    """设计公式：ε_eff 随 W/h 的折中曲线，以及从 Z0、εr、h 反解线宽的流程。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    w = np.logspace(np.log10(0.1), np.log10(10), 500)
    for er, c in zip((2.2, 4.4), (ACCENT, PRIMARY)):
        eeff = (er + 1) / 2 + (er - 1) / 2 / np.sqrt(1 + 12 / w)
        ax1.semilogx(w, eeff, color=c, lw=1.7, label="$\\varepsilon_r$=%s" % er)
    ax1.axhline(4.4, color=PRIMARY, ls=":", lw=0.9)
    ax1.axhline(2.7, color=PRIMARY, ls=":", lw=0.9)
    ax1.text(0.115, 4.5, "宽带极限 $\\varepsilon_r$=4.4", fontsize=8.5, color=PRIMARY)
    ax1.text(0.115, 2.38, "窄带极限 $(\\varepsilon_r+1)/2$=2.7", fontsize=8.5, color=PRIMARY)
    ax1.plot([1.91], [3.33], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "FR-4：$W/h$=1.91，$\\varepsilon_{eff}$=3.33",
        xy=(1.91, 3.33),
        xytext=(0.75, 5.35),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(0.1, 10)
    ax1.set_ylim(1.6, 6.6)
    ax1.set_xticks([0.1, 0.3, 1, 3, 10])
    ax1.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax1.set_xlabel("归一化线宽 $W/h$")
    ax1.set_ylabel("有效介电常数 $\\varepsilon_{eff}$")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("线越宽，$\\varepsilon_{eff}$ 越靠近 $\\varepsilon_r$", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    boxes = [
        (8.8, "$Z_0=50\\ \\Omega$，$\\varepsilon_r=4.4$\n$h=1.6$ mm", "#EAF2F8", PRIMARY),
        (7.0, "算中间量 $A$：\n$A=1.53$", "#EAF2F8", PRIMARY),
        (5.2, "判断 $W/h\\leq 2$？\n满足，用窄带式", "#FFF4E0", ORANGE),
        (3.4, "解出线宽比：\n$W/h=1.91$", "#EAF2F8", PRIMARY),
        (1.6, "换回实际线宽：\n$W=1.91\\times1.6=3.1$ mm", "#E8F5EE", GREEN),
    ]
    for y, txt, fc, ec in boxes:
        ax2.add_patch(
            mp.FancyBboxPatch(
                (1.0, y - 0.62),
                8.0,
                1.24,
                boxstyle="round,pad=0.05,rounding_size=0.2",
                facecolor=fc,
                edgecolor=ec,
                lw=1.2,
            )
        )
        ax2.text(5.0, y, txt, ha="center", va="center", fontsize=9)
    for y0 in (8.8, 7.0, 5.2, 3.4):
        arrow(ax2, (5.0, y0 - 0.66), (5.0, y0 - 1.14), color="#333333", lw=1.2)
    ax2.set_title("设计流程：从目标阻抗反解线宽", fontsize=10)
    return save(fig, "2.20", "microstrip-design", output_dir)


def _microstrip_dispersion(output_dir: Path | None) -> Path:
    """ε_eff 随频率上升趋向 ε_r；FR-4 50 Ω 线的 f_p 约 12.4 GHz。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    er, eeff0, z0, h = 4.4, 3.33, 50.0, 1.6e-3
    mu0 = 4e-7 * np.pi
    fp = z0 / (2 * mu0 * h)
    g = 1.0
    f = np.logspace(8, 11, 500)
    eeff = er - (er - eeff0) / (1 + g * (f / fp) ** 2)
    ax.semilogx(f / 1e9, eeff, color=PRIMARY, lw=2.0, label="$\\varepsilon_{eff}(f)$")
    ax.axhline(er, color=SECONDARY, ls="--", lw=1.0)
    ax.axhline(eeff0, color=GREY, ls=":", lw=1.0)
    ax.axvline(fp / 1e9, color=ORANGE, ls="--", lw=1.0)
    ax.text(95, er + 0.04, "高频极限 $\\varepsilon_r$=4.4", ha="right", fontsize=9, color=SECONDARY)
    ax.text(0.11, eeff0 - 0.11, "低频值 $\\varepsilon_{eff}(0)$=3.33", fontsize=9, color="#555555")
    ax.annotate(
        "$f_p\\approx$12.4 GHz\n($h$=1.6 mm，$Z_0$=50 $\\Omega$)",
        xy=(fp / 1e9, 3.865),
        xytext=(17, 3.42),
        fontsize=9,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.plot([10], [3.75], "o", color=PRIMARY, ms=5)
    ax.annotate("10 GHz：3.75", xy=(10, 3.75), xytext=(-88, -20), textcoords="offset points", fontsize=9, color=PRIMARY)
    ax.set_xlim(0.1, 100)
    ax.set_ylim(3.1, 4.65)
    ax.set_xticks([0.1, 1, 10, 100])
    ax.set_xticklabels(["0.1", "1", "10", "100"])
    ax.set_xlabel("频率 (GHz，对数刻度)")
    ax.set_ylabel("有效介电常数 $\\varepsilon_{eff}$")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("频率越高，场越挤进介质，$\\varepsilon_{eff}$ 从 3.33 爬向 4.4", fontsize=10)
    return save(fig, "2.20", "microstrip-dispersion", output_dir)


def _fr4_example(output_dir: Path | None) -> Path:
    """算一遍：FR-4 上设计 50 Ω 微带线，W≈3.1 mm，回代得 49.8 Ω。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    h, w = 1.6, 3.1
    ax1.add_patch(mp.Rectangle((-3.6, -h), 7.2, h, facecolor="#f0dfc8", edgecolor="none"))
    ax1.add_patch(mp.Rectangle((-3.6, -h - 0.18), 7.2, 0.18, facecolor=GREY, edgecolor="k"))
    ax1.add_patch(mp.Rectangle((-w / 2, 0), w, 0.09, facecolor=ORANGE, edgecolor="k"))
    ax1.annotate("", xy=(-w / 2, 0.42), xytext=(w / 2, 0.42), arrowprops=dict(arrowstyle="<->", color="black", lw=1.0))
    ax1.text(0, 0.55, "$W$=3.1 mm", ha="center", fontsize=9)
    ax1.annotate("", xy=(3.3, 0), xytext=(3.3, -h), arrowprops=dict(arrowstyle="<->", color="black", lw=1.0))
    ax1.text(3.42, -1.0, "$h$=1.6\nmm", fontsize=9)
    ax1.text(-3.4, -0.8, "FR-4\n$\\varepsilon_r$=4.4", fontsize=9.5, color="#7a4b1e")
    ax1.text(-3.4, -h - 0.5, "地平面", fontsize=9)
    ax1.set_xlim(-3.8, 4.6)
    ax1.set_ylim(-2.35, 1.0)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("截面尺寸（按比例，$W/h$=1.94）", fontsize=10)

    wgrid = np.logspace(np.log10(0.3), np.log10(6), 400)
    ax2.semilogx(wgrid, _z0(wgrid, 4.4), color=PRIMARY, lw=1.8, label="$\\varepsilon_r$=4.4")
    ax2.axhline(50, color=GREY, ls="--", lw=1.0)
    ax2.plot([1.91], [50], "o", color=SECONDARY, ms=7)
    ax2.annotate(
        "$W/h$=1.91\n$W$=3.1 mm",
        xy=(1.91, 50),
        xytext=(0.33, 82),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax2.plot([1.94], [49.8], "s", color=GREEN, ms=5)
    ax2.annotate(
        "回代 49.8 $\\Omega$",
        xy=(1.94, 49.8),
        xytext=(2.4, 32),
        fontsize=8.5,
        color=GREEN,
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9),
    )
    ax2.text(0.32, 53, "50 $\\Omega$ 目标线", fontsize=8.5, color="#555555")
    ax2.text(0.32, 96, "$A$=1.53，$8e^A/(e^{2A}-2)$=1.91", fontsize=8.5, color="#333333")
    ax2.set_xlim(0.3, 6)
    ax2.set_ylim(20, 110)
    ax2.set_xticks([0.3, 1, 2, 4, 6])
    ax2.set_xticklabels(["0.3", "1", "2", "4", "6"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("归一化线宽 $W/h$")
    ax2.set_ylabel("特征阻抗 $Z_0$ ($\\Omega$)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax2.set_title("设计点与回代验证", fontsize=10)
    return save(fig, "2.20", "fr4-50ohm-example", output_dir)


def _stripline_field(output_dir: Path | None) -> Path:
    """带状线场全在介质里（纯 TEM），微带线场一半在空气里（准 TEM）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6)

    def microstrip(ax):
        h = 1.0
        ax.add_patch(mp.Rectangle((-2.0, -h), 4.0, h, facecolor="#f0dfc8", edgecolor="none"))
        ax.add_patch(mp.Rectangle((-2.0, -h - 0.1), 4.0, 0.1, facecolor=GREY, edgecolor="k"))
        ax.add_patch(mp.Rectangle((-0.5, 0), 1.0, 0.09, facecolor=ORANGE, edgecolor="k"))
        for x in (-0.35, -0.12, 0.12, 0.35):
            ax.add_patch(
                FancyArrowPatch(
                    (x, -0.02),
                    (1.5 * x, -h + 0.06),
                    connectionstyle="arc3,rad=-0.1",
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=PRIMARY,
                    lw=0.9,
                )
            )
        for x, rad in ((-0.5, 0.5), (0.5, -0.5)):
            ax.add_patch(
                FancyArrowPatch(
                    (x, 0.09),
                    (1.7 * np.sign(x), -h + 0.06),
                    connectionstyle="arc3,rad=%s" % rad,
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=SECONDARY,
                    lw=0.9,
                )
            )
        ax.text(-1.85, -0.55, "介质 $\\varepsilon_r$", fontsize=9.5, color="#7a4b1e")
        ax.text(0.7, 0.42, "空气 $\\varepsilon_r$=1", fontsize=9, color=SECONDARY)
        ax.text(-1.85, -1.28, "地平面", fontsize=9)
        ax.text(0, 0.24, "导体带", ha="center", fontsize=9)
        ax.set_title("微带线：准 TEM（场分在空气与介质）", fontsize=9.5)

    def stripline(ax):
        b = 1.2
        ax.add_patch(mp.Rectangle((-2.0, -b / 2), 4.0, b, facecolor="#f0dfc8", edgecolor="none"))
        ax.add_patch(mp.Rectangle((-2.0, b / 2), 4.0, 0.1, facecolor=GREY, edgecolor="k"))
        ax.add_patch(mp.Rectangle((-2.0, -b / 2 - 0.1), 4.0, 0.1, facecolor=GREY, edgecolor="k"))
        ax.add_patch(mp.Rectangle((-0.5, -0.045), 1.0, 0.09, facecolor=ORANGE, edgecolor="k"))
        for x in (-0.35, -0.12, 0.12, 0.35):
            ax.add_patch(
                FancyArrowPatch(
                    (x, 0.05),
                    (1.25 * x, b / 2 - 0.02),
                    connectionstyle="arc3,rad=0.1",
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=PRIMARY,
                    lw=0.9,
                )
            )
            ax.add_patch(
                FancyArrowPatch(
                    (x, -0.05),
                    (1.25 * x, -b / 2 + 0.02),
                    connectionstyle="arc3,rad=-0.1",
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=PRIMARY,
                    lw=0.9,
                )
            )
        ax.text(-1.85, b / 2 + 0.18, "上地平面", fontsize=9)
        ax.text(-1.85, -b / 2 - 0.36, "下地平面", fontsize=9)
        ax.text(-1.85, 0.28, "介质 $\\varepsilon_r$", fontsize=9.5, color="#7a4b1e")
        ax.text(0, 0.12, "导体带", ha="center", fontsize=9)
        ax.text(1.95, -0.42, "场全在介质中", ha="right", fontsize=8.5, color=PRIMARY)
        ax.set_title("带状线：纯 TEM（场全在介质）", fontsize=9.5)

    microstrip(ax1)
    stripline(ax2)
    for ax in (ax1, ax2):
        ax.set_xlim(-2.15, 2.15)
        ax.set_ylim(-1.5, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "2.20", "stripline-field", output_dir)


def _stripline_impedance(output_dir: Path | None) -> Path:
    """带状线特征阻抗：窄带式与 Cohn 宽带式在 W/b=0.35 处衔接，FR-4 50 Ω 对应 W/b≈0.46。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    wb_n = np.logspace(np.log10(0.05), np.log10(0.35), 300)
    wb_w = np.logspace(np.log10(0.35), np.log10(3), 400)
    for er, c, ls in ((4.4, PRIMARY, "-"), (2.2, SECONDARY, "--")):
        zn = 60 / np.sqrt(er) * np.log(8 / (np.pi * wb_n))
        zw = 94.15 / (np.sqrt(er) * (wb_w + (2 / np.pi) * np.log(2)))
        ax.semilogx(wb_n, zn, color=c, ls=ls, lw=1.8, label="$\\varepsilon_r$=%s（窄带式+宽带式）" % er)
        ax.semilogx(wb_w, zw, color=c, ls=ls, lw=1.8)
    ax.axhline(50, color=GREY, ls="--", lw=0.9)
    ax.axvline(0.35, color=ORANGE, ls=":", lw=1.0)
    z_j = 60 / np.sqrt(4.4) * np.log(8 / (np.pi * 0.35))
    ax.plot([0.35], [z_j], "o", color=ORANGE, ms=6)
    ax.annotate(
        "分界 $W/b$=0.35\n两条式子衔接于 57 $\\Omega$",
        xy=(0.35, z_j),
        xytext=(0.058, 26),
        fontsize=8.5,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    wb50 = 94.15 / (50 * np.sqrt(4.4)) - (2 / np.pi) * np.log(2)
    ax.plot([wb50], [50], "o", color=SECONDARY, ms=6)
    ax.annotate(
        "FR-4 50 $\\Omega$：\n$W/b\\approx$0.46",
        xy=(wb50, 50),
        xytext=(0.55, 16),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.text(0.055, 54, "50 $\\Omega$", fontsize=8.5, color="#555555")
    ax.set_xlim(0.05, 3)
    ax.set_ylim(10, 125)
    ax.set_xticks([0.05, 0.1, 0.2, 0.35, 1, 2, 3])
    ax.set_xticklabels(["0.05", "0.1", "0.2", "0.35", "1", "2", "3"])
    ax.set_xlabel("归一化线宽 $W/b$")
    ax.set_ylabel("特征阻抗 $Z_0$ ($\\Omega$)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("带状线：场全在介质，$Z_0$ 只由 $W/b$ 与 $\\varepsilon_r$ 决定", fontsize=10)
    return save(fig, "2.20", "stripline-impedance", output_dir)


def _cpw_gcpw(output_dir: Path | None) -> Path:
    """CPW 信号线与地同层；GCPW 再加底部地平面。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6)

    def draw(ax, bottom_ground):
        h = 1.2
        ax.add_patch(mp.Rectangle((-2.2, -h), 4.4, h, facecolor="#f0dfc8", edgecolor="none"))
        if bottom_ground:
            ax.add_patch(mp.Rectangle((-2.2, -h - 0.12), 4.4, 0.12, facecolor=GREY, edgecolor="k"))
        ax.add_patch(mp.Rectangle((-2.2, 0), 1.45, 0.1, facecolor=GREY, edgecolor="k"))
        ax.add_patch(mp.Rectangle((-0.45, 0), 0.9, 0.1, facecolor=ORANGE, edgecolor="k"))
        ax.add_patch(mp.Rectangle((0.75, 0), 1.45, 0.1, facecolor=GREY, edgecolor="k"))
        for x0, x1, rad in ((-0.45, -0.75, 0.9), (0.45, 0.75, -0.9)):
            ax.add_patch(
                FancyArrowPatch(
                    (x0, 0.06),
                    (x1, 0.06),
                    connectionstyle="arc3,rad=%s" % rad,
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=PRIMARY,
                    lw=1.0,
                )
            )
            ax.add_patch(
                FancyArrowPatch(
                    (x0, 0.0),
                    (x1, 0.0),
                    connectionstyle="arc3,rad=%s" % (-rad * 0.8),
                    arrowstyle="-|>",
                    mutation_scale=6,
                    color=PRIMARY,
                    lw=1.0,
                )
            )
        if bottom_ground:
            for x in (-0.28, 0.28):
                ax.add_patch(
                    FancyArrowPatch(
                        (x, 0.0),
                        (x, -h + 0.04),
                        arrowstyle="-|>",
                        mutation_scale=6,
                        color=SECONDARY,
                        lw=1.0,
                    )
                )
        ax.text(-1.5, 0.60, "地", ha="center", fontsize=9)
        ax.text(1.5, 0.60, "地", ha="center", fontsize=9)
        ax.text(0, 0.60, "信号", ha="center", fontsize=9, color="#8a5a00")
        ax.annotate("", xy=(0.45, 0.34), xytext=(0.75, 0.34), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
        ax.text(0.6, 0.42, "$s$", ha="center", fontsize=9)
        ax.annotate("", xy=(-0.45, 0.34), xytext=(0.45, 0.34), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
        ax.text(0, 0.42, "$W$", ha="center", fontsize=9)
        ax.text(-2.05, -0.95, "介质 $\\varepsilon_r$", fontsize=9, color="#7a4b1e")
        if bottom_ground:
            ax.text(1.95, -h - 0.38, "底地", ha="right", fontsize=8.5)
        ax.set_xlim(-2.3, 2.3)
        ax.set_ylim(-1.85, 1.0)
        ax.set_aspect("equal")
        ax.axis("off")

    draw(ax1, False)
    ax1.set_title("CPW：信号线与地同层，不用过孔接地", fontsize=9.5)
    draw(ax2, True)
    ax2.set_title("GCPW：再加底部地平面，辐射更小", fontsize=9.5)
    return save(fig, "2.20", "cpw-gcpw-section", output_dir)


def _bend_parasitic(output_dir: Path | None) -> Path:
    """直角拐角与切角拐角（M≈0.57W）的几何，以及寄生 L、C 等效模型。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.4, width_ratios=[1.05, 1.0])
    w = 0.35
    m = 0.57 * w

    def draw_bend(ax, x0, miter):
        xr = x0 + 1.1
        yb, yt = 1.0, 2.15
        pts = [
            (x0, yb),
            (xr - m if miter else xr, yb),
            (xr, yb + (m if miter else 0)),
            (xr, yt),
            (xr - w, yt),
            (xr - w, yb + w),
            (x0, yb + w),
        ]
        ax.add_patch(mp.Polygon(pts, closed=True, facecolor=ORANGE, edgecolor="#8a5a00", lw=1.0, alpha=0.9))
        if miter:
            ax.add_patch(
                mp.Polygon(
                    [(xr - m, yb), (xr, yb), (xr, yb + m)],
                    closed=True,
                    facecolor="none",
                    edgecolor=SECONDARY,
                    lw=1.0,
                    ls="--",
                )
            )
            ax.annotate(
                "$M\\approx0.57W$",
                xy=(xr - m / 2, yb + m / 2),
                xytext=(xr - 0.95, yb + 0.55),
                fontsize=8.5,
                color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
            )
        return xr

    draw_bend(ax1, 0.15, False)
    draw_bend(ax1, 2.0, True)
    ax1.annotate("", xy=(0.55, 1.0), xytext=(0.55, 1.35), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
    ax1.text(0.62, 1.17, "$W$", fontsize=9)
    ax1.text(0.7, 0.68, "直角：C、L 都偏大", ha="center", fontsize=8.5)
    ax1.text(2.55, 0.68, "切角：削掉外角补偿 C", ha="center", fontsize=8.5)
    ax1.set_xlim(-0.05, 3.45)
    ax1.set_ylim(0.5, 2.35)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("拐角俯视图（$W$=0.35）", fontsize=10)

    def model(d):
        d += elm.Line().at((0, 0)).to((0.6, 0))
        d += elm.Inductor().at((0.6, 0)).right().length(1.6).label("$L$", loc="top")
        d += elm.Dot().at((2.2, 0))
        d += elm.Line().at((2.2, 0)).to((3.0, 0))
        d += elm.Capacitor().at((2.2, 0)).down().length(1.1).label("$C$", loc="bottom")
        d += elm.Ground()

    circuit(ax2, model)
    ax2.set_title("等效：串联 $L$ + 拐角对地 $C$", fontsize=10)
    ax2.text(0.5, 0.02, "切角后 C 变小，L 基本不变", transform=ax2.transAxes, ha="center", fontsize=8.5, color="#555555")
    return save(fig, "2.20", "bend-parasitic", output_dir)


def _tjunction_parasitic(output_dir: Path | None) -> Path:
    """T 型结：主路分出支路，结处电流拥挤，等效并联 C 与支路串联 L。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.2, width_ratios=[1.05, 1.0])
    w = 0.32
    ax1.add_patch(mp.Rectangle((0.15, 0.7), 2.6, w, facecolor=ORANGE, edgecolor="#8a5a00"))
    ax1.add_patch(mp.Rectangle((1.34, 0.7), w, 1.45, facecolor=ORANGE, edgecolor="#8a5a00"))
    ax1.add_patch(mp.Circle((1.5, 0.86), 0.42, fill=False, edgecolor=SECONDARY, ls="--", lw=1.2))
    ax1.text(0.35, 1.15, "主路", fontsize=9)
    ax1.text(1.74, 1.85, "支路", fontsize=9)
    ax1.annotate(
        "结处电流分叉、拥挤\n等效并联 $C$ + 支路串联 $L$",
        xy=(1.5, 0.86),
        xytext=(0.28, 0.12),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(0.0, 2.95)
    ax1.set_ylim(0.0, 2.3)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("T 型结俯视图", fontsize=10)

    def model(d):
        d += elm.Line().at((0, 0)).to((0.4, 0))
        d += elm.Inductor().at((0.4, 0)).right().length(1.3).label("$L_1$", loc="top")
        d += elm.Dot().at((1.7, 0))
        d += elm.Line().at((1.7, 0)).to((2.4, 0))
        d += elm.Capacitor().at((1.7, 0)).down().length(1.0).label("$C$", loc="bottom")
        d += elm.Ground()
        d += elm.Inductor().at((1.7, 0)).up().length(1.3).label("$L_2$", loc="right")
        d += elm.Line().at((1.7, 1.3)).to((2.3, 1.3))

    circuit(ax2, model)
    ax2.set_title("等效：主路 $L_1$、支路 $L_2$、结处对地 $C$", fontsize=10)
    ax2.text(0.5, 0.02, "加补偿切角或匹配枝节可改善回波", transform=ax2.transAxes, ha="center", fontsize=8.5, color="#555555")
    return save(fig, "2.20", "tjunction-parasitic", output_dir)


def _via_parasitic(output_dir: Path | None) -> Path:
    """过孔：板厚 h、孔径 d 决定 L_via；h=1.6 mm、d=0.3 mm 时约 1.3 nH。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])
    h = 1.6
    ax1.add_patch(mp.Rectangle((-2.2, -h), 4.4, h, facecolor="#f0dfc8", edgecolor="none"))
    ax1.add_patch(mp.Rectangle((-2.2, 0), 1.80, 0.09, facecolor=ORANGE, edgecolor="k"))
    ax1.add_patch(mp.Rectangle((-0.42, 0), 0.84, 0.09, facecolor=ORANGE, edgecolor="k"))
    ax1.add_patch(mp.Rectangle((-0.15, -h), 0.30, h + 0.09, facecolor=ORANGE, edgecolor="k", alpha=0.95))
    ax1.add_patch(mp.Rectangle((-0.42, -h - 0.09), 0.84, 0.09, facecolor=ORANGE, edgecolor="k"))
    ax1.add_patch(mp.Rectangle((0.42, -h - 0.09), 1.78, 0.09, facecolor=ORANGE, edgecolor="k"))
    ax1.text(-2.05, 0.26, "顶层微带线", fontsize=9)
    ax1.text(-2.05, -h - 0.45, "底层走线", fontsize=9)
    ax1.annotate(
        "过孔 $d$=0.3 mm",
        xy=(0.15, -0.8),
        xytext=(0.55, -0.45),
        fontsize=8.5,
        arrowprops=dict(arrowstyle="->", lw=0.9),
    )
    ax1.annotate("", xy=(-1.95, 0), xytext=(-1.95, -h), arrowprops=dict(arrowstyle="<->", color="black", lw=1.0))
    ax1.text(-1.85, -0.95, "$h$=1.6\nmm", fontsize=8.5)
    ax1.text(1.35, -0.8, "FR-4", ha="center", fontsize=9, color="#7a4b1e")
    ax1.set_xlim(-2.3, 2.3)
    ax1.set_ylim(-h - 0.65, 0.5)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("过孔剖面：从顶层绕到底层", fontsize=10)

    def model(d):
        d += elm.Line().at((0, 0)).to((0.5, 0))
        d += elm.Inductor().at((0.5, 0)).right().length(1.5).label("$L_{via}$", loc="top")
        d += elm.Dot().at((2.0, 0))
        d += elm.Line().at((2.0, 0)).to((2.6, 0))
        d += elm.Capacitor().at((2.0, 0)).down().length(1.0).label("$C_{via}$", loc="bottom")
        d += elm.Ground()

    circuit(ax2, model)
    ax2.set_title("等效：串联 $L_{via}$ + 孔盘对地 $C_{via}$", fontsize=10)
    ax2.text(0.5, 0.02, "$L_{via}\\approx$1.3 nH；1 GHz 时感抗约 8 $\\Omega$", transform=ax2.transAxes, ha="center", fontsize=8.5, color=SECONDARY)
    return save(fig, "2.20", "via-parasitic", output_dir)


def _loss_conductor(output_dir: Path | None) -> Path:
    """导体损耗：趋肤深度随频率按 1/sqrt(f) 变薄，表面电阻与损耗按 sqrt(f) 上升。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    mu0, sigma = 4e-7 * np.pi, 5.8e7
    f = np.logspace(6, 11, 500)
    delta = 1 / np.sqrt(np.pi * f * mu0 * sigma)
    ax1.loglog(f / 1e9, delta * 1e6, color=PRIMARY, lw=1.8)
    ax1.axhline(35, color=ORANGE, ls="--", lw=1.0)
    ax1.text(0.012, 42, "1 oz 铜箔 35 $\\mu$m", fontsize=8.5, color=ORANGE)
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0], [2.09], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "1 GHz：2.1 $\\mu$m",
        xy=(1.0, 2.09),
        xytext=(2.5, 1.0),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.annotate(
        "约 3.6 MHz 以下\n电流用满铜厚",
        xy=(0.0036, 35),
        xytext=(0.007, 1.3),
        fontsize=8.5,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax1.set_xlim(0.001, 100)
    ax1.set_ylim(0.1, 300)
    ax1.set_xticks([0.001, 0.01, 0.1, 1, 10, 100])
    ax1.set_xticklabels(["0.001", "0.01", "0.1", "1", "10", "100"])
    ax1.set_yticks([0.1, 1, 10, 100])
    ax1.set_yticklabels(["0.1", "1", "10", "100"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (GHz)")
    ax1.set_ylabel("趋肤深度 $\\delta$ ($\\mu$m)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("趋肤深度 $\\delta \\propto 1/\\sqrt{f}$（铜）", fontsize=10)

    z0, w = 50.0, 3.1e-3
    rs = np.sqrt(np.pi * f * mu0 / sigma)
    alpha_c = rs / (z0 * w) * 8.686
    ax2.loglog(f / 1e9, alpha_c, color=PRIMARY, lw=1.8)
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.plot([1.0], [0.46], "o", color=SECONDARY, ms=6)
    ax2.annotate(
        "1 GHz：0.46 dB/m",
        xy=(1.0, 0.46),
        xytext=(0.0025, 2.0),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax2.text(0.02, 0.017, "对数坐标下是斜率 1/2 的直线：频率升 100 倍，损耗升 10 倍", fontsize=8, color="#555555")
    ax2.set_xlim(0.001, 100)
    ax2.set_ylim(0.01, 10)
    ax2.set_xticks([0.001, 0.01, 0.1, 1, 10, 100])
    ax2.set_xticklabels(["0.001", "0.01", "0.1", "1", "10", "100"])
    ax2.set_yticks([0.01, 0.1, 1, 10])
    ax2.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("导体损耗 $\\alpha_c$ (dB/m)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("FR-4 50 $\\Omega$ 微带线（$W$=3.1 mm）", fontsize=10)
    return save(fig, "2.20", "loss-conductor", output_dir)


def _loss_dielectric(output_dir: Path | None) -> Path:
    """介质损耗随频率线性上升；FR-4 高频段介质损耗主导，辐射损耗在高频更显著。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    er, eeff, z0, w, sigma = 4.4, 3.33, 50.0, 3.1e-3, 5.8e7
    mu0 = 4e-7 * np.pi
    f = np.logspace(6, 10.3, 400)
    lam0 = 3e8 / f
    for tand, c, lab in (
        (0.002, GREEN, "$\\tan\\delta$=0.002"),
        (0.01, SKY, "0.01"),
        (0.02, SECONDARY, "0.02（FR-4）"),
    ):
        ad = np.pi / lam0 * er / np.sqrt(eeff) * (eeff - 1) / (er - 1) * tand * 8.686
        ax1.loglog(f / 1e9, ad, color=c, lw=1.8, label=lab)
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0], [3.0], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "1 GHz：3.0 dB/m",
        xy=(1.0, 3.0),
        xytext=(0.0025, 12),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(0.001, 20)
    ax1.set_ylim(0.001, 100)
    ax1.set_xticks([0.001, 0.01, 0.1, 1, 10])
    ax1.set_xticklabels(["0.001", "0.01", "0.1", "1", "10"])
    ax1.set_yticks([0.001, 0.01, 0.1, 1, 10, 100])
    ax1.set_yticklabels(["0.001", "0.01", "0.1", "1", "10", "100"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (GHz)")
    ax1.set_ylabel("介质损耗 $\\alpha_d$ (dB/m)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("$\\alpha_d \\propto f$：频率每升 10 倍，损耗升 10 倍", fontsize=10)

    f2 = np.logspace(6, 10, 500)
    rs = np.sqrt(np.pi * f2 * mu0 / sigma)
    ac = rs / (z0 * w) * 8.686
    ad = np.pi / (3e8 / f2) * er / np.sqrt(eeff) * (eeff - 1) / (er - 1) * 0.02 * 8.686
    arad = 0.01 * (f2 / 1e9) ** 2.5
    ax2.loglog(f2 / 1e9, ac, color=PRIMARY, lw=1.8, label="导体 $\\alpha_c \\propto \\sqrt{f}$")
    ax2.loglog(f2 / 1e9, ad, color=SECONDARY, lw=1.8, label="介质 $\\alpha_d \\propto f$")
    ax2.loglog(f2 / 1e9, ac + ad, color="#333333", lw=1.4, ls="--", label="合计")
    ax2.loglog(f2 / 1e9, arad, color=ORANGE, lw=1.4, ls=":", label="辐射（示意）")
    ax2.axvline(0.0237, color=ORANGE, ls=":", lw=1.0)
    ax2.plot([0.0237], [0.071], "o", color=ORANGE, ms=5)
    ax2.annotate(
        "约 24 MHz 交叉：\n更高频介质损耗主导",
        xy=(0.0237, 0.071),
        xytext=(0.0013, 1.2),
        fontsize=8,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax2.set_xlim(0.001, 10)
    ax2.set_ylim(0.005, 500)
    ax2.set_xticks([0.001, 0.01, 0.1, 1, 10])
    ax2.set_xticklabels(["0.001", "0.01", "0.1", "1", "10"])
    ax2.set_yticks([0.01, 0.1, 1, 10, 100])
    ax2.set_yticklabels(["0.01", "0.1", "1", "10", "100"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("损耗 (dB/m)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax2.set_title("FR-4 微带线：损耗分解", fontsize=10)
    return save(fig, "2.20", "loss-dielectric", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _field(output_dir),
        _impedance(output_dir),
        _eeff_vp(output_dir),
        _microstrip_design(output_dir),
        _microstrip_dispersion(output_dir),
        _fr4_example(output_dir),
        _stripline_field(output_dir),
        _stripline_impedance(output_dir),
        _cpw_gcpw(output_dir),
        _bend_parasitic(output_dir),
        _tjunction_parasitic(output_dir),
        _via_parasitic(output_dir),
        _loss_conductor(output_dir),
        _loss_dielectric(output_dir),
    ]
