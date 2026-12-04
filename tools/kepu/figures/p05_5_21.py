"""5.21 现代无线系统：蜂窝/WLAN 共用的 OFDM + MIMO 收发架构。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.21"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=9.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=1.2, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=4)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.5, style="-|>"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=10,
                                 color=color, linewidth=lw, zorder=2))


def _system_architecture(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.2, 7.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")

    tx_blocks = ["调度 / AMC", "信道编码\n(LDPC)", "QAM 调制",
                 "MIMO 预编码", "IFFT + CP", "射频发射"]
    rx_blocks = ["射频 / ADC", "同步 + 频偏", "FFT", "MIMO 检测\n与均衡",
                 "QAM 解调", "LDPC 译码"]

    lx, lw = 0.35, 2.75
    rx_x, rw = 8.9, 2.75
    ys = [6.95, 6.18, 5.41, 4.64, 3.87, 3.10]
    h = 0.60

    for i, text in enumerate(tx_blocks):
        _box(ax, lx, ys[i], lw, h, text)
        if i < len(tx_blocks) - 1:
            _arrow(ax, (lx + lw / 2, ys[i]), (lx + lw / 2, ys[i + 1] + h))

    for i, text in enumerate(rx_blocks):
        y = ys[5 - i]
        _box(ax, rx_x, y, rw, h, text, fc="#DFF1EA", ec=ACCENT)
        if i < len(rx_blocks) - 1:
            _arrow(ax, (rx_x + rw / 2, y + h), (rx_x + rw / 2, ys[4 - i]),
                   color=ACCENT)

    # 无线信道
    _arrow(ax, (lx + lw + 0.1, 3.40), (rx_x - 0.1, 3.40), color=SECONDARY, lw=2.2)
    ax.text(6.0, 3.62, "无线信道：多径、衰落、噪声、频偏", ha="center",
            fontsize=9.5, color=SECONDARY)
    ax.text(6.0, 3.12, "OFDM 把频率选择性信道切成平坦子载波", ha="center",
            fontsize=8.5, color=OKABE_ITO["grey"])

    ax.text(lx + lw / 2, 7.92, "基站 / AP 发射链路", ha="center", fontsize=11)
    ax.text(rx_x + rw / 2, 7.92, "终端接收链路", ha="center", fontsize=11)

    # 侧栏说明
    ax.text(4.05, 4.94, "MIMO\n空间复用\n/ 分集", ha="center", va="center",
            fontsize=8.5, color=PRIMARY,
            bbox=dict(boxstyle="round,pad=0.28", fc="#EAF2F8", ec=PRIMARY))
    ax.text(7.35, 5.71, "每子载波\n一次 2×2\nMIMO 检测", ha="center", va="center",
            fontsize=8.5, color=ACCENT,
            bbox=dict(boxstyle="round,pad=0.28", fc="#DFF1EA", ec=ACCENT))

    ax.text(6.0, 1.55,
            "Wi-Fi 6/7：OFDMA + MU-MIMO + 更宽带宽\n"
            "LTE / 5G NR：OFDMA（上行 SC-FDMA）+ Massive MIMO + HARQ",
            ha="center", va="center", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.45", fc="#F7F7F7",
                      ec=OKABE_ITO["grey"]))
    ax.text(6.0, 0.55,
            "子载波间隔 15·2^μ kHz：μ 越大，符号越短，对相位噪声与多普勒越敏感",
            ha="center", fontsize=8.8, color=OKABE_ITO["grey"])

    ax.set_title("蜂窝与 WLAN 共用同一条“OFDM + MIMO”信号链", fontsize=12,
                 pad=12)
    fig.tight_layout()
    return save_svg(fig, "5.21", "cellular-wlan-arch", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_system_architecture(output_dir)]
