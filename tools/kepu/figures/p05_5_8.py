"""5.8 多速率信号处理：2 倍抽取的频谱折叠与多相分解结构。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Rectangle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

from common import save_dot
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, dot_graph, flow_nodes, panel_grid, save

CHAPTERS = ["5.8"]


def _decimation_spectrum(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.2))

    ax1.axvspan(0, 2, color=OKABE_ITO["yellow"], alpha=0.18)
    ax1.axvline(2, color=SECONDARY, linestyle="--", linewidth=1.3)
    m, s, _ = ax1.stem([1, 3], [1.0, 0.7], basefmt=" ")
    m.set_color(PRIMARY)
    s.set_color([PRIMARY, OKABE_ITO["grey"]])
    s.set_linewidth(2.0)
    ax1.set_xlim(0, 4.2)
    ax1.set_ylim(0, 1.35)
    ax1.set_xticks([0, 1, 2, 3, 4])
    ax1.set_xlabel("频率 (kHz)，原采样率 $f_s=8$ kHz")
    ax1.set_ylabel("幅度")
    ax1.set_title("抽取前：1 kHz 有用信号与 3 kHz 干扰，先低通到 2 kHz 以内")
    ax1.grid(True, axis="y", linestyle="--")
    ax1.text(2.08, 0.28, "抗混叠低通\n截止 2 kHz", fontsize=9, color=SECONDARY)
    ax1.text(3.0, 0.86, "3 kHz 必须先滤掉", ha="center", fontsize=9,
             color=OKABE_ITO["grey"])
    ax1.text(0.06, 1.18, "通带", fontsize=9, color=OKABE_ITO["grey"])

    m, s, _ = ax2.stem([1], [1.0], basefmt=" ", label="保留的 1 kHz 信号")
    m.set_color(PRIMARY)
    s.set_color(PRIMARY)
    s.set_linewidth(2.0)
    m2, s2, _ = ax2.stem([1.06], [0.7], basefmt=" ",
                         label="3 kHz 折叠到 1 kHz（未滤波）")
    m2.set_color(SECONDARY)
    s2.set_color(SECONDARY)
    s2.set_linewidth(2.0)
    s2.set_linestyle((0, (4, 3)))
    ax2.text(1.18, 0.52, "$3\\,\\mathrm{kHz}\\rightarrow 4-3=1\\,\\mathrm{kHz}$",
             fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 3.2)
    ax2.set_ylim(0, 1.35)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_xlabel("频率 (kHz)，抽取后采样率 4 kHz")
    ax2.set_ylabel("幅度")
    ax2.set_title("抽取后：频谱压缩 2 倍；3 kHz 若无低通就叠到 1 kHz 上")
    ax2.grid(True, axis="y", linestyle="--")
    ax2.legend(loc="lower right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})

    fig.tight_layout()
    return save_svg(fig, "5.8", "decimation-spectrum", output_dir)


def _polyphase(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.annotate("", xy=(0.95, 1.5), xytext=(0.1, 1.5),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(0.05, 1.68, "$x[n]$", fontsize=11)
    ax.add_patch(Circle((1.15, 1.5), 0.18, facecolor="white",
                        edgecolor=OKABE_ITO["black"], linewidth=1.3, zorder=4))
    ax.plot([1.33, 1.62], [1.5, 1.5], color=OKABE_ITO["black"], linewidth=1.2)
    ax.plot([1.62, 1.62], [0.55, 2.45], color=OKABE_ITO["black"],
            linewidth=1.2)
    ax.text(1.15, 1.05, "旋转开关\n（分相）", ha="center", fontsize=9)

    ys = [2.45, 1.5, 0.55]
    labels = ["$E_0(z)$", "$E_1(z)$", "$E_2(z)$"]
    for y, lab in zip(ys, labels):
        ax.annotate("", xy=(2.55, y), xytext=(1.62, y),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY,
                                    linewidth=1.2))
        ax.add_patch(Rectangle((2.55, y - 0.26), 1.05, 0.52,
                               facecolor="#EAF2F8", edgecolor=PRIMARY,
                               linewidth=1.2))
        ax.text(3.08, y, lab, ha="center", va="center", fontsize=10)
        ax.annotate("", xy=(4.55, 1.5), xytext=(3.6, y),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY,
                                    linewidth=1.0,
                                    connectionstyle="arc3,rad=0.08"))
        ax.text(3.85, y + 0.08, "$\\downarrow 3$", fontsize=8.5,
                color=OKABE_ITO["grey"])

    ax.plot([4.55, 4.55], [0.45, 2.55], color=OKABE_ITO["black"],
            linewidth=1.2)
    ax.annotate("", xy=(5.25, 1.5), xytext=(4.55, 1.5),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(5.3, 1.5, "$y[n]$", va="center", fontsize=11)

    ax.text(3.05, 3.05, "先分相，每个子滤波器只处理 1/3 的样本",
            ha="center", fontsize=10, color=ACCENT)
    ax.text(3.05, -0.15, "乘加量约降为原来的 $1/M$，等效于把滤波搬到降采样之后",
            ha="center", fontsize=9.5, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 5.8)
    ax.set_ylim(-0.45, 3.3)
    ax.axis("off")
    ax.set_title("$M=3$ 抽取的多相结构：分相后子滤波器工作在 $f_s/3$")
    fig.tight_layout()

    return save_svg(fig, "5.8", "polyphase-decimation", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.8）：抽取/内插结构、有理数变换、CIC、半带与多级抽取
# ---------------------------------------------------------------------------


def _blk_box(ax, x, y, w, h, text, edge, face="#FFFFFF", fontsize=9.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _blk_arrow(ax, p0, p1, color="#333333", lw=1.3):
    ax.annotate(
        "",
        xy=p1,
        xytext=p0,
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=0, shrinkB=0),
    )


def _decimation_block(output_dir: Path | None = None) -> Path:
    """1.1 抽取器框图 + 时域三步；时域取 fs=8 kHz、1 kHz 正弦，与“走一遍”一致，M=2。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(8.4, 5.8))
    gs = fig.add_gridspec(4, 1, height_ratios=[1.15, 1.0, 1.0, 1.0], hspace=0.6)
    axb = fig.add_subplot(gs[0])
    axb.set_xlim(0, 10)
    axb.set_ylim(0, 1.6)
    axb.axis("off")
    axb.text(0.15, 0.78, "$x[n]$", fontsize=12, va="center")
    _blk_arrow(axb, (0.65, 0.78), (1.0, 0.78))
    _blk_box(axb, 1.0, 0.42, 3.1, 0.72, "抗混叠低通 $h[n]$\n截止 $\\pi/M$", PRIMARY, "#EAF2F8")
    _blk_arrow(axb, (4.1, 0.78), (4.55, 0.78))
    _blk_box(axb, 4.55, 0.42, 1.35, 0.72, "$\\downarrow M$", SECONDARY, "#FDF2E3", fontsize=12)
    _blk_arrow(axb, (5.9, 0.78), (6.35, 0.78))
    axb.text(6.45, 0.78, "$y[n]$", fontsize=12, va="center")
    axb.text(0.35, 0.14, "$f_s$", fontsize=10, color="#444444")
    axb.text(2.55, 0.14, "$f_s$", fontsize=10, color="#444444")
    axb.text(5.2, 0.14, "$f_s/M$", fontsize=10, color="#444444")
    axb.text(7.55, 0.14, "$f_s/M$", fontsize=10, color="#444444")
    axb.text(5.0, 1.42, "M=2 时每 2 个样本取 1 个，采样率减半；先滤掉越界频率，折叠就不会发生",
             ha="center", fontsize=9.5, color="#333333")
    axb.set_title("抽取器：先低通再每隔 M 个取一个", fontsize=10.5)

    n = np.arange(12)
    x = np.cos(2 * np.pi * n / 8)
    ax1 = fig.add_subplot(gs[1])
    ax2 = fig.add_subplot(gs[2])
    ax3 = fig.add_subplot(gs[3])

    ax1.vlines(n, 0, x, color=PRIMARY, lw=1.4)
    ax1.plot(n, x, "o", color=PRIMARY, ms=4)
    ax1.set_title("原样本 $x[n]$（$f_s=8$ kHz）：1 kHz 正弦每周期 8 点", fontsize=9.5, loc="left")

    ax2.vlines(n, 0, x, color=SKY, lw=1.4)
    ax2.plot(n, x, "o", color=SKY, ms=4)
    ax2.plot(n[::2], x[::2], "o", mfc="none", mec=ORANGE, ms=10, mew=1.6)
    ax2.set_title("低通后（仍 $f_s=8$ kHz）：3 kHz 干扰被压掉，1 kHz 不变；橙圈是保留的样本",
                  fontsize=9.5, loc="left")

    ax3.vlines(n[::2], 0, x[::2], color=SECONDARY, lw=1.6)
    ax3.plot(n[::2], x[::2], "o", color=SECONDARY, ms=5)
    ax3.set_xticks(n[::2], [str(k) for k in range(6)])
    ax3.set_title("抽取后 $y[k]=x[2k]$（$f_s/M=4$ kHz）：只留下 6 个样本", fontsize=9.5, loc="left")

    for ax in (ax1, ax2, ax3):
        ax.axhline(0, color=GREY, lw=0.6)
        ax.set_xlim(-0.5, 11.5)
        ax.set_ylim(-1.25, 1.25)
        ax.set_yticks([-1, 0, 1])
        ax.grid(True, axis="y", ls="--")
    ax3.set_xlabel("样本序号（抽取后按 k 重新编号）")
    return save(fig, "5.8", "decimation-block", output_dir)


