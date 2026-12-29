"""1.29 拉普拉斯变换：s 平面极点分布与 RC 阶跃响应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.29"]


def _s_plane(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(6.0, 4.8))

    ax.axvspan(-4.2, 0, color=ACCENT, alpha=0.07)
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)

    ax.scatter([-2.0, -3.0], [0.0, 0.0], marker="x", s=90, lw=2.2,
               color=PRIMARY, label="负实极点：单调衰减", zorder=3)
    ax.scatter([-1.0, -1.0], [2.0, -2.0], marker="x", s=90, lw=2.2,
               color=ACCENT, label="左半共轭极点：衰减振荡", zorder=3)
    ax.scatter([0.8, 0.8], [1.5, -1.5], marker="x", s=90, lw=2.2,
               color=SECONDARY, label="右半极点：发散", zorder=3)

    ax.annotate("$s=-2$", xy=(-2.0, 0.0), xytext=(-2.15, 0.35), fontsize=9,
                color=PRIMARY)
    ax.annotate("$s=-3$", xy=(-3.0, 0.0), xytext=(-3.35, 0.35), fontsize=9,
                color=PRIMARY)
    ax.annotate("$-1\\pm j2$", xy=(-1.0, 2.0), xytext=(-2.65, 1.45), fontsize=9,
                color=ACCENT,
                arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.7))
    ax.annotate("$0.8\\pm j1.5$", xy=(0.8, 1.5), xytext=(0.95, 1.95), fontsize=9,
                color=SECONDARY)

    ax.text(-3.9, 2.65, "左半平面：响应随时间衰减", fontsize=9, color=ACCENT)
    ax.text(0.15, 2.65, "右半平面：响应发散", fontsize=9, color=SECONDARY)
    ax.set_xlim(-4.2, 2.2)
    ax.set_ylim(-3.0, 3.0)
    ax.set_xlabel("实部 $\\sigma$ (s$^{-1}$)")
    ax.set_ylabel("虚部 $j\\omega$ (s$^{-1}$)")
    ax.set_title("s 平面：极点位置决定响应形态")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="lower left", fontsize=8, framealpha=0.9)
    fig.tight_layout()
    return save_svg(fig, "1.29", "laplace-splane", output_dir)


def _rc_step(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    tau = 1.0  # ms
    t = np.linspace(0.0, 5.0, 500)
    u = 1.0 - np.exp(-t / tau)

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.plot(t, u, color=PRIMARY, lw=2.2, label="$u_C/V_{in}=1-e^{-t/\\tau}$")
    ax.axhline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.axhline(0.632, color=SECONDARY, ls="--", lw=1.0)
    ax.axvline(tau, color=SECONDARY, ls="--", lw=1.0)
    ax.plot([tau], [0.632], "o", color=SECONDARY, ms=5)
    ax.annotate("$t=\\tau$：63.2%", xy=(tau, 0.632), xytext=(1.45, 0.52),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("$t=5\\tau$：99.3%", xy=(5.0, 0.993), xytext=(3.0, 0.80),
                fontsize=9, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.9))

    ax.text(0.15, 0.10, "极点 $s=-1/\\tau=-1000\\,\\mathrm{s^{-1}}$",
            fontsize=9, color=PRIMARY)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("时间 $t$ (ms)")
    ax.set_ylabel("$u_C/V_{in}$")
    ax.set_title("RC 一阶电路阶跃响应（$\\tau=RC=1$ ms）")
    ax.grid(True, ls="--", lw=0.6)
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "1.29", "rc-step-pole", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.29）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save


def _box(ax, x, y, w, h, text, edge=PRIMARY, face="#EAF2F8", fontsize=8.5):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=face, edgecolor=edge, lw=1.3,
        )
    )
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _definition(output_dir: Path | None) -> Path:
    """定义：用衰减权重加权求和（取 f=e^{-0.5t}sin2t、实数 s=0.8 作图）。"""
    fig, axes = panel_grid(3, width=2.9, height=2.7)
    t = np.linspace(0, 6, 600)
    f = np.exp(-0.5 * t) * np.sin(2 * t)
    sigma = 0.8
    weight = np.exp(-sigma * t)
    prod = f * weight
    axes[0].plot(t, f, color=PRIMARY, lw=1.8)
    axes[0].axhline(0, color=GREY, lw=0.7)
    axes[0].set_title("1. 时域波形 $f(t)$", fontsize=9.5)
    axes[1].plot(t, weight, color=SECONDARY, lw=1.8)
    axes[1].fill_between(t, 0, weight, color=SECONDARY, alpha=0.10, lw=0)
    axes[1].set_title("2. 乘权重 $e^{-st}$（$s=0.8$）", fontsize=9.5)
    axes[2].plot(t, prod, color=ACCENT, lw=1.8)
    axes[2].fill_between(t, 0, prod, color=ACCENT, alpha=0.18, lw=0)
    axes[2].axhline(0, color=GREY, lw=0.7)
    area = float(np.sum(0.5 * (prod[1:] + prod[:-1]) * np.diff(t)))
    axes[2].text(3.4, 0.42, "阴影面积\n$F(0.8)\\approx %.2f$" % area, ha="center", fontsize=8.8, color=ACCENT)
    axes[2].set_title("3. 逐点相乘再累加", fontsize=9.5)
    for ax in axes:
        ax.set_xlim(0, 6)
        ax.set_ylim(-1.05, 1.25)
        ax.set_xlabel("时间 $t$ (s)", fontsize=8.5)
        ax.grid(True, ls="--")
        ax.tick_params(labelsize=7)
    fig.suptitle("拉普拉斯变换：用衰减权重扫一遍波形，把面积记进账本", fontsize=10.5)
    return save(fig, "1.29", "laplace-definition", output_dir)


def _prop_shift(output_dir: Path | None) -> Path:
    """基本性质：时移右移 t0 乘 e^{-st0}；乘 e^{-at} 使极点左移 a（取 t0=1.5、a=1）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    t = np.linspace(0, 6, 600)
    t0 = 1.5
    f = np.exp(-0.8 * t) * np.sin(2 * t)
    shifted = np.where(t >= t0, np.exp(-0.8 * (t - t0)) * np.sin(2 * (t - t0)), 0.0)
    ax1.plot(t, f, color=GREY, ls="--", lw=1.4, label="原波形 $f(t)$")
    ax1.plot(t, shifted, color=PRIMARY, lw=1.9, label="右移 $t_0$ 后")
    ax1.axvline(t0, color=ORANGE, ls=":", lw=1.0)
    ax1.annotate("", xy=(t0, 0.95), xytext=(0.0, 0.95),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax1.text(t0 / 2, 1.02, "时移 $t_0=1.5$ s", ha="center", fontsize=9, color=ORANGE)
    ax1.text(3.3, -0.92, "像函数：$F(s)\\,e^{-st_0}$", ha="center", fontsize=9, color=PRIMARY)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-1.15, 1.28)
    ax1.set_xlabel("时间 $t$ (s)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax1.set_title("时移：波形右移 $t_0$，像函数乘 $e^{-st_0}$", fontsize=9.8)

    decayed = np.exp(-t) * f
    ax2.plot(t, f, color=GREY, ls="--", lw=1.4, label="原波形 $f(t)$")
    ax2.plot(t, decayed, color=SECONDARY, lw=1.9, label="乘 $e^{-at}$ 后")
    ax2.text(3.1, 0.85, "极点左移 $a=1$：\n$-0.8\\pm j2\\ \\to\\ -1.8\\pm j2$", ha="center", fontsize=9,
             color=SECONDARY)
    ax2.text(3.3, -0.92, "像函数：$F(s+a)$", ha="center", fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-1.15, 1.28)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax2.set_title("频移：乘 $e^{-at}$，像函数里 $s$ 换成 $s+a$", fontsize=9.8)
    return save(fig, "1.29", "laplace-shift", output_dir)


def _signals_poles(output_dir: Path | None) -> Path:
    """§2 常见信号：左列时域波形，右列对应 s 平面极点（取 a=1、ω=2）。"""
    fig, axes = panel_grid(10, ncols=2, width=3.2, height=1.35)
    t = np.linspace(0, 3, 400)
    cases = [
        ("阶跃 $\\varepsilon(t)$", np.ones_like(t), (0.0,), (-0.3, 1.45), "$s=0$（单极点）"),
        ("斜坡 $t\\varepsilon(t)$", t, (0.0, 0.0), (-0.3, 3.3), "$s=0$（二重极点）"),
        ("指数 $e^{-t}\\varepsilon(t)$", np.exp(-t), (-1.0,), (-0.2, 1.25), "$s=-1$"),
        ("正弦 $\\sin 2t\\,\\varepsilon(t)$", np.sin(2 * t), (2j, -2j), (-1.35, 1.35), "$s=\\pm j2$"),
        ("衰减振荡 $e^{-t}\\sin 2t\\,\\varepsilon(t)$", np.exp(-t) * np.sin(2 * t), (-1 + 2j, -1 - 2j),
         (-1.15, 1.15), "$s=-1\\pm j2$"),
    ]
    for k, (name, y, poles, ylim, pole_txt) in enumerate(cases):
        ax_t = axes[2 * k]
        ax_s = axes[2 * k + 1]
        ax_t.plot(t, y, color=PRIMARY, lw=1.7)
        ax_t.axhline(0, color=GREY, lw=0.7)
        ax_t.set_xlim(0, 3)
        ax_t.set_ylim(*ylim)
        ax_t.set_title(name, fontsize=8.8, pad=2)
        ax_t.tick_params(labelsize=6.5, length=2)
        ax_s.axvspan(-3.0, 0, color=PRIMARY, alpha=0.06, lw=0)
        ax_s.axhline(0, color=GREY, lw=0.7)
        ax_s.axvline(0, color=GREY, lw=0.7)
        for j, p in enumerate(poles):
            if p == 0 and len(poles) == 2:
                dx = 0.13 if j == 0 else -0.13
                ax_s.plot([dx], [0], "x", color=SECONDARY, ms=7, mew=2)
            else:
                ax_s.plot([p.real], [p.imag], "x", color=SECONDARY, ms=7, mew=2)
        ax_s.set_xlim(-3.0, 1.2)
        ax_s.set_ylim(-2.6, 2.6)
        ax_s.set_xticks([])
        ax_s.set_yticks([])
        ax_s.set_title(pole_txt, fontsize=8.8, pad=2, color=SECONDARY)
        if k == 4:
            ax_t.set_xlabel("时间 $t$ (s)", fontsize=8)
            ax_s.set_xlabel("实部 $\\sigma$ (s$^{-1}$)", fontsize=8)
            ax_s.set_ylabel("虚部 $j\\omega$ (s$^{-1}$)", fontsize=8)
    return save(fig, "1.29", "laplace-pairs", output_dir)


def _inverse_path(output_dir: Path | None) -> Path:
    """反变换：工程路径（拆开、查表、相加）与严格定义的围线积分。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.0, width_ratios=[1.55, 1.0])
    steps = [
        "$F(s)$：像函数（s 域）",
        "拆成部分分式：基本分式之和",
        "逐项查 §2 变换对表",
        "叠加得到 $f(t)$（时域）",
    ]
    ys = [3.2, 2.3, 1.4, 0.5]
    colors = [ORANGE, PRIMARY, PRIMARY, GREEN]
    for k, (txt, y) in enumerate(zip(steps, ys)):
        _box(ax1, 1.8, y, 3.1, 0.6, txt, edge=colors[k], fontsize=9.0)
        if k < len(steps) - 1:
            ax1.annotate("", xy=(1.8, ys[k + 1] + 0.32), xytext=(1.8, y - 0.32),
                         arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1))
    ax1.set_xlim(0, 3.6)
    ax1.set_ylim(0, 3.9)
    ax1.axis("off")
    ax1.set_title("工程路径：拆开、查表、相加", fontsize=9.5)

    ax2.axvspan(0.8, 2.6, color=PRIMARY, alpha=0.07, lw=0)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.annotate("", xy=(0.8, 2.2), xytext=(0.8, -2.2),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax2.text(0.95, 2.25, "$\\sigma+j\\infty$", fontsize=8.5, color=SECONDARY)
    ax2.text(0.95, -2.45, "$\\sigma-j\\infty$", fontsize=8.5, color=SECONDARY)
    ax2.text(1.35, 0.35, "收敛域", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(-1.2, 2.6)
    ax2.set_ylim(-2.8, 2.8)
    ax2.set_xlabel("实部 $\\sigma$", fontsize=8.5)
    ax2.set_ylabel("虚部 $j\\omega$", fontsize=8.5)
    ax2.tick_params(labelsize=7)
    ax2.set_title("严格定义：沿竖直线积分", fontsize=9.5)
    return save(fig, "1.29", "laplace-inverse-path", output_dir)


def _pfe_branch(output_dir: Path | None) -> Path:
    """部分分式展开：单实根、重根、共轭复根三支流程及对应时域项。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=5.2)
    _box(ax, 5.8, 5.75, 5.2, 0.75,
         "真有理分式 $F(s)=\\frac{N(s)}{D(s)}$（分子阶数 < 分母阶数）",
         edge=ORANGE, face="#FFF4E0", fontsize=9.5)
    cols = [
        (2.3, PRIMARY, "（1）单实根", [
            "$F(s)=\\frac{K_1}{s+p_1}+\\cdots+\\frac{K_n}{s+p_n}$",
            "$K_i=(s+p_i)F(s)|_{s=-p_i}$",
            "$\\frac{K_i}{s+p_i}\\leftrightarrow K_i e^{-p_i t}\\varepsilon(t)$",
        ]),
        (5.8, ACCENT, "（2）重根（$r$ 重）", [
            "$\\frac{K_{11}}{s+p}+\\cdots+\\frac{K_{1r}}{(s+p)^r}$",
            "$K_{1r}=(s+p)^r F(s)|_{s=-p}$",
            "$\\frac{K_{1k}}{(s+p)^k}\\leftrightarrow$\n$\\frac{K_{1k}}{(k-1)!}t^{k-1}e^{-pt}\\varepsilon(t)$",
        ]),
        (9.3, SECONDARY, "（3）共轭复根 $s=-\\alpha\\pm j\\omega$", [
            "$\\frac{A(s+\\alpha)+B\\omega}{(s+\\alpha)^2+\\omega^2}$",
            "分母配成完全平方，\n拆成余弦项 + 正弦项",
            "$e^{-\\alpha t}[A\\cos\\omega t$\n$+B\\sin\\omega t]\\varepsilon(t)$",
        ]),
    ]
    row_y = [3.95, 2.85, 1.75]
    for x, color, title, items in cols:
        ax.text(x, 4.85, title, ha="center", fontsize=9.5, color=color)
        ax.annotate("", xy=(x, 4.55), xytext=(5.8, 5.35),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.2))
        for k, (txt, y) in enumerate(zip(items, row_y)):
            _box(ax, x, y, 3.2, 0.85, txt, edge=color, fontsize=8.5)
            if k < len(items) - 1:
                ax.annotate("", xy=(x, row_y[k + 1] + 0.45), xytext=(x, y - 0.45),
                            arrowprops=dict(arrowstyle="->", color=color, lw=1.0))
    for y, lab in zip(row_y, ["s 域展开", "求系数", "时域项"]):
        ax.text(0.0, y, lab, ha="left", va="center", fontsize=8.5, color="#555555")
    ax.set_xlim(-0.2, 11.3)
    ax.set_ylim(1.2, 6.35)
    ax.axis("off")
    ax.set_title("部分分式展开：看极点类型分三支，每支对应一类时域项", fontsize=10.5)
    return save(fig, "1.29", "laplace-pfe-branch", output_dir)


