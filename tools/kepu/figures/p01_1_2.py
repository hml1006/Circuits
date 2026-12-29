"""1.2 电磁学：点电荷电场线与通电直导线磁感线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.2"]


def _field_lines(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_e, ax_b) = plt.subplots(1, 2, figsize=(8.6, 4.0))

    # 正点电荷的径向电场线
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        r0, r1 = 0.18, 0.98
        ax_e.annotate(
            "",
            xy=(r1 * np.cos(ang), r1 * np.sin(ang)),
            xytext=(r0 * np.cos(ang), r0 * np.sin(ang)),
            arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4),
        )
    ax_e.plot(0, 0, "o", markersize=9, color=SECONDARY)
    ax_e.text(0.07, 0.07, "+Q", fontsize=12, color=SECONDARY)
    ax_e.set_xlim(-1.15, 1.15)
    ax_e.set_ylim(-1.15, 1.15)
    ax_e.set_aspect("equal")
    ax_e.axis("off")
    ax_e.set_title("正点电荷：电场线沿半径向外")

    # 通电直导线的同心圆磁感线（电流流出纸面）
    ax_b.plot(0, 0, "o", markersize=9, color=SECONDARY)
    ax_b.text(0.0, -0.92, "I 流出纸面", ha="center", va="top", fontsize=10, color=SECONDARY)
    for radius in (0.28, 0.52, 0.78):
        ax_b.add_patch(
            plt.Circle((0, 0), radius, fill=False, edgecolor=ACCENT, linewidth=1.4)
        )
        for ang in (0.35, 2.45, 4.55):
            x, y = radius * np.cos(ang), radius * np.sin(ang)
            dx, dy = -np.sin(ang), np.cos(ang)
            ax_b.annotate(
                "",
                xy=(x + 0.07 * dx, y + 0.07 * dy),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3),
            )
    ax_b.set_xlim(-1.0, 1.0)
    ax_b.set_ylim(-1.12, 1.05)
    ax_b.set_aspect("equal")
    ax_b.axis("off")
    ax_b.set_title("通电直导线：磁感线是同心圆")

    fig.suptitle("静电场的“源”与恒定磁场的“环流”")
    fig.tight_layout()
    return save_svg(fig, "1.2", "em-field-lines", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.2）：场分布、矢量几何与公式配图
# ---------------------------------------------------------------------------

import matplotlib.patches as mpatch

from common import save_dot
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    dot_graph,
    flow_nodes,
    panel_grid,
    point,
    save,
)


def _seg_arrow(ax, p0, p1, color=PRIMARY, lw=1.3, style="-|>", ms=12, ls="-"):
    ax.annotate(
        "",
        xy=p1,
        xytext=p0,
        arrowprops=dict(arrowstyle=style, color=color, lw=lw, mutation_scale=ms, linestyle=ls),
    )


def _into_page(ax, x, y, r=0.11, color=ACCENT, lw=1.5):
    """画“垂直纸面向里”的符号（圆圈里打叉）。"""
    ax.add_patch(mpatch.Circle((x, y), r, fill=False, edgecolor=color, lw=lw, zorder=6))
    d = r * 0.68
    ax.plot([x - d, x + d], [y - d, y + d], color=color, lw=lw, zorder=6)
    ax.plot([x - d, x + d], [y + d, y - d], color=color, lw=lw, zorder=6)


def _out_page(ax, x, y, r=0.11, color=ACCENT, lw=1.5):
    """画“垂直纸面向外”的符号（圆圈里一个点）。"""
    ax.add_patch(mpatch.Circle((x, y), r, fill=False, edgecolor=color, lw=lw, zorder=6))
    ax.plot([x], [y], "o", color=color, ms=3.5, zorder=7)


def _gauss_surfaces(output_dir: Path | None) -> Path:
    """三种高斯面选法：球面套点电荷、圆柱面套带电直线、盒面贴带电平面。"""
    fig, axes = panel_grid(3, width=3.3, height=3.5)
    th = np.linspace(0, 2 * np.pi, 300)

    # (a) 球面套点电荷
    ax = axes[0]
    ax.plot(np.cos(th), np.sin(th), color=SKY, lw=1.6, ls="--")
    ax.plot([0], [0], "o", color=SECONDARY, ms=8, zorder=4)
    ax.text(0.12, 0.12, "+Q", color=SECONDARY, fontsize=10, zorder=4)
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        _seg_arrow(ax, (0.18 * np.cos(ang), 0.18 * np.sin(ang)),
                   (1.42 * np.cos(ang), 1.42 * np.sin(ang)), PRIMARY, 1.1)
    ax.text(0, -1.62, "球面高斯面\n包住 $Q$，穿出通量 $=Q/\\varepsilon_0$",
            ha="center", va="top", fontsize=8.5)
    ax.set_title("球面套点电荷", fontsize=10)

    # (b) 圆柱面套带电直线（横截面视角）
    ax = axes[1]
    ax.plot(np.cos(th), np.sin(th), color=SKY, lw=1.6, ls="--")
    ax.plot([0], [0], "o", color=SECONDARY, ms=8, zorder=4)
    ax.text(0.1, 0.12, "+$\\lambda$", color=SECONDARY, fontsize=10, zorder=4)
    for ang in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        _seg_arrow(ax, (0.2 * np.cos(ang), 0.2 * np.sin(ang)),
                   (1.42 * np.cos(ang), 1.42 * np.sin(ang)), PRIMARY, 1.1)
    ax.text(0, -1.62, "圆柱面（截面为圆）\n包住 $\\lambda l$，侧面通量 $=\\lambda l/\\varepsilon_0$",
            ha="center", va="top", fontsize=8.5)
    ax.set_title("圆柱面套带电直线", fontsize=10)

    # (c) 盒面贴带电平面
    ax = axes[2]
    ax.plot([0, 0], [-1.3, 1.3], color=SECONDARY, lw=2.6)
    ax.text(0.12, 1.28, "带电平面 $\\sigma$", color=SECONDARY, fontsize=9, va="top")
    ax.add_patch(mpatch.Rectangle((-0.42, -0.5), 0.84, 1.0, fill=False, edgecolor=SKY, lw=1.6, ls="--"))
    for y in (-0.32, 0.0, 0.32):
        _seg_arrow(ax, (0.1, y), (1.25, y), PRIMARY, 1.1)
        _seg_arrow(ax, (-0.1, y), (-1.25, y), PRIMARY, 1.1)
    ax.text(0.55, -0.62, "高斯盒（两底面 $S$）", ha="left", va="top", fontsize=8.5, color=SKY)
    ax.text(0, -1.62, "盒面高斯面\n包住 $\\sigma S$，两底面通量 $=2ES$",
            ha="center", va="top", fontsize=8.5)
    ax.set_title("盒面贴带电平面", fontsize=10)

    for ax in axes:
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-2.05, 1.55)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.suptitle("选对高斯面：让电场垂直于面、大小处处相等", fontsize=11)
    return save(fig, "1.2", "gauss-surfaces", output_dir)


def _conductor_tip(output_dir: Path | None) -> Path:
    """导体静电平衡：内部场为零、整体等势，尖端曲率小、电荷密、电场强。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    t = np.linspace(0, 2 * np.pi, 600)
    x = 1.25 * np.cos(t)
    y = 0.55 * np.sin(t) * (1 - 0.62 * np.cos(t))
    ax.fill(x, y, color="#E6E6E6", edgecolor="#444444", lw=1.6, zorder=2)
    ax.text(-0.3, 0.06, "导体内 $E=0$", ha="center", va="center", fontsize=10.5, color="#333333", zorder=4)
    ax.text(-0.3, -0.26, "整个导体是等势体", ha="center", va="center", fontsize=9.5, color="#333333", zorder=4)

    dx = np.gradient(x, t)
    dy = np.gradient(y, t)
    ts = [0.0, 0.07, -0.07, 0.14, -0.14, 0.22, -0.22, 0.32, -0.32, 0.45, -0.45,
          0.62, -0.62, 0.82, -0.82, 1.08, -1.08, 1.45, -1.45, 1.9, -1.9, 2.45, -2.45, np.pi]
    for tt in ts:
        i = int(round((tt % (2 * np.pi)) / (2 * np.pi) * (len(t) - 1))) % len(t)
        nx, ny = dy[i], -dx[i]
        norm = np.hypot(nx, ny) or 1.0
        nx, ny = nx / norm, ny / norm
        if nx * x[i] + ny * y[i] < 0:
            nx, ny = -nx, -ny
        length = 0.15 + 0.55 * np.exp(-(tt / 0.42) ** 2)
        _seg_arrow(ax, (x[i] + 0.04 * nx, y[i] + 0.04 * ny),
                   (x[i] + length * nx, y[i] + length * ny), PRIMARY, 1.2)
    for tt in [0.0, 0.12, -0.12, 0.26, -0.26, 0.45, -0.45, 0.75, -0.75, 1.2, -1.2, 1.85, -1.85, 2.5, -2.5]:
        i = int(round((tt % (2 * np.pi)) / (2 * np.pi) * (len(t) - 1))) % len(t)
        ax.text(x[i], y[i], "+", ha="center", va="center", fontsize=9, color=SECONDARY, zorder=5)

    ax.annotate("尖端：曲率半径小\n电荷最密、电场最强", xy=(1.2, 0.16), xytext=(1.42, 0.92),
                fontsize=9, color=SECONDARY, ha="center",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.text(-1.45, -1.12, "净电荷分布在导体外表面，表面电场垂直于表面", fontsize=9, color="#333333")
    ax.set_xlim(-1.6, 2.15)
    ax.set_ylim(-1.3, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("静电平衡：内部场为零，尖端附近电场线最密", fontsize=10)
    return save(fig, "1.2", "conductor-tip", output_dir)


def _dielectric_polarization(output_dir: Path | None) -> Path:
    """平行板间真空与插入介质并排：偶极子取向、束缚电荷、内部场减弱、电容放大。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.8)

    def plates(ax):
        ax.plot([-1.25, 1.25], [1.1, 1.1], color=SECONDARY, lw=3.2)
        ax.plot([-1.25, 1.25], [-1.1, -1.1], color=PRIMARY, lw=3.2)
        ax.text(-1.45, 1.1, "+", fontsize=14, color=SECONDARY, va="center", ha="center")
        ax.text(-1.45, -1.1, "-", fontsize=14, color=PRIMARY, va="center", ha="center")

    # 左：真空
    plates(ax0)
    for x in (-0.85, -0.42, 0.0, 0.42, 0.85):
        _seg_arrow(ax0, (x, 0.98), (x, -0.98), "#555555", 1.1)
    ax0.text(0.0, 1.28, "电场 $E_0=U/d$，电容 $C_0$", ha="center", fontsize=9.5)
    ax0.set_title("真空：均匀电场 $E_0$", fontsize=10)

    # 右：插入介质
    plates(ax1)
    ax1.add_patch(mpatch.Rectangle((-1.05, -0.62), 2.1, 1.24, facecolor="#EAF4FB", edgecolor=SKY, lw=1.3, zorder=1))
    for x in (-0.78, -0.26, 0.26, 0.78):
        for y0 in (-0.3, 0.3):
            ax1.plot([x, x], [y0 - 0.09, y0 + 0.09], color="#666666", lw=1.0, zorder=3)
            ax1.add_patch(mpatch.Circle((x, y0 + 0.13), 0.075, facecolor="#DDEEF8", edgecolor=PRIMARY, lw=1.0, zorder=4))
            ax1.add_patch(mpatch.Circle((x, y0 - 0.13), 0.075, facecolor="#FBE3DC", edgecolor=SECONDARY, lw=1.0, zorder=4))
            ax1.text(x, y0 + 0.13, "-", ha="center", va="center", fontsize=8, color=PRIMARY, zorder=5)
            ax1.text(x, y0 - 0.13, "+", ha="center", va="center", fontsize=8, color=SECONDARY, zorder=5)
    for x in (-0.85, -0.42, 0.0, 0.42, 0.85):
        ax1.text(x, 0.66, "-", ha="center", va="center", fontsize=10, color=PRIMARY, zorder=5)
        ax1.text(x, -0.66, "+", ha="center", va="center", fontsize=10, color=SECONDARY, zorder=5)
    for x in (-0.55, 0.0, 0.55):
        _seg_arrow(ax1, (x, 0.5), (x, -0.5), "#888888", 1.1, style="->", ms=10)
    for x in (-0.85, -0.42, 0.0, 0.42, 0.85):
        _seg_arrow(ax1, (x, 0.98), (x, 0.7), "#555555", 1.1)
        _seg_arrow(ax1, (x, -0.7), (x, -0.98), "#555555", 1.1)
    ax1.text(0.0, 1.28, "内部场减弱：$E=E_0/\\varepsilon_r$，电容 $C=\\varepsilon_r C_0$", ha="center", fontsize=9)
    ax1.set_title("插入介质：偶极子顺场排列，表面出束缚电荷", fontsize=9.5)

    for ax in (ax0, ax1):
        ax.set_xlim(-1.65, 1.55)
        ax.set_ylim(-1.45, 1.45)
        ax.set_aspect("equal")
        ax.axis("off")
    ax0.text(0.0, -1.32, "偶极子：+ 端顺电场向下、- 端朝上", ha="center", fontsize=8.5, color="#555555")
    ax1.text(0.0, -1.32, "上表面束缚负电荷、下表面束缚正电荷，抵消部分外场", ha="center", fontsize=8.5, color="#555555")
    return save(fig, "1.2", "dielectric-polarization", output_dir)


def _equipotential_paths(output_dir: Path | None) -> Path:
    """点电荷的同心等势线与径向电场线正交；A 到 B 走两条路径积分结果相同。"""
    fig, (ax,) = panel_grid(1, width=6.2, height=4.2)
    th = np.linspace(0, 2 * np.pi, 300)
    for r in (0.45, 0.85, 1.25, 1.65):
        ax.plot(r * np.cos(th), r * np.sin(th), color=SKY, lw=1.2, ls="--")
    for ang in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        _seg_arrow(ax, (0.14 * np.cos(ang), 0.14 * np.sin(ang)),
                   (1.78 * np.cos(ang), 1.78 * np.sin(ang)), PRIMARY, 1.0)
    ax.plot([0], [0], "o", color=SECONDARY, ms=8, zorder=4)
    ax.text(0.12, 0.12, "+Q", color=SECONDARY, fontsize=10, zorder=4)

    A = (1.25 * np.cos(np.deg2rad(65)), 1.25 * np.sin(np.deg2rad(65)))
    B = (0.85 * np.cos(np.deg2rad(-35)), 0.85 * np.sin(np.deg2rad(-35)))
    ax.plot([A[0]], [A[1]], "o", color=SECONDARY, ms=7, zorder=5)
    ax.plot([B[0]], [B[1]], "o", color=SECONDARY, ms=7, zorder=5)
    ax.text(A[0] - 0.04, A[1] + 0.13, "A", fontsize=11, color=SECONDARY, ha="center")
    ax.text(B[0] + 0.12, B[1] - 0.1, "B", fontsize=11, color=SECONDARY)

    ax.plot([A[0], B[0]], [A[1], B[1]], color=GREEN, lw=1.9, ls="-", zorder=5)
    ax.annotate("路径 1", xy=(0.6, 0.35), xytext=(-0.1, 0.78), fontsize=9, color=GREEN,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))

    s = np.linspace(0, 1, 120)
    P0, Pc, P2 = np.array(A), np.array([1.62, -0.92]), np.array(B)
    curve = np.outer((1 - s) ** 2, P0) + np.outer(2 * (1 - s) * s, Pc) + np.outer(s ** 2, P2)
    ax.plot(curve[:, 0], curve[:, 1], color=ORANGE, lw=1.9, ls="-.", zorder=5)
    ax.text(1.62, -0.62, "路径 2", color=ORANGE, fontsize=9, ha="left")

    ax.text(0, -2.02, "等势线（蓝虚线，同心圆）与电场线（箭头，径向）处处垂直",
            ha="center", fontsize=9, color="#333333")
    ax.text(0, -2.28, "沿等势线走电场不做功，所以 $U_{AB}=V_A-V_B=\\int_A^B \\mathbf{E}\\cdot d\\mathbf{l}$ 与路径无关",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(-1.95, 1.95)
    ax.set_ylim(-2.45, 1.95)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("点电荷的等势面（同心圆）与电场线（径向）", fontsize=10)
    return save(fig, "1.2", "equipotential-paths", output_dir)


def _biot_savart(output_dir: Path | None) -> Path:
    """电流元三矢量关系，以及直导线、圆环由各电流元叠加而成。"""
    fig, axes = panel_grid(3, width=3.4, height=3.6)

    # (a) 电流元：dl、r、dB
    ax = axes[0]
    _seg_arrow(ax, (-0.7, 0.0), (0.7, 0.0), SECONDARY, 2.0, ms=14)
    ax.text(0.72, -0.06, "$I\\,d\\mathbf{l}$", color=SECONDARY, fontsize=10, va="top")
    P = (0.42, 0.82)
    _seg_arrow(ax, (0.0, 0.0), P, PRIMARY, 1.5)
    ax.text(0.24, 0.52, "$\\hat{\\mathbf{r}}$", color=PRIMARY, fontsize=11)
    _out_page(ax, P[0] + 0.16, P[1] + 0.05, 0.12)
    ax.text(P[0] + 0.32, P[1] + 0.12, "$d\\mathbf{B}$ 出纸面", color=ACCENT, fontsize=9.5, va="center")
    ax.text(0.0, -0.42, "$d\\mathbf{B}\\propto Id\\mathbf{l}\\times\\hat{\\mathbf{r}}$", ha="center", fontsize=9.5)
    ax.text(0.0, -0.78, "$d\\mathbf{B}$ 垂直于 $d\\mathbf{l}$ 与 $\\hat{\\mathbf{r}}$\n组成的平面（右手螺旋）",
            ha="center", va="top", fontsize=8.5, color="#333333")
    ax.set_title("电流元的磁场", fontsize=10)

    # (b) 直导线：各电流元叠加成同心圆
    ax = axes[1]
    ax.plot([0, 0], [-1.15, 1.15], color=SECONDARY, lw=2.2)
    _seg_arrow(ax, (0, 0.55), (0, 1.3), SECONDARY, 1.8, ms=14)
    ax.text(0.1, 1.22, "I", color=SECONDARY, fontsize=11)
    Px = (0.95, 0.0)
    for y in (-0.6, 0.0, 0.6):
        ax.plot([0.03, Px[0]], [y, 0.0], color=GREY, lw=0.9, ls=":")
        ax.plot([0.06], [y], "o", color=SECONDARY, ms=4)
    _into_page(ax, Px[0] + 0.02, Px[1], 0.13)
    ax.text(Px[0] + 0.18, -0.3, "$d\\mathbf{B}$ 都指向纸内\n叠加成同心圆切向", fontsize=8.5, color=ACCENT, ha="left")
    arc = np.linspace(-np.deg2rad(58), np.deg2rad(58), 80)
    ax.plot(0.95 * np.cos(arc), 0.95 * np.sin(arc), color=ACCENT, lw=1.6, ls="--")
    ax.text(0.0, -1.32, "整根导线：沿导线积分，各电流元贡献叠加", ha="center", va="top", fontsize=8.5, color="#333333")
    ax.set_title("直导线：电流元逐个叠加", fontsize=10)

    # (c) 圆环：轴线上的磁场
    ax = axes[2]
    ax.add_patch(mpatch.Ellipse((0, 0), 1.9, 0.58, fill=False, edgecolor=SECONDARY, lw=2.0))
    _seg_arrow(ax, (-0.35, -0.275), (0.35, -0.275), SECONDARY, 1.6, ms=12)
    _seg_arrow(ax, (0.35, 0.275), (-0.35, 0.275), SECONDARY, 1.6, ms=12)
    _seg_arrow(ax, (0.95, -0.1), (0.95, 0.1), SECONDARY, 1.6, ms=12)
    _seg_arrow(ax, (-0.95, 0.1), (-0.95, -0.1), SECONDARY, 1.6, ms=12)
    ax.plot([0, 0], [-0.75, 0.95], color=GREY, lw=0.9, ls=":")
    _seg_arrow(ax, (0, 0.12), (0, 0.9), PRIMARY, 2.0, ms=14)
    ax.text(0.1, 0.62, "$\\mathbf{B}$", color=PRIMARY, fontsize=11)
    ax.text(0.0, -0.95, "圆环：各电流元在轴线上同向叠加\n方向由右手螺旋定", ha="center", va="top", fontsize=8.5, color="#333333")
    ax.set_title("圆环电流：轴线上的磁场", fontsize=10)

    for ax in axes:
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.65, 1.4)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "biot-savart", output_dir)


def _vortex_displacement(output_dir: Path | None) -> Path:
    """左：变化磁场激发闭合涡旋电场；右：电容充电时变化电场产生磁场。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.9)

    # 左：涡旋电场
    th = np.linspace(0, 2 * np.pi, 300)
    for r, lw in ((0.62, 1.2), (1.0, 1.6)):
        ax0.plot(r * np.cos(th), r * np.sin(th), color=GREEN, lw=lw)
    for ang in np.deg2rad([30, 150, 210, 330]):
        r = 1.0
        a0, a1 = ang, ang + np.deg2rad(22)
        _seg_arrow(ax0, (r * np.cos(a0), r * np.sin(a0)), (r * np.cos(a1), r * np.sin(a1)), GREEN, 1.6, ms=12)
    for x, y in ((0, 0), (-0.32, 0.25), (0.3, 0.28), (-0.28, -0.3), (0.3, -0.26)):
        _into_page(ax0, x, y, 0.09, color=SECONDARY, lw=1.3)
    ax0.text(0.0, 1.18, "$B$ 向纸内且随时间增大", ha="center", fontsize=9.5, color=SECONDARY)
    ax0.text(0.0, -1.2, "变化的磁场激发闭合的环形电场线\n（无起点终点，非保守场）",
             ha="center", va="top", fontsize=9, color="#333333")
    ax0.text(0.0, -1.72, "$\\oint_C \\mathbf{E}\\cdot d\\mathbf{l}=-\\int_S\\frac{\\partial \\mathbf{B}}{\\partial t}\\cdot d\\mathbf{S}$",
             ha="center", va="top", fontsize=9.5)
    ax0.set_title("涡旋电场：变化的磁场生电场", fontsize=10)

    # 右：位移电流
    ax1.plot([-0.95, 0.95], [0.85, 0.85], color=SECONDARY, lw=3.2)
    ax1.plot([-0.95, 0.95], [-0.85, -0.85], color=PRIMARY, lw=3.2)
    ax1.text(-1.12, 0.85, "+", fontsize=14, color=SECONDARY, va="center", ha="center")
    ax1.text(-1.12, -0.85, "-", fontsize=14, color=PRIMARY, va="center", ha="center")
    ax1.plot([-0.95, -1.6, -1.6], [0.85, 0.85, 0.25], color="#333333", lw=1.6)
    ax1.plot([-0.95, -1.6, -1.6], [-0.85, -0.85, -0.25], color="#333333", lw=1.6)
    ax1.plot([-1.6, -1.6], [0.25, -0.25], color="#333333", lw=1.6)
    ax1.plot([-1.75, -1.45], [0.12, 0.12], color="#333333", lw=2.0)
    ax1.plot([-1.68, -1.52], [-0.12, -0.12], color="#333333", lw=2.6)
    ax1.text(-1.85, 0.0, "电源", ha="right", va="center", fontsize=8.5, color="#333333")
    _seg_arrow(ax1, (-1.35, 0.85), (-0.55, 0.85), ORANGE, 1.6, ms=12)
    ax1.text(-0.95, 0.98, "充电电流 $i$", ha="center", fontsize=8.5, color=ORANGE)
    _seg_arrow(ax1, (-0.55, -0.85), (-1.35, -0.85), ORANGE, 1.6, ms=12)
    for x in (-0.62, 0.62):
        _seg_arrow(ax1, (x, 0.74), (x, -0.74), "#555555", 1.1)
    ax1.text(0.7, 0.3, "$E$", ha="left", va="center", fontsize=10, color="#555555")
    _seg_arrow(ax1, (0.0, 0.62), (0.0, -0.62), ORANGE, 2.2, ms=14)
    ax1.text(-0.08, 0.0, "$J_D$", ha="right", va="center", fontsize=11, color=ORANGE)
    ax1.add_patch(mpatch.Ellipse((0, 0), 1.15, 0.34, fill=False, edgecolor=GREEN, lw=1.5))
    _seg_arrow(ax1, (-0.25, -0.17), (0.25, -0.17), GREEN, 1.5, ms=12)
    _seg_arrow(ax1, (0.25, 0.17), (-0.25, 0.17), GREEN, 1.5, ms=12)
    ax1.text(0.0, 1.18, "极板间无电荷穿过，但 $E$ 在增强", ha="center", fontsize=9.5, color="#333333")
    ax1.text(0.0, -1.2, "变化的电场等效为位移电流\n$J_D=\\varepsilon_0\\,\\partial E/\\partial t$，其周围产生环形磁场",
             ha="center", va="top", fontsize=9, color="#333333")
    ax1.set_title("位移电流：变化的电场生磁场", fontsize=10)

    for ax in (ax0, ax1):
        ax.set_xlim(-1.75, 1.55)
        ax.set_ylim(-2.0, 1.4)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "vortex-displacement", output_dir)


