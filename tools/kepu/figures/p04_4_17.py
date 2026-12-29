"""4.17 先进技术：平面、FinFET、GAA 的栅极控制面对比。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.17"]


def _rect(ax, x, y, w, h, fc, ec, lw=1.0):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw))


def _planar(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("平面 MOSFET：1 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.85, "#F2F2F2", "#888888")
    _rect(ax, 0.5, 1.45, 0.9, 0.45, "#CDEBDD", ACCENT)
    _rect(ax, 2.8, 1.45, 0.9, 0.45, "#CDEBDD", ACCENT)
    _rect(ax, 1.55, 1.45, 1.1, 0.07, "#E8D5F2", "#7B4F9D")
    _rect(ax, 1.55, 1.52, 1.1, 0.7, "#F6D5D5", SECONDARY)
    ax.text(2.1, 1.88, "栅极", ha="center", va="center", fontsize=8)
    ax.text(0.95, 1.25, "源", ha="center", fontsize=7.5)
    ax.text(3.25, 1.25, "漏", ha="center", fontsize=7.5)
    ax.text(2.1, 0.25, "沟道只在硅表面，栅极压住一面", ha="center", fontsize=7.8)
    ax.annotate("", xy=(2.1, 2.6), xytext=(2.1, 2.25),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.0))
    ax.text(2.15, 2.7, "控制弱", fontsize=8, color=SECONDARY)


def _finfet(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("FinFET：3 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.7, "#F2F2F2", "#888888")
    _rect(ax, 1.85, 1.3, 0.5, 1.55, "#CDEBDD", ACCENT)
    _rect(ax, 1.75, 2.85, 0.7, 0.18, "#CDEBDD", ACCENT)
    _rect(ax, 1.38, 1.45, 0.35, 1.35, "#F6D5D5", SECONDARY)
    _rect(ax, 2.47, 1.45, 0.35, 1.35, "#F6D5D5", SECONDARY)
    _rect(ax, 1.38, 2.8, 1.44, 0.22, "#F6D5D5", SECONDARY)
    ax.text(2.1, 3.25, "栅极", ha="center", fontsize=8, color=SECONDARY)
    ax.text(2.1, 1.05, "鳍（沟道）", ha="center", fontsize=7.5)
    ax.text(2.1, 0.2, "栅极包住鳍的顶面与两侧，控制更强", ha="center", fontsize=7.8)


def _gaa(ax):
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("GAA：4 面控制", fontsize=10)

    _rect(ax, 0.2, 0.6, 3.8, 0.7, "#F2F2F2", "#888888")
    ax.text(2.1, 1.0, "衬底", ha="center", va="center", fontsize=7.5)
    for y in (1.55, 2.05, 2.55):
        _rect(ax, 1.2, y - 0.1, 1.8, 0.32, "#F6D5D5", SECONDARY)
        _rect(ax, 1.42, y, 1.36, 0.12, "#CDEBDD", ACCENT)
    ax.annotate("", xy=(3.25, 1.55), xytext=(3.25, 2.85),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax.text(3.35, 2.2, "3 层\n纳米片", fontsize=7.5, color=PRIMARY)
    ax.text(2.1, 3.3, "栅极", ha="center", fontsize=8, color=SECONDARY)
    ax.text(2.1, 0.2, "每片沟道四面被栅极包围，短沟道控制最好", ha="center", fontsize=7.8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.9))
    _planar(axes[0])
    _finfet(axes[1])
    _gaa(axes[2])
    return [save_svg(fig, "4.17", "finfet-gaa", output_dir)] + _second_round(output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.17）：清单配图与公式配图
# ---------------------------------------------------------------------------

import numpy as np

from common import GRID_COLOR, save_dot
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    YELLOW,
    arrow,
    panel_grid,
    plt_rect,
    point,
    save,
    timing,
)


def _finfet_vs_planar(output_dir: Path | None) -> Path:
    """2.2：栅长缩短时平面与 FinFET 的漏电趋势（示意模型）与特性对照。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6)

    L = np.linspace(10, 40, 200)
    planar = np.exp((40 - L) / 5.5)
    fin = np.exp((40 - L) / 22.0)
    ax1.semilogy(L, planar, color=SECONDARY, lw=2.0)
    ax1.semilogy(L, fin, color=PRIMARY, lw=2.0)
    ax1.text(26, 60, "平面 MOSFET", color=SECONDARY, fontsize=8.5, ha="right")
    ax1.text(26, 4.5, "FinFET（3 面栅）", color=PRIMARY, fontsize=8.5, ha="right")
    ax1.set_xlim(42, 8)
    ax1.set_ylim(1, 600)
    ax1.set_xlabel("栅长 L (nm)，向右越来越先进")
    ax1.set_ylabel("相对关态漏电（对数刻度，40 nm 处 = 1）")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("栅长缩短：平面漏电飙升，FinFET 压得住", fontsize=10)
    ax1.text(39.5, 520, "短沟道效应：栅长越短，栅极越管不住沟道", fontsize=8.2, color="#333333", va="top")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    rows = [
        ("特性", "平面 MOSFET", "FinFET"),
        ("沟道控制", "弱（1 面）", "强（3 面）"),
        ("短沟道效应", "严重", "显著改善"),
        ("漏电流", "高", "低"),
        ("驱动电流", "受沟道宽限制", "多鳍并联扩展"),
        ("工艺复杂度", "低", "高"),
    ]
    xs = (0.2, 3.3, 6.7)
    for i, row in enumerate(rows):
        y = 9.0 - i * 1.55
        for j, txt in enumerate(row):
            color = "#333333" if i else "#000000"
            if j == 1 and i:
                color = SECONDARY
            elif j == 2 and i:
                color = PRIMARY
            ax2.text(xs[j], y, txt, fontsize=9 if i == 0 else 8.5, color=color,
                     weight="bold" if i == 0 else "normal", va="center")
        if i == 0:
            ax2.plot([0.1, 9.9], [y - 0.65, y - 0.65], color="#333333", lw=1.0)
    ax2.set_title("特性对照：多出来的是控制力，代价是工艺", fontsize=10)
    return save(fig, "4.17", "finfet-vs-planar", output_dir)


