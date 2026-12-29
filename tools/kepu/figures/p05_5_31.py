"""5.31 状态空间与现代控制：状态空间框图与能控/能观示意。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["5.31"]


def _block_diagram(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph statespace {
  rankdir=LR;
  graph [label="状态空间框图：B 注入输入、A 决定内部耦合、C 取出输出", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=13, margin="0.13,0.07"];
  edge [fontsize=11];

  U [label="u(t)"];
  B [label="B"];
  S1 [shape=circle, label="+", width=0.42, fixedsize=true];
  I [label="∫"];
  X [label="x(t)"];
  C [label="C"];
  S2 [shape=circle, label="+", width=0.42, fixedsize=true];
  Y [label="y(t)"];
  A [label="A"];
  D [label="D", style="rounded,dashed"];

  U -> B;
  B -> S1;
  S1 -> I;
  I -> X;
  X -> C;
  C -> S2;
  S2 -> Y;
  X -> A [constraint=false];
  A -> S1 [label="A x", constraint=false];
  U -> D [style=dashed, constraint=false];
  D -> S2 [style=dashed, label="D u", constraint=false];
}
"""
    return save_dot(dot_source, "5.31", "state-space-block", output_dir)


def _reachability(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.2))

    def box(ax, xy, text, color):
        ax.add_patch(FancyBboxPatch((xy[0] - 0.42, xy[1] - 0.24), 0.84, 0.48,
                                    boxstyle="round,pad=0.05", linewidth=1.6,
                                    edgecolor=color, facecolor="#EAF2F8"))
        ax.text(xy[0], xy[1], text, ha="center", va="center", fontsize=11)

    def arrow(ax, start, end, color, style="-|>", dashed=False):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style,
                                     mutation_scale=13, linewidth=1.6,
                                     color=color,
                                     linestyle="--" if dashed else "-"))

    for ax in (ax1, ax2):
        ax.set_xlim(-1.4, 5.4)
        ax.set_ylim(-1.1, 1.9)
        ax.axis("off")

    # 可控性：输入逐一驱动所有状态
    ax1.text(2.0, 1.62, "可控性：输入能否驱动每个状态", ha="center", fontsize=12)
    box(ax1, (-0.6, 0.6), "输入 $u$", SECONDARY)
    box(ax1, (0.8, 0.6), "$x_1$", PRIMARY)
    box(ax1, (2.2, 0.6), "$x_2$", PRIMARY)
    box(ax1, (3.6, 0.6), "$x_3$", PRIMARY)
    box(ax1, (4.8, 0.6), "输出 $y$", ACCENT)
    for a, b in [((-0.18, 0.6), (0.38, 0.6)), ((1.22, 0.6), (1.78, 0.6)),
                 ((2.62, 0.6), (3.18, 0.6)), ((4.02, 0.6), (4.38, 0.6))]:
        arrow(ax1, a, b, OKABE_ITO["grey"])
    ax1.text(2.0, -0.25, "判据：$\\mathrm{rank}[B,\\ AB,\\ \\cdots,\\ A^{n-1}B]=n$",
             ha="center", fontsize=10.5)
    ax1.text(2.0, -0.68, "任一状态失去驱动通路，矩阵降秩即不可控",
             ha="center", fontsize=9.5, color=OKABE_ITO["grey"])

    # 可观性：所有状态都能汇入输出
    ax2.text(2.0, 1.62, "可观性：输出能否反映每个状态", ha="center", fontsize=12)
    box(ax2, (0.8, 1.05), "$x_1$", PRIMARY)
    box(ax2, (0.8, 0.35), "$x_2$", PRIMARY)
    box(ax2, (0.8, -0.35), "$x_3$", PRIMARY)
    box(ax2, (3.6, 0.35), "输出 $y$", ACCENT)
    for y0 in (1.05, 0.35, -0.35):
        arrow(ax2, (1.22, y0), (3.18, 0.35), OKABE_ITO["grey"])
    box(ax2, (4.8, 0.35), "观测器 $\\hat{x}$", SECONDARY)
    arrow(ax2, (4.02, 0.35), (4.38, 0.35), OKABE_ITO["grey"])
    ax2.text(2.0, -0.85, "判据：$\\mathrm{rank}[C^{\\mathsf{T}},\\ A^{\\mathsf{T}}C^{\\mathsf{T}},\\ \\cdots]=n$",
             ha="center", fontsize=10.5)

    fig.tight_layout()
    return save_svg(fig, "5.31", "controllability-observability", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.31）：状态取法、传递函数、状态轨迹、极点配置、观测器、卡尔曼
# ---------------------------------------------------------------------------

import matplotlib.patches as mp  # noqa: E402
import numpy as np  # noqa: E402

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    dot_graph,
    flow_nodes,
    matrix,
    panel_grid,
    save,
)


