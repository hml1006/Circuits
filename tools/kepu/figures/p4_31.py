"""4.31 PLL 模拟前端：环路框图、环路滤波器 Bode、PFD/电荷泵时序。"""

from pathlib import Path

import numpy as np

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_dot,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["4.31"]

DOT = r"""
digraph pll {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.45;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.16,0.08"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  ref  [label="参考时钟\nf_ref"];
  pfd  [label="鉴频鉴相器\nPFD"];
  cp   [label="电荷泵\nCP"];
  lf   [label="环路滤波器\nLF"];
  vco  [label="压控振荡器\nVCO"];
  div  [label="÷N 分频器"];
  out  [label="输出时钟\nf_out = N·f_ref"];

  ref -> pfd;
  pfd -> cp [label="UP / DN"];
  cp -> lf [label="I_CP"];
  lf -> vco [label="V_tune"];
  vco -> out;
  vco -> div [label="f_out"];
  div -> pfd [label="反馈"];
}
"""


def _loop_filter_bode(output_dir: Path | None) -> Path:
    """二阶 PPI 环路滤波器的阻抗幅频与相频。"""
    plt = setup_matplotlib()

    r1 = 1.4e3
    c1 = 1.2e-9
    c2 = 120e-12
    freq = np.logspace(3, 7.5, 900)
    s = 1j * 2 * np.pi * freq
    z_lf = (1 + s * r1 * c1) / (s * (c1 + c2) + s**2 * r1 * c1 * c2)

    fz = 1 / (2 * np.pi * r1 * c1)
    fp1 = 1 / (2 * np.pi * r1 * (c1 * c2 / (c1 + c2)))

    fig, (ax_mag, ax_ph) = plt.subplots(
        2, 1, figsize=(6.6, 5.0), sharex=True, gridspec_kw={"hspace": 0.18}
    )

    ax_mag.semilogx(freq, 20 * np.log10(np.abs(z_lf)), color=PRIMARY)
    ax_mag.set_ylabel("阻抗幅值 (dBΩ)")
    ax_mag.set_title("二阶 PLL 环路滤波器：零点抬相位，高频极点压纹波")
    ax_ph.semilogx(freq, np.angle(z_lf, deg=True), color=SECONDARY)
    ax_ph.set_ylabel("相位 (°)")
    ax_ph.set_xlabel("频率 (Hz)")

    for ax in (ax_mag, ax_ph):
        ax.axvline(fz, color=ACCENT, linestyle="--", linewidth=1.0)
        ax.axvline(fp1, color=OKABE_ITO["reddish_purple"], linestyle="--", linewidth=1.0)
        ax.grid(True, which="both", linestyle="--")
    ax_ph.set_ylim(-100, -10)

    ax_mag.text(
        fz,
        0.93,
        f"零点 $f_z$ ≈ {fz / 1e3:.0f} kHz",
        transform=ax_mag.get_xaxis_transform(),
        color=ACCENT,
        ha="right",
        va="top",
        fontsize=10,
    )
    ax_mag.text(
        fp1,
        0.93,
        f"高频极点 $f_{{p1}}$ ≈ {fp1 / 1e6:.1f} MHz",
        transform=ax_mag.get_xaxis_transform(),
        color=OKABE_ITO["reddish_purple"],
        ha="left",
        va="top",
        fontsize=10,
    )
    return save_svg(fig, "4.31", "loop-filter-bode", output_dir)


def _pfd_charge_pump_timing(output_dir: Path | None) -> Path:
    """参考超前反馈 15 ns 时，三态 PFD 与电荷泵的理想时序。"""
    plt = setup_matplotlib()

    period = 100.0  # ns，对应 10 MHz 参考
    delay = 15.0  # ns，反馈滞后量
    t = np.linspace(0, 3 * period, 1201)

    ref = ((t % period) < period / 2).astype(float)
    fb = (((t - delay) % period) < period / 2).astype(float)
    up = ((t % period) < delay).astype(float)
    cp_current = up * 100.0  # μA

    fig, axes = plt.subplots(
        4, 1, figsize=(6.8, 5.4), sharex=True, gridspec_kw={"hspace": 0.3}
    )

    axes[0].step(t, ref, where="post", color=PRIMARY)
    axes[0].set_ylabel("参考")
    axes[1].step(t, fb, where="post", color=SECONDARY)
    axes[1].set_ylabel("反馈")

    axes[2].step(t, up, where="post", color=SECONDARY, label="UP")
    axes[2].step(t, np.zeros_like(t), where="post", color=OKABE_ITO["grey"], label="DOWN")
    axes[2].set_ylabel("UP / DN")
    axes[2].set_ylim(-0.1, 1.45)
    axes[2].legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY})
    axes[2].annotate(
        "",
        xy=(0, 1.25),
        xytext=(delay, 1.25),
        arrowprops={"arrowstyle": "<->", "color": OKABE_ITO["grey"], "lw": 1.0},
    )
    axes[2].text(
        delay / 2,
        1.3,
        f"$\\Delta t$ = {delay:.0f} ns",
        ha="center",
        va="bottom",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )

    axes[3].fill_between(t, 0, cp_current, step="post", color=OKABE_ITO["sky_blue"], alpha=0.65)
    avg = 100.0 * delay / period
    axes[3].axhline(avg, color=ACCENT, linestyle="--", linewidth=1.1, label=f"平均 {avg:.0f} μA")
    axes[3].set_ylabel("$I_{CP}$ (μA)")
    axes[3].set_ylim(0, 115)
    axes[3].legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY})

    for ax in axes:
        ax.grid(True, linestyle="--")
        ax.set_yticks([0, 1])
    axes[0].set_title("PFD / 电荷泵时序：相位差 → 脉宽 → 平均电流")
    axes[3].set_xlabel("时间 (ns)")
    axes[3].set_xlim(0, 3 * period)
    axes[-1].set_xticks([0, 100, 200, 300])

    return save_svg(fig, "4.31", "pfd-cp-timing", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.31）：公式配图、电路原理图与算例图
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyBboxPatch, Wedge

from primitives import (GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, circuit,
                        panel_grid, point, save, timing)


def _box(ax, xy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9.0, color="#111111"):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, lw=1.4))
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=color)


def _arrow(ax, p0, p1, color="#333333", lw=1.6, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                                shrinkA=2, shrinkB=2))


def _levels(t, y):
    """把 0/1 数组转成 timing() 需要的 (t0, t1, level) 区间列表。"""
    levels = []
    cur = int(y[0])
    start = float(t[0])
    for i in range(1, len(t)):
        if int(y[i]) != cur:
            levels.append((start, float(t[i]), cur))
            start = float(t[i])
            cur = int(y[i])
    levels.append((start, float(t[-1]), cur))
    return levels


def _pfd_sim(t_end, p_ref, p_fb, off_fb=0.0, delay=2.0, dt=0.25):
    """三态 PFD 的简单事件级仿真：两个上升沿分别置 UP/DOWN，同时为高后延迟 delay 复位。"""
    t = np.arange(0, t_end + dt / 2, dt)
    ref = ((t % p_ref) < p_ref / 2).astype(int)
    fb = (((t - off_fb) % p_fb) < p_fb / 2).astype(int)
    up = np.zeros_like(t)
    down = np.zeros_like(t)
    reset_at = None
    for i in range(len(t)):
        r_edge = (i == 0 and ref[0] == 1) or (i > 0 and ref[i] == 1 and ref[i - 1] == 0)
        f_edge = (i == 0 and fb[0] == 1) or (i > 0 and fb[i] == 1 and fb[i - 1] == 0)
        if reset_at is not None and t[i] >= reset_at - 1e-9:
            reset_at = None
            continue
        u = int(up[i - 1]) if i > 0 else 0
        d = int(down[i - 1]) if i > 0 else 0
        if r_edge:
            u = 1
        if f_edge:
            d = 1
        if u and d and reset_at is None:
            reset_at = t[i] + delay
        up[i] = u
        down[i] = d
    return t, ref, fb, up, down


