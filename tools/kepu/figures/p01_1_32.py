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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_gaussian(output_dir), _binomial(output_dir)]
