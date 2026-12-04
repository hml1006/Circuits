"""4.35 Buck 与 Boost：功率级拓扑、关键波形与 RHP 零点限制。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.35"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=9):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _ground(ax, x, y):
    ax.plot([x - 0.18, x + 0.18], [y, y], color="#333333", linewidth=1.4)
    ax.plot([x - 0.11, x + 0.11], [y - 0.1, y - 0.1], color="#333333", linewidth=1.2)
    ax.plot([x - 0.05, x + 0.05], [y - 0.2, y - 0.2], color="#333333", linewidth=1.0)


def _buck_topology(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(0.15, 3.6, "VIN", fontsize=10)
    ax.plot([0.7, 1.6], [3.5, 3.5], color="#333333", linewidth=1.4)
    _rect(ax, 1.65, 3.1, 1.05, 0.8, "Mh\n高侧", fontsize=8.5)
    ax.plot([2.7, 4.2], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot(4.2, 3.5, "o", color="#333333", markersize=4)
    ax.text(4.15, 3.72, "SW", fontsize=9)

    _rect(ax, 4.4, 3.1, 1.1, 0.8, "L", color="#FFF4E0", edge="#D55E00")
    ax.plot([5.5, 7.6], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.text(7.75, 3.6, "VOUT", fontsize=10)
    ax.plot(7.6, 3.5, "o", color="#333333", markersize=4)

    ax.plot([4.2, 4.2], [3.1, 2.1], color="#333333", linewidth=1.4)
    _rect(ax, 3.75, 1.4, 0.9, 0.7, "Ml\n低侧", color="#EAF2F8", fontsize=8.5)
    ax.plot([4.2, 4.2], [1.4, 1.0], color="#333333", linewidth=1.4)
    _ground(ax, 4.2, 1.0)

    ax.plot([6.6, 6.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([6.35, 6.85], [2.4, 2.4], color="#333333", linewidth=2.0)
    ax.plot([6.35, 6.85], [2.2, 2.2], color="#333333", linewidth=2.0)
    ax.plot([6.6, 6.6], [2.2, 1.0], color="#333333", linewidth=1.4)
    ax.text(6.9, 2.28, "COUT", fontsize=9)
    _ground(ax, 6.6, 1.0)

    ax.plot([7.6, 7.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([7.45, 7.75, 7.6, 7.45], [2.4, 2.1, 1.8, 2.1], color="#333333", linewidth=1.2)
    ax.plot([7.6, 7.6], [1.8, 1.0], color="#333333", linewidth=1.4)
    ax.text(7.85, 2.1, "负载", fontsize=9)
    _ground(ax, 7.6, 1.0)

    _rect(ax, 2.3, 0.15, 2.8, 0.75, "控制器\nEA + PWM + 补偿", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    ax.annotate(
        "",
        xy=(2.2, 3.1),
        xytext=(3.0, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(4.2, 1.4),
        xytext=(4.2, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.plot([7.6, 7.6, 5.1], [3.5, 0.52, 0.52], color=SECONDARY, linewidth=1.1, linestyle="--")
    ax.text(5.3, 0.62, "VFB 反馈", fontsize=8.5, color=SECONDARY)
    ax.text(1.6, 4.45, "Buck：D = VOUT/VIN = 0.1（12 V→1.2 V）", fontsize=10)
    ax.set_title("Buck 功率级与反馈环", fontsize=10)


def _buck_waveforms(ax):
    t = np.linspace(0, 3, 3000)
    period = 1.0
    duty = 0.1
    vin, vout, ind, fsw = 12.0, 1.2, 2.2e-6, 1e6
    ripple = (vin - vout) * duty / (ind * fsw)
    valley = 2.0 - ripple / 2

    phase = t % period
    sw = np.where(phase < duty, vin, 0.0)
    il = valley + np.where(
        phase < duty,
        (vin - vout) / ind * phase * 1e-6,
        (vin - vout) / ind * duty * 1e-6 - vout / ind * (phase - duty) * 1e-6,
    )

    ax.plot(t, sw, color=PRIMARY, linewidth=1.8, label="SW 电压")
    ax.set_xlabel("时间 (μs)")
    ax.set_ylabel("SW 电压 (V)", color=PRIMARY)
    ax.set_ylim(-1, 14)
    ax.tick_params(axis="y", colors=PRIMARY)

    ax2 = ax.twinx()
    ax2.plot(t, il, color=SECONDARY, linewidth=1.8, label="电感电流")
    ax2.set_ylabel("电感电流 (A)", color=SECONDARY)
    ax2.set_ylim(1.6, 2.4)
    ax2.tick_params(axis="y", colors=SECONDARY)

    ax.grid(True, linestyle="--", alpha=0.7)
    ax.set_title("关键波形：SW 方波、IL 三角纹波（ΔIL≈0.49 A）", fontsize=10)


def _boost_topology(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(0.15, 3.6, "VIN", fontsize=10)
    ax.plot([0.7, 1.4], [3.5, 3.5], color="#333333", linewidth=1.4)
    _rect(ax, 1.45, 3.1, 1.2, 0.8, "L", color="#FFF4E0", edge="#D55E00")
    ax.plot([2.65, 4.1], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot(4.1, 3.5, "o", color="#333333", markersize=4)
    ax.text(4.05, 3.72, "SW", fontsize=9)

    ax.plot([4.1, 4.1], [3.1, 2.1], color="#333333", linewidth=1.4)
    _rect(ax, 3.65, 1.4, 0.9, 0.7, "M\n开关", color="#EAF2F8", fontsize=8.5)
    ax.plot([4.1, 4.1], [1.4, 1.0], color="#333333", linewidth=1.4)
    _ground(ax, 4.1, 1.0)

    _rect(ax, 4.9, 3.1, 1.1, 0.8, "D", color="#E8F5EE", edge="#009E73")
    ax.plot([4.1, 4.9], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot([6.0, 7.5], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.text(7.65, 3.6, "VOUT", fontsize=10)

    ax.plot([6.6, 6.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([6.35, 6.85], [2.4, 2.4], color="#333333", linewidth=2.0)
    ax.plot([6.35, 6.85], [2.2, 2.2], color="#333333", linewidth=2.0)
    ax.plot([6.6, 6.6], [2.2, 1.0], color="#333333", linewidth=1.4)
    ax.text(6.9, 2.28, "COUT", fontsize=9)
    _ground(ax, 6.6, 1.0)

    ax.plot([7.5, 7.5], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([7.35, 7.65, 7.5, 7.35], [2.4, 2.1, 1.8, 2.1], color="#333333", linewidth=1.2)
    ax.plot([7.5, 7.5], [1.8, 1.0], color="#333333", linewidth=1.4)
    ax.text(7.75, 2.1, "负载", fontsize=9)
    _ground(ax, 7.5, 1.0)

    _rect(ax, 2.3, 0.15, 2.8, 0.75, "控制器\nEA + PWM + 补偿", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    ax.annotate(
        "",
        xy=(4.1, 1.4),
        xytext=(4.1, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.plot([7.5, 7.5, 5.1], [3.5, 0.52, 0.52], color=SECONDARY, linewidth=1.1, linestyle="--")
    ax.text(5.3, 0.62, "VFB 反馈", fontsize=8.5, color=SECONDARY)
    ax.text(0.5, 4.45, "Boost：D = 1-VIN/VOUT = 0.26（3.7 V→5 V）", fontsize=10)
    ax.set_title("Boost 功率级与反馈环", fontsize=10)


def _rhp(ax):
    duty = np.linspace(0.05, 0.8, 400)
    r_load = 5.0
    ind = 4.7e-6
    z_rhp = r_load * (1 - duty) ** 2 / ind
    fc_max = z_rhp / 5

    ax.semilogy(duty, z_rhp / 1e3, color=PRIMARY, linewidth=2.2, label="$z_{RHP}$")
    ax.semilogy(duty, fc_max / 1e3, color=SECONDARY, linewidth=2.0,
                label="$f_c\\leq z_{RHP}/5$")
    ax.axvline(0.26, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.plot([0.26], [583], "o", color=PRIMARY)
    ax.annotate("D=0.26\nz≈583 kHz", xy=(0.26, 583), xytext=(0.36, 700),
                fontsize=8.5, color=PRIMARY,
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0})
    ax.annotate("fc≤117 kHz", xy=(0.26, 117), xytext=(0.38, 80),
                fontsize=8.5, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.set_xlabel("占空比 D")
    ax.set_ylabel("频率 (kHz)")
    ax.set_xlim(0, 0.82)
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="upper right", frameon=False, prop={"size": 9})
    ax.set_title("RHP 零点随 D 升高而下降，限制环路带宽", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1 = plt.figure(figsize=(11.4, 6.6))
    gs1 = fig1.add_gridspec(2, 1, height_ratios=[1.25, 1.0], hspace=0.28)
    _buck_topology(fig1.add_subplot(gs1[0, 0]))
    _buck_waveforms(fig1.add_subplot(gs1[1, 0]))
    fig1.tight_layout()

    fig2, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 4.6), gridspec_kw={"width_ratios": [1.2, 1.0], "wspace": 0.26}
    )
    _boost_topology(ax1)
    _rhp(ax2)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.35", "buck-loop", output_dir),
        save_svg(fig2, "4.35", "boost-rhp", output_dir),
    ]