def _pll_phase_noise_jitter(output_dir: Path | None) -> Path:
    """2.3 相位噪声谱积分成时钟抖动：曲线下面积越大，边沿越抖。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    f0, q, fc, base = 1e9, 20.0, 1e4, 1e-16
    f = np.logspace(3, 8, 900)
    L = base * (1 + f0 / (2 * q * f)) ** 2 * (1 + fc / f)
    ax1.semilogx(f, 10 * np.log10(L), color=PRIMARY, lw=2.0, label=r"$\mathcal{L}(f_m)$")
    ax1.axvspan(1e5, 1e7, color=ORANGE, alpha=0.14, lw=0)
    ax1.axvline(1e5, color=ORANGE, ls="--", lw=1.0)
    ax1.axvline(1e7, color=ORANGE, ls="--", lw=1.0)
    ax1.text(1.25e5, -60, "积分区间\n$f_{min}$ 到 $f_{max}$", fontsize=8, color="#B05A00")
    ax1.axhline(-160, color=GREY, ls=":", lw=1.0)
    ax1.text(1.2e3, -156, "噪声基底 -160 dBc/Hz", fontsize=7.8, color="#555555")
    f1 = 1e6
    L1 = 10 * np.log10(base * (1 + f0 / (2 * q * f1)) ** 2 * (1 + fc / f1))
    point(ax1, f1, L1, f"1 MHz：{L1:.0f} dBc/Hz", dx=8, dy=18, color=SECONDARY, fontsize=8.2)
    ff = np.logspace(5, 7, 4000)
    Llin = base * (1 + f0 / (2 * q * ff)) ** 2 * (1 + fc / ff)
    jitter = np.sqrt(np.trapezoid(Llin * 2 / f0 ** 2, ff))
    ax1.set_xlim(1e3, 1e8)
    ax1.set_ylim(-175, -40)
    ax1.set_xlabel("偏移频率 $f_m$ (Hz)")
    ax1.set_ylabel("相位噪声 $\\mathcal{L}$ (dBc/Hz)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.set_title("(a) 相位噪声谱：积分面积决定抖动", fontsize=9.5)

    edges = [1e5, 3e5, 1e6, 1e7]
    labels = ["100k~300k", "300k~1M", "1M~10M"]
    contrib = []
    for a, b in zip(edges[:-1], edges[1:]):
        fseg = np.logspace(np.log10(a), np.log10(b), 800)
        Lseg = base * (1 + f0 / (2 * q * fseg)) ** 2 * (1 + fc / fseg)
        contrib.append(np.trapezoid(Lseg * 2 / f0 ** 2, fseg))
    contrib = np.array(contrib)
    pct = 100 * contrib / contrib.sum()
    ax2.bar(range(3), pct, color=[SECONDARY, ORANGE, SKY], width=0.58)
    for i, p in enumerate(pct):
        ax2.text(i, p + 2, f"{p:.0f}%", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xticks(range(3), labels, fontsize=8.5)
    ax2.set_ylim(0, 125)
    ax2.set_ylabel("对总抖动的贡献 (%)")
    ax2.set_xlabel("偏移频率分段")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 低频段贡献最大", fontsize=9.5)
    ax2.text(-0.35, 108, f"总抖动约 {jitter * 1e12:.2f} ps rms（$f_0$=1 GHz）", fontsize=8.2, color="#333333")
    return save(fig, "4.31", "pll-phase-noise-jitter", output_dir)


def _pfd_logic(output_dir: Path | None) -> Path:
    """3.1 三态 PFD 的内部逻辑与频率差检测波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.0, 1.25])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    _box(ax1, (3.2, 4.6), 2.9, 1.4, "D 触发器 1\nD 接高电平，CLK = $f_{ref}$\nQ = UP",
         fc="#EAF2F8", ec=PRIMARY, fontsize=8.2)
    _box(ax1, (3.2, 1.8), 2.9, 1.4, "D 触发器 2\nD 接高电平，CLK = $f_{fb}$\nQ = DOWN",
         fc="#EAF2F8", ec=PRIMARY, fontsize=8.2)
    _box(ax1, (7.2, 3.2), 1.8, 1.1, "与门\nRESET", fc="#FFF4E0", ec=ORANGE, fontsize=8.4)
    _arrow(ax1, (4.7, 4.3), (6.25, 3.55), color=PRIMARY)
    _arrow(ax1, (4.7, 2.1), (6.25, 2.85), color=PRIMARY)
    _arrow(ax1, (7.2, 3.8), (7.2, 4.75), color=ORANGE)
    ax1.text(7.35, 4.45, "RESET\n(延迟 $\\tau_d$)", fontsize=7.6, color=ORANGE, va="center")
    ax1.text(5.0, 5.65, "UP 与 DOWN 同时为高 → 延迟 $\\tau_d$ 后一起清零",
             ha="center", fontsize=7.8, color="#555555")
    _arrow(ax1, (0.3, 4.6), (1.75, 4.6), color="#333333")
    ax1.text(0.2, 4.95, "$f_{ref}$", fontsize=9)
    _arrow(ax1, (0.3, 1.8), (1.75, 1.8), color="#333333")
    ax1.text(0.2, 2.15, "$f_{fb}$", fontsize=9)
    _arrow(ax1, (4.65, 4.6), (5.7, 4.6), color=PRIMARY)
    ax1.text(5.75, 4.75, "UP", fontsize=8.5, color=PRIMARY)
    _arrow(ax1, (4.65, 1.8), (5.7, 1.8), color=PRIMARY)
    ax1.text(5.75, 1.95, "DOWN", fontsize=8.5, color=PRIMARY)
    ax1.text(5.0, 0.45, "两路都被置 1 后一起清零，脉冲宽度 = 相位差",
             ha="center", fontsize=7.8, color="#555555")
    ax1.set_title("(a) 两个 D 触发器 + 一个与门", fontsize=9.5)

    t, ref, fb, up, down = _pfd_sim(460, 100, 125, off_fb=40, delay=2.0)
    timing(ax2, [
        {"name": "f_ref", "kind": "levels", "levels": _levels(t, ref), "color": PRIMARY},
        {"name": "f_fb", "kind": "levels", "levels": _levels(t, fb), "color": SECONDARY},
        {"name": "UP", "kind": "levels", "levels": _levels(t, up), "color": PRIMARY},
        {"name": "DOWN", "kind": "levels", "levels": _levels(t, down), "color": ORANGE},
    ], t_max=460, lane_h=1.0)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_title("(b) $f_{ref}$ 快于 $f_{fb}$：UP 更宽，推高 VCO", fontsize=9.5)
    return save(fig, "4.31", "pfd-logic", output_dir)


