"""4.32 开关电容电路：两相时钟与电荷转移、等效电阻、非理想误差。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, point, save, timing

CHAPTERS = ["4.32"]


def _clock(ax):
    t = np.linspace(0, 4, 4000)
    period = 1.0
    phi1 = ((t % period) < 0.4).astype(float)
    phi2 = (((t % period) >= 0.5) & ((t % period) < 0.9)).astype(float)

    ax.step(t, phi1 + 1.35, where="post", color=PRIMARY, lw=1.8)
    ax.step(t, phi2, where="post", color=SECONDARY, lw=1.8)
    ax.text(0.12, 2.44, "$\\phi_1$", fontsize=10, color=PRIMARY)
    ax.text(0.65, 1.12, "$\\phi_2$", fontsize=10, color=SECONDARY)
    ax.text(0.05, 0.55, "非交叠间隙", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 4)
    ax.set_ylim(-0.15, 2.6)
    ax.set_yticks([0, 1, 1.35, 2.35])
    ax.set_yticklabels(["0", "1", "0", "1"])
    ax.set_xlabel("时间（周期 $T_s$）")
    ax.set_ylabel("时钟电平")
    ax.grid(True, ls="--")
    ax.set_title("两相非交叠时钟：先断后合", fontsize=10)


def _charge(ax):
    t = np.linspace(0, 3, 3000)
    period = 1.0
    phase = t % period
    current = np.where(phase < 0.05, 1.0, 0.0)
    current = current + np.where((phase > 0.5) & (phase < 0.55), -1.0, 0.0)

    ax.step(t, current, where="post", color=PRIMARY, lw=1.4)
    ax.fill_between(t, 0, current, step="post", color=PRIMARY, alpha=0.20)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.annotate("", xy=(0.5, 0.55), xytext=(0.02, 0.55),
                arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1})
    ax.text(0.24, 0.62, "$\\Delta Q=C\\Delta V$", fontsize=9, color=SECONDARY, ha="center")
    ax.text(0.6, -0.45, "每周期搬一次电荷", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_xlabel("时间（周期 $T_s$）")
    ax.set_ylabel("归一化电流")
    ax.grid(True, ls="--")
    ax.set_title("电荷转移形成电流脉冲，平均后等效为电阻", fontsize=10)


def _req(ax):
    fs = np.logspace(3, 7, 400)
    for cap, color in ((1e-12, PRIMARY), (10e-12, SECONDARY),
                       (20e-12, OKABE_ITO["orange"]), (100e-12, ACCENT)):
        ax.loglog(fs, 1 / (fs * cap), color=color, lw=1.9, label=f"C = {cap*1e12:g} pF")
    ax.plot([1e6], [5e4], "o", color=OKABE_ITO["orange"], ms=6)
    ax.annotate("1 MHz、20 pF → 50 kΩ", xy=(1e6, 5e4), xytext=(2.2e3, 2.2e4),
                fontsize=8.5, color=OKABE_ITO["orange"],
                arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 1.0})
    ax.set_xlabel("时钟频率 $f_s$ (Hz)")
    ax.set_ylabel("等效电阻 $R_{eq}$ (Ω)")
    ax.set_ylim(1e2, 1e9)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("$R_{eq}=1/(f_sC)$：调频率就是调电阻", fontsize=10)


def _settling(ax):
    t_ns = np.linspace(0, 80, 800)
    threshold = 2**-13
    for gbw, color in ((10e6, SECONDARY), (30e6, PRIMARY), (100e6, ACCENT)):
        tau_ns = 1e9 / (2 * np.pi * gbw)
        ax.semilogy(t_ns, np.exp(-t_ns / tau_ns), color=color, lw=1.8,
                    label=f"GBW = {gbw/1e6:.0f} MHz")
    ax.axhline(threshold, color=OKABE_ITO["grey"], ls="--", lw=1.1)
    ax.text(58, threshold * 1.3, "12 bit 半 LSB", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("归一化建立误差")
    ax.set_xlim(0, 80)
    ax.set_ylim(1e-6, 1.2)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("有限 GBW 决定建立时间", fontsize=10)


def _errors(ax):
    cap = np.logspace(np.log10(0.2e-12), np.log10(20e-12), 400)
    kt_c = np.sqrt(1.38e-23 * 300 / cap)
    injection = 50e-15 / cap

    ax.loglog(cap * 1e12, injection, color=SECONDARY, lw=1.9, label="电荷注入 $Q_{inj}/C$")
    ax.loglog(cap * 1e12, kt_c, color=PRIMARY, lw=1.9, label="kT/C 噪声（rms）")
    ax.axhline(2.0 / 4096, color=ACCENT, ls="--", lw=1.1)
    ax.text(0.22, 2.0 / 4096 * 1.35, "12 bit LSB（2 V 满量程）", fontsize=8.5, color=ACCENT)
    ax.text(1.3, 30e-3, "注入 ≈ 1/C", fontsize=8.5, color=SECONDARY)
    ax.text(3.0, 1.2e-4, "kT/C ∝ 1/√C", fontsize=8.5, color=PRIMARY)
    ax.set_xlabel("采样电容 $C$ (pF)")
    ax.set_ylabel("误差电压 (V)")
    ax.set_xlim(0.2, 20)
    ax.set_ylim(1e-6, 1)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("电容越大：注入误差降得快，kT/C 降得慢", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.32）：电路原理图、时序、曲线与算例配图
# ---------------------------------------------------------------------------


def _sc_resistor_principle(output_dir: Path | None) -> Path:
    """1.2 两相开关电容电阻：phi1 充电、phi2 把电荷送到输出（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.8, height=3.0)

    def draw(d, phase):
        d += elm.Dot(open=True).at((0, 2.0)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=(phase == 1)).at((0.4, 2.0)).right().length(0.8).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.5, 2.0))
        d += elm.Capacitor().at((1.5, 2.0)).down().length(0.7).label("$C$", loc="right")
        d += elm.Ground().at((1.5, 1.3))
        d += elm.Switch(nc=(phase == 2)).at((1.8, 2.0)).right().length(0.8).label("$\\phi_2$", loc="top")
        d += elm.Dot(open=True).at((2.9, 2.0)).label("$V_{out}$", loc="right")

    circuit(axes[0], lambda d: draw(d, 1))
    axes[0].set_ylim(0.1, 3.0)
    axes[0].text(1.45, 0.35, "$Q_1=C V_{in}$", ha="center", fontsize=10, color=PRIMARY)
    axes[0].set_title(r"$\phi_1$ 相位：$S_1$ 合，$C$ 充电", fontsize=10)

    circuit(axes[1], lambda d: draw(d, 2))
    axes[1].set_ylim(0.1, 3.0)
    axes[1].text(1.45, 0.35, r"$\Delta Q=C(V_{in}-V_{out})$", ha="center", fontsize=10, color=ORANGE)
    axes[1].set_title(r"$\phi_2$ 相位：$S_2$ 合，电荷送到输出", fontsize=10)
    return save(fig, "4.32", "sc-resistor-principle", output_dir)


def _sc_example_design(output_dir: Path | None) -> Path:
    """算一遍：R_eq=50 kΩ、f_s=1 MHz 反算 C=20 pF、ΔQ=20 pC、I_avg=20 μA。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4)

    fs = np.logspace(4, 8, 400)
    c_pf = 1 / (fs * 5e4) * 1e12
    ax1.loglog(fs, c_pf, color=PRIMARY, lw=1.9, label=r"$C=1/(f_sR_{eq})$")
    for f, c, col, txt, off in (
        (1e6, 20.0, ORANGE, "1 MHz, 20 pF", (8, 12)),
        (1e7, 2.0, GREEN, "10 MHz, 2 pF", (-8, -18)),
    ):
        ax1.plot([f], [c], "o", color=col, ms=6)
        ax1.annotate(txt, xy=(f, c), xytext=off, textcoords="offset points",
                     fontsize=8.5, color=col, ha="center")
    ax1.set_xlabel("时钟频率 $f_s$ (Hz)")
    ax1.set_ylabel("所需电容 $C$ (pF)")
    ax1.set_title(r"目标 $R_{eq}=50\ \mathrm{k}\Omega$：调频率比调电容省面积", fontsize=10)
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=8.5)

    t = np.linspace(0, 3, 3000)
    phase = t % 1.0
    i = np.where(phase < 0.05, 400.0, 0.0)
    ax2.step(t, i, where="post", color=PRIMARY, lw=1.5)
    ax2.fill_between(t, 0, i, step="post", color=PRIMARY, alpha=0.18)
    ax2.axhline(20, color=ORANGE, ls="--", lw=1.2, label=r"平均电流 $I_{avg}=20\ \mu$A")
    ax2.text(1.5, 340, "每 1 $\\mu$s 搬 20 pC\n（脉冲面积 = $\\Delta Q$）", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.set_xlabel("时间 ($\\mu$s)")
    ax2.set_ylabel("电流 ($\\mu$A)")
    ax2.set_xlim(0, 3)
    ax2.set_ylim(0, 460)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax2.set_title(r"$C=20$ pF、$f_s=1$ MHz：脉冲平均后是 20 $\mu$A", fontsize=10)
    return save(fig, "4.32", "sc-example-design", output_dir)


def _sc_series_parallel(output_dir: Path | None) -> Path:
    """2.1 串联型与并联型开关电容电阻（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.8, height=3.0)

    def series(d):
        d += elm.Dot(open=True).at((0, 2.3)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.35, 2.3)).right().length(0.75).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.4, 2.3))
        d += elm.Capacitor().at((1.65, 2.3)).right().length(0.8).label("$C$", loc="top")
        d += elm.Dot().at((2.75, 2.3))
        d += elm.Switch(nc=True).at((3.05, 2.3)).right().length(0.75).label("$\\phi_2$", loc="top")
        d += elm.Dot(open=True).at((4.1, 2.3)).label("$V_{out}$", loc="right")
        d += elm.Switch(nc=True).at((1.4, 2.3)).down().length(0.65)
        d += elm.Ground().at((1.4, 1.65))
        d += elm.Switch(nc=True).at((2.75, 2.3)).down().length(0.65)
        d += elm.Ground().at((2.75, 1.65))

    circuit(axes[0], series)
    axes[0].set_ylim(-0.45, 3.35)
    axes[0].text(1.15, 1.9, r"$\phi_2$", fontsize=9, ha="right")
    axes[0].text(3.0, 1.9, r"$\phi_1$", fontsize=9, ha="left")
    axes[0].text(2.05, 0.05, r"$\phi_1$: 左接 $V_{in}$、右接地；$\phi_2$: 左接地、右接 $V_{out}$",
                 ha="center", fontsize=8.5, color="#333333")
    axes[0].text(2.05, -0.3, r"$R_{eq}=1/(f_sC)$", ha="center", fontsize=10, color=PRIMARY)
    axes[0].set_title("(a) 串联型：电容在信号路径上", fontsize=10)

    def parallel(d):
        d += elm.Dot(open=True).at((0, 2.3)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.35, 2.3)).right().length(0.75).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.4, 2.3))
        d += elm.Line().at((1.4, 2.3)).to((1.65, 2.3))
        d += elm.Capacitor().at((1.65, 2.3)).right().length(1.0).label("$C_1$", loc="top")
        d += elm.Line().at((2.65, 2.3)).to((2.9, 2.3))
        d += elm.Line().at((1.4, 2.3)).down().length(0.8)
        d += elm.Capacitor().at((1.4, 1.5)).right().length(1.0).label("$C_2$", loc="bottom")
        d += elm.Line().at((2.4, 1.5)).right().to((2.9, 1.5))
        d += elm.Line().at((2.9, 1.5)).up().length(0.8)
        d += elm.Dot().at((2.9, 2.3))
        d += elm.Switch(nc=True).at((3.2, 2.3)).right().length(0.75).label("$\\phi_2$", loc="top")
        d += elm.Dot(open=True).at((4.1, 2.3)).label("$V_{out}$", loc="right")

    circuit(axes[1], parallel)
    axes[1].set_ylim(-0.45, 3.35)
    axes[1].text(2.15, 0.05, "两路并联：等效 2C，每周期搬更多电荷", ha="center", fontsize=8.5, color="#333333")
    axes[1].text(2.15, -0.3, r"$\to$ 等效电阻更低", ha="center", fontsize=10, color=ORANGE)
    axes[1].set_title("(b) 并联型：多路电容并排搬电荷", fontsize=10)
    return save(fig, "4.32", "sc-series-parallel", output_dir)


