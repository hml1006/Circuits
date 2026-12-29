"""4.33 混合信号IC：信号链、衬底噪声路径与隔离手段。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.33"]


def plt_rect(x, y, w, h, **kwargs):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kwargs)


def _signal_chain(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.4)
    ax.axis("off")

    blocks = [
        (0.15, "传感器/\n天线", OKABE_ITO["orange"]),
        (2.05, "模拟前端\nAFE", PRIMARY),
        (3.95, "ADC", PRIMARY),
        (5.85, "数字处理\nDSP", OKABE_ITO["sky_blue"]),
        (7.75, "DAC", PRIMARY),
        (9.35, "执行器/\n发射", OKABE_ITO["orange"]),
    ]
    for x, text, color in blocks:
        ax.add_patch(
            plt_rect(
                x,
                1.25,
                0.85 if x < 9 else 0.6,
                0.75,
                facecolor=color,
                edgecolor="#333333",
                linewidth=1.2,
                alpha=0.75,
            )
        )
        ax.text(x + (0.425 if x < 9 else 0.3), 1.625, text, ha="center", va="center", fontsize=9)

    for x in (1.0, 2.9, 4.8, 6.7, 8.6):
        ax.annotate(
            "",
            xy=(x + 0.25, 1.625),
            xytext=(x, 1.625),
            arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.3},
        )

    ax.text(4.2, 0.65, "时钟", fontsize=9, color=SECONDARY)
    ax.annotate(
        "",
        xy=(4.3, 1.2),
        xytext=(4.2, 0.85),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.2, "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(6.2, 1.2),
        xytext=(4.6, 0.85),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.2, "ls": "--"},
    )
    ax.text(7.2, 0.45, "电源管理 PMU", fontsize=9, color=ACCENT)
    ax.annotate(
        "",
        xy=(2.5, 1.2),
        xytext=(7.0, 0.65),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.set_title("混合信号信号链：模拟→数字→模拟，时钟与电源贯穿", fontsize=10)


def _substrate(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    ax.add_patch(
        plt_rect(0.2, 0.2, 9.6, 3.4, facecolor="#F2F2F2", edgecolor="#666666", linewidth=1.2)
    )
    ax.text(0.35, 3.25, "P 型衬底", fontsize=9, color="#555555")

    ax.add_patch(
        plt_rect(0.8, 1.5, 2.6, 1.5, facecolor=OKABE_ITO["orange"], edgecolor="#333333",
                 alpha=0.55, linewidth=1.1)
    )
    ax.text(2.1, 2.25, "数字开关区\n$I_{switch}$", ha="center", va="center", fontsize=9)
    ax.add_patch(
        plt_rect(6.6, 1.5, 2.6, 1.5, facecolor=PRIMARY, edgecolor="#333333",
                 alpha=0.45, linewidth=1.1)
    )
    ax.text(7.9, 2.25, "敏感模拟区\n$V_{sub}$", ha="center", va="center", fontsize=9)

    for x in (4.35, 5.65):
        ax.plot([x, x], [1.5, 3.0], color=ACCENT, linewidth=5, solid_capstyle="butt")
    ax.text(5.0, 1.15, "保护环 / 深 N 阱", ha="center", fontsize=9, color=ACCENT)

    ax.annotate(
        "",
        xy=(6.5, 3.05),
        xytext=(3.5, 3.05),
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.5,
                    "connectionstyle": "arc3,rad=-0.25"},
    )
    ax.text(5.0, 3.45, "$V_{sub}=I_{switch}\\,Z_{sub}(f)$", ha="center", fontsize=10,
            color=SECONDARY)
    ax.set_title("衬底噪声沿共享地基传播", fontsize=10)


def _isolation(ax):
    labels = ["单保护环", "双保护环", "三环+DNW", "深 N 阱", "SOI"]
    values = [15, 25, 35, 30, 50]
    colors = [OKABE_ITO["orange"], OKABE_ITO["yellow"], ACCENT, PRIMARY,
              OKABE_ITO["reddish_purple"]]

    y = np.arange(len(labels))
    ax.barh(y, values, color=colors, alpha=0.8, edgecolor="#333333", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    for yi, v in zip(y, values):
        ax.text(v + 1, yi, f"{v} dB", va="center", fontsize=9, color="#333333")
    ax.set_xlim(0, 58)
    ax.set_xlabel("典型隔离度 (dB)")
    ax.grid(True, axis="x", linestyle="--", alpha=0.6)
    ax.set_title("隔离手段的典型衰减（数量级）", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.33）：耦合路径、CDR、LDO、隔离与版图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, circuit, panel_grid, save, timing


def _box(ax, x, y, w, h, text, color=PRIMARY, alpha=0.35, fontsize=9.0):
    ax.add_patch(plt_rect(x, y, w, h, facecolor=color, edgecolor="#333333", lw=1.1, alpha=alpha))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _arr(ax, p0, p1, color="#333333", lw=1.4, ls="-", rad=0.0):
    ax.annotate(
        "",
        xy=p1,
        xytext=p0,
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                        connectionstyle="arc3,rad=%.2f" % rad, mutation_scale=12),
    )


def _log_ticks(ax, which, ticks, labels):
    """对数轴显式刻度：避免 10^-n 默认标签里的负号缺字形。"""
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter

    axis = ax.xaxis if which == "x" else ax.yaxis
    axis.set_minor_formatter(NullFormatter())
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FixedFormatter(labels))


def _coupling_paths(output_dir: Path | None) -> Path:
    """2.3 四条耦合路径同图：衬底、电源、信号线、时钟馈通，各标公式与量级。"""
    fig, axes = panel_grid(4, ncols=2, width=4.9, height=3.0)

    # (a) 衬底耦合
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.add_patch(plt_rect(0.2, 0.5, 9.6, 1.9, facecolor="#F2F2F2", edgecolor="#666666", lw=1.0))
    ax.text(9.6, 2.1, "P 型衬底", fontsize=8.5, color="#555555", ha="right")
    _box(ax, 0.8, 2.5, 2.4, 1.5, "数字开关区\n$I_{switch}$", ORANGE, 0.55)
    _box(ax, 6.6, 2.5, 2.4, 1.5, "敏感模拟区", PRIMARY, 0.4)
    _arr(ax, (3.4, 1.5), (6.6, 1.5), color=SECONDARY, rad=-0.22, lw=1.6)
    ax.text(5.0, 0.8, "$V_{sub}=I_{switch}Z_{sub}(f)$", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(5.0, 4.85, "5 mA x 20 Ω = 100 mV", ha="center", fontsize=9, color="#333333")
    ax.set_title("(a) 衬底耦合：共享地基", fontsize=10)

    # (b) 电源耦合
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    _box(ax, 0.2, 3.1, 1.5, 1.1, "VDD\n引脚", GREY, 0.35, fontsize=8.5)
    _box(ax, 2.2, 3.1, 1.7, 1.1, "$R_{PDN}$", PRIMARY, 0.3)
    _box(ax, 4.4, 3.1, 1.7, 1.1, "$L_{PDN}$", PRIMARY, 0.3)
    _box(ax, 6.6, 3.1, 1.6, 1.1, "数字\n负载", ORANGE, 0.5, fontsize=8.5)
    _box(ax, 8.6, 3.1, 1.2, 1.1, "GND", GREY, 0.35, fontsize=8.5)
    for x0, x1 in ((1.7, 2.2), (3.9, 4.4), (6.1, 6.6), (8.2, 8.6)):
        _arr(ax, (x0, 3.65), (x1, 3.65))
    ax.text(5.0, 2.2, r"$\Delta V_{DD}=I_{digital}R_{PDN}+L_{PDN}\frac{dI_{digital}}{dt}$",
            ha="center", fontsize=10, color=SECONDARY)
    ax.text(5.0, 1.15, "50 mA x 20 mΩ = 1 mV\n100 pH x $10^{8}$ A/s = 10 mV",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_title("(b) 电源耦合：送电线路的摩擦与惯性", fontsize=10)

    # (c) 信号线串扰
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.plot([0.5, 9.5], [3.7, 3.7], color=PRIMARY, lw=7, solid_capstyle="butt", alpha=0.75)
    ax.plot([0.5, 9.5], [1.5, 1.5], color=ORANGE, lw=7, solid_capstyle="butt", alpha=0.85)
    ax.text(0.5, 4.05, "敏感模拟走线", fontsize=8.8, color=PRIMARY)
    ax.text(0.5, 0.95, "相邻数字走线", fontsize=8.8, color="#8a5a00")
    ax.plot([5.0, 5.0], [3.4, 2.75], color="#333333", lw=1.2)
    ax.plot([4.55, 5.45], [2.75, 2.75], color="#333333", lw=1.6)
    ax.plot([4.55, 5.45], [2.45, 2.45], color="#333333", lw=1.6)
    ax.plot([5.0, 5.0], [2.45, 1.85], color="#333333", lw=1.2)
    ax.text(5.6, 2.55, "$C_c$", fontsize=9.5, color="#333333")
    ax.text(5.0, 0.2, r"$V_{xtalk}\approx\frac{C_c}{C_c+C_{load}}V_{swing}$", ha="center",
            fontsize=10, color=SECONDARY)
    ax.text(8.95, 2.6, "0.5 fF / 20 fF\nx 1.8 V = 45 mV", ha="center", va="center",
            fontsize=8.2, color="#333333")
    ax.set_title("(c) 信号线串扰：隔空喊话", fontsize=10)

    # (d) 时钟馈通
    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    t = np.linspace(0.4, 4.2, 200)
    clk = np.where(((t - 0.4) % 0.9) < 0.45, 3.95, 3.55)
    ax.plot(t, clk, color=ORANGE, lw=1.6)
    ax.text(0.4, 4.3, "高速时钟走线", fontsize=8.8, color="#8a5a00")
    ax.plot([0.4, 9.6], [1.4, 1.4], color=PRIMARY, lw=2.4, alpha=0.8)
    ax.text(5.6, 1.7, "敏感模拟节点", fontsize=8.8, color=PRIMARY)
    ax.plot([4.4, 4.4], [3.55, 2.85], color="#333333", lw=1.2)
    ax.plot([4.0, 4.8], [2.85, 2.85], color="#333333", lw=1.6)
    ax.plot([4.0, 4.8], [2.55, 2.55], color="#333333", lw=1.6)
    ax.plot([4.4, 4.4], [2.55, 1.4], color="#333333", lw=1.2)
    ax.text(5.0, 2.65, "$C_{par}$", fontsize=9.5, color="#333333")
    ax.text(5.0, 0.55, r"$V_{ft}=\frac{C_{par}}{C_{total}}V_{clock}$", ha="center",
            fontsize=10, color=SECONDARY)
    ax.text(7.9, 3.2, "2 fF / 50 fF\nx 1.2 V = 48 mV", ha="center", fontsize=8.4, color="#333333")
    ax.set_title("(d) 时钟馈通：时钟从电容缝里漏进来", fontsize=10)

    return save(fig, "4.33", "ms-coupling-paths", output_dir)


def _sub_noise_lsb(output_dir: Path | None) -> Path:
    """算一遍：100 mV 衬底噪声折合 410 个 LSB；隔离度每加 20 dB 噪声降 10 倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)

    lsb = 1.0 / 4096 * 1000  # 1 V 满量程、12 位 -> 0.244 mV
    names = ["无隔离\n$Z_{sub}$=20 Ω", "保护环\n$Z_{sub}$=2 Ω", "三环+DNW\n35 dB"]
    v_mv = [100.0, 10.0, 1.8]
    ratio = [v / lsb for v in v_mv]
    x = np.arange(3)
    ax1.bar(x, ratio, color=[SECONDARY, ORANGE, ACCENT], alpha=0.85, edgecolor="#333333",
            lw=0.9, width=0.58)
    ax1.set_yscale("log")
    ax1.axhline(1.0, color=PRIMARY, ls="--", lw=1.2)
    for xi, v, r in zip(x, v_mv, ratio):
        ax1.text(xi, r * 1.3, "%g mV\n约 %d LSB" % (v, round(r)), ha="center", fontsize=8.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=8.5)
    ax1.set_ylim(0.5, 4000)
    ax1.set_ylabel("折合到 ADC 输入的噪声 (LSB，虚线 = 1 LSB)")
    ax1.grid(True, axis="y", which="both", ls="--")
    ax1.set_title("同一噪声源，三种隔离下的后果", fontsize=10)

    a = np.linspace(0, 60, 400)
    ax2.semilogy(a, 410.0 * 10 ** (-a / 20), color=PRIMARY, lw=2.0)
    ax2.axhline(1.0, color=SECONDARY, ls="--", lw=1.2)
    ax2.text(1.0, 1.25, "1 LSB（12 位、1 V 满量程）", fontsize=8.5, color=SECONDARY)
    for db, name, col, off in ((15, "单环 15 dB", ORANGE, (8, 2)), (25, "双环 25 dB", SKY, (8, 2)),
                               (35, "三环+DNW 35 dB", ACCENT, (-10, 14)), (40, "40 dB", PURPLE, (6, -16))):
        v = 410.0 * 10 ** (-db / 20)
        ax2.plot([db], [v], "o", color=col, ms=6)
        ax2.annotate("%s：%d LSB" % (name, round(v)), xy=(db, v), xytext=off, textcoords="offset points",
                     fontsize=8.3, color=col, ha="left")
    a52 = 20 * np.log10(410.0)
    ax2.axvline(a52, color=GREY, ls=":", lw=1.1)
    ax2.text(a52 - 1.5, 60, "压到 1 LSB 需 %.0f dB" % a52, ha="right", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 60)
    ax2.set_ylim(0.5, 800)
    ax2.set_xlabel("隔离度 (dB)")
    ax2.set_ylabel("噪声 (LSB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("隔离度每加 20 dB，噪声降 10 倍", fontsize=10)
    return save(fig, "4.33", "ms-sub-noise-lsb", output_dir)


def _cdr_role(output_dir: Path | None) -> Path:
    """3.1 CDR 在接收机中的位置（替换 ASCII 示意图）+ 恢复时钟在比特中点采样。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=3.3, width_ratios=[1.45, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    _box(ax1, 0.1, 3.3, 1.7, 1.1, "串行输入\n（无时钟线）", ORANGE, 0.5, fontsize=8.5)
    _box(ax1, 2.6, 3.3, 1.6, 1.1, "采样器", PRIMARY, 0.35)
    _box(ax1, 4.9, 3.3, 1.7, 1.1, "数据判决", PRIMARY, 0.35)
    _box(ax1, 7.3, 3.3, 2.3, 1.1, "恢复数据", ACCENT, 0.4)
    _box(ax1, 4.6, 1.0, 2.4, 1.1, "CDR\n时钟数据恢复", SECONDARY, 0.3, fontsize=8.5)
    _arr(ax1, (1.8, 3.85), (2.6, 3.85))
    _arr(ax1, (4.2, 3.85), (4.9, 3.85))
    _arr(ax1, (6.6, 3.85), (7.3, 3.85))
    _arr(ax1, (5.75, 3.3), (5.75, 2.1), color=SECONDARY, ls="--")
    ax1.text(5.85, 2.65, "相位误差", fontsize=8.5, color=SECONDARY)
    ax1.plot([4.6, 3.4], [1.55, 1.55], color=PRIMARY, lw=1.4)
    _arr(ax1, (3.4, 1.55), (3.4, 3.3), color=PRIMARY)
    ax1.text(2.3, 1.65, "恢复时钟", fontsize=8.5, color=PRIMARY)
    _arr(ax1, (7.0, 1.55), (8.5, 1.55), color=PRIMARY)
    ax1.text(8.55, 1.55, "恢复时钟", fontsize=8.5, color=PRIMARY, va="center")
    ax1.text(5.0, 0.35, "数据里没有单独的时钟线：CDR 从数据跳变沿里把时钟抠出来",
             ha="center", fontsize=8.8, color="#333333")
    ax1.set_title("(a) 接收机里的 CDR", fontsize=10)

    ax2.set_xlim(0, 8)
    ax2.set_ylim(-0.15, 2.5)
    bits = "10110010"
    for k, b in enumerate(bits):
        y = 1.7 if b == "1" else 1.0
        ax2.plot([k, k + 1], [y, y], color=PRIMARY, lw=1.8)
        if k and bits[k] != bits[k - 1]:
            ax2.plot([k, k], [1.0, 1.7], color=PRIMARY, lw=1.4)
        ax2.plot([k + 0.44, k + 0.44, k + 0.56, k + 0.56], [0.15, 0.6, 0.6, 0.15],
                 color=SECONDARY, lw=1.4)
        ax2.plot([k + 0.5], [y], "o", color=ACCENT, ms=5)
    ax2.text(0.05, 2.2, "数据 D", fontsize=8.8, color=PRIMARY)
    ax2.text(0.05, 0.62, "恢复时钟", fontsize=8.8, color=SECONDARY)
    ax2.text(7.9, 0.62, "绿点 = 采样点", ha="right", fontsize=8.3, color=ACCENT)
    ax2.set_xlabel("时间（比特周期 $T_{bit}$）")
    ax2.set_yticks([])
    ax2.set_title("(b) 时钟脉冲落在比特中点", fontsize=10)
    return save(fig, "4.33", "ms-cdr-role", output_dir)


def _cdr_loop_block(output_dir: Path | None) -> Path:
    """3.2 CDR 环路框图（替换 ASCII 示意图）：PD -> LF -> VCO -> ÷M 反馈。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.6)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    _box(ax, 1.2, 3.0, 1.7, 1.2, "鉴相器 PD\n比相位", PRIMARY, 0.35, fontsize=8.8)
    _box(ax, 3.7, 3.0, 1.7, 1.2, "环路滤波 LF\n滤高频", PRIMARY, 0.35, fontsize=8.8)
    _box(ax, 6.2, 3.0, 1.8, 1.2, "压控振荡 VCO\n电压变频率", PRIMARY, 0.35, fontsize=8.8)
    _box(ax, 3.9, 0.8, 1.7, 1.1, "分频器 ÷M", ACCENT, 0.35, fontsize=8.8)
    _arr(ax, (0.1, 3.6), (1.2, 3.6))
    ax.text(0.1, 3.9, "输入数据", fontsize=9, color="#333333")
    _arr(ax, (2.9, 3.6), (3.7, 3.6))
    ax.text(3.3, 3.85, "误差", ha="center", fontsize=8.3, color="#333333")
    _arr(ax, (5.4, 3.6), (6.2, 3.6))
    ax.text(5.8, 3.85, "$V_{ctrl}$", ha="center", fontsize=8.3, color="#333333")
    _arr(ax, (8.0, 3.6), (9.2, 3.6))
    ax.text(9.25, 3.6, "恢复时钟", fontsize=9, va="center")
    ax.plot([8.9, 8.9], [3.6, 1.35], color=ACCENT, lw=1.4)
    _arr(ax, (8.9, 1.35), (5.6, 1.35), color=ACCENT)
    ax.plot([3.9, 2.05], [1.35, 1.35], color=ACCENT, lw=1.4)
    _arr(ax, (2.05, 1.35), (2.05, 3.0), color=ACCENT)
    ax.text(6.3, 1.6, "反馈时钟 $f_{clk}/M$", ha="center", fontsize=8.6, color=ACCENT)
    ax.text(5.2, 0.3, r"$H_{OL}(s)=\frac{K_{PD}K_{VCO}}{sM}F(s)$：把数据当参考，把恢复时钟锁到眼图中心",
            ha="center", fontsize=9.5, color=SECONDARY)
    ax.set_title("CDR 就是锁相环：用数据当参考、用反馈把相位差压回零", fontsize=10)
    return save(fig, "4.33", "ms-cdr-loop-block", output_dir)


