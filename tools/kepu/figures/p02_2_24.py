"""2.24 电机驱动：H 桥四开关与 BLDC 六步换相波形。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["2.24"]


def _h_bridge(output_dir: Path | None) -> Path:
    """H 桥：四只开关，对角导通实现正反转。"""
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.SourceV().at((-2.2, 0)).up().to((-2.2, 5)).label("$V_{dc}$")
    d += elm.Line().at((-2.2, 5)).to((0, 5))
    d += elm.Line().at((-2.2, 0)).to((0, 0))

    d += elm.Switch().at((0, 5)).down().to((0, 3))
    d += elm.Switch().at((0, 3)).down().to((0, 0))
    d += elm.Dot().at((0, 3))

    d += elm.Line().at((0, 5)).to((4, 5))
    d += elm.Switch().at((4, 5)).down().to((4, 3))
    d += elm.Switch().at((4, 3)).down().to((4, 0))
    d += elm.Dot().at((4, 3))
    d += elm.Line().at((0, 0)).to((4, 0))

    d += elm.Motor().at((0, 3)).right().to((4, 3)).label("M")

    d += elm.Label().at((-0.45, 4.2)).label("S1")
    d += elm.Label().at((-0.45, 1.5)).label("S2")
    d += elm.Label().at((4.45, 4.2)).label("S3")
    d += elm.Label().at((4.45, 1.5)).label("S4")
    d += elm.Label().at((2, 5.75)).label("正转：S1、S4 通\n反转：S2、S3 通")
    d += elm.Label().at((2, -0.55)).label("制动：下管全通，电机能量回馈")
    return save_schemdraw(d, "2.24", "h-bridge", output_dir)


def _six_step(output_dir: Path | None) -> Path:
    """BLDC 三相反电动势与六步换相电流。"""
    plt = setup_matplotlib()
    theta = np.linspace(0, 360, 3000)
    r = np.radians(theta)

    eA = np.sin(r)
    eB = np.sin(r - 2 * np.pi / 3)
    eC = np.sin(r + 2 * np.pi / 3)

    deg = theta % 360
    iA = np.select(
        [(deg < 60), (deg < 120), (deg >= 180) & (deg < 240)],
        [1.0, 1.0, -1.0],
        default=0.0,
    )
    iB = np.select(
        [(deg >= 120) & (deg < 240), (deg < 120) | (deg >= 300)],
        [1.0, -1.0],
        default=0.0,
    )
    iC = np.select(
        [(deg < 60) | ((deg >= 120) & (deg < 180)), (deg >= 240)],
        [-1.0, 1.0],
        default=0.0,
    )

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.4, 5.0), sharex=True, gridspec_kw={"height_ratios": [1, 1]}
    )

    for k in range(7):
        for ax in (ax1, ax2):
            ax.axvline(k * 60, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.7)
        if k < 6:
            ax1.text(k * 60 + 30, 1.18, f"{k + 1}", ha="center", fontsize=9,
                     color=OKABE_ITO["grey"])

    ax1.plot(theta, eA, color=PRIMARY, label="$e_A$")
    ax1.plot(theta, eB, color=SECONDARY, label="$e_B$")
    ax1.plot(theta, eC, color=ACCENT, label="$e_C$")
    ax1.axhline(0, color="black", linewidth=0.6)
    ax1.set_ylabel("反电动势（标幺）")
    ax1.set_ylim(-1.35, 1.35)
    ax1.set_title("BLDC 六步换相：每 60° 切换一次导通相")
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="lower left", ncol=3, fontsize=8)

    ax2.step(theta, iA, where="post", color=PRIMARY, label="$i_A$")
    ax2.step(theta, iB, where="post", color=SECONDARY, label="$i_B$")
    ax2.step(theta, iC, where="post", color=ACCENT, label="$i_C$")
    ax2.axhline(0, color="black", linewidth=0.6)
    ax2.set_xlabel("电角度 (°)")
    ax2.set_ylabel("相电流（标幺）")
    ax2.set_ylim(-1.35, 1.35)
    ax2.set_xlim(0, 360)
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="lower left", ncol=3, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.24", "bldc-six-step", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.24）：剖面、机械特性、驱动模式、位置检测与控制链
# ---------------------------------------------------------------------------

from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

from common import save_dot  # noqa: E402
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, dot_graph, panel_grid, save  # noqa: E402


def _dc_motor_section(output_dir: Path | None) -> Path:
    """直流有刷电机剖面：定子磁极、转子电枢、换向器与电刷（正文 2.1）。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=4.8)
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.1, 8.5)
    ax.set_aspect("equal")
    ax.axis("off")

    # 定子磁极
    ax.add_patch(Rectangle((0.4, 4.2), 1.4, 3.2, facecolor="#F6C9BE", edgecolor="#8A3B2E", lw=1.2))
    ax.add_patch(Rectangle((8.2, 4.2), 1.4, 3.2, facecolor="#C7DDF2", edgecolor="#2F5E8A", lw=1.2))
    ax.text(1.1, 5.8, "N", ha="center", va="center", fontsize=14, color="#8A3B2E")
    ax.text(8.9, 5.8, "S", ha="center", va="center", fontsize=14, color="#2F5E8A")
    ax.text(1.1, 3.95, "定子\n永磁体", ha="center", va="top", fontsize=8, color="#555555")
    ax.text(8.9, 3.95, "定子\n永磁体", ha="center", va="top", fontsize=8, color="#555555")

    # 磁场
    for y in (6.5, 5.1):
        ax.annotate("", xy=(8.1, y), xytext=(1.9, y),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0, ls="--"))
    ax.text(5.0, 8.05, "磁场 $B$：由 N 极指向 S 极", ha="center", fontsize=8.5, color="#555555")

    # 转子
    ax.add_patch(Circle((5.0, 5.8), 1.55, facecolor="#F4F4F4", edgecolor="#555555", lw=1.4))
    ax.text(5.0, 4.72, "转子（电枢绕组）", ha="center", fontsize=8, color="#555555")
    ax.plot([3.75, 3.75, 6.25, 6.25], [4.35, 6.95, 6.95, 4.35], color=ACCENT, lw=1.5)
    ax.plot([3.75, 4.55], [4.35, 3.05], color=ACCENT, lw=1.5)
    ax.plot([6.25, 5.45], [4.35, 3.05], color=ACCENT, lw=1.5)
    for x, into in ((3.75, True), (6.25, False)):
        ax.add_patch(Circle((x, 5.8), 0.2, facecolor="white", edgecolor=ACCENT, lw=1.5, zorder=5))
        if into:
            ax.plot([x - 0.09, x + 0.09], [5.71, 5.89], color=SECONDARY, lw=1.5, zorder=6)
            ax.plot([x - 0.09, x + 0.09], [5.89, 5.71], color=SECONDARY, lw=1.5, zorder=6)
        else:
            ax.plot([x], [5.8], "o", color=PRIMARY, ms=4, zorder=6)

    # 安培力与转向
    ax.annotate("", xy=(3.45, 4.75), xytext=(3.45, 5.65),
                arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.8))
    ax.annotate("", xy=(6.55, 6.85), xytext=(6.55, 5.95),
                arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.8))
    ax.text(3.28, 4.55, "$F$ 向下", ha="right", fontsize=8, color=PURPLE)
    ax.text(6.72, 6.95, "$F$ 向上", ha="left", fontsize=8, color=PURPLE)
    ax.add_patch(FancyArrowPatch((5.35, 7.0), (6.55, 6.95), arrowstyle="-|>",
                                 mutation_scale=14, color=ORANGE, lw=1.8,
                                 connectionstyle="arc3,rad=-0.35"))
    ax.text(5.95, 7.5, "转向", ha="center", fontsize=8, color=ORANGE)

    # 换向器、电刷与电源
    ax.plot([5.0, 5.0], [4.25, 3.25], color="black", lw=2.5)
    ax.add_patch(Arc((5.0, 2.55), 1.3, 1.3, theta1=20, theta2=160, color=ORANGE, lw=4.5))
    ax.add_patch(Arc((5.0, 2.55), 1.3, 1.3, theta1=200, theta2=340, color=ORANGE, lw=4.5))
    ax.add_patch(Rectangle((3.95, 2.44), 0.32, 0.22, facecolor="black"))
    ax.add_patch(Rectangle((5.73, 2.44), 0.32, 0.22, facecolor="black"))
    ax.text(6.55, 2.75, "换向器\n（两个半环，随转子转）", ha="left", va="center", fontsize=8, color=ORANGE)
    ax.text(3.15, 2.15, "电刷（不动）", ha="center", fontsize=8, color="black")
    ax.plot([4.11, 4.11, 4.65], [2.44, 1.0, 1.0], color="#333333", lw=1.3)
    ax.plot([4.65, 4.65], [0.7, 1.3], color="#333333", lw=2.4)
    ax.plot([4.95, 4.95], [0.82, 1.18], color="#333333", lw=3.6)
    ax.plot([4.95, 5.89, 5.89], [1.0, 1.0, 2.44], color="#333333", lw=1.3)
    ax.text(4.8, 0.35, "直流电源 $V_a$", ha="center", fontsize=8, color="#333333")
    ax.text(0.2, -0.62, "×：电流流入纸面，受力向下；·：电流流出纸面，受力向上。\n"
                        "换向器每过中性面交换电刷接法：线圈电流反向，转矩方向不变。",
            fontsize=8, color="#333333", va="top")
    ax.set_title("直流有刷电机剖面：换向器翻转电流，转矩始终同向", fontsize=10)
    return save(fig, "2.24", "dc-motor-section", output_dir)


