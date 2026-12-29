"""2.12 稳压电源：线性稳压环路、Buck 拓扑、线性与开关效率对比。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREY, ORANGE, circuit, panel_grid, save, timing

CHAPTERS = ["2.12"]


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=8.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=color,
                           lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=3)


def _arrow(ax, p0, p1, color="#333333", style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11,
                                 color=color, lw=1.1, linestyle=ls, zorder=4))


def _linear(ax):
    _box(ax, 0.02, 0.62, 0.16, 0.22, "V_ref\n(齐纳)", color=OKABE_ITO["grey"],
         fc="#F2F2F2")
    _box(ax, 0.26, 0.62, 0.18, 0.22, "误差放大")
    _box(ax, 0.50, 0.62, 0.20, 0.22, "调整管\n(线性区)", color=SECONDARY,
         fc="#FCE9D6")
    _box(ax, 0.22, 0.20, 0.24, 0.20, "取样 R1 / R2", color=OKABE_ITO["grey"],
         fc="#F7F7F7")

    _arrow(ax, (0.10, 0.62), (0.10, 0.46))
    _arrow(ax, (0.10, 0.46), (0.22, 0.30))
    _arrow(ax, (0.84, 0.32), (0.46, 0.30))
    _arrow(ax, (0.34, 0.40), (0.34, 0.62))
    _arrow(ax, (0.18, 0.73), (0.26, 0.73))
    _arrow(ax, (0.44, 0.73), (0.50, 0.73))
    _arrow(ax, (0.70, 0.73), (0.84, 0.73))
    ax.text(0.86, 0.79, "V_out", fontsize=9)
    ax.text(0.56, 0.89, "V_in", fontsize=8)
    _arrow(ax, (0.60, 0.88), (0.60, 0.84))
    _arrow(ax, (0.84, 0.66), (0.84, 0.34))
    ax.text(0.77, 0.42, "负载", fontsize=8)
    ax.text(0.50, 0.10, "多余压差全部变成热：$P=(V_{in}-V_{out})I$",
            ha="center", fontsize=8, color=SECONDARY)
    ax.set_xlim(0, 0.98)
    ax.set_ylim(0.06, 0.92)
    ax.axis("off")
    ax.set_title("(a) 线性稳压：调整管当可调电阻", fontsize=10)


def _buck(ax):
    _box(ax, 0.04, 0.62, 0.16, 0.22, "开关管\nPWM")
    _box(ax, 0.40, 0.62, 0.20, 0.22, "电感 L\n(储能)", color=ACCENT,
         fc="#E3F1E9")
    _box(ax, 0.66, 0.20, 0.16, 0.18, "C_out", color=OKABE_ITO["grey"],
         fc="#F7F7F7")
    _box(ax, 0.24, 0.20, 0.18, 0.18, "续流\n二极管", color=OKABE_ITO["grey"],
         fc="#F7F7F7")
    _box(ax, 0.42, 0.10, 0.20, 0.14, "PWM 控制", color=OKABE_ITO["grey"],
         fc="#F2F2F2", fs=8)

    _arrow(ax, (0.20, 0.73), (0.40, 0.73))
    _arrow(ax, (0.60, 0.73), (0.78, 0.73))
    ax.text(0.83, 0.78, "V_out", fontsize=9)
    _arrow(ax, (0.78, 0.66), (0.78, 0.38), color=SECONDARY, style="-")
    _arrow(ax, (0.30, 0.73), (0.30, 0.38), color=SECONDARY, style="-")
    ax.text(0.33, 0.47, "开关节点", fontsize=8, color=SECONDARY)
    ax.text(0.52, 0.38, "占空比 D", fontsize=8, color=OKABE_ITO["grey"])
    ax.text(0.50, 0.03, "$V_{out}=D\\,V_{in}$，电感把开关脉冲“抹平”",
            ha="center", fontsize=8, color=PRIMARY)
    ax.set_xlim(0, 0.98)
    ax.set_ylim(0.0, 0.92)
    ax.axis("off")
    ax.set_title("(b) Buck：开关 + 电感 + 电容", fontsize=10)


def _efficiency(ax):
    vin = np.linspace(5.5, 24, 400)
    vout = 5.0
    linear = 100 * vout / vin
    buck = 0.90 * 100 * np.ones_like(vin)
    ax.plot(vin, linear, color=SECONDARY, label="线性（5 V 输出）")
    ax.plot(vin, buck, color=PRIMARY, label="开关（典型 90%）")
    ax.set_xlabel("输入电压 $V_{in}$ (V)")
    ax.set_ylabel("效率 (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(5.5, 24)
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.annotate("压差越大，线性电源越亏", xy=(20, 25), xytext=(10.5, 55),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("(c) 效率：小压差线性可接受，大压差选开关", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.7))
    _linear(axes[0])
    _buck(axes[1])
    _efficiency(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.12", "regulator-topologies", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.12）：公式配图与算例配图
# ---------------------------------------------------------------------------


def _gnd(ax, x, y):
    ax.plot([x - 0.22, x + 0.22], [y, y], color="#333333", lw=1.4)
    ax.plot([x - 0.14, x + 0.14], [y - 0.12, y - 0.12], color="#333333", lw=1.2)
    ax.plot([x - 0.07, x + 0.07], [y - 0.24, y - 0.24], color="#333333", lw=1.0)


def _power_chain(output_dir: Path | None) -> Path:
    """基本组成：变压器、整流、滤波、稳压四块，下方画各级电压波形。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.8, 4.2))
    xs = [0.2, 2.75, 5.3, 7.85]
    titles = [
        "1 变压器\n220 V 交流 $\\to$ 12 V 交流",
        "2 整流\n交流变单向脉动",
        "3 滤波\n电容把脉动填平",
        "4 稳压\n钉住 5 V 输出",
    ]
    for i, (x0, text) in enumerate(zip(xs, titles)):
        _box(ax, x0, 3.35, 2.15, 0.85, text, fs=8.8,
             color=SECONDARY if i == 3 else PRIMARY,
             fc="#FCE9D6" if i == 3 else "#EAF2F8")
        if i < 3:
            _arrow(ax, (x0 + 2.15, 3.775), (xs[i + 1], 3.775))
        ax.plot([x0 + 1.075, x0 + 1.075], [3.35, 2.42], ls=":", color=GREY, lw=1.0)

    t = np.linspace(0, 4 * np.pi, 400)
    xx = [xs[i] + 0.16 + 1.83 * t / (4 * np.pi) for i in range(4)]
    ax.plot([xs[0] + 0.16, xs[0] + 1.99], [1.44, 1.44], color=GREY, ls=":", lw=0.9)
    for i in range(1, 4):
        ax.plot([xs[i] + 0.16, xs[i] + 1.99], [0.8, 0.8], color=GREY, ls=":", lw=0.9)
    ax.plot(xx[0], 1.44 + 0.64 * np.sin(t), color=PRIMARY, lw=1.6)
    ax.plot(xx[1], 0.8 + 1.28 * np.abs(np.sin(t)), color=PRIMARY, lw=1.6)
    v_filt = 17.0 - 2.0 * (1 - np.abs(np.sin(t))) ** 2
    ax.plot(xx[2], 0.8 + 0.0753 * v_filt, color=PRIMARY, lw=1.6)
    ax.plot(xx[3], 0.8 + 0.0753 * (5.0 + 0.05 * np.sin(2 * t)), color=SECONDARY, lw=1.8)

    labels = ["正弦交流", "脉动直流", "带纹波", "平滑直流 5 V"]
    values = ["峰值 $\\pm 17$ V", "峰值 17 V", "约 15~17 V", "5 V"]
    for i, (x0, lab, val) in enumerate(zip(xs, labels, values)):
        ax.text(x0 + 1.075, 0.36, lab, ha="center", fontsize=8.5,
                color=SECONDARY if i == 3 else "#333333")
        ax.text(x0 + 0.16, 1.42 if i == 3 else 2.28, val, fontsize=7.8, color="#555555")
    ax.text(5.0, 0.02, "每一级都把波形变得更平：整流翻正负半周，滤波用电容填谷，稳压再用负反馈钉住输出",
            ha="center", fontsize=8.2, color="#555555")
    ax.set_xlim(-0.15, 10.2)
    ax.set_ylim(-0.08, 4.35)
    ax.axis("off")
    ax.set_title("电源链四步：变压器 $\\to$ 整流 $\\to$ 滤波 $\\to$ 稳压", fontsize=10.5)
    return save(fig, "2.12", "regulator-power-chain", output_dir)


