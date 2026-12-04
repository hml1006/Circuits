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
    ]