def _finfet_gaa_width(output_dir: Path | None) -> Path:
    """走一遍：40 nm 版图宽度下 FinFET（88 nm）与 GAA（270 nm）的有效沟道宽。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7, width_ratios=[0.8, 1.2])

    ax1.bar([0], [88], width=0.55, color=SECONDARY, edgecolor="#333333")
    for k in range(3):
        ax1.bar([1], [90], bottom=[90 * k], width=0.55, color=PRIMARY,
                alpha=0.9 - 0.22 * k, edgecolor="#333333")
    ax1.text(0, 94, "88 nm", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(1, 276, "270 nm", ha="center", fontsize=9, color=PRIMARY)
    ax1.set_xticks([0, 1], ["FinFET\n1 根鳍", "GAA\n3 层纳米片"])
    ax1.set_ylabel("有效沟道宽 (nm)")
    ax1.set_ylim(0, 330)
    ax1.set_title("同样 40 nm 版图宽度", fontsize=10)
    ax1.annotate("270 / 88 $\\approx$ 3.1 倍", xy=(0.78, 262), xytext=(0.05, 305), fontsize=9,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    # FinFET：一根竖起的鳍，顶面 + 两侧参与导电
    ax2.add_patch(plt_rect(0.3, 5.4, 4.2, 0.35, facecolor="#F2F2F2", edgecolor="#888888", lw=0.8))
    ax2.add_patch(plt_rect(2.15, 5.75, 0.45, 3.0, facecolor="#CDEBDD", edgecolor=ACCENT, lw=1.2))
    ax2.annotate("顶面 8", xy=(2.37, 8.75), xytext=(3.1, 8.9), fontsize=8, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.annotate("两侧各 40", xy=(2.62, 7.2), xytext=(3.2, 7.0), fontsize=8, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.text(0.3, 9.6, "FinFET：8 + 2$\\times$40 = 88 nm", fontsize=8.5, color=SECONDARY, va="center")
    # GAA：3 层水平纳米片，每片上下两面 + 两侧
    for k in range(3):
        y = 2.2 + k * 1.05
        ax2.add_patch(plt_rect(1.1, y, 2.4, 0.3, facecolor="#CDEBDD", edgecolor=ACCENT, lw=1.2))
    ax2.annotate("每片 2$\\times$(40 + 5) = 90", xy=(3.5, 2.35), xytext=(4.0, 1.5), fontsize=8, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.text(1.1, 5.0, "GAA：90 $\\times$ 3 = 270 nm", fontsize=8.5, color=PRIMARY, va="center")
    ax2.text(0.3, 0.5, "版图横向都只占 40 nm；有效宽不等于版图宽度", fontsize=8, color="#555555")
    ax2.set_title("有效宽怎么数：顶面 + 两侧，片数越多越宽", fontsize=10)
    return save(fig, "4.17", "finfet-gaa-width", output_dir)


def _node_roadmap(output_dir: Path | None) -> Path:
    """3.1：7 nm 到 1.4 nm 的量产时间、器件结构与关键特征。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.2)
    cols = [
        ("2018", "7nm", "FinFET", "EUV 引入\n193nm + SAQP"),
        ("2020", "5nm", "FinFET", "全面 EUV\n高密度 SRAM"),
        ("2022", "3nm", "FinFET / GAA", "台积电 FinFET\n三星 GAA"),
        ("2024~25", "2nm", "GAA", "纳米片\n背面供电"),
        ("2026~27", "1.4nm", "GAA / CFET", "CFET\n先进互连"),
    ]
    for i, (yr, node, dev, feat) in enumerate(cols):
        ax.text(i, 4.55, yr, ha="center", fontsize=9, color="#555555")
        ax.text(i, 3.85, node, ha="center", fontsize=13, color=PRIMARY, weight="bold")
        ax.text(i, 3.05, dev, ha="center", fontsize=9, color=SECONDARY)
        ax.text(i, 2.2, feat, ha="center", va="center", fontsize=8.5, color="#333333")
        if i < len(cols) - 1:
            ax.plot([i + 0.5, i + 0.5], [0.9, 4.7], color=GRID_COLOR, lw=0.8, ls=":")
    ax.annotate("", xy=(4.5, 0.75), xytext=(-0.5, 0.75),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.4))
    ax.text(2.0, 0.25, "量产年份与器件结构演进（每一列是一个节点）", ha="center", fontsize=9, color="#555555")
    ax.set_xlim(-0.6, 4.6)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    return save(fig, "4.17", "node-roadmap", output_dir)


def _scaling_limits(output_dir: Path | None) -> Path:
    """3.2：漏电、功耗密度与互连延迟占比随节点上升（相对 130 nm 的示意值）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    nodes = ["130", "90", "65", "45", "32", "22", "14", "7", "5", "3"]
    x = np.arange(len(nodes))
    leak = np.exp(0.5 * x)
    pdens = np.exp(0.28 * x)
    inter = 12 + 7.5 * x

    ax1.semilogy(x, leak, "o-", color=SECONDARY, lw=1.8, ms=4, label="漏电流 $I_{leak}$")
    ax1.semilogy(x, pdens, "s-", color=PRIMARY, lw=1.8, ms=4, label="功耗密度")
    ax1.axvline(1, color=GREY, ls="--", lw=1.0)
    ax1.text(1.15, 40, "Dennard 缩放失效\n（电压不再跟着缩）", fontsize=8, color="#555555")
    ax1.set_xticks(x, nodes)
    ax1.set_xlabel("工艺节点 (nm)")
    ax1.set_ylabel("相对 130 nm 的倍数（对数）")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax1.set_title("漏电与功耗密度：越先进涨得越猛（示意）", fontsize=10)

    ax2.plot(x, inter, "o-", color=GREEN, lw=1.8, ms=4)
    ax2.axvline(1, color=GREY, ls="--", lw=1.0)
    ax2.fill_between(x, 0, inter, color=GREEN, alpha=0.12, lw=0)
    ax2.set_xticks(x, nodes)
    ax2.set_xlabel("工艺节点 (nm)")
    ax2.set_ylabel("互连延迟占总延迟 (%)")
    ax2.set_ylim(0, 100)
    ax2.grid(True, ls="--")
    ax2.set_title("互连延迟占比：导线开始比门更慢（示意）", fontsize=10)
    ax2.annotate("占比越来越大：\n需要先进互连与 3D 堆叠", xy=(7, 12 + 7.5 * 7), xytext=(3.4, 78),
                 fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    return save(fig, "4.17", "scaling-limits", output_dir)


def _euv_path(output_dir: Path | None) -> Path:
    """4.1：EUV 全反射光路（LPP 光源 -> 多层膜反射镜 -> 反射式掩模 -> 晶圆）。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.add_patch(plt_rect(0.2, 0.25, 11.6, 5.55, facecolor="#F7FAFD", edgecolor=SKY, lw=1.2, ls="--"))
    ax.text(4.7, 0.5, "真空腔体：EUV 在空气中会被吸收，全程必须在真空里", fontsize=8.5,
            color=PRIMARY, va="center")

    ax.add_patch(plt_rect(0.5, 0.75, 1.55, 0.62, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax.text(1.28, 1.06, "CO$_2$ 激光", ha="center", va="center", fontsize=8.5)
    ax.annotate("", xy=(2.5, 1.8), xytext=(2.05, 1.3),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.5))
    ax.plot([2.75], [2.0], "o", color="#8C8C8C", ms=7)
    ax.annotate("锡液滴", xy=(2.78, 1.92), xytext=(2.95, 1.4), fontsize=8.5, color="#555555",
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))
    for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        ax.plot([2.75 + 0.09 * np.cos(ang), 2.75 + 0.28 * np.cos(ang)],
                [2.0 + 0.09 * np.sin(ang), 2.0 + 0.28 * np.sin(ang)], color=ORANGE, lw=1.0)
    ax.text(2.55, 0.55, "激光等离子体（LPP）光源", fontsize=8.5, color=ORANGE)

    # 光路：等离子体 -> 反射镜 1 -> 掩模 -> 反射镜 2 -> 晶圆
    beam = dict(arrowstyle="-|>", color=PURPLE, lw=1.4, linestyle="-")
    ax.annotate("", xy=(5.15, 4.65), xytext=(2.95, 2.2), arrowprops=beam)
    ax.annotate("", xy=(7.25, 2.45), xytext=(5.25, 4.55), arrowprops=beam)
    ax.annotate("", xy=(9.25, 4.55), xytext=(7.35, 2.55), arrowprops=beam)
    ax.annotate("", xy=(11.0, 1.45), xytext=(9.35, 4.45), arrowprops=beam)

    ax.plot([4.85, 5.5], [4.35, 5.0], color=PRIMARY, lw=3.2, solid_capstyle="round")
    ax.plot([9.0, 9.65], [4.25, 4.9], color=PRIMARY, lw=3.2, solid_capstyle="round")
    ax.plot([6.65, 7.85], [2.35, 2.35], color=SECONDARY, lw=3.2, solid_capstyle="round")
    for xm in (6.85, 7.15, 7.45):
        ax.plot([xm, xm], [2.35, 2.55], color=SECONDARY, lw=1.0)
    ax.plot([10.45, 11.55], [1.35, 1.35], color=ACCENT, lw=3.2, solid_capstyle="round")

    ax.text(2.75, 5.25, "收集镜 / 多层膜反射镜\n（Mo/Si 交替镀层）", fontsize=8, color=PRIMARY, va="center")
    ax.text(7.25, 1.85, "反射式掩模（Reticle）", fontsize=8, color=SECONDARY, ha="center")
    ax.text(8.35, 5.15, "投影反射镜组", fontsize=8, color=PRIMARY)
    ax.text(11.0, 0.8, "晶圆（光刻胶）", fontsize=8, color=ACCENT, ha="center")
    ax.text(0.45, 4.5, "全反射式光学：\nEUV 被材料强烈吸收，不能用透镜", fontsize=8.2, color="#333333")
    return save(fig, "4.17", "euv-path", output_dir)


