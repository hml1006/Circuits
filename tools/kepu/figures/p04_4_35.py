"""4.35 Buck 与 Boost：功率级拓扑、关键波形与 RHP 零点限制。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.35"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=9):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _ground(ax, x, y):
    ax.plot([x - 0.18, x + 0.18], [y, y], color="#333333", linewidth=1.4)
    ax.plot([x - 0.11, x + 0.11], [y - 0.1, y - 0.1], color="#333333", linewidth=1.2)
    ax.plot([x - 0.05, x + 0.05], [y - 0.2, y - 0.2], color="#333333", linewidth=1.0)


def _buck_topology(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(0.15, 3.6, "VIN", fontsize=10)
    ax.plot([0.7, 1.6], [3.5, 3.5], color="#333333", linewidth=1.4)
    _rect(ax, 1.65, 3.1, 1.05, 0.8, "Mh\n高侧", fontsize=8.5)
    ax.plot([2.7, 4.2], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot(4.2, 3.5, "o", color="#333333", markersize=4)
    ax.text(4.15, 3.72, "SW", fontsize=9)

    _rect(ax, 4.4, 3.1, 1.1, 0.8, "L", color="#FFF4E0", edge="#D55E00")
    ax.plot([5.5, 7.6], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.text(7.75, 3.6, "VOUT", fontsize=10)
    ax.plot(7.6, 3.5, "o", color="#333333", markersize=4)

    ax.plot([4.2, 4.2], [3.1, 2.1], color="#333333", linewidth=1.4)
    _rect(ax, 3.75, 1.4, 0.9, 0.7, "Ml\n低侧", color="#EAF2F8", fontsize=8.5)
    ax.plot([4.2, 4.2], [1.4, 1.0], color="#333333", linewidth=1.4)
    _ground(ax, 4.2, 1.0)

    ax.plot([6.6, 6.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([6.35, 6.85], [2.4, 2.4], color="#333333", linewidth=2.0)
    ax.plot([6.35, 6.85], [2.2, 2.2], color="#333333", linewidth=2.0)
    ax.plot([6.6, 6.6], [2.2, 1.0], color="#333333", linewidth=1.4)
    ax.text(6.9, 2.28, "COUT", fontsize=9)
    _ground(ax, 6.6, 1.0)

    ax.plot([7.6, 7.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([7.45, 7.75, 7.6, 7.45], [2.4, 2.1, 1.8, 2.1], color="#333333", linewidth=1.2)
    ax.plot([7.6, 7.6], [1.8, 1.0], color="#333333", linewidth=1.4)
    ax.text(7.85, 2.1, "负载", fontsize=9)
    _ground(ax, 7.6, 1.0)

    _rect(ax, 2.3, 0.15, 2.8, 0.75, "控制器\nEA + PWM + 补偿", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    ax.annotate(
        "",
        xy=(2.2, 3.1),
        xytext=(3.0, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(4.2, 1.4),
        xytext=(4.2, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.plot([7.6, 7.6, 5.1], [3.5, 0.52, 0.52], color=SECONDARY, linewidth=1.1, linestyle="--")
    ax.text(5.3, 0.62, "VFB 反馈", fontsize=8.5, color=SECONDARY)
    ax.text(1.6, 4.45, "Buck：D = VOUT/VIN = 0.1（12 V→1.2 V）", fontsize=10)
    ax.set_title("Buck 功率级与反馈环", fontsize=10)


def _buck_waveforms(ax):
    t = np.linspace(0, 3, 3000)
    period = 1.0
    duty = 0.1
    vin, vout, ind, fsw = 12.0, 1.2, 2.2e-6, 1e6
    ripple = (vin - vout) * duty / (ind * fsw)
    valley = 2.0 - ripple / 2

    phase = t % period
    sw = np.where(phase < duty, vin, 0.0)
    il = valley + np.where(
        phase < duty,
        (vin - vout) / ind * phase * 1e-6,
        (vin - vout) / ind * duty * 1e-6 - vout / ind * (phase - duty) * 1e-6,
    )

    ax.plot(t, sw, color=PRIMARY, linewidth=1.8, label="SW 电压")
    ax.set_xlabel("时间 (μs)")
    ax.set_ylabel("SW 电压 (V)", color=PRIMARY)
    ax.set_ylim(-1, 14)
    ax.tick_params(axis="y", colors=PRIMARY)

    ax2 = ax.twinx()
    ax2.plot(t, il, color=SECONDARY, linewidth=1.8, label="电感电流")
    ax2.set_ylabel("电感电流 (A)", color=SECONDARY)
    ax2.set_ylim(1.6, 2.4)
    ax2.tick_params(axis="y", colors=SECONDARY)

    ax.grid(True, linestyle="--", alpha=0.7)
    ax.set_title("关键波形：SW 方波、IL 三角纹波（ΔIL≈0.49 A）", fontsize=10)


def _boost_topology(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(0.15, 3.6, "VIN", fontsize=10)
    ax.plot([0.7, 1.4], [3.5, 3.5], color="#333333", linewidth=1.4)
    _rect(ax, 1.45, 3.1, 1.2, 0.8, "L", color="#FFF4E0", edge="#D55E00")
    ax.plot([2.65, 4.1], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot(4.1, 3.5, "o", color="#333333", markersize=4)
    ax.text(4.05, 3.72, "SW", fontsize=9)

    ax.plot([4.1, 4.1], [3.1, 2.1], color="#333333", linewidth=1.4)
    _rect(ax, 3.65, 1.4, 0.9, 0.7, "M\n开关", color="#EAF2F8", fontsize=8.5)
    ax.plot([4.1, 4.1], [1.4, 1.0], color="#333333", linewidth=1.4)
    _ground(ax, 4.1, 1.0)

    _rect(ax, 4.9, 3.1, 1.1, 0.8, "D", color="#E8F5EE", edge="#009E73")
    ax.plot([4.1, 4.9], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.plot([6.0, 7.5], [3.5, 3.5], color="#333333", linewidth=1.4)
    ax.text(7.65, 3.6, "VOUT", fontsize=10)

    ax.plot([6.6, 6.6], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([6.35, 6.85], [2.4, 2.4], color="#333333", linewidth=2.0)
    ax.plot([6.35, 6.85], [2.2, 2.2], color="#333333", linewidth=2.0)
    ax.plot([6.6, 6.6], [2.2, 1.0], color="#333333", linewidth=1.4)
    ax.text(6.9, 2.28, "COUT", fontsize=9)
    _ground(ax, 6.6, 1.0)

    ax.plot([7.5, 7.5], [3.5, 2.4], color="#333333", linewidth=1.4)
    ax.plot([7.35, 7.65, 7.5, 7.35], [2.4, 2.1, 1.8, 2.1], color="#333333", linewidth=1.2)
    ax.plot([7.5, 7.5], [1.8, 1.0], color="#333333", linewidth=1.4)
    ax.text(7.75, 2.1, "负载", fontsize=9)
    _ground(ax, 7.5, 1.0)

    _rect(ax, 2.3, 0.15, 2.8, 0.75, "控制器\nEA + PWM + 补偿", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    ax.annotate(
        "",
        xy=(4.1, 1.4),
        xytext=(4.1, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.plot([7.5, 7.5, 5.1], [3.5, 0.52, 0.52], color=SECONDARY, linewidth=1.1, linestyle="--")
    ax.text(5.3, 0.62, "VFB 反馈", fontsize=8.5, color=SECONDARY)
    ax.text(0.5, 4.45, "Boost：D = 1-VIN/VOUT = 0.26（3.7 V→5 V）", fontsize=10)
    ax.set_title("Boost 功率级与反馈环", fontsize=10)


def _rhp(ax):
    duty = np.linspace(0.05, 0.8, 400)
    r_load = 5.0
    ind = 4.7e-6
    z_rhp = r_load * (1 - duty) ** 2 / ind
    fc_max = z_rhp / 5

    ax.semilogy(duty, z_rhp / 1e3, color=PRIMARY, linewidth=2.2, label="$z_{RHP}$")
    ax.semilogy(duty, fc_max / 1e3, color=SECONDARY, linewidth=2.0,
                label="$f_c\\leq z_{RHP}/5$")
    ax.axvline(0.26, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.plot([0.26], [583], "o", color=PRIMARY)
    ax.annotate("D=0.26\nz≈583 kHz", xy=(0.26, 583), xytext=(0.36, 700),
                fontsize=8.5, color=PRIMARY,
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0})
    ax.annotate("fc≤117 kHz", xy=(0.26, 117), xytext=(0.38, 80),
                fontsize=8.5, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.set_xlabel("占空比 D")
    ax.set_ylabel("频率 (kHz)")
    ax.set_xlim(0, 0.82)
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="upper right", frameon=False, prop={"size": 9})
    ax.set_title("RHP 零点随 D 升高而下降，限制环路带宽", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.35）：自举、环路 Bode、次谐波、COT、功率管优化、效率与算例
# ---------------------------------------------------------------------------

from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    bode,
    mark_margins,
    panel_grid,
    point,
    save,
    timing,
)


def _bootstrap_cboot(output_dir: Path | None) -> Path:
    """自举电路与波形：Cboot 跨在 VB 与 SW 之间，随 SW 浮动约 5 V。

    取 VDD=5 V、VIN=12 V、D=0.1：SW 在 0/12 V 间跳变，VB=SW+Vboot 在 5/17 V 间跳变；
    Mh 导通时 Cboot 供栅电荷、电压略降（实际 ΔVboot<0.1 V，图中放大到 0.3 V），Ml 导通时经 D 补回。
    """
    plt = setup_matplotlib()
    from matplotlib.patches import Polygon

    fig = plt.figure(figsize=(10.8, 4.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.14)
    ax = fig.add_subplot(gs[0, 0])
    axw = fig.add_subplot(gs[0, 1])

    ax.set_xlim(0, 6.6)
    ax.set_ylim(0, 4.0)
    ax.axis("off")
    ax.text(0.05, 2.42, "$V_{DD}$\n5 V", fontsize=9, va="center")
    ax.plot([0.72, 1.15], [2.4, 2.4], color="#333333", lw=1.4)
    ax.add_patch(
        Polygon([[1.2, 2.22], [1.2, 2.58], [1.68, 2.4]], closed=True,
                facecolor="#EAF2F8", edgecolor="#333333", lw=1.1)
    )
    ax.plot([1.68, 1.68], [2.22, 2.58], color="#333333", lw=1.8)
    ax.text(1.44, 2.72, "$D_{boot}$", fontsize=9, ha="center")
    ax.plot([1.68, 2.45], [2.4, 2.4], color="#333333", lw=1.4)
    ax.plot(2.45, 2.4, "o", color="#333333", ms=4)
    ax.text(2.0, 2.56, "VB", fontsize=9.5)
    ax.plot([2.45, 2.45], [2.4, 2.05], color="#333333", lw=1.4)
    ax.plot([2.15, 2.75], [2.05, 2.05], color="#333333", lw=2.0)
    ax.plot([2.15, 2.75], [1.9, 1.9], color="#333333", lw=2.0)
    ax.plot([2.45, 2.45], [1.9, 1.1], color="#333333", lw=1.4)
    ax.text(2.08, 1.97, "$C_{boot}$", fontsize=9.5, ha="right")
    ax.plot(2.45, 1.1, "o", color="#333333", ms=4)
    ax.text(1.85, 1.12, "SW", fontsize=9.5, va="center")
    _rect(ax, 3.05, 1.72, 1.0, 0.68, "HS\n驱动", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    ax.plot([2.45, 3.05], [2.4, 2.4], color="#333333", lw=1.2)
    ax.plot([2.45, 3.55, 3.55], [1.1, 1.1, 1.72], color="#333333", lw=1.2)
    ax.annotate("", xy=(4.6, 2.06), xytext=(4.05, 2.06),
                arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.3})
    _rect(ax, 4.6, 1.55, 1.15, 1.02, "Mh\n高侧 NMOS", fontsize=8.5)
    ax.plot([5.17, 5.17], [2.57, 3.35], color="#333333", lw=1.4)
    ax.text(5.27, 3.42, "$V_{IN}$\n12 V", fontsize=9, va="center")
    ax.plot([5.17, 5.17], [1.55, 1.1], color="#333333", lw=1.4)
    ax.plot([2.45, 5.17], [1.1, 1.1], color="#333333", lw=1.4)
    ax.text(0.08, 0.28, "HS 驱动浮在 VB 与 SW 之间：VB 约等于 SW + 5 V，栅压 VGS = VB - SW",
            fontsize=8.5, color="#333333")
    ax.set_title("(a) 自举电路：$D_{boot}$ 给 $C_{boot}$ 充电，$C_{boot}$ 随 SW 浮动", fontsize=9.5)

    duty = 0.1

    def vsw(t):
        return np.where((t % 1.0) < duty, 12.0, 0.0)

    def vcb(t):
        ph = t % 1.0
        return np.where(
            ph < duty,
            5.0 - 0.3 * ph / duty,
            np.where(ph < 0.45, 4.7 + 0.3 * (ph - duty) / 0.35, 5.0),
        )

    rows = [
        {"name": "SW (V)", "kind": "analog", "fn": vsw, "ylim": (0.0, 12.0), "color": PRIMARY,
         "t0": 0, "t1": 3, "xlabel": "时间 (µs)"},
        {"name": "VB (V)", "kind": "analog", "fn": lambda t: vsw(t) + vcb(t), "ylim": (0.0, 17.0),
         "color": SECONDARY, "t0": 0, "t1": 3},
        {"name": "$C_{boot}$ 电压 (V)", "kind": "analog", "fn": vcb, "ylim": (4.5, 5.2),
         "color": ACCENT, "t0": 0, "t1": 3},
    ]
    timing(axw, rows, t_max=3)
    axw.set_xlabel("时间 (µs)")
    axw.text(1.5, 0.42, "ΔVboot 放大显示：实际 < 0.1 V，图中取 0.3 V", ha="center",
             fontsize=8.5, color="#555555")
    axw.set_title("(b) 波形：VB 跟着 SW 上下浮动，$C_{boot}$ 在 Mh 导通时略降、Ml 导通时补回", fontsize=9.5)
    return save(fig, "4.35", "bootstrap-cboot", output_dir)


def _buck_type3_bode(output_dir: Path | None) -> Path:
    """电压模式 Buck 的三联 Bode：功率级 Gvd、Type III 补偿器、环路总增益。

    参数取 12 V->1.2 V / 2 A 算例：L=2.2 µH、C=22 µF、R=0.6 Ω、ESR=20 mΩ、fsw=1 MHz；
    f0=22.9 kHz（双极点）、ESR 零点 362 kHz；Type III 的 z1,z2 放 f0，p1 抵消 ESR 零点，p2 放 fsw/2；
    K 取到 fc=fsw/10=100 kHz 处 0 dB 穿越，相位裕度约 60°。
    """
    plt = setup_matplotlib()
    vin, L, C, R, esr, fsw = 12.0, 2.2e-6, 22e-6, 0.6, 0.02, 1e6
    f0 = 1 / (2 * np.pi * np.sqrt(L * C))
    fesr = 1 / (2 * np.pi * esr * C)
    f = np.logspace(1, 7, 3000)
    s = 2j * np.pi * f
    gvd = vin * (1 + s * esr * C) / (1 + s * L / R + s ** 2 * L * C)
    wz = 2 * np.pi * f0
    wp1 = 2 * np.pi * fesr
    wp2 = 2 * np.pi * (fsw / 2)
    gc0 = (1 + s / wz) ** 2 / (s * (1 + s / wp1) * (1 + s / wp2))
    fc = fsw / 10
    i = int(np.argmin(np.abs(f - fc)))
    K = 1.0 / abs(gvd[i] * gc0[i])
    gc = K * gc0
    tot = gvd * gc
    pm = 180 + np.degrees(np.unwrap(np.angle(tot)))[i]

    fig = plt.figure(figsize=(10.4, 8.4))
    gs = fig.add_gridspec(3, 2, hspace=0.42, wspace=0.2)
    rows = [
        ("(a) 功率级 $G_{vd}$：LC 双极点 $f_0$=%.1f kHz，ESR 零点 %.0f kHz" % (f0 / 1e3, fesr / 1e3),
         gvd, (-60, 35), (-190, 10), [(f0, "$f_0$=%.1fk" % (f0 / 1e3)), (fesr, "")]),
        ("(b) Type III 补偿器 $G_c$：$z_1,z_2$ 放 $f_0$，$p_1$ 抵消 ESR 零点，$p_2$ 在 $f_{SW}/2$",
         gc, (-30, 65), (-110, 60), [(f0, "$z_1,z_2$"), (fesr, ""), (fsw / 2, ""), (0.42e6, "$p_1,p_2$")]),
        ("(c) 环路总增益 $T=G_{vd}G_c$：$f_c$=100 kHz 处穿越，PM 约 %.0f°" % pm,
         tot, (-60, 85), (-200, -30), [(fc, "$f_c$=100k")]),
    ]
    axes = []
    for k, (title, h, mlim, plim, ev) in enumerate(rows):
        axm = fig.add_subplot(gs[k, 0])
        axp = fig.add_subplot(gs[k, 1])
        mag = 20 * np.log10(np.abs(h))
        bode(axm, axp, f, mag, np.degrees(np.unwrap(np.angle(h))), events=ev, mag_lim=mlim, phase_lim=plim)
        axm.set_title(title, fontsize=9.5)
        axes.append((axm, axp))
    axes[0][0].text(fesr * 1.3, 26, "ESR 零点", fontsize=8, color=ORANGE, ha="left")
    mark_margins(axes[2][0], axes[2][1], fc, pm)
    return save(fig, "4.35", "buck-type3-bode", output_dir)


def _pcm_subharmonic(output_dir: Path | None) -> Path:
    """峰值电流模式：控制框图 + D=0.6 时次谐波振荡与斜坡补偿对比。

    取 VIN=5 V、VOUT=3 V（D=0.6）、L=10 µH、fsw=1 MHz：m1=0.2 A/µs、m2=0.3 A/µs；
    无补偿时扰动每周期乘 -m2/m1=-1.5（放大并反号），加 ma=m2/2=0.15 A/µs 后乘 (m2-ma)/(m1+ma)=0.43。
    """
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.6, 7.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.1], hspace=0.34, wspace=0.24)
    axb = fig.add_subplot(gs[0, :])
    ax1 = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[1, 1])

    axb.set_xlim(0, 10.2)
    axb.set_ylim(0, 4.3)
    axb.axis("off")
    axb.text(0.05, 3.32, "VREF", fontsize=9.5, va="center")
    axb.annotate("", xy=(1.02, 3.32), xytext=(0.68, 3.32),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 1.02, 3.0, 1.1, 0.64, "电压 EA", color="#E8F5EE", edge="#009E73", fontsize=8.5)
    axb.text(0.05, 1.3, "VOUT", fontsize=9, va="center")
    axb.annotate("", xy=(1.02, 1.3), xytext=(0.6, 1.3),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 1.02, 0.98, 1.1, 0.62, "R1/R2\n分压", color="#EAF2F8", edge="#0072B2", fontsize=8)
    axb.annotate("", xy=(1.57, 3.0), xytext=(1.57, 1.6),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.text(1.64, 2.25, "VFB", fontsize=8.5, va="center")
    axb.annotate("", xy=(2.6, 3.32), xytext=(2.12, 3.32),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.text(2.2, 3.46, "Vc", fontsize=8.5)
    _rect(axb, 3.1, 2.95, 1.25, 0.74, "PWM\n比较器", color="#FFF4E0", edge="#D55E00", fontsize=8.5)
    axb.text(3.18, 3.56, "+", fontsize=9, color="#333333")
    axb.text(3.82, 2.8, "-", fontsize=10, color="#333333", ha="center")
    _rect(axb, 3.02, 1.15, 1.42, 0.66, "电感电流采样\n+ 斜坡补偿", color="#E8F5EE", edge="#009E73", fontsize=8)
    axb.annotate("", xy=(3.72, 2.95), xytext=(3.72, 1.81),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.annotate("", xy=(4.75, 3.32), xytext=(4.35, 3.32),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 4.75, 3.0, 0.9, 0.64, "驱动", color="#EAF2F8", edge="#0072B2", fontsize=8.5)
    axb.annotate("", xy=(6.05, 3.32), xytext=(5.65, 3.32),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 6.05, 2.9, 1.65, 0.84, "功率级\nMh/Ml + L + COUT", color="#EAF2F8", edge="#0072B2", fontsize=8)
    axb.annotate("", xy=(8.3, 3.32), xytext=(7.7, 3.32),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.text(8.36, 3.32, "VOUT", fontsize=9.5, va="center")
    axb.plot([8.75, 8.75, 2.25, 2.25], [3.15, 0.62, 0.62, 1.3], ls="--", color=SECONDARY, lw=1.1)
    axb.annotate("", xy=(2.18, 1.3), xytext=(2.42, 1.3),
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.1})
    axb.text(5.0, 0.7, "VOUT 反馈", fontsize=8.5, color=SECONDARY)
    axb.text(3.0, 3.92, "CLK：每个周期先开通", fontsize=8.5, color="#555555")
    axb.set_title("(a) 峰值电流模式控制（PCM）：电压环给峰值定阈值，电流环逐周期比较", fontsize=9.5)

    D, T, m1, m2 = 0.6, 1.0, 0.2, 0.3

    def sim(ma, delta0, ncyc=6):
        iv = 2.0 - m1 * D * T / 2
        ip = iv + m1 * D * T
        vc = ip + ma * D * T
        i0 = iv + delta0
        ts, cur = [0.0], [i0]
        for k in range(ncyc):
            ton = min(max((vc - i0) / (m1 + ma), 0.0), T)
            t0 = k * T
            ts += [t0 + ton, t0 + T]
            cur += [i0 + m1 * ton, i0 + m1 * ton - m2 * (T - ton)]
            i0 = cur[-1]
        return np.array(ts), np.array(cur), vc

    for ax, ma, title in (
        (ax1, 0.0, "(b) 无斜坡补偿：扰动每周期放大 1.5 倍并反号"),
        (ax2, 0.15, "(c) 加斜坡补偿 $m_a=m_2/2$：扰动每周期乘 0.43，逐周期收敛"),
    ):
        ts_n, cur_n, vc = sim(ma, 0.0)
        ts, cur, _ = sim(ma, 0.08)
        ax.plot(ts_n, cur_n, ls="--", color=GREY, lw=1.3, label="稳态（无扰动）")
        ax.plot(ts, cur, color=PRIMARY, lw=1.8, label="扰动 δ=0.08 A 出发")
        if ma == 0.0:
            ax.axhline(vc, color=ORANGE, ls="--", lw=1.2, label="阈值 Vc/Ri（不随周期变化）")
        else:
            tr = np.linspace(0, 6, 1200)
            ax.plot(tr, vc - ma * (tr % T), color=ORANGE, ls="--", lw=1.2, label="阈值 Vc/Ri - $m_a t$")
        ax.set_xlim(0, 6)
        ax.set_ylim(1.6, 2.32)
        ax.set_xlabel("时间（周期 T）")
        ax.set_ylabel("电感电流 (A)")
        ax.grid(True, ls="--")
        ax.legend(loc="lower right", frameon=False, fontsize=8)
        ax.set_title(title, fontsize=9.5)
    return save(fig, "4.35", "pcm-subharmonic", output_dir)


def _cot_control(output_dir: Path | None) -> Path:
    """COT 控制：比较器一看到 VFB 跌破 VREF 就触发固定 t_ON 脉冲，关断时间随负载自动变化。

    取 12 V->1.2 V：t_ON=VOUT/VIN×T≈0.1 µs（fsw≈1 MHz）；VFB 纹波取 12 mV 示意；
    触发间隔 0.85~1.4 µs 表示负载由重到轻（关断时间变长）。
    """
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.8, 4.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.3, 1.0], wspace=0.18)
    axb = fig.add_subplot(gs[0, 0])
    gsr = gs[0, 1].subgridspec(2, 1, hspace=0.18)
    axv = fig.add_subplot(gsr[0, 0])
    axs = fig.add_subplot(gsr[1, 0], sharex=axv)

    axb.set_xlim(0, 10.0)
    axb.set_ylim(0, 4.0)
    axb.axis("off")
    axb.text(0.05, 2.5, "VOUT", fontsize=9, va="center")
    axb.annotate("", xy=(1.1, 2.5), xytext=(0.72, 2.5),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 1.1, 2.22, 1.25, 0.56, "R1/R2\n分压", color="#EAF2F8", edge="#0072B2", fontsize=7.5)
    axb.annotate("", xy=(2.9, 2.5), xytext=(2.35, 2.5),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.text(2.4, 2.68, "VFB", fontsize=8)
    _rect(axb, 2.9, 2.2, 1.15, 0.64, "比较器", color="#FFF4E0", edge="#D55E00", fontsize=8.5)
    axb.text(3.96, 2.68, "-", fontsize=10, ha="center")
    axb.text(3.0, 2.7, "+", fontsize=9)
    axb.text(2.95, 3.5, "VREF", fontsize=9)
    axb.annotate("", xy=(3.4, 2.84), xytext=(3.4, 3.35),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.annotate("", xy=(4.4, 2.5), xytext=(4.05, 2.5),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 4.4, 2.2, 1.85, 0.64, "固定 t_ON 单稳", color="#E8F5EE", edge="#009E73", fontsize=8)
    axb.annotate("", xy=(6.65, 2.5), xytext=(6.25, 2.5),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    _rect(axb, 6.65, 2.2, 0.95, 0.64, "驱动", color="#EAF2F8", edge="#0072B2", fontsize=8.5)
    axb.annotate("", xy=(8.15, 2.5), xytext=(7.6, 2.5),
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.1})
    axb.text(8.2, 2.5, "Mh/Ml", fontsize=9, va="center")
    axb.plot([8.5, 8.5, 1.72, 1.72], [2.3, 1.05, 1.05, 1.95], ls="--", color=SECONDARY, lw=1.1)
    axb.annotate("", xy=(1.72, 2.2), xytext=(1.72, 1.9),
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.1})
    axb.text(4.6, 1.14, "VOUT 反馈", fontsize=8.5, color=SECONDARY)
    axb.text(0.05, 0.5, "没有误差放大器、没有补偿网络：\n环路只有比较器 + 固定导通时间", fontsize=8, color="#333333")
    axb.set_title("(a) COT 框图：谷值触发 + 固定 $t_{ON}$ 单稳", fontsize=9.5)

    vref, dv, ton = 0.6, 0.012, 0.1
    trig = [0.5, 1.35, 2.35, 3.55, 4.95]
    t = np.linspace(0, 6.2, 4000)
    vfb = np.full_like(t, vref)
    sw = np.zeros_like(t)
    for k, t0 in enumerate(trig):
        t_next = trig[k + 1] if k + 1 < len(trig) else t0 + 1.6
        m = (t >= t0) & (t < t0 + ton)
        vfb[m] = vref + dv * (t[m] - t0) / ton
        m2_ = (t >= t0 + ton) & (t < t_next)
        vfb[m2_] = vref + dv - dv * (t[m2_] - t0 - ton) / (t_next - t0 - ton)
        sw[(t >= t0) & (t < t0 + ton)] = 1.0
    axv.axhline(vref, color=GREY, ls="--", lw=1.0)
    axv.plot(t, vfb, color=PRIMARY, lw=1.7)
    axv.text(6.15, vref - 0.0055, "VREF 参考线", ha="right", fontsize=8.5, color="#555555")
    axv.annotate("VFB 一跌破 VREF（谷值触发）立刻开通", xy=(trig[0], vref), xytext=(0.55, vref - 0.007),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9})
    axv.set_ylim(vref - 0.009, vref + 0.016)
    axv.set_ylabel("VFB (V)")
    axv.grid(True, ls="--")
    axv.set_title("(b) 谷值触发波形：t_ON 恒定，关断时间由负载决定（负载变轻则关断变长）", fontsize=9.5)
    axv.tick_params(labelbottom=False)
    axs.plot(t, sw, color=PRIMARY, lw=1.5)
    axs.annotate("", xy=(trig[0], 1.08), xytext=(trig[0] + ton, 1.08),
                 arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.1})
    axs.text(trig[0] + ton + 0.12, 1.12, "固定 t_ON", fontsize=8.5, color=ACCENT)
    axs.set_ylim(-0.2, 1.45)
    axs.set_yticks([0, 1], ["关", "开"])
    axs.set_xlim(0, 6.2)
    axs.set_xlabel("时间 (µs)")
    axs.grid(True, ls="--")
    axs.set_title("SW 脉冲：每次开通时长相同", fontsize=9)
    return save(fig, "4.35", "cot-control", output_dir)


def _power_stage_wopt(output_dir: Path | None) -> Path:
    """导通损耗随 W 反比下降、开关损耗随 W 正比上升，总损耗呈 U 形，最优点在两者相等处。

    取示意参数：W_opt=10 mm 时 P_cond=P_sw=0.075 W、总损耗 0.15 W
    （与 12 V->1.2 V/2 A 算例的导通 0.084 W、开关 0.05 W 同量级）。
    """
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    W = np.linspace(1.0, 40.0, 400)
    A, B = 0.75, 0.0075
    pc, ps = A / W, B * W
    pt = pc + ps
    ax.plot(W, pc, color=PRIMARY, lw=1.9, label="$P_{cond}$：随 W 下降（$1/W$）")
    ax.plot(W, ps, color=SECONDARY, lw=1.9, label="$P_{sw}$：随 W 上升（正比于 W）")
    ax.plot(W, pt, color="#333333", lw=2.2, label="$P_{total}$：两者之和")
    wopt = 10.0
    ax.axvline(wopt, color=GREY, ls="--", lw=1.0)
    point(ax, wopt, A / wopt + B * wopt,
          "$W_{opt}$=10 mm：$P_{cond}=P_{sw}$=0.075 W，总损耗最小 0.15 W",
          dx=16, dy=34, color="#333333")
    ax.text(2.2, 0.52, "小尺寸：导通损耗主导", fontsize=9, color=PRIMARY)
    ax.text(23.0, 0.40, "大尺寸：开关损耗主导", fontsize=9, color=SECONDARY)
    ax.set_xlim(1, 40)
    ax.set_ylim(0, 0.95)
    ax.set_xlabel("功率管宽度 W (mm)")
    ax.set_ylabel("损耗 (W)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper center", frameon=False, fontsize=8.5)
    ax.set_title("总损耗是 U 形：$W_{opt}$ 处导通损耗与开关损耗相等", fontsize=10)
    return save(fig, "4.35", "power-stage-wopt", output_dir)


def _deadtime_sw(output_dir: Path | None) -> Path:
    """死区时间：两管都关断的窗口里电感电流走 Ml 体二极管，SW 被拉到 -0.7 V。

    取 12 V->1.2 V、fsw=1 MHz（T=1000 ns）、D=0.1：
    (a) 死区过短：Mh/Ml 重叠 10 ns，直通短路；
    (b) 死区 20 ns（在 5~20 ns 内）：SW 只在跳变沿短暂下探 -0.7 V；
    (c) 死区 100 ns：体二极管导通 100 ns，损耗按 t_d 增大。
    """
    fig, axes = panel_grid(3, ncols=1, width=8.6, height=2.05)
    t = np.arange(0, 1000.25, 0.25)

    def lane(intervals, yc, half):
        v = np.zeros_like(t)
        for a, b in intervals:
            v[(t >= a) & (t <= b)] = 1.0
        return yc + (v - 0.5) * 2 * half

    cases = [
        ("(a) 死区过短：Mh 与 Ml 重叠 10 ns，两管同通 = 直通短路", [(0, 100), (990, 1000)], [(90, 990)],
         [(0, 90)], (90, 100), "重叠区：VIN 经 Mh、Ml 直接到地"),
        ("(b) 死区适中（5~20 ns）：SW 在跳变沿被体二极管拉到 -0.7 V", [(0, 90), (1010, 1100)], [(110, 990)],
         [(0, 90)], (90, 110), "SW 下探 -0.7 V：体二极管续流（约 10~20 ns）"),
        ("(c) 死区过长（100 ns）：体二极管导通 100 ns，压降 0.7 V 全变成热", [(0, 90)], [(190, 990)],
         [(0, 90)], (90, 190), "体二极管导通 100 ns：损耗正比于 t_d"),
    ]
    for ax, (title, mh, ml, sw_hi, dead, note) in zip(axes, cases):
        ax.plot(t, lane(mh, 1.0, 0.18), color=PRIMARY, lw=1.4)
        ax.plot(t, lane(ml, 1.8, 0.18), color=SECONDARY, lw=1.4)
        sw = np.zeros_like(t)
        for a, b in sw_hi:
            sw[(t >= a) & (t <= b)] = 0.9
        if dead is not None:
            a, b = dead
            sw[(t >= a) & (t <= b)] = -0.0525
        if title.startswith("(a)"):
            ax.axvspan(90, 100, color=SECONDARY, alpha=0.25, lw=0)
            ax.axvspan(990, 1000, color=SECONDARY, alpha=0.25, lw=0)
            ax.annotate(note, xy=(95, 0.95), xytext=(140, 1.25), fontsize=8.5, color=SECONDARY,
                        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9})
        else:
            ax.axvspan(dead[0], dead[1], color=ORANGE, alpha=0.22, lw=0)
            ax.annotate(note, xy=((dead[0] + dead[1]) / 2, 0.1), xytext=(dead[1] + 60, 0.42),
                        fontsize=8.5, color=ORANGE,
                        arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 0.9})
        ax.plot(t, sw, color=ACCENT, lw=1.6)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.text(300, 0.94, "12 V", fontsize=8, color=ACCENT)
        ax.text(700, 0.08, "0 V", fontsize=8, color="#555555")
        ax.set_xlim(0, 1000)
        ax.set_ylim(-0.3, 2.25)
        ax.set_yticks([0, 1.0, 1.8], ["SW", "Mh 栅", "Ml 栅"])
        ax.grid(True, axis="x", ls="--")
        ax.set_title(title, fontsize=9)
    axes[-1].set_xlabel("时间 (ns)，一个周期 1000 ns")
    return save(fig, "4.35", "deadtime-sw", output_dir)


def _buck_loss_efficiency(output_dir: Path | None) -> Path:
    """12 V->1.2 V/2 A、fsw=1 MHz 的损耗随负载变化。

    P_cond=I^2(0.03×0.1+0.02×0.9)、P_sw 与 P_dead 正比于 I（满载 0.05 W、0.03 W）、
    P_gate=0.02 W、P_Q=0.01 W 恒定；满载总损耗 0.194 W、效率 92.5%，
    轻载（0.05 A）栅驱动 + 静态电流主导、效率约 65%。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    I = np.logspace(np.log10(0.02), np.log10(2.0), 400)
    p_cond = I ** 2 * (0.03 * 0.1 + 0.02 * 0.9)
    p_sw = 0.025 * I
    p_gate = np.full_like(I, 0.02)
    p_dead = 0.015 * I
    p_q = np.full_like(I, 0.01)
    p_out = 1.2 * I
    eta = 100 * p_out / (p_out + p_cond + p_sw + p_gate + p_dead + p_q)

    ax1.semilogx(I, eta, color=PRIMARY, lw=2.0)
    ax1.axhline(90, color=GREY, ls=":", lw=1.0)
    ax1.text(0.021, 91.5, "90% 指标线", fontsize=8, color="#555555")
    point(ax1, 0.05, 100 * 0.06 / (0.06 + 0.03205), "轻载 0.05 A：约 65%", dx=10, dy=-24,
          color=ORANGE, fontsize=8.5)
    point(ax1, 2.0, 100 * 2.4 / 2.594, "满载 2 A：92.5%", dx=-30, dy=-26, color=SECONDARY, fontsize=8.5)
    ax1.text(0.065, 45, "轻载：栅驱动 0.02 W + 静态 0.01 W 占大头", fontsize=8.5, color=ORANGE)
    ax1.text(0.09, 97, "重载：I^2R 导通损耗占大头", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(0.02, 2.4)
    ax1.set_ylim(40, 100)
    from matplotlib.ticker import NullFormatter

    ax1.set_xticks([0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0])
    ax1.set_xticklabels(["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("负载电流 (A，对数刻度)")
    ax1.set_ylabel("效率 (%)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 效率随负载：轻载被静态/栅驱动损耗拖低", fontsize=9.5)

    I2 = np.linspace(0, 2.0, 300)
    parts = [
        ("导通 $I^2R$", I2 ** 2 * (0.03 * 0.1 + 0.02 * 0.9), PRIMARY),
        ("开关", 0.025 * I2, SECONDARY),
        ("死区", 0.015 * I2, ORANGE),
        ("栅驱动", np.full_like(I2, 0.02), ACCENT),
        ("静态", np.full_like(I2, 0.01), SKY),
    ]
    base = np.zeros_like(I2)
    for lab, arr, col in parts:
        ax2.fill_between(I2, base, base + arr, color=col, alpha=0.75, lw=0, label=lab)
        base = base + arr
    ax2.plot(I2, base, color="#333333", lw=1.2)
    ax2.plot([2.0], [0.194], "o", color="#333333", ms=5)
    ax2.annotate("满载总损耗 0.194 W", xy=(2.0, 0.194), xytext=(0.62, 0.21), fontsize=8.5, color="#333333",
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 0.9})
    ax2.set_xlim(0, 2.1)
    ax2.set_ylim(0, 0.25)
    ax2.set_xlabel("负载电流 (A)")
    ax2.set_ylabel("损耗 (W)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("(b) 损耗分解：重载时导通损耗占大头", fontsize=9.5)
    return save(fig, "4.35", "buck-loss-efficiency", output_dir)


def _buck_design_example(output_dir: Path | None) -> Path:
    """算一遍 12 V->1.2 V/2 A Buck：D=0.1，L=2.2 µH 时纹波 0.49 A（0.6 A 目标对应 1.8 µH），
    满载损耗 0.194 W、效率 92.5%。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=4.0, height=3.6)
    D, vin, vout, L, Iavg = 0.1, 12.0, 1.2, 2.2, 2.0
    ripple = (vin - vout) * D / L
    t = np.linspace(0, 2, 1000)
    ph = t % 1.0
    il = (Iavg - ripple / 2) + np.where(
        ph < D, (vin - vout) / L * ph, (vin - vout) / L * D - vout / L * (ph - D)
    )
    ax1.plot(t, il, color=PRIMARY, lw=1.8)
    ax1.axhline(Iavg, color=GREY, ls="--", lw=1.0)
    ax1.text(1.98, Iavg + 0.04, "平均值 2 A", ha="right", fontsize=8.5, color="#555555")
    ax1.annotate("", xy=(1.05, Iavg + ripple / 2), xytext=(1.05, Iavg - ripple / 2),
                 arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1})
    ax1.text(1.12, 1.62, "ΔIL=0.49 A", fontsize=8.5, color=SECONDARY)
    ax1.text(0.05, 1.52, "CCM 边界 0.25 A，远小于 2 A", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 2)
    ax1.set_ylim(1.45, 2.55)
    ax1.set_xlabel("时间 (µs)")
    ax1.set_ylabel("电感电流 (A)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) L=2.2 µH：2 A 上叠 0.49 A 纹波", fontsize=9.5)

    Ls = np.linspace(1.0, 5.0, 200)
    ax2.plot(Ls, (vin - vout) * D / Ls, color=PRIMARY, lw=1.9)
    ax2.axhline(0.6, color=GREY, ls="--", lw=1.0)
    ax2.text(4.95, 0.64, "目标 0.6 A（30% 的 2 A）", ha="right", fontsize=8.5, color="#555555")
    point(ax2, 1.8, 0.6, "算得 1.8 µH", dx=-46, dy=-26, color=ORANGE, fontsize=8.5)
    point(ax2, 2.2, (vin - vout) * D / 2.2, "取 2.2 µH\n得 0.49 A", dx=14, dy=18, color=SECONDARY, fontsize=8.5)
    ax2.set_xlim(1, 5)
    ax2.set_ylim(0, 1.1)
    ax2.set_xlabel("电感 L (µH)")
    ax2.set_ylabel("纹波 ΔIL (A)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 电感按纹波选：L 越大纹波越小", fontsize=9.5)

    labels = ["导通", "开关", "栅驱动", "死区", "静态"]
    vals = [0.084, 0.05, 0.02, 0.03, 0.01]
    colors = [PRIMARY, SECONDARY, ACCENT, ORANGE, SKY]
    y = np.arange(len(labels))[::-1]
    ax3.barh(y, vals, color=colors, height=0.62)
    for yy, v in zip(y, vals):
        ax3.text(v + 0.004, yy, "%.3f" % v, va="center", fontsize=8.5)
    ax3.set_yticks(y, labels)
    ax3.set_xlim(0, 0.15)
    ax3.set_xlabel("损耗 (W)")
    ax3.grid(True, axis="x", ls="--")
    ax3.set_title("(c) 总损耗 0.194 W，得 η=92.5%", fontsize=9.5)
    return save(fig, "4.35", "buck-design-example", output_dir)


def _boost_dstep_rhp(output_dir: Path | None) -> Path:
    """占空比阶跃（ΔD=+0.02）时 Boost 的输出先反向掉再上升：RHP 零点的时域指纹。

    3.7 V->5 V / 1 A：L=4.7 µH、C=22 µF、R=5 Ω、D=0.26，Le=8.58 µH，f0=11.6 kHz，Q≈8，f_RHP=93 kHz；
    终值 ΔV=K·ΔD=9.13×0.02≈183 mV，前 8 µs 内先下探约 -1.4 mV（1.7 µs 处），之后振铃上升。
    """
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.8, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.05], hspace=0.42, wspace=0.24)
    ax_sw = fig.add_subplot(gs[0, :])
    ax_a = fig.add_subplot(gs[1, 0])
    ax_b = fig.add_subplot(gs[1, 1])

    T, D, vin, vout, L, iout = 2.0, 0.26, 3.7, 5.0, 4.7, 1.0
    il_avg = iout / (1 - D)
    d_il = vin * D * T / L

    def il_fn(t):
        ph = t % T
        v0 = il_avg - d_il / 2
        return np.where(ph < D * T, v0 + vin / L * ph,
                        v0 + vin / L * D * T - (vout - vin) / L * (ph - D * T))

    def id_fn(t):
        return np.where((t % T) < D * T, 0.0, il_fn(t))

    sw_levels = []
    for k in range(3):
        sw_levels += [(k * T, k * T + D * T, 1), (k * T + D * T, (k + 1) * T, 0)]
    timing(ax_sw, [
        {"name": "SW (0/5 V)", "kind": "levels", "levels": sw_levels, "color": PRIMARY,
         "t0": 0, "t1": 6, "xlabel": "时间 (µs)"},
        {"name": "iL (A)", "kind": "analog", "fn": il_fn, "ylim": (1.0, 1.7), "color": SECONDARY,
         "t0": 0, "t1": 6},
        {"name": "iD (A)", "kind": "analog", "fn": id_fn, "ylim": (0.0, 1.7), "color": ACCENT,
         "t0": 0, "t1": 6},
    ], t_max=6, lane_h=1.05)
    ax_sw.set_xlabel("时间 (µs)")
    ax_sw.text(0.05, 0.42, "D=0.26：开关管导通 0.52 µs 时电感充电（iD=0），关断时电感经 D 向输出放电",
               fontsize=8.5, color="#555555")
    ax_sw.set_title("(a) 开关波形（3.7 V->5 V，500 kHz）：SW 在 0/5 V 间跳变，ΔIL 约 0.41 A", fontsize=9.5)

    Le = L * 1e-6 / (1 - D) ** 2
    C, R = 22e-6, 5.0
    w0 = 1 / np.sqrt(Le * C)
    Q = R * np.sqrt(C / Le)
    wz = R / Le
    K = vout / (1 - D) ** 2
    dd = 0.02
    dt = 2e-8
    n = int(600e-6 / dt)
    tt = np.arange(n) * dt
    yy = np.zeros(n)
    y, v = 0.0, -K * w0 ** 2 * dd / wz
    for k in range(n):
        yy[k] = y
        a1 = -(w0 / Q) * v - w0 ** 2 * y + w0 ** 2 * K * dd
        y1, v1 = y + 0.5 * dt * v, v + 0.5 * dt * a1
        a2 = -(w0 / Q) * v1 - w0 ** 2 * y1 + w0 ** 2 * K * dd
        y2, v2 = y + 0.5 * dt * v1, v + 0.5 * dt * a2
        a3 = -(w0 / Q) * v2 - w0 ** 2 * y2 + w0 ** 2 * K * dd
        y3, v3 = y + dt * v2, v + dt * a3
        a4 = -(w0 / Q) * v3 - w0 ** 2 * y3 + w0 ** 2 * K * dd
        y += dt / 6 * (v + 2 * v1 + 2 * v2 + v3)
        v += dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
    final_mv = K * dd * 1e3
    ax_a.plot(tt * 1e6, yy * 1e3, color=PRIMARY, lw=1.7)
    ax_a.axhline(final_mv, color=GREY, ls="--", lw=1.0)
    ax_a.text(590, 28, "终值 +183 mV（虚线）", ha="right", fontsize=8.5, color="#555555")
    imax = int(np.argmax(yy))
    ax_a.plot([tt[imax] * 1e6], [yy[imax] * 1e3], "o", color=ORANGE, ms=5)
    ax_a.annotate("过冲 334 mV\n（Q 约 8 的 LC 谐振）", xy=(tt[imax] * 1e6, yy[imax] * 1e3),
                  xytext=(230, 340), fontsize=8.5, color=ORANGE,
                  arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 0.9})
    ax_a.set_xlim(0, 600)
    ax_a.set_ylim(-40, 380)
    ax_a.set_xlabel("时间 (µs)")
    ax_a.set_ylabel("VOUT 偏差 (mV)")
    ax_a.grid(True, ls="--")
    ax_a.set_title("(b) 阶跃响应：先下探再上升，最终 +183 mV", fontsize=9.5)

    m = tt <= 8e-6
    ax_b.plot(tt[m] * 1e6, yy[m] * 1e3, color=PRIMARY, lw=1.8)
    ax_b.axhline(0, color=GREY, lw=0.8)
    imin = int(np.argmin(yy[: int(8e-6 / dt)]))
    ax_b.plot([tt[imin] * 1e6], [yy[imin] * 1e3], "o", color=SECONDARY, ms=5)
    ax_b.annotate("先反向掉 1.4 mV\n（RHP 零点）", xy=(tt[imin] * 1e6, yy[imin] * 1e3),
                  xytext=(0.35, 10.5), fontsize=8.5, color=SECONDARY,
                  arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9})
    ax_b.text(7.9, 6.5, "再转正上升", ha="right", fontsize=8.5, color=PRIMARY)
    ax_b.set_xlim(0, 8)
    ax_b.set_ylim(-3, 22)
    ax_b.set_xlabel("时间 (µs)")
    ax_b.set_ylabel("VOUT 偏差 (mV)")
    ax_b.grid(True, ls="--")
    ax_b.set_title("(c) 前 8 µs 放大：占空比加大瞬间输出先反向", fontsize=9.5)
    return save(fig, "4.35", "boost-dstep-rhp", output_dir)


def _boost_rhp_bode(output_dir: Path | None) -> Path:
    """Boost 功率级 Gvd 的 Bode：LC 双极点 f0=11.6 kHz，右半平面零点 f_RHP=93 kHz。

    取 3.7 V->5 V / 1 A 算例：D=0.26、L=4.7 µH、C=22 µF、R=5 Ω，Le=L/(1-D)^2=8.58 µH；
    RHP 零点让相位再掉 90°（幅度反而上扬），穿越频率只能取 f_RHP/5≈18.5 kHz 以下。
    """
    plt = setup_matplotlib()
    D, vout, L, C, R = 0.26, 5.0, 4.7e-6, 22e-6, 5.0
    Le = L / (1 - D) ** 2
    f0 = 1 / (2 * np.pi * np.sqrt(Le * C))
    frhp = R / Le / (2 * np.pi)
    f = np.logspace(1, 6.3, 3000)
    s = 2j * np.pi * f
    g = vout / (1 - D) ** 2 * (1 - s * Le / R) / (1 + s * Le / R + s ** 2 * Le * C)
    mag = 20 * np.log10(np.abs(g))
    ph = np.degrees(np.unwrap(np.angle(g)))
    fig = plt.figure(figsize=(9.2, 5.8))
    gs = fig.add_gridspec(2, 1, hspace=0.12)
    axm = fig.add_subplot(gs[0, 0])
    axp = fig.add_subplot(gs[1, 0])
    bode(axm, axp, f, mag, ph, events=[(f0, "$f_0$=11.6k"), (frhp, "$f_{RHP}$=93k")],
         mag_lim=(-50, 45), phase_lim=(-280, 10))
    for ax in (axm, axp):
        ax.axvline(frhp / 5, color=ORANGE, ls="--", lw=1.0)
    axm.axvspan(frhp / 5, 1e6, color=SECONDARY, alpha=0.07, lw=0)
    axm.text(frhp / 5 * 0.88, -10, "$f_c$ 上限\n18.5 kHz", ha="right", fontsize=8.5, color=ORANGE)
    axm.text(2.4e5, 28, "禁止穿越区\n$f_c$ > 18.5 kHz", ha="center", fontsize=8.5, color=SECONDARY)
    axp.annotate("RHP 零点：相位再掉 90°", xy=(frhp * 1.4, -232), xytext=(2.2e3, -258), fontsize=8.5,
                 color=SECONDARY, arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    axm.set_title("Boost 功率级 $G_{vd}$：右半平面零点让相位再掉 90°、幅度反而上扬", fontsize=10)
    axp.set_xlabel("频率 (Hz)")
    return save(fig, "4.35", "boost-rhp-bode", output_dir)


def _boost_design_example(output_dir: Path | None) -> Path:
    """算一遍 3.7 V->5 V/1 A Boost：D=0.26，L=4.7 µH 时纹波 0.41 A（假设 0.5 A），
    z_RHP=583 krad/s 即 f_RHP=93 kHz，fc 取 10 kHz（上限 18.5 kHz），满载效率 93.8%。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=4.0, height=3.6)
    T, D, vin, vout, L, iout = 2.0, 0.26, 3.7, 5.0, 4.7, 1.0
    il_avg = iout / (1 - D)
    d_il = vin * D * T / L
    t = np.linspace(0, 6, 1200)
    ph = t % T
    v0 = il_avg - d_il / 2
    il = np.where(ph < D * T, v0 + vin / L * ph,
                  v0 + vin / L * D * T - (vout - vin) / L * (ph - D * T))
    idc = np.where(ph < D * T, 0.0, il)
    ax1.plot(t, il, color=PRIMARY, lw=1.7, label="电感电流 iL")
    ax1.plot(t, idc, color=SECONDARY, lw=1.4, ls="--", label="二极管电流 iD")
    ax1.annotate("", xy=(2.0, il_avg + d_il / 2), xytext=(2.0, il_avg - d_il / 2),
                 arrowprops={"arrowstyle": "<->", "color": "#333333", "lw": 1.0})
    ax1.annotate("ΔIL=0.41 A\n（假设 0.5 A）", xy=(2.0, il_avg - d_il / 2), xytext=(0.6, 0.5),
                 fontsize=8.5, color="#333333",
                 arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 0.9})
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 1.85)
    ax1.set_xlabel("时间 (µs)")
    ax1.set_ylabel("电流 (A)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("(a) L=4.7 µH：纹波 0.41 A，二极管只在关断期导通", fontsize=9.5)

    ax2.set_xscale("log")
    ax2.axvspan(1e3, 18.5e3, color=GREEN, alpha=0.13, lw=0)
    ax2.axvline(10e3, color=ACCENT, lw=1.8)
    ax2.axvline(18.5e3, color=ORANGE, ls="--", lw=1.4)
    ax2.axvline(93e3, color=SECONDARY, ls="--", lw=1.4)
    ax2.text(10e3, 0.84, "选 $f_c$=10k", ha="right", fontsize=8.5, color=ACCENT)
    ax2.text(18.5e3, 0.64, "上限 18.5k", ha="left", fontsize=8.5, color=ORANGE)
    ax2.text(1.05e5, 0.44, "$f_{RHP}$=93k", ha="left", fontsize=8.5, color=SECONDARY)
    ax2.text(4.3e3, 0.22, "可用带宽区", ha="center", fontsize=8.5, color=GREEN)
    ax2.set_xlim(1e3, 2e5)
    ax2.set_ylim(0, 1)
    ax2.set_yticks([])
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_title("(b) 带宽：93 kHz 定出 fc 上限 18.5 kHz，取 10 kHz", fontsize=9.5)

    labels = ["开关管导通", "整流管正向", "开关损耗", "电感 DCR", "静态"]
    vals = [0.08, 0.15, 0.05, 0.04, 0.01]
    colors = [PRIMARY, SECONDARY, ACCENT, ORANGE, SKY]
    y = np.arange(len(labels))[::-1]
    ax3.barh(y, vals, color=colors, height=0.62)
    for yy, v in zip(y, vals):
        ax3.text(v + 0.004, yy, "%.2f" % v, va="center", fontsize=8.5)
    ax3.set_yticks(y, labels)
    ax3.set_xlim(0, 0.2)
    ax3.set_xlabel("损耗 (W)")
    ax3.grid(True, axis="x", ls="--")
    ax3.set_title("(c) 总损耗 0.33 W，得 η=93.8%", fontsize=9.5)
    return save(fig, "4.35", "boost-design-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1 = plt.figure(figsize=(11.4, 6.6))
    gs1 = fig1.add_gridspec(2, 1, height_ratios=[1.25, 1.0], hspace=0.28)
    _buck_topology(fig1.add_subplot(gs1[0, 0]))
    _buck_waveforms(fig1.add_subplot(gs1[1, 0]))
    fig1.tight_layout()

    fig2, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 4.6), gridspec_kw={"width_ratios": [1.2, 1.0], "wspace": 0.26}
    )
    _boost_topology(ax1)
    _rhp(ax2)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.35", "buck-loop", output_dir),
        save_svg(fig2, "4.35", "boost-rhp", output_dir),
        _bootstrap_cboot(output_dir),
        _buck_type3_bode(output_dir),
        _pcm_subharmonic(output_dir),
        _cot_control(output_dir),
        _power_stage_wopt(output_dir),
        _deadtime_sw(output_dir),
        _buck_loss_efficiency(output_dir),
        _buck_design_example(output_dir),
        _boost_dstep_rhp(output_dir),
        _boost_rhp_bode(output_dir),
        _boost_design_example(output_dir),
    ]
