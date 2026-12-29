"""1.7 安培定律：直导线同心磁场与螺线管磁场。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.7"]


def _field_lines(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_w, ax_s) = plt.subplots(1, 2, figsize=(9.4, 4.0))

    # 左：通电直导线的同心磁场（电流流入纸面）
    cx, cy = 0.34, 0.5
    for radius, color in ((0.11, PRIMARY), (0.19, PRIMARY), (0.27, PRIMARY)):
        theta = np.linspace(0, 2 * np.pi, 200)
        ax_w.plot(cx + radius * np.cos(theta), cy + radius * np.sin(theta),
                  color=color, lw=1.3)
        # 在圆周顶部画顺时针箭头
        ax_w.annotate(
            "",
            xy=(cx + 0.22 * radius, cy + 0.97 * radius),
            xytext=(cx - 0.22 * radius, cy + 0.97 * radius),
            arrowprops=dict(arrowstyle="->", color=color, lw=1.3,
                            mutation_scale=14),
        )
    ax_w.plot(cx, cy, "o", markersize=14, mfc="white", mec="black", mew=1.5)
    ax_w.plot([cx - 0.025, cx + 0.025], [cy - 0.025, cy + 0.025],
              color="black", lw=1.4)
    ax_w.plot([cx - 0.025, cx + 0.025], [cy + 0.025, cy - 0.025],
              color="black", lw=1.4)
    ax_w.text(cx, cy - 0.05, "I", ha="center", va="top", fontsize=10)
    ax_w.text(0.5, 0.92, "电流流入纸面（×）", ha="center", fontsize=10)
    ax_w.text(0.5, 0.035, "拇指指电流，四指绕向即磁感线方向",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_w.set_xlim(0, 1)
    ax_w.set_ylim(0, 1)
    ax_w.set_aspect("equal")
    ax_w.axis("off")
    ax_w.set_title("直导线：同心圆磁场")

    # 右：通电螺线管
    for i, x in enumerate(np.linspace(0.2, 0.8, 6)):
        ell = plt.matplotlib.patches.Ellipse(
            (x, 0.5), 0.07, 0.32, fill=False, edgecolor=PRIMARY, lw=1.3,
        )
        ax_s.add_patch(ell)
    ax_s.annotate(
        "",
        xy=(0.78, 0.5),
        xytext=(0.22, 0.5),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8),
    )
    ax_s.text(0.5, 0.57, "内部 B：S → N", ha="center", fontsize=10, color=SECONDARY,
              bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax_s.text(0.13, 0.5, "S", ha="center", va="center", fontsize=13, color=OKABE_ITO["grey"])
    ax_s.text(0.87, 0.5, "N", ha="center", va="center", fontsize=13, color=OKABE_ITO["grey"])
    ax_s.annotate(
        "",
        xy=(0.74, 0.72),
        xytext=(0.26, 0.72),
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2),
    )
    ax_s.text(0.5, 0.765, "电流绕向", ha="center", fontsize=9, color=ACCENT)
    ax_s.text(0.5, 0.17, "四指顺电流弯曲，拇指所指为 N 极",
              ha="center", fontsize=9)
    ax_s.text(0.5, 0.09, "B = μ0 n I（n 为单位长度匝数）",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_s.set_xlim(0.02, 0.98)
    ax_s.set_ylim(0, 0.9)
    ax_s.axis("off")
    ax_s.set_title("螺线管：外部像条形磁铁")

    fig.suptitle("先定电流绕向，再谈磁场方向：右手螺旋定则")
    fig.tight_layout()
    return save_svg(fig, "1.7", "ampere-right-hand", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.7）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREY, SKY, circuit, panel_grid, point, save


def _into_page(ax, x: float, y: float, r: float = 0.06, color: str = "#333333", lw: float = 1.1, zorder: int = 5):
    """画一个“垂直纸面向内”的叉圈符号。"""
    from matplotlib.patches import Circle

    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor=color, lw=lw, zorder=zorder))
    ax.plot([x - 0.62 * r, x + 0.62 * r], [y - 0.62 * r, y + 0.62 * r], color=color, lw=lw, zorder=zorder + 1)
    ax.plot([x - 0.62 * r, x + 0.62 * r], [y + 0.62 * r, y - 0.62 * r], color=color, lw=lw, zorder=zorder + 1)


def _out_of_page(ax, x: float, y: float, r: float = 0.09, color: str = "#333333", lw: float = 1.2, zorder: int = 5):
    """画一个“垂直纸面向外”的点圈符号。"""
    from matplotlib.patches import Circle

    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor=color, lw=lw, zorder=zorder))
    ax.plot([x], [y], "o", ms=3.5, color=color, zorder=zorder + 1)


def _field_vs_distance(output_dir: Path | None) -> Path:
    """直导线磁场 B = mu0 I / (2 pi r)：I = 2 A 时 r = 0.1 m 处 4 uT、r = 0.5 m 处 0.8 uT。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.6)

    # 左：横截面上的同心磁感线，半径间隔越往外越大（越疏 = 越弱）
    th = np.linspace(0, 2 * np.pi, 240)
    for radius in (0.10, 0.20, 0.32, 0.46):
        ax0.plot(radius * np.cos(th), radius * np.sin(th), color=PRIMARY, lw=1.2)
        # 电流出纸面时磁感线逆时针：圆顶部箭头向左
        ax0.annotate("", xy=(-0.24 * radius, 0.97 * radius), xytext=(0.24 * radius, 0.97 * radius),
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2, mutation_scale=11))
    _out_of_page(ax0, 0.0, 0.0, 0.075)
    ax0.text(0.0, -0.56, "电流 $I$ 出纸面", ha="center", va="center", fontsize=9, color="#333333")
    ax0.annotate("", xy=(0.46 * np.cos(np.deg2rad(-35)), 0.46 * np.sin(np.deg2rad(-35))), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0, ls="--"))
    ax0.text(0.26, -0.27, "$r$", fontsize=10, color="#333333")
    ax0.text(0.0, 0.70, "越往外圈距越大：磁感线越稀，磁场越弱", ha="center", fontsize=8.8, color="#333333")
    ax0.set_xlim(-0.62, 0.62)
    ax0.set_ylim(-0.62, 0.80)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("横截面：同心磁感线越远越稀", fontsize=10)

    # 右：I = 2 A 时的 B-r 曲线，1/r 衰减
    r = np.linspace(0.085, 1.0, 300)
    b_ut = 2e-7 * 2.0 / r * 1e6  # mu0/(2 pi) = 2e-7，换算成 μT
    ax1.plot(r, b_ut, color=PRIMARY, lw=2.0)
    for rr, bb, lab, off in ((0.1, 4.0, "r = 0.1 m：4 μT", (14, 6)), (0.5, 0.8, "r = 0.5 m：0.8 μT", (14, 6))):
        point(ax1, rr, bb, lab, dx=off[0], dy=off[1], color=SECONDARY)
    ax1.text(0.56, 3.1, "距离变 5 倍，磁场变 1/5", fontsize=8.8, color="#333333")
    ax1.set_xlim(0, 1.0)
    ax1.set_ylim(0, 4.8)
    ax1.set_xlabel("距离 r (m)")
    ax1.set_ylabel("磁感应强度 B (μT)")
    ax1.grid(True, ls="--")
    ax1.set_title("B 随距离按 1/r 衰减（I = 2 A）", fontsize=10)
    return save(fig, "1.7", "field-vs-distance", output_dir)


