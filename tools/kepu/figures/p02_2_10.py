"""2.10 信号处理：调理链框图、四种滤波响应、采样保持时序。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.10"]


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=9):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=color,
                           lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=3)


def _arrow(ax, p0, p1, color="#333333", style="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11,
                                 color=color, lw=1.1, zorder=4))


def _chain(ax):
    blocks = [
        ("传感器\n/ 前端", 0.02),
        ("抗混叠\n低通", 0.24),
        ("可编程增益\n/ 缓冲", 0.46),
        ("采样保持\n(模拟开关)", 0.68),
        ("ADC", 0.90),
    ]
    for text, x in blocks:
        _box(ax, x, 0.38, 0.18, 0.34, text, fs=8.3)
    for i in range(len(blocks) - 1):
        _arrow(ax, (blocks[i][1] + 0.18, 0.55), (blocks[i + 1][1], 0.55))
    ax.text(0.59, 0.20, "时钟控制开关", ha="center", fontsize=8.2,
            color=OKABE_ITO["grey"])
    _arrow(ax, (0.77, 0.24), (0.77, 0.36), color=OKABE_ITO["grey"], style="-|>")
    ax.set_xlim(0, 1.09)
    ax.set_ylim(0.12, 0.82)
    ax.axis("off")
    ax.set_title("(a) ADC 前的信号调理链", fontsize=10)


def _filters(ax):
    w = np.logspace(-1.2, 1.2, 800)
    lpf = 1 / np.sqrt(1 + w**2)
    hpf = w / np.sqrt(1 + w**2)
    band = lpf * hpf * 2
    q = 1.8
    notch = np.abs((1 - w**2) / (1 - w**2 + 1j * w / q))
    ax.semilogx(w, 20 * np.log10(lpf), color=PRIMARY, label="低通")
    ax.semilogx(w, 20 * np.log10(hpf), color=SECONDARY, label="高通")
    ax.semilogx(w, 20 * np.log10(band), color=ACCENT, label="带通")
    ax.semilogx(w, 20 * np.log10(notch), color=OKABE_ITO["reddish_purple"],
                ls="--", label="带阻")
    ax.axvline(1.0, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.axhline(-3, color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax.text(1.08, -3.6, "-3 dB", fontsize=8, color=OKABE_ITO["grey"])
    ax.set_xlim(10**-1.2, 10**1.2)
    ax.set_ylim(-45, 5)
    ax.set_xlabel("归一化频率 $f/f_c$")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8, ncol=2)
    ax.set_title("(b) 四种基本滤波响应的分工", fontsize=10)


def _sample_hold(ax):
    fs = 12e3
    f = 1.1e3
    t = np.linspace(0, 2.0e-3, 4000)
    vin = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t)
    ts = np.arange(0, 2.0e-3, 1 / fs)
    vs = np.sin(2 * np.pi * f * ts) + 0.35 * np.sin(2 * np.pi * 4 * f * ts)
    t_edges = np.arange(len(vs) + 1) / fs
    ax.plot(t * 1e3, vin, color=OKABE_ITO["grey"], lw=1.0, label="输入")
    ax.step(t_edges * 1e3, np.r_[vs, vs[-1]], where="post", color=PRIMARY,
            lw=1.3, label="保持输出")
    ax.plot(ts * 1e3, vs, "o", ms=3.2, color=SECONDARY, label="采样点")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-1.6, 1.7)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=3)
    ax.annotate("孔径时间", xy=(0.165, 1.15), xytext=(0.03, 1.40),
                fontsize=8, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.8))
    ax.set_title("(c) 采样保持：采一下、顶一拍", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.7))
    _chain(axes[0])
    _filters(axes[1])
    _sample_hold(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.10", "signal-chain-filter-sh", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.10）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, point, save, timing


def _first_order_lpf(output_dir: Path | None) -> Path:
    """一阶低通：|A|=1/sqrt(1+(f/fc)^2)，fc 处 -3 dB / -45 度，高频每十倍频降 20 dB。"""
    fig, (axm, axp) = panel_grid(2, width=4.3, height=3.4)
    u = np.logspace(-2, 2, 800)
    mag = -10 * np.log10(1 + u**2)
    ph = -np.degrees(np.arctan(u))
    axm.semilogx(u, mag, color=PRIMARY, lw=1.9, label="实际响应")
    axm.semilogx(u, np.where(u < 1, 0.0, -20 * np.log10(np.maximum(u, 1))),
                 ls="--", color=GREY, lw=1.1, label="折线近似")
    axm.axhline(-3, color=ORANGE, ls=":", lw=1.0)
    axm.axvline(1, color=ORANGE, ls=":", lw=1.0)
    point(axm, 1, -3, "$f=f_c$：-3 dB（0.707 倍）", dx=-118, dy=20, color=ORANGE, fontsize=8.2)
    axm.text(1.2, -38, "高频每十倍频降 20 dB", fontsize=8.5, color=PRIMARY)
    axm.set_xlim(0.01, 100)
    axm.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    axm.set_ylim(-45, 8)
    axm.set_xlabel("归一化频率 $f/f_c$")
    axm.set_ylabel("增益 (dB)")
    axm.grid(True, which="both", ls="--")
    axm.legend(loc="lower left", frameon=False, fontsize=8)
    axm.set_title("(a) 幅频：低频直通，高频衰减", fontsize=10)
    axp.semilogx(u, ph, color=SECONDARY, lw=1.9)
    axp.axvline(1, color=ORANGE, ls=":", lw=1.0)
    axp.axhline(-45, color=ORANGE, ls=":", lw=1.0)
    point(axp, 1, -45, "$f=f_c$：滞后 45°", dx=-96, dy=6, color=ORANGE, fontsize=8.2)
    axp.text(2.5, -18, "低频 0° $\\to$ 高频 -90°", fontsize=8.5, color=SECONDARY)
    axp.set_xlim(0.01, 100)
    axp.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    axp.set_ylim(-95, 12)
    axp.set_xlabel("归一化频率 $f/f_c$")
    axp.set_ylabel("相位 (°)")
    axp.grid(True, which="both", ls="--")
    axp.set_title("(b) 相频：输出越来越滞后", fontsize=10)
    return save(fig, "2.10", "first-order-lpf-bode", output_dir)


def _first_order_hpf(output_dir: Path | None) -> Path:
    """一阶高通：|A|=u/sqrt(1+u^2)，fc 处 -3 dB / 超前 45 度，低频每十倍频降 20 dB。"""
    fig, (axm, axp) = panel_grid(2, width=4.3, height=3.4)
    u = np.logspace(-2, 2, 800)
    mag = 10 * np.log10(u**2 / (1 + u**2))
    ph = np.degrees(np.arctan(1 / u))
    axm.semilogx(u, mag, color=PRIMARY, lw=1.9, label="实际响应")
    axm.semilogx(u, np.where(u > 1, 0.0, 20 * np.log10(np.minimum(u, 1))),
                 ls="--", color=GREY, lw=1.1, label="折线近似")
    axm.axhline(-3, color=ORANGE, ls=":", lw=1.0)
    axm.axvline(1, color=ORANGE, ls=":", lw=1.0)
    point(axm, 1, -3, "$f=f_c$：-3 dB（0.707 倍）", dx=14, dy=22, color=ORANGE, fontsize=8.2)
    axm.text(0.012, 3.5, "低频每十倍频降 20 dB", fontsize=8.5, color=PRIMARY)
    axm.set_xlim(0.01, 100)
    axm.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    axm.set_ylim(-45, 8)
    axm.set_xlabel("归一化频率 $f/f_c$")
    axm.set_ylabel("增益 (dB)")
    axm.grid(True, which="both", ls="--")
    axm.legend(loc="lower right", frameon=False, fontsize=8)
    axm.set_title("(a) 幅频：低频被挡，高频直通", fontsize=10)
    axp.semilogx(u, ph, color=SECONDARY, lw=1.9)
    axp.axvline(1, color=ORANGE, ls=":", lw=1.0)
    axp.axhline(45, color=ORANGE, ls=":", lw=1.0)
    point(axp, 1, 45, "$f=f_c$：超前 45°", dx=-96, dy=-6, color=ORANGE, fontsize=8.2)
    axp.text(2.5, 78, "低频 90° $\\to$ 高频 0°", fontsize=8.5, color=SECONDARY)
    axp.set_xlim(0.01, 100)
    axp.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    axp.set_ylim(-12, 98)
    axp.set_xlabel("归一化频率 $f/f_c$")
    axp.set_ylabel("相位 (°)")
    axp.grid(True, which="both", ls="--")
    axp.set_title("(b) 相频：低频时输出超前", fontsize=10)
    return save(fig, "2.10", "first-order-hpf-bode", output_dir)


def _q_curves(output_dir: Path | None) -> Path:
    """二阶低通：|A|=1/sqrt((1-u^2)^2+(u/Q)^2)。
    Q=0.5 时 fc 处 -6 dB；Q=5 在 u=sqrt(1-1/(2Q^2))=0.99 处峰值约 +14 dB。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    u = np.logspace(-1.2, 1.2, 900)
    cases = [
        (0.5, GREEN, "-", "Q=0.5（临界阻尼）"),
        (0.707, PRIMARY, "-", "Q=0.707（巴特沃斯，最平坦）"),
        (1.0, SKY, "--", "Q=1"),
        (2.0, ORANGE, "-.", "Q=2"),
        (5.0, SECONDARY, "-.", "Q=5"),
    ]
    for q, c, ls, label in cases:
        mag = -10 * np.log10((1 - u**2) ** 2 + (u / q) ** 2)
        ax.semilogx(u, mag, color=c, ls=ls, lw=2.3 if abs(q - 0.707) < 1e-3 else 1.5, label=label)
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.axhline(-3, color=GREY, ls=":", lw=1.0)
    ax.text(1.32, -28, "截止频率 $f_c$", ha="left", va="center", fontsize=8.5, color="#555555")
    ax.text(0.07, -2.0, "-3 dB", fontsize=8.5, color="#555555")
    ax.plot([1], [-3], "o", color=PRIMARY, ms=5)
    ax.annotate("Q=0.707：$f_c$ 处 -3 dB，通带最平", xy=(1, -3), xytext=(0.072, 7.5),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    peak = 20 * np.log10(5 / np.sqrt(1 - 1 / 100))
    ax.plot([np.sqrt(1 - 1 / 50)], [peak], "o", color=SECONDARY, ms=5)
    ax.annotate("Q=5：$f_c$ 附近鼓起约 +14 dB", xy=(0.99, peak), xytext=(1.9, 14.5),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([1], [-6.02], "o", color=GREEN, ms=5)
    ax.annotate("Q=0.5：$f_c$ 处 -6 dB（只剩 0.5 倍）", xy=(1, -6.02), xytext=(1.25, -42.0),
                fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(10**-1.2, 10**1.2)
    ax.set_xticks([0.1, 0.3, 1, 3, 10], ["0.1", "0.3", "1", "3", "10"])
    ax.set_ylim(-45, 20)
    ax.set_xlabel("归一化频率 $f/f_c$")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8, ncol=2)
    ax.set_title("二阶低通的 Q 值决定截止频率附近是平、是鼓、还是缓", fontsize=10)
    return save(fig, "2.10", "second-order-q-curves", output_dir)


def _switched_cap(output_dir: Path | None) -> Path:
    """开关电容等效电阻：每个时钟周期搬走 q=C*V_in，I=C*V_in/T 得 R_eq=T/C。
    (c) 截止频率与时钟成正比：f_clk=100 kHz 对应 fc=1 kHz，400 kHz 对应 4 kHz。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=3.9, height=3.6)

    def sc(d):
        d += elm.SourceV().at((0, -1.3)).up().to((0, 0))
        d += elm.Label().at((-0.42, -0.65)).label("$v_{in}$")
        d += elm.Ground().at((0, -1.3))
        d += elm.Line().at((0, 0)).right().to((0.5, 0))
        d += elm.Switch().at((0.5, 0)).right().to((2.3, 0)).label("$S_1$ ($\\phi_1$)", loc="top")
        d += elm.Dot().at((2.3, 0))
        d += elm.Capacitor().at((2.3, 0)).down().to((2.3, -1.3)).label("$C$", loc="bottom")
        d += elm.Ground().at((2.3, -1.3))
        d += elm.Switch().at((2.3, 0)).right().to((4.1, 0)).label("$S_2$ ($\\phi_2$)", loc="top")
        d += elm.Line().at((4.1, 0)).right().to((4.9, 0))
        d += elm.Dot(open=True).at((4.9, 0))
        d += elm.Label().at((5.25, 0.3)).label("$v_{out}$")

    circuit(axes[0], sc)
    axes[0].set_title("(a) 两个开关一只电容", fontsize=10)

    def vc(t):
        ph = np.mod(t, 1.0)
        tau = 0.06
        hi = 1 - np.exp(-0.5 / tau)
        return np.where(ph < 0.5, 1 - np.exp(-ph / tau), hi * np.exp(-(ph - 0.5) / tau))

    rows = [
        {"name": "$\\phi_1$", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 0.5, 1), (0.5, 1, 0), (1, 1.5, 1), (1.5, 2, 0)],
         "xlabel": "时间（单位：时钟周期 $T$）"},
        {"name": "$\\phi_2$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 0.5, 0), (0.5, 1, 1), (1, 1.5, 0), (1.5, 2, 1)]},
        {"name": "$v_C$", "kind": "analog", "fn": vc, "t0": 0, "t1": 2, "ylim": (0, 1), "color": GREEN},
    ]
    timing(axes[1], rows, t_max=2,
           phases=[(0, 0.5, "采样"), (0.5, 1, "转移"), (1, 1.5, "采样"), (1.5, 2, "转移")],
           marks=[(0.5, "搬走 $q=C\\,V_{in}$")])
    axes[1].set_title("(b) 两相时钟搬电荷：$R_{eq}=T/C=1/(f_{clk}C)$", fontsize=9.5)

    ax = axes[2]
    f = np.logspace(1, 5.5, 600)
    for fclk, fc, c, lab in (
        (100e3, 1e3, PRIMARY, "$f_{clk}$=100 kHz $\\to$ $f_c$=1 kHz"),
        (400e3, 4e3, SECONDARY, "$f_{clk}$=400 kHz $\\to$ $f_c$=4 kHz"),
    ):
        mag = -10 * np.log10(1 + (f / fc) ** 2)
        ax.semilogx(f, mag, color=c, lw=1.8, label=lab)
        ax.axvline(fc, color=c, ls=":", lw=0.9)
    ax.annotate("时钟快 4 倍\n$f_c$ 也右移 4 倍", xy=(4e3, -3), xytext=(20, -38),
                fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(10, 3e5)
    ax.set_ylim(-45, 6)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax.set_title("(c) 改时钟就搬动截止频率", fontsize=10)
    return save(fig, "2.10", "switched-cap-timing", output_dir)


def _precision_rectifier(output_dir: Path | None) -> Path:
    """精密半波（非反相，二极管在反馈环内）+ 绝对值 = 半波 + 反相加法器。
    波形取峰值 0.3 V 的小信号：普通二极管 0.7 V 死区全挡掉，精密整流完整输出。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(3, width=3.9, height=3.6)

    def halfwave(d):
        op = d.add(elm.Opamp().at((0, 0)))
        d += elm.Line().at(op.in2).left().to((-0.8, -0.625))
        d += elm.Line().at((-0.8, -0.625)).down().to((-0.8, -1.2))
        d += elm.Line().at((-0.8, -1.2)).left().to((-2.4, -1.2))
        d += elm.SourceV().at((-2.4, -2.4)).up().to((-2.4, -1.2)).label("$v_i$", loc="left")
        d += elm.Ground().at((-2.4, -2.4))
        d += elm.Line().at(op.out).right().to((2.8, 0))
        d += elm.Diode().at((2.8, 0)).right().to((4.3, 0)).label("$D_1$", loc="top")
        d += elm.Dot().at((4.3, 0))
        d += elm.Line().at((4.3, 0)).right().to((5.2, 0))
        d += elm.Dot(open=True).at((5.2, 0))
        d += elm.Label().at((5.55, 0.32)).label("$v_o$")
        d += elm.Resistor().at((4.8, 0)).down().to((4.8, -1.2)).label("$R_L$", loc="bottom")
        d += elm.Ground().at((4.8, -1.2))
        d += elm.Line().at((4.3, 0)).up().to((4.3, 1.9))
        d += elm.Line().at((4.3, 1.9)).left().to((-1.4, 1.9))
        d += elm.Line().at((-1.4, 1.9)).down().to((-1.4, 0.625))
        d += elm.Line().at((-1.4, 0.625)).right().to(op.in1)
        d += elm.Dot().at((2.45, 0))
        d += elm.Diode().at((2.45, 1.9)).down().to((2.45, 0)).label("$D_2$", loc="right")

    circuit(axes[0], halfwave)
    axes[0].set_title("(a) 精密半波：$D_1$ 在反馈环内", fontsize=10)

    ax = axes[1]
    _box(ax, 0.10, 0.50, 0.35, 0.32, "A1 反相精密半波\n$v_a=-\\max(v_i,0)$", fs=7.5)
    _box(ax, 0.54, 0.50, 0.35, 0.32, "A2 反相加法\n$v_o=-(2v_a+v_i)$", fs=7.5)
    ax.text(0.0, 0.66, "$v_i$", ha="left", va="center", fontsize=9)
    _arrow(ax, (0.055, 0.66), (0.10, 0.66))
    _arrow(ax, (0.45, 0.66), (0.54, 0.66))
    ax.text(0.495, 0.73, "$v_a$", ha="center", fontsize=8.5, color=PRIMARY)
    _arrow(ax, (0.89, 0.66), (0.96, 0.66))
    ax.text(0.97, 0.66, "$|v_i|$", ha="left", va="center", fontsize=9, color=PRIMARY)
    ax.text(0.52, 0.28, "$v_i>0$：$-(2(-v_i)+v_i)=v_i$\n$v_i<0$：$-(0+v_i)=|v_i|$",
            ha="center", va="center", fontsize=8, color="#333333")
    ax.set_xlim(0.0, 1.12)
    ax.set_ylim(0.12, 0.95)
    ax.axis("off")
    ax.set_title("(b) 绝对值 = 半波 + 反相加法器", fontsize=10)

    ax = axes[2]
    t = np.linspace(0, 2, 1200)
    vin = 0.3 * np.sin(2 * np.pi * t)
    ax.plot(t, vin, color=GREY, lw=1.2, label="输入 $v_i$（峰值 0.3 V）")
    ax.plot(t, np.maximum(vin - 0.7, 0), color=SECONDARY, lw=1.8,
            label="普通二极管整流：被 0.7 V 死区全挡掉")
    ax.plot(t, np.maximum(vin, 0), color=PRIMARY, lw=1.8, label="精密半波：正半周完整")
    ax.plot(t, np.abs(vin), color=GREEN, lw=1.8, ls="--", label="精密全波：$|v_i|$")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0, 2)
    ax.set_ylim(-0.45, 0.42)
    ax.set_xlabel("时间（输入周期）")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=7)
    ax.set_title("(c) 0.3 V 小信号：普通 vs 精密", fontsize=10)
    return save(fig, "2.10", "precision-rectifier", output_dir)


