"""1.26 正弦稳态：相量、阻抗与功率三角形。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.26"]

THETA = np.deg2rad(53.13)


def _arrow(ax, start, end, color, label, label_xy, lw=2.0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", color=color,
                                 lw=lw, mutation_scale=14))
    ax.text(*label_xy, label, color=color, fontsize=10)


def _panel_phasor(ax):
    ax.set_xlim(-2.2, 3.2)
    ax.set_ylim(-2.6, 2.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（a）相量：长度与夹角", fontsize=11, pad=8)

    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.9)
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=-53, theta2=0,
                     color=OKABE_ITO["grey"], lw=1.0, ls="--"))
    _arrow(ax, (0, 0), (2.4, 0), SECONDARY, "$\\dot U=220\\angle0^\\circ$", (0.7, 0.18))
    _arrow(ax, (0, 0), (0.72, -0.96), PRIMARY, "$\\dot I=22\\angle-53.1^\\circ$", (-0.9, -1.35))
    ax.text(1.1, -0.45, "$\\theta=53.1^\\circ$", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(0, -2.95, "电流滞后电压，夹角即功率因数角", ha="center", fontsize=8.5,
            color=OKABE_ITO["grey"])


def _panel_impedance(ax):
    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.5, 9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（b）阻抗：邻边 $R$、对边 $X$", fontsize=11, pad=8)

    ax.plot([0, 6], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([6, 6], [0, 8], color=ACCENT, lw=2.4)
    ax.plot([0, 6], [0, 8], color=PRIMARY, lw=2.4)
    ax.text(3.0, -0.55, "$R=6\\,\\Omega$", ha="center", fontsize=10, color=SECONDARY)
    ax.text(6.3, 4.0, "$X=8\\,\\Omega$", fontsize=10, color=ACCENT)
    ax.text(2.0, 4.4, "$|Z|=10\\,\\Omega$", fontsize=10, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 3.2, 3.2, theta1=0, theta2=53.13,
                     color=OKABE_ITO["grey"], lw=1.1))
    ax.text(1.7, 0.55, "$53.1^\\circ$", fontsize=9, color=OKABE_ITO["grey"])


def _panel_power(ax):
    ax.set_xlim(-0.5, 6.2)
    ax.set_ylim(-0.5, 5.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("（c）功率：邻边 $P$、对边 $Q$", fontsize=11, pad=8)

    ax.plot([0, 3.0], [0, 0], color=SECONDARY, lw=2.4)
    ax.plot([3.0, 3.0], [0, 4.0], color=ACCENT, lw=2.4)
    ax.plot([0, 3.0], [0, 4.0], color=PRIMARY, lw=2.4)
    ax.text(1.5, -0.55, "$P=2904$ W", ha="center", fontsize=9, color=SECONDARY)
    ax.text(3.2, 2.0, "$Q=3872$ var", fontsize=9, color=ACCENT)
    ax.text(0.1, 2.9, "$S=4840$ VA", fontsize=9, color=PRIMARY)
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=0, theta2=53.13,
                     color=OKABE_ITO["grey"], lw=1.0))
    ax.text(0.95, 0.4, "$53.1^\\circ$", fontsize=8.5, color=OKABE_ITO["grey"])


def _build(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.4))
    _panel_phasor(axes[0])
    _panel_impedance(axes[1])
    _panel_power(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.26", "phasor-impedance-power", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.26）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, point, save


def _waveform_phase(output_dir: Path | None) -> Path:
    """同频正弦量的相位差：u、i 波形错开 53.13°，50 Hz 下对应 2.95 ms（算一遍 RL 参数）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    w = 2 * np.pi * 50.0
    theta = np.deg2rad(53.13)
    t = np.linspace(0, 0.04, 900)
    ax.plot(t * 1e3, np.cos(w * t), color=PRIMARY, lw=1.9, label=r"$u=311\cos(314t)$ V")
    ax.plot(t * 1e3, np.cos(w * t - theta), color=SECONDARY, lw=1.9,
            label=r"$i=31.1\cos(314t-53.1^\circ)$ A")
    dt = theta / w * 1e3
    ax.axvline(0, color=GREY, ls=":", lw=1.0)
    ax.axvline(dt, color=GREY, ls=":", lw=1.0)
    ax.annotate("", xy=(dt, 1.1), xytext=(0, 1.1),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(dt / 2 + 1.0, 1.14, r"$\Delta t=2.95$ ms", ha="left", fontsize=9, color=ORANGE)
    ax.text(10.0, 1.22, r"相位差 $\theta=53.1^\circ$：电流整体右移", fontsize=9, color="#333333")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0, 40)
    ax.set_ylim(-1.15, 1.45)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("归一化瞬时值（除以各自幅值）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("同频正弦量：电流比电压晚 53.1°（2.95 ms）到达峰值", fontsize=10)
    return save(fig, "1.26", "waveform-phase", output_dir)


def _complex_forms(output_dir: Path | None) -> Path:
    """复数的直角坐标与极坐标写法：取 a=6, b=8 -> |A|=10, 53.13°（与算一遍的 6+j8 一致）。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=4.2)
    a, b = 6.0, 8.0
    th = np.arctan2(b, a)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.annotate("", xy=(a, b), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.plot([a, a], [0, b], ls="--", color=SECONDARY, lw=1.1)
    ax.plot([0, a], [b, b], ls="--", color=GREEN, lw=1.1)
    ax.text(a / 2, -0.8, r"$a=6$（实部）", ha="center", color=SECONDARY, fontsize=9)
    ax.text(a + 0.35, b / 2, r"$b=8$（虚部）", va="center", color=GREEN, fontsize=9)
    ax.text(7.4, 8.4, r"长度角度写法：" "\n" r"$A=|A|\angle\theta=10\angle 53.1^\circ$",
            color=PRIMARY, fontsize=9, va="top")
    ax.text(7.4, 6.2, r"坐标写法：" "\n" r"$A=a+jb=6+j8$", color=PRIMARY, fontsize=9, va="top")
    ax.add_patch(Arc((0, 0), 3.0, 3.0, theta1=0, theta2=np.degrees(th), color=ORANGE, lw=1.2))
    ax.text(1.85, 0.5, r"$\theta=53.1^\circ$", color=ORANGE, fontsize=9)
    ax.plot([a], [b], "o", color=PRIMARY, ms=6)
    ax.text(0.2, 10.3, r"$|A|=\sqrt{a^2+b^2}=10$" "\n" r"$\theta=\arctan(b/a)=53.1^\circ$",
            fontsize=9, color="#333333", va="top")
    ax.set_xlim(-0.8, 14.8)
    ax.set_ylim(-1.5, 10.7)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴")
    ax.set_ylabel("虚轴")
    ax.set_title(r"同一个复数的两种写法：坐标 $(a, b)$ 与长度角度 $(|A|, \theta)$", fontsize=10)
    return save(fig, "1.26", "complex-forms", output_dir)


def _impedance_plane(output_dir: Path | None) -> Path:
    """阻抗复平面：R=6 Ω 在实轴固定，50 Hz 时 X_L=8 Ω；容抗轨迹按对称示意取 -8 Ω。"""
    fig, (ax,) = panel_grid(1, width=6.2, height=5.4)
    R, XL = 6.0, 8.0
    ax.axhline(0, color=GREY, lw=0.9)
    ax.axvline(0, color=GREY, lw=0.9)
    ax.plot([0, R], [0, 0], color=SECONDARY, lw=2.2)
    ax.plot([R], [0], "o", color=SECONDARY, ms=6)
    ax.text(R / 2, -1.7, r"$R=6\,\Omega$（频率无关）", ha="center", color=SECONDARY, fontsize=9)
    ax.plot([R, R], [0, 13], color=ACCENT, lw=1.0, ls=":")
    for y in (4, 8, 12):
        ax.plot([R], [y], "o", color=ACCENT, ms=5)
    ax.annotate("", xy=(R + 0.25, 13), xytext=(R + 0.25, 3),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6))
    ax.text(R + 2.8, 13.0, r"$+j\omega L$：频率升高" "\n" "端点沿虚轴上升",
            color=ACCENT, fontsize=9, va="top")
    for y in (-12, -8, -4):
        ax.plot([R], [y], "s", color=ORANGE, ms=5)
    ax.annotate("", xy=(R + 0.25, -3), xytext=(R + 0.25, -13),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.text(R + 1.0, -13.0, r"$-j/(\omega C)$：频率升高" "\n" "端点向 0 靠近",
            color=ORANGE, fontsize=9, va="bottom")
    ax.annotate("", xy=(R, XL), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(7.2, 8.8, r"$Z=R+jX_L$" "\n" r"$=6+j8=10\angle 53.1^\circ$",
            color=PRIMARY, fontsize=9, va="top")
    ax.add_patch(Arc((0, 0), 3.2, 3.2, theta1=0, theta2=53.13, color=GREY, lw=1.0))
    ax.text(1.95, 0.65, r"$53.1^\circ$", color=GREY, fontsize=9)
    ax.text(-0.6, 14.6, "串联谐振时 $X_L+X_C=0$" "\n" "端点落回实轴，阻抗最小",
            fontsize=8.8, color="#333333", va="top")
    ax.set_xlim(-1.2, 19.0)
    ax.set_ylim(-14.8, 15.2)
    ax.set_aspect("equal")
    ax.set_xlabel(r"实部 $R$ ($\Omega$)")
    ax.set_ylabel(r"虚部 $X$ ($\Omega$)")
    ax.set_title("阻抗的几何图：实部固定，虚部随频率移动", fontsize=10)
    return save(fig, "1.26", "impedance-plane", output_dir)


def _power_compensation(output_dir: Path | None) -> Path:
    """并联电容补偿：P=2904 W、U=220 V，cos 从 0.6 提到 0.9，总电流 22 A -> 14.7 A。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=4.8)
    P, U = 2904.0, 220.0
    th1, th2 = np.deg2rad(53.13), np.deg2rad(25.84)
    I1 = P / (U * np.cos(th1))
    I2 = P / (U * np.cos(th2))
    IC = I1 * np.sin(th1) - I2 * np.sin(th2)
    ax.axhline(0, color=GREY, lw=0.9)
    ax.axvline(0, color=GREY, lw=0.9)
    ax.annotate("", xy=(23.0, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2, ls="--"))
    ax.text(19.0, 0.8, r"$\dot U$ 参考方向", color="#555555", fontsize=9)
    ax.annotate("", xy=(I1 * np.cos(th1), -I1 * np.sin(th1)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(3.2, -12.2, r"$\dot I_L=22$ A" "\n" r"滞后 $53.1^\circ$",
            color=SECONDARY, fontsize=9)
    ax.annotate("", xy=(0.0, IC), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0))
    ax.text(0.6, IC + 0.3, r"$\dot I_C=11.4$ A" "\n" r"超前 $90^\circ$",
            color=ACCENT, fontsize=9, va="bottom")
    ax.annotate("", xy=(I2 * np.cos(th2), -I2 * np.sin(th2)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.2))
    ax.text(14.0, -4.2, r"$\dot I'=14.7$ A" "\n" r"滞后 $25.8^\circ$",
            color=PRIMARY, fontsize=9)
    ax.plot([I1 * np.cos(th1), I1 * np.cos(th1)], [-I1 * np.sin(th1), -I2 * np.sin(th2)],
            ls="--", color=GREY, lw=1.0)
    ax.plot([0, I1 * np.cos(th1)], [IC, -I2 * np.sin(th2)], ls="--", color=GREY, lw=1.0)
    ax.add_patch(Arc((0, 0), 11.0, 11.0, theta1=-53.13, theta2=0, color=GREY, lw=1.0))
    ax.text(5.4, -4.8, r"$\theta_1=53.1^\circ$", color=GREY, fontsize=8.5)
    ax.add_patch(Arc((0, 0), 15.0, 15.0, theta1=-25.84, theta2=0, color=GREY, lw=1.0))
    ax.text(8.4, -1.2, r"$\theta_2=25.8^\circ$", color=GREY, fontsize=8.5)
    ax.set_xlim(-2, 27)
    ax.set_ylim(-20, 15.5)
    ax.set_aspect("equal")
    ax.set_xlabel("同相分量 (A)")
    ax.set_ylabel("正交分量 (A)")
    ax.set_title("并联电容补偿：总电流 22 A -> 14.7 A，功率因数 0.6 -> 0.9", fontsize=10)
    return save(fig, "1.26", "power-compensation", output_dir)


def _rl_example(output_dir: Path | None) -> Path:
    """算一遍 RL 串联：电路、相量除法、瞬时功率 p(t)=2904+4840cos(2ωt-53.13°) W。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.9, height=3.5, width_ratios=[1.0, 1.2, 1.25])

    def rl(d):
        d += elm.SourceSin().up().label(r"$u(t)=220\sqrt{2}\cos(314t)$ V", loc="bottom")
        d += elm.Resistor().right().label(r"$R=6\,\Omega$")
        d += elm.Inductor().right().label(r"$L=25.5$ mH")
        d += elm.Line().down().length(1.0)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax1, rl)
    ax1.set_title("（a）$R$、$L$ 串联接正弦电源", fontsize=9.5)

    ax2.set_xlim(-1.6, 2.8)
    ax2.set_ylim(-2.0, 1.2)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.annotate("", xy=(2.2, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax2.text(0.9, 0.16, r"$\dot U=220\angle 0^\circ$ V", color=SECONDARY, fontsize=8.5)
    ix, iy = 1.2 * np.cos(-THETA), 1.2 * np.sin(-THETA)
    ax2.annotate("", xy=(ix, iy), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax2.text(-0.4, -1.25, r"$\dot I=22\angle -53.1^\circ$ A", color=PRIMARY, fontsize=8.5)
    ax2.add_patch(Arc((0, 0), 1.5, 1.5, theta1=-53.13, theta2=0, color=GREY, lw=1.0))
    ax2.text(0.85, -0.42, r"$53.1^\circ$", color=GREY, fontsize=8.5)
    ax2.text(0.0, -1.85, r"模相除：$220/10=22$" "\n" r"角相减：$0^\circ-53.1^\circ=-53.1^\circ$",
             ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("（b）相量相除：电压除以阻抗", fontsize=9.5)

    t = np.linspace(0, 0.04, 900)
    w = 2 * np.pi * 50.0
    p = 2904 + 4840 * np.cos(2 * w * t - THETA)
    ax3.plot(t * 1e3, p, color=PRIMARY, lw=1.8, label=r"$p(t)=u(t)i(t)$")
    ax3.axhline(2904, color=SECONDARY, ls="--", lw=1.2, label="平均功率 $P=2904$ W")
    ax3.axhline(0, color=GREY, lw=0.8)
    ax3.fill_between(t * 1e3, p, 0, where=(p < 0), color=SECONDARY, alpha=0.18, lw=0)
    ax3.text(16.5, -2200, "负值：电感还回能量", fontsize=8, color=SECONDARY, ha="center")
    ax3.text(5.5, 8800, r"脉动幅值 $S=4840$ VA", fontsize=8.5, color=PRIMARY, ha="center")
    ax3.set_xlim(0, 40)
    ax3.set_ylim(-2600, 10600)
    ax3.set_xlabel("时间 (ms)")
    ax3.set_ylabel("瞬时功率 (W)")
    ax3.grid(True, ls="--")
    ax3.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax3.set_title("（c）瞬时功率围绕平均值脉动", fontsize=9.5)
    return save(fig, "1.26", "rl-example", output_dir)


def _max_power(output_dir: Path | None) -> Path:
    """共轭匹配：取算一遍的 Rs=6 Ω、Xs=8 Ω、Us=220 V；匹配峰值 220^2/(4*6)=2017 W。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.8)
    Us, Rs, Xs = 220.0, 6.0, 8.0
    RL = np.linspace(0.05, 40, 600)
    p_match = Us**2 * RL / ((Rs + RL) ** 2)
    p_plain = Us**2 * RL / ((Rs + RL) ** 2 + Xs**2)
    ax.plot(RL, p_match, color=PRIMARY, lw=2.0, label=r"$X_L=-X_s=-8\,\Omega$（电抗抵消）")
    ax.plot(RL, p_plain, color=SECONDARY, lw=1.8, ls="--", label=r"$X_L=0$（不抵消）")
    pmax = Us**2 / (4 * Rs)
    point(ax, Rs, pmax, r"$R_L=R_s=6\,\Omega$" "\n" r"$P_{L\max}=2017$ W",
          dx=58, dy=16, color=PRIMARY, fontsize=8.8)
    ax.axvline(Rs, color=GREY, ls=":", lw=1.0)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 2550)
    ax.set_xlabel(r"负载电阻 $R_L$ ($\Omega$)")
    ax.set_ylabel(r"负载平均功率 $P_L$ (W)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("共轭匹配：先抵消电抗，再让电阻相等，功率最大", fontsize=10)
    return save(fig, "1.26", "max-power", output_dir)


def _series_resonance(output_dir: Path | None) -> Path:
    """串联谐振电流幅频曲线：I/I0=1/sqrt(1+Q^2(ω/ω0-ω0/ω)^2)，标 Q=5 的 0.707 点与 BW。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    x = np.linspace(0.5, 1.5, 900)
    for Q, c in ((1, GREY), (2, SKY), (5, PRIMARY), (10, SECONDARY)):
        y = 1.0 / np.sqrt(1.0 + Q**2 * (x - 1.0 / x) ** 2)
        ax.plot(x, y, color=c, lw=1.8, label="Q=%d" % Q)
    Q = 5
    xl = (-1 / Q + np.sqrt(1 / Q**2 + 4)) / 2
    xh = (1 / Q + np.sqrt(1 / Q**2 + 4)) / 2
    ax.axhline(1 / np.sqrt(2), color=GREY, ls="--", lw=1.0)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.fill_between([xl, xh], 0, 1 / np.sqrt(2), color=PRIMARY, alpha=0.12, lw=0)
    ax.plot([xl, xh], [1 / np.sqrt(2)] * 2, "o", color=PRIMARY, ms=5)
    ax.text(xh + 0.02, 1 / np.sqrt(2) - 0.09, r"$0.707 I_0$", fontsize=8.5, color="#333333")
    ax.annotate(r"阴影：通频带 $BW=\omega_0/Q$" "\n" r"（Q=5 时宽 $0.2\omega_0$）",
                xy=(0.95, 0.62), xytext=(1.0, 0.12), ha="center", fontsize=8.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(1.02, 1.02, r"$\omega_0$ 处峰最高", fontsize=8.8, color="#333333")
    ax.set_xlim(0.5, 1.5)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel(r"频率比 $\omega/\omega_0$")
    ax.set_ylabel(r"电流比 $I/I_0$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, ncol=2, fontsize=8.5)
    ax.set_title("串联谐振：Q 越大峰越尖、通频带越窄", fontsize=10)
    return save(fig, "1.26", "series-resonance", output_dir)


def _parallel_resonance(output_dir: Path | None) -> Path:
    """串并联谐振阻抗对比：归一化到 R，取 Q=3；串联在 ω0 最小、并联在 ω0 最大。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    x = np.linspace(0.5, 1.5, 900)
    Q = 3.0
    zs = np.sqrt(1 + Q**2 * (x - 1 / x) ** 2)
    zp = 1 / np.sqrt(1 + Q**2 * (x - 1 / x) ** 2)
    ax.plot(x, zs, color=PRIMARY, lw=1.9, label=r"串联 RLC：$|Z|/R$")
    ax.plot(x, zp, color=SECONDARY, lw=1.9, label=r"并联 RLC：$|Z|/R$")
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.axhline(1.0, color=GREY, ls="--", lw=0.9)
    ax.text(1.02, 1.28, r"$\omega_0=1/\sqrt{LC}$", fontsize=9, color="#333333")
    ax.plot([1.0], [1.0], "o", color=GREY, ms=5)
    ax.annotate("串联：谐振点阻抗最小\n（电流最大）", xy=(1.0, 1.0), xytext=(1.06, 1.9),
                fontsize=8.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("并联：谐振点阻抗最大\n（电流最小）", xy=(1.0, 1.0), xytext=(0.53, 0.55),
                fontsize=8.8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0.5, 1.5)
    ax.set_ylim(0, 2.6)
    ax.set_xlabel(r"频率比 $\omega/\omega_0$")
    ax.set_ylabel(r"归一化阻抗模 $|Z|/R$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper center", frameon=False, fontsize=8.5)
    ax.set_title("串并联谐振对比（Q=3）：一个阻抗最小，一个最大", fontsize=10)
    return save(fig, "1.26", "parallel-resonance", output_dir)


def _phasor_flow(output_dir: Path | None) -> Path:
    """正文第 3 节的相量法五步流程。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=10.8, height=2.4)
    steps = [
        "1. 正弦量写相量\n（只留幅值、初相）",
        "2. 元件换阻抗\n$R$、$j\\omega L$、$1/(j\\omega C)$",
        "3. 列 KCL / KVL\n（复数代数方程）",
        "4. 节点法 / 网孔法\n/ 戴维南求解",
        "5. 相量回时域\n写回 $\\cos(\\omega t+\\varphi)$",
    ]
    x0, w, h, y, gap = 0.2, 1.78, 1.05, 0.55, 0.34
    for k, txt in enumerate(steps):
        x = x0 + k * (w + gap)
        color = ORANGE if k in (0, 4) else PRIMARY
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                                    facecolor="#EAF2F8", edgecolor=color, lw=1.4))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8.2, color="#222222")
        if k < len(steps) - 1:
            ax.annotate("", xy=(x + w + gap - 0.03, y + h / 2), xytext=(x + w + 0.03, y + h / 2),
                        arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax.set_xlim(0, x0 * 2 + len(steps) * w + (len(steps) - 1) * gap)
    ax.set_ylim(0.2, 1.9)
    ax.axis("off")
    ax.set_title("相量法五步：把正弦稳态的微分方程换成复数代数方程", fontsize=10)
    return save(fig, "1.26", "phasor-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _build(output_dir),
        _waveform_phase(output_dir),
        _complex_forms(output_dir),
        _impedance_plane(output_dir),
        _power_compensation(output_dir),
        _rl_example(output_dir),
        _max_power(output_dir),
        _series_resonance(output_dir),
        _parallel_resonance(output_dir),
        _phasor_flow(output_dir),
    ]
