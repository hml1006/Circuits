"""4.36 充电管理：CC-CV 曲线与 PMIC 多路电源框图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.36"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=9, ls="-"):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2,
                  linestyle=ls)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _charge_curve(output_dir: Path | None):
    plt = setup_matplotlib()

    t = np.linspace(0, 2.6, 1400)
    t_trickle, t_cc, t_term = 0.15, 1.2, 2.4

    v = np.piecewise(
        t,
        [t < t_trickle, (t >= t_trickle) & (t < t_cc), t >= t_cc],
        [
            lambda x: 2.7 + (2.9 - 2.7) * x / t_trickle,
            lambda x: 2.9 + (4.2 - 2.9) * (x - t_trickle) / (t_cc - t_trickle),
            4.2,
        ],
    )
    i = np.piecewise(
        t,
        [t < t_trickle, (t >= t_trickle) & (t < t_cc),
         (t >= t_cc) & (t < t_term), t >= t_term],
        [
            0.3,
            3.0,
            lambda x: 3.0 * np.exp(-(x - t_cc) / 0.5),
            0.0,
        ],
    )

    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.plot(t, v, color=PRIMARY, linewidth=2.2, label="电池电压")
    ax.set_xlabel("时间 (h)")
    ax.set_ylabel("电池电压 (V)", color=PRIMARY)
    ax.set_ylim(2.5, 4.45)
    ax.tick_params(axis="y", colors=PRIMARY)

    ax2 = ax.twinx()
    ax2.plot(t, i, color=SECONDARY, linewidth=2.0, label="充电电流")
    ax2.set_ylabel("充电电流 (A)", color=SECONDARY)
    ax2.set_ylim(0, 3.6)
    ax2.tick_params(axis="y", colors=SECONDARY)

    for x0, x1, label, color, y_text in (
        (0, t_trickle, "涓流\n0.1C", OKABE_ITO["yellow"], 3.25),
        (t_trickle, t_cc, "CC 恒流\n1C", OKABE_ITO["sky_blue"], 2.62),
        (t_cc, t_term, "CV 恒压\n电流衰减", OKABE_ITO["orange"], 2.62),
    ):
        ax.axvspan(x0, x1, color=color, alpha=0.12, linewidth=0)
        ax.text((x0 + x1) / 2, y_text, label, ha="center", fontsize=8.5, color="#555555")

    ax.axvline(t_term, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.text(t_term + 0.04, 3.0, "0.1C\n终止", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_title("锂电池 CC-CV 充电曲线（3 Ah，1C = 3 A）", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.6)

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=False,
              prop={"size": 9})

    return save_svg(fig, "4.36", "charge-cccv", output_dir)


def _pmic_block(output_dir: Path | None):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((2.9, 1.4), 4.2, 4.9, fill=False, edgecolor=ACCENT,
                  linewidth=1.6, linestyle="--")
    )
    ax.text(3.05, 1.55, "PMIC", fontsize=10, color=ACCENT)

    _rect(ax, 0.2, 3.25, 1.8, 0.9, "VIN\n适配器 / 电池", fontsize=9)
    ax.annotate(
        "",
        xy=(2.88, 3.7),
        xytext=(2.02, 3.7),
        arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.5},
    )

    rails = [
        (5.35, "Buck1\n1.2 V / 3 A", OKABE_ITO["orange"], "1.2 V / 3 A"),
        (4.35, "Buck2\n1.8 V / 2 A", OKABE_ITO["orange"], "1.8 V / 2 A"),
        (3.00, "LDO1\n3.3 V / 300 mA", PRIMARY, "3.3 V / 300 mA"),
        (2.05, "LDO2\n2.5 V / 200 mA", PRIMARY, "2.5 V / 200 mA"),
    ]
    for y, label, color, out in rails:
        _rect(ax, 3.25, y, 3.7, 0.72, label, color="#EAF2F8", edge=color, fontsize=8.5)
        ax.annotate(
            "",
            xy=(7.55, y + 0.36),
            xytext=(6.95, y + 0.36),
            arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.3},
        )
        ax.text(7.68, y + 0.36, out, fontsize=8.5, va="center")

    _rect(ax, 3.25, 0.15, 3.7, 0.75, "数字控制\nI2C/SMBus · DVS · 上电时序",
          color="#E8F5EE", edge=ACCENT, fontsize=8)
    _rect(ax, 3.25, 6.45, 3.7, 0.6, "保护\nOVP / UVP / OCP / OTP",
          color="#FDE8E8", edge=OKABE_ITO["vermillion"], fontsize=8)

    ax.annotate(
        "",
        xy=(5.1, 6.45),
        xytext=(5.1, 6.3),
        arrowprops={"arrowstyle": "->", "color": OKABE_ITO["vermillion"], "lw": 1.2,
                    "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(5.1, 1.4),
        xytext=(5.1, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.set_title("PMIC 多路电源与数字控制/保护接口", fontsize=11)

    return save_svg(fig, "4.36", "pmic-block", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _charge_curve(output_dir),
        _pmic_block(output_dir),
    ]
