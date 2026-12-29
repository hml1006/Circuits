"""2.15 模拟乘法器：Gilbert 单元信号流与四象限乘积符号。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.15"]


def _box(ax, x, y, w, h, text, color):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.15",
            linewidth=1.2,
            edgecolor=color,
            facecolor=color,
            alpha=0.12,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10)


def _arrow(ax, start, end, text=None, color=OKABE_ITO["black"], offset=(0, 0.18)):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.3,
            color=color,
            shrinkA=0,
            shrinkB=0,
        )
    )
    if text:
        ax.text(
            (start[0] + end[0]) / 2 + offset[0],
            (start[1] + end[1]) / 2 + offset[1],
            text,
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=color,
        )


def _gilbert_block(ax):
    _box(ax, 0.9, 1.55, 2.3, 1.35, "下差分对\n$V_x\\to\\Delta I$", PRIMARY)
    _box(ax, 4.0, 1.55, 2.7, 1.35, "上交叉四管\n$V_y$ 控制分配", SECONDARY)
    _box(ax, 7.6, 1.55, 1.8, 1.35, "负载 $R_C$\n$I\\to V$", ACCENT)

    _arrow(ax, (0.1, 2.22), (0.9, 2.22), "$V_x$", color=PRIMARY)
    _arrow(ax, (3.2, 2.22), (4.0, 2.22), "$\\Delta I$", color=PRIMARY)
    _arrow(ax, (6.7, 2.22), (7.6, 2.22), "$\\Delta I_{out}$", color=SECONDARY)
    _arrow(ax, (9.4, 2.22), (10.1, 2.22), "$V_o$", color=ACCENT)
    _arrow(ax, (2.05, 0.55), (2.05, 1.55), "$I_{EE}$", color=OKABE_ITO["grey"])
    _arrow(ax, (5.35, 0.55), (5.35, 1.55), "$V_y$", color=SECONDARY)

    ax.text(
        5.1,
        0.02,
        "一路输入改“总电流”，另一路输入改“电流怎么分”，两件事相乘",
        ha="center",
        va="bottom",
        fontsize=9,
        color=OKABE_ITO["grey"],
    )
    ax.set_xlim(-0.1, 10.4)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("(a) Gilbert 单元：先压控电流，再交叉分配")


def _quadrants(ax):
    colors = {
        (1, 1): ACCENT,
        (-1, 1): SECONDARY,
        (-1, -1): ACCENT,
        (1, -1): SECONDARY,
    }
    names = {
        (1, 1): "$V_o>0$",
        (-1, 1): "$V_o<0$",
        (-1, -1): "$V_o>0$",
        (1, -1): "$V_o<0$",
    }
    for (sx, sy), color in colors.items():
        ax.add_patch(
            Rectangle(
                (0 if sx > 0 else -1, 0 if sy > 0 else -1),
                1,
                1,
                facecolor=color,
                alpha=0.13,
                edgecolor="none",
            )
        )
        ax.text(
            0.5 * sx,
            0.5 * sy,
            names[(sx, sy)],
            ha="center",
            va="center",
            fontsize=11,
            color=color,
        )

    gx, gy = np.meshgrid(np.linspace(-1, 1, 300), np.linspace(-1, 1, 300))
    ax.contour(gx, gy, gx * gy, levels=[-0.6, -0.25, 0.25, 0.6], colors=OKABE_ITO["grey"],
               linewidths=0.7, linestyles="--")
    ax.axhline(0, color=OKABE_ITO["black"], linewidth=1.0)
    ax.axvline(0, color=OKABE_ITO["black"], linewidth=1.0)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlabel("$V_x$（归一化）")
    ax.set_ylabel("$V_y$（归一化）")
    ax.set_aspect("equal")
    ax.set_title("(b) 四象限：输出符号由两输入符号决定")


def _figure(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10.8, 4.0))
    _gilbert_block(ax_a)
    _quadrants(ax_b)
    fig.tight_layout()
    return save_svg(fig, "2.15", "gilbert-four-quadrant", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.15）：公式配图
# ---------------------------------------------------------------------------

import schemdraw.elements as elm

from primitives import ACCENT, GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, point, save


def _kbox(ax, x, y, w, h, text, color, fontsize=9.5, face="#F4F8FB"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=1.3,
            edgecolor=color,
            facecolor=face,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _karrow(ax, p0, p1, color="#333333", lw=1.2, style="-|>", ls="-"):
    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=12, linewidth=lw,
                        color=color, linestyle=ls, shrinkA=0, shrinkB=0)
    )


def _multiplier_definition(output_dir: Path | None) -> Path:
    """定义 V_o=K V_x V_y（K=0.1 V^-1）：固定 V_y 的直线族与满量程算例。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)
    vx = np.linspace(-10, 10, 300)
    for vy, c, lab in ((2, SKY, "$V_y=2$ V"), (5, PRIMARY, "$V_y=5$ V"), (10, SECONDARY, "$V_y=10$ V")):
        ax1.plot(vx, 0.1 * vx * vy, color=c, lw=1.8, label=lab)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.plot([10], [10], "o", color=SECONDARY, ms=5)
    ax1.annotate("满量程点\n$V_o=0.1\\times10\\times10=10$ V", xy=(10, 10), xytext=(-9.7, 2.2),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-10.5, 10.5)
    ax1.set_ylim(-11, 11.5)
    ax1.set_xlabel("$V_x$ (V)")
    ax1.set_ylabel("$V_o$ (V)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax1.set_title("(a) 固定 $V_y$：$V_o$ 对 $V_x$ 是过原点的直线", fontsize=9.5)

    vals = np.array([[0.4, 1.0, 2.0], [1.0, 2.5, 5.0], [2.0, 5.0, 10.0]])
    ax2.imshow(vals, cmap="Blues", vmin=0, vmax=10, origin="lower")
    for i in range(3):
        for j in range(3):
            ax2.text(j, i, "%g V" % vals[i, j], ha="center", va="center", fontsize=10,
                     color="white" if vals[i, j] > 6 else "#222222")
    ax2.set_xticks([0, 1, 2], ["2", "5", "10"])
    ax2.set_yticks([0, 1, 2], ["2", "5", "10"])
    ax2.set_xlabel("$V_x$ (V)")
    ax2.set_ylabel("$V_y$ (V)")
    ax2.set_title("(b) $K=0.1$ V$^{-1}$ 时 $V_o=K V_x V_y$ 的取值 (V)", fontsize=9.5)
    return save(fig, "2.15", "multiplier-definition", output_dir)


def _quadrant_classes(output_dir: Path | None) -> Path:
    """一/二/四象限乘法器允许的输入范围。"""
    fig, axes = panel_grid(3, width=3.5, height=3.4)
    specs = [
        ((0, 10), (0, 10), "(a) 一象限\n两路均单极性（功率测量）"),
        ((-10, 10), (0, 10), "(b) 二象限\n$V_x$ 双极性、$V_y$ 单极性（调幅）"),
        ((-10, 10), (-10, 10), "(c) 四象限\n两路均双极性（调制解调、鉴相）"),
    ]
    for ax, ((x0, x1), (y0, y1), title) in zip(axes, specs):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=PRIMARY, alpha=0.16,
                               edgecolor=PRIMARY, lw=1.2))
        ax.axhline(0, color=GREY, lw=0.9)
        ax.axvline(0, color=GREY, lw=0.9)
        ax.set_xlim(-11, 11)
        ax.set_ylim(-11, 11)
        ax.set_aspect("equal")
        ax.set_xticks([-10, 0, 10])
        ax.set_yticks([-10, 0, 10])
        ax.set_xlabel("$V_x$ (V)")
        ax.set_ylabel("$V_y$ (V)")
        ax.grid(True, ls=":")
        ax.set_title(title, fontsize=8.8)
    return save(fig, "2.15", "quadrant-classes", output_dir)


