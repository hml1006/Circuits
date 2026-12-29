"""2.4 FET：转移特性、自给偏压负载线与沟道形成。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.4"]


def _transfer_channel(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_t, ax_c) = plt.subplots(
        1, 2, figsize=(11.4, 4.1), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    # (a) 转移特性与自给偏压负载线
    vgs_e = np.linspace(2.0, 6.0, 300)
    id_e = 0.5 * (vgs_e - 2.0) ** 2
    ax_t.plot(vgs_e, id_e, color=SECONDARY, label="增强型：$I_D=K(V_{GS}-V_{TH})^2$")

    vgs_d = np.linspace(-4.0, 0.0, 300)
    id_d = 8.0 * (1.0 - vgs_d / -4.0) ** 2
    ax_t.plot(vgs_d, id_d, color=PRIMARY, label="JFET/耗尽型：平方律")

    vgs_line = np.linspace(-2.4, 0.0, 50)
    ax_t.plot(vgs_line, -vgs_line, color=OKABE_ITO["black"], linestyle="--",
              linewidth=1.1, label="自给偏压 $V_{GS}=-I_DR_S$")
    ax_t.plot([-2.0], [2.0], "o", color=ACCENT, zorder=4)
    ax_t.annotate("Q 点\n$V_{GSQ}$=-2 V\n$I_{DQ}$=2 mA", xy=(-2.0, 2.0),
                  xytext=(-3.7, 3.1), fontsize=8.5, color=ACCENT,
                  arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))

    ax_t.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(2.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_t.annotate("$V_{TH}$=2 V", xy=(2.0, 7.4), xytext=(2.15, 7.4),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_t.set_xlim(-4.4, 6.4)
    ax_t.set_ylim(-0.3, 8.4)
    ax_t.set_xlabel("$V_{GS}$ (V)")
    ax_t.set_ylabel("$I_D$ (mA)")
    ax_t.set_title("(a) 转移特性：栅压控制漏流")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper left", frameon=False, fontsize=8)

    # (b) 增强型 MOSFET 沟道形成示意
    ax_c.set_axis_off()

    def draw_device(x0: float, channel: bool, label: str):
        w = 1.12
        ax_c.add_patch(plt.Rectangle((x0, 0.18), w, 0.16,
                                     facecolor="#cfe3f3", edgecolor=PRIMARY))
        ax_c.text(x0 + w / 2, 0.26, "衬底 (P)", ha="center", va="center", fontsize=8.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.08, 0.34), 0.26, 0.12,
                                     facecolor=ACCENT, edgecolor=ACCENT))
        ax_c.add_patch(plt.Rectangle((x0 + w - 0.34, 0.34), 0.26, 0.12,
                                     facecolor=ACCENT, edgecolor=ACCENT))
        ax_c.text(x0 + 0.21, 0.40, "N+", ha="center", va="center", fontsize=8)
        ax_c.text(x0 + w - 0.21, 0.40, "N+", ha="center", va="center", fontsize=8)
        ax_c.text(x0 + 0.10, 0.12, "源 S", ha="center", va="center", fontsize=8.5)
        ax_c.text(x0 + w - 0.10, 0.12, "漏 D", ha="center", va="center", fontsize=8.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.10, 0.50), w - 0.20, 0.05,
                                     facecolor="#f2f2f2", edgecolor=OKABE_ITO["grey"]))
        ax_c.text(x0 + w / 2, 0.525, "栅氧化层", ha="center", va="center", fontsize=7.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.10, 0.56), w - 0.20, 0.10,
                                     facecolor="#e9e2f3", edgecolor=SECONDARY))
        ax_c.text(x0 + w / 2, 0.61, "栅极 G", ha="center", va="center", fontsize=8.5)
        if channel:
            ax_c.add_patch(plt.Rectangle((x0 + 0.16, 0.44), w - 0.32, 0.045,
                                         facecolor=SECONDARY, alpha=0.85))
            ax_c.text(x0 + w / 2, 0.39, "反型沟道", ha="center", va="center",
                      fontsize=8, color=SECONDARY)
        else:
            for xx in np.linspace(x0 + 0.18, x0 + w - 0.18, 8):
                ax_c.plot([xx, xx], [0.43, 0.50], color=OKABE_ITO["grey"],
                          linewidth=0.8)
            ax_c.text(x0 + w / 2, 0.39, "耗尽、无沟道", ha="center", va="center",
                      fontsize=8, color=OKABE_ITO["grey"])
        ax_c.text(x0 + w / 2, 0.73, label, ha="center", va="center", fontsize=9.5)

    draw_device(0.02, channel=False, label="$V_{GS}<V_{TH}$：截止")
    draw_device(1.22, channel=True, label="$V_{GS}>V_{TH}$：导通")
    ax_c.annotate("", xy=(1.10, 0.82), xytext=(0.70, 0.82),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax_c.text(0.90, 0.85, "增大栅压", ha="center", va="bottom", fontsize=8.5,
              color=PRIMARY)
    ax_c.text(0.02, 0.94, "(b) 增强型 MOSFET：栅压感生沟道",
              fontsize=10, va="top")
    ax_c.set_xlim(0, 2.40)
    ax_c.set_ylim(0.02, 0.98)

    fig.tight_layout()
    return save_svg(fig, "2.4", "fet-transfer-channel", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.4）：输出特性、偏置电路、小信号模型、功率管等
# ---------------------------------------------------------------------------

import schemdraw.elements as elm  # noqa: E402

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    circuit,
    panel_grid,
    plt_rect,
    save,
)


def _cap_plates(ax, p1, p2, label=None, color="#333333", plate=0.16, gap=0.05, lw=1.4,
                label_off=(0.0, 0.0), fontsize=9):
    """在 p1、p2 之间画电容符号（两块平行极板）并标 label。"""
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    mid = (p1 + p2) / 2
    d = p2 - p1
    u = d / np.hypot(*d)
    n = np.array([-u[1], u[0]])
    a = mid - u * gap / 2
    b = mid + u * gap / 2
    ax.plot([p1[0], a[0]], [p1[1], a[1]], color=color, lw=lw)
    ax.plot([b[0], p2[0]], [b[1], p2[1]], color=color, lw=lw)
    for c in (a, b):
        ax.plot([c[0] - n[0] * plate / 2, c[0] + n[0] * plate / 2],
                [c[1] - n[1] * plate / 2, c[1] + n[1] * plate / 2], color=color, lw=lw + 0.4)
    if label:
        ax.text(mid[0] + label_off[0], mid[1] + label_off[1], label, ha="center", va="center",
                fontsize=fontsize, color=color)


def _enhance_deplete(output_dir: Path | None) -> Path:
    """增强型 vs 耗尽型：剖面对比、电路符号、转移特性（V_TH=2 V, K=0.5 mA/V^2；V_P=-4 V, I_DSS=8 mA）。"""
    fig, (ax_d, ax_s, ax_t) = panel_grid(
        3, width=4.3, height=4.0, width_ratios=[1.28, 0.70, 1.05]
    )

    def device(ax, y0: float, deplete: bool):
        x0, w = 0.45, 1.22
        ax.add_patch(plt_rect(x0, y0 + 0.18, w, 0.16, facecolor="#cfe3f3", edgecolor=PRIMARY, lw=0.9))
        ax.text(x0 + w / 2, y0 + 0.26, "P 型衬底", ha="center", va="center", fontsize=8.5)
        for xx in (x0 + 0.08, x0 + w - 0.34):
            ax.add_patch(plt_rect(xx, y0 + 0.34, 0.26, 0.12, facecolor=SKY, edgecolor=PRIMARY, lw=0.8))
        ax.text(x0 + 0.21, y0 + 0.40, "N+", ha="center", va="center", fontsize=7.5)
        ax.text(x0 + w - 0.21, y0 + 0.40, "N+", ha="center", va="center", fontsize=7.5)
        ax.text(x0 + 0.10, y0 + 0.11, "源 S", ha="center", va="center", fontsize=8)
        ax.text(x0 + w - 0.10, y0 + 0.11, "漏 D", ha="center", va="center", fontsize=8)
        ax.add_patch(plt_rect(x0 + 0.10, y0 + 0.50, w - 0.20, 0.07, facecolor="#f2f2f2",
                              edgecolor=GREY, lw=0.8))
        ax.add_patch(plt_rect(x0 + 0.10, y0 + 0.57, w - 0.20, 0.10, facecolor="#e9e2f3",
                              edgecolor=SECONDARY, lw=1.0))
        ax.text(x0 + w / 2, y0 + 0.62, "栅极 G", ha="center", va="center", fontsize=8.5)
        if deplete:
            for xx in np.linspace(x0 + 0.17, x0 + w - 0.17, 5):
                ax.text(xx, y0 + 0.535, "+", ha="center", va="center", fontsize=8, color=SECONDARY)
            ax.add_patch(plt_rect(x0 + 0.16, y0 + 0.435, w - 0.32, 0.06, facecolor=ACCENT, alpha=0.85,
                                  lw=0))
            ax.text(x0 + w + 0.05, y0 + 0.465, "预置 N 沟道", color=ACCENT, fontsize=7.5, va="center",
                    ha="left")
            ax.text(x0 + w + 0.05, y0 + 0.535, "氧化层含正离子", color=SECONDARY, fontsize=7.2,
                    va="center", ha="left")
        else:
            for xx in np.linspace(x0 + 0.20, x0 + w - 0.20, 8):
                ax.plot([xx, xx], [y0 + 0.43, y0 + 0.50], color=GREY, lw=0.8)
            ax.text(x0 + w / 2, y0 + 0.465, "无沟道", ha="center", va="center", fontsize=7.5,
                    color="#555555", bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    device(ax_d, 0.92, deplete=False)
    ax_d.text(1.40, 1.72, "增强型：$V_{GS}=0$ 时无沟道", ha="center", fontsize=8.5)
    device(ax_d, 0.04, deplete=True)
    ax_d.text(1.40, 0.84, "耗尽型：$V_{GS}=0$ 已有沟道", ha="center", fontsize=8.5)
    ax_d.set_xlim(0, 2.85)
    ax_d.set_ylim(0.0, 1.82)
    ax_d.set_axis_off()
    ax_d.set_title("(a) 剖面对比", fontsize=10)

    def symbol(ax, cx: float, cy: float, kind: str):
        gx, chx = cx - 0.10, cx + 0.02
        ax.plot([gx, gx], [cy - 0.12, cy + 0.12], color="black", lw=1.6)
        ax.plot([gx - 0.13, gx], [cy, cy], color="black", lw=1.3)
        if kind == "enh":
            for yy in (cy - 0.12, cy - 0.03, cy + 0.06):
                ax.plot([chx, chx], [yy, yy + 0.06], color="black", lw=1.6)
        else:
            ax.plot([chx, chx], [cy - 0.12, cy + 0.12], color="black", lw=1.6)
        ax.plot([chx, chx + 0.12], [cy + 0.09, cy + 0.09], color="black", lw=1.3)
        ax.plot([chx + 0.12, chx + 0.12], [cy + 0.09, cy + 0.21], color="black", lw=1.3)
        ax.plot([chx, chx + 0.12], [cy - 0.09, cy - 0.09], color="black", lw=1.3)
        ax.plot([chx + 0.12, chx + 0.12], [cy - 0.09, cy - 0.21], color="black", lw=1.3)
        if kind == "jfet":
            ax.annotate("", xy=(chx, cy), xytext=(gx + 0.01, cy),
                        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))
        else:
            ax.annotate("", xy=(chx + 0.01, cy - 0.09), xytext=(chx + 0.11, cy - 0.09),
                        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.1))

    for cy, kind, name in (
        (1.50, "enh", "增强型：沟道虚线"),
        (0.95, "dep", "耗尽型：沟道实线"),
        (0.40, "jfet", "JFET：栅极箭头向内"),
    ):
        symbol(ax_s, 0.40, cy, kind)
        ax_s.text(0.42, cy - 0.26, name, ha="center", va="top", fontsize=7.5, color="#333333")
    ax_s.set_xlim(0, 0.92)
    ax_s.set_ylim(0.0, 1.78)
    ax_s.set_axis_off()
    ax_s.set_title("(b) 电路符号", fontsize=10)

    vgs_e = np.linspace(2.0, 6.5, 300)
    ax_t.plot(vgs_e, 0.5 * (vgs_e - 2.0) ** 2, color=SECONDARY, lw=1.8,
              label="增强型：$V_{TH}=2$ V 才导通")
    vgs_d = np.linspace(-4.0, 0.6, 300)
    ax_t.plot(vgs_d, 8.0 * (1.0 - vgs_d / -4.0) ** 2, color=PRIMARY, lw=1.8,
              label="耗尽型：$V_{GS}=0$ 已有 8 mA")
    ax_t.axhline(0, color=GREY, lw=0.8)
    ax_t.axvline(0, color=GREY, lw=0.8)
    ax_t.axvline(-4.0, color=GREY, ls=":", lw=0.9)
    ax_t.axvline(2.0, color=GREY, ls=":", lw=0.9)
    ax_t.annotate("$V_P=-4$ V\n夹断", xy=(-4.0, 0.0), xytext=(-4.5, 2.6), fontsize=8.5, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_t.annotate("$V_{TH}=2$ V\n开启", xy=(2.0, 0.0), xytext=(2.4, 1.8), fontsize=8.5, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax_t.plot([0], [8.0], "o", color=PRIMARY, ms=5)
    ax_t.annotate("$I_{DSS}=8$ mA", xy=(0.0, 8.0), xytext=(0.9, 9.2), fontsize=8.5, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_t.set_xlim(-4.8, 6.8)
    ax_t.set_ylim(-0.3, 11.6)
    ax_t.set_xlabel("$V_{GS}$ (V)")
    ax_t.set_ylabel("$I_D$ (mA)")
    ax_t.set_title("(c) 转移特性：起控点不同", fontsize=10)
    ax_t.grid(True, ls="--")
    ax_t.legend(loc="upper left", frameon=False, fontsize=7.6)
    return save(fig, "2.4", "fet-enhance-deplete", output_dir)


def _output_family(output_dir: Path | None) -> Path:
    """输出特性族：K_n=0.5 mA/V^2、V_TH=2 V 时 V_GS=3/4/5/6 V 的四条曲线与预夹断轨迹。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.7, height=4.0, width_ratios=[1.2, 1.0])
    kn, vth = 0.5, 2.0
    vds = np.linspace(0, 12, 500)
    for vgs, c in zip((3.0, 4.0, 5.0, 6.0), (SKY, PRIMARY, GREEN, SECONDARY)):
        vov = vgs - vth
        id_ = np.where(vds < vov, kn * (2 * vov * vds - vds ** 2), kn * vov ** 2)
        ax1.plot(vds, id_, color=c, lw=1.7)
        ax1.text(12.2, kn * vov ** 2, "$V_{GS}$=%g V" % vgs, va="center", fontsize=8.5, color=c)
    b = np.linspace(0, 4.0, 200)
    ax1.plot(b, kn * b ** 2, ls="--", color=ORANGE, lw=1.2)
    ax1.fill_between(b, 0, kn * b ** 2, color=GREEN, alpha=0.08, lw=0)
    ax1.text(1.7, 6.9, "可变电阻区\n（线性区）", fontsize=8.5, color="#333333", ha="center")
    ax1.text(8.1, 6.3, "饱和区\n（恒流区）", fontsize=8.5, color="#333333", ha="center")
    ax1.annotate("预夹断轨迹\n$V_{DS}=V_{GS}-V_{TH}$", xy=(3.2, 5.12), xytext=(5.0, 5.2),
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.text(8.1, 0.35, "截止区：$V_{GS}<V_{TH}$，$I_D\\approx 0$", fontsize=8.5, color="#555555",
             ha="center")
    ax1.set_xlim(0, 14.2)
    ax1.set_ylim(0, 9.4)
    ax1.set_xlabel("$V_{DS}$ (V)")
    ax1.set_ylabel("$I_D$ (mA)")
    ax1.set_title("(a) 输出特性族：栅压决定恒流值", fontsize=10)
    ax1.grid(True, ls="--")

    def channel(ax, y0: float, vds_val: float, vov: float, label: str):
        x0, w = 0.22, 1.32
        ax.add_patch(plt_rect(x0, y0, w, 0.14, facecolor="#cfe3f3", edgecolor=PRIMARY, lw=0.8))
        ax.add_patch(plt_rect(x0 + 0.05, y0 + 0.14, 0.24, 0.09, facecolor=SKY, edgecolor=PRIMARY, lw=0.8))
        ax.add_patch(plt_rect(x0 + w - 0.29, y0 + 0.14, 0.24, 0.09, facecolor=SKY, edgecolor=PRIMARY,
                              lw=0.8))
        ax.add_patch(plt_rect(x0 + 0.40, y0 + 0.23, w - 0.80, 0.045, facecolor="#f2f2f2",
                              edgecolor=GREY, lw=0.6))
        ax.add_patch(plt_rect(x0 + 0.40, y0 + 0.275, w - 0.80, 0.07, facecolor="#e9e2f3",
                              edgecolor=SECONDARY, lw=0.8))
        t_s = 0.08
        t_d = max(t_s * (1 - vds_val / vov), 0.01)
        ax.add_patch(plt.Polygon(
            [(x0 + 0.29, y0 + 0.14), (x0 + w - 0.29, y0 + 0.14),
             (x0 + w - 0.29, y0 + 0.14 + t_d), (x0 + 0.29, y0 + 0.14 + t_s)],
            closed=True, facecolor=ACCENT, alpha=0.85, edgecolor=ACCENT, lw=0.6))
        ax.text(x0 + w / 2, y0 - 0.035, label, ha="center", va="top", fontsize=8.2, color="#333333")

    channel(ax2, 1.25, 0.3, 2.0, "$V_{DS}$ 小：沟道基本均匀")
    channel(ax2, 0.77, 1.2, 2.0, "$V_{DS}$ 增大：漏端变窄")
    channel(ax2, 0.29, 2.0, 2.0, "$V_{DS}=V_{GS}-V_{TH}$：漏端预夹断")
    arrow(ax2, (-0.30, 1.30), (-0.30, 0.50), "$V_{DS}$\n增大", color=ORANGE, lw=1.4, fontsize=8,
          text_offset=(0.22, 0.0))
    ax2.set_xlim(-0.48, 1.72)
    ax2.set_ylim(0.0, 1.66)
    ax2.set_axis_off()
    ax2.set_title("(b) 沿 $V_{GS}=4$ V 曲线：沟道形状变化", fontsize=10)
    return save(fig, "2.4", "fet-output-family", output_dir)


def _self_bias(output_dir: Path | None) -> Path:
    """自给偏压电路与转移特性上的两个交点（I_DSS=8 mA、V_P=-4 V、R_S=1 kΩ）。"""
    fig, (ax_c, ax_t) = panel_grid(2, width=5.6, height=4.3, width_ratios=[1.0, 1.05])
    pts = {}

    def build(d):
        d += elm.SourceV().at((0.0, 0.0)).up().to((0.0, 3.7)).label("$V_{DD}$=20 V", loc="bottom")
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Line().at((0.0, 3.7)).right().to((3.2, 3.7))
        d += elm.Resistor().at((3.2, 3.7)).down().to((3.2, 2.5)).label("$R_D$=3 kΩ", loc="bottom")
        d += elm.JFetN(theta=0).at((3.2, 2.5)).reverse()
        d += elm.Resistor().at((3.2, 1.17)).down().to((3.2, 0.0)).label("$R_S$=1 kΩ", loc="bottom")
        d += elm.Line().at((3.2, 0.0)).left().to((0.0, 0.0))
        d += elm.Line().at((2.28, 1.58)).left().to((1.15, 1.58))
        d += elm.Resistor().at((1.15, 1.58)).down().to((1.15, 0.0)).label("$R_G$", loc="bottom")
        d += elm.Dot().at((3.2, 1.17))
        d += elm.Dot().at((2.28, 1.58))
        pts["gate"] = (2.28, 1.58)
        pts["source"] = (3.2, 1.17)

    circuit(ax_c, build, fontsize=10)
    ax_c.annotate("$V_G=0$\n$i_G\\approx 0$", xy=pts["gate"], xytext=(-40, 30), textcoords="offset points",
                  fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_c.annotate("$V_S=I_DR_S$", xy=pts["source"], xytext=(18, -4), textcoords="offset points",
                  fontsize=8.5, color=SECONDARY)
    ax_c.text(0.02, 0.02, "$V_{GS}=V_G-V_S=-I_DR_S$", transform=ax_c.transAxes, fontsize=9.5,
              color="#333333")
    ax_c.set_title("(a) 自给偏压电路：源极电阻自己造负栅压", fontsize=10)

    vgs = np.linspace(-9.0, 0.5, 600)
    id_ = 8.0 * (1.0 - vgs / -4.0) ** 2
    ax_t.axvspan(-9.8, -4.0, color=GREY, alpha=0.12, lw=0)
    ax_t.plot(vgs[vgs >= -4.0], id_[vgs >= -4.0], color=PRIMARY, lw=1.9,
              label="转移特性 $I_D=8(1-V_{GS}/V_P)^2$")
    ax_t.plot(vgs[vgs <= -4.0], id_[vgs <= -4.0], color=PRIMARY, lw=1.3, ls="--", alpha=0.6)
    ax_t.plot([-9.0, 0.0], [9.0, 0.0], color="black", ls="--", lw=1.1, label="自给偏压线 $V_{GS}=-I_DR_S$")
    ax_t.plot([-2.0], [2.0], "o", color=ACCENT, ms=7, zorder=5)
    ax_t.annotate("Q 点：$I_{DQ}=2$ mA\n$V_{GSQ}=-2$ V（取）", xy=(-2.0, 2.0), xytext=(-1.5, 4.2),
                  fontsize=8.5, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax_t.plot([-8.0], [8.0], "o", mfc="none", mec=GREY, ms=7, mew=1.6, zorder=5)
    ax_t.annotate("另一根 $I_D=8$ mA：\n$V_{GS}=-8$ V $<V_P$，舍去", xy=(-8.0, 8.0), xytext=(-6.2, 9.6),
                  fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax_t.text(-6.9, 1.2, "实际截止：$I_D=0$", fontsize=8.5, color="#555555")
    ax_t.set_xlim(-9.8, 1.0)
    ax_t.set_ylim(-0.4, 14.0)
    ax_t.set_xlabel("$V_{GS}$ (V)")
    ax_t.set_ylabel("$I_D$ (mA)")
    ax_t.set_title("(b) 转移特性与自给偏压线", fontsize=10)
    ax_t.grid(True, ls="--")
    ax_t.legend(loc="upper right", frameon=False, fontsize=7.6)
    return save(fig, "2.4", "fet-self-bias", output_dir)


def _self_bias_qpoint(output_dir: Path | None) -> Path:
    """算一遍：Q 点数值、V_DD 的电压分配与饱和判据。"""
    fig, (ax_c, ax_l, ax_s) = panel_grid(
        3, width=4.3, height=3.7, width_ratios=[1.05, 1.0, 1.05]
    )
    pts = {}

    def build(d):
        d += elm.SourceV().at((0.0, 0.0)).up().to((0.0, 3.7)).label("$V_{DD}$=20 V", loc="bottom")
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Line().at((0.0, 3.7)).right().to((3.2, 3.7))
        d += elm.Resistor().at((3.2, 3.7)).down().to((3.2, 2.5)).label("$R_D$=3 kΩ", loc="bottom")
        d += elm.JFetN(theta=0).at((3.2, 2.5)).reverse()
        d += elm.Resistor().at((3.2, 1.17)).down().to((3.2, 0.0)).label("$R_S$=1 kΩ", loc="bottom")
        d += elm.Line().at((3.2, 0.0)).left().to((0.0, 0.0))
        d += elm.Line().at((2.28, 1.58)).left().to((1.15, 1.58))
        d += elm.Resistor().at((1.15, 1.58)).down().to((1.15, 0.0)).label("$R_G$", loc="bottom")
        d += elm.Dot().at((3.2, 2.5))
        d += elm.Dot().at((3.2, 1.17))
        d += elm.Dot().at((2.28, 1.58))
        pts["drain"] = (3.2, 2.5)
        pts["source"] = (3.2, 1.17)
        pts["gate"] = (2.28, 1.58)

    circuit(ax_c, build, fontsize=10)
    ax_c.annotate("$V_G=0$ V", xy=pts["gate"], xytext=(-58, 22), textcoords="offset points",
                  fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_c.annotate("$V_D=14$ V", xy=pts["drain"], xytext=(20, 10), textcoords="offset points",
                  fontsize=8.5, color=GREEN)
    ax_c.annotate("$V_S=2$ V", xy=pts["source"], xytext=(16, -4), textcoords="offset points",
                  fontsize=8.5, color=SECONDARY)
    ax_c.annotate("$I_D=2$ mA", xy=(0.0, 2.95), xytext=(0.22, 3.1), fontsize=8.5, color="#333333",
                  arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax_c.text(0.02, 0.02, "$V_{GSQ}=-2$ V，$V_{DSQ}=12$ V", transform=ax_c.transAxes, fontsize=9,
              color="#333333")
    ax_c.set_title("(a) 电路上的 Q 点数值", fontsize=10)

    # (b) V_DD 的电压分配（阶梯）
    ax_l.add_patch(plt_rect(0.55, 0.0, 0.55, 2.0, facecolor=ORANGE, alpha=0.75, edgecolor="none"))
    ax_l.add_patch(plt_rect(0.55, 2.0, 0.55, 12.0, facecolor=PRIMARY, alpha=0.55, edgecolor="none"))
    ax_l.add_patch(plt_rect(0.55, 14.0, 0.55, 6.0, facecolor=GREEN, alpha=0.65, edgecolor="none"))
    for yv, lab in ((20.0, "$V_{DD}=20$ V"), (14.0, "$V_D=14$ V"), (2.0, "$V_S=2$ V"), (0.0, "0 V")):
        ax_l.plot([0.40, 0.55], [yv, yv], color="#333333", lw=0.8)
        ax_l.text(0.34, yv, lab, ha="right", va="center", fontsize=8.5, color="#333333")
    for y0, y1, lab, c in ((14.0, 20.0, "$I_DR_D=6$ V", GREEN), (2.0, 14.0, "$V_{DS}=12$ V", PRIMARY),
                           (0.0, 2.0, "$I_DR_S=2$ V", ORANGE)):
        ax_l.annotate("", xy=(1.75, y0), xytext=(1.75, y1),
                      arrowprops=dict(arrowstyle="<->", color=c, lw=1.2))
        ax_l.text(1.85, (y0 + y1) / 2, lab, ha="left", va="center", fontsize=8.5, color=c)
    ax_l.set_xlim(0.0, 3.4)
    ax_l.set_ylim(-0.8, 21.2)
    ax_l.set_axis_off()
    ax_l.set_title("(b) 电压分配：$20=6+12+2$ V", fontsize=10)

    # (c) 饱和判据
    ax_s.add_patch(plt_rect(0.0, 0.62, 12.0, 0.16, facecolor=PRIMARY, alpha=0.6, edgecolor="none"))
    ax_s.add_patch(plt_rect(0.0, 0.30, 2.0, 0.16, facecolor=SECONDARY, alpha=0.7, edgecolor="none"))
    ax_s.text(6.0, 0.70, "$V_{DSQ}=12$ V", ha="center", va="center", fontsize=8.5, color="white")
    ax_s.text(2.3, 0.38, "$V_{GSQ}-V_P=-2+4=2$ V", ha="left", va="center", fontsize=8.5,
              color=SECONDARY)
    ax_s.text(0.0, 0.14, "12 V $>$ 2 V：在饱和区（恒流区），Q 点成立", ha="left", va="center",
              fontsize=8.5, color="#333333")
    ax_s.set_xlim(0.0, 12.8)
    ax_s.set_ylim(0.0, 0.95)
    ax_s.set_axis_off()
    ax_s.set_title("(c) 饱和判据：$V_{DS}>V_{GS}-V_P$", fontsize=10)
    return save(fig, "2.4", "fet-self-bias-qpoint", output_dir)


def _divider_bias(output_dir: Path | None) -> Path:
    """分压式偏置：V_G=5 V 水平线与 V_GS=V_G-I_D R_S 负载线交转移特性（K=0.5 mA/V^2, V_TH=2 V）。"""
    fig, (ax_c, ax_t) = panel_grid(2, width=6.0, height=4.6, width_ratios=[1.05, 1.05])
    pts = {}

    def build(d):
        d += elm.SourceV().at((0.0, 0.0)).up().to((0.0, 4.9)).label("$V_{DD}$=15 V", loc="bottom")
        d += elm.Ground().at((0.0, 0.0))
        d += elm.Line().at((0.0, 4.9)).right().to((3.95, 4.9))
        d += elm.Resistor().at((3.95, 4.9)).down().to((3.95, 3.55)).label("$R_D$=4 kΩ", loc="bottom")
        d += elm.NFet(theta=0).at((3.95, 3.55)).reverse()
        d += elm.Resistor().at((3.95, 2.05)).down().to((3.95, 0.0)).label("$R_S$=1 kΩ", loc="bottom")
        d += elm.Line().at((3.95, 0.0)).left().to((0.0, 0.0))
        d += elm.Resistor().at((2.58, 4.9)).down().to((2.58, 2.80)).label("$R_1$=100 kΩ", loc="top")
        d += elm.Resistor().at((2.58, 2.80)).down().to((2.58, 0.0)).label("$R_2$=50 kΩ", loc="top")
        for p in ((2.58, 4.9), (2.58, 2.80), (3.95, 3.55), (3.95, 2.05)):
            d += elm.Dot().at(p)
        pts["gate"] = (2.58, 2.80)
        pts["drain"] = (3.95, 3.55)
        pts["source"] = (3.95, 2.05)

    circuit(ax_c, build, fontsize=10)
    ax_c.annotate("$V_G=5$ V", xy=pts["gate"], xytext=(-50, 20), textcoords="offset points",
                  fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_c.annotate("$I_D$=1.36 mA", xy=(3.95, 4.15), xytext=(2.78, 4.25), fontsize=8.5,
                  color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax_c.text(0.02, 0.02, "$V_{GS}=V_G-I_DR_S\\approx3.64$ V", transform=ax_c.transAxes, fontsize=9,
              color="#333333")
    ax_c.set_title("(a) 分压式偏置电路：$R_1$、$R_2$ 定栅压，$R_S$ 稳住它", fontsize=10)

    vgs_s = np.linspace(2.0, 6.2, 400)
    ax_t.plot(vgs_s, 0.5 * (vgs_s - 2.0) ** 2, color=SECONDARY, lw=1.9,
              label="转移特性 $I_D=0.5(V_{GS}-2)^2$")
    vgs_u = np.linspace(-3.0, 2.0, 200)
    ax_t.plot(vgs_u, 0.5 * (vgs_u - 2.0) ** 2, color=SECONDARY, lw=1.2, ls="--", alpha=0.6)
    ax_t.axvspan(-3.3, 2.0, color=GREY, alpha=0.10, lw=0)
    ax_t.text(-0.65, 0.45, "截止区：$V_{GS}<V_{TH}$", fontsize=8.3, color="#555555", ha="center")
    ax_t.plot([5.0, -3.0], [0.0, 8.0], color="black", ls="--", lw=1.1,
              label="偏置线 $V_{GS}=V_G-I_DR_S$")
    ax_t.plot([5.0, 5.0], [0.0, 8.4], color=PRIMARY, ls=":", lw=1.1)
    ax_t.text(5.08, 7.6, "$V_G=5$ V", fontsize=8.5, color=PRIMARY)
    ax_t.plot([3.646], [1.354], "o", color=ACCENT, ms=7, zorder=5)
    ax_t.annotate("Q 点：$I_{DQ}\\approx1.36$ mA\n$V_{GSQ}\\approx3.64$ V（取）", xy=(3.646, 1.354),
                  xytext=(2.0, 4.4), fontsize=8.5, color=ACCENT,
                  arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax_t.plot([-1.646], [6.646], "o", mfc="none", mec=GREY, ms=7, mew=1.6, zorder=5)
    ax_t.annotate("另一根 $I_D=6.6$ mA：\n$V_{GS}=-1.65$ V $<V_{TH}$，舍去", xy=(-1.646, 6.646),
                  xytext=(-3.25, 4.5), fontsize=8.5, color="#555555",
                  arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax_t.text(-3.15, 1.35, "验证：$V_{DS}=8.2$ V $>V_{GS}-V_{TH}=1.64$ V\n处于饱和区，Q 点成立",
              fontsize=8.3, color="#333333")
    ax_t.set_xlim(-3.3, 6.4)
    ax_t.set_ylim(-0.3, 9.2)
    ax_t.set_xlabel("$V_{GS}$ (V)")
    ax_t.set_ylabel("$I_D$ (mA)")
    ax_t.set_title("(b) 图解法：两条线的交点就是 Q 点", fontsize=10)
    ax_t.grid(True, ls="--")
    ax_t.legend(loc="upper center", frameon=False, fontsize=7.4)
    return save(fig, "2.4", "fet-divider-bias", output_dir)


def _small_signal_model(output_dir: Path | None) -> Path:
    """小信号等效电路与 g_m 随偏置电流的变化（K_n=0.5 mA/V^2，1.36 mA 对应 1.65 mS）。"""
    fig, (ax_c, ax_g) = panel_grid(2, width=5.6, height=4.1, width_ratios=[1.12, 1.0])

    def build(d):
        d += elm.Line().at((0.45, 0.9)).right().to((4.45, 0.9))
        d += elm.Dot(open=True).at((0.45, 3.1))
        d += elm.Label().at((0.26, 3.36)).label("G", fontsize=11)
        d += elm.Line().at((0.45, 3.1)).right().to((1.35, 3.1))
        d += elm.Capacitor().at((1.35, 3.1)).down().to((1.35, 0.9)).label("$C_{gs}$", loc="bottom")
        d += elm.Capacitor().at((1.35, 3.1)).right().to((2.55, 3.1)).label("$C_{gd}$", loc="top")
        d += elm.Line().at((2.55, 3.1)).right().to((4.45, 3.1))
        d += elm.Resistor().at((2.85, 3.1)).down().to((2.85, 0.9)).label("$r_{ds}$", loc="top")
        d += elm.SourceI().at((3.60, 3.1)).down().to((3.60, 0.9))
        d += elm.Label().at((3.60, 0.55)).label("$g_mv_{gs}$", fontsize=10)
        d += elm.Capacitor().at((4.45, 3.1)).down().to((4.45, 0.9)).label("$C_{ds}$", loc="bottom")
        d += elm.Dot(open=True).at((4.45, 3.1))
        d += elm.Label().at((4.68, 3.36)).label("D", fontsize=11)
        d += elm.Dot(open=True).at((0.45, 0.9))
        d += elm.Label().at((0.26, 0.62)).label("S", fontsize=11)
        for p in ((1.35, 3.1), (2.55, 3.1), (2.85, 3.1), (3.60, 3.1),
                  (1.35, 0.9), (2.85, 0.9), (3.60, 0.9), (4.45, 0.9)):
            d += elm.Dot().at(p)

    circuit(ax_c, build, fontsize=10)
    ax_c.text(0.02, 0.02, "$g_m=2\\sqrt{K_nI_{DQ}}$，$r_{ds}=1/(\\lambda I_{DQ})$",
              transform=ax_c.transAxes, fontsize=9, color="#333333")
    ax_c.set_title("(a) 小信号等效电路：受控电流源并 $r_{ds}$ 与极间电容", fontsize=10)

    idq = np.linspace(0.0, 5.0, 400)
    ax_g.plot(idq, 2 * np.sqrt(0.5 * idq), color=PRIMARY, lw=1.9)
    for i0, lab, off in ((0.34, "0.34 mA：0.82 mS", (-14, 20)), (1.36, "1.36 mA：1.65 mS", (14, 4))):
        g0 = 2 * np.sqrt(0.5 * i0)
        ax_g.plot([i0], [g0], "o", color=ACCENT, ms=6)
        ax_g.annotate(lab, xy=(i0, g0), xytext=off, textcoords="offset points", fontsize=8.5,
                      color=ACCENT)
    ax_g.annotate("", xy=(1.36, 0.42), xytext=(0.34, 0.42),
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax_g.text(0.85, 0.26, "电流 ×4", ha="center", fontsize=8.3, color=ORANGE)
    ax_g.annotate("", xy=(1.36, 1.82), xytext=(0.34, 0.96),
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax_g.text(0.50, 1.55, "$g_m$ 只 ×2", fontsize=8.3, color=ORANGE)
    ax_g.text(2.55, 0.42, "$r_{ds}=1/(\\lambda I_{DQ})$：\n偏置电流越大，$r_{ds}$ 越小", fontsize=8.3,
              color="#555555")
    ax_g.set_xlim(0, 5.0)
    ax_g.set_ylim(0, 3.4)
    ax_g.set_xlabel("$I_{DQ}$ (mA)")
    ax_g.set_ylabel("$g_m$ (mS)")
    ax_g.set_title("(b) 偏置决定 $g_m$：平方根关系", fontsize=10)
    ax_g.grid(True, ls="--")
    return save(fig, "2.4", "fet-small-signal-model", output_dir)


def _cd_cg_circuits(output_dir: Path | None) -> Path:
    """共漏（源极跟随器）与共栅电路并排对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.3)

    def cd(d):
        d += elm.SourceV().at((0.5, 0.0)).up().to((0.5, 3.5)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((0.5, 0.0))
        d += elm.Line().at((0.5, 3.5)).right().to((3.2, 3.5))
        d += elm.NFet(theta=0).at((3.2, 3.5)).reverse()
        d += elm.Line().at((1.83, 2.75)).left().to((1.05, 2.75))
        d += elm.Dot(open=True).at((1.05, 2.75))
        d += elm.Label().at((0.78, 2.98)).label("$v_i$", fontsize=10)
        d += elm.Dot().at((3.2, 2.0))
        d += elm.Resistor().at((3.2, 2.0)).down().to((3.2, 0.0)).label("$R_S$", loc="bottom")
        d += elm.Line().at((3.2, 0.0)).left().to((0.5, 0.0))
        d += elm.Line().at((3.2, 2.0)).right().to((4.0, 2.0))
        d += elm.Dot(open=True).at((4.0, 2.0))
        d += elm.Label().at((4.22, 2.22)).label("$v_o$", fontsize=10)

    circuit(ax1, cd, fontsize=10)
    ax1.set_title("(a) 共漏（源极跟随器）\n同相，$A_v\\approx1$，$R_o\\approx1/g_m$ 低", fontsize=10)

    def cg(d):
        d += elm.SourceV().at((0.5, 0.0)).up().to((0.5, 4.0)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((0.5, 0.0))
        d += elm.Line().at((0.5, 4.0)).right().to((3.2, 4.0))
        d += elm.Resistor().at((3.2, 4.0)).down().to((3.2, 3.0)).label("$R_D$", loc="bottom")
        d += elm.NFet(theta=0).at((3.2, 3.0)).reverse()
        d += elm.Dot().at((3.2, 3.0))
        d += elm.Line().at((3.2, 3.0)).right().to((4.0, 3.0))
        d += elm.Dot(open=True).at((4.0, 3.0))
        d += elm.Label().at((4.22, 3.22)).label("$v_o$", fontsize=10)
        d += elm.Line().at((1.83, 2.25)).left().to((1.45, 2.25))
        d += elm.Line().at((1.45, 2.25)).down().to((1.45, 1.75))
        d += elm.Ground().at((1.45, 1.75))
        d += elm.Dot().at((3.2, 1.5))
        d += elm.Resistor().at((3.2, 1.5)).down().to((3.2, 0.0)).label("$R_S$", loc="bottom")
        d += elm.Line().at((3.2, 0.0)).left().to((0.5, 0.0))
        d += elm.Line().at((3.2, 1.5)).left().to((2.25, 1.5))
        d += elm.Dot(open=True).at((2.25, 1.5))
        d += elm.Label().at((1.95, 1.72)).label("$v_i$", fontsize=10)

    circuit(ax2, cg, fontsize=10)
    ax2.set_title("(b) 共栅\n同相，输入电阻低（约 $1/g_m$），高频好", fontsize=10)
    return save(fig, "2.4", "fet-cd-cg-circuits", output_dir)


def _vmos(output_dir: Path | None) -> Path:
    """VMOS 垂直沟道剖面与横向 MOSFET 剖面对比。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.2)

    x0, w = 0.30, 2.05
    ax1.add_patch(plt_rect(x0, 0.04, w, 0.09, facecolor="#d9d9d9", edgecolor="#666666", lw=0.8))
    ax1.text(x0 + w / 2, 0.085, "漏极 D（下表面）", ha="center", va="center", fontsize=8)
    ax1.add_patch(plt_rect(x0, 0.13, w, 0.13, facecolor="#9ecae1", edgecolor=PRIMARY, lw=0.8))
    ax1.text(x0 + w / 2, 0.195, "N$^+$ 衬底", ha="center", va="center", fontsize=8.5)
    ax1.add_patch(plt_rect(x0, 0.26, w, 0.30, facecolor="#cfe3f3", edgecolor=PRIMARY, lw=0.8))
    ax1.text(x0 + w / 2, 0.36, "N$^-$ 漂移区（耐压层）", ha="center", va="center", fontsize=8.5)
    ax1.add_patch(plt_rect(x0, 0.56, w, 0.17, facecolor="#f7d9c4", edgecolor=SECONDARY, lw=0.8))
    ax1.text(x0 + 0.34, 0.645, "P 体区", ha="center", va="center", fontsize=8.2)
    ax1.add_patch(plt_rect(x0, 0.73, w, 0.10, facecolor="#9ecae1", edgecolor=PRIMARY, lw=0.8))
    ax1.text(x0 + 0.34, 0.78, "N$^+$ 源区", ha="center", va="center", fontsize=8.2)
    gx = x0 + w / 2
    ax1.add_patch(plt.Polygon([(gx - 0.40, 0.83), (gx, 0.47), (gx + 0.40, 0.83)], closed=True,
                              facecolor="white", edgecolor="#666666", lw=0.8))
    ax1.add_patch(plt.Polygon([(gx - 0.35, 0.83), (gx, 0.50), (gx + 0.35, 0.83)], closed=True,
                              facecolor="#e9e2f3", edgecolor=SECONDARY, lw=0.8))
    ax1.add_patch(plt.Polygon([(gx - 0.24, 0.83), (gx, 0.56), (gx + 0.24, 0.83)], closed=True,
                              facecolor="#cc79a7", alpha=0.8, edgecolor="none"))
    ax1.text(gx, 0.90, "栅极 G（V 形槽）", ha="center", va="bottom", fontsize=8.5)
    ax1.add_patch(plt_rect(x0, 0.83, 0.50, 0.09, facecolor="#d9d9d9", edgecolor="#666666", lw=0.8))
    ax1.add_patch(plt_rect(x0 + w - 0.50, 0.83, 0.50, 0.09, facecolor="#d9d9d9", edgecolor="#666666",
                           lw=0.8))
    ax1.text(x0 + 0.25, 0.875, "源极 S", ha="center", va="center", fontsize=8)
    ax1.text(x0 + w - 0.25, 0.875, "源极 S", ha="center", va="center", fontsize=8)
    arrow(ax1, (0.10, 0.98), (0.10, 0.16), "$I_D$", color=ORANGE, lw=1.6, fontsize=9,
          text_offset=(-0.14, 0.0))
    ax1.annotate("沟道在槽侧壁", xy=(gx - 0.30, 0.66), xytext=(x0 + 0.05, 0.42), fontsize=8.2,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax1.set_xlim(-0.15, 2.65)
    ax1.set_ylim(0.0, 1.08)
    ax1.set_axis_off()
    ax1.set_title("(a) VMOS：垂直沟道，源在上、漏在下", fontsize=10)

    x0, w = 0.30, 2.05
    ax2.add_patch(plt_rect(x0, 0.30, w, 0.45, facecolor="#cfe3f3", edgecolor=PRIMARY, lw=0.8))
    ax2.text(x0 + w / 2, 0.46, "P 型衬底", ha="center", va="center", fontsize=8.5)
    ax2.add_patch(plt_rect(x0 + 0.10, 0.75, 0.50, 0.13, facecolor="#9ecae1", edgecolor=PRIMARY, lw=0.8))
    ax2.add_patch(plt_rect(x0 + w - 0.60, 0.75, 0.50, 0.13, facecolor="#9ecae1", edgecolor=PRIMARY,
                           lw=0.8))
    ax2.text(x0 + 0.35, 0.815, "源 N+", ha="center", va="center", fontsize=8)
    ax2.text(x0 + w - 0.35, 0.815, "漏 N+", ha="center", va="center", fontsize=8)
    ax2.add_patch(plt_rect(x0 + 0.60, 0.75, w - 1.20, 0.05, facecolor="#f2f2f2", edgecolor=GREY, lw=0.7))
    ax2.add_patch(plt_rect(x0 + 0.60, 0.80, w - 1.20, 0.09, facecolor="#e9e2f3", edgecolor=SECONDARY,
                           lw=0.8))
    ax2.text(x0 + w / 2, 0.845, "栅极 G", ha="center", va="center", fontsize=8)
    ax2.add_patch(plt_rect(x0 + 0.60, 0.71, w - 1.20, 0.04, facecolor=ACCENT, alpha=0.85, lw=0))
    arrow(ax2, (x0 + 0.68, 0.64), (x0 + w - 0.68, 0.64), "$I_D$", color=ORANGE, lw=1.6, fontsize=9,
          text_offset=(0.0, -0.13))
    ax2.text(x0 + w / 2, 0.20, "沟道在表面，电流横向流动", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(-0.15, 2.65)
    ax2.set_ylim(0.0, 1.08)
    ax2.set_axis_off()
    ax2.set_title("(b) 横向小功率 MOSFET：沟道在表面", fontsize=10)
    return save(fig, "2.4", "fet-vmos", output_dir)


def _interelectrode_cap(output_dir: Path | None) -> Path:
    """极间电容与密勒等效：C_gs、C_gd、C_ds，以及 C_gd 折算到输入端。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.0)

    g, dnode, s = (0.28, 0.80), (0.95, 0.80), (0.62, 0.16)
    for p, name, off in ((g, "G", (-0.11, 0.03)), (dnode, "D", (0.07, 0.03)), (s, "S", (0.0, -0.11))):
        ax1.plot([p[0]], [p[1]], "o", color="black", ms=5)
        ax1.text(p[0] + off[0], p[1] + off[1], name, fontsize=10, fontweight="bold")
    _cap_plates(ax1, g, s, "$C_{gs}$", color=PRIMARY, label_off=(-0.14, 0.0))
    _cap_plates(ax1, g, dnode, "$C_{gd}$", color=SECONDARY, label_off=(0.0, 0.10))
    _cap_plates(ax1, s, dnode, "$C_{ds}$", color=GREEN, label_off=(0.15, 0.0))
    ax1.text(0.02, 0.02, "三个电极之间都有寄生电容\n其中 $C_{gd}$ 跨接输入与输出（密勒电容）",
             transform=ax1.transAxes, fontsize=8.2, color="#333333")
    ax1.set_xlim(0.0, 1.25)
    ax1.set_ylim(-0.05, 1.02)
    ax1.set_aspect("equal")
    ax1.set_axis_off()
    ax1.set_title("(a) 极间电容：$C_{gs}$、$C_{gd}$、$C_{ds}$", fontsize=10)

    vi, vo = (0.25, 0.60), (2.95, 0.60)
    ax2.plot([vi[0], 1.25], [0.60, 0.60], color="black", lw=1.2)
    ax2.plot([2.05, vo[0]], [0.60, 0.60], color="black", lw=1.2)
    ax2.add_patch(plt.Polygon([(1.25, 0.40), (1.25, 0.80), (2.05, 0.60)], closed=True,
                              facecolor="#eaf2f8", edgecolor=PRIMARY, lw=1.2))
    ax2.text(1.50, 0.60, "$A_v$", ha="center", va="center", fontsize=10)
    ax2.plot([vi[0]], [vi[1]], "o", color="black", ms=5)
    ax2.plot([vo[0]], [vo[1]], "o", color="black", ms=5)
    ax2.text(vi[0] - 0.02, 0.44, "$v_i$", fontsize=10)
    ax2.text(vo[0] - 0.05, 0.44, "$v_o$", fontsize=10)
    ax2.plot([0.65, 0.65], [0.60, 0.94], color=SECONDARY, lw=1.2)
    ax2.plot([2.55, 2.55], [0.60, 0.94], color=SECONDARY, lw=1.2)
    ax2.plot([0.65], [0.60], "o", color=SECONDARY, ms=4)
    ax2.plot([2.55], [0.60], "o", color=SECONDARY, ms=4)
    _cap_plates(ax2, (0.65, 0.94), (2.55, 0.94), "$C_{gd}$", color=SECONDARY, label_off=(0.0, 0.10))
    ax2.plot([0.65, 0.65], [0.60, 0.26], color=PRIMARY, lw=1.2)
    _cap_plates(ax2, (0.65, 0.26), (0.65, 0.10), "", color=PRIMARY)
    ax2.plot([0.45, 0.85], [0.10, 0.10], color="black", lw=1.2)
    ax2.plot([0.53, 0.77], [0.07, 0.07], color="black", lw=1.0)
    ax2.plot([0.60, 0.70], [0.04, 0.04], color="black", lw=1.0)
    ax2.text(0.92, 0.16, "$(1+|A_v|)C_{gd}$", fontsize=8.5, color=PRIMARY)
    ax2.text(1.00, 0.30, "等效到输入端：$C_{in}\\approx C_{gs}+(1+|A_v|)C_{gd}$\n"
                         "等效到输出端：$C_{out}\\approx C_{ds}+C_{gd}$",
             fontsize=8.2, color="#333333")
    ax2.set_xlim(0.0, 3.25)
    ax2.set_ylim(0.0, 1.12)
    ax2.set_axis_off()
    ax2.set_title("(b) 密勒效应：$C_{gd}$ 折算到输入后放大 $(1+|A_v|)$ 倍", fontsize=10)
    return save(fig, "2.4", "fet-capacitance", output_dir)


def _soa(output_dir: Path | None) -> Path:
    """极限参数划出的安全工作区（示例器件：P_DM=1 W、I_DM=0.5 A、V_(BR)DSS=40 V）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    v = np.linspace(0.0, 50.0, 1000)
    i_lim = np.where(v < 2.0, 0.5, np.where(v <= 40.0, 1.0 / np.maximum(v, 1e-6), 0.0))
    ax.fill_between(v, 0, i_lim, color=GREEN, alpha=0.18, lw=0)
    ax.plot(v, i_lim, color=PRIMARY, lw=1.8, label="安全边界")
    ax.plot(v[v >= 1.25], 1.0 / v[v >= 1.25], color=ORANGE, ls="--", lw=1.2,
            label="功率上限 $P_{DM}=I_DV_{DS}=1$ W")
    ax.axhline(0.5, color=SKY, ls=":", lw=1.2)
    ax.axvline(40.0, color=SECONDARY, ls=":", lw=1.2)
    ax.text(41.0, 0.52, "$V_{(BR)DSS}=40$ V", fontsize=8.5, color=SECONDARY)
    ax.text(2.3, 0.54, "$I_{DM}=0.5$ A", fontsize=8.5, color=PRIMARY)
    ax.annotate("双曲线：$I_DV_{DS}$ 超过 $P_{DM}$ 会过热", xy=(22.0, 1.0 / 22.0), xytext=(16.5, 0.34),
                fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(5.0, 0.20, "安全工作区", fontsize=10, color=GREEN)
    ax.text(43.5, 0.12, "超过 $V_{(BR)DSS}$\n会击穿", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 0.72)
    ax.set_xlabel("$V_{DS}$ (V)")
    ax.set_ylabel("$I_D$ (A)")
    ax.set_title("极限参数划出的安全工作区：电流、电压、功率三条线取最小", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "2.4", "fet-soa", output_dir)


def _body_effect(output_dir: Path | None) -> Path:
    """体效应：V_T 随 V_SB 增大而升高（V_T0=2 V、gamma=0.5 V^0.5、2 phi_F=0.6 V）。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.05, 1.0])
    vt0, gamma, two_phi = 2.0, 0.5, 0.6
    vsb = np.linspace(0.0, 6.0, 400)
    vt = vt0 + gamma * (np.sqrt(two_phi + vsb) - np.sqrt(two_phi))
    ax1.plot(vsb, vt, color=PRIMARY, lw=2.0,
             label="$V_T=V_{T0}+\\gamma(\\sqrt{2\\phi_F+V_{SB}}-\\sqrt{2\\phi_F})$")
    ax1.axhline(vt0, color=GREY, ls="--", lw=1.0)
    ax1.text(4.4, vt0 + 0.03, "无体效应时 $V_T=2$ V", fontsize=8.3, color="#555555")
    for x0, lab, off in ((0.0, "2.00", (6, -12)), (4.0, "2.68", (6, -12)), (6.0, "2.90", (-30, -16))):
        y0 = vt0 + gamma * (np.sqrt(two_phi + x0) - np.sqrt(two_phi))
        ax1.plot([x0], [y0], "o", color=ACCENT, ms=5)
        ax1.annotate(lab + " V", xy=(x0, y0), xytext=off, textcoords="offset points",
                     fontsize=8.3, color=ACCENT)
    ax1.set_xlim(-0.2, 6.4)
    ax1.set_ylim(1.9, 3.15)
    ax1.set_xlabel("衬源反偏电压 $V_{SB}$ (V)")
    ax1.set_ylabel("阈值电压 $V_T$ (V)")
    ax1.set_title("(a) 体效应曲线：越反偏，阈值越高", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=7.2)

    x0, w = 0.35, 1.95
    ax2.add_patch(plt_rect(x0, 0.34, w, 0.34, facecolor="#cfe3f3", edgecolor=PRIMARY, lw=0.9))
    ax2.text(x0 + w / 2, 0.45, "P 型衬底（B）", ha="center", va="center", fontsize=8.5)
    for xx in (x0 + 0.10, x0 + w - 0.55):
        ax2.add_patch(plt_rect(xx, 0.68, 0.45, 0.12, facecolor=SKY, edgecolor=PRIMARY, lw=0.8))
    ax2.text(x0 + 0.32, 0.74, "源 N+", ha="center", va="center", fontsize=7.8)
    ax2.text(x0 + w - 0.32, 0.74, "漏 N+", ha="center", va="center", fontsize=7.8)
    ax2.add_patch(plt_rect(x0 + 0.55, 0.68, w - 1.10, 0.05, facecolor="#f2f2f2", edgecolor=GREY, lw=0.7))
    ax2.add_patch(plt_rect(x0 + 0.55, 0.73, w - 1.10, 0.09, facecolor="#e9e2f3", edgecolor=SECONDARY,
                           lw=0.8))
    ax2.text(x0 + w / 2, 0.775, "栅极 G", ha="center", va="center", fontsize=8)
    ax2.add_patch(plt.Rectangle((x0 + 0.08, 0.50), w - 0.16, 0.18, fill=False, ls="--",
                                edgecolor=ORANGE, lw=1.2))
    ax2.text(x0 + w / 2, 0.58, "耗尽层变宽", ha="center", va="center", fontsize=8, color=ORANGE)
    ax2.add_patch(plt_rect(x0 + w / 2 - 0.22, 0.26, 0.44, 0.08, facecolor="#d9d9d9", edgecolor="#666666",
                           lw=0.8))
    ax2.text(x0 + w / 2, 0.30, "B", ha="center", va="center", fontsize=8.5)
    ax2.text(x0 + w / 2, 0.14, "B 与 S 之间加反偏 $V_{SB}$：衬底像第二个栅极（背栅）",
             ha="center", fontsize=8.2, color="#333333")
    ax2.set_xlim(0.0, 2.65)
    ax2.set_ylim(0.05, 0.95)
    ax2.set_axis_off()
    ax2.set_title("(b) 四端器件：衬底是背栅", fontsize=10)
    return save(fig, "2.4", "fet-body-effect", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _transfer_channel(output_dir),
        _enhance_deplete(output_dir),
        _output_family(output_dir),
        _self_bias(output_dir),
        _self_bias_qpoint(output_dir),
        _divider_bias(output_dir),
        _small_signal_model(output_dir),
        _cd_cg_circuits(output_dir),
        _vmos(output_dir),
        _interelectrode_cap(output_dir),
        _soa(output_dir),
        _body_effect(output_dir),
    ]