def _pd_types(output_dir: Path | None) -> Path:
    """3.3 线性与 Bang-Bang 鉴相器：特性曲线、极限环抖动、真值表四种采样情况。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.4, 5.4))
    gs = fig.add_gridspec(2, 4, hspace=0.55, wspace=0.32)

    ax = fig.add_subplot(gs[0, 0:2])
    dphi = np.linspace(-np.pi, np.pi, 800)
    ax.plot(dphi, 0.8 * dphi, color=PRIMARY, lw=1.9)
    ax.step(dphi, np.where(dphi > 0, 1.0, -1.0), where="mid", color=SECONDARY, lw=1.8)
    ax.axvspan(-0.35, 0.35, color=ORANGE, alpha=0.22, lw=0)
    ax.text(0, 1.42, "极限环抖动区", ha="center", fontsize=8.5, color="#8a5a00")
    ax.text(1.15, 0.35, r"线性 PD：$V_{PD}=K_{PD}\Delta\phi$", fontsize=8.5, color=PRIMARY)
    ax.text(-3.05, 1.2, "Bang-Bang PD：只给 +1 / -1", fontsize=8.5, color=SECONDARY)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)
    ax.set_xlim(-np.pi, np.pi)
    ax.set_ylim(-1.6, 1.85)
    ax.set_xticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    ax.set_xticklabels(["-π", "-π/2", "0", "π/2", "π"])
    ax.set_xlabel(r"相位误差 $\Delta\phi$ (rad)")
    ax.set_ylabel("鉴相器输出")
    ax.grid(True, ls="--")
    ax.set_title("(a) 线性 PD 输出连续；Bang-Bang PD 只有台阶", fontsize=10)

    ax = fig.add_subplot(gs[0, 2:4])
    t = np.linspace(0, 10, 1000)
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * t / 2.0))
    ax.plot(t, 0.2 * tri, color=PRIMARY, lw=1.8)
    ax.axhspan(-0.2, 0.2, color=ORANGE, alpha=0.18, lw=0)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.text(5.0, 0.32, "环路永远在正确点两侧来回修正：固有抖动", ha="center", fontsize=8.8, color="#8a5a00")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.55, 0.6)
    ax.set_xlabel("时间（比特周期）")
    ax.set_ylabel(r"相位误差 $\Delta\phi$ (rad)")
    ax.grid(True, ls="--")
    ax.set_title("(b) Bang-Bang 锁定的代价：极限环抖动", fontsize=10)

    case_defs = [
        (0, 1, 1.9, "早期=0，数据=1\n$\\to$ UP（时钟滞后）"),
        (1, 0, 1.9, "早期=1，数据=0\n$\\to$ DOWN（时钟超前）"),
        (1, 0, 2.6, "数据=1，滞后=0\n$\\to$ UP"),
        (0, 1, 2.6, "数据=0，滞后=1\n$\\to$ DOWN"),
    ]
    for i, (b0, b1, te, txt) in enumerate(case_defs):
        ax = fig.add_subplot(gs[1, i])
        ax.plot([0.6, te, te, 3.6], [b0, b0, b1, b1], color=PRIMARY, lw=1.8)
        for x_s, name in ((1.6, "早"), (2.0, "数"), (2.4, "滞")):
            v = b0 if x_s < te else b1
            ax.plot([x_s], [v], "o", color=ACCENT if v else GREY, mfc=ACCENT if v else "white", ms=6)
            ax.text(x_s, -0.32, name, ha="center", fontsize=8.5, color="#333333")
            ax.axvline(x_s, color=GREY, ls=":", lw=0.8)
        ax.set_xlim(0.5, 3.7)
        ax.set_ylim(-0.55, 1.45)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["0", "1"])
        ax.set_xticks([])
        ax.set_title(txt, fontsize=8.6)
    fig.suptitle("Bang-Bang（Alexander）鉴相器：早期/数据/滞后三个采样点，四种跳变情况", fontsize=10.5)
    return save(fig, "4.33", "ms-pd-types", output_dir)


def _cdr_loop_response(output_dir: Path | None) -> Path:
    """3.4 二阶 CDR 环路：zeta 决定峰起、过冲与极点位置。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.9, height=3.4)
    w = np.logspace(-2, 1.3, 800)
    zetas = ((0.5, SECONDARY, "ζ=0.5：峰起"), (0.707, PRIMARY, "ζ=0.707（Butterworth）"),
             (1.5, ACCENT, "ζ=1.5：过阻尼"))
    for z, c, lab in zetas:
        h = 1 / np.sqrt((1 - w**2) ** 2 + (2 * z * w) ** 2)
        ax1.semilogx(w, 20 * np.log10(h), color=c, lw=1.8, label=lab)
    ax1.axhline(-3, color=GREY, ls="--", lw=1.0)
    ax1.axvline(1, color=GREY, ls=":", lw=1.0)
    ax1.text(1.06, -24, "ω = ω_n", fontsize=8.5, color="#555555")
    ax1.set_xlim(0.05, 20)
    ax1.set_ylim(-40, 8)
    _log_ticks(ax1, "x", [0.1, 1, 10], ["0.1", "1", "10"])
    ax1.set_xlabel("频率 ω / ω_n")
    ax1.set_ylabel("|H| (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, fontsize=7.8, loc="lower left")
    ax1.set_title("(a) 闭环幅频：ζ 小则峰起", fontsize=10)

    t = np.linspace(0, 12, 600)
    for z, c, lab in zetas:
        if z < 1:
            wd = np.sqrt(1 - z**2)
            y = 1 - np.exp(-z * t) * (np.cos(wd * t) + z / wd * np.sin(wd * t))
        else:
            s = np.sqrt(z**2 - 1)
            y = 1 - np.exp(-z * t) * (np.cosh(s * t) + z / s * np.sinh(s * t))
        ax2.plot(t, y, color=c, lw=1.8, label=lab)
    ax2.axhline(1, color=GREY, ls="--", lw=0.9)
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 1.45)
    ax2.set_xlabel(r"时间（$1/\omega_n$ 为单位）")
    ax2.set_ylabel("相位阶跃响应")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 阶跃响应：过冲与阻尼的取舍", fontsize=10)

    ax3.axhline(0, color=GREY, lw=0.8)
    ax3.axvline(0, color=GREY, lw=0.8)
    th = np.linspace(0, np.pi, 200)
    ax3.plot(-np.cos(th), np.sin(th), color=GREY, ls="--", lw=1.0)
    for z, c, lab in zetas:
        if z < 1:
            ax3.plot([-z, -z], [np.sqrt(1 - z**2), -np.sqrt(1 - z**2)], "x", color=c, ms=9, mew=2.0)
        else:
            s = np.sqrt(z**2 - 1)
            ax3.plot([-z + s, -z - s], [0, 0], "x", color=c, ms=9, mew=2.0)
    ang = np.radians(45)
    ax3.plot([0, -2.6 * np.cos(ang)], [0, 2.6 * np.sin(ang)], color=PRIMARY, ls=":", lw=1.0)
    ax3.text(-1.85, 1.55, "ζ=0.707 射线", fontsize=8, color=PRIMARY)
    ax3.set_xlim(-3.0, 0.6)
    ax3.set_ylim(-1.7, 1.9)
    ax3.set_aspect("equal")
    ax3.set_xlabel("实轴")
    ax3.set_ylabel("虚轴")
    ax3.grid(True, ls=":")
    ax3.set_title("(c) 闭环极点：ζ 越大越往左", fontsize=10)
    return save(fig, "4.33", "ms-cdr-loop-response", output_dir)


