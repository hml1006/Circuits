"""1.5 电压与电阻：R=ρL/S 的尺寸效应与材料电阻率。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.5"]


def _resistivity(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_s, ax_r) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    # 左：同材料同长度，截面积变化带来的电阻变化
    areas = np.array([0.5, 1.0, 2.0])
    rho = 1.1e-6  # 镍铬合金
    resistance = rho * 1.0 / (areas * 1e-6)
    bars = ax_s.bar([f"{a:g}" for a in areas], resistance,
                    color=[SECONDARY, OKABE_ITO["orange"], ACCENT], width=0.55)
    for bar, r in zip(bars, resistance):
        ax_s.text(bar.get_x() + bar.get_width() / 2, r + 0.08, f"{r:.2f} Ω",
                  ha="center", fontsize=10)
    ax_s.set_ylim(0, max(resistance) * 1.28)
    ax_s.set_xlabel("横截面积 S (mm²)")
    ax_s.set_ylabel("电阻 R (Ω)")
    ax_s.set_title("同材料同长度：S 翻倍，R 减半")
    ax_s.text(1.0, max(resistance) * 1.15, "R = ρL/S，取 L = 1 m、镍铬 ρ = 1.1e-6 Ω·m",
              ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax_s.grid(True, axis="y", linestyle="--")

    # 右：不同材料的电阻率
    names = ["铜", "铝", "铁", "镍铬", "玻璃"]
    rho_values = [1.7e-8, 2.8e-8, 1.0e-7, 1.1e-6, 1e10]
    colors = [ACCENT, ACCENT, OKABE_ITO["orange"], SECONDARY, OKABE_ITO["grey"]]
    y = np.arange(len(names))
    ax_r.barh(y, rho_values, color=colors, height=0.55)
    ax_r.set_yticks(y)
    ax_r.set_yticklabels(names)
    ax_r.invert_yaxis()
    ax_r.set_xscale("log")
    ax_r.set_xlim(1e-9, 1e13)
    ax_r.set_xticks([1e-8, 1e-4, 1, 1e4, 1e8, 1e12])
    ax_r.set_xticklabels(["1e-8", "1e-4", "1", "1e4", "1e8", "1e12"])
    for yi, rv in zip(y, rho_values):
        ax_r.text(rv * 2.5, yi, f"{rv:.0e}", va="center", fontsize=9)
    ax_r.set_xlabel("电阻率 ρ (Ω·m，对数轴)")
    ax_r.set_title("导体到绝缘体：ρ 跨 18 个数量级")
    ax_r.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("电阻由材料与尺寸决定，不由电压电流决定")
    fig.tight_layout()
    return save_svg(fig, "1.5", "voltage-resistance-rho", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_resistivity(output_dir)]
