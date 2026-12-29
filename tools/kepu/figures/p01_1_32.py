"""1.32 概率基础：高斯 PDF/CDF 与二项分布 PMF/CDF。"""

import math
from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.32"]


def _gaussian(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    x = np.linspace(-4.0, 4.0, 600)
    erf = np.vectorize(math.erf)

    fig, (ax_pdf, ax_cdf) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    for sigma, color, label in ((1.0, PRIMARY, "$\\sigma=1$"),
                                (0.5, SECONDARY, "$\\sigma=0.5$")):
        pdf = np.exp(-x**2 / (2 * sigma**2)) / (np.sqrt(2 * np.pi) * sigma)
        cdf = 0.5 * (1.0 + erf(x / (sigma * np.sqrt(2))))
        ax_pdf.plot(x, pdf, color=color, lw=2.0, label=label)
        ax_cdf.plot(x, cdf, color=color, lw=2.0, label=label)

    pdf1 = np.exp(-x**2 / 2) / np.sqrt(2 * np.pi)
    mask = x >= 1.0
    ax_pdf.fill_between(x[mask], 0, pdf1[mask], color=ACCENT, alpha=0.25)
    ax_pdf.text(1.35, 0.08, "尾部面积\n$Q(1)=0.159$", fontsize=8.5, color=ACCENT)
    ax_pdf.set_xlim(-4, 4)
    ax_pdf.set_xlabel("$x$")
    ax_pdf.set_ylabel("$f_X(x)$")
    ax_pdf.set_title("（a）概率密度：曲线下总面积为 1")
    ax_pdf.grid(True, ls="--", lw=0.6)
    ax_pdf.legend(loc="upper right", fontsize=9)

    ax_cdf.axhline(0.8413, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax_cdf.axvline(1.0, color=ACCENT, ls="--", lw=1.0)
    ax_cdf.plot([1.0], [0.8413], "o", color=ACCENT, ms=5)
    ax_cdf.annotate("$F_X(1)=0.841$", xy=(1.0, 0.8413), xytext=(1.5, 0.62),
                    fontsize=9, color=ACCENT,
                    arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax_cdf.set_xlim(-4, 4)
    ax_cdf.set_ylim(0, 1.05)
    ax_cdf.set_xlabel("$x$")
    ax_cdf.set_ylabel("$F_X(x)$")
    ax_cdf.set_title("（b）累积分布：单调升到 1")
    ax_cdf.grid(True, ls="--", lw=0.6)

    fig.tight_layout()
    return save_svg(fig, "1.32", "gaussian-pdf-cdf", output_dir)


def _binomial(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    n, p = 10, 0.3
    k = np.arange(0, n + 1)
    pmf = np.array([math.comb(n, int(v)) * p**v * (1 - p) ** (n - v) for v in k])
    cdf = np.cumsum(pmf)

    fig, (ax_pmf, ax_cdf) = plt.subplots(1, 2, figsize=(9.6, 4.0))
    ax_pmf.vlines(k, 0, pmf, color=PRIMARY, lw=1.6)
    ax_pmf.plot(k, pmf, "o", color=PRIMARY, ms=5)
    ax_pmf.set_xticks(k)
    ax_pmf.set_xlabel("取值 $k$")
    ax_pmf.set_ylabel("$P(X=k)$")
    ax_pmf.set_title("（a）二项分布 PMF（$n=10,\\ p=0.3$）")
    ax_pmf.grid(True, axis="y", ls="--", lw=0.6)

    ax_cdf.step(k, cdf, where="post", color=SECONDARY, lw=1.8)
    ax_cdf.plot(k, cdf, "o", color=SECONDARY, ms=4)
    ax_cdf.axhline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax_cdf.set_xticks(k)
    ax_cdf.set_ylim(0, 1.08)
    ax_cdf.set_xlabel("取值 $k$")
    ax_cdf.set_ylabel("$F_X(k)$")
    ax_cdf.set_title("（b）对应 CDF：阶梯状累加")
    ax_cdf.grid(True, ls="--", lw=0.6)

    fig.tight_layout()
    return save_svg(fig, "1.32", "binomial-pmf-cdf", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.32）：事件、分布、随机过程与噪声配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save


def _box(ax, cx, cy, w, h, text, edge, face="#FFFFFF", fontsize=8.5):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0.04,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, lw=1.3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _arrow(ax, p0, p1, color="#333333", lw=1.2):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="->", color=color, lw=lw))


def _venn_events(output_dir: Path | None) -> Path:
    """样本空间与事件：相交时减去交集，互斥时直接相加（面积示意）。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.4)
    for ax in (ax0, ax1):
        ax.add_patch(Rectangle((0, 0), 6, 3.4, facecolor="#F7F9FB", edgecolor=GREY, lw=1.2))
        ax.text(5.8, 3.2, r"$\Omega$", ha="right", va="top", fontsize=11, color="#555555")
        ax.set_xlim(-0.1, 6.1)
        ax.set_ylim(-1.0, 3.5)
        ax.set_aspect("equal")
        ax.axis("off")

    ax0.add_patch(Circle((2.35, 1.75), 1.15, facecolor=PRIMARY, alpha=0.25, edgecolor=PRIMARY, lw=1.5))
    ax0.add_patch(Circle((3.65, 1.75), 1.15, facecolor=SECONDARY, alpha=0.25, edgecolor=SECONDARY, lw=1.5))
    ax0.text(1.55, 2.5, "$A$", fontsize=12, color=PRIMARY)
    ax0.text(4.45, 2.5, "$B$", fontsize=12, color=SECONDARY)
    ax0.annotate("重叠区 $A\\cap B$\n被加了两次", xy=(3.0, 1.75), xytext=(3.0, 0.15), ha="center",
                 fontsize=8.5, arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax0.text(0.1, -0.15, "$P(A\\cup B)=P(A)+P(B)-P(A\\cap B)$", fontsize=9.5, ha="left", va="top")
    ax0.set_title("（a）一般情形：有重叠", fontsize=10)

    ax1.add_patch(Circle((1.8, 1.75), 1.0, facecolor=PRIMARY, alpha=0.25, edgecolor=PRIMARY, lw=1.5))
    ax1.add_patch(Circle((4.2, 1.75), 1.0, facecolor=SECONDARY, alpha=0.25, edgecolor=SECONDARY, lw=1.5))
    ax1.text(1.8, 1.75, "$A$", fontsize=12, color=PRIMARY, ha="center", va="center")
    ax1.text(4.2, 1.75, "$B$", fontsize=12, color=SECONDARY, ha="center", va="center")
    ax1.text(3.0, 0.45, "交集为空：$P(A\\cap B)=0$", ha="center", fontsize=8.5, color="#333333")
    ax1.text(0.1, -0.15, "$P(A\\cup B)=P(A)+P(B)$", fontsize=9.5, ha="left", va="top")
    ax1.set_title("（b）互斥：交集为空", fontsize=10)
    return save(fig, "1.32", "venn-events", output_dir)


def _conditional_independence(output_dir: Path | None) -> Path:
    """条件概率把范围缩到 B 内；独立看交集面积是否等于乘积；互斥交集为空。"""
    fig, axes = panel_grid(3, width=3.2, height=3.4)
    for ax in axes:
        ax.add_patch(Rectangle((0, 0), 6, 3.4, facecolor="#F7F9FB", edgecolor=GREY, lw=1.2))
        ax.text(5.8, 3.2, r"$\Omega$", ha="right", va="top", fontsize=10.5, color="#555555")
        ax.set_xlim(-0.1, 6.1)
        ax.set_ylim(-1.05, 3.5)
        ax.set_aspect("equal")
        ax.axis("off")

    ax = axes[0]
    ax.add_patch(Circle((3.75, 1.75), 1.4, facecolor=SECONDARY, alpha=0.22, edgecolor=SECONDARY, lw=1.5))
    ax.add_patch(Circle((2.35, 1.75), 1.05, facecolor=PRIMARY, alpha=0.18, edgecolor=PRIMARY, lw=1.5))
    ax.text(4.85, 2.6, "$B$", fontsize=11.5, color=SECONDARY)
    ax.text(1.35, 2.55, "$A$", fontsize=11.5, color=PRIMARY)
    ax.text(0.1, -0.1, "只看 $B$ 里面：$P(A\\mid B)=\\frac{P(A\\cap B)}{P(B)}$", fontsize=9, ha="left", va="top")
    ax.text(0.1, -0.72, "例：$0.2/0.5=0.4$（原来 $P(A)=0.3$）", fontsize=8.5, ha="left", va="top", color="#333333")
    ax.set_title("（a）条件概率：范围缩到 $B$ 内", fontsize=9.5)

    ax = axes[1]
    ax.add_patch(Circle((2.45, 1.75), 1.15, facecolor=PRIMARY, alpha=0.22, edgecolor=PRIMARY, lw=1.5))
    ax.add_patch(Circle((3.55, 1.75), 1.25, facecolor=SECONDARY, alpha=0.22, edgecolor=SECONDARY, lw=1.5))
    ax.text(1.35, 2.65, "$A$", fontsize=11.5, color=PRIMARY)
    ax.text(4.75, 2.75, "$B$", fontsize=11.5, color=SECONDARY)
    ax.text(0.1, -0.1, "独立：$P(A\\cap B)=P(A)P(B)$", fontsize=9, ha="left", va="top")
    ax.text(0.1, -0.72, "可同时发生，互不影响", fontsize=8.5, ha="left", va="top", color="#333333")
    ax.set_title("（b）独立：交集恰为乘积", fontsize=9.5)

    ax = axes[2]
    ax.add_patch(Circle((1.75, 1.75), 0.95, facecolor=PRIMARY, alpha=0.22, edgecolor=PRIMARY, lw=1.5))
    ax.add_patch(Circle((4.25, 1.75), 0.95, facecolor=SECONDARY, alpha=0.22, edgecolor=SECONDARY, lw=1.5))
    ax.text(1.75, 1.75, "$A$", fontsize=11.5, color=PRIMARY, ha="center", va="center")
    ax.text(4.25, 1.75, "$B$", fontsize=11.5, color=SECONDARY, ha="center", va="center")
    ax.text(0.1, -0.1, "互斥：$P(A\\cap B)=0$", fontsize=9, ha="left", va="top")
    ax.text(0.1, -0.72, "不能同时发生，不是独立", fontsize=8.5, ha="left", va="top", color="#333333")
    ax.set_title("（c）互斥：交集为空", fontsize=9.5)
    return save(fig, "1.32", "conditional-independence", output_dir)


def _bayes_tree(output_dir: Path | None) -> Path:
    """芯片良率与测试结果概率树：0.95/0.05，0.98/0.02，0.05/0.95，后验 0.9974。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    _box(ax, 0.95, 2.5, 1.7, 0.9, "随机抽\n1 颗芯片", "#333333", face="#F4F4F4", fontsize=9)
    _box(ax, 3.55, 3.75, 1.9, 0.95, "好芯片\n先验 0.95", GREEN, face="#E8F5EE", fontsize=9)
    _box(ax, 3.55, 1.25, 1.9, 0.95, "坏芯片\n先验 0.05", ORANGE, face="#FFF4E0", fontsize=9)
    leaves = [
        (4.4, "测为好 0.98", "联合 $0.95\\times0.98=0.931$", ACCENT, "#E8F5EE"),
        (3.15, "测为坏 0.02", "联合 $0.95\\times0.02=0.019$", GREY, "#F4F4F4"),
        (1.85, "测为好 0.05", "联合 $0.05\\times0.05=0.0025$", ACCENT, "#E8F5EE"),
        (0.6, "测为坏 0.95", "联合 $0.05\\times0.95=0.0475$", GREY, "#F4F4F4"),
    ]
    for y, line1, line2, edge, face in leaves:
        _box(ax, 7.2, y, 3.0, 0.85, line1 + "\n" + line2, edge, face=face, fontsize=8.5)
    _arrow(ax, (1.8, 2.75), (2.6, 3.55))
    _arrow(ax, (1.8, 2.25), (2.6, 1.45))
    ax.text(2.12, 3.4, "0.95", fontsize=8.5, color=GREEN)
    ax.text(2.12, 1.6, "0.05", fontsize=8.5, color=ORANGE)
    for x0, y0, y1, lab, c in ((4.5, 3.95, 4.35, "0.98", GREEN), (4.5, 3.55, 3.2, "0.02", GREY),
                               (4.5, 1.45, 1.9, "0.05", ORANGE), (4.5, 1.05, 0.65, "0.95", GREY)):
        _arrow(ax, (x0, y0), (5.65, y1), color=c)
        ax.text(x0 + 0.42, (y0 + y1) / 2 + 0.14, lab, fontsize=8.5, color=c)
    _box(ax, 10.55, 2.5, 3.0, 2.7,
         "测出“好”的总概率\n$0.931+0.0025$\n$=0.9335$\n\n真好（后验）\n$0.931/0.9335$\n$\\approx0.9974$",
         ACCENT, face="#E8F5EE", fontsize=8.0)
    _arrow(ax, (8.7, 4.4), (9.05, 3.4), color=ACCENT)
    _arrow(ax, (8.7, 1.85), (9.05, 1.6), color=ACCENT)
    ax.text(0.05, 0.1, "每层相乘得该路径联合概率；把所有“测为好”的路径加起来作分母", fontsize=8.5, color="#555555")
    ax.set_title("贝叶斯：由“测出好”倒推“真的好”", fontsize=10.5)
    return save(fig, "1.32", "bayes-tree", output_dir)


def _pdf_cdf_area(output_dir: Path | None) -> Path:
    """密度曲线下的区间面积等于概率；分布函数是累计面积，斜率就是密度。"""
    fig, (ax_pdf, ax_cdf) = panel_grid(2, width=4.4, height=3.5)
    x = np.linspace(-3.5, 3.5, 600)
    pdf = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    erf = np.vectorize(math.erf)
    cdf = 0.5 * (1 + erf(x / np.sqrt(2)))
    a, b = -0.5, 1.0
    fa = 0.5 * (1 + math.erf(a / np.sqrt(2)))
    fb = 0.5 * (1 + math.erf(b / np.sqrt(2)))

    mask = (x >= a) & (x <= b)
    ax_pdf.fill_between(x[mask], 0, pdf[mask], color=ACCENT, alpha=0.3)
    ax_pdf.plot(x, pdf, color=PRIMARY, lw=1.8)
    for v in (a, b):
        ax_pdf.axvline(v, color=GREY, ls="--", lw=1.0)
    ax_pdf.text(a - 0.1, 0.12, "$a$", ha="right", fontsize=10)
    ax_pdf.text(b + 0.1, 0.12, "$b$", ha="left", fontsize=10)
    ax_pdf.text(-3.4, 0.43, "面积 $=P(a<X\\leq b)=%.3f$" % (fb - fa), ha="left", va="top", fontsize=8.5, color=ACCENT)
    ax_pdf.set_xlim(-3.5, 3.5)
    ax_pdf.set_ylim(0, 0.46)
    ax_pdf.set_xlabel("$x$")
    ax_pdf.set_ylabel("密度 $f_X(x)$")
    ax_pdf.grid(True, ls="--")
    ax_pdf.set_title("（a）密度：区间下方面积 = 概率", fontsize=10)

    ax_cdf.plot(x, cdf, color=PRIMARY, lw=1.8)
    ax_cdf.axhline(fa, color=GREY, ls=":", lw=0.9)
    ax_cdf.axhline(fb, color=GREY, ls=":", lw=0.9)
    for v in (a, b):
        ax_cdf.axvline(v, color=GREY, ls="--", lw=1.0)
    ax_cdf.text(-3.4, fa + 0.03, "$F_X(a)=%.2f$" % fa, fontsize=8.5, color="#555555")
    ax_cdf.text(-3.4, fb + 0.03, "$F_X(b)=%.2f$" % fb, fontsize=8.5, color="#555555")
    ax_cdf.annotate("", xy=(2.0, fb), xytext=(2.0, fa),
                    arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.3))
    ax_cdf.text(2.12, (fa + fb) / 2, "差 $=%.3f$" % (fb - fa), fontsize=8.5, color=ACCENT, va="center")
    xs = np.linspace(-1.1, 1.1, 50)
    ax_cdf.plot(xs, 0.5 + 0.3989 * xs, color=ORANGE, lw=1.2, ls="--")
    ax_cdf.annotate("切线斜率 = 密度 $f_X(0)$", xy=(0.55, 0.72), xytext=(-3.3, 0.60), fontsize=8.5,
                    color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_cdf.set_xlim(-3.5, 3.5)
    ax_cdf.set_ylim(0, 1.05)
    ax_cdf.set_xlabel("$x$")
    ax_cdf.set_ylabel("累积概率 $F_X(x)$")
    ax_cdf.grid(True, ls="--")
    ax_cdf.set_title("（b）累积：斜率就是密度", fontsize=10)
    return save(fig, "1.32", "pdf-cdf-area", output_dir)


def _gauss_variance_corr(output_dir: Path | None) -> Path:
    """同均值不同方差的高斯，以及 rho=+1、0、-1 的散点对照。"""
    plt = setup_matplotlib()
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 6.0))
    ax = axes[0, 0]
    x = np.linspace(-4, 4, 500)
    for sigma, c, lab in ((0.6, PRIMARY, "$\\sigma=0.6$：瘦高"), (1.6, SECONDARY, "$\\sigma=1.6$：矮胖")):
        ax.plot(x, np.exp(-x ** 2 / (2 * sigma ** 2)) / (np.sqrt(2 * np.pi) * sigma), color=c, lw=1.8, label=lab)
    ax.axvline(0, color=GREY, ls="--", lw=1.0)
    ax.text(-3.85, 0.70, "均值同为 0\n（重心相同）", fontsize=8.5, color="#333333", ha="left", va="top")
    ax.set_xlim(-4, 4)
    ax.set_ylim(0, 0.75)
    ax.set_xlabel("$x$")
    ax.set_ylabel("密度 $f_X(x)$")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.set_title("（a）同均值、不同方差：胖瘦不同", fontsize=10)

    xs = rng.normal(0, 1, 120)
    z = rng.normal(0, 1, 120)
    ys0 = z - np.cov(z, xs)[0, 1] / np.var(xs) * xs
    for ax, yv, title, rho_lab in (
        (axes[0, 1], xs, "（b）$\\rho=+1$：完全正相关", "$\\rho=+1$"),
        (axes[1, 0], ys0, "（c）$\\rho=0$：没有线性关系", "$\\rho=0$"),
        (axes[1, 1], -xs, "（d）$\\rho=-1$：完全负相关", "$\\rho=-1$"),
    ):
        ax.plot(xs, yv, ".", color=PRIMARY, ms=4, alpha=0.7)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.axvline(0, color=GREY, lw=0.8)
        ax.set_xlim(-3.2, 3.2)
        ax.set_ylim(-3.2, 3.2)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("$X$")
        ax.set_ylabel("$Y$")
        ax.grid(True, ls=":")
        ax.text(-3.0, 2.65, rho_lab, fontsize=10, color=SECONDARY)
        ax.set_title(title, fontsize=10)
    return save(fig, "1.32", "gauss-variance-corr", output_dir)


def _common_distributions(output_dir: Path | None) -> Path:
    """均匀、指数、泊松、二项四种常见分布并排对照。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.7)
    ax = axes[0]
    ax.fill_between([0, 1], 0, 1, color=PRIMARY, alpha=0.2, lw=0)
    ax.plot([0, 0, 1, 1], [0, 1, 1, 0], color=PRIMARY, lw=1.8)
    ax.annotate("高 1，宽 1\n面积 = 1", xy=(0.5, 1.0), xytext=(0.55, 1.28), fontsize=8.5, ha="center")
    ax.axvline(0.5, color=GREY, ls="--", lw=1.0)
    ax.text(0.5, 0.25, "均值 0.5", ha="center", fontsize=8.5, color="#555555")
    ax.set_xlim(-0.25, 1.25)
    ax.set_ylim(0, 1.55)
    ax.set_xlabel("$x$")
    ax.set_ylabel("密度 $f(x)$")
    ax.set_title("（a）均匀 $U(0,1)$", fontsize=9.5)
    ax.grid(True, axis="y", ls="--")

    ax = axes[1]
    x = np.linspace(0, 5, 400)
    ax.fill_between(x, 0, np.exp(-x), color=SECONDARY, alpha=0.2, lw=0)
    ax.plot(x, np.exp(-x), color=SECONDARY, lw=1.8)
    ax.axvline(1.0, color=GREY, ls="--", lw=1.0)
    ax.text(1.15, 0.62, "均值 $1/\\lambda=1$", fontsize=8.5, color="#555555")
    ax.text(2.6, 0.2, "在 1 之前已占 63%", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("$x$")
    ax.set_ylabel("密度 $f(x)$")
    ax.set_title("（b）指数 $\\mathrm{Exp}(1)$", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[2]
    lam = 3.0
    k = np.arange(0, 10)
    pmf = np.array([math.exp(-lam) * lam ** int(v) / math.factorial(int(v)) for v in k])
    ax.vlines(k, 0, pmf, color=PRIMARY, lw=1.4)
    ax.plot(k, pmf, "o", color=PRIMARY, ms=4)
    ax.axvline(lam, color=GREY, ls="--", lw=1.0)
    ax.text(-0.4, 0.31, "均值 = 方差 = 3", fontsize=8.5, color="#555555", ha="left", va="top")
    ax.set_xlim(-0.6, 9.6)
    ax.set_ylim(0, 0.32)
    ax.set_xlabel("取值 $k$")
    ax.set_ylabel("$P(X=k)$")
    ax.set_title("（c）泊松 $\\mathrm{Pois}(3)$", fontsize=9.5)
    ax.grid(True, axis="y", ls="--")

    ax = axes[3]
    n, p = 10, 0.3
    k = np.arange(0, n + 1)
    pmf = np.array([math.comb(n, int(v)) * p ** v * (1 - p) ** (n - v) for v in k])
    ax.vlines(k, 0, pmf, color=SECONDARY, lw=1.4)
    ax.plot(k, pmf, "o", color=SECONDARY, ms=4)
    ax.axvline(n * p, color=GREY, ls="--", lw=1.0)
    ax.text(-0.4, 0.34, "均值 $np=3$", fontsize=8.5, color="#555555", ha="left", va="top")
    ax.set_xlim(-0.6, n + 0.6)
    ax.set_ylim(0, 0.35)
    ax.set_xticks(range(0, n + 1, 2))
    ax.set_xlabel("取值 $k$")
    ax.set_ylabel("$P(X=k)$")
    ax.set_title("（d）二项 $B(10,0.3)$", fontsize=9.5)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "1.32", "common-distributions", output_dir)


def _random_process_ensemble(output_dir: Path | None) -> Path:
    """随机过程：一族样本函数；竖切一刀得到随机变量，横看一条是样本函数。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    rng = np.random.default_rng(11)
    t = np.linspace(0, 4, 500)
    curves = []
    for _ in range(6):
        ph = rng.uniform(0, 2 * np.pi, 3)
        x = (0.55 * np.sin(2 * np.pi * 0.45 * t + ph[0])
             + 0.35 * np.sin(2 * np.pi * 1.15 * t + ph[1])
             + 0.2 * np.sin(2 * np.pi * 2.1 * t + ph[2]))
        curves.append(x)
        ax.plot(t, x, color=PRIMARY, lw=1.1, alpha=0.6)
    t1, t2 = 1.4, 2.7
    for tt, lab in ((t1, "$t_1$"), (t2, "$t_2$")):
        ax.axvline(tt, color=ORANGE, ls="--", lw=1.1)
        ax.text(tt, 1.68, lab, ha="center", fontsize=10, color=ORANGE)
    vals1 = [np.interp(t1, t, c) for c in curves]
    vals2 = [np.interp(t2, t, c) for c in curves]
    ax.plot([t1] * len(vals1), vals1, "o", color=SECONDARY, ms=4.5, zorder=5)
    ax.plot([t2] * len(vals2), vals2, "o", color=SECONDARY, ms=4.5, zorder=5)
    ax.plot([t1 - 0.12, t1 + 0.12], [np.mean(vals1)] * 2, color=GREEN, lw=2.4)
    ax.text(t1 - 0.16, np.mean(vals1), "$\\mu_X(t_1)$", ha="right", va="center", fontsize=9, color=GREEN,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.8))
    ax.annotate("固定 $t_1$：6 个样本值构成一个随机变量", xy=(t1, 1.0), xytext=(0.05, 1.82), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("固定一次试验：一条样本函数 $x_i(t)$", xy=(3.3, curves[0][int(3.3 / 4 * 499)]), xytext=(2.0, -1.78),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 4)
    ax.set_ylim(-2.1, 2.0)
    ax.set_xlabel("时间 $t$")
    ax.set_ylabel("取值 $X(t)$")
    ax.grid(True, ls="--")
    ax.set_title("随机过程：一族样本函数；竖切一刀是随机变量", fontsize=10)
    return save(fig, "1.32", "random-process-ensemble", output_dir)


def _wss_ergodic(output_dir: Path | None) -> Path:
    """广义平稳：均值与散布不随时刻变；各态历经：一条长记录的时间平均趋于集合平均。"""
    fig, (ax0, ax1) = panel_grid(2, width=4.4, height=3.4)
    rng = np.random.default_rng(5)
    t = np.linspace(0, 6, 600)
    for _ in range(4):
        ph = rng.uniform(0, 2 * np.pi, 3)
        x = (0.55 * np.sin(2 * np.pi * 0.4 * t + ph[0])
             + 0.3 * np.sin(2 * np.pi * 1.2 * t + ph[1])
             + 0.15 * np.sin(2 * np.pi * 2.3 * t + ph[2]))
        ax0.plot(t, 1.0 + x, color=PRIMARY, lw=1.0, alpha=0.6)
    ax0.axhline(1.0, color=GREEN, lw=1.8, label="均值 $\\mu_X=1$")
    for tt in (1.2, 3.0, 4.8):
        ax0.axvline(tt, color=ORANGE, ls="--", lw=1.0)
        ax0.plot([tt], [1.0], "o", color=GREEN, ms=5)
    ax0.text(3.0, 2.48, "每个时刻的均值、散布都一样", ha="center", fontsize=8.5, color="#333333")
    ax0.set_xlim(0, 6)
    ax0.set_ylim(-0.6, 2.7)
    ax0.set_xlabel("时间 $t$")
    ax0.set_ylabel("$X(t)$")
    ax0.grid(True, ls="--")
    ax0.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax0.set_title("（a）广义平稳：统计特性不随起点变", fontsize=9.5)

    tt = np.linspace(0, 10, 2000)
    noise = rng.normal(0, 1, tt.size)
    kernel = np.ones(40) / 40
    smooth = np.convolve(noise, kernel, mode="same")
    rec = 1.0 + 1.1 * smooth
    run = np.cumsum(rec) / np.arange(1, rec.size + 1)
    ax1.plot(tt, rec, color=PRIMARY, lw=0.7, alpha=0.55, label="一条样本记录 $x(t)$")
    ax1.plot(tt, run, color=ORANGE, lw=1.8, label="时间平均（越算越长）")
    ax1.axhline(1.0, color=GREEN, lw=1.6, ls="--", label="集合平均 $\\mu_X=1$")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(-1.8, 3.2)
    ax1.set_xlabel("时间 $t$")
    ax1.set_ylabel("取值")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title("（b）各态历经：时间平均趋于集合平均", fontsize=9.5)
    return save(fig, "1.32", "wss-ergodic", output_dir)


def _psd_autocorr_pairs(output_dir: Path | None) -> Path:
    """白噪声平谱与冲激自相关、限带噪声矩形谱与 sinc 自相关两两对照。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.7)
    f = np.linspace(-3, 3, 500)
    ax = axes[0]
    ax.plot(f, np.ones_like(f), color=PRIMARY, lw=1.8)
    ax.fill_between(f, 0, np.ones_like(f), color=PRIMARY, alpha=0.18, lw=0)
    ax.text(0, 1.12, "每个频率一样多：$S_X(f)=N_0/2$", ha="center", fontsize=8.5)
    ax.set_xlim(-3, 3)
    ax.set_ylim(0, 1.45)
    ax.set_xlabel("频率 $f$")
    ax.set_ylabel("PSD $S_X(f)$")
    ax.set_title("（a）白噪声：平谱", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[1]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.annotate("", xy=(0, 1.0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.2))
    ax.text(0.25, 0.82, "$R_X(\\tau)=\\frac{N_0}{2}\\delta(\\tau)$", fontsize=9.5, color=SECONDARY)
    ax.text(0.25, 0.42, "只在 $\\tau=0$ 有值：\n不同时刻互不相关", fontsize=8.5, color="#555555")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-0.1, 1.25)
    ax.set_xlabel("时延 $\\tau$")
    ax.set_ylabel("自相关 $R_X(\\tau)$")
    ax.set_title("（b）白噪声：冲激自相关", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[2]
    B = 1.0
    s = np.where(np.abs(f) <= B, 1.0, 0.0)
    ax.plot(f, s, color=PRIMARY, lw=1.8)
    ax.fill_between(f, 0, s, color=PRIMARY, alpha=0.18, lw=0)
    ax.annotate("", xy=(-B, 0.1), xytext=(-B, 1.0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(-B - 0.1, 0.55, "$-B$", ha="right", fontsize=9, color=ORANGE)
    ax.text(B + 0.1, 0.55, "$B$", ha="left", fontsize=9, color=ORANGE)
    ax.text(0, 1.12, "带宽 $2B$ 内为常数，面积 $=N_0B$", ha="center", fontsize=8.5)
    ax.set_xlim(-3, 3)
    ax.set_ylim(0, 1.45)
    ax.set_xlabel("频率 $f$")
    ax.set_ylabel("PSD $S_X(f)$")
    ax.set_title("（c）限带噪声：矩形谱", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[3]
    tau = np.linspace(-2.5, 2.5, 600)
    ax.plot(tau, np.sinc(2 * B * tau), color=SECONDARY, lw=1.8)
    ax.axhline(0, color=GREY, lw=0.8)
    for z in (-1.0, -0.5, 0.5, 1.0):
        ax.axvline(z, color=GREY, ls=":", lw=0.8)
    ax.text(0.95, 0.85, "零点 $\\tau=1/(2B)$", fontsize=8.5, color="#555555", ha="left")
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-0.35, 1.2)
    ax.set_xlabel("时延 $\\tau$")
    ax.set_ylabel("自相关 $R_X(\\tau)$")
    ax.set_title("（d）限带噪声：sinc 自相关", fontsize=9.5)
    ax.grid(True, ls="--")
    return save(fig, "1.32", "psd-autocorr-pairs", output_dir)


def _lti_psd_block(output_dir: Path | None) -> Path:
    """S_X(f) 经 |H(f)|^2 变成 S_Y(f)；输出平均功率是 S_Y 曲线下面积。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplot_mosaic([["top", "top"], ["in", "out"]], figsize=(8.4, 4.8),
                                   gridspec_kw={"height_ratios": [1.0, 2.0]})
    ax_b, ax_in, ax_out = axes["top"], axes["in"], axes["out"]

    ax_b.set_xlim(0, 12)
    ax_b.set_ylim(0, 2)
    ax_b.axis("off")
    _box(ax_b, 1.5, 1.0, 2.6, 0.95, "输入 PSD\n$S_X(f)$", PRIMARY, face="#EAF2F8", fontsize=9.5)
    _box(ax_b, 4.8, 1.0, 2.2, 0.95, "$\\times\\ |H(f)|^2$", ACCENT, face="#E8F5EE", fontsize=10)
    _box(ax_b, 8.2, 1.0, 2.8, 0.95, "输出 PSD\n$S_Y(f)=|H(f)|^2S_X(f)$", SECONDARY, face="#FBE9E3", fontsize=8.5)
    _box(ax_b, 11.0, 1.0, 1.9, 0.95, "平均功率\n$P_Y$ = 面积", ORANGE, face="#FFF4E0", fontsize=8.5)
    for x0, x1 in ((2.85, 3.65), (5.95, 6.75), (9.65, 10.0)):
        _arrow(ax_b, (x0, 1.0), (x1, 1.0), lw=1.4)
    ax_b.set_title("频域：噪声过线性系统，功率谱乘 $|H(f)|^2$", fontsize=10)

    f = np.linspace(-4, 4, 600)
    ax_in.plot(f, np.ones_like(f), color=PRIMARY, lw=1.8)
    ax_in.fill_between(f, 0, np.ones_like(f), color=PRIMARY, alpha=0.18, lw=0)
    ax_in.set_xlim(-4, 4)
    ax_in.set_ylim(0, 1.5)
    ax_in.set_xlabel("频率 $f$（以 $f_c$ 为单位）")
    ax_in.set_ylabel("$S_X(f)$")
    ax_in.grid(True, ls="--")
    ax_in.set_title("输入：白噪声谱是平的", fontsize=9.5)

    h2 = 1.0 / (1.0 + f ** 2)
    ax_out.plot(f, np.ones_like(f), color=GREY, lw=1.2, ls="--", label="输入 $S_X(f)$")
    ax_out.plot(f, h2, color=SECONDARY, lw=1.8, label="输出 $S_Y(f)=|H(f)|^2S_X(f)$")
    ax_out.fill_between(f, 0, h2, color=SECONDARY, alpha=0.2, lw=0)
    ax_out.text(-3.8, 0.75, "曲线下面积 = $P_Y$", ha="left", va="top", fontsize=9, color=SECONDARY)
    ax_out.set_xlim(-4, 4)
    ax_out.set_ylim(0, 1.5)
    ax_out.set_xlabel("频率 $f$（以 $f_c$ 为单位）")
    ax_out.set_ylabel("$S_Y(f)$")
    ax_out.grid(True, ls="--")
    ax_out.legend(frameon=False, fontsize=8, loc="upper right")
    ax_out.set_title("输出：低通 $|H|^2=1/(1+(f/f_c)^2)$ 削掉高频", fontsize=9.5)
    return save(fig, "1.32", "lti-psd-block", output_dir)


def _noise_psd_loglog(output_dir: Path | None) -> Path:
    """双对数坐标：热噪声与散粒噪声是平线，1/f 噪声斜率 -1，交点为转角频率。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    f = np.logspace(0, 7, 500)
    fc = 1e3
    ax.loglog(f, np.ones_like(f), color=PRIMARY, lw=2.0, label="热噪声 $4kTR$：平线")
    ax.loglog(f, np.ones_like(f), color=ORANGE, lw=2.0, ls="--", label="散粒噪声 $2qI$：平线（归一化）")
    ax.loglog(f, fc / f, color=SECONDARY, lw=2.0, label="闪烁噪声 $K/f$：斜率 -1")
    ax.axvline(fc, color=GREY, ls=":", lw=1.1)
    ax.axvspan(1, fc, color=ORANGE, alpha=0.06, lw=0)
    ax.text(fc, 3e3, "转角频率 $f_c$", ha="center", fontsize=9, color="#555555")
    ax.text(1.5, 0.03, "低频：$1/f$ 占主导", fontsize=9, color=SECONDARY)
    ax.text(2e5, 0.03, "高频：白噪声占主导", fontsize=9, color=PRIMARY)
    ax.text(2.5, 2.2, "热噪声与散粒噪声\n与频率无关（白噪声）", fontsize=9, color="#333333")
    ax.text(3e4, 3e-3, "每十倍频程降 10 dB", fontsize=9, color=SECONDARY)
    ax.set_xlim(1, 1e7)
    ax.set_ylim(1e-4, 1e4)
    from matplotlib.ticker import NullFormatter

    ax.set_xticks([1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7])
    ax.set_xticklabels(["1", "10", "100", "1k", "10k", "100k", "1M", "10M"])
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100, 1e3, 1e4])
    ax.set_yticklabels(["1e-4", "1e-3", "1e-2", "1e-1", "1", "10", "100", "1e3", "1e4"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("归一化噪声谱密度（相对平坦区）")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.set_title("双对数坐标：白噪声是平线，$1/f$ 噪声是斜线", fontsize=10)
    return save(fig, "1.32", "noise-psd-loglog", output_dir)


def _friis_cascade(output_dir: Path | None) -> Path:
    """两级级联：F_total = F1 + (F2-1)/G1；对比 G1=100 与 G1=1。"""
    plt = setup_matplotlib()
    fig, (ax_b, ax_bar) = plt.subplots(1, 2, figsize=(9.8, 3.6), gridspec_kw={"width_ratios": [1.55, 1.0]})
    ax_b.set_xlim(0, 10)
    ax_b.set_ylim(0, 3.4)
    ax_b.axis("off")
    ax_b.text(0.05, 1.75, "输入\n$\\mathrm{SNR}_{in}$", ha="left", va="center", fontsize=9)
    _box(ax_b, 2.55, 1.75, 2.3, 1.35, "第一级（前端）\n$G_1=100$\n$F_1=1.5$", PRIMARY, face="#EAF2F8", fontsize=8.5)
    _box(ax_b, 5.55, 1.75, 2.3, 1.35, "第二级\n$G_2=10$\n$F_2=3$", SKY, face="#EAF4FB", fontsize=8.5)
    ax_b.text(8.0, 1.75, "输出\n$\\mathrm{SNR}_{out}$", ha="left", va="center", fontsize=9)
    _arrow(ax_b, (1.05, 1.75), (1.4, 1.75), lw=1.4)
    _arrow(ax_b, (3.75, 1.75), (4.35, 1.75), lw=1.4)
    _arrow(ax_b, (6.75, 1.75), (7.9, 1.75), lw=1.4)
    ax_b.text(5.0, 0.35, "$F_{total}=F_1+\\frac{F_2-1}{G_1}=1.5+\\frac{2}{100}=1.52$（NF 1.82 dB）",
              ha="center", fontsize=9.5, color="#333333")
    ax_b.text(5.0, 2.95, "后级噪声先被前级增益 $G_1$ 压缩 100 倍，只剩 0.02", ha="center", fontsize=9, color=ACCENT)
    ax_b.set_title("两级级联：第一级增益压缩后级噪声贡献", fontsize=10)

    labels = ["$G_1=100$\n（20 dB）", "$G_1=1$\n（0 dB）"]
    stage1 = [1.5, 1.5]
    stage2 = [0.02, 2.0]
    xpos = np.arange(2)
    ax_bar.bar(xpos, stage1, width=0.55, color=PRIMARY, label="第一级自身 $F_1$")
    ax_bar.bar(xpos, stage2, width=0.55, bottom=stage1, color=ORANGE, label="第二级折算 $(F_2-1)/G_1$")
    for i, (a, b) in enumerate(zip(stage1, stage2)):
        total = a + b
        ax_bar.text(i, total + 0.08, "$F_{total}=%.2f$\nNF %.2f dB" % (total, 10 * math.log10(total)),
                    ha="center", fontsize=8.5)
        if b > 0.3:
            ax_bar.text(i, a + b / 2, "%.2f" % b, ha="center", va="center", fontsize=8.5, color="#333333")
    ax_bar.set_xticks(xpos, labels)
    ax_bar.set_ylim(0, 4.4)
    ax_bar.set_ylabel("总噪声系数 $F_{total}$")
    ax_bar.grid(True, axis="y", ls="--")
    ax_bar.legend(frameon=False, fontsize=8, loc="upper left")
    ax_bar.set_title("第一级没增益时，后级噪声全算进来", fontsize=10)
    return save(fig, "1.32", "friis-cascade", output_dir)


def _thermal_noise_example(output_dir: Path | None) -> Path:
    """算一遍：1 kΩ 电阻在 300 K 的噪声等效电路，以及噪声电压随带宽开方增长。"""
    import schemdraw.elements as elm

    fig, (ax_c, ax_b) = panel_grid(2, width=8.8, height=3.4, width_ratios=[1.0, 1.4])

    def noisy_r(d):
        d += elm.Dot(open=True).at((2.6, 1.5))
        d += elm.Line().at((2.6, 1.5)).left().length(0.4)
        d += elm.Resistor().at((2.2, 1.5)).left().length(1.4).label("$R$ = 1 kΩ", loc="top")
        d += elm.Line().at((0.8, 1.5)).left().length(0.5)
        d += elm.SourceV().at((0.3, 1.5)).down().length(1.1).label("$v_n$", loc="bottom")
        d += elm.Line().at((0.3, 0.4)).right().length(2.3)
        d += elm.Dot(open=True).at((2.6, 0.4))

    circuit(ax_c, noisy_r)
    ax_c.set_title("1 kΩ 电阻的噪声等效：$v_n$ 串在电阻上", fontsize=9.5)

    k_b, T, R = 1.38e-23, 300.0, 1000.0
    B = np.linspace(0, 10, 400)
    v = np.sqrt(4 * k_b * T * R * B * 1e6) * 1e6
    ax_b.plot(B, v, color=PRIMARY, lw=1.8, label="$v_{n,rms}=\\sqrt{4kTRB}$")
    for bb, lab, off, ha in ((1.0, "$B=1$ MHz：$4.1\\ \\mu$V", (10, -18), "left"),
                             (10.0, "$B=10$ MHz：$12.9\\ \\mu$V", (-10, 8), "right")):
        vv = np.sqrt(4 * k_b * T * R * bb * 1e6) * 1e6
        ax_b.plot([bb], [vv], "o", color=SECONDARY, ms=6)
        ax_b.annotate(lab, xy=(bb, vv), xytext=off, textcoords="offset points", fontsize=8.5,
                      color=SECONDARY, ha=ha)
    ax_b.set_xlim(0, 10.6)
    ax_b.set_ylim(0, 14.5)
    ax_b.set_xlabel("带宽 $B$ (MHz)")
    ax_b.set_ylabel("噪声电压有效值 ($\\mu$V)")
    ax_b.grid(True, ls="--")
    ax_b.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax_b.set_title("带宽扩大 10 倍，电压只增大 $\\sqrt{10}\\approx3.2$ 倍", fontsize=9.5)
    return save(fig, "1.32", "thermal-noise-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _gaussian(output_dir),
        _binomial(output_dir),
        _venn_events(output_dir),
        _conditional_independence(output_dir),
        _bayes_tree(output_dir),
        _pdf_cdf_area(output_dir),
        _gauss_variance_corr(output_dir),
        _common_distributions(output_dir),
        _random_process_ensemble(output_dir),
        _wss_ergodic(output_dir),
        _psd_autocorr_pairs(output_dir),
        _lti_psd_block(output_dir),
        _noise_psd_loglog(output_dir),
        _friis_cascade(output_dir),
        _thermal_noise_example(output_dir),
    ]