def _translinear_loop(output_dir: Path | None) -> Path:
    """跨导线性环路：顺/逆时针 V_BE 之和相等；BJT 指数关系每 60 mV 电流乘 10。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    boxes = [
        (5.0, 8.2, "$Q_1$：$V_{BE1}$", PRIMARY),
        (8.3, 5.0, "$Q_2$：$V_{BE2}$", PRIMARY),
        (5.0, 1.8, "$Q_3$：$V_{BE3}$", SECONDARY),
        (1.7, 5.0, "$Q_4$：$V_{BE4}$", SECONDARY),
    ]
    for cx, cy, txt, c in boxes:
        _kbox(ax1, cx - 1.05, cy - 0.38, 2.1, 0.76, txt, c, fontsize=8.8, face="#FFFFFF")
    # 顺时针环路箭头：上 -> 右 -> 下 -> 左 -> 上
    _karrow(ax1, (6.15, 8.0), (8.0, 5.5), color=PRIMARY, lw=1.6)
    _karrow(ax1, (8.0, 4.5), (6.15, 2.0), color=PRIMARY, lw=1.6)
    _karrow(ax1, (3.85, 2.0), (2.0, 4.5), color=SECONDARY, lw=1.6)
    _karrow(ax1, (2.0, 5.5), (3.85, 8.0), color=SECONDARY, lw=1.6)
    ax1.text(7.6, 7.35, "顺时针（+）", fontsize=8.3, color=PRIMARY)
    ax1.text(2.4, 2.65, "逆时针（-）", fontsize=8.3, color=SECONDARY)
    ax1.text(5.0, 5.3, "$V_{BE1}+V_{BE2}$", ha="center", fontsize=9.6)
    ax1.text(5.0, 4.75, "$=V_{BE3}+V_{BE4}$", ha="center", fontsize=9.6)
    ax1.text(5.0, 4.15, "沿环路走一圈，净压降为 0", ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("(a) 跨导线性环路：顺时针 $V_{BE}$ 之和 = 逆时针之和", fontsize=9.3)

    vb = np.linspace(0.50, 0.72, 400)
    ic = 1e-15 * np.exp(vb / 0.026) * 1e6
    ax2.semilogy(vb * 1000, ic, color=PRIMARY, lw=2.0)
    for v0 in (0.60, 0.66):
        i0 = 1e-15 * np.exp(v0 / 0.026) * 1e6
        ax2.plot([v0 * 1000], [i0], "o", color=SECONDARY, ms=5)
        ax2.axvline(v0 * 1000, color=GREY, ls=":", lw=0.9)
    i60 = 1e-15 * np.exp(0.60 / 0.026) * 1e6
    i66 = 1e-15 * np.exp(0.66 / 0.026) * 1e6
    ax2.annotate("", xy=(655, i66), xytext=(655, i60),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(672, 14, "60 mV\n$\\times10$", ha="left", fontsize=8.5, color=ORANGE)
    ax2.text(510, 900, "$I_C=I_S e^{V_{BE}/V_T}$", fontsize=9, color=PRIMARY)
    ax2.set_xlim(500, 720)
    ax2.set_ylim(0.1, 3000)
    ax2.set_yticks([0.1, 1, 10, 100, 1000], ["0.1", "1", "10", "100", "1000"])
    from matplotlib.ticker import NullFormatter
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("$V_{BE}$ (mV)")
    ax2.set_ylabel("$I_C$ ($\\mu$A)")
    ax2.grid(True, which="major", ls="--")
    ax2.set_title("(b) 指数关系：$V_{BE}$ 每加 60 mV，$I_C$ 乘 10", fontsize=9.5)
    return save(fig, "2.15", "translinear-loop", output_dir)


def _diffpair_two_quadrant(output_dir: Path | None) -> Path:
    """差分对 + 受 V_y 控制的尾电流：ΔI_C∝V_x·V_y，但尾电流只能单向 → 二象限。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8)

    def build(d):
        d += elm.Line().at((0.4, 3.9)).to((5.2, 3.9))
        d += elm.Label().at((5.25, 3.9)).label("$+V_{CC}$", loc="right", fontsize=9)
        q1 = d.add(elm.BjtNpn(circle=True).at((0.9, 1.8)))
        q2 = d.add(elm.BjtNpn(circle=True).at((3.5, 1.8)))
        c1, c2 = q1.absanchors["collector"], q2.absanchors["collector"]
        e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
        b1, b2 = q1.absanchors["base"], q2.absanchors["base"]
        d += elm.Resistor().at((c1[0], 3.9)).down().to(c1).label("$R_C$", loc="bottom", fontsize=8)
        d += elm.Resistor().at((c2[0], 3.9)).down().to(c2).label("$R_C$", loc="bottom", fontsize=8)
        d += elm.Line().at(e1).down().to((e1[0], 0.5))
        d += elm.Line().at(e2).down().to((e2[0], 0.5))
        d += elm.Line().at((e1[0], 0.5)).to((e2[0], 0.5))
        d += elm.Dot().at((3.0, 0.5))
        d += elm.SourceI().at((3.0, 0.5)).down().to((3.0, -0.6)).label("$I_{EE}$", loc="right", fontsize=9)
        d += elm.Ground().at((3.0, -0.6))
        d += elm.Line().at(b1).left().to((0.25, 1.8))
        d += elm.Line().at(b2).left().to((2.55, 1.8))
        d += elm.Label().at((0.15, 1.8)).label("$+V_x/2$", loc="top", fontsize=9)
        d += elm.Label().at((2.45, 1.8)).label("$-V_x/2$", loc="top", fontsize=9)
        d += elm.Label().at((c1[0] + 0.25, 2.55)).label("$+$", fontsize=10, color=PRIMARY)
        d += elm.Label().at((c2[0] + 0.25, 2.55)).label("$-$", fontsize=10, color=SECONDARY)

    circuit(ax1, build, fontsize=8)
    ax1.set_xlim(-0.5, 6.4)
    ax1.set_ylim(-1.8, 4.65)
    ax1.annotate("$V_y$ 控制尾电流：$I_{EE}\\propto V_y$\n（电流源只能拉出，故 $V_y>0$）",
                 xy=(3.15, -0.15), xytext=(4.5, -1.2), fontsize=8.0, color=PRIMARY, ha="center",
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(3.0, 4.25, "$\\Delta I_C=I_{C1}-I_{C2}=I_{EE}\\tanh\\!\\left(\\frac{V_x}{2V_T}\\right)$",
             ha="center", fontsize=8.8)
    ax1.set_title("(a) 差分对 + 受控尾电流", fontsize=9.5)

    vx = np.linspace(-120, 120, 400)
    for iee, c, lab in ((0.5e-3, SKY, "$I_{EE}=0.5$ mA"), (1.0e-3, PRIMARY, "$I_{EE}=1$ mA"),
                        (2.0e-3, SECONDARY, "$I_{EE}=2$ mA")):
        ax2.plot(vx, iee * np.tanh(vx / 52.0) * 1e6, color=c, lw=1.8, label=lab)
    ax2.axvspan(-52, 52, color=GREEN, alpha=0.10, lw=0)
    ax2.text(0, 2140, "线性区 $|V_x|\\ll52$ mV", ha="center", fontsize=8.5, color=GREEN)
    ax2.set_xlim(-120, 120)
    ax2.set_ylim(0, 2350)
    ax2.set_xlabel("$V_x$ (mV)")
    ax2.set_ylabel("$\\Delta I_C$ ($\\mu$A)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8)
    ax2.set_title("(b) 斜率 $\\propto I_{EE}\\propto V_y$：$\\Delta I_C\\propto V_x V_y$", fontsize=9.5)
    return save(fig, "2.15", "diffpair-two-quadrant", output_dir)


def _gilbert_current_tree(output_dir: Path | None) -> Path:
    """Gilbert 单元电路与电流分配树：V_x 分总电流，V_y 交叉换向，输出两端相减。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=5.0, width_ratios=[1.05, 1.0])

    def gilbert(d):
        d += elm.Line().at((2.55, 6.0)).to((5.45, 6.0))
        d += elm.Label().at((5.5, 6.0)).label("$+V_{CC}$", loc="right", fontsize=9)
        q3 = d.add(elm.BjtNpn(circle=True).at((0.8, 2.9)))
        q4 = d.add(elm.BjtNpn(circle=True).at((2.7, 2.9)))
        q5 = d.add(elm.BjtNpn(circle=True).at((4.2, 2.9)))
        q6 = d.add(elm.BjtNpn(circle=True).at((6.0, 2.9)))
        q1 = d.add(elm.BjtNpn(circle=True).at((1.4, 1.0)))
        q2 = d.add(elm.BjtNpn(circle=True).at((4.4, 1.0)))

        e3, e4 = q3.absanchors["emitter"], q4.absanchors["emitter"]
        e5, e6 = q5.absanchors["emitter"], q6.absanchors["emitter"]
        c1, c2 = q1.absanchors["collector"], q2.absanchors["collector"]
        d += elm.Line().at(e3).to(e4)
        d += elm.Dot().at((c1[0], e3[1]))
        d += elm.Line().at((c1[0], e3[1])).to(c1)
        d += elm.Line().at(e5).to(e6)
        d += elm.Dot().at((c2[0], e5[1]))
        d += elm.Line().at((c2[0], e5[1])).to(c2)

        c3, c4 = q3.absanchors["collector"], q4.absanchors["collector"]
        c5, c6 = q5.absanchors["collector"], q6.absanchors["collector"]
        d += elm.Line().at(c3).up().to((c3[0], 4.6))
        d += elm.Line().at((c3[0], 4.6)).to((2.9, 4.6))
        d += elm.Line().at(c6).up().to((c6[0], 4.6))
        d += elm.Line().at((c6[0], 4.6)).to((2.9, 4.6))
        d += elm.Dot().at((2.9, 4.6))
        d += elm.Resistor().at((2.9, 4.6)).up().to((2.9, 6.0)).label("$R_{C1}$", fontsize=8)
        d += elm.Line().at(c4).up().to((c4[0], 4.1))
        d += elm.Line().at((c4[0], 4.1)).to((5.15, 4.1))
        d += elm.Line().at(c5).up().to((c5[0], 4.1))
        d += elm.Line().at((c5[0], 4.1)).to((5.15, 4.1))
        d += elm.Dot().at((c5[0], 4.1))
        d += elm.Dot().at((5.15, 4.1))
        d += elm.Resistor().at((5.15, 4.1)).up().to((5.15, 6.0)).label("$R_{C2}$", fontsize=8)

        e1, e2 = q1.absanchors["emitter"], q2.absanchors["emitter"]
        d += elm.Line().at(e1).down().to((e1[0], 0.0))
        d += elm.Line().at(e2).down().to((e2[0], 0.0))
        d += elm.Line().at((e1[0], 0.0)).to((e2[0], 0.0))
        d += elm.Dot().at((3.65, 0.0))
        d += elm.SourceI().at((3.65, 0.0)).down().to((3.65, -1.0)).label("$I_{EE}$", loc="bottom", fontsize=9)
        d += elm.Ground().at((3.65, -1.0))

        b1, b2 = q1.absanchors["base"], q2.absanchors["base"]
        b3, b4 = q3.absanchors["base"], q4.absanchors["base"]
        b5, b6 = q5.absanchors["base"], q6.absanchors["base"]
        d += elm.Line().at(b1).left().to((0.45, 1.0))
        d += elm.Line().at(b2).left().to((3.55, 1.0))
        d += elm.Line().at(b3).left().to((0.2, 2.9))
        d += elm.Line().at(b4).left().to((2.1, 2.9))
        d += elm.Line().at(b5).left().to((3.9, 2.9))
        d += elm.Line().at(b6).left().to((5.45, 2.9))
        d += elm.Dot(open=True).at((2.9, 4.75))
        d += elm.Dot(open=True).at((5.15, 4.35))

    circuit(ax1, gilbert, fontsize=8)
    ax1.set_xlim(-0.2, 7.15)
    ax1.set_ylim(-2.45, 6.65)
    ax1.text(0.42, 1.0, "$+V_x/2$", fontsize=8.3, va="center", ha="right")
    ax1.text(3.52, 1.0, "$-V_x/2$", fontsize=8.3, va="center", ha="right")
    ax1.text(0.5, 3.35, "$+V_y/2$", fontsize=8.3, va="bottom", ha="center")
    ax1.text(2.4, 3.35, "$-V_y/2$", fontsize=8.3, va="bottom", ha="center")
    ax1.text(3.85, 3.35, "$-V_y/2$", fontsize=8.3, va="bottom", ha="center")
    ax1.text(5.72, 3.35, "$+V_y/2$", fontsize=8.3, va="bottom", ha="center")
    ax1.text(2.75, 4.3, "$v_o^+$", fontsize=8.8, color=PRIMARY, ha="right")
    ax1.text(5.35, 4.35, "$v_o^-$", fontsize=8.8, color=SECONDARY, ha="left")
    ax1.text(3.55, -2.18, "下管 $Q_1,Q_2$：$V_x$ 把 $I_{EE}$ 分成两路\n上管 $Q_3$ 到 $Q_6$：$V_y$ 交叉换向，输出再相减",
             ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("(a) Gilbert 单元：下管分总电流，上管交叉换向", fontsize=9.3)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.3)
    ax2.axis("off")

    def tnode(x, y, txt, c, w=1.75, h=0.5, fs=8.5):
        _kbox(ax2, x - w / 2, y - h / 2, w, h, txt, c, fontsize=fs, face="#FFFFFF")

    tnode(5.0, 0.5, "$I_{EE}$", GREY, w=1.3)
    tnode(2.6, 1.75, "$I_{C1}$", PRIMARY, w=1.2)
    tnode(7.4, 1.75, "$I_{C2}$", SECONDARY, w=1.2)
    tnode(1.15, 3.05, "$I_{C3}$", PRIMARY, w=1.1)
    tnode(3.3, 3.05, "$I_{C4}$", SECONDARY, w=1.1)
    tnode(6.7, 3.05, "$I_{C5}$", SECONDARY, w=1.1)
    tnode(8.85, 3.05, "$I_{C6}$", PRIMARY, w=1.1)
    tnode(2.2, 4.35, "$I_{out+}=I_{C3}+I_{C6}$", PRIMARY, w=2.9)
    tnode(7.8, 4.35, "$I_{out-}=I_{C4}+I_{C5}$", SECONDARY, w=2.9)
    tnode(5.0, 5.65, "$\\Delta I_{out}=I_{out+}-I_{out-}$", PRIMARY, w=4.6, h=0.6, fs=9)

    _karrow(ax2, (4.7, 0.78), (2.9, 1.48), color=PRIMARY)
    _karrow(ax2, (5.3, 0.78), (7.1, 1.48), color=SECONDARY)
    ax2.text(5.0, 1.1, "$V_x$ 分配", ha="center", fontsize=8.3, color=ORANGE)
    for p0, p1, c in (((2.3, 2.0), (1.4, 2.78), PRIMARY), ((2.9, 2.0), (3.15, 2.78), SECONDARY),
                      ((7.1, 2.0), (6.85, 2.78), SECONDARY), ((7.7, 2.0), (8.6, 2.78), PRIMARY)):
        _karrow(ax2, p0, p1, color=c)
    ax2.text(5.0, 2.45, "$V_y$：每路再分", ha="center", fontsize=8.3, color=ORANGE)
    for p0, p1, c in (((1.15, 3.3), (1.6, 4.08), PRIMARY), ((8.85, 3.3), (8.4, 4.08), PRIMARY),
                      ((3.3, 3.3), (3.0, 4.08), SECONDARY), ((6.7, 3.3), (7.0, 4.08), SECONDARY)):
        _karrow(ax2, p0, p1, color=c)
    _karrow(ax2, (2.2, 4.6), (3.8, 5.32), color=PRIMARY)
    _karrow(ax2, (7.8, 4.6), (6.2, 5.32), color=SECONDARY)
    ax2.set_title("(b) 电流分配树：先按 $V_x$ 分，再按 $V_y$ 交叉分", fontsize=9.3)
    return save(fig, "2.15", "gilbert-current-tree", output_dir)


def _tanh_transfer(output_dir: Path | None) -> Path:
    """tanh 传输特性：线性区 |V|≪52 mV、饱和区与线性近似误差。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)
    vt = 26.0
    v = np.linspace(-150, 150, 500)
    x = v / (2 * vt)
    ax1.plot(v, np.tanh(x), color=PRIMARY, lw=1.9, label="$\\tanh(V/2V_T)$")
    ax1.plot(v, x, "--", color=ORANGE, lw=1.4, label="线性近似 $V/2V_T$")
    ax1.axvspan(-52, 52, color=GREEN, alpha=0.10, lw=0)
    ax1.axhline(1, color=GREY, ls=":", lw=0.9)
    ax1.axhline(-1, color=GREY, ls=":", lw=0.9)
    ax1.text(-145, 1.3, "线性误差：20 mV 内 <5%；52 mV 处约 24%", fontsize=8.3, color="#333333")
    ax1.text(145, 1.05, "饱和切换：$\\pm I_{EE}$", ha="right", fontsize=8.3, color=GREY)
    point(ax1, 52, np.tanh(1.0), "52 mV", dx=10, dy=-18, color=SECONDARY)
    ax1.plot([52], [1.0], "o", color=ORANGE, ms=5)
    ax1.text(0, -1.28, "线性区 $|V|\\ll52$ mV", ha="center", fontsize=8.5, color=GREEN)
    ax1.set_xlim(-150, 150)
    ax1.set_ylim(-1.42, 1.5)
    ax1.set_xlabel("差分输入 $V$ (mV)")
    ax1.set_ylabel("归一化差模电流")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8)
    ax1.set_title("(a) 单级：小信号才像直线，大了就饱和", fontsize=9.5)

    for vy, c, lab in ((26, SKY, "$V_y=26$ mV"), (52, PRIMARY, "$V_y=52$ mV"), (104, SECONDARY, "$V_y=104$ mV")):
        ax2.plot(v, np.tanh(v / 52.0) * np.tanh(vy / 52.0), color=c, lw=1.8, label=lab)
        vm = np.abs(v) <= 60
        ax2.plot(v[vm], (v[vm] / 52.0) * (vy / 52.0), "--", color=c, lw=0.9, alpha=0.8)
    ax2.axvspan(-52, 52, color=GREEN, alpha=0.10, lw=0)
    ax2.text(0, 1.02, "虚线：线性近似（仅 $|V_x|<52$ mV 内贴合）", ha="center", fontsize=8.2, color="#333333")
    ax2.set_xlim(-150, 150)
    ax2.set_ylim(-1.1, 1.16)
    ax2.set_xlabel("$V_x$ (mV)")
    ax2.set_ylabel("$\\Delta I_{out}/I_{EE}$")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8)
    ax2.set_title("(b) 两级相乘：$V_y$ 越大，输出越早饱和", fontsize=9.5)
    return save(fig, "2.15", "tanh-transfer", output_dir)