def _pfd_dead_zone(output_dir: Path | None) -> Path:
    """3.3 死区：小相位差时 PFD-CP 增益趋零，曲线在原点附近变平。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    deg = np.linspace(-30, 30, 601)
    ideal = 100 * deg / 360
    dz = 2.0
    real = np.where(np.abs(deg) <= dz, 0.0, 100 * (deg - np.sign(deg) * dz) / 360)
    ax1.plot(deg, ideal, "--", color=GREY, lw=1.5, label="理想：$I_{cp}\\Delta\\phi/(2\\pi)$")
    ax1.plot(deg, real, color=PRIMARY, lw=2.0, label="有死区")
    ax1.axvspan(-dz, dz, color=SECONDARY, alpha=0.18, lw=0)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.annotate("死区约 2°\n小误差时不开门", xy=(0, 0), xytext=(-27, 4.5), fontsize=8.3,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-30, 30)
    ax1.set_ylim(-10, 10)
    ax1.set_xlabel("相位差 $\\Delta\\phi$ (°)")
    ax1.set_ylabel("平均电流 $I_{CP,avg}$ (μA)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=7.8)
    ax1.set_title("(a) 死区让原点附近增益趋零", fontsize=9.5)

    t = np.arange(0, 200.5, 0.1)
    ref = ((t % 100) < 50).astype(int)
    fb = (((t - 0.5) % 100) < 50).astype(int)
    up = (((t % 100) >= 0) & ((t % 100) < 0.5)).astype(float)
    gate = 1 - np.exp(-((t % 100) / 1.2))
    cp = np.where((t % 100) < 1.6, 0.35 * np.where((t % 100) < 0.5, 1.0,
                                                   np.exp(-((t % 100) - 0.5) / 0.6)), 0.0)
    timing(ax2, [
        {"name": "f_ref", "kind": "levels", "levels": _levels(t, ref), "color": PRIMARY},
        {"name": "f_fb", "kind": "levels", "levels": _levels(t, fb), "color": SECONDARY},
        {"name": "UP", "kind": "levels", "levels": _levels(t, (up > 0).astype(int)), "color": PRIMARY},
        {"name": "CP 电流", "kind": "analog", "fn": lambda tt: np.interp(tt, t, cp),
         "ylim": (0, 1.0), "color": ORANGE},
    ], t_max=200, lane_h=1.0)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_title("(b) UP 仅 0.5 ns，窄于电荷泵开启时间：增益塌陷", fontsize=9.5)
    return save(fig, "4.31", "pfd-dead-zone", output_dir)


def _pfd_reset_delay(output_dir: Path | None) -> Path:
    """3.4 复位延迟：UP/DOWN 同高期间若电流失配，产生净电荷纹波。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.3)
    t, ref, fb, up, down = _pfd_sim(320, 100, 100, off_fb=15, delay=4.0)
    i_up, i_down = 100.0, 98.0
    i_net = i_up * up - i_down * down
    timing(ax, [
        {"name": "f_ref", "kind": "levels", "levels": _levels(t, ref), "color": PRIMARY},
        {"name": "f_fb", "kind": "levels", "levels": _levels(t, fb), "color": SECONDARY},
        {"name": "UP", "kind": "levels", "levels": _levels(t, up), "color": PRIMARY},
        {"name": "DOWN", "kind": "levels", "levels": _levels(t, down), "color": ORANGE},
        {"name": "$I_{net}$", "kind": "analog", "fn": lambda tt: np.interp(tt, t, i_net),
         "ylim": (-5, 105), "color": GREEN},
    ], t_max=320, lane_h=1.0, marks=[(19, "复位清零")])
    for k in range(3):
        ax.axvspan(15 + 100 * k, 19 + 100 * k, color=ORANGE, alpha=0.12, lw=0)
    ax.set_xlabel("时间 (ns)")
    ax.set_title("复位延迟：阴影 $\\tau_{reset}$ 内 UP/DOWN 同高，$I_{UP}$=100 μA、$I_{DOWN}$=98 μA\n"
                 "→ 每周期净电流 +2 μA 的电荷纹波", fontsize=9.5)
    return save(fig, "4.31", "pfd-reset-delay", output_dir)


def _pfd_up_width_example(output_dir: Path | None) -> Path:
    """算一遍：10 MHz 参考、UP 脉宽 5 ns → 相位差 18°。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    t = np.arange(0, 200.5, 0.25)
    ref = ((t % 100) < 50).astype(int)
    fb = (((t - 5) % 100) < 50).astype(int)
    up = ((t % 100) < 5).astype(int)
    down = np.zeros_like(up)
    timing(ax1, [
        {"name": "f_ref", "kind": "levels", "levels": _levels(t, ref), "color": PRIMARY},
        {"name": "f_fb", "kind": "levels", "levels": _levels(t, fb), "color": SECONDARY},
        {"name": "UP", "kind": "levels", "levels": _levels(t, up), "color": PRIMARY},
        {"name": "DOWN", "kind": "levels", "levels": _levels(t, down), "color": GREY},
    ], t_max=200, lane_h=1.0, marks=[(5, "5 ns = 18°")], phases=[(0, 5, "UP 脉宽")])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("(a) 10 MHz 参考：周期 100 ns，UP 宽 5 ns", fontsize=9.5)

    ax2.set_xlim(-1.35, 1.35)
    ax2.set_ylim(-1.35, 1.35)
    ax2.set_aspect("equal")
    ax2.add_patch(Wedge((0, 0), 1.0, 90 - 18, 90, facecolor=ORANGE, alpha=0.55, edgecolor=ORANGE, lw=1.2))
    ax2.add_patch(Wedge((0, 0), 1.0, 0, 360, facecolor="none", edgecolor="#333333", lw=1.4))
    ax2.plot([0, 0], [0, 1.0], color="#333333", lw=1.0)
    ax2.plot([0, np.cos(np.deg2rad(72))], [0, np.sin(np.deg2rad(72))], color="#333333", lw=1.0)
    ax2.text(0.28, 0.82, "18°", fontsize=11, color="#B05A00")
    ax2.text(0, -1.28, "一整圈 100 ns = 360°；5 ns 占 1/20 圈",
             ha="center", fontsize=8.2, color="#333333")
    ax2.text(0, 1.22, "$\\Delta\\phi=2\\pi\\times 5/100=0.314$ rad", ha="center", fontsize=9)
    ax2.axis("off")
    ax2.set_title("(b) 脉宽占一整圈的比例就是相位差", fontsize=9.5)
    return save(fig, "4.31", "pfd-up-width-example", output_dir)


def _cp_schematic(output_dir: Path | None) -> Path:
    """4.1 电荷泵原理图：UP/DOWN 开关把脉宽变成充放电电流。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=8.6, height=4.9)

    def build(d):
        d += elm.Line().at((0.4, 5.2)).to((4.2, 5.2))
        d += elm.Label().at((0.55, 5.55)).label("$V_{DD}$", fontsize=10)
        d += elm.SourceI().at((2.2, 5.2)).down().to((2.2, 4.0))
        d += elm.Label().at((3.0, 4.65)).label("$I_{UP}$", fontsize=9)
        d += elm.Switch().at((2.2, 4.0)).down().to((2.2, 2.8))
        d += elm.Label().at((2.6, 3.45)).label("UP", fontsize=9)
        d += elm.Line().at((2.2, 2.8)).down().to((2.2, 1.9))
        d += elm.Dot().at((2.2, 1.9))
        d += elm.Label().at((1.25, 2.2)).label("$V_{ctrl}$", fontsize=10)
        d += elm.Switch().at((2.2, 1.9)).down().to((2.2, 0.7))
        d += elm.Label().at((2.6, 1.35)).label("DOWN", fontsize=9)
        d += elm.SourceI().at((2.2, 0.7)).down().to((2.2, -0.4))
        d += elm.Label().at((3.0, 0.15)).label("$I_{DOWN}$", fontsize=9)
        d += elm.Ground().at((2.2, -0.4))
        d += elm.Line().at((2.2, 1.9)).right().to((4.4, 1.9))
        d += elm.Dot().at((4.4, 1.9))
        d += elm.RBox().at((4.4, 1.9)).down().to((4.4, 0.3))
        d += elm.Label().at((4.85, 1.1)).label("$Z_{LF}$", fontsize=9.5)
        d += elm.Ground().at((4.4, 0.3))
        d += elm.Label().at((6.4, 4.75)).label(
            "充电：UP 闭合，$I_{UP}$ 注入 $V_{ctrl}$\n放电：DOWN 闭合，$I_{DOWN}$ 抽走电荷",
            fontsize=8.4, color="#333333")
        d += elm.Label().at((6.4, 3.15)).label(
            "平均电流 $I_{CP,avg}=I_{cp}\\cdot\\Delta t/T_{ref}$\n$=I_{cp}\\cdot\\Delta\\phi/(2\\pi)$",
            fontsize=9.0, color=PRIMARY)
        d += elm.Label().at((6.4, 1.55)).label(
            "Cascode：串在电流源处提高 $r_o$\nDummy 管：开关旁 W/2、栅接反相时钟",
            fontsize=8.2, color="#555555")

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-0.2, 9.4)
    ax.set_ylim(-0.8, 5.9)
    ax.set_title("电荷泵：UP/DOWN 把脉宽折算成平均电流，再送进环路滤波器", fontsize=10)
    return save(fig, "4.31", "cp-schematic", output_dir)