def _sc_integrator_schematic(output_dir: Path | None) -> Path:
    """2.2 开关电容积分器：phi1 采样、phi2 把电荷推入 C_f（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=5.6, height=3.4)

    def draw(ax, phase):
        def build(d):
            d += elm.Dot(open=True).at((0, 2.625)).label("$V_{in}$", loc="left")
            d += elm.Switch(nc=(phase == 1)).at((0.4, 2.625)).right().length(0.8).label("$\\phi_1$", loc="top")
            d += elm.Dot().at((1.5, 2.625))
            d += elm.Capacitor().at((1.75, 2.625)).right().length(0.8).label("$C$", loc="top")
            d += elm.Dot().at((3.2, 2.625))
            d += elm.Switch(nc=(phase == 1)).at((3.2, 2.625)).down().length(0.65)
            d += elm.Ground().at((3.2, 1.975))
            d += elm.Switch(nc=(phase == 2)).at((3.2, 2.625)).right().length(0.8).label("$\\phi_2$", loc="bottom")
            d += elm.Line().at((4.0, 2.625)).to((5.6, 2.625))
            d += elm.Switch(nc=(phase == 2)).at((1.5, 2.625)).down().length(0.65)
            d += elm.Ground().at((1.5, 1.975))
            d += elm.Opamp().at((5.6, 2.0))
            d += elm.Dot().at((5.6, 2.625))
            d += elm.Line().at((5.6, 1.375)).down().length(0.4)
            d += elm.Ground().at((5.6, 0.975))
            d += elm.Line().at((7.765, 2.0)).up().length(1.3)
            d += elm.Line().at((7.765, 3.3)).left().length(0.6)
            d += elm.Capacitor().at((7.165, 3.3)).left().length(1.0).label("$C_f$", loc="top")
            d += elm.Line().at((6.165, 3.3)).left().to((5.6, 3.3))
            d += elm.Line().at((5.6, 3.3)).down().length(0.675)
            d += elm.Dot(open=True).at((7.765, 2.0)).label("$V_{out}$", loc="right")

        circuit(ax, build)
        ax.text(1.3, 2.2, r"$\phi_2$", fontsize=9, ha="right")
        ax.text(3.72, 2.15, r"$\phi_1$", fontsize=9, ha="left")
        ax.text(2.35, 0.55, "$Q=C V_{in}$" if phase == 1 else r"$Q\to C_f$", fontsize=10,
                color=PRIMARY if phase == 1 else ORANGE)
        ax.text(4.95, 3.55, "虚地 0 V", fontsize=9, color=GREY)
        if phase == 2:
            ax.annotate("", xy=(4.75, 3.0), xytext=(2.45, 3.0),
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
        ax.set_title(r"$\phi_1$ 采样：$C$ 充到 $V_{in}$" if phase == 1
                     else r"$\phi_2$ 转移：电荷推入 $C_f$", fontsize=10)

    draw(axes[0], 1)
    draw(axes[1], 2)
    return save(fig, "4.32", "sc-integrator-schematic", output_dir)


def _sc_integrator_timing(output_dir: Path | None) -> Path:
    """2.2 积分器五条波形：采样保持、累加阶梯与 z^-1 延迟一拍。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)

    vals = np.array([1.0, 0.6, 1.2, 0.8])

    def vin_fn(t):
        return vals[np.clip(t.astype(int), 0, 3)]

    def vc_fn(t):
        idx = np.clip(t.astype(int), 0, 3)
        return np.where((t % 1.0) < 0.5, vals[idx], 0.0)

    steps = np.array([0.0, -0.5, -0.8, -1.4, -1.8])
    edges = np.array([0.0, 0.95, 1.95, 2.95, 3.95])

    def vout_fn(t):
        idx = np.searchsorted(edges, t, side="right") - 1
        return steps[np.clip(idx, 0, 4)]

    def pulse(intervals):
        levels = []
        cur = 0.0
        for a, b in intervals:
            if a > cur:
                levels.append((cur, a, 0))
            levels.append((a, b, 1))
            cur = b
        if cur < 4.0:
            levels.append((cur, 4.0, 0))
        return levels

    rows = [
        {"name": "$V_{in}$", "kind": "analog", "t0": 0, "t1": 4, "fn": vin_fn, "ylim": (0, 1.3), "color": PRIMARY},
        {"name": "$\\phi_1$", "kind": "levels",
         "levels": pulse([(0.05, 0.45), (1.05, 1.45), (2.05, 2.45), (3.05, 3.45)]), "color": PRIMARY},
        {"name": "$\\phi_2$", "kind": "levels",
         "levels": pulse([(0.55, 0.95), (1.55, 1.95), (2.55, 2.95), (3.55, 3.95)]), "color": SECONDARY},
        {"name": "$V_C$", "kind": "analog", "t0": 0, "t1": 4, "fn": vc_fn, "ylim": (0, 1.3), "color": ORANGE},
        {"name": "$V_{out}$", "kind": "analog", "t0": 0, "t1": 4, "fn": vout_fn, "ylim": (-2.0, 0.2), "color": GREEN},
    ]
    timing(ax, rows, t_max=4, marks=[(0.25, "采样"), (0.95, "转移输出")],
           phases=[(0, 1, "$T_s$ 第 1 拍"), (1, 2, "第 2 拍"), (2, 3, "第 3 拍"), (3, 4, "第 4 拍")],
           lane_h=1.0, level=0.32)
    ax.set_xlabel("时间（周期 $T_s$）")
    ax.set_title(r"积分器时序：每拍累加 $-(C/C_f)V_{in}$，比采样晚一拍（$z^{-1}$）", fontsize=10)
    return save(fig, "4.32", "sc-integrator-timing", output_dir)


