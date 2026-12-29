"""4.44 RFIC 接收机：三种架构链与镜像频率折叠。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.44"]


def _block(ax, x, y, w, h, text, facecolor, edgecolor, fontsize=7.8):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=1.1,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, color="#222222")


def _chain(ax, y, label, blocks, lo_text, color):
    from matplotlib.patches import FancyArrowPatch

    ax.text(0.15, y + 0.28, label, fontsize=9.2, color=color,
            fontweight="bold", ha="left", va="center")
    x = 1.3
    bw, bh, gap = 1.05, 0.62, 0.16
    for i, text in enumerate(blocks):
        _block(ax, x, y, bw, bh, text, "#EAF2F8", PRIMARY)
        if i < len(blocks) - 1:
            ax.add_patch(
                FancyArrowPatch(
                    (x + bw + 0.01, y + bh / 2),
                    (x + bw + gap - 0.02, y + bh / 2),
                    arrowstyle="-|>", color="#333333", linewidth=1.0,
                    mutation_scale=8,
                )
            )
        x += bw + gap
    ax.text(x - 0.05, y + bh / 2, lo_text, fontsize=7.6, color=SECONDARY,
            ha="left", va="center")


def _architectures(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(11.2, 5.8))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    _chain(
        ax, 4.65, "超外差",
        ["天线\nRF 滤波", "LNA", "RF 滤波", "混频 1", "IF 滤波\n放大", "混频 2", "基带\nADC"],
        "LO1=RF-IF1\nLO2=IF1", SECONDARY,
    )
    _chain(
        ax, 2.65, "零中频",
        ["天线\nRF 滤波", "LNA", "I/Q 混频", "低通滤波", "VGA", "ADC"],
        "LO=RF（正交）", PRIMARY,
    )
    _chain(
        ax, 0.65, "低中频",
        ["天线\nRF 滤波", "LNA", "I/Q 混频", "复数带通", "ADC", "数字下变频"],
        "LO=RF±IF", ACCENT,
    )

    ax.text(1.35, 5.72, "三种接收机架构：变频次数与镜像处理方式不同",
            fontsize=12, fontweight="bold", color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.44", "receiver-architectures", output_dir)


def _image_frequency(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_rf, ax_if) = plt.subplots(
        2, 1, figsize=(9.4, 5.6), gridspec_kw={"height_ratios": [1.15, 0.75]}
    )

    f_lo, f_if = 1400.0, 175.42
    f_rf = f_lo + f_if
    f_im = f_lo - f_if

    for ax in (ax_rf, ax_if):
        ax.set_yticks([])
        for spine in ["left", "right", "top"]:
            ax.spines[spine].set_visible(False)

    ax_rf.set_xlim(1150, 1650)
    ax_rf.set_ylim(0, 1.35)
    ax_rf.axvline(f_lo, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax_rf.text(f_lo, 1.18, "LO\n1400 MHz", ha="center", fontsize=8.4,
               color="#555555")
    ax_rf.annotate("", xy=(f_lo, 0.72), xytext=(f_rf, 0.72),
                   arrowprops={"arrowstyle": "<->", "color": "#777777", "lw": 1.0})
    ax_rf.text((f_lo + f_rf) / 2, 0.78, "IF", ha="center", fontsize=8.4,
               color="#555555")
    ax_rf.annotate("", xy=(f_lo, 0.52), xytext=(f_im, 0.52),
                   arrowprops={"arrowstyle": "<->", "color": "#777777", "lw": 1.0})
    ax_rf.text((f_lo + f_im) / 2, 0.58, "IF", ha="center", fontsize=8.4,
               color="#555555")

    ax_rf.plot([f_rf], [0.95], marker="v", markersize=11, color=ACCENT)
    ax_rf.text(f_rf, 1.02, "有用信号\n1575.42 MHz", ha="center", fontsize=8.6,
               color=ACCENT)
    ax_rf.plot([f_im], [0.95], marker="v", markersize=11, color=SECONDARY)
    ax_rf.text(f_im, 1.02, "镜像\n1224.58 MHz", ha="center", fontsize=8.6,
               color=SECONDARY)
    ax_rf.set_xlabel("射频频率 (MHz)")
    ax_rf.set_title("超外差：有用信号与镜像关于 LO 对称，混频后落到同一中频",
                    fontsize=10.5, fontweight="bold", color="#333333")

    ax_if.set_xlim(0, 360)
    ax_if.set_ylim(0, 1.05)
    ax_if.plot([f_if, f_if], [0, 0.85], color=SECONDARY, linewidth=6, alpha=0.7)
    ax_if.text(f_if, 0.92, "两者重叠在 IF = 175.42 MHz", ha="center",
               fontsize=9, color=SECONDARY)
    ax_if.set_xlabel("中频 (MHz)")
    ax_if.text(5, 0.18, "若 LO=RF（零中频），镜像就是自身，改用 I/Q 两路分离正负频率。",
               fontsize=8.6, color=PRIMARY)

    fig.tight_layout()
    return save_svg(fig, "4.44", "image-frequency-fold", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.44）：收发链路、设计流程、收发机框图与架构细节
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import FancyArrowPatch

from primitives import ACCENT as P_ACCENT
from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save

C_RF, E_RF = "#FFF4E0", ORANGE
C_BB, E_BB = "#EAF2F8", PRIMARY
C_DATA, E_DATA = "#E8F5EE", P_ACCENT
C_DIG, E_DIG = "#F4F4F4", GREY


def _arrow(ax, x0, y0, x1, y1, color="#333333", lw=1.1, style="-|>"):
    ax.add_patch(
        FancyArrowPatch(
            (x0, y0), (x1, y1), arrowstyle=style, color=color,
            linewidth=lw, mutation_scale=10, shrinkA=0, shrinkB=0,
        )
    )


def _box(ax, x, y, w, h, title, sub=None, facecolor="#EAF2F8", edgecolor=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=1.2,
        )
    )
    if sub is None:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=8.6, color="#222222")
    else:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center", fontsize=9.0,
                color="#222222", fontweight="bold")
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center", fontsize=7.6, color="#444444")


def _rf_trx_chain(output_dir: Path | None) -> Path:
    """2.1 收发链路四段：射频前端、模拟基带、ADC/DAC、数字基带。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.6, 5.4))
    ax.set_xlim(0, 11.7)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    bw, bh, gap = 1.78, 1.02, 0.32
    xs = [0.5 + i * (bw + gap) for i in range(5)]
    y_rx, y_tx = 3.45, 0.85

    ax.text(5.85, 5.72, "收发链路四段：射频前端 $\\to$ 模拟基带 $\\to$ ADC/DAC $\\to$ 数字基带",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#333333")
    ax.text(5.85, 5.25, "频率一路下降：RF（GHz）$\\to$ 中频 / 模拟基带（MHz）$\\to$ 基带（kHz~MHz）$\\to$ 数字比特流",
            ha="center", va="center", fontsize=9.0, color="#555555")
    ax.text(xs[0], 4.68, "接收链路 RX", ha="left", va="center", fontsize=9.5,
            fontweight="bold", color=PRIMARY)
    ax.text(xs[0], 0.34, "发射链路 TX", ha="left", va="center", fontsize=9.5,
            fontweight="bold", color=SECONDARY)

    rx = [
        ("天线\n（电磁波）", C_DIG, E_DIG),
        ("RF 前端\nLNA + 混频器", C_RF, E_RF),
        ("模拟基带\n滤波 + VGA", C_BB, E_BB),
        ("ADC\n（模数转换）", C_DATA, E_DATA),
        ("数字基带 / DSP\n解调 + 纠错", C_DIG, E_DIG),
    ]
    tx = [
        ("天线\n（电磁波）", C_DIG, E_DIG),
        ("RF 前端\nPA + 上变频", C_RF, E_RF),
        ("模拟基带\n滤波 + VGA", C_BB, E_BB),
        ("DAC\n（数模转换）", C_DATA, E_DATA),
        ("数字基带 / DSP\n调制 + 编码", C_DIG, E_DIG),
    ]
    for i, (text, fc, ec) in enumerate(rx):
        _block(ax, xs[i], y_rx, bw, bh, text, fc, ec, fontsize=8.4)
        if i < 4:
            _arrow(ax, xs[i] + bw + 0.02, y_rx + bh / 2, xs[i + 1] - 0.02, y_rx + bh / 2)
    for i, (text, fc, ec) in enumerate(tx):
        _block(ax, xs[i], y_tx, bw, bh, text, fc, ec, fontsize=8.4)
        if i < 4:
            _arrow(ax, xs[i + 1] - 0.02, y_tx + bh / 2, xs[i] + bw + 0.02, y_tx + bh / 2)

    lo_x, lo_y, lo_w, lo_h = xs[1] + 0.15, 2.12, 1.9, 0.62
    _block(ax, lo_x, lo_y, lo_w, lo_h, "频率综合器（LO）\n给混频器供本振", C_RF, E_RF, fontsize=8.0)
    cx = lo_x + lo_w / 2
    _arrow(ax, cx, lo_y + lo_h + 0.02, cx, y_rx - 0.02, color=SECONDARY, lw=1.2)
    _arrow(ax, cx, lo_y - 0.02, cx, y_tx + bh + 0.02, color=SECONDARY, lw=1.2)

    return save(fig, "4.44", "rf-trx-chain", output_dir)


def _rfic_design_flow(output_dir: Path | None) -> Path:
    """2.2 RFIC 设计流程：规格到测试的十个阶段与各阶段工具。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.8, 5.0))
    ax.set_xlim(0, 11.9)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.text(5.95, 4.95, "RFIC 设计流程：前仿真查功能，后仿真查寄生，最后流片测试",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#333333")

    stages = [
        ("应用规格", "标准 / 频段 / 指标", C_BB, E_BB),
        ("链路预算", "NF / IIP3 / 增益分配", C_BB, E_BB),
        ("架构选型", "超外差 / 零中频 / 低中频", C_BB, E_BB),
        ("模块划分", "LNA / 混频器 / PA / PLL", C_BB, E_BB),
        ("原理图设计", "Virtuoso 原理图输入", C_RF, E_RF),
        ("前仿真", "SP / AC / HB / PSS", C_RF, E_RF),
        ("版图设计", "Layout / DRC / LVS", C_DATA, E_DATA),
        ("后仿真", "EM 仿真 + 寄生提取", C_DATA, E_DATA),
        ("流片", "Tape-out（MPW）", C_DIG, E_DIG),
        ("测试", "探针台 / VNA / 频谱仪", C_DIG, E_DIG),
    ]
    bw, bh, gap = 1.9, 1.05, 0.42
    xs = [0.35 + i * (bw + gap) for i in range(5)]
    y1, y2 = 3.25, 0.85

    for i in range(5):
        title, sub, fc, ec = stages[i]
        _box(ax, xs[i], y1, bw, bh, title, sub, fc, ec)
        if i < 4:
            _arrow(ax, xs[i] + bw + 0.02, y1 + bh / 2, xs[i + 1] - 0.02, y1 + bh / 2)
    for k in range(5):
        title, sub, fc, ec = stages[5 + k]
        x = xs[4 - k]
        _box(ax, x, y2, bw, bh, title, sub, fc, ec)
        if k < 4:
            _arrow(ax, x - 0.02, y2 + bh / 2, xs[4 - k - 1] + bw + 0.02, y2 + bh / 2)

    x_turn = xs[4] + bw / 2
    _arrow(ax, x_turn, y1 - 0.02, x_turn, y2 + bh + 0.02, color=ORANGE, lw=1.4)
    ax.text(x_turn + 0.15, (y1 + y2 + bh) / 2, "进入下一阶段", ha="left", va="center",
            fontsize=8.5, color=ORANGE)
    return save(fig, "4.44", "rfic-design-flow", output_dir)


def _trx_overview(output_dir: Path | None) -> Path:
    """2.3 收发机框图：接收链路、发射链路与共用的本振。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.9, 5.2))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(6.0, 5.1, "收发机三件套：接收链路、发射链路与共用的本振",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#333333")

    bw, bh, gap = 1.55, 0.78, 0.22
    xs = [2.45 + i * (bw + gap) for i in range(5)]
    y_rx, y_tx = 3.55, 0.78

    _block(ax, 0.35, y_tx, 1.65, y_rx + bh - y_tx, "天线\n（收发共用，\n经双工器隔离）",
           C_DIG, E_DIG, fontsize=8.2)

    rx = ["BAW/SAW\n带通滤波", "LNA", "下变频\n混频", "基带滤波\n+ VGA", "ADC"]
    tx = ["双工器", "PA", "上变频\n混频", "基带滤波\n+ VGA", "DAC"]
    for i, text in enumerate(rx):
        _block(ax, xs[i], y_rx, bw, bh, text, C_BB, E_BB, fontsize=8.4)
        if i < 4:
            _arrow(ax, xs[i] + bw + 0.02, y_rx + bh / 2, xs[i + 1] - 0.02, y_rx + bh / 2)
    for i, text in enumerate(tx):
        _block(ax, xs[i], y_tx, bw, bh, text, C_RF, E_RF, fontsize=8.4)
        if i < 4:
            _arrow(ax, xs[i + 1] - 0.02, y_tx + bh / 2, xs[i] + bw + 0.02, y_tx + bh / 2)

    _arrow(ax, 2.02, y_rx + bh / 2, xs[0] - 0.02, y_rx + bh / 2)
    _arrow(ax, xs[0] - 0.02, y_tx + bh / 2, 2.02, y_tx + bh / 2)

    ax.text(xs[4] + bw + 0.12, y_rx + bh / 2, "去数字\n基带", ha="left", va="center", fontsize=8.2, color="#555555")
    ax.text(xs[4] + bw + 0.12, y_tx + bh / 2, "来自\n数字基带", ha="left", va="center", fontsize=8.2, color="#555555")

    ax.text(xs[0], 4.55, "接收链路 RX", ha="left", va="center", fontsize=9.5, fontweight="bold", color=PRIMARY)
    ax.text(xs[0], 0.32, "发射链路 TX", ha="left", va="center", fontsize=9.5, fontweight="bold", color=SECONDARY)

    mix_cx = xs[2] + bw / 2
    _block(ax, mix_cx - 1.35, 2.10, 2.7, 0.66, "频率综合器（LO）\n提供本振信号", C_DATA, E_DATA, fontsize=8.4)
    _arrow(ax, mix_cx, 2.78, mix_cx, y_rx - 0.02, color=P_ACCENT, lw=1.3)
    _arrow(ax, mix_cx, 2.08, mix_cx, y_tx + bh + 0.02, color=P_ACCENT, lw=1.3)
    return save(fig, "4.44", "trx-overview", output_dir)


def _gps_walkthrough(output_dir: Path | None) -> Path:
    """走一遍 GPS：1575.42 MHz 经两级混频降到 4.092 MHz 的三段频谱。"""
    fig, axes = panel_grid(3, ncols=1, width=8.4, height=2.3)

    def peak(ax, fc, amp, color, width, label):
        f = np.linspace(fc - 5 * width, fc + 5 * width, 300)
        y = amp * np.exp(-0.5 * ((f - fc) / width) ** 2)
        ax.plot(f, y, color=color, lw=1.7, label=label)
        ax.fill_between(f, 0, y, color=color, alpha=0.16, lw=0)

    # (1) 天线 / RF 滤波后
    ax = axes[0]
    peak(ax, 1224.58, 0.82, SECONDARY, 9, "镜像 1224.58 MHz")
    peak(ax, 1575.42, 1.0, PRIMARY, 9, "有用信号 1575.42 MHz")
    ax.axvline(1400, color=GREY, ls="--", lw=1.1)
    ax.text(1400, 1.28, "LO1 = 1400 MHz", ha="center", va="top", fontsize=8.5, color="#555555")
    for x0 in (1224.58, 1400):
        x1 = x0 + 175.42
        ax.annotate("", xy=(x1, 0.42), xytext=(x0, 0.42),
                    arrowprops=dict(arrowstyle="<->", color="#777777", lw=1.0))
        ax.text((x0 + x1) / 2, 0.48, "IF1=175.42", ha="center", fontsize=8.0, color="#555555")
    ax.set_xlim(1120, 1680)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("第 1 步：天线 / RF 滤波后，有用信号与镜像都在射频频段", fontsize=10)

    # (2) 混频 1 后
    ax = axes[1]
    peak(ax, 175.42, 0.9, SECONDARY, 7, "镜像也落到 175.42 MHz")
    peak(ax, 175.42, 1.0, PRIMARY, 3.5, "有用信号 175.42 MHz")
    ax.annotate("两者重叠，\n无法再分离", xy=(175.42, 0.95), xytext=(228, 0.95),
                fontsize=8.6, color="#333333", va="center",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.text(298, 0.22, "下一步：LO2 = 175.42 MHz", ha="right", fontsize=8.4, color="#555555")
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("第 2 步：混频 1 后，镜像与有用信号都落在 IF1 = 175.42 MHz", fontsize=10)

    # (3) 混频 2 后
    ax = axes[2]
    peak(ax, 4.092, 1.0, PRIMARY, 0.32, "IF2 = 4.092 MHz")
    ax.annotate("送 ADC 数字化", xy=(4.092, 1.0), xytext=(8.2, 0.78),
                fontsize=8.8, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("频率 (MHz)    路线：1575.42 $\\to$ 175.42 $\\to$ 4.092 MHz")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("第 3 步：混频 2 后搬到 IF2 = 4.092 MHz，再送 ADC", fontsize=10)
    return save(fig, "4.44", "gps-superhet-walk", output_dir)


def _if_tradeoff(output_dir: Path | None) -> Path:
    """3.1.2 高 IF 与低 IF：镜像距离 2f_IF 与 IR 滤波器 Q 的折中。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.0)
    f0 = 1575.42

    def filt(f, q):
        return 1.0 / np.sqrt(1.0 + (q * (f - f0) / f0) ** 2)

    def peak(ax, fc, amp, color, width, label):
        f = np.linspace(fc - 5 * width, fc + 5 * width, 300)
        y = amp * np.exp(-0.5 * ((f - fc) / width) ** 2)
        ax.plot(f, y, color=color, lw=1.6, label=label)
        ax.fill_between(f, 0, y, color=color, alpha=0.18, lw=0)

    # (a) 高 IF = 175.42 MHz
    ax = ax1
    f = np.linspace(1150, 1650, 1200)
    q_hi = 66
    h_hi = filt(f, q_hi)
    ax.plot(f, h_hi, color=GREEN, lw=1.9, label="IR 滤波器响应（Q=66）")
    peak(ax, 1224.58, 0.85, SECONDARY, 9, "镜像 1224.58 MHz")
    peak(ax, f0, 1.0, PRIMARY, 9, "有用信号 1575.42 MHz")
    ax.axvline(1400, color=GREY, ls="--", lw=1.1)
    ax.text(1400, 0.98, "LO1", ha="center", fontsize=8.0, color="#555555")
    ax.annotate("", xy=(f0, 1.18), xytext=(1224.58, 1.18),
                arrowprops=dict(arrowstyle="<->", color="#777777", lw=1.1))
    ax.text((1224.58 + f0) / 2, 1.22, "2$f_{IF}$ = 350.84 MHz", ha="center", fontsize=8.6, color="#555555")
    h_img = filt(1224.58, q_hi)
    ax.plot([1224.58], [h_img], "o", color=SECONDARY, ms=5)
    ax.annotate("镜像处仅 0.068\nIRR 约 23 dB", xy=(1224.58, h_img), xytext=(1235, 0.38),
                fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(1155, 0.16, "IF 信道滤波 Q 约 88（难片上）", fontsize=8.2, color="#333333")
    ax.set_xlim(1150, 1650)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.6)
    ax.set_title("(a) 高 IF = 175.42 MHz：镜像远", fontsize=10)

    # (b) 低 IF = 2 MHz
    ax = ax2
    f = np.linspace(1568, 1583, 1200)
    q_need, q_low = 5790, 800
    ax.plot(f, filt(f, q_need), color=GREEN, lw=1.9, label="Q=5790（达到 23 dB 所需）")
    ax.plot(f, filt(f, q_low), color=ORANGE, lw=1.5, ls="--", label="Q=800（不够）")
    peak(ax, 1571.42, 0.85, SECONDARY, 0.11, "镜像 1571.42 MHz")
    peak(ax, f0, 1.0, PRIMARY, 0.11, "有用信号 1575.42 MHz")
    ax.axvline(1573.42, color=GREY, ls="--", lw=1.1)
    ax.text(1573.42, 0.98, "LO1", ha="center", fontsize=8.0, color="#555555")
    ax.annotate("", xy=(f0, 1.18), xytext=(1571.42, 1.18),
                arrowprops=dict(arrowstyle="<->", color="#777777", lw=1.1))
    ax.text((1571.42 + f0) / 2, 1.22, "2$f_{IF}$ = 4 MHz", ha="center", fontsize=8.6, color="#555555")
    ax.plot([1571.42], [filt(1571.42, q_need)], "o", color=GREEN, ms=5)
    ax.annotate("Q=5790 时 IRR 约 23 dB", xy=(1571.42, filt(1571.42, q_need)), xytext=(1568.15, 0.17),
                fontsize=8.2, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("Q=800 时 IRR 仅 7 dB", xy=(1571.42, filt(1571.42, q_low)), xytext=(1568.15, 0.72),
                fontsize=8.2, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(1568.15, 1.08, "IF 信道滤波 Q 约 1（易片上）", fontsize=8.2, color="#333333")
    ax.set_xlim(1568, 1583)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("归一化幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.2)
    ax.set_title("(b) 低 IF = 2 MHz：镜像就在隔壁", fontsize=10)
    return save(fig, "4.44", "if-tradeoff", output_dir)


def _zero_if_challenges(output_dir: Path | None) -> Path:
    """3.2.2 零中频三个基带麻烦：DC 偏移、1/f 噪声、偶阶失真。"""
    fig, axes = panel_grid(3, width=4.1, height=3.5)

    def peak(ax, fc, amp, color, width, label=None):
        f = np.linspace(max(fc - 5 * width, ax.get_xlim()[0]), fc + 5 * width, 300)
        y = amp * np.exp(-0.5 * ((f - fc) / width) ** 2)
        ax.plot(f, y, color=color, lw=1.7, label=label)
        ax.fill_between(f, 0, y, color=color, alpha=0.16, lw=0)

    # (a) DC 偏移
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.3)
    peak(ax, 0, 1.15, SECONDARY, 0.13, "DC 偏移（0 Hz）")
    peak(ax, 2.4, 0.3, PRIMARY, 0.25, "有用信号")
    ax.axvspan(1.5, 3.3, color=PRIMARY, alpha=0.10, lw=0)
    ax.annotate("LO 自混频 /\n强干扰自混频", xy=(0.12, 1.05), xytext=(3.3, 0.95),
                fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(3.3, 0.55, "阻塞后级 VGA / ADC", fontsize=8.2, color="#333333")
    ax.set_xlabel("基带频率 (MHz)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("DC 偏移：0 Hz 处冒尖", fontsize=10)

    # (b) 1/f 噪声
    ax = axes[1]
    f = np.logspace(2, 9, 600)
    dens = 1e8 / f + 20
    ax.loglog(f, dens, color=SECONDARY, lw=1.9)
    ax.axhline(20, color=GREY, ls="--", lw=1.1)
    ax.text(2e6, 27, "热噪声底", fontsize=8.2, color="#555555")
    ax.axvspan(1e2, 1e5, color=PRIMARY, alpha=0.14, lw=0)
    ax.text(1.4e2, 2.4e8, "窄带信号频段", fontsize=8.3, color=PRIMARY)
    ax.annotate("1/f 噪声主导", xy=(3e3, 1e8 / 3e3), xytext=(1.2e5, 2.5e6),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(1e2, 1e9)
    ax.set_ylim(10, 1e9)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("噪声密度（示意）")
    ax.grid(True, which="both", ls="--")
    ax.set_title("1/f 噪声：靠近 0 Hz 被抬高", fontsize=10)

    # (c) 偶阶失真
    ax = axes[2]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.3)
    peak(ax, 1.0, 1.0, SECONDARY, 0.16, "干扰差拍 $f_2-f_1$")
    peak(ax, 3.2, 0.32, PRIMARY, 0.3, "有用信号")
    ax.axvspan(2.3, 4.1, color=PRIMARY, alpha=0.10, lw=0)
    ax.annotate("强干扰经二阶非线性\n差拍落进基带", xy=(1.05, 1.0), xytext=(1.7, 0.95),
                fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlabel("基带频率 (MHz)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("偶阶失真：干扰差拍落进基带", fontsize=10)
    return save(fig, "4.44", "zero-if-challenges", output_dir)


def _iq_mismatch(output_dir: Path | None) -> Path:
    """3.2.2 I/Q 失配相量图与 IRR 随失配下降曲线。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.2)

    # (a) 相量图：增益失配 eps 与相位失配 dphi
    eps = 0.10
    dphi_deg = 10.0
    dphi = np.deg2rad(dphi_deg)
    ax = ax1
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.annotate("", xy=(1.0, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2, ls="--"))
    ax.annotate("", xy=(0, 1.0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2, ls="--"))
    ax.text(0.52, 0.09, "理想 I", fontsize=8.3, color="#666666")
    ax.text(0.07, 0.72, "理想 Q", fontsize=8.3, color="#666666")

    qi = np.array([1.0 + eps, 0.0])
    qq = np.array([np.cos(np.pi / 2 + dphi), np.sin(np.pi / 2 + dphi)])
    sig = qi + qq
    ax.annotate("", xy=qi, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=qq, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(0.40, -0.18, "实际 I（长 1+$\\epsilon$）", fontsize=8.3, color=PRIMARY, ha="center")
    ax.text(-0.52, 1.14, "实际 Q（偏 $\\Delta\\phi$）", fontsize=8.3, color=PRIMARY, ha="left")
    ax.annotate("", xy=sig, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=P_ACCENT, lw=2.0))
    ax.text(sig[0] + 0.06, sig[1] - 0.02, "信号 I+jQ", fontsize=8.6, color=P_ACCENT)

    r_img = np.sqrt(eps ** 2 + dphi ** 2) / (2 + eps)
    img = -sig / np.linalg.norm(sig) * r_img
    ax.annotate("", xy=img, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.annotate("镜像泄漏：相对幅度 0.096\n（IRR 约 20 dB）", xy=img, xytext=(-1.25, -0.85),
                fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))

    th = np.deg2rad(np.linspace(90, 90 + dphi_deg, 30))
    ax.plot(0.34 * np.cos(th), 0.34 * np.sin(th), color=ORANGE, lw=1.2)
    ax.text(-0.40, 0.44, "$\\Delta\\phi$", fontsize=10, color=ORANGE)
    ax.annotate("", xy=(1.0 + eps, -0.07), xytext=(1.0, -0.07),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(1.06, -0.16, "$\\epsilon$", fontsize=10, color=ORANGE)
    ax.text(-1.25, -1.28, "示意取 $\\epsilon$=10%、$\\Delta\\phi$=10°；$\\epsilon$=1%、$\\Delta\\phi$=1° 时泄漏仅约 1%",
            fontsize=7.8, color="#555555")
    ax.set_xlim(-1.3, 1.45)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("同相 I")
    ax.set_ylabel("正交 Q")
    ax.grid(True, ls=":")
    ax.set_title("(a) I/Q 失配：两路不等长、不正交", fontsize=10)

    # (b) IRR 随失配下降
    ax = ax2
    m = np.logspace(-1, 1, 400)
    e = m / 100.0
    dp = np.deg2rad(m)
    irr_gain = 10 * np.log10((2 + e) ** 2 / e ** 2)
    irr_both = 10 * np.log10(((2 + e) ** 2 + dp ** 2) / (e ** 2 + dp ** 2))
    ax.semilogx(m, irr_gain, color=ORANGE, ls="--", lw=1.6, label="仅增益失配 $\\epsilon$")
    ax.semilogx(m, irr_both, color=PRIMARY, lw=1.9, label="$\\epsilon$ 与 $\\Delta\\phi$ 同数值（如 1% 配 1°）")
    ax.axhline(40, color=GREY, ls=":", lw=1.1)
    ax.text(0.115, 41.5, "40 dB 目标", fontsize=8.3, color="#555555")
    for mv, txt, off in ((1.0, "1% / 1°：IRR 约 40 dB", (8, 6)), (10.0, "10% / 10°：约 20 dB", (-12, 8))):
        ev, dpv = mv / 100.0, np.deg2rad(mv)
        yv = 10 * np.log10(((2 + ev) ** 2 + dpv ** 2) / (ev ** 2 + dpv ** 2))
        ax.plot([mv], [yv], "o", color=PRIMARY, ms=6)
        ax.annotate(txt, xy=(mv, yv), xytext=off, textcoords="offset points",
                    fontsize=8.4, color=PRIMARY, ha="right" if mv > 5 else "left")
    ax.set_xlim(0.1, 10)
    ax.set_ylim(10, 72)
    ax.set_xticks([0.1, 0.5, 1, 2, 5, 10], ["0.1", "0.5", "1", "2", "5", "10"])
    ax.set_xlabel("失配量 (%)（$\\epsilon$ 的百分比或 $\\Delta\\phi$ 的度数，对数刻度）")
    ax.set_ylabel("IRR (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=7.8)
    ax.set_title("(b) IRR 随失配迅速下降", fontsize=10)
    return save(fig, "4.44", "iq-mismatch-irr", output_dir)


def _low_if_spectrum(output_dir: Path | None) -> Path:
    """3.3 低中频：信号在 +IF、镜像在 -IF，复数带通滤波压镜像。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8)
    f_if = 2.0

    def peak(ax, fc, amp, color, width, label):
        f = np.linspace(fc - 5 * width, fc + 5 * width, 300)
        y = amp * np.exp(-0.5 * ((f - fc) / width) ** 2)
        ax.plot(f, y, color=color, lw=1.7, label=label)
        ax.fill_between(f, 0, y, color=color, alpha=0.18, lw=0)

    ax = ax1
    peak(ax, -f_if, 1.0, SECONDARY, 0.55, "镜像（-IF，强 50 dB）")
    peak(ax, f_if, 0.45, PRIMARY, 0.55, "有用信号（+IF）")
    ax.axvline(0, color=GREY, ls="--", lw=1.1)
    ax.text(-0.3, 1.18, "LO 在 0 Hz", ha="right", va="center", fontsize=8.3, color="#555555")
    ax.set_xlim(-10, 10)
    ax.set_ylim(0, 1.32)
    ax.set_xlabel("基带频率 (MHz)")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("(a) 低中频：信号在 +IF，镜像在 -IF", fontsize=10)

    ax = ax2
    f = np.linspace(-10, 10, 800)
    n = 5
    bw = 1.0
    h_db = -10 * n * np.log10(1 + ((f - f_if) / bw) ** 2)
    ax.plot(f, h_db, color=P_ACCENT, lw=1.9, label="5 阶复数带通（示意）")
    ax.axvline(-f_if, color=SECONDARY, ls="--", lw=1.0)
    ax.axvline(f_if, color=PRIMARY, ls="--", lw=1.0)
    h_img = -10 * n * np.log10(1 + ((-f_if - f_if) / bw) ** 2)
    ax.plot([-f_if], [h_img], "o", color=SECONDARY, ms=5)
    ax.annotate("镜像处 -62 dB", xy=(-f_if, h_img), xytext=(-9.6, -46),
                fontsize=8.4, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(f_if + 0.25, 4.0, "通带 +IF", fontsize=8.4, color=PRIMARY)
    ax.text(-9.6, -78, "I/Q 失配会让镜像漏回来，需数字校准到 >60 dB", fontsize=8.2, color="#333333")
    ax.set_xlim(-10, 10)
    ax.set_ylim(-85, 10)
    ax.set_xlabel("基带频率 (MHz)")
    ax.set_ylabel("复数滤波增益 (dB)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("(b) 复数带通：只留 +IF，压住 -IF", fontsize=10)
    return save(fig, "4.44", "low-if-spectrum", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _architectures(output_dir),
        _image_frequency(output_dir),
        _rf_trx_chain(output_dir),
        _rfic_design_flow(output_dir),
        _trx_overview(output_dir),
        _gps_walkthrough(output_dir),
        _if_tradeoff(output_dir),
        _zero_if_challenges(output_dir),
        _iq_mismatch(output_dir),
        _low_if_spectrum(output_dir),
    ]
