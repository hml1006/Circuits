"""5.29 校正与综合：超前/滞后校正前后的 Bode 形态。"""

from pathlib import Path

import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.29"]


def _bode(ax_mag, ax_phase, w, H, color, label, ls="-", lw=2.0):
    mag = 20 * np.log10(np.abs(H))
    phase = np.degrees(np.unwrap(np.angle(H)))
    ax_mag.semilogx(w, mag, color=color, lw=lw, linestyle=ls, label=label)
    ax_phase.semilogx(w, phase, color=color, lw=lw, linestyle=ls)
    return mag, phase


def _plain_log(*axes):
    for ax in axes:
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())


def _lead_compare(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    w = np.logspace(-2, 2, 4000)
    s = 1j * w

    G0 = 2.0 / (s * (s + 1.0))
    Gc = (1 + 2 * s) / (1 + 0.5 * s)          # 零点 0.5，极点 2
    G1 = G0 * Gc

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.8), sharex=True)
    m0, p0 = _bode(ax1, ax2, w, G0, OKABE_ITO["grey"], "校正前 $G_0$", "--", 1.8)
    m1, p1 = _bode(ax1, ax2, w, G1, PRIMARY, "超前校正后 $G_cG_0$")

    i0 = int(np.argmin(np.abs(m0)))
    i1 = int(np.argmin(np.abs(m1)))
    pm0 = 180 + p0[i0]
    pm1 = 180 + p1[i1]

    ax1.axhline(0, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax1.plot(w[i0], 0, "o", color=OKABE_ITO["grey"], ms=6)
    ax1.plot(w[i1], 0, "o", color=PRIMARY, ms=6)
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_title("超前校正：零点先把相位顶起来，穿越频率略右移")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)
    ax1.legend(loc="lower left", frameon=False)

    ax2.axhline(-180, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax2.annotate("", xy=(w[i1], -180), xytext=(w[i1], p1[i1]),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax2.text(0.012, -112, "PM：$%.0f^\\circ\\rightarrow%.0f^\\circ$" % (pm0, pm1),
             fontsize=10, color=SECONDARY)
    ax2.set_ylabel("相位 (°)")
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)
    _plain_log(ax1, ax2)
    fig.tight_layout()

    return save_svg(fig, "5.29", "lead-bode-before-after", output_dir)


def _lead_lag_shape(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    w = np.logspace(-2, 2, 4000)
    s = 1j * w

    lead = (1 + 2 * s) / (1 + 0.5 * s)        # α=4
    lag = (1 + 5 * s) / (1 + 25 * s)          # 高频衰减 1/5

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True)
    ml, pl = _bode(ax1, ax2, w, lead, SECONDARY, "超前网络：相位抬升")
    mg, pg = _bode(ax1, ax2, w, lag, PRIMARY, "滞后网络：低频增益不变、高频压低")

    ax1.axhline(0, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax1.axhline(-20 * np.log10(5), color=OKABE_ITO["grey"], lw=0.9, linestyle=":")
    ax1.text(2.0, -20 * np.log10(5) + 1.5, "滞后高频衰减 $-14$ dB", fontsize=9,
             color=PRIMARY)
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_title("两类校正网络的形态：超前补相位，滞后压高频幅值")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)
    ax1.legend(loc="upper left", frameon=False)

    ax2.axhline(0, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax2.set_ylabel("相位 (°)")
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)
    _plain_log(ax1, ax2)
    fig.tight_layout()

    return save_svg(fig, "5.29", "lead-lag-shape", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.29）：校正网络、三种校正位置、整定曲线与设计流程
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, point, pole_zero, save


def _blk(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=9.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, zorder=4)


def _arw(ax, p0, p1, color="#333333", lw=1.4):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=color,
                                 linewidth=lw, zorder=2))


def _sumj(ax, x, y, sign_top="+", sign_bottom="-"):
    ax.add_patch(Circle((x, y), 0.22, facecolor="white", edgecolor=PRIMARY, linewidth=1.3, zorder=4))
    ax.text(x, y, "Σ", ha="center", va="center", fontsize=10, zorder=5)
    ax.text(x - 0.34, y + 0.26, sign_top, fontsize=10, color=PRIMARY)
    ax.text(x - 0.34, y - 0.38, sign_bottom, fontsize=10, color=SECONDARY)


