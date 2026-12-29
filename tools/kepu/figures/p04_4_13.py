"""4.13 功耗分析：功耗组成与电压缩放。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.13"]

DYN = OKABE_ITO["sky_blue"]
SHORT = OKABE_ITO["orange"]
STATIC = OKABE_ITO["reddish_purple"]


def _breakdown(ax):
    labels = ["高性能\n1.2 V, 1 GHz", "低功耗\n0.9 V, 0.6 GHz"]
    dyn = [65.3, 65.3 * (0.9 / 1.2) ** 2 * 0.6]
    short = [6.8, 6.8 * (0.9 / 1.2) ** 2 * 0.6]
    static = [13.2, 13.2 * (0.9 / 1.2)]

    y = np.arange(len(labels))
    left = np.zeros(len(labels))
    for values, color, name in ((dyn, DYN, "动态"), (short, SHORT, "短路"), (static, STATIC, "静态")):
        ax.barh(y, values, left=left, color=color, edgecolor="white", height=0.45, label=name)
        left = left + np.array(values)

    for yi, total in zip(y, left):
        ax.text(total + 1.5, yi, f"合计 {total:.1f} mW", va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("功耗 (mW)")
    ax.set_xlim(0, 100)
    ax.set_title("功耗组成：按 $V^2f$ 缩放后的两档工作点", fontsize=11)
    ax.legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)
    ax.grid(True, axis="x", linestyle="--")


def _scaling(ax):
    x = np.linspace(0.5, 1.05, 400)
    ax.plot(x, x**2, color=DYN, label="动态，定频 $\\propto V^2$")
    ax.plot(x, x**3, color=PRIMARY, label="动态，频率随电压 $\\propto V^3$")
    ax.plot(x, x, color=STATIC, linestyle="--", label="漏电，近似 $\\propto V$")

    x0 = 0.75
    ax.axvline(x0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    for yv, color in ((x0**2, DYN), (x0**3, PRIMARY), (x0, STATIC)):
        ax.plot([x0], [yv], "o", color=color, markersize=4)
    ax.text(x0 + 0.01, 1.02, "0.9 V / 1.2 V", fontsize=8, color="#555555", va="top")

    ax.set_xlabel("归一化电源电压 $V_{DD}/V_{DD0}$")
    ax.set_ylabel("归一化功耗")
    ax.set_xlim(0.5, 1.05)
    ax.set_ylim(0, 1.1)
    ax.set_title("电压缩放：动态按平方/立方降，漏电近似线性", fontsize=11)
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper left", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.13）：公式配图与算例图
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    circuit,
    dot_graph,
    flow_nodes,
    panel_grid,
    point,
    save,
    timing,
)


def _log_ticks(ax, which="y"):
    """对数坐标刻度改用 mathtext，避免默认 \\mathdefault 缺 U+2212 字形。"""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    axis = ax.yaxis if which == "y" else ax.xaxis
    axis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % round(np.log10(v))))
    axis.set_minor_formatter(NullFormatter())


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, color="#222222"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       fc=fc, ec=ec, lw=1.2)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color)


def _arr(ax, p0, p1, text=None, color="#444444", lw=1.2, ls="-", rad=0.0, fs=8.5, off=(0, 0.14)):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw, ls=ls,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1)
    )
    if text:
        ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text,
                ha="center", va="center", fontsize=fs, color=color)


def _inverter(d, vdd=True, cap=True):
    """CMOS 反相器 + 负载电容（schemdraw 元件，引脚在左、栅在右）。"""
    import schemdraw.elements as elm

    d += elm.PFet().at((0, 3.0)).right()
    d += elm.NFet().at((0, 1.5)).right()
    if vdd:
        d += elm.Line().at((0, 3.0)).up().length(0.4)
        d += elm.Line().at((0, 3.4)).left().length(1.0)
        d += elm.Label().at((-1.25, 3.4)).label("$V_{DD}$", fontsize=10)
    d += elm.Ground().at((0, 0))
    d += elm.Line().at((1.3667, 2.25)).down().to((1.3667, 0.75))
    d += elm.Line().at((1.3667, 1.5)).right().length(1.0)
    d += elm.Label().at((2.55, 1.5)).label("$V_{in}$", fontsize=10)
    d += elm.Dot().at((0, 1.5))
    if cap:
        d += elm.Line().at((0, 1.5)).left().length(2.0)
        d += elm.Capacitor().at((-2.0, 1.5)).down().length(1.0)
        d += elm.Ground().at((-2.0, 0.5))
        d += elm.Label().at((-2.35, 1.75)).label("$V_{out}$", fontsize=10)
        d += elm.Label().at((-2.35, 1.05)).label("$C_L$", fontsize=10)


def _dynamic_charge(output_dir: Path | None) -> Path:
    """3.1 动态功耗公式：反相器充放电回路与 VDD 电流脉冲。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.0, 1.25]})
    circuit(ax1, _inverter)
    ax1.set_xlim(-2.8, 3.1)
    ax1.set_ylim(-0.9, 4.3)
    ax1.text(1.55, 2.4, "PMOS", fontsize=8.5)
    ax1.text(1.55, 0.6, "NMOS", fontsize=8.5)
    _arr(ax1, (-0.55, 3.25), (-0.55, 1.72), color=ORANGE)
    ax1.text(-1.15, 2.5, "充电", fontsize=8.5, color=ORANGE, ha="center")
    ax1.text(-1.1, -0.55, "放电走 NMOS", fontsize=8, color=SKY, ha="center")
    ax1.set_title("翻转一次：$V_{DD}\\to C_L$ 充电，再 $C_L\\to$ GND 放电", fontsize=9.5)

    t = np.linspace(0, 4, 1200)
    vin = 0.5 * (np.tanh((t - 1) / 0.03) - np.tanh((t - 3) / 0.03))
    vout = 1 - vin
    i_vdd = np.exp(-((t - 1) / 0.13) ** 2)
    ax2.plot(t, vin + 2.0, color=PRIMARY, lw=1.8)
    ax2.plot(t, vout + 1.0, color=SECONDARY, lw=1.8)
    ax2.plot(t, 0.75 * i_vdd, color=ORANGE, lw=1.8)
    ax2.fill_between(t, 0, 0.75 * i_vdd, color=ORANGE, alpha=0.18, lw=0)
    for y, name in ((2.6, "$V_{in}$"), (1.6, "$V_{out}$"), (0.45, "$I_{VDD}$")):
        ax2.text(-0.03, y, name, ha="right", va="center", fontsize=9,
                 transform=ax2.get_yaxis_transform())
    point(ax2, 1.0, 0.65, "搬运电荷 $Q=C_L V_{DD}$", dx=18, dy=-8, color=ORANGE, fontsize=8.5)
    ax2.text(3.0, 0.55, "放电经 NMOS\n不取自 $V_{DD}$", ha="center", fontsize=8.5, color=SKY)
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-0.15, 3.05)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（归一化）")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("每个上升沿从电源取走一份电荷", fontsize=9.5)
    return save(fig, "4.13", "pwr-dynamic-charge", output_dir)