def _cp_mismatch_spur(output_dir: Path | None) -> Path:
    """4.2 电流失配 → 稳态相位误差 → V_ctrl 纹波 → 输出参考杂散。"""
    fig, axes = panel_grid(3, width=3.35, height=3.3)
    ax = axes[0]
    ax.bar([0, 1], [101, 100], color=[PRIMARY, SECONDARY], width=0.55)
    ax.set_xticks([0, 1], ["$I_{UP}$", "$I_{DOWN}$"])
    ax.set_ylim(0, 115)
    ax.set_ylabel("电流 (μA)")
    ax.text(0.5, 108, "$\\Delta I$ = 1 μA", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(0, 50, "1%", ha="center", fontsize=8.5, color="white")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("(a) 电流失配", fontsize=9.5)

    ax = axes[1]
    t = np.linspace(0, 400, 1200)
    ripple = 1.65 * (1 - np.abs(((t % 100) / 50) - 1))  # 0~3.3 μV 三角波
    ax.plot(t, ripple, color=PRIMARY, lw=1.6)
    ax.set_xlim(0, 400)
    ax.set_ylim(0, 4.2)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("$V_{ctrl}$ 纹波 (μV)")
    ax.grid(True, ls="--")
    ax.text(200, 3.65, "$\\Delta\\phi_{ss}=2\\pi\\Delta I/I_{cp}$ = 3.6°", ha="center",
            fontsize=8.0, color=SECONDARY)
    ax.text(200, 2.65, "$\\Delta V\\approx\\Delta I\\cdot\\tau_{reset}/C_1$ = 3.3 μV", ha="center",
            fontsize=7.8, color="#555555")
    ax.set_title("(b) $V_{ctrl}$ 周期纹波", fontsize=9.5)

    ax = axes[2]
    freq = np.linspace(-20, 20, 2001)
    spec = np.full_like(freq, -120.0)
    spec += 60 * np.exp(-(freq / 0.25) ** 2)       # 载波
    spec += 60 * np.exp(-((np.abs(freq) - 10) / 0.22) ** 2)  # ±f_ref 杂散
    ax.plot(freq, spec, color=PRIMARY, lw=1.2)
    ax.axhline(-60, color=GREY, ls=":", lw=0.9)
    ax.text(1.5, -40, "载波", ha="left", fontsize=8, color=PRIMARY)
    ax.text(-19, -52, "±10 MHz 杂散 -60 dBc", ha="left", fontsize=7.8, color=SECONDARY)
    ax.set_xlim(-20, 20)
    ax.set_ylim(-130, 0)
    ax.set_xlabel("偏离载波 (MHz)")
    ax.set_ylabel("功率 (dBc)")
    ax.grid(True, ls="--")
    ax.set_title("(c) 输出参考杂散", fontsize=9.5)
    return save(fig, "4.31", "cp-mismatch-spur", output_dir)


def _cp_cascode_dummy(output_dir: Path | None) -> Path:
    """4.3 电荷泵设计技术：Dummy 管抵消注入 + Cascode 提高输出阻抗。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7, width_ratios=[1.25, 1.0])

    def build(d):
        d += elm.Line().at((0.2, 4.8)).to((6.0, 4.8))
        d += elm.Label().at((0.35, 5.12)).label("$V_{DD}$", fontsize=9.5)
        d += elm.SourceI().at((1.0, 4.8)).down().to((1.0, 3.6))
        d += elm.Label().at((0.45, 4.1)).label("Cascode\n电流源", fontsize=7.6)
        m1 = d.add(elm.NFet().at((1.0, 3.6)).anchor("drain"))
        d += elm.Label().at((0.45, 2.6)).label("M1\nW×L", fontsize=7.8)
        d += elm.Label().at((2.55, 2.95)).label("栅=$\\phi$", fontsize=7.8, color=PRIMARY)
        d += elm.Line().at(m1.absanchors["source"]).down().to((1.0, 1.2))
        d += elm.Dot().at((1.0, 1.2))
        d += elm.Line().at((1.0, 1.2)).right().to((5.4, 1.2))
        d += elm.Label().at((2.1, 1.5)).label("$V_{ctrl}$", fontsize=8.5)
        m2 = d.add(elm.NFet().at((5.4, 3.6)).reverse().anchor("drain"))
        d += elm.Label().at((5.95, 2.6)).label("M2\nW/2×L", fontsize=7.8)
        d += elm.Label().at((3.75, 2.95)).label("栅=$\\bar{\\phi}$", fontsize=7.8, color=SECONDARY)
        d += elm.Line().at((5.4, 3.6)).right().to((6.2, 3.6))
        d += elm.Line().at((6.2, 3.6)).down().to((6.2, 1.2))
        d += elm.Line().at((6.2, 1.2)).left().to((5.4, 1.2))
        d += elm.Dot().at((5.4, 1.2))
        d += elm.Label().at((3.2, 0.55)).label("Dummy 漏源短接到 $V_{ctrl}$，抵消一半注入电荷",
                                              fontsize=7.8, color="#333333")

    circuit(ax1, build, fontsize=8)
    ax1.set_xlim(0, 6.6)
    ax1.set_ylim(0.2, 5.5)
    ax1.set_title("(a) 主开关 + 半尺寸 Dummy 管", fontsize=9.5)

    labels = ["简单电流镜\n$r_o$", "Cascode\n$g_mr_o^2$", "增益自举\n$g_m^2r_o^3$"]
    vals = [1e5, 5e6, 2.5e8]
    colors = [GREY, PRIMARY, GREEN]
    ax2.bar(range(3), vals, color=colors, width=0.55)
    ax2.set_yscale("log")
    ax2.set_xticks(range(3), labels, fontsize=7.8)
    ax2.set_ylim(5e4, 1e9)
    ax2.set_ylabel("输出阻抗 (Ω，对数刻度)")
    ax2.grid(True, which="both", axis="y", ls="--")
    ax2.text(1, 8e6, "×50", ha="center", fontsize=8, color=PRIMARY)
    ax2.text(2, 4e8, "×50", ha="center", fontsize=8, color=GREEN)
    ax2.set_title("(b) 提高输出阻抗的三档结构", fontsize=9.5)
    return save(fig, "4.31", "cp-cascode-dummy", output_dir)


def _ppi_schematic(output_dir: Path | None) -> Path:
    """5.2 无源比例积分滤波器（PPI）：R1-C1 支路造零点，C2 短路高频纹波。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=7.8, height=4.2)

    def build(d):
        d += elm.SourceI().at((0.0, 2.4)).right().to((1.2, 2.4)).label("$I_{cp}$", loc="top")
        d += elm.Line().at((1.2, 2.4)).right().to((2.0, 2.4))
        d += elm.Dot().at((2.0, 2.4))
        d += elm.Label().at((2.0, 2.75)).label("$V_{ctrl}$", fontsize=10)
        d += elm.Resistor().at((2.0, 2.4)).down().to((2.0, 1.6))
        d += elm.Label().at((1.55, 2.0)).label("$R_1$", fontsize=9.5)
        d += elm.Capacitor().at((2.0, 1.6)).down().to((2.0, 0.7))
        d += elm.Label().at((1.55, 1.15)).label("$C_1$", fontsize=9.5)
        d += elm.Ground().at((2.0, 0.7))
        d += elm.Line().at((2.0, 2.4)).right().to((3.8, 2.4))
        d += elm.Dot().at((3.8, 2.4))
        d += elm.Capacitor().at((3.8, 2.4)).down().to((3.8, 0.7))
        d += elm.Label().at((4.2, 1.55)).label("$C_2$", fontsize=9.5)
        d += elm.Ground().at((3.8, 0.7))
        d += elm.Label().at((6.2, 2.65)).label("$Z_{PPI}(s)=\\dfrac{1+sR_1C_1}{s(C_1+C_2)+s^2R_1C_1C_2}$",
                                               fontsize=9.5, color=PRIMARY)
        d += elm.Label().at((6.2, 1.55)).label(
            "零点 $f_z=1/(2\\pi R_1C_1)$：扶正相位\n"
            "高频极点 $f_{p1}=1/(2\\pi R_1(C_1\\|C_2))$：压纹波",
            fontsize=8.4, color="#333333")

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-0.2, 8.8)
    ax.set_ylim(0.3, 3.6)
    ax.set_title("PPI 环路滤波器：电流脉冲先积分成电压，再由电阻造零点", fontsize=10)
    return save(fig, "4.31", "ppi-schematic", output_dir)