def _force_pose(ax, deg: float, caption: str) -> None:
    """画一种导线姿态：磁场水平向右，导线与磁场成 deg 角，安培力垂直纸面向里。"""
    import matplotlib.patches as mpatch

    for y in (-0.45, 0.45):
        ax.annotate("", xy=(1.22, y), xytext=(-1.22, y),
                    arrowprops=dict(arrowstyle="->", color=SKY, lw=1.1, mutation_scale=11))
    ax.text(1.28, 0.45, "$B$", color=SKY, fontsize=11, va="center")
    th = np.deg2rad(deg)
    u = np.array([np.cos(th), np.sin(th)])
    n = np.array([-u[1], u[0]])
    ax.plot([-0.85 * u[0], 0.85 * u[0]], [-0.85 * u[1], 0.85 * u[1]],
            color=SECONDARY, lw=2.8, solid_capstyle="round", zorder=3)
    ax.annotate("", xy=(0.98 * u[0], 0.98 * u[1]), xytext=(0.74 * u[0], 0.74 * u[1]),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8, mutation_scale=12), zorder=4)
    ax.text(*(1.18 * u + 0.16 * n), "$I$", color=SECONDARY, fontsize=11, ha="center", va="center")
    if deg > 0:
        ax.add_patch(mpatch.Arc((0, 0), 0.70, 0.70, theta1=0, theta2=deg, color="#333333", lw=1.0, zorder=4))
        ax.text(0.44 * np.cos(th / 2), 0.44 * np.sin(th / 2), r"$\theta$", fontsize=10, color="#333333")
        _into_page(ax, 0.0, 0.0, 0.075, color="black", lw=1.2, zorder=5)
        ax.text(0.24, -0.20, "$F$", fontsize=11, color=ACCENT, ha="left", va="top")
    ax.text(0.0, -0.86, caption, ha="center", fontsize=8.6, color="#333333")
    ax.set_xlim(-1.38, 1.5)
    ax.set_ylim(-1.05, 1.0)
    ax.set_aspect("equal")
    ax.axis("off")