def _jitter_transfer(output_dir: Path | None) -> Path:
    """3.5 抖动传递：低频跟踪、高频滤除；输出谱 = 输入谱过一遍低通。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    r = np.logspace(-2, 1.3, 800)
    for z, c, lab in ((0.5, SECONDARY, "ζ=0.5"), (0.707, PRIMARY, "ζ=0.707"), (1.5, ACCENT, "ζ=1.5")):
        h = 1 / np.sqrt((1 - r**2) ** 2 + (2 * z * r) ** 2)
        ax1.semilogx(r, 20 * np.log10(h), color=c, lw=1.8, label=lab)
    ax1.axvline(1, color=GREY, ls="--", lw=1.1)
    ax1.axvspan(0.05, 1, color=PRIMARY, alpha=0.06, lw=0)
    ax1.text(0.07, -20, "低频抖动：\n被环路跟踪（通过）", fontsize=8.4, color=PRIMARY)
    ax1.text(0.07, -33, "高频抖动：被环路滤除", fontsize=8.4, color=SECONDARY)
    ax1.set_xlim(0.05, 20)
    ax1.set_ylim(-40, 8)
    _log_ticks(ax1, "x", [0.1, 1, 10], ["0.1", "1", "10"])
    ax1.set_xlabel("抖动频率 f / f_BW")
    ax1.set_ylabel("|H(jω)| (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper right")
    ax1.set_title("(a) 抖动传递：一条低通", fontsize=10)

    f = np.logspace(-2, 1.5, 800)
    s_in = 1 / (1 + f / 0.5) + 0.05
    z = 0.707
    h2 = 1 / ((1 - f**2) ** 2 + (2 * z * f) ** 2)
    s_out = s_in * h2
    ax2.loglog(f, s_in, color=GREY, lw=1.8, ls="--", label="输入抖动谱 $S_{jitter}(f)$")
    ax2.loglog(f, s_out, color=PRIMARY, lw=2.0, label="输出谱 $|H|^2 S_{jitter}$")
    ax2.fill_between(f, 1e-5, s_out, color=PRIMARY, alpha=0.15, lw=0)
    ax2.axvline(1, color=GREY, ls="--", lw=1.0)
    ax2.text(2.2, 4e-4, "阴影面积\n= $\\sigma_{out}^2$", fontsize=8.4, color=PRIMARY)
    ax2.set_xlim(0.05, 20)
    ax2.set_ylim(1e-4, 5)
    _log_ticks(ax2, "x", [0.1, 1, 10], ["0.1", "1", "10"])
    _log_ticks(ax2, "y", [1e-4, 1e-3, 1e-2, 1e-1, 1],
               ["$10^{-4}$", "$10^{-3}$", "$10^{-2}$", "$10^{-1}$", "1"])
    ax2.set_xlabel("频率 f / f_BW")
    ax2.set_ylabel("抖动功率谱密度（归一化）")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower left")
    ax2.set_title("(b) 输出抖动 = 输入谱过低通后的面积", fontsize=10)
    return save(fig, "4.33", "ms-jitter-transfer", output_dir)


def _ldo_schematic(output_dir: Path | None) -> Path:
    """4.1 LDO 原理图（替换 ASCII 示意图）+ 负载阶跃时环路的调整过程。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.6, width_ratios=[1.15, 1.0])

    def build(d):
        mp = d.add(elm.PFet().at((2.0, 5.0)).up().reverse())
        d += elm.Dot(open=True).at((0.3, 5.0)).label("$V_{IN}$", loc="left")
        d += elm.Line().at((0.3, 5.0)).to((2.0, 5.0))
        d += elm.Line().at(mp.absanchors["drain"]).to((7.2, 5.0))
        d += elm.Dot(open=True).at((7.2, 5.0)).label("$V_{OUT}$", loc="right")
        d += elm.Line().at((6.6, 5.0)).down().to((6.6, 4.3))
        d += elm.Resistor().at((6.6, 4.3)).down().length(1.0).label("$R_1$", loc="bottom")
        d += elm.Dot().at((6.6, 3.3))
        d += elm.Resistor().at((6.6, 3.3)).down().length(1.0).label("$R_2$", loc="bottom")
        d += elm.Ground().at((6.6, 2.3))
        op = d.add(elm.Opamp().at((2.6, 2.0)).right())
        in1, in2, out = op.absanchors["in1"], op.absanchors["in2"], op.absanchors["out"]
        d += elm.Dot(open=True).at((0.3, in1[1])).label("$V_{REF}$", loc="left")
        d += elm.Line().at((0.3, in1[1])).to(in1)
        d += elm.Line().at((6.6, 3.3)).to((7.8, 3.3))
        d += elm.Line().at((7.8, 3.3)).down().to((7.8, in2[1]))
        d += elm.Line().at((7.8, in2[1])).to(in2)
        d += elm.Line().at(out).to((4.9, out[1]))
        d += elm.Line().at((4.9, out[1])).up().to((4.9, 4.2))
        d += elm.Line().at((4.9, 4.2)).left().to((2.75, 4.2))
        d += elm.Line().at((2.75, 4.2)).down().to(mp.absanchors["gate"])

    circuit(ax1, build, fontsize=9)
    ax1.set_xlim(-0.1, 9.4)
    ax1.set_ylim(0.2, 6.4)
    ax1.text(2.1, 5.55, "$M_p$（PMOS 调整管）", fontsize=8.6, ha="center", color="#333333")
    ax1.text(6.45, 3.3, "$V_{FB}$", fontsize=8.6, ha="right", va="center", color=PRIMARY)
    ax1.text(0.85, 3.15, "误差放大器 EA", fontsize=8.6, ha="left", color=PRIMARY)
    ax1.text(4.6, 0.55, r"$V_{OUT}=V_{REF}\left(1+\frac{R_1}{R_2}\right)$", fontsize=10.5, ha="center",
             color=SECONDARY)
    ax1.set_title("(a) LDO：分压比定输出，环路增益定精度", fontsize=9.8)

    t = np.linspace(0, 10, 900)
    iload = np.where(t < 4, 10.0, 100.0)
    vout = 1.2 - np.where(t >= 4, 0.06 * np.exp(-(t - 4) / 0.45), 0.0)
    ax2.plot(t, iload, color=ORANGE, lw=1.8, label="负载电流 $I_{load}$ (mA)")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 130)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("负载电流 (mA)", color=ORANGE)
    ax2.tick_params(axis="y", colors=ORANGE)
    ax2.grid(True, ls="--")
    ax2b = ax2.twinx()
    ax2b.plot(t, vout, color=PRIMARY, lw=2.0, label="输出电压 $V_{OUT}$ (V)")
    ax2b.set_ylim(1.1, 1.25)
    ax2b.set_ylabel("$V_{OUT}$ (V)", color=PRIMARY)
    ax2b.tick_params(axis="y", colors=PRIMARY)
    ax2b.annotate("负载 10 mA $\\to$ 100 mA\n$V_{OUT}$ 掉 60 mV", xy=(4.05, 1.14), xytext=(0.4, 1.115),
                  fontsize=8.4, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2b.annotate("EA 拉低栅极、Mp 导通增强\n约 1 μs 后拉回 1.2 V", xy=(5.6, 1.2), xytext=(5.2, 1.115),
                  fontsize=8.4, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.set_title("(b) 负载阶跃：环路把输出拉回基准", fontsize=9.8)
    return save(fig, "4.33", "ms-ldo-schematic", output_dir)


def _buck_control_modes(output_dir: Path | None) -> Path:
    """5.2 三种控制方式：电压模式、电流模式、恒定导通时间（COT）的波形对比。"""
    fig, axes = panel_grid(3, width=4.2, height=3.5)
    t = np.linspace(0, 3, 3000)
    T = 1.0
    phase = t % T

    # (a) 电压模式
    ax = axes[0]
    ramp = 0.25 + 0.85 * phase / T
    vc = 0.72
    ax.plot(t, ramp, color=GREY, lw=1.4, label="锯齿 $V_{ramp}$")
    ax.axhline(vc, color=SECONDARY, lw=1.6, label="误差电压 $V_c$")
    ax.plot(t, 0.12 + 0.42 * np.where(ramp < vc, 1.0, 0.0), color=PRIMARY, lw=1.5,
            label="PWM：斜坡低于 $V_c$ 时导通")
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.1, 1.75)
    ax.set_yticks([])
    ax.set_xlabel("时间（开关周期）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.2, loc="upper left", ncol=1)
    ax.set_title("(a) 电压模式：$V_c$ 与锯齿比出占空比", fontsize=9.6)

    # (b) 电流模式
    ax = axes[1]
    il = np.where(phase < 0.5, 0.3 + 0.8 * phase, 0.7 - 0.8 * (phase - 0.5))
    ax.plot(t, il, color=PRIMARY, lw=1.6, label="电感电流 $i_L$")
    ax.plot(t, 0.62 + 0.2 * phase, color=GREY, ls="--", lw=1.1, label="补偿斜坡")
    ax.axhline(0.95, color=SECONDARY, lw=1.5, label="峰值阈值 $V_c$")
    ax.plot(t, 0.1 + 0.3 * np.where(phase < 0.5, 1.0, 0.0), color=ORANGE, lw=1.4,
            label="开关管驱动")
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.05, 1.95)
    ax.set_yticks([])
    ax.set_xlabel("时间（开关周期）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.2, loc="upper left", ncol=2)
    ax.set_title("(b) 电流模式：$i_L$ 撞到 $V_c$ 就关断", fontsize=9.6)

    # (c) COT
    ax = axes[2]
    vout = 1.2 + 0.004 * (phase - 0.5)
    ax.plot(t, vout * 100 - 120, color=PRIMARY, lw=1.6, label="$V_{OUT}$ 纹波")
    ax.axhline(-0.15, color=SECONDARY, ls="--", lw=1.3, label="下限阈值")
    ax.axhline(0.15, color=GREY, ls=":", lw=1.1)
    ax.plot(t, 0.9 + 0.35 * np.where(phase < 0.35, 1.0, 0.0), color=ORANGE, lw=1.4,
            label="固定导通时间脉冲")
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.6, 1.95)
    ax.set_yticks([])
    ax.set_xlabel("时间（开关周期）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.2, loc="upper left", ncol=2)
    ax.set_title("(c) COT：跌破阈值就发固定宽度脉冲", fontsize=9.6)
    return save(fig, "4.33", "ms-buck-control-modes", output_dir)


def _dnw_guard_ring(output_dir: Path | None) -> Path:
    """6.1 深 N 阱 + 三重保护环剖面（替换 ASCII 示意图）+ 隔离度随频率退化。"""
    fig, (ax1, ax2) = panel_grid(2, width=6.4, height=3.9, width_ratios=[1.55, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.2, 0.7, 9.6, 4.5, facecolor="#F2F2F2", edgecolor="#666666", lw=1.1))
    ax1.text(0.4, 4.9, "P 型衬底", fontsize=8.6, color="#555555")
    _box(ax1, 0.6, 3.0, 1.8, 1.6, "数字开关区\n$I_{switch}$", ORANGE, 0.55, fontsize=8.4)
    rings = [(2.85, "P+\nGND", PURPLE), (3.75, "N+\nVDD", SKY), (4.65, "P+\nGND", PURPLE)]
    for xr, lab, col in rings:
        ax1.add_patch(plt_rect(xr, 3.0, 0.45, 1.75, facecolor=col, edgecolor="#333333", lw=0.9, alpha=0.85))
        ax1.text(xr + 0.22, 2.85, lab, ha="center", va="top", fontsize=7.2, color="#333333")
    ax1.add_patch(plt_rect(6.3, 1.5, 3.3, 0.55, facecolor=GREEN, edgecolor="#333333", lw=1.0, alpha=0.45))
    ax1.add_patch(plt_rect(6.3, 2.05, 0.4, 2.55, facecolor=GREEN, edgecolor="#333333", lw=1.0, alpha=0.45))
    ax1.add_patch(plt_rect(9.2, 2.05, 0.4, 2.55, facecolor=GREEN, edgecolor="#333333", lw=1.0, alpha=0.45))
    ax1.text(7.95, 1.77, "深 N 阱 DNW（接 VDD，反偏）", ha="center", fontsize=8.0, color="#1B6B4A")
    _box(ax1, 6.9, 3.0, 2.1, 1.6, "敏感模拟区\n（隔离 P 阱）", PRIMARY, 0.4, fontsize=8.2)
    _arr(ax1, (1.5, 3.0), (1.9, 1.6), color=SECONDARY, rad=0.3, lw=1.6)
    _arr(ax1, (2.3, 1.5), (2.95, 2.6), color=SECONDARY, rad=-0.3, lw=1.6)
    ax1.text(1.1, 1.3, "噪声电流", fontsize=8.0, color=SECONDARY)
    _arr(ax1, (3.0, 1.05), (6.0, 1.55), color=SECONDARY, lw=1.5, rad=-0.05)
    ax1.plot([6.15], [1.58], "x", color=SECONDARY, ms=9, mew=2.2)
    ax1.text(4.3, 0.8, "反偏 PN 结把漏过去的电流挡在阱外", fontsize=8.0, color=SECONDARY)
    ax1.text(0.35, 5.65, "保护环：单环 10~20 dB、双环 20~30 dB、三环+DNW 30~40 dB", fontsize=8.5, color="#333333")
    ax1.set_title("(a) 深 N 阱 + 三重保护环剖面", fontsize=10)

    f = np.logspace(3, 10, 400)
    att = 10 + 25 / (1 + (f / 5e8) ** 1.2)
    ax2.semilogx(f, att, color=PRIMARY, lw=2.0)
    ax2.axhline(30, color=GREY, ls="--", lw=1.0)
    ax2.text(1.5e3, 30.9, "30 dB", fontsize=8.2, color="#555555")
    ax2.axvspan(1e9, 1e10, color=SECONDARY, alpha=0.08, lw=0)
    ax2.text(1.3e9, 30, "GHz 以上：\n结电容旁路，\n隔离变差", fontsize=8.0, color=SECONDARY)
    ax2.set_xlim(1e3, 1e10)
    ax2.set_ylim(0, 42)
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("深 N 阱隔离度 (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 有效频段：几 GHz 以内", fontsize=10)
    return save(fig, "4.33", "ms-dnw-guard-ring", output_dir)


def _supply_pins(output_dir: Path | None) -> Path:
    """6.2.1 独立电源引脚（替换 ASCII 示意图）：AVDD/AGND 与 DVDD/DGND 分开、单点连接。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.2)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(-0.4, 6.3)
    ax.axis("off")
    ax.add_patch(plt_rect(0.3, 2.2, 9.8, 3.6, facecolor="#FAFAFA", edgecolor="#333333", lw=1.3))
    ax.text(0.5, 5.45, "芯片封装（俯视）", fontsize=9, color="#333333")
    _box(ax, 0.7, 2.7, 3.9, 2.4, "模拟区域\n运放 / ADC / PLL / LDO", PRIMARY, 0.28, fontsize=8.8)
    _box(ax, 5.6, 2.7, 4.2, 2.4, "数字区域\n标准单元 / 存储器 / 接口", SKY, 0.35, fontsize=8.8)
    for xp, name, col in ((1.0, "AVDD", PRIMARY), (2.6, "AGND", PRIMARY), (6.4, "DVDD", SKY), (8.0, "DGND", SKY)):
        ax.add_patch(plt_rect(xp, 2.3, 0.6, 0.35, facecolor=col, edgecolor="#333333", lw=0.9, alpha=0.9))
        ax.plot([xp + 0.3, xp + 0.3], [2.3, 1.55], color="#333333", lw=1.6)
        ax.text(xp + 0.3, 1.3, name, ha="center", fontsize=8.8, color="#333333")
    ax.annotate("", xy=(6.4, 2.95), xytext=(3.2, 2.95),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.3))
    ax.text(4.8, 3.1, "不相邻", ha="center", fontsize=8.2, color=SECONDARY)
    ax.add_patch(plt_rect(0.3, 0.15, 4.2, 0.75, facecolor=PRIMARY, edgecolor="#333333", lw=1.0, alpha=0.3))
    ax.text(2.4, 0.52, "模拟电源平面 AVDD / AGND", ha="center", fontsize=8.4)
    ax.add_patch(plt_rect(5.6, 0.15, 4.5, 0.75, facecolor=SKY, edgecolor="#333333", lw=1.0, alpha=0.3))
    ax.text(7.85, 0.52, "数字电源平面 DVDD / DGND", ha="center", fontsize=8.4)
    ax.plot([4.5, 5.6], [0.52, 0.52], color=SECONDARY, lw=2.2)
    ax.plot([5.05], [0.52], "*", color=SECONDARY, ms=13)
    ax.text(5.05, -0.25, "单点连接", ha="center", fontsize=8.4, color=SECONDARY)
    ax.set_title("两路独立供电、地在一点汇合：噪声不会沿地线绕回来", fontsize=10)
    return save(fig, "4.33", "ms-supply-pins", output_dir)


def _decap_impedance(output_dir: Path | None) -> Path:
    """6.2.3 四级去耦电容的阻抗与自谐振，叠加后的 PDN 阻抗与目标阻抗。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    caps = [
        ("片外大容量 10 μF", 10e-6, 0.5e-9, 5e-3, ORANGE),
        ("片外小容量 50 nF", 50e-9, 0.5e-9, 20e-3, PRIMARY),
        ("片上去耦 100 pF", 100e-12, 0.5e-9, 0.1, GREEN),
        ("分布式 5 pF", 5e-12, 0.05e-9, 0.1, SECONDARY),
    ]

    def fmt_hz(hz):
        if hz >= 1e9:
            return "%.1f GHz" % (hz / 1e9)
        if hz >= 1e6:
            return "%.0f MHz" % (hz / 1e6)
        return "%.0f kHz" % (hz / 1e3)

    f = np.logspace(3, 10.2, 900)
    zs = []
    for name, c, l, r, col in caps:
        z = r + 1j * (2 * np.pi * f * l - 1 / (2 * np.pi * f * c))
        zs.append(z)
        fres = 1 / (2 * np.pi * np.sqrt(l * c))
        ax1.loglog(f, np.abs(z), color=col, lw=1.8, label="%s（$f_{res}$ %s）" % (name, fmt_hz(fres)))
    ax1.set_xlim(1e3, 1e10)
    ax1.set_ylim(1e-3, 1e6)
    _log_ticks(ax1, "y", [1e-3, 1e-1, 1e1, 1e3, 1e5],
               ["$10^{-3}$", "$10^{-1}$", "$10^{1}$", "$10^{3}$", "$10^{5}$"])
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("|Z| (Ω)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=0.9,
               fontsize=7.2, loc="lower left")
    ax1.set_title("(a) 每级电容：自谐振处最低，两边都变高", fontsize=10)

    ztot = 1 / np.sum([1 / z for z in zs], axis=0)
    ax2.loglog(f, np.abs(ztot), color=PRIMARY, lw=2.2)
    ax2.axhline(1.0, color=SECONDARY, ls="--", lw=1.3)
    ax2.text(1.3e3, 1.3, "目标阻抗 1 Ω", fontsize=8.0, color=SECONDARY)
    ax2.axvspan(1.3e9, 1e10, color=SECONDARY, alpha=0.08, lw=0)
    ax2.text(1.5e8, 0.002, "1.3 GHz 以上超目标：\n靠分布式去耦与\n低感电源网格兜底", fontsize=8.0, color=SECONDARY)
    ax2.text(1.6e3, 0.002, "2 MHz~1 GHz：\n四级电容接力，\n阻抗压在 1 Ω 以内", fontsize=8.0, color=PRIMARY)
    ax2.set_xlim(1e3, 1e10)
    ax2.set_ylim(1e-3, 1e4)
    _log_ticks(ax2, "y", [1e-3, 1e-1, 1e1, 1e3],
               ["$10^{-3}$", "$10^{-1}$", "$10^{1}$", "$10^{3}$"])
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("PDN 阻抗 (Ω)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 并联后：中频段平坦，高频重新抬头", fontsize=10)
    return save(fig, "4.33", "ms-decap-impedance", output_dir)


def _chip_floorplan(output_dir: Path | None) -> Path:
    """7.1 芯片顶层布局（替换 ASCII 示意图）：模拟区、数字区与中间隔离带。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.add_patch(plt_rect(0.2, 0.2, 9.6, 6.0, facecolor="#FAFAFA", edgecolor="#333333", lw=1.4))
    ax.text(0.45, 5.95, "芯片顶层布局（俯视）", fontsize=9, color="#333333")
    _box(ax, 0.6, 2.3, 3.9, 3.2, "模拟区域\n\n运放\nADC / DAC\nPLL\nLDO", PRIMARY, 0.22, fontsize=9)
    _box(ax, 5.6, 2.3, 3.9, 3.2, "数字区域\n\n标准单元\n存储器\nI/O 逻辑", SKY, 0.32, fontsize=9)
    _box(ax, 0.6, 0.6, 8.9, 1.2, "I/O 和 PAD 区域", GREY, 0.25, fontsize=9)
    ax.add_patch(plt_rect(4.5, 2.3, 1.1, 3.2, facecolor=ORANGE, edgecolor="#333333", lw=0.9,
                          alpha=0.35, hatch="///"))
    ax.annotate("", xy=(5.6, 4.1), xytext=(4.5, 4.1), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.3))
    ax.text(5.05, 4.3, "≥ 50 μm", ha="center", fontsize=8.6, color=SECONDARY)
    ax.text(5.05, 2.9, "隔离带\n保护环\n衬底接触", ha="center", fontsize=8.2, color="#333333")
    ax.plot([5.9, 5.9, 1.3], [5.3, 5.65, 5.65], color=SECONDARY, lw=1.6, ls="--")
    ax.plot([3.5], [5.65], "x", color=SECONDARY, ms=11, mew=2.4)
    ax.text(2.0, 5.2, "数字走线不得跨越模拟区上方", fontsize=8.4, color=SECONDARY)
    ax.text(0.6, 1.98, "模拟区：独立阱、独立电源域", fontsize=8.4, color=PRIMARY)
    ax.text(5.6, 1.98, "数字区：标准单元不侵入模拟区", fontsize=8.4, color="#333333")
    ax.set_title("先把地划分干净再谈降噪：模拟/数字分区 + 隔离带", fontsize=10)
    return save(fig, "4.33", "ms-chip-floorplan", output_dir)


def _metal_stack(output_dir: Path | None) -> Path:
    """7.3 六层金属剖面：M1~M2 信号、M3 AGND 完整、M4 AVDD、M5 DGND、M6 DVDD。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    layers = [
        ("M6", "DVDD", 5.6, GREEN, [(5.5, 9.4)]),
        ("M5", "DGND", 4.7, PURPLE, [(5.5, 9.4)]),
        ("M4", "AVDD", 3.8, ORANGE, [(0.7, 4.9)]),
        ("M3", "AGND", 2.9, PRIMARY, [(0.7, 9.4)]),
        ("M2", "信号", 2.0, SKY, [(0.7, 4.7), (5.6, 9.4)]),
        ("M1", "信号", 1.1, SKY, [(0.7, 4.7), (5.6, 9.4)]),
    ]
    for name, use, y, col, spans in layers:
        for x0, x1 in spans:
            ax.add_patch(plt_rect(x0, y, x1 - x0, 0.42, facecolor=col, edgecolor="#333333",
                                  lw=0.9, alpha=0.55))
        ax.text(0.55, y + 0.21, "%s\n%s" % (name, use), ha="right", va="center", fontsize=8.2)
    for x in (1.4, 3.6, 7.0, 8.6):
        ax.plot([x, x], [1.52, 2.0], color="#333333", lw=1.3)
        ax.plot([x], [1.52], "o", color="#333333", ms=3.5)
    ax.text(1.4, 0.62, "通孔", fontsize=8.2, color="#333333")
    ax.axvline(5.2, color=GREY, ls="--", lw=1.0, ymin=0.05, ymax=0.95)
    ax.text(2.8, 6.65, "模拟区", ha="center", fontsize=9, color=PRIMARY)
    ax.text(7.4, 6.65, "数字区", ha="center", fontsize=9, color="#333333")
    ax.annotate("M3 模拟地：整片完整，\n不被数字走线打断", xy=(2.6, 3.1), xytext=(0.9, 5.9),
                fontsize=8.4, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax.annotate("M4 只在模拟区上方", xy=(4.0, 4.0), xytext=(1.1, 4.35),
                fontsize=8.2, color="#8a5a00", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax.annotate("M1~M2 两区各自布线", xy=(8.0, 2.2), xytext=(6.1, 3.5),
                fontsize=8.2, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=SKY, lw=1.0))
    ax.set_title("六层金属：地/电源各占一层，模拟地完整不断", fontsize=10)
    return save(fig, "4.33", "ms-metal-stack", output_dir)


def _clock_shield(output_dir: Path | None) -> Path:
    """6.3 时钟隔离：时钟线旁加接地屏蔽线，把电场引到地。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.2)

    def draw(ax, shielded):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.4)
        ax.axis("off")
        ax.plot([0.5, 9.5], [4.1, 4.1], color=PRIMARY, lw=6, solid_capstyle="butt", alpha=0.8)
        ax.text(0.5, 4.45, "敏感模拟线", fontsize=8.6, color=PRIMARY)
        ax.plot([0.5, 9.5], [1.2, 1.2], color=ORANGE, lw=6, solid_capstyle="butt", alpha=0.85)
        ax.text(0.5, 0.55, "时钟线", fontsize=8.6, color="#8a5a00")
        if shielded:
            for y in (2.2, 2.9):
                ax.plot([0.5, 9.5], [y, y], color=GREEN, lw=4, solid_capstyle="butt", alpha=0.85)
                for x in np.arange(1.0, 9.5, 1.2):
                    ax.plot([x], [y], "o", color="#1B6B4A", ms=4)
            ax.text(0.5, 3.25, "GND 屏蔽线（通孔间距 < 10 μm）", fontsize=8.2, color="#1B6B4A")
            ax.annotate("", xy=(5.0, 2.05), xytext=(5.0, 1.5),
                        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
            ax.text(5.2, 1.65, "电场被屏蔽线引到地", fontsize=8.2, color="#1B6B4A")
            ax.set_title("(b) 加 GND 屏蔽：串扰降 20~40 dB", fontsize=9.8)
        else:
            for x in (2.5, 5.0, 7.5):
                ax.annotate("", xy=(x + 0.6, 3.8), xytext=(x, 1.5),
                            arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3,
                                            connectionstyle="arc3,rad=-0.25"))
            ax.text(3.2, 2.6, "$C_c$ 直接耦合", fontsize=8.6, color=SECONDARY)
            ax.set_title("(a) 只有间距：时钟直接耦合到模拟线", fontsize=9.8)

    draw(ax1, False)
    draw(ax2, True)
    return save(fig, "4.33", "ms-clock-shield", output_dir)


def _substrate_tap(output_dir: Path | None) -> Path:
    """6.4 衬底接触：R_sub = rho t / A，接触面积越大电阻越低。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.3, 0.9, 9.4, 3.7, facecolor="#F2F2F2", edgecolor="#666666", lw=1.0))
    ax1.text(0.5, 4.25, "P 型衬底", fontsize=8.6, color="#555555")
    _box(ax1, 1.0, 2.4, 2.4, 1.4, "器件 / 噪声源", ORANGE, 0.5, fontsize=8.4)
    ax1.add_patch(plt_rect(6.8, 3.6, 1.8, 0.7, facecolor=PURPLE, edgecolor="#333333", lw=1.0, alpha=0.85))
    ax1.text(7.7, 3.95, "P+ 接触", ha="center", va="center", fontsize=8.2)
    _arr(ax1, (3.5, 2.7), (6.7, 3.6), color=SECONDARY, rad=-0.15, lw=1.6)
    ax1.text(4.7, 2.55, "噪声电流", fontsize=8.2, color=SECONDARY)
    ax1.annotate("", xy=(8.95, 3.6), xytext=(8.95, 4.3),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax1.text(9.05, 3.95, "$t_{contact}$", fontsize=8.6, color=PRIMARY, va="center")
    ax1.text(7.7, 3.25, "$A_{contact}$：接触面积", ha="center", fontsize=8.2, color="#333333")
    ax1.text(5.0, 0.35, r"$R_{sub}=\frac{\rho_{sub}\,t_{contact}}{A_{contact}}$",
             ha="center", fontsize=10.5, color=SECONDARY)
    ax1.set_title("(a) 衬底接触：越粗越短，电阻越小", fontsize=9.8)

    rho, t = 0.1, 0.3e-6
    a = np.logspace(np.log10(0.5e-6), np.log10(5e-6), 300)
    ax2.loglog(a * 1e6, rho * t / a**2, color=PRIMARY, lw=2.0)
    for av, txt, off in ((1.0, "1 μm：30 kΩ", (8, 8)), (2.0, "2 μm：7.5 kΩ", (12, -24))):
        rv = rho * t / (av * 1e-6) ** 2
        ax2.plot([av], [rv], "o", color=ORANGE, ms=6)
        ax2.annotate(txt, xy=(av, rv), xytext=off, textcoords="offset points", fontsize=8.2, color=ORANGE)
    ax2.text(0.52, 1.1e3, "按 $\\rho_{sub}$=0.1 Ω·m、$t$=0.3 μm 估算\n（重掺杂接触区实际更低）", fontsize=7.8, color="#555555")
    ax2.set_xlabel("接触边长 a (μm)")
    ax2.set_ylabel("接触电阻 $R_{sub}$ (Ω)")
    _log_ticks(ax2, "x", [0.5, 1, 2, 5], ["0.5", "1", "2", "5"])
    _log_ticks(ax2, "y", [1e3, 1e4, 1e5], ["$10^{3}$", "$10^{4}$", "$10^{5}$"])
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 边长翻倍，面积 4 倍，电阻降到 1/4", fontsize=9.8)
    return save(fig, "4.33", "ms-substrate-tap", output_dir)


def _common_centroid(output_dir: Path | None) -> Path:
    """7.5 匹配设计：并排摆放受线性梯度影响，共质心 + Dummy 抵消梯度。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    def cell(ax, x, y, name, col):
        ax.add_patch(plt_rect(x, y, 0.9, 0.9, facecolor=col, edgecolor="#333333", lw=1.0, alpha=0.7))
        ax.text(x + 0.45, y + 0.45, name, ha="center", va="center", fontsize=10)

    ax1.set_xlim(-0.3, 4.5)
    ax1.set_ylim(-0.4, 5.0)
    ax1.axis("off")
    for i in range(2):
        cell(ax1, 0.4 + i * 1.0, 2.6, "A", PRIMARY)
        cell(ax1, 2.4 + i * 1.0, 2.6, "B", SECONDARY)
    ax1.annotate("", xy=(4.2, 3.9), xytext=(0.2, 3.9),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax1.text(2.2, 4.05, "工艺/温度梯度", ha="center", fontsize=8.4, color=ORANGE)
    ax1.text(1.15, 2.25, "A 均值 1.005", ha="center", fontsize=8.2, color=PRIMARY)
    ax1.text(3.15, 2.25, "B 均值 1.025", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(2.1, 1.3, "失配 2%", ha="center", fontsize=9.2, color=SECONDARY)
    ax1.set_title("(a) 并排摆放：梯度让 A、B 落在不同位置", fontsize=9.8)

    ax2.set_xlim(-0.4, 4.5)
    ax2.set_ylim(-0.5, 5.5)
    ax2.axis("off")
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3):
                ax2.add_patch(plt_rect(0.3 + i * 0.95, 1.5 + j * 0.95, 0.85, 0.85,
                                       facecolor=GREY, edgecolor="#333333", lw=0.7, alpha=0.35))
    names = [["A", "B"], ["B", "A"]]
    cols = [[PRIMARY, SECONDARY], [SECONDARY, PRIMARY]]
    for i in range(2):
        for j in range(2):
            cell(ax2, 1.25 + i * 0.95, 2.45 + j * 0.95, names[i][j], cols[i][j])
    ax2.text(2.15, 1.05, "外圈 Dummy：抵消刻蚀负载效应", ha="center", fontsize=8.0, color="#555555")
    ax2.text(2.15, 0.3, "A、B 质心重合 $\\to$ 失配 0", ha="center", fontsize=8.6, color=GREEN)
    ax2.set_title("(b) 共质心 ABBA + Dummy：梯度抵消", fontsize=9.8)
    return save(fig, "4.33", "ms-common-centroid", output_dir)


def _ams_timeline(output_dir: Path | None) -> Path:
    """8.1 混合信号仿真：模拟连续推进与数字事件在同一时间轴上，只在接口处交换。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.0)
    rows = [
        {"name": "模拟 $V_{out}$", "kind": "analog", "t0": 0, "t1": 8,
         "fn": lambda x: np.sin(2 * np.pi * x / 4.0), "ylim": (-1, 1), "color": PRIMARY},
        {"name": "ADC 码", "kind": "bits", "t0": 0, "dt": 1, "seq": "00110110"},
        {"name": "数字事件", "kind": "levels",
         "levels": [(0, 2, 0), (2, 2.12, 1), (2.12, 4, 0), (4, 4.12, 1), (4.12, 6, 0), (6, 6.12, 1),
                    (6.12, 7, 0), (7, 7.12, 1), (7.12, 8, 0)],
         "color": ORANGE},
    ]
    timing(ax, rows, t_max=8,
           marks=[(2.0, "接口：电压 $\\to$ 逻辑"), (6.0, "接口：逻辑 $\\to$ 电压")],
           phases=[(0, 4, "模拟：连续时间推进"), (4, 8, "数字：离散事件驱动")],
           lane_h=1.0, level=0.32)
    ax.set_xlabel("时间 (μs)")
    ax.set_title("同一时间轴：模拟只在接口处把电压交给数字，数字再把逻辑值交回模拟", fontsize=10)
    return save(fig, "4.33", "ms-ams-timeline", output_dir)


def _behavioral_model(output_dir: Path | None) -> Path:
    """8.2 行为级建模：建模层次的速度-精度权衡 + Verilog-AMS LDO 模型的分段输出。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    levels = ["理想模型", "行为级", "宏模型", "晶体管级"]
    speed = [10000, 3000, 30, 1]
    labels = ["> 10000x", "1000~10000x", "10~100x", "1x（基准）"]
    cols = [ACCENT, GREEN, ORANGE, PRIMARY]
    y = np.arange(4)
    ax1.barh(y, speed, color=cols, alpha=0.85, edgecolor="#333333", lw=0.9)
    ax1.set_xscale("log")
    ax1.set_yticks(y)
    ax1.set_yticklabels(levels, fontsize=9)
    for yi, v, txt in zip(y, speed, labels):
        ax1.text(v * 1.3, yi, txt, va="center", fontsize=8.2)
    ax1.set_xlim(0.8, 3e5)
    ax1.set_ylim(-1.1, 3.6)
    ax1.set_xlabel("仿真速度（相对晶体管级，对数刻度）")
    ax1.grid(True, axis="x", which="both", ls="--")
    ax1.text(1.0, -0.85, "精度：高 $\\to$ 低", fontsize=8.4, color="#555555")
    ax1.set_title("(a) 越抽象越快，但精度下降", fontsize=10)

    avdd = np.linspace(1.19, 1.21, 800)
    vout = np.clip(1000 * (avdd - 1.2), 0.0, 5.0)
    ax2.plot(avdd, vout, color=PRIMARY, lw=2.2)
    ax2.axvline(1.2, color=GREY, ls=":", lw=1.0)
    ax2.axhline(5.0, color=ORANGE, ls="--", lw=1.2)
    ax2.text(1.1903, 5.35, "限流平台 = ilimit x rdo = 0.5 A x 10 Ω = 5 V", fontsize=7.8, color="#8a5a00")
    ax2.text(1.2056, 2.2, "斜率 gain = 1000", fontsize=8.2, color=PRIMARY)
    ax2.text(1.1903, 0.55, "en <= 0.5 时输出 0", fontsize=8.0, color="#555555")
    ax2.set_xlim(1.19, 1.21)
    ax2.set_ylim(-0.4, 6.9)
    ax2.set_xlabel("$V_{avdd}$ (V)")
    ax2.set_ylabel("$V_{out}$ (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 代码里的 $\\min(gain(V_{avdd}-v_{ref}),\\ i_{limit}r_{do})$", fontsize=9.4)
    return save(fig, "4.33", "ms-behavioral-model", output_dir)


def _bist_loopback(output_dir: Path | None) -> Path:
    """8.3 混合信号 DFT：片上 BIST 激励、环回路径与数字辅助校准。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.8)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    _box(ax, 0.2, 3.6, 1.9, 1.2, "片上激励\n斜坡 / 正弦", ORANGE, 0.45, fontsize=8.6)
    _box(ax, 2.7, 3.6, 1.5, 1.2, "DAC", PRIMARY, 0.3)
    _box(ax, 4.9, 3.6, 1.7, 1.2, "待测 ADC", PRIMARY, 0.3)
    _box(ax, 7.2, 3.6, 1.6, 1.2, "数字分析\n直方图 / FFT", ACCENT, 0.35, fontsize=8.4)
    _box(ax, 8.95, 3.6, 0.95, 1.2, "判定", GREY, 0.3, fontsize=8.6)
    for x0, x1 in ((2.1, 2.7), (4.2, 4.9), (6.6, 7.2), (8.8, 8.95)):
        _arr(ax, (x0, 4.2), (x1, 4.2))
    ax.plot([3.45, 3.45], [3.6, 2.45], color=SECONDARY, lw=1.5, ls="--")
    ax.plot([3.45, 6.2], [2.45, 2.45], color=SECONDARY, lw=1.5, ls="--")
    _arr(ax, (6.2, 2.45), (6.2, 3.6), color=SECONDARY, ls="--")
    ax.text(4.0, 2.65, "环回（Loopback）：模拟输出直接回到输入，不靠外部仪器", fontsize=8.4, color=SECONDARY)
    _box(ax, 4.3, 0.75, 2.8, 1.0, "数字辅助校准\n失调 / 增益", ACCENT, 0.3, fontsize=8.4)
    _arr(ax, (4.9, 1.75), (4.9, 3.6), color=ACCENT, ls=":")
    ax.text(4.98, 1.95, "修调码", fontsize=8.2, color="#1B6B4A")
    _box(ax, 0.2, 0.75, 2.8, 1.0, "数字 I/O + 边界扫描\nIEEE 1149.1", GREY, 0.25, fontsize=8.4)
    ax.text(5.0, 0.25, "测完读 SNR、THD、INL/DNL，与预期值比较判断好坏", ha="center", fontsize=8.6, color="#333333")
    ax.set_title("混合信号 DFT：片上自己出题、自己判卷", fontsize=10)
    return save(fig, "4.33", "ms-bist-loopback", output_dir)


