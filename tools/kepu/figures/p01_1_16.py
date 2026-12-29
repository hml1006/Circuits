"""1.16 交流电：峰值与有效值、R/L/C 的电流相位。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.16"]


def _rms_phasor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Arc, FancyArrowPatch

    fig, (ax_w, ax_p) = plt.subplots(1, 2, figsize=(9.4, 3.9))

    # 左：220 V 市电的峰值、有效值与平均值。
    f = 50.0
    t_ms = np.linspace(0.0, 40.0, 1200)
    peak = 311.0
    wave = peak * np.sin(2 * np.pi * f * t_ms * 1e-3)
    ax_w.plot(t_ms, wave, color=PRIMARY, label="$u(t)=311\\sin\\omega t$")
    ax_w.axhline(peak, color=SECONDARY, ls="--", lw=1.2)
    ax_w.axhline(-peak, color=SECONDARY, ls="--", lw=1.2)
    ax_w.axhline(220.0, color=ACCENT, ls="--", lw=1.2)
    ax_w.axhline(-220.0, color=ACCENT, ls="--", lw=1.2)
    ax_w.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_w.text(41.0, peak, "峰值 311 V", color=SECONDARY, va="center", fontsize=9,
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
    ax_w.text(41.0, 220.0, "有效值 220 V", color=ACCENT, va="center", fontsize=9,
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
    ax_w.fill_between(t_ms, -220.0, 220.0, color=ACCENT, alpha=0.07)
    ax_w.set_xlim(0, 68)
    ax_w.set_ylim(-380, 380)
    ax_w.set_xlabel("时间 $t$ (ms)")
    ax_w.set_ylabel("电压 $u$ (V)")
    ax_w.set_title("220 V 市电：峰值 311 V，有效值 220 V")
    ax_w.grid(True, linestyle="--")
    ax_w.legend(loc="lower right", fontsize=9)

    # 右：同一电压相量下，R/L/C 电流的相位。
    ax_p.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_p.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_p.add_patch(FancyArrowPatch((0, 0), (1.0, 0), arrowstyle="->", color=PRIMARY, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.72, 0), arrowstyle="->", color=ACCENT, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.0, -0.72), arrowstyle="->", color=SECONDARY, lw=2.0,
                                   mutation_scale=13))
    ax_p.add_patch(FancyArrowPatch((0, 0), (0.0, 0.72), arrowstyle="->", color=OKABE_ITO["orange"],
                                   lw=2.0, mutation_scale=13))
    ax_p.add_patch(Arc((0, 0), 0.62, 0.62, theta1=-90, theta2=0, color=SECONDARY, lw=1.0))
    ax_p.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=90, color=OKABE_ITO["orange"], lw=1.0))
    ax_p.text(1.04, 0.14, "$U$", color=PRIMARY, fontsize=12)
    ax_p.text(0.42, -0.16, "$I_R$（同相）", color=ACCENT, fontsize=9)
    ax_p.text(0.10, -0.92, "$I_L$（滞后 90°）", color=SECONDARY, fontsize=9)
    ax_p.text(0.10, 0.86, "$I_C$（超前 90°）", color=OKABE_ITO["orange"], fontsize=9)
    ax_p.set_xlim(-0.25, 1.3)
    ax_p.set_ylim(-1.05, 1.05)
    ax_p.set_aspect("equal")
    ax_p.set_xlabel("实轴（与电压同相）")
    ax_p.set_ylabel("虚轴（正交分量）")
    ax_p.set_title("同一电压下：电感电流滞后，电容电流超前")
    ax_p.grid(True, linestyle="--")

    fig.suptitle("交流电的两种读法：波形上的有效值，相量图上的相位")
    fig.tight_layout()
    return save_svg(fig, "1.16", "ac-rms-phasor", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.16）：相量图与公式配图
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, panel_grid, save


def _generator(output_dir: Path | None) -> Path:
    """线圈三个位置（0°、45°、90°）与磁通、电动势波形同步标注。"""
    from matplotlib.patches import Arc

    fig, (ax_c, ax_f, ax_e) = panel_grid(
        3, width=3.1, height=3.2, gridspec_kw={"width_ratios": [1.0, 1.15, 1.15]}
    )

    th = np.linspace(0, 2 * np.pi, 300)
    ax_c.plot(np.cos(th), np.sin(th), color=GREY, lw=1.0)
    ax_c.axhline(0, color=GREY, lw=0.8, ls="--")
    ax_c.axvline(0, color=GREY, lw=0.8, ls="--")
    for deg, lab, c in ((0.0, "中性面", PRIMARY), (45.0, "45°", ACCENT), (90.0, "垂直中性面", SECONDARY)):
        rad = np.deg2rad(deg)
        ax_c.annotate("", xy=(np.cos(rad), np.sin(rad)), xytext=(0, 0),
                      arrowprops=dict(arrowstyle="->", color=c, lw=1.8))
        ax_c.text(1.2 * np.cos(rad), 1.2 * np.sin(rad), lab, color=c, fontsize=8.5,
                  ha="center", va="center")
    ax_c.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=45, color=GREY, lw=0.9))
    ax_c.set_xlim(-1.7, 1.7)
    ax_c.set_ylim(-1.4, 1.7)
    ax_c.set_aspect("equal")
    ax_c.axis("off")
    ax_c.set_title("线圈相对中性面的转角", fontsize=10)

    deg = np.linspace(0, 360, 600)
    for ax, y, color, ylab, title in (
        (ax_f, np.cos(np.deg2rad(deg)), PRIMARY, "$\\Phi/\\Phi_m$", "磁通：$\\Phi=\\Phi_m\\cos\\omega t$"),
        (ax_e, np.sin(np.deg2rad(deg)), SECONDARY, "$e/E_m$", "电动势：$e=E_m\\sin\\omega t$"),
    ):
        ax.plot(deg, y, color=color, lw=1.8)
        ax.axhline(0, color=GREY, lw=0.8)
        for d, c in ((0, PRIMARY), (45, ACCENT), (90, SECONDARY)):
            ax.axvline(d, color=c, ls=":", lw=1.0)
        ax.set_xlim(0, 360)
        ax.set_ylim(-1.25, 1.35)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.set_xlabel("转角 $\\omega t$ (°)")
        ax.set_ylabel(ylab)
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=10)

    for d in (0, 45, 90):
        ax_f.plot([d], [np.cos(np.deg2rad(d))], "o", color=PRIMARY, ms=5)
        ax_e.plot([d], [np.sin(np.deg2rad(d))], "o", color=SECONDARY, ms=5)
    ax_f.text(6, 1.15, "0°：最大", color=PRIMARY, fontsize=8.5)
    ax_f.text(47, 0.78, "0.71", color=ACCENT, fontsize=8.5)
    ax_f.text(94, 0.12, "0", color=SECONDARY, fontsize=8.5)
    ax_e.text(6, 0.1, "0°：0", color=PRIMARY, fontsize=8.5)
    ax_e.text(47, 0.78, "0.71", color=ACCENT, fontsize=8.5)
    ax_e.text(94, 1.15, "90°：最大", color=SECONDARY, fontsize=8.5)

    fig.suptitle("线圈转一圈：磁通按余弦变化，电动势按正弦变化", fontsize=11)
    return save(fig, "1.16", "ac-generator", output_dir)


def _peak_rms_avg(output_dir: Path | None) -> Path:
    """220 V 市电：峰值 311 V、有效值 220 V、半周平均值 2*311/pi 约 198 V。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    f = 50.0
    t_ms = np.linspace(0.0, 40.0, 1200)
    peak = 311.0
    rms = peak / np.sqrt(2)
    avg = 2 * peak / np.pi
    wave = peak * np.sin(2 * np.pi * f * t_ms * 1e-3)
    ax.plot(t_ms, wave, color=PRIMARY, lw=1.8, label="$u(t)=311\\sin\\omega t$")
    ax.fill_between(t_ms, 0, wave, where=(wave > 0), color=PRIMARY, alpha=0.10, lw=0)
    ax.axhline(peak, color=SECONDARY, ls="--", lw=1.2)
    ax.axhline(rms, color=ACCENT, ls="--", lw=1.2)
    ax.axhline(avg, color=ORANGE, ls="-.", lw=1.2)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.annotate("峰值 311 V", xy=(40, peak), xytext=(44, 330), color=SECONDARY, fontsize=9,
                va="center", arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("有效值 220 V", xy=(40, rms), xytext=(44, 235), color=ACCENT, fontsize=9,
                va="center", arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.annotate("半周平均 198 V", xy=(40, avg), xytext=(44, 140), color=ORANGE, fontsize=9,
                va="center", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(0, 68)
    ax.set_ylim(-360, 360)
    ax.set_xlabel("时间 $t$ (ms)")
    ax.set_ylabel("电压 $u$ (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", fontsize=9, frameon=False)
    ax.set_title("220 V 市电的三条刻度线：峰值、有效值、半周平均值", fontsize=10)
    return save(fig, "1.16", "ac-peak-rms-avg", output_dir)


def _xl_xc(output_dir: Path | None) -> Path:
    """L=0.1 H、C=10 μF：感抗与容抗随频率变化，交点即谐振频率约 159 Hz。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    L, C = 0.1, 10e-6
    f = np.linspace(40, 400, 600)
    xl = 2 * np.pi * f * L
    xc = 1 / (2 * np.pi * f * C)
    f0 = 1 / (2 * np.pi * np.sqrt(L * C))
    x0 = 2 * np.pi * f0 * L
    ax.plot(f, xl, color=SECONDARY, lw=2.0, label="感抗 $X_L=2\\pi fL$（随频率升高）")
    ax.plot(f, xc, color=PRIMARY, lw=2.0, label="容抗 $X_C=1/(2\\pi fC)$（随频率降低）")
    ax.plot([f0], [x0], "o", color=ORANGE, ms=7, zorder=5)
    ax.axvline(f0, color=ORANGE, ls="--", lw=1.0)
    ax.axhline(x0, color=ORANGE, ls=":", lw=1.0)
    ax.annotate("交点：$X_L=X_C$，$f_0$ 约 159 Hz\n取 $L$=0.1 H、$C$=10 μF，此处电抗 100 Ω",
                xy=(f0, x0), xytext=(200, 270), fontsize=9, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(40, 400)
    ax.set_ylim(0, 420)
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("电抗 (Ω)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("感抗随频率线性升高，容抗随频率成反比下降", fontsize=10)
    return save(fig, "1.16", "ac-xl-xc-freq", output_dir)


def _phasor_rlc(output_dir: Path | None) -> Path:
    """R=40 Ω、XL=100 Ω、XC=70 Ω、I=1 A：UR=40 V、UL=100 V、UC=70 V、U=50 V、phi=36.9°。"""
    from matplotlib.patches import Arc

    fig, (ax,) = panel_grid(1, width=5.6, height=4.6)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)

    def vec(xy, color, lw=2.0):
        ax.annotate("", xy=xy, xytext=(0, 0),
                    arrowprops=dict(arrowstyle="->", color=color, lw=lw))

    vec((40, 0), PRIMARY)
    vec((0, 100), SECONDARY)
    vec((0, -70), ACCENT)
    vec((40, 30), PURPLE)
    ax.annotate("", xy=(28, -24), xytext=(0, -24),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax.text(14, -35, "$I$（参考相量，取 0°）", ha="center", fontsize=9, color="#333333")
    ax.plot([40, 40], [0, 30], ls="--", color=ORANGE, lw=1.0)
    ax.plot([0, 40], [30, 30], ls="--", color=ORANGE, lw=1.0)
    phi_deg = np.degrees(np.arctan2(30, 40))
    ax.add_patch(Arc((0, 0), 34, 34, theta1=0, theta2=phi_deg, color=ORANGE, lw=1.2))
    ax.text(22, 4, "$\\varphi=%.1f$°" % phi_deg, fontsize=9, color=ORANGE)
    ax.text(20, -12, "$U_R=40$ V", ha="center", fontsize=9, color=PRIMARY)
    ax.text(4, 93, "$U_L=100$ V", fontsize=9, color=SECONDARY)
    ax.text(4, -84, "$U_C=70$ V", fontsize=9, color=ACCENT)
    ax.text(44, 34, "$U=50$ V", fontsize=9, color=PURPLE)
    ax.text(43, 14, "$U_L-U_C=30$ V", fontsize=8.5, color=ORANGE, rotation=90, va="center")
    ax.text(-23, 126, "取 $I$=1 A：$R$=40 Ω\n$X_L$=100 Ω，$X_C$=70 Ω",
            fontsize=8.5, color="#555555", va="top")
    ax.set_xlim(-25, 115)
    ax.set_ylim(-105, 130)
    ax.set_aspect("equal")
    ax.set_xlabel("实部（与电流同相）")
    ax.set_ylabel("虚部（超前电流 90°）")
    ax.grid(True, ls=":")
    ax.set_title("RLC 串联相量图：$U_R$、$U_L$、$U_C$ 合成总电压 $U$", fontsize=10)
    return save(fig, "1.16", "ac-phasor-rlc", output_dir)


def _power_triangle(output_dir: Path | None) -> Path:
    """功率三角形：P=3 kW、Q=4 kvar、S=5 kVA，cos phi=0.6、phi 约 53.1°。"""
    from matplotlib.patches import Arc, Polygon

    fig, (ax,) = panel_grid(1, width=5.4, height=4.2)
    P, Q = 3.0, 4.0
    S = np.hypot(P, Q)
    phi = np.degrees(np.arctan2(Q, P))
    ax.add_patch(Polygon([(0, 0), (P, 0), (P, Q)], closed=True, facecolor=SKY, alpha=0.12, lw=0))
    ax.annotate("", xy=(P, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=(P, Q), xytext=(P, 0),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.annotate("", xy=(P, Q), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0))
    ax.add_patch(Arc((0, 0), 1.4, 1.4, theta1=0, theta2=phi, color=ORANGE, lw=1.2))
    ax.text(1.0, 0.42, "$\\varphi$", fontsize=12, color=ORANGE)
    ax.text(P / 2, -0.34, "有功 $P=3$ kW", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(P + 0.16, Q / 2, "无功 $Q=4$ kvar", va="center", fontsize=9.5, color=SECONDARY)
    ax.text(P * 0.42, Q * 0.64, "视在 $S=5$ kVA", fontsize=9.5, color=ACCENT)
    ax.text(-0.15, 4.35, "功率因数 $\\cos\\varphi=P/S=0.6$，$\\varphi=%.1f$°" % phi,
            fontsize=9.5, color="#333333")
    ax.set_xlim(-0.4, 5.4)
    ax.set_ylim(-0.8, 4.8)
    ax.set_aspect("equal")
    ax.set_xlabel("有功功率 (kW)")
    ax.set_ylabel("无功功率 (kvar)")
    ax.grid(True, ls=":")
    ax.set_title("功率三角形：有功、无功合成视在功率", fontsize=10)
    return save(fig, "1.16", "ac-power-triangle", output_dir)


def _pfc_phasor(output_dir: Path | None) -> Path:
    """P=2.2 kW、U=220 V：补偿前 I1=16.7 A（cos phi1=0.6），补偿后 I2=11.1 A（cos phi2=0.9），IC 约 8.5 A。"""
    from matplotlib.patches import Arc

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=4.0)

    def draw_base(ax, title):
        ax.axhline(0, color=GREY, lw=0.8)
        ax.axvline(0, color=GREY, lw=0.8)
        ax.annotate("", xy=(8.0, 0), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
        ax.text(8.2, 0.6, "$U$", color=PRIMARY, fontsize=11)
        ax.set_xlim(-1.5, 15.5)
        ax.set_ylim(-15.5, 10.5)
        ax.set_aspect("equal")
        ax.set_xlabel("与电压同相（有功分量）")
        ax.set_ylabel("滞后 / 超前（A）")
        ax.grid(True, ls=":")
        ax.set_title(title, fontsize=10)

    draw_base(ax1, "补偿前：$\\cos\\varphi_1=0.6$，$I_1=16.7$ A")
    ax1.annotate("", xy=(10.0, -13.33), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.plot([10.0, 10.0], [0, -13.33], ls="--", color=GREY, lw=0.9)
    ax1.plot([0, 10.0], [-13.33, -13.33], ls=":", color=GREY, lw=0.9)
    ax1.add_patch(Arc((0, 0), 6.0, 6.0, theta1=-53.13, theta2=0, color=ORANGE, lw=1.1))
    ax1.text(4.4, -1.6, "$\\varphi_1$", fontsize=10, color=ORANGE)
    ax1.text(10.4, -14.4, "$I_1=16.7$ A", color=SECONDARY, fontsize=9, va="top")
    ax1.text(0.2, -12.4, "$I_1\\sin\\varphi_1$ 约 13.3 A", color="#555555", fontsize=8.5)

    draw_base(ax2, "补偿后：$\\cos\\varphi_2=0.9$，$I_2=11.1$ A")
    ax2.annotate("", xy=(10.0, -13.33), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2, linestyle="--"))
    ax2.annotate("", xy=(10.0, -4.84), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2.0))
    ax2.annotate("", xy=(0, 8.49), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.8))
    ax2.plot([10.0, 10.0], [0, -4.84], ls="--", color=GREY, lw=0.9)
    ax2.plot([0, 10.0], [-4.84, -4.84], ls=":", color=GREY, lw=0.9)
    ax2.add_patch(Arc((0, 0), 6.0, 6.0, theta1=-25.84, theta2=0, color=ORANGE, lw=1.1))
    ax2.text(4.6, -1.1, "$\\varphi_2$", fontsize=10, color=ORANGE)
    ax2.text(10.4, -4.9, "$I_2=11.1$ A", color=ACCENT, fontsize=9)
    ax2.text(10.4, -13.0, "原 $I_1$", color=GREY, fontsize=8.5)
    ax2.text(0.3, 8.9, "$I_C$ 约 8.5 A（超前 90°）", color=PURPLE, fontsize=8.5)

    fig.suptitle("并联电容补偿：总电流变小，滞后角从 53° 降到 26°", fontsize=11)
    return save(fig, "1.16", "ac-pfc-phasor", output_dir)


def _three_phase_y(output_dir: Path | None) -> Path:
    """Y 接：相电压 220 V 互差 120°，线电压 U_AB = U_A - U_B 约 381 V，超前 U_A 30°。"""
    from matplotlib.patches import Arc, Circle

    fig, (ax_s, ax_p) = panel_grid(2, width=4.2, height=4.0)

    ends = {"A": (0.0, 1.8), "B": (-1.56, -0.9), "C": (1.56, -0.9)}
    for name, (x, y) in ends.items():
        ax_s.plot([0, x], [0, y], color="#333333", lw=1.4)
        mid = (x * 0.55, y * 0.55)
        ax_s.add_patch(Circle(mid, 0.24, fill=False, edgecolor=PRIMARY, lw=1.4))
        ax_s.text(mid[0] + 0.34, mid[1], "$U_%s$" % name, fontsize=9, color=PRIMARY, va="center")
        ax_s.text(x * 1.12, y * 1.12, name, fontsize=10, ha="center", va="center")
    ax_s.plot([0], [0], "o", color="#333333", ms=5)
    ax_s.text(0.12, -0.24, "N（中性点）", fontsize=8.5, color="#555555")
    ax_s.text(0, -1.55, "线电压 $U_{AB}$ 接在 A、B 两端\n$U_L=\\sqrt{3}U_P$，$I_L=I_P$",
              ha="center", fontsize=9, color="#333333")
    ax_s.set_xlim(-2.1, 2.1)
    ax_s.set_ylim(-2.0, 2.2)
    ax_s.set_aspect("equal")
    ax_s.axis("off")
    ax_s.set_title("星形（Y）连接：三相绕组共用一个中性点", fontsize=10)

    UP = 220.0
    ang = {"A": 0.0, "B": -120.0, "C": 120.0}
    colors = {"A": PRIMARY, "B": SECONDARY, "C": ACCENT}
    vecs = {name: (UP * np.cos(np.deg2rad(deg)), UP * np.sin(np.deg2rad(deg)))
            for name, deg in ang.items()}
    ax_p.axhline(0, color=GREY, lw=0.8)
    ax_p.axvline(0, color=GREY, lw=0.8)
    for name in ("A", "B", "C"):
        x, y = vecs[name]
        ax_p.annotate("", xy=(x, y), xytext=(0, 0),
                      arrowprops=dict(arrowstyle="->", color=colors[name], lw=1.8))
    ax_p.text(232, -14, "$U_A=220$ V", color=PRIMARY, fontsize=9)
    ax_p.text(-205, -228, "$U_B$", color=SECONDARY, fontsize=9)
    ax_p.text(-205, 205, "$U_C$", color=ACCENT, fontsize=9)
    uab = (vecs["A"][0] - vecs["B"][0], vecs["A"][1] - vecs["B"][1])
    ax_p.annotate("", xy=uab, xytext=vecs["A"],
                  arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4, linestyle="--"))
    ax_p.text(292, 100, "$-U_B$", color=GREY, fontsize=8.5)
    ax_p.annotate("", xy=uab, xytext=(0, 0),
                  arrowprops=dict(arrowstyle="->", color=PURPLE, lw=2.0))
    ax_p.text(365, 215, "$U_{AB}$\n$=\\sqrt{3}U_P$ 约 381 V", color=PURPLE, fontsize=9, ha="center")
    ax_p.add_patch(Arc((0, 0), 120, 120, theta1=0, theta2=30, color=ORANGE, lw=1.1))
    ax_p.text(78, 12, "30°", fontsize=8.5, color=ORANGE)
    ax_p.text(-240, -300, "$U_{AB}$ 超前 $U_A$ 30°，大小为相电压的 $\\sqrt{3}$ 倍",
              fontsize=8.5, color="#555555")
    ax_p.set_xlim(-280, 520)
    ax_p.set_ylim(-340, 300)
    ax_p.set_aspect("equal")
    ax_p.set_xlabel("实部 (V)")
    ax_p.set_ylabel("虚部 (V)")
    ax_p.grid(True, ls=":")
    ax_p.set_title("相电压与线电压：$U_{AB}=U_A-U_B$", fontsize=10)
    return save(fig, "1.16", "ac-three-phase-y", output_dir)


def _pfc_example(output_dir: Path | None) -> Path:
    """算例：P=2.2 kW、U=220 V、cos phi 0.6 -> 0.9，C 约 123 μF；电流 16.7 A -> 11.1 A，线损约降到 44%。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.6, height=3.4)
    labels = ["补偿前", "补偿后"]
    colors = [SECONDARY, ACCENT]

    currents = [16.7, 11.1]
    bars = ax1.bar(labels, currents, color=colors, width=0.55)
    for b, v in zip(bars, currents):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.4, "%.1f A" % v, ha="center", fontsize=9.5)
    ax1.set_ylim(0, 21)
    ax1.set_ylabel("线路电流 (A)")
    ax1.set_title("同样 2.2 kW，电流从 16.7 A 降到 11.1 A", fontsize=10)
    ax1.grid(True, axis="y", ls="--")
    ax1.text(0.5, 18.6, "下降约 33%", ha="center", fontsize=9, color=ACCENT)

    loss = [100.0, 100.0 * (11.1 / 16.7) ** 2]
    bars2 = ax2.bar(labels, loss, color=colors, width=0.55)
    for b, v in zip(bars2, loss):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.5, "%.0f%%" % v, ha="center", fontsize=9.5)
    ax2.set_ylim(0, 125)
    ax2.set_ylabel("线路损耗（补偿前 = 100%）")
    ax2.set_title("损耗与电流平方成正比：约降到 44%", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.text(0.5, 112, "补偿电容 C 约 123 μF", ha="center", fontsize=9, color="#555555")

    fig.suptitle("算一遍：功率因数从 0.6 提到 0.9", fontsize=11)
    return save(fig, "1.16", "ac-pfc-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _rms_phasor(output_dir),
        _generator(output_dir),
        _peak_rms_avg(output_dir),
        _xl_xc(output_dir),
        _phasor_rlc(output_dir),
        _power_triangle(output_dir),
        _pfc_phasor(output_dir),
        _three_phase_y(output_dir),
        _pfc_example(output_dir),
    ]
