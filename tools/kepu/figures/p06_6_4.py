"""6.4 电力系统与电机学基础：三相功率/标幺值与同步发电机相量/功角。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.4"]


def _power_and_per_unit(output_dir: Path | None) -> Path:
    """左：功率三角形；右：标幺值把不同电压等级归一。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0))

    # (a) 功率三角形 P、Q、S
    P, Q = 2.0, 0.97
    S = np.hypot(P, Q)
    phi = np.degrees(np.arctan2(Q, P))
    tri = np.array([[0, 0], [P, 0], [P, Q], [0, 0]])
    ax1.fill(tri[:, 0], tri[:, 1], color=PRIMARY, alpha=0.12)
    ax1.annotate("", xy=(P, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2))
    ax1.annotate("", xy=(P, Q), xytext=(P, 0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2))
    ax1.annotate("", xy=(P, Q), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2))
    ax1.text(P / 2, -0.13, "有功 $P$ = 2.0 MW", ha="center", color=PRIMARY, fontsize=10)
    ax1.text(P + 0.06, Q / 2, "无功 $Q$\n0.97 Mvar", va="center",
             color=SECONDARY, fontsize=10)
    ax1.text(P * 0.42, Q * 0.62, "视在 $S$\n2.22 MVA", color=ACCENT, fontsize=10)
    ax1.text(0.72, 0.10, r"$\varphi\approx%.0f^\circ$" % phi, color=OKABE_ITO["grey"],
             fontsize=10)
    ax1.set_xlim(-0.15, P + 0.75)
    ax1.set_ylim(-0.3, Q + 0.55)
    ax1.set_aspect("equal")
    ax1.set_xlabel("有功 $P$ (MW)")
    ax1.set_ylabel("无功 $Q$ (Mvar)")
    ax1.set_title("三相功率：$S=\\sqrt{P^2+Q^2}$")
    ax1.grid(True, linestyle="--")

    # (b) 标幺值折算：两侧实际电压不同，标幺值都是 1
    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.add_patch(plt.Rectangle((0.6, 1.6), 3.0, 2.6, fill=False,
                                edgecolor=PRIMARY, lw=1.8))
    ax2.add_patch(plt.Rectangle((6.4, 1.6), 3.0, 2.6, fill=False,
                                edgecolor=ACCENT, lw=1.8))
    ax2.text(2.1, 3.55, "10 kV 侧", ha="center", fontsize=11, color=PRIMARY)
    ax2.text(2.1, 2.45, "$U=10$ kV\n$U_*=1.0$", ha="center", fontsize=10)
    ax2.text(7.9, 3.55, "400 V 侧", ha="center", fontsize=11, color=ACCENT)
    ax2.text(7.9, 2.45, "$U=0.4$ kV\n$U_*=1.0$", ha="center", fontsize=10)
    ax2.annotate("", xy=(6.2, 2.9), xytext=(3.9, 2.9),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.6))
    ax2.text(5.05, 3.25, "变压器 $k=25$", ha="center", fontsize=10,
             color=OKABE_ITO["grey"])
    ax2.text(5.0, 0.7, "选 $S_B$、$U_B$ 后，两侧标幺值可直接比较",
             ha="center", fontsize=10)
    ax2.set_title("标幺值：不同电压等级归一为 1")

    fig.tight_layout()
    return save_svg(fig, "6.4", "6-4-pu", output_dir)


