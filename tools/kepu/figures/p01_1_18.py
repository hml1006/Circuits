"""1.18 电磁感应：法拉第实验与楞次定律的“增反减同”。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.18"]


def _coil(ax, x0: float, y0: float, turns: int = 4):
    """画一个水平放置的螺线管（侧视），返回左右端点。"""
    for k in range(turns):
        ax.add_patch(
            Ellipse(
                (x0 + k * 0.5, y0),
                0.42,
                2.0,
                fill=False,
                edgecolor=ACCENT,
                linewidth=2.0,
            )
        )
    ax.plot([x0 - 0.2, x0 - 0.2], [y0 - 1.0, y0 + 1.0], color=ACCENT, lw=2.0)
    ax.plot(
        [x0 + (turns - 1) * 0.5 + 0.2, x0 + (turns - 1) * 0.5 + 0.2],
        [y0 - 1.0, y0 + 1.0],
        color=ACCENT,
        lw=2.0,
    )


def _magnet(ax, x: float, y: float):
    ax.add_patch(Rectangle((x, y - 0.5), 0.8, 1.0, facecolor=SECONDARY, edgecolor="black"))
    ax.add_patch(Rectangle((x + 0.8, y - 0.5), 0.8, 1.0, facecolor=PRIMARY, edgecolor="black"))
    ax.text(x + 0.4, y, "N", ha="center", va="center", color="white", fontsize=11)
    ax.text(x + 1.2, y, "S", ha="center", va="center", color="white", fontsize=11)


def _lenz_panel(ax, approaching: bool):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_aspect("equal")

    _magnet(ax, 0.7 if approaching else 1.9, 4.6)
    # 磁体运动方向
    if approaching:
        ax.add_patch(
            FancyArrowPatch((0.6, 3.5), (2.6, 3.5), arrowstyle="-|>", mutation_scale=14,
                            color=OKABE_ITO["orange"], lw=2.0)
        )
        ax.text(1.5, 3.1, "插入", ha="center", color=OKABE_ITO["orange"], fontsize=10)
    else:
        ax.add_patch(
            FancyArrowPatch((2.9, 3.5), (1.0, 3.5), arrowstyle="-|>", mutation_scale=14,
                            color=OKABE_ITO["orange"], lw=2.0)
        )
        ax.text(1.9, 3.1, "拔出", ha="center", color=OKABE_ITO["orange"], fontsize=10)

    _coil(ax, 4.6, 4.6)
    # 原磁场方向（向右）
    ax.annotate("", xy=(5.2, 6.1), xytext=(3.2, 6.1),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=1.4))
    ax.text(4.2, 6.35, "$B$ 原磁场", ha="center", color=OKABE_ITO["grey"], fontsize=9)

    # 感应磁场方向：增反（向左）/ 减同（向右）
    if approaching:
        ax.annotate("", xy=(3.6, 7.2), xytext=(5.6, 7.2),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
        ax.text(4.6, 7.45, "感应磁场 $B_{\\mathrm{ind}}$ 反向", ha="center", color=SECONDARY, fontsize=9)
        theta1, theta2 = 0, 180
    else:
        ax.annotate("", xy=(5.6, 7.2), xytext=(3.6, 7.2),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.2))
        ax.text(4.6, 7.45, "感应磁场 $B_{\\mathrm{ind}}$ 同向", ha="center", color=PRIMARY, fontsize=9)
        theta1, theta2 = 180, 360

    # 线圈左端面上的电流环绕方向
    ax.add_patch(Arc((4.6, 4.6), 1.7, 1.7, theta1=theta1, theta2=theta2,
                     color=OKABE_ITO["orange"], lw=2.2))
    if approaching:
        ax.annotate("", xy=(3.75, 4.62), xytext=(3.79, 4.80),
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=2.0))
    else:
        ax.annotate("", xy=(5.45, 4.58), xytext=(5.41, 4.40),
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=2.0))
    ax.text(5.4, 3.0, "感应电流", ha="center", color=OKABE_ITO["orange"], fontsize=9)

    title = "磁铁插入：$\\Phi$ 增大 → 感应磁场反向" if approaching else "磁铁拔出：$\\Phi$ 减小 → 感应磁场同向"
    ax.set_title(title, fontsize=11, color=SECONDARY if approaching else PRIMARY, pad=10)


def _faraday_lenz(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    _lenz_panel(ax1, approaching=True)
    _lenz_panel(ax2, approaching=False)
    fig.suptitle("楞次定律“增反减同”：感应电流总是阻碍磁通量的变化", fontsize=12)
    fig.text(0.5, 0.02, "$e=-N\\,d\\Phi/dt$ 中的负号表示阻碍变化",
             ha="center", fontsize=10, color=OKABE_ITO["black"])
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    return save_svg(fig, "1.18", "faraday-lenz", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.18）：公式配图
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import GREEN, GREY, ORANGE, SKY, arrow, dot_graph, flow_nodes, panel_grid, save  # noqa: E402


def _into_page(ax, xs, ys, color=SKY, size=0.09):
    """画一排叉号，表示磁场垂直纸面向里。"""
    for x in xs:
        for y in ys:
            ax.plot([x - size, x + size], [y - size, y + size], color=color, lw=1.2)
            ax.plot([x - size, x + size], [y + size, y - size], color=color, lw=1.2)


def _eddy_loop(ax, cx, cy, w, h, color=SECONDARY, lw=1.6):
    """画一个带方向箭头的闭合涡流回路。"""
    ax.add_patch(Ellipse((cx, cy), w, h, fill=False, edgecolor=color, lw=lw))
    ax.annotate("", xy=(cx + w * 0.22, cy + h / 2), xytext=(cx - w * 0.22, cy + h / 2),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.3))
    ax.annotate("", xy=(cx - w * 0.22, cy - h / 2), xytext=(cx + w * 0.22, cy - h / 2),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.3))


def _flux_paths(output_dir: Path | None) -> Path:
    """磁通量 Φ=BS cosθ 的三条变化路径：B 变、S 变、θ 变。"""
    from matplotlib.patches import Polygon

    fig, axes = panel_grid(3, width=3.5, height=3.3)
    for ax in axes:
        ax.set_xlim(-1.7, 1.7)
        ax.set_ylim(-1.7, 1.9)
        ax.set_aspect("equal")
        ax.axis("off")

    # ① 磁场变化：回路不动，磁场变强。
    ax = axes[0]
    ax.add_patch(Rectangle((-1.0, -0.6), 2.0, 1.2, fill=False, edgecolor=ORANGE, lw=2.0))
    for x in np.linspace(-0.7, 0.7, 5):
        arrow(ax, (x, -1.0), (x, 1.0), color=SKY, lw=1.3)
    arrow(ax, (0.0, 1.2), (0.0, 1.62), color=PRIMARY, lw=1.8)
    ax.text(0.14, 1.38, "$B$ 增大", fontsize=9, color=PRIMARY)
    ax.set_title("① 磁场变化：$B$ 变", fontsize=10)
    ax.text(0, -1.48, "磁场变强，穿过回路的磁感线变多", ha="center", fontsize=8.5, color="#333333")

    # ② 面积变化：磁场不变，回路面积变。
    ax = axes[1]
    ax.add_patch(Rectangle((-0.6, -0.4), 1.2, 0.8, fill=False, edgecolor=GREY, lw=1.4, ls="--"))
    ax.add_patch(Rectangle((-1.0, -0.65), 2.0, 1.3, fill=False, edgecolor=ORANGE, lw=2.0))
    for x in np.linspace(-0.7, 0.7, 4):
        arrow(ax, (x, -1.0), (x, 1.0), color=SKY, lw=1.2)
    arrow(ax, (-0.35, 0.78), (-0.95, 1.02), color=SECONDARY, lw=1.6)
    ax.text(0.0, 1.22, "回路扩大：$S$ 增大", ha="center", fontsize=9, color=SECONDARY)
    ax.set_title("② 面积变化：$S$ 变", fontsize=10)
    ax.text(0, -1.48, "虚线为原回路，实线为扩大后", ha="center", fontsize=8.5, color="#333333")

    # ③ 角度变化：回路转动，法线与磁场夹角变。
    ax = axes[2]
    theta = np.deg2rad(35)
    corners = np.array([[-1.0, -0.55], [1.0, -0.55], [1.0, 0.55], [-1.0, 0.55]])
    rot = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
    pts = corners @ rot.T
    ax.add_patch(Polygon(pts, closed=True, fill=False, edgecolor=ORANGE, lw=2.0))
    for x in np.linspace(-0.7, 0.7, 4):
        arrow(ax, (x, -1.0), (x, 1.0), color=SKY, lw=1.2)
    arrow(ax, (0, 0), (0.85 * np.cos(theta), 0.85 * np.sin(theta)), color=SECONDARY, lw=1.6)
    ax.text(0.68, 0.1, "$n$", fontsize=10, color=SECONDARY)
    arrow(ax, (0, 0), (0, 0.9), color=PRIMARY, lw=1.4)
    ax.text(0.08, 0.72, "$B$", fontsize=10, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 0.75, 0.75, theta1=35, theta2=90, color=OKABE_ITO["black"], lw=1.0))
    ax.text(0.16, 0.42, r"$\theta$", fontsize=10)
    ax.set_title("③ 角度变化：$\\theta$ 变", fontsize=10)
    ax.text(0, -1.48, "$B$ 与面积法线 $n$ 的夹角改变", ha="center", fontsize=8.5, color="#333333")

    fig.suptitle("改变磁通的三种方式：$\\Phi = BS\\cos\\theta$ 中任一因子变化", fontsize=11)
    return save(fig, "1.18", "flux-paths", output_dir)


def _flux_slope(output_dir: Path | None) -> Path:
    """Φ-t 曲线上：割线斜率是平均变化率，切线斜率是瞬时变化率。

    取 Φ(t)=2+1.2 sin(1.1t)，t=0.4 处切线斜率约 1.19 Wb/s，
    [0, 2.5] 割线斜率约 0.18 Wb/s，两者量级差体现“平均”与“瞬时”的区别。
    """
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    t = np.linspace(0, 4, 500)
    phi = 2.0 + 1.2 * np.sin(1.1 * t)
    ax.plot(t, phi, color=PRIMARY, lw=2.0)

    t1, t2 = 0.0, 2.5
    y1, y2 = 2.0 + 1.2 * np.sin(1.1 * t1), 2.0 + 1.2 * np.sin(1.1 * t2)
    ax.plot([t1, t2], [y1, y2], "--", color=ORANGE, lw=1.5)
    ax.plot([t1, t2], [y1, y2], "o", color=ORANGE, ms=5)
    ax.text(1.15, 2.08, "割线斜率 $=\\Delta\\Phi/\\Delta t$（平均）", color=ORANGE, fontsize=9)

    t0 = 0.4
    y0 = 2.0 + 1.2 * np.sin(1.1 * t0)
    k = 1.2 * 1.1 * np.cos(1.1 * t0)
    ts = np.array([0.0, 1.2])
    ax.plot(ts, y0 + k * (ts - t0), "-.", color=ACCENT, lw=1.5)
    ax.plot([t0], [y0], "o", color=ACCENT, ms=5)
    ax.text(0.35, 3.38, "切线斜率 $=d\\Phi/dt$（瞬时）", color=ACCENT, fontsize=9)

    ax.set_xlim(0, 4)
    ax.set_ylim(0.7, 3.75)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("磁通量 $\\Phi$ (Wb)")
    ax.grid(True, ls="--")
    ax.set_title("$e=-N\\,d\\Phi/dt$：看曲线斜率，不看磁通本身大小", fontsize=10)
    return save(fig, "1.18", "flux-slope", output_dir)


def _lenz_steps(output_dir: Path | None) -> Path:
    """楞次定律判方向四步流程：原磁场 -> 磁通增减 -> 增反减同 -> 右手螺旋。"""
    nodes = flow_nodes([
        ("s", "1. 明确原磁场方向\n看穿过闭合回路的 B 朝哪边", "start"),
        ("c", "2. 判断磁通增减\n磁通在变大还是变小", "box"),
        ("d", "3. 定感应磁场方向\n增反减同：增大就反向，减小就同向", "box"),
        ("r", "4. 右手螺旋定则\n由感应磁场方向定感应电流方向", "end"),
    ])
    edges = [("s", "c"), ("c", "d"), ("d", "r")]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.5", "nodesep": "0.35"})
    return save_dot(dot, "1.18", "lenz-steps", output_dir)


def _lenz_energy(output_dir: Path | None) -> Path:
    """楞次定律的能量守恒：外力做机械功 -> 电能 -> 焦耳热。"""
    nodes = flow_nodes([
        ("m", "推 / 拔磁铁\n外力克服阻碍做功\n（机械能）", "start"),
        ("e", "磁通变化产生感应电流\n（电能）", "box"),
        ("h", "电流流过电阻发热\n（内能）", "end"),
    ])
    edges = [
        ("m", "e", "磁通量变化"),
        ("e", "h", "焦耳热"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.55", "nodesep": "0.35"})
    return save_dot(dot, "1.18", "lenz-energy", output_dir)


def _right_hand_rule(output_dir: Path | None) -> Path:
    """右手定则：磁感线穿入掌心，拇指指运动 v，四指指感应电流 I。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=6.4, height=4.0)
    ax.set_xlim(-2.6, 3.2)
    ax.set_ylim(-2.1, 2.6)
    ax.set_aspect("equal")
    ax.axis("off")
    # 手掌（掌心朝向读者）
    ax.add_patch(FancyBboxPatch((0.0, -0.9), 1.7, 1.5, boxstyle="round,pad=0.08,rounding_size=0.25",
                                facecolor="#FBE7C6", edgecolor="#333333", lw=1.5))
    # 四指向上
    for i, x in enumerate(np.linspace(0.22, 1.36, 4)):
        h = 1.05 + (0.08 if i in (1, 2) else 0.0)
        ax.add_patch(FancyBboxPatch((x - 0.14, 0.55), 0.28, h,
                                    boxstyle="round,pad=0.04,rounding_size=0.12",
                                    facecolor="#FBE7C6", edgecolor="#333333", lw=1.3))
    # 拇指指向右
    ax.add_patch(FancyBboxPatch((1.65, 0.05), 0.95, 0.34, boxstyle="round,pad=0.04,rounding_size=0.12",
                                facecolor="#FBE7C6", edgecolor="#333333", lw=1.3))
    # 磁感线向里：画在掌心与周围
    _into_page(ax, np.linspace(0.3, 1.35, 3), np.linspace(-0.55, 0.3, 3), color=SKY, size=0.08)
    _into_page(ax, np.linspace(-1.35, -0.35, 3), np.linspace(-1.25, 1.15, 4), color=SKY, size=0.09)
    # v：拇指方向
    arrow(ax, (2.62, 0.22), (3.05, 0.22), color=PRIMARY, lw=2.0)
    ax.text(2.85, 0.52, "拇指：$v$ 运动", ha="center", fontsize=9.5, color=PRIMARY)
    # I：四指方向
    arrow(ax, (0.8, 1.72), (0.8, 2.3), color=SECONDARY, lw=2.0)
    ax.text(0.8, 2.42, "四指：感应电流 $I$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.annotate("磁感线 $B$ 穿入掌心\n（垂直纸面向里）", xy=(0.2, 0.2), xytext=(-2.2, 1.75),
                fontsize=9, color=SKY, arrowprops=dict(arrowstyle="->", color=SKY, lw=1.0))
    ax.text(0.95, -1.38, "（掌心朝向读者，$\\times$ 表示 $B$ 向里）", ha="center", fontsize=8.5, color="#555555")
    ax.text(0.8, -1.82, "适用：导体切割磁感线（判电流用右手，判受力用左手）", ha="center", fontsize=9,
            color="#333333")
    ax.set_title("右手定则：$B$ 入掌心，拇指指 $v$，四指指 $I$", fontsize=11)
    return save(fig, "1.18", "right-hand-rule", output_dir)


