"""1.1 数学基础：相量旋转与 sin 的泰勒近似。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.1"]


def _phasor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Arc

    fig, (ax_c, ax_t) = plt.subplots(1, 2, figsize=(8.6, 3.8))

    theta = np.deg2rad(55.0)
    circle_t = np.linspace(0, 2 * np.pi, 400)
    ax_c.plot(np.cos(circle_t), np.sin(circle_t), color=OKABE_ITO["grey"], lw=1.0)
    ax_c.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_c.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_c.annotate(
        "",
        xy=(np.cos(theta), np.sin(theta)),
        xytext=(0, 0),
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0),
    )
    ax_c.plot([np.cos(theta), np.cos(theta)], [0, np.sin(theta)], ls="--", color=SECONDARY, lw=1.0)
    ax_c.plot([0, np.cos(theta)], [np.sin(theta), np.sin(theta)], ls="--", color=ACCENT, lw=1.0)
    ax_c.add_patch(
        Arc((0, 0), 0.55, 0.55, theta1=0, theta2=55, color=OKABE_ITO["black"], lw=1.0)
    )
    ax_c.text(0.36, 0.11, r"$\theta$", fontsize=12)
    ax_c.text(np.cos(theta) + 0.05, -0.18, r"实部 $\cos\theta$", color=SECONDARY, fontsize=10)
    ax_c.text(-0.05, np.sin(theta) + 0.05, r"虚部 $\sin\theta$", color=ACCENT, fontsize=10)
    ax_c.text(
        np.cos(theta) * 0.5 - 0.03,
        np.sin(theta) * 0.5 + 0.09,
        r"$e^{j\theta}$",
        fontsize=12,
        color=PRIMARY,
    )
    ax_c.set_xlim(-0.25, 1.25)
    ax_c.set_ylim(-0.32, 1.2)
    ax_c.set_aspect("equal")
    ax_c.set_xlabel("实部")
    ax_c.set_ylabel("虚部")
    ax_c.set_title("复平面上的单位相量")

    th = np.linspace(0, 2 * np.pi, 500)
    ax_t.plot(th, np.cos(th), color=PRIMARY, label=r"$\cos\theta$（实部）")
    ax_t.plot(th, np.sin(th), color=SECONDARY, label=r"$\sin\theta$（虚部）")
    ax_t.axvline(theta, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_t.plot([theta], [np.cos(theta)], "o", color=PRIMARY)
    ax_t.plot([theta], [np.sin(theta)], "o", color=SECONDARY)
    ax_t.set_xlim(0, 2 * np.pi)
    ax_t.set_ylim(-1.2, 1.2)
    ax_t.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    ax_t.set_xticklabels(["0", "π/2", "π", "3π/2", "2π"])
    ax_t.set_xlabel("角度 θ (rad)")
    ax_t.set_ylabel("投影值")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper right")
    ax_t.set_title("两个投影随角度变化")

    fig.suptitle("相量与欧拉公式：旋转相量的实部、虚部就是 cos、sin")
    fig.tight_layout()
    return save_svg(fig, "1.1", "complex-phasor", output_dir)


def _taylor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    x = np.linspace(-np.pi, np.pi, 600)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(x, np.sin(x), color=PRIMARY, label=r"$\sin x$")
    ax.plot(x, x, "--", color=SECONDARY, label=r"一阶：$x$")
    ax.plot(x, x - x**3 / 6, "-.", color=ACCENT, label=r"三阶：$x-x^3/6$")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.plot([np.pi / 2], [1.0], "o", color=PRIMARY)
    ax.annotate(
        "x = π/2 处\n一阶近似误差约 57%",
        xy=(np.pi / 2, 1.0),
        xytext=(1.75, 1.55),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax.set_xlim(-np.pi, np.pi)
    ax.set_ylim(-2.0, 2.0)
    ax.set_xticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    ax.set_xticklabels(["-π", "-π/2", "0", "π/2", "π"])
    ax.set_xlabel("x (rad)")
    ax.set_ylabel("函数值")
    ax.set_title("在 x=0 附近用多项式代替 sin x")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right")

    fig.tight_layout()
    return save_svg(fig, "1.1", "taylor-sin", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.1）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, matrix, panel_grid, point, save


def _exp_tau(output_dir: Path | None) -> Path:
    """指数衰减与增长：63% / 95% / 99% 与切线读 tau。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    t = np.linspace(0, 6, 500)
    ax.plot(t, np.exp(-t), color=PRIMARY, lw=2.0, label=r"衰减 $e^{-t/\tau}$")
    ax.plot(t, 1 - np.exp(-t), color=SECONDARY, lw=2.0, label=r"增长 $1-e^{-t/\tau}$")
    for k, txt in ((1, "63%"), (3, "95%"), (5, "99%")):
        ax.axvline(k, color=GREY, ls=":", lw=1.0)
        ax.plot([k], [1 - np.exp(-k)], "o", color=SECONDARY, ms=5)
        ax.plot([k], [np.exp(-k)], "o", color=PRIMARY, ms=5)
        ax.text(k, 1.1, "t=%dτ" % k, ha="center", fontsize=9, color="#333333")
        ax.text(k, 1.03, txt, ha="center", fontsize=9, color=SECONDARY)
    ax.plot([0, 1], [1, 0], "--", color=ORANGE, lw=1.2)
    ax.text(0.5, 0.52, "切线", color=ORANGE, fontsize=9, rotation=-45)
    ax.annotate("切线与渐近线交于 t=τ", xy=(1, 0), xytext=(1.6, 0.22), fontsize=9, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(0, 6)
    ax.set_ylim(-0.05, 1.2)
    ax.set_xlabel("时间（以 τ 为单位）")
    ax.set_ylabel("相对终值的比例")
    ax.grid(True, ls="--")
    ax.legend(loc="center right", frameon=False)
    ax.set_title("指数曲线：离终点越近，变化越慢", fontsize=10)
    return save(fig, "1.1", "exp-tau", output_dir)


def _db_scale(output_dir: Path | None) -> Path:
    """倍数与 dB 的对照刻度。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    ratio = np.logspace(-1, 2, 400)
    ax.semilogx(ratio, 20 * np.log10(ratio), color=PRIMARY, lw=1.8, label="电压 / 电流倍数：20 lg")
    ax.semilogx(ratio, 10 * np.log10(ratio), color=SECONDARY, lw=1.8, label="功率倍数：10 lg")
    ax.axhline(0, color=GREY, lw=0.8)
    for r, txt in ((0.707, "×0.707 → $-$3 dB"), (2, "×2 → 6 dB / 3 dB"), (10, "×10 → 20 dB / 10 dB"), (100, "×100 → 40 dB")):
        ax.axvline(r, color=GREY, ls=":", lw=1.0)
        ax.text(r, 44, txt, ha="center", fontsize=9, color="#333333")
    ax.set_xlim(0.1, 100)
    ax.set_ylim(-25, 50)
    ax.set_xlabel("倍数（对数刻度）")
    ax.set_ylabel("dB")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False)
    ax.set_title("每放大 10 倍，电压加 20 dB、功率加 10 dB", fontsize=10)
    return save(fig, "1.1", "db-scale", output_dir)


def _deriv_c_l(output_dir: Path | None) -> Path:
    """三角波电压对应方波电流；梯形电流对应脉冲电压。"""
    fig, axes = panel_grid(2, ncols=1, width=7.6, height=2.8)
    t = np.linspace(0, 4, 801)
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * t / 2))  # 三角波 -1..1
    tri_d = np.gradient(tri, t)
    trap = np.clip(2 * tri, -1, 1)  # 梯形
    trap_d = np.gradient(trap, t)
    for ax, y, dy, ylab, dylab, c in (
        (axes[0], tri, tri_d, "$u_C$：三角波", "$i=C\\,du/dt$：方波", PRIMARY),
        (axes[1], trap, trap_d, "$i_L$：梯形", "$u=L\\,di/dt$：正负脉冲", SECONDARY),
    ):
        ax.plot(t, y, color=c, lw=1.8, label=ylab)
        ax.plot(t, 3.2 * dy / (np.max(np.abs(dy)) or 1), color=ORANGE, lw=1.4, ls="--", label=dylab)
        ax.set_xlim(0, 4)
        ax.set_ylim(-1.6, 4)
        ax.set_yticks([-1, 0, 1], ["低", "0", "高"])
        ax.set_xlabel("时间")
        ax.grid(True, ls="--")
        ax.legend(loc="upper right", frameon=False, ncol=2, fontsize=9)
    axes[0].set_title("电容：电压斜率越大电流越大，电压不变时电流为零", fontsize=10)
    axes[1].set_title("电感：电流变化时才有电压，电流恒定时电压为零", fontsize=10)
    return save(fig, "1.1", "deriv-c-l", output_dir)


def _grad_div_curl(output_dir: Path | None) -> Path:
    """梯度、散度、旋度的几何图景。"""
    fig, axes = panel_grid(3, width=3.4, height=3.2)
    # 梯度：同心等势线与垂直指向外的箭头。
    ax = axes[0]
    for r in (0.4, 0.8, 1.2):
        ax.add_patch(plt_circle((0, 0), r, fill=False, color=SKY, lw=1.2))
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        ax.annotate("", xy=(1.45 * np.cos(ang), 1.45 * np.sin(ang)), xytext=(0.9 * np.cos(ang), 0.9 * np.sin(ang)),
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(0, -1.85, "等势线（蓝）与梯度（箭头）\n梯度 $\\perp$ 等势线，指向增长最快方向", ha="center", fontsize=8.5)
    # 散度：点电荷向外发散的场。
    ax = axes[1]
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        ax.annotate("", xy=(1.4 * np.cos(ang), 1.4 * np.sin(ang)), xytext=(0.2 * np.cos(ang), 0.2 * np.sin(ang)),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax.plot([0], [0], "o", color=SECONDARY, ms=8)
    ax.text(0, -1.85, "散度 > 0：源（净流出）\n散度 < 0：汇（净流入）", ha="center", fontsize=8.5)
    # 旋度：环形涡旋场。
    ax = axes[2]
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(0.9 * np.cos(th), 0.9 * np.sin(th), color=GREEN, lw=1.2)
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        d = np.deg2rad(20)
        ax.annotate("", xy=(0.9 * np.cos(ang + d), 0.9 * np.sin(ang + d)), xytext=(0.9 * np.cos(ang), 0.9 * np.sin(ang)),
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(0, -1.85, "旋度：绕一点的环流密度\n局部“打转”的程度", ha="center", fontsize=8.5)
    for ax in axes:
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-2.0, 1.6)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.1", "grad-div-curl", output_dir)


def plt_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _first_order_three(output_dir: Path | None) -> Path:
    """一阶三要素曲线与不同 tau 的对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    t = np.linspace(0, 6, 500)
    y0, yinf = 1.0, 4.0
    y = yinf + (y0 - yinf) * np.exp(-t)
    ax1.plot(t, y, color=PRIMARY, lw=2.0, label="$y(t)$")
    ax1.axhline(yinf, color=GREY, ls="--", lw=1.0)
    ax1.axhline(y0, color=GREY, ls="--", lw=1.0)
    ax1.text(5.9, yinf + 0.1, "$y(\\infty)$ 终点", ha="right", fontsize=9, color="#555555")
    ax1.text(5.9, y0 - 0.35, "$y(0^+)$ 起点", ha="right", fontsize=9, color="#555555")
    ax1.plot([0, 1], [y0, yinf], ls="--", color=ORANGE, lw=1.2)
    point(ax1, 1, yinf, "切线交终点线于 t=τ", dx=8, dy=-22, color=ORANGE)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0.5, 4.6)
    ax1.set_xlabel("时间（以 τ 为单位）")
    ax1.set_ylabel("y")
    ax1.grid(True, ls="--")
    ax1.set_title("三要素：起点、终点、时间常数", fontsize=10)
    for tau, c, lab in ((0.5, GREEN, "τ 小：快"), (1.0, PRIMARY, "τ=1"), (2.5, SECONDARY, "τ 大：慢")):
        ax2.plot(t, 1 - np.exp(-t / tau), color=c, lw=1.8, label=lab)
    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 1.1)
    ax2.set_xlabel("时间")
    ax2.set_ylabel("归一化响应")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right")
    ax2.set_title("同一形状，τ 只改变快慢", fontsize=10)
    return save(fig, "1.1", "first-order-three", output_dir)


