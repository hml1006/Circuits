"""2.25 信号完整性：反射振铃、眼图与端接方式三联图。"""

import math
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.ticker import NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    circuit,
    dot_graph,
    flow_nodes,
    heatmap,
    panel_grid,
    point,
    save,
    timing,
)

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


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.25）：按逐章清单补图
# ---------------------------------------------------------------------------


def _timing_nm(output_dir: Path | None) -> Path:
    """2.1 三大维度：建立/保持时间窗口与噪声容限（V_OH=2.4, V_IH=2.0, V_IL=0.8, V_OL=0.4 V）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3)

    timing(
        ax1,
        [
            {"name": "CLK", "kind": "clk", "t0": 0, "t1": 6, "period": 2},
            {
                "name": "D",
                "kind": "levels",
                "levels": [
                    (0, 0.3, 0), (0.3, 1.5, 1), (1.5, 2.3, 0),
                    (2.3, 3.5, 1), (3.5, 4.4, 0), (4.4, 5.5, 1), (5.5, 6, 0),
                ],
            },
        ],
        t_max=6,
        marks=[(1.0, "采样沿")],
        phases=[(0.4, 1.0, "$t_{su}$"), (1.0, 1.5, "$t_h$")],
    )
    ax1.set_title("(a) 建立时间 $t_{su}$ 与保持时间 $t_h$", fontsize=10)

    ax2.set_xlim(0, 2.0)
    ax2.set_ylim(0, 2.9)
    for v, label, c in (
        (2.4, "$V_{OH(min)}$ 2.4 V", GREEN),
        (2.0, "$V_{IH(min)}$ 2.0 V", GREEN),
        (0.8, "$V_{IL(max)}$ 0.8 V", SKY),
        (0.4, "$V_{OL(max)}$ 0.4 V", SKY),
    ):
        ax2.axhline(v, color=c, lw=1.2)
        ax2.text(1.04, v + 0.07, label, va="bottom", fontsize=8, color="#333333",
                 bbox=dict(facecolor="white", edgecolor="none", pad=0.4))
    ax2.axhspan(2.0, 2.4, color=GREEN, alpha=0.18, lw=0)
    ax2.axhspan(0.4, 0.8, color=SKY, alpha=0.22, lw=0)
    ax2.annotate("", xy=(0.28, 2.4), xytext=(0.28, 2.0),
                 arrowprops=dict(arrowstyle="<->", color="#006644", lw=1.4))
    ax2.text(0.34, 2.2, "$NM_H$ = 0.4 V", va="center", fontsize=8.5, color="#006644")
    ax2.annotate("", xy=(0.28, 0.8), xytext=(0.28, 0.4),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.4))
    ax2.text(0.34, 0.6, "$NM_L$ = 0.4 V", va="center", fontsize=8.5, color=PRIMARY)
    ax2.text(0.95, 1.4, "门限之间\n不可靠区", ha="center", va="center", fontsize=8, color="#777777")
    ax2.set_yticks([])
    ax2.set_xticks([])
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("(b) 噪声容限：高低各留 0.4 V", fontsize=10)
    return save(fig, "2.25", "si-timing-nm", output_dir)


def _critical_length(output_dir: Path | None) -> Path:
    """2.2 临界长度随上升时间变化：FR-4 内层 55、外层 70 ps/cm，1 ns 对应 2.4-3.0 cm。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    tr = np.linspace(0.1, 3.0, 300)
    l55 = tr * 1000 / (6 * 55)
    l70 = tr * 1000 / (6 * 70)
    ax.plot(tr, l70, color=SECONDARY, lw=1.8, label="FR-4 外层 $t_{pd,unit}$ = 70 ps/cm")
    ax.plot(tr, l55, color=PRIMARY, lw=1.8, label="FR-4 内层 $t_{pd,unit}$ = 55 ps/cm")
    ax.fill_between(tr, l70, l55, color=GREY, alpha=0.22, lw=0)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.plot([1.0, 1.0], [1000 / 420, 1000 / 330], "o", color=ORANGE, ms=6)
    ax.annotate("$t_r$ = 1 ns：临界长度 2.4-3.0 cm", xy=(1.0, 2.7), xytext=(0.1, 5.4),
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(0.08, 9.4, "线上方：$l > t_r/(6 t_{pd,unit})$\n走线必须按传输线处理", fontsize=8.5, color="#333333")
    ax.text(1.45, 1.3, "线下方：集总模型够用", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 14)
    ax.set_xlabel("信号上升时间 $t_r$ (ns)")
    ax.set_ylabel("临界走线长度 $l$ (cm)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("上升沿越快，临界长度越短：1 ns 约 2.4-3.0 cm", fontsize=10)
    return save(fig, "2.25", "si-critical-length", output_dir)


def _gamma(output_dir: Path | None) -> Path:
    """3.1 反射系数：Z1=50 欧时 Γ 随不连续点阻抗 Z2 单调上升，75 欧处 +0.2。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    z2 = np.logspace(0.7, 4, 600)
    g = (z2 - 50) / (z2 + 50)
    ax.semilogx(z2, g, color=PRIMARY, lw=2.0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(50, color=GREY, ls=":", lw=1.0)
    for zz, gg, lab, tx, ty, c in (
        (50, 0.0, "匹配 50 $\\Omega$：$\\Gamma$ = 0", 90, -0.38, GREEN),
        (75, 0.2, "负载 75 $\\Omega$：$\\Gamma$ = +0.2", 10, 0.45, SECONDARY),
        (25, -1 / 3, "负载 25 $\\Omega$：$\\Gamma$ = -0.33", 22, -0.78, SECONDARY),
    ):
        ax.plot([zz], [gg], "o", color=c, ms=6)
        ax.annotate(lab, xy=(zz, gg), xytext=(tx, ty), fontsize=8.5, color=c,
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.8))
    ax.text(6.0, 0.8, "开路 $Z_2 \\to \\infty$：$\\Gamma \\to +1$", fontsize=8.5, color="#333333")
    ax.text(220, -0.72, "短路 $Z_2 \\to 0$：$\\Gamma \\to -1$", fontsize=8.5, color="#333333")
    ax.set_xlim(5, 1e4)
    ax.set_ylim(-1.05, 1.1)
    ax.set_xlabel("不连续点阻抗 $Z_2$ ($\\Omega$，对数刻度)")
    ax.set_ylabel("反射系数 $\\Gamma$")
    ax.grid(True, which="both", ls="--")
    ax.set_title("反射系数：阻抗越偏离 50 $\\Omega$，弹回的越多", fontsize=10)
    return save(fig, "2.25", "si-gamma", output_dir)


def _bounce(output_dir: Path | None) -> Path:
    """3.3 反弹图：源端 Γ_S=-0.3、负载 Γ_L=+0.2，右侧为负载端阶梯波形（稳态 1.132）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.8, width_ratios=[1.15, 1.0])
    gl, gs = 0.2, -0.3
    amps = [1.0]
    for _ in range(5):
        amps.append(amps[-1] * (gl if len(amps) % 2 == 1 else gs))
    labels = ["1.000", "+0.200", "-0.060", "+0.018", "-0.005", "+0.002"]
    for k, amp in enumerate(amps):
        x0, x1 = (0.0, 1.0) if k % 2 == 0 else (1.0, 0.0)
        ax1.plot([x0, x1], [k, k + 1], color=PRIMARY, lw=1.8)
        ax1.text(0.5, k + 0.72, labels[k], fontsize=8, color=PRIMARY, va="center", ha="center")
    ax1.text(0.0, -0.42, "$\\Gamma_S$ = -0.3", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(1.0, -0.42, "$\\Gamma_L$ = +0.2", ha="center", fontsize=8, color=SECONDARY)
    ax1.set_xlim(-0.3, 1.3)
    ax1.set_ylim(-0.9, 6.2)
    ax1.set_xticks([0, 1], ["源端", "负载"])
    ax1.set_xlabel("距离")
    ax1.set_ylabel("时间（以 $t_{pd}$ 为单位）")
    ax1.set_title("(a) 反弹图：每次反射乘 $\\Gamma_L$ 或 $\\Gamma_S$", fontsize=10)
    ax1.grid(True, ls="--")

    t = np.linspace(0, 9, 2000)
    v = np.zeros_like(t)
    for n in range(4):
        vn = 1.2 * sum((-0.06) ** k for k in range(n + 1))
        v[(t >= 2 * n + 1) & (t < 2 * n + 3)] = vn
    ax2.plot(t, v, color=PRIMARY, lw=1.8, drawstyle="steps-post")
    ax2.axhline(1.132, color=GREY, ls="--", lw=1.0)
    ax2.text(8.8, 1.16, "稳态 1.132", ha="right", fontsize=8, color="#555555")
    point(ax2, 1.0, 1.2, "首次过冲 1.20", dx=10, dy=20, color=SECONDARY, fontsize=8.5)
    ax2.annotate("", xy=(1.0, 1.05), xytext=(3.0, 1.05),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(2.0, 0.98, "振铃周期 $2t_{pd}$", ha="center", va="top", fontsize=8, color=ORANGE)
    ax2.set_xlim(0, 9)
    ax2.set_ylim(0, 1.42)
    ax2.set_xlabel("时间（以 $t_{pd}$ 为单位）")
    ax2.set_ylabel("负载电压（以入射波为单位）")
    ax2.set_title("(b) 负载端阶梯：反射叠加成振铃", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "2.25", "si-bounce", output_dir)


def _trace_example(output_dir: Path | None) -> Path:
    """算一遍：10 cm 走线，t_r=500 ps、65 ps/cm → t_pd=0.65 ns，Γ=0.2，过冲 0.66 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4, width_ratios=[1.0, 1.35])
    ax1.barh([1.0], [10.0], color=SECONDARY, height=0.42, alpha=0.8)
    ax1.barh([0.35], [1.3], color=GREEN, height=0.42, alpha=0.9)
    ax1.text(10.3, 1.0, "10 cm", va="center", fontsize=9, color=SECONDARY)
    ax1.text(1.6, 0.35, "1.3 cm", va="center", fontsize=9, color="#006644")
    ax1.set_yticks([0.35, 1.0], ["临界长度", "实际走线"])
    ax1.set_xlim(0, 13.5)
    ax1.set_ylim(0, 1.45)
    ax1.set_xlabel("走线长度 (cm)")
    ax1.set_title("(a) 10 cm 远超临界 1.3 cm", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    tp = 0.65
    t = np.linspace(0, 8, 4000)
    v = np.zeros_like(t)
    for n in range(6):
        vn = 3.3 * 1.2 * sum((-0.2) ** k for k in range(n + 1))
        v[(t >= (2 * n + 1) * tp) & (t < (2 * n + 3) * tp)] = vn
    ax2.plot(t, v, color=PRIMARY, lw=1.8, drawstyle="steps-post")
    ax2.axhline(3.3, color=GREY, ls="--", lw=1.0)
    ax2.text(7.9, 3.36, "稳态 3.3 V", ha="right", fontsize=8, color="#555555")
    ax2.annotate("首次过冲 3.96 V（+0.66 V）", xy=(tp, 3.96), xytext=(1.0, 3.5),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("", xy=(tp, 2.45), xytext=(3 * tp, 2.45),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(2 * tp, 2.52, "周期 $2t_{pd}$ = 1.3 ns", ha="center", fontsize=8, color=ORANGE)
    ax2.text(0.2, 0.3, "$f_{ring}=1/(2t_{pd})\\approx$0.77 GHz", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 4.5)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("负载端电压 (V)")
    ax2.set_title("(b) 阶梯状振铃：周期由往返延迟决定", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "2.25", "si-trace-example", output_dir)


def _coupling(output_dir: Path | None) -> Path:
    """4.1 串扰的两条通道：互容 C_m（电场）与互感 L_m（磁场）。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.0, height=3.7)
    ax.add_patch(mp.Rectangle((0.4, 0.45), 9.2, 0.32, facecolor="#D9D9D9", edgecolor="#666666", lw=1.0))
    ax.text(5.0, 0.61, "参考地平面", ha="center", va="center", fontsize=8.5)
    ax.add_patch(mp.Rectangle((1.6, 2.9), 2.4, 0.42, facecolor=SECONDARY, edgecolor="#333333", lw=1.0, alpha=0.8))
    ax.add_patch(mp.Rectangle((6.0, 2.9), 2.4, 0.42, facecolor=PRIMARY, edgecolor="#333333", lw=1.0, alpha=0.8))
    ax.text(2.8, 2.62, "攻击线：信号跳变", ha="center", va="top", fontsize=9, color=SECONDARY)
    ax.text(7.2, 2.62, "受害线：本来安静", ha="center", va="top", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(4.05, 3.11), xytext=(5.95, 3.11),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax.text(5.0, 3.18, "间距 $s$", ha="center", va="bottom", fontsize=9)
    ax.plot([4.45, 4.45], [1.65, 2.35], color=PURPLE, lw=2.0)
    ax.plot([4.70, 4.70], [1.65, 2.35], color=PURPLE, lw=2.0)
    ax.plot([4.0, 4.45], [2.0, 2.0], color=PURPLE, lw=1.0)
    ax.plot([4.70, 6.0], [2.0, 2.0], color=PURPLE, lw=1.0)
    ax.plot([4.0, 4.0], [2.0, 2.9], color=PURPLE, lw=1.0)
    ax.plot([6.0, 6.0], [2.0, 2.9], color=PURPLE, lw=1.0)
    ax.text(5.05, 1.72, "$C_m$ 互容", fontsize=9, color=PURPLE)
    ax.text(5.05, 1.38, "电场耦合：$i=C_m\\,dv/dt$", fontsize=8.5, color=PURPLE)
    ax.annotate("", xy=(7.1, 3.45), xytext=(2.9, 3.45),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6, connectionstyle="arc3,rad=-0.22"))
    ax.text(5.0, 4.05, "$L_m$ 互感：磁场耦合，$v=L_m\\,di/dt$", ha="center", fontsize=9, color=ORANGE)
    ax.text(0.4, 0.12, "两条线靠得越近（$s$ 越小）、并行越长，$C_m$ 与 $L_m$ 越大，耦合越强",
            fontsize=8.5, color="#555555")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    ax.set_title("串扰的两条耦合通道：互容 $C_m$ 与互感 $L_m$", fontsize=10)
    return save(fig, "2.25", "si-coupling", output_dir)


def _crosstalk(output_dir: Path | None) -> Path:
    """4.2 NEXT 与 FEXT 波形：Vs=3.3 V，Cm/C=Lm/L=0.1（近端），远端取 Lm/L=0.06，tr/t_pd=0.4。"""
    fig, axes = panel_grid(3, ncols=1, width=7.0, height=2.0)
    t = np.linspace(0, 6, 1500)
    tr = 0.4
    vs = 3.3
    va = vs * np.clip(t / tr, 0, 1)
    near = 0.25 * (0.1 + 0.1) * vs * (np.clip(t / tr, 0, 1) - np.clip((t - 2.0) / tr, 0, 1))
    far = 0.5 * (0.1 - 0.06) * tr * vs * (np.clip((t - 1.0) / tr, 0, 1) - np.clip((t - 1.0 - tr) / tr, 0, 1))

    axes[0].plot(t, va, color=SECONDARY, lw=1.8)
    axes[0].set_ylim(-0.3, 4.2)
    axes[0].set_ylabel("攻击线 (V)")
    axes[0].set_title("(a) 攻击线驱动端：上升时间 $t_r$ = 0.4 $t_{pd}$", fontsize=9.5)
    axes[0].text(4.6, 2.9, "$V_s$ = 3.3 V", fontsize=8.5, color=SECONDARY)

    axes[1].plot(t, near, color=PRIMARY, lw=1.8)
    axes[1].set_ylim(-0.03, 0.28)
    axes[1].set_ylabel("受害线近端 (V)")
    axes[1].set_title(
        "(b) 近端 NEXT：脉冲宽 $2t_{pd}$，幅度 $\\frac{1}{4}(C_m/C+L_m/L)V_s\\approx$0.165 V", fontsize=9.5
    )
    axes[1].annotate("", xy=(0.15, 0.06), xytext=(2.15, 0.06),
                     arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    axes[1].text(1.15, 0.075, "宽度 $2t_{pd}$", ha="center", va="bottom", fontsize=8, color=ORANGE)

    axes[2].plot(t, far * 1000, color=GREEN, lw=1.8)
    axes[2].set_ylim(-5, 42)
    axes[2].set_ylabel("受害线远端 (mV)")
    axes[2].set_title("(c) 远端 FEXT：窄脉冲约 26 mV；带状线 $C_m/C=L_m/L$ 时约为 0", fontsize=9.5)
    axes[2].set_xlabel("时间（以 $t_{pd}$ 为单位）")
    for ax in axes:
        ax.set_xlim(0, 6)
        ax.grid(True, ls="--")
    return save(fig, "2.25", "si-crosstalk", output_dir)


def _fext(output_dir: Path | None) -> Path:
    """4.3 远端串扰随并行长度累积；微带线非零、带状线约等于零。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4, width_ratios=[1.1, 1.0])
    l = np.linspace(0, 20, 300)
    ms = 26.4 * (l / 5.0) * np.exp(-l / 35.0)
    ax1.plot(l, ms, color=SECONDARY, lw=1.8, label="微带线（介质不均匀）")
    ax1.plot(l, np.zeros_like(l), color=PRIMARY, lw=1.8, ls="--", label="带状线（均匀介质）")
    ax1.annotate("并行越长累积越大\n（后被损耗压平）", xy=(12.0, 45.0), xytext=(9.3, 68),
                 fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 20)
    ax1.set_ylim(-4, 85)
    ax1.set_xlabel("并行长度 (cm)")
    ax1.set_ylabel("远端串扰幅度 (mV)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("(a) FEXT 随并行长度变化", fontsize=10)

    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 3.4)
    ax2.axis("off")
    ax2.add_patch(mp.Rectangle((0.2, 0.3), 3.4, 0.3, facecolor="#D9D9D9", edgecolor="#666666"))
    ax2.add_patch(mp.Rectangle((0.2, 0.6), 3.4, 1.0, facecolor="#EAF2F8", edgecolor="#666666"))
    ax2.add_patch(mp.Rectangle((1.55, 1.6), 0.7, 0.22, facecolor=SECONDARY, edgecolor="#333333"))
    ax2.text(1.9, 2.35, "微带线", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(1.9, 2.08, "场一半在空气", ha="center", fontsize=7.5, color="#555555")
    ax2.text(1.9, 0.05, "$C_m/C \\neq L_m/L$", ha="center", fontsize=8)
    ax2.add_patch(mp.Rectangle((4.3, 0.3), 3.4, 0.3, facecolor="#D9D9D9", edgecolor="#666666"))
    ax2.add_patch(mp.Rectangle((4.3, 0.6), 3.4, 1.8, facecolor="#EAF2F8", edgecolor="#666666"))
    ax2.add_patch(mp.Rectangle((5.65, 1.4), 0.7, 0.22, facecolor=PRIMARY, edgecolor="#333333"))
    ax2.add_patch(mp.Rectangle((4.3, 2.4), 3.4, 0.3, facecolor="#D9D9D9", edgecolor="#666666"))
    ax2.text(6.0, 2.95, "带状线", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(6.0, 0.05, "$C_m/C = L_m/L$", ha="center", fontsize=8)
    ax2.set_title("(b) 介质是否均匀决定 FEXT 能否抵消", fontsize=10)
    return save(fig, "2.25", "si-fext", output_dir)


def _3w(output_dir: Path | None) -> Path:
    """4.4 3W 规则：中心间距不小于 3 倍线宽；串扰按 1/(1+(s/W)^2) 迅速下降。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 4.0)
    ax1.axis("off")
    ax1.add_patch(mp.Rectangle((0.3, 0.4), 7.4, 0.35, facecolor="#D9D9D9", edgecolor="#666666"))
    ax1.text(4.0, 0.57, "参考地平面", ha="center", va="center", fontsize=8)
    w = 1.0
    ax1.add_patch(mp.Rectangle((1.5, 1.9), w, 0.3, facecolor=SECONDARY, edgecolor="#333333"))
    ax1.add_patch(mp.Rectangle((1.5 + 3 * w, 1.9), w, 0.3, facecolor=PRIMARY, edgecolor="#333333"))
    ax1.annotate("", xy=(1.5 + 0.5 * w, 2.55), xytext=(1.5 + 3 * w + 0.5 * w, 2.55),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax1.text(1.5 + 1.5 * w, 2.68, "中心间距 $\\geq$ 3W", ha="center", fontsize=8.5, color=ORANGE)
    ax1.annotate("", xy=(1.5, 1.65), xytext=(1.5 + w, 1.65),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax1.text(1.5 + 0.5 * w, 1.42, "W 线宽", ha="center", fontsize=8)
    ax1.text(4.0, 3.35, "还可在中间插入地线隔离（Guard Trace）", ha="center", fontsize=8, color="#555555")
    ax1.set_title("(a) 3W 规则：间距不小于 3 倍线宽", fontsize=10)

    s = np.linspace(0.5, 6, 400)
    rel = 2.0 / (1 + s ** 2)
    ax2.plot(s, rel, color=PRIMARY, lw=1.8)
    ax2.axvline(3.0, color=ORANGE, ls="--", lw=1.1)
    ax2.plot([3.0], [0.2], "o", color=ORANGE, ms=6)
    ax2.annotate("间距 3W：串扰约为 1W 时的 1/5", xy=(3.0, 0.2), xytext=(3.2, 1.0),
                 fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0.5, 6)
    ax2.set_ylim(0, 1.75)
    ax2.set_xlabel("线间距（以线宽 W 为单位）")
    ax2.set_ylabel("相对近端串扰（s=W 时为 1）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 串扰随间距迅速下降", fontsize=10)
    return save(fig, "2.25", "si-3w", output_dir)


def _ground_bounce(output_dir: Path | None) -> Path:
    """5.1 地弹：n=8 路各 4 mA 在 0.3 ns 内翻转，L_pkg=0.5 nH → V_gb=0.4 V。"""
    fig, axes = panel_grid(3, ncols=1, width=6.6, height=1.9)
    t = np.linspace(0, 4, 1500)
    tf = 0.3
    single = 1.0 - np.clip((t - 1.0) / tf, 0, 1)
    for k, c in enumerate((SECONDARY, PRIMARY, GREEN)):
        axes[0].plot(t, single + 0.16 * k, color=c, lw=1.5)
    axes[0].set_ylim(-0.35, 1.65)
    axes[0].set_yticks([0, 1], ["低", "高"])
    axes[0].set_title("(a) $n$ 个输出同时由高翻低（示意 3 路）", fontsize=9.5)
    i = 0.032 * np.clip((t - 1.0) / tf, 0, 1)
    axes[1].plot(t, i * 1000, color=PRIMARY, lw=1.8)
    axes[1].set_ylabel("总电流 (mA)")
    axes[1].set_ylim(-4, 42)
    axes[1].set_title("(b) 8 路各 4 mA 在 0.3 ns 内翻转：$di/dt\\approx$0.1 A/ns", fontsize=9.5)
    vgb = 0.4 * (np.clip((t - 1.0) / tf, 0, 1) - np.clip((t - 1.0 - tf) / tf, 0, 1))
    axes[2].plot(t, vgb, color=SECONDARY, lw=1.8)
    axes[2].set_ylabel("$V_{gb}$ (V)")
    axes[2].set_ylim(-0.06, 0.6)
    axes[2].set_xlabel("时间 (ns)")
    axes[2].set_title(
        "(c) 地引脚尖峰：$V_{gb}=nL_{pkg}di/dt=8\\times0.5\\ \\mathrm{nH}\\times0.1\\ \\mathrm{A/ns}=0.4\\ \\mathrm{V}$",
        fontsize=9.5,
    )
    axes[2].text(2.0, 0.46, "输出低电平被抬高 0.4 V", fontsize=8.5, color=SECONDARY)
    for ax in axes:
        ax.set_xlim(0, 4)
        ax.grid(True, ls="--")
    return save(fig, "2.25", "si-ground-bounce", output_dir)


def _ssn(output_dir: Path | None) -> Path:
    """5.2 SSN：电源弹（Vcc 下陷 0.15 V）与地弹（GND 抬升 0.15 V），有效供电 1.2 V 跌到 0.9 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    t = np.linspace(0, 4, 1200)
    pulse = np.clip((t - 1.0) / 0.3, 0, 1) - np.clip((t - 1.3) / 0.5, 0, 1)
    vcc = 1.2 - 0.15 * pulse
    gnd = 0.15 * pulse
    ax1.plot(t, vcc, color=PRIMARY, lw=1.8, label="$V_{cc}$：电源弹（下陷 0.15 V）")
    ax1.plot(t, gnd, color=SECONDARY, lw=1.8, label="GND：地弹（抬升 0.15 V）")
    ax1.axhline(1.2, color=GREY, ls=":", lw=1.0)
    ax1.axhline(0, color=GREY, ls=":", lw=1.0)
    ax1.set_ylim(-0.15, 1.45)
    ax1.set_xlim(0, 4)
    ax1.set_xlabel("时间 (ns)")
    ax1.set_ylabel("电压 (V)")
    ax1.legend(loc="center right", frameon=False, fontsize=8)
    ax1.grid(True, ls="--")
    ax1.set_title("(a) SSN 的两种表现", fontsize=10)

    eff = vcc - gnd
    ax2.plot(t, eff, color=GREEN, lw=1.8)
    ax2.axhline(1.2, color=GREY, ls="--", lw=1.0)
    ax2.axhline(0.9, color=ORANGE, ls=":", lw=1.0)
    ax2.annotate("有效供电 1.2 V 跌到 0.9 V", xy=(1.55, 0.9), xytext=(0.35, 0.62),
                 fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0.4, 1.4)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("$V_{cc}-V_{gnd}$ (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 芯片真正拿到的是两者之差", fontsize=10)
    return save(fig, "2.25", "si-ssn", output_dir)


def _isi(output_dir: Path | None) -> Path:
    """6.1 码间干扰：奈奎斯特脉冲在别的采样点为零；带宽不足时拖尾叠到下一码元。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    t = np.linspace(-3, 3, 1200)
    for k, c in ((0, PRIMARY), (1, SECONDARY), (-1, GREEN)):
        ax1.plot(t, np.sinc(t - k), color=c, lw=1.5)
    for k in (-2, -1, 0, 1, 2):
        ax1.axvline(k, color=GREY, ls=":", lw=0.8)
        ax1.plot([k], [0], "o", color=ORANGE, ms=5)
    ax1.annotate("别的脉冲在 $t=kT$ 处恰好为 0", xy=(1.0, 0.0), xytext=(1.4, -0.36),
                 fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.set_xlim(-3, 3)
    ax1.set_ylim(-0.45, 1.3)
    ax1.set_xlabel("时间（以码元周期 $T$ 为单位）")
    ax1.set_ylabel("脉冲幅度")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 满足奈奎斯特准则：采样点互不干扰", fontsize=10)

    bits = np.array([1.0, 0.0, 1.0, 1.0, 0.0, 1.0])
    sps = 400
    x = np.repeat(bits, sps)
    tau = 0.45 * sps
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = y[i - 1] + (x[i] - y[i - 1]) / tau
    tt = np.arange(len(x)) / sps
    ax2.plot(tt, x, color=GREY, lw=1.0, ls="--", label="理想码元")
    ax2.plot(tt, y, color=PRIMARY, lw=1.8, label="带宽受限信道输出")
    vals = []
    for k in range(len(bits)):
        s = y[int((k + 0.5) * sps)]
        vals.append(s)
        ax2.axvline(k + 0.5, color=GREY, ls=":", lw=0.8)
        ax2.plot([k + 0.5], [s], "o", color=ORANGE, ms=4)
    ax2.annotate("本该是 0，被前一位拖尾抬到 %.2f" % vals[1], xy=(1.5, vals[1]), xytext=(1.7, 1.12),
                 fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-0.12, 1.38)
    ax2.set_xlabel("时间（以码元周期 $T$ 为单位）")
    ax2.set_ylabel("归一化幅度")
    ax2.legend(loc="lower center", frameon=False, fontsize=8)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 带宽不足：前一位的拖尾干扰后一位", fontsize=10)
    return save(fig, "2.25", "si-isi", output_dir)


def _series_term(output_dir: Path | None) -> Path:
    """7.2 串联端接：R_s + R_driver = Z_0，负载一步到位，源端先半幅后补满。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.2, width_ratios=[1.3, 1.0])

    def ckt(d):
        d += elm.SourceV().at((0, 0)).up().length(1.5).label("$V_s$", loc="top")
        d += elm.Ground().at((0, 0))
        d += elm.Line().at((0, 1.5)).right().length(0.5)
        d += elm.Resistor().right().length(1.2).label("$R_s$", loc="top")
        d += elm.Line().right().length(0.3)
        d += elm.Dot()
        d += elm.Line().right().length(2.0).label("$Z_0$", loc="top")
        d += elm.Dot()
        d += elm.Line().right().length(0.4)
        d += elm.Resistor().right().length(1.0).label("$R_L$", loc="top")
        d += elm.Line().right().length(0.3)
        d += elm.Line().down().length(1.5)
        d += elm.Line().left().tox(0)

    circuit(ax1, ckt)
    ax1.set_title("(a) 源端串 $R_s$：$R_s+R_{driver}=Z_0$", fontsize=10)

    t = np.linspace(0, 4, 800)
    load = np.where(t >= 1.0, 1.0, 0.0)
    src = np.where(t >= 2.0, 1.0, 0.5)
    ax2.plot(t, load, color=PRIMARY, lw=1.8, label="负载端：一步到位")
    ax2.plot(t, src, color=SECONDARY, lw=1.6, ls="--", label="源端：先半幅，$2t_{pd}$ 后补满")
    ax2.axvline(1.0, color=GREY, ls=":", lw=0.9)
    ax2.text(1.05, 0.15, "$t_{pd}$", fontsize=8, color="#555555")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-0.05, 1.25)
    ax2.set_xlabel("时间（以 $t_{pd}$ 为单位）")
    ax2.set_ylabel("电压（以 $V_s$ 归一）")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.5)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 无振铃：能量在源端被吸收", fontsize=10)
    return save(fig, "2.25", "si-series-term", output_dir)


def _parallel_term(output_dir: Path | None) -> Path:
    """7.3 并联端接：R_p = Z_0 到地，波形干净但直流功耗 P = V_OH^2 / R_p 约 0.22 W。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.2, width_ratios=[1.2, 1.0])

    def ckt(d):
        d += elm.SourceV().at((0, 0)).up().length(1.5).label("$V_s$", loc="top")
        d += elm.Ground().at((0, 0))
        d += elm.Line().at((0, 1.5)).right().length(0.5)
        d += elm.Line().right().length(2.2).label("$Z_0$", loc="top")
        d += elm.Dot()
        d += elm.Resistor().down().length(1.2).label("$R_p=Z_0$", loc="bottom")
        d += elm.Ground()

    circuit(ax1, ckt)
    ax1.set_title("(a) 接收端并 $R_p=Z_0$ 到地", fontsize=10)

    t = np.linspace(0, 4, 800)
    load = np.where(t >= 1.0, 1.0, 0.0)
    ax2.plot(t, load, color=PRIMARY, lw=1.8)
    ax2.axhline(1.0, color=GREY, ls="--", lw=0.9)
    ax2.annotate("一步到位，无过冲", xy=(1.2, 1.0), xytext=(1.5, 0.78), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.12, 0.12, "代价：直流功耗\n$P=V_{OH}^2/R_p=3.3^2/50\\approx$0.22 W",
             fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-0.05, 1.3)
    ax2.set_xlabel("时间（以 $t_{pd}$ 为单位）")
    ax2.set_ylabel("负载电压（以 $V_s$ 归一）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 匹配好但费电", fontsize=10)
    return save(fig, "2.25", "si-parallel-term", output_dir)


def _thevenin_term(output_dir: Path | None) -> Path:
    """7.4 戴维南端接：Vcc=3.3 V、R1=R2=100 欧 → R_eq=50 欧、V_eq=1.65 V。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3, width_ratios=[1.15, 1.0])

    def ckt(d):
        d += elm.SourceV().at((0, 0)).up().length(1.5).label("驱动", loc="top")
        d += elm.Ground().at((0, 0))
        d += elm.Line().at((0, 1.5)).right().length(0.5)
        d += elm.Line().right().length(1.8).label("$Z_0$", loc="top")
        node = (2.3, 1.5)
        d += elm.Dot().at(node)
        d += elm.Line().at(node).up().length(0.25)
        d += elm.Resistor().up().length(0.8).label("$R_1$", loc="top")
        d += elm.Vdd().label("$V_{cc}$")
        d += elm.Line().at(node).down().length(0.25)
        d += elm.Resistor().down().length(0.8).label("$R_2$", loc="bottom")
        d += elm.Ground()

    circuit(ax1, ckt)
    ax1.set_title("(a) 两个电阻分压到 $V_{cc}$ 与 GND", fontsize=10)

    t = np.linspace(0, 4, 800)
    load = np.where(t >= 1.0, 2.4, 0.9)
    ax2.plot(t, load, color=PRIMARY, lw=1.8)
    ax2.axhline(1.65, color=GREY, ls="--", lw=1.0)
    ax2.text(3.9, 1.72, "$V_{eq}$ = 1.65 V", ha="right", fontsize=8, color="#555555")
    ax2.text(0.1, 0.42, "3.3 V 总线取 $R_1=R_2$ = 100 $\\Omega$：$R_{eq}$ = 50 $\\Omega$，$V_{eq}$ = 1.65 V",
             fontsize=8, color="#333333")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0.3, 2.9)
    ax2.set_xlabel("时间（以 $t_{pd}$ 为单位）")
    ax2.set_ylabel("负载电压 (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 波形干净，且有直流偏置", fontsize=10)
    return save(fig, "2.25", "si-thevenin-term", output_dir)


def _ac_term(output_dir: Path | None) -> Path:
    """7.5 AC 端接：R=Z_0 串 C 到地，脉冲 t_pulse=10 ns 时 t_pulse/R=0.2 nF，需 C >> 0.2 nF。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3, width_ratios=[1.1, 1.2])

    def ckt(d):
        d += elm.SourceV().at((0, 0)).up().length(1.5).label("$V_s$", loc="top")
        d += elm.Ground().at((0, 0))
        d += elm.Line().at((0, 1.5)).right().length(0.5)
        d += elm.Line().right().length(2.2).label("$Z_0$", loc="top")
        d += elm.Dot()
        d += elm.Resistor().down().length(0.9).label("$R=Z_0$", loc="bottom")
        d += elm.Capacitor().down().length(0.8).label("$C$", loc="bottom")
        d += elm.Ground()

    circuit(ax1, ckt)
    ax1.set_title("(a) 接收端 $R$ 串 $C$ 到地", fontsize=10)

    f = np.logspace(4, 10, 600)
    w = 2 * np.pi * f
    for C, c, lab in (
        (0.2e-9, SECONDARY, "$C$ = 0.2 nF（$RC=t_{pulse}$）"),
        (10e-9, PRIMARY, "$C$ = 10 nF（$RC \\gg t_{pulse}$）"),
    ):
        z = np.sqrt(50.0 ** 2 + (1.0 / (w * C)) ** 2)
        ax2.loglog(f, z, color=c, lw=1.8, label=lab)
    ax2.axhline(50.0, color=GREY, ls="--", lw=1.0)
    ax2.text(1.2e9, 56, "$Z_0$ = 50 $\\Omega$", fontsize=8, color="#555555")
    ax2.axvline(1.6e7, color=ORANGE, ls=":", lw=1.1)
    ax2.text(2.0e7, 400, "脉冲对应频率\n$1/(2\\pi t_{pulse})$ = 16 MHz", fontsize=8, color=ORANGE)
    ax2.set_xlim(1e4, 1e10)
    ax2.set_ylim(10, 1e5)
    ax2.set_yticks([10, 100, 1000, 10000, 100000])
    ax2.set_yticklabels(["10", "100", "1k", "10k", "100k"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("端接阻抗 $|Z|$ ($\\Omega$)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax2.set_title("(b) 高频靠 R 匹配，低频由 C 隔直", fontsize=10)
    return save(fig, "2.25", "si-ac-term", output_dir)


def _term_compare(output_dir: Path | None) -> Path:
    """7.6 四种端接方案对比（功耗、元件数、信号质量、适用场景）。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.1)
    rows = ["功耗", "元件数", "信号质量", "适用场景"]
    cols = ["串联端接", "并联端接", "戴维南端接", "AC 端接"]
    texts = [
        ["低", "高", "中", "极低"],
        ["1", "1", "2", "2"],
        ["良好", "优秀", "优秀", "良好"],
        ["点对点", "短距离高速", "高速总线", "时钟信号"],
    ]
    c_low, c_mid, c_high, c_vlow = "#D9EEDC", "#FFF1CC", "#F8D7C4", "#CFE8D2"
    c_q, c_q2 = "#E3F0E4", "#BFE0C4"
    colors = [
        [c_low, c_high, c_mid, c_vlow],
        ["#E8EEF5"] * 4,
        [c_q, c_q2, c_q2, c_q],
        ["#F2F2F2"] * 4,
    ]
    flat = [colors[r][c] for r in range(4) for c in range(4)]
    heatmap(ax, [[0.0] * 4 for _ in rows], rows=rows, cols=cols, texts=texts,
            cell_colors=flat, fontsize=9.5)
    ax.set_title("四种端接方案对比：按功耗、元件数与场景选", fontsize=10)
    return save(fig, "2.25", "si-term-compare", output_dir)


def _diff_advantage(output_dir: Path | None) -> Path:
    """8.1 差分信号：同一份共模噪声，单端会被误判，差分相减后抵消。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    t = np.linspace(0, 6, 1200)
    bits = np.array([1.0, 0.0, 1.0, 1.0, 0.0, 1.0])
    x = np.repeat(bits, 200)
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = y[i - 1] + 0.25 * (x[i] - y[i - 1])
    se = 0.4 * y
    noise = 0.30 * np.exp(-((t - 1.6) ** 2) / (2 * 0.12 ** 2))
    ax1.plot(t, se + noise, color=SECONDARY, lw=1.6, label="信号 + 噪声")
    ax1.plot(t, se, color=GREY, lw=1.0, ls="--", label="无噪声的理想信号")
    ax1.axhline(0.2, color=ORANGE, ls=":", lw=1.1)
    ax1.text(5.9, 0.24, "判决门限 0.2 V", ha="right", fontsize=8, color=ORANGE)
    ax1.annotate("噪声尖峰越过门限：0 被认成 1", xy=(1.6, 0.3), xytext=(3.0, 0.58),
                 fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.08, 0.82)
    ax1.set_xlabel("时间 (ns)")
    ax1.set_ylabel("电压 (V)")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 单端：噪声直接叠加到信号上", fontsize=10)

    half = 0.2 * y
    vp = half + noise
    vn = -half + noise
    ax2.plot(t, vp, color=PRIMARY, lw=1.5, label="$V_+$")
    ax2.plot(t, vn, color=SECONDARY, lw=1.5, label="$V_-$")
    ax2.plot(t, vp - vn, color=GREEN, lw=1.8, label="差值 $V_+-V_-$")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.annotate("共模噪声同加在两条线上\n相减后完全抵消", xy=(1.6, 0.3), xytext=(2.0, 0.48),
                 fontsize=8, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-0.5, 0.88)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("电压 (V)")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 差分：共模噪声在相减时抵消", fontsize=10)
    return save(fig, "2.25", "si-diff-advantage", output_dir)


def _diff_impedance(output_dir: Path | None) -> Path:
    """8.2 差分阻抗随线间距变化（Z0=50 欧）：间距小低于 2Z0，间距大趋于 2Z0。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=3.4, height=3.3, width_ratios=[1.5, 1.0, 1.0])
    ax = axes[0]
    sh = np.linspace(0.1, 5.0, 400)
    zd = 100 * (1 - 0.3 * np.exp(-sh))
    ax.plot(sh, zd, color=PRIMARY, lw=2.0)
    ax.axhline(100, color=GREY, ls="--", lw=1.0)
    ax.text(4.9, 101.5, "$2Z_0$ = 100 $\\Omega$", ha="right", fontsize=8.5, color="#555555")
    ax.plot([0.5], [100 * (1 - 0.3 * np.exp(-0.5))], "o", color=SECONDARY, ms=5)
    ax.annotate("间距小：$Z_{diff} < 2Z_0$", xy=(0.5, 82), xytext=(1.3, 70),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 5)
    ax.set_ylim(60, 108)
    ax.set_xlabel("线间距 $s/h$（相对介质厚度）")
    ax.set_ylabel("差分阻抗 $Z_{diff}$ ($\\Omega$)")
    ax.grid(True, ls="--")
    ax.set_title("(a) 间距越小，$Z_{diff}$ 越低于 $2Z_0$", fontsize=10)

    for ax, mode in ((axes[1], "odd"), (axes[2], "even")):
        ax.add_patch(mp.Rectangle((0.3, 0.5), 5.4, 0.3, facecolor="#D9D9D9", edgecolor="#666666"))
        ax.add_patch(mp.Circle((1.7, 2.4), 0.28, facecolor=SECONDARY, edgecolor="#333333"))
        ax.add_patch(mp.Circle((4.3, 2.4), 0.28, facecolor=PRIMARY, edgecolor="#333333"))
        ax.text(1.7, 3.05, "+", ha="center", fontsize=11, color=SECONDARY)
        ax.text(4.3, 3.05, "+" if mode == "even" else "-", ha="center", fontsize=11, color=PRIMARY)
        if mode == "odd":
            for y in (2.1, 2.4, 2.7):
                ax.annotate("", xy=(4.0, y), xytext=(2.0, y),
                            arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
            ax.set_title("(b) 奇模：场集中在两线之间", fontsize=9.5)
        else:
            for xx in (1.7, 4.3):
                ax.annotate("", xy=(xx, 0.85), xytext=(xx, 2.1),
                            arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
            ax.set_title("(c) 偶模：场各自对地", fontsize=9.5)
        ax.set_xlim(0, 6)
        ax.set_ylim(0.2, 3.4)
        ax.axis("off")
    return save(fig, "2.25", "si-diff-impedance", output_dir)


def _cmrr(output_dir: Path | None) -> Path:
    """8.3 共模抑制比：CMRR = 20 lg(A_diff/A_cm)，60 dB 对应 1000 倍。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    ax1.set_xlim(0, 11.6)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.text(0.1, 5.3, "输入 $V_+ + n$", fontsize=8.5, color=PRIMARY)
    ax1.text(0.1, 3.9, "输入 $V_- + n$", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(3.2, 4.6), xytext=(2.1, 5.2), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.annotate("", xy=(3.2, 4.2), xytext=(2.1, 4.0), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax1.add_patch(mp.FancyBboxPatch((3.2, 3.3), 3.2, 1.8, boxstyle="round,pad=0.05",
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(4.8, 4.2, "差分接收器\n增益 $A_{diff}$", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(8.0, 4.2), xytext=(6.5, 4.2), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax1.text(8.1, 4.2, "$A_{diff}(V_+-V_-)$\n$+\\frac{A_{diff}}{A_{cm}}n$", fontsize=8.5, va="center", color=GREEN)
    ax1.text(4.8, 2.2, "共模噪声 $n$ 只被放大 $A_{cm}$ 倍\n比值越大，噪声被压得越狠", ha="center", fontsize=8, color="#555555")
    ax1.set_title("(a) 差分接收器把共模噪声压小", fontsize=10)

    r = np.logspace(0, 5, 400)
    ax2.semilogx(r, 20 * np.log10(r), color=PRIMARY, lw=2.0)
    for rr, lab in ((1000, "60 dB：压到 1/1000"), (10000, "80 dB：压到 1/10000")):
        ax2.plot([rr], [20 * np.log10(rr)], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(rr, 20 * np.log10(rr)), xytext=(-10, 14), textcoords="offset points",
                     fontsize=8, color=SECONDARY, ha="right",
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax2.axhline(60, color=ORANGE, ls=":", lw=1.1)
    ax2.text(1.2, 63, "良好接收器 > 60 dB", fontsize=8, color=ORANGE)
    ax2.set_xlim(1, 1e5)
    ax2.set_ylim(0, 105)
    ax2.set_xlabel("$A_{diff}/A_{cm}$（对数刻度）")
    ax2.set_ylabel("CMRR (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 倍数取对数就是 CMRR", fontsize=10)
    return save(fig, "2.25", "si-cmrr", output_dir)


def _pdn_impedance(output_dir: Path | None) -> Path:
    """9.1 PDN 阻抗：VRM、体电容、板级、封装、片上五段并联，Z_target = 50 mV / 4 A = 12.5 mOhm。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    f = np.logspace(3, 10, 2000)
    w = 2 * np.pi * f
    branches = [
        ("VRM", 3e-3, 5e-9, None, "#777777"),
        ("体电容 100 $\\mu$F", 6e-3, 1e-9, 100e-6, SECONDARY),
        ("板级 1 $\\mu$F", 15e-3, 0.2e-9, 1e-6, ORANGE),
        ("封装 100 nF", 30e-3, 0.05e-9, 100e-9, GREEN),
        ("片上 5 nF", 60e-3, 0.1e-12, 5e-9, PURPLE),
    ]
    zs = []
    for name, R, L, C, c in branches:
        z = R + 1j * w * L
        if C is not None:
            z = z + 1 / (1j * w * C)
        zs.append(z)
        ax.loglog(f, np.abs(z) * 1000, color=c, lw=1.1, ls="--", alpha=0.8, label=name)
    ztot = 1 / sum(1 / z for z in zs)
    ax.loglog(f, np.abs(ztot) * 1000, color="#222222", lw=2.0, label="并联后的总阻抗")
    ax.axhline(12.5, color=SECONDARY, lw=1.4, ls="-.")
    ax.text(1.1e3, 15.5, "$Z_{target}=\\Delta V/I_{transient}$ = 50 mV / 4 A = 12.5 m$\\Omega$",
            fontsize=8.5, color=SECONDARY)
    for xb in (3e5, 5e6, 3e7, 4e8):
        ax.axvline(xb, color=GREY, ls=":", lw=0.8, alpha=0.7)
    for xc, lab in ((3e3, "VRM"), (1.2e6, "体电容"), (1.2e7, "板级"), (1.0e8, "封装"), (2e9, "片上")):
        ax.text(xc, 310, lab, ha="center", fontsize=8.5, color="#333333")
    ax.annotate("反谐振尖峰 120 m$\\Omega$（需压到目标线以下）",
                xy=(3.9e8, 120), xytext=(1.2e8, 4.2), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(1e3, 1e10)
    ax.set_ylim(0.6, 420)
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 200])
    ax.set_yticklabels(["1", "2", "5", "10", "20", "50", "100", "200"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xticks([1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10])
    ax.set_xticklabels(["1k", "10k", "100k", "1M", "10M", "100M", "1G", "10G"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("PDN 阻抗 (m$\\Omega$)")
    ax.grid(True, which="major", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=7.5, ncol=2)
    ax.set_title("PDN 阻抗必须压在目标阻抗线以下：五段分工覆盖不同频段", fontsize=10)
    return save(fig, "2.25", "si-pdn-impedance", output_dir)


def _pdn_decap(output_dir: Path | None) -> Path:
    """9.2 去耦网络：单颗电容 V 形，两颗之间有反谐振尖峰，加中间容值把尖峰压平。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    f = np.logspace(5, 8.3, 1500)
    w = 2 * np.pi * f

    def zcap(R, L, C):
        return R + 1j * w * L + 1 / (1j * w * C)

    caps = [
        (10e-3, 1e-9, 10e-6, "10 $\\mu$F", SECONDARY),
        (20e-3, 0.3e-9, 1e-6, "1 $\\mu$F", GREEN),
        (30e-3, 0.1e-9, 100e-9, "100 nF", PRIMARY),
    ]
    for R, L, C, lab, c in caps:
        ax1.loglog(f, np.abs(zcap(R, L, C)) * 1000, color=c, lw=1.5, label=lab)
    ax1.text(1.5e5, 700, "容性区：$Z\\propto 1/f$", fontsize=8, color="#555555")
    ax1.text(1.0e7, 1800, "感性区：$Z\\propto f$", fontsize=8, color="#555555")
    ax1.annotate("自谐振点：$Z$ = ESR", xy=(1.59e6, 10), xytext=(2.6e6, 8.5), fontsize=8, color="#555555",
                 arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))
    ax1.set_xlim(1e5, 2e8)
    ax1.set_ylim(7, 3000)
    ax1.set_yticks([10, 30, 100, 300, 1000, 3000])
    ax1.set_yticklabels(["10", "30", "100", "300", "1k", "3k"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xticks([1e5, 1e6, 1e7, 1e8])
    ax1.set_xticklabels(["100k", "1M", "10M", "100M"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("单颗电容阻抗 (m$\\Omega$)")
    ax1.grid(True, which="major", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax1.set_title("(a) 每颗电容都是 V 形：谐振点处最低", fontsize=10)

    z2 = 1 / (1 / zcap(10e-3, 1e-9, 10e-6) + 1 / zcap(30e-3, 0.1e-9, 100e-9))
    z3 = 1 / (
        1 / zcap(10e-3, 1e-9, 10e-6) + 1 / zcap(20e-3, 0.3e-9, 1e-6) + 1 / zcap(30e-3, 0.1e-9, 100e-9)
    )
    ax2.loglog(f, np.abs(z2) * 1000, color=SECONDARY, lw=1.8, label="两颗：10 $\\mu$F + 100 nF")
    ax2.loglog(f, np.abs(z3) * 1000, color=PRIMARY, lw=1.8, label="三颗：再加 1 $\\mu$F")
    ax2.axhline(12.5, color=GREY, ls="-.", lw=1.1)
    ax2.text(1.1e5, 16, "$Z_{target}$ = 12.5 m$\\Omega$", fontsize=8, color="#555555")
    ax2.annotate("反谐振尖峰 237 m$\\Omega$", xy=(1.52e7, 237), xytext=(1.3e5, 420),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("尖峰压到 45 m$\\Omega$", xy=(3.0e7, 45), xytext=(4e7, 14),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(1e5, 2e8)
    ax2.set_ylim(3, 800)
    ax2.set_yticks([5, 10, 20, 50, 100, 200, 500])
    ax2.set_yticklabels(["5", "10", "20", "50", "100", "200", "500"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xticks([1e5, 1e6, 1e7, 1e8])
    ax2.set_xticklabels(["100k", "1M", "10M", "100M"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("并联后阻抗 (m$\\Omega$)")
    ax2.grid(True, which="major", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax2.set_title("(b) 两颗之间有反谐振尖峰，加中间容值填平", fontsize=10)
    return save(fig, "2.25", "si-pdn-decap", output_dir)


def _equalization(output_dir: Path | None) -> Path:
    """10.3 均衡：去加重发送波形、信道与 CTLE 频响、均衡前后眼图（一阶低通信道）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.3, height=3.0)

    ax = axes[0]
    bits = [1, 1, 1, 0, 1, 0, 0, 1]
    t = np.arange(0, len(bits) + 1, 0.002)
    y = np.zeros_like(t)
    for k, b in enumerate(bits):
        if b == 1:
            level = 0.75 if (k > 0 and bits[k - 1] == 1) else 1.0
        else:
            level = 0.0
        y[(t >= k) & (t < k + 1)] = level
    ax.plot(t, y, color=PRIMARY, lw=1.6)
    ax.axhline(1.0, color=GREY, ls=":", lw=0.9)
    ax.axhline(0.75, color=GREY, ls=":", lw=0.9)
    ax.annotate("跳变沿幅度 1.0", xy=(0.5, 1.0), xytext=(0.1, 1.3), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.annotate("稳态压到 0.75", xy=(2.45, 0.72), xytext=(1.45, 0.25), fontsize=8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-0.1, 1.5)
    ax.set_xlabel("时间（UI）")
    ax.set_ylabel("归一化幅度")
    ax.set_title("(a) 发送端去加重：压低稳态、突出跳变", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    f = np.logspace(-1.3, 0.3, 400)
    ch = 1.0 / np.sqrt(1 + (f / 0.6) ** 2)
    ctle = 1.0 + 1.2 * f / (0.6 + f)
    ax.semilogx(f, 20 * np.log10(ch), color=SECONDARY, lw=1.7, label="信道：高频滚降")
    ax.semilogx(f, 20 * np.log10(ctle), color=PRIMARY, lw=1.7, label="CTLE：抬高高频")
    ax.semilogx(f, 20 * np.log10(ch * ctle), color=GREEN, lw=1.7, ls="--", label="两者相乘：拉平")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0.05, 2.0)
    ax.set_ylim(-22, 14)
    ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2])
    ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1", "2"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("频率（归一化到码率）")
    ax.set_ylabel("增益 (dB)")
    ax.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax.set_title("(b) 均衡就是给信道做反向补偿", fontsize=10)
    ax.grid(True, which="both", ls="--")

    rng = np.random.default_rng(11)
    nbits, sps = 260, 40
    bits_eye = rng.integers(0, 2, nbits) * 2.0 - 1.0
    x = np.repeat(bits_eye, sps)
    alpha = 0.045
    yy = np.zeros_like(x)
    for i in range(1, len(x)):
        yy[i] = yy[i - 1] + alpha * (x[i] - yy[i - 1])
    yl = np.zeros_like(yy)
    for i in range(1, len(yy)):
        yl[i] = yl[i - 1] + 0.012 * (yy[i] - yl[i - 1])
    y_eq = yy + 1.8 * (yy - yl)

    def eye(ax, sig, title, color):
        tt = np.arange(2 * sps) / sps
        for i in range(2, nbits - 2):
            ax.plot(tt, sig[i * sps:(i + 2) * sps], color=color, alpha=0.18, lw=0.8)
        ax.axhline(0, color=GREY, ls=":", lw=0.8)
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.5, 1.5)
        ax.set_xlabel("时间（UI）")
        ax.set_ylabel("归一化幅度")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")

    eye(axes[2], yy, "(c) 均衡前：拖尾使眼图闭合", SECONDARY)
    eye(axes[3], y_eq, "(d) 均衡后：眼图重新张开", GREEN)
    return save(fig, "2.25", "si-equalization", output_dir)


def _jitter_tree(output_dir: Path | None) -> Path:
    """11.1 抖动分解树（TJ -> RJ/DJ -> PJ/DDJ/BUJ）与 RJ、DJ 的分布形状差异。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    def box(x, y, text, fc):
        w, h = 0.22, 0.15
        ax1.add_patch(mp.FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.008",
                                        facecolor=fc, edgecolor="#333333", lw=1.0))
        ax1.text(x, y, text, ha="center", va="center", fontsize=7.5)

    ax1.set_xlim(0, 1.08)
    ax1.set_ylim(0, 1.0)
    ax1.axis("off")
    box(0.5, 0.86, "总抖动 TJ\n$\\approx$ DJ + n RJ(rms)", "#EAF2F8")
    box(0.19, 0.60, "随机抖动 RJ\n热噪声，高斯、无界", "#FBE7D3")
    box(0.74, 0.60, "确定性抖动 DJ\n有界、可预测", "#DFF0E4")
    box(0.46, 0.26, "周期性 PJ\n电源纹波", "#F2F2F2")
    box(0.70, 0.26, "数据相关 DDJ\nISI 拖尾", "#F2F2F2")
    box(0.94, 0.26, "有界不相关 BUJ\n异步串扰", "#F2F2F2")
    for (x0, y0), (x1, y1) in (
        ((0.40, 0.80), (0.24, 0.68)),
        ((0.60, 0.80), (0.69, 0.68)),
        ((0.68, 0.54), (0.52, 0.34)),
        ((0.74, 0.54), (0.71, 0.34)),
        ((0.80, 0.54), (0.89, 0.34)),
    ):
        ax1.plot([x0, x1], [y0, y1], color="#555555", lw=1.0)
    ax1.set_title("(a) 抖动分解：TJ = RJ + DJ", fontsize=10)

    x = np.linspace(-4, 4, 600)
    rj = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    ax2.plot(x, rj, color=SECONDARY, lw=1.8, label="RJ：高斯，尾巴无限长")
    dj = np.zeros_like(x)
    for c in (-1.4, 1.4):
        dj += np.exp(-((x - c) ** 2) / (2 * 0.12 ** 2))
    dj = dj / dj.max() * 0.55
    ax2.plot(x, dj, color=PRIMARY, lw=1.8, label="DJ：有界，只在边界内")
    ax2.axvline(-1.8, color=GREY, ls=":", lw=1.0)
    ax2.axvline(1.8, color=GREY, ls=":", lw=1.0)
    ax2.text(1.85, 0.28, "DJ 边界", fontsize=8, color="#555555")
    ax2.set_xlim(-4, 4)
    ax2.set_ylim(0, 0.66)
    ax2.set_xlabel("边沿时间偏移")
    ax2.set_ylabel("概率密度")
    ax2.legend(loc="upper center", frameon=False, fontsize=7.5)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) RJ 无界、DJ 有界", fontsize=10)
    return save(fig, "2.25", "si-jitter-tree", output_dir)


def _bathtub(output_dir: Path | None) -> Path:
    """11.2 浴缸曲线：DJ=0.2 UI、RJ rms=0.05 UI，BER 10^-12 处有效眼宽约 0.1 UI。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    x = np.linspace(-0.5, 0.5, 1200)
    dj, sigma = 0.2, 0.025

    def q(z):
        return 0.5 * math.erfc(z / math.sqrt(2))

    left = np.array([q((xi + 0.5 - dj / 2) / sigma) for xi in x])
    right = np.array([q((0.5 - dj / 2 - xi) / sigma) for xi in x])
    ber = 0.5 * (left + right)
    ax.semilogy(x, np.maximum(ber, 1e-16), color=PRIMARY, lw=2.0)
    ax.axhline(1e-12, color=SECONDARY, ls="--", lw=1.1)
    ax.text(-0.49, 3e-12, "目标误码率 $10^{-12}$", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(-0.224, 1e-12), xytext=(0.224, 1e-12),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax.text(0.0, 4e-11, "有效眼宽 0.45 UI", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(0.0, 0.1, "DJ = 0.2 UI：浴缸底部被削窄", ha="center", fontsize=8.5, color="#333333")
    ax.text(0.0, 3e-4, "浴缸底部：眼图张开的采样窗口", ha="center", fontsize=8.5, color="#333333")
    ax.text(0.0, 3e-6, "两侧陡升由 RJ 决定", ha="center", fontsize=8.5, color="#333333")
    ax.annotate("", xy=(0.28, 2.5e-6), xytext=(0.16, 2.8e-6),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(-0.5, 0.5)
    ax.set_ylim(1e-17, 1)
    ax.set_yticks([1e-16, 1e-14, 1e-12, 1e-10, 1e-8, 1e-6, 1e-4, 1e-2, 1])
    ax.set_yticklabels([
        "$10^{-16}$", "$10^{-14}$", "$10^{-12}$", "$10^{-10}$", "$10^{-8}$",
        "$10^{-6}$", "$10^{-4}$", "$10^{-2}$", "1",
    ])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("采样点位置（UI）")
    ax.set_ylabel("误码率 BER")
    ax.grid(True, ls="--")
    ax.set_title("浴缸曲线：中央平坦区就是低误码率的采样窗口", fontsize=10)
    return save(fig, "2.25", "si-bathtub", output_dir)


def _flow(output_dir: Path | None) -> Path:
    """12.2 高速链路闭环：分析 -> 仿真 -> 判定裕量 -> 整改 -> 复测。"""
    nodes = flow_nodes([
        ("ana", "分析：阻抗目标、时序/抖动预算", "start"),
        ("sim", "仿真：反射、串扰、眼图、抖动", "box"),
        ("chk", "裕量达标？", "decision"),
        ("fix", "整改：端接、均衡、去耦、布线", "box"),
        ("done", "复测确认、投板", "end"),
    ])
    edges = [
        ("ana", "sim"),
        ("sim", "chk"),
        ("chk", "done", "是"),
        ("chk", "fix", "否"),
        ("fix", "sim", "迭代"),
    ]
    source = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": "0.35", "ranksep": "0.5"})
    return save_dot(source, "2.25", "si-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _panels(output_dir),
        _timing_nm(output_dir),
        _critical_length(output_dir),
        _gamma(output_dir),
        _bounce(output_dir),
        _trace_example(output_dir),
        _coupling(output_dir),
        _crosstalk(output_dir),
        _fext(output_dir),
        _3w(output_dir),
        _ground_bounce(output_dir),
        _ssn(output_dir),
        _isi(output_dir),
        _series_term(output_dir),
        _parallel_term(output_dir),
        _thevenin_term(output_dir),
        _ac_term(output_dir),
        _term_compare(output_dir),
        _diff_advantage(output_dir),
        _diff_impedance(output_dir),
        _cmrr(output_dir),
        _pdn_impedance(output_dir),
        _pdn_decap(output_dir),
        _equalization(output_dir),
        _jitter_tree(output_dir),
        _bathtub(output_dir),
        _flow(output_dir),
    ]
