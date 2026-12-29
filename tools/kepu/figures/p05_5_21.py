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


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.21）：CP 多径、IFFT/FFT、OFDMA、资源网格、MIMO 概述、
# 系统对照、5G 参数集、Wi-Fi 符号走一遍、接收链路
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402

from common import save_dot  # noqa: E402
from primitives import GREEN, GREY, ORANGE, dot_graph, flow_nodes, panel_grid, save  # noqa: E402


def _cp_multipath(output_dir: Path | None = None) -> Path:
    """1.2 循环前缀吸收多径：CP 0.8 us、有效符号 3.2 us、多径延迟 0.2 us。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.5)
    t_cp, t_u, tau = 0.8, 3.2, 0.2
    h = 0.46

    def blk(y, x0, w, face, edge, label="", fs=8.6):
        ax.add_patch(Rectangle((x0, y - h / 2), w, h, facecolor=face,
                               edgecolor=edge, lw=1.1))
        if label:
            ax.text(x0 + w / 2, y, label, ha="center", va="center", fontsize=fs)

    y_tx, y_d, y_e, y_w = 4.1, 3.0, 1.9, 0.8
    # 发送符号与下一符号的 CP
    blk(y_tx, 0, t_cp, "#FDE8CC", ORANGE, "CP 0.8 $\\mu$s")
    blk(y_tx, t_cp, t_u, "#DCEEF8", PRIMARY, "有效符号 $T_u$ = 3.2 $\\mu$s")
    blk(y_tx, t_cp + t_u, t_cp, "#FDE8CC", ORANGE)
    blk(y_tx, t_cp + t_u + t_cp, t_u * 0.28, "#DCEEF8", PRIMARY)
    ax.text(t_cp + t_u + t_cp / 2, y_tx - 0.47, "下一符号的 CP", ha="center",
            fontsize=7.6, color="#666666")

    # 直达径与多径
    blk(y_d, 0, t_cp, "#FDE8CC", ORANGE)
    blk(y_d, t_cp, t_u, "#DCEEF8", PRIMARY)
    blk(y_e, tau, t_cp, "#FDE8CC", ORANGE)
    blk(y_e, tau + t_cp, t_u, "#DCEEF8", PRIMARY)

    # FFT 窗口
    ax.add_patch(Rectangle((t_cp, y_w - h / 2), t_u, h, facecolor="#E3F2E8",
                           edgecolor=GREEN, lw=1.3))
    ax.text(t_cp + t_u / 2, y_w, "FFT 窗口：截 3.2 $\\mu$s", ha="center",
            va="center", fontsize=8.6)
    for x in (t_cp, t_cp + t_u):
        ax.axvline(x, color=GREEN, ls="--", lw=1.0)

    for y, name in ((y_tx, "发送符号"), (y_d, "直达径（延迟 0）"),
                    (y_e, "多径（延迟 0.2 $\\mu$s）"), (y_w, "接收 FFT 窗口")):
        ax.text(-0.12, y, name, ha="right", va="center", fontsize=8.8)

    # 尾部复制到头部
    ax.add_patch(FancyArrowPatch((3.6, 3.44), (0.4, 3.44), arrowstyle="-|>",
                                 mutation_scale=10, color=ORANGE, lw=1.2))
    ax.text(2.0, 3.62, "CP = 尾部 0.8 $\\mu$s 复制到头部", ha="center",
            fontsize=8, color=ORANGE)

    # 长度标注
    ax.annotate("", xy=(0, 4.6), xytext=(t_cp, 4.6),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(t_cp / 2, 4.7, "0.8 $\\mu$s", ha="center", fontsize=8, color=ORANGE)
    ax.annotate("", xy=(t_cp, 4.6), xytext=(t_cp + t_u, 4.6),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text(t_cp + t_u / 2, 4.7, "$T_u$ = 3.2 $\\mu$s", ha="center", fontsize=8,
            color=PRIMARY)
    ax.annotate("", xy=(0, 2.32), xytext=(tau, 2.32),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(tau + 0.15, 2.36, "0.2 $\\mu$s", ha="left", fontsize=8,
            color=SECONDARY)

    ax.text(0, -0.36,
            "最大时延 0.2 $\\mu$s 小于 CP 0.8 $\\mu$s：回声尾巴落进下一符号的 CP，窗口内无 ISI\n"
            "截取整数周期后，多径的线性卷积等效为循环卷积",
            fontsize=8.2, color="#333333", va="bottom")
    ax.set_xlim(-1.45, 5.7)
    ax.set_ylim(-0.45, 4.95)
    ax.set_yticks([])
    ax.set_xlabel("时间 ($\\mu$s)")
    ax.set_title("循环前缀（CP）如何吸收多径：CP 只要比最大时延长")
    return save(fig, "5.21", "cp-multipath", output_dir)


def _ofdm_ifft_fft(output_dir: Path | None = None) -> Path:
    """1.3 IFFT/FFT 实现：收发框图中的位置（频域 X_k / 时域 x_n）与复杂度。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.4, height=2.9)
    ax1.set_xlim(0, 9.0)
    ax1.set_ylim(0, 3.9)
    ax1.axis("off")
    y1, y2, hb = 2.55, 0.85, 0.74

    top = [
        (0.10, 0.80, "比特", "#DCEEF8", PRIMARY),
        (1.05, 1.30, "QAM 映射\n串/并", "#DCEEF8", PRIMARY),
        (2.50, 1.60, "N 点 IFFT\n$X_k \\to x_n$", "#FDF2E3", SECONDARY),
        (4.25, 1.35, "加 CP\n尾部复制", "#DCEEF8", PRIMARY),
        (5.75, 1.15, "DAC\n+ RF", "#DCEEF8", PRIMARY),
        (7.05, 1.20, "多径\n信道", "#F4F4F4", GREY),
    ]
    for x, w, text, fc, ec in top:
        _box(ax1, x, y1, w, hb, text, fc=fc, ec=ec, fs=8.8)
    for x0, x1 in ((0.90, 1.05), (2.35, 2.50), (4.10, 4.25), (5.60, 5.75), (6.90, 7.05)):
        _arrow(ax1, (x0, y1 + hb / 2), (x1, y1 + hb / 2))

    bot = [
        (7.05, 1.20, "ADC\n去 CP", "#E8F5EE", ACCENT),
        (5.45, 1.50, "N 点 FFT\n$x_n \\to X_k$", "#FDF2E3", SECONDARY),
        (3.95, 1.35, "并/串\n+ 均衡", "#E8F5EE", ACCENT),
        (2.50, 1.30, "解映射\n判决", "#E8F5EE", ACCENT),
        (1.05, 1.30, "恢复\n比特", "#E8F5EE", ACCENT),
    ]
    for x, w, text, fc, ec in bot:
        _box(ax1, x, y2, w, hb, text, fc=fc, ec=ec, fs=8.8)
    _arrow(ax1, (7.65, y1), (7.65, y2 + hb), color=GREY)
    for x0, x1 in ((7.05, 6.95), (5.45, 5.30), (3.95, 3.80), (2.50, 2.35)):
        _arrow(ax1, (x0, y2 + hb / 2), (x1, y2 + hb / 2), color=ACCENT)

    ax1.text(0.10, 3.58,
             "IFFT 把频域的 $X_k$ 一次变成时域的 $x_n$，FFT 做反变换；两者是 OFDM 的调制解调核心",
             fontsize=8.8, color="#333333")
    ax1.text(3.30, y1 - 0.18, "频域输入 $X_k$", ha="center", fontsize=8,
             color=SECONDARY)
    ax1.text(4.92, y1 - 0.18, "时域 $x_n$ + CP", ha="center", fontsize=8,
             color=PRIMARY)

    N = 2.0 ** np.arange(4, 15)
    direct = N ** 2
    fft = (N / 2) * np.log2(N)
    ax2.loglog(N, direct, color=SECONDARY, lw=1.8,
               label="直接 IDFT：$N^2$ 次乘法")
    ax2.loglog(N, fft, color=PRIMARY, lw=1.8,
               label="IFFT：$(N/2)\\log_2 N$ 次乘法")
    for n, tag, off in ((64, "Wi-Fi 64 点：4096 降到 192（21 倍）", (10, 22)),
                        (2048, "LTE 2048 点：4.2M 降到 11264（372 倍）", (-12, 24))):
        d, f_ = n * n, (n / 2) * np.log2(n)
        ax2.plot([n], [d], "o", color=SECONDARY, ms=5)
        ax2.plot([n], [f_], "o", color=PRIMARY, ms=5)
        ax2.annotate(tag, xy=(n, f_), xytext=off, textcoords="offset points",
                     fontsize=8.2, color=PRIMARY,
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax2.set_xlabel("子载波数 N（对数刻度）")
    ax2.set_ylabel("乘法次数（对数刻度）")
    ax2.set_title("IFFT 把复杂度从 $O(N^2)$ 降到 $O(N\\log N)$", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "5.21", "ofdm-ifft-fft", output_dir)


def _ofdma_users(output_dir: Path | None = None) -> Path:
    """2. OFDMA 多址：按子载波把用户分开，调度器把子载波分给信道好的用户。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    k = np.arange(1, 13)
    gain_a = 14.0 - 1.1 * (k - 1)
    gain_b = 1.5 + 1.1 * (k - 1)
    gain_c = 12.0 - 1.8 * np.abs(k - 6.5)

    ax1.plot(k, gain_a, "-o", color=PRIMARY, ms=4, lw=1.6, label="用户 A")
    ax1.plot(k, gain_b, "-s", color=ACCENT, ms=4, lw=1.6, label="用户 B")
    ax1.plot(k, gain_c, "-^", color=ORANGE, ms=4, lw=1.6, label="用户 C")
    ax1.axvspan(0.5, 4.5, color=PRIMARY, alpha=0.10, lw=0)
    ax1.axvspan(4.5, 8.5, color=ORANGE, alpha=0.10, lw=0)
    ax1.axvspan(8.5, 12.5, color=ACCENT, alpha=0.10, lw=0)
    for x in (4.5, 8.5):
        ax1.axvline(x, color=GREY, ls="--", lw=0.9)
    ax1.text(2.5, 15.2, "分给 A", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(6.5, 15.2, "分给 C", ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(10.5, 15.2, "分给 B", ha="center", fontsize=8.5, color=ACCENT)
    ax1.set_xlim(0.5, 12.5)
    ax1.set_ylim(0, 19)
    ax1.set_xlabel("子载波序号 k")
    ax1.set_ylabel("信道增益 (dB)")
    ax1.set_title("不同用户在不同子载波上信道更好", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper center", ncol=3, frameon=False, fontsize=8)

    # 右侧分配网格：低频给 A、中频给 C、高频给 B
    groups = [(0, 4, "用户 A", PRIMARY, "#DCEEF8"),
              (4, 8, "用户 C", ORANGE, "#FDE8CC"),
              (8, 12, "用户 B", ACCENT, "#E3F2E8")]
    for k0, k1, name, ec, fc in groups:
        ax2.add_patch(Rectangle((0, k0), 8, k1 - k0, facecolor=fc,
                                edgecolor=ec, lw=1.3))
        ax2.text(4, (k0 + k1) / 2, name, ha="center", va="center",
                 fontsize=9.5, color=ec)
    for t in range(1, 8):
        ax2.axvline(t, color="white", lw=0.8)
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 13.2)
    ax2.set_xlabel("OFDM 符号（时间）")
    ax2.set_ylabel("子载波（频率）")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("调度结果：同一时刻多用户共享不同子载波", fontsize=10)
    ax2.text(0, 12.5, "低频子载波分给 A（它在这里信道最好）", ha="left",
             fontsize=8, color=PRIMARY)
    return save(fig, "5.21", "ofdma-users", output_dir)


def _resource_grid(output_dir: Path | None = None) -> Path:
    """2.1 时频资源网格：RE、RB（12 子载波 x 7 符号）与用户/导频分配。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.6)
    n_sub, n_sym = 12, 14
    pilot_rows, pilot_cols = {1, 5, 9}, {0, 4, 8, 12}

    def kind(k, t):
        if k in pilot_rows and t in pilot_cols:
            return "P"
        if t < 4:
            return "A" if k < 6 else "B"
        if t < 7:
            return "C" if k < 8 else "A"
        if t < 11:
            return "B" if k < 4 else "C"
        return "A" if k < 6 else "B"

    styles = {
        "A": ("#DCEEF8", PRIMARY, ""),
        "B": ("#E3F2E8", ACCENT, ""),
        "C": ("#FDE8CC", ORANGE, ""),
        "P": ("#F7E7A0", GREY, "P"),
    }
    for k in range(n_sub):
        for t in range(n_sym):
            fc, ec, mark = styles[kind(k, t)]
            ax.add_patch(Rectangle((t, k), 0.92, 0.92, facecolor=fc,
                                   edgecolor=ec, lw=0.6))
            if mark:
                ax.text(t + 0.46, k + 0.46, mark, ha="center", va="center",
                        fontsize=6.5, color="#555555")

    for t0 in (0, 7):
        ax.add_patch(Rectangle((t0 - 0.06, -0.06), 7.04, 12.04, fill=False,
                               edgecolor=SECONDARY, lw=1.9, ls="--"))

    ax.text(0, 12.55,
            "虚线框 = 1 个 RB：12 子载波 x 7 符号 = 84 个 RE，占 180 kHz x 0.5 ms",
            fontsize=8.8, color=SECONDARY)
    ax.annotate("1 个 RE（最小单元）\n= 1 子载波 x 1 符号",
                xy=(12.46, 4.46), xytext=(14.3, 4.46), fontsize=8,
                color="#333333", va="center",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))

    handles = [
        Rectangle((0, 0), 1, 1, facecolor="#DCEEF8", edgecolor=PRIMARY, label="用户 A"),
        Rectangle((0, 0), 1, 1, facecolor="#E3F2E8", edgecolor=ACCENT, label="用户 B"),
        Rectangle((0, 0), 1, 1, facecolor="#FDE8CC", edgecolor=ORANGE, label="用户 C"),
        Rectangle((0, 0), 1, 1, facecolor="#F7E7A0", edgecolor=GREY, label="导频 RE"),
        Rectangle((0, 0), 1, 1, fill=False, edgecolor=SECONDARY, ls="--", label="RB 边界"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.28),
              ncol=5, frameon=False, fontsize=8.2)
    ax.set_xlim(-0.3, 17.6)
    ax.set_ylim(-1.0, 13.4)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("OFDM 符号（时间，14 个符号 = 1 ms）")
    ax.set_ylabel("子载波（频率，15 kHz x 12 = 180 kHz）")
    ax.set_title("时频资源网格：RE 是格子，RB 是调度单位", fontsize=11)
    return save(fig, "5.21", "resource-grid", output_dir)