def _pbox(ax, x0, y0, x1, y1, text, color=PRIMARY, fc="#FFFFFF", fs=9.5, lw=1.4, ls="-"):
    ax.add_patch(
        FancyBboxPatch(
            (x0, y0), x1 - x0, y1 - y0,
            boxstyle="round,pad=0.04,rounding_size=0.1",
            facecolor=fc, edgecolor=color, lw=lw, linestyle=ls,
        )
    )
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, color="#222222")


def _parrow(ax, p0, p1, color="#333333", lw=1.3, ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=11, color=color, lw=lw,
            linestyle=ls, shrinkA=0, shrinkB=0,
        )
    )


def _psum(ax, x, y, r=0.27, sign="+"):
    ax.add_patch(mp.Circle((x, y), r, facecolor="white", edgecolor="#333333", lw=1.3, zorder=3))
    ax.text(x, y, sign, ha="center", va="center", fontsize=11, zorder=4)


def _state_choice(output_dir: Path | None = None) -> Path:
    """为什么需要状态变量：同一传函 G(s)=1/(s^2-s-2) 的能控/能观两套状态取法。"""
    fig, axes = panel_grid(2, width=4.8, height=4.0)
    specs = [
        ("取法 A：能控标准型", [["0", "1"], ["2", "1"]], [["0"], ["1"]], [["1", "0"]],
         "适合：状态反馈配极点"),
        ("取法 B：能观标准型", [["0", "2"], ["1", "1"]], [["1"], ["0"]], [["0", "1"]],
         "适合：设计状态观测器"),
    ]
    for ax, (title, A, B, C, note) in zip(axes, specs):
        ax.set_xlim(0, 16)
        ax.set_ylim(0, 13)
        ax.axis("off")
        ax.set_title(title, fontsize=10.5)
        ax.text(5.5, 11.2, "$A=$", fontsize=10.5, ha="right", va="center")
        matrix(ax, (7.85, 11.2), A, col_w=1.2, row_h=0.95, fontsize=11)
        ax.text(3.3, 8.6, "$B=$", fontsize=10.5, ha="right", va="center")
        matrix(ax, (4.8, 8.6), B, col_w=1.0, row_h=0.95, fontsize=11)
        ax.text(7.6, 8.6, "$C=$", fontsize=10.5, ha="right", va="center")
        matrix(ax, (9.9, 8.6), C, col_w=1.2, row_h=0.95, fontsize=11)

        ax.text(8.0, 6.3, r"$\dot{x}=Ax+Bu,\quad y=Cx$", ha="center", fontsize=11)
        ax.text(8.0, 5.1, r"特征多项式：$s^2-s-2=(s-2)(s+1)$", ha="center", fontsize=10.5)
        ax.text(8.0, 3.9, r"特征值：$+2$（不稳定）、$-1$", ha="center", fontsize=10.5)
        ax.text(8.0, 2.7, r"传函：$G(s)=C(sI-A)^{-1}B=\frac{1}{s^2-s-2}$", ha="center", fontsize=10.5)
        ax.text(8.0, 1.4, note, ha="center", fontsize=9.5, color="#555555")
    fig.suptitle("同一传递函数，两套不同的状态取法：内部怎么记可选，端口行为不变", fontsize=11)
    return save(fig, "5.31", "state-choice", output_dir)


