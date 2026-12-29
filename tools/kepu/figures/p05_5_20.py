"""5.20 扩频与多址：DS-SS 扩频/解扩频谱与 FDMA/TDMA/CDMA 结构。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.20"]


def _welch(x: np.ndarray, nfft: int = 1024, hop: int = 512):
    window = np.hanning(nfft)
    segments = []
    for start in range(0, len(x) - nfft, hop):
        segments.append(np.abs(np.fft.rfft(x[start:start + nfft] * window)) ** 2)
    psd = np.mean(segments, axis=0)
    psd = np.convolve(psd, np.ones(9) / 9, mode="same")
    return np.fft.rfftfreq(nfft), psd


def _db(psd: np.ndarray, ref: float) -> np.ndarray:
    return 10 * np.log10(psd / ref + 1e-13)


def _spread_spectrum(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    rng = np.random.default_rng(7)

    chips_per_bit = 31
    n_bits = 1200
    n_chips = chips_per_bit * n_bits
    bits = rng.choice([-1.0, 1.0], n_bits)
    pn = rng.choice([-1.0, 1.0], n_chips)
    data = np.repeat(bits, chips_per_bit)
    spread = data * pn

    tone_freq = 0.06
    tone = 0.55 * np.cos(2 * np.pi * tone_freq * np.arange(n_chips))
    noise = rng.normal(0, 0.03, n_chips)
    received = spread + tone + noise
    despread = received * pn

    f, p_data = _welch(data)
    _, p_spread = _welch(spread)
    _, p_rx = _welch(received)
    _, p_despread = _welch(despread)

    ref = p_data.max()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.6, 6.0), sharex=True)

    ax1.plot(f, _db(p_data, ref), color=PRIMARY, lw=1.9,
             label="扩频前：信息窄带（$R_b$）")
    ax1.plot(f, _db(p_spread, ref), color=SECONDARY, lw=1.5,
             label="扩频后：能量摊到码片带宽（$R_c$）")
    ax1.axvspan(0, 1 / chips_per_bit, color=PRIMARY, alpha=0.10)
    ax1.annotate("", xy=(0.5, -22), xytext=(0.01, -22),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.1))
    ax1.text(0.25, -19.5, "扩频 31 倍 ≈ 15 dB", ha="center", fontsize=9,
             color=OKABE_ITO["grey"])
    ax1.set_ylim(-60, 4)
    ax1.set_ylabel("功率谱密度 (dB)")
    ax1.set_title("发送端：数据乘 PN 码，窄带信号被展宽、功率谱密度被摊薄")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)

    ax2.plot(f, _db(p_rx, ref), color=OKABE_ITO["grey"], lw=1.4,
             label="接收：扩频信号 + 窄带干扰（尖峰）")
    ax2.plot(f, _db(p_despread, ref), color=PRIMARY, lw=1.9,
             label="解扩后：信号回到窄带，干扰被摊平")
    rx_db = _db(p_rx, ref)
    despread_db = _db(p_despread, ref)
    ax2.annotate("干扰尖峰", xy=(tone_freq, np.interp(tone_freq, f, rx_db) + 1.0),
                 xytext=(tone_freq + 0.13, 1.0), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.annotate("信号重新汇聚", xy=(0.015, np.interp(0.015, f, despread_db)),
                 xytext=(0.13, -8), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax2.set_ylim(-60, 4)
    ax2.set_xlim(0, 0.5)
    ax2.set_xlabel("归一化频率（相对码片速率 $R_c$）")
    ax2.set_ylabel("功率谱密度 (dB)")
    ax2.set_title("接收端：用同一 PN 码再乘一次，只有“对码”的能量能收拢")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)

    fig.tight_layout()
    return save_svg(fig, "5.20", "ds-spread-spectrum", output_dir)


def _multiple_access(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    colors = [PRIMARY, SECONDARY, ACCENT]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.8))

    for ax, title in zip(axes, ("FDMA：按频率切", "TDMA：按时间切", "CDMA：按码字切")):
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 3)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=10.5)
        for spine in ax.spines.values():
            spine.set_color(OKABE_ITO["grey"])

    # FDMA：三条互不重叠的频带
    for i, color in enumerate(colors):
        axes[0].add_patch(Rectangle((0, i), 3, 1, facecolor=color, alpha=0.55,
                                    edgecolor="white", lw=1.4))
        axes[0].text(1.5, i + 0.5, "用户 %d" % (i + 1), ha="center", va="center",
                     fontsize=9.5)

    # TDMA：三个时隙轮流占用全频带
    for i, color in enumerate(colors):
        axes[1].add_patch(Rectangle((i, 0), 1, 3, facecolor=color, alpha=0.55,
                                    edgecolor="white", lw=1.4))
        axes[1].text(i + 0.5, 1.5, "用户\n%d" % (i + 1), ha="center", va="center",
                     fontsize=9.5)

    # CDMA：每个时频格内三个码道并存
    for ix in range(3):
        for iy in range(3):
            for k, color in enumerate(colors):
                axes[2].add_patch(Rectangle((ix + 0.08, iy + 0.1 + k * 0.27),
                                            0.84, 0.24, facecolor=color,
                                            alpha=0.7, edgecolor="none"))
    axes[2].text(1.5, -0.34, "每格三层：用户 1/2/3 的码", ha="center",
                 fontsize=8.5, color=OKABE_ITO["grey"])

    axes[0].set_ylabel("频率 →", fontsize=9)
    for ax in axes:
        ax.set_xlabel("时间 →", fontsize=9)

    fig.suptitle("三种多址方式：切频率、切时间，或让所有用户同频同时而靠码区分",
                 fontsize=11.5)
    fig.tight_layout()
    return save_svg(fig, "5.20", "multiple-access", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.20）：跳频、远近效应、m 序列、Walsh、相关解扩与 RAKE
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, FancyArrowPatch

from primitives import GREEN, GREY, ORANGE, PURPLE, heatmap, panel_grid, save, timing


def _rake_interference(output_dir: Path | None = None) -> Path:
    """1.2 抗干扰与低截获：Gp=1000（30 dB）的谱密度对比与 RAKE 多径合并。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 6.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.15])
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # 上：功率谱密度。取 Gp=1000（30 dB）：窄带 1 kHz、0 dB -> 扩频 1 MHz、-30 dB。
    ax1.add_patch(Rectangle((0, -44), 1000, 14, facecolor=PRIMARY, alpha=0.22, edgecolor=PRIMARY, lw=1.2))
    ax1.plot([0, 1000], [-30, -30], color=PRIMARY, lw=1.6)
    ax1.add_patch(Rectangle((499, -44), 2, 44, facecolor=PRIMARY, alpha=0.85, lw=0))
    ax1.add_patch(Rectangle((799, -44), 2, 54, facecolor=SECONDARY, alpha=0.85, lw=0))
    ax1.plot([0, 1000], [-20, -20], color=SECONDARY, lw=1.4, ls="--")
    ax1.annotate("窄带信号：1 kHz 内 0 dB", xy=(500, 0), xytext=(535, 6), fontsize=8.6, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("扩频后：1 MHz 宽、-30 dB\n谱密度低 30 dB，难截获", xy=(230, -30), xytext=(60, -10), fontsize=8.6,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("窄带干扰：+10 dB", xy=(800, 10), xytext=(645, 13.5), fontsize=8.6, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("干扰解扩后摊平：-20 dB（降 30 dB）", xy=(430, -20), xytext=(190, -15.5), fontsize=8.6,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.985, 0.04, "总功率不变：带宽 x1000，谱密度 /1000（-30 dB）\n输出 SIR = Gp - J/S = 30 - 10 = 20 dB",
             transform=ax1.transAxes, ha="right", va="bottom", fontsize=8.4, color="#333333",
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.8))
    ax1.set_xlim(0, 1000)
    ax1.set_ylim(-44, 20)
    ax1.set_xlabel("频率 (kHz)")
    ax1.set_ylabel("归一化功率谱密度 (dB)")
    ax1.grid(True, ls="--")
    ax1.set_title("扩频把能量摊薄 30 dB：窄带干扰被摊平成宽带噪声", fontsize=10)

    # 下：RAKE 多径合并（三径时延 0 / 1.2 / 2.5 码片，幅度 1.0 / 0.7 / 0.4）。
    delays = [0.0, 1.2, 2.5]
    amps = [1.0, 0.7, 0.4]
    colors = [PRIMARY, GREEN, ORANGE]
    for i, (d, a, c) in enumerate(zip(delays, amps, colors)):
        half = 0.55
        xs = np.linspace(d - half, d + half, 200)
        ys = a * (1 - np.abs(xs - d) / half)
        ax2.fill_between(xs, 0, ys, color=c, alpha=0.22, lw=0)
        ax2.plot(xs, ys, color=c, lw=1.6)
        ax2.axvline(d, color=c, ls=":", lw=1.0)
        ax2.text(d, a + 0.07, "Finger %d\n延迟 %.1f $T_c$，权 %.1f" % (i + 1, d, a),
                 ha="center", va="bottom", fontsize=8.5, color=c)
    ax2.text(4.75, 1.66, "RAKE 接收（最大比合并）\n每个 finger 用对齐该径的本地 PN 码解扩\n"
                         "合并增益 $=1.0^2+0.7^2+0.4^2=1.65$（约 2.2 dB）\n径间时延 > 1 码片才可分辨",
             ha="right", va="top", fontsize=8.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.8))
    ax2.set_xlim(-0.7, 4.8)
    ax2.set_ylim(0, 1.72)
    ax2.set_xlabel("多径时延（码片 $T_c$）")
    ax2.set_ylabel("归一化相关峰")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("RAKE 接收：把落在不同时延上的多径分别解扩，再按幅度加权合并", fontsize=10)
    return save(fig, "5.20", "rake-interference", output_dir)


def _m_sequence_lfsr(output_dir: Path | None = None) -> Path:
    """2.1 m 序列：3 级 LFSR（x^3+x+1）逐拍状态表与周期自相关。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.2, 6.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.42, wspace=0.16)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # 上左：3 级 LFSR 结构
    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0.8, 5.2)
    ax1.axis("off")
    for cx, lab in ((2.0, "$b_3$"), (4.2, "$b_2$"), (6.4, "$b_1$")):
        ax1.add_patch(Rectangle((cx - 0.75, 1.8), 1.5, 1.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4, zorder=3))
        ax1.text(cx, 2.3, lab, ha="center", va="center", fontsize=12, zorder=4)
    for x0, x1 in ((2.75, 3.45), (4.95, 5.65), (7.15, 8.25)):
        ax1.add_patch(FancyArrowPatch((x0, 2.3), (x1, 2.3), arrowstyle="-|>", mutation_scale=11,
                                      color="#333333", lw=1.3))
    ax1.text(8.32, 2.3, "输出", ha="left", va="center", fontsize=9.2)
    ax1.add_patch(Circle((4.2, 4.15), 0.27, facecolor="white", edgecolor=ORANGE, lw=1.5, zorder=3))
    ax1.text(4.2, 4.15, r"$\oplus$", ha="center", va="center", fontsize=13, color=ORANGE, zorder=4)
    ax1.plot([2.0, 2.0], [2.8, 4.15], color=PRIMARY, lw=1.2)
    ax1.add_patch(FancyArrowPatch((2.0, 4.15), (3.92, 4.15), arrowstyle="-|>", mutation_scale=10,
                                  color=PRIMARY, lw=1.2))
    ax1.plot([6.4, 6.4], [2.8, 4.15], color=SECONDARY, lw=1.2)
    ax1.add_patch(FancyArrowPatch((6.4, 4.15), (4.48, 4.15), arrowstyle="-|>", mutation_scale=10,
                                  color=SECONDARY, lw=1.2))
    ax1.plot([4.2, 4.2], [4.42, 4.72], color=ORANGE, lw=1.2)
    ax1.plot([0.55, 4.2], [4.72, 4.72], color=ORANGE, lw=1.2)
    ax1.plot([0.55, 0.55], [2.3, 4.72], color=ORANGE, lw=1.2)
    ax1.add_patch(FancyArrowPatch((0.55, 2.3), (1.25, 2.3), arrowstyle="-|>", mutation_scale=10,
                                  color=ORANGE, lw=1.2))
    ax1.text(1.9, 3.55, "抽头 b3", ha="right", fontsize=8.6, color=PRIMARY)
    ax1.text(6.5, 3.55, "抽头 b1", ha="left", fontsize=8.6, color=SECONDARY)
    ax1.text(2.3, 4.95, r"$f=b_3\oplus b_1$", ha="left", va="center", fontsize=10, color=ORANGE)
    ax1.text(4.2, 1.25, r"每拍右移一位，反馈 $f$ 移入 $b_3$", ha="center", fontsize=9, color="#555555")
    ax1.set_title(r"3 级 LFSR：本原多项式 $x^3+x+1$", fontsize=10)

    # 上右：逐拍状态移位表
    ax2.set_xlim(0, 5.4)
    ax2.set_ylim(0, 8.8)
    ax2.axis("off")
    col_x = [0.55, 2.0, 3.45, 4.55]
    headers = ["拍 t", r"状态 $b_3b_2b_1$", r"$f=b_3\oplus b_1$", r"输出 $b_1$"]
    states = ["100", "001", "011", "111", "110", "101", "010"]
    fvals = [1, 1, 1, 0, 1, 0, 0]
    outs = [0, 1, 1, 1, 0, 1, 0]
    ax2.add_patch(Rectangle((0.02, 7.35), 5.3, 0.8, facecolor="#E8E8E8", edgecolor="none", lw=0))
    for cx, htxt in zip(col_x, headers):
        ax2.text(cx, 7.75, htxt, ha="center", va="center", fontsize=8.8, color="#222222")
    for i, (st, fv, ov) in enumerate(zip(states, fvals, outs)):
        y = 6.9 - i * 0.85
        if i % 2 == 0:
            ax2.add_patch(Rectangle((0.02, y - 0.42), 5.3, 0.84, facecolor="#F7F9FC", edgecolor="none", lw=0))
        ax2.text(col_x[0], y, str(i), ha="center", va="center", fontsize=9.2)
        ax2.text(col_x[1], y, st, ha="center", va="center", fontsize=10, family="monospace")
        ax2.text(col_x[2], y, str(fv), ha="center", va="center", fontsize=9.5, color=ORANGE)
        ax2.text(col_x[3], y, str(ov), ha="center", va="center", fontsize=10, color=PRIMARY, family="monospace")
    ax2.text(2.7, 0.55, r"周期 $2^3-1=7$：7 个非零状态各走一次" + "\n" + r"输出 7 位序列：0111010",
             ha="center", va="center", fontsize=8.8, color="#444444")
    ax2.set_title("逐拍移位表：7 拍走完一个周期，输出 0111010", fontsize=10)

    # 下：周期自相关（峰 1，旁瓣 -1/7）
    seq = np.array([1, -1, -1, -1, 1, -1, 1], dtype=float)  # 0 -> +1，1 -> -1
    ks = np.arange(15)
    rc = np.array([np.sum(seq * np.roll(seq, k % 7)) / 7.0 for k in ks])
    ax3.axhline(0, color=GREY, lw=0.8)
    ax3.axhline(-1 / 7, color=GREY, ls=":", lw=1.0)
    for k, v in zip(ks, rc):
        ax3.vlines(k, min(0, v), max(0, v), color=PRIMARY, lw=1.8)
    ax3.plot(ks, rc, "o", color=PRIMARY, ms=5)
    ax3.plot([0], [1], "o", color=SECONDARY, ms=7)
    ax3.annotate(r"$k=0$（或整周期 7、14）：$R_c=1$", xy=(0, 1), xytext=(1.4, 0.86), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.annotate(r"其余移位：$R_c=-1/7\approx -0.143$", xy=(4, -1 / 7), xytext=(5.2, -0.26), fontsize=9,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax3.set_xlim(-0.5, 14.5)
    ax3.set_ylim(-0.34, 1.16)
    ax3.set_xticks(range(0, 15))
    ax3.set_xlabel("移位 k（码片）")
    ax3.set_ylabel(r"归一化自相关 $R_c(k)$")
    ax3.grid(True, ls="--")
    ax3.set_title(r"自相关函数：整周期处尖峰 1，其余全是 $-1/7$ 的平底", fontsize=10)
    return save(fig, "5.20", "m-sequence-lfsr", output_dir)


def _walsh_orthogonality(output_dir: Path | None = None) -> Path:
    """2.2 Walsh 码：8x8 Hadamard 矩阵与同步偏差导致的正交性退化。"""
    plt = setup_matplotlib()
    h2 = np.array([[1, 1], [1, -1]])
    h8 = np.kron(np.kron(h2, h2), h2)
    prod = h8[2] * h8[3]
    grid = np.vstack([h8, prod])
    texts = [["+" if v > 0 else "-" for v in row] for row in grid]
    rows = ["c%d" % i for i in range(8)] + ["c2 x c3"]
    cell_colors = ["#F8CBAD" if v > 0 else "#BDD7EE" for row in grid for v in row]

    fig = plt.figure(figsize=(9.8, 4.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.0], wspace=0.28)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[0, 1])

    heatmap(ax1, grid, rows=rows, cols=[str(i) for i in range(8)], texts=texts, cell_colors=cell_colors,
            fontsize=8.0, cbar=False)
    ax1.add_patch(Rectangle((-0.5, 7.5), 8, 1, fill=False, edgecolor=ORANGE, lw=2.0, clip_on=False))
    ax1.set_xlabel("码片序号；最后一行 = c2 与 c3 逐位相乘：4 个 +1、4 个 -1，和 = 0",
                   fontsize=8.4, color=ORANGE)
    ax1.set_title("8x8 Walsh 矩阵：每行一个 8 位码字（橙 +1，蓝 -1）", fontsize=10)

    ks = np.arange(8)
    cc = np.array([np.sum(h8[2] * np.roll(h8[3], k)) / 8.0 for k in ks])
    ax2.axhline(0, color=GREY, lw=0.8)
    for k, v in zip(ks, cc):
        ax2.vlines(k, 0, v, color=PRIMARY, lw=1.8)
    ax2.plot(ks, cc, "o", color=PRIMARY, ms=6)
    ax2.plot([0, 1], [0, 1], ls="--", color=ORANGE, lw=1.1)
    ax2.plot([0.5], [0.5], "o", color=ORANGE, ms=6)
    ax2.annotate("对齐（移位 0）：0\n两码字正交", xy=(0, 0), xytext=(0.3, -0.82), fontsize=8.6, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.annotate("偏 0.5 码片：0.5", xy=(0.5, 0.5), xytext=(1.3, 0.72), fontsize=8.6, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("偏 1 码片：+1（完全相关）", xy=(1, 1), xytext=(1.95, 1.12), fontsize=8.6, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("移位 3：-1（反相）", xy=(3, -1), xytext=(3.7, -1.15), fontsize=8.4, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(-0.6, 7.6)
    ax2.set_ylim(-1.35, 1.4)
    ax2.set_xticks(range(8))
    ax2.set_xlabel("码片移位 k（c3 相对 c2）")
    ax2.set_ylabel("归一化互相关")
    ax2.grid(True, ls="--")
    ax2.set_title(r"c2 与 c3：对齐时互相关 0，错开 1 码片就变成 $\pm 1$", fontsize=10)
    return save(fig, "5.20", "walsh-orthogonality", output_dir)


def _fhss_pattern(output_dir: Path | None = None) -> Path:
    """3 跳频扩频：6 信道伪随机跳频图案，以及慢跳/快跳对比。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.8, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.52, wspace=0.22)
    ax_top = fig.add_subplot(gs[0, :])
    ax_slow = fig.add_subplot(gs[1, 0])
    ax_fast = fig.add_subplot(gs[1, 1])

    hops = [3, 1, 6, 4, 2, 5, 3, 6, 1, 4, 5, 2]
    ax_top.axhspan(3.72, 4.28, color=SECONDARY, alpha=0.10, lw=0)
    for i, ch in enumerate(hops):
        color = SECONDARY if ch == 4 else PRIMARY
        ax_top.plot([i, i + 1], [ch, ch], color=color, lw=2.6, solid_capstyle="butt")
        if i > 0:
            ax_top.plot([i, i], [hops[i - 1], ch], color=GREY, ls=":", lw=1.0)
    ax_top.text(11.9, 4.45, "固定窄带干扰：只在信道 4", ha="right", va="bottom", fontsize=8.6, color=SECONDARY)
    ax_top.text(0.1, 6.45, "PN 跳频图案（收发两端同步）：" + "-".join(str(h) for h in hops),
                ha="left", va="center", fontsize=8.3, color="#555555")
    ax_top.set_xlim(0, 12)
    ax_top.set_ylim(0.4, 6.9)
    ax_top.set_yticks(range(1, 7), ["$f_1$", "$f_2$", "$f_3$", "$f_4$", "$f_5$", "$f_6$"])
    ax_top.set_xlabel("时间（跳周期）")
    ax_top.set_ylabel("载波频率信道")
    ax_top.grid(True, axis="x", ls="--")
    ax_top.set_title("FHSS：载波按 PN 序列在 6 个信道间伪随机跳变（红色 = 跳进干扰信道）", fontsize=10)

    ax_slow.set_xlim(0, 6)
    ax_slow.set_ylim(0.4, 6.9)
    ax_slow.set_yticks(range(1, 7), ["$f_1$", "$f_2$", "$f_3$", "$f_4$", "$f_5$", "$f_6$"])
    ax_slow.add_patch(Rectangle((0, 4.65), 3, 0.7, facecolor=PRIMARY, alpha=0.55, edgecolor=PRIMARY))
    ax_slow.text(1.5, 5.0, "S1   S2   S3", ha="center", va="center", fontsize=9.5)
    ax_slow.add_patch(Rectangle((3, 1.65), 3, 0.7, facecolor=PRIMARY, alpha=0.55, edgecolor=PRIMARY))
    ax_slow.text(4.5, 2.0, "S4   S5   S6", ha="center", va="center", fontsize=9.5)
    for x in (1, 2, 4, 5):
        ax_slow.plot([x, x], [0.6, 6.6], color=GREY, ls=":", lw=0.8)
    ax_slow.set_xticks(range(7))
    ax_slow.set_xlabel("符号时间")
    ax_slow.set_ylabel("频率信道")
    ax_slow.set_title("慢跳：跳速 < 符号速率（每跳 3 个符号）", fontsize=9.8)

    ax_fast.set_xlim(0, 6)
    ax_fast.set_ylim(0.4, 6.9)
    ax_fast.set_yticks(range(1, 7), ["$f_1$", "$f_2$", "$f_3$", "$f_4$", "$f_5$", "$f_6$"])
    for j, ch in enumerate([2, 6, 4]):
        ax_fast.add_patch(Rectangle((j, ch - 0.35), 1, 0.7, facecolor=PRIMARY, alpha=0.65, edgecolor=PRIMARY))
        ax_fast.text(j + 0.5, ch, "S1", ha="center", va="center", fontsize=9)
    for j, ch in enumerate([1, 5, 3]):
        ax_fast.add_patch(Rectangle((3 + j, ch - 0.35), 1, 0.7, facecolor=ORANGE, alpha=0.65, edgecolor=ORANGE))
        ax_fast.text(3 + j + 0.5, ch, "S2", ha="center", va="center", fontsize=9)
    ax_fast.set_xticks(range(7))
    ax_fast.set_xlabel("符号时间（每符号 3 跳）")
    ax_fast.set_ylabel("频率信道")
    ax_fast.set_title("快跳：跳速 > 符号速率（每符号跳 3 次）", fontsize=9.8)
    return save(fig, "5.20", "fhss-pattern", output_dir)


