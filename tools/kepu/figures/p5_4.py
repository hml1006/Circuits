"""5.4 离散傅里叶变换：DTFT 频域采样与圆周卷积卷绕示意。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)
from primitives import GREEN, GREY, ORANGE, PURPLE, matrix, panel_grid, save

CHAPTERS = ["5.4"]


def _dft_sampling(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    N = 8
    n = np.arange(N)
    x = np.array([0.2, 0.9, 0.5, -0.3, 0.8, 0.4, -0.2, 0.1])
    w = np.linspace(0.0, 2 * np.pi, 1200)
    X = np.array([np.sum(x * np.exp(-1j * ww * n)) for ww in w])
    wk = 2 * np.pi * np.arange(N) / N
    Xk = np.array([np.sum(x * np.exp(-1j * ww * n)) for ww in wk])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.6))

    markerline, stemlines, baseline = ax1.stem(n, x)
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    baseline.set_visible(False)
    ax1.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax1.set_xlim(-0.6, N - 0.4)
    ax1.set_ylim(-0.6, 1.15)
    ax1.set_xticks(n)
    ax1.set_xlabel("样本序号 $n$")
    ax1.set_ylabel("$x[n]$")
    ax1.set_title("时域：长度 $N=8$ 的有限长序列")
    ax1.grid(True, axis="y", linestyle="--")

    ax2.plot(w / (2 * np.pi), np.abs(X), color=OKABE_ITO["grey"], linewidth=1.4,
             label="DTFT 连续谱 $|X(e^{j\\omega})|$")
    markerline, stemlines, baseline = ax2.stem(
        wk / (2 * np.pi), np.abs(Xk), basefmt=" "
    )
    markerline.set_color(SECONDARY)
    stemlines.set_color(SECONDARY)
    stemlines.set_linewidth(1.4)
    ax2.set_xlim(-0.02, 1.02)
    ax2.set_ylim(0, np.abs(X).max() * 1.22)
    ax2.set_xticks(np.arange(0, N + 1) / N)
    ax2.set_xticklabels([str(k) for k in range(N + 1)])
    ax2.set_xlabel("归一化频率 $\\omega/(2\\pi)$，刻度数字为频点序号 $k$")
    ax2.set_ylabel("幅度")
    ax2.set_title("频域：在 $\\omega_k=2\\pi k/N$ 处采样，得到 DFT 的 $N$ 个频点")
    ax2.grid(True, linestyle="--")

    y_arrow = np.abs(X).max() * 1.12
    ax2.annotate(
        "",
        xy=(1.0 / N, y_arrow),
        xytext=(2.0 / N, y_arrow),
        arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.2),
    )
    ax2.text(
        1.5 / N,
        y_arrow * 0.88,
        "间隔 $\\Delta\\omega=2\\pi/N$",
        ha="center",
        va="top",
        color=ACCENT,
        fontsize=10,
    )
    ax2.legend(loc="upper right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 9})
    fig.tight_layout()

    return save_svg(fig, "5.4", "dft-sampling", output_dir)


def _circular_convolution(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    N = 8
    angles = np.pi / 2 + 2 * np.pi * np.arange(N) / N
    pos = np.c_[np.cos(angles), np.sin(angles)]

    fig, ax = plt.subplots(figsize=(5.8, 5.4))
    ax.add_patch(
        Circle((0, 0), 1.0, fill=False, linestyle="--",
               linewidth=1.3, color=OKABE_ITO["grey"])
    )

    for i, (px, py) in enumerate(pos):
        ax.add_patch(
            Circle((px, py), 0.115, facecolor="#EAF2F8",
                   edgecolor=PRIMARY, linewidth=1.6, zorder=3)
        )
        ax.text(px, py, str(i), ha="center", va="center",
                fontsize=11, zorder=4)

    for i in range(N):
        start = pos[i] * 1.17
        end = pos[(i + 1) % N] * 1.17
        ax.add_patch(
            FancyArrowPatch(
                start, end, connectionstyle="arc3,rad=-0.16",
                arrowstyle="-|>", mutation_scale=9,
                color=OKABE_ITO["grey"], linewidth=0.9,
            )
        )

    seam = (pos[7] + pos[0]) / 2 * 1.42
    ax.annotate(
        "索引 7 之后接回 0\n（mod 8 卷绕）",
        xy=seam,
        xytext=(-0.98, 1.02),
        fontsize=10,
        color=SECONDARY,
        ha="center",
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.2),
    )

    ax.add_patch(
        FancyArrowPatch(
            pos[5] * 0.58, pos[1] * 0.58,
            connectionstyle="arc3,rad=0.32",
            arrowstyle="-|>", mutation_scale=13,
            color=SECONDARY, linewidth=1.8,
        )
    )
    ax.text(0, 0, "$x_2[(n-m)\\,\\mathrm{mod}\\,N]$\n沿圆环反向滑动",
            ha="center", va="center", fontsize=10, color=SECONDARY)
    ax.text(0, -0.38, "每个 $n$：对应位置逐格相乘后求和",
            ha="center", va="center", fontsize=9.5)

    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.45, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("$N=8$ 圆周卷积：序列首尾相接，越界样本卷回首部")
    fig.tight_layout()

    return save_svg(fig, "5.4", "circular-convolution", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.4）：旋转因子、周期延拓、DFT 矩阵、卷积定理、窗与泄漏
# ---------------------------------------------------------------------------


def _stem_values(ax, k, v, color, fmt=None, dy=0.35, label_zero=False):
    """在轴上画杆图并在杆顶标数值（用于算例的时域序列）。"""
    k = np.asarray(k)
    v = np.asarray(v, dtype=float)
    markerline, stemlines, _ = ax.stem(k, v, basefmt=" ")
    markerline.set_color(color)
    stemlines.set_color(color)
    stemlines.set_linewidth(1.5)
    markerline.set_markersize(4.5)
    ax.axhline(0, color=GREY, lw=0.7)
    for kk, vv in zip(k, v):
        if abs(vv) < 1e-9 and not label_zero:
            continue
        txt = fmt % vv if fmt else ("%g" % round(vv, 2))
        ax.text(kk, vv + dy, txt, ha="center", va="bottom", fontsize=8.3, color=color)


def _twiddle_circle(output_dir: Path | None = None) -> Path:
    """2.1 旋转因子与频率对应：N=8 的 W_8^k 落在单位圆 8 等分点，第 k 根谱线对应 f=k fs/N。"""
    fig, (ax_c, ax_f) = panel_grid(
        2, ncols=1, width=6.2, height=5.0,
        gridspec_kw={"height_ratios": [1.5, 1.0]},
    )
    N = 8
    th = np.linspace(0, 2 * np.pi, 400)
    ax_c.plot(np.cos(th), np.sin(th), color=GREY, lw=1.1)
    ax_c.axhline(0, color=GREY, lw=0.7)
    ax_c.axvline(0, color=GREY, lw=0.7)
    for k in range(N):
        ang = -2 * np.pi * k / N
        px, py = np.cos(ang), np.sin(ang)
        c = PRIMARY if k <= 4 else SECONDARY
        ax_c.plot([px], [py], "o", color=c, ms=6.5, zorder=4)
        ax_c.text(1.26 * px, 1.26 * py, "$k=%d$" % k, ha="center", va="center", fontsize=8.5, color=c)
    ax_c.plot([1, -1], [0, 0], ls="--", color=ORANGE, lw=1.1, zorder=2)
    ax_c.text(0, 0.22, "$W_8^{k+4}=-W_8^k$（两点关于原点对称）", ha="center", fontsize=8.5, color=ORANGE)
    ax_c.text(0, -0.42, "$k$ 每加 1，顺时针转 $2\\pi/8$", ha="center", fontsize=8.5, color="#333333")
    ax_c.text(-1.5, 1.18, "$W_8^k=e^{-j2\\pi k/8}$", fontsize=9.5, color=PRIMARY)
    ax_c.set_xlim(-1.55, 1.55)
    ax_c.set_ylim(-1.4, 1.4)
    ax_c.set_aspect("equal")
    ax_c.set_xlabel("实部")
    ax_c.set_ylabel("虚部")
    ax_c.set_title("旋转因子在单位圆上 8 等分：蓝 $k=0..4$，橙 $k=5..7$（镜像）", fontsize=10)

    k = np.arange(N)
    colors = [PRIMARY if i <= 4 else SECONDARY for i in k]
    ax_f.bar(k, np.ones(N), width=0.72, color=colors, alpha=0.28, edgecolor=colors, lw=1.4)
    for i in k:
        ax_f.text(i, 0.48, "$k=%d$" % i, ha="center", va="center", fontsize=8.5, color=colors[i])
    ax_f.axvline(4.5, color=GREY, ls="--", lw=1.0)
    ax_f.text(2.0, 1.32, "前半 $k=0..4$：正频率（有效）", ha="center", fontsize=9, color=PRIMARY)
    ax_f.text(6.0, 1.32, "后半 $k=5..7$：共轭镜像", ha="center", fontsize=9, color=SECONDARY)
    ax_f.set_xlim(-0.6, N - 0.4)
    ax_f.set_ylim(0, 1.55)
    ax_f.set_yticks([])
    ax_f.set_xticks(k)
    ax_f.set_xticklabels(
        ["$0$", "$f_s/8$", "$2f_s/8$", "$3f_s/8$", "$4f_s/8$\n$f_s/2$",
         "$5f_s/8$\n$-3f_s/8$", "$6f_s/8$\n$-2f_s/8$", "$7f_s/8$\n$-f_s/8$"],
        fontsize=7.8,
    )
    ax_f.set_xlabel("第 $k$ 根谱线：物理频率 $f=k\\,f_s/N$（第二行是等价负频率）", fontsize=9)
    return save(fig, "5.4", "twiddle-unit-circle", output_dir)


def _periodic_extension(output_dir: Path | None = None) -> Path:
    """2.3 隐含周期性：N=6 序列周期延拓到 ±N；循环移位等于圆环上顺时针转 m 格。"""
    fig, (ax_p, ax_r) = panel_grid(2, width=5.2, height=4.3, width_ratios=[1.6, 1.0])
    x = np.array([1.0, 3.0, 2.0, 4.0, 1.0, 2.0])
    N = len(x)
    n = np.arange(-N, 2 * N)
    vals = x[n % N]
    ax_p.axvspan(-N - 0.5, -0.5, color="#FFF4E0", lw=0)
    ax_p.axvspan(-0.5, N - 0.5, color="#EAF2F8", lw=0)
    ax_p.axvspan(N - 0.5, 2 * N - 0.5, color="#FFF4E0", lw=0)
    for nn, vv in zip(n, vals):
        c = PRIMARY if 0 <= nn < N else ORANGE
        ax_p.vlines(nn, 0, vv, color=c, lw=1.6)
        ax_p.plot([nn], [vv], "o", color=c, ms=4.5)
        ax_p.text(nn, vv + 0.2, "%d" % vv, ha="center", fontsize=8, color=c)
    ax_p.set_xlim(-N - 0.6, 2 * N - 0.4)
    ax_p.set_ylim(0, 5.8)
    ax_p.set_xticks([-N, -N // 2, 0, N // 2, N, N + N // 2])
    ax_p.set_xlabel("样本序号 $n$")
    ax_p.set_ylabel("$x[n]$")
    ax_p.set_title("周期延拓：长度 6 的序列每隔 6 点重复一次", fontsize=10)
    ax_p.text(-N / 2 - 0.5, 5.3, "上一周期（复制）", ha="center", fontsize=8.5, color=ORANGE)
    ax_p.text(N / 2 - 0.5, 5.3, "一个周期：DFT 的输入 $x[0..5]$", ha="center", fontsize=8.5, color=PRIMARY)
    ax_p.text(N + N / 2 - 0.5, 5.3, "下一周期（复制）", ha="center", fontsize=8.5, color=ORANGE)

    th0 = np.pi / 2
    pos = np.array([[np.cos(th0 - 2 * np.pi * k / N), np.sin(th0 - 2 * np.pi * k / N)] for k in range(N)])
    for k in range(N):
        px, py = pos[k]
        wrap = k in (0, 1, 4, 5)
        ax_r.add_patch(Circle((px, py), 0.19, facecolor="#FFF4E0" if wrap else "#EAF2F8",
                              edgecolor=ORANGE if wrap else PRIMARY, lw=1.5, zorder=3))
        ax_r.text(px, py, "%d" % x[k], ha="center", va="center", fontsize=10, zorder=4)
        ax_r.text(px * 1.4, py * 1.4, "$n=%d$" % k, ha="center", va="center", fontsize=8.5, color="#333333")
    arc = np.linspace(np.deg2rad(125), np.deg2rad(20), 60)
    ax_r.plot(0.72 * np.cos(arc), 0.72 * np.sin(arc), color=ORANGE, lw=1.5)
    ax_r.annotate("", xy=(0.72 * np.cos(np.deg2rad(12)), 0.72 * np.sin(np.deg2rad(12))),
                  xytext=(0.72 * np.cos(np.deg2rad(24)), 0.72 * np.sin(np.deg2rad(24))),
                  arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.5))
    ax_r.text(0, 0.1, "$y[n]=x[(n-2)\\,\\mathrm{mod}\\,6]$", ha="center", fontsize=8.2, color=ORANGE)
    ax_r.text(0, -0.26, "整环顺时针转 2 格", ha="center", fontsize=8.2, color="#333333")
    ax_r.text(0, -1.72, "橙色节点：4 卷到 0，5 卷到 1", ha="center", fontsize=8.2, color="#333333")
    ax_r.set_xlim(-1.68, 1.68)
    ax_r.set_ylim(-1.95, 1.66)
    ax_r.set_aspect("equal")
    ax_r.axis("off")
    ax_r.set_title("首尾相接：索引 5 之后接回 0", fontsize=10)
    return save(fig, "5.4", "dft-periodic-extension", output_dir)


def _dft_matrix_example(output_dir: Path | None = None) -> Path:
    """算一遍：N=4 DFT 矩阵（W_4=-j）乘 x=[1,2,3,4] 得 X=[10,-2+2j,-2,-2-2j]。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.6)
    ax.set_xlim(0, 17.6)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    W = [
        ["$1$", "$1$", "$1$", "$1$"],
        ["$1$", "$-j$", "$-1$", "$j$"],
        ["$1$", "$-1$", "$1$", "$-1$"],
        ["$1$", "$j$", "$-1$", "$-j$"],
    ]
    cell_colors = [["#000000"] * 4 for _ in range(4)]
    for c in range(4):
        cell_colors[1][c] = SECONDARY

    cx, cy = 2.9, 4.5
    col_w, row_h = 0.82, 0.62
    w, h = matrix(ax, (cx, cy), W, fontsize=10.5, col_w=col_w, row_h=row_h, cell_colors=cell_colors)
    for n in range(4):
        ax.text(cx - w / 2 + (n + 0.5) * col_w, cy + h / 2 + 0.16, "$n=%d$" % n, ha="center", fontsize=8.2, color="#555555")
    for k in range(4):
        ax.text(cx - w / 2 - 0.55, cy + h / 2 - (k + 0.5) * row_h, "$k=%d$" % k, ha="right", va="center",
                fontsize=8.2, color=SECONDARY if k == 1 else "#555555")
    ax.text(cx, cy + h / 2 + 0.62, "DFT 矩阵 $W$：第 $k$ 行第 $n$ 列 = $W_4^{kn}$", ha="center", fontsize=9.5)

    ax.text(5.2, cy, r"$\cdot$", ha="center", va="center", fontsize=14)
    xvec = [["$1$"], ["$2$"], ["$3$"], ["$4$"]]
    _, hx = matrix(ax, (6.26, cy), xvec, fontsize=10.5, col_w=0.72, row_h=row_h)
    ax.text(6.26, cy + hx / 2 + 0.62, "输入 $x$", ha="center", fontsize=9.5)
    ax.text(6.26, cy + hx / 2 + 0.16, "$n=0..3$", ha="center", fontsize=8.2, color="#555555")

    ax.text(7.32, cy, "$=$", ha="center", va="center", fontsize=13)
    xout = [["$10$"], ["$-2+2j$"], ["$-2$"], ["$-2-2j$"]]
    out_colors = [["#000000"], [SECONDARY], ["#000000"], [SECONDARY]]
    matrix(ax, (8.75, cy), xout, fontsize=9.8, col_w=1.45, row_h=row_h, cell_colors=out_colors)
    ax.text(8.75, cy + h / 2 + 0.62, "输出 $X$", ha="center", fontsize=9.5)
    ax.text(8.75, cy + h / 2 + 0.16, "$k=0..3$", ha="center", fontsize=8.2, color="#555555")

    notes = [
        ("$W_4=e^{-j2\\pi/4}=-j$", PRIMARY),
        ("第 $k=1$ 行展开：", "#333333"),
        ("$1\\cdot1+2\\cdot(-j)+3\\cdot(-1)+4\\cdot j$", "#333333"),
        ("$= -2+2j$", SECONDARY),
        ("共轭对称：$X[3]=X^*[1]=-2-2j$", SECONDARY),
        ("帕塞瓦尔：$\\sum|x|^2=1+4+9+16=30$", GREEN),
        ("$\\frac{1}{4}\\sum|X|^2=\\frac{100+8+4+8}{4}=30$", GREEN),
    ]
    for i, (txt, c) in enumerate(notes):
        ax.text(10.35, 7.0 - i * 0.72, txt, fontsize=8.8, color=c, va="center")

    ax.set_title("算一遍：$N=4$ DFT 就是矩阵 $W$ 乘列向量 $x$（$x=[1,2,3,4]$）", fontsize=10.5)
    return save(fig, "5.4", "dft-matrix-example", output_dir)


