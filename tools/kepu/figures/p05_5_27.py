"""5.27 根轨迹法：二阶系统闭环极点随增益移动。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.27"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    K = np.linspace(0.0, 40.0, 1600)
    disc = 4.0 - K + 0j
    root = np.sqrt(disc)
    s1 = -2.0 + root
    s2 = -2.0 - root

    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(-2, color=ACCENT, lw=1.0, linestyle="--", alpha=0.8)

    ax.plot(s1.real, s1.imag, color=PRIMARY, lw=2.0, label="分支 1（$s_1$）")
    ax.plot(s2.real, s2.imag, color=SECONDARY, lw=2.0, label="分支 2（$s_2$）")

    # 开环极点
    for p in (0.0, -4.0):
        ax.plot(p, 0, "x", color=OKABE_ITO["black"], ms=11, mew=2.2, zorder=5)
    ax.annotate("开环极点 $p=0$", xy=(0, 0), xytext=(-1.4, 0.85),
                fontsize=9.5, arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.annotate("开环极点 $p=-4$", xy=(-4, 0), xytext=(-4.9, 0.85),
                fontsize=9.5, arrowprops=dict(arrowstyle="->", lw=0.9))

    # 分离点与会合方向
    ax.plot(-2, 0, "o", color=ACCENT, ms=8, zorder=6)
    ax.annotate("分离点 $s=-2$（$K=4$）", xy=(-2, 0), xytext=(-1.75, 1.35),
                fontsize=9.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.1))

    # 增益增大方向
    ax.annotate("", xy=(-2, 2.35), xytext=(-2, 1.55),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(-1.85, 2.55, "$K\\uparrow$", color=PRIMARY, fontsize=10)
    ax.annotate("", xy=(0, 0.35), xytext=(-0.55, 0.12),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.4))
    ax.annotate("", xy=(-4, 0.35), xytext=(-3.45, 0.12),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))

    ax.set_xlim(-5.2, 1.0)
    ax.set_ylim(-3.4, 3.4)
    ax.set_xlabel("实部 $\\sigma$")
    ax.set_ylabel("虚部 $j\\omega$")
    ax.set_title("二阶系统 $G=K/(s(s+4))$ 的根轨迹\n两极点相向而行，在 $-2$ 分离后沿垂线上升",
                 fontsize=11.5)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()

    existing = save_svg(fig, "5.27", "root-locus-gain", output_dir)
    return [
        existing,
        _concept(output_dir),
        _vectors(output_dir),
        _six_rules(output_dir),
        _critical_gain(output_dir),
        _param_effects(output_dir),
        _design(output_dir),
        _design_flow(output_dir),
        _zero_pull(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.27）：相角/幅值条件、六条规则、算例、参数影响、设计
# ---------------------------------------------------------------------------

import itertools  # noqa: E402

from matplotlib.patches import Arc  # noqa: E402

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
)


def _locus_branches(poles, zeros=(), k_max=500.0):
    """按增益连续追踪根轨迹分支：每个 K 用最近邻置换匹配上一组根。"""
    den = np.poly(poles)
    num = np.poly(zeros) if len(zeros) else np.array([1.0])
    num_pad = np.concatenate([np.zeros(len(den) - len(num)), num])
    k_lin = np.linspace(0.0, min(5.0, k_max), 800)
    k_log = np.logspace(np.log10(max(k_lin[-1], 1e-3)), np.log10(k_max), 900)
    ks = np.concatenate([k_lin, k_log[1:]])
    roots = np.roots(den)
    branches = [[r] for r in roots]
    prev = roots.copy()
    n = len(roots)
    perms = list(itertools.permutations(range(n)))
    for k in ks[1:]:
        rts = np.roots(den + k * num_pad)
        best_cost, best_perm = None, None
        for perm in perms:
            cost = sum(abs(rts[perm[i]] - prev[i]) for i in range(n))
            if best_cost is None or cost < best_cost:
                best_cost, best_perm = cost, perm
        new_prev = np.empty(n, dtype=complex)
        for i in range(n):
            r = rts[best_perm[i]]
            branches[i].append(r)
            new_prev[i] = r
        prev = new_prev
    return [np.array(b) for b in branches]


def _draw_locus(ax, poles, zeros=(), k_max=500.0, color=PRIMARY, lw=1.8, alpha=1.0, ls="-"):
    for b in _locus_branches(poles, zeros, k_max):
        ax.plot(b.real, b.imag, color=color, lw=lw, alpha=alpha, ls=ls)
    for p in poles:
        ax.plot(p, 0, "x", color="#222222", ms=10, mew=2.2, zorder=5)
    for z in zeros:
        ax.plot(z, 0, "o", mfc="none", mec=SKY, ms=10, mew=2.0, zorder=5)


def _step_response(num, den, t):
    """用可控标准型 + 四阶龙格库塔求单位阶跃响应（不依赖 scipy）。"""
    num = np.asarray(num, float)
    den = np.asarray(den, float)
    n = len(den) - 1
    den = den / den[0]
    a = den[1:][::-1]
    num_pad = np.zeros(n)
    nz = np.trim_zeros(num, "f")
    for i, v in enumerate(nz[::-1]):
        if i < n:
            num_pad[i] = v
    A = np.zeros((n, n))
    B = np.zeros(n)
    A[:-1, 1:] = np.eye(n - 1)
    A[-1, :] = -a
    B[-1] = 1.0
    x = np.zeros(n)
    dt = t[1] - t[0]
    y = np.zeros_like(t)
    y[0] = num_pad @ x
    for i in range(1, len(t)):
        k1 = A @ x + B
        k2 = A @ (x + dt / 2 * k1) + B
        k3 = A @ (x + dt / 2 * k2) + B
        k4 = A @ (x + dt * k3) + B
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        y[i] = num_pad @ x
    return y


def _karrow(ax, p0, p1, color=PRIMARY):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))


def _concept(output_dir=None):
    """概念：K=2/20/30 时闭环极点沿轨迹移动，右侧对应三种阶跃响应。"""
    fig, axes = panel_grid(
        4, ncols=4, width=3.0, height=3.5, gridspec_kw={"width_ratios": [1.35, 1, 1, 1]}
    )
    ax = axes[0]
    ax.axhspan(0, 4, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -1, -4], [], k_max=120)
    marks = [
        (-0.4236 - 0.5497j, ORANGE, "$K=2$", (-1.75, -0.55)),
        (2j, SECONDARY, "$K=20$", (-1.45, 1.35)),
        (0.1553 + 2.3717j, PRIMARY, "$K=30$", (0.45, 2.85)),
    ]
    for s, c, lab, pos in marks:
        ax.plot([s.real], [s.imag], "o", color=c, ms=6, zorder=6)
        ax.annotate(
            lab,
            xy=(s.real, s.imag),
            xytext=pos,
            textcoords="data",
            fontsize=9,
            color=c,
            arrowprops=dict(arrowstyle="->", color=c, lw=0.8),
        )
    _karrow(ax, (-0.30, 1.00), (-0.16, 1.45))
    _karrow(ax, (-4.35, 0.0), (-4.85, 0.0))
    ax.text(0.68, -1.55, "右半平面\n失稳区", color=GREY, fontsize=8.5, ha="center")
    ax.text(-4.9, 0.45, "× 起点（$K=0$）", color="#222222", fontsize=8.5)
    ax.set_xlim(-5.2, 1.2)
    ax.set_ylim(-3.2, 3.2)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("根轨迹：极点随 $K$ 移动", fontsize=10)
    ax.grid(True, ls=":")

    t = np.linspace(0, 12, 4801)
    cases = [
        (2, ORANGE, "K=2：极点 $-0.42\\pm j0.55$\n振荡衰减", (-0.1, 1.3), (-0.1, 1.3)),
        (20, SECONDARY, "K=20：极点 $\\pm j2$\n等幅振荡", (-0.2, 2.2), (-0.2, 2.2)),
        (30, PRIMARY, "K=30：极点 $+0.16\\pm j2.37$\n振幅增大（发散）", (-4.5, 7.5), (-4.5, 7.5)),
    ]
    for ax_s, (K, c, title, ylim, _) in zip(axes[1:], cases):
        y = _step_response([K], [1, 5, 4, K], t)
        ax_s.plot(t, y, color=c, lw=1.8)
        ax_s.axhline(1, color=GREY, ls="--", lw=0.9)
        ax_s.set_xlim(0, 12)
        ax_s.set_ylim(*ylim)
        ax_s.set_xlabel("时间 (s)")
        ax_s.set_ylabel("输出 y")
        ax_s.grid(True, ls="--")
        ax_s.set_title(title, fontsize=9.5)

    fig.suptitle("增益 $K$ 推着闭环极点沿轨迹走，阶跃波形随之从衰减振荡变成发散", fontsize=11.5)
    return save(fig, "5.27", "root-locus-concept", output_dir)


def _vectors(output_dir=None):
    """相角/幅值条件：G=K(s+8)/[s(s+4)]，试探点 s=-4+j4 对应 K=4。"""
    fig, axes = panel_grid(
        2, width=5.1, height=4.2, gridspec_kw={"width_ratios": [1.3, 1.0]}
    )
    ax = axes[0]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for b in _locus_branches([0, -4], [-8], k_max=80):
        ax.plot(b.real, b.imag, color=GREY, lw=1.0, ls="--", alpha=0.7)
    for p in (0, -4):
        ax.plot(p, 0, "x", color="#222222", ms=10, mew=2.2, zorder=5)
    ax.plot(-8, 0, "o", mfc="none", mec=SKY, ms=10, mew=2.0, zorder=5)
    sx, sy = -4.0, 4.0
    ax.plot([sx], [sy], "o", color=SECONDARY, ms=6, zorder=6)
    ax.annotate("", xy=(sx, sy), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    ax.annotate("", xy=(sx, sy), xytext=(-4, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    ax.annotate("", xy=(sx, sy), xytext=(-8, 0), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.5))
    ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=0, theta2=135, color=ORANGE, lw=1.0))
    ax.add_patch(Arc((-4, 0), 1.0, 1.0, theta1=0, theta2=90, color=ORANGE, lw=1.0))
    ax.add_patch(Arc((-8, 0), 1.0, 1.0, theta1=0, theta2=45, color=GREEN, lw=1.0))
    ax.text(-2.55, 1.15, "$|s|=4\\sqrt{2}$\n$\\angle=135^\\circ$", color=ORANGE, fontsize=9, ha="center")
    ax.text(-3.85, 2.55, "$|s+4|=4$\n$\\angle=90^\\circ$", color=ORANGE, fontsize=9, ha="left")
    ax.text(-6.9, 2.45, "$|s+8|=4\\sqrt{2}$\n$\\angle=45^\\circ$", color=GREEN, fontsize=9, ha="center")
    ax.text(0.1, -0.55, "$p_1=0$", fontsize=9, ha="left")
    ax.text(-4.0, -0.55, "$p_2=-4$", fontsize=9, ha="center")
    ax.text(-8.0, -0.55, "$z=-8$", fontsize=9, ha="center")
    ax.text(-3.8, 4.25, "试探点 $s=-4+j4$", color=SECONDARY, fontsize=9.5)
    ax.set_xlim(-9.0, 0.9)
    ax.set_ylim(-1.0, 5.3)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("把极、零点连到试探点 $s$", fontsize=10)
    ax.grid(True, ls=":")

    axr = axes[1]
    axr.axis("off")
    axr.set_xlim(0, 1)
    axr.set_ylim(0, 1)
    msg = (
        "相角条件：判定“在不在”\n"
        "$\\angle(s+8)-\\angle s-\\angle(s+4)$\n"
        "$=45^\\circ-135^\\circ-90^\\circ$\n"
        "$=-180^\\circ$，是 $180^\\circ$ 的奇数倍，满足\n\n"
        "幅值条件：算出 $K$ 多大\n"
        "$K=\\frac{|s|\\cdot|s+4|}{|s+8|}$\n"
        "$=\\frac{4\\sqrt{2}\\times4}{4\\sqrt{2}}=4$"
    )
    axr.text(
        0.04,
        0.96,
        msg,
        fontsize=10.5,
        va="top",
        linespacing=1.75,
        bbox=dict(boxstyle="round,pad=0.55", facecolor="#F7F9FC", edgecolor=GREY),
    )
    axr.set_title("两条条件怎么用", fontsize=10)
    return save(fig, "5.27", "root-locus-vectors", output_dir)


def _six_rules(output_dir=None):
    """六条规则标注：G=K(s+2)/[s(s+1)(s+3)(s+4)]。"""
    fig, axes = panel_grid(1, width=7.6, height=5.4)
    ax = axes[0]
    ax.axhspan(0, 4.6, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for x0, x1 in ((-6.5, -4), (-3, -2), (-1, 0)):
        ax.plot([x0, x1], [0, 0], color=PRIMARY, lw=7, alpha=0.18, solid_capstyle="butt", zorder=1)
    r = 4.5 / np.sin(np.deg2rad(60))
    for ang in (60, -60):
        ax.plot(
            [-2, -2 + r * np.cos(np.deg2rad(ang))],
            [0, r * np.sin(np.deg2rad(ang))],
            color=ORANGE,
            ls="--",
            lw=1.2,
            zorder=2,
        )
    ax.plot([-6.5, -2], [0, 0], color=ORANGE, ls="--", lw=1.2, zorder=2)
    _draw_locus(ax, [0, -1, -3, -4], [-2], k_max=300)

    sep = -0.4976
    ax.plot([sep], [0], "o", color=ACCENT, ms=7, zorder=6)
    ax.annotate(
        "分离点 $s\\approx-0.50$\n（$K\\approx1.46$）",
        xy=(sep, 0),
        xytext=(-3.3, -2.0),
        fontsize=8.5,
        color=ACCENT,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9),
    )
    cross = 2.574
    ax.plot([0], [cross], "o", color=SECONDARY, ms=6, zorder=6)
    ax.plot([0], [-cross], "o", color=SECONDARY, ms=6, zorder=6)
    ax.annotate(
        "虚轴交点 $\\pm j2.57$\n（$K\\approx41$）",
        xy=(0, cross),
        xytext=(0.35, 2.05),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    _karrow(ax, (-0.32, 1.20), (-0.22, 1.60))
    _karrow(ax, (-4.35, 0.0), (-4.85, 0.0))
    _karrow(ax, (-2.75, 0.0), (-2.35, 0.0))
    _karrow(ax, (-0.85, 0.0), (-0.65, 0.0))
    ax.text(-4.0, -0.62, "起点（$K=0$）", fontsize=8.5, ha="center")
    ax.text(-2.0, -0.62, "终点：零点 -2", fontsize=8.5, ha="center")
    ax.text(-2.5, 0.55, "实轴段（粗线）", color=PRIMARY, fontsize=8.5, ha="center")
    ax.text(-6.4, 4.0, "渐近线：$\\sigma_a=-2$\n$\\theta_a=\\pm60^\\circ,180^\\circ$", color=ORANGE, fontsize=9, va="top")
    ax.text(1.45, 0.65, "右半平面\n失稳区", color=SECONDARY, fontsize=8.5, ha="center")
    ax.set_xlim(-6.5, 2.6)
    ax.set_ylim(-4.4, 4.4)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("六条规则读一张图：4 极点 1 零点的根轨迹", fontsize=11)
    ax.grid(True, ls=":")
    return save(fig, "5.27", "root-locus-six-rules", output_dir)


def _critical_gain(output_dir=None):
    """算一遍：G=K/[s(s+1)(s+4)]，Kc=20、w=2 rad/s，旁配 K=10 与 K=30 的阶跃响应。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 4.7))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], hspace=0.58, wspace=0.28)
    ax = fig.add_subplot(gs[:, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 1])

    ax.axhspan(0, 4, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -1, -4], [], k_max=150)
    sa = -5.0 / 3.0
    r = 3.6 / np.sin(np.deg2rad(60))
    for ang in (60, -60):
        ax.plot(
            [sa, sa + r * np.cos(np.deg2rad(ang))],
            [0, r * np.sin(np.deg2rad(ang))],
            color=ORANGE,
            ls="--",
            lw=1.2,
        )
    ax.plot([-5.4, sa], [0, 0], color=ORANGE, ls="--", lw=1.2)
    ax.annotate(
        "渐近线：$\\sigma_a=-5/3$\n$\\theta_a=\\pm60^\\circ,180^\\circ$",
        xy=(-0.95, 1.24),
        xytext=(-5.2, 2.55),
        fontsize=9,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.plot([-0.4648], [0], "o", color=ACCENT, ms=7, zorder=6)
    ax.annotate(
        "分离点\n$s\\approx-0.465$\n（$K\\approx0.88$）",
        xy=(-0.4648, 0),
        xytext=(-3.9, 1.5),
        fontsize=8.5,
        color=ACCENT,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9),
    )
    ax.plot([0, 0], [2, -2], "o", color=SECONDARY, ms=6, zorder=6)
    ax.annotate(
        "虚轴交点 $s=\\pm j2$\n$K_c=20$",
        xy=(0, 2),
        xytext=(0.3, 2.55),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    _karrow(ax, (-0.33, 0.95), (-0.18, 1.50))
    _karrow(ax, (-0.33, -0.95), (-0.18, -1.50))
    _karrow(ax, (-4.35, 0.0), (-4.85, 0.0))
    ax.text(1.55, -2.85, "右半平面\n失稳区", color=SECONDARY, fontsize=8.5, ha="center")
    ax.text(
        -5.25,
        -3.15,
        "幅值条件校核（$s=j2$）：\n$K=|j2|\\cdot|1+j2|\\cdot|4+j2|$\n$=2\\times\\sqrt{5}\\times2\\sqrt{5}=20$",
        fontsize=8.5,
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#F7F9FC", edgecolor=GREY),
    )
    ax.set_xlim(-5.4, 2.8)
    ax.set_ylim(-3.6, 3.6)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("三阶系统 $G=K/[s(s+1)(s+4)]$ 的根轨迹", fontsize=10.5)
    ax.grid(True, ls=":")

    t = np.linspace(0, 12, 4801)
    for axs, K, title, ylim, c in (
        (ax1, 10, "K=10（< $K_c$）：振荡衰减\n极点 $-0.20\\pm j1.46$", (-0.2, 1.8), PRIMARY),
        (ax2, 30, "K=30（> $K_c$）：振幅增大（发散）\n极点 $+0.16\\pm j2.37$", (-4.5, 7.5), SECONDARY),
    ):
        y = _step_response([K], [1, 5, 4, K], t)
        axs.plot(t, y, color=c, lw=1.8)
        axs.axhline(1, color=GREY, ls="--", lw=0.9)
        axs.set_xlim(0, 12)
        axs.set_ylim(*ylim)
        axs.set_ylabel("输出 y")
        axs.grid(True, ls="--")
        axs.set_title(title, fontsize=9.5)
    ax1.set_xlabel("")
    ax1.tick_params(labelbottom=False)
    ax2.set_xlabel("时间 (s)")
    fig.tight_layout()
    return save(fig, "5.27", "root-locus-critical-gain", output_dir)


def _param_effects(output_dir=None):
    """参数影响三联：原系统、加零点 s=-2、加极点 s=-2。"""
    fig, axes = panel_grid(3, width=3.9, height=3.9)

    ax = axes[0]
    ax.axhspan(0, 4, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -1, -4], [], k_max=150)
    ax.plot([0], [2], "o", color=SECONDARY, ms=6, zorder=6)
    ax.annotate(
        "穿越虚轴\n$K_c=20$",
        xy=(0, 2),
        xytext=(-2.9, 2.55),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8),
    )
    _karrow(ax, (-0.33, 0.95), (-0.18, 1.50))
    ax.set_title("原系统：3 个极点\n轨迹穿越虚轴", fontsize=10)

    ax = axes[1]
    ax.axhspan(0, 4, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -1, -4], [-2], k_max=400)
    ax.plot([-1.5, -1.5], [-3.2, 3.2], color=ORANGE, ls="--", lw=1.1)
    ax.text(-4.95, 2.55, "渐近线\n$\\sigma_a=-1.5$\n$\\theta_a=\\pm90^\\circ$", color=ORANGE, fontsize=8.5, va="top")
    ax.text(0.75, 1.7, "不再\n穿越\n虚轴", color=ACCENT, fontsize=8.5, ha="center")
    _karrow(ax, (-0.75, 1.5), (-0.65, 2.1))
    ax.set_title("加零点 $s=-2$\n轨迹左弯，任意 $K>0$ 稳定", fontsize=10)

    ax = axes[2]
    ax.axhspan(0, 4, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for b in _locus_branches([0, -1, -4], [], k_max=150):
        ax.plot(b.real, b.imag, color=GREY, lw=1.0, ls="--", alpha=0.65)
    _draw_locus(ax, [0, -1, -2, -4], [], k_max=150)
    ax.plot([0], [1.069], "o", color=SECONDARY, ms=6, zorder=6)
    ax.annotate(
        "穿越虚轴\n$K_c\\approx14.7$",
        xy=(0, 1.069),
        xytext=(-2.9, 2.35),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8),
    )
    ax.text(-5.0, -2.9, "灰虚线：原三阶系统", color=GREY, fontsize=8.0)
    ax.set_title("加极点 $s=-2$\n轨迹右移，临界增益变小", fontsize=10)

    for ax in axes:
        ax.set_xlim(-5.2, 1.8)
        ax.set_ylim(-3.2, 3.2)
        ax.set_aspect("equal")
        ax.set_xlabel("实轴 $\\sigma$")
        ax.set_ylabel("虚轴 $j\\omega$")
        ax.grid(True, ls=":")
    return save(fig, "5.27", "root-locus-param-effects", output_dir)


