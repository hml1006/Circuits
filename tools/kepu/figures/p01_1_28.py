"""1.28 三相电路：Y/Δ 接法、相量图与三相功率。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Circle, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.28"]


def _arrow(ax, start, end, color, label=None, label_xy=None, lw=1.9):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=13))
    if label:
        ax.text(*label_xy, label, color=color, fontsize=9)


def _panel_connection(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）Y 接与 Δ 接", fontsize=11, pad=8)

    # Y 接
    cx, cy, r = 2.3, 4.1, 2.0
    ax.add_patch(Circle((cx, cy), 0.12, facecolor="black"))
    ax.text(cx - 0.05, cy - 0.35, "$N$", fontsize=10, ha="center")
    for ang, name in ((90, "A"), (210, "B"), (330, "C")):
        x = cx + r * np.cos(np.deg2rad(ang))
        y = cy + r * np.sin(np.deg2rad(ang))
        ax.plot([cx, x], [cy, y], color=PRIMARY, lw=1.8)
        ax.add_patch(Circle((x, y), 0.06, facecolor=PRIMARY))
        ax.text(x + 0.15, y + 0.15, name, fontsize=10, color=PRIMARY)
    ax.text(cx, 0.55, "Y：线电压 $\\sqrt{3}$ 相电压", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])

    # Δ 接
    pts = np.array([[7.4, 6.0], [5.8, 3.2], [9.0, 3.2]])
    for i in range(3):
        ax.plot([pts[i, 0], pts[(i + 1) % 3, 0]], [pts[i, 1], pts[(i + 1) % 3, 1]],
                color=SECONDARY, lw=1.8)
    for (x, y), name in zip(pts, ("A", "B", "C")):
        ax.add_patch(Circle((x, y), 0.07, facecolor=SECONDARY))
        ax.text(x + 0.15, y + 0.12, name, fontsize=10, color=SECONDARY)
    ax.text(7.4, 0.55, "Δ：线电压 $=$ 相电压", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])


def _panel_phasor(ax):
    ax.set_xlim(-1.6, 2.7)
    ax.set_ylim(-2.0, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）三相相量与线电压", fontsize=11, pad=8)

    ax.add_patch(Arc((0, 0), 3.4, 3.4, color=OKABE_ITO["grey"], lw=1.0))
    u = np.array([[1.0, 0.0],
                  [-0.5, -0.866],
                  [-0.5, 0.866]])
    names = ["$\\dot U_A$", "$\\dot U_B$", "$\\dot U_C$"]
    colors = [PRIMARY, ACCENT, SECONDARY]
    for vec, name, color in zip(u, names, colors):
        _arrow(ax, (0, 0), tuple(vec), color)
        ax.text(vec[0] * 1.12, vec[1] * 1.12 + 0.05, name, color=color,
                fontsize=9, ha="center")

    _arrow(ax, tuple(u[1]), tuple(u[0]), OKABE_ITO["orange"],
           "$\\dot U_{AB}=\\sqrt{3}U\\angle30^\\circ$", (0.25, -1.45))
    ax.plot([0, 0], [-1.2, 1.2], color=OKABE_ITO["grey"], lw=0.7, ls=":")
    ax.plot([-1.2, 1.2], [0, 0], color=OKABE_ITO["grey"], lw=0.7, ls=":")
    ax.text(0, -1.85, "互差 $120^\\circ$，线电压超前 $30^\\circ$",
            ha="center", fontsize=8.5, color=OKABE_ITO["grey"])


def _panel_power(ax):
    ax.set_xlim(-0.5, 6.2)
    ax.set_ylim(-0.5, 4.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）三相功率三角形", fontsize=11, pad=8)

    ax.plot([0, 3.6], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([3.6, 3.6], [0, 2.7], color=ACCENT, lw=2.4)
    ax.plot([0, 3.6], [0, 2.7], color=PRIMARY, lw=2.4)
    ax.text(1.8, -0.55, "$P=23.2$ kW", ha="center", fontsize=9, color=SECONDARY)
    ax.text(3.8, 1.35, "$Q=17.4$ kvar", fontsize=9, color=ACCENT)
    ax.text(0.2, 2.0, "$S=29.0$ kVA", fontsize=9, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=0, theta2=36.87,
                     color=OKABE_ITO["grey"], lw=1.0))
    ax.text(1.0, 0.42, "$36.9^\\circ$", fontsize=8.5, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.4))
    _panel_connection(axes[0])
    _panel_phasor(axes[1])
    _panel_power(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.28", "y-delta-phasor-power", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.28）：公式配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Rectangle
from matplotlib.transforms import Affine2D
from primitives import ACCENT as _ACCENT
from primitives import GREY, ORANGE, SKY, circuit, panel_grid, save
from common import save_dot

U_P = 220.0
I_P = 44.0
THETA = np.deg2rad(36.87)


def _single_phase_equivalent(output_dir: Path | None) -> Path:
    """算一遍：对称 Y-Y 电路 → A 相单相等效（数值取自正文算例）。"""
    from schemdraw import elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.1, 1.0])

    # （a）三相 Y-Y 示意图
    ax1.set_xlim(0, 4.9)
    ax1.set_ylim(0, 5.0)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("（a）三相 Y-Y 电路（对称）", fontsize=10.5, pad=8)
    rows = ((4.15, "A", PRIMARY), (2.75, "B", _ACCENT), (1.35, "C", SECONDARY))
    for y, name, col in rows:
        ax1.add_patch(Circle((1.15, y), 0.27, fill=False, ec=col, lw=1.4))
        ax1.text(1.15, y, "~", ha="center", va="center", fontsize=11, color=col)
        ax1.plot([0.55, 0.88], [y, y], color=col, lw=1.4)
        ax1.plot([1.42, 2.65], [y, y], color=col, lw=1.4)
        ax1.add_patch(Rectangle((2.65, y - 0.22), 0.78, 0.44, fill=False, ec=col, lw=1.4))
        ax1.text(3.04, y + 0.38, "Z", ha="center", fontsize=9, color=col)
        ax1.plot([3.43, 4.4], [y, y], color=col, lw=1.4)
        ax1.add_patch(Circle((2.2, y), 0.045, color=col))
        ax1.text(2.2, y + 0.24, name, fontsize=8.5, color=col, ha="center")
        ax1.text(1.75, y - 0.42, "$\\dot U_%s$" % name, fontsize=9, color=col, ha="center")
        _arrow(ax1, (3.55, y), (4.15, y), col, lw=1.2)
        ax1.text(3.85, y - 0.32, "$I_%s$" % name, fontsize=8, color=col, ha="center")
    ax1.plot([0.55, 0.55], [0.7, 4.15], color="#555555", lw=1.4)
    ax1.plot([4.4, 4.4], [0.7, 4.15], color="#555555", lw=1.4)
    ax1.add_patch(Circle((0.55, 0.7), 0.06, color="black"))
    ax1.text(0.55, 0.22, "$N$", ha="center", fontsize=9)
    ax1.add_patch(Circle((4.4, 0.7), 0.06, color=ORANGE))
    ax1.text(4.4, 0.22, "$N'$", ha="center", fontsize=9)
    ax1.text(2.45, 0.18, "$\\dot U_{NN'}=0$：中性点重合", ha="center", fontsize=8.5, color="#444444")

    # （b）A 相单相等效电路
    def one_phase(d):
        src = elm.SourceV().up().length(1.5).label(r"$\dot U_A=220\angle0^\circ$ V", loc="bottom", fontsize=9.5)
        d += src
        d += elm.Line().right().length(0.35)
        d += elm.Resistor().right().label(r"$4\ \Omega$", loc="top", fontsize=9.5)
        d += elm.Line().right().length(0.55)
        d += elm.Inductor().right().label(r"$j3\ \Omega$", loc="top", fontsize=9.5)
        d += elm.Line().right().length(0.35)
        d += elm.Line().down().length(1.5)
        bot = elm.Line().left().tox(src.absanchors["start"][0])
        d += bot
        d += elm.CurrentLabelInline(direction="in").at(bot).label(r"$\dot I_A=44\angle-36.87^\circ$ A", fontsize=9)
        d += elm.Line().up().to(src.absanchors["start"])

    circuit(ax2, one_phase)
    ax2.set_title("（b）取 A 相：单相等效电路", fontsize=10.5, pad=8)
    ax2.text(0.5, -0.06, "$|Z|=5\\ \\Omega$，$U_L=\\sqrt{3}U_P\\approx380$ V",
             transform=ax2.transAxes, ha="center", fontsize=9, color="#444444")
    return save(fig, "1.28", "three-phase-single-phase", output_dir)


def _neutral_shift(output_dir: Path | None) -> Path:
    """不对称负载的中性点位移相量图（取 U_P=220 V，Z_A=Z_B=10 Ω，Z_C=j10 Ω）。"""
    fig, (ax,) = panel_grid(1, width=6.0, height=4.7)

    u_a = U_P + 0j
    u_b = U_P * np.exp(-1j * 2 * np.pi / 3)
    u_c = U_P * np.exp(1j * 2 * np.pi / 3)
    y_a, y_b, y_c = 1 / 10.0, 1 / 10.0, 1 / (1j * 10.0)
    u_nn = (u_a * y_a + u_b * y_b + u_c * y_c) / (y_a + y_b + y_c)
    u_a2, u_b2, u_c2 = u_a - u_nn, u_b - u_nn, u_c - u_nn
    scale = 100.0
    n = np.array([0.0, 0.0])
    n2 = np.array([u_nn.real, u_nn.imag]) / scale
    pts = {
        "A": np.array([u_a.real, u_a.imag]) / scale,
        "B": np.array([u_b.real, u_b.imag]) / scale,
        "C": np.array([u_c.real, u_c.imag]) / scale,
    }
    mags = {"A": abs(u_a2), "B": abs(u_b2), "C": abs(u_c2)}
    colors = {"A": PRIMARY, "B": _ACCENT, "C": SECONDARY}

    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for name, pt in pts.items():
        ax.plot([n[0], pt[0]], [n[1], pt[1]], color=colors[name], lw=1.2, ls="--", alpha=0.75)
        ax.add_patch(FancyArrowPatch(tuple(n2), tuple(pt), arrowstyle="-|>",
                                     color=colors[name], lw=2.1, mutation_scale=13))
        ax.add_patch(Circle(tuple(pt), 0.045, color=colors[name]))
        ax.text(pt[0] * 1.06, pt[1] * 1.06, name, fontsize=10, color=colors[name],
                ha="center", va="center")
        if name == "A":
            ax.text(pt[0] - 0.05, pt[1] - 0.35, "%.0f V" % mags[name], fontsize=8.5,
                    color=colors[name], ha="center")
        else:
            ax.text(pt[0] + 0.12, pt[1] - 0.22, "%.0f V" % mags[name], fontsize=8.5,
                    color=colors[name])
    ax.add_patch(FancyArrowPatch(tuple(n), tuple(n2), arrowstyle="-|>", color=ORANGE,
                                 lw=1.8, ls="--", mutation_scale=12))
    ax.plot([n[0]], [n[1]], "o", color="black", ms=5)
    ax.plot([n2[0]], [n2[1]], "o", color=ORANGE, ms=6)
    ax.text(-0.16, -0.2, "$N$", fontsize=10, ha="right")
    ax.text(n2[0] + 0.12, n2[1] + 0.22, "$N'$", fontsize=10, color=ORANGE)
    mag_nn, ang_nn = abs(u_nn), np.rad2deg(np.angle(u_nn))
    ax.annotate("$\\dot U_{NN'}=%.0f\\angle%.0f^\\circ$ V" % (mag_nn, ang_nn),
                xy=tuple(n2 * 0.55), xytext=(0.45, 1.55), fontsize=9, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))

    ax.set_xlim(-2.7, 2.7)
    ax.set_ylim(-4.15, 2.5)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴（每格 100 V）")
    ax.set_ylabel("虚轴（每格 100 V）")
    ax.set_title("中性点从 $N$ 移到 $N'$：三相负载电压不再相等", fontsize=10.5)
    ax.text(-2.55, -2.5, "虚线：电源相电压（从 $N$ 量）", fontsize=8.5, color="#555555")
    ax.text(-2.55, -2.9, "实线：负载相电压（从 $N'$ 量）", fontsize=8.5, color="#555555")
    ax.text(0, -3.45, "取 $U_P=220$ V，$Z_A=Z_B=10\\ \\Omega$，$Z_C=j10\\ \\Omega$",
            ha="center", fontsize=8.8, color="#444444")
    ax.text(0, -3.85,
            "A 相降到 %.0f V，B、C 相升到 %.0f V、%.0f V"
            % (mags["A"], mags["B"], mags["C"]),
            ha="center", fontsize=8.8, color="#444444")
    return save(fig, "1.28", "three-phase-neutral-shift", output_dir)


def _two_wattmeter(output_dir: Path | None) -> Path:
    """二瓦计相量图：U_AB 与 I_A、U_CB 与 I_C 的夹角（θ=36.87°，cosθ=0.8）。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.8, height=3.5)
    theta_deg = np.rad2deg(THETA)
    u_scale, i_scale = 3.0 / 380.0, 2.2 / I_P

    def phasor_pair(ax, u_deg, i_deg, u_label, i_label, arc_label, title, reading):
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline(0, color=GREY, lw=0.7)
        u = np.array([np.cos(np.deg2rad(u_deg)), np.sin(np.deg2rad(u_deg))]) * 380 * u_scale
        i = np.array([np.cos(np.deg2rad(i_deg)), np.sin(np.deg2rad(i_deg))]) * I_P * i_scale
        ax.add_patch(FancyArrowPatch((0, 0), tuple(u), arrowstyle="-|>", color=PRIMARY,
                                     lw=2.0, mutation_scale=13))
        ax.add_patch(FancyArrowPatch((0, 0), tuple(i), arrowstyle="-|>", color=SECONDARY,
                                     lw=2.0, mutation_scale=13))
        ax.text(u[0] * 1.05, u[1] * 1.05 + 0.1, u_label, fontsize=9, color=PRIMARY,
                ha="center")
        ax.text(i[0] * 1.08, i[1] * 1.08 - 0.18, i_label, fontsize=9, color=SECONDARY,
                ha="center")
        lo, hi = sorted((u_deg, i_deg))
        rad = 1.05
        arc = Arc((0, 0), 2 * rad, 2 * rad, theta1=lo, theta2=hi, color=ORANGE, lw=1.2)
        ax.add_patch(arc)
        mid = np.deg2rad((lo + hi) / 2)
        if hi - lo < 15:
            ax.annotate(arc_label, xy=(rad * np.cos(mid), rad * np.sin(mid)),
                        xytext=(1.25, 1.6), fontsize=9, color=ORANGE,
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
        else:
            ax.text(rad * 1.5 * np.cos(mid), rad * 1.5 * np.sin(mid), arc_label,
                    fontsize=9, color=ORANGE, ha="center", va="center")
        ax.set_title(title, fontsize=10.2, pad=8)
        ax.text(0.5, -0.2, reading, transform=ax.transAxes, ha="center",
                fontsize=8.8, color="#444444")
        ax.set_aspect("equal")
        ax.set_xlim(-1.0, 3.3)
        ax.set_ylim(-1.9, 3.3)
        ax.axis("off")

    phasor_pair(ax1, 30.0, -theta_deg, "$\\dot U_{AB}$", "$\\dot I_A$",
                "$30^\\circ+\\theta$", "（a）$\\dot U_{AB}$ 与 $\\dot I_A$",
                "读数 $W_{AB}=U_LI_L\\cos(30^\\circ+\\theta)\\approx6.6$ kW")
    phasor_pair(ax2, 90.0, 120.0 - theta_deg, "$\\dot U_{CB}$", "$\\dot I_C$",
                "$30^\\circ-\\theta$", "（b）$\\dot U_{CB}$ 与 $\\dot I_C$",
                "读数 $W_{CB}=U_LI_L\\cos(30^\\circ-\\theta)\\approx16.6$ kW")
    fig.text(0.5, 0.005, "取 $\\theta=36.87^\\circ$：两读数之和 $6.6+16.6\\approx23.2$ kW，与 $P=\\sqrt{3}U_LI_L\\cos\\theta$ 一致",
             ha="center", fontsize=9, color="#444444")
    return save(fig, "1.28", "three-phase-two-wattmeter", output_dir)


def _draw_y_load(ax, title):
    ax.set_xlim(-1.9, 1.9)
    ax.set_ylim(-1.35, 1.95)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, pad=6)
    center = np.array([0.0, 0.0])
    terminals = {"A": np.array([0.0, 1.35]), "B": np.array([-1.15, -0.68]),
                 "C": np.array([1.15, -0.68])}
    colors = {"A": PRIMARY, "B": _ACCENT, "C": SECONDARY}
    for name, t in terminals.items():
        mid = (t + center) / 2
        ax.plot([center[0], t[0]], [center[1], t[1]], color="#555555", lw=1.5)
        ax.add_patch(Rectangle((mid[0] - 0.16, mid[1] - 0.16), 0.32, 0.32,
                               facecolor="white", ec=colors[name], lw=1.4, zorder=3))
        ax.text(mid[0], mid[1], "Z", ha="center", va="center", fontsize=8.5,
                color=colors[name], zorder=4)
        d = t / np.linalg.norm(t)
        start = t + d * 0.85
        _arrow(ax, tuple(start), tuple(t + d * 0.16), colors[name], lw=1.4)
        ax.text(*(t + d * 1.02), "$I_%s$" % name, fontsize=9, color=colors[name],
                ha="center", va="center")
    ax.plot([0], [0], "o", color="black", ms=5)
    ax.text(0.14, -0.2, "$N$", fontsize=9)
    ax.text(0, -1.05, "$I_L=I_P$", ha="center", fontsize=9.5, color="#333333")


