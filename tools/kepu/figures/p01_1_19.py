"""1.19 电动机与发电机：安培力、换向器与能量转换。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.19"]


def _force_panel(ax):
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 垂直纸面向里的磁场
    for x in np.arange(0.8, 7.6, 1.2):
        for y in np.arange(1.2, 7.2, 1.2):
            ax.plot([x - 0.12, x + 0.12], [y - 0.12, y + 0.12], color=OKABE_ITO["grey"], lw=1.0)
            ax.plot([x - 0.12, x + 0.12], [y + 0.12, y - 0.12], color=OKABE_ITO["grey"], lw=1.0)

    ax.plot([1.2, 6.6], [4.0, 4.0], color=PRIMARY, lw=4.0, solid_capstyle="round")
    ax.annotate("", xy=(6.0, 4.0), xytext=(3.6, 4.0),
                arrowprops=dict(arrowstyle="-|>", color="white", lw=2.2))
    ax.text(4.8, 4.45, "电流 $I$", ha="center", color=PRIMARY, fontsize=11,
            bbox=dict(facecolor="white", edgecolor="none"))
    ax.add_patch(FancyArrowPatch((4.0, 4.25), (4.0, 6.6), arrowstyle="-|>",
                                 mutation_scale=16, color=SECONDARY, lw=2.6))
    ax.text(4.35, 5.7, "安培力 $F=BIL$", color=SECONDARY, fontsize=11,
            bbox=dict(facecolor="white", edgecolor="none"))
    ax.text(0.6, 0.35, "磁场 $B$ 垂直纸面向里（×）", color=OKABE_ITO["grey"], fontsize=9)
    ax.set_title("通电导体受力：电流、磁场、力两两垂直", fontsize=11, pad=8)


def _commutator_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    # 定子磁极
    ax.add_patch(Rectangle((0.5, 4.2), 1.3, 3.0, facecolor=SECONDARY, edgecolor="black"))
    ax.add_patch(Rectangle((8.2, 4.2), 1.3, 3.0, facecolor=PRIMARY, edgecolor="black"))
    ax.text(1.15, 5.7, "N", ha="center", va="center", color="white", fontsize=13)
    ax.text(8.85, 5.7, "S", ha="center", va="center", color="white", fontsize=13)

    # 转子线圈
    ax.add_patch(Rectangle((3.2, 4.4), 3.6, 2.6, fill=False, edgecolor=ACCENT, lw=3.0))
    ax.add_patch(Arc((5.0, 5.7), 4.6, 3.6, theta1=25, theta2=155, color=OKABE_ITO["orange"], lw=1.6))
    ax.text(5.0, 7.75, "线圈在磁场中转动", ha="center", color=OKABE_ITO["orange"], fontsize=9)

    # 转轴
    ax.plot([5.0, 5.0], [3.3, 4.4], color="black", lw=2.5)

    # 换向器：两个半环
    ax.add_patch(Arc((5.0, 2.7), 1.9, 1.9, theta1=20, theta2=160, color=OKABE_ITO["orange"], lw=6))
    ax.add_patch(Arc((5.0, 2.7), 1.9, 1.9, theta1=200, theta2=340, color=OKABE_ITO["orange"], lw=6))
    ax.text(7.2, 2.7, "换向器\n（两个半环）", ha="left", va="center",
            color=OKABE_ITO["orange"], fontsize=9)

    # 电刷
    ax.add_patch(Rectangle((3.65, 2.55), 0.42, 0.3, facecolor="black"))
    ax.add_patch(Rectangle((5.93, 2.55), 0.42, 0.3, facecolor="black"))
    ax.text(2.9, 2.95, "电刷", ha="center", color="black", fontsize=9)

    # 外部直流电源
    ax.plot([3.86, 3.86], [1.6, 2.55], color="black", lw=1.6)
    ax.plot([6.14, 6.14], [1.6, 2.55], color="black", lw=1.6)
    ax.plot([3.86, 4.55], [1.6, 1.6], color="black", lw=1.6)
    ax.plot([5.45, 6.14], [1.6, 1.6], color="black", lw=1.6)
    ax.plot([4.55, 4.55], [1.35, 1.85], color="black", lw=2.2)
    ax.plot([5.45, 5.45], [1.5, 1.7], color="black", lw=3.4)
    ax.text(5.0, 1.05, "直流电源", ha="center", fontsize=9)
    ax.text(5.0, 0.55, "每过一次中性面，电流反向，力矩方向不变",
            ha="center", color=ACCENT, fontsize=9)
    ax.set_title("换向器：让线圈电流周期反向", fontsize=11, pad=8)


def _lorentz_commutator(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.6))
    _force_panel(ax1)
    _commutator_panel(ax2)
    fig.tight_layout()
    return save_svg(fig, "1.19", "lorentz-commutator", output_dir)


def _energy_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, w, h, text, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=color, lw=2.0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=11, color=color)

    box(0.4, 3.7, 3.2, 1.2, "电源输入\n$P_{in}=UI_a$", PRIMARY)
    box(6.3, 3.7, 3.2, 1.2, "机械输出\n$P_{em}=E_bI_a$", ACCENT)
    box(0.7, 1.1, 3.0, 1.0, "电枢铜损 $I_a^2R_a$", SECONDARY)

    ax.add_patch(FancyArrowPatch((3.7, 4.3), (6.2, 4.3), arrowstyle="-|>",
                                 mutation_scale=18, color=ACCENT, lw=2.4))
    ax.add_patch(FancyArrowPatch((2.2, 3.6), (2.2, 2.2), arrowstyle="-|>",
                                 mutation_scale=16, color=SECONDARY, lw=2.0))
    ax.text(2.4, 2.9, "发热", color=SECONDARY, fontsize=10)
    ax.text(5.0, 0.35, "$U=E_b+I_aR_a$：反电动势越大，同样的电压下电流越小",
            ha="center", fontsize=10, color=OKABE_ITO["black"])
    ax.set_title("电动机的能量去向：电功率拆成机械功率与铜损", fontsize=12, pad=6)
    fig.tight_layout()
    return save_svg(fig, "1.19", "motor-energy", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.19）：换向、调速、反电动势与六步换向
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, heatmap, panel_grid, point, save  # noqa: E402


def _force_angle(output_dir: Path | None) -> Path:
    """安培力 F=BIL sinθ：夹角 0° 时为零、90° 时最大。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)

    ax1.set_xlim(-0.4, 3.1)
    ax1.set_ylim(-1.0, 1.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.annotate("", xy=(2.8, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=GREY, lw=2.2))
    ax1.text(2.8, -0.32, "磁场 $B$", ha="right", color=GREY, fontsize=9)
    th = np.deg2rad(55)
    ax1.annotate("", xy=(1.9 * np.cos(th), 1.9 * np.sin(th)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.4))
    ax1.text(1.45 * np.cos(th) + 0.12, 1.45 * np.sin(th) + 0.12, "电流 $I$",
             color=PRIMARY, fontsize=10)
    ax1.add_patch(Arc((0, 0), 1.0, 1.0, theta1=0, theta2=55, color=OKABE_ITO["black"], lw=1.0))
    ax1.text(0.72, 0.24, "$\\theta$", fontsize=11)
    ax1.text(0.0, -0.75, "安培力垂直 $I$ 与 $B$ 所在平面，大小 $F=BIL\\sin\\theta$",
             ha="left", fontsize=8.5, color="#333333")
    ax1.set_title("电流与磁场的夹角 $\\theta$", fontsize=10)

    deg = np.linspace(0, 180, 400)
    ax2.plot(deg, np.sin(np.deg2rad(deg)), color=PRIMARY, lw=2.0)
    for d, txt, off, ha in ((0, "平行：F=0", (6, 10), "left"),
                            (90, "垂直：F=BIL 最大", (0, 14), "center"),
                            (180, "反向平行：F=0", (-70, 10), "left")):
        ax2.plot([d], [np.sin(np.deg2rad(d))], "o", color=SECONDARY, ms=5)
        ax2.annotate(txt, xy=(d, np.sin(np.deg2rad(d))), xytext=off, textcoords="offset points",
                     fontsize=8.5, color=SECONDARY, ha=ha)
    ax2.set_xlim(0, 180)
    ax2.set_ylim(-0.1, 1.28)
    ax2.set_xticks([0, 45, 90, 135, 180])
    ax2.set_xlabel("夹角 $\\theta$ (°)")
    ax2.set_ylabel("$F/(BIL)$")
    ax2.grid(True, ls="--")
    ax2.set_title("安培力按正弦规律随夹角变化", fontsize=10)
    return save(fig, "1.19", "ampere-force-angle", output_dir)


def _left_hand_rule(output_dir: Path | None) -> Path:
    """左手定则：手心迎磁场、四指指电流、拇指指安培力。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=6.0, height=4.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0.9, 8.1)
    ax.set_aspect("equal")
    ax.axis("off")
    skin = "#F6E3C5"
    edge = "#8A6D3B"
    ax.add_patch(FancyBboxPatch((3.2, 2.6), 2.6, 2.4, boxstyle="round,pad=0.04,rounding_size=0.16",
                                facecolor=skin, edgecolor=edge, lw=1.4))
    for y in (2.85, 3.4, 3.95, 4.5):
        ax.add_patch(FancyBboxPatch((5.75, y), 1.85, 0.42, boxstyle="round,pad=0.03,rounding_size=0.16",
                                    facecolor=skin, edgecolor=edge, lw=1.4))
    ax.add_patch(FancyBboxPatch((3.2, 4.95), 0.52, 1.8, boxstyle="round,pad=0.03,rounding_size=0.16",
                                facecolor=skin, edgecolor=edge, lw=1.4))
    for x in (3.75, 4.45, 5.15):
        for y in (3.1, 3.9, 4.7):
            ax.plot([x - 0.1, x + 0.1], [y - 0.1, y + 0.1], color=GREY, lw=1.2)
            ax.plot([x - 0.1, x + 0.1], [y + 0.1, y - 0.1], color=GREY, lw=1.2)
    ax.text(4.5, 2.05, "磁场 $B$ 穿入手心（垂直纸面向里）", ha="center", fontsize=9, color="#555555")
    ax.annotate("", xy=(8.35, 5.35), xytext=(5.9, 5.35),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.4))
    ax.text(7.1, 5.72, "四指：电流 $I$", ha="center", fontsize=10, color=PRIMARY)
    ax.annotate("", xy=(3.46, 7.35), xytext=(3.46, 5.1),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.4))
    ax.text(3.85, 7.15, "拇指：安培力 $F$", ha="left", fontsize=10, color=SECONDARY)
    ax.set_title("左手定则：手心迎着磁场，四指指电流，拇指指安培力", fontsize=10)
    return save(fig, "1.19", "left-hand-rule", output_dir)


def _commutator_four(output_dir: Path | None) -> Path:
    """线圈每转 90° 一格：中性面换向，力矩方向始终顺时针。"""
    from matplotlib.patches import Circle

    fig, axes = panel_grid(4, ncols=2, width=4.0, height=3.0)
    steps = [
        (90.0, False, "0° 中性面：换向瞬间，力矩为 0"),
        (0.0, False, "90°：ab 电流向里，力矩最大"),
        (-90.0, True, "180° 中性面：ab 电流反向，力矩为 0"),
        (180.0, True, "270°：ab 电流向外，力矩最大"),
    ]

    def symbol(x, y, out):
        ax.add_patch(Circle((x, y), 0.17, facecolor="white", edgecolor="#333333", lw=1.5, zorder=5))
        if out:
            ax.plot([x], [y], "o", color=PRIMARY, ms=4, zorder=6)
        else:
            ax.plot([x - 0.09, x + 0.09], [y - 0.09, y + 0.09], color=SECONDARY, lw=1.5, zorder=6)
            ax.plot([x - 0.09, x + 0.09], [y + 0.09, y - 0.09], color=SECONDARY, lw=1.5, zorder=6)

    for ax, (ang, ab_out, title) in zip(axes, steps):
        ax.set_xlim(-2.2, 2.2)
        ax.set_ylim(-1.75, 1.75)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Rectangle((-2.15, -0.75), 0.4, 1.5, facecolor=SECONDARY, edgecolor="black"))
        ax.add_patch(Rectangle((1.75, -0.75), 0.4, 1.5, facecolor=PRIMARY, edgecolor="black"))
        ax.text(-1.95, 0, "N", ha="center", va="center", color="white", fontsize=11)
        ax.text(1.95, 0, "S", ha="center", va="center", color="white", fontsize=11)
        ax.annotate("", xy=(1.55, 1.05), xytext=(-1.55, 1.05),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
        ax.text(1.45, 1.18, "$B$", ha="right", fontsize=9, color=GREY)
        ax.axvline(0, color=GREY, ls=":", lw=0.8)
        rad = np.deg2rad(ang)
        p1 = (np.cos(rad), np.sin(rad))
        p2 = (-np.cos(rad), -np.sin(rad))
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=ACCENT, lw=3.0, solid_capstyle="round")
        symbol(p1[0], p1[1], ab_out)
        symbol(p2[0], p2[1], not ab_out)
        ax.text(1.28 * p1[0], 1.28 * p1[1], "ab", ha="center", va="center", fontsize=8.5, color=ACCENT)
        ax.text(1.28 * p2[0], 1.28 * p2[1], "cd", ha="center", va="center", fontsize=8.5, color=ACCENT)
        # 安培力方向：出纸面向上，入纸面向下
        f1 = 0.55 if ab_out else -0.55
        f2 = -f1
        ax.annotate("", xy=(p1[0], p1[1] + f1), xytext=p1,
                    arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.8))
        ax.annotate("", xy=(p2[0], p2[1] + f2), xytext=p2,
                    arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.8))
        # 顺时针力矩方向
        ax.annotate("", xy=(-0.32, -0.42), xytext=(0.32, -0.42),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6,
                                    connectionstyle="arc3,rad=0.9"))
        ax.text(0, -1.45, title, ha="center", fontsize=8.5, color="#333333")

    fig.suptitle("线圈每转 90° 一格：ab 边电流在 180° 反向，力矩始终顺时针", fontsize=11)
    return save(fig, "1.19", "commutator-four-step", output_dir)


def _torque_curve(output_dir: Path | None) -> Path:
    """T=K_T Φ I_a：磁通越大，转矩随电流上升的直线越陡。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    i_a = np.linspace(0, 20, 200)
    for kphi, c, lab in ((0.8, PRIMARY, "$K_T\\Phi=0.8$ N·m/A（磁通强）"),
                         (0.5, ORANGE, "$K_T\\Phi=0.5$ N·m/A"),
                         (0.25, GREY, "$K_T\\Phi=0.25$ N·m/A（弱磁）")):
        ax.plot(i_a, kphi * i_a, color=c, lw=2.0, label=lab)
    for kphi, c in ((0.8, PRIMARY), (0.5, ORANGE), (0.25, GREY)):
        ax.plot([10], [10 * kphi], "o", color=c, ms=5)
    ax.annotate("同样 10 A：磁通越大，转矩越大", xy=(10, 8.0), xytext=(11.5, 14.8), fontsize=9,
                color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 18)
    ax.set_xlabel("电枢电流 $I_a$ (A)")
    ax.set_ylabel("电磁转矩 $T$ (N·m)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("转矩正比于电流和磁通：磁通越大，直线越陡", fontsize=10)
    return save(fig, "1.19", "motor-torque-curve", output_dir)


def _speed_control(output_dir: Path | None) -> Path:
    """直流电机三种调速：调压直线平移、弱磁双曲线上升、串电阻带载下移。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.4, height=3.2)

    u = np.linspace(1, 30, 300)
    ax1.plot(u, (u - 1) / 0.05, color=PRIMARY, lw=2.0)
    ax1.plot([24], [460], "o", color=SECONDARY, ms=6)
    ax1.annotate("U=24 V：460 r/min", xy=(24, 460), xytext=(2.5, 520), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 30)
    ax1.set_ylim(0, 620)
    ax1.set_xlabel("电枢电压 $U$ (V)")
    ax1.set_ylabel("转速 $n$ (r/min)")
    ax1.grid(True, ls="--")
    ax1.set_title("调压：直线上下平移", fontsize=10)

    kphi = np.linspace(0.02, 0.12, 300)
    ax2.plot(kphi, 23 / kphi, color=PRIMARY, lw=2.0)
    for x, y, c, lab, off in ((0.05, 460, SECONDARY, "0.05：460 r/min", (10, 10)),
                              (0.03, 767, ORANGE, "0.03：767 r/min", (4, 18))):
        ax2.plot([x], [y], "o", color=c, ms=5)
        ax2.annotate(lab, xy=(x, y), xytext=off, textcoords="offset points", fontsize=8.5, color=c)
    ax2.set_xlim(0.02, 0.12)
    ax2.set_ylim(0, 1200)
    ax2.set_xlabel("$K_E\\Phi$ (V/(r/min))")
    ax2.set_ylabel("转速 $n$ (r/min)")
    ax2.grid(True, ls="--")
    ax2.set_title("弱磁：磁通越小，转速越高", fontsize=10)

    i_a = np.linspace(0, 8, 200)
    for r, c, lab in ((0.5, PRIMARY, "$R_a$=0.5 Ω"), (1.5, ORANGE, "$R_a$=1.5 Ω"), (3.0, SECONDARY, "$R_a$=3.0 Ω")):
        ax3.plot(i_a, (24 - i_a * r) / 0.05, color=c, lw=2.0, label=lab)
        ax3.plot([2], [(24 - 2 * r) / 0.05], "o", color=c, ms=5)
    ax3.set_xlim(0, 8)
    ax3.set_ylim(0, 520)
    ax3.set_xlabel("电枢电流 $I_a$ (A)")
    ax3.set_ylabel("转速 $n$ (r/min)")
    ax3.grid(True, ls="--")
    ax3.legend(loc="lower left", frameon=False, fontsize=8)
    ax3.set_title("串电阻：带载掉得更多", fontsize=10)
    return save(fig, "1.19", "dc-speed-control", output_dir)


def _generator_basic(output_dir: Path | None) -> Path:
    """换向器输出脉动直流，滑环输出正弦交流。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.0)
    t = np.linspace(0, 2, 800)
    ax1.plot(t, np.abs(np.sin(2 * np.pi * t)), color=PRIMARY, lw=2.0)
    ax1.set_ylim(0, 1.25)
    ax1.set_title("直流发电机：换向器把负半周翻上来\n输出方向不变的脉动直流", fontsize=9.5)
    ax2.plot(t, np.sin(2 * np.pi * t), color=SECONDARY, lw=2.0)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_ylim(-1.25, 1.25)
    ax2.set_title("交流发电机：滑环直接引出\n输出每半周反向的正弦交流", fontsize=9.5)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 2)
        ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
        ax.set_xticklabels(["0", "T/2", "T", "3T/2", "2T"])
        ax.set_xlabel("时间（周期 $T$）")
        ax.set_ylabel("输出电压（相对峰值）")
        ax.grid(True, ls="--")
    fig.suptitle("同样转动的线圈，输出端结构决定交/直流", fontsize=11)
    return save(fig, "1.19", "generator-output-compare", output_dir)


