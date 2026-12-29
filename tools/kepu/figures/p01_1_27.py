"""1.27 耦合电感：互感、同名端与 T 型等效。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.27"]


def _coil(ax, x, y0, y1, color=PRIMARY, turns=6):
    ys = np.linspace(y0, y1, 240)
    xs = x + 0.24 * np.sin((ys - y0) / (y1 - y0) * turns * np.pi)
    ax.plot(xs, ys, color=color, lw=2.0)


def _dot(ax, x, y, color=SECONDARY):
    ax.add_patch(Circle((x, y), 0.11, facecolor=color, edgecolor=color))


def _arrow(ax, start, end, color=ACCENT, lw=1.6):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=12))


def _panel_mutual(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）互感与同名端", fontsize=11, pad=8)

    _coil(ax, 3.0, 2.0, 5.8)
    _coil(ax, 6.6, 2.0, 5.8, color=SECONDARY)
    ax.plot([3.0, 3.0], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([3.0, 3.0], [5.8, 6.6], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [5.8, 6.6], color="black", lw=1.3)
    _dot(ax, 3.0, 6.15)
    _dot(ax, 6.6, 6.15)

    _arrow(ax, (3.0, 7.3), (3.0, 6.55), PRIMARY)
    ax.text(2.55, 7.35, "$i_1$", color=PRIMARY, fontsize=10)
    _arrow(ax, (6.6, 7.3), (6.6, 6.55), SECONDARY)
    ax.text(6.95, 7.35, "$i_2$", color=SECONDARY, fontsize=10)

    ax.annotate("", xy=(5.9, 4.1), xytext=(4.0, 4.1),
                arrowprops=dict(arrowstyle="<|-|>", color=OKABE_ITO["orange"], lw=1.5))
    ax.text(4.95, 4.35, "$M$", color=OKABE_ITO["orange"], fontsize=11, ha="center")
    ax.text(5.0, 0.6, "两电流都从同名端流入：互感项取正",
            ha="center", fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_polarity(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）同名端定互感电压极性", fontsize=11, pad=8)

    _coil(ax, 3.0, 2.0, 5.6)
    _coil(ax, 6.6, 2.0, 5.6, color=SECONDARY)
    _dot(ax, 3.0, 5.9)
    _dot(ax, 6.6, 5.9)
    ax.plot([3.0, 3.0], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([3.0, 3.0], [5.6, 6.4], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [1.2, 2.0], color="black", lw=1.3)
    ax.plot([6.6, 6.6], [5.6, 6.4], color="black", lw=1.3)

    ax.text(2.6, 6.7, "+", fontsize=12, color=PRIMARY)
    ax.text(2.6, 0.9, "-", fontsize=12, color=PRIMARY)
    ax.text(7.0, 6.7, "+", fontsize=12, color=SECONDARY)
    ax.text(7.0, 0.9, "-", fontsize=12, color=SECONDARY)

    ax.text(5.0, 5.0, "$u_2$ 的“+”在\n同名端一侧", ha="center", va="center",
            fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.0, 3.7, "$u_1=L_1\\frac{di_1}{dt}\\pm M\\frac{di_2}{dt}$",
            ha="center", fontsize=9.5)


def _inductor_h(ax, x0, x1, y, label):
    ax.plot([x0, (x0 + x1) / 2 - 0.45], [y, y], color="black", lw=1.3)
    ax.plot([(x0 + x1) / 2 + 0.45, x1], [y, y], color="black", lw=1.3)
    ys = np.linspace(-0.35, 0.35, 80)
    xs = (x0 + x1) / 2 + 0.3 * np.sin(ys / 0.35 * 3 * np.pi)
    ax.plot(xs, y + ys, color=PRIMARY, lw=1.8)
    ax.text((x0 + x1) / 2, y + 0.6, label, ha="center", fontsize=10, color=PRIMARY)


def _inductor_v(ax, x, y0, y1, label):
    ax.plot([x, x], [y0, (y0 + y1) / 2 - 0.45], color="black", lw=1.3)
    ax.plot([x, x], [(y0 + y1) / 2 + 0.45, y1], color="black", lw=1.3)
    ys = np.linspace(-0.35, 0.35, 80)
    xs = x + 0.3 * np.sin(ys / 0.35 * 3 * np.pi)
    ax.plot(xs, (y0 + y1) / 2 + ys, color=PRIMARY, lw=1.8)
    ax.text(x + 0.55, (y0 + y1) / 2, label, fontsize=10, color=PRIMARY, va="center")


def _panel_tequiv(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）T 型去耦等效", fontsize=11, pad=8)

    ax.plot([1.0, 2.0], [5.6, 5.6], color="black", lw=1.3)
    _inductor_h(ax, 2.0, 4.2, 5.6, "$L_a$")
    ax.plot([4.2, 5.0], [5.6, 5.6], color="black", lw=1.3)
    _inductor_h(ax, 5.0, 7.2, 5.6, "$L_b$")
    ax.plot([7.2, 8.2], [5.6, 5.6], color="black", lw=1.3)
    _inductor_v(ax, 5.0, 3.0, 5.6, "$L_c$")
    ax.plot([5.0, 8.2], [3.0, 3.0], color="black", lw=1.3)
    ax.plot([1.0, 1.0], [3.0, 5.6], color="black", lw=1.3)
    ax.plot([8.2, 8.2], [3.0, 5.6], color="black", lw=1.3)

    ax.plot([1.0], [5.6], "o", color=SECONDARY, ms=6)
    ax.text(0.75, 5.95, "1", fontsize=11)
    ax.plot([8.2], [5.6], "o", color=SECONDARY, ms=6)
    ax.text(8.35, 5.95, "2", fontsize=11)
    ax.plot([1.0], [3.0], "o", color=SECONDARY, ms=6)
    ax.text(0.75, 2.55, "1′", fontsize=11)
    ax.plot([8.2], [3.0], "o", color=SECONDARY, ms=6)
    ax.text(8.35, 2.55, "2′", fontsize=11)

    ax.text(2.95, 4.95, "$L_a=L_1\\mp M$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(6.0, 4.95, "$L_b=L_2\\mp M$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(5.55, 2.15, "$L_c=\\pm M$", fontsize=9, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.3))
    _panel_mutual(axes[0])
    _panel_polarity(axes[1])
    _panel_tequiv(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.27", "mutual-dots-tequivalent", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.27）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save  # noqa: E402


def _coil_h(ax, x0, x1, y, color=PRIMARY, turns=4, amp=0.32):
    """水平绕组：沿 x 方向的 turns 个向上半波，用于画串联线圈。"""
    xs = np.linspace(x0, x1, 400)
    ys = y + amp * np.sin((xs - x0) / (x1 - x0) * turns * np.pi)
    ax.plot(xs, ys, color=color, lw=2.0)


def _series_aid_oppose(output_dir: Path | None) -> Path:
    """算一遍：L1=4 H、L2=2 H、M=1 H，顺接 Leq=8 H、反接 Leq=4 H；i=5cos2t A 对应 u=-80/-40 sin2t V。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6)
    panels = (
        (ax1, True, "（a）顺接：电流从两个同名端流入",
         "$L_{eq}=L_1+L_2+2M=4+2+2\\times1=8$ H",
         "$u(t)=-80\\sin 2t$ V",
         "$i(t)=5\\cos 2t$ A；互感助磁，等效电感变大"),
        (ax2, False, "（b）反接：电流从线圈 2 的异名端流入",
         "$L_{eq}=L_1+L_2-2M=4+2-2\\times1=4$ H",
         "$u(t)=-40\\sin 2t$ V",
         "$i(t)=5\\cos 2t$ A；互感削弱，等效电感变小"),
    )
    for ax, aiding, title, leq, u, note in panels:
        y = 4.9
        ax.set_xlim(0.3, 9.7)
        ax.set_ylim(1.2, 6.9)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10.5, pad=6)
        ax.plot([0.8, 1.9], [y, y], color="black", lw=1.3)
        _coil_h(ax, 1.9, 4.1, y, color=PRIMARY)
        ax.plot([4.1, 5.2], [y, y], color="black", lw=1.3)
        _coil_h(ax, 5.2, 7.4, y, color=SECONDARY)
        ax.plot([7.4, 8.9], [y, y], color="black", lw=1.3)
        ax.plot([0.8], [y], "o", color="black", ms=4)
        ax.plot([8.9], [y], "o", color="black", ms=4)
        ax.text(0.62, y + 0.16, "+", fontsize=11)
        ax.text(8.92, y + 0.16, "-", fontsize=11)
        ax.add_patch(Circle((1.72, y), 0.12, facecolor=ORANGE, edgecolor=ORANGE, zorder=5))
        dot2_x = 5.38 if aiding else 7.22
        ax.add_patch(Circle((dot2_x, y), 0.12, facecolor=ORANGE, edgecolor=ORANGE, zorder=5))
        ax.annotate("", xy=(1.35, y + 0.55), xytext=(0.85, y + 0.55),
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
        ax.text(0.72, y + 0.68, "$i$", fontsize=10, color=ACCENT)
        ax.text(3.0, y + 0.85, "$L_1=4$ H", ha="center", fontsize=9.5, color=PRIMARY)
        ax.text(6.3, y + 0.85, "$L_2=2$ H", ha="center", fontsize=9.5, color=SECONDARY)
        ax.annotate("", xy=(5.15, y - 0.78), xytext=(4.15, y - 0.78),
                    arrowprops=dict(arrowstyle="<|-|>", color=ORANGE, lw=1.4))
        ax.text(4.65, y - 1.2, "$M=1$ H", ha="center", fontsize=9.5, color=ORANGE)
        ax.text(1.72, y - 0.5, "同名端", ha="center", fontsize=8.5, color=ORANGE)
        ax.text(dot2_x, y - 0.5, "同名端", ha="center", fontsize=8.5, color=ORANGE)
        ax.text(5.0, 2.7, leq, ha="center", fontsize=10.5)
        ax.text(5.0, 2.05, u, ha="center", fontsize=10.5, color=SECONDARY)
        ax.text(5.0, 1.45, note, ha="center", fontsize=8.5, color="#555555")
    return save(fig, "1.27", "series-aid-oppose", output_dir)


def _helix(ax, x0, x1, yc, r, turns, color, lead_l=0.9, lead_r=0.5):
    """绕在水平铁芯上的螺旋绕组：实线为前面导线、虚线为背面导线。返回左右引线端点。"""
    t = np.linspace(0, turns * 2 * np.pi, 1400)
    x = x0 + (x1 - x0) * t / t[-1]
    y = yc + r * np.cos(t)
    front = np.sin(t) >= 0
    ax.plot(x, np.where(~front, y, np.nan), color=color, lw=1.2, ls="--", alpha=0.55, zorder=1)
    ax.plot(x, np.where(front, y, np.nan), color=color, lw=2.0, zorder=4)
    ax.plot([x0 - lead_l, x0], [yc + r, yc + r], color=color, lw=2.0, zorder=4)
    ax.plot([x1, x1 + lead_r], [yc + r, yc + r], color=color, lw=2.0, zorder=4)
    return (x0 - lead_l, yc + r), (x1 + lead_r, yc + r)


def _dots_winding_flux(output_dir: Path | None) -> Path:
    """同名端只标绕向：两线圈绕向相同、电流都从同名端流入，磁通同向叠加，互感项取正。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    yc, r = 3.35, 1.0
    ax.add_patch(Rectangle((1.3, yc - 0.5), 9.4, 1.0, facecolor="#E2E2E2",
                           edgecolor="#666666", lw=1.0, zorder=2))
    left1, _ = _helix(ax, 2.3, 4.3, yc, r, 4, PRIMARY)
    left2, _ = _helix(ax, 7.1, 9.1, yc, r, 4, SECONDARY)
    for lead, color in ((left1, PRIMARY), (left2, SECONDARY)):
        ax.add_patch(Circle((lead[0] + 0.14, yc + r), 0.13, facecolor=ORANGE,
                            edgecolor=ORANGE, zorder=6))
        ax.annotate("", xy=(lead[0] - 0.05, yc + r), xytext=(lead[0] - 0.55, yc + r),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))
    ax.text(left1[0] - 0.3, yc + r + 0.22, "$i_1$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(left2[0] - 0.3, yc + r + 0.22, "$i_2$", ha="center", fontsize=10.5, color=SECONDARY)
    ax.annotate("同名端", xy=(left1[0] + 0.14, yc + r + 0.14), xytext=(left1[0] + 0.35, yc + r + 0.62),
                fontsize=9, color=ORANGE, ha="center",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("同名端", xy=(left2[0] + 0.14, yc + r + 0.14), xytext=(left2[0] + 0.35, yc + r + 0.62),
                fontsize=9, color=ORANGE, ha="center",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    for x_from, x_to in ((1.45, 2.05), (4.45, 4.95), (5.25, 5.75), (9.25, 9.95)):
        ax.annotate("", xy=(x_to, yc), xytext=(x_from, yc),
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax.text(4.7, yc + 0.3, "$\\Phi$", ha="center", fontsize=11, color=ACCENT)
    ax.text(5.0, 1.95, "两线圈绕向相同（实线是绕在前面的导线、虚线是绕过背面的导线），电流都从左端同名端流入",
            ha="center", fontsize=9, color="#333333")
    ax.text(5.0, 1.4, "$\\to$ 两磁通同向叠加，互感项取正：$u_1=L_1\\frac{di_1}{dt}+M\\frac{di_2}{dt}$",
            ha="center", fontsize=9.5, color="#222222")
    ax.text(5.0, 0.82, "若其中一个线圈反绕，或电流从另一端流入：磁通反向抵消，互感项取负",
            ha="center", fontsize=8.5, color="#555555")
    ax.set_xlim(0.5, 10.9)
    ax.set_ylim(0.55, 5.55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("同名端只标绕向：电流同时从同名端流入，两磁通同向叠加", fontsize=10.5)
    return save(fig, "1.27", "dots-winding-flux", output_dir)


def _reflected_impedance(output_dir: Path | None) -> Path:
    """空芯变压器：二次回路总阻抗 Z22=R2+jwL2+ZL 折算成一次侧的反映阻抗 Zref=(wM)^2/Z22。"""
    import schemdraw.elements as elm
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4)

    def coupled(d):
        d += elm.SourceV().at((0.3, 1.0)).up().length(1.6).label("$\\dot{U}_s$", loc="left")
        d += elm.Resistor().at((0.3, 2.6)).right().length(0.9).label("$R_1$", loc="top")
        d += elm.Inductor().at((1.2, 2.6)).right().length(0.9).label("$L_1$", loc="top")
        d += elm.Line().at((2.1, 2.6)).right().length(0.9)
        d += elm.Transformer(t1=4, t2=4).at((3.0, 1.0))
        d += elm.Line().at((0.3, 1.0)).right().length(2.7)
        d += elm.Resistor().at((4.0, 2.6)).right().length(0.9).label("$R_2$", loc="top")
        d += elm.Inductor().at((4.9, 2.6)).right().length(0.9).label("$L_2$", loc="top")
        d += elm.Line().at((5.8, 2.6)).right().length(0.7)
        d += elm.Line().at((6.5, 2.6)).down().length(0.55)
        d += elm.Line().at((6.5, 1.55)).down().length(0.55)
        d += elm.Line().at((6.5, 1.0)).left().length(2.5)

    circuit(ax1, coupled)
    ax1.add_patch(Rectangle((6.25, 1.55), 0.5, 0.5, facecolor="#EAF2F8",
                            edgecolor="#333333", lw=1.3, zorder=5))
    ax1.text(6.95, 1.8, "$Z_L$", fontsize=10.5)
    ax1.plot([2.82], [2.5], "o", color=ORANGE, ms=6, zorder=6)
    ax1.plot([4.18], [2.5], "o", color=ORANGE, ms=6, zorder=6)
    ax1.text(1.2, 3.25, "一次侧", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(5.2, 3.25, "二次侧", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(3.4, 0.32, "$Z_{22}=R_2+j\\omega L_2+Z_L$，橙点为同名端", ha="center", fontsize=9,
             color="#333333")
    ax1.set_title("原电路：一、二次回路经互感耦合（空芯，$k$ 小）", fontsize=10)

    def equiv(d):
        d += elm.SourceV().at((0.3, 1.0)).up().length(1.6).label("$\\dot{U}_s$", loc="left")
        d += elm.Resistor().at((0.3, 2.6)).right().length(1.0).label("$R_1$", loc="top")
        d += elm.Inductor().at((1.3, 2.6)).right().length(1.0).label("$L_1$", loc="top")
        d += elm.Line().at((2.3, 2.6)).right().length(0.6)
        d += elm.Line().at((2.9, 2.6)).down().length(0.55)
        d += elm.Line().at((2.9, 1.55)).down().length(0.55)
        d += elm.Line().at((2.9, 1.0)).left().length(2.6)

    circuit(ax2, equiv)
    ax2.add_patch(Rectangle((2.65, 1.55), 0.5, 0.5, facecolor="#FDF0D5",
                            edgecolor="#333333", lw=1.3, zorder=5))
    ax2.text(3.4, 1.8, "$Z_{ref}$", fontsize=10.5)
    ax2.text(1.75, 3.25, "一次侧等效：二次侧被“折”成一个串联阻抗", ha="center", fontsize=9,
             color="#333333")
    ax2.text(1.75, 0.32, "$Z_{ref}=\\dfrac{(\\omega M)^2}{Z_{22}}$，$Z_{22}$ 越大 $Z_{ref}$ 越小",
             ha="center", fontsize=9.5, color="#333333")
    ax2.set_title("去耦后：只算一次回路", fontsize=10)
    return save(fig, "1.27", "reflected-impedance", output_dir)


def _tequiv_two_cases(output_dir: Path | None) -> Path:
    """T 型等效两例：同名端相连 La=L1-M、Lb=L2-M、Lc=+M；异名端相连 La=L1+M、Lb=L2+M、Lc=-M。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.3)
    cases = (
        (ax1, True, "（a）同名端相连：公共端为同名端",
         "$L_a=L_1-M$", "$L_b=L_2-M$", "$L_c=+M$",
         ("两臂各减 $M$，公共臂为 $+M$：互感削弱",
          "取 $L_1=4$、$L_2=2$、$M=1$ H：$L_a=3$、$L_b=1$、$L_c=1$ H")),
        (ax2, False, "（b）异名端相连：公共端为异名端",
         "$L_a=L_1+M$", "$L_b=L_2+M$", "$L_c=-M$",
         ("两臂各加 $M$，公共臂为 $-M$：互感增强",
          "取 $L_1=4$、$L_2=2$、$M=1$ H：$L_a=5$、$L_b=3$、$L_c=-1$ H")),
    )
    for ax, same, title, la, lb, lc, note in cases:
        ax.set_xlim(0, 10)
        ax.set_ylim(0.35, 8.1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10.5, pad=6)
        # 上方小图：两线圈在公共端相接，圆点标出同名端
        _coil(ax, 3.3, 6.6, 7.6)
        _coil(ax, 5.9, 6.6, 7.6, color=SECONDARY)
        ax.plot([3.3, 3.3], [6.6, 6.35], color="black", lw=1.3)
        ax.plot([5.9, 5.9], [6.6, 6.35], color="black", lw=1.3)
        ax.plot([3.3, 5.9], [6.35, 6.35], color="black", lw=1.3)
        ax.plot([3.3, 3.3], [7.6, 7.85], color="black", lw=1.3)
        ax.plot([5.9, 5.9], [7.6, 7.85], color="black", lw=1.3)
        _dot(ax, 3.3, 6.5, color=ORANGE)
        _dot(ax, 5.9, 6.5 if same else 7.72, color=ORANGE)
        ax.text(4.6, 5.95, "同名端相接" if same else "异名端相接", ha="center", fontsize=8.5,
                color="#555555")
        # T 型网络
        ax.plot([1.0, 2.0], [4.6, 4.6], color="black", lw=1.3)
        _inductor_h(ax, 2.0, 4.8, 4.6, la)
        _inductor_h(ax, 4.8, 7.6, 4.6, lb)
        ax.plot([7.6, 8.6], [4.6, 4.6], color="black", lw=1.3)
        _inductor_v(ax, 4.8, 2.4, 4.6, lc)
        ax.plot([4.8, 4.8], [1.9, 2.4], color="black", lw=1.3)
        for xy in ((1.0, 4.6), (8.6, 4.6), (4.8, 1.9)):
            ax.plot([xy[0]], [xy[1]], "o", color=SECONDARY, ms=6)
        ax.text(0.72, 4.95, "1", fontsize=11)
        ax.text(8.38, 4.95, "2", fontsize=11)
        ax.text(4.8, 1.42, "$1',2'$（公共端）", ha="center", fontsize=9)
        ax.text(5.0, 0.95, note[0], ha="center", fontsize=8.5, color="#555555")
        ax.text(5.0, 0.6, note[1], ha="center", fontsize=8, color="#555555")
    return save(fig, "1.27", "tequiv-two-cases", output_dir)


