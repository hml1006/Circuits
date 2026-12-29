"""5.26 时域分析：一阶与二阶阶跃响应及性能指标。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.26"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.8))

    # (a) 一阶系统
    T = 1.0
    t = np.linspace(0, 5.5, 800)
    y1 = 1 - np.exp(-t / T)
    ax1.plot(t, y1, color=PRIMARY, lw=2.0)
    ax1.axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    ax1.axhline(0.632, color=SECONDARY, lw=0.8, linestyle=":")
    ax1.axvline(T, color=SECONDARY, lw=1.0, linestyle=":")
    ax1.plot([T], [0.632], "o", color=SECONDARY, ms=6)
    ax1.annotate("$t=T$：到达 63.2%", xy=(T, 0.632), xytext=(1.45, 0.36),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.axvspan(3 * T, 5 * T, color=ACCENT, alpha=0.12)
    ax1.text(4.0, 0.20, "$3T\\sim5T$\n进入稳态", ha="center", fontsize=9,
             color=ACCENT)
    ax1.set_xlim(0, 5.5)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("时间 $t$（以 $T$ 计）")
    ax1.set_ylabel("输出 $y(t)$")
    ax1.set_title("一阶系统：单调逼近，无超调")
    ax1.grid(True, linestyle="--")

    # (b) 二阶系统
    zeta, wn = 0.35, 2.0
    wd = wn * np.sqrt(1 - zeta**2)
    beta = np.arccos(zeta)
    t = np.linspace(0, 6, 1600)
    y2 = 1 - np.exp(-zeta * wn * t) / np.sqrt(1 - zeta**2) * np.sin(wd * t + beta)
    tp = np.pi / wd
    mp = np.exp(-np.pi * zeta / np.sqrt(1 - zeta**2))
    ts = 4 / (zeta * wn)

    ax2.plot(t, y2, color=PRIMARY, lw=2.0)
    ax2.axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    ax2.axhspan(0.98, 1.02, color=ACCENT, alpha=0.14)
    ax2.axvline(tp, color=SECONDARY, lw=1.0, linestyle=":")
    ax2.axvline(ts, color=ACCENT, lw=1.2, linestyle="-.")
    ax2.plot([tp], [1 + mp], "o", color=SECONDARY, ms=6)
    ax2.annotate("峰值时间 $t_p$", xy=(tp, 1 + mp), xytext=(tp + 0.35, 1.42),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.annotate("超调 $M_p$", xy=(tp, 1 + mp / 2), xytext=(tp + 0.6, 1.18),
                 fontsize=9, color=SECONDARY)
    ax2.annotate("调节时间 $t_s$（2% 带）", xy=(ts, 0.55), xytext=(3.05, 0.38),
                 fontsize=9, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 1.62)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("二阶系统（$\\zeta=0.35$）：快，但有超调")
    ax2.grid(True, linestyle="--")

    fig.tight_layout()
    return [
        save_svg(fig, "5.26", "step-response-metrics", output_dir),
        _typical_inputs(output_dir),
        _response_decompose(output_dir),
        _first_order_poles(output_dir),
        _s_plane_zeta_wn(output_dir),
        _steady_state_types(output_dir),
        _dominant_pole(output_dir),
        _zero_nearby(output_dir),
        _design_mapping(output_dir),
        _design_example(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.26）：典型输入、响应分解、极点位置、稳态误差、主导极点与设计算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save  # noqa: E402


def _sim_response(num, den, t, u_fn):
    """用可控标准型 + RK4 数值积分求传递函数在输入 u_fn 下的输出（无需 scipy）。"""
    den = np.asarray(den, dtype=float)
    num = np.asarray(num, dtype=float)
    n = len(den) - 1
    a = den / den[0]
    num = num / den[0]
    b = np.zeros(n)
    b[n - len(num):] = num
    A = np.zeros((n, n))
    for i in range(n - 1):
        A[i, i + 1] = 1.0
    A[n - 1, :] = -a[:0:-1]
    C = b[::-1]
    e = np.zeros(n)
    e[-1] = 1.0
    x = np.zeros(n)
    y = np.zeros_like(t)
    for k in range(len(t)):
        y[k] = C @ x
        if k == len(t) - 1:
            break
        dt = t[k + 1] - t[k]
        u0, u1, u2 = u_fn(t[k]), u_fn(t[k] + dt / 2), u_fn(t[k + 1])
        k1 = A @ x + e * u0
        k2 = A @ (x + dt / 2 * k1) + e * u1
        k3 = A @ (x + dt / 2 * k2) + e * u1
        k4 = A @ (x + dt * k3) + e * u2
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return y


def _typical_inputs(output_dir: Path | None = None) -> Path:
    """四种典型输入：阶跃、斜坡、冲激、正弦，各考验什么。"""
    fig, axes = panel_grid(4, ncols=4, width=3.0, height=2.8)
    t = np.linspace(0, 4, 800)

    ax = axes[0]
    y = np.where(t < 0.5, 0.0, 1.0)
    ax.plot(t, y, color=PRIMARY, lw=2.0)
    ax.set_ylim(-0.12, 1.62)
    ax.text(2.0, 1.38, "考验“定得住”\n设定值突变", ha="center", va="center", fontsize=8.5, color="#333333")
    ax.set_title("单位阶跃 $\\varepsilon(t)$", fontsize=10)

    ax = axes[1]
    ax.plot(t, t, color=PRIMARY, lw=2.0)
    ax.set_ylim(-0.12, 5.0)
    ax.text(2.4, 4.35, "考验“跟得上”\n匀速随动", ha="center", va="center", fontsize=8.5, color="#333333")
    ax.set_title("单位斜坡 $t\\varepsilon(t)$", fontsize=10)

    ax = axes[2]
    ax.annotate("", xy=(0.5, 1.15), xytext=(0.5, 0.0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.4))
    ax.plot([0.5], [0.0], "o", color=PRIMARY, ms=4)
    ax.text(0.65, 1.0, "面积 = 1", fontsize=8.5, color=PRIMARY)
    ax.text(2.4, 1.38, "考验抗冲击\n脉冲扰动后恢复", ha="center", va="center", fontsize=8.5, color="#333333")
    ax.set_ylim(-0.12, 1.62)
    ax.set_title("单位冲激 $\\delta(t)$", fontsize=10)

    ax = axes[3]
    ax.plot(t, np.sin(np.pi * t), color=PRIMARY, lw=2.0)
    ax.set_ylim(-1.6, 1.62)
    ax.text(2.0, 1.38, "频谱分析基础\n衔接 5.28 频域", ha="center", va="center", fontsize=8.5, color="#333333")
    ax.set_title("正弦 $A\\sin\\omega t$", fontsize=10)

    for ax in axes:
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(0, 4)
        ax.set_xlabel("时间 $t$ (s)")
        ax.set_ylabel("幅值")
        ax.grid(True, ls="--")
    return save(fig, "5.26", "typical-inputs", output_dir)


def _response_decompose(output_dir: Path | None = None) -> Path:
    """响应分解：稳态分量（保留）+ 瞬态分量（衰减），以及稳态误差。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    t = np.linspace(0, 6, 1200)
    zeta, wn = 0.5, 2.0
    wd = wn * np.sqrt(1 - zeta ** 2)
    beta = np.arccos(zeta)
    yss = 0.75  # 闭环 Phi=3/(s^2+2s+4)，稳态值 3/4
    y = yss * (1 - np.exp(-zeta * wn * t) / np.sqrt(1 - zeta ** 2) * np.sin(wd * t + beta))
    yt = y - yss

    ax1.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.4, label="参考 $r(t)=1$")
    ax1.plot(t, y, color=PRIMARY, lw=2.0, label="输出 $y(t)$")
    ax1.axhline(yss, color=GREEN, ls=":", lw=1.2)
    ax1.annotate("", xy=(5.2, 1.0), xytext=(5.2, yss),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(5.05, 0.875, "$e_{ss}$", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax1.text(3.7, 0.45, "稳态值 $y(\\infty)=0.75$", fontsize=8.5, color=GREEN)
    ax1.text(2.4, 1.14, "$e_{ss}=r-y(\\infty)=0.25$", fontsize=8.8, color=SECONDARY)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.1, 1.32)
    ax1.set_xlabel("时间 $t$ (s)")
    ax1.set_ylabel("幅值")
    ax1.set_title("全响应 = 稳态分量 + 瞬态分量", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")

    ax2.plot(t, y, color=PRIMARY, lw=2.0, label="全响应 $y(t)$")
    ax2.plot(t, np.full_like(t, yss), color=GREEN, lw=1.8, ls="--", label="稳态分量 $y_{ss}=0.75$")
    ax2.plot(t, yt, color=SECONDARY, lw=1.6, ls="-.", label="瞬态分量 $y_t$（衰减）")
    ax2.axhline(0, color=GREY, lw=0.7)
    ax2.text(2.2, 0.25, "瞬态：由闭环极点决定，随 $t$ 衰减", fontsize=8.3, color=SECONDARY)
    ax2.text(2.0, 0.93, "稳态：由输入形式与系统型别决定", fontsize=8.3, color=GREEN)
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-0.55, 1.28)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.set_ylabel("幅值")
    ax2.set_title("把两条分量叠起来", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "5.26", "response-decompose", output_dir)


def _first_order_poles(output_dir: Path | None = None) -> Path:
    """一阶系统：负实极点与响应快慢一一对应，没有虚部所以不振荡。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4, width_ratios=[1.0, 1.25])

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.axvspan(-2.6, 0, color="#F2F2F2", lw=0)
    ax1.text(-2.45, 0.9, "左半平面：稳定", fontsize=8.5, color="#555555")
    for T, c in ((0.5, SECONDARY), (1.0, PRIMARY), (2.0, GREEN)):
        ax1.plot([-1 / T], [0], "x", color=c, ms=10, mew=2.2)
    ax1.text(-2.0, -0.32, "$T=0.5$ s", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(-1.0, -0.32, "$T=1$ s", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(-0.5, -0.32, "$T=2$ s", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(-2.5, 0.62, "极点都在负实轴：没有虚部，不会振荡", fontsize=8.3, color="#333333")
    ax1.set_xlim(-2.6, 0.6)
    ax1.set_ylim(-1.0, 1.0)
    ax1.set_xlabel("实轴 $\\sigma$ (rad/s)")
    ax1.set_ylabel("虚轴 $j\\omega$ (rad/s)")
    ax1.set_title("极点位置：$s=-1/T$", fontsize=10)
    ax1.grid(True, ls=":")

    t = np.linspace(0, 8, 800)
    for T, c, lab in ((0.5, SECONDARY, "$T=0.5$ s"), (1.0, PRIMARY, "$T=1$ s"), (2.0, GREEN, "$T=2$ s")):
        ax2.plot(t, 1 - np.exp(-t / T), color=c, lw=1.8, label=lab)
    ax2.axhline(0.632, color=GREY, ls=":", lw=1.0)
    ax2.axhspan(0.98, 1.02, color=GREEN, alpha=0.18, lw=0)
    ax2.text(7.85, 1.045, "2% 带", ha="right", fontsize=8, color=GREEN)
    ax2.plot([1.0], [0.632], "o", color=PRIMARY, ms=5)
    ax2.annotate("$T=1$ s：$t=T$ 到 63.2%", xy=(1.0, 0.632), xytext=(1.6, 0.45),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(3.2, 0.18, "$t_s\\approx4T$（2% 带）\n$T$ 越大越慢", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 1.18)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("同一形状，$T$ 只改变快慢", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "5.26", "first-order-poles", output_dir)


def _s_plane_zeta_wn(output_dir: Path | None = None) -> Path:
    """s 平面：等阻尼比射线（标超调）与等自然频率圆弧。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=4.8)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.axvspan(-4.8, 0, color="#F2F2F2", lw=0)
    ax.text(-4.65, 3.75, "左半平面：稳定", fontsize=9, color="#555555")

    for r in (1, 2, 3):
        th = np.linspace(np.pi / 2, 3 * np.pi / 2, 200)
        ax.plot(r * np.cos(th), r * np.sin(th), color=GREY, ls="--", lw=0.9)
        ax.text(0.12, r, f"$\\omega_n={r}$", ha="left", va="center", fontsize=8, color="#666666")

    for zeta, c in ((0.2, SECONDARY), (0.5, PRIMARY), (0.707, GREEN), (1.0, PURPLE)):
        dx = -zeta
        dy = np.sqrt(max(0.0, 1 - zeta ** 2))
        rmax = 3.6
        ax.plot([0, rmax * dx], [0, rmax * dy], color=c, lw=1.5)
        ax.plot([0, rmax * dx], [0, -rmax * dy], color=c, lw=1.5)
        if zeta < 1:
            os_pct = np.exp(-np.pi * zeta / np.sqrt(1 - zeta ** 2)) * 100
            lx, ly = rmax * dx * 1.03, rmax * dy * 1.03
            ha = "center" if zeta < 0.35 else "right"
            ax.text(lx, ly, f"$\\zeta={zeta}$\n超调 {os_pct:.1f}%", fontsize=8.2, color=c, ha=ha, va="bottom")
        else:
            ax.text(-3.6, -0.25, "$\\zeta=1$\n超调 0%", fontsize=8.2, color=c, ha="right", va="top")

    # 示例极点：zeta=0.5, wn=2 -> -1 +/- j1.732
    ax.plot([-1], [1.732], "o", color=PRIMARY, ms=6)
    ax.plot([-1], [-1.732], "o", color=PRIMARY, ms=6)
    ax.plot([-1, -1], [0, 1.732], ls=":", color=PRIMARY, lw=1.0)
    ax.plot([0, -1], [1.732, 1.732], ls=":", color=PRIMARY, lw=1.0)
    ax.text(-1.0, -0.28, "$-\\zeta\\omega_n$", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(-0.22, 1.86, "$\\omega_d$", ha="right", fontsize=8.5, color=PRIMARY)
    ax.text(-4.65, -3.35, "同一条射线 = 同一 $\\zeta$（振不振荡一样）", fontsize=8.5, color="#333333")
    ax.text(-4.65, -3.72, "同一条圆弧 = 同一 $\\omega_n$（快慢一样）", fontsize=8.5, color="#333333")
    ax.set_xlim(-4.8, 3.4)
    ax.set_ylim(-4.0, 4.0)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实轴 $\\sigma$ (rad/s)")
    ax.set_ylabel("虚轴 $j\\omega$ (rad/s)")
    ax.set_title("s 平面：等 $\\zeta$ 射线与等 $\\omega_n$ 圆弧", fontsize=10)
    return save(fig, "5.26", "s-plane-zeta-wn", output_dir)


def _steady_state_types(output_dir: Path | None = None) -> Path:
    """0/1/2 型系统对阶跃与斜坡输入的跟踪：稳态误差读数。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.7)
    t1 = np.linspace(0, 4, 2001)
    # 0 型：G=4/(s+1)，Phi=4/(s+5)，Kp=4
    y0_s = _sim_response([4], [1, 5], t1, lambda tt: 1.0)
    # 1 型：G=25/(s(s+5))，Phi=25/(s^2+5s+25)，Kv=5
    y1_s = _sim_response([25], [1, 5, 25], t1, lambda tt: 1.0)
    # 2 型：G=10(s+1)/(s^2(s+5))，Phi=10(s+1)/(s^3+5s^2+10s+10)，Ka=2
    y2_s = _sim_response([10, 10], [1, 5, 10, 10], t1, lambda tt: 1.0)
    ax1.plot(t1, y0_s, color=SECONDARY, lw=1.8, label="0 型：常差 0.2")
    ax1.plot(t1, y1_s, color=PRIMARY, lw=1.8, label="1 型：无差")
    ax1.plot(t1, y2_s, color=GREEN, lw=1.8, label="2 型：无差")
    ax1.axhline(1, color=GREY, ls="--", lw=0.9)
    ax1.axhline(0.8, color=SECONDARY, ls=":", lw=1.0)
    ax1.annotate("", xy=(3.55, 1.0), xytext=(3.55, 0.8),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax1.text(3.45, 0.9, "$e_{ss}=\\frac{1}{1+K_p}=0.2$", ha="right", va="center", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 4)
    ax1.set_ylim(0, 1.5)
    ax1.set_xlabel("时间 $t$ (s)")
    ax1.set_ylabel("输出 $y(t)$")
    ax1.set_title("单位阶跃输入：0 型留常差，1/2 型无差", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")

    t2 = np.linspace(0, 5, 2001)
    y0_r = _sim_response([4], [1, 5], t2, lambda tt: tt)
    y1_r = _sim_response([25], [1, 5, 25], t2, lambda tt: tt)
    y2_r = _sim_response([10, 10], [1, 5, 10, 10], t2, lambda tt: tt)
    ax2.plot(t2, t2, ls="--", color=GREY, lw=1.3, label="参考 $r(t)=t$")
    ax2.plot(t2, y0_r, color=SECONDARY, lw=1.8, label="0 型：发散")
    ax2.plot(t2, y1_r, color=PRIMARY, lw=1.8, label="1 型：常差 0.2")
    ax2.plot(t2, y2_r, color=GREEN, lw=1.8, label="2 型：无差")
    ax2.text(3.55, 2.35, "0 型：$e_{ss}\\to\\infty$", fontsize=8.5, color=SECONDARY)
    ax2.text(2.55, 4.55, "1 型：$e_{ss}=\\frac{1}{K_v}=0.2$", fontsize=8.5, color=PRIMARY)
    ax2.text(2.55, 4.15, "2 型：$e_{ss}=0$", fontsize=8.5, color=GREEN)
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.3, 5.3)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("单位斜坡输入：0 型发散，1 型常差，2 型无差", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "5.26", "steady-state-types", output_dir)


def _dominant_pole(output_dir: Path | None = None) -> Path:
    """三阶系统的远极点只影响起始段：与二阶近似的阶跃响应对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6, width_ratios=[1.0, 1.25])

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.axvspan(-6.4, 0, color="#F2F2F2", lw=0)
    ax1.plot([-0.5, -0.5], [-1.75, 1.75], ls=":", color=PRIMARY, lw=1.0)
    ax1.plot([-0.5], [0.866], "x", color=PRIMARY, ms=10, mew=2.2)
    ax1.plot([-0.5], [-0.866], "x", color=PRIMARY, ms=10, mew=2.2)
    ax1.plot([-5], [0], "x", color=SECONDARY, ms=10, mew=2.2)
    ax1.annotate("主导极点对\n$-0.5\\pm j0.866$", xy=(-0.5, 0.866), xytext=(-4.4, 0.85),
                 fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(-5.0, 0.35, "远极点 -5", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(-5.0, -1.25), xytext=(-0.5, -1.25),
                 arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.0))
    ax1.text(-2.75, -1.52, "实部相差 $10\\times$", ha="center", fontsize=8.3, color="#555555")
    ax1.text(-6.2, 1.5, "$\\zeta=0.5,\\ \\omega_n=1$", fontsize=8.3, color="#333333")
    ax1.set_xlim(-6.4, 0.8)
    ax1.set_ylim(-1.8, 1.8)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel("实轴 $\\sigma$ (rad/s)")
    ax1.set_ylabel("虚轴 $j\\omega$ (rad/s)")
    ax1.set_title("三阶极点：一对主导 + 一个远极点", fontsize=10)
    ax1.grid(True, ls=":")

    t = np.linspace(0, 8, 2001)
    y2 = _sim_response([1], [1, 1, 1], t, lambda tt: 1.0)
    y3 = _sim_response([5], [1, 6, 6, 5], t, lambda tt: 1.0)
    ax2.plot(t, y2, color=PRIMARY, lw=1.9, label="二阶近似（$\\omega_n=1,\\zeta=0.5$）")
    ax2.plot(t, y3, color=SECONDARY, lw=1.7, ls="--", label="三阶原系统（远极点 -5）")
    ax2.axhline(1, color=GREY, ls=":", lw=0.9)
    ax2.annotate("前约 1.5 s 稍慢：\n远极点只影响起始段", xy=(0.9, 0.28), xytext=(1.5, 0.12),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(4.6, 0.25, "峰值：15.9% 与 16.3%\n调节时间接近", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 1.45)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("三阶与二阶近似的阶跃响应", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="upper right")
    return save(fig, "5.26", "dominant-pole", output_dir)


def _zero_nearby(output_dir: Path | None = None) -> Path:
    """主导极点附近零点的修正：近零点抬高超调，右半平面零点先反冲。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.7)
    t = np.linspace(0, 8, 2001)
    cases = [
        ([1.0], PRIMARY, "-", "无零点：超调 16.3%"),
        ([0.5, 1.0], SKY, "--", "零点 -2（较远）：19.1%"),
        ([2.0, 1.0], SECONDARY, "-.", "零点 -0.5（紧邻极点）：69.9%"),
        ([-2.0, 1.0], PURPLE, ":", "右半平面零点 +0.5：先反冲"),
    ]
    for num, c, ls, lab in cases:
        y = _sim_response(num, [1, 1, 1], t, lambda tt: 1.0)
        ax.plot(t, y, color=c, lw=1.9, ls=ls, label=lab)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.annotate("先向下反冲，再冲高", xy=(0.75, -0.75), xytext=(2.1, -0.72),
                fontsize=8.5, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.text(5.4, 0.16, "$\\zeta=0.5,\\ \\omega_n=1$\n零点越靠近极点，瞬态幅值越大", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 8)
    ax.set_ylim(-1.0, 2.0)
    ax.set_xlabel("时间 $t$ (s)")
    ax.set_ylabel("输出 $y(t)$")
    ax.set_title("邻近零点对阶跃响应的影响", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    return save(fig, "5.26", "zero-nearby", output_dir)


def _design_mapping(output_dir: Path | None = None) -> Path:
    """设计指标换算：超调量反查阻尼比，调节时间约束自然频率。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)

    z = np.linspace(0.05, 0.95, 400)
    os_pct = np.exp(-np.pi * z / np.sqrt(1 - z ** 2)) * 100
    ax1.plot(z, os_pct, color=PRIMARY, lw=2.0)
    ax1.axhline(10, color=GREY, ls="--", lw=0.9)
    ax1.axvline(0.592, color=SECONDARY, ls=":", lw=1.1)
    ax1.plot([0.592], [10], "o", color=SECONDARY, ms=6)
    ax1.annotate("要求超调 10%\n反查得 $\\zeta\\approx0.592$", xy=(0.592, 10), xytext=(0.6, 48),
                 fontsize=8.8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 100)
    ax1.set_xlabel("阻尼比 $\\zeta$")
    ax1.set_ylabel("超调量 (%)")
    ax1.set_title("超调量只由 $\\zeta$ 决定", fontsize=10)
    ax1.grid(True, ls="--")

    zz = np.linspace(0.15, 1.0, 300)
    for ts, c, ls in ((1, GREY, "--"), (2, PRIMARY, "-"), (3, GREY, "--")):
        wn = 4 / (zz * ts)
        mask = wn <= 6
        ax2.plot(zz[mask], wn[mask], color=c, lw=1.8 if ts == 2 else 1.1, ls=ls,
                 label=f"$t_s={ts}$ s" if ts != 2 else "$t_s=2$ s（要求）")
    z_fill = np.linspace(0.592, 1.0, 200)
    ax2.fill_between(z_fill, 4 / (z_fill * 2), 6, color=GREEN, alpha=0.14, lw=0)
    ax2.axvline(0.592, color=SECONDARY, ls=":", lw=1.1)
    ax2.plot([0.592], [3.38], "o", color=SECONDARY, ms=6)
    ax2.annotate("$\\zeta=0.592$ 时\n$\\omega_n\\geq3.38$ rad/s", xy=(0.592, 3.38), xytext=(0.62, 4.35),
                 fontsize=8.8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.73, 5.45, "满足两项指标的区域", fontsize=8.5, color=GREEN)
    ax2.set_xlim(0.1, 1.0)
    ax2.set_ylim(0, 6)
    ax2.set_xlabel("阻尼比 $\\zeta$")
    ax2.set_ylabel("自然频率 $\\omega_n$ (rad/s)")
    ax2.set_title("调节时间 $t_s\\approx4/(\\zeta\\omega_n)$ 的等值线", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "5.26", "design-mapping", output_dir)


