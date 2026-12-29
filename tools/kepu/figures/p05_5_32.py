"""5.32 非线性与鲁棒控制：典型非线性特性与鲁棒回路。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, flow_nodes, panel_grid, save

CHAPTERS = ["5.32"]


def _nonlinear_shapes(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.2))
    x = np.linspace(-1.2, 1.2, 800)

    # 饱和
    axes[0].plot(x, np.clip(2 * x, -1, 1), color=PRIMARY, lw=2.0)
    axes[0].axhline(1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    axes[0].axhline(-1, color=OKABE_ITO["grey"], lw=0.8, linestyle="--")
    axes[0].annotate("限幅", xy=(0.7, 1), xytext=(0.2, 0.55),
                     fontsize=10, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    axes[0].set_title("饱和：超出上下限后增益为零")

    # 死区
    y = np.where(np.abs(x) <= 0.2, 0.0, x - np.sign(x) * 0.2)
    axes[1].plot(x, y, color=PRIMARY, lw=2.0)
    axes[1].axvspan(-0.2, 0.2, color=ACCENT, alpha=0.15)
    axes[1].text(0, 0.28, "死区", ha="center", fontsize=10, color=ACCENT)
    axes[1].set_title("死区：小信号无响应")

    # 滞环
    x_up = np.linspace(-1.2, 1.2, 400)
    x_dn = np.linspace(1.2, -1.2, 400)
    y_up = np.where(x_up > 0.2, 1.0, -1.0)
    y_dn = np.where(x_dn < -0.2, -1.0, 1.0)
    axes[2].plot(x_up, y_up, color=PRIMARY, lw=2.0)
    axes[2].plot(x_dn, y_dn, color=SECONDARY, lw=2.0)
    axes[2].axhline(0, color=OKABE_ITO["grey"], lw=0.6)
    axes[2].annotate("上行开关 $+0.2$", xy=(0.2, 0.6), xytext=(0.35, 0.35),
                     fontsize=9, color=PRIMARY)
    axes[2].annotate("下行开关 $-0.2$", xy=(-0.2, -0.6), xytext=(-1.15, -0.35),
                     fontsize=9, color=SECONDARY)
    axes[2].set_title("滞环：输出还取决于历史方向")

    for ax in axes:
        ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)
        ax.axvline(0, color=OKABE_ITO["grey"], lw=0.6)
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.set_xlabel("输入")
        ax.set_ylabel("输出")
        ax.grid(True, linestyle="--", alpha=0.45)

    fig.tight_layout()
    return save_svg(fig, "5.32", "nonlinear-shapes", output_dir)


def _robust_loop(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph robustloop {
  rankdir=LR;
  graph [label="鲁棒控制回路：标称对象之外再包一层不确定性 Δ", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=12, margin="0.12,0.06"];
  edge [fontsize=10];

  R [label="r"];
  S1 [shape=circle, label="+", width=0.4, fixedsize=true];
  K [label="控制器 K"];
  S2 [shape=circle, label="+", width=0.4, fixedsize=true];
  P [label="标称对象 P"];
  Y [label="y"];
  D [label="Δ\\n不确定性", style="rounded,dashed", fontcolor="#D55E00"];
  DIST [label="d 外扰"];

  R -> S1;
  S1 -> K;
  K -> S2;
  S2 -> P;
  P -> Y;
  Y -> S1 [constraint=false, label="反馈"];
  K -> D [style=dashed, label="u", constraint=false, color="#D55E00"];
  D -> S2 [style=dashed, color="#D55E00"];
  DIST -> S2 [style=dotted];
}
"""
    return save_dot(dot_source, "5.32", "robust-loop", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.32）：描述函数交点、相图、李雅普诺夫能量碗、算例配图
# ---------------------------------------------------------------------------


def _df_intersection(output_dir: Path | None = None) -> Path:
    """描述函数判据：G(jw) 与 -1/N(X) 轨线的交点（K=12 相交，K=3 不相交）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=5.2)
    w = np.logspace(-2, 2, 3000)
    for K, color, ls, lab in (
        (12.0, PRIMARY, "-", r"$K=12$ 的 $G(j\omega)$"),
        (3.0, SKY, "--", r"$K=3$ 的 $G(j\omega)$"),
    ):
        G = K / (1j * w * (1j * w + 1) * (1j * w + 2))
        ax.plot(G.real, G.imag, color=color, lw=1.8, ls=ls, label=lab)

    # -1/N(X)：饱和环节 N(X) 从 1 降到 0，-1/N 从 -1 向负无穷延伸。
    ax.annotate("", xy=(-5.6, 0), xytext=(-0.85, 0),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax.plot([-1.0], [0.0], "o", color=ORANGE, ms=7)
    ax.text(-0.92, 0.95, "-1", ha="center", fontsize=10, color=ORANGE)
    ax.text(-7.1, -0.25, r"$-1/N(X)$：$N$ 从 1 降到 0" + "\n" + "起点 -1，向负无穷延伸",
            fontsize=8.5, color=SECONDARY, va="top")

    # K=12 曲线上的关键频率点。
    for wv, txt, dx, dy in ((0.5, r"$\omega=0.5$", 10, 8),
                            (1.0, r"$\omega=1$", 10, -18),
                            (2.0, r"$\omega=2$", -26, 10),
                            (4.0, r"$\omega=4$", 8, 14)):
        G = 12.0 / (1j * wv * (1j * wv + 1) * (1j * wv + 2))
        ax.plot([G.real], [G.imag], "o", color=PRIMARY, ms=4)
        ax.annotate(txt, xy=(G.real, G.imag), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color=PRIMARY)

    # 交点与 K=3 的最近点。
    ax.plot([-2.0], [0.0], "o", color=GREEN, ms=8)
    ax.annotate(r"交点：$\omega=\sqrt{2}$，$N=0.5$" + "\n" + "存在极限环",
                xy=(-2.0, 0.0), xytext=(-6.9, 2.85), va="top", fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax.plot([-0.5], [0.0], "o", color=SKY, ms=6)
    ax.annotate(r"$K=3$：只到 -0.5" + "\n" + "碰不到 -1/N",
                xy=(-0.5, 0.0), xytext=(0.0, -2.2), fontsize=9, color=SKY,
                arrowprops=dict(arrowstyle="->", color=SKY, lw=1.0))

    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_xlim(-7.3, 2.6)
    ax.set_ylim(-9.2, 3.0)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title(r"描述函数判据：$G(j\omega)$ 与 $-1/N(X)$ 相交就有极限环", fontsize=10)
    return save(fig, "5.32", "df-intersection", output_dir)


def _phase_portraits(output_dir: Path | None = None) -> Path:
    """四类奇点相图：稳定焦点、稳定结点、鞍点、极限环。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=3.3)

    def integrate(f, x0, y0, dt=0.004, n=7000, r_min=0.03, r_max=3.0):
        xs, ys = [x0], [y0]
        x, y = x0, y0
        for _ in range(n):
            k1 = f(x, y)
            k2 = f(x + dt / 2 * k1[0], y + dt / 2 * k1[1])
            k3 = f(x + dt / 2 * k2[0], y + dt / 2 * k2[1])
            k4 = f(x + dt * k3[0], y + dt * k3[1])
            x += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            y += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            xs.append(x)
            ys.append(y)
            r = (x * x + y * y) ** 0.5
            if r < r_min or r > r_max:
                break
        return np.array(xs), np.array(ys)

    def arrow_on(ax, xs, ys, idx, color):
        k = min(idx, len(xs) - 2)
        if k < 0:
            return
        ax.annotate("", xy=(xs[k + 20], ys[k + 20]), xytext=(xs[k], ys[k]),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.6))

    # 1) 稳定焦点：特征值 -0.5 +/- j
    ax = axes[0]
    f_focus = lambda x, y: (-0.5 * x + y, -x - 0.5 * y)
    for x0, y0 in ((1.7, 0.0), (-1.2, 1.3), (0.8, -1.5), (-1.5, -0.9), (0.4, 1.7)):
        xs, ys = integrate(f_focus, x0, y0)
        ax.plot(xs, ys, color=PRIMARY, lw=1.3)
    xs, ys = integrate(f_focus, 1.7, 0.0)
    arrow_on(ax, xs, ys, 150, PRIMARY)
    ax.plot([0], [0], "o", color=SECONDARY, ms=5)
    ax.set_title("稳定焦点：螺旋收敛到原点", fontsize=10)

    # 2) 稳定结点：特征值 -1、-2
    ax = axes[1]
    f_node = lambda x, y: (-x, -2 * y)
    for x0, y0 in ((1.7, 1.5), (-1.6, 0.9), (0.7, -1.7), (-0.9, -1.4), (1.7, -0.4), (-1.5, 1.6)):
        xs, ys = integrate(f_node, x0, y0, r_min=0.02)
        ax.plot(xs, ys, color=PRIMARY, lw=1.3)
    xs, ys = integrate(f_node, 1.7, 1.5, r_min=0.02)
    arrow_on(ax, xs, ys, 120, PRIMARY)
    ax.axhline(0, color=GREY, ls=":", lw=1.0)
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.plot([0], [0], "o", color=SECONDARY, ms=5)
    ax.set_title("稳定结点：沿两个方向直接收敛", fontsize=10)

    # 3) 鞍点：特征值 +1、-1
    ax = axes[2]
    f_saddle = lambda x, y: (x, -y)
    for x0, y0 in ((0.25, 1.6), (-0.25, 1.6), (0.25, -1.6), (-0.25, -1.6),
                   (0.04, 1.8), (-0.04, 1.8)):
        xs, ys = integrate(f_saddle, x0, y0, r_min=0.001, r_max=2.4)
        ax.plot(xs, ys, color=PRIMARY, lw=1.3)
    ax.annotate("", xy=(1.85, 0), xytext=(1.1, 0),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.annotate("", xy=(-1.85, 0), xytext=(-1.1, 0),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.annotate("", xy=(0, 0.9), xytext=(0, 1.6),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
    ax.annotate("", xy=(0, -0.9), xytext=(0, -1.6),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
    ax.plot([0], [0], "o", color=SECONDARY, ms=5)
    ax.text(1.0, 0.2, "不稳定方向", fontsize=8.2, color=ORANGE)
    ax.text(-1.65, 1.0, "稳定方向", fontsize=8.2, color=GREEN)
    ax.set_title("鞍点：X 形，一进一出", fontsize=10)

    # 4) 极限环：r' = r(1 - r^2)
    ax = axes[3]
    f_lc = lambda x, y: (x * (1 - (x * x + y * y)) - y, y * (1 - (x * x + y * y)) + x)
    for x0, y0 in ((0.3, 0.0), (-0.2, 0.25), (1.9, 0.0), (1.3, -1.3), (-1.7, 0.8)):
        xs, ys = integrate(f_lc, x0, y0, dt=0.005, n=8000, r_min=0.001, r_max=2.6)
        ax.plot(xs, ys, color=PRIMARY, lw=1.3)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=SECONDARY, lw=2.2, label="极限环")
    ax.text(0.35, -0.55, "内侧向外卷", fontsize=8.5, color=PRIMARY)
    ax.text(-2.1, 1.55, "外侧向内卷", fontsize=8.5, color=PRIMARY)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("极限环：孤立闭合环，内外都靠拢", fontsize=10)

    for ax in axes:
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline(0, color=GREY, lw=0.7)
        lim = 2.3 if ax is axes[3] else 2.1
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("$x$")
        ax.set_ylabel("$\\dot{x}$")
        ax.grid(True, ls="--")
    return save(fig, "5.32", "phase-portraits", output_dir)


def _lyap_bowl(output_dir: Path | None = None) -> Path:
    """李雅普诺夫能量碗 V = x1^2 + x2^2：轨迹沿碗壁下降到原点。"""
    plt = setup_matplotlib()
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

    fig = plt.figure(figsize=(9.2, 4.4))
    ax3 = fig.add_subplot(1, 2, 1, projection="3d")
    ax2 = fig.add_subplot(1, 2, 2)

    g = np.linspace(-1.5, 1.5, 60)
    X1, X2 = np.meshgrid(g, g)
    V = X1**2 + X2**2

    ax3.plot_surface(X1, X2, V, cmap="Blues", alpha=0.55, linewidth=0, antialiased=True)
    ax3.contour(X1, X2, V, levels=[0.5, 1.0, 2.0, 3.0], zdir="z", offset=0,
                colors=[GREY], linewidths=0.8)

    t = np.linspace(0, 5, 700)
    r = 1.3 * np.exp(-0.5 * t)
    x1 = r * np.cos(2.0 * t)
    x2 = r * np.sin(2.0 * t)
    v = x1**2 + x2**2
    ax3.plot(x1, x2, v, color=SECONDARY, lw=2.2)
    ax3.scatter([x1[0]], [x2[0]], [v[0]], color=ORANGE, s=35)
    ax3.scatter([0], [0], [0], color=PRIMARY, s=45)
    ax3.text(x1[0], x2[0], v[0] + 0.6, "起点", fontsize=9, color=ORANGE)
    ax3.text2D(0.02, 0.90, "$V=x_1^2+x_2^2$", transform=ax3.transAxes, fontsize=10, color="#333333")
    ax3.text2D(0.62, 0.78, "沿碗壁下滑\n$dV/dt<0$", transform=ax3.transAxes,
               fontsize=9, color=SECONDARY)
    ax3.set_xlabel("$x_1$")
    ax3.set_ylabel("$x_2$")
    ax3.set_zlabel("$V$")
    ax3.set_title("能量碗：越靠近碗底 V 越小", fontsize=10)
    ax3.view_init(elev=28, azim=-55)

    cs = ax2.contour(X1, X2, V, levels=[0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0], cmap="Blues")
    ax2.clabel(cs, inline=True, fontsize=8, fmt="%.1f")
    ax2.plot(x1, x2, color=SECONDARY, lw=2.0)
    ax2.plot([x1[0]], [x2[0]], "o", color=ORANGE, ms=6)
    ax2.plot([0], [0], "o", color=PRIMARY, ms=7)
    ax2.annotate("起点：V 大", xy=(x1[0], x2[0]), xytext=(-1.85, 1.45), fontsize=9,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("碗底：V=0", xy=(0, 0), xytext=(0.45, -1.65), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(-1.9, -1.9, "每走一步都穿向更低的等高线", fontsize=8.5, color="#333333")
    ax2.set_xlim(-2, 2)
    ax2.set_ylim(-2.1, 2)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_xlabel("$x_1$")
    ax2.set_ylabel("$x_2$")
    ax2.set_title("等高线投影：轨迹单调下坡", fontsize=10)
    return save(fig, "5.32", "lyap-bowl", output_dir)


def _nonlinear_vs_linear(output_dir: Path | None = None) -> Path:
    """与线性系统的本质区别：大信号削顶、叠加原理失效。"""
    fig, axes = panel_grid(3, width=3.8, height=3.3)

    # 1) 饱和特性曲线
    ax = axes[0]
    x = np.linspace(-1.2, 1.2, 800)
    ax.plot(x, np.clip(2 * x, -1, 1), color=PRIMARY, lw=2.0)
    x_lin = np.linspace(-0.55, 0.55, 200)
    ax.plot(x_lin, 2 * x_lin, ls=":", color=GREY, lw=1.2)
    ax.axhline(1, color=GREY, ls="--", lw=0.8)
    ax.axhline(-1, color=GREY, ls="--", lw=0.8)
    ax.plot([0.3], [0.6], "o", color=GREEN, ms=6)
    ax.annotate("小信号：斜率 2", xy=(0.3, 0.6), xytext=(-1.22, 1.55), fontsize=8.2, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.plot([0.9], [1.0], "o", color=ORANGE, ms=6)
    ax.annotate("大信号：削顶限幅", xy=(0.9, 1.0), xytext=(1.22, -1.55), fontsize=8.2,
                color=ORANGE, ha="right", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("理想线性 2x", xy=(-0.35, -0.7), xytext=(-1.22, -0.65), fontsize=8.2, color=GREY,
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
    ax.text(-1.15, 0.45, "线性区", fontsize=9, color=PRIMARY)
    ax.text(0.55, 0.45, "饱和区", fontsize=9, color=SECONDARY)
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.85, 1.85)
    ax.set_xlabel("输入")
    ax.set_ylabel("输出")
    ax.grid(True, ls="--")
    ax.set_title("特性曲线：大信号进入饱和", fontsize=10)

    # 2) 小信号与大信号时域响应
    t = np.linspace(0, 2, 800)
    s = np.sin(2 * np.pi * t)
    ax = axes[1]
    ax.plot(t, 0.3 * s, ls="--", color=PRIMARY, lw=1.0, alpha=0.75)
    ax.plot(t, np.clip(2 * 0.3 * s, -1, 1), color=PRIMARY, lw=1.8,
            label="小信号：0.3 入，0.6 出")
    ax.plot(t, 0.6 * s, ls="--", color=SECONDARY, lw=1.0, alpha=0.75)
    ax.plot(t, np.clip(2 * 0.6 * s, -1, 1), color=SECONDARY, lw=1.8,
            label="大信号：0.6 入，削顶")
    ax.axhline(1, color=GREY, ls=":", lw=0.8)
    ax.axhline(-1, color=GREY, ls=":", lw=0.8)
    ax.text(0.05, 1.25, "虚线：输入   实线：输出", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 2)
    ax.set_ylim(-2.0, 1.55)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax.set_title("时域：大信号削顶、增益骤降", fontsize=10)

    # 3) 叠加原理失效
    ax = axes[2]
    y_whole = np.clip(2 * (0.6 * s), -1, 1)
    y_parts = np.clip(2 * 0.3 * s, -1, 1) + np.clip(2 * 0.3 * s, -1, 1)
    ax.plot(t, y_whole, color=PRIMARY, lw=1.8, label=r"响应($x_1+x_2$)：削顶")
    ax.plot(t, y_parts, color=SECONDARY, lw=1.8, ls="--",
            label=r"响应($x_1$)+响应($x_2$)：未削顶")
    ax.axhline(1, color=GREY, ls=":", lw=0.8)
    ax.axhline(-1, color=GREY, ls=":", lw=0.8)
    ax.text(0.05, -1.65, r"两者不等 $\to$ 叠加原理失效", fontsize=8.8, color="#333333")
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.9, 2.1)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("响应")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.2)
    ax.set_title("叠加失效：整体响应不等于各自响应之和", fontsize=9.5)
    return save(fig, "5.32", "nonlinear-vs-linear", output_dir)


def _df_example_waves(output_dir: Path | None = None) -> Path:
    """走一遍：K=3 收敛、K=6 临界、K=12 自激（数值积分饱和反馈闭环）。"""

    def simulate(K: float, y0: float, t_end: float = 30.0, dt: float = 0.004):
        n = int(t_end / dt)
        ts = np.arange(n + 1) * dt
        ys = np.zeros(n + 1)
        y, v, a = y0, 0.0, 0.0
        ys[0] = y
        for i in range(n):
            def f(yy, vv, aa):
                return vv, aa, -K * np.clip(yy, -1.0, 1.0) - 3.0 * aa - 2.0 * vv

            k1 = f(y, v, a)
            k2 = f(y + dt / 2 * k1[0], v + dt / 2 * k1[1], a + dt / 2 * k1[2])
            k3 = f(y + dt / 2 * k2[0], v + dt / 2 * k2[1], a + dt / 2 * k2[2])
            k4 = f(y + dt * k3[0], v + dt * k3[1], a + dt * k3[2])
            y += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            v += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            a += dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
            ys[i + 1] = y
        return ts, ys

    fig, axes = panel_grid(3, width=3.8, height=3.2)
    cases = [
        (3.0, 1.0, r"$K=3<6$：振荡收敛", r"$|G(j\sqrt{2})|=0.5<1$", PRIMARY),
        (6.0, 0.5, r"$K=6=K_c$：临界等幅", r"$|G(j\sqrt{2})|=1$", ORANGE),
        (12.0, 0.2, r"$K=12>6$：自激极限环", r"$|G(j\sqrt{2})|=2$", SECONDARY),
    ]
    for ax, (K, y0, title, note, color) in zip(axes, cases):
        ts, ys = simulate(K, y0)
        ax.plot(ts, ys, color=color, lw=1.5)
        ax.axhline(1, color=GREY, ls=":", lw=0.8)
        ax.axhline(-1, color=GREY, ls=":", lw=0.8)
        ax.text(0.5, 2.55, note, fontsize=9, color=color)
        ax.set_xlim(0, 30)
        ax.set_ylim(-3.6, 3.1)
        ax.set_xlabel("时间 t (s)")
        ax.set_ylabel("输出 y")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=10)
    axes[2].text(0.8, -3.25, r"极限环幅值 $X\approx2.5$" + "\n" + r"周期 $T\approx4.4$ s",
                 fontsize=8.5, color=SECONDARY)
    return save(fig, "5.32", "df-example-waves", output_dir)


def _df_flow(output_dir: Path | None = None) -> Path:
    """描述函数法应用流程：画两条曲线 -> 看交不交 -> 读幅频或消除自激。"""
    nodes = flow_nodes([
        ("s0", "1 写出线性部分 G(jw)\n与非线性描述函数 N(X)", "start"),
        ("s1", "2 同图绘制 G(jw)\n与 -1/N(X) 轨线", "box"),
        ("d0", "3 两曲线相交吗？", "decision"),
        ("s2", "4 有交点：存在极限环\n由交点读出幅值 X 与频率 w", "box"),
        ("s3", "4 无交点：无非线性\n自持振荡", "end"),
        ("s4", "5 消除自激：加补偿改变 G(jw)\n让两曲线不相交", "box"),
    ])
    edges = [
        ("s0", "s1"),
        ("s1", "d0"),
        ("d0", "s2", "有"),
        ("d0", "s3", "无"),
        ("s2", "s4", "想消除"),
        ("s4", "s1", "重新画图", {"style": "dashed"}),
    ]
    dot = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={"ranksep": "0.42", "nodesep": "0.3",
                     "label": "描述函数法应用流程：画两条曲线，看交不交", "labelloc": "t", "fontsize": "14"},
    )
    return save_dot(dot, "5.32", "df-flow", output_dir)


def _lyap_linear_check(output_dir: Path | None = None) -> Path:
    """说明性运用：同一个 V=x^2，看 dV/dt 符号就能判稳定（无需解方程）。"""
    fig, axes = panel_grid(2, width=4.4, height=3.4)
    t = np.linspace(0, 3, 500)
    x_stable = np.exp(-t)
    x_unstable = np.exp(t)
    x_cubic = 1.0 / np.sqrt(1 + 2 * t)

    ax = axes[0]
    ax.plot(t, x_stable, color=PRIMARY, lw=1.8, label=r"$\dot{x}=-x$（a=-1）")
    ax.plot(t, x_unstable, color=SECONDARY, lw=1.8, label=r"$\dot{x}=+x$（a=+1）")
    ax.plot(t, x_cubic, color=GREEN, lw=1.8, ls="--", label=r"$\dot{x}=-x^3$（非线性）")
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 5.0)
    ax.set_xlabel("时间 t (s)")
    ax.set_ylabel("状态 x(t)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("三种系统从 x(0)=1 出发", fontsize=10)

    ax = axes[1]
    v_stable = x_stable**2
    v_unstable = x_unstable**2
    v_cubic = x_cubic**2
    ax.plot(t, v_stable, color=PRIMARY, lw=1.8, label=r"$\dot{V}=2ax^2<0$")
    ax.plot(t, v_unstable, color=SECONDARY, lw=1.8, label=r"$\dot{V}=2ax^2>0$")
    ax.plot(t, v_cubic, color=GREEN, lw=1.8, ls="--", label=r"$\dot{V}=-2x^4<0$")
    ax.annotate("V 单调下降\n渐近稳定", xy=(1.0, np.exp(-2)), xytext=(1.25, 1.7), fontsize=8.5,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 5.2)
    ax.set_xlabel("时间 t (s)")
    ax.set_ylabel("候选函数 V=x^2")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("只看 V 的导数符号，不必解方程", fontsize=10)
    return save(fig, "5.32", "lyap-linear-check", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _nonlinear_shapes(output_dir),
        _robust_loop(output_dir),
        _df_intersection(output_dir),
        _phase_portraits(output_dir),
        _lyap_bowl(output_dir),
        _nonlinear_vs_linear(output_dir),
        _df_example_waves(output_dir),
        _df_flow(output_dir),
        _lyap_linear_check(output_dir),
    ]
