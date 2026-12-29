"""4.18 ESD 保护设计：HBM/CDM 模型与波形、GGNMOS 回跳与保护网络。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.18"]


def _line(ax, x0, y0, x1, y1, color="#333333", lw=1.3, style="-"):
    ax.plot([x0, x1], [y0, y1], color=color, linewidth=lw, linestyle=style)


def _ground(ax, x, y):
    _line(ax, x, y, x, y - 0.35)
    for i, half in enumerate((0.35, 0.23, 0.12)):
        yy = y - 0.35 - i * 0.13
        _line(ax, x - half, yy, x + half, yy)


def _resistor(ax, x0, y0, x1, y1, color="#333333"):
    if abs(y1 - y0) < 1e-6:
        n = 6
        xs = np.linspace(x0, x1, n + 1)
        amp = 0.22
        yy = [y0 + (amp if i % 2 == 0 else -amp) for i in range(1, n)]
        ax.plot([x0] + list(xs[1:-1]) + [x1], [y0] + yy + [y1], color=color, linewidth=1.3)
    else:
        n = 6
        ys = np.linspace(y0, y1, n + 1)
        amp = 0.22
        xx = [x0 + (amp if i % 2 == 0 else -amp) for i in range(1, n)]
        ax.plot([x0] + xx + [x1], [y0] + list(ys[1:-1]) + [y1], color=color, linewidth=1.3)


def _diode(ax, x, y, direction="up", color="#333333"):
    from matplotlib.patches import Polygon

    if direction == "up":
        tri = [(x - 0.32, y), (x + 0.32, y), (x, y + 0.5)]
        bar = [(x - 0.32, y + 0.5), (x + 0.32, y + 0.5)]
    else:
        tri = [(x - 0.32, y), (x + 0.32, y), (x, y - 0.5)]
        bar = [(x - 0.32, y - 0.5), (x + 0.32, y - 0.5)]
    ax.add_patch(Polygon(tri, closed=True, facecolor=color, edgecolor=color))
    _line(ax, bar[0][0], bar[0][1], bar[1][0], bar[1][1], color=color, lw=2.0)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                facecolor=fc, edgecolor=ec, linewidth=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)


def _hbm_model(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0.2, 6.4)
    ax.axis("off")

    _line(ax, 1, 1, 9, 1)
    _line(ax, 1, 5, 9, 5)
    _line(ax, 1, 1, 1, 2.6)
    _line(ax, 1, 3.4, 1, 5)
    _line(ax, 0.55, 3.4, 1.45, 3.4, lw=2.2)
    _line(ax, 0.55, 2.6, 1.45, 2.6, lw=2.2)
    ax.text(1.65, 3.0, "$C=100$ pF", fontsize=9, va="center")

    _line(ax, 1, 5, 4.0, 5)
    _line(ax, 4.6, 5, 5.2, 5)
    _line(ax, 4.0, 5, 4.55, 5.3)
    ax.text(4.2, 5.45, "放电开关", fontsize=8, ha="center")

    _resistor(ax, 5.2, 5, 6.8, 5)
    ax.text(6.0, 5.45, "$R=1.5$ kΩ", fontsize=9, ha="center")

    _line(ax, 6.8, 5, 9, 5)
    _line(ax, 9, 5, 9, 3.6)
    _line(ax, 9, 2.4, 9, 1)
    _box(ax, 8.3, 2.4, 1.4, 1.2, "DUT", "#FFF4E0", SECONDARY)
    ax.set_title("HBM：100 pF + 1.5 kΩ", fontsize=11)


def _cdm_model(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0.2, 6.4)
    ax.axis("off")

    _box(ax, 2.8, 3.6, 4.4, 1.8, "芯片自身带电", "#FFF4E0", SECONDARY)
    _line(ax, 5.0, 3.6, 5.0, 3.1)
    _line(ax, 4.55, 3.1, 5.45, 3.1, lw=2.2)
    _line(ax, 4.55, 2.75, 5.45, 2.75, lw=2.2)
    _line(ax, 5.0, 2.75, 5.0, 1.9)
    _ground(ax, 5.0, 1.9)
    ax.text(5.6, 2.95, "$C=1\\sim10$ pF", fontsize=9, va="center")

    _line(ax, 7.2, 4.5, 7.7, 4.5)
    _resistor(ax, 7.7, 4.5, 8.9, 4.5)
    ax.text(8.3, 4.9, "$R\\approx1$ Ω", fontsize=9, ha="center")
    _line(ax, 8.9, 4.5, 9.4, 4.5)
    _line(ax, 9.4, 4.5, 9.4, 1.9)
    _ground(ax, 9.4, 1.9)
    ax.set_title("CDM：芯片电容 + 约 1 Ω", fontsize=11)


def _hbm_wave(ax):
    t = np.linspace(0, 500, 800)
    i = 1.33 * np.exp(-t / 150.0)
    ax.plot(t, i, color=PRIMARY)
    ax.fill_between(t, 0, i, color=PRIMARY, alpha=0.15)
    ax.plot([150], [1.33 * np.exp(-1)], "o", color=SECONDARY)
    ax.annotate("τ = 150 ns（降到 37%）", xy=(150, 1.33 * np.exp(-1)),
                xytext=(210, 0.95), fontsize=8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("放电电流 (A)")
    ax.set_title("2 kV HBM 电流：峰值 1.33 A", fontsize=10)
    ax.set_xlim(0, 500)
    ax.set_ylim(0, 1.5)
    ax.grid(True, linestyle="--")


def _cdm_wave(ax):
    t = np.linspace(0, 5, 800)
    i = 20.0 * np.exp(-t / 1.0)
    ax.plot(t, i, color=SECONDARY)
    ax.fill_between(t, 0, i, color=SECONDARY, alpha=0.15)
    ax.plot([1.0], [20.0 * np.exp(-1)], "o", color=PRIMARY)
    ax.annotate("τ ≈ 1 ns", xy=(1.0, 20.0 * np.exp(-1)),
                xytext=(1.8, 13.0), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("放电电流 (A)")
    ax.set_title("CDM 电流：几十安、纳秒级", fontsize=10)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 23)
    ax.grid(True, linestyle="--")


def _snapback(ax):
    x = [0, 6.9, 7.0, 3.4, 9.4]
    y = [0, 0.02, 0.06, 0.10, 1.55]
    ax.plot(x, y, color=PRIMARY, linewidth=2.0)
    ax.plot([6.9], [0.02], "o", color=SECONDARY)
    ax.plot([3.4], [0.10], "o", color=ACCENT)
    ax.plot([9.4], [1.55], "o", color=OKABE_ITO["reddish_purple"])

    ax.annotate("$V_{t1}$ 触发", xy=(6.9, 0.02), xytext=(6.0, 0.75),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("$V_{hold}$ 维持", xy=(3.4, 0.10), xytext=(1.4, 0.75),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax.annotate("$I_{t2}$ 二次击穿", xy=(9.4, 1.55), xytext=(6.4, 1.85),
                fontsize=9, color=OKABE_ITO["reddish_purple"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["reddish_purple"], lw=1.0))
    ax.text(1.2, 0.28, "截止", fontsize=9)
    ax.text(3.3, 0.42, "回跳", fontsize=9)
    ax.text(7.4, 1.28, "维持区", fontsize=9)
    ax.set_xlabel("漏源电压 $V_{DS}$ (V)")
    ax.set_ylabel("漏极电流 $I_{DS}$ (A)")
    ax.set_title("GGNMOS 的 snapback：先触发、再回跳、后热失控", fontsize=10)
    ax.set_xlim(0, 10.8)
    ax.set_ylim(0, 2.0)
    ax.grid(True, linestyle="--")


def _network(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    _line(ax, 0.5, 6.2, 9.7, 6.2, color=PRIMARY, lw=2.0)
    _line(ax, 0.5, 0.8, 9.7, 0.8, color="#444444", lw=2.0)
    ax.text(0.6, 6.42, "VDD 电源轨", fontsize=9, color=PRIMARY)
    ax.text(0.6, 0.35, "GND 地轨", fontsize=9, color="#444444")

    _box(ax, 0.4, 3.1, 1.4, 1.0, "I/O 引脚", "#FFF4E0", SECONDARY)
    node_x = 2.4
    _line(ax, 1.8, 3.6, node_x, 3.6)

    _line(ax, node_x, 3.6, node_x, 5.0)
    _diode(ax, node_x, 5.0, "up")
    _line(ax, node_x, 5.5, node_x, 6.2)
    ax.text(node_x - 0.2, 5.25, "上二极管", fontsize=8, color=PRIMARY, ha="right")

    _line(ax, node_x, 3.6, node_x, 2.5)
    _diode(ax, node_x, 2.5, "down")
    _line(ax, node_x, 2.0, node_x, 0.8)
    ax.text(node_x - 0.2, 2.1, "下二极管", fontsize=8, color="#444444", ha="right")

    _line(ax, node_x, 3.6, 4.05, 3.6)
    _line(ax, 4.05, 3.6, 4.05, 2.6)
    _box(ax, 3.5, 1.2, 1.1, 1.4, "主保护\nGGNMOS", "#E8F5EE", ACCENT)
    _line(ax, 4.05, 1.2, 4.05, 0.8)

    _line(ax, 4.6, 3.6, 5.4, 3.6)
    _resistor(ax, 5.4, 3.6, 6.7, 3.6)
    ax.text(6.05, 4.0, "$R_{iso}$", fontsize=9, ha="center")
    _line(ax, 6.7, 3.6, 6.9, 3.6)
    _box(ax, 6.9, 3.0, 1.8, 1.2, "核心电路", "#EAF2F8", PRIMARY)

    _line(ax, 6.9, 3.6, 6.9, 2.2)
    _box(ax, 6.45, 1.2, 0.9, 1.0, "次级\n钳位", "#F5E6F0", OKABE_ITO["reddish_purple"])
    _line(ax, 6.9, 1.2, 6.9, 0.8)

    _box(ax, 8.9, 2.3, 0.9, 3.2, "电源\n钳位", "#EEEEEE", "#777777")
    _line(ax, 9.35, 5.5, 9.35, 6.2)
    _line(ax, 9.35, 2.3, 9.35, 0.8)

    ax.annotate("", xy=(3.5, 2.4), xytext=(2.6, 3.3),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8,
                                linestyle="--", connectionstyle="arc3,rad=-0.25"))
    ax.text(2.55, 2.78, "主泄放", fontsize=8, color=SECONDARY, rotation=-45)
    ax.set_title("I/O 保护网络：上/下二极管、主保护、隔离电阻与电源钳位", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.18）：公式配图、算例配图与清单补图
# ---------------------------------------------------------------------------

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    heatmap,
    panel_grid,
    plt_rect,
    save,
)


def _poly(ax, pts, color="#333333", lw=1.3, ls="-", z=3):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, ls=ls, zorder=z,
            solid_capstyle="round")


def _poly_arrow(ax, pts, color=PRIMARY, lw=1.7, ls="-", z=4):
    """折线路径，末端带箭头。"""
    if len(pts) > 2:
        _poly(ax, pts[:-1], color=color, lw=lw, ls=ls, z=z)
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0), zorder=z)


def _cap(ax, x, y_top, y_bot, color="#333333", label=None):
    """竖直电容：两块水平极板 + 上下引线。"""
    mid = (y_top + y_bot) / 2
    _poly(ax, [(x, y_top), (x, mid + 0.14)], color=color)
    _poly(ax, [(x, mid - 0.14), (x, y_bot)], color=color)
    _line(ax, x - 0.32, mid + 0.14, x + 0.32, mid + 0.14, color=color, lw=2.2)
    _line(ax, x - 0.32, mid - 0.14, x + 0.32, mid - 0.14, color=color, lw=2.2)
    if label:
        ax.text(x + 0.42, mid, label, fontsize=9, va="center")


def _zener(ax, x, y, color="#333333"):
    """竖直齐纳/TVS 符号（阴极在上）。"""
    _diode(ax, x, y, "up", color=color)
    _line(ax, x - 0.32, y + 0.5, x - 0.46, y + 0.64, color=color, lw=1.8)
    _line(ax, x + 0.32, y + 0.5, x + 0.46, y + 0.36, color=color, lw=1.8)


def _damage_types(output_dir: Path | None) -> Path:
    """2.2：三类 ESD 损伤按“放电能量”与“失效显现时间”定位。"""
    from matplotlib.patches import Circle

    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    ax.set_xlim(-1.3, 10.4)
    ax.set_ylim(0.2, 10.2)
    ax.axis("off")
    _poly_arrow(ax, [(0.2, 0.9), (9.9, 0.9)], color="#333333", lw=1.2)
    _poly_arrow(ax, [(0.2, 0.9), (0.2, 9.5)], color="#333333", lw=1.2)
    ax.text(9.9, 0.35, "单次放电能量（低 $\\to$ 高）", ha="right", fontsize=9.5)
    ax.text(-0.1, 9.4, "失效显现时间", ha="center", fontsize=9.5, rotation=90, va="top")
    for y, lab in ((8.6, "立即"), (5.4, "数天~数周"), (2.4, "数月~数年")):
        ax.text(0.05, y, lab, ha="right", va="center", fontsize=8.5, color="#555555")
    for x, lab in ((2.2, "低"), (5.4, "中"), (8.4, "高")):
        ax.text(x, 0.45, lab, ha="center", va="center", fontsize=8.5, color="#555555")

    cases = [
        (8.2, 8.6, "硬损伤", "Hard Failure", "栅氧击穿、金属熔断\n结烧毁、热穿透", SECONDARY, (8.2, 6.7)),
        (5.4, 5.4, "软损伤", "Soft Failure", "参数漂移、时序余量变小\n功能测试可能仍通过", ORANGE, (5.4, 3.5)),
        (2.6, 2.4, "潜在损伤", "Latent Failure", "局部缺陷长期累积\n寿命缩短、后期失效", PRIMARY, (4.6, 2.4)),
    ]
    for x, y, name, en, desc, color, (tx, ty) in cases:
        ax.add_patch(Circle((x, y), 1.15, facecolor=color, alpha=0.18, edgecolor=color, lw=1.4))
        ax.text(x, y + 0.22, name, ha="center", va="center", fontsize=9.5, color=color)
        ax.text(x, y - 0.36, en, ha="center", va="center", fontsize=7.5, color="#444444")
        ha = "left" if name == "潜在损伤" else "center"
        ax.text(tx, ty, desc, ha=ha, va="center", fontsize=8.2, color="#333333")
    ax.annotate("能量越大、显现越快：\n立即烧毁的硬损伤", xy=(8.0, 9.4), xytext=(4.6, 9.2), fontsize=8.5,
                color=SECONDARY, ha="center",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("三类 ESD 损伤：能量越大坏得越快，潜在损伤最隐蔽", fontsize=10)
    return save(fig, "4.18", "esd-damage-types", output_dir)


def _clamp_intuition(output_dir: Path | None) -> Path:
    """2.3：旁路与钳位——引脚电压波形（无保护/有保护）与电流去向。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.15, 1.0])
    t = np.linspace(0, 400, 900)
    v_open = 12 * (1 - np.exp(-t / 30.0))
    v_clamp = np.where(
        t < 6, 7 * t / 6.0,
        np.where(t < 10, 7 - 3 * (t - 6) / 4.0, 4 * np.exp(-(t - 10) / 150.0)),
    )
    ax1.plot(t, v_open, color=SECONDARY, lw=1.8)
    ax1.plot(t, v_clamp, color=PRIMARY, lw=1.8)
    ax1.axhline(8.0, color=PURPLE, ls="--", lw=1.1)
    ax1.text(398, 8.25, "$V_{BD}$ = 8 V（栅氧击穿）", ha="right", fontsize=8.5, color=PURPLE)
    ax1.text(330, 12.55, "无保护：冲过 $V_{BD}$", ha="right", fontsize=8.2, color=SECONDARY)
    ax1.text(330, 2.2, "有保护：触发后钳位", ha="right", fontsize=8.2, color=PRIMARY)
    ax1.annotate("$V_{trigger}$ = 7 V 先导通", xy=(6, 7), xytext=(85, 9.6), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("回跳到 $V_{hold}$ = 4 V", xy=(12, 3.9), xytext=(95, 5.3), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("约 33 ns 越过 8 V\n→ 栅氧击穿", xy=(33, 8.0), xytext=(150, 10.7), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 400)
    ax1.set_ylim(0, 13.6)
    ax1.set_xlabel("时间 (ns)")
    ax1.set_ylabel("引脚电压 (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("保护器件抢在被保护电路之前导通", fontsize=10)

    ax2.set_xlim(0, 10.4)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.text(0.2, 5.85, "同一股 1.33 A 静电电流往哪走", fontsize=9, color="#333333")
    ax2.text(0.2, 4.75, "无保护", fontsize=9, color="#333333")
    ax2.add_patch(plt_rect(1.9, 4.25, 7.8, 0.72, facecolor=SECONDARY, alpha=0.75, edgecolor=SECONDARY))
    ax2.text(5.8, 4.61, "全部流进核心电路 1.33 A → 烧毁", ha="center", va="center", fontsize=8.5, color="white")
    ax2.text(0.2, 2.55, "有保护", fontsize=9, color="#333333")
    ax2.add_patch(plt_rect(1.9, 2.05, 7.74, 0.72, facecolor=GREEN, alpha=0.8, edgecolor=GREEN))
    ax2.text(5.7, 2.41, "保护器件旁路 1.32 A（走另一条路）", ha="center", va="center", fontsize=8.5, color="white")
    ax2.add_patch(plt_rect(9.64, 2.05, 0.06, 0.72, facecolor=SECONDARY, edgecolor=SECONDARY))
    ax2.annotate("核心电路只剩 10 mA", xy=(9.67, 2.05), xytext=(6.2, 1.15), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.2, 0.45, "旁路 = 给电流修一条平时不通、过压时低阻的路", fontsize=8.5, color="#555555")
    ax2.set_title("旁路：把电流引走，核心只喝到残流", fontsize=10)
    return save(fig, "4.18", "esd-clamp-intuition", output_dir)


def _hbm_levels(output_dir: Path | None) -> Path:
    """3.1：HBM 等级要求与峰值电流随静电电压线性增长。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])
    apps = [("消费电子", 2, 2), ("工业控制", 4, 4), ("汽车电子", 4, 8), ("军用/航天", 4, 8)]
    for i, (name, lo, hi) in enumerate(apps):
        if lo == hi:
            ax1.barh(i, 0.6, left=lo - 0.3, height=0.42, color=PRIMARY, alpha=0.8, edgecolor=PRIMARY)
            ax1.text(lo + 0.55, i, "$\\pm$%d kV" % hi, va="center", fontsize=8.5)
        else:
            ax1.barh(i, hi - lo, left=lo, height=0.42, color=SKY, alpha=0.85, edgecolor=PRIMARY)
            ax1.text(hi + 0.3, i, "$\\pm$%d~%d kV" % (lo, hi), va="center", fontsize=8.5)
    ax1.set_yticks(range(4), [a[0] for a in apps])
    ax1.set_xlim(0, 12.5)
    ax1.set_xlabel("HBM 耐受等级 (kV)")
    ax1.set_title("不同应用的 HBM 等级要求", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    v = np.linspace(0, 8000, 200)
    ax2.plot(v / 1000, v / 1500, color=PRIMARY, lw=1.8, label="$I_{peak}=V_{ESD}/1500\\ \\Omega$")
    for kv, off in ((2, (14, 10)), (4, (10, -20)), (8, (-96, 12))):
        ax2.plot([kv], [kv * 1000 / 1500], "o", color=SECONDARY, ms=6)
        ax2.annotate("%d kV $\\to$ %.2f A" % (kv, kv * 1000 / 1500), xy=(kv, kv * 1000 / 1500),
                     xytext=off, textcoords="offset points", fontsize=8.5, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax2.set_xlim(0, 9)
    ax2.set_ylim(0, 6.2)
    ax2.set_xlabel("静电电压 $V_{ESD}$ (kV)")
    ax2.set_ylabel("峰值电流 $I_{peak}$ (A)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8)
    ax2.set_title("电压越高电流越大：2 kV 对应 1.33 A", fontsize=10)
    return save(fig, "4.18", "esd-hbm-levels", output_dir)


def _mm_oscillation(output_dir: Path | None) -> Path:
    """3.2：MM 的 LC 振荡波形与同电压 HBM 对比（C=200 pF，L=1 μH 示意）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    t = np.linspace(0, 300, 1600)
    period = 2 * np.pi * np.sqrt(1e-6 * 200e-12) * 1e9  # 约 89 ns
    i_mm = 2.83 * np.exp(-t / 80.0) * np.cos(2 * np.pi * t / period)
    i_hbm = 1.33 * np.exp(-t / 150.0)
    ax.plot(t, i_mm, color=SECONDARY, lw=1.6, label="200 V MM：振荡，峰值约 2.8 A")
    ax.plot(t, i_hbm, color=PRIMARY, lw=1.6, ls="--", label="2 kV HBM：单极性，峰值 1.33 A")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.annotate("正负交替：$I_{peak,MM}\\approx V_{ESD}\\sqrt{C/L}$", xy=(44, -1.9), xytext=(95, -2.6),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(150, 2.35, "C = 200 pF、L = 1 μH（示意）：周期约 89 ns", fontsize=8.5, color="#333333")
    ax.text(150, 1.85, "同是 200 V，HBM 只有 0.13 A，MM 约为其 20 倍", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 300)
    ax.set_ylim(-3.2, 3.2)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("放电电流 (A)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.set_title("机器模型：几乎没有电阻，于是来回振荡、峰值更高", fontsize=10)
    return save(fig, "4.18", "esd-mm-oscillation", output_dir)


def _iec_waveform(output_dir: Path | None) -> Path:
    """3.4：IEC 61000-4-2 8 kV 波形：快初始脉冲 + 较慢指数尾，峰值约 24 A。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    t = np.linspace(0, 200, 2400)
    spike = (1 - np.exp(-t / 0.35)) * np.exp(-t / 9.0)
    spike = spike / spike.max() * 24.2
    tail = (1 - np.exp(-t / 12.0)) * np.exp(-t / 70.0)
    tail = tail / tail.max() * 12.0
    i = np.maximum(spike, tail)
    ax.plot(t, i, color=SECONDARY, lw=1.8, label="8 kV IEC：峰值约 24.2 A")
    ax.plot(t, 1.33 * np.exp(-t / 150.0), color=PRIMARY, lw=1.5, ls="--", label="2 kV HBM：峰值 1.33 A")
    ax.plot([1.1], [24.2], "o", color=SECONDARY, ms=6)
    ax.annotate("上升时间 < 1 ns\n$I_{peak}\\approx 8000/330\\approx 24.2$ A", xy=(1.1, 24.2), xytext=(24, 20.5),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("较慢的指数尾\n（约 80 ns 量级）", xy=(70, 2.6), xytext=(92, 7.5), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(120, 17.5, "接触放电 $\\pm$8 kV，空气放电 $\\pm$15 kV", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 27)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("放电电流 (A)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="center right", fontsize=8)
    ax.set_title("系统级 ESD：两个阶段，先快后慢，电流比 HBM 大一个量级", fontsize=10)
    return save(fig, "4.18", "esd-iec-waveform", output_dir)


def _hbm_example(output_dir: Path | None) -> Path:
    """算一遍：2 kV HBM 的等效电路与电流曲线，标出 1.33 A、150 ns、0.2 mJ。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.15, 1.05])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.2, 6.6)
    ax1.axis("off")
    _line(ax1, 1.2, 5.0, 2.9, 5.0)
    _line(ax1, 3.5, 5.0, 6.7, 5.0)
    _line(ax1, 2.9, 5.0, 3.45, 5.32, lw=1.6)
    ax1.text(3.2, 5.62, "开关", fontsize=8.5, ha="center")
    _line(ax1, 1.2, 3.8, 1.2, 5.0)
    _line(ax1, 1.2, 2.4, 1.2, 1.1)
    _line(ax1, 0.85, 3.8, 1.55, 3.8, lw=2.2)
    _line(ax1, 0.85, 3.1, 1.55, 3.1, lw=2.2)
    ax1.text(1.75, 3.45, "C = 100 pF\n先充到 2 kV", fontsize=8.5, va="center")
    _ground(ax1, 1.2, 1.1)
    _resistor(ax1, 3.5, 5.0, 5.3, 5.0)
    ax1.text(4.4, 5.5, "R = 1.5 kΩ", fontsize=8.5, ha="center")
    _box(ax1, 5.9, 3.4, 1.6, 1.2, "被测芯片\nDUT", "#FFF4E0", SECONDARY)
    _line(ax1, 6.7, 5.0, 6.7, 4.6)
    _line(ax1, 6.7, 3.4, 6.7, 1.1)
    _ground(ax1, 6.7, 1.1)
    ax1.text(5.0, 2.4, "$I_{peak}=V_{ESD}/R=2000/1500\\approx1.33$ A", fontsize=8.8, ha="center")
    ax1.text(5.0, 1.75, "$\\tau=RC=1500\\times100$ pF $=150$ ns", fontsize=8.8, ha="center")
    ax1.set_title("2 kV HBM 等效电路", fontsize=10)

    t = np.linspace(0, 600, 800)
    i = 1.33 * np.exp(-t / 150.0)
    ax2.plot(t, i, color=PRIMARY, lw=1.8)
    ax2.fill_between(t, 0, i, color=PRIMARY, alpha=0.18)
    ax2.plot([150], [1.33 * np.exp(-1)], "o", color=SECONDARY, ms=6)
    ax2.annotate("$\\tau$ = 150 ns 时剩 0.49 A（37%）", xy=(150, 0.49), xytext=(205, 0.95), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(300, 1.20, "曲线下面积 = 总电荷\n$Q=CV=0.2\\ \\mu$C", fontsize=8.5, color=PRIMARY)
    ax2.text(320, 0.58, "$E=\\frac{1}{2}CV^2=0.2$ mJ\n平均功率 $\\approx E/\\tau\\approx1.3$ kW",
             fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 600)
    ax2.set_ylim(0, 1.55)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("放电电流 (A)")
    ax2.grid(True, ls="--")
    ax2.set_title("1.33 A 峰值、150 ns 拖尾、0.2 mJ 能量", fontsize=10)
    return save(fig, "4.18", "esd-hbm-example", output_dir)


def _tvs_clamp(output_dir: Path | None) -> Path:
    """4.1：TVS 导轨钳位接法：上/下导向二极管 + 轨间 TVS（替换原英文 PNG）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(-2.5, 6.9)
    ax.axis("off")
    _line(ax, 1.6, 5.8, 8.6, 5.8, color=PRIMARY, lw=2.0)
    _line(ax, 1.6, 0.9, 8.6, 0.9, color="#444444", lw=2.0)
    ax.text(1.7, 6.05, "VDD", fontsize=9.5, color=PRIMARY)
    ax.text(1.7, 0.5, "GND", fontsize=9.5, color="#444444")
    _box(ax, 0.25, 3.0, 1.35, 0.9, "I/O 引脚", "#FFF4E0", SECONDARY)
    _line(ax, 1.6, 3.45, 2.6, 3.45)

    _line(ax, 2.6, 3.45, 2.6, 4.35)
    _diode(ax, 2.6, 4.35, "up")
    _line(ax, 2.6, 4.85, 2.6, 5.8)
    ax.text(2.95, 4.55, "D1", fontsize=9)
    _line(ax, 2.6, 3.45, 2.6, 2.15)
    _diode(ax, 2.6, 1.65, "up")
    _line(ax, 2.6, 1.65, 2.6, 0.9)
    ax.text(2.95, 1.75, "D2", fontsize=9)

    _line(ax, 5.2, 5.8, 5.2, 4.9)
    _zener(ax, 5.2, 4.2)
    _line(ax, 5.2, 4.2, 5.2, 0.9)
    ax.text(5.55, 4.35, "TVS", fontsize=9)
    ax.text(5.35, 6.2, "TVS 把 VDD 轨钳在安全值", fontsize=8.5, color=PRIMARY)

    _line(ax, 2.6, 3.45, 6.9, 3.45)
    _box(ax, 6.9, 2.9, 1.9, 1.1, "核心电路", "#EAF2F8", PRIMARY)
    notes = [
        "正向浪涌：$V_{pin} > V_{DD}+0.7$ V → D1 导通，电流经 VDD 轨与 TVS 泄放到地",
        "负向浪涌：$V_{pin} < -0.7$ V → D2 导通，电流直接入地，引脚被钳在约 $-0.7$ V",
        "正常信号在 0~VDD 之间：D1、D2 都反偏，不导通，不影响信号",
    ]
    for i, t in enumerate(notes):
        ax.text(0.3, -0.5 - i * 0.62, t, fontsize=8.4, color="#333333")
    ax.set_title("TVS 导轨钳位：导向二极管把浪涌引到电源轨，再由 TVS 泄放", fontsize=10)
    return save(fig, "4.18", "esd-tvs-clamp", output_dir)


def _ggnmos_section(output_dir: Path | None) -> Path:
    """4.2：GGNMOS 剖面里的寄生 NPN 与 R_sub，对应 snapback 的三个阶段。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.0, width_ratios=[1.25, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.3, 7.2)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0.3, 1.0, 9.4, 2.6, facecolor="#F0F0F0", edgecolor="#888888", lw=1.0))
    ax1.text(5.2, 1.3, "P 型衬底（寄生 NPN 的基极）", ha="center", fontsize=8.2, color="#555555")
    ax1.add_patch(plt_rect(0.6, 3.0, 0.7, 0.6, facecolor="#FBE9E1", edgecolor=SECONDARY, lw=1.0))
    ax1.add_patch(plt_rect(1.8, 3.0, 1.4, 0.6, facecolor="#DCE8F2", edgecolor=PRIMARY, lw=1.0))
    ax1.add_patch(plt_rect(3.4, 3.6, 2.6, 0.1, facecolor="#E8D5F2", edgecolor="#7B4F9D", lw=0.8))
    ax1.add_patch(plt_rect(3.4, 3.7, 2.6, 0.45, facecolor="#CCCCCC", edgecolor="#666666", lw=1.0))
    ax1.add_patch(plt_rect(6.4, 3.0, 1.4, 0.6, facecolor="#DCE8F2", edgecolor=PRIMARY, lw=1.0))
    ax1.text(0.95, 3.3, "P+", ha="center", va="center", fontsize=7.6)
    ax1.text(2.5, 3.3, "N+ 源", ha="center", va="center", fontsize=7.8)
    ax1.text(7.1, 3.3, "N+ 漏", ha="center", va="center", fontsize=7.8)
    ax1.text(2.5, 2.75, "发射极", ha="center", fontsize=7.6, color=PRIMARY)
    ax1.text(7.1, 2.75, "集电极", ha="center", fontsize=7.6, color=PRIMARY)
    ax1.text(4.7, 3.92, "栅 = 0 V", ha="center", va="center", fontsize=7.6)
    _poly(ax1, [(0.95, 3.6), (0.95, 4.7), (2.5, 4.7), (2.5, 3.6)])
    ax1.text(1.7, 5.05, "源与衬底同接 GND", ha="center", fontsize=7.8)
    _poly(ax1, [(4.7, 4.15), (4.7, 5.2)])
    _ground(ax1, 4.7, 5.55)

    _resistor(ax1, 1.2, 1.85, 3.2, 1.85, color=SECONDARY)
    ax1.text(2.2, 2.2, "$R_{sub}$", ha="center", fontsize=9, color=SECONDARY)
    _line(ax1, 1.2, 1.85, 0.95, 3.0, color="#888888", lw=1.0)
    _line(ax1, 3.2, 1.85, 4.7, 2.75, color="#888888", lw=1.0, style="--")
    ax1.annotate("", xy=(3.3, 1.95), xytext=(7.1, 2.95),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8,
                                 connectionstyle="arc3,rad=0.28"))
    ax1.text(5.7, 1.72, "雪崩电流 $I_{av}$", fontsize=8.2, color=ORANGE, ha="center")
    ax1.text(6.3, 2.4, "寄生 NPN：发射极 = 源\n基极 = 衬底，集电极 = 漏", fontsize=7.8, color="#333333")
    ax1.set_title("GGNMOS 剖面：雪崩电流在 $R_{sub}$ 上压出基极电压", fontsize=9.5)

    x = [0, 6.8, 7.0, 4.0, 4.3, 5.4]
    y = [0, 0.02, 0.10, 0.55, 1.1, 2.2]
    ax2.plot(x, y, color=PRIMARY, lw=2.0)
    ax2.plot([7.0], [0.10], "o", color=SECONDARY, ms=6)
    ax2.plot([4.0], [0.55], "o", color=GREEN, ms=6)
    ax2.plot([5.4], [2.2], "o", color=PURPLE, ms=6)
    ax2.annotate("① 雪崩击穿 $V_{t1}$", xy=(7.0, 0.10), xytext=(7.6, 0.72), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("② NPN 导通：\n回跳到 $V_{hold}$", xy=(4.0, 0.55), xytext=(0.4, 1.15), fontsize=8.5,
                 color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.text(6.3, 1.32, "③ 维持区", fontsize=8.5, color="#333333")
    ax2.annotate("④ 热失控 $I_{t2}$", xy=(5.4, 2.2), xytext=(6.3, 2.05), fontsize=8.5, color=PURPLE,
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax2.set_xlim(0, 11.5)
    ax2.set_ylim(0, 2.65)
    ax2.set_xlabel("$V_{DS}$ (V)")
    ax2.set_ylabel("$I_{DS}$ (A)")
    ax2.grid(True, ls="--")
    ax2.set_title("snapback 曲线：触发、回跳、二次击穿", fontsize=9.5)
    return save(fig, "4.18", "esd-ggnmos-section", output_dir)


def _gcnmos_rc(output_dir: Path | None) -> Path:
    """4.3：GCNMOS 的栅极 RC 耦合电路与耦合波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.1, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.4, 7.0)
    ax1.axis("off")
    _box(ax1, 0.25, 5.2, 1.35, 0.9, "I/O 引脚", "#FFF4E0", SECONDARY)
    _line(ax1, 1.6, 5.65, 3.2, 5.65)
    _box(ax1, 2.4, 2.6, 1.6, 1.6, "NMOS\n（多指）", "#E8F5EE", ACCENT)
    _line(ax1, 3.2, 5.65, 3.2, 4.2)
    _line(ax1, 3.2, 2.6, 3.2, 1.3)
    _ground(ax1, 3.2, 1.3)
    _line(ax1, 4.0, 3.4, 5.2, 3.4)
    _line(ax1, 3.2, 5.65, 5.2, 5.65)
    _cap(ax1, 5.2, 5.65, 3.4, label="$C_g$")
    _resistor(ax1, 5.2, 3.4, 5.2, 1.9)
    ax1.text(5.6, 2.65, "$R_g$", fontsize=9.5)
    _line(ax1, 5.2, 1.9, 5.2, 1.3)
    _ground(ax1, 5.2, 1.3)
    ax1.text(6.5, 5.9, "ESD 快沿（<10 ns）\n经 $C_g$ 耦合：栅压抬高\n→ 沟道先导通", fontsize=8.0, va="top")
    ax1.text(6.5, 4.15, "$\\tau_{RC}=R_g C_g$\n$\\approx$ 100 ns ~ 1 μs", fontsize=8.0, va="top")
    ax1.text(6.5, 2.55, "所有指同时开\n→ 总 $I_{t2}$ 提高", fontsize=8.0, va="top")
    ax1.set_title("GCNMOS：栅极加 RC 耦合", fontsize=10)

    t = np.linspace(0, 1000, 800)
    vg = np.exp(-t / 200.0)
    ax2.plot(t, vg, color=PRIMARY, lw=1.8, label="ESD 快沿：栅压耦合上来")
    ax2.plot(t, np.full_like(t, 0.03), color=GREY, lw=1.6, ls="--", label="正常信号（ms 级）：栅压约 0")
    ax2.axhline(0.45, color=SECONDARY, ls=":", lw=1.1)
    ax2.text(990, 0.48, "$V_{th}$", ha="right", fontsize=8.5, color=SECONDARY)
    ax2.annotate("栅压 > $V_{th}$ → 提前导通", xy=(150, 0.47), xytext=(300, 0.72), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(420, 0.16, "$\\tau_{RC}$ 取 200 ns（示意）", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 1000)
    ax2.set_ylim(0, 1.15)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("栅极耦合电压（归一化）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8)
    ax2.set_title("快脉冲耦合到栅，慢信号几乎不动", fontsize=10)
    return save(fig, "4.18", "esd-gcnmos-rc", output_dir)


def _scr_pnpn(output_dir: Path | None) -> Path:
    """4.4：SCR 四层 PNPN 剖面与交叉耦合的 PNP/NPN 等效电路。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8, width_ratios=[0.9, 1.25])
    ax1.set_xlim(0, 5.4)
    ax1.set_ylim(0.4, 7.8)
    ax1.axis("off")
    blocks = [
        (5.3, "P+", "#FBE9E1", "#B5562E"),
        (4.1, "N", "#DCE8F2", PRIMARY),
        (2.9, "P", "#FBE9E1", "#B5562E"),
        (1.7, "N+", "#DCE8F2", PRIMARY),
    ]
    for y0, name, fc, ec in blocks:
        ax1.add_patch(plt_rect(1.3, y0, 2.6, 1.2, facecolor=fc, edgecolor=ec, lw=1.0))
        ax1.text(2.6, y0 + 0.6, name, ha="center", va="center", fontsize=9)
    _line(ax1, 2.6, 6.5, 2.6, 7.0)
    ax1.text(2.6, 7.15, "阳极（接 I/O）", ha="center", fontsize=8.2)
    _line(ax1, 2.6, 1.7, 2.6, 1.2)
    ax1.text(2.6, 0.85, "阴极（接 GND）", ha="center", fontsize=8.2)
    _line(ax1, 1.0, 2.9, 1.0, 6.5, color=PRIMARY, lw=1.4)
    _line(ax1, 1.0, 2.9, 1.25, 2.9, color=PRIMARY, lw=1.4)
    _line(ax1, 1.0, 6.5, 1.25, 6.5, color=PRIMARY, lw=1.4)
    ax1.text(0.72, 4.7, "Q1 PNP", rotation=90, ha="center", va="center", fontsize=8.2, color=PRIMARY)
    _line(ax1, 4.2, 1.7, 4.2, 5.3, color=SECONDARY, lw=1.4)
    _line(ax1, 4.2, 1.7, 3.95, 1.7, color=SECONDARY, lw=1.4)
    _line(ax1, 4.2, 5.3, 3.95, 5.3, color=SECONDARY, lw=1.4)
    ax1.text(4.48, 3.5, "Q2 NPN", rotation=90, ha="center", va="center", fontsize=8.2, color=SECONDARY)
    ax1.set_title("四层 PNPN：上下各一只寄生三极管", fontsize=9.8)

    ax2.set_xlim(-0.4, 10)
    ax2.set_ylim(0.4, 6.8)
    ax2.axis("off")
    _box(ax2, 1.8, 4.6, 2.2, 0.9, "Q1 PNP（$\\beta_{PNP}$）", "#EAF2F8", PRIMARY)
    _box(ax2, 1.8, 2.2, 2.2, 0.9, "Q2 NPN（$\\beta_{NPN}$）", "#FFF4E0", SECONDARY)
    ax2.annotate("", xy=(2.9, 3.15), xytext=(2.9, 4.6),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax2.text(3.1, 3.9, "Q1 集电极电流\n喂给 Q2 基极", fontsize=7.8, va="center")
    ax2.annotate("", xy=(1.7, 5.05), xytext=(1.7, 2.65),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6,
                                 connectionstyle="arc3,rad=0.55"))
    ax2.text(0.35, 3.85, "Q2 集电极电流喂给 Q1 基极", rotation=90, ha="center", va="center",
             fontsize=7.8, color=SECONDARY)
    lines = [
        (5.6, "正反馈：$\\beta_{PNP}\\cdot\\beta_{NPN} > 1$", "#333333"),
        (5.05, "$\\to$ 自锁在低阻态", "#333333"),
        (4.25, "$V_{hold}\\approx V_{BE1,on}+V_{CE2,sat}+IR_{base}$", "#333333"),
        (3.65, "$\\approx$ 1.2~2 V（GGNMOS 为 3~5 V）", GREEN),
        (2.95, "单位面积电流约为 GGNMOS 的 5~10 倍", "#333333"),
        (2.2, "风险：$V_{hold} < V_{DD}$ $\\to$ 闩锁", SECONDARY),
    ]
    for y, text, color in lines:
        ax2.text(5.2, y, text, fontsize=8.3, color=color)
    ax2.set_title("SCR 等效电路：两管交叉耦合形成正反馈", fontsize=9.8)
    return save(fig, "4.18", "esd-scr-pnpn", output_dir)


def _iv_compare(output_dir: Path | None) -> Path:
    """4.5：四种 ESD 器件的 I-V 曲线叠在同一坐标。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.0)
    v = np.linspace(0, 25, 1500)
    i_diode = np.clip(2.4 * np.exp((v - 0.7) / 0.04), 0, 2.4)
    ax.plot(v, i_diode, color=PRIMARY, lw=1.9, label="正偏二极管：0.7 V 起导通")
    gx = [0, 6.8, 7.0, 3.9, 4.3, 5.6]
    gy = [0, 0.02, 0.10, 0.55, 1.2, 2.4]
    ax.plot(gx, gy, color=GREEN, lw=1.9, label="GGNMOS：$V_{t1}$ 7 V、$V_{hold}$ 3.9 V")
    sx = [0, 19.5, 20.0, 1.5, 1.9, 2.6]
    sy = [0, 0.03, 0.12, 0.8, 1.4, 2.4]
    ax.plot(sx, sy, color=SECONDARY, lw=1.9, label="标准 SCR：$V_{t1}$ 约 20 V、$V_{hold}$ 约 1.5 V")
    rx = [0.3, 0.45, 0.8, 1.2]
    ry = [0, 0.4, 1.2, 2.4]
    ax.plot(rx, ry, color=PURPLE, lw=1.9, label="RC 电源钳位：维持电压接近 0 V")
    ax.plot([7.0], [0.10], "o", color=GREEN, ms=6)
    ax.plot([3.9], [0.55], "o", color=GREEN, ms=6)
    ax.plot([20.0], [0.12], "o", color=SECONDARY, ms=6)
    ax.plot([1.5], [0.8], "o", color=SECONDARY, ms=6)
    ax.annotate("触发点", xy=(7.0, 0.10), xytext=(7.8, 0.75), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("维持点（回跳后）", xy=(3.9, 0.55), xytext=(6.5, 1.15), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("标准 SCR 触发可达数十伏\n需 LVTSCR / DTSCR 把触发降下来", xy=(20.0, 0.12), xytext=(12.2, 0.55),
                fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("$V_{hold}$ 越低，\n同面积电流能力越强", xy=(1.5, 0.8), xytext=(7.4, 1.75), fontsize=8.3,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 25)
    ax.set_ylim(0, 2.7)
    ax.set_xlabel("器件两端电压 (V)")
    ax.set_ylabel("电流 (A，示意)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7.6)
    ax.set_title("四种 ESD 器件放在同一张 I-V 图上：触发点与维持点差在哪", fontsize=10, pad=34)
    return save(fig, "4.18", "esd-iv-compare", output_dir)


def _input_two_stage(output_dir: Path | None) -> Path:
    """5.1：输入两级保护电路与残压阶梯（6 V 经 300 Ω 降到 3 V）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7, width_ratios=[1.25, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.4, 6.8)
    ax1.axis("off")
    _box(ax1, 0.25, 4.6, 1.35, 0.9, "I/O 引脚", "#FFF4E0", SECONDARY)
    _line(ax1, 1.6, 5.05, 2.2, 5.05)
    _box(ax1, 1.5, 2.7, 1.5, 1.2, "主保护\nGGNMOS", "#E8F5EE", ACCENT)
    _line(ax1, 2.2, 5.05, 2.2, 3.9)
    _line(ax1, 2.2, 2.7, 2.2, 1.4)
    _ground(ax1, 2.2, 1.4)
    _line(ax1, 2.2, 5.05, 3.6, 5.05)
    _resistor(ax1, 3.6, 5.05, 5.2, 5.05)
    ax1.text(4.4, 5.5, "$R_{iso}$", fontsize=9.5, ha="center")
    _line(ax1, 5.2, 5.05, 5.9, 5.05)
    _line(ax1, 5.9, 5.05, 5.9, 4.0)
    _diode(ax1, 5.9, 3.5, "up")
    _line(ax1, 5.9, 3.5, 5.9, 1.4)
    _ground(ax1, 5.9, 1.4)
    _line(ax1, 5.9, 5.05, 7.0, 5.05)
    _box(ax1, 7.0, 4.5, 2.3, 1.1, "内部电路\n（栅极）", "#EAF2F8", PRIMARY)
    ax1.text(3.15, 3.35, "承担绝大部分\nESD 电流", fontsize=7.8, color=ACCENT)
    ax1.text(6.15, 2.95, "次级钳位：\n小尺寸二极管", fontsize=7.8, color="#333333")
    ax1.annotate("残流 $I_{leak}$", xy=(4.4, 5.25), xytext=(4.0, 6.15), fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_title("输入两级保护：主保护先粗钳，次级再细钳", fontsize=9.8)

    ax2.set_xlim(0, 8.6)
    ax2.set_ylim(0.2, 5.4)
    ax2.axis("off")
    ax2.add_patch(plt_rect(0.4, 2.4, 3.0, 0.75, facecolor=PRIMARY, alpha=0.8, edgecolor=PRIMARY))
    ax2.text(1.9, 2.78, "$V_{internal}$ = 3 V", ha="center", va="center", fontsize=8.5, color="white")
    ax2.add_patch(plt_rect(3.4, 2.4, 3.0, 0.75, facecolor=ORANGE, alpha=0.85, edgecolor=ORANGE))
    ax2.text(4.9, 2.78, "$I_{leak}\\cdot R_{iso}$ = 3 V", ha="center", va="center", fontsize=8.5, color="white")
    _poly(ax2, [(0.4, 3.45), (0.4, 3.7), (6.4, 3.7), (6.4, 3.45)], color="#333333", lw=1.1)
    ax2.text(3.4, 3.95, "$V_{clamp}$ = 6 V（主保护钳位后的残压）", ha="center", fontsize=8.4)
    ax2.axvline(4.4, color=SECONDARY, ls="--", lw=1.2, ymin=0.18, ymax=0.85)
    ax2.text(4.5, 4.7, "$V_{BD}$ = 4 V（栅氧击穿）", fontsize=8.4, color=SECONDARY)
    ax2.text(0.4, 1.55, "$V_{internal}=V_{clamp}-I_{leak}\\cdot R_{iso}$", fontsize=8.4)
    ax2.text(0.4, 1.05, "$=6-10\\ \\text{mA}\\times300\\ \\Omega=3$ V", fontsize=8.4)
    ax2.text(0.4, 0.5, "3 V < 4 V：安全；$R_{iso}$ 太小则越过 4 V", fontsize=8.2, color=GREEN)
    ax2.set_title("隔离电阻把残压再分掉一段", fontsize=9.8)
    return save(fig, "4.18", "esd-input-two-stage", output_dir)


def _output_driver(output_dir: Path | None) -> Path:
    """5.2：输出驱动管可承受的 ESD 电压随有效宽度线性增长。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    w = np.linspace(0, 1500, 300)
    for it2, color, lab in ((1, SKY, "$I_{t2}$ = 1 mA/μm"), (2, PRIMARY, "$I_{t2}$ = 2 mA/μm"),
                            (4, ACCENT, "$I_{t2}$ = 4 mA/μm")):
        ax.plot(w, it2 * 1e-3 * w * 1500, color=color, lw=1.8, label=lab)
    ax.axhline(2000, color=SECONDARY, ls="--", lw=1.2)
    ax.text(30, 2130, "2 kV HBM 要求", ha="left", fontsize=8.8, color=SECONDARY)
    ax.axvline(667, color=GREY, ls=":", lw=1.1)
    ax.plot([667], [2000], "o", color=PRIMARY, ms=6)
    ax.annotate("$W_{eff}$ = 667 μm\n（$I_{t2}$ = 2 mA/μm）", xy=(667, 2000), xytext=(760, 1150), fontsize=8.5,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(1030, 3780, "输出驱动管本身能扛一部分；\n不够的由并联 GGNMOS 补足", fontsize=8.3,
            color="#333333")
    ax.set_xlim(0, 1500)
    ax.set_ylim(0, 4400)
    ax.set_xlabel("有效器件宽度 $W_{eff}$ (μm)")
    ax.set_ylabel("可承受的 $V_{ESD,driver}$ (V)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    ax.set_title("$V_{ESD,driver}=I_{t2}\\cdot W_{eff}\\cdot R_{HBM}$：宽度越大越能扛", fontsize=10)
    return save(fig, "4.18", "esd-output-driver", output_dir)


def _cdm_fast(output_dir: Path | None) -> Path:
    """3.3：CDM 放电机理与前 15 ns 的归一化脉冲对比（CDM 上升 < 0.2 ns，HBM 约 2~10 ns）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.0, 1.15])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.2, 6.8)
    ax1.axis("off")
    _box(ax1, 1.6, 4.2, 5.0, 1.6, "芯片自身带电\n$C=1\\sim10$ pF", "#FFF4E0", SECONDARY)
    _line(ax1, 6.6, 4.9, 7.4, 4.9)
    _box(ax1, 7.4, 4.3, 1.6, 1.2, "最先触地\n的引脚", "#EAF2F8", PRIMARY)
    _line(ax1, 8.2, 4.3, 8.2, 2.9)
    _line(ax1, 7.75, 2.9, 8.65, 2.9, lw=2.2)
    _line(ax1, 7.75, 2.55, 8.65, 2.55, lw=2.2)
    _line(ax1, 8.2, 2.55, 8.2, 1.6)
    _ground(ax1, 8.2, 1.6)
    ax1.annotate("", xy=(6.2, 2.1), xytext=(3.6, 3.7),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6, ls="--"))
    ax1.text(2.6, 1.55, "整个封装像一只小水桶，\n碰到地的那个引脚瞬间倾倒", fontsize=8.2, color=SECONDARY)
    ax1.set_title("CDM：芯片带电，碰到地就放", fontsize=10)

    t = np.linspace(0, 15, 1200)
    i_cdm = (1 - np.exp(-t / 0.15)) * np.exp(-t / 1.0)
    i_hbm = (1 - np.exp(-t / 3.0)) * np.exp(-t / 150.0)
    ax2.plot(t, i_cdm / i_cdm.max(), color=SECONDARY, lw=1.8, label="CDM：上升 < 0.2 ns，约 1 ns 结束")
    ax2.plot(t, i_hbm / i_hbm.max(), color=PRIMARY, lw=1.8, ls="--", label="HBM：上升 2~10 ns，拖 150 ns")
    ax2.annotate("CDM 来得极快：\n保护器件没反应栅氧已击穿", xy=(0.5, 0.58), xytext=(3.0, 0.14), fontsize=8.3,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 15)
    ax2.set_ylim(0, 1.12)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("归一化电流")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="center right", fontsize=7.8)
    ax2.set_title("前 15 ns 放大看：CDM 一根针，HBM 慢慢爬", fontsize=10)
    return save(fig, "4.18", "esd-cdm-fast", output_dir)


