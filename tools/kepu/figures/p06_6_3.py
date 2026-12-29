"""6.3 射频天线与传播：方向图/匹配带宽与链路预算/路径损耗。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.3"]


def _pattern_and_vswr(output_dir: Path | None) -> Path:
    """左：偶极子与贴片方向图；右：|S11|<-10 dB 定义的带宽。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 4.4))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    ax2 = fig.add_subplot(1, 2, 2)

    theta = np.linspace(-np.pi, np.pi, 1441)
    dipole = np.abs(np.cos(np.pi / 2 * np.cos(theta)) / np.maximum(np.sin(theta), 1e-6))
    dipole = dipole / dipole.max()
    patch = np.abs(np.cos(theta)) ** 1.5
    patch = patch / patch.max()

    ax1.plot(theta, dipole, color=PRIMARY, lw=1.8, label="半波偶极子（全向）")
    ax1.plot(theta, patch, color=SECONDARY, lw=1.8, label="微带贴片（宽边）")
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_ylim(0, 1.05)
    ax1.set_yticks([0.5, 1.0])
    ax1.set_yticklabels(["", ""])
    ax1.set_title("方向图：能量往哪里去", pad=14)
    ax1.legend(loc="lower left", bbox_to_anchor=(-0.18, -0.18), fontsize=8)

    f = np.linspace(2.2, 2.7, 800)
    s11 = -28 + 18 * ((f - 2.45) / 0.12) ** 2
    s11 = np.minimum(s11, -2)
    ax2.plot(f, s11, color=PRIMARY, lw=1.8)
    ax2.axhline(-10, color=SECONDARY, ls="--", lw=1.0)
    ax2.fill_between(f, -30, s11, where=(s11 < -10), color=ACCENT, alpha=0.15)
    ax2.text(2.3, -9.0, "|S11| = -10 dB", color=SECONDARY, fontsize=8.5)
    ax2.annotate("带宽 = 曲线低于 -10 dB 的频段", xy=(2.45, -20), xytext=(2.5, -24),
                 fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.set_xlim(2.2, 2.7)
    ax2.set_ylim(-30, -2)
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("|S11| (dB)")
    ax2.set_title("匹配带宽：工程上以 -10 dB 为界")
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.3", "6-3-pattern-vswr", output_dir)


def _link_and_path(output_dir: Path | None) -> Path:
    """左：链路预算瀑布；右：自由空间与地面两径的路径损耗。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.4))

    # (a) 链路预算瀑布
    levels = [0, 20, 25, 27, -73, -76]
    names = ["Pt\n+20", "Gt\n+5", "Gr\n+2", "路径\n-100", "馈线\n-3"]
    for i in range(5):
        lo, hi = sorted((levels[i], levels[i + 1]))
        color = PRIMARY if levels[i + 1] >= levels[i] else SECONDARY
        ax1.bar(i + 0.5, hi - lo, bottom=lo, width=0.62, color=color, alpha=0.35,
                edgecolor=color)
        if i < 4:
            ax1.plot([i + 0.81, i + 1.19], [levels[i + 1], levels[i + 1]],
                     color=OKABE_ITO["grey"], ls=":", lw=0.9)
    ax1.axhline(-96, color=SECONDARY, ls="--", lw=1.2)
    ax1.axhline(-76, color=ACCENT, ls="--", lw=1.0, alpha=0.8)
    ax1.annotate("", xy=(5.55, -76), xytext=(5.55, -96),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.4))
    ax1.text(5.7, -88, "裕量\n20 dB", color=ACCENT, fontsize=9, va="center")
    ax1.text(-0.25, -96, "灵敏度 -96 dBm", color=SECONDARY, fontsize=8, va="bottom")
    ax1.text(-0.25, -76, "Pr = -76 dBm", color=ACCENT, fontsize=8, va="bottom")
    ax1.set_xticks(np.arange(5) + 0.5)
    ax1.set_xticklabels(names, fontsize=8.5)
    ax1.set_xlim(-0.3, 6.4)
    ax1.set_ylim(-110, 35)
    ax1.set_ylabel("功率 (dBm)")
    ax1.set_title("链路预算：逐项加减，最后看裕量")
    ax1.grid(True, axis="y", ls="--")

    # (b) 路径损耗
    d = np.logspace(0, 3, 600)
    lam = 0.125
    fspl = 20 * np.log10(4 * np.pi * d / lam)
    h1, h2 = 3.0, 1.0
    dbreak = 4 * np.pi * h1 * h2 / lam
    tworay = np.where(d <= dbreak, fspl, fspl + 20 * np.log10(d / dbreak))
    ax2.semilogx(d, fspl, color=PRIMARY, lw=1.8, label="自由空间：20 dB/decade")
    ax2.semilogx(d, tworay, color=SECONDARY, lw=1.8, label="地面两径：约 40 dB/decade")
    ax2.axvline(dbreak, color=OKABE_ITO["grey"], ls="--", lw=1.0)
    ax2.text(dbreak * 1.1, 58, "断点", color=OKABE_ITO["grey"], fontsize=8.5)
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(30, 120)
    ax2.set_xlabel("距离 d (m)")
    ax2.set_ylabel("路径损耗 (dB)")
    ax2.set_title("传播：视距 d²，地面反射叠加后接近 d⁴")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(True, which="both", ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.3", "6-3-link-budget", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.3）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, arrow, heatmap, panel_grid, save  # noqa: E402


def _dbi_dbd(output_dir: Path | None) -> Path:
    """左：四类天线增益范围与 dBi/dBd 参考；右：G=eta*D 的效率折扣（D=8 dBi）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    rows = [
        ("各向同性（参考 0 dBi）", 0.0, 0.0, GREY),
        ("半波偶极子（0 dBd）", 2.15, 2.15, PRIMARY),
        ("微带贴片", 5.0, 8.0, SKY),
        ("喇叭天线", 10.0, 25.0, ORANGE),
    ]
    for i, (_, lo, hi, c) in enumerate(rows):
        if hi == lo:
            ax1.plot([lo], [i], "o", color=c, ms=8)
        else:
            ax1.barh(i, hi - lo, left=lo, height=0.42, color=c, alpha=0.4, edgecolor=c)
    ax1.annotate("", xy=(2.15, 3.42), xytext=(0, 3.42),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(1.1, 3.56, "0 dBd = 2.15 dBi", color=SECONDARY, fontsize=8.5, ha="center")
    ax1.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8.5)
    ax1.set_xlim(-0.6, 27)
    ax1.set_ylim(-0.6, 3.95)
    ax1.set_xlabel("增益 (dBi)")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("两种参考零点：dBi 与 dBd 差 2.15 dB", fontsize=10)

    eta = np.linspace(0.1, 1.0, 300)
    D = 6.3  # 10lg(6.3)=8.0 dBi 的理想方向性
    ax2.plot(eta, 10 * np.log10(eta * D), color=PRIMARY, lw=1.8)
    ax2.axhline(8.0, color=GREY, ls="--", lw=1.0)
    ax2.text(0.13, 8.15, "理想增益 $D$ = 8 dBi", color="#555555", fontsize=8.5)
    for e, lab, off in ((1.0, "效率 100%", (-10, 10)), (0.8, "80%", (-8, 12)), (0.5, "50%", (8, 10))):
        g = 10 * np.log10(e * D)
        ax2.plot([e], [g], "o", color=SECONDARY, ms=5)
        ax2.annotate("%s：%.1f dBi" % (lab, g), xy=(e, g), xytext=off, textcoords="offset points",
                     ha="right" if off[0] < 0 else "left", fontsize=8, color=SECONDARY)
    ax2.set_xlim(0.1, 1.05)
    ax2.set_ylim(4.0, 8.6)
    ax2.set_xlabel("天线效率 $\\eta_{rad}$")
    ax2.set_ylabel("实际增益 $G$ (dBi)")
    ax2.grid(True, ls="--")
    ax2.set_title("$G=\\eta_{rad}D$：效率只是打折，不增功率", fontsize=10)
    return save(fig, "6.3", "6-3-dbi-dbd", output_dir)


def _polarization(output_dir: Path | None) -> Path:
    """左：线/圆/椭圆极化的电场矢量末端轨迹；右：收发极化失配损耗表。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)
    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot([0, 0], [-1, 1], color=PRIMARY, lw=1.8)
    ax1.plot([-1, 1], [0, 0], color=SKY, lw=1.8)
    ax1.plot(np.cos(th), np.sin(th), color=SECONDARY, lw=1.8)
    ax1.plot(0.82 * np.cos(th), 0.42 * np.sin(th), color=ORANGE, lw=1.6, ls="--")
    ax1.annotate("", xy=(np.cos(0.55), np.sin(0.55)), xytext=(np.cos(0.85), np.sin(0.85)),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
    ax1.text(0.68, 0.72, "旋转方向\n（左旋 / 右旋）", color=SECONDARY, fontsize=8)
    ax1.text(0.08, 1.12, "垂直线极化", color=PRIMARY, fontsize=8)
    ax1.text(1.12, 0.12, "水平线极化", color=SKY, fontsize=8, ha="left")
    ax1.text(-1.55, 1.12, "圆极化", color=SECONDARY, fontsize=8)
    ax1.text(0.12, 0.2, "椭圆极化", color=ORANGE, fontsize=8)
    ax1.set_xlim(-1.6, 1.8)
    ax1.set_ylim(-1.2, 1.32)
    ax1.set_aspect("equal")
    ax1.set_xlabel("电场 x 分量")
    ax1.set_ylabel("电场 y 分量")
    ax1.grid(True, ls=":")
    ax1.set_title("极化 = 电场矢量末端画出的轨迹", fontsize=10)

    names = ["垂直线", "水平线", "圆极化（同旋）"]
    texts = [["0 dB", "深度失配", "-3 dB"], ["深度失配", "0 dB", "-3 dB"], ["-3 dB", "-3 dB", "0 dB"]]
    ok, bad, mid = "#E8F5EE", "#FBE4E4", "#FFF4E0"
    colors = [ok, bad, mid, bad, ok, mid, mid, mid, ok]
    heatmap(ax2, [[0, 0, 0], [0, 0, 0], [0, 0, 0]], rows=names, cols=names, texts=texts,
            cell_colors=colors, fontsize=9)
    ax2.set_title("收发极化失配带来的额外损耗", fontsize=10)
    ax2.tick_params(axis="x", labelsize=8.5)
    ax2.tick_params(axis="y", labelsize=8.5)
    return save(fig, "6.3", "6-3-polarization", output_dir)


def _eff_size(output_dir: Path | None) -> Path:
    """左：eta=Rrad/(Rrad+Rloss)，Rloss=1 Ω；右：Chu 极限 Q 随电尺寸 ka 变化。"""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    r = np.logspace(-1, 2.5, 400)
    r_loss = 1.0
    ax1.semilogx(r, 100 * r / (r + r_loss), color=PRIMARY, lw=1.8)
    ax1.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%g" % v))
    ax1.xaxis.set_minor_formatter(NullFormatter())
    for rv, lab, off in ((0.5, "电小天线 $R_{rad}$=0.5 $\\Omega$", (12, -34)),
                         (73.0, "半波偶极子 73 $\\Omega$", (-12, -36))):
        e = 100 * rv / (rv + r_loss)
        ax1.plot([rv], [e], "o", color=SECONDARY, ms=5)
        ax1.annotate("%s\n效率 %.0f%%" % (lab, e), xy=(rv, e), xytext=off, textcoords="offset points",
                     ha="left" if off[0] > 0 else "right", fontsize=8, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax1.set_xlim(0.1, 300)
    ax1.set_ylim(0, 105)
    ax1.set_xlabel("辐射电阻 $R_{rad}$ ($\\Omega$，对数刻度)")
    ax1.set_ylabel("效率 $\\eta_{rad}$ (%)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("效率 = 辐射电阻 /（辐射 + 损耗）", fontsize=10)

    ka = np.linspace(0.25, 1.6, 400)
    q = 1 / ka**3 + 1 / ka  # Chu 极限（示意）
    ax2.semilogy(ka, q, color=PRIMARY, lw=1.8)
    ax2.axvspan(0.25, 0.5, color=ORANGE, alpha=0.15, lw=0)
    ax2.text(0.27, 2.2, "电小天线\n$ka\\ll 1$", fontsize=8.5, color=ORANGE)
    for k0 in (0.5, 1.0):
        q0 = 1 / k0**3 + 1 / k0
        ax2.plot([k0], [q0], "o", color=SECONDARY, ms=5)
        ax2.annotate("$ka$=%.1f：$Q\\approx$%.0f\n带宽约 %.0f%%" % (k0, q0, 100 / q0), xy=(k0, q0),
                     xytext=(8, 10), textcoords="offset points", fontsize=8, color=SECONDARY)
    ax2.set_xlim(0.25, 1.6)
    ax2.set_ylim(0.5, 100)
    ax2.set_xlabel("电尺寸 $ka$（天线尺寸 / 波长）")
    ax2.set_ylabel("品质因数 $Q$（对数刻度）")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("Chu 极限（示意）：越小越窄带", fontsize=10)
    return save(fig, "6.3", "6-3-eff-size", output_dir)


def _antennas(output_dir: Path | None) -> Path:
    """四类典型天线：结构示意、关键尺寸、输入阻抗与增益。"""
    fig, axes = panel_grid(4, ncols=2, width=4.8, height=3.3)

    # (a) 半波偶极子
    ax = axes[0]
    ax.plot([-1.0, -0.09], [0.1, 0.1], color=PRIMARY, lw=3)
    ax.plot([0.09, 1.0], [0.1, 0.1], color=PRIMARY, lw=3)
    ax.plot([-0.09, 0.09], [0.1, 0.1], color=PRIMARY, lw=0.8)
    ax.plot([-0.07, 0.07], [0.22, 0.22], "o", color=SECONDARY, ms=4)
    ax.annotate("", xy=(-1.0, 0.55), xytext=(1.0, 0.55), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax.text(0, 0.64, "总长 $\\lambda/2$", ha="center", fontsize=8.5, color="#555555")
    ph = np.linspace(0, 2 * np.pi, 400)
    rr = 0.42 * np.abs(np.sin(ph))
    ax.plot(rr * np.cos(ph), -0.85 + rr * np.sin(ph), color=SKY, lw=1.3)
    ax.text(0, -1.42, "面包圈方向图：轴向为零、侧面最大", ha="center", fontsize=7.8, color=SKY)
    ax.set_title("半波偶极子：$\\lambda/2$，$73+j42\\ \\Omega$，2.15 dBi", fontsize=9.5)

    # (b) 四分之一波长单极子
    ax = axes[1]
    ax.fill_between([-1.25, 1.25], -0.38, -0.3, color=GREY, alpha=0.35, lw=0)
    ax.plot([-1.25, 1.25], [-0.3, -0.3], color="#555555", lw=1.4)
    ax.plot([0, 0], [-0.3, 0.9], color=PRIMARY, lw=3)
    ax.plot([0, 0], [-0.34, -1.05], color=GREY, lw=1.6, ls="--")
    ax.text(0.12, -0.78, "镜像（虚拟半臂）", fontsize=8, color="#555555")
    ax.annotate("", xy=(0.35, -0.3), xytext=(0.35, 0.9), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax.text(0.45, 0.3, "$\\lambda/4$", fontsize=8.5, color="#555555")
    ax.text(-1.2, -0.62, "地平面", fontsize=8, color="#555555")
    ax.text(0, -1.42, "需地平面；$Z_{in}\\approx 36\\ \\Omega$", ha="center", fontsize=8.5, color="#333333")
    ax.set_title("单极子：$\\lambda/4$，36 $\\Omega$，需地平面", fontsize=9.5)

    # (c) 微带贴片
    ax = axes[2]
    ax.add_patch(plt_rect_local(-1.05, -0.42, 2.1, 0.42, facecolor="#F2F2F2", edgecolor="#888888", lw=0.9))
    ax.plot([-1.05, 1.05], [-0.42, -0.42], color="#555555", lw=1.6)
    ax.add_patch(plt_rect_local(-0.5, 0.0, 1.0, 0.09, facecolor=SECONDARY, edgecolor=SECONDARY, lw=0.8, alpha=0.85))
    ax.plot([-0.35, -0.35], [-0.42, 0.0], color=SECONDARY, lw=1.6)
    ax.annotate("", xy=(0.35, 0.95), xytext=(0.35, 0.16), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax.text(0.45, 0.72, "主辐射方向（法向）", fontsize=8, color=SECONDARY)
    ax.annotate("", xy=(-0.5, 0.3), xytext=(0.5, 0.3), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax.text(0, 0.38, "贴片长 $\\approx\\lambda/2$", ha="center", fontsize=8, color="#555555")
    ax.text(0, -0.95, "介质基片\n低剖面、易集成、带宽窄", ha="center", fontsize=8, color="#333333")
    ax.set_title("微带贴片：$\\lambda/2$，5-8 dBi，定向", fontsize=9.5)

    # (d) 喇叭天线
    ax = axes[3]
    ax.add_patch(plt_rect_local(-1.15, -0.12, 0.65, 0.24, facecolor="#F2F2F2", edgecolor=PRIMARY, lw=1.3))
    ax.plot([-0.5, 0.5], [0.12, 0.6], color=PRIMARY, lw=1.6)
    ax.plot([-0.5, 0.5], [-0.12, -0.6], color=PRIMARY, lw=1.6)
    ax.plot([0.5, 0.5], [-0.6, 0.6], color=PRIMARY, lw=2.2)
    ax.annotate("", xy=(1.25, 0.22), xytext=(0.55, 0.06), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
    ax.annotate("", xy=(1.25, -0.22), xytext=(0.55, -0.06), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3))
    ax.text(0.85, 0.42, "窄波束", fontsize=8, color=SECONDARY)
    ax.text(0, -1.05, "口径越大，波束越窄、增益越高\n10-25 dBi，宽带宽", ha="center", fontsize=8, color="#333333")
    ax.set_title("喇叭天线：10-25 dBi，窄波束、宽带宽", fontsize=9.5)

    for ax in axes:
        ax.set_xlim(-1.35, 1.45)
        ax.set_ylim(-1.5, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "6.3", "6-3-antennas", output_dir)


def plt_rect_local(x, y, w, h, **kw):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kw)


def _dipole_detail(output_dir: Path | None) -> Path:
    """左：半波偶极子电流分布；右：73+j42 Ω 到 50 Ω 的匹配链。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4, width_ratios=[1.15, 1.0])
    z = np.linspace(-0.25, 0.25, 400)
    cur = np.cos(2 * np.pi * z)
    ax1.plot([-0.25, 0.25], [0, 0], color=PRIMARY, lw=3)
    ax1.plot(z, cur, color=SECONDARY, lw=1.8, label="$I(z)=I_0\\cos(2\\pi z/\\lambda)$")
    ax1.fill_between(z, 0, cur, color=SECONDARY, alpha=0.12, lw=0)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.text(-0.25, -0.28, "末端\n电流为零", ha="center", fontsize=8, color="#555555")
    ax1.text(0.25, -0.28, "末端\n电流为零", ha="center", fontsize=8, color="#555555")
    ax1.annotate("中间（馈电点）最大", xy=(0, 1.0), xytext=(0.0, 1.16), ha="center", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(-0.33, 0.33)
    ax1.set_ylim(-0.55, 1.35)
    ax1.set_xlabel("沿天线位置 z（以波长 $\\lambda$ 为单位）")
    ax1.set_ylabel("归一化电流")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower center", fontsize=8, frameon=False)
    ax1.set_title("半波偶极子：电流两端为零、中间最大", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")

    def box(x, y, text, color):
        ax2.add_patch(FancyBboxPatch((x - 1.05, y - 0.52), 2.1, 1.04,
                                     boxstyle="round,pad=0.05,rounding_size=0.12",
                                     facecolor="#F7F9FC", edgecolor=color, lw=1.3))
        ax2.text(x, y, text, ha="center", va="center", fontsize=8.5, color="#222222")

    box(1.5, 4.6, "半波偶极子\n$73+j42\\ \\Omega$", PRIMARY)
    box(5.0, 4.6, "串 $-j42\\ \\Omega$\n纯阻 $73\\ \\Omega$", SKY)
    box(8.5, 4.6, "匹配网络\n$50\\ \\Omega$", ACCENT)
    arrow(ax2, (2.62, 4.6), (3.88, 4.6), color="#333333", lw=1.3)
    arrow(ax2, (6.12, 4.6), (7.38, 4.6), color="#333333", lw=1.3)
    ax2.text(5.0, 2.9, "直连 50 $\\Omega$ 馈线：\n$\\Gamma=(73-50)/(73+50)=0.19$\nVSWR 1.46，$|S_{11}|$ = -14.6 dB", ha="center", fontsize=8.5, color="#333333")
    ax2.text(5.0, 1.0, "折合偶极子：阻抗乘 4（约 292 $\\Omega$）\n经 4:1 巴伦变回 73 $\\Omega$ 附近", ha="center", fontsize=8.5, color="#555555")
    ax2.set_title("从 73+j42 $\\Omega$ 到 50 $\\Omega$ 的匹配链", fontsize=10)
    return save(fig, "6.3", "6-3-dipole", output_dir)


def _array_pattern(output_dir: Path | None) -> Path:
    """左：N=2/4/8/16 等幅同相线阵（d=λ/2）；右：d>λ 出现栅瓣。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    theta = np.linspace(-90, 90, 1801)
    s = np.sin(np.deg2rad(theta))

    def af_db(n, d_over_lam):
        psi = 2 * np.pi * d_over_lam * s
        den = n * np.sin(psi / 2)
        af = np.abs(np.where(np.abs(den) < 1e-9, 1.0, np.sin(n * psi / 2) / np.maximum(np.abs(den), 1e-12)))
        af = af / af.max()
        return 20 * np.log10(np.maximum(af, 1e-3))

    for n, c in ((2, GREY), (4, SKY), (8, PRIMARY), (16, SECONDARY)):
        ax1.plot(theta, af_db(n, 0.5), color=c, lw=1.5, label="N=%d（增益 %.0f dB）" % (n, 10 * np.log10(n)))
    ax1.set_xlim(-90, 90)
    ax1.set_ylim(-48, 3)
    ax1.set_xlabel("角度 θ (°)")
    ax1.set_ylabel("归一化方向图 (dB)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower center", fontsize=7.5, frameon=False, ncol=2)
    ax1.set_title("等幅同相线阵（$d=\\lambda/2$）：N 越大主瓣越窄", fontsize=10)

    ax2.plot(theta, af_db(8, 0.5), color=PRIMARY, lw=1.5, label="$d=\\lambda/2$：只有主瓣")
    ax2.plot(theta, af_db(8, 1.2), color=SECONDARY, lw=1.5, label="$d=1.2\\lambda$：出现栅瓣")
    ax2.annotate("栅瓣", xy=(-56.4, 0), xytext=(-88, 0.6), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(-90, 90)
    ax2.set_ylim(-42, 4)
    ax2.set_xlabel("角度 θ (°)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", fontsize=7.5, frameon=False)
    ax2.set_title("阵元间距 d 太大：栅瓣抢走功率", fontsize=10)
    return save(fig, "6.3", "6-3-array-pattern", output_dir)


def _array_steer(output_dir: Path | None) -> Path:
    """N=8、d=λ/2 线阵：移相 beta 让主瓣指向 0/30/60 度。"""
    fig, axes = panel_grid(3, width=3.6, height=3.4)
    theta = np.linspace(-90, 90, 1801)
    s = np.sin(np.deg2rad(theta))
    n = 8
    for ax, th0 in zip(axes, (0, 30, 60)):
        beta = -np.pi * np.sin(np.deg2rad(th0))
        psi = np.pi * s + beta
        den = n * np.sin(psi / 2)
        af = np.abs(np.where(np.abs(den) < 1e-9, 1.0, np.sin(n * psi / 2) / np.maximum(np.abs(den), 1e-12)))
        af = af / af.max()
        db = 20 * np.log10(np.maximum(af, 1e-3))
        ax.plot(theta, db, color=PRIMARY, lw=1.6)
        ax.axvline(th0, color=SECONDARY, ls="--", lw=1.0)
        ax.text(th0 + 4 if th0 < 60 else th0 - 4, 1.2, "$\\theta_0$", color=SECONDARY, fontsize=9,
                ha="left" if th0 < 60 else "right")
        ax.set_xlim(-90, 90)
        ax.set_ylim(-40, 3)
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.set_xlabel("角度 θ (°)")
        ax.grid(True, ls="--")
        ax.set_title("目标 $\\theta_0$=%d°，移相 $\\beta$=%.0f°" % (th0, np.rad2deg(beta)), fontsize=10)
    axes[0].set_ylabel("归一化方向图 (dB)")
    axes[0].text(-88, -33, "阵元相位 $w_n=e^{jnkd\\sin\\theta_0}$\n相邻相位差 $-kd\\sin\\theta_0$", fontsize=7.5, color="#555555", va="top")
    return save(fig, "6.3", "6-3-array-steer", output_dir)


def _friis(output_dir: Path | None) -> Path:
    """左：球面摊薄与有效口径的几何；右：2.4/5.8 GHz 自由空间损耗。"""
    from matplotlib.patches import Arc

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.plot([1.0, 1.0], [2.6, 3.6], color=PRIMARY, lw=3)
    ax1.plot([0.82, 1.18], [2.6, 2.6], color=PRIMARY, lw=1.2)
    ax1.text(1.0, 3.95, "发射 $P_tG_t$", ha="center", fontsize=8.5, color=PRIMARY)
    for rr, al in ((2.2, 0.9), (4.3, 0.55)):
        ax1.add_patch(Arc((1.0, 3.1), 2 * rr, 2 * rr, theta1=-40, theta2=40, color=SKY, lw=1.4, alpha=al))
    ax1.annotate("", xy=(3.2, 3.1), xytext=(1.15, 3.1), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax1.text(2.15, 3.28, "距离 d", ha="center", fontsize=8, color="#555555")
    ax1.text(5.0, 5.25, "球面积 $4\\pi d^2$", fontsize=8.5, color=SKY)
    ax1.text(5.0, 4.8, "功率密度 $S=P_tG_t/(4\\pi d^2)$", fontsize=8.5, color=SKY)
    ax1.plot([6.4, 6.4], [2.5, 3.7], color=SECONDARY, lw=3)
    ax1.plot([6.2, 6.6], [2.5, 2.5], color=SECONDARY, lw=1.2)
    ax1.text(6.4, 3.95, "接收天线", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(6.4, 1.85, "有效口径 $A_e=G_r\\lambda^2/(4\\pi)$\n$P_r=S\\cdot A_e$", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(0.1, 0.35, "$P_r=P_tG_tG_r\\left(\\frac{\\lambda}{4\\pi d}\\right)^2$", fontsize=12, color="#333333")
    ax1.set_title("Friis：球面摊薄 x 有效口径", fontsize=10)

    d = np.logspace(0, 3, 500)
    for lam, c, lab in ((0.125, PRIMARY, "2.4 GHz（$\\lambda$=0.125 m）"), (0.0517, SECONDARY, "5.8 GHz（$\\lambda$=0.052 m）")):
        ax2.semilogx(d, 20 * np.log10(4 * np.pi * d / lam), color=c, lw=1.8, label=lab)
    ax2.plot([50], [74.0], "o", color=PRIMARY, ms=5)
    ax2.plot([50], [81.7], "o", color=SECONDARY, ms=5)
    ax2.annotate("50 m：74.0 dB", xy=(50, 74), xytext=(8, -24), textcoords="offset points", fontsize=8, color=PRIMARY)
    ax2.annotate("50 m：81.7 dB\n同距离高 7.7 dB", xy=(50, 81.7), xytext=(-90, 18), textcoords="offset points", fontsize=8, color=SECONDARY)
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(30, 115)
    ax2.set_xlabel("距离 d (m)")
    ax2.set_ylabel("路径损耗 $20\\lg(4\\pi d/\\lambda)$ (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower right", fontsize=8, frameon=False)
    ax2.set_title("同距离，频率越高损耗越大", fontsize=10)
    return save(fig, "6.3", "6-3-friis", output_dir)


def _sensitivity(output_dir: Path | None) -> Path:
    """左：灵敏度组成 kTB+NF+SNR（B=20 MHz）；右：灵敏度随带宽变化。"""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    ax1.barh(0, 10, left=-101, height=0.42, color=ORANGE, alpha=0.45, edgecolor=ORANGE)
    ax1.barh(0, 6, left=-91, height=0.42, color=ACCENT, alpha=0.45, edgecolor=ACCENT)
    ax1.axvline(-101, color=PRIMARY, ls="--", lw=1.1)
    ax1.axvline(-85, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(-100.7, 0.42, "$kTB$ = -101 dBm", fontsize=8.5, color=PRIMARY)
    ax1.text(-96, -0.5, "NF\n+10 dB", ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(-88, -0.5, "$\\mathrm{SNR}_{req}$\n+6 dB", ha="center", fontsize=8.5, color=ACCENT)
    ax1.text(-85, 0.42, "$P_{sens}$ = -85 dBm", fontsize=8.5, color=SECONDARY, ha="right")
    ax1.text(-103, -1.15, "$kTB=-174\\ \\mathrm{dBm/Hz}+10\\lg(20\\ \\mathrm{MHz})$\n$=-174+73=-101\\ \\mathrm{dBm}$", fontsize=8.5, color="#333333")
    ax1.set_xlim(-104, -79)
    ax1.set_ylim(-1.5, 0.9)
    ax1.set_yticks([])
    ax1.set_xlabel("功率 (dBm)")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("灵敏度 = 噪声底 + 噪声系数 + 所需信噪比", fontsize=10)

    bw = np.logspace(5, 8, 400)
    for nf, c, lab in ((6, GREEN, "NF = 6 dB"), (10, PRIMARY, "NF = 10 dB"), (15, SECONDARY, "NF = 15 dB")):
        ax2.semilogx(bw / 1e6, -174 + 10 * np.log10(bw) + nf + 6, color=c, lw=1.6, label=lab)
    ax2.axvline(20, color=GREY, ls="--", lw=1.0)
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%g" % v))
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.plot([20], [-85], "o", color=PRIMARY, ms=5)
    ax2.annotate("20 MHz、NF=10 dB\n$P_{sens}$ = -85 dBm", xy=(20, -85), xytext=(-120, 22), textcoords="offset points",
                 fontsize=8, color=PRIMARY)
    ax2.set_xlim(0.1, 100)
    ax2.set_ylim(-105, -65)
    ax2.set_xlabel("接收带宽 B (MHz)")
    ax2.set_ylabel("灵敏度 $P_{sens}$ (dBm)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    ax2.set_title("带宽每 x10，灵敏度恶化 10 dB", fontsize=10)
    return save(fig, "6.3", "6-3-sensitivity", output_dir)


def _two_ray(output_dir: Path | None) -> Path:
    """左：直射径与地面反射径几何；右：自由空间与两径的损耗曲线（含零陷）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6, width_ratios=[1.1, 1.0])
    ht, hr, dist = 3.0, 1.0, 60.0
    ax1.plot([0, dist], [0, 0], color="#8B5A2B", lw=2.0)
    ax1.plot([0], [ht], "o", color=PRIMARY, ms=7)
    ax1.plot([dist], [hr], "o", color=SECONDARY, ms=7)
    ax1.text(0, ht + 0.25, "发射天线 $h_t$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(dist, hr + 0.3, "接收天线 $h_r$", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.plot([0, dist], [ht, hr], color=PRIMARY, lw=1.2, ls="--")
    xm = dist * ht / (ht + hr)
    ax1.plot([0, xm, dist], [ht, 0, hr], color=ORANGE, lw=1.2)
    ax1.text(dist * 0.55, (ht + hr) / 2 + 0.4, "直射径", fontsize=8.5, color=PRIMARY)
    ax1.text(xm - 3, 0.22, "反射径", fontsize=8.5, color=ORANGE, ha="right")
    ax1.annotate("", xy=(dist, -0.55), xytext=(0, -0.55), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax1.text(dist / 2, -0.98, "距离 d", ha="center", fontsize=8.5, color="#555555")
    ax1.plot([0, 0], [0, ht], color=GREY, lw=0.8, ls=":")
    ax1.plot([dist, dist], [0, hr], color=GREY, lw=0.8, ls=":")
    ax1.text(0.8, ht / 2, "$h_t$=3 m", fontsize=8, color="#555555")
    ax1.text(dist + 0.8, hr / 2, "$h_r$=1 m", fontsize=8, color="#555555")
    ax1.text(dist / 2, ht + 0.95, "路径差 $\\Delta\\approx 2h_th_r/d$；断点 $d_b=4\\pi h_th_r/\\lambda\\approx 300$ m",
             ha="center", fontsize=8, color="#555555")
    ax1.set_xlim(-6, dist + 8)
    ax1.set_ylim(-1.4, 4.5)
    ax1.axis("off")
    ax1.set_title("两径模型：一条直射 + 一条地面反射", fontsize=10)

    lam = 0.125
    dd = np.logspace(np.log10(5), np.log10(2000), 1500)
    d1 = np.sqrt(dd**2 + (ht - hr) ** 2)
    d2 = np.sqrt(dd**2 + (ht + hr) ** 2)
    k = 2 * np.pi / lam
    field = np.abs(np.exp(-1j * k * d1) / d1 - np.exp(-1j * k * d2) / d2)
    two = -20 * np.log10(np.maximum(field * lam / (4 * np.pi), 1e-6))
    fs = 20 * np.log10(4 * np.pi * dd / lam)
    ax2.semilogx(dd, fs, color=PRIMARY, lw=1.6, label="自由空间：20 dB/decade")
    ax2.semilogx(dd, two, color=SECONDARY, lw=1.1, label="两径（含干涉）：平均 40 dB/decade")
    dbreak = 4 * np.pi * ht * hr / lam
    ax2.axvline(dbreak, color=GREY, ls="--", lw=1.0)
    ax2.text(dbreak * 1.15, 60, "断点 %.0f m" % dbreak, fontsize=8.5, color="#555555")
    for n in (1, 2, 3, 4):
        dn = 2 * ht * hr / (n * lam)
        if 5 < dn < 2000:
            ax2.plot([dn], [two[np.argmin(np.abs(dd - dn))]], "v", color=ORANGE, ms=4)
    ax2.text(130, 118, "多径零陷\n（$\\Delta=n\\lambda$）", fontsize=8, color=ORANGE)
    ax2.set_xlim(5, 2000)
    ax2.set_ylim(55, 126)
    ax2.set_xlabel("距离 d (m)")
    ax2.set_ylabel("路径损耗 (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower right", fontsize=7.5, frameon=False)
    ax2.set_title("近处干涉起落，远处按 $d^4$ 衰减", fontsize=10)
    return save(fig, "6.3", "6-3-two-ray", output_dir)


def _fading(output_dir: Path | None) -> Path:
    """左：瑞利与莱斯（K=0/4/10）包络分布；右：两径信道的频率选择性衰落。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    r = np.linspace(0, 4.5, 500)

    def i0(x):
        s = np.ones_like(x)
        term = np.ones_like(x)
        for kk in range(1, 30):
            term = term * (x / (2 * kk)) ** 2
            s = s + term
        return s

    for kk, c, lab in ((0.0, PRIMARY, "瑞利（无直射径，K=0）"), (4.0, SKY, "莱斯 K=4（6 dB）"),
                       (10.0, GREEN, "莱斯 K=10（10 dB）")):
        A = np.sqrt(kk)
        p = 2 * r * np.exp(-(r**2 + A**2)) * i0(2 * r * A)
        ax1.plot(r, p, color=c, lw=1.6, label=lab)
    ax1.set_xlim(0, 4.5)
    ax1.set_ylim(0, 1.0)
    ax1.set_xlabel("归一化包络幅度")
    ax1.set_ylabel("概率密度")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", fontsize=7.5, frameon=False)
    ax1.set_title("衰落分布：K 越大越集中在直射径附近", fontsize=10)

    f = np.linspace(0, 50, 1200)
    H = 1 + 0.7 * np.exp(-1j * 2 * np.pi * (f * 1e6) * 100e-9)
    ax2.plot(f, 20 * np.log10(np.abs(H)), color=PRIMARY, lw=1.2)
    ax2.axhline(0, color=GREY, lw=0.8, ls="--")
    ax2.annotate("时延扩展 $\\tau$=100 ns\n凹陷间隔 $1/\\tau$=10 MHz", xy=(5, -10.5), xytext=(13, -12.5),
                 fontsize=8, color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))
    ax2.set_xlim(0, 50)
    ax2.set_ylim(-15, 8)
    ax2.set_xlabel("频率 (MHz)")
    ax2.set_ylabel("信道幅度 (dB)")
    ax2.grid(True, ls="--")
    ax2.set_title("频率选择性衰落：有些频点被抵消", fontsize=10)
    return save(fig, "6.3", "6-3-fading", output_dir)


def _log_dist(output_dir: Path | None) -> Path:
    """对数距离路径损耗：n=2/3/4 三条斜线 + 阴影衰落散点带（σ=6 dB，d0=1 m）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    d = np.logspace(0, 3, 400)
    l0 = 40.0  # 2.4 GHz 在 1 m 处的自由空间损耗 20lg(4π/0.125)=40 dB
    for n, c, lab in ((2, PRIMARY, "n=2：自由空间 / 视距"), (3, ORANGE, "n=3：市区 / 有遮挡"),
                      (4, SECONDARY, "n=4：室内 / 强遮挡")):
        ax.semilogx(d, l0 + 10 * n * np.log10(d), color=c, lw=1.8, label=lab)
    l3 = l0 + 30 * np.log10(d)
    ax.fill_between(d, l3 - 6, l3 + 6, color=ORANGE, alpha=0.15, lw=0)
    rng = np.random.default_rng(7)
    dd = np.logspace(0.1, 2.9, 60)
    ax.scatter(dd, l0 + 30 * np.log10(dd) + rng.normal(0, 6, dd.size), s=9, color=ORANGE, alpha=0.55)
    ax.text(1.4, 131, "阴影衰落 $X_\\sigma$（$\\sigma$=6 dB）", fontsize=8.5, color=ORANGE)
    for n, c in ((2, PRIMARY), (3, ORANGE), (4, SECONDARY)):
        val = l0 + 10 * n * np.log10(50)
        ax.plot([50], [val], "o", color=c, ms=5)
        ax.annotate("%.0f dB" % val, xy=(50, val), xytext=(6, -13), textcoords="offset points", fontsize=8, color=c)
    ax.axvline(50, color=GREY, ls="--", lw=0.9)
    ax.text(53, 34, "d = 50 m", fontsize=8.5, color="#555555")
    ax.set_xlim(1, 1000)
    ax.set_ylim(30, 140)
    ax.set_xlabel("距离 d (m)")
    ax.set_ylabel("路径损耗 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("对数距离模型：$L(d)=L(d_0)+10n\\lg(d/d_0)+X_\\sigma$（$d_0$=1 m，2.4 GHz）", fontsize=10)
    return save(fig, "6.3", "6-3-logdist", output_dir)


def _link_chain(output_dir: Path | None) -> Path:
    """从基带到基带的全链路：每一级的 dB 数字如何相加（走一遍数值）。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=9.2, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    def box(x, y, text, color):
        ax.add_patch(FancyBboxPatch((x - 0.78, y - 0.52), 1.56, 1.04,
                                    boxstyle="round,pad=0.05,rounding_size=0.12",
                                    facecolor="#F7F9FC", edgecolor=color, lw=1.4))
        ax.text(x, y, text, ha="center", va="center", fontsize=8, color="#222222")

    top, bottom = 4.8, 1.6
    box(0.95, top, "基带 + DAC\n+ 上变频", GREY)
    box(2.95, top, "PA 输出\n+20 dBm", PRIMARY)
    box(4.95, top, "匹配/滤波\n-3 dB", PRIMARY)
    box(6.95, top, "发射天线\n$G_t$=5 dBi", SECONDARY)
    box(8.95, 3.2, "空间 50 m\n-74 dB\n穿两墙 -30 dB", ORANGE)
    box(6.95, bottom, "接收天线\n$G_r$=2 dBi", SECONDARY)
    box(4.95, bottom, "LNA\nNF=3 dB", ACCENT)
    box(2.95, bottom, "混频 + ADC", ACCENT)
    box(0.95, bottom, "基带解调\n灵敏度 -85 dBm", ACCENT)
    for x0, x1 in ((1.8, 2.1), (3.8, 4.1), (5.8, 6.1)):
        arrow(ax, (x0, top), (x1, top), color="#333333", lw=1.4)
        arrow(ax, (x1, bottom), (x0, bottom), color="#333333", lw=1.4)
    arrow(ax, (7.65, 4.45), (8.6, 3.8), color="#333333", lw=1.4)
    arrow(ax, (8.6, 2.6), (7.65, 1.95), color="#333333", lw=1.4)
    ax.text(5.0, 0.35, "dB 逐项相加：20 + 5 + 2 - 74 - 3 = -50 dBm；与灵敏度 -85 dBm 比，裕量 35 dB（穿两墙后剩 5 dB）",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("全链路：基带 -> 天线 -> 空间 -> 接收机，每级折成 dB 记账", fontsize=10)
    return save(fig, "6.3", "6-3-link-chain", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pattern_and_vswr(output_dir),
        _link_and_path(output_dir),
        _dbi_dbd(output_dir),
        _polarization(output_dir),
        _eff_size(output_dir),
        _antennas(output_dir),
        _dipole_detail(output_dir),
        _array_pattern(output_dir),
        _array_steer(output_dir),
        _friis(output_dir),
        _sensitivity(output_dir),
        _two_ray(output_dir),
        _fading(output_dir),
        _log_dist(output_dir),
        _link_chain(output_dir),
    ]