def _near_far_power(output_dir: Path | None = None) -> Path:
    """4.3 远近效应与功率控制：到达功率 100 vs 1，功控后拉平为 10。"""
    plt = setup_matplotlib()
    p_near0, p_far0 = 100.0, 1.0
    noise, rho = 0.2, 0.1
    p_eq = 10.0
    sinr_n0 = 10 * np.log10(p_near0 / (rho * p_far0 + noise))
    sinr_f0 = 10 * np.log10(p_far0 / (rho * p_near0 + noise))
    sinr_n1 = 10 * np.log10(p_eq / (rho * p_eq + noise))
    sinr_f1 = 10 * np.log10(p_eq / (rho * p_eq + noise))

    fig = plt.figure(figsize=(9.6, 6.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], hspace=0.48, wspace=0.24)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # 上左：场景示意
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.2, 6.3)
    ax1.axis("off")
    ax1.plot([1.0, 1.0], [1.2, 4.3], color="#333333", lw=2.2)
    ax1.add_patch(Circle((1.0, 4.5), 0.18, facecolor=PRIMARY, edgecolor=PRIMARY))
    ax1.plot([0.6, 1.0, 1.4], [1.8, 4.3, 1.8], color="#333333", lw=1.2)
    ax1.text(1.0, 0.55, "基站", ha="center", fontsize=9.5)
    ax1.add_patch(Circle((3.4, 3.8), 0.24, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(3.5, 4.15, "近端用户\n10 m", ha="center", va="bottom", fontsize=8.8)
    ax1.add_patch(Circle((8.2, 2.3), 0.24, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax1.text(8.2, 2.65, "远端用户\n100 m", ha="center", va="bottom", fontsize=8.8)
    ax1.add_patch(FancyArrowPatch((3.1, 3.8), (1.35, 4.05), arrowstyle="-|>", mutation_scale=12,
                                  color=PRIMARY, lw=6.0, alpha=0.75))
    ax1.add_patch(FancyArrowPatch((7.9, 2.3), (1.35, 2.65), arrowstyle="-|>", mutation_scale=10,
                                  color=ORANGE, lw=1.2))
    ax1.text(2.45, 3.3, "到达 100（强）", ha="center", va="bottom", fontsize=8.4, color=PRIMARY)
    ax1.text(4.9, 1.85, "到达 1（弱，被淹没）", ha="center", va="bottom", fontsize=8.4, color=ORANGE)
    ax1.add_patch(FancyArrowPatch((1.2, 5.55), (8.4, 5.55), arrowstyle="-|>", mutation_scale=10,
                                  color=GREY, lw=1.1, ls="--"))
    ax1.text(4.8, 5.7, "闭环功控指令：近端降 20 dB，远端升 10 dB", ha="center", va="bottom",
             fontsize=8.4, color="#555555")
    ax1.text(5.0, 1.0, r"路径损耗 $\propto d^2$：距离 10 倍 -> 功率差 20 dB（100 倍）",
             ha="center", fontsize=8.6, color="#444444")
    ax1.set_title("场景：近端强、远端弱", fontsize=10)

    # 上右：基站收到的功率
    x = np.arange(2)
    w = 0.34
    ax2.bar(x - w / 2, [p_near0, p_eq], width=w, color=PRIMARY, alpha=0.85, label="近端用户")
    ax2.bar(x + w / 2, [p_far0, p_eq], width=w, color=ORANGE, alpha=0.85, label="远端用户")
    for xi, v in ((0 - w / 2, p_near0), (0 + w / 2, p_far0), (1 - w / 2, p_eq), (1 + w / 2, p_eq)):
        ax2.text(xi, v + 2.5, "%.0f" % v, ha="center", va="bottom", fontsize=9)
    ax2.set_xticks(x, ["无功率控制", "闭环功率控制"])
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("基站收到的功率（相对单位）")
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax2.set_title("到达功率：功控前差 20 dB，功控后持平", fontsize=10)

    # 下：SINR 对比
    vals0 = [sinr_n0, sinr_f0]
    vals1 = [sinr_n1, sinr_f1]
    ax3.bar(x - w / 2, vals0, width=w, color=SECONDARY, alpha=0.85, label="无功率控制")
    ax3.bar(x + w / 2, vals1, width=w, color=GREEN, alpha=0.85, label="闭环功率控制")
    for xi, v in ((0 - w / 2, vals0[0]), (0 + w / 2, vals1[0]), (1 - w / 2, vals0[1]), (1 + w / 2, vals1[1])):
        ax3.text(xi, v + (1.2 if v >= 0 else -1.2), "%.1f dB" % v, ha="center",
                 va="bottom" if v >= 0 else "top", fontsize=8.8)
    ax3.axhline(0, color=GREY, lw=0.8)
    ax3.set_xticks(x, ["近端用户", "远端用户"])
    ax3.set_ylim(-18, 32)
    ax3.set_ylabel("解扩后 SINR (dB)")
    ax3.grid(True, axis="y", ls="--")
    ax3.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax3.set_title("SINR 对比：功控前远端 -10.1 dB 被压死，功控后两端都约 9.2 dB", fontsize=10)
    ax3.set_xlabel("示意取值：噪声 0.2、残余多址干扰系数 0.1；功控把两端到达功率都调成 10", fontsize=8.5)
    return save(fig, "5.20", "near-far-power", output_dir)


def _cdma_soft_capacity(output_dir: Path | None = None) -> Path:
    """4.1 CDMA 的 SINR 构成与软容量：N=8、Gp=31 时 SINR=3.62（5.6 dB）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9)

    gp = 31.0
    n_users = 8
    p_own = 1.0
    interfer = (n_users - 1) / gp
    noise = 0.05
    sinr = p_own / (interfer + noise)

    ax1.barh([1], [p_own], height=0.45, color=PRIMARY, alpha=0.85)
    ax1.barh([0], [interfer], height=0.45, color=ORANGE, alpha=0.85)
    ax1.barh([0], [noise], left=[interfer], height=0.45, color=GREY, alpha=0.85)
    ax1.text(p_own / 2, 1, "1.0", ha="center", va="center", fontsize=9.5, color="white")
    ax1.text(0.01, -0.32, "多址干扰 7/31 = 0.226", ha="left", va="top", fontsize=8.2, color=ORANGE)
    ax1.text(interfer + noise + 0.03, 0, "噪声 0.05", ha="left", va="center", fontsize=8.2, color="#555555")
    ax1.set_yticks([0, 1], ["分母：干扰 + 噪声", "分子：本用户"])
    ax1.set_xlim(0, 1.18)
    ax1.set_ylim(-0.75, 1.35)
    ax1.set_xlabel("归一化功率（每个用户到达功率 = 1）")
    ax1.grid(True, axis="x", ls="--")
    ax1.text(0.59, 0.5, "SINR = 1 / (0.226 + 0.05)\n     = 3.62 = 5.6 dB", ha="center", va="center",
             fontsize=8.6, color="#222222",
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.8))
    ax1.set_title("SINR 的分子与分母（8 个用户，Gp=31）", fontsize=10)

    users = np.arange(1, 61)
    sinr_db = 10 * np.log10(1.0 / ((users - 1) / gp + noise))
    ax2.plot(users, sinr_db, color=PRIMARY, lw=2.0, label="CDMA：SINR 随用户数缓慢下降")
    ax2.axhline(5.0, color=SECONDARY, ls="--", lw=1.1, label="目标门限 5 dB")
    ax2.axvline(8, color=GREY, ls=":", lw=1.2)
    ax2.text(8.6, 11.8, "TDMA/FDMA 硬上限 8 路", fontsize=8.2, color="#555555")
    n_soft = 1 + gp * (10 ** (-0.5) - noise)
    ax2.plot([n_soft], [5.0], "o", color=SECONDARY, ms=6)
    ax2.annotate("软容量：第 9 个用户\n仍可接入（约 5 dB）", xy=(n_soft, 5.0), xytext=(16, 8.2),
                 fontsize=8.4, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(1, 60)
    ax2.set_ylim(-4, 16)
    ax2.set_xlabel("同时在线用户数 N")
    ax2.set_ylabel("解扩后 SINR (dB)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax2.set_title("软容量：多一个用户只是全体 SINR 略降", fontsize=10)
    return save(fig, "5.20", "cdma-soft-capacity", output_dir)


def _cdma_despread(output_dir: Path | None = None) -> Path:
    """走一遍：两用户 31 位 PN 码叠加后分别用 c1、c2 相关解扩；偏半码片峰值约 15。"""
    plt = setup_matplotlib()
    # 5 级 LFSR（x^5 + x^2 + 1）产生周期 31 的 m 序列
    state = [1, 0, 0, 0, 0]
    bits = []
    for _ in range(31):
        b5, b4, b3, b2, b1 = state
        bits.append(b1)
        state = [b4, b3, b2, b1, b5 ^ b2]
    c1 = np.array([1.0 if b == 0 else -1.0 for b in bits])
    c2 = np.roll(c1, 7)  # 另一用户用同一 m 序列的移位码，互相关 = -1

    fig = plt.figure(figsize=(10.2, 6.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.48, wspace=0.2)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    rows = [
        {"name": r"$c_1$", "kind": "bits", "t0": 0, "dt": 1,
         "seq": "".join("1" if v < 0 else "0" for v in c1), "color": PRIMARY},
        {"name": r"$c_2$", "kind": "bits", "t0": 0, "dt": 1,
         "seq": "".join("1" if v < 0 else "0" for v in c2), "color": ORANGE},
        {"name": r"$r$", "kind": "analog", "t0": 0, "t1": 31,
         "fn": lambda t: c1[np.minimum(t.astype(int), 30)] + 0.5 * c2[np.minimum(t.astype(int), 30)],
         "ylim": (-1.7, 1.7), "color": GREEN, "xlabel": "码片序号（31 位 PN 码）"},
    ]
    timing(ax1, rows, t_max=31, lane_h=1.15)
    ax1.set_title(r"两用户同频叠加：$s_1$ 幅度 1（功率 $P$），$s_2$ 幅度 0.5（功率 $P/4$）", fontsize=9.5)

    n = np.arange(1, 32)
    curves = [
        (np.cumsum(c1 * c1), PRIMARY, "-", r"用 $c_1$ 解 $s_1$：31（放大 31 倍 = 15 dB）"),
        (np.cumsum(c2 * c1), SECONDARY, "--", r"用 $c_1$ 看 $s_2$：互相关 -1（约 0）"),
        (np.cumsum(c2 * c2), GREEN, "-", r"用 $c_2$ 解 $s_2$：31 x P/4 = 7.75P"),
        (np.cumsum(c1 * c2), PURPLE, "--", r"用 $c_2$ 看 $s_1$：-1（约 0）"),
    ]
    for y, c, ls, lab in curves:
        ax2.plot(n, y, color=c, ls=ls, lw=1.9, label=lab)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.annotate("31", xy=(31, 31), xytext=(24.5, 32.0), fontsize=9, color=PRIMARY)
    ax2.annotate("-1", xy=(31, -1), xytext=(24.5, -4.5), fontsize=9, color=SECONDARY)
    ax2.text(1.0, -6.8, r"互相关和 = -1 -> 归一化 -1/31；干扰只剩 $(P/4)/31=P/124$",
             fontsize=8.0, color="#444444")
    ax2.set_xlim(0.5, 34)
    ax2.set_ylim(-8.5, 35.5)
    ax2.set_xlabel("累加码片数")
    ax2.set_ylabel("相关输出（码片累加）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.6, loc="upper left")
    ax2.set_title("相关积分：对码的一路涨到 31，不对码的只在 0 附近摆动", fontsize=10)

    tau = np.linspace(-1.5, 1.5, 900)
    rc = np.where(np.abs(tau) <= 1.0, 31.0 - 32.0 * np.abs(tau), -1.0)
    ax3.plot(tau, rc, color=PRIMARY, lw=2.0)
    ax3.axhline(0, color=GREY, lw=0.8)
    ax3.plot([0], [31], "o", color=SECONDARY, ms=6)
    ax3.plot([0.5], [15], "o", color=ORANGE, ms=6)
    ax3.plot([1.0], [-1], "o", color=GREY, ms=5)
    ax3.annotate("对齐：31（15 dB）", xy=(0, 31), xytext=(0.16, 28.5), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.annotate("偏半码片：15（只剩一半）", xy=(0.5, 15), xytext=(0.62, 18.0), fontsize=9, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax3.annotate("偏 1 码片：-1（旁瓣）", xy=(1.0, -1), xytext=(1.08, 4.0), fontsize=8.8, color="#555555",
                 arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax3.set_xlim(-1.5, 1.5)
    ax3.set_ylim(-4, 35)
    ax3.set_xlabel("码片同步偏差（码片 $T_c$）")
    ax3.set_ylabel("相关峰（归一化到 31）")
    ax3.grid(True, ls="--")
    ax3.set_title("码同步偏差对相关峰的影响：偏半码片就掉一半", fontsize=10)
    return save(fig, "5.20", "cdma-despread", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _spread_spectrum(output_dir),
        _multiple_access(output_dir),
        _rake_interference(output_dir),
        _m_sequence_lfsr(output_dir),
        _walsh_orthogonality(output_dir),
        _fhss_pattern(output_dir),
        _near_far_power(output_dir),
        _cdma_soft_capacity(output_dir),
        _cdma_despread(output_dir),
    ]
