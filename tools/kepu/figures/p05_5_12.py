"""5.12 通信系统概述：数字通信收发链与调制/信道频谱。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.12"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fontsize=9.5):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.3,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize)


def _arrow(ax, start, end, color=OKABE_ITO["grey"], lw=1.3):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            color=color,
            linewidth=lw,
        )
    )


def _comm_chain(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.5, 5.6)
    ax.axis("off")

    top_y = 3.7
    _box(ax, 0.2, top_y, 1.5, 0.75, "信源")
    _box(ax, 2.1, top_y, 1.6, 0.75, "信源编码")
    _box(ax, 4.1, top_y, 1.6, 0.75, "信道编码")
    _box(ax, 6.1, top_y, 1.4, 0.75, "调制")
    _box(ax, 8.2, top_y, 1.6, 0.75, "信道", fc="#FBE3D6", ec=SECONDARY)

    labels = ["数字化", "压缩", "加冗余", "搬频"]
    for i, text in enumerate(labels):
        x0 = [1.7, 3.7, 5.7, 7.5][i]
        x1 = [2.1, 4.1, 6.1, 8.2][i]
        _arrow(ax, (x0, top_y + 0.37), (x1, top_y + 0.37))
        ax.text((x0 + x1) / 2, top_y + 0.80, text, ha="center",
                fontsize=8.3, color=OKABE_ITO["grey"])

    bot_y = 1.6
    _box(ax, 8.2, bot_y, 1.6, 0.75, "解调")
    _box(ax, 6.1, bot_y, 1.6, 0.75, "信道译码")
    _box(ax, 4.1, bot_y, 1.6, 0.75, "信源译码")
    _box(ax, 2.1, bot_y, 1.6, 0.75, "信宿")

    _arrow(ax, (9.0, top_y), (9.0, bot_y + 0.75), color=SECONDARY)
    ax.text(9.08, 2.75, "衰减 + 噪声", fontsize=8.5, color=SECONDARY,
            rotation=90, va="center")
    _arrow(ax, (8.2, bot_y + 0.37), (7.7, bot_y + 0.37))
    ax.text(7.95, bot_y + 0.80, "判决", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])
    _arrow(ax, (6.1, bot_y + 0.37), (5.7, bot_y + 0.37))
    ax.text(5.9, bot_y + 0.80, "纠错", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])
    _arrow(ax, (4.1, bot_y + 0.37), (3.7, bot_y + 0.37))
    ax.text(3.9, bot_y + 0.80, "还原", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])

    ax.add_patch(
        FancyBboxPatch(
            (8.05, 5.0),
            0.55,
            0.36,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="#F6D6C8",
            edgecolor=SECONDARY,
            linewidth=1.2,
        )
    )
    ax.text(8.33, 5.18, "噪声", ha="center", va="center", fontsize=8.5)
    _arrow(ax, (8.33, 5.0), (9.0, 4.45), color=SECONDARY, lw=1.0)
    ax.text(6.3, 5.25, "发送端（数字 → 模拟）", fontsize=9.5, color=PRIMARY)
    ax.text(2.5, 0.85, "接收端（模拟 → 数字）", fontsize=9.5, color=PRIMARY)
    ax.text(5.0, 2.75, "同一条链的逆过程", ha="center", fontsize=10,
            color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.12", "comm-chain", output_dir)


def _modulation_channel(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.4))

    ax = axes[0]
    f = np.linspace(-3, 3, 1200)
    base = np.where(np.abs(f) <= 1.0, 1.0, 0.0)
    ax.fill_between(f, base, color="#9EC9E2", alpha=0.8)
    ax.plot(f, base, color=PRIMARY, linewidth=1.6)
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.set_xlim(-3.2, 3.2)
    ax.set_ylim(0, 1.25)
    ax.set_xlabel("频率")
    ax.set_ylabel("幅度")
    ax.set_title("基带信号：能量集中在 0 附近")
    ax.grid(True, linestyle="--")
    ax.annotate("带宽 $B$", xy=(-0.5, 0.55), xytext=(-2.7, 0.95),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY))
    ax.annotate("", xy=(-1.0, 0.35), xytext=(1.0, 0.35),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY))

    ax = axes[1]
    fc = 4.0
    b = 1.0
    f2 = np.linspace(-6, 6, 1600)
    upper = np.where(np.abs(f2 - fc) <= b, 0.5, 0.0)
    lower = np.where(np.abs(f2 + fc) <= b, 0.5, 0.0)
    ax.fill_between(f2, upper, color="#9EC9E2", alpha=0.8)
    ax.fill_between(f2, lower, color="#9EC9E2", alpha=0.8)
    ax.plot(f2, upper, color=PRIMARY, linewidth=1.4)
    ax.plot(f2, lower, color=PRIMARY, linewidth=1.4)
    ax.axhline(0.13, color=OKABE_ITO["grey"], linewidth=1.1,
               linestyle="--")
    ax.text(-5.8, 0.19, "噪声底", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.annotate("", xy=(fc - b, 0.68), xytext=(fc + b, 0.68),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY))
    ax.text(fc, 0.74, "搬移到 $\\pm f_c$", ha="center", fontsize=9,
            color=SECONDARY)
    ax.set_xlim(-6, 6)
    ax.set_ylim(0, 1.25)
    ax.set_xlabel("频率")
    ax.set_ylabel("幅度")
    ax.set_title("调制后：频谱搬到载频，信道衰减并加噪")
    ax.set_xticks([-4, 0, 4])
    ax.set_xticklabels(["$-f_c$", "0", "$f_c$"])
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.12", "modulation-channel", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.12）：按逐章清单与缺口补齐
# ---------------------------------------------------------------------------

from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save


def _duplex_modes(output_dir: Path | None = None) -> Path:
    """单工 / 半双工 / 全双工：方向与能否同时的差别。"""
    fig, axes = panel_grid(3, width=3.4, height=2.9)
    specs = [
        ("单工：只能单向", "广播、电视"),
        ("半双工：轮流双向", "对讲机"),
        ("全双工：同时双向", "电话、手机"),
    ]
    for ax, (title, example) in zip(axes, specs):
        ax.set_xlim(0, 8)
        ax.set_ylim(0, 6.4)
        ax.axis("off")
        _box(ax, 0.3, 2.4, 1.5, 1.4, "A", fontsize=11)
        _box(ax, 6.2, 2.4, 1.5, 1.4, "B", fontsize=11)
        ax.set_title(title, fontsize=10)
        ax.text(4.0, 1.1, "例：" + example, ha="center", fontsize=8.8, color="#444444")

    # 单工：只有 A 到 B 一支箭头
    ax = axes[0]
    _arrow(ax, (1.8, 3.1), (6.2, 3.1), color=PRIMARY, lw=2.0)
    ax.text(4.0, 3.45, "只能 A 发、B 收", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(4.0, 4.5, "回话只能另开一条信道", ha="center", fontsize=8.2, color=GREY)

    # 半双工：两支箭头分时隙，不能同时
    ax = axes[1]
    _arrow(ax, (1.8, 3.55), (6.2, 3.55), color=PRIMARY, lw=1.8)
    ax.text(4.0, 3.95, "时隙 1：A 发", ha="center", fontsize=8.5, color=PRIMARY)
    ax.add_patch(FancyArrowPatch((6.2, 2.65), (1.8, 2.65), arrowstyle="-|>",
                                 mutation_scale=11, color=SECONDARY, linewidth=1.8,
                                 linestyle="--"))
    ax.text(4.0, 2.05, "时隙 2：B 发（轮流）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(4.0, 4.5, "同一时刻只有一方在发", ha="center", fontsize=8.2, color=GREY)

    # 全双工：两支箭头同时有效
    ax = axes[2]
    _arrow(ax, (1.8, 3.55), (6.2, 3.55), color=PRIMARY, lw=1.8)
    ax.text(4.0, 3.95, "A 到 B", ha="center", fontsize=8.5, color=PRIMARY)
    _arrow(ax, (6.2, 2.65), (1.8, 2.65), color=SECONDARY, lw=1.8)
    ax.text(4.0, 2.05, "B 到 A（同时）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(4.0, 4.5, "两路可同时收发", ha="center", fontsize=8.2, color=GREY)
    return save(fig, "5.12", "duplex-modes", output_dir)


def _analog_vs_digital_relay(output_dir: Path | None = None) -> Path:
    """模拟中继噪声逐级累积 vs 数字再生中继每级恢复干净方波（波形为示意）。"""
    rng = np.random.default_rng(7)
    fig, axes = panel_grid(8, ncols=4, width=2.5, height=1.9)
    t = np.linspace(0, 2, 400)
    sig = np.sin(2 * np.pi * 1.5 * t)
    amps = [0.9, 0.8, 0.7, 0.6]
    noises = [0.05, 0.13, 0.24, 0.38]
    for k in range(4):
        ax = axes[k]
        y = amps[k] * sig + noises[k] * rng.standard_normal(t.size)
        ax.plot(t, y, color=PRIMARY, lw=1.0)
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.9, 1.9)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title("第 %d 级中继后" % (k + 1), fontsize=9)
        if k == 0:
            ax.set_ylabel("模拟", fontsize=9)
    sq = np.where(sig >= 0, 1.0, -1.0)
    for k in range(4):
        ax = axes[4 + k]
        ax.plot(t, sq, color=GREEN, lw=1.4)
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.9, 1.9)
        ax.set_xticks([])
        ax.set_yticks([])
        if k == 0:
            ax.set_ylabel("数字", fontsize=9)
    fig.suptitle("模拟中继：噪声逐级累积、波形越来越糊；数字再生：每级判决后重发干净方波",
                 fontsize=10.5)
    fig.supxlabel("时间（每一列对应一级中继站，纵轴为幅度）", fontsize=9)
    return save(fig, "5.12", "analog-vs-digital-relay", output_dir)


def _access_grid(output_dir: Path | None = None) -> Path:
    """四种多址方式的时频资源网格：切频、切时、靠码叠加、按子载波块分配。"""
    fig, axes = panel_grid(4, ncols=2, width=4.0, height=2.7)
    users = [PRIMARY, SECONDARY, ACCENT]
    titles = [
        "FDMA：按频带切分",
        "TDMA：按时隙切分",
        "CDMA：同频同时，每格三层码叠加",
        "OFDMA：时频块按子载波组分配",
    ]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 6)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel("时间", fontsize=8.5)
        ax.set_ylabel("频率", fontsize=8.5)
        ax.set_title(title, fontsize=9.5)
        ax.set_aspect("equal")

    # FDMA：每个用户独占一段频带
    ax = axes[0]
    for u in range(3):
        for f in range(2 * u, 2 * u + 2):
            ax.add_patch(Rectangle((0, f), 6, 1, facecolor=users[u], alpha=0.55,
                                   edgecolor="white", lw=1.2))
        ax.text(3, 2 * u + 1, "用户 %d" % (u + 1), ha="center", va="center", fontsize=9)

    # TDMA：每个用户独占若干时隙
    ax = axes[1]
    for u in range(3):
        for t in range(2 * u, 2 * u + 2):
            ax.add_patch(Rectangle((t, 0), 1, 6, facecolor=users[u], alpha=0.55,
                                   edgecolor="white", lw=1.2))
        ax.text(2 * u + 1, 3, "用户\n%d" % (u + 1), ha="center", va="center", fontsize=8.5)

    # CDMA：每个时频格里三层码道并存
    ax = axes[2]
    for t in range(6):
        for f in range(6):
            for u in range(3):
                ax.add_patch(Rectangle((t + 0.08, f + 0.08 + u * 0.28), 0.84, 0.24,
                                       facecolor=users[u], alpha=0.75, edgecolor="none"))

    # OFDMA：时频二维资源块按子载波组分配
    ax = axes[3]
    assign = [
        [2, 2, 2, 0, 0, 0],
        [2, 2, 2, 0, 0, 0],
        [1, 1, 1, 2, 2, 2],
        [1, 1, 1, 2, 2, 2],
        [0, 0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1, 1],
    ]
    for f in range(6):
        for t in range(6):
            u = assign[f][t]
            ax.add_patch(Rectangle((t, f), 1, 1, facecolor=users[u], alpha=0.55,
                                   edgecolor="white", lw=1.0))
    for (tx, fy, u) in ((1, 0.5, 2), (4, 0.5, 0), (1, 2.5, 1), (4, 2.5, 2),
                        (1, 4.5, 0), (4, 4.5, 1)):
        ax.text(tx, fy, "用户 %d" % (u + 1), ha="center", va="center", fontsize=8.5)

    fig.suptitle("多址方式：把频率、时间或码字切成不重叠的小块，三色代表三个用户", fontsize=10.5)
    return save(fig, "5.12", "access-grid", output_dir)


def _rfic_mapping(output_dir: Path | None = None) -> Path:
    """抽象通信模型与 RFIC 物理电路模块的上下对齐映射。"""
    fig, (ax,) = panel_grid(1, width=10.8, height=4.8)
    ax.set_xlim(-1.6, 14.4)
    ax.set_ylim(2.3, 7.0)
    ax.axis("off")

    # 上排：抽象模型
    top_y, top_h = 5.5, 0.9
    _box(ax, 0.2, top_y, 1.4, top_h, "数模接口", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    _box(ax, 1.9, top_y, 3.0, top_h, "调制（搬到载频）", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    _box(ax, 5.9, top_y, 1.6, top_h, "信道", fc="#FBE3D6", ec=SECONDARY, fontsize=8.8)
    _box(ax, 7.6, top_y, 2.9, top_h, "解调（搬回基带）", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    _box(ax, 10.8, top_y, 3.3, top_h, "基带处理（译码、均衡）", fc="#E8F5EE", ec=GREEN, fontsize=8.5)

    # 下排：RFIC 电路模块
    bot_y, bot_h = 3.3, 1.0
    blocks = [
        (0.2, 1.4, "DAC", "数模转换", PRIMARY),
        (1.9, 1.5, "混频器", "I/Q 混频", PRIMARY),
        (3.7, 1.2, "PA", "功率放大", PRIMARY),
        (5.2, 1.1, "天线", "收发电磁波", SECONDARY),
        (7.2, 1.2, "LNA", "低噪声放大", PRIMARY),
        (8.7, 1.8, "混频器+PLL", "下变频与本振", PRIMARY),
        (10.8, 1.2, "ADC", "模数转换", GREEN),
        (12.3, 1.8, "DSP", "译码、均衡", GREEN),
    ]
    for x, w, name, sub, ec in blocks:
        fc = "#FBE3D6" if ec == SECONDARY else ("#E8F5EE" if ec == GREEN else "#EAF2F8")
        _box(ax, x, bot_y, w, bot_h, name, fc=fc, ec=ec, fontsize=8.8)
        ax.text(x + w / 2, bot_y - 0.3, sub, ha="center", fontsize=7.6, color="#444444")

    # 下排模块之间的信号流
    for x0, x1 in ((1.6, 1.9), (3.4, 3.7), (4.9, 5.2), (8.4, 8.7), (10.5, 10.8), (12.0, 12.3)):
        _arrow(ax, (x0, bot_y + bot_h / 2), (x1, bot_y + bot_h / 2), color=GREY, lw=1.2)
    ax.add_patch(FancyArrowPatch((6.3, bot_y + bot_h / 2), (7.2, bot_y + bot_h / 2),
                                 arrowstyle="-|>", mutation_scale=11, color=SECONDARY,
                                 linewidth=1.4, linestyle="--"))
    ax.text(6.75, bot_y + bot_h / 2 + 0.18, "衰减+噪声", ha="center", fontsize=7.4,
            color=SECONDARY)

    # 上下对齐的虚线
    for x in (0.9, 3.4, 6.7, 9.05, 12.45):
        ax.plot([x, x], [bot_y + bot_h + 0.05, top_y - 0.05], color=GREY, ls=":", lw=1.0)

    ax.text(-0.25, top_y + top_h / 2, "抽象模型", ha="right", va="center", fontsize=9.5,
            color="#333333")
    ax.text(-0.25, bot_y + bot_h / 2, "RFIC 模块", ha="right", va="center", fontsize=9.5,
            color="#333333")
    ax.set_title("抽象通信模型（上）与 RFIC 物理电路模块（下）一一对应", fontsize=10.5)
    return save(fig, "5.12", "rfic-mapping", output_dir)


def _voice_frame_ladder(output_dir: Path | None = None) -> Path:
    """走一遍算例：20 ms 语音帧的比特数、符号数与三本速率账。"""
    fig, axes = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.0, 1.15])
    ax = axes[0]
    labels = ["PCM 比特\n160 $\\times$ 16 bit", "编码后比特\n码率 1/2", "QPSK 符号\n每符号 2 bit"]
    vals = [2560, 5120, 2560]
    colors = [PRIMARY, SECONDARY, ACCENT]
    y = np.arange(3)
    ax.barh(y, vals, color=colors, alpha=0.75, height=0.55)
    ax.set_yticks(y, labels)
    for yi, v in zip(y, vals):
        ax.text(v + 120, yi, str(v), va="center", fontsize=9.5)
    ax.set_xlim(0, 6400)
    ax.set_xlabel("每 20 ms 帧的数量（比特或符号）")
    ax.set_title("一帧 20 ms：比特先翻倍，再折成符号", fontsize=10)
    ax.grid(True, axis="x", ls="--")

    ax2 = axes[1]
    ax2.set_xlim(0, 20)
    ax2.set_ylim(0, 4.4)
    seg_colors = ["#9EC9E2", "#9EC9E2", "#9EC9E2", "#9EC9E2"]
    for k in range(4):
        ax2.add_patch(Rectangle((5 * k, 3.25), 5, 0.5, facecolor=seg_colors[k],
                                edgecolor="white", lw=1.2))
        ax2.text(5 * k + 2.5, 3.5, "40 样本", ha="center", va="center", fontsize=8.2)
    ax2.text(10, 4.0, "一帧 20 ms：必须在下一帧到来前处理完", ha="center", fontsize=8.8)
    lines = [
        ("净速率（信源）", "2560 bit / 20 ms = 128 kbit/s"),
        ("线路速率（编码后）", "5120 bit / 20 ms = 256 kbit/s"),
        ("符号率（QPSK）", "2560 符号 / 20 ms = 128 kbaud"),
    ]
    for i, (name, val) in enumerate(lines):
        ax2.text(0.3, 2.55 - i * 0.75, name + "：" + val, fontsize=8.8, color="#333333")
    ax2.set_xticks([0, 5, 10, 15, 20])
    ax2.set_yticks([])
    ax2.set_xlabel("时间 (ms)")
    ax2.set_title("三本账：净速率、线路速率、符号率", fontsize=10)
    for spine in ("left", "right", "top"):
        ax2.spines[spine].set_visible(False)
    return save(fig, "5.12", "voice-frame-ladder", output_dir)


def _rate_symbol(output_dir: Path | None = None) -> Path:
    """比特率与符号率：QPSK 与 16-QAM 星座，以及同一符号率下的 R_b 与频带利用率。"""
    fig, axes = panel_grid(3, width=3.4, height=3.3)

    # QPSK 星座：4 个状态，每符号 2 bit
    ax = axes[0]
    qpsk = [(1, 1, "00"), (-1, 1, "01"), (-1, -1, "11"), (1, -1, "10")]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for x, y, lab in qpsk:
        ax.plot([x], [y], "o", color=PRIMARY, ms=8)
        ax.text(x * 1.22, y * 1.22, lab, ha="center", va="center", fontsize=9)
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.8, 1.8)
    ax.set_aspect("equal")
    ax.grid(True, ls=":")
    ax.set_title("QPSK：1 符号 = 2 bit（4 个状态）", fontsize=9.5)

    # 16-QAM 星座：16 个状态，每符号 4 bit
    ax = axes[1]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    levels = [-3, -1, 1, 3]
    for x in levels:
        for y in levels:
            ax.plot([x], [y], "o", color=SECONDARY, ms=6)
    ax.text(0, 3.7, "16 个点：每符号 4 bit", ha="center", fontsize=8.8, color=SECONDARY)
    ax.text(1, 1.35, "1011", ha="center", fontsize=8, color="#333333")
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-4.2, 4.2)
    ax.set_aspect("equal")
    ax.grid(True, ls=":")
    ax.set_title("16-QAM：1 符号 = 4 bit（16 个状态）", fontsize=9.5)

    # 同一符号率下，比特率随调制阶数增长
    ax = axes[2]
    names = ["BPSK\nM=2", "QPSK\nM=4", "16-QAM\nM=16", "64-QAM\nM=64"]
    rb = [1, 2, 4, 6]
    colors = [PRIMARY, SKY, SECONDARY, GREEN]
    ax.bar(range(4), rb, color=colors, alpha=0.8, width=0.6)
    for i, v in enumerate(rb):
        ax.text(i, v + 0.18, "%d Mbit/s" % v, ha="center", fontsize=8.3)
        ax.text(i, 0.25, "eta=%d" % v, ha="center", fontsize=8.3, color="white")
    ax.set_xticks(range(4), names)
    ax.set_ylim(0, 7.0)
    ax.set_ylabel("比特率 $R_b$ (Mbit/s)")
    ax.set_xlabel("调制方式（$R_s$=1 MBaud，取 $B$=1 MHz）", fontsize=8.2, labelpad=8)
    ax.set_title("$R_s$=1 MBaud：$R_b=R_s\\log_2 M$", fontsize=9.5)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "5.12", "rate-symbol", output_dir)


def _free_space_loss(output_dir: Path | None = None) -> Path:
    """自由空间损耗：Pr/Pt=(lambda/(4 pi d))^2，距离每增 10 倍降 20 dB。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    d = np.logspace(0, 4, 400)
    c = 3e8
    for f_hz, color, label in ((2.6e9, PRIMARY, "2.6 GHz（手机）"),
                               (0.9e9, SECONDARY, "900 MHz（广播/GSM）")):
        lam = c / f_hz
        ratio_db = 20 * np.log10(lam / (4 * np.pi * d))
        ax.semilogx(d, ratio_db, color=color, lw=1.8, label=label)
    lam = c / 2.6e9
    ax.plot([1], [20 * np.log10(lam / (4 * np.pi))], "o", color=PRIMARY, ms=5)
    ax.text(1.08, -25, "1 m：-40.7 dB", fontsize=8.5, color=PRIMARY)
    for dist, txt, offset in ((100, "100 m：-80.7 dB", (8, 8)),
                              (1000, "1 km：-120.7 dB", (-82, -20))):
        val = 20 * np.log10(lam / (4 * np.pi * dist))
        ax.plot([dist], [val], "o", color=PRIMARY, ms=5)
        ax.annotate(txt, xy=(dist, val), xytext=offset, textcoords="offset points",
                    fontsize=8.5, color=PRIMARY,
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.set_xlim(1, 1e4)
    ax.set_ylim(-170, -20)
    ax.set_xlabel("距离 d (m，对数刻度)")
    ax.set_ylabel("$P_r/P_t$ (dB)")
    ax.set_title("自由空间损耗：距离每增 10 倍，$P_r/P_t$ 降 20 dB", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False)
    return save(fig, "5.12", "free-space-loss", output_dir)


def _channel_variation(output_dir: Path | None = None) -> Path:
    """恒参信道响应固定 vs 随参信道响应随时间漂移（多径参数为示意取值）。"""
    fig, axes = panel_grid(2, width=4.4, height=3.3)
    f = np.linspace(0, 6, 500)

    ax = axes[0]
    h_fixed = 1 / np.sqrt(1 + (f / 4.0) ** 2)
    ax.plot(f, h_fixed, color=PRIMARY, lw=1.9, label="t = t0")
    ax.plot(f, h_fixed, color=SECONDARY, lw=1.4, ls="--", label="t = t0 + 1 h（重合）")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("归一化幅度 $|H(f)|$")
    ax.set_title("恒参信道：响应不随时间变", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8)

    ax = axes[1]
    for a, tau_us, color, label in ((0.6, 0.25, PRIMARY, "t1"),
                                    (0.8, 0.40, SECONDARY, "t2"),
                                    (0.5, 0.60, ACCENT, "t3")):
        h = np.abs(1 + a * np.exp(-2j * np.pi * f * 1e6 * tau_us * 1e-6))
        ax.plot(f, h, color=color, lw=1.5, label=label)
    ax.set_xlim(0, 6)
    ax.set_ylim(-0.25, 2.1)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("归一化幅度 $|H(f)|$")
    ax.set_title("随参信道：凹陷位置随时间漂移", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.annotate("多径叠加形成深衰落", xy=(0.83, 0.18), xytext=(1.9, 0.05),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "5.12", "channel-variation", output_dir)


def _shannon_tradeoff(output_dir: Path | None = None) -> Path:
    """香农容量曲线：Rb 高于容量做不到，低于容量才存在可靠编码。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    snr_db = np.linspace(-10, 30, 400)
    eta = np.log2(1 + 10 ** (snr_db / 10))
    ax.plot(snr_db, eta, color=PRIMARY, lw=2.0, label="$C/B=\\log_2(1+S/N)$")
    ax.fill_between(snr_db, eta, 11.2, color=SECONDARY, alpha=0.12, lw=0)
    ax.fill_between(snr_db, 0, eta, color=ACCENT, alpha=0.12, lw=0)
    ax.text(24, 9.7, "$R_b>C$：无论怎么编码\n都无法做到无误码", ha="center",
            fontsize=9, color=SECONDARY)
    ax.text(2.5, 0.45, "$R_b<C$：存在编码\n可让误码任意小", fontsize=9, color=ACCENT)
    for db, txt, offset in ((10, "10 dB 到 3.46", (-72, -10)),
                            (20, "20 dB 到 6.66", (-20, 14))):
        e = np.log2(1 + 10 ** (db / 10))
        ax.plot([db], [e], "o", color=PRIMARY, ms=5)
        ax.annotate(txt, xy=(db, e), xytext=offset, textcoords="offset points",
                    fontsize=8.5, color=PRIMARY)
    ax.axhline(4, color=ORANGE, ls="--", lw=1.1)
    ax.text(-9, 4.2, "例：要求 $R_b/B=4$ bit/s/Hz", fontsize=8.5, color=ORANGE)
    ax.plot([11.76], [4], "o", color=ORANGE, ms=5)
    ax.annotate("需要 SNR $\\geq$ 11.8 dB", xy=(11.76, 4), xytext=(12.0, 1.2),
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(-10, 30)
    ax.set_ylim(0, 11.2)
    ax.set_xlabel("信噪比 S/N (dB)")
    ax.set_ylabel("频谱效率 $C/B$ (bit/s/Hz)")
    ax.set_title("香农容量：给定信噪比，传输速率有硬上限", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False)
    return save(fig, "5.12", "shannon-tradeoff", output_dir)


def _ber_definition(output_dir: Path | None = None) -> Path:
    """误码率与误帧率：数错的比例，不看错在哪。"""
    fig, axes = panel_grid(2, width=4.7, height=3.1, width_ratios=[1.3, 1.0])

    # 左：20 个比特错 2 个，Pe = 2/20 = 0.1
    ax = axes[0]
    tx = list("10110010101101001011")
    rx = tx.copy()
    rx[4] = "1"
    rx[14] = "1"
    for row, (bits, name) in enumerate(((tx, "发送比特"), (rx, "接收比特"))):
        y = 2.4 - row * 1.4
        for i, b in enumerate(bits):
            err = row == 1 and b != tx[i]
            ax.add_patch(Rectangle((i, y), 1, 0.8,
                                   facecolor="#FBE3D6" if err else "#EAF2F8",
                                   edgecolor=SECONDARY if err else PRIMARY,
                                   lw=1.6 if err else 0.8))
            ax.text(i + 0.5, y + 0.4, b, ha="center", va="center", fontsize=8.5,
                    family="monospace")
        ax.text(-0.5, y + 0.4, name, ha="right", va="center", fontsize=9)
    for idx, label in ((4, "错 1"), (14, "错 2")):
        ax.annotate(label, xy=(idx + 0.5, 1.2), xytext=(idx + 0.5, 0.35), ha="center",
                    fontsize=8.5, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(10, 3.85, "2 个错 / 20 个比特，$P_e=2/20=0.1$", ha="center", fontsize=9.5)
    ax.set_xlim(-2.6, 20.6)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.set_title("误码率 BER：按比特数", fontsize=10)

    # 右：5 帧中 1 帧出错，FER = 1/5 = 0.2
    ax = axes[1]
    frames = ["1011", "0010", "1101", "0110", "1001"]
    bad_frame = 3
    for fi, bits in enumerate(frames):
        y = 4 - fi
        for bi, b in enumerate(bits):
            err = fi == bad_frame and bi == 1
            ax.add_patch(Rectangle((bi, y), 1, 0.7,
                                   facecolor="#FBE3D6" if err else "#EAF2F8",
                                   edgecolor=SECONDARY if err else PRIMARY,
                                   lw=1.5 if err else 0.7))
            ax.text(bi + 0.5, y + 0.35, b, ha="center", va="center", fontsize=8,
                    family="monospace")
        ax.text(-0.3, y + 0.35, "帧 %d" % (fi + 1), ha="right", va="center", fontsize=8.5)
        if fi == bad_frame:
            ax.add_patch(Rectangle((-0.05, y - 0.08), 4.1, 0.86, fill=False,
                                   edgecolor=SECONDARY, lw=1.8))
    ax.text(2, -0.55, "1 帧错 / 5 帧，FER=1/5=0.2", ha="center", fontsize=9)
    ax.set_xlim(-1.4, 4.2)
    ax.set_ylim(-0.9, 5.1)
    ax.axis("off")
    ax.set_title("误帧率 FER：按整帧算", fontsize=10)
    return save(fig, "5.12", "ber-definition", output_dir)


def _basic_comm_model(output_dir: Path | None = None) -> Path:
    """基本通信模型五环节与各点信号形态（波形为示意）。"""
    rng = np.random.default_rng(3)
    fig, (ax,) = panel_grid(1, width=10.8, height=3.8)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0.2, 5.2)
    ax.axis("off")

    blocks = [
        (0.2, 1.6, "信源", "话筒、摄像头", PRIMARY, "#EAF2F8"),
        (2.4, 2.0, "发送设备", "调制、编码、放大", PRIMARY, "#EAF2F8"),
        (5.0, 1.8, "信道", "双绞线、光纤、空间", SECONDARY, "#FBE3D6"),
        (7.4, 2.0, "接收设备", "解调、译码、还原", PRIMARY, "#EAF2F8"),
        (10.0, 1.7, "信宿", "扬声器、显示器", PRIMARY, "#EAF2F8"),
    ]
    y_box, h_box = 3.9, 0.9
    for x, w, name, sub, ec, fc in blocks:
        _box(ax, x, y_box, w, h_box, name, fc=fc, ec=ec, fontsize=10)
        ax.text(x + w / 2, y_box - 0.28, sub, ha="center", fontsize=7.8, color="#444444")
    for (x0, w0, *_), (x1, *_rest) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax, (x0 + w0, y_box + h_box / 2), (x1, y_box + h_box / 2),
               color=GREY, lw=1.4)

    t = np.linspace(0, 1, 200)
    waves = [
        (0.2, 1.6, 0.35 * np.sin(2 * np.pi * 1.5 * t), "原始消息", PRIMARY),
        (2.4, 2.0, 0.30 * np.sin(2 * np.pi * 8 * t) * np.sin(2 * np.pi * 1.5 * t),
         "搬频后的高频波", PRIMARY),
        (5.0, 1.8, 0.22 * np.sin(2 * np.pi * 8 * t) * np.sin(2 * np.pi * 1.5 * t)
         + 0.12 * rng.standard_normal(t.size), "衰减 + 噪声", SECONDARY),
        (7.4, 2.0, 0.35 * np.sin(2 * np.pi * 1.5 * t), "解调还原", GREEN),
        (10.0, 1.7, 0.35 * np.sin(2 * np.pi * 1.5 * t), "还原消息", GREEN),
    ]
    for x, w, y, label, color in waves:
        ax.plot(x + 0.12 + (w - 0.24) * t, 2.35 + y, color=color, lw=1.2)
        ax.text(x + w / 2, 1.35, label, ha="center", fontsize=8, color=color)
    ax.text(6.0, 4.85, "基本通信模型：消息经发送设备搬频，过信道衰减加噪，接收设备还原后交给信宿",
            ha="center", fontsize=10)
    return save(fig, "5.12", "basic-comm-model", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _comm_chain(output_dir),
        _modulation_channel(output_dir),
        _duplex_modes(output_dir),
        _analog_vs_digital_relay(output_dir),
        _access_grid(output_dir),
        _rfic_mapping(output_dir),
        _voice_frame_ladder(output_dir),
        _rate_symbol(output_dir),
        _free_space_loss(output_dir),
        _channel_variation(output_dir),
        _shannon_tradeoff(output_dir),
        _ber_definition(output_dir),
        _basic_comm_model(output_dir),
    ]