def _sc_adder(output_dir: Path | None) -> Path:
    """2.3 多输入开关电容积分器（替换 ASCII 示意图）：加权求和。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)

    def build(d):
        ys = [3.6, 2.625, 1.65]
        for i, y in enumerate(ys, start=1):
            d += elm.Dot(open=True).at((0, y)).label(f"$V_{{in{i}}}$", loc="left")
            d += elm.Switch(nc=True).at((0.5, y)).right().length(0.7).label("$\\phi_1$", loc="top")
            d += elm.Capacitor().at((1.35, y)).right().length(0.9).label(f"$C_{i}$", loc="top")
            d += elm.Line().at((2.25, y)).to((4.2, y))
        d += elm.Line().at((4.2, 1.65)).to((4.2, 3.6))
        d += elm.Dot().at((4.2, 2.625))
        d += elm.Line().at((4.2, 2.625)).to((5.5, 2.625))
        d += elm.Opamp().at((5.5, 2.0))
        d += elm.Line().at((5.5, 1.375)).down().length(0.4)
        d += elm.Ground().at((5.5, 0.975))
        d += elm.Line().at((7.665, 2.0)).up().length(1.3)
        d += elm.Line().at((7.665, 3.3)).left().length(0.6)
        d += elm.Capacitor().at((7.065, 3.3)).left().length(1.0).label("$C_f$", loc="top")
        d += elm.Line().at((6.065, 3.3)).left().to((5.5, 3.3))
        d += elm.Line().at((5.5, 3.3)).down().length(0.675)
        d += elm.Dot().at((5.5, 2.625))
        d += elm.Dot(open=True).at((7.665, 2.0)).label("$V_{out}$", loc="right")

    circuit(ax, build)
    ax.set_ylim(-0.15, 4.35)
    ax.text(4.1, 4.0, "求和节点（虚地）", fontsize=9, color=GREY, ha="center")
    ax.text(2.6, 0.9, r"$V_{out}=-\frac{1}{C_f}(C_1V_{in1}+C_2V_{in2}+C_3V_{in3})$",
            fontsize=9.5, color=PRIMARY)
    ax.text(2.6, 0.5, "各输入电容按容量大小加权，权重只由电容比值决定",
            fontsize=8.5, color="#333333")
    ax.set_title("多输入开关电容积分器：用几个电容做加权求和", fontsize=10)
    return save(fig, "4.32", "sc-adder", output_dir)


def _sc_parasitic_compare(output_dir: Path | None) -> Path:
    """2.4 寄生电容敏感与不敏感结构对比（检查清单第 3 张）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=5.0, height=3.4)

    def sensitive(d):
        d += elm.Dot(open=True).at((0, 2.3)).label("$V_{in}$", loc="left")
        d += elm.Capacitor().at((0.4, 2.3)).right().length(0.9).label("$C$", loc="top")
        d += elm.Dot().at((1.55, 2.3))
        d += elm.Line().at((1.55, 2.3)).right().to((3.3, 2.3))
        d += elm.Opamp().at((3.3, 1.675))
        d += elm.Dot().at((3.3, 2.3))
        d += elm.Line().at((3.3, 1.05)).down().length(0.4)
        d += elm.Ground().at((3.3, 0.65))
        d += elm.Line().at((5.465, 1.675)).up().length(1.3)
        d += elm.Line().at((5.465, 2.975)).left().length(0.6)
        d += elm.Capacitor().at((4.865, 2.975)).left().length(1.0).label("$C_f$", loc="top")
        d += elm.Line().at((3.865, 2.975)).left().to((3.3, 2.975))
        d += elm.Line().at((3.3, 2.975)).down().length(0.675)
        d += elm.Dot().at((3.3, 2.3))
        d += elm.Dot(open=True).at((5.465, 1.675)).label("$V_{out}$", loc="right")
        d += elm.Capacitor().at((1.55, 2.3)).down().length(0.7).label("$C_p$", loc="left").color(ORANGE).linestyle("--")
        d += elm.Ground().at((1.55, 1.6))

    circuit(axes[0], sensitive)
    axes[0].set_ylim(-0.6, 3.4)
    axes[0].text(2.5, -0.05, r"$C_p$ 与 $C_f$ 并联，分母变成 $C_f+C_p$", fontsize=9, color=ORANGE, ha="center")
    axes[0].text(2.5, -0.4, r"增益误差：$H\propto -C/(C_f+C_p)$", fontsize=9, color="#333333", ha="center")
    axes[0].set_title("(a) 敏感结构：$C_p$ 参与电荷转移", fontsize=10)

    def insensitive(d):
        d += elm.Dot(open=True).at((0, 2.3)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.3)).right().length(0.75).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.8, 2.3))
        d += elm.Capacitor().at((2.05, 2.3)).right().length(0.8).label("$C$", loc="top")
        d += elm.Dot().at((3.6, 2.3))
        d += elm.Switch(nc=True).at((3.9, 2.3)).right().length(0.75).label("$\\phi_2$", loc="top")
        d += elm.Dot(open=True).at((4.9, 2.3)).label("虚地", loc="right")
        d += elm.Capacitor().at((1.8, 2.3)).down().length(0.6).label("$C_p$", loc="right").color(ORANGE).linestyle("--")
        d += elm.Ground().at((1.8, 1.7))
        d += elm.Capacitor().at((3.6, 2.3)).down().length(0.6).label("$C_p$", loc="right").color(ORANGE).linestyle("--")
        d += elm.Ground().at((3.6, 1.7))

    circuit(axes[1], insensitive)
    axes[1].set_ylim(-0.6, 3.4)
    axes[1].text(1.75, 0.8, r"$\phi_1$ 接 $V_{in}$，$\phi_2$ 接地", fontsize=8, color="#333333", ha="center")
    axes[1].text(3.65, 0.8, r"$\phi_1$ 接地，$\phi_2$ 接虚地", fontsize=8, color="#333333", ha="center")
    axes[1].text(2.65, -0.05, "$C_p$ 两端被地或虚地钳位", fontsize=9, color=ORANGE, ha="center")
    axes[1].text(2.65, -0.4, "不参与电荷转移，增益只由 $C/C_f$ 决定", fontsize=9, color="#333333", ha="center")
    axes[1].set_title("(b) 不敏感结构：底极板接低阻节点", fontsize=10)
    return save(fig, "4.32", "sc-parasitic-compare", output_dir)


def _sc_ron_vgs(output_dir: Path | None) -> Path:
    """3.1 NMOS 导通电阻随过驱动电压变化：信号一变 R_on 就变。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    vov = np.linspace(0.2, 3.0, 400)
    for wl, col in ((1, SECONDARY), (2, PRIMARY), (5, ACCENT)):
        r_on = 1 / (200e-6 * wl * vov) / 1e3
        ax.plot(vov, r_on, color=col, lw=1.9, label=f"$W/L={wl}$")
    r_mark = 1 / (200e-6 * 2 * 2.6) / 1e3
    point(ax, 2.6, r_mark, r"$W/L=2$、过驱动 2.6 V $\to$ 0.96 k$\Omega$", dx=-10, dy=28, color=PRIMARY)
    ax.annotate("信号 $V_{in}$ 一变，$V_{GS}-V_{TH}$ 跟着变\n$\\to R_{on}$ 跟着变 $\\to$ 非线性失真",
                xy=(1.5, 1 / (200e-6 * 2 * 1.5) / 1e3), xytext=(0.55, 5.6),
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax.set_xlabel(r"过驱动电压 $V_{GS}-V_{TH}$ (V)")
    ax.set_ylabel(r"导通电阻 $R_{on}$ (k$\Omega$)")
    ax.set_xlim(0.2, 3.0)
    ax.set_ylim(0, 9.0)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right")
    ax.set_title(r"$R_{on}=1/[\mu_nC_{ox}(W/L)(V_{GS}-V_{TH})]$：不是常数", fontsize=10)
    return save(fig, "4.32", "sc-ron-vgs", output_dir)


def _sc_clock_feedthrough(output_dir: Path | None) -> Path:
    """3.2 时钟馈通：栅-漏覆盖电容把时钟跳变耦合到保持电压上。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 3.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.3], height_ratios=[1, 1],
                          hspace=0.55, wspace=0.25)
    ax_s = fig.add_subplot(gs[:, 0])
    ax_clk = fig.add_subplot(gs[0, 1])
    ax_out = fig.add_subplot(gs[1, 1])

    def build(d):
        d += elm.Dot(open=True).at((0, 2.0)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.0)).right().length(0.8).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.6, 2.0))
        d += elm.Capacitor().at((1.6, 2.0)).down().length(0.7).label("$C$", loc="right")
        d += elm.Ground().at((1.6, 1.3))
        d += elm.Line().at((1.6, 2.0)).right().length(0.6)
        d += elm.Capacitor().at((2.2, 2.0)).up().length(0.9).label("$C_{ov}$", loc="right").color(ORANGE).linestyle("--")
        d += elm.Line().at((2.2, 2.9)).right().length(0.8).label("栅极时钟", loc="right", fontsize=9)

    circuit(ax_s, build)
    ax_s.set_ylim(0.4, 4.0)
    ax_s.text(1.55, 0.6, r"$C_{ov}$：栅极与漏/源重叠电容", fontsize=8.5, color=ORANGE, ha="center")
    ax_s.set_title("时钟边沿经 $C_{ov}$ 耦合到采样电容", fontsize=10)

    t = np.linspace(0, 2, 800)
    clk = np.where(t < 1.0, 1.8, 0.0)
    out = np.where(t < 1.0, 1.000, 1.000 - 1e-15 * 1.8 / 0.5e-12)
    ax_clk.step(t, clk, where="post", color=PRIMARY, lw=1.8)
    ax_clk.set_ylim(-0.3, 2.2)
    ax_clk.set_xlim(0, 2)
    ax_clk.set_ylabel("时钟 (V)")
    ax_clk.grid(True, ls="--")
    ax_clk.set_title("时钟从 1.8 V 跳回 0 V", fontsize=9.5)

    ax_out.plot(t, out * 1e3, color=SECONDARY, lw=1.8)
    ax_out.axvline(1.0, color=GREY, ls="--", lw=0.9)
    ax_out.annotate(r"$\Delta V=C_{ov}\Delta V_{clk}/C=3.6$ mV",
                    xy=(1.02, 996.4), xytext=(0.08, 998.2), fontsize=8.5, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_out.set_xlim(0, 2)
    ax_out.set_ylim(995.5, 1001.0)
    ax_out.set_xlabel(r"时间 ($\mu$s)")
    ax_out.set_ylabel("保持电压 (mV)")
    ax_out.grid(True, ls="--")
    ax_out.set_title("保持电压被时钟边沿抬高/拉低一个小台阶", fontsize=9.5)
    return save(fig, "4.32", "sc-clock-feedthrough", output_dir)


def _sc_charge_injection(output_dir: Path | None) -> Path:
    """3.3 电荷注入：沟道电荷在关断时一分为二，误差随输入电压弯曲。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.9, height=3.6)

    def build(d):
        d += elm.Dot(open=True).at((0, 2.2)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.2)).right().length(0.8).label("MOS 开关", loc="bottom")
        d += elm.Dot().at((1.6, 2.2))
        d += elm.Capacitor().at((1.6, 2.2)).down().length(0.7).label("$C_{hold}$", loc="right")
        d += elm.Ground().at((1.6, 1.5))

    circuit(axes[0], build)
    axes[0].set_ylim(-0.1, 3.8)
    axes[0].set_xlim(-0.3, 2.6)
    axes[0].annotate("", xy=(0.35, 3.0), xytext=(1.05, 3.0),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
    axes[0].annotate("", xy=(2.15, 3.0), xytext=(1.45, 3.0),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
    axes[0].text(1.25, 3.3, r"关断时 $Q_{ch}$ 一半向左、一半向右", fontsize=8.5, color=SECONDARY, ha="center")
    axes[0].text(1.25, 0.85, r"$Q_{ch}=WLC_{ox}(V_{GS}-V_{TH})$", fontsize=9, ha="center")
    axes[0].text(1.25, 0.45, r"$\Delta V=\eta Q_{ch}/C_{hold}$，$\eta\approx 0.5$", fontsize=9, ha="center")
    axes[0].set_title("MOS 开关关断：沟道电荷泄向两端", fontsize=10)

    vin = np.linspace(0.3, 2.3, 300)
    vdd, vth0, gamma, phi2 = 3.3, 0.7, 0.4, 0.6
    vth = vth0 + gamma * (np.sqrt(2 * phi2 + vin) - np.sqrt(2 * phi2))
    k = 0.5 * 7e-15 * (2.0 * 0.35) / 1e-12  # eta*Cox*W*L/C_hold, V/V
    dv = k * np.maximum(vdd - vin - vth, 0) * 1e3
    dv_lin = k * np.maximum(vdd - vin - vth0, 0) * 1e3
    axes[1].plot(vin, dv, color=PRIMARY, lw=2.0, label="计入体效应（真实）")
    axes[1].plot(vin, dv_lin, color=GREY, ls="--", lw=1.3, label="假设 $V_{TH}$ 不变（直线）")
    point(axes[1], 0.3, dv[0], r"$V_{in}=0.3$ V：5.5 mV", dx=10, dy=-14, color=PRIMARY)
    idx = int(np.argmin(np.abs(vin - 2.2)))
    axes[1].annotate("接近 $V_{DD}-V_{TH}$ 时开关\n几乎关不上，误差趋零",
                     xy=(2.2, dv[idx]), xytext=(0.35, 1.6), textcoords="data",
                     fontsize=8.5, color=PRIMARY,
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axes[1].set_xlabel(r"输入电压 $V_{in}$ (V)")
    axes[1].set_ylabel(r"电压误差 $\Delta V$ (mV)")
    axes[1].set_xlim(0.3, 2.3)
    axes[1].set_ylim(-0.3, 6.5)
    axes[1].grid(True, ls="--")
    axes[1].legend(frameon=False, loc="upper right", fontsize=8.5)
    axes[1].set_title(r"$\Delta V$ 随 $V_{in}$ 弯曲 $\to$ 非线性失真", fontsize=10)
    return save(fig, "4.32", "sc-charge-injection", output_dir)


def _sc_body_effect(output_dir: Path | None) -> Path:
    """3.4 体效应：源-体电压抬高阈值电压。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.6, height=3.5)
    vsb = np.linspace(0, 3.0, 400)
    vth = 0.7 + 0.4 * (np.sqrt(0.6 + vsb) - np.sqrt(0.6))
    ax.plot(vsb, vth, color=PRIMARY, lw=2.0, label=r"$V_{TH}(V_{SB})$")
    for x, y, txt, off in ((0.0, 0.7, "零偏 0.70 V", (14, 4)),
                           (2.0, 0.7 + 0.4 * (np.sqrt(2.6) - np.sqrt(0.6)), "2 V 时 1.04 V", (-10, 18))):
        ax.plot([x], [y], "o", color=ORANGE, ms=6)
        ax.annotate(txt, xy=(x, y), xytext=off, textcoords="offset points",
                    fontsize=8.5, color=ORANGE)
    ax.set_xlabel(r"源-体电压 $V_{SB}$ (V)")
    ax.set_ylabel(r"阈值电压 $V_{TH}$ (V)")
    ax.set_xlim(0, 3)
    ax.set_ylim(0.6, 1.25)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left")
    ax.text(1.55, 0.74, r"$V_{TH}=V_{TH0}+\gamma(\sqrt{2\phi_F+V_{SB}}-\sqrt{2\phi_F})$" + "\n"
            + r"信号变化 $\to V_{SB}$ 变 $\to V_{TH}$ 变 $\to R_{on}$ 变", fontsize=8.5, color="#333333")
    ax.set_title("体效应：源极电位随信号升高，阈值电压跟着升高", fontsize=10)
    return save(fig, "4.32", "sc-body-effect", output_dir)


