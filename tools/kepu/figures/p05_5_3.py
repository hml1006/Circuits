"""5.3 Z 变换：零极点/收敛域与逆 Z 变换。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.3"]


def _unit_circle(ax):
    ax.add_patch(Circle((0, 0), 1.0, fill=False, ls="--", lw=1.1,
                        edgecolor=OKABE_ITO["grey"]))
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.6)


def _pole_zero(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.3))

    configs = [
        dict(title="因果稳定：$|z|>0.6$",
             poles=[0.6], zeros=[], roc=("out", 0.6), color=PRIMARY),
        dict(title="不稳定：$|z|>2$（含极点 1、2）",
             poles=[1.0, 2.0], zeros=[0.0], roc=("out", 2.0), color=SECONDARY),
        dict(title="双边序列：圆环 $0.4<|z|<1.6$",
             poles=[0.4, 1.6], zeros=[], roc=("ann", 0.4, 1.6), color=ACCENT),
    ]

    for ax, cfg in zip(axes, configs):
        _unit_circle(ax)
        if cfg["roc"][0] == "out":
            r = cfg["roc"][1]
            ax.add_patch(Circle((0, 0), 2.45, facecolor=cfg["color"], alpha=0.14, lw=0))
            ax.add_patch(Circle((0, 0), r, facecolor="white", lw=1.2,
                                edgecolor=cfg["color"], zorder=3))
        else:
            r1, r2 = cfg["roc"][1], cfg["roc"][2]
            ax.add_patch(Circle((0, 0), r2, facecolor=cfg["color"], alpha=0.14, lw=0))
            ax.add_patch(Circle((0, 0), r1, facecolor="white", lw=1.2,
                                edgecolor=cfg["color"], zorder=3))
            ax.add_patch(Circle((0, 0), r2, fill=False, lw=1.2,
                                edgecolor=cfg["color"], zorder=3))

        for p in cfg["poles"]:
            ax.plot([p], [0], "x", ms=10, mew=2.2, color=SECONDARY, zorder=5)
        for z in cfg["zeros"]:
            ax.plot([z], [0], "o", ms=8, mfc="white", mew=1.8,
                    color=PRIMARY, zorder=5)

        ax.set_xlim(-2.55, 2.55)
        ax.set_ylim(-2.3, 2.3)
        ax.set_aspect("equal")
        ax.set_xlabel("实部")
        ax.set_ylabel("虚部")
        ax.set_title(cfg["title"], fontsize=10.5)
        ax.grid(True, linestyle="--", alpha=0.5)

    axes[0].text(0.02, -1.55, "ROC 含单位圆\n→ 频率响应存在", fontsize=8.5,
                 color=PRIMARY)
    axes[1].text(0.02, -1.55, "ROC 不含单位圆\n→ 系统不稳定", fontsize=8.5,
                 color=SECONDARY)
    axes[2].text(-2.45, 2.05, "圆环内不含极点\n→ 双边序列", fontsize=8.5,
                 color=ACCENT, ha="left", va="top")

    fig.suptitle("零极点图与收敛域：$\\times$ 极点，$\\circ$ 零点，虚线为单位圆", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "5.3", "pole-zero-roc", output_dir)


def _inverse_z(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    n = np.arange(0, 6)
    term1 = -np.ones_like(n, dtype=float)
    term2 = 2.0 ** n
    total = term2 + term1

    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.plot(n, term1, "s--", color=OKABE_ITO["grey"], ms=4.5,
            lw=1.2, label="第一项 $-u[n]$")
    ax.plot(n, term2, "^--", color=ACCENT, ms=4.5,
            lw=1.2, label="第二项 $2^n u[n]$")
    markerline, stemlines, _ = ax.stem(n, total, basefmt=" ")
    markerline.set_color(PRIMARY)
    stemlines.set_color(PRIMARY)
    stemlines.set_linewidth(1.8)
    ax.plot([], [], "o-", color=PRIMARY, label="合成 $x[n]=(2^n-1)u[n]$")

    for i in n:
        ax.text(i, total[i] + 0.9, "%d" % total[i], ha="center", fontsize=9)

    ax.set_xlim(-0.4, 5.6)
    ax.set_ylim(-2.0, 33)
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("幅度")
    ax.set_title("逆 Z 变换：$\\dfrac{X(z)}{z}=\\dfrac{-1}{z-1}+\\dfrac{1}{z-2}$，ROC $|z|>2$")
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.text(2.1, 24, "两项都取右边序列，相加得 $2^n-1$",
            fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.3", "inverse-z", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pole_zero(output_dir),
        _inverse_z(output_dir),
        _s_to_z_map(output_dir),
        _transform_pairs(output_dir),
        _z_properties(output_dir),
        _z_conv_theorem(output_dir),
        _inverse_contour(output_dir),
        _power_series(output_dir),
        _partial_fraction_flow(output_dir),
        _inverse_roc_compare(output_dir),
        _h_unit_circle(output_dir),
        _pole_response_grid(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.3）：s→z 映射、变换对、性质、卷积定理、逆变换、系统函数、极点与响应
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
    point,
    save,
)


def _stem_ax(ax, n, v, color, ms=4.0, lw=1.4):
    markerline, stemlines, _ = ax.stem(n, v, basefmt=" ")
    markerline.set_color(color)
    stemlines.set_color(color)
    stemlines.set_linewidth(lw)
    markerline.set_markersize(ms)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.grid(True, ls="--", axis="y")


def _zplane(ax, xlim=(-1.6, 1.6), ylim=(-1.6, 1.6), unit="--", labels=True):
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.1, ls=unit, zorder=3)
    ax.axhline(0, color=GREY, lw=0.7, zorder=3)
    ax.axvline(0, color=GREY, lw=0.7, zorder=3)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, ls=":", alpha=0.5)
    ax.tick_params(labelsize=8)
    if labels:
        ax.set_xlabel("实部", fontsize=9)
        ax.set_ylabel("虚部", fontsize=9)


def _roc(ax, kind, r1=1.0, r2=None, color=PRIMARY, rmax=2.6):
    """在 z 平面上涂出收敛域：all 整个平面、out 圆外、in 圆内、ann 圆环。"""
    th = np.linspace(0, 2 * np.pi, 400)
    if kind == "all":
        ax.fill(rmax * np.cos(th), rmax * np.sin(th), color=color, alpha=0.14, lw=0, zorder=0)
    elif kind == "out":
        ax.fill(rmax * np.cos(th), rmax * np.sin(th), color=color, alpha=0.14, lw=0, zorder=0)
        ax.fill(r1 * np.cos(th), r1 * np.sin(th), color="white", lw=0, zorder=1)
        ax.plot(r1 * np.cos(th), r1 * np.sin(th), color=color, lw=1.3, zorder=2)
    elif kind == "in":
        ax.fill(r1 * np.cos(th), r1 * np.sin(th), color=color, alpha=0.14, lw=0, zorder=0)
        ax.plot(r1 * np.cos(th), r1 * np.sin(th), color=color, lw=1.3, zorder=2)
    elif kind == "ann":
        ax.fill(r2 * np.cos(th), r2 * np.sin(th), color=color, alpha=0.14, lw=0, zorder=0)
        ax.fill(r1 * np.cos(th), r1 * np.sin(th), color="white", lw=0, zorder=1)
        ax.plot(r1 * np.cos(th), r1 * np.sin(th), color=color, lw=1.3, zorder=2)
        ax.plot(r2 * np.cos(th), r2 * np.sin(th), color=color, lw=1.3, zorder=2)


def _s_to_z_map(output_dir: Path | None = None) -> Path:
    """1.1 定义：s 平面的条带经 z=e^{sT} 卷进 z 平面（取 T=1，omega_s=2*pi）。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, (ax_s, ax_z) = panel_grid(2, width=4.4, height=3.9, width_ratios=[1.0, 1.0])
    ws = 2 * np.pi  # T = 1 时的采样角频率

    # 左：s 平面，按 omega_s 切成条带
    ax_s.add_patch(Rectangle((-3.2, -ws / 2), 3.2, ws, facecolor=SKY, alpha=0.20, lw=0, zorder=0))
    ax_s.add_patch(Rectangle((-3.2, -ws / 2), 3.2, ws, facecolor="none", edgecolor=SKY, lw=1.2, ls="--", zorder=1))
    for y0 in (ws / 2, -3 * ws / 2):
        ax_s.add_patch(Rectangle((-3.2, y0), 3.2, ws, facecolor=GREY, alpha=0.14, lw=0, zorder=0))
        ax_s.add_patch(Rectangle((-3.2, y0), 3.2, ws, facecolor="none", edgecolor=GREY, lw=0.9, ls="--", zorder=1))
    ax_s.axhline(0, color=GREY, lw=0.7, zorder=3)
    ax_s.axvline(0, color=GREY, lw=0.7, zorder=3)
    ax_s.plot([0, 0], [-ws / 2, ws / 2], color=SECONDARY, lw=2.4, zorder=4)
    ax_s.plot([-1.0], [0], "o", color=PRIMARY, ms=6, zorder=5)
    ax_s.plot([0], [np.pi / 2], "o", color=ORANGE, ms=6, zorder=5)
    ax_s.text(-1.15, 0.55, "$s=-1$", color=PRIMARY, fontsize=9, ha="right")
    ax_s.text(0.15, np.pi / 2 + 0.1, "$s=j\\pi/2$", color=ORANGE, fontsize=9)
    ax_s.text(-3.1, ws / 2 + 0.25, "中间条带：$-\\omega_s/2<\\Omega<\\omega_s/2$", fontsize=8.5, color=PRIMARY)
    ax_s.text(-3.1, ws, "相邻条带（每格宽 $\\omega_s=2\\pi/T$）", fontsize=8.5, color="#555555")
    ax_s.text(0.15, -ws / 2 - 0.65, "jΩ 轴（σ=0）", color=SECONDARY, fontsize=9)
    ax_s.set_xlim(-3.3, 1.35)
    ax_s.set_ylim(-1.55 * ws, 1.55 * ws)
    ax_s.set_xlabel("σ（实部）")
    ax_s.set_ylabel("jΩ（虚部）")
    ax_s.grid(True, ls=":", alpha=0.5)
    ax_s.set_title("s 平面：左半平面按 $\\omega_s$ 切成条带", fontsize=10)

    # 右：z 平面，左半平面卷进单位圆
    th = np.linspace(0, 2 * np.pi, 400)
    ax_z.fill(1.6 * np.cos(th), 1.6 * np.sin(th), color=GREY, alpha=0.12, lw=0, zorder=0)
    ax_z.fill(1.0 * np.cos(th), 1.0 * np.sin(th), color=SKY, alpha=0.22, lw=0, zorder=1)
    ax_z.plot(np.cos(th), np.sin(th), color=SECONDARY, lw=2.2, zorder=4)
    ax_z.axhline(0, color=GREY, lw=0.7, zorder=3)
    ax_z.axvline(0, color=GREY, lw=0.7, zorder=3)
    ax_z.plot([np.exp(-1.0)], [0], "o", color=PRIMARY, ms=6, zorder=5)
    ax_z.plot([0], [1], "o", color=ORANGE, ms=6, zorder=5)
    ax_z.text(np.exp(-1.0), -0.30, "$\\sigma=-1\\to e^{-1}=0.37$", color=PRIMARY, fontsize=8.5, ha="center")
    ax_z.text(-0.12, 0.86, "$\\Omega=\\pi/2\\to z=j$", color=ORANGE, fontsize=8.5, ha="right")
    ax_z.text(1.06, 0.16, "$z=1$", color="#333333", fontsize=9, ha="left")
    ax_z.text(-1.06, 0.16, "$z=-1$", color="#333333", fontsize=9, ha="right")
    ax_z.text(-1.6, -1.55, "σ<0 → 圆内；σ>0 → 圆外", fontsize=8.5, color="#555555", va="bottom")
    ax_z.text(-1.6, 1.52, "Ω 每加 $\\omega_s$，角度加 $2\\pi$\n绕回同一点 → 相邻条带重叠到同一圈\nΩ=0 → z=1；Ω=$\\pm\\pi/T$ → z=-1",
              fontsize=8.5, color=SECONDARY, va="top")
    ax_z.set_xlim(-1.65, 1.65)
    ax_z.set_ylim(-1.6, 1.55)
    ax_z.set_aspect("equal", adjustable="box")
    ax_z.set_xlabel("实部")
    ax_z.set_ylabel("虚部")
    ax_z.grid(True, ls=":", alpha=0.5)
    ax_z.set_title("z 平面：$z=e^{sT}=e^{\\sigma T}e^{j\\Omega T}$", fontsize=10)

    fig.add_artist(FancyArrowPatch((0.475, 0.5), (0.525, 0.5), transform=fig.transFigure,
                                   arrowstyle="-|>", mutation_scale=18, color="#333333", lw=1.8))
    fig.suptitle("s 平面的条带卷成 z 平面：模看 σ，角度看 Ω", fontsize=11.5)
    return save(fig, "5.3", "z-s-to-z-map", output_dir)


