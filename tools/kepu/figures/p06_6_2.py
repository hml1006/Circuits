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


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.2）：结构、时序、训练与刷新配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, panel_grid, save


def _dig_wave(ax, y, levels, color, amp=0.28, lw=1.5):
    """按 [(t0, t1, 0/1/'x')] 画数字波形。"""
    cur = None
    xs, ys = [], []
    for t0, t1, lv in levels:
        if lv == "x":
            ax.fill_between([t0, t1], y - amp, y + amp, color=GREY, alpha=0.35, lw=0)
            cur = None
            continue
        yy = y + amp if lv else y - amp
        if cur is not None and yy != cur:
            xs += [t0, t0]
            ys += [cur, yy]
        xs += [t0, t1]
        ys += [yy, yy]
        cur = yy
    if xs:
        ax.plot(xs, ys, color=color, lw=lw)


def _clk_levels(t0, t1, period, start_high=True):
    out = []
    t = t0
    high = start_high
    while t < t1 - 1e-9:
        t_next = min(t + period / 2.0, t1)
        out.append((t, t_next, 1 if high else 0))
        t = t_next
        high = not high
    return out


def _seg_bar(ax, x0, y, w, h, segs, fs=8.2):
    x = x0
    for label, frac, color in segs:
        ww = w * frac
        ax.add_patch(Rectangle((x, y), ww, h, facecolor=color, alpha=0.25, edgecolor=color, lw=1.2))
        ax.text(x + ww / 2, y + h / 2, label, ha="center", va="center", fontsize=fs)
        x += ww


def _timing_label(ax, y, text):
    ax.text(-0.02, y, text, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=9)