def _gilbert_example(output_dir: Path | None) -> Path:
    """算一遍：I_EE=1mA、Vx=Vy=10mV、Rc1+Rc2=2kΩ、VT=26mV → 37 µA、74 mV。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=4.1)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    steps = [
        "① 归一化：$V_x/(2V_T)=10\\,\\mathrm{mV}/52\\,\\mathrm{mV}=0.192$",
        "② 小信号相乘：$\\Delta I_{out}/I_{EE}=0.192^2=0.037$",
        "③ 乘尾电流：$\\Delta I_{out}=1\\,\\mathrm{mA}\\times0.037=37\\,\\mu\\mathrm{A}$",
        "④ 乘负载：$V_o=2\\,\\mathrm{k}\\Omega\\times37\\,\\mu\\mathrm{A}=74\\,\\mathrm{mV}$",
        "⑤ 反推标度因子：$K=V_o/(V_xV_y)=740\\,\\mathrm{V^{-1}}$",
    ]
    for i, txt in enumerate(steps):
        y = 6.05 - i * 1.3
        _kbox(ax1, 0.25, y, 9.5, 0.86, txt, PRIMARY if i < 4 else SECONDARY, fontsize=8.8)
        if i < 4:
            _karrow(ax1, (5.0, y), (5.0, y - 0.44), color=GREY)
    ax1.set_title("(a) 代入算例：从 10 mV 到 74 mV", fontsize=9.5)

    v = np.linspace(0, 30, 300)
    exact = 2000.0 * np.tanh(v / 52.0) ** 2
    lin = 0.74 * v ** 2
    ax2.plot(v, exact, color=PRIMARY, lw=1.9, label="精确（两级 tanh）")
    ax2.plot(v, lin, "--", color=ORANGE, lw=1.3, label="小信号近似 $V_o=0.74\\,V_xV_y$（mV）")
    ax2.plot([10, 20], [72.2, 269.1], "o", color=SECONDARY, ms=5)
    ax2.annotate("10 mV：约 74 mV", xy=(10, 72.2), xytext=(1.2, 95), fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("20 mV：269 mV\n（约 3.7 倍）", xy=(20, 269.1), xytext=(1.0, 535), fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 30)
    ax2.set_ylim(0, 700)
    ax2.set_xlabel("$V_x=V_y$ (mV)")
    ax2.set_ylabel("$V_o$ (mV)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8)
    ax2.set_title("(b) 两路同步翻倍：输出约翻四倍", fontsize=9.5)
    return save(fig, "2.15", "gilbert-example", output_dir)


def _degeneration_linearization(output_dir: Path | None) -> Path:
    """线性化：基本单元 ±52 mV，加发射极负反馈（Re=10kΩ，I_EE=1mA）后 ±10 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)
    v = np.linspace(-80, 80, 400)
    ax1.plot(v, np.tanh(v / 52.0), color=PRIMARY, lw=1.9, label="基本单元 $\\tanh(V/2V_T)$")
    ax1.plot(v, v / 52.0, "--", color=ORANGE, lw=1.3, label="理想直线 $V/2V_T$")
    ax1.axvspan(-52, 52, color=GREEN, alpha=0.10, lw=0)
    ax1.axhline(1, color=GREY, ls=":", lw=0.8)
    ax1.axhline(-1, color=GREY, ls=":", lw=0.8)
    ax1.annotate("52 mV 处低约 24%", xy=(52, 0.762), xytext=(4, -0.5), fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0, -0.98, "线性区仅 $|V|<52$ mV", ha="center", fontsize=8.5, color=GREEN)
    ax1.set_xlim(-80, 80)
    ax1.set_ylim(-1.1, 1.1)
    ax1.set_xlabel("差分输入 $V$ (mV)")
    ax1.set_ylabel("归一化差模电流")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper left", fontsize=8)
    ax1.set_title("(a) 基本单元：±52 mV 之外明显弯曲", fontsize=9.5)

    vd = np.linspace(-12, 12, 800)
    basic = np.tanh(vd * 1000 / 52.0)
    d = np.linspace(-0.999, 0.999, 800)
    vd_deg = 0.052 * np.arctanh(d) + 10.0 * d
    ax2.plot(vd, basic, color=SKY, lw=1.6, ls=":", label="基本单元（早就饱和）")
    ax2.plot(vd_deg, d, color=PRIMARY, lw=2.0, label="加 $R_E=10$ kΩ（$I_{EE}=1$ mA）")
    ax2.plot(vd, vd / 10.052, "--", color=ORANGE, lw=1.2, label="理想直线")
    ax2.axvline(-10, color=GREY, ls=":", lw=1.0)
    ax2.axvline(10, color=GREY, ls=":", lw=1.0)
    d10 = float(np.interp(10.0, vd_deg, d))
    ax2.plot([10], [d10], "o", color=PRIMARY, ms=5)
    ax2.annotate("±10 V 内误差 <1%", xy=(10, d10), xytext=(3.2, 0.82), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(-12, 12)
    ax2.set_ylim(-1.08, 1.08)
    ax2.set_xlabel("差分输入 $V$ (V)")
    ax2.set_ylabel("归一化差模电流")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8)
    ax2.set_title("(b) 发射极负反馈：线性范围扩到 ±10 V", fontsize=9.5)
    return save(fig, "2.15", "degeneration-linearization", output_dir)


