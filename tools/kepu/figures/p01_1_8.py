"""1.8 串联与并联：等效电阻与分流比。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.8"]


def _equivalent_divider(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    r1 = 1.0  # kΩ
    r2 = np.logspace(-1.0, 1.0, 300)  # 0.1 到 10 kΩ
    series = r1 + r2
    parallel = r1 * r2 / (r1 + r2)

    fig, (ax_r, ax_i) = plt.subplots(1, 2, figsize=(8.8, 3.8))

    ax_r.semilogx(r2, series, color=PRIMARY, label=r"串联：$R_1+R_2$")
    ax_r.semilogx(r2, parallel, color=SECONDARY, label=r"并联：$R_1R_2/(R_1+R_2)$")
    ax_r.axhline(r1, color=OKABE_ITO["grey"], ls=":", lw=1.0, label=r"$R_1=1\,\mathrm{k\Omega}$")
    ax_r.set_xlim(0.1, 10)
    ax_r.set_ylim(0, 12)
    ax_r.set_xticks([0.1, 1.0, 10.0])
    ax_r.set_xticklabels(["0.1", "1", "10"])
    ax_r.set_xlabel(r"$R_2$ (kΩ)")
    ax_r.set_ylabel("等效电阻 (kΩ)")
    ax_r.set_title("串联越加越大，并联总小于最小支路")
    ax_r.grid(True, linestyle="--")
    ax_r.legend(loc="upper left", fontsize=9)

    ratio = r2 / r1
    fraction_r1 = ratio / (1.0 + ratio)
    fraction_r2 = 1.0 / (1.0 + ratio)
    ax_i.semilogx(ratio, fraction_r1, color=PRIMARY, label=r"$I_1/I$（$R_1$ 支路）")
    ax_i.semilogx(ratio, fraction_r2, color=SECONDARY, label=r"$I_2/I$（$R_2$ 支路）")
    ax_i.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_i.axhline(0.5, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_i.annotate(
        r"$R_2=R_1$ 时平分",
        xy=(1.0, 0.5),
        xytext=(1.4, 0.35),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax_i.text(4.0, 0.93, r"$I_1/I$（$R_1$ 支路）", color=PRIMARY, fontsize=9)
    ax_i.text(4.0, 0.04, r"$I_2/I$（$R_2$ 支路）", color=SECONDARY, fontsize=9)
    ax_i.set_xlim(0.1, 10)
    ax_i.set_ylim(0, 1.0)
    ax_i.set_xticks([0.1, 1.0, 10.0])
    ax_i.set_xticklabels(["0.1", "1", "10"])
    ax_i.set_xlabel(r"$R_2/R_1$")
    ax_i.set_ylabel("电流占比")
    ax_i.set_title("分流：电阻越小，分到的电流越大")
    ax_i.grid(True, linestyle="--")

    fig.suptitle("串联分压、并联分流：等效电阻与电流分配")
    fig.tight_layout()
    return save_svg(fig, "1.8", "series-parallel-equivalent", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_equivalent_divider(output_dir)]