def _ampere_force_angle(output_dir: Path | None) -> Path:
    """安培力随夹角变化：theta = 0 deg 时 0，45 deg 时 0.71 BIL，90 deg 时 BIL（取 I、B、L 相同）。"""
    fig, axes = panel_grid(4, ncols=2, width=3.9, height=3.0)
    for ax, deg, title, cap in (
        (axes[0], 0.0, "$\\theta = 0^\\circ$：电流与磁场平行", "不受力：F = 0"),
        (axes[1], 45.0, "$\\theta = 45^\\circ$：斜着放", "F = 0.71 BIL（垂直纸面向里）"),
        (axes[2], 90.0, "$\\theta = 90^\\circ$：垂直", "F = BIL（最大，垂直纸面向里）"),
    ):
        _force_pose(ax, deg, cap)
        ax.set_title(title, fontsize=9.5)

    ax = axes[3]
    deg = np.linspace(0, 180, 300)
    ax.plot(deg, np.sin(np.deg2rad(deg)), color=PRIMARY, lw=2.0)
    ax.axhline(1.0, color=GREY, ls="--", lw=0.9)
    box = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85)
    for d, lab, off in ((45, "45°：0.71", (10, -18)), (90, "90°：1（最大）", (12, -30))):
        ax.plot([d], [np.sin(np.deg2rad(d))], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(d, np.sin(np.deg2rad(d))), xytext=off, textcoords="offset points",
                    fontsize=8.8, color=SECONDARY, bbox=box)
    ax.text(24, 0.10, "0°：0", fontsize=8.8, color="#555555", bbox=box)
    ax.set_xticks([0, 45, 90, 135, 180], ["$0^\\circ$", "$45^\\circ$", "$90^\\circ$", "$135^\\circ$", "$180^\\circ$"])
    ax.set_xlim(0, 180)
    ax.set_ylim(-0.06, 1.16)
    ax.set_xlabel("电流与磁场的夹角 $\\theta$")
    ax.set_ylabel("相对大小 F / (BIL)")
    ax.grid(True, ls="--")
    ax.set_title("F 随 θ 按正弦变化", fontsize=9.5)
    return save(fig, "1.7", "ampere-force-angle", output_dir)


def _badge(ax, x: float, y: float, text: str, color: str = PRIMARY) -> None:
    """小圆点编号，用来把图中要素和下方图例对应起来。"""
    ax.text(x, y, text, ha="center", va="center", fontsize=7.5, color="white",
            bbox=dict(boxstyle="circle,pad=0.22", fc=color, ec="none"), zorder=10)


