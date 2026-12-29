"""2.2 二极管：伏安特性、整流波形与钳位波形。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.2"]


def _diode_overview(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_iv, ax_rect, ax_clamp) = plt.subplots(
        1, 3, figsize=(12.6, 3.6), gridspec_kw={"width_ratios": [1.0, 1.15, 1.0]}
    )

    # (a) 伏安特性：正向指数、反向饱和与击穿
    vf = np.linspace(0.0, 0.8, 400)
    isat = 1e-12
    vt = 0.026
    i_f = isat * (np.exp(vf / vt) - 1.0) * 1e3  # mA
    vr = np.linspace(-6.0, 0.0, 400)
    i_r = -isat * 1e3 * np.ones_like(vr)
    breakdown = vr < -5.0
    i_r = np.where(breakdown, -(-vr - 5.0) * 25.0, i_r)

    ax_iv.plot(vf, i_f, color=PRIMARY)
    ax_iv.plot(vr, i_r, color=PRIMARY)
    ax_iv.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_iv.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_iv.axvline(0.5, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_iv.axvline(0.7, color=ACCENT, linestyle="--", linewidth=0.9)
    ax_iv.annotate("死区约 0.5 V", xy=(0.5, 40), xytext=(-2.4, 210),
                   fontsize=9, color=SECONDARY,
                   arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.8))
    ax_iv.annotate("导通约 0.7 V", xy=(0.7, 190), xytext=(-3.0, 288),
                   fontsize=9, color=ACCENT,
                   arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.8))
    ax_iv.annotate("反向击穿", xy=(-5.4, -35), xytext=(-5.9, 120),
                   fontsize=9, color=PRIMARY)
    ax_iv.set_xlim(-6.5, 1.55)
    ax_iv.set_ylim(-80, 320)
    ax_iv.set_xlabel("端电压 $v_D$ (V)")
    ax_iv.set_ylabel("电流 $i_D$ (mA)")
    ax_iv.set_title("(a) 伏安特性：单向导通")
    ax_iv.grid(True, linestyle="--")

    # (b) 半波与全波整流波形
    theta = np.linspace(0, 4 * np.pi, 1200)
    vin = 5.0 * np.sin(theta)
    half = np.maximum(vin, 0.0)
    full = np.abs(vin)
    ax_rect.plot(theta / np.pi, vin, color=OKABE_ITO["grey"], linestyle=":",
                 linewidth=1.0, label="输入交流")
    ax_rect.plot(theta / np.pi, half, color=PRIMARY, label="半波整流")
    ax_rect.plot(theta / np.pi, full, color=SECONDARY, label="全波/桥式")
    ax_rect.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_rect.set_xlim(0, 4)
    ax_rect.set_ylim(-5.8, 6.2)
    ax_rect.set_xlabel("相位 $\\omega t/\\pi$")
    ax_rect.set_ylabel("电压 (V)")
    ax_rect.set_title("(b) 整流：只留单向脉动")
    ax_rect.grid(True, linestyle="--")
    ax_rect.legend(loc="lower center", frameon=False, fontsize=8, ncol=3)

    # (c) 钳位：输出整体上移，最低点被钉在 0 V 附近
    vout = vin + 5.0
    ax_clamp.plot(theta / np.pi, vin, color=OKABE_ITO["grey"], linestyle=":",
                  linewidth=1.0, label="输入")
    ax_clamp.plot(theta / np.pi, vout, color=ACCENT, label="钳位输出")
    ax_clamp.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_clamp.annotate("最低点≈0 V", xy=(1.5, 0), xytext=(1.7, 1.6),
                      fontsize=9, color=ACCENT)
    ax_clamp.set_xlim(0, 4)
    ax_clamp.set_ylim(-6.2, 11.2)
    ax_clamp.set_xlabel("相位 $\\omega t/\\pi$")
    ax_clamp.set_ylabel("电压 (V)")
    ax_clamp.set_title("(c) 钳位：平移直流电平")
    ax_clamp.grid(True, linestyle="--")
    ax_clamp.legend(loc="lower right", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.2", "diode-iv-rectify-clamp", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.2）：模型、温度、整流、限幅/钳位、器件物理
# ---------------------------------------------------------------------------

import schemdraw.elements as elm  # noqa: E402

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, circuit, panel_grid, save  # noqa: E402


def _diode_current(v, i_s=1e-12, n=1.2, vt=0.02585):
    """Shockley 方程，返回安培。指数做限幅避免溢出。"""
    expo = np.clip(v / (n * vt), -60.0, 60.0)
    return i_s * (np.exp(expo) - 1.0)


# ---------------------------------------------------------------------------
# 电路绘制辅助
# ---------------------------------------------------------------------------


def _draw_bridge(d, cx, cy, r=1.0):
    """在 (cx, cy) 画菱形桥式整流，返回 L/T/R/B 四个节点坐标。"""
    L = (cx - r, cy)
    T = (cx, cy + r)
    R = (cx + r, cy)
    B = (cx, cy - r)
    d += elm.Diode().at(L).to(T).label("D1", loc="top")
    d += elm.Diode().at(R).to(T).label("D2", loc="top")
    d += elm.Diode().at(B).to(R).label("D3", loc="bottom")
    d += elm.Diode().at(B).to(L).label("D4", loc="bottom")
    return L, T, R, B


def _half_wave_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Line().at((0, 2.0)).right().to((0.8, 2.0))
    d += elm.Diode().at((0.8, 2.0)).right().to((2.0, 2.0)).label("D", loc="top")
    d += elm.Resistor().at((2.0, 2.0)).right().to((3.2, 2.0)).label("$R_L$", loc="bottom")
    d += elm.Line().at((3.2, 2.0)).down().to((3.2, 0.0))
    d += elm.Line().at((3.2, 0.0)).left().to((0, 0.0))


def _center_tap_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 1.8)).label("$v_i$", loc="bottom")
    d += elm.Line().at((0, 1.8)).right().to((0.9, 1.8))
    t = d.add(elm.Transformer(t1=4, t2=6).at((0.9, 0.1)))
    p1, p2 = t.absanchors["p1"], t.absanchors["p2"]
    s1, s2, tap = t.absanchors["s1"], t.absanchors["s2"], t.absanchors["tapS2"]
    d += elm.Line().at(p1).to((0.9, 1.8))
    d += elm.Line().at(p2).to((0.9, 0.0)).left().to((0, 0.0))
    x_d = s1[0] + 1.2
    d += elm.Diode().at(s1).right().to((x_d, s1[1])).label("D1", loc="top")
    d += elm.Line().at(s2).right().to((x_d, s2[1]))
    d += elm.Diode().at((x_d, s2[1])).up().to((x_d, s1[1])).label("D2", loc="bottom")
    x_load = x_d + 1.0
    d += elm.Line().at((x_d, s1[1])).right().to((x_load, s1[1]))
    d += elm.Resistor().at((x_load, s1[1])).down().to((x_load, tap[1])).label("$R_L$", loc="bottom")
    x_route = tap[0] - 0.3
    y_below = s2[1] - 0.6
    d += elm.Line().at(tap).left().to((x_route, tap[1]))
    d += elm.Line().at((x_route, tap[1])).down().to((x_route, y_below))
    d += elm.Line().at((x_route, y_below)).right().to((x_load, y_below))
    d += elm.Line().at((x_load, y_below)).up().to((x_load, tap[1]))


def _bridge_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Line().at((0, 2.0)).right().to((1.0, 2.0))
    d += elm.Line().at((1.0, 2.0)).down().to((1.0, 1.0))
    d += elm.Line().at((1.0, 1.0)).right().to((2.0, 1.0))
    d += elm.Line().at((0, 0.0)).down().to((0, -1.2))
    d += elm.Line().at((0, -1.2)).right().to((4.0, -1.2))
    d += elm.Line().at((4.0, -1.2)).up().to((4.0, 1.0))
    L, T, R, B = _draw_bridge(d, 3.0, 1.0, r=1.0)
    d += elm.Line().at(T).right().to((5.4, 2.0))
    d += elm.Resistor().at((5.4, 2.0)).down().to((5.4, 0.0)).label("$R_L$", loc="bottom")
    d += elm.Line().at((5.4, 0.0)).left().to((3.0, 0.0))


def _clipper_shunt_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Resistor().at((0, 2.0)).right().to((1.4, 2.0)).label("$R$", loc="top")
    d += elm.Dot().at((1.4, 2.0))
    d += elm.Line().at((1.4, 2.0)).right().to((2.6, 2.0))
    d += elm.Dot().at((2.6, 2.0))
    d += elm.Resistor().at((2.6, 2.0)).down().to((2.6, 0.0)).label("$R_L$", loc="bottom")
    d += elm.Diode().at((1.4, 2.0)).down().to((1.4, 1.1)).label("D", loc="bottom")
    d += elm.SourceV().at((1.4, 1.1)).down().to((1.4, 0.2)).reverse().label("$V_R$", loc="bottom")
    d += elm.Line().at((1.4, 0.2)).down().to((1.4, 0.0))
    d += elm.Line().at((0, 0.0)).right().to((2.6, 0.0))
    d += elm.Label().at((2.95, 2.0)).label("$v_o$")


def _clipper_series_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Line().at((0, 2.0)).right().to((0.8, 2.0))
    d += elm.Diode().at((0.8, 2.0)).right().to((1.8, 2.0)).reverse().label("D", loc="top")
    d += elm.Dot().at((1.8, 2.0))
    d += elm.Resistor().at((1.8, 2.0)).right().to((3.0, 2.0)).label("$R_L$", loc="top")
    d += elm.SourceV().at((3.0, 2.0)).down().to((3.0, 1.1)).reverse().label("$V_R$", loc="bottom")
    d += elm.Line().at((3.0, 1.1)).down().to((3.0, 0.0))
    d += elm.Line().at((0, 0.0)).right().to((3.0, 0.0))
    d += elm.Label().at((2.05, 2.5)).label("$v_o$")


def _clipper_bidir_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Resistor().at((0, 2.0)).right().to((1.2, 2.0)).label("$R$", loc="top")
    d += elm.Dot().at((1.2, 2.0))
    d += elm.Line().at((1.2, 2.0)).right().to((3.6, 2.0))
    d += elm.Dot().at((3.6, 2.0))
    d += elm.Resistor().at((3.6, 2.0)).down().to((3.6, 0.0)).label("$R_L$", loc="bottom")
    d += elm.Diode().at((1.2, 2.0)).down().to((1.2, 1.2)).label("D1", loc="bottom")
    d += elm.SourceV().at((1.2, 1.2)).down().to((1.2, 0.4)).reverse().label("$V_{R1}$", loc="bottom")
    d += elm.Line().at((1.2, 0.4)).down().to((1.2, 0.0))
    d += elm.Dot().at((2.4, 2.0))
    d += elm.Diode().at((2.4, 2.0)).down().to((2.4, 1.2)).reverse().label("D2", loc="bottom")
    d += elm.SourceV().at((2.4, 1.2)).down().to((2.4, 0.4)).label("$V_{R2}$", loc="bottom")
    d += elm.Line().at((2.4, 0.4)).down().to((2.4, 0.0))
    d += elm.Line().at((0, 0.0)).right().to((3.6, 0.0))
    d += elm.Label().at((3.95, 2.0)).label("$v_o$")


def _clamper_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("$v_i$", loc="bottom")
    d += elm.Capacitor().at((0, 2.0)).right().to((1.5, 2.0)).label("$C$", loc="top")
    d += elm.Dot().at((1.5, 2.0))
    d += elm.Line().at((1.5, 2.0)).right().to((2.6, 2.0))
    d += elm.Dot().at((2.6, 2.0))
    d += elm.Resistor().at((2.6, 2.0)).down().to((2.6, 0.0)).label("$R$", loc="bottom")
    d += elm.Diode().at((1.5, 2.0)).down().to((1.5, 1.1)).reverse().label("D", loc="bottom")
    d += elm.Line().at((1.5, 1.1)).down().to((1.5, 0.0))
    d += elm.Line().at((0, 0.0)).right().to((2.6, 0.0))
    d += elm.Label().at((2.95, 2.0)).label("$v_o$")


def _l_filter_circuit(d):
    d += elm.SourceV().at((0, 0.0)).up().to((0, 1.5)).label("整流输出\n$v_{rect}$", loc="bottom")
    d += elm.Inductor().at((0, 1.5)).right().to((1.8, 1.5)).label("$L$", loc="top")
    d += elm.Dot().at((1.8, 1.5))
    d += elm.Line().at((1.8, 1.5)).right().to((2.6, 1.5))
    d += elm.Dot().at((2.6, 1.5))
    d += elm.Resistor().at((2.6, 1.5)).down().to((2.6, 0.0)).label("$R_L$", loc="bottom")
    d += elm.Line().at((0, 0.0)).right().to((2.6, 0.0))
    d += elm.Label().at((2.95, 1.5)).label("$v_o$")


def _bridge_filter_circuit(d):
    d += elm.SourceSin().at((0, 0.0)).up().to((0, 2.0)).label("220 V / 50 Hz", loc="bottom")
    d += elm.Line().at((0, 2.0)).right().to((0.4, 2.0))
    d += elm.Rect(w=2.6, h=1.4).at((0.4, 2.0)).label("桥式整流\n4 只二极管", loc="center", fontsize=8)
    d += elm.Line().at((3.0, 2.0)).right().to((3.4, 2.0))
    d += elm.Dot().at((3.4, 2.0))
    d += elm.Line().at((3.4, 2.0)).right().to((4.6, 2.0))
    d += elm.Dot().at((4.6, 2.0))
    d += elm.Capacitor().at((3.4, 2.0)).down().to((3.4, 0.0)).label("$C=470\\,\\mu$F", loc="bottom")
    d += elm.Resistor().at((4.6, 2.0)).down().to((4.6, 0.0)).label("$R_L$\n$I_L=0.5$ A", loc="bottom")
    d += elm.Line().at((0, 0.0)).right().to((4.6, 0.0))
    d += elm.Label().at((5.0, 2.0)).label("$v_o$")


# ---------------------------------------------------------------------------
# 新图
# ---------------------------------------------------------------------------


def _diode_models(output_dir: Path | None) -> Path:
    """四种二极管模型叠加：真实指数、理想开关、恒压降 0.7 V、折线（Vth=0.5 V, Rd=20 Ω）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    v = np.linspace(-0.6, 1.05, 900)
    i_real = _diode_current(v, i_s=1e-12, n=1.2) * 1e3
    ax.plot(v, i_real, color=PRIMARY, lw=2.2, label="真实指数曲线")
    ax.plot([-0.6, 0.0], [0, 0], color=GREEN, lw=1.6, ls="--")
    ax.plot([0.0, 0.0], [0, 42], color=GREEN, lw=1.6, ls="--", label="理想开关：$V=0$ 导通，反向开路")
    ax.plot([-0.6, 0.7], [0, 0], color=ORANGE, lw=1.6, ls="-.")
    ax.plot([0.7, 0.7], [0, 42], color=ORANGE, lw=1.6, ls="-.", label="恒压降：导通时 $V_D=0.7$ V")
    ipw = np.linspace(0, 40, 120)
    vpw = 0.5 + 0.02 * ipw
    ax.plot(vpw, ipw, color=PURPLE, lw=1.8, ls=":", label="折线：$V_{th}+I_DR_D$（0.5 V，20 $\\Omega$）")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_xlim(-0.6, 1.05)
    ax.set_ylim(-1.5, 43)
    ax.set_xlabel("端电压 $v_D$ (V)")
    ax.set_ylabel("电流 $i_D$ (mA)")
    ax.set_title("四种二极管模型：同一坐标下的近似", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.text(0.98, 0.98, "理想：定性判断开关状态\n恒压降：工程估算（硅 0.7 V）\n折线：需要计入导通电阻",
            transform=ax.transAxes, ha="right", va="top", fontsize=8, color="#333333",
            bbox=dict(boxstyle="round,pad=0.3", fc="#F7F7F7", ec=GREY, lw=0.6))
    return save(fig, "2.2", "diode-models", output_dir)


def _diode_piecewise(output_dir: Path | None) -> Path:
    """折线模型：阈值 Vth=0.5 V 与导通电阻 Rd=20 Ω 的斜线近似真实曲线。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    v = np.linspace(0.0, 0.9, 600)
    i_real = _diode_current(v, i_s=1e-12, n=1.2) * 1e3
    i_pw = np.where(v >= 0.5, (v - 0.5) / 0.02, 0.0)
    ax.plot(v, i_real, color=PRIMARY, lw=2.0, label="真实曲线")
    ax.plot(v, i_pw, color=PURPLE, lw=1.8, ls="--", label="折线：$V_D=V_{th}+I_DR_D$")
    ax.fill_between(v, i_real, i_pw, where=(v >= 0.5) & (i_real <= 35), color=ORANGE, alpha=0.12, label="近似误差")
    ax.axhline(10, color=GREY, ls=":", lw=0.9)
    ax.plot([0.5], [0], "o", color=PURPLE, ms=5)
    ax.annotate("阈值 $V_{th}=0.5$ V", xy=(0.5, 0), xytext=(0.08, 12),
                fontsize=9, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.plot([0.7, 0.7], [0, 10], color=GREY, ls=":", lw=0.9)
    ax.plot([0.7], [10], "o", color=PURPLE, ms=5)
    ax.annotate("$I_D=10$ mA 时\n$V_D=0.7$ V", xy=(0.7, 10), xytext=(0.24, 25),
                fontsize=9, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.text(0.72, 4.5, "斜率 $=1/R_D$", fontsize=9, color=PURPLE)
    ax.set_xlim(0, 0.9)
    ax.set_ylim(-1, 35)
    ax.set_xlabel("端电压 $v_D$ (V)")
    ax.set_ylabel("电流 $i_D$ (mA)")
    ax.set_title("折线模型：阈值之上串一个小电阻", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-piecewise", output_dir)


def _diode_temperature(output_dir: Path | None) -> Path:
    """温度特性：n=2, I_S(25 C)=12 nA, 每升 10 C 翻倍；同电流下正向压降约 -2 mV/C。"""
    fig, (axf, axr) = panel_grid(2, width=4.8, height=3.6)
    is25 = 1.2e-8
    n = 2.0
    vt25, vt100 = 0.02585, 0.03216
    v = np.linspace(0.0, 0.85, 600)
    i25 = _diode_current(v, is25, n, vt25) * 1e3
    i100 = _diode_current(v, is25 * 2 ** (75.0 / 10.0), n, vt100) * 1e3
    axf.plot(v, i25, color=PRIMARY, lw=1.9, label="$25^\\circ$C")
    axf.plot(v, i100, color=SECONDARY, lw=1.9, label="$100^\\circ$C")
    axf.axhline(10, color=GREY, ls=":", lw=0.9)
    axf.plot([0.70], [10], "o", color=PRIMARY, ms=5)
    axf.plot([0.54], [10], "o", color=SECONDARY, ms=5)
    axf.annotate("0.70 V", xy=(0.70, 10), xytext=(0.72, 20), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axf.annotate("0.54 V", xy=(0.54, 10), xytext=(0.20, 22), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axf.text(0.03, 0.96, "同电流下左移约 0.16 V\n（约 -2 mV/$^\\circ$C）", transform=axf.transAxes,
             va="top", fontsize=8.5, color="#333333")
    axf.set_xlim(0, 0.85)
    axf.set_ylim(0, 55)
    axf.set_xlabel("正向电压 $v_D$ (V)")
    axf.set_ylabel("正向电流 $i_D$ (mA)")
    axf.set_title("(a) 正向：温度升高，曲线左移", fontsize=10)
    axf.grid(True, ls="--")
    axf.legend(loc="upper right", frameon=False, fontsize=8)

    vr = np.linspace(-10, 0, 200)
    axr.semilogy(vr, np.full_like(vr, is25), color=PRIMARY, lw=1.8, label="$25^\\circ$C：$I_S\\approx12$ nA")
    axr.semilogy(vr, np.full_like(vr, is25 * 2 ** (75.0 / 10.0)), color=SECONDARY, lw=1.8,
                 label="$100^\\circ$C：$I_S\\approx2.2$ $\\mu$A")
    axr.text(0.03, 0.96, "每升 10$^\\circ$C 翻一倍\n$2^{7.5}\\approx181$ 倍", transform=axr.transAxes,
             va="top", fontsize=8.5, color="#333333")
    axr.set_xlim(-10, 0)
    axr.set_ylim(1e-9, 2e-5)
    axr.set_yticks([1e-9, 1e-8, 1e-7, 1e-6, 1e-5])
    axr.set_yticklabels(["1 nA", "10 nA", "100 nA", "1 uA", "10 uA"])
    axr.set_xlabel("反向电压 $v_R$ (V)")
    axr.set_ylabel("反向电流大小（对数刻度）")
    axr.set_title("(b) 反向：漏电底随温度抬高", fontsize=10)
    axr.grid(True, which="both", ls="--")
    axr.legend(loc="lower left", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-temperature", output_dir)


def _diode_rectifiers(output_dir: Path | None) -> Path:
    """三种整流并排：电路 + 归一化输出波形 + 导通区间着色。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 6.2), gridspec_kw={"height_ratios": [1.0, 1.0]})
    circuit(axes[0, 0], _half_wave_circuit, fontsize=9)
    axes[0, 0].set_title("(a) 半波：1 只二极管", fontsize=10)
    circuit(axes[0, 1], _center_tap_circuit, fontsize=9)
    axes[0, 1].set_title("(b) 中心抽头全波：2 只", fontsize=10)
    circuit(axes[0, 2], _bridge_circuit, fontsize=9)
    axes[0, 2].set_title("(c) 桥式：4 只", fontsize=10)

    theta = np.linspace(0, 2 * np.pi, 800)
    vin = np.sin(theta)
    x = theta / np.pi
    half = np.maximum(vin, 0.0)
    full = np.abs(vin)

    for ax, y, avg, note in (
        (axes[1, 0], half, 0.318, "平均 $0.318V_m$\n反峰压 $V_m$\n回路压降 1 只（约 0.7 V）"),
        (axes[1, 1], full, 0.637, "平均 $0.637V_m$\n反峰压 $2V_m$\n回路压降 1 只"),
        (axes[1, 2], full, 0.637, "平均 $0.637V_m$\n反峰压 $V_m$\n回路压降 2 只（约 1.4 V）"),
    ):
        ax.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入")
        ax.plot(x, y, color=PRIMARY, lw=1.8, label="输出")
        ax.axhline(avg, color=SECONDARY, ls="--", lw=1.0)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_xlim(0, 2)
        ax.set_ylim(-0.25, 1.45)
        ax.set_xticks([0, 1, 2], ["0", "$\\pi$", "$2\\pi$"])
        ax.set_xlabel("相位 $\\omega t/\\pi$")
        ax.set_ylabel("$v_O/V_m$")
        ax.grid(True, ls="--")
        ax.text(0.02, 0.98, note, transform=ax.transAxes, va="top", fontsize=8, color="#333333",
                bbox=dict(boxstyle="round,pad=0.25", fc="#F7F7F7", ec=GREY, lw=0.5))
        ax.text(1.95, avg + 0.06, "$%.3fV_m$" % avg, ha="right", fontsize=8, color=SECONDARY)

    axes[1, 0].fill_between(x, 0, half, where=(half > 0), color=PRIMARY, alpha=0.18, lw=0)
    axes[1, 0].annotate("D 导通", xy=(0.5, 0.75), fontsize=8, color=PRIMARY, ha="center")
    axes[1, 0].annotate("D 截止", xy=(1.5, 0.45), fontsize=8, color=GREY, ha="center")

    axes[1, 1].fill_between(x, 0, full, where=(x <= 1), color=PRIMARY, alpha=0.18, lw=0)
    axes[1, 1].fill_between(x, 0, full, where=(x >= 1), color=GREEN, alpha=0.18, lw=0)
    axes[1, 1].annotate("D1 导通", xy=(0.5, 0.75), fontsize=8, color=PRIMARY, ha="center")
    axes[1, 1].annotate("D2 导通", xy=(1.5, 0.75), fontsize=8, color=GREEN, ha="center")

    axes[1, 2].fill_between(x, 0, full, where=(x <= 1), color=PRIMARY, alpha=0.18, lw=0)
    axes[1, 2].fill_between(x, 0, full, where=(x >= 1), color=GREEN, alpha=0.18, lw=0)
    axes[1, 2].annotate("D1+D3", xy=(0.5, 0.75), fontsize=8, color=PRIMARY, ha="center")
    axes[1, 2].annotate("D2+D4", xy=(1.5, 0.75), fontsize=8, color=GREEN, ha="center")

    fig.tight_layout()
    return save_svg(fig, "2.2", "diode-rectifiers", output_dir)


