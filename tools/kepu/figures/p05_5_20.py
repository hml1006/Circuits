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


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _spread_spectrum(output_dir),
        _multiple_access(output_dir),
    ]
