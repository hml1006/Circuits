"""1.4 电荷与电流：电流的微观模型与两种速度。"""

from pathlib import Path

import numpy as np

from common import OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.4"]


def _micro_current(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_c, ax_v) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    # 左：导体内部的电子漂移
    ax_c.add_patch(
        plt.Rectangle(
            (0, 0), 1, 0.44, facecolor=OKABE_ITO["sky_blue"], alpha=0.12,
            edgecolor=OKABE_ITO["grey"], lw=1.2,
        )
    )
    for x in np.linspace(0.06, 0.94, 9):
        for y in (0.06, 0.19, 0.32, 0.40):
            ax_c.text(x, y, "+", ha="center", va="center", fontsize=8,
                      color=OKABE_ITO["grey"])
    for x in np.linspace(0.12, 0.88, 5):
        for y in (0.12, 0.26):
            ax_c.plot(x, y, "o", markersize=6, color=PRIMARY)
            ax_c.annotate(
                "",
                xy=(x - 0.06, y),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0),
            )
    ax_c.annotate(
        "",
        xy=(0.9, 0.52),
        xytext=(0.1, 0.52),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8),
    )
    ax_c.text(0.5, 0.56, "常规电流 I", ha="center", fontsize=11, color=SECONDARY)
    ax_c.text(0.5, -0.075, "蓝色电子向左漂移，方向与 I 相反", ha="center", fontsize=9)
    ax_c.text(0.5, -0.135, "I = n e S v（数密度 × 电荷 × 面积 × 漂移速度）",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_c.set_xlim(-0.03, 1.03)
    ax_c.set_ylim(-0.17, 0.62)
    ax_c.axis("off")
    ax_c.set_title("金属导体内的电流：电子缓慢定向漂移")

    # 右：三种速度的数量级
    names = ["电子漂移", "电子热运动", "电场传播"]
    speeds = [1e-4, 1e5, 3e8]
    colors = [PRIMARY, OKABE_ITO["orange"], SECONDARY]
    y = np.arange(len(names))
    ax_v.barh(y, speeds, color=colors, height=0.5)
    ax_v.set_yticks(y)
    ax_v.set_yticklabels(names)
    ax_v.invert_yaxis()
    ax_v.set_xscale("log")
    ax_v.set_xlim(1e-7, 1e13)
    ax_v.set_xticks([1e-6, 1e-2, 1e2, 1e6, 1e10])
    ax_v.set_xticklabels(["1e-6", "1e-2", "1e2", "1e6", "1e10"])
    for yi, sp in zip(y, speeds):
        ax_v.text(sp * 2.5, yi, f"{sp:.0e} m/s", va="center", fontsize=9)
    ax_v.set_xlabel("速度 (m/s，对数轴)")
    ax_v.set_title("电场近光速，电子漂移极慢")
    ax_v.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("电流是“全场同时动”，不是电子从电源跑到灯")
    fig.tight_layout()
    return save_svg(fig, "1.4", "charge-current-micro", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_micro_current(output_dir)]
