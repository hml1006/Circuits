"""1.25 二阶电路暂态：三种阻尼响应与特征根分布。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.25"]


def _responses(output_dir: Path | None):
    plt = setup_matplotlib()
    L, C = 1.0, 0.25
    w0 = 1.0 / np.sqrt(L * C)
    t = np.linspace(0, 6, 800)

    fig, (ax_t, ax_s) = plt.subplots(1, 2, figsize=(10.6, 4.3))

    cases = [
        ("过阻尼 $R=8\\,\\Omega$", 8.0, OKABE_ITO["sky_blue"]),
        ("临界阻尼 $R=4\\,\\Omega$", 4.0, ACCENT),
        ("欠阻尼 $R=0.5\\,\\Omega$", 0.5, SECONDARY),
    ]
    poles = {}
    for label, R, color in cases:
        alpha = R / (2 * L)
        disc = alpha**2 - w0**2
        if disc > 0:
            root = np.sqrt(disc)
            s1, s2 = -alpha + root, -alpha - root
            a1 = -s2 / (s1 - s2)
            a2 = s1 / (s1 - s2)
            u = a1 * np.exp(s1 * t) + a2 * np.exp(s2 * t)
            poles[label] = [s1, s2]
        elif abs(disc) < 1e-12:
            u = (1 + alpha * t) * np.exp(-alpha * t)
            poles[label] = [-alpha, -alpha]
        else:
            wd = np.sqrt(-disc)
            u = np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t))
            poles[label] = [complex(-alpha, wd), complex(-alpha, -wd)]
        ax_t.plot(t, u, color=color, label=label, lw=1.9)

    ax_t.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_t.set_xlim(0, 6)
    ax_t.set_ylim(-0.9, 1.08)
    ax_t.set_xlabel("时间 $t$ (s)")
    ax_t.set_ylabel("电容电压 $u_C$ (V)")
    ax_t.set_title("同一初值下三种阻尼的 $u_C(t)$", fontsize=11)
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper right", frameon=False, fontsize=9)

    ax_s.axhline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax_s.axvline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax_s.set_xlim(-9, 1.2)
    ax_s.set_ylim(-2.4, 2.4)
    ax_s.set_xlabel("实部 $\\sigma$ (s$^{-1}$)")
    ax_s.set_ylabel("虚部 $j\\omega$ (rad/s)")
    ax_s.set_title("特征根在复平面上的位置", fontsize=11)
    ax_s.grid(True, linestyle="--")

    colors = {
        "过阻尼 $R=8\\,\\Omega$": OKABE_ITO["sky_blue"],
        "临界阻尼 $R=4\\,\\Omega$": ACCENT,
        "欠阻尼 $R=0.5\\,\\Omega$": SECONDARY,
    }
    for label, ps in poles.items():
        color = colors[label]
        for p in ps:
            ax_s.plot([p.real], [p.imag], "x", color=color, ms=8, mew=2.2)

    ax_s.annotate("过阻尼", xy=(-0.536, 0), xytext=(-0.4, 1.25),
                  fontsize=9, color=colors["过阻尼 $R=8\\,\\Omega$"])
    ax_s.annotate("临界阻尼", xy=(-2.0, 0), xytext=(-2.3, -1.05),
                  fontsize=9, color=colors["临界阻尼 $R=4\\,\\Omega$"])
    ax_s.annotate("欠阻尼", xy=(-0.25, 1.98), xytext=(0.15, 2.12),
                  fontsize=9, color=colors["欠阻尼 $R=0.5\\,\\Omega$"])

    ax_s.add_patch(Circle((0, 0), 0.12, facecolor="black"))
    ax_s.text(0.18, -0.3, "原点", fontsize=9, color=OKABE_ITO["grey"])
    ax_s.text(-8.4, 1.9, "越靠左：衰减越快", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "1.25", "rlc-damping-poles", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.25）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, save


def _underdamped_example(output_dir: Path | None) -> Path:
    """算一遍：R=2 Ω、L=1 H、C=0.5 F，u_C=10e^{-t}(cos t+sin t)，i=-10e^{-t}sin t。"""
    fig, (ax_u, ax_i) = panel_grid(2, ncols=1, width=7.4, height=2.7, sharex=True)
    t = np.linspace(0, 6, 800)
    u = 10 * np.exp(-t) * (np.cos(t) + np.sin(t))
    env = 10 * np.sqrt(2) * np.exp(-t)
    i = -10 * np.exp(-t) * np.sin(t)

    ax_u.plot(t, u, color=PRIMARY, lw=2.0, label=r"$u_C(t)=10e^{-t}(\cos t+\sin t)$")
    ax_u.plot(t, env, ls="--", color=ORANGE, lw=1.3, label=r"包络 $\pm 10\sqrt{2}\,e^{-t}$")
    ax_u.plot(t, -env, ls="--", color=ORANGE, lw=1.3)
    ax_u.fill_between(t, -env, env, color=ORANGE, alpha=0.07, lw=0)
    ax_u.axhline(0, color=GREY, lw=0.8)
    ax_u.plot([0], [10], "o", color=PRIMARY, ms=5)
    ax_u.annotate(r"$u_C(0^+)=10$ V", xy=(0, 10), xytext=(0.35, 12.4), fontsize=9, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    t_zero = 3 * np.pi / 4
    ax_u.plot([t_zero], [0], "o", color=GREEN, ms=5)
    ax_u.annotate(r"$t=3\pi/4\approx 2.36$ s 过零", xy=(t_zero, 0), xytext=(2.75, 6.2), fontsize=9,
                  color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax_u.set_xlim(0, 6)
    ax_u.set_ylim(-15.5, 16.0)
    ax_u.set_ylabel("电容电压 $u_C$ (V)")
    ax_u.grid(True, ls="--")
    ax_u.legend(loc="upper right", frameon=False, fontsize=9)
    ax_u.set_title("欠阻尼零输入响应：一边振荡，一边按指数包络衰减", fontsize=10)

    ax_i.plot(t, i, color=SECONDARY, lw=2.0, label=r"$i(t)=-10e^{-t}\sin t$")
    ax_i.axhline(0, color=GREY, lw=0.8)
    t_peak = np.pi / 4
    i_peak = -10 * np.exp(-t_peak) * np.sin(t_peak)
    ax_i.plot([t_peak], [i_peak], "o", color=SECONDARY, ms=5)
    ax_i.annotate(r"$t=\pi/4\approx 0.79$ s，$i\approx -3.22$ A", xy=(t_peak, i_peak),
                  xytext=(1.4, -3.85), fontsize=9, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_i.set_xlim(0, 6)
    ax_i.set_ylim(-4.2, 1.0)
    ax_i.set_xlabel("时间 $t$ (s)")
    ax_i.set_ylabel("电流 $i$ (A)")
    ax_i.grid(True, ls="--")
    ax_i.legend(loc="upper right", frameon=False, fontsize=9)
    return save(fig, "1.25", "rlc-underdamped-example", output_dir)


def _full_response(output_dir: Path | None) -> Path:
    """全响应：L=1 H、C=0.25 F、U_s=1 V，R=8/4/0.5 Ω 对应过/临界/欠阻尼。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    L, C = 1.0, 0.25
    w0 = 1.0 / np.sqrt(L * C)
    Us = 1.0
    t = np.linspace(0, 8, 800)
    cases = [
        ("过阻尼 $R=8\\,\\Omega$", 8.0, SKY),
        ("临界阻尼 $R=4\\,\\Omega$", 4.0, GREEN),
        ("欠阻尼 $R=0.5\\,\\Omega$", 0.5, SECONDARY),
    ]
    peak = None
    for label, R, color in cases:
        alpha = R / (2 * L)
        disc = alpha**2 - w0**2
        if disc > 1e-12:
            root = np.sqrt(disc)
            s1, s2 = -alpha + root, -alpha - root
            u = Us + (s2 * np.exp(s1 * t) - s1 * np.exp(s2 * t)) * Us / (s1 - s2)
        elif abs(disc) <= 1e-12:
            u = Us - (1 + alpha * t) * np.exp(-alpha * t) * Us
        else:
            wd = np.sqrt(-disc)
            u = Us - np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t)) * Us
            if peak is None:
                tp = np.pi / wd
                peak = (tp, Us * (1 + np.exp(-alpha * tp)))
                ax.plot([tp], [peak[1]], "o", color=color, ms=6)
        ax.plot(t, u, color=color, lw=1.9, label=label)
    ax.axhline(Us, color=GREY, ls="--", lw=1.1)
    ax.text(0.15, Us + 0.07, "稳态线 $U_s$", ha="left", fontsize=9, color="#555555")
    if peak is not None:
        tp, up = peak
        ax.annotate("", xy=(tp, Us), xytext=(tp, up),
                    arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
        ax.text(tp + 0.15, (Us + up) / 2, "超调 %.0f%%" % ((up / Us - 1) * 100),
                fontsize=9, color=SECONDARY, va="center")
        ax.text(tp + 0.15, up + 0.12, "第一个峰值 $t$=%.2f s" % tp, fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1.95)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("电容电压 $u_C$ (V)")
    ax.set_title("直流激励 $U_s=1$ V、初始储能为零时的三种全响应", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    return save(fig, "1.25", "rlc-full-response", output_dir)


def _energy_frames(output_dir: Path | None) -> Path:
    """能量交换四帧：L=1 H、C=1 F、R=0.2 Ω（alpha=0.1），初始 U0=10 V。"""
    plt = setup_matplotlib()
    L, C, R = 1.0, 1.0, 0.2
    U0 = 10.0
    alpha = R / (2 * L)
    w0 = 1.0 / np.sqrt(L * C)
    wd = np.sqrt(w0**2 - alpha**2)
    E0 = 0.5 * C * U0**2

    def energies(t):
        u = U0 * np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t))
        i = C * U0 * np.exp(-alpha * t) * (-(w0**2) / wd) * np.sin(wd * t)
        ec = 0.5 * C * u**2
        el = 0.5 * L * i**2
        er = np.maximum(E0 - ec - el, 0.0)
        return u, i, ec, el, er

    fig = plt.figure(figsize=(10.6, 5.4))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.25, 1.0])
    ax_t = fig.add_subplot(gs[0, :])
    bars = [fig.add_subplot(gs[1, k]) for k in range(4)]

    tt = np.linspace(0, 21, 1400)
    u, i, _, _, _ = energies(tt)
    ax_t.plot(tt, u, color=PRIMARY, lw=1.7, label="电容电压 $u_C$ (V)")
    ax_t.plot(tt, i, color=ORANGE, lw=1.5, ls="--", label="电流 $i$ (A)")
    ax_t.axhline(0, color=GREY, lw=0.8)
    frames = [
        (0.0, "1) 能量全在电容"),
        (np.pi / (2 * wd), "2) 转到电感"),
        (np.pi / wd, "3) 回到电容，少一截"),
        (20.0, "4) 被电阻耗尽"),
    ]
    for k, (tk, name) in enumerate(frames):
        ax_t.axvline(tk, color=GREY, ls=":", lw=1.0)
        ax_t.text(tk + 0.3, 11.2, "%d" % (k + 1), fontsize=10, color="#333333", ha="center")
        uk, ik, eck, elk, erk = energies(tk)
        ax_t.plot([tk], [uk], "o", color=PRIMARY, ms=4)
        ax_t.plot([tk], [ik], "o", color=ORANGE, ms=4)
        ax = bars[k]
        vals = [eck / E0, elk / E0, erk / E0]
        colors = [PRIMARY, ORANGE, GREY]
        names = ["电容", "电感", "电阻耗散"]
        bottom = 0.0
        for v, c, nm in zip(vals, colors, names):
            ax.bar([0], [v], bottom=bottom, width=0.62, color=c, edgecolor="white", lw=0.8)
            if v > 0.12:
                ax.text(0, bottom + v / 2, "%s %.0f%%" % (nm, v * 100), ha="center", va="center",
                        fontsize=8.5, color="white")
            bottom += v
        ax.set_xlim(-0.65, 0.65)
        ax.set_ylim(0, 1.02)
        ax.set_xticks([])
        ax.set_yticks([0, 0.5, 1.0])
        ax.set_yticklabels(["0", "50%", "100%"])
        if k == 0:
            ax.set_ylabel("占初始能量比例")
        ax.set_title("%s\n$t$=%.2f s" % (name, tk), fontsize=8.5)
        ax.grid(True, axis="y", ls=":")
    ax_t.set_xlim(0, 21)
    ax_t.set_ylim(-11.5, 12.5)
    ax_t.set_xlabel("时间 $t$ (s)")
    ax_t.set_ylabel("电压 (V) / 电流 (A)")
    ax_t.set_title("轻阻尼 RLC（$L$=1 H、$C$=1 F、$R$=0.2 $\\Omega$）：能量在电容与电感间来回，同时被电阻慢慢耗掉",
                   fontsize=10)
    ax_t.legend(loc="lower right", frameon=False, fontsize=9)
    ax_t.grid(True, ls="--")
    return save(fig, "1.25", "rlc-energy-exchange", output_dir)