def _activity(output_dir: Path | None) -> Path:
    """3.2 活动因子：三类信号的翻转频率与功耗成正比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.35, 1.0]})
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1},
        {"name": "数据", "kind": "bits", "t0": 0, "dt": 1, "seq": "01101001"},
        {"name": "静态逻辑", "kind": "bits", "t0": 0, "dt": 1, "seq": "00001000",
         "xlabel": "时钟周期"},
    ]
    timing(ax1, rows, t_max=8)
    ax1.set_title("每周期翻转越勤，活动因子越大", fontsize=9.5)

    names = ["时钟\n$\\alpha=1.0$", "数据总线\n$\\alpha\\approx0.5$", "静态逻辑\n$\\alpha\\approx0.15$"]
    alphas = [1.0, 0.5, 0.15]
    vals = [0.5 * a * 50e-12 * 0.9**2 * 1e9 * 1e3 for a in alphas]
    ax2.bar(range(3), vals, color=[PRIMARY, SKY, GREEN], width=0.6)
    for i, v in enumerate(vals):
        ax2.text(i, v + 0.5, f"{v:.1f} mW", ha="center", fontsize=8.5)
    ax2.set_xticks(range(3), names, fontsize=8)
    ax2.set_ylim(0, 24)
    ax2.set_ylabel("动态功耗 (mW)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("同 $C_L$=50 pF、0.9 V、1 GHz 下与 $\\alpha$ 成正比", fontsize=9)
    return save(fig, "4.13", "pwr-activity-factor", output_dir)


def _cap_symbol(ax, x, y, label, color, top=2.4):
    ax.plot([x, x], [y + 0.35, top], color=color, lw=1.4)
    ax.plot([x - 0.28, x + 0.28], [y + 0.35, y + 0.35], color=color, lw=2.2)
    ax.plot([x - 0.28, x + 0.28], [y + 0.17, y + 0.17], color=color, lw=2.2)
    ax.plot([x, x], [y - 0.2, y + 0.17], color=color, lw=1.4)
    ax.text(x, y - 0.42, label, ha="center", va="top", fontsize=8.5, color=color)


def _load_cap(output_dir: Path | None) -> Path:
    """3.3 负载电容：四个来源与合计 50 pF 的示例拆分。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.3,
                                 gridspec_kw={"width_ratios": [1.3, 1.0]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 4.2)
    ax1.axis("off")
    _box(ax1, 0.2, 2.0, 1.5, 0.8, "驱动门", fc="#EAF2F8", fs=9)
    ax1.plot([1.7, 8.9], [2.4, 2.4], color="#333333", lw=1.6)
    for x, name, c in ((2.7, "$C_{diff}$\n源漏扩散", PRIMARY), (4.4, "$C_{wire}$\n互连线",
                                                              SKY), (6.1, "$C_{gate}$\n扇出栅极", GREEN),
                       (7.8, "$C_{fanout}$\n扇出负载", ORANGE)):
        ax1.plot([x], [2.4], "o", color="#333333", ms=3)
        _cap_symbol(ax1, x, 1.25, name, c)
    ax1.text(9.0, 2.75, "输出节点", fontsize=8.5, ha="right", color="#333333")
    ax1.set_title("负载电容 = 四部分之和", fontsize=9.5)

    parts = ["$C_{wire}$ 连线", "$C_{gate}$ 扇出栅", "$C_{fanout}$ 扇出负载", "$C_{diff}$ 扩散"]
    vals = [18, 12, 12, 8]
    colors = [SKY, GREEN, ORANGE, PRIMARY]
    left = 0
    for name, v, c in zip(parts, vals, colors):
        ax2.barh([0], [v], left=[left], color=c, height=0.45)
        ax2.text(left + v / 2, 0, f"{v}", ha="center", va="center", fontsize=8.5,
                 color="white" if c != SKY else "#222222")
        left += v
    ax2.text(left + 0.6, 0, "= 50 pF", va="center", fontsize=9)
    ax2.set_xlim(0, 58)
    ax2.set_ylim(-1.1, 1.2)
    ax2.set_yticks([])
    ax2.set_xlabel("电容 (pF)")
    handles = [plt_patch(c, name) for c, name in zip(colors, parts)]
    ax2.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=7.5)
    ax2.set_title("示例拆分（与算例 $C_L$=50 pF 一致）", fontsize=9)
    return save(fig, "4.13", "pwr-load-cap", output_dir)


def plt_patch(color, label):
    from matplotlib.patches import Patch

    return Patch(facecolor=color, label=label)