def _rational_lm(output_dir: Path | None = None) -> Path:
    """1.3 有理数倍率 L/M：先补零升 L 倍，低通取 min(π/L, π/M)，再抽 M 倍。"""
    nodes = flow_nodes([
        ("x", "x[n]\n采样率 f_s", "start"),
        ("up", "内插 L 倍\n补 L-1 个 0\n采样率 L·f_s", "box"),
        ("lp", "低通 h[n]\n截止 min(π/L, π/M)\nL 防镜像，M 防混叠", "box"),
        ("dn", "抽取 M 倍\n每 M 个取 1 个\n采样率 (L/M)·f_s", "box"),
        ("y", "y[m]\n采样率 (L/M)·f_s", "end"),
    ])
    edges = [("x", "up"), ("up", "lp"), ("lp", "dn"), ("dn", "y")]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.5", "nodesep": "0.35",
            "label": "有理数倍率 L/M：先补零升到 L 倍，再低通整形，最后抽取 M 倍\\n"
                     "例：L=3、M=2 时，输出采样率为 1.5 f_s",
            "labelloc": "t", "fontsize": "12", "fontname": "WenQuanYi Zen Hei",
        },
    )
    return save_dot(dot, "5.8", "rational-lm", output_dir)


def _filter_order(output_dir: Path | None = None) -> Path:
    """1.4 四联对比：抽取/内插的滤波器放置顺序（正确 vs 错误）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=2.1)
    cases = [
        (axes[0], "抽取：先低通再抽取（正确）", GREEN,
         ["低通\n截止 $\\pi/M$", "$\\downarrow M$"],
         "先压掉越界频率再丢样本\n不会混叠，只需算 1/M 的输出"),
        (axes[1], "抽取：先抽取再低通（错误）", SECONDARY,
         ["$\\downarrow M$", "低通\n截止 $\\pi/M$"],
         "高频已折回低频，后级滤不掉\n被丢掉的样本还白算"),
        (axes[2], "内插：先补零再滤波（正确）", GREEN,
         ["$\\uparrow L$\n补零", "低通\n去镜像"],
         "低通只在有效样本间插值\n补零产生的 L-1 份镜像被压掉"),
        (axes[3], "内插：先滤波再补零（错误）", SECONDARY,
         ["低通", "$\\uparrow L$\n补零"],
         "原信号没有镜像可滤\n补零后又生新镜像，没人处理"),
    ]
    for ax, title, color, boxes, note in cases:
        face = "#EAF2F8" if color == GREEN else "#FDF2E3"
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 2.6)
        ax.axis("off")
        ax.set_title(title, fontsize=9.8, color=color)
        ax.text(0.15, 1.32, "$x[n]$", fontsize=10, va="center")
        _blk_arrow(ax, (0.65, 1.32), (1.05, 1.32))
        _blk_box(ax, 1.05, 0.98, 2.35, 0.68, boxes[0], color, face, fontsize=8.8)
        _blk_arrow(ax, (3.4, 1.32), (3.85, 1.32))
        _blk_box(ax, 3.85, 0.98, 2.35, 0.68, boxes[1], color, face, fontsize=8.8)
        _blk_arrow(ax, (6.2, 1.32), (6.65, 1.32))
        ax.text(6.75, 1.32, "$y[n]$", fontsize=10, va="center")
        ax.text(0.15, 0.35, note, fontsize=8.2, color="#333333")
    return save(fig, "5.8", "filter-order-compare", output_dir)


def _walk_8k_4k(output_dir: Path | None = None) -> Path:
    """走一遍：8 kHz（1 kHz 有用 + 3 kHz 干扰）抽到 4 kHz，截止 2 kHz 低通压掉 3 kHz。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.6, 5.8))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.95], hspace=0.55, wspace=0.32)
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[0, 2])
    ax3 = fig.add_subplot(gs[1, :])

    ax0.vlines([1], 0, [1.0], color=PRIMARY, lw=2.2)
    ax0.plot([1], [1.0], "o", color=PRIMARY, ms=5)
    ax0.plot([3, 3], [0, 0.7], ls="--", color=SECONDARY, lw=2.0)
    ax0.plot([3], [0.7], "o", color=SECONDARY, ms=5)
    ax0.axvspan(2, 4.2, color=ORANGE, alpha=0.12, lw=0)
    ax0.axvline(2, color=ORANGE, ls="--", lw=1.2)
    ax0.axvline(4, color=GREY, ls=":", lw=1.0)
    ax0.text(1.08, 1.07, "1 kHz 有用", fontsize=8.5, color=PRIMARY)
    ax0.text(3.06, 0.76, "3 kHz 干扰", fontsize=8.5, color=SECONDARY)
    ax0.text(2.08, 0.92, "2 kHz 以上\n会折回", fontsize=8.2, color=ORANGE)
    ax0.text(3.98, 1.18, "原 $f_s/2=4$ kHz", fontsize=7.8, color="#555555", ha="right")
    ax0.set_xlim(0, 4.2)
    ax0.set_ylim(0, 1.35)
    ax0.set_xlabel("频率 (kHz)")
    ax0.set_ylabel("幅度")
    ax0.set_title("输入（$f_s=8$ kHz）：1 kHz + 3 kHz", fontsize=9.8)
    ax0.grid(True, axis="y", ls="--")

    f = np.linspace(0, 4, 400)
    H = np.where(f < 1.8, 1.0, np.where(f < 2.2, (2.2 - f) / 0.4, 0.0))
    ax1.plot(f, H, color=PRIMARY, lw=2.0)
    ax1.fill_between(f, 0, H, color=PRIMARY, alpha=0.12)
    ax1.axvspan(2.0, 4.2, color=ORANGE, alpha=0.12, lw=0)
    ax1.axvline(2.0, color=ORANGE, ls="--", lw=1.2)
    ax1.text(0.15, 0.78, "低通 $|H(f)|$\n截止 2 kHz", fontsize=8.5, color=PRIMARY)
    ax1.text(2.1, 0.5, "3 kHz 被压到 0", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(0, 4.2)
    ax1.set_ylim(0, 1.15)
    ax1.set_xlabel("频率 (kHz)")
    ax1.set_ylabel("增益")
    ax1.set_title("第二步：截止 2 kHz 的低通", fontsize=9.8)
    ax1.grid(True, axis="y", ls="--")

    ax2.vlines([1], 0, [1.0], color=PRIMARY, lw=2.2)
    ax2.plot([1], [1.0], "o", color=PRIMARY, ms=5)
    ax2.plot([1.08, 1.08], [0, 0.7], ls="--", color=SECONDARY, lw=1.5)
    ax2.plot([1.08], [0.7], "o", color=SECONDARY, ms=4)
    ax2.text(1.15, 0.42, "若不滤波\n3 kHz 折到 1 kHz", fontsize=8.0, color=SECONDARY)
    ax2.text(0.15, 1.14, "抽取后（$f_s'=4$ kHz）\n只剩 1 kHz", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(0, 2.2)
    ax2.set_ylim(0, 1.35)
    ax2.set_xlabel("频率 (kHz)")
    ax2.set_title("输出：3 kHz 已滤除，不折叠", fontsize=9.8)
    ax2.grid(True, axis="y", ls="--")

    n = np.arange(8)
    x = np.cos(2 * np.pi * n / 8)
    ax3.vlines(n, 0, x, color=PRIMARY, lw=1.4, alpha=0.45)
    ax3.plot(n, x, "o", color=PRIMARY, ms=4, alpha=0.6, label="原样本（$f_s=8$ kHz）")
    ax3.vlines(n[::2], 0, x[::2], color=SECONDARY, lw=2.2)
    ax3.plot(n[::2], x[::2], "o", color=SECONDARY, ms=6, label="保留的 $x[2k]$（$f_s'=4$ kHz）")
    ax3.annotate("每 2 个取 1 个", xy=(2, x[2]), xytext=(2.35, 0.55), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.set_xlim(-0.5, 7.5)
    ax3.set_ylim(-1.25, 1.25)
    ax3.set_xticks(n)
    ax3.set_xlabel("原样本序号 n（1 kHz 正弦在 8 kHz 下每周期 8 点）")
    ax3.set_ylabel("幅度")
    ax3.set_title("时域：抽取后每周期只剩 4 个点（对应 4 kHz）", fontsize=9.8)
    ax3.grid(True, ls="--")
    ax3.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=8)

    fig.suptitle("走一遍：8 kHz 含 1 kHz + 3 kHz，用 M=2 抽到 4 kHz", fontsize=11.5)
    return save(fig, "5.8", "walk-8k-4k", output_dir)


def _cic_response(output_dir: Path | None = None) -> Path:
    """3.1 CIC 结构（N 级积分 -> M 倍抽取 -> N 级梳状）与 sinc 幅频（D=1，M=4，N=1~5）。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(8.8, 6.0))
    gs = fig.add_gridspec(2, 1, height_ratios=[0.85, 1.15], hspace=0.45)
    axs = fig.add_subplot(gs[0])
    axf = fig.add_subplot(gs[1])

    axs.set_xlim(0, 10)
    axs.set_ylim(0, 2.0)
    axs.axis("off")
    axs.text(0.15, 1.0, "$x[n]$", fontsize=11, va="center")
    _blk_arrow(axs, (0.65, 1.0), (1.0, 1.0))
    _blk_box(axs, 1.0, 0.45, 2.9, 1.1, "$\\left(\\frac{1}{1-z^{-1}}\\right)^N$\n积分器 N 级\n高速率 $f_s$",
             PRIMARY, "#EAF2F8", fontsize=8.8)
    _blk_arrow(axs, (3.9, 1.0), (4.35, 1.0))
    _blk_box(axs, 4.35, 0.55, 1.25, 0.9, "$\\downarrow M$", SECONDARY, "#FDF2E3", fontsize=12)
    _blk_arrow(axs, (5.6, 1.0), (6.05, 1.0))
    _blk_box(axs, 6.05, 0.45, 2.9, 1.1, "$\\left(1-z^{-DM}\\right)^N$\n梳状器 N 级\n低速率 $f_s/M$",
             GREEN, "#E8F5EE", fontsize=8.8)
    _blk_arrow(axs, (8.95, 1.0), (9.35, 1.0))
    axs.text(9.45, 1.0, "$y[m]$", fontsize=11, va="center")
    axs.text(5.0, 0.08, "$H(z)=\\left(\\frac{1-z^{-DM}}{1-z^{-1}}\\right)^N$，全程只有加/减法",
             ha="center", fontsize=10, color="#333333")
    axs.set_title("CIC 结构：高速积分 $\\to$ 抽取 M 倍 $\\to$ 低速梳状，无乘法器", fontsize=10.5)

    f = np.linspace(1e-4, 0.5, 2000)
    M, D = 4, 1
    mag = np.abs(np.sin(np.pi * f * D * M) / (M * D * np.sin(np.pi * f * D)))
    colors = {1: SKY, 2: GREEN, 3: ORANGE, 4: PURPLE, 5: PRIMARY}
    for N in range(1, 6):
        H = np.maximum(mag, 1e-6) ** N
        axf.plot(f, 20 * np.log10(H), color=colors[N], lw=1.7, label="N=%d" % N)
    axf.axvspan(0, 0.125, color=PRIMARY, alpha=0.07, lw=0)
    axf.axvline(0.125, color=ORANGE, ls="--", lw=1.1)
    axf.plot([0.125, 0.125], [-3.70, -18.5], "o", color=ORANGE, ms=5)
    axf.text(0.005, -31, "通带边 0.125：\nN=1 -3.7 dB\nN=5 -18.5 dB", fontsize=8.2, color=ORANGE)
    axf.text(0.30, -6.5, "后级补偿 FIR\n把通带下垂抬平", fontsize=8.5, color="#333333")
    axf.set_xlim(0, 0.5)
    axf.set_ylim(-80, 3)
    axf.set_xticks([0, 0.125, 0.25, 0.375, 0.5],
                   ["0", "0.125\n$f_s/(2M)$", "0.25", "0.375", "0.5"])
    axf.set_xlabel("归一化频率 $f/f_s$")
    axf.set_ylabel("归一化幅度 (dB)")
    axf.set_title("幅频呈 sinc 形（D=1，M=4）：N 越大阻带越陡，通带下垂也越重", fontsize=10)
    axf.grid(True, ls="--")
    axf.legend(loc="lower left", ncol=1, frameon=False, fontsize=8.3)
    return save(fig, "5.8", "cic-response", output_dir)


def _halfband_filter(output_dir: Path | None = None) -> Path:
    """3.2 半带滤波器：9 抽头零相位系数（h0=0.25, h±1=0.15, h±3=-0.025，其余 0），幅频关于 π/2 镜像。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)

    k = np.arange(-4, 5)
    h = np.zeros_like(k, dtype=float)
    h[k == 0] = 0.25
    h[np.abs(k) == 1] = 0.15
    h[np.abs(k) == 3] = -0.025
    nz = h != 0
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.vlines(k[nz], 0, h[nz], color=PRIMARY, lw=1.8)
    ax1.plot(k[nz], h[nz], "o", color=PRIMARY, ms=5)
    ax1.plot(k[~nz], h[~nz], "o", mfc="white", mec=GREY, ms=7)
    ax1.text(4.5, 0.30, "$2\\sum_k h[k]=1$", fontsize=9, color="#333333", ha="right")
    ax1.annotate("h[0]=0.25", xy=(0, 0.25), xytext=(-2.6, 0.285), fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("h[±1]=0.15", xy=(1, 0.15), xytext=(1.35, 0.22), fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("h[±3]=-0.025", xy=(3, -0.025), xytext=(1.15, -0.07), fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("偶数位除中心为 0\n$h[\\pm 2]=h[\\pm 4]=0$", xy=(-2, 0), xytext=(-4.4, -0.075),
                 fontsize=8.0, color="#555555",
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax1.set_xlim(-4.6, 4.6)
    ax1.set_ylim(-0.095, 0.325)
    ax1.set_xticks(k)
    ax1.set_xlabel("抽头序号 k（以中心为 0）")
    ax1.set_ylabel("系数 h[k]")
    ax1.set_title("半带 FIR 系数：偶数位除中心外全为 0", fontsize=10)
    ax1.grid(True, axis="y", ls="--")

    w = np.linspace(0, np.pi, 800)
    H = 0.25 + 0.3 * np.cos(w) - 0.05 * np.cos(3 * w)
    mag = 2 * H
    x = w / np.pi
    ax2.plot(x, mag, color=PRIMARY, lw=2.0)
    ax2.axvspan(0, 0.4, color=PRIMARY, alpha=0.07, lw=0)
    ax2.axvspan(0.6, 1.0, color=SECONDARY, alpha=0.07, lw=0)
    ax2.axvline(0.5, color=GREY, ls="--", lw=1.0)
    ax2.axhline(0.5, color=GREY, ls=":", lw=0.8)
    ax2.plot([0.4, 0.6], [0.7663, 0.2337], "o", color=SECONDARY, ms=5)
    ax2.annotate("通带边 0.4π\n|H|=0.77", xy=(0.4, 0.7663), xytext=(0.04, 0.84),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("阻带边 0.6π\n|H|=0.23", xy=(0.6, 0.2337), xytext=(0.62, 0.06),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.52, 0.62, "π/2 处 0.5\n（-6 dB）", fontsize=8.3, color="#333333")
    ax2.text(0.02, 0.62, "通带", fontsize=8.5, color="#444444")
    ax2.text(0.89, 0.62, "阻带", fontsize=8.5, color="#444444")
    ax2.text(0.5, 0.98, "镜像互补：$|H(\\omega)|+|H(\\pi-\\omega)|=1$",
             ha="center", fontsize=8.3, color="#333333")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1.05)
    ax2.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0.25π", "0.5π", "0.75π", "π"])
    ax2.set_xlabel("数字角频率 $\\omega$（以 π 为单位）")
    ax2.set_ylabel("归一化幅度 |H|")
    ax2.set_title("幅频：通带边与阻带边关于 π/2 镜像", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.8", "halfband-filter", output_dir)


def _multistage_64(output_dir: Path | None = None) -> Path:
    """4. 64:1 多级抽取示意：五级半带 + 末级多相。抽头数为工程示意值；
    单级阶数按 A_s=60 dB、过渡带 0.1 MHz/64 MHz 估算 N≈(60-8)/(2.285*2π*0.1/64)≈2300；
    乘法率按各级抽取前速率（直接型）估算：11*64+11*32+15*16+19*8+23*4+63*2≈1.67 GMAC/s，
    单级 2300*64≈147 GMAC/s。"""
    nodes = flow_nodes([
        ("in", "输入\n64 MHz", "start"),
        ("hb1", "半带 HB1（M=2）\n64 到 32 MHz\n11 抽头 @64 MHz", "box"),
        ("hb2", "半带 HB2（M=2）\n32 到 16 MHz\n11 抽头 @32 MHz", "box"),
        ("hb3", "半带 HB3（M=2）\n16 到 8 MHz\n15 抽头 @16 MHz", "box"),
        ("hb4", "半带 HB4（M=2）\n8 到 4 MHz\n19 抽头 @8 MHz", "box"),
        ("hb5", "半带 HB5（M=2）\n4 到 2 MHz\n23 抽头 @4 MHz", "box"),
        ("fin", "末级多相 FIR（M=2）\n2 到 1 MHz\n63 抽头 @2 MHz", "box"),
        ("out", "输出\n1 MHz", "end"),
    ])
    edges = [("in", "hb1"), ("hb1", "hb2"), ("hb2", "hb3"), ("hb3", "hb4"),
             ("hb4", "hb5"), ("hb5", "fin"), ("fin", "out")]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.35", "nodesep": "0.3",
            "label": "64:1 多级抽取：五级半带 + 末级多相，逐级把采样率减半\\n"
                     "总抽头约 142（单级 64:1 约 2300）；按直接型、抽取前速率估算：\\n"
                     "多级合计约 1.7 GMAC/s，单级约 147 GMAC/s（约为 1/88）",
            "labelloc": "t", "fontsize": "11", "fontname": "WenQuanYi Zen Hei",
        },
    )
    return save_dot(dot, "5.8", "multistage-64", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _decimation_spectrum(output_dir),
        _polyphase(output_dir),
        _decimation_block(output_dir),
        _rational_lm(output_dir),
        _filter_order(output_dir),
        _walk_8k_4k(output_dir),
        _cic_response(output_dir),
        _halfband_filter(output_dir),
        _multistage_64(output_dir),
    ]