def _sc_bottom_plate(output_dir: Path | None) -> Path:
    """3.5 底极板采样时序：下极板先断、上极板后断（替换 ASCII 示意图）。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    rows = [
        {"name": "普通采样", "kind": "levels", "color": GREY,
         "levels": [(0, 0.5, 0), (0.5, 2.6, 1), (2.6, 4, 0)]},
        {"name": r"$\phi_1$（上极板）", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 0.5, 0), (0.5, 2.6, 1), (2.6, 4, 0)]},
        {"name": r"$\phi_{1e}$（下极板）", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 0.5, 0), (0.5, 1.8, 1), (1.8, 4, 0)]},
    ]
    timing(ax, rows, t_max=4,
           marks=[(1.8, "下极板先断"), (2.6, "上极板后断")],
           phases=[(0, 0.5, "空闲"), (0.5, 1.8, "采样"), (1.8, 2.6, "间隙"), (2.6, 4, "保持")],
           lane_h=1.0, level=0.32)
    ax.set_xlabel(r"时间（归一化）")
    ax.set_title(r"底极板采样：$\phi_{1e}$ 提前断开下极板，上极板最后断，注入落在虚地", fontsize=10)
    ax.text(2.75, -2.55, "普通采样：上下极板同时断，注入直接落在 C 上",
            fontsize=7.5, color=GREY, ha="left")
    ax.text(2.75, -2.9, "底极板采样：上极板最后断，注入落在虚地",
            fontsize=7.5, color=SECONDARY, ha="left")
    return save(fig, "4.32", "sc-bottom-plate", output_dir)


def _sc_cmos_ron(output_dir: Path | None) -> Path:
    """3.6 NMOS / PMOS / 互补开关的导通电阻随输入电压变化。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.0, height=3.7)
    vdd, vth = 3.3, 0.7
    mu_n, mu_p = 200e-6, 80e-6
    wl_n, wl_p = 4.0, 10.0
    vin = np.linspace(0.05, 3.25, 800)
    with np.errstate(divide="ignore", invalid="ignore"):
        r_n = 1 / (mu_n * wl_n * np.maximum(vdd - vin - vth, 1e-3))
        r_p = 1 / (mu_p * wl_p * np.maximum(vin - vth, 1e-3))
        r_c = 1 / (1 / r_n + 1 / r_p)
    r_n = np.where(vdd - vin - vth > 0, r_n, np.nan)
    r_p = np.where(vin - vth > 0, r_p, np.nan)
    r_c = np.where((vdd - vin - vth > 0) & (vin - vth > 0), r_c, np.nan)
    ax.plot(vin, r_n / 1e3, color=PRIMARY, lw=1.8, label="NMOS：高端变差")
    ax.plot(vin, r_p / 1e3, color=SECONDARY, lw=1.8, label="PMOS：低端变差")
    ax.plot(vin, r_c / 1e3, color=ACCENT, lw=2.2, label="互补并联：中段平坦")
    r_n_mid = 1 / (mu_n * wl_n * (vdd - 1.65 - vth))
    r_p_mid = 1 / (mu_p * wl_p * (1.65 - vth))
    r_mid = 1 / (1 / r_n_mid + 1 / r_p_mid) / 1e3
    point(ax, 1.65, r_mid, r"中段约 0.66 k$\Omega$", dx=8, dy=26, color=ACCENT)
    ax.set_xlabel(r"输入电压 $V_{in}$ (V)")
    ax.set_ylabel(r"导通电阻 $R_{on}$ (k$\Omega$)")
    ax.set_xlim(0, 3.3)
    ax.set_ylim(0, 8)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper center", ncol=3, fontsize=8.5)
    ax.text(1.65, 4.8, r"取 $(W/L)_p/(W/L)_n\approx\mu_n/\mu_p\approx 2.5$", ha="center", fontsize=9, color="#333333")
    ax.set_title(r"互补 CMOS 开关：$1/R_{on}=1/R_n+1/R_p$，全摆幅内更平坦", fontsize=10)
    return save(fig, "4.32", "sc-cmos-ron", output_dir)