def _sync_phasor_and_angle(output_dir: Path | None) -> Path:
    """左：同步发电机相量图；右：功角特性 P∝sinδ。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0))

    # (a) 相量图：E0 = U + jXsI
    U = np.array([1.0, 0.0])
    Im = 1.0
    angle_i = np.deg2rad(-30.0)
    I = Im * np.array([np.cos(angle_i), np.sin(angle_i)])
    Xs = 0.8
    jXsI = Xs * np.array([-I[1], I[0]])
    E0 = U + jXsI
    delta = np.degrees(np.arctan2(E0[1], E0[0]))

    def arrow(vec, color, label, offset):
        ax1.annotate("", xy=vec, xytext=(0, 0),
                     arrowprops=dict(arrowstyle="->", color=color, lw=2.2))
        ax1.text(vec[0] + offset[0], vec[1] + offset[1], label,
                 color=color, fontsize=10)

    arrow(U, PRIMARY, "$U$", (0.02, -0.16))
    arrow(jXsI, SECONDARY, "$jX_sI$", (0.02, 0.06))
    arrow(E0, ACCENT, "$E_0$", (-0.10, 0.10))
    arrow(I, OKABE_ITO["orange"], "$I$", (0.06, -0.08))
    ax1.plot([0, E0[0]], [0, E0[1]], color=ACCENT, lw=1.0, ls="--", alpha=0.6)
    th = np.linspace(0, np.arctan2(E0[1], E0[0]), 60)
    ax1.plot(0.34 * np.cos(th), 0.34 * np.sin(th), color=OKABE_ITO["grey"], lw=1.0)
    ax1.text(0.40, 0.11, r"$\delta\approx%.0f^\circ$" % delta,
             color=OKABE_ITO["grey"], fontsize=10)
    ax1.set_xlim(-0.12, 1.75)
    ax1.set_ylim(-0.72, 1.05)
    ax1.set_aspect("equal")
    ax1.set_xlabel("实轴")
    ax1.set_ylabel("虚轴")
    ax1.set_title("同步发电机相量图")
    ax1.grid(True, linestyle="--")

    # (b) 功角特性
    d = np.linspace(0, 180, 600)
    p = np.sin(np.deg2rad(d))
    ax2.fill_between(d, 0, p, where=(d <= 90), color=ACCENT, alpha=0.14)
    ax2.fill_between(d, 0, p, where=(d >= 90), color=SECONDARY, alpha=0.14)
    ax2.plot(d, p, color=PRIMARY, lw=2.0)
    ax2.axvline(90, color=OKABE_ITO["grey"], ls="--", lw=1.0)
    ax2.plot([90], [1.0], "o", color=SECONDARY, ms=6)
    ax2.annotate("$\\delta=90^\\circ$\n$P=P_{\\max}$", xy=(90, 1.0),
                 xytext=(100, 0.55), fontsize=10, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.text(42, 0.30, "稳定区", ha="center", color=ACCENT, fontsize=10)
    ax2.text(138, 0.30, "失步区", ha="center", color=SECONDARY, fontsize=10)
    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 1.15)
    ax2.set_xticks([0, 45, 90, 135, 180])
    ax2.set_xlabel("功角 $\\delta$ (°)")
    ax2.set_ylabel("$P/P_{\\max}$")
    ax2.set_title("功角特性：$P=\\frac{E_0U}{X_s}\\sin\\delta$")
    ax2.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "6.4", "6-4-sync", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.4）：结构示意、特性曲线与算例配图
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    circuit,
    dot_graph,
    panel_grid,
    save,
)


def _grid_levels(output_dir: Path | None) -> Path:
    """电力系统单线图：发电 10-20 kV 经升压/降压送到 220/380 V（替代正文 ASCII 示意）。"""
    from matplotlib.patches import Circle, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=12.6, height=3.3)
    ax.set_xlim(0, 14)
    ax.set_ylim(0.0, 4.2)
    ax.axis("off")

    def xfmr(x, y, r=0.3):
        ax.add_patch(Circle((x - r * 0.55, y), r, fill=False, ec=PRIMARY, lw=1.8))
        ax.add_patch(Circle((x + r * 0.55, y), r, fill=False, ec=PRIMARY, lw=1.8))

    y = 2.35
    ax.add_patch(Circle((0.75, y), 0.4, fill=False, ec=PRIMARY, lw=1.8))
    ax.text(0.75, y, "G", ha="center", va="center", fontsize=12, color=PRIMARY)
    ax.text(0.75, 1.65, "发电机\n10-20 kV", ha="center", va="top", fontsize=9)

    xfmr(2.45, y)
    ax.text(2.45, 1.65, "升压变压器\n$k$ 倍", ha="center", va="top", fontsize=9)

    ax.add_patch(FancyBboxPatch((3.8, y - 0.34), 2.3, 0.68, boxstyle="round,pad=0.04",
                                fill=False, ec=SECONDARY, lw=1.8))
    ax.text(4.95, y, "高压输电网", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(4.95, 3.15, "110 / 220 / 500 / 1000 kV", ha="center", fontsize=9, color=SECONDARY)

    xfmr(7.35, y)
    ax.text(7.35, 1.65, "降压变压器", ha="center", va="top", fontsize=9)

    ax.add_patch(FancyBboxPatch((8.4, y - 0.34), 1.65, 0.68, boxstyle="round,pad=0.04",
                                fill=False, ec=ACCENT, lw=1.8))
    ax.text(9.22, y, "配电网", ha="center", va="center", fontsize=10, color=ACCENT)
    ax.text(9.22, 3.15, "10 kV", ha="center", fontsize=9, color=ACCENT)

    xfmr(11.0, y, r=0.26)
    ax.text(11.0, 1.65, "配电变压器", ha="center", va="top", fontsize=9)

    ax.add_patch(FancyBboxPatch((12.15, y - 0.42), 1.45, 0.84, boxstyle="round,pad=0.04",
                                fill=False, ec=GREY, lw=1.8))
    ax.text(12.88, y, "用户", ha="center", va="center", fontsize=10)
    ax.text(12.88, 1.65, "220 V 单相\n380 V 三相", ha="center", va="top", fontsize=9)

    for x0, x1 in ((1.2, 1.85), (3.05, 3.75), (6.15, 6.95), (7.75, 8.35), (10.1, 10.68), (11.4, 12.1)):
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.6))

    ax.text(7.0, 0.35, "升压 $k$ 倍：电流降为 $1/k$，线路损耗 $I^2R$ 降为 $1/k^2$；到用户端再降回安全低压",
            ha="center", fontsize=9.5, color="#333333")
    ax.set_title("电力系统：发电 $\\to$ 输电 $\\to$ 配电 $\\to$ 用电，电压逐级变换", fontsize=11)
    return save(fig, "6.4", "6-4-grid", output_dir)


def _three_phase_power(output_dir: Path | None) -> Path:
    """左：三相瞬时功率之和恒定；右：星形接法线电压是相电压的 sqrt3 倍（超前 30 度）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.25, 1.0])
    th = np.linspace(0, 360, 721)
    w = np.deg2rad(th)
    phi = np.deg2rad(30.0)
    total = 0
    for k, c in enumerate((PRIMARY, SECONDARY, ACCENT)):
        u = np.cos(w - np.deg2rad(120 * k))
        i = np.cos(w - np.deg2rad(120 * k) - phi)
        p = u * i
        total = total + p
        ax1.plot(th, p, color=c, lw=1.2, ls="--", alpha=0.85, label="%s相 $p$" % "ABC"[k])
    ax1.plot(th, total, color="#333333", lw=2.2, label="三相之和 $p_{3\\phi}$")
    ax1.axhline(1.5 * np.cos(phi), color=GREY, ls=":", lw=1.0)
    ax1.text(240, 1.5 * np.cos(phi) + 0.07, "恒定 $=3UI\\cos\\varphi=1.30$（标幺）",
             ha="center", fontsize=8.3, color="#333333")
    ax1.set_xlim(0, 360)
    ax1.set_ylim(-0.3, 2.0)
    ax1.set_xticks([0, 90, 180, 270, 360])
    ax1.set_xlabel("相位 $\\omega t$ (°)")
    ax1.set_ylabel("瞬时功率（标幺）")
    ax1.legend(loc="upper center", ncol=4, fontsize=7.4, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("三相电流互差 $120^\\circ$：总功率不脉动", fontsize=10)

    Ua = (1.0, 0.0)
    Ub = (np.cos(np.deg2rad(-120)), np.sin(np.deg2rad(-120)))
    Uc = (np.cos(np.deg2rad(120)), np.sin(np.deg2rad(120)))
    Uab = (Ua[0] - Ub[0], Ua[1] - Ub[1])
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    for (vx, vy), lab, col, (lx, ly) in (
        (Ua, "$U_A$", PRIMARY, (1.10, -0.10)),
        (Ub, "$U_B$", PRIMARY, (-0.72, -0.90)),
        (Uc, "$U_C$", PRIMARY, (-0.72, 0.92)),
        (Uab, "$U_{AB}$", SECONDARY, (1.42, 1.02)),
    ):
        ax2.annotate("", xy=(vx, vy), xytext=(0, 0),
                     arrowprops=dict(arrowstyle="->", color=col, lw=1.8))
        ax2.text(lx, ly, lab, color=col, fontsize=9.5, ha="left" if lx > 0 else "right")
    th = np.deg2rad(np.linspace(0, 30, 30))
    ax2.plot(0.55 * np.cos(th), 0.55 * np.sin(th), color=ORANGE, lw=1.2)
    ax2.text(0.60, 0.16, "$30^\\circ$", color=ORANGE, fontsize=8.5)
    ax2.set_xlim(-1.35, 1.95)
    ax2.set_ylim(-1.42, 1.25)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_xlabel("实部")
    ax2.set_ylabel("虚部")
    ax2.set_title("线电压 $U_L=\\sqrt{3}U_{ph}$，超前 $30^\\circ$", fontsize=10)
    ax2.text(0.30, -1.30, "$P=3U_{ph}I_{ph}\\cos\\varphi=\\sqrt{3}U_LI_L\\cos\\varphi$",
             ha="center", fontsize=8.3, color="#333333")
    return save(fig, "6.4", "6-4-three-phase-power", output_dir)


def _pf_compensation(output_dir: Path | None) -> Path:
    """左：补偿前后功率三角形（P=2 MW，cosφ 0.9 -> 0.95）；右：线电流随功率因数变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    P = 2.0
    Q1 = P * np.tan(np.arccos(0.9))
    Q2 = P * np.tan(np.arccos(0.95))
    Qc = Q1 - Q2
    ax1.annotate("", xy=(P, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=1.6))
    ax1.annotate("", xy=(P, Q1), xytext=(P, 0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.annotate("", xy=(P, Q2), xytext=(P, 0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax1.plot([0, P], [0, Q1], color=SECONDARY, lw=1.2, ls="--")
    ax1.plot([0, P], [0, Q2], color=PRIMARY, lw=1.2, ls="--")
    ax1.annotate("", xy=(P, Q2), xytext=(P, Q1),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.6))
    ax1.text(P + 0.07, (Q1 + Q2) / 2, "$Q_C$\n%.2f Mvar" % Qc, color=ORANGE, va="center", fontsize=9)
    ax1.text(P * 0.5, 0.07, "有功 $P$ = 2.0 MW", ha="center", fontsize=8.8, color="#333333")
    ax1.text(0.05, -0.12, "补偿前（橙虚线）：$Q_1$=%.2f Mvar，$\\cos\\varphi_1$=0.9" % Q1,
             fontsize=7.6, color=SECONDARY)
    ax1.text(0.05, -0.29, "补偿后（蓝虚线）：$Q_2$=%.2f Mvar，$\\cos\\varphi_2$=0.95" % Q2,
             fontsize=7.6, color=PRIMARY)
    ax1.set_xlim(-0.15, P + 0.85)
    ax1.set_ylim(-0.40, Q1 + 0.22)
    ax1.set_aspect("equal")
    ax1.set_xlabel("有功 $P$ (MW)")
    ax1.set_ylabel("无功 $Q$ (Mvar)")
    ax1.grid(True, ls="--")
    ax1.set_title("并联电容：只补无功，有功不变", fontsize=10)

    cf = np.linspace(0.7, 1.0, 300)
    I = 2e6 / (np.sqrt(3) * 10e3 * cf)
    ax2.plot(cf, I, color=PRIMARY, lw=1.8)
    for c, col, off, ha in ((0.9, SECONDARY, (8, -18), "left"), (0.95, ACCENT, (0, 14), "center"),
                            (1.0, GREY, (-8, -18), "right")):
        val = 2e6 / (np.sqrt(3) * 10e3 * c)
        ax2.plot([c], [val], "o", color=col, ms=6)
        ax2.annotate("%.2f：%.0f A" % (c, val), xy=(c, val), xytext=off,
                     textcoords="offset points", fontsize=8.3, color=col, ha=ha)
    ax2.set_xlim(0.68, 1.03)
    ax2.set_ylim(105, 175)
    ax2.set_xlabel("功率因数 $\\cos\\varphi$")
    ax2.set_ylabel("线电流 $I_L$ (A)")
    ax2.grid(True, ls="--")
    ax2.set_title("补偿后电流降 5%，线损降约 10%", fontsize=10)
    return save(fig, "6.4", "6-4-pf-comp", output_dir)


def _line_current_example(output_dir: Path | None) -> Path:
    """算一遍：U_L=10 kV、P=2 MW，cosφ=0.9 时 I_L=128 A，cosφ=1 时 115 A。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.1, 1.0])
    cf = np.linspace(0.7, 1.0, 300)
    I = 2e6 / (np.sqrt(3) * 10e3 * cf)
    ax1.plot(cf, I, color=PRIMARY, lw=1.8, label="$I_L=P/(\\sqrt{3}U_L\\cos\\varphi)$")
    for c, col, off, ha in ((0.9, SECONDARY, (8, 14), "left"), (1.0, ACCENT, (-8, 12), "right")):
        val = 2e6 / (np.sqrt(3) * 10e3 * c)
        ax1.plot([c], [val], "o", color=col, ms=6)
        ax1.plot([c, c], [105, val], color=col, ls=":", lw=1.0)
        ax1.annotate("$\\cos\\varphi$=%.1f\n$I_L$=%.0f A" % (c, val), xy=(c, val), xytext=off,
                     textcoords="offset points", fontsize=8.3, color=col, ha=ha)
    ax1.set_xlim(0.7, 1.02)
    ax1.set_ylim(105, 175)
    ax1.set_xlabel("功率因数 $\\cos\\varphi$")
    ax1.set_ylabel("线电流 $I_L$ (A)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", fontsize=8, frameon=False)
    ax1.set_title("已知 $U_L$=10 kV、$P$=2 MW", fontsize=10)

    ax2.axis("off")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    steps = [
        ("已知", "$U_L$=10 kV，$P$=2 MW\n$\\cos\\varphi$=0.9", "#333333"),
        ("公式", "$I_L=P/(\\sqrt{3}U_L\\cos\\varphi)$", PRIMARY),
        ("代入", "$2\\times10^6/(1.732\\times10^4\\times0.9)$", "#333333"),
        ("结果", "$I_L\\approx128$ A", SECONDARY),
    ]
    yv = 0.95
    for tag, txt, c in steps:
        ax2.text(0.02, yv, tag, fontsize=9.2, color=c, va="top")
        ax2.text(0.20, yv, txt, fontsize=9.2, color=c, va="top")
        yv -= 0.21
    ax2.text(0.02, 0.10, "合理性检查：$\\cos\\varphi$=1 时 115 A\n提高功率因数可降流降损", fontsize=8.6, color="#555555")
    ax2.set_title("代入数值，一步步算", fontsize=10)
    return save(fig, "6.4", "6-4-line-current", output_dir)


