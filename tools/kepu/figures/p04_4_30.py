"""4.30 带隙基准源：核心信号流、CTAT/PTAT 温度曲线与启动简并点。"""

from pathlib import Path

import numpy as np

from common import ACCENT, PRIMARY, SECONDARY, OKABE_ITO, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.30"]

CORE = r"""
digraph bgr {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  start [label="启动电路\nforce 初始电流", fillcolor="#FFF4E0", color="#D55E00"];
  pair  [label="Q1 : Q2 = 1 : N\n$\\Delta V_{BE}=V_T\\ln N$"];
  res   [label="R1\n$I_{PTAT}=\\Delta V_{BE}/R_1$"];
  mirror[label="运放 + 电流镜\n强制两路等流"];
  sum   [label="$V_{BE}+I_{PTAT}R_2$\nVREF≈1.25 V", fillcolor="#E8F5EE", color="#009E73"];

  pair -> res -> mirror -> sum;
  pair -> sum [label="VBE（CTAT）", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  start -> mirror [label="打破零电流", style=dashed, color="#999999", fontcolor="#777777"];
}
"""


def _temperature(ax):
    t_c = np.linspace(-40, 125, 400)
    t_k = t_c + 273.15

    vbe = 0.65 - 2.0e-3 * (t_k - 300) - 8e-7 * (t_k - 300) ** 2
    vptat = 23 * 8.617e-5 * t_k
    vref = vbe + vptat

    ax.plot(t_c, vbe, color=PRIMARY, lw=2.0, label="$V_{BE}$（CTAT，约 -2 mV/°C）")
    ax.plot(t_c, vptat, color=SECONDARY, lw=2.0, label="$K V_T$（PTAT，约 +2.0 mV/°C）")
    ax.plot(t_c, vref, color=ACCENT, lw=2.4, label="$V_{REF}=V_{BE}+KV_T$")

    i27 = np.argmin(np.abs(t_c - 27))
    ax.plot([27], [vref[i27]], "o", color=ACCENT)
    ax.annotate(f"27 °C：{vref[i27]:.3f} V", xy=(27, vref[i27]), xytext=(45, 1.31),
                fontsize=9, color=ACCENT,
                arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax.text(-38, 1.335, "两条相反斜率的线相加，室温附近最平", fontsize=9, color="#555555")
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("电压 (V)")
    ax.set_xlim(-40, 125)
    ax.set_ylim(0.35, 1.38)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("CTAT 与 PTAT 加权：一阶零温度系数", fontsize=10)


def _startup(ax):
    current = np.linspace(0, 1.6, 400)
    consumed = current
    generated = np.tanh(3.0 * current)

    ax.plot(current, consumed, color=OKABE_ITO["grey"], ls="--", lw=1.4, label="环路消耗 $I$")
    ax.plot(current, generated, color=PRIMARY, lw=2.0, label="电路产生 $I(I)$")
    ax.plot([0], [0], "o", color=SECONDARY, ms=6)
    ax.plot([1.0], [1.0], "o", color=ACCENT, ms=6)
    ax.annotate("零电流简并点\n（上电可能停在这里）", xy=(0.02, 0.02), xytext=(0.18, 0.55),
                fontsize=9, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.annotate("正常工作点", xy=(1.0, 1.0), xytext=(1.05, 0.55), fontsize=9, color=ACCENT,
                arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax.annotate("", xy=(0.72, 0.72), xytext=(0.12, 0.12),
                arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 2.0,
                            "connectionstyle": "arc3,rad=-0.25"})
    ax.text(0.22, 0.80, "启动电路推一把", fontsize=9, color=OKABE_ITO["orange"])
    ax.set_xlabel("归一化偏置电流 $I/I_{op}$")
    ax.set_ylabel("归一化环路电流")
    ax.set_xlim(0, 1.6)
    ax.set_ylim(0, 1.35)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, prop={"size": 9})
    ax.set_title("启动电路：把工作点从 0 推到有源区", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.30）：扰动、指标、温度曲线、电路与高级技术
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyBboxPatch, Patch

from primitives import (GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, arrow, circuit,
                        heatmap, panel_grid, point, save, timing)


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


def _ref_disturbance(output_dir: Path | None) -> Path:
    """2.1 基准源要扛住的四类扰动：电源、温度、工艺、负载。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    left = [
        ("电源电压变化", "$V_{DD}$ 下降 / 噪声", ORANGE),
        ("温度变化", "-40 °C 到 125 °C", SECONDARY),
        ("工艺偏差", "器件参数波动", PURPLE),
        ("负载变化", "输出电流变化", GREY),
    ]
    for i, (name, sub, c) in enumerate(left):
        y = 4.8 - i * 1.25
        _box(ax, (2.2, y), 3.5, 0.9, f"{name}\n{sub}", fc="#FFFFFF", ec=c, fontsize=8.8)
        _arrow(ax, (3.98, y), (4.85, 3.0), color=c, lw=1.2, ls="--")
    _box(ax, (6.4, 3.0), 2.8, 1.7,
         "带隙基准 BGR\n负温度 + 正温度\n按比例抵消", fc="#E8F5EE", ec=GREEN, fontsize=9.2)
    _arrow(ax, (7.82, 3.0), (9.15, 3.0), color=GREEN, lw=2.0)
    _box(ax, (10.55, 3.0), 2.2, 1.1, "稳定 $V_{REF}$\n约 1.25 V", fc="#FFF4E0", ec=ORANGE, fontsize=9.5)
    ax.text(6.0, 0.15, "目标：对四种扰动都不敏感（理想 TC=0、PSRR 无穷大）",
            ha="center", fontsize=8.8, color="#555555")
    ax.set_title("基准源要扛住的四类扰动", fontsize=10.5)
    return save(fig, "4.30", "bgr-disturbances", output_dir)


def _ref_metrics(output_dir: Path | None) -> Path:
    """2.2 设计指标：温度系数阶梯、初始精度修调前后，以及 PSRR/噪声典型值。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)
    names = ["齐纳", "一阶带隙", "二阶带隙", "精密带隙"]
    lo = [50, 50, 10, 1]
    hi = [100, 100, 30, 10]
    colors = [GREY, SECONDARY, ORANGE, GREEN]
    y = np.arange(4)
    for i in range(4):
        ax1.plot([lo[i], hi[i]], [y[i], y[i]], color=colors[i], lw=6, solid_capstyle="round")
        ax1.text(hi[i] * 1.25, y[i], f"{lo[i]}~{hi[i]}", va="center", fontsize=8.3, color=colors[i])
    from matplotlib.ticker import NullFormatter

    ax1.set_xscale("log")
    ax1.set_yticks(y, names)
    ax1.set_xticks([1, 10, 100], ["1", "10", "100"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlim(0.6, 280)
    ax1.invert_yaxis()
    ax1.set_xlabel("温度系数 TC (ppm/°C，对数刻度)")
    ax1.set_title("(a) 补偿阶数越高，温度系数越低", fontsize=9.5)
    ax1.grid(True, which="both", axis="x", ls="--")

    ax2.set_xscale("log")
    ax2.plot([1.0, 2.0], [1, 1], color=SECONDARY, lw=7, solid_capstyle="round")
    ax2.plot([0.01, 0.1], [0, 0], color=GREEN, lw=7, solid_capstyle="round")
    ax2.set_yticks([0, 1], ["修调后", "未修调"])
    ax2.set_xticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_ylim(-0.95, 1.7)
    ax2.set_xlim(0.006, 6)
    ax2.text(1.4, 1.3, "$\\pm$1%~2%", ha="center", fontsize=8.3, color=SECONDARY)
    ax2.text(0.032, 0.3, "$\\pm$0.1%~0.01%", ha="center", fontsize=8.3, color=GREEN)
    ax2.set_xlabel("初始精度误差（%，对数刻度）")
    ax2.set_title("(b) 初始精度：修调前后差两个数量级", fontsize=9.5)
    ax2.grid(True, which="both", axis="x", ls="--")
    ax2.text(0.007, -0.72, "PSRR：60~80 dB（低频）    噪声：10~50 μVrms（0.1~10 Hz）",
             fontsize=7.8, color="#333333")
    return save(fig, "4.30", "bgr-metrics", output_dir)


def _vbe_temperature(output_dir: Path | None) -> Path:
    """3.1 PN 结正向电压：完整式随温度下降并略弯，线性项外推到 0 K 交于 V_G0。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    kq = 8.617e-5
    vg0, vbe0, t0, eta = 1.205, 0.65, 300.0, 3.5
    t = np.linspace(200, 420, 400)
    vbe = vg0 - (vg0 - vbe0) / t0 * t - (eta - 1) * kq * t * np.log(t / t0)
    lin = vg0 - (vg0 - vbe0) / t0 * t
    ax1.plot(t, vbe, color=PRIMARY, lw=2.2, label="完整式 $V_{BE}(T)$")
    ax1.plot(t, lin, "--", color=SECONDARY, lw=1.4, label="线性项外推")
    ax1.plot([0], [vg0], "o", color=SECONDARY, ms=6)
    ax1.plot([t0], [vbe0], "o", color=PRIMARY, ms=6)
    ax1.axvline(t0, color=GREY, ls=":", lw=1.0)
    ax1.annotate("300 K：0.65 V\n室温斜率约 -2 mV/°C", xy=(t0, vbe0), xytext=(322, 0.88),
                 fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("外推到 0 K\n交于 $V_{G0}$ 约 1.205 V", xy=(0, vg0), xytext=(28, 0.88),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 430)
    ax1.set_ylim(0.4, 1.32)
    ax1.set_xlabel("绝对温度 T (K)")
    ax1.set_ylabel("$V_{BE}$ (V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("(a) $V_{BE}$ 随温度下降，且向下弯", fontsize=9.5)

    tc = t[1:-1]
    slope = -((vg0 - vbe0) / t0 * 1e3 + (eta - 1) * kq * 1e3 * (np.log(tc / t0) + 1))
    ax2.plot(tc - 273.15, slope, color=PRIMARY, lw=2.0)
    ax2.axhline(-2.0, color=SECONDARY, ls="--", lw=1.2, label="室温典型值 -2 mV/°C")
    ax2.set_ylim(-2.3, -1.8)
    ax2.set_xlabel("温度 (°C)")
    ax2.set_ylabel("$dV_{BE}/dT$ (mV/°C)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("(b) 斜率并非常数：宽温区有弯曲", fontsize=9.5)
    return save(fig, "4.30", "vbe-temperature", output_dir)


def _vt_temperature(output_dir: Path | None) -> Path:
    """3.2 热电压与绝对温度成正比，斜率 k/q 约 0.087 mV/°C。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.5)
    kq = 8.617e-5
    t = np.linspace(0, 420, 400)
    vt = kq * t * 1e3
    ax.plot(t, vt, color=PRIMARY, lw=2.2, label="$V_T=kT/q$")
    ax.axvline(300, color=GREY, ls=":", lw=1.0)
    ax.plot([300], [kq * 300 * 1e3], "o", color=SECONDARY, ms=6)
    ax.annotate("300 K：26 mV", xy=(300, 25.85), xytext=(322, 10), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([200, 300], [kq * 200 * 1e3, kq * 300 * 1e3], "--", color=GREEN, lw=1.4)
    ax.annotate("每升高 1 °C 增加约 0.087 mV\n斜率 $k/q$ 是常数", xy=(250, kq * 250 * 1e3),
                xytext=(40, 25), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 38)
    ax.set_xlabel("绝对温度 T (K)")
    ax.set_ylabel("热电压 $V_T$ (mV)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("热电压与绝对温度成正比：PTAT 的源头", fontsize=10)
    return save(fig, "4.30", "vt-temperature", output_dir)


def _k_choice(output_dir: Path | None) -> Path:
    """4.1 核心思想：K 偏小、正好、偏大时的 V_REF(T)；斜率零点只在 K 约 23。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    tc = np.linspace(-40, 125, 400)
    tk = tc + 273.15
    dt = tc - 27.0
    vbe = 0.65 - 2.0e-3 * dt - 2.0e-6 * dt**2
    vt = 8.617e-5 * tk
    for K, c, lab in ((15, SECONDARY, "K=15：偏小，向下斜"),
                      (23, PRIMARY, "K=23：室温附近平"),
                      (31, GREEN, "K=31：偏大，向上斜")):
        ax1.plot(tc, vbe + K * vt, color=c, lw=2.0, label=lab)
    ax1.set_xlabel("温度 (°C)")
    ax1.set_ylabel("$V_{REF}$ (V)")
    ax1.set_title("(a) 不同 K 的 $V_{REF}(T)$：只有 K 配准才平", fontsize=9.5)
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=7.8, loc="upper left")

    Ks = np.linspace(10, 35, 300)
    slope = -2.0e-3 + Ks * 8.617e-5
    ax2.plot(Ks, slope * 1e3, color=PRIMARY, lw=2.0)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(23.2, color=SECONDARY, ls=":", lw=1.2)
    ax2.plot([23.2], [0], "o", color=SECONDARY, ms=6)
    ax2.annotate("斜率 = 0 只在一点\nK 约 23（室温）", xy=(23.2, 0), xytext=(11.5, 0.55),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlabel("加权系数 K")
    ax2.set_ylabel("室温斜率 (mV/°C)")
    ax2.set_title("(b) 室温斜率随 K 线性变化", fontsize=9.5)
    ax2.grid(True, ls="--")
    return save(fig, "4.30", "k-choice", output_dir)


def _k_calc_example(output_dir: Path | None) -> Path:
    """算一遍：由温度斜率反算 K 与 V_REF，两种斜率假设下的数值。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    cases = [("-1.8 mV/°C", 1.8 / 0.087), ("-2.0 mV/°C", 2.0 / 0.087)]
    for i, (lab, K) in enumerate(cases):
        y = 1 - i
        vbe = 0.65
        vptat = K * 0.026
        ax1.barh(y, vbe, color=PRIMARY, height=0.45)
        ax1.barh(y, vptat, left=vbe, color=ORANGE, height=0.45)
        ax1.text(vbe / 2, y, "0.65 V", ha="center", va="center", fontsize=8.3, color="white")
        ax1.text(vbe + vptat / 2, y, f"{vptat:.2f} V", ha="center", va="center", fontsize=8.3, color="white")
        ax1.text(vbe + vptat + 0.03, y, f"K={K:.1f}\n$V_{{REF}}$={vbe + vptat:.2f} V",
                 va="center", fontsize=8.0, color="#333333")
    ax1.set_yticks([1, 0], ["斜率 -1.8 mV/°C", "斜率 -2.0 mV/°C"])
    ax1.set_xlim(0, 1.95)
    ax1.set_ylim(-0.65, 1.65)
    ax1.set_xlabel("电压组成 (V)")
    ax1.set_title("(a) 两种斜率假设下的 K 与输出", fontsize=9.5)
    ax1.grid(True, axis="x", ls="--")
    ax1.text(0.02, 1.52, "蓝：$V_{BE}$    橙：$K V_T$", fontsize=8.2, color="#333333")

    Ks = np.linspace(10, 35, 300)
    ax2.plot(Ks, -1.8 + Ks * 0.087, color=PRIMARY, lw=1.9, label="$dV_{BE}/dT=-1.8$ mV/°C")
    ax2.plot(Ks, -2.0 + Ks * 0.087, color=SECONDARY, lw=1.9, label="$dV_{BE}/dT=-2.0$ mV/°C")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.plot([20.7], [0], "o", color=PRIMARY, ms=5)
    ax2.plot([23.0], [0], "o", color=SECONDARY, ms=5)
    ax2.annotate("20.7", xy=(20.7, 0), xytext=(17.2, 0.5), fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("23.0", xy=(23.0, 0), xytext=(24.0, -0.55), fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlabel("加权系数 K")
    ax2.set_ylabel("室温斜率 (mV/°C)")
    ax2.set_title("(b) 斜率估偏，最佳 K 就跟着偏", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.6, loc="upper left")
    return save(fig, "4.30", "k-calc-example", output_dir)


def _vg0_bandgap(output_dir: Path | None) -> Path:
    """4.2 硅带隙电压随温度略降；带隙基准输出 1.2~1.3 V 贴着它。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.5)
    t = np.linspace(0, 400, 400)
    vg = 1.205 - 7.02e-4 * t**2 / (t + 1108.0)
    ax.plot(t, vg, color=PRIMARY, lw=2.2, label="$V_{G0}(T)=E_g(T)/q$")
    ax.axhline(1.205, color=SECONDARY, ls="--", lw=1.0)
    ax.plot([0], [1.205], "o", color=SECONDARY, ms=6)
    ax.plot([300], [vg[300]], "o", color=GREEN, ms=6)
    ax.annotate("0 K：1.205 V", xy=(0, 1.205), xytext=(35, 1.245), fontsize=9, color=SECONDARY)
    ax.annotate("300 K：约 1.16 V\n常见取值 1.12~1.25 V", xy=(300, vg[300]), xytext=(150, 1.02),
                fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.axhspan(1.2, 1.3, color=ORANGE, alpha=0.15, lw=0)
    ax.text(205, 1.275, "带隙基准实际输出 1.2~1.3 V", fontsize=9, color="#B05A00")
    ax.set_xlim(0, 400)
    ax.set_ylim(0.98, 1.32)
    ax.set_xlabel("绝对温度 T (K)")
    ax.set_ylabel("带隙电压 (V)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax.set_title("硅带隙随温度略降；基准输出贴着它", fontsize=10)
    return save(fig, "4.30", "vg0-bandgap", output_dir)


def _current_mode_bgr(output_dir: Path | None) -> Path:
    """4.4 电压模与电流模的信号流对比：先电压还是先电流。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.6)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(0.15, 5.35, "电压模", fontsize=10, color=PRIMARY)
    v_boxes = [
        ("$\\Delta V_{BE}=V_T\\ln N$", "#EAF2F8", PRIMARY),
        ("乘 $R_2/R_1$\n放大成电压", "#EAF2F8", PRIMARY),
        ("加 $V_{BE}$", "#EAF2F8", PRIMARY),
        ("$V_{REF}=V_{BE}+\\dfrac{R_2}{R_1}\\Delta V_{BE}$", "#E8F5EE", GREEN),
    ]
    xs = [2.1, 5.5, 8.9, 12.6]
    for x, (txt, fc, ec) in zip(xs, v_boxes):
        _box(ax, (x, 4.45), 2.9, 1.0, txt, fc=fc, ec=ec, fontsize=8.6)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        _arrow(ax, (x0 + 1.45, 4.45), (x1 - 1.45, 4.45), color=PRIMARY)
    ax.text(0.15, 2.25, "电流模", fontsize=10, color=SECONDARY)
    i_boxes = [
        ("$\\Delta V_{BE}=V_T\\ln N$", "#FDF0E6", SECONDARY),
        ("除以 $R$\n得 $I_{PTAT}$", "#FDF0E6", SECONDARY),
        ("乘 $R_2$ 再加 $V_{BE}$", "#FDF0E6", SECONDARY),
        ("$V_{REF}=I_{PTAT}R_2+V_{BE}$\n可复制多路电流", "#E8F5EE", GREEN),
    ]
    for x, (txt, fc, ec) in zip(xs, i_boxes):
        _box(ax, (x, 1.35), 2.9, 1.0, txt, fc=fc, ec=ec, fontsize=8.6)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        _arrow(ax, (x0 + 1.45, 1.35), (x1 - 1.45, 1.35), color=SECONDARY)
    ax.text(7.5, 0.35, "两条路线最后都化成 $V_{BE}+K V_T$；电流模先生成电流，更容易做低电压和多路比例电流",
            ha="center", fontsize=8.6, color="#555555")
    ax.set_title("电压模与电流模：同一个相加，不同的先后顺序", fontsize=10)
    return save(fig, "4.30", "current-mode-bgr", output_dir)


def _three_resistor_bgr(output_dir: Path | None) -> Path:
    """5.1 经典三电阻带隙电路：虚短钉住 X、Y，ΔV_BE 落在 R1，I_PTAT 流过 R2/R3。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=9.2, height=5.2)

    def build(d):
        rail_y = 5.0
        op = d.add(elm.Opamp().at((-1.1, 2.3)))
        out = op.absanchors["out"]
        d += elm.Line().at(out).right().to((1.9, out[1]))
        d += elm.Line().at((1.9, out[1])).up().to((1.9, rail_y))
        d += elm.Line().at((1.9, rail_y)).right().to((9.6, rail_y))
        d += elm.Dot(open=True).at((9.6, rail_y))
        d += elm.Label().at((9.75, rail_y + 0.25)).label("$V_{REF}$", fontsize=10)
        # R2 到 X、R3 到 Y
        d += elm.Resistor().at((4.2, rail_y)).down().to((4.2, 3.75)).label("$R_2$", loc="top")
        d += elm.Line().at((4.2, 3.75)).down().to((4.2, 3.10))
        d += elm.Dot().at((4.2, 3.10))
        d += elm.Label().at((3.62, 3.40)).label("X", fontsize=9.5, color=PRIMARY)
        d += elm.Resistor().at((8.2, rail_y)).down().to((8.2, 3.75)).label("$R_3$", loc="top")
        d += elm.Line().at((8.2, 3.75)).down().to((8.2, 3.10))
        d += elm.Dot().at((8.2, 3.10))
        d += elm.Label().at((8.58, 3.40)).label("Y", fontsize=9.5, color=PRIMARY)
        # Q1：面积 1，发射极接地
        q1 = d.add(elm.BjtNpn(circle=True).at((3.45, 2.4)))
        d += elm.Line().at(q1.absanchors["collector"]).to((4.2, 3.10))
        d += elm.Line().at(q1.absanchors["emitter"]).down().to((4.2, 0.7))
        d += elm.Ground().at((4.2, 0.7))
        d += elm.Line().at(q1.absanchors["base"]).left().to((2.9, 2.4))
        d += elm.Line().at((2.9, 2.4)).down().to((2.9, 0.7))
        d += elm.Ground().at((2.9, 0.7))
        # Q2：面积 N，发射极经 R1 接地
        q2 = d.add(elm.BjtNpn(circle=True).at((7.45, 2.4)))
        d += elm.Line().at(q2.absanchors["collector"]).to((8.2, 3.10))
        d += elm.Resistor().at(q2.absanchors["emitter"]).down().to((8.2, 0.85)).label("$R_1$", loc="bottom")
        d += elm.Ground().at((8.2, 0.85))
        d += elm.Line().at(q2.absanchors["base"]).left().to((6.9, 2.4))
        d += elm.Line().at((6.9, 2.4)).down().to((6.9, 0.7))
        d += elm.Ground().at((6.9, 0.7))
        # 运放输入：X 到 in1(-)，Y 到 in2(+)
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        d += elm.Line().at((4.2, 3.10)).left().to((1.4, 3.10))
        d += elm.Line().at((1.4, 3.10)).down().to((1.4, in1[1]))
        d += elm.Line().at((1.4, in1[1])).left().to(in1)
        d += elm.Line().at((8.2, 3.10)).left().to((5.4, 3.10))
        d += elm.Line().at((5.4, 3.10)).up().to((5.4, 4.72))
        d += elm.Line().at((5.4, 4.72)).left().to((1.15, 4.72))
        d += elm.Line().at((1.15, 4.72)).down().to((1.15, in2[1]))
        d += elm.Line().at((1.15, in2[1])).left().to(in2)
        # 标注
        d += elm.Label().at((2.3, 5.55)).label("虚短：$V_X=V_Y$", color=PRIMARY, fontsize=9)
        d += elm.Label().at((6.4, 5.55)).label("$\\Delta V_{BE}=V_T\\ln N$ 落在 $R_1$", color=SECONDARY, fontsize=8.8)
        d += elm.Label().at((3.45, 1.15)).label("$Q_1$ 面积 1", fontsize=8.3, color=PRIMARY)
        d += elm.Label().at((7.45, 1.15)).label("$Q_2$ 面积 N", fontsize=8.3, color=PRIMARY)
        d += elm.Label().at((5.4, -0.45)).label(
            "$I_{PTAT}=\\Delta V_{BE}/R_1$ 流过 $R_2$、$R_3$；$V_{REF}=V_{BE}+I_{PTAT}R_2$ 约 1.25 V",
            color="#333333", fontsize=8.8)

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-2.2, 10.8)
    ax.set_ylim(-0.9, 6.1)
    ax.set_title("经典三电阻带隙：运放把 X、Y 钉成同一电压", fontsize=10.5)
    return save(fig, "4.30", "three-resistor-bgr", output_dir)


def _virtual_short(output_dir: Path | None) -> Path:
    """5.2 运放虚短：两集电极同电压、同电流，面积差转成 V_BE 差。"""
    from matplotlib.patches import Polygon

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    ax1.add_patch(Polygon([(2.0, 1.9), (2.0, 3.7), (3.8, 2.8)], closed=True,
                          facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(2.25, 3.1, "-", fontsize=14, ha="center", va="center", color=PRIMARY)
    ax1.text(2.25, 2.45, "+", fontsize=12, ha="center", va="center", color=PRIMARY)
    ax1.plot([0.7, 2.0], [3.15, 3.15], color="#333333", lw=1.3)
    ax1.plot([0.7, 2.0], [2.45, 2.45], color="#333333", lw=1.3)
    ax1.text(0.15, 3.35, "X（$Q_1$ 集电极）", fontsize=8.3)
    ax1.text(0.15, 2.05, "Y（$Q_2$ 集电极）", fontsize=8.3)
    _arrow(ax1, (3.8, 2.8), (5.2, 2.8), color=PRIMARY, lw=1.6)
    ax1.text(4.5, 3.08, "控制两管基极", ha="center", fontsize=8.2, color=PRIMARY)
    _box(ax1, (7.95, 2.8), 3.5, 1.5,
         "虚短：$V_X=V_Y$\n两管匹配、同电流\n$I_{C1}=I_{C2}=I_0$", fc="#E8F5EE", ec=GREEN, fontsize=8.6)
    ax1.text(5.0, 0.55, "面积比 $N:1$ 让两管用不同的 $V_{BE}$ 承担同一电流",
             ha="center", fontsize=8.3, color="#555555")
    ax1.set_title("(a) 虚短把两个集电极钉在同一电压", fontsize=9.5)

    names = ["$V_{BE1}$（面积 1）", "$V_{BE2}$（面积 N=8）"]
    vals = [0.70, 0.70 - 0.026 * np.log(8)]
    ax2.bar([0, 1], vals, color=[PRIMARY, SECONDARY], width=0.55)
    for i, v in enumerate(vals):
        ax2.text(i, v - 0.025, f"{v:.3f} V", ha="center", va="top", fontsize=8.5, color="white")
    ax2.annotate("", xy=(1, vals[1]), xytext=(1, vals[0]),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax2.text(1.40, 0.45, "$\\Delta V_{BE}$\n$=V_T\\ln 8$\n约 54 mV",
             fontsize=8.3, color=GREEN, va="center")
    ax2.set_xticks([0, 1], names)
    ax2.set_xlim(-0.45, 2.45)
    ax2.set_ylim(0, 0.82)
    ax2.set_ylabel("基极-发射极电压 (V)")
    ax2.set_title("(b) 同电流下，面积大的管子 $V_{BE}$ 更低", fontsize=9.5)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "4.30", "virtual-short", output_dir)


def _ptat_chain(output_dir: Path | None) -> Path:
    """5.3 PTAT 电流生成：N=8、R1=5.4 kΩ、R2=60 kΩ 的数值信号链。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=3.5)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        ("$\\Delta V_{BE}=V_T\\ln 8$\n= 26 mV x 2.08\n$\\approx$ 54.1 mV", "#EAF2F8", PRIMARY),
        ("$I_{PTAT}=\\Delta V_{BE}/R_1$\n= 54.1 mV / 5.4 kΩ\n$\\approx$ 10 μA", "#EAF2F8", PRIMARY),
        ("$V_{R2}=I_{PTAT}R_2$\n= 10 μA x 60 kΩ\n= 0.6 V", "#FDF0E6", SECONDARY),
        ("$V_{REF}=V_{BE}+V_{R2}$\n= 0.65 V + 0.6 V\n$\\approx$ 1.25 V", "#E8F5EE", GREEN),
    ]
    xs = [1.9, 5.3, 8.7, 12.1]
    for x, (txt, fc, ec) in zip(xs, boxes):
        _box(ax, (x, 3.1), 3.0, 1.9, txt, fc=fc, ec=ec, fontsize=8.8)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        _arrow(ax, (x0 + 1.55, 3.1), (x1 - 1.55, 3.1), color="#333333", lw=1.8)
    ax.text(7.0, 0.85, "每一级只用到前一级的结果：电压 $\\to$ 电流 $\\to$ 电压 $\\to$ 总输出",
            ha="center", fontsize=9, color="#555555")
    ax.set_title("PTAT 数值链：面积比 N=8、$R_1$=5.4 kΩ、$R_2$=60 kΩ", fontsize=10)
    return save(fig, "4.30", "ptat-chain", output_dir)


def _vref_stack(output_dir: Path | None) -> Path:
    """5.4 输出电压推导：V_BE 与 V_R2 叠加；K=(R2/R1)lnN 的设计线。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    ax1.barh(0, 0.65, color=PRIMARY, height=0.45)
    ax1.barh(0, 0.60, left=0.65, color=ORANGE, height=0.45)
    ax1.text(0.325, 0, "$V_{BE2}$\n0.65 V", ha="center", va="center", fontsize=8.3, color="white")
    ax1.text(0.95, 0, "$V_{R2}$\n0.60 V", ha="center", va="center", fontsize=8.3, color="white")
    ax1.annotate("$V_{REF}=V_{BE2}+V_{R2}$\n$\\approx$ 1.25 V", xy=(1.25, 0.23), xytext=(0.7, 0.75),
                 fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.set_xlim(0, 1.55)
    ax1.set_ylim(-0.8, 1.15)
    ax1.set_yticks([])
    ax1.set_xlabel("电压 (V)")
    ax1.set_title("(a) 负温度项 + 正温度项叠成基准", fontsize=9.5)
    ax1.grid(True, axis="x", ls="--")

    ratio = np.linspace(0, 16, 300)
    for N, c in ((4, GREY), (8, PRIMARY), (16, SECONDARY)):
        ax2.plot(ratio, ratio * np.log(N), color=c, lw=1.8, label=f"N={N}")
    ax2.axhline(23, color=GREEN, ls="--", lw=1.1)
    ax2.plot([11.1], [23], "o", color=GREEN, ms=6)
    ax2.annotate("N=8、$R_2/R_1$=11.1\n$K=23$（$R_2$ 约 60 kΩ）", xy=(11.1, 23), xytext=(1.0, 39),
                 fontsize=8.3, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.set_xlim(0, 16)
    ax2.set_ylim(0, 46)
    ax2.set_xlabel("电阻比 $R_2/R_1$")
    ax2.set_ylabel("加权系数 $K=(R_2/R_1)\\ln N$")
    ax2.set_title("(b) 电阻比与面积比共同决定 K", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "4.30", "vref-stack", output_dir)


def _ptat_design_example(output_dir: Path | None) -> Path:
    """算一遍：N=8、R1=5.4 kΩ、R2=60 kΩ 的设计点与验算。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    r1 = np.linspace(2.0, 12.0, 300)
    iptat = 54.1 / r1
    ax1.plot(r1, iptat, color=PRIMARY, lw=2.0)
    ax1.plot([5.4], [54.1 / 5.4], "o", color=SECONDARY, ms=6)
    ax1.annotate("$R_1$=5.4 kΩ\n$I_{PTAT}$ 约 10 μA", xy=(5.4, 54.1 / 5.4), xytext=(6.3, 16),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(2, 12)
    ax1.set_ylim(0, 30)
    ax1.set_xlabel("$R_1$ (kΩ)")
    ax1.set_ylabel("$I_{PTAT}$ (μA)")
    ax1.set_title("(a) 由 $\\Delta V_{BE}$=54.1 mV 选 $R_1$", fontsize=9.5)
    ax1.grid(True, ls="--")

    r1b = np.linspace(2.0, 10.0, 300)
    r2b = r1b * 23 / np.log(8)
    ax2.plot(r1b, r2b, color=PRIMARY, lw=2.0)
    ax2.plot([5.4], [60.0], "o", color=SECONDARY, ms=6)
    ax2.annotate("$R_2$ 约 60 kΩ\n验算：10 μA x 60 kΩ = 0.6 V", xy=(5.4, 60.0), xytext=(5.7, 28),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(2, 10)
    ax2.set_ylim(0, 115)
    ax2.set_xlabel("$R_1$ (kΩ)")
    ax2.set_ylabel("$R_2$ (kΩ)")
    ax2.set_title("(b) 由 $K=23$ 反推 $R_2/R_1$ 约 11.1", fontsize=9.5)
    ax2.grid(True, ls="--")
    return save(fig, "4.30", "ptat-design-example", output_dir)


def _curvature_residual(output_dir: Path | None) -> Path:
    """6.2 二阶补偿：-40~125°C 上一阶残余、二阶补偿、曲率校正三条残余曲线。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.7)
    tc = np.linspace(-40, 125, 400)
    x = tc - 27.0
    r1 = -3.5e-3 * x**2
    r2 = -1.0e-3 * x**2
    r3 = -0.25e-3 * x**2
    ax.plot(tc, r1, color=SECONDARY, lw=2.0, label="一阶带隙：50~100 ppm/°C（约 20~50 mV）")
    ax.plot(tc, r2, color=ORANGE, lw=2.0, label="二阶补偿：10~30 ppm/°C")
    ax.plot(tc, r3, color=GREEN, lw=2.2, label="曲率校正：< 10 ppm/°C")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(27, color=GREY, ls=":", lw=1.0)
    ax.text(30, -4, "27 °C 处斜率调零", fontsize=8.3, color="#555555")
    ax.set_xlim(-40, 125)
    ax.set_ylim(-42, 5)
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("相对 27 °C 的偏差 (mV)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=7.8, loc="lower left")
    ax.set_title("一阶只把斜率调零，宽温区还剩抛物线残余", fontsize=10)
    return save(fig, "4.30", "curvature-residual", output_dir)


def _curvature_correction(output_dir: Path | None) -> Path:
    """6.3 曲率校正：V_BE 的向下弯曲由 K2 V_T^2 的向上弯曲抵消。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.7)
    tc = np.linspace(-40, 125, 400)
    x = tc - 27.0
    r1 = -3.5e-3 * x**2
    corr = 3.3e-3 * x**2
    total = r1 + corr
    ax.plot(tc, r1, color=SECONDARY, lw=2.0, ls="--", label="$V_{BE}$ 曲率项（开口向下）")
    ax.plot(tc, corr, color=ORANGE, lw=2.0, ls="--", label="$K_2 V_T^2$ 校正项（经 $K_1$ 重调后）")
    ax.plot(tc, total, color=PRIMARY, lw=2.3, label="相加后：残余 < 10 ppm/°C")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-40, 125)
    ax.set_ylim(-40, 40)
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("相对 27 °C 的偏差 (mV)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper center")
    ax.text(-36, -35, "$V_{REF}=V_{BE}+K_1V_T+K_2V_T^2$", fontsize=9.5, color=PRIMARY)
    ax.set_title("曲率校正：用一个向上弯的项抵消向下弯", fontsize=10)
    return save(fig, "4.30", "curvature-correction", output_dir)


def _low_voltage_bgr(output_dir: Path | None) -> Path:
    """7.1 低电压基准：亚阈值 CMOS 的 V_GS 抵消，以及电阻分压。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    tc = np.linspace(-40, 125, 300)
    tk = tc + 273.15
    vth = 0.50 - 0.5e-3 * (tc - 27)
    vptat = 0.15 * tk / 300.15
    vgs = vth + vptat
    ax1.plot(tc, vth, color=PRIMARY, lw=1.8, ls="--", label="$V_{TH}$（随 T 下降）")
    ax1.plot(tc, vptat, color=ORANGE, lw=1.8, ls="--", label="$nV_T\\ln(I_D/I_0)$（随 T 上升）")
    ax1.plot(tc, vgs, color=GREEN, lw=2.3, label="$V_{GS}$ 相加约 0.65 V")
    ax1.set_xlim(-40, 125)
    ax1.set_ylim(0, 1.0)
    ax1.set_xlabel("温度 (°C)")
    ax1.set_ylabel("电压 (V)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax1.set_title("(a) 亚阈值 CMOS：两段斜率相消", fontsize=9.5)

    ax2.barh(1, 0.6, color=GREEN, height=0.42)
    ax2.barh(1, 0.65, left=0.6, color=GREY, height=0.42, alpha=0.35)
    ax2.barh(0, 0.8, color=GREEN, height=0.42)
    ax2.barh(0, 0.45, left=0.8, color=GREY, height=0.42, alpha=0.35)
    ax2.text(0.30, 1, "0.6 V", ha="center", va="center", fontsize=8.5, color="white")
    ax2.text(0.40, 0, "0.8 V", ha="center", va="center", fontsize=8.5, color="white")
    ax2.text(1.25, 1, "从 1.25 V 分压", va="center", fontsize=8.3, color="#555555")
    ax2.text(1.25, 0, "从 1.25 V 分压", va="center", fontsize=8.3, color="#555555")
    ax2.set_yticks([1, 0], ["$V_{REF}$=0.6 V", "$V_{REF}$=0.8 V"])
    ax2.set_xlim(0, 1.6)
    ax2.set_ylim(-0.7, 1.7)
    ax2.set_xlabel("电压 (V)")
    ax2.set_title("(b) 电阻分压：$V_{REF}\\cdot R_2/(R_1+R_2)$", fontsize=9.5)
    ax2.grid(True, axis="x", ls="--")
    ax2.text(0.03, -0.55, "代价：电阻温漂、PSRR 降低、需缓冲驱动", fontsize=7.8, color=SECONDARY)
    return save(fig, "4.30", "low-voltage-bgr", output_dir)


def _chopper(output_dir: Path | None) -> Path:
    """7.3 斩波稳定：调制-放大-解调-低通时序，以及失调被搬到 f_chop 的频谱。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9, width_ratios=[1.25, 1.0])

    def sq(t):
        return np.where(np.sin(2 * np.pi * 0.5 * t) >= 0, 1.0, -1.0)

    rows = [
        {"name": "输入 $V_{in}$", "kind": "analog", "fn": lambda t: np.full_like(t, 0.6),
         "ylim": (-1.6, 1.6)},
        {"name": "调制 $\\times\\pm 1$", "kind": "analog", "fn": lambda t: 0.6 * sq(t),
         "ylim": (-1.6, 1.6)},
        {"name": "放大 + $V_{OS}$", "kind": "analog", "fn": lambda t: 0.6 * sq(t) + 0.45,
         "ylim": (-1.6, 1.6)},
        {"name": "解调", "kind": "analog", "fn": lambda t: 0.6 + 0.45 * sq(t),
         "ylim": (-1.6, 1.6)},
        {"name": "LPF 输出", "kind": "analog", "fn": lambda t: np.full_like(t, 0.6),
         "ylim": (-1.6, 1.6)},
    ]
    timing(ax1, rows, t_max=8,
           phases=[(0, 2, "调制"), (2, 4, "放大（失调加入）"), (4, 6, "解调"), (6, 8, "低通滤波")])
    ax1.set_title("(a) 斩波时序：失调被搬到方波频率", fontsize=9.5)

    ax2.set_xlim(-0.3, 3.2)
    ax2.set_ylim(-0.05, 2.5)
    ax2.vlines(-0.08, 1.55, 2.35, color=PRIMARY, lw=4)
    ax2.vlines(0.08, 1.55, 1.85, color=ORANGE, lw=4)
    ax2.text(-0.08, 2.42, "信号", ha="center", fontsize=8.3, color=PRIMARY)
    ax2.text(0.16, 1.92, "失调", ha="left", fontsize=8.3, color=ORANGE)
    ax2.text(1.55, 2.25, "斩波前：都在 DC", fontsize=8.3, color="#555555")
    ax2.vlines(-0.08, 0.05, 0.85, color=PRIMARY, lw=4)
    ax2.vlines(1.0, 0.05, 0.35, color=ORANGE, lw=4)
    ax2.text(-0.08, 0.92, "信号", ha="center", fontsize=8.3, color=PRIMARY)
    ax2.text(1.05, 0.42, "失调", ha="left", fontsize=8.3, color=ORANGE)
    f = np.linspace(0, 3.0, 200)
    ax2.plot(f, 0.85 / (1 + (f / 0.45) ** 2), color=GREEN, lw=1.8, ls="--")
    ax2.axvspan(0, 0.45, color=GREEN, alpha=0.10, lw=0)
    ax2.text(1.55, 1.65, "斩波后：失调在 $f_{chop}$", fontsize=8.3, color="#555555")
    ax2.annotate("被 LPF 滤掉", xy=(1.0, 0.35), xytext=(1.55, 0.75), fontsize=8.3, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.text(1.65, 0.16, "LPF 响应", fontsize=8.0, color=GREEN)
    ax2.set_xlabel("频率（以 $f_{chop}$ 为单位）")
    ax2.set_ylabel("幅度")
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("(b) 频谱：失调从 DC 搬到 $f_{chop}$", fontsize=9.5)
    return save(fig, "4.30", "chopper", output_dir)


def _startup_circuit(output_dir: Path | None) -> Path:
    """8.1 启动电路：启动管注入电流，V_REF 起来后自动关断。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.25, 1.0])

    def build(d):
        rail_y = 4.7
        d += elm.Line().at((-1.0, rail_y)).to((5.5, rail_y))
        d += elm.Label().at((-0.9, rail_y + 0.3)).label("$V_{DD}$", fontsize=9.5)
        m1 = d.add(elm.PFet().at((1.8, 3.8)))
        m2 = d.add(elm.PFet().at((4.6, 3.8)).reverse())
        ms = d.add(elm.PFet().at((-0.4, 3.8)))
        d += elm.Line().at(m1.absanchors["source"]).to((1.8, rail_y))
        d += elm.Line().at(m2.absanchors["source"]).to((4.6, rail_y))
        d += elm.Line().at(ms.absanchors["source"]).to((-0.4, rail_y))
        d += elm.Dot().at((1.8, rail_y))
        d += elm.Dot().at((4.6, rail_y))
        d += elm.Dot().at((-0.4, rail_y))
        g1 = m1.absanchors["gate"]
        g2 = m2.absanchors["gate"]
        d += elm.Line().at(g1).to(g2)
        d += elm.Line().at(g1).down().to((g1[0], 2.3))
        d += elm.Line().at((g1[0], 2.3)).left().to(m1.absanchors["drain"])
        d += elm.Dot().at(m1.absanchors["drain"])
        d += elm.Line().at(m2.absanchors["drain"]).down().to((4.6, 1.4))
        d += elm.Dot(open=True).at((4.6, 1.4))
        d += elm.Label().at((4.75, 1.25)).label("到带隙核心", fontsize=8.2, halign="left")
        # 启动管漏极接镜像节点
        d += elm.Line().at(ms.absanchors["drain"]).down().to((-0.4, 1.6))
        d += elm.Line().at((-0.4, 1.6)).right().to((1.8, 1.6))
        d += elm.Line().at((1.8, 1.6)).up().to(m1.absanchors["drain"])
        d += elm.Dot().at((1.8, 1.6))
        # 启动管栅极控制
        gs = ms.absanchors["gate"]
        d += elm.Line().at(gs).right().to((1.0, gs[1]))
        d += elm.Dot(open=True).at((1.0, gs[1]))
        d += elm.Label().at((-1.5, 1.05)).label("栅极由 $V_{REF}$ 检测：\n上电导通，正常后关断",
                                               fontsize=7.8, halign="left", color=ORANGE)
        d += elm.Label().at((-0.95, 3.45)).label("$M_s$", fontsize=9, color=ORANGE)
        d += elm.Label().at((1.25, 3.45)).label("$M_1$", fontsize=9)
        d += elm.Label().at((5.15, 3.45)).label("$M_2$", fontsize=9)

    circuit(ax1, build, fontsize=8.5)
    ax1.set_xlim(-1.6, 6.4)
    ax1.set_ylim(0.6, 5.5)
    ax1.set_title("(a) 启动管 + 电流镜：打破零电流简并点", fontsize=9.5)

    t = np.linspace(0, 2.0, 600)
    t0 = 0.15
    vref = np.where(t < t0, 0.0, 1.25 * (1 - np.exp(-(t - t0) / 0.18)))
    istart = np.where(t < t0, 0.25, 0.25 * np.exp(-(t - t0) / 0.12))
    ax2.plot(t, vref, color=PRIMARY, lw=2.2, label="$V_{REF}(t)$")
    ax2.plot(t, istart * (1.25 / 0.35), color=SECONDARY, lw=1.5, ls=":",
             label="$I_{start}$（示意）")
    ax2.axhline(1.25, color=GREY, ls="--", lw=1.0)
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-0.05, 1.5)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电压 (V)")
    ax2.grid(True, ls="--")
    ax2.axvspan(0, 0.7, color=ORANGE, alpha=0.12, lw=0)
    ax2.text(0.05, 1.33, "启动阶段", fontsize=8.3, color=ORANGE)
    ax2.text(0.95, 0.62, "V_REF 起来后\n启动管自动关断", fontsize=8.3, color=GREEN)
    ax2.legend(loc="lower right", frameon=False, fontsize=7.8)
    ax2.set_title("(b) 上电波形：从 0 被推到 1.25 V", fontsize=9.5)
    return save(fig, "4.30", "startup-circuit", output_dir)


def _psrr_family(output_dir: Path | None) -> Path:
    """8.2 PSRR 改善：四种手段的 PSRR 频率曲线族。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    f = np.logspace(0, 6, 400)
    specs = [
        ("无补偿 40~60 dB", 50, 1e3, GREY),
        ("去耦电容 60~70 dB", 65, 3e3, SKY),
        ("Cascode 70~80 dB", 75, 1e4, PRIMARY),
        ("前置稳压器 >80 dB", 85, 3e4, GREEN),
    ]
    for lab, p0, fc, c in specs:
        psrr = p0 - 20 * np.log10(np.sqrt(1 + (f / fc) ** 2))
        ax.semilogx(f, psrr, color=c, lw=2.0, label=lab)
    ax.set_xlim(1, 1e6)
    ax.set_ylim(0, 100)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("PSRR (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.text(1.5, 92, "改善手段把整条 PSRR 曲线抬高", fontsize=9, color="#555555")
    ax.set_title("PSRR 随频率下降：低频典型 60~80 dB", fontsize=10)
    return save(fig, "4.30", "psrr-family", output_dir)


def _noise_spectrum(output_dir: Path | None) -> Path:
    """8.3 噪声分析：运放 1/f、电阻热噪声、BJT 散粒噪声与总噪声，标出 0.1~10 Hz 积分区。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.7)
    f = np.logspace(-1, 5, 500)
    v_op = 3.0 * np.sqrt(1 + 20.0 / f)
    v_r = np.full_like(f, 1.8)
    v_bjt = np.full_like(f, 1.2)
    v_tot = np.sqrt(v_op**2 + v_r**2 + v_bjt**2)
    ax.loglog(f, v_op, color=PRIMARY, lw=1.8, label="运放：1/f + 热噪声")
    ax.loglog(f, v_r, color=ORANGE, lw=1.6, label="电阻热噪声")
    ax.loglog(f, v_bjt, color=GREEN, lw=1.6, label="BJT 散粒噪声")
    ax.loglog(f, v_tot, color=SECONDARY, lw=2.2, label="总噪声（平方和开方）")
    ax.axvspan(0.1, 10, color=SKY, alpha=0.18, lw=0)
    ax.text(0.14, 55, "积分区 0.1~10 Hz（阴影）\n典型 10~50 μVrms", fontsize=8.5, color=PRIMARY)
    from matplotlib.ticker import NullFormatter

    ax.set_xticks([0.1, 1, 10, 100, 1000, 10000, 100000],
                  ["0.1", "1", "10", "100", "1k", "10k", "100k"])
    ax.set_yticks([0.5, 1, 2, 5, 10, 20, 50, 100],
                  ["0.5", "1", "2", "5", "10", "20", "50", "100"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlim(0.1, 1e5)
    ax.set_ylim(0.5, 100)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("输出噪声谱密度 (μV/$\\sqrt{Hz}$)")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_title("输出噪声 = 三部分功率相加；低频看运放 1/f", fontsize=10)
    return save(fig, "4.30", "bgr-noise-spectrum", output_dir)


def _layout_matching(output_dir: Path | None) -> Path:
    """8.4 版图匹配：共质心阵列，以及三类失配折合到输出的量级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    pattern = [
        ["D", "A", "B", "A", "B", "D"],
        ["A", "B", "A", "B", "A", "B"],
        ["B", "A", "B", "A", "B", "A"],
        ["A", "B", "A", "B", "A", "B"],
        ["B", "A", "B", "A", "B", "A"],
        ["D", "B", "A", "B", "A", "D"],
    ]
    colors = {"A": PRIMARY, "B": SECONDARY, "D": GREY}
    for r in range(6):
        for c in range(6):
            key = pattern[r][c]
            fc = colors[key]
            alpha = 0.18 if key == "D" else 0.40
            ax1.add_patch(FancyBboxPatch((c, -r), 0.94, 0.94,
                                         boxstyle="round,pad=0.0,rounding_size=0.05",
                                         facecolor=fc, alpha=alpha, edgecolor=fc, lw=1.0))
            if key != "D":
                ax1.text(c + 0.47, -r + 0.47, "Q1" if key == "A" else "Q2",
                         ha="center", va="center", fontsize=7.5)
            else:
                ax1.text(c + 0.47, -r + 0.47, "D", ha="center", va="center",
                         fontsize=7.0, color="#666666")
    ax1.plot([3], [-3], "+", color="#333333", ms=16, mew=1.8)
    ax1.text(3.0, 1.35, "共质心：Q1、Q2 重心重合，外围虚设 D", ha="center", fontsize=8.3, color="#333333")
    ax1.set_xlim(-0.3, 6.3)
    ax1.set_ylim(-5.8, 1.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("(a) 4x4 共质心 + 虚设器件", fontsize=9.5)

    specs = [
        ("BJT $V_{BE}$ 匹配 1~2 mV", 1.0, 2.0, PRIMARY),
        ("电阻比 0.1%~0.01%\n折合到 0.6 V PTAT", 0.06, 0.6, ORANGE),
        ("运放失调 1~5 mV（未修调）", 1.0, 5.0, SECONDARY),
    ]
    for i, (lab, lo, hi, c) in enumerate(specs):
        y = 2 - i
        ax2.plot([lo, hi], [y, y], color=c, lw=6, solid_capstyle="round")
        ax2.text(hi * 1.15, y, f"{lo:g}~{hi:g} mV", va="center", fontsize=8.2, color=c)
    from matplotlib.ticker import NullFormatter

    ax2.set_xscale("log")
    ax2.set_yticks([2, 1, 0], ["BJT 匹配", "电阻比", "运放失调"])
    ax2.set_xticks([0.05, 0.1, 0.5, 1, 5, 10], ["0.05", "0.1", "0.5", "1", "5", "10"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlim(0.04, 20)
    ax2.set_ylim(-0.7, 2.7)
    ax2.set_xlabel("折合到 $V_{REF}$ 的误差 (mV，对数刻度)")
    ax2.grid(True, which="both", axis="x", ls="--")
    ax2.text(0.045, -0.55, "匹配不好，温漂与初始精度都会被失调吃掉", fontsize=7.8, color="#555555")
    ax2.set_title("(b) 三类失配的量级", fontsize=9.5)
    return save(fig, "4.30", "layout-matching", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5),
                                   gridspec_kw={"wspace": 0.26, "width_ratios": [1.2, 1.0]})
    _temperature(ax1)
    _startup(ax2)
    fig.tight_layout()

    return [
        save_dot(CORE, "4.30", "bandgap-core", output_dir),
        save_svg(fig, "4.30", "bandgap-temp-startup", output_dir),
        _ref_disturbance(output_dir),
        _ref_metrics(output_dir),
        _vbe_temperature(output_dir),
        _vt_temperature(output_dir),
        _k_choice(output_dir),
        _k_calc_example(output_dir),
        _vg0_bandgap(output_dir),
        _current_mode_bgr(output_dir),
        _three_resistor_bgr(output_dir),
        _virtual_short(output_dir),
        _ptat_chain(output_dir),
        _vref_stack(output_dir),
        _ptat_design_example(output_dir),
        _curvature_residual(output_dir),
        _curvature_correction(output_dir),
        _low_voltage_bgr(output_dir),
        _chopper(output_dir),
        _startup_circuit(output_dir),
        _psrr_family(output_dir),
        _noise_spectrum(output_dir),
        _layout_matching(output_dir),
    ]
