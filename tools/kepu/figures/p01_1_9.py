"""1.9 电功与电功率：铭牌电流与 1 度电可用时长。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.9"]


def _nameplate_energy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    names = ["电灯", "电视", "电水壶", "空调"]
    power = np.array([10.0, 100.0, 1500.0, 2200.0])
    current = power / 220.0
    hours = 1000.0 / power

    fig, (ax_i, ax_t) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    y = np.arange(len(names))
    bars = ax_i.barh(y, current, color=[ACCENT, ACCENT, SECONDARY, SECONDARY], height=0.55)
    ax_i.set_yticks(y)
    ax_i.set_yticklabels(names)
    ax_i.invert_yaxis()
    for bar, p, i in zip(bars, power, current):
        ax_i.text(
            bar.get_width() + 0.15,
            bar.get_y() + bar.get_height() / 2,
            f"{p:.0f} W → {i:.2f} A",
            va="center",
            fontsize=9,
        )
    ax_i.set_xlim(0, max(current) + 3.2)
    ax_i.set_xlabel("工作电流 (A)")
    ax_i.set_title("220 V 下：功率越大，电流越大")
    ax_i.grid(True, axis="x", linestyle="--")

    bars2 = ax_t.barh(y, hours, color=[ACCENT, ACCENT, SECONDARY, SECONDARY], height=0.55)
    ax_t.set_yticks(y)
    ax_t.set_yticklabels(names)
    ax_t.invert_yaxis()
    ax_t.set_xscale("log")
    for bar, t, p in zip(bars2, hours, power):
        ax_t.text(
            t * 1.15,
            bar.get_y() + bar.get_height() / 2,
            f"{t:.2f} h" if t < 1 else f"{t:.0f} h",
            va="center",
            fontsize=9,
        )
    ax_t.set_xlim(0.3, 260)
    ax_t.set_xlabel("消耗 1 kW·h 可用时间 (h，对数轴)")
    ax_t.set_title("同样 1 度电：功率小就用得久")
    ax_t.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("铭牌上的功率：既决定电流，也决定一度电能用多久")
    fig.tight_layout()
    return save_svg(fig, "1.9", "power-nameplate-energy", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_nameplate_energy(output_dir)]