def _api_schematic(output_dir: Path | None) -> Path:
    """5.3 有源比例积分滤波器（API）：运放把直流增益抬高，消除稳态相位误差。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=9.4, height=4.5)

    def build(d):
        op = d.add(elm.Opamp().at((2.3, 2.1)))
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        out = op.absanchors["out"]
        d += elm.SourceI().at((0.1, in1[1])).right().to((1.6, in1[1]))
        d += elm.Label().at((0.8, in1[1] + 0.6)).label("$I_{cp}$", fontsize=9)
        d += elm.Dot().at((1.6, in1[1]))
        d += elm.Line().at((1.6, in1[1])).right().to(in1)
        d += elm.Line().at((1.6, in1[1])).up().to((1.6, 5.0))
        d += elm.Line().at(in2).left().to((1.2, in2[1]))
        d += elm.Line().at((1.2, in2[1])).down().to((1.2, 0.8))
        d += elm.Ground().at((1.2, 0.8))
        d += elm.Line().at(out).right().to((5.4, out[1]))
        d += elm.Dot().at((5.4, out[1]))
        d += elm.Label().at((5.55, out[1] + 0.25)).label("$V_{ctrl}$", fontsize=10)
        d += elm.Line().at((5.4, out[1])).up().to((5.4, 5.0))
        d += elm.Line().at((1.6, 5.0)).right().to((2.4, 5.0))
        d += elm.Resistor().at((2.4, 5.0)).right().to((3.3, 5.0)).label("$R_1$", loc="top")
        d += elm.Capacitor().at((3.3, 5.0)).right().to((4.2, 5.0)).label("$C_1$", loc="top")
        d += elm.Line().at((4.2, 5.0)).right().to((5.4, 5.0))
        d += elm.Dot().at((1.6, 4.0))
        d += elm.Dot().at((5.4, 4.0))
        d += elm.Capacitor().at((1.6, 4.0)).right().to((5.4, 4.0)).label("$C_2$", loc="top")
        d += elm.Label().at((8.8, 4.65)).label(
            "$Z_{API}(s)\\approx -\\dfrac{1+sR_1C_1}{s(C_1+C_2)}$",
            fontsize=9.2, color=PRIMARY)
        d += elm.Label().at((8.8, 3.35)).label(
            "运放增益越大，直流增益越高\n稳态相位误差越小",
            fontsize=8.4, color="#333333")

    circuit(ax, build, fontsize=9)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0.4, 5.8)
    ax.set_title("API 环路滤波器：反馈网络换成运放，把积分器变成高增益", fontsize=10)
    return save(fig, "4.31", "api-schematic", output_dir)


def _second_order_step(t, zeta):
    if abs(zeta - 1.0) < 1e-6:
        return 1 - (1 + t) * np.exp(-t)
    if zeta < 1:
        wd = np.sqrt(1 - zeta ** 2)
        return 1 - np.exp(-zeta * t) / wd * np.sin(wd * t + np.arccos(zeta))
    s = np.sqrt(zeta ** 2 - 1)
    r1 = -zeta + s
    r2 = -zeta - s
    return 1 - (r1 * np.exp(r2 * t) - r2 * np.exp(r1 * t)) / (r1 - r2)


def _pll_loop_damping(output_dir: Path | None) -> Path:
    """5.4 阻尼因子：四条阶跃响应 + 阻尼与相位裕度的对应。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    t = np.linspace(0, 12, 600)
    cases = [(0.5, SECONDARY, "ζ=0.5（振荡，不推荐）"),
             (0.707, PRIMARY, "ζ=0.707（推荐）"),
             (1.0, GREEN, "ζ=1.0（过阻尼）"),
             (1.5, SKY, "ζ=1.5（强过阻尼）")]
    for z, c, lab in cases:
        ax1.plot(t, _second_order_step(t, z), color=c, lw=1.9, label=lab)
    ax1.axhline(1, color=GREY, ls="--", lw=0.9)
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0, 1.28)
    ax1.set_xlabel("归一化时间 $\\omega_n t$")
    ax1.set_ylabel("归一化输出")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=7.4)
    ax1.set_title("(a) 四种阻尼的阶跃响应", fontsize=9.5)

    z = np.linspace(0.2, 2.0, 500)
    pm = np.degrees(np.arctan2(2 * z, np.sqrt(np.sqrt(1 + 4 * z ** 4) - 2 * z ** 2)))
    ax2.plot(z, pm, color=PRIMARY, lw=2.0)
    ax2.axhline(60, color=GREY, ls="--", lw=1.0)
    ax2.text(0.28, 65, "推荐 PM 60°~75°", fontsize=7.8, color="#555555")
    for zz, lab, c, off in ((0.5, "52°", SECONDARY, (-16, 10)),
                            (0.707, "65°", PRIMARY, (6, 8)),
                            (1.0, "76°", GREEN, (6, -14)),
                            (1.5, "84°", SKY, (-18, -18))):
        p = np.degrees(np.arctan2(2 * zz, np.sqrt(np.sqrt(1 + 4 * zz ** 4) - 2 * zz ** 2)))
        ax2.plot([zz], [p], "o", color=c, ms=5)
        ax2.annotate(f"ζ={zz}\n{p:.0f}°", xy=(zz, p), xytext=off, textcoords="offset points",
                     fontsize=7.4, color=c)
    ax2.set_xlim(0.2, 2.0)
    ax2.set_ylim(0, 95)
    ax2.set_xlabel("阻尼因子 ζ")
    ax2.set_ylabel("相位裕度 PM (°)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) ζ 越大，相位裕度越高", fontsize=9.5)
    return save(fig, "4.31", "pll-loop-damping", output_dir)