def _motor_mech_curve(output_dir: Path | None) -> Path:
    """转速-转矩特性：不同电枢电压的直线族，斜率 -Ra/(ke kt)（正文 2.2）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    ke = kt = 0.05
    ra = 0.5
    slope = ra / (ke * kt)
    te = np.linspace(0, 4.2, 300)
    for va, c in ((12, GREY), (24, PRIMARY), (36, SKY)):
        w = va / ke - slope * te
        m = w >= 0
        ax.plot(te[m], w[m], color=c, lw=2.2 if va == 24 else 1.7, label="$V_a$=%d V" % va)
        w0 = va / ke
        tst = kt * va / ra
        ax.plot([0], [w0], "o", color=c, ms=5)
        ax.plot([tst], [0], "o", color=c, ms=5)
        ax.annotate("%d" % round(w0), xy=(0, w0), xytext=(6, 2), textcoords="offset points",
                    fontsize=8, color=c)
        ax.annotate("%.1f" % tst, xy=(tst, 0), xytext=(4, 4), textcoords="offset points",
                    fontsize=8, color=c, ha="left")
    ax.plot([1.0, 2.0, 2.0], [280, 280, 80], ls="--", color=ORANGE, lw=1.2)
    ax.annotate("每加 1 N·m，转速掉 200 rad/s\n斜率 $-R_a/(k_e k_t)$",
                xy=(1.55, 280), xytext=(2.2, 310), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(0.12, 762, "纵轴截距：空载转速 $\\omega_0=V_a/k_e$\n横轴截距：堵转转矩 $T_{stall}=k_tV_a/R_a$",
            fontsize=8, color="#555555", va="center")
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 800)
    ax.set_xlabel("电磁转矩 $T_e$ (N·m)")
    ax.set_ylabel("转速 $\\omega$ (rad/s)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("机械特性：抬高电压整条线平移，斜率只由电阻与常数决定", fontsize=10)
    return save(fig, "2.24", "motor-mech-curve", output_dir)


def _motor_example_24v(output_dir: Path | None) -> Path:
    """算一遍：24 V、0.5 Ω、ke=kt=0.05 的工作点、空载、堵转与电压分配。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.35, 1.0])
    ke = kt = 0.05
    ra = 0.5
    te = np.linspace(0, 2.7, 300)
    w = 24 / ke - ra / (ke * kt) * te
    ax1.plot(te, w, color=PRIMARY, lw=2.0, label="$\\omega=480-200T_e$")
    ax1.axhline(480, color=GREY, ls=":", lw=0.8)
    ax1.axhline(280, color=GREY, ls=":", lw=0.8)
    ax1.plot([0], [480], "o", color=GREY, ms=5)
    ax1.annotate("空载 480 rad/s", xy=(0, 480), xytext=(8, 2), textcoords="offset points",
                 fontsize=8.5, color="#555555")
    ax1.plot([1.0], [280], "o", color=SECONDARY, ms=7)
    ax1.annotate("工作点 $T_e$=1 N·m\n280 rad/s（2674 r/min）", xy=(1.0, 280), xytext=(1.18, 185),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([2.4], [0], "o", color=GREY, ms=5)
    ax1.annotate("堵转 2.4 N·m", xy=(2.4, 0), xytext=(-62, 12), textcoords="offset points",
                 fontsize=8.5, color="#555555",
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax1.annotate("", xy=(0.55, 480), xytext=(0.55, 280),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(0.64, 400, "电阻项掉 200 rad/s", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(0, 2.7)
    ax1.set_ylim(0, 520)
    ax1.set_xlabel("电磁转矩 $T_e$ (N·m)")
    ax1.set_ylabel("转速 $\\omega$ (rad/s)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax1.set_title("24 V 电机的转速-转矩线", fontsize=10)

    ax2.set_xlim(0, 25)
    ax2.set_ylim(0, 1.5)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0, 0.72), 14, 0.42, facecolor=PRIMARY, edgecolor="white", lw=1.0))
    ax2.add_patch(Rectangle((14, 0.72), 10, 0.42, facecolor=SECONDARY, edgecolor="white", lw=1.0))
    ax2.text(7, 0.93, "$E_a$=14 V", ha="center", va="center", color="white", fontsize=9)
    ax2.annotate("$I_aR_a$=10 V", xy=(19, 1.14), xytext=(15.5, 1.33), fontsize=9,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0, 1.28, "电压分配（$V_a$=24 V）", fontsize=9, color="#333333")
    ax2.text(0, 0.55, "$I_a=T_e/k_t$=20 A\n$E_a=k_e\\omega$=0.05×280=14 V\n$I_aR_a$=20×0.5=10 V",
             fontsize=8.5, color="#333333", va="top")
    ax2.text(0, 0.12, "$V_a=E_a+I_aR_a$：14+10=24 V", fontsize=8.5, color="#333333")
    ax2.set_title("同一工作点的电压去向", fontsize=10)
    return save(fig, "2.24", "motor-example-24v", output_dir)


def _h_bridge_modes(output_dir: Path | None) -> Path:
    """H 桥四种工作模式：导通管与电流路径（正文 2.3）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.4)
    modes = [
        ("正转：S1（PWM）、S4 导通", {"S1": "pwm", "S4": "on"}, "lr"),
        ("反转：S2 导通、S3（PWM）导通", {"S2": "on", "S3": "pwm"}, "rl"),
        ("制动：S2、S4 导通，电机被短路", {"S2": "on", "S4": "on"}, "loop"),
        ("滑行：四管全关，无电流通路", {}, "none"),
    ]
    style = {
        "on": ("#D6EFE3", GREEN),
        "pwm": ("#FCE9D6", ORANGE),
        "off": ("#EEEEEE", GREY),
    }
    boxes = {"S1": (1.65, 3.1), "S2": (1.65, 1.3), "S3": (4.35, 3.1), "S4": (4.35, 1.3)}
    for ax, (title, states, path) in zip(axes, modes):
        ax.set_xlim(-0.15, 6.0)
        ax.set_ylim(-0.55, 4.55)
        ax.set_aspect("equal")
        ax.axis("off")
        # 电源
        ax.plot([0.55, 0.55], [3.85, 2.32], color="#333333", lw=1.3)
        ax.plot([0.55, 0.55], [2.08, 0.55], color="#333333", lw=1.3)
        ax.plot([0.22, 0.88], [2.32, 2.32], color="#333333", lw=2.2)
        ax.plot([0.34, 0.76], [2.08, 2.08], color="#333333", lw=3.6)
        ax.text(0.1, 2.62, "$V_{dc}$", fontsize=8.5, color="#333333")
        # 母线与桥臂
        ax.plot([0.55, 5.45], [3.85, 3.85], color="#333333", lw=1.3)
        ax.plot([0.55, 5.45], [0.55, 0.55], color="#333333", lw=1.3)
        for x, s_top, s_bot in ((1.65, "S1", "S2"), (4.35, "S3", "S4")):
            ax.plot([x, x], [3.85, boxes[s_top][1] + 0.23], color="#333333", lw=1.3)
            ax.plot([x, x], [boxes[s_top][1] - 0.23, 2.2], color="#333333", lw=1.3)
            ax.plot([x, x], [2.2, boxes[s_bot][1] + 0.23], color="#333333", lw=1.3)
            ax.plot([x, x], [boxes[s_bot][1] - 0.23, 0.55], color="#333333", lw=1.3)
            for s in (s_top, s_bot):
                xc, yc = boxes[s]
                fc, ec = style[states.get(s, "off")]
                ax.add_patch(Rectangle((xc - 0.39, yc - 0.23), 0.78, 0.46,
                                       facecolor=fc, edgecolor=ec, lw=1.5, zorder=4))
                ax.text(xc, yc, s, ha="center", va="center", fontsize=8.5, zorder=5)
        # 电机
        ax.add_patch(Circle((3.0, 2.2), 0.4, facecolor="white", edgecolor="#333333", lw=1.4, zorder=4))
        ax.text(3.0, 2.2, "M", ha="center", va="center", fontsize=10, zorder=5)
        ax.plot([1.65, 2.6], [2.2, 2.2], color="#333333", lw=1.3)
        ax.plot([3.4, 4.35], [2.2, 2.2], color="#333333", lw=1.3)

        def arr(p0, p1):
            ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12,
                                         color=SECONDARY, lw=1.8, zorder=6))

        if path == "lr":
            arr((0.9, 3.85), (1.55, 3.85))
            arr((1.65, 2.75), (1.65, 2.42))
            arr((2.0, 2.2), (2.55, 2.2))
            arr((4.35, 1.9), (4.35, 1.62))
            arr((4.0, 0.55), (1.0, 0.55))
        elif path == "rl":
            arr((0.9, 3.85), (4.25, 3.85))
            arr((4.35, 2.75), (4.35, 2.42))
            arr((4.0, 2.2), (3.45, 2.2))
            arr((1.65, 1.9), (1.65, 1.62))
            arr((1.0, 0.55), (4.0, 0.55))
        elif path == "loop":
            arr((2.55, 2.2), (1.9, 2.2))
            arr((1.65, 1.9), (1.65, 1.62))
            arr((1.0, 0.55), (4.0, 0.55))
            arr((4.35, 1.62), (4.35, 1.9))
        else:
            ax.text(3.0, 1.45, "无电流", ha="center", fontsize=8.5, color=GREY)
        ax.set_title(title, fontsize=8.8)
    axes[3].text(3.0, -0.42, "橙框：PWM 斩波   绿框：常通   灰框：关断",
                 ha="center", fontsize=8, color="#555555")
    fig.suptitle("H 桥四种模式：改对角管导通方向就改转向，下管全通即制动", fontsize=10.5)
    return save(fig, "2.24", "h-bridge-modes", output_dir)


def _stepper_section(output_dir: Path | None) -> Path:
    """步进电机剖面与齿距放大：N_r=50、4 拍，步距角 1.8°（正文 3.1）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.2, width_ratios=[1.0, 1.35])

    def tooth_poly(cx, cy, r0, r1, ang_deg, half_deg):
        a = np.deg2rad(ang_deg - half_deg)
        b = np.deg2rad(ang_deg + half_deg)
        return Polygon([(cx + r0 * np.cos(a), cy + r0 * np.sin(a)),
                        (cx + r1 * np.cos(a), cy + r1 * np.sin(a)),
                        (cx + r1 * np.cos(b), cy + r1 * np.sin(b)),
                        (cx + r0 * np.cos(b), cy + r0 * np.sin(b))], closed=True)

    # 左图：50 齿转子 + 4 个定子磁极
    ax1.set_xlim(-2.6, 2.6)
    ax1.set_ylim(-3.1, 2.7)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.add_patch(Circle((0, 0), 2.35, facecolor="#EDEDED", edgecolor="#666666", lw=1.2))
    ax1.add_patch(Circle((0, 0), 1.95, facecolor="white", edgecolor="#666666", lw=1.0))
    pole_angles = {"A": 90, "B": 0, "A'": 270, "B'": 180}
    pole_colors = {"A": PRIMARY, "A'": PRIMARY, "B": ORANGE, "B'": ORANGE}
    for name, ang in pole_angles.items():
        a = np.deg2rad(ang)
        c, s = np.cos(a), np.sin(a)
        w = 0.34
        quad = [(1.55 * c - w * s, 1.55 * s + w * c), (2.2 * c - w * s, 2.2 * s + w * c),
                (2.2 * c + w * s, 2.2 * s - w * c), (1.55 * c + w * s, 1.55 * s - w * c)]
        ax1.add_patch(Polygon(quad, closed=True, facecolor=pole_colors[name], alpha=0.45,
                              edgecolor=pole_colors[name], lw=1.2))
        ax1.text(2.42 * c, 2.42 * s, name, ha="center", va="center", fontsize=9,
                 color=pole_colors[name])
        for off in (-7.2, 0, 7.2):
            ax1.add_patch(tooth_poly(0, 0, 1.38, 1.62, ang + off, 1.7))
            ax1.patches[-1].set_facecolor(pole_colors[name])
            ax1.patches[-1].set_edgecolor("#333333")
            ax1.patches[-1].set_lw(0.8)
    for k in range(50):
        ax1.add_patch(tooth_poly(0, 0, 0.78, 1.22, k * 7.2, 1.7))
        ax1.patches[-1].set_facecolor("#9DC9E8")
        ax1.patches[-1].set_edgecolor("#333333")
        ax1.patches[-1].set_lw(0.6)
    ax1.add_patch(Circle((0, 0), 0.78, facecolor="#F4F4F4", edgecolor="#333333", lw=1.0))
    ax1.add_patch(Circle((0, 0), 0.16, facecolor="white", edgecolor="#333333", lw=1.0))
    ax1.text(0, -2.9, "转子 50 齿（$N_r$=50）+ 定子两相磁极", ha="center", fontsize=8.5)
    ax1.set_title("剖面：转子 50 齿", fontsize=10)

    # 右图：把齿距展开，标 1/4 齿距 = 1.8°
    ax2.set_xlim(-1.2, 11.6)
    ax2.set_ylim(-0.75, 4.6)
    ax2.axis("off")
    pitch = 7.2
    for k in range(2):
        c = k * pitch
        ax2.add_patch(Polygon([(c - 1.8, 0.0), (c - 1.2, 0.55), (c + 1.2, 0.55), (c + 1.8, 0.0)],
                              closed=True, facecolor="#9DC9E8", edgecolor="#333333", lw=0.9))
    phases = [("A 相（第 1 拍对齐）", 0.0, PRIMARY),
              ("B 相（错 1/4 齿距）", 1.8, ORANGE),
              ("A' 相（错 1/2 齿距）", 3.6, PRIMARY),
              ("B' 相（错 3/4 齿距）", 5.4, ORANGE)]
    for i, (lab, x0, c) in enumerate(phases):
        y = 1.1 + i * 0.78
        ax2.add_patch(Polygon([(x0 - 1.8, y + 0.55), (x0 - 1.2, y), (x0 + 1.2, y), (x0 + 1.8, y + 0.55)],
                              closed=True, facecolor=c, alpha=0.45, edgecolor=c, lw=1.0))
        ax2.plot([x0, x0], [y - 0.05, y + 0.6], color=c, lw=0.8, ls=":")
        ax2.text(7.6, y + 0.28, lab, ha="left", va="center", fontsize=8, color=c)
        ax2.annotate("", xy=(x0, y - 0.08), xytext=(x0, 0.62),
                     arrowprops=dict(arrowstyle="->", color=c, lw=0.9, ls="--"))
    for k, lab in ((0, "第 1 拍"), (1.8, "第 2 拍"), (3.6, "第 3 拍"), (5.4, "第 4 拍"), (7.2, "下一齿")):
        ax2.plot([k, k], [0.55, 0.80], color="#333333", lw=0.8)
        ax2.text(k, 0.82, lab, ha="center", va="bottom", fontsize=7.5, color="#333333")
    ax2.annotate("", xy=(1.8, -0.14), xytext=(0, -0.14),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax2.text(0.9, -0.42, "每拍 1/4 齿距 = 1.8°", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(5.5, -0.42, "一个齿距 = 360°/50 = 7.2°", ha="center", fontsize=8.5, color="#555555")
    ax2.text(-1.1, 4.32, "$\\theta_s=360°/(N_r N_p)=360°/(50×4)=1.8°$", fontsize=9.5, color="#333333")
    ax2.set_title("齿距展开：4 拍走完一个齿距", fontsize=10)
    return save(fig, "2.24", "stepper-section", output_dir)


def _stepper_drive_waveforms(output_dir: Path | None) -> Path:
    """步进驱动方式：单相/双相全步、半步、微步的 A/B 相电流（正文 3.2）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.0)
    ang = np.linspace(0, 360, 721)

    def step_cur(seq, n):
        idx = np.minimum((ang / (360.0 / n)).astype(int), n - 1)
        ia = np.array([seq[i][0] for i in idx], dtype=float)
        ib = np.array([seq[i][1] for i in idx], dtype=float)
        return ia, ib

    single = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    dual = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    half = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    panels = [
        ("全步·单相励磁：每拍只一相通电（力矩小、振动大）", single, 4, "step"),
        ("全步·双相励磁：每拍两相通电（力矩大、振动小）", dual, 4, "step"),
        ("半步：单相/双相交替，8 拍，步距角减半", half, 8, "step"),
        ("微步：A/B 相电流按正弦/余弦细分", None, None, "micro"),
    ]
    for ax, (title, seq, n, kind) in zip(axes, panels):
        if kind == "step":
            ia, ib = step_cur(seq, n)
            ax.step(ang, ia, where="post", color=PRIMARY, lw=1.8, label="$i_A$")
            ax.step(ang, ib, where="post", color=SECONDARY, lw=1.8, label="$i_B$")
        else:
            nsub = 64
            idx = np.minimum((ang / (360.0 / nsub)).astype(int), nsub - 1)
            th = np.deg2rad((idx + 0.5) * 360.0 / nsub)
            ax.step(ang, np.round(np.cos(th), 2), where="post", color=PRIMARY, lw=1.6, label="$i_A$")
            ax.step(ang, np.round(np.sin(th), 2), where="post", color=SECONDARY, lw=1.6, label="$i_B$")
            ax.plot(ang, np.cos(np.deg2rad(ang)), ls="--", color=PRIMARY, lw=0.9, alpha=0.6)
            ax.plot(ang, np.sin(np.deg2rad(ang)), ls="--", color=SECONDARY, lw=0.9, alpha=0.6)
        ax.axhline(0, color=GREY, lw=0.8)
        for x in range(90, 360, 90):
            ax.axvline(x, color=GREY, ls=":", lw=0.8)
        ax.set_xlim(0, 360)
        ax.set_ylim(-1.45, 1.55)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.set_xlabel("电角度 (°)")
        ax.set_ylabel("相电流（标幺）")
        ax.grid(True, ls="--")
        ax.legend(loc="upper right", ncol=2, frameon=False, fontsize=8,
                  handlelength=1.2, columnspacing=0.8)
        ax.set_title(title, fontsize=8.5)
    fig.suptitle("步进电机四种驱动方式：电流越接近正弦，步距越细、运行越平滑", fontsize=10.5)
    return save(fig, "2.24", "stepper-drive-waveforms", output_dir)


def _bldc_emf_torque(output_dir: Path | None) -> Path:
    """BLDC 三相反电动势与合成转矩：正弦电流恒定，六步方波脉动（正文 4.1）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.7, sharex=True)
    th = np.linspace(0, 360, 1441)
    r = np.deg2rad(th)
    eA = np.sin(r)
    eB = np.sin(r - 2 * np.pi / 3)
    eC = np.sin(r + 2 * np.pi / 3)
    ax1.plot(th, eA, color=PRIMARY, lw=1.8, label="$e_A$")
    ax1.plot(th, eB, color=SECONDARY, lw=1.8, label="$e_B$")
    ax1.plot(th, eC, color=ACCENT, lw=1.8, label="$e_C$")
    ax1.axhline(0, color="black", lw=0.6)
    for x in range(60, 360, 60):
        ax1.axvline(x, color=GREY, ls=":", lw=0.7)
    ax1.annotate("", xy=(210, 1.12), xytext=(90, 1.12),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(150, 1.2, "相邻相错开 120°", ha="center", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 360)
    ax1.set_ylim(-1.35, 1.5)
    ax1.set_ylabel("反电动势（标幺）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", ncol=3, frameon=False, fontsize=8.5)
    ax1.set_title("三相反电动势：相位互差 120° 的正弦", fontsize=10)

    p_sin = (eA * eA + eB * eB + eC * eC) / 1.5
    deg = th % 360

    def sq(start):
        return np.where(((deg - start) % 360) < 120, 1.0,
                        np.where(((deg - start - 180) % 360) < 120, -1.0, 0.0))

    ia6 = sq(30)
    ib6 = sq(150)
    ic6 = sq(270)
    p_6 = (eA * ia6 + eB * ib6 + eC * ic6) / 1.5
    ax2.plot(th, p_sin, color=PRIMARY, lw=2.0, label="正弦电流同相：合成转矩恒定")
    ax2.plot(th, p_6, color=SECONDARY, lw=1.8, ls="--",
             label="六步 120° 方波电流：转矩在 1.0-1.155 间脉动")
    ax2.axhline(1.0, color=GREY, ls=":", lw=0.8)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(0.88, 1.3)
    ax2.set_xticks([0, 60, 120, 180, 240, 300, 360])
    ax2.set_xlabel("电角度 (°)")
    ax2.set_ylabel("合成转矩（标幺）")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax2.set_title("转矩 $T_e=(e_Ai_A+e_Bi_B+e_Ci_C)/\\omega$：正弦电流平滑，六步有脉动", fontsize=9.5)
    return save(fig, "2.24", "bldc-emf-torque", output_dir)


def _bldc_hall_commutation(output_dir: Path | None) -> Path:
    """三相霍尔信号与反电动势过零延迟 30° 换相（正文 4.3）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.4, height=4.9, sharex=True,
                                 gridspec_kw={"height_ratios": [1.15, 1.0]})
    comm = [60, 120, 180, 240, 300, 360]
    zeros = [30, 90, 150, 210, 270, 330]
    hall = [
        ("HA", [(0, 60, 0), (60, 240, 1), (240, 360, 0)], PRIMARY),
        ("HB", [(0, 180, 0), (180, 360, 1)], SECONDARY),
        ("HC", [(0, 120, 1), (120, 300, 0), (300, 360, 1)], ACCENT),
    ]
    codes = ["001", "101", "100", "110", "010", "011"]
    for i, (name, levels, c) in enumerate(hall):
        base = 3 - i
        xs, ys = [], []
        for t0, t1, lv in levels:
            xs += [t0, t1]
            ys += [base + (0.28 if lv else -0.28)] * 2
        ax1.plot(xs, ys, color=c, lw=1.7)
        ax1.text(-6, base, name, ha="right", va="center", fontsize=9, color=c)
        for t0, t1, lv in levels:
            ax1.plot([t0, t0], [base - 0.28, base + (0.28 if lv else -0.28)], color=c, lw=1.7)
    for k in range(6):
        t0 = k * 60
        ax1.axvspan(t0, t0 + 60, color="#F7F7F7" if k % 2 == 0 else "white", zorder=0)
        ax1.text(t0 + 30, 3.62, codes[k], ha="center", fontsize=8.5, color="#555555")
    for t in comm[:-1]:
        ax1.axvline(t, color=ORANGE, ls="--", lw=0.9)
    ax1.set_xlim(0, 360)
    ax1.set_ylim(0.35, 3.8)
    ax1.set_yticks([])
    ax1.set_ylabel("霍尔信号")
    ax1.set_title("三相霍尔信号：互差 120°，每 60° 给出一个 3 位位置码（虚线 = 换相时刻）", fontsize=9.5)

    th = np.linspace(0, 360, 1441)
    for c, lab, shift in ((PRIMARY, "$e_A$", -30), (SECONDARY, "$e_B$", -150), (ACCENT, "$e_C$", -270)):
        ax2.plot(th, np.sin(np.deg2rad(th + shift)), color=c, lw=1.4, alpha=0.9, label=lab)
    for t in zeros:
        ax2.axvline(t, color=GREY, ls=":", lw=0.7)
    for t in comm[:-1]:
        ax2.axvline(t, color=ORANGE, ls="--", lw=0.9)
    ax2.plot(zeros, [0] * 6, "o", color="#333333", ms=5, zorder=5)
    ax2.annotate("", xy=(60, 0.95), xytext=(30, 0.95),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax2.text(45, 1.05, "延迟 30°", ha="center", fontsize=8, color=ORANGE)
    ax2.text(31, -0.28, "过零", fontsize=8, color="#555555")
    ax2.text(61, 1.15, "换相", fontsize=8, color=ORANGE)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(-1.35, 1.45)
    ax2.set_xticks([0, 60, 120, 180, 240, 300, 360])
    ax2.set_xlabel("电角度 (°)")
    ax2.set_ylabel("反电动势（标幺）")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower left", ncol=3, frameon=False, fontsize=8)
    ax2.set_title("反电动势过零 $\\to$ 延迟 30° $\\to$ 换相", fontsize=10)
    return save(fig, "2.24", "bldc-hall-commutation", output_dir)


def _bldc_speed_duty(output_dir: Path | None) -> Path:
    """BLDC 调速：占空比 D 线性调压，示例 24 V、ke=0.05、Ra=0.5、Ia=20 A（正文 4.4）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    d = np.linspace(0, 1, 400)
    w_nl = 24 / 0.05 * d
    w_load = (24 * d - 20 * 0.5) / 0.05
    m = w_load >= 0
    ax.plot(d, w_nl, color=GREY, ls="--", lw=1.6, label="空载 $I_a$=0：$\\omega=480D$")
    ax.plot(d[m], w_load[m], color=PRIMARY, lw=2.2, label="带载 $I_a$=20 A：$\\omega=480D-200$")
    ax.axhline(0, color="#333333", lw=0.8)
    d0 = 200 / 480
    ax.plot([d0], [0], "o", color=SECONDARY, ms=6)
    ax.annotate("$D\\approx$0.42 刚好转不动", xy=(d0, 0), xytext=(0.42, -46), ha="center",
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([1.0], [280], "o", color=ACCENT, ms=7)
    ax.annotate("$D$=1：280 rad/s（与算一遍一致）", xy=(1.0, 280), xytext=(0.08, 450), fontsize=8.5,
                color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-72, 520)
    ax.set_xlabel("PWM 占空比 $D$")
    ax.set_ylabel("转速 $\\omega$ (rad/s)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("占空比调速：转速随 D 线性上升，带载线整体下移 200 rad/s", fontsize=10)
    return save(fig, "2.24", "bldc-speed-duty", output_dir)


def _servo_three_loop(output_dir: Path | None) -> Path:
    """伺服三环级联：位置环 P -> 速度环 PI -> 电流环 PI -> 逆变器 -> 电机（正文 5.2）。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=5.2)
    ax.set_xlim(-0.1, 14.4)
    ax.set_ylim(1.1, 7.2)
    ax.axis("off")

    for x0, y0, x1, y1, c, lab, lx, ly in (
        (0.35, 1.35, 14.15, 6.85, PRIMARY, "位置环（最外环，带宽数十 Hz）", 0.55, 6.62),
        (3.45, 1.75, 13.8, 6.42, ORANGE, "速度环（中间环，带宽百 Hz 级）", 3.65, 6.18),
        (6.15, 2.15, 13.45, 6.0, GREEN, "电流环（最内环，带宽 kHz 级）", 6.35, 5.76),
    ):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=c, lw=1.4, ls="--"))
        ax.text(lx, ly, lab, fontsize=8.5, color=c, va="center")

    def block(x, y, w, h, text, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#F8FBFD", edgecolor=color, lw=1.6))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.8)

    def arr(p0, p1, color="#333333"):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11,
                                     color=color, lw=1.3))

    yc = 4.6
    for x in (0.9, 3.3, 5.9):
        ax.add_patch(Circle((x, yc), 0.17, facecolor="white", edgecolor="#333333", lw=1.1, zorder=5))
        ax.text(x - 0.28, yc + 0.12, "+", ha="right", va="center", fontsize=9)
        ax.text(x + 0.25, yc - 0.25, "-", ha="left", va="center", fontsize=10)
    ax.text(0.05, yc + 0.38, "位置指令 $\\theta^*$", fontsize=8.5)
    arr((0.1, yc), (0.73, yc))
    block(1.25, yc - 0.6, 1.7, 1.2, "位置环 P\n数十 Hz", PRIMARY)
    block(3.75, yc - 0.6, 1.75, 1.2, "速度环 PI\n百 Hz 级", ORANGE)
    block(6.35, yc - 0.6, 1.75, 1.2, "电流环 PI\nkHz 级", GREEN)
    block(8.55, yc - 0.6, 1.65, 1.2, "逆变器\nPWM", "#333333")
    block(10.65, yc - 0.6, 1.45, 1.2, "电机", "#333333")
    for x0, x1 in ((1.07, 1.25), (2.95, 3.13), (3.47, 3.75), (5.5, 5.73), (6.07, 6.35),
                   (8.1, 8.55), (10.2, 10.65), (12.1, 13.05)):
        arr((x0, yc), (x1, yc))
    ax.text(13.15, yc + 0.35, "位置 $\\theta$", fontsize=8.5)

    block(10.65, 2.75, 1.45, 0.75, "编码器\n测位置/速度", GREY)
    block(8.55, 2.75, 1.65, 0.75, "电流采样", GREY)
    ax.plot([12.55, 12.55], [yc, 3.12], color="#333333", lw=1.2)
    arr((12.55, 3.12), (12.12, 3.12))
    ax.plot([10.42, 10.42], [yc, 3.12], color="#333333", lw=1.2)
    arr((10.42, 3.12), (10.22, 3.12))
    ax.text(10.52, 3.85, "相电流", fontsize=7.8, color="#555555")
    ax.plot([8.55, 5.9], [3.12, 3.12], color="#333333", lw=1.2)
    arr((5.9, 3.12), (5.9, 4.41))
    ax.text(6.55, 3.24, "电流反馈", fontsize=7.8, color="#555555")
    ax.plot([11.375, 11.375], [2.75, 1.98], color="#333333", lw=1.2)
    ax.plot([11.375, 0.9], [1.98, 1.98], color="#333333", lw=1.2)
    ax.plot([0.9, 0.9], [1.98, 4.41], color="#333333", lw=1.2)
    ax.plot([3.3, 3.3], [1.98, 4.41], color="#333333", lw=1.2)
    arr((0.9, 4.2), (0.9, 4.42))
    arr((3.3, 4.2), (3.3, 4.42))
    ax.text(6.6, 1.86, "位置 / 速度反馈", fontsize=7.8, color="#555555")
    ax.set_title("伺服三环级联：内环最快、外环最慢，指令由外向内传、反馈由内向外回", fontsize=10.5)
    return save(fig, "2.24", "servo-three-loop", output_dir)


def _foc_vector(output_dir: Path | None) -> Path:
    """FOC 矢量图：电流矢量在 αβ 与 dq 坐标中的投影（正文 5.3）。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=4.9)
    ax.set_xlim(-1.35, 1.55)
    ax.set_ylim(-1.05, 1.5)
    ax.set_aspect("equal")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for ang, lab in ((120, "B 相轴"), (240, "C 相轴")):
        a = np.deg2rad(ang)
        ax.plot([0, 1.0 * np.cos(a)], [0, 1.0 * np.sin(a)], color="#BBBBBB", lw=1.0, ls=":")
        ax.text(1.12 * np.cos(a), 1.12 * np.sin(a), lab, fontsize=8, color="#777777",
                ha="center", va="center")
    ax.text(0.72, -0.15, "A 相轴", fontsize=7.5, color="#888888", ha="center")
    ax.annotate("", xy=(1.45, 0), xytext=(-1.2, 0),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1))
    ax.annotate("", xy=(0, 1.4), xytext=(0, -0.8),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1))
    ax.text(1.38, -0.14, "$\\alpha$", fontsize=11)
    ax.text(0.08, 1.32, "$\\beta$", fontsize=11)
    th = np.deg2rad(25)
    for ang, lab, c in ((th, "$d$", ACCENT), (th + np.pi / 2, "$q$", ACCENT)):
        ax.annotate("", xy=(1.25 * np.cos(ang), 1.25 * np.sin(ang)), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.5))
        ax.text(1.32 * np.cos(ang), 1.32 * np.sin(ang), lab, fontsize=11, color=c)
    phi = np.deg2rad(65)
    tip = np.array([np.cos(phi), np.sin(phi)])
    ax.annotate("", xy=tip, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.4))
    ax.text(0.50, 0.98, "$i_s$", fontsize=11, color=PRIMARY)
    ax.plot([tip[0], tip[0]], [0, tip[1]], ls="--", color=PRIMARY, lw=0.9)
    ax.plot([0, tip[0]], [tip[1], tip[1]], ls="--", color=PRIMARY, lw=0.9)
    ax.text(tip[0] + 0.04, -0.18, "$i_\\alpha$", fontsize=9.5, color=PRIMARY)
    ax.text(-0.06, tip[1] - 0.03, "$i_\\beta$", fontsize=9.5, color=PRIMARY, ha="right")
    d_hat = np.array([np.cos(th), np.sin(th)])
    q_hat = np.array([-np.sin(th), np.cos(th)])
    pd = float(tip @ d_hat) * d_hat
    pq = float(tip @ q_hat) * q_hat
    ax.plot([tip[0], pd[0]], [tip[1], pd[1]], ls="--", color=ACCENT, lw=0.9)
    ax.plot([tip[0], pq[0]], [tip[1], pq[1]], ls="--", color=ACCENT, lw=0.9)
    ax.plot([pd[0]], [pd[1]], "o", color=ACCENT, ms=4)
    ax.plot([pq[0]], [pq[1]], "o", color=ACCENT, ms=4)
    ax.text(pd[0] * 0.72 + 0.06, pd[1] * 0.72 + 0.1, "$i_d$", fontsize=9.5, color=ACCENT)
    ax.text(pq[0] * 1.12 - 0.14, pq[1] * 1.12 + 0.02, "$i_q$", fontsize=9.5, color=ACCENT)
    ax.add_patch(Arc((0, 0), 0.62, 0.62, theta1=0, theta2=25, color=ACCENT, lw=1.0))
    ax.text(0.38, 0.11, "$\\theta$", fontsize=10, color=ACCENT)
    ax.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=65, color=PRIMARY, lw=1.0))
    ax.text(0.52, 0.32, "$\\varphi$", fontsize=10, color=PRIMARY)
    ax.text(0.12, -0.98, "$i_\\alpha,i_\\beta$：静止两轴（Clarke）\n$i_d$：励磁分量，管磁场\n$i_q$：转矩分量，管出力",
            fontsize=8.2, color="#333333", va="bottom")
    ax.set_title("FOC 矢量：同一电流矢量在静止 αβ 与旋转 dq 坐标中的投影", fontsize=10)
    return save(fig, "2.24", "foc-vector", output_dir)


