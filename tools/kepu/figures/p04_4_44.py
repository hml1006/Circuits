"""4.44 RFIC 接收机：三种架构链与镜像频率折叠。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.44"]


def _block(ax, x, y, w, h, text, facecolor, edgecolor, fontsize=7.8):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=1.1,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, color="#222222")


def _chain(ax, y, label, blocks, lo_text, color):
    from matplotlib.patches import FancyArrowPatch

    ax.text(0.15, y + 0.28, label, fontsize=9.2, color=color,
            fontweight="bold", ha="left", va="center")
    x = 1.3
    bw, bh, gap = 1.05, 0.62, 0.16
    for i, text in enumerate(blocks):
        _block(ax, x, y, bw, bh, text, "#EAF2F8", PRIMARY)
        if i < len(blocks) - 1:
            ax.add_patch(
                FancyArrowPatch(
                    (x + bw + 0.01, y + bh / 2),
                    (x + bw + gap - 0.02, y + bh / 2),
                    arrowstyle="-|>", color="#333333", linewidth=1.0,
                    mutation_scale=8,
                )
            )
        x += bw + gap
    ax.text(x - 0.05, y + bh / 2, lo_text, fontsize=7.6, color=SECONDARY,
            ha="left", va="center")


def _architectures(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(11.2, 5.8))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    _chain(
        ax, 4.65, "超外差",
        ["天线\nRF 滤波", "LNA", "RF 滤波", "混频 1", "IF 滤波\n放大", "混频 2", "基带\nADC"],
        "LO1=RF-IF1\nLO2=IF1", SECONDARY,
    )
    _chain(
        ax, 2.65, "零中频",
        ["天线\nRF 滤波", "LNA", "I/Q 混频", "低通滤波", "VGA", "ADC"],
        "LO=RF（正交）", PRIMARY,
    )
    _chain(
        ax, 0.65, "低中频",
        ["天线\nRF 滤波", "LNA", "I/Q 混频", "复数带通", "ADC", "数字下变频"],
        "LO=RF±IF", ACCENT,
    )

    ax.text(1.35, 5.72, "三种接收机架构：变频次数与镜像处理方式不同",
            fontsize=12, fontweight="bold", color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.44", "receiver-architectures", output_dir)


def _image_frequency(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_rf, ax_if) = plt.subplots(
        2, 1, figsize=(9.4, 5.6), gridspec_kw={"height_ratios": [1.15, 0.75]}
    )

    f_lo, f_if = 1400.0, 175.42
    f_rf = f_lo + f_if
    f_im = f_lo - f_if

    for ax in (ax_rf, ax_if):
        ax.set_yticks([])
        for spine in ["left", "right", "top"]:
            ax.spines[spine].set_visible(False)

    ax_rf.set_xlim(1150, 1650)
    ax_rf.set_ylim(0, 1.35)
    ax_rf.axvline(f_lo, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax_rf.text(f_lo, 1.18, "LO\n1400 MHz", ha="center", fontsize=8.4,
               color="#555555")
    ax_rf.annotate("", xy=(f_lo, 0.72), xytext=(f_rf, 0.72),
                   arrowprops={"arrowstyle": "<->", "color": "#777777", "lw": 1.0})
    ax_rf.text((f_lo + f_rf) / 2, 0.78, "IF", ha="center", fontsize=8.4,
               color="#555555")
    ax_rf.annotate("", xy=(f_lo, 0.52), xytext=(f_im, 0.52),
                   arrowprops={"arrowstyle": "<->", "color": "#777777", "lw": 1.0})
    ax_rf.text((f_lo + f_im) / 2, 0.58, "IF", ha="center", fontsize=8.4,
               color="#555555")

    ax_rf.plot([f_rf], [0.95], marker="v", markersize=11, color=ACCENT)
    ax_rf.text(f_rf, 1.02, "有用信号\n1575.42 MHz", ha="center", fontsize=8.6,
               color=ACCENT)
    ax_rf.plot([f_im], [0.95], marker="v", markersize=11, color=SECONDARY)
    ax_rf.text(f_im, 1.02, "镜像\n1224.58 MHz", ha="center", fontsize=8.6,
               color=SECONDARY)
    ax_rf.set_xlabel("射频频率 (MHz)")
    ax_rf.set_title("超外差：有用信号与镜像关于 LO 对称，混频后落到同一中频",
                    fontsize=10.5, fontweight="bold", color="#333333")

    ax_if.set_xlim(0, 360)
    ax_if.set_ylim(0, 1.05)
    ax_if.plot([f_if, f_if], [0, 0.85], color=SECONDARY, linewidth=6, alpha=0.7)
    ax_if.text(f_if, 0.92, "两者重叠在 IF = 175.42 MHz", ha="center",
               fontsize=9, color=SECONDARY)
    ax_if.set_xlabel("中频 (MHz)")
    ax_if.text(5, 0.18, "若 LO=RF（零中频），镜像就是自身，改用 I/Q 两路分离正负频率。",
               fontsize=8.6, color=PRIMARY)

    fig.tight_layout()
    return save_svg(fig, "4.44", "image-frequency-fold", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _architectures(output_dir),
        _image_frequency(output_dir),
    ]
