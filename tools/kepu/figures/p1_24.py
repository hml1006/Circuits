"""1.24 一阶电路暂态分析：RC 充电曲线与一阶响应统一曲线。"""

from pathlib import Path

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.24"]


def _rc_charging(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    import numpy as np

    tau = 1.0
    t = np.linspace(0, 5 * tau, 400)
    v = 1.0 - np.exp(-t / tau)

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(t / tau, v, color=PRIMARY, label=r"$v_C(t)=V_{in}(1-e^{-t/\tau})$")

    marks = [
        (1, "1τ：63.2%", SECONDARY),
        (3, "3τ：95.0%", ACCENT),
        (5, "5τ：99.3%", OKABE_ITO["reddish_purple"]),
    ]
    for x, text, color in marks:
        y = 1.0 - np.exp(-x)
        ax.axvline(x, color=color, linestyle="--", linewidth=0.9)
        ax.plot([x], [y], "o", color=color, zorder=3)
        ax.annotate(
            text,
            xy=(x, y),
            xytext=(-6, 8),
            textcoords="offset points",
            ha="right",
            fontsize=9,
            color=color,
        )

    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("时间 $t/\\tau$")
    ax.set_ylabel("电容电压 $v_C/V_{in}$")
    ax.set_title("RC 一阶充电：时间常数 τ = RC")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"family": FONT_FAMILY})
    fig.tight_layout()

    return save_svg(fig, "1.24", "rc-charging", output_dir)