def _app_noise_map(output_dir: Path | None) -> Path:
    """2.2 典型应用：每类应用最怕哪一种干扰（定性对照）。"""
    from primitives import heatmap

    fig, (ax,) = panel_grid(1, width=7.6, height=3.8)
    rows = ["SoC（手机基带）", "数据转换器", "电源管理 PMIC", "传感器接口", "SerDes"]
    cols = ["数字噪声", "时钟抖动", "衬底噪声", "负载瞬态", "微弱信号"]
    text = [
        ["高", "中", "高", "中", "中"],
        ["中", "高", "高", "低", "高"],
        ["中", "低", "中", "高", "低"],
        ["低", "低", "高", "低", "高"],
        ["中", "高", "中", "低", "中"],
    ]
    color = {"高": "#E9A08B", "中": "#F4D9A6", "低": "#E8EEE6"}
    grid = [[{"高": 3, "中": 2, "低": 1}[t] for t in row] for row in text]
    flat_colors = [color[t] for row in text for t in row]
    heatmap(ax, grid, rows=rows, cols=cols, texts=text, fontsize=10, cell_colors=flat_colors)
    ax.set_title("每类应用最怕哪一种干扰（定性对照：深色越关键）", fontsize=10)
    return save(fig, "4.33", "ms-app-noise-map", output_dir)


