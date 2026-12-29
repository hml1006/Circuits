"""5.2 离散时间信号与系统：卷积图解法与一阶递归稳定性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.2"]


def _stem(ax, n, v, color):
    markerline, stemlines, _ = ax.stem(n, v, basefmt=" ")
    markerline.set_color(color)
    stemlines.set_color(color)
    stemlines.set_linewidth(1.4)
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
    ax.grid(True, linestyle="--", axis="y")


def _convolution(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    x = np.array([1.0, 2.0, 0.5])
    h = np.array([1.5, -0.5])
    nx = np.arange(0, 3)
    nh = np.arange(0, 2)
    y = np.convolve(x, h)
    ny = np.arange(0, len(y))

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 5.8))

    _stem(axes[0, 0], nx, x, PRIMARY)
    axes[0, 0].set_title("① 输入 $x[k]$", fontsize=10.5)
    axes[0, 0].set_xlim(-1, 5)
    axes[0, 0].set_ylim(-0.6, 2.4)

    _stem(axes[0, 1], np.arange(-1, 1), h[::-1], ACCENT)
    axes[0, 1].set_title("② 折叠：$h[-k]$", fontsize=10.5)
    axes[0, 1].set_xlim(-3, 3)
    axes[0, 1].set_ylim(-0.6, 2.4)

    n_show = 2
    h_shift = np.zeros(6)
    for k in range(len(h)):
        idx = n_show - k
        if 0 <= idx < len(h_shift):
            h_shift[idx] = h[k]
    _stem(axes[1, 0], np.arange(6), h_shift, SECONDARY)
    axes[1, 0].set_title("③ 平移 $n=2$：$h[2-k]$", fontsize=10.5)
    axes[1, 0].set_xlim(-1, 5)
    axes[1, 0].set_ylim(-0.6, 2.4)

    _stem(axes[1, 1], ny, y, PRIMARY)
    for i in ny:
        axes[1, 1].text(i, y[i] + 0.12, "%.2f" % y[i], ha="center", fontsize=8.5)
    axes[1, 1].set_title("④ 逐点相乘求和：$y[n]=x*h$", fontsize=10.5)
    axes[1, 1].set_xlim(-1, 5)
    axes[1, 1].set_ylim(-0.6, 3.4)

    for ax in axes.flat:
        ax.set_xlabel("样本序号")
        ax.set_ylabel("幅度")

    fig.suptitle("线性卷积：反折 → 平移 → 相乘 → 累加", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "5.2", "convolution-steps", output_dir)


def _recursion(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    n = np.arange(0, 21)
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    cases = [
        (0.6, PRIMARY, "稳定：$|a|<1$，逐渐衰减"),
        (1.0, OKABE_ITO["orange"], "临界：$|a|=1$，等幅保持"),
        (1.08, SECONDARY, "发散：$|a|>1$，越走越大"),
    ]
    for a, color, label in cases:
        ax.plot(n, a ** n, "o-", color=color, ms=3.8, lw=1.5, label=label)

    ax.axhline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax.set_xlim(0, 20)
    ax.set_ylim(-0.1, 5.2)
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("$h[n]=a^n$")
    ax.set_title("一阶递归 $y[n]=a\\,y[n-1]+(1-a)x[n]$ 的冲激响应")
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.text(1.0, 2.45, "极点大小 $|a|$ 决定衰减还是发散",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.2", "recursion-stability", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _convolution(output_dir),
        _recursion(output_dir),
        _seq_ops(output_dir),
        _delta_step(output_dir),
        _exp_sinusoid(output_dir),
        _lti_superposition(output_dir),
        _conv_steps_flow(output_dir),
        _conv_length(output_dir),
        _conv_example(output_dir),
        _diffeq_direct_form(output_dir),
        _diffeq_solve_flow(output_dir),
        _ma_vs_recursion(output_dir),
        _dsp_applications(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.2）：序列运算、基本序列、卷积算例、差分方程与滤波对比
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
)


def _seq_ops(output_dir: Path | None) -> Path:
    """1.1 同一序列的移位、折叠、差分、累加四联杆图（灰色为原序列作参照）。"""
    plt = setup_matplotlib()
    n_full = np.arange(-3, 6)
    x_map = {-1: 1.0, 0: 2.0, 1: 1.5, 2: 0.5}
    x_full = np.array([x_map.get(int(k), 0.0) for k in n_full])
    shift = np.array([x_map.get(int(k) - 2, 0.0) for k in n_full])
    fold = np.array([x_map.get(-int(k), 0.0) for k in n_full])
    diff = np.array([x_map.get(int(k), 0.0) - x_map.get(int(k) - 1, 0.0) for k in n_full])
    acc = np.cumsum(x_full)

    fig, axes = plt.subplots(2, 2, figsize=(9.6, 6.0))

    def ghost(ax):
        m, s, _ = ax.stem(n_full, x_full, basefmt=" ")
        m.set_color(GREY)
        s.set_color(GREY)
        s.set_linewidth(1.0)
        m.set_markersize(4)
        m.set_alpha(0.6)
        s.set_alpha(0.6)

    specs = [
        (axes[0, 0], shift, PRIMARY, "$x[n-2]$：移位（整体右移 2 拍）", (-1.4, 3.0)),
        (axes[0, 1], fold, SECONDARY, "$x[-n]$：折叠（关于纵轴翻转）", (-1.4, 3.0)),
        (axes[1, 0], diff, ACCENT, "$\\nabla x[n]=x[n]-x[n-1]$：差分", (-1.4, 2.4)),
        (axes[1, 1], acc, PURPLE, "$\\sum_{k=-\\infty}^{n}x[k]$：累加", (-1.0, 6.4)),
    ]
    for ax, vals, color, title, ylim in specs:
        ghost(ax)
        _stem(ax, n_full, vals, color)
        ax.set_xlim(-3.4, 5.6)
        ax.set_ylim(*ylim)
        ax.set_xticks(n_full)
        ax.set_xlabel("样本序号 n")
        ax.set_ylabel("幅度")
        ax.set_title(title, fontsize=10.5)

    fig.suptitle("同一序列 $x[n]$ 的四种基本运算（灰色：原序列 $x[n]$；彩色：运算结果）", fontsize=11.5)
    return save(fig, "5.2", "seq-ops", output_dir)


def _delta_step(output_dir: Path | None) -> Path:
    """1.2 单位脉冲、单位阶跃与任意序列的移位脉冲分解。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.0, 6.4))
    gs = GridSpec(2, 3, figure=fig, height_ratios=[1.0, 1.15], hspace=0.55, wspace=0.32)

    n = np.arange(-3, 5)
    delta = np.where(n == 0, 1.0, 0.0)
    step = np.where(n >= 0, 1.0, 0.0)
    diff = np.array([step[i] - (step[i - 1] if i > 0 else 0.0) for i in range(len(n))])

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])
    for ax, vals, color, title in (
        (ax1, delta, PRIMARY, "$\\delta[n]$：只在 n=0 取 1"),
        (ax2, step, SECONDARY, "$u[n]$：n 大于等于 0 取 1"),
        (ax3, diff, ACCENT, "$u[n]-u[n-1]$：又变回 $\\delta[n]$"),
    ):
        _stem(ax, n, vals, color)
        ax.set_xlim(-3.4, 4.4)
        ax.set_ylim(-0.25, 1.45)
        ax.set_xticks(n)
        ax.set_xlabel("样本序号 n")
        ax.set_ylabel("幅度")
        ax.set_title(title, fontsize=10)

    ax = fig.add_subplot(gs[1, :])
    n2 = np.arange(-2, 3)
    comps = [
        (-1, 0.5, PRIMARY, "$0.5\\,\\delta[n+1]$"),
        (0, 1.5, SECONDARY, "$1.5\\,\\delta[n]$"),
        (1, 1.0, ACCENT, "$1.0\\,\\delta[n-1]$"),
    ]
    for pos, val, color, lab in comps:
        ax.vlines(pos, 0, val, color=color, lw=3.0)
        ax.plot([pos], [val], "o", color=color, ms=6, label=lab)
        ax.text(pos, val + 0.08, "%.1f" % val, ha="center", fontsize=8.5, color=color)
    x_sum = np.array([0.0, 0.5, 1.5, 1.0, 0.0])
    ax.plot(n2, x_sum, "o", mfc="none", mec="#333333", ms=10, mew=1.5, label="叠加结果 $x[n]$")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-0.2, 1.95)
    ax.set_xticks(n2)
    ax.set_xlabel("样本序号 n")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--", axis="y")
    ax.set_title("任意序列 = 移位脉冲的加权叠加：$x[n]=\\sum_k x[k]\\,\\delta[n-k]$", fontsize=10.5)
    ax.legend(loc="upper right", frameon=False, fontsize=8.5, ncol=2)

    fig.suptitle("单位脉冲是“探针”，单位阶跃是“累积”；两者互为差分与累加", fontsize=11.5)
    return save(fig, "5.2", "delta-step", output_dir)