def _draw_delta_load(ax, title, z_label, line_labels, phase_labels):
    ax.set_xlim(-2.0, 2.0)
    ax.set_ylim(-1.55, 2.55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, pad=8)
    vertices = {"A": np.array([0.0, 1.25]), "B": np.array([-1.1, -0.75]),
                "C": np.array([1.1, -0.75])}
    centroid = (vertices["A"] + vertices["B"] + vertices["C"]) / 3
    colors = {"A": PRIMARY, "B": _ACCENT, "C": SECONDARY}
    edges = [("A", "B"), ("B", "C"), ("C", "A")]
    for (p, q) in edges:
        vp, vq = vertices[p], vertices[q]
        ax.plot([vp[0], vq[0]], [vp[1], vq[1]], color="#555555", lw=1.6)
        mid = (vp + vq) / 2
        ang = np.degrees(np.arctan2(vq[1] - vp[1], vq[0] - vp[0]))
        rect = Rectangle((-0.2, -0.16), 0.4, 0.32, facecolor="white",
                         ec=colors[p], lw=1.3, zorder=3)
        tr = Affine2D().rotate_deg(ang).translate(*mid) + ax.transData
        rect.set_transform(tr)
        ax.add_patch(rect)
        # 相电流箭头（沿边方向）
        d = (vq - vp) / np.linalg.norm(vq - vp)
        a0, a1 = mid - d * 0.5, mid - d * 0.27
        _arrow(ax, tuple(a0), tuple(a1), colors[p], lw=1.2)
        lab = phase_labels[p] if phase_labels else "$I_{%s%s}$" % (p, q)
        out = np.array([-(vq[1] - vp[1]), vq[0] - vp[0]])
        out = out / np.linalg.norm(out)
        if np.dot(out, mid - centroid) < 0:
            out = -out
        ax.text(*(mid + out * 0.36), lab, fontsize=8.5, color=colors[p],
                ha="center", va="center")
    for name, v in vertices.items():
        ax.add_patch(Circle(tuple(v), 0.055, color=colors[name], zorder=4))
        ax.text(v[0] + 0.13, v[1] + 0.13, name, fontsize=9.5, color=colors[name])
        d = (v - centroid) / np.linalg.norm(v - centroid)
        _arrow(ax, tuple(v + d * 0.85), tuple(v + d * 0.16), colors[name], lw=1.4)
        lab = line_labels[name] if line_labels else "$I_%s$" % name
        if name == "A":
            ax.text(v[0] + 0.18, v[1] + 0.72, lab, fontsize=8.5,
                    color=colors[name], ha="left", va="center")
        else:
            ax.text(v[0] + np.sign(v[0]) * 0.25, v[1] - 0.32, lab, fontsize=8.5,
                    color=colors[name], ha="center", va="center")
    if z_label:
        ax.text(0, -0.1, z_label, ha="center", fontsize=8.8, color="#333333")


