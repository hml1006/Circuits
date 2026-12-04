"""6.2 DDR 详解：Bank 状态/命令时序与训练流程。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.2"]


def _box(ax, x, y, w, h, text, color, fs=9.5):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.03,rounding_size=0.12",
            facecolor=color,
            alpha=0.12,
            edgecolor=color,
            linewidth=1.5,
        )
    )
    ax.text(x, y, text, ha="center", va="center", fontsize=fs)


def _arrow(ax, p0, p1, color, text="", rad=0.0, fs=8.5):
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=12,
            color=color,
            linewidth=1.3,
            connectionstyle=f"arc3,rad={rad}",
        )
    )
    if text:
        ax.text(
            (p0[0] + p1[0]) / 2,
            (p0[1] + p1[1]) / 2 + 0.18,
            text,
            ha="center",
            va="bottom",
            fontsize=fs,
            color=color,
        )


def _bank_timing(output_dir: Path | None) -> Path:
    """左：Bank 状态机；右：ACT→RD→PRE 的命令与数据时序。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 4.6), gridspec_kw={"width_ratios": [0.82, 1.18]}
    )

    # (a) Bank 状态机
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.5, 6.4)
    ax1.axis("off")
    ax1.set_title("一个 Bank 的状态：开行 → 列访问 → 预充电")
    _box(ax1, 2.0, 5.2, 2.6, 0.9, "Idle\n（已预充）", OKABE_ITO["grey"])
    _box(ax1, 6.8, 5.2, 2.8, 0.9, "Active\n（整行在缓冲）", PRIMARY)
    _box(ax1, 6.8, 2.7, 2.8, 0.9, "Read / Write\n（列访问）", ACCENT)
    _box(ax1, 2.0, 2.7, 2.6, 0.9, "Precharge\n（关闭行）", SECONDARY)
    _arrow(ax1, (3.3, 5.2), (5.4, 5.2), PRIMARY, "ACT + Row")
    _arrow(ax1, (6.45, 4.75), (6.45, 3.15), ACCENT)
    ax1.text(6.3, 3.95, "RD/WR\n+ Col", ha="right", va="center", fontsize=8, color=ACCENT)
    _arrow(ax1, (7.15, 3.15), (7.15, 4.75), OKABE_ITO["grey"])
    ax1.text(7.3, 3.95, "突发\n结束", ha="left", va="center", fontsize=8, color=OKABE_ITO["grey"])
    _arrow(ax1, (5.6, 4.9), (3.3, 2.95), SECONDARY, "PRE", fs=8.5)
    _arrow(ax1, (2.0, 3.15), (2.0, 4.75), SECONDARY, "tRP 到", fs=8.5)
    ax1.text(5.0, 1.3, "同 Bank 换行必须 PRE → ACT；同行换列可直接 RD/WR（行命中）", ha="center", fontsize=8.5)

    # (b) 命令与数据时序
    ax2.set_xlim(-0.3, 13.2)
    ax2.set_ylim(0.3, 6.0)
    t = np.linspace(0, 13, 3000)
    ck = (np.mod(t, 1.0) < 0.5).astype(float)
    ax2.plot(t, 4.85 + 0.45 * ck, color=OKABE_ITO["grey"], lw=1.2)
    ax2.text(-0.1, 5.1, "CK", ha="right", va="center", fontsize=9)

    def bar(x0, x1, y, text, color):
        ax2.add_patch(
            plt.Rectangle((x0, y - 0.28), x1 - x0, 0.56, facecolor=color, alpha=0.22, edgecolor=color, lw=1.2)
        )
        ax2.text((x0 + x1) / 2, y, text, ha="center", va="center", fontsize=8.5)

    bar(0.0, 0.9, 3.55, "ACT", PRIMARY)
    bar(3.0, 3.9, 3.55, "RD", ACCENT)
    bar(10.0, 10.9, 3.55, "PRE", SECONDARY)
    ax2.text(-0.1, 3.55, "CMD", ha="right", va="center", fontsize=9)

    ax2.add_patch(
        plt.Rectangle((6.0, 1.65), 2.0, 0.55, facecolor=OKABE_ITO["sky_blue"], alpha=0.28,
                      edgecolor=OKABE_ITO["sky_blue"], lw=1.2)
    )
    ax2.text(7.0, 1.93, "BL8 数据突发", ha="center", va="center", fontsize=8.5)
    ax2.text(-0.1, 1.93, "DQ/DQS", ha="right", va="center", fontsize=9)

    for x in (0, 3, 6, 10, 12):
        ax2.plot([x, x], [1.1, 5.55], color=OKABE_ITO["grey"], ls=":", lw=0.9)

    def span(x0, x1, y, text):
        ax2.annotate("", xy=(x1, y), xytext=(x0, y),
                     arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.0))
        ax2.text((x0 + x1) / 2, y + 0.12, text, ha="center", va="bottom", fontsize=8.2)

    span(0, 3, 2.75, "tRCD")
    span(3, 6, 2.75, "CL")
    span(0, 10, 0.75, "tRAS")
    span(10, 12, 1.35, "tRP")
    ax2.set_xticks(range(0, 13, 2))
    ax2.set_xlabel("时间（时钟周期，示意）")
    ax2.set_yticks([])
    ax2.set_title("ACT → RD → 数据 → PRE：延迟由 tRCD/CL/tRP 记账")

    fig.tight_layout()
    return save_svg(fig, "6.2", "6-2-bank-timing", output_dir)