def _design(output_dir=None):
    """设计：G=K/[s(s+4)]，期望极点 s0=-2+j2 落在轨迹上，幅值条件得 K=8。"""
    fig, axes = panel_grid(
        2, width=5.0, height=4.0, gridspec_kw={"width_ratios": [1.15, 1.0]}
    )
    ax = axes[0]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -4], [], k_max=200)
    ax.plot([-2], [0], "o", color=ACCENT, ms=5, zorder=6)
    sx, sy = -2.0, 2.0
    ax.plot([sx], [sy], "*", color=SECONDARY, ms=13, zorder=7)
    ax.plot([sx], [-sy], "*", color=SECONDARY, ms=9, alpha=0.4, zorder=6)
    ax.annotate("", xy=(sx, sy), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax.annotate("", xy=(sx, sy), xytext=(-4, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=135, theta2=180, color=GREEN, lw=1.1))
    ax.text(-0.95, 1.55, "$|s_0|=2\\sqrt{2}$", color=ORANGE, fontsize=9, ha="left")
    ax.text(-3.1, 1.5, "$|s_0+4|=2\\sqrt{2}$", color=ORANGE, fontsize=9, ha="right")
    ax.text(-0.75, 0.35, "$45^\\circ$", color=GREEN, fontsize=8.5, ha="center")
    ax.text(0.2, -0.35, "与负实轴夹角 $45^\\circ$\n$\\zeta=0.707$", color=GREEN, fontsize=8.5, ha="left")
    ax.text(-1.85, 2.45, "期望极点 $s_0=-2+j2$", color=SECONDARY, fontsize=9.5)
    ax.text(
        -4.65,
        -1.2,
        "幅值条件：\n$K=|s_0|\\cdot|s_0+4|$\n$=2\\sqrt{2}\\times2\\sqrt{2}=8$",
        fontsize=9,
        va="top",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F7F9FC", edgecolor=GREY),
    )
    ax.set_xlim(-4.8, 1.8)
    ax.set_ylim(-3.4, 3.4)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("期望极点落在轨迹上，用幅值条件定 $K$", fontsize=10)
    ax.grid(True, ls=":")

    t = np.linspace(0, 6, 3001)
    y = _step_response([8], [1, 4, 8], t)
    axs = axes[1]
    axs.plot(t, y, color=PRIMARY, lw=1.9)
    axs.axhline(1, color=GREY, ls="--", lw=0.9)
    axs.axhspan(0.98, 1.02, color=GREEN, alpha=0.12, lw=0)
    axs.plot([1.57], [1.0432], "o", color=SECONDARY, ms=5, zorder=6)
    axs.annotate(
        "峰值 1.043\n超调 4.3%",
        xy=(1.57, 1.0432),
        xytext=(2.3, 0.82),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    axs.set_xlim(0, 6)
    axs.set_ylim(0, 1.16)
    axs.set_xlabel("时间 (s)")
    axs.set_ylabel("输出 y")
    axs.grid(True, ls="--")
    axs.set_title("$K=8$ 的阶跃响应：$\\zeta\\approx0.707$\n绿色带为 2% 误差带", fontsize=10)
    return save(fig, "5.27", "root-locus-design", output_dir)


def _design_flow(output_dir=None):
    """设计工作流：时域指标 -> 期望极点 -> 画根轨迹 -> 在/不在 -> 求 K 或加零点。"""
    nodes = flow_nodes(
        [
            ("s0", "时域指标\n（超调量、调节时间）", "start"),
            ("s1", "换算阻尼比与自然频率", "box"),
            ("s2", "定出期望主导极点 s0", "box"),
            ("s3", "画原系统根轨迹", "box"),
            ("d0", "s0 在轨迹上？", "decision"),
            ("s4", "用幅值条件求 K\n（到各极零点距离之比）", "box"),
            ("s5", "校验其余极点\n并仿真波形", "end"),
            ("s6", "加校正零点\n把轨迹拉过 s0", "box"),
        ]
    )
    edges = [
        ("s0", "s1"),
        ("s1", "s2"),
        ("s2", "s3"),
        ("s3", "d0"),
        ("d0", "s4", "在"),
        ("s4", "s5"),
        ("d0", "s6", "不在"),
        ("s6", "s3", "重塑后重画", {"style": "dashed"}),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.42", "nodesep": "0.3"})
    return save_dot(dot, "5.27", "root-locus-design-flow", output_dir)


def _zero_pull(output_dir=None):
    """增加零点为何拉轨迹：G=K(s+2)/[s(s+1)(s+4)]，试探点 s=-1+j*sqrt(3) 对应 K=6。"""
    fig, axes = panel_grid(
        2, width=4.9, height=4.1, gridspec_kw={"width_ratios": [1.25, 1.0]}
    )
    ax = axes[0]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    _draw_locus(ax, [0, -1, -4], [-2], k_max=300)
    sx, sy = -1.0, np.sqrt(3.0)
    ax.plot([sx], [sy], "o", color=SECONDARY, ms=6, zorder=7)
    ax.annotate("", xy=(sx, sy), xytext=(-2, 0), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
    for p in (0, -1, -4):
        ax.annotate("", xy=(sx, sy), xytext=(p, 0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.3))
    ax.add_patch(Arc((0, 0), 1.0, 1.0, theta1=0, theta2=120, color=ORANGE, lw=1.0))
    ax.add_patch(Arc((-1, 0), 0.7, 0.7, theta1=0, theta2=90, color=ORANGE, lw=1.0))
    ax.add_patch(Arc((-4, 0), 1.0, 1.0, theta1=0, theta2=30, color=ORANGE, lw=1.0))
    ax.add_patch(Arc((-2, 0), 0.8, 0.8, theta1=0, theta2=60, color=GREEN, lw=1.1))
    ax.text(0.28, 0.42, "$120^\\circ$", color=ORANGE, fontsize=8.5)
    ax.text(-0.72, 0.25, "$90^\\circ$", color=ORANGE, fontsize=8.5, ha="left")
    ax.text(-3.35, 0.10, "$30^\\circ$", color=ORANGE, fontsize=8.5)
    ax.text(-1.55, 0.16, "$60^\\circ$", color=GREEN, fontsize=8.5)
    ax.text(-0.75, 2.2, "试探点 $s=-1+j\\sqrt{3}$\n（$K=6$）", color=SECONDARY, fontsize=9, ha="left")
    ax.text(
        -4.4,
        2.85,
        "橙：极点向量（相角取负）\n绿：零点向量（相角取正）",
        fontsize=8.2,
        va="top",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F9FC", edgecolor=GREY),
    )
    ax.set_xlim(-4.6, 0.9)
    ax.set_ylim(-0.8, 3.0)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("同一试探点：极点减相角，零点加相角", fontsize=10)
    ax.grid(True, ls=":")

    axr = axes[1]
    axr.set_xlim(-2.5, 2.0)
    axr.set_ylim(-270, 0)
    axr.axhline(-180, color=SECONDARY, ls="--", lw=1.2)
    axr.text(-2.45, -5, "相角条件：$180^\\circ$ 的奇数倍", color=SECONDARY, fontsize=8.5, va="top")
    axr.bar(0, 120, bottom=-120, width=0.5, color=ORANGE, alpha=0.75)
    axr.bar(0, 90, bottom=-210, width=0.5, color=ORANGE, alpha=0.55)
    axr.bar(0, 30, bottom=-240, width=0.5, color=ORANGE, alpha=0.35)
    axr.annotate(
        "",
        xy=(0, -180),
        xytext=(0, -240),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.2),
    )
    axr.text(-0.35, -60, "$p=0$: $-120^\\circ$", fontsize=8.5, ha="right", va="center")
    axr.text(-0.35, -165, "$p=-1$: $-90^\\circ$", fontsize=8.5, ha="right", va="center")
    axr.text(-0.35, -225, "$p=-4$: $-30^\\circ$", fontsize=8.5, ha="right", va="center")
    axr.text(0.35, -205, "$+60^\\circ$\n零点 $z=-2$", color=GREEN, fontsize=8.5, ha="left", va="center")
    axr.text(0.35, -255, "无零点：$-240^\\circ$\n（差 $60^\\circ$）", fontsize=8.0, ha="left", va="center")
    axr.set_yticks([-240, -180, -120, -60, 0])
    axr.set_xticks([])
    axr.set_ylabel("累计相角 ($^\\circ$)")
    axr.grid(True, axis="y", ls="--")
    axr.set_title("相角账本：零点把总和补到 $-180^\\circ$", fontsize=10)
    return save(fig, "5.27", "root-locus-zero-pull", output_dir)