def _sc_z_mapping(output_dir: Path | None) -> Path:
    """4.1 s 平面虚轴卷到 z 平面单位圆，频率响应以 f_s 为周期重复。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.6, height=3.4)

    ax = axes[0]
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.axhspan(-np.pi, np.pi, color=SKY, alpha=0.12, lw=0)
    ax.axvspan(-2.4, 0, color=PRIMARY, alpha=0.06, lw=0)
    for y, lab in ((0, "$s=0$"), (np.pi / 2, "$s=j\\pi/(2T_s)$"), (np.pi, "$s=j\\pi/T_s$")):
        ax.plot([0], [y], "o", color=PRIMARY, ms=5)
        ax.text(0.08, y + 0.1, lab, fontsize=8, color=PRIMARY)
    ax.set_xlim(-2.4, 0.6)
    ax.set_ylim(-3.6, 3.6)
    ax.set_xlabel(r"$\sigma$（衰减）")
    ax.set_ylabel(r"$j\omega$（虚轴）")
    ax.grid(True, ls=":")
    ax.set_title(r"(a) s 平面：只看 $\pm\pi/T_s$ 条带", fontsize=10)

    ax = axes[1]
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=PRIMARY, lw=1.5)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    for ang, lab, c, tx, ty in ((0, "$z=1$ (DC)", PRIMARY, 1.3, 0.0),
                                (np.pi / 2, "$f_s/4$", ORANGE, 0.0, 1.42),
                                (np.pi, "$z=-1$ ($f_s/2$)", SECONDARY, -1.3, 0.0),
                                (-np.pi / 2, "$3f_s/4$", ORANGE, 0.0, -1.42)):
        ax.plot([np.cos(ang)], [np.sin(ang)], "o", color=c, ms=6)
        ax.text(tx, ty, lab, ha="center", va="center", fontsize=8, color=c)
    ax.annotate("", xy=(0.35, 0.94), xytext=(0.94, 0.35),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(0.0, 1.7, "频率升高方向", fontsize=8.5, color=GREEN, ha="center")
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.75, 1.9)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    ax.grid(True, ls=":")
    ax.set_title(r"(b) z 平面：虚轴卷成单位圆", fontsize=10)

    ax = axes[2]
    f = np.linspace(0, 2, 800)
    fc = 0.05
    resp = 1 / np.sqrt(1 + ((f + 0.5) % 1.0 - 0.5) ** 2 / fc**2)
    ax.plot(f, 20 * np.log10(resp + 1e-9), color=PRIMARY, lw=1.8)
    for k in (0, 1, 2):
        ax.axvline(k, color=GREY, ls=":", lw=0.8)
    ax.set_xticks([0, 0.5, 1, 1.5, 2])
    ax.set_xticklabels(["0", "", "$f_s$", "", "$2f_s$"])
    ax.set_xlim(0, 2)
    ax.set_ylim(-45, 6)
    ax.set_xlabel(r"频率（$f_s$ 归一化）")
    ax.set_ylabel("幅度 (dB)")
    ax.grid(True, ls="--")
    ax.set_title(r"(c) 响应以 $f_s$ 为周期重复", fontsize=10)
    return save(fig, "4.32", "sc-z-mapping", output_dir)


def _sc_integrator_z(output_dir: Path | None) -> Path:
    """4.2 积分器 z 域：极点位置与低频近似误差。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.8, height=3.6)

    ax = axes[0]
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=GREY, lw=1.0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.plot([0], [0], "o", mfc="none", mec=SKY, ms=10, mew=2.0)
    ax.text(-0.55, -0.32, "零点 $z=0$", fontsize=8.5, color=SKY)
    ax.plot([1.0], [0], "x", color=SECONDARY, ms=11, mew=2.4)
    ax.text(0.35, 0.55, r"理想极点 $z=1$", fontsize=8.5, color=SECONDARY)
    ax.plot([0.9901], [0], "x", color=ORANGE, ms=9, mew=2.0)
    ax.text(-1.4, 0.92, r"$A_0=40$ dB：极点缩到 $z=0.990$", fontsize=8, color=ORANGE)
    ax.set_xlim(-1.45, 1.55)
    ax.set_ylim(-1.25, 1.45)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    ax.grid(True, ls=":")
    ax.set_title(r"(a) $H(z)=-\frac{C}{C_f}\frac{z^{-1}}{1-z^{-1}}$ 的零极点", fontsize=10)

    ax = axes[1]
    ratio = np.logspace(-3, np.log10(0.5), 400)
    cc = 0.5
    exact = cc / (2 * np.sin(np.pi * ratio))
    cont = cc / (2 * np.pi * ratio)
    ax.semilogx(ratio, 20 * np.log10(exact), color=PRIMARY, lw=2.0, label="离散精确")
    ax.semilogx(ratio, 20 * np.log10(cont), color=ORANGE, lw=1.6, ls="--", label=r"连续近似 $1/(j\omega R_{eq}C_f)$")
    ax.axvline(0.5, color=GREY, ls=":", lw=0.9)
    ax.text(0.47, 40, "$f_s/2$", ha="right", fontsize=8.5, color=GREY)
    ax.text(0.002, -14, r"低频：两条线重合（$-20$ dB/dec）", fontsize=8, color="#333333")
    ax.set_xlabel(r"归一化频率 $f/f_s$")
    ax.set_ylabel("幅度 (dB)")
    ax.set_ylim(-25, 60)
    ax.grid(True, which="both", ls="--")
    _log_ticks(ax, "x")
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    ax.set_title("低频退化为理想积分器，近 $f_s/2$ 偏离", fontsize=10)
    return save(fig, "4.32", "sc-integrator-z", output_dir)


def plt_patch_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _log_ticks(ax, axis: str = "y"):
    """对数轴用纯文本刻度（1e-4、0.01 等），避免 mathtext 负号缺字形警告。"""
    import math
    from matplotlib.ticker import FuncFormatter, NullFormatter

    def fmt(v, _pos):
        if v <= 0:
            return ""
        e = round(math.log10(v))
        if abs(v - 10**e) / v < 1e-6:
            return {0: "1", 1: "10", 2: "100", -1: "0.1", -2: "0.01", -3: "0.001"}.get(e, f"1e{e}")
        return f"{v:g}"

    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_formatter(FuncFormatter(fmt))
    target.set_minor_formatter(NullFormatter())


def _blk(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _arr(ax, p0, p1, color="#333333", lw=1.3, rad=0.0):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}"))