def _training(output_dir: Path | None) -> Path:
    """左：训练顺序；右：读训练扫相位找眼中心。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.8))

    # (a) 训练顺序
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0.3, 8.6)
    ax1.axis("off")
    ax1.set_title("上电后的训练顺序")
    steps = [
        "上电 / 复位，CK 稳定",
        "写 MR：模式寄存器初始化",
        "ZQ 校准：驱动与 ODT 阻抗",
        "写 Leveling：DQS 对齐 CK",
        "读 / 写训练：DQS↔DQ 眼中心",
        "VREF / 占空比校准",
        "进入正常读写",
    ]
    ys = np.linspace(7.6, 1.2, len(steps))
    colors = [OKABE_ITO["grey"], PRIMARY, SECONDARY, OKABE_ITO["orange"], ACCENT,
              OKABE_ITO["sky_blue"], OKABE_ITO["bluish_green"]]
    for i, (s, y, c) in enumerate(zip(steps, ys, colors)):
        _box(ax1, 3.9, y, 6.4, 0.72, s, c, fs=9)
        if i < len(steps) - 1:
            _arrow(ax1, (3.9, y - 0.4), (3.9, ys[i + 1] + 0.4), OKABE_ITO["grey"])
    ax1.text(7.7, 0.45, "参数全部写回 MR", ha="right", fontsize=8.5, color=OKABE_ITO["grey"])

    # (b) 眼图扫描
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-0.75, 0.85)
    x = np.linspace(0, 1, 400)
    opening = 0.12 + 0.5 * np.sin(np.pi * x)
    ax2.fill_between(x, -opening / 2, opening / 2, color=ACCENT, alpha=0.16)
    ax2.plot(x, opening / 2, color=ACCENT, lw=1.4)
    ax2.plot(x, -opening / 2, color=ACCENT, lw=1.4)
    ax2.axvspan(0.25, 0.75, color=PRIMARY, alpha=0.07)
    ax2.axvline(0.5, color=PRIMARY, ls="--", lw=1.0)
    scans = [(0.08, False), (0.28, True), (0.5, True), (0.72, True), (0.92, False)]
    for xp, ok in scans:
        ax2.plot([xp, xp], [-0.7, 0.72], color=OKABE_ITO["grey"], ls=":", lw=0.9)
        ax2.plot([xp], [0.0], "o", color=ACCENT if ok else SECONDARY, ms=7)
    ax2.annotate("眼宽 = 可正确采样的相位范围", xy=(0.5, 0.42), xytext=(0.56, 0.66),
                 fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.text(0.5, -0.68, "最佳采样点 = 眼中心", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(0.08, 0.76, "边缘失败", ha="center", fontsize=8, color=SECONDARY)
    ax2.text(0.92, 0.76, "边缘失败", ha="center", fontsize=8, color=SECONDARY)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_xlabel("相位 / UI")
    ax2.set_ylabel("幅度（归一化）")
    ax2.set_title("读训练：扫相位，把采样点移到眼图中心")

    fig.tight_layout()
    return save_svg(fig, "6.2", "6-2-training", output_dir)


def _dimm_frame(ax, notch_x, notch_text, height, title):
    """PCB、288-pin 金手指与防插错缺口。"""
    ax.add_patch(
        Rectangle(
            (0.4, 1.5),
            13.2,
            height,
            facecolor=OKABE_ITO["grey"],
            alpha=0.09,
            edgecolor="#444444",
            lw=1.4,
        )
    )
    x = 0.55
    while x < 13.45:
        if abs(x + 0.065 - notch_x) < 0.24:
            x += 0.21
            continue
        ax.add_patch(
            Rectangle(
                (x, 0.95),
                0.13,
                0.55,
                facecolor="#D4AF37",
                edgecolor="#8a6d1d",
                lw=0.35,
            )
        )
        x += 0.21
    ax.annotate(
        notch_text,
        xy=(notch_x, 0.95),
        xytext=(notch_x, 0.58),
        ha="center",
        va="top",
        fontsize=7.8,
        color=OKABE_ITO["grey"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.8),
    )
    ax.text(0.5, 0.58, "288-pin 金手指", ha="left", va="top", fontsize=8)
    ax.set_title(title)


def _dram_chip(ax, cx, cy, text, color, w=1.05, h=1.25):
    ax.add_patch(
        Rectangle(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            facecolor=color,
            alpha=0.18,
            edgecolor=color,
            lw=1.2,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=7.4)


def _flyby(ax, xs, y_bus, y_top, color, label):
    ax.plot([min(xs) - 0.3, max(xs) + 0.3], [y_bus, y_bus], color=color, lw=1.8)
    for x in xs:
        ax.plot([x, x], [y_top, y_bus], color=color, lw=1.0)
        ax.plot([x], [y_bus], "o", color=color, ms=2.6)
    ax.text(
        (min(xs) + max(xs)) / 2,
        y_bus + 0.1,
        label,
        ha="center",
        va="bottom",
        fontsize=8.2,
        color=color,
    )


def _ddr4_dimm(output_dir: Path | None) -> Path:
    """288-pin DDR4 UDIMM：一个 64-bit 通道，Fly-by CA。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0.35, 8.0)
    ax.axis("off")
    _dimm_frame(ax, 8.4, "缺口（DDR4 位置）", 5.6, "DDR4 UDIMM 正视示意（288-pin，1 Rank）")

    centers = [1.45 + 1.42 * i for i in range(9)]
    for i, cx in enumerate(centers):
        _dram_chip(
            ax,
            cx,
            5.55,
            "DRAM\n×8" if i < 8 else "ECC\n×8",
            PRIMARY if i < 8 else SECONDARY,
        )
    _flyby(ax, centers, 6.62, 6.18, ACCENT, "Fly-by CA 总线：命令/地址依次串过各颗粒")

    ax.plot([0.85, 13.35], [4.35, 4.35], color=OKABE_ITO["grey"], lw=1.0)
    for x in (0.85, 13.35):
        ax.plot([x, x], [4.23, 4.47], color=OKABE_ITO["grey"], lw=1.0)
    ax.text(
        7.1,
        4.08,
        "1–2 个 Rank；本图 1 Rank：8 颗 ×8 = 64-bit，ECC 再加 1 颗 ×8 → 72-bit",
        ha="center",
        va="center",
        fontsize=8.2,
    )

    ax.add_patch(
        Rectangle(
            (0.85, 3.0), 1.2, 0.7, facecolor=OKABE_ITO["sky_blue"], alpha=0.2,
            edgecolor=OKABE_ITO["sky_blue"], lw=1.2,
        )
    )
    ax.text(1.45, 3.35, "SPD\nEEPROM", ha="center", va="center", fontsize=7.2)
    ax.text(
        7.7,
        3.35,
        "SPD 记录容量/时序/组织，上电由内存控制器读取",
        ha="center",
        va="center",
        fontsize=8.2,
    )
    ax.text(
        7.7,
        2.7,
        "VDD 1.2 V · VPP 2.5 V · VDDSPD 3.3 V",
        ha="center",
        va="center",
        fontsize=8.2,
    )
    ax.annotate(
        "ODT：每颗 DRAM 内建端接\n抑制 Fly-by 末端反射",
        xy=(11.39, 4.95),
        xytext=(12.9, 2.55),
        ha="right",
        va="center",
        fontsize=7.8,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )

    fig.tight_layout()
    return save_svg(fig, "6.2", "ddr4-dimm", output_dir)


