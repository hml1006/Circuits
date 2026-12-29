"""5.13 信息论基础：熵、信道容量与编码增益。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.13"]


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.2, 4.2))

    # (a) 二元熵
    p = np.linspace(1e-4, 1 - 1e-4, 800)
    h = -p * np.log2(p) - (1 - p) * np.log2(1 - p)
    ax1.plot(p, h, color=PRIMARY, lw=2.0)
    ax1.plot([0.5], [1.0], "o", color=SECONDARY, ms=7)
    ax1.annotate("等概率\n$H_{\\max}=1$ bit", xy=(0.5, 1.0), xytext=(0.56, 0.28),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("符号概率 $p$")
    ax1.set_ylabel("熵 $H(p)$ (bit/符号)")
    ax1.set_title("二元信源：越确定，熵越小")
    ax1.grid(True, linestyle="--")

    # (b) 香农容量谱效率
    snr_db = np.linspace(-5, 30, 600)
    eta = np.log2(1 + 10 ** (snr_db / 10))
    ax2.plot(snr_db, eta, color=PRIMARY, lw=2.0)
    ax2.plot([20], [np.log2(1 + 100)], "o", color=SECONDARY, ms=7)
    ax2.annotate("20 dB → 6.66 bit/s/Hz",
                 xy=(20, np.log2(101)), xytext=(2.0, 7.2),
                 fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_xlim(-5, 30)
    ax2.set_ylim(0, 10.5)
    ax2.set_xlabel("信噪比 $S/N$ (dB)")
    ax2.set_ylabel("谱效率 $C/B$ (bit/s/Hz)")
    ax2.set_title("香农公式：容量随信噪比对数增长")
    ax2.grid(True, linestyle="--")

    # (c) 编码增益（达到 BER=1e-5 所需 Eb/N0）
    labels = ["未编码 BPSK", "编码后 (R=1/2)", "香农极限"]
    values = [9.6, 4.5, 0.0]
    colors = [SECONDARY, PRIMARY, ACCENT]
    ypos = np.arange(len(labels))[::-1]
    ax3.barh(ypos, values, color=colors, height=0.55, alpha=0.9)
    for y, v in zip(ypos, values):
        ax3.text(v + 0.15, y, "%.1f dB" % v, va="center", fontsize=9)
    ax3.set_yticks(ypos)
    ax3.set_yticklabels(labels, fontsize=9)
    ax3.set_xlim(0, 12)
    ax3.set_ylim(-0.6, 2.95)
    ax3.set_xlabel("达到 BER $=10^{-5}$ 所需 $E_b/N_0$ (dB)")
    ax3.set_title("编码增益：用冗余换约 5 dB")
    ax3.grid(True, linestyle="--", axis="x")
    ax3.annotate("", xy=(9.6, 2.45), xytext=(4.5, 2.45),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.1))
    ax3.text(7.05, 2.60, "约 5.1 dB", ha="center",
             fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return [
        save_svg(fig, "5.13", "entropy-capacity", output_dir),
        _self_information(output_dir),
        _entropy_venn(output_dir),
        _entropy_redundancy(output_dir),
        _shannon_threshold(output_dir),
        _shannon_bandwidth_limit(output_dir),
        _spectral_efficiency_limit(output_dir),
        _source_coding_floor(output_dir),
        _arithmetic_coding(output_dir),
        _rate_distortion(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.13）：自信息、熵维恩图、剩余度、香农阈值与饱和、
# 谱效率极限、压缩地板、算术编码区间、率失真曲线
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save


def _self_information(output_dir: Path | None = None) -> Path:
    """自信息量 I=-log2 p 随事件概率变化：p=1 -> 0 bit，p=0.5 -> 1 bit，p=0.25 -> 2 bit。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    p = np.linspace(0.02, 1.0, 600)
    ax.plot(p, -np.log2(p), color=PRIMARY, lw=2.2, label=r"$I=-\log_2 p$")
    for pp, text, (tx, ty) in (
        (1.0, "$p=1$：0 bit（必然事件，不含信息）", (0.40, 0.32)),
        (0.5, "$p=0.5$：1 bit", (0.56, 1.35)),
        (0.25, "$p=0.25$：2 bit", (0.31, 2.35)),
        (0.125, "$p=0.125$：3 bit", (0.19, 3.35)),
    ):
        val = -np.log2(pp)
        ax.plot([pp], [val], "o", color=SECONDARY, ms=5)
        ax.annotate(
            text,
            xy=(pp, val),
            xytext=(tx, ty),
            fontsize=8.8,
            color=SECONDARY,
            arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
        )
    ax.text(
        0.30,
        4.45,
        "换底决定单位：\n底 2 得 bit，底 e 得 nat，底 10 得 hart\n"
        r"$I_b=\ln(1/p)/\ln 2$",
        fontsize=8.5,
        color="#333333",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.8),
    )
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 5.3)
    ax.set_xlabel("事件发生概率 $p$")
    ax.set_ylabel("自信息量 $I$ (bit)")
    ax.set_title("自信息量：越不可能发生的事件，信息量越大", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "5.13", "self-information", output_dir)