def _lf_design_flow(output_dir: Path | None) -> Path:
    """5.5 滤波器元件值设计流程：从规格到 C1、R1、C2 并验证零点。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.2)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    _box(ax, (2.1, 5.6), 3.4, 1.7,
         "输入规格\n$f_{ref}$=10 MHz，N=100\n$I_{cp}$=100 μA，$\\zeta$=0.707\n$K_{VCO}$=$2\\pi\\times$500 MHz/V\n$\\omega_c$=$2\\pi\\times$100 kHz",
         fc="#EAF2F8", ec=PRIMARY, fontsize=7.4)
    _box(ax, (6.4, 5.6), 3.0, 1.3,
         "$\\omega_n=\\omega_c/1.55$\n$=2\\pi\\times$64.5 kHz", fc="#FFFFFF", ec=PRIMARY, fontsize=8.0)
    _box(ax, (10.6, 5.6), 3.1, 1.3,
         "$C_1=\\dfrac{K_{PD}K_{CP}K_{VCO}}{N\\omega_n^2}$\n$\\approx$ 3.0 nF",
         fc="#E8F5EE", ec=GREEN, fontsize=8.0)
    _arrow(ax, (3.85, 5.6), (4.85, 5.6), color=PRIMARY)
    _arrow(ax, (7.95, 5.6), (9.0, 5.6), color=PRIMARY)
    _arrow(ax, (10.6, 4.9), (10.6, 3.7), color=GREEN, lw=1.8)
    _box(ax, (10.6, 3.0), 3.1, 1.3,
         "$R_1=\\dfrac{2\\zeta}{\\omega_n C_1}$\n$\\approx$ 1.15 kΩ", fc="#FFFFFF", ec=GREEN, fontsize=8.0)
    _box(ax, (6.4, 3.0), 3.0, 1.3,
         "$C_2=C_1/10$\n$\\approx$ 0.3 nF", fc="#FFFFFF", ec=GREEN, fontsize=8.0)
    _box(ax, (2.1, 3.0), 3.4, 1.3,
         "验证 $f_z=\\dfrac{1}{2\\pi R_1C_1}$\n$\\approx$ 46 kHz，与近似式一致",
         fc="#FFF4E0", ec=ORANGE, fontsize=7.8)
    _arrow(ax, (9.0, 3.0), (7.95, 3.0), color=GREEN)
    _arrow(ax, (4.85, 3.0), (3.85, 3.0), color=GREEN)
    ax.text(6.6, 1.15, "注意：验证零点时要用 $\\omega_n=\\omega_c/1.55$；漏掉 1.55 会把 $f_z$ 高估约 55%",
            ha="center", fontsize=8.4, color="#555555")
    ax.set_title("PPI 元件值设计：先定自然频率，再算电容、电阻，最后核对零点", fontsize=10)
    return save(fig, "4.31", "lf-design-flow", output_dir)


def _lf_reverse_example(output_dir: Path | None) -> Path:
    """算一遍：由 C1=1.2 nF、R1=1.4 kΩ 反算 ω_n、ζ、ω_c 与锁定时间。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    icp, kvco, n, c1, r1 = 100e-6, 2 * np.pi * 200e6, 25, 1.2e-9, 1.4e3
    k_pd = 1 / (2 * np.pi)
    wn = np.sqrt(k_pd * icp * kvco / (n * c1))
    zeta = wn * r1 * c1 / 2
    k = k_pd * icp * kvco / n
    f = np.logspace(3, 7, 800)
    s = 1j * 2 * np.pi * f
    z_lf = (1 + s * r1 * c1) / (s * c1)
    g = k / s * z_lf
    ax1.semilogx(f, 20 * np.log10(np.abs(g)), color=PRIMARY, lw=1.9, label="$|G(j\\omega)|$")
    ax1.axhline(0, color=GREY, ls="--", lw=0.9)
    idx = np.argmin(np.abs(np.abs(g) - 1))
    fc = f[idx]
    pm = 180 + np.angle(g[idx], deg=True)
    ax1.plot([fc], [0], "o", color=SECONDARY, ms=6)
    ax1.annotate(f"$\\omega_c$ 约 {fc / 1e3:.0f} kHz\n近似 1.55$\\omega_n$={1.55 * wn / 2 / np.pi / 1e3:.0f} kHz",
                 xy=(fc, 0), xytext=(1.5e5, 28), fontsize=7.6,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.axvline(25e6 / 10, color=ORANGE, ls=":", lw=1.0)
    ax1.text(2.6e6, 35, "$f_{ref}/10$", fontsize=7.8, color=ORANGE)
    ax1.set_xlim(1e3, 1e7)
    ax1.set_ylim(-30, 55)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("开环增益 (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.set_title(f"(a) 开环 Bode：PM 约 {pm:.0f}°", fontsize=9.5)

    t = np.linspace(0, 12, 600)
    y = _second_order_step(zeta * wn * 1e-6 * t, zeta)
    ax2.plot(t, y, color=PRIMARY, lw=2.0)
    ax2.axhspan(0.98, 1.02, color=GREEN, alpha=0.15, lw=0)
    ax2.axhline(1, color=GREY, ls="--", lw=0.9)
    t_lock = 4 / (zeta * wn) * 1e6
    ax2.axvline(t_lock, color=ORANGE, ls="--", lw=1.1)
    ax2.text(t_lock + 0.2, 0.25, f"$4/(\\zeta\\omega_n)$\n约 {t_lock:.1f} μs",
             fontsize=7.8, color=ORANGE)
    ax2.text(0.2, 1.09, f"ζ = {zeta:.2f}，过冲约 5%", fontsize=8.2, color=PRIMARY)
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 1.2)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("归一化输出")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 阶跃响应：约 7 μs 锁定", fontsize=9.5)
    return save(fig, "4.31", "lf-reverse-example", output_dir)


def _lc_vco_schematic(output_dir: Path | None) -> Path:
    """6.2 LC-VCO：LC 谐振腔 + 交叉耦合 NMOS 负阻 + 尾电流。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=10.4, height=5.2)

    def build(d):
        d += elm.Line().at((0.2, 5.2)).to((10.8, 5.2))
        d += elm.Label().at((0.35, 5.55)).label("$V_{DD}$", fontsize=10)
        # 左支路
        d += elm.Inductor().at((2.5, 5.2)).down().to((2.5, 3.9))
        d += elm.Label().at((2.0, 4.55)).label("$L_1$", fontsize=9)
        d += elm.Dot().at((2.5, 3.9))
        d += elm.Label().at((2.95, 4.15)).label("$V_{out+}$", fontsize=9, color=PRIMARY)
        d += elm.Line().at((2.5, 3.9)).left().to((0.2, 3.9))
        d += elm.Dot().at((1.3, 3.9))
        d += elm.Dot().at((0.2, 3.9))
        d += elm.Capacitor().at((1.3, 3.9)).down().to((1.3, 2.7))
        d += elm.Label().at((1.05, 3.05)).label("$C_{fixed}$", fontsize=8)
        d += elm.Ground().at((1.3, 2.7))
        d += elm.Varactor().at((0.2, 3.9)).down().to((0.2, 2.7))
        d += elm.Label().at((0.35, 3.55)).label("$C_{var}$", fontsize=8)
        d += elm.Ground().at((0.2, 2.7))
        # 右支路
        d += elm.Inductor().at((8.5, 5.2)).down().to((8.5, 3.9))
        d += elm.Label().at((9.0, 4.55)).label("$L_2$", fontsize=9)
        d += elm.Dot().at((8.5, 3.9))
        d += elm.Label().at((8.05, 4.15)).label("$V_{out-}$", fontsize=9, color=PRIMARY)
        d += elm.Line().at((8.5, 3.9)).right().to((10.8, 3.9))
        d += elm.Dot().at((9.7, 3.9))
        d += elm.Dot().at((10.8, 3.9))
        d += elm.Capacitor().at((9.7, 3.9)).down().to((9.7, 2.7))
        d += elm.Label().at((9.4, 3.05)).label("$C_{fixed}$", fontsize=8)
        d += elm.Ground().at((9.7, 2.7))
        d += elm.Varactor().at((10.8, 3.9)).down().to((10.8, 2.7))
        d += elm.Label().at((10.65, 3.55)).label("$C_{var}$", fontsize=8)
        d += elm.Ground().at((10.8, 2.7))
        # 交叉耦合对
        m1 = d.add(elm.NFet().at((2.5, 2.5)))
        d += elm.Line().at(m1.absanchors["drain"]).up().to((2.5, 3.9))
        m2 = d.add(elm.NFet().at((8.5, 2.5)).reverse())
        d += elm.Line().at(m2.absanchors["drain"]).up().to((8.5, 3.9))
        d += elm.Line().at((2.5, 1.0)).right().to((8.5, 1.0))
        d += elm.Dot().at((5.5, 1.0))
        d += elm.SourceI().at((5.5, 1.0)).down().to((5.5, 0.0))
        d += elm.Label().at((5.9, 0.5)).label("$I_{tail}$", fontsize=9)
        d += elm.Ground().at((5.5, 0.0))
        d += elm.Label().at((1.95, 2.3)).label("M1", fontsize=8.5)
        d += elm.Label().at((9.05, 2.3)).label("M2", fontsize=8.5)
        d += elm.Label().at((4.0, 1.7)).label("M1 栅接 $V_{out-}$", fontsize=7.6, color=PRIMARY)
        d += elm.Label().at((6.0, 1.7)).label("M2 栅接 $V_{out+}$", fontsize=7.6, color=PRIMARY)
        d += elm.Label().at((5.5, 2.35)).label("交叉耦合对提供负阻", fontsize=8.0, color="#333333")
        d += elm.Label().at((5.5, 6.0)).label(
            "$R_{neg}=-2/g_m$ 抵消谐振腔损耗 $R_p$；起振条件 $g_mR_p\\geq 1$",
            fontsize=8.8, color=PRIMARY)

    circuit(ax, build, fontsize=8.5)
    ax.set_xlim(-0.6, 11.4)
    ax.set_ylim(-0.5, 6.5)
    ax.set_title("交叉耦合 LC-VCO：负阻补损耗，变容管推频率", fontsize=10)
    return save(fig, "4.31", "lc-vco-schematic", output_dir)


def _leeson_phase_noise(output_dir: Path | None) -> Path:
    """6.2.4 Leeson 公式：1/f³、1/f² 与平坦基底三段及两个拐点。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    f0, q, fc, base = 1e9, 20.0, 1e4, 1e-14
    df = np.logspace(3, 8, 900)
    L = base * (1 + f0 / (2 * q * df)) ** 2 * (1 + fc / df)
    ax.semilogx(df, 10 * np.log10(L), color=PRIMARY, lw=2.2, label="Leeson 模型")
    f_corner = f0 / (2 * q)
    ax.axvline(fc, color=ORANGE, ls="--", lw=1.1)
    ax.axvline(f_corner, color=GREEN, ls="--", lw=1.1)
    ax.text(fc * 1.15, -48, "$f_c$=10 kHz\n1/f 拐角", fontsize=8, color="#B05A00")
    ax.text(f_corner * 1.15, -105, "$f_0/(2Q_L)$=25 MHz\n1/f² 与平坦区交点", fontsize=8, color=GREEN)
    ax.text(1.5e3, -64, "1/f³ 区\n-30 dB/dec", fontsize=8.2, color=SECONDARY)
    ax.text(2.5e5, -75, "1/f² 区\n-20 dB/dec", fontsize=8.2, color=SECONDARY)
    ax.text(4.5e7, -128, "平坦基底\n-140 dBc/Hz", fontsize=8.2, color="#555555")
    point(ax, 1e6, 10 * np.log10(base * (1 + f0 / (2 * q * 1e6)) ** 2 * (1 + fc / 1e6)),
          "1 MHz：-106 dBc/Hz", dx=8, dy=14, color=SECONDARY, fontsize=8)
    ax.set_xlim(1e3, 1e8)
    ax.set_ylim(-155, -30)
    ax.set_xlabel("偏移频率 $\\Delta f$ (Hz)")
    ax.set_ylabel("相位噪声 $\\mathcal{L}$ (dBc/Hz)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("Leeson 相位噪声：Q 值越高、信号功率越大，曲线越低", fontsize=10)
    return save(fig, "4.31", "leeson-phase-noise", output_dir)


def _ring_vco(output_dir: Path | None) -> Path:
    """6.3 环形 VCO：三级差分延迟单元成环，以及与 LC-VCO 的定位对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 11.2)
    ax1.set_ylim(0, 6.0)
    ax1.axis("off")
    xs = [2.2, 5.6, 9.0]
    for i, x in enumerate(xs):
        _box(ax1, (x, 3.9), 2.4, 1.25, f"延迟级 {i + 1}\n延迟 $t_d$",
             fc="#EAF2F8", ec=PRIMARY, fontsize=8.4)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        _arrow(ax1, (x0 + 1.25, 4.15), (x1 - 1.25, 4.15), color=PRIMARY)
        _arrow(ax1, (x0 + 1.25, 3.65), (x1 - 1.25, 3.65), color=SKY, ls="--")
    ax1.plot([10.25, 10.7], [4.15, 4.15], color=PRIMARY, lw=1.4)
    ax1.plot([10.25, 10.7], [3.65, 3.65], color=SKY, lw=1.4, ls="--")
    ax1.plot([10.7, 10.7], [3.65, 4.15], color=PRIMARY, lw=1.4)
    ax1.plot([10.7, 10.7], [4.15, 1.4], color=ORANGE, lw=1.5, ls="--")
    ax1.plot([10.7, 0.7], [1.4, 1.4], color=ORANGE, lw=1.5, ls="--")
    ax1.plot([0.7, 0.7], [1.4, 3.9], color=ORANGE, lw=1.5, ls="--")
    _arrow(ax1, (0.7, 3.9), (1.0, 3.9), color=ORANGE, lw=1.5)
    ax1.text(5.4, 1.05, "输出交叉反相回接（差分）", ha="center", fontsize=8, color="#B05A00")
    ax1.text(5.6, 5.35, "$N=3$ 级，$f_{osc}=1/(2Nt_d)$", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(5.6, 0.3, "例：$t_d$=20 ps → $f_{osc}$≈8.3 GHz", ha="center", fontsize=8, color="#555555")
    ax1.set_title("(a) 三级差分环形振荡器", fontsize=9.5)

    ax2.scatter([30], [-130], s=520, color=PRIMARY, alpha=0.55, edgecolor=PRIMARY)
    ax2.scatter([125], [-100], s=150, color=ORANGE, alpha=0.75, edgecolor=ORANGE)
    ax2.annotate("LC-VCO\n噪声好、范围窄、占面积", xy=(30, -130), xytext=(45, -122),
                 fontsize=7.8, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("环形 VCO\n噪声差 10~20 dB、范围宽、面积小", xy=(125, -100), xytext=(42, -95),
                 fontsize=7.8, color="#B05A00", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 160)
    ax2.set_ylim(-140, -88)
    ax2.set_xlabel("调谐范围 (% $f_0$)")
    ax2.set_ylabel("相位噪声 @ 1 MHz (dBc/Hz)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 气泡大小表示面积", fontsize=9.5)
    return save(fig, "4.31", "ring-vco", output_dir)


def _divider_integer(output_dir: Path | None) -> Path:
    """7.1 整数分频：÷N 分频链与 N=4 的分频波形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.2, 1.0])
    ax1.set_xlim(0, 11.5)
    ax1.set_ylim(0, 6.0)
    ax1.axis("off")
    _box(ax1, (1.5, 4.7), 1.9, 0.9, "$f_{out}$", fc="#FFFFFF", ec=GREY, fontsize=8.6)
    _box(ax1, (5.2, 4.7), 2.8, 1.2, "÷N 计数器\nN 个触发器级联", fc="#EAF2F8", ec=PRIMARY, fontsize=8.2)
    _box(ax1, (9.6, 4.7), 2.2, 0.9, "$f_{fb}=f_{out}/N$", fc="#E8F5EE", ec=GREEN, fontsize=8.2)
    _arrow(ax1, (2.5, 4.7), (3.75, 4.7), color=PRIMARY)
    _arrow(ax1, (6.65, 4.7), (8.45, 4.7), color=PRIMARY)
    ax1.text(5.7, 3.55, "稳态 $f_{fb}=f_{ref}$，所以 $f_{out}=N\\cdot f_{ref}$",
             ha="center", fontsize=8.2, color=PRIMARY)
    _box(ax1, (1.5, 1.8), 1.9, 0.9, "高速输入", fc="#FFFFFF", ec=GREY, fontsize=8.4)
    _box(ax1, (4.7, 1.8), 2.8, 1.1, "÷P 预分频器\n(prescaler)", fc="#EAF2F8", ec=PRIMARY, fontsize=8.0)
    _box(ax1, (8.4, 1.8), 2.6, 1.1, "÷M 主计数器", fc="#EAF2F8", ec=PRIMARY, fontsize=8.2)
    _arrow(ax1, (2.5, 1.8), (3.25, 1.8), color=PRIMARY)
    _arrow(ax1, (6.15, 1.8), (7.05, 1.8), color=PRIMARY)
    ax1.annotate("", xy=(4.7, 2.45), xytext=(8.4, 2.45),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2,
                                 connectionstyle="arc3,rad=0.25"))
    ax1.text(6.5, 0.65, "多模分频：M 计数器回送控制，在 ÷P 与 ÷(P+1) 间切换",
             ha="center", fontsize=7.6, color="#B05A00")
    ax1.set_title("(a) 整数分频与多模分频链", fontsize=9.5)

    t = np.arange(0, 4.0, 0.01)
    clk = ((t % 1.0) < 0.5).astype(int)
    out = ((t % 4.0) < 2.0).astype(int)
    timing(ax2, [
        {"name": "输入 $f_{out}$", "kind": "levels", "levels": _levels(t, clk), "color": PRIMARY},
        {"name": "反馈 $f_{fb}$", "kind": "levels", "levels": _levels(t, out), "color": SECONDARY},
    ], t_max=4.0, lane_h=1.0)
    ax2.set_xlabel("时间（输入周期为单位）")
    ax2.set_title("(b) N=4：每 4 个输入周期出 1 个反馈周期", fontsize=9.5)
    return save(fig, "4.31", "divider-integer", output_dir)