def _motional_emf(output_dir: Path | None) -> Path:
    """动生电动势：左图洛伦兹力分开正负电荷，右图 e 随夹角 θ 按正弦变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    ax1.set_xlim(-1.5, 1.7)
    ax1.set_ylim(-1.7, 1.8)
    ax1.set_aspect("equal")
    ax1.axis("off")
    _into_page(ax1, np.linspace(-1.2, 1.2, 5), np.linspace(-1.3, 1.3, 5), color=SKY, size=0.08)
    ax1.plot([0, 0], [-1.0, 1.0], color=ORANGE, lw=4.0, solid_capstyle="round")
    ax1.text(0.12, 1.02, "A 端（+）", fontsize=9, color=SECONDARY,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax1.text(0.12, -1.25, "B 端（-）", fontsize=9, color=PRIMARY,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    arrow(ax1, (0.25, 0.0), (1.15, 0.0), color=PRIMARY, lw=2.0)
    ax1.text(0.72, 0.12, "$v$", fontsize=11, color=PRIMARY)
    arrow(ax1, (0.0, 0.15), (0.0, 0.65), color=SECONDARY, lw=1.8)
    arrow(ax1, (0.0, -0.15), (0.0, -0.65), color=PRIMARY, lw=1.8)
    ax1.text(-1.42, 0.52, "$+q$ 受力向上", fontsize=8.5, color=SECONDARY,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax1.text(-1.42, -0.72, "$-q$ 受力向下", fontsize=8.5, color=PRIMARY,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax1.text(0.0, 1.55, "$e = BLv$（$v \\perp B$）", ha="center", fontsize=10.5, color=ACCENT)
    ax1.text(0.0, -1.55, "磁场 $B$ 垂直纸面向里", ha="center", fontsize=8.5, color=SKY)
    ax1.set_title("导体棒切割磁感线：洛伦兹力分开正负电荷", fontsize=10)

    th = np.linspace(0, 180, 361)
    y = np.sin(np.deg2rad(th))
    ax2.plot(th, y, color=PRIMARY, lw=2.0)
    ax2.axhline(0, color=GREY, lw=0.8)
    for deg, val, lab, off, ha in (
        (0, 0.0, "0°：$v \\parallel B$，$e=0$", (6, 14), "left"),
        (90, 1.0, "90°：最大 $e=BLv$", (0, 12), "center"),
        (180, 0.0, "180°：$e=0$", (-6, 14), "right"),
    ):
        ax2.plot([deg], [val], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(deg, val), xytext=off, textcoords="offset points", fontsize=8.5,
                     color=SECONDARY, ha=ha)
    ax2.set_xlim(0, 180)
    ax2.set_ylim(-0.25, 1.32)
    ax2.set_xticks([0, 45, 90, 135, 180])
    ax2.set_xlabel("运动方向与磁场的夹角 $\\theta$ (°)")
    ax2.set_ylabel("$e / (BLv) = \\sin\\theta$")
    ax2.grid(True, ls="--")
    ax2.set_title("夹角 θ 越接近 90°，电动势越大", fontsize=10)
    return save(fig, "1.18", "motional-emf", output_dir)


def _induced_field(output_dir: Path | None) -> Path:
    """感生电动势：变化的磁场激发闭合涡旋电场；静电场则起止于电荷。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    # 左：变化磁场 + 闭合涡旋电场线。
    ax1.set_xlim(-1.7, 1.7)
    ax1.set_ylim(-1.7, 1.7)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.add_patch(Ellipse((0, 0), 2.0, 2.0, facecolor="#EAF4FB", edgecolor="none"))
    for r in (0.55, 1.05):
        th = np.linspace(0, 2 * np.pi, 200)
        ax1.plot(r * np.cos(th), r * np.sin(th), color=ACCENT, lw=1.8)
        for ang_deg in (20, 140, 260):
            ang = np.deg2rad(ang_deg)
            d = np.deg2rad(12)
            x0, y0 = r * np.cos(ang), r * np.sin(ang)
            x1, y1 = r * np.cos(ang - d), r * np.sin(ang - d)
            ax1.annotate("", xy=(x1, y1), xytext=(x0, y0),
                         arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.5))
    arrow(ax1, (0, -0.5), (0, 0.5), color=PRIMARY, lw=1.6)
    ax1.text(0.12, 0.26, "$B$ 增大", fontsize=9, color=PRIMARY)
    ax1.text(0, 1.46, "涡旋电场：电场线闭合，无起点无终点", ha="center", fontsize=9, color=ACCENT)
    ax1.text(0, -1.5, "变化的磁场 $dB/dt$ 激发环形电场", ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("感生电场（涡旋电场）", fontsize=10)

    # 右：静电场起于正电荷、止于负电荷。
    ax2.set_xlim(-1.7, 1.7)
    ax2.set_ylim(-1.7, 1.7)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.plot([-0.55], [0], "o", color=SECONDARY, ms=12)
    ax2.text(-0.55, 0, "+", ha="center", va="center", color="white", fontsize=10)
    ax2.plot([0.55], [0], "o", color=PRIMARY, ms=12)
    ax2.text(0.55, 0, "-", ha="center", va="center", color="white", fontsize=10)
    for h in (-0.85, -0.45, 0.0, 0.45, 0.85):
        t = np.linspace(0, 1, 120)
        x = -0.45 + 0.9 * t
        y = h * np.sin(np.pi * t)
        ax2.plot(x, y, color=SKY, lw=1.3)
        tm = 0.5
        d = 0.07
        ax2.annotate("", xy=(-0.45 + 0.9 * (tm + d), h * np.sin(np.pi * (tm + d))),
                     xytext=(-0.45 + 0.9 * tm, h * np.sin(np.pi * tm)),
                     arrowprops=dict(arrowstyle="->", color=SKY, lw=1.3))
    ax2.text(0, 1.46, "静电场：起于正电荷、止于负电荷（有源）", ha="center", fontsize=9, color=SKY)
    ax2.text(0, -1.5, "电场线从正电荷出发，终止于负电荷", ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("静电场（有源）", fontsize=10)
    return save(fig, "1.18", "induced-vortex-field", output_dir)


def _motional_vs_induced(output_dir: Path | None) -> Path:
    """动生与感生对比：导体动 / 磁场动，非静电力不同但同属法拉第定律。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    # 左：动生——导体运动，磁场不变。
    ax1.set_xlim(-1.5, 1.6)
    ax1.set_ylim(-1.6, 1.8)
    ax1.set_aspect("equal")
    ax1.axis("off")
    _into_page(ax1, np.linspace(-1.1, 1.1, 4), np.linspace(-1.0, 1.0, 4), color=SKY, size=0.08)
    ax1.plot([0, 0], [-0.9, 0.9], color=ORANGE, lw=4.0, solid_capstyle="round")
    arrow(ax1, (0.2, 0.0), (1.1, 0.0), color=PRIMARY, lw=2.0)
    ax1.text(0.65, 0.12, "$v$", fontsize=10, color=PRIMARY)
    ax1.text(0, 1.15, "导体运动，磁场不变", ha="center", fontsize=9.5, color="#333333")
    ax1.text(0, -1.25, "非静电力：洛伦兹力 $q\\mathbf{v}\\times\\mathbf{B}$", ha="center", fontsize=9, color=ORANGE)
    ax1.text(0, -1.5, "$e=BLv\\sin\\theta$", ha="center", fontsize=10.5, color=ACCENT)
    ax1.set_title("动生电动势", fontsize=10)

    # 右：感生——导体不动，磁场随时间变化。
    ax2.set_xlim(-1.5, 1.6)
    ax2.set_ylim(-1.6, 1.8)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.add_patch(Ellipse((0, 0.15), 1.9, 1.9, facecolor="#EAF4FB", edgecolor="none"))
    ax2.add_patch(Rectangle((-0.55, -0.35), 1.1, 1.0, fill=False, edgecolor=ORANGE, lw=2.0))
    for r in (0.42, 0.78):
        th = np.linspace(0, 2 * np.pi, 160)
        ax2.plot(r * np.cos(th), 0.15 + r * np.sin(th), color=ACCENT, lw=1.5)
        for ang_deg in (30, 150, 270):
            ang = np.deg2rad(ang_deg)
            d = np.deg2rad(14)
            ax2.annotate("", xy=(r * np.cos(ang - d), 0.15 + r * np.sin(ang - d)),
                         xytext=(r * np.cos(ang), 0.15 + r * np.sin(ang)),
                         arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3))
    arrow(ax2, (0, -0.25), (0, 0.55), color=PRIMARY, lw=1.5)
    ax2.text(0.1, 0.28, "$B$ 增大", fontsize=8.5, color=PRIMARY)
    ax2.text(0, 1.15, "导体不动，磁场随时间变化", ha="center", fontsize=9.5, color="#333333")
    ax2.text(0, -1.25, "非静电力：涡旋电场", ha="center", fontsize=9, color=ACCENT)
    ax2.text(0, -1.5, "$e=-N\\,d\\Phi/dt$", ha="center", fontsize=10.5, color=ACCENT)
    ax2.set_title("感生电动势", fontsize=10)
    return save(fig, "1.18", "motional-vs-induced", output_dir)


def _rod_example(output_dir: Path | None) -> Path:
    """算一遍配图：B=0.8 T、L=0.5 m、v=20 m/s 的导体棒，e=BLv=8 V。"""
    from matplotlib.patches import Circle

    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    ax.set_xlim(-0.2, 5.4)
    ax.set_ylim(-1.6, 2.3)
    ax.set_aspect("equal")
    ax.axis("off")
    _into_page(ax, np.linspace(1.3, 3.3, 5), [-0.28, 0.28], color=SKY, size=0.08)
    ax.plot([0.8, 4.6], [0.55, 0.55], color="#555555", lw=2.0)
    ax.plot([0.8, 4.6], [-0.55, -0.55], color="#555555", lw=2.0)
    ax.plot([0.8, 0.8], [-0.55, 0.55], color="#555555", lw=1.4)
    ax.add_patch(Circle((0.8, 0), 0.28, facecolor="white", edgecolor=PRIMARY, lw=1.6))
    ax.text(0.8, 0, "V", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax.text(0.8, 0.85, "8 V", ha="center", fontsize=10, color=PRIMARY)
    ax.text(0.8, -0.95, "+ 上 / - 下", ha="center", fontsize=8.5, color="#333333")
    rod_x = 3.6
    ax.plot([rod_x, rod_x], [-0.55, 0.55], color=ORANGE, lw=4.0, solid_capstyle="round")
    arrow(ax, (rod_x + 0.2, 0.3), (4.45, 0.3), color=PRIMARY, lw=2.2)
    ax.text(4.12, 0.8, "$v=20$ m/s", ha="center", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(rod_x + 0.35, 0.55), xytext=(rod_x + 0.35, -0.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(rod_x + 0.48, -0.28, "$L=0.5$ m", fontsize=9.5, color=SECONDARY, va="center")
    ax.text(1.5, 1.25, "$B=0.8$ T（垂直纸面向里）", fontsize=9.5, color=SKY)
    ax.text(2.7, -1.35, "$e=BLv=0.8\\times0.5\\times20=8$ V", ha="center", fontsize=11, color=ACCENT)
    ax.set_title("导体棒切割磁感线：电压表读数就是感应电动势", fontsize=10.5)
    return save(fig, "1.18", "rod-example", output_dir)


def _eddy_apps(output_dir: Path | None) -> Path:
    """涡流三种应用：电磁炉、金属探测器、涡流制动。"""
    fig, axes = panel_grid(3, width=3.6, height=3.3)

    # ① 电磁炉：线圈产生高频交变磁场，锅底涡流发热。
    ax = axes[0]
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.5, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-1.0, 0.15), 2.0, 0.55, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    ax.text(0, 0.42, "铁锅", ha="center", va="center", fontsize=9, color="#333333")
    _eddy_loop(ax, 0, 0.15, 1.3, 0.24, color=SECONDARY, lw=1.4)
    for x in np.linspace(-0.7, 0.7, 6):
        ax.add_patch(Ellipse((x, -0.45), 0.3, 0.55, fill=False, edgecolor=PRIMARY, lw=1.5))
    ax.text(0, -0.98, "线圈：20-50 kHz 交变磁场", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(0, 1.32, "① 电磁炉：锅底涡流发热", ha="center", fontsize=10, color=SECONDARY)

    # ② 金属探测器：金属中的涡流反作用于探测线圈。
    ax = axes[1]
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.5, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    for x in (-0.95, -0.75, -0.55):
        ax.add_patch(Ellipse((x, 0.05), 0.24, 1.2, fill=False, edgecolor=PRIMARY, lw=1.6))
    ax.text(-0.75, -0.85, "探测线圈", ha="center", fontsize=8.5, color=PRIMARY)
    ax.add_patch(Rectangle((0.35, -0.45), 0.9, 0.9, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    _eddy_loop(ax, 0.8, 0.0, 0.55, 0.55, color=SECONDARY, lw=1.4)
    ax.text(0.8, 0.62, "金属", ha="center", fontsize=8.5, color="#333333")
    for y in (-0.35, 0.0, 0.35):
        arrow(ax, (-0.35, y), (0.25, y), color=ACCENT, lw=1.2)
    ax.text(0, 1.32, "② 金属探测器：检测涡流反作用", ha="center", fontsize=10, color=SECONDARY)
    ax.text(0, -1.15, "金属靠近 -> 涡流 -> 线圈感应变化", ha="center", fontsize=8.5, color="#333333")

    # ③ 涡流制动：旋转圆盘中的涡流受安培力，阻碍转动。
    ax = axes[2]
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.5, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Ellipse((0, -0.15), 2.0, 2.0, facecolor="#E8E8E8", edgecolor="#555555", lw=1.4))
    _eddy_loop(ax, 0.35, 0.35, 0.5, 0.42, color=SECONDARY, lw=1.4)
    ax.add_patch(Rectangle((0.15, 0.9), 0.45, 0.3, facecolor=PRIMARY, edgecolor="#333333", lw=1.0))
    ax.text(0.7, 1.05, "电磁铁", ha="left", fontsize=8.5, color=PRIMARY)
    # 转动方向（顺时针）
    arc = Arc((0, -0.15), 1.55, 1.55, theta1=-35, theta2=35, color=PRIMARY, lw=1.6)
    ax.add_patch(arc)
    ax.annotate("", xy=(0.62, -0.5), xytext=(0.74, -0.42),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax.text(0.95, -0.2, "转动", fontsize=8.5, color=PRIMARY)
    # 制动力（逆时针切向）
    ax.annotate("", xy=(-0.35, 0.62), xytext=(0.2, 0.35),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8))
    ax.text(-0.15, 0.72, "制动力", fontsize=8.5, color=ACCENT)
    ax.text(0, 1.32, "③ 涡流制动：无接触刹车", ha="center", fontsize=10, color=SECONDARY)
    ax.text(0, -1.38, "安培力方向与转动方向相反", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "1.18", "eddy-apps", output_dir)


def _eddy_generation(output_dir: Path | None) -> Path:
    """涡流的产生：块状金属在变化磁场中或相对磁场运动，内部形成闭合涡流。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    # 左：金属块处于变化磁场中。
    ax1.set_xlim(-1.6, 1.6)
    ax1.set_ylim(-1.5, 1.6)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.add_patch(Rectangle((-1.0, -0.7), 2.0, 1.4, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    _eddy_loop(ax1, 0, 0, 1.5, 0.95, color=SECONDARY, lw=1.6)
    _eddy_loop(ax1, 0, 0, 0.8, 0.5, color=SECONDARY, lw=1.4)
    for x in (-0.75, 0.0, 0.75):
        arrow(ax1, (x, 0.85), (x, 1.25), color=SKY, lw=1.3)
    ax1.text(0, 1.4, "磁场 $B$ 随时间变化", ha="center", fontsize=9, color=SKY)
    ax1.text(0, -1.25, "块状金属内部出现闭合涡流", ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("变化的磁场", fontsize=10)

    # 右：磁铁靠近金属块。
    ax2.set_xlim(-1.6, 1.6)
    ax2.set_ylim(-1.5, 1.6)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.add_patch(Rectangle((-0.95, -0.8), 1.9, 1.3, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    _eddy_loop(ax2, 0, -0.15, 1.4, 0.9, color=SECONDARY, lw=1.6)
    ax2.add_patch(Rectangle((0.35, 0.75), 0.35, 0.35, facecolor=SECONDARY, edgecolor="black"))
    ax2.add_patch(Rectangle((0.7, 0.75), 0.35, 0.35, facecolor=PRIMARY, edgecolor="black"))
    ax2.text(0.52, 0.92, "N", ha="center", va="center", color="white", fontsize=9)
    ax2.text(0.87, 0.92, "S", ha="center", va="center", color="white", fontsize=9)
    arrow(ax2, (-0.15, 1.1), (-0.7, 1.1), color=ORANGE, lw=1.8)
    ax2.text(-0.4, 1.25, "靠近 / 远离", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(0, -1.25, "相对运动同样产生涡流", ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("相对磁场运动", fontsize=10)
    return save(fig, "1.18", "eddy-generation", output_dir)


def _eddy_heat(output_dir: Path | None) -> Path:
    """涡流发热功率与频率平方成正比：以 20 kHz 为基准，50 kHz 时约 6.25 倍。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    f = np.linspace(0, 60, 500)
    p = (f / 20.0) ** 2
    ax.plot(f, p, color=SECONDARY, lw=2.0, label="$P \\propto f^2$")
    for ff, lab, off in ((20, "20 kHz：基准 1 倍", (8, 10)), (50, "50 kHz：约 6.25 倍", (-8, 10))):
        ax.plot([ff], [(ff / 20.0) ** 2], "o", color=PRIMARY, ms=6)
        ax.annotate(lab, xy=(ff, (ff / 20.0) ** 2), xytext=off, textcoords="offset points",
                    fontsize=9, color=PRIMARY, ha="left" if off[0] > 0 else "right")
    ax.axhline(1, color=GREY, ls=":", lw=0.9)
    ax.text(58, 1.25, "1 倍", ha="right", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 9.8)
    ax.set_xlabel("磁场变化频率 $f$ (kHz)")
    ax.set_ylabel("涡流发热功率（相对 20 kHz）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("频率变 2.5 倍，发热变 6.25 倍：涡流损耗随频率平方增长", fontsize=10)
    return save(fig, "1.18", "eddy-heat-curve", output_dir)


def _eddy_lamination(output_dir: Path | None) -> Path:
    """涡流抑制：整块铁芯里涡流回路大，叠片铁芯把涡流限制在薄片内。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    ax1.add_patch(Rectangle((0.5, 0.6), 2.4, 2.0, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    _eddy_loop(ax1, 1.7, 1.6, 1.8, 1.35, color=SECONDARY, lw=1.5)
    _eddy_loop(ax1, 1.7, 1.6, 0.85, 0.65, color=SECONDARY, lw=1.5)
    ax1.text(1.7, 0.2, "整块铁芯：回路大、电阻小、涡流大", ha="center", fontsize=9, color=SECONDARY)
    ax1.set_xlim(0.2, 3.2)
    ax1.set_ylim(0.0, 2.85)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("整块铁芯：大涡流回路", fontsize=10)

    for i in range(4):
        x0 = 0.5 + i * 0.63
        ax2.add_patch(Rectangle((x0, 0.6), 0.5, 2.0, facecolor="#D9D9D9", edgecolor="#555555", lw=0.8))
        _eddy_loop(ax2, x0 + 0.25, 1.6, 0.3, 1.1, color=ACCENT, lw=1.4)
    ax2.annotate("片间绝缘", xy=(1.19, 2.15), xytext=(1.65, 2.65), fontsize=9, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(1.7, 0.2, "硅钢片叠压：涡流被限制在薄片内", ha="center", fontsize=9, color=ACCENT)
    ax2.set_xlim(0.2, 3.2)
    ax2.set_ylim(0.0, 2.85)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("叠片铁芯：小涡流回路", fontsize=10)
    return save(fig, "1.18", "eddy-suppress", output_dir)


def _wireless_charging(output_dir: Path | None) -> Path:
    """无线充电：发射线圈电流变化，通过互感在接收线圈中产生电动势。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    ax.set_xlim(-0.4, 4.6)
    ax.set_ylim(-1.5, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")
    for x in (0.35, 0.6, 0.85):
        ax.add_patch(Ellipse((x, 0.0), 0.22, 1.5, fill=False, edgecolor=PRIMARY, lw=1.8))
    for x in (3.05, 3.3, 3.55):
        ax.add_patch(Ellipse((x, 0.0), 0.22, 1.5, fill=False, edgecolor=SECONDARY, lw=1.8))
    for y in (-0.45, 0.0, 0.45):
        arrow(ax, (1.05, y), (2.85, y), color=ACCENT, lw=1.3)
    ax.text(1.95, 0.62, "共享磁通 $\\Phi$", ha="center", fontsize=9, color=ACCENT)
    ax.text(0.6, 1.15, "发射线圈\n$i_1$ 随时间变化", ha="center", fontsize=9, color=PRIMARY)
    ax.text(3.3, 1.15, "接收线圈\n产生 $e_2$", ha="center", fontsize=9, color=SECONDARY)
    t = np.linspace(0, 1, 100)
    ax.plot(0.0 + 1.15 * t, -1.05 + 0.18 * np.sin(2 * np.pi * t), color=PRIMARY, lw=1.5)
    ax.text(0.6, -1.35, "$i_1(t)$ 交变", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(2.0, -1.05, "$e_2 = -M\\,di_1/dt$", ha="center", fontsize=11, color=ACCENT)
    ax.set_title("无线充电：两个不接触的线圈靠互感传能量", fontsize=11)
    return save(fig, "1.18", "wireless-charging", output_dir)


def _em_flowmeter(output_dir: Path | None) -> Path:
    """电磁流量计：导电流体以速度 v 流过直径 D 的管道，在 B 磁场中产生 e=BDv。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.5)
    ax.set_xlim(-0.6, 5.6)
    ax.set_ylim(-1.8, 2.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.fill_between([0.2, 4.6], -0.7, 0.7, color="#EAF4FB", lw=0)
    ax.plot([0.2, 4.6], [0.7, 0.7], color="#555555", lw=2.5)
    ax.plot([0.2, 4.6], [-0.7, -0.7], color="#555555", lw=2.5)
    for y in (-0.3, 0.3):
        arrow(ax, (0.6, y), (2.2, y), color=PRIMARY, lw=1.5)
    ax.text(1.4, 0.45, "导电流体流速 $v$", ha="center", fontsize=9, color=PRIMARY)
    _into_page(ax, [2.7, 3.2, 3.7], [-0.35, 0.35], color=SKY, size=0.08)
    ax.text(1.3, 1.12, "$B$ 垂直纸面向里", ha="center", fontsize=9, color=SKY)
    ax.plot([3.2, 3.2], [0.7, 1.0], color=SECONDARY, lw=2.0)
    ax.plot([3.2, 3.2], [-0.7, -1.0], color=PRIMARY, lw=2.0)
    ax.text(3.2, 1.13, "上电极（+）", ha="center", fontsize=9, color=SECONDARY)
    ax.text(3.2, -1.22, "下电极（-）", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(4.25, 0.7), xytext=(4.25, -0.7),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.2))
    ax.text(4.4, 0.0, "$D$", fontsize=10, va="center")
    ax.text(2.4, 1.62, "$e = BDv$", ha="center", fontsize=12, color=ACCENT)
    ax.text(2.2, -1.55, "正负电荷被洛伦兹力推向上下管壁，两电极间电压即 $e$", ha="center", fontsize=8.5,
            color="#333333")
    ax.set_title("电磁流量计：导电流体相当于一根切割磁场的导体", fontsize=10.5)
    return save(fig, "1.18", "em-flowmeter", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _faraday_lenz(output_dir),
        _flux_paths(output_dir),
        _flux_slope(output_dir),
        _lenz_steps(output_dir),
        _lenz_energy(output_dir),
        _right_hand_rule(output_dir),
        _motional_emf(output_dir),
        _induced_field(output_dir),
        _motional_vs_induced(output_dir),
        _rod_example(output_dir),
        _eddy_apps(output_dir),
        _eddy_generation(output_dir),
        _eddy_heat(output_dir),
        _eddy_lamination(output_dir),
        _wireless_charging(output_dir),
        _em_flowmeter(output_dir),
    ]
