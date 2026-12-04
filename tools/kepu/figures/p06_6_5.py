"""6.5 光电子与光子学：能带/发光谱与光纤/损耗窗口。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.5"]


def _band_and_spectrum(output_dir: Path | None) -> Path:
    """左：能带与吸收/复合发光；右：LED 宽谱与激光窄谱。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4))

    # (a) 能带示意
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.4, 5.2)
    ax1.axis("off")
    ax1.set_title("光子能量跨过 Eg，才能被吸收或复合发光")
    ax1.plot([0.5, 5.5], [1.0, 1.0], color=PRIMARY, lw=2.0)
    ax1.plot([0.5, 5.5], [3.4, 3.4], color=SECONDARY, lw=2.0)
    ax1.text(0.6, 0.75, "价带", fontsize=9, color=PRIMARY, va="top")
    ax1.text(0.6, 3.6, "导带", fontsize=9, color=SECONDARY)
    ax1.annotate("", xy=(2.2, 3.4), xytext=(2.2, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.4))
    ax1.text(2.32, 2.2, "Eg", fontsize=10, color=OKABE_ITO["grey"], va="center")

    ax1.annotate("", xy=(3.5, 3.2), xytext=(3.5, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax1.text(3.62, 2.2, "吸收\nhf > Eg", fontsize=8.5, color=PRIMARY, va="center")
    ax1.annotate("", xy=(4.7, 1.2), xytext=(4.7, 3.2),
                 arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8))
    ax1.text(4.82, 2.2, "复合\nhf ≈ Eg", fontsize=8.5, color=ACCENT, va="center")
    ax1.text(0.5, 4.4, "电子从价带跃迁到导带（吸收）\n或从导带落回价带（发光）",
             fontsize=8.5, color="#333333")

    # (b) 光谱
    wl = np.linspace(1250, 1370, 1200)
    led = np.exp(-0.5 * ((wl - 1310) / 22.0) ** 2)
    laser = np.exp(-0.5 * ((wl - 1310) / 0.7) ** 2)
    ax2.plot(wl, led, color=SECONDARY, lw=1.8, label="LED：自发辐射，谱宽几十 nm")
    ax2.plot(wl, laser, color=PRIMARY, lw=1.8, label="激光器：受激辐射，谱线很窄")
    ax2.fill_between(wl, 0, led, color=SECONDARY, alpha=0.10)
    ax2.set_xlim(1250, 1370)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("相对光强")
    ax2.set_title("同一中心波长，LED 宽谱 vs 激光窄谱")
    ax2.legend(loc="upper right", fontsize=8)
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.5", "6-5-band-emission", output_dir)


def _fiber_and_windows(output_dir: Path | None) -> Path:
    """左：光纤全反射；右：三个低损耗窗口。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4))

    # (a) 光纤示意
    ax1.set_xlim(0, 7)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.set_title("光纤：纤芯/包层折射率差把光关在芯内")
    ax1.add_patch(plt.Rectangle((0.4, 0.8), 6.2, 3.0, facecolor=OKABE_ITO["sky_blue"],
                                alpha=0.08, edgecolor=OKABE_ITO["sky_blue"], lw=1.2))
    ax1.add_patch(plt.Rectangle((0.4, 1.45), 6.2, 1.7, facecolor=PRIMARY, alpha=0.10,
                                edgecolor=PRIMARY, lw=1.2))
    ax1.text(3.5, 3.55, "包层 n$_2$", ha="center", fontsize=9, color=OKABE_ITO["sky_blue"])
    ax1.text(3.5, 2.3, "纤芯 n$_1$ > n$_2$", ha="center", fontsize=9, color=PRIMARY)
    xs = [0.6, 1.8, 3.0, 4.2, 5.4, 6.4]
    ys = [2.3, 1.5, 3.1, 1.5, 3.1, 1.5]
    ax1.plot(xs, ys, color=SECONDARY, lw=1.8)
    ax1.annotate("全反射", xy=(1.8, 1.5), xytext=(1.3, 0.95), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.text(0.4, 0.25, "入射角 > 临界角 θc 时，光在芯/包层界面被弹回", fontsize=8.5)

    # (b) 损耗窗口
    wl = np.linspace(780, 1650, 1200)
    loss = (0.18 + 0.9 * np.exp(-0.5 * ((wl - 850) / 35) ** 2)
            + 1.6 * np.exp(-0.5 * ((wl - 1380) / 60) ** 2)
            + 2.6 * np.exp(-0.5 * ((wl - 950) / 40) ** 2))
    loss = np.maximum(loss, 0.16)
    ax2.plot(wl, loss, color=PRIMARY, lw=1.8)
    for center, name in [(850, "850 nm\n多模短距"), (1310, "1310 nm\n零色散"), (1550, "1550 nm\n最低损耗")]:
        ax2.axvline(center, color=ACCENT, ls="--", lw=0.9, alpha=0.8)
        ax2.text(center, 3.3, name, ha="center", fontsize=8, color=ACCENT)
    ax2.set_xlim(780, 1650)
    ax2.set_ylim(0, 4.0)
    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("损耗 (dB/km，示意)")
    ax2.set_title("三个低损耗窗口：1550 nm 最低")
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.5", "6-5-fiber-windows", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_band_and_spectrum(output_dir), _fiber_and_windows(output_dir)]
