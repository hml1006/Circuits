"""1.3 量子力学基础：无限深势阱与能带示意。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.3"]


def _infinite_well(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    a = 1.0  # nm
    e1 = 0.376  # eV，1 nm 阱的基态能量
    x = np.linspace(0.0, a, 400)

    fig, (ax_w, ax_e) = plt.subplots(1, 2, figsize=(8.6, 4.0))

    ax_w.plot([0, 0], [0, 6.6], color=OKABE_ITO["black"], lw=2.0)
    ax_w.plot([a, a], [0, 6.6], color=OKABE_ITO["black"], lw=2.0)
    for n, color in zip((1, 2, 3), (PRIMARY, SECONDARY, ACCENT)):
        energy = e1 * n**2
        psi = np.sqrt(2.0 / a) * np.sin(n * np.pi * x / a)
        ax_w.plot(x, energy + 0.16 * psi, color=color, label=f"n={n}，E={energy:.2f} eV")
        ax_w.axhline(energy, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax_w.set_xlim(-0.08, a + 0.08)
    ax_w.set_ylim(0, 6.6)
    ax_w.set_xlabel("位置 x (nm)")
    ax_w.set_ylabel("能量 (eV)")
    ax_w.set_title("无限深势阱：波函数与能级")
    ax_w.grid(True, axis="y", linestyle="--")
    ax_w.legend(loc="upper left", fontsize=8)

    n = np.arange(1, 5)
    energy = e1 * n**2
    ax_e.plot(n, energy, "o-", color=PRIMARY)
    offsets = [(8, 8), (-42, 10), (-42, 10), (-42, 8)]
    for nn, ee, offset in zip(n, energy, offsets):
        ax_e.annotate(
            f"{ee:.2f} eV",
            xy=(nn, ee),
            xytext=offset,
            textcoords="offset points",
            fontsize=9,
            color=PRIMARY,
        )
    ax_e.set_xlim(0.5, 4.5)
    ax_e.set_ylim(0, 6.8)
    ax_e.set_xticks(n)
    ax_e.set_xlabel("量子数 n")
    ax_e.set_ylabel(r"能级 $E_n$ (eV)")
    ax_e.set_title(r"能级按 $n^2$ 增长")
    ax_e.grid(True, linestyle="--")

    fig.suptitle("一维无限深势阱：边界条件把能量分成离散台阶")
    fig.tight_layout()
    return save_svg(fig, "1.3", "infinite-well", output_dir)


def _band_diagram(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.8), sharey=True)
    cases = [
        ("导体", None, "导带与价带重叠，部分填充"),
        ("半导体", 2.6, "Eg ≈ 1.12 eV（Si）"),
        ("绝缘体", 5.2, "Eg ≈ 9 eV（SiO₂）"),
    ]

    for ax, (name, gap, note) in zip(axes, cases):
        if gap is None:
            ax.add_patch(
                plt.Rectangle((0, 0), 1, 4.0, facecolor=OKABE_ITO["sky_blue"],
                              alpha=0.45, edgecolor=OKABE_ITO["blue"])
            )
            ax.axhline(2.0, color=OKABE_ITO["black"], ls="--", lw=1.0)
            ax.text(0.5, 3.55, "导带", ha="center", va="center", fontsize=11)
            ax.text(0.5, 0.55, "价带", ha="center", va="center", fontsize=11)
            ax.text(0.5, 2.12, "E_F", ha="center", va="bottom", fontsize=9)
        else:
            ax.add_patch(
                plt.Rectangle((0, 0), 1, 2.0, facecolor=OKABE_ITO["sky_blue"],
                              alpha=0.45, edgecolor=OKABE_ITO["blue"])
            )
            ax.add_patch(
                plt.Rectangle((0, 2.0 + gap), 1, 2.0, facecolor=OKABE_ITO["orange"],
                              alpha=0.35, edgecolor=OKABE_ITO["orange"])
            )
            ax.text(0.5, 1.0, "价带（满）", ha="center", va="center", fontsize=10)
            ax.text(0.5, 3.0 + gap, "导带（空）", ha="center", va="center", fontsize=10)
            ax.annotate(
                "",
                xy=(0.5, 2.0),
                xytext=(0.5, 2.0 + gap),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
            )
            ax.text(0.55, 2.0 + gap / 2, "禁带", va="center", fontsize=10)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 10.2)
        ax.set_xticks([])
        ax.set_title(name)
        ax.text(0.5, 9.6, note, ha="center", va="top", fontsize=9, color=OKABE_ITO["grey"])

    axes[0].set_ylabel("能量（示意）")
    fig.suptitle("导体、半导体与绝缘体的能带对比（带隙高度非严格按比例）")
    fig.tight_layout()
    return save_svg(fig, "1.3", "band-diagram", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_infinite_well(output_dir), _band_diagram(output_dir)]
