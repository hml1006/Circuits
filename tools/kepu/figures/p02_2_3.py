"""2.3 BJT：输出特性、负载线与三种组态。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.3"]


def _output_config(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_out, ax_cfg) = plt.subplots(
        1, 2, figsize=(11.2, 4.0), gridspec_kw={"width_ratios": [1.15, 1.0]}
    )

    # (a) 输出特性族 + 直流负载线 + Q 点
    vce = np.linspace(0.0, 12.0, 500)
    beta = 100.0
    va = 100.0
    colors = [OKABE_ITO["sky_blue"], ACCENT, SECONDARY, OKABE_ITO["reddish_purple"]]
    for ib_ua, color in zip((10, 20, 30, 40), colors):
        ic = beta * ib_ua * 1e-3 * (1.0 + vce / va)
        ic = np.where(vce < 0.2, beta * ib_ua * 1e-3 * vce / 0.2, ic)
        ax_out.plot(vce, ic, color=color, linewidth=1.3)
        ax_out.annotate(f"$I_B$={ib_ua} µA", xy=(11.2, ic[-1] - 0.12),
                        fontsize=8, color=color, ha="right", va="top")

    load = (12.0 - vce) / 3.0
    ax_out.plot(vce, load, color=OKABE_ITO["black"], linewidth=1.2, linestyle="--")
    q_ic, q_vce = 2.0, 6.0
    ax_out.plot([q_vce], [q_ic], "o", color=SECONDARY, zorder=4)
    ax_out.annotate("Q 点\n$I_B$=20 µA", xy=(q_vce, q_ic), xytext=(7.2, 2.55),
                    fontsize=9, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax_out.axvspan(0.0, 0.5, color=OKABE_ITO["grey"], alpha=0.15)
    ax_out.annotate("饱和区", xy=(0.32, 4.25), fontsize=9, color=OKABE_ITO["grey"],
                    ha="left", va="top")
    ax_out.annotate("放大区", xy=(7.0, 0.35), fontsize=9, color=PRIMARY)
    ax_out.set_xlim(0, 12)
    ax_out.set_ylim(0, 4.6)
    ax_out.set_xlabel("$V_{CE}$ (V)")
    ax_out.set_ylabel("$I_C$ (mA)")
    ax_out.set_title("(a) 输出特性族与直流负载线：偏置定 Q 点")
    ax_out.grid(True, linestyle="--")

    # (b) 三种组态的输入/输出/公共端
    ax_cfg.set_axis_off()
    configs = [
        ("共射", "输入 B", "输出 C", "公共 E", "增益高，反相"),
        ("共集", "输入 B", "输出 E", "公共 C", "增益≈1，同相"),
        ("共基", "输入 E", "输出 C", "公共 B", "增益高，同相"),
    ]
    y_positions = [0.78, 0.48, 0.18]
    for (name, vin_txt, vout_txt, common_txt, note), y in zip(configs, y_positions):
        ax_cfg.text(0.04, y + 0.05, name, fontsize=12, fontweight="bold",
                    va="center", color=PRIMARY)
        box = plt.Rectangle((0.22, y - 0.06), 0.30, 0.22, facecolor="#eef4fa",
                            edgecolor=PRIMARY, linewidth=1.0)
        ax_cfg.add_patch(box)
        ax_cfg.text(0.37, y + 0.05, "BJT", fontsize=10, ha="center", va="center",
                    color=PRIMARY)
        ax_cfg.annotate("", xy=(0.21, y + 0.05), xytext=(0.10, y + 0.05),
                        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2))
        ax_cfg.annotate("", xy=(0.64, y + 0.05), xytext=(0.53, y + 0.05),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
        ax_cfg.text(0.065, y - 0.09, vin_txt, fontsize=8.5, color=ACCENT)
        ax_cfg.text(0.585, y - 0.09, vout_txt, fontsize=8.5, color=SECONDARY)
        ax_cfg.text(0.72, y + 0.11, common_txt, fontsize=8.5, color=OKABE_ITO["grey"])
        ax_cfg.text(0.72, y - 0.02, note, fontsize=8.5, color=OKABE_ITO["black"])
    ax_cfg.text(0.02, 0.98, "(b) 三种组态：看信号从哪进、从哪出、谁接地",
                fontsize=10, va="top")
    ax_cfg.set_xlim(0, 1.05)
    ax_cfg.set_ylim(0.02, 1.04)

    fig.tight_layout()
    return save_svg(fig, "2.3", "bjt-output-config", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_output_config(output_dir)]