def _left_hand_rule(output_dir: Path | None) -> Path:
    """左手定则：手心朝向读者（磁感线穿入掌心）、四指向上（电流）、拇指朝左（安培力）。"""
    import matplotlib.patches as mpatch

    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.9)

    # 左：左手手掌示意
    skin, edge = "#F7E1C8", "#8C5A2B"
    for x in (-0.30, -0.10, 0.10, 0.30):
        ax0.add_patch(mpatch.FancyBboxPatch((x - 0.08, 0.38), 0.16, 0.52,
                                            boxstyle="round,pad=0,rounding_size=0.075",
                                            facecolor=skin, edgecolor=edge, lw=1.3, zorder=1))
    ax0.add_patch(mpatch.FancyBboxPatch((-0.96, 0.10), 0.58, 0.18,
                                        boxstyle="round,pad=0,rounding_size=0.08",
                                        facecolor=skin, edgecolor=edge, lw=1.3, zorder=1))
    ax0.add_patch(mpatch.FancyBboxPatch((-0.42, -0.30), 0.84, 0.70,
                                        boxstyle="round,pad=0,rounding_size=0.10",
                                        facecolor=skin, edgecolor=edge, lw=1.4, zorder=2))
    for x, y in ((-0.12, 0.22), (0.16, 0.12), (0.02, -0.08)):
        _into_page(ax0, x, y, 0.065, color="#333333", lw=1.0, zorder=5)
    _badge(ax0, -0.28, -0.19, "1")
    ax0.annotate("", xy=(0.62, 0.95), xytext=(0.62, 0.08),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0, mutation_scale=14))
    ax0.text(0.72, 0.55, "$I$", color=SECONDARY, fontsize=11)
    _badge(ax0, 0.62, -0.06, "2", SECONDARY)
    ax0.annotate("", xy=(-1.05, -0.02), xytext=(-0.45, -0.02),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0, mutation_scale=14))
    ax0.text(-0.78, -0.19, "$F$", color=ACCENT, fontsize=11, ha="center", va="top")
    _badge(ax0, -1.18, -0.02, "3", ACCENT)
    for i, line in enumerate(("1  磁感线垂直穿入掌心（$B$ 指向纸内）",
                              "2  四指指向电流 $I$ 的方向",
                              "3  拇指指向安培力 $F$ 的方向")):
        ax0.text(-1.32, -0.56 - i * 0.22, line, fontsize=8.6, color="#333333", va="center")
    ax0.set_xlim(-1.36, 1.30)
    ax0.set_ylim(-1.14, 1.02)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("左手手势：三要素各就各位", fontsize=10)

    # 右：三矢量两两垂直
    oy = 0.15
    ax1.annotate("", xy=(-1.0, oy), xytext=(0.0, oy),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0, mutation_scale=14))
    ax1.text(-1.12, oy, "$\\mathbf{F}$", color=ACCENT, fontsize=12, ha="center", va="center")
    ax1.annotate("", xy=(0.0, 1.15), xytext=(0.0, oy),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0, mutation_scale=14))
    ax1.text(0.0, 1.26, "$\\mathbf{I}$", color=SECONDARY, fontsize=12, ha="center")
    _into_page(ax1, 0.0, oy, 0.09, color="black", lw=1.3, zorder=6)
    ax1.text(0.20, oy, "$\\mathbf{B}$", fontsize=12, ha="left", va="center")
    ax1.plot([-0.17, -0.17, 0.0], [oy, oy + 0.17, oy + 0.17], color="#555555", lw=0.9)
    ax1.text(0.0, -0.16, "$\\mathbf{B}$ 垂直纸面向内（穿入掌心）", ha="center", fontsize=8.8, color="#333333")
    ax1.text(0.0, -0.46, "三者两两垂直：$F \\perp I$，$F \\perp B$，$I \\perp B$", ha="center", fontsize=9,
             color="#333333")
    ax1.text(0.0, -0.72, "$F$ 垂直于 $I$ 与 $B$ 所在平面，", ha="center", fontsize=8.8, color="#555555")
    ax1.text(0.0, -0.94, "大小 $F = BIL\\sin\\theta$", ha="center", fontsize=8.8, color="#555555")
    ax1.set_xlim(-1.32, 0.95)
    ax1.set_ylim(-1.10, 1.56)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("三矢量两两垂直", fontsize=10)
    return save(fig, "1.7", "left-hand-rule", output_dir)