def _ideal_transformer(output_dir: Path | None) -> Path:
    """左：理想变压器电路（k=25，10 kV / 400 V）；右：变比、变流与阻抗折算。"""
    import schemdraw.elements as elm
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4, width_ratios=[1.15, 1.0])

    def tx(d):
        d += elm.SourceV().at((0.2, 1.6)).up().to((0.2, 3.2)).label("$U_1$", loc="bottom")
        d += elm.Line().at((0.2, 3.2)).to((2.0, 3.2))
        d += elm.Line().at((0.2, 1.6)).to((2.0, 1.6))
        d += elm.Transformer(t1=4, t2=2).at((2.0, 1.6))
        d += elm.Line().at((3.0, 2.8)).to((4.4, 2.8))
        d += elm.Line().at((3.0, 2.0)).to((4.4, 2.0))

    circuit(ax1, tx)
    ax1.add_patch(Rectangle((4.15, 2.0), 0.5, 0.8, facecolor="#EAF2F8", edgecolor="#333333", lw=1.4))
    ax1.text(4.4, 3.05, "$Z_2$", ha="center", fontsize=10)
    ax1.text(1.05, 3.42, "$I_1$", fontsize=10, color=PRIMARY)
    ax1.text(3.55, 3.05, "$U_2$", fontsize=10, color=SECONDARY)
    ax1.text(3.55, 1.68, "$I_2$", fontsize=10, color=PRIMARY)
    ax1.text(2.5, 1.12, "$N_1:N_2=k$", ha="center", fontsize=10)
    ax1.set_title("理想变压器：只变电压电流，不耗能", fontsize=10)

    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.text(0.2, 7.5, "变比：$\\frac{U_1}{U_2}=\\frac{N_1}{N_2}=k$", fontsize=11)
    ax2.text(0.2, 6.0, "变流：$\\frac{I_1}{I_2}=\\frac{1}{k}$", fontsize=11)
    ax2.text(0.2, 4.9, "功率：$S_1=S_2$（不耗能）", fontsize=10)
    ax2.text(0.2, 3.9, "阻抗折算：$Z_1=k^2Z_2$", fontsize=11, color=SECONDARY)
    ax2.add_patch(Rectangle((0.4, 0.6), 3.2, 1.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax2.text(2.0, 1.45, "10 kV 侧\n$Z_1=625\\times8=5000$ Ω", ha="center", va="center", fontsize=8.3)
    ax2.add_patch(Rectangle((6.4, 0.6), 3.1, 1.7, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax2.text(7.95, 1.45, "400 V 侧\n$Z_2=8$ Ω", ha="center", va="center", fontsize=8.3)
    ax2.annotate("", xy=(6.35, 1.45), xytext=(3.65, 1.45),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax2.text(5.0, 1.85, "$k=25$，乘 $k^2$", ha="center", fontsize=8.3, color=GREY)
    ax2.set_title("同一负载，从原边看大了 $k^2$ 倍", fontsize=10)
    return save(fig, "6.4", "6-4-ideal-xfmr", output_dir)


def _xfmr_t_equiv(output_dir: Path | None) -> Path:
    """左：实际变压器 T 型等效电路；右：效率随负载率变化（铜损 = 铁损时最高）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6, width_ratios=[1.4, 1.0])

    def teq(d):
        d += elm.SourceV().at((0.2, 1.4)).up().to((0.2, 3.4)).label("$U_1$", loc="bottom")
        d += elm.Line().at((0.2, 3.4)).to((0.9, 3.4))
        d += elm.Resistor().right().at((0.9, 3.4)).to((1.9, 3.4)).label("$R_1$", loc="top", color=PRIMARY)
        d += elm.Inductor().right().at((1.9, 3.4)).to((2.9, 3.4)).label("$jX_1$", loc="top", color=PRIMARY)
        d += elm.Line().at((2.9, 3.4)).to((3.7, 3.4))
        d += elm.Resistor().down().at((2.9, 3.4)).to((2.9, 1.4))
        d += elm.Inductor().down().at((3.7, 3.4)).to((3.7, 1.4))
        d += elm.Line().at((2.9, 1.4)).to((3.7, 1.4))
        d += elm.Inductor().right().at((3.7, 3.4)).to((4.7, 3.4)).label("$jX_2'$", loc="top", color=ACCENT)
        d += elm.Resistor().right().at((4.7, 3.4)).to((5.7, 3.4)).label("$R_2'$", loc="top", color=ACCENT)
        d += elm.Line().at((5.7, 3.4)).to((6.1, 3.4))
        d += elm.Resistor().down().at((6.1, 3.4)).to((6.1, 1.4)).label("$Z_L'$", loc="right")
        d += elm.Line().at((6.1, 1.4)).to((0.2, 1.4))

    circuit(ax1, teq)
    ax1.set_ylim(0.1, ax1.get_ylim()[1])
    ax1.text(2.55, 2.4, "$R_m$", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax1.text(4.0, 2.4, "$jX_m$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax1.text(3.3, 0.86, "励磁支路：铁损 $R_m$ + 励磁电抗 $X_m$", ha="center", fontsize=8.3, color=SECONDARY)
    ax1.text(4.9, 0.40, "带撇号的量已乘 $k^2$ 折算到原边", ha="center", fontsize=8.3, color=ACCENT)
    ax1.set_title("实际变压器 T 型等效电路", fontsize=10)

    beta = np.linspace(0.05, 1.2, 400)
    SN = 1000.0
    Pcu = 0.02 * SN * beta ** 2
    Pfe = 0.006 * SN
    Pout = beta * SN * 0.8
    eta = 100 * Pout / (Pout + Pcu + Pfe)
    ax2.plot(beta, eta, color=PRIMARY, lw=1.9)
    b_opt = np.sqrt(Pfe / (0.02 * SN))
    e_opt = 100 * (b_opt * SN * 0.8) / (b_opt * SN * 0.8 + 0.02 * SN * b_opt ** 2 + Pfe)
    ax2.plot([b_opt], [e_opt], "o", color=ORANGE, ms=6)
    ax2.annotate("铜损 = 铁损\n$\\beta$=%.2f，$\\eta$=%.1f%%" % (b_opt, e_opt), xy=(b_opt, e_opt),
                 xytext=(0.60, 94.6), fontsize=8.3, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.plot([1.0], [100 * 800 / (800 + 20 + 6)], "o", color=ACCENT, ms=5)
    ax2.annotate("满载 96.8%", xy=(1.0, 96.8), xytext=(0.78, 98.1), fontsize=8.3, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.text(0.62, 90.5, "铁损 6 kW 基本不变\n铜损 $20\\beta^2$ kW 随负载平方增长", fontsize=8.0, color="#555555")
    ax2.set_xlim(0, 1.22)
    ax2.set_ylim(90, 99.2)
    ax2.set_xlabel("负载率 $\\beta$ = 实际负载 / 额定容量")
    ax2.set_ylabel("效率 $\\eta$ (%)")
    ax2.grid(True, ls="--")
    ax2.set_title("效率：轻载偏低、满载偏高，中段最省", fontsize=10)
    return save(fig, "6.4", "6-4-xfmr-t-equiv", output_dir)


def _xfmr_groups(output_dir: Path | None) -> Path:
    """Yy0 / Yd11 / Dyn11 三种连接组别：绕组符号与高低压线电压的相位差。"""
    fig, (ax,) = panel_grid(1, width=11.2, height=3.9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.25)
    ax.axis("off")

    def wye(x, y, r=0.28, neutral=False, color=PRIMARY):
        for ang in (90, 210, 330):
            dx, dy = r * np.cos(np.deg2rad(ang)), r * np.sin(np.deg2rad(ang))
            ax.plot([x, x + dx], [y, y + dy], color=color, lw=1.6)
        ax.plot([x], [y], "o", color=color, ms=3.5)
        if neutral:
            ax.plot([x, x], [y, y - r - 0.10], color=color, lw=1.2, ls="--")
            ax.plot([x - 0.10, x + 0.10], [y - r - 0.10, y - r - 0.10], color=color, lw=1.2)
            ax.plot([x - 0.06, x + 0.06], [y - r - 0.17, y - r - 0.17], color=color, lw=1.0)

    def delta(x, y, r=0.30, color=PRIMARY):
        pts = [(x + r * np.cos(np.deg2rad(a)), y + r * np.sin(np.deg2rad(a))) for a in (90, 210, 330)]
        ax.plot([p[0] for p in pts] + [pts[0][0]], [p[1] for p in pts] + [pts[0][1]], color=color, lw=1.6)

    groups = [
        ("Yy0", "Y", "y", 0.0, 0, "同相"),
        ("Yd11", "Y", "d", 30.0, 11, "低压超前 $30^\\circ$"),
        ("Dyn11", "D", "yn", 30.0, 11, "低压超前 $30^\\circ$，中性点引出"),
    ]
    for i, (name, hv, lv, delta_deg, clock, note) in enumerate(groups):
        cx = 2.0 + 4.0 * i
        ax.text(cx, 3.95, "%s：%s（钟点 %d）" % (name, note, clock), ha="center", fontsize=10, color="#333333")
        hx, lx, sy = cx - 0.75, cx + 0.75, 2.95
        (wye if hv == "Y" else delta)(hx, sy, color=PRIMARY)
        if lv.startswith("y"):
            wye(lx, sy, color=SECONDARY, neutral=(lv == "yn"))
        else:
            delta(lx, sy, color=SECONDARY)
        ax.text(hx, 2.15, "高压 %s" % hv, ha="center", fontsize=9, color=PRIMARY)
        ax.text(lx, 2.15, "低压 %s" % lv, ha="center", fontsize=9, color=SECONDARY)

        px, py = cx, 0.95
        d = np.deg2rad(delta_deg)
        ax.annotate("", xy=(px + 1.15, py), xytext=(px, py),
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
        ax.annotate("", xy=(px + 1.15 * np.cos(d), py + 1.15 * np.sin(d)), xytext=(px, py),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8, ls="--"))
        if delta_deg > 0:
            ax.text(px + 1.24, py - 0.03, "$U_{AB}$", fontsize=9, color=PRIMARY, va="center")
            ax.text(px + 1.24 * np.cos(d) - 0.16, py + 1.24 * np.sin(d) + 0.10, "$U_{ab}$",
                    fontsize=9, color=SECONDARY)
            th = np.deg2rad(np.linspace(0, delta_deg, 30))
            ax.plot(px + 0.55 * np.cos(th), py + 0.55 * np.sin(th), color=ORANGE, lw=1.2)
            ax.text(px + 0.80, py + 0.22, "$\\delta=30^\\circ$", fontsize=8.3, color=ORANGE)
        else:
            ax.text(px + 1.24, py + 0.13, "$U_{AB}$", fontsize=9, color=PRIMARY, va="center")
            ax.text(px + 1.24, py - 0.26, "$U_{ab}$", fontsize=9, color=SECONDARY, va="center")
            ax.text(px + 0.62, py - 0.36, "同向", fontsize=8.3, color=ORANGE)
    ax.text(6.0, 0.25, "钟点数 $\\times30^\\circ$ = 低压线电压滞后高压的角度（11 点 = 滞后 330°，即超前 30°）；"
                       "并联要求变比、组别、短路阻抗一致",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_title("三相变压器连接组别：高低压线电压的相位差", fontsize=11)
    return save(fig, "6.4", "6-4-xfmr-groups", output_dir)


def _sync_machine(output_dir: Path | None) -> Path:
    """左：同步发电机剖面（转子直流励磁、定子三相绕组互差 120 度）；右：三相感应电动势。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.0, width_ratios=[1.05, 1.15])
    ax1.add_patch(Circle((0, 0), 1.75, fill=False, ec=PRIMARY, lw=2.0))
    ax1.add_patch(Circle((0, 0), 1.42, fill=False, ec=PRIMARY, lw=1.1, ls="--"))
    ax1.add_patch(Circle((0, 0), 0.98, fill=True, facecolor="#F2F7FB", ec="#555555", lw=1.5))
    # 4 极转子：右 N、上 S、左 N、下 S（p=2）
    ax1.add_patch(Rectangle((0.30, -0.30), 0.62, 0.60, facecolor=SECONDARY, alpha=0.35, edgecolor=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((-0.92, -0.30), 0.62, 0.60, facecolor=SECONDARY, alpha=0.35, edgecolor=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((-0.30, 0.30), 0.60, 0.62, facecolor=PRIMARY, alpha=0.30, edgecolor=PRIMARY, lw=1.0))
    ax1.add_patch(Rectangle((-0.30, -0.92), 0.60, 0.62, facecolor=PRIMARY, alpha=0.30, edgecolor=PRIMARY, lw=1.0))
    for ang, txt in ((0, "N"), (180, "N"), (90, "S"), (270, "S")):
        ax1.text(0.60 * np.cos(np.deg2rad(ang)), 0.60 * np.sin(np.deg2rad(ang)), txt,
                 ha="center", va="center", fontsize=10, color="#333333")
    # 定子 6 槽：A Z B X C Y
    for ang, lab, c in ((0, "A", PRIMARY), (60, "Z", SECONDARY), (120, "B", PRIMARY),
                        (180, "X", SECONDARY), (240, "C", PRIMARY), (300, "Y", SECONDARY)):
        ax1.plot([1.58 * np.cos(np.deg2rad(ang))], [1.58 * np.sin(np.deg2rad(ang))], "o",
                 color=c, ms=5)
        ax1.text(2.02 * np.cos(np.deg2rad(ang)), 2.02 * np.sin(np.deg2rad(ang)), lab,
                 ha="center", va="center", fontsize=9.5, color=c)
    ax1.annotate("", xy=(1.2 * np.cos(np.deg2rad(35)), 1.2 * np.sin(np.deg2rad(35))),
                 xytext=(1.2 * np.cos(np.deg2rad(145)), 1.2 * np.sin(np.deg2rad(145))),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.8, connectionstyle="arc3,rad=-0.3"))
    ax1.text(0, 2.36, "定子：三相绕组 A-X、B-Y、C-Z，空间互差 $120^\\circ$",
             ha="center", fontsize=8.8, color=PRIMARY)
    ax1.text(0, -2.40, "转子：直流励磁，由原动机拖动；$p$=2 时 $n$=1500 r/min",
             ha="center", fontsize=8.8, color="#333333")
    ax1.set_xlim(-2.65, 2.65)
    ax1.set_ylim(-2.65, 2.65)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("同步发电机剖面（$p$=2）", fontsize=10)

    th = np.linspace(0, 360, 721)
    for k, (c, name) in enumerate(((PRIMARY, "A"), (SECONDARY, "B"), (ACCENT, "C"))):
        ax2.plot(th, np.sin(np.deg2rad(th - 120 * k)), color=c, lw=1.8)
        ax2.text(90 + 120 * k, 1.08, "$e_%s$" % name, ha="center", fontsize=9.5, color=c)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(-1.55, 1.3)
    ax2.set_xticks([0, 90, 180, 270, 360])
    ax2.set_xlabel("电角度 $\\omega t$ (°)")
    ax2.set_ylabel("感应电动势（标幺）")
    ax2.grid(True, ls="--")
    ax2.set_title("三相电动势互差 $120^\\circ$", fontsize=10)
    ax2.text(180, -1.42, "$E_0=4.44fNk_w\\Phi$；$f=pn/60=2\\times1500/60=50$ Hz",
             ha="center", fontsize=8.6, color="#333333")
    return save(fig, "6.4", "6-4-sync-machine", output_dir)


def _slip_concept(output_dir: Path | None) -> Path:
    """左：旋转磁场 n_s 与转子 n 的转速差；右：转子频率 f_r = s f（4 极 50 Hz）。"""
    from matplotlib.patches import Circle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    ax1.add_patch(Circle((0, 0), 1.5, fill=False, ec=PRIMARY, lw=2.0))
    ax1.add_patch(Circle((0, 0), 0.95, fill=False, ec=SECONDARY, lw=2.0))
    ax1.text(0, 1.80, "定子旋转磁场 $n_s$=1500 r/min", ha="center", fontsize=8.8, color=PRIMARY)
    ax1.text(0, -1.86, "转子 $n$=1440 r/min", ha="center", fontsize=8.8, color=SECONDARY)
    ax1.annotate("", xy=(1.25 * np.cos(np.deg2rad(40)), 1.25 * np.sin(np.deg2rad(40))),
                 xytext=(1.25 * np.cos(np.deg2rad(140)), 1.25 * np.sin(np.deg2rad(140))),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8, connectionstyle="arc3,rad=-0.25"))
    ax1.annotate("", xy=(0.72 * np.cos(np.deg2rad(40)), 0.72 * np.sin(np.deg2rad(40))),
                 xytext=(0.72 * np.cos(np.deg2rad(140)), 0.72 * np.sin(np.deg2rad(140))),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8, connectionstyle="arc3,rad=-0.25"))
    ax1.text(0, 0.0, "转差\n$n_s-n$", ha="center", va="center", fontsize=9, color="#333333")
    ax1.text(0, -2.42, "$s=\\frac{n_s-n}{n_s}=\\frac{60}{1500}=0.04$（4%）", ha="center", fontsize=9.5)
    ax1.set_xlim(-1.9, 1.9)
    ax1.set_ylim(-2.78, 2.12)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("转差：转子总比旋转磁场慢一点", fontsize=10)

    s = np.linspace(0, 1, 200)
    ax2.plot(s, 50 * s, color=PRIMARY, lw=1.8)
    for sv, col, off, ha in ((0.04, SECONDARY, (14, -20), "left"), (1.0, ACCENT, (-10, 10), "right")):
        ax2.plot([sv], [50 * sv], "o", color=col, ms=6)
        ax2.annotate("$s$=%.2f\n$f_r$=%.0f Hz" % (sv, 50 * sv), xy=(sv, 50 * sv), xytext=off,
                     textcoords="offset points", fontsize=8.3, color=col, ha=ha)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_xlim(-0.02, 1.08)
    ax2.set_ylim(-6, 62)
    ax2.set_xlabel("转差率 $s$")
    ax2.set_ylabel("转子频率 $f_r$ (Hz)")
    ax2.grid(True, ls="--")
    ax2.set_title("$f_r=sf$：启动瞬间等于电网频率", fontsize=10)
    return save(fig, "6.4", "6-4-slip", output_dir)


def _torque_slip(output_dir: Path | None) -> Path:
    """左：转矩-转差率曲线（s_m=0.15）；右：降压启动时启动转矩按电压平方下降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    s = np.linspace(0.001, 1.0, 600)
    sm = 0.15
    T = 2.0 / (s / sm + sm / s)
    ax1.plot(s, T, color=PRIMARY, lw=2.0)
    ax1.fill_between(s, 0, T, where=(s <= sm), color=ACCENT, alpha=0.12)
    ax1.fill_between(s, 0, T, where=(s >= sm), color=SECONDARY, alpha=0.10)
    ax1.axvline(sm, color=GREY, ls="--", lw=1.0)
    points = [
        (sm, 1.0, "$s_{max}$=0.15\n$T_{max}$=1.0", (12, 2)),
        (0.04, 2.0 / (0.04 / sm + sm / 0.04), "额定 $s$=0.04\n$T$=0.50", (14, 14)),
        (1.0, 2.0 / (1 / sm + sm), "启动 $s$=1\n$T$=0.29", (-6, -26)),
    ]
    for x, y, lab, off in points:
        ax1.plot([x], [y], "o", color=ORANGE, ms=5)
        ax1.annotate(lab, xy=(x, y), xytext=off, textcoords="offset points", fontsize=8.0,
                     color="#333333", ha="right" if off[0] < 0 else "left")
    ax1.text(0.10, 0.16, "稳定区", fontsize=8.8, color=ACCENT, ha="center")
    ax1.text(0.62, 0.58, "不稳定区\n负载增大反而减速堵转", fontsize=8.2, color=SECONDARY, ha="center")
    ax1.set_xlim(0, 1.05)
    ax1.set_ylim(0, 1.25)
    ax1.set_xlabel("转差率 $s$")
    ax1.set_ylabel("$T/T_{max}$")
    ax1.grid(True, ls="--")
    ax1.set_title("异步电机转矩：$T\\propto\\frac{2}{s/s_m+s_m/s}$", fontsize=9.5)

    for u, c in ((1.0, PRIMARY), (0.8, SKY), (0.5, SECONDARY)):
        ax2.plot(s, u ** 2 * T, color=c, lw=1.8,
                 label="$U$=%.1f $U_N$：启动转矩 %.2f" % (u, u ** 2 * 2.0 / (1 / sm + sm)))
    ax2.set_xlim(0, 1.05)
    ax2.set_ylim(0, 1.18)
    ax2.set_xlabel("转差率 $s$")
    ax2.set_ylabel("$T/T_{max}$")
    ax2.legend(loc="upper right", fontsize=7.4, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("降压启动：$T\\propto U^2$，启动转矩按平方缩水", fontsize=9.5)
    return save(fig, "6.4", "6-4-torque-slip", output_dir)


def _vf_foc(output_dir: Path | None) -> Path:
    """左：V/f 控制（恒磁通区 + 弱磁区）；右：矢量控制把定子电流拆成励磁与转矩两路。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.0, 1.5])
    f = np.linspace(2, 100, 500)
    u = np.minimum(f / 50.0, 1.0)
    flux = np.where(f <= 50, 1.0, 50.0 / f)
    ax1.plot(f, u, color=PRIMARY, lw=1.9, label="电压 $U$（标幺）")
    ax1.plot(f, flux, color=ACCENT, lw=1.9, ls="--", label="磁通 $\\Phi\\propto U/f$")
    ax1.axvline(50, color=GREY, ls=":", lw=1.0)
    ax1.text(50, 1.12, "额定频率 50 Hz", ha="center", fontsize=8.3, color="#555555")
    ax1.annotate("恒磁通区：$U/f$ = 常数", xy=(26, 0.52), xytext=(6, 0.16), fontsize=8.3,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(74, 0.28, "弱磁区\n$U$ 封顶，$\\Phi$ 下降", ha="center", fontsize=8.3, color=SECONDARY)
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 1.26)
    ax1.set_xlabel("频率 $f$ (Hz)")
    ax1.set_ylabel("标幺值")
    ax1.legend(loc="upper left", fontsize=7.6, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("V/f 控制：先保磁通，超过基速再弱磁", fontsize=9.5)

    ax2.axis("off")
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0.0, 4.15)

    def box(x, y, w, h, text, ec=PRIMARY, fc="#EAF2F8", fs=8.0):
        ax2.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.06",
                                     facecolor=fc, edgecolor=ec, lw=1.4))
        ax2.text(x, y, text, ha="center", va="center", fontsize=fs)

    box(0.95, 2.5, 1.5, 0.8, "三相电流\n$i_s$", ec="#333333", fc="#F4F4F4")
    box(3.1, 2.5, 1.9, 0.8, "坐标变换\nabc $\\to$ dq")
    box(5.4, 3.4, 1.8, 0.7, "$i_d$：励磁分量", ec=ACCENT, fc="#E8F5EE")
    box(5.4, 1.6, 1.8, 0.7, "$i_q$：转矩分量", ec=SECONDARY, fc="#FBEEE8")
    box(7.7, 3.4, 1.6, 0.7, "PI $\\to u_d$", ec=ACCENT, fc="#E8F5EE")
    box(7.7, 1.6, 1.6, 0.7, "PI $\\to u_q$", ec=SECONDARY, fc="#FBEEE8")
    box(9.95, 2.5, 1.8, 0.8, "反变换 +\nSVPWM 逆变器")
    box(11.65, 2.5, 0.62, 0.8, "电机", ec="#333333", fc="#F4F4F4", fs=7.2)
    box(3.1, 0.85, 2.7, 0.52, "转子位置 $\\theta$（编码器/观测器）", ec=GREY, fc="#F4F4F4", fs=7.4)

    def arr(x0, y0, x1, y1):
        ax2.annotate("", xy=(x1, y1), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))

    arr(1.72, 2.5, 2.10, 2.5)
    arr(4.08, 2.5, 4.45, 3.4)
    arr(4.08, 2.5, 4.45, 1.6)
    arr(6.32, 3.4, 6.86, 3.4)
    arr(6.32, 1.6, 6.86, 1.6)
    arr(8.52, 3.4, 9.0, 2.62)
    arr(8.52, 1.6, 9.0, 2.38)
    arr(10.87, 2.5, 11.30, 2.5)
    arr(3.1, 1.13, 3.1, 2.08)
    ax2.text(6.0, 0.25, "d 轴电流管磁通、q 轴电流管转矩，两路 PI 各自独立，像直流电机一样解耦",
             ha="center", fontsize=8.0, color="#333333")
    ax2.set_title("矢量控制（FOC）：把定子电流拆成两路", fontsize=9.5)
    return save(fig, "6.4", "6-4-vf-foc", output_dir)