def _four_quadrant_contours(output_dir: Path | None) -> Path:
    """K=0.1 V^-1 的四象限输出面与满量程点。"""
    fig, (ax,) = panel_grid(1, width=6.0, height=4.6)
    gx, gy = np.meshgrid(np.linspace(-10, 10, 400), np.linspace(-10, 10, 400))
    vo = 0.1 * gx * gy
    ax.contourf(gx, gy, vo, levels=np.linspace(-10, 10, 41), cmap="RdBu", alpha=0.25)
    levels = [-10, -5, -2, -1, 1, 2, 5, 10]
    cs = ax.contour(gx, gy, vo, levels=levels, linewidths=1.1,
                    colors=[SECONDARY if lv < 0 else PRIMARY for lv in levels])
    ax.clabel(cs, fmt="%g", fontsize=7.5)
    for x, y, lab, c in ((10, 10, "$+10$ V", PRIMARY), (-10, -10, "$+10$ V", PRIMARY),
                         (10, -10, "$-10$ V", SECONDARY), (-10, 10, "$-10$ V", SECONDARY)):
        ax.plot([x], [y], "o", color=c, ms=7)
        ax.text(x * 0.85, y * 0.85, lab, ha="center", va="center", fontsize=9, color=c,
                bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.2))
    ax.axhline(0, color=GREY, lw=0.9)
    ax.axvline(0, color=GREY, lw=0.9)
    ax.set_xlim(-11.5, 11.5)
    ax.set_ylim(-11.5, 11.5)
    ax.set_aspect("equal")
    ax.set_xlabel("$V_x$ (V)")
    ax.set_ylabel("$V_y$ (V)")
    ax.set_title("K=0.1 V$^{-1}$ 的四象限输出面：$V_o=0.1\\,V_xV_y$，同号为正、异号为负", fontsize=9.5)
    return save(fig, "2.15", "four-quadrant-contours", output_dir)