def _regulator_metrics(output_dir: Path | None) -> Path:
    """稳压指标三把尺子：稳压系数、输出电阻、纹波抑制比各画示意。"""
    fig, axes = panel_grid(3, width=3.6, height=3.1)
    t = np.linspace(0, 1, 400)

    ax = axes[0]
    ax.plot(t, 5.0 * np.sin(2 * np.pi * t), color=SECONDARY, lw=1.8)
    ax.plot(t, 0.05 * np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.text(0.27, 5.8, "输入变化 $\\pm 5\\%$", ha="left", fontsize=8.2, color=SECONDARY)
    ax.text(0.62, 0.9, "输出只变 $\\pm 0.05\\%$\n（几乎贴着 0 线）", fontsize=7.8, color=PRIMARY)
    ax.text(0.02, -5.9, "$S_V=0.05\\%/5\\%=0.01$", fontsize=8.6, color=PRIMARY)
    ax.set_xlim(0, 1)
    ax.set_ylim(-6.6, 7.2)
    ax.set_xlabel("时间（归一化）")
    ax.set_ylabel("相对变化 (%)")
    ax.grid(True, ls="--")
    ax.set_title("(a) 稳压系数：输入波动被挡掉多少", fontsize=9.3)

    i_o = np.linspace(0, 2, 200)
    ax = axes[1]
    ax.plot(i_o, 5.0 - 0.05 * i_o, color=PRIMARY, lw=1.9)
    ax.plot([0, 2], [5.0, 4.9], "o", color=SECONDARY, ms=5)
    ax.text(0.15, 5.006, "0 A：5.00 V", fontsize=7.8, color=SECONDARY)
    ax.text(1.35, 4.878, "2 A：4.90 V", fontsize=7.8, color=SECONDARY)
    ax.text(0.08, 4.868, "下降 0.10 V / 增加 2 A\n$R_o=0.05\\ \\Omega$", fontsize=8.0, color=PRIMARY)
    ax.set_xlim(0, 2.15)
    ax.set_ylim(4.85, 5.03)
    ax.set_xlabel("负载电流 $I_O$ (A)")
    ax.set_ylabel("输出电压 $V_O$ (V)")
    ax.grid(True, ls="--")
    ax.set_title("(b) 输出电阻：负载一变，电压掉多少", fontsize=9.3)

    ax = axes[2]
    ax.bar([0, 1], [1000, 1], width=0.55, color=[SECONDARY, PRIMARY], alpha=0.85)
    ax.set_yscale("log")
    ax.set_ylim(0.3, 20000)
    ax.set_xticks([0, 1], ["输入纹波", "输出纹波"])
    ax.text(0, 1600, "1 V", ha="center", fontsize=8.5)
    ax.text(1, 1.6, "1 mV", ha="center", fontsize=8.5)
    ax.text(0.5, 5500, "比值 1000 倍\n$20\\log_{10}1000=60$ dB", ha="center", fontsize=8.2, color=PRIMARY)
    ax.set_ylabel("纹波幅度 (mV，对数刻度)")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("(c) 纹波抑制比：纹波被压掉多少倍", fontsize=9.3)
    return save(fig, "2.12", "regulator-metrics", output_dir)


def _series_reg_vout(output_dir: Path | None) -> Path:
    """输出电压：取样分压与 V_O 随 R1/R2 的线性关系（取齐纳 V_Z=6.2 V 示例）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, width_ratios=[1.0, 1.35])

    def div(d):
        d += elm.Dot().at((0, 3.2))
        d += elm.Label().at((-0.45, 3.2)).label("$V_O$", fontsize=10)
        d += elm.Resistor().at((0, 3.2)).down().length(1.4).label("$R_1$", loc="right")
        d += elm.Dot().at((0, 1.8))
        d += elm.Label().at((-0.5, 1.8)).label("$V_F$", fontsize=10)
        d += elm.Resistor().at((0, 1.8)).down().length(1.4).label("$R_2$", loc="right")
        d += elm.Ground().at((0, 0.4))

    circuit(ax1, div, fontsize=10)
    ax1.set_xlim(-1.1, 1.5)
    ax1.set_ylim(-1.1, 4.3)
    ax1.text(0.5, 0.02, "$V_F=V_O\\cdot\\frac{R_2}{R_1+R_2}=V_Z$",
             transform=ax1.transAxes, ha="center", va="bottom", fontsize=9.5, color=PRIMARY)
    ax1.set_title("(a) 取样分压：$V_F$ 必须等于基准 $V_Z$", fontsize=9.3)

    vz = 6.2
    ratio = np.linspace(0, 4, 300)
    ax2.plot(ratio, vz * (1 + ratio), color=PRIMARY, lw=1.9)
    ax2.axhline(vz, color=GREY, ls=":", lw=1.0)
    ax2.plot([1.0], [2 * vz], "o", color=SECONDARY, ms=6)
    ax2.annotate("$R_1=R_2$\n$V_O=2V_Z=12.4$ V", xy=(1.0, 12.4), xytext=(1.5, 21.5),
                 ha="center", fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.08, 5.0, "下限 $V_Z=6.2$ V", fontsize=8.0, color="#555555")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 32)
    ax2.set_xlabel("电阻比 $R_1/R_2$")
    ax2.set_ylabel("输出电压 $V_O$ (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 电阻比每加 1，输出多加一个 $V_Z$", fontsize=9.3)
    return save(fig, "2.12", "series-reg-vout", output_dir)


def _series_reg_feedback(output_dir: Path | None) -> Path:
    """工作原理：左看串联负反馈框图，右看 V_O 偏高时的五步因果链。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7, width_ratios=[1.2, 1.0])

    _box(ax1, 0.01, 0.64, 0.19, 0.22, "基准 $V_Z$\n（齐纳）", color=GREY, fc="#F2F2F2", fs=8.0)
    _box(ax1, 0.28, 0.64, 0.20, 0.22, "比较放大\n（反相）", fs=8.0)
    _box(ax1, 0.56, 0.64, 0.21, 0.22, "调整管\n（串联）", color=SECONDARY, fc="#FCE9D6", fs=8.0)
    _box(ax1, 0.30, 0.16, 0.24, 0.20, "取样分压\n$R_1$ / $R_2$", color=GREY, fc="#F7F7F7", fs=8.0)
    _arrow(ax1, (0.20, 0.75), (0.28, 0.75))
    _arrow(ax1, (0.48, 0.75), (0.56, 0.75))
    _arrow(ax1, (0.77, 0.75), (0.93, 0.75))
    ax1.text(0.945, 0.79, "$V_O$", fontsize=9.5)
    ax1.text(0.63, 0.92, "$V_{in}$", fontsize=8.5)
    _arrow(ax1, (0.665, 0.91), (0.665, 0.86))
    _arrow(ax1, (0.94, 0.71), (0.94, 0.26))
    _arrow(ax1, (0.94, 0.26), (0.54, 0.26))
    ax1.text(0.84, 0.31, "负载", fontsize=7.8)
    _arrow(ax1, (0.42, 0.36), (0.42, 0.64))
    ax1.text(0.435, 0.47, "$V_F$", fontsize=9, color=PRIMARY)
    ax1.text(0.28, 0.55, "$V_F$ 高则输出低", ha="center", fontsize=7.3, color="#555555")
    ax1.set_xlim(0, 1.04)
    ax1.set_ylim(0.10, 1.0)
    ax1.axis("off")
    ax1.set_title("(a) 串联负反馈：取样电压送回去比较", fontsize=9.3)

    steps = [
        ("1. $V_O$ 偏高（扰动出现）", SECONDARY, "#FCE9D6"),
        ("2. 取样电压 $V_F$ 跟着升高", SECONDARY, "#FCE9D6"),
        ("3. 比较放大输出降低", PRIMARY, "#EAF2F8"),
        ("4. 调整管基极电流减小、管压降增大", PRIMARY, "#EAF2F8"),
        ("5. $V_O$ 回落，偏差被抵消", ACCENT, "#E3F1E9"),
    ]
    top, h, gap = 0.97, 0.135, 0.055
    for i, (text, c, fc) in enumerate(steps):
        y = top - i * (h + gap)
        _box(ax2, 0.05, y - h, 0.90, h, text, color=c, fc=fc, fs=8.0)
        if i < len(steps) - 1:
            _arrow(ax2, (0.50, y - h), (0.50, y - h - gap))
    ax2.text(0.50, 0.02, "若 $V_O$ 偏低，五步全部反向", ha="center", fontsize=8.0, color="#555555")
    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0.0, 1.0)
    ax2.axis("off")
    ax2.set_title("(b) 因果链：偏离被反着送回去", fontsize=9.3)
    return save(fig, "2.12", "series-reg-feedback", output_dir)


