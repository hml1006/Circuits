"""1.23 电路定理：叠加、戴维南与诺顿等效。"""

from pathlib import Path

from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.23"]


def _panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")


def _box(ax, x, y, w, h, text, color=PRIMARY):
    ax.add_patch(
        Rectangle((x, y), w, h, fill=False, edgecolor=color, lw=1.6, ls="--")
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=10, color=color)


def _vsource(ax, x, y, label, color=SECONDARY):
    ax.add_patch(Circle((x, y), 0.42, fill=False, edgecolor=color, lw=1.8))
    ax.text(x, y + 0.16, "+", ha="center", va="center", fontsize=10, color=color)
    ax.text(x, y - 0.16, "-", ha="center", va="center", fontsize=10, color=color)
    ax.text(x - 0.55, y, label, ha="right", va="center", fontsize=10, color=color)


def _isource(ax, x, y, label, color=ACCENT):
    ax.add_patch(Circle((x, y), 0.42, fill=False, edgecolor=color, lw=1.8))
    ax.annotate("", xy=(x, y + 0.28), xytext=(x, y - 0.28),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8))
    ax.text(x - 0.55, y, label, ha="right", va="center", fontsize=10, color=color)


def _res(ax, x, y, label, color=PRIMARY, vertical=True, dy=0.48):
    if vertical:
        ax.add_patch(Rectangle((x - 0.22, y - 0.55), 0.44, 1.1,
                               facecolor="white", edgecolor=color, lw=1.8))
        ax.text(x + 0.38, y, label, ha="left", va="center", fontsize=10, color=color)
    else:
        ax.add_patch(Rectangle((x - 0.55, y - 0.22), 1.1, 0.44,
                               facecolor="white", edgecolor=color, lw=1.8))
        ax.text(x, y + dy, label, ha="center", va="bottom", fontsize=10, color=color)


def _arrow(ax, xy, xytext, color=OKABE_ITO["grey"], style="-|>", lw=1.3, ls="-"):
    ax.add_patch(FancyArrowPatch(xytext, xy, arrowstyle=style, color=color,
                                 lw=lw, linestyle=ls, mutation_scale=12))


