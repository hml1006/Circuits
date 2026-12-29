"""2.6 频率响应：波特图与密勒效应。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.6"]


def _bode(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    f = np.logspace(0, 7, 1200)
    fl, fh = 20.0, 1e5
    gain_mid = 40.0
    mag = gain_mid + 20 * np.log10(f / fl) - 20 * np.log10(np.sqrt(1 + (f / fl) ** 2))
    mag -= 20 * np.log10(np.sqrt(1 + (f / fh) ** 2))
    phase = np.degrees(np.arctan(fl / f) - np.arctan(f / fh))

    fig, (ax_m, ax_p) = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True,
                                     gridspec_kw={"height_ratios": [1.35, 1]})

    ax_m.semilogx(f, mag, color=PRIMARY, label="实际幅频")
    ax_m.axhline(gain_mid - 3, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_m.axvline(fl, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_m.axvline(fh, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_m.annotate("下限 $f_L$", xy=(fl, 5), xytext=(22, 5),
                  fontsize=9, color=SECONDARY)
    ax_m.annotate("上限 $f_H$（主极点）", xy=(fh, 12), xytext=(1.3e5, 12),
                  fontsize=9, color=SECONDARY)
    ax_m.annotate("中频区\n$A_{vm}$=40 dB", xy=(1e3, gain_mid), xytext=(1.2e3, 20),
                  fontsize=9, color=PRIMARY)
    ax_m.annotate("-20 dB/十倍频", xy=(2e2, 18), xytext=(2.4e2, 30),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_m.annotate("-20 dB/十倍频", xy=(4e5, 10), xytext=(4.8e5, 28),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_m.set_ylim(-10, 48)
    ax_m.set_ylabel("增益 (dB)")
    ax_m.set_title("共射放大器波特图：中频平坦，两端各有一个极点")
    ax_m.grid(True, which="both", linestyle="--")
    ax_m.legend(loc="lower center", frameon=False, fontsize=8)

    ax_p.semilogx(f, phase, color=ACCENT)
    ax_p.axvline(fl, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_p.axvline(fh, color=SECONDARY, linestyle="--", linewidth=0.9)
    ax_p.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_p.axhline(45, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax_p.axhline(-45, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax_p.annotate("$f_L$ 处约 +45°", xy=(fl, 45), xytext=(22, 72),
                  fontsize=8.5, color=ACCENT)
    ax_p.annotate("$f_H$ 处约 -45°", xy=(fh, -45), xytext=(1.3e5, -72),
                  fontsize=8.5, color=ACCENT)
    ax_p.set_xlim(1, 1e7)
    ax_p.set_ylim(-100, 100)
    ax_p.set_xlabel("频率 $f$ (Hz)")
    ax_p.set_ylabel("相位 (°)")
    ax_p.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.6", "bode-poles", output_dir)


def _miller(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_c, ax_f) = plt.subplots(1, 2, figsize=(10.6, 3.8))

    gain = np.linspace(0, 100, 400)
    cbc = 2.0
    cin = cbc * (1 + gain)
    ax_c.plot(gain, cin, color=PRIMARY)
    ax_c.plot([50], [cbc * 51], "o", color=SECONDARY)
    ax_c.annotate("$|A_v|$=50\n$C_{in}$≈102 pF", xy=(50, 102), xytext=(18, 135),
                  fontsize=9, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax_c.axhline(cbc, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_c.annotate("$C_{b'c}$=2 pF（未放大）", xy=(2, cbc), xytext=(4, 18),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_c.set_xlim(0, 100)
    ax_c.set_ylim(0, 220)
    ax_c.set_xlabel("电压增益 $|A_v|$")
    ax_c.set_ylabel("等效输入电容 $C_{in}$ (pF)")
    ax_c.set_title("(a) 密勒效应：$C_{in}=C_{b'c}(1+|A_v|)$")
    ax_c.grid(True, linestyle="--")

    rs = 1.0  # kΩ
    fh_mhz = 1e3 / (2 * np.pi * rs * cin)  # pF·kΩ -> MHz
    ax_f.semilogy(gain, fh_mhz, color=ACCENT)
    for g, color in ((10, OKABE_ITO["grey"]), (50, SECONDARY), (100, PRIMARY)):
        cin_g = cbc * (1 + g)
        fh_g = 1e3 / (2 * np.pi * rs * cin_g)
        ax_f.plot([g], [fh_g], "o", color=color, markersize=5)
        ax_f.plot([g], [fh_g], "o", color=color, markersize=5)
        if g == 100:
            ax_f.annotate(f"{g}倍 → {fh_g:.1f} MHz", xy=(g, fh_g),
                          xytext=(g - 3, fh_g * 1.6), fontsize=8, color=color,
                          ha="right")
        else:
            ax_f.annotate(f"{g}倍 → {fh_g:.1f} MHz", xy=(g, fh_g),
                          xytext=(g + 3, fh_g * 1.18), fontsize=8, color=color)
    ax_f.set_xlim(0, 100)
    ax_f.set_ylim(0.5, 120)
    ax_f.set_xlabel("电压增益 $|A_v|$")
    ax_f.set_ylabel("上限频率 $f_H$ (MHz)")
    ax_f.set_title("(b) 增益越高，主极点越低\n（$R_s$=1 kΩ）")
    ax_f.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.6", "miller-effect", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.6）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, circuit, panel_grid, save


def _low_freq(output_dir: Path | None) -> Path:
    """低频响应：CE 电路的 C_C、C_E 两个极点合成下限频率。

    取值依据正文近似式 f_L ≈ sqrt(f_L1^2 + f_L2^2)：
    耦合电容极点 f_L1=10 Hz、旁路电容极点 f_L2=50 Hz（旁路电容主导），
    合成 f_L = sqrt(10^2 + 50^2) ≈ 51 Hz；曲线为两个一阶高通幅频相乘。
    """
    import schemdraw.elements as elm

    fig, (ax_c, ax_b) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.0, 1.15])

    def ce(d):
        d += elm.Label().at((0.0, 1.5)).label("$v_i$", loc="left")
        d += elm.Capacitor().at((0.35, 1.5)).to((1.4, 1.5)).label("$C_C$", loc="top", color=ORANGE)
        d += elm.Dot().at((1.4, 1.5))
        d += elm.Resistor().at((1.4, 1.5)).up().to((1.4, 2.9))
        d += elm.Label().at((1.12, 2.2)).label("$R_B$", fontsize=9)
        d += elm.Line().at((1.4, 2.9)).to((3.2, 2.9))
        d += elm.Label().at((3.25, 2.9)).label("$V_{CC}$", loc="right")
        q = d.add(elm.BjtNpn(circle=True).at((2.4, 1.15)))
        d += elm.Line().at((1.4, 1.5)).to(q.absanchors["base"])
        c = q.absanchors["collector"]
        e = q.absanchors["emitter"]
        d += elm.Resistor().at(c).up().to((c[0], 2.9))
        d += elm.Label().at((c[0] - 0.32, 2.25)).label("$R_C$", fontsize=9)
        d += elm.Dot().at((c[0], 2.9))
        d += elm.Line().at(c).to((c[0] + 0.8, c[1]))
        d += elm.Arrow().at((c[0] + 0.8, c[1])).to((c[0] + 1.25, c[1])).label("$v_o$", loc="right")
        d += elm.Dot().at(e)
        d += elm.Line().at(e).to((e[0], 0.4))
        d += elm.Dot().at((e[0], 0.4))
        d += elm.Resistor().at((e[0], 0.4)).down().to((e[0], -0.7)).label("$R_E$", loc="right")
        d += elm.Line().at((e[0], 0.4)).to((e[0] - 0.9, 0.4))
        d += elm.Capacitor().at((e[0] - 0.9, 0.4)).down().to((e[0] - 0.9, -0.7)).label("$C_E$", loc="left", color=ORANGE)
        d += elm.Line().at((e[0] - 0.9, -0.7)).to((e[0], -0.7))
        d += elm.Ground().at((e[0] - 0.45, -0.7))

    circuit(ax_c, ce)
    ax_c.set_title("(a) 共射电路：$C_C$ 与 $C_E$ 决定低频", fontsize=10)

    f = np.logspace(0, 3, 600)
    fl1, fl2 = 10.0, 50.0
    fl = np.sqrt(fl1**2 + fl2**2)
    db1 = -10 * np.log10(1 + (fl1 / f) ** 2)
    db2 = -10 * np.log10(1 + (fl2 / f) ** 2)
    db = db1 + db2
    ax_b.semilogx(f, db1, color=PRIMARY, lw=1.5, ls="--", label="$C_C$ 单独（$f_{L1}$=10 Hz）")
    ax_b.semilogx(f, db2, color=SECONDARY, lw=1.5, ls="--", label="$C_E$ 单独（$f_{L2}$=50 Hz）")
    ax_b.semilogx(f, db, color=GREEN, lw=2.2, label="合成响应")
    ax_b.axhline(-3, color=GREY, ls=":", lw=1.0)
    ax_b.text(1.15, -2.2, "-3 dB", fontsize=8.5, color="#555555")
    for fx, c in ((fl1, PRIMARY), (fl2, SECONDARY), (fl, GREEN)):
        ax_b.axvline(fx, color=c, ls=":", lw=1.0)
    ax_b.plot([fl1], [-3.01], "o", color=PRIMARY, ms=5)
    ax_b.plot([fl2], [-3.01], "o", color=SECONDARY, ms=5)
    ax_b.plot([fl], [-3.09], "o", color=GREEN, ms=6)
    ax_b.annotate("$f_{L1}$=10 Hz\n耦合电容", xy=(fl1, -3.01), xytext=(1.3, -16),
                  fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_b.annotate("$f_{L2}$=50 Hz\n旁路电容（主导）", xy=(fl2, -3.01), xytext=(95, -20),
                  fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_b.annotate("合成 $f_L\\approx\\sqrt{f_{L1}^2+f_{L2}^2}$\n$\\approx$51 Hz", xy=(fl, -3.09),
                  xytext=(2.6, -31), fontsize=8.5, color=GREEN,
                  arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax_b.set_xlim(1, 1000)
    ax_b.set_ylim(-42, 2)
    ax_b.set_xlabel("频率 f (Hz)")
    ax_b.set_ylabel("相对中频增益 (dB)")
    ax_b.grid(True, which="both", ls="--")
    ax_b.legend(loc="lower right", frameon=False, fontsize=8)
    ax_b.set_title("(b) 两个极点合成：平方和开根号", fontsize=10)
    return save(fig, "2.6", "low-freq-response", output_dir)


def _hybrid_pi(output_dir: Path | None) -> Path:
    """混合 π 高频模型：求共射电流增益 β 时输出交流短路，两结电容并联。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=6.0, height=3.4)

    def model(d):
        d += elm.Label().at((0.0, 1.4)).label("B", loc="left")
        d += elm.Resistor().at((0.15, 1.4)).right().to((1.8, 1.4)).label("$r_{b'e}$", loc="top")
        d += elm.Dot().at((1.8, 1.4))
        d += elm.Label().at((1.9, 1.65)).label("B'", loc="left")
        d += elm.Capacitor().at((1.8, 1.4)).down().to((1.8, 0.0)).label("$C_{b'e}$", loc="left", color=PRIMARY)
        d += elm.Capacitor().at((1.8, 1.4)).right().to((3.6, 1.4)).label("$C_{b'c}$", loc="top", color=ORANGE)
        d += elm.Dot().at((3.6, 1.4))
        d += elm.Label().at((3.65, 1.65)).label("C", loc="left")
        d += elm.SourceI().at((3.6, 1.4)).down().to((3.6, 0.0))
        d += elm.Label().at((2.45, 0.75)).label("$g_m v_{b'e}$", fontsize=9)
        d += elm.Line().at((3.6, 1.4)).to((4.8, 1.4))
        d += elm.Line().at((4.8, 1.4)).down().to((4.8, 0.0))
        d += elm.Label().at((4.65, 1.72)).label("交流短路", fontsize=8.5)
        d += elm.Line().at((1.8, 0.0)).to((4.8, 0.0))
        d += elm.Ground().at((2.6, 0.0))
        d += elm.Ground().at((4.8, 0.0))
        d += elm.Label().at((2.75, 0.28)).label("E（公共端）", fontsize=9)

    circuit(ax, model)
    ax.set_title("混合 π 高频模型：测 β 时两结电容并联", fontsize=10)
    ax.text(0.02, 0.05,
            "输入回路时间常数 $\\tau_\\beta=r_{b'e}(C_{b'e}+C_{b'c})$\n"
            "$f_\\beta=1/(2\\pi\\tau_\\beta)$",
            transform=ax.transAxes, fontsize=9, color="#333333")
    return save(fig, "2.6", "hybrid-pi-fbeta", output_dir)


