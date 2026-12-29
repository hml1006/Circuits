"""2.16 AGC：环路框图与增益/输出响应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.16"]

DOT = r"""
digraph agc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  vin  [label="输入\nRF / IF"];
  vga  [label="可变增益放大器\nVGA"];
  vout [label="输出\n幅度稳定"];
  det  [label="峰值检测\n/ 对数检波"];
  err  [label="误差放大\nVdet - Vref", fillcolor="#FCE9D6", color="#D55E00"];
  lf   [label="环路滤波\n(快充慢放)", fillcolor="#E3F1E9", color="#009E73"];
  ref  [label="参考电压\nVref", shape=plaintext, style=""];

  vin -> vga;
  vga -> vout;
  vout -> det [label="取样"];
  det -> err;
  ref -> err;
  err -> lf [label="误差"];
  lf -> vga [label="控制电压 Vc", constraint=false];
}
"""


def _gain_curve(ax):
    """线性 dB 控制的增益曲线（以 AD603 量级为例）。"""
    vc = np.linspace(0, 1.0, 400)
    gmax, slope = 30.0, 40.0
    gain = gmax - slope * vc
    ax.plot(vc, gain, color=PRIMARY, lw=1.8)
    ax.axhline(0, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax.annotate("斜率 40 dB/V\n（线性 dB 控制）", xy=(0.55, 8), xytext=(0.42, -14),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(0.03, -12, "控制电压越高，增益越低", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-14, 34)
    ax.set_xlabel("控制电压 $V_c$ (V)")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.set_title("(a) VGA 的增益控制曲线", fontsize=10)


def _envelope(ax):
    """输入阶跃下，输出包络的建立与释放。"""
    t = np.linspace(0, 14, 3000)
    pin = np.where(t < 1, -80.0, np.where(t < 8, -20.0, -80.0))
    out = np.zeros_like(t)
    out[t < 1] = 0.0
    up = (t >= 1) & (t < 8)
    out[up] = 60.0 * np.exp(-(t[up] - 1.0) / 0.35)
    down = t >= 8
    out[down] = -60.0 * np.exp(-(t[down] - 8.0) / 2.2)
    out = np.clip(out, -85, 65)

    ax.plot(t, pin, color=OKABE_ITO["grey"], ls="--", lw=1.2, label="输入功率")
    ax.plot(t, out, color=PRIMARY, lw=1.5, label="输出包络")
    ax.axhline(0, color=ACCENT, ls=":", lw=0.9)
    ax.annotate("建立时间 $t_{attack}$\n快速压回 0 dBm", xy=(1.35, 8), xytext=(2.1, 32),
                fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("释放时间 $t_{release}$\n慢慢恢复增益", xy=(9.6, -28), xytext=(10.2, -62),
                fontsize=8.2, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.set_xlim(0, 14)
    ax.set_ylim(-88, 68)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("功率 (dBm)")
    ax.grid(True, ls="--", alpha=0.6)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("(b) 输入突变 60 dB，输出被“拉回”设定值", fontsize=10)


def _response(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 3.8))
    _gain_curve(ax1)
    _envelope(ax2)
    fig.tight_layout()
    return save_svg(fig, "2.16", "agc-response", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.16）：公式配图与算例
# ---------------------------------------------------------------------------

import schemdraw.elements as elm
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.ticker import NullFormatter

from primitives import (GREEN, GREY, ORANGE, bode, circuit, dot_graph, mark_margins, panel_grid,
                        save, timing)


def _kbox(ax, x, y, w, h, text, color, fontsize=9.5, face="#F4F8FB"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                                linewidth=1.3, edgecolor=color, facecolor=face))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _karrow(ax, p0, p1, color="#333333", lw=1.2, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=12, linewidth=lw,
                                 color=color, linestyle=ls, shrinkA=0, shrinkB=0))


def _agc_goal(output_dir: Path | None) -> Path:
    """1.1 定义：输入在 -100~-10 dBm 乱跳时，AGC 把输出钉在 0 dBm。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    steps = [(0.0, -90), (0.7, -30), (1.4, -75), (2.1, -15), (2.8, -60), (3.5, -100),
             (4.2, -25), (4.9, -50), (5.6, -10), (6.3, -85), (7.0, -40), (7.7, -95),
             (8.4, -20), (9.1, -70)]
    t0 = np.array([s[0] for s in steps])
    p0 = np.array([s[1] for s in steps], dtype=float)
    t = np.linspace(0, 10, 1600)
    pin = p0[np.clip(np.searchsorted(t0, t, side="right") - 1, 0, len(p0) - 1)]
    for ax in (ax1, ax2):
        ax.axhspan(-5, 5, color=GREEN, alpha=0.16, lw=0)
        ax.plot(t, pin, color=GREY, ls="--", lw=1.2)
        ax.set_xlim(0, 10)
        ax.set_ylim(-115, 135)
        ax.set_xlabel("时间（示意）")
        ax.set_ylabel("功率 (dBm)")
        ax.grid(True, ls="--")
    ax1.plot(t, pin + 80.0, color=PRIMARY, lw=1.7)
    ax1.text(0.2, 118, "输出 = 输入 + 80 dB（固定增益，-20 ~ +70 dBm）", fontsize=8.2, color=PRIMARY)
    ax1.text(0.2, 98, "绿色带 = 后级能接受的窗口（-5 ~ +5 dBm）", fontsize=8.2, color=GREEN)
    ax1.text(0.2, 78, "灰色虚线 = 输入功率（-100 ~ -10 dBm 乱跳）", fontsize=8.2, color=GREY)
    ax1.set_title("(a) 无 AGC：输出跟着输入乱跳", fontsize=10)
    ax2.plot(t, 0.8 * np.sin(2 * np.pi * t / 1.1), color=SECONDARY, lw=1.7)
    ax2.text(0.2, 118, "输出稳在 0 dBm 附近（±1 dB）", fontsize=8.2, color=SECONDARY)
    ax2.text(0.2, 98, "绿色带 = 后级能接受的窗口，输出始终落在其中", fontsize=8.2, color=GREEN)
    ax2.text(0.2, 78, "灰色虚线 = 输入功率（同左）", fontsize=8.2, color=GREY)
    ax2.set_title("(b) 有 AGC：增益自动反向调整", fontsize=10)
    return save(fig, "2.16", "agc-goal", output_dir)


