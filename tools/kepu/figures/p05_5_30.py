"""5.30 采样控制系统：采样-数字-保持环路与零阶保持波形。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["5.30"]


def _loop_diagram(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph samplingloop {
  rankdir=LR;
  graph [label="采样控制系统：连续量 → 离散算法 → 零阶保持 → 连续对象", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=12, margin="0.12,0.06"];
  edge [fontsize=10];

  R [label="r(t)"];
  S1 [shape=circle, label="+", width=0.4, fixedsize=true];
  SAMP [shape=box, label="采样器\\n(ADC)\\n周期 T", style="rounded,dashed"];
  DIG [label="数字控制器\\nPID / 差分方程"];
  ZOH [label="零阶保持\\n(ZOH / PWM)"];
  P [label="连续对象\\nGp(s)"];
  Y [label="y(t)"];

  R -> S1;
  S1 -> SAMP [label="e(t)"];
  SAMP -> DIG [label="e(k)"];
  DIG -> ZOH [label="u(k)"];
  ZOH -> P [label="u(t) 阶梯"];
  P -> Y;
  Y -> S1 [constraint=false, label="反馈"];
}
"""
    return save_dot(dot_source, "5.30", "sampling-loop", output_dir)


def _zoh_wave(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    T = 0.5
    t = np.linspace(0, 5.2, 1200)
    y = np.sin(1.4 * t)
    ks = np.arange(0, 5.2, T)
    yk = np.sin(1.4 * ks)

    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.plot(t, y, color=OKABE_ITO["grey"], lw=1.6, linestyle="--", label="连续信号")
    ax.step(ks, yk, where="post", color=PRIMARY, lw=2.0,
            label="零阶保持输出（阶梯）")
    ax.plot(ks, yk, "o", color=SECONDARY, ms=5.5, label="采样时刻 $kT$")

    for k in ks[:6]:
        ax.axvline(k, color=ACCENT, lw=0.7, linestyle=":", alpha=0.6)
    ax.annotate("", xy=(T, -1.15), xytext=(0, -1.15),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax.text(T / 2, -1.34, "采样周期 $T$", ha="center", fontsize=9.5, color=ACCENT)
    ax.annotate("保持值直到下一拍\n平均滞后约 $T/2$", xy=(2.25, np.sin(1.4 * 2.0)),
                xytext=(3.0, -0.55), fontsize=9.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.set_xlim(0, 5.2)
    ax.set_ylim(-1.5, 1.3)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("幅值")
    ax.set_title("零阶保持把离散样本变成阶梯信号，代价是 $T/2$ 的平均延迟")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()

    return save_svg(fig, "5.30", "zoh-staircase", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.30）：采样/保持、离散稳定、数字 PID
# ---------------------------------------------------------------------------

import matplotlib.patches as mp
from matplotlib.lines import Line2D

from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, panel_grid, save, timing


def _box(ax, x, y, w, h, text, color=PRIMARY, fontsize=9):
    ax.add_patch(
        mp.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor="#FFFFFF", edgecolor=color, lw=1.4,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _aliasing_sampling(output_dir: Path | None = None) -> Path:
    """采样频率够与不够：fs=10f0 还原；fs=1.5f0 混叠成 0.5f0 慢波。"""
    fig, axes = panel_grid(2, width=4.4, height=3.2)
    f0 = 1.0
    t = np.linspace(0, 2, 1200)
    sig = np.sin(2 * np.pi * f0 * t)
    for ax, fs, title in (
        (axes[0], 10.0, "$f_s=10f_0$：采样点能还原原波"),
        (axes[1], 1.5, "$f_s=1.5f_0$：采样点看着像 0.5$f_0$ 慢波"),
    ):
        ax.plot(t, sig, color=GREY, lw=1.4, ls="--", label="连续信号（$f_0$）")
        ts = np.arange(0, 2 + 1e-9, 1.0 / fs)
        ys = np.sin(2 * np.pi * f0 * ts)
        ax.vlines(ts, 0, ys, color=PRIMARY, lw=1.1, alpha=0.8)
        ax.plot(ts, ys, "o", color=PRIMARY, ms=5, label="采样值")
        if fs <= 2:
            fa = abs(fs - f0)
            ax.plot(t, -np.sin(2 * np.pi * fa * t), color=SECONDARY, lw=1.6,
                    label="混叠出的 %.1f$f_0$ 慢波" % fa)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.5, 1.95)
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("幅值")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=9.5)
        ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    axes[1].text(0.05, -1.42, "采样率不到信号频率 2 倍：\n看到的慢波是假象（混叠）", fontsize=8.2, color=SECONDARY)
    fig.suptitle("奈奎斯特条件：$f_s>2f_{\\max}$ 才不混叠", fontsize=10.5)
    return save(fig, "5.30", "aliasing-sampling", output_dir)


def _zoh_phase_lag(output_dir: Path | None = None) -> Path:
    """ZOH 阶梯中心滞后 T/2；对应相位滞后约 omega*T/2。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.4, height=3.0)
    T = 1.0
    f = 0.15
    t = np.linspace(0, 6, 1400)
    y = np.sin(2 * np.pi * f * t)
    ks = np.arange(0, 6 + 1e-9, T)
    yk = np.sin(2 * np.pi * f * ks)
    ax1.step(ks, yk, where="post", color=PRIMARY, lw=1.8, label="ZOH 输出（阶梯）")
    ax1.plot(t, y, color=GREY, lw=1.3, ls="--", label="原连续信号")
    ax1.plot(t, np.sin(2 * np.pi * f * (t - T / 2)), color=SECONDARY, lw=1.4, ls="-.",
             label="原信号右移 T/2（阶梯中心线）")
    ax1.plot(ks + T / 2, yk, "o", color=SECONDARY, ms=4.5, label="阶梯中点")
    ax1.annotate("", xy=(0.5, -1.1), xytext=(0.0, -1.1),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(0.25, -1.35, "T/2", ha="center", fontsize=9, color=ORANGE)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-1.5, 1.9)
    ax1.set_xlabel("时间（以采样周期 T 为单位）")
    ax1.set_ylabel("幅值")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper center", ncol=2, frameon=False, fontsize=7.5)
    ax1.set_title("阶梯中点落在“原信号滞后 T/2”的曲线上", fontsize=9.5)

    r = np.linspace(0, 0.5, 300)
    ax2.plot(r, -180.0 * r, color=PRIMARY, lw=1.8)
    for rr, off in ((0.2, (8, 4)), (0.5, (-16, 8))):
        ax2.plot([rr], [-180 * rr], "o", color=SECONDARY, ms=5)
        ax2.annotate("%.0f°" % (-180 * rr), xy=(rr, -180 * rr), xytext=off,
                     textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax2.plot([0.1], [-18], "o", color=SECONDARY, ms=5)
    ax2.annotate("fs=10 倍带宽（$f/f_s=0.1$）\n时也滞后 18°", xy=(0.1, -18), xytext=(0.02, -80),
                 fontsize=8.3, color="#555555",
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.set_xlim(0, 0.5)
    ax2.set_ylim(-100, 12)
    ax2.set_xlabel("归一化频率 $f/f_s$")
    ax2.set_ylabel("相位滞后 (°)")
    ax2.grid(True, ls="--")
    ax2.set_title("相位滞后约 $-\\omega T/2$，随频率线性增大，侵蚀相位裕度", fontsize=9.5)
    return save(fig, "5.30", "zoh-phase-lag", output_dir)


def _buck_sample_timing(output_dir: Path | None = None) -> Path:
    """走一遍：Buck 100 kHz 两拍时序，Vout 1.00->1.06 V，d 0.40->0.50->0.57。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(8.6, 5.8), gridspec_kw={"height_ratios": [1.9, 0.8, 1.1]}
    )
    rows = [
        {"name": "PWM 周期", "kind": "clk", "t0": 0, "t1": 25, "period": 10},
        {"name": "ADC 采样", "kind": "levels", "levels": [
            (0, 2.9, 0), (2.9, 3.5, 1), (3.5, 12.9, 0), (12.9, 13.5, 1),
            (13.5, 22.9, 0), (22.9, 23.5, 1), (23.5, 25, 0),
        ]},
        {"name": "PID 计算", "kind": "levels", "levels": [
            (0, 3.5, 0), (3.5, 5.6, 1), (5.6, 13.5, 0), (13.5, 15.6, 1),
            (15.6, 23.5, 0), (23.5, 25, 1),
        ]},
        {"name": "占空比更新", "kind": "levels", "levels": [
            (0, 10, 0), (10, 10.6, 1), (10.6, 20, 0), (20, 20.6, 1), (20.6, 25, 0),
        ], "xlabel": ""},
    ]
    timing(
        ax1, rows, t_max=25,
        marks=[(3.2, "采样 1.00 V"), (13.2, "采样 1.06 V")],
        phases=[(0, 10, "第 1 拍"), (10, 20, "第 2 拍"), (20, 25, "第 3 拍")],
    )
    ax1.set_title("Buck 100 kHz（T=10 $\\mu$s）：开关噪声稳定后采样，PID 算完下一拍更新占空比", fontsize=9.5, pad=8)

    ax2.step([0, 10, 20, 25], [0.40, 0.50, 0.57, 0.57], where="post", color=PRIMARY, lw=1.8)
    for x, yv in ((5, 0.40), (15, 0.50), (22.5, 0.57)):
        ax2.text(x, yv + 0.008, "d=%.2f" % yv, ha="center", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(0, 25)
    ax2.set_ylim(0.37, 0.63)
    ax2.set_ylabel("占空比 d")
    ax2.grid(True, ls="--")

    t = np.linspace(0, 25, 600)
    vout = 1.2 - 0.223 * np.exp(-t / 28.0)
    ax3.plot(t, vout, color=SECONDARY, lw=1.8, label="$V_{out}$ 抬升")
    ax3.axhline(1.2, color=GREY, ls="--", lw=1.0)
    ax3.text(24.8, 1.205, "$V_{ref}$=1.2 V", ha="right", fontsize=8.5, color="#555555")
    for ts, vs, lab, off in (
        (3.2, 1.001, "1.00 V", (8, 10)),
        (13.2, 1.061, "1.06 V", (8, 10)),
        (23.2, 1.103, "继续抬升", (-12, -20)),
    ):
        ax3.plot([ts], [vs], "o", color=SECONDARY, ms=5)
        ax3.annotate(lab, xy=(ts, vs), xytext=off, textcoords="offset points", fontsize=8.5, color=SECONDARY)
        ax3.axvline(ts, color=ORANGE, ls=":", lw=0.8, alpha=0.7)
    ax3.set_xlim(0, 25)
    ax3.set_ylim(0.96, 1.25)
    ax3.set_xlabel("时间 ($\\mu$s)")
    ax3.set_ylabel("输出电压 (V)")
    ax3.grid(True, ls="--")
    ax3.legend(loc="lower right", frameon=False, fontsize=8)
    fig.suptitle("一个采样周期内的数字控制：两拍后 d=0.57，Vout 逼近 1.2 V 但仍有静差", fontsize=10.5)
    return save(fig, "5.30", "buck-sample-timing", output_dir)


def _discretization_map(output_dir: Path | None = None) -> Path:
    """连续 G(s) 经 ZOH 离散化流程；前向/后向欧拉与双线性的稳定域对比。"""
    fig, (ax, axz) = panel_grid(2, width=5.1, height=4.2, width_ratios=[1.15, 1.0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    _box(ax, 0.2, 3.7, 1.5, 0.9, "$G(s)$", PRIMARY)
    _box(ax, 2.4, 3.55, 2.5, 1.2, "乘零阶保持\n$(1-e^{-sT})/s$", PRIMARY, 8.5)
    _box(ax, 5.7, 3.7, 1.5, 0.9, "z 变换", PRIMARY)
    _box(ax, 8.0, 3.7, 1.6, 0.9, "$G(z)$", ACCENT)
    for x0, x1 in ((1.7, 2.4), (4.9, 5.7), (7.2, 8.0)):
        ax.annotate("", xy=(x1, 4.15), xytext=(x0, 4.15),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.text(0.2, 4.95, "标准做法：ZOH 物理等价离散化（step-invariant）", fontsize=9.5, color="#333333")
    ax.text(0.2, 2.75, "工程上常用的数值替代（把 $s$ 换成含 $z$ 的近似式）", fontsize=9, color="#555555")
    _box(ax, 0.2, 1.1, 2.9, 1.15, "前向欧拉\n$s=(z-1)/T$", ORANGE, 8.5)
    _box(ax, 3.45, 1.1, 2.9, 1.15, "后向欧拉\n$s=(z-1)/(zT)$", SKY, 8.5)
    _box(ax, 6.7, 1.1, 3.0, 1.15, "双线性\n$s=\\frac{2}{T}\\frac{z-1}{z+1}$", GREEN, 8.5)
    ax.set_title("连续 $G(s)$ 怎么变成离散 $G(z)$", fontsize=10)

    th = np.linspace(0, 2 * np.pi, 400)
    axz.fill(np.cos(th) * 10, np.sin(th) * 10, color="#F2F2F2", lw=0)
    axz.fill(np.cos(th), np.sin(th), color="white", lw=0)
    axz.plot(np.cos(th), np.sin(th), color="#333333", lw=1.4)
    axz.plot(1 + np.cos(th), np.sin(th), color=ORANGE, lw=1.6, ls="--")
    axz.fill(1 + np.cos(th), np.sin(th), color=ORANGE, alpha=0.12, lw=0)
    axz.plot(0.5 + 0.5 * np.cos(th), 0.5 * np.sin(th), color=SKY, lw=1.5, ls="-.")
    axz.annotate("前向欧拉稳定域\n有部分在单位圆外", xy=(1.25, 0.35), xytext=(1.15, 1.02),
                 fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    axz.axhline(0, color=GREY, lw=0.7)
    axz.axvline(0, color=GREY, lw=0.7)
    axz.set_xlim(-1.6, 2.3)
    axz.set_ylim(-1.45, 1.45)
    axz.set_aspect("equal", adjustable="box")
    axz.set_xlabel("实轴")
    axz.set_ylabel("虚轴")
    axz.grid(True, ls=":")
    axz.set_title("映射后的稳定域（单位圆是离散稳定边界）", fontsize=10)
    handles = [
        Line2D([0], [0], color="#333333", lw=1.4, label="单位圆（稳定边界）"),
        Line2D([0], [0], color=ORANGE, lw=1.6, ls="--", label="前向欧拉 $|z-1|<1$"),
        Line2D([0], [0], color=SKY, lw=1.5, ls="-.", label="后向欧拉 $|z-0.5|<0.5$"),
        Line2D([0], [0], color=GREEN, lw=2.0, label="双线性 / ZOH：$|z|<1$"),
    ]
    axz.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.16),
               ncol=2, fontsize=7, frameon=False)
    return save(fig, "5.30", "discretization-map", output_dir)


def _s_to_z_mapping(output_dir: Path | None = None) -> Path:
    """s 平面主条带卷成 z 平面单位圆内；相邻条带混叠到同一处。"""
    fig, (axs, axz) = panel_grid(2, width=4.4, height=3.7)
    axs.add_patch(mp.Rectangle((-4.2, -1.6 * np.pi), 5.4, 3.2 * np.pi, facecolor="#F7F7F7", edgecolor="none"))
    axs.add_patch(mp.Rectangle((0, -1.6 * np.pi), 1.2, 3.2 * np.pi, facecolor="white", edgecolor="none"))
    axs.add_patch(mp.Rectangle((-4.2, -1.6 * np.pi), 4.2, 0.6 * np.pi, facecolor="#EEEEEE", edgecolor="none"))
    axs.add_patch(mp.Rectangle((-4.2, np.pi), 4.2, 0.6 * np.pi, facecolor="#EEEEEE", edgecolor="none"))
    axs.add_patch(mp.Rectangle((-4.2, -np.pi), 4.2, 2 * np.pi, facecolor="#EAF2F8", edgecolor=ORANGE, lw=1.2))
    axs.axvline(0, color="#333333", lw=1.2)
    axs.axhline(0, color=GREY, lw=0.7)
    for yv in (-np.pi, np.pi):
        axs.axhline(yv, color=ORANGE, lw=1.0, ls="--")
    for yv in (-2 * np.pi, 2 * np.pi):
        axs.axhline(yv, color=GREY, lw=0.8, ls=":")
    for xv in (-1, -2, -3):
        axs.axvline(xv, color=SKY, lw=0.8, ls=":")
    axs.text(-3.95, np.pi + 0.35, "主条带 $|\\omega T|\\leq\\pi$（唯一映射到整个 z 平面）", fontsize=8, color=ORANGE)
    axs.text(-3.95, -1.5 * np.pi, "相邻条带（与主条带混叠）", fontsize=7.6, color="#555555")
    axs.text(-3.95, -0.6, "左半平面 $\\sigma<0$", fontsize=8.5, color="#555555")
    axs.text(0.15, 0.3, "虚轴 $\\sigma=0$", fontsize=8, color="#333333")
    axs.set_xlim(-4.2, 1.2)
    axs.set_ylim(-1.6 * np.pi, 1.6 * np.pi)
    axs.set_yticks([-np.pi, 0, np.pi], ["-π", "0", "π"])
    axs.set_xlabel("$\\sigma T$")
    axs.set_ylabel("$\\omega T$")
    axs.grid(True, ls=":")
    axs.set_title("s 平面（按 sT 归一化）：宽 $2\\pi$ 的竖条", fontsize=9.5)

    th = np.linspace(0, 2 * np.pi, 400)
    axz.fill(np.cos(th) * 10, np.sin(th) * 10, color="#F2F2F2", lw=0)
    axz.fill(np.cos(th), np.sin(th), color="white", lw=0)
    axz.plot(np.cos(th), np.sin(th), color="#333333", lw=1.4)
    for r in (np.exp(-1), np.exp(-2), np.exp(-3)):
        axz.plot(r * np.cos(th), r * np.sin(th), color=SKY, lw=0.9, ls=":")
    for ang in (np.pi / 2, -np.pi / 2):
        axz.plot([0, np.cos(ang)], [0, np.sin(ang)], color=ORANGE, lw=1.0, ls="--")
    axz.axhline(0, color=GREY, lw=0.7)
    axz.axvline(0, color=GREY, lw=0.7)
    axz.text(-1.35, 1.22, "黑线：虚轴 $\\sigma=0$ 卷成单位圆", fontsize=8)
    axz.text(-1.35, -1.32, "$\\sigma<0$ 圆内稳定；$\\sigma>0$ 圆外不稳定", fontsize=8, color="#555555")
    axz.text(0.12, 0.88, "$\\omega T=\\pm\\pi/2$", fontsize=7.5, color=ORANGE)
    axz.text(1.02, -0.85, "相差 $2\\pi/T$ 的频带\n叠到同一点（混叠）", fontsize=7.6, color=SECONDARY)
    axz.set_xlim(-1.4, 2.05)
    axz.set_ylim(-1.45, 1.45)
    axz.set_aspect("equal", adjustable="box")
    axz.set_xlabel("实轴")
    axz.set_ylabel("虚轴")
    axz.grid(True, ls=":")
    axz.set_title("z 平面：竖条带卷进单位圆内", fontsize=9.5)
    fig.suptitle("$z=e^{sT}$：把 s 左半平面卷进 z 平面单位圆", fontsize=10.5)
    return save(fig, "5.30", "s-to-z-mapping", output_dir)


def _z_pole_radius_angle(output_dir: Path | None = None) -> Path:
    """z 极点半径 r 决定衰减快慢，角度 theta 决定振荡周期。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.0, 5.8))
    gs = fig.add_gridspec(3, 2, width_ratios=[1.0, 1.35], wspace=0.3, hspace=0.55)
    axz = fig.add_subplot(gs[:, 0])
    axs = [fig.add_subplot(gs[i, 1]) for i in range(3)]

    th = np.linspace(0, 2 * np.pi, 400)
    axz.fill(np.cos(th) * 10, np.sin(th) * 10, color="#F2F2F2", lw=0)
    axz.fill(np.cos(th), np.sin(th), color="white", lw=0)
    axz.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    axz.axhline(0, color=GREY, lw=0.7)
    axz.axvline(0, color=GREY, lw=0.7)
    cases = [
        ("A", 0.6, 60, PRIMARY, "A：r=0.6，θ=60°（6 拍一周期，快衰减）"),
        ("B", 0.9, 60, SECONDARY, "B：r=0.9，θ=60°（6 拍一周期，慢衰减）"),
        ("C", 0.9, 30, GREEN, "C：r=0.9，θ=30°（12 拍一周期，慢振荡）"),
    ]
    for name, r, deg, color, _ in cases:
        ang = np.deg2rad(deg)
        x, y = r * np.cos(ang), r * np.sin(ang)
        axz.plot([x, x], [y, -y], "x", color=color, ms=9, mew=2.0)
        axz.annotate(name, xy=(x, y), xytext=(x + 0.06, y + 0.08), fontsize=10, color=color)
    axz.set_xlim(-1.35, 1.35)
    axz.set_ylim(-1.35, 1.35)
    axz.set_aspect("equal", adjustable="box")
    axz.set_xlabel("实轴")
    axz.set_ylabel("虚轴")
    axz.grid(True, ls=":")
    axz.set_title("z 平面：半径 r 看衰减，角度 θ 看振荡", fontsize=9.5)
    axz.text(-1.28, -1.24, "r<1 圆内衰减；r=1 圆上等幅；r>1 圆外发散\n正实轴单调，负实轴交替", fontsize=7.6, color="#555555")

    ks = np.arange(0, 21)
    for ax, (name, r, deg, color, label) in zip(axs, cases):
        ang = np.deg2rad(deg)
        y = (r ** ks) * np.cos(ks * ang)
        ax.vlines(ks, 0, y, color=color, lw=1.0)
        ax.plot(ks, y, "o", color=color, ms=3.5)
        ax.plot(ks, r ** ks, "--", color=color, lw=0.9, alpha=0.55)
        ax.plot(ks, -(r ** ks), "--", color=color, lw=0.9, alpha=0.55)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(-0.5, 20.5)
        ax.set_ylim(-1.15, 1.15)
        ax.set_ylabel("y(k)", fontsize=8.5)
        ax.tick_params(labelsize=7.5)
        ax.grid(True, ls="--", alpha=0.5)
        ax.set_title(label, fontsize=8.5, loc="left")
    axs[-1].set_xlabel("拍数 k")
    fig.suptitle("z 域极点：半径 r 决定每拍衰减，角度 θ 决定每拍转过的相位", fontsize=10.5)
    return save(fig, "5.30", "z-pole-radius-angle", output_dir)


def _bilinear_stability(output_dir: Path | None = None) -> Path:
    """数值例：z^2-1.5z+0.6=0，z 平面 |z|=0.775<1，w 平面 Re(w)=-4<0。"""
    fig, (axz, axw) = panel_grid(2, width=4.4, height=3.7)
    th = np.linspace(0, 2 * np.pi, 400)
    axz.fill(np.cos(th) * 10, np.sin(th) * 10, color="#F2F2F2", lw=0)
    axz.fill(np.cos(th), np.sin(th), color="white", lw=0)
    axz.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    axz.axhline(0, color=GREY, lw=0.7)
    axz.axvline(0, color=GREY, lw=0.7)
    for sign in (1, -1):
        axz.plot([0.75], [sign * 0.19365], "x", color=ORANGE, ms=10, mew=2.2)
    axz.annotate("$z=0.75\\pm j0.194$\n$|z|=0.775<1$：稳定", xy=(0.75, 0.194), xytext=(-1.3, 0.95),
                 fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
                 bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
    axz.set_xlim(-1.35, 1.35)
    axz.set_ylim(-1.35, 1.35)
    axz.set_aspect("equal", adjustable="box")
    axz.set_xlabel("实轴")
    axz.set_ylabel("虚轴")
    axz.grid(True, ls=":")
    axz.set_title("z 平面：极点在单位圆内，稳定", fontsize=9.5)

    axw.add_patch(mp.Rectangle((-6.2, -3.5), 6.2, 6.9, facecolor="#EAF2F8", edgecolor="none"))
    axw.axvline(0, color="#333333", lw=1.2)
    axw.axhline(0, color=GREY, lw=0.7)
    for sign in (1, -1):
        axw.plot([-4], [sign * 2.4495], "x", color=ORANGE, ms=10, mew=2.2)
    axw.annotate("$w=-4\\pm j2.45$\nRe(w)<0：稳定", xy=(-4.05, 2.4), xytext=(-6.0, 0.9),
                 fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
                 bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
    axw.text(-6.0, -3.35, "$0.1w^2+0.8w+2.2=0$\n系数全正，劳斯第一列全正", fontsize=8.0, color="#333333",
             bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
    axw.set_xlim(-6.2, 1.0)
    axw.set_ylim(-3.5, 3.4)
    axw.set_aspect("equal", adjustable="box")
    axw.set_xlabel("实轴")
    axw.set_ylabel("虚轴")
    axw.grid(True, ls=":")
    axw.set_title("w 平面（$z=(1+w)/(1-w)$）：左半平面", fontsize=9.5)
    fig.suptitle("双线性变换判稳定：两种方法结论一致", fontsize=10.5)
    return save(fig, "5.30", "bilinear-stability", output_dir)


def _sampling_period_poles(output_dir: Path | None = None) -> Path:
    """G(s)=1/(s+1)、K=3、ZOH：z=4e^{-T}-3，T 增大从 z=1 移到圆外。"""
    fig, (axz, axk) = panel_grid(2, width=4.5, height=3.6)
    th = np.linspace(0, 2 * np.pi, 400)
    axz.fill(np.cos(th) * 10, np.sin(th) * 10, color="#F2F2F2", lw=0)
    axz.fill(np.cos(th), np.sin(th), color="white", lw=0)
    axz.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    axz.axhline(0, color=GREY, lw=0.7)
    axz.axvline(0, color=GREY, lw=0.7)
    Ts = np.linspace(0.05, 0.85, 200)
    zs = 4 * np.exp(-Ts) - 3
    axz.plot(zs, np.zeros_like(zs), color=PRIMARY, lw=1.6)
    axz.annotate("", xy=(-1.17, 0), xytext=(-0.85, 0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    pts = [(0.1, "T=0.1", (6, 14)), (0.3, "T=0.3", (6, -20)),
           (0.5, "T=0.5", (-8, 16)), (0.8, "T=0.8", (-22, 26))]
    for T, lab, off in pts:
        z = 4 * np.exp(-T) - 3
        color = ORANGE if abs(z) > 1 else PRIMARY
        axz.plot([z], [0], "o", color=color, ms=5)
        axz.annotate(lab, xy=(z, 0), xytext=off, textcoords="offset points", fontsize=8, color=color,
                     arrowprops=dict(arrowstyle="-", color=color, lw=0.6))
    axz.plot([-1], [0], "o", mfc="none", mec=ORANGE, ms=10, mew=1.5)
    axz.annotate("T=ln2$\\approx$0.693 穿出单位圆\n（T=0.7 已在圆外）", xy=(-1.02, 0), xytext=(-1.5, -0.95),
                 fontsize=7.8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
                 bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
    axz.text(-1.45, 0.95, "连续对象 $1/(s+1)$，K=3\n采样闭环 $z=4e^{-T}-3$", fontsize=7.8, color="#555555",
             bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2))
    axz.set_xlim(-1.55, 1.45)
    axz.set_ylim(-1.25, 1.25)
    axz.set_aspect("equal", adjustable="box")
    axz.set_xlabel("实轴")
    axz.set_ylabel("虚轴")
    axz.grid(True, ls=":")
    axz.set_title("T 增大：极点沿实轴向左移，穿出单位圆", fontsize=9.5)

    ks = np.arange(0, 9)
    for T, color, lab in (
        (0.3, PRIMARY, "T=0.3：交替衰减（稳定）"),
        (0.8, SECONDARY, "T=0.8：交替发散（不稳定）"),
    ):
        zp = 4 * np.exp(-T) - 3
        y = []
        yk = 0.0
        for k in range(9):
            yk = 3 * (1 - np.exp(-T)) if k == 0 else zp * yk + 3 * (1 - np.exp(-T))
            y.append(yk)
        axk.vlines(ks, 0, y, color=color, lw=1.1)
        axk.plot(ks, y, "o", color=color, ms=4, label=lab)
    axk.axhline(0.75, color=GREY, ls="--", lw=1.0)
    axk.text(8.4, 0.82, "稳态 0.75（有静差）", ha="right", fontsize=8, color="#555555")
    axk.axhline(0, color=GREY, lw=0.7)
    axk.set_xlim(-0.5, 8.5)
    axk.set_ylim(-3.2, 5.2)
    axk.set_xlabel("拍数 k")
    axk.set_ylabel("输出 y(kT)")
    axk.grid(True, ls="--")
    axk.legend(loc="lower left", frameon=False, fontsize=8)
    axk.set_title("同一对象的采样响应：周期过大时振荡发散", fontsize=9.5)
    fig.suptitle("采样周期对稳定的影响：T 增大，离散极点向单位圆外移动", fontsize=10.5)
    return save(fig, "5.30", "sampling-period-poles", output_dir)


def _pid_forms(output_dir: Path | None = None) -> Path:
    """位置式与增量式数字 PID 结构对比。"""
    nodes = [
        ("e0", "e(k)", {"fillcolor": "#F4F4F4", "color": GREY}),
        ("P0", "P: Kp e(k)", None),
        ("I0", "I: Ki sum e(j)\n积分累加（易饱和点）", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("D0", "D: Kd (e(k)-e(k-1))", None),
        ("S0", "+", {"shape": "circle", "width": "0.4", "fixedsize": "true", "fillcolor": "#FFFFFF", "color": "#333333"}),
        ("u0", "u(k)", None),
        ("plant0", "被控对象", None),
        ("note0", "积分饱和风险：\n限幅时积分仍累加\n手/自动切换需回写积分值", {"shape": "note", "fillcolor": "#FFF4E0", "color": ORANGE}),
        ("e1", "e(k)", {"fillcolor": "#F4F4F4", "color": GREY}),
        ("P1", "P: Kp * Δe(k)", None),
        ("I1", "I: Ki e(k)", None),
        ("D1", "D: Kd (Δe(k)-Δe(k-1))", None),
        ("S1", "+", {"shape": "circle", "width": "0.4", "fixedsize": "true", "fillcolor": "#FFFFFF", "color": "#333333"}),
        ("du1", "Δu(k)", None),
        ("acc1", "累加器（在执行器内）\n无需累计积分 / 无扰动切换", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("u1", "u(k)", None),
        ("plant1", "被控对象", None),
    ]
    edges = [
        ("e0", "P0"), ("e0", "I0"), ("e0", "D0"),
        ("P0", "S0"), ("I0", "S0"), ("D0", "S0"),
        ("S0", "u0"), ("u0", "plant0"),
        ("I0", "note0", "限幅后仍累加", {"style": "dashed", "color": ORANGE, "fontcolor": ORANGE, "fontsize": "10"}),
        ("e1", "P1"), ("e1", "I1"), ("e1", "D1"),
        ("P1", "S1"), ("I1", "S1"), ("D1", "S1"),
        ("S1", "du1"), ("du1", "acc1"), ("acc1", "u1"), ("u1", "plant1"),
    ]
    clusters = [
        ("pos", ["e0", "P0", "I0", "D0", "S0", "u0", "plant0", "note0"],
         "位置式 PID：直接输出控制量 u(k)"),
        ("inc", ["e1", "P1", "I1", "D1", "S1", "du1", "acc1", "u1", "plant1"],
         "增量式 PID：只输出增量 Δu(k)，累加在执行器"),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"label": "位置式与增量式数字 PID 结构对比", "labelloc": "t",
                     "fontsize": "13", "nodesep": "0.3", "ranksep": "0.45"},
        clusters=clusters,
    )
    return save_dot(src, "5.30", "pid-forms", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _loop_diagram(output_dir),
        _zoh_wave(output_dir),
        _aliasing_sampling(output_dir),
        _zoh_phase_lag(output_dir),
        _buck_sample_timing(output_dir),
        _discretization_map(output_dir),
        _s_to_z_mapping(output_dir),
        _z_pole_radius_angle(output_dir),
        _bilinear_stability(output_dir),
        _sampling_period_poles(output_dir),
        _pid_forms(output_dir),
    ]
