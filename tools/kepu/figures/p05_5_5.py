"""5.5 快速傅里叶变换：8 点 DIT 蝶形流图与奇偶分解频谱。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)
from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, plt_rect, save

CHAPTERS = ["5.5"]

_N = 8
_BITREV = [0, 4, 2, 6, 1, 5, 3, 7]


def _dit_butterfly(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    colors = [OKABE_ITO["grey"], PRIMARY, SECONDARY, ACCENT]
    stage_names = ["位反转输入", "第 1 级", "第 2 级", "第 3 级（输出）"]

    for x in range(4):
        for i in range(_N):
            ax.add_patch(
                Circle((x, _N - 1 - i), 0.07, facecolor="white",
                       edgecolor=OKABE_ITO["black"], linewidth=1.0, zorder=4)
            )

    for s in range(3):
        span = 2 ** s
        for group in range(0, _N, 2 * span):
            for i in range(group, group + span):
                j = i + span
                y1, y2 = _N - 1 - i, _N - 1 - j
                for (ya, yb) in ((y1, y1), (y1, y2), (y2, y1), (y2, y2)):
                    ax.plot([s, s + 1], [ya, yb], color=colors[s + 1],
                            linewidth=1.1, alpha=0.75, zorder=2)

    for i in range(_N):
        ax.text(-0.22, _N - 1 - i, f"$x[{_BITREV[i]}]$",
                ha="right", va="center", fontsize=9)
        ax.text(3.22, _N - 1 - i, f"$X[{i}]$",
                ha="left", va="center", fontsize=9)

    for x, name in enumerate(stage_names):
        ax.text(x, -1.05, name, ha="center", va="top", fontsize=10)

    ax.annotate("每个蝶形：\n$A=P+WQ$\n$B=P-WQ$",
                xy=(2.5, 3.5), xytext=(3.45, 1.6), fontsize=9.5,
                color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.2))
    ax.text(1.5, -0.45, "跨距 1", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(2.5, -0.45, "跨距 2", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(3.5, -0.45, "跨距 4", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])

    ax.set_xlim(-0.95, 4.35)
    ax.set_ylim(-1.55, 7.65)
    ax.axis("off")
    ax.set_title("8 点按时间抽取 FFT：输入位反转，3 级蝶形，输出自然序")
    fig.tight_layout()

    return save_svg(fig, "5.5", "fft-butterfly-flow", output_dir)


def _spectrum_split(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    x = np.arange(1, 9, dtype=float)
    n = np.arange(_N)
    X = np.array([np.sum(x * np.exp(-1j * 2 * np.pi * k * n / _N)) for k in range(_N)])
    even, odd = x[0::2], x[1::2]
    k4 = np.arange(4)
    E = np.array([np.sum(even * np.exp(-1j * 2 * np.pi * k * k4 / 4)) for k in range(4)])
    O = np.array([np.sum(odd * np.exp(-1j * 2 * np.pi * k * k4 / 4)) for k in range(4)])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.4))

    m1, s1, _ = ax1.stem(n[0::2], even, basefmt=" ", label="偶序列 $x[0,2,4,6]$")
    m1.set_color(PRIMARY)
    s1.set_color(PRIMARY)
    s1.set_linewidth(1.6)
    m2, s2, _ = ax1.stem(n[1::2], odd, basefmt=" ", label="奇序列 $x[1,3,5,7]$")
    m2.set_color(SECONDARY)
    s2.set_color(SECONDARY)
    s2.set_linewidth(1.6)
    ax1.legend(loc="upper left", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})
    ax1.set_xticks(n)
    ax1.set_xlim(-0.6, _N - 0.4)
    ax1.set_ylim(0, 9.5)
    ax1.set_xlabel("样本序号 $n$")
    ax1.set_ylabel("$x[n]$")
    ax1.set_title("时域：偶数下标 $x[0,2,4,6]$ 与奇数下标 $x[1,3,5,7]$ 各成一路")
    ax1.grid(True, axis="y", linestyle="--")
    for i, v in enumerate(x):
        ax1.text(i, v + 0.3, f"{v:.0f}", ha="center", fontsize=8.5)
    ax1.text(4.35, 8.7, "两路各做 $N/2=4$ 点 DFT，再用蝶形合并",
             fontsize=9, color=OKABE_ITO["grey"])

    m, s, _ = ax2.stem(k4 - 0.12, np.abs(E), basefmt=" ",
                       label="$|E[k]|$：偶序列 4 点 DFT")
    m.set_color(PRIMARY)
    s.set_color(PRIMARY)
    m, s, _ = ax2.stem(k4 + 0.12, np.abs(O), basefmt=" ",
                       label="$|O[k]|$：奇序列 4 点 DFT")
    m.set_color(SECONDARY)
    s.set_color(SECONDARY)
    m, s, _ = ax2.stem(k4 + 0.34, np.abs(X[:4]) * 0.62, basefmt=" ",
                       label="$|X[k]|$（归一化显示）")
    m.set_color(ACCENT)
    s.set_color(ACCENT)
    s.set_linewidth(1.2)
    ax2.set_xticks(k4)
    ax2.set_xlim(-0.6, 3.7)
    ax2.set_ylim(0, 24)
    ax2.set_xlabel("子频谱序号 $k$")
    ax2.set_ylabel("幅度")
    ax2.set_title("频域：$X[k]=E[k]+W_8^kO[k]$，$X[k+4]=E[k]-W_8^kO[k]$")
    ax2.grid(True, axis="y", linestyle="--")
    ax2.legend(loc="upper right", frameon=False,
               prop={"family": FONT_FAMILY, "size": 8.5})
    ax2.annotate("同一个 $E[k],O[k]$ 算出两个输出频点",
                 xy=(0.12, 20), xytext=(1.05, 21.5), fontsize=9,
                 color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.1))
    fig.tight_layout()

    return save_svg(fig, "5.5", "fft-spectrum-split", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.5）：复杂度、位反转、DIT/DIF、快速卷积、实数打包、算例
# ---------------------------------------------------------------------------


def _fft_complexity(output_dir: Path | None = None) -> Path:
    """N=16..4096 直接 DFT 与基-2 FFT 的复数乘法次数（双对数坐标）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=4.0)
    n = 2 ** np.arange(4, 13)
    dft = n ** 2
    fft = n / 2 * np.log2(n)
    ax.loglog(n, dft, "o-", color=SECONDARY, lw=1.8, ms=5, label=r"直接 DFT：$N^2$")
    ax.loglog(n, fft, "s-", color=PRIMARY, lw=1.8, ms=5,
              label=r"基-2 FFT：$\frac{N}{2}\log_2 N$")
    for n0, lab in ((16, "快 8 倍"), (256, "快 64 倍"), (1024, "快 205 倍"), (4096, "快 682 倍")):
        d = n0 ** 2
        f = n0 / 2 * np.log2(n0)
        ax.plot([n0, n0], [f, d], ls=":", color=GREY, lw=1.0)
        ax.text(n0, np.sqrt(f * d), lab, ha="center", va="center", fontsize=8.5,
                color="#333333", bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_xlim(12, 5500)
    ax.set_xlabel("点数 $N$（对数刻度）")
    ax.set_ylabel("复数乘法次数（对数刻度）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False)
    ax.set_title("乘法次数：点数越大，FFT 的优势越夸张", fontsize=10)
    return save(fig, "5.5", "fft-complexity", output_dir)


def _fft_bitrev_inplace(output_dir: Path | None = None) -> Path:
    """N=8 位反转重排连线与三级原位计算的存储内容变化。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch

    fig = plt.figure(figsize=(8.6, 7.0))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.15, 1.0], hspace=0.35)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # 上：原下标 n 与重排后位置 rev(n) 的连线
    def rev3(i: int) -> int:
        return int(f"{i:03b}"[::-1], 2)

    for i in range(8):
        y = 7 - i
        r = rev3(i)
        ax1.text(0.14, y, f"n={i}  {i:03b}", ha="center", va="center", fontsize=9)
        ax1.text(0.86, 7 - r, f"位置 {r}  {r:03b}", ha="center", va="center", fontsize=9)
        color = ORANGE if i == 1 else PRIMARY
        ax1.plot([0.26, 0.74], [y, 7 - r], color=color, lw=1.8 if i == 1 else 1.1,
                 alpha=0.9 if i == 1 else 0.5, zorder=3 if i == 1 else 1)
    ax1.text(0.14, 8.05, "原下标 n（二进制）", ha="center", va="bottom", fontsize=9.5)
    ax1.text(0.86, 8.05, "重排后位置（二进制）", ha="center", va="bottom", fontsize=9.5)
    ax1.text(0.5, -1.05, r"例：$n=1$（001）倒序为 100，即位置 4，所以 $x[1]$ 放到位置 4",
             ha="center", va="center", fontsize=9, color="#333333")
    ax1.set_xlim(0.0, 1.0)
    ax1.set_ylim(-1.45, 8.75)
    ax1.axis("off")
    ax1.set_title("N=8 位反转：把原下标 n 的样本放到倒序地址 rev(n)", fontsize=10)

    # 下：原位计算时存储内容逐级变化（x=[1,2,3,4,1,2,3,4]）
    cols = [
        ("初始自然序", ["1", "2", "3", "4", "1", "2", "3", "4"], "#F4F4F4", GREY),
        ("位反转后", ["1", "1", "3", "3", "2", "2", "4", "4"], "#EAF2F8", PRIMARY),
        ("第 1 级后", ["2", "0", "6", "0", "4", "0", "8", "0"], "#FDF2E9", ORANGE),
        ("第 2 级后", ["8", "0", "-4", "0", "12", "0", "-4", "0"], "#E8F5EE", GREEN),
        ("第 3 级后", ["20", "0", "-4+4j", "0", "-4", "0", "-4-4j", "0"], "#FFF4E0", SECONDARY),
    ]
    for c, (name, vals, face, edge) in enumerate(cols):
        x = float(c)
        ax2.text(x, 8.25, name, ha="center", va="bottom", fontsize=9.5, color=edge)
        for r, v in enumerate(vals):
            y = 7 - r
            ax2.add_patch(FancyBboxPatch((x - 0.42, y - 0.31), 0.84, 0.62,
                                         boxstyle="round,pad=0.02,rounding_size=0.06",
                                         facecolor=face, edgecolor=edge, lw=0.9))
            ax2.text(x, y, v, ha="center", va="center", fontsize=9)
    for r in range(8):
        ax2.text(-0.62, 7 - r, f"位置 {r}", ha="right", va="center", fontsize=8.5, color="#555555")
    ax2.text(2.0, -1.05, "原位：每一级的蝶形结果直接写回原来的 8 个存储单元",
             ha="center", va="center", fontsize=9, color="#333333")
    ax2.set_xlim(-1.05, 4.55)
    ax2.set_ylim(-1.55, 8.95)
    ax2.axis("off")
    ax2.set_title("三级原位计算：存储内容逐级变化（以 $x=[1,2,3,4,1,2,3,4]$ 为例）",
                  fontsize=10)
    return save(fig, "5.5", "fft-bitrev-inplace", output_dir)


def _fft_dit_dif(output_dir: Path | None = None) -> Path:
    """8 点 DIT 与 DIF 流图并排：输入输出顺序与蝶形跨距镜像。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.6)
    n = 8

    def draw(ax, spans, left_labels, right_labels, title):
        colors = [GREY, PRIMARY, SECONDARY, ACCENT]
        for x in range(4):
            for i in range(n):
                ax.add_patch(Circle((x, n - 1 - i), 0.07, facecolor="white",
                                    edgecolor=OKABE_ITO["black"], linewidth=1.0, zorder=4))
        for s in range(3):
            span = spans[s]
            for group in range(0, n, 2 * span):
                for i in range(group, group + span):
                    j = i + span
                    y1, y2 = n - 1 - i, n - 1 - j
                    for ya, yb in ((y1, y1), (y1, y2), (y2, y1), (y2, y2)):
                        ax.plot([s, s + 1], [ya, yb], color=colors[s + 1],
                                linewidth=1.0, alpha=0.7, zorder=2)
        for i in range(n):
            ax.text(-0.22, n - 1 - i, left_labels[i], ha="right", va="center", fontsize=8.5)
            ax.text(3.22, n - 1 - i, right_labels[i], ha="left", va="center", fontsize=8.5)
        for x, name in enumerate(["输入", "第 1 级", "第 2 级", "输出"]):
            ax.text(x, -1.0, name, ha="center", va="top", fontsize=9)
        for s, span in enumerate(spans):
            ax.text(s + 0.5, -0.5, f"跨距 {span}", ha="center", fontsize=8, color=GREY)
        ax.set_xlim(-0.85, 4.15)
        ax.set_ylim(-1.55, 7.65)
        ax.axis("off")
        ax.set_title(title, fontsize=10)

    dit_order = [0, 4, 2, 6, 1, 5, 3, 7]
    draw(ax1, (1, 2, 4), [f"$x[{i}]$" for i in dit_order],
         [f"$X[{i}]$" for i in range(n)], "DIT：输入位反转，输出自然序")
    draw(ax2, (4, 2, 1), [f"$x[{i}]$" for i in range(n)],
         [f"$X[{i}]$" for i in dit_order], "DIF：输入自然序，输出位反转")
    return save(fig, "5.5", "fft-dit-dif", output_dir)


def _fft_fast_conv(output_dir: Path | None = None) -> Path:
    """快速卷积框图与重叠相加分段示意。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch

    fig = plt.figure(figsize=(8.8, 5.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.35], hspace=0.30)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    def box(ax, xy, text, w=0.95, h=0.52, face="#EAF2F8", edge=PRIMARY, fs=9):
        x, y = xy
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor=face, edgecolor=edge, lw=1.0))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs)

    def arr(ax, p0, p1, color="#333333"):
        ax.annotate("", xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, shrinkA=0, shrinkB=0))

    y = 1.8
    box(ax1, (0.55, y), "$x[n]$")
    box(ax1, (1.75, y), "补零到 $N$", w=1.05)
    box(ax1, (3.0, y), "FFT", w=0.75)
    box(ax1, (4.35, y), r"$\times$", w=0.6, face="#FFF4E0", edge=ORANGE)
    box(ax1, (5.7, y), "IFFT", w=0.8)
    box(ax1, (6.95, y), "$y[n]$")
    for x0, x1 in ((1.05, 1.22), (2.28, 2.62), (3.38, 4.05), (4.65, 5.30), (6.10, 6.52)):
        arr(ax1, (x0, y), (x1, y))

    y2 = 0.55
    box(ax1, (1.75, y2), "$h[n]$ 补零", w=1.05)
    box(ax1, (3.0, y2), "FFT", w=0.75)
    box(ax1, (4.35, y2), "$H[k]$", w=0.75, face="#E8F5EE", edge=GREEN)
    arr(ax1, (2.28, y2), (2.62, y2))
    arr(ax1, (3.38, y2), (3.97, y2))
    arr(ax1, (4.35, y2 + 0.27), (4.35, y - 0.27))
    ax1.text(4.62, 1.15, "逐点乘", fontsize=8.5, color=ORANGE, ha="left")
    ax1.text(0.1, 2.55, r"$N \geq L+M-1$：补零使圆周卷积等于线性卷积",
             fontsize=8.5, color="#555555", ha="left")
    ax1.set_xlim(0, 7.55)
    ax1.set_ylim(0.1, 2.8)
    ax1.axis("off")
    ax1.set_title("快速卷积：时域卷积变成频域逐点相乘", fontsize=10)

    L, M = 4, 3
    seg_len = L + M - 1

    def bar(x0, x1, y0, h, face, edge, alpha, label=None, fs=8):
        ax2.add_patch(plt_rect(x0, y0 - h / 2, x1 - x0, h, facecolor=face,
                               edgecolor=edge, lw=1.0, alpha=alpha))
        if label:
            ax2.text((x0 + x1) / 2, y0, label, ha="center", va="center", fontsize=fs)

    for k in range(3):
        bar(k * L, (k + 1) * L, 4.0, 0.5, SKY, PRIMARY, 0.5, f"$x_{k+1}$")
    ax2.text(-0.3, 4.0, "输入 $x$", ha="right", va="center", fontsize=9)
    for k in range(3):
        yk = 3.1 - k * 0.8
        x0 = k * L
        bar(x0, x0 + seg_len, yk, 0.48, ORANGE, ORANGE, 0.30, f"$x_{k+1} * h$", fs=8)
        bar(x0 + L, x0 + seg_len, yk, 0.48, ORANGE, ORANGE, 0.75)
        ax2.text(x0 - 0.12, yk, f"$y_{k+1}$", ha="right", va="center", fontsize=8.5)

    y0 = 0.45
    bar(0, L, y0, 0.5, GREEN, GREEN, 0.25)
    bar(L, L + M - 1, y0, 0.5, GREEN, GREEN, 0.75, "相加", fs=8)
    bar(L + M - 1, 2 * L, y0, 0.5, GREEN, GREEN, 0.25)
    bar(2 * L, 2 * L + M - 1, y0, 0.5, GREEN, GREEN, 0.75, "相加", fs=8)
    bar(2 * L + M - 1, 3 * L + M - 1, y0, 0.5, GREEN, GREEN, 0.25)
    ax2.text(-0.3, y0, "输出 $y$", ha="right", va="center", fontsize=9)

    for xv in (4, 6, 8, 10):
        ax2.axvline(xv, color=GREY, ls=":", lw=0.7, alpha=0.8)
    ax2.text(5, 3.48, "尾部", ha="center", fontsize=8, color=ORANGE)
    ax2.text(5, 2.68, "头部", ha="center", fontsize=8, color=ORANGE)
    ax2.text(9, 2.68, "尾部", ha="center", fontsize=8, color=ORANGE)
    ax2.text(9, 1.88, "头部", ha="center", fontsize=8, color=ORANGE)
    ax2.text(0, 4.55, "每段卷积长 $L+M-1$，相邻结果重叠 $M-1$ 点，重叠区直接相加",
             fontsize=8.5, color="#555555", ha="left")
    ax2.set_xlim(-1.5, 14.4)
    ax2.set_ylim(0.0, 4.9)
    ax2.set_yticks([])
    ax2.set_xlabel("样本序号 $n$（示意）")
    for side in ("left", "right", "top"):
        ax2.spines[side].set_visible(False)
    ax2.set_title("重叠相加：长数据分段做 FFT，再把相邻段的尾巴加回头部", fontsize=10)
    return save(fig, "5.5", "fft-fast-conv", output_dir)


def _fft_real_pack(output_dir: Path | None = None) -> Path:
    """双实合一：两个实序列打包进一次复数 FFT，再用共轭对称性拆回。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.8)
    from matplotlib.patches import FancyBboxPatch

    def box(xy, text, w=1.0, h=0.55, face="#EAF2F8", edge=PRIMARY, fs=9):
        x, y = xy
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor=face, edgecolor=edge, lw=1.0))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs)

    def arr(p0, p1):
        ax.annotate("", xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1, shrinkA=0, shrinkB=0))

    box((0.8, 3.0), "$x_1[n]$", w=0.9, face="#F4F4F4", edge=GREY)
    box((0.8, 1.0), "$x_2[n]$", w=0.9, face="#F4F4F4", edge=GREY)
    box((2.2, 3.0), "取实部", w=0.85, h=0.5)
    box((2.2, 1.0), "取虚部", w=0.85, h=0.5)
    box((3.9, 2.0), "$z[n]=x_1[n]+j\\,x_2[n]$", w=1.6, h=0.6)
    box((5.7, 2.0), "$N$ 点复数 FFT", w=1.2, h=0.6)
    box((7.0, 2.0), "$Z[k]$", w=0.7, h=0.5, face="#FFF4E0", edge=ORANGE)
    box((8.75, 3.0), r"$X_1[k]=(Z[k]+Z^*[N-k])/2$", w=2.2, h=0.6,
        face="#E8F5EE", edge=GREEN, fs=9)
    box((8.75, 1.0), r"$X_2[k]=(Z[k]-Z^*[N-k])/(2j)$", w=2.2, h=0.6,
        face="#E8F5EE", edge=GREEN, fs=9)

    arr((1.25, 3.0), (1.775, 3.0))
    arr((1.25, 1.0), (1.775, 1.0))
    arr((2.625, 3.0), (3.1, 2.22))
    arr((2.625, 1.0), (3.1, 1.78))
    arr((4.7, 2.0), (5.1, 2.0))
    arr((6.3, 2.0), (6.65, 2.0))
    arr((7.35, 2.15), (7.62, 2.85))
    arr((7.35, 1.85), (7.62, 1.15))

    ax.text(0.0, 3.85, "一次复数 FFT 同时算出两个实序列的频谱，拆分只做加减和乘 $1/2$",
            fontsize=9, color="#333333", ha="left")
    ax.text(0.0, 0.15, r"实序列满足 $X[N-k]=X^*[k]$，只需保留前 $N/2+1$ 个频点",
            fontsize=9, color="#555555", ha="left")
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0.0, 4.1)
    ax.axis("off")
    ax.set_title("双实合一：两个实序列共用一次复数 FFT", fontsize=10)
    return save(fig, "5.5", "fft-real-pack", output_dir)