def _mimo_overview(output_dir: Path | None = None) -> Path:
    """3. MIMO 概述：空间分集、空间复用与波束赋形三张示意。"""
    fig, axes = panel_grid(3, width=3.4, height=3.2)

    def ant(ax, x, y):
        ax.plot([x, x], [y - 0.32, y + 0.32], color="#000000", lw=1.8)
        ax.plot([x - 0.12, x, x + 0.12], [y + 0.24, y + 0.36, y + 0.24],
                color="#000000", lw=1.3)

    for ax in axes:
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 4)
        ax.axis("off")

    # 空间分集
    ax = axes[0]
    ant(ax, 0.8, 2.0)
    ant(ax, 3.2, 2.7)
    ant(ax, 3.2, 1.3)
    _arrow(ax, (0.95, 2.15), (3.05, 2.65), color=PRIMARY)
    _arrow(ax, (0.95, 1.85), (3.05, 1.35), color=ACCENT)
    ax.text(0.8, 1.25, "同一份\n数据", ha="center", fontsize=8, color="#333333")
    ax.text(3.2, 0.95, "两路\n合并", ha="center", fontsize=8, color="#333333")
    ax.text(2.0, 3.5, "空间分集", ha="center", fontsize=10, color=PRIMARY)
    ax.text(2.0, 0.22, "同一数据走两条独立衰落路径\n靠分集抗深衰落，不增速率",
            ha="center", fontsize=8, color="#333333")

    # 空间复用
    ax = axes[1]
    ant(ax, 0.8, 2.7)
    ant(ax, 0.8, 1.3)
    ant(ax, 3.2, 2.7)
    ant(ax, 3.2, 1.3)
    _arrow(ax, (0.95, 2.72), (3.05, 2.72), color=PRIMARY)
    _arrow(ax, (0.95, 1.28), (3.05, 1.28), color=ACCENT)
    _arrow(ax, (0.95, 2.55), (3.05, 1.45), color=GREY, lw=0.9, style="-")
    _arrow(ax, (0.95, 1.45), (3.05, 2.55), color=GREY, lw=0.9, style="-")
    ax.text(0.62, 2.7, "$x_1$", ha="right", va="center", fontsize=8.5)
    ax.text(0.62, 1.3, "$x_2$", ha="right", va="center", fontsize=8.5)
    ax.text(3.4, 2.7, "$y_1$", ha="left", va="center", fontsize=8.5)
    ax.text(3.4, 1.3, "$y_2$", ha="left", va="center", fontsize=8.5)
    ax.text(2.0, 3.5, "空间复用", ha="center", fontsize=10, color=ACCENT)
    ax.text(2.0, 0.22, "同频同时发两路独立数据\n信道满秩时容量约翻倍",
            ha="center", fontsize=8, color="#333333")

    # 波束赋形
    ax = axes[2]
    for y in (1.2, 1.75, 2.3, 2.85):
        ant(ax, 0.7, y)
        _arrow(ax, (0.85, y), (3.0, 2.0), color=PRIMARY, lw=1.0)
    ax.plot([3.25], [2.0], "o", color=SECONDARY, ms=7)
    ax.text(3.3, 2.3, "目标用户", ha="center", fontsize=8, color=SECONDARY)
    ax.text(0.7, 0.85, "4 阵元\n相位加权 $w_n$", ha="center", fontsize=7.8,
            color="#333333")
    ax.text(2.0, 3.5, "波束赋形", ha="center", fontsize=10, color=ORANGE)
    ax.text(2.0, 0.22, "按相位加权把能量指向目标用户\n干扰方向压低",
            ha="center", fontsize=8, color="#333333")

    fig.suptitle("MIMO 的三项空间能力（原理与容量详见 5.23）", fontsize=11, y=1.03)
    return save(fig, "5.21", "mimo-overview", output_dir)