def _sim_step(num, den, t, dt=0.001, r=1.0):
    """可控标准型 + RK4 仿真单位阶跃响应（num/den 均按 s 的降幂排列）。"""
    num = np.asarray(num, float)
    den = np.asarray(den, float)
    a0 = den[0]
    den = den / a0
    n = len(den) - 1
    A = np.zeros((n, n))
    B = np.zeros(n)
    for i in range(n - 1):
        A[i, i + 1] = 1.0
    A[-1, :] = -den[:0:-1]
    B[-1] = 1.0
    m = len(num)
    C = np.concatenate([np.zeros(n - m), num / a0])[::-1]
    x = np.zeros(n)
    out = np.zeros(len(t))

    def f(xv):
        return A @ xv + B * r

    for i in range(len(t)):
        out[i] = C @ x
        k1 = f(x)
        k2 = f(x + dt / 2 * k1)
        k3 = f(x + dt / 2 * k2)
        k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return out


def _corr_topology(output_dir: Path | None = None) -> Path:
    """三种校正位置：串联（前向）、并联（局部反馈）、前馈（从参考直接前馈）。"""
    fig, axes = panel_grid(3, width=4.0, height=3.1)
    for ax in axes:
        ax.set_xlim(0, 7.0)
        ax.set_ylim(0, 4.8)
        ax.axis("off")

    # (a) 串联校正
    ax = axes[0]
    ax.text(0.15, 3.0, "参考 $r$", fontsize=9, va="center")
    _arw(ax, (0.9, 3.0), (1.45, 3.0))
    _sumj(ax, 1.65, 3.0)
    _arw(ax, (1.87, 3.0), (2.3, 3.0))
    _blk(ax, 2.3, 2.55, 1.5, 0.9, "校正\n$G_c(s)$", fc="#FFF4E0", ec=ORANGE)
    _arw(ax, (3.8, 3.0), (4.25, 3.0))
    _blk(ax, 4.25, 2.55, 1.5, 0.9, "被控对象\n$G(s)$")
    _arw(ax, (5.75, 3.0), (6.55, 3.0))
    ax.text(6.6, 3.0, "$y$", fontsize=9.5, va="center")
    ax.plot([6.1, 6.1, 1.65], [3.0, 1.15, 1.15], color=ACCENT, lw=1.3)
    _arw(ax, (1.65, 1.15), (1.65, 2.74), color=ACCENT)
    ax.text(3.9, 1.32, "反馈", fontsize=8.5, color=ACCENT)
    ax.set_title("串联校正：$G_c$ 串在前向通路", fontsize=10)
    ax.text(3.5, 0.35, "最常用：直接改变开环零极点", ha="center", fontsize=8.5, color="#555555")

    # (b) 并联（反馈）校正
    ax = axes[1]
    ax.text(0.15, 3.0, "参考 $r$", fontsize=9, va="center")
    _arw(ax, (0.9, 3.0), (1.45, 3.0))
    _sumj(ax, 1.65, 3.0)
    _arw(ax, (1.87, 3.0), (2.3, 3.0))
    _blk(ax, 2.3, 2.55, 1.5, 0.9, "被控对象\n$G(s)$")
    _arw(ax, (3.8, 3.0), (6.55, 3.0))
    ax.text(6.6, 3.0, "$y$", fontsize=9.5, va="center")
    ax.plot([6.1, 6.1], [3.0, 1.15], color=ACCENT, lw=1.3)
    ax.plot([6.1, 3.65], [1.15, 1.15], color=ACCENT, lw=1.3)
    _blk(ax, 2.0, 0.78, 1.65, 0.74, "校正\n$G_c(s)$", fc="#FFF4E0", ec=ORANGE, fs=9)
    ax.plot([2.0, 1.65], [1.15, 1.15], color=ACCENT, lw=1.3)
    _arw(ax, (1.65, 1.15), (1.65, 2.74), color=ACCENT)
    ax.text(4.3, 1.32, "局部反馈", fontsize=8.5, color=ACCENT)
    ax.set_title("并联（反馈）校正：$G_c$ 在局部反馈通路", fontsize=10)
    ax.text(3.5, 0.35, "用局部反馈改掉内环特性", ha="center", fontsize=8.5, color="#555555")

    # (c) 前馈校正
    ax = axes[2]
    ax.text(0.05, 2.0, "参考 $r$", fontsize=9, va="center")
    _arw(ax, (0.6, 2.0), (1.15, 2.0))
    _sumj(ax, 1.35, 2.0, "+", "+")
    _arw(ax, (1.57, 2.0), (2.2, 2.0))
    _sumj(ax, 2.4, 2.0, "+", "+")
    _arw(ax, (2.62, 2.0), (3.55, 2.0))
    _blk(ax, 3.55, 1.55, 1.55, 0.9, "被控对象\n$G(s)$")
    _arw(ax, (5.1, 2.0), (6.5, 2.0))
    ax.text(6.55, 2.0, "$y$", fontsize=9.5, va="center")
    ax.plot([6.0, 6.0, 1.35], [2.0, 0.7, 0.7], color=ACCENT, lw=1.3)
    _arw(ax, (1.35, 0.7), (1.35, 1.74), color=ACCENT)
    ax.text(3.7, 0.86, "反馈", fontsize=8.5, color=ACCENT)
    _arw(ax, (0.75, 2.0), (0.75, 3.85), color=ORANGE)
    _arw(ax, (0.75, 3.85), (1.15, 3.85), color=ORANGE)
    _blk(ax, 1.15, 3.4, 1.65, 0.9, "前馈\n$G_c(s)$", fc="#FFF4E0", ec=ORANGE)
    ax.plot([2.8, 3.15], [3.85, 3.85], color=ORANGE, lw=1.3)
    ax.plot([3.15, 3.15], [3.85, 2.0], color=ORANGE, lw=1.3)
    _arw(ax, (3.15, 2.0), (2.68, 2.0), color=ORANGE)
    ax.set_title("前馈校正：$G_c$ 从参考直接前馈", fontsize=10)
    ax.text(3.5, 0.35, "参考一变就提前给动作，跟踪更快", ha="center", fontsize=8.5, color="#555555")

    return save(fig, "5.29", "corr-topology", output_dir)