def _foc_chain(output_dir: Path | None) -> Path:
    """FOC 全链路：采样 -> Clarke -> Park -> PI -> 反 Park -> SVPWM -> 逆变器 -> 电机。"""
    nodes = [
        ("ref", "d/q 电流给定", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("sample", "三相电流采样\niA、iB、iC", None),
        ("clarke", "Clarke 变换\n三相 -> 两相静止", None),
        ("park", "Park 变换\n两相静止 -> dq 旋转", None),
        ("pi", "PI 电流环\n分别调 id、iq", None),
        ("ipark", "反 Park 变换\ndq 旋转 -> 两相静止", None),
        ("svpwm", "SVPWM\n空间矢量调制", None),
        ("inv", "三相逆变器\n功率开关", None),
        ("motor", "电机\nBLDC / PMSM", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("enc", "编码器\n测转子角", {"fillcolor": "#F4F4F4", "color": GREY}),
    ]
    edges = [
        ("sample", "clarke"),
        ("clarke", "park"),
        ("park", "pi"),
        ("pi", "ipark"),
        ("ipark", "svpwm"),
        ("svpwm", "inv"),
        ("inv", "motor"),
        ("ref", "pi"),
        ("enc", "park", "转子角"),
        ("enc", "ipark", "转子角"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"label": "FOC 全链路：把三相电流解耦成励磁 id 与转矩 iq 分别控制",
                     "labelloc": "t", "fontsize": "12"},
    )
    return save_dot(dot, "2.24", "foc-chain", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _h_bridge(output_dir),
        _six_step(output_dir),
        _dc_motor_section(output_dir),
        _motor_mech_curve(output_dir),
        _motor_example_24v(output_dir),
        _h_bridge_modes(output_dir),
        _stepper_section(output_dir),
        _stepper_drive_waveforms(output_dir),
        _bldc_emf_torque(output_dir),
        _bldc_hall_commutation(output_dir),
        _bldc_speed_duty(output_dir),
        _servo_three_loop(output_dir),
        _foc_vector(output_dir),
        _foc_chain(output_dir),
    ]