def _euv_resolution(output_dir: Path | None) -> Path:
    """4.2：R = k1*lambda/NA 的波长对比，以及 EUV 把多次图形化压成一次。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)

    k1 = 0.33
    NA = np.linspace(0.25, 1.4, 200)
    ax1.plot(NA, k1 * 193 / NA, color=SECONDARY, lw=2.0, label="193 nm 浸没式")
    ax1.plot(NA, k1 * 13.5 / NA, color=PRIMARY, lw=2.0, label="13.5 nm EUV")
    ax1.plot([1.35], [k1 * 193 / 1.35], "o", color=SECONDARY, ms=6)
    ax1.plot([0.33], [k1 * 13.5 / 0.33], "o", color=PRIMARY, ms=6)
    ax1.annotate("193nm，NA 1.35\n$R \\approx$ 47 nm", xy=(1.35, k1 * 193 / 1.35), xytext=(0.52, 62),
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("13.5nm，NA 0.33\n$R \\approx$ 13.5 nm", xy=(0.33, k1 * 13.5 / 0.33), xytext=(0.42, 22),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_xlim(0.2, 1.45)
    ax1.set_ylim(0, 120)
    ax1.set_xlabel("数值孔径 NA（镜头开口大小）")
    ax1.set_ylabel("最小线宽 R (nm)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax1.set_title("$R = k_1\\lambda/NA$：波长越短，线越细", fontsize=10)

    ax2.bar([0, 1], [4, 1], width=0.5, color=[SECONDARY, PRIMARY], edgecolor="#333333")
    ax2.text(0, 4.15, "4 次", ha="center", fontsize=9, color=SECONDARY)
    ax2.text(1, 1.15, "1 次", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_xticks([0, 1], ["193nm 浸没\n+ SAQP", "EUV\n单次曝光"])
    ax2.set_ylim(0, 5.2)
    ax2.set_ylabel("同一层图形化次数（示意）")
    ax2.set_title("步骤少了：套刻误差与缺陷率一起降", fontsize=10)
    ax2.annotate("每多一次图形化，\n就多一层套刻误差", xy=(0.25, 3.2), xytext=(0.55, 4.3),
                 fontsize=8.5, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    return save(fig, "4.17", "euv-resolution", output_dir)


def _second_round(output_dir: Path | None) -> list[Path]:
    return [
        _finfet_vs_planar(output_dir),
        _finfet_gaa_width(output_dir),
        _node_roadmap(output_dir),
        _scaling_limits(output_dir),
        _euv_path(output_dir),
        _euv_resolution(output_dir),
        _3d_ic_stack(output_dir),
        _chiplet_yield(output_dir),
        _chiplet_interconnect(output_dir),
        _packaging_evolution(output_dir),
        _cowos_section(output_dir),
        _info_section(output_dir),
        _dvfs_curve(output_dir),
        _power_gating(output_dir),
        _clock_gating(output_dir),
        _ntc_tradeoff(output_dir),
        _ai_eda_flow(output_dir),
        _riscv_ecosystem(output_dir),
        _openroad_flow(output_dir),
        _arbiter_puf(output_dir),
        _side_channel(output_dir),
        _soft_error(output_dir),
        _tmr_vote(output_dir),
    ]


def _3d_ic_stack(output_dir: Path | None) -> Path:
    """5.1：两颗裸片垂直堆叠、TSV 穿透硅衬底的剖面与互连长度对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.9, width_ratios=[1.25, 0.85])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.2, 0.25, 9.6, 0.8, facecolor="#EDEDED", edgecolor="#888888", lw=0.8))
    ax1.text(5.0, 0.65, "封装基板", ha="center", va="center", fontsize=8)
    for xb in (1.4, 3.4, 5.4, 7.4, 8.9):
        ax1.add_patch(plt_rect(xb - 0.25, 1.05, 0.5, 0.22, facecolor="#C9C9C9", edgecolor="#777777", lw=0.5))
    ax1.add_patch(plt_rect(0.8, 1.27, 8.4, 1.7, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.0))
    ax1.text(5.0, 2.12, "下层裸片（器件层 + 金属互连）", ha="center", va="center", fontsize=8)
    for xb in (1.4, 3.4, 5.4, 7.4, 8.9):
        ax1.add_patch(plt_rect(xb - 0.22, 2.97, 0.44, 0.24, facecolor=ORANGE, edgecolor="#8a5a00", lw=0.5))
    ax1.add_patch(plt_rect(0.8, 3.21, 8.4, 1.95, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.0))
    ax1.text(2.75, 4.18, "上层裸片\n（硅衬底）", ha="center", va="center", fontsize=8)
    for xt in (1.5, 4.1, 6.5, 8.6):
        ax1.add_patch(plt_rect(xt - 0.11, 3.21, 0.22, 1.95, facecolor=ORANGE, edgecolor="#8a5a00", lw=0.6))
    ax1.annotate("", xy=(4.1, 5.25), xytext=(4.1, 6.0),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2))
    ax1.text(0.4, 7.1, "TSV：穿透硅衬底，把上下两层直接连起来", fontsize=8.5, color=ORANGE, va="top")
    ax1.text(0.4, 6.72, "直径 2~10 $\\mu$m，深度 20~100 $\\mu$m，深宽比 10:1~20:1", fontsize=8, color="#333333", va="top")

    ax2.barh([1, 0], [3000, 60], height=0.45, color=[SECONDARY, PRIMARY], edgecolor="#333333")
    ax2.set_xscale("log")
    ax2.set_xlim(10, 30000)
    ax2.set_yticks([1, 0], ["平面并排\n（2D）", "垂直堆叠\n（3D + TSV）"])
    ax2.set_xlabel("互连长度 ($\\mu$m，对数刻度)")
    ax2.text(3800, 1, "约 1~5 mm", va="center", fontsize=8.5, color=SECONDARY)
    ax2.text(75, 0, "约 20~100 $\\mu$m", va="center", fontsize=8.5, color=PRIMARY)
    ax2.grid(True, which="both", ls="--", axis="x")
    ax2.set_title("互连越短：延迟、功耗、面积一起省", fontsize=10)
    return save(fig, "4.17", "3d-ic-stack", output_dir)