def _exp_sinusoid(output_dir: Path | None) -> Path:
    """1.3 指数序列随 a 涨落；离散余弦只有 omega0=2*pi*m/N 才周期。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.2, 6.0))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.05, 1.0], hspace=0.5, wspace=0.28)

    ax_l = fig.add_subplot(gs[:, 0])
    n = np.arange(0, 13)
    for a, color, lab in (
        (0.8, PRIMARY, "$a=0.8$：衰减"),
        (1.2, SECONDARY, "$a=1.2$：增长"),
        (-0.8, ACCENT, "$a=-0.8$：正负交替衰减"),
    ):
        ax_l.plot(n, a ** n, "o-", color=color, ms=3.8, lw=1.4, label=lab)
    ax_l.axhline(0, color=GREY, lw=0.8)
    ax_l.set_xlim(-0.4, 12.4)
    ax_l.set_ylim(-5.2, 10.2)
    ax_l.set_xticks(np.arange(0, 13, 2))
    ax_l.set_xlabel("样本序号 n")
    ax_l.set_ylabel("幅度")
    ax_l.grid(True, ls="--")
    ax_l.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax_l.set_title("$x[n]=a^n u[n]$：$|a|$ 小于 1 衰减，大于 1 增长", fontsize=10.5)

    n2 = np.arange(0, 17)
    ax_r1 = fig.add_subplot(gs[0, 1])
    w0 = 2 * np.pi / 8
    _stem(ax_r1, n2, np.cos(w0 * n2), PRIMARY)
    ax_r1.plot(n2, np.cos((2 * np.pi - w0) * n2), "o", mfc="none", mec=SECONDARY, ms=6, mew=1.2)
    for nn in (0, 8, 16):
        ax_r1.axvline(nn, color=ORANGE, ls=":", lw=1.0)
    ax_r1.text(8.2, 1.12, "n=0 与 n=8 同值，每 8 拍重复", fontsize=8.5, color=ORANGE)
    ax_r1.set_xlim(-0.6, 16.6)
    ax_r1.set_ylim(-1.35, 1.55)
    ax_r1.set_xlabel("样本序号 n")
    ax_r1.set_ylabel("幅度")
    ax_r1.set_title("$\\omega_0=2\\pi/8$：周期 N=8；$2\\pi-\\omega_0$（红圈）与之逐点相同", fontsize=9.5)

    ax_r2 = fig.add_subplot(gs[1, 1])
    _stem(ax_r2, n2, np.cos(0.5 * n2), SECONDARY)
    ax_r2.set_xlim(-0.6, 16.6)
    ax_r2.set_ylim(-1.35, 1.55)
    ax_r2.set_xlabel("样本序号 n")
    ax_r2.set_ylabel("幅度")
    ax_r2.set_title("$\\omega_0=0.5$：找不到整数 N，非周期", fontsize=10)

    fig.suptitle("指数序列看 $|a|$；离散余弦只有 $\\omega_0=2\\pi m/N$ 才周期", fontsize=11.5)
    return save(fig, "5.2", "exp-sinusoid-period", output_dir)


def _lti_superposition(output_dir: Path | None) -> Path:
    """2.2 LTI 由 h[n] 刻画：输入拆成移位脉冲，输出是加权移位的 h 之和。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec
    from matplotlib.patches import Rectangle

    fig = plt.figure(figsize=(10.2, 6.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[0.85, 1.1], hspace=0.45, wspace=0.25)

    def block(ax, in_label, out_label, title):
        ax.set_xlim(0, 10.2)
        ax.set_ylim(0, 3.0)
        ax.axis("off")
        ax.text(0.55, 1.5, in_label, ha="center", va="center", fontsize=11)
        ax.annotate("", xy=(3.0, 1.5), xytext=(1.15, 1.5),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
        ax.add_patch(Rectangle((3.0, 0.8), 3.6, 1.4, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.5))
        ax.text(4.8, 1.5, "LTI 系统\n$h[n]$", ha="center", va="center", fontsize=11)
        ax.annotate("", xy=(8.7, 1.5), xytext=(6.6, 1.5),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
        ax.text(9.55, 1.5, out_label, ha="center", va="center", fontsize=11)
        ax.set_title(title, fontsize=10)

    block(fig.add_subplot(gs[0, 0]), "$x[n]$", "$y[n]$", "任意输入：$y[n]=x[n]*h[n]$")
    block(fig.add_subplot(gs[0, 1]), "$\\delta[n]$", "$h[n]$", "敲一下 $\\delta[n]$：回应就是 $h[n]$")

    ax = fig.add_subplot(gs[1, 0])
    n = np.arange(-2, 3)
    comps = [
        (-1, 0.5, PRIMARY, "$0.5\\,\\delta[n+1]$"),
        (0, 1.5, SECONDARY, "$1.5\\,\\delta[n]$"),
        (1, 1.0, ACCENT, "$1.0\\,\\delta[n-1]$"),
    ]
    for pos, val, color, lab in comps:
        ax.vlines(pos, 0, val, color=color, lw=3.0)
        ax.plot([pos], [val], "o", color=color, ms=6, label=lab)
        ax.text(pos, val + 0.06, "%.1f" % val, ha="center", fontsize=8.5, color=color)
    ax.plot(n, [0.0, 0.5, 1.5, 1.0, 0.0], "o", mfc="none", mec="#333333", ms=10, mew=1.5,
            label="输入 $x[n]$")
    ax.set_xlim(-2.3, 2.3)
    ax.set_ylim(-0.2, 2.5)
    ax.set_xticks(n)
    ax.set_xlabel("样本序号 n")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--", axis="y")
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
    ax.set_title("把输入拆成移位脉冲：$x[n]=\\sum_k x[k]\\,\\delta[n-k]$", fontsize=10)

    ax = fig.add_subplot(gs[1, 1])
    n2 = np.arange(-1, 3)
    y_total = np.array([0.5, 1.75, 1.75, 0.5])
    parts = [
        (np.array([0.5, 0.25, 0.0, 0.0]), PRIMARY, "$0.5\\,h[n+1]$"),
        (np.array([0.0, 1.5, 0.75, 0.0]), SECONDARY, "$1.5\\,h[n]$"),
        (np.array([0.0, 0.0, 1.0, 0.5]), ACCENT, "$1.0\\,h[n-1]$"),
    ]
    for i, (vals, color, lab) in enumerate(parts):
        off = (i - 1) * 0.16
        for k, v in enumerate(vals):
            if v > 0:
                ax.vlines(n2[k] + off, 0, v, color=color, lw=3.0)
                ax.plot([n2[k] + off], [v], "o", color=color, ms=5)
        ax.plot([], [], color=color, lw=3.0, label=lab)
    ax.plot(n2, y_total, "o", mfc="none", mec="#333333", ms=10, mew=1.5, label="输出 $y[n]$")
    for k, v in enumerate(y_total):
        ax.text(n2[k], v + 0.12, "%.2f" % v, ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(-1.4, 2.4)
    ax.set_ylim(-0.2, 2.9)
    ax.set_xticks(n2)
    ax.set_xlabel("样本序号 n")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--", axis="y")
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
    ax.set_title("各脉冲回应叠加：$y[n]=\\sum_k x[k]\\,h[n-k]$", fontsize=10)

    fig.suptitle("LTI 系统完全由 $h[n]$ 刻画：输入怎么拆，输出就怎么叠", fontsize=11.5)
    return save(fig, "5.2", "lti-superposition", output_dir)


def _conv_steps_flow(output_dir: Path | None) -> Path:
    """3.2 卷积图解法的五步流程。"""
    nodes = flow_nodes([
        ("s1", "1) 变量代换\n写出 x[k] 与 h[k]", "start"),
        ("s2", "2) 折叠\n把 h[k] 反折成 h[-k]", "box"),
        ("s3", "3) 平移\n把 h[-k] 右移 n 拍得 h[n-k]", "box"),
        ("s4", "4) 逐点相乘\nx[k] 与 h[n-k] 对应相乘", "box"),
        ("s5", "5) 求和\n对全部 k 求和得 y[n]", "end"),
    ])
    edges = [("s1", "s2"), ("s2", "s3"), ("s3", "s4"), ("s4", "s5")]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.35", "nodesep": "0.3",
                     "label": "有限长卷积的图解五步：对每个 n 重复第 3 到第 5 步，就得到整条 y[n]",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
    )
    return save_dot(dot, "5.2", "conv-steps-flow", output_dir)


def _conv_length(output_dir: Path | None) -> Path:
    """3.3 有限长卷积长度 L+M-1：长度 3 与长度 2 卷出长度 4。"""
    fig, axes = panel_grid(3, ncols=1, width=7.2, height=2.5, sharex=True)
    n = np.arange(0, 6)
    x = np.array([1.0, 2.0, 0.5, 0.0, 0.0, 0.0])
    h = np.array([1.5, -0.5, 0.0, 0.0, 0.0, 0.0])
    y = np.array([1.5, 2.5, -0.25, -0.25, 0.0, 0.0])
    data = [
        (axes[0], x, PRIMARY, "$x[n]$：长度 L=3", 0, 2, "长度 L=3", 2.6),
        (axes[1], h, SECONDARY, "$h[n]$：长度 M=2", 0, 1, "长度 M=2", 2.2),
        (axes[2], y, ACCENT, "$y[n]=x[n]*h[n]$：长度 L+M-1=4", 0, 3, "长度 L+M-1 = 3+2-1 = 4", 3.4),
    ]
    for ax, vals, color, title, i0, i1, br, top in data:
        _stem(ax, n, vals, color)
        for k, v in enumerate(vals):
            if abs(v) > 1e-9:
                ax.text(k, v + (0.08 if v >= 0 else -0.26), "%.2f" % v, ha="center", fontsize=8.5, color=color)
        yb = -0.70
        ax.annotate("", xy=(i1 + 0.35, yb), xytext=(i0 - 0.35, yb),
                    arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
        ax.text((i0 + i1) / 2, yb - 0.18, br, ha="center", va="top", fontsize=9, color=ORANGE)
        ax.set_xlim(-0.8, 5.4)
        ax.set_ylim(-1.55, top)
        ax.set_ylabel("幅度")
        ax.set_title(title, fontsize=10)
    axes[2].set_xticks(n)
    axes[2].set_xlabel("样本序号 n")
    fig.suptitle("卷积结果的长度 = 两个序列长度相加再减 1", fontsize=11)
    return save(fig, "5.2", "conv-length", output_dir)


def _conv_example(output_dir: Path | None) -> Path:
    """算一遍：x=[1,2,0.5] 与 h=[1.5,-0.5] 卷出 y=[1.5,2.5,-0.25,-0.25]，总和 3.5 守恒。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    x = np.array([1.0, 2.0, 0.5])
    h = np.array([1.5, -0.5])
    y = np.convolve(x, h)
    k = np.arange(0, 3)

    fig = plt.figure(figsize=(10.0, 8.2))
    gs = GridSpec(3, 4, figure=fig, height_ratios=[1.0, 1.05, 0.95], hspace=0.62, wspace=0.38)

    ax_x = fig.add_subplot(gs[0, 0:2])
    _stem(ax_x, k, x, PRIMARY)
    for i, v in enumerate(x):
        ax_x.text(k[i], v + 0.12, "%.1f" % v, ha="center", fontsize=8.5, color=PRIMARY)
    ax_x.set_xlim(-0.6, 2.6)
    ax_x.set_ylim(-0.3, 2.6)
    ax_x.set_xticks(k)
    ax_x.set_xlabel("k")
    ax_x.set_ylabel("幅度")
    ax_x.set_title("$x[k]=[1,\\,2,\\,0.5]$，长度 L=3", fontsize=10)

    ax_h = fig.add_subplot(gs[0, 2:4])
    kf = np.arange(-1, 3)
    hf = np.array([-0.5, 1.5, 0.0, 0.0])
    _stem(ax_h, kf, hf, SECONDARY)
    for i, v in enumerate(hf):
        if abs(v) > 1e-9:
            ax_h.text(kf[i], v + (0.12 if v >= 0 else -0.28), "%.1f" % v, ha="center", fontsize=8.5, color=SECONDARY)
    ax_h.set_xlim(-1.6, 2.6)
    ax_h.set_ylim(-0.9, 2.4)
    ax_h.set_xticks(kf)
    ax_h.set_xlabel("k")
    ax_h.set_ylabel("幅度")
    ax_h.set_title("折叠：$h[-k]$（$h[0]=1.5$，$h[1]=-0.5$）", fontsize=10)

    for n in range(4):
        ax = fig.add_subplot(gs[1, n])
        hnk = np.array([h[n - kk] if 0 <= n - kk < len(h) else 0.0 for kk in k])
        prod = x * hnk
        _stem(ax, k, prod, ACCENT if n % 2 == 0 else PURPLE)
        for i, v in enumerate(prod):
            if abs(v) > 1e-9:
                ax.text(k[i], v + (0.14 if v >= 0 else -0.36), "%.2f" % v, ha="center", fontsize=8, color="#333333")
        ax.set_xlim(-0.6, 2.6)
        ax.set_ylim(-1.9, 3.6)
        ax.set_xticks(k)
        ax.set_xlabel("k")
        ax.set_title("n=%d：$\\Sigma$=%.2f" % (n, prod.sum()), fontsize=10)
        ax.text(0.02, 0.03, "h[%d-k]=[%.1f, %.1f, %.1f]" % (n, hnk[0], hnk[1], hnk[2]),
                transform=ax.transAxes, fontsize=7.5, color="#555555")

    ax_y = fig.add_subplot(gs[2, :])
    ny = np.arange(0, 4)
    _stem(ax_y, ny, y, PRIMARY)
    for i, v in enumerate(y):
        ax_y.text(ny[i], v + (0.14 if v >= 0 else -0.34), "%.2f" % v, ha="center", fontsize=9, color=PRIMARY)
    ax_y.set_xlim(-0.6, 3.6)
    ax_y.set_ylim(-0.9, 3.6)
    ax_y.set_xticks(ny)
    ax_y.set_xlabel("样本序号 n")
    ax_y.set_ylabel("幅度")
    ax_y.set_title("$y[n]=x[n]*h[n]$：$y=[1.5,\\,2.5,\\,-0.25,\\,-0.25]$", fontsize=10.5)
    ax_y.text(0.02, 0.93, "总和守恒：$\\Sigma x=3.5$，$\\Sigma y=1.5+2.5-0.25-0.25=3.5$",
              transform=ax_y.transAxes, fontsize=9, color=GREEN, ha="left")

    fig.suptitle("算一遍：三个样本与两个样本卷积，逐点相乘再求和", fontsize=11.5)
    return save(fig, "5.2", "conv-example", output_dir)


def _diffeq_direct_form(output_dir: Path | None) -> Path:
    """4.1 常系数线性差分方程的直接 I 型框图（M=2, N=2）。"""
    delay = {"shape": "box", "style": "filled", "fillcolor": "#EAF2F8", "color": PRIMARY,
             "fontname": "WenQuanYi Zen Hei"}
    mult_ff = {"shape": "box", "style": "filled", "fillcolor": "#FFF4E0", "color": ORANGE,
               "fontname": "WenQuanYi Zen Hei"}
    mult_fb = {"shape": "box", "style": "filled", "fillcolor": "#FDE8E8", "color": SECONDARY,
               "fontname": "WenQuanYi Zen Hei"}
    io = {"shape": "box", "style": "rounded,filled", "fillcolor": "#E8F5EE", "color": GREEN,
          "fontname": "WenQuanYi Zen Hei"}
    nodes = [
        ("x", "输入 x[n]", io),
        ("d1", "z^-1\n延迟 1 拍", delay),
        ("d2", "z^-1\n延迟 2 拍", delay),
        ("b0", "乘 b0", mult_ff),
        ("b1", "乘 b1", mult_ff),
        ("b2", "乘 b2", mult_ff),
        ("sum", "加法节点\n求和", {"shape": "circle", "style": "filled", "fillcolor": "#F4F4F4",
                                   "color": "#333333", "fontname": "WenQuanYi Zen Hei"}),
        ("y", "输出 y[n]", io),
        ("e1", "z^-1\n延迟 1 拍", delay),
        ("e2", "z^-1\n延迟 2 拍", delay),
        ("a1", "乘 -a1", mult_fb),
        ("a2", "乘 -a2", mult_fb),
    ]
    edges = [
        ("x", "d1"), ("d1", "d2"),
        ("x", "b0"), ("d1", "b1"), ("d2", "b2"),
        ("b0", "sum", "b0 x[n]"), ("b1", "sum", "b1 x[n-1]"), ("b2", "sum", "b2 x[n-2]"),
        ("sum", "y"),
        ("y", "e1"), ("e1", "e2"),
        ("e1", "a1"), ("e2", "a2"),
        ("a1", "sum", "-a1 y[n-1]"), ("a2", "sum", "-a2 y[n-2]"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.4", "nodesep": "0.25",
                     "label": "直接 I 型（M=2, N=2）：前馈链乘 b_k，反馈链乘 -a_k；a_k 全为 0（无反馈线）时退化为 FIR",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
        clusters=[
            ("ff", ["d1", "d2", "b0", "b1", "b2"], "前馈支路（FIR 部分）"),
            ("fb", ["e1", "e2", "a1", "a2"], "反馈支路（IIR 部分）"),
        ],
    )
    return save_dot(dot, "5.2", "diffeq-direct-form", output_dir)


def _diffeq_solve_flow(output_dir: Path | None) -> Path:
    """4.2 差分方程的三种求解路线。"""
    nodes = flow_nodes([
        ("eq", "差分方程\na0 y[n]+a1 y[n-1] = b0 x[n]+b1 x[n-1]", "start"),
        ("r", "递推法\n给定初始条件逐点代入\n适合短序列、实时实现", "box"),
        ("z", "零输入 + 零状态分解\n自由响应 + 强迫响应\n再叠加", "box"),
        ("t", "Z 变换法\n化为代数方程求解（见 5.3）\n工程上最系统", "end"),
    ])
    edges = [
        ("eq", "r", "逐点递推"),
        ("eq", "z", "拆成两部分"),
        ("eq", "t", "取 Z 变换"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.45", "nodesep": "0.35",
                     "label": "同一个差分方程的三种解法：零初始条件或因果稳定时，解才等于 x[n]*h[n]",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
    )
    return save_dot(dot, "5.2", "diffeq-solve-flow", output_dir)


def _ma_vs_recursion(output_dir: Path | None) -> Path:
    """4.3 同一含噪阶跃输入经 5 点滑动平均与一阶递归（a=0.8）的输出对比。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    rng = np.random.default_rng(7)
    n = np.arange(0, 32)
    step = np.where(n >= 12, 1.0, 0.0)
    x = step + rng.uniform(-0.4, 0.4, size=n.size)
    M = 5
    x_ext = np.concatenate([np.zeros(M - 1), x])
    y_ma = np.convolve(x_ext, np.ones(M) / M, mode="valid")[: n.size]
    a = 0.8
    y_iir = np.zeros_like(x)
    prev = 0.0
    for i, val in enumerate(x):
        prev = a * prev + (1 - a) * val
        y_iir[i] = prev

    fig = plt.figure(figsize=(10.0, 6.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.1], hspace=0.5, wspace=0.25)
    ax_x = fig.add_subplot(gs[0, :])
    _stem(ax_x, n, x, PRIMARY)
    ax_x.plot(n, step, "--", color=GREY, lw=1.2, label="理想阶跃")
    ax_x.set_xlim(-0.6, 31.6)
    ax_x.set_ylim(-0.65, 1.65)
    ax_x.set_xlabel("样本序号 n")
    ax_x.set_ylabel("幅度")
    ax_x.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax_x.set_title("同一含噪阶跃输入 $x[n]$（第 12 拍起从 0 跳到 1）", fontsize=10.5)

    ax_ma = fig.add_subplot(gs[1, 0])
    _stem(ax_ma, n, y_ma, SECONDARY)
    ax_ma.plot(n, step, "--", color=GREY, lw=1.0)
    ax_ma.set_xlim(-0.6, 31.6)
    ax_ma.set_ylim(-0.35, 1.35)
    ax_ma.set_xlabel("样本序号 n")
    ax_ma.set_ylabel("幅度")
    ax_ma.set_title("$M=5$ 滑动平均（FIR）：每拍 5 次乘加，延迟约 $(M-1)/2=2$ 拍", fontsize=9.5)

    ax_iir = fig.add_subplot(gs[1, 1])
    _stem(ax_iir, n, y_iir, ACCENT)
    ax_iir.plot(n, step, "--", color=GREY, lw=1.0)
    ax_iir.set_xlim(-0.6, 31.6)
    ax_iir.set_ylim(-0.35, 1.35)
    ax_iir.set_xlabel("样本序号 n")
    ax_iir.set_ylabel("幅度")
    ax_iir.set_title("一阶递归（IIR，$a=0.8$）：每拍 1 次乘加，过渡是长拖尾", fontsize=9.5)

    fig.suptitle("同样抹平毛刺：FIR 延迟固定、IIR 省算力但有指数拖尾", fontsize=11.5)
    return save(fig, "5.2", "ma-vs-recursion", output_dir)


def _dsp_applications(output_dir: Path | None) -> Path:
    """5. 四个典型应用：滑动平均、差分器、累加器、回声模型。"""
    fig, axes = panel_grid(4, ncols=2, width=4.8, height=3.3)
    rng = np.random.default_rng(11)

    n = np.arange(0, 25)
    x = 1.0 + 0.5 * np.sin(2 * np.pi * n / 16.0) + rng.uniform(-0.35, 0.35, size=n.size)
    M = 5
    x_ext = np.concatenate([np.zeros(M - 1), x])
    y = np.convolve(x_ext, np.ones(M) / M, mode="valid")[: n.size]
    axes[0].vlines(n, 0, x, color=SKY, lw=1.1, alpha=0.9)
    axes[0].plot(n, x, "o", color=SKY, ms=2.5, label="含噪输入")
    axes[0].plot(n, y, "o-", color=PRIMARY, ms=3.2, lw=1.6, label="$M=5$ 滑动平均")
    axes[0].set_xlim(-0.6, 24.6)
    axes[0].set_ylim(-0.1, 2.2)
    axes[0].set_xlabel("样本序号 n")
    axes[0].set_ylabel("幅度")
    axes[0].legend(loc="upper right", frameon=False, fontsize=7.5, ncol=2)
    axes[0].set_title("滑动平均：FIR 低通，抹平毛刺", fontsize=10)

    n2 = np.arange(0, 10)
    xs = np.where(n2 >= 4, 1.0, 0.0)
    ys = np.array([xs[i] - (xs[i - 1] if i > 0 else 0.0) for i in range(len(n2))])
    axes[1].vlines(n2 - 0.12, 0, xs, color=GREY, lw=2.0)
    axes[1].plot(n2 - 0.12, xs, "o", color=GREY, ms=4, label="输入阶跃 $x[n]$")
    axes[1].vlines(n2 + 0.12, 0, ys, color=SECONDARY, lw=2.0)
    axes[1].plot(n2 + 0.12, ys, "o", color=SECONDARY, ms=4, label="差分 $y[n]=x[n]-x[n-1]$")
    axes[1].set_xlim(-0.6, 9.6)
    axes[1].set_ylim(-0.25, 1.35)
    axes[1].set_xlabel("样本序号 n")
    axes[1].set_ylabel("幅度")
    axes[1].legend(loc="upper right", frameon=False, fontsize=7.5)
    axes[1].set_title("数字差分器：边沿变成一根脉冲", fontsize=10)

    n3 = np.arange(0, 10)
    xi = np.where(n3 == 2, 1.0, 0.0)
    ya = np.cumsum(xi)
    axes[2].vlines(n3 - 0.12, 0, xi, color=GREY, lw=2.0)
    axes[2].plot(n3 - 0.12, xi, "o", color=GREY, ms=4, label="输入脉冲 $x[n]$")
    axes[2].vlines(n3 + 0.12, 0, ya, color=ACCENT, lw=2.0)
    axes[2].plot(n3 + 0.12, ya, "o", color=ACCENT, ms=4, label="累加 $y[n]=y[n-1]+x[n]$")
    axes[2].set_xlim(-0.6, 9.6)
    axes[2].set_ylim(-0.25, 1.35)
    axes[2].set_xlabel("样本序号 n")
    axes[2].set_ylabel("幅度")
    axes[2].legend(loc="upper right", frameon=False, fontsize=7.5)
    axes[2].set_title("累加器：一根脉冲变成台阶", fontsize=10)

    n4 = np.arange(0, 12)
    xe = np.where(n4 == 0, 1.0, 0.0)
    ye = xe + 0.6 * np.where(n4 >= 4, xe[n4 - 4], 0.0)
    axes[3].vlines(n4, 0, ye, color=PRIMARY, lw=2.0)
    axes[3].plot(n4, ye, "o", color=PRIMARY, ms=4, label="$y[n]=x[n]+0.6\\,x[n-4]$")
    axes[3].text(0.0, 1.04, "原声", ha="center", fontsize=8.5, color=PRIMARY)
    axes[3].text(4.0, 0.70, "回声 0.6", ha="center", fontsize=8.5, color=PRIMARY)
    axes[3].set_xlim(-0.6, 11.6)
    axes[3].set_ylim(-0.1, 1.3)
    axes[3].set_xlabel("样本序号 n")
    axes[3].set_ylabel("幅度")
    axes[3].legend(loc="upper right", frameon=False, fontsize=7.5)
    axes[3].set_title("回声 / 混响：延迟 D=4 拍的副本叠加", fontsize=10)

    fig.suptitle("离散系统最常见的四种“积木”：平滑、求边沿、累加、延迟叠加", fontsize=11.5)
    return save(fig, "5.2", "dsp-applications", output_dir)