def _entropy_venn(output_dir: Path | None = None) -> Path:
    """熵的维恩图：交集是互信息，两月牙是条件熵，并集是联合熵。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=5.0)
    ax.add_patch(Circle((-0.75, 0.0), 1.25, facecolor=PRIMARY, alpha=0.16, edgecolor=PRIMARY, lw=1.8))
    ax.add_patch(Circle((0.75, 0.0), 1.25, facecolor=SECONDARY, alpha=0.16, edgecolor=SECONDARY, lw=1.8))
    ax.text(-1.18, 0.22, "$H(X|Y)$", ha="center", fontsize=13, color="#222222")
    ax.text(-1.18, -0.28, "已知 $Y$ 后\n$X$ 还剩的", ha="center", fontsize=8.2, color="#444444")
    ax.text(0.0, 0.22, "$I(X;Y)$", ha="center", fontsize=13, color="#111111")
    ax.text(0.0, -0.32, "$Y$ 带来的\n$X$ 的信息", ha="center", fontsize=8.2, color="#444444")
    ax.text(1.18, 0.22, "$H(Y|X)$", ha="center", fontsize=13, color="#222222")
    ax.text(1.18, -0.28, "已知 $X$ 后\n$Y$ 还剩的", ha="center", fontsize=8.2, color="#444444")
    ax.text(-0.75, 1.42, "$H(X)$", ha="center", fontsize=12, color=PRIMARY)
    ax.text(0.75, 1.42, "$H(Y)$", ha="center", fontsize=12, color=SECONDARY)
    ax.text(0.0, -1.62, "两圆并集 = 联合熵 $H(X,Y)$（两个变量的总不确定性）", ha="center", fontsize=9, color="#333333")
    ax.text(
        0.0,
        -2.02,
        r"$H(X,Y)=H(X)+H(Y|X)=H(Y)+H(X|Y)$"
        "\n"
        r"$I(X;Y)=H(X)+H(Y)-H(X,Y)=H(X)-H(X|Y)$",
        ha="center",
        va="top",
        fontsize=9,
        color="#333333",
    )
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-2.45, 1.75)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("熵的维恩图：两圆重叠的部分就是互信息", fontsize=10)
    return save(fig, "5.13", "entropy-venn", output_dir)


def _entropy_redundancy(output_dir: Path | None = None) -> Path:
    """剩余度：4 符号信源 p=(0.5,0.25,0.125,0.125)，H=1.75 bit，Hmax=2 bit，r=12.5%。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    p = np.array([0.5, 0.25, 0.125, 0.125])
    h = float(-(p * np.log2(p)).sum())
    hmax = 2.0
    ax.bar([0], [hmax], width=0.5, color=GREY, alpha=0.55)
    ax.bar([1], [h], width=0.5, color=PRIMARY, alpha=0.85)
    ax.axhline(hmax, color=GREY, ls=":", lw=1.0)
    ax.axhline(h, color=PRIMARY, ls="--", lw=1.0)
    ax.annotate("", xy=(1, hmax), xytext=(1, h), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.5))
    ax.text(1.3, (h + hmax) / 2, "剩余度 $D=H_{max}-H=0.25$ bit/符号\n相对冗余 $r=D/H_{max}=12.5\\%$",
            va="center", fontsize=8.8, color=SECONDARY)
    ax.text(0, hmax - 0.16, "2.00", ha="center", va="center", fontsize=9, color="#222222")
    ax.text(1, h - 0.16, "1.75", ha="center", va="center", fontsize=9, color="white")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["等概率 4 符号", "实际信源"], fontsize=9)
    ax.set_xlim(-0.55, 2.65)
    ax.set_ylim(0, 2.35)
    ax.set_xlabel("等概率时各符号 $p=0.25$；实际信源 $p=(0.5,0.25,0.125,0.125)$", fontsize=8.5)
    ax.set_ylabel("熵 (bit/符号)")
    ax.set_title("剩余度：等概率最不确定，实际信源总有可压缩的冗余", fontsize=10)
    ax.grid(True, ls="--", axis="y")
    return save(fig, "5.13", "entropy-redundancy", output_dir)