def _wifi_lte_nr_compare(output_dir: Path | None = None) -> Path:
    """4. 系统整合：Wi-Fi 6 / LTE / NR 关键差异并排对照。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.0)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.75, 7.45)
    ax.axis("off")

    cols = [
        ("Wi-Fi 6（802.11ax）", 1.95, 2.65, PRIMARY, "#EAF2F8"),
        ("LTE（4G）", 4.70, 2.65, ACCENT, "#E8F5EE"),
        ("NR（5G）", 7.45, 2.65, SECONDARY, "#FDF2E3"),
    ]
    for name, x, w, ec, fc in cols:
        ax.add_patch(Rectangle((x, 6.72), w, 0.56, facecolor=fc,
                               edgecolor=ec, lw=1.3))
        ax.text(x + w / 2, 7.0, name, ha="center", va="center", fontsize=9.2,
                color=ec)

    rows = [
        ("多址接入", ["OFDMA + CSMA/CA", "下行 OFDMA\n上行 SC-FDMA", "OFDMA\n灵活参数集"]),
        ("子载波间隔", ["312.5 kHz\n（20 MHz，64 点 FFT）", "15 kHz", "$15 \\times 2^{\\mu}$ kHz\n（$\\mu$ = 0..3）"]),
        ("MIMO", ["上下行 MU-MIMO\n最多 8 流", "$4\\times2$ / $4\\times4$ MIMO", "Massive MIMO\n+ 波束赋形"]),
        ("最高调制", ["1024-QAM", "64-QAM", "256-QAM"]),
        ("信道编码", ["LDPC", "Turbo", "LDPC（数据）\nPolar（控制）"]),
        ("调度与重传", ["CSMA/CA\n块确认 BA", "动态调度 + HARQ", "动态调度 + HARQ\n多波束"]),
    ]
    for i, (label, vals) in enumerate(rows):
        yc = 6.05 - i * 0.93
        ax.add_patch(Rectangle((0.05, yc - 0.42), 1.65, 0.84, facecolor="#F4F4F4",
                               edgecolor=GREY, lw=1.0))
        ax.text(0.875, yc, label, ha="center", va="center", fontsize=8.8,
                color="#333333")
        for (name, x, w, ec, fc), val in zip(cols, vals):
            ax.add_patch(Rectangle((x, yc - 0.42), w, 0.84, facecolor="white",
                                   edgecolor=ec, lw=1.0))
            ax.text(x + w / 2, yc, val, ha="center", va="center", fontsize=8.2)

    ax.set_title("Wi-Fi / LTE / NR 如何整合多载波、多址、多天线与编码", fontsize=11)
    return save(fig, "5.21", "wifi-lte-nr-compare", output_dir)


def _numerology(output_dir: Path | None = None) -> Path:
    """4.4 5G 参数集：mu = 0..3 的符号长度与 CP 长度（横轴统一 71.4 us）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.7)
    mus = [0, 1, 2, 3]
    total = 71.36
    for i, mu in enumerate(mus):
        df = 15 * 2 ** mu
        t_u = 1000.0 / df
        t_cp = 4.69 / (2 ** mu)
        t_sym = t_u + t_cp
        y = 3 - i
        n_sym = int(round(total / t_sym))
        for s in range(n_sym):
            x0 = s * t_sym
            ax.add_patch(Rectangle((x0, y - 0.28), t_cp, 0.56,
                                   facecolor="#FDE8CC", edgecolor=ORANGE, lw=0.7))
            ax.add_patch(Rectangle((x0 + t_cp, y - 0.28), t_u, 0.56,
                                   facecolor="#DCEEF8", edgecolor=PRIMARY, lw=0.7))
        ax.text(-1.2, y, "$\\mu$=%d\n%d kHz" % (mu, df), ha="right", va="center",
                fontsize=8.8)
        ax.text(total + 1.0, y,
                "$T_u$ = %.1f $\\mu$s，CP = %.2f $\\mu$s" % (t_u, t_cp),
                ha="left", va="center", fontsize=8.2)
    ax.text(0, 3.55,
            "同一段时间（71.4 $\\mu$s）里：$\\mu$=0 只有 1 个符号，$\\mu$=3 有 8 个符号",
            fontsize=8.6, color="#333333")
    ax.set_xlim(-10.5, 104)
    ax.set_ylim(-0.7, 3.85)
    ax.set_xticks([0, 10, 20, 30, 40, 50, 60, 70])
    ax.set_yticks([])
    ax.set_xlabel("时间 ($\\mu$s)")
    handles = [
        Rectangle((0, 0), 1, 1, facecolor="#FDE8CC", edgecolor=ORANGE, label="CP"),
        Rectangle((0, 0), 1, 1, facecolor="#DCEEF8", edgecolor=PRIMARY, label="有效符号 $T_u$"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.34),
              ncol=2, frameon=False, fontsize=8.5)
    ax.set_title("5G 参数集：$\\mu$ 每加 1，子载波间隔翻倍、符号与 CP 减半", fontsize=11)
    return save(fig, "5.21", "numerology", output_dir)


