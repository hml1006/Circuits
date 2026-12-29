"""2.22 逆变器：全桥 H 桥拓扑与 SPWM 调制波形。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["2.22"]


def _full_bridge(output_dir: Path | None) -> Path:
    """全桥逆变器：四只开关 + 直流母线 + 负载。"""
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.SourceV().at((-2.2, 0)).up().to((-2.2, 5)).label("$V_{dc}$")
    d += elm.Line().at((-2.2, 5)).to((0, 5))
    d += elm.Line().at((-2.2, 0)).to((0, 0))

    d += elm.Switch().at((0, 5)).down().to((0, 3))
    d += elm.Switch().at((0, 3)).down().to((0, 0))
    d += elm.Dot().at((0, 3))

    d += elm.Line().at((0, 5)).to((4, 5))
    d += elm.Switch().at((4, 5)).down().to((4, 3))
    d += elm.Switch().at((4, 3)).down().to((4, 0))
    d += elm.Dot().at((4, 3))
    d += elm.Line().at((0, 0)).to((4, 0))

    d += elm.Resistor().at((0, 3)).right().to((4, 3)).label("负载")

    d += elm.Label().at((-0.45, 4.2)).label("S1")
    d += elm.Label().at((-0.45, 1.5)).label("S2")
    d += elm.Label().at((4.45, 4.2)).label("S3")
    d += elm.Label().at((4.45, 1.5)).label("S4")
    d += elm.Label().at((2, 5.75)).label("正半周：S1、S4 通\n负半周：S2、S3 通")
    d += elm.Label().at((2, -0.55)).label("禁止同桥臂上下管同时导通")
    return save_schemdraw(d, "2.22", "full-bridge", output_dir)


def _spwm(output_dir: Path | None) -> Path:
    """正弦调制波、三角载波与全桥输出脉冲。"""
    plt = setup_matplotlib()
    fm, fc = 50.0, 1000.0
    ma, vdc = 0.8, 400.0
    mf = fc / fm

    t = np.linspace(0, 2 / fm, 4000)
    vm = ma * np.sin(2 * np.pi * fm * t)
    phase = np.mod(fc * t, 1.0)
    tri = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)
    gate = (vm > tri).astype(float)
    vo = vdc * (2 * gate - 1)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.0, 4.6), sharex=True, gridspec_kw={"height_ratios": [1.15, 1]}
    )

    ax1.plot(t * 1000, vm, color=PRIMARY, linewidth=1.5, label="调制波 $v_m$")
    ax1.plot(t * 1000, tri, color=OKABE_ITO["orange"], linewidth=0.9, label="三角载波 $v_c$")
    ax1.axhline(0, color=OKABE_ITO["grey"], linewidth=0.6)
    ax1.set_ylabel("归一化电压")
    ax1.set_title("SPWM：调制波与载波的交点决定开关时刻")
    ax1.set_ylim(-1.15, 1.15)
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="upper right", ncol=2)

    ax2.plot(t * 1000, vo, color=SECONDARY, linewidth=1.0)
    ax2.plot(t * 1000, ma * vdc * np.sin(2 * np.pi * fm * t), color=PRIMARY,
             linestyle="--", linewidth=1.2, label="基波 $m_aV_{dc}\\sin\\omega t$")
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("$v_o$ (V)")
    ax2.set_ylim(-1.1 * vdc, 1.1 * vdc)
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.22", "spwm", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.22）：分类、半桥、谐波、PWM 与三相
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyBboxPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, point, save, timing


def _inv_classify(output_dir: Path | None) -> Path:
    """逆变器分类：按直流侧、按输出波形、按拓扑三张卡片。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=3.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")

    columns = [
        (0.25, 3.65, "按直流侧"),
        (4.15, 3.65, "按输出波形"),
        (8.05, 3.7, "按拓扑"),
    ]
    for x0, w, title in columns:
        ax.add_patch(Rectangle((x0, 0.25), w, 5.45, facecolor="#F7FAFC",
                               edgecolor=PRIMARY, lw=1.2))
        ax.add_patch(Rectangle((x0, 4.95), w, 0.75, facecolor="#EAF2F8",
                               edgecolor=PRIMARY, lw=1.0))
        ax.text(x0 + w / 2, 5.32, title, ha="center", va="center",
                fontsize=10, color=PRIMARY)

    def small_box(x, y, w, h, lines, edge=PRIMARY, fc="#FFFFFF"):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor=fc, edgecolor=edge, lw=1.0))
        for k, line in enumerate(lines):
            ax.text(x + w / 2, y + h - (k + 1) * h / (len(lines) + 1),
                    line, ha="center", va="center", fontsize=8.5,
                    color="#222222")

    small_box(0.5, 3.25, 3.15, 1.4,
              ["电压型 VSI", "直流侧并联大电容", "维持电压恒定"], edge=PRIMARY, fc="#EAF2F8")
    small_box(0.5, 1.35, 3.15, 1.4,
              ["电流型 CSI", "直流侧串联大电感", "维持电流恒定"], edge=SKY, fc="#F2F8FC")

    # 三种输出波形示意
    xs = np.linspace(4.45, 6.15, 400)
    wave_y = [4.1, 2.75, 1.4]
    amp = 0.32
    ax.plot(xs, wave_y[0] + amp * np.sign(np.sin(2 * np.pi * (xs - 4.45) / 0.85)),
            color=PRIMARY, lw=1.4)
    ax.text(6.35, wave_y[0], "方波\n50% 占空比", fontsize=8.2, va="center")

    alpha = np.deg2rad(30)
    ph = np.mod(2 * np.pi * (xs - 4.45) / 0.85, 2 * np.pi)
    quasi = np.where((ph >= alpha) & (ph < np.pi - alpha), 1.0,
                     np.where((ph >= np.pi + alpha) & (ph < 2 * np.pi - alpha), -1.0, 0.0))
    ax.plot(xs, wave_y[1] + amp * quasi, color=SECONDARY, lw=1.4)
    ax.text(6.35, wave_y[1], "阶梯波\n多电平叠加", fontsize=8.2, va="center")

    ax.plot(xs, wave_y[2] + amp * np.sin(2 * np.pi * (xs - 4.45) / 0.85),
            color=GREEN, lw=1.4)
    ax.text(6.35, wave_y[2], "正弦波\nPWM 调制", fontsize=8.2, va="center")

    topo = ["半桥（2 管）", "全桥 / H 桥（4 管）", "推挽（2 管 + 中心抽头）", "多电平（电容/二极管钳位）"]
    for k, name in enumerate(topo):
        small_box(8.3, 4.0 - k * 1.0, 3.2, 0.78, [name], edge=ORANGE, fc="#FFF9EE")

    ax.set_title("逆变器分类：看直流侧、看输出波形、看拓扑", fontsize=11)
    return save(fig, "2.22", "inv-classify", output_dir)


