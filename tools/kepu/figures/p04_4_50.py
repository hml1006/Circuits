"""4.50 MEMS 执行器与谐振器：梳齿驱动与机械-电学等效。"""

from pathlib import Path

from matplotlib.patches import Rectangle

from common import FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["4.50"]


def _comb_drive(output_dir: Path | None) -> Path:
    """梳齿执行器俯视图：固定齿与可动齿交错，侧向力与位移无关。"""
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")

    fixed_color = PRIMARY
    moving_color = OKABE_ITO["orange"]

    ax.add_patch(Rectangle((0.5, 1.0), 0.35, 4.0, facecolor=fixed_color, edgecolor="none"))
    for y in (1.3, 1.9, 2.5, 3.1, 3.7, 4.3):
        ax.add_patch(Rectangle((0.85, y), 4.35, 0.16, facecolor=fixed_color, edgecolor="none"))

    ax.add_patch(Rectangle((7.8, 1.0), 0.35, 4.0, facecolor=moving_color, edgecolor="none"))
    for y in (1.6, 2.2, 2.8, 3.4, 4.0):
        ax.add_patch(Rectangle((3.7, y), 4.1, 0.16, facecolor=moving_color, edgecolor="none"))

    ax.annotate(
        "", xy=(9.4, 3.0), xytext=(8.3, 3.0),
        arrowprops={"arrowstyle": "-|>", "color": SECONDARY, "lw": 1.8},
    )
    ax.text(9.5, 3.05, "$F_l$", fontsize=11, color=SECONDARY, va="center")

    ax.annotate(
        "", xy=(6.3, 2.2), xytext=(6.3, 2.5),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(6.4, 2.35, "间隙 $g$", fontsize=9.5, color="#555555", va="center")

    ax.annotate(
        "", xy=(8.15, 0.65), xytext=(8.55, 0.65),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(8.6, 0.55, "位移 $x$", fontsize=9.5, color="#555555")

    ax.text(0.35, 5.3, "固定梳齿（接锚点）", fontsize=10, color=fixed_color)
    ax.text(6.6, 5.3, "可动梳齿（弹簧悬挂）", fontsize=10, color=moving_color)
    ax.text(3.0, 0.35, "$N$ 对梳齿，$F_l=N\\varepsilon_0 hV^2/g$，与 $x$ 无关",
            fontsize=10, color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.50", "comb-drive", output_dir)


def _resonator_equivalent(output_dir: Path | None) -> Path:
    """MEMS 谐振器的机械量到 LCR 串联等效映射。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=9)
    d = schemdraw.Drawing()
    d.config(unit=1.0)

    d += elm.Label().at((7.0, 4.3)).label("机械量 → 电学量")
    d += elm.Dot(open=True).at((1.0, 1.0))
    d += elm.Label().at((1.55, 0.6)).label("端口 1")
    d += elm.Line().at((1.0, 1.0)).right().length(1.0)
    d += elm.Resistor().right()
    d += elm.Inductor().right()
    d += elm.Capacitor().right()
    d += elm.Line().right().length(1.0)
    d += elm.Dot(open=True).label("端口 2", loc="right")

    d += elm.Label().at((3.5, 1.55)).label("$R_m \\leftrightarrow c$")
    d += elm.Label().at((6.5, 1.55)).label("$L_m \\leftrightarrow m$")
    d += elm.Label().at((9.5, 1.55)).label("$C_m \\leftrightarrow k$")

    d += elm.Label().at((7.0, 3.5)).label(
        "$f_0=\\dfrac{1}{2\\pi\\sqrt{L_mC_m}}=\\dfrac{1}{2\\pi}\\sqrt{\\dfrac{k}{m}}$"
    )
    d += elm.Label().at((7.0, 2.7)).label(
        "$Q=\\dfrac{1}{R_m}\\sqrt{\\dfrac{L_m}{C_m}}=\\dfrac{\\sqrt{km}}{c}$"
    )

    return save_schemdraw(d, "4.50", "resonator-equivalent", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.50）：执行器、RF MEMS 与谐振器配图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Polygon

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, heatmap, panel_grid, save


def _pull_in(output_dir: Path | None) -> Path:
    """平行板静电力与弹簧恢复力随位移变化：交点即平衡，d0/3 处斜率相等即 Pull-in。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.0)
    u = np.linspace(0, 0.85, 500)
    ax.axvspan(0, 1 / 3, color="#E8F5EE", lw=0)
    ax.axvspan(1 / 3, 0.85, color="#FBEAE6", lw=0)
    ax.plot(u, u, color=PRIMARY, lw=2.2, label="弹簧恢复力 $kx$")
    for ratio, color, lab in (
        (0.8, GREEN, "$V=0.8V_{pi}$"),
        (1.0, ORANGE, "$V=V_{pi}$"),
        (1.2, SECONDARY, "$V=1.2V_{pi}$"),
    ):
        fe = ratio**2 * (4 / 27) / (1 - u) ** 2
        ax.plot(u, fe, color=color, lw=1.8, label=lab)
    # 0.8 Vpi 时的稳定平衡交点：解 u(1-u)^2 = 0.64*4/27
    u_eq = 0.05
    for _ in range(200):
        u_eq = 0.64 * (4 / 27) / (1 - u_eq) ** 2
    ax.plot([u_eq], [u_eq], "o", color=GREEN, ms=6)
    ax.annotate(
        "稳定平衡点\n（两力相等）",
        xy=(u_eq, u_eq),
        xytext=(0.02, 0.52),
        fontsize=9,
        color=GREEN,
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0),
    )
    ax.plot([1 / 3], [1 / 3], "o", color=ORANGE, ms=7)
    ax.annotate(
        "Pull-in 点：$x=d_0/3$\n两曲线斜率相等，交点即将消失",
        xy=(1 / 3, 1 / 3),
        xytext=(0.03, 1.18),
        fontsize=9,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0),
    )
    ax.annotate(
        "$V=1.2V_{pi}$：交点消失\n静电力处处大于弹簧力，直接吸合",
        xy=(0.55, 1.02),
        xytext=(0.25, 1.72),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0),
    )
    ax.text(0.04, 0.94, "可控行程 $0 \\sim d_0/3$", fontsize=9, color=GREEN)
    ax.text(0.47, 0.08, "吸合失稳区", ha="center", fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 0.85)
    ax.set_ylim(0, 2.0)
    ax.set_xlabel("位移 $x/d_0$")
    ax.set_ylabel("力（归一化到 $kd_0$）")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.set_title("平行板执行器：静电力按 $1/(d_0-x)^2$ 猛增，走到 1/3 就收不住", fontsize=10)
    return save(fig, "4.50", "pull-in", output_dir)