def _sc_first_order_lpf(output_dir: Path | None) -> Path:
    """4.3 一阶开关电容低通：电路与幅频响应（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.8, height=3.5)

    def build(d):
        d += elm.Dot(open=True).at((0, 2.625)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.625)).right().length(0.75).label("$\\phi_1$", loc="top")
        d += elm.Capacitor().at((1.3, 2.625)).right().length(0.9).label("$C_1$", loc="top")
        d += elm.Switch(nc=True).at((2.35, 2.625)).right().length(0.75).label("$\\phi_2$", loc="top")
        d += elm.Line().at((3.1, 2.625)).to((4.1, 2.625))
        d += elm.Opamp().at((4.1, 2.0))
        d += elm.Dot().at((4.1, 2.625))
        d += elm.Line().at((4.1, 1.375)).down().length(0.4)
        d += elm.Ground().at((4.1, 0.975))
        d += elm.Line().at((6.265, 2.0)).up().length(1.2)
        d += elm.Line().at((6.265, 3.2)).left().length(0.5)
        d += elm.Capacitor().at((5.765, 3.2)).left().length(0.9).label("$C_f$", loc="top")
        d += elm.Line().at((4.865, 3.2)).left().to((4.1, 3.2))
        d += elm.Line().at((4.1, 3.2)).down().length(0.575)
        d += elm.Dot().at((4.1, 2.625))
        d += elm.Dot(open=True).at((6.265, 2.0)).label("$V_{out}$", loc="right")

    circuit(axes[0], build)
    axes[0].set_ylim(0.4, 3.9)
    axes[0].text(2.55, 0.7, r"$H(z)=\frac{C_1/C_f}{1+C_1/C_f-z^{-1}}$", fontsize=9.5, color=PRIMARY, ha="center")
    axes[0].set_title("一阶开关电容低通：输入电容 $C_1$ 与反馈 $C_f$", fontsize=10)

    fs, fc = 1e6, 1e4
    a = 2 * np.pi * fc / fs
    f = np.logspace(1, np.log10(fs / 2), 600)
    th = 2 * np.pi * f / fs
    mag = a / np.sqrt((1 + a - np.cos(th)) ** 2 + np.sin(th) ** 2)
    axes[1].semilogx(f, 20 * np.log10(mag), color=PRIMARY, lw=2.0)
    axes[1].axhline(-3, color=GREY, ls="--", lw=0.9)
    axes[1].axvline(fc, color=ORANGE, ls="--", lw=0.9)
    point(axes[1], fc, -3, r"$f_c=10$ kHz：$-3$ dB", dx=-100, dy=-24, color=ORANGE)
    axes[1].axvline(fs / 2, color=GREY, ls=":", lw=0.9)
    axes[1].text(4.6e5, -27, r"$f_s/2=500$ kHz", ha="right", fontsize=8, color=GREY)
    axes[1].set_xlabel("频率 (Hz)")
    axes[1].set_ylabel("幅度 (dB)")
    axes[1].set_xlim(10, fs / 2)
    axes[1].set_ylim(-35, 3)
    axes[1].grid(True, which="both", ls="--")
    axes[1].set_title(r"$f_c=\frac{f_s}{2\pi}\frac{C_1}{C_f}$：比值定截止频率", fontsize=10)
    return save(fig, "4.32", "sc-first-order-lpf", output_dir)


def _sc_biquad(output_dir: Path | None) -> Path:
    """4.4 双二次节（Biquad）：状态变量框图与 Q 对幅频的影响。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=5.2, height=3.5)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.text(0.1, 4.55, r"$V_{in}$", fontsize=10, color=PRIMARY)
    _arr(ax, (0.8, 4.7), (1.55, 4.7))
    ax.add_patch(plt_patch_circle((1.85, 4.7), 0.28, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax.text(1.85, 4.7, r"$\Sigma$", ha="center", va="center", fontsize=9)
    _arr(ax, (2.13, 4.7), (2.7, 4.7))
    _blk(ax, 2.7, 4.15, 2.2, 1.1, "积分器 1")
    _arr(ax, (4.9, 4.7), (5.5, 4.7))
    _blk(ax, 5.5, 4.15, 2.2, 1.1, "积分器 2")
    _arr(ax, (7.7, 4.7), (8.4, 4.7))
    ax.text(8.45, 4.7, r"$V_{out}$", fontsize=10, color=PRIMARY)
    ax.text(3.8, 3.8, "带通输出", ha="center", fontsize=8, color=ACCENT)
    ax.text(6.6, 3.8, "低通输出", ha="center", fontsize=8, color=ACCENT)
    ax.plot([5.2, 5.2, 1.85], [4.15, 2.9, 2.9], color=SECONDARY, lw=1.3)
    ax.plot([7.9, 7.9, 1.85], [4.15, 2.2, 2.2], color=SECONDARY, lw=1.3)
    _arr(ax, (1.85, 2.2), (1.85, 4.4), color=SECONDARY)
    ax.text(3.0, 2.6, r"$-1/Q$", fontsize=8.5, color=SECONDARY)
    ax.text(4.4, 1.85, r"$-1$（反馈回路）", fontsize=8.5, color=SECONDARY)
    ax.text(5.0, 1.0, r"$f_0=\frac{f_s}{2\pi}\sqrt{\frac{C_1C_2}{C_3C_4}}$"
                       r"    $Q=\sqrt{\frac{C_1C_2C_3C_4}{C_5C_6}}$"
                       r"    $K=\frac{C_7}{C_3}$", ha="center", fontsize=9, color="#333333")
    ax.text(5.0, 0.3, "两个积分器串成环路：一个定中心频率，一个定 Q 值",
            ha="center", fontsize=8.5, color="#555555")
    ax.set_title("(a) 状态变量双二次节：两个积分器加反馈", fontsize=10)

    ax = axes[1]
    f = np.logspace(2.5, 5.5, 600)
    f0 = 1e4
    for q, col in ((0.5, SKY), (1.0, PRIMARY), (2.0, ORANGE), (5.0, SECONDARY)):
        s = 1j * f / f0
        h = 1 / (s**2 + s / q + 1)
        ax.semilogx(f, 20 * np.log10(np.abs(h)), color=col, lw=1.8, label=f"Q = {q:g}")
    ax.axvline(f0, color=GREY, ls="--", lw=0.9)
    ax.text(f0, 22, r"$f_0=10$ kHz", ha="center", fontsize=8.5, color=GREY)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("幅度 (dB)")
    ax.set_xlim(300, 3e5)
    ax.set_ylim(-55, 30)
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax.set_title("Q 越大，$f_0$ 附近的峰越尖", fontsize=10)
    return save(fig, "4.32", "sc-biquad", output_dir)


def _sc_topology_compare(output_dir: Path | None) -> Path:
    """4.5 Fleisher-Laker（5 运放）与 Akin（4 运放）结构对比。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.8, height=3.4)

    def draw(ax, n, title, outputs, notes):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.axis("off")
        ax.text(0.15, 5.9, r"$V_{in}$", fontsize=10, color=PRIMARY)
        _arr(ax, (0.85, 6.0), (1.35, 6.0))
        xs = [1.4, 3.5, 5.6, 7.7]
        w = 1.7
        for i in range(n):
            x = xs[i % 4] if i < 4 else 3.5
            y = 5.5 if i < 4 else 2.2
            _blk(ax, x, y, w, 1.0, f"运放 {i + 1}", fontsize=8.5)
            if i < 3:
                _arr(ax, (x + w, y + 0.5), (xs[i + 1], y + 0.5))
        if n == 5:
            _arr(ax, (4.35, 5.5), (4.35, 3.2))
            _arr(ax, (6.45, 5.5), (6.45, 3.2))
            ax.plot([6.45, 4.4], [3.2, 3.2], color="#333333", lw=1.3)
        else:
            _arr(ax, (4.35, 5.5), (4.35, 4.1))
            ax.text(4.35, 3.55, "合并反馈\n省 1 个运放", ha="center", va="top", fontsize=8, color=SECONDARY)
        for j, out in enumerate(outputs):
            ax.text(1.0 + j * 2.6, 0.85, out, fontsize=8.5, color=ACCENT,
                    bbox=dict(boxstyle="round,pad=0.25", fc="#E8F5EE", ec=ACCENT, lw=0.9))
        ax.text(5.0, 0.1, notes, ha="center", fontsize=8, color="#333333")
        ax.set_title(title, fontsize=10)

    draw(axes[0], 5, "Fleisher-Laker：5 个运放", ["低通", "带通", "高通"],
         "三路输出同时可用，灵活性高、功耗与面积较大")
    draw(axes[1], 4, "Akin：4 个运放", ["低通", "带通", "高通"],
         "少 1 个运放，功耗面积更小，性能略有牺牲")
    return save(fig, "4.32", "sc-topology-compare", output_dir)


def _sc_sample_hold_open(output_dir: Path | None) -> Path:
    """5.1 开环采样保持：电路与跟踪/保持波形（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 3.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.35], height_ratios=[1, 1],
                          hspace=0.5, wspace=0.25)
    ax_s = fig.add_subplot(gs[:, 0])
    ax_w = fig.add_subplot(gs[:, 1])

    def build(d):
        d += elm.Dot(open=True).at((0, 2.0)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.0)).right().length(0.8).label("$\\phi_1$", loc="top")
        d += elm.Dot().at((1.6, 2.0))
        d += elm.Capacitor().at((1.6, 2.0)).down().length(0.7).label("$C$", loc="right")
        d += elm.Ground().at((1.6, 1.3))
        d += elm.Line().at((1.6, 2.0)).right().length(0.5)
        d += elm.Opamp().at((2.1, 1.375)).flip()
        d += elm.Line().at((4.265, 1.375)).down().length(1.1)
        d += elm.Line().at((4.265, 0.275)).left().length(2.465)
        d += elm.Line().at((1.8, 0.275)).up().length(0.475)
        d += elm.Line().at((1.8, 0.75)).right().length(0.3)
        d += elm.Line().at((4.265, 1.375)).right().length(0.3)
        d += elm.Dot(open=True).at((4.565, 1.375)).label("$V_{out}$", loc="right")

    circuit(ax_s, build)
    ax_s.set_ylim(-0.5, 3.4)
    ax_s.text(2.5, 2.85, "缓冲器（增益 1）", fontsize=8.5, color=GREY, ha="center")
    ax_s.text(2.5, -0.25, r"$\phi_1$ 合：跟踪 $V_{in}$；$\phi_1$ 断：保持", fontsize=8.5, color="#333333", ha="center")
    ax_s.set_title("开环采样保持：一个开关、一个电容、一个缓冲器", fontsize=10)

    t = np.linspace(0, 4, 1200)
    vin = 1 + 0.8 * np.sin(2 * np.pi * t / 3.0)
    hold_edges = [0.5, 1.5, 2.5, 3.5]
    vals = [1 + 0.8 * np.sin(2 * np.pi * te / 3.0) for te in hold_edges]
    vout = np.full_like(t, vals[0])
    for i, te in enumerate(hold_edges[1:], start=1):
        vout[t >= te] = vals[i]
    ax_w.plot(t, vin, color=PRIMARY, lw=1.5, label="$V_{in}$")
    ax_w.step(t, vout, where="post", color=SECONDARY, lw=1.8, label="$V_{out}$（保持）")
    for te in hold_edges:
        ax_w.axvline(te, color=GREY, ls=":", lw=0.8)
    for te, v in zip(hold_edges, vals):
        ax_w.plot([te], [v], "o", color=SECONDARY, ms=4)
    ax_w.set_xlim(0, 4)
    ax_w.set_ylim(-0.1, 2.1)
    ax_w.set_xlabel(r"时间（周期 $T_s$）")
    ax_w.set_ylabel("电压 (V)")
    ax_w.grid(True, ls="--")
    ax_w.legend(frameon=False, loc="lower left", ncol=2, fontsize=8.5)
    ax_w.set_title(r"每个采样边沿抓住一个电压，其余时间保持不动", fontsize=10)
    return save(fig, "4.32", "sc-sample-hold-open", output_dir)


def _sc_sample_hold_closed(output_dir: Path | None) -> Path:
    """5.2 闭环采样保持：电路与传输特性（替换 ASCII 示意图）。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=4.9, height=3.4)

    def build(d):
        d += elm.Dot(open=True).at((0, 2.625)).label("$V_{in}$", loc="left")
        d += elm.Switch(nc=True).at((0.4, 2.625)).right().length(0.75).label("$\\phi_1$", loc="top")
        d += elm.Capacitor().at((1.3, 2.625)).right().length(0.9).label("$C_s$", loc="top")
        d += elm.Switch(nc=True).at((2.35, 2.625)).right().length(0.75).label("$\\phi_2$", loc="top")
        d += elm.Line().at((3.1, 2.625)).to((4.1, 2.625))
        d += elm.Opamp().at((4.1, 2.0))
        d += elm.Dot().at((4.1, 2.625))
        d += elm.Line().at((4.1, 1.375)).down().length(0.4)
        d += elm.Ground().at((4.1, 0.975))
        d += elm.Line().at((6.265, 2.0)).up().length(1.2)
        d += elm.Line().at((6.265, 3.2)).left().length(0.5)
        d += elm.Capacitor().at((5.765, 3.2)).left().length(0.9).label("$C_f$", loc="top")
        d += elm.Line().at((4.865, 3.2)).left().to((4.1, 3.2))
        d += elm.Line().at((4.1, 3.2)).down().length(0.575)
        d += elm.Dot().at((4.1, 2.625))
        d += elm.Dot(open=True).at((6.265, 2.0)).label("$V_{out}$", loc="right")

    circuit(axes[0], build)
    axes[0].set_ylim(0.4, 3.9)
    axes[0].text(2.55, 0.7, r"$V_{out}=-\frac{C_s}{C_f}V_{in}$", fontsize=10, color=PRIMARY, ha="center")
    axes[0].set_title("闭环采样保持：电荷转到反馈电容 $C_f$", fontsize=10)

    vin = np.linspace(-1, 1, 200)
    for ratio, col in ((1, PRIMARY), (2, ORANGE), (3, SECONDARY)):
        axes[1].plot(vin, -ratio * vin, color=col, lw=1.8, label=f"$C_s/C_f={ratio}$")
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].axvline(0, color=GREY, lw=0.8)
    axes[1].set_xlabel(r"输入 $V_{in}$ (V)")
    axes[1].set_ylabel(r"输出 $V_{out}$ (V)")
    axes[1].set_xlim(-1, 1)
    axes[1].set_ylim(-3.3, 3.3)
    axes[1].grid(True, ls="--")
    axes[1].legend(frameon=False, loc="upper right", fontsize=8.5)
    axes[1].set_title("增益只由电容比决定，与绝对值无关", fontsize=10)
    return save(fig, "4.32", "sc-sample-hold-closed", output_dir)


def _sc_gain_error(output_dir: Path | None) -> Path:
    """5.3 运放有限增益引起的增益误差：闭环增益越大要求 A0 越高。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    a0_db = np.linspace(40, 120, 400)
    a0 = 10 ** (a0_db / 20)
    for ratio, col in ((1, PRIMARY), (4, SECONDARY)):
        eps = (1 + ratio) / a0 * 100
        ax.semilogy(a0_db, eps, color=col, lw=1.9, label=f"$C_s/C_f={ratio}$")
    lim = 2 ** -13 * 100
    ax.axhline(lim, color=ORANGE, ls="--", lw=1.1)
    ax.text(41, lim * 1.35, "12 位半 LSB：0.012%", fontsize=8.5, color=ORANGE)
    for ratio, col in ((1, PRIMARY), (4, SECONDARY)):
        a_req = (1 + ratio) / 2**-13
        ax.plot([20 * np.log10(a_req)], [lim], "o", color=col, ms=6)
        ax.annotate(f"{20 * np.log10(a_req):.1f} dB", xy=(20 * np.log10(a_req), lim),
                    xytext=(0, 14), textcoords="offset points", ha="center", fontsize=8.5, color=col)
    ax.set_xlabel(r"运放开环增益 $A_0$ (dB)")
    ax.set_ylabel(r"增益误差 $\epsilon$ (%)")
    ax.set_xlim(40, 120)
    ax.set_ylim(1e-4, 100)
    ax.grid(True, which="both", ls="--")
    _log_ticks(ax, "y")
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax.set_title(r"$\epsilon=\frac{1}{A_0}(1+\frac{C_s}{C_f})$：闭环增益越高，越吃运放增益", fontsize=10)
    return save(fig, "4.32", "sc-gain-error", output_dir)