def _fractional_divider_sd(output_dir: Path | None) -> Path:
    """7.2 小数分频：Σ-Δ 控制流在 N/N+1 间切换，把量化噪声推向高频。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)
    ax1.set_xlim(0, 12.0)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    _box(ax1, (1.6, 4.8), 2.2, 1.0, "小数输入\n$K/M$=0.25", fc="#FFFFFF", ec=GREY, fontsize=8.0)
    _box(ax1, (5.3, 4.8), 2.6, 1.0, "Σ-Δ 调制器", fc="#EAF2F8", ec=PRIMARY, fontsize=8.4)
    _box(ax1, (9.6, 4.8), 2.8, 1.0, "多模分频器\n÷N / ÷(N+1)", fc="#E8F5EE", ec=GREEN, fontsize=8.0)
    _arrow(ax1, (2.75, 4.8), (3.95, 4.8), color=PRIMARY)
    _arrow(ax1, (6.65, 4.8), (8.15, 4.8), color=PRIMARY)
    ax1.text(7.4, 5.25, "1 位控制流", ha="center", fontsize=7.8, color=PRIMARY)
    seq = [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]
    for i, bit in enumerate(seq):
        x = 1.0 + i * 0.66
        y = 2.7
        h = 0.55 if bit else 0.18
        ax1.add_patch(FancyBboxPatch((x, y), 0.56, h, boxstyle="round,pad=0.0,rounding_size=0.05",
                                     facecolor=ORANGE if bit else SKY, edgecolor="#333333", lw=0.7))
        ax1.text(x + 0.28, y - 0.22, "N+1" if bit else "N", ha="center", fontsize=6.6,
                 color="#B05A00" if bit else "#333333")
    ax1.text(6.3, 1.55, "16 拍里出现 4 次 N+1 → 平均分频比 N+0.25",
             ha="center", fontsize=8.0, color="#333333")
    ax1.text(6.3, 0.75, "$f_{out}=(N+K/M)f_{ref}$", ha="center", fontsize=8.8, color=PRIMARY)
    ax1.set_title("(a) Σ-Δ 调制器控制多模分频器", fontsize=9.5)

    f = np.logspace(-2, np.log10(0.5), 400)
    unshaped = np.ones_like(f)
    shaped = f * 10  # 1 阶整形，20 dB/dec
    lpf = 1 / np.sqrt(1 + (f / 0.03) ** 2)
    ax2.semilogx(f, 20 * np.log10(unshaped), "--", color=GREY, lw=1.4, label="未整形：量化噪声平坦")
    ax2.semilogx(f, 20 * np.log10(shaped), color=PRIMARY, lw=2.0, label="1 阶 Σ-Δ：噪声推到高频")
    ax2.semilogx(f, 20 * np.log10(lpf), color=GREEN, lw=1.6, label="环路低通")
    ax2.axvspan(1e-2, 3e-2, color=GREEN, alpha=0.12, lw=0)
    ax2.text(0.012, 18, "环路带宽内\n噪声被压低", fontsize=7.8, color=GREEN)
    from matplotlib.ticker import NullFormatter

    ax2.set_xlim(1e-2, 0.5)
    ax2.set_xticks([0.01, 0.03, 0.1, 0.3, 0.5], ["0.01", "0.03", "0.1", "0.3", "0.5"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_ylim(-55, 30)
    ax2.set_xlabel("归一化频率 $f/f_{ref}$")
    ax2.set_ylabel("量化噪声 (dB，相对值)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.2)
    ax2.set_title("(b) 噪声整形：低频干净、高频变脏", fontsize=9.5)
    return save(fig, "4.31", "fractional-divider-sd", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "4.31", "pll-loop-block", output_dir),
        _loop_filter_bode(output_dir),
        _pfd_charge_pump_timing(output_dir),
        _pll_phase_noise_jitter(output_dir),
        _pfd_logic(output_dir),
        _pfd_dead_zone(output_dir),
        _pfd_reset_delay(output_dir),
        _pfd_up_width_example(output_dir),
        _cp_schematic(output_dir),
        _cp_mismatch_spur(output_dir),
        _cp_cascode_dummy(output_dir),
        _ppi_schematic(output_dir),
        _api_schematic(output_dir),
        _pll_loop_damping(output_dir),
        _lf_design_flow(output_dir),
        _lf_reverse_example(output_dir),
        _lc_vco_schematic(output_dir),
        _leeson_phase_noise(output_dir),
        _ring_vco(output_dir),
        _divider_integer(output_dir),
        _fractional_divider_sd(output_dir),
    ]