def _agc_metrics(output_dir: Path | None) -> Path:
    """1.3 动态范围（输入数轴）与压缩比（输入-输出传输曲线）的定义图。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    ax1.add_patch(Rectangle((-100, 0.25), 90, 0.5, facecolor=PRIMARY, alpha=0.22, edgecolor=PRIMARY, lw=1.4))
    ax1.annotate("", xy=(-10, 1.0), xytext=(-100, 1.0), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax1.text(-55, 1.08, "$DR_{in}$ = 90 dB（-100 ~ -10 dBm）", ha="center", fontsize=9.5, color=PRIMARY)
    for p in (-100, -80, -60, -40, -20, -10):
        ax1.plot([p, p], [0.18, 0.82], color="#333333", lw=0.8)
        ax1.text(p, 0.10, str(p), ha="center", va="top", fontsize=8.5)
    ax1.text(-100, -0.42, "横轴：输入功率 (dBm)。每 20 dB 电压幅度乘 10，\n90 dB 对应电压比约 31623 倍（功率比 10 亿倍）",
             fontsize=8.2, color="#333333")
    ax1.set_xlim(-112, 8)
    ax1.set_ylim(-0.85, 1.5)
    ax1.axis("off")
    ax1.set_title("(a) 动态范围：AGC 能扛住的输入跨度", fontsize=10)

    x = np.linspace(-60, 0, 400)
    thr = -50.0
    y_cr4 = np.where(x <= thr, x, thr + (x - thr) / 4.0)
    ax2.plot(x, x, "--", color=GREY, lw=1.2)
    ax2.plot(x, y_cr4, color=PRIMARY, lw=1.9)
    ax2.axvline(thr, color=ORANGE, ls=":", lw=1.1)
    ax2.text(thr, -10, "阈值 -50 dBm", ha="center", fontsize=8.3, color=ORANGE,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax2.annotate("", xy=(-50, -56), xytext=(-10, -56), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax2.text(-30, -57.5, "输入变 40 dB", ha="center", va="top", fontsize=8.3, color=SECONDARY)
    ax2.annotate("", xy=(-11, -50), xytext=(-11, -40), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax2.text(-9.5, -45, "输出只变 10 dB", ha="left", va="center", fontsize=8.3, color=GREEN)
    ax2.text(-59, -72, "$CR$ = 40 dB / 10 dB = 4", fontsize=8.6, color=PRIMARY, va="bottom")
    ax2.text(-59, -4, "虚线：不压缩（CR = 1）", fontsize=8.2, color=GREY)
    ax2.set_xlim(-60, 4)
    ax2.set_ylim(-78, 5)
    ax2.set_xlabel("输入电平 (dBm)")
    ax2.set_ylabel("输出电平 (dBm)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 压缩比：输入变多少，输出只变多少", fontsize=10)
    return save(fig, "2.16", "agc-metrics", output_dir)


def _agc_error(output_dir: Path | None) -> Path:
    """2.2 工作原理：误差放大把 (V_det - V_ref) 变成 V_c，V_c 再反向调增益。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    vdet = np.linspace(0.4, 1.6, 400)
    vref = 1.0
    vc = np.clip(0.75 + 1.5 * (vdet - vref), 0.0, 1.5)
    ax1.plot(vdet, vc, color=ORANGE, lw=1.9)
    ax1.axvline(vref, color=GREY, ls="--", lw=1.0)
    ax1.axhline(0.75, color=GREY, ls=":", lw=1.0)
    ax1.plot([vref], [0.75], "o", color=SECONDARY, ms=6)
    ax1.annotate("平衡点 $V_{det}=V_{ref}$\n$V_c=0.75$ V", xy=(vref, 0.75), xytext=(0.45, 1.15),
                 fontsize=8.4, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(1.03, 0.12, "$V_{det}>V_{ref}$：输出偏高\n$V_c$ 抬高 $\\to$ 增益下降", fontsize=8.2, color=ORANGE)
    ax1.set_xlim(0.4, 1.6)
    ax1.set_ylim(0, 1.6)
    ax1.set_xlabel("检波电压 $V_{det}$ (V)")
    ax1.set_ylabel("控制电压 $V_c$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 误差放大 + 环路滤波：$V_{det}$ 越高 $V_c$ 越高", fontsize=9.6)

    vcs = np.linspace(0, 1.5, 300)
    gain = 60 - 40 * vcs
    ax2.plot(vcs, gain, color=PRIMARY, lw=1.9)
    ax2.axvline(0.75, color=GREY, ls="--", lw=1.0)
    ax2.axhline(30, color=GREY, ls=":", lw=1.0)
    ax2.plot([0.75], [30], "o", color=SECONDARY, ms=6)
    ax2.annotate("平衡点 $V_c=0.75$ V\n增益 30 dB", xy=(0.75, 30), xytext=(0.86, 45),
                 fontsize=8.4, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.06, 6, "$G(dB)=60-40\\,V_c$\n$V_c$ 越高 $\\to$ 增益越低\n$\\to$ 输出回落（负反馈）", fontsize=8.2, color=PRIMARY)
    ax2.set_xlim(0, 1.5)
    ax2.set_ylim(0, 65)
    ax2.set_xlabel("控制电压 $V_c$ (V)")
    ax2.set_ylabel("VGA 增益 (dB)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) VGA：控制电压越高，增益越低", fontsize=9.6)
    return save(fig, "2.16", "agc-error", output_dir)


def _ota_gain(output_dir: Path | None) -> Path:
    """3.1 OTA 压控增益：g_m = I_ABC/(2V_T)，偏置电流每乘 10 增益加 20 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    ax1.set_xlim(0, 10.4)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    _kbox(ax1, 0.4, 3.4, 1.9, 1.1, "输入 $V_{in}$", GREY, fontsize=9)
    _kbox(ax1, 3.0, 3.1, 3.4, 1.7, "OTA（跨导放大器）\n$I_{out}=g_m V_{in}$\n$g_m=I_{ABC}/(2V_T)$", PRIMARY, fontsize=8.8)
    _kbox(ax1, 7.2, 3.4, 2.2, 1.1, "负载 $R_L$\n电流转电压", SECONDARY, fontsize=9)
    _karrow(ax1, (2.3, 3.95), (3.0, 3.95), color=GREY)
    _karrow(ax1, (6.4, 3.95), (7.2, 3.95), color=PRIMARY)
    ax1.text(6.8, 4.15, "$I_{out}$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(9.45, 3.95, "$V_{out}$", ha="left", va="center", fontsize=9.5, color=SECONDARY)
    _karrow(ax1, (4.7, 1.5), (4.7, 3.1), color=ORANGE)
    ax1.text(4.85, 1.9, "偏置电流 $I_{ABC}$\n（由控制电压 $V_c$ 给定）", ha="left", fontsize=8.4, color=ORANGE)
    ax1.text(5.0, 0.45, "$A_v=g_m R_L=\\frac{I_{ABC}}{2V_T}R_L$，$V_T\\approx26$ mV", ha="center", fontsize=9.2)
    ax1.set_title("(a) OTA：用偏置电流调跨导，从而调增益", fontsize=9.6)

    iabc = np.logspace(-6, -3, 300)
    av = iabc / (2 * 0.026) * 10e3
    ax2.semilogx(iabc * 1e6, 20 * np.log10(av), color=PRIMARY, lw=1.9)
    for i_u, lab, off in ((10, "10 $\\mu$A $\\to$ 5.7 dB", (6, -14)),
                          (100, "100 $\\mu$A $\\to$ 25.7 dB", (-12, 12)),
                          (1000, "1 mA $\\to$ 45.7 dB", (-16, -16))):
        y = 20 * np.log10(i_u * 1e-6 / (2 * 0.026) * 10e3)
        ax2.plot([i_u], [y], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(i_u, y), xytext=off, textcoords="offset points", fontsize=8.2, color=SECONDARY)
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(-25, 55)
    ax2.set_xlabel("偏置电流 $I_{ABC}$ ($\\mu$A，对数刻度)")
    ax2.set_ylabel("增益 $A_v$ (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) $R_L=10$ kΩ：电流每乘 10，增益加 20 dB", fontsize=9.6)
    return save(fig, "2.16", "agc-ota-gain", output_dir)


def _pga_vs_vga(output_dir: Path | None) -> Path:
    """3.2 PGA：VGA 连续增益 vs PGA 阶梯档位；电阻网络 + 模拟开关实现。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=4.2, width_ratios=[1.0, 1.15])
    x = np.linspace(0, 1, 400)
    ax1.plot(x, 60 - 60 * x, color=PRIMARY, lw=1.9, label="VGA：连续可调（旋钮）")
    levels = np.array([60.0, 40.0, 20.0, 0.0])
    ax1.step(np.arange(5) / 4.0, np.append(levels, levels[-1]), where="post", color=SECONDARY,
             lw=1.8, ls="--", label="PGA：4 档跳变（0/20/40/60 dB）")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 68)
    ax1.set_xlabel("归一化控制量（PGA 为编码档位，VGA 为连续电压）")
    ax1.set_ylabel("增益 (dB)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=8.2)
    ax1.set_title("(a) VGA 连续 vs PGA 阶梯", fontsize=9.8)

    def build(d):
        op = d.add(elm.Opamp().at((4.0, 2.0)))
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        out = op.absanchors["out"]
        d += elm.Line().at(in1).left().tox(3.2)
        d += elm.Resistor().left().tox(1.5).label("$R_{in}$", loc="top")
        d += elm.Label().at((1.45, 2.625)).label("$V_{in}$", loc="left")
        d += elm.Line().at(in2).left().tox(3.2)
        d += elm.Ground()
        d += elm.Line().at(out).right().tox(7.6)
        d += elm.Label().at((7.65, 2.0)).label("$V_{out}$", loc="right")
        d += elm.Line().at((3.2, 2.625)).up().toy(5.6)
        d += elm.Line().at((7.6, 2.0)).up().toy(5.6)
        for y, rlab, swlab in ((3.9, "$R_{f1}$", "S1"), (4.75, "$R_{f2}$", "S2"), (5.6, "$R_{f3}$", "S3")):
            d += elm.Switch().at((7.6, y)).left().tox(6.1).label(swlab, loc="top", fontsize=8)
            d += elm.Resistor().at((6.1, y)).left().tox(4.1).label(rlab, loc="top", fontsize=8)
            d += elm.Line().at((4.1, y)).left().tox(3.2)

    circuit(ax2, build, fontsize=8.5)
    ax2.set_xlim(-0.2, 8.6)
    ax2.set_ylim(-1.35, 6.6)
    ax2.text(4.2, -0.7, "模拟开关 S1~S3 由数字编码选通，切换反馈电阻：\n"
             "$R_{in}$=10 kΩ，$R_{f1}$=10 kΩ $\\to$ |G|=1；$R_{f2}$=20 kΩ $\\to$ |G|=2；$R_{f3}$=100 kΩ $\\to$ |G|=10",
             ha="center", fontsize=8.0, color="#333333")
    ax2.set_title("(b) 电阻网络 + 模拟开关的 PGA 电路", fontsize=9.8)
    return save(fig, "2.16", "agc-pga-vs-vga", output_dir)


def _log_curve(output_dir: Path | None) -> Path:
    """4.1 对数放大器：V_out 对 V_in 在 x 对数坐标下是直线；多级限幅求和近似直线。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8)
    vin = np.logspace(-1, 4, 400)
    vout = 0.5 * np.log10(vin)
    ax1.semilogx(vin, vout, color=PRIMARY, lw=1.9)
    for v0 in (1, 10, 100, 1000, 10000):
        y0 = 0.5 * np.log10(v0)
        ax1.plot([v0], [y0], "o", color=SECONDARY, ms=5)
        ax1.text(v0 * (1.12 if v0 < 10000 else 0.88), y0 - 0.15, "$%.1f$ V" % y0,
                 ha="left" if v0 < 10000 else "right", va="top", fontsize=7.8, color=SECONDARY)
    ax1.annotate("每 10 倍（20 dB）\n升 0.5 V", xy=(31, 0.75), xytext=(0.5, -0.62), fontsize=8.2, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.text(0.12, 2.62, "$V_{out}=V_Y\\log_{10}(V_{in}/V_X)$\n$V_X=1$ mV，$V_Y=0.5$ V/decade", fontsize=8.4, color=PRIMARY)
    ax1.set_xlim(0.1, 10000)
    ax1.set_ylim(-0.9, 3.0)
    ax1.set_xticks([0.1, 1, 10, 100, 1000, 10000])
    ax1.set_xticklabels(["0.1", "1", "10", "100", "1000", "10000"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("输入电压 $V_{in}$ (mV，对数刻度)")
    ax1.set_ylabel("输出电压 $V_{out}$ (V)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 对数放大：输入按十倍变，输出按等步长变", fontsize=9.6)

    p = np.linspace(-60, 0, 600)
    vin_mv = 10 ** (p / 20.0)
    vl = 20.0
    total = np.zeros_like(p)
    for k in range(10):
        y = np.minimum(10 ** (0.5 * k) * vin_mv, vl)
        total += y
        if k in (5, 6, 7):
            ax2.plot(p, y, color=GREY, lw=0.9, ls=":", alpha=0.9)
    ax2.plot(p, total, color=PRIMARY, lw=1.9)
    ax2.text(-58, 152, "求和后每 5 dB 约升 10 mV（近似直线）", fontsize=8.2, color=PRIMARY)
    ax2.annotate("", xy=(-18, 104), xytext=(-30, 146), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(-36, 26, "单级输出（虚线，到 20 mV 限幅）", fontsize=8.0, color=GREY)
    ax2.set_xlim(-60, 0)
    ax2.set_ylim(0, 178)
    ax2.set_xlabel("输入电平 (dB，以 1 mV 为 0 dB)")
    ax2.set_ylabel("检波求和输出 (mV)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 10 级限幅放大（每级 10 dB）：逐级限幅后求和", fontsize=9.6)
    return save(fig, "2.16", "agc-log-curve", output_dir)


def _log_advantage(output_dir: Path | None) -> Path:
    """4.2 优势：线性检波输出跨 5 个数量级；对数检波 0~2.5 V 覆盖 100 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8)
    p = np.linspace(-100, 0, 500)
    v_lin = 10 ** (p / 20.0)
    ax1.semilogy(p, v_lin, color=PRIMARY, lw=1.9)
    ax1.plot([-100], [1e-5], "o", color=SECONDARY, ms=5)
    ax1.plot([0], [1.0], "o", color=SECONDARY, ms=5)
    ax1.annotate("-100 dBm：10 $\\mu$V\n早被噪声淹没", xy=(-100, 1e-5), xytext=(-98, 2e-4),
                 fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("0 dBm：1 V\n撑满后级电源", xy=(0, 1.0), xytext=(-52, 0.35),
                 fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(-98, 0.4, "输出跨 5 个数量级（10 万倍）", fontsize=8.4, color=PRIMARY)
    ax1.set_xlim(-100, 0)
    ax1.set_ylim(1e-6, 3.0)
    ax1.set_yticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.1, 1.0])
    ax1.set_yticklabels(["1 $\\mu$V", "10 $\\mu$V", "100 $\\mu$V", "1 mV", "10 mV", "0.1 V", "1 V"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("输入功率 (dBm)")
    ax1.set_ylabel("线性检波输出 (V，对数刻度)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 线性检波：输出范围太宽", fontsize=9.6)

    v_log = 0.5 * (p + 100) / 20.0
    ax2.plot(p, v_log, color=ORANGE, lw=1.9)
    for p0, lab, off in ((-100, "-100 dBm $\\to$ 0 V", (8, 6)), (-50, "-50 dBm $\\to$ 1.25 V", (-8, 10)),
                         (0, "0 dBm $\\to$ 2.5 V", (-8, -16))):
        v0 = 0.5 * (p0 + 100) / 20.0
        ax2.plot([p0], [v0], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(p0, v0), xytext=off, textcoords="offset points", fontsize=8.2, color=SECONDARY)
    ax2.text(-98, 2.55, "每 20 dB 升 0.5 V：输出直接读 dB", fontsize=8.4, color=ORANGE)
    ax2.set_xlim(-100, 0)
    ax2.set_ylim(0, 2.95)
    ax2.set_xlabel("输入功率 (dBm)")
    ax2.set_ylabel("对数检波输出 (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 对数检波：0~2.5 V 覆盖 100 dB", fontsize=9.6)
    return save(fig, "2.16", "agc-log-advantage", output_dir)


def _log_rssi(output_dir: Path | None) -> Path:
    """4.3 解调型对数放大器：多级限幅放大 + 各级检波 + 求和 → RSSI。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0.2, 6.2)
    ax.axis("off")
    _kbox(ax, 0.15, 4.3, 1.15, 0.8, "RF 输入", GREY, fontsize=8.8, face="#F4F4F4")
    centers = []
    for i in range(5):
        x0 = 1.6 + i * 1.45
        _kbox(ax, x0, 4.3, 1.15, 0.8, "$A_%d$" % (i + 1), PRIMARY, fontsize=9.5, face="#EAF2F8")
        centers.append(x0 + 0.575)
    _kbox(ax, 9.05, 4.3, 1.5, 0.8, "后级解调", GREEN, fontsize=8.8, face="#E8F5EE")
    ax.text(11.1, 4.7, "信号主路", ha="left", va="center", fontsize=8.8, color="#333333")
    _karrow(ax, (1.3, 4.7), (1.6, 4.7), color=GREY)
    for i in range(4):
        _karrow(ax, (1.6 + i * 1.45 + 1.15, 4.7), (1.6 + (i + 1) * 1.45, 4.7), color=PRIMARY)
    _karrow(ax, (8.8, 4.7), (9.05, 4.7), color=PRIMARY)
    _karrow(ax, (10.55, 4.7), (10.95, 4.7), color=GREEN)
    # 各级检波
    for i, cx in enumerate(centers):
        ax.plot([cx + 0.575], [4.7], "o", color=PRIMARY, ms=3.5)
        _karrow(ax, (cx + 0.575, 4.7), (cx + 0.575, 3.65), color=ORANGE)
        _kbox(ax, cx - 0.45, 2.95, 0.9, 0.7, "检波", ORANGE, fontsize=8.5, face="#FFF4E0")
        _karrow(ax, (cx, 2.95), (cx, 2.2), color=ORANGE)
    ax.plot([centers[0], centers[-1]], [2.2, 2.2], color=ORANGE, lw=1.3)
    _karrow(ax, (6.0, 2.2), (6.0, 1.75), color=ORANGE)
    _kbox(ax, 4.7, 0.85, 2.6, 0.9, "求和 + 滤波", SECONDARY, fontsize=9.0, face="#FCE9D6")
    _karrow(ax, (7.3, 1.3), (8.4, 1.3), color=SECONDARY)
    ax.text(8.55, 1.3, "$V_{RSSI}\\propto$ 输入功率 (dB)", ha="left", va="center", fontsize=9.0, color=SECONDARY)
    ax.text(0.2, 5.75, "每级增益 10~20 dB、限幅 20 mV：信号越强，越靠前的级先进入限幅；各级检波电流相加，总和与输入 dB 成正比",
            fontsize=8.6, color="#333333")
    ax.text(0.2, 0.42, "$A_1$~$A_5$：级联限幅放大器", fontsize=8.4, color=PRIMARY)
    ax.set_title("解调型对数放大器（RSSI）：逐级限幅 + 逐级检波 + 求和", fontsize=10)
    return save(fig, "2.16", "agc-log-rssi", output_dir)


def _agc_timing(output_dir: Path | None) -> Path:
    """5.1 建立/释放：四行时序，t_attack = CΔV/I_charge = 1 ms，t_release = 100 ms。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.9)

    def rows(up: bool, tau: float):
        p_lo, p_hi = -60.0, -20.0

        def pin(t):
            return np.where(t < 0.5, p_lo if up else p_hi, p_hi if up else p_lo)

        def vc(t):
            u = np.clip((t - 0.5) / tau, 0.0, 1.0)
            return u if up else 1.0 - u

        def gain(t):
            return 60.0 - 40.0 * vc(t)

        def pout(t):
            return pin(t) + gain(t)

        return [
            {"name": "输入功率", "kind": "analog", "fn": pin, "ylim": (-65, -15), "color": GREY},
            {"name": "控制电压 $V_c$", "kind": "analog", "fn": vc, "ylim": (-0.1, 1.1), "color": ORANGE},
            {"name": "VGA 增益", "kind": "analog", "fn": gain, "ylim": (15, 65), "color": PRIMARY},
            {"name": "输出功率", "kind": "analog", "fn": pout, "ylim": (-45, 45), "color": SECONDARY,
             "xlabel": "时间 (ms)"},
        ]

    timing(ax1, rows(True, 1.0), t_max=4.0, marks=[(1.5, "t_attack = 1 ms")], lane_h=1.05)
    ax1.set_title("(a) 输入突增 40 dB：1 ms 把增益压回去（快充）", fontsize=9.6)
    timing(ax2, rows(False, 100.0), t_max=300.0, marks=[(100.5, "t_release = 100 ms")], lane_h=1.05)
    ax2.set_title("(b) 输入突降 40 dB：100 ms 才慢慢放开（慢放）", fontsize=9.6)
    return save(fig, "2.16", "agc-timing", output_dir)


def _agc_dynamic_range(output_dir: Path | None) -> Path:
    """5.2 动态范围扩展：传输曲线三区 + 延迟式 AGC 阈值 + 90 dB 输入范围。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=4.2)
    x = np.linspace(-100, 0, 1200)
    y_norm = np.where(x < -90, x + 90, np.where(x < -10, 0.0, x + 10))
    y_delay = np.where(x < -80, x + 90, 10.0)
    ax.axvspan(-100, -90, color=GREY, alpha=0.12, lw=0)
    ax.axvspan(-90, -10, color=GREEN, alpha=0.08, lw=0)
    ax.axvspan(-10, 0, color=ORANGE, alpha=0.10, lw=0)
    ax.fill_between([-90, -10], -1, 1, color=PRIMARY, alpha=0.25, lw=0)
    ax.plot(x, y_norm, color=PRIMARY, lw=2.0)
    ax.plot(x, y_delay, color=SECONDARY, lw=1.7, ls="--")
    ax.axhline(0, color=GREY, lw=0.8, ls=":")
    ax.text(-45, 3, "普通 AGC（目标 0 dBm）", ha="center", fontsize=8.2, color=PRIMARY)
    ax.text(-74, 6.8, "延迟式 AGC（阈值 -80 dBm）", ha="left", fontsize=8.2, color=SECONDARY)
    ax.annotate("线性区：VGA 到 90 dB 上限", xy=(-96, -7), xytext=(-99, 23),
                fontsize=8.0, color="#333333", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.annotate("饱和区：增益到 10 dB 下限，\n输出跟随输入", xy=(-4, 4), xytext=(-2, 22),
                fontsize=8.0, color=ORANGE, ha="right", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("压缩区：输出压平在 0 dBm（±1 dB 阴影带），\nVGA 增益从 90 dB 一路降到 10 dB", xy=(-84, -0.6), xytext=(-62, -13),
                fontsize=8.0, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("", xy=(-10, -21), xytext=(-100, -21), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax.text(-55, -22.2, "输入动态范围 90 dB（-100 ~ -10 dBm）= VGA 80 dB + 检波器下限 10 dB",
            ha="center", va="top", fontsize=8.4, color=PRIMARY)
    ax.set_xlim(-100, 0)
    ax.set_ylim(-29, 28)
    ax.set_xlabel("输入功率 (dBm)")
    ax.set_ylabel("输出功率 (dBm)")
    ax.grid(True, ls="--")
    ax.set_title("输入-输出稳态传输曲线：线性区 → 压缩区 → 饱和区", fontsize=10)
    return save(fig, "2.16", "agc-dynamic-range", output_dir)


def _agc_stability(output_dir: Path | None) -> Path:
    """5.3 稳定性：环路增益 40 dB 时 PM 约 53°；增益提到 60 dB 时 PM 只剩约 18°。"""
    fig, (axm, axp) = panel_grid(2, ncols=1, width=6.6, height=2.7, height_ratios=[1.0, 1.0])
    f = np.logspace(0, 6, 3000)
    f1, f2 = 10.0, 1000.0

    def loop(a0):
        return a0 / ((1 + 1j * f / f1) * (1 + 1j * f / f2))

    l1, l2 = loop(100.0), loop(1000.0)
    mag1 = 20 * np.log10(np.abs(l1))
    ph1 = np.degrees(np.unwrap(np.angle(l1)))
    i1 = int(np.argmin(np.abs(mag1)))
    fc1, pm1 = f[i1], 180 + ph1[i1]
    mag2 = 20 * np.log10(np.abs(l2))
    ph2 = np.degrees(np.unwrap(np.angle(l2)))
    i2 = int(np.argmin(np.abs(mag2)))
    fc2, pm2 = f[i2], 180 + ph2[i2]
    bode(axm, axp, f, mag1, ph1, events=[(f1, "主极点 10 Hz"), (fc1, "穿越 %.0f Hz" % fc1)],
         mag_lim=(-60, 98), phase_lim=(-270, 0))
    axm.semilogx(f, mag2, color=ORANGE, lw=1.4, ls="--")
    axp.semilogx(f, ph2, color=ORANGE, lw=1.4, ls="--")
    mark_margins(axm, axp, fc1, pm1)
    axp.annotate("环路增益 60 dB：\nPM 仅 %d°（< 45° 会振荡）" % round(pm2), xy=(fc2, -180 + pm2),
                 xytext=(1.3, -212), fontsize=8.2, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    handles = [Line2D([], [], color=PRIMARY, lw=1.8, label="环路增益 40 dB（PM ≈ %d°）" % round(pm1)),
               Line2D([], [], color=ORANGE, lw=1.4, ls="--", label="环路增益 60 dB（PM ≈ %d°）" % round(pm2))]
    axm.legend(handles=handles, frameon=False, fontsize=8.0, loc="lower left")
    axm.set_title("AGC 环路 Bode 图：主极点 10 Hz 远低于中频 10.7 MHz，穿越频率处相位裕度 > 45°", fontsize=9.6)
    return save(fig, "2.16", "agc-stability", output_dir)


def _superhet(output_dir: Path | None) -> Path:
    """6.1 超外差接收机中的 AGC：取样点在 IF 输出，控制点在 IF 放大器与 LNA。"""
    nodes = [
        ("ant", "天线 / RF 输入", {"shape": "parallelogram", "style": "filled", "fillcolor": "#F4F4F4", "color": GREY}),
        ("lna", "LNA 低噪声放大", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("mix", "混频器", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("lo", "本振 LO", {"shape": "plaintext", "style": ""}),
        ("ifamp", "IF 滤波 + IF 放大器\n10.7 MHz（增益受控）", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("demod", "解调 / 检波", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("out", "基带输出", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("det", "AGC 检波\n（取样点）", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("lpf", "环路滤波\n（快充慢放）", {"fillcolor": "#FFF4E0", "color": ORANGE}),
    ]
    edges = [
        ("ant", "lna"),
        ("lna", "mix"),
        ("lo", "mix"),
        ("mix", "ifamp"),
        ("ifamp", "demod"),
        ("demod", "out"),
        ("ifamp", "det", "取样：IF 输出幅度"),
        ("det", "lpf", "误差"),
        ("lpf", "ifamp", "控制 IF 增益", {"style": "dashed", "color": SECONDARY}),
        ("lpf", "lna", "延迟式：强信号才回控 LNA", {"style": "dashed", "color": SECONDARY, "constraint": "false"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"fontname": "WenQuanYi Zen Hei", "nodesep": "0.35", "ranksep": "0.5"},
        clusters=[("rf", ["lna"], "射频前端"), ("if", ["ifamp"], "中频级"), ("agc", ["det", "lpf"], "AGC 环路")],
    )
    return save_dot(src, "2.16", "agc-superhet", output_dir)


def _audio_agc(output_dir: Path | None) -> Path:
    """6.2 音频 AGC：压缩器 2:1、限幅器 ∞:1、噪声门的输入-输出传输曲线。"""
    fig, axes = panel_grid(3, width=3.4, height=3.4)
    x = np.linspace(-70, 0, 600)

    ax = axes[0]
    thr = -20.0
    y = np.where(x <= thr, x, thr + (x - thr) / 2.0)
    ax.plot(x, x, "--", color=GREY, lw=1.0)
    ax.plot(x, y, color=PRIMARY, lw=1.9)
    ax.axvline(thr, color=ORANGE, ls=":", lw=1.0)
    ax.text(thr - 2, -66, "阈值 -20 dB", ha="right", fontsize=8.0, color=ORANGE)
    ax.annotate("阈值以上斜率 1/2（2:1）", xy=(-6, -13), xytext=(-67, -8), fontsize=8.0, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_title("(a) 压缩器 2:1", fontsize=9.8)

    ax = axes[1]
    thr = -10.0
    y = np.where(x <= thr, x, thr)
    ax.plot(x, x, "--", color=GREY, lw=1.0)
    ax.plot(x, y, color=SECONDARY, lw=1.9)
    ax.axvline(thr, color=ORANGE, ls=":", lw=1.0)
    ax.text(thr - 2, -66, "阈值 -10 dB", ha="right", fontsize=8.0, color=ORANGE)
    ax.annotate("斜率 0（∞:1）：输出封顶", xy=(-20, -10), xytext=(-67, -4), fontsize=8.0, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_title("(b) 限幅器 ∞:1", fontsize=9.8)

    ax = axes[2]
    thr = -50.0
    y = np.where(x >= thr, x, np.maximum(x - 25, -72))
    ax.plot(x, x, "--", color=GREY, lw=1.0)
    ax.plot(x, y, color=ORANGE, lw=1.9)
    ax.axvline(thr, color=ORANGE, ls=":", lw=1.0)
    ax.text(thr - 2, 0, "阈值 -50 dB", ha="right", va="top", fontsize=8.0, color=ORANGE)
    ax.annotate("低于阈值：衰减 25 dB\n（近似静音）", xy=(-60, -72), xytext=(-67, -40), fontsize=8.0, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_title("(c) 噪声门", fontsize=9.8)

    for ax in axes:
        ax.set_xlim(-70, 0)
        ax.set_ylim(-75, 4)
        ax.set_xlabel("输入电平 (dB)")
        ax.set_ylabel("输出电平 (dB)")
        ax.grid(True, ls="--")
    return save(fig, "2.16", "agc-audio-curves", output_dir)


def _agc_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：输入 -80→-20 dBm，输出冲到 +60 dBm，V_c 抬 1.5 V，增益 80→20 dB，1 ms 压回 0 dBm。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)

    def pin(t):
        return np.where(t < 0.5, -80.0, -20.0)

    def vc(t):
        return 1.5 * np.clip((t - 0.5) / 1.0, 0.0, 1.0)

    def gain(t):
        return 80.0 - 60.0 * np.clip((t - 0.5) / 1.0, 0.0, 1.0)

    def pout(t):
        return pin(t) + gain(t)

    rows = [
        {"name": "输入功率", "kind": "analog", "fn": pin, "ylim": (-85, -15), "color": GREY},
        {"name": "控制电压 $V_c$", "kind": "analog", "fn": vc, "ylim": (-0.1, 1.7), "color": ORANGE},
        {"name": "VGA 增益", "kind": "analog", "fn": gain, "ylim": (15, 85), "color": PRIMARY},
        {"name": "输出功率", "kind": "analog", "fn": pout, "ylim": (-5, 65), "color": SECONDARY,
         "xlabel": "时间 (ms)"},
    ]
    timing(ax, rows, t_max=3.0, marks=[(0.5, "输入跳变 +60 dB"), (1.5, "1 ms 后回到 0 dBm")], lane_h=1.05)
    ax.set_title("走一遍：-80 $\\to$ -20 dBm，输出冲高 +60 dBm 后在 1 ms 内被拉回", fontsize=9.8)
    return save(fig, "2.16", "agc-walkthrough", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "2.16", "agc-loop", output_dir),
        _response(output_dir),
        _agc_goal(output_dir),
        _agc_metrics(output_dir),
        _agc_error(output_dir),
        _ota_gain(output_dir),
        _pga_vs_vga(output_dir),
        _log_curve(output_dir),
        _log_advantage(output_dir),
        _log_rssi(output_dir),
        _agc_timing(output_dir),
        _agc_dynamic_range(output_dir),
        _agc_stability(output_dir),
        _superhet(output_dir),
        _audio_agc(output_dir),
        _agc_walkthrough(output_dir),
    ]