def _first_order_unified(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    import numpy as np

    t = np.linspace(0, 5, 400)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(t, np.exp(-t), color=PRIMARY, label="零输入：从初值衰减到 0")
    ax.plot(t, 1 - np.exp(-t), color=ACCENT, label="零状态：从 0 爬升到稳态")
    ax.plot(
        t,
        1 + (0.35 - 1) * np.exp(-t),
        color=SECONDARY,
        label="全响应：从当前值滑向稳态",
    )

    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax.axvline(1.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)
    ax.annotate(
        "1τ：已走完约 63%",
        xy=(1.0, 0.02),
        xytext=(6, 6),
        textcoords="offset points",
        fontsize=9,
        color=OKABE_ITO["grey"],
    )
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("时间 $t/\\tau$")
    ax.set_ylabel("归一化响应")
    ax.set_title("一阶响应统一形状：起点 → 稳态")
    ax.grid(True, linestyle="--")
    ax.legend(loc="center right", frameon=False, prop={"family": FONT_FAMILY})
    fig.tight_layout()

    return save_svg(fig, "1.24", "first-order-unified", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.24）：换路三格、切线法、微分/积分、算例、阶跃/冲激、RL 零状态
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, arrow, circuit, panel_grid, point, save


def _switch_three_panel(output_dir: Path | None) -> Path:
    """换路三格：t=0^- 稳态电路 -> 换路瞬间 -> t=0^+ 等效电路（与算例同参数：10 V、2 kΩ、1 μF、4 V）。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=3.1, height=3.1, width_ratios=[1.0, 0.72, 1.0])
    ax1, ax2, ax3 = axes

    def before(d):
        d += elm.SourceV().up().label("$U_s$=10 V")
        d += elm.Line().right().length(0.35)
        d += elm.Switch().right().label("S（断开）", loc="top")
        d += elm.Resistor().right().label("$R$=2 kΩ")
        d += elm.Dot()
        d += elm.Capacitor().down().label("$C$=1 μF", loc="bottom")
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    def after(d):
        d += elm.SourceV().up().label("$U_s$=10 V")
        d += elm.Line().right().length(0.35)
        d += elm.Resistor().right().label("$R$=2 kΩ")
        d += elm.Dot()
        d += elm.SourceV().down().reverse().label("4 V", loc="bottom")
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax1, before)
    ax1.set_title("① 换路前 $t=0^-$：稳态", fontsize=10)
    ax1.text(0.5, -0.02, "电容开路，$i(0^-)=0$\n电容已充到 $u_C(0^-)=4$ V", transform=ax1.transAxes,
             ha="center", va="top", fontsize=9, color="#333333")

    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    ax2.text(0.5, 0.92, "② 换路瞬间 $t=0$", ha="center", va="center", fontsize=10)
    ax2.text(0.5, 0.72, "开关合上，电路结构改变", ha="center", va="center", fontsize=9, color="#333333")
    ax2.add_patch(plt_rect_patch(0.05, 0.22, 0.90, 0.36, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(0.5, 0.40, "电容电压、电感电流\n不能跃变，原值延续", ha="center", va="center", fontsize=9, color="#333333")
    arrow(ax2, (0.5, 0.64), (0.5, 0.59), color=ORANGE, lw=1.4)

    circuit(ax3, after)
    ax3.set_title("③ 换路后 $t=0^+$：等效电路", fontsize=10)
    ax3.text(0.5, -0.02, "电容换成 $u_C(0^+)$=4 V 电压源\n$i(0^+)=(10-4)/2\\,\\mathrm{k}\\Omega=3$ mA",
             transform=ax3.transAxes, ha="center", va="top", fontsize=9, color="#333333")

    fig.suptitle("换路三格：先算换路前，再用换路定律搬到换路后", fontsize=11)
    return save(fig, "1.24", "switch-three-panel", output_dir)


def plt_rect_patch(x, y, w, h, **kw):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kw)


def _tau_tangent(output_dir: Path | None) -> Path:
    """切线法读 tau：左图切线交稳态线于 tau；右图差距比例 36.8% / 5% / 0.7%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    t = np.linspace(0, 6, 600)

    ax1.plot(t, 1 - np.exp(-t), color=PRIMARY, lw=2.0, label="响应 $f(t)$")
    ax1.axhline(1, color=GREY, ls="--", lw=1.0)
    ax1.plot([0, 1], [0, 1], ls="--", color=ORANGE, lw=1.5, label="切线（斜率 = 差距 / τ）")
    ax1.plot([0], [0], "o", color=PRIMARY, ms=5)
    ax1.plot([1], [1], "o", color=ORANGE, ms=5)
    ax1.axvline(1, color=GREY, ls=":", lw=1.0)
    ax1.text(6.0, 1.04, "稳态线 $f(\\infty)$", ha="right", fontsize=9, color="#555555")
    ax1.text(0.12, -0.16, "$f(0^+)$", fontsize=9, color=PRIMARY)
    point(ax1, 1, 1, "切线与稳态线交于 $t=\\tau$", dx=-10, dy=26, color=ORANGE, arrow=False, fontsize=9)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.2, 1.32)
    ax1.set_xlabel("时间（以 τ 为单位）")
    ax1.set_ylabel("归一化响应")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("切线法：从初值作切线，交稳态线处就是 τ", fontsize=10)

    gap = np.exp(-t)
    ax2.plot(t, gap, color=SECONDARY, lw=2.0, label="剩余差距 $e^{-t/\\tau}$")
    ax2.axvspan(5, 6, color=GREEN, alpha=0.12, lw=0)
    ax2.text(5.5, 0.36, "工程上\n视为稳态", ha="center", fontsize=9, color=GREEN)
    for k, ratio, txt, dx, dy, ha in (
        (1, np.exp(-1), "1τ：36.8%", 10, 6, "left"),
        (3, np.exp(-3), "3τ：5.0%", 8, -18, "left"),
        (5, np.exp(-5), "5τ：0.7%", -6, 16, "right"),
    ):
        ax2.plot([k], [ratio], "o", color=SECONDARY, ms=5)
        ax2.axvline(k, color=GREY, ls=":", lw=1.0)
        ax2.annotate(txt, xy=(k, ratio), xytext=(dx, dy), textcoords="offset points", fontsize=9,
                     color=SECONDARY, ha=ha)
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-0.2, 1.12)
    ax2.set_xlabel("时间（以 τ 为单位）")
    ax2.set_ylabel("暂态分量占初值的比例")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("衰减规律：1τ 剩 36.8%，5τ 基本结束", fontsize=10)
    return save(fig, "1.24", "tau-tangent", output_dir)


