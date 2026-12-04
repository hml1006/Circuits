"""4.49 MEMS 力学与传感器：悬臂梁、集总模型、幅频与惠斯通电桥。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.49"]


def _beam(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(a) 悬臂梁：固定端弯矩最大", fontsize=10)

    ax.add_patch(
        Rectangle(
            (0.04, 0.30), 0.07, 0.45, facecolor="#BBBBBB", edgecolor="#666666"
        )
    )
    ax.add_patch(
        Rectangle(
            (0.11, 0.50), 0.68, 0.05, facecolor="#9CC3E5", edgecolor=PRIMARY, linewidth=1.2
        )
    )
    ax.annotate(
        "", xy=(0.79, 0.40), xytext=(0.79, 0.62),
        arrowprops={"arrowstyle": "-|>", "color": SECONDARY, "lw": 1.6},
    )
    ax.text(0.80, 0.44, "$F$", fontsize=10, color=SECONDARY)
    ax.text(0.79, 0.31, "$w_{max}$", fontsize=10, color=SECONDARY, ha="center")
    ax.annotate(
        "", xy=(0.11, 0.22), xytext=(0.79, 0.22),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.45, 0.15, "长度 $L$", fontsize=9.5, color="#555555", ha="center")
    ax.text(0.13, 0.60, "厚度 $h$", fontsize=9, color="#333333")
    ax.text(0.05, 0.80, "固定端", fontsize=9, color="#333333")
    ax.text(0.70, 0.80, "自由端", fontsize=9, color="#333333")


def _lumped(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(b) 质量-弹簧-阻尼模型", fontsize=10)

    ax.plot([0.15, 0.75], [0.90, 0.90], color="#666666", linewidth=2.0)
    spring_x = 0.45
    ys = np.linspace(0.88, 0.66, 9)
    xs = np.array([spring_x + (0.05 if i % 2 else -0.05) for i in range(len(ys))])
    xs[0] = spring_x
    xs[-1] = spring_x
    ax.plot(xs, ys, color=PRIMARY, linewidth=1.4)
    ax.text(0.51, 0.79, "$k$", fontsize=10, color=PRIMARY)

    ax.add_patch(
        Rectangle(
            (0.32, 0.40), 0.26, 0.20, facecolor="#F5D6C3", edgecolor=SECONDARY, linewidth=1.2
        )
    )
    ax.text(0.45, 0.50, "$m$", fontsize=11, ha="center", va="center")

    ax.plot([0.58, 0.72], [0.60, 0.60], color=ACCENT, linewidth=1.2)
    ax.plot([0.72, 0.72], [0.60, 0.44], color=ACCENT, linewidth=1.2)
    ax.add_patch(
        Rectangle(
            (0.66, 0.30), 0.12, 0.14, facecolor="white", edgecolor=ACCENT, linewidth=1.2
        )
    )
    ax.plot([0.69, 0.75], [0.40, 0.34], color=ACCENT, linewidth=1.2)
    ax.plot([0.69, 0.75], [0.34, 0.40], color=ACCENT, linewidth=1.2)
    ax.plot([0.66, 0.78], [0.28, 0.28], color="#666666", linewidth=1.6)
    ax.text(0.80, 0.37, "$c$", fontsize=10, color=ACCENT)

    ax.annotate(
        "", xy=(0.62, 0.55), xytext=(0.32, 0.55),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.47, 0.60, "$x$", fontsize=10, color="#555555", ha="center")


def _response(ax) -> None:
    r = np.logspace(-1, 1, 700)
    for zeta, color, label in (
        (0.05, SECONDARY, r"$\zeta=0.05$"),
        (0.2, OKABE_ITO["orange"], r"$\zeta=0.2$"),
        (0.7, PRIMARY, r"$\zeta=0.7$"),
    ):
        mag = 1 / np.sqrt((1 - r**2) ** 2 + (2 * zeta * r) ** 2)
        ax.semilogx(r, 20 * np.log10(mag), color=color, label=label)
    ax.axhline(0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax.set_xlabel("频率比 $f/f_0$")
    ax.set_ylabel("位移幅值 (dB)")
    ax.set_title(r"(c) $\zeta$ 越小峰越高，$Q\approx1/(2\zeta)$", fontsize=10)
    ax.set_ylim(-40, 30)
    ax.grid(True, which="both", linestyle="--", alpha=0.55)
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)


def _bridge(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(d) 压阻全桥：两增两减", fontsize=10)

    top, right, bottom, left = (0.5, 0.86), (0.82, 0.55), (0.5, 0.24), (0.18, 0.55)

    def resistor(p, q, label):
        p = np.array(p)
        q = np.array(q)
        vec = q - p
        length = np.hypot(*vec)
        u = vec / length
        n = np.array([-u[1], u[0]])
        ts = np.linspace(0.2, 0.8, 7)
        offsets = [0, 0.025, -0.025, 0.025, -0.025, 0.025, 0]
        pts = [p + u * length * t + n * o for t, o in zip(ts, offsets)]
        xs = [p[0]] + [pt[0] for pt in pts] + [q[0]]
        ys = [p[1]] + [pt[1] for pt in pts] + [q[1]]
        ax.plot(xs, ys, color=PRIMARY, linewidth=1.3)
        mid = p + u * length * 0.5 + n * 0.09
        ax.text(mid[0], mid[1], label, fontsize=8.5, ha="center", va="center")

    resistor(top, right, "$R+\\Delta R$")
    resistor(right, bottom, "$R-\\Delta R$")
    resistor(bottom, left, "$R-\\Delta R$")
    resistor(left, top, "$R+\\Delta R$")

    ax.plot([top[0], top[0]], [0.93, 0.86], color="#333333", linewidth=1.0)
    ax.plot([bottom[0], bottom[0]], [0.10, 0.24], color="#333333", linewidth=1.0)
    ax.text(0.53, 0.94, "$V_s$", fontsize=10)
    ax.plot([left[0], 0.06], [left[1], left[1]], color=SECONDARY, linewidth=1.2)
    ax.plot([right[0], 0.94], [right[1], right[1]], color=SECONDARY, linewidth=1.2)
    ax.text(0.03, 0.58, "$V_{out}$", fontsize=9.5, color=SECONDARY)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.4))
    _beam(axes[0][0])
    _lumped(axes[0][1])
    _response(axes[1][0])
    _bridge(axes[1][1])
    fig.tight_layout()
    return [save_svg(fig, "4.49", "mems-mechanics-sensors", output_dir)]