def _lm317_app(output_dir: Path | None) -> Path:
    """LM317 典型应用：R1=240 欧、R2 可调、1.25 V 基准，右图 V_O 随 R2 变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.7, width_ratios=[1.45, 1.0])

    ax1.set_xlim(-0.1, 8.4)
    ax1.set_ylim(-0.7, 5.0)
    ax1.axis("off")
    ax1.text(0.02, 4.3, "$V_{in}=15$ V", fontsize=9.0)
    ax1.plot([0.05, 1.7], [3.9, 3.9], color="#333333", lw=1.4)
    _box(ax1, 1.7, 3.25, 2.2, 1.3, "", fs=9.5)
    ax1.text(2.8, 4.18, "LM317", ha="center", fontsize=9.5)
    ax1.text(1.83, 3.72, "IN", fontsize=7.8, color="#555555")
    ax1.text(3.50, 3.72, "OUT", fontsize=7.8, color="#555555")
    ax1.text(2.92, 3.40, "ADJ", fontsize=7.8, color="#555555")
    ax1.plot([3.9, 7.8], [3.9, 3.9], color="#333333", lw=1.4)
    ax1.plot([7.8], [3.9], "o", color="#333333", ms=4)
    ax1.text(7.9, 3.98, "$V_O$", fontsize=10)
    ax1.plot([5.3, 5.3], [3.9, 3.45], color="#333333", lw=1.4)
    _box(ax1, 4.95, 2.55, 0.7, 0.9, "$R_1$", fs=9.0, color=PRIMARY, fc="#EAF2F8")
    ax1.text(5.75, 3.0, "$R_1=240\\ \\Omega$", fontsize=8.3, va="center")
    ax1.plot([5.3, 5.3], [2.55, 2.1], color="#333333", lw=1.4)
    ax1.plot([5.3], [2.1], "o", color="#333333", ms=4)
    ax1.plot([2.8, 2.8, 5.3], [3.25, 2.1, 2.1], color="#333333", lw=1.4)
    _box(ax1, 4.95, 0.95, 0.7, 0.9, "$R_2$", fs=9.0, color=SECONDARY, fc="#FCE9D6")
    ax1.text(5.75, 1.4, "$R_2$ 可调", fontsize=8.3, va="center")
    ax1.plot([5.3, 5.3], [0.95, 0.45], color="#333333", lw=1.4)
    _gnd(ax1, 5.3, 0.45)
    ax1.annotate("", xy=(4.55, 3.9), xytext=(4.55, 2.1),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax1.text(4.45, 3.0, "1.25 V\n基准", ha="right", va="center", fontsize=8.0, color=SECONDARY)
    ax1.annotate("", xy=(4.1, 2.1), xytext=(3.3, 2.1),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.text(3.7, 1.74, "$I_{ADJ}\\approx 50\\ \\mu$A", ha="center", fontsize=7.9, color=PRIMARY)
    ax1.text(0.5, 0.02, "$V_O=1.25\\left(1+\\frac{R_2}{R_1}\\right)+I_{ADJ}R_2$",
             transform=ax1.transAxes, ha="center", va="bottom", fontsize=9.5, color=PRIMARY)
    ax1.set_title("(a) LM317 典型应用：1.25 V 基准落在 $R_1$ 上", fontsize=9.3)

    r2 = np.linspace(0, 2200, 400)
    vo_ideal = 1.25 * (1 + r2 / 240)
    vo = vo_ideal + 50e-6 * r2
    ax2.plot(r2, vo_ideal, ls="--", color=GREY, lw=1.2, label="忽略 $I_{ADJ}$")
    ax2.plot(r2, vo, color=PRIMARY, lw=1.8, label="含 $I_{ADJ}$")
    ax2.axhline(13.0, color=GREY, ls=":", lw=1.0)
    ax2.text(80, 13.35, "受 $V_{in}=15$ V 限制：最高约 13 V", fontsize=7.6, color="#555555")
    for target in (5.0, 12.0):
        r2_t = (target - 1.25) / (1.25 / 240 + 50e-6)
        ax2.plot([r2_t], [target], "o", color=SECONDARY, ms=5)
        if target < 10:
            ax2.annotate("$R_2\\approx %.0f\\ \\Omega$\n$V_O=%.0f$ V" % (r2_t, target), xy=(r2_t, target),
                         xytext=(10, -26), textcoords="offset points", fontsize=7.9, color=SECONDARY)
        else:
            ax2.annotate("$R_2\\approx %.2f$ k$\\Omega$\n$V_O=%.0f$ V" % (r2_t / 1000, target),
                         xy=(r2_t, target), xytext=(1100, 10.0), ha="center",
                         fontsize=7.9, color=SECONDARY,
                         arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax2.plot([0], [1.25], "o", color=PRIMARY, ms=5)
    ax2.text(150, 0.85, "$R_2=0$ 时 $V_O=1.25$ V", fontsize=7.9, color=PRIMARY)
    ax2.set_xlim(0, 2200)
    ax2.set_ylim(0, 15)
    ax2.set_xlabel("$R_2$ ($\\Omega$)")
    ax2.set_ylabel("输出电压 $V_O$ (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.6)
    ax2.set_title("(b) 调 $R_2$ 就是调输出（$R_1=240\\ \\Omega$）", fontsize=9.3)
    return save(fig, "2.12", "lm317-output", output_dir)


def _bb_panel(ax, on: bool):
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0.0, 5.0)
    ax.axis("off")
    c_on, c_off = ORANGE, ACCENT
    c_act = c_on if on else c_off
    c_idle = "#BBBBBB"
    # 输入源
    ax.plot([0.8, 0.8], [1.0, 3.8], color="#333333", lw=1.4)
    ax.plot([0.55, 1.05], [2.85, 2.85], color="#333333", lw=1.7)
    ax.plot([0.68, 0.92], [2.55, 2.55], color="#333333", lw=1.2)
    ax.text(0.28, 3.35, "$V_{in}$", fontsize=9.5)
    ax.text(0.28, 2.15, "+", fontsize=11)
    ax.text(0.28, 1.15, "-", fontsize=11)
    # 顶部 Vin -> 开关 S -> SW
    ax.plot([0.8, 1.6], [3.8, 3.8], color=c_on if on else "#333333", lw=2.2 if on else 1.4)
    _box(ax, 1.6, 3.4, 1.5, 0.8, "S 闭合" if on else "S 断开", fs=8.5,
         color=c_act if on else GREY, fc="#FCE9D6" if on else "#F2F2F2")
    ax.text(2.35, 3.2, "开关管", ha="center", fontsize=7.5, color="#555555")
    ax.plot([3.1, 3.8], [3.8, 3.8], color=c_on if on else "#333333", lw=2.2 if on else 1.4)
    ax.plot([3.8], [3.8], "o", color="#333333", ms=4)
    ax.text(3.8, 4.06, "SW", ha="center", fontsize=9)
    # 电感 L：SW -> 地
    ax.plot([3.8, 3.8], [3.8, 3.15], color=c_act, lw=2.2)
    _box(ax, 3.45, 1.95, 0.7, 1.2, "$L$", fs=10, color=ACCENT, fc="#E3F1E9")
    ax.plot([3.8, 3.8], [1.95, 1.0], color=c_act, lw=2.2)
    # 地线
    ax.plot([0.8, 8.1], [1.0, 1.0], color="#333333", lw=1.4)
    _gnd(ax, 1.25, 1.0)
    # 二极管：阳极在输出侧，阴极在 SW 侧
    dcol = c_idle if on else c_act
    ax.plot([3.8, 4.85], [3.8, 3.8], color=c_idle if on else c_act, lw=1.4)
    ax.plot([5.45, 5.45, 4.85], [4.12, 3.48, 3.8], color=dcol, lw=1.4)
    ax.plot([4.85, 4.85], [3.48, 4.12], color=dcol, lw=1.8)
    ax.plot([5.45, 6.8], [3.8, 3.8], color=c_idle if on else c_act, lw=2.2 if not on else 1.4)
    ax.text(5.15, 3.22, "D " + ("截止" if on else "导通"), ha="center", fontsize=8.2, color=dcol)
    # 输出节点与输出电容、负载
    ax.plot([6.8], [3.8], "o", color="#333333", ms=4)
    ax.text(6.95, 4.08, "$V_O$（对地为负）", fontsize=8.3, color=SECONDARY)
    ax.plot([6.8, 6.8], [3.8, 3.2], color="#333333", lw=1.4)
    _box(ax, 6.45, 2.1, 0.7, 1.1, "$C$", fs=9, color=PRIMARY, fc="#EAF2F8")
    ax.plot([6.8, 6.8], [2.1, 1.0], color="#333333", lw=1.4)
    ax.plot([6.8, 8.1], [3.8, 3.8], color="#333333", lw=1.4)
    ax.plot([8.1, 8.1], [3.8, 3.2], color="#333333", lw=1.4)
    _box(ax, 7.75, 2.1, 0.7, 1.1, "$R_L$", fs=9, color=PRIMARY, fc="#EAF2F8")
    ax.plot([8.1, 8.1], [2.1, 1.0], color="#333333", lw=1.4)
    ax.text(8.3, 3.82, "-", fontsize=14, color=SECONDARY)
    ax.text(8.3, 1.08, "+", fontsize=12, color=SECONDARY)
    if on:
        ax.annotate("", xy=(3.1, 4.35), xytext=(1.0, 4.35),
                    arrowprops=dict(arrowstyle="->", color=c_on, lw=1.6))
        ax.annotate("", xy=(3.35, 1.25), xytext=(3.35, 3.55),
                    arrowprops=dict(arrowstyle="->", color=c_on, lw=1.6))
        ax.annotate("", xy=(1.1, 0.55), xytext=(3.5, 0.55),
                    arrowprops=dict(arrowstyle="->", color=c_on, lw=1.6))
        ax.text(1.05, 2.7, "1. 电感充电\n电流上升", fontsize=7.9, color=c_on)
        ax.annotate("", xy=(8.1, 2.0), xytext=(8.1, 1.2),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
        ax.text(8.6, 2.75, "2. 电容放电", fontsize=7.9, color=SECONDARY)
    else:
        ax.annotate("", xy=(4.5, 4.35), xytext=(6.5, 4.35),
                    arrowprops=dict(arrowstyle="->", color=c_off, lw=1.6))
        ax.annotate("", xy=(3.35, 1.25), xytext=(3.35, 3.55),
                    arrowprops=dict(arrowstyle="->", color=c_off, lw=1.6))
        ax.annotate("", xy=(7.4, 0.55), xytext=(4.1, 0.55),
                    arrowprops=dict(arrowstyle="->", color=c_off, lw=1.6))
        ax.annotate("", xy=(8.1, 2.0), xytext=(8.1, 1.2),
                    arrowprops=dict(arrowstyle="->", color=c_off, lw=1.4))
        ax.text(1.05, 2.7, "电感放能\n电流下降", fontsize=7.9, color=c_off)
        ax.text(4.3, 0.76, "电流经地线流回负载下端", fontsize=7.6, color=c_off)


def _buck_boost_states(output_dir: Path | None) -> Path:
    """Buck-Boost：开关导通/关断两种电流路径，输出对地为负。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    _bb_panel(ax1, on=True)
    _bb_panel(ax2, on=False)
    ax1.set_title("(a) 开关导通：电感充电，二极管截止", fontsize=9.5)
    ax2.set_title("(b) 开关关断：电感经二极管向输出放能", fontsize=9.5)
    ax1.text(5.1, 0.02, "输出靠电容维持（对地为负）", ha="center", fontsize=8.0, color=SECONDARY)
    ax2.text(5.1, 0.02, "$V_O=-\\frac{D}{1-D}V_{in}$：$D<0.5$ 降压，$D>0.5$ 升压",
             ha="center", fontsize=8.2, color=SECONDARY)
    return save(fig, "2.12", "buck-boost-states", output_dir)


