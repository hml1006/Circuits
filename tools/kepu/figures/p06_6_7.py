"""6.7 可靠性与失效分析：浴盆曲线与加速/失效机理。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.7"]


def _bathtub(output_dir: Path | None) -> Path:
    """失效率随时间的浴盆曲线与三段措施。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.4, 4.4))

    t = np.linspace(0.01, 10, 2000)
    y = 2.4 * np.exp(-t / 1.1) + 0.38 + 0.010 * np.exp((t - 5.5) / 0.9)
    ax.plot(t, y, color=PRIMARY, lw=2.2)
    ax.set_yscale("log")
    ax.set_ylim(0.2, 30)
    ax.set_xlim(0, 10)

    ax.axvspan(0, 3.0, color=SECONDARY, alpha=0.10)
    ax.axvspan(3.0, 7.0, color=ACCENT, alpha=0.10)
    ax.axvspan(7.0, 10, color=OKABE_ITO["orange"], alpha=0.12)
    ax.text(1.4, 0.28, "早期失效\n老化筛选 / 工艺控制", ha="center", fontsize=9,
            color=SECONDARY)
    ax.text(5.0, 0.28, "偶然失效\n降额 / 冗余 / 防护", ha="center", fontsize=9,
            color=ACCENT)
    ax.text(8.5, 0.28, "耗损失效\n寿命预测 / 热管理", ha="center", fontsize=9,
            color=OKABE_ITO["orange"])

    ax.set_xlabel("使用时间（寿命归一化）")
    ax.set_ylabel("失效率 λ(t)（对数刻度）")
    ax.set_title("浴盆曲线：三段失效率主导因素不同")
    ax.grid(True, which="both", ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.7", "6-7-bathtub", output_dir)


def _accel_and_mechanisms(output_dir: Path | None) -> Path:
    """左：Arrhenius 加速因子；右：应力—失效机理分布。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5))

    # (a) Arrhenius AF
    k = 8.617e-5
    t_use = 55 + 273.15
    ts = np.linspace(70, 150, 400)
    for ea, color, ls in [(0.7, PRIMARY, "-"), (1.0, SECONDARY, "--")]:
        af = np.exp((ea / k) * (1 / t_use - 1 / (ts + 273.15)))
        ax1.semilogy(ts, af, color=color, lw=1.9, ls=ls, label=f"Ea = {ea:.1f} eV")
    ax1.axvline(125, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax1.text(126, 2, "125°C 试验", fontsize=8.5, color=OKABE_ITO["grey"])
    ax1.set_xlim(70, 150)
    ax1.set_ylim(1, 1e4)
    ax1.set_xlabel("试验温度 (°C)")
    ax1.set_ylabel("加速因子 AF（相对 55°C）")
    ax1.set_title("Arrhenius：温度越高，失效越快")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(True, which="both", ls="--")

    # (b) 失效机理分布
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.set_xlabel("温度 / 温度循环 →")
    ax2.set_ylabel("电场 / 电流密度 →")
    ax2.set_title("典型失效机理落在不同应力区")
    boxes = [
        (2.3, 8.2, "TDDB\n栅氧击穿", SECONDARY),
        (2.0, 4.8, "HCI\n热载流子", OKABE_ITO["orange"]),
        (6.6, 7.8, "电迁移 EM\n大电流+高温", PRIMARY),
        (7.4, 3.8, "焊点疲劳\n温度循环", ACCENT),
        (4.6, 1.8, "ESD / EOS\n瞬态过应力", OKABE_ITO["grey"]),
    ]
    for x, y, text, color in boxes:
        ax2.add_patch(plt.Rectangle((x - 1.45, y - 0.75), 2.9, 1.5, facecolor=color,
                                    alpha=0.14, edgecolor=color, lw=1.3))
        ax2.text(x, y, text, ha="center", va="center", fontsize=8.5)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.grid(True, ls="--", alpha=0.5)

    fig.tight_layout()
    return save_svg(fig, "6.7", "6-7-accel-mech", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_bathtub(output_dir), _accel_and_mechanisms(output_dir)]