def _full_coupled_equiv(output_dir: Path | None) -> Path:
    """全耦合变压器 = 理想变压器并联励磁电感 L1；理想变压器是 L1 趋于无穷大的极限。"""
    import schemdraw.elements as elm
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4)

    def full(d):
        d += elm.SourceV().at((0.3, 1.4)).up().length(2.0).label("$u_1$", loc="left")
        d += elm.Line().at((0.3, 3.4)).right().length(0.8)
        d += elm.Dot().at((1.1, 3.4))
        d += elm.Inductor().at((1.1, 3.4)).down().length(2.0)
        d += elm.Line().at((1.1, 3.4)).right().length(1.3)
        d += elm.Transformer(t1=5, t2=3).at((2.4, 1.4))
        d += elm.Line().at((0.3, 1.4)).right().length(2.1)
        d += elm.Dot().at((1.1, 1.4))
        d += elm.Line().at((3.4, 3.0)).right().length(0.8)
        d += elm.Line().at((4.2, 3.0)).down().length(0.35)
        d += elm.Line().at((4.2, 2.15)).down().length(0.35)
        d += elm.Line().at((4.2, 1.8)).left().length(0.8)

    circuit(ax1, full)
    ax1.add_patch(Rectangle((3.95, 2.15), 0.5, 0.5, facecolor="#EAF2F8",
                            edgecolor="#333333", lw=1.3, zorder=5))
    ax1.text(4.65, 2.4, "$Z_L$", fontsize=10)
    ax1.plot([2.32], [3.28], "o", color=ORANGE, ms=6, zorder=6)
    ax1.plot([3.48], [2.88], "o", color=ORANGE, ms=6, zorder=6)
    ax1.text(1.45, 2.4, "$L_1$", fontsize=10.5, va="center")
    ax1.text(2.4, 1.05, "$i_1=i_m+i_1'$，$i_m$ 流过 $L_1$", ha="center", fontsize=8.5,
             color="#333333")
    ax1.text(2.4, 0.55, "$k=1$：$M=\\sqrt{L_1L_2}$，$L_1/L_2=n^2$", ha="center", fontsize=9)
    ax1.set_title("（a）全耦合变压器：理想变压器并联 $L_1$", fontsize=10)

    def ideal(d):
        d += elm.SourceV().at((0.3, 1.4)).up().length(2.0).label("$u_1$", loc="left")
        d += elm.Line().at((0.3, 3.4)).right().length(2.1)
        d += elm.Transformer(t1=5, t2=3).at((2.4, 1.4))
        d += elm.Line().at((0.3, 1.4)).right().length(2.1)
        d += elm.Line().at((3.4, 3.0)).right().length(0.8)
        d += elm.Line().at((4.2, 3.0)).down().length(0.35)
        d += elm.Line().at((4.2, 2.15)).down().length(0.35)
        d += elm.Line().at((4.2, 1.8)).left().length(0.8)

    circuit(ax2, ideal)
    ax2.add_patch(Rectangle((3.95, 2.15), 0.5, 0.5, facecolor="#EAF2F8",
                            edgecolor="#333333", lw=1.3, zorder=5))
    ax2.text(4.65, 2.4, "$Z_L$", fontsize=10)
    ax2.plot([2.32], [3.28], "o", color=ORANGE, ms=6, zorder=6)
    ax2.plot([3.48], [2.88], "o", color=ORANGE, ms=6, zorder=6)
    ax2.text(2.4, 1.05, "$L_1\\to\\infty$：去掉并联支路，$i_m=0$", ha="center", fontsize=8.5,
             color="#333333")
    ax2.text(2.4, 0.55, "$u_1/u_2=n$，$i_1/i_2=-1/n$，$Z_{in}=n^2Z_L$", ha="center", fontsize=9)
    ax2.set_title("（b）理想变压器：$L_1\\to\\infty$ 的极限", fontsize=10)
    return save(fig, "1.27", "full-coupled-equiv", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _build(output_dir),
        _series_aid_oppose(output_dir),
        _dots_winding_flux(output_dir),
        _reflected_impedance(output_dir),
        _tequiv_two_cases(output_dir),
        _full_coupled_equiv(output_dir),
    ]