def _pull_in_calc(output_dir: Path | None) -> Path:
    """算一遍：k=100 N/m、d0=2 um、A=1e-8 m^2 时 Vpi=51.7 V、xpi=0.67 um。"""
    k = 100.0
    d0 = 2e-6
    area = 1e-8
    eps0 = 8.854e-12
    vpi = float(np.sqrt(8 * k * d0**3 / (27 * eps0 * area)))
    xpi = d0 / 3
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)

    x = np.linspace(0, 1.25e-6, 500)
    fe = 0.5 * eps0 * area * vpi**2 / (d0 - x) ** 2
    ax1.plot(x * 1e6, k * x * 1e6, color=PRIMARY, lw=2.0, label="弹簧恢复力 $kx$")
    ax1.plot(x * 1e6, fe * 1e6, color=ORANGE, lw=1.9, label="$F_e$（$V=V_{pi}$=%.1f V）" % vpi)
    ax1.plot([xpi * 1e6], [k * xpi * 1e6], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "相切点：$x_{pi}=0.67$ $\\mu$m\n$F=kx\\approx67$ $\\mu$N",
        xy=(xpi * 1e6, k * xpi * 1e6),
        xytext=(0.18, 108),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0),
    )
    ax1.set_xlim(0, 1.25)
    ax1.set_ylim(0, 140)
    ax1.set_xlabel("位移 $x$ ($\\mu$m)")
    ax1.set_ylabel("力 ($\\mu$N)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax1.set_title("(a) 51.7 V 时两力曲线相切", fontsize=10)

    d = np.linspace(1e-6, 4e-6, 300)
    vpi_d = np.sqrt(8 * k * d**3 / (27 * eps0 * area))
    vpi_k = np.sqrt(8 * (k / 4) * d**3 / (27 * eps0 * area))
    ax2.plot(d * 1e6, vpi_d, color=PRIMARY, lw=2.0, label="$k$=100 N/m")
    ax2.plot(d * 1e6, vpi_k, color=GREEN, lw=1.8, ls="--", label="$k$=25 N/m（降 4 倍）")
    ax2.plot([2], [vpi], "o", color=SECONDARY, ms=6)
    ax2.annotate(
        "%.1f V" % vpi,
        xy=(2, vpi),
        xytext=(2.12, 72),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0),
    )
    ax2.text(1.12, 78, "$k$=100 N/m", fontsize=8.5, color=PRIMARY)
    ax2.text(3.05, 28, "$k$=25 N/m（降 4 倍）", fontsize=8.5, color=GREEN)
    ax2.annotate(
        "$k$ 降 4 倍：$V_{pi}$ 减半",
        xy=(2, vpi / 2),
        xytext=(2.15, 8),
        fontsize=8.5,
        color=GREEN,
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0),
    )
    ax2.annotate(
        "$d_0$ 加倍：$V_{pi}$ 增约 2.83 倍",
        xy=(3.95, float(vpi_d[-1])),
        xytext=(1.15, 155),
        fontsize=8.5,
        color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0),
    )
    ax2.set_xlim(1, 4.05)
    ax2.set_ylim(0, 175)
    ax2.set_xlabel("初始间距 $d_0$ ($\\mu$m)")
    ax2.set_ylabel("$V_{pi}$ (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) $V_{pi}$ 随 $k$ 和 $d_0$ 的缩放", fontsize=10)
    return save(fig, "4.50", "pull-in-calc", output_dir)