def _pwm_duty(output_dir: Path | None) -> Path:
    """PWM 控制：三种占空比的方波与平均电压，平均输出正比于占空比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    t = np.linspace(0, 2, 2000)
    for i, d in enumerate((0.25, 0.5, 0.75)):
        base = 2.45 - i * 0.95
        wave = np.where((t % 1.0) < d, 1.0, 0.0)
        ax1.plot(t, base + 0.55 * wave, color=PRIMARY, lw=1.6)
        ax1.axhline(base + 0.55 * d, color=SECONDARY, ls="--", lw=1.0)
        ax1.text(-0.08, base + 0.3, "$D=%.2f$" % d, ha="right", fontsize=8.4)
        ax1.text(2.05, base + 0.55 * d + 0.07, "平均 $%.2fV_{in}$" % d, va="bottom", fontsize=7.9,
                 color=SECONDARY)
    ax1.set_xlim(-0.55, 3.0)
    ax1.set_ylim(0.2, 3.35)
    ax1.set_yticks([])
    ax1.set_xlabel("时间（以开关周期 $T$ 为单位）")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("(a) 占空比就是高电平时间占周期比例", fontsize=9.3)

    d = np.linspace(0, 1, 300)
    ax2.plot(d, d, color=PRIMARY, lw=1.9)
    for dv in (0.25, 0.5, 0.75):
        ax2.plot([dv], [dv], "o", color=SECONDARY, ms=5)
    ax2.text(0.04, 0.84, "开关开一半时间\n平均输出就是一半", fontsize=8.3, color=PRIMARY)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1.05)
    ax2.set_xlabel("占空比 $D$")
    ax2.set_ylabel("平均输出 $V_O/V_{in}$")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) Buck 的平均输出正比于占空比", fontsize=9.3)
    return save(fig, "2.12", "pwm-duty-relation", output_dir)


def _buck_timing(output_dir: Path | None) -> Path:
    """Buck 工作过程四行时序：PWM、开关节点、电感电流、输出纹波。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.8, 4.3))
    T, D = 2.0, 0.4
    vin, vo, io = 12.0, 4.8, 1.0
    ind, cap = 10e-6, 22e-6
    ripple = (vin - vo) * D * T / ind
    i_min = io - ripple / 2
    dv = ripple / (8 * 500e3 * cap)

    def il(t):
        ph = t % T
        return np.where(ph < D * T, i_min + ripple * ph / (D * T),
                        i_min + ripple * (1 - (ph - D * T) / ((1 - D) * T)))

    def vsw(t):
        return np.where((t % T) < D * T, vin, 0.0)

    def vrip(t):
        ph = t % T
        return np.where(ph < D * T, dv * ph / (D * T), dv * (1 - (ph - D * T) / ((1 - D) * T)))

    lo, hi = i_min - 0.12, i_min + ripple + 0.12
    rows = [
        {"name": "PWM 驱动 $V_{GS}$", "kind": "levels",
         "levels": [(0, 0.8, 1), (0.8, 2.0, 0), (2.0, 2.8, 1), (2.8, 4.0, 0)], "color": PRIMARY},
        {"name": "开关节点 $V_{SW}$", "kind": "analog", "fn": vsw, "ylim": (0, 12), "color": PRIMARY},
        {"name": "电感电流 $i_L$", "kind": "analog", "fn": il, "ylim": (lo, hi), "color": ACCENT},
        {"name": "输出纹波 $\\Delta V_O$", "kind": "analog", "fn": vrip, "ylim": (0, dv * 1.25),
         "color": SECONDARY, "xlabel": "时间 ($\\mu$s)"},
    ]
    timing(ax, rows, t_max=4.0,
           phases=[(0, 0.8, "$D\\cdot T=0.8\\ \\mu$s 导通"), (0.8, 2.0, "$(1-D)T=1.2\\ \\mu$s 关断"),
                   (2.0, 2.8, "导通"), (2.8, 4.0, "关断")])
    ax.set_xlim(0, 4.55)
    y_peak = -2.38 + 0.76 * (i_min + ripple - lo) / (hi - lo)
    y_valley = -2.38 + 0.76 * (i_min - lo) / (hi - lo)
    ax.annotate("", xy=(0.88, y_peak), xytext=(0.88, y_valley),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.0))
    ax.text(0.95, (y_peak + y_valley) / 2 - 0.05, "$\\Delta I_L\\approx 0.58$ A", va="center",
            fontsize=8.3, color=ACCENT)
    ax.text(0.28, -1.72, "线性上升", fontsize=7.6, color=ACCENT)
    ax.text(1.30, -2.40, "线性下降", fontsize=7.6, color=ACCENT)
    ax.text(4.06, -0.70, "12 V", fontsize=7.8, color=PRIMARY)
    ax.text(4.06, -1.30, "0 V", fontsize=7.8, color=PRIMARY)
    ax.text(4.06, -2.0, "约 1 A", fontsize=7.8, color=ACCENT)
    ax.text(4.06, -3.0, "约 6.5 mV", fontsize=7.8, color=SECONDARY)
    ax.set_title("Buck 工作过程：PWM 切出方波，电感电流三角波，电容抹平纹波", fontsize=10.2)
    return save(fig, "2.12", "buck-pwm-timing", output_dir)