def _diode_center_tap(output_dir: Path | None) -> Path:
    """中心抽头全波：两只二极管交替导通，每只截止管承受 2Vm。"""
    fig, (axc, axw) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.1, 1.0])
    circuit(axc, _center_tap_circuit, fontsize=9)
    axc.set_title("中心抽头全波：两只管子交替导通", fontsize=10)

    theta = np.linspace(0, 2 * np.pi, 800)
    x = theta / np.pi
    vin = np.sin(theta)
    vout = np.abs(vin)
    axw.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入")
    axw.plot(x, vout, color=SECONDARY, lw=1.8, label="输出")
    axw.fill_between(x, 0, vout, where=(x <= 1), color=PRIMARY, alpha=0.18, lw=0)
    axw.fill_between(x, 0, vout, where=(x >= 1), color=GREEN, alpha=0.18, lw=0)
    axw.axhline(0.637, color=GREY, ls="--", lw=1.0)
    axw.axhline(0, color=GREY, lw=0.8)
    axw.annotate("D1 导通", xy=(0.5, 0.45), fontsize=8, color=PRIMARY, ha="center")
    axw.annotate("D2 导通", xy=(1.5, 0.45), fontsize=8, color=GREEN, ha="center")
    axw.text(0.03, 0.96, "平均 $0.637V_m$\n每只截止管承受 $2V_m$", transform=axw.transAxes,
             va="top", fontsize=8.5, color="#333333")
    axw.set_xlim(0, 2)
    axw.set_ylim(-0.25, 1.35)
    axw.set_xticks([0, 1, 2], ["0", "$\\pi$", "$2\\pi$"])
    axw.set_xlabel("相位 $\\omega t/\\pi$")
    axw.set_ylabel("$v/V_m$")
    axw.set_title("输出：两个半周都翻正", fontsize=10)
    axw.grid(True, ls="--")
    axw.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-center-tap", output_dir)