def _shannon_threshold(output_dir: Path | None = None) -> Path:
    """香农阈值：B=1 MHz 时 C 随 SNR 上升；R 在曲线下方可行、上方不可行（数值同正文算一遍）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    snr_db = np.linspace(-5, 30, 600)
    cap = 1.0 * np.log2(1 + 10 ** (snr_db / 10))  # B = 1 MHz，单位 Mbit/s
    ax.plot(snr_db, cap, color=PRIMARY, lw=2.2, label=r"$C=B\log_2(1+S/N)$，$B=1$ MHz")
    ax.fill_between(snr_db, 0, cap, color=ACCENT, alpha=0.10, lw=0)
    ax.fill_between(snr_db, cap, 11.5, color=SECONDARY, alpha=0.08, lw=0)
    ax.axhline(5.0, color=GREEN, ls="--", lw=1.2)
    ax.axhline(8.0, color=SECONDARY, ls="--", lw=1.2)
    ax.text(-4.6, 5.25, "速率 $R=5$ Mbit/s", fontsize=8.8, color=GREEN)
    ax.text(-4.6, 8.25, "速率 $R=8$ Mbit/s", fontsize=8.8, color=SECONDARY)
    ax.plot([10 * np.log10(2**5 - 1)], [5.0], "o", color=GREEN, ms=5)
    ax.plot([10 * np.log10(2**8 - 1)], [8.0], "o", color=SECONDARY, ms=5)
    ax.plot([20], [np.log2(101)], "o", color=PRIMARY, ms=6)
    ax.annotate(
        "20 dB：$C=6.66$ Mbit/s",
        xy=(20, np.log2(101)),
        xytext=(10.5, 7.1),
        fontsize=9,
        color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
    )
    ax.plot([23], [np.log2(1 + 10**2.3)], "o", color=ORANGE, ms=5)
    ax.annotate(
        "23 dB：7.65 Mbit/s\n（信噪比升 3 dB 只多 15%）",
        xy=(23, np.log2(1 + 10**2.3)),
        xytext=(12.8, 2.4),
        fontsize=8.5,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.text(0.2, 0.5, "$R<C$：存在编码使误码任意小", fontsize=8.8, color="#1b6b3a")
    ax.text(18.5, 10.2, "$R>C$：无论怎样编码\n都无法可靠传输", ha="center", fontsize=8.8, color=SECONDARY)
    ax.set_xlim(-5, 30)
    ax.set_ylim(0, 11.5)
    ax.set_xlabel("信噪比 $S/N$ (dB)")
    ax.set_ylabel("信道容量 $C$ (Mbit/s)")
    ax.set_title("香农定理的阈值：速率低于容量才谈得上可靠", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "5.13", "shannon-threshold", output_dir)


def _shannon_bandwidth_limit(output_dir: Path | None = None) -> Path:
    """左：带宽换信噪比（固定 C=6.66 Mbit/s）；右：固定 S/N0=1 MHz 时 C 随 B 饱和于 1.44 S/N0。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)

    B = np.linspace(0.5, 8.0, 500)
    c_target = 6.66
    snr_req = 10 * np.log10(2 ** (c_target / B) - 1)
    ax1.plot(B, snr_req, color=PRIMARY, lw=2.1)
    ax1.plot([1.0], [20.0], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "$B=1$ MHz 需 20 dB",
        xy=(1.0, 20.0),
        xytext=(2.0, 28.0),
        fontsize=8.8,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.plot([2.0], [9.57], "o", color=ORANGE, ms=5)
    ax1.annotate(
        "$B=2$ MHz 只需 9.6 dB",
        xy=(2.0, 9.57),
        xytext=(2.7, 17.5),
        fontsize=8.8,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax1.text(4.1, 36.5, "同一容量 $C=6.66$ Mbit/s\n带宽越宽，所需信噪比越低", fontsize=8.5, color="#444444")
    ax1.set_xlim(0.5, 8.0)
    ax1.set_ylim(-5, 43)
    ax1.set_xlabel("带宽 $B$ (MHz)")
    ax1.set_ylabel("所需 $S/N$ (dB)")
    ax1.set_title("带宽与信噪比可互换", fontsize=10)
    ax1.grid(True, ls="--")

    B2 = np.linspace(0.1, 20.0, 600)
    s_n0 = 1.0  # 归一化：S/N0 = 1 MHz，容量单位为 Mbit/s
    c2 = B2 * np.log2(1 + s_n0 / B2)
    ax2.plot(B2, c2, color=PRIMARY, lw=2.1, label=r"$C=B\log_2(1+\frac{S/N_0}{B})$")
    ax2.axhline(s_n0 * np.log2(np.e), color=SECONDARY, ls="--", lw=1.3, label=r"$C_\infty=1.44\,S/N_0$")
    ax2.plot([1.0], [1.0], "o", color=ORANGE, ms=5)
    ax2.annotate(
        "$B=1$ MHz：1.0 Mbit/s",
        xy=(1.0, 1.0),
        xytext=(2.4, 0.52),
        fontsize=8.5,
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax2.text(11.5, 1.56, "再加带宽也超不过 1.44 Mbit/s", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 20)
    ax2.set_ylim(0, 1.78)
    ax2.set_xlabel("带宽 $B$ (MHz)")
    ax2.set_ylabel("容量 $C$ (Mbit/s)")
    ax2.set_title("固定功率：容量趋于饱和", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "5.13", "shannon-bandwidth-limit", output_dir)


def _spectral_efficiency_limit(output_dir: Path | None = None) -> Path:
    """谱效率香农极限与各调制在 BER=1e-5 下的落点（E_b/N_0 由误码公式数值求解）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    eta = np.linspace(0.02, 6.8, 700)
    ebn0 = 10 * np.log10((2**eta - 1) / eta)
    ax.plot(ebn0, eta, color=PRIMARY, lw=2.2, label=r"香农极限 $\eta=\log_2(1+\eta E_b/N_0)$")
    ax.text(-1.0, 0.55, r"$\eta\to 0$ 时极限 $-1.59$ dB", fontsize=8.5, color="#555555")
    cases = [
        ("BPSK", 1.0, 9.59, 0.0, ORANGE, (10.3, 0.72)),
        ("QPSK", 2.0, 9.59, 1.76, SECONDARY, (10.3, 1.72)),
        ("16-QAM", 4.0, 13.43, 5.74, GREEN, (14.2, 3.72)),
        ("64-QAM", 6.0, 17.79, 10.21, PURPLE, (18.6, 5.72)),
    ]
    for name, e, req_db, sh_db, color, (tx, ty) in cases:
        ax.plot([sh_db, req_db], [e, e], color=GREY, ls=":", lw=1.0)
        ax.plot([sh_db], [e], "o", mfc="white", mec=PRIMARY, ms=5)
        ax.plot([req_db], [e], "o", color=color, ms=6)
        ax.annotate(
            "%s：%.1f dB（距极限 %.1f dB）" % (name, req_db, req_db - sh_db),
            xy=(req_db, e),
            xytext=(tx, ty),
            fontsize=8.5,
            color=color,
            arrowprops=dict(arrowstyle="->", color=color, lw=0.9),
        )
    ax.set_xlim(-2.5, 24.5)
    ax.set_ylim(0, 7.0)
    ax.set_xlabel(r"$E_b/N_0$ (dB)")
    ax.set_ylabel(r"谱效率 $\eta=C/B$ (bit/s/Hz)")
    ax.set_title("谱效率极限：调制阶数越高，离香农极限越远（BER $=10^{-5}$）", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "5.13", "spectral-efficiency-limit", output_dir)


def _source_coding_floor(output_dir: Path | None = None) -> Path:
    """无失真压缩的下限：p=(0.4,0.3,0.2,0.1)，H=1.85 bit，Huffman 平均 1.90 bit，定长 2 bit。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    p = np.array([0.4, 0.3, 0.2, 0.1])
    h = float(-(p * np.log2(p)).sum())
    huffman = 0.4 * 1 + 0.3 * 2 + 0.2 * 3 + 0.1 * 3
    vals = [h, huffman, 2.0]
    xs = [0, 1, 2]
    colors = [PRIMARY, GREEN, GREY]
    ax.bar(xs, vals, width=0.55, color=colors, alpha=0.85)
    for x, v in zip(xs, vals):
        ax.text(x, v + 0.04, "%.2f bit" % v, ha="center", fontsize=9)
    ax.axhline(h, color=PRIMARY, ls="--", lw=1.1)
    ax.text(1.0, 2.25, "虚线 = 压缩地板 $H(X)$：任何无失真编码的平均码长都不能低于它",
            ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_xticks(xs)
    ax.set_xticklabels(["信源熵 $H(X)$", "Huffman 编码\n平均码长", "定长 2 bit 编码"], fontsize=8.8)
    ax.set_xlim(-0.55, 2.55)
    ax.set_ylim(0, 2.45)
    ax.set_ylabel("每符号平均码长 (bit)")
    ax.set_title("无失真压缩：Huffman 逼近熵，定长码有浪费", fontsize=10)
    ax.grid(True, ls="--", axis="y")
    return save(fig, "5.13", "source-coding-floor", output_dir)


def _arithmetic_coding(output_dir: Path | None = None) -> Path:
    """算术编码：p(0)=0.6、p(1)=0.4，序列 010 把区间收缩到 [0.36, 0.504)，输出 0.011。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    rows = [
        ("初始", 0.0, 1.0, [(0.0, 0.6, "0", PRIMARY), (0.6, 1.0, "1", SECONDARY)]),
        ("读入 0", 0.0, 0.6, [(0.0, 0.36, "00", PRIMARY), (0.36, 0.6, "01", SECONDARY)]),
        ("读入 010", 0.36, 0.6, [(0.36, 0.504, "010", PRIMARY), (0.504, 0.6, "011", SECONDARY)]),
    ]
    for i, (label, lo, hi, segs) in enumerate(rows):
        y = 3 - i
        ax.add_patch(Rectangle((0, y), 1, 0.62, facecolor="#F2F2F2", edgecolor="#BBBBBB", lw=0.8))
        for a, b, name, c in segs:
            ax.add_patch(Rectangle((a, y), b - a, 0.62, facecolor=c, alpha=0.35, edgecolor=c, lw=1.1))
            ax.text((a + b) / 2, y + 0.31, name, ha="center", va="center", fontsize=8.8)
        ax.text(-0.02, y + 0.31, label, ha="right", va="center", fontsize=9.2)
        ax.text(1.02, y + 0.31, "[%.3f, %.3f)  长 %.3f" % (lo, hi, hi - lo),
                ha="left", va="center", fontsize=8.3, color="#333333")
    ax.plot([0.375], [1.0], "o", color=SECONDARY, ms=6)
    ax.annotate(
        "0.375 = $(0.011)_2$ 落在 [0.36, 0.504) 内 $\\to$ 输出 011",
        xy=(0.375, 1.0),
        xytext=(0.06, 0.52),
        fontsize=8.8,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.text(0.06, 0.24, "区间长 0.144 = 概率 $0.6\\times0.4\\times0.6$，$-\\log_2 0.144=2.8$ bit",
            fontsize=8.3, color="#555555")
    ax.set_xlim(-0.16, 1.42)
    ax.set_ylim(0.1, 3.95)
    ax.set_yticks([])
    ax.set_xlabel("区间 [0, 1) 上的位置")
    ax.set_title("算术编码：每读一个符号，把当前区间按概率再切一刀", fontsize=10)
    ax.grid(True, ls="--", axis="x")
    return save(fig, "5.13", "arithmetic-coding", output_dir)


def _rate_distortion(output_dir: Path | None = None) -> Path:
    """率失真曲线（高斯信源 R(D)=0.5 log2(sigma^2/D)）：允许失真越大，所需码率越低。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    d = np.logspace(-4, 0, 600)
    r = 0.5 * np.log2(1.0 / d)
    ax.semilogx(d, r, color=PRIMARY, lw=2.2)
    ax.fill_between(d, r, 7.4, color=PRIMARY, alpha=0.07, lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    for dd, label, off in (
        (0.1, "$D=0.1\\,\\sigma^2$：1.66 bit", (8, 5)),
        (0.01, "$D=0.01\\,\\sigma^2$：3.32 bit", (8, 5)),
        (0.001, "$D=0.001\\,\\sigma^2$：4.98 bit", (8, 5)),
    ):
        rr = 0.5 * np.log2(1.0 / dd)
        ax.plot([dd], [rr], "o", color=SECONDARY, ms=5)
        ax.annotate(
            label,
            xy=(dd, rr),
            xytext=off,
            textcoords="offset points",
            fontsize=8.5,
            color=SECONDARY,
        )
    ax.text(1.4e-4, 6.95, "$D\\to 0$ 即无损：码率下限是信源熵 $H(X)$", fontsize=8.5, color=PRIMARY)
    ax.text(3.0e-3, 5.75, r"$R(D)=\frac{1}{2}\log_2(\sigma^2/D)$", fontsize=9.5, color=PRIMARY)
    ax.text(0.075, 0.42, "有损压缩（MP3/JPEG）：\n用允许失真换低码率", fontsize=8.5, color="#444444")
    ax.set_xlim(1e-4, 1.5)
    ax.set_ylim(0, 7.4)
    ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1, 1.0])
    ax.set_xticklabels(["0.0001", "0.001", "0.01", "0.1", "1"])
    ax.set_xlabel(r"归一化允许失真 $D/\sigma^2$（对数刻度）")
    ax.set_ylabel(r"所需最小码率 $R(D)$ (bit/样本)")
    ax.set_title("率失真曲线：失真与码率的兑换", fontsize=10)
    ax.grid(True, ls="--", which="both")
    return save(fig, "5.13", "rate-distortion", output_dir)