def _second_order_damping(output_dir: Path | None) -> Path:
    """四种阻尼的响应曲线与特征根位置一一对应。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    t = np.linspace(0, 8, 600)
    cases = [
        (2.5, 1.0, "过阻尼 $\\alpha>\\omega_0$", GREEN),
        (1.0, 1.0, "临界阻尼 $\\alpha=\\omega_0$", SKY),
        (0.3, 1.0, "欠阻尼 $\\alpha<\\omega_0$", PRIMARY),
        (0.0, 1.0, "无阻尼 $\\alpha=0$", SECONDARY),
    ]
    pole_list = []
    for a, w, lab, c in cases:
        s = np.sqrt(complex(a * a - w * w))
        if a == 0:
            y = 1 - np.cos(w * t)
        elif a > w:
            r1, r2 = -a + s.real, -a - s.real
            y = 1 - (r2 * np.exp(r1 * t) - r1 * np.exp(r2 * t)) / (r2 - r1)
        elif a == w:
            y = 1 - (1 + a * t) * np.exp(-a * t)
        else:
            wd = abs(s)
            y = 1 - np.exp(-a * t) * (np.cos(wd * t) + a / wd * np.sin(wd * t))
        ax1.plot(t, y, color=c, lw=1.7, label=lab)
        poles = (-a + s, -a - s) if a != w else (-a,)
        for p in poles:
            pole_list.append((p, c))
    ax1.axhline(1, color=GREY, ls="--", lw=0.9)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-0.1, 2.1)
    ax1.set_xlabel("时间（以 $1/\\omega_0$ 为单位）")
    ax1.set_ylabel("阶跃响应")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title("四种阻尼的阶跃响应", fontsize=10)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.add_patch(mp.Rectangle((-2.6, -1.6), 2.6, 3.2, color="#F2F2F2", lw=0))
    ax2.text(-2.45, 1.45, "左半平面：衰减", fontsize=8.5, color="#555555")
    ax2.text(0.1, 1.45, "虚轴：等幅", fontsize=8.5, color="#555555", va="top")
    for p, c in pole_list:
        ax2.plot([p.real], [p.imag], "x", color=c, ms=10, mew=2.2)
    ax2.set_xlim(-2.6, 0.6)
    ax2.set_ylim(-1.6, 1.6)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_xlabel("实轴")
    ax2.set_ylabel("虚轴")
    ax2.grid(True, ls=":")
    ax2.set_title("特征根位置（颜色与左图对应）", fontsize=10)
    return save(fig, "1.1", "second-order-damping", output_dir)


def _cramer_node(output_dir: Path | None) -> Path:
    """两节点电路与电导矩阵的对应：颜色相同 = 同一个电阻落在同一格。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=9.4, height=3.6, width_ratios=[1.0, 1.15])

    def two_node(d):
        d += elm.Line().at((0.6, 0.5)).to((0.6, 2.2))
        d += elm.SourceI().at((0.6, 0.5)).up().length(1.4).label("$I_{s1}$", loc="top")
        d += elm.Line().at((0.6, 2.2)).to((2.0, 2.2))
        d += elm.Dot().at((2.0, 2.2))
        d += elm.Label().at((2.0, 2.55)).label("$V_1$", fontsize=11)
        d += elm.Resistor().at((2.0, 2.2)).down().length(1.4).label("$R_1$", loc="bottom", color=PRIMARY)
        d += elm.Ground()
        d += elm.Resistor().at((2.0, 2.2)).to((5.0, 2.2)).label("$R_{12}$", color=SKY)
        d += elm.Dot().at((5.0, 2.2))
        d += elm.Label().at((5.0, 2.55)).label("$V_2$", fontsize=11)
        d += elm.Resistor().at((5.0, 2.2)).down().length(1.4).label("$R_2$", loc="bottom", color=GREEN)
        d += elm.Ground()
        d += elm.Line().at((6.4, 0.5)).to((6.4, 2.2))
        d += elm.SourceI().at((6.4, 0.5)).up().length(1.4).label("$I_{s2}$", loc="top")
        d += elm.Line().at((6.4, 2.2)).to((5.0, 2.2))

    circuit(ax1, two_node)
    ax1.set_title("两个节点、三个电阻、两个电流源", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5)
    ax2.axis("off")
    matrix(ax2, (2.2, 3.2), [["$g_1{+}g_{12}$", "$-g_{12}$"], ["$-g_{12}$", "$g_2{+}g_{12}$"]],
           fontsize=10.5, col_w=1.9, row_h=0.9, cell_colors=[[PRIMARY, SKY], [SKY, GREEN]])
    ax2.text(4.15, 3.2, "$\\cdot$", ha="center", va="center", fontsize=13)
    matrix(ax2, (5.2, 3.2), [["$V_1$"], ["$V_2$"]], fontsize=10.5, col_w=0.8, row_h=0.9)
    ax2.text(6.15, 3.2, "$=$", ha="center", va="center", fontsize=13)
    matrix(ax2, (7.3, 3.2), [["$I_{s1}$"], ["$I_{s2}$"]], fontsize=10.5, col_w=1.1, row_h=0.9)
    legend = [
        ("$R_1$ 的电导", "$G_{11}$（节点 1 的自电导）", PRIMARY),
        ("$R_2$ 的电导", "$G_{22}$（节点 2 的自电导）", GREEN),
        ("$R_{12}$ 的电导", "$G_{12}=G_{21}=-g_{12}$（互电导，取负号）", SKY),
        ("电流源", "右端列：流入节点的电流", "#333333"),
    ]
    for i, (left, right, c) in enumerate(legend):
        y = 1.7 - i * 0.5
        ax2.text(0.15, y, "■", fontsize=9, color=c, va="center")
        ax2.text(0.55, y, left, fontsize=9, color="#333333", va="center")
        ax2.text(2.6, y, "→", fontsize=9, color="#333333", va="center")
        ax2.text(2.95, y, right, fontsize=9, color="#333333", va="center")
    ax2.set_title("节点方程：电阻落进矩阵的哪一格", fontsize=10)
    return save(fig, "1.1", "cramer-node", output_dir)