def _line_pi(output_dir: Path | None) -> Path:
    """左：中等长度线路的 pi 型等效电路；右：按长度选模型与四个参数来源。"""
    import schemdraw.elements as elm
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.15, 1.05])

    def pi(d):
        d += elm.Dot().at((0.6, 2.6))
        d += elm.Resistor().right().at((0.6, 2.6)).to((2.0, 2.6)).label("$R$", loc="top", color=PRIMARY)
        d += elm.Inductor().right().at((2.0, 2.6)).to((3.4, 2.6)).label("$jX$", loc="top", color=PRIMARY)
        d += elm.Dot().at((3.4, 2.6))
        d += elm.Capacitor().down().at((0.6, 2.6)).to((0.6, 0.9))
        d += elm.Capacitor().down().at((3.4, 2.6)).to((3.4, 0.9))
        d += elm.Line().at((0.6, 0.9)).to((3.4, 0.9))
        d += elm.Ground().at((2.0, 0.9))

    circuit(ax1, pi)
    ax1.set_ylim(0.0, ax1.get_ylim()[1])
    ax1.text(0.6, 3.35, "送端", ha="center", fontsize=9)
    ax1.text(3.4, 3.35, "受端", ha="center", fontsize=9)
    ax1.text(0.18, 1.75, "$C/2$", ha="right", fontsize=9, color=SECONDARY, va="center")
    ax1.text(3.82, 1.75, "$C/2$", ha="left", fontsize=9, color=SECONDARY, va="center")
    ax1.text(2.0, 0.12, "短线路(<100 km)忽略 $C$；长线路(>300 km)用分布参数",
             ha="center", fontsize=8.0, color="#555555")
    ax1.set_title("中等长度线路：pi 型等效", fontsize=10)

    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    rows = [
        ("短线路", "长度 < 100 km", "只留串联 $R+jX$，忽略电容", ACCENT),
        ("中等线路", "100 ~ 300 km", "pi 型：$R+jX$ + 两端 $C/2$", PRIMARY),
        ("长线路", "> 300 km", "分布参数（均匀分布的 $R,L,C$）", SECONDARY),
    ]
    for i, (name, rng, model, c) in enumerate(rows):
        y = 6.6 - i * 1.75
        ax2.add_patch(Rectangle((0.2, y - 0.58), 9.6, 1.15, facecolor="#F7F9FB", edgecolor=c, lw=1.4))
        ax2.text(0.45, y, name, fontsize=9.2, color=c, va="center")
        ax2.text(2.3, y, rng, fontsize=8.6, va="center", color="#333333")
        ax2.text(5.0, y, model, fontsize=8.6, va="center", color="#333333")
    ax2.text(0.2, 1.35, "参数来源：$R$ 材料/截面/温度；$L$ 几何与相间距；", fontsize=8.2, color="#333333")
    ax2.text(0.2, 0.78, "$C$ 导线高度与分裂导线；$G$ 漏电与电晕。", fontsize=8.2, color="#333333")
    ax2.set_title("按长度选模型，按物理选参数", fontsize=10)
    return save(fig, "6.4", "6-4-line-pi", output_dir)


