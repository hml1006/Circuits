"""6.2.1 DRAM 底层原理：1T1C 单元与保持时间/刷新。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.2.1"]


def _cell_and_refresh(output_dir: Path | None) -> Path:
    """左：1T1C 单元结构；右：电荷泄漏与周期刷新。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5))

    # (a) 1T1C 示意
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.set_title("1T1C：一个存取晶体管 + 一个存储电容")

    ax1.plot([0.4, 1.6], [4.3, 4.3], color=PRIMARY, lw=2.0)
    ax1.text(0.35, 4.3, "WL", ha="right", va="center", fontsize=9, color=PRIMARY)
    ax1.plot([1.6, 1.6], [3.95, 4.65], color=PRIMARY, lw=3.0)
    ax1.plot([1.85, 1.85], [3.75, 4.85], color=OKABE_ITO["grey"], lw=2.0)
    ax1.plot([1.85, 2.55], [4.65, 4.65], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([1.85, 2.55], [3.95, 3.95], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([2.55, 2.55], [0.9, 3.95], color=OKABE_ITO["sky_blue"], lw=2.0)
    ax1.text(2.55, 0.72, "BL", ha="center", fontsize=9, color=OKABE_ITO["sky_blue"])

    ax1.plot([2.55, 4.35], [4.65, 4.65], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([4.35, 4.35], [4.65, 2.9], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([3.85, 4.85], [2.9, 2.9], color=SECONDARY, lw=3.0)
    ax1.plot([3.85, 4.85], [2.6, 2.6], color=SECONDARY, lw=3.0)
    ax1.plot([4.35, 4.35], [2.6, 1.9], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([4.0, 4.7], [1.9, 1.9], color=OKABE_ITO["grey"], lw=2.0)
    ax1.plot([4.1, 4.6], [1.75, 1.75], color=OKABE_ITO["grey"], lw=1.6)
    ax1.plot([4.2, 4.5], [1.6, 1.6], color=OKABE_ITO["grey"], lw=1.2)

    ax1.text(2.15, 3.3, "存取\n晶体管", ha="center", fontsize=8.5)
    ax1.text(5.05, 2.75, "C$_s$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax1.text(4.35, 1.35, "GND", ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax1.text(0.4, 1.0, "WL 选中 → 电容与 BL 连通\n读后必须回写（破坏性读出）",
             ha="left", fontsize=8.5)

    # (b) 保持时间与刷新
    tau = 30.0
    t = np.linspace(0, 200, 3000)
    v64 = np.exp(-np.mod(t, 64.0) / tau)
    ax2.plot(t, v64, color=PRIMARY, lw=1.8, label="每 64 ms 刷新")
    v32 = np.exp(-np.mod(t, 32.0) / tau)
    ax2.plot(t, v32, color=ACCENT, lw=1.2, alpha=0.8, label="每 32 ms 刷新（高温/ DDR5）")
    ax2.axhline(0.5, color=SECONDARY, ls="--", lw=1.0)
    ax2.text(2, 0.53, "判决门限", color=SECONDARY, fontsize=8.5)
    ax2.annotate("", xy=(64, 1.0), xytext=(0, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.0))
    ax2.text(32, 1.04, "tREFI", ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax2.set_xlim(0, 200)
    ax2.set_ylim(0, 1.15)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电容电压（归一化）")
    ax2.set_title("电荷泄漏与刷新：漏到门限前必须补回")
    ax2.legend(loc="lower left", fontsize=8)
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.2.1", "6-2-1-cell-refresh", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_cell_and_refresh(output_dir)]