def _lead_net(output_dir: Path | None = None) -> Path:
    """无源超前网络：RC 电路 + 零极点 + Bode（α=4, T=0.5 s, ω_m=1 rad/s, φ_m=36.9°）。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.3)
    ax_c, ax_z, ax_m, ax_p = axes

    def lead_rc(d):
        d += elm.Dot(open=True).label("$u_i$", loc="left")
        d += elm.Line().right().length(0.5)
        a = d.here
        d += elm.Dot()
        d += elm.Resistor().right().length(1.8).label("$R_1$=300 kΩ", loc="top")
        b = d.here
        d += elm.Dot()
        d += elm.Line().at(a).down().length(0.9)
        d += elm.Capacitor().right().length(1.8).label("$C$=6.67 μF", loc="bottom")
        d += elm.Line().up().length(0.9)
        d += elm.Line().right().length(0.6)
        n = d.here
        d += elm.Dot()
        d += elm.Resistor().down().length(1.4).label("$R_2$=100 kΩ", loc="bottom")
        d += elm.Ground()
        d += elm.Line().at(n).right().length(0.8)
        d += elm.Dot(open=True).label("$u_o$", loc="right")

    circuit(ax_c, lead_rc, fontsize=9)
    ax_c.set_title("无源超前网络：$R_1$ 与 $C$ 并联作上臂", fontsize=9.5)

    pole_zero(ax_z, zeros=[-0.5], poles=[-2.0], xlim=(-2.9, 0.5), ylim=(-1.15, 1.15),
              labels=[((-0.5, 0.14), "零点 -0.5"), ((-2.0, 0.14), "极点 -2")],
              title="零极点：零点在低频侧、极点在更高频")
    ax_z.text(-2.75, -0.85,
              "$\\alpha=4$，$T=0.5$ s\n零点 $-1/(\\alpha T)=-0.5$ rad/s\n极点 $-1/T=-2$ rad/s\n低频衰减 $1/\\alpha$（-12 dB）",
              fontsize=8, color="#333333")
    ax_z.tick_params(labelsize=8)

    w = np.logspace(-1, 2, 1200)
    s = 1j * w
    G = 0.25 * (1 + 2 * s) / (1 + 0.5 * s)
    mag = 20 * np.log10(np.abs(G))
    phase = np.degrees(np.angle(G))
    ax_m.semilogx(w, mag, color=PRIMARY, lw=1.8)
    ax_m.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_m.axhline(-12.04, color=GREY, lw=0.8, ls=":")
    ax_m.axvline(1.0, color=ORANGE, ls="--", lw=1.0)
    ax_m.text(1.15, 4.0, "$\\omega_m$=1 rad/s", color=ORANGE, fontsize=8.5)
    ax_m.text(0.11, -16.0, "低频 $1/\\alpha$：-12 dB", color="#555555", fontsize=8.5)
    ax_m.text(12, -4.5, "高频回到 0 dB", color=PRIMARY, fontsize=8.5, ha="center")
    ax_m.set_ylim(-18, 8)
    ax_m.set_ylabel("幅值 (dB)", fontsize=9)
    ax_m.set_title("幅频：低频衰减 $\\alpha$ 倍，高频还原", fontsize=9.5)
    ax_m.grid(True, which="both", ls="--", alpha=0.55)

    ax_p.semilogx(w, phase, color=SECONDARY, lw=1.8)
    ax_p.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_p.axvline(1.0, color=ORANGE, ls="--", lw=1.0)
    ax_p.plot([1.0], [np.degrees(np.arctan(2.0) - np.arctan(0.5))], "o", color=ORANGE, ms=5)
    ax_p.annotate("$\\varphi_m=\\arcsin\\frac{\\alpha-1}{\\alpha+1}=36.9^\\circ$",
                  xy=(1.0, 36.9), xytext=(3.0, 25.0), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_p.set_ylim(-5, 50)
    ax_p.set_ylabel("相位 (°)", fontsize=9)
    ax_p.set_xlabel("频率 $\\omega$ (rad/s)", fontsize=9)
    ax_p.set_title("相频：在 $\\omega_m$ 处垫出最大超前角", fontsize=9.5)
    ax_p.grid(True, which="both", ls="--", alpha=0.55)
    for ax in (ax_m, ax_p):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(labelsize=8)

    return save(fig, "5.29", "lead-net", output_dir)


def _lag_net(output_dir: Path | None = None) -> Path:
    """无源滞后网络：RC 电路 + 零极点 + Bode（β=5：零 -0.2、极 -0.04 rad/s，高频 -14 dB）。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.3)
    ax_c, ax_z, ax_m, ax_p = axes

    def lag_rc(d):
        d += elm.Dot(open=True).label("$u_i$", loc="left")
        d += elm.Line().right().length(0.5)
        d += elm.Resistor().right().length(1.8).label("$R_1$=4 MΩ", loc="top")
        n = d.here
        d += elm.Dot()
        d += elm.Resistor().down().length(1.1).label("$R_2$=1 MΩ", loc="bottom")
        d += elm.Capacitor().down().length(0.9).label("$C$=5 μF", loc="bottom")
        d += elm.Ground()
        d += elm.Line().at(n).right().length(0.8)
        d += elm.Dot(open=True).label("$u_o$", loc="right")

    circuit(ax_c, lag_rc, fontsize=9)
    ax_c.set_title("无源滞后网络：$R_1$ 串联，$R_2$ 与 $C$ 串联接地", fontsize=9.5)

    pole_zero(ax_z, zeros=[-0.2], poles=[-0.04], xlim=(-0.55, 0.35), ylim=(-0.42, 0.42),
              title="零极点：极点在低频侧、零点在更高频")
    ax_z.text(-0.2, 0.14, "零点 -0.2", ha="center", fontsize=8.5)
    ax_z.text(-0.02, -0.17, "极点 -0.04", ha="left", fontsize=8.5)
    ax_z.text(-0.53, -0.39,
              "$\\beta=5$：高频增益 $1/\\beta=0.2$（-14 dB）",
              fontsize=7.5, color="#333333")
    ax_z.tick_params(labelsize=8)

    w = np.logspace(-2.5, 1.5, 1200)
    s = 1j * w
    G = (1 + 5 * s) / (1 + 25 * s)
    mag = 20 * np.log10(np.abs(G))
    phase = np.degrees(np.angle(G))
    ax_m.semilogx(w, mag, color=PRIMARY, lw=1.8)
    ax_m.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_m.axhline(-13.98, color=GREY, lw=0.8, ls=":")
    ax_m.axvline(0.04, color=GREY, ls=":", lw=0.9)
    ax_m.axvline(0.2, color=GREY, ls=":", lw=0.9)
    ax_m.text(0.035, 2.2, "极点 -0.04", fontsize=8, color="#555555", ha="right")
    ax_m.text(0.23, 2.2, "零点 -0.2", fontsize=8, color="#555555", ha="left")
    ax_m.text(1.5, -7.5, "高频 $1/\\beta=1/5$：-14 dB", fontsize=8.5, color=PRIMARY)
    ax_m.set_ylim(-18, 5)
    ax_m.set_ylabel("幅值 (dB)", fontsize=9)
    ax_m.set_title("幅频：低频保持 0 dB，高频压低 14 dB", fontsize=9.5)
    ax_m.grid(True, which="both", ls="--", alpha=0.55)

    ax_p.semilogx(w, phase, color=SECONDARY, lw=1.8)
    ax_p.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_p.axhline(-41.8, color=GREY, lw=0.8, ls=":")
    ax_p.text(0.0015, -47.0, "滞后峰约 -42°（0.09 rad/s）", fontsize=8, color="#555555")
    ax_p.text(0.12, 4.5, "零极点放低频，让这段远离穿越频率", fontsize=8, color=ORANGE)
    ax_p.set_ylim(-50, 10)
    ax_p.set_ylabel("相位 (°)", fontsize=9)
    ax_p.set_xlabel("频率 $\\omega$ (rad/s)", fontsize=9)
    ax_p.set_title("相频：滞后集中在低频段，不碰穿越处", fontsize=9.5)
    ax_p.grid(True, which="both", ls="--", alpha=0.55)
    for ax in (ax_m, ax_p):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(labelsize=8)

    return save(fig, "5.29", "lag-net", output_dir)