def _v2_scaling(output_dir: Path | None) -> Path:
    """3.4 动态功耗与电压平方：用算例参数画 P-V 曲线。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    v = np.linspace(0.5, 1.3, 300)
    p = 0.5 * 0.15 * 50e-12 * v**2 * 1e9 * 1e3
    ax.plot(v, p, color=PRIMARY, lw=2.0, label="$P_{dynamic}=3.75\\,V_{DD}^2$ mW")
    for vv, txt, dx, dy, c in (
        (0.6, "0.6 V：1.35 mW", 8, 14, GREEN),
        (0.9, "0.9 V：3.0 mW", -10, 18, SECONDARY),
        (1.2, "1.2 V：5.4 mW", -70, 8, ORANGE),
    ):
        pp = 0.5 * 0.15 * 50e-12 * vv**2 * 1e9 * 1e3
        ax.plot([vv], [pp], "o", color=c, ms=5)
        ax.annotate(txt, xy=(vv, pp), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color=c,
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.8))
    ax.set_xlim(0.5, 1.3)
    ax.set_ylim(0, 6.5)
    ax.set_xlabel("电源电压 $V_{DD}$ (V)")
    ax.set_ylabel("动态功耗 (mW)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("电压平方项：0.9 V 升到 1.2 V，功耗变 $1.2^2/0.9^2\\approx1.78$ 倍", fontsize=9.5)
    return save(fig, "4.13", "pwr-v2-scaling", output_dir)


def _dynamic_example(output_dir: Path | None) -> Path:
    """算一遍：模块动态功耗 40.5 mW -> 3.0 mW，升压到 1.2 V -> 5.4 mW。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.0, 1.2]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    _box(ax1, 0.3, 4.7, 6.2, 1.3,
         "$C_L V_{DD}^2 f = 50\\,\\mathrm{pF}\\times0.9^2\\times1\\,\\mathrm{GHz}$\n$=40.5$ mW",
         fc="#EAF2F8", fs=8)
    _box(ax1, 0.3, 2.85, 6.2, 1.1, "$\\times\\frac{1}{2}$（只算充电半程）\n$=20.25$ mW",
         fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax1, 0.3, 1.0, 6.2, 1.1, "$\\times\\alpha=0.15$\n$\\approx 3.0$ mW", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _arr(ax1, (3.4, 4.65), (3.4, 4.0), color="#444444")
    _arr(ax1, (3.4, 2.8), (3.4, 2.15), color="#444444")
    ax1.text(0.3, 0.35, "若升到 1.2 V：$3.0\\times(1.2/0.9)^2\\approx5.4$ mW", fontsize=8.5, color=SECONDARY)
    ax1.set_title("算一遍：三个因子依次相乘", fontsize=9.5)

    labels = ["$C_L V_{DD}^2 f$", "$\\times\\frac{1}{2}$", "$\\times\\alpha=0.15$", "升压 1.2 V 同 $\\alpha$"]
    vals = [40.5, 20.25, 3.04, 5.4]
    colors = [PRIMARY, ORANGE, GREEN, SECONDARY]
    y = np.arange(len(vals))[::-1]
    ax2.barh(y, vals, color=colors, height=0.55)
    for yy, v in zip(y, vals):
        ax2.text(v + 0.8, yy, f"{v:.1f} mW", va="center", fontsize=8.5)
    ax2.set_yticks(y, labels, fontsize=8.5)
    ax2.set_xlim(0, 48)
    ax2.set_xlabel("动态功耗 (mW)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("结果量级检查", fontsize=9.5)
    return save(fig, "4.13", "pwr-dynamic-example", output_dir)


def _short_circuit(output_dir: Path | None) -> Path:
    """4.1 短路功耗：两管同开与输入边沿慢时的电流尖峰。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.0, 1.3]})
    circuit(ax1, _inverter)
    ax1.set_xlim(-2.8, 3.1)
    ax1.set_ylim(-0.9, 4.3)
    ax1.text(-0.45, 2.65, "PMOS", fontsize=8.5, ha="right")
    ax1.text(-0.45, 0.85, "NMOS", fontsize=8.5, ha="right")
    _arr(ax1, (0.35, 3.25), (0.35, 1.75), color=SECONDARY, lw=1.8)
    _arr(ax1, (0.35, 1.4), (0.35, 0.15), color=SECONDARY, lw=1.8)
    ax1.text(0.95, 0.35, "$I_{short}$", fontsize=9, color=SECONDARY)
    ax1.text(-1.0, 1.85, "两管同开", fontsize=8.5, color=SECONDARY, ha="center")
    ax1.set_title("输入处于中间电平：PMOS 与 NMOS 同时导通", fontsize=9)

    t = np.linspace(0, 4, 1200)
    vin_s = 0.5 * (1 + np.tanh((t - 1.6) / 0.38))
    vin_f = 0.5 * (1 + np.tanh((t - 1.6) / 0.08))
    vout_s = 1 - vin_s
    i_s = np.exp(-((vin_s - 0.5) / 0.17) ** 2)
    i_f = np.exp(-((vin_f - 0.5) / 0.17) ** 2)
    ax2.plot(t, vin_s + 2.0, color=PRIMARY, lw=1.7)
    ax2.plot(t, vout_s + 1.0, color=SECONDARY, lw=1.7)
    ax2.plot(t, 0.8 * i_s, color=ORANGE, lw=1.8, label="慢边沿 $I_{short}$")
    ax2.plot(t, 0.8 * i_f, color=GREEN, lw=1.5, ls="--", label="快边沿 $I_{short}$")
    for y, name in ((2.6, "$V_{in}$"), (1.6, "$V_{out}$"), (0.45, "$I_{short}$")):
        ax2.text(-0.03, y, name, ha="right", va="center", fontsize=9,
                 transform=ax2.get_yaxis_transform())
    lo = t[np.argmax(vin_s > 0.2)]
    hi = t[np.argmax(vin_s > 0.8)]
    ax2.axvspan(lo, hi, color=ORANGE, alpha=0.15)
    ax2.text((lo + hi) / 2, -0.28, "$t_{short}$：边沿越慢越宽", ha="center", fontsize=8.5, color=ORANGE)
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-0.45, 3.05)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（归一化）")
    ax2.grid(True, axis="x", ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("输入边沿慢：同开窗口宽、电流尖峰大", fontsize=9)
    return save(fig, "4.13", "pwr-short-circuit", output_dir)


def _short_factors(output_dir: Path | None) -> Path:
    """4.2 影响短路功耗的因素：输入边沿与输出负载。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3)
    slew = np.linspace(0, 500, 300)
    s = slew / 100.0
    share = 28 * s / (1 + s)
    ax1.plot(slew, share, color=PRIMARY, lw=1.9)
    ax1.axhspan(10, 20, color=ORANGE, alpha=0.14)
    ax1.text(360, 15, "典型 10%~20%", fontsize=8.5, color=ORANGE)
    for xv in (50, 100, 200, 400):
        yv = 28 * (xv / 100) / (1 + xv / 100)
        ax1.plot([xv], [yv], "o", color=PRIMARY, ms=4)
        ax1.annotate(f"{yv:.0f}%", xy=(xv, yv), xytext=(0, 7), textcoords="offset points",
                     ha="center", fontsize=8)
    ax1.set_xlim(0, 500)
    ax1.set_ylim(0, 30)
    ax1.set_xlabel("输入上升/下降时间 (ps)")
    ax1.set_ylabel("短路功耗占动态功耗 (%)")
    ax1.grid(True, ls="--")
    ax1.set_title("输入边沿越慢，短路占比越高", fontsize=9.5)

    cl = np.linspace(0.5, 3.0, 200)
    ps = 1 + 0.55 * (cl - 0.5)
    ax2.plot(cl, ps, color=SECONDARY, lw=1.9)
    ax2.fill_between(cl, 1, ps, color=SECONDARY, alpha=0.1)
    point(ax2, 2.0, 1 + 0.55 * 1.5, "输出翻转变慢\n同开时间变长", dx=-92, dy=6, color=SECONDARY, fontsize=8.5)
    ax2.text(0.65, 2.25, "晶体管尺寸变大：\n峰值电流与同开时间都增大", fontsize=8, color="#555555")
    ax2.set_xlim(0.5, 3.0)
    ax2.set_ylim(0.8, 2.6)
    ax2.set_xlabel("输出负载电容（相对基准）")
    ax2.set_ylabel("短路功耗（归一化）")
    ax2.grid(True, ls="--")
    ax2.set_title("负载电容与晶体管尺寸的影响", fontsize=9.5)
    return save(fig, "4.13", "pwr-short-factors", output_dir)


def _leakage_paths(output_dir: Path | None) -> Path:
    """5.1 静态功耗来源：MOSFET 剖面上的四条漏电通路与典型占比。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4,
                                 gridspec_kw={"width_ratios": [1.3, 1.0]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 4.8)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.4, 0.3), 9.2, 2.7, fc="#EEEEEE", ec="#777777", lw=1.0))
    ax1.add_patch(Rectangle((1.4, 1.8), 1.8, 1.1, fc="#BFD9F2", ec=PRIMARY, lw=1.0))
    ax1.add_patch(Rectangle((6.8, 1.8), 1.8, 1.1, fc="#BFD9F2", ec=PRIMARY, lw=1.0))
    ax1.add_patch(Rectangle((3.2, 2.9), 3.6, 0.25, fc="#FFF2B2", ec=ORANGE, lw=1.0))
    ax1.add_patch(Rectangle((3.4, 3.15), 3.2, 0.75, fc="#D9D9D9", ec="#555555", lw=1.0))
    ax1.text(1.1, 0.65, "P 衬底", fontsize=8.5, color="#555555")
    ax1.text(2.3, 2.35, "n+ 源", ha="center", va="center", fontsize=8)
    ax1.text(7.7, 2.35, "n+ 漏", ha="center", va="center", fontsize=8)
    ax1.text(5.0, 3.52, "栅 G", ha="center", va="center", fontsize=8.5)
    ax1.text(2.3, 3.12, "S", ha="center", fontsize=9)
    ax1.text(7.7, 3.12, "D", ha="center", fontsize=9)
    arrow(ax1, (3.35, 2.68), (6.65, 2.68), color=ORANGE, lw=1.6)
    ax1.text(5.0, 2.38, "$I_{sub}$ 亚阈值", ha="center", fontsize=8.5, color=ORANGE)
    arrow(ax1, (4.2, 3.85), (4.2, 2.7), color=PURPLE, lw=1.6)
    ax1.text(4.2, 4.35, "$I_{gate}$ 栅隧穿", ha="center", fontsize=8.5, color=PURPLE)
    arrow(ax1, (7.7, 1.72), (7.7, 0.72), color=SECONDARY, lw=1.6)
    ax1.text(8.15, 1.15, "$I_{junc}$ 结漏", ha="left", fontsize=8.5, color=SECONDARY)
    arrow(ax1, (6.65, 2.8), (6.9, 2.05), color=GREEN, lw=1.6)
    ax1.text(5.95, 1.45, "$I_{gidl}$", ha="center", fontsize=8.5, color=GREEN)
    ax1.set_title("四条漏电通路：亚阈值、栅隧穿、结漏、GIDL", fontsize=9.5)

    names = ["亚阈值 $I_{sub}$", "栅隧穿 $I_{gate}$", "结漏 $I_{junc}$", "GIDL/BTBT"]
    vals = [55, 15, 15, 15]
    colors = [ORANGE, PURPLE, SECONDARY, GREEN]
    y = np.arange(len(vals))[::-1]
    ax2.barh(y, vals, color=colors, height=0.55)
    for yy, v in zip(y, vals):
        ax2.text(v + 1.2, yy, f"{v}%", va="center", fontsize=8.5)
    ax2.set_yticks(y, names, fontsize=8.5)
    ax2.set_xlim(0, 68)
    ax2.set_xlabel("占静态漏电比例 (%)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("典型占比（示意，随工艺节点变化）", fontsize=9.5)
    return save(fig, "4.13", "pwr-leakage-paths", output_dir)


def _subthreshold(output_dir: Path | None) -> Path:
    """5.2 亚阈值漏电流：半对数 I-V 曲线与阈值电压的影响。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    v = np.linspace(0, 1.0, 600)
    vth, ss = 0.35, 0.09
    log_i = np.where(v <= vth, -9 + v / ss, -9 + vth / ss + (v - vth) / 0.10)
    ax1.semilogy(v, 10**log_i, color=PRIMARY, lw=1.9)
    ax1.axvline(vth, color=GREY, ls="--", lw=1.0)
    ax1.text(vth + 0.02, 3e-9, "$V_{TH}$", fontsize=9, color="#555555")
    ax1.plot([0.10, 0.10], [1.3e-8, 1.3e-7], ls=":", color=ORANGE, lw=1.0)
    ax1.annotate("", xy=(0.19, 1.3e-7), xytext=(0.10, 1.3e-7),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.annotate("SS=90 mV/dec\n降 10 倍", xy=(0.145, 1.3e-7), xytext=(0.02, 4e-6),
                 fontsize=8, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    point(ax1, 0.0, 1e-9, "$I_{off}$ 关断漏电", dx=26, dy=6, color=SECONDARY, fontsize=8.5)
    ax1.set_xlim(0, 1.0)
    ax1.set_ylim(1e-10, 1e-2)
    _log_ticks(ax1)
    ax1.set_xlabel("栅源电压 $V_{GS}$ (V)")
    ax1.set_ylabel("$I_D$（相对单位，对数）")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("亚阈值区：$\\log I_D$ 随 $V_{GS}$ 线性", fontsize=9.5)

    vth2 = np.linspace(0.2, 0.5, 200)
    irel = 10 ** (-(vth2 - 0.2) / 0.09)
    ax2.semilogy(vth2, irel, color=SECONDARY, lw=1.9)
    ax2.plot([0.3, 0.4], [10 ** (-1 / 0.9), 10 ** (-2 / 0.9)], "o", color=SECONDARY, ms=4)
    ax2.annotate("$V_{TH}$ 升 100 mV\n漏电降约 10 倍", xy=(0.4, 10 ** (-2 / 0.9)),
                 xytext=(0.22, 0.012), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax2.text(0.45, 0.35, "HVT 方向", fontsize=8.5, color=GREEN, ha="center")
    ax2.annotate("", xy=(0.49, 0.5), xytext=(0.42, 0.5),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax2.set_xlim(0.2, 0.5)
    ax2.set_ylim(1e-4, 3)
    _log_ticks(ax2)
    ax2.set_xlabel("阈值电压 $V_{TH}$ (V)")
    ax2.set_ylabel("亚阈值漏电（相对值，对数）")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("阈值电压越高，亚阈值漏电指数下降", fontsize=9.5)
    return save(fig, "4.13", "pwr-subthreshold", output_dir)


def _gate_leakage(output_dir: Path | None) -> Path:
    """5.3 栅极漏电流：栅氧厚度指数关系与 WKB 势垒示意。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    tox = np.linspace(1.0, 3.0, 300)
    k = np.log(10) / 0.25
    ax1.semilogy(tox, np.exp(-k * (tox - 1.0)), color=PURPLE, lw=1.9)
    ax1.plot([1.2], [np.exp(-k * 0.2)], "o", color=ORANGE, ms=5)
    ax1.annotate("1.2 nm：薄栅氧\n隧穿漏电大", xy=(1.2, np.exp(-k * 0.2)), xytext=(1.3, 0.35),
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax1.plot([2.5], [np.exp(-k * 1.5)], "o", color=GREEN, ms=5)
    ax1.annotate("2.5 nm：降约 6 个数量级", xy=(2.5, np.exp(-k * 1.5)), xytext=(1.45, 1e-6),
                 fontsize=8.5, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))
    ax1.text(1.05, 3e-4, "HKMG：物理层更厚 + 高 k\n等效 $t_{ox}$ 不变、隧穿大减", fontsize=8, color="#555555")
    ax1.set_xlim(1.0, 3.0)
    ax1.set_ylim(1e-7, 1.5)
    _log_ticks(ax1)
    ax1.set_xlabel("栅氧厚度 $t_{ox}$ (nm)")
    ax1.set_ylabel("栅极漏电相对值（对数）")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("每增厚 0.25 nm，漏电降约 10 倍", fontsize=9.5)

    ax2.set_xlim(0, 4.6)
    ax2.set_ylim(0.2, 3.3)
    ax2.axis("off")
    ax2.add_patch(Rectangle((1.0, 0.7), 1.4, 1.9, fc="#FFF2B2", ec=ORANGE, lw=1.1))
    ax2.plot([0.1, 1.0], [1.45, 1.45], color=PRIMARY, lw=1.8)
    ax2.plot([2.4, 4.1], [1.45, 1.45], color=PRIMARY, lw=1.8)
    ax2.text(0.5, 1.65, "栅极电子", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(3.25, 1.65, "沟道", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(1.7, 2.2, "势垒 $\\phi$", ha="center", fontsize=8.5, color=ORANGE)
    ax2.annotate("", xy=(1.0, 2.85), xytext=(2.4, 2.85),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax2.text(1.7, 2.98, "$t_{ox}$", ha="center", fontsize=9)
    ax2.annotate("", xy=(2.95, 1.45), xytext=(0.75, 1.45),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5, ls="--"))
    ax2.text(2.15, 0.42, "隧穿概率随 $t_{ox}$ 指数下降", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.set_title("WKB 隧穿：电子穿过栅氧势垒", fontsize=9.5)
    return save(fig, "4.13", "pwr-gate-leakage", output_dir)


def _junction_leakage(output_dir: Path | None) -> Path:
    """5.4 PN 结漏电流：正向指数、反向饱和，以及温度对反向漏电的影响。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    v = np.linspace(-2.0, 0.55, 600)
    vt = 0.026
    i25 = 1e-9 * (np.exp(v / vt) - 1) + 2e-9
    ratio = np.exp(-1.12 / 8.617e-5 * (1 / 358.0 - 1 / 300.0))
    i85 = 1e-9 * ratio * (np.exp(v / (vt * 358 / 300)) - 1) + 2e-9 * ratio
    ax1.semilogy(v, np.abs(i25), color=PRIMARY, lw=1.8, label="25 °C")
    ax1.semilogy(v, np.abs(i85), color=SECONDARY, lw=1.8, label="85 °C")
    ax1.axvspan(-2.0, 0, color=SKY, alpha=0.12)
    ax1.text(-1.0, 2e1, "反向偏置\n$I\\approx I_S+I_{gen}$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(0.42, 3e-10, "正向：\n指数上升", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(-2.0, 0.55)
    ax1.set_ylim(1e-10, 1e3)
    _log_ticks(ax1)
    ax1.set_xlabel("结电压 V (V)")
    ax1.set_ylabel("$|I|$（对数刻度）")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("PN 结 I-V：正向指数、反向饱和", fontsize=9.5)

    tc = np.linspace(25, 125, 300)
    t = tc + 273.15
    rel = np.exp(-1.12 / 8.617e-5 * (1 / t - 1 / 298.15))
    ax2.semilogy(tc, rel, color=SECONDARY, lw=1.9)
    for tt, off in ((85, -70), (125, -110)):
        rr = np.exp(-1.12 / 8.617e-5 * (1 / (tt + 273.15) - 1 / 298.15))
        ax2.plot([tt], [rr], "o", color=SECONDARY, ms=4)
        ax2.annotate(f"{tt} °C：约 {rr:,.0f} 倍", xy=(tt, rr), xytext=(off, 8),
                     textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(25, 125)
    ax2.set_ylim(1, 2e5)
    _log_ticks(ax2)
    ax2.set_xlabel("温度 (°C)")
    ax2.set_ylabel("反向漏电相对 25 °C 的倍数")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("$I_S\\propto n_i^2$：温度升高，反向漏电陡升", fontsize=9.5)
    return save(fig, "4.13", "pwr-junction-leakage", output_dir)


def _btbt_gidl(output_dir: Path | None) -> Path:
    """5.5 其他漏电流：BTBT 与 GIDL 的能带示意。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)
    x = np.linspace(0, 6, 400)

    for ax, bend_fn, title in (
        (ax1, 1 / (1 + np.exp(-(x - 3.0) / 0.28)), "BTBT：源漏-衬底结高场下带间隧穿"),
        (ax2, 1 / (1 + np.exp(-(x - 4.2) / 0.22)), "GIDL：栅漏重叠区高场带间隧穿"),
    ):
        bend = bend_fn
        ec = 3.0 + 1.8 * bend
        ev = ec - 1.0
        ax.fill_between(x, ev, ec, color=SKY, alpha=0.18, lw=0)
        ax.plot(x, ec, color=PRIMARY, lw=1.8)
        ax.plot(x, ev, color=SECONDARY, lw=1.8)
        ax.text(0.25, 3.35, "$E_c$", fontsize=9, color=PRIMARY)
        ax.text(0.25, 2.05, "$E_v$", fontsize=9, color=SECONDARY)
        ax.set_xlim(0, 6)
        ax.set_ylim(1.2, 5.4)
        ax.axis("off")
        ax.set_title(title, fontsize=9)

    arrow(ax1, (3.55, 3.62), (2.45, 3.2), color=GREEN, lw=1.6)
    ax1.text(1.6, 4.55, "电子：价带 $\\to$ 导带", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(1.0, 2.6, "n+ 区", fontsize=8.5, color="#555555")
    ax1.text(4.9, 4.35, "衬底（高场弯曲）", fontsize=8, color="#555555", ha="center")

    ax2.add_patch(Rectangle((0.3, 4.75), 3.6, 0.5, fc="#D9D9D9", ec="#555555", lw=1.0))
    ax2.text(2.1, 5.0, "栅极", ha="center", va="center", fontsize=8.5)
    ax2.add_patch(Rectangle((0.3, 4.55), 3.6, 0.2, fc="#FFF2B2", ec=ORANGE, lw=0.9))
    ax2.text(5.0, 2.0, "漏 n+", fontsize=8.5, color="#555555")
    arrow(ax2, (4.45, 3.25), (3.75, 2.95), color=GREEN, lw=1.6)
    ax2.text(2.9, 2.55, "GIDL 隧穿", ha="center", fontsize=8.5, color=GREEN)
    return save(fig, "4.13", "pwr-btbt-gidl", output_dir)


def _arrhenius(output_dir: Path | None) -> Path:
    """6.1 温度对漏电流的影响：Arrhenius 指数曲线与典型温度点倍数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.25, 1.0]})
    tc = np.linspace(25, 125, 300)
    t = tc + 273.15
    t0, kb = 298.15, 8.617e-5
    for ea, c, ls in ((0.5, SECONDARY, "-"), (0.9, PURPLE, "--")):
        ratio = np.exp(-ea / kb * (1 / t - 1 / t0))
        ax1.semilogy(tc, ratio, color=c, lw=1.9, ls=ls, label=f"$E_a$={ea} eV")
    for tt, txt, ha, dx in ((25, "1×", "left", 8), (85, "约 26×", "right", -8), (125, "约 133×", "right", -8)):
        rr = np.exp(-0.5 / kb * (1 / (tt + 273.15) - 1 / t0))
        ax1.plot([tt], [rr], "o", color=SECONDARY, ms=4)
        ax1.annotate(txt, xy=(tt, rr), xytext=(dx, 10), textcoords="offset points",
                     ha=ha, fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(25, 125)
    ax1.set_ylim(1, 2e5)
    _log_ticks(ax1)
    ax1.set_xlabel("温度 (°C)")
    ax1.set_ylabel("漏电相对 25 °C 的倍数（对数）")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax1.set_title("Arrhenius：漏电随温度指数上升", fontsize=9.5)

    temps = [25, 55, 85, 125]
    vals = [np.exp(-0.5 / kb * (1 / (x + 273.15) - 1 / t0)) for x in temps]
    ax2.bar(range(4), vals, color=[PRIMARY, SKY, ORANGE, SECONDARY], width=0.6)
    ax2.set_yscale("log")
    for i, v in enumerate(vals):
        ax2.text(i, v * 1.25, f"{v:.0f}×", ha="center", fontsize=8.5)
    ax2.set_xticks(range(4), [f"{x} °C" for x in temps], fontsize=8.5)
    ax2.set_ylim(0.8, 800)
    _log_ticks(ax2)
    ax2.set_ylabel("相对 25 °C 倍数（对数）")
    ax2.grid(True, which="both", axis="y", ls="--")
    ax2.set_title("$E_a$=0.5 eV 的四个温度点", fontsize=9.5)
    return save(fig, "4.13", "pwr-temp-arrhenius", output_dir)


def _temp_inversion(output_dir: Path | None) -> Path:
    """6.2 温度反转效应：不同节点下延迟随温度的变化。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    tc = np.linspace(-40, 125, 400)
    curves = [
        (1 + 0.004 * (tc - 25), PRIMARY, "180 nm：迁移率下降主导，温度越高越慢"),
        (1 + 0.001 * (tc - 25), SKY, "65 nm：两条效应接近抵消"),
        (1 + 0.0015 * (tc - 25) + 0.00006 * (tc - 25) ** 2, SECONDARY,
         "28 nm 以下：温度反转（低温反而更慢）"),
    ]
    for y, c, lab in curves:
        ax.plot(tc, y, color=c, lw=1.9, label=lab)
    ax.axvspan(-40, 15, color=ORANGE, alpha=0.10)
    ax.text(-12, 1.82, "低温区：先进节点延迟反而更大", ha="center", fontsize=8.5, color=ORANGE)
    ax.set_xlim(-40, 125)
    ax.set_ylim(0.75, 1.95)
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("归一化延迟")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("温度反转：阈值电压下降与迁移率下降互相竞争", fontsize=9.5)
    return save(fig, "4.13", "pwr-temp-inversion", output_dir)


def _dvfs_points(output_dir: Path | None) -> Path:
    """7.1 电压缩放：只降频 vs 同时降压降频。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    f = np.linspace(0.3, 1.0, 300)
    ax.plot(f, f, color=PRIMARY, lw=1.9, label="只降频（$V_{DD}$ 不变）：线性")
    ax.plot(f, f**3, color=SECONDARY, lw=1.9, label="降压+降频（$V_{DD}\\propto f$）：立方")
    ax.fill_between(f, f**3, f, color=ORANGE, alpha=0.12)
    for fv in (0.6,):
        ax.plot([fv, fv], [fv**3, fv], color=GREY, ls=":", lw=1.0)
        ax.plot([fv], [fv], "o", color=PRIMARY, ms=5)
        ax.plot([fv], [fv**3], "o", color=SECONDARY, ms=5)
        ax.annotate(f"只降频：{fv:.1f}×", xy=(fv, fv), xytext=(8, 12), textcoords="offset points",
                    fontsize=8.5, color=PRIMARY)
        ax.annotate(f"降压+降频：{fv**3:.2f}×", xy=(fv, fv**3), xytext=(16, -20),
                    textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax.text(0.77, 0.57, "阴影：降压带来的额外收益", fontsize=8.5, color=ORANGE, ha="center")
    ax.set_xlim(0.3, 1.0)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("频率 $f/f_0$")
    ax.set_ylabel("功耗 $P/P_0$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("DVFS：降压是平方收益，降频是线性收益", fontsize=9.5)
    return save(fig, "4.13", "pwr-dvfs-points", output_dir)


def _power_gating(output_dir: Path | None) -> Path:
    """7.3 电源门控：Header/Footer、隔离单元、保留寄存器与唤醒时序。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5,
                                 gridspec_kw={"width_ratios": [1.15, 1.0]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    _box(ax1, 0.4, 5.3, 9.2, 0.5, "VDD（常开电源轨）", fc="#FDE7E7", ec=SECONDARY, fs=8.5)
    _box(ax1, 2.3, 4.25, 2.6, 0.68, "Header 开关管\n休眠时关断", fc="#FFF4E0", ec=ORANGE, fs=7.8)
    _box(ax1, 0.6, 1.4, 4.2, 2.5, "", fc="#EAF2F8", ec=PRIMARY)
    ax1.text(2.7, 3.62, "可关断域（逻辑）", ha="center", fontsize=8.5)
    _box(ax1, 1.1, 1.75, 2.1, 0.7, "保留寄存器", fc="#FFFFFF", ec=PRIMARY, fs=8)
    _box(ax1, 2.3, 0.55, 2.6, 0.55, "Footer（可选）", fc="#FFF4E0", ec=ORANGE, fs=7.8)
    ax1.plot([0.4, 9.6], [0.25, 0.25], color="#333333", lw=1.4)
    ax1.text(9.55, 0.08, "GND", ha="right", fontsize=8.5)
    _box(ax1, 6.6, 1.4, 2.9, 2.5, "常开域\n控制 / 唤醒逻辑", fc="#E8F5EE", ec=GREEN, fs=8.5)
    _box(ax1, 5.2, 2.2, 1.0, 0.8, "隔离\n单元", fc="#FFF4E0", ec=ORANGE, fs=7.5)
    _arr(ax1, (3.6, 5.28), (3.6, 4.97), color="#444444")
    _arr(ax1, (3.6, 4.22), (3.6, 3.94), color="#444444")
    _arr(ax1, (3.6, 1.37), (3.6, 1.13), color="#444444")
    _arr(ax1, (3.6, 0.52), (3.6, 0.29), color="#444444")
    _arr(ax1, (4.85, 2.6), (5.18, 2.6), color="#444444")
    _arr(ax1, (6.22, 2.6), (6.57, 2.6), color="#444444")
    ax1.plot([8.05, 8.05], [3.93, 4.6], color=GREEN, lw=1.1, ls="--")
    ax1.plot([8.05, 4.95], [4.6, 4.6], color=GREEN, lw=1.1, ls="--")
    _arr(ax1, (4.95, 4.6), (4.95, 4.35), color=GREEN, ls="--")
    ax1.text(6.5, 4.78, "sleep / 唤醒控制", fontsize=7.8, color=GREEN, ha="center")
    ax1.set_title("电源门控结构：切断电源 + 隔离输出 + 保留状态", fontsize=8.8)

    rows = [
        {"name": "SLEEP", "kind": "levels", "levels": [(0, 0.6, 1), (0.6, 5.6, 0)]},
        {"name": "ISO", "kind": "levels", "levels": [(0, 0.6, 0), (0.6, 4.6, 1), (4.6, 5.6, 0)],
         "color": ORANGE},
        {"name": "PWR_OK", "kind": "levels", "levels": [(0, 2.0, 0), (2.0, 5.6, 1)], "color": GREEN},
        {"name": "RET", "kind": "levels", "levels": [(0, 3.4, 0), (3.4, 4.2, 1), (4.2, 5.6, 0)],
         "color": PURPLE, "xlabel": "时间（归一化）"},
    ]
    timing(ax2, rows, t_max=5.6,
           phases=[(0, 0.6, "休眠"), (0.6, 2.0, "隔离+上电"), (2.0, 4.6, "恢复状态"),
                   (4.6, 5.6, "释放隔离")])
    ax2.set_title("唤醒时序：先隔离，再上电，恢复后释放隔离", fontsize=8.8)
    return save(fig, "4.13", "pwr-power-gating", output_dir)


def _multivt(output_dir: Path | None) -> Path:
    """7.4 多阈值电压：LVT/SVT/HVT 的延迟-漏电权衡。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    delay = [80, 100, 130]
    leak = [100, 10, 1]
    names = ["LVT", "SVT", "HVT"]
    ax1.semilogy(delay, leak, color=PRIMARY, lw=1.8, marker="o", ms=6)
    for x, y, n in zip(delay, leak, names):
        ax1.annotate(n, xy=(x, y), xytext=(4, 6), textcoords="offset points",
                     fontsize=9, color=PRIMARY)
    ax1.text(83, 3, "关键路径选 LVT：快，漏电高", fontsize=8, color=SECONDARY)
    ax1.text(102, 0.4, "非关键路径选 HVT：慢，漏电低", fontsize=8, color=GREEN)
    ax1.set_xlim(70, 140)
    ax1.set_ylim(0.3, 300)
    _log_ticks(ax1)
    ax1.set_xlabel("单元延迟 (ps，归一化)")
    ax1.set_ylabel("漏电 (nA，对数)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("延迟-漏电权衡：按路径关键程度选 Vt", fontsize=9.5)

    ax2.bar(range(3), leak, color=[SECONDARY, SKY, GREEN], width=0.6)
    ax2.set_yscale("log")
    for i, v in enumerate(leak):
        ax2.text(i, v * 1.35, f"{v} nA", ha="center", fontsize=8.5)
    ax2.set_xticks(range(3), ["LVT", "SVT", "HVT"], fontsize=9)
    ax2.set_ylim(0.5, 300)
    _log_ticks(ax2)
    ax2.set_ylabel("漏电 (nA，对数)")
    ax2.grid(True, which="both", axis="y", ls="--")
    ax2.set_title("$V_{TH}$ 每升 100 mV，漏电约降 10 倍", fontsize=9.5)
    return save(fig, "4.13", "pwr-multivt", output_dir)


def _near_threshold(output_dir: Path | None) -> Path:
    """7.5 其他低功耗技术：近阈值/亚阈值区功耗与延迟的取舍。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    v = np.linspace(0.22, 1.2, 500)
    vth = 0.35
    energy = (v / 1.2) ** 2
    delay = np.where(v > vth + 0.005, (1.2 - vth) / (v - vth),
                     (1.2 - vth) / 0.005 * np.exp((vth + 0.005 - v) / 0.06))
    ax.axvspan(0.22, vth, color=GREY, alpha=0.15)
    ax.axvspan(vth, 0.5, color=ORANGE, alpha=0.13)
    ax.axvspan(0.5, 1.2, color=GREEN, alpha=0.07)
    ax.text(0.28, 0.92, "亚阈值", ha="center", fontsize=8.5, color="#555555")
    ax.text(0.42, 0.92, "近阈值", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(0.82, 0.92, "超阈值", ha="center", fontsize=8.5, color=GREEN)
    ax.plot(v, energy, color=GREEN, lw=1.9, label="单次翻转能量（相对）")
    ax.set_xlim(0.22, 1.2)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("电源电压 $V_{DD}$ (V)")
    ax.set_ylabel("能量 $\\propto V_{DD}^2$（相对）")
    ax.grid(True, ls="--")
    axb = ax.twinx()
    axb.semilogy(v, delay, color=PRIMARY, lw=1.8, ls="--", label="延迟（相对，对数）")
    axb.set_ylabel("延迟（相对，对数）")
    axb.set_ylim(0.5, 1e4)
    _log_ticks(axb)
    vv = 0.45
    ee = (vv / 1.2) ** 2
    dd = (1.2 - vth) / (vv - vth)
    ax.plot([vv], [ee], "o", color=GREEN, ms=5)
    axb.plot([vv], [dd], "o", color=PRIMARY, ms=5)
    ax.annotate(f"0.45 V：能量约 {ee:.2f}×", xy=(vv, ee), xytext=(14, -18),
                textcoords="offset points", fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))
    axb.annotate(f"延迟约 {dd:.1f}×", xy=(vv, dd), xytext=(28, 14), textcoords="offset points",
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = axb.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right", frameon=False, fontsize=8)
    ax.set_title("近阈值计算：能量大降，延迟大增", fontsize=9.5)
    return save(fig, "4.13", "pwr-near-threshold", output_dir)


def _analysis_flow(output_dir: Path | None) -> Path:
    """8.1 功耗分析流程：输入文件 -> 翻转率 -> 动态/静态功耗 -> 报告。"""
    nodes = flow_nodes([
        ("net", "门级网表\ntop_synth.v", "io"),
        ("lib", "工艺库\n.lib（单元功耗/漏电）", "io"),
        ("spef", "寄生参数\n.spef", "io"),
        ("vcd", "仿真波形\nVCD/SAIF", "io"),
        ("toggle", "计算翻转率\n活动因子 α", "start"),
        ("dyn", "动态功耗\n开关 + 内部", "box"),
        ("stat", "静态功耗\n漏电流", "box"),
        ("rpt", "功耗报告\n总/动态/静态", "end"),
    ])
    edges = [
        ("net", "toggle"), ("vcd", "toggle"),
        ("toggle", "dyn"), ("lib", "dyn"), ("spef", "dyn"),
        ("lib", "stat"), ("net", "stat"),
        ("dyn", "rpt"), ("stat", "rpt"),
    ]
    src = dot_graph(nodes, edges, rankdir="LR",
                    graph_attrs={"nodesep": "0.25", "ranksep": "0.38"})
    return save_dot(src, "4.13", "pwr-analysis-flow", output_dir)


def _em_mttf(output_dir: Path | None) -> Path:
    """10.1 电迁移：Black 方程 MTTF 随电流密度与温度的变化。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    j = np.logspace(4, 6, 300)
    j0, t0, kb, ea, n = 1e5, 398.15, 8.617e-5, 0.7, 2
    for t_c, c in ((85, PRIMARY), (125, SECONDARY)):
        temp = t_c + 273.15
        mttf = 10 * (j / j0) ** (-n) * np.exp(ea / kb * (1 / temp - 1 / t0))
        ax.loglog(j, mttf, color=c, lw=1.9, label=f"T={t_c} °C")
    ax.axhline(10, color=GREY, ls="--", lw=1.1)
    ax.text(1.2e4, 12, "10 年寿命线", fontsize=8.5, color="#555555")
    ax.plot([j0], [10], "o", color=SECONDARY, ms=6)
    point(ax, 1e5, 0.25, "J 翻倍 $\\to$ MTTF 降为 1/4（n=2）", dx=12, dy=18, color=ORANGE, fontsize=8.5)
    ax.annotate("125 °C 整条线\n比 85 °C 低约 10 倍", xy=(2e4, 10 * (2e4 / j0) ** (-2) * 0.1),
                xytext=(-10, -42), textcoords="offset points", fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.set_xlim(1e4, 1e6)
    ax.set_ylim(1e-2, 1e4)
    _log_ticks(ax)
    _log_ticks(ax, "x")
    ax.set_xlabel("电流密度 $J$ (A/cm$^2$)")
    ax.set_ylabel("MTTF (年)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("Black 方程：MTTF 随 $J$ 幂律下降、随 $T$ 指数下降", fontsize=9.5)
    return save(fig, "4.13", "pwr-em-mttf", output_dir)


def _report_breakdown(output_dir: Path | None) -> Path:
    """11.2 功耗报告解读：85.3 mW 的逐层拆分。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4,
                                 gridspec_kw={"width_ratios": [1.3, 1.0]})
    parts = [("开关 Switching", 65.3, PRIMARY), ("内部 Internal", 6.8, SKY),
             ("静态 Static", 13.2, PURPLE)]
    left = 0
    for name, val, c in parts:
        ax1.barh([0], [val], left=[left], color=c, height=0.45)
        if val > 10:
            ax1.text(left + val / 2, 0, f"{val}\nmW", ha="center", va="center", fontsize=8.5,
                     color="white")
        left += val
    ax1.text(left + 1.5, 0, "= 85.3 mW", va="center", fontsize=9)
    ax1.set_xlim(0, 108)
    ax1.set_ylim(-1.2, 1.2)
    ax1.set_yticks([])
    ax1.set_xlabel("功耗 (mW)")
    handles = [plt_patch(c, f"{n}（{v / 85.3 * 100:.1f}%）") for n, v, c in parts]
    ax1.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=7.5)
    ax1.set_title("堆叠条：动态 72.1 mW + 静态 13.2 mW", fontsize=9)

    ax2.pie([v for _, v, _ in parts], labels=[f"{n}\n{v} mW" for n, v, _ in parts],
            colors=[c for _, _, c in parts], autopct="%1.1f%%", startangle=90,
            textprops={"fontsize": 8}, wedgeprops={"edgecolor": "white"})
    ax2.set_title("报告占比（总 85.3 mW）", fontsize=9.5)
    return save(fig, "4.13", "pwr-report-breakdown", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.2), gridspec_kw={"wspace": 0.28})
    _breakdown(ax1)
    _scaling(ax2)
    fig.tight_layout()

    return [
        save_svg(fig, "4.13", "power-breakdown-dvfs", output_dir),
        _dynamic_charge(output_dir),
        _activity(output_dir),
        _load_cap(output_dir),
        _v2_scaling(output_dir),
        _dynamic_example(output_dir),
        _short_circuit(output_dir),
        _short_factors(output_dir),
        _leakage_paths(output_dir),
        _subthreshold(output_dir),
        _gate_leakage(output_dir),
        _junction_leakage(output_dir),
        _btbt_gidl(output_dir),
        _arrhenius(output_dir),
        _temp_inversion(output_dir),
        _dvfs_points(output_dir),
        _power_gating(output_dir),
        _multivt(output_dir),
        _near_threshold(output_dir),
        _analysis_flow(output_dir),
        _em_mttf(output_dir),
        _report_breakdown(output_dir),
    ]