def _rc_example(output_dir: Path | None) -> Path:
    """算一遍：RC 充电电路与 1 ms / 5 ms 两个读数。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=8.6, height=3.2, width_ratios=[1.0, 1.35])

    def rc(d):
        d += elm.SourceV().up().label("$U$=5 V")
        d += elm.Line().right().length(0.5)
        d += elm.Resistor().right().label("$R$=10 kΩ")
        d += elm.Dot()
        d += elm.Line().right().length(0.6)
        d += elm.Dot()
        d += elm.Line().down().length(0.4)
        d += elm.Capacitor().down().label("$C$=100 nF", loc="bottom")
        d += elm.Line().down().length(0.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])
        d += elm.Label().at((d.elements[6].absanchors["center"][0] + 0.55, 1.45)).label("$u_C$", fontsize=11)

    circuit(ax1, rc)
    ax1.set_title("5 V 经 10 kΩ 给 100 nF 充电", fontsize=10)

    t = np.linspace(0, 5, 500)
    u = 5 * (1 - np.exp(-t))
    ax2.plot(t, u, color=PRIMARY, lw=2.0, label="$u_C(t)=5(1-e^{-t/\\tau})$")
    for tt, vv, lab, off in ((1, 3.16, "1 ms：3.16 V（63%）", (8, -16)), (5, 4.97, "5 ms：4.97 V（99%）", (-10, -18))):
        ax2.plot([tt], [vv], "o", color=SECONDARY, ms=6)
        ax2.annotate(lab, xy=(tt, vv), xytext=off, textcoords="offset points", fontsize=9, color=SECONDARY)
    ax2.axhline(5, color=GREY, ls="--", lw=1.0)
    ax2.text(2.6, 5.12, "5 V 终点", ha="center", fontsize=9, color="#555555")
    ax2.set_xlim(0, 5)
    ax2.set_ylim(0, 5.8)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电容电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=8)
    ax2.set_title("τ = RC = 1 ms", fontsize=10)
    return save(fig, "1.1", "rc-example", output_dir)


def _complex_plane(output_dir: Path | None) -> Path:
    """复数在平面上的位置：实部、虚部、模、辐角。"""
    fig, (ax,) = panel_grid(1, width=5.2, height=3.6)
    a, b = 3.0, 2.0
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.annotate("", xy=(a, b), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.plot([a, a], [0, b], ls="--", color=SECONDARY, lw=1.0)
    ax.plot([0, a], [b, b], ls="--", color=GREEN, lw=1.0)
    ax.text(a / 2, b + 0.12, "实部 a", color=GREEN, ha="center", fontsize=9)
    ax.text(a + 0.15, b / 2, "虚部 b", color=SECONDARY, va="center", fontsize=9)
    ax.text(a * 0.55, b * 0.5 + 0.1, "模 r", color=PRIMARY, fontsize=9)
    from matplotlib.patches import Arc
    ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=0, theta2=np.degrees(np.arctan2(b, a)), color=ORANGE, lw=1.2))
    ax.text(1.0, 0.18, "辐角 θ", color=ORANGE, fontsize=9)
    ax.plot([a], [b], "o", color=PRIMARY, ms=6)
    ax.text(a + 0.1, b + 0.1, "$z=a+jb$", fontsize=10, color=PRIMARY)
    ax.text(-1.3, -0.9, "实部 = 向东走 a 步\n虚部 = 向北走 b 步\n模 = 直线距离 r\n辐角 = 行进方向 θ", fontsize=8.5, color="#555555")
    ax.set_xlim(-1.5, 4.5)
    ax.set_ylim(-1.3, 3.0)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴")
    ax.set_ylabel("虚轴")
    ax.set_title("复数就是平面上的一个点（或一支箭）", fontsize=10)
    return save(fig, "1.1", "complex-plane", output_dir)


def _complex_mul(output_dir: Path | None) -> Path:
    """复数乘法：模相乘、角相加。"""
    fig, (ax,) = panel_grid(1, width=5.2, height=3.8)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(th), np.sin(th), color=GREY, lw=0.8)
    ax.plot(2 * np.cos(th), 2 * np.sin(th), color=GREY, lw=0.6, ls=":")
    z1, z2 = (1.0, np.deg2rad(30)), (1.0, np.deg2rad(60))
    prod = (z1[0] * z2[0], z1[1] + z2[1])
    for (r, ang), c, lab in ((z1, PRIMARY, "$z_1$：长 1，角 30°"), (z2, SECONDARY, "$z_2$：长 1，角 60°"), (prod, ACCENT, "$z_1z_2$：长 1，角 90°")):
        ax.annotate("", xy=(r * np.cos(ang), r * np.sin(ang)), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=c, lw=2.0))
        ax.text(r * np.cos(ang) * 0.5, r * np.sin(ang) * 0.5 - 0.12, lab, color=c, fontsize=8.5, ha="center")
    ax.set_xlim(-1.4, 1.6)
    ax.set_ylim(-0.5, 1.4)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴")
    ax.set_ylabel("虚轴")
    ax.set_title("复数相乘：长度相乘，角度相加", fontsize=10)
    return save(fig, "1.1", "complex-mul", output_dir)


def _deriv_integral_pairs(output_dir: Path | None) -> Path:
    """常用导数对：指数与正弦余弦。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)
    t = np.linspace(0, 2, 400)
    ax1.plot(t, np.exp(t), color=PRIMARY, lw=1.8, label="$e^{at}$（a=1）")
    ax1.plot(t, np.exp(t) * 0.35, color=SECONDARY, lw=1.8, ls="--", label="$\\frac{1}{a}e^{at}$ 的形状（积分）")
    ax1.set_xlabel("t")
    ax1.set_ylabel("函数值")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8)
    ax1.set_title("指数函数求导后形状不变，只差常数 a", fontsize=9.5)
    ax2.plot(t, np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8, label="$\\sin\\omega t$")
    ax2.plot(t, np.cos(2 * np.pi * t), color=SECONDARY, lw=1.8, ls="--", label="$\\omega\\cos\\omega t$（导数）")
    ax2.set_xlabel("t")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8)
    ax2.set_title("正弦求导得余弦：波形左移四分之一周期", fontsize=9.5)
    return save(fig, "1.1", "deriv-integral-pairs", output_dir)