def _solenoid_inductance(output_dir: Path | None) -> Path:
    """无限长螺线管：管内均匀 B，把 Φ=NBS 中的 N、l、S、B 逐个标到图上。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    x0, x1, rad = -1.7, 1.7, 0.5
    ax.plot([x0, x1], [rad, rad], color=SECONDARY, lw=1.8)
    ax.plot([x0, x1], [-rad, -rad], color=SECONDARY, lw=1.8)
    for x in np.arange(x0 + 0.1, x1 - 0.05, 0.18):
        ax.plot([x, x + 0.09], [rad, -rad], color=SECONDARY, lw=1.0, alpha=0.85)
    ax.add_patch(mpatch.Ellipse((x0, 0), 0.24, 2 * rad, fill=False, edgecolor=SECONDARY, lw=1.6))
    ax.add_patch(mpatch.Ellipse((x1, 0), 0.24, 2 * rad, facecolor="#EAF4FB", edgecolor=SECONDARY, lw=1.6, zorder=3))
    for y in (-0.22, 0.0, 0.22):
        _seg_arrow(ax, (-1.2, y), (1.2, y), PRIMARY, 1.2)
    ax.text(-0.45, 0.74, "管内：$B=\\mu_0 n I$（均匀）", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(1.4, 0.74, "管外：$B\\approx 0$", ha="center", fontsize=9, color="#555555")

    # 尺寸标注：l、S、N、n
    _seg_arrow(ax, (x0, -0.82), (x1, -0.82), GREY, 1.0, style="<->", ms=10)
    ax.text(0.0, -0.9, "$l$", ha="center", va="top", fontsize=10)
    ax.annotate("", xy=(x1 + 0.15, 0.02), xytext=(1.95, 0.02),
                arrowprops=dict(arrowstyle="->", color=SKY, lw=1.1))
    ax.text(1.97, 0.02, "截面积 $S$", fontsize=9, color=SKY, va="center")
    ax.annotate("", xy=(-1.1, 0.5), xytext=(-1.55, 1.02),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.text(-1.6, 1.06, "总匝数 $N=nl$，单位长度匝数 $n$", fontsize=9, color="#333333", ha="left")
    ax.text(0.0, -1.22, "$\\Phi=NBS=(nl)(\\mu_0 n I)S=\\mu_0 n^2 l S I$", ha="center", va="top", fontsize=9.5)
    ax.text(0.0, -1.58, "$L=\\Phi/I=\\mu_0 n^2 l S=\\mu_0 n^2 V$", ha="center", va="top", fontsize=10)
    ax.set_xlim(-1.85, 2.6)
    ax.set_ylim(-1.85, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("长直螺线管：几何量如何拼出自感 $L$", fontsize=10)
    return save(fig, "1.2", "solenoid-inductance", output_dir)


def _maxwell_map(output_dir: Path | None) -> Path:
    """四个方程“谁生谁”关系框图（A5）。"""
    nodes = flow_nodes([
        ("q", "电荷", "start"),
        ("j", "电流", "start"),
        ("e", "电场 E", "box"),
        ("b", "磁场 B", "box"),
        ("mono", "磁单极子（不存在）", "io"),
    ])
    edges = [
        ("q", "e", "发散：高斯定理（电）"),
        ("j", "b", "环绕：安培定律"),
        ("e", "b", "变化时环绕：位移电流"),
        ("b", "e", "变化时环绕：法拉第定律（负号）"),
        ("mono", "b", "无源：div B = 0", {"style": "dashed", "color": GREY}),
    ]
    src = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": "0.4", "ranksep": "0.5"})
    return save_dot(src, "1.2", "maxwell-map", output_dir)


def _coulomb_field(output_dir: Path | None) -> Path:
    """库仑定律：同号相斥与平方反比曲线。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.2, height=3.4)

    ax0.plot([-0.7], [0], "o", color=SECONDARY, ms=9)
    ax0.plot([0.7], [0], "o", color=SECONDARY, ms=9)
    ax0.text(-0.7, -0.16, "$q_1$", ha="center", va="top", fontsize=11, color=SECONDARY)
    ax0.text(0.7, -0.16, "$q_2$", ha="center", va="top", fontsize=11, color=SECONDARY)
    _seg_arrow(ax0, (-0.56, 0.0), (-1.28, 0.0), PRIMARY, 2.0, ms=14)
    _seg_arrow(ax0, (0.56, 0.0), (1.28, 0.0), PRIMARY, 2.0, ms=14)
    ax0.text(-1.28, 0.16, "$\\mathbf{F}$", color=PRIMARY, fontsize=11, ha="center")
    ax0.text(1.28, 0.16, "$\\mathbf{F}$", color=PRIMARY, fontsize=11, ha="center")
    _seg_arrow(ax0, (-0.7, -0.6), (0.7, -0.6), GREY, 1.0, style="<->", ms=10)
    ax0.text(0.0, -0.7, "$r$", ha="center", va="top", fontsize=11)
    ax0.text(0, 0.72, "同号相斥，异号相吸", ha="center", fontsize=9.5, color="#333333")
    ax0.text(0, -1.05, "力沿两电荷连线，$F\\propto q_1q_2/r^2$", ha="center", fontsize=9)
    ax0.set_xlim(-1.55, 1.55)
    ax0.set_ylim(-1.2, 1.05)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("两个点电荷之间的力", fontsize=10)

    r = np.linspace(0.42, 3.0, 400)
    ax1.plot(r, 1 / r**2, color=PRIMARY, lw=2.0)
    for rv, fv, txt, off, ha in ((1.0, 1.0, "r=1：F=1", (-10, 8), "right"),
                                 (2.0, 0.25, "r=2：F=1/4", (8, 8), "left"),
                                 (3.0, 1 / 9, "r=3：F=1/9", (-6, 12), "right")):
        ax1.plot([rv], [fv], "o", color=SECONDARY, ms=6)
        ax1.annotate(txt, xy=(rv, fv), xytext=off, textcoords="offset points", fontsize=9,
                     color=SECONDARY, ha=ha)
    ax1.annotate("距离翻倍，力只剩四分之一", xy=(1.96, 0.27), xytext=(0.22, 0.8), fontsize=9, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_xlim(0, 3.15)
    ax1.set_ylim(0, 1.15)
    ax1.set_xlabel("距离 r（相对单位）")
    ax1.set_ylabel("库仑力 F（相对单位）")
    ax1.grid(True, ls="--")
    ax1.set_title("平方反比：距离翻倍，力只剩四分之一", fontsize=10)
    return save(fig, "1.2", "coulomb-field", output_dir)


def _test_charge_field(output_dir: Path | None) -> Path:
    """电场强度：把力摊到单位试探电荷上，F 与 q 成正比、斜率就是 E。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.2, height=3.5)

    ax0.plot([0], [0], "o", color=SECONDARY, ms=10, zorder=4)
    ax0.text(0.14, -0.18, "$+Q$", color=SECONDARY, fontsize=11)
    for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        _seg_arrow(ax0, (0.22 * np.cos(ang), 0.22 * np.sin(ang)),
                   (1.5 * np.cos(ang), 1.5 * np.sin(ang)), PRIMARY, 1.0, ms=10)
    ang = np.deg2rad(24)
    P = (0.92 * np.cos(ang), 0.92 * np.sin(ang))
    ax0.plot([P[0]], [P[1]], "o", color=ORANGE, ms=8, zorder=5)
    ax0.text(P[0] + 0.04, P[1] - 0.26, "$+q$", color=ORANGE, fontsize=10)
    _seg_arrow(ax0, P, (P[0] + 0.48 * np.cos(ang), P[1] + 0.48 * np.sin(ang)), SECONDARY, 2.0, ms=14)
    ax0.text(P[0] + 0.5 * np.cos(ang) + 0.04, P[1] + 0.5 * np.sin(ang) + 0.1, "$\\mathbf{F}$",
             color=SECONDARY, fontsize=11)
    ax0.text(0, -1.65, "把试探电荷 $+q$ 放在某点测受力\n$\\mathbf{E}=\\mathbf{F}/q$，方向与正电荷受力相同",
             ha="center", va="top", fontsize=9, color="#333333")
    ax0.set_xlim(-1.65, 1.65)
    ax0.set_ylim(-2.15, 1.6)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("用试探电荷测电场", fontsize=10)

    q = np.linspace(0, 3.0, 50)
    ax1.plot(q, 0.5 * q, color=PRIMARY, lw=2.0)
    for qv in (1, 2, 3):
        ax1.plot([qv], [0.5 * qv], "o", color=SECONDARY, ms=6)
    ax1.text(1.75, 0.5, "斜率 = $E$", color=PRIMARY, fontsize=10.5)
    ax1.text(0.1, 1.25, "同一点换不同 $q$，$F/q$ 不变", fontsize=9, color="#333333")
    ax1.set_xlim(0, 3.15)
    ax1.set_ylim(0, 1.7)
    ax1.set_xlabel("试探电荷 q（相对单位）")
    ax1.set_ylabel("受力 F（相对单位）")
    ax1.grid(True, ls="--")
    ax1.set_title("F 与 q 成正比，斜率就是 E", fontsize=10)
    return save(fig, "1.2", "test-charge-field", output_dir)


def _dielectric_cap(output_dir: Path | None) -> Path:
    """常见介质的相对介电常数：电容按 εr 倍放大（正文表格数值）。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.4)
    mats = ["真空", "空气", "二氧化硅", "氮化硅", "水"]
    vals = [1.0, 1.0006, 3.9, 7.5, 80.0]
    colors = [GREY, GREY, PRIMARY, PRIMARY, SECONDARY]
    y = np.arange(len(mats))
    ax.barh(y, vals, color=colors, height=0.55)
    ax.set_xscale("log")
    ax.set_xlim(0.8, 200)
    ax.set_yticks(y, mats)
    for yi, v in zip(y, vals):
        ax.text(v * 1.15, yi, ("%g" % v), va="center", fontsize=9)
    ax.set_xlabel("相对介电常数 $\\varepsilon_r$（对数刻度）\n芯片介质层二氧化硅 $\\varepsilon_r=3.9$；换成水介质，电容是真空的 80 倍")
    ax.grid(True, which="both", axis="x", ls="--")
    ax.set_title("同一几何下 $C=\\varepsilon_r C_0$：介质把电容放大 $\\varepsilon_r$ 倍", fontsize=10)
    return save(fig, "1.2", "dielectric-cap", output_dir)