def _ddr_cell_1t1c(output_dir: Path | None) -> Path:
    """1T1C 单元结构与写 1/写 0/保持三种操作。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0.2, 4.7)
    ax1.axis("off")
    ax1.plot([0.3, 2.7], [4.0, 4.0], color=PRIMARY, lw=1.8)
    ax1.text(0.3, 4.25, "WL（字线）", color=PRIMARY, fontsize=9.2)
    ax1.plot([2.7, 3.15], [4.0, 3.55], color=PRIMARY, lw=1.4)
    ax1.add_patch(Rectangle((2.7, 2.65), 0.9, 0.8, facecolor=PRIMARY, alpha=0.12, edgecolor=PRIMARY, lw=1.5))
    ax1.text(3.15, 3.05, "存取管\nM", ha="center", va="center", fontsize=8.4)
    ax1.plot([4.5, 4.5], [0.8, 4.4], color=SECONDARY, lw=1.8)
    ax1.plot([3.6, 4.5], [3.05, 3.05], color=SECONDARY, lw=1.4)
    ax1.plot([4.5], [3.05], "o", color=SECONDARY, ms=4)
    ax1.text(4.65, 4.15, "BL（位线）", color=SECONDARY, fontsize=9.2)
    ax1.plot([2.7, 1.75], [3.05, 3.05], color="#333333", lw=1.4)
    ax1.plot([1.75], [3.05], "o", color="#333333", ms=4)
    ax1.text(1.75, 3.34, "存储节点", ha="center", fontsize=8.4)
    ax1.plot([1.75, 1.75], [3.05, 1.78], color="#333333", lw=1.4)
    ax1.plot([1.35, 2.15], [1.78, 1.78], color="#333333", lw=2.2)
    ax1.plot([1.35, 2.15], [1.52, 1.52], color="#333333", lw=2.2)
    ax1.plot([1.75, 1.75], [1.52, 1.05], color="#333333", lw=1.4)
    ax1.plot([1.45, 2.05], [1.05, 1.05], color="#333333", lw=1.2)
    ax1.plot([1.58, 1.92], [0.93, 0.93], color="#333333", lw=1.2)
    ax1.plot([1.70, 1.80], [0.81, 0.81], color="#333333", lw=1.2)
    ax1.text(2.28, 1.62, "$C_s$", fontsize=10)
    ax1.text(3.0, 0.42, "一个晶体管 + 一个电容 = 1 bit", ha="center", fontsize=8.4, color="#555555")
    ax1.set_title("1T1C 单元：WL 打开，电容才与位线连通", fontsize=10)

    ax2.set_xlim(0, 5.4)
    ax2.set_ylim(0.05, 4.85)
    ax2.axis("off")
    items = [
        (4.05, "写 1：BL 置高，电容充电到高电平", SECONDARY),
        (2.95, "写 0：BL 置低，电容放电到低电平", PRIMARY),
        (1.85, "保持：WL=0 断开，电容靠电荷维持", ACCENT),
        (0.75, "漏电使电荷慢慢流失，必须周期刷新", ORANGE),
    ]
    for i, (y, txt, col) in enumerate(items):
        _box(ax2, 2.7, y, 4.9, 0.72, txt, col, fs=8.3)
        if i < len(items) - 1:
            _arrow(ax2, (2.7, y - 0.38), (2.7, items[i + 1][0] + 0.38), GREY)
    ax2.set_title("三种操作：写 1、写 0、保持（会漏电）", fontsize=10)
    return save(fig, "6.2", "ddr-cell-1t1c", output_dir)


def _ddr_bank_hierarchy(output_dir: Path | None) -> Path:
    """Bank Group 到 Bank 到行列阵列的层级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 9)
    ax1.axis("off")
    for gx in range(2):
        for gy in range(2):
            g = gx * 2 + gy
            x0 = 0.6 + gx * 4.8
            y0 = 1.2 + gy * 3.6
            ax1.add_patch(Rectangle((x0, y0), 4.0, 2.9, fill=False, edgecolor=GREY, lw=1.1, ls="--"))
            ax1.text(x0 + 0.12, y0 + 2.6, "BG%d" % g, fontsize=8.3, color="#555555")
            for b in range(4):
                bx = x0 + 0.3 + (b % 2) * 1.9
                by = y0 + 0.3 + (b // 2) * 1.15
                col = ORANGE if (g == 1 and b == 2) else PRIMARY
                ax1.add_patch(Rectangle((bx, by), 1.55, 0.92, facecolor=col, alpha=0.16, edgecolor=col, lw=1.1))
                ax1.text(bx + 0.775, by + 0.46, "Bank%d" % (g * 4 + b), ha="center", va="center", fontsize=6.9)
    ax1.text(5.0, 0.42, "DDR4：4 组 x 4 = 16 Bank；DDR5：8 组 x 4 = 32 Bank", ha="center", fontsize=8.0)
    ax1.set_title("多个 Bank 组：各自独立开行/预充，可交错掩蔽延迟", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 9)
    ax2.axis("off")
    x0, y0 = 1.2, 3.6
    cw, ch = 0.8, 0.48
    for r in range(8):
        for c in range(8):
            if r == 2:
                fc, al = ORANGE, 0.45
            elif c == 5:
                fc, al = SKY, 0.45
            else:
                fc, al = "#FFFFFF", 1.0
            ax2.add_patch(Rectangle((x0 + c * cw, y0 + (7 - r) * ch), cw, ch, facecolor=fc, alpha=al,
                                    edgecolor="#888888", lw=0.6))
    ax2.text(0.25, y0 + 8 * ch + 0.32, "行地址选中一条 WL（整行打开）", fontsize=8.2, color=ORANGE)
    ax2.add_patch(Rectangle((x0, y0 - 0.9), 8 * cw, 0.72, facecolor=ACCENT, alpha=0.25, edgecolor=ACCENT, lw=1.3))
    ax2.text(x0 + 4 * cw, y0 - 0.54, "行缓冲（感测放大器锁存整行）", ha="center", va="center", fontsize=8.0)
    ax2.annotate("", xy=(x0 + 4 * cw, y0 - 0.12), xytext=(x0 + 4 * cw, y0 + ch * 0.6),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax2.annotate("列地址选中一列", xy=(x0 + 5.5 * cw, y0 + 7.2 * ch), xytext=(x0 + 6.2 * cw, y0 + 8.4 * ch),
                 fontsize=8.2, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax2.text(0.25, 1.55, "ACT：整行搬入行缓冲\nRD/WR：从行缓冲选列", fontsize=8.3)
    ax2.text(0.25, 0.55, "行缓冲命中（Row Hit）可省去 ACT/PRE", fontsize=8.3, color=ACCENT)
    ax2.set_title("一个 Bank 内部：行（字线）与列（位线）", fontsize=10)
    return save(fig, "6.2", "ddr-bank-hierarchy", output_dir)


def _ddr_charge_sharing(output_dir: Path | None) -> Path:
    """电荷共享（水位类比）与破坏性读出/写回波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.8)
    ax1.axis("off")

    def tank(x, w, h, level, color, label, sub):
        ax1.add_patch(Rectangle((x, 1.0), w, h, fill=False, edgecolor="#444444", lw=1.4))
        ax1.add_patch(Rectangle((x + 0.05, 1.0), w - 0.1, (h - 0.1) * level, facecolor=color, alpha=0.35, lw=0))
        ax1.text(x + w / 2, 1.0 + h + 0.38, label, ha="center", fontsize=9.5)
        ax1.text(x + w / 2, 0.55, sub, ha="center", fontsize=8.0)

    tank(0.8, 1.3, 3.6, 1.0, SECONDARY, "$C_s$", "25 fF @ 1.0 V")
    tank(5.6, 3.4, 3.6, 0.5, PRIMARY, "$C_{BL}$", "250 fF @ 0.5 V")
    ax1.plot([2.1, 5.6], [1.9, 1.9], color="#444444", lw=1.6)
    ax1.plot([3.4], [1.9], "o", color=ORANGE, ms=7)
    ax1.text(3.85, 2.18, "WL 导通", fontsize=8.4, color=ORANGE)
    ax1.text(5.0, 6.25, "连通后两者水位趋同：0.545 V（存 1）", ha="center", fontsize=8.5)
    ax1.text(5.0, 0.05, "小桶把水倒进大桶：破坏性读出，必须写回", ha="center", fontsize=8.3, color=SECONDARY)
    ax1.set_title("电荷共享：小电容向大位线分电荷", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.4, 5.2)
    _timing_label(ax2, 4.75, "WL")
    _dig_wave(ax2, 4.75, [(0, 2, 0), (2, 7, 1), (7, 10, 0)], PRIMARY)
    _timing_label(ax2, 3.85, "SEN")
    _dig_wave(ax2, 3.85, [(0, 3, 0), (3, 7, 1), (7, 10, 0)], ACCENT)
    _timing_label(ax2, 2.2, "BL 电压")
    t = np.array([0, 2, 2, 3, 3, 6.5, 7, 7, 10])
    v = np.array([0.5, 0.5, 0.545, 0.545, 1.0, 1.0, 1.0, 0.5, 0.5])
    ax2.plot(t, 1.0 + 2.2 * v, color=SECONDARY, lw=1.8)
    for lv, txt, xpos, ha, va in (
        (0.5, "0.5 V 预充", 0.15, "left", "top"),
        (0.545, "0.545 V 电荷共享", 9.85, "right", "bottom"),
        (1.0, "1.0 V 感测放大", 9.85, "right", "bottom"),
    ):
        ax2.axhline(1.0 + 2.2 * lv, color=GREY, ls=":", lw=0.8)
        ax2.text(xpos, 1.0 + 2.2 * lv + (0.06 if va == "bottom" else -0.06), txt, ha=ha, va=va,
                 fontsize=7.4, color="#555555")
    ax2.annotate("回写恢复", xy=(6.1, 3.15), xytext=(4.1, 1.25), fontsize=8.2, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_xlabel("时间（示意）")
    ax2.set_title("读出波形：电荷共享后必须由感测放大器写回", fontsize=10)
    return save(fig, "6.2", "ddr-charge-sharing", output_dir)


def _ddr_prefetch(output_dir: Path | None) -> Path:
    """DDR4 8n 预取：慢核心一次并行取 8 位，快接口双沿串行送出。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.9)
    ax.set_xlim(-0.4, 10.2)
    ax.set_ylim(0.4, 5.55)
    _timing_label(ax, 4.7, "阵列核心时钟")
    _dig_wave(ax, 4.7, _clk_levels(0, 8, 8, True), PRIMARY, amp=0.25)
    ax.text(4.0, 5.12, "1 个核心周期（200 MHz）", ha="center", fontsize=8.2, color=PRIMARY)
    _timing_label(ax, 3.75, "阵列并行读出")
    ax.add_patch(Rectangle((0.05, 3.45), 1.7, 0.6, facecolor=ACCENT, alpha=0.25, edgecolor=ACCENT, lw=1.2))
    ax.text(0.9, 3.75, "一次取 8 位", ha="center", va="center", fontsize=8.0)
    ax.annotate("", xy=(4.0, 3.75), xytext=(1.85, 3.75), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.text(3.0, 3.98, "预取缓冲（8n）", ha="center", fontsize=8.0, color="#555555")
    _timing_label(ax, 2.75, "I/O 时钟 CK（1600 MHz）")
    _dig_wave(ax, 2.75, _clk_levels(0, 8, 1, True), SECONDARY, amp=0.25)
    _timing_label(ax, 1.7, "DQ（双沿）")
    for i in range(8):
        x0 = i * 0.5
        ax.add_patch(Rectangle((x0, 1.45), 0.5, 0.5, facecolor=SKY, alpha=0.22, edgecolor=SKY, lw=0.8))
        ax.text(x0 + 0.25, 1.70, "D%d" % i, ha="center", va="center", fontsize=6.8)
    ax.add_patch(Rectangle((4.0, 1.45), 4.0, 0.5, facecolor="#EEEEEE", edgecolor="#BBBBBB", lw=0.8, ls="--"))
    ax.text(6.0, 1.70, "空闲（等待下一次列访问）", ha="center", va="center", fontsize=7.6, color="#777777")
    ax.annotate("", xy=(0, 0.95), xytext=(4.0, 0.95), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax.text(2.0, 0.62, "8 拍 x 0.5 周期 = 4 个 CK 周期（双沿各传 1 位）", ha="center", fontsize=8.0, color="#444444")
    ax.text(0.0, 5.38,
            "DDR4-3200：200 MHz x 8 = 1600 MHz，x2 = 3200 MT/s    DDR5-6400：200 MHz x 16 = 3200 MHz，x2 = 6400 MT/s",
            fontsize=8.0)
    ax.set_yticks([])
    ax.set_xticks(range(0, 9))
    ax.set_xlabel("时间（I/O 时钟周期）")
    for s in ("left", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("预取：慢阵列一次并行取多位，快接口双沿串行送出", fontsize=10)
    return save(fig, "6.2", "ddr-prefetch", output_dir)


def _ddr_mtps_mhz(output_dir: Path | None) -> Path:
    """一个时钟周期传两次，以及数据率到位宽的带宽换算。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)
    ax1.set_xlim(-0.2, 2.6)
    ax1.set_ylim(0.3, 4.6)
    _timing_label(ax1, 3.9, "CK（1600 MHz）")
    _dig_wave(ax1, 3.9, _clk_levels(0, 2.5, 1, True), PRIMARY, amp=0.25)
    _timing_label(ax1, 2.7, "DQ（3200 MT/s）")
    for i in range(5):
        x0 = i * 0.5
        ax1.add_patch(Rectangle((x0, 2.45), 0.5, 0.5, facecolor=SKY, alpha=0.25, edgecolor=SKY, lw=0.8))
        ax1.text(x0 + 0.25, 2.70, "D%d" % i, ha="center", va="center", fontsize=8)
    ax1.annotate("", xy=(0, 1.9), xytext=(1.0, 1.9), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(0.5, 1.55, "1 个周期 = 2 次传输", ha="center", fontsize=8.5)
    ax1.text(1.0, 1.0, "$T_{CK}=0.625$ ns", ha="center", fontsize=9)
    ax1.text(0.0, 0.45, "MHz = 时钟频率；MT/s = 每秒传输次数", fontsize=8.2)
    ax1.set_yticks([])
    ax1.set_xticks([0, 0.5, 1.0, 1.5, 2.0], ["0", "0.5", "1.0", "1.5", "2.0"])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("一个时钟周期传两次：MT/s = 2 x MHz", fontsize=10)

    labels = ["单颗粒\nx8", "64-bit\n通道", "双通道\n2x64-bit"]
    ddr4 = [3.2, 25.6, 51.2]
    ddr5 = [6.4, 51.2, 102.4]
    x = np.arange(3)
    w = 0.36
    ax2.bar(x - w / 2, ddr4, w, color=PRIMARY, alpha=0.75, label="DDR4-3200")
    ax2.bar(x + w / 2, ddr5, w, color=SECONDARY, alpha=0.75, label="DDR5-6400")
    for i in range(3):
        ax2.text(x[i] - w / 2, ddr4[i] + 1.8, "%.1f" % ddr4[i], ha="center", fontsize=7.5)
        ax2.text(x[i] + w / 2, ddr5[i] + 1.8, "%.1f" % ddr5[i], ha="center", fontsize=7.5)
    ax2.set_xticks(x, labels)
    ax2.set_ylabel("带宽 (GB/s)")
    ax2.set_ylim(0, 120)
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8)
    ax2.set_title("带宽 = 数据率 x 位宽 / 8（再乘并行通道数）", fontsize=9.5)
    return save(fig, "6.2", "ddr-mtps-mhz", output_dir)


def _ddr_chip_org(output_dir: Path | None) -> Path:
    """颗粒组织 64M x 8 的乘法来源，以及 x4/x8/x16 的颗粒数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.6, 3.7), 8.6, 2.6, facecolor=PRIMARY, alpha=0.08, edgecolor=PRIMARY, lw=1.4))
    ax1.text(4.9, 5.9, "64M x 8 颗粒（512 Mbit = 64 MB）", ha="center", fontsize=9)
    ax1.text(4.9, 5.15, "16 Bank x 8K 行 x 512 列 = 64M 个位置", ha="center", fontsize=9)
    ax1.text(4.9, 4.35, "每个位置 8 位（x8）", ha="center", fontsize=9)
    ax1.text(4.9, 2.6, "M 来自 banks x rows x columns", ha="center", fontsize=8.5, color="#555555")
    ax1.text(4.9, 1.6, "常见组织：x4、x8、x16", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("64M x 8：64M 是 Bank x 行 x 列，8 是位宽", fontsize=10)

    counts = [16, 8, 4]
    labels = ["x4", "x8", "x16"]
    notes = ["16 颗：支持 Chipkill / SDDC（服务器）", "8 颗：桌面与笔记本主流", "4 颗：颗粒少、成本低"]
    colors = [PRIMARY, ACCENT, ORANGE]
    ax2.barh([2, 1, 0], counts, color=colors, alpha=0.75)
    for y, n, note in zip([2, 1, 0], counts, notes):
        ax2.text(n + 0.5, y, note, va="center", fontsize=8.0)
    ax2.set_yticks([2, 1, 0], labels)
    ax2.set_xlim(0, 42)
    ax2.set_xlabel("组成 64-bit 通道所需颗粒数")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("位宽越窄，颗粒越多：ECC 粒度也越细", fontsize=9.8)
    return save(fig, "6.2", "ddr-chip-org", output_dir)


def _ddr_rank_compose(output_dir: Path | None) -> Path:
    """8 颗 x8 并排组成 64-bit Rank，多 Rank 用 CS# 区分。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.1)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    _box(ax, 1.1, 3.0, 1.5, 1.15, "内存\n控制器", PRIMARY, fs=8.5)
    ax.plot([1.85, 12.6], [6.0, 6.0], color=ACCENT, lw=1.6)
    ax.plot([1.1, 1.1], [3.58, 6.0], color=ACCENT, lw=1.2)
    ax.text(7.2, 6.22, "共享命令/地址总线（CA）", ha="center", fontsize=8.2, color=ACCENT)
    for r, y in ((0, 4.65), (1, 1.75)):
        for i in range(8):
            cx = 3.25 + i * 1.15
            _dram_chip(ax, cx, y, "DRAM\nx8", PRIMARY if r == 0 else SECONDARY, w=0.9, h=1.0)
            ax.plot([cx, cx], [y + 0.55, 6.0], color=ACCENT, lw=0.6, alpha=0.7)
        bus_y = y - 0.78
        ax.plot([2.55, 12.1], [bus_y, bus_y], color=PRIMARY, lw=2.0)
        ax.text(7.35, bus_y - 0.28, "DQ[63:0]（8 颗 x8 并联 = 64-bit）", ha="center", fontsize=8.0, color=PRIMARY)
        ax.annotate("", xy=(2.75, y), xytext=(1.9, 3.35 if r == 0 else 2.65),
                    arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
        ax.text(2.6, y + 0.3, "CS%d#" % r, ha="right", fontsize=8.3, color=ORANGE)
    ax.plot([2.55, 2.55], [0.97, 3.87], color=PRIMARY, lw=1.8)
    ax.plot([1.85, 2.55], [3.0, 3.0], color=PRIMARY, lw=1.8)
    ax.text(7.0, 0.35, "1 Rank（8 颗 64M x8）= 512 MB；2 Rank = 1 GB；ECC 每 Rank 加 1 颗 x8（共 9 颗），容量按 8/9 计",
            ha="center", fontsize=8.2)
    ax.set_title("Rank：共享 CA 与同一 CS# 的一组颗粒，与物理面无关", fontsize=10)
    return save(fig, "6.2", "ddr-rank-compose", output_dir)


def _ddr_channel_load(output_dir: Path | None) -> Path:
    """单通道多模块负载大 vs 多通道分散负载。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.3)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
    ax1.set_title("单通道挂 3 条 DIMM：负载大", fontsize=10)
    ax2.set_title("双通道各挂 2 条：负载减半", fontsize=10)
    _box(ax1, 1.0, 3.0, 1.4, 1.1, "MC", PRIMARY, fs=8.5)
    ax1.plot([1.7, 9.2], [3.0, 3.0], color=PRIMARY, lw=2.0)
    for i, x in enumerate((3.2, 5.6, 8.0)):
        _box(ax1, x, 3.0, 1.5, 1.0, "DIMM%d" % i, SECONDARY, fs=8.0)
        ax1.plot([x, x], [2.45, 2.45], color=GREY, lw=0.8)
    ax1.text(5.0, 1.25, "3 条模块挂在同一条总线上：\n容性负载大、反射强、速率受限", ha="center", fontsize=8.2)
    ax1.text(5.0, 0.45, "负载 ~ 挂接颗粒数", ha="center", fontsize=8.0, color=ORANGE)

    _box(ax2, 1.0, 3.0, 1.4, 1.1, "MC", PRIMARY, fs=8.5)
    ax2.plot([1.7, 9.2], [4.2, 4.2], color=ACCENT, lw=2.0)
    ax2.plot([1.7, 9.2], [1.8, 1.8], color=SECONDARY, lw=2.0)
    ax2.plot([1.7, 1.7], [1.8, 4.2], color=PRIMARY, lw=1.6)
    for x in (3.4, 6.6):
        _box(ax2, x, 4.2, 1.6, 0.9, "DIMM A%d" % (0 if x < 5 else 1), ACCENT, fs=7.8)
    for x in (3.4, 6.6):
        _box(ax2, x, 1.8, 1.6, 0.9, "DIMM B%d" % (0 if x < 5 else 1), SECONDARY, fs=7.8)
    ax2.text(5.0, 0.95, "访问分散到两条独立总线：\n每条负载减半，并行带宽翻倍", ha="center", fontsize=8.2)
    return save(fig, "6.2", "ddr-channel-load", output_dir)


def _ddr_source_sync(output_dir: Path | None) -> Path:
    """读/写操作的源同步时序：CK、命令、DQS 与 DQ。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.0)
    for ax in (ax1, ax2):
        ax.set_xlim(-0.2, 9.2)
        ax.set_ylim(0.7, 5.3)
        ax.set_yticks([])
        ax.set_xticks(range(0, 10))
        ax.set_xlabel("时间（CK 周期）")
        for s in ("left", "right"):
            ax.spines[s].set_visible(False)

    _timing_label(ax1, 4.7, "CK")
    _dig_wave(ax1, 4.7, _clk_levels(0, 9, 1, True), PRIMARY, amp=0.25)
    _timing_label(ax1, 3.8, "CMD")
    _dig_wave(ax1, 3.8, [(0, 1.0, 0), (1.0, 1.8, 1), (1.8, 9, 0)], SECONDARY, amp=0.22)
    ax1.text(1.4, 3.8, "RD", ha="center", va="center", fontsize=8.2, color=SECONDARY)
    _timing_label(ax1, 2.9, "DQS")
    dqs = [(0, 4.2, 0), (4.2, 4.45, 1), (4.45, 4.7, 0)]
    for k in range(4):
        t0 = 4.7 + k * 0.5
        dqs.append((t0, t0 + 0.25, 1))
        dqs.append((t0 + 0.25, t0 + 0.5, 0))
    dqs.append((6.7, 9, 0))
    _dig_wave(ax1, 2.9, dqs, ACCENT, amp=0.25)
    _timing_label(ax1, 1.9, "DQ")
    for i in range(8):
        x0 = 4.7 + i * 0.25
        ax1.add_patch(Rectangle((x0, 1.65), 0.25, 0.5, facecolor=SKY, alpha=0.28, edgecolor=SKY, lw=0.7))
        ax1.text(x0 + 0.125, 1.90, "D%d" % i, ha="center", va="center", fontsize=5.6)
    ax1.annotate("", xy=(1.8, 4.25), xytext=(4.7, 4.25), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(3.25, 4.35, "CL", ha="center", fontsize=8.5)
    ax1.annotate("DQS 前导", xy=(4.45, 3.0), xytext=(2.4, 2.25), fontsize=8.0, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax1.text(6.6, 3.38, "DQS 沿对准 DQ 眼中心", ha="center", fontsize=8.0, color=ACCENT)
    ax1.text(0.0, 1.05, "读：DRAM 发 DQS/DQ，MC 接收采样", fontsize=8.3)
    ax1.set_title("读操作源同步时序", fontsize=10)

    _timing_label(ax2, 4.7, "CK")
    _dig_wave(ax2, 4.7, _clk_levels(0, 9, 1, True), PRIMARY, amp=0.25)
    _timing_label(ax2, 3.8, "CMD")
    _dig_wave(ax2, 3.8, [(0, 1.0, 0), (1.0, 1.8, 1), (1.8, 9, 0)], SECONDARY, amp=0.22)
    ax2.text(1.4, 3.8, "WR", ha="center", va="center", fontsize=8.2, color=SECONDARY)
    _timing_label(ax2, 2.9, "DQS")
    dqs_w = [(0, 2.8, 0)]
    for k in range(4):
        t0 = 2.8 + k * 0.5
        dqs_w.append((t0, t0 + 0.25, 1))
        dqs_w.append((t0 + 0.25, t0 + 0.5, 0))
    dqs_w.append((4.8, 9, 0))
    _dig_wave(ax2, 2.9, dqs_w, ACCENT, amp=0.25)
    _timing_label(ax2, 1.9, "DQ")
    for i in range(8):
        x0 = 2.45 + i * 0.25
        ax2.add_patch(Rectangle((x0, 1.65), 0.25, 0.5, facecolor=SKY, alpha=0.28, edgecolor=SKY, lw=0.7))
        ax2.text(x0 + 0.125, 1.90, "D%d" % i, ha="center", va="center", fontsize=5.6)
    ax2.axvline(2.5, color=GREY, ls=":", lw=1.0)
    ax2.axvline(2.8, color=ORANGE, ls=":", lw=1.0)
    ax2.annotate("", xy=(2.5, 4.15), xytext=(2.8, 4.15), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax2.text(3.15, 4.18, "tDQSS", fontsize=8.3, color=ORANGE)
    ax2.text(0.0, 1.05, "写：MC 发 DQS/DQ，DRAM 采样", fontsize=8.3)
    ax2.text(6.0, 3.38, "写训练保证 DQ 在 DQS 沿前稳定", ha="center", fontsize=7.9, color=ACCENT)
    ax2.set_title("写操作源同步时序", fontsize=10)
    return save(fig, "6.2", "ddr-source-sync", output_dir)


def _ddr_addressing(output_dir: Path | None) -> Path:
    """DDR4/DDR5 地址位域与 DDR5 移除低 3 位列地址。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.2)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.text(0.3, 7.25, "DDR4 x8：16 Bank（4 组 x 4），列 11 位（x4 512 B 页）", fontsize=8.8)
    _seg_bar(ax, 0.3, 6.1, 12.8, 0.75,
             [("BG", 2 / 32, PRIMARY), ("BA", 2 / 32, SKY),
              ("Row[16:0] 17 位", 17 / 32, ACCENT), ("Col[10:0] 11 位", 11 / 32, ORANGE)], fs=8.0)
    ax.text(0.3, 4.75, "DDR5 x8：32 Bank（8 组 x 4），列 12 位（x4 1 KB 页）", fontsize=8.8)
    _seg_bar(ax, 0.3, 3.6, 12.8, 0.75,
             [("BG", 3 / 34, PRIMARY), ("BA", 2 / 34, SKY),
              ("Row[16:0] 17 位", 17 / 34, ACCENT), ("Col[11:0] 12 位", 12 / 34, ORANGE)], fs=8.0)
    ax.text(0.3, 2.55, "DDR5 列地址放大看：最低 3 位（C2~C0）被移除", fontsize=8.8, color=SECONDARY)
    _seg_bar(ax, 0.3, 1.4, 8.8, 0.75,
             [("C11~C3：9 位，选 64 B 块", 9 / 12, ORANGE), ("C2 C1 C0", 3 / 12, GREY)], fs=8.0)
    ax.add_patch(Rectangle((6.9, 1.4), 2.2, 0.75, fill=False, edgecolor=SECONDARY, lw=1.8, ls="--"))
    ax.annotate("移除：访问必须按 8 的倍数列对齐", xy=(8.0, 2.15), xytext=(9.4, 2.15), fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.text(0.3, 0.55, "BL16 x 32-bit = 64 B，恰好一个缓存行；控制器不再发不对齐的列访问", fontsize=8.3, color="#555555")
    ax.set_title("DDR4 到 DDR5 的寻址位域：Bank 组加宽，列低位移除", fontsize=10)
    return save(fig, "6.2", "ddr-addressing", output_dir)


def _ddr_row_miss(output_dir: Path | None) -> Path:
    """走一遍：DDR4-3200 一次行未命中的读，tRCD=15 ns，CL=22（13.75 ns），tRP=15 ns。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.5)
    ax.set_xlim(-6.5, 57)
    ax.set_ylim(0.1, 5.5)
    _timing_label(ax, 4.35, "CMD")
    _timing_label(ax, 2.65, "DQ")
    _timing_label(ax, 1.35, "Bank3 状态")
    for x0, x1, txt, col in ((0, 1.2, "ACT", PRIMARY), (15, 16.2, "RD", ACCENT),
                             (35, 36.2, "PRE", SECONDARY), (50, 51.2, "ACT", GREY)):
        ax.add_patch(Rectangle((x0, 4.0), x1 - x0, 0.7, facecolor=col, alpha=0.28, edgecolor=col, lw=1.2))
        ax.text((x0 + x1) / 2, 4.35, txt, ha="center", va="center", fontsize=7.8)
    ax.add_patch(Rectangle((28.75, 2.3), 2.5, 0.7, facecolor=SKY, alpha=0.3, edgecolor=SKY, lw=1.2))
    ax.text(30.0, 2.65, "BL8", ha="center", va="center", fontsize=7.8)
    ax.annotate("首次数据 28.75 ns", xy=(30.0, 2.95), xytext=(31.5, 3.2), fontsize=8.2, color=SKY,
                arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    # state strip
    for x0, x1, txt, col in ((0, 35, "Active（整行在行缓冲）tRAS 约 35 ns", ACCENT), (35, 50, "Precharge", SECONDARY)):
        ax.add_patch(Rectangle((x0, 1.05), x1 - x0, 0.55, facecolor=col, alpha=0.18, edgecolor=col, lw=0.9))
        ax.text((x0 + x1) / 2, 1.32, txt, ha="center", va="center", fontsize=7.8)
    for x in (0, 15, 28.75, 35, 50):
        ax.plot([x, x], [0.8, 4.95], color=GREY, ls=":", lw=0.9)

    def span(x0, x1, y, txt, col=GREY):
        ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="<->", color=col, lw=1.0))
        ax.text((x0 + x1) / 2, y + 0.1, txt, ha="center", va="bottom", fontsize=8.0, color=col)

    span(0, 15, 3.55, "tRCD = 15 ns")
    span(15, 28.75, 3.55, "CL = 22 x 0.625 = 13.75 ns", ACCENT)
    span(35, 50, 1.85, "tRP = 15 ns")
    span(0, 50, 0.45, "tRC = tRAS + tRP 约 50 ns（同 Bank 两次 ACT 最小间隔）")
    ax.set_yticks([])
    ax.set_xticks([0, 15, 30, 45])
    ax.set_xlabel("时间 (ns)")
    for s in ("left", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("走一遍：DDR4-3200 一次行未命中的读（CL=22，tCK=0.625 ns）", fontsize=10)
    ax.text(56.5, 5.15, "行命中时只需 RD + CL 约 14 ns", ha="right", fontsize=8.2, color=ACCENT)
    return save(fig, "6.2", "ddr-row-miss", output_dir)


def _ddr_row_hit_miss(output_dir: Path | None) -> Path:
    """行命中与行未命中的延迟对比，以及 4 Bank 交错填满总线。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.2)
    ax1.set_xlim(-6, 52)
    ax1.set_ylim(0.4, 4.4)
    _timing_label(ax1, 3.4, "行命中")
    _timing_label(ax1, 1.6, "行未命中")
    # hit: RD at 0, data at 13.75
    ax1.add_patch(Rectangle((0, 3.1), 1.2, 0.6, facecolor=ACCENT, alpha=0.3, edgecolor=ACCENT, lw=1.1))
    ax1.text(0.6, 3.4, "RD", ha="center", va="center", fontsize=7.8)
    ax1.add_patch(Rectangle((13.75, 3.1), 2.5, 0.6, facecolor=SKY, alpha=0.35, edgecolor=SKY, lw=1.1))
    ax1.text(15.0, 3.4, "数据", ha="center", va="center", fontsize=7.6)
    ax1.annotate("", xy=(0, 2.75), xytext=(13.75, 2.75), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(6.9, 2.82, "CL 约 14 ns", ha="center", va="bottom", fontsize=8.2)
    # miss: PRE 0..15, ACT 15..30, RD 30..31.2, data 43.75..46.25
    for x0, x1, txt, col in ((0, 15, "PRE", SECONDARY), (15, 30, "ACT", PRIMARY), (30, 31.2, "RD", ACCENT)):
        ax1.add_patch(Rectangle((x0, 1.3), x1 - x0, 0.6, facecolor=col, alpha=0.25, edgecolor=col, lw=1.1))
        ax1.text((x0 + x1) / 2, 1.6, txt, ha="center", va="center", fontsize=7.8)
    ax1.add_patch(Rectangle((43.75, 1.3), 2.5, 0.6, facecolor=SKY, alpha=0.35, edgecolor=SKY, lw=1.1))
    ax1.text(45.0, 1.6, "数据", ha="center", va="center", fontsize=7.6)
    ax1.annotate("", xy=(0, 0.95), xytext=(43.75, 0.95), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(21.9, 0.55, "PRE + ACT + CL 约 44 ns", ha="center", fontsize=8.2)
    ax1.set_yticks([])
    ax1.set_xticks([0, 15, 30, 45])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("行命中 vs 行未命中：差在要不要换行", fontsize=10)

    ax2.set_xlim(-6, 44)
    ax2.set_ylim(0.3, 5.4)
    ax2.set_yticks([])
    ax2.set_xticks([0, 10, 20, 30, 40])
    ax2.set_xlabel("时间 (ns)")
    ax2.text(-1.0, 4.75, "单 Bank", ha="right", fontsize=8.5)
    ax2.text(-1.0, 2.35, "4 Bank", ha="right", fontsize=8.5)
    # single bank: serial ACT/RD/data/PRE repeating with gaps
    for k, x in enumerate((0, 17, 34)):
        for dx, w, txt, col in ((0, 5, "ACT", PRIMARY), (5, 1, "RD", ACCENT), (6, 3, "D", SKY), (9, 5, "PRE", SECONDARY)):
            if x + dx + w <= 42:
                ax2.add_patch(Rectangle((x + dx, 4.45), w, 0.55, facecolor=col, alpha=0.3, edgecolor=col, lw=0.8))
                ax2.text(x + dx + w / 2, 4.72, txt, ha="center", va="center", fontsize=6.6)
    # 4-bank interleave: ACT and data overlap, DQ nearly continuous
    for k in range(4):
        x = k * 8
        ax2.add_patch(Rectangle((x, 2.75), 5, 0.5, facecolor=PRIMARY, alpha=0.25, edgecolor=PRIMARY, lw=0.8))
        ax2.text(x + 2.5, 3.0, "B%d ACT" % k, ha="center", va="center", fontsize=6.6)
    for k in range(8):
        x = k * 4.5
        ax2.add_patch(Rectangle((x, 1.75), 3.5, 0.55, facecolor=SKY, alpha=0.35, edgecolor=SKY, lw=0.8))
        ax2.text(x + 1.75, 2.02, "D", ha="center", va="center", fontsize=6.8)
    ax2.text(21, 0.75, "4 个 Bank 的 ACT/PRE 与数据交错：总线几乎不空闲", ha="center", fontsize=8.2)
    ax2.set_title("多 Bank 交错掩蔽延迟、填满数据总线", fontsize=10)
    return save(fig, "6.2", "ddr-row-hit-miss", output_dir)


def _ddr_pvt_skew(output_dir: Path | None) -> Path:
    """三类错位来源与 PVT 漂移把采样点推出眼图。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 9)
    ax1.axis("off")
    y = 7.7
    ax1.text(0.2, y + 1.0, "走线长度差", fontsize=9.2, color=PRIMARY)
    ax1.plot([0.4, 4.6], [y, y], color=PRIMARY, lw=1.6)
    ax1.plot([0.4, 2.0, 2.4, 4.6], [y - 0.95, y - 0.95, y - 0.35, y - 0.35], color=ACCENT, lw=1.6)
    ax1.text(0.5, y + 0.18, "DQ 路径短", fontsize=7.6, color=PRIMARY)
    ax1.text(2.7, y - 1.18, "DQS/CK 路径绕远", fontsize=7.6, color=ACCENT)
    ax1.text(5.0, y - 0.45, "到达时间不同\n-> 相位差", fontsize=8.2)

    y = 4.7
    ax1.text(0.2, y + 1.0, "片上 IO 延迟差", fontsize=9.2, color=PRIMARY)
    for i, d in enumerate(("0.20 UI", "0.35 UI", "0.50 UI")):
        cx = 1.2 + i * 1.5
        ax1.add_patch(Rectangle((cx - 0.55, y - 0.45), 1.1, 0.9, facecolor=SKY, alpha=0.2, edgecolor=SKY, lw=1.1))
        ax1.text(cx, y, "die%d\n%s" % (i, d), ha="center", va="center", fontsize=6.9)
    ax1.text(5.4, y - 0.2, "不同 die / byte lane\n延迟不一致", fontsize=8.2)

    y = 1.9
    ax1.text(0.2, y + 1.15, "温度漂移（长期）", fontsize=9.2, color=PRIMARY)
    tx = np.linspace(0.5, 4.3, 100)
    ax1.plot(tx, y - 0.7 + 0.35 * (tx - 0.5) ** 2 / 3.6, color=ORANGE, lw=1.6)
    ax1.annotate("", xy=(4.3, y + 0.15), xytext=(3.0, y - 0.45),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
    ax1.text(5.0, y - 0.35, "延迟随温度漂移\n最初校准值失准", fontsize=8.2)
    ax1.text(5.0, 0.35, "不训练：高频下错位可能超过 1 UI", fontsize=8.2, color=SECONDARY)
    ax1.set_title("三类错位来源：走线、片上 IO、温度", fontsize=10)

    ax2.set_xlim(0, 1)
    ax2.set_ylim(-0.8, 0.9)
    x = np.linspace(0, 1, 400)
    opening = 0.55 * np.sin(np.pi * x)
    ax2.fill_between(x, -opening / 2, opening / 2, color=ACCENT, alpha=0.16)
    ax2.plot(x, opening / 2, color=ACCENT, lw=1.4)
    ax2.plot(x, -opening / 2, color=ACCENT, lw=1.4)
    ax2.axvline(0.5, color=ACCENT, ls="--", lw=1.2)
    ax2.text(0.5, 0.72, "理想采样点（眼中心）", ha="center", fontsize=8.0, color=ACCENT)
    ax2.axvline(0.95, color=SECONDARY, ls="--", lw=1.2)
    ax2.text(0.95, 0.72, "漂移后", ha="right", fontsize=8.0, color=SECONDARY)
    ax2.annotate("落在眼外 -> 采错", xy=(0.95, 0.0), xytext=(0.6, -0.58), fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.03, -0.72, "DDR5-6400：1 UI = 0.3125 ns", fontsize=8.0, color="#555555")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_xlabel("相位 / UI")
    ax2.set_ylabel("幅度（归一化）")
    ax2.set_title("PVT 漂移让采样点跑出眼图", fontsize=10)
    return save(fig, "6.2", "ddr-pvt-skew", output_dir)


def _ddr_read_training(output_dir: Path | None) -> Path:
    """读训练：扫 DQS 相位，错误数在窗口内为 0，取窗口中心。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    steps = np.arange(17)
    err = np.array([5, 4, 3, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 4, 5])
    colors = [ACCENT if e == 0 else SECONDARY for e in err]
    ax.bar(steps, err, color=colors, alpha=0.75)
    ax.axvspan(3.5, 12.5, color=ACCENT, alpha=0.10)
    ax.text(8, 4.3, "可采对窗口（眼宽）", ha="center", fontsize=8.5, color=ACCENT)
    ax.axvline(8, color=PRIMARY, ls="--", lw=1.2)
    ax.text(8, 5.2, "眼中心 -> 写入 MR", ha="center", fontsize=8.3, color=PRIMARY)
    ax.annotate("左边界", xy=(3.5, 0.15), xytext=(1.4, 4.35), fontsize=8.0, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("右边界", xy=(12.5, 0.15), xytext=(14.3, 4.35), fontsize=8.0, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlabel("DQS 相位步进（延迟码）")
    ax.set_ylabel("读回错误数")
    ax.set_xticks(range(0, 17, 2))
    ax.set_ylim(0, 5.8)
    ax.grid(True, axis="y", ls="--")
    ax.set_title("读训练：逐相位步进，扫出能采对的窗口再取中心", fontsize=10)
    return save(fig, "6.2", "ddr-read-training", output_dir)


def _ddr_write_training(output_dir: Path | None) -> Path:
    """写训练：写图案 -> 读回比较 -> 调 DQS 相位，找窗口中心。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=4.0)
    ax1.set_xlim(-0.6, 10)
    ax1.set_ylim(0, 9)
    ax1.axis("off")
    _box(ax1, 3.0, 7.9, 3.6, 0.75, "写已知图案", PRIMARY, fs=8.5)
    _box(ax1, 3.0, 6.4, 3.6, 0.75, "读回并比较", ACCENT, fs=8.5)
    _box(ax1, 3.0, 4.9, 3.6, 0.75, "全部写对？", ORANGE, fs=8.5)
    _box(ax1, 3.0, 3.2, 3.6, 0.75, "调整 DQS 相位", SECONDARY, fs=8.5)
    _box(ax1, 7.5, 4.9, 2.6, 0.75, "找到窗口中心", ACCENT, fs=8.0)
    _box(ax1, 7.5, 3.2, 2.6, 0.75, "写回 MR", GREY, fs=8.2)
    _arrow(ax1, (3.0, 7.5), (3.0, 6.8), GREY)
    _arrow(ax1, (3.0, 6.0), (3.0, 5.3), GREY)
    _arrow(ax1, (3.0, 4.5), (3.0, 3.6), SECONDARY)
    ax1.text(3.2, 4.05, "否", fontsize=8.0, color=SECONDARY)
    _arrow(ax1, (4.8, 4.9), (6.2, 4.9), ACCENT)
    ax1.text(5.5, 5.05, "是", fontsize=8.0, color=ACCENT)
    _arrow(ax1, (7.5, 4.5), (7.5, 3.6), GREY)
    ax1.annotate("", xy=(1.15, 7.9), xytext=(1.15, 3.2),
                 arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2,
                                 connectionstyle="arc3,rad=0.35"))
    ax1.text(0.2, 5.5, "换相位重试", rotation=90, va="center", fontsize=7.8, color="#555555")
    ax1.set_title("写训练：写 -> 读 -> 比对 -> 调相位", fontsize=10)

    steps = np.arange(16)
    err = np.array([4, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 2, 3, 4, 5, 6])
    colors = [ACCENT if e == 0 else SECONDARY for e in err]
    ax2.bar(steps, err, color=colors, alpha=0.75)
    ax2.axvspan(3.5, 10.5, color=ACCENT, alpha=0.10)
    ax2.axvline(7, color=PRIMARY, ls="--", lw=1.2)
    ax2.text(7, 6.1, "窗口中心 -> 写入 MR", ha="center", fontsize=8.3, color=PRIMARY)
    ax2.text(7, 5.2, "写对窗口（DRAM 端采样最稳）", ha="center", fontsize=8.2, color=ACCENT)
    ax2.set_xlabel("DQS 相位步进（延迟码）")
    ax2.set_ylabel("读回错误数")
    ax2.set_xticks(range(0, 16, 2))
    ax2.set_ylim(0, 6.6)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("写训练：窗口中心是 DRAM 端最稳采样点", fontsize=10)
    return save(fig, "6.2", "ddr-write-training", output_dir)


def _ddr_write_leveling(output_dir: Path | None) -> Path:
    """写 Leveling：MC 调 DQS 延迟，DRAM 用 CK 采样并回传 DQ[0]。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    _box(ax1, 1.2, 3.6, 1.5, 1.2, "MC", PRIMARY, fs=8.8)
    _box(ax1, 8.2, 3.6, 1.8, 1.4, "DRAM\n写 Leveling 模式", ACCENT, fs=8.0)
    ax1.plot([1.95, 7.3], [5.3, 5.3], color=PRIMARY, lw=1.6)
    ax1.annotate("", xy=(8.0, 5.3), xytext=(7.2, 5.3), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.text(4.8, 5.58, "CK（系统命令时钟）", ha="center", fontsize=8.2, color=PRIMARY)
    ax1.plot([1.95, 3.4], [3.6, 3.6], color=SECONDARY, lw=1.6)
    ax1.add_patch(Rectangle((3.4, 3.25), 1.4, 0.7, facecolor=ORANGE, alpha=0.22, edgecolor=ORANGE, lw=1.2))
    ax1.text(4.1, 3.6, "可调延迟", ha="center", va="center", fontsize=7.6)
    ax1.plot([4.8, 7.3], [3.6, 3.6], color=SECONDARY, lw=1.6)
    ax1.annotate("", xy=(8.0, 3.6), xytext=(7.2, 3.6), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax1.text(6.0, 3.12, "DQS（MC 发出，逐拍调延迟）", ha="center", fontsize=7.8, color=SECONDARY)
    ax1.plot([7.3, 1.95], [2.0, 2.0], color=SKY, lw=1.6)
    ax1.annotate("", xy=(1.9, 2.0), xytext=(7.2, 2.0), arrowprops=dict(arrowstyle="->", color=SKY, lw=1.2))
    ax1.text(4.6, 1.62, "DQ[0] 回传：CK 采样 DQS 的结果（0/1）", ha="center", fontsize=7.8, color=SKY)
    ax1.text(5.0, 0.65, "DRAM 内部用 CK 采样 DQS，把 0/1 送回 MC", ha="center", fontsize=8.0, color="#555555")
    ax1.set_title("写 Leveling：先把 DQS 与 CK 对齐", fontsize=10)

    steps = np.arange(13)
    dq = np.array([0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1])
    ax2.step(steps, dq, where="mid", color=PRIMARY, lw=1.8)
    ax2.plot([6], [0.5], "o", color=ACCENT, ms=7)
    ax2.axvline(6, color=ACCENT, ls="--", lw=1.1)
    ax2.text(6.25, 0.78, "对齐点：DQS 上升沿 = CK 上升沿", fontsize=8.2, color=ACCENT)
    ax2.text(2.0, 0.25, "DQ[0] = 0", fontsize=8.2)
    ax2.text(9.6, 0.78, "DQ[0] = 1", fontsize=8.2)
    ax2.set_xlabel("DQS 延迟码（逐拍增加）")
    ax2.set_ylabel("DRAM 返回的 DQ[0]")
    ax2.set_yticks([0, 1])
    ax2.set_ylim(-0.2, 1.25)
    ax2.grid(True, ls="--")
    ax2.set_title("扫 DQS 延迟：DQ[0] 从 0 翻到 1 处即对齐", fontsize=10)
    return save(fig, "6.2", "ddr-write-leveling", output_dir)


def _ddr_read_leveling(output_dir: Path | None) -> Path:
    """读 Leveling：各 die 返回时间参差，补偿后聚拢到同一采样窗口。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    for ax, title, offsets, win, wcol, note in (
        (ax1, "补偿前：各 die 返回时间参差", [0.0, 0.9, -0.7], (2.9, 3.8), SECONDARY, "公共窗口很窄"),
        (ax2, "补偿后：聚拢到同一采样窗口", [0.0, 0.0, 0.0], (2.0, 4.5), ACCENT, "公共窗口足够宽"),
    ):
        ax.set_xlim(0, 8)
        ax.set_ylim(0, 5.2)
        ax.axvspan(win[0], win[1], color=wcol, alpha=0.12)
        ax.axvline((win[0] + win[1]) / 2, color=wcol, ls="--", lw=1.0)
        for i, off in enumerate(offsets):
            y = 3.9 - i * 1.25
            ax.text(0.15, y, "Die%d" % i, fontsize=8.3, va="center")
            ax.add_patch(Rectangle((2.0 + off, y - 0.35), 2.5, 0.7, facecolor=SKY, alpha=0.3, edgecolor=SKY, lw=1.0))
            ax.text(3.25 + off, y, "读数据", ha="center", va="center", fontsize=7.6)
        ax.text(4.0, 0.65, note, ha="center", fontsize=8.2, color=wcol)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.set_xlabel("时间（相对读命令）")
        ax.set_title(title, fontsize=9.8)
    return save(fig, "6.2", "ddr-read-leveling", output_dir)


def _ddr_dqs_gate(output_dir: Path | None) -> Path:
    """DQS Gate 训练：开门过早、过晚与对准三种情况。"""
    fig, axes = panel_grid(3, width=3.1, height=2.9)
    cases = [
        ("开早：采到预充噪声", 0.9, 4.5, (0.9, 2.0), SECONDARY),
        ("开晚：丢掉首 bit", 2.6, 5.0, (2.0, 2.6), ORANGE),
        ("对准：窗口居中", 1.8, 4.7, None, ACCENT),
    ]
    for ax, (title, g0, g1, bad, col) in zip(axes, cases):
        ax.set_xlim(0, 6)
        ax.set_ylim(0.2, 4.8)
        _timing_label(ax, 3.9, "DQS")
        lv = [(0, 1.5, 0), (1.5, 1.75, 1), (1.75, 2.0, 0)]
        for k in range(5):
            t0 = 2.0 + k * 0.5
            lv.append((t0, t0 + 0.25, 1))
            lv.append((t0 + 0.25, t0 + 0.5, 0))
        lv.append((4.5, 6, 0))
        _dig_wave(ax, 3.9, lv, PRIMARY, amp=0.22)
        _timing_label(ax, 2.8, "DQ")
        ax.add_patch(Rectangle((2.0, 2.45), 2.5, 0.7, facecolor=SKY, alpha=0.3, edgecolor=SKY, lw=1.0))
        ax.text(3.25, 2.8, "数据有效", ha="center", va="center", fontsize=7.8)
        _timing_label(ax, 1.5, "Gate")
        _dig_wave(ax, 1.5, [(0, g0, 0), (g0, g1, 1), (g1, 6, 0)], col, amp=0.22)
        if bad:
            ax.axvspan(bad[0], bad[1], color=SECONDARY, alpha=0.25)
            ax.text((bad[0] + bad[1]) / 2, 0.7, "采错区", ha="center", fontsize=7.6, color=SECONDARY)
        else:
            ax.axvspan(2.0, 4.5, color=ACCENT, alpha=0.12)
            ax.text(3.25, 0.7, "整段在窗内", ha="center", fontsize=7.6, color=ACCENT)
        ax.set_title(title, fontsize=9)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.set_xlabel("时间")
    return save(fig, "6.2", "ddr-dqs-gate", output_dir)


def _ddr_zq_cal(output_dir: Path | None) -> Path:
    """ZQ 校准：内部阻抗阵列与外部 RZQ 比对，校准码写入寄存器。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.add_patch(Rectangle((0.4, 0.6), 6.8, 5.8, facecolor=PRIMARY, alpha=0.05, edgecolor=PRIMARY, lw=1.5))
    ax.text(0.7, 6.0, "DRAM 内部", fontsize=9.2, color=PRIMARY)
    _box(ax, 2.2, 4.9, 2.8, 1.1, "可调驱动 / ODT\n（并联开关阵列）", ACCENT, fs=8.2)
    _box(ax, 2.2, 1.9, 2.8, 1.1, "比较器：与 RZQ\n基准比对", ORANGE, fs=8.2)
    _box(ax, 5.5, 1.9, 1.4, 1.1, "校准码\n寄存器", PRIMARY, fs=8.0)
    # internal adjustable resistor to ground
    ax.plot([3.6, 4.4], [4.35, 4.35], color="#333333", lw=1.4)
    ax.add_patch(Rectangle((4.4, 4.12), 0.7, 0.46, facecolor="#FFFFFF", edgecolor="#333333", lw=1.2))
    ax.text(4.75, 4.75, "$R_{sw}$", ha="center", fontsize=8.5)
    ax.plot([4.75, 4.75], [4.12, 3.2], color="#333333", lw=1.4)
    ax.plot([4.55, 4.95], [3.2, 3.2], color="#333333", lw=1.2)
    ax.plot([4.62, 4.88], [3.08, 3.08], color="#333333", lw=1.2)
    ax.plot([4.70, 4.80], [2.96, 2.96], color="#333333", lw=1.2)
    ax.text(5.0, 3.32, "GND", fontsize=7.4, color="#555555")
    # comparator inputs: internal impedance voltage and ZQ voltage
    ax.annotate("", xy=(2.2, 2.45), xytext=(2.2, 4.3), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.plot([7.2, 6.9, 6.9, 3.3, 3.3], [3.0, 3.0, 2.8, 2.8, 2.55], color=GREY, lw=1.0)
    ax.annotate("", xy=(3.3, 2.45), xytext=(3.3, 2.6), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.annotate("", xy=(4.75, 2.2), xytext=(3.65, 2.2), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.plot([5.5, 5.5, 3.95, 3.95], [2.45, 5.6, 5.6, 4.95], color=PRIMARY, lw=1.0, ls="--")
    ax.annotate("", xy=(3.65, 4.95), xytext=(3.95, 4.95), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax.text(5.6, 5.7, "设定档位", fontsize=7.8, color=PRIMARY)
    # ZQ pin and RZQ
    ax.plot([7.2, 8.3], [3.0, 3.0], color=SECONDARY, lw=1.6)
    ax.plot([8.3, 8.3], [3.0, 2.4], color=SECONDARY, lw=1.6)
    ax.add_patch(Rectangle((8.05, 1.75), 0.5, 0.65, facecolor="#FFFFFF", edgecolor=SECONDARY, lw=1.3))
    ax.plot([8.3, 8.3], [1.75, 1.2], color=SECONDARY, lw=1.4)
    ax.plot([8.05, 8.55], [1.2, 1.2], color=SECONDARY, lw=1.2)
    ax.plot([8.15, 8.45], [1.08, 1.08], color=SECONDARY, lw=1.2)
    ax.plot([8.25, 8.35], [0.96, 0.96], color=SECONDARY, lw=1.2)
    ax.text(8.75, 2.25, "$R_{ZQ}=240\\ \\Omega$\n（1% 精密电阻）", fontsize=8.3, color=SECONDARY)
    ax.text(7.25, 3.22, "ZQ 引脚", fontsize=8.2, color=SECONDARY)
    ax.text(5.0, 1.15, "校准码 -> 输出驱动 / ODT 档位", ha="center", fontsize=8.0, color=PRIMARY)
    ax.text(6.2, 0.25, "上电发 ZQ Calibration 校正到 34 / 40 / 48 $\\Omega$；温度漂移后用 ZQ Cal Short 快速再校准",
            ha="center", fontsize=8.0, color="#555555")
    ax.set_title("ZQ 校准：用外部 RZQ 把内部阻抗校到目标档位", fontsize=10)
    return save(fig, "6.2", "ddr-zq-cal", output_dir)


def _ddr_vref_cal(output_dir: Path | None) -> Path:
    """VREF 扫描找最稳参考电平，以及占空比失真补偿。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    vref = np.linspace(0.2, 0.8, 200)
    err = 6 * np.abs(vref - 0.5) / 0.3
    err = np.where(err < 0.2, 0, err)
    ax1.plot(vref, err, color=PRIMARY, lw=1.8)
    ax1.axvspan(0.42, 0.58, color=ACCENT, alpha=0.14)
    ax1.axvline(0.5, color=ACCENT, ls="--", lw=1.1)
    ax1.text(0.5, 5.3, "最稳点 -> 写入 MR", ha="center", fontsize=8.3, color=ACCENT)
    ax1.text(0.5, 4.6, "可判对窗口", ha="center", fontsize=8.0, color=ACCENT)
    ax1.text(0.23, 4.3, "太高：0 判成 1", fontsize=7.8, color=SECONDARY)
    ax1.text(0.77, 4.3, "太低：1 判成 0", ha="right", fontsize=7.8, color=SECONDARY)
    ax1.set_xlabel("VREF 参考电平（归一化）")
    ax1.set_ylabel("误码数")
    ax1.set_ylim(0, 5.8)
    ax1.grid(True, ls="--")
    ax1.set_title("VREF 训练：扫参考电平找窗口中心", fontsize=10)

    t = np.linspace(0, 4, 2000)
    bad = (np.mod(t, 1.0) < 0.4).astype(float)
    good = (np.mod(t, 1.0) < 0.5).astype(float)
    ax2.plot(t, 3.6 + 0.5 * bad, color=SECONDARY, lw=1.6, label="失真：高 40% / 低 60%")
    ax2.plot(t, 1.8 + 0.5 * good, color=ACCENT, lw=1.6, label="补偿后：50% / 50%")
    ax2.text(0.0, 4.5, "双沿采样：高、低半周期都要留够裕量", fontsize=8.2, color="#555555")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0.6, 5.0)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（CK 周期）")
    ax2.legend(frameon=False, loc="lower center", fontsize=7.8)
    ax2.set_title("占空比校准：把高/低半周期拉回对称", fontsize=10)
    return save(fig, "6.2", "ddr-vref-cal", output_dir)


def _ddr_mode_register(output_dir: Path | None) -> Path:
    """训练结果写回 MR：训练项 -> MR 字段 -> 生效对象。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    heads = [(1.6, "训练项"), (6.0, "MR 字段"), (10.3, "生效对象")]
    for x, h in heads:
        ax.text(x, 6.65, h, ha="center", fontsize=9.2, color=PRIMARY)
    rows = [
        ("读/写训练", "DQS / DQ 延迟码", "内部延迟链", ACCENT),
        ("ZQ 校准", "驱动 / ODT 档位", "输出驱动与端接阻抗", SECONDARY),
        ("VREF 校准", "VREF 参考码", "数据判断参考电平", ORANGE),
        ("写 Leveling", "DQS 相对 CK 偏移", "写时序基准", PRIMARY),
        ("Duty Cycle", "占空比修正码", "双沿采样裕量", GREY),
    ]
    for i, (a, b, c, col) in enumerate(rows):
        y = 5.55 - i * 1.05
        _box(ax, 1.6, y, 2.4, 0.7, a, col, fs=8.0)
        _box(ax, 6.0, y, 3.2, 0.7, b, col, fs=8.0)
        _box(ax, 10.3, y, 3.2, 0.7, c, col, fs=8.0)
        _arrow(ax, (2.85, y), (4.35, y), GREY)
        _arrow(ax, (7.65, y), (8.65, y), GREY)
    ax.text(6.0, 0.45, "结果保持到待机/主刷新；温度大幅漂移或退出深刷新时可快速重校准（ZQ Cal Short / 重训练）",
            ha="center", fontsize=8.1, color="#555555")
    ax.set_title("训练结果固化：相位/电平/阻抗校准值最终都写回 MR", fontsize=10)
    return save(fig, "6.2", "ddr-mode-register", output_dir)


def _ddr_pam4_eyes(output_dir: Path | None) -> Path:
    """NRZ 1 个眼 vs PAM-4 3 个眼、3 组阈值。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    x = np.linspace(0, 1, 300)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.15)
    ax1.axhline(0.85, color=PRIMARY, lw=1.2, alpha=0.5)
    ax1.axhline(0.15, color=PRIMARY, lw=1.2, alpha=0.5)
    up = 0.5 + 0.35 * np.sin(np.pi * x)
    dn = 0.5 - 0.35 * np.sin(np.pi * x)
    ax1.fill_between(x, dn, up, color=ACCENT, alpha=0.18)
    ax1.plot(x, up, color=ACCENT, lw=1.4)
    ax1.plot(x, dn, color=ACCENT, lw=1.4)
    ax1.axhline(0.5, color=ORANGE, ls="--", lw=1.2)
    ax1.text(0.02, 0.88, "1", fontsize=8.5)
    ax1.text(0.02, 0.10, "0", fontsize=8.5)
    ax1.text(0.98, 0.54, "VREF（1 个阈值）", ha="right", fontsize=8.0, color=ORANGE,
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.0))
    ax1.text(0.5, 0.68, "1 个大眼", ha="center", va="center", fontsize=8.5, color=ACCENT,
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.0))
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.set_xlabel("相位 / UI")
    ax1.set_ylabel("电平")
    ax1.set_title("NRZ：2 电平 -> 1 个眼、1 个阈值", fontsize=9.8)

    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1.15)
    levels = [0.1, 0.3667, 0.6333, 0.9]
    labels = ["00", "01", "11", "10"]
    for lv, lab in zip(levels, labels):
        ax2.axhline(lv, color=PRIMARY, lw=1.0, alpha=0.4)
        ax2.text(0.02, lv + 0.02, lab, fontsize=7.6)
    for i in range(3):
        lo, hi = levels[i], levels[i + 1]
        mid = (lo + hi) / 2
        half = (hi - lo) / 2
        up = mid + half * np.sin(np.pi * x)
        dn = mid - half * np.sin(np.pi * x)
        ax2.fill_between(x, dn, up, color=ACCENT, alpha=0.16)
        ax2.plot(x, up, color=ACCENT, lw=1.0)
        ax2.plot(x, dn, color=ACCENT, lw=1.0)
        ax2.axhline(mid, color=ORANGE, ls="--", lw=1.0)
    for mid, lab in ((0.2333, "VREF_L"), (0.5, "VREF_M"), (0.7667, "VREF_H")):
        ax2.text(0.98, mid + 0.03, lab, ha="right", fontsize=7.4, color=ORANGE,
                 bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=0.8))
    ax2.text(0.5, 1.02, "3 个小眼", ha="center", fontsize=8.2, color=ACCENT)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_xlabel("眼高缩到约 1/3，需 3 组阈值与更细 VREF 步进")
    ax2.set_ylabel("电平")
    ax2.set_title("PAM-4：4 电平 -> 3 个眼、3 组阈值", fontsize=9.8)
    return save(fig, "6.2", "ddr-pam4-eyes", output_dir)


def _ddr_refresh_leak(output_dir: Path | None) -> Path:
    """电容漏电衰减与周期刷新，以及行计数器遍历。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    t = np.linspace(0, 64, 1000)
    no_ref = 0.55 + 0.45 * np.exp(-t / 55)
    ax1.plot(t, no_ref, color=SECONDARY, lw=1.6)
    tt = np.linspace(0, 64, 3000)
    v = 0.7 + 0.3 * np.exp(-(tt % 8.0) / 25)
    ax1.plot(tt, v, color=ACCENT, lw=1.5)
    ax1.text(3, 0.72, "不刷新：电荷衰减", fontsize=7.8, color=SECONDARY)
    ax1.text(48, 1.04, "周期刷新（示意）", fontsize=7.6, color=ACCENT)
    ax1.axhline(0.6, color=GREY, ls="--", lw=0.9)
    ax1.text(63, 0.62, "判别下限", ha="right", fontsize=7.8, color="#555555")
    ax1.text(32, 0.4, "tREF = 64 ms（DDR4）；DDR5 缩短到 32 ms\n实际每约 7.8 us 刷新一行，8192 行覆盖 64 ms",
             ha="center", fontsize=7.8)
    ax1.set_xlim(0, 64)
    ax1.set_ylim(0.32, 1.08)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("电容电压（归一化）")
    ax1.grid(True, ls="--")
    ax1.set_title("不刷新就会漏光：刷新把电荷补回来", fontsize=9.8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5)
    ax2.axis("off")
    for i in range(16):
        x0 = 0.5 + i * 0.56
        col = ACCENT if i < 6 else "#EEEEEE"
        ax2.add_patch(Rectangle((x0, 2.6), 0.5, 0.8, facecolor=col, alpha=0.5 if i < 6 else 1.0,
                                edgecolor="#888888", lw=0.6))
    ax2.annotate("", xy=(0.5 + 6 * 0.56, 2.3), xytext=(0.5 + 6 * 0.56, 3.7),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax2.text(0.5 + 6 * 0.56, 3.9, "行计数器", ha="center", fontsize=8.2, color=ORANGE)
    ax2.text(5.0, 1.85, "每次 Auto Refresh：计数器指向的行被读出并重写，然后加 1", ha="center", fontsize=8.2)
    ax2.text(5.0, 1.25, "扫完所有行（如 8192 行）用掉一个 tREF", ha="center", fontsize=8.2)
    ax2.text(5.0, 0.6, "DDR4：tREF = 64 ms；DDR5：32 ms（85 C 以下）", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.set_title("自动刷新：内部行计数器遍历所有行", fontsize=9.8)
    return save(fig, "6.2", "ddr-refresh-leak", output_dir)


def _ddr_refresh_ab_sb(output_dir: Path | None) -> Path:
    """All-Bank 刷新黑洞 vs Same-Bank 只刷一个 Bank。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4)
    for ax, title in ((ax1, "All-Bank Refresh（REFab）"), (ax2, "Same-Bank Refresh（REFsb）")):
        ax.set_xlim(0, 32)
        ax.set_ylim(0, 5.2)
        ax.set_yticks([])
        ax.set_xlabel("时间 (us)")
        ax.set_title(title, fontsize=9.8)
    refresh = [0.0, 7.8, 15.6, 23.4]
    # left: all banks blocked during refresh
    _timing_label(ax1, 3.8, "Bank0~3")
    _timing_label(ax1, 2.2, "DQ 总线")
    for k in range(4):
        x0 = refresh[k] + 0.9
        x1 = refresh[k + 1] if k + 1 < 4 else 32
        ax1.add_patch(Rectangle((x0, 3.45), x1 - x0, 0.7, facecolor=ACCENT, alpha=0.22, edgecolor=ACCENT, lw=0.8))
        ax1.add_patch(Rectangle((x0, 1.85), x1 - x0, 0.7, facecolor=SKY, alpha=0.25, edgecolor=SKY, lw=0.8))
    for x0 in refresh:
        ax1.add_patch(Rectangle((x0, 3.45), 0.85, 0.7, facecolor=SECONDARY, alpha=0.4, edgecolor=SECONDARY, lw=0.9))
        ax1.add_patch(Rectangle((x0, 1.85), 0.85, 0.7, facecolor=SECONDARY, alpha=0.4, edgecolor=SECONDARY, lw=0.9))
        ax1.text(x0 + 0.42, 4.45, "REFab", ha="center", fontsize=7.0, color=SECONDARY)
    ax1.annotate("刷新黑洞：tRFC 几百 ns 内\n所有 Bank 都停服", xy=(0.85, 2.2), xytext=(6.5, 0.55),
                 fontsize=8.0, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(31.5, 0.8, "高温下刷新间隔减半", ha="right", fontsize=7.8, color=ORANGE)
    # right: only Bank0 refreshes; other banks serve continuously
    for i in range(4):
        y = 3.9 - i * 0.95
        _timing_label(ax2, y, "Bank%d" % i)
        if i > 0:
            ax2.add_patch(Rectangle((0.0, y - 0.3), 32.0, 0.6, facecolor=ACCENT, alpha=0.22,
                                    edgecolor=ACCENT, lw=0.7))
            ax2.text(16, y, "继续 ACT / RD 服务", ha="center", va="center", fontsize=7.4, color="#1a6b50")
        else:
            for k in range(4):
                x0 = refresh[k] + 0.9
                x1 = refresh[k + 1] if k + 1 < 4 else 32
                ax2.add_patch(Rectangle((x0, y - 0.3), x1 - x0, 0.6, facecolor=ACCENT, alpha=0.22,
                                        edgecolor=ACCENT, lw=0.7))
            for x0 in refresh:
                ax2.add_patch(Rectangle((x0, y - 0.3), 0.85, 0.6, facecolor=SECONDARY, alpha=0.4,
                                        edgecolor=SECONDARY, lw=0.8))
                ax2.text(x0 + 0.42, y + 0.42, "REFsb", ha="center", fontsize=6.8, color=SECONDARY)
    ax2.text(16, 0.55, "只刷 Bank0，其余 Bank 继续服务", ha="center", fontsize=8.2, color=ACCENT)
    return save(fig, "6.2", "ddr-refresh-ab-sb", output_dir)


def _ddr_ecc_two_levels(output_dir: Path | None) -> Path:
    """系统级 ECC（64+8）与 DDR5 片上 ECC 的分层。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.text(5, 6.55, "系统级 ECC（External / True ECC）", ha="center", fontsize=9.0, color=PRIMARY)
    for i in range(9):
        cx = 1.0 + i * 0.95
        _dram_chip(ax1, cx, 4.75, "x8\nECC" if i == 8 else "x8", SECONDARY if i == 8 else PRIMARY, w=0.75, h=0.9)
    ax1.plot([0.55, 9.0], [3.95, 3.95], color=PRIMARY, lw=2.0)
    ax1.text(5.0, 3.55, "64 bit 数据 + 8 bit 校验 = 72 bit 总线", ha="center", fontsize=8.2, color=PRIMARY)
    _box(ax1, 5.0, 2.35, 6.2, 0.8, "内存控制器：检错/纠错（SEC-DED，纠 1 检 2）", ACCENT, fs=8.2)
    ax1.text(5.0, 1.25, "8 bit 纠 1 bit（容量按 8/9）；颗粒数为 9 的倍数", ha="center", fontsize=8.0)
    ax1.text(5.0, 0.55, "可上报错误详情，服务器/工作站标配", ha="center", fontsize=8.0, color="#555555")
    ax1.set_title("系统级 ECC：在总线上多传校验位", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 7)
    ax2.axis("off")
    ax2.text(5, 6.55, "片上 ECC（On-die ECC，DDR5）", ha="center", fontsize=9.0, color=ACCENT)
    for i in range(8):
        cx = 1.15 + i * 1.05
        _dram_chip(ax2, cx, 4.75, "DRAM\nx8", ACCENT, w=0.9, h=1.05)
    ax2.annotate("片内 ECC（每颗内部）", xy=(2.2, 5.28), xytext=(5.0, 5.75), ha="center", fontsize=8.0,
                 color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.plot([0.6, 9.1], [3.95, 3.95], color=PRIMARY, lw=2.0)
    ax2.text(5.0, 3.55, "64 bit 总线（无额外数据线、无额外芯片）", ha="center", fontsize=8.2, color=PRIMARY)
    _box(ax2, 5.0, 2.35, 6.2, 0.8, "内存控制器：只看到 64 bit", PRIMARY, fs=8.2)
    ax2.text(5.0, 1.25, "每颗颗粒在片内检测并纠正存储错误", ha="center", fontsize=8.0)
    ax2.text(5.0, 0.55, "不向 CPU 上报错误详情；不替代系统级 ECC", ha="center", fontsize=8.0, color="#555555")
    ax2.set_title("片上 ECC：在每颗颗粒内部纠错", fontsize=10)
    return save(fig, "6.2", "ddr-ecc-two-levels", output_dir)


def _ddr_dbi(output_dir: Path | None) -> Path:
    """DBI：数据总线反转减少同时翻转位数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.text(0.2, 5.55, "未用 DBI：0xFF -> 0x00", fontsize=8.8, color=PRIMARY)
    ax1.add_patch(Rectangle((0.4, 4.45), 2.4, 0.7, facecolor=PRIMARY, alpha=0.25, edgecolor=PRIMARY, lw=1.1))
    ax1.text(1.6, 4.8, "1111 1111", ha="center", va="center", fontsize=8.0, family="monospace")
    ax1.add_patch(Rectangle((5.2, 4.45), 2.4, 0.7, facecolor=PRIMARY, alpha=0.08, edgecolor=PRIMARY, lw=1.1))
    ax1.text(6.4, 4.8, "0000 0000", ha="center", va="center", fontsize=8.0, family="monospace")
    ax1.annotate("", xy=(5.1, 4.8), xytext=(2.9, 4.8), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax1.text(4.0, 5.15, "8 位同时翻转", ha="center", fontsize=8.2, color=SECONDARY)

    ax1.text(0.2, 3.15, "用 DBI：0x00 取反为 0xFF，DBI=1", fontsize=8.8, color=ACCENT)
    ax1.add_patch(Rectangle((0.4, 2.05), 2.4, 0.7, facecolor=ACCENT, alpha=0.25, edgecolor=ACCENT, lw=1.1))
    ax1.text(1.6, 2.4, "1111 1111", ha="center", va="center", fontsize=8.0, family="monospace")
    ax1.add_patch(Rectangle((5.2, 2.05), 2.4, 0.7, facecolor=ACCENT, alpha=0.25, edgecolor=ACCENT, lw=1.1))
    ax1.text(6.4, 2.4, "1111 1111", ha="center", va="center", fontsize=8.0, family="monospace")
    ax1.annotate("", xy=(5.1, 2.4), xytext=(2.9, 2.4), arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
    ax1.text(4.0, 2.75, "数据 0 位翻转，仅 DBI 标志翻 1 位", ha="center", fontsize=8.0, color=ACCENT)
    ax1.text(5.0, 0.85, "接收端看到 DBI=1 就把总线数据取反还原", ha="center", fontsize=8.0, color="#555555")
    ax1.set_title("DBI：翻转数据总线，减少同时翻转的位数", fontsize=9.8)

    ax2.bar(["未用 DBI", "用 DBI"], [8, 1], color=[SECONDARY, ACCENT], alpha=0.8, width=0.55)
    ax2.text(0, 8.3, "8 位", ha="center", fontsize=8.5)
    ax2.text(1, 1.3, "1 位", ha="center", fontsize=8.5)
    ax2.set_ylim(0, 9.5)
    ax2.set_ylabel("同时翻转的位数")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("翻转越少，di/dt 噪声与功耗越小", fontsize=9.8)
    return save(fig, "6.2", "ddr-dbi", output_dir)


def _ddr_bw_latency(output_dir: Path | None) -> Path:
    """带宽逐代翻倍，而 CL 周期数更大但绝对延迟更短。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)
    gens = ["DDR1\n400", "DDR2\n800", "DDR3\n1600", "DDR4\n3200", "DDR5\n6400"]
    bw = [0.4, 0.8, 1.6, 3.2, 6.4]
    colors = [PRIMARY, PRIMARY, PRIMARY, ACCENT, SECONDARY]
    ax1.bar(gens, bw, color=colors, alpha=0.8)
    for i, v in enumerate(bw):
        ax1.text(i, v + 0.15, "%.1f" % v, ha="center", fontsize=8.0)
    ax1.set_ylabel("单颗 x8 带宽 (GB/s)")
    ax1.set_ylim(0, 7.6)
    ax1.grid(True, axis="y", ls="--")
    ax1.set_xlabel("代际 / 最高数据率 (MT/s)")
    ax1.set_title("带宽 = 数据率 x 8 bit / 8（单颗粒）", fontsize=9.8)

    labels = ["DDR4-3200\nCL=22\ntCK=0.625 ns", "DDR5-6400\nCL=40\ntCK=0.3125 ns"]
    tcl = [13.75, 12.5]
    ax2.bar(labels, tcl, color=[PRIMARY, SECONDARY], alpha=0.8, width=0.55)
    for i, v in enumerate(tcl):
        ax2.text(i, v + 0.3, "%.2f ns" % v, ha="center", fontsize=8.5)
    ax2.set_ylabel("CL 绝对延迟 (ns)")
    ax2.set_ylim(0, 17)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("CL 周期数更大，绝对延迟反而更短", fontsize=9.8)
    ax2.text(0.5, 15.2, "判断延迟要看绝对时间，不是周期数", ha="center", fontsize=8.0, color="#555555")
    return save(fig, "6.2", "ddr-bw-latency", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _bank_timing(output_dir),
        _training(output_dir),
        _ddr4_dimm(output_dir),
        _ddr5_dimm(output_dir),
        _ddr_cell_1t1c(output_dir),
        _ddr_bank_hierarchy(output_dir),
        _ddr_charge_sharing(output_dir),
        _ddr_prefetch(output_dir),
        _ddr_mtps_mhz(output_dir),
        _ddr_chip_org(output_dir),
        _ddr_rank_compose(output_dir),
        _ddr_channel_load(output_dir),
        _ddr_source_sync(output_dir),
        _ddr_addressing(output_dir),
        _ddr_row_miss(output_dir),
        _ddr_row_hit_miss(output_dir),
        _ddr_pvt_skew(output_dir),
        _ddr_read_training(output_dir),
        _ddr_write_training(output_dir),
        _ddr_write_leveling(output_dir),
        _ddr_read_leveling(output_dir),
        _ddr_dqs_gate(output_dir),
        _ddr_zq_cal(output_dir),
        _ddr_vref_cal(output_dir),
        _ddr_mode_register(output_dir),
        _ddr_pam4_eyes(output_dir),
        _ddr_refresh_leak(output_dir),
        _ddr_refresh_ab_sb(output_dir),
        _ddr_ecc_two_levels(output_dir),
        _ddr_dbi(output_dir),
        _ddr_bw_latency(output_dir),
    ]
