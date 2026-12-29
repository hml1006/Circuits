"""4.3 CMOS 器件物理：NMOS 剖面与输出特性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.3"]

COLORS = [OKABE_ITO["sky_blue"], ACCENT, PRIMARY, SECONDARY]


def _rect(x, y, w, h, face, edge, alpha=1.0):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=0.9, alpha=alpha)


def _cross_section(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.2, 5.0)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.5, 0.5, 9.0, 2.2, "#e6e6e6", "#555555"))
    ax.add_patch(_rect(1.2, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(6.3, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(2.7, 2.2, 3.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(2.7, 2.3, 3.6, 0.85, "#b07aa1", "#5b3a5b"))
    ax.plot([2.7, 6.3], [2.27, 2.27], color=SECONDARY, linestyle="--", linewidth=1.4)
    ax.annotate("沟道", xy=(4.5, 2.22), xytext=(4.5, 0.95), ha="center", fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))

    for x in (1.95, 6.15):
        ax.add_patch(_rect(x - 0.09, 2.3, 0.18, 0.7, "#333333", "#111111"))
    for x in (1.95, 6.15, 4.5):
        ax.plot([x, x], [3.0, 4.1], color="#333333", linewidth=1.2)
    ax.text(1.95, 4.22, "S", ha="center", fontsize=11)
    ax.text(4.5, 4.22, "G", ha="center", fontsize=11)
    ax.text(6.15, 4.22, "D", ha="center", fontsize=11)
    ax.plot([0.8, 0.8], [0.5, -0.5], color="#333333", linewidth=1.2)
    ax.text(0.8, -0.72, "B", ha="center", fontsize=11)

    ax.annotate("", xy=(2.7, 3.55), xytext=(6.3, 3.55),
                arrowprops=dict(arrowstyle="<->", color="#666666", lw=1.0))
    ax.text(4.5, 3.66, "沟道长度 L", ha="center", fontsize=9, color="#444444")
    ax.text(8.2, 1.30, "P 型衬底", ha="center", fontsize=9, color="#444444")
    ax.text(1.95, 1.75, "N+ 源", ha="center", fontsize=8, color="#2f5f4b")
    ax.text(7.05, 1.75, "N+ 漏", ha="center", fontsize=8, color="#2f5f4b")
    ax.set_title("NMOS 剖面：栅压把表面翻型成 N 沟道", fontsize=11)


def _output_curves(ax):
    vth = 0.4
    kn = 1.0e-3
    lam = 0.05
    vds = np.linspace(0, 1.5, 600)
    for vgs, color in zip((0.8, 1.0, 1.2, 1.4), COLORS):
        vov = vgs - vth
        ids = np.where(
            vds < vov,
            kn * (vov * vds - 0.5 * vds**2),
            0.5 * kn * vov**2 * (1 + lam * (vds - vov)),
        )
        ax.plot(vds, ids * 1e3, color=color, label=f"$V_{{GS}}$={vgs:.1f} V")
        ax.plot([vov], [0.5 * kn * vov**2 * 1e3], "o", color=color, markersize=4)

    boundary_v = np.linspace(0.4, 1.0, 100)
    boundary_i = 0.5 * kn * boundary_v**2 * 1e3
    ax.plot(boundary_v, boundary_i, color=OKABE_ITO["grey"], linestyle="--",
            linewidth=1.1, label="$V_{DS}=V_{GS}-V_{TH}$")

    ax.axvspan(0, 0.4, color=OKABE_ITO["grey"], alpha=0.10)
    ax.text(0.18, 0.32, "截止", ha="center", fontsize=9)
    ax.text(0.16, 0.50, "线性区", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8))
    ax.text(0.98, 0.30, "饱和区", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8))
    ax.set_xlabel("漏源电压 $V_{DS}$ (V)")
    ax.set_ylabel("漏极电流 $I_{DS}$ (mA)")
    ax.set_title("输出特性：以 $V_{DS}=V_{GS}-V_{TH}$ 分界", fontsize=11)
    ax.set_xlim(0, 1.5)
    ax.set_ylim(0, 0.62)
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"family": FONT_FAMILY}, fontsize=8)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.4), gridspec_kw={"wspace": 0.28})
    _cross_section(ax1)
    _output_curves(ax2)
    fig.tight_layout()

    paths = [save_svg(fig, "4.3", "mosfet-cross-iv", output_dir)]
    paths += [
        _vgs_inversion(output_dir),
        _three_regions(output_dir),
        _pinchoff(output_dir),
        _gm_slope(output_dir),
        _sat_calc(output_dir),
        _vth_components(output_dir),
        _body_effect(output_dir),
        _clm(output_dir),
        _short_channel(output_dir),
        _dibl(output_dir),
        _velocity_sat(output_dir),
        _hot_carrier(output_dir),
        _subthreshold(output_dir),
        _subthreshold_ss(output_dir),
        _parasitic_caps(output_dir),
        _parasitic_res(output_dir),
        _latchup_trigger(output_dir),
        _latchup_guardring(output_dir),
        _process_corners(output_dir),
        _pvt_temp(output_dir),
    ]
    return paths


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.3）：器件物理示意与特性曲线
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, panel_grid, plt_rect, save

CHANNEL = "#56B4E9"


def _device(ax, channel="none", pinch=None, thick=0.12, drain_thick=0.04, deplete=False,
            deplete_h=0.45, leads=False, labels=True, gate_text="G", s_text="S", d_text="D",
            b_text="B", fs=9, title=None):
    """简化 NMOS 剖面；channel 可为 none / full / taper。"""
    from matplotlib.patches import Polygon

    ax.add_patch(_rect(0.5, 0.5, 9.0, 2.2, "#e6e6e6", "#555555"))
    ax.add_patch(_rect(1.2, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(6.3, 2.2, 1.5, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(2.7, 2.2, 3.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(2.7, 2.3, 3.6, 0.85, "#b07aa1", "#5b3a5b"))
    if deplete:
        ax.add_patch(_rect(2.7, 2.2 - deplete_h, 3.6, deplete_h, "#dce8f2", "#8aa9c4", alpha=0.95))
    if channel == "full":
        ax.add_patch(_rect(2.7, 2.2 - thick, 3.6, thick, CHANNEL, "#2b7bb9"))
    elif channel == "taper":
        xp = 6.3 if pinch is None else pinch
        dth = drain_thick if pinch is None else 0.0
        ax.add_patch(Polygon([(2.7, 2.2), (2.7, 2.2 - thick), (xp, 2.2 - dth), (xp, 2.2)],
                             closed=True, facecolor=CHANNEL, edgecolor="#2b7bb9", lw=0.8))
        if pinch is not None and pinch < 6.29:
            ax.plot([xp, 6.3], [2.2, 2.2], color=GREY, ls=":", lw=1.0)

    if leads:
        for x in (1.95, 6.15):
            ax.add_patch(_rect(x - 0.09, 2.3, 0.18, 0.7, "#333333", "#111111"))
        for x in (1.95, 6.15, 4.5):
            ax.plot([x, x], [3.0, 4.05], color="#333333", linewidth=1.2)
        ax.text(1.95, 4.17, s_text, ha="center", fontsize=fs + 1)
        ax.text(4.5, 4.17, gate_text, ha="center", fontsize=fs + 1)
        ax.text(6.15, 4.17, d_text, ha="center", fontsize=fs + 1)
        ax.plot([0.8, 0.8], [0.5, -0.35], color="#333333", linewidth=1.2)
        ax.text(0.8, -0.57, b_text, ha="center", fontsize=fs + 1)
    else:
        ax.text(1.95, 3.08, s_text, ha="center", fontsize=fs)
        ax.text(4.5, 3.30, gate_text, ha="center", fontsize=fs)
        ax.text(6.15, 3.08, d_text, ha="center", fontsize=fs)

    if labels:
        ax.text(8.2, 1.3, "P 型衬底", ha="center", fontsize=fs, color="#444444")
        ax.text(1.95, 1.55, "N+ 源", ha="center", fontsize=fs - 1, color="#2f5f4b")
        ax.text(7.05, 1.55, "N+ 漏", ha="center", fontsize=fs - 1, color="#2f5f4b")
    ax.set_xlim(0.2, 9.8)
    ax.set_ylim(-0.85 if leads else 0.2, 4.65 if leads else 3.65)
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs + 1)


def _vgs_inversion(output_dir: Path | None) -> Path:
    """2.2 工作原理：V_GS 低于/高于阈值时沟道是否形成。"""
    fig, axes = panel_grid(2, width=4.8, height=3.0)
    _device(axes[0], channel="none", deplete=True, leads=False, labels=False, fs=9,
            title=r"$V_{GS}<V_{TH}$：只有耗尽层，无沟道")
    axes[0].text(4.5, 1.55, "耗尽层", ha="center", fontsize=8, color="#4a6b85")
    axes[0].text(4.5, 0.85, "表面仍为 P 型\n$I_{DS}\\approx 0$", ha="center", fontsize=8.5, color="#444444")
    _device(axes[1], channel="full", leads=False, labels=False, fs=9,
            title=r"$V_{GS}>V_{TH}$：表面反型成 N 沟道")
    axes[1].annotate("N 型反型层（沟道）", xy=(4.5, 2.12), xytext=(4.5, 1.35), ha="center", fontsize=8.5,
                     color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    axes[1].text(4.5, 0.75, "源漏之间接通\n可流过 $I_{DS}$", ha="center", fontsize=8.5, color="#444444")
    fig.suptitle(r"NMOS 栅压越过阈值：耗尽 $\to$ 反型", fontsize=11)
    return save(fig, "4.3", "mosfet-vgs-inversion", output_dir)


def _three_regions(output_dir: Path | None) -> Path:
    """3.3 线性区：截止/线性/饱和三联剖面与 I-V 工作点连线。"""
    from matplotlib.patches import ConnectionPatch

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.6, 6.4))
    gs = fig.add_gridspec(3, 2, width_ratios=[1.25, 1.0], hspace=0.12, wspace=0.12)
    axs = [fig.add_subplot(gs[i, 0]) for i in range(3)]
    ax_iv = fig.add_subplot(gs[:, 1])

    _device(axs[0], channel="none", deplete=True, leads=False, labels=False, fs=8.5,
            title=r"A 截止：$V_{GS}<V_{TH}$，无沟道")
    axs[0].text(4.5, 1.35, "耗尽层", ha="center", fontsize=8, color="#4a6b85")
    _device(axs[1], channel="full", leads=False, labels=False, fs=8.5,
            title=r"B 线性：$V_{DS}<V_{GS}-V_{TH}$，沟道均匀")
    _device(axs[2], channel="taper", pinch=5.85, thick=0.14, leads=False, labels=False, fs=8.5,
            title=r"C 饱和：$V_{DS}\geq V_{GS}-V_{TH}$，漏端夹断")
    axs[2].annotate("夹断点", xy=(5.85, 2.2), xytext=(5.55, 1.15), ha="center", fontsize=8,
                    color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))

    vth, kn, lam = 0.4, 1.0e-3, 0.05
    vds = np.linspace(0, 1.5, 600)
    ax_iv.plot(vds, np.zeros_like(vds), color=GREY, lw=1.4, ls="--",
               label=r"$V_{GS}=0.3$ V（截止）")
    vov = 1.0 - vth
    ids = np.where(vds < vov, kn * (vov * vds - 0.5 * vds**2),
                   0.5 * kn * vov**2 * (1 + lam * (vds - vov))) * 1e3
    ax_iv.plot(vds, ids, color=PRIMARY, lw=1.9, label=r"$V_{GS}=1.0$ V")
    ax_iv.axvline(vov, color=GREY, ls=":", lw=1.0)
    ax_iv.text(vov + 0.02, 0.36, r"$V_{DS}=V_{GS}-V_{TH}$", fontsize=8, color="#555555",
               rotation=90, va="top")

    pts = {"A": (0.55, 0.0), "B": (0.25, 0.119), "C": (1.15, 0.185)}
    offs = {"A": (0, 14), "B": (-4, 14), "C": (-10, 12)}
    for lab, (x, y) in pts.items():
        ax_iv.plot([x], [y], "o", color=SECONDARY, ms=6, zorder=5)
        ax_iv.annotate(lab, xy=(x, y), xytext=offs[lab], textcoords="offset points",
                       fontsize=9, color=SECONDARY)
        con = ConnectionPatch(xyA=(0.99, 0.45), coordsA=axs["ABC".index(lab)].transAxes,
                              xyB=(x, y), coordsB=ax_iv.transData,
                              color=GREY, lw=0.8, ls="--", alpha=0.8)
        fig.add_artist(con)

    ax_iv.set_xlim(0, 1.5)
    ax_iv.set_ylim(-0.01, 0.4)
    ax_iv.set_xlabel(r"漏源电压 $V_{DS}$ (V)")
    ax_iv.set_ylabel(r"漏极电流 $I_{DS}$ (mA)")
    ax_iv.set_title("输出特性：三个工作点 A / B / C", fontsize=10.5)
    ax_iv.grid(True, ls="--")
    ax_iv.legend(loc="upper left", frameon=False, fontsize=8)
    return save(fig, "4.3", "mosfet-three-regions", output_dir)


def _pinchoff(output_dir: Path | None) -> Path:
    """3.4 饱和区：沟道从均匀变窄到漏端夹断，再随 V_DS 左移。"""
    fig, axes = panel_grid(3, width=3.5, height=2.7)
    _device(axes[0], channel="taper", thick=0.16, drain_thick=0.05, leads=False, labels=False, fs=8,
            title=r"$V_{DS}$ 较小：沟道漏端变窄")
    axes[0].text(4.5, 1.35, "漏端电场更强\n沟道变窄但未断", ha="center", fontsize=8, color="#444444")
    _device(axes[1], channel="taper", pinch=6.3, thick=0.16, leads=False, labels=False, fs=8,
            title=r"$V_{DS}=V_{GS}-V_{TH}$：漏端刚好夹断")
    axes[1].text(4.5, 1.35, "漏端沟道厚度降到 0\n开始进入饱和", ha="center", fontsize=8, color="#444444")
    _device(axes[2], channel="taper", pinch=5.35, thick=0.16, leads=False, labels=False, fs=8,
            title=r"$V_{DS}>V_{GS}-V_{TH}$：夹断点左移")
    axes[2].annotate("夹断点", xy=(5.35, 2.2), xytext=(6.65, 1.62), ha="center", fontsize=8, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axes[2].text(3.85, 0.72, "有效沟道 $L'$ 变短\n多余电压落在夹断区", ha="center", fontsize=8, color="#444444")
    fig.suptitle("饱和的形成：漏端沟道夹断，电流基本封顶", fontsize=11)
    return save(fig, "4.3", "mosfet-pinchoff", output_dir)


def _gm_slope(output_dir: Path | None) -> Path:
    """3.5 跨导：转移曲线工作点斜率与 g_m 随电流的平方根关系。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    vth, kn = 0.4, 1.0e-3
    vgs = np.linspace(vth, 1.2, 300)
    ids = 0.5 * kn * (vgs - vth) ** 2 * 1e3
    ax1.plot(vgs, ids, color=PRIMARY, lw=1.9,
             label=r"$I_{DS}=\frac{1}{2}k_n(V_{GS}-V_{TH})^2$")
    v0 = 1.0
    i0 = 0.5 * kn * (v0 - vth) ** 2 * 1e3
    gm = kn * (v0 - vth) * 1e3
    dv = 0.25
    ax1.plot([v0 - dv, v0 + dv], [i0 - gm * dv, i0 + gm * dv], "--", color=SECONDARY, lw=1.4,
             label="工作点切线")
    ax1.plot([v0], [i0], "o", color=SECONDARY, ms=6)
    ax1.annotate("斜率 $=g_m$\n约 %.1f mA/V" % gm, xy=(v0, i0), xytext=(-112, -8),
                 textcoords="offset points", fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0.4, 1.25)
    ax1.set_ylim(0, 0.35)
    ax1.set_xlabel(r"栅源电压 $V_{GS}$ (V)")
    ax1.set_ylabel(r"漏极电流 $I_{DS}$ (mA)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.set_title(r"跨导就是转移曲线在工作点的斜率", fontsize=10)

    ids2 = np.linspace(0.01, 0.35, 200)
    gm2 = np.sqrt(2 * kn * ids2 * 1e-3) * 1e3
    ax2.plot(ids2, gm2, color=ACCENT, lw=1.9)
    for val in (0.04, 0.16):
        ax2.plot([val], [np.sqrt(2 * kn * val * 1e-3) * 1e3], "o", color=ACCENT, ms=6)
    ax2.text(0.20, 0.34, "电流 ×4 时\n$g_m$ 只 ×2", fontsize=8.5, color="#444444")
    ax2.set_xlim(0, 0.38)
    ax2.set_ylim(0, 0.85)
    ax2.set_xlabel(r"漏极电流 $I_{DS}$ (mA)")
    ax2.set_ylabel(r"跨导 $g_m$ (mA/V)")
    ax2.grid(True, ls="--")
    ax2.set_title(r"$g_m=\sqrt{2k_n I_{DS}}$：电流翻 4 倍只翻 2 倍", fontsize=10)
    return save(fig, "4.3", "mosfet-gm-slope", output_dir)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                                facecolor=fc, edgecolor=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _sat_calc(output_dir: Path | None) -> Path:
    """算一遍：饱和电流与跨导的数值链（C_ox 约 25 fF/um^2，I_DS 约 0.33 mA）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    _box(ax1, 0.6, 7.1, 8.8, 2.2,
         "$t_{ox}=1.4$ nm，$\\varepsilon_{ox}=3.9\\varepsilon_0$\n"
         "$C_{ox}=\\varepsilon_{ox}/t_{ox}\\approx 25$ fF/$\\mu$m$^2$")
    ax1.annotate("", xy=(5.0, 6.25), xytext=(5.0, 7.05),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax1.text(5.2, 6.55, "代入平方律", fontsize=8.5, color="#555555")
    _box(ax1, 0.6, 3.9, 8.8, 2.2,
         "$\\mu_n=0.03$ m$^2$/(V·s)，$W/L=10$\n"
         "$V_{ov}=V_{GS}-V_{TH}=0.3$ V\n"
         "$I_{DS}=\\frac{1}{2}\\mu_n C_{ox}\\frac{W}{L}V_{ov}^2\\approx 0.33$ mA",
         fc="#FFF4E0", ec=ORANGE)
    ax1.annotate("", xy=(5.0, 3.05), xytext=(5.0, 3.85),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax1.text(5.2, 3.35, "$g_m=2I_{DS}/V_{ov}$", fontsize=8.5, color="#555555")
    _box(ax1, 0.6, 0.7, 8.8, 2.2,
         "$g_m=2I_{DS}/V_{ov}\\approx 2.2$ mS\n"
         "$g_m/I_{DS}\\approx 6.7$ V$^{-1}$\n"
         "中等反型区的常见量级",
         fc="#E8F5EE", ec=GREEN)
    ax1.set_title("算一遍：从栅氧厚度到电流与跨导", fontsize=10)

    vov = np.linspace(0, 0.5, 300)
    cox = 2.5e-3
    k = 0.03 * cox * 10 * 1e3
    ids2 = 0.5 * k * vov**2
    ax2.plot(vov, ids2, color=PRIMARY, lw=1.9, label=r"$I_{DS}=\frac{1}{2}k_n' \frac{W}{L} V_{ov}^2$")
    v0, i0 = 0.3, 0.5 * k * 0.09
    gm = k * v0
    ax2.plot([v0 - 0.12, v0 + 0.12], [i0 - gm * 0.12, i0 + gm * 0.12], "--", color=SECONDARY, lw=1.4,
             label="切线：斜率 $g_m$")
    ax2.plot([v0], [i0], "o", color=SECONDARY, ms=6)
    ax2.annotate("$V_{ov}=0.3$ V\n$I_{DS}\\approx 0.33$ mA", xy=(v0, i0), xytext=(-95, 18),
                 textcoords="offset points", fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 0.5)
    ax2.set_ylim(0, 1.0)
    ax2.set_xlabel(r"过驱动电压 $V_{ov}$ (V)")
    ax2.set_ylabel(r"饱和电流 $I_{DS}$ (mA)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="upper left")
    ax2.set_title("代入 V_ov=0.3 V：电流 0.33 mA，切线 2.2 mS", fontsize=10)
    return save(fig, "4.3", "mosfet-sat-calc", output_dir)


def _band(ax, bend, title, inversion=False):
    """能带示意图：表面在 x=0，向下弯曲量 bend。"""
    x = np.linspace(0, 3, 200)
    e = bend * np.exp(-x / 0.8)
    ec = 2.2 - e
    ev = 0.4 - e
    ei = 1.3 - e
    ef = 1.0
    ax.plot(x, ec, color=PRIMARY, lw=1.6)
    ax.plot(x, ev, color=SECONDARY, lw=1.6)
    ax.plot(x, ei, color=GREY, lw=1.0, ls="--")
    ax.axhline(ef, color=ACCENT, lw=1.2, ls="-.")
    ax.text(2.95, ef + 0.07, "$E_F$", ha="right", fontsize=8, color=ACCENT)
    ax.text(2.95, 2.28, "$E_c$", ha="right", fontsize=8, color=PRIMARY)
    ax.text(2.95, 0.48, "$E_v$", ha="right", fontsize=8, color=SECONDARY)
    ax.text(2.95, 1.08, "$E_i$", ha="right", fontsize=8, color=GREY)
    if inversion:
        ax.add_patch(plt_rect(0.0, 0.62, 0.55, 0.34, facecolor=SKY, edgecolor="none", alpha=0.7))
        for yy in (0.70, 0.79, 0.88):
            ax.plot([0.12, 0.45], [yy, yy], "o", color=PRIMARY, ms=2.5)
        ax.text(0.28, 0.38, "电子", ha="center", fontsize=7.5, color=PRIMARY)
    ax.set_xlim(0, 3.1)
    ax.set_ylim(-0.25, 2.6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=9.5)
    for spine in ax.spines.values():
        spine.set_visible(False)


def _vth_components(output_dir: Path | None) -> Path:
    """4.1 阈值电压公式：平带/耗尽/反型三态能带与三项电压叠加。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.2, 5.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.8], hspace=0.45, wspace=0.15)
    axs = [fig.add_subplot(gs[0, i]) for i in range(3)]
    _band(axs[0], 0.0, "(a) 平带：$V_{GS}=V_{FB}$")
    _band(axs[1], 0.3, "(b) 耗尽：能带下弯 $q\\phi_F$")
    _band(axs[2], 0.6, "(c) 反型：下弯 $2q\\phi_F$", inversion=True)
    axs[0].set_ylabel("电子能量（相对值）")
    axs[1].set_xlabel("离硅表面距离（示意）")

    axb = fig.add_subplot(gs[1, :])
    axb.axhline(0, color="#333333", lw=1.0)
    axb.add_patch(plt_rect(-0.9, -0.12, 0.9, 0.24, facecolor="#D9E6F2", edgecolor=PRIMARY))
    axb.add_patch(plt_rect(0.0, -0.12, 0.6, 0.24, facecolor="#FDE6C8", edgecolor=ORANGE))
    axb.add_patch(plt_rect(0.6, -0.12, 0.7, 0.24, facecolor="#D6EFE4", edgecolor=GREEN))
    axb.plot([0.4], [0], "v", color=SECONDARY, ms=9)
    axb.annotate("", xy=(0.4, 0.40), xytext=(0.4, 0.16),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    axb.text(0.4, 0.45, "$V_{TH}\\approx 0.4$ V", ha="center", fontsize=9.5, color=SECONDARY)
    axb.text(-0.45, 0.25, "$V_{FB}$（常为负）\n约 -0.9 V", ha="center", fontsize=8.5)
    axb.text(0.3, -0.42, "$2\\phi_F$\n约 0.6 V", ha="center", fontsize=8.5)
    axb.text(0.95, 0.25, "$Q_{dep}/C_{ox}$\n约 0.7 V", ha="center", fontsize=8.5)
    axb.set_xlim(-1.25, 1.35)
    axb.set_ylim(-0.75, 0.75)
    axb.set_yticks([])
    axb.set_xlabel("电压（V，示意值）：从 0 出发依次叠加三项")
    axb.set_title("阈值电压 = 平带项 + 两倍费米势 + 耗尽电荷折算电压", fontsize=10)
    axb.grid(True, axis="x", ls=":")
    return save(fig, "4.3", "mosfet-vth-components", output_dir)


def _body_effect(output_dir: Path | None) -> Path:
    """4.2 体效应：源衬反偏拉宽耗尽区，V_TH 随 V_SB 上升。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.6, 5.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], hspace=0.35, wspace=0.12)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])
    _device(ax1, channel="full", deplete=True, deplete_h=0.35, leads=False, labels=False, fs=8.5,
            title=r"$V_{SB}=0$：耗尽区较薄")
    ax1.text(4.5, 1.05, "耗尽区 $Q_{dep}$ 小", ha="center", fontsize=8.5, color="#4a6b85")
    _device(ax2, channel="full", deplete=True, deplete_h=0.8, leads=False, labels=False, fs=8.5,
            title=r"$V_{SB}>0$（源衬反偏）：耗尽区变宽")
    ax2.text(4.5, 0.85, "耗尽区 $Q_{dep}$ 增大\n需要更多栅电荷才能反型", ha="center", fontsize=8.5,
             color="#4a6b85")

    vsb = np.linspace(0, 2, 300)
    vth0, phi2, gamma = 0.4, 0.6, 0.3
    vth = vth0 + gamma * (np.sqrt(phi2 + vsb) - np.sqrt(phi2))
    ax3.plot(vsb, vth, color=PRIMARY, lw=1.9)
    ax3.axhline(vth0, color=GREY, ls="--", lw=1.0)
    ax3.text(1.75, vth0 + 0.012, "$V_{TH0}$", fontsize=9, color="#555555")
    slope0 = gamma / (2 * np.sqrt(phi2))
    ax3.plot([0, 0.8], [vth0, vth0 + slope0 * 0.8], "--", color=SECONDARY, lw=1.3)
    ax3.annotate(r"起始斜率 $=\gamma/(2\sqrt{2\phi_F})$", xy=(0.32, vth0 + slope0 * 0.32),
                 xytext=(0.45, 0.415), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.plot([1.0], [0.4 + gamma * (np.sqrt(1.6) - np.sqrt(0.6))], "o", color=PRIMARY)
    ax3.text(1.05, 0.455, r"$V_{SB}=1$ V 时 $V_{TH}$ 约升 0.15 V", fontsize=8.5)
    ax3.set_xlim(0, 2)
    ax3.set_ylim(0.38, 0.68)
    ax3.set_xlabel(r"源衬偏压 $V_{SB}$ (V)")
    ax3.set_ylabel(r"阈值电压 $V_{TH}$ (V)")
    ax3.grid(True, ls="--")
    ax3.set_title(r"体效应：$V_{TH}=V_{TH0}+\gamma(\sqrt{2\phi_F+V_{SB}}-\sqrt{2\phi_F})$", fontsize=10)
    return save(fig, "4.3", "mosfet-body-effect", output_dir)


def _clm(output_dir: Path | None) -> Path:
    """5 沟道长度调制：饱和段外推交于 -1/lambda，夹断点左移使 L' 变短。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.2), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.22})
    vth, kn, lam = 0.4, 1.0e-3, 0.2
    for vgs, c in zip((0.8, 1.0, 1.2, 1.4), COLORS):
        vov = vgs - vth
        vds_sat = np.linspace(vov, 1.5, 100)
        ids_sat = 0.5 * kn * vov**2 * (1 + lam * vds_sat) * 1e3
        ax1.plot(vds_sat, ids_sat, color=c, lw=1.8, label=f"$V_{{GS}}$={vgs:.1f} V")
        vds_ext = np.linspace(-5.0, vov, 60)
        ids_ext = 0.5 * kn * vov**2 * (1 + lam * vds_ext) * 1e3
        ax1.plot(vds_ext, ids_ext, color=c, lw=1.0, ls="--", alpha=0.8)
    ax1.plot([-1 / lam], [0], "*", color=SECONDARY, ms=12, zorder=5)
    ax1.annotate(r"延长线交于 $-1/\lambda=-5$ V", xy=(-5.0, 0.0), xytext=(-4.6, 0.09),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-5.4, 1.6)
    ax1.set_ylim(-0.02, 0.72)
    ax1.set_xlabel(r"漏源电压 $V_{DS}$ (V)（负半轴为延长线）")
    ax1.set_ylabel(r"漏极电流 $I_{DS}$ (mA)")
    ax1.set_title(r"饱和段向上倾斜：外推交于 $-1/\lambda$（示意 $\lambda=0.2$ V$^{-1}$）", fontsize=9.5)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)

    _device(ax2, channel="taper", pinch=5.4, thick=0.14, leads=False, labels=False, fs=8.5,
            title=r"$V_{DS}$ 增大：夹断点左移，有效沟道 $L'$ 变短")
    ax2.plot([2.7, 4.9], [2.06, 2.2], "--", color=SECONDARY, lw=1.2)
    ax2.annotate("", xy=(2.7, 1.55), xytext=(4.9, 1.55),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax2.text(3.8, 1.25, "$L'$（有效沟道）", ha="center", fontsize=8, color=PRIMARY)
    ax2.annotate("", xy=(4.9, 1.55), xytext=(6.3, 1.55),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax2.text(5.6, 1.25, "夹断区", ha="center", fontsize=8, color=ORANGE)
    return save(fig, "4.3", "mosfet-clm", output_dir)


def _short_panel(ax, short):
    """6.1 长短沟道剖面对比：源漏耗尽区分享栅控电荷。"""
    from matplotlib.patches import Polygon

    ax.add_patch(_rect(0.5, 0.5, 9.0, 2.2, "#e6e6e6", "#555555"))
    if short:
        sx, sw = 0.9, 2.4
        dx = 6.7
        gx, gw = 2.5, 4.0
        dep_l, dep_r = 0.8, 0.8
        title = r"短沟道：源漏耗尽区分走电荷"
        note = "有效栅控电荷少\n$V_{TH}$ 降低"
    else:
        sx, sw = 0.9, 1.3
        dx = 7.8
        gx, gw = 2.2, 5.6
        dep_l, dep_r = 0.55, 0.55
        title = r"长沟道：栅控电荷占主导"
        note = "栅极控制大部分耗尽电荷\n$V_{TH}$ 接近长沟道值"
    ax.add_patch(_rect(sx, 2.2, sw, 0.6, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(dx, 2.2, sw, 0.6, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(gx, 2.8, gw, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(gx, 2.9, gw, 0.65, "#b07aa1", "#5b3a5b"))
    # 源漏耗尽区（分享部分）
    ax.add_patch(Polygon([(sx + sw, 2.2), (sx + sw, 1.55), (sx + sw + dep_l, 2.2)],
                         closed=True, facecolor="#F7D9C4", edgecolor=ORANGE, lw=0.8))
    ax.add_patch(Polygon([(dx, 2.2), (dx, 1.55), (dx - dep_r, 2.2)],
                         closed=True, facecolor="#F7D9C4", edgecolor=ORANGE, lw=0.8))
    if short:
        ax.add_patch(Polygon([(sx + sw + dep_l - 0.3, 2.2), (sx + sw, 1.55), (sx + sw + dep_l, 2.2)],
                             closed=True, facecolor="#F7D9C4", edgecolor=ORANGE, lw=0.8, alpha=0.7))
    # 栅控耗尽区（扣除被源漏耗尽区分走的部分）
    ctrl_x0 = sx + sw + dep_l
    ctrl_x1 = dx - dep_r
    ax.add_patch(_rect(ctrl_x0, 1.95, max(0.5, ctrl_x1 - ctrl_x0), 0.25, "#CFE3F5", "#7aa4c8", alpha=0.9))
    ax.text(1.6, 3.75, "源", ha="center", fontsize=8.5)
    ax.text(7.6, 3.75, "漏", ha="center", fontsize=8.5)
    ax.text(4.5, 3.75, "栅", ha="center", fontsize=8.5)
    ax.text(4.5, 1.0, note, ha="center", fontsize=7.8, color="#444444")
    ax.set_xlim(0.3, 9.7)
    ax.set_ylim(0.3, 4.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9.5)


def _short_channel(output_dir: Path | None) -> Path:
    """6.1 阈值电压滚降：长短沟道电荷分享与 V_TH-L 曲线。"""
    fig, axes = panel_grid(3, width=3.4, height=3.0)
    _short_panel(axes[0], short=False)
    _short_panel(axes[1], short=True)
    L = np.linspace(8, 60, 300)
    vth = 0.45 - 0.25 * np.exp(-L / 20.0)
    axes[2].plot(L, vth, color=PRIMARY, lw=1.9)
    axes[2].plot([15], [0.45 - 0.25 * np.exp(-0.75)], "o", color=SECONDARY, ms=6)
    axes[2].annotate("L 越短\nV_TH 越低", xy=(15, 0.45 - 0.25 * np.exp(-0.75)), xytext=(22, 0.31),
                     fontsize=8.5, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axes[2].axhline(0.45, color=GREY, ls="--", lw=1.0)
    axes[2].text(58, 0.455, "长沟道极限", ha="right", fontsize=8, color="#555555")
    axes[2].set_xlim(8, 60)
    axes[2].set_ylim(0.26, 0.48)
    axes[2].set_xlabel("沟道长度 L (nm)")
    axes[2].set_ylabel(r"阈值电压 $V_{TH}$ (V)")
    axes[2].grid(True, ls="--")
    axes[2].set_title(r"滚降：$\Delta V_{TH}\propto e^{-L/(2l_t)}$", fontsize=9.5)
    return save(fig, "4.3", "mosfet-short-channel", output_dir)


def _dibl(output_dir: Path | None) -> Path:
    """6.2 DIBL：漏压拉低源端势垒，阈值随 V_DS 线性下降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    x = np.linspace(0, 10, 400)
    for vds, c, ls, lab in ((0.0, PRIMARY, "-", "$V_{DS}$ 低"), (1.2, SECONDARY, "--", "$V_{DS}$ 高")):
        ec = 0.25 + 0.75 * np.exp(-((x - 2.2) / 1.1) ** 2) - 0.40 * vds * (x / 10.0)
        ax1.plot(x, ec, color=c, ls=ls, lw=1.8, label=lab)
    ax1.annotate("", xy=(2.2, 1.0 - 0.40 * 1.2 * 0.22), xytext=(2.2, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(2.35, 0.88, r"势垒降低 $\Delta V_{TH}$", fontsize=8.5, color=ORANGE)
    ax1.text(0.2, 0.05, "源", fontsize=9)
    ax1.text(9.4, 0.05, "漏", fontsize=9)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 1.35)
    ax1.set_xlabel(r"沿沟道位置（源 $\to$ 漏）")
    ax1.set_ylabel("电子势能 (eV)")
    ax1.set_title("漏压升高把源端势垒拉低", fontsize=10)
    ax1.legend(frameon=False, fontsize=8, loc="upper right")

    vds = np.linspace(0, 1.2, 100)
    sigma = 0.1
    ax2.plot(vds, -sigma * vds, color=PRIMARY, lw=1.9)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.annotate(r"斜率 $=-\sigma=-0.1$ V/V", xy=(0.7, -0.07), xytext=(0.15, -0.105),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(0, 1.2)
    ax2.set_ylim(-0.14, 0.02)
    ax2.set_xlabel(r"漏源电压 $V_{DS}$ (V)")
    ax2.set_ylabel(r"阈值漂移 $\Delta V_{TH}$ (V)")
    ax2.grid(True, ls="--")
    ax2.set_title(r"$\Delta V_{TH(DIBL)}=-\sigma V_{DS}$", fontsize=10)
    return save(fig, "4.3", "mosfet-dibl", output_dir)


def _velocity_sat(output_dir: Path | None) -> Path:
    """6.3 速度饱和：漂移速度封顶与饱和电流线性化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    E = np.linspace(0, 80, 300)
    mu_cm = 300.0
    vsat = 1.0e7
    xx = mu_cm * E * 1e3 / vsat
    v_drift = vsat * xx / np.sqrt(1 + xx**2)
    ax1.plot(E, v_drift / 1e7, color=PRIMARY, lw=1.9, label="实际漂移速度")
    ax1.plot(E, mu_cm * E * 1e3 / 1e7, "--", color=GREY, lw=1.2, label=r"低场线性 $\mu E$")
    ax1.axhline(1.0, color=SECONDARY, ls=":", lw=1.2)
    ax1.text(48, 1.04, r"$v_{sat}=10^7$ cm/s", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 80)
    ax1.set_ylim(0, 1.5)
    ax1.set_xlabel("电场 E (kV/cm)")
    ax1.set_ylabel(r"漂移速度 ($10^7$ cm/s)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title(r"高场下速度封顶在 $v_{sat}$", fontsize=10)

    vov = np.linspace(0, 1.0, 300)
    cox, w, L, mu = 2.5e-3, 1e-6, 100e-9, 0.03
    i_lin = 1e5 * cox * w * vov * 1e3
    i_sq = 0.5 * mu * cox * (w / L) * vov**2 * 1e3
    ax2.plot(vov, i_lin, color=SECONDARY, lw=1.9, label="速度饱和：随过驱动线性")
    ax2.plot(vov, i_sq, color=PRIMARY, lw=1.9, ls="--", label="长沟道平方律")
    ax2.axvline(0.667, color=GREY, ls=":", lw=1.0)
    ax2.text(0.69, 0.30, r"交点 $V_{ov}=2v_{sat}L/\mu$", fontsize=8, color="#555555")
    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 0.42)
    ax2.set_xlabel(r"过驱动电压 $V_{ov}$ (V)")
    ax2.set_ylabel(r"饱和电流 $I_{DS}$ (mA)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="upper left")
    ax2.set_title(r"短沟道：$I_{DS(sat)}=v_{sat}C_{ox}W(V_{GS}-V_{TH})$", fontsize=9.5)
    return save(fig, "4.3", "mosfet-velocity-sat", output_dir)


def _hot_carrier(output_dir: Path | None) -> Path:
    """6.4 热载流子效应：高场加速、碰撞电离与注入栅氧。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    _device(ax, channel="taper", pinch=5.75, thick=0.12, leads=False, labels=False, fs=9)
    ax.set_ylim(0.2, 4.35)
    for x in (3.1, 3.8, 4.5, 5.1, 5.5):
        ax.plot([x], [2.11], "o", color=PRIMARY, ms=3.5)
    ax.annotate("", xy=(5.55, 2.11), xytext=(2.95, 2.11),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(4.2, 1.85, "电子被高场加速", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("热载流子注入栅氧", xy=(5.35, 2.28), xytext=(6.25, 3.55), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1))
    ax.plot([5.55], [2.11], "*", color=ORANGE, ms=11)
    ax.text(5.75, 1.65, "碰撞电离", fontsize=8, color=ORANGE)
    ax.text(4.5, 1.0, "注入电荷在栅氧中形成陷阱：$V_{TH}$ 漂移、$g_m$ 退化、可靠性下降",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("热载流子效应：漏端高电场把电子加速并注入栅氧", fontsize=10.5)
    return save(fig, "4.3", "mosfet-hot-carrier", output_dir)


def _subthreshold(output_dir: Path | None) -> Path:
    """7.1 亚阈值电流：对数坐标下的指数直线与线性坐标下的“贴地”。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    vt, n, vth, i0, kn = 0.026, 1.3, 0.4, 1e-6, 1e-3
    vgs = np.linspace(0, 0.8, 600)
    sub = i0 * np.exp((vgs - vth) / (n * vt))
    ids = np.where(vgs < vth, sub, i0 + 0.5 * kn * (vgs - vth) ** 2)
    for ax in (ax1, ax2):
        ax.axvspan(0, vth, color=GREY, alpha=0.10)
        ax.axvline(vth, color=GREY, ls=":", lw=1.0)
        ax.set_xlim(0, 0.8)
        ax.set_xlabel(r"栅源电压 $V_{GS}$ (V)")
    ax1.semilogy(vgs, ids, color=PRIMARY, lw=1.9)
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.text(0.04, 3e-12, "亚阈值区\n直线（指数）", fontsize=8.5, color=PRIMARY)
    ax1.text(0.46, 2e-5, "导通区\n平方律", fontsize=8.5, color=PRIMARY)
    ax1.text(vth + 0.02, 2e-11, r"$V_{TH}$", fontsize=9, color="#555555")
    ax1.set_ylim(1e-12, 1e-4)
    ax1.set_ylabel(r"漏极电流 $I_{DS}$ (A，对数)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("对数坐标：阈值以下仍是直线", fontsize=10)

    ax2.plot(vgs, ids * 1e6, color=PRIMARY, lw=1.9)
    ax2.text(0.03, 45, "阈值以下看似关断\n实际仍有漏电", fontsize=8.5, color="#444444")
    ax2.set_ylim(0, 95)
    ax2.set_ylabel(r"漏极电流 $I_{DS}$ ($\mu$A)")
    ax2.grid(True, ls="--")
    ax2.set_title("线性坐标：阈值以下几乎贴地", fontsize=10)
    return save(fig, "4.3", "mosfet-subthreshold", output_dir)


def _subthreshold_ss(output_dir: Path | None) -> Path:
    """7.2 亚阈值摆幅：理想 60 mV/dec 与实际 80~100 mV/dec。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    vth, i0 = 0.6, 1e-6
    vgs = np.linspace(0.08, 0.6, 400)
    cases = [
        (0.0599, "理想极限：n=1，SS≈60 mV/dec", GREY, "--"),
        (0.085, "实际：n=1.42，SS≈85 mV/dec", PRIMARY, "-"),
        (0.100, "实际：n=1.67，SS≈100 mV/dec", SECONDARY, "-."),
    ]
    for ss, lab, c, ls in cases:
        ids = i0 * 10 ** ((vgs - vth) / ss)
        ax.semilogy(vgs, ids, color=c, ls=ls, lw=1.8, label=lab)
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ss_a = 0.085
    x1 = vth + ss_a * np.log10(1e-8 / i0)
    x2 = vth + ss_a * np.log10(1e-9 / i0)
    ax.plot([x1, x2], [1e-8, 1e-9], "o", color=PRIMARY, ms=5)
    ax.plot([x2, x1], [1e-9, 1e-9], ":", color=PRIMARY, lw=1.0)
    ax.annotate("", xy=(x1, 1e-8), xytext=(x1, 1e-9),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.annotate("SS = 降一个数量级\n所需的 $\\Delta V_{GS}$ 约 85 mV",
                xy=(x1, 3e-9), xytext=(0.16, 2e-9), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0.08, 0.62)
    ax.set_ylim(1e-15, 1e-6)
    ax.set_xlabel(r"栅源电压 $V_{GS}$ (V)")
    ax.set_ylabel(r"漏极电流 $I_{DS}$ (A，对数)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("亚阈值摆幅：越陡（SS 越小）关得越快，室温极限约 60 mV/dec", fontsize=10)
    return save(fig, "4.3", "mosfet-subthreshold-ss", output_dir)


def _parasitic_caps(output_dir: Path | None) -> Path:
    """8.1 寄生电容：剖面上五个电容位置与随工作区变化。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 3.8), gridspec_kw={"width_ratios": [1.45, 1.0]})
    _device(ax1, channel="full", leads=False, labels=False, fs=9)
    marks = [
        ("1", 2.82, 2.38),
        ("2", 6.18, 2.38),
        ("3", 4.5, 2.72),
        ("4", 1.9, 1.75),
        ("5", 7.1, 1.75),
    ]
    for lab, x, y in marks:
        ax1.text(x, y, lab, ha="center", va="center", fontsize=8,
                 bbox=dict(boxstyle="circle,pad=0.18", facecolor="white", edgecolor=PRIMARY))
    ax1.set_title("五个寄生电容的位置", fontsize=10)

    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    rows = [
        ("1  $C_{gs}=C_{ox}WL_{ov}$", "栅-源重叠电容", PRIMARY),
        ("2  $C_{gd}=C_{ox}WL_{ov}$", "栅-漏重叠（Miller），饱和区约 0", SECONDARY),
        ("3  $C_{gb}=C_{ox}WL$", "栅-衬底，饱和区被夹断隔离", ACCENT),
        ("4  $C_{sb}=C_j A+C_{jsw}P$", "源-衬底结电容", ORANGE),
        ("5  $C_{db}=C_j A+C_{jsw}P$", "漏-衬底结电容", PURPLE),
    ]
    for i, (left, right, c) in enumerate(rows):
        y = 8.9 - i * 1.45
        ax2.text(0.1, y, left, fontsize=8.8, color=c, va="center")
        ax2.text(0.1, y - 0.55, right, fontsize=8.2, color="#444444", va="center")
    ax2.text(0.1, 1.0, "随工作区变化：线性区 $C_{gb}$ 大；\n饱和区 $C_{gd}$、$C_{gb}$ 明显减小",
             fontsize=8.5, color="#333333", va="center")
    ax2.set_title("名称与量级", fontsize=10)
    return save(fig, "4.3", "mosfet-parasitic-caps", output_dir)


def _parasitic_res(output_dir: Path | None) -> Path:
    """8.2 寄生电阻：接触、扩散区、LDD 三段串联。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    ax.add_patch(_rect(0.5, 0.5, 9.0, 2.2, "#e6e6e6", "#555555"))
    ax.add_patch(_rect(0.9, 2.2, 1.3, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(7.8, 2.2, 1.3, 0.7, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(2.2, 2.2, 0.5, 0.28, "#c9ead9", "#3f7f63"))
    ax.add_patch(_rect(6.3, 2.2, 0.5, 0.28, "#c9ead9", "#3f7f63"))
    ax.add_patch(_rect(1.35, 2.3, 0.35, 0.7, "#333333", "#111111"))
    ax.add_patch(_rect(8.3, 2.3, 0.35, 0.7, "#333333", "#111111"))
    ax.add_patch(_rect(2.7, 2.2, 3.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(2.7, 2.3, 3.6, 0.85, "#b07aa1", "#5b3a5b"))
    ax.add_patch(_rect(2.48, 2.2, 0.22, 0.55, "#cccccc", "#666666"))
    ax.add_patch(_rect(6.3, 2.2, 0.22, 0.55, "#cccccc", "#666666"))
    ax.annotate("$R_{contact}$", xy=(1.52, 2.85), xytext=(0.45, 3.35), fontsize=8.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("$R_{diffusion}$", xy=(1.75, 2.55), xytext=(1.15, 4.1), fontsize=8.8, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("$R_{LDD}$", xy=(2.45, 2.5), xytext=(2.35, 3.5), fontsize=8.8, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(4.5, 3.45, "栅极", ha="center", fontsize=8.5, color="#5b3a5b")
    ax.text(4.5, 1.55, "$R_{sd}=R_{contact}+R_{diffusion}+R_{LDD}$", ha="center", fontsize=9.5,
            color="#333333")
    ax.text(4.5, 0.95, "LDD（轻掺杂漏）缓解热载流子，但引入额外串联电阻", ha="center",
            fontsize=8.2, color="#444444")
    ax.set_xlim(0.3, 9.7)
    ax.set_ylim(0.3, 4.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("源漏寄生电阻：接触、扩散区与 LDD 串联", fontsize=10.5)
    return save(fig, "4.3", "mosfet-parasitic-res", output_dir)


def _latchup_trigger(output_dir: Path | None) -> Path:
    """9.2 闩锁触发条件：正反馈环与三个条件。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    _box(ax, 0.4, 4.25, 3.3, 1.2, "1 触发：外部电流注入\n或电压过冲", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _box(ax, 6.2, 4.25, 3.4, 1.2, "2 衬底/阱电阻压降\n使发射结正偏（约 0.6 V）", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax, 3.2, 1.35, 3.6, 1.3, "3 寄生 NPN、PNP 导通\n$\\beta_{NPN}\\cdot\\beta_{PNP}>1$",
         fc="#E8F5EE", ec=GREEN, fs=8.5)
    ax.annotate("", xy=(6.2, 4.85), xytext=(3.7, 4.85),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax.annotate("", xy=(7.4, 2.65), xytext=(7.4, 4.25),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax.annotate("", xy=(6.8, 2.0), xytext=(7.4, 2.65),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax.annotate("正反馈：电流越滚越大，\n撤掉触发后仍自锁",
                xy=(6.75, 2.0), xytext=(5.05, 3.55), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1))
    ax.text(5.0, 0.55, "三个条件同时满足 $\\to$ 电源到地形成低阻通路，电流剧增甚至烧毁",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_title("闩锁效应：寄生双极晶体管的正反馈环", fontsize=10.5)
    return save(fig, "4.3", "cmos-latchup-trigger", output_dir)


def _latchup_guardring(output_dir: Path | None) -> Path:
    """9.3 预防措施：保护环与阱/衬底接触。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.0)
    ax.add_patch(_rect(0.3, 0.5, 9.4, 2.2, "#e6e6e6", "#555555"))
    ax.add_patch(_rect(5.0, 0.5, 4.4, 2.2, "#dce8f2", "#7aa4c8"))
    ax.text(1.2, 1.75, "P 型衬底", fontsize=8.5, color="#444444")
    ax.text(8.0, 1.75, "N 阱", fontsize=8.5, color="#2b5f85")
    # NMOS
    ax.add_patch(_rect(1.1, 2.2, 0.9, 0.5, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(2.5, 2.2, 0.9, 0.5, "#9fd8c2", "#3f7f63"))
    ax.add_patch(_rect(1.9, 2.7, 0.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(1.9, 2.8, 0.6, 0.5, "#b07aa1", "#5b3a5b"))
    # P+ guard ring
    ax.add_patch(_rect(0.45, 2.2, 0.45, 0.5, "#f4c7b8", "#b5562e"))
    ax.add_patch(_rect(3.65, 2.2, 0.45, 0.5, "#f4c7b8", "#b5562e"))
    # PMOS
    ax.add_patch(_rect(5.5, 2.2, 0.9, 0.5, "#f4c7b8", "#b5562e"))
    ax.add_patch(_rect(6.9, 2.2, 0.9, 0.5, "#f4c7b8", "#b5562e"))
    ax.add_patch(_rect(6.3, 2.7, 0.6, 0.1, "#f0c808", "#8a6d00"))
    ax.add_patch(_rect(6.3, 2.8, 0.6, 0.5, "#b07aa1", "#5b3a5b"))
    # N+ guard ring in well
    ax.add_patch(_rect(8.35, 2.2, 0.55, 0.5, "#9fd8c2", "#3f7f63"))
    ax.text(2.25, 3.65, "NMOS", ha="center", fontsize=8.5)
    ax.text(6.6, 3.65, "PMOS", ha="center", fontsize=8.5)
    ax.annotate("P+ 保护环\n接 GND", xy=(0.68, 2.7), xytext=(0.45, 4.05), fontsize=8, color="#b5562e",
                arrowprops=dict(arrowstyle="->", color="#b5562e", lw=0.9))
    ax.annotate("N+ 保护环\n接 VDD", xy=(8.62, 2.7), xytext=(8.0, 4.05), fontsize=8, color="#2f6b52",
                arrowprops=dict(arrowstyle="->", color="#2f6b52", lw=0.9))
    ax.text(4.5, 0.95, "保护环收集少子、降低 $R_{sub}$ / $R_{well}$；接触越密，寄生电阻越小",
            ha="center", fontsize=8.2, color="#333333")
    ax.set_xlim(0.2, 9.8)
    ax.set_ylim(0.2, 4.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("预防闩锁：P+ / N+ 保护环与密集的衬底、阱接触", fontsize=10.5)
    return save(fig, "4.3", "cmos-latchup-guardring", output_dir)


def _process_corners(output_dir: Path | None) -> Path:
    """10.1 工艺角：FF/TT/SS 的 I_DS-V_GS 偏移与五个角的位置。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    vgs = np.linspace(0.2, 1.4, 400)
    cox = 2.5e-3
    for lab, vth, mu, c in (("FF 快-快", 0.33, 0.033, SECONDARY),
                            ("TT 典型", 0.40, 0.030, PRIMARY),
                            ("SS 慢-慢", 0.47, 0.027, ACCENT)):
        k = mu * cox * 10 * 1e3
        ids = np.where(vgs > vth, 0.5 * k * (vgs - vth) ** 2, 0.0)
        ax1.plot(vgs, ids, color=c, lw=1.8, label=lab)
    ax1.set_xlim(0.2, 1.4)
    ax1.set_ylim(0, 0.62)
    ax1.set_xlabel(r"栅源电压 $V_{GS}$ (V)")
    ax1.set_ylabel(r"漏极电流 $I_{DS}$ (mA)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.set_title("同一栅压下：FF 电流大、SS 电流小", fontsize=10)

    ax2.set_xlim(-1.7, 1.7)
    ax2.set_ylim(-1.7, 1.7)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    corners = [
        ("TT", 0, 0, PRIMARY),
        ("FF", 1, 1, SECONDARY),
        ("SS", -1, -1, ACCENT),
        ("FS", 1, -1, ORANGE),
        ("SF", -1, 1, PURPLE),
    ]
    for name, x, y, c in corners:
        ax2.text(x, y, name, ha="center", va="center", fontsize=10, color=c,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=c))
    ax2.text(0, -1.5, "NMOS：慢 - 典型 - 快", ha="center", fontsize=8.5, color="#333333")
    ax2.text(-1.55, 0, "PMOS\n慢-典型-快", ha="center", va="center", fontsize=7.5, color="#333333", rotation=90)
    ax2.set_title("五个工艺角：NMOS / PMOS 快慢组合", fontsize=10)
    return save(fig, "4.3", "mosfet-process-corners", output_dir)


def _pvt_temp(output_dir: Path | None) -> Path:
    """10.2 PVT：温度对迁移率、阈值与电流的两股相反作用。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    T = np.linspace(250, 420, 200)
    T0 = 300.0
    k_mu, alpha = 1.7, 0.0015
    mu_rel = (T / T0) ** (-k_mu)
    vth = 0.4 - alpha * (T - T0)
    ax1.plot(T, mu_rel, color=PRIMARY, lw=1.9, label="迁移率（相对 300 K）")
    ax1.set_xlim(250, 420)
    ax1.set_ylim(0.5, 1.5)
    ax1.set_xlabel("温度 T (K)")
    ax1.set_ylabel("迁移率（归一化）", color=PRIMARY)
    ax1.tick_params(axis="y", colors=PRIMARY)
    ax1.grid(True, ls="--")
    ax1b = ax1.twinx()
    ax1b.plot(T, vth, color=SECONDARY, lw=1.9, label=r"$V_{TH}$ (V)")
    ax1b.set_ylim(0.2, 0.5)
    ax1b.set_ylabel(r"$V_{TH}$ (V)", color=SECONDARY)
    ax1b.tick_params(axis="y", colors=SECONDARY)
    ax1.text(255, 1.42, "迁移率随 T 升高而下降", fontsize=8, color=PRIMARY)
    ax1.text(255, 0.57, r"$V_{TH}$ 随 T 升高而下降（约 1.5 mV/K）", fontsize=8, color=SECONDARY)
    ax1.set_title("升温：迁移率降，阈值也降", fontsize=10)

    for vgs, c in ((0.85, SECONDARY), (0.93, ACCENT), (1.05, PRIMARY)):
        vth_T = 0.4 - alpha * (T - T0)
        i_rel = (T / T0) ** (-k_mu) * ((vgs - vth_T) / (vgs - 0.4)) ** 2
        ax2.plot(T, i_rel, color=c, lw=1.8)
    ax2.axhline(1.0, color=GREY, ls="--", lw=0.9)
    ax2.set_xlim(250, 420)
    ax2.set_ylim(0.85, 1.15)
    ax2.set_xlabel("温度 T (K)")
    ax2.set_ylabel(r"$I_{DS}$ 相对 300 K")
    ax2.grid(True, ls="--")
    ax2.text(325, 1.09, r"$V_{GS}=0.85$ V：升温升", fontsize=7.5, color=SECONDARY)
    ax2.text(325, 1.025, r"$0.93$ V：ZTC", fontsize=7.5, color=ACCENT)
    ax2.text(325, 0.94, r"$V_{GS}=1.05$ V：升温降", fontsize=7.5, color=PRIMARY)
    ax2.set_title("两股作用相抵：存在零温度系数点", fontsize=10)
    return save(fig, "4.3", "mosfet-pvt-temp", output_dir)
