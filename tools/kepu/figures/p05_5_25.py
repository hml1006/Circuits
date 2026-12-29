"""5.25 控制系统数学模型：反馈方框图与等效单框。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["5.25"]


def build(output_dir: Path | None = None) -> list[Path]:
    dot_source = """
digraph feedback {
  rankdir=LR;
  graph [label="反馈方框图：前向 G(s)、反馈 H(s)，闭环 Φ(s)=G/(1+GH)", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=13, margin="0.14,0.08"];
  edge [fontsize=11];

  R [label="R(s)"];
  S [shape=circle, label="+", width=0.42, fixedsize=true];
  G [label="G(s)"];
  Y [label="Y(s)"];
  H [label="H(s)"];

  R -> S;
  S -> G [label="E(s)"];
  G -> Y;
  Y -> H;
  H -> S [label="−", constraint=false];

  EQ [shape=note, style="filled", fillcolor="#EAF2F8", label="等效单框\\nΦ(s)=G/(1+GH)"];
  G -> EQ [style=dashed, arrowhead=none, constraint=false];
}
"""
    return [
        save_dot(dot_source, "5.25", "feedback-block", output_dir),
        _rc_rlc_transfer(output_dir),
        _typical_links(output_dir),
        _block_move_rules(output_dir),
        _controllable_canonical(output_dir),
        _mason_dual_loop(output_dir),
        _modeling_flow(output_dir),
        _rc_example_pole(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.25）：电路建模、典型环节、框图化简、能控标准型、梅森公式
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402

from common import ACCENT, PRIMARY, SECONDARY, setup_matplotlib  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    circuit,
    matrix,
    panel_grid,
    save,
)


def _rc_rlc_transfer(output_dir: Path | None = None) -> Path:
    """由电路到传递函数：RC 低通与 RLC 串联（受控源驱动）的电路与阶跃响应。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(4, ncols=2, width=4.6, height=3.0)

    def rc(d):
        d += elm.SourceV().up().label("$u$")
        d += elm.Line().right().length(0.5)
        d += elm.Resistor().right().label("$R$")
        d += elm.Dot()
        d += elm.Line().right().length(0.6)
        d += elm.Dot()
        d += elm.Line().down().length(0.4)
        d += elm.Capacitor().down().label("$C$", loc="bottom")
        d += elm.Line().down().length(0.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])
        d += elm.Label().at((d.elements[6].absanchors["center"][0] + 0.5, 1.45)).label("$y$", fontsize=12)

    circuit(axes[0], rc)
    axes[0].set_title("RC 低通：R 串联、C 输出", fontsize=10)

    def rlc(d):
        d += elm.SourceV().up().label("$u$")
        d += elm.Line().right().length(0.4)
        d += elm.Resistor().right().label("$R$")
        d += elm.Inductor().right().label("$L$")
        d += elm.Line().right().length(0.4)
        d += elm.Dot()
        d += elm.Line().down().length(0.4)
        d += elm.Capacitor().down().label("$C$", loc="bottom")
        d += elm.Line().down().length(0.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])
        d += elm.Label().at((d.elements[6].absanchors["center"][0] + 0.5, 1.45)).label("$y$", fontsize=12)

    circuit(axes[1], rlc)
    axes[1].set_title("RLC 串联：受控源 u 驱动、电容压 y 输出", fontsize=10)

    # (c) 一阶阶跃响应：t=T 到 63.2%
    t = np.linspace(0, 5, 500)
    ax = axes[2]
    ax.plot(t, 1 - np.exp(-t), color=PRIMARY, lw=2.0)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.axvline(1, color=GREY, ls=":", lw=0.9)
    ax.plot([1], [0.632], "o", color=SECONDARY, ms=5)
    ax.annotate("t=T：63.2%", xy=(1, 0.632), xytext=(8, -20), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel("时间（以 T 计）")
    ax.set_ylabel("输出 y")
    ax.set_title("一阶阶跃：单调逼近，无超调", fontsize=10)
    ax.grid(True, ls="--")
    ax.text(2.55, 0.2, "$G(s)=\\frac{1}{Ts+1}$", fontsize=10.5, color=PRIMARY)

    # (d) 二阶欠阻尼阶跃响应（zeta=0.3）
    zeta, wn = 0.3, 1.0
    wd = wn * np.sqrt(1 - zeta ** 2)
    beta = np.arccos(zeta)
    t2 = np.linspace(0, 12, 1000)
    y2 = 1 - np.exp(-zeta * wn * t2) / np.sqrt(1 - zeta ** 2) * np.sin(wd * t2 + beta)
    tp = np.pi / wd
    mp = np.exp(-np.pi * zeta / np.sqrt(1 - zeta ** 2))
    ax = axes[3]
    ax.plot(t2, y2, color=PRIMARY, lw=2.0)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.plot([tp], [1 + mp], "o", color=SECONDARY, ms=5)
    ax.annotate("峰值超调 37%", xy=(tp, 1 + mp), xytext=(10, 4), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.68)
    ax.set_xlabel("时间（以 $1/\\omega_n$ 计）")
    ax.set_ylabel("输出 y")
    ax.set_title("二阶欠阻尼（$\\zeta=0.3$）：振荡后收敛", fontsize=10)
    ax.grid(True, ls="--")
    ax.text(4.4, 0.3, "$G(s)=\\frac{\\omega_n^2}{s^2+2\\zeta\\omega_n s+\\omega_n^2}$",
            fontsize=9.5, color=PRIMARY)
    return save(fig, "5.25", "rc-rlc-transfer", output_dir)


def _typical_links(output_dir: Path | None = None) -> Path:
    """六个典型环节对阶跃输入的输出波形。"""
    fig, axes = panel_grid(6, ncols=3, width=4.2, height=2.8)
    t = np.linspace(0, 3, 500)

    # 1 比例
    ax = axes[0]
    ax.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.2, label="输入（阶跃）")
    ax.plot(t, 1.5 * np.ones_like(t), color=PRIMARY, lw=2.0, label="输出 y")
    ax.text(0.55, 1.68, "K=1.5：只放大，不变形", fontsize=9, color=PRIMARY)
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 2.0)
    ax.set_title("比例 $K$：阶跃仍是阶跃", fontsize=10)

    # 2 积分
    ax = axes[1]
    ax.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.2, label="输入（阶跃）")
    ax.plot(t, t, color=PRIMARY, lw=2.0, label="输出 y")
    ax.text(0.4, 2.75, "斜率 = K = 1", fontsize=9, color=PRIMARY)
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3.3)
    ax.set_title("积分 $K/s$：阶跃变斜坡", fontsize=10)

    # 3 微分
    ax = axes[2]
    ax.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.2, label="输入（阶跃）")
    ax.annotate("", xy=(0, 1.55), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.2))
    ax.plot([0], [0], "o", color=PRIMARY, ms=5)
    ax.text(0.18, 1.28, "冲激 $K\\delta(t)$：只在 t=0 一下", fontsize=9, color=PRIMARY)
    ax.text(0.18, 0.55, "理想微分；工程上用\n带惯性的近似", fontsize=8.5, color="#555555")
    ax.set_xlim(-0.3, 3)
    ax.set_ylim(0, 1.85)
    ax.set_title("微分 $Ks$：阶跃的导数是冲激", fontsize=10)

    # 4 惯性
    ax = axes[3]
    T = 1.0
    ax.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.2, label="输入（阶跃）")
    ax.plot(t, 1 - np.exp(-t / T), color=PRIMARY, lw=2.0, label="输出 y")
    ax.axvline(T, color=GREY, ls=":", lw=0.9)
    ax.plot([T], [0.632], "o", color=SECONDARY, ms=5)
    ax.annotate("t=T：63.2%", xy=(T, 0.632), xytext=(8, -18), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.2)
    ax.set_title("惯性 $K/(Ts+1)$：指数逼近", fontsize=10)

    # 5 振荡
    ax = axes[4]
    zeta, wn = 0.3, 1.0
    wd = wn * np.sqrt(1 - zeta ** 2)
    beta = np.arccos(zeta)
    t5 = np.linspace(0, 12, 800)
    y5 = 1 - np.exp(-zeta * wn * t5) / np.sqrt(1 - zeta ** 2) * np.sin(wd * t5 + beta)
    ax.plot(t5, y5, color=PRIMARY, lw=2.0, label="输出 y")
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.annotate("峰值超调 37%", xy=(np.pi / wd, 1.37), xytext=(14, -6), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.68)
    ax.set_title("振荡（二阶，$\\zeta=0.3$）：摆后收敛", fontsize=10)

    # 6 纯迟延
    ax = axes[5]
    ax.plot(t, np.ones_like(t), ls="--", color=GREY, lw=1.2, label="输入（阶跃）")
    ax.plot([0, 1, 1, 3], [0, 0, 1, 1], color=PRIMARY, lw=2.0, label="输出 y")
    ax.annotate("", xy=(0.08, 0.45), xytext=(0.92, 0.45),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(0.5, 0.55, "迟延 $\\tau$", ha="center", fontsize=9, color=SECONDARY)
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.08, 1.3)
    ax.set_title("纯迟延 $e^{-\\tau s}$：波形照抄，晚 $\\tau$", fontsize=10)

    for ax in axes:
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("幅值")
        ax.grid(True, ls="--")
        ax.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "5.25", "typical-links", output_dir)