def _conv_theorem_example(output_dir: Path | None = None) -> Path:
    """3.2 圆周卷积定理：x1=[1,2,3,4]、x2=[1,1,1,0]（N=4），时域圆周卷积与频域逐点相乘一致。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    x1 = np.array([1.0, 2.0, 3.0, 4.0])
    x2 = np.array([1.0, 1.0, 1.0, 0.0])
    X1, X2 = np.fft.fft(x1), np.fft.fft(x2)
    P = X1 * X2
    y = np.fft.ifft(P).real

    fig = plt.figure(figsize=(10.2, 5.6))
    gs = GridSpec(2, 3, figure=fig, hspace=0.55, wspace=0.28)

    specs_top = [
        (np.arange(4), x1, PRIMARY, "$x_1[n]$（时域）", 5.4),
        (np.arange(4), x2, ORANGE, "$x_2[n]$（时域，补 1 个 0 到 $N=4$）", 5.4),
        (np.arange(4), y, GREEN, "$y[n]$：圆周卷积结果", 11.5),
    ]
    for idx, (k, v, c, title, ymax) in enumerate(specs_top):
        ax = fig.add_subplot(gs[0, idx])
        _stem_values(ax, k, v, c, fmt="%g", dy=0.2 * ymax / 5.4)
        ax.set_xlim(-0.6, 3.6)
        ax.set_ylim(0, ymax)
        ax.set_xticks(k)
        ax.set_xlabel("样本序号 $n$", fontsize=9)
        if idx == 0:
            ax.set_ylabel("幅度", fontsize=9)
        ax.tick_params(labelsize=8.5)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, axis="y", ls="--")

    specs_bot = [
        (np.abs(X1), PRIMARY, "$|X_1[k]|$", 12.5),
        (np.abs(X2), ORANGE, "$|X_2[k]|$", 12.5),
        (np.abs(P), GREEN, "$|P[k]|=|X_1[k]\\,X_2[k]|$", 40.0),
    ]
    for idx, (mag, c, title, ymax) in enumerate(specs_bot):
        ax = fig.add_subplot(gs[1, idx])
        k = np.arange(4)
        ax.bar(k, mag, width=0.55, color=c, alpha=0.35, edgecolor=c, lw=1.3)
        for kk, vv in zip(k, mag):
            ax.text(kk, vv + 0.025 * ymax, "%.2g" % vv, ha="center", va="bottom", fontsize=8.3, color=c)
        ax.set_xlim(-0.6, 3.6)
        ax.set_ylim(0, ymax)
        ax.set_xticks(k)
        ax.set_xlabel("频点序号 $k$", fontsize=9)
        if idx == 0:
            ax.set_ylabel("幅度", fontsize=9)
        ax.tick_params(labelsize=8.5)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, axis="y", ls="--")
        if idx == 2:
            ax.text(0.03, 0.97, "$P[k]=X_1[k]X_2[k]$\n$=[30,\\ 2+2j,\\ -2,\\ 2-2j]$",
                    transform=ax.transAxes, va="top", fontsize=8.2, color="#333333")

    fig.suptitle("圆周卷积定理（$N=4$ 数值例）：上排时域圆周卷积，下排各自 DFT 后逐点相乘", fontsize=11.2)
    return save(fig, "5.4", "conv-theorem-example", output_dir)


def _linear_vs_circular(output_dir: Path | None = None) -> Path:
    """3.3 线性卷积与圆周卷积：x1=[1,2,3,4]（L=4）、x2=[1,1,1]（M=3）；N=4 卷绕出错，N=8 补零后一致。"""
    fig, axes = panel_grid(3, width=3.5, height=3.8)
    x1 = np.array([1.0, 2.0, 3.0, 4.0])
    x2 = np.array([1.0, 1.0, 1.0])
    lin = np.convolve(x1, x2)  # [1, 3, 6, 9, 7, 4]
    c4 = np.array([lin[0] + lin[4], lin[1] + lin[5], lin[2], lin[3]])  # [8, 7, 6, 9]
    c8 = np.round(np.fft.ifft(np.fft.fft(x1, 8) * np.fft.fft(x2, 8)).real, 6)

    ax = axes[0]
    n1 = np.arange(len(lin))
    _stem_values(ax, n1, lin, PRIMARY, fmt="%g", dy=0.35)
    ax.set_xlim(-0.6, 5.6)
    ax.set_ylim(0, 12.5)
    ax.set_xticks(n1)
    ax.set_xlabel("n")
    ax.set_ylabel("幅度")
    ax.set_title("线性卷积：长 $L+M-1=6$", fontsize=10)
    ax.grid(True, axis="y", ls="--")

    ax = axes[1]
    n4 = np.arange(4)
    base = lin[:4]
    wrap = np.array([lin[4], lin[5], 0.0, 0.0])
    ax.bar(n4, base, width=0.55, color=PRIMARY, alpha=0.35, edgecolor=PRIMARY, lw=1.3)
    ax.bar(n4, wrap, bottom=base, width=0.55, color=ORANGE, alpha=0.55, edgecolor=ORANGE, lw=1.3)
    ax.vlines([4, 5], 0, lin[4:], color=GREY, lw=1.3, ls="--")
    ax.plot([4, 5], lin[4:], "o", color=GREY, ms=4.5)
    ax.text(4, lin[4] + 0.35, "7", ha="center", fontsize=8.3, color=GREY)
    ax.text(5, lin[5] + 0.35, "4", ha="center", fontsize=8.3, color=GREY)
    for i in range(4):
        ax.text(i, base[i] + wrap[i] + 0.35, "%d" % round(base[i] + wrap[i]), ha="center", fontsize=9, color="#333333")
    ax.text(0, base[0] + wrap[0] / 2, "1+7", ha="center", va="center", fontsize=8.2, color="#333333")
    ax.text(1, base[1] + wrap[1] / 2, "3+4", ha="center", va="center", fontsize=8.2, color="#333333")
    ax.set_xlim(-0.6, 5.6)
    ax.set_ylim(0, 12.5)
    ax.set_xticks(np.arange(6))
    ax.set_xlabel("n")
    ax.set_title("$N=4$ 圆周卷积：尾部卷回叠加", fontsize=10)
    ax.text(0.03, 0.97, "灰杆是线性卷积多出的 2 项（7、4）\n卷到头部叠加（橙色段），结果出错",
            transform=ax.transAxes, va="top", fontsize=8.0, color=ORANGE)
    ax.grid(True, axis="y", ls="--")

    ax = axes[2]
    n8 = np.arange(8)
    _stem_values(ax, n8, c8, GREEN, fmt="%g", dy=0.35)
    ax.set_xlim(-0.6, 7.6)
    ax.set_ylim(0, 12.5)
    ax.set_xticks(n8)
    ax.set_xlabel("n")
    ax.set_title("$N=8\\geq L+M-1$：补零后一致", fontsize=10)
    ax.text(0.03, 0.97, "两条序列补 0 到 8 点：\n尾巴有位置放，不再卷回", transform=ax.transAxes,
            va="top", fontsize=8.2, color=GREEN)
    ax.grid(True, axis="y", ls="--")

    fig.suptitle("线性卷积 vs 圆周卷积：同一对序列 $x_1=[1,2,3,4]$、$x_2=[1,1,1]$", fontsize=11.2)
    return save(fig, "5.4", "linear-vs-circular-conv", output_dir)


def _window_comparison(output_dir: Path | None = None) -> Path:
    """4.2 四种窗：上排时域形状，下排对数幅度谱，标主瓣宽度与最高旁瓣（正文表格数值）。"""
    fig, axes = panel_grid(8, ncols=4, width=2.55, height=2.55)
    N = 64
    n = np.arange(N)
    windows = [
        ("矩形窗", np.ones(N), PRIMARY, "2 格", "-13 dB"),
        ("汉宁窗", 0.5 - 0.5 * np.cos(2 * np.pi * n / N), SECONDARY, "4 格", "-31 dB"),
        ("汉明窗", 0.54 - 0.46 * np.cos(2 * np.pi * n / N), GREEN, "4 格", "-41 dB"),
        ("布莱克曼窗", 0.42 - 0.5 * np.cos(2 * np.pi * n / N) + 0.08 * np.cos(4 * np.pi * n / N),
         PURPLE, "6 格", "-57 dB"),
    ]
    for i, (name, w, c, ml, sl) in enumerate(windows):
        ax_t = axes[i]
        ax_t.plot(n, w, color=c, lw=1.6)
        ax_t.fill_between(n, 0, w, color=c, alpha=0.12, lw=0)
        ax_t.set_xlim(0, N - 1)
        ax_t.set_ylim(0, 1.18)
        ax_t.set_xticks([0, 32, 63])
        if i == 0:
            ax_t.set_ylabel("窗值")
            ax_t.set_xlabel("样本序号 $n$")
        ax_t.tick_params(labelsize=8)
        ax_t.set_title(name, fontsize=10)
        ax_t.grid(True, axis="y", ls="--")

        ax_f = axes[4 + i]
        W = np.fft.rfft(w, 16384)
        f = np.fft.rfftfreq(16384, d=1.0) * N
        mag = 20 * np.log10(np.abs(W) / np.abs(W).max() + 1e-15)
        sel = f <= 10
        ax_f.plot(f[sel], mag[sel], color=c, lw=1.4)
        ax_f.axhline(0, color=GREY, lw=0.7)
        ax_f.set_xlim(0, 10)
        ax_f.set_ylim(-90, 5)
        ax_f.set_xticks([0, 2, 4, 6, 8, 10])
        if i == 0:
            ax_f.set_ylabel("归一化幅度 (dB)")
            ax_f.set_xlabel("频率（单位 $2\\pi/N$）")
        ax_f.tick_params(labelsize=8)
        ax_f.set_title("主瓣 %s，最高旁瓣 %s" % (ml, sl), fontsize=8.5)
        ax_f.grid(True, ls="--")

    fig.suptitle("四种常用窗（$N=64$）：上排时域形状，下排对数幅度谱", fontsize=11.2)
    return save(fig, "5.4", "window-comparison", output_dir)


def _leakage_resolution(output_dir: Path | None = None) -> Path:
    """4.3 泄漏与分辨率：强音 16.3 格、弱音 24 格（-40 dB）；矩形窗淹没弱音、汉宁窗可辨；补零只加密栅栏。"""
    fig, axes = panel_grid(4, ncols=2, width=4.6, height=3.25)

    N = 128
    n = np.arange(N)
    x = np.exp(1j * 2 * np.pi * 16.3 * n / N) + 0.01 * np.exp(1j * 2 * np.pi * 24.0 * n / N)
    for ax, name, w, c, subtitle in (
        (axes[0], "矩形窗", np.ones(N), PRIMARY, "矩形窗：弱音被旁瓣淹没"),
        (axes[1], "汉宁窗", 0.5 - 0.5 * np.cos(2 * np.pi * n / N), SECONDARY, "汉宁窗：弱音清晰可辨"),
    ):
        X = np.fft.fft(x * w, 4096)
        f = np.fft.fftfreq(4096, d=1.0) * N
        order = np.argsort(f)
        f = f[order]
        mag = 20 * np.log10(np.abs(X[order]) / np.abs(X[order]).max() + 1e-15)
        sel = (f >= 8) & (f <= 32)
        ax.plot(f[sel], mag[sel], color=c, lw=1.5)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline(24, color=ORANGE, ls=":", lw=1.0)
        ax.set_xlim(8, 32)
        ax.set_ylim(-90, 6)
        ax.set_xlabel("频率（格，单位 $2\\pi/N$）")
        ax.set_ylabel("归一化幅度 (dB)")
        ax.set_title(subtitle, fontsize=10)
        ax.grid(True, ls="--")
        if name == "矩形窗":
            ax.annotate("强音 0 dB", xy=(16.3, 0), xytext=(9.0, -8), fontsize=8.5, color=PRIMARY,
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
            ax.annotate("弱音 -40 dB 落在\n-29 dB 旁瓣下面", xy=(24, -29), xytext=(31.4, -76), fontsize=8.3,
                        color=ORANGE, ha="right",
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
        else:
            ax.annotate("强音 0 dB", xy=(16.3, 0), xytext=(9.0, -8), fontsize=8.5, color=PRIMARY,
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
            ax.plot([24], [-40], "v", color=ORANGE, ms=6)
            ax.annotate("弱音 -40 dB\n清晰可辨", xy=(24, -40), xytext=(31.4, -76), fontsize=8.3,
                        color=ORANGE, ha="right",
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))

    N2 = 64
    n2 = np.arange(N2)
    tone = np.exp(1j * 2 * np.pi * 16.5 * n2 / N2)
    Xn = np.fft.fft(tone)
    mag_n = 20 * np.log10(np.abs(Xn) / N2 + 1e-15)
    Xp = np.fft.fft(tone, N2 * 8)
    fp = np.fft.fftfreq(N2 * 8, d=1.0) * N2
    order = np.argsort(fp)
    fp = fp[order]
    mag_p = 20 * np.log10(np.abs(Xp[order]) / N2 + 1e-15)

    ax = axes[2]
    sel = (fp >= 11) & (fp <= 22)
    ax.plot(fp[sel], mag_p[sel], color=GREY, lw=1.2)
    ks = np.arange(11, 23)
    ax.vlines(ks, -90, mag_n[ks], color=PRIMARY, lw=1.1)
    ax.plot(ks, mag_n[ks], "o", color=PRIMARY, ms=4)
    ax.set_xlim(11, 22)
    ax.set_ylim(-90, 6)
    ax.set_xlabel("频率（格，单位 $2\\pi/N$）")
    ax.set_ylabel("归一化幅度 (dB)")
    ax.set_title("$N=64$ 点 DFT：一根谱线摊到两格", fontsize=10)
    ax.grid(True, ls="--")
    ax.text(11.25, -86, "真实谱线在 16.5 格（灰线峰值 0 dB）\n整数格 16、17 各读到 -3.9 dB",
            fontsize=8.1, color=PRIMARY, va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5))

    ax = axes[3]
    ax.plot(fp[sel], mag_p[sel], color=GREY, lw=1.2)
    ax.plot(fp[sel], mag_p[sel], "o", color=ORANGE, ms=2.2)
    ax.vlines(ks, -90, mag_n[ks], color=PRIMARY, lw=1.1)
    ax.plot(ks, mag_n[ks], "o", color=PRIMARY, ms=4)
    ax.annotate("", xy=(15.5, 2.5), xytext=(17.5, 2.5),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax.text(16.5, 3.1, "主瓣仍 2 格", ha="center", fontsize=8.3, color=GREEN)
    ax.set_xlim(11, 22)
    ax.set_ylim(-90, 6)
    ax.set_xlabel("频率（格，单位 $2\\pi/N$）")
    ax.set_title("补零 8 倍：只加密栅栏，不改变泄漏", fontsize=10)
    ax.grid(True, ls="--")
    ax.text(11.25, -86, "补零后每 1/8 格一个读数，\n看到 16.5 格的真峰；主瓣宽度由窗长定",
            fontsize=8.1, color="#333333", va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5))

    fig.suptitle("频谱泄漏与分辨率：旁瓣淹没弱音，补零只细化读数", fontsize=11.2)
    return save(fig, "5.4", "leakage-resolution", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _dft_sampling(output_dir),
        _circular_convolution(output_dir),
        _twiddle_circle(output_dir),
        _periodic_extension(output_dir),
        _dft_matrix_example(output_dir),
        _conv_theorem_example(output_dir),
        _linear_vs_circular(output_dir),
        _window_comparison(output_dir),
        _leakage_resolution(output_dir),
    ]