def _peak_detector(output_dir: Path | None) -> Path:
    """峰值检测：D 在运放反馈环内，C_H 记住峰值，R 决定跌落（tau=RC_H=500k*10n=5 ms）。
    输入 2 kHz 正弦，幅度 0~1 ms 为 1 V、之后为 2.5 V。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(2, width=4.5, height=3.5)

    def peak(d):
        op = d.add(elm.Opamp().at((0, 0)))
        d += elm.Line().at(op.in2).left().to((-0.8, -0.625))
        d += elm.Line().at((-0.8, -0.625)).down().to((-0.8, -1.2))
        d += elm.Line().at((-0.8, -1.2)).left().to((-2.4, -1.2))
        d += elm.SourceV().at((-2.4, -2.4)).up().to((-2.4, -1.2)).label("$v_i$", loc="left")
        d += elm.Ground().at((-2.4, -2.4))
        d += elm.Line().at(op.out).right().to((2.8, 0))
        d += elm.Diode().at((2.8, 0)).right().to((4.3, 0)).label("$D$", loc="top")
        d += elm.Dot().at((4.3, 0))
        d += elm.Line().at((4.3, 0)).right().to((5.6, 0))
        d += elm.Dot(open=True).at((5.6, 0))
        d += elm.Label().at((5.95, 0.32)).label("$v_o$")
        d += elm.Capacitor().at((4.3, 0)).down().to((4.3, -1.3)).label("$C_H$", loc="bottom")
        d += elm.Ground().at((4.3, -1.3))
        d += elm.Resistor().at((5.1, 0)).down().to((5.1, -1.3)).label("$R$", loc="bottom")
        d += elm.Ground().at((5.1, -1.3))
        d += elm.Line().at((5.6, 0)).up().to((5.6, 1.9))
        d += elm.Line().at((5.6, 1.9)).left().to((-1.4, 1.9))
        d += elm.Line().at((-1.4, 1.9)).down().to((-1.4, 0.625))
        d += elm.Line().at((-1.4, 0.625)).right().to(op.in1)
        d += elm.Label().at((2.3, -2.5)).label("$R$ 泄放电荷，决定跌落快慢", fontsize=8,
                                               color=OKABE_ITO["grey"])

    circuit(axes[0], peak)
    axes[0].set_title("(a) 二极管 + 保持电容 + 运放", fontsize=10)

    ax = axes[1]
    t = np.linspace(0, 3.0, 6001)
    vin = np.where(t < 1.0, 1.0, 2.5) * np.sin(2 * np.pi * 2.0 * t)
    tau = 5.0
    dt = t[1] - t[0]
    vout = np.empty_like(t)
    v = 0.0
    for i in range(len(t)):
        v = vin[i] if vin[i] > v else v * np.exp(-dt / tau)
        vout[i] = v
    ax.plot(t, vin, color=GREY, lw=1.1, label="输入 $v_i$")
    ax.plot(t, vout, color=PRIMARY, lw=1.8, label="输出 $v_o$")
    ax.annotate("峰值 1.0 V 被记住", xy=(0.27, 1.0), xytext=(0.05, 1.85), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("输入变大，跟到新峰值 2.5 V", xy=(1.27, 2.5), xytext=(1.15, 3.5), fontsize=8.5,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("跌落：$\\tau=R\\,C_H$=5 ms", xy=(1.6, 2.38),
                xytext=(0.05, 2.95), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 3)
    ax.set_ylim(-3.1, 4.0)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("(b) 只升不降：输入回落后输出停在峰值", fontsize=10)
    return save(fig, "2.10", "peak-detector", output_dir)


def _sample_hold_timing(output_dir: Path | None) -> Path:
    """采样保持电路与三行时序。示意参数：T=10 us（100 kSPS），采样窗 1 us，输入 15 kHz。
    实际 C_H=10 pF、R_on=100 欧时 tau=1 ns，孔径与跌落为 ns 级，图中放大示意。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(2, width=4.9, height=3.6)

    def sh(d):
        d += elm.SourceV().at((0, -1.3)).up().to((0, 0)).label("$v_i$", loc="left")
        d += elm.Ground().at((0, -1.3))
        d += elm.Line().at((0, 0)).right().to((0.5, 0))
        d += elm.Switch().at((0.5, 0)).right().to((2.3, 0)).label("$S$", loc="top")
        d += elm.Dot().at((2.3, 0))
        d += elm.Capacitor().at((2.3, 0)).down().to((2.3, -1.3)).label("$C_H$", loc="bottom")
        d += elm.Ground().at((2.3, -1.3))
        d += elm.Line().at((1.4, 0)).down().to((1.4, -0.85)).color(OKABE_ITO["grey"]).linestyle("--")
        d += elm.Label().at((0.9, -1.8)).label("采样/保持控制", color=OKABE_ITO["grey"], fontsize=8)
        op = d.add(elm.Opamp().at((3.2, 0)))
        d += elm.Line().at((2.3, 0)).right().to((2.8, 0))
        d += elm.Line().at((2.8, 0)).down().to((2.8, -0.625))
        d += elm.Line().at((2.8, -0.625)).right().to(op.in2)
        d += elm.Line().at(op.out).right().to((6.4, 0))
        d += elm.Dot().at((5.9, 0))
        d += elm.Dot(open=True).at((6.4, 0))
        d += elm.Label().at((6.75, 0.32)).label("$v_o$")
        d += elm.Line().at((5.9, 0)).up().to((5.9, 1.6))
        d += elm.Line().at((5.9, 1.6)).left().to((2.8, 1.6))
        d += elm.Line().at((2.8, 1.6)).down().to((2.8, 0.625))
        d += elm.Line().at((2.8, 0.625)).right().to(op.in1)
        d += elm.Label().at((4.3, -1.8)).label("电压跟随器（放大倍数约 1 的缓冲）",
                                               fontsize=8, color=OKABE_ITO["grey"])

    circuit(axes[0], sh)
    axes[0].set_title("(a) 模拟开关 + 保持电容 + 跟随器", fontsize=10)

    ax = axes[1]
    t = np.linspace(0, 20, 4001)
    vin = np.sin(2 * np.pi * 0.015 * t)
    ctrl = np.where((t < 1.0) | ((t >= 10.0) & (t < 11.0)), 1.0, 0.0)
    vout = np.copy(vin)
    for a, b in ((1.0, 10.0), (11.0, 20.0)):
        m = (t >= a) & (t < b)
        v0 = vin[np.searchsorted(t, a) - 1]
        vout[m] = v0 - 0.03 * (t[m] - a) / (b - a)
    ax.plot(t, 2.6 + 0.8 * ctrl, color=PRIMARY, lw=1.5)
    ax.plot(t, 0.8 * vin, color=GREY, lw=1.1)
    ax.plot(t, -1.4 + 0.8 * vout, color=SECONDARY, lw=1.8)
    for x0, x1 in ((0.0, 1.0), (10.0, 11.0)):
        ax.axvspan(x0, x1, color=PRIMARY, alpha=0.12, lw=0)
    ax.text(-1.7, 3.0, "控制", ha="left", va="center", fontsize=9)
    ax.text(-1.7, 0.0, "输入", ha="left", va="center", fontsize=9)
    ax.text(-1.7, -1.4, "输出", ha="left", va="center", fontsize=9)
    ax.text(0.5, 3.62, "采样", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(5.5, 3.62, "保持", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("采样：跟着输入充", xy=(0.6, -1.40), xytext=(1.6, -2.45),
                fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("保持：断开后定格（跌落放大示意）", xy=(6.0, -1.33), xytext=(6.2, -2.45),
                fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("孔径时间：保持指令到开关断开（ns 级）", xy=(1.0, 2.62), xytext=(1.4, 1.75),
                fontsize=8.2, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(-1.8, 20.4)
    ax.set_ylim(-2.95, 3.9)
    ax.set_yticks([])
    ax.set_xlabel("时间 (μs)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("(b) 控制、输入、输出三行时序", fontsize=10)
    return save(fig, "2.10", "sample-hold-timing", output_dir)


def _sample_hold_settle(output_dir: Path | None) -> Path:
    """走一遍配图：tau=1 ns，12 位需 ln(4096)=8.32 个 tau 即 8.3 ns，占 10 us 周期 0.083%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    x = np.linspace(0, 10, 600)
    y = 1 - np.exp(-x)
    ax1.plot(x, y, color=PRIMARY, lw=1.9)
    lsb = 1 - 1 / 4096
    ax1.axhline(lsb, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(0.2, lsb + 0.02, "12 位 1 LSB（0.024%）", fontsize=8.5, color=SECONDARY)
    n = np.log(4096)
    ax1.axvline(n, color=SECONDARY, ls=":", lw=1.0)
    ax1.plot([n], [1 - np.exp(-n)], "o", color=SECONDARY, ms=5)
    ax1.text(n - 0.2, 0.7, "8.3$\\tau$ 才进入\n1 LSB 以内", ha="right", fontsize=8.5, color=SECONDARY)
    for k, txt in ((1, "63%"), (3, "95%"), (5, "99.3%")):
        ax1.plot([k], [1 - np.exp(-k)], "o", color=GREY, ms=4)
        ax1.text(k, 1 - np.exp(-k) - 0.14, txt, ha="center", fontsize=8, color="#555555")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 1.14)
    ax1.set_xlabel("时间（以 $\\tau$ 为单位）")
    ax1.set_ylabel("充到终值的比例")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 12 位要 8.3 个 $\\tau$ 才稳", fontsize=10)

    ax2.add_patch(Rectangle((0, 0.35), 10, 0.3, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax2.add_patch(Rectangle((0, 0.35), 0.0083, 0.3, facecolor=SECONDARY, edgecolor=SECONDARY, lw=1.0))
    ax2.annotate("采集 8.3 ns（占周期 0.083%）", xy=(0.0083, 0.5), xytext=(1.8, 0.86),
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(5.4, 0.5, "保持 10 μs：跟随器稳住，等 ADC 读走", ha="center", va="center",
             fontsize=8.5, color="#333333")
    ax2.annotate("", xy=(10, 0.2), xytext=(0, 0.2),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax2.text(5, 0.04, "一个采样周期 T=10 μs（100 kSPS）", ha="center", fontsize=8.5, color="#555555")
    ax2.set_xlim(-0.3, 10.6)
    ax2.set_ylim(-0.05, 1.1)
    ax2.set_yticks([])
    ax2.set_xlabel("时间 (μs)")
    ax2.set_title("(b) 采集只占周期的千分之一", fontsize=10)
    return save(fig, "2.10", "sample-hold-settle", output_dir)


def _vf_charge_balance(output_dir: Path | None) -> Path:
    """电荷平衡型 V/F：积分斜率正比 V_in，撞阈值后定时回灌定电荷 Q。
    取 K=10 kHz/V：1 V 对应 10 kHz（T=100 us），2 V 对应 20 kHz（T=50 us）。"""
    fig, axes = panel_grid(3, width=3.9, height=3.6)

    ax = axes[0]
    _box(ax, 0.04, 0.58, 0.26, 0.26, "积分器\n($-\\int$)", fs=8.5)
    _box(ax, 0.38, 0.58, 0.20, 0.26, "比较器\n过零", fs=8.5)
    _box(ax, 0.66, 0.58, 0.28, 0.26, "单稳态\n定时 $T$", fs=8.5)
    _box(ax, 0.38, 0.10, 0.58, 0.26, "开关 + 定电荷源\n每次回灌 $Q=C\\,V_{ref}$", fs=7.5)
    ax.text(-0.08, 0.80, "$V_{in}$", ha="left", va="center", fontsize=8.5)
    _arrow(ax, (-0.09, 0.71), (0.04, 0.71))
    _arrow(ax, (0.30, 0.71), (0.38, 0.71))
    ax.text(0.34, 0.90, "锯齿", ha="center", fontsize=7.5, color="#555555")
    _arrow(ax, (0.58, 0.71), (0.66, 0.71))
    ax.text(0.62, 0.90, "触发", ha="center", fontsize=7.5, color="#555555")
    _arrow(ax, (0.80, 0.58), (0.80, 0.36))
    ax.text(0.82, 0.47, "定时 $T$", ha="left", va="center", fontsize=7.8, color="#333333")
    _arrow(ax, (0.38, 0.23), (0.17, 0.23))
    _arrow(ax, (0.17, 0.23), (0.17, 0.58))
    ax.text(0.28, 0.42, "回灌 $Q$", ha="left", fontsize=7.8, color="#333333")
    _arrow(ax, (0.94, 0.71), (1.04, 0.71))
    ax.text(1.05, 0.78, "$f_{out}$", ha="left", fontsize=8.5)
    ax.text(0.52, 0.02, "斜率正比 $V_{in}$：撞阈值越快，$f_{out}$ 越高", ha="center",
            fontsize=7.8, color="#555555")
    ax.set_xlim(-0.12, 1.18)
    ax.set_ylim(0.0, 1.02)
    ax.axis("off")
    ax.set_title("(a) 电荷平衡型 V/F 的闭环", fontsize=10)

    ax = axes[1]
    t = np.linspace(0, 300e-6, 9000)
    for vin, c, lab in ((1.0, PRIMARY, "$V_{in}$=1 V $\\to$ 10 kHz"), (2.0, SECONDARY, "$V_{in}$=2 V $\\to$ 20 kHz")):
        T = 1 / (10e3 * vin)
        ax.plot(t * 1e6, (t % T) / T, color=c, lw=1.6, label=lab)
    ax.axhline(1.0, color=GREY, ls="--", lw=1.0)
    ax.text(8, 1.07, "比较器阈值：一到就复位", fontsize=8, color="#555555")
    ax.set_xlim(0, 300)
    ax.set_ylim(-0.05, 1.5)
    ax.set_xlabel("时间 (μs)")
    ax.set_ylabel("积分器输出（归一化）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="none", fontsize=7.5)
    ax.set_title("(b) 输入电压加倍，锯齿变密一倍", fontsize=10)

    ax = axes[2]
    v = np.linspace(0, 5, 200)
    k = 10.0
    ax.plot(v, k * v, color=PRIMARY, lw=1.8)
    for vv in (1, 2, 5):
        ax.plot([vv], [k * vv], "o", color=SECONDARY, ms=5)
        if vv == 1:
            ax.text(vv + 0.12, k * vv + 2.2, "%d V $\\to$ %d kHz" % (vv, int(k * vv)),
                    fontsize=8, color=SECONDARY)
        else:
            ax.text(vv - 0.12, k * vv + 2.2, "%d V $\\to$ %d kHz" % (vv, int(k * vv)),
                    ha="right", fontsize=8, color=SECONDARY)
    ax.text(0.25, 44, "斜率就是 $K$（Hz/V）", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(0, 5.8)
    ax.set_ylim(0, 58)
    ax.set_xlabel("输入电压 $V_{in}$ (V)")
    ax.set_ylabel("输出频率 $f_{out}$ (kHz)")
    ax.grid(True, ls="--")
    ax.set_title("(c) 频率与输入电压成正比", fontsize=10)
    return save(fig, "2.10", "vf-charge-balance", output_dir)


def _comparator_zero_cross(output_dir: Path | None) -> Path:
    """电压比较器：开环增益极大，传输特性几乎是竖线；零交叉比较器把正弦变成方波。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    vin = np.linspace(-2, 2, 801)
    ax1.plot(vin, 5.0 * np.tanh(vin / 0.01), color=PRIMARY, lw=1.8)
    ax1.axvline(0, color=GREY, ls="--", lw=1.0)
    ax1.axhline(5, color=GREY, ls=":", lw=0.9)
    ax1.axhline(-5, color=GREY, ls=":", lw=0.9)
    ax1.text(-1.9, 5.7, "$V_{OH}$=+5 V", fontsize=8.5, color="#555555")
    ax1.text(-1.9, -6.9, "$V_{OL}$=-5 V", fontsize=8.5, color="#555555")
    ax1.text(0.08, -1.2, "$V_{REF}$=0（零交叉）", fontsize=8.5, color="#555555")
    ax1.annotate("过渡区几乎是一条竖线", xy=(0.01, 2.5), xytext=(0.45, 3.4), fontsize=8.5,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_xlim(-2, 2)
    ax1.set_ylim(-7.2, 7.2)
    ax1.set_xlabel("输入电压 $v_i$ (V)")
    ax1.set_ylabel("输出电压 $v_o$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 传输特性：开环增益极大", fontsize=10)

    t = np.linspace(0, 2, 1200)
    s = np.sin(2 * np.pi * t)
    ax2.plot(t, 1.7 + 0.9 * s, color=GREY, lw=1.2)
    ax2.plot(t, -1.7 + 0.9 * np.where(s > 0, 1.0, -1.0), color=PRIMARY, lw=1.5)
    for k in (0.0, 0.5, 1.0, 1.5, 2.0):
        ax2.axvline(k, color=GREY, ls=":", lw=0.9)
    ax2.text(-0.28, 1.7, "输入 $v_i$", ha="left", va="center", fontsize=8.5)
    ax2.text(-0.28, -1.7, "输出 $v_o$", ha="left", va="center", fontsize=8.5)
    ax2.text(0.05, 2.95, "过零就翻转", fontsize=8.5, color=PRIMARY)
    ax2.text(1.05, -2.95, "$V_{OH}$ / $V_{OL}$ 只有两档", fontsize=8.5, color="#555555")
    ax2.set_xlim(-0.35, 2.05)
    ax2.set_ylim(-3.3, 3.3)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（输入周期）")
    ax2.set_title("(b) 零交叉比较器：正弦进、方波出", fontsize=10)
    return save(fig, "2.10", "comparator-zero-cross", output_dir)


def _schmitt_hysteresis(output_dir: Path | None) -> Path:
    """反相施密特：U_T+ = +V_OH*R2/(R1+R2) = +2.5 V，U_T- = -2.5 V，滞回宽度 5 V。
    波形：3.2 V 正弦加噪声，普通比较器在过零处抖动，施密特每周期只翻两次。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    voh, vol, utp, utm = 5.0, -5.0, 2.5, -2.5
    ax1.plot([-6, utp], [voh, voh], color=PRIMARY, lw=1.9)
    ax1.plot([utp, utp], [voh, vol], color=SECONDARY, lw=1.9)
    ax1.plot([6, utm], [vol, vol], color=PRIMARY, lw=1.9)
    ax1.plot([utm, utm], [vol, voh], color=SECONDARY, lw=1.9)
    ax1.axvline(utp, color=GREY, ls=":", lw=0.9)
    ax1.axvline(utm, color=GREY, ls=":", lw=0.9)
    ax1.annotate("", xy=(-1.0, voh), xytext=(-3.2, voh),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.annotate("", xy=(0.0, vol), xytext=(2.0, vol),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.text(-5.8, 5.6, "输入增大：保持高电平 $V_{OH}$", fontsize=8.2, color="#555555")
    ax1.text(3.0, -6.2, "输入减小：保持低电平 $V_{OL}$", fontsize=8.2, color="#555555", ha="right")
    ax1.text(2.65, 0.6, "$U_{T+}$=+2.5 V", fontsize=8.5, color=SECONDARY)
    ax1.text(-2.65, 0.6, "$U_{T-}$=-2.5 V", fontsize=8.5, color=SECONDARY, ha="right")
    ax1.annotate("", xy=(utp, 6.4), xytext=(utm, 6.4),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax1.text(0.0, 6.9, "滞回宽度 $\\Delta U$=5 V", ha="center", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(-6, 6)
    ax1.set_ylim(-7.2, 7.8)
    ax1.set_xlabel("输入电压 $v_i$ (V)")
    ax1.set_ylabel("输出电压 $v_o$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 滞回特性：两个门槛，来回走不同的路", fontsize=10)

    rng = np.random.default_rng(3)
    t = np.linspace(0, 2.0, 2001)
    vin = 3.2 * np.sin(2 * np.pi * t) + 0.55 * rng.standard_normal(t.size)
    out_cmp = np.where(vin > 0, 1.0, -1.0)
    state = 1
    out_sch = np.empty_like(vin)
    for i, v in enumerate(vin):
        if state > 0 and v > utp:
            state = -1
        elif state < 0 and v < utm:
            state = 1
        out_sch[i] = state
    ax2.plot(t, 3.0 + 0.5 * vin, color=GREY, lw=1.0)
    ax2.plot(t, 0.0 + 0.55 * out_cmp, color=SECONDARY, lw=1.3, ls="--")
    ax2.plot(t, -1.8 + 0.55 * out_sch, color=PRIMARY, lw=1.7)
    for lv, txt in ((utp, "$U_{T+}$"), (utm, "$U_{T-}$")):
        ax2.axhline(3.0 + 0.5 * lv, color=ORANGE, ls=":", lw=1.0)
        ax2.text(2.02, 3.0 + 0.5 * lv, txt, fontsize=8, color=ORANGE, va="center")
    ax2.text(-0.33, 3.0, "含噪声\n的输入", ha="left", va="center", fontsize=8.2)
    ax2.text(-0.33, 0.0, "普通\n比较器", ha="left", va="center", fontsize=8.2, color=SECONDARY)
    ax2.text(-0.33, -1.8, "施密特\n输出", ha="left", va="center", fontsize=8.2, color=PRIMARY)
    ax2.annotate("过零处被噪声\n反复触发", xy=(0.5, 0.42), xytext=(0.62, 0.95), fontsize=8.2,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("每周期只翻两次，边沿干净", xy=(0.58, -1.25), xytext=(0.75, -2.95), fontsize=8.2,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(-0.42, 2.25)
    ax2.set_ylim(-3.4, 5.1)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（输入周期）")
    ax2.set_title("(b) 带噪声的慢变输入：整形与去抖", fontsize=10)
    return save(fig, "2.10", "schmitt-hysteresis", output_dir)


def _relaxation_osc(output_dir: Path | None) -> Path:
    """施密特 + RC 弛张振荡器：R1=10k 接地、R2=20k 接输出，beta=R1/(R1+R2)=1/3；
    V_sat=12 V 时阈值 +-4 V；R=10k、C=10n 时 T=2RC*ln(1+2R1/R2)=0.1386 ms（约 7.2 kHz）。"""
    import schemdraw.elements as elm

    fig, axes = panel_grid(2, width=4.9, height=3.6)

    def relax(d):
        op = d.add(elm.Opamp().at((0, 0)))
        d += elm.Line().at(op.in1).left().to((-1.8, 0.625))
        d += elm.Dot().at((-1.8, 0.625))
        d += elm.Capacitor().at((-1.8, 0.625)).down().to((-1.8, 0.0)).label("$C$", loc="bottom")
        d += elm.Ground().at((-1.8, 0.0))
        d += elm.Line().at((-1.8, 0.625)).up().to((-1.8, 2.1))
        d += elm.Resistor().at((-1.8, 2.1)).right().to((0.2, 2.1)).label("$R$", loc="top")
        d += elm.Line().at((0.2, 2.1)).right().to((3.8, 2.1))
        d += elm.Line().at((3.8, 2.1)).down().to((3.8, 0))
        d += elm.Line().at(op.in2).left().to((-1.0, -0.625))
        d += elm.Dot().at((-1.0, -0.625))
        d += elm.Line().at((-1.0, -0.625)).left().to((-2.4, -0.625))
        d += elm.Resistor().at((-2.4, -0.625)).down().to((-2.4, -1.5)).label("$R_1$", loc="bottom")
        d += elm.Ground().at((-2.4, -1.5))
        d += elm.Line().at((-1.0, -0.625)).down().to((-1.0, -1.6))
        d += elm.Line().at((-1.0, -1.6)).right().to((0.2, -1.6))
        d += elm.Resistor().at((0.2, -1.6)).right().to((1.6, -1.6)).label("$R_2$", loc="bottom")
        d += elm.Line().at((1.6, -1.6)).right().to((3.8, -1.6))
        d += elm.Line().at((3.8, -1.6)).up().to((3.8, 0))
        d += elm.Dot().at((3.8, 0))
        d += elm.Line().at(op.out).right().to((4.8, 0))
        d += elm.Dot(open=True).at((4.8, 0))
        d += elm.Label().at((5.15, 0.32)).label("$v_o$")


    circuit(axes[0], relax)
    axes[0].set_title("(a) 施密特触发器 + RC", fontsize=10)

    ax = axes[1]
    R, C = 10e3, 10e-9
    tau = R * C
    vsat, r1, r2 = 12.0, 10e3, 20e3
    beta = r1 / (r1 + r2)
    ut = vsat * beta
    half = tau * np.log((1 + beta) / (1 - beta))
    T = 2 * half
    ts, vs, os_ = [], [], []
    t0, state, v0 = 0.0, 1, -ut
    while t0 < 3 * T:
        tt = np.linspace(t0, min(t0 + half, 3 * T), 300)
        vv = vsat * state + (v0 - vsat * state) * np.exp(-(tt - t0) / tau)
        ts.append(tt)
        vs.append(vv)
        os_.append(np.full_like(tt, vsat * state))
        v0 = vsat * state + (v0 - vsat * state) * np.exp(-half / tau)
        state = -state
        t0 += half
    t_all = np.concatenate(ts) * 1e3
    ax.plot(t_all, np.concatenate(os_), color=SECONDARY, lw=1.5, ls="--", label="输出 $v_o$（方波）")
    ax.plot(t_all, np.concatenate(vs), color=PRIMARY, lw=1.8, label="电容电压 $v_C$（三角波）")
    ax.axhline(ut, color=GREY, ls=":", lw=1.0)
    ax.axhline(-ut, color=GREY, ls=":", lw=1.0)
    ax.text(0.005, ut + 0.9, "$U_{T+}$=+4 V", fontsize=8.5, color="#555555")
    ax.text(0.005, -ut - 2.4, "$U_{T-}$=-4 V", fontsize=8.5, color="#555555")
    ax.annotate("", xy=(1.5 * T * 1e3, 8.6), xytext=(0.5 * T * 1e3, 8.6),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(1.0 * T * 1e3, 9.6, "$T=2RC\\cdot\\ln(1+2R_1/R_2)$=0.139 ms（7.2 kHz）",
            ha="center", fontsize=8.2, color=ORANGE)
    ax.set_xlim(0, 3 * T * 1e3)
    ax.set_ylim(-14.5, 15.0)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="center", bbox_to_anchor=(0.5, 0.2), ncol=2, frameon=False, fontsize=8)
    ax.set_title("(b) 电容在 $\\pm$4 V 间往返，输出自动翻面", fontsize=10)
    return save(fig, "2.10", "relaxation-osc-schmitt", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _panels(output_dir),
        _first_order_lpf(output_dir),
        _first_order_hpf(output_dir),
        _q_curves(output_dir),
        _switched_cap(output_dir),
        _precision_rectifier(output_dir),
        _peak_detector(output_dir),
        _sample_hold_timing(output_dir),
        _sample_hold_settle(output_dir),
        _vf_charge_balance(output_dir),
        _comparator_zero_cross(output_dir),
        _schmitt_hysteresis(output_dir),
        _relaxation_osc(output_dir),
    ]
