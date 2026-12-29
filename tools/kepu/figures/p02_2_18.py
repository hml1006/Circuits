"""2.18 阻抗匹配：Smith 圆图与 L 型匹配网络。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from matplotlib.patches import Circle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["2.18"]


def _smith(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(5.6, 5.4))

    unit = Circle((0, 0), 1, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.2)
    ax.add_patch(unit)

    for r in (0.5, 1.0, 2.0, 5.0):
        circle = Circle(
            (r / (r + 1), 0),
            1 / (r + 1),
            fill=False,
            edgecolor=OKABE_ITO["grey"],
            linewidth=0.9,
        )
        ax.add_patch(circle)
        circle.set_clip_path(unit)
        ax.text(
            (r - 1) / (r + 1) + 0.02,
            -0.1,
            f"$r={r:g}$",
            fontsize=8,
            color=OKABE_ITO["grey"],
            ha="left",
            va="top",
        )

    for x in (0.5, 1.0, 2.0, 5.0):
        for sign in (1, -1):
            circle = Circle(
                (1, sign * 1 / x),
                1 / x,
                fill=False,
                edgecolor=PRIMARY,
                linewidth=0.8,
                alpha=0.75,
            )
            ax.add_patch(circle)
            circle.set_clip_path(unit)

    ax.text(0.08, 0.72, "$x=+1$", fontsize=8, color=PRIMARY)
    ax.text(0.08, -0.82, "$x=-1$", fontsize=8, color=PRIMARY)

    # 关键点
    ax.plot([-1], [0], "o", color=SECONDARY, markersize=5)
    ax.text(-0.96, -0.1, "短路\n$z=0$", ha="left", va="top", fontsize=8.5)
    ax.plot([0], [0], "o", color=SECONDARY, markersize=5)
    ax.text(0.04, 0.12, "匹配\n$z=1$", ha="left", va="bottom", fontsize=8.5)
    ax.plot([1], [0], "o", color=SECONDARY, markersize=5)
    ax.text(0.94, 0.1, "开路\n$z=\\infty$", ha="right", va="bottom", fontsize=8.5)

    # 示例负载 zL = 2 + j1
    zl = 2 + 1j
    gamma_l = (zl - 1) / (zl + 1)
    ax.plot([gamma_l.real], [gamma_l.imag], "o", color=ACCENT, markersize=7)
    ax.annotate(
        "$z_L=2+j1$",
        xy=(gamma_l.real, gamma_l.imag),
        xytext=(gamma_l.real - 0.5, gamma_l.imag + 0.3),
        fontsize=9,
        color=ACCENT,
        arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9),
    )
    ax.annotate(
        "",
        xy=(0, 0),
        xytext=(gamma_l.real, gamma_l.imag),
        arrowprops=dict(arrowstyle="->", color=ACCENT, linestyle="--", linewidth=1.0),
    )

    ax.axhline(0, color=OKABE_ITO["black"], linewidth=0.7)
    ax.axvline(0, color=OKABE_ITO["black"], linewidth=0.7)
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.set_xlabel("$\\Gamma_r$")
    ax.set_ylabel("$\\Gamma_i$")
    ax.set_title("Smith 圆图：等电阻圆与等电抗圆")
    ax.grid(False)

    fig.tight_layout()
    return save_svg(fig, "2.18", "smith-chart", output_dir)


def _l_match(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
    d += elm.Line().at((0, 2)).to((0.4, 2))
    d += elm.Resistor().at((0.4, 2)).right().to((1.4, 2)).label("$R_S=50\\,\\Omega$")
    d += elm.Line().at((1.4, 2)).to((1.7, 2))
    d += elm.Inductor().at((1.7, 2)).right().to((2.7, 2)).label("$L$")
    d += elm.Line().at((2.7, 2)).to((3.4, 2))
    d += elm.Dot().at((3.4, 2))

    d += elm.Capacitor().at((3.4, 2)).down().to((3.4, 0))
    d += elm.Label().at((2.98, 0.75)).label("$C$")
    d += elm.Ground().at((3.4, 0))

    d += elm.Line().at((3.4, 2)).to((4.2, 2))
    d += elm.Resistor().at((4.2, 2)).down().to((4.2, 0)).label("$R_L=10\\,\\Omega$", loc="right")
    d += elm.Ground().at((4.2, 0))

    d += elm.Line().at((0, 0)).to((4.2, 0))
    d += elm.Ground().at((0, 0))

    d += elm.Label().at((2.6, 2.75)).label("低通 L 型：串联 L、并联 C", color=OKABE_ITO["grey"])
    return save_schemdraw(d, "2.18", "l-match-network", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.18）：Smith 圆图与匹配网络
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyArrowPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, point, save


def _gamma_of(z):
    return (z - 1) / (z + 1)


def _smith_grid(ax, r_vals=(0.2, 0.5, 1.0, 2.0, 5.0), x_vals=(0.2, 0.5, 1.0, 2.0, 5.0),
                lw=0.55, alpha=0.5, color=GREY):
    unit = Circle((0, 0), 1, fill=False, edgecolor="#333333", lw=1.1, zorder=3)
    ax.add_patch(unit)
    for r in r_vals:
        c = Circle((r / (r + 1), 0), 1 / (r + 1), fill=False, edgecolor=color, lw=lw, alpha=alpha)
        ax.add_patch(c)
        c.set_clip_path(unit)
    for x in x_vals:
        for s in (1, -1):
            c = Circle((1, s / x), 1 / x, fill=False, edgecolor=color, lw=lw, alpha=alpha)
            ax.add_patch(c)
            c.set_clip_path(unit)
    ax.axhline(0, color=GREY, lw=0.6, alpha=0.7)
    ax.axvline(0, color=GREY, lw=0.6, alpha=0.7)
    ax.set_xlim(-1.16, 1.16)
    ax.set_ylim(-1.16, 1.16)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return unit


def _arc(ax, center, radius, deg0, deg1, color, lw=2.0, ls="-", arrow=True, alpha=1.0, zorder=5):
    a0, a1 = np.deg2rad(deg0), np.deg2rad(deg1)
    t = np.linspace(a0, a1, 100)
    ax.plot(center[0] + radius * np.cos(t), center[1] + radius * np.sin(t),
            color=color, lw=lw, ls=ls, alpha=alpha, zorder=zorder)
    if arrow:
        sgn = 1 if a1 > a0 else -1
        ap = a1 - sgn * 0.09
        ax.annotate("", xy=(center[0] + radius * np.cos(a1), center[1] + radius * np.sin(a1)),
                    xytext=(center[0] + radius * np.cos(ap), center[1] + radius * np.sin(ap)),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=14),
                    zorder=zorder + 1)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9.5, color="#333333"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color=color, zorder=3)


def _match_overview(output_dir: Path | None) -> Path:
    """失配直接相连 vs 插入匹配网络：反射有无与功率去向对比。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    ax.text(0.1, 4.15, "失配：源和负载直接相连", fontsize=10, color=SECONDARY, fontweight="bold")
    _box(ax, 0.3, 2.75, 1.5, 0.9, "源\n$Z_S=R_S+jX_S$", fc="#EAF2F8", ec=PRIMARY)
    _box(ax, 5.0, 2.75, 1.7, 0.9, "负载\n$Z_L=R_L+jX_L$", fc="#E8F5EE", ec=GREEN)
    ax.annotate("", xy=(4.95, 3.35), xytext=(1.85, 3.35),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(3.4, 3.5, "入射波", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(1.9, 2.98), xytext=(4.9, 2.98),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
    ax.text(3.4, 2.62, "反射波 $\\Gamma$：功率被弹回，线上出现驻波", ha="center", fontsize=9, color=SECONDARY)

    ax.text(0.1, 2.0, "匹配：中间插入无耗匹配网络", fontsize=10, color=PRIMARY, fontweight="bold")
    _box(ax, 0.3, 0.65, 1.4, 0.85, "源\n$Z_S$", fc="#EAF2F8", ec=PRIMARY)
    _box(ax, 3.3, 0.65, 2.4, 0.85, "无耗匹配网络\n只重组电抗、不吃功率", fc="#FFF4E0", ec=ORANGE, fontsize=9)
    _box(ax, 7.3, 0.65, 1.6, 0.85, "负载\n$Z_L$", fc="#E8F5EE", ec=GREEN)
    ax.annotate("", xy=(3.25, 1.08), xytext=(1.75, 1.08),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.annotate("", xy=(7.25, 1.08), xytext=(5.75, 1.08),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(5.0, 0.3, "从源端看入 $Z_{in}=Z_S^*$：反射为 0，负载拿到最大功率", ha="center", fontsize=9, color=PRIMARY)
    ax.set_title("阻抗匹配要解决的事：把反射压到零，让负载拿满功率", fontsize=10)
    return save(fig, "2.18", "match-overview", output_dir)


def _conjugate_power(output_dir: Path | None) -> Path:
    """归一化负载功率随电阻比变化：共轭匹配 vs 仅电阻匹配（X_S=R_S, X_L=0）。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    t = np.logspace(-1.3, 1.3, 600)
    p_conj = 4 * t / (1 + t) ** 2
    p_res = 4 * t / ((1 + t) ** 2 + 1)
    ax.semilogx(t, p_conj, color=PRIMARY, lw=2.0, label="共轭匹配 $X_L=-X_S$")
    ax.semilogx(t, p_res, color=SECONDARY, lw=2.0, ls="--", label="仅电阻匹配 $X_L=0$（$X_S=R_S$）")
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.plot([1], [1], "o", color=PRIMARY, ms=6)
    ax.annotate("$R_L=R_S$：100%", xy=(1, 1), xytext=(1.35, 1.03), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([1], [0.8], "o", color=SECONDARY, ms=6)
    ax.annotate("仅电阻匹配只有 80%", xy=(1, 0.8), xytext=(1.25, 0.5), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    tp = np.sqrt(2)
    ax.plot([tp], [4 * tp / (3 + 2 * tp)], "o", color=ORANGE, ms=5)
    ax.annotate("峰值 83%", xy=(tp, 4 * tp / (3 + 2 * tp)), xytext=(1.5, 0.68), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(0.05, 20)
    ax.set_ylim(0, 1.08)
    ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20])
    ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20"])
    ax.set_xlabel("$R_L/R_S$（对数刻度）")
    ax.set_ylabel("$P_L/P_{max}$")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower center", frameon=False, fontsize=8.5)
    ax.set_title("共轭匹配才让负载拿到 100% 最大功率", fontsize=10)
    return save(fig, "2.18", "conjugate-match-power", output_dir)


def _reflection_mismatch(output_dir: Path | None) -> Path:
    """纯电阻负载接 50 Ω 线：|Γ| 与反射功率比例随 R_L/Z_0 变化。"""
    fig, axes = panel_grid(2, width=4.5, height=3.6)
    x = np.logspace(-1.7, 1.7, 600)
    gamma = np.abs((x - 1) / (x + 1))
    ax = axes[0]
    ax.semilogx(x, gamma, color=PRIMARY, lw=2.0)
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    for xv, txt, dx, dy in ((0.2, "10 Ω：0.67", 10, 8), (1.0, "50 Ω：0", -40, 18), (2.0, "100 Ω：0.33", 10, -18)):
        yv = abs((xv - 1) / (xv + 1))
        ax.plot([xv], [yv], "o", color=SECONDARY, ms=5)
        ax.annotate(txt, xy=(xv, yv), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0.02, 50)
    ax.set_ylim(0, 1.05)
    ax.set_xticks([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50])
    ax.set_xticklabels(["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20", "50"])
    ax.set_xlabel("$R_L/Z_0$（对数刻度）")
    ax.set_ylabel("反射系数幅度 $|\\Gamma|$")
    ax.grid(True, which="both", ls="--")
    ax.set_title("失配越远，$|\\Gamma|$ 越接近 1", fontsize=10)

    ax = axes[1]
    ax.semilogx(x, gamma ** 2, color=SECONDARY, lw=2.0, label="反射功率比例 $|\\Gamma|^2$")
    ax.semilogx(x, 1 - gamma ** 2, color=GREEN, lw=2.0, ls="--", label="进入负载功率比例 $1-|\\Gamma|^2$")
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.plot([0.2], [0.444], "o", color=SECONDARY, ms=5)
    ax.annotate("10 Ω：44% 被弹回", xy=(0.2, 0.444), xytext=(0.035, 0.68), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0.02, 50)
    ax.set_ylim(0, 1.05)
    ax.set_xticks([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50])
    ax.set_xticklabels(["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20", "50"])
    ax.set_xlabel("$R_L/Z_0$（对数刻度）")
    ax.set_ylabel("功率比例")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="center left", frameon=False, fontsize=8)
    ax.set_title("失配直接损失可用功率", fontsize=10)
    return save(fig, "2.18", "reflection-mismatch", output_dir)


def _match_network_role(output_dir: Path | None) -> Path:
    """匹配网络的作用：从源端看入阻抗等于源共轭，且理想无耗。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    _box(ax, 0.3, 1.15, 1.5, 0.9, "源\n$V_S$、$R_S$", fc="#EAF2F8", ec=PRIMARY)
    _box(ax, 3.4, 1.05, 3.2, 1.1, "无耗匹配网络\n（电感 / 电容）", fc="#FFF4E0", ec=ORANGE, fontsize=10)
    _box(ax, 8.1, 1.15, 1.6, 0.9, "负载\n$Z_L$", fc="#E8F5EE", ec=GREEN)
    ax.annotate("", xy=(3.35, 1.6), xytext=(1.85, 1.6), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.annotate("", xy=(8.05, 1.6), xytext=(6.65, 1.6), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(2.6, 2.15, "从源端看入\n$Z_{in}=Z_S^*$", ha="center", fontsize=9, color=PRIMARY)
    ax.text(7.35, 2.15, "网络把\n$Z_L$ 变换", ha="center", fontsize=9, color=GREEN)
    ax.text(5.0, 0.55, "理想无耗：有功功率全部送到负载，网络只负责把电抗抵消、把电阻比折过来", ha="center", fontsize=9, color="#555555")
    ax.set_title("匹配网络在源与负载之间做什么", fontsize=10)
    return save(fig, "2.18", "match-network-role", output_dir)


def _l_match_lowpass(output_dir: Path | None) -> Path:
    """低通 L 型（R_L < R_S）：正确拓扑与设计曲线；算例 50 Ω -> 10 Ω。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    def lowpass(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.3, 2))
        d += elm.Resistor().at((0.3, 2)).right().to((1.3, 2)).label("$R_S=50\\,\\Omega$", loc="top")
        d += elm.Line().at((1.3, 2)).to((1.8, 2))
        d += elm.Dot().at((1.8, 2))
        d += elm.Capacitor().at((1.8, 2)).down().to((1.8, 0)).label("$C=6.4$ pF", loc="left")
        d += elm.Line().at((1.8, 2)).to((2.1, 2))
        d += elm.Inductor().at((2.1, 2)).right().to((3.1, 2)).label("$L=3.2$ nH", loc="top")
        d += elm.Line().at((3.1, 2)).to((3.6, 2))
        d += elm.Resistor().at((3.6, 2)).down().to((3.6, 0)).label("$R_L=10\\,\\Omega$", loc="right")
        d += elm.Line().at((0, 0)).to((3.6, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax1, lowpass)
    ax1.set_title("正确拓扑：并 C 在 50 Ω 源侧，串 L 接 10 Ω 负载", fontsize=9)

    k = np.linspace(1.08, 10, 400)
    xs = np.sqrt(k - 1)
    xp = k / np.sqrt(k - 1)
    ax2.plot(k, xs, color=PRIMARY, lw=1.8, label="$X_s/R_L$")
    ax2.plot(k, xp, color=SECONDARY, lw=1.8, label="$X_p/R_L$")
    ax2.plot([5], [2], "o", color=PRIMARY, ms=6)
    ax2.plot([5], [2.5], "o", color=SECONDARY, ms=6)
    ax2.annotate("$X_s/R_L=2$（20 $\\Omega$）", xy=(5, 2), xytext=(5.6, 1.1), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("$X_p/R_L=2.5$（25 $\\Omega$）", xy=(5, 2.5), xytext=(5.6, 3.4), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(1, 10)
    ax2.set_ylim(0, 5.5)
    ax2.set_xlabel("电阻比 $R_S/R_L$")
    ax2.set_ylabel("归一化电抗")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("电阻比 $k=5$ 时：$X_s=2R_L$、$X_p=2.5R_L$", fontsize=9.5)
    return save(fig, "2.18", "l-match-lowpass", output_dir)


def _l_match_example(output_dir: Path | None) -> Path:
    """算一遍配图：50 Ω 到 10 Ω 的正确低通 L 型拓扑与两步阻抗/导纳变换。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, width_ratios=[1.05, 1.0])

    def lowpass(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.3, 2))
        d += elm.Resistor().at((0.3, 2)).right().to((1.3, 2)).label("$R_S=50\\,\\Omega$", loc="top")
        d += elm.Line().at((1.3, 2)).to((1.8, 2))
        d += elm.Dot().at((1.8, 2))
        d += elm.Capacitor().at((1.8, 2)).down().to((1.8, 0)).label("$C=6.4$ pF", loc="left")
        d += elm.Line().at((1.8, 2)).to((2.1, 2))
        d += elm.Inductor().at((2.1, 2)).right().to((3.1, 2)).label("$L=3.2$ nH", loc="top")
        d += elm.Line().at((3.1, 2)).to((3.6, 2))
        d += elm.Resistor().at((3.6, 2)).down().to((3.6, 0)).label("$R_L=10\\,\\Omega$", loc="right")
        d += elm.Line().at((0, 0)).to((3.6, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax1, lowpass)
    ax1.set_title("串 L=3.2 nH、并 C=6.4 pF（并 C 在 50 Ω 源侧）", fontsize=9)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.2)
    ax2.axis("off")
    _box(ax2, 0.4, 3.9, 8.8, 0.9, "① 负载 $Z_L=10\\,\\Omega$", fc="#E8F5EE", ec=GREEN, fontsize=9)
    ax2.annotate("", xy=(5, 3.05), xytext=(5, 3.85), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax2.text(5.2, 3.45, "串联 L：$+jX_s=+j20\\,\\Omega$", fontsize=9, color=PRIMARY, va="center")
    _box(ax2, 0.4, 2.1, 8.8, 0.9, "② 串 L 后：$Z=10+j20\\,\\Omega$，$Y=0.02-j0.04$ S",
         fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    ax2.annotate("", xy=(5, 1.25), xytext=(5, 2.05), arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
    ax2.text(5.2, 1.65, "并联 C：$+jB=+j0.04$ S", fontsize=9, color=SECONDARY, va="center")
    _box(ax2, 0.4, 0.3, 8.8, 0.9, "③ 并 C 后：$Y=0.02$ S，$Z=50\\,\\Omega$（匹配）",
         fc="#FFF4E0", ec=ORANGE, fontsize=9)
    ax2.set_title("两步把 10 Ω 折到 50 Ω", fontsize=9.5)
    return save(fig, "2.18", "l-match-example", output_dir)


def _l_match_highpass(output_dir: Path | None) -> Path:
    """高通 L 型（R_L > R_S）：正确拓扑与设计曲线；例 10 Ω -> 50 Ω。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    def highpass(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.3, 2))
        d += elm.Resistor().at((0.3, 2)).right().to((1.3, 2)).label("$R_S=10\\,\\Omega$", loc="top")
        d += elm.Line().at((1.3, 2)).to((1.6, 2))
        d += elm.Capacitor().at((1.6, 2)).right().to((2.4, 2)).label("$C=7.96$ pF", loc="top")
        d += elm.Line().at((2.4, 2)).to((2.9, 2))
        d += elm.Dot().at((2.9, 2))
        d += elm.Inductor().at((2.9, 2)).down().to((2.9, 0)).label("$L=3.98$ nH", loc="left")
        d += elm.Line().at((2.9, 2)).to((3.5, 2))
        d += elm.Resistor().at((3.5, 2)).down().to((3.5, 0)).label("$R_L=50\\,\\Omega$", loc="right")
        d += elm.Line().at((0, 0)).to((3.5, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax1, highpass)
    ax1.set_title("正确拓扑：串 C 接 10 Ω 源侧，并联 L 接在 50 Ω 负载侧", fontsize=9)

    k = np.linspace(1.08, 10, 400)
    xs = np.sqrt(k - 1)
    xp = k / np.sqrt(k - 1)
    ax2.plot(k, xs, color=PRIMARY, lw=1.8, label="$X_s/R_S$")
    ax2.plot(k, xp, color=SECONDARY, lw=1.8, label="$X_p/R_S$")
    ax2.plot([5], [2], "o", color=PRIMARY, ms=6)
    ax2.plot([5], [2.5], "o", color=SECONDARY, ms=6)
    ax2.annotate("$X_s/R_S=2$（20 $\\Omega$）", xy=(5, 2), xytext=(5.6, 1.1), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("$X_p/R_S=2.5$（25 $\\Omega$）", xy=(5, 2.5), xytext=(5.6, 3.4), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(1, 10)
    ax2.set_ylim(0, 5.5)
    ax2.set_xlabel("电阻比 $R_L/R_S$")
    ax2.set_ylabel("归一化电抗")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("电阻比 $k=5$ 时：$X_s=2R_S$、$X_p=2.5R_S$", fontsize=9.5)
    return save(fig, "2.18", "l-match-highpass", output_dir)


def _l_match_q(output_dir: Path | None) -> Path:
    """L 型 Q 由电阻比决定：Q = sqrt(Rmax/Rmin - 1)。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    k = np.logspace(np.log10(1.05), np.log10(50), 500)
    q = np.sqrt(k - 1)
    ax.semilogx(k, q, color=PRIMARY, lw=2.0)
    for kv, lab, dx, dy in ((5, "50/10=5 $\\to$ Q=2", 8, -18), (10, "10 $\\to$ Q=3", 8, -18), (2, "2 $\\to$ Q=1", 8, -18)):
        qv = np.sqrt(kv - 1)
        ax.plot([kv], [qv], "o", color=SECONDARY, ms=5)
        ax.annotate(lab, xy=(kv, qv), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(1, 50)
    ax.set_ylim(0, 7.5)
    ax.set_xticks([1, 2, 5, 10, 20, 50])
    ax.set_xticklabels(["1", "2", "5", "10", "20", "50"])
    ax.set_xlabel("电阻比 $R_{max}/R_{min}$（对数刻度）")
    ax.set_ylabel("品质因数 $Q$")
    ax.grid(True, which="both", ls="--")
    ax.text(1.2, 6.4, "L 型只有一种选法：电阻比定死 Q\n带宽 $\\approx f_0/Q$；$f_0=1$ GHz、Q=2 时带宽约 500 MHz",
            fontsize=8.5, color="#555555", va="top")
    ax.set_title("L 型 Q 由电阻比锁定，不能独立选", fontsize=10)
    return save(fig, "2.18", "l-match-q", output_dir)


def _pi_t_networks(output_dir: Path | None) -> Path:
    """π 型与 T 型：拓扑、中间阻抗选择范围与背靠背 L 型分解。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)

    def pi_net(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.25, 2))
        d += elm.Resistor().at((0.25, 2)).right().to((1.15, 2)).label("$R_S$", loc="top")
        d += elm.Line().at((1.15, 2)).to((1.6, 2))
        d += elm.Dot().at((1.6, 2))
        d += elm.Capacitor().at((1.6, 2)).down().to((1.6, 0)).label("$X_1$", loc="left")
        d += elm.Line().at((1.6, 2)).to((1.9, 2))
        d += elm.Inductor().at((1.9, 2)).right().to((2.7, 2)).label("$X_2$", loc="top")
        d += elm.Line().at((2.7, 2)).to((3.1, 2))
        d += elm.Dot().at((3.1, 2))
        d += elm.Capacitor().at((3.1, 2)).down().to((3.1, 0)).label("$X_3$", loc="left")
        d += elm.Line().at((3.1, 2)).to((3.6, 2))
        d += elm.Resistor().at((3.6, 2)).down().to((3.6, 0)).label("$R_L$", loc="right")
        d += elm.Line().at((0, 0)).to((3.6, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax1, pi_net)
    ax1.set_title("π 型：并-串-并，中间节点 $R_{int}<\\min(R_S,R_L)$", fontsize=9)

    def t_net(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.25, 2))
        d += elm.Resistor().at((0.25, 2)).right().to((1.15, 2)).label("$R_S$", loc="top")
        d += elm.Line().at((1.15, 2)).to((1.4, 2))
        d += elm.Inductor().at((1.4, 2)).right().to((2.1, 2)).label("$X_1$", loc="top")
        d += elm.Line().at((2.1, 2)).to((2.5, 2))
        d += elm.Dot().at((2.5, 2))
        d += elm.Capacitor().at((2.5, 2)).down().to((2.5, 0)).label("$X_2$", loc="left")
        d += elm.Line().at((2.5, 2)).to((2.8, 2))
        d += elm.Inductor().at((2.8, 2)).right().to((3.5, 2)).label("$X_3$", loc="top")
        d += elm.Line().at((3.5, 2)).to((3.9, 2))
        d += elm.Resistor().at((3.9, 2)).down().to((3.9, 0)).label("$R_L$", loc="right")
        d += elm.Line().at((0, 0)).to((3.9, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax2, t_net)
    ax2.set_title("T 型：串-并-串，中间节点 $R_{int}>\\max(R_S,R_L)$", fontsize=9)
    fig.suptitle("π 型和 T 型都能拆成两个背靠背的 L 型，中间阻抗 $R_{int}$ 用来选 Q", fontsize=10)
    return save(fig, "2.18", "pi-t-networks", output_dir)


def _gamma_plane_map(output_dir: Path | None) -> Path:
    """z=(1+Γ)/(1-Γ) 的分式线性变换：z 平面的网格线映到 Γ 平面的圆。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.9)

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.plot([1, 1], [-2, 2], color=PRIMARY, lw=1.6, label="$r=1$")
    ax1.plot([0, 3], [1, 1], color=SECONDARY, lw=1.6, label="$x=1$")
    for xy, lab, off in (((0, 0), "$z=0$", (-6, -14)), ((1, 0), "$z=1$", (6, -14)),
                         ((0, 1), "$z=j$", (8, 2)), ((0, -1), "$z=-j$", (8, -10))):
        ax1.plot([xy[0]], [xy[1]], "o", color="#333333", ms=5)
        ax1.annotate(lab, xy=xy, xytext=off, textcoords="offset points", fontsize=8.5)
    ax1.annotate("$z\\to\\infty$", xy=(3, 0), xytext=(2.45, 0.18), fontsize=8.5)
    ax1.set_xlim(-0.3, 3.2)
    ax1.set_ylim(-2.1, 2.1)
    ax1.set_xlabel("归一化电阻 $r$")
    ax1.set_ylabel("归一化电抗 $x$")
    ax1.grid(True, ls=":")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("归一化阻抗平面 $z=r+jx$", fontsize=10)

    unit = Circle((0, 0), 1, fill=False, edgecolor="#333333", lw=1.1)
    ax2.add_patch(unit)
    cr = Circle((0.5, 0), 0.5, fill=False, edgecolor=PRIMARY, lw=1.4)
    cx = Circle((1, 1), 1, fill=False, edgecolor=SECONDARY, lw=1.4)
    ax2.add_patch(cr)
    ax2.add_patch(cx)
    cx.set_clip_path(unit)
    for xy, lab, off, ha in (((-1, 0), "$z=0$", (6, 8), "left"), ((0, 0), "$z=1$", (6, 8), "left"),
                             ((0, 1), "$z=j$", (-6, 4), "right"), ((0, -1), "$z=-j$", (-6, -12), "right"),
                             ((1, 0), "$z\\to\\infty$", (-10, 10), "right")):
        ax2.plot([xy[0]], [xy[1]], "o", color="#333333", ms=5)
        ax2.annotate(lab, xy=xy, xytext=off, textcoords="offset points", fontsize=8.5, ha=ha)
    ax2.set_xlim(-1.2, 1.25)
    ax2.set_ylim(-1.25, 1.25)
    ax2.set_aspect("equal")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("反射系数平面 $\\Gamma$（Smith 圆图）", fontsize=10)
    fig.suptitle("分式线性变换：z 平面的直线映成 Γ 平面的圆，所以叫保圆性", fontsize=10)
    return save(fig, "2.18", "gamma-plane-map", output_dir)


def _constant_r_circles(output_dir: Path | None) -> Path:
    """等电阻圆族：圆心与半径，全部经过开路点 (1,0)。"""
    fig, (ax,) = panel_grid(1, width=5.4, height=5.2)
    unit = Circle((0, 0), 1, fill=False, edgecolor="#333333", lw=1.2, zorder=3)
    ax.add_patch(unit)
    for r, c in ((0.5, SKY), (2.0, SKY), (5.0, GREY)):
        circ = Circle((r / (r + 1), 0), 1 / (r + 1), fill=False, edgecolor=c, lw=1.0, alpha=0.8)
        ax.add_patch(circ)
        circ.set_clip_path(unit)
    c1 = Circle((0.5, 0), 0.5, fill=False, edgecolor=PRIMARY, lw=2.2, zorder=4)
    ax.add_patch(c1)
    ax.plot([0.5], [0], "o", color=PRIMARY, ms=6)
    ax.plot([0.5, 0], [0, 0], color=PRIMARY, lw=1.2, ls="--")
    ax.annotate("圆心 $(0.5,0)$\n半径 $0.5$", xy=(0.5, 0), xytext=(0.55, -0.42), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.text(0.02, 0.8, "$r=1$ 圆：过圆心 $z=1$ 与开路点", fontsize=9, color=PRIMARY)
    for r in (0, 0.5, 1, 2, 5):
        x = (r - 1) / (r + 1)
        ax.text(x, -0.12, f"$r={r:g}$", ha="center", va="top", fontsize=8.5, color="#333333")
    ax.plot([1], [0], "o", color=SECONDARY, ms=6)
    ax.text(0.95, 0.28, "所有等 r 圆都过 $(1,0)$", ha="right", fontsize=9, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.plot([-1], [0], "o", color="#333333", ms=5)
    ax.text(-0.95, 0.12, "短路 $z=0$", ha="left", fontsize=9)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.set_xlim(-1.12, 1.12)
    ax.set_ylim(-1.12, 1.12)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("等电阻圆：圆心 $(\\frac{r}{r+1},0)$，半径 $\\frac{1}{r+1}$", fontsize=10)
    return save(fig, "2.18", "constant-r-circles", output_dir)


def _constant_x_arcs(output_dir: Path | None) -> Path:
    """等电抗圆族：圆心与半径，上半感性、下半容性。"""
    fig, (ax,) = panel_grid(1, width=5.4, height=5.2)
    unit = Circle((0, 0), 1, fill=False, edgecolor="#333333", lw=1.2, zorder=3)
    ax.add_patch(unit)
    cr = Circle((0.5, 0), 0.5, fill=False, edgecolor=GREY, lw=0.7, ls=":")
    ax.add_patch(cr)
    for xv in (0.5, 2.0):
        for s in (1, -1):
            circ = Circle((1, s / xv), 1 / xv, fill=False, edgecolor=SKY, lw=0.9, alpha=0.7)
            ax.add_patch(circ)
            circ.set_clip_path(unit)
    cpos = Circle((1, 1), 1, fill=False, edgecolor=SECONDARY, lw=2.0, zorder=4)
    ax.add_patch(cpos)
    cpos.set_clip_path(unit)
    cneg = Circle((1, -1), 1, fill=False, edgecolor=PRIMARY, lw=2.0, ls="--", zorder=4)
    ax.add_patch(cneg)
    cneg.set_clip_path(unit)
    ax.plot([1], [1], "o", color=SECONDARY, ms=5)
    ax.annotate("$x=+1$：圆心 $(1,1)$\n半径 $1$", xy=(1, 1), xytext=(0.02, 0.86), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.text(-0.95, 0.55, "上半圆：感性 $x>0$", fontsize=9, color=SECONDARY)
    ax.text(-0.95, -0.68, "下半圆：容性 $x<0$", fontsize=9, color=PRIMARY)
    ax.text(0.32, -0.52, "$x=-1$", fontsize=8.5, color=PRIMARY)
    ax.plot([1], [0], "o", color="#333333", ms=5)
    ax.text(0.95, 0.12, "都过 $(1,0)$", ha="right", fontsize=9)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.set_xlim(-1.12, 1.12)
    ax.set_ylim(-1.12, 1.12)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("等电抗圆：圆心 $(1,\\frac{1}{x})$，半径 $\\frac{1}{|x|}$", fontsize=10)
    return save(fig, "2.18", "constant-x-arcs", output_dir)


def _smith_key_vswr(output_dir: Path | None) -> Path:
    """Smith 圆图关键点、等 VSWR 圆与导纳圆图对应。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=5.4)
    _smith_grid(ax, r_vals=(0.5, 1.0, 2.0), x_vals=(0.5, 1.0, 2.0), lw=0.5, alpha=0.35)
    ax.text(0, 0.8, "上半圆：感性（$x>0$）", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0, -0.88, "下半圆：容性（$x<0$）", ha="center", fontsize=9, color=PRIMARY)
    for xy, txt, off, ha in (((-1, 0), "短路\n$z=0$", (6, -14), "left"),
                             ((0, 0), "匹配\n$z=1$", (-8, 12), "right"),
                             ((1, 0), "开路\n$z=\\infty$", (-8, 12), "right")):
        ax.plot([xy[0]], [xy[1]], "o", color="#333333", ms=5)
        ax.annotate(txt, xy=xy, xytext=off, textcoords="offset points", fontsize=8.5, ha=ha,
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    zl = 2 + 1j
    gl = _gamma_of(zl)
    circ = Circle((0, 0), abs(gl), fill=False, edgecolor=ACCENT, lw=1.8, ls="--", zorder=4)
    ax.add_patch(circ)
    ax.plot([gl.real], [gl.imag], "o", color=ACCENT, ms=7)
    ax.annotate("$z_L=2+j1$\n$|\\Gamma|=0.45$", xy=(gl.real, gl.imag), xytext=(0.52, 0.52), fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.text(-0.85, -0.25, "等 VSWR 圆\nVSWR=2.6", fontsize=8.5, color=ACCENT)
    gy = -gl
    ax.plot([gy.real], [gy.imag], "o", mfc="none", mec=SECONDARY, ms=8, mew=1.8, zorder=5)
    ax.annotate("$y_L=0.4-j0.2$\n（导纳图：转 180°）", xy=(gy.real, gy.imag), xytext=(-0.98, -0.58), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([gl.real, gy.real], [gl.imag, gy.imag], ls=":", color=GREY, lw=0.9)
    ax.set_title("关键点、等 VSWR 圆与导纳圆图", fontsize=10)
    return save(fig, "2.18", "smith-key-vswr", output_dir)


def _smith_moves(output_dir: Path | None) -> Path:
    """同一 Smith 圆图上的五种移动方向。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=5.8)
    _smith_grid(ax, r_vals=(1.0,), x_vals=(1.0,), lw=0.6, alpha=0.35)
    ax.plot([0], [0], "o", color="#333333", ms=5)
    r1 = Circle((0.5, 0), 0.5, fill=False, edgecolor=PRIMARY, lw=1.0, ls="--", alpha=0.6)
    g1 = Circle((-0.5, 0), 0.5, fill=False, edgecolor=SECONDARY, lw=1.0, ls="--", alpha=0.6)
    ax.add_patch(r1)
    ax.add_patch(g1)
    _arc(ax, (0.5, 0), 0.5, 180, 126.87, PRIMARY, lw=2.2)
    _arc(ax, (0.5, 0), 0.5, 180, 233.13, SKY, lw=2.2)
    _arc(ax, (-0.5, 0), 0.5, 0, -53.13, SECONDARY, lw=2.2)
    _arc(ax, (-0.5, 0), 0.5, 0, 53.13, ORANGE, lw=2.2)
    _arc(ax, (0, 0), 0.78, 110, -10, GREEN, lw=2.0)
    ax.text(0.42, 0.56, "串 L：顺时针", fontsize=8.5, color=PRIMARY)
    ax.text(0.38, -0.62, "串 C：逆时针", fontsize=8.5, color=SKY)
    ax.text(-0.55, -0.62, "并 C：顺时针", fontsize=8.5, color=SECONDARY)
    ax.text(-0.62, 0.55, "并 L：逆时针", fontsize=8.5, color=ORANGE)
    ax.annotate("传输线向源：顺时针 $2\\beta d$\n（一圈 = $\\lambda/2$）",
                xy=(0.78 * np.cos(np.deg2rad(115)), 0.78 * np.sin(np.deg2rad(115))),
                xytext=(-1.0, 0.88), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(-0.98, -0.98, "起点均取 $z=1$（圆心）", fontsize=8, color="#555555")
    ax.set_title("Smith 圆图上的五种移动方向", fontsize=10)
    return save(fig, "2.18", "smith-moves", output_dir)


def _shunt_move_admittance(output_dir: Path | None) -> Path:
    """并联元件沿等电导圆移动：并 C 顺时针、并 L 逆时针（50 Ω，1 GHz）。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=5.4)
    _smith_grid(ax, r_vals=(1.0,), x_vals=(1.0,), lw=0.6, alpha=0.3)
    r1 = Circle((0.5, 0), 0.5, fill=False, edgecolor=GREY, lw=1.0, ls=":")
    g1 = Circle((-0.5, 0), 0.5, fill=False, edgecolor=SECONDARY, lw=1.8, ls="--", alpha=0.8)
    ax.add_patch(r1)
    ax.add_patch(g1)
    ax.plot([0], [0], "o", color="#333333", ms=5)
    _arc(ax, (-0.5, 0), 0.5, 0, -53.13, SECONDARY, lw=2.2)
    _arc(ax, (-0.5, 0), 0.5, 0, 53.13, ORANGE, lw=2.2)
    ax.plot([-0.2], [-0.4], "o", color=SECONDARY, ms=5)
    ax.plot([-0.2], [0.4], "o", color=ORANGE, ms=5)
    ax.text(-0.98, -0.72, "并 C：顺时针\n$b: 0\\to +1$\n$B=+0.02$ S\n$C=3.2$ pF", fontsize=8.5, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.text(-0.98, 0.42, "并 L：逆时针\n$b: 0\\to -1$\n$B=-0.02$ S\n$L=8.0$ nH", fontsize=8.5, color=ORANGE,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.annotate("$z=0.5-j0.5$", xy=(-0.2, -0.4), xytext=(0.05, -0.72), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("$z=0.5+j0.5$", xy=(-0.2, 0.4), xytext=(0.05, 0.72), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(0.3, 0.08, "起点 $z=1$", fontsize=8.5, color="#333333")
    ax.text(-0.95, 0.95, "实线：等 g 圆（$g=1$）；点线：等 r 圆（$r=1$）", fontsize=8, color="#555555")
    ax.set_title("并联元件沿等电导圆走（50 Ω，1 GHz）", fontsize=10)
    return save(fig, "2.18", "shunt-move-admittance", output_dir)


def _line_rotation_gamma(output_dir: Path | None) -> Path:
    """传输线变换：Γ(d)=Γ_L e^{-j2βd} 沿等 |Γ| 圆顺时针旋转。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=5.2)
    unit = Circle((0, 0), 1, fill=False, edgecolor="#333333", lw=1.1)
    ax.add_patch(unit)
    rmag = 0.62
    circ = Circle((0, 0), rmag, fill=False, edgecolor=GREY, lw=1.0, ls="--")
    ax.add_patch(circ)
    angL = 60.0
    ax.plot([rmag * np.cos(np.deg2rad(angL))], [rmag * np.sin(np.deg2rad(angL))], "o", color=SECONDARY, ms=7)
    ax.annotate("$\\Gamma_L$", xy=(rmag * np.cos(np.deg2rad(angL)), rmag * np.sin(np.deg2rad(angL))),
                xytext=(0.12, 0.78), fontsize=10, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    _arc(ax, (0, 0), rmag, angL, angL - 90, PRIMARY, lw=2.0)
    _arc(ax, (0, 0), rmag, angL - 90, angL - 180, PRIMARY, lw=2.0, arrow=False)
    _arc(ax, (0, 0), rmag, angL - 180, angL - 360, SKY, lw=1.8, ls="--")
    for deg, lab, col, off in ((angL - 90, "$d=\\lambda/8$：转 90°", PRIMARY, (0.15, -0.55)),
                               (angL - 180, "$d=\\lambda/4$：转 180°", PRIMARY, (-0.55, -0.75))):
        px, py = rmag * np.cos(np.deg2rad(deg)), rmag * np.sin(np.deg2rad(deg))
        ax.plot([px], [py], "o", color=col, ms=5)
        ax.annotate(lab, xy=(px, py), xytext=off, fontsize=8.5, color=col,
                    arrowprops=dict(arrowstyle="->", color=col, lw=0.8))
    ax.annotate("向源：顺时针\n向负载：逆时针", xy=(0.0, -rmag), xytext=(-0.95, -0.95), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.text(-0.95, 0.95, "转一圈 $2\\beta d=2\\pi$\n即 $d=\\lambda/2$", fontsize=8.5, color="#333333")
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.set_xlim(-1.12, 1.12)
    ax.set_ylim(-1.12, 1.12)
    ax.set_aspect("equal")
    ax.set_xlabel("$\\Gamma_r$")
    ax.set_ylabel("$\\Gamma_i$")
    ax.set_title("传输线让反射系数沿等 $|\\Gamma|$ 圆顺时针转", fontsize=10)
    return save(fig, "2.18", "line-rotation-gamma", output_dir)


def _smith_match_example(output_dir: Path | None) -> Path:
    """例：z_L=2+j1 到 z=1 的匹配路径（并 C 2.2 pF，串 L 9.75 nH）。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=5.6)
    _smith_grid(ax, r_vals=(0.4, 1.0, 2.0), x_vals=(0.5, 1.0), lw=0.5, alpha=0.3)
    g04 = Circle((-0.4 / 1.4, 0), 1 / 1.4, fill=False, edgecolor=GREY, lw=1.0, ls="--")
    r1 = Circle((0.5, 0), 0.5, fill=False, edgecolor=PRIMARY, lw=1.0, ls="--", alpha=0.6)
    ax.add_patch(g04)
    ax.add_patch(r1)
    gl = _gamma_of(2 + 1j)
    g1 = _gamma_of(1 - 1.225j)
    c_g = (-0.4 / 1.4, 0)
    a0 = np.degrees(np.arctan2(gl.imag, gl.real - c_g[0]))
    a1 = np.degrees(np.arctan2(g1.imag, g1.real - c_g[0]))
    _arc(ax, c_g, 1 / 1.4, a0, a1, SECONDARY, lw=2.2)
    c_r = (0.5, 0)
    b0 = np.degrees(np.arctan2(g1.imag, g1.real - c_r[0]))
    _arc(ax, c_r, 0.5, b0, -180, PRIMARY, lw=2.2)
    ax.plot([gl.real], [gl.imag], "o", color=SECONDARY, ms=7)
    ax.annotate("$z_L=2+j1$", xy=(gl.real, gl.imag), xytext=(0.62, 0.42), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([g1.real], [g1.imag], "o", color=PRIMARY, ms=6)
    ax.annotate("$y=0.4+j0.49$\n$z=1-j1.225$", xy=(g1.real, g1.imag), xytext=(0.45, -0.82), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([0], [0], "o", color="#333333", ms=6)
    ax.annotate("匹配 $z=1$", xy=(0, 0), xytext=(-0.55, 0.12), fontsize=9, ha="right",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.text(-0.98, -0.55, "① 并联 C：$b$ 加 0.69\n$C=2.2$ pF", fontsize=8.5, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.text(-0.98, 0.55, "② 串联 L：$x$ 加 1.225\n$L=9.75$ nH", fontsize=8.5, color=PRIMARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.set_title("例：$z_L=2+j1$ 匹配到 $z=1$（$Z_0=50\\,\\Omega$，1 GHz）", fontsize=10)
    return save(fig, "2.18", "smith-match-example", output_dir)


def _single_stub_match(output_dir: Path | None) -> Path:
    """单支节并联匹配：z_L=2+j1 经 d=0.199λ 转到 y=1+j1，再用 λ/8 短路支节抵消。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.4, width_ratios=[1.05, 1.0])
    _smith_grid(ax1, r_vals=(0.5, 1.0, 2.0), x_vals=(0.5, 1.0), lw=0.5, alpha=0.3)
    gl = _gamma_of(2 + 1j)
    rmag = abs(gl)
    circ = Circle((0, 0), rmag, fill=False, edgecolor=GREY, lw=1.0, ls="--")
    ax1.add_patch(circ)
    gi = -0.2 - 0.4j
    _arc(ax1, (0, 0), rmag, 26.565, -116.565, SECONDARY, lw=2.2)
    g1 = Circle((-0.5, 0), 0.5, fill=False, edgecolor=PRIMARY, lw=1.0, ls="--", alpha=0.7)
    ax1.add_patch(g1)
    _arc(ax1, (-0.5, 0), 0.5, -53.13, 0, PRIMARY, lw=2.2)
    ax1.plot([gl.real], [gl.imag], "o", color=SECONDARY, ms=7)
    ax1.annotate("$z_L=2+j1$", xy=(gl.real, gl.imag), xytext=(0.62, 0.45), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([gi.real], [gi.imag], "o", color=PRIMARY, ms=6)
    ax1.annotate("$y=1+j1$\n$d=0.199\\lambda$", xy=(gi.real, gi.imag), xytext=(0.05, -0.8), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.plot([0], [0], "o", color="#333333", ms=5)
    ax1.annotate("匹配 $z=1$", xy=(0, 0), xytext=(-0.55, 0.12), fontsize=8.5, ha="right",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.text(-0.98, 0.62, "先沿等 $|\\Gamma|$ 圆\n转到 $g=1$ 圆", fontsize=8, color=SECONDARY)
    ax1.text(-0.98, -0.62, "并联短路支节\n抵消 $b=+1$", fontsize=8, color=PRIMARY)
    ax1.set_title("路径：转到 $g=1$，再由支节抵消电纳", fontsize=9.5)

    def stub(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 2)).label("$V_S$")
        d += elm.Line().at((0, 2)).to((0.3, 2))
        d += elm.Resistor().at((0.3, 2)).right().to((1.2, 2)).label("$R_S=50\\,\\Omega$", loc="top")
        d += elm.Line().at((1.2, 2)).to((1.4, 2))
        d += elm.Line().at((1.4, 2)).right().to((2.9, 2)).label("$d=0.199\\lambda$", loc="top")
        d += elm.Dot().at((2.9, 2))
        d += elm.Line().at((2.9, 2)).down().to((2.9, 0.7)).label("$l=0.125\\lambda$\n短路支节", loc="left")
        d += elm.Line().at((2.9, 0.7)).down().to((2.9, 0))
        d += elm.Ground().at((2.9, 0))
        d += elm.Line().at((2.9, 2)).to((3.6, 2))
        d += elm.Resistor().at((3.6, 2)).down().to((3.6, 0)).label("$Z_L$\n$100+j50\\,\\Omega$", loc="right")
        d += elm.Line().at((0, 0)).to((3.6, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax2, stub)
    ax2.set_title("传输线 + 并联短路支节（1 GHz）", fontsize=9.5)
    return save(fig, "2.18", "single-stub-match", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _smith(output_dir),
        _l_match(output_dir),
        _match_overview(output_dir),
        _conjugate_power(output_dir),
        _reflection_mismatch(output_dir),
        _match_network_role(output_dir),
        _l_match_lowpass(output_dir),
        _l_match_example(output_dir),
        _l_match_highpass(output_dir),
        _l_match_q(output_dir),
        _pi_t_networks(output_dir),
        _gamma_plane_map(output_dir),
        _constant_r_circles(output_dir),
        _constant_x_arcs(output_dir),
        _smith_key_vswr(output_dir),
        _smith_moves(output_dir),
        _shunt_move_admittance(output_dir),
        _line_rotation_gamma(output_dir),
        _smith_match_example(output_dir),
        _single_stub_match(output_dir),
    ]