def _transfer_from_state(output_dir: Path | None = None) -> Path:
    """状态方程与传递函数：内部状态全貌 vs 端口黑箱。"""
    fig, axes = panel_grid(
        2, width=4.9, height=3.8, gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    ax = axes[0]
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("内部视角：状态空间（保留全部状态）", fontsize=10.5)
    ax.text(0.15, 3.8, "$u$", fontsize=11, va="center")
    _parrow(ax, (0.55, 3.8), (1.15, 3.8))
    _pbox(ax, 1.15, 3.45, 2.05, 4.15, "$B$")
    _parrow(ax, (2.05, 3.8), (2.62, 3.8))
    _psum(ax, 2.92, 3.8)
    _parrow(ax, (3.19, 3.8), (3.72, 3.8))
    _pbox(ax, 3.72, 3.4, 4.88, 4.2, "$1/s$")
    _parrow(ax, (4.88, 3.8), (5.4, 3.8))
    ax.text(5.5, 3.8, "$x$", fontsize=11, va="center")
    _parrow(ax, (5.85, 3.8), (6.28, 3.8))
    _pbox(ax, 6.28, 3.45, 7.18, 4.15, "$C$")
    _parrow(ax, (7.18, 3.8), (7.72, 3.8))
    _psum(ax, 8.02, 3.8)
    _parrow(ax, (8.29, 3.8), (9.0, 3.8))
    ax.text(9.1, 3.8, "$y$", fontsize=11, va="center")

    # A 反馈
    ax.plot([5.55, 5.55], [3.8, 2.2], color=ORANGE, lw=1.2)
    ax.plot([5.55, 5.0], [2.2, 2.2], color=ORANGE, lw=1.2)
    ax.plot([3.95, 2.92], [2.2, 2.2], color=ORANGE, lw=1.2)
    _parrow(ax, (2.92, 2.2), (2.92, 3.51), color=ORANGE, lw=1.2)
    _pbox(ax, 3.95, 1.95, 5.0, 2.45, "$A$", color=ORANGE, fs=10)

    # D 直通（虚线）
    ax.plot([0.85, 0.85], [3.8, 1.0], color=GREY, lw=1.1, ls="--")
    ax.plot([0.85, 3.0], [1.0, 1.0], color=GREY, lw=1.1, ls="--")
    ax.plot([4.55, 7.95], [1.0, 1.0], color=GREY, lw=1.1, ls="--")
    _parrow(ax, (7.95, 1.0), (8.02, 3.5), color=GREY, lw=1.1, ls="--")
    _pbox(ax, 3.0, 0.72, 4.55, 1.28, "$D$（多为 0）", color=GREY, fs=8.5, ls="--")
    ax.text(5.5, 0.18, "输入从 $B$ 注入，状态按 $A$ 耦合，输出由 $C$ 取出", ha="center", fontsize=8.8, color="#555555")

    ax2 = axes[1]
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 6.5)
    ax2.axis("off")
    ax2.set_title("外部视角：传递函数（只看端口）", fontsize=10.5)
    _pbox(ax2, 1.9, 2.6, 6.3, 4.4, "$G(s)$", fc="#EAF2F8", fs=16)
    ax2.text(4.1, 3.0, "黑箱：只看 $u$ 与 $y$", ha="center", fontsize=9, color="#555555")
    _parrow(ax2, (0.3, 3.5), (1.9, 3.5))
    ax2.text(0.35, 3.8, "$u$", fontsize=11)
    _parrow(ax2, (6.3, 3.5), (7.7, 3.5))
    ax2.text(7.35, 3.8, "$y$", fontsize=11)
    ax2.text(4.0, 1.65, r"$G(s)=C(sI-A)^{-1}B+D$", ha="center", fontsize=12)
    ax2.text(4.0, 0.72, "单入单出：一个标量传函\n多入多出：传递函数矩阵", ha="center", fontsize=9.5, color="#333333")
    fig.suptitle("传递函数是状态空间的“端口压缩视图”：内部全貌 vs 外部黑箱", fontsize=11)
    return save(fig, "5.31", "transfer-from-state", output_dir)