def _power_flow(output_dir: Path | None) -> Path:
    """左：平衡/PV/PQ 三类节点；右：牛顿-拉夫逊法的平方收敛。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0.2, 4.0)
    ax1.axis("off")
    ys = 2.3
    ax1.plot([0.8, 11.2], [ys, ys], color="#333333", lw=1.8)
    buses = [
        (2.0, "平衡节点", "已知 $V,\\theta$", "发电机 + 负荷", PRIMARY),
        (6.0, "PV 节点", "已知 $P,V$", "发电机（调无功）", ACCENT),
        (10.0, "PQ 节点", "已知 $P,Q$", "负荷 / 变电站", SECONDARY),
    ]
    for x, name, known, what, c in buses:
        ax1.plot([x], [ys], "o", color=c, ms=9)
        ax1.plot([x, x], [ys, ys + 0.45], color=c, lw=1.4)
        ax1.text(x, ys + 0.58, name, ha="center", fontsize=9.5, color=c)
        ax1.text(x, ys + 1.05, known, ha="center", fontsize=8.6, color="#333333")
        ax1.text(x, ys - 0.5, what, ha="center", va="top", fontsize=8.2, color="#555555")
    ax1.text(6.0, 0.45, "已知一部分量，解出每个节点的 $V$、$\\theta$ 与支路功率",
             ha="center", fontsize=8.4, color="#333333")
    ax1.set_title("三类节点：已知什么决定怎么解", fontsize=10)

    it = np.arange(0, 4)
    mis = np.array([0.31, 0.024, 1.6e-4, 1e-8])
    ax2.semilogy(it, mis, "o-", color=PRIMARY, lw=1.8)
    ax2.annotate("0.31", xy=(0, 0.31), xytext=(0, 10), textcoords="offset points",
                 ha="center", fontsize=8, color="#333333")
    for i in range(1, 4):
        ax2.annotate("%.1e" % mis[i], xy=(i, mis[i]), xytext=(8, 2), textcoords="offset points",
                     ha="left", fontsize=8, color="#333333")
    ax2.set_xlim(-0.3, 3.6)
    ax2.set_ylim(1e-9, 1.0)
    ax2.set_yticks([1e-8, 1e-5, 1e-3, 0.1, 0.5])
    ax2.set_yticklabels(["1e-8", "1e-5", "1e-3", "0.1", "0.5"])
    ax2.set_xticks(it)
    ax2.set_xlabel("迭代次数")
    ax2.set_ylabel("最大功率不平衡量（标幺）")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("牛顿-拉夫逊法：误差逐次平方缩小", fontsize=10)
    return save(fig, "6.4", "6-4-powerflow", output_dir)


def _short_circuit(output_dir: Path | None) -> Path:
    """左：短路电流 = 周期分量 + 衰减直流分量；右：等面积法则判暂态稳定。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    t = np.linspace(0, 0.2, 1200)
    w = 2 * np.pi * 50
    tau = 0.045
    i_dc = np.exp(-t / tau)
    i_ac = -np.cos(w * t)
    i = i_dc + i_ac
    ax1.plot(t, i_dc, color=GREY, ls="--", lw=1.2, label="衰减直流分量 $e^{-t/\\tau}$")
    ax1.plot(t, i_ac, color=PRIMARY, lw=1.2, ls=":", label="周期分量 $-\\cos\\omega t$")
    ax1.plot(t, i, color=SECONDARY, lw=2.0, label="总短路电流 $i$")
    ip = int(np.argmax(i))
    ax1.plot([t[ip]], [i[ip]], "o", color=SECONDARY, ms=6)
    ax1.annotate("冲击电流约 1.8 倍幅值", xy=(t[ip], i[ip]), xytext=(0.075, 1.62),
                 fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.axhline(0, color="#333333", lw=0.8)
    ax1.set_xlim(0, 0.2)
    ax1.set_ylim(-2.45, 2.05)
    ax1.set_xlabel("时间 (s)")
    ax1.set_ylabel("电流（标幺，稳态幅值为 1）")
    ax1.legend(loc="lower center", ncol=3, fontsize=7.0, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("短路电流：交流分量 + 衰减直流分量", fontsize=9.5)

    Pm, E_pre, E_flt, E_post = 0.8, 1.6, 0.4, 1.2
    deg = np.linspace(0, 180, 1801)
    d = np.deg2rad(deg)
    d0 = np.arcsin(Pm / E_pre)
    dc = np.deg2rad(60.0)
    a_acc = Pm * (dc - d0) - E_flt * (np.cos(d0) - np.cos(dc))
    mask = d > dc
    a_dec = E_post * (np.cos(dc) - np.cos(d[mask])) - Pm * (d[mask] - dc)
    dmax = d[mask][int(np.argmax(a_dec >= a_acc))]
    ax2.plot(deg, E_pre * np.sin(d), color=GREY, lw=1.3, label="故障前 $1.6\\sin\\delta$")
    mf = (d >= d0) & (d <= dc)
    ax2.plot(deg[mf], E_flt * np.sin(d[mf]), color=SECONDARY, lw=1.8, ls="--",
             label="故障中 $0.4\\sin\\delta$")
    mp = d >= dc
    ax2.plot(deg[mp], E_post * np.sin(d[mp]), color=PRIMARY, lw=1.8, label="故障后 $1.2\\sin\\delta$")
    ax2.axhline(Pm, color=ORANGE, lw=1.4)
    ax2.text(4, Pm + 0.06, "机械功率 $P_m$=0.8", ha="left", fontsize=8.2, color=ORANGE)
    ax2.fill_between(deg[mf], E_flt * np.sin(d[mf]), Pm, color=SECONDARY, alpha=0.18)
    md = (d >= dc) & (d <= dmax)
    ax2.fill_between(deg[md], Pm, E_post * np.sin(d[md]), color=ACCENT, alpha=0.20)
    ax2.text(45, 0.52, "$A_{acc}$", fontsize=9.5, color=SECONDARY, ha="center")
    ax2.text(72, 0.66, "$A_{dec}$", fontsize=9.5, color=ACCENT, ha="center")
    for ang, lab in ((d0, "$\\delta_0$"), (dc, "$\\delta_c$"), (dmax, "$\\delta_{max}$")):
        ax2.axvline(np.rad2deg(ang), color=GREY, ls=":", lw=1.0)
        ax2.text(np.rad2deg(ang) + 2, 0.06, lab, fontsize=8.3, color="#333333")
    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 2.15)
    ax2.set_xticks([0, 30, 60, 90, 120, 150, 180])
    ax2.set_xlabel("功角 $\\delta$ (°)")
    ax2.set_ylabel("功率（标幺）")
    ax2.legend(loc="upper right", fontsize=7.0, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("暂态稳定：$A_{dec}\\geq A_{acc}$ 才能拉回同步", fontsize=9.5)
    return save(fig, "6.4", "6-4-short-circuit", output_dir)


def _protection(output_dir: Path | None) -> Path:
    """左：保护分区与 CT 配置；右：差动保护（正常运行差流为 0，区内故障差流大）。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6, width_ratios=[1.5, 1.0])
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0.2, 4.5)
    ax1.axis("off")
    y = 2.7
    ax1.plot([0.4, 11.6], [y, y], color="#333333", lw=1.8)
    ax1.add_patch(Circle((0.7, y), 0.38, fill=False, ec=PRIMARY, lw=1.8))
    ax1.text(0.7, y, "G", ha="center", va="center", fontsize=11, color=PRIMARY)
    for bx in (2.4, 6.2, 9.6):
        ax1.add_patch(Rectangle((bx - 0.1, y - 0.5), 0.2, 1.0, facecolor="#333333"))
    for cx in (1.4, 2.1, 3.0, 6.7, 8.0):
        ax1.add_patch(Circle((cx, y), 0.15, fill=True, facecolor="#FFFFFF", edgecolor=PRIMARY, lw=1.4))
        ax1.text(cx, y + 0.32, "CT", ha="center", fontsize=6.8, color=PRIMARY)
    ax1.plot([1.4, 2.1], [y + 0.85, y + 0.85], color=ACCENT, lw=3.0)
    ax1.text(1.75, y + 1.05, "差动保护", ha="center", fontsize=8.4, color=ACCENT)
    ax1.plot([3.0, 5.8], [y - 0.95, y - 0.95], color=SECONDARY, lw=3.0)
    ax1.text(4.4, y - 1.35, "距离保护 I 段：测 $Z=U/I$，覆盖线路 80%", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.plot([6.7, 9.6], [y + 0.85, y + 0.85], color=ORANGE, lw=3.0)
    ax1.text(8.15, y + 1.05, "零序 / 过流保护（后备）", ha="center", fontsize=8.4, color=ORANGE)
    ax1.plot([5.4], [y], "x", color=SECONDARY, ms=10, mew=2.4)
    ax1.text(5.4, y + 0.38, "区内故障", ha="center", fontsize=8.0, color=SECONDARY)
    ax1.text(6.0, 0.55, "四要素：可靠性、选择性、速动性、灵敏性；自动重合闸：跳闸后延时重合一次",
             ha="center", fontsize=8.4, color="#333333")
    ax1.set_title("保护分区：每段设备各管一段", fontsize=10)

    x = np.arange(3)
    wd = 0.36
    normal = [1.0, -1.0, 0.0]
    fault = [1.0, -0.1, 1.1]
    ax2.bar(x - wd / 2, normal, width=wd, color=PRIMARY, alpha=0.75, label="正常运行")
    ax2.bar(x + wd / 2, fault, width=wd, color=SECONDARY, alpha=0.75, label="区内故障")
    ax2.axhline(0, color="#333333", lw=0.8)
    ax2.axhline(0.2, color=ORANGE, ls="--", lw=1.2)
    ax2.text(2.55, 0.28, "阈值\n0.2", fontsize=7.8, color=ORANGE)
    ax2.set_xticks(x, ["$I_1$ 送端", "$I_2$ 受端", "$I_1+I_2$ 差流"])
    ax2.set_ylabel("电流（标幺）")
    ax2.set_xlim(-0.55, 2.95)
    ax2.set_ylim(-1.4, 1.55)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=False)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("差动保护：区内故障才有差流", fontsize=10)
    return save(fig, "6.4", "6-4-protection", output_dir)


def _dg_grid(output_dir: Path | None) -> Path:
    """分布式光伏/风电并网：逆变器 + 锁相环 + 孤岛检测 + 低电压穿越。"""
    nodes = [
        ("pv", "光伏阵列\nMPPT", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("wind", "风机", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("dc", "直流母线", None),
        ("inv", "并网逆变器\n电流环 + SVPWM", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("lcl", "LCL 滤波器", None),
        ("pcc", "并网点 PCC\n孤岛检测 / 低电压穿越", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("grid", "电网", {"fillcolor": "#F4F4F4", "color": GREY}),
        ("pll", "锁相环 PLL\n跟踪电网相位", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("prot", "保护：过/欠压、过/欠频", {"fillcolor": "#FBEEE8", "color": SECONDARY}),
    ]
    edges = [
        ("pv", "dc"),
        ("wind", "dc"),
        ("dc", "inv"),
        ("inv", "lcl"),
        ("lcl", "pcc"),
        ("pcc", "grid"),
        ("pcc", "pll", "电压采样"),
        ("pll", "inv", "相位同步"),
        ("pcc", "prot"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.5", "nodesep": "0.32",
            "label": "逆变器并网要满足：电流受控、相位锁住电网、能识别孤岛、电压跌落时按低电压穿越撑住",
            "labelloc": "b", "fontsize": "11",
        },
    )
    return save_dot(dot, "6.4", "6-4-dg-grid", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _power_and_per_unit(output_dir),
        _sync_phasor_and_angle(output_dir),
        _grid_levels(output_dir),
        _three_phase_power(output_dir),
        _pf_compensation(output_dir),
        _line_current_example(output_dir),
        _ideal_transformer(output_dir),
        _xfmr_t_equiv(output_dir),
        _xfmr_groups(output_dir),
        _sync_machine(output_dir),
        _slip_concept(output_dir),
        _torque_slip(output_dir),
        _vf_foc(output_dir),
        _line_pi(output_dir),
        _power_flow(output_dir),
        _short_circuit(output_dir),
        _protection(output_dir),
        _dg_grid(output_dir),
    ]