def _fft_4pt_example(output_dir: Path | None = None) -> Path:
    """算一遍：4 点 FFT 数值流图（x=[1,2,3,4]，W_4^1=-j）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=5.0)
    from matplotlib.patches import FancyBboxPatch

    cols = [
        ("输入 $x[n]$", ["1", "2", "3", "4"], "#F4F4F4", GREY),
        ("位反转\n重排", ["1", "3", "2", "4"], "#EAF2F8", PRIMARY),
        ("第 1 级\n两个 2 点 DFT", ["4", "-2", "6", "-2"], "#FDF2E9", ORANGE),
        ("第 2 级\n蝶形合并", ["10", "-2+2j", "-2", "-2-2j"], "#E8F5EE", GREEN),
    ]
    xs = [0.0, 1.7, 3.4, 5.1]
    ys = [3.0, 2.0, 1.0, 0.0]

    perm = [0, 2, 1, 3]
    for r in range(4):
        ax.plot([xs[0] + 0.5, xs[1] - 0.5], [ys[r], ys[perm[r]]],
                color=GREY, lw=1.1, alpha=0.8, zorder=1)
    for r1, r2 in ((0, 1), (2, 3)):
        for a in (r1, r2):
            for b in (r1, r2):
                ax.plot([xs[1] + 0.5, xs[2] - 0.5], [ys[a], ys[b]],
                        color=PRIMARY, lw=1.1, alpha=0.7, zorder=1)
    for r1, r2 in ((0, 2), (1, 3)):
        for a in (r1, r2):
            for b in (r1, r2):
                ax.plot([xs[2] + 0.5, xs[3] - 0.5], [ys[a], ys[b]],
                        color=SECONDARY, lw=1.1, alpha=0.7, zorder=1)

    for c, (name, vals, face, edge) in enumerate(cols):
        ax.text(xs[c], 3.45, name, ha="center", va="bottom", fontsize=9.5,
                color=edge, linespacing=1.2)
        for r, v in enumerate(vals):
            ax.add_patch(FancyBboxPatch((xs[c] - 0.5, ys[r] - 0.24), 1.0, 0.48,
                                        boxstyle="round,pad=0.02,rounding_size=0.06",
                                        facecolor=face, edgecolor=edge, lw=1.0, zorder=3))
            ax.text(xs[c], ys[r], v, ha="center", va="center", fontsize=9.5, zorder=4)

    ax.text(-0.6, -0.95,
            r"第 1 级（$W_2^0=1$）：$E=[1+3,\ 1-3]=[4,-2]$，$O=[2+4,\ 2-4]=[6,-2]$",
            fontsize=9, color="#333333")
    ax.text(-0.6, -1.42,
            r"第 2 级上蝶形（$W_4^0=1$）：$X[0]=4+6=10$，$X[2]=4-6=-2$",
            fontsize=9, color="#333333")
    ax.text(-0.6, -1.89,
            r"第 2 级下蝶形（$W_4^1=-j$）：$X[1]=-2+(-j)(-2)=-2+2j$",
            fontsize=9, color="#333333")
    ax.text(-0.6, -2.36,
            r"$X[3]=-2-(-j)(-2)=-2-2j$",
            fontsize=9, color="#333333")
    ax.set_xlim(-0.85, 6.25)
    ax.set_ylim(-2.65, 4.35)
    ax.axis("off")
    ax.set_title(r"算一遍：$x=[1,2,3,4]$ 的 4 点 DIT FFT（$W_4^1=-j$）", fontsize=10)
    return save(fig, "5.5", "fft-4pt-example", output_dir)


def _fft_radix4(output_dir: Path | None = None) -> Path:
    """基-2 与基-4 的 4 点结构对比：级数减半、旋转因子乘法减少。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.0)
    n = 4
    from matplotlib.patches import FancyBboxPatch

    for x in range(3):
        for i in range(n):
            ax1.add_patch(Circle((x, n - 1 - i), 0.07, facecolor="white",
                                 edgecolor=OKABE_ITO["black"], lw=1.0, zorder=4))
    for s, span in enumerate((1, 2)):
        for group in range(0, n, 2 * span):
            for i in range(group, group + span):
                j = i + span
                y1, y2 = n - 1 - i, n - 1 - j
                for ya, yb in ((y1, y1), (y1, y2), (y2, y1), (y2, y2)):
                    ax1.plot([s, s + 1], [ya, yb], color=[PRIMARY, SECONDARY][s],
                             lw=1.0, alpha=0.7, zorder=2)
    for i in range(n):
        ax1.text(-0.2, n - 1 - i, f"$x[{i}]$", ha="right", va="center", fontsize=9)
        ax1.text(2.2, n - 1 - i, f"$X[{i}]$", ha="left", va="center", fontsize=9)
    for x, name in enumerate(["输入", "第 1 级", "第 2 级"]):
        ax1.text(x, -0.65, name, ha="center", va="top", fontsize=9)
    ax1.text(1.0, -1.35, "2 级 x 2 个蝶形 = 4 个 2 点蝶形", ha="center",
             fontsize=8.5, color="#555555")
    ax1.set_xlim(-0.85, 2.85)
    ax1.set_ylim(-1.8, 3.8)
    ax1.axis("off")
    ax1.set_title("基-2：4 点要 2 级、4 个蝶形", fontsize=10)

    for i in range(n):
        y = n - 1 - i
        ax2.plot([0.0], [y], "o", color=OKABE_ITO["black"], ms=5, zorder=4)
        ax2.text(-0.2, y, f"$x[{i}]$", ha="right", va="center", fontsize=9)
        ax2.plot([2.4], [y], "o", color=OKABE_ITO["black"], ms=5, zorder=4)
        ax2.text(2.6, y, f"$X[{i}]$", ha="left", va="center", fontsize=9)
        ax2.plot([0.1, 0.93], [y, y], color=PRIMARY, lw=1.0, alpha=0.7, zorder=1)
        ax2.plot([1.47, 2.3], [y, y], color=SECONDARY, lw=1.0, alpha=0.7, zorder=1)
    ax2.add_patch(FancyBboxPatch((0.93, -0.45), 0.54, 3.9,
                                 boxstyle="round,pad=0.02,rounding_size=0.08",
                                 facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2, zorder=3))
    ax2.text(1.2, 1.5, "4 点\n蝶形", ha="center", va="center", fontsize=9, zorder=4)
    ax2.text(1.2, -1.05, "1 级 x 1 个 4 点蝶形（含 3 次旋转因子乘法）",
             ha="center", fontsize=8.5, color="#555555")
    ax2.text(1.2, -1.45, "N=16：基-2 乘 32 次，基-4 乘 24 次（少 25%）",
             ha="center", fontsize=8.5, color="#555555")
    ax2.set_xlim(-0.85, 3.05)
    ax2.set_ylim(-1.8, 3.8)
    ax2.axis("off")
    ax2.set_title("基-4：4 点只需 1 级、1 个 4 点蝶形", fontsize=10)
    return save(fig, "5.5", "fft-radix4", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _dit_butterfly(output_dir),
        _spectrum_split(output_dir),
        _fft_complexity(output_dir),
        _fft_bitrev_inplace(output_dir),
        _fft_dit_dif(output_dir),
        _fft_fast_conv(output_dir),
        _fft_real_pack(output_dir),
        _fft_4pt_example(output_dir),
        _fft_radix4(output_dir),
    ]