def _state_trajectory(output_dir: Path | None = None) -> Path:
    """状态转移矩阵的几何图像：A=[[0,1],[-4,-0.8]]，特征值 -0.4 +/- j1.96。"""
    A = np.array([[0.0, 1.0], [-4.0, -0.8]])
    B = np.array([0.0, 1.0])

    def sim(x0, u=0.0, t_end=8.0, dt=0.004):
        n = int(t_end / dt)
        ts = np.linspace(0, t_end, n + 1)
        xs = np.zeros((n + 1, 2))
        x = np.array(x0, float)
        xs[0] = x

        def f(v):
            return A @ v + B * u

        for i in range(n):
            k1 = f(x)
            k2 = f(x + dt / 2 * k1)
            k3 = f(x + dt / 2 * k2)
            k4 = f(x + dt * k3)
            x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            xs[i + 1] = x
        return ts, xs

    fig, axes = panel_grid(3, width=3.75, height=3.6)
    ax = axes[0]
    inits = [(2.2, 0.0), (0.0, 2.2), (-2.0, 1.2), (-1.5, -1.8), (1.2, -1.8), (2.0, 1.5)]
    for k, x0 in enumerate(inits):
        ts, xs = sim(x0)
        ax.plot(xs[:, 0], xs[:, 1], color=PRIMARY, lw=1.3, alpha=0.8)
        ax.plot([x0[0]], [x0[1]], "o", color=PRIMARY, ms=4)
    ts, xc = sim((1.8, 1.6), u=1.0)
    ax.plot(xc[:, 0], xc[:, 1], color=SECONDARY, lw=2.0)
    ax.plot([0.25], [0.0], "*", color=ORANGE, ms=13, zorder=6)
    ax.annotate("受控平衡点\n$(0.25,0)$", xy=(0.25, 0.0), xytext=(0.9, -2.15), fontsize=8.5,
                color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.85))
    ax.plot([0.0], [0.0], "o", color="#222222", ms=5)
    ax.text(0.1, -0.45, "原点", fontsize=8.5, color="#333333",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(-2.45, 2.2, "零输入", fontsize=8.8, color=PRIMARY,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(0.85, 2.2, "受控 $u=1$", fontsize=8.8, color=SECONDARY,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-2.6, 2.6)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("$x_1$")
    ax.set_ylabel("$x_2$")
    ax.grid(True, ls="--")
    ax.set_title("相平面：零输入螺旋收敛", fontsize=10)

    ax = axes[1]
    ax.axvspan(-2.4, 0, color="#E8F5EE", lw=0)
    ax.axvspan(0, 0.9, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    lam = np.linalg.eigvals(A)
    for p in lam:
        ax.plot([p.real], [p.imag], "x", color=SECONDARY, ms=11, mew=2.2, zorder=5)
    ax.text(-2.3, 2.45, r"$\lambda=-0.4\pm j1.96$", fontsize=9.5, color=SECONDARY)
    ax.annotate("", xy=(-0.4, 1.96), xytext=(-0.4, 0.0),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0, ls="--"))
    ax.text(-0.35, 1.0, "虚部 1.96\n振荡快慢", fontsize=8.2, color=ORANGE, ha="left")
    ax.annotate("", xy=(-0.4, 0.0), xytext=(0.0, 0.0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(-0.6, -0.45, "实部 -0.4\n衰减快慢", fontsize=8.2, color=PRIMARY, ha="center")
    ax.text(-2.25, -2.55, "左半平面：实部 < 0 $\\to$ 衰减", fontsize=8.5, color="#555555")
    ax.set_xlim(-2.4, 0.9)
    ax.set_ylim(-2.8, 2.8)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部 $j\\omega$")
    ax.grid(True, ls=":")
    ax.set_title("A 的特征值 = 系统极点", fontsize=10)

    ax = axes[2]
    ts, x0s = sim((2.0, 1.5), u=0.0)
    ts, x1s = sim((2.0, 1.5), u=1.0)
    ax.plot(ts, x0s[:, 0], color=PRIMARY, lw=1.8, label="零输入 $x_1$")
    ax.plot(ts, x1s[:, 0], color=SECONDARY, lw=1.8, label="受控 $x_1$（$u=1$）")
    ax.axhline(0.25, color=GREY, ls="--", lw=1.0)
    ax.text(7.9, 0.38, "稳态 0.25", ha="right", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 8)
    ax.set_ylim(-2.4, 2.6)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("$x_1$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("时间波形：$e^{At}$ 推向平衡点", fontsize=10)

    fig.suptitle("状态转移矩阵 $e^{At}$ 决定零输入轨迹；叠加输入后轨迹被推到新的平衡点", fontsize=11)
    return save(fig, "5.31", "state-trajectory", output_dir)


def _pole_placement_matrix(output_dir: Path | None = None) -> Path:
    """算一遍：把不稳定极点搬到 -2、-3 的矩阵数值流。"""
    fig, (ax,) = panel_grid(1, width=13.6, height=4.8)
    ax.set_xlim(0, 17.0)
    ax.set_ylim(0, 8.3)
    ax.axis("off")
    ax.set_title("算一遍：令闭环特征多项式等于期望多项式，逐项定出 $K=[8\\ 6]$", fontsize=11.5, pad=10)

    for x0, x1 in ((0.1, 4.5), (4.9, 8.9), (9.3, 12.7), (13.1, 16.9)):
        ax.add_patch(
            FancyBboxPatch((x0, 0.9), x1 - x0, 6.4, boxstyle="round,pad=0.04,rounding_size=0.15",
                           facecolor="#FBFCFD", edgecolor=PRIMARY, lw=1.3)
        )

    # 1) 开环
    ax.text(2.3, 6.85, "1) 开环：$A$、$B$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(0.25, 5.75, "$A=$", fontsize=10, va="center")
    matrix(ax, (1.35, 5.75), [["0", "1"], ["2", "1"]], col_w=0.6, row_h=0.52, fontsize=10)
    ax.text(2.45, 5.75, "$B=$", fontsize=10, va="center")
    matrix(ax, (3.45, 5.75), [["0"], ["1"]], col_w=0.55, row_h=0.52, fontsize=10)
    ax.text(2.3, 4.55, r"$\det(sI-A)=s^2-s-2$", ha="center", fontsize=10)
    ax.text(2.3, 3.9, r"$=(s-2)(s+1)$", ha="center", fontsize=10)
    ax.text(2.3, 3.15, r"极点：$+2$、$-1$", ha="center", fontsize=10)
    ax.text(2.3, 2.35, r"右半平面有 $+2$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(2.3, 1.65, r"$\to$ 不稳定", ha="center", fontsize=9.5, color=SECONDARY)

    # 2) 状态反馈
    ax.text(6.9, 6.85, "2) 状态反馈 $u=-Kx$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(6.9, 6.2, r"$K=[k_1\ \ k_2]$", ha="center", fontsize=10)
    ax.text(6.9, 5.55, "$A-BK=$", ha="center", fontsize=10)
    matrix(ax, (6.9, 4.65), [["0", "1"], ["2-k_1", "1-k_2"]], col_w=0.95, row_h=0.55, fontsize=10)
    ax.text(6.9, 3.45, r"$\det(sI-(A-BK))$", ha="center", fontsize=10)
    ax.text(6.9, 2.75, r"$=s^2+(k_2-1)s+(k_1-2)$", ha="center", fontsize=10)
    ax.text(6.9, 1.95, r"含未知 $k_1$、$k_2$", ha="center", fontsize=9.5, color="#555555")
    ax.text(6.9, 1.3, "闭环极点由此多项式决定", ha="center", fontsize=9, color="#555555")

    # 3) 期望多项式
    ax.text(11.0, 6.85, "3) 期望极点 $-2$、$-3$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(11.0, 5.8, "期望特征多项式", ha="center", fontsize=10)
    ax.text(11.0, 4.9, r"$(s+2)(s+3)$", ha="center", fontsize=11)
    ax.text(11.0, 4.0, r"$=s^2+5s+6$", ha="center", fontsize=11)
    ax.text(11.0, 3.0, "令两个多项式恒等", ha="center", fontsize=10)
    ax.text(11.0, 2.25, r"$\to$ 同次幂系数相等", ha="center", fontsize=9.5)
    ax.text(11.0, 1.4, "期望极点由时域指标确定", ha="center", fontsize=9, color="#555555")

    # 4) 对照求解
    ax.text(15.0, 6.85, "4) 逐项对照解 $K$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(15.0, 6.05, r"$k_2-1=5\ \Rightarrow\ k_2=6$", ha="center", fontsize=10)
    ax.text(15.0, 5.3, r"$k_1-2=6\ \Rightarrow\ k_1=8$", ha="center", fontsize=10)
    ax.add_patch(
        FancyBboxPatch((13.75, 3.55), 2.5, 1.05, boxstyle="round,pad=0.04,rounding_size=0.12",
                       facecolor="#E8F5EE", edgecolor=GREEN, lw=1.5)
    )
    ax.text(15.0, 4.08, r"$K=[8\ \ 6]$", ha="center", va="center", fontsize=14, color=GREEN)
    ax.text(15.0, 2.95, r"闭环极点：$-2$、$-3$", ha="center", fontsize=10)
    ax.text(15.0, 2.2, "全在左半平面", ha="center", fontsize=9.5, color=GREEN)
    ax.text(15.0, 1.5, r"$\to$ 稳定", ha="center", fontsize=9.5, color=GREEN)

    for xa, xb in ((4.5, 4.9), (8.9, 9.3), (12.7, 13.1)):
        _parrow(ax, (xa, 4.1), (xb, 4.1), color="#333333", lw=1.5)
    return save(fig, "5.31", "pole-placement-matrix", output_dir)


def _pole_placement_step(output_dir: Path | None = None) -> Path:
    """极点配置前后：开环极点 +2、-1 发散，闭环极点 -2、-3 收敛。"""
    fig, axes = panel_grid(
        2, width=4.8, height=3.7, gridspec_kw={"width_ratios": [1.0, 1.3]}
    )
    ax = axes[0]
    ax.axvspan(-3.8, 0, color="#E8F5EE", lw=0)
    ax.axvspan(0, 2.8, color="#FDECEA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for p in (2.0, -1.0):
        ax.plot([p], [0], "x", color=SECONDARY, ms=11, mew=2.2, zorder=5)
    for p in (-2.0, -3.0):
        ax.plot([p], [0], "x", color=GREEN, ms=11, mew=2.2, zorder=5)
    ax.annotate("", xy=(-1.85, 0.28), xytext=(1.85, 0.28),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, ls="--",
                                connectionstyle="arc3,rad=0.22"))
    ax.annotate("", xy=(-2.85, -0.28), xytext=(-1.15, -0.28),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, ls="--"))
    ax.text(0.0, 0.95, "状态反馈搬极点", ha="center", fontsize=8.5, color="#555555")
    ax.text(2.55, 0.62, "开环：$+2$、$-1$", ha="right", fontsize=8.8, color=SECONDARY)
    ax.text(-2.4, -0.62, "闭环：$-2$、$-3$", ha="center", fontsize=8.8, color=GREEN)
    ax.text(0.1, -1.05, "右半平面：发散", fontsize=8.2, color=SECONDARY)
    ax.text(-3.65, -1.05, "左半平面：衰减", fontsize=8.2, color="#2E7D32")
    ax.set_xlim(-3.8, 2.8)
    ax.set_ylim(-1.25, 1.25)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    ax.grid(True, ls=":")
    ax.set_title("极点位置：开环 vs 闭环（$K=[8\\ 6]$）", fontsize=10)

    ax = axes[1]
    t = np.linspace(0, 1.8, 600)
    y_ol = -0.5 + np.exp(2 * t) / 6 + np.exp(-t) / 3
    y_cl = 1 - 3 * np.exp(-2 * t) + 2 * np.exp(-3 * t)
    ax.plot(t, y_ol, color=SECONDARY, lw=1.8, label="开环（极点 $+2$、$-1$）：发散")
    ax.plot(t, y_cl, color=GREEN, lw=2.0, label="闭环（极点 $-2$、$-3$）：收敛")
    ax.axhline(1, color=GREY, ls="--", lw=1.0)
    ax.text(0.05, 1.12, "稳态 1（已加前置增益 $N=6$）", fontsize=8.5, color="#555555")
    ax.plot([1.8], [y_ol[-1]], "o", color=SECONDARY, ms=5)
    ax.annotate("1.8 s 已到 5.65", xy=(1.8, y_ol[-1]), xytext=(0.75, 4.9), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 1.8)
    ax.set_ylim(-0.4, 6.2)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("输出 $y$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("阶跃响应：开环发散 vs 闭环收敛", fontsize=10)
    fig.suptitle("极点配置前后：开环极点 $+2$ 让响应发散，配置到 $-2$、$-3$ 后收敛到 1", fontsize=11)
    return save(fig, "5.31", "pole-placement-step", output_dir)


def _observer_structure(output_dir: Path | None = None) -> Path:
    """Luenberger 观测器结构 + 与状态反馈的组合（分离原理）。"""
    fig, axes = panel_grid(2, ncols=1, width=10.4, height=3.9)

    ax = axes[0]
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.set_title("Luenberger 观测器：复制对象模型 A、B、C，用输出误差经 L 校正", fontsize=10.5)
    ax.text(0.15, 3.7, "$u$", fontsize=11, va="center")
    _parrow(ax, (0.5, 3.7), (0.92, 3.7))
    _pbox(ax, 0.92, 3.35, 1.72, 4.05, "$B$")
    _parrow(ax, (1.72, 3.7), (2.03, 3.7))
    _psum(ax, 2.3, 3.7)
    _parrow(ax, (2.57, 3.7), (2.93, 3.7))
    _psum(ax, 3.2, 3.7)
    _parrow(ax, (3.47, 3.7), (3.68, 3.7))
    _pbox(ax, 3.68, 3.3, 4.78, 4.1, "$1/s$")
    _parrow(ax, (4.78, 3.7), (5.25, 3.7))
    ax.text(5.32, 4.1, r"$\tilde{x}_{\mathrm{obs}}$", fontsize=10.5, color=PRIMARY)
    ax.plot([5.55], [3.7], "o", color=PRIMARY, ms=4)
    _parrow(ax, (5.75, 3.7), (6.18, 3.7))
    _pbox(ax, 6.18, 3.35, 6.98, 4.05, "$C$")
    _parrow(ax, (6.98, 3.7), (7.42, 3.7))
    ax.text(7.5, 4.1, r"$\tilde{y}$", fontsize=10.5)
    _psum(ax, 8.55, 3.7)
    _parrow(ax, (7.95, 3.7), (8.28, 3.7))
    ax.text(8.25, 3.95, "$-$", fontsize=11, color=SECONDARY)
    ax.text(8.55, 5.2, "$y$", fontsize=11, ha="center")
    _parrow(ax, (8.55, 4.95), (8.55, 3.98))
    ax.text(8.75, 4.4, "$+$", fontsize=10, color=GREEN)
    _parrow(ax, (8.82, 3.7), (9.22, 3.7))
    _pbox(ax, 9.22, 3.35, 10.02, 4.05, "$L$")
    # L 校正路径：L 输出绕到底部，回到第一个求和点
    ax.plot([10.02, 10.55], [3.7, 3.7], color=SECONDARY, lw=1.2)
    ax.plot([10.55, 10.55], [3.7, 0.82], color=SECONDARY, lw=1.2)
    ax.plot([10.55, 2.3], [0.82, 0.82], color=SECONDARY, lw=1.2)
    _parrow(ax, (2.3, 0.82), (2.3, 3.42), color=SECONDARY, lw=1.2)
    ax.text(6.3, 0.45, r"$L\,(y-C\tilde{x}_{\mathrm{obs}})$", ha="center", fontsize=9.5, color=SECONDARY)
    # A 反馈
    ax.plot([5.55, 5.55], [3.7, 1.6], color=ORANGE, lw=1.2)
    ax.plot([5.55, 3.2], [1.6, 1.6], color=ORANGE, lw=1.2)
    _parrow(ax, (3.2, 1.6), (3.2, 3.42), color=ORANGE, lw=1.2)
    _pbox(ax, 4.0, 1.35, 4.95, 1.85, "$A$", color=ORANGE, fs=10)
    ax.text(6.1, 5.2, r"观测器极点 = $A-LC$ 的特征值", fontsize=9.5, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.set_title("组合：状态反馈 + 观测器（分离原理：两组极点可独立设计）", fontsize=10.5)
    ax.text(0.15, 3.8, "$r$", fontsize=11, va="center")
    _parrow(ax, (0.45, 3.8), (0.93, 3.8))
    _psum(ax, 1.2, 3.8)
    _parrow(ax, (1.47, 3.8), (3.58, 3.8))
    ax.text(2.5, 4.08, r"$u=r-K\tilde{x}$", fontsize=9.5, color="#333333")
    _pbox(ax, 3.6, 3.05, 5.9, 4.75, "被控对象\n$\\dot{x}=Ax+Bu$\n$y=Cx$", color=PRIMARY, fc="#EAF2F8", fs=10)
    _parrow(ax, (5.9, 3.8), (6.9, 3.8))
    ax.text(7.0, 3.8, "$y$", fontsize=11, va="center")
    # y 分支到观测器
    ax.plot([6.45, 6.45], [3.8, 1.4], color="#333333", lw=1.2)
    _parrow(ax, (6.45, 1.4), (5.9, 1.4))
    ax.text(6.55, 2.5, "$y$", fontsize=10)
    # u 分支到观测器
    ax.plot([2.6, 2.6], [3.8, 1.4], color="#333333", lw=1.2)
    _parrow(ax, (2.6, 1.4), (3.58, 1.4))
    ax.text(2.7, 2.4, "$u$", fontsize=10)
    _pbox(ax, 3.6, 0.5, 5.9, 2.25, "观测器\n$\\dot{\\tilde{x}}=A\\tilde{x}+Bu$\n$\\quad +L(y-C\\tilde{x})$",
          color=SECONDARY, fc="#FFF7F2", fs=9.5)
    # K 反馈路径
    _pbox(ax, 0.95, 2.3, 1.45, 2.9, "$K$", color=GREEN, fs=10)
    _parrow(ax, (1.2, 2.9), (1.2, 3.52), color=GREEN, lw=1.2)
    ax.text(1.32, 3.2, "$-$", fontsize=11, color=SECONDARY)
    # x_tilde 从观测器底部到 K
    ax.plot([4.3, 4.3], [0.5, 0.15], color=GREEN, lw=1.2)
    ax.plot([4.3, 1.2], [0.15, 0.15], color=GREEN, lw=1.2)
    _parrow(ax, (1.2, 0.15), (1.2, 2.29), color=GREEN, lw=1.2)
    ax.text(2.7, 0.28, r"$\tilde{x}$", fontsize=10, color=GREEN)
    ax.text(4.75, 5.0, r"对象极点：$A-BK$ 的特征值", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(4.75, 2.62, r"观测器极点：$A-LC$ 的特征值", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(9.2, 2.3, "分离原理：\n先配 $A-BK$ 的极点，\n再单独配 $A-LC$ 的极点，\n合起来仍稳定",
            ha="center", va="center", fontsize=9.5, color="#2E7D32",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    fig.suptitle("状态观测器结构：复制对象模型 + 输出误差校正；与状态反馈组合后两组极点独立", fontsize=11)
    return save(fig, "5.31", "observer-structure", output_dir)


def _observer_convergence(output_dir: Path | None = None) -> Path:
    """真实状态与观测状态收敛：A-BK 极点 -2、-3，L=[12,6] 使 A-LC 极点 -8、-9。"""
    A = np.array([[0.0, 1.0], [-6.0, -5.0]])
    B = np.array([0.0, 1.0])
    C = np.array([1.0, 0.0])
    L = np.array([12.0, 6.0])
    dt = 0.002
    t_end = 2.0
    n = int(t_end / dt)
    ts = np.linspace(0, t_end, n + 1)

    def sim(obs_gain):
        xs = np.zeros((n + 1, 2))
        xh = np.zeros((n + 1, 2))
        x = np.array([2.0, -1.0])
        xhat = np.array([0.0, 0.0])
        xs[0], xh[0] = x, xhat

        def f(xv, xhv):
            y = C @ xv
            xdot = A @ xv
            xhdot = A @ xhv + B * 0.0 + obs_gain * (y - C @ xhv)
            return xdot, xhdot

        for i in range(n):
            k1x, k1h = f(x, xhat)
            k2x, k2h = f(x + dt / 2 * k1x, xhat + dt / 2 * k1h)
            k3x, k3h = f(x + dt / 2 * k2x, xhat + dt / 2 * k2h)
            k4x, k4h = f(x + dt * k3x, xhat + dt * k3h)
            x = x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
            xhat = xhat + dt / 6 * (k1h + 2 * k2h + 2 * k3h + k4h)
            xs[i + 1], xh[i + 1] = x, xhat
        return xs, xh

    xs, xh = sim(L)
    xs0, xh0 = sim(np.zeros(2))
    err_fast = np.linalg.norm(xs - xh, axis=1)
    err_slow = np.linalg.norm(xs0 - xh0, axis=1)

    fig, axes = panel_grid(2, width=4.8, height=3.7)
    ax = axes[0]
    ax.plot(ts, xs[:, 0], color=PRIMARY, lw=2.0, label="真实 $x_1$")
    ax.plot(ts, xh[:, 0], color=PRIMARY, lw=1.7, ls="--", label=r"估计 $\tilde{x}_1$")
    ax.plot(ts, xs[:, 1], color=SECONDARY, lw=2.0, label="真实 $x_2$")
    ax.plot(ts, xh[:, 1], color=SECONDARY, lw=1.7, ls="--", label=r"估计 $\tilde{x}_2$")
    ax.text(0.04, -1.72, r"初值：$x(0)=(2,-1)$，$\tilde{x}(0)=(0,0)$", fontsize=8.5, color="#333333",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.85, 2.8)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("状态值")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.5, ncol=2)
    ax.set_title("真实状态 vs 估计状态", fontsize=10)

    ax = axes[1]
    ax.semilogy(ts, err_fast, color=GREEN, lw=2.0, label=r"有校正 $L=[12\ 6]^{\mathsf{T}}$：极点 $-8$、$-9$")
    ax.semilogy(ts, err_slow, color=GREY, lw=1.8, ls="--", label="不校正 $L=0$：极点 $-2$、$-3$")
    idx = int(1.0 / dt)
    ax.plot([ts[idx]], [err_fast[idx]], "o", color=GREEN, ms=5)
    ax.annotate("1 s：误差约 0.03", xy=(ts[idx], err_fast[idx]), xytext=(1.12, 0.11),
                fontsize=8.8, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: "%g" % v))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlim(0, 2)
    ax.set_ylim(5e-4, 5)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel(r"误差范数 $|\tilde{e}|$（对数刻度）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("观测误差衰减：L 决定快慢", fontsize=10)
    fig.suptitle("观测器收敛：真实与估计从不同初值出发，误差按 $A-LC$ 的特征值衰减", fontsize=11)
    return save(fig, "5.31", "observer-convergence", output_dir)


def _kalman_loop(output_dir: Path | None = None) -> Path:
    """卡尔曼滤波：预测-更新循环流程图。"""
    nodes = [
        ("start", "初值：x_est(0)、P(0)", {"shape": "box", "style": "rounded,filled",
                                            "fillcolor": "#FFF4E0", "color": ORANGE}),
        ("pred", "预测（时间更新）\\nx_pred = A x_est + B u\\nP_pred = A P_est A^T + Q\\n"
                 "Q：过程噪声协方差（模型有多不准）", None),
        ("gain", "计算卡尔曼增益\\nK = P_pred C^T (C P_pred C^T + R)^(-1)\\n"
                 "R：测量噪声协方差（传感器有多不准）", None),
        ("upd", "更新（测量更新）\\nx_est = x_pred + K (y - C x_pred)\\n"
                "P_est = (I - K C) P_pred", None),
        ("out", "输出当前估计 x_est\\n作为下一拍的初值", {"shape": "box", "style": "rounded,filled",
                                                          "fillcolor": "#E8F5EE", "color": GREEN}),
    ]
    edges = [
        ("start", "pred"),
        ("pred", "gain"),
        ("gain", "upd"),
        ("upd", "out"),
        ("out", "pred", "下一拍：用 x_est、P_est 重新预测", {"style": "dashed", "constraint": "false"}),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="TB",
        graph_attrs={"ranksep": "0.34", "nodesep": "0.3",
                     "label": "卡尔曼滤波：预测、算增益、用测量更新，循环往复",
                     "labelloc": "t", "fontsize": "13"},
    )
    return save_dot(dot, "5.31", "kalman-loop", output_dir)


def _design_flow(output_dir: Path | None = None) -> Path:
    """单变量极点配置设计流程（附本章算例数值）。"""
    nodes = flow_nodes(
        [
            ("s1", "1) 由时域指标定期望极点\\n例：取 -2、-3", "start"),
            ("s2", "2) 写闭环特征多项式（含未知 K）\\n"
                   "det(sI-(A-BK)) = s^2+(k_2-1)s+(k_1-2)", "box"),
            ("s3", "3) 与期望多项式逐项相等\\n"
                   "(s+2)(s+3)=s^2+5s+6，得 k_1=8、k_2=6", "box"),
            ("d4", "闭环直流增益为 1？", "decision"),
            ("s5", "4) 加前置增益 N\\n使直流增益为 1（本例 N=6）", "box"),
            ("s6", "完成：K=[8 6]、极点 -2、-3\\n闭环阶跃稳态到 1", "end"),
        ]
    )
    edges = [
        ("s1", "s2"),
        ("s2", "s3"),
        ("s3", "d4"),
        ("d4", "s6", "是"),
        ("d4", "s5", "否"),
        ("s5", "s6"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="TB",
        graph_attrs={"ranksep": "0.32", "nodesep": "0.28"},
    )
    return save_dot(dot, "5.31", "design-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _block_diagram(output_dir),
        _reachability(output_dir),
        _state_choice(output_dir),
        _transfer_from_state(output_dir),
        _state_trajectory(output_dir),
        _pole_placement_matrix(output_dir),
        _pole_placement_step(output_dir),
        _observer_structure(output_dir),
        _observer_convergence(output_dir),
        _kalman_loop(output_dir),
        _design_flow(output_dir),
    ]