def _efficiency_7805(output_dir: Path | None) -> Path:
    """效率：线性效率随压差下降，标 7805 12 V 到 5 V 的 42%/7 W 与 Buck 对比。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    vin = np.linspace(6, 24, 400)
    ax.plot(vin, 100 * 5.0 / vin, color=SECONDARY, lw=2.0,
            label="线性 7805（输出 5 V，$\\eta\\approx V_O/V_{in}$）")
    ax.plot(vin, 100 * 3.3 / vin, color=ORANGE, lw=1.3, ls="--", label="线性（输出 3.3 V）")
    ax.plot(vin, 90 * np.ones_like(vin), color=PRIMARY, lw=2.0, label="开关 Buck（典型 90%）")
    ax.axvline(12, color=GREY, ls=":", lw=1.0)
    ax.plot([12], [100 * 5 / 12], "o", color=SECONDARY, ms=7)
    ax.annotate("7805：12 V $\\to$ 5 V\n$\\eta\\approx 42\\%$，发热 7 W", xy=(12, 41.7), xytext=(13.2, 53),
                fontsize=8.6, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("Buck 90%：同样 5 V / 1 A\n只发热 0.56 W", xy=(12, 90), xytext=(13.8, 71),
                fontsize=8.6, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("压差越大，线性越亏", xy=(21, 23.8), xytext=(16.5, 42), fontsize=8.6, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(6, 24)
    ax.set_ylim(0, 100)
    ax.set_xlabel("输入电压 $V_{in}$ (V)")
    ax.set_ylabel("效率 $\\eta$ (%)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("同样输出 5 V：线性效率随输入电压下降，开关稳定在约 90%", fontsize=10)
    return save(fig, "2.12", "regulator-efficiency-7805", output_dir)


def _loss_example(output_dir: Path | None) -> Path:
    """算一遍：7805 从 12 V 到 5 V、带 1 A，输入 12 W 中 7 W 变热；Buck 只耗 0.56 W。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.2, 1.0])
    rows = [("线性 7805", 5.0, 7.0, 1), ("Buck（90%）", 5.0, 0.56, 0)]
    for name, pout, ploss, y in rows:
        ax1.barh(y, pout, height=0.42, color=PRIMARY, alpha=0.9)
        ax1.barh(y, ploss, left=pout, height=0.42, color=SECONDARY, alpha=0.9)
        ax1.text(pout / 2, y, "输出 5 W", ha="center", va="center", fontsize=8.2, color="white")
        if ploss > 2:
            ax1.text(pout + ploss / 2, y, "发热 7 W", ha="center", va="center", fontsize=8.2, color="white")
        else:
            ax1.annotate("发热 0.56 W", xy=(pout + ploss / 2, y + 0.2), xytext=(pout + 0.9, y + 0.62),
                         fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_yticks([1, 0], ["线性 7805", "Buck（90%）"])
    ax1.set_xlim(0, 12.8)
    ax1.set_ylim(-0.6, 1.8)
    ax1.set_xlabel("功率 (W)")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("(a) 同样输出 5 V / 1 A：输入功率去向", fontsize=9.5)

    vin = np.linspace(6, 24, 300)
    ax2.plot(vin, (vin - 5.0) * 1.0, color=SECONDARY, lw=1.9, label="线性 7805：$(V_{in}-5)\\times 1$ A")
    ax2.plot(vin, np.full_like(vin, 0.56), color=PRIMARY, lw=1.9, label="Buck（90%）：约 0.56 W")
    ax2.axvline(12, color=GREY, ls=":", lw=1.0)
    ax2.plot([12], [7.0], "o", color=SECONDARY, ms=6)
    ax2.plot([12], [0.56], "o", color=PRIMARY, ms=6)
    ax2.annotate("12 V：7 W", xy=(12, 7.0), xytext=(13.2, 11.0), fontsize=8.4, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("0.56 W", xy=(12, 0.56), xytext=(13.2, 3.4), fontsize=8.4, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(6, 24)
    ax2.set_ylim(0, 20)
    ax2.set_xlabel("输入电压 $V_{in}$ (V)")
    ax2.set_ylabel("发热功率 (W)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=7.6)
    ax2.set_title("(b) 每多 1 V 压差，线性多烧 1 W", fontsize=9.5)
    return save(fig, "2.12", "regulator-loss-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _panels(output_dir),
        _power_chain(output_dir),
        _regulator_metrics(output_dir),
        _series_reg_vout(output_dir),
        _series_reg_feedback(output_dir),
        _lm317_app(output_dir),
        _buck_boost_states(output_dir),
        _pwm_duty(output_dir),
        _buck_timing(output_dir),
        _efficiency_7805(output_dir),
        _loss_example(output_dir),
    ]