def _rc_power_clamp(output_dir: Path | None) -> Path:
    """5.3：RC 触发的电源钳位电路与快沿/慢上电响应（tau_RC 约 1 us）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.2, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.3, 7.0)
    ax1.axis("off")
    _line(ax1, 0.6, 6.2, 9.4, 6.2, color=PRIMARY, lw=2.0)
    _line(ax1, 0.6, 0.9, 9.4, 0.9, color="#444444", lw=2.0)
    ax1.text(0.7, 6.45, "VDD", fontsize=9, color=PRIMARY)
    ax1.text(0.7, 0.45, "GND", fontsize=9, color="#444444")
    _cap(ax1, 2.3, 6.2, 4.3, label="$C$")
    _resistor(ax1, 2.3, 4.3, 2.3, 2.0)
    ax1.text(2.65, 3.1, "$R$", fontsize=9.5)
    _line(ax1, 2.3, 2.0, 2.3, 0.9)
    _line(ax1, 2.3, 4.3, 3.4, 4.3)
    _box(ax1, 3.4, 3.7, 1.5, 1.2, "反相器", "#EAF2F8", PRIMARY)
    _line(ax1, 4.9, 4.3, 5.8, 4.3)
    _line(ax1, 5.8, 4.3, 5.8, 3.1)
    _line(ax1, 5.8, 3.1, 6.4, 3.1)
    _box(ax1, 6.4, 2.3, 1.6, 1.6, "大 NMOS\n（钳位）", "#E8F5EE", ACCENT)
    _line(ax1, 7.2, 3.9, 7.2, 6.2)
    _line(ax1, 7.2, 2.3, 7.2, 0.9)
    ax1.text(2.9, 6.65, "ESD 快沿（< 1 μs）→ C 耦合 → NMOS 导通", fontsize=7.9, color="#333333")
    ax1.text(3.0, 1.75, "正常上电（1 ms）\n节点跟不上 → NMOS 关断", fontsize=7.9, color="#333333", va="top")
    ax1.set_title("RC 触发的电源钳位", fontsize=10)

    t = np.linspace(0, 4, 800)
    ax2.plot(t, np.exp(-t / 1.0), color=SECONDARY, lw=1.8, label="ESD 快沿（< 1 μs）：节点冲高")
    ax2.plot(t, 0.002 * (1 - np.exp(-t / 1.0)), color=GREY, lw=1.6, ls="--", label="正常上电（1 ms）：节点约 0")
    ax2.axhline(0.45, color=PRIMARY, ls=":", lw=1.1)
    ax2.text(3.95, 0.48, "$V_{th}$", ha="right", fontsize=8.5, color=PRIMARY)
    ax2.annotate("栅压 > $V_{th}$ → 导通", xy=(0.45, 0.64), xytext=(0.55, 0.78), fontsize=8.2,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(1.9, 0.22, "$\\tau_{RC}\\approx1\\ \\mu$s（示意）", fontsize=8.3, color="#333333")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 1.15)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("栅极节点电压（归一化）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=7.8)
    ax2.set_title("快沿导通、慢上电不动", fontsize=10)
    return save(fig, "4.18", "esd-rc-power-clamp", output_dir)


def _fullchip_network(output_dir: Path | None) -> Path:
    """6.1：全芯片保护网络俯视图与 I/O 到 I/O 的三条放电路径。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.0, width_ratios=[1.05, 1.25])
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0.2, 8.6)
    ax1.axis("off")
    _line(ax1, 0.6, 7.4, 11.4, 7.4, color=PRIMARY, lw=2.2)
    _line(ax1, 0.6, 1.4, 11.4, 1.4, color="#444444", lw=2.2)
    ax1.text(0.7, 7.65, "VDD 电源轨", fontsize=8.6, color=PRIMARY)
    ax1.text(0.7, 0.95, "GND 地轨", fontsize=8.6, color="#444444")
    _box(ax1, 0.2, 4.2, 1.5, 0.9, "I/O_A", "#FFF4E0", SECONDARY)
    _box(ax1, 10.3, 4.2, 1.5, 0.9, "I/O_B", "#FFF4E0", SECONDARY)
    _line(ax1, 1.7, 4.65, 2.4, 4.65)
    _line(ax1, 9.6, 4.65, 10.3, 4.65)
    for x in (2.4, 9.6):
        _line(ax1, x, 4.65, x, 5.4)
        _diode(ax1, x, 5.4, "up")
        _line(ax1, x, 5.9, x, 7.4)
        _line(ax1, x, 4.65, x, 3.5)
        _diode(ax1, x, 3.0, "up")
        _line(ax1, x, 3.0, x, 1.4)
    for cx in (4.2, 7.4):
        _box(ax1, cx - 0.6, 2.7, 1.2, 3.2, "电源\n钳位", "#EEEEEE", "#777777")
        _line(ax1, cx, 5.9, cx, 7.4)
        _line(ax1, cx, 2.7, cx, 1.4)
    _box(ax1, 5.45, 4.05, 1.2, 1.2, "核心\n电路", "#EAF2F8", PRIMARY)
    ax1.text(0.6, 0.45, "钳位间隔约 500 μm ~ 1 mm，电源轨电阻要低", fontsize=8.0, color="#333333")
    ax1.set_title("全芯片俯视：每个引脚两只二极管 + 分布式钳位", fontsize=9.6)

    rows = [
        (5.3, SECONDARY, ["I/O_A", "上二极管", "VDD 轨", "上二极管", "I/O_B"], "正路径：A → VDD 轨 → B"),
        (3.6, PRIMARY, ["I/O_A", "下二极管", "GND 轨", "下二极管", "I/O_B"], "负路径：A → GND 轨 → B"),
        (1.9, GREEN, ["I/O_A", "上二极管", "电源钳位", "下二极管", "I/O_B"], "混合路径：经 VDD → 钳位 → GND"),
    ]
    ax2.set_xlim(0, 9.0)
    ax2.set_ylim(0.2, 6.6)
    ax2.axis("off")
    for cy, col, names, label in rows:
        ax2.text(0.1, cy + 0.52, label, fontsize=8.2, color=col)
        for i, nm in enumerate(names):
            bx = 0.1 + i * 1.75
            _box(ax2, bx, cy - 0.32, 1.4, 0.62, nm, "#FFFFFF", col)
            if i < len(names) - 1:
                _poly_arrow(ax2, [(bx + 1.42, cy), (bx + 1.72, cy)], color=col, lw=1.4)
    ax2.text(0.1, 0.45, "三条路径都靠低阻电源轨与足够多的钳位把电流送走", fontsize=8.0, color="#333333")
    ax2.set_title("I/O 到 I/O 的三条放电回路", fontsize=9.6)
    return save(fig, "4.18", "esd-fullchip-network", output_dir)


