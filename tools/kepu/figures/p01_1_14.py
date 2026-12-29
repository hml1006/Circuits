"""1.14 电容：平行板结构、RC 充放电曲线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.14"]


def _structure_rc(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch

    fig, (ax_s, ax_c) = plt.subplots(1, 2, figsize=(9.4, 3.9))

    # 左：平行板电容器结构。
    ax_s.plot([0, 0], [-1.0, 1.0], color=PRIMARY, lw=5, solid_capstyle="butt")
    ax_s.plot([1.4, 1.4], [-1.0, 1.0], color=PRIMARY, lw=5, solid_capstyle="butt")
    for y in (-0.75, -0.25, 0.25, 0.75):
        ax_s.text(-0.13, y, "+", color=SECONDARY, fontsize=14, ha="center", va="center")
        ax_s.plot([1.31, 1.49], [y, y], color=PRIMARY, lw=2.2, solid_capstyle="butt")
    for y in (-0.55, 0.0, 0.55):
        ax_s.add_patch(
            FancyArrowPatch((0.12, y), (1.28, y), arrowstyle="->", color=ACCENT, lw=1.3,
                            mutation_scale=10)
        )
    ax_s.annotate(
        "",
        xy=(1.4, -1.28),
        xytext=(0.0, -1.28),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_s.text(0.7, -1.5, "间距 $d$", ha="center", fontsize=10)
    ax_s.annotate(
        "",
        xy=(-0.42, 1.0),
        xytext=(-0.42, -1.0),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_s.text(-0.52, 0.0, "极板面积\n$S$", ha="right", va="center", fontsize=10)
    ax_s.text(0.7, 1.3, "介质 $\\varepsilon_r$", ha="center", fontsize=10, color=ACCENT)
    ax_s.text(0.7, 2.02, "$C = \\varepsilon_r \\varepsilon_0 S / d$", ha="center", fontsize=13,
              color=PRIMARY)
    ax_s.set_xlim(-1.2, 2.1)
    ax_s.set_ylim(-1.7, 2.2)
    ax_s.set_aspect("equal")
    ax_s.axis("off")
    ax_s.set_title("平行板电容器：面积、间距、介质决定电容")

    # 右：RC 充放电曲线。
    x = np.linspace(0.0, 5.0, 400)
    charge = 1.0 - np.exp(-x)
    discharge = np.exp(-x)
    ax_c.plot(x, charge, color=PRIMARY, label="充电 $1-e^{-t/\\tau}$")
    ax_c.plot(x, discharge, color=SECONDARY, label="放电 $e^{-t/\\tau}$")
    ax_c.axhline(0.632, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axhline(0.368, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.axvline(5.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_c.plot([1.0], [0.632], "o", color=PRIMARY)
    ax_c.plot([1.0], [0.368], "o", color=SECONDARY)
    ax_c.annotate("$t=\\tau$：63%", xy=(1.0, 0.632), xytext=(1.55, 0.8), fontsize=9,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_c.annotate("$t=5\\tau$：约 99%", xy=(5.0, 0.993), xytext=(2.75, 0.40), fontsize=9,
                  arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9))
    ax_c.set_xlim(0, 5.3)
    ax_c.set_ylim(-0.03, 1.16)
    ax_c.set_xlabel("时间 $t/\\tau$（$\\tau = RC$）")
    ax_c.set_ylabel("电压比例 $u_C/E$")
    ax_c.set_title("RC 充放电：先快后慢的指数过程")
    ax_c.grid(True, linestyle="--")
    ax_c.legend(loc="lower right", fontsize=9)

    fig.suptitle("电容：结构决定容量，RC 决定快慢")
    fig.tight_layout()
    return save_svg(fig, "1.14", "capacitor-structure-rc", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.14）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, save


def _bucket_cap(output_dir: Path | None) -> Path:
    """水桶类比：同样水位 U 下，桶底面积 C 越大，装的水量 Q 越多。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)

    def bucket(x0, width, label_top, note):
        bottom, height = 0.35, 2.3
        ax.plot(
            [x0, x0, x0 + width, x0 + width],
            [bottom + height, bottom, bottom, bottom + height],
            color="#333333",
            lw=2.2,
        )
        level = 1.85
        ax.add_patch(
            mp.Rectangle(
                (x0 + 0.05, bottom + 0.03), width - 0.1, level - bottom - 0.03,
                facecolor=SKY, edgecolor="none", alpha=0.45,
            )
        )
        ax.plot([x0 + 0.05, x0 + width - 0.05], [level, level], color=PRIMARY, lw=1.8)
        ax.text(x0 + width / 2, bottom + height + 0.22, label_top, ha="center", fontsize=10)
        ax.text(x0 + width / 2, bottom - 0.32, note, ha="center", fontsize=9, color="#333333")

    bucket(0.5, 2.6, "大桶：底面积 $C$ 大", "同样水位，水量 $Q$ 多")
    bucket(4.2, 1.1, "小桶：底面积 $C$ 小", "同样水位，水量 $Q$ 少")
    ax.plot([0.3, 5.7], [1.85, 1.85], ls="--", color=GREY, lw=1.0)
    ax.text(5.8, 1.85, "水位 $U$（电压）", va="center", fontsize=9, color=PRIMARY)
    ax.text(1.8, 1.2, "水量\n$Q$（电荷）", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.text(4.75, 1.2, "$Q$ 少", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax.text(3.0, 3.35, "$Q = C U$：水量 = 底面积 乘 水位", ha="center", fontsize=12, color=PRIMARY)
    ax.set_xlim(0.0, 7.3)
    ax.set_ylim(-0.15, 3.65)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("电容像水桶：底面积越大，同样水位装得越多", fontsize=10)
    return save(fig, "1.14", "cap-bucket-analogy", output_dir)


def _cap_formula_curves(output_dir: Path | None) -> Path:
    """平行板电容：C 随 d 反比下降（双曲线），随 εr 正比上升（直线）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)

    d_rel = np.linspace(0.5, 3.0, 300)
    ax1.plot(d_rel, 1.0 / d_rel, color=PRIMARY, lw=2.0)
    ax1.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0, 2.0], [1.0, 0.5], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "$d$ 加倍\n$C$ 减半", xy=(2.0, 0.5), xytext=(2.15, 1.15), fontsize=9, color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.set_xlim(0.5, 3.0)
    ax1.set_ylim(0.0, 2.2)
    ax1.set_xlabel("间距 $d$（相对 $d_0$）")
    ax1.set_ylabel("电容 $C$（相对 $C_0$）")
    ax1.grid(True, ls="--")
    ax1.set_title("间距越大，电容越小（反比）", fontsize=10)

    epsr = np.linspace(0.0, 6.0, 300)
    ax2.plot(epsr, epsr, color=SECONDARY, lw=2.0)
    ax2.plot([1.0, 2.0, 4.0], [1.0, 2.0, 4.0], "o", color=PRIMARY, ms=6)
    ax2.annotate(
        "$\\varepsilon_r$ 加倍\n$C$ 加倍", xy=(4.0, 4.0), xytext=(2.3, 5.2), fontsize=9, color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
    )
    ax2.set_xlim(0.0, 6.0)
    ax2.set_ylim(0.0, 6.5)
    ax2.set_xlabel("相对介电常数 $\\varepsilon_r$")
    ax2.set_ylabel("电容 $C$（相对空气）")
    ax2.grid(True, ls="--")
    ax2.set_title("介质越易极化，电容越大（正比）", fontsize=10)
    return save(fig, "1.14", "cap-formula-d-eps", output_dir)


def _field_factors(output_dir: Path | None) -> Path:
    """影响电容的三个因素：面积增大、间距减小、插入介质（偶极子削弱电场）。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=3.2, height=3.5)

    def plates(ax, x_left, x_right, half_h, color=PRIMARY, lw=4.5, dashed=False, alpha=1.0):
        ls = "--" if dashed else "-"
        ax.plot([x_left, x_left], [-half_h, half_h], color=color, lw=lw, ls=ls, alpha=alpha,
                solid_capstyle="butt")
        ax.plot([x_right, x_right], [-half_h, half_h], color=color, lw=lw, ls=ls, alpha=alpha,
                solid_capstyle="butt")

    ax = axes[0]
    plates(ax, -0.14, 1.74, 0.75, color=GREY, lw=2.6, dashed=True, alpha=0.9)
    plates(ax, 0.0, 1.6, 1.15)
    for y in np.linspace(-0.9, 0.9, 5):
        ax.annotate("", xy=(1.48, y), xytext=(0.12, y),
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax.text(0.8, 1.42, "$S$ 增大", ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.8, -1.45, "$C$ 增大", ha="center", fontsize=10, color=PRIMARY)
    ax.text(0.8, -1.78, "虚线：原极板", ha="center", fontsize=8, color=GREY)
    ax.set_title("面积 $S$ 增大", fontsize=10)

    ax = axes[1]
    plates(ax, 0.0, 2.0, 1.0, color=GREY, lw=3.0, dashed=True, alpha=0.8)
    plates(ax, 0.4, 1.6, 1.0)
    for y in np.linspace(-0.8, 0.8, 5):
        ax.annotate("", xy=(1.48, y), xytext=(0.52, y),
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.1))
    ax.annotate("", xy=(1.6, -1.3), xytext=(0.4, -1.3),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax.text(1.0, -1.58, "$d$ 减小", ha="center", fontsize=9, color=PRIMARY)
    ax.text(1.0, -1.88, "$C$ 增大", ha="center", fontsize=10, color=PRIMARY)
    ax.text(1.0, 1.45, "虚线：原间距", ha="center", fontsize=8, color=GREY)
    ax.set_title("间距 $d$ 减小", fontsize=10)

    ax = axes[2]
    plates(ax, 0.0, 1.8, 1.0)
    ax.add_patch(
        mp.Rectangle((0.25, -0.95), 1.3, 1.9, facecolor="#FFF4D6", edgecolor=ORANGE, lw=1.0, alpha=0.75)
    )
    ax.text(0.9, 1.12, "介质 $\\varepsilon_r$", ha="center", fontsize=9, color=ORANGE)
    for x in (0.6, 1.2):
        for y in (-0.75, 0.0, 0.75):
            ax.add_patch(
                mp.Ellipse((x, y), width=0.34, height=0.13, facecolor="white", edgecolor=ORANGE, lw=0.9)
            )
            ax.text(x - 0.11, y, "-", ha="center", va="center", fontsize=7, color=SECONDARY)
            ax.text(x + 0.11, y, "+", ha="center", va="center", fontsize=7, color=PRIMARY)
    for y in (-0.38, 0.38):
        ax.annotate("", xy=(1.45, y), xytext=(0.35, y),
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(0.9, -1.45, "介质极化，内部电场变弱", ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.9, -1.78, "同样电压存更多 $Q$，$C$ 增大", ha="center", fontsize=9, color=PRIMARY)
    ax.set_title("插入介质", fontsize=10)

    for ax in axes:
        ax.set_xlim(-0.45, 2.25)
        ax.set_ylim(-2.08, 1.65)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.14", "cap-field-factors", output_dir)


def _series_parallel_equiv(output_dir: Path | None) -> Path:
    """串联等效为间距相加（C 变小），并联等效为面积相加（C 变大）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    def cap_h(ax, x0, x1, y_top, y_bot, lw=3.5):
        ax.plot([x0, x1], [y_top, y_top], color=PRIMARY, lw=lw, solid_capstyle="butt")
        ax.plot([x0, x1], [y_bot, y_bot], color=PRIMARY, lw=lw, solid_capstyle="butt")

    def cap_v(ax, x_l, x_r, y0, y1, lw=3.5):
        ax.plot([x_l, x_l], [y0, y1], color=PRIMARY, lw=lw, solid_capstyle="butt")
        ax.plot([x_r, x_r], [y0, y1], color=PRIMARY, lw=lw, solid_capstyle="butt")

    # 左：串联 = 间距相加
    cap_h(ax1, 0.2, 1.5, 2.75, 2.35)
    cap_h(ax1, 0.2, 1.5, 1.75, 1.35)
    ax1.plot([1.5, 1.5], [2.35, 1.75], color="#333333", lw=1.2)
    ax1.annotate("", xy=(0.05, 2.35), xytext=(0.05, 2.75),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.9))
    ax1.annotate("", xy=(0.05, 1.35), xytext=(0.05, 1.75),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.9))
    ax1.text(-0.02, 2.55, "$d$", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(-0.02, 1.55, "$d$", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(0.85, 3.05, "两个电容串联", ha="center", fontsize=9, color="#333333")
    ax1.annotate("", xy=(2.5, 2.05), xytext=(1.85, 2.05),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax1.text(2.18, 2.28, "等效", ha="center", fontsize=8.5, color=GREY)
    cap_h(ax1, 2.75, 4.05, 2.55, 1.75)
    ax1.annotate("", xy=(2.62, 1.75), xytext=(2.62, 2.55),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.9))
    ax1.text(2.58, 2.15, "$2d$", ha="right", va="center", fontsize=9, color=ORANGE)
    ax1.text(3.4, 3.05, "等效间距相加", ha="center", fontsize=9, color="#333333")
    ax1.text(2.15, 0.65, "串联总电容 $C_{eq} = C/2$（变小）", ha="center", fontsize=10, color=PRIMARY)
    ax1.set_title("串联：间距相加，电容变小", fontsize=10)
    ax1.set_xlim(-0.5, 4.3)
    ax1.set_ylim(0.35, 3.35)
    ax1.set_aspect("equal")
    ax1.axis("off")

    # 右：并联 = 面积相加
    cap_v(ax2, 0.3, 0.65, 1.55, 2.75)
    cap_v(ax2, 0.95, 1.30, 1.55, 2.75)
    ax2.plot([0.3, 0.3, 0.95, 0.95], [2.75, 2.95, 2.95, 2.75], color="#333333", lw=1.0)
    ax2.plot([0.65, 0.65, 1.30, 1.30], [1.55, 1.35, 1.35, 1.55], color="#333333", lw=1.0)
    ax2.text(0.48, 3.1, "$S$", ha="center", fontsize=9, color=ORANGE)
    ax2.text(1.13, 3.1, "$S$", ha="center", fontsize=9, color=ORANGE)
    ax2.text(0.8, 3.38, "两个电容并联", ha="center", fontsize=9, color="#333333")
    ax2.annotate("", xy=(2.45, 2.15), xytext=(1.75, 2.15),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax2.text(2.1, 2.38, "等效", ha="center", fontsize=8.5, color=GREY)
    cap_v(ax2, 2.75, 3.50, 1.55, 2.75)
    ax2.text(3.12, 3.1, "$2S$", ha="center", fontsize=9, color=ORANGE)
    ax2.text(3.1, 3.38, "等效面积相加", ha="center", fontsize=9, color="#333333")
    ax2.text(2.1, 0.75, "并联总电容 $C_{eq} = 2C$（变大）", ha="center", fontsize=10, color=PRIMARY)
    ax2.set_title("并联：面积相加，电容变大", fontsize=10)
    ax2.set_xlim(-0.1, 4.3)
    ax2.set_ylim(0.45, 3.65)
    ax2.set_aspect("equal")
    ax2.axis("off")
    return save(fig, "1.14", "cap-series-parallel-equiv", output_dir)


def _charge_energy(output_dir: Path | None) -> Path:
    """充电能量去向：电源输出 CE^2，一半存入电场，一半消耗在电阻。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=2.9)

    def box(x, y, w, h, text, color):
        ax.add_patch(
            mp.FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                facecolor=color, edgecolor="#555555", lw=1.0, alpha=0.35,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9.5, color="#222222")

    box(0.2, 1.05, 2.3, 1.0, "电源输出总能量\n$W = QE = CE^2$", PRIMARY)
    box(3.7, 1.85, 2.6, 0.95, "存入电场（电容）\n$\\frac{1}{2}CE^2$", GREEN)
    box(3.7, 0.25, 2.6, 0.95, "消耗在电阻发热\n$\\frac{1}{2}CE^2$", ORANGE)
    arrow(ax, (2.55, 1.75), (3.65, 2.30), color=GREEN, lw=1.6)
    arrow(ax, (2.55, 1.35), (3.65, 0.80), color=ORANGE, lw=1.6)
    ax.text(3.0, 2.32, "一半", ha="center", fontsize=9, color=GREEN)
    ax.text(3.0, 0.78, "一半", ha="center", fontsize=9, color=ORANGE)
    ax.text(3.0, -0.22, "以 5 V、10 $\\mu$F 为例：$CE^2 = 250\\ \\mu$J，两项各 125 $\\mu$J；与 $R$ 大小无关",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(0.0, 6.5)
    ax.set_ylim(-0.45, 3.0)
    ax.axis("off")
    ax.set_title("充电能量去向：电源输出的一半存进电场，一半耗在电阻", fontsize=10)
    return save(fig, "1.14", "cap-charge-energy", output_dir)


def _discharge_direction(output_dir: Path | None) -> Path:
    """充电电流流入正极板，放电电流流出正极板，方向相反。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.2)

    def loop(d, with_source):
        if with_source:
            d += elm.SourceV().at((0, 0)).up().length(1.6).label("$E$", loc="bottom")
        else:
            d += elm.Line().at((0, 0)).up().length(1.6)
        d += elm.Resistor().at((0, 1.6)).right().length(1.8).label("$R$", loc="top")
        d += elm.Capacitor().at((1.8, 1.6)).down().length(1.6).label("$C$", loc="bottom")
        d += elm.Line().at((1.8, 0)).left().length(1.8)

    circuit(ax1, lambda d: loop(d, True))
    ax1.annotate("", xy=(0.3, -0.22), xytext=(1.5, -0.22),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax1.text(0.9, -0.55, "充电电流：流入正极板", ha="center", fontsize=9, color=SECONDARY)
    ax1.set_ylim(-0.8, 2.75)
    ax1.set_title("充电：电源把电荷搬到极板", fontsize=10)

    circuit(ax2, lambda d: loop(d, False))
    ax2.annotate("", xy=(1.5, -0.22), xytext=(0.3, -0.22),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax2.text(0.9, -0.55, "放电电流：流出正极板", ha="center", fontsize=9, color=SECONDARY)
    ax2.set_ylim(-0.8, 2.75)
    ax2.set_title("放电：正负电荷中和，电流反向", fontsize=10)
    return save(fig, "1.14", "cap-discharge-direction", output_dir)


def _rc_dual_curve(output_dir: Path | None) -> Path:
    """同坐标画 u_C 与 i：充电与放电电压、电流都按指数变化，电流方向相反。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    x = np.linspace(0.0, 5.0, 500)
    ax.plot(x, 1 - np.exp(-x), color=PRIMARY, lw=2.0, label="充电 $u_C/E$")
    ax.plot(x, np.exp(-x), color=SECONDARY, lw=2.0, label="充电 $i/(E/R)$")
    ax.plot(x, np.exp(-x), color=PRIMARY, lw=2.2, ls="--", label="放电 $u_C/U_0$")
    ax.plot(x, -np.exp(-x), color=SECONDARY, lw=1.5, ls="--", label="放电 $i/(U_0/R)$")
    ax.axhline(0, color=GREY, lw=0.8)
    for yv in (0.632, 0.368, -0.368):
        ax.axhline(yv, color=GREY, ls=":", lw=1.0)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.plot([1.0], [1 - np.exp(-1)], "o", color=PRIMARY, ms=6)
    ax.plot([1.0], [np.exp(-1)], "o", color=SECONDARY, ms=6)
    ax.plot([1.0], [-np.exp(-1)], "o", color=SECONDARY, ms=6)
    ax.annotate(
        "$t=\\tau$：充电到 63.2%", xy=(1.0, 0.632), xytext=(1.35, 0.86), fontsize=9, color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
    )
    ax.annotate(
        "$t=\\tau$：放电剩 36.8%\n（电流也降到 36.8%）", xy=(1.0, 0.368), xytext=(2.35, 0.52),
        fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.annotate(
        "放电电流为负\n方向与充电相反", xy=(1.0, -0.368), xytext=(2.0, -0.72), fontsize=9,
        color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.text(4.85, -0.16, "放电电压与充电电流同形：都按 $e^{-t/\\tau}$ 衰减", ha="right", fontsize=8.5,
            color="#555555")
    ax.set_xlim(0, 5.0)
    ax.set_ylim(-1.05, 1.15)
    ax.set_xlabel("时间 $t/\\tau$（$\\tau = RC$）")
    ax.set_ylabel("归一化值")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("RC 充放电：电压与电流同时按指数变化，电流方向相反", fontsize=10)
    return save(fig, "1.14", "cap-rc-dual-curve", output_dir)


def _rc_example(output_dir: Path | None) -> Path:
    """算一遍：5 V 经 10 kΩ 给 10 μF 充电，τ = 0.1 s。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=8.8, height=3.2, width_ratios=[1.0, 1.35])

    def rc(d):
        d += elm.SourceV().up().label("$E$=5 V")
        d += elm.Line().right().length(0.5)
        d += elm.Resistor().right().label("$R$=10 k$\\Omega$")
        d += elm.Dot()
        d += elm.Line().right().length(0.6)
        d += elm.Dot()
        d += elm.Line().down().length(0.4)
        d += elm.Capacitor().down().label("$C$=10 $\\mu$F", loc="bottom")
        d += elm.Line().down().length(0.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax1, rc)
    ax1.set_title("5 V 经 10 k$\\Omega$ 给 10 $\\mu$F 充电", fontsize=10)

    t = np.linspace(0.0, 0.5, 500)
    u = 5.0 * (1.0 - np.exp(-t / 0.1))
    ax2.plot(t, u, color=PRIMARY, lw=2.0, label="$u_C(t)=5(1-e^{-t/0.1})$")
    ax2.axhline(5.0, color=GREY, ls="--", lw=1.0)
    ax2.text(0.25, 5.12, "5 V 终点", ha="center", fontsize=9, color="#555555")
    ax2.plot([0.1], [3.16], "o", color=SECONDARY, ms=6)
    ax2.annotate("0.1 s：3.16 V（63.2%）", xy=(0.1, 3.16), xytext=(0.13, 2.35), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.plot([0.5], [4.97], "o", color=SECONDARY, ms=6)
    ax2.annotate("0.5 s：4.97 V（99%）", xy=(0.5, 4.97), xytext=(0.26, 4.35), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0.0, 0.5)
    ax2.set_ylim(0.0, 5.8)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("电容电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8)
    ax2.set_title("$\\tau = RC = 0.1$ s", fontsize=10)
    return save(fig, "1.14", "cap-rc-example", output_dir)


def _steady_switch(output_dir: Path | None) -> Path:
    """稳态开关电路：闭合时 C 开路、电压等于并联电阻电压；断开后 C 经 R 放电。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    def closed(d):
        d += elm.SourceV().at((0, 0)).up().length(1.6).label("$E$", loc="bottom")
        d += elm.Line().at((0, 1.6)).right().length(0.8).label("$S$ 闭合", loc="top")
        d += elm.Resistor().at((0.8, 1.6)).right().length(1.4).label("$R_1$", loc="top")
        d += elm.Dot().at((2.2, 1.6))
        d += elm.Resistor().at((2.2, 1.6)).down().length(1.6).label("$R$", loc="bottom")
        d += elm.Line().at((2.2, 0)).left().length(2.2)
        d += elm.Line().at((2.2, 1.6)).right().length(1.0)
        d += elm.Capacitor().at((3.2, 1.6)).down().length(1.6).label("$C$", loc="bottom")
        d += elm.Line().at((3.2, 0)).left().length(1.0)

    circuit(ax1, closed)
    ax1.text(1.35, 0.78, "稳态：$C$ 开路\n$I_C = 0$", ha="center", va="center", fontsize=8.5, color=PRIMARY)
    ax1.text(2.2, -0.42, "$U_C = U_R = \\frac{R}{R_1+R}E$", ha="center", fontsize=10, color=PRIMARY)
    ax1.set_ylim(-0.75, 2.75)
    ax1.set_title("$S$ 闭合达稳态：$C$ 两端电压等于并联电阻电压", fontsize=10)

    def discharge(d):
        d += elm.Capacitor().at((0, 1.6)).down().length(1.6).label("$C$", loc="bottom")
        d += elm.Line().at((0, 0)).right().length(1.8)
        d += elm.Resistor().at((1.8, 0)).up().length(1.6).label("$R$", loc="bottom")
        d += elm.Line().at((1.8, 1.6)).left().length(1.8)

    circuit(ax2, discharge)
    ax2.annotate("", xy=(1.55, 1.85), xytext=(0.25, 1.85),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax2.text(0.9, 2.1, "放电电流 $i$", ha="center", fontsize=9, color=SECONDARY)
    ax2.text(0.9, 0.78, "$\\tau = RC$\n电场能变热能", ha="center", va="center", fontsize=9, color="#333333")
    ax2.set_ylim(-0.6, 2.75)
    ax2.set_title("$S$ 断开：$C$ 通过 $R$ 放电", fontsize=10)
    return save(fig, "1.14", "cap-steady-switch", output_dir)


def _steady_steps(output_dir: Path | None) -> Path:
    """含电容稳态分析四步：断开支路、求开路电压、算电荷、判极性。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=6.6, height=4.2)
    steps = [
        "1. 画稳态等效电路：电容支路视为开路",
        "2. 求断开处的开路电压 $U_C$（常等于并联电阻电压）",
        "3. 算电荷量：$Q = C U_C$",
        "4. 判断极板正负：看电流方向或电源极性",
    ]
    ys = [6.4, 4.75, 3.1, 1.45]
    for y, text in zip(ys, steps):
        ax.add_patch(
            mp.FancyBboxPatch(
                (0.7, y), 8.6, 1.0, boxstyle="round,pad=0.05,rounding_size=0.12",
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2,
            )
        )
        ax.text(5.0, y + 0.5, text, ha="center", va="center", fontsize=9.5, color="#222222")
    for y0, y1 in zip(ys[:-1], ys[1:]):
        arrow(ax, (5.0, y0), (5.0, y1 + 1.0), color=ORANGE, lw=1.6)
    ax.text(5.0, 0.65, "开关动作后：按新稳态重算，电荷变化量 $\\Delta Q = C\\,\\Delta U$",
            ha="center", fontsize=9, color="#555555")
    ax.set_xlim(0.2, 9.8)
    ax.set_ylim(0.25, 7.75)
    ax.axis("off")
    ax.set_title("含电容直流稳态分析四步", fontsize=10)
    return save(fig, "1.14", "cap-steady-steps", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _structure_rc(output_dir),
        _bucket_cap(output_dir),
        _cap_formula_curves(output_dir),
        _field_factors(output_dir),
        _series_parallel_equiv(output_dir),
        _charge_energy(output_dir),
        _discharge_direction(output_dir),
        _rc_dual_curve(output_dir),
        _rc_example(output_dir),
        _steady_switch(output_dir),
        _steady_steps(output_dir),
    ]