def _sc_settling_droop_jitter(output_dir: Path | None) -> Path:
    """5.4 三联图：建立时间、保持下降、孔径抖动（检查清单第 8 张）。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.7, height=3.4)

    ax = axes[0]
    tau = 4.0
    t = np.linspace(0, 80, 800)
    err = np.exp(-t / tau)
    ax.semilogy(t, err, color=PRIMARY, lw=2.0)
    eps = 2 ** -13
    ax.axhline(eps, color=ORANGE, ls="--", lw=1.0)
    ax.text(78, eps * 1.5, r"$\epsilon=2^{-13}$", ha="right", fontsize=8.5, color=ORANGE)
    t_s = tau * np.log(1 / eps)
    ax.axvline(t_s, color=GREEN, ls=":", lw=1.0)
    point(ax, t_s, eps, rf"$t_{{settle}}=\tau\ln(1/\epsilon)\approx{t_s:.0f}$ ns",
          dx=8, dy=-30, color=GREEN, fontsize=8)
    ax.set_xlim(0, 80)
    ax.set_ylim(1e-5, 1.5)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("归一化误差")
    ax.grid(True, which="both", ls="--")
    _log_ticks(ax, "y")
    ax.set_title(r"(a) 建立：$\tau=C_L/g_m=4$ ns", fontsize=9.5)

    ax = axes[1]
    t_us = np.linspace(0, 1, 200)
    for ileak, col in ((1e-12, PRIMARY), (10e-12, SECONDARY)):
        dv = ileak * t_us * 1e-6 / 1e-12 * 1e3
        ax.plot(t_us, 1000 - dv, color=col, lw=1.8, label=f"$I_{{leak}}={ileak*1e12:g}$ pA")
    ax.annotate(r"$\Delta V=I_{leak}T_{hold}/C_{hold}$" + "\n= 1 mV（1 pA、1 μs、1 pF）",
                xy=(1.0, 999), xytext=(0.05, 994.5), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 1)
    ax.set_ylim(989, 1000.8)
    ax.set_xlabel(r"保持时间 ($\mu$s)")
    ax.set_ylabel("保持电压 (mV)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower left", fontsize=8)
    ax.set_title("(b) 保持下降：漏电流线性放电", fontsize=9.5)

    ax = axes[2]
    t_ps = np.linspace(-200, 200, 400)
    f_in = 1e6
    v_mv = 2 * np.pi * f_in * 1.0 * (t_ps * 1e-12) * 1e3
    ax.plot(t_ps, v_mv, color=PRIMARY, lw=2.0)
    ax.axvspan(-100, 100, color=ORANGE, alpha=0.18, lw=0)
    ax.axvline(0, color=GREY, ls=":", lw=0.9)
    ax.axvline(100, color=ORANGE, ls=":", lw=0.9)
    ax.annotate("", xy=(100, 0.628), xytext=(0, 0.628),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(50, 0.82, r"$\Delta V=0.63$ mV", ha="center", fontsize=8.5, color=ORANGE)
    ax.set_xlim(-200, 200)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("相对采样时刻 (ps)")
    ax.set_ylabel("输入电压 (mV)")
    ax.grid(True, ls="--")
    ax.set_title(r"(c) 孔径抖动：$\Delta t=100$ ps", fontsize=9.5)
    return save(fig, "4.32", "sc-settling-droop-jitter", output_dir)


def _sc_jitter_example(output_dir: Path | None) -> Path:
    """算一遍：1 MHz 输入、100 ps 抖动只给出约 64 dB。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    dt = np.logspace(-12, -9, 400)
    for f_in, col in ((1e6, PRIMARY), (10e6, SECONDARY)):
        snr = -20 * np.log10(2 * np.pi * f_in * dt)
        ax.semilogx(dt * 1e12, snr, color=col, lw=1.9, label=f"$f_{{in}}={f_in/1e6:g}$ MHz")
    ax.axhline(74, color=ORANGE, ls="--", lw=1.1)
    ax.text(1.1, 75.5, "12 位目标 74 dB", fontsize=8.5, color=ORANGE)
    for x, y, lab, col in ((100, 64.0, "100 ps → 64 dB", PRIMARY), (32, 73.9, "32 ps → 74 dB", GREEN)):
        ax.plot([x], [y], "o", color=col, ms=6)
        ax.annotate(lab, xy=(x, y), xytext=(-10, -18), textcoords="offset points",
                    ha="right", fontsize=8.5, color=col)
    ax.set_xlabel(r"采样时刻抖动 $\Delta t$ (ps)")
    ax.set_ylabel("信噪比 SNR (dB)")
    ax.set_xlim(1, 1000)
    ax.set_ylim(45, 105)
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.set_title(r"$SNR=-20\log_{10}(2\pi f_{in}\Delta t)$：抖动封顶精度", fontsize=10)
    return save(fig, "4.32", "sc-jitter-example", output_dir)


def _sc_gbw_requirement(output_dir: Path | None) -> Path:
    """6.1 有限 GBW 的建立时间与带宽要求。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    n = np.linspace(8, 16, 200)
    for fs, col in ((1e5, GREEN), (1e6, PRIMARY), (1e7, SECONDARY)):
        gbw = fs / (2 * np.pi) * 6 * np.log(2**n)
        ax.plot(n, gbw / 1e6, color=col, lw=1.9, label=f"$f_s={fs/1e6:g}$ MHz")
    gbw12 = 1e6 / (2 * np.pi) * 6 * np.log(2**12) / 1e6
    point(ax, 12, gbw12, rf"$f_s=1$ MHz、12 位 $\to$ {gbw12:.1f} MHz",
          dx=-110, dy=22, color=PRIMARY, fontsize=8.5)
    ax.set_xlabel("精度位数 $n$")
    ax.set_ylabel("所需 GBW (MHz)")
    ax.set_xlim(8, 16)
    ax.set_ylim(0, 120)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title(r"$GBW\geq\frac{f_s}{2\pi}\frac{C_{total}}{C_f}\ln(2^n)$（取 $C_{total}/C_f=6$）", fontsize=10)
    return save(fig, "4.32", "sc-gbw-requirement", output_dir)


def _sc_ktc_sizing(output_dir: Path | None) -> Path:
    """6.4 kT/C 噪声：电容每增 10 倍，SNR 只涨 10 dB。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    cap = np.logspace(np.log10(0.05), np.log10(100), 400)
    kt = 1.38e-23 * 300
    snr = 10 * np.log10(cap * 1e-12 / kt)
    ax.semilogx(cap, snr, color=PRIMARY, lw=2.0, label=r"$SNR=10\lg(CV_{FS}^2/kT)$")
    for level, txt, col in ((74, "12 位 74 dB", ORANGE), (96, "16 位 96 dB", GREEN)):
        ax.axhline(level, color=col, ls="--", lw=1.0)
        ax.text(0.055, level + 1.2, txt, fontsize=8.5, color=col)
    for c, lab, col in ((0.10, r"$C_{min}=0.10$ pF", ORANGE),
                        (1.0, r"1 pF $\to$ 84 dB", PRIMARY),
                        (16.0, r"16 pF $\to$ 96 dB", GREEN)):
        s = 10 * np.log10(c * 1e-12 / kt)
        ax.plot([c], [s], "o", color=col, ms=6)
        ax.annotate(lab, xy=(c, s), xytext=(0, -20), textcoords="offset points",
                    ha="center", fontsize=8, color=col)
    ax.set_xlabel("采样电容 $C$ (pF)")
    ax.set_ylabel("信噪比 SNR (dB)")
    ax.set_xlim(0.05, 100)
    ax.set_ylim(40, 105)
    ax.grid(True, which="both", ls="--")
    _log_ticks(ax, "x")
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax.set_title(r"$\overline{v_n^2}=kT/C$：多 4 位要多 16 倍电容", fontsize=10)
    return save(fig, "4.32", "sc-ktc-sizing", output_dir)