def _linearized_block(output_dir: Path | None) -> Path:
    """线性化四象限乘法器：V-I 转换 + Gilbert 核心 + 负载。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.4)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    _kbox(ax, 0.9, 3.25, 2.3, 1.0, "V-I 转换器\n（发射极负反馈）", PRIMARY, fontsize=9)
    _kbox(ax, 0.9, 0.75, 2.3, 1.0, "V-I 转换器\n（发射极负反馈）", PRIMARY, fontsize=9)
    _kbox(ax, 4.0, 1.7, 2.3, 1.9, "Gilbert 核心\n双差分对\n$\\Delta I\\propto V_xV_y$", ACCENT, fontsize=9)
    _kbox(ax, 7.3, 2.15, 1.9, 1.0, "负载 $R_C$\n电流转电压", SECONDARY, fontsize=9)
    ax.text(0.55, 3.75, "$V_x$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.text(0.55, 1.25, "$V_y$", ha="center", va="center", fontsize=10, color=PRIMARY)
    _karrow(ax, (0.75, 3.75), (0.9, 3.75), color=PRIMARY)
    _karrow(ax, (0.75, 1.25), (0.9, 1.25), color=PRIMARY)
    _karrow(ax, (3.2, 3.75), (4.0, 2.9), color=PRIMARY)
    _karrow(ax, (3.2, 1.25), (4.0, 2.1), color=PRIMARY)
    ax.text(3.55, 3.45, "$\\Delta I_x$", fontsize=8.5, color=PRIMARY)
    ax.text(3.55, 1.45, "$\\Delta I_y$", fontsize=8.5, color=PRIMARY)
    _karrow(ax, (6.3, 2.65), (7.3, 2.65), color=ACCENT)
    ax.text(6.8, 2.85, "$\\Delta I_{out}$", ha="center", fontsize=8.5, color=ACCENT)
    _karrow(ax, (9.2, 2.65), (9.75, 2.65), color=SECONDARY)
    ax.text(9.8, 2.65, "$V_o$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax.text(5.0, 0.25, "先线性地把电压变成电流（范围可扩到 $\\pm10$ V），再送 Gilbert 核心相乘：$V_o=K V_x V_y$",
            ha="center", fontsize=9, color="#333333")
    ax.set_title("线性化四象限乘法器：V-I 转换 + Gilbert 核心 + 负载", fontsize=10)
    return save(fig, "2.15", "linearized-block", output_dir)


def _metrics_nonideal(output_dir: Path | None) -> Path:
    """性能指标示意：馈通误差与非线性度（数值为典型量级示意）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)
    vy = np.linspace(-10, 10, 300)
    resid = 0.015 + 0.0035 * vy
    ax1.plot(vy, np.zeros_like(vy), "--", color=ORANGE, lw=1.3, label="理想：$V_x=0\\to V_o=0$")
    ax1.plot(vy, resid, color=SECONDARY, lw=1.8, label="实际残余输出")
    ax1.fill_between(vy, 0, resid, color=SECONDARY, alpha=0.12, lw=0)
    ax1.annotate("馈通误差：约 20~50 mV\n（满量程 10 V 的 0.2%~0.5%）", xy=(6, 0.036), xytext=(-9.6, 0.06),
                 fontsize=8.1, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-10, 10)
    ax1.set_ylim(-0.08, 0.08)
    ax1.set_xlabel("$V_y$ (V)，$V_x=0$")
    ax1.set_ylabel("$V_o$ (V)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8)
    ax1.set_title("(a) 馈通误差：一个输入为零，输出仍有残余", fontsize=9.5)

    vx = np.linspace(-10, 10, 400)
    ideal = 1.0 * vx
    actual = ideal * (1 - 0.02 * (vx / 10.0) ** 2)
    ax2.plot(vx, ideal, "--", color=ORANGE, lw=1.3, label="理想直线 $V_o=K V_xV_y$")
    ax2.plot(vx, actual, color=PRIMARY, lw=1.8, label="实际传输曲线")
    ax2.annotate("最大偏差 0.2 V\n（满量程 10 V 的 2%）", xy=(10, 9.8), xytext=(1.5, 8.5), fontsize=8.1,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(-10, 10)
    ax2.set_ylim(-11, 11)
    ax2.set_xlabel("$V_x$ (V)，$V_y=10$ V")
    ax2.set_ylabel("$V_o$ (V)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8)
    ax2.set_title("(b) 非线性度：实际曲线偏离理想直线的最大偏差", fontsize=9.5)
    return save(fig, "2.15", "metrics-nonideal", output_dir)


def _dsbsc_modulation(output_dir: Path | None) -> Path:
    """DSB-SC：载波×调制信号 → 包络过零翻转 → 两个边带 → 再乘载波低通恢复。"""
    fig, axes = panel_grid(4, ncols=2, width=4.8, height=3.0)
    t = np.linspace(0, 1, 2000)
    vc = np.cos(2 * np.pi * 10 * t)
    vm = np.cos(2 * np.pi * 1 * t)
    prod = vc * vm

    ax = axes[0]
    ax.plot(t, vc, color=GREY, lw=1.1, label="载波 10 kHz")
    ax.plot(t, vm, color=SECONDARY, lw=1.8, label="调制信号 1 kHz")
    ax.set_xlim(0, 1)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=7.8, ncol=2)
    ax.set_title("(a) 两路输入：高频载波 + 低频调制信号", fontsize=9.3)

    ax = axes[1]
    ax.plot(t, prod, color=PRIMARY, lw=1.2)
    ax.plot(t, vm, color=SECONDARY, lw=1.0, ls="--")
    ax.plot(t, -vm, color=SECONDARY, lw=1.0, ls="--")
    ax.axhline(0, color=GREY, lw=0.7)
    ax.annotate("包络过零\n相位翻转", xy=(0.25, 0.0), xytext=(0.29, -1.18), fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 1)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.set_title("(b) 乘积波形：包络为 $\\pm v_m$，过零时翻转", fontsize=9.3)

    ax = axes[2]
    ax.vlines([9, 11], 0, [0.5, 0.5], color=PRIMARY, lw=2.0)
    ax.plot([9, 11], [0.5, 0.5], "o", color=PRIMARY, ms=5)
    ax.axvline(10, color=GREY, ls="--", lw=1.0)
    ax.text(10, 0.14, "载波 10 kHz\n被抑制（0）", ha="center", fontsize=8.0, color=GREY)
    ax.text(8.7, 0.54, "$\\omega_c-\\omega_m$", ha="right", fontsize=8.2)
    ax.text(11.3, 0.54, "$\\omega_c+\\omega_m$", ha="left", fontsize=8.2)
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 0.74)
    ax.set_xlabel("频率 (kHz)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.set_title("(c) 频谱：只剩 $\\omega_c\\pm\\omega_m$ 两个边带", fontsize=9.3)

    ax = axes[3]
    demod = prod * vc
    lpf = 0.5 * vm
    ax.plot(t, demod, color=GREY, lw=0.9, label="乘回载波（含 $2\\omega_c$）")
    ax.plot(t, lpf, color=SECONDARY, lw=1.8, label="低通后 $\\propto v_m$")
    ax.set_xlim(0, 1)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower right", fontsize=7.8)
    ax.set_title("(d) 同步解调：再乘载波，低通恢复原信号", fontsize=9.3)
    return save(fig, "2.15", "dsbsc-modulation", output_dir)


def _phase_detector(output_dir: Path | None) -> Path:
    """相位检测：同频相差 φ 相乘 → 直流 ∝ cosφ + 2ω 分量 → LPF。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)
    t = np.linspace(0, 2, 2000)
    phi = np.deg2rad(60)
    vx = np.cos(2 * np.pi * 1 * t)
    vy = np.cos(2 * np.pi * 1 * t + phi)
    vo = vx * vy
    ax1.plot(t, vx, color=GREY, lw=1.1, label="$v_x$")
    ax1.plot(t, vy, color=SKY, lw=1.3, ls="--", label="$v_y$（超前 $60^\\circ$）")
    ax1.plot(t, vo, color=PRIMARY, lw=1.6, label="$v_o=v_x v_y$")
    ax1.axhline(0.25, color=ORANGE, ls=":", lw=1.2)
    ax1.text(1.95, 0.32, "直流 $\\frac{1}{2}\\cos\\varphi=0.25$", ha="right", fontsize=8.2, color=ORANGE,
             bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.0))
    ax1.set_xlim(0, 2)
    ax1.set_ylim(-1.8, 1.35)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("归一化幅度")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=7.8, ncol=3)
    ax1.set_title("(a) 同频相差 $\\varphi=60^\\circ$ 相乘", fontsize=9.5)

    deg = np.linspace(0, 360, 400)
    ax2.plot(deg, np.cos(np.deg2rad(deg)), color=PRIMARY, lw=1.9)
    for d0, lab, off in ((60, "$60^\\circ\\to0.5$", (8, 8)), (90, "$90^\\circ\\to0$", (8, 8)),
                         (180, "$180^\\circ\\to-1$", (8, -12))):
        ax2.plot([d0], [np.cos(np.deg2rad(d0))], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(d0, np.cos(np.deg2rad(d0))), xytext=off, textcoords="offset points",
                     fontsize=8.3, color=SECONDARY)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(-1.2, 1.2)
    ax2.set_xticks([0, 90, 180, 270, 360])
    ax2.set_xlabel("相位差 $\\varphi$ (度)")
    ax2.set_ylabel("低通后归一化直流输出")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 鉴相曲线：低通输出 $\\propto\\cos\\varphi$", fontsize=9.5)
    return save(fig, "2.15", "phase-detector", output_dir)


def _applications_map(output_dir: Path | None) -> Path:
    """应用总览：一块乘法核心 + 不同外围 = 五类功能。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    _kbox(ax, 3.8, 2.15, 2.4, 1.0, "模拟乘法器\n$V_o=K V_xV_y$", PRIMARY, fontsize=9.5, face="#EAF2F8")
    items = [
        (0.3, 3.7, "自动增益控制（AGC）\n乘法器当可变增益放大器", PRIMARY),
        (6.9, 3.7, "混频 / 倍频\n$\\cos\\omega_c t\\cdot\\cos\\omega_m t$ 得和差频", ACCENT),
        (0.3, 1.55, "功率测量\n$P=V\\cdot I$", SECONDARY),
        (6.9, 1.55, "均方根（RMS）\n$v^2\\to$ 平均 $\\to$ 开方", SECONDARY),
        (3.4, 0.2, "压控滤波器\n用输出电压控制截止频率", ACCENT),
    ]
    for x, y, txt, c in items:
        _kbox(ax, x, y, 3.0, 1.0, txt, c, fontsize=8.5)
    _karrow(ax, (3.8, 2.85), (3.3, 4.0), color=PRIMARY)
    _karrow(ax, (6.2, 2.85), (6.9, 4.0), color=ACCENT)
    _karrow(ax, (3.8, 2.45), (3.3, 2.05), color=SECONDARY)
    _karrow(ax, (6.2, 2.45), (6.9, 2.05), color=SECONDARY)
    _karrow(ax, (5.0, 2.15), (5.0, 1.2), color=ACCENT)
    ax.set_title("同一块乘法核心，换外围就是五类功能", fontsize=10)
    return save(fig, "2.15", "applications-map", output_dir)


def _ad633_connection(output_dir: Path | None) -> Path:
    """AD633 功能框图：W=(X1-X2)(Y1-Y2)/10 V + Z。"""
    fig, (ax,) = panel_grid(1, width=8.0, height=4.4)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(-0.4, 5.6)
    ax.axis("off")
    ax.add_patch(
        FancyBboxPatch((2.0, 1.2), 6.4, 3.6, boxstyle="round,pad=0.05,rounding_size=0.15",
                       linewidth=1.6, edgecolor=PRIMARY, facecolor="#F4F8FB")
    )
    ax.text(5.2, 4.55, "AD633（四象限模拟乘法器）", ha="center", fontsize=9.5, color=PRIMARY)
    _kbox(ax, 2.45, 3.15, 1.55, 0.7, "$X_1-X_2$", PRIMARY, fontsize=9, face="#FFFFFF")
    _kbox(ax, 2.45, 1.7, 1.55, 0.7, "$Y_1-Y_2$", PRIMARY, fontsize=9, face="#FFFFFF")
    _kbox(ax, 4.45, 2.4, 0.9, 0.9, "$\\times$", ACCENT, fontsize=12, face="#FFFFFF")
    _kbox(ax, 5.65, 2.4, 1.35, 0.9, "$\\div10$ V", ACCENT, fontsize=9, face="#FFFFFF")
    _kbox(ax, 7.25, 2.4, 0.85, 0.9, "$+$", SECONDARY, fontsize=12, face="#FFFFFF")
    for y, name in ((3.55, "$X_1$"), (3.3, "$X_2$"), (2.05, "$Y_1$"), (1.8, "$Y_2$")):
        ax.plot([0.8, 2.45], [y, y], color="#333333", lw=1.1)
        ax.text(0.7, y, name, ha="right", va="center", fontsize=9.5)
    _karrow(ax, (4.0, 3.4), (4.45, 3.1), color="#333333")
    _karrow(ax, (4.0, 2.1), (4.45, 2.65), color="#333333")
    _karrow(ax, (5.35, 2.85), (5.65, 2.85), color="#333333")
    _karrow(ax, (7.0, 2.85), (7.25, 2.85), color="#333333")
    ax.plot([8.1, 9.3], [2.85, 2.85], color="#333333", lw=1.1)
    ax.text(9.4, 2.85, "$W$", ha="left", va="center", fontsize=10, color=SECONDARY)
    _karrow(ax, (7.675, 0.55), (7.675, 2.4), color="#333333")
    ax.text(7.675, 0.35, "$Z$", ha="center", va="top", fontsize=9.5)
    ax.text(5.0, 0.78, "$W=\\frac{(X_1-X_2)(Y_1-Y_2)}{10\\,\\mathrm{V}}+Z$", ha="center", fontsize=9.5)
    ax.text(5.0, -0.15, "例：$X_1=Y_1=10$ V，$X_2=Y_2=Z=0$ $\\to$ $W=10$ V（$K=0.1$ V$^{-1}$）",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("AD633：两路差分电压相乘、除以 10 V，再加 Z", fontsize=10)
    return save(fig, "2.15", "ad633-connection", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _figure(output_dir),
        _multiplier_definition(output_dir),
        _quadrant_classes(output_dir),
        _translinear_loop(output_dir),
        _diffpair_two_quadrant(output_dir),
        _gilbert_current_tree(output_dir),
        _tanh_transfer(output_dir),
        _gilbert_example(output_dir),
        _degeneration_linearization(output_dir),
        _four_quadrant_contours(output_dir),
        _linearized_block(output_dir),
        _metrics_nonideal(output_dir),
        _dsbsc_modulation(output_dir),
        _phase_detector(output_dir),
        _applications_map(output_dir),
        _ad633_connection(output_dir),
    ]