def _integral_accumulate(output_dir: Path | None) -> Path:
    """电流的积分是电荷：脉冲电流累积成台阶。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.4)
    t = np.linspace(0, 4, 800)
    i = np.where((t < 1), 1.0, np.where((t > 1.5) & (t < 2.5), 0.5, 0.0))
    q = np.concatenate([[0], np.cumsum((i[1:] + i[:-1]) / 2 * np.diff(t))])
    ax.plot(t, i, color=PRIMARY, lw=1.8, label="电流 $i$（实线）")
    ax.plot(t, q, color=SECONDARY, lw=1.8, label="电荷 $q=\\int i\\,dt$（虚线，累计面积）", ls="--")
    ax.fill_between(t, 0, i, color=PRIMARY, alpha=0.12, lw=0)
    ax.text(0.5, 1.08, "面积 1", ha="center", fontsize=9, color=PRIMARY)
    ax.text(2.0, 0.58, "面积 0.5", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("电荷 = 电流曲线下的累计面积", xy=(2.6, 1.5), xytext=(2.7, 1.1), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 1.9)
    ax.set_xlabel("时间")
    ax.set_ylabel("数值")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax.set_title("积分把“流量”累积成“总量”", fontsize=10)
    return save(fig, "1.1", "integral-accumulate", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _phasor(output_dir),
        _taylor(output_dir),
        _exp_tau(output_dir),
        _db_scale(output_dir),
        _deriv_c_l(output_dir),
        _grad_div_curl(output_dir),
        _first_order_three(output_dir),
        _second_order_damping(output_dir),
        _cramer_node(output_dir),
        _rc_example(output_dir),
        _complex_plane(output_dir),
        _complex_mul(output_dir),
        _deriv_integral_pairs(output_dir),
        _integral_accumulate(output_dir),
    ]