def _delta_load_relation(output_dir: Path | None) -> Path:
    """Y 负载与 Δ 负载并排，对照线电流与相电流的关系。"""
    fig, axes = panel_grid(3, width=3.3, height=3.2)
    _draw_y_load(axes[0], "（a）Y 负载")
    _draw_delta_load(axes[1], "（b）Δ 负载", "", None, None)
    ax = axes[2]
    ax.set_xlim(-2.3, 2.8)
    ax.set_ylim(-2.0, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）相量：$\\sqrt{3}$ 倍、滞后 $30^\\circ$", fontsize=10, pad=6)
    i_ab = np.array([1.6, 0.0])
    i_ca = 1.6 * np.array([np.cos(np.deg2rad(120)), np.sin(np.deg2rad(120))])
    i_a = i_ab - i_ca
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_ab), arrowstyle="-|>", color=PRIMARY,
                                 lw=1.8, mutation_scale=12))
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_ca), arrowstyle="-|>", color=SKY,
                                 lw=1.4, mutation_scale=11))
    ax.add_patch(FancyArrowPatch((0, 0), tuple(-i_ca), arrowstyle="-|>", color=SKY,
                                 lw=1.2, ls="--", mutation_scale=10))
    ax.add_patch(FancyArrowPatch(tuple(i_ab), tuple(i_a), arrowstyle="-|>", color=SKY,
                                 lw=1.2, ls="--", mutation_scale=10))
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_a), arrowstyle="-|>", color=SECONDARY,
                                 lw=2.1, mutation_scale=13))
    ax.text(i_ab[0] * 0.95, i_ab[1] - 0.28, "$I_{AB}$", fontsize=9, color=PRIMARY)
    ax.text(i_ca[0] - 0.15, i_ca[1] + 0.15, "$I_{CA}$", fontsize=9, color=SKY, ha="right")
    ax.text(-i_ca[0] * 0.55 - 0.1, -i_ca[1] * 0.55 - 0.28, "$-I_{CA}$", fontsize=8.5, color=SKY)
    ax.text(i_a[0] * 0.85, i_a[1] * 0.85 - 0.3, "$I_A$", fontsize=9.5, color=SECONDARY)
    ax.add_patch(Arc((0, 0), 1.1, 1.1, theta1=-30, theta2=0, color=ORANGE, lw=1.1))
    ax.text(0.62, -0.14, "$30^\\circ$", fontsize=8.5, color=ORANGE)
    ax.text(0.15, -1.7, "$I_A=I_{AB}-I_{CA}=\\sqrt{3} I_P\\angle-30^\\circ$",
            ha="center", fontsize=8.8, color="#333333")
    return save(fig, "1.28", "three-phase-delta-load", output_dir)