def _design_window(output_dir: Path | None) -> Path:
    """6.2：设计窗口数轴与器件 I-V 上的 V_DD < V_hold < V_trigger < V_BD。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.25, 1.0])
    v_dd, v_hold, v_trig, v_bd = 1.0, 1.5, 5.0, 6.0
    ax1.set_xlim(-0.4, 8.2)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    ax1.add_patch(plt_rect(0, 1.6, v_dd, 1.4, facecolor=GREY, alpha=0.35, edgecolor=GREY))
    ax1.add_patch(plt_rect(v_dd, 1.6, v_bd - v_dd, 1.4, facecolor=GREEN, alpha=0.25, edgecolor=GREEN))
    ax1.add_patch(plt_rect(v_bd, 1.6, 8.2 - v_bd, 1.4, facecolor=SECONDARY, alpha=0.25, edgecolor=SECONDARY))
    _poly_arrow(ax1, [(-0.2, 1.2), (8.1, 1.2)], color="#333333", lw=1.1)
    ax1.plot([v_dd, v_dd], [1.55, 3.05], color="#444444", lw=1.4)
    ax1.plot([v_hold, v_hold], [1.55, 3.05], color=GREEN, lw=1.4)
    ax1.plot([v_trig, v_trig], [1.55, 3.05], color=PRIMARY, lw=1.4)
    ax1.plot([v_bd, v_bd], [1.55, 3.05], color=SECONDARY, lw=1.4)
    ax1.text(v_dd, 0.45, "V_DD\n1.0 V", ha="center", va="top", fontsize=8.2, color="#444444")
    ax1.text(v_bd, 0.45, "V_BD\n6.0 V", ha="center", va="top", fontsize=8.2, color=SECONDARY)
    ax1.text(v_hold, 3.15, "V_hold\n1.5 V", ha="center", va="bottom", fontsize=8.2, color=GREEN)
    ax1.text(v_trig, 3.15, "V_trigger\n5.0 V", ha="center", va="bottom", fontsize=8.2, color=PRIMARY)
    ax1.text((v_dd + v_bd) / 2, 2.0, "设计窗口 = 5.0 V", ha="center", va="center", fontsize=8.4, color="#1B6B3A")
    ax1.text(1.9, 4.85, "V_hold 必须高于 V_DD（否则闩锁）", ha="center", fontsize=7.8, color="#444444")
    ax1.text(6.5, 4.85, "V_trigger 必须低于 V_BD", ha="center", fontsize=7.8, color=SECONDARY)
    ax1.set_title("设计窗口：四条电压线排好队", fontsize=10)

    x = [0, 4.8, 5.0, 1.5, 1.8, 2.4]
    y = [0, 0.02, 0.08, 0.5, 0.9, 1.6]
    ax2.plot(x, y, color=PRIMARY, lw=1.9)
    for v, col, lab, ty in ((v_dd, "#444444", "V_DD", 1.78), (v_hold, GREEN, "V_hold", 1.45),
                            (v_trig, SECONDARY, "V_t1", 1.78), (v_bd, PURPLE, "V_BD", 1.78)):
        ax2.axvline(v, color=col, ls="--", lw=1.0)
        ax2.text(v + 0.1, ty, lab, fontsize=8.2, color=col)
    ax2.plot([5.0], [0.08], "o", color=SECONDARY, ms=5)
    ax2.plot([1.5], [0.5], "o", color=GREEN, ms=5)
    ax2.set_xlim(0, 7.6)
    ax2.set_ylim(0, 1.98)
    ax2.set_xlabel("电压 (V)")
    ax2.set_ylabel("ESD 电流 (A，示意)")
    ax2.grid(True, ls="--")
    ax2.set_title("触发点与维持点都要落在窗口里", fontsize=10)
    return save(fig, "4.18", "esd-design-window-order", output_dir)


def _window_narrowing(output_dir: Path | None) -> Path:
    """6.3：各工艺节点的 V_DD 与 V_BD 夹出的窗口变窄，以及薄氧/厚氧对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.2, 1.0])
    nodes = [("0.18 μm", 1.8, 8.0), ("90 nm", 1.0, 5.0), ("28 nm", 0.9, 4.0), ("7 nm", 0.7, 2.5)]
    for i, (name, vdd, vbd) in enumerate(nodes):
        ax1.barh(i, vdd, left=0, height=0.45, color=GREY, alpha=0.45, edgecolor=GREY)
        ax1.barh(i, vbd - vdd, left=vdd, height=0.45, color=GREEN, alpha=0.5, edgecolor=GREEN)
        ax1.text(vbd + 0.15, i, "窗口 %.1f V" % (vbd - vdd), va="center", fontsize=8.3, color="#1B6B3A")
    ax1.set_yticks(range(len(nodes)), [n[0] for n in nodes])
    ax1.set_xlim(0, 10.6)
    ax1.set_ylim(-1.25, 3.6)
    ax1.set_xlabel("电压 (V)")
    ax1.set_title("工艺越先进，绿色窗口越窄", fontsize=10)
    ax1.grid(True, axis="x", ls="--")
    ax1.text(0.2, -1.0, "灰 = 工作电压 V_DD，绿 = 设计窗口 V_BD - V_DD", fontsize=7.9, color="#333333")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.2, 6.6)
    ax2.axis("off")
    ax2.add_patch(plt_rect(0.6, 1.2, 8.8, 2.2, facecolor="#F0F0F0", edgecolor="#888888", lw=1.0))
    ax2.add_patch(plt_rect(1.6, 3.4, 3.0, 0.35, facecolor="#E8D5F2", edgecolor="#7B4F9D", lw=1.0))
    ax2.add_patch(plt_rect(5.6, 3.4, 3.0, 0.9, facecolor="#E8D5F2", edgecolor="#7B4F9D", lw=1.0))
    ax2.text(3.1, 2.7, "薄氧核心器件\n$V_{BD}$ 约 2~3 V", ha="center", fontsize=8.2)
    ax2.text(7.1, 2.7, "厚氧 IO 器件\n$V_{BD}$ 约 6~10 V", ha="center", fontsize=8.2)
    ax2.text(5.0, 4.8, "栅氧越厚，耐压越高，但面积更大", ha="center", fontsize=8.4, color="#333333")
    ax2.text(5.0, 0.65, "所以 I/O 口常用厚氧器件或专用 ESD implant 做保护", ha="center", fontsize=8.1, color=PRIMARY)
    ax2.set_title("薄氧 vs 厚氧：拿厚氧器件去扛 ESD", fontsize=10)
    return save(fig, "4.18", "esd-window-narrowing", output_dir)