def _series_parallel_dual(output_dir: Path | None) -> Path:
    """串联与并联对偶：电路、变量、方程与衰减系数的对应。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.6, 5.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.15])
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    def series(d):
        d += elm.Capacitor().up().label("$C$", loc="left")
        d += elm.Resistor().right().label("$R$", loc="top")
        d += elm.Inductor().down().label("$L$", loc="right")
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    def parallel(d):
        d += elm.Resistor().at((0, 0)).up().length(2.0).label("$R$", loc="left")
        d += elm.Line().right().length(1.5)
        d += elm.Inductor().down().length(2.0).label("$L$", loc="right")
        d += elm.Line().right().length(1.5)
        d += elm.Capacitor().up().length(2.0).label("$C$", loc="right")
        d += elm.Line().left().length(3.0)

    circuit(ax1, series)
    ax1.set_title("串联：以电容电压 $u_C$ 为变量", fontsize=10)
    circuit(ax2, parallel)
    ax2.set_title("并联：以电感电流 $i_L$ 为变量", fontsize=10)

    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 3.35)
    ax3.axis("off")
    rows = [
        (2.45, "变量：$u_C$", "变量：$i_L$", "$u_C \\leftrightarrow i_L$"),
        (1.50, "方程：$LC\\frac{d^2u_C}{dt^2}+RC\\frac{du_C}{dt}+u_C=0$",
               "方程：$LC\\frac{d^2i_L}{dt^2}+\\frac{L}{R}\\frac{di_L}{dt}+i_L=0$",
               "$R \\leftrightarrow 1/R$"),
        (0.55, "衰减系数：$\\alpha=\\frac{R}{2L}$", "衰减系数：$\\alpha_p=\\frac{1}{2RC}$",
               "$\\alpha \\leftrightarrow \\alpha_p$"),
    ]
    for y, left, right, mid in rows:
        ax3.text(0.1, y, left, fontsize=10, va="center", color=PRIMARY)
        ax3.text(5.6, y, right, fontsize=10, va="center", color=SECONDARY)
        arrow(ax3, (3.65, y), (5.35, y), text=mid, color="#333333", lw=1.1, style="<->",
              text_offset=(0, 0.22), fontsize=9)
    ax3.text(0.1, 3.3, "对偶替换：串联的电压换成并联的电流、电阻换成电导，结论可以照搬",
             fontsize=10, color="#333333", va="top")
    return save(fig, "1.25", "rlc-series-parallel-dual", output_dir)


def _r_sweep(output_dir: Path | None) -> Path:
    """固定 L=1 H、C=0.25 F（临界 R=4 Ω），R 由 8 Ω 减到 0.5 Ω 的零输入响应族。"""
    fig, (ax,) = panel_grid(1, width=8.0, height=4.3)
    L, C = 1.0, 0.25
    w0 = 1.0 / np.sqrt(L * C)
    t = np.linspace(0, 6, 800)
    colors = [SKY, "#7FB3D5", GREEN, "#5DAE8B", PRIMARY, "#3D7FB0", SECONDARY]
    Rs = [8.0, 6.0, 4.0, 3.0, 2.0, 1.0, 0.5]
    for R, color in zip(Rs, colors):
        alpha = R / (2 * L)
        disc = alpha**2 - w0**2
        if disc > 1e-12:
            root = np.sqrt(disc)
            s1, s2 = -alpha + root, -alpha - root
            u = (-s2 * np.exp(s1 * t) + s1 * np.exp(s2 * t)) / (s1 - s2)
        elif abs(disc) <= 1e-12:
            u = (1 + alpha * t) * np.exp(-alpha * t)
        else:
            wd = np.sqrt(-disc)
            u = np.exp(-alpha * t) * (np.cos(wd * t) + alpha / wd * np.sin(wd * t))
        if R == 4.0:
            ax.plot(t, u, color=color, lw=2.8, label="$R=4\\,\\Omega$ 临界阻尼（分界）", zorder=4)
        elif R == 8.0:
            ax.plot(t, u, color=color, lw=1.7, label="$R=8\\,\\Omega$ 过阻尼（单调）")
        elif R == 0.5:
            ax.plot(t, u, color=color, lw=1.7, label="$R=0.5\\,\\Omega$ 欠阻尼（振荡）")
        else:
            ax.plot(t, u, color=color, lw=1.3, alpha=0.85)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.text(0.08, 1.02, "$R$ 由大到小：8 $\\to$ 0.5 $\\Omega$", fontsize=9, color="#333333")
    ax.annotate("临界：不振荡，也最快落到零", xy=(1.45, 0.225), xytext=(2.45, 0.48), fontsize=9,
                color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(3.35, -0.78, "细线：$R$=6、3、2、1 $\\Omega$ 依次过渡", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 6)
    ax.set_ylim(-0.9, 1.12)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("电容电压 $u_C$ (V)")
    ax.set_title("同一初值下减小 $R$：从单调衰减变为衰减振荡（临界 $R=4\\,\\Omega$）", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    return save(fig, "1.25", "rlc-r-sweep", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _responses(output_dir),
        _underdamped_example(output_dir),
        _full_response(output_dir),
        _energy_frames(output_dir),
        _series_parallel_dual(output_dir),
        _r_sweep(output_dir),
    ]