def _chiplet_yield(output_dir: Path | None) -> Path:
    """6.2：Y = exp(-A*D0)，D0 = 0.1/cm^2；大芯片 vs 拆成 4 颗小芯片的良率与产出。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)

    A = np.linspace(50, 800, 300)
    d0 = 0.1 / 100.0  # 每 mm^2
    ax1.plot(A, np.exp(-d0 * A) * 100, color=PRIMARY, lw=2.0, label="良率（$D_0$ = 0.1/cm$^2$）")
    ax1.plot([600], [np.exp(-0.6) * 100], "o", color=SECONDARY, ms=6)
    ax1.plot([150], [np.exp(-0.15) * 100], "o", color=GREEN, ms=6)
    ax1.annotate("整颗大芯片 600 mm$^2$\n良率约 55%", xy=(600, 55), xytext=(330, 40), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("拆成 4 颗 150 mm$^2$\n每颗良率约 86%", xy=(150, 86), xytext=(250, 92), fontsize=8.5,
                 color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.set_xlim(50, 800)
    ax1.set_ylim(30, 100)
    ax1.set_xlabel("裸片面积 A (mm$^2$)")
    ax1.set_ylabel("单颗良率 (%)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax1.set_title("面积越大，良率掉得越快", fontsize=10)

    ax2.bar([0, 1], [65, 101], width=0.5, color=[SECONDARY, PRIMARY], edgecolor="#333333")
    ax2.text(0, 68, "约 65 颗", ha="center", fontsize=9, color=SECONDARY)
    ax2.text(1, 104, "约 101 颗", ha="center", fontsize=9, color=PRIMARY)
    ax2.set_xticks([0, 1], ["整颗大芯片\n600 mm$^2$", "4 颗小芯片\n150 mm$^2$"])
    ax2.set_ylabel("一片晶圆出的等效大芯片（颗）")
    ax2.set_ylim(0, 128)
    ax2.set_title("同一片晶圆：小芯片拼起来产出更多", fontsize=10)
    ax2.text(0.5, 118, "按 D0 = 0.1/cm$^2$、300 mm 晶圆估算", ha="center", fontsize=8, color="#555555")
    return save(fig, "4.17", "chiplet-yield", output_dir)


def _chiplet_interconnect(output_dir: Path | None) -> Path:
    """6.3：UCIe / BoW / OpenHBI 三种 Chiplet 互连标准的定位对比。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=3.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    cards = [
        ("UCIe", "开放互连标准",
         ["分层协议栈（物理层 + 协议层）", "覆盖标准封装与先进封装", "可与 PCIe / CXL 协议对接"], PRIMARY),
        ("BoW", "简单的并行互连",
         ["单端并行信号，不用高速 SerDes", "距离短、延迟低、功耗低", "结构简单，便于快速实现"], GREEN),
        ("OpenHBI", "高带宽存储器接口",
         ["复用 HBM 的物理层", "并行接口，位宽大", "把 HBM 式接口开放给 Chiplet"], SECONDARY),
    ]
    for i, (name, tag, items, color) in enumerate(cards):
        x = 0.2 + i * 3.95
        ax.add_patch(plt_rect(x, 0.25, 3.6, 3.2, facecolor="#FFFFFF", edgecolor=color, lw=1.4))
        ax.add_patch(plt_rect(x, 2.85, 3.6, 0.6, facecolor=color, edgecolor=color, lw=1.0, alpha=0.15))
        ax.text(x + 1.8, 3.15, name, ha="center", va="center", fontsize=12, color=color, weight="bold")
        ax.text(x + 1.8, 2.5, tag, ha="center", va="center", fontsize=9, color="#333333")
        for k, item in enumerate(items):
            ax.text(x + 0.18, 1.9 - k * 0.62, "- " + item, fontsize=8, color="#333333", va="center")
    ax.set_title("Chiplet 互连标准：都要把裸片之间的线连起来，侧重点不同", fontsize=10)
    return save(fig, "4.17", "chiplet-interconnect", output_dir)