def _io_capacitance(output_dir: Path | None) -> Path:
    """7.1：ESD 寄生电容与 3 dB 带宽的反比关系（R_S = 50 欧姆示例）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    c = np.logspace(-1, 1, 400)
    f = 1 / (2 * np.pi * 50 * c * 1e-12) / 1e9
    ax.semilogx(c, f, color=PRIMARY, lw=1.9)
    for cp, lab, tx, ty in ((5.0, "< 100 Mbps", 2.6, 6.0), (1.0, "1 Gbps", 1.5, 14.0),
                            (0.5, "5 Gbps", 0.55, 23.0), (0.2, "10 Gbps 以上", 0.105, 36.0)):
        fp = 1 / (2 * np.pi * 50 * cp * 1e-12) / 1e9
        ax.plot([cp], [fp], "o", color=SECONDARY, ms=6)
        ax.annotate("%s\n容许 %g pF → %.2f GHz" % (lab, cp, fp), xy=(cp, fp), xytext=(tx, ty),
                    ha="left", fontsize=8.2, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.set_xticks([0.1, 0.2, 0.5, 1, 2, 5, 10], ["0.1", "0.2", "0.5", "1", "2", "5", "10"])
    ax.set_xlim(0.08, 14)
    ax.set_ylim(0, 45)
    ax.set_xlabel("ESD 器件寄生电容 $C_{ESD}$ (pF)")
    ax.set_ylabel("3 dB 带宽 $f_{3dB}$ (GHz)")
    ax.grid(True, which="both", ls="--")
    ax.set_title("$f_{3dB}=1/(2\\pi R_S C_{ESD})$：电容大一档，带宽掉一截", fontsize=10)
    ax.text(0.1, 0.55, "取 $R_S$ = 50 Ω 为例；速度越高，容许电容越小", fontsize=8.4, color="#333333")
    return save(fig, "4.18", "esd-io-capacitance", output_dir)


def _tcoil_bandwidth(output_dir: Path | None) -> Path:
    """7.4：T-Coil 补偿把 ESD 电容决定的带宽提高约 2.5 倍，并对比低电容方案。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.1, 1.0])
    f = np.logspace(-1, 1.3, 400)
    ax1.semilogx(f, 20 * np.log10(1 / np.sqrt(1 + f ** 2)), color=PRIMARY, lw=1.8, label="直接接 ESD 二极管")
    ax1.semilogx(f, 20 * np.log10(1 / np.sqrt(1 + (f / 2.5) ** 2)), color=ACCENT, lw=1.8, label="加 T-Coil 补偿")
    ax1.axhline(-3, color=GREY, ls=":", lw=1.1)
    ax1.text(0.12, -2.5, "-3 dB", fontsize=8.2, color=GREY)
    ax1.axvline(1.0, color=PRIMARY, ls="--", lw=0.9)
    ax1.axvline(2.5, color=ACCENT, ls="--", lw=0.9)
    ax1.annotate("带宽提高约 2.5 倍", xy=(2.5, -3), xytext=(0.35, -12), fontsize=8.4, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax1.set_xticks([0.1, 0.2, 0.5, 1, 2, 5, 10, 20], ["0.1", "0.2", "0.5", "1", "2", "5", "10", "20"])
    ax1.set_xlim(0.1, 20)
    ax1.set_ylim(-24, 3)
    ax1.set_xlabel("频率（归一化 $f/f_0$）")
    ax1.set_ylabel("增益 (dB)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=7.8)
    ax1.set_title("T-Coil：用电感补偿电容", fontsize=10)

    schemes = [("直接接二极管", 1.0, PRIMARY), ("背靠背二极管", 2.0, SKY),
               ("分布式 ESD", 1.6, GREEN), ("T-Coil 补偿", 2.5, ACCENT)]
    for i, (name, gain, col) in enumerate(schemes):
        ax2.barh(i, gain, height=0.45, color=col, alpha=0.75, edgecolor=col)
        ax2.text(gain + 0.06, i, "%.1f 倍" % gain, va="center", fontsize=8.3, color=col)
    ax2.set_yticks(range(len(schemes)), [s[0] for s in schemes])
    ax2.set_xlim(0, 3.2)
    ax2.set_xlabel("相对带宽（示意）")
    ax2.set_title("低电容 ESD 方案的带宽收益", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.18", "esd-tcoil-bandwidth", output_dir)


def _multifinger(output_dir: Path | None) -> Path:
    """8.1：多指结构的非均匀触发与镇流电阻/栅耦合改善。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.0, 1.0])
    panels = (
        (ax1, "非均匀触发：先开的指电流集中", [0.9, 0.12, 0.12, 0.12], False),
        (ax2, "镇流电阻 + 栅耦合：各指同时开", [0.45, 0.45, 0.45, 0.45], True),
    )
    for ax, title, widths, ballast in panels:
        ax.set_xlim(0, 8)
        ax.set_ylim(0.2, 7.0)
        ax.axis("off")
        _line(ax, 0.4, 6.4, 7.6, 6.4, color=PRIMARY, lw=2.0)
        ax.text(0.5, 6.65, "顶层金属电流总线", fontsize=8.2, color=PRIMARY)
        for i in range(4):
            cx = 1.2 + i * 1.7
            ax.add_patch(plt_rect(cx - 0.45, 3.4, 0.9, 1.9, facecolor="#DCE8F2", edgecolor=PRIMARY, lw=1.0))
            ax.text(cx, 4.0, "D", ha="center", va="center", fontsize=8.0)
            for j in range(3):
                ax.add_patch(plt_rect(cx - 0.28, 4.35 + j * 0.28, 0.16, 0.16, facecolor="#666666", edgecolor="#666666"))
            _line(ax, cx - 0.75, 3.3, cx - 0.75, 5.4, color="#7B4F9D", lw=2.0)
            _line(ax, cx + 0.75, 3.3, cx + 0.75, 5.4, color="#7B4F9D", lw=2.0)
            if ballast:
                _resistor(ax, cx, 6.4, cx, 5.5)
                _poly_arrow(ax, [(cx, 5.5), (cx, 5.35)], color=SECONDARY, lw=0.6 + 6.0 * widths[i])
            else:
                _poly_arrow(ax, [(cx, 6.4), (cx, 5.35)], color=SECONDARY, lw=0.6 + 6.0 * widths[i])
        ax.text(0.5, 2.7, "紫线 = 多晶硅栅（指间共享源/漏）", fontsize=7.8, color="#7B4F9D")
        ax.text(0.5, 2.1, "小黑块 = 漏极接触孔阵列", fontsize=7.8, color="#555555")
        ax.text(0.5, 1.45, "D-spacing（漏接触孔到栅）2.5 μm" if ballast else "电流挤在最先触发的那一指",
                fontsize=7.8, color=GREEN if ballast else SECONDARY)
        ax.set_title(title, fontsize=9.8)
    return save(fig, "4.18", "esd-multifinger", output_dir)


def _guard_ring(output_dir: Path | None) -> Path:
    """8.2：保护环收集衬底少子，隔开 ESD 器件与核心电路。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    ax.set_xlim(0, 14)
    ax.set_ylim(0.4, 6.8)
    ax.axis("off")
    ax.add_patch(plt_rect(0.3, 1.0, 13.4, 2.9, facecolor="#F0F0F0", edgecolor="#888888", lw=1.0))
    ax.text(7.0, 1.3, "P 型衬底：ESD 大电流注入大量少子（空穴）", ha="center", fontsize=8.4, color="#555555")
    ax.add_patch(plt_rect(1.0, 2.6, 3.2, 1.3, facecolor="#E8F5EE", edgecolor=ACCENT, lw=1.2))
    ax.text(2.6, 3.25, "ESD 器件\n（GGNMOS）", ha="center", va="center", fontsize=8.4)
    ax.add_patch(plt_rect(5.2, 2.6, 0.9, 1.3, facecolor="#FBE9E1", edgecolor=SECONDARY, lw=1.2))
    ax.text(6.35, 4.15, "P+ 保护环\n宽 ≥ 3 μm", ha="left", fontsize=8.2, color=SECONDARY)
    ax.add_patch(plt_rect(9.8, 2.6, 2.6, 1.3, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax.text(11.1, 3.25, "敏感核心电路", ha="center", va="center", fontsize=8.4)
    for y in (2.9, 3.3, 3.7):
        _poly_arrow(ax, [(4.2, 3.3), (5.15, y)], color=ORANGE, lw=1.2)
    ax.text(4.2, 4.6, "少子被保护环吸走", ha="center", fontsize=8.0, color=ORANGE)
    _poly_arrow(ax, [(6.2, 3.3), (9.7, 3.3)], color=SECONDARY, lw=1.2, ls="--")
    ax.plot([7.9], [3.3], marker="x", color=SECONDARY, ms=8, mew=1.8)
    ax.text(8.0, 2.3, "$S_{ESD-core}\\geq10\\ \\mu$m，残余载流子衰减掉", ha="center", fontsize=8.0, color=SECONDARY)
    ax.text(0.4, 6.15, "多子环（如 N+ 环在 N 阱中）收多子，少子环（P+ 环）收少子；", fontsize=8.4, color="#333333")
    ax.text(0.4, 5.55, "双重保护环效果最好，防止载流子窜到邻近电路触发闩锁。", fontsize=8.4, color="#333333")
    ax.set_title("保护环：把 ESD 注入的载流子就地收走", fontsize=10)
    return save(fig, "4.18", "esd-guard-ring", output_dir)


def _contact_metal(output_dir: Path | None) -> Path:
    """算一遍：2 kV HBM 的接触孔数与金属宽度（67 孔；1/2/3 层金属分别 133/67/44 um）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.0, 1.15])
    ax1.bar([0], [67], width=0.5, color=PRIMARY, alpha=0.8, edgecolor=PRIMARY)
    ax1.axhline(67, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(0, 73, "需 ≥ 67 个接触孔", ha="center", fontsize=8.8, color=SECONDARY)
    ax1.text(0, 33, "67", ha="center", va="center", fontsize=14, color="white")
    ax1.text(0, -14, "$N=I_{ESD}/I_{per-contact}$\n$=1.33\\ \\text{A}/20\\ \\text{mA}\\approx67$",
             ha="center", fontsize=8.4)
    ax1.set_xlim(-0.6, 0.6)
    ax1.set_ylim(-25, 88)
    ax1.set_xticks([])
    ax1.set_ylabel("接触孔数量")
    ax1.grid(True, axis="y", ls="--")
    ax1.set_title("单孔 20 mA：1.33 A 要 67 个孔", fontsize=10)

    layers = ["1 层", "2 层", "3 层"]
    widths = [133, 67, 44]
    cols = [SECONDARY, ORANGE, GREEN]
    for i, (name, w, col) in enumerate(zip(layers, widths, cols)):
        ax2.barh(i, w, height=0.45, color=col, alpha=0.75, edgecolor=col)
        ax2.text(w + 2, i, "%d μm" % w, va="center", fontsize=8.5, color=col)
    ax2.set_yticks(range(3), layers)
    ax2.set_xlim(0, 175)
    ax2.set_ylim(-1.4, 2.7)
    ax2.set_xlabel("每层金属总宽度 (μm)")
    ax2.set_title("总宽 133 μm 分到多层并联", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    ax2.text(3, -1.1, "按 $J_{max}=10$ mA/μm，总宽 $1.33/0.01\\approx133\\ \\mu$m", fontsize=8.0, color="#333333")
    return save(fig, "4.18", "esd-contact-metal", output_dir)


def _tcad_outputs(output_dir: Path | None) -> Path:
    """9.1：TCAD 给出的 I-V 关键点与脉冲内热点温度（硅熔点 1414°C）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.0, 1.05])
    x = [0, 6.8, 7.0, 4.0, 4.3, 5.6]
    y = [0, 0.02, 0.10, 0.55, 1.2, 2.4]
    ax1.plot(x, y, color=PRIMARY, lw=1.9)
    for xv, yv, lab, col, off in (
        (7.0, 0.10, "$V_{t1}$", SECONDARY, (8, 8)),
        (4.0, 0.55, "$V_{hold}$", GREEN, (-52, -18)),
        (5.6, 2.4, "$I_{t2}$、$V_{t2}$", PURPLE, (-70, 6)),
    ):
        ax1.plot([xv], [yv], "o", color=col, ms=6)
        ax1.annotate(lab, xy=(xv, yv), xytext=off, textcoords="offset points", fontsize=8.5, color=col,
                     arrowprops=dict(arrowstyle="->", color=col, lw=0.8))
    ax1.set_xlim(0, 11)
    ax1.set_ylim(0, 2.75)
    ax1.set_xlabel("$V_{DS}$ (V)")
    ax1.set_ylabel("$I_{DS}$ (A)")
    ax1.grid(True, ls="--")
    ax1.set_title("器件级输出：I-V 上的四个关键点", fontsize=10)

    t = np.linspace(0, 150, 400)
    temp = 25 + 1450 * (1 - np.exp(-t / 25.0))
    ax2.plot(t, temp, color=SECONDARY, lw=1.9)
    ax2.axhline(1414, color=PURPLE, ls="--", lw=1.1)
    ax2.text(148, 1555, "硅熔点 1414°C", ha="right", fontsize=8.3, color=PURPLE)
    ax2.annotate("热点在漏端边缘，\n温度冲过熔点即烧毁", xy=(55, 1300), xytext=(62, 750), fontsize=8.3,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 150)
    ax2.set_ylim(0, 1750)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("热点温度 (°C)")
    ax2.grid(True, ls="--")
    ax2.set_title("电热仿真：脉冲内温度冲过 1414°C", fontsize=10)
    return save(fig, "4.18", "esd-tcad-outputs", output_dir)


def _spice_exp(output_dir: Path | None) -> Path:
    """9.2：SPICE 激励 V(t)=V_ESD exp(-t/tau)：HBM tau=150 ns 对 CDM tau=1 ns。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    t = np.linspace(0, 600, 1200)
    ax.plot(t, np.exp(-t / 150.0), color=PRIMARY, lw=1.9, label="HBM：$\\tau=150$ ns")
    ax.plot(t, np.exp(-t / 1.0), color=SECONDARY, lw=1.9, label="CDM：$\\tau_{CDM}\\approx1$ ns")
    ax.plot([150], [np.exp(-1)], "o", color=PRIMARY, ms=6)
    ax.annotate("150 ns 时剩 37%", xy=(150, np.exp(-1)), xytext=(210, 0.55), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("CDM 在 1 ns 内掉到 37%，\n几乎是一条竖线", xy=(1.0, 0.37), xytext=(40, 0.2), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 600)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("归一化电压 $V(t)/V_{ESD}$")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.set_title("同一个指数衰减式，差别只在时间常数：150 ns 对 1 ns", fontsize=10)
    return save(fig, "4.18", "esd-spice-exp", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig1 = plt.figure(figsize=(10.0, 6.4))
    gs1 = GridSpec(2, 2, figure=fig1, height_ratios=[1.0, 0.95], hspace=0.32, wspace=0.18)
    _hbm_model(fig1.add_subplot(gs1[0, 0]))
    _cdm_model(fig1.add_subplot(gs1[0, 1]))
    _hbm_wave(fig1.add_subplot(gs1[1, 0]))
    _cdm_wave(fig1.add_subplot(gs1[1, 1]))
    fig1.suptitle("ESD 测试模型：HBM 慢而长，CDM 快而猛", fontsize=13)
    fig1.tight_layout()

    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.6),
                                    gridspec_kw={"wspace": 0.22, "width_ratios": [1.0, 1.15]})
    _snapback(ax1)
    _network(ax2)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.18", "esd-hbm-cdm", output_dir),
        save_svg(fig2, "4.18", "esd-ggnmos-network", output_dir),
        _damage_types(output_dir),
        _clamp_intuition(output_dir),
        _hbm_levels(output_dir),
        _mm_oscillation(output_dir),
        _iec_waveform(output_dir),
        _hbm_example(output_dir),
        _tvs_clamp(output_dir),
        _ggnmos_section(output_dir),
        _gcnmos_rc(output_dir),
        _scr_pnpn(output_dir),
        _iv_compare(output_dir),
        _input_two_stage(output_dir),
        _output_driver(output_dir),
        _cdm_fast(output_dir),
        _rc_power_clamp(output_dir),
        _fullchip_network(output_dir),
        _design_window(output_dir),
        _window_narrowing(output_dir),
        _io_capacitance(output_dir),
        _tcoil_bandwidth(output_dir),
        _multifinger(output_dir),
        _guard_ring(output_dir),
        _contact_metal(output_dir),
        _tcad_outputs(output_dir),
        _spice_exp(output_dir),
    ]
