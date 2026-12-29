"""5.7 IIR 滤波器：反馈结构与零极点稳定性。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_dot,
    save_svg,
    setup_matplotlib,
)
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    SKY,
    YELLOW,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
)

CHAPTERS = ["5.7"]


def _feedback_pz(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.3),
                                   gridspec_kw={"width_ratios": [1.35, 1]})

    # 左：二阶节反馈结构
    ax1.annotate("", xy=(1.05, 1.2), xytext=(0.15, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.4))
    ax1.text(0.1, 1.38, "$x[n]$", fontsize=11)
    ax1.add_patch(Circle((1.3, 1.2), 0.18, facecolor="white",
                         edgecolor=OKABE_ITO["black"], linewidth=1.3,
                         zorder=4))
    ax1.text(1.3, 1.2, "$\\Sigma$", ha="center", va="center", fontsize=11,
             zorder=5)
    ax1.annotate("", xy=(1.93, 1.2), xytext=(1.5, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.3))
    ax1.add_patch(Rectangle((1.95, 0.93), 1.55, 0.54, facecolor="#EAF2F8",
                            edgecolor=PRIMARY, linewidth=1.3))
    ax1.text(2.72, 1.2, "前馈 $b_0,b_1,b_2$\n（零点）", ha="center",
             va="center", fontsize=9.5)
    ax1.annotate("", xy=(4.35, 1.2), xytext=(3.55, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                 linewidth=1.4))
    ax1.text(4.4, 1.2, "$y[n]$", va="center", fontsize=11)
    ax1.plot([3.75, 3.75], [1.2, 0.3], color=SECONDARY, linewidth=1.3)
    ax1.plot([3.75, 2.72], [0.3, 0.3], color=SECONDARY, linewidth=1.3)
    ax1.add_patch(Rectangle((1.95, 0.03), 1.55, 0.54, facecolor="#FDF2E3",
                            edgecolor=SECONDARY, linewidth=1.3))
    ax1.text(2.72, 0.3, "反馈 $-a_1z^{-1}-a_2z^{-2}$\n（极点）", ha="center",
             va="center", fontsize=9.5)
    ax1.annotate("", xy=(1.3, 0.98), xytext=(1.95, 0.3),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY,
                                 linewidth=1.3,
                                 connectionstyle="angle3,angleA=90,angleB=0"))
    ax1.text(2.7, 1.95, "输出回灌输入：一个窄脉冲也能响很久",
             ha="center", fontsize=9.5, color=OKABE_ITO["grey"])
    ax1.text(2.7, -0.55, "反馈系数决定极点位置，也决定稳定与否",
             ha="center", fontsize=9.5, color=SECONDARY)
    ax1.set_xlim(0, 4.9)
    ax1.set_ylim(-0.8, 2.25)
    ax1.axis("off")
    ax1.set_title("二阶节（biquad）：前馈造零点，反馈造极点", fontsize=11)

    # 右：z 平面零极点
    theta = np.linspace(0, 2 * np.pi, 400)
    ax2.fill(np.cos(theta), np.sin(theta), color="#EAF2F8", alpha=0.55,
             zorder=0)
    ax2.plot(np.cos(theta), np.sin(theta), linestyle="--",
             color=OKABE_ITO["grey"], linewidth=1.2)
    ax2.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax2.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)

    r, ang = 0.72, 0.75
    for sgn in (1, -1):
        px, py = r * np.cos(sgn * ang), r * np.sin(sgn * ang)
        ax2.plot(px, py, marker="x", markersize=10, markeredgewidth=2.2,
                 color=SECONDARY, linestyle="none")
    ax2.plot(-1, 0, marker="o", markersize=8, markerfacecolor="white",
             markeredgewidth=1.8, color=PRIMARY, linestyle="none")

    ax2.annotate("极点 $|p|<1$\n在单位圆内 → 稳定", xy=(r * np.cos(ang),
                 r * np.sin(ang)), xytext=(0.02, 1.22), fontsize=9.5,
                 color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY,
                                 linewidth=1.1))
    ax2.annotate("零点可在圆内外\n只影响形状", xy=(-1, 0), xytext=(-1.45, -1.05),
                 fontsize=9.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY,
                                 linewidth=1.1))
    ax2.text(-1.25, 1.32, "单位圆", fontsize=9, color=OKABE_ITO["grey"])

    ax2.set_xlim(-1.55, 1.55)
    ax2.set_ylim(-1.45, 1.5)
    ax2.set_aspect("equal")
    ax2.set_xticks([-1, 0, 1])
    ax2.set_yticks([-1, 0, 1])
    ax2.set_xlabel("实部")
    ax2.set_ylabel("虚部")
    ax2.set_title("z 平面：极点必须在单位圆内", fontsize=11)

    fig.tight_layout()
    return save_svg(fig, "5.7", "iir-feedback-polezero", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.7）：公式配图、算例配图与结构对比
# ---------------------------------------------------------------------------


def _delay_box(ax, cx, cy, w=0.62, h=0.42):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.2, zorder=4))
    ax.text(cx, cy, "$z^{-1}$", ha="center", va="center", fontsize=9, zorder=5)


def _mult(ax, x, y, label, direction="down"):
    """三角形乘法器；direction 为信号穿过方向，标签写在右侧。"""
    if direction == "down":
        pts = [[x - 0.22, y + 0.20], [x + 0.22, y + 0.20], [x, y - 0.20]]
    else:
        pts = [[x - 0.22, y - 0.20], [x + 0.22, y - 0.20], [x, y + 0.20]]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FDF2E3",
                         edgecolor=SECONDARY, lw=1.2, zorder=4))
    ax.text(x + 0.30, y, label, ha="left", va="center", fontsize=9)


def _adder(ax, x, y, r=0.13):
    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#333333",
                        lw=1.1, zorder=5))
    ax.text(x, y, "+", ha="center", va="center", fontsize=8, zorder=6)


def _arrow(ax, p0, p1, color="#333333", lw=1.2):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                shrinkA=0, shrinkB=0))


def _butterworth_spec(output_dir: Path | None = None) -> Path:
    """1.3 由指标定阶：3 dB@Ωp、20 dB@Ωs 时公式给出 3.32，向上取整 N=4。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    x = np.logspace(-0.7, np.log10(5.0), 500)
    ax1.axvspan(0.2, 1.0, color="#EAF2F8", lw=0)
    ax1.axvspan(2.0, 5.0, color="#FDF2E3", lw=0)
    colors = {2: SKY, 3: ORANGE, 4: PRIMARY}
    for n, c in colors.items():
        mag = 10 * np.log10(1 / (1 + x ** (2 * n)))
        ax1.semilogx(x, mag, color=c, lw=1.8, label="N=%d" % n)
    ax1.axhline(-3, color=GREY, ls=":", lw=1.0)
    ax1.axhline(-20, color=SECONDARY, ls=":", lw=1.0)
    ax1.axvline(1.0, color=GREY, ls="--", lw=0.9)
    ax1.axvline(2.0, color=GREY, ls="--", lw=0.9)
    ax1.text(0.21, -4.4, "-3 dB", fontsize=8.2, color="#555555")
    ax1.text(0.21, -23.8, "-20 dB", fontsize=8.2, color=SECONDARY)
    ax1.text(0.42, -57, "通带", fontsize=8.5, color="#444444")
    ax1.text(2.9, -57, "阻带", fontsize=8.5, color="#444444")
    ax1.plot([2], [-12.3], "o", color=SKY, ms=5)
    ax1.plot([2], [-18.1], "o", color=ORANGE, ms=5)
    ax1.plot([2], [-24.1], "o", color=PRIMARY, ms=5)
    ax1.annotate("N=3：-18.1 dB", xy=(2, -18.1), xytext=(0.22, -33),
                 fontsize=8.2, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.annotate("N=4：-24.1 dB", xy=(2, -24.1), xytext=(0.22, -45),
                 fontsize=8.2, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_xlim(0.2, 5)
    ax1.set_ylim(-60, 3)
    ax1.set_xticks([0.25, 0.5, 1, 2, 5], ["0.25", "0.5", "1", "2", "5"])
    ax1.minorticks_off()
    ax1.set_xlabel("归一化频率 $\\Omega/\\Omega_p$")
    ax1.set_ylabel("幅度 (dB)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.3, ncol=3)
    ax1.set_title("指标：3 dB@1、20 dB@2 的巴特沃斯", fontsize=10)

    ns = np.arange(1, 6)
    att = 10 * np.log10(1 + 2 ** (2 * ns))
    cols = [SECONDARY if n < 4 else GREEN for n in ns]
    ax2.bar(ns, att, color=cols, width=0.62, alpha=0.85)
    ax2.axhline(20, color=SECONDARY, ls="--", lw=1.1)
    ax2.text(0.5, 21.2, "指标 20 dB", fontsize=8.3, color=SECONDARY, ha="left")
    for n, a in zip(ns, att):
        ax2.text(n, a + 0.8, "%.1f" % a, ha="center", fontsize=8.2, color="#333333")
    ax2.set_xlabel("阶数 N")
    ax2.set_ylabel("$\\Omega_s$ 处衰减 (dB)")
    ax2.set_xlim(0.4, 5.6)
    ax2.set_ylim(0, 38)
    ax2.set_xticks(ns)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("在 $\\Omega_s/\\Omega_p=2$ 处逐阶检查", fontsize=10)
    ax2.text(0.55, 32.8, "N = lg sqrt((100-1)/(2-1)) / lg 2 = 3.32\n向上取整 $\\to$ N=4",
             fontsize=8.2, color="#333333")
    fig.suptitle("巴特沃斯定阶：通带容限与阻带要求夹出所需阶数", fontsize=11)
    return save(fig, "5.7", "iir-butterworth-spec", output_dir)


def _freq_transform(output_dir: Path | None = None) -> Path:
    """1.4 低通原型 -> 高通/带通：同一个 N=2 原型换 s 的变量代换。"""
    fig, axes = panel_grid(3, width=3.7, height=3.3)
    N, Oc, O0, B = 2, 1.0, 2.0, 1.0
    o = np.linspace(0.02, 4, 600)
    lp = 1 / np.sqrt(1 + (o / Oc) ** (2 * N))
    hp = 1 / np.sqrt(1 + (Oc ** 2 / o) ** (2 * N))
    bp = 1 / np.sqrt(1 + ((O0 ** 2 - o ** 2) / (B * o)) ** (2 * N))
    ax = axes[0]
    ax.plot(o, lp, color=PRIMARY, lw=2.0)
    ax.axvline(1, color=GREY, ls="--", lw=1.0)
    ax.axhline(1 / np.sqrt(2), color=GREY, ls=":", lw=0.9)
    ax.text(1.08, 0.76, "$\\Omega_c=1$", fontsize=8.5, color="#444444")
    ax.text(0.10, 0.56, "通带：0 ~ $\\Omega_c$", fontsize=8.5, color="#444444")
    ax.set_title("低通原型（N=2）", fontsize=10)
    ax = axes[1]
    ax.plot(o, hp, color=SECONDARY, lw=2.0)
    ax.axvline(1, color=GREY, ls="--", lw=1.0)
    ax.text(1.08, 0.20, "$\\Omega_c=1$", fontsize=8.5, color="#444444")
    ax.text(1.55, 0.86, "通带：$\\Omega > \\Omega_c$", fontsize=8.5, color="#444444")
    ax.set_title("高通：$s \\to \\Omega_c^2/s$", fontsize=10)
    ax = axes[2]
    ax.plot(o, bp, color=GREEN, lw=2.0)
    ax.axvline(2, color=GREY, ls="--", lw=1.0)
    ax.axvline(1.56, color=GREY, ls=":", lw=0.9)
    ax.axvline(2.56, color=GREY, ls=":", lw=0.9)
    ax.text(2.0, 0.45, "$\\Omega_0=2$", fontsize=8.5, color="#444444", ha="center")
    ax.text(0.10, 0.18, "通带 1.56~2.56\n（带宽 $B=1$）", fontsize=8.5, color="#444444")
    ax.set_title("带通：$s \\to (s^2+\\Omega_0^2)/(Bs)$", fontsize=10)
    for ax in axes:
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 1.12)
        ax.set_xlabel("归一化频率 $\\Omega$")
        ax.grid(True, ls="--")
    axes[0].set_ylabel("$|H|$")
    fig.suptitle("一个低通原型，靠 s 的变量代换变成任意类型（形状不变、只挪位置）", fontsize=11)
    return save(fig, "5.7", "iir-freq-transform", output_dir)


def _s2z_mapping(output_dir: Path | None = None) -> Path:
    """2.1 两种 s->z 映射：冲激响应不变法（带状区重叠=混叠） vs 双线性（一一压入）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.3, height=3.0)
    s_ax, z_ax, s_ax2, z_ax2 = axes
    th = np.linspace(0, 2 * np.pi, 400)

    # 上左：s 平面三条带状区
    for m, c in ((0, "#EAF2F8"), (1, "#FDF2E3"), (-1, "#E8F5EE")):
        s_ax.add_patch(Rectangle((-2.3, 2 * m - 1), 2.3, 2.0,
                                 facecolor=c, edgecolor=GREY, lw=0.8))
        s_ax.text(-1.7, 2 * m, "m=%d" % m, ha="center", va="center",
                  fontsize=8.5, color="#444444")
    s_ax.axhline(0, color=GREY, lw=0.8)
    s_ax.axvline(0, color=GREY, lw=0.9)
    s_ax.set_xlim(-2.45, 0.35)
    s_ax.set_ylim(-3.55, 3.45)
    s_ax.set_xticks([-2, -1, 0])
    s_ax.set_yticks([-3, -1, 0, 1, 3], ["-3π/T", "-π/T", "0", "π/T", "3π/T"])
    s_ax.tick_params(labelsize=7.5)
    s_ax.set_xlabel("Re s", fontsize=9)
    s_ax.set_ylabel("Im s", fontsize=9)
    s_ax.grid(True, ls=":", lw=0.5)
    s_ax.set_title("冲激响应不变法 $z=e^{sT}$：s 平面", fontsize=9.5)

    # 上右：z 平面混叠
    z_ax.fill(np.cos(th), np.sin(th), color="#EAF2F8", alpha=0.6, zorder=0)
    z_ax.plot(np.cos(th), np.sin(th), color=GREY, ls="--", lw=1.1)
    z_ax.axhline(0, color=GREY, lw=0.7)
    z_ax.axvline(0, color=GREY, lw=0.7)
    ang = np.deg2rad(40)
    z_ax.plot([np.cos(ang)], [np.sin(ang)], "o", color=SECONDARY, ms=7)
    z_ax.text(np.cos(ang) + 0.08, np.sin(ang) + 0.06, "$\\omega_0$",
              fontsize=9, color=SECONDARY)
    z_ax.text(-1.45, 1.6, "$\\Omega_0$ 与 $\\Omega_0+2\\pi/T$ 落在同一点\n$\\to$ 频谱副本重叠（混叠）",
              fontsize=8.2, color="#444444", va="top")
    z_ax.set_xlim(-1.5, 1.5)
    z_ax.set_ylim(-1.5, 1.65)
    z_ax.set_aspect("equal")
    z_ax.set_xlabel("实部", fontsize=9)
    z_ax.set_ylabel("虚部", fontsize=9)
    z_ax.tick_params(labelsize=7.5)
    z_ax.grid(True, ls=":", lw=0.5)
    z_ax.set_title("z 平面：多条带重叠 = 混叠", fontsize=9.5)

    # 下左：双线性，整个左半平面
    s_ax2.add_patch(Rectangle((-2.3, -3.2), 2.3, 6.4, facecolor="#EAF2F8",
                              edgecolor=GREY, lw=0.8))
    s_ax2.axhline(0, color=GREY, lw=0.8)
    s_ax2.axvline(0, color=GREY, lw=0.9)
    s_ax2.text(-2.2, 2.8, "整个左半平面（全部）\n一一压进单位圆", fontsize=8.3, color="#444444")
    s_ax2.text(-0.08, 2.55, "jΩ 轴\n$\\to$ 单位圆", fontsize=8.0, color=PRIMARY, ha="right")
    s_ax2.set_xlim(-2.45, 0.35)
    s_ax2.set_ylim(-3.55, 3.45)
    s_ax2.set_xticks([-2, -1, 0])
    s_ax2.set_yticks([-3, -1, 0, 1, 3], ["-3π/T", "-π/T", "0", "π/T", "3π/T"])
    s_ax2.tick_params(labelsize=7.5)
    s_ax2.set_xlabel("Re s", fontsize=9)
    s_ax2.set_ylabel("Im s", fontsize=9)
    s_ax2.grid(True, ls=":", lw=0.5)
    s_ax2.set_title("双线性变换：s 平面", fontsize=9.5)

    # 下右：双线性，整个单位圆内
    z_ax2.fill(np.cos(th), np.sin(th), color="#EAF2F8", alpha=0.8, zorder=0)
    z_ax2.plot(np.cos(th), np.sin(th), color=GREY, ls="--", lw=1.1)
    z_ax2.axhline(0, color=GREY, lw=0.7)
    z_ax2.axvline(0, color=GREY, lw=0.7)
    for (px, py), lab, dx, dy in (((1, 0), "$\\omega=0$", -0.1, -0.22),
                                  ((0, 1), "$\\omega=\\pi/2$", -0.05, 0.12),
                                  ((-1, 0), "$\\omega=\\pi$", -0.2, -0.22)):
        z_ax2.plot([px], [py], "o", color=PRIMARY, ms=5)
        z_ax2.text(px + dx, py + dy, lab, fontsize=8.0, color=PRIMARY)
    z_ax2.text(-1.45, 1.6, "圆内每一点只对应一个 s\n$\\to$ 不混叠", fontsize=8.2, color="#444444", va="top")
    z_ax2.set_xlim(-1.5, 1.5)
    z_ax2.set_ylim(-1.5, 1.65)
    z_ax2.set_aspect("equal")
    z_ax2.set_xlabel("实部", fontsize=9)
    z_ax2.set_ylabel("虚部", fontsize=9)
    z_ax2.tick_params(labelsize=7.5)
    z_ax2.grid(True, ls=":", lw=0.5)
    z_ax2.set_title("z 平面：一一对应，无混叠", fontsize=9.5)

    for a in (s_ax, s_ax2):
        a.text(1.04, 0.5, "$\\to$", transform=a.transAxes, fontsize=20,
               va="center", ha="left", clip_on=False)

    fig.suptitle("两种 $s\\to z$ 映射：冲激响应不变法会重叠混叠，双线性一一压入单位圆", fontsize=11)
    return save(fig, "5.7", "iir-s2z-mapping", output_dir)


def _bilinear_warp(output_dir: Path | None = None) -> Path:
    """2.2 双线性变换的频率弯曲与预畸变（fs=8 kHz，与走一遍算例一致）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    k = 16000.0
    x = np.linspace(0, 0.75, 500)
    om = k * np.tan(x * np.pi / 2) / 1000.0
    lin = k * x * np.pi / 2 / 1000.0
    ax.plot(x, om, color=PRIMARY, lw=2.2,
            label="$\\Omega=\\frac{2}{T}\\tan(\\omega/2)$（双线性）")
    ax.plot(x, lin, color=GREY, ls="--", lw=1.4, label="不预畸变：$\\Omega=2\\pi f$（直线）")
    ax.plot([0.25], [6.627], "o", color=SECONDARY, ms=7, zorder=5)
    ax.plot([0.5], [16.0], "o", color=SECONDARY, ms=7, zorder=5)
    ax.annotate("$\\omega_p=0.25\\pi$\n$\\Omega_p=6.63$ krad/s", xy=(0.25, 6.627),
                xytext=(0.04, 12.5), fontsize=8.6, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("$\\omega_s=0.5\\pi$\n$\\Omega_s=16.0$ krad/s", xy=(0.5, 16.0),
                xytext=(0.36, 28.0), fontsize=8.6, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    # 不预畸变：同一 ωs 用 2πf 得到 12.57 krad/s，反代后落到 0.424π
    ax.plot([0.5, 0.5], [12.57, 16.0], color="#555555", ls=":", lw=1.1)
    ax.plot([0.4238, 0.5], [12.57, 12.57], color="#555555", ls="--", lw=1.1)
    ax.plot([0.4238, 0.4238], [0, 12.57], color="#555555", ls=":", lw=1.1)
    ax.annotate("不预畸变：设计在 12.57 krad/s\n反代回 0.424π = 1.70 kHz\n阻带边内缩 0.30 kHz",
                xy=(0.4238, 12.57), xytext=(0.02, 28.5), fontsize=8.6,
                color="#333333", arrowprops=dict(arrowstyle="->", color="#555555", lw=1.0))
    ax.set_xlim(0, 0.78)
    ax.set_ylim(0, 40)
    ax.set_xticks([0, 0.25, 0.4238, 0.5, 0.75],
                  ["0", "0.25π\n(1 kHz)", "0.424π", "0.5π\n(2 kHz)", "0.75π"])
    ax.set_yticks([0, 6.63, 12.57, 16, 20, 30, 40])
    ax.set_xlabel("数字角频率 $\\omega/\\pi$（$\\omega=\\pi$ 对应 $f_s/2=4$ kHz）")
    ax.set_ylabel("模拟频率 $\\Omega$ (krad/s)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.4)
    ax.set_title("频率弯曲：$\\Omega=(2/T)\\tan(\\omega/2)$，越靠近 $\\pi$ 弯得越厉害（$f_s=8$ kHz）", fontsize=10.5)
    return save(fig, "5.7", "iir-bilinear-warp", output_dir)


def _design_flow(output_dir: Path | None = None) -> Path:
    """2.3 设计流程：四步，旁标 1 kHz / 2 kHz 走一遍的数值。"""
    nodes = flow_nodes(
        [
            ("spec", "数字指标：fs=8 kHz\n通带 1 kHz、阻带 2 kHz", "start"),
            ("omega", "换成数字角频率\nwp=0.25*pi, ws=0.5*pi", "box"),
            ("pre", "预畸变 Omega=(2/T)tan(w/2)\nOp=6627, Os=16000 rad/s", "box"),
            ("proto", "选原型、定阶 N\nOs/Op=2.41", "box"),
            ("hs", "设计模拟原型 H(s)\n巴特沃斯 / 切比雪夫 / 椭圆", "box"),
            ("bil", "双线性变换\ns=(2/T)(1-z^-1)/(1+z^-1)", "box"),
            ("hz", "得到 H(z)\n拆成二阶节 SOS", "box"),
            ("check", "验证数字频响\n2 kHz 处达标？", "decision"),
            ("ok", "输出系数 b, a", "end"),
            ("fix", "加大阶数 N\n或换原型", "box"),
        ]
    )
    edges = [
        ("spec", "omega"),
        ("omega", "pre"),
        ("pre", "proto"),
        ("proto", "hs"),
        ("hs", "bil"),
        ("bil", "hz"),
        ("hz", "check"),
        ("check", "ok", "满足"),
        ("check", "fix", "不满足", {"color": SECONDARY, "style": "dashed"}),
        ("fix", "proto", "重新设计", {"color": SECONDARY, "style": "dashed", "constraint": False}),
    ]
    dot = dot_graph(nodes, edges, rankdir="TB",
                    graph_attrs={"nodesep": "0.28", "ranksep": "0.32"})
    return save_dot(dot, "5.7", "iir-design-flow", output_dir)


def _walkthrough_1k_2k(output_dir: Path | None = None) -> Path:
    """走一遍：fs=8 kHz，1 kHz 通带、2 kHz 阻带；预畸变 Ωp=6627、Ωs=16000，比值 2.41。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)

    # 左：数字频率轴 -> 模拟频率轴
    ax1.set_xlim(0, 4.4)
    ax1.set_ylim(0, 1.08)
    ax1.axis("off")
    y_dig, y_ana = 0.80, 0.38
    ax1.annotate("", xy=(4.15, y_dig), xytext=(0.25, y_dig),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1, shrinkA=0, shrinkB=0))
    ax1.annotate("", xy=(4.15, y_ana), xytext=(0.25, y_ana),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1, shrinkA=0, shrinkB=0))
    ax1.text(0.22, 0.96, "数字频率 f (kHz)", fontsize=9, color="#333333")
    ax1.text(0.22, 0.50, "$\\Omega$ (krad/s)", fontsize=9, color="#333333")
    for f in (0, 1, 2, 4):
        xx = 0.25 + f
        ax1.plot([xx, xx], [y_dig - 0.03, y_dig + 0.03], color="#333333", lw=1.0)
        ax1.text(xx, y_dig - 0.05, str(f), ha="center", va="top", fontsize=8.3)
    for om in (0, 5, 10, 15, 20):
        xx = 0.25 + om / 5.0
        ax1.plot([xx, xx], [y_ana - 0.03, y_ana + 0.03], color="#333333", lw=1.0)
        ax1.text(xx, y_ana - 0.05, str(om), ha="center", va="top", fontsize=8.3)
    _arrow(ax1, (1.25, y_dig - 0.09), (0.25 + 6.627 / 5, y_ana + 0.04), color=SECONDARY, lw=1.4)
    _arrow(ax1, (2.25, y_dig - 0.09), (0.25 + 16.0 / 5, y_ana + 0.04), color=SECONDARY, lw=1.4)
    _arrow(ax1, (2.25, y_dig - 0.09), (0.25 + 12.566 / 5, y_ana + 0.04), color=GREY, lw=1.2)
    ax1.text(0.25 + 6.627 / 5 + 0.08, y_ana + 0.07, "6.63", fontsize=8.2, color=SECONDARY, ha="left")
    ax1.text(0.25 + 16.0 / 5 + 0.08, y_ana + 0.09, "16.0", fontsize=8.2, color=SECONDARY, ha="left")
    ax1.text(0.25 + 12.566 / 5 - 0.05, y_ana + 0.11, "12.57", fontsize=8.2, color="#555555", ha="right")
    ax1.text(1.65, 0.58, "用 tan 预畸变", fontsize=8.2, color=SECONDARY)
    ax1.text(2.55, 0.17, "直接用 $2\\pi f$", fontsize=8.2, color="#555555")
    ax1.text(0.22, 0.05, "比值：$\\Omega_s/\\Omega_p=16000/6627=2.41$；用 $2\\pi f$ 只有 2.00",
             fontsize=8.4, color="#333333")
    ax1.set_title("数字频率 $\\to$ 预畸变模拟频率", fontsize=10)

    # 右：检查点——阻带边落在哪
    ax2.set_xlim(0, 4.4)
    ax2.set_ylim(0, 1.05)
    ax2.axis("off")
    y0 = 0.52
    ax2.annotate("", xy=(4.15, y0), xytext=(0.25, y0),
                 arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1, shrinkA=0, shrinkB=0))
    ax2.text(0.22, 0.95, "数字频率 f (kHz)", fontsize=9, color="#333333")
    for f in (0, 1, 2, 3, 4):
        xx = 0.25 + f
        ax2.plot([xx, xx], [y0 - 0.03, y0 + 0.03], color="#333333", lw=1.0)
        ax2.text(xx, y0 - 0.06, str(f), ha="center", va="top", fontsize=8.3)
    ax2.fill_between([0.25 + 1.70, 0.25 + 2.00], y0 - 0.05, y0 + 0.05, color="#FBE3DC", lw=0)
    ax2.plot([0.25 + 1.00], [y0], "o", color=PRIMARY, ms=6, zorder=5)
    ax2.plot([0.25 + 1.70], [y0], "o", color=SECONDARY, ms=6, zorder=5)
    ax2.plot([0.25 + 2.00], [y0], "o", color=GREEN, ms=6, zorder=5)
    ax2.text(0.25 + 1.00, y0 + 0.10, "1.00 kHz", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.text(0.25 + 2.12, y0 + 0.10, "2.00 kHz 准确", ha="left", fontsize=8.2, color=GREEN)
    ax2.annotate("1.70 kHz", xy=(0.25 + 1.70, y0 + 0.03), xytext=(0.25 + 1.35, y0 + 0.27),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.annotate("内缩 0.30 kHz（15%）", xy=(0.25 + 1.95, y0 - 0.06), xytext=(0.25 + 1.95, 0.33),
                 ha="center", fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.text(0.22, 0.20, "预畸变：$\\Omega_s=16000\\to 0.5\\pi\\to 2.00$ kHz 准确\n"
             "漏预畸变：$\\Omega_s=12566\\to 0.424\\pi\\to 1.70$ kHz",
             fontsize=8.3, color="#333333", va="top")
    ax2.set_title("检查点：阻带边落在哪", fontsize=10)

    fig.suptitle("走一遍：$f_s=8$ kHz，通带 1 kHz、阻带 2 kHz 的预畸变与反代", fontsize=11)
    return save(fig, "5.7", "iir-walkthrough-1k-2k", output_dir)


def _direct_forms(output_dir: Path | None = None) -> Path:
    """3.1 直接 I/II 型结构与高阶直接型的量化敏感（8 阶巴特沃斯，系数 3 位小数）。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 5.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.42, wspace=0.24)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    # ---- 直接 I 型 ----
    ax1.set_xlim(-0.35, 7.3)
    ax1.set_ylim(0.2, 6.2)
    ax1.axis("off")
    y_ff, y_add, y_fb = 5.1, 3.1, 1.0
    ax1.text(0.05, y_ff + 0.28, "$x[n]$", fontsize=10)
    _arrow(ax1, (0.25, y_ff), (0.85, y_ff))
    ax1.plot([0.85, 5.6], [y_ff, y_ff], color="#333333", lw=1.2)
    for cx in (0.85, 2.85, 4.85):
        ax1.plot([cx], [y_ff], "o", color="#333333", ms=4.5, zorder=5)
    for cx in (1.85, 3.85):
        _delay_box(ax1, cx, y_ff)
    for cx, lab in ((0.85, "$b_0$"), (2.85, "$b_1$"), (4.85, "$b_2$")):
        ax1.plot([cx, cx], [y_ff - 0.05, 4.35], color="#333333", lw=1.1)
        _mult(ax1, cx, 4.15, lab, direction="down")
        ax1.plot([cx, cx], [3.95, y_add + 0.13], color="#333333", lw=1.1)
    ax1.plot([0.85, 5.6], [y_add, y_add], color="#333333", lw=1.2)
    for cx in (0.85, 2.85, 4.85):
        _adder(ax1, cx, y_add)
    _arrow(ax1, (5.6, y_add), (6.6, y_add))
    ax1.text(6.65, y_add, "$y[n]$", va="center", fontsize=10)
    ax1.plot([5.6, 5.6], [y_add, y_fb], color=SECONDARY, lw=1.2)
    ax1.plot([0.85, 5.6], [y_fb, y_fb], color=SECONDARY, lw=1.2)
    for cx in (0.85, 2.85):
        ax1.plot([cx], [y_fb], "o", color=SECONDARY, ms=4.5, zorder=5)
    for cx in (4.35, 2.35):
        _delay_box(ax1, cx, y_fb)
    for cx, lab in ((2.85, "$-a_1$"), (0.85, "$-a_2$")):
        ax1.plot([cx, cx], [y_fb + 0.05, 2.25], color=SECONDARY, lw=1.1)
        _mult(ax1, cx, 2.05, lab, direction="up")
        ax1.plot([cx, cx], [1.85, y_add - 0.13], color=SECONDARY, lw=1.1)
    ax1.text(0.6, 0.42, "前馈：输入延迟链 $\\times$ b", fontsize=8.3, color="#444444")
    ax1.text(3.5, 0.42, "反馈：输出延迟链 $\\times$ (-a)", fontsize=8.3, color=SECONDARY)
    ax1.set_title("直接 I 型：输入、输出各一条延迟链（共 4 个 $z^{-1}$）", fontsize=10)

    # ---- 直接 II 型 ----
    ax2.set_xlim(-0.35, 7.6)
    ax2.set_ylim(0.2, 6.2)
    ax2.axis("off")
    y_mid, y_ff2, y_fb2 = 4.0, 2.05, 5.05
    ax2.text(0.05, y_mid + 0.30, "$x[n]$", fontsize=10)
    _arrow(ax2, (0.25, y_mid), (0.70, y_mid))
    _adder(ax2, 0.85, y_mid)
    ax2.plot([0.85, 5.7], [y_mid, y_mid], color="#333333", lw=1.2)
    for cx in (1.7, 3.7, 5.7):
        ax2.plot([cx], [y_mid], "o", color="#333333", ms=4.5, zorder=5)
    for cx in (2.7, 4.7):
        _delay_box(ax2, cx, y_mid)
    ax2.text(1.7, y_mid + 0.28, "$w[n]$", fontsize=9, ha="center")
    for cx, lab in ((1.7, "$b_0$"), (3.7, "$b_1$"), (5.7, "$b_2$")):
        ax2.plot([cx, cx], [y_mid - 0.05, y_ff2 + 0.22], color="#333333", lw=1.1)
        _mult(ax2, cx, y_ff2, lab, direction="down")
        ax2.plot([cx, cx], [y_ff2 - 0.22, 1.23], color="#333333", lw=1.1)
    ax2.plot([1.7, 6.6], [1.1, 1.1], color="#333333", lw=1.2)
    for cx in (1.7, 3.7, 5.7):
        _adder(ax2, cx, 1.1)
    _arrow(ax2, (6.6, 1.1), (7.1, 1.1))
    ax2.text(7.15, 1.1, "$y[n]$", va="center", fontsize=10)
    for cx, lab in ((3.7, "$-a_1$"), (5.7, "$-a_2$")):
        ax2.plot([cx, cx], [y_mid + 0.05, y_fb2 - 0.22], color=SECONDARY, lw=1.1)
        _mult(ax2, cx, y_fb2, lab, direction="up")
        ax2.plot([cx, cx], [y_fb2 + 0.22, 5.65], color=SECONDARY, lw=1.1)
    ax2.plot([0.85, 5.7], [5.65, 5.65], color=SECONDARY, lw=1.2)
    _arrow(ax2, (0.85, 5.65), (0.85, y_mid + 0.16), color=SECONDARY, lw=1.2)
    ax2.text(1.0, 5.32, "反馈", fontsize=8.3, color=SECONDARY)
    ax2.text(0.4, 0.5, "共用一条延迟链（只需 2 个 $z^{-1}$）：\n$w[n]=x[n]-a_1w[n-1]-a_2w[n-2]$",
             fontsize=8.2, color="#444444")
    ax2.set_title("直接 II 型：共用延迟链，寄存器减半", fontsize=10)

    # ---- z 平面：系数量化后的极点 ----
    th = np.linspace(0, 2 * np.pi, 400)
    ax3.fill(np.cos(th), np.sin(th), color="#EAF2F8", alpha=0.6, zorder=0)
    ax3.plot(np.cos(th), np.sin(th), color=GREY, ls="--", lw=1.1)
    ax3.axhline(0, color=GREY, lw=0.7)
    ax3.axvline(0, color=GREY, lw=0.7)
    T = 1 / 8000.0
    N = 8
    Oc = 2 / T * np.tan(0.15 * np.pi / 2)
    kk = np.arange(N)
    pa = Oc * np.exp(1j * np.pi * (2 * kk + N + 1) / (2 * N))
    zp = (1 + pa * T / 2) / (1 - pa * T / 2)
    den = np.poly(zp).real
    zp_dir = np.roots(np.round(den, 3))
    zp_sos = []
    for a, b in ((zp[0], zp[7]), (zp[1], zp[6]), (zp[2], zp[5]), (zp[3], zp[4])):
        zp_sos.extend(np.roots(np.round(np.poly([a, b]).real, 3)))
    zp_sos = np.array(zp_sos)
    ax3.plot(zp.real, zp.imag, "x", color=ORANGE, ms=8, mew=1.8,
             label="理想极点（最大 0.915）")
    ax3.plot(zp_dir.real, zp_dir.imag, "o", mfc="none", mec=SECONDARY, ms=8, mew=1.4,
             label="直接型量化后（最大 1.027）")
    ax3.plot(zp_sos.real, zp_sos.imag, "+", color=GREEN, ms=11, mew=1.3,
             label="SOS 量化后（最大 0.915）")
    out = zp_dir[np.argmax(np.abs(zp_dir))]
    ax3.annotate("跑到圆外：1.027 > 1\n$\\to$ 系统发散", xy=(out.real, out.imag),
                 xytext=(-1.43, 1.6), va="top", fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax3.set_xlim(-1.45, 1.45)
    ax3.set_ylim(-1.45, 1.68)
    ax3.set_aspect("equal")
    ax3.set_xlabel("实部", fontsize=9)
    ax3.set_ylabel("虚部", fontsize=9)
    ax3.tick_params(labelsize=7.5)
    ax3.grid(True, ls=":")
    ax3.legend(loc="lower left", fontsize=7.4, frameon=True, facecolor="white",
               edgecolor="none", framealpha=0.85)
    ax3.set_title("8 阶低通（$f_s=8$ kHz，$f_c=0.15\\pi$），分母系数保留 3 位小数", fontsize=9.5)

    # ---- 文字结论 ----
    ax4.axis("off")
    ax4.set_xlim(0, 10)
    ax4.set_ylim(0, 6)
    ax4.text(0.2, 5.35, "为什么高阶直接型危险", fontsize=10.5, color="#333333")
    lines = [
        ("直接型：分母是 1 个 8 次多项式，共 9 个系数", "#333333"),
        ("量化到 3 位小数，极点从 0.915 偏到 1.027", SECONDARY),
        ("1.027 > 1 $\\to$ 极点越出单位圆，输出发散", SECONDARY),
        ("SOS：4 个二阶节，每节只改 2 个分母系数", "#333333"),
        ("同样的 3 位小数下，极点仍为 0.915，稳定", GREEN),
        ("结论：高阶 IIR 拆成二阶节，误差只影响局部", PRIMARY),
    ]
    for i, (txt, c) in enumerate(lines):
        ax4.text(0.2, 4.55 - i * 0.75, txt, fontsize=9, color=c, va="center")
    ax4.set_title("系数量化：直接型 vs 级联型", fontsize=10)

    fig.suptitle("直接 I/II 型二阶节，以及高阶直接型的系数量化敏感（同一组 8 阶巴特沃斯）", fontsize=11)
    return save(fig, "5.7", "iir-direct-forms", output_dir)


def _sos_cascade(output_dir: Path | None = None) -> Path:
    """3.2 级联型（SOS）：三个二阶节相乘。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.text(5.0, 4.05, "$H(z)=H_1(z)\\,H_2(z)\\cdots H_K(z)$", ha="center", fontsize=12)
    centers = (2.35, 5.1, 7.85)
    for i, cx in enumerate(centers, start=1):
        ax.add_patch(Rectangle((cx - 1.15, 1.75), 2.3, 1.25, facecolor="#EAF2F8",
                               edgecolor=PRIMARY, lw=1.3, zorder=3))
        ax.text(cx, 2.375,
                "$\\frac{b_{0%d}+b_{1%d}z^{-1}+b_{2%d}z^{-2}}{1+a_{1%d}z^{-1}+a_{2%d}z^{-2}}$"
                % (i, i, i, i, i), ha="center", va="center", fontsize=9.6, zorder=4)
        ax.text(cx, 3.16, "二阶节 %d" % i, ha="center", fontsize=8.8, color="#444444")
    ax.text(0.15, 2.375, "$x[n]$", va="center", fontsize=10)
    _arrow(ax, (0.65, 2.375), (1.15, 2.375))
    _arrow(ax, (3.55, 2.375), (3.90, 2.375))
    _arrow(ax, (6.30, 2.375), (6.65, 2.375))
    _arrow(ax, (9.05, 2.375), (9.55, 2.375))
    ax.text(9.62, 2.375, "$y[n]$", va="center", fontsize=10)
    ax.text(5.0, 1.2, "每节 2 个零点 + 1 对共轭极点，只需 5 个系数（分母首项固定为 1）",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(5.0, 0.72, "工程库把整条链存成 SOS 数组：每行 [b0, b1, b2, 1, a1, a2]",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(5.0, 0.24, "8 阶 = 4 节；量化误差只在本节内传播，不牵动其他节的极点",
            ha="center", fontsize=8.8, color=PRIMARY)
    ax.set_title("级联型（SOS）：高阶 IIR 拆成若干二阶节首尾相乘", fontsize=10.5)
    return save(fig, "5.7", "iir-sos-cascade", output_dir)


def _parallel_form(output_dir: Path | None = None) -> Path:
    """3.3 并联型：部分分式支路相加。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.6)
    ax.set_xlim(0, 8.2)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.text(3.8, 4.85, "$H(z)=A+\\sum_{i=1}^{K}\\frac{B_i}{1-p_iz^{-1}}$",
            ha="center", fontsize=12)
    ys = (4.0, 3.0, 2.0, 1.0)
    labels = ["$A$", "$\\frac{B_1}{1-p_1z^{-1}}$", "$\\frac{B_2}{1-p_2z^{-1}}$",
              "$\\frac{B_3}{1-p_3z^{-1}}$"]
    ax.text(0.15, 2.5, "$x[n]$", va="center", fontsize=10)
    ax.plot([0.65, 1.15], [2.5, 2.5], color="#333333", lw=1.2)
    ax.plot([1.15, 1.15], [0.9, 4.1], color="#333333", lw=1.2)
    for y, lab in zip(ys, labels):
        _arrow(ax, (1.15, y), (1.95, y))
        ax.add_patch(Rectangle((2.0, y - 0.36), 2.5, 0.72, facecolor="#EAF2F8",
                               edgecolor=PRIMARY, lw=1.2, zorder=3))
        ax.text(3.25, y, lab, ha="center", va="center", fontsize=10.6, zorder=4)
        ax.plot([4.5, 5.5], [y, y], color="#333333", lw=1.2)
    ax.plot([5.5, 5.5], [0.9, 4.1], color="#333333", lw=1.2)
    _arrow(ax, (5.5, 2.5), (6.0, 2.5))
    _adder(ax, 6.15, 2.5, r=0.15)
    _arrow(ax, (6.30, 2.5), (7.0, 2.5))
    ax.text(7.05, 2.5, "$y[n]$", va="center", fontsize=10)
    ax.text(6.15, 2.95, "相加", ha="center", fontsize=8.2, color="#444444")
    ax.text(0.3, 0.35, "各支路并行计算、互不依赖；缺点是部分分式展开要求极点互异，零点分配不如级联灵活",
            fontsize=8.5, color="#333333")
    ax.set_title("并联型：把 H(z) 拆成若干一阶支路（或常数 A）相加", fontsize=10.5)
    return save(fig, "5.7", "iir-parallel-form", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _feedback_pz(output_dir),
        _butterworth_spec(output_dir),
        _freq_transform(output_dir),
        _s2z_mapping(output_dir),
        _bilinear_warp(output_dir),
        _design_flow(output_dir),
        _walkthrough_1k_2k(output_dir),
        _direct_forms(output_dir),
        _sos_cascade(output_dir),
        _parallel_form(output_dir),
    ]