def _packaging_evolution(output_dir: Path | None) -> Path:
    """7.1：从引线键合到 3D 堆叠的封装演进阶梯。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=3.6)
    ax.set_xlim(0, 8.4)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    steps = [
        ("Wire Bond", "引线键合", "低密度\n成本低"),
        ("Flip Chip", "倒装焊", "高密度\n电气性能好"),
        ("Fan-Out", "扇出型晶圆级", "减薄\n提高带宽"),
        ("2.5D IC", "硅中介层", "多芯片并排\n高密度互连"),
        ("3D IC", "垂直堆叠", "最高密度\n散热难"),
    ]
    for i, (name, tag, feat) in enumerate(steps):
        x = 0.25 + i * 1.62
        y = 0.7 + i * 0.78
        ax.add_patch(plt_rect(x, y, 1.42, 0.52, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(x + 0.71, y + 0.26, name, ha="center", va="center", fontsize=8.5, color=PRIMARY, weight="bold")
        ax.text(x + 0.71, y + 0.68, tag, ha="center", va="bottom", fontsize=8, color="#333333")
        ax.text(x + 0.71, y - 0.12, feat, ha="center", va="top", fontsize=7.5, color="#555555")
    ax.text(4.6, 0.12, "越往上：互连密度和带宽越高，工艺难度与成本也越高",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("封装演进：从焊线到垂直堆叠", fontsize=10)
    return save(fig, "4.17", "packaging-evolution", output_dir)


def _cowos_section(output_dir: Path | None) -> Path:
    """7.2：CoWoS 2.5D 剖面：硅中介层 + TSV，GPU 与 HBM 并排贴在中介层上。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=4.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    ax.add_patch(plt_rect(0.3, 0.3, 11.4, 0.85, facecolor="#EDEDED", edgecolor="#888888", lw=0.8))
    ax.text(6.0, 0.72, "封装基板（有机基板，布线较粗）", ha="center", va="center", fontsize=8)
    for xb in np.arange(0.8, 11.4, 0.85):
        ax.add_patch(plt_rect(xb - 0.22, 1.15, 0.44, 0.2, facecolor="#C9C9C9", edgecolor="#777777", lw=0.5))
    ax.add_patch(plt_rect(0.5, 1.35, 11.0, 1.15, facecolor="#D9D9D9", edgecolor="#555555", lw=1.0))
    for xt in np.arange(0.9, 11.3, 0.55):
        ax.plot([xt, xt], [1.4, 2.45], color=ORANGE, lw=1.1)
    ax.text(3.4, 1.92, "硅中介层（Silicon Interposer）", ha="center", va="center", fontsize=8.5, color="#333333",
            bbox=dict(facecolor="#D9D9D9", edgecolor="none", pad=1.5))
    ax.text(8.2, 1.92, "细线宽 RDL 布线 + TSV", ha="center", va="center", fontsize=8.5, color=PRIMARY,
            bbox=dict(facecolor="#D9D9D9", edgecolor="none", pad=1.5))
    for xb in np.arange(1.0, 11.0, 0.6):
        ax.add_patch(plt_rect(xb - 0.18, 2.5, 0.36, 0.2, facecolor=ORANGE, edgecolor="#8a5a00", lw=0.5))
    ax.add_patch(plt_rect(0.9, 2.7, 4.6, 1.75, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.2))
    ax.text(3.2, 3.58, "GPU / CPU 裸片", ha="center", va="center", fontsize=9)
    for x0 in (6.1, 8.8):
        ax.add_patch(plt_rect(x0, 2.7, 2.2, 1.75, facecolor="#FDF2E0", edgecolor=ORANGE, lw=1.2))
        for k in range(1, 4):
            ax.plot([x0, x0 + 2.2], [2.7 + k * 1.75 / 4] * 2, color=ORANGE, lw=0.7)
        ax.text(x0 + 1.1, 3.58, "HBM 堆叠\n4 层", ha="center", va="center", fontsize=8)

    ax.annotate("GPU 与 HBM 相距只有几十到几百 $\\mu$m\n带宽高、延迟低、功耗省", xy=(5.6, 4.55),
                xytext=(0.6, 5.65), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("中介层布线比有机基板细得多\n互连密度高", xy=(10.4, 2.6), xytext=(9.0, 5.65),
                fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_title("CoWoS（2.5D）：芯片并排放在硅中介层上，靠中介层横向互连", fontsize=10)
    return save(fig, "4.17", "cowos-section", output_dir)


def _info_section(output_dir: Path | None) -> Path:
    """7.3：InFO 扇出型封装剖面（无硅中介层，RDL 直接扇出），并与 CoWoS 比厚度。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.9, width_ratios=[1.25, 0.85])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.0)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.4, 0.3, 9.2, 0.7, facecolor="#EDEDED", edgecolor="#888888", lw=0.8))
    ax1.text(5.0, 0.65, "板（PCB）", ha="center", va="center", fontsize=8)
    for xb in np.arange(0.9, 9.2, 0.8):
        ax1.add_patch(plt_rect(xb - 0.22, 1.0, 0.44, 0.22, facecolor="#C9C9C9", edgecolor="#777777", lw=0.5))
    ax1.add_patch(plt_rect(1.6, 1.22, 6.8, 1.0, facecolor="#FDF2E0", edgecolor=ORANGE, lw=1.0))
    for y in (1.45, 1.7, 1.95):
        ax1.plot([1.8, 8.2], [y, y], color=ORANGE, lw=0.8, alpha=0.7)
    ax1.text(5.0, 1.72, "RDL 扇出布线（多层细金属）", ha="center", va="center", fontsize=8,
             bbox=dict(facecolor="#FDF2E0", edgecolor="none", pad=1.5))
    ax1.add_patch(plt_rect(3.3, 2.22, 3.4, 1.7, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.0))
    ax1.text(5.0, 3.07, "SoC 裸片", ha="center", va="center", fontsize=8.5)
    ax1.add_patch(plt_rect(1.6, 2.22, 1.7, 2.3, facecolor="#E8E8E8", edgecolor="#888888", lw=0.8))
    ax1.add_patch(plt_rect(6.7, 2.22, 1.7, 2.3, facecolor="#E8E8E8", edgecolor="#888888", lw=0.8))
    ax1.text(7.55, 3.4, "塑封料", ha="center", va="center", fontsize=8)
    ax1.annotate("引脚在 RDL 里排到裸片之外（扇出区）", xy=(2.2, 2.0), xytext=(0.5, 4.85), fontsize=8,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.text(0.4, 5.85, "没有硅中介层：RDL 直接承担扇出，更薄、成本更低，适合移动 SoC",
             fontsize=8.5, color="#333333", va="top")

    ax2.bar([0, 1], [1.6, 0.8], width=0.5, color=[PRIMARY, GREEN], edgecolor="#333333")
    ax2.text(0, 1.66, "约 1.6", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(1, 0.86, "约 0.8", ha="center", fontsize=9, color=GREEN)
    ax2.set_xticks([0, 1], ["CoWoS\n（有中介层）", "InFO\n（无中介层）"])
    ax2.set_ylabel("封装厚度（示意，mm）")
    ax2.set_ylim(0, 2.2)
    ax2.set_title("InFO 省掉中介层：厚度约减半", fontsize=10)
    return save(fig, "4.17", "info-section", output_dir)


def _dvfs_curve(output_dir: Path | None) -> Path:
    """8.1：P 正比于 V^2 f；只降频 vs 降压降频的节省，以及负载切换时的 V/f 台阶。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)

    f = np.linspace(0.1, 1.0, 200)
    ax1.plot(f, f, color=SECONDARY, lw=2.0, label="只降频（V 不变）")
    ax1.plot(f, f ** 3, color=PRIMARY, lw=2.0, label="降压 + 降频（$V \\propto f$）")
    ax1.plot([0.8], [0.8], "o", color=SECONDARY, ms=6)
    ax1.plot([0.8], [0.8 ** 3], "o", color=PRIMARY, ms=6)
    ax1.annotate("只降频到 0.8：功耗剩 80%", xy=(0.8, 0.8), xytext=(0.04, 0.95), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("同时降压：功耗只剩 51%", xy=(0.8, 0.512), xytext=(0.04, 0.62), fontsize=8.5,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_xlim(0, 1.02)
    ax1.set_ylim(0, 1.05)
    ax1.set_xlabel("归一化频率 f / f_max")
    ax1.set_ylabel("归一化功耗 P / P_max")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax1.set_title("$P \\propto V^2 f$：降压比降频更省", fontsize=10)

    t = [0, 3, 3, 7, 7, 10]
    f_step = [1.0, 1.0, 0.75, 0.75, 1.0, 1.0]
    p_step = [1.0, 1.0, 0.42, 0.42, 1.0, 1.0]
    ax2.plot(t, f_step, color=PRIMARY, lw=1.8, label="电压 V / 频率 f")
    ax2.plot(t, p_step, color=SECONDARY, lw=1.8, label="功耗 P")
    ax2.fill_between(t, 0, p_step, color=SECONDARY, alpha=0.1, lw=0)
    ax2.annotate("低负载段：降压降频，\n功耗降到约 42%", xy=(5.0, 0.42), xytext=(3.1, 0.1), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 1.2)
    ax2.set_xlabel("时间（负载变化）")
    ax2.set_ylabel("归一化值")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax2.set_title("DVFS：负载变了，电压和频率一起台阶式调整", fontsize=10)
    return save(fig, "4.17", "dvfs-curve", output_dir)


def _power_gating(output_dir: Path | None) -> Path:
    """8.2：睡眠开关管切断模块电源；睡眠时漏电接近零，唤醒只要微秒级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7, width_ratios=[1.15, 0.85])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.plot([1.2, 9.4], [6.3, 6.3], color=SECONDARY, lw=2.0)
    ax1.text(1.1, 6.3, "VDD", ha="right", va="center", fontsize=9, color=SECONDARY)
    ax1.add_patch(plt_rect(3.4, 5.0, 3.0, 0.9, facecolor="#FDF2E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(4.9, 5.45, "睡眠开关管", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(3.4, 5.45), xytext=(1.7, 5.45),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2))
    ax1.text(1.6, 5.85, "SLEEP", fontsize=8.5, color=ORANGE)
    ax1.plot([4.9, 4.9], [6.3, 5.9], color="#333333", lw=1.2)
    ax1.plot([4.9, 4.9], [5.0, 4.2], color="#333333", lw=1.2)
    ax1.add_patch(plt_rect(2.4, 2.3, 5.0, 1.9, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.2))
    ax1.text(4.9, 3.25, "逻辑模块（可断电）", ha="center", va="center", fontsize=9)
    ax1.plot([4.9, 4.9], [2.3, 1.6], color="#333333", lw=1.2)
    ax1.plot([3.9, 5.9], [1.6, 1.6], color="#333333", lw=1.6)
    ax1.plot([4.3, 5.5], [1.35, 1.35], color="#333333", lw=1.6)
    ax1.plot([4.7, 5.1], [1.1, 1.1], color="#333333", lw=1.6)
    ax1.text(6.1, 1.5, "GND", fontsize=8.5, color="#333333")
    ax1.add_patch(plt_rect(8.0, 2.75, 1.8, 1.0, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    ax1.text(8.9, 3.25, "隔离单元", ha="center", va="center", fontsize=8)
    ax1.annotate("", xy=(8.0, 3.25), xytext=(7.4, 3.25),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.annotate("", xy=(9.95, 3.25), xytext=(9.8, 3.25),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.text(8.9, 2.35, "下游逻辑", ha="center", fontsize=8, color="#555555")
    ax1.add_patch(plt_rect(0.3, 2.7, 1.8, 1.1, facecolor="#F3E8F2", edgecolor=PURPLE, lw=1.0))
    ax1.text(1.2, 3.25, "保留寄存器\n（常供电）", ha="center", va="center", fontsize=7.5)
    ax1.set_title("电源门控：用开关管切断模块电源", fontsize=10)

    t = np.linspace(0, 10, 800)
    cur = np.full_like(t, 1.0)
    cur[t < 3] = 0.02
    cur[(t >= 3) & (t < 3.2)] = 0.5
    cur[(t >= 8) & (t < 8.2)] = 0.5
    cur[t >= 8.2] = 0.02
    ax2.plot(t, cur, color=PRIMARY, lw=1.8)
    ax2.fill_between(t, 0, cur, color=PRIMARY, alpha=0.12, lw=0)
    ax2.annotate("睡眠：漏电接近 0", xy=(1.4, 0.02), xytext=(0.2, 0.5), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("唤醒：微秒级", xy=(3.15, 0.55), xytext=(4.3, 0.35), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(5.6, 1.05, "工作", ha="center", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 1.25)
    ax2.set_xlabel("时间 ($\\mu$s)")
    ax2.set_ylabel("模块电流（相对）")
    ax2.grid(True, ls="--")
    ax2.set_title("睡眠时几乎不耗电，唤醒只要微秒", fontsize=10)
    return save(fig, "4.17", "power-gating", output_dir)


def _clock_gating(output_dir: Path | None) -> Path:
    """8.3：时钟门控（锁存器 + 与门）电路与 CLK / EN / GCLK 波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.7, width_ratios=[1.05, 0.95])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.text(0.2, 4.2, "EN", fontsize=9, va="center")
    ax1.annotate("", xy=(1.5, 4.2), xytext=(0.7, 4.2),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.2))
    ax1.add_patch(plt_rect(1.5, 3.5, 2.7, 1.4, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.2))
    ax1.text(2.85, 4.2, "锁存器\n(CLK 低时透明)", ha="center", va="center", fontsize=8)
    ax1.add_patch(plt_rect(5.0, 3.5, 1.8, 1.4, facecolor="#FDF2E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(5.9, 4.2, "与门\nAND", ha="center", va="center", fontsize=8)
    ax1.annotate("", xy=(5.0, 4.2), xytext=(4.2, 4.2),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.2))
    ax1.annotate("", xy=(8.0, 4.2), xytext=(6.8, 4.2),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.2))
    ax1.text(8.1, 4.2, "GCLK", fontsize=9, va="center", color=PRIMARY)
    ax1.text(0.2, 0.9, "CLK", fontsize=9, va="center")
    ax1.plot([0.7, 6.0], [0.9, 0.9], color=PRIMARY, lw=1.2)
    ax1.annotate("", xy=(2.85, 3.5), xytext=(2.85, 0.9),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.0))
    ax1.annotate("", xy=(5.9, 3.5), xytext=(5.9, 0.9),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.0))
    ax1.text(0.2, 5.75, "EN 变化要等 CLK 变低才被采纳；EN=0 时与门把时钟关断",
             fontsize=8, color="#333333", va="center")
    ax1.set_title("时钟门控：用锁存器 + 与门关掉空闲模块的时钟", fontsize=10)

    rows = [
        {"name": "CLK", "kind": "levels",
         "levels": [(0, 1, 1), (1, 2, 0), (2, 3, 1), (3, 4, 0), (4, 5, 1), (5, 6, 0), (6, 7, 1), (7, 8, 0)],
         "xlabel": "时间（一个刻度 = 半个时钟周期）"},
        {"name": "EN", "kind": "levels", "levels": [(0, 0.5, 0), (0.5, 4.5, 1), (4.5, 8, 0)]},
        {"name": "GCLK", "kind": "levels",
         "levels": [(0, 2, 0), (2, 3, 1), (3, 4, 0), (4, 5, 1), (5, 8, 0)]},
    ]
    timing(ax2, rows, t_max=8,
           marks=[(1.0, "CLK 低：锁存器采纳 EN"), (5.0, "下一拍时钟被关断")])
    ax2.set_title("波形：EN 关掉后，GCLK 停在低电平", fontsize=10)
    return save(fig, "4.17", "clock-gating", output_dir)