def _block_move_rules(output_dir: Path | None = None) -> Path:
    """化简规则：引出点/求和点前移后移四组对比 + 双环框图化简为单框。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

    fig = plt.figure(figsize=(12.6, 9.8))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 1.18], hspace=0.38, wspace=0.14)

    def blk(ax, x0, y0, w, h, text, color=PRIMARY, fs=9.5):
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor="#EAF2F8", edgecolor=color, lw=1.3))
        ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    def arrow(ax, x0, y0, x1, y1, color="#333333", lw=1.2, ls="-"):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                     color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0))

    def seg(ax, pts, color="#333333", lw=1.2):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=lw)

    def summ(ax, x, y, r=0.25):
        ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#333333", lw=1.2))
        ax.text(x, y, "+", ha="center", va="center", fontsize=10)

    def panel(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5)
        ax.axis("off")
        ax.set_title(title, fontsize=10)

    # (a) 引出点前移：框前 -> 框后，支路补乘 1/G
    ax = fig.add_subplot(gs[0, 0])
    panel(ax, "引出点前移（框前移到框后）：支路补乘 $1/G$")
    ax.text(0.2, 4.55, "移动前", fontsize=9, color="#777777")
    arrow(ax, 0.3, 3.0, 1.05, 3.0)
    ax.text(0.42, 3.22, "$X$", fontsize=10)
    blk(ax, 1.05, 2.6, 1.15, 0.8, "$G$")
    seg(ax, [(2.2, 3.0), (3.0, 3.0)])
    ax.plot([3.0], [3.0], "o", color="#333333", ms=4)
    arrow(ax, 3.0, 3.0, 4.3, 3.0)
    ax.text(3.4, 3.22, "$Y=GX$", fontsize=9.5)
    seg(ax, [(3.0, 3.0), (3.0, 1.2)])
    arrow(ax, 3.0, 1.2, 4.2, 1.2)
    ax.text(3.2, 0.72, "引出 $X$", fontsize=9)
    ax.text(5.6, 4.55, "移动后", fontsize=9, color="#777777")
    arrow(ax, 5.6, 3.0, 6.1, 3.0)
    ax.text(5.65, 3.22, "$X$", fontsize=10)
    ax.plot([5.95], [3.0], "o", color="#333333", ms=4)
    arrow(ax, 5.95, 3.0, 6.35, 3.0)
    blk(ax, 6.35, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 7.5, 3.0, 9.6, 3.0)
    ax.text(8.55, 3.22, "$Y=GX$", fontsize=9.5)
    seg(ax, [(5.95, 3.0), (5.95, 1.2)])
    arrow(ax, 5.95, 1.2, 6.25, 1.2)
    blk(ax, 6.25, 0.85, 0.9, 0.7, "$1/G$", fs=9)
    arrow(ax, 7.15, 1.2, 8.7, 1.2)
    ax.text(6.15, 0.45, "引出 $Y/G=X$", fontsize=9)
    ax.text(4.9, 2.5, r"$\to$", fontsize=18, ha="center", va="center")

    # (b) 引出点后移：框后 -> 框前，支路补乘 G
    ax = fig.add_subplot(gs[0, 1])
    panel(ax, "引出点后移（框后移到框前）：支路补乘 $G$")
    ax.text(0.2, 4.55, "移动前", fontsize=9, color="#777777")
    arrow(ax, 0.3, 3.0, 1.05, 3.0)
    ax.text(0.42, 3.22, "$X$", fontsize=10)
    blk(ax, 1.05, 2.6, 1.15, 0.8, "$G$")
    seg(ax, [(2.2, 3.0), (3.0, 3.0)])
    ax.plot([3.0], [3.0], "o", color="#333333", ms=4)
    arrow(ax, 3.0, 3.0, 4.3, 3.0)
    ax.text(3.4, 3.22, "$Y=GX$", fontsize=9.5)
    seg(ax, [(3.0, 3.0), (3.0, 1.2)])
    arrow(ax, 3.0, 1.2, 4.2, 1.2)
    ax.text(3.2, 0.72, "引出 $Y$", fontsize=9)
    ax.text(5.6, 4.55, "移动后", fontsize=9, color="#777777")
    arrow(ax, 5.6, 3.0, 6.1, 3.0)
    ax.text(5.65, 3.22, "$X$", fontsize=10)
    ax.plot([5.95], [3.0], "o", color="#333333", ms=4)
    arrow(ax, 5.95, 3.0, 6.35, 3.0)
    blk(ax, 6.35, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 7.5, 3.0, 9.6, 3.0)
    ax.text(8.55, 3.22, "$Y=GX$", fontsize=9.5)
    seg(ax, [(5.95, 3.0), (5.95, 1.2)])
    arrow(ax, 5.95, 1.2, 6.25, 1.2)
    blk(ax, 6.25, 0.85, 0.8, 0.7, "$G$", fs=9)
    arrow(ax, 7.05, 1.2, 8.7, 1.2)
    ax.text(6.15, 0.45, "引出 $GX=Y$", fontsize=9)
    ax.text(4.9, 2.5, r"$\to$", fontsize=18, ha="center", va="center")

    # (c) 求和点前移：框前 -> 框后，附加信号乘 G
    ax = fig.add_subplot(gs[1, 0])
    panel(ax, "求和点前移（框前移到框后）：附加信号乘 $G$")
    ax.text(0.2, 4.55, "移动前", fontsize=9, color="#777777")
    arrow(ax, 0.3, 3.0, 0.85, 3.0)
    ax.text(0.4, 3.22, "$X$", fontsize=10)
    summ(ax, 1.1, 3.0)
    arrow(ax, 1.35, 3.0, 1.7, 3.0)
    blk(ax, 1.7, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 2.85, 3.0, 4.3, 3.0)
    ax.text(2.95, 3.22, "$Y=G(X+Z)$", fontsize=9)
    arrow(ax, 1.1, 1.25, 1.1, 2.72)
    ax.text(1.22, 1.35, "$Z$", fontsize=10)
    ax.text(5.6, 4.55, "移动后", fontsize=9, color="#777777")
    arrow(ax, 5.6, 3.0, 5.9, 3.0)
    ax.text(5.62, 3.22, "$X$", fontsize=10)
    blk(ax, 5.9, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 7.05, 3.0, 7.45, 3.0)
    summ(ax, 7.7, 3.0)
    arrow(ax, 7.95, 3.0, 9.65, 3.0)
    ax.text(8.0, 3.22, "$Y=GX+GZ$", fontsize=9)
    arrow(ax, 7.7, 0.35, 7.7, 1.25)
    blk(ax, 7.3, 1.25, 0.8, 0.7, "$G$", fs=9)
    arrow(ax, 7.7, 1.95, 7.7, 2.72)
    ax.text(7.85, 0.45, "$Z$", fontsize=10)
    ax.text(4.9, 2.5, r"$\to$", fontsize=18, ha="center", va="center")

    # (d) 求和点后移：框后 -> 框前，附加信号乘 1/G
    ax = fig.add_subplot(gs[1, 1])
    panel(ax, "求和点后移（框后移到框前）：附加信号乘 $1/G$")
    ax.text(0.2, 4.55, "移动前", fontsize=9, color="#777777")
    arrow(ax, 0.3, 3.0, 0.65, 3.0)
    ax.text(0.4, 3.22, "$X$", fontsize=10)
    blk(ax, 0.65, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 1.8, 3.0, 2.2, 3.0)
    summ(ax, 2.45, 3.0)
    arrow(ax, 2.7, 3.0, 4.3, 3.0)
    ax.text(2.8, 3.22, "$Y=GX+Z$", fontsize=9.5)
    arrow(ax, 2.45, 1.25, 2.45, 2.72)
    ax.text(2.57, 1.35, "$Z$", fontsize=10)
    ax.text(5.6, 4.55, "移动后", fontsize=9, color="#777777")
    arrow(ax, 5.6, 3.0, 5.9, 3.0)
    ax.text(5.62, 3.22, "$X$", fontsize=10)
    summ(ax, 6.15, 3.0)
    arrow(ax, 6.4, 3.0, 6.75, 3.0)
    blk(ax, 6.75, 2.6, 1.15, 0.8, "$G$")
    arrow(ax, 7.9, 3.0, 9.65, 3.0)
    ax.text(8.0, 3.22, "$Y=GX+Z$", fontsize=9.5)
    arrow(ax, 6.15, 0.35, 6.15, 1.25)
    blk(ax, 5.75, 1.25, 0.8, 0.7, "$1/G$", fs=8.5)
    arrow(ax, 6.15, 1.95, 6.15, 2.72)
    ax.text(6.3, 0.45, "$Z$", fontsize=10)
    ax.text(4.9, 2.5, r"$\to$", fontsize=18, ha="center", va="center")

    # (e) 双环框图化简为单框
    ax = fig.add_subplot(gs[2, :])
    ax.set_xlim(0, 15.6)
    ax.set_ylim(-0.9, 4.6)
    ax.axis("off")
    ax.set_title("例：双环框图化简为单框（先内环，再串联，最后外环）", fontsize=10)

    # 原图
    ax.text(0.05, 3.35, "$R$", fontsize=10)
    arrow(ax, 0.3, 3.1, 0.85, 3.1)
    summ(ax, 1.05, 3.1, r=0.2)
    arrow(ax, 1.25, 3.1, 1.55, 3.1)
    blk(ax, 1.55, 2.75, 0.8, 0.7, "$G_1$", fs=9)
    arrow(ax, 2.35, 3.1, 2.55, 3.1)
    summ(ax, 2.75, 3.1, r=0.2)
    arrow(ax, 2.95, 3.1, 3.2, 3.1)
    blk(ax, 3.2, 2.75, 0.8, 0.7, "$G_2$", fs=9)
    arrow(ax, 4.0, 3.1, 4.85, 3.1)
    ax.text(4.9, 3.3, "$Y$", fontsize=10)
    # 内环 H1
    ax.plot([4.25], [3.1], "o", color="#333333", ms=4)
    seg(ax, [(4.25, 3.1), (4.25, 1.8), (3.85, 1.8)])
    blk(ax, 3.05, 1.55, 0.8, 0.55, "$H_1$", color=SECONDARY, fs=9)
    arrow(ax, 3.05, 1.8, 2.75, 1.8)
    arrow(ax, 2.75, 1.8, 2.75, 2.88)
    ax.text(2.85, 2.4, "$-$", fontsize=11, color=SECONDARY)
    # 外环 H2
    ax.plot([4.55], [3.1], "o", color="#333333", ms=4)
    seg(ax, [(4.55, 3.1), (4.55, 0.55), (2.75, 0.55)])
    blk(ax, 1.95, 0.3, 0.8, 0.55, "$H_2$", color=SECONDARY, fs=9)
    arrow(ax, 1.95, 0.55, 1.05, 0.55)
    arrow(ax, 1.05, 0.55, 1.05, 2.88)
    ax.text(1.15, 1.95, "$-$", fontsize=11, color=SECONDARY)
    ax.text(2.5, -0.55, "(a) 原图：内环 $G_2,H_1$，外环 $H_2$", ha="center", fontsize=9, color="#333333")

    ax.text(5.25, 3.0, r"$\to$", fontsize=16, ha="center", va="center")

    # 内环化简后
    ax.text(5.55, 3.35, "$R$", fontsize=10)
    arrow(ax, 5.8, 3.1, 6.3, 3.1)
    summ(ax, 6.5, 3.1, r=0.2)
    arrow(ax, 6.7, 3.1, 7.0, 3.1)
    blk(ax, 7.0, 2.75, 0.8, 0.7, "$G_1$", fs=9)
    arrow(ax, 7.8, 3.1, 8.1, 3.1)
    blk(ax, 8.1, 2.55, 1.2, 1.1, "$\\frac{G_2}{1+G_2H_1}$", fs=9.5)
    arrow(ax, 9.3, 3.1, 9.95, 3.1)
    ax.text(10.0, 3.3, "$Y$", fontsize=10)
    ax.plot([9.62], [3.1], "o", color="#333333", ms=4)
    seg(ax, [(9.62, 3.1), (9.62, 0.9), (8.75, 0.9)])
    blk(ax, 7.95, 0.65, 0.8, 0.55, "$H_2$", color=SECONDARY, fs=9)
    arrow(ax, 7.95, 0.9, 6.5, 0.9)
    arrow(ax, 6.5, 0.9, 6.5, 2.88)
    ax.text(6.6, 1.95, "$-$", fontsize=11, color=SECONDARY)
    ax.text(7.9, -0.55, "(b) 内环化成 $G_2/(1+G_2H_1)$，与 $G_1$ 串联", ha="center", fontsize=9, color="#333333")

    ax.text(10.45, 3.0, r"$\to$", fontsize=16, ha="center", va="center")

    # 单框
    ax.text(10.8, 3.35, "$R$", fontsize=10)
    arrow(ax, 11.05, 3.1, 11.45, 3.1)
    blk(ax, 11.45, 2.5, 2.75, 1.2, "$\\frac{G_1G_2}{1+G_2H_1+G_1G_2H_2}$", fs=10.5)
    arrow(ax, 14.2, 3.1, 14.95, 3.1)
    ax.text(15.0, 3.3, "$Y$", fontsize=10)
    ax.text(12.8, -0.55, "(c) 外环再合并成单框 $\\Phi(s)$", ha="center", fontsize=9, color="#333333")
    ax.text(12.8, 1.55, "验算：取 $G_1=2$，$G_2=\\frac{1}{s+1}$，$H_1=H_2=1$\n得 $\\Phi(s)=\\frac{2}{s+4}$",
            ha="center", fontsize=9, color="#555555")
    return save(fig, "5.25", "block-move-rules", output_dir)


def _controllable_canonical(output_dir: Path | None = None) -> Path:
    """能控标准型：积分器链框图与 A、B、C 矩阵逐格对应。"""
    fig, (ax, axm) = panel_grid(2, width=5.9, height=4.4, width_ratios=[1.75, 1.0])
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

    def blk(x0, y0, w, h, text, color=PRIMARY, fs=10):
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor="#EAF2F8", edgecolor=color, lw=1.3))
        ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    def arrow(x0, y0, x1, y1, color="#333333", lw=1.3):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                     color=color, lw=lw, shrinkA=0, shrinkB=0))

    def seg(pts, color="#333333", lw=1.3):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=lw)

    def summ(x, y, r=0.28):
        ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#333333", lw=1.3))
        ax.text(x, y, "+", ha="center", va="center", fontsize=11)

    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("能控标准型框图：输入 u 经求和点、积分器链得到 x2、x1", fontsize=10)

    # 主链
    summ(1.6, 4.3)
    arrow(1.6, 6.4, 1.6, 4.6)
    ax.text(1.75, 6.35, "$u$", fontsize=11)
    arrow(1.88, 4.3, 2.4, 4.3)
    blk(2.4, 3.9, 1.1, 0.8, "$1/s$")
    arrow(3.5, 4.3, 4.9, 4.3)
    blk(4.9, 3.9, 1.1, 0.8, "$1/s$")
    seg([(6.0, 4.3), (7.1, 4.3)])
    ax.text(4.15, 4.72, "$x_2$", fontsize=11, color=PRIMARY)
    ax.text(6.45, 4.72, "$x_1$", fontsize=11, color=PRIMARY)

    # 反馈 -a1、-a0
    ax.plot([3.9], [4.3], "o", color=ORANGE, ms=4)
    seg([(3.9, 4.3), (3.9, 1.8), (1.6, 1.8), (1.6, 4.02)], color=ORANGE)
    arrow(1.6, 1.8, 1.6, 4.02, color=ORANGE)
    blk(2.45, 1.55, 0.85, 0.5, "$-a_1$", color=ORANGE, fs=9.5)
    ax.plot([6.35], [4.3], "o", color=ORANGE, ms=4)
    seg([(6.35, 4.3), (6.35, 0.55), (0.45, 0.55), (0.45, 4.3), (1.32, 4.3)], color=ORANGE)
    arrow(0.45, 4.3, 1.32, 4.3, color=ORANGE)
    blk(2.75, 0.3, 0.85, 0.5, "$-a_0$", color=ORANGE, fs=9.5)

    # 输出 y = b0 x1 + b1 x2
    summ(8.3, 4.3)
    arrow(8.58, 4.3, 9.5, 4.3)
    ax.text(9.55, 4.3, "$y$", fontsize=11)
    ax.plot([4.6], [4.3], "o", color=SKY, ms=4)
    seg([(4.6, 4.3), (4.6, 6.0), (8.3, 6.0)], color=SKY)
    arrow(8.3, 6.0, 8.3, 4.58, color=SKY)
    blk(5.7, 5.75, 0.8, 0.5, "$b_1$", color=SKY, fs=9.5)
    ax.plot([6.8], [4.3], "o", color=PURPLE, ms=4)
    seg([(6.8, 4.3), (6.8, 3.0), (8.3, 3.0)], color=PURPLE)
    arrow(8.3, 3.0, 8.3, 4.02, color=PURPLE)
    blk(7.25, 2.75, 0.8, 0.5, "$b_0$", color=PURPLE, fs=9.5)

    # 右：矩阵与对应关系
    axm.set_xlim(0, 10)
    axm.set_ylim(0, 7.2)
    axm.axis("off")
    axm.set_title("矩阵元素与框图的对应", fontsize=10)
    axm.text(0.2, 6.45, "$\\dot{x}=Ax+Bu,\\quad y=Cx+Du$", fontsize=10.5)
    axm.text(0.25, 5.2, "$A=$", fontsize=11)
    matrix(axm, (2.35, 4.9), [["$0$", "$1$"], ["$-a_0$", "$-a_1$"]], fontsize=10.5,
           col_w=0.95, row_h=0.72, cell_colors=[["#333333", PRIMARY], [ORANGE, ORANGE]])
    axm.text(3.9, 5.2, "$B=$", fontsize=11)
    matrix(axm, (4.95, 4.9), [["$0$"], ["$1$"]], fontsize=10.5,
           col_w=0.75, row_h=0.72, cell_colors=[["#333333"], [GREEN]])
    axm.text(5.72, 5.2, "$C=$", fontsize=11)
    matrix(axm, (7.4, 4.9), [["$b_0$", "$b_1$"]], fontsize=10.5,
           col_w=0.85, row_h=0.72, cell_colors=[[PURPLE, SKY]])
    axm.text(0.25, 3.55, "$D=0$（无直通）", fontsize=9.5, color="#333333")
    legend = [
        ("蓝色 $1$：$x_1$ 的导数来自 $x_2$（积分器串联）", PRIMARY),
        ("橙色 $-a_0,-a_1$：两条反馈，落在 $A$ 第 2 行", ORANGE),
        ("绿色 $1$：输入 $u$ 只推动 $\\dot{x}_2$，对应 $B$", GREEN),
        ("紫色/天蓝 $b_0,b_1$：从 $x_1,x_2$ 抽头相加，对应 $C$", PURPLE),
    ]
    for i, (txt, c) in enumerate(legend):
        y = 2.75 - i * 0.62
        axm.text(0.25, y, "■", fontsize=9, color=c, va="center")
        axm.text(0.62, y, txt, fontsize=8.3, color="#333333", va="center")
    axm.text(0.25, 0.35, "$G(s)=C(sI-A)^{-1}B+D$", fontsize=10)
    return save(fig, "5.25", "controllable-canonical", output_dir)


def _mason_dual_loop(output_dir: Path | None = None) -> Path:
    """梅森公式：含互不接触环的信号流图与逐步求 Delta、Delta_k。"""
    fig, (ax, axt) = panel_grid(2, width=6.0, height=4.8, width_ratios=[1.5, 1.0])
    from matplotlib.patches import Circle, FancyArrowPatch

    ax.set_xlim(-0.7, 10.1)
    ax.set_ylim(0.5, 5.7)
    ax.axis("off")
    ax.set_title("信号流图：两条前向通路、三个环路", fontsize=10)

    xs = [0.4, 2.0, 3.6, 5.2, 6.8, 8.4]
    y0 = 3.0
    for i, x in enumerate(xs):
        ax.add_patch(Circle((x, y0), 0.26, facecolor="white", edgecolor="#333333", lw=1.2))
        ax.text(x, y0, str(i + 1), ha="center", va="center", fontsize=9.5)
    ax.annotate("", xy=(xs[0] - 0.26, y0), xytext=(-0.55, y0),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.2))
    ax.text(-0.6, y0 + 0.2, "$R$", fontsize=10)
    ax.annotate("", xy=(xs[5] + 0.55, y0), xytext=(xs[5] + 0.26, y0),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.2))
    ax.text(xs[5] + 0.62, y0 + 0.2, "$Y$", fontsize=10)

    def edge(x0, x1, rad, color="#333333", lw=1.4):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y0), arrowstyle="-|>", mutation_scale=11,
                                     color=color, lw=lw, shrinkA=12, shrinkB=12,
                                     connectionstyle="arc3,rad=%.2f" % rad))

    edge(xs[0], xs[1], 0.0)
    edge(xs[1], xs[2], 0.0)
    edge(xs[2], xs[3], 0.0)
    edge(xs[3], xs[4], 0.0)
    edge(xs[4], xs[5], 0.0)
    edge(xs[0], xs[5], -0.28, color=GREEN, lw=1.6)  # P2: G4 前向通路
    edge(xs[2], xs[1], 0.5, color=ORANGE, lw=1.5)   # L1: H1
    edge(xs[4], xs[3], 0.5, color=ORANGE, lw=1.5)   # L2: H2
    edge(xs[5], xs[4], 0.5, color=PURPLE, lw=1.5)   # L3: H3

    ax.text(1.2, y0 + 0.18, "$1$", ha="center", fontsize=9.5)
    ax.text(2.8, y0 + 0.18, "$G_1$", ha="center", fontsize=9.5)
    ax.text(4.4, y0 + 0.18, "$G_2$", ha="center", fontsize=9.5)
    ax.text(6.0, y0 + 0.18, "$G_3$", ha="center", fontsize=9.5)
    ax.text(7.6, y0 + 0.18, "$1$", ha="center", fontsize=9.5)
    ax.text(4.4, 4.35, "$G_4$：$P_2$", ha="center", fontsize=9.5, color=GREEN)
    ax.text(2.8, 2.32, "$H_1$", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(6.0, 2.32, "$H_2$", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(7.6, 2.32, "$H_3$", ha="center", fontsize=9.5, color=PURPLE)
    ax.text(-0.65, 5.45, "$P_1$：$1\\to2\\to3\\to4\\to5\\to6$，$P_1=G_1G_2G_3$",
            fontsize=9, color=PRIMARY)
    ax.text(-0.65, 5.0, "$P_2$：$1\\to6$，$P_2=G_4$", fontsize=9, color=GREEN)
    ax.text(-0.65, 1.55, "橙色：$L_1=G_1H_1$（节点 2,3）、$L_2=G_3H_2$（节点 4,5）",
            fontsize=8.5, color=ORANGE)
    ax.text(-0.65, 1.15, "紫色：$L_3=H_3$（节点 5,6）；互不接触对：$L_1$ 与 $L_2$、$L_1$ 与 $L_3$",
            fontsize=8.5, color=PURPLE)

    axt.set_xlim(0, 10)
    axt.set_ylim(0, 10)
    axt.axis("off")
    axt.set_title("按步骤代入梅森公式", fontsize=10)
    lines = [
        (9.55, "取 $G_1=2$，$G_2=1$，$G_3=3$，$G_4=4$，$H_1=H_2=0.1$，$H_3=0.05$", 8.6, "#333333"),
        (8.95, "两条前向通路", 9.2, "#333333"),
        (8.45, "$P_1=G_1G_2G_3=2\\times1\\times3=6$", 9.0, PRIMARY),
        (7.95, "$P_2=G_4=4$", 9.0, GREEN),
        (7.35, "三个环路", 9.2, "#333333"),
        (6.85, "$L_1=G_1H_1=2\\times0.1=0.2$", 9.0, ORANGE),
        (6.35, "$L_2=G_3H_2=3\\times0.1=0.3$", 9.0, ORANGE),
        (5.85, "$L_3=H_3=0.05$", 9.0, PURPLE),
        (5.25, "互不接触对：$L_1L_2=0.06$，$L_1L_3=0.01$", 9.0, "#333333"),
        (4.6, "$\\Delta=1-(L_1+L_2+L_3)+L_1L_2+L_1L_3$", 9.0, "#333333"),
        (4.1, "$=1-0.55+0.06+0.01=0.52$", 9.0, "#333333"),
        (3.5, "$\\Delta_1=1$（$P_1$ 碰到全部环路）", 8.8, "#333333"),
        (2.95, "$\\Delta_2=1-(L_1+L_2)+L_1L_2=0.56$", 8.8, "#333333"),
        (1.95, "$T=\\frac{P_1\\Delta_1+P_2\\Delta_2}{\\Delta}$", 10.0, "#333333"),
        (0.7, "$=\\frac{6+4\\times0.56}{0.52}=15.85$", 9.5, PRIMARY),
    ]
    for y, txt, fs, c in lines:
        axt.text(0.25, y, txt, fontsize=fs, color=c)
    return save(fig, "5.25", "mason-dual-loop", output_dir)


def _modeling_flow(output_dir: Path | None = None) -> Path:
    """建模步骤：从物理对象到 G(s) 的流程，三例共用同一流程。"""
    fig, (ax,) = panel_grid(1, width=12.6, height=5.4)
    from matplotlib.patches import FancyArrowPatch, Rectangle

    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    def box(x0, y0, w, h, text, face="#EAF2F8", edge=PRIMARY, fs=9.5):
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor=face, edgecolor=edge, lw=1.4))
        ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    steps = [
        ("1 物理对象\n明确输入 u、输出 y", "#FFF4E0", ORANGE),
        ("2 写物理定律\n电路：KCL / KVL\n机构：牛顿定律", "#EAF2F8", PRIMARY),
        ("3 列微分方程\n常系数线性微分方程", "#EAF2F8", PRIMARY),
        ("4 零初始条件取拉氏变换\n微分方程变成代数式", "#EAF2F8", PRIMARY),
        ("5 解出比值\nG(s) = Y(s) / U(s)", "#E8F5EE", GREEN),
    ]
    x0, w, gap, y0, h = 0.3, 2.5, 0.22, 4.35, 1.25
    for i, (txt, face, edge) in enumerate(steps):
        xi = x0 + i * (w + gap)
        box(xi, y0, w, h, txt, face=face, edge=edge)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((xi + w, y0 + h / 2), (xi + w + gap, y0 + h / 2),
                                         arrowstyle="-|>", mutation_scale=10, color="#333333",
                                         lw=1.3, shrinkA=0, shrinkB=0))

    # 同一套流程的三个实例
    ax.plot([0.3, 13.62], [3.72, 3.72], ls="--", color=GREY, lw=1.1)
    ax.text(6.95, 3.86, "同一套流程（写定律 - 取拉氏 - 求比值）用于三个实例",
            ha="center", fontsize=9, color="#555555")
    examples = [
        ("电路例：RC 低通\nRC dy/dt + y = u\nG(s) = 1 / (Ts + 1)", 0.3),
        ("电机例：电枢惯性\nG(s) = K_m / (Ts + 1)\n再串积分 1/s 得转角", 5.08),
        ("机械例：质量-弹簧-阻尼\nm y'' + c y' + k y = u\nG(s) = 1 / (m s^2 + c s + k)", 9.86),
    ]
    for txt, ex in examples:
        box(ex, 0.75, 3.84, 1.55, txt, face="#F4F4F4", edge=GREY, fs=9)
        ax.plot([ex + 1.92, ex + 1.92], [3.72, 2.3], ls="--", color=GREY, lw=1.1)
    return save(fig, "5.25", "modeling-flow", output_dir)


def _rc_example_pole(output_dir: Path | None = None) -> Path:
    """算一遍：RC 低通的阶跃响应、极点与转折频率三视角对应。"""
    fig, axes = panel_grid(3, width=4.0, height=3.5)

    # (a) 阶跃响应
    ax = axes[0]
    T = 1.0
    t = np.linspace(0, 5, 600)
    ax.plot(t, 1 - np.exp(-t / T), color=PRIMARY, lw=2.0)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.axhspan(0.95, 1.05, color=GREEN, alpha=0.22, lw=0)
    ax.axvline(1, color=GREY, ls=":", lw=0.9)
    ax.plot([1], [1 - np.exp(-1)], "o", color=SECONDARY, ms=5)
    ax.annotate("1 ms：63.2%", xy=(1, 0.632), xytext=(10, -24), textcoords="offset points",
                fontsize=9, color=SECONDARY)
    ax.axvline(3, color=GREY, ls=":", lw=0.9)
    ax.plot([3], [1 - np.exp(-3)], "o", color=ACCENT, ms=5)
    ax.annotate("3 ms：95%", xy=(3, 0.95), xytext=(6, -26), textcoords="offset points",
                fontsize=9, color=ACCENT)
    ax.text(2.35, 1.09, "5% 带", fontsize=8.5, color=ACCENT)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.2)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("输出 y")
    ax.set_title("阶跃响应：$G(s)=\\frac{1}{0.001s+1}$", fontsize=10)
    ax.grid(True, ls="--")

    # (b) s 平面极点
    ax = axes[1]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.axvspan(-1600, 0, color="#F2F2F2", lw=0)
    ax.text(-1560, 190, "左半平面：稳定", fontsize=9, color="#555555")
    ax.plot([-1000], [0], "x", color=SECONDARY, ms=11, mew=2.4)
    ax.annotate("极点 $s=-1000$ rad/s\n$=-1/T$", xy=(-1000, 0), xytext=(-980, 110),
                fontsize=9, color=SECONDARY)
    ax.text(-1560, -235, "$T=RC=1$ ms\n$\\omega_p=-1/T=-1000$ rad/s", fontsize=8.5, color="#333333")
    ax.set_xlim(-1600, 300)
    ax.set_ylim(-270, 270)
    ax.set_xlabel("实轴 $\\sigma$ (rad/s)")
    ax.set_ylabel("虚轴 $j\\omega$ (rad/s)")
    ax.set_title("s 平面：一个负实极点", fontsize=10)
    ax.grid(True, ls=":")

    # (c) 幅频：转折频率 159 Hz
    ax = axes[2]
    f = np.logspace(1, 4, 500)
    w = 2 * np.pi * f
    mag = -10 * np.log10(1 + (w * 0.001) ** 2)
    ax.semilogx(f, mag, color=PRIMARY, lw=2.0)
    ax.axhline(-3, color=GREY, ls=":", lw=0.9)
    ax.axvline(159, color=GREY, ls=":", lw=0.9)
    ax.plot([159], [-3], "o", color=SECONDARY, ms=5)
    ax.annotate("159 Hz：-3 dB\n$f_c=1/(2\\pi T)$", xy=(159, -3), xytext=(6, 8),
                textcoords="offset points", fontsize=9, color=SECONDARY)
    ax.set_xlim(10, 10000)
    ax.set_ylim(-42, 4)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("幅值 (dB)")
    ax.set_title("幅频：159 Hz 处衰减 3 dB", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.text(18, -36, "$|G(j2\\pi f)|$", fontsize=9, color=PRIMARY)
    return save(fig, "5.25", "rc-example-pole", output_dir)