def _iv_fv(output_dir: Path | None) -> Path:
    """初值定理与终值定理：s 趋于无穷读起点、s 趋于 0 读终点（取 f(t)=2-e^{-t}）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    t = np.linspace(0, 6, 500)
    f = 2 - np.exp(-t)
    ax.plot(t, f, color=PRIMARY, lw=2.0, label="$f(t)=2-e^{-t}$")
    ax.axhline(2.0, color=GREY, ls="--", lw=1.0)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.plot([0], [1], "o", color=SECONDARY, ms=6)
    ax.annotate("初值 $f(0^+)=1$\n由 $\\lim_{s\\to\\infty}sF(s)$ 读出", xy=(0, 1), xytext=(0.65, 0.45),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(3.4, 2.12, "终值 $f(\\infty)=2$，由 $\\lim_{s\\to 0}sF(s)$ 读出", ha="center", fontsize=9,
            color=PRIMARY)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 2.45)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("$f(t)$")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("初值定理与终值定理：s 趋于无穷读起点，s 趋于 0 读终点", fontsize=10)
    return save(fig, "1.29", "laplace-iv-fv", output_dir)


def _rlc_sdomain(output_dir: Path | None) -> Path:
    """算一遍 RLC 串联 s 域等效电路：R=5 Ω、sL=s、1/(sC)=6/s、电源 12/s 与初始值电源 3/s。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=6.8, height=3.0)

    def rlc(d):
        start = (0.0, 0.0)
        d += elm.SourceV().up().length(1.6).label("$12/s$", loc="bottom")
        d += elm.Resistor().right().length(1.6).label("$R=5\\,\\Omega$")
        d += elm.Inductor().right().length(1.6).label("$sL=s$")
        d += elm.Capacitor().right().length(1.5).label("$1/(sC)=6/s$")
        d += elm.SourceV().down().length(1.6).reverse().label("$3/s$", loc="bottom")
        d += elm.Line().left().tox(start[0])
        d += elm.Line().up().to(start)

    circuit(ax, rlc)
    ax.annotate("", xy=(2.3, 0.85), xytext=(1.2, 0.85),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.text(1.75, 1.05, "$I(s)$", ha="center", fontsize=10, color=SECONDARY)
    ax.text(2.4, -0.35, "初始值电源：电容初压 $u_C(0^-)=3$ V 的等效", ha="center", fontsize=8.8,
            color=ORANGE)
    ax.set_title("RLC 串联的 s 域等效电路：$12/s$ 与初始值电源 $3/s$ 串联", fontsize=10)
    return save(fig, "1.29", "laplace-rlc-sdomain", output_dir)


def _rlc_response(output_dir: Path | None) -> Path:
    """算一遍结果：i(t)=9(e^{-2t}-e^{-3t}) A，峰值 t=ln(1.5)≈0.405 s、i=4/3≈1.33 A。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    t = np.linspace(0, 3, 600)
    i = 9 * (np.exp(-2 * t) - np.exp(-3 * t))
    ax.plot(t, i, color=PRIMARY, lw=2.2, label="$i(t)=9(e^{-2t}-e^{-3t})$ A")
    ax.axhline(0, color=GREY, lw=0.8)
    tp = np.log(1.5)
    ip = 4 / 3
    ax.plot([tp], [ip], "o", color=SECONDARY, ms=6)
    ax.annotate("峰值：$t=\\ln 1.5\\approx 0.41$ s\n$i\\approx 1.33$ A", xy=(tp, ip), xytext=(0.8, 1.25),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([0], [0], "o", color=GREEN, ms=6)
    ax.text(0.15, -0.16, "初值 $i(0^+)=0$", fontsize=9, color=GREEN)
    ax.text(2.2, -0.16, "终值 $i(\\infty)=0$（电容开路）", ha="center", fontsize=9, color=GREEN)
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.3, 1.55)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("电流 $i$ (A)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("全响应电流：两个衰减指数相减，先升后降回零", fontsize=10)
    return save(fig, "1.29", "laplace-rlc-response", output_dir)


def _cap_sdomain(output_dir: Path | None) -> Path:
    """电容的两种 s 域模型：串联电压源 u(0^-)/s 与并联电流源 C u(0^-)。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)

    def series(d):
        d += elm.Dot().at((0, 0))
        d += elm.SourceV().at((0, 0)).up().length(1.3).label("$u(0^-)/s$", loc="bottom")
        d += elm.Capacitor().at((0, 1.3)).up().length(1.3).label("$1/(sC)$", loc="bottom")
        d += elm.Dot().at((0, 2.6))

    circuit(ax1, series)
    ax1.annotate("", xy=(0.55, 2.72), xytext=(0.55, 3.3),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax1.text(0.68, 3.15, "$I(s)$", fontsize=9.5, color=SECONDARY)
    ax1.text(0.62, 2.42, "$+$", fontsize=11, color=PRIMARY, ha="center")
    ax1.text(0.62, 0.18, "$-$", fontsize=11, color=PRIMARY, ha="center")
    ax1.text(0.95, 1.3, "$U(s)$", fontsize=10, color=PRIMARY)
    ax1.set_xlim(-1.0, 1.8)
    ax1.set_ylim(-0.5, 3.7)
    ax1.set_title("（a）串联模型：$1/(sC)$ 串 $u(0^-)/s$", fontsize=9.5)

    def parallel(d):
        d += elm.Dot().at((0, 2.6))
        d += elm.Capacitor().at((0, 2.6)).down().length(2.6).label("$1/(sC)$", loc="bottom")
        d += elm.Dot().at((0, 0))
        d += elm.Line().at((0, 2.6)).right().length(1.4)
        d += elm.SourceI().at((1.4, 0)).up().length(2.6).label("$Cu(0^-)$", loc="bottom")
        d += elm.Line().at((1.4, 0)).left().length(1.4)

    circuit(ax2, parallel)
    ax2.text(2.72, 2.42, "$+$", fontsize=11, color=PRIMARY, ha="center")
    ax2.text(2.72, 0.18, "$-$", fontsize=11, color=PRIMARY, ha="center")
    ax2.text(2.95, 1.3, "$U(s)$", fontsize=10, color=PRIMARY)
    ax2.set_xlim(-0.9, 3.4)
    ax2.set_ylim(-0.5, 3.4)
    ax2.set_title("（b）并联模型：$1/(sC)$ 并 $Cu(0^-)$", fontsize=9.5)
    return save(fig, "1.29", "laplace-cap-models", output_dir)


def _network_function(output_dir: Path | None) -> Path:
    """网络函数：输入像 E(s) 经 H(s) 得到输出像 R(s)，H(s)=R(s)/E(s)。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=2.6)
    _box(ax, 2.0, 1.7, 2.2, 0.85, "$E(s)$\n输入激励像", edge=ORANGE, face="#FFF4E0", fontsize=9)
    _box(ax, 5.0, 1.7, 2.4, 0.85, "$H(s)$\n网络函数", edge=PRIMARY, fontsize=9.5)
    _box(ax, 8.1, 1.7, 2.4, 0.85, "$R(s)$\n输出响应像", edge=GREEN, face="#E8F5EE", fontsize=9)
    ax.annotate("", xy=(3.75, 1.7), xytext=(3.15, 1.7),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.annotate("", xy=(6.85, 1.7), xytext=(6.25, 1.7),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.text(4.7, 0.55, "$H(s)=\\frac{R(s)}{E(s)}$（零初始条件）；令 $E(s)=1$ 得 $R(s)=H(s)$，"
            "所以 $H(s)$ 就是冲激响应的像", ha="center", fontsize=9, color="#333333")
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0.1, 2.4)
    ax.axis("off")
    ax.set_title("网络函数：零初始条件下，输出像除以输入像", fontsize=10)
    return save(fig, "1.29", "laplace-network-function", output_dir)


def _convolution(output_dir: Path | None) -> Path:
    """卷积定理：时域卷积 e*h 与 s 域相乘 E·H 上下对照。"""
    fig, (ax,) = panel_grid(1, width=10.0, height=3.8)
    _box(ax, 1.4, 2.85, 1.8, 0.8, "$e(t)$\n输入激励", edge=ORANGE, face="#FFF4E0", fontsize=8.8)
    _box(ax, 5.2, 2.85, 2.6, 0.8, "系统 $h(t)$\n冲激响应", edge=PRIMARY, fontsize=8.8)
    _box(ax, 9.2, 2.85, 2.9, 0.8, "$r(t)=e(t)*h(t)$\n$=\\int_0^t e(\\tau)h(t-\\tau)d\\tau$",
         edge=GREEN, face="#E8F5EE", fontsize=8.4)
    ax.text(0.15, 2.85, "时域", ha="left", va="center", fontsize=9.5, color="#333333")
    ax.annotate("", xy=(3.85, 2.85), xytext=(2.35, 2.85),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.annotate("", xy=(7.7, 2.85), xytext=(6.55, 2.85),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))

    _box(ax, 1.4, 1.25, 1.8, 0.8, "$E(s)$\n输入像", edge=ORANGE, face="#FFF4E0", fontsize=8.8)
    _box(ax, 5.2, 1.25, 2.6, 0.8, "系统 $H(s)$\n网络函数", edge=PRIMARY, fontsize=8.8)
    _box(ax, 9.2, 1.25, 2.9, 0.8, "$R(s)=E(s)H(s)$\n两个像函数相乘",
         edge=GREEN, face="#E8F5EE", fontsize=8.8)
    ax.text(0.15, 1.25, "s 域", ha="left", va="center", fontsize=9.5, color="#333333")
    ax.annotate("", xy=(3.85, 1.25), xytext=(2.35, 1.25),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.annotate("", xy=(7.7, 1.25), xytext=(6.55, 1.25),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.annotate("", xy=(0.55, 1.65), xytext=(0.55, 2.45),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax.text(0.75, 2.05, "拉普拉斯变换\n卷积变乘法", fontsize=8.5, color=SECONDARY, va="center")
    ax.set_xlim(0, 10.9)
    ax.set_ylim(0.55, 3.5)
    ax.axis("off")
    ax.set_title("卷积定理：时域里卷积一整个积分，s 域只剩两个函数相乘", fontsize=10)
    return save(fig, "1.29", "laplace-convolution", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _s_plane(output_dir),
        _rc_step(output_dir),
        _definition(output_dir),
        _prop_shift(output_dir),
        _signals_poles(output_dir),
        _inverse_path(output_dir),
        _pfe_branch(output_dir),
        _iv_fv(output_dir),
        _rlc_sdomain(output_dir),
        _rlc_response(output_dir),
        _cap_sdomain(output_dir),
        _network_function(output_dir),
        _convolution(output_dir),
    ]