def _piezo_d33_d31(output_dir: Path | None) -> Path:
    """压电效应：d33 厚度伸长、d31 横向收缩，以及薄膜双晶片弯曲剖面。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.8)

    def block(ax, x0, w, h, face, edge, label):
        ax.add_patch(Rectangle((x0, 1.0), w, h, facecolor=face, edgecolor=edge, lw=1.3))
        if label:
            ax.text(x0 + w / 2, 0.72, label, ha="center", va="top", fontsize=8.5, color="#333333")

    ax1.set_xlim(0, 6.4)
    ax1.set_ylim(0, 3.6)
    ax1.axis("off")
    ax1.set_title("(a) d33 与 d31：加电场后往哪变", fontsize=10)
    block(ax1, 0.35, 1.1, 1.35, "#E6E6E6", "#666666", "原始")
    ax1.annotate("", xy=(0.9, 2.55), xytext=(0.9, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.6))
    ax1.text(0.98, 1.85, "极化 $P$", fontsize=8.5, color=PURPLE)
    ax1.text(0.9, 3.15, "未加电场", ha="center", fontsize=9)

    block(ax1, 2.15, 1.05, 1.62, "#FBE3D6", SECONDARY, "$d_{33}$")
    ax1.add_patch(Rectangle((2.2, 1.0), 0.95, 1.35, fill=False, ls="--", edgecolor="#888888", lw=1.0))
    ax1.annotate("", xy=(2.68, 3.02), xytext=(2.68, 2.35),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(2.68, 3.12, "厚度伸长 $\\Delta L>0$", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(2.68, 2.1), xytext=(2.68, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.4))
    ax1.text(2.75, 1.55, "$E$", fontsize=9, color=PURPLE)

    block(ax1, 4.15, 0.82, 1.35, "#DCEBF7", PRIMARY, "$d_{31}$")
    ax1.add_patch(Rectangle((4.12, 1.0), 1.05, 1.35, fill=False, ls="--", edgecolor="#888888", lw=1.0))
    ax1.annotate("", xy=(4.35, 1.78), xytext=(4.78, 1.78),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax1.text(4.56, 1.92, "横向收缩", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.annotate("", xy=(4.56, 2.55), xytext=(4.56, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.4))
    ax1.text(4.63, 1.5, "$E$", fontsize=9, color=PURPLE)
    ax1.text(5.55, 1.68, "同一方向\n加电场，\n形变方向\n可以不同", fontsize=8.5, color="#333333", va="center")
    ax1.text(0.2, 0.25, "虚线框 = 加电场前的轮廓；PZT 的 $d_{31}$ 为负（横向收缩）", fontsize=8.2, color="#555555")

    ax2.set_xlim(0, 6.4)
    ax2.set_ylim(0, 3.6)
    ax2.axis("off")
    ax2.set_title("(b) 压电双晶片：薄膜横向收缩带动悬臂弯", fontsize=10)
    ax2.add_patch(Rectangle((0.25, 1.25), 0.45, 1.5, facecolor="#BBBBBB", edgecolor="#666666"))
    ax2.text(0.47, 2.9, "锚点", ha="center", fontsize=8.5, color="#333333")

    xs = np.linspace(0.7, 5.7, 200)
    yc = 1.7 + 0.035 * (xs - 0.7) ** 2
    ax2.plot([0.7, 5.7], [1.7, 1.7], ls="--", color="#888888", lw=1.0)
    ax2.plot([0.7, 5.7], [2.32, 2.32], ls="--", color="#888888", lw=1.0)
    ax2.fill_between(xs, yc, yc + 0.38, color="#DCEBF7", edgecolor=PRIMARY, lw=1.0)
    ax2.fill_between(xs, yc + 0.38, yc + 0.62, color="#FBE3D6", edgecolor=SECONDARY, lw=1.0)
    ax2.text(2.6, 1.05, "硅悬臂梁", fontsize=8.5, color=PRIMARY)
    ax2.annotate("PZT 薄膜：受电压横向收缩", xy=(3.0, 2.86), xytext=(0.95, 3.25),
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("", xy=(5.75, 3.2), xytext=(5.75, 2.55),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax2.text(5.85, 2.88, "位移\n$\\Delta z$", fontsize=8.5, color=GREEN, va="center")
    ax2.text(0.2, 0.35, "虚线 = 未加电压的平直状态；薄膜贴在梁上方，收缩时梁向上弯", fontsize=8.2, color="#555555")
    return save(fig, "4.50", "piezo-d33-d31", output_dir)


def _hot_cold_arm(output_dir: Path | None) -> Path:
    """冷热臂热执行器顶视图：细热臂膨胀多、粗冷臂膨胀少，自由端向冷臂侧弯。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.2)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    # 锚点
    for y0 in (3.7, 1.7):
        ax.add_patch(Rectangle((0.3, y0), 0.55, 0.6, facecolor="#BBBBBB", edgecolor="#666666", lw=1.0))
    ax.text(0.57, 4.5, "锚点", ha="center", fontsize=9, color="#333333")

    # 未变形虚线轮廓
    ax.add_patch(Rectangle((0.85, 3.91), 6.3, 0.18, fill=False, ls="--", edgecolor="#888888", lw=1.0))
    ax.add_patch(Rectangle((0.85, 1.7), 6.3, 0.6, fill=False, ls="--", edgecolor="#888888", lw=1.0))

    # 变形后：热臂（上，细，外侧弧）与冷臂（下，粗，内侧弧）
    xs = np.linspace(0.85, 7.15, 200)
    y_hot = 4.0 - 0.012 * (xs - 0.85) ** 2
    y_cold = 2.0 - 0.012 * (xs - 0.85) ** 2
    ax.fill_between(xs, y_hot - 0.09, y_hot + 0.09, color=SECONDARY, edgecolor=SECONDARY, lw=0.8)
    ax.fill_between(xs, y_cold - 0.3, y_cold + 0.3, color=PRIMARY, edgecolor=PRIMARY, lw=0.8)
    ax.add_patch(Polygon([(7.1, y_hot[-1] + 0.09), (7.4, y_hot[-1] - 0.05), (7.4, y_cold[-1] + 0.05),
                          (7.1, y_cold[-1] - 0.3)], closed=True, facecolor="#666666", edgecolor="#666666"))

    # 电流路径
    ax.annotate("", xy=(3.6, 4.02), xytext=(1.4, 4.02),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.4))
    ax.annotate("", xy=(3.6, 1.95), xytext=(1.4, 1.95),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.4))
    ax.text(2.5, 4.32, "电流 $I$", fontsize=9, color="#333333")

    # 位移
    ax.annotate("", xy=(8.3, 1.35), xytext=(8.3, 2.1),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.8))
    ax.text(8.45, 1.7, "位移输出\n（朝冷臂侧弯）", fontsize=9, color=GREEN, va="center")

    # 标注
    ax.annotate("热臂：细，电阻高，$\\Delta T$ 大，膨胀多", xy=(4.8, 3.93), xytext=(1.6, 5.2),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("冷臂：粗，电阻低，$\\Delta T$ 小，膨胀少", xy=(4.8, 1.72), xytext=(2.2, 0.55),
                fontsize=9, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(6.0, 5.05, "自由端：$\\Delta L_{hot} > \\Delta L_{cold}$\n两臂在右端相连，差值只能靠弯曲吸收",
            fontsize=8.8, color="#333333")
    ax.text(4.7, 2.95, "虚线 = 未通电的平直状态", fontsize=8.5, color="#777777")
    return save(fig, "4.50", "hot-cold-arm", output_dir)


def _lorentz_force(output_dir: Path | None) -> Path:
    """电磁执行器：磁场中通电导线的洛伦兹力及 F-I 线性关系。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.set_title("(a) 通电导线在磁场中受力", fontsize=10)
    ax1.add_patch(Rectangle((0.5, 0.4), 9.0, 0.55, facecolor="#EDEDED", edgecolor="#AAAAAA", lw=0.8))
    ax1.text(1.3, 0.67, "衬底", fontsize=8.5, color="#555555", va="center")
    ax1.add_patch(Rectangle((1.6, 3.3), 6.8, 0.3, facecolor=PRIMARY, edgecolor=PRIMARY))
    ax1.annotate("", xy=(7.6, 3.45), xytext=(2.4, 3.45),
                 arrowprops=dict(arrowstyle="-|>", color="#FFFFFF", lw=1.6))
    ax1.text(4.8, 3.9, "电流 $I$（导线长 $L$，共 $N$ 匝）", ha="center", fontsize=9, color=PRIMARY)
    for xx in (1.2, 3.4, 5.6, 7.8, 9.0):
        for yy in (1.6, 2.7, 5.0, 6.0):
            ax1.text(xx, yy, "$\\times$", ha="center", va="center", fontsize=11, color=GREY)
    ax1.text(9.6, 6.65, "$B$ 垂直纸面向里", ha="right", fontsize=9, color="#555555")
    ax1.annotate("", xy=(4.8, 5.05), xytext=(4.8, 3.75),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax1.text(5.0, 4.45, "$F=NILB$", fontsize=10, color=SECONDARY)
    ax1.annotate("", xy=(4.8, 2.25), xytext=(4.8, 3.15),
                 arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.6))
    ax1.text(4.95, 2.55, "运动 / 推力方向", fontsize=8.5, color=GREEN)

    n, length, bfield = 10, 1e-3, 0.1
    i_ma = np.linspace(0, 50, 200)
    force_un = n * (i_ma * 1e-3) * length * bfield * 1e6
    ax2.plot(i_ma, force_un, color=PRIMARY, lw=2.0)
    ax2.plot([10], [n * 0.01 * length * bfield * 1e6], "o", color=SECONDARY, ms=6)
    ax2.annotate("10 mA $\\to$ 10 $\\mu$N", xy=(10, 10), xytext=(15, 20), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_xlim(0, 50)
    ax2.set_ylim(0, 55)
    ax2.set_xlabel("电流 $I$ (mA)")
    ax2.set_ylabel("洛伦兹力 $F$ ($\\mu$N)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 力与电流成正比（$N$=10，$L$=1 mm，$B$=0.1 T）", fontsize=9.5)
    return save(fig, "4.50", "lorentz-force", output_dir)


def _actuator_compare(output_dir: Path | None) -> Path:
    """五类执行器横向对比：定性打分热力图，文字取自正文对比表。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=3.8)
    rows = ["静电-平行板", "静电-梳状", "压电", "热", "电磁"]
    cols = ["驱动力", "位移", "响应速度", "驱动电压", "功耗"]
    scores = [
        [2.0, 1.0, 4.0, 2.5, 4.0],
        [2.5, 4.0, 4.0, 2.0, 4.0],
        [3.0, 2.5, 4.0, 1.5, 3.0],
        [4.0, 2.0, 1.0, 4.0, 1.0],
        [2.0, 3.5, 2.5, 4.0, 1.0],
    ]
    texts = [
        ["中", "小 ($\\leq d_0/3$)", "快 ($\\mu$s)", "5~50 V", "极低"],
        ["小~中", "大 (~100 $\\mu$m)", "快 ($\\mu$s)", "10~100 V", "极低"],
        ["大", "中 (1~100 $\\mu$m)", "快 ($\\mu$s)", "1~200 V", "低"],
        ["最大", "中 (5~20 $\\mu$m)", "慢 (ms)", "1~10 V", "高"],
        ["中", "大", "中 ($\\mu$s~ms)", "低", "高"],
    ]
    heatmap(ax, scores, rows=rows, cols=cols, texts=texts, cmap="RdYlGn", vmin=1, vmax=4, fontsize=9)
    ax.set_title("五类执行器对比：越绿越占优（定性打分，取自正文表格）", fontsize=10)
    return save(fig, "4.50", "actuator-compare", output_dir)


def _rf_switch(output_dir: Path | None) -> Path:
    """RF MEMS 开关剖面：电容式 UP/DOWN 与接触式。"""
    fig, axes = panel_grid(3, width=3.7, height=3.4)

    def base(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.6)
        ax.axis("off")
        ax.set_title(title, fontsize=9.5)
        ax.add_patch(Rectangle((0, 0), 10, 0.8, facecolor="#E6E6E6", edgecolor="#888888", lw=0.8))
        ax.text(0.35, 0.4, "衬底", fontsize=8, color="#555555", va="center")
        ax.add_patch(Rectangle((2.0, 0.8), 6.0, 0.35, facecolor=PRIMARY, edgecolor=PRIMARY))
        ax.text(5.0, 0.58, "传输线", ha="center", va="center", fontsize=8, color="white")

    def membrane(ax, y, color=ORANGE, bump=False):
        ax.add_patch(Rectangle((0.9, y), 8.2, 0.22, facecolor=color, edgecolor=color))
        for x0 in (0.9, 8.6):
            ax.add_patch(Rectangle((x0, min(y, 1.3) - 0.02), 0.5, abs(y - 1.3) + 0.3,
                                   facecolor="#777777", edgecolor="#777777"))
        if bump:
            ax.add_patch(Rectangle((4.6, y - 0.28), 0.8, 0.28, facecolor="#555555", edgecolor="#555555"))

    # (a) 电容式 UP
    ax = axes[0]
    base(ax, "(a) 电容式：断开（UP）")
    ax.add_patch(Rectangle((2.0, 1.15), 6.0, 0.16, facecolor=SKY, edgecolor=SKY))
    membrane(ax, 3.55)
    ax.annotate("", xy=(7.6, 1.31), xytext=(7.6, 3.55),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(7.75, 2.4, "$d_{up}$\n悬空高度", fontsize=8, color="#333333", va="center")
    ax.annotate("介质层 $t_d$", xy=(4.2, 1.23), xytext=(2.6, 1.75), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(5.0, 4.55, "$C_{off}=\\varepsilon_0 A/d_{up}$\n（~fF 级，很小）", ha="center", fontsize=8.5, color="#333333")

    # (b) 电容式 DOWN
    ax = axes[1]
    base(ax, "(b) 电容式：导通（DOWN）")
    ax.add_patch(Rectangle((2.0, 1.15), 6.0, 0.16, facecolor=SKY, edgecolor=SKY))
    membrane(ax, 1.34)
    ax.annotate("$t_d$", xy=(2.6, 1.23), xytext=(1.6, 1.85), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(5.0, 4.55, "$C_{on}=\\varepsilon_0\\varepsilon_r A/t_d$\n（~pF 级，很大）", ha="center", fontsize=8.5, color="#333333")
    ax.text(5.0, 3.65, "开关比 50~200", ha="center", fontsize=8.5, color=SECONDARY)

    # (c) 接触式
    ax = axes[2]
    base(ax, "(c) 接触式：触点通断")
    ax.add_patch(Rectangle((4.4, 1.15), 1.2, 0.14, facecolor="#999999", edgecolor="#666666"))
    ax.add_patch(Rectangle((0.9, 2.55), 8.2, 0.22, fill=False, ls="--", edgecolor=ORANGE, lw=1.0))
    membrane(ax, 1.31, bump=True)
    ax.annotate("", xy=(7.7, 1.31), xytext=(7.7, 2.55),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(7.8, 1.9, "触点\n间隙", fontsize=8, color="#333333", va="center")
    ax.text(5.0, 4.55, "金属触点直接接触\n导通电阻小，宽带 DC~40 GHz", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.50", "rf-switch", output_dir)


def _rf_varactor_cv(output_dir: Path | None) -> Path:
    """RF MEMS 可变电容：C/C0 随控制电压上升，Pull-in 处跳变，单级最大 1.5:1。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)

    def solve_u(v):
        target = (4 / 27) * v * v
        lo, hi = 0.0, 1 / 3
        for _ in range(60):
            mid = (lo + hi) / 2
            if mid * (1 - mid) ** 2 < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    v = np.linspace(0, 0.999, 400)
    u = np.array([solve_u(x) for x in v])
    c_ratio = 1 / (1 - u)
    ax.plot(v, c_ratio, color=PRIMARY, lw=2.2, label="$C/C_0=1/(1-x/d_0)$")
    ax.axhline(1.5, color=ORANGE, ls="--", lw=1.2)
    ax.text(0.03, 1.55, "单级最大调谐比 1.5:1（$x_{max}=d_0/3$）", fontsize=9, color=ORANGE)
    ax.plot([1.0], [1.5], "o", color=ORANGE, ms=6)
    ax.annotate("", xy=(1.0, 3.25), xytext=(1.0, 1.55),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6, ls="--"))
    ax.annotate("Pull-in 跳变吸合\n（$C_{on}$ 远大于 $C_{off}$）", xy=(0.985, 2.45),
                xytext=(0.52, 2.55), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.axhline(3.0, color=GREEN, ls=":", lw=1.2)
    ax.text(0.03, 3.08, "差分 / 三极板结构：可突破到 3:1 以上", fontsize=9, color=GREEN)
    ax.axvspan(1.0, 1.16, color="#FBEAE6", lw=0)
    ax.text(1.08, 1.05, "吸合后\n不可控", ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 1.16)
    ax.set_ylim(0.95, 3.5)
    ax.set_xlabel("归一化控制电压 $V/V_{pi}$")
    ax.set_ylabel("归一化电容 $C/C_0$")
    ax.grid(True, ls="--")
    ax.legend(loc="center left", frameon=False, fontsize=9)
    ax.set_title("可变电容：电压越高吸得越近，到 $V_{pi}$ 就跳变", fontsize=10)
    return save(fig, "4.50", "rf-varactor-cv", output_dir)


def _suspended_inductor(output_dir: Path | None) -> Path:
    """RF MEMS 电感：贴衬底与悬浮结构的剖面对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)

    def substrate(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.2)
        ax.axis("off")
        ax.set_title(title, fontsize=9.5)
        ax.add_patch(Rectangle((0.3, 0.4), 9.4, 1.5, facecolor="#E4E4E4", edgecolor="#888888", lw=0.8))
        ax.text(0.55, 1.05, "Si 衬底", fontsize=8.5, color="#555555", va="center")
        ax.add_patch(Rectangle((0.3, 1.9), 9.4, 0.3, facecolor=SKY, edgecolor=SKY))
        ax.text(8.5, 2.05, "氧化层", fontsize=8, color=PRIMARY, ha="center", va="center")

    substrate(ax1, "(a) 贴衬底：涡流损耗大")
    ax1.add_patch(Rectangle((2.4, 2.2), 5.2, 0.35, facecolor=PRIMARY, edgecolor=PRIMARY))
    ax1.text(5.0, 2.85, "金属线（薄）", ha="center", fontsize=8.5, color=PRIMARY)
    th = np.linspace(0, 2 * np.pi, 100)
    ax1.plot(5.0 + 1.5 * np.cos(th), 1.05 + 0.35 * np.sin(th), color=SECONDARY, lw=1.4)
    ax1.annotate("", xy=(6.38, 1.28), xytext=(6.33, 1.02),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2))
    ax1.text(5.0, 0.55, "衬底涡流（吃掉能量）", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(5.0, 4.55, "Q 约 5~10", ha="center", fontsize=9.5, color="#333333")

    substrate(ax2, "(b) 悬浮结构：气隙隔开衬底")
    for x0 in (1.0, 8.2):
        ax2.add_patch(Rectangle((x0, 2.2), 0.8, 1.2, facecolor="#777777", edgecolor="#777777"))
    ax2.add_patch(Rectangle((1.6, 3.4), 6.8, 0.5, facecolor=PRIMARY, edgecolor=PRIMARY))
    ax2.text(5.0, 4.15, "厚金属（Cu/Au）", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(9.1, 2.75, "支撑柱", ha="center", fontsize=8, color="#555555")
    ax2.annotate("", xy=(5.0, 2.2), xytext=(5.0, 3.4),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax2.text(5.15, 2.85, "气隙 30~50 $\\mu$m", fontsize=8.2, color=GREEN)
    ax2.plot(5.0 + 1.1 * np.cos(th), 1.1 + 0.28 * np.sin(th), color=SECONDARY, lw=1.0, ls=":")
    ax2.text(5.0, 0.55, "涡流被气隙隔开", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(5.0, 4.75, "Q 约 30~60", ha="center", fontsize=9.5, color="#333333")
    return save(fig, "4.50", "suspended-inductor", output_dir)


def _resonator_cp_circuit(output_dir: Path | None) -> Path:
    """电容式谐振器完整等效：静态电容 Cp 与 Lm-Cm-Rm 动支路并联，标 eta=Vp*dC/dx。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=9)
    d = schemdraw.Drawing()
    d.config(unit=1.0)

    d += elm.Dot(open=True).at((0, 3))
    d += elm.Line().at((0, 3)).to((2.0, 3))
    d += elm.Dot().at((2.0, 3))
    d += elm.Capacitor().at((2.0, 3)).down().length(3)
    d += elm.Line().at((2.0, 3)).to((6.4, 3))
    d += elm.Dot().at((6.4, 3))
    d += elm.Inductor().at((6.4, 3)).down().length(1)
    d += elm.Resistor().at((6.4, 2)).down().length(1)
    d += elm.Capacitor().at((6.4, 1)).down().length(1)
    d += elm.Line().at((2.0, 0)).to((6.4, 0))
    d += elm.Ground().at((4.2, 0))

    d += elm.Label().at((0.55, 3.35)).label("端口 1")
    d += elm.Label().at((1.15, 1.5)).label("$C_p$\n静态电容")
    d += elm.Label().at((7.35, 2.5)).label("$L_m$")
    d += elm.Label().at((7.35, 1.5)).label("$R_m$")
    d += elm.Label().at((7.35, 0.5)).label("$C_m$")
    d += elm.Label().at((4.2, 3.55)).label("机械动支路 $L_m$-$C_m$-$R_m$ 串联")
    d += elm.Label().at((4.2, 2.25)).label("$f_0=\\dfrac{1}{2\\pi\\sqrt{L_m C_m}}$")
    d += elm.Label().at((4.2, 1.55)).label("$\\eta = V_p\\,\\partial C/\\partial x$")
    d += elm.Label().at((4.2, 0.95)).label("偏置 $V_p$ 把位移折算成电荷")
    return save_schemdraw(d, "4.50", "resonator-cp-circuit", output_dir)


def _tcf_compensation(output_dir: Path | None) -> Path:
    """谐振频率温度特性：未补偿 -30 ppm/°C，以及三种补偿后的残余斜率。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    temp = np.linspace(-40, 85, 200)
    dt = temp - 25

    ax1.plot(temp, -30 * dt, color=SECONDARY, lw=2.0, label="未补偿：-30 ppm/°C")
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.annotate("+85 °C 时约 -1800 ppm", xy=(85, -1800), xytext=(5, -1500), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("-40 °C 时约 +1950 ppm", xy=(-40, 1950), xytext=(-38, 2240), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(25, 1250, "补偿后三条曲线\n贴在全零附近\n（见右图放大）", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(-40, 85)
    ax1.set_ylim(-2200, 2400)
    ax1.set_xlabel("温度 (°C)")
    ax1.set_ylabel("相对 25 °C 的频率偏差 (ppm)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax1.set_title("(a) 未补偿：温度每升 1 °C 掉 30 ppm", fontsize=10)

    for tcf, color, lab in (
        (-1.0, ORANGE, "SiO$_2$ 补偿（$\\pm$1 ppm/°C）"),
        (-0.1, GREEN, "掺硼补偿（$\\pm$0.1 ppm/°C）"),
        (-0.01, PRIMARY, "PLL 电学补偿（$\\pm$0.01 ppm/°C）"),
    ):
        ax2.plot(temp, tcf * dt, color=color, lw=2.0, label=lab)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.text(88, -60, "SiO$_2$: $\\pm$60 ppm", fontsize=8.2, color=ORANGE, va="center")
    ax2.annotate("掺硼: $\\pm$6 ppm", xy=(85.2, -6), xytext=(88, 14), fontsize=8.2, color=GREEN,
                 va="center", arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))
    ax2.annotate("PLL: $\\pm$0.6 ppm", xy=(85.2, -0.6), xytext=(88, -22), fontsize=8.2, color=PRIMARY,
                 va="center", arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax2.set_xlim(-40, 124)
    ax2.set_ylim(-80, 80)
    ax2.set_xticks([-40, -20, 0, 20, 40, 60, 80])
    ax2.set_xlabel("温度 (°C)")
    ax2.set_ylabel("残余频率偏差 (ppm)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8)
    ax2.set_title("(b) 补偿后放大：残余斜率被压低 1~3 个量级", fontsize=10)
    return save(fig, "4.50", "tcf-compensation", output_dir)


def _clock_generator(output_dir: Path | None) -> Path:
    """MEMS 谐振器 + CMOS PLL 的可编程时钟发生器框图。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=2.8)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    def box(x, y, w, h, text, face, edge):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=1.3))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9, color="#222222")

    def arr(x0, x1, y, label):
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.4))
        ax.text((x0 + x1) / 2, y + 0.22, label, ha="center", fontsize=7.5, color="#555555")

    box(0.2, 1.5, 1.9, 1.4, "MEMS 谐振器\n高 Q，$f_0$", "#EAF2F8", PRIMARY)
    box(3.1, 1.5, 1.8, 1.4, "振荡器\n维持振荡", "#EAF2F8", PRIMARY)
    box(5.9, 1.5, 1.8, 1.4, "CMOS PLL\n倍频 / 锁定", "#FFF4E0", ORANGE)
    box(8.7, 1.5, 1.6, 1.4, "分频器\n数字可编程", "#EAF2F8", PRIMARY)
    box(11.3, 1.5, 1.8, 1.4, "时钟输出\n0.1~727 MHz", "#E8F5EE", GREEN)
    box(5.6, 3.5, 2.4, 0.85, "温度补偿（查表 / PLL）", "#F4F4F4", GREY)
    arr(2.1, 3.1, 2.2, "机械 $\\to$ 电")
    arr(4.9, 5.9, 2.2, "参考 $f_0$")
    arr(7.7, 8.7, 2.2, "$N\\cdot f_0$")
    arr(10.3, 11.3, 2.2, "分频")
    ax.annotate("", xy=(6.8, 3.5), xytext=(6.8, 2.9),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.3, ls="--"))
    ax.text(0.2, 0.45, "任意频率输出、快速启动、小尺寸、抗冲击：谐振器提供稳定频率基准，PLL 与分频器负责合成与编程",
            fontsize=8.5, color="#555555")
    ax.set_title("MEMS 谐振器 + CMOS PLL = 可编程时钟发生器", fontsize=10)
    return save(fig, "4.50", "clock-generator", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _comb_drive(output_dir),
        _resonator_equivalent(output_dir),
        _pull_in(output_dir),
        _pull_in_calc(output_dir),
        _piezo_d33_d31(output_dir),
        _hot_cold_arm(output_dir),
        _lorentz_force(output_dir),
        _actuator_compare(output_dir),
        _rf_switch(output_dir),
        _rf_varactor_cv(output_dir),
        _suspended_inductor(output_dir),
        _resonator_cp_circuit(output_dir),
        _tcf_compensation(output_dir),
        _clock_generator(output_dir),
    ]