def _sc_offset(output_dir: Path | None) -> Path:
    """6.5 运放失调被闭环增益放大。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.6, height=3.4)
    gain = np.linspace(1, 10, 300)
    for vos, col in ((1, PRIMARY), (5, ORANGE), (10, SECONDARY)):
        ax.plot(gain, vos * gain, color=col, lw=1.9, label=f"$V_{{OS}}={vos}$ mV")
    ax.plot([5], [5], "o", color=PRIMARY, ms=6)
    ax.annotate(r"$1+C_s/C_f=5$：1 mV 变 5 mV", xy=(5, 5), xytext=(5.6, 18),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlabel(r"闭环增益 $1+C_s/C_f$")
    ax.set_ylabel(r"输出失调误差 $V_{out,error}$ (mV)")
    ax.set_xlim(1, 10)
    ax.set_ylim(0, 105)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title(r"$V_{out,error}=V_{OS}(1+C_s/C_f)$：高增益要用自动调零或 CDS", fontsize=10)
    return save(fig, "4.32", "sc-offset", output_dir)


def _sc_opamp_spec(output_dir: Path | None) -> Path:
    """7.2 设计实例：从规格推导运放增益、建立时间、GBW 与摆率。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, width=5.0, height=3.6, gridspec_kw={"width_ratios": [1.15, 1.0]})

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    items = [
        ("规格：$f_c=10$ kHz，$f_s=1$ MHz\n12 位，$V_{pp}=2$ V，$V_{DD}=3.3$ V", "#F4F4F4", GREY),
        ("增益：$A_0\\geq 2^{12}=4096\\approx 72$ dB\n考虑裕量取 80 dB", "#EAF2F8", PRIMARY),
        ("建立时间：$t_{settle}\\leq 1/(2f_s)-50$ ns\n$=500-50=450$ ns", "#EAF2F8", PRIMARY),
        ("带宽：$GBW\\geq\\ln(2^{12})/(2\\pi\\times450$ ns$)$\n$\\approx 2.9$ MHz", "#E8F5EE", ACCENT),
        ("摆率：$SR\\geq 2\\pi f_{max}V_{peak}$\n$=2\\pi\\times10$ kHz$\\times1$ V$\\approx 62.8$ V/$\\mu$s", "#FFF4E0", ORANGE),
    ]
    y = 8.4
    for i, (txt, fc, ec) in enumerate(items):
        _blk(ax, 0.4, y, 9.2, 1.45, txt, fc=fc, ec=ec, fontsize=8.5)
        if i < len(items) - 1:
            _arr(ax, (5.0, y), (5.0, y - 0.45))
        y -= 1.9
    ax.set_title("(a) 从规格到运放指标：一步一步代入", fontsize=10)

    ax = axes[1]
    t_set = np.logspace(np.log10(1e-7), np.log10(1e-6), 300)
    gbw = np.log(2**12) / (2 * np.pi * t_set) / 1e6
    ax.loglog(t_set * 1e9, gbw, color=PRIMARY, lw=1.9)
    ax.plot([450], [2.9], "o", color=ORANGE, ms=6)
    ax.annotate(r"$t_{settle}=450$ ns $\to$ GBW $\approx 2.9$ MHz", xy=(450, 2.9),
                xytext=(150, 1.25), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlabel("允许建立时间 (ns)")
    ax.set_ylabel("所需 GBW (MHz)")
    ax.grid(True, which="both", ls="--")
    ax.set_title(r"(b) $GBW=\ln(2^{12})/(2\pi t_{settle})$", fontsize=10)
    return save(fig, "4.32", "sc-opamp-spec", output_dir)


def _sc_cap_sizing(output_dir: Path | None) -> Path:
    """7.3 电容尺寸：kT/C 下限与电容比值。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)
    snr_db = np.linspace(40, 100, 300)
    kt = 1.38e-23 * 300
    c_min = kt / 1.0**2 * 10 ** (snr_db / 10) * 1e12
    ax1.semilogy(snr_db, c_min, color=PRIMARY, lw=1.9)
    ax1.axhline(2.0, color=ORANGE, ls="--", lw=1.0)
    ax1.text(41, 2.3, "设计取 2 pF（留裕量）", fontsize=8.5, color=ORANGE)
    for s, c, col in ((74, kt * 10**7.4 * 1e12, PRIMARY), (98, kt * 10**9.8 * 1e12, GREEN)):
        ax1.plot([s], [c], "o", color=col, ms=6)
        ax1.annotate(f"{s} dB → {c:.2f} pF", xy=(s, c), xytext=(0, 14),
                     textcoords="offset points", ha="center", fontsize=8, color=col)
    ax1.set_xlabel("目标信噪比 SNR (dB)")
    ax1.set_ylabel(r"最小电容 $C_{min}$ (pF)")
    ax1.set_xlim(40, 100)
    ax1.set_ylim(0.01, 200)
    ax1.grid(True, which="both", ls="--")
    _log_ticks(ax1, "y")
    ax1.set_title(r"$C_{min}=\frac{kT}{V_{FS}^2}10^{SNR/10}$：先算下限再留裕量", fontsize=9.5)

    labels = ["初算：$C_f=2$ pF", "实际：$C_f=10$ pF"]
    cf = np.array([2.0, 10.0])
    c1 = cf * 0.063
    x = np.arange(2)
    ax2.bar(x - 0.18, cf, width=0.34, color=PRIMARY, label="$C_f$")
    ax2.bar(x + 0.18, c1, width=0.34, color=ORANGE, label="$C_1=0.063C_f$")
    for i in range(2):
        ax2.text(x[i] - 0.18, cf[i] + 0.25, f"{cf[i]:g} pF", ha="center", fontsize=8.5)
        ax2.text(x[i] + 0.18, c1[i] + 0.25, f"{c1[i]:g} pF", ha="center", fontsize=8.5)
    ax2.set_xticks(x, labels)
    ax2.set_ylabel("电容 (pF)")
    ax2.set_ylim(0, 12.5)
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8)
    ax2.set_title(r"比值 $C_1/C_f=2\pi f_c/f_s\approx0.063$", fontsize=9.5)
    return save(fig, "4.32", "sc-cap-sizing", output_dir)


def _sc_switch_sizing(output_dir: Path | None) -> Path:
    """7.4 开关尺寸：由 R_on 上限反算 W/L。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    wl = np.logspace(np.log10(0.1), np.log10(10), 400)
    r_on = 1 / (200e-6 * wl * 2.6) / 1e3
    ax.loglog(wl, r_on, color=PRIMARY, lw=2.0)
    ax.axhline(4.5, color=ORANGE, ls="--", lw=1.1)
    ax.text(0.105, 4.9, r"要求 $R_{on}\leq 4.5$ k$\Omega$", fontsize=8.5, color=ORANGE)
    ax.axvline(0.43, color=GREY, ls=":", lw=0.9)
    ax.text(0.45, 12, r"计算值 $W/L\approx0.43$", fontsize=8, color=GREY, rotation=0)
    ax.plot([2 / 0.35], [1 / (200e-6 * (2 / 0.35) * 2.6) / 1e3], "o", color=GREEN, ms=6)
    ax.annotate(r"实际取 $W/L=2/0.35\approx5.7$ $\to$ 0.34 k$\Omega$",
                xy=(2 / 0.35, 1 / (200e-6 * (2 / 0.35) * 2.6) / 1e3),
                xytext=(-120, 24), textcoords="offset points", fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlabel(r"宽长比 $W/L$")
    ax.set_ylabel(r"导通电阻 $R_{on}$ (k$\Omega$)")
    ax.set_xlim(0.1, 10)
    ax.set_ylim(0.1, 30)
    ax.grid(True, which="both", ls="--")
    _log_ticks(ax, "x")
    _log_ticks(ax, "y")
    ax.set_title(r"$R_{on}\leq\frac{t_{settle}}{C_{total}\ln(2^{12})}\approx4.5$ k$\Omega$，再反解 $W/L$", fontsize=10)
    return save(fig, "4.32", "sc-switch-sizing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1 = plt.figure(figsize=(11.2, 6.2))
    gs = fig1.add_gridspec(2, 2, height_ratios=[1.0, 1.05], hspace=0.36, wspace=0.24)
    _clock(fig1.add_subplot(gs[0, 0]))
    _charge(fig1.add_subplot(gs[0, 1]))
    _req(fig1.add_subplot(gs[1, :]))
    fig1.tight_layout()

    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5),
                                    gridspec_kw={"wspace": 0.26})
    _settling(ax1)
    _errors(ax2)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.32", "sc-equivalent-resistor", output_dir),
        save_svg(fig2, "4.32", "sc-nonidealities", output_dir),
        _sc_resistor_principle(output_dir),
        _sc_example_design(output_dir),
        _sc_series_parallel(output_dir),
        _sc_integrator_schematic(output_dir),
        _sc_integrator_timing(output_dir),
        _sc_adder(output_dir),
        _sc_parasitic_compare(output_dir),
        _sc_ron_vgs(output_dir),
        _sc_clock_feedthrough(output_dir),
        _sc_charge_injection(output_dir),
        _sc_body_effect(output_dir),
        _sc_bottom_plate(output_dir),
        _sc_cmos_ron(output_dir),
        _sc_z_mapping(output_dir),
        _sc_integrator_z(output_dir),
        _sc_first_order_lpf(output_dir),
        _sc_biquad(output_dir),
        _sc_topology_compare(output_dir),
        _sc_sample_hold_open(output_dir),
        _sc_sample_hold_closed(output_dir),
        _sc_gain_error(output_dir),
        _sc_settling_droop_jitter(output_dir),
        _sc_jitter_example(output_dir),
        _sc_gbw_requirement(output_dir),
        _sc_ktc_sizing(output_dir),
        _sc_offset(output_dir),
        _sc_opamp_spec(output_dir),
        _sc_cap_sizing(output_dir),
        _sc_switch_sizing(output_dir),
    ]