def _inv_half_bridge(output_dir: Path | None) -> Path:
    """半桥电路（S1、S2、C1、C2，中点为参考）与输出 ±Vdc/2 方波。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.5)

    def hb(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 5)).label("$V_{dc}$")
        d += elm.Line().at((0, 5)).to((4, 5))
        d += elm.Line().at((0, 0)).to((4, 0))
        d += elm.Capacitor().at((1.6, 5)).down().to((1.6, 2.5)).label("$C_1$")
        d += elm.Capacitor().at((1.6, 2.5)).down().to((1.6, 0)).label("$C_2$")
        d += elm.Dot().at((1.6, 2.5))
        d += elm.Label().at((1.35, 2.05)).label("O", fontsize=11)
        d += elm.Switch().at((4, 5)).down().to((4, 2.5))
        d += elm.Switch().at((4, 2.5)).down().to((4, 0))
        d += elm.Dot().at((4, 2.5))
        d += elm.Resistor().at((1.6, 2.5)).right().to((4, 2.5)).label("负载", loc="bottom")
        d += elm.Label().at((4.45, 4.0)).label("$S_1$")
        d += elm.Label().at((4.45, 1.1)).label("$S_2$")

    circuit(ax1, hb)
    ax1.set_title("半桥：两管 + 两电容，电容中点为参考", fontsize=10)

    vdc = 400.0
    t = np.linspace(0, 40, 2000)
    vo = (vdc / 2) * np.sign(np.sin(2 * np.pi * t / 20.0))
    ax2.plot(t, vo, color=PRIMARY, lw=1.6)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axhline(vdc / 2, color=GREY, ls=":", lw=0.8)
    ax2.axhline(-vdc / 2, color=GREY, ls=":", lw=0.8)
    ax2.text(39.5, 225, "$+V_{dc}/2=+200$ V", ha="right", fontsize=8.5, color=PRIMARY)
    ax2.text(39.5, -265, "$-V_{dc}/2=-200$ V", ha="right", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(0, 40)
    ax2.set_ylim(-300, 300)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("$v_o$ (V)")
    ax2.set_title("$S_1$ 通输出 +200 V，$S_2$ 通输出 -200 V", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "2.22", "inv-half-bridge", output_dir)


def _inv_half_bridge_timing(output_dir: Path | None) -> Path:
    """互补驱动与死区：先断后通，死区里两管都关断。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.0)
    td = 0.25
    s1, s2 = [], []
    for k in range(2):
        t0 = 4.0 * k
        s1 += [(t0, t0 + 2 - td, 1), (t0 + 2 - td, t0 + 4, 0)]
        s2 += [(t0, t0 + 2, 0), (t0 + 2, t0 + 4 - td, 1), (t0 + 4 - td, t0 + 4, 0)]

    def vo_fn(t):
        phase = np.mod(t, 4.0)
        out = np.zeros_like(t)
        out[(phase >= 0) & (phase < 2 - td)] = 1.0
        out[(phase >= 2) & (phase < 4 - td)] = -1.0
        return out

    rows = [
        {"name": "$S_1$", "kind": "levels", "levels": s1, "color": PRIMARY},
        {"name": "$S_2$", "kind": "levels", "levels": s2, "color": SECONDARY},
        {"name": "$v_o$", "kind": "analog", "fn": vo_fn, "ylim": (-1, 1), "color": GREEN,
         "xlabel": "时间（示意）"},
    ]
    phases = [(0, 2, "$S_1$ 通"), (2, 4, "$S_2$ 通"),
              (4, 6, "$S_1$ 通"), (6, 8, "$S_2$ 通")]
    marks = [(2 - td / 2, "死区 $t_d$"), (4 - td / 2, "死区 $t_d$")]
    timing(ax, rows, t_max=8.0, phases=phases, marks=marks)
    ax.set_title("互补驱动：先断后通，死区里两管都关断（防上下管直通）", fontsize=10)
    return save(fig, "2.22", "inv-half-bridge-timing", output_dir)