def _ntc_tradeoff(output_dir: Path | None) -> Path:
    """8.5：近阈值工作点 V_DD = 0.32 V（V_TH = 0.3 V）相对超阈值的功耗与延迟权衡。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.15, 0.85])

    V = np.linspace(0.3, 1.0, 300)
    p_rel = V ** 2
    d_rel = 0.75 / (V - 0.25)
    ax1.plot(V, p_rel, color=PRIMARY, lw=2.0, label="功耗（相对）")
    ax1.plot(V, d_rel, color=SECONDARY, lw=2.0, label="延迟（相对）")
    ax1.axvline(0.3, color=GREY, ls="--", lw=1.0)
    ax1.text(0.305, 15.2, "$V_{TH}$ = 0.3 V", fontsize=8, color="#555555")
    ax1.plot([0.32], [0.32 ** 2], "o", color=PRIMARY, ms=6)
    ax1.plot([0.32], [0.75 / 0.07], "o", color=SECONDARY, ms=6)
    ax1.annotate("近阈值工作点：\n功耗约 1/10，延迟约 10 倍", xy=(0.34, 10.7), xytext=(0.42, 12.6),
                 fontsize=8.5, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_xlim(0.28, 1.02)
    ax1.set_ylim(0, 16)
    ax1.set_xlabel("电源电压 $V_{DD}$ (V)")
    ax1.set_ylabel("相对值（1.0 V 处 = 1）")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="center right", fontsize=8.5)
    ax1.set_title("近阈值计算：省 10 倍功耗，换 10 倍延迟", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.add_patch(plt_rect(0.3, 5.4, 9.4, 3.9, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
    ax2.text(0.7, 8.7, "适用：电池供电、可以慢一点", fontsize=9, color=GREEN)
    for k, txt in enumerate(["物联网传感器节点", "可穿戴设备", "长期待机、偶尔唤醒的芯片"]):
        ax2.text(0.7, 7.8 - k * 0.75, "- " + txt, fontsize=8.5, color="#333333")
    ax2.add_patch(plt_rect(0.3, 0.5, 9.4, 3.9, facecolor="#FDF0EC", edgecolor=SECONDARY, lw=1.2))
    ax2.text(0.7, 3.8, "不适用：延迟不能妥协", fontsize=9, color=SECONDARY)
    for k, txt in enumerate(["高性能 CPU / GPU", "实时控制环路", "需要高主频的加速器"]):
        ax2.text(0.7, 2.9 - k * 0.75, "- " + txt, fontsize=8.5, color="#333333")
    ax2.set_title("省电换速度：只在能接受慢的地方用", fontsize=10)
    return save(fig, "4.17", "ntc-tradeoff", output_dir)


AI_EDA_DOT = r"""
digraph aieda {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.10,0.05", fontsize=10];
  edge [color="#333333", penwidth=1.0, arrowsize=0.7, fontsize=9];

  rtl   [label="RTL 设计"];
  syn   [label="逻辑综合"];
  fp    [label="布图规划"];
  place [label="布局"];
  cts   [label="时钟树 CTS"];
  route [label="布线"];
  sign  [label="时序 / 功耗签核"];
  gds   [label="GDSII"];

  dse  [label="贝叶斯优化 PPA\n（设计空间探索）", shape=note, fillcolor="#FFF4E0", color="#E69F00"];
  rl   [label="强化学习自动布图 / 布局\n（Google Floorplanning RL）", shape=note, fillcolor="#FFF4E0", color="#E69F00"];
  cong [label="ML 预测拥塞", shape=note, fillcolor="#FFF4E0", color="#E69F00"];
  tim  [label="ML 加速时序分析", shape=note, fillcolor="#FFF4E0", color="#E69F00"];
  pwr  [label="ML 指导低功耗设计", shape=note, fillcolor="#FFF4E0", color="#E69F00"];

  rtl -> syn -> fp -> place -> cts -> route -> sign -> gds;
  dse  -> fp    [style=dashed, color="#E69F00", label="AI"];
  rl   -> place [style=dashed, color="#E69F00", label="AI"];
  pwr  -> cts   [style=dashed, color="#E69F00", label="AI"];
  cong -> route [style=dashed, color="#E69F00", label="AI"];
  tim  -> sign  [style=dashed, color="#E69F00", label="AI"];
}
"""


def _ai_eda_flow(output_dir: Path | None) -> Path:
    """9.1：设计流程各环节的 AI 介入点（虚线 = AI 辅助）。"""
    return save_dot(AI_EDA_DOT, "4.17", "ai-eda-flow", output_dir)


def _riscv_ecosystem(output_dir: Path | None) -> Path:
    """10.1：RISC-V 生态四层：指令集、处理器实现、SoC 平台、软件工具链。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.2)
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 4.9)
    ax.axis("off")
    layers = [
        ("指令集", "RISC-V：开源免费，无需授权费", ORANGE),
        ("处理器实现", "Rocket、BOOM、CVA6、VexRiscv", PRIMARY),
        ("SoC 平台", "Chipyard、OpenPiton", PRIMARY),
        ("软件与工具链", "GCC、LLVM、Linux 支持", GREEN),
    ]
    for i, (name, items, color) in enumerate(layers):
        y = 0.35 + i * 1.1
        ax.add_patch(plt_rect(0.3, y, 2.4, 0.85, facecolor=color, edgecolor=color, lw=1.0, alpha=0.18))
        ax.add_patch(plt_rect(0.3, y, 2.4, 0.85, facecolor="none", edgecolor=color, lw=1.2))
        ax.text(1.5, y + 0.42, name, ha="center", va="center", fontsize=9.5, color=color)
        ax.add_patch(plt_rect(2.9, y, 8.9, 0.85, facecolor="#FFFFFF", edgecolor=color, lw=1.0))
        ax.text(3.2, y + 0.42, items, va="center", fontsize=9, color="#333333")
    ax.annotate("", xy=(0.12, 4.45), xytext=(0.12, 0.35),
                arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.2))
    ax.text(12.4, 2.4, "越往上越接近应用", rotation=90, ha="center", va="center", fontsize=8.5, color="#555555")
    ax.set_title("RISC-V 生态：下层是基础，上层直接给用户用", fontsize=10)
    return save(fig, "4.17", "riscv-ecosystem", output_dir)


