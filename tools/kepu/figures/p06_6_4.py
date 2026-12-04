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


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _power_and_per_unit(output_dir),
        _sync_phasor_and_angle(output_dir),
    ]