def _ac_cycle(output_dir: Path | None) -> Path:
    """线圈四个位置与电动势波形同步标注：磁通最大处电动势为零。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 5.0))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1.15], hspace=0.42, wspace=0.25)
    top = [fig.add_subplot(gs[0, i]) for i in range(4)]
    axw = fig.add_subplot(gs[1, :])

    positions = [
        (90.0, "0° 中性面\ne=0"),
        (0.0, "90°\ne=+$E_m$"),
        (-90.0, "180° 中性面\ne=0"),
        (180.0, "270°\ne=-$E_m$"),
    ]
    for ax, (ang, title) in zip(top, positions):
        ax.set_xlim(-1.7, 1.7)
        ax.set_ylim(-1.7, 1.7)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.annotate("", xy=(1.55, 1.25), xytext=(-1.55, 1.25),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0))
        ax.annotate("", xy=(1.55, -1.25), xytext=(-1.55, -1.25),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0))
        ax.text(-1.5, 1.42, "$B$", fontsize=9, color=GREY)
        rad = np.deg2rad(ang)
        ax.plot([-np.cos(rad), np.cos(rad)], [-np.sin(rad), np.sin(rad)],
                color=PRIMARY, lw=3.0, solid_capstyle="round")
        ax.annotate("", xy=(0.55, -0.55), xytext=(0.55, 0.55),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4,
                                    connectionstyle="arc3,rad=-0.5"))
        ax.set_title(title, fontsize=9)

    deg = np.linspace(0, 360, 720)
    axw.plot(deg, np.sin(np.deg2rad(deg)), color=PRIMARY, lw=2.0, label="电动势 $e=E_m\\sin\\omega t$")
    axw.plot(deg, np.cos(np.deg2rad(deg)), color=GREY, lw=1.4, ls="--",
             label="磁通 $\\Phi=\\Phi_m\\cos\\omega t$（归一化）")
    axw.axhline(0, color=GREY, lw=0.8)
    labels = {0: "0", 90: "+$E_m$", 180: "0", 270: "-$E_m$"}
    for d in (0, 90, 180, 270):
        axw.axvline(d, color=GREY, ls=":", lw=0.9)
        axw.plot([d], [np.sin(np.deg2rad(d))], "o", color=SECONDARY, ms=5)
        axw.text(d + 4, np.sin(np.deg2rad(d)) + (0.18 if np.sin(np.deg2rad(d)) >= 0 else -0.28),
                 labels[d], fontsize=9, color=SECONDARY)
    axw.set_xlim(0, 360)
    axw.set_ylim(-1.35, 1.45)
    axw.set_xticks([0, 90, 180, 270, 360])
    axw.set_xlabel("转角 $\\omega t$ (°)")
    axw.set_ylabel("相对峰值")
    axw.grid(True, ls="--")
    axw.legend(loc="upper right", frameon=False, fontsize=8.5, ncol=2)
    axw.set_title("四个线圈位置与输出电动势一一对应", fontsize=10)
    fig.suptitle("线圈转一圈：磁通按余弦、电动势按正弦，两者相差 90°", fontsize=11)
    return save(fig, "1.19", "ac-generation-cycle", output_dir)


def _freq_poles(output_dir: Path | None) -> Path:
    """f=pn/60：50 Hz 时 p=1 要 3000 r/min，p=2 要 1500，p=3 要 1000。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    n = np.linspace(0, 3200, 400)
    for p, c in ((1, PRIMARY), (2, ORANGE), (3, SECONDARY)):
        ax.plot(n, p * n / 60, color=c, lw=2.0, label="p=%d（%d 极）" % (p, 2 * p))
    ax.axhline(50, color=GREY, ls="--", lw=1.0)
    ax.text(60, 51.5, "50 Hz", fontsize=9, color="#555555")
    for p, c, off, ha in ((1, PRIMARY, (-6, 10), "right"),
                          (2, ORANGE, (0, 10), "center"),
                          (3, SECONDARY, (-8, 8), "right")):
        n50 = 3000 / p
        ax.axvline(n50, color=c, ls=":", lw=1.0)
        ax.plot([n50], [50], "o", color=c, ms=6)
        ax.annotate("%d r/min" % n50, xy=(n50, 50), xytext=off, textcoords="offset points",
                    ha=ha, fontsize=8.5, color=c,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax.set_xlim(0, 3200)
    ax.set_ylim(0, 62)
    ax.set_xlabel("转子转速 $n$ (r/min)")
    ax.set_ylabel("频率 $f$ (Hz)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("要得到 50 Hz：磁极对数越多，所需转速越低", fontsize=10)
    return save(fig, "1.19", "generator-freq-poles", output_dir)


def _stepper_teeth(output_dir: Path | None) -> Path:
    """步距角 θ_s=360°/(N_r·m)：8 齿转子、4 拍时一步 11.25°。"""
    from matplotlib.patches import Circle

    def tooth(cx, cy, r0, r1, ang_deg, half_deg):
        a = np.deg2rad(ang_deg - half_deg)
        b = np.deg2rad(ang_deg + half_deg)
        return Polygon([(cx + r0 * np.cos(a), cy + r0 * np.sin(a)),
                        (cx + r1 * np.cos(a), cy + r1 * np.sin(a)),
                        (cx + r1 * np.cos(b), cy + r1 * np.sin(b)),
                        (cx + r0 * np.cos(b), cy + r0 * np.sin(b))], closed=True)

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=4.2)
    step = 360.0 / (8 * 4)
    for ax, rot, title in ((ax1, 0.0, "第 k 拍：转子齿对准定子 A 相齿"),
                           (ax2, -step, "第 k+1 拍：转子转过一个步距角")):
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-2.3, 2.6)
        ax.set_aspect("equal")
        ax.axis("off")
        for i in range(12):
            ang = i * 30.0
            hl = (i == 3)
            ax.add_patch(tooth(0, 0, 1.72, 2.12, ang, 7.5))
            ax.patches[-1].set_facecolor(ORANGE if hl else "#DDDDDD")
            ax.patches[-1].set_edgecolor("#666666")
            ax.patches[-1].set_lw(1.0)
        ax.add_patch(Circle((0, 0), 0.95, facecolor="#F4F4F4", edgecolor="#666666", lw=1.2))
        for i in range(8):
            ang = i * 45.0 + rot
            hl = (i == 2)
            ax.add_patch(tooth(0, 0, 0.92, 1.55, ang, 10.0))
            ax.patches[-1].set_facecolor(PRIMARY if hl else "#9DC9E8")
            ax.patches[-1].set_edgecolor("#333333")
            ax.patches[-1].set_lw(1.0)
        ax.add_patch(Circle((0, 0), 0.18, facecolor="white", edgecolor="#333333", lw=1.0))
        ax.set_title(title, fontsize=9.5)
    ax2.add_patch(Arc((0, 0), 3.24, 3.24, theta1=90 - step, theta2=90, color=SECONDARY, lw=1.8))
    ax2.annotate("步距角 $\\theta_s$=11.25°", xy=(1.62 * np.cos(np.deg2rad(90 - step / 2)),
                                                  1.62 * np.sin(np.deg2rad(90 - step / 2))),
                 xytext=(0.65, 2.25), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    fig.suptitle("步进电机：8 齿转子、4 拍循环，一步 360°/(8*4)=11.25°", fontsize=11)
    return save(fig, "1.19", "stepper-step-angle", output_dir)


def _bldc_six_step(output_dir: Path | None) -> Path:
    """BLDC 六步换向表：行为转子位置扇区，列为三相导通状态。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    states = [
        ["+", "-", "0", "A+ 到 B-"],
        ["+", "0", "-", "A+ 到 C-"],
        ["0", "+", "-", "B+ 到 C-"],
        ["-", "+", "0", "B+ 到 A-"],
        ["-", "0", "+", "C+ 到 A-"],
        ["0", "-", "+", "C+ 到 B-"],
    ]
    rows = ["0°-60°", "60°-120°", "120°-180°", "180°-240°", "240°-300°", "300°-360°"]
    cols = ["A 相", "B 相", "C 相", "导通相"]
    grid = [[1 for _ in row] for row in states]
    colors = []
    for row in states:
        for i, v in enumerate(row):
            if i == 3:
                colors.append("#FFFFFF")
            elif v == "+":
                colors.append("#A8D5F2")
            elif v == "-":
                colors.append("#F4B6A6")
            else:
                colors.append("#EDEDED")
    heatmap(ax, grid, rows=rows, cols=cols, texts=states, fontsize=10.5, cell_colors=colors)
    ax.tick_params(axis="both", length=0)
    ax.set_xlabel("定子绕组")
    ax.set_ylabel("转子位置扇区")
    ax.set_title("BLDC 六步换向：每 60° 换一对导通相，第三相悬空\n“+”：接电源正端    “-”：接电源负端    “0”：悬空不导通",
                 fontsize=9.5)
    return save(fig, "1.19", "bldc-six-step", output_dir)


def _back_emf_curve(output_dir: Path | None) -> Path:
    """E_b=K_E Φ n：反电动势随转速线性升高，磁通越大越陡。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    n = np.linspace(0, 1000, 300)
    for kphi, c, lab in ((0.05, PRIMARY, "$K_E\\Phi=0.05$ V/(r/min)（额定磁通）"),
                         (0.03, ORANGE, "$K_E\\Phi=0.03$ V/(r/min)"),
                         (0.015, GREY, "$K_E\\Phi=0.015$ V/(r/min)")):
        ax.plot(n, kphi * n, color=c, lw=2.0, label=lab)
    ax.plot([460], [23], "o", color=SECONDARY, ms=6)
    ax.annotate("n=460 r/min：$E_b$=23 V", xy=(460, 23), xytext=(500, 34), fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 60)
    ax.set_xlabel("转速 $n$ (r/min)")
    ax.set_ylabel("反电动势 $E_b$ (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("反电动势与转速成正比：磁通越大，直线越陡", fontsize=10)
    return save(fig, "1.19", "back-emf-vs-speed", output_dir)


def _current_vs_eb(output_dir: Path | None) -> Path:
    """I_a=(U-E_b)/R_a：U=24 V、R_a=0.5 Ω 时电流随反电动势线性下降。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    eb = np.linspace(0, 24, 300)
    ax.plot(eb, (24 - eb) / 0.5, color=PRIMARY, lw=2.0)
    pts = ((0, 48, "启动瞬间 $E_b$=0：$I_a$=48 A", (1.0, 50.5), SECONDARY),
           (20, 8, "负载加重：$E_b$=20 V，$I_a$=8 A", (7.5, 14.5), ORANGE),
           (23, 2, "额定运行：$E_b$=23 V，$I_a$=2 A", (12.5, 1.5), ACCENT))
    for x, y, txt, off, c in pts:
        ax.plot([x], [y], "o", color=c, ms=6)
        ax.annotate(txt, xy=(x, y), xytext=off, fontsize=8.5, color=c,
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.9))
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 55)
    ax.set_xlabel("反电动势 $E_b$ (V)")
    ax.set_ylabel("电枢电流 $I_a$ (A)")
    ax.grid(True, ls="--")
    ax.set_title("电流由电压与反电动势之差决定：$E_b$ 越接近 $U$，电流越小", fontsize=10)
    return save(fig, "1.19", "current-vs-back-emf", output_dir)


def _startup_surge(output_dir: Path | None) -> Path:
    """启动冲击：U=24 V、R_a=0.5 Ω，启动电流 48 A 随转速上升回落到 2 A。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    tau = 0.5
    t = np.linspace(0, 2.5, 600)
    e_b = 23 * (1 - np.exp(-t / tau))
    i_a = (24 - e_b) / 0.5
    ax.plot(t, i_a, color=SECONDARY, lw=2.0, label="电枢电流 $I_a$（左轴）")
    ax.axhline(2, color=GREY, ls="--", lw=1.0)
    ax.text(2.45, 4.5, "稳态 2 A", ha="right", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 2.5)
    ax.set_ylim(0, 55)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("电枢电流 $I_a$ (A)")
    ax.grid(True, ls="--")
    ax2 = ax.twinx()
    ax2.plot(t, e_b, color=PRIMARY, lw=2.0, label="反电动势 $E_b$（右轴）")
    ax2.set_ylim(0, 30)
    ax2.set_ylabel("反电动势 $E_b$ (V)")
    ax2.axvline(tau, color=ORANGE, ls=":", lw=1.0)
    ax2.annotate("t=τ=0.5 s：$E_b$ 约 14.5 V，$I_a$ 约 19 A", xy=(tau, 14.5),
                 xytext=(0.62, 22), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    point(ax, 0, 48, "启动瞬间 48 A（$E_b$=0）", dx=12, dy=-4, color=SECONDARY, fontsize=8.5)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="center right", frameon=False, fontsize=8.5)
    ax.set_title("启动冲击：转速没起来前，电流只受电阻限制", fontsize=10)
    return save(fig, "1.19", "motor-startup-surge", output_dir)


def _armature_circuit(output_dir: Path | None) -> Path:
    """电枢回路电压分配 U=E_b+I_a R_a：23 V 反电动势 + 1 V 电阻压降。"""
    import schemdraw.elements as elm

    from primitives import circuit

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.0, 1.15])

    def arm(d):
        d += elm.SourceV().up().label("$U$=24 V")
        d += elm.Line().right().length(0.4)
        d += elm.Resistor().right().label("$R_a$=0.5 Ω", loc="top")
        d += elm.Line().right().length(0.4)
        d += elm.Motor().right().label("电枢 M\n$E_b$=23 V", loc="top")
        d += elm.Line().down().length(1.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax1, arm)
    ax1.set_title("电枢回路：$U=E_b+I_aR_a$", fontsize=10)

    ax2.set_xlim(0, 160)
    ax2.set_ylim(0, 3.2)
    ax2.axis("off")
    # 电压分配条：23 V + 1 V = 24 V
    ax2.add_patch(Rectangle((0, 1.9), 95.8, 0.62, facecolor=PRIMARY, edgecolor="white", lw=1.2))
    ax2.add_patch(Rectangle((95.8, 1.9), 4.2, 0.62, facecolor=SECONDARY, edgecolor="white", lw=1.2))
    ax2.text(47.9, 2.21, "$E_b$=23 V（反电动势）", ha="center", va="center", color="white", fontsize=9)
    ax2.annotate("$I_aR_a$=1 V\n电阻压降", xy=(97.9, 2.52), xytext=(108, 2.55), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0, 2.85, "电压分配（$U$=24 V）", fontsize=9.5, color="#333333")
    # 功率分配条：46 W + 2 W = 48 W
    ax2.add_patch(Rectangle((0, 0.75), 95.8, 0.62, facecolor=ACCENT, edgecolor="white", lw=1.2))
    ax2.add_patch(Rectangle((95.8, 0.75), 4.2, 0.62, facecolor=ORANGE, edgecolor="white", lw=1.2))
    ax2.text(47.9, 1.06, "$E_bI_a$=46 W（机械功率）", ha="center", va="center", color="white", fontsize=9)
    ax2.annotate("$I_a^2R_a$=2 W\n铜损（发热）", xy=(97.9, 1.37), xytext=(108, 1.35), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(0, 1.7, "功率分配（$P_{in}$=48 W）", fontsize=9.5, color="#333333")
    ax2.text(0, 0.25, "两者比例相同：约 96% 变成机械能，4% 变成铜损", fontsize=9, color="#555555")
    ax2.set_title("电压与功率按同一比例分开", fontsize=10)
    return save(fig, "1.19", "armature-circuit-split", output_dir)


def _motor_example(output_dir: Path | None) -> Path:
    """算一遍：n=(24-0.5 I_a)/0.05，标 I_a=2 A 时 460 r/min 与 8 A 时 400 r/min。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    i_a = np.linspace(0, 10, 300)
    ax.plot(i_a, (24 - 0.5 * i_a) / 0.05, color=PRIMARY, lw=2.0)
    ax.plot([2], [460], "o", color=SECONDARY, ms=7)
    ax.plot([8], [400], "o", color=ACCENT, ms=7)
    ax.annotate("给定工况：$I_a$=2 A\n$n$=460 r/min，$E_b$=23 V", xy=(2, 460), xytext=(2.4, 478),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("负载加重：$I_a$=8 A\n$n$=400 r/min，$E_b$=20 V", xy=(8, 400), xytext=(4.3, 404),
                fontsize=9, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(360, 500)
    ax.set_xlabel("电枢电流 $I_a$ (A)")
    ax.set_ylabel("转速 $n$ (r/min)")
    ax.grid(True, ls="--")
    ax.set_title("算一遍：同一条转速线上读两个工作点", fontsize=10)
    return save(fig, "1.19", "motor-example-operating-point", output_dir)


def _reversible_modes(output_dir: Path | None) -> Path:
    """同一台电机：通电是电动机，被拖动是发电机（再生制动）。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    def box(x, y, text, color):
        ax.add_patch(Rectangle((x, y), 2.6, 1.05, facecolor="white", edgecolor=color, lw=2.0))
        ax.text(x + 1.3, y + 0.52, text, ha="center", va="center", fontsize=10, color=color)

    ax.text(0.2, 4.45, "电动机模式：电池供电", fontsize=10, color=PRIMARY)
    box(0.4, 3.0, "电池\n（电能）", PRIMARY)
    box(3.7, 3.0, "控制器\n（换向）", ACCENT)
    box(7.0, 3.0, "电机 $\\to$ 车轮\n（机械能）", ACCENT)
    for x0, x1, c in ((3.0, 3.7, PRIMARY), (6.3, 7.0, ACCENT)):
        ax.add_patch(FancyArrowPatch((x0, 3.52), (x1, 3.52), arrowstyle="-|>",
                                     mutation_scale=16, color=c, lw=2.2))

    ax.text(0.2, 2.2, "发电机模式：车轮拖动电机（再生制动）", fontsize=10, color=SECONDARY)
    box(0.4, 0.75, "车轮\n（动能）", ACCENT)
    box(3.7, 0.75, "电机 $\\to$ 控制器\n（发电）", SECONDARY)
    box(7.0, 0.75, "电池\n（充电）", PRIMARY)
    for x0, x1, c in ((3.0, 3.7, ACCENT), (6.3, 7.0, SECONDARY)):
        ax.add_patch(FancyArrowPatch((x0, 1.27), (x1, 1.27), arrowstyle="-|>",
                                     mutation_scale=16, color=c, lw=2.2))
    ax.set_title("同一台电机：通电输出转矩，被拖动回馈电能", fontsize=11)
    return save(fig, "1.19", "motor-generator-reversible", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _lorentz_commutator(output_dir),
        _energy_flow(output_dir),
        _force_angle(output_dir),
        _left_hand_rule(output_dir),
        _commutator_four(output_dir),
        _torque_curve(output_dir),
        _speed_control(output_dir),
        _generator_basic(output_dir),
        _ac_cycle(output_dir),
        _freq_poles(output_dir),
        _stepper_teeth(output_dir),
        _bldc_six_step(output_dir),
        _back_emf_curve(output_dir),
        _current_vs_eb(output_dir),
        _startup_surge(output_dir),
        _armature_circuit(output_dir),
        _motor_example(output_dir),
        _reversible_modes(output_dir),
    ]