def _transform_pairs(output_dir: Path | None = None) -> Path:
    """1.3 四组常见 Z 变换对：左为序列杆图，右为对应 ROC 与极点。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(9.8, 7.4))
    gs = GridSpec(4, 2, figure=fig, width_ratios=[1.5, 1.0], hspace=0.8, wspace=0.22)

    n4 = np.arange(0, 11)
    rows = [
        dict(n=np.arange(-2, 3), seq=np.where(np.arange(-2, 3) == 0, 1.0, 0.0),
             tl="$x[n]=\\delta[n]$", tr="$X(z)=1$", roc=("all", 1.0, None), poles=[],
             color=PRIMARY, note="只在 $n=0$ 取 1", roctxt="ROC：整个平面"),
        dict(n=np.arange(0, 7), seq=np.ones(7),
             tl="$x[n]=u[n]$", tr="$X(z)=\\frac{1}{1-z^{-1}}$", roc=("out", 1.0, None), poles=[1.0],
             color=PRIMARY, note="从 $n=0$ 起一直是 1", roctxt="ROC：$|z|>1$"),
        dict(n=np.arange(0, 7), seq=0.5 ** np.arange(0, 7),
             tl="$x[n]=0.5^n u[n]$", tr="$X(z)=\\frac{1}{1-0.5z^{-1}}$", roc=("out", 0.5, None), poles=[0.5],
             color=ACCENT, note="每拍减半", roctxt="ROC：$|z|>0.5$"),
        dict(n=n4, seq=np.cos(np.pi * n4 / 4),
             tl="$x[n]=\\cos(\\pi n/4)\\,u[n]$",
             tr="$X(z)=\\frac{1-0.707z^{-1}}{1-1.414z^{-1}+z^{-2}}$",
             roc=("out", 1.0, None), poles=[np.exp(1j * np.pi / 4), np.exp(-1j * np.pi / 4)],
             color=PURPLE, note="周期 8 的等幅振荡", roctxt="ROC：$|z|>1$"),
    ]

    for i, row in enumerate(rows):
        ax = fig.add_subplot(gs[i, 0])
        _stem_ax(ax, row["n"], row["seq"], row["color"])
        ax.set_xlim(row["n"][0] - 0.8, row["n"][-1] + 0.8)
        ax.set_ylim(-1.35, 1.8)
        ax.set_xticks(row["n"] if len(row["n"]) <= 7 else np.arange(0, 11, 2))
        ax.set_xlabel("样本序号 n", fontsize=9)
        ax.set_ylabel("幅度", fontsize=9)
        ax.tick_params(labelsize=8)
        ax.set_title(row["tl"], fontsize=10)
        ax.text(0.99, 0.93, row["note"], transform=ax.transAxes, ha="right", va="top",
                fontsize=8, color="#555555")

        axz = fig.add_subplot(gs[i, 1])
        _zplane(axz, xlim=(-1.55, 1.55), ylim=(-1.55, 1.55), labels=False)
        axz.set_xticks([-1, 0, 1])
        axz.set_yticks([-1, 0, 1])
        axz.tick_params(labelsize=7)
        _roc(axz, row["roc"][0], r1=row["roc"][1], r2=row["roc"][2], color=row["color"], rmax=2.3)
        for p in row["poles"]:
            p = complex(p)
            axz.plot([p.real], [p.imag], "x", color=ORANGE, ms=8, mew=2.0, zorder=6)
        axz.text(0.03, 0.03, row["roctxt"], transform=axz.transAxes, va="bottom",
                 fontsize=8.5, color=row["color"])
        axz.set_title(row["tr"], fontsize=9.5)

    fig.suptitle("同一张表：左是序列，右是它的 Z 变换与 ROC（阴影为 ROC，× 为极点）", fontsize=11.5)
    return save(fig, "5.3", "z-transform-pairs", output_dir)


def _z_properties(output_dir: Path | None = None) -> Path:
    """2.1 性质表的时移与翻转：乘 z^{-1} 是整体右移一拍，z 换成 1/z 是左右镜像。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    n_full = np.arange(-4, 6)
    x_map = {0: 1.0, 1: 2.0, 2: 1.5, 3: 0.5}
    x = np.array([x_map.get(int(k), 0.0) for k in n_full])
    shift = np.array([x_map.get(int(k) - 1, 0.0) for k in n_full])
    fold = np.array([x_map.get(-int(k), 0.0) for k in n_full])

    for ax, vals, color, title, note in (
        (ax1, shift, PRIMARY, "时移：$x[n-1]\\ \\leftrightarrow\\ z^{-1}X(z)$",
         "乘 $z^{-1}$ = 每个样本延后 1 拍"),
        (ax2, fold, SECONDARY, "翻转：$x[-n]\\ \\leftrightarrow\\ X(1/z)$",
         "把 $z$ 换成 $1/z$ = 序列关于纵轴镜像"),
    ):
        m, s, _ = ax.stem(n_full, x, basefmt=" ")
        m.set_color(GREY)
        s.set_color(GREY)
        s.set_linewidth(1.0)
        m.set_markersize(3.5)
        m.set_alpha(0.55)
        s.set_alpha(0.55)
        _stem_ax(ax, n_full, vals, color)
        ax.set_xlim(-4.4, 5.4)
        ax.set_ylim(-0.35, 2.85)
        ax.set_xticks(np.arange(-4, 6, 2))
        ax.set_xlabel("样本序号 n")
        ax.set_ylabel("幅度")
        ax.set_title(title, fontsize=10.5)
        ax.text(0.02, 0.95, note, transform=ax.transAxes, va="top", fontsize=8.5, color=color)

    fig.suptitle("性质表里的两条：灰色为原序列 $x[n]$，彩色为变换后的序列", fontsize=11)
    return save(fig, "5.3", "z-properties", output_dir)


