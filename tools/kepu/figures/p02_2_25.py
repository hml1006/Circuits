"""2.25 信号完整性：反射振铃、眼图与端接方式三联图。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.25"]


def _ringing(ax):
    """源端与负载均不匹配时的多次反射阶梯。"""
    gamma_s, gamma_l = -2 / 3, 1.0
    a1 = 50 / (10 + 50)  # Rs=10, Z0=50
    t = np.linspace(0, 12, 8000)
    v = np.zeros_like(t)
    tau = 1.0
    for n in range(12):
        geo_sum = a1 * (1 + gamma_l) * sum(
            (gamma_s * gamma_l) ** k for k in range(n + 1)
        )
        mask = (t >= (2 * n + 1) * tau) & (t < (2 * n + 3) * tau)
        v[mask] = geo_sum

    ax.plot(t, v, color=PRIMARY, drawstyle="steps-post")
    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.annotate("首次过冲 1.67$V_s$", xy=(1, 1.667), xytext=(1.5, 1.42),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("多次反射后收敛到 $V_s$", xy=(10.5, 1.0), xytext=(5.2, 0.55),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.9)
    ax.set_xticks([0, 2, 4, 6, 8, 10, 12])
    ax.set_xlabel("时间（往返延迟 $\\tau$）")
    ax.set_ylabel("负载电压 / $V_s$")
    ax.set_title("(a) 两端不匹配 → 反射振铃")
    ax.grid(True, linestyle="--")


def _eye(ax, rng):
    """由随机码流叠加出的眼图。"""
    nbits = 220
    sps = 60
    bits = rng.integers(0, 2, nbits) * 2.0 - 1.0
    x = np.repeat(bits, sps)
    alpha = 0.16
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = y[i - 1] + alpha * (x[i] - y[i - 1])

    jitter = rng.normal(0, 1.2, nbits)
    traces = []
    for i in range(2, nbits - 2):
        shift = int(round(jitter[i]))
        seg = y[i * sps:(i + 2) * sps]
        if shift >= 0:
            traces.append(np.concatenate([np.zeros(shift) - bits[i], seg])[:2 * sps])
        else:
            traces.append(np.concatenate([seg[-shift:], np.zeros(-shift) + bits[i + 1]]))

    tt = np.arange(2 * sps) / sps
    for tr in traces[::3]:
        ax.plot(tt, tr, color=PRIMARY, alpha=0.16, linewidth=0.8)
    ax.axhline(0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax.annotate("眼高", xy=(1.0, -0.6), xytext=(1.05, 0.0),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, linewidth=1.0))
    ax.annotate("眼宽", xy=(0.45, 1.05), xytext=(0.55, 1.22),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.0))
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel("时间（UI）")
    ax.set_ylabel("归一化幅度")
    ax.set_title("(b) 眼图：张开越大，裕量越大")
    ax.grid(True, linestyle="--")


def _resistor(ax, x, y, vertical=True, w=0.06, h=0.18):
    if vertical:
        xy, ww, hh = (x - w, y - h), 2 * w, 2 * h
    else:
        xy, ww, hh = (x - h, y - w), 2 * h, 2 * w
    rect = Rectangle(
        xy, ww, hh,
        facecolor="white", edgecolor="black", linewidth=1.0, zorder=3,
    )
    ax.add_patch(rect)


def _ground(ax, x, y):
    for k, wid in enumerate((0.11, 0.07, 0.03)):
        ax.plot([x - wid, x + wid], [y - 0.06 * k, y - 0.06 * k], color="black", lw=1.1)


def _terminations(ax):
    """四种端接的简化示意：串联、并联、戴维南、AC。"""
    labels = ["串联", "并联", "戴维南", "AC"]
    for i, name in enumerate(labels):
        x0 = 0.25 + i * 2.0
        node = x0 + 1.25
        ax.text(x0 + 0.62, 2.08, name, ha="center", fontsize=10)

        # 驱动端与传输线
        ax.plot([x0, x0], [1.40, 0.82], color="black", lw=1.0)
        _ground(ax, x0, 0.78)
        ax.text(x0 + 0.12, 0.98, "驱动", fontsize=7.5)
        ax.plot([x0, node], [1.40, 1.40], color="black", lw=1.0)
        ax.plot([node, node], [1.40, 1.42], color="black", lw=1.0)

        if i == 0:
            _resistor(ax, x0 + 0.62, 1.40, vertical=False)
            ax.text(x0 + 0.62, 1.18, "$R_s$", fontsize=8, ha="center")
        elif i == 1:
            ax.plot([node, node], [1.40, 1.20], color="black", lw=1.0)
            _resistor(ax, node, 1.02)
            ax.plot([node, node], [0.84, 0.78], color="black", lw=1.0)
            _ground(ax, node, 0.75)
            ax.text(node + 0.14, 1.02, "$R_p$", fontsize=8)
        elif i == 2:
            # 上拉 R1 到 Vcc
            ax.plot([node, node], [1.40, 1.62], color="black", lw=1.0)
            _resistor(ax, node, 1.80)
            ax.plot([node, node], [1.98, 2.05], color="black", lw=1.0)
            ax.annotate("", xy=(node, 2.22), xytext=(node, 2.05),
                        arrowprops=dict(arrowstyle="->", lw=1.0))
            ax.text(node + 0.14, 2.12, "Vcc", fontsize=7.5)
            ax.text(node + 0.14, 1.80, "$R_1$", fontsize=8)
            # 下拉 R2 到地
            ax.plot([node, node], [1.40, 1.20], color="black", lw=1.0)
            _resistor(ax, node, 1.02)
            ax.plot([node, node], [0.84, 0.78], color="black", lw=1.0)
            _ground(ax, node, 0.75)
            ax.text(node + 0.14, 1.02, "$R_2$", fontsize=8)
        else:
            ax.plot([node, node], [1.40, 1.22], color="black", lw=1.0)
            _resistor(ax, node, 1.04)
            ax.plot([node, node], [0.86, 0.78], color="black", lw=1.0)
            ax.plot([node - 0.10, node + 0.10], [0.78, 0.78], color="black", lw=1.4)
            ax.plot([node - 0.10, node + 0.10], [0.68, 0.68], color="black", lw=1.4)
            ax.plot([node, node], [0.68, 0.58], color="black", lw=1.0)
            _ground(ax, node, 0.55)
            ax.text(node + 0.14, 1.04, "$R$", fontsize=8)
            ax.text(node + 0.14, 0.72, "$C$", fontsize=8)

    ax.set_xlim(0, 8.0)
    ax.set_ylim(0.4, 2.3)
    ax.axis("off")
    ax.set_title("(c) 常见端接：串联、并联、戴维南、AC")


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    rng = np.random.default_rng(7)
    fig = plt.figure(figsize=(11.0, 4.0))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.55])
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    _ringing(ax1)
    _eye(ax2, rng)
    _terminations(ax3)
    fig.tight_layout()
    return save_svg(fig, "2.25", "si-panels", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_panels(output_dir)]
