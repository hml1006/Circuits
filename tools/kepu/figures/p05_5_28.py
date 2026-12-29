"""5.28 频域分析法：Bode 图上的穿越频率与相位/幅值裕度。"""

from pathlib import Path

import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.28"]


def _response(w: np.ndarray, k: float = 1.0) -> np.ndarray:
    s = 1j * w
    return k / (s * (s + 1.0) * (0.2 * s + 1.0))


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    w = np.logspace(-2, 2, 4000)
    G = _response(w)
    mag_db = 20 * np.log10(np.abs(G))
    phase = np.degrees(np.unwrap(np.angle(G)))

    # 幅值穿越频率（0 dB）
    idx_gc = int(np.argmin(np.abs(mag_db)))
    w_gc = w[idx_gc]
    pm = 180 + phase[idx_gc]
    # 相位穿越频率（-180°）
    idx_pc = int(np.argmin(np.abs(phase + 180)))
    w_pc = w[idx_pc]
    gm = -mag_db[idx_pc]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 6.0), sharex=True)

    ax1.semilogx(w, mag_db, color=PRIMARY, lw=2.0)
    ax1.axhline(0, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax1.axvline(w_gc, color=SECONDARY, lw=1.1, linestyle=":")
    ax1.axvline(w_pc, color=ACCENT, lw=1.1, linestyle="-.")
    ax1.plot(w_gc, 0, "o", color=SECONDARY, ms=7, zorder=5)
    ax1.annotate("幅值穿越 $\\omega_{gc}$", xy=(w_gc, 0), xytext=(w_gc * 1.6, 12),
                 fontsize=9.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.annotate("$\\mathrm{GM}\\approx%.0f$ dB" % gm, xy=(w_pc, mag_db[idx_pc]),
                 xytext=(w_pc * 0.16, -22), fontsize=9.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax1.set_ylabel("幅值 (dB)")
    ax1.set_ylim(-60, 40)
    ax1.set_title("Bode 图：幅值穿越点定 PM，相位穿越点定 GM")
    ax1.grid(True, which="both", linestyle="--", alpha=0.55)

    ax2.semilogx(w, phase, color=PRIMARY, lw=2.0)
    ax2.axhline(-180, color=OKABE_ITO["grey"], lw=1.0, linestyle="--")
    ax2.axvline(w_gc, color=SECONDARY, lw=1.1, linestyle=":")
    ax2.axvline(w_pc, color=ACCENT, lw=1.1, linestyle="-.")
    ax2.plot(w_gc, phase[idx_gc], "o", color=SECONDARY, ms=7, zorder=5)
    ax2.annotate("", xy=(w_gc, -180), xytext=(w_gc, phase[idx_gc]),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax2.text(w_gc * 1.35, -118,
             "PM $\\approx%.0f^\\circ$" % pm, fontsize=9.5, color=SECONDARY)
    ax2.plot(w_pc, -180, "o", color=ACCENT, ms=7, zorder=5)
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.set_ylabel("相位 (°)")
    ax2.set_ylim(-270, -60)
    ax2.grid(True, which="both", linestyle="--", alpha=0.55)

    for ax in (ax1, ax2):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())

    fig.tight_layout()
    return [
        save_svg(fig, "5.28", "bode-margins", output_dir),
        _bode_asymptote_sum(output_dir),
        _bode_basic_links(output_dir),
        _nyquist_contour_map(output_dir),
        _pm_damping_example(output_dir),
        _pm_gm_reading_example(output_dir),
        _pm_step_response(output_dir),
        _bandwidth_resonance(output_dir),
        _loop_gain_measurement(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.28）：清单补图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, panel_grid, save


def _plain_log(*axes):
    """对数横轴改用普通数字刻度，避免 mathtext 指数标签缺负号字形。"""
    for ax in axes:
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())


def _bode_asymptote_sum(output_dir: Path | None) -> Path:
    """1. Bode 图回顾：G=1/[s(1+s)(1+s/10)] 的环节渐近线叠加。"""
    fig, (axm, axp) = panel_grid(2, ncols=1, width=7.2, height=5.6)
    w = np.logspace(-2, 3, 3000)
    s = 1j * w
    G = 1.0 / (s * (1 + s) * (1 + s / 10))
    mag_db = 20 * np.log10(np.abs(G))
    ph = np.degrees(np.unwrap(np.angle(G)))

    asy_mag = -20 * np.log10(w) - 20 * np.maximum(0, np.log10(w)) - 20 * np.maximum(0, np.log10(w / 10))
    axm.semilogx(w, mag_db, color=PRIMARY, lw=2.0, label="精确幅频")
    axm.semilogx(w, asy_mag, color=SECONDARY, lw=1.6, ls="--", label="渐近线相加")
    for wc, lab in ((1, "$1/T_1=1$"), (10, "$1/T_2=10$")):
        axm.axvline(wc, color=GREY, ls=":", lw=1.0)
        axm.text(wc, 52, lab, ha="center", fontsize=9, color="#333333")
    axm.text(0.02, 28, "-20 dB/dec\n（积分）", fontsize=9, color=PRIMARY)
    axm.text(1.4, -34, "-40 dB/dec", fontsize=9, color=PRIMARY)
    axm.text(28, -94, "-60 dB/dec", fontsize=9, color=PRIMARY)
    axm.set_ylim(-115, 62)
    axm.set_xlim(0.01, 1000)
    axm.set_ylabel("幅值 (dB)")
    axm.set_title("幅频：各环节的斜率相加，dB 图上直接叠起来", fontsize=10)
    axm.grid(True, which="both", ls="--", alpha=0.55)
    axm.legend(loc="lower left", frameon=False, fontsize=9)
    axm.tick_params(labelbottom=False)

    asy_ph = -90 - 45 * np.clip((np.log10(w) + 1), 0, 2) - 45 * np.clip((np.log10(w) - 1), 0, 2)
    axp.semilogx(w, ph, color=PRIMARY, lw=2.0, label="精确相频")
    axp.semilogx(w, asy_ph, color=SECONDARY, lw=1.6, ls="--", label="渐近线相加")
    axp.axhline(-180, color=GREY, ls="--", lw=0.9)
    for wc, lab in ((1, "$1/T_1=1$"), (10, "$1/T_2=10$")):
        axp.axvline(wc, color=GREY, ls=":", lw=1.0)
    axp.annotate("-90°（积分）", xy=(0.03, -90), xytext=(0.015, -60), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axp.annotate("-135°", xy=(1, -135), xytext=(1.6, -112), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axp.annotate("-225°", xy=(10, -225), xytext=(16, -196), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axp.set_ylim(-280, -50)
    axp.set_xlim(0.01, 1000)
    axp.set_xlabel("频率 $\\omega$ (rad/s)")
    axp.set_ylabel("相位 (°)")
    axp.set_title("相频：积分先给 -90°，每个惯性环节在转角附近再拖 -90°", fontsize=10)
    axp.grid(True, which="both", ls="--", alpha=0.55)
    axp.legend(loc="lower left", frameon=False, fontsize=9)
    _plain_log(axm, axp)
    return save(fig, "5.28", "bode-asymptote-sum", output_dir)


def _bode_basic_links(output_dir: Path | None) -> Path:
    """基本环节的 Bode 特征：六个环节的渐近线与相频并排。"""
    fig, axes = panel_grid(6, ncols=3, width=3.9, height=3.3)
    w = np.logspace(-2, 2, 1200)
    s = 1j * w
    links = [
        ("比例 $K$（$K=10$）", 20 * np.log10(10) * np.ones_like(w), np.zeros_like(w),
         (-45, 45), (-130, 130), "0 dB/dec\n相位 0°"),
        ("积分 $1/s$", -20 * np.log10(w), -90 * np.ones_like(w),
         (-50, 50), (-130, 130), "-20 dB/dec\n相位 -90°"),
        ("微分 $s$", 20 * np.log10(w), 90 * np.ones_like(w),
         (-50, 50), (-130, 130), "+20 dB/dec\n相位 +90°"),
        ("惯性 $1/(Ts+1)$，$T=1$", 20 * np.log10(np.abs(1 / (1 + s))), np.degrees(np.angle(1 / (1 + s))),
         (-50, 25), (-120, 40), "转角 $1/T$：斜率 -20 dB/dec\n相位 $0\\to -90^\\circ$"),
        ("一阶零点 $Ts+1$，$T=1$", 20 * np.log10(np.abs(1 + s)), np.degrees(np.angle(1 + s)),
         (-25, 50), (-40, 120), "转角 $1/T$：斜率 +20 dB/dec\n相位 $0\\to +90^\\circ$"),
        ("二阶振荡（$\\zeta=0.3$，$\\omega_n=1$）",
         20 * np.log10(np.abs(1 / (1 - w**2 + 1j * 2 * 0.3 * w))),
         np.degrees(np.unwrap(np.angle(1 / (1 - w**2 + 1j * 2 * 0.3 * w)))),
         (-70, 20), (-220, 40), "转角 $\\omega_n$：高频 -40 dB/dec\n相位 $0\\to -180^\\circ$"),
    ]
    for k, (ax, (title, mag_db, ph, mlim, plim, note)) in enumerate(zip(axes, links)):
        ax2 = ax.twinx()
        ax.semilogx(w, mag_db, color=PRIMARY, lw=1.9)
        ax2.semilogx(w, ph, color=SECONDARY, lw=1.7, ls="--")
        ax.set_xlim(0.01, 100)
        ax.set_xticks([0.01, 1, 100])
        _plain_log(ax, ax2)
        ax.set_ylim(*mlim)
        ax2.set_ylim(*plim)
        ax.set_title(title, fontsize=10)
        ax.grid(True, which="both", ls="--", alpha=0.5)
        if title.startswith("二阶"):
            ax.text(0.03, 0.05, note, transform=ax.transAxes, va="bottom", fontsize=8.2, color="#333333")
        else:
            ax.text(0.03, 0.95, note, transform=ax.transAxes, va="top", fontsize=8.2, color="#333333")
        if k % 3 == 0:
            ax.set_ylabel("幅值 (dB)", color=PRIMARY)
        if k % 3 == 2:
            ax2.set_ylabel("相位 (°)", color=SECONDARY)
        if k // 3 == 1:
            ax.set_xlabel("频率 $\\omega$ (rad/s)")
        if title.startswith("惯性") or title.startswith("一阶零点") or title.startswith("二阶"):
            ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
            if title.startswith("惯性"):
                ax.plot([1], [-3.01], "o", color=PRIMARY, ms=5)
                ax2.plot([1], [-45], "o", color=SECONDARY, ms=5)
            elif title.startswith("一阶零点"):
                ax.plot([1], [3.01], "o", color=PRIMARY, ms=5)
                ax2.plot([1], [45], "o", color=SECONDARY, ms=5)
            else:
                ax.plot([1], [20 * np.log10(1 / (2 * 0.3))], "o", color=PRIMARY, ms=5)
                ax2.plot([1], [-90], "o", color=SECONDARY, ms=5)
    fig.suptitle("六个基本环节：蓝实线为幅频（左轴），红虚线为相频（右轴）", fontsize=11)
    return save(fig, "5.28", "bode-basic-links", output_dir)


def _nyquist_contour_map(output_dir: Path | None) -> Path:
    """奈奎斯特判据：s 平面 D 形围线经 GH 映射，数绕 (-1,j0) 的圈数。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=4.3, height=4.2)
    # (a) s 平面围线
    ax = axes[0]
    ax.axvspan(0, 4.2, color="#EEF4FA", lw=0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    R = 3.0
    th = np.linspace(np.pi / 2, -np.pi / 2, 240)
    ax.plot(R * np.cos(th), R * np.sin(th), color=PRIMARY, lw=1.8)
    ax.annotate("", xy=(0, 3.15), xytext=(0, -3.15),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.annotate("", xy=(R * np.cos(1.15), R * np.sin(1.15)), xytext=(R * np.cos(1.42), R * np.sin(1.42)),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.plot([1], [0], "x", color=ORANGE, ms=11, mew=2.4)
    ax.text(1.2, 0.3, "开环极点\n$s=1$（$P=1$）", color=ORANGE, fontsize=9)
    ax.text(1.45, 1.85, "D 形围线\n顺时针包住\n右半平面", color=PRIMARY, fontsize=9, ha="center")
    ax.text(0.12, -2.75, "沿 $j\\omega$ 轴：$-\\infty \\to +\\infty$", fontsize=8.5, color="#333333")
    ax.set_xlim(-1.1, 4.1)
    ax.set_ylim(-3.4, 3.4)
    ax.set_aspect("equal")
    ax.set_xlabel("实轴 $\\sigma$")
    ax.set_ylabel("虚轴 $j\\omega$")
    ax.set_title("(a) s 平面：围线包住右半平面", fontsize=10)

    # (b)(c) GH 平面
    wpos = np.logspace(-4, 3, 4000)
    w = np.concatenate([-wpos[::-1], wpos])
    for ax, K, title, stable in (
        (axes[1], 0.5, "(b) $K=0.5$：不包围 $-1$", False),
        (axes[2], 2.0, "(c) $K=2$：逆时针绕 $-1$ 一圈", True),
    ):
        s = 1j * w
        G = K / ((s - 1) * (0.5 * s + 1))
        ax.axhline(0, color=GREY, lw=0.8)
        ax.axvline(0, color=GREY, lw=0.8)
        ax.plot(G.real, G.imag, color=PRIMARY, lw=1.8)
        if stable:
            ax.fill(G.real, G.imag, color=PRIMARY, alpha=0.10, lw=0)
        ax.plot([-1], [0], "o", color=SECONDARY, ms=7, zorder=5)
        ax.text(-1.0, -0.34, "$(-1, j0)$", color=SECONDARY, fontsize=9, ha="center")
        # 在上下两支各画一个方向箭头（随 omega 增大方向）
        for w0, dw in ((-0.55, 0.06), (0.55, 0.06)):
            s1 = 1j * w0
            s2 = 1j * (w0 + dw)
            g1 = K / ((s1 - 1) * (0.5 * s1 + 1))
            g2 = K / ((s2 - 1) * (0.5 * s2 + 1))
            ax.annotate("", xy=(g2.real, g2.imag), xytext=(g1.real, g1.imag),
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
        if stable:
            ax.text(-2.32, -1.42, "$N=1,\\ P=1$\n$Z=P-N=0$\n稳定", fontsize=9, color=ACCENT)
        else:
            ax.text(-2.32, -1.42, "$N=0,\\ P=1$\n$Z=P-N=1$\n不稳定", fontsize=9, color=SECONDARY)
        ax.set_xlim(-2.45, 0.45)
        ax.set_ylim(-1.65, 1.65)
        ax.set_xlabel("实部")
        ax.set_ylabel("虚部")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls=":", alpha=0.6)

    fig.text(0.5, 0.005, "映射：$G(s)H(s)=\\dfrac{K}{(s-1)(0.5s+1)}$，右半平面极点数 $P=1$（围线内）",
             ha="center", fontsize=9.5, color="#333333")
    return save(fig, "5.28", "nyquist-contour-map", output_dir)


def _pm_damping_example(output_dir: Path | None) -> Path:
    """一个数值例：PM=60°（ζ≈0.6，超调 9.5%）与 PM=30°（ζ≈0.3，超调 37%）对比。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(3, 2, figsize=(9.2, 7.2),
                             gridspec_kw={"height_ratios": [1.0, 1.0, 1.05]})
    cases = [
        (0.6, 60, "PM=60°：$\\zeta\\approx0.6$，超调约 9.5%", PRIMARY),
        (0.3, 30, "PM=30°：$\\zeta\\approx0.3$，超调约 37%", SECONDARY),
    ]
    w = np.logspace(-2, 2, 3000)
    t = np.linspace(0, 14, 1200)
    for col, (zeta, pm_t, title, color) in enumerate(cases):
        ax_m = axes[0, col]
        ax_p = axes[1, col]
        ax_s = axes[2, col]
        a = 2 * zeta
        w_gc = a * np.tan(np.radians(90 - pm_t))
        K = w_gc * np.sqrt(w_gc**2 + a**2)
        s = 1j * w
        G = K / (s * (s + a))
        mag_db = 20 * np.log10(np.abs(G))
        ph = np.degrees(np.unwrap(np.angle(G)))
        idx = int(np.argmin(np.abs(w - w_gc)))
        ax_m.semilogx(w, mag_db, color=color, lw=1.9)
        ax_m.axhline(0, color=GREY, ls="--", lw=0.9)
        ax_m.axvline(w_gc, color=GREY, ls=":", lw=1.0)
        ax_m.plot([w_gc], [0], "o", color=color, ms=6, zorder=5)
        ax_m.annotate("$\\omega_{gc}\\approx%.2f$" % w_gc, xy=(w_gc, 0), xytext=(w_gc * 2.2, -22),
                      fontsize=9, color=color, arrowprops=dict(arrowstyle="->", color=color, lw=0.9))
        ax_m.set_ylim(-60, 45)
        ax_m.set_xlim(0.02, 50)
        ax_m.set_ylabel("幅值 (dB)")
        ax_m.set_title(title, fontsize=10)
        ax_m.grid(True, which="both", ls="--", alpha=0.55)
        ax_m.tick_params(labelbottom=False)

        ax_p.semilogx(w, ph, color=color, lw=1.9)
        ax_p.axhline(-180, color=GREY, ls="--", lw=0.9)
        ax_p.axvline(w_gc, color=GREY, ls=":", lw=1.0)
        ph_gc = float(ph[idx])
        ax_p.plot([w_gc], [ph_gc], "o", color=color, ms=6, zorder=5)
        ax_p.annotate("", xy=(w_gc, -180), xytext=(w_gc, ph_gc),
                      arrowprops=dict(arrowstyle="<->", color=color, lw=1.4))
        ax_p.text(w_gc * 1.35, (ph_gc - 180) / 2, "PM=%d°" % pm_t, fontsize=9.5, color=color, va="center")
        ax_p.set_ylim(-270, -60)
        ax_p.set_xlim(0.02, 50)
        ax_p.set_ylabel("相位 (°)")
        ax_p.set_xlabel("频率 $\\omega$ (rad/s)")
        ax_p.grid(True, which="both", ls="--", alpha=0.55)

        wd = np.sqrt(1 - zeta**2)
        y = 1 - np.exp(-zeta * t) / wd * np.sin(wd * t + np.arccos(zeta))
        ax_s.plot(t, y, color=color, lw=1.9)
        ax_s.axhline(1, color=GREY, ls="--", lw=0.9)
        tp = np.pi / wd
        yp = 1 + np.exp(-np.pi * zeta / wd)
        os_pct = (yp - 1) * 100
        ax_s.plot([tp], [yp], "o", color=color, ms=6)
        ax_s.annotate("峰值 %.3f\n超调 %.1f%%" % (yp, os_pct), xy=(tp, yp), xytext=(tp + 1.4, yp + 0.08),
                      fontsize=9, color=color, arrowprops=dict(arrowstyle="->", color=color, lw=0.9))
        ax_s.set_xlim(0, 14)
        ax_s.set_ylim(0, 1.52)
        ax_s.set_xlabel("时间 $t$（$\\omega_n t$）")
        ax_s.set_ylabel("闭环阶跃输出")
        ax_s.grid(True, ls="--", alpha=0.55)
        _plain_log(ax_m, ax_p)
    fig.suptitle("同样穿越频率量级：PM 从 60° 降到 30°，阶跃超调从约 10% 升到约 37%", fontsize=11)
    return save(fig, "5.28", "pm-damping-example", output_dir)


def _pm_gm_reading_example(output_dir: Path | None) -> Path:
    """算一遍：从实测幅相读 PM=45°、GM=6 dB 与超调约 20%。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.4, 5.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0])
    ax_m = fig.add_subplot(gs[0, 0])
    ax_p = fig.add_subplot(gs[1, 0])
    ax_s = fig.add_subplot(gs[:, 1])

    K, z = 0.2626, 0.574
    w = np.logspace(-1.7, 0.3, 3000)
    s = 1j * w
    G = K * (1 - s / z) / (s * (1 + s) * (1 + s / 5))
    mag_db = 20 * np.log10(np.abs(G))
    ph = np.degrees(np.unwrap(np.angle(G)))
    idx_gc = int(np.argmin(np.abs(mag_db)))
    w_gc = float(w[idx_gc])
    ph_gc = float(ph[idx_gc])
    cross = np.where(np.diff(np.sign(ph + 180)))[0]
    idx_pc = int(cross[0]) if len(cross) else int(np.argmin(np.abs(ph + 180)))
    w_pc = float(w[idx_pc])
    mag_pc = float(mag_db[idx_pc])
    pm = 180 + ph_gc
    gm = -mag_pc

    ax_m.semilogx(w, mag_db, color=PRIMARY, lw=2.0)
    ax_m.axhline(0, color=GREY, ls="--", lw=0.9)
    for wv in (w_gc, w_pc):
        ax_m.axvline(wv, color=GREY, ls=":", lw=1.0)
    ax_m.plot([w_gc], [0], "o", color=SECONDARY, ms=6, zorder=5)
    ax_m.plot([w_pc], [mag_pc], "o", color=ORANGE, ms=6, zorder=5)
    ax_m.annotate("", xy=(w_pc, mag_pc), xytext=(w_pc, 0),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax_m.annotate("GM=%.0f dB\n($|G|=0.5$)" % gm, xy=(w_pc, mag_pc / 2), xytext=(w_pc * 1.35, 10),
                  fontsize=9.5, color=ORANGE, va="center",
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_m.text(w_gc * 1.15, 12, "幅值穿越\n$\\omega_{gc}$", fontsize=9, color=SECONDARY)
    ax_m.set_ylim(-40, 35)
    ax_m.set_xlim(0.02, 2.0)
    ax_m.set_ylabel("幅值 (dB)")
    ax_m.set_title("开环 Bode 图：两把尺子量在不同频率", fontsize=10)
    ax_m.grid(True, which="both", ls="--", alpha=0.55)
    ax_m.tick_params(labelbottom=False)

    ax_p.semilogx(w, ph, color=PRIMARY, lw=2.0)
    ax_p.axhline(-180, color=GREY, ls="--", lw=0.9)
    for wv in (w_gc, w_pc):
        ax_p.axvline(wv, color=GREY, ls=":", lw=1.0)
    ax_p.plot([w_gc], [ph_gc], "o", color=SECONDARY, ms=6, zorder=5)
    ax_p.plot([w_pc], [-180], "o", color=ORANGE, ms=6, zorder=5)
    ax_p.annotate("", xy=(w_gc, -180), xytext=(w_gc, ph_gc),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.4))
    ax_p.text(w_gc * 0.88, (ph_gc - 180) / 2, "PM=%.0f°" % pm, fontsize=9.5, color=SECONDARY,
              va="center", ha="right")
    ax_p.annotate("相位穿越 $\\omega_{pc}$", xy=(w_pc, -180), xytext=(w_pc * 1.25, -212),
                  fontsize=9, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_p.set_ylim(-250, -70)
    ax_p.set_xlim(0.02, 2.0)
    ax_p.set_xlabel("频率 $\\omega$ (rad/s)")
    ax_p.set_ylabel("相位 (°)")
    ax_p.grid(True, which="both", ls="--", alpha=0.55)
    _plain_log(ax_m, ax_p)

    zeta = 0.45
    t = np.linspace(0, 14, 1200)
    wd = np.sqrt(1 - zeta**2)
    y = 1 - np.exp(-zeta * t) / wd * np.sin(wd * t + np.arccos(zeta))
    ax_s.plot(t, y, color=ACCENT, lw=2.0)
    ax_s.axhline(1, color=GREY, ls="--", lw=0.9)
    tp = np.pi / wd
    yp = 1 + np.exp(-np.pi * zeta / wd)
    os_pct = (yp - 1) * 100
    ax_s.plot([tp], [yp], "o", color=ACCENT, ms=6)
    ax_s.annotate("峰值 %.2f\n超调约 %.0f%%" % (yp, os_pct), xy=(tp, yp), xytext=(tp + 2.1, yp + 0.03),
                  fontsize=9.5, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax_s.text(0.6, 1.35, "由 PM 换算：\n$\\zeta\\approx45/100=0.45$", fontsize=9, color="#333333")
    ax_s.set_xlim(0, 14)
    ax_s.set_ylim(0, 1.48)
    ax_s.set_xlabel("时间 $t$（$\\omega_n t$）")
    ax_s.set_ylabel("闭环阶跃输出")
    ax_s.set_title("预计闭环阶跃响应", fontsize=10)
    ax_s.grid(True, ls="--", alpha=0.55)
    fig.suptitle("算一遍：0 dB 处相位 -135° 得 PM=45°；-180° 处幅值 0.5 得 GM=6 dB", fontsize=11)
    return save(fig, "5.28", "pm-gm-reading", output_dir)


def _pm_step_response(output_dir: Path | None) -> Path:
    """PM=30/45/60/90 对应闭环阶跃响应（ζ≈PM/100）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    t = np.linspace(0, 16, 1400)
    cases = [(0.3, 30, SECONDARY), (0.45, 45, ORANGE), (0.6, 60, PRIMARY), (0.9, 90, GREEN)]
    for zeta, pm, color in cases:
        wd = np.sqrt(1 - zeta**2)
        y = 1 - np.exp(-zeta * t) / wd * np.sin(wd * t + np.arccos(zeta))
        ax.plot(t, y, color=color, lw=1.8, label="PM=%d°（$\\zeta=%.2f$）" % (pm, zeta))
        tp = np.pi / wd
        yp = 1 + np.exp(-np.pi * zeta / wd)
        os_pct = (yp - 1) * 100
        ax.plot([tp], [yp], "o", color=color, ms=5)
        ax.annotate("%.1f%%" % os_pct, xy=(tp, yp), xytext=(tp + 0.35, yp + 0.045),
                    fontsize=9, color=color)
    ax.axhline(1, color=GREY, ls="--", lw=0.9)
    ax.text(15.8, 1.03, "稳态 1", ha="right", fontsize=9, color="#555555")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 1.46)
    ax.set_xlabel("时间 $t$（$\\omega_n t$）")
    ax.set_ylabel("闭环阶跃输出")
    ax.set_title("PM 越小，超调越大、振荡越明显（$\\zeta\\approx$PM/100）", fontsize=10)
    ax.grid(True, ls="--", alpha=0.55)
    ax.legend(loc="upper right", frameon=False, fontsize=8.5, ncol=2)
    return save(fig, "5.28", "pm-step-response", output_dir)


def _bandwidth_resonance(output_dir: Path | None) -> Path:
    """系统带宽与控制能量：闭环 -3 dB 带宽、谐振峰 M_r 与穿越频率的对应。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.9)
    r = np.linspace(0, 3, 1500)
    for zeta, color in ((0.2, SECONDARY), (0.5, ORANGE), (1 / np.sqrt(2), PRIMARY)):
        mag = 1 / np.sqrt((1 - r**2) ** 2 + (2 * zeta * r) ** 2)
        ax1.plot(r, 20 * np.log10(mag), color=color, lw=1.8, label="$\\zeta=%.2f$" % zeta)
    ax1.axhline(-3, color=GREY, ls="--", lw=1.0)
    ax1.text(2.95, -2.2, "-3 dB", ha="right", fontsize=9, color="#555555")
    mr = 1 / (2 * 0.2 * np.sqrt(1 - 0.2**2))
    rr = np.sqrt(1 - 2 * 0.2**2)
    ax1.plot([rr], [20 * np.log10(mr)], "o", color=SECONDARY, ms=6)
    ax1.annotate("$M_r\\approx%.1f$ dB" % (20 * np.log10(mr)), xy=(rr, 20 * np.log10(mr)),
                 xytext=(1.55, 9.2), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    wbw = np.sqrt(1 - 2 * 0.5**2 + np.sqrt(2 - 4 * 0.5**2 + 4 * 0.5**4))
    ax1.plot([wbw], [-3], "o", color=ORANGE, ms=6)
    ax1.axvline(wbw, color=ORANGE, ls=":", lw=1.0)
    ax1.text(wbw + 0.06, -19, "$\\omega_{BW}\\approx%.2f\\omega_n$" % wbw, fontsize=9, color=ORANGE)
    ax1.set_xlim(0, 3)
    ax1.set_ylim(-25, 12)
    ax1.set_xlabel("归一化频率 $\\omega/\\omega_n$")
    ax1.set_ylabel("闭环幅值 $|\\Phi|$ (dB)")
    ax1.set_title("闭环幅频：-3 dB 带宽与谐振峰 $M_r$", fontsize=10)
    ax1.grid(True, ls="--", alpha=0.55)
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)

    zeta = 1 / np.sqrt(2)
    w = np.linspace(0.01, 2.5, 2000)
    s = 1j * w
    G = 1 / (s * (s + 2 * zeta))
    Phi = 1 / (s**2 + 2 * zeta * s + 1)
    w_gc = np.sqrt(-2 * zeta**2 + np.sqrt(4 * zeta**4 + 1))
    w_bw = np.sqrt(1 - 2 * zeta**2 + np.sqrt(2 - 4 * zeta**2 + 4 * zeta**4))
    ax2.plot(w, 20 * np.log10(np.abs(G)), color=PRIMARY, lw=1.9, label="开环 $|G|$")
    ax2.plot(w, 20 * np.log10(np.abs(Phi)), color=SECONDARY, lw=1.9, label="闭环 $|\\Phi|$")
    ax2.axhline(0, color=GREY, ls="--", lw=0.9)
    ax2.axhline(-3, color=GREY, ls=":", lw=0.9)
    ax2.axvline(w_gc, color=PRIMARY, ls=":", lw=1.0)
    ax2.axvline(w_bw, color=SECONDARY, ls=":", lw=1.0)
    ax2.plot([w_gc], [0], "o", color=PRIMARY, ms=6)
    ax2.plot([w_bw], [-3], "o", color=SECONDARY, ms=6)
    ax2.text(w_gc - 0.06, -22, "$\\omega_{gc}\\approx%.2f$" % w_gc, ha="right", fontsize=9, color=PRIMARY)
    ax2.text(w_bw + 0.08, -22, "$\\omega_{BW}\\approx%.2f$\n（约 %.2f 倍 $\\omega_{gc}$）" % (w_bw, w_bw / w_gc),
             fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 2.5)
    ax2.set_ylim(-28, 14)
    ax2.set_xlabel("频率 $\\omega$ (rad/s)")
    ax2.set_ylabel("幅值 (dB)")
    ax2.set_title("开环 0 dB 穿越与闭环 -3 dB 带宽", fontsize=10)
    ax2.grid(True, ls="--", alpha=0.55)
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)
    fig.suptitle("带宽是“跟得多快”：闭环带宽 $\\omega_{BW}$ 与穿越频率 $\\omega_{gc}$ 同量级（约 1.1~1.6 倍）", fontsize=11)
    return save(fig, "5.28", "bandwidth-resonance", output_dir)


def _res_zigzag(ax, p0, p1, amp=0.09, n=6, color="#333333", lw=1.4):
    """画一个简单的电阻锯齿符号（水平或竖直）。"""
    x0, y0 = p0
    x1, y1 = p1
    pts_x, pts_y = [x0], [y0]
    for k in range(1, n):
        t = k / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        if abs(y1 - y0) < 1e-9:
            pts_x.append(x)
            pts_y.append(y + (amp if k % 2 else -amp))
        else:
            pts_x.append(x + (amp if k % 2 else -amp))
            pts_y.append(y)
    pts_x.append(x1)
    pts_y.append(y1)
    ax.plot(pts_x, pts_y, color=color, lw=lw, zorder=4)


def _loop_gain_measurement(output_dir: Path | None) -> Path:
    """测量环路 Bode 图：反馈电阻处串入 R_inj 注入小信号，两通道测 A、B 求 B/A。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=9.6, height=5.4)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.1, 5.7)
    ax.axis("off")

    def box(x0, y0, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9):
        ax.add_patch(mp.FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                       facecolor=fc, edgecolor=ec, lw=1.4))
        ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=fontsize, color="#222222")

    def arrowline(p0, p1, color="#333333", lw=1.3, ls="-"):
        ax.annotate("", xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle="->", color=color, lw=lw, linestyle=ls))

    # 前向通路
    ax.add_patch(mp.Circle((1.6, 4.4), 0.26, facecolor="white", edgecolor="#333333", lw=1.4))
    ax.text(1.36, 4.52, "+", fontsize=10, ha="center", va="center")
    ax.text(1.68, 4.16, "-", fontsize=11, ha="center", va="center")
    arrowline((0.35, 4.4), (1.34, 4.4))
    ax.text(0.65, 4.62, "参考 $r$", fontsize=9, ha="center")
    arrowline((1.86, 4.4), (2.3, 4.4))
    box(2.3, 3.95, 1.45, 0.9, "误差放大器\n$G_c(s)$")
    arrowline((3.75, 4.4), (4.2, 4.4))
    box(4.2, 3.95, 1.75, 0.9, "功率级/对象\n$G_p(s)$")
    arrowline((5.95, 4.4), (6.8, 4.4))
    ax.plot([6.8], [4.4], "o", color=SECONDARY, ms=7, zorder=6)
    ax.text(6.98, 4.68, "A：对象输出 $V_{out}$", fontsize=9, color=SECONDARY)

    # 反馈通路与注入电阻
    ax.plot([6.8, 6.8], [4.4, 3.2], color="#333333", lw=1.3)
    ax.plot([6.8, 6.45], [3.2, 3.2], color="#333333", lw=1.3)
    _res_zigzag(ax, (6.45, 3.2), (6.05, 3.2), amp=0.09)
    ax.plot([6.05, 5.6], [3.2, 3.2], color="#333333", lw=1.3)
    ax.plot([5.6], [3.2], "o", color=ORANGE, ms=7, zorder=6)
    ax.text(5.35, 3.42, "B：反馈端", fontsize=9, color=ORANGE, ha="right")
    ax.text(6.25, 3.46, "$R_{inj}$", fontsize=9, ha="center", color="#333333")
    ax.annotate("注入点：\n$R_{inj}$ 两端加小扰动", xy=(6.25, 3.2), xytext=(7.55, 2.95),
                fontsize=8.8, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.plot([5.6, 5.6], [3.2, 2.95], color="#333333", lw=1.3)
    _res_zigzag(ax, (5.6, 2.95), (5.6, 2.25), amp=0.08)
    ax.text(5.78, 2.6, "$R_1$", fontsize=9, color="#333333")
    ax.plot([5.6, 5.6], [2.25, 1.9], color="#333333", lw=1.3)
    ax.plot([5.6], [1.9], "o", color="#333333", ms=4)
    _res_zigzag(ax, (5.6, 1.9), (5.6, 1.05), amp=0.08)
    ax.text(5.78, 1.48, "$R_2$", fontsize=9, color="#333333")
    ax.plot([5.6, 5.6], [1.05, 0.95], color="#333333", lw=1.3)
    for i, half in enumerate((0.22, 0.15, 0.08)):
        yy = 0.92 - i * 0.07
        ax.plot([5.6 - half, 5.6 + half], [yy, yy], color="#333333", lw=1.3)
    ax.plot([5.6, 1.6], [1.9, 1.9], color="#333333", lw=1.3)
    ax.plot([1.6, 1.6], [1.9, 4.14], color="#333333", lw=1.3)
    arrowline((1.6, 3.2), (1.6, 4.14))
    ax.text(3.6, 2.06, "反馈信号（经 $R_1$、$R_2$ 分压）", fontsize=9, ha="center", color="#333333")

    # 频响分析仪
    box(7.0, 0.35, 2.95, 1.45, "频响分析仪 FRA\nOUT：扫频注入小信号\nCH A / CH B：测幅相\n求 $T=-B/A$", fc="#FFF4E0", ec=ORANGE, fontsize=8.6)
    # CH A 虚线：从 FRA 顶部绕到 A
    ax.plot([9.3, 9.3, 6.8], [1.8, 5.15, 5.15], color=SECONDARY, ls="--", lw=1.2)
    ax.plot([6.8, 6.8], [5.15, 4.4], color=SECONDARY, ls="--", lw=1.2)
    ax.text(8.1, 5.27, "CH A（测 A 点）", fontsize=8.8, color=SECONDARY, ha="center")
    # CH B 虚线：从 FRA 左侧绕到 B
    ax.plot([7.0, 5.9, 5.9], [1.05, 1.05, 2.85], color=ORANGE, ls="--", lw=1.2)
    ax.plot([5.9, 5.6], [2.85, 3.2], color=ORANGE, ls="--", lw=1.2)
    ax.text(6.02, 1.2, "CH B（测 B 点）", fontsize=8.8, color=ORANGE)
    # OUT 注入虚线：从 FRA 顶部到 R_inj
    ax.plot([8.35, 8.35, 6.25, 6.25], [1.8, 2.45, 2.45, 3.1], color=ACCENT, ls="--", lw=1.2)
    ax.text(7.1, 2.56, "OUT 注入", fontsize=8.8, color=ACCENT)
    ax.text(0.3, 5.5, "在反馈电阻上端串入 $R_{inj}$，注入小信号；两通道分别测 A、B 两点电压，扫频即得环路增益 Bode 图",
            fontsize=9, color="#222222")
    return save(fig, "5.28", "loop-gain-measurement", output_dir)