def _inv_square_fourier(output_dir: Path | None) -> Path:
    """方波由基波与奇次谐波叠加逼近；谐波幅值按 1/n 衰减，THD 48.4%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6)
    vdc, f = 400.0, 50.0
    t = np.linspace(0, 2 / f, 1600)
    wt = 2 * np.pi * f * t

    def partial(nmax):
        y = np.zeros_like(t)
        for n in range(1, nmax + 1, 2):
            y += np.sin(n * wt) / n
        return (2 * vdc / np.pi) * y

    ax1.plot(t * 1000, np.where(np.sin(wt) >= 0, 1, -1) * vdc / 2,
             color=GREY, lw=1.0, ls=":", label="目标方波 $\\pm V_{dc}/2$")
    ax1.plot(t * 1000, partial(1), color=SKY, lw=1.3, ls="--", label="基波")
    ax1.plot(t * 1000, partial(3), color=GREEN, lw=1.3, ls="-.", label="+ 3 次")
    ax1.plot(t * 1000, partial(5), color=ORANGE, lw=1.3, label="+ 5 次")
    ax1.plot(t * 1000, partial(9), color=PRIMARY, lw=1.5, label="+ 7、9 次")
    ax1.set_xlim(0, 40)
    ax1.set_ylim(-280, 420)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("$v_o$ (V)")
    ax1.set_title("(a) 叠加奇次谐波逐步逼近方波", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper center", ncol=3, fontsize=7, frameon=False)

    orders = np.arange(1, 12, 2)
    amps = 2 * vdc / (np.pi * orders)
    colors = [PRIMARY] + [SKY] * (len(orders) - 1)
    ax2.bar(orders, amps, width=0.7, color=colors)
    for n, a in zip(orders, amps):
        ax2.text(n, a + 5, "%.1f" % a, ha="center", fontsize=7.5, color="#333333")
    ax2.text(0.97, 0.95, "基波 $0.637V_{dc}$ = 254.6 V\nTHD = 48.4%",
             transform=ax2.transAxes, ha="right", va="top", fontsize=8.5,
             color=PRIMARY, bbox=dict(boxstyle="round", facecolor="white",
                                      edgecolor=GREY, alpha=0.95))
    ax2.set_xlim(0, 12.5)
    ax2.set_ylim(0, 300)
    ax2.set_xticks(orders)
    ax2.set_xlabel("谐波次数 n")
    ax2.set_ylabel("幅值 (V)")
    ax2.set_title("(b) 只有奇次谐波，幅值按 1/n 衰减", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "2.22", "inv-square-fourier", output_dir)


def _inv_example_400v(output_dir: Path | None) -> Path:
    """算一遍：Vdc=400 V 半桥，输出 ±200 V，基波峰值 254.6 V、有效值 180 V、THD 48.4%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.5)
    vdc, f = 400.0, 50.0
    v1 = 2 * vdc / np.pi
    t = np.linspace(0, 40, 1600)
    wt = 2 * np.pi * f * t * 1e-3
    vo = np.where(np.sin(wt) >= 0, vdc / 2, -vdc / 2)
    ax1.plot(t, vo, color=PRIMARY, lw=1.4, label="方波 $\\pm$200 V")
    ax1.plot(t, v1 * np.sin(wt), color=SECONDARY, lw=1.8, ls="--",
             label="基波 $254.6\\sin\\omega t$")
    ax1.axhline(0, color=GREY, lw=0.7)
    ax1.plot([5], [v1], "o", color=SECONDARY, ms=5)
    ax1.annotate("基波峰值 254.6 V", xy=(5, v1), xytext=(9, 300), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(39.5, -285, "基波有效值 = 254.6 / $\\sqrt{2}$ = 180 V",
             ha="right", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(0, 40)
    ax1.set_ylim(-320, 350)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("$v_o$ (V)")
    ax1.set_title("(a) 方波与基波（$V_{dc}$=400 V 半桥）", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", fontsize=7.5, frameon=False)

    names = ["方波峰值", "基波峰值", "基波有效值"]
    vals = [vdc / 2, v1, v1 / np.sqrt(2)]
    colors = [PRIMARY, SECONDARY, GREEN]
    ax2.bar(names, vals, color=colors, width=0.55)
    for x, val in enumerate(vals):
        ax2.text(x, val + 8, "%.1f V" % val, ha="center", fontsize=8.5)
    ax2.axhline(vdc / 2, color=GREY, ls=":", lw=1.0)
    ax2.text(0.02, 0.92, "虚线 = 方波峰值 200 V", transform=ax2.transAxes,
             fontsize=8, color=GREY)
    ax2.set_ylim(0, 320)
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("(b) 三个关键数值：180 V < 200 V 合理", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "2.22", "inv-example-400v", output_dir)


def _gate_levels(t_ms, gate):
    """把 0/1 采样序列转成 timing 原语需要的 levels 列表。"""
    levels = []
    start = float(t_ms[0])
    cur = int(gate[0])
    for i in range(1, len(t_ms)):
        g = int(gate[i])
        if g != cur:
            levels.append((start, float(t_ms[i]), cur))
            start = float(t_ms[i])
            cur = g
    levels.append((start, float(t_ms[-1]), cur))
    return levels


def _inv_bipolar_unipolar(output_dir: Path | None) -> Path:
    """双极性 vs 单极性 PWM：S1-S4 驱动信号与输出电压对照。"""
    fig, (ax_b, ax_u) = panel_grid(2, width=4.0, height=4.7)
    fm, fc, ma, vdc = 50.0, 500.0, 0.8, 400.0
    t_ms = np.linspace(0, 20, 4000)
    t_s = t_ms * 1e-3
    vm = ma * np.sin(2 * np.pi * fm * t_s)
    phase = np.mod(fc * t_s, 1.0)
    tri = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)

    gate_b = vm > tri
    rows_b = [
        {"name": "$S_1,S_4$", "kind": "levels", "levels": _gate_levels(t_ms, gate_b), "color": PRIMARY},
        {"name": "$S_2,S_3$", "kind": "levels", "levels": _gate_levels(t_ms, ~gate_b), "color": SECONDARY},
        {"name": "$v_o$", "kind": "analog",
         "fn": lambda t: vdc * (2 * (ma * np.sin(2 * np.pi * fm * t * 1e-3) >
                                    np.where(np.mod(fc * t * 1e-3, 1.0) < 0.5,
                                             -1 + 4 * np.mod(fc * t * 1e-3, 1.0),
                                             3 - 4 * np.mod(fc * t * 1e-3, 1.0))).astype(float) - 1),
         "ylim": (-vdc, vdc), "color": GREEN, "xlabel": "时间 (ms)"},
    ]
    timing(ax_b, rows_b, t_max=20.0,
           phases=[(0, 10, "正半周"), (10, 20, "负半周")])
    ax_b.set_title("双极性 PWM：$v_o$ 在 $\\pm V_{dc}$ 间翻转", fontsize=10)

    s1 = np.where(t_ms < 10.0, 1, 0)
    s2 = np.where(t_ms >= 10.0, 1, 0)
    s4 = np.where(t_ms < 10.0, (vm > tri).astype(int), 0)
    s3 = np.where(t_ms >= 10.0, ((-vm) > tri).astype(int), 0)
    rows_u = [
        {"name": "$S_1$", "kind": "levels", "levels": _gate_levels(t_ms, s1), "color": PRIMARY},
        {"name": "$S_4$", "kind": "levels", "levels": _gate_levels(t_ms, s4), "color": SKY},
        {"name": "$S_2$", "kind": "levels", "levels": _gate_levels(t_ms, s2), "color": SECONDARY},
        {"name": "$S_3$", "kind": "levels", "levels": _gate_levels(t_ms, s3), "color": ORANGE},
        {"name": "$v_o$", "kind": "analog",
         "fn": lambda t: vdc * np.where(
             t < 10.0,
             (ma * np.sin(2 * np.pi * fm * t * 1e-3) >
              np.where(np.mod(fc * t * 1e-3, 1.0) < 0.5,
                       -1 + 4 * np.mod(fc * t * 1e-3, 1.0),
                       3 - 4 * np.mod(fc * t * 1e-3, 1.0))).astype(float),
             -((-ma * np.sin(2 * np.pi * fm * t * 1e-3)) >
               np.where(np.mod(fc * t * 1e-3, 1.0) < 0.5,
                        -1 + 4 * np.mod(fc * t * 1e-3, 1.0),
                        3 - 4 * np.mod(fc * t * 1e-3, 1.0))).astype(float)),
         "ylim": (-vdc, vdc), "color": GREEN, "xlabel": "时间 (ms)"},
    ]
    timing(ax_u, rows_u, t_max=20.0,
           phases=[(0, 10, "正半周"), (10, 20, "负半周")])
    ax_u.set_title("单极性 PWM：$v_o$ 为 0 / $\\pm V_{dc}$ 三电平", fontsize=10)
    return save(fig, "2.22", "inv-bipolar-unipolar", output_dir)


def _inv_hb_fb_compare(output_dir: Path | None) -> Path:
    """半桥 vs 全桥：输出幅值翻倍，但器件电压应力不变。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=3.3, width_ratios=[1.0, 1.25])
    vdc = 400.0
    ax1.bar(["半桥", "全桥"], [vdc / 2, vdc], color=[SKY, PRIMARY], width=0.5)
    ax1.text(0, vdc / 2 + 12, "$\\pm$200 V", ha="center", fontsize=9)
    ax1.text(1, vdc + 12, "$\\pm$400 V", ha="center", fontsize=9)
    ax1.axhline(vdc, color=SECONDARY, ls="--", lw=1.0)
    ax1.text(0.02, 0.94, "虚线：器件耐压 $V_{dc}$=400 V\n两者相同", transform=ax1.transAxes,
             ha="left", va="top", fontsize=7.5, color=SECONDARY)
    ax1.set_ylim(0, 520)
    ax1.set_ylabel("输出电压幅值 (V)")
    ax1.set_title("(a) 输出幅值（$V_{dc}$=400 V）", fontsize=10)
    ax1.grid(True, axis="y", ls="--")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    rows = [
        ("特性", "半桥", "全桥"),
        ("开关管数量", "2", "4"),
        ("输出电压幅值", "$\\pm V_{dc}/2$", "$\\pm V_{dc}$"),
        ("直流侧电容", "需要 2 个", "只需 1 个"),
        ("器件电压应力", "$V_{dc}$", "$V_{dc}$"),
        ("功率等级", "中小功率", "中高功率"),
    ]
    xs = [0.25, 3.55, 6.75]
    top = 5.9
    rh = 0.82
    for r, (a, b, c) in enumerate(rows):
        y = top - (r + 1) * rh
        if r == 0:
            ax2.add_patch(Rectangle((0.1, y), 9.8, rh, facecolor="#EAF2F8",
                                    edgecolor="none"))
        elif r % 2 == 0:
            ax2.add_patch(Rectangle((0.1, y), 9.8, rh, facecolor="#F7F7F7",
                                    edgecolor="none"))
        ax2.text(xs[0], y + rh / 2, a, ha="left", va="center", fontsize=8.8)
        ax2.text(xs[1], y + rh / 2, b, ha="center", va="center", fontsize=8.8)
        ax2.text(xs[2], y + rh / 2, c, ha="center", va="center", fontsize=8.8)
    ax2.set_title("(b) 结构差异对照", fontsize=10)
    return save(fig, "2.22", "inv-hb-fb-compare", output_dir)


def _inv_waveforms(output_dir: Path | None) -> Path:
    """方波、准方波与正弦波三种输出波形对比。"""
    fig, axes = panel_grid(3, ncols=1, width=6.8, height=1.9)
    vdc, f = 400.0, 50.0
    t = np.linspace(0, 40, 1600)
    wt = 2 * np.pi * f * t * 1e-3
    alpha = np.deg2rad(30)

    sq = vdc * np.sign(np.sin(wt))
    ph = np.mod(wt, 2 * np.pi)
    quasi = np.where((ph >= alpha) & (ph < np.pi - alpha), vdc,
                     np.where((ph >= np.pi + alpha) & (ph < 2 * np.pi - alpha), -vdc, 0.0))
    sine = 311.0 * np.sin(wt)

    specs = [
        (sq, "方波：THD 48.4%，只适合阻性加热等要求不高的负载", PRIMARY),
        (quasi, "准方波（三级电平）：插入零电平削弱低次谐波", SECONDARY),
        (sine, "正弦波（PWM + 滤波）：THD < 3%，可带电机与精密负载", GREEN),
    ]
    for ax, (y, title, color) in zip(axes, specs):
        ax.plot(t, y, color=color, lw=1.5)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(0, 40)
        ax.set_ylim(-470, 470)
        ax.set_ylabel("电压 (V)")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")
    axes[-1].set_xlabel("时间 (ms)")
    return save(fig, "2.22", "inv-waveforms", output_dir)


def _inv_quasi_square(output_dir: Path | None) -> Path:
    """准方波三级电平与零电平角 alpha；alpha=30° 可消掉 3 次谐波。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.5)
    vdc, f = 400.0, 50.0
    t = np.linspace(0, 40, 1600)
    wt = 2 * np.pi * f * t * 1e-3
    alpha = np.deg2rad(30)
    ph = np.mod(wt, 2 * np.pi)
    vo = np.where((ph >= alpha) & (ph < np.pi - alpha), vdc,
                  np.where((ph >= np.pi + alpha) & (ph < 2 * np.pi - alpha), -vdc, 0.0))
    ax1.plot(t, vo, color=PRIMARY, lw=1.6)
    ax1.axhline(0, color=GREY, lw=0.7)
    ax1.axvline(alpha / (2 * np.pi) * 20, color=ORANGE, ls="--", lw=0.9)
    ax1.axvline((np.pi - alpha) / (2 * np.pi) * 20, color=ORANGE, ls="--", lw=0.9)
    ax1.annotate("零电平角 $\\alpha$", xy=(alpha / (2 * np.pi) * 20, 0),
                 xytext=(1.0, 300), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.text(5.0, 430, "$+V_{dc}$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(15.0, -455, "$-V_{dc}$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(0, 40)
    ax1.set_ylim(-480, 480)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("$v_o$ (V)")
    ax1.set_title("(a) 准方波：在方波中插入零电平（$\\alpha=30^\\circ$）", fontsize=10)
    ax1.grid(True, ls="--")

    orders = np.arange(1, 12, 2)
    a0 = 4 * vdc / (np.pi * orders)
    a30 = np.abs(a0 * np.cos(orders * alpha))
    x = np.arange(len(orders))
    ax2.bar(x - 0.18, a0, width=0.36, color=SKY, label="$\\alpha=0$（方波）")
    ax2.bar(x + 0.18, a30, width=0.36, color=SECONDARY, label="$\\alpha=30^\\circ$")
    ax2.annotate("3 次 = 0\n9 次 = 0", xy=(1 + 0.18, 2), xytext=(1.6, 330),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(n) for n in orders])
    ax2.set_xlabel("谐波次数 n")
    ax2.set_ylabel("谐波幅值 (V)")
    ax2.set_ylim(0, 560)
    ax2.set_title("(b) 幅值 $\\propto \\cos(n\\alpha)$：选 $\\alpha$ 消特定谐波", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(loc="upper right", fontsize=8, frameon=False)
    return save(fig, "2.22", "inv-quasi-square", output_dir)


def _inv_three_phase(output_dir: Path | None) -> Path:
    """三相逆变：三桥臂六管电路 + 三相相电压/线电压波形。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.0, 4.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.3])
    ax_c = fig.add_subplot(gs[:, 0])
    ax_p = fig.add_subplot(gs[0, 1])
    ax_l = fig.add_subplot(gs[1, 1], sharex=ax_p)

    def tp(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 5)).label("$V_{dc}$")
        d += elm.Line().at((0, 5)).to((7.4, 5))
        d += elm.Line().at((0, 0)).to((7.4, 0))
        for i, x in enumerate((2.1, 4.2, 6.3)):
            d += elm.Switch().at((x, 5)).down().to((x, 2.5))
            d += elm.Switch().at((x, 2.5)).down().to((x, 0))
            d += elm.Dot().at((x, 2.5))
            d += elm.Line().at((x, 2.5)).right().to((x + 0.75, 2.5))
            d += elm.Dot().at((x + 0.75, 2.5))
            d += elm.Label().at((x + 0.98, 2.5)).label("ABC"[i], fontsize=12)
            d += elm.Label().at((x - 0.42, 4.05)).label("S%d" % (2 * i + 1))
            d += elm.Label().at((x - 0.42, 1.0)).label("S%d" % (2 * i + 2))

    circuit(ax_c, tp)
    ax_c.set_title("三桥臂六管：三个半桥输出 A、B、C", fontsize=10)

    t = np.linspace(0, 40, 1600)
    wt = 2 * np.pi * 50 * t * 1e-3
    va = np.sin(wt)
    vb = np.sin(wt - 2 * np.pi / 3)
    vc = np.sin(wt + 2 * np.pi / 3)
    ax_p.plot(t, va, color=PRIMARY, lw=1.4, label="$v_{AN}$")
    ax_p.plot(t, vb, color=SECONDARY, lw=1.4, label="$v_{BN}$")
    ax_p.plot(t, vc, color=GREEN, lw=1.4, label="$v_{CN}$")
    ax_p.axhline(0, color=GREY, lw=0.7)
    ax_p.text(39.5, -1.38, "三相互差 $120^\\circ$", ha="right", fontsize=8.5, color="#333333")
    ax_p.set_ylim(-1.6, 1.5)
    ax_p.set_ylabel("相电压（归一化）")
    ax_p.set_title("(a) 三相相电压 $v_{AN}$、$v_{BN}$、$v_{CN}$", fontsize=10)
    ax_p.grid(True, ls="--")
    ax_p.legend(loc="upper right", ncol=3, fontsize=8, frameon=False)
    plt.setp(ax_p.get_xticklabels(), visible=False)

    vab = np.sqrt(3) * np.sin(wt + np.pi / 6)
    ax_l.plot(t, va, color=PRIMARY, lw=1.4, ls="--", label="$v_{AN}$")
    ax_l.plot(t, vab, color=ORANGE, lw=1.6, label="$v_{AB}=v_{AN}-v_{BN}$")
    ax_l.axhline(0, color=GREY, lw=0.7)
    ax_l.axvline(5.0, color=GREY, ls=":", lw=0.9)
    ax_l.axvline(3.333, color=ORANGE, ls=":", lw=0.9)
    ax_l.annotate("幅值 $\\sqrt{3}$ 倍\n超前 $30^\\circ$", xy=(3.333, np.sqrt(3)),
                  xytext=(12.0, 1.25), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_l.set_xlim(0, 40)
    ax_l.set_ylim(-2.0, 2.0)
    ax_l.set_xlabel("时间 (ms)")
    ax_l.set_ylabel("电压（归一化）")
    ax_l.set_title("(b) 线电压 $v_{AB}$：$\\sqrt{3}$ 倍幅值、超前 $30^\\circ$", fontsize=10)
    ax_l.grid(True, ls="--")
    ax_l.legend(loc="upper right", fontsize=8, frameon=False)

    fig.tight_layout()
    return save(fig, "2.22", "inv-three-phase", output_dir)


def _inv_spwm_modulator(output_dir: Path | None) -> Path:
    """SPWM 调制器：正弦调制波与三角载波比较，得到宽度按正弦变化的脉冲。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    def box(x, y, w, h, text, edge=PRIMARY, fc="#EAF2F8"):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.12",
                                    facecolor=fc, edgecolor=edge, lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=9, color="#222222")

    box(0.2, 3.0, 1.6, 0.85, "正弦调制波\n$v_m(t)$", edge=ORANGE, fc="#FFF4E0")
    box(0.2, 0.95, 1.6, 0.85, "三角载波\n$v_c(t)$", edge=ORANGE, fc="#FFF4E0")
    box(2.35, 1.85, 1.55, 1.1, "比较器\n$v_m > v_c$ ?", edge=PRIMARY)
    box(4.35, 1.85, 1.25, 1.1, "驱动电路", edge=PRIMARY)
    box(6.0, 1.85, 1.5, 1.1, "全桥\n$V_{dc}$", edge=SECONDARY, fc="#FDEDE6")
    box(7.95, 1.85, 1.25, 1.1, "LC 滤波", edge=PRIMARY)
    box(9.6, 1.85, 1.65, 1.1, "负载\n$v_o$", edge=GREEN, fc="#E8F5EE")

    arrow(ax, (1.8, 3.42), (2.35, 2.62), color=ORANGE)
    arrow(ax, (1.8, 1.38), (2.35, 2.18), color=ORANGE)
    arrow(ax, (3.9, 2.4), (4.35, 2.4), color=PRIMARY)
    ax.text(4.125, 3.12, "PWM 脉冲", ha="center", va="bottom", fontsize=8, color=PRIMARY)
    arrow(ax, (5.6, 2.4), (6.0, 2.4), color=PRIMARY)
    arrow(ax, (7.5, 2.4), (7.95, 2.4), color=PRIMARY)
    arrow(ax, (9.2, 2.4), (9.6, 2.4), color=PRIMARY)

    ax.text(6.0, 0.45,
            "交点决定开关：$v_m>v_c$ 时上管导通，输出 $+V_{dc}$；反之输出 $-V_{dc}$",
            ha="center", fontsize=9.5, color="#333333")
    ax.set_title("SPWM 调制器：正弦波与三角波比较，得到宽度按正弦变化的脉冲", fontsize=10.5)
    return save(fig, "2.22", "inv-spwm-modulator", output_dir)


def _inv_ma_curve(output_dir: Path | None) -> Path:
    """基波幅值随调制比：线性区斜率 Vdc，过调制后饱和到 4Vdc/pi。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    ma = np.linspace(0, 3.2, 600)
    y = np.zeros_like(ma)
    for i, m in enumerate(ma):
        if m <= 1:
            y[i] = m
        else:
            thc = np.arcsin(1 / m)
            integral = m * (thc / 2 - np.sin(2 * thc) / 4) + np.cos(thc)
            y[i] = (4 / np.pi) * integral
    ax.axvspan(0, 1, color=SKY, alpha=0.10)
    ax.axvspan(1, 3.2, color=ORANGE, alpha=0.10)
    ax.plot(ma, y, color=PRIMARY, lw=2.0)
    ax.axvline(1, color=GREY, ls="--", lw=1.0)
    ax.axhline(4 / np.pi, color=SECONDARY, ls="--", lw=1.0)
    ax.text(0.30, 1.02, "线性区\n$V_{o1}=m_aV_{dc}$", ha="left", fontsize=9, color=PRIMARY)
    ax.text(2.15, 0.98, "过调制区\n$V_{dc}<V_{o1}<4V_{dc}/\\pi$", ha="center", fontsize=9, color=ORANGE)
    ax.text(3.15, 4 / np.pi + 0.05, "$4V_{dc}/\\pi\\approx1.273V_{dc}$",
            ha="right", fontsize=8.5, color=SECONDARY)
    point(ax, 0.8, 0.8, "$m_a$=0.8 时 $V_{o1}=0.8V_{dc}$", dx=12, dy=-34, color=GREEN)
    ax.set_xlim(0, 3.2)
    ax.set_ylim(0, 1.45)
    ax.set_xlabel("调制比 $m_a$")
    ax.set_ylabel("$V_{o1}/V_{dc}$")
    ax.set_title("基波幅值随调制比：线性上升 $\\to$ 过调制 $\\to$ 方波饱和", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "2.22", "inv-ma-curve", output_dir)


def _inv_applications(output_dir: Path | None) -> Path:
    """逆变器的四个典型应用：UPS、变频器、光伏逆变器、电动汽车。"""
    fig, axes = panel_grid(4, ncols=2, width=3.9, height=2.0)
    chains = [
        ("UPS（不间断电源）", ["市电 AC", "整流", "电池母线", "逆变", "负载 AC"], 3),
        ("变频器 VFD", ["电网 AC", "整流", "直流母线", "逆变", "三相电机"], 3),
        ("光伏逆变器", ["光伏阵列", "MPPT 升压", "逆变", "滤波并网", "电网 AC"], 2),
        ("电动汽车牵引", ["动力电池", "直流母线", "牵引逆变", "三相电机", "车轮"], 2),
    ]
    for ax, (title, nodes, hot) in zip(axes, chains):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 3.4)
        ax.axis("off")
        bw, gap = 1.72, 0.28
        x0 = 0.15
        y0, bh = 1.15, 1.0
        for k, name in enumerate(nodes):
            x = x0 + k * (bw + gap)
            fc = "#FFF4E0" if k == hot else "#EAF2F8"
            edge = ORANGE if k == hot else PRIMARY
            ax.add_patch(FancyBboxPatch((x, y0), bw, bh,
                                        boxstyle="round,pad=0.02,rounding_size=0.08",
                                        facecolor=fc, edgecolor=edge, lw=1.0))
            ax.text(x + bw / 2, y0 + bh / 2, name, ha="center", va="center",
                    fontsize=7.2, color="#222222")
            if k < len(nodes) - 1:
                arrow(ax, (x + bw, y0 + bh / 2), (x + bw + gap, y0 + bh / 2),
                      color="#333333", lw=1.1)
        ax.set_title(title, fontsize=9.5)
    return save(fig, "2.22", "inv-applications", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _full_bridge(output_dir),
        _spwm(output_dir),
        _inv_classify(output_dir),
        _inv_half_bridge(output_dir),
        _inv_half_bridge_timing(output_dir),
        _inv_square_fourier(output_dir),
        _inv_example_400v(output_dir),
        _inv_bipolar_unipolar(output_dir),
        _inv_hb_fb_compare(output_dir),
        _inv_waveforms(output_dir),
        _inv_quasi_square(output_dir),
        _inv_three_phase(output_dir),
        _inv_spwm_modulator(output_dir),
        _inv_ma_curve(output_dir),
        _inv_applications(output_dir),
    ]