def _beta_ft(output_dir: Path | None) -> Path:
    """|β| 对数曲线：取 β0=100、f_β=1 MHz，则 f_T≈β0 f_β=100 MHz。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    beta0, fbeta = 100.0, 1.0  # f 单位 MHz
    f = np.logspace(-2, 3, 800)
    beta = beta0 / np.sqrt(1 + (f / fbeta) ** 2)
    ax.loglog(f, beta, color=PRIMARY, lw=2.0, label="实际 $|\\beta|$")
    beta_as = np.where(f <= fbeta, beta0, beta0 * fbeta / f)
    ax.loglog(f, beta_as, color=GREY, lw=1.3, ls="--", label="渐近线")
    ax.axvline(fbeta, color=SECONDARY, ls=":", lw=1.0)
    ax.axvline(beta0 * fbeta, color=GREEN, ls=":", lw=1.0)
    ax.plot([fbeta], [beta0 / np.sqrt(2)], "o", color=SECONDARY, ms=6)
    ax.plot([beta0 * fbeta], [1.0], "o", color=GREEN, ms=6)
    ax.annotate("$f_\\beta$=1 MHz\n$|\\beta|=0.707\\beta_0$（-3 dB）", xy=(fbeta, beta0 / np.sqrt(2)),
                xytext=(0.018, 14), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("$f_T\\approx\\beta_0 f_\\beta$=100 MHz\n$|\\beta|=1$", xy=(beta0 * fbeta, 1.0),
                xytext=(3.0, 0.15), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(0.013, 170, "$\\beta_0$=100（低频平台）", fontsize=8.5, color=PRIMARY)
    ax.text(11, 5.5, "-20 dB/十倍频", fontsize=9, color=GREY, rotation=-18)
    ax.text(1.6, 85,
            "$f_T\\approx\\frac{g_m}{2\\pi(C_{b'e}+C_{b'c})}$\n决定曲线与 $|\\beta|=1$ 的交点",
            fontsize=9, color="#333333")
    ax.set_xlim(1e-2, 1e3)
    ax.set_ylim(0.1, 300)
    ax.set_xticks([0.01, 0.1, 1, 10, 100, 1000], ["0.01", "0.1", "1", "10", "100", "1000"])
    ax.set_yticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax.set_xlabel("频率 f (MHz，对数刻度)")
    ax.set_ylabel("电流放大系数 $|\\beta|$（对数刻度）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("$|\\beta|$ 曲线：$f_\\beta$ 后每十倍频降 20 dB，$f_T$ 处降到 1", fontsize=10)
    return save(fig, "2.6", "beta-ft-curve", output_dir)


def _single_pole_bode(output_dir: Path | None) -> Path:
    """单极点传递函数：幅频/相频精确曲线与渐近线，归一化 f_H=1。"""
    fig, (ax_m, ax_p) = panel_grid(2, ncols=1, width=7.4, height=2.5)
    f = np.logspace(-2, 2, 800)
    mag = -10 * np.log10(1 + f**2)
    mag_as = np.where(f <= 1, 0.0, -20 * np.log10(f))
    phase = -np.degrees(np.arctan(f))
    phase_as = np.clip(-45 * (np.log10(f) + 1), -90, 0)
    ax_m.semilogx(f, mag, color=PRIMARY, lw=2.0, label="精确幅频")
    ax_m.semilogx(f, mag_as, color=GREY, lw=1.4, ls="--", label="渐近线")
    ax_m.axhline(-3, color=SECONDARY, ls=":", lw=1.0)
    ax_m.plot([1], [-3.01], "o", color=SECONDARY, ms=6)
    ax_m.annotate("$f_H$ 处：精确 -3 dB，渐近线 0 dB\n误差 3 dB", xy=(1, -3.01), xytext=(0.012, -16),
                  fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_m.text(0.012, -1.4, "中频平台 0 dB", fontsize=8.5, color=PRIMARY)
    ax_m.text(10, -15, "-20 dB/十倍频", fontsize=8.5, color=GREY)
    ax_m.set_xlim(1e-2, 1e2)
    ax_m.set_ylim(-42, 4)
    ax_m.set_ylabel("相对增益 (dB)")
    ax_m.set_xticks([0.01, 0.1, 1, 10, 100], ["$0.01f_H$", "$0.1f_H$", "$f_H$", "$10f_H$", "$100f_H$"])
    ax_m.grid(True, which="both", ls="--")
    ax_m.legend(loc="lower left", frameon=False, fontsize=8)
    ax_m.set_title("单极点：幅频渐近线在 $f_H$ 转折，斜率 -20 dB/十倍频", fontsize=10)

    ax_p.semilogx(f, phase, color=ACCENT, lw=2.0, label="精确相频")
    ax_p.semilogx(f, phase_as, color=GREY, lw=1.4, ls="--", label="折线近似")
    for fx, ang, c, txt in ((0.1, 0, GREY, "0°"), (1, -45, SECONDARY, "-45°"), (10, -90, GREY, "-90°")):
        ax_p.plot([fx], [ang], "o", color=c, ms=5)
        ax_p.text(fx, ang + 7, txt, ha="center", fontsize=8.5, color=c)
    ax_p.set_xlim(1e-2, 1e2)
    ax_p.set_ylim(-100, 12)
    ax_p.set_ylabel("相位 (°)")
    ax_p.set_xlabel("归一化频率 $f/f_H$（对数刻度）")
    ax_p.set_xticks([0.01, 0.1, 1, 10, 100], ["$0.01f_H$", "$0.1f_H$", "$f_H$", "$10f_H$", "$100f_H$"])
    ax_p.grid(True, which="both", ls="--")
    ax_p.legend(loc="lower left", frameon=False, fontsize=8)
    ax_p.set_title("相频：$0.1f_H$ 约 0°，$f_H$ 约 -45°，$10f_H$ 约 -90°", fontsize=10)
    return save(fig, "2.6", "single-pole-bode", output_dir)


def _gbp(output_dir: Path | None) -> Path:
    """增益带宽积：取正文算例 GBP=71 MHz，不同增益曲线在 0 dB 处交于 f_T=GBP。"""
    fig, (ax_b, ax_h) = panel_grid(2, width=4.7, height=3.8)
    gbp = 71.0  # MHz
    gains = [100.0, 50.0, 20.0, 10.0]
    colors = [PRIMARY, SECONDARY, ACCENT, ORANGE]
    f = np.logspace(-2, 3, 900)
    for a, c in zip(gains, colors):
        fh = gbp / a
        db = 20 * np.log10(a) - 10 * np.log10(1 + (f / fh) ** 2)
        ax_b.semilogx(f, db, color=c, lw=1.8, label="$A_{vm}$=%g" % a)
        ax_b.plot([fh], [20 * np.log10(a) - 3.01], "o", color=c, ms=5)
    ax_b.axhline(0, color=GREY, lw=0.9)
    ax_b.axvline(gbp, color=GREY, ls=":", lw=1.0)
    ax_b.annotate("都交于 0 dB\nGBP=71 MHz", xy=(gbp, 0), xytext=(0.28, -15),
                  fontsize=8.5, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax_b.set_xlim(1e-2, 1e3)
    ax_b.set_ylim(-25, 46)
    ax_b.set_xticks([0.01, 0.1, 1, 10, 100, 1000], ["0.01", "0.1", "1", "10", "100", "1000"])
    ax_b.set_xlabel("频率 f (MHz)")
    ax_b.set_ylabel("增益 (dB)")
    ax_b.grid(True, which="both", ls="--")
    ax_b.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
    ax_b.set_title("(a) 增益越高，-3 dB 越早到来", fontsize=10)

    a = np.linspace(8, 110, 300)
    ax_h.plot(a, gbp / a, color=PRIMARY, lw=2.0, label="$f_H=\\mathrm{GBP}/A_{vm}$")
    for g, c in zip(gains, colors):
        ax_h.plot([g], [gbp / g], "o", color=c, ms=6)
        off = (-6, 8) if g >= 100 else (5, 7)
        ax_h.annotate("%g倍: %.2f MHz" % (g, gbp / g), xy=(g, gbp / g), xytext=off,
                      textcoords="offset points", fontsize=8, color=c,
                      ha="right" if g >= 100 else "left")
    ax_h.set_xlim(0, 130)
    ax_h.set_ylim(0, 9)
    ax_h.set_xlabel("中频电压增益 $A_{vm}$")
    ax_h.set_ylabel("上限频率 $f_H$ (MHz)")
    ax_h.grid(True, ls="--")
    ax_h.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax_h.set_title("(b) 双曲线：乘积恒为 71 MHz", fontsize=10)
    return save(fig, "2.6", "gbp-tradeoff", output_dir)


def _miller_example(output_dir: Path | None) -> Path:
    """算一遍：C_b'c=2 pF、C_b'e=10 pF、R_s'=1 kΩ、A_v=50。

    C_M=2x51=102 pF，C_in=112 pF，f_H=1/(2πx1kΩx112pF)=1.42 MHz；
    无密勒时 C_in=C_b'e=10 pF，f_H=15.9 MHz，比值约 11。
    """
    fig, (ax_c, ax_f) = panel_grid(2, width=4.7, height=3.6)
    labels = ["$C_{b'e}$", "$C_M$", "$C_{in}$"]
    vals = [10, 102, 112]
    colors = [PRIMARY, ORANGE, GREEN]
    bars = ax_c.bar(labels, vals, color=colors, width=0.55, alpha=0.85)
    for b, v in zip(bars, vals):
        ax_c.text(b.get_x() + b.get_width() / 2, v + 2, "%d pF" % v, ha="center", fontsize=9)
    ax_c.text(0.5, 132, "$C_M=C_{b'c}(1+|A_v|)=2\\ \\mathrm{pF}\\times 51=102\\ \\mathrm{pF}$",
              ha="center", fontsize=8.5, color=ORANGE)
    ax_c.set_ylim(0, 150)
    ax_c.set_ylabel("电容 (pF)")
    ax_c.grid(True, axis="y", ls="--")
    ax_c.set_title("(a) 密勒把 2 pF 放大到 102 pF", fontsize=10)

    f = np.logspace(-1, 2, 800)
    avm = 50.0
    fh_m, fh_no = 1.42, 15.9
    db_m = 20 * np.log10(avm) - 10 * np.log10(1 + (f / fh_m) ** 2)
    db_no = 20 * np.log10(avm) - 10 * np.log10(1 + (f / fh_no) ** 2)
    ax_f.semilogx(f, db_m, color=SECONDARY, lw=2.0, label="有密勒：$C_{in}$=112 pF")
    ax_f.semilogx(f, db_no, color=PRIMARY, lw=2.0, ls="--", label="无密勒：仅 $C_{b'e}$=10 pF")
    ax_f.axhline(20 * np.log10(avm) - 3, color=GREY, ls=":", lw=1.0)
    ax_f.plot([fh_m], [20 * np.log10(avm) - 3], "o", color=SECONDARY, ms=6)
    ax_f.plot([fh_no], [20 * np.log10(avm) - 3], "o", color=PRIMARY, ms=6)
    ax_f.annotate("$f_H\\approx$1.42 MHz", xy=(fh_m, 20 * np.log10(avm) - 3), xytext=(0.14, 8),
                  fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_f.annotate("无密勒 $f_H\\approx$15.9 MHz\n（约 11 倍）", xy=(fh_no, 20 * np.log10(avm) - 3),
                  xytext=(12, 12), fontsize=8.5, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_f.text(0.12, 35.8, "中频 34 dB", fontsize=8.5, color="#555555")
    ax_f.set_xlim(0.1, 100)
    ax_f.set_ylim(-12, 42)
    ax_f.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax_f.set_xlabel("频率 f (MHz)")
    ax_f.set_ylabel("增益 (dB)")
    ax_f.grid(True, which="both", ls="--")
    ax_f.legend(loc="lower left", frameon=False, fontsize=8)
    ax_f.set_title("(b) 上限频率：1.42 MHz 对比 15.9 MHz", fontsize=10)
    return save(fig, "2.6", "miller-example", output_dir)


def _cascade_bw(output_dir: Path | None) -> Path:
    """n 级相同放大器级联：总上限频率 f_H*sqrt(2^(1/n)-1)。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    f = np.logspace(-2, 2, 900)
    colors = [PRIMARY, SECONDARY, ACCENT, ORANGE]
    for n, c in zip((1, 2, 3, 4), colors):
        db = -10 * n * np.log10(1 + f**2)
        ratio = np.sqrt(2 ** (1.0 / n) - 1)
        ax.semilogx(f, db, color=c, lw=1.9, label="n=%d 级" % n)
        ax.plot([ratio], [-3.01], "o", color=c, ms=6)
        off = {1: (6, 12), 2: (12, -16), 3: (-16, 14), 4: (-10, -16)}[n]
        ax.annotate("%.2f$f_H$" % ratio, xy=(ratio, -3.01), xytext=off,
                    textcoords="offset points", ha="center", fontsize=8, color=c)
    ax.axhline(-3, color=GREY, ls=":", lw=1.0)
    ax.text(0.011, -5.5, "-3 dB", fontsize=8.5, color="#555555")
    ax.text(0.012, -13,
            "总上限频率 $f_{H(total)}=f_H\\sqrt{2^{1/n}-1}$\n"
            "n 越大，曲线越早跌破 -3 dB",
            fontsize=8.5, color="#333333")
    ax.set_xlim(1e-2, 1e2)
    ax.set_ylim(-42, 3)
    ax.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    ax.set_xlabel("归一化频率 $f/f_H$（对数刻度）")
    ax.set_ylabel("归一化增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("多级级联：级数越多，总带宽按 $\\sqrt{2^{1/n}-1}$ 收缩", fontsize=10)
    return save(fig, "2.6", "cascade-bandwidth", output_dir)


def _cascode(output_dir: Path | None) -> Path:
    """共射 vs Cascode：Cascode 输入侧增益约 -1，密勒电容不再倍增。

    数值沿用算例：C_b'e=10 pF、C_b'c=2 pF、R_s'=1 kΩ、总增益 50。
    共射 C_in=112 pF -> f_H=1.42 MHz；Cascode C_in≈10+2x2=14 pF -> f_H≈11.4 MHz。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.7, height=3.8)
    b1 = c1 = None

    def ce(d):
        d += elm.Label().at((-0.1, 1.1)).label("$v_i$", loc="left")
        q = d.add(elm.BjtNpn(circle=True).at((0.9, 0.8)))
        b, c, e = q.absanchors["base"], q.absanchors["collector"], q.absanchors["emitter"]
        d += elm.Line().at((0.05, b[1])).to(b)
        d += elm.Resistor().at(c).up().to((c[0], 2.6)).label("$R_C$", loc="right")
        d += elm.Line().at((c[0], 2.6)).to((c[0] + 0.8, 2.6))
        d += elm.Label().at((c[0] + 0.85, 2.6)).label("$V_{CC}$", loc="right")
        d += elm.Line().at(c).to((c[0] + 0.7, c[1]))
        d += elm.Arrow().at((c[0] + 0.7, c[1])).to((c[0] + 1.15, c[1])).label("$v_o$", loc="right")
        d += elm.Ground().at(e)
        return b, c

    def ce_builder(d):
        nonlocal b1, c1
        b1, c1 = ce(d)

    circuit(ax1, ce_builder)
    ax1.annotate("", xy=c1, xytext=b1,
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2, ls="--",
                                 connectionstyle="arc3,rad=-0.45"))
    ax1.text(0.02, 0.96, "(a) 共射：$C_{b'c}$ 被放大\n$C_M\\approx$102 pF",
             transform=ax1.transAxes, fontsize=8.5, color=ORANGE, va="top")
    ax1.set_title("共射：输入侧增益大", fontsize=10)

    b1c = c1c = None

    def cascode(d):
        q1 = d.add(elm.BjtNpn(circle=True).at((0.8, 0.75)))
        q2 = d.add(elm.BjtNpn(circle=True).at((0.8, 2.35)))
        b1_, c1_, e1_ = q1.absanchors["base"], q1.absanchors["collector"], q1.absanchors["emitter"]
        b2_, c2_, e2_ = q2.absanchors["base"], q2.absanchors["collector"], q2.absanchors["emitter"]
        d += elm.Line().at((0.05, b1_[1])).to(b1_)
        d += elm.Label().at((0.1, b1_[1] - 0.28)).label("$v_i$", fontsize=9)
        d += elm.Line().at(c1_).to(e2_)
        d += elm.Ground().at(e1_)
        # Q2 基极经旁路电容交流接地
        d += elm.Line().at(b2_).to((-0.2, b2_[1]))
        d += elm.Capacitor().at((-0.2, b2_[1])).down().to((-0.2, 0.0)).label("$C_B$", loc="left", color=ORANGE)
        d += elm.Ground().at((-0.2, 0.0))
        d += elm.Resistor().at(c2_).up().to((c2_[0], 3.3)).label("$R_C$", loc="right")
        d += elm.Line().at((c2_[0], 3.3)).to((c2_[0] + 0.8, 3.3))
        d += elm.Label().at((c2_[0] + 0.85, 3.3)).label("$V_{CC}$", loc="right")
        d += elm.Line().at(c2_).to((c2_[0] + 0.7, c2_[1]))
        d += elm.Arrow().at((c2_[0] + 0.7, c2_[1])).to((c2_[0] + 1.15, c2_[1])).label("$v_o$", loc="right")
        return b1_, c1_

    b1c, c1c = (None, None)

    def cascode_builder(d):
        nonlocal b1c, c1c
        b1c, c1c = cascode(d)

    circuit(ax2, cascode_builder)
    ax2.annotate("", xy=c1c, xytext=b1c,
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2, ls="--",
                                 connectionstyle="arc3,rad=-0.45"))
    ax2.text(0.02, 0.96, "(b) Cascode：Q1 输入侧增益≈-1\n$C_M\\approx2C_{b'c}$=4 pF",
             transform=ax2.transAxes, fontsize=8.5, color=ORANGE, va="top")
    ax2.set_title("Cascode：Q2 基极交流接地", fontsize=10)

    f = np.logspace(-1, 2, 700)
    avm = 50.0
    db_ce = 20 * np.log10(avm) - 10 * np.log10(1 + (f / 1.42) ** 2)
    db_cs = 20 * np.log10(avm) - 10 * np.log10(1 + (f / 11.4) ** 2)
    ax3.semilogx(f, db_ce, color=SECONDARY, lw=2.0, label="共射：$f_H$=1.42 MHz")
    ax3.semilogx(f, db_cs, color=PRIMARY, lw=2.0, label="Cascode：$f_H\\approx$11.4 MHz")
    ax3.axhline(20 * np.log10(avm) - 3, color=GREY, ls=":", lw=1.0)
    ax3.plot([1.42], [20 * np.log10(avm) - 3], "o", color=SECONDARY, ms=6)
    ax3.plot([11.4], [20 * np.log10(avm) - 3], "o", color=PRIMARY, ms=6)
    ax3.annotate("1.42 MHz", xy=(1.42, 31), xytext=(0.16, 8), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.annotate("11.4 MHz\n（约 8 倍）", xy=(11.4, 31), xytext=(14, 10), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax3.set_xlim(0.1, 100)
    ax3.set_ylim(-5, 42)
    ax3.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax3.set_xlabel("频率 f (MHz)")
    ax3.set_ylabel("增益 (dB)")
    ax3.grid(True, which="both", ls="--")
    ax3.legend(loc="lower left", frameon=False, fontsize=8)
    ax3.set_title("(c) 上限频率提高约 8 倍", fontsize=10)
    return save(fig, "2.6", "cascode-compare", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _bode(output_dir),
        _miller(output_dir),
        _low_freq(output_dir),
        _hybrid_pi(output_dir),
        _beta_ft(output_dir),
        _single_pole_bode(output_dir),
        _gbp(output_dir),
        _miller_example(output_dir),
        _cascade_bw(output_dir),
        _cascode(output_dir),
    ]