OPENROAD_DOT = r"""
digraph openroad {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.30;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.10,0.05", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75, fontsize=9];

  rtl   [label="RTL"];
  syn   [label="逻辑综合\nYosys"];
  fp    [label="布图规划\nOpenROAD"];
  place [label="布局"];
  cts   [label="CTS\n时钟树综合"];
  route [label="布线"];
  gds   [label="GDSII\nKLayout 导出"];

  pdk  [label="SkyWater 130nm PDK\n（开源标准单元库 / I/O 库）", shape=note, fillcolor="#FFF6CC", color="#E69F00"];
  goal [label="目标：24 小时内\n完成一颗芯片的设计", shape=note, fillcolor="#E8F5EE", color="#009E73"];

  rtl -> syn -> fp -> place -> cts -> route -> gds;
  pdk -> syn [style=dashed, color="#E69F00", label="工艺库"];
  gds -> goal [style=dotted, color="#009E73", label="交付"];
}
"""


def _openroad_flow(output_dir: Path | None) -> Path:
    """10.2：OpenROAD 开源 RTL-to-GDSII 流程（替换正文里的 ASCII 流程块）。"""
    return save_dot(OPENROAD_DOT, "4.17", "openroad-flow", output_dir)


def _arbiter_puf(output_dir: Path | None) -> Path:
    """11.2：Arbiter PUF 的两条对称路径、开关级与仲裁器，以及挑战-响应关系。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.8, width_ratios=[1.25, 0.85])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.15, 3.2, 1.4, 0.9, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax1.text(0.85, 3.65, "挑战 c\n(n 位)", ha="center", va="center", fontsize=8)
    ax1.plot([1.55, 2.0], [3.65, 3.65], color="#333333", lw=1.0)
    ax1.plot([2.0, 2.0], [1.75, 5.15], color="#333333", lw=1.0)
    ax1.annotate("", xy=(2.3, 5.15), xytext=(2.0, 5.15),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.annotate("", xy=(2.3, 1.75), xytext=(2.0, 1.75),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    for y in (4.9, 1.5):
        ax1.add_patch(plt_rect(2.3, y, 0.85, 0.5, facecolor="#CDEBDD", edgecolor=ACCENT, lw=1.0))
        ax1.add_patch(plt_rect(4.3, y, 0.85, 0.5, facecolor="#CDEBDD", edgecolor=ACCENT, lw=1.0))
    ax1.text(2.72, 5.65, "延迟单元", ha="center", fontsize=7.5, color=ACCENT)
    ax1.text(2.72, 1.15, "延迟单元", ha="center", fontsize=7.5, color=ACCENT)
    for x in (3.35, 5.35):
        ax1.add_patch(plt_rect(x, 2.2, 0.7, 2.75, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
        ax1.plot([x + 0.1, x + 0.6], [4.75, 2.4], color=ORANGE, lw=1.0, ls="--")
        ax1.plot([x + 0.1, x + 0.6], [2.4, 4.75], color=ORANGE, lw=1.0, ls="--")
    ax1.text(3.7, 5.5, "开关", ha="center", fontsize=7.5, color=ORANGE)
    ax1.text(5.7, 5.5, "开关", ha="center", fontsize=7.5, color=ORANGE)
    ax1.plot([3.15, 3.35], [5.15, 5.15], color="#333333", lw=1.0)
    ax1.plot([3.15, 3.35], [1.75, 1.75], color="#333333", lw=1.0)
    ax1.plot([4.05, 4.3], [5.15, 5.15], color="#333333", lw=1.0)
    ax1.plot([4.05, 4.3], [1.75, 1.75], color="#333333", lw=1.0)
    ax1.plot([5.15, 5.35], [5.15, 5.15], color="#333333", lw=1.0)
    ax1.plot([5.15, 5.35], [1.75, 1.75], color="#333333", lw=1.0)
    ax1.add_patch(plt_rect(6.5, 2.6, 1.7, 1.9, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.2))
    ax1.text(7.35, 3.55, "仲裁器\n谁先到？", ha="center", va="center", fontsize=8)
    ax1.annotate("", xy=(6.5, 4.1), xytext=(6.05, 5.15),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.annotate("", xy=(6.5, 3.0), xytext=(6.05, 1.75),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.add_patch(plt_rect(8.6, 3.15, 1.3, 0.8, facecolor="#FDF0EC", edgecolor=SECONDARY, lw=1.1))
    ax1.text(9.25, 3.55, "响应 r\n0 或 1", ha="center", va="center", fontsize=8)
    ax1.annotate("", xy=(8.6, 3.55), xytext=(8.2, 3.55),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.text(0.15, 7.05, "两条路径版图完全对称，工艺偏差让一条快几皮秒", fontsize=8.2, color="#333333", va="top")
    ax1.text(0.15, 6.65, "制造后先后顺序就固定下来，像芯片的指纹", fontsize=8.2, color="#333333", va="top")
    ax1.set_title("Arbiter PUF：两条路径赛跑，谁先到就输出谁", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    rows = [("挑战 c", "响应 r"), ("0011", "1"), ("0101", "0"), ("1110", "1"), ("0000", "1")]
    for i, (c, r) in enumerate(rows):
        y = 9.0 - i * 1.25
        ax2.add_patch(plt_rect(0.4, y - 0.45, 3.6, 0.9, facecolor="#EAF2F8" if i else "#D6E4F5",
                               edgecolor=PRIMARY, lw=1.0))
        ax2.add_patch(plt_rect(4.8, y - 0.45, 2.4, 0.9, facecolor="#FDF0EC" if i else "#F6D5D5",
                               edgecolor=SECONDARY, lw=1.0))
        ax2.text(2.2, y, c, ha="center", va="center", fontsize=9, family="monospace" if i else None)
        ax2.text(6.0, y, r, ha="center", va="center", fontsize=9)
        if i:
            ax2.annotate("", xy=(4.8, y), xytext=(4.0, y),
                         arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax2.text(5.0, 2.6, "同一颗芯片：重复上电\n同一挑战响应一致（可靠性）", ha="center", fontsize=8, color="#333333")
    ax2.text(5.0, 0.9, "换一颗芯片：同样挑战\n可能给出不同响应（唯一性）", ha="center", fontsize=8, color=PRIMARY)
    ax2.set_title("挑战-响应：像指纹一样的查表", fontsize=10)
    return save(fig, "4.17", "arbiter-puf", output_dir)


def _side_channel(output_dir: Path | None) -> Path:
    """11.3：AES 功耗轨迹（SPA）、差分功耗分析（DPA）与掩码后的对比（合成数据）。"""
    fig, axes = panel_grid(3, ncols=1, width=7.6, height=2.2)

    rng = np.random.default_rng(7)
    n_rounds, per = 10, 16
    t = np.arange(n_rounds * per)
    hw = np.tile(np.array([3, 7, 2, 5, 8, 4, 6, 1, 7, 3, 5, 2, 8, 6, 4, 1]), n_rounds)
    raw = 0.25 + 0.08 * hw + rng.normal(0, 0.015, t.size)
    axes[0].plot(t, raw, color=PRIMARY, lw=1.0)
    axes[0].fill_between(t, 0, raw, color=PRIMARY, alpha=0.12, lw=0)
    axes[0].set_ylabel("功耗（相对）")
    axes[0].set_title("无防护：SPA 直接看功耗轨迹，每个尖峰对应一次运算，高低与密钥有关",
                      fontsize=9.5)
    axes[0].set_xlim(0, t.size)

    noise = rng.normal(0, 0.03, t.size)
    peak = 0.5 * np.exp(-((t - 42) / 1.1) ** 2)
    axes[1].plot(t, noise, color=GREY, lw=0.9, label="错误密钥猜测")
    axes[1].plot(t, noise + peak, color=SECONDARY, lw=1.2, label="正确密钥猜测")
    axes[1].set_ylabel("差分幅值")
    axes[1].set_title("DPA：按猜测密钥分组相减，正确密钥在对应时刻冒出差分峰", fontsize=9.5)
    axes[1].set_xlim(0, t.size)
    axes[1].legend(frameon=False, loc="upper right", fontsize=8, ncol=2)

    masked = 0.45 + rng.normal(0, 0.05, t.size)
    axes[2].plot(t, masked, color=GREEN, lw=1.0)
    axes[2].fill_between(t, 0, masked, color=GREEN, alpha=0.12, lw=0)
    axes[2].set_ylabel("功耗（相对）")
    axes[2].set_xlabel("时间（10 个轮次，每轮 16 次 S 盒运算）")
    axes[2].set_title("掩码后：中间值被随机数掩盖，尖峰被抹平，与密钥脱钩", fontsize=9.5)
    axes[2].set_xlim(0, t.size)
    return save(fig, "4.17", "side-channel", output_dir)


def _soft_error(output_dir: Path | None) -> Path:
    """12.1：粒子击中 SRAM 存储节点导致翻转，以及软错误瞬态波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.7, width_ratios=[1.15, 0.85])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.add_patch(plt_rect(1.2, 3.3, 2.2, 1.0, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.1))
    ax1.text(2.3, 3.8, "反相器 1", ha="center", va="center", fontsize=8)
    ax1.add_patch(plt_rect(5.6, 3.3, 2.2, 1.0, facecolor="#DCE7F4", edgecolor=PRIMARY, lw=1.1))
    ax1.text(6.7, 3.8, "反相器 2", ha="center", va="center", fontsize=8)
    ax1.plot([3.4, 3.4, 8.4, 8.4], [3.8, 5.0, 5.0, 3.8], color="#333333", lw=1.0)
    ax1.plot([8.4, 7.8], [3.8, 3.8], color="#333333", lw=1.0)
    ax1.text(4.9, 5.25, "节点 Q", ha="center", fontsize=8, color=PRIMARY)
    ax1.plot([5.6, 5.6, 1.0, 1.0], [3.8, 2.3, 2.3, 3.8], color="#333333", lw=1.0)
    ax1.plot([1.0, 1.2], [3.8, 3.8], color="#333333", lw=1.0)
    ax1.text(4.9, 1.9, "节点 QB", ha="center", fontsize=8, color=SECONDARY)
    ax1.plot([1.8, 4.2], [0.4, 2.9], color=ORANGE, lw=2.2, ls="--")
    ax1.annotate("", xy=(4.2, 2.9), xytext=(3.6, 2.36),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    ax1.text(0.2, 0.3, "高能粒子（宇宙射线 / α 粒子）", fontsize=8, color=ORANGE, va="bottom")
    ax1.text(0.2, 6.9, "粒子沿途电离出电荷，被节点 Q 的电容收集；", fontsize=8.2, color="#333333", va="top")
    ax1.text(0.2, 6.45, "收集电荷超过临界电荷 $Q_{crit}$，Q 就被顶成 1", fontsize=8.2, color="#333333", va="top")
    ax1.set_title("软错误：一个存储单元被粒子击中", fontsize=10)

    t = np.linspace(0, 1000, 600)
    q = np.where(t < 400, 0.0, 1.0)
    ax2.plot(t, q, color=PRIMARY, lw=2.0, label="节点 Q")
    ax2.plot(t, 1 - q, color=SECONDARY, lw=2.0, label="节点 QB")
    ax2.axvline(400, color=GREY, ls="--", lw=1.0)
    ax2.annotate("粒子击中：Q 从 0 被顶成 1", xy=(400, 0.55), xytext=(430, 0.62), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(520, 0.15, "翻转只要几十到几百 ps", fontsize=8, color="#555555")
    ax2.text(520, -0.28, "单元没坏，但错误值一直保留到被重写", fontsize=8, color="#555555")
    ax2.set_xlim(0, 1000)
    ax2.set_ylim(-0.45, 1.25)
    ax2.set_yticks([0, 1], ["0", "1"])
    ax2.set_xlabel("时间 (ps)")
    ax2.set_ylabel("存储节点逻辑值")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="center left", fontsize=8.5)
    ax2.set_title("存储值翻转后保持，直到重新写入", fontsize=10)
    return save(fig, "4.17", "soft-error", output_dir)


def _tmr_vote(output_dir: Path | None) -> Path:
    """12.2：三模冗余（TMR）多数表决：三个模块中一个出错，输出仍然正确。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6, width_ratios=[1.2, 0.8])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.2, 3.0, 1.3, 0.9, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax1.text(0.85, 3.45, "输入", ha="center", va="center", fontsize=8.5)
    mods = [("模块 A", 5.4, GREEN, "模块 A"), ("模块 B", 3.0, SECONDARY, "模块 B（错值）"),
            ("模块 C", 0.6, GREEN, "模块 C")]
    for _, y, color, label in mods:
        ax1.add_patch(plt_rect(2.2, y, 2.1, 1.0, facecolor="#DCE7F4", edgecolor=color, lw=1.2))
        ax1.text(3.25, y + 0.5, label, ha="center", va="center", fontsize=8,
                 color=SECONDARY if color == SECONDARY else "#000000")
        ax1.annotate("", xy=(2.2, y + 0.5), xytext=(1.5, 3.45),
                     arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.add_patch(plt_rect(5.6, 2.1, 1.9, 2.4, facecolor="#FDF2E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(6.55, 3.3, "多数表决\n取 2 个以上\n相同的值", ha="center", va="center", fontsize=8)
    for _, y, _, _ in mods:
        ax1.annotate("", xy=(5.6, 3.3), xytext=(4.3, y + 0.5),
                     arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.add_patch(plt_rect(8.1, 3.0, 1.5, 0.9, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.1))
    ax1.text(8.85, 3.45, "输出", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(8.1, 3.45), xytext=(7.5, 3.45),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.0))
    ax1.set_title("三模冗余：三个模块算同一件事，再多数表决", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    rows = [("模块状态", "表决结果"),
            ("3 对 0 错", "正确"),
            ("2 对 1 错", "正确（容错）"),
            ("2 错 1 对", "失效")]
    for i, (a, b) in enumerate(rows):
        y = 8.6 - i * 2.0
        face = "#FFFFFF" if i == 0 else ("#E8F5EE" if i in (1, 2) else "#FDF0EC")
        ax2.add_patch(plt_rect(0.3, y - 0.65, 4.6, 1.3, facecolor=face, edgecolor="#888888", lw=1.0))
        ax2.add_patch(plt_rect(5.1, y - 0.65, 4.4, 1.3, facecolor=face, edgecolor="#888888", lw=1.0))
        ax2.text(2.6, y, a, ha="center", va="center", fontsize=8.5, weight="bold" if i == 0 else "normal")
        ax2.text(7.3, y, b, ha="center", va="center", fontsize=8.5, weight="bold" if i == 0 else "normal")
    ax2.text(5.0, 0.6, "代价：三倍面积、三倍功耗", ha="center", fontsize=8.5, color="#555555")
    ax2.set_title("什么时候还能算对", fontsize=10)
    return save(fig, "4.17", "tmr-vote", output_dir)