def _ampere_force(output_dir: Path | None) -> Path:
    """安培力：三矢量方向与 F=BIL sinθ 的正弦规律。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.6)

    for x in (-0.95, -0.45, 0.45, 0.95):
        _seg_arrow(ax0, (x, -0.85), (x, 0.85), SKY, 1.1, ms=10)
    ax0.text(1.0, 0.92, "$\\mathbf{B}$", color=SKY, fontsize=11, ha="center")
    th = np.deg2rad(55)
    u = (np.sin(th), np.cos(th))
    ax0.plot([-0.82 * u[0], 0.82 * u[0]], [-0.82 * u[1], 0.82 * u[1]], color=SECONDARY, lw=3.2)
    _seg_arrow(ax0, (0.6 * u[0], 0.6 * u[1]), (0.95 * u[0], 0.95 * u[1]), SECONDARY, 2.0, ms=14)
    ax0.text(1.02 * u[0] + 0.06, 1.02 * u[1], "$I$", color=SECONDARY, fontsize=11)
    ax0.add_patch(mpatch.Arc((0, 0), 0.9, 0.9, theta1=35, theta2=90, color="#333333", lw=1.1))
    ax0.text(0.28, 0.48, "$\\theta$", fontsize=11, color="#333333")
    _out_page(ax0, 0.0, 0.0, 0.12, color=ACCENT)
    ax0.text(0.12, -0.4, "$\\mathbf{F}$ 出纸面", ha="left", va="top", fontsize=9.5, color=ACCENT)
    ax0.text(0, -1.15, "$F=BIL\\sin\\theta$，$\\theta$ 是电流与磁场的夹角\n$\\mathbf{F}$ 垂直于 $\\mathbf{B}$ 与导线所在平面",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax0.set_xlim(-1.35, 1.35)
    ax0.set_ylim(-1.7, 1.15)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("三矢量方向：叉积定方向", fontsize=10)

    deg = np.linspace(0, 180, 300)
    ax1.plot(deg, np.sin(np.deg2rad(deg)), color=PRIMARY, lw=2.0)
    for d in (0, 90, 180):
        ax1.plot([d], [np.sin(np.deg2rad(d))], "o", color=SECONDARY, ms=6)
    ax1.annotate("垂直：$F=BIL$", xy=(90, 1.0), xytext=(98, 0.78), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(4, 0.18, "平行：$F=0$", fontsize=9, color="#555555")
    ax1.text(176, 0.18, "反平行：$F=0$", fontsize=9, color="#555555", ha="right")
    ax1.set_xticks([0, 45, 90, 135, 180], ["$0^\\circ$", "$45^\\circ$", "$90^\\circ$", "$135^\\circ$", "$180^\\circ$"])
    ax1.set_xlim(0, 180)
    ax1.set_ylim(-0.06, 1.16)
    ax1.set_xlabel("电流与磁场的夹角 $\\theta$")
    ax1.set_ylabel("相对大小 $F/(BIL)$")
    ax1.grid(True, ls="--")
    ax1.set_title("安培力随夹角按正弦变化", fontsize=10)
    return save(fig, "1.2", "ampere-force", output_dir)


def _flux_surface(output_dir: Path | None) -> Path:
    """磁通量：穿过曲面的条数等于 BS cosθ，θ 是法线与磁场的夹角。"""
    fig, axes = panel_grid(3, width=3.2, height=3.0)
    for ax, phi_deg, title, cap in (
        (axes[0], 0.0, "$\\theta=0^\\circ$：正对磁场", "$\\Phi=BS$（全部穿过）"),
        (axes[1], 60.0, "$\\theta=60^\\circ$：斜放", "$\\Phi=0.5\\,BS$（一半穿过）"),
        (axes[2], 90.0, "$\\theta=90^\\circ$：平行磁场", "$\\Phi=0$（没有穿过）"),
    ):
        for y in (-0.6, -0.3, 0.3, 0.6):
            _seg_arrow(ax, (-1.35, y), (1.35, y), SKY, 1.0, ms=9)
        phi = np.deg2rad(phi_deg)
        d = (np.sin(phi), np.cos(phi))
        ax.plot([-0.75 * d[0], 0.75 * d[0]], [-0.75 * d[1], 0.75 * d[1]], color=SECONDARY, lw=3.0, zorder=4)
        n = (np.cos(phi), -np.sin(phi))
        _seg_arrow(ax, (0, 0), (0.6 * n[0], 0.6 * n[1]), GREEN, 1.6, ms=12)
        ax.text(0.82 * n[0] + 0.05, 0.82 * n[1] + 0.04, "$\\mathbf{n}$", color=GREEN, fontsize=10, ha="center")
        if phi_deg > 0:
            ax.add_patch(mpatch.Arc((0, 0), 0.7, 0.7, theta1=-phi_deg, theta2=0, color="#333333", lw=1.1))
            ax.text(0.42 * np.cos(phi / 2), -0.42 * np.sin(phi / 2) - 0.12, "$\\theta$", fontsize=10,
                    color="#333333", ha="center")
        ax.text(0, -1.02, cap, ha="center", va="top", fontsize=9, color="#333333")
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.4, 0.85)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    fig.text(0.5, 0.01, "$\\theta$ 是曲面法线 $\\mathbf{n}$ 与磁场 $\\mathbf{B}$ 的夹角：$\\Phi_B=BS\\cos\\theta$", ha="center", fontsize=9.5)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return save(fig, "1.2", "flux-surface", output_dir)


def _faraday_flux(output_dir: Path | None) -> Path:
    """法拉第定律：Φ 的斜率决定感应电动势，负号表示反抗变化。"""
    fig, (ax0, ax1) = panel_grid(2, ncols=1, width=7.4, height=2.6)
    t = np.linspace(0, 4, 800)
    phi = np.where(t <= 1, t, np.where(t <= 2, 1.0, np.where(t <= 3, 3 - t, 0.0)))
    ax0.plot(t, phi, color=PRIMARY, lw=2.0)
    ax0.axhline(0, color=GREY, lw=0.8)
    for tt in (1, 2, 3):
        ax0.axvline(tt, color=GREY, ls=":", lw=0.9)
    ax0.text(0.5, 1.1, "增加", ha="center", fontsize=9, color=SECONDARY)
    ax0.text(1.5, 1.1, "不变", ha="center", fontsize=9, color="#555555")
    ax0.text(2.5, 1.1, "减少", ha="center", fontsize=9, color=SECONDARY)
    ax0.text(3.5, 0.14, "不变", ha="center", fontsize=9, color="#555555")
    ax0.set_xlim(0, 4)
    ax0.set_ylim(-0.15, 1.32)
    ax0.set_xticks([0, 1, 2, 3, 4], ["0", "1", "2", "3", "4"])
    ax0.set_ylabel("磁通量 $\\Phi_B$（相对）")
    ax0.grid(True, ls="--")
    ax0.set_title("磁通量随时间变化：看曲线斜率", fontsize=10)

    for t0, t1, v in ((0, 1, -1.0), (1, 2, 0.0), (2, 3, 1.0), (3, 4, 0.0)):
        ax1.plot([t0, t1], [v, v], color=SECONDARY, lw=2.2)
    for tt in (1, 2, 3):
        ax1.axvline(tt, color=GREY, ls=":", lw=0.9)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.text(0.5, -0.72, "反抗增加：$-1$", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(1.5, 0.18, "变化率为零：$0$", ha="center", fontsize=9, color="#555555")
    ax1.text(2.5, 0.62, "反抗减少：$+1$", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(3.5, 0.18, "$0$", ha="center", fontsize=9, color="#555555")
    ax1.set_xlim(0, 4)
    ax1.set_ylim(-1.35, 1.35)
    ax1.set_yticks([-1, 0, 1], ["-1", "0", "+1"])
    ax1.set_xticks([0, 1, 2, 3, 4], ["0", "1", "2", "3", "4"])
    ax1.set_xlabel("时间（相对单位）")
    ax1.set_ylabel("$\\mathcal{E}$（相对）")
    ax1.grid(True, ls="--")
    ax1.set_title("感应电动势 $\\mathcal{E}=-d\\Phi_B/dt$：斜率越陡，电动势越大", fontsize=10)
    return save(fig, "1.2", "faraday-flux", output_dir)


def _motional_induced(output_dir: Path | None) -> Path:
    """动生电动势（导体棒切割磁感线）与感生电动势（回路不动、磁场变化）并排。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.7)

    ax0.plot([-1.3, 1.2], [0.55, 0.55], color="#333333", lw=2.0)
    ax0.plot([-1.3, 1.2], [-0.55, -0.55], color="#333333", lw=2.0)
    ax0.plot([-1.3, -1.3], [-0.55, 0.55], color="#333333", lw=2.0)
    xr = 0.3
    ax0.plot([xr, xr], [-0.55, 0.55], color=SECONDARY, lw=3.2)
    _seg_arrow(ax0, (xr, 0.0), (xr + 0.55, 0.0), GREEN, 2.0, ms=14)
    ax0.text(xr + 0.3, 0.15, "$\\mathbf{v}$", color=GREEN, fontsize=11)
    for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
        for y in (-0.3, 0.3):
            _into_page(ax0, x, y, 0.075, color=PRIMARY, lw=1.1)
    ax0.text(-1.25, 0.82, "$\\mathbf{B}$ 向纸内", fontsize=9.5, color=PRIMARY)
    ax0.text(xr, 0.66, "+", color=SECONDARY, fontsize=13, ha="center")
    ax0.text(xr, -0.66, "-", color=PRIMARY, fontsize=13, ha="center", va="top")
    ax0.text(0.0, -1.05, "导体棒切割磁感线：洛伦兹力把电荷推向两端\n$\\mathcal{E}=BLv$，回路面积增大、磁通增大",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax0.set_title("动生电动势：导体在磁场中运动", fontsize=10)

    th = np.linspace(0, 2 * np.pi, 300)
    ax1.plot(0.85 * np.cos(th), 0.85 * np.sin(th), color=SECONDARY, lw=2.2)
    _seg_arrow(ax1, (0.85 * np.cos(np.deg2rad(-58)), 0.85 * np.sin(np.deg2rad(-58))),
               (0.85 * np.cos(np.deg2rad(-38)), 0.85 * np.sin(np.deg2rad(-38))), ORANGE, 1.8, ms=13)
    ax1.text(0.62, -1.0, "感应电流", color=ORANGE, fontsize=8.8, ha="center")
    for x, y in ((-0.32, 0.28), (0.32, 0.28), (0.0, 0.0), (-0.32, -0.28), (0.32, -0.28)):
        _into_page(ax1, x, y, 0.08, color=PRIMARY, lw=1.1)
    ax1.plot(0.45 * np.cos(th), 0.45 * np.sin(th), color=GREEN, lw=1.3, ls="--")
    _seg_arrow(ax1, (0.45 * np.cos(np.deg2rad(165)), 0.45 * np.sin(np.deg2rad(165))),
               (0.45 * np.cos(np.deg2rad(192)), 0.45 * np.sin(np.deg2rad(192))), GREEN, 1.5, ms=12)
    ax1.text(0.0, 1.06, "$\\mathbf{B}$ 向纸内且随时间增大", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(0.0, -1.05, "回路不动、磁场变化：涡旋电场推动电荷\n$\\mathcal{E}=-\\int_S\\frac{\\partial \\mathbf{B}}{\\partial t}\\cdot d\\mathbf{S}$",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax1.set_title("感生电动势：磁场随时间变化", fontsize=10)

    for ax in (ax0, ax1):
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.55, 1.2)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "motional-induced", output_dir)


def _self_mutual(output_dir: Path | None) -> Path:
    """自感（磁通全由自身电流产生）与互感（共享磁通连接两个线圈）。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.6)

    def coil(ax, x0, y0, turns, dx, rx, ry, color):
        for k in range(turns):
            ax.add_patch(mpatch.Ellipse((x0 + k * dx, y0), 2 * rx, 2 * ry, fill=False, edgecolor=color, lw=2.0))

    coil(ax0, -0.45, 0, 4, 0.3, 0.15, 0.5, SECONDARY)
    ax0.plot([-1.25, -0.6], [0, 0], color="#333333", lw=1.6)
    ax0.plot([0.6, 1.25], [0, 0], color="#333333", lw=1.6)
    _seg_arrow(ax0, (-1.15, 0), (-0.72, 0), ORANGE, 1.8, ms=13)
    ax0.text(-0.95, 0.16, "$i$", color=ORANGE, fontsize=11, ha="center")
    for y in (-0.2, 0.0, 0.2):
        _seg_arrow(ax0, (-0.5, y), (0.5, y), GREEN, 1.1, ms=9)
    ax0.text(0.0, 0.64, "磁通全由自身电流产生", ha="center", fontsize=8.8, color=GREEN)
    ax0.text(0.0, -0.72, "自感：电流变化时顶出反向电动势\n$\\mathcal{E}_L=-L\\,di/dt$",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax0.set_title("自感：自己变化、自己反抗", fontsize=10)

    coil(ax1, -0.95, 0, 3, 0.28, 0.14, 0.45, SECONDARY)
    coil(ax1, 0.45, 0, 3, 0.28, 0.14, 0.45, SECONDARY)
    ax1.text(-0.67, 0.62, "线圈 1", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(0.73, 0.62, "线圈 2", ha="center", fontsize=9, color=SECONDARY)
    for y in (-0.2, 0.0, 0.2):
        ax1.plot([-1.15, 1.0], [y, y], color=GREEN, lw=1.2)
        _seg_arrow(ax1, (0.9, y), (1.2, y), GREEN, 1.2, ms=10)
    ax1.text(-0.05, 0.28, "共享磁通", color=GREEN, fontsize=8.5, ha="center")
    s = np.linspace(0, 1, 60)
    ax1.plot(-0.67 + 1.4 * s, 0.5 + 0.38 * np.sin(np.pi * s), color=GREY, lw=1.1, ls="--")
    ax1.text(0.03, 0.95, "漏磁", color=GREY, fontsize=8.5, ha="center")
    ax1.text(0.0, -0.72, "互感：一个线圈的电流变化经共享磁通传到另一个\n$\\mathcal{E}_{21}=-M\\,di_1/dt$，$M=k\\sqrt{L_1L_2}$",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax1.set_title("互感：两个线圈共享磁通", fontsize=10)

    for ax in (ax0, ax1):
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.25, 1.1)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "self-mutual", output_dir)


def _parallel_plate_cap(output_dir: Path | None) -> Path:
    """平行板电容器：E=σ/ε → U=Ed → C=εS/d 的几何来源。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    ax.add_patch(mpatch.Rectangle((-1.2, -0.85), 2.4, 1.7, facecolor="#EAF4FB", edgecolor=SKY, lw=1.3))
    ax.plot([-1.2, 1.2], [0.9, 0.9], color=SECONDARY, lw=3.2)
    ax.plot([-1.2, 1.2], [-0.9, -0.9], color=PRIMARY, lw=3.2)
    ax.text(-1.42, 0.9, "+Q", fontsize=10.5, color=SECONDARY, va="center", ha="center")
    ax.text(-1.42, -0.9, "-Q", fontsize=10.5, color=PRIMARY, va="center", ha="center")
    for x in (-0.85, -0.42, 0.42, 0.85):
        _seg_arrow(ax, (x, 0.8), (x, -0.8), "#555555", 1.1)
    ax.text(0.0, 0.0, "介质 $\\varepsilon$", ha="center", va="center", fontsize=9.5, color="#333333")
    _seg_arrow(ax, (1.45, -0.9), (1.45, 0.9), GREY, 1.0, style="<->", ms=10)
    ax.text(1.55, 0.0, "$d$", fontsize=11, va="center")
    ax.text(0.0, 1.12, "极板面积 $S$，间距 $d$，忽略边缘效应", ha="center", fontsize=9, color="#333333")
    ax.text(0.0, -1.12, "$E=\\frac{\\sigma}{\\varepsilon}=\\frac{Q}{\\varepsilon S}$  $\\to$  $U=Ed=\\frac{Qd}{\\varepsilon S}$  $\\to$  $C=\\frac{Q}{U}=\\frac{\\varepsilon S}{d}$",
            ha="center", va="top", fontsize=10)
    ax.set_xlim(-1.75, 1.8)
    ax.set_ylim(-1.65, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("平行板电容器：先求 E，再求 U，最后得 C", fontsize=10)
    return save(fig, "1.2", "parallel-plate-cap", output_dir)


def _cyclotron_example(output_dir: Path | None) -> Path:
    """算一遍：电子在 0.01 T 磁场中 r≈0.57 mm、T≈3.6 ns（正文数值）。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.6)
    th = np.linspace(0, 2 * np.pi, 300)
    ax0.plot(np.cos(th), np.sin(th), color=GREY, lw=1.6)
    for x, y in ((0, 0), (-0.45, 0.4), (0.45, 0.4), (-0.45, -0.4), (0.45, -0.4)):
        _into_page(ax0, x, y, 0.08, color=PRIMARY, lw=1.1)
    ang = np.deg2rad(140)
    P = (np.cos(ang), np.sin(ang))
    tang = (np.sin(ang), -np.cos(ang))  # 电子在向纸内的磁场中顺时针转
    ax0.plot([P[0]], [P[1]], "o", color=SECONDARY, ms=8, zorder=5)
    _seg_arrow(ax0, P, (P[0] + 0.5 * tang[0], P[1] + 0.5 * tang[1]), GREEN, 1.8, ms=13)
    ax0.text(P[0] + 0.58 * tang[0], P[1] + 0.58 * tang[1] + 0.08, "$\\mathbf{v}$", color=GREEN, fontsize=11)
    _seg_arrow(ax0, P, (0.55 * P[0], 0.55 * P[1]), SECONDARY, 1.8, ms=13)
    ax0.text(0.15, 0.72, "$\\mathbf{F}=qvB$", color=SECONDARY, fontsize=9.5)
    ax0.annotate("$r\\approx 0.57$ mm", xy=(0.0, -1.0), xytext=(0.0, -1.32), ha="center", fontsize=9.5, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax0.text(0.0, 1.38, "$B=0.01$ T 向纸内，$v=1.0\\times 10^6$ m/s", ha="center", fontsize=9)
    ax0.text(0.0, -1.66, "周期 $T\\approx 3.6$ ns（与速度无关）", ha="center", fontsize=9.5)
    ax0.set_xlim(-1.45, 1.45)
    ax0.set_ylim(-1.85, 1.62)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("电子在匀强磁场中做圆周运动", fontsize=10)

    v = np.linspace(0, 2e6, 100)
    r_mm = 9.11e-31 * v / (1.6e-19 * 0.01) * 1e3
    ax1.plot(v / 1e6, r_mm, color=PRIMARY, lw=2.0)
    ax1.plot([1.0], [0.569], "o", color=SECONDARY, ms=7)
    ax1.annotate("$v=1.0\\times 10^6$ m/s\n$r\\approx 0.57$ mm", xy=(1.0, 0.569), xytext=(1.12, 0.3),
                 fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.12, 0.95, "周期 $T=\\frac{2\\pi m}{qB}$ 与 v 无关", fontsize=9.5, color="#333333")
    ax1.set_xlim(0, 2.05)
    ax1.set_ylim(0, 1.25)
    ax1.set_xlabel("速度 v（$10^6$ m/s）")
    ax1.set_ylabel("回旋半径 r（mm）")
    ax1.grid(True, ls="--")
    ax1.set_title("半径与速度成正比，周期不变", fontsize=10)
    return save(fig, "1.2", "cyclotron-example", output_dir)


def _hall_example(output_dir: Path | None) -> Path:
    """算一遍：硅霍尔片 ΔV_H=IB/(nqd)≈1.25 mV（正文数值）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    dx, dy = 0.42, 0.3
    ax.add_patch(mpatch.Rectangle((-1.1, -0.5), 2.2, 1.0, facecolor="#EAF4FB", edgecolor="#333333", lw=1.6))
    ax.plot([-1.1, -1.1 + dx], [0.5, 0.5 + dy], color="#333333", lw=1.4)
    ax.plot([1.1, 1.1 + dx], [0.5, 0.5 + dy], color="#333333", lw=1.4)
    ax.plot([-1.1 + dx, 1.1 + dx], [0.5 + dy, 0.5 + dy], color="#333333", lw=1.4)
    ax.plot([1.1, 1.1 + dx], [-0.5, -0.5 + dy], color="#333333", lw=1.4)
    ax.plot([1.1 + dx, 1.1 + dx], [0.5 + dy, -0.5 + dy], color="#333333", lw=1.4)
    _seg_arrow(ax, (-1.6, 0.0), (-1.14, 0.0), ORANGE, 1.8, ms=13)
    ax.text(-1.4, 0.64, "$I=1$ mA", fontsize=9.5, color=ORANGE, ha="center", va="bottom")
    _seg_arrow(ax, (-1.9, -0.5), (-1.9, 0.5), GREY, 1.0, style="<->", ms=10)
    ax.text(-2.0, 0.0, "$b$", fontsize=11, va="center", ha="right")
    for x, y in ((-0.6, 0.22), (0.0, -0.1), (0.6, 0.18)):
        _into_page(ax, x, y, 0.085, color=PRIMARY, lw=1.2)
    ax.text(0.3, -0.32, "$\\mathbf{B}=0.1$ T", fontsize=9.5, color=PRIMARY)
    ax.annotate("厚度 $d=50\\,\\mu$m（沿 $\\mathbf{B}$）", xy=(1.32, 0.68), xytext=(1.0, 1.0), fontsize=9, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.plot([1.28, 1.28], [-0.5, 0.5], color=GREEN, lw=1.3)
    ax.plot([1.28, 1.6], [0.5, 0.5], color=GREEN, lw=1.3)
    ax.plot([1.28, 1.6], [-0.5, -0.5], color=GREEN, lw=1.3)
    ax.plot([1.6, 1.6], [-0.5, -0.15], color=GREEN, lw=1.3)
    ax.plot([1.6, 1.6], [0.15, 0.5], color=GREEN, lw=1.3)
    ax.add_patch(mpatch.Circle((1.6, 0.0), 0.15, fill=False, edgecolor=GREEN, lw=1.3))
    ax.text(1.6, 0.0, "V", ha="center", va="center", fontsize=10, color=GREEN)
    ax.text(1.85, 0.0, "$\\Delta V_H$", fontsize=10.5, color=GREEN, va="center")
    ax.text(1.85, -0.22, "$\\approx 1.25$ mV", fontsize=9, color=GREEN, va="center")
    ax.text(0.0, -1.05, "$\\Delta V_H=\\frac{IB}{nqd}=\\frac{10^{-3}\\times 0.1}{10^{22}\\times 1.6\\times 10^{-19}\\times 50\\times 10^{-6}}\\approx 1.25$ mV",
            ha="center", va="top", fontsize=10)
    ax.text(0.0, -1.55, "正比于 I、B，反比于 n、d；金属 n 高约百万倍，霍尔电压低到微伏",
            ha="center", va="top", fontsize=8.8, color="#555555")
    ax.set_xlim(-2.2, 2.75)
    ax.set_ylim(-1.85, 1.25)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("硅霍尔片：1 mA 电流、0.1 T 磁场下的霍尔电压", fontsize=10)
    return save(fig, "1.2", "hall-example", output_dir)


def _velocity_selector(output_dir: Path | None) -> Path:
    """4.3 应用：速度选择器（qE=qvB）与回旋加速器（周期与速度无关）。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.7)

    ax0.plot([-1.2, 1.2], [0.85, 0.85], color=SECONDARY, lw=3.0)
    ax0.plot([-1.2, 1.2], [-0.85, -0.85], color=PRIMARY, lw=3.0)
    ax0.text(-1.38, 0.85, "+", fontsize=13, color=SECONDARY, va="center", ha="center")
    ax0.text(-1.38, -0.85, "-", fontsize=13, color=PRIMARY, va="center", ha="center")
    for x in (-0.75, 0.75):
        _seg_arrow(ax0, (x, 0.75), (x, -0.75), "#666666", 1.1)
    for x, y in ((-0.9, 0.38), (-0.35, -0.35), (0.35, 0.38), (0.9, -0.35)):
        _into_page(ax0, x, y, 0.08, color=PRIMARY, lw=1.1)
    ax0.plot([0], [0], "o", color=ORANGE, ms=8, zorder=6)
    _seg_arrow(ax0, (0.08, 0), (0.62, 0), GREEN, 1.8, ms=13)
    ax0.text(0.62, 0.14, "$\\mathbf{v}$", color=GREEN, fontsize=11)
    _seg_arrow(ax0, (0.0, 0.08), (0.0, 0.55), SECONDARY, 1.8, ms=13)
    ax0.text(0.08, 0.5, "$qvB$", color=SECONDARY, fontsize=9.5)
    _seg_arrow(ax0, (0.0, -0.08), (0.0, -0.55), "#555555", 1.8, ms=13)
    ax0.text(0.08, -0.56, "$qE$", color="#555555", fontsize=9.5)
    ax0.text(0.0, -1.05, "只有 $v=E/B$ 的粒子受力平衡、直线通过\n速度偏大或偏小都会被偏转", ha="center", va="top",
             fontsize=8.8, color="#333333")
    ax0.set_title("速度选择器：$qE=qvB$", fontsize=10)

    th = np.linspace(-np.pi / 2, np.pi / 2, 100)
    ax1.plot(0.12 + 0.95 * np.cos(th), 0.95 * np.sin(th), color=SECONDARY, lw=2.0)
    ax1.plot([0.12, 0.12], [-0.95, 0.95], color=SECONDARY, lw=2.0)
    ax1.plot(-0.12 - 0.95 * np.cos(th), 0.95 * np.sin(th), color=SECONDARY, lw=2.0)
    ax1.plot([-0.12, -0.12], [-0.95, 0.95], color=SECONDARY, lw=2.0)
    for x, y in ((-0.45, 0.45), (0.45, 0.45), (-0.45, -0.45), (0.45, -0.45)):
        _into_page(ax1, x, y, 0.075, color=PRIMARY, lw=1.1)
    phi = np.linspace(-np.pi / 2, 5 * np.pi, 600)
    rad = 0.12 + 0.13 * (phi + np.pi / 2) / np.pi
    ax1.plot(rad * np.cos(phi), rad * np.sin(phi), color=GREEN, lw=1.5)
    ax1.text(0.0, -1.05, "交变电压每次过缝隙加速一次\n$T=2\\pi m/(qB)$ 与速度无关，每半周换向",
             ha="center", va="top", fontsize=8.8, color="#333333")
    ax1.set_title("回旋加速器：周期与速度无关", fontsize=10)

    for ax in (ax0, ax1):
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.55, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "velocity-selector", output_dir)


def _hall_sign(output_dir: Path | None) -> Path:
    """霍尔系数的符号：电子导电与空穴导电的霍尔电压极性相反。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.4)
    for ax, kind in ((ax0, "n"), (ax1, "p")):
        ax.add_patch(mpatch.Rectangle((-1.1, -0.45), 2.2, 0.9, facecolor="#EAF4FB", edgecolor="#333333", lw=1.5))
        _seg_arrow(ax, (-0.85, 0.68), (0.85, 0.68), ORANGE, 1.8, ms=13)
        ax.text(0.9, 0.68, "$I$", color=ORANGE, fontsize=11, va="center")
        for x, y in ((-0.6, 0.15), (0.0, -0.18), (0.6, 0.15)):
            _into_page(ax, x, y, 0.075, color=PRIMARY, lw=1.1)
        _seg_arrow(ax, (0.0, -0.05), (0.0, 0.33), GREEN, 1.6, ms=12)
        ax.text(0.1, 0.24, "$F$", color=GREEN, fontsize=9.5)
        if kind == "n":
            _seg_arrow(ax, (0.75, -0.22), (-0.75, -0.22), PRIMARY, 1.6, ms=12)
            ax.text(0.0, -0.3, "电子漂移方向", color=PRIMARY, fontsize=8.5, ha="center", va="top")
            for x in (-0.75, -0.25, 0.25, 0.75):
                ax.text(x, 0.55, "-", ha="center", va="center", fontsize=12, color=PRIMARY)
                ax.text(x, -0.55, "+", ha="center", va="center", fontsize=12, color=SECONDARY)
            ax.text(0.0, -1.02, "电子受洛伦兹力向上 $\\to$ 上表面负电\n$R_H<0$：上负下正（N 型，电子导电）",
                    ha="center", va="top", fontsize=8.8, color="#333333")
            ax.set_title("电子导电（N 型）", fontsize=10)
        else:
            _seg_arrow(ax, (-0.75, -0.22), (0.75, -0.22), SECONDARY, 1.6, ms=12)
            ax.text(0.0, -0.3, "空穴漂移方向", color=SECONDARY, fontsize=8.5, ha="center", va="top")
            for x in (-0.75, -0.25, 0.25, 0.75):
                ax.text(x, 0.55, "+", ha="center", va="center", fontsize=12, color=SECONDARY)
                ax.text(x, -0.55, "-", ha="center", va="center", fontsize=12, color=PRIMARY)
            ax.text(0.0, -1.02, "空穴受洛伦兹力向上 $\\to$ 上表面正电\n$R_H>0$：上正下负（P 型，空穴导电）",
                    ha="center", va="top", fontsize=8.8, color="#333333")
            ax.set_title("空穴导电（P 型）", fontsize=10)
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.55, 1.05)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.2", "hall-sign", output_dir)


def _kirchhoff_basis(output_dir: Path | None) -> Path:
    """基尔霍夫定律的电磁学基础：节点电荷守恒（KCL）与电势单值（KVL）。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.3, height=3.6)

    ax0.plot([-1.2, 0], [0, 0], color="#333333", lw=1.8)
    ax0.plot([0, 0], [1.1, 0], color="#333333", lw=1.8)
    ax0.plot([0, 1.2], [0, 0], color="#333333", lw=1.8)
    _seg_arrow(ax0, (-1.0, 0), (-0.55, 0), PRIMARY, 1.8, ms=13)
    ax0.text(-0.85, 0.14, "$I_1$", color=PRIMARY, fontsize=10.5)
    _seg_arrow(ax0, (0, 0.95), (0, 0.45), PRIMARY, 1.8, ms=13)
    ax0.text(0.12, 0.75, "$I_2$", color=PRIMARY, fontsize=10.5)
    _seg_arrow(ax0, (0.55, 0), (1.0, 0), ORANGE, 1.8, ms=13)
    ax0.text(0.78, 0.14, "$I_3$", color=ORANGE, fontsize=10.5)
    ax0.plot([0], [0], "o", color="#333333", ms=8, zorder=5)
    ax0.text(0.0, -0.28, "节点：电荷不能在这里积累\n流入之和 = 流出之和", ha="center", va="top", fontsize=9,
             color="#333333")
    ax0.text(0.0, -1.05, "$I_1+I_2=I_3$\n（电荷守恒）", ha="center", va="top", fontsize=9.5)
    ax0.set_xlim(-1.35, 1.35)
    ax0.set_ylim(-1.6, 1.2)
    ax0.set_aspect("equal")
    ax0.axis("off")
    ax0.set_title("KCL：节点处电荷不积累", fontsize=10)

    ax1.plot([-1.0, -0.3], [0.7, 0.7], color="#333333", lw=1.8)
    ax1.plot([0.3, 1.0], [0.7, 0.7], color="#333333", lw=1.8)
    ax1.add_patch(mpatch.Rectangle((-0.3, 0.58), 0.6, 0.24, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
    ax1.text(0.0, 0.7, "$R_1$", ha="center", va="center", fontsize=9.5)
    ax1.plot([1.0, 1.0], [0.7, 0.3], color="#333333", lw=1.8)
    ax1.plot([1.0, 1.0], [-0.3, -0.7], color="#333333", lw=1.8)
    ax1.add_patch(mpatch.Rectangle((0.88, -0.3), 0.24, 0.6, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
    ax1.text(1.0, 0.0, "$R_2$", ha="center", va="center", fontsize=9.5)
    ax1.plot([-1.0, 1.0], [-0.7, -0.7], color="#333333", lw=1.8)
    ax1.plot([-1.0, -1.0], [0.7, 0.14], color="#333333", lw=1.8)
    ax1.plot([-1.0, -1.0], [-0.14, -0.7], color="#333333", lw=1.8)
    ax1.plot([-1.24, -0.76], [0.14, 0.14], color="#333333", lw=2.2)
    ax1.plot([-1.12, -0.88], [-0.14, -0.14], color="#333333", lw=3.0)
    ax1.text(-1.35, 0.14, "+", ha="right", va="center", fontsize=10)
    ax1.text(-1.35, -0.14, "-", ha="right", va="center", fontsize=10)
    ax1.text(-1.55, 0.0, "$E$", ha="right", va="center", fontsize=10.5)
    th = np.linspace(np.deg2rad(120), np.deg2rad(32), 60)
    ax1.plot(0.4 * np.cos(th), 0.4 * np.sin(th), color=GREY, lw=1.0, ls="--")
    _seg_arrow(ax1, (0.4 * np.cos(np.deg2rad(40)), 0.4 * np.sin(np.deg2rad(40))),
               (0.4 * np.cos(np.deg2rad(28)), 0.4 * np.sin(np.deg2rad(28))), GREY, 1.2, ms=10)
    ax1.text(0.0, -1.05, "绕回路一圈，电势升高与降低相抵\n$\\sum U=0$（静电场保守、电势单值）",
             ha="center", va="top", fontsize=9, color="#333333")
    ax1.set_xlim(-1.75, 1.35)
    ax1.set_ylim(-1.65, 1.15)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("KVL：电势绕一圈回到原值", fontsize=10)
    return save(fig, "1.2", "kirchhoff-basis", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _field_lines(output_dir),
        _gauss_surfaces(output_dir),
        _conductor_tip(output_dir),
        _dielectric_polarization(output_dir),
        _equipotential_paths(output_dir),
        _biot_savart(output_dir),
        _vortex_displacement(output_dir),
        _solenoid_inductance(output_dir),
        _maxwell_map(output_dir),
        _coulomb_field(output_dir),
        _test_charge_field(output_dir),
        _dielectric_cap(output_dir),
        _ampere_force(output_dir),
        _flux_surface(output_dir),
        _faraday_flux(output_dir),
        _motional_induced(output_dir),
        _self_mutual(output_dir),
        _parallel_plate_cap(output_dir),
        _cyclotron_example(output_dir),
        _hall_example(output_dir),
        _velocity_selector(output_dir),
        _hall_sign(output_dir),
        _kirchhoff_basis(output_dir),
    ]