def _three_phase_power_constant(output_dir: Path | None) -> Path:
    """单相瞬时功率脉动 vs 三相瞬时功率之和为水平直线（数值取自正文算例）。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.7, height=3.3)
    phase = np.linspace(0, 4 * np.pi, 800)
    base = U_P * I_P * np.cos(THETA) / 1000.0
    amp = U_P * I_P / 1000.0
    p_a = base + amp * np.cos(2 * phase - THETA)
    p_b = base + amp * np.cos(2 * (phase - 2 * np.pi / 3) - THETA)
    p_c = base + amp * np.cos(2 * (phase + 2 * np.pi / 3) - THETA)
    total = p_a + p_b + p_c

    ax1.plot(phase, p_a, color=SECONDARY, lw=1.9, label="A 相瞬时功率 $p_A$")
    ax1.axhline(base, color=GREY, ls="--", lw=1.0)
    ax1.text(0.25, base + 1.0, "平均 7.74 kW", fontsize=8.5, color="#555555")
    ax1.set_title("（a）单相：以 2 倍频脉动", fontsize=10)
    ax1.set_ylim(-3.0, 22.0)
    ax1.set_ylabel("瞬时功率 (kW)")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)

    ax2.plot(phase, p_a, color=PRIMARY, lw=1.1, alpha=0.55, label="A 相")
    ax2.plot(phase, p_b, color=_ACCENT, lw=1.1, alpha=0.55, label="B 相")
    ax2.plot(phase, p_c, color=SECONDARY, lw=1.1, alpha=0.55, label="C 相")
    ax2.plot(phase, total, color="black", lw=2.4, label="三相之和")
    ax2.text(0.2, total[0] + 1.5, "恒定 %.1f kW" % total[0], fontsize=8.8, color="black")
    ax2.set_title("（b）三相相加：脉动互相抵消", fontsize=10)
    ax2.set_ylim(0, 34.0)
    ax2.legend(loc="upper center", frameon=False, fontsize=7.5, ncol=3)

    for ax in (ax1, ax2):
        ax.set_xlim(0, 4 * np.pi)
        ax.set_xticks([0, 2 * np.pi, 4 * np.pi], ["$0$", "$2\\pi$", "$4\\pi$"])
        ax.set_xlabel("电角度 $\\omega t$")
        ax.grid(True, ls="--")
    return save(fig, "1.28", "three-phase-power-constant", output_dir)


FLOW_DOT = r"""
digraph symmetric_flow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.30;
  ranksep=0.34;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=9];
  start [label="对称三相电路（电源 / 负载 / 线路都对称）", fillcolor="#FFF4E0", color="#D55E00"];
  check [label="负载是三角形接法？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  conv [label="先转成等效星形：Z_Y = Z_Δ / 3"];
  keep [label="保持星形"];
  single [label="只取 A 相单相等效：I_A = U_A / (Z_L + Z)", fillcolor="#E8F5EE", color="#009E73"];
  bc [label="按 120 度相位差推出 B、C 相：\nI_B 滞后 120 度，I_C 超前 120 度"];
  power [label="总功率：P = sqrt(3) U_L I_L cos(theta)", fillcolor="#F5E6F0", color="#CC79A7"];
  start -> check;
  check -> conv [label=" 是"];
  check -> keep [label=" 否"];
  conv -> single;
  keep -> single;
  single -> bc -> power;
}
"""


def _symmetric_calculation_flow(output_dir: Path | None) -> Path:
    """对称三相电路的计算流程：Δ 转 Y → 取 A 相 → 推 B、C 相 → 求功率。"""
    return save_dot(FLOW_DOT, "1.28", "three-phase-calculation-flow", output_dir)


def _delta_example_currents(output_dir: Path | None) -> Path:
    """算一遍：Δ 负载 U_L=380 V、Z=50 Ω → I_P=7.6 A、I_L=13.2 A。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    _draw_delta_load(
        ax1,
        "（a）Δ 负载：$U_L=380$ V，$Z_\\Delta=50\\ \\Omega$",
        "",
        {"A": "$I_A=13.2$ A", "B": "$I_B$", "C": "$I_C$"},
        {"A": "$I_{AB}=7.6$ A", "B": "$I_{BC}$", "C": "$I_{CA}$"},
    )
    ax = ax2
    ax.set_xlim(-2.3, 2.8)
    ax.set_ylim(-2.0, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）相量：$I_L=\\sqrt{3}\\times7.6\\approx13.2$ A", fontsize=10, pad=6)
    i_ab = np.array([1.6, 0.0])
    i_ca = 1.6 * np.array([np.cos(np.deg2rad(120)), np.sin(np.deg2rad(120))])
    i_a = i_ab - i_ca
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_ab), arrowstyle="-|>", color=PRIMARY,
                                 lw=1.8, mutation_scale=12))
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_ca), arrowstyle="-|>", color=SKY,
                                 lw=1.4, mutation_scale=11))
    ax.add_patch(FancyArrowPatch(tuple(i_ab), tuple(i_a), arrowstyle="-|>", color=SKY,
                                 lw=1.2, ls="--", mutation_scale=10))
    ax.add_patch(FancyArrowPatch((0, 0), tuple(i_a), arrowstyle="-|>", color=SECONDARY,
                                 lw=2.1, mutation_scale=13))
    ax.text(i_ab[0] * 0.95, i_ab[1] - 0.32, "$I_{AB}=7.6$ A", fontsize=8.8, color=PRIMARY)
    ax.text(i_ca[0] - 0.1, i_ca[1] + 0.15, "$I_{CA}=7.6$ A", fontsize=8.8, color=SKY, ha="right")
    ax.text(i_a[0] * 0.85 + 0.1, i_a[1] * 0.85 - 0.35, "$I_A=13.2$ A", fontsize=9, color=SECONDARY)
    ax.add_patch(Arc((0, 0), 1.1, 1.1, theta1=-30, theta2=0, color=ORANGE, lw=1.1))
    ax.text(0.62, -0.14, "$30^\\circ$", fontsize=8.5, color=ORANGE)
    ax.text(0.2, -1.72, "$I_A=I_{AB}-I_{CA}=\\sqrt{3}I_P\\angle-30^\\circ$",
            ha="center", fontsize=8.8, color="#333333")
    return save(fig, "1.28", "three-phase-delta-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _build(output_dir),
        _single_phase_equivalent(output_dir),
        _neutral_shift(output_dir),
        _two_wattmeter(output_dir),
        _delta_load_relation(output_dir),
        _three_phase_power_constant(output_dir),
        _symmetric_calculation_flow(output_dir),
        _delta_example_currents(output_dir),
    ]
