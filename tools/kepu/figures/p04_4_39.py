"""4.39 热管理与可靠性：结到环境热阻网络与结温预算。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.39"]


def _thermal_network(output_dir: Path | None) -> Path:
    """结—壳—散热器—环境的热阻串联网络。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(9.6, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")

    nodes = [
        (1.0, "结温\n$T_j$", "#FDECEA", "#B03A2E"),
        (3.8, "壳温\n$T_c$", "#EAF2F8", "#0072B2"),
        (6.6, "散热器\n$T_s$", "#E8F5EE", "#009E73"),
        (9.4, "环境\n$T_a$", "#F4F6F7", "#555555"),
    ]
    for x, label, face, edge in nodes:
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.75, 1.75), 1.5, 1.1,
                boxstyle="round,pad=0.03,rounding_size=0.12",
                facecolor=face, edgecolor=edge, linewidth=1.4,
            )
        )
        ax.text(x, 2.3, label, ha="center", va="center", fontsize=10)

    links = [
        (1.75, 3.05, "$R_{th(j-c)}$\n0.1～5 °C/W", PRIMARY),
        (4.55, 5.85, "$R_{th(c-s)}$\nTIM 0.1～1", ACCENT),
        (7.35, 8.65, "$R_{th(s-a)}$\n0.5～20", SECONDARY),
    ]
    for x0, x1, label, color in links:
        ax.add_patch(
            FancyArrowPatch(
                (x0, 2.3), (x1, 2.3),
                arrowstyle="<|-|>", mutation_scale=12, linewidth=1.4, color=color,
            )
        )
        ax.text((x0 + x1) / 2, 2.55, label, ha="center", va="bottom", fontsize=8.5, color=color)

    ax.annotate(
        "热流 $P$（W）→",
        xy=(10.7, 1.35), xytext=(1.0, 1.35),
        fontsize=9.5, color=OKABE_ITO["orange"],
        arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 1.3},
    )
    ax.text(
        6.0, 0.55,
        "$T_j = T_a + P\\,(R_{th(j-c)} + R_{th(c-s)} + R_{th(s-a)})$",
        ha="center", fontsize=11.5,
    )
    ax.text(6.0, 4.55, "热阻串联：热量像电流，温差像电压", ha="center", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "4.39", "thermal-resistance-network", output_dir)


def _junction_budget(output_dir: Path | None) -> Path:
    """不同总热阻下，结温随功耗上升；125 °C 为常见上限。"""
    plt = setup_matplotlib()

    power = np.linspace(0, 500, 500)
    ambient = 40.0
    limit = 125.0

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    for rth, color, label in (
        (0.15, ACCENT, "$R_{th}=0.15$ °C/W"),
        (0.25, PRIMARY, "$R_{th}=0.25$ °C/W"),
        (0.35, SECONDARY, "$R_{th}=0.35$ °C/W"),
    ):
        ax.plot(power, ambient + power * rth, color=color, label=label)

    ax.axhline(limit, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax.text(8, limit + 3, "常见上限 $T_j=125$ °C", fontsize=9, color="#555555")

    p_example = 250.0
    ax.plot([p_example], [ambient + p_example * 0.25], "o", color=PRIMARY, markersize=6)
    ax.annotate(
        f"250 W, 0.25 °C/W\n$T_j={ambient + p_example * 0.25:.1f}$ °C",
        xy=(p_example, ambient + p_example * 0.25),
        xytext=(265, 70), fontsize=9, color=PRIMARY,
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0},
    )

    ax.set_xlabel("芯片功耗 $P$ (W)")
    ax.set_ylabel("结温 $T_j$ (°C)")
    ax.set_title("热阻每降 0.1 °C/W，500 W 时结温就降 50 °C")
    ax.set_xlim(0, 500)
    ax.set_ylim(30, 230)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.39", "junction-temperature-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _thermal_network(output_dir),
        _junction_budget(output_dir),
    ]