def _z_conv_theorem(output_dir: Path | None = None) -> Path:
    """2.2 卷积定理：与 5.2 算例同组序列 x=[1,2,0.5]、h=[1.5,-0.5]，时域卷积等于 Z 域多项式相乘。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec
    from matplotlib.patches import Rectangle

    x = np.array([1.0, 2.0, 0.5])
    h = np.array([1.5, -0.5])
    y = np.convolve(x, h)

    fig = plt.figure(figsize=(10.0, 5.9))
    gs = GridSpec(2, 3, figure=fig, height_ratios=[0.9, 1.1], hspace=0.6, wspace=0.3)

    ax = fig.add_subplot(gs[0, :])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    for y0, tag, inp, block, outp, color, fill in (
        (2.25, "时域", "$x[n]$", "系统 $h[n]$", "$y[n]=x[n]*h[n]$", PRIMARY, "#EAF2F8"),
        (0.85, "Z 域", "$X(z)$", "系统 $H(z)$", "$Y(z)=X(z)H(z)$", SECONDARY, "#FDE8E8"),
    ):
        ax.text(0.05, y0, tag, fontsize=10, va="center", color="#333333")
        ax.text(1.05, y0, inp, fontsize=11, va="center", ha="center")
        ax.annotate("", xy=(2.15, y0), xytext=(1.45, y0),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
        ax.add_patch(Rectangle((2.15, y0 - 0.42), 1.8, 0.84, facecolor=fill, edgecolor=color, lw=1.5))
        ax.text(3.05, y0, block, ha="center", va="center", fontsize=10)
        ax.annotate("", xy=(5.25, y0), xytext=(4.05, y0),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
        ax.text(5.4, y0, outp, fontsize=11, va="center", color=color)
    ax.text(7.2, 2.25, "逐点错位相乘再求和", fontsize=9, va="center", color="#555555")
    ax.text(7.2, 0.85, "两个多项式直接相乘", fontsize=9, va="center", color="#555555")
    ax.text(0.05, 0.12,
            "两域来回切换：$(1+2z^{-1}+0.5z^{-2})(1.5-0.5z^{-1})=1.5+2.5z^{-1}-0.25z^{-2}-0.25z^{-3}$",
            fontsize=10, color="#333333")
    ax.set_title("时域卷积与 Z 域乘法是同一件事的两种写法", fontsize=10.5)

    specs = [
        (gs[1, 0], np.arange(0, 3), x, PRIMARY, "$x[n]=[1,\\,2,\\,0.5]$",
         "$X(z)=1+2z^{-1}+0.5z^{-2}$"),
        (gs[1, 1], np.arange(0, 2), h, SECONDARY, "$h[n]=[1.5,\\,-0.5]$",
         "$H(z)=1.5-0.5z^{-1}$"),
        (gs[1, 2], np.arange(0, 4), y, ACCENT, "$y[n]=[1.5,\\,2.5,\\,-0.25,\\,-0.25]$",
         "$Y(z)=1.5+2.5z^{-1}-0.25z^{-2}-0.25z^{-3}$"),
    ]
    for spec, k, v, color, tl, tr in specs:
        ax2 = fig.add_subplot(spec)
        _stem_ax(ax2, k, v, color)
        for i, val in enumerate(v):
            ax2.text(k[i], val + (0.14 if val >= 0 else -0.34), "%.2f" % val,
                     ha="center", fontsize=8, color=color)
        ax2.set_xlim(-0.6, len(v) - 0.4)
        ax2.set_ylim(-0.95, 3.9)
        ax2.set_xticks(k)
        ax2.set_xlabel("样本序号 n", fontsize=9)
        ax2.set_ylabel("幅度", fontsize=9)
        ax2.tick_params(labelsize=8)
        ax2.set_title(tl, fontsize=9.5)
        ax2.text(0.03, 0.96, tr, transform=ax2.transAxes, va="top",
                 fontsize=8 if len(tr) > 30 else 8.5, color=color)

    fig.suptitle("卷积定理：先各自取 Z 变换，再逐项相乘，系数就是卷积结果", fontsize=11.5)
    return save(fig, "5.3", "z-conv-theorem", output_dir)


def _inverse_contour(output_dir: Path | None = None) -> Path:
    """3.1 围线积分：围线 C 位于 ROC 内、逆时针、不圈住极点；在 ROC 内变形结果不变。"""
    fig, (ax,) = panel_grid(1, width=6.2, height=4.4)
    _zplane(ax, xlim=(-3.4, 2.9), ylim=(-2.4, 2.4))
    _roc(ax, "ann", r1=1.0, r2=2.0, color=ACCENT, rmax=3.9)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(1.5 * np.cos(th), 1.5 * np.sin(th), color=PRIMARY, lw=2.0, zorder=5)
    ax.plot([1.0, 2.0], [0, 0], "x", color=SECONDARY, ms=10, mew=2.2, zorder=6)
    ax.text(1.0, -0.3, "极点 1", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(2.0, -0.3, "极点 2", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(-0.4, 1.5), xytext=(0.4, 1.5),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8, mutation_scale=14), zorder=6)
    ax.text(0.0, 1.64, "围线 C（逆时针）", ha="center", fontsize=9, color=PRIMARY)
    ax.text(-3.3, 2.3, "ROC：$1<|z|<2$（阴影环带）\n例：$X(z)=\\frac{z}{(z-1)(z-2)}$",
            fontsize=8.5, color=ACCENT, va="top")
    ax.text(-3.3, -1.4, "围线 C 可在 ROC 内\n任意变形（不跨过极点）\n→ 结果不变",
            fontsize=8.5, color="#333333", va="top")
    ax.set_title("围线积分：$x[n]=\\frac{1}{2\\pi j}\\oint_C X(z)\\,z^{n-1}\\,dz$", fontsize=10)
    return save(fig, "5.3", "z-inverse-contour", output_dir)


def _power_series(output_dir: Path | None = None) -> Path:
    """3.2 幂级数法（降幂长除）：1/(1-0.5z^{-1}) 展开后 z^{-n} 的系数就是 0.5^n。"""
    fig, (ax_l, ax_r) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.3, 1.0])
    ax_l.set_xlim(0, 10)
    ax_l.set_ylim(0, 10)
    ax_l.axis("off")
    lines = [
        (9.2, "降幂长除（ROC $|z|>0.5$，右边序列）", 9.5, "#333333"),
        (8.0, "被除数 $1$，除数 $1-0.5z^{-1}$", 9.5, "#333333"),
        (6.7, "① 首项：$1\\div 1=1$", 9.5, PRIMARY),
        (5.7, "$1\\times(1-0.5z^{-1})=1-0.5z^{-1}$，余 $0.5z^{-1}$", 8.5, "#555555"),
        (4.4, "② 次项：$0.5z^{-1}\\div 1=0.5z^{-1}$", 9.5, PRIMARY),
        (3.4, "余 $0.25z^{-2}$；下一项得 $0.25z^{-2}$", 8.5, "#555555"),
        (2.1, "③ 商 $=1+0.5z^{-1}+0.25z^{-2}+\\cdots$", 9.5, PRIMARY),
        (0.8, "④ $z^{-n}$ 前的系数就是 $x[n]=0.5^n$", 9.5, ACCENT),
    ]
    for y, txt, fs, c in lines:
        ax_l.text(0.15, y, txt, fontsize=fs, color=c, va="center")
    ax_l.set_title("把 $X(z)$ 排成 $z^{-1}$ 的幂级数", fontsize=10)

    n = np.arange(0, 7)
    v = 0.5 ** n
    _stem_ax(ax_r, n, v, ACCENT)
    for i, val in enumerate(v):
        ax_r.text(n[i], val + 0.05, "%.3f" % val, ha="center", fontsize=7.5, color=ACCENT)
    ax_r.set_xlim(-0.6, 6.6)
    ax_r.set_ylim(-0.1, 1.3)
    ax_r.set_xticks(n)
    ax_r.set_xlabel("样本序号 n")
    ax_r.set_ylabel("系数 $x[n]$")
    ax_r.set_title("逐项读出的系数", fontsize=10)
    fig.suptitle("幂级数法：$\\frac{1}{1-0.5z^{-1}}=1+0.5z^{-1}+0.25z^{-2}+0.125z^{-3}+\\cdots$", fontsize=11)
    return save(fig, "5.3", "z-power-series", output_dir)


def _partial_fraction_flow(output_dir: Path | None = None) -> Path:
    """3.3 部分分式法四步流程，每步标注算例 X(z)=z/((z-1)(z-2)) 的数值。"""
    nodes = flow_nodes([
        ("s1", "1) 先除以 z\nX(z)/z = 1 / ((z-1)(z-2))", "start"),
        ("s2", "2) 部分分式展开\nX(z)/z = -1/(z-1) + 1/(z-2)", "box"),
        ("s3", "3) 按 ROC 定每一项左右\n|z| > 2：两项都取右边序列", "box"),
        ("s4", "4) 查表并逐项求和\nx[n] = -u[n] + 2^n u[n] = (2^n-1)u[n]", "end"),
    ])
    alt = {"shape": "box", "style": "rounded,dashed,filled", "fillcolor": "#FFF4E0",
           "color": ORANGE, "fontname": "WenQuanYi Zen Hei"}
    nodes.append(("alt", "换个 ROC：1 < |z| < 2\n1/(1-2z^-1) 改取左边 → -2^n u[-n-1]", alt))
    edges = [
        ("s1", "s2", "拆项"),
        ("s2", "s3", "X(z) = -1/(1-z^-1) + 1/(1-2z^-1)"),
        ("s3", "s4", "查表"),
        ("s3", "alt", "ROC 变了", {"style": "dashed", "color": ORANGE}),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.42", "nodesep": "0.3",
                     "label": "部分分式法四步：先除 z、再展开、按 ROC 定左右、查表求和（数值取自“算一遍”）",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
    )
    return save_dot(dot, "5.3", "z-partial-fraction-flow", output_dir)


def _inverse_roc_compare(output_dir: Path | None = None) -> Path:
    """算一遍：同一个 X(z)=z/((z-1)(z-2)) 在 |z|>2 与 1<|z|<2 两种 ROC 下的序列对比。"""
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.0, 7.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.0], hspace=0.55, wspace=0.28)

    for col, kind, color, r1, r2, txt, title in (
        (0, "out", PRIMARY, 2.0, None, "ROC：$|z|>2$（圆外）\n两项的 ROC 都是圆外\n× 为极点 1、2",
         "ROC $|z|>2$：两项都取右边序列"),
        (1, "ann", ACCENT, 1.0, 2.0, "ROC：$1<|z|<2$（圆环）\n第一项圆外、第二项圆内\n× 为极点 1、2",
         "ROC $1<|z|<2$：一项右边、一项左边"),
    ):
        axz = fig.add_subplot(gs[0, col])
        _zplane(axz, xlim=(-3.0, 3.0), ylim=(-2.7, 2.7))
        _roc(axz, kind, r1=r1, r2=r2, color=color, rmax=3.8)
        axz.plot([1.0, 2.0], [0, 0], "x", color=SECONDARY, ms=10, mew=2.2, zorder=6)
        axz.text(1.0, -0.55, "1", ha="center", fontsize=9, color=SECONDARY,
                 bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))
        axz.text(2.0, -0.55, "2", ha="center", fontsize=9, color=SECONDARY,
                 bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))
        axz.text(0.02, 0.97, txt, transform=axz.transAxes, va="top", fontsize=8.5, color=color)
        axz.set_title(title, fontsize=10)

    n1 = np.arange(0, 6)
    v1 = 2.0 ** n1 - 1
    ax3 = fig.add_subplot(gs[1, 0])
    _stem_ax(ax3, n1, v1, PRIMARY)
    for i, val in enumerate(v1):
        ax3.text(n1[i], val + 0.9, "%d" % val, ha="center", fontsize=8.5, color=PRIMARY)
    ax3.set_xlim(-0.6, 5.6)
    ax3.set_ylim(-2.5, 37)
    ax3.set_xticks(n1)
    ax3.set_xlabel("样本序号 n")
    ax3.set_ylabel("幅度")
    ax3.set_title("$x[n]=(2^n-1)u[n]$：$x[0]=0$，随后越来越大（发散）", fontsize=10)

    n2 = np.arange(-4, 4)
    v2 = np.array([-2.0 ** k if k < 0 else -1.0 for k in n2])
    lab2 = {-4: "$-1/16$", -3: "$-1/8$", -2: "$-1/4$", -1: "$-1/2$"}
    ax4 = fig.add_subplot(gs[1, 1])
    _stem_ax(ax4, n2, v2, ACCENT)
    for i, val in enumerate(v2):
        ax4.text(n2[i], val - 0.05, lab2.get(int(n2[i]), "$-1$"), ha="center", va="top",
                 fontsize=8, color=ACCENT)
    ax4.set_xlim(-4.6, 3.6)
    ax4.set_ylim(-1.55, 0.35)
    ax4.set_xticks(n2)
    ax4.set_xlabel("样本序号 n")
    ax4.set_ylabel("幅度")
    ax4.set_title("$x[n]=-u[n]-2^n u[-n-1]$：$n<0$ 的左边序列 + 恒定 $-1$", fontsize=10)

    fig.suptitle("同一个 $X(z)=\\frac{z}{(z-1)(z-2)}$：ROC 不同，还原出的序列完全不同", fontsize=11.5)
    return save(fig, "5.3", "z-inverse-roc-compare", output_dir)


def _h_unit_circle(output_dir: Path | None = None) -> Path:
    """4. 系统函数：|H(e^{jω})| = 零点向量积 / 极点向量积，例 H(z)=(1-z^{-1})/(1-0.6z^{-1})。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.9, width_ratios=[1.0, 1.15])
    _zplane(ax1, xlim=(-1.45, 1.72), ylim=(-1.45, 1.45), unit="-")
    w = np.pi / 3
    zp = np.exp(1j * w)
    ax1.plot([1.0], [0.0], "o", mfc="none", mec=SKY, ms=10, mew=2.0, zorder=5)
    ax1.plot([0.6], [0.0], "x", color=ORANGE, ms=10, mew=2.2, zorder=5)
    ax1.plot([zp.real], [zp.imag], "o", color=PRIMARY, ms=6, zorder=6)
    ax1.plot([1.0, zp.real], [0.0, zp.imag], color=SKY, lw=1.4, zorder=4)
    ax1.plot([0.6, zp.real], [0.0, zp.imag], color=ORANGE, lw=1.4, zorder=4)
    ax1.text(zp.real + 0.07, zp.imag + 0.07, "$e^{j\\omega}$", fontsize=10, color=PRIMARY)
    ax1.text(1.06, 0.06, "零点 1", ha="left", fontsize=8.5, color=SKY)
    ax1.text(0.6, -0.28, "极点 0.6", ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(0.86, 0.78, "$|e^{j\\omega}-z_1|$", fontsize=8.5, color=SKY)
    ax1.text(0.12, 0.42, "$|e^{j\\omega}-p_1|$", fontsize=8.5, color=ORANGE)
    ax1.set_title("单位圆上取一点：到零点、极点的两段向量", fontsize=10)

    ws = np.linspace(0, np.pi, 400)
    mag = np.abs(1 - np.exp(-1j * ws)) / np.abs(1 - 0.6 * np.exp(-1j * ws))
    ax2.plot(ws, mag, color=PRIMARY, lw=1.8)
    ax2.axvline(w, color=GREY, ls="--", lw=1.0)
    m0 = float(np.abs(1 - np.exp(-1j * w)) / np.abs(1 - 0.6 * np.exp(-1j * w)))
    point(ax2, w, m0, "$\\omega=\\pi/3$：$|H|=%.2f$" % m0, dx=12, dy=-30, color=PRIMARY)
    ax2.plot([np.pi], [1.25], "o", color=SECONDARY, ms=5)
    ax2.annotate("$\\omega=\\pi$：$|H|=2/1.6=1.25$", xy=(np.pi, 1.25), xytext=(-170, 22),
                 textcoords="offset points", fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, np.pi)
    ax2.set_ylim(0, 1.55)
    ax2.set_xticks([0, np.pi / 3, np.pi / 2, np.pi])
    ax2.set_xticklabels(["0", "$\\pi/3$", "$\\pi/2$", "$\\pi$"])
    ax2.set_xlabel("数字角频率 $\\omega$ (rad)")
    ax2.set_ylabel("$|H(e^{j\\omega})|$")
    ax2.grid(True, ls="--")
    ax2.set_title("$H(z)=\\frac{1-z^{-1}}{1-0.6z^{-1}}$：零点把 $\\omega=0$ 压成 0", fontsize=9.5)

    fig.suptitle("$|H(e^{j\\omega})|$ = 零点向量长度之积 / 极点向量长度之积", fontsize=11.5)
    return save(fig, "5.3", "z-h-unit-circle", output_dir)


def _pole_response_grid(output_dir: Path | None = None) -> Path:
    """5.1 九宫格：实极点与复极点（圆内/圆上/圆外）对应的冲激响应 h[n]。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Circle

    fig, axes = panel_grid(9, ncols=3, width=3.5, height=2.6)
    n = np.arange(0, 13)
    theta = np.pi / 4
    theta2 = 3 * np.pi / 4

    def real_pole(a):
        return a ** n

    def complex_pole(r, th):
        return r ** n * np.sin((n + 1) * th) / np.sin(th)

    cases = [
        ("实极点 $a=0.8$（圆内）", [0.8], real_pole(0.8), GREEN),
        ("实极点 $a=-0.8$（圆内）", [-0.8], real_pole(-0.8), GREEN),
        ("实极点 $a=1.2$（圆外）", [1.2], real_pole(1.2), SECONDARY),
        ("实极点 $a=1$（圆上）", [1.0], real_pole(1.0), ORANGE),
        ("实极点 $a=-1.2$（圆外）", [-1.2], real_pole(-1.2), SECONDARY),
        ("复极点 $0.8\\angle45^\\circ$（圆内）", [0.8 * np.exp(1j * theta), 0.8 * np.exp(-1j * theta)],
         complex_pole(0.8, theta), GREEN),
        ("复极点 $1\\angle45^\\circ$（圆上）", [np.exp(1j * theta), np.exp(-1j * theta)],
         complex_pole(1.0, theta), ORANGE),
        ("复极点 $1.2\\angle45^\\circ$（圆外）", [1.2 * np.exp(1j * theta), 1.2 * np.exp(-1j * theta)],
         complex_pole(1.2, theta), SECONDARY),
        ("复极点 $0.8\\angle135^\\circ$（圆内）", [0.8 * np.exp(1j * theta2), 0.8 * np.exp(-1j * theta2)],
         complex_pole(0.8, theta2), GREEN),
    ]
    for ax, (title, poles, h, color) in zip(axes, cases):
        _stem_ax(ax, n, h, color, ms=3.2, lw=1.2)
        lo = min(0.0, float(np.min(h))) * 1.2
        hi = max(0.0, float(np.max(h))) * 1.95
        ax.set_xlim(-0.6, 12.6)
        ax.set_ylim(lo, hi)
        ax.set_xticks([0, 4, 8, 12])
        ax.set_xlabel("样本序号 n", fontsize=8.5)
        ax.set_ylabel("h[n]", fontsize=8.5)
        ax.tick_params(labelsize=7.5)
        ax.set_title(title, fontsize=9)
        axin = ax.inset_axes([0.68, 0.62, 0.30, 0.36])
        axin.axhline(0, color=GREY, lw=0.5)
        axin.axvline(0, color=GREY, lw=0.5)
        axin.add_patch(Circle((0, 0), 1.0, fill=False, color="#333333", lw=0.8, ls="--"))
        for p in poles:
            p = complex(p)
            axin.plot([p.real], [p.imag], "x", color=ORANGE, ms=5, mew=1.6)
        axin.set_xlim(-1.4, 1.4)
        axin.set_ylim(-1.4, 1.4)
        axin.set_aspect("equal", adjustable="box")
        axin.set_xticks([])
        axin.set_yticks([])

    fig.suptitle("极点位置决定冲激响应形态（右上小图：× 为极点，虚线为单位圆）", fontsize=11.5)
    return save(fig, "5.3", "z-pole-response-grid", output_dir)