def _design_example(output_dir: Path | None = None) -> Path:
    """算一遍：由超调与调节时间反解增益 K，并画阶跃响应验证。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=3.9, width_ratios=[1.05, 1.25])
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    ax1.set_title("算例：$G(s)=\\frac{K}{s(s+4)}$ 单位反馈", fontsize=10)

    def arr(x0, y0, x1, y1, color="#333333", lw=1.3):
        ax1.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                      color=color, lw=lw, shrinkA=0, shrinkB=0))

    ax1.text(0.25, 5.72, "$R(s)$", fontsize=10)
    arr(0.95, 5.6, 1.78, 5.6)
    ax1.add_patch(Circle((2.1, 5.6), 0.32, facecolor="white", edgecolor="#333333", lw=1.3))
    ax1.text(2.1, 5.6, "+", ha="center", va="center", fontsize=10)
    ax1.text(2.0, 5.12, "-", ha="center", va="center", fontsize=12, color=SECONDARY)
    arr(2.42, 5.6, 3.25, 5.6)
    ax1.add_patch(Rectangle((3.25, 5.05), 3.0, 1.1, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.3))
    ax1.text(4.75, 5.6, "$\\frac{K}{s(s+4)}$", ha="center", va="center", fontsize=11)
    arr(6.25, 5.6, 9.25, 5.6)
    ax1.text(9.3, 5.72, "$Y(s)$", fontsize=10)
    ax1.plot([8.1], [5.6], "o", color="#333333", ms=4)
    ax1.plot([8.1, 8.1, 2.1, 2.1], [5.6, 3.6, 3.6, 5.28], color="#333333", lw=1.3)
    arr(2.1, 3.9, 2.1, 5.28)
    ax1.text(2.22, 4.35, "1", fontsize=9.5)

    steps = [
        (2.55, "1. 由超调 10% 反查：$\\zeta\\approx0.592$", SECONDARY),
        (1.95, "2. 由 $t_s\\leq2$ s：$\\omega_n\\geq\\frac{4}{0.592\\times2}=3.38$ rad/s", PRIMARY),
        (1.35, "3. 特征方程 $s^2+4s+K$ 对比标准式", "#333333"),
        (0.85, "   $2\\zeta\\omega_n=4$，$K=\\omega_n^2=3.38^2\\approx11.4$", "#333333"),
        (0.30, "4. 取 $K=11.4$，预测超调约 10%、$t_s\\leq2$ s", GREEN),
    ]
    for y, txt, c in steps:
        ax1.text(0.25, y, txt, fontsize=8.6, color=c)

    t = np.linspace(0, 3.5, 2001)
    y = _sim_response([11.4], [1, 4, 11.4], t, lambda tt: 1.0)
    ax2.plot(t, y, color=PRIMARY, lw=2.0)
    ax2.axhline(1, color=GREY, ls="--", lw=0.9)
    ax2.axhspan(0.98, 1.02, color=GREEN, alpha=0.22, lw=0)
    tp = 1.155
    ax2.plot([tp], [1.0993], "o", color=SECONDARY, ms=6)
    ax2.annotate("峰值 $t_p=1.16$ s\n超调 10%", xy=(tp, 1.0993), xytext=(1.55, 1.25),
                 fontsize=8.8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.axvline(1.755, color=ORANGE, ls=":", lw=1.2)
    ax2.annotate("约 1.76 s 进入并保持 2% 带\n（公式 $4/(\\zeta\\omega_n)=2$ s 偏保守）",
                 xy=(1.755, 0.98), xytext=(1.8, 0.32),
                 fontsize=8.4, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(3.4, 1.055, "2% 带", ha="right", fontsize=8, color=GREEN)
    ax2.set_xlim(0, 3.5)
    ax2.set_ylim(0, 1.48)
    ax2.set_xlabel("时间 $t$ (s)")
    ax2.set_ylabel("输出 $y(t)$")
    ax2.set_title("验证：$\\Phi(s)=\\frac{11.4}{s^2+4s+11.4}$ 的阶跃响应", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.26", "design-example", output_dir)