def _diff_integ_pulse(output_dir: Path | None) -> Path:
    """同一矩形脉冲串（幅值 1 V、宽 t_p=1 ms、周期 2 ms）：微分 τ=0.05 ms 出尖峰，积分 τ=5 ms 出三角波。"""
    fig, axes = panel_grid(3, ncols=1, width=7.4, height=2.4)
    t = np.linspace(0, 6, 4000)
    period, tp = 2.0, 1.0
    phase = t % period
    ui = np.where(phase < tp, 1.0, 0.0)

    tau_d = 0.05
    uo_d = np.where(phase < tp, np.exp(-phase / tau_d), -np.exp(-(phase - tp) / tau_d))

    tau_i = 5.0
    e1 = np.exp(-tp / tau_i)
    e2 = np.exp(-(period - tp) / tau_i)
    ua = e2 * (1 - e1) / (1 - e1 * e2)  # 周期稳态下每个脉冲起点电压
    ub = 1 + (ua - 1) * e1              # 每个脉冲终点电压
    uo_i = np.where(phase < tp, 1 + (ua - 1) * np.exp(-phase / tau_i), ub * np.exp(-(phase - tp) / tau_i))

    ax = axes[0]
    ax.plot(t, ui, color=PRIMARY, lw=1.8)
    ax.fill_between(t, 0, ui, color=PRIMARY, alpha=0.10, lw=0)
    ax.text(0.5, 1.08, "$t_p$=1 ms", ha="center", fontsize=9, color="#333333")
    ax.set_ylim(-0.08, 1.25)
    ax.set_ylabel("$u_i$ (V)")
    ax.set_title("输入：幅值 1 V 的矩形脉冲串", fontsize=10)

    ax = axes[1]
    ax.plot(t, uo_d, color=SECONDARY, lw=1.6)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.annotate("上升沿：正尖峰", xy=(0.06, 0.55), xytext=(0.45, 0.62), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("下降沿：负尖峰", xy=(1.06, -0.55), xytext=(1.6, -0.78), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(3.5, 0.62, "平坦段：$u_o \\approx 0$", ha="center", fontsize=9, color="#333333")
    ax.set_ylim(-1.15, 1.15)
    ax.set_ylabel("$u_o$ (V)")
    ax.set_title("微分电路（输出取自 $R$，$\\tau=0.05$ ms $\\ll t_p$）", fontsize=10)

    ax = axes[2]
    ax.plot(t, uo_i, color=GREEN, lw=1.8)
    ax.axhline(0.5, color=GREY, ls="--", lw=0.9)
    ax.text(0.1, 0.52, "平均值 0.5 V", fontsize=9, color="#555555", va="bottom")
    ax.annotate("近似线性上升", xy=(2.4, 0.50), xytext=(2.7, 0.24), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("近似线性下降", xy=(3.6, 0.51), xytext=(4.2, 0.78), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(5.9, 0.16, "输出约三角波（0.45 V 到 0.55 V）", ha="right", fontsize=9, color="#333333")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("$u_o$ (V)")
    ax.set_xlabel("时间 (ms)")
    ax.set_title("积分电路（输出取自 $C$，$\\tau=5$ ms $\\gg t_p$）", fontsize=10)

    for ax in axes:
        ax.set_xlim(0, 6)
        ax.grid(True, ls="--")
    for ax in axes[:2]:
        ax.tick_params(labelbottom=False)
    return save(fig, "1.24", "diff-integ-pulse", output_dir)


def _rc_three_element_example(output_dir: Path | None) -> Path:
    """算一遍：R=2 kΩ、C=1 μF、U_s=10 V、u_C(0^-)=4 V，τ=2 ms，u_C=10-6e^{-500t} V，i=3e^{-500t} mA。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.4)
    tau = 2.0
    t = np.linspace(0, 12, 600)
    uc = 10 - 6 * np.exp(-t / tau)
    ic = 3 * np.exp(-t / tau)

    ax1.plot(t, uc, color=PRIMARY, lw=2.0, label="$u_C(t)=10-6e^{-500t}$ V")
    ax1.axhline(10, color=GREY, ls="--", lw=1.0)
    ax1.axvline(tau, color=ORANGE, ls=":", lw=1.2)
    ax1.axvline(5 * tau, color=GREY, ls=":", lw=1.0)
    ax1.plot([0, tau, 5 * tau], [4, 10 - 6 * np.exp(-1), 10 - 6 * np.exp(-5)], "o", color=SECONDARY, ms=5)
    ax1.annotate("t=0：4 V（初值）", xy=(0, 4), xytext=(12, -4), textcoords="offset points", fontsize=9, color=SECONDARY)
    ax1.annotate("τ=2 ms：7.79 V", xy=(tau, 10 - 6 * np.exp(-1)), xytext=(8, -20), textcoords="offset points",
                 fontsize=9, color=SECONDARY)
    ax1.annotate("5τ=10 ms：9.96 V", xy=(5 * tau, 10 - 6 * np.exp(-5)), xytext=(-10, -26), textcoords="offset points",
                 ha="right", fontsize=9, color=SECONDARY)
    ax1.text(11.8, 10.25, "稳态 10 V", ha="right", fontsize=9, color="#555555")
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0, 11.6)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("电容电压 (V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("电容电压：从 4 V 升到 10 V", fontsize=10)

    ax2.plot(t, ic, color=SECONDARY, lw=2.0, label="$i(t)=3e^{-500t}$ mA")
    ax2.axvline(tau, color=ORANGE, ls=":", lw=1.2)
    ax2.axvline(5 * tau, color=GREY, ls=":", lw=1.0)
    ax2.plot([0, tau, 5 * tau], [3, 3 * np.exp(-1), 3 * np.exp(-5)], "o", color=SECONDARY, ms=5)
    ax2.annotate("t=0：3 mA", xy=(0, 3), xytext=(12, -4), textcoords="offset points", fontsize=9, color=SECONDARY)
    ax2.annotate("τ=2 ms：1.10 mA", xy=(tau, 3 * np.exp(-1)), xytext=(8, 6), textcoords="offset points",
                 fontsize=9, color=SECONDARY)
    ax2.annotate("5τ 后约 0", xy=(5 * tau, 3 * np.exp(-5)), xytext=(8, 10), textcoords="offset points",
                 fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 3.5)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电流 (mA)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("电流：从 3 mA 衰减到 0", fontsize=10)
    return save(fig, "1.24", "rc-three-element-example", output_dir)


def _step_impulse(output_dir: Path | None) -> Path:
    """阶跃/冲激激励与其响应四幅：eps(t)、delta(t)、s(t)、h(t)（取 τ=1）。"""
    fig, axes = panel_grid(4, ncols=2, width=3.6, height=2.6)
    t = np.linspace(-1.2, 4.2, 800)

    ax = axes[0]
    ax.plot(t, np.where(t < 0, 0.0, 1.0), color=PRIMARY, lw=2.0)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.plot([0], [0], "o", color=PRIMARY, mfc="white", ms=6)
    ax.plot([0], [1], "o", color=PRIMARY, ms=6)
    ax.text(2.0, 0.55, "$t<0$ 为 0\n$t>0$ 为 1", ha="center", fontsize=9, color="#333333")
    ax.set_ylim(-0.15, 1.25)
    ax.set_ylabel("幅值")
    ax.set_title("激励：单位阶跃 $\\varepsilon(t)$", fontsize=10)

    ax = axes[1]
    ax.annotate("", xy=(0, 1.0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.2))
    ax.axhline(0, color=GREY, lw=0.8)
    ax.text(0.12, 0.72, "面积 = 1\n（宽度趋近 0 的极窄脉冲）", fontsize=9, color="#333333")
    ax.text(-0.1, -0.1, "0", ha="right", fontsize=9, color="#555555")
    ax.set_ylim(-0.2, 1.25)
    ax.set_ylabel("幅值")
    ax.set_title("激励：单位冲激 $\\delta(t)$", fontsize=10)

    tau = 1.0
    ax = axes[2]
    s = np.where(t < 0, 0.0, 1 - np.exp(-t / tau))
    ax.plot(t, s, color=SECONDARY, lw=2.0)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.plot([tau], [1 - np.exp(-1)], "o", color=SECONDARY, ms=5)
    ax.annotate("τ 时 63.2%", xy=(tau, 1 - np.exp(-1)), xytext=(8, -16), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.set_ylim(-0.1, 1.2)
    ax.set_ylabel("响应")
    ax.set_xlabel("时间（以 τ 为单位）")
    ax.set_title("响应：阶跃响应 $s(t)$", fontsize=10)

    ax = axes[3]
    h = np.where(t < 0, 0.0, np.exp(-t / tau) / tau)
    ax.plot(t, h, color=ACCENT, lw=2.0)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.plot([0], [1.0], "o", color=ACCENT, ms=5)
    ax.annotate("t=0 跳到 $1/\\tau$", xy=(0, 1.0), xytext=(10, -4), textcoords="offset points",
                fontsize=9, color=ACCENT)
    ax.text(2.2, 0.45, "与 $s(t)$ 形状相同\n只是起点高度不同", ha="center", fontsize=9, color="#333333")
    ax.set_ylim(-0.1, 1.2)
    ax.set_ylabel("响应")
    ax.set_xlabel("时间（以 τ 为单位）")
    ax.set_title("响应：冲激响应 $h(t)$", fontsize=10)

    for ax in axes:
        ax.set_xlim(-1.2, 4.2)
        ax.grid(True, ls="--")
    fig.suptitle("阶跃是“一直合上”，冲激是它的一瞬间变化率", fontsize=11)
    return save(fig, "1.24", "step-impulse", output_dir)


def _rl_zero_state(output_dir: Path | None) -> Path:
    """RL 零状态：U_s=10 V、R=10 Ω、L=1 H，τ=L/R=0.1 s，I_inf=U_s/R=1 A。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.4)
    t = np.linspace(0, 5, 500)
    iL = 1 - np.exp(-t)
    uL = 10 * np.exp(-t)

    ax1.plot(t, iL, color=PRIMARY, lw=2.0, label="$i_L(t)=\\frac{U_s}{R}(1-e^{-t/\\tau})$")
    ax1.axhline(1, color=GREY, ls="--", lw=1.0)
    ax1.axvline(1, color=ORANGE, ls=":", lw=1.2)
    ax1.plot([1], [1 - np.exp(-1)], "o", color=SECONDARY, ms=5)
    ax1.annotate("τ：0.632 A（63.2%）", xy=(1, 1 - np.exp(-1)), xytext=(10, -18), textcoords="offset points",
                 fontsize=9, color=SECONDARY)
    ax1.text(4.9, 1.04, "稳态 $U_s/R$=1 A", ha="right", fontsize=9, color="#555555")
    ax1.set_xlim(0, 5)
    ax1.set_ylim(-0.05, 1.2)
    ax1.set_xlabel("时间（以 τ 为单位，τ=L/R=0.1 s）")
    ax1.set_ylabel("电感电流 (A)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("电感电流：从 0 建立到 1 A", fontsize=10)

    ax2.plot(t, uL, color=SECONDARY, lw=2.0, label="$u_L(t)=U_s e^{-t/\\tau}$")
    ax2.axvline(1, color=ORANGE, ls=":", lw=1.2)
    ax2.plot([0], [10], "o", color=SECONDARY, ms=5)
    ax2.plot([1], [10 * np.exp(-1)], "o", color=SECONDARY, ms=5)
    ax2.annotate("t=0 跳到 10 V", xy=(0, 10), xytext=(12, -4), textcoords="offset points", fontsize=9, color=SECONDARY)
    ax2.annotate("τ：3.68 V", xy=(1, 10 * np.exp(-1)), xytext=(10, 6), textcoords="offset points",
                 fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.3, 11.5)
    ax2.set_xlabel("时间（以 τ 为单位，τ=L/R=0.1 s）")
    ax2.set_ylabel("电感电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("电感电压：从 10 V 衰减到 0", fontsize=10)
    return save(fig, "1.24", "rl-zero-state", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _rc_charging(output_dir),
        _first_order_unified(output_dir),
        _switch_three_panel(output_dir),
        _tau_tangent(output_dir),
        _diff_integ_pulse(output_dir),
        _rc_three_element_example(output_dir),
        _step_impulse(output_dir),
        _rl_zero_state(output_dir),
    ]