def _substrate_partition(output_dir: Path | None) -> Path:
    """7.2 衬底分区：隔离度与面积/工艺成本的取舍。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    ax.axhspan(20, 30, color=ORANGE, alpha=0.08, lw=0)
    ax.axhspan(30, 40, color=PRIMARY, alpha=0.08, lw=0)
    ax.text(3.42, 25, "同衬底分区典型区间", ha="right", fontsize=8.2, color="#8a5a00")
    ax.text(3.42, 37.4, "深 N 阱 / 三阱典型区间", ha="right", fontsize=8.2, color=PRIMARY)
    pts = [
        ("同衬底分区\n保护环 + 接触", 1.0, 25, ORANGE, (0, -30)),
        ("深 N 阱隔离", 2.0, 35, PRIMARY, (0, 14)),
        ("三阱工艺", 2.35, 35, GREEN, (0, -30)),
        ("SOI", 3.0, 50, PURPLE, (0, 14)),
    ]
    for name, x, y, col, off in pts:
        ax.scatter([x], [y], s=130, color=col, alpha=0.85, edgecolor="#333333")
        ax.annotate(name, xy=(x, y), xytext=off, textcoords="offset points", ha="center",
                    fontsize=8.3, color=col)
    ax.set_xticks([1, 2, 3], ["低", "中", "高"])
    ax.set_xlabel("面积 / 工艺成本")
    ax.set_ylabel("典型隔离度 (dB)")
    ax.set_xlim(0.6, 3.5)
    ax.set_ylim(15, 58)
    ax.grid(True, ls="--")
    ax.set_title("没有免费午餐：隔离度、面积与工艺成本三者折中", fontsize=10)
    return save(fig, "4.33", "ms-substrate-partition", output_dir)


def _signal_shield(output_dir: Path | None) -> Path:
    """7.4 信号屏蔽：屏蔽线接地越好、包围越完整，等效耦合电容越小。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    ax1.plot([0.4, 9.6], [3.7, 3.7], color=PRIMARY, lw=6, solid_capstyle="butt", alpha=0.8)
    ax1.text(0.4, 4.05, "敏感模拟信号", fontsize=8.6, color=PRIMARY)
    for y in (2.0, 2.75):
        ax1.plot([0.4, 9.6], [y, y], color=GREEN, lw=4, solid_capstyle="butt", alpha=0.85)
        for x in np.arange(0.9, 9.6, 1.2):
            ax1.plot([x], [y], "o", color="#1B6B4A", ms=4)
    ax1.plot([0.4, 9.6], [1.1, 1.1], color=ORANGE, lw=6, solid_capstyle="butt", alpha=0.85)
    ax1.text(0.4, 0.4, "干扰源（时钟）", fontsize=8.6, color="#8a5a00")
    ax1.text(0.4, 3.0, "两侧/上下层 GND 屏蔽，通孔间距 < 10 μm", fontsize=8.0, color="#1B6B4A")
    ax1.set_title("(a) 屏蔽：把电场引走", fontsize=9.8)

    x = np.logspace(-1, 2, 400)
    ax2.semilogx(x, 20 * np.log10(1 + x), color=PRIMARY, lw=2.0)
    ax2.axhspan(20, 40, color=GREEN, alpha=0.1, lw=0)
    ax2.text(0.12, 30, "良好屏蔽 20~40 dB", fontsize=8.4, color="#1B6B4A")
    for g, off in ((10, (-8, 10)), (100, (-22, 10))):
        v = 20 * np.log10(1 + g)
        ax2.plot([g], [v], "o", color=ORANGE, ms=6)
        ax2.annotate("%d dB" % round(v), xy=(g, v), xytext=off, textcoords="offset points",
                     fontsize=8.2, color=ORANGE)
    ax2.set_xlabel("屏蔽回路增益 $g_m R_{shield}$")
    ax2.set_ylabel("串扰降低 (dB)")
    ax2.set_xlim(0.1, 130)
    ax2.set_ylim(0, 46)
    _log_ticks(ax2, "x", [0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) $C_{shielded}\\approx C/(1+g_mR_{shield})$", fontsize=9.8)
    return save(fig, "4.33", "ms-signal-shield", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig = plt.figure(figsize=(11.6, 6.6))
    gs = fig.add_gridspec(
        2, 2, height_ratios=[0.95, 1.35], width_ratios=[1.25, 1.0],
        hspace=0.32, wspace=0.24,
    )
    _signal_chain(fig.add_subplot(gs[0, :]))
    _substrate(fig.add_subplot(gs[1, 0]))
    _isolation(fig.add_subplot(gs[1, 1]))

    return [
        save_svg(fig, "4.33", "mixed-signal-chain-isolation", output_dir),
        _app_noise_map(output_dir),
        _coupling_paths(output_dir),
        _sub_noise_lsb(output_dir),
        _cdr_role(output_dir),
        _cdr_loop_block(output_dir),
        _pd_types(output_dir),
        _cdr_loop_response(output_dir),
        _jitter_transfer(output_dir),
        _ldo_schematic(output_dir),
        _buck_control_modes(output_dir),
        _dnw_guard_ring(output_dir),
        _supply_pins(output_dir),
        _decap_impedance(output_dir),
        _clock_shield(output_dir),
        _substrate_tap(output_dir),
        _chip_floorplan(output_dir),
        _substrate_partition(output_dir),
        _metal_stack(output_dir),
        _signal_shield(output_dir),
        _common_centroid(output_dir),
        _ams_timeline(output_dir),
        _behavioral_model(output_dir),
        _bist_loopback(output_dir),
    ]
