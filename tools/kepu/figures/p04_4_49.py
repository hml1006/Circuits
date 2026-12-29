"""4.49 MEMS 力学与传感器：悬臂梁、集总模型、幅频与惠斯通电桥。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.49"]


def _beam(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(a) 悬臂梁：固定端弯矩最大", fontsize=10)

    ax.add_patch(
        Rectangle(
            (0.04, 0.30), 0.07, 0.45, facecolor="#BBBBBB", edgecolor="#666666"
        )
    )
    ax.add_patch(
        Rectangle(
            (0.11, 0.50), 0.68, 0.05, facecolor="#9CC3E5", edgecolor=PRIMARY, linewidth=1.2
        )
    )
    ax.annotate(
        "", xy=(0.79, 0.40), xytext=(0.79, 0.62),
        arrowprops={"arrowstyle": "-|>", "color": SECONDARY, "lw": 1.6},
    )
    ax.text(0.80, 0.44, "$F$", fontsize=10, color=SECONDARY)
    ax.text(0.79, 0.31, "$w_{max}$", fontsize=10, color=SECONDARY, ha="center")
    ax.annotate(
        "", xy=(0.11, 0.22), xytext=(0.79, 0.22),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.45, 0.15, "长度 $L$", fontsize=9.5, color="#555555", ha="center")
    ax.text(0.13, 0.60, "厚度 $h$", fontsize=9, color="#333333")
    ax.text(0.05, 0.80, "固定端", fontsize=9, color="#333333")
    ax.text(0.70, 0.80, "自由端", fontsize=9, color="#333333")


def _lumped(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(b) 质量-弹簧-阻尼模型", fontsize=10)

    ax.plot([0.15, 0.75], [0.90, 0.90], color="#666666", linewidth=2.0)
    spring_x = 0.45
    ys = np.linspace(0.88, 0.66, 9)
    xs = np.array([spring_x + (0.05 if i % 2 else -0.05) for i in range(len(ys))])
    xs[0] = spring_x
    xs[-1] = spring_x
    ax.plot(xs, ys, color=PRIMARY, linewidth=1.4)
    ax.text(0.51, 0.79, "$k$", fontsize=10, color=PRIMARY)

    ax.add_patch(
        Rectangle(
            (0.32, 0.40), 0.26, 0.20, facecolor="#F5D6C3", edgecolor=SECONDARY, linewidth=1.2
        )
    )
    ax.text(0.45, 0.50, "$m$", fontsize=11, ha="center", va="center")

    ax.plot([0.58, 0.72], [0.60, 0.60], color=ACCENT, linewidth=1.2)
    ax.plot([0.72, 0.72], [0.60, 0.44], color=ACCENT, linewidth=1.2)
    ax.add_patch(
        Rectangle(
            (0.66, 0.30), 0.12, 0.14, facecolor="white", edgecolor=ACCENT, linewidth=1.2
        )
    )
    ax.plot([0.69, 0.75], [0.40, 0.34], color=ACCENT, linewidth=1.2)
    ax.plot([0.69, 0.75], [0.34, 0.40], color=ACCENT, linewidth=1.2)
    ax.plot([0.66, 0.78], [0.28, 0.28], color="#666666", linewidth=1.6)
    ax.text(0.80, 0.37, "$c$", fontsize=10, color=ACCENT)

    ax.annotate(
        "", xy=(0.62, 0.55), xytext=(0.32, 0.55),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.47, 0.60, "$x$", fontsize=10, color="#555555", ha="center")


def _response(ax) -> None:
    r = np.logspace(-1, 1, 700)
    for zeta, color, label in (
        (0.05, SECONDARY, r"$\zeta=0.05$"),
        (0.2, OKABE_ITO["orange"], r"$\zeta=0.2$"),
        (0.7, PRIMARY, r"$\zeta=0.7$"),
    ):
        mag = 1 / np.sqrt((1 - r**2) ** 2 + (2 * zeta * r) ** 2)
        ax.semilogx(r, 20 * np.log10(mag), color=color, label=label)
    ax.axhline(0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax.set_xlabel("频率比 $f/f_0$")
    ax.set_ylabel("位移幅值 (dB)")
    ax.set_title(r"(c) $\zeta$ 越小峰越高，$Q\approx1/(2\zeta)$", fontsize=10)
    ax.set_ylim(-40, 30)
    ax.grid(True, which="both", linestyle="--", alpha=0.55)
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)


def _bridge(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(d) 压阻全桥：两增两减", fontsize=10)

    top, right, bottom, left = (0.5, 0.86), (0.82, 0.55), (0.5, 0.24), (0.18, 0.55)

    def resistor(p, q, label):
        p = np.array(p)
        q = np.array(q)
        vec = q - p
        length = np.hypot(*vec)
        u = vec / length
        n = np.array([-u[1], u[0]])
        ts = np.linspace(0.2, 0.8, 7)
        offsets = [0, 0.025, -0.025, 0.025, -0.025, 0.025, 0]
        pts = [p + u * length * t + n * o for t, o in zip(ts, offsets)]
        xs = [p[0]] + [pt[0] for pt in pts] + [q[0]]
        ys = [p[1]] + [pt[1] for pt in pts] + [q[1]]
        ax.plot(xs, ys, color=PRIMARY, linewidth=1.3)
        mid = p + u * length * 0.5 + n * 0.09
        ax.text(mid[0], mid[1], label, fontsize=8.5, ha="center", va="center")

    resistor(top, right, "$R+\\Delta R$")
    resistor(right, bottom, "$R-\\Delta R$")
    resistor(bottom, left, "$R-\\Delta R$")
    resistor(left, top, "$R+\\Delta R$")

    ax.plot([top[0], top[0]], [0.93, 0.86], color="#333333", linewidth=1.0)
    ax.plot([bottom[0], bottom[0]], [0.10, 0.24], color="#333333", linewidth=1.0)
    ax.text(0.53, 0.94, "$V_s$", fontsize=10)
    ax.plot([left[0], 0.06], [left[1], left[1]], color=SECONDARY, linewidth=1.2)
    ax.plot([right[0], 0.94], [right[1], right[1]], color=SECONDARY, linewidth=1.2)
    ax.text(0.03, 0.58, "$V_{out}$", fontsize=9.5, color=SECONDARY)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.49）：弹性力学、梁挠度、模态、薄膜应力、传感器与算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, circuit, panel_grid, save


def _stress_strain(output_dir: Path | None) -> Path:
    """应力微元体与单轴拉伸的泊松收缩示意。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.2)

    ax1.set_xlim(-1.9, 1.9)
    ax1.set_ylim(-1.9, 1.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.add_patch(
        Rectangle((-0.8, -0.8), 1.6, 1.6, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.5)
    )
    for y in (-0.35, 0.35):
        ax1.annotate("", xy=(-1.55, y), xytext=(-0.85, y),
                     arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))
        ax1.annotate("", xy=(1.55, y), xytext=(0.85, y),
                     arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))
    for x in (-0.35, 0.35):
        ax1.annotate("", xy=(x, 1.55), xytext=(x, 0.85),
                     arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.4))
        ax1.annotate("", xy=(x, -1.55), xytext=(x, -0.85),
                     arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.4))
    ax1.text(1.42, 0.45, r"$\sigma_x$", fontsize=10, color=SECONDARY)
    ax1.text(0.48, 1.55, r"$\sigma_y$", fontsize=10, color=PRIMARY)
    ax1.plot([0], [0], "o", color="#333333", ms=4)
    ax1.text(0, 0.12, r"$\sigma_z$ 垂直纸面向外", ha="center", fontsize=8.5, color="#333333")
    ax1.text(0, -1.72, "微元体：三个正应力分别作用在三个面上", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("(a) 微元体：三向应力", fontsize=10)

    ax2.set_xlim(-1.9, 1.9)
    ax2.set_ylim(-1.5, 1.5)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.add_patch(
        Rectangle((-1.0, -0.5), 2.0, 1.0, facecolor="none", edgecolor=GREY, ls="--", lw=1.2)
    )
    ax2.add_patch(
        Rectangle((-1.35, -0.36), 2.7, 0.72, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.5)
    )
    ax2.text(-1.0, -0.78, r"原长 $L_0$", fontsize=8.5, color="#555555", ha="center")
    ax2.annotate("", xy=(1.78, 0.0), xytext=(1.36, 0.0),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.3))
    ax2.text(1.78, 0.16, r"$\Delta L$", fontsize=9, color=SECONDARY, ha="right")
    ax2.annotate("", xy=(0.0, 0.95), xytext=(0.0, 0.38),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax2.text(0.12, 0.72, r"横向收缩 $-\nu\varepsilon_x$", fontsize=8.8, color=ACCENT)
    ax2.text(0, -1.05, r"$\varepsilon_x=\Delta L/L_0$", fontsize=9.5, ha="center")
    ax2.text(0, -1.32, "示意：变形已放大；硅的泊松比约 0.28", ha="center", fontsize=8.3, color="#555555")
    ax2.set_title("(b) 单轴拉伸：伸长与横向收缩", fontsize=10)
    return save(fig, "4.49", "mems-stress-strain", output_dir)


def _beam_deflect(output_dir: Path | None) -> Path:
    """悬臂梁、固支梁、简支梁在集中力下的挠度形状与弯矩分布。"""
    fig, axes = panel_grid(6, ncols=3, width=3.15, height=2.5)
    x = np.linspace(0, 1, 400)

    def shape_cantilever(xx):
        return xx**2 * (3 - xx) / 2

    def shape_fixed(xx):
        xx = np.asarray(xx)
        return np.where(xx <= 0.5, 4 * xx**2 * (3 - 4 * xx),
                        4 * (1 - xx) ** 2 * (3 - 4 * (1 - xx)))

    def shape_simple(xx):
        xx = np.asarray(xx)
        half = xx * (3 - 4 * xx**2)
        return np.where(xx <= 0.5, half, (1 - xx) * (3 - 4 * (1 - xx) ** 2))

    def wall(ax, x0, side):
        if side == "left":
            ax.add_patch(Rectangle((x0 - 0.09, -0.22), 0.09, 0.44, facecolor="#CCCCCC",
                                   edgecolor="#555555", lw=0.8))
        else:
            ax.add_patch(Rectangle((x0, -0.22), 0.09, 0.44, facecolor="#CCCCCC",
                                   edgecolor="#555555", lw=0.8))

    def pin(ax, x0):
        ax.add_patch(Polygon([(x0, -0.03), (x0 - 0.08, -0.2), (x0 + 0.08, -0.2)],
                                 closed=True, facecolor="#DDDDDD", edgecolor="#555555", lw=0.8))
        ax.plot([x0 - 0.12, x0 + 0.12], [-0.22, -0.22], color="#555555", lw=1.2)

    cases = [
        ("悬臂梁", r"$k=3EI/L^3$", r"$w_{max}=FL^3/(3EI)$", shape_cantilever,
         lambda xx: 1 - xx, "fixed-free", 1.0, "固定端 $M=FL$"),
        ("固支梁", r"$k=192EI/L^3$", r"$w_{max}=FL^3/(192EI)$", shape_fixed,
         lambda xx: np.where(xx <= 0.5, xx / 2 - 1 / 8, (1 - xx) / 2 - 1 / 8), "fixed-fixed", 0.5,
         "两端与中点各 $FL/8$"),
        ("简支梁", r"$k=48EI/L^3$", r"$w_{max}=FL^3/(48EI)$", shape_simple,
         lambda xx: np.where(xx <= 0.5, xx / 2, (1 - xx) / 2), "simple", 0.5, "中点 $M=FL/4$"),
    ]

    for i, (name, ktxt, wtxt, shape_fn, moment_fn, support, load_pos, mnote) in enumerate(cases):
        ax = axes[i]
        ax.set_xlim(-0.18, 1.18)
        ax.set_ylim(-0.85, 0.55)
        ax.axis("off")
        ax.plot([0, 1], [0, 0], color=GREY, ls="--", lw=1.0)
        w = shape_fn(x)
        ax.plot(x, -0.55 * w, color=PRIMARY, lw=1.8)
        ax.fill_between(x, 0, -0.55 * w, color=PRIMARY, alpha=0.10, lw=0)
        if support == "fixed-free":
            wall(ax, 0, "left")
        elif support == "fixed-fixed":
            wall(ax, 0, "left")
            wall(ax, 1, "right")
        else:
            pin(ax, 0)
            pin(ax, 1)
        ax.annotate("", xy=(load_pos, 0.01), xytext=(load_pos, 0.38),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
        ax.text(load_pos + 0.04, 0.27, "$F$", fontsize=10, color=SECONDARY)
        ymax = -0.55 * np.max(w)
        ax.plot([load_pos], [ymax], "o", color=SECONDARY, ms=5)
        ax.text(0.5, -0.80, wtxt, ha="center", fontsize=8.2, color="#333333")
        ax.set_title(name + "  " + ktxt, fontsize=9.8)

        axm = axes[i + 3]
        axm.set_xlim(-0.05, 1.05)
        axm.set_ylim(-0.28, 1.12)
        axm.axhline(0, color=GREY, lw=0.8)
        m = moment_fn(x)
        axm.plot(x, m, color=SECONDARY, lw=1.5)
        axm.fill_between(x, 0, m, color=SECONDARY, alpha=0.16, lw=0)
        axm.set_xlabel("位置 $x/L$", fontsize=8.5)
        axm.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
        axm.set_yticks([])
        axm.grid(True, axis="y", ls=":")
        axm.set_title("弯矩 $M/(FL)$：" + mnote, fontsize=8.8)
        if i == 0:
            axm.set_ylabel("弯矩", fontsize=8.5)

    fig.suptitle("同样集中力 $F$：刚度比 3 : 192 : 48（固支是悬臂的 64 倍），挠度形状与弯矩分布",
                 fontsize=10.5)
    return save(fig, "4.49", "mems-beam-deflect", output_dir)


def _beam_modes(output_dir: Path | None) -> Path:
    """悬臂梁与固支梁前三阶模态振型及频率比。"""
    fig, axes = panel_grid(6, ncols=3, width=3.0, height=2.15)
    x = np.linspace(0, 1, 400)

    def cant_mode(xx, bL):
        sig = (np.cosh(bL) + np.cos(bL)) / (np.sinh(bL) + np.sin(bL))
        phi = np.cosh(bL * xx) - np.cos(bL * xx) - sig * (np.sinh(bL * xx) - np.sin(bL * xx))
        return phi / np.max(np.abs(phi))

    def fixed_mode(xx, bL):
        sig = (np.cosh(bL) - np.cos(bL)) / (np.sinh(bL) - np.sin(bL))
        phi = np.cosh(bL * xx) - np.cos(bL * xx) - sig * (np.sinh(bL * xx) - np.sin(bL * xx))
        return phi / np.max(np.abs(phi))

    rows = [
        ("悬臂梁", [1.875, 4.694, 7.855], cant_mode, "fixed-free"),
        ("固支梁", [4.730, 7.853, 10.996], fixed_mode, "fixed-fixed"),
    ]
    for r, (name, roots, fn, support) in enumerate(rows):
        base = roots[0] ** 2
        for n, bL in enumerate(roots):
            ax = axes[r * 3 + n]
            ax.set_xlim(-0.08, 1.08)
            ax.set_ylim(-1.15, 1.15)
            ax.axis("off")
            ax.axhline(0, color=GREY, ls="--", lw=0.9)
            phi = fn(x, bL)
            if support == "fixed-fixed":
                phi = phi - phi[0] * (1 - x) - phi[-1] * x
            ax.plot(x, 0.85 * phi, color=PRIMARY if n % 2 == 0 else SECONDARY, lw=1.7)
            ax.fill_between(x, 0, 0.85 * phi, color=PRIMARY if n % 2 == 0 else SECONDARY,
                            alpha=0.10, lw=0)
            ax.add_patch(Rectangle((-0.08, -0.18), 0.08, 0.36, facecolor="#CCCCCC",
                                   edgecolor="#555555", lw=0.7))
            if support == "fixed-fixed":
                ax.add_patch(Rectangle((1.0, -0.18), 0.08, 0.36, facecolor="#CCCCCC",
                                       edgecolor="#555555", lw=0.7))
            else:
                ax.plot([1.0, 1.04], [-0.06, 0.06], color=GREY, lw=1.0)
            ratio = (bL**2) / base
            ax.set_title("%s 第 %d 阶\n$\\beta_%dL=%.3f$，$f_%d/f_1=%.2f$"
                         % (name, n + 1, n + 1, bL, n + 1, ratio), fontsize=8.6)
    fig.suptitle("前三阶模态振型：阶数越高波节越多、频率越高；同尺寸固支梁基频约为悬臂梁的 6.4 倍",
                 fontsize=10.2)
    return save(fig, "4.49", "mems-beam-modes", output_dir)


def _film_stress(output_dir: Path | None) -> Path:
    """残余应力对梁的影响：张应力拉紧、压应力变软、超过临界应力屈曲。"""
    fig, axes = panel_grid(3, width=3.3, height=2.7)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(-2.0, 2.3)
        ax.axis("off")
        for x0 in (0.35, 8.95):
            ax.add_patch(Rectangle((x0, -0.45), 0.7, 0.9, facecolor="#CCCCCC",
                                   edgecolor="#555555", lw=0.8))
        ax.text(0.7, -0.75, "锚点", ha="center", fontsize=8.0, color="#555555")
        ax.text(9.3, -0.75, "锚点", ha="center", fontsize=8.0, color="#555555")

    ax = axes[0]
    ax.add_patch(Rectangle((1.05, -0.09), 7.9, 0.18, facecolor="#DCEBF7",
                           edgecolor=PRIMARY, lw=1.2))
    arrow(ax, (1.0, 0), (0.15, 0), color=SECONDARY, lw=1.6)
    arrow(ax, (9.0, 0), (9.85, 0), color=SECONDARY, lw=1.6)
    ax.text(5.0, 0.55, "张应力：把梁往两头拉紧", ha="center", fontsize=8.8, color=SECONDARY)
    ax.text(5.0, 1.15, "刚度升，谐振频率升", ha="center", fontsize=8.8, color="#333333")
    ax.text(5.0, 1.75, "过大时可能拉断", ha="center", fontsize=8.2, color="#555555")
    ax.set_title("(a) 张应力 $\\sigma>0$", fontsize=10)

    ax = axes[1]
    ax.add_patch(Rectangle((1.05, -0.09), 7.9, 0.18, facecolor="#DCEBF7",
                           edgecolor=PRIMARY, lw=1.2))
    arrow(ax, (0.15, 0), (1.0, 0), color=PRIMARY, lw=1.6)
    arrow(ax, (9.85, 0), (9.0, 0), color=PRIMARY, lw=1.6)
    ax.text(5.0, 0.55, "压应力：把梁往中间挤", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(5.0, 1.15, "刚度降，谐振频率降", ha="center", fontsize=8.8, color="#333333")
    ax.text(5.0, 1.75, "但还没到临界值，梁仍平直", ha="center", fontsize=8.2, color="#555555")
    ax.set_title("(b) 压应力 $|\\sigma|<\\sigma_{cr}$", fontsize=10)

    ax = axes[2]
    xx = np.linspace(1.05, 8.95, 300)
    ww = 1.45 * (1 - np.cos(2 * np.pi * (xx - 1.05) / 7.9)) / 2
    ax.plot(xx, ww, color=SECONDARY, lw=2.4)
    ax.plot([1.05, 8.95], [0, 0], color=GREY, ls="--", lw=0.9)
    arrow(ax, (0.15, 0), (1.0, 0), color=PRIMARY, lw=1.6)
    arrow(ax, (9.85, 0), (9.0, 0), color=PRIMARY, lw=1.6)
    ax.text(5.0, 1.85, "超过临界值：突然拱起（屈曲）", ha="center", fontsize=8.8, color=SECONDARY)
    ax.text(5.0, -1.35, "$\\sigma_{cr}=\\frac{\\pi^2 E}{12}(h/L)^2\\frac{1}{1-\\nu^2}$",
            ha="center", fontsize=11, color="#333333")
    ax.set_title("(c) 压应力 $|\\sigma|>\\sigma_{cr}$", fontsize=10)

    fig.suptitle("残余应力改变梁的刚度：张应力抬高频率，压应力降低频率，压过头就屈曲",
                 fontsize=10.5)
    return save(fig, "4.49", "mems-film-stress", output_dir)


def _cantilever_example(output_dir: Path | None) -> Path:
    """算一遍：200 μm 硅悬臂梁的几何、刚度、等效质量与一阶频率（数值取自正文算例）。"""
    fig, (ax, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.add_patch(Rectangle((0.7, 2.6), 0.5, 1.5, facecolor="#CCCCCC", edgecolor="#555555", lw=0.9))
    ax.text(0.95, 4.35, "固定端", ha="center", fontsize=8.5, color="#333333")
    ax.add_patch(Rectangle((1.2, 3.15), 6.8, 0.35, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.4))
    ax.text(4.6, 3.85, "硅悬臂梁", ha="center", fontsize=9.2, color=PRIMARY)
    ax.annotate("", xy=(1.2, 2.55), xytext=(8.0, 2.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(4.6, 2.15, "$L=200\\ \\mu m$", ha="center", fontsize=9.2, color=SECONDARY)
    ax.annotate("", xy=(8.35, 3.15), xytext=(8.35, 3.50),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text(8.55, 3.30, "$h=2\\ \\mu m$", fontsize=8.8, color=PRIMARY, va="center")
    ax.text(4.6, 4.45, "宽 $b=10\\ \\mu m$（垂直纸面）", ha="center", fontsize=8.8, color="#333333")
    ax.text(0.35, 0.05,
            "$I=bh^3/12=6.67\\times10^{-24}\\ m^4$\n"
            "$k=3EI/L^3=0.325\\ N/m$\n"
            "$m_{eff}=0.24\\rho bhL=2.24\\times10^{-12}\\ kg$\n"
            "$f_0=\\frac{1}{2\\pi}\\sqrt{k/m_{eff}}\\approx60.7\\ kHz$",
            fontsize=8.5, color="#222222", va="bottom",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F9FC", edgecolor=PRIMARY, lw=0.8))
    ax.set_title("几何与算例数值：$E=130$ GPa，$\\rho=2330$ kg/m$^3$", fontsize=9.5)

    L = np.logspace(np.log10(50e-6), np.log10(500e-6), 300)
    f = 60.7e3 * (200e-6 / L) ** 2
    ax2.loglog(L * 1e6, f / 1e3, color=PRIMARY, lw=2.0)
    for Lm, fm, lab, off, ha in (
        (200, 60.7, "200 μm：60.7 kHz", (12, 10), "left"),
        (400, 15.2, "400 μm：15.2 kHz", (-10, 10), "right"),
    ):
        ax2.plot([Lm], [fm], "o", color=SECONDARY, ms=6)
        ax2.annotate(lab, xy=(Lm, fm), xytext=off, textcoords="offset points", ha=ha,
                     fontsize=8.6, color=SECONDARY)
    ax2.set_xlim(50, 500)
    ax2.set_ylim(9, 1100)
    ax2.set_xticks([50, 100, 200, 400], ["50", "100", "200", "400"])
    ax2.set_yticks([10, 20, 50, 100, 200, 500, 1000], ["10", "20", "50", "100", "200", "500", "1000"])
    ax2.minorticks_off()
    ax2.set_xlabel("梁长 $L$ (μm，对数刻度)")
    ax2.set_ylabel("一阶频率 $f_0$ (kHz，对数刻度)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("按 $f_0\\propto1/L^2$ 缩放：L 翻倍，f 降为 1/4", fontsize=9.5)
    ax2.text(0.04, 0.08, "L 翻倍：$k$ 降 8 倍，$m$ 增 2 倍\n所以频率降为 1/4",
             transform=ax2.transAxes, fontsize=8.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF4E0", edgecolor=ORANGE, lw=0.8))
    return save(fig, "4.49", "mems-cantilever-example", output_dir)


def _cap_example(output_dir: Path | None) -> Path:
    """算一遍：1 g 加速度在差分电容上产生约 0.098 fF 的信号（数值取自正文算例）。"""
    fig, (ax, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.add_patch(Rectangle((0.6, 2.4), 0.35, 1.7, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((9.05, 2.4), 0.35, 1.7, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((4.3, 2.2), 1.4, 2.1, facecolor="#F5D6C3", edgecolor=SECONDARY, lw=1.2))
    ax.text(5.0, 3.25, "质量块\n$m=1\\ \\mu g$", ha="center", va="center", fontsize=8.8)
    # 左右弹簧
    for x0, x1 in ((0.95, 4.3), (5.7, 9.05)):
        xs = np.linspace(x0, x1, 9)
        ys = np.array([3.25 + (0.14 if i % 2 else -0.14) for i in range(9)])
        ys[0], ys[-1] = 3.25, 3.25
        ax.plot(xs, ys, color=PRIMARY, lw=1.2)
    ax.text(2.4, 3.65, "$k=100$ N/m", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(7.6, 3.65, "$k=100$ N/m", ha="center", fontsize=8.5, color=PRIMARY)
    # 两侧电极
    ax.add_patch(Rectangle((3.55, 2.2), 0.16, 2.1, facecolor=PRIMARY, edgecolor="none"))
    ax.add_patch(Rectangle((6.29, 2.2), 0.16, 2.1, facecolor=PRIMARY, edgecolor="none"))
    ax.text(3.35, 1.85, "固定电极", ha="center", fontsize=8.0, color=PRIMARY)
    ax.text(6.65, 1.85, "固定电极", ha="center", fontsize=8.0, color=PRIMARY)
    ax.annotate("", xy=(3.72, 5.2), xytext=(4.3, 5.2),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=0.9))
    ax.text(3.2, 5.35, "$d_0=2\\ \\mu m$", fontsize=8.2, color="#555555")
    ax.annotate("", xy=(6.3, 4.55), xytext=(7.7, 4.55),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
    ax.text(7.9, 4.55, "$a_{ext}$", fontsize=9.5, color=ORANGE, va="center")
    ax.text(5.0, 0.55, "$x=ma/k=0.098$ nm（示意放大）", ha="center", fontsize=8.8, color=SECONDARY)
    ax.set_title("质量块-弹簧-差分电容：1 g 只移动约 0.1 nm", fontsize=9.5)

    g = np.linspace(0, 4, 100)
    dc = 0.0981 * g
    ax2.plot(g, dc, color=PRIMARY, lw=2.0)
    ax2.plot([1], [0.0981], "o", color=SECONDARY, ms=6)
    ax2.annotate("1 g：0.098 fF\n($\\Delta C/C_0=9.8\\times10^{-5}$)", xy=(1, 0.0981),
                 xytext=(1.45, 0.15), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 0.45)
    ax2.set_xlabel("加速度 (g)")
    ax2.set_ylabel("差分电容 $\\Delta C$ (fF)")
    ax2.grid(True, ls="--")
    ax2.set_title("小位移近似下 $\\Delta C$ 随加速度线性增长", fontsize=9.5)
    ax2.text(0.04, 0.80, "$C_0=1$ pF，$d_0=2\\ \\mu m$\n$\\Delta C\\approx C_0\\cdot 2x/d_0$",
             transform=ax2.transAxes, fontsize=8.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#F7F9FC", edgecolor=PRIMARY, lw=0.8))
    return save(fig, "4.49", "mems-cap-example", output_dir)


def _coriolis(output_dir: Path | None) -> Path:
    """科里奥利力方向与驱动/检测波形（替代正文 ASCII 流程块）。"""
    fig, (ax, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.0, 1.35])

    ax.set_xlim(-1.6, 1.9)
    ax.set_ylim(-1.6, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.annotate("", xy=(1.65, 0), xytext=(-1.2, 0),
                arrowprops=dict(arrowstyle="->", color="#777777", lw=1.1))
    ax.annotate("", xy=(0, 1.6), xytext=(0, -1.2),
                arrowprops=dict(arrowstyle="->", color="#777777", lw=1.1))
    ax.text(1.62, -0.16, "$x$（驱动）", fontsize=8.8, color="#555555", ha="right")
    ax.text(0.08, 1.5, "$y$（检测）", fontsize=8.8, color="#555555")
    ax.add_patch(Rectangle((-0.25, -0.25), 0.5, 0.5, facecolor="#F5D6C3",
                           edgecolor=SECONDARY, lw=1.3))
    ax.text(0, 0, "$m$", ha="center", va="center", fontsize=10)
    ax.annotate("", xy=(1.35, 0), xytext=(0.25, 0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax.text(0.82, 0.13, "$v$", fontsize=11, color=PRIMARY)
    ax.annotate("", xy=(0, -1.25), xytext=(0, -0.25),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax.text(0.12, -0.95, "$F_c$", fontsize=11, color=SECONDARY)
    # z 轴出纸面（圆点）与旋转方向
    ax.plot([0], [0], "o", color=ORANGE, ms=7)
    ax.add_patch(Circle((0, 0), 0.55, fill=False, edgecolor=ORANGE, lw=1.0, ls="--"))
    ax.annotate("", xy=(-0.45, 0.35), xytext=(-0.39, 0.40),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.3))
    ax.text(-1.55, 1.15, "$\\Omega$ 绕 $z$ 轴\n垂直纸面向外", fontsize=8.4, color=ORANGE)
    ax.text(0, -1.52, "$F_c=-2m\\Omega\\times v$，$\\Omega\\perp v$ 时最大",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_title("(a) 科里奥利力：同时垂直于 $\\Omega$ 与 $v$", fontsize=9.5)

    t = np.linspace(0, 2.5, 600)
    ax2.plot(t, np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8,
             label=r"驱动 $x(t)=X_d\sin\omega_d t$")
    ax2.plot(t, 0.65 * np.cos(2 * np.pi * t), color=SECONDARY, lw=1.8,
             label=r"检测 $y(t)=Y_s\cos\omega_d t\propto\Omega$")
    ax2.plot(t, 0.30 * np.sin(2 * np.pi * t), color=ORANGE, lw=1.5, ls="--",
             label="正交误差（与驱动同相）")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0.25, color=GREY, ls=":", lw=0.9)
    ax2.annotate("", xy=(0.25, -1.25), xytext=(0.0, -1.25),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax2.text(0.125, -1.40, "相差 $90^\\circ$", ha="center", fontsize=8.2, color="#333333")
    ax2.set_xlim(0, 2.5)
    ax2.set_ylim(-1.55, 1.75)
    ax2.set_xlabel("时间（驱动周期 $T_d$）")
    ax2.set_ylabel("归一化位移")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper center", frameon=False, fontsize=7.4)
    ax2.set_title("(b) 驱动、检测与正交误差的相位关系", fontsize=9.5)
    return save(fig, "4.49", "mems-coriolis", output_dir)


def _piezo_pressure(output_dir: Path | None) -> Path:
    """压阻式压力传感器：膜片剖面、压敏电阻顶视位置与惠斯通电桥连接。"""
    fig, axes = panel_grid(3, width=3.35, height=3.2)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.7), 2.5, 2.2, facecolor="#E0E0E0", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((7.0, 0.7), 2.5, 2.2, facecolor="#E0E0E0", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((0.5, 2.9), 9.0, 0.35, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.3))
    ax.text(5.0, 3.07, "硅膜片（厚 $h$）", ha="center", va="center", fontsize=8.2, color=PRIMARY)
    for x0 in (1.4, 7.9):
        ax.add_patch(Rectangle((x0, 3.25), 0.7, 0.22, facecolor="#F7C6A8",
                               edgecolor=SECONDARY, lw=0.9))
    ax.text(1.75, 3.62, "压敏电阻", ha="center", fontsize=7.8, color=SECONDARY)
    ax.text(8.25, 3.62, "压敏电阻", ha="center", fontsize=7.8, color=SECONDARY)
    for x0 in (3.7, 5.0, 6.3):
        arrow(ax, (x0, 0.25), (x0, 2.75), color=ORANGE, lw=1.5)
    ax.text(5.0, 0.2, "$P$：压力从背面进入", ha="center", fontsize=8.4, color=ORANGE)
    ax.text(5.0, 1.55, "背面腔体", ha="center", fontsize=8.5, color="#555555")
    ax.text(2.0, 1.4, "硅衬底", ha="center", fontsize=8.2, color="#555555")
    ax.set_title("(a) 剖面：膜片受压弯曲", fontsize=9.8)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((1.2, 1.2), 7.6, 7.6, facecolor="#F2F2F2", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((2.0, 2.0), 6.0, 6.0, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.3))
    res = [
        (4.5, 7.65, 1.0, 0.28, "$R_1$"),
        (7.65, 4.5, 0.28, 1.0, "$R_2$"),
        (4.5, 2.07, 1.0, 0.28, "$R_3$"),
        (2.07, 4.5, 0.28, 1.0, "$R_4$"),
    ]
    for x0, y0, w0, h0, lab in res:
        ax.add_patch(Rectangle((x0, y0), w0, h0, facecolor="#F7C6A8",
                               edgecolor=SECONDARY, lw=1.0))
        ax.text(x0 + w0 / 2, y0 + h0 + 0.35 if y0 > 5 else y0 - 0.55, lab,
                ha="center", fontsize=9.2, color=SECONDARY)
    ax.annotate("", xy=(5.0, 6.9), xytext=(5.0, 7.55),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(5.12, 7.15, "径向 $\\sigma_r$", fontsize=8.0, color=PRIMARY)
    ax.annotate("", xy=(4.15, 6.55), xytext=(5.85, 6.55),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
    ax.text(5.0, 6.15, "切向 $\\sigma_t$", ha="center", fontsize=8.0, color=GREEN)
    ax.text(5.0, 0.5, "四个电阻放在边缘中点，应力最大", ha="center", fontsize=8.0, color="#333333")
    ax.set_title("(b) 顶视图：压敏电阻位置", fontsize=9.8)

    ax = axes[2]
    import schemdraw.elements as elm

    def bridge(d):
        d += elm.Resistor().at((0, 2)).to((1.5, 0)).label("$R_1$", loc="top")
        d += elm.Resistor().at((1.5, 0)).to((0, -2)).label("$R_2$", loc="bottom")
        d += elm.Resistor().at((0, -2)).to((-1.5, 0)).label("$R_3$", loc="bottom")
        d += elm.Resistor().at((-1.5, 0)).to((0, 2)).label("$R_4$", loc="top")
        d += elm.Line().at((0, 2)).left().length(3.0)
        d += elm.SourceV().at((-3.0, 2)).down().length(4.0).label("$V_s$", loc="left")
        d += elm.Line().at((-3.0, -2)).right().length(3.0)
        d += elm.Dot().at((-1.5, 0))
        d += elm.Dot().at((1.5, 0))
        d += elm.Line().at((-1.5, 0)).left().length(0.8)
        d += elm.Line().at((1.5, 0)).right().length(0.8)
        d += elm.Label().at((-2.55, 0.35)).label("$-$", fontsize=10)
        d += elm.Label().at((2.55, 0.35)).label("$+$", fontsize=10)
        d += elm.Label().at((2.55, -0.55)).label("$V_{out}$", fontsize=9)

    circuit(ax, bridge, fontsize=9)
    ax.set_title("(c) 惠斯通电桥：两增两减相加", fontsize=9.8)
    ax.text(0.5, -0.12, "$R_1,R_3$ 增，$R_2,R_4$ 减", transform=ax.transAxes,
            ha="center", fontsize=8.2, color="#333333")
    return save(fig, "4.49", "mems-piezo-pressure", output_dir)


def _pressure_compare(output_dir: Path | None) -> Path:
    """压阻式与电容式压力传感器的结构、读出电路与指标并排对比。"""
    from matplotlib.patches import FancyBboxPatch

    fig, axes = panel_grid(2, width=4.6, height=3.9)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    def box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12",
                                    facecolor=fc, edgecolor=ec, lw=1.0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    ax = axes[0]
    ax.set_title("(a) 压阻式：膜片弯曲变电阻", fontsize=10)
    ax.add_patch(Rectangle((0.6, 7.2), 2.2, 1.4, facecolor="#E0E0E0", edgecolor="#555555", lw=0.9))
    ax.add_patch(Rectangle((7.2, 7.2), 2.2, 1.4, facecolor="#E0E0E0", edgecolor="#555555", lw=0.9))
    ax.add_patch(Rectangle((0.6, 8.6), 8.8, 0.3, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.1))
    for x0 in (1.5, 7.8):
        ax.add_patch(Rectangle((x0, 8.9), 0.7, 0.22, facecolor="#F7C6A8",
                               edgecolor=SECONDARY, lw=0.8))
    arrow(ax, (5.0, 6.2), (5.0, 8.4), color=ORANGE, lw=1.5)
    ax.text(5.15, 6.7, "$P$", fontsize=9.5, color=ORANGE)
    ax.text(5.0, 5.55, "膜片弯曲，边缘压敏电阻阻值变化", ha="center", fontsize=8.2, color="#333333")
    box(ax, 1.0, 3.9, 2.4, 0.95, "惠斯通电桥")
    box(ax, 3.9, 3.9, 2.2, 0.95, "放大 / ADC")
    box(ax, 6.6, 3.9, 2.4, 0.95, "电压输出 $V_{out}$", fc="#E8F5EE", ec=GREEN)
    arrow(ax, (3.4, 4.37), (3.9, 4.37), color="#555555", lw=1.2)
    arrow(ax, (6.1, 4.37), (6.6, 4.37), color="#555555", lw=1.2)
    ax.text(0.7, 3.15, "灵敏度：中（10~100 mV/V/bar）", fontsize=8.3, color="#333333")
    ax.text(0.7, 2.45, "功耗：mA 级；温漂大，需补偿", fontsize=8.3, color="#333333")
    ax.text(0.7, 1.75, "读出简单，直接出电压；线性度好", fontsize=8.3, color="#333333")
    ax.text(0.7, 1.05, "典型应用：汽车胎压、工业压力", fontsize=8.3, color="#555555")

    ax = axes[1]
    ax.set_title("(b) 电容式：膜片弯曲变间距", fontsize=10)
    ax.add_patch(Rectangle((0.6, 7.0), 2.2, 1.2, facecolor="#E0E0E0", edgecolor="#555555", lw=0.9))
    ax.add_patch(Rectangle((7.2, 7.0), 2.2, 1.2, facecolor="#E0E0E0", edgecolor="#555555", lw=0.9))
    ax.add_patch(Rectangle((0.6, 8.4), 8.8, 0.28, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.1))
    ax.add_patch(Rectangle((2.8, 7.3), 4.4, 0.22, facecolor="#BFBFBF", edgecolor="#555555", lw=0.9))
    ax.annotate("", xy=(7.9, 7.3), xytext=(7.9, 8.4),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(8.05, 7.8, "$d_0$", fontsize=8.8, color=SECONDARY)
    arrow(ax, (5.0, 6.1), (5.0, 8.2), color=ORANGE, lw=1.5)
    ax.text(5.15, 6.55, "$P$", fontsize=9.5, color=ORANGE)
    ax.text(5.0, 5.55, "膜片弯曲，膜片与固定极板间距变化", ha="center", fontsize=8.2, color="#333333")
    box(ax, 1.0, 3.9, 2.4, 0.95, "电容检测 C-V")
    box(ax, 3.9, 3.9, 2.2, 0.95, "放大 / ADC")
    box(ax, 6.6, 3.9, 2.4, 0.95, "数字输出", fc="#E8F5EE", ec=GREEN)
    arrow(ax, (3.4, 4.37), (3.9, 4.37), color="#555555", lw=1.2)
    arrow(ax, (6.1, 4.37), (6.6, 4.37), color="#555555", lw=1.2)
    ax.text(0.7, 3.15, "灵敏度：高（约为压阻式 10 倍）", fontsize=8.3, color="#333333")
    ax.text(0.7, 2.45, "功耗：$\\mu$A 级；温度系数小", fontsize=8.3, color="#333333")
    ax.text(0.7, 1.75, "需电容检测电路；线性度较差", fontsize=8.3, color="#333333")
    ax.text(0.7, 1.05, "典型应用：手机气压计、医疗", fontsize=8.3, color="#555555")
    return save(fig, "4.49", "mems-pressure-compare", output_dir)


def _mic_section(output_dir: Path | None) -> Path:
    """MEMS 电容麦克风剖面与信号链（替代正文 ASCII 流程块）。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.35, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    # 衬底与背腔
    ax.add_patch(Rectangle((0.5, 0.5), 2.4, 1.2, facecolor="#E0E0E0", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((7.1, 0.5), 2.4, 1.2, facecolor="#E0E0E0", edgecolor="#555555", lw=1.0))
    ax.text(5.0, 0.95, "背腔（声学通道）", ha="center", fontsize=8.2, color="#555555")
    # 支撑
    ax.add_patch(Rectangle((1.8, 1.7), 0.45, 1.4, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((7.75, 1.7), 0.45, 1.4, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    # 背极板（带声学孔）
    ax.add_patch(Rectangle((2.25, 2.0), 5.5, 0.24, facecolor="#B8C4CE", edgecolor="#555555", lw=1.0))
    for xh in (2.9, 3.7, 4.5, 5.3, 6.1, 6.9):
        ax.add_patch(Rectangle((xh - 0.1, 2.0), 0.2, 0.24, facecolor="white", edgecolor="none"))
    ax.text(5.0, 2.55, "背极板（固定，带声学孔）", ha="center", fontsize=8.2, color="#333333")
    # 可动薄膜
    ax.add_patch(Rectangle((2.25, 3.45), 5.5, 0.16, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.3))
    ax.text(5.0, 3.85, "可动薄膜（上极板）", ha="center", fontsize=8.4, color=PRIMARY)
    # 间距标注
    ax.annotate("", xy=(8.55, 2.24), xytext=(8.55, 3.45),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(8.72, 2.85, "$d_0$", fontsize=9.5, color=SECONDARY)
    ax.text(8.72, 2.35, "2~5 μm", fontsize=7.6, color=SECONDARY)
    # 声波
    for x0 in (3.4, 5.0, 6.6):
        arrow(ax, (x0, 6.6), (x0, 4.2), color=ORANGE, lw=1.4)
    ax.text(5.0, 6.75, "声波（声压 $P$）", ha="center", fontsize=8.6, color=ORANGE)
    # 偏压
    ax.plot([7.75, 9.35], [3.53, 3.53], color="#333333", lw=1.0)
    ax.plot([7.75, 9.35], [2.12, 2.12], color="#333333", lw=1.0)
    ax.plot([9.35, 9.35], [3.53, 2.95], color="#333333", lw=1.0)
    ax.plot([9.35, 9.35], [2.12, 2.70], color="#333333", lw=1.0)
    ax.plot([9.20, 9.50], [2.95, 2.95], color="#333333", lw=1.2)
    ax.plot([9.28, 9.42], [2.83, 2.83], color="#333333", lw=1.2)
    ax.plot([9.28, 9.42], [2.70, 2.70], color="#333333", lw=1.2)
    ax.text(9.55, 2.82, "$V_b$", fontsize=9.2, color="#333333", va="center")
    ax.set_title("(a) 剖面：声波推薄膜，间距变化", fontsize=9.8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 7.0)
    ax2.axis("off")
    steps = [
        (5.6, "声波声压 $P$"),
        (4.1, "薄膜振动 $\\delta d$"),
        (2.6, "电容变化 $\\Delta C\\approx C_0\\delta d/d_0$"),
        (1.1, "偏压读出 $\\Delta V=V_b\\Delta C/C_0$"),
    ]
    for y, text in steps:
        ax2.add_patch(FancyBboxPatch((0.8, y), 8.4, 0.95,
                                     boxstyle="round,pad=0.05,rounding_size=0.12",
                                     facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax2.text(5.0, y + 0.475, text, ha="center", va="center", fontsize=8.6, color="#222222")
    for y0, y1 in ((5.6, 5.05), (4.1, 3.55), (2.6, 2.05)):
        arrow(ax2, (5.0, y0), (5.0, y1), color="#555555", lw=1.3)
    ax2.text(5.0, 0.35, "外部偏压模式：灵敏度高、一致性好", ha="center", fontsize=8.2, color="#555555")
    ax2.set_title("(b) 信号链：声变电", fontsize=9.8)
    return save(fig, "4.49", "mems-mic-section", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.4))
    _beam(axes[0][0])
    _lumped(axes[0][1])
    _response(axes[1][0])
    _bridge(axes[1][1])
    fig.tight_layout()
    return [
        save_svg(fig, "4.49", "mems-mechanics-sensors", output_dir),
        _stress_strain(output_dir),
        _beam_deflect(output_dir),
        _beam_modes(output_dir),
        _film_stress(output_dir),
        _cantilever_example(output_dir),
        _cap_example(output_dir),
        _coriolis(output_dir),
        _piezo_pressure(output_dir),
        _pressure_compare(output_dir),
        _mic_section(output_dir),
    ]