def _diode_clipper(output_dir: Path | None) -> Path:
    """限幅：并联上限幅、串联上限幅、双向限幅的电路与削顶波形（Vm=10 V, VR=6 V）。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 6.2), gridspec_kw={"height_ratios": [1.0, 1.0]})
    circuit(axes[0, 0], _clipper_shunt_circuit, fontsize=9)
    axes[0, 0].set_title("(a) 并联上限幅", fontsize=10)
    circuit(axes[0, 1], _clipper_series_circuit, fontsize=9)
    axes[0, 1].set_title("(b) 串联上限幅", fontsize=10)
    circuit(axes[0, 2], _clipper_bidir_circuit, fontsize=9)
    axes[0, 2].set_title("(c) 双向限幅", fontsize=10)

    theta = np.linspace(0, 4 * np.pi, 1200)
    x = theta / np.pi
    vin = 10.0 * np.sin(theta)
    vr = 6.0
    upper = np.minimum(vin, vr)
    bidir = np.clip(vin, -vr, vr)

    ax = axes[1, 0]
    ax.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入")
    ax.plot(x, upper, color=PRIMARY, lw=1.8, label="输出")
    ax.fill_between(x, vr, vin, where=(vin > vr), color=ORANGE, alpha=0.2, lw=0)
    ax.axhline(vr, color=SECONDARY, ls="--", lw=1.0)
    ax.text(0.1, vr + 0.7, "$V_R=6$ V", fontsize=8, color=SECONDARY)
    ax.annotate("D 导通，削顶", xy=(0.5, 6.8), fontsize=8, color=ORANGE, ha="center")
    ax.set_title("$V_O=\\min(V_I,V_R)$", fontsize=9)

    ax = axes[1, 1]
    ax.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入")
    ax.plot(x, upper, color=PRIMARY, lw=1.8, label="输出")
    ax.fill_between(x, vr, vin, where=(vin > vr), color=ORANGE, alpha=0.2, lw=0)
    ax.axhline(vr, color=SECONDARY, ls="--", lw=1.0)
    ax.text(0.1, vr + 0.7, "$V_R=6$ V", fontsize=8, color=SECONDARY)
    ax.annotate("D 截止，输出顶在 $V_R$", xy=(0.5, 6.8), fontsize=8, color=ORANGE, ha="center")
    ax.set_title("同样削在 $V_R$", fontsize=9)

    ax = axes[1, 2]
    ax.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入")
    ax.plot(x, bidir, color=PRIMARY, lw=1.8, label="输出")
    ax.fill_between(x, vr, vin, where=(vin > vr), color=ORANGE, alpha=0.2, lw=0)
    ax.fill_between(x, -vr, vin, where=(vin < -vr), color=ORANGE, alpha=0.2, lw=0)
    ax.axhline(vr, color=SECONDARY, ls="--", lw=1.0)
    ax.axhline(-vr, color=SECONDARY, ls="--", lw=1.0)
    ax.text(0.1, vr + 0.7, "正 $V_R$", fontsize=8, color=SECONDARY)
    ax.text(0.1, -vr - 1.8, "负 $V_R$", fontsize=8, color=SECONDARY)
    ax.annotate("D1 导通", xy=(0.5, 6.8), fontsize=8, color=ORANGE, ha="center")
    ax.annotate("D2 导通", xy=(1.5, -8.4), fontsize=8, color=ORANGE, ha="center")
    ax.set_title("削在正负 $V_R$ 之间", fontsize=9)

    for ax in axes[1]:
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_xlim(0, 4)
        ax.set_ylim(-12, 12)
        ax.set_xticks([0, 1, 2, 3, 4], ["0", "$\\pi$", "$2\\pi$", "$3\\pi$", "$4\\pi$"])
        ax.set_xlabel("相位 $\\omega t/\\pi$")
        ax.set_ylabel("电压 (V)")
        ax.grid(True, ls="--")
        ax.legend(loc="lower left", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.2", "diode-clipper", output_dir)


def _diode_clamper(output_dir: Path | None) -> Path:
    """钳位：电容先充到 Vm，输出整体上移，稳态范围 0 到 2Vm。"""
    fig, (axc, axw) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.0, 1.25])
    circuit(axc, _clamper_circuit, fontsize=9)
    axc.set_title("钳位：二极管 + 电容 + 电阻", fontsize=10)

    theta = np.linspace(0, 4 * np.pi, 1200)
    x = theta / np.pi
    vin = 5.0 * np.sin(theta)
    vc = np.maximum.accumulate(np.maximum(-vin, 0.0))
    vout = vin + vc
    axw.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入 $v_i$")
    axw.plot(x, vc, color=GREEN, ls="--", lw=1.2, label="电容电压 $v_C$")
    axw.plot(x, vout, color=SECONDARY, lw=1.8, label="输出 $v_o$")
    axw.axhline(0, color=GREY, lw=0.8)
    axw.axvline(1.5, color=ORANGE, ls=":", lw=0.9)
    axw.annotate("电容充电到 $V_m=5$ V", xy=(1.5, 2.5), xytext=(1.9, 6.0), fontsize=8, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    axw.annotate("稳态输出 $0$ 到 $2V_m$", xy=(3.5, 10), xytext=(2.0, 11.0), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axw.set_xlim(0, 4)
    axw.set_ylim(-6.5, 12.5)
    axw.set_xticks([0, 1, 2, 3, 4], ["0", "$\\pi$", "$2\\pi$", "$3\\pi$", "$4\\pi$"])
    axw.set_xlabel("相位 $\\omega t/\\pi$")
    axw.set_ylabel("电压 (V)")
    axw.set_title("形状不变，整体上移 $V_m$", fontsize=10)
    axw.grid(True, ls="--")
    axw.legend(loc="upper left", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-clamper", output_dir)


def _diode_led(output_dir: Path | None) -> Path:
    """LED：能带复合发光，红/绿/蓝对应 Eg 与导通电压依次升高。"""
    import matplotlib.patches as mp

    fig, (axb, axv) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.1, 1.0])

    # (a) 能带图
    eg = 2.0
    axb.add_patch(mp.Rectangle((0, -1.4), 4.0, 1.4, facecolor="#E3EEFB", edgecolor="#666666", lw=0.8))
    axb.add_patch(mp.Rectangle((0, eg), 4.0, 1.4, facecolor="#FBE3D6", edgecolor="#666666", lw=0.8))
    axb.text(2.0, -0.7, "价带（空穴）", ha="center", va="center", fontsize=9)
    axb.text(2.0, eg + 0.7, "导带（电子）", ha="center", va="center", fontsize=9)
    axb.annotate("", xy=(0.45, eg), xytext=(0.45, 0), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    axb.text(0.55, eg / 2, "$E_g$", fontsize=10, va="center")
    axb.text(1.25, eg / 2, "禁带", fontsize=9, color="#555555", va="center")
    axb.plot([1.6], [eg + 0.16], "o", color=PRIMARY, ms=8)
    axb.plot([1.6], [-0.16], "o", mfc="white", mec=PRIMARY, ms=8, mew=1.5)
    axb.annotate("", xy=(1.6, 0.15), xytext=(1.6, eg - 0.15),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    axb.text(1.75, 1.45, "电子与空穴复合", fontsize=8.5, color=SECONDARY, va="center")
    xw = np.linspace(2.2, 3.6, 120)
    yw = 0.7 + 0.08 * np.sin(2 * np.pi * (xw - 2.2) / 0.18)
    axb.plot(xw, yw, color=ORANGE, lw=1.5)
    axb.annotate("", xy=(3.8, 0.7), xytext=(3.6, 0.7), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    axb.text(2.55, 0.95, "光子 $h\\nu\\approx E_g$", fontsize=8.5, color=ORANGE)
    axb.set_xlim(-0.1, 4.1)
    axb.set_ylim(-1.6, eg + 1.6)
    axb.set_xlabel("位置")
    axb.set_ylabel("能量 (eV)")
    axb.set_title("(a) 电子掉进空穴，放出一个光子", fontsize=10)
    axb.set_xticks([])
    axb.grid(True, axis="y", ls=":")

    # (b) 红绿蓝导通电压范围
    names = ["红", "绿", "蓝"]
    starts = [1.6, 2.0, 2.5]
    widths = [0.4, 0.5, 1.0]
    colors = ["#D55E00", "#009E73", "#0072B2"]
    ypos = [2, 1, 0]
    axv.barh(ypos, widths, left=starts, color=colors, height=0.45)
    for y, s, w, txt in zip(ypos, starts, widths, ["1.6~2.0 V", "2.0~2.5 V", "2.5~3.5 V"]):
        axv.text(s + w + 0.08, y, txt, va="center", fontsize=8.5, color="#333333")
    axv.set_yticks(ypos, names)
    axv.set_xlim(0, 4.4)
    axv.set_ylim(-0.6, 2.8)
    axv.set_xlabel("导通电压 $V_F$ (V)")
    axv.set_title("(b) 颜色越蓝，导通电压越高", fontsize=10)
    axv.grid(True, axis="x", ls="--")
    axv.annotate("", xy=(3.7, 2.55), xytext=(2.0, 2.55),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    axv.text(2.85, 2.65, "$E_g$ 增大", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "2.2", "led-band", output_dir)


def _diode_varactor(output_dir: Path | None) -> Path:
    """变容二极管：Cj/Cj0 随反偏电压下降，突变结 m=1/2，缓变结 m=1/3。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    vr = np.linspace(0, 10, 500)
    vbi = 0.7
    for m, color, lab in ((0.5, PRIMARY, "突变结 $m=1/2$"), (1.0 / 3.0, SECONDARY, "缓变结 $m=1/3$")):
        ax.plot(vr, (1 + vr / vbi) ** (-m), color=color, lw=1.9, label=lab)
    ax.axvline(vbi, color=GREY, ls=":", lw=0.9)
    ax.text(vbi + 0.15, 0.98, "$V_{bi}$", fontsize=9, color="#555555")
    ax.axvspan(1.0, 8.0, color=SKY, alpha=0.08, lw=0)
    ax.text(4.5, 0.9, "VCO 调谐工作区（反偏）", ha="center", fontsize=9, color="#333333")
    ax.text(6.0, 0.72, "反偏越大\n耗尽层越宽\n$C_j$ 越小", ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("反向电压 $V_R$ (V)")
    ax.set_ylabel("归一化结电容 $C_j/C_{j0}$")
    ax.set_title("变容二极管：用反向电压调电容", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "2.2", "varactor-cv", output_dir)


def _diode_l_filter(output_dir: Path | None) -> Path:
    """电感滤波：串联 L 平滑电流，输出电压接近平均值（Vm=10 V, f=50 Hz, L=100 mH, R=10 Ω）。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.0, 4.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.35], height_ratios=[1.0, 1.0])
    axc = fig.add_subplot(gs[:, 0])
    axv = fig.add_subplot(gs[0, 1])
    axi = fig.add_subplot(gs[1, 1], sharex=axv)
    circuit(axc, _l_filter_circuit, fontsize=9)
    axc.set_title("电感滤波：串联电感 + 负载", fontsize=10)

    t = np.linspace(0, 0.12, 12001)
    dt = t[1] - t[0]
    vrect = 10.0 * np.abs(np.sin(2 * np.pi * 50 * t))
    L, R = 0.1, 10.0
    i = np.zeros_like(t)
    for k in range(1, len(t)):
        i[k] = i[k - 1] + dt * (vrect[k - 1] - R * i[k - 1]) / L
    mask = t >= 0.04
    tm = t[mask] * 1e3
    axv.plot(tm, vrect[mask], color=GREY, ls=":", lw=1.0, label="整流输出 $v_{rect}$")
    axv.plot(tm, R * i[mask], color=PRIMARY, lw=1.8, label="输出电压 $v_o$")
    axv.axhline(np.mean(R * i[mask]), color=SECONDARY, ls="--", lw=1.0)
    axv.text(0.03, 0.96, "电感把电流拉平，输出电压接近平均值", transform=axv.transAxes,
             va="top", fontsize=8.5, color="#333333")
    axv.set_ylabel("电压 (V)")
    axv.set_ylim(0, 12.5)
    axv.set_title("电感滤波：先稳电流，再稳电压", fontsize=10)
    axv.grid(True, ls="--")
    axv.legend(loc="upper right", frameon=False, fontsize=8)
    axv.tick_params(labelbottom=False)

    axi.plot(tm, i[mask], color=SECONDARY, lw=1.8, label="电感电流 $i_L$")
    axi.axhline(np.mean(i[mask]), color=GREY, ls="--", lw=1.0)
    axi.set_xlabel("时间 (ms)")
    axi.set_ylabel("电流 (A)")
    axi.grid(True, ls="--")
    axi.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-l-filter", output_dir)


def _diode_bridge_filter_example(output_dir: Path | None) -> Path:
    """算一遍配图：220 V/50 Hz 桥式整流，Vm≈311 V，未滤波平均≈197 V；加 470 μF 后纹波≈10.6 V。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.2, 4.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.25], height_ratios=[1.0, 1.0])
    axc = fig.add_subplot(gs[:, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 1], sharex=ax1)
    circuit(axc, _bridge_filter_circuit, fontsize=9)
    axc.set_title("220 V 桥式整流 + 470 $\\mu$F 电容滤波", fontsize=10)

    theta = np.linspace(0, 4 * np.pi, 1600)
    x = theta / np.pi
    vin = 311.0 * np.sin(theta)
    vrect = np.maximum(np.abs(vin) - 1.4, 0.0)
    ax1.plot(x, vin, color=GREY, ls=":", lw=1.0, label="输入交流")
    ax1.plot(x, vrect, color=SECONDARY, lw=1.6, label="桥式整流输出（未滤波）")
    ax1.axhline(197.0, color=PRIMARY, ls="--", lw=1.0)
    ax1.text(0.05, 325, "$V_m\\approx311$ V", fontsize=8.5, color=GREY)
    ax1.text(2.05, 205, "未滤波平均 $\\approx197$ V", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(0, 4)
    ax1.set_ylim(-340, 370)
    ax1.set_ylabel("电压 (V)")
    ax1.set_title("整流输出：平均值约 197 V", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.tick_params(labelbottom=False)

    vpeak = 311.0 - 1.4
    ripple = 0.5 / (2 * 50 * 470e-6)
    phase = np.mod(theta, np.pi)
    vo = vpeak - ripple * phase / np.pi
    ax2.plot(x, vo, color=PRIMARY, lw=1.8, label="电容滤波输出 $v_o$")
    ax2.axhline(vpeak - ripple / 2, color=GREY, ls=":", lw=0.9)
    ax2.annotate("纹波 $\\Delta V\\approx10.6$ V", xy=(2.5, vpeak - ripple / 2), xytext=(1.1, 296),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.05, 315, "峰值约 310 V", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(288, 318)
    ax2.set_xticks([0, 1, 2, 3, 4], ["0", "$\\pi$", "$2\\pi$", "$3\\pi$", "$4\\pi$"])
    ax2.set_xlabel("相位 $\\omega t/\\pi$")
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("加电容后：纹波 $\\Delta V=I_L/(2fC)\\approx10.6$ V", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "2.2", "diode-bridge-filter-example", output_dir)


def _schottky_barrier(output_dir: Path | None) -> Path:
    """肖特基势垒 vs PN 结剖面：多子导电、无少子存储，因此开关快、压降小。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.0, 1.0])

    # (a) PN 结
    ax1.add_patch(mp.Rectangle((0, 0), 2.0, 2.0, facecolor="#FBE3E3", edgecolor="#666666", lw=0.8))
    ax1.add_patch(mp.Rectangle((2.0, 0), 1.0, 2.0, facecolor="#EEEEEE", edgecolor="#666666", lw=0.8, hatch="//"))
    ax1.add_patch(mp.Rectangle((3.0, 0), 2.0, 2.0, facecolor="#E3EEFB", edgecolor="#666666", lw=0.8))
    ax1.text(1.0, 1.75, "P 区", ha="center", fontsize=9)
    ax1.text(2.5, 1.75, "耗尽层", ha="center", fontsize=8)
    ax1.text(4.0, 1.75, "N 区", ha="center", fontsize=9)
    for x in (0.45, 0.95, 1.45):
        ax1.plot([x], [1.25], "o", mfc="white", mec=SECONDARY, ms=7, mew=1.3)
    for x in (3.5, 4.0, 4.5):
        ax1.plot([x], [1.25], "o", color=PRIMARY, ms=7)
    arrow(ax1, (0.5, 0.75), (4.5, 0.75), text="正向注入的少子会被存储", color=SECONDARY, lw=1.3,
          text_offset=(0, 0.18), fontsize=8)
    ax1.text(2.5, -0.35, "反偏时先抽走少子 $\\to$ 反向恢复慢", ha="center", fontsize=8.5, color="#333333")
    ax1.text(2.5, -0.75, "导通压降约 0.7 V", ha="center", fontsize=8.5, color="#333333")
    ax1.set_xlim(-0.2, 5.2)
    ax1.set_ylim(-1.0, 2.4)
    ax1.axis("off")
    ax1.set_title("(a) PN 结：少子存储，开关较慢", fontsize=10)

    # (b) 肖特基
    ax2.add_patch(mp.Rectangle((0, 0), 1.4, 2.0, facecolor="#D9D9D9", edgecolor="#666666", lw=0.8))
    ax2.add_patch(mp.Rectangle((1.4, 0), 1.0, 2.0, facecolor="#EEEEEE", edgecolor="#666666", lw=0.8, hatch="//"))
    ax2.add_patch(mp.Rectangle((2.4, 0), 2.6, 2.0, facecolor="#E3EEFB", edgecolor="#666666", lw=0.8))
    ax2.text(0.7, 1.75, "金属", ha="center", fontsize=9)
    ax2.text(1.9, 1.75, "势垒", ha="center", fontsize=8)
    ax2.text(3.7, 1.75, "N 型半导体", ha="center", fontsize=9)
    for x in (2.9, 3.5, 4.1, 4.7):
        ax2.plot([x], [1.25], "o", color=PRIMARY, ms=7)
    arrow(ax2, (4.6, 0.75), (0.6, 0.75), text="多数载流子（电子）直接通过", color=PRIMARY, lw=1.3,
          text_offset=(0, 0.18), fontsize=8)
    ax2.text(2.5, -0.35, "无少子存储 $\\to$ 开关快", ha="center", fontsize=8.5, color="#333333")
    ax2.text(2.5, -0.75, "导通压降约 0.3~0.4 V", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(-0.2, 5.2)
    ax2.set_ylim(-1.0, 2.4)
    ax2.axis("off")
    ax2.set_title("(b) 金属-N 接触：多子导电，开关快", fontsize=10)
    return save(fig, "2.2", "schottky-barrier", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _diode_overview(output_dir),
        _diode_models(output_dir),
        _diode_piecewise(output_dir),
        _diode_temperature(output_dir),
        _diode_rectifiers(output_dir),
        _diode_center_tap(output_dir),
        _diode_clipper(output_dir),
        _diode_clamper(output_dir),
        _diode_led(output_dir),
        _diode_varactor(output_dir),
        _diode_l_filter(output_dir),
        _diode_bridge_filter_example(output_dir),
        _schottky_barrier(output_dir),
    ]