def _ddr5_dimm(output_dir: Path | None) -> Path:
    """288-pin DDR5 UDIMM：A/B 两个 32-bit 子通道与板载 PMIC。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.8, 5.5))
    ax.set_xlim(0, 14)
    ax.set_ylim(0.35, 8.3)
    ax.axis("off")
    _dimm_frame(
        ax,
        9.6,
        "缺口（DDR5 位置，与 DDR4 不同）",
        6.1,
        "DDR5 UDIMM 正视示意（288-pin，1 Rank）",
    )

    ch_a = [2.15, 3.45, 4.75, 6.05]
    ch_b = [7.95, 9.25, 10.55, 11.85]
    for cx in ch_a:
        _dram_chip(ax, cx, 5.95, "DRAM\n×8", PRIMARY, w=1.0)
    for cx in ch_b:
        _dram_chip(ax, cx, 5.95, "DRAM\n×8", ACCENT, w=1.0)
    _flyby(ax, ch_a, 7.05, 6.58, PRIMARY, "CA 总线 A")
    _flyby(ax, ch_b, 7.05, 6.58, ACCENT, "CA 总线 B")
    ax.annotate(
        "片上 ECC（每颗内部）",
        xy=(6.35, 6.6),
        xytext=(7.0, 7.22),
        ha="center",
        va="bottom",
        fontsize=8,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8),
    )

    for x0, x1, color, label in (
        (1.45, 6.75, PRIMARY, "Subchannel A：4 颗 ×8 = 32-bit"),
        (7.25, 12.55, ACCENT, "Subchannel B：4 颗 ×8 = 32-bit"),
    ):
        ax.plot([x0, x1], [4.95, 4.95], color=color, lw=1.1)
        for x in (x0, x1):
            ax.plot([x, x], [4.83, 5.07], color=color, lw=1.1)
        ax.text(
            (x0 + x1) / 2, 4.62, label, ha="center", va="center",
            fontsize=8.2, color=color,
        )
    ax.text(
        7.0, 4.12, "两条子通道合起来 = 64-bit（1 Rank）", ha="center",
        va="center", fontsize=8.2,
    )

    ax.add_patch(
        Rectangle(
            (6.25, 2.95), 1.5, 0.75, facecolor=OKABE_ITO["orange"], alpha=0.2,
            edgecolor=OKABE_ITO["orange"], lw=1.2,
        )
    )
    ax.text(7.0, 3.325, "PMIC", ha="center", va="center", fontsize=8)
    ax.add_patch(
        Rectangle(
            (0.95, 2.95), 1.35, 0.75, facecolor=OKABE_ITO["sky_blue"], alpha=0.2,
            edgecolor=OKABE_ITO["sky_blue"], lw=1.2,
        )
    )
    ax.text(1.625, 3.325, "SPD\nHub", ha="center", va="center", fontsize=7.2)
    ax.add_patch(
        Rectangle(
            (11.7, 2.95), 1.4, 0.75, facecolor=OKABE_ITO["yellow"], alpha=0.35,
            edgecolor=OKABE_ITO["orange"], lw=1.2,
        )
    )
    ax.text(12.4, 3.325, "温度\n传感器", ha="center", va="center", fontsize=7.2)

    ax.text(
        7.0, 2.68,
        "板上 PMIC：5 V（UDIMM）/ 12 V（RDIMM、LRDIMM）→ VDD 1.1 V",
        ha="center", va="center", fontsize=8.2,
    )
    ax.text(
        7.0, 2.18,
        "32-bit × BL16 = 64 B（一个缓存行）",
        ha="center", va="center", fontsize=8.4,
    )
    ax.text(
        7.0, 1.8,
        "双 Rank：每子通道 8 颗，全条 16 颗",
        ha="center", va="center", fontsize=8.2,
    )

    fig.tight_layout()
    return save_svg(fig, "6.2", "ddr5-dimm", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _bank_timing(output_dir),
        _training(output_dir),
        _ddr4_dimm(output_dir),
        _ddr5_dimm(output_dir),
    ]