def _panel_superposition(ax):
    _panel(ax)
    ax.set_title("（a）叠加：各源单独作用再相加", fontsize=11, pad=8)

    _box(ax, 4.0, 3.1, 2.4, 1.9, "线性\n网络")
    _vsource(ax, 1.1, 4.65, "$u_{s1}$")
    ax.plot([1.52, 4.0], [4.65, 4.65], color="black", lw=1.3)
    _arrow(ax, (7.3, 4.65), (6.4, 4.65), color=PRIMARY)
    ax.text(7.45, 4.65, "$u_1$", color=PRIMARY, fontsize=10, va="center")

    _isource(ax, 1.1, 3.55, "$i_{s2}$")
    ax.plot([1.52, 4.0], [3.55, 3.55], color="black", lw=1.3)
    _arrow(ax, (7.3, 3.55), (6.4, 3.55), color=ACCENT)
    ax.text(7.45, 3.55, "$u_2$", color=ACCENT, fontsize=10, va="center")

    ax.text(5.2, 1.6, "$u=u_1+u_2$", ha="center", fontsize=11, color=SECONDARY)
    ax.text(5.2, 0.9, "其余独立源置零；受控源保留", ha="center",
            fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_thevenin(ax):
    _panel(ax)
    ax.set_title("（b）戴维南：电压源串联电阻", fontsize=11, pad=8)

    _box(ax, 0.4, 3.0, 3.4, 2.4, "含源\n一端口")
    ax.plot([3.8, 4.6], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([3.8, 4.6], [3.5, 3.5], color="black", lw=1.3)
    _arrow(ax, (5.5, 4.2), (4.7, 4.2), lw=1.5)

    ax.plot([5.6, 6.1], [4.2, 4.2], color="black", lw=1.3)
    _vsource(ax, 6.5, 4.2, "")
    ax.text(6.5, 4.85, "$u_{oc}$", ha="center", fontsize=10, color=SECONDARY)
    ax.plot([6.92, 7.3], [4.2, 4.2], color="black", lw=1.3)
    _res(ax, 7.7, 4.2, "$R_{eq}$", vertical=False, dy=-0.75)
    ax.plot([8.25, 8.9], [4.2, 4.2], color="black", lw=1.3)

    ax.plot([8.9, 8.9], [3.4, 5.0], color="black", lw=1.3)
    ax.plot([8.9, 9.3], [5.0, 5.0], color="black", lw=1.3)
    ax.plot([8.9, 9.3], [3.4, 3.4], color="black", lw=1.3)
    ax.text(9.4, 5.0, "a", fontsize=11, va="center")
    ax.text(9.4, 3.4, "b", fontsize=11, va="center")


def _panel_norton(ax):
    _panel(ax)
    ax.set_title("（c）诺顿：电流源并联电阻", fontsize=11, pad=8)

    _box(ax, 0.4, 3.0, 3.4, 2.4, "含源\n一端口")
    ax.plot([3.8, 4.6], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([3.8, 4.6], [3.5, 3.5], color="black", lw=1.3)
    _arrow(ax, (5.5, 4.2), (4.7, 4.2), lw=1.5)

    ax.plot([5.6, 6.0], [4.2, 4.2], color="black", lw=1.3)
    ax.plot([6.0, 6.0], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 7.5], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([8.9, 8.9], [3.5, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 8.9], [4.9, 4.9], color="black", lw=1.3)
    ax.plot([7.5, 8.9], [3.5, 3.5], color="black", lw=1.3)

    _isource(ax, 6.0, 4.2, "")
    ax.text(5.55, 4.68, "$i_{sc}$", ha="right", va="center", fontsize=10, color=ACCENT)
    _res(ax, 7.5, 4.2, "$R_{eq}$", vertical=True)
    ax.text(8.9, 5.05, "a", fontsize=11, ha="center")
    ax.text(8.9, 3.15, "b", fontsize=11, ha="center")


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.4))
    _panel_superposition(axes[0])
    _panel_thevenin(axes[1])
    _panel_norton(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.23", "thevenin-norton-overlay", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.23）：算例电路、三种求法、替代、互易、补偿、对偶
# ---------------------------------------------------------------------------

from primitives import ACCENT, GREY, ORANGE, PRIMARY, SECONDARY, circuit, panel_grid, save


def _thevenin_vccs_example(output_dir: Path | None) -> Path:
    """算一遍：R1=R2=4 Ω 与 VCCS（i_g=u_R1）并联，1 A 注入端口。

    数值取自正文：开路 u_oc=2/3 V，短路 i_sc=1 A，外加电源法 R_eq=2/3 Ω。
    """
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=4.3, height=3.5, width_ratios=[1.6, 1.35, 1.0])

    def base(d, shorted: bool):
        d += elm.Line().at((0.0, 0.0)).to((5.8, 0.0))
        d += elm.Line().at((0.0, 2.6)).to((5.8, 2.6))
        d += elm.Resistor().at((0.6, 2.6)).down().length(2.6)
        d += elm.Resistor().at((1.9, 2.6)).down().length(2.6)
        d += elm.SourceControlledI().at((3.2, 2.6)).down().length(2.6).color(ORANGE)
        d += elm.SourceI().at((4.5, 0.0)).up().length(2.6)
        if shorted:
            d += elm.Line().at((5.8, 0.0)).to((5.8, 2.6))
        d += elm.Dot().at((5.8, 2.6))
        d += elm.Dot().at((5.8, 0.0))

    def annotate_net(ax, shorted: bool):
        ax.text(0.6, 2.95, "$R_1$", ha="center", va="bottom", fontsize=9, color=PRIMARY)
        ax.text(0.6, -0.3, "$4\\,\\Omega$", ha="center", va="top", fontsize=8.5, color=PRIMARY)
        ax.text(1.9, 2.95, "$R_2$", ha="center", va="bottom", fontsize=9, color=PRIMARY)
        ax.text(1.9, -0.3, "$4\\,\\Omega$", ha="center", va="top", fontsize=8.5, color=PRIMARY)
        ax.text(3.2, 2.95, "$i_g=u_{R_1}$", ha="center", va="bottom", fontsize=8.5, color=ORANGE)
        ax.text(3.2, -0.3, "VCCS", ha="center", va="top", fontsize=8, color=ORANGE)
        ax.text(4.5, 2.95, "1 A", ha="center", va="bottom", fontsize=9, color=ACCENT)
        ax.text(6.12, 2.6, "a", ha="left", va="center", fontsize=10)
        ax.text(6.12, 0.0, "b", ha="left", va="center", fontsize=10)
        if not shorted:
            ax.text(5.45, 2.3, "$+$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(5.45, 0.3, "$-$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(5.3, 1.3, "$u$", ha="right", va="center", fontsize=10, color=ACCENT)
        else:
            ax.annotate("", xy=(6.0, 0.45), xytext=(6.0, 2.15),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
            ax.text(6.16, 1.3, "$i_{sc}$", ha="left", va="center", fontsize=9, color=SECONDARY)
        ax.set_xlim(-0.35, 7.0)
        ax.set_ylim(-1.35, 3.5)
        ax.set_aspect("equal", adjustable="box")

    circuit(axes[0], lambda d: base(d, False), fontsize=9)
    annotate_net(axes[0], False)
    axes[0].set_title("（a）端口开路：求 $u_{oc}$", fontsize=10)
    axes[0].text(3.1, -1.05,
                 "$1=\\frac{u}{4}+\\frac{u}{4}+u\\;\\Rightarrow\\;u_{oc}=\\frac{2}{3}$ V",
                 ha="center", va="center", fontsize=8.8, color=ORANGE)

    circuit(axes[1], lambda d: base(d, True), fontsize=9)
    annotate_net(axes[1], True)
    axes[1].set_title("（b）端口短路：求 $i_{sc}$", fontsize=10)
    axes[1].text(3.1, -1.05, "$u=0\\;\\Rightarrow\\;i_g=0$，$i_{sc}=1$ A",
                 ha="center", va="center", fontsize=8.8, color=SECONDARY)

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.plot([2.6, 2.6], [2.4, 3.45], color="black", lw=1.4)
    ax.plot([2.6, 2.6], [4.35, 4.4], color="black", lw=1.4)
    ax.add_patch(Circle((2.6, 3.9), 0.45, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax.text(2.6, 4.08, "$+$", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(2.6, 3.7, "$-$", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(1.98, 3.9, "$\\frac{2}{3}$ V", ha="right", va="center", fontsize=10.5, color=SECONDARY)
    ax.plot([2.6, 3.4], [4.4, 4.4], color="black", lw=1.4)
    ax.add_patch(Rectangle((3.4, 4.12), 1.5, 0.56, facecolor="white", edgecolor=PRIMARY, lw=1.8))
    ax.text(4.15, 4.88, "$\\frac{2}{3}\\,\\Omega$", ha="center", va="bottom", fontsize=10.5, color=PRIMARY)
    ax.plot([4.9, 6.2], [4.4, 4.4], color="black", lw=1.4)
    ax.plot([2.6, 6.2], [2.4, 2.4], color="black", lw=1.4)
    ax.add_patch(Circle((6.2, 4.4), 0.09, facecolor="black"))
    ax.add_patch(Circle((6.2, 2.4), 0.09, facecolor="black"))
    ax.text(6.42, 4.4, "a", ha="left", va="center", fontsize=10)
    ax.text(6.42, 2.4, "b", ha="left", va="center", fontsize=10)
    ax.text(4.5, 1.25,
            "$u_{oc}=\\frac{2}{3}$ V\n$i_{sc}=1$ A\n$R_{eq}=\\frac{2}{3}\\,\\Omega$",
            ha="center", va="center", fontsize=9, color="#333333")
    ax.set_title("（c）戴维南等效：电压源串电阻", fontsize=10)

    fig.suptitle("算一遍：独立源保留求开路电压与短路电流，求 $R_{eq}$ 时受控源保留", fontsize=10)
    return save(fig, "1.23", "thevenin-vccs-example", output_dir)


def _req_three_methods(output_dir: Path | None) -> Path:
    """求戴维南等效电阻的三种方法：除源串并联、开路/短路电流、外加电源法（依正文公式，无算例数值）。"""
    fig, axes = panel_grid(3, width=4.2, height=3.7)

    def setup(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8.5)
        ax.axis("off")
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=10, pad=6)

    def res_h(ax, x0, x1, y, label):
        ax.plot([x0, (x0 + x1) / 2 - 0.45], [y, y], color="black", lw=1.3)
        ax.plot([(x0 + x1) / 2 + 0.45, x1], [y, y], color="black", lw=1.3)
        ax.add_patch(Rectangle(((x0 + x1) / 2 - 0.45, y - 0.22), 0.9, 0.44,
                               facecolor="white", edgecolor=PRIMARY, lw=1.6))
        ax.text((x0 + x1) / 2, y + 0.35, label, ha="center", va="bottom", fontsize=9, color=PRIMARY)

    def res_v(ax, x, y0, y1, label, side="left"):
        ax.plot([x, x], [y1, (y0 + y1) / 2 + 0.45], color="black", lw=1.3)
        ax.plot([x, x], [(y0 + y1) / 2 - 0.45, y0], color="black", lw=1.3)
        ax.add_patch(Rectangle((x - 0.22, (y0 + y1) / 2 - 0.45), 0.44, 0.9,
                               facecolor="white", edgecolor=PRIMARY, lw=1.6))
        dx = -0.35 if side == "left" else 0.35
        ax.text(x + dx, (y0 + y1) / 2, label, ha="right" if side == "left" else "left",
                va="center", fontsize=9, color=PRIMARY)

    # (a) 除源后串并联化简
    ax = axes[0]
    setup(ax, "（a）除源后串并联化简")
    ax.text(5.0, 7.75, "电压源短路、电流源开路", ha="center", va="center",
            fontsize=8.8, color=GREY)
    ax.plot([6.4, 8.2], [5.6, 5.6], color="black", lw=1.3)
    res_h(ax, 4.4, 6.4, 5.6, "$R_1$")
    ax.plot([3.4, 4.4], [5.6, 5.6], color="black", lw=1.3)
    ax.plot([1.6, 3.4], [5.6, 5.6], color="black", lw=1.3)
    res_v(ax, 3.4, 2.0, 5.6, "$R_2$", side="right")
    res_v(ax, 1.6, 2.0, 5.6, "$R_3$", side="left")
    ax.plot([1.6, 8.2], [2.0, 2.0], color="black", lw=1.3)
    for x, y in ((8.2, 5.6), (8.2, 2.0)):
        ax.add_patch(Circle((x, y), 0.09, facecolor="black"))
    ax.text(8.45, 5.6, "a", ha="left", va="center", fontsize=10)
    ax.text(8.45, 2.0, "b", ha="left", va="center", fontsize=10)
    ax.text(5.0, 0.95, "$R_{eq}=R_1+(R_2\\parallel R_3)$", ha="center", va="center",
            fontsize=10.5)
    ax.text(5.0, 0.3, "仅适用于不含受控源的网络", ha="center", va="center",
            fontsize=8.5, color=SECONDARY)

    # (b) 开路电压 / 短路电流法
    ax = axes[1]
    setup(ax, "（b）开路电压 / 短路电流法")
    for y0, shorted in ((4.6, False), (1.35, True)):
        ax.add_patch(Rectangle((0.5, y0), 3.1, 2.4, fill=False, edgecolor=PRIMARY, lw=1.4, ls="--"))
        ax.text(2.05, y0 + 1.2, "含源\n网络", ha="center", va="center", fontsize=9, color=PRIMARY)
        ax.plot([3.6, 6.0], [y0 + 1.9, y0 + 1.9], color="black", lw=1.3)
        ax.plot([3.6, 6.0], [y0 + 0.5, y0 + 0.5], color="black", lw=1.3)
        ax.add_patch(Circle((6.0, y0 + 1.9), 0.08, facecolor="black"))
        ax.add_patch(Circle((6.0, y0 + 0.5), 0.08, facecolor="black"))
        ax.text(6.2, y0 + 1.9, "a", ha="left", va="center", fontsize=10)
        ax.text(6.2, y0 + 0.5, "b", ha="left", va="center", fontsize=10)
        if not shorted:
            ax.text(5.72, y0 + 1.65, "$+$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(5.72, y0 + 0.75, "$-$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(6.95, y0 + 1.2, "$u_{oc}$", ha="center", va="center", fontsize=10, color=ACCENT)
        else:
            ax.plot([6.0, 6.0], [y0 + 0.5, y0 + 1.9], color="black", lw=1.4)
            ax.annotate("", xy=(6.55, y0 + 0.65), xytext=(6.55, y0 + 1.75),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.7))
            ax.text(6.75, y0 + 1.2, "$i_{sc}$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax.text(5.0, 0.5, "$R_{eq}=\\frac{u_{oc}}{i_{sc}}$", ha="center", va="center", fontsize=12)

    # (c) 外加电源法
    ax = axes[2]
    setup(ax, "（c）外加电源法")
    ax.add_patch(Rectangle((1.0, 2.6), 3.8, 3.2, fill=False, edgecolor=PRIMARY, lw=1.4, ls="--"))
    ax.text(2.9, 4.2, "独立源置零\n受控源保留", ha="center", va="center", fontsize=8.8, color=PRIMARY)
    ax.plot([4.8, 7.0], [5.2, 5.2], color="black", lw=1.3)
    ax.plot([4.8, 7.0], [3.2, 3.2], color="black", lw=1.3)
    ax.add_patch(Circle((7.0, 5.2), 0.08, facecolor="black"))
    ax.add_patch(Circle((7.0, 3.2), 0.08, facecolor="black"))
    ax.text(7.2, 5.2, "a", ha="left", va="center", fontsize=10)
    ax.text(7.2, 3.2, "b", ha="left", va="center", fontsize=10)
    ax.plot([7.0, 7.0], [5.2, 4.7], color="black", lw=1.3)
    ax.plot([7.0, 7.0], [3.7, 3.2], color="black", lw=1.3)
    ax.add_patch(Circle((7.0, 4.2), 0.5, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax.text(7.0, 4.42, "$+$", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(7.0, 3.96, "$-$", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(7.72, 4.2, "$u_t$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax.annotate("", xy=(5.25, 5.55), xytext=(6.6, 5.55),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.7))
    ax.text(5.9, 5.72, "$i_t$", ha="center", va="bottom", fontsize=10, color=ACCENT)
    ax.text(5.0, 1.65, "$R_{eq}=\\frac{u_t}{i_t}$", ha="center", va="center", fontsize=12)
    ax.text(5.0, 0.75, "在端口外加 $u_t$，量流入端口的 $i_t$", ha="center", va="center",
            fontsize=8.5, color="#555555")

    fig.suptitle("求等效电阻：先看含不含受控源，再选方法", fontsize=10.5)
    return save(fig, "1.23", "req-three-methods", output_dir)


def _reciprocity_three_forms(output_dir: Path | None) -> Path:
    """互易定理三种形式：线性无源网络中激励与响应互换端口后数值不变（符号示意，无算例数值）。"""
    fig, axes = panel_grid(3, width=4.4, height=4.0)

    def setup(ax, title):
        ax.set_xlim(-0.2, 10.2)
        ax.set_ylim(0, 8.2)
        ax.axis("off")
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9.5, pad=5)

    def attach(ax, x, yb, yt, kind, label, side, color):
        ym = (yb + yt) / 2
        if kind == "vs":
            ax.plot([x, x], [yb, ym - 0.42], color="black", lw=1.3)
            ax.plot([x, x], [ym + 0.42, yt], color="black", lw=1.3)
            ax.add_patch(Circle((x, ym), 0.42, fill=False, edgecolor=color, lw=1.7))
            ax.text(x, ym + 0.19, "$+$", ha="center", va="center", fontsize=9, color=color)
            ax.text(x, ym - 0.2, "$-$", ha="center", va="center", fontsize=9, color=color)
            ax.text(x, yb - 0.3, label, ha="center", va="top", fontsize=9, color=color)
        elif kind == "is":
            ax.plot([x, x], [yb, ym - 0.42], color="black", lw=1.3)
            ax.plot([x, x], [ym + 0.42, yt], color="black", lw=1.3)
            ax.add_patch(Circle((x, ym), 0.42, fill=False, edgecolor=color, lw=1.7))
            ax.annotate("", xy=(x, ym + 0.28), xytext=(x, ym - 0.28),
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5))
            ax.text(x, yb - 0.3, label, ha="center", va="top", fontsize=9, color=color)
        elif kind == "vm":
            ax.plot([x, x], [yb, ym - 0.42], color="black", lw=1.3)
            ax.plot([x, x], [ym + 0.42, yt], color="black", lw=1.3)
            ax.add_patch(Circle((x, ym), 0.42, fill=False, edgecolor=color, lw=1.7))
            ax.text(x, ym, "V", ha="center", va="center", fontsize=9, color=color)
            ax.text(x, yb - 0.3, label, ha="center", va="top", fontsize=9, color=color)
        elif kind == "short":
            ax.plot([x, x], [yb, yt], color="black", lw=1.4)
            dx = -0.28 if side == "L" else 0.28
            ax.annotate("", xy=(x + dx, yb + 0.12), xytext=(x + dx, yt - 0.12),
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))
            ax.text(x, yb - 0.3, label, ha="center", va="top", fontsize=9, color=color)
        else:  # open
            ax.text(x, yt + 0.2, "$+$", ha="center", va="center", fontsize=10, color=color)
            ax.text(x, yb - 0.2, "$-$", ha="center", va="center", fontsize=10, color=color)
            dx = -0.55 if side == "L" else 0.55
            ax.text(x + dx, ym, label, ha="right" if side == "L" else "left", va="center",
                    fontsize=9.5, color=color)

    def two_port(ax, y0, left, right):
        ax.add_patch(Rectangle((3.0, y0 + 0.2), 4.0, 2.2, facecolor="#F7F9FB",
                               edgecolor=PRIMARY, lw=1.4))
        ax.text(5.0, y0 + 1.3, "线性无源\n网络 $N$", ha="center", va="center",
                fontsize=9, color=PRIMARY)
        yt, yb = y0 + 2.0, y0 + 0.6
        ax.plot([1.6, 3.0], [yt, yt], color="black", lw=1.3)
        ax.plot([1.6, 3.0], [yb, yb], color="black", lw=1.3)
        ax.plot([7.0, 8.4], [yt, yt], color="black", lw=1.3)
        ax.plot([7.0, 8.4], [yb, yb], color="black", lw=1.3)
        for x in (1.6, 8.4):
            ax.add_patch(Circle((x, yt), 0.07, facecolor="black"))
            ax.add_patch(Circle((x, yb), 0.07, facecolor="black"))
        ax.text(2.65, yt + 0.1, "1", ha="center", va="bottom", fontsize=9)
        ax.text(2.65, yb - 0.1, "1'", ha="center", va="top", fontsize=9)
        ax.text(7.35, yt + 0.1, "2", ha="center", va="bottom", fontsize=9)
        ax.text(7.35, yb - 0.1, "2'", ha="center", va="top", fontsize=9)
        attach(ax, 1.6, yb, yt, left[0], left[1], "L", left[2])
        attach(ax, 8.4, yb, yt, right[0], right[1], "R", right[2])

    specs = [
        ("（a）形式一：电压源 — 短路电流", "$i_1 = i_2$",
         ("vs", "$u_s$", SECONDARY), ("short", "$i_2$", PRIMARY),
         ("short", "$i_1$", PRIMARY), ("vs", "$u_s$", SECONDARY)),
        ("（b）形式二：电流源 — 开路电压", "$u_1 = u_2$",
         ("is", "$i_s$", ACCENT), ("open", "$u_2$", ORANGE),
         ("open", "$u_1$", ORANGE), ("is", "$i_s$", ACCENT)),
        ("（c）形式三：电压源与电流源互换", "$u_1 = u_s$",
         ("vs", "$u_s$", SECONDARY), ("short", "$i_2$", PRIMARY),
         ("vm", "$u_1$", ORANGE), ("is", "$i_s = i_2$", ACCENT)),
    ]
    for ax, (title, result, left_top, right_top, left_bot, right_bot) in zip(axes, specs):
        setup(ax, title)
        two_port(ax, 5.0, left_top, right_top)
        two_port(ax, 0.3, left_bot, right_bot)
        ax.annotate("", xy=(0.85, 3.0), xytext=(0.85, 4.9),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.4))
        ax.text(1.05, 4.35, "互换", ha="left", va="center", fontsize=8.5, color=GREY)
        ax.text(5.4, 4.0, result, ha="center", va="center", fontsize=11, color=SECONDARY)

    fig.suptitle("互易定理：在线性无源网络里，激励与响应互换端口，读数不变", fontsize=10.5)
    return save(fig, "1.23", "reciprocity-three-forms", output_dir)


def _substitution_three(output_dir: Path | None) -> Path:
    """替代定理三格：原支路、换理想电压源、换理想电流源（符号示意，无算例数值）。"""
    fig, axes = panel_grid(3, width=4.2, height=3.8)

    def setup(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8.5)
        ax.axis("off")
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=10, pad=6)

    for ax, kind, title in zip(
        axes,
        ("branch", "vsource", "isource"),
        ("（a）原支路：电压 $u_k$、电流 $i_k$", "（b）换为理想电压源", "（c）换为理想电流源"),
    ):
        setup(ax, title)
        ax.add_patch(Rectangle((0.4, 2.2), 4.0, 4.2, fill=False, edgecolor=PRIMARY, lw=1.4, ls="--"))
        ax.text(2.4, 4.3, "其余\n网络", ha="center", va="center", fontsize=10, color=PRIMARY)
        ax.plot([4.4, 6.6], [5.6, 5.6], color="black", lw=1.4)
        ax.plot([4.4, 6.6], [2.8, 2.8], color="black", lw=1.4)
        ax.add_patch(Circle((6.6, 5.6), 0.09, facecolor="black"))
        ax.add_patch(Circle((6.6, 2.8), 0.09, facecolor="black"))
        ax.text(6.42, 5.85, "a", ha="center", va="bottom", fontsize=10)
        ax.text(6.42, 2.55, "b", ha="center", va="top", fontsize=10)
        ax.plot([6.6, 6.6], [5.6, 4.85], color="black", lw=1.4)
        ax.plot([6.6, 6.6], [3.55, 2.8], color="black", lw=1.4)
        if kind == "branch":
            ax.add_patch(Rectangle((6.25, 3.55), 0.7, 1.3, facecolor="white", edgecolor=PRIMARY, lw=1.8))
            ax.text(6.6, 4.2, "$R_k$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
            ax.annotate("", xy=(6.2, 3.75), xytext=(6.2, 4.75),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
            ax.text(6.02, 4.25, "$i_k$", ha="right", va="center", fontsize=10, color=SECONDARY)
            ax.text(6.95, 5.3, "$+$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(6.95, 3.1, "$-$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(7.3, 4.2, "$u_k$", ha="left", va="center", fontsize=10, color=ACCENT)
            note = "支路 k 的电压 $u_k$、电流 $i_k$ 已知"
        elif kind == "vsource":
            ax.add_patch(Circle((6.6, 4.2), 0.55, fill=False, edgecolor=SECONDARY, lw=1.8))
            ax.text(6.6, 4.45, "$+$", ha="center", va="center", fontsize=11, color=SECONDARY)
            ax.text(6.6, 3.95, "$-$", ha="center", va="center", fontsize=11, color=SECONDARY)
            ax.text(7.35, 4.2, "$u_k$", ha="left", va="center", fontsize=10, color=SECONDARY)
            note = "电压源大小、极性与 $u_k$ 一致"
        else:
            ax.add_patch(Circle((6.6, 4.2), 0.55, fill=False, edgecolor=ACCENT, lw=1.8))
            ax.annotate("", xy=(6.6, 4.5), xytext=(6.6, 3.9),
                        arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8))
            ax.text(7.35, 4.2, "$i_k$", ha="left", va="center", fontsize=10, color=ACCENT)
            note = "电流源大小、方向与 $i_k$ 一致"
        ax.text(5.0, 1.35, note, ha="center", va="center", fontsize=9, color="#333333")
        ax.text(5.0, 0.55, "其余部分电压、电流不变", ha="center", va="center",
                fontsize=9, color=ORANGE)

    fig.suptitle("替代定理：已知支路电压电流后，整条支路可换成同样读数的电压源或电流源",
                 fontsize=10.5)
    return save(fig, "1.23", "substitution-three", output_dir)


def _compensation_theorem(output_dir: Path | None) -> Path:
    """补偿定理：支路电阻变化 ΔR_k 的响应，等效于独立源置零后在支路串入电压源 i_k·ΔR_k。"""
    fig, axes = panel_grid(2, width=4.7, height=3.9, width_ratios=[1.15, 1.0])

    # (a) 原网络与变化支路
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0.4, 2.2), 4.0, 4.2, fill=False, edgecolor=PRIMARY, lw=1.4, ls="--"))
    ax.text(2.4, 4.75, "其余线性网络\n（含独立源）", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax.text(2.4, 3.4, "看进去 $R_{eq}$", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax.plot([4.4, 6.6], [5.6, 5.6], color="black", lw=1.4)
    ax.plot([4.4, 6.6], [2.8, 2.8], color="black", lw=1.4)
    ax.add_patch(Circle((6.6, 5.6), 0.09, facecolor="black"))
    ax.add_patch(Circle((6.6, 2.8), 0.09, facecolor="black"))
    ax.text(6.42, 5.85, "a", ha="center", va="bottom", fontsize=10)
    ax.text(6.42, 2.55, "b", ha="center", va="top", fontsize=10)
    ax.plot([6.6, 6.6], [5.6, 4.85], color="black", lw=1.4)
    ax.plot([6.6, 6.6], [3.55, 2.8], color="black", lw=1.4)
    ax.add_patch(Rectangle((6.25, 3.55), 0.7, 1.3, facecolor="white", edgecolor=PRIMARY, lw=1.8))
    ax.text(6.6, 4.2, "$R_k$", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(6.15, 3.75), xytext=(6.15, 4.75),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
    ax.text(5.95, 4.25, "$i_k$", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax.text(7.35, 4.65, "$R_k \\to R_k+\\Delta R_k$", ha="left", va="center", fontsize=8.8, color=ORANGE)
    ax.text(7.35, 3.95, "电阻变化 $\\Delta R_k$", ha="left", va="center", fontsize=8.8, color=ORANGE)
    ax.text(5.0, 1.2, "原支路电流为 $i_k$，电阻变化 $\\Delta R_k$", ha="center", va="center",
            fontsize=9, color="#333333")
    ax.set_title("（a）原网络与变化支路", fontsize=10, pad=6)

    # (b) 等效电路
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.plot([1.4, 1.4], [1.4, 2.75], color="black", lw=1.4)
    ax.plot([1.4, 1.4], [4.05, 5.4], color="black", lw=1.4)
    ax.add_patch(Rectangle((1.05, 2.75), 0.7, 1.3, facecolor="white", edgecolor=PRIMARY, lw=1.8))
    ax.text(0.85, 3.4, "$R_{eq}$", ha="right", va="center", fontsize=10, color=PRIMARY)
    ax.text(1.4, 5.7, "独立源置零", ha="center", va="bottom", fontsize=8.5, color=GREY)
    ax.plot([1.4, 6.9], [5.4, 5.4], color="black", lw=1.4)
    ax.plot([1.4, 6.9], [1.4, 1.4], color="black", lw=1.4)
    ax.plot([6.9, 6.9], [5.4, 4.75], color="black", lw=1.4)
    ax.plot([6.9, 6.9], [3.65, 3.0], color="black", lw=1.4)
    ax.plot([6.9, 6.9], [1.7, 1.4], color="black", lw=1.4)
    ax.add_patch(Circle((6.9, 4.2), 0.55, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax.text(6.9, 4.45, "$+$", ha="center", va="center", fontsize=11, color=SECONDARY)
    ax.text(6.9, 3.95, "$-$", ha="center", va="center", fontsize=11, color=SECONDARY)
    ax.text(7.6, 4.2, "$i_k\\,\\Delta R_k$", ha="left", va="center", fontsize=9.5, color=SECONDARY)
    ax.add_patch(Rectangle((6.55, 1.7), 0.7, 1.3, facecolor="white", edgecolor=PRIMARY, lw=1.8))
    ax.text(7.6, 2.35, "$R_k+\\Delta R_k$", ha="left", va="center", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(6.3, 3.55), xytext=(6.3, 1.95),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(6.12, 2.75, "$\\Delta i_k$", ha="right", va="center", fontsize=9.5, color=ACCENT)
    ax.text(4.6, 0.55,
            "$\\Delta i_k=-\\frac{i_k\\,\\Delta R_k}{R_k+\\Delta R_k+R_{eq}}$",
            ha="center", va="center", fontsize=11.5)
    ax.set_title("（b）等效电路：求电流变化量", fontsize=10, pad=6)

    fig.suptitle("补偿定理：电阻微变引起的电流变化，等于串入 $i_k\\,\\Delta R_k$ 电压源产生的响应",
                 fontsize=10)
    return save(fig, "1.23", "compensation-theorem", output_dir)


def _duality_table(output_dir: Path | None) -> Path:
    """对偶量对照表：电压—电流、电阻—电导、电感—电容、串联—并联、KVL—KCL、网孔—节点。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.4)
    ax.set_xlim(0, 11.7)
    ax.set_ylim(0, 8.6)
    ax.axis("off")
    ax.set_aspect("equal")

    pairs = [
        ("电压 $u$", "电流 $i$", "电阻 $R$", "电导 $G$"),
        ("电感 $L$", "电容 $C$", "电压源", "电流源"),
        ("串联", "并联", "开路", "短路"),
        ("KVL", "KCL", "网孔", "节点"),
    ]
    xs = [0.3, 3.2, 6.5, 9.4]
    for x0, name in ((xs[0], "原量"), (xs[1], "对偶量"), (xs[2], "原量"), (xs[3], "对偶量")):
        ax.text(x0 + 1.0, 7.75, name, ha="center", va="center", fontsize=10, color="#333333")

    for r, row in enumerate(pairs):
        yc = 6.7 - r * 1.25
        for c, text in enumerate(row):
            is_dual = c in (1, 3)
            edge = SECONDARY if is_dual else PRIMARY
            face = "#FDF0E1" if is_dual else "#EAF2F8"
            ax.add_patch(Rectangle((xs[c], yc - 0.42), 2.0, 0.84, facecolor=face,
                                   edgecolor=edge, lw=1.3))
            ax.text(xs[c] + 1.0, yc, text, ha="center", va="center", fontsize=10,
                    color="#222222")
        for xa in (2.65, 8.85):
            ax.text(xa, yc, "$\\leftrightarrow$", ha="center", va="center", fontsize=12, color=GREY)

    ax.text(5.85, 1.55,
            "把关系式里的每个量换成对偶量，式子仍然成立：",
            ha="center", va="center", fontsize=9.5, color="#333333")
    ax.text(5.85, 0.85,
            "$u=Ri \\;\\leftrightarrow\\; i=Gu$；$\\sum u=0 \\;\\leftrightarrow\\; \\sum i=0$；串联分压 $\\leftrightarrow$ 并联分流",
            ha="center", va="center", fontsize=9.5, color=SECONDARY)
    ax.set_title("对偶原理：两组电路关系形式相同，把量两两互换后关系式仍成立", fontsize=10.5)
    return save(fig, "1.23", "duality-table", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _build(output_dir),
        _thevenin_vccs_example(output_dir),
        _req_three_methods(output_dir),
        _reciprocity_three_forms(output_dir),
        _substitution_three(output_dir),
        _compensation_theorem(output_dir),
        _duality_table(output_dir),
    ]