def _right_left_hand(output_dir: Path | None) -> Path:
    """右手定则（判磁场）与左手定则（判受力）并排对照。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.5)

    # 左：右手定则，电流出纸面 → 磁感线逆时针
    cy = 0.32
    th = np.linspace(0, 2 * np.pi, 200)
    ax0.plot(0.46 * np.cos(th), cy + 0.46 * np.sin(th), color=PRIMARY, lw=1.4)
    ax0.annotate("", xy=(-0.11, cy + 0.45), xytext=(0.11, cy + 0.45),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4, mutation_scale=12))
    _out_of_page(ax0, 0.0, cy, 0.085)
    ax0.text(0.0, cy - 0.62, "电流 $I$ 出纸面", ha="center", va="center", fontsize=9, color="#333333")
    ax0.text(0.34, cy + 0.58, "$B$ 的绕向", ha="left", fontsize=9, color=PRIMARY)
    ax0.text(0.0, -0.58, "右手握导线：拇指指电流，四指绕向即磁场绕向", ha="center", fontsize=8.8, color="#333333")
    ax0.text(0.0, -0.82, "适用：已知电流，求磁场方向（直导线、螺线管）", ha="center", fontsize=8.4, color="#555555")
    ax0.text(0.0, -1.06, "螺线管：四指顺电流，拇指指 N 极", ha="center", fontsize=8.4, color="#555555")
    ax0.set_xlim(-1.05, 1.05)
    ax0.set_ylim(-1.20, 1.02)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("右手定则：由电流判磁场", fontsize=10)

    # 右：左手定则，磁场向纸内、电流向右 → 安培力向上
    for x, y in ((-0.62, 0.72), (0.62, 0.72), (-0.62, -0.02), (0.62, -0.02)):
        _into_page(ax1, x, y, 0.065, color="#333333", lw=1.0)
    ax1.text(-0.78, 0.90, "$B$", fontsize=11, color="#333333", ha="center")
    ax1.annotate("", xy=(0.88, 0.35), xytext=(-0.88, 0.35),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.4, mutation_scale=14))
    ax1.text(0.94, 0.35, "$I$", color=SECONDARY, fontsize=11, va="center")
    ax1.annotate("", xy=(0.0, 1.05), xytext=(0.0, 0.35),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0, mutation_scale=14))
    ax1.text(0.12, 0.92, "$F$", color=ACCENT, fontsize=11, ha="left")
    ax1.text(0.0, -0.58, "掌心迎磁场，四指指电流，拇指指安培力", ha="center", fontsize=8.8, color="#333333")
    ax1.text(0.0, -0.82, "适用：已知电流与磁场，求安培力方向", ha="center", fontsize=8.4, color="#555555")
    ax1.text(0.0, -1.06, "三者两两垂直，力垂直于电流与磁场所在平面", ha="center", fontsize=8.4, color="#555555")
    ax1.set_xlim(-1.05, 1.05)
    ax1.set_ylim(-1.20, 1.08)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("左手定则：由电流与磁场判受力", fontsize=10)
    fig.suptitle("右手生磁，左手受力：两个定则别混用", fontsize=11)
    return save(fig, "1.7", "right-left-hand", output_dir)


def _lorentz_sum(output_dir: Path | None) -> Path:
    """导线内多个运动电荷各受 qvB，同向叠加成整根导线的安培力 BIL。"""
    import matplotlib.patches as mpatch

    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.5)

    # 左：导线里的载流子各自受洛伦兹力（磁场向纸内、电流向右 → 力向上）
    ax0.add_patch(mpatch.Rectangle((-1.2, -0.20), 2.4, 0.40, facecolor="#EAF2F8", edgecolor=PRIMARY,
                                   lw=1.2, zorder=1))
    for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
        ax0.add_patch(mpatch.Circle((x, 0.0), 0.095, facecolor=SECONDARY, edgecolor="black", lw=0.8, zorder=3))
        ax0.text(x, 0.0, "+", ha="center", va="center", fontsize=8, color="white", zorder=4)
        ax0.annotate("", xy=(x + 0.24, 0.34), xytext=(x - 0.04, 0.34),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2, mutation_scale=10))
        ax0.annotate("", xy=(x, 0.70), xytext=(x, 0.12),
                     arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3, mutation_scale=10))
    ax0.text(-0.72, 0.40, "$v$", color=SECONDARY, fontsize=10)
    ax0.text(0.14, 0.62, "$f = qvB\\sin\\theta$", color=ACCENT, fontsize=9.5, ha="left",
             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    for x in (-0.9, -0.3, 0.3, 0.9):
        _into_page(ax0, x, -0.62, 0.06, color="#333333", lw=1.0)
        _into_page(ax0, x, 0.95, 0.06, color="#333333", lw=1.0)
    ax0.text(0.0, 1.15, "磁场 $B$ 垂直纸面向内（同向）", ha="center", fontsize=8.8, color="#333333")
    ax0.text(0.0, -0.95, "电流 $I$：正电荷定向移动，方向向右", ha="center", fontsize=8.8, color="#333333")
    ax0.set_xlim(-1.30, 1.30)
    ax0.set_ylim(-1.10, 1.32)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("每个载流子各受一份洛伦兹力", fontsize=10)

    # 右：同向叠加成整根导线的安培力
    for x in (0.0, 0.36, 0.72, 1.08):
        ax1.annotate("", xy=(x, 0.42), xytext=(x, 0.0),
                     arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6, mutation_scale=11))
    ax1.text(0.54, -0.22, "每个载流子：$f = qvB\\sin\\theta$", ha="center", fontsize=8.8, color="#333333")
    ax1.text(1.38, 0.20, "$+\\cdots+$", ha="center", fontsize=10, color="#333333")
    ax1.text(1.78, 0.20, "$=$", ha="center", fontsize=12, color="#333333")
    ax1.annotate("", xy=(2.18, 1.05), xytext=(2.18, 0.0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.4, mutation_scale=15))
    ax1.text(2.32, 0.52, "$F = N f = BIL\\sin\\theta$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax1.text(2.18, -0.22, "整根导线：安培力", ha="center", fontsize=8.8, color="#333333")
    ax1.text(1.15, -0.62, "导线越长、电流越大：参与叠加的载流子越多（$N$ 为这段导线内的总数）",
             ha="center", fontsize=8.6, color="#555555")
    ax1.set_xlim(-0.30, 4.05)
    ax1.set_ylim(-0.80, 1.22)
    ax1.axis("off")
    ax1.set_title("同向叠加成整根导线的安培力", fontsize=10)
    return save(fig, "1.7", "lorentz-sum", output_dir)


def _relay(output_dir: Path | None) -> Path:
    """电磁继电器：低压控制回路（线圈）吸合触点，接通高压负载回路。"""
    import schemdraw.elements as elm

    fig, (ax0, ax1) = panel_grid(2, width=4.6, height=3.6)

    def control(d):
        d += elm.SourceV().at((0, 0)).up().length(1.6).label("6 V", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Switch().right().length(0.9).label("$S$", loc="top")
        d += elm.Line().right().length(0.3)
        d += elm.Inductor2(loops=4).right().length(1.4).label("线圈", loc="top").color(ACCENT)
        d += elm.Line().right().length(0.4)
        d += elm.Line().down().toy(0)
        d += elm.Line().left().tox(0)

    def load(d):
        d += elm.SourceSin().at((0, 0)).up().length(1.6).label("220 V", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Switch().right().length(0.9).label("触点", loc="top").color(ACCENT)
        d += elm.Line().right().length(0.3)
        d += elm.Lamp().right().length(1.3).label("负载", loc="top")
        d += elm.Line().right().length(0.4)
        d += elm.Line().down().toy(0)
        d += elm.Line().left().tox(0)

    circuit(ax0, control)
    circuit(ax1, load)
    for ax, title, desc in (
        (ax0, "低压控制回路（小电流）", "开关 $S$ 闭合：线圈通电，吸合衔铁"),
        (ax1, "高压负载回路（大电流）", "触点闭合：220 V 加在负载上，负载工作"),
    ):
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - 1.3, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.text(0.5, 0.02, desc, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.6, color="#333333")
        ax.set_title(title, fontsize=10)
    fig.suptitle("电磁继电器：同色的线圈与触点联动，用低压小电流控制高压大电流", fontsize=10.5)
    return save(fig, "1.7", "relay", output_dir)


def _solenoid_example(output_dir: Path | None) -> Path:
    """走一遍：0.2 m、500 匝、2 A 的螺线管，n = 2500 匝/m，B = mu0 n I 约 6.3 mT。"""
    import matplotlib.patches as mpatch

    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.6)

    # 左：螺线管纵剖面，右端为 N 极
    for x in np.linspace(0.22, 0.78, 6):
        ax0.add_patch(mpatch.Ellipse((x, 0.52), 0.07, 0.34, fill=False, edgecolor=PRIMARY, lw=1.3))
        # 每匝正面（右侧）电流向下：拇指指 N（右），四指顺电流
        ax0.annotate("", xy=(x + 0.032, 0.44), xytext=(x + 0.032, 0.60),
                     arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2, mutation_scale=9))
    ax0.annotate("", xy=(0.76, 0.52), xytext=(0.24, 0.52),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8, mutation_scale=13))
    ax0.text(0.5, 0.60, "内部 B：S $\\to$ N", ha="center", fontsize=9.5, color=SECONDARY,
             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax0.text(0.13, 0.52, "S", ha="center", va="center", fontsize=13, color=GREY)
    ax0.text(0.87, 0.52, "N", ha="center", va="center", fontsize=13, color=GREY)
    ax0.text(0.5, 0.86, "从右端（N 极）看：电流逆时针", ha="center", fontsize=8.8, color=ACCENT)
    ax0.text(0.5, 0.78, "绿色箭头：每匝正面电流向下（$I$ = 2 A，共 500 匝）", ha="center", fontsize=8.4, color=ACCENT)
    ax0.annotate("", xy=(0.80, 0.24), xytext=(0.20, 0.24),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax0.text(0.5, 0.15, "$L$ = 0.2 m", ha="center", fontsize=9, color="#333333")
    ax0.text(0.5, 0.02, "四指顺电流绕向，拇指指向 N 极（右端）", ha="center", fontsize=8.8, color="#333333")
    ax0.set_xlim(0.02, 0.98)
    ax0.set_ylim(-0.04, 0.96)
    ax0.axis("off")
    ax0.set_title("判极性：拇指指 N 极", fontsize=10)

    # 右：B 随匝数线性增长（L = 0.2 m、I = 2 A）
    n_turns = np.linspace(0, 1000, 200)
    b_mt = 4e-7 * np.pi * 2.0 * n_turns / 0.2 * 1e3
    ax1.plot(n_turns, b_mt, color=PRIMARY, lw=2.0)
    ax1.plot([500], [6.28], "o", color=SECONDARY, ms=6)
    ax1.plot([500, 500], [0, 6.28], ls=":", color=GREY, lw=1.0)
    ax1.plot([0, 500], [6.28, 6.28], ls=":", color=GREY, lw=1.0)
    ax1.annotate("500 匝：$B \\approx 6.3$ mT", xy=(500, 6.28), xytext=(-12, 16), textcoords="offset points",
                 fontsize=9, color=SECONDARY, ha="right")
    ax1.text(110, 10.6, "$n = 500/0.2 = 2500$ 匝/m", fontsize=8.8, color="#333333")
    ax1.text(110, 9.4, "$B = \\mu_0 n I = 4\\pi\\times 10^{-7}\\times 2500\\times 2$", fontsize=8.6, color="#555555")
    ax1.set_xlim(0, 1000)
    ax1.set_ylim(0, 13.0)
    ax1.set_xlabel("匝数 $N$（$L$ = 0.2 m，$I$ = 2 A）")
    ax1.set_ylabel("管内磁感应强度 $B$ (mT)")
    ax1.grid(True, ls="--")
    ax1.set_title("匝数加倍，磁场加倍", fontsize=10)
    return save(fig, "1.7", "solenoid-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _field_lines(output_dir),
        _field_vs_distance(output_dir),
        _ampere_force_angle(output_dir),
        _left_hand_rule(output_dir),
        _right_left_hand(output_dir),
        _lorentz_sum(output_dir),
        _relay(output_dir),
        _solenoid_example(output_dir),
    ]