def _lag_example(output_dir: Path | None = None) -> Path:
    """算一遍：G0=10/(s+1)，增益 x5 并加滞后网络，稳态误差 9.1% -> 2.0%。"""
    fig, axes = panel_grid(3, width=4.0, height=3.4)
    ax_t, ax_m, ax_p = axes

    t = np.linspace(0, 1.0, 1001)
    y0 = 10 / 11 * (1 - np.exp(-11 * t))
    y1 = _sim_step([25, 50], [2.5, 28.5, 51], t, dt=0.001)
    ax_t.plot(t, y0, color=GREY, lw=1.7, ls="--", label="原系统：$10/(s+1)$")
    ax_t.plot(t, y1, color=PRIMARY, lw=1.8, label="增益 x5 + 滞后网络")
    ax_t.axhline(10 / 11, color=GREY, lw=0.8, ls=":")
    ax_t.axhline(50 / 51, color=PRIMARY, lw=0.8, ls=":")
    ax_t.text(0.99, 10 / 11 - 0.10, "0.909（误差 9.1%）", ha="right", fontsize=8.5, color="#555555")
    ax_t.text(0.99, 50 / 51 + 0.075, "0.980（误差 2.0%）", ha="right", fontsize=8.5, color=PRIMARY)
    ax_t.set_xlim(0, 1.0)
    ax_t.set_ylim(0, 1.12)
    ax_t.set_xlabel("时间 (s)", fontsize=9)
    ax_t.set_ylabel("闭环输出 $y$", fontsize=9)
    ax_t.set_title("闭环阶跃响应：误差 9.1% -> 2.0%", fontsize=9.5)
    ax_t.grid(True, ls="--", alpha=0.6)
    ax_t.legend(frameon=False, fontsize=7.5, loc="lower right")
    ax_t.tick_params(labelsize=8)

    w = np.logspace(-1, 3, 1500)
    s = 1j * w
    G0 = 10 / (s + 1)
    L1 = 50 * (1 + 0.5 * s) / ((s + 1) * (1 + 2.5 * s))
    m0 = 20 * np.log10(np.abs(G0))
    m1 = 20 * np.log10(np.abs(L1))
    p0 = np.degrees(np.angle(G0))
    p1 = np.degrees(np.unwrap(np.angle(L1)))
    ax_m.semilogx(w, m0, color=GREY, lw=1.7, ls="--", label="原开环 $10/(s+1)$")
    ax_m.semilogx(w, m1, color=PRIMARY, lw=1.8, label="补偿后开环")
    ax_m.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_m.annotate("", xy=(0.15, 20), xytext=(0.15, 34), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax_m.text(0.18, 27, "+14 dB（x5）", color=SECONDARY, fontsize=8.5)
    ax_m.text(1.6, 6, "高频段重合，穿越仍约 10 rad/s", fontsize=8, color="#555555")
    ax_m.set_ylim(-5, 45)
    ax_m.set_ylabel("幅值 (dB)", fontsize=9)
    ax_m.set_title("开环幅频：低频抬高 14 dB，高频不变", fontsize=9.5)
    ax_m.grid(True, which="both", ls="--", alpha=0.55)
    ax_m.legend(frameon=False, fontsize=7.5, loc="lower left")

    ax_p.semilogx(w, p0, color=GREY, lw=1.7, ls="--")
    ax_p.semilogx(w, p1, color=PRIMARY, lw=1.8)
    ax_p.axhline(-180, color=GREY, lw=0.8, ls="--")
    ax_p.text(0.12, -150, "PM：96° -> 87°（仍充足）", fontsize=8.5, color=PRIMARY)
    ax_p.set_ylim(-190, 10)
    ax_p.set_ylabel("相位 (°)", fontsize=9)
    ax_p.set_xlabel("频率 $\\omega$ (rad/s)", fontsize=9)
    ax_p.set_title("开环相频：滞后网络少吃掉一点裕度", fontsize=9.5)
    ax_p.grid(True, which="both", ls="--", alpha=0.55)
    for ax in (ax_m, ax_p):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(labelsize=8)

    return save(fig, "5.29", "lag-example", output_dir)


def _pid_effects(output_dir: Path | None = None) -> Path:
    """同一对象 1/[(s+1)(0.5s+1)] 分别用 P / PI / PD / PID 的阶跃响应（Kp=3）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=3.0)
    t = np.linspace(0, 10, 2001)
    G_den = [1, 3, 2]
    cases = [
        ("P", "P：$K_p$=3", [3], [1], "有稳态误差 25%\n超调约 14%"),
        ("PI", "PI：$K_p$=3，$K_i$=3", [3, 3], [1, 0], "稳态误差 0\n超调约 25%（变大）"),
        ("PD", "PD：$K_p$=3，$K_d$=1", [1, 3], [1], "稳态误差仍 25%\n超调约 1%（阻尼大）"),
        ("PID", "PID：$K_p$=3，$K_i$=3，$K_d$=1", [1, 3, 3], [1, 0], "稳态误差 0\n超调约 6%（兼顾）"),
    ]
    for ax, (name, title, cnum, cden, note) in zip(axes, cases):
        ln = np.polymul([2], cnum)
        ld = np.polymul(cden, G_den)
        y = _sim_step(ln, np.polyadd(ld, ln), t, dt=0.005)
        ax.plot(t, y, color=PRIMARY, lw=1.8, label="输出 $y$")
        ax.axhline(1.0, color=GREY, ls="--", lw=0.9, label="目标 1.0")
        ax.axhline(y[-1], color=SECONDARY, ls=":", lw=0.9)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 1.42)
        ax.set_xlabel("时间 (s)", fontsize=9)
        ax.set_ylabel("输出 $y$", fontsize=9)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--", alpha=0.6)
        ax.text(0.97, 0.06, note, transform=ax.transAxes, ha="right", va="bottom",
                fontsize=8, color="#333333",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF4E0", edgecolor=ORANGE, lw=0.7))
        ax.tick_params(labelsize=8)
        if name == "P":
            ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    fig.suptitle("同一对象 $1/[(s+1)(0.5s+1)]$ 的阶跃响应：P / PI / PD / PID", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    return save(fig, "5.29", "pid-effects", output_dir)


def _zn_tuning(output_dir: Path | None = None) -> Path:
    """Ziegler-Nichols：开环反应曲线读 L、T、K；临界比例法读 K_u、T_u。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4)

    # 方法一：一阶加纯迟延对象 K=1, L=1 s, T=4 s
    K, L, T = 1.0, 1.0, 4.0
    t = np.linspace(0, 12, 600)
    y = np.where(t > L, K * (1 - np.exp(-(t - L) / T)), 0.0)
    ax1.plot(t, y, color=PRIMARY, lw=1.9, label="阶跃反应曲线")
    ax1.plot([L, L + T], [0, K], ls="--", color=ORANGE, lw=1.3, label="拐点处切线")
    ax1.axhline(K, color=GREY, ls=":", lw=0.9)
    ax1.text(11.8, K + 0.04, "稳态 $K$=1", ha="right", fontsize=8.5, color="#555555")
    ax1.annotate("", xy=(L, 0.06), xytext=(0, 0.06),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(0.75, 0.10, "$L$=1 s", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(L + T, 0.06), xytext=(L, 0.06),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(L + T / 2, 0.10, "$T$=4 s", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(5.6, 0.30, "切线斜率 $K_r=K/T=0.25$", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(0, 12)
    ax1.set_ylim(-0.08, 1.22)
    ax1.set_xlabel("时间 (s)", fontsize=9)
    ax1.set_ylabel("输出 $y$", fontsize=9)
    ax1.set_title("方法一：开环阶跃反应曲线读 $L$、$T$、$K$", fontsize=9.5)
    ax1.grid(True, ls="--", alpha=0.6)
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.tick_params(labelsize=8)

    # 方法二：对象 1/(s+1)^3 加比例控制，Routh 得 K_u=8，T_u=2*pi/sqrt(3)=3.63 s
    t2 = np.linspace(0, 14, 2801)
    y2 = _sim_step([8], [1, 3, 3, 9], t2, dt=0.005)
    ax2.plot(t2, y2, color=PRIMARY, lw=1.5, label="$K_p=K_u=8$")
    ax2.axhline(8 / 9, color=GREY, ls="--", lw=0.9)
    ax2.annotate("", xy=(9.372, 1.78), xytext=(5.744, 1.78),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.3))
    ax2.text(7.55, 1.84, "$T_u$=3.63 s", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(0.25, 1.98, "$K_u$=8：等幅振荡\n虚线：振荡中心 8/9", va="top", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(0, 14)
    ax2.set_ylim(-0.05, 2.05)
    ax2.set_xlabel("时间 (s)", fontsize=9)
    ax2.set_ylabel("输出 $y$", fontsize=9)
    ax2.set_title("方法二：增大 $K_p$ 到等幅振荡，读 $K_u$、$T_u$", fontsize=9.5)
    ax2.grid(True, ls="--", alpha=0.6)
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    ax2.tick_params(labelsize=8)

    return save(fig, "5.29", "zn-tuning", output_dir)


def _lead_design_flow(output_dir: Path | None = None) -> Path:
    """Bode 法超前/滞后校正设计流程：诊断 -> 选处方 -> 验证 -> 迭代。"""
    fig, axes = panel_grid(1, width=8.6, height=6.4)
    ax = axes[0]
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 13.2)
    ax.axis("off")
    ax.text(6.0, 12.85, "Bode 法校正设计流程：先诊断，再选处方，最后验证并迭代",
            ha="center", fontsize=11)

    _blk(ax, 3.0, 11.55, 6.0, 0.85, "① 画原系统开环 Bode 图，读 PM / GM / 穿越频率 $\\omega_{gc}$")
    _blk(ax, 3.0, 10.2, 6.0, 0.85, "② 对照时域指标，定目标 PM（如 60°）与目标带宽")
    _blk(ax, 3.4, 8.65, 5.2, 0.9, "③ 差在哪：PM 不足，还是精度不足？", fc="#FFF4E0", ec=ORANGE)
    _blk(ax, 0.3, 6.75, 4.8, 1.15,
         "PM 不足 $\\to$ 超前校正\n$\\varphi_m\\to\\alpha=\\frac{1+\\sin\\varphi_m}{1-\\sin\\varphi_m}$\n$\\omega_m=1/(T\\sqrt{\\alpha})$ 定 $T$",
         fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _blk(ax, 7.0, 6.75, 4.8, 1.15,
         "精度不足 $\\to$ 积分 / 滞后\n低频增益提高 $\\beta$ 倍\n高频压到 $1/\\beta$，零极点远离 $\\omega_{gc}$",
         fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _blk(ax, 3.0, 5.05, 6.0, 0.85, "④ 重画补偿后 Bode，复查 PM、GM、带宽")
    _blk(ax, 3.4, 3.45, 5.2, 0.9, "⑤ PM、GM、带宽全部达标？", fc="#FFF4E0", ec=ORANGE)
    _blk(ax, 3.0, 1.55, 6.0, 0.85, "完成：给出 $G_c(s)$ 与 RC 元件值，上电实测微调", fc="#DFF1EA", ec=ACCENT)

    _arw(ax, (6.0, 11.55), (6.0, 11.05))
    _arw(ax, (6.0, 10.2), (6.0, 9.55))
    ax.plot([6.0, 6.0, 2.7], [8.65, 8.25, 8.25], color="#333333", lw=1.3)
    _arw(ax, (2.7, 8.25), (2.7, 7.9))
    ax.plot([6.0, 6.0, 9.4], [8.65, 8.25, 8.25], color="#333333", lw=1.3)
    _arw(ax, (9.4, 8.25), (9.4, 7.9))
    ax.plot([2.7, 2.7, 5.2], [6.75, 6.3, 6.3], color="#333333", lw=1.3)
    _arw(ax, (5.2, 6.3), (5.2, 5.9))
    ax.plot([9.4, 9.4, 6.8], [6.75, 6.3, 6.3], color="#333333", lw=1.3)
    _arw(ax, (6.8, 6.3), (6.8, 5.9))
    _arw(ax, (6.0, 5.05), (6.0, 4.35))
    _arw(ax, (6.0, 3.45), (6.0, 2.4))
    ax.text(6.2, 2.95, "是", fontsize=9, color=ACCENT)
    # 否：从 ⑤ 右侧绕回 ③
    ax.plot([8.6, 12.2, 12.2], [3.9, 3.9, 9.1], color=SECONDARY, lw=1.3)
    _arw(ax, (12.2, 9.1), (8.6, 9.1), color=SECONDARY)
    ax.text(10.6, 4.15, "否：迭代", fontsize=9, color=SECONDARY)

    return save(fig, "5.29", "lead-design-flow", output_dir)


def _lead_example(output_dir: Path | None = None) -> Path:
    """超前校正数值算例：G0=K/[s(s+2)]，ω_gc=1.3 rad/s，φ_m=15° -> α=1.70，相位 -123° -> -108°。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.8)
    w = np.logspace(-2, 2, 3000)
    s = 1j * w
    K = 3.1
    alpha, wm = 1.70, 1.3
    T = 1 / (wm * np.sqrt(alpha))
    G0 = K / (s * (s + 2))
    Gc = (1 / alpha) * (1 + alpha * T * s) / (1 + T * s)
    L1 = np.sqrt(alpha) * Gc * G0
    m0 = 20 * np.log10(np.abs(G0))
    m1 = 20 * np.log10(np.abs(L1))
    p0 = np.degrees(np.unwrap(np.angle(G0)))
    p1 = np.degrees(np.unwrap(np.angle(L1)))

    ax1.semilogx(w, m0, color=GREY, ls="--", lw=1.7, label="校正前 $G_0$")
    ax1.semilogx(w, m1, color=PRIMARY, lw=1.9, label="校正后 $G_cG_0$")
    ax1.axhline(0, color=GREY, lw=0.9, ls="--")
    ax1.axvline(wm, color=ORANGE, ls=":", lw=1.1)
    ax1.plot([wm], [0], "o", color=PRIMARY, ms=6)
    ax1.text(wm * 1.12, 12, "$\\omega_m=\\omega_{gc}$=1.3 rad/s", color=ORANGE, fontsize=8.5)
    ax1.text(0.012, -38, "$\\alpha$=1.70，$T$=0.59 s\n$\\varphi_m$=15°", fontsize=8.5, color="#333333")
    ax1.set_ylim(-50, 35)
    ax1.set_ylabel("幅值 (dB)", fontsize=9)
    ax1.set_title("超前校正算例：对象 $G_0=K/[s(s+2)]$，穿越 1.3 rad/s", fontsize=10)
    ax1.grid(True, which="both", ls="--", alpha=0.55)
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax1.tick_params(labelsize=8)

    ax2.semilogx(w, p0, color=GREY, ls="--", lw=1.7)
    ax2.semilogx(w, p1, color=PRIMARY, lw=1.9)
    ax2.axhline(-180, color=GREY, lw=0.9, ls="--")
    ax2.axvline(wm, color=ORANGE, ls=":", lw=1.1)
    ax2.plot([wm, wm], [-123, -108], color=SECONDARY, lw=1.3)
    ax2.annotate("", xy=(wm * 1.25, -108), xytext=(wm * 1.25, -123),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax2.text(wm * 1.7, -100, "相位抬升 15°\n（-123° $\\to$ -108°）", fontsize=8.5, color=SECONDARY)
    ax2.text(0.012, -72, "PM：57° $\\to$ 72°（目标 65° 达成）", fontsize=8.5, color=PRIMARY)
    ax2.set_ylim(-200, -60)
    ax2.set_ylabel("相位 (°)", fontsize=9)
    ax2.set_xlabel("频率 $\\omega$ (rad/s)", fontsize=9)
    ax2.grid(True, which="both", ls="--", alpha=0.55)
    _plain_log(ax1, ax2)
    for ax in (ax1, ax2):
        ax.tick_params(labelsize=8)

    return save(fig, "5.29", "lead-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _lead_compare(output_dir),
        _lead_lag_shape(output_dir),
        _corr_topology(output_dir),
        _lead_net(output_dir),
        _lag_net(output_dir),
        _lag_example(output_dir),
        _pid_effects(output_dir),
        _zn_tuning(output_dir),
        _lead_design_flow(output_dir),
        _lead_example(output_dir),
    ]
