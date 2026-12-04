"""1.6 欧姆定律：线性伏安特性与电子漂移。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.6"]


def _vi_drift(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_vi, ax_d) = plt.subplots(1, 2, figsize=(8.8, 3.8))

    u = np.linspace(0.0, 10.0, 200)
    for resistance, color, label in (
        (1.0e3, PRIMARY, r"$R=1\,\mathrm{k\Omega}$"),
        (2.0e3, SECONDARY, r"$R=2\,\mathrm{k\Omega}$"),
    ):
        ax_vi.plot(u, u / resistance * 1.0e3, color=color, label=label)
    ax_vi.set_xlim(0, 10)
    ax_vi.set_ylim(0, 10)
    ax_vi.set_xlabel("电压 U (V)")
    ax_vi.set_ylabel("电流 I (mA)")
    ax_vi.set_title("线性电阻：I-U 是过原点直线")
    ax_vi.grid(True, linestyle="--")
    ax_vi.legend(loc="upper left")
    ax_vi.text(5.0, 1.1, "斜率 = 1/R", fontsize=10, color=OKABE_ITO["grey"])

    # 导体中的电子漂移示意
    ax_d.add_patch(
        plt.Rectangle(
            (0, 0), 1, 0.42, facecolor=OKABE_ITO["sky_blue"], alpha=0.15,
            edgecolor=OKABE_ITO["grey"],
        )
    )
    for x in np.linspace(0.08, 0.92, 8):
        for y in (0.08, 0.21, 0.34):
            ax_d.text(x, y, "+", ha="center", va="center", fontsize=9,
                      color=OKABE_ITO["grey"])
    for x in np.linspace(0.14, 0.86, 5):
        for y in (0.14, 0.28):
            ax_d.plot(x, y, "o", markersize=5, color=PRIMARY)
            ax_d.annotate(
                "",
                xy=(x - 0.055, y),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
            )
    ax_d.annotate(
        "",
        xy=(0.88, 0.52),
        xytext=(0.12, 0.52),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6),
    )
    ax_d.text(0.5, 0.555, "电场 E", ha="center", fontsize=10, color=SECONDARY)
    ax_d.text(0.5, -0.075, "常规电流方向 →（电子漂移方向相反）",
              ha="center", fontsize=9)
    ax_d.text(0.5, -0.14, "电子漂移速度约 0.1 mm/s，远小于电场传播速度",
              ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax_d.set_xlim(-0.03, 1.03)
    ax_d.set_ylim(-0.17, 0.64)
    ax_d.axis("off")
    ax_d.set_title("电场驱动电子漂移（示意）")

    fig.suptitle("宏观欧姆定律与微观漂移图像")
    fig.tight_layout()
    return save_svg(fig, "1.6", "ohm-vi-drift", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_vi_drift(output_dir)]