def _wifi_ofdm_symbol(output_dir: Path | None = None) -> Path:
    """走一遍：20 MHz Wi-Fi 符号（3.2 us + CP 0.8 us），多径延迟 0.2 us。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    t_cp, t_u, tau = 0.8, 3.2, 0.2
    h = 0.5

    def blk(y, x0, w, face, edge, label="", fs=8.6):
        ax.add_patch(Rectangle((x0, y - h / 2), w, h, facecolor=face,
                               edgecolor=edge, lw=1.1))
        if label:
            ax.text(x0 + w / 2, y, label, ha="center", va="center", fontsize=fs)

    y_tx, y_d, y_e, y_w = 4.2, 3.1, 2.0, 0.9
    blk(y_tx, 0, t_cp, "#FDE8CC", ORANGE, "CP 0.8 $\\mu$s")
    blk(y_tx, t_cp, t_u, "#DCEEF8", PRIMARY, "有效符号 3.2 $\\mu$s（64 点 IFFT）")
    blk(y_d, 0, t_cp, "#FDE8CC", ORANGE)
    blk(y_d, t_cp, t_u, "#DCEEF8", PRIMARY)
    blk(y_e, tau, t_cp, "#FDE8CC", ORANGE)
    blk(y_e, tau + t_cp, t_u, "#DCEEF8", PRIMARY)
    ax.add_patch(Rectangle((t_cp, y_w - h / 2), t_u, h, facecolor="#E3F2E8",
                           edgecolor=GREEN, lw=1.3))
    ax.text(t_cp + t_u / 2, y_w, "FFT 窗口：截取 3.2 $\\mu$s", ha="center",
            va="center", fontsize=8.6)
    for x in (t_cp, t_cp + t_u):
        ax.axvline(x, color=GREEN, ls="--", lw=1.0)

    for y, name in ((y_tx, "发送符号"), (y_d, "直达径"),
                    (y_e, "多径 +0.2 $\\mu$s"), (y_w, "FFT 窗口")):
        ax.text(-0.12, y, name, ha="right", va="center", fontsize=8.8)

    ax.annotate("", xy=(0, 4.72), xytext=(t_cp, 4.72),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(t_cp / 2, 4.82, "0.8", ha="center", fontsize=8, color=ORANGE)
    ax.annotate("", xy=(t_cp, 4.72), xytext=(t_cp + t_u, 4.72),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text(t_cp + t_u / 2, 4.82,
            "3.2 $\\mu$s：$\\Delta f$ = 312.5 kHz，20 MHz = 64 x 312.5 kHz",
            ha="center", fontsize=8, color=PRIMARY)
    ax.annotate("", xy=(0, 2.36), xytext=(tau, 2.36),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(tau + 0.12, 2.48, "0.2 $\\mu$s 小于 CP 0.8 $\\mu$s", ha="left",
            fontsize=8, color=SECONDARY)
    ax.text(0, 0.16,
            "回声尾巴落进 CP，FFT 窗口内没有 ISI；$2\\times2$ MIMO 在同一符号上并行发两条空间流",
            fontsize=8.2, color="#333333")
    ax.set_xlim(-1.75, 4.85)
    ax.set_ylim(0, 5.15)
    ax.set_yticks([])
    ax.set_xlabel("时间 ($\\mu$s)")
    ax.set_title("一个 20 MHz Wi-Fi OFDM 符号：3.2 $\\mu$s 有效符号 + 0.8 $\\mu$s CP")
    return save(fig, "5.21", "wifi-ofdm-symbol", output_dir)


def _rx_chain(output_dir: Path | None = None) -> Path:
    """5. 接收链路：从天线阵列到信息比特的七步流程与对应章节。"""
    nodes = flow_nodes([
        ("ant", "天线阵列\n多副天线"),
        ("rf", "射频前端\nLNA + 混频\n（4.44）"),
        ("adc", "ADC\n模数转换"),
        ("sync", "时频同步\n信道估计（5.19）"),
        ("fft", "去 CP + FFT\n频域均衡"),
        ("demap", "QAM 解映射\n解交织"),
        ("dec", "信道译码\nLDPC/Turbo（5.18）"),
        ("harq", "HARQ + 协议栈\n恢复信息比特", "end"),
    ])
    edges = [
        ("ant", "rf"), ("rf", "adc"), ("adc", "sync"),
        ("sync", "fft"), ("fft", "demap"), ("demap", "dec"), ("dec", "harq"),
    ]
    clusters = [
        ("rf_part", ["ant", "rf", "adc"], "射频与模数转换"),
        ("bb_part", ["sync", "fft", "demap", "dec", "harq"], "数字基带处理"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", clusters=clusters)
    return save_dot(dot, "5.21", "rx-chain", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _system_architecture(output_dir),
        _cp_multipath(output_dir),
        _ofdm_ifft_fft(output_dir),
        _ofdma_users(output_dir),
        _resource_grid(output_dir),
        _mimo_overview(output_dir),
        _wifi_lte_nr_compare(output_dir),
        _numerology(output_dir),
        _wifi_ofdm_symbol(output_dir),
        _rx_chain(output_dir),
    ]
