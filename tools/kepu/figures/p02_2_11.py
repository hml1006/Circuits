"""2.11 波形发生：振荡器起振与文氏桥 RC 选频。"""

from pathlib import Path

import numpy as np

from matplotlib.ticker import NullFormatter

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.11"]


def _startup(ax):
    t = np.linspace(0, 12, 4000)
    amp = 1.0 / (1.0 + (1.0 / 0.02 - 1.0) * np.exp(-t / 1.1))
    wave = amp * np.sin(2 * np.pi * 1.5 * t)

    ax.plot(t, wave, color=PRIMARY, linewidth=0.9)
    ax.plot(t, amp, color=SECONDARY, linestyle="--", linewidth=1.2, label="振幅包络")
    ax.plot(t, -amp, color=SECONDARY, linestyle="--", linewidth=1.2)
    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax.axhline(-1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax.annotate(
        "起振：$|AF|>1$\n振幅按指数增长",
        xy=(2.2, 0.55),
        xytext=(0.3, 1.40),
        fontsize=8.5,
        color=PRIMARY,
        va="top",
        arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9),
    )
    ax.annotate(
        "平衡：$|AF|=1$\n稳幅到固定幅度",
        xy=(9.0, 1.0),
        xytext=(6.6, 1.40),
        fontsize=8.5,
        color=SECONDARY,
        va="top",
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.set_xlim(0, 12)
    ax.set_ylim(-1.25, 1.45)
    ax.set_xlabel("时间 $t/\\tau$（归一化）")
    ax.set_ylabel("输出幅度 (归一化)")
    ax.set_title("(a) 起振不是一蹴而就：先放大，再稳幅")
    ax.grid(True, linestyle="--")


def _wien(ax):
    x = np.logspace(-1.2, 1.2, 800)
    f = 1.0 / (3.0 + 1j * (x - 1.0 / x))
    mag = np.abs(f)
    phase = np.degrees(np.angle(f))

    ax.semilogx(x, mag, color=PRIMARY, label="$|F|$")
    ax.axvline(1.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.axhline(1 / 3, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.plot([1.0], [1 / 3], "o", color=SECONDARY, markersize=6)
    ax.annotate(
        "$f_0$ 处 $|F|=1/3$\n相移为 $0^\\circ$",
        xy=(1.0, 1 / 3),
        xytext=(1.35, 0.22),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.set_xlim(10 ** -1.2, 10 ** 1.2)
    ax.set_ylim(0, 0.42)
    ax.set_xlabel("频率 $f/f_0$")
    ax.set_ylabel("反馈系数 $|F|$")
    ax.set_title("(b) 文氏桥选频：只有 $f_0$ 处相移为零")
    ax.grid(True, which="both", linestyle="--")

    ax_p = ax.twinx()
    ax_p.semilogx(x, phase, color=ACCENT, linestyle="-.", linewidth=1.2, label="相移")
    ax_p.axhline(0, color=ACCENT, linewidth=0.8)
    ax_p.set_ylim(-95, 95)
    ax_p.set_ylabel("相移 (°)")
    ax_p.text(0.18, 72, "相移曲线", fontsize=8, color=ACCENT)

    ax.set_xticks([0.1, 1.0, 10.0])
    ax.set_xticklabels(["0.1", "1", "10"])
    ax.xaxis.set_minor_formatter(NullFormatter())


def _rc_oscillator(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10.8, 3.9))

    _startup(ax_a)
    _wien(ax_b)

    fig.tight_layout()
    return save_svg(fig, "2.11", "oscillator-startup-rc", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.11）：公式配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save, timing


def _box(ax, x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=8.8):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=color, lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, zorder=3)


def _arrow(ax, p0, p1, color="#333333", style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11, color=color, lw=1.1, linestyle=ls, zorder=4))


def _oscillation_condition(output_dir: Path | None) -> Path:
    """振荡条件：左看幅值（|AF| 大于/等于/小于 1），右看相位（同相叠加还是反相抵消）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    t = np.linspace(0, 8, 600)
    grow = 1 - (1 - 0.2) * np.exp(-0.55 * t)
    ax1.plot(t, grow, color=SECONDARY, lw=1.8, label=r"$|AF|>1$：起振，越长越大")
    ax1.plot(t, np.full_like(t, 0.2), color=PRIMARY, lw=1.8, ls="--", label=r"$|AF|=1$：小信号不长大")
    ax1.plot(t, 0.2 * np.exp(-0.35 * t), color=SKY, lw=1.8, ls="-.", label=r"$|AF|<1$：衰减")
    ax1.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.text(7.8, 1.04, "稳幅后的幅度", ha="right", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 8)
    ax1.set_ylim(0, 1.25)
    ax1.set_xlabel("时间")
    ax1.set_ylabel("振幅（归一化）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="center right", frameon=False, fontsize=7.8)
    ax1.set_title("(a) 幅值条件：一圈回来要更大", fontsize=10)

    th = np.linspace(0, 2 * np.pi, 400)
    for phi, c, lab in (
        (0.0, SECONDARY, r"同相 $\phi=0$：越叠越大"),
        (np.pi / 2, ORANGE, r"差 90°：$\phi=\pi/2$，长成 1.41 倍"),
        (np.pi, SKY, r"反相 $\phi=\pi$：完全抵消"),
    ):
        ax2.plot(th, np.sin(th) + np.sin(th + phi), color=c, lw=1.8, label=lab)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_xlim(0, 2 * np.pi)
    ax2.set_ylim(-2.4, 3.25)
    ax2.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    ax2.set_xticklabels(["0", "π/2", "π", "3π/2", "2π"])
    ax2.set_xlabel("绕一圈的相位（rad）")
    ax2.set_ylabel("叠加后的波形")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper center", frameon=False, fontsize=7.3)
    ax2.set_title("(b) 相位条件：整圈同相才叠加", fontsize=10)
    return save(fig, "2.11", "oscillation-condition", output_dir)


def _oscillator_blocks(output_dir: Path | None) -> Path:
    """正弦波振荡器四部分：放大、选频、正反馈、稳幅。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    ax.add_patch(Circle((0.7, 1.9), 0.13, fill=False, edgecolor="#333333", lw=1.2))
    ax.text(0.7, 1.9, "Σ", ha="center", va="center", fontsize=10)
    _box(ax, 1.5, 1.62, 1.55, 0.56, "放大电路\n增益 $A$")
    _box(ax, 3.8, 1.62, 1.55, 0.56, "选频网络\n决定 $f_0$")
    _box(ax, 3.8, 0.75, 1.55, 0.56, "正反馈网络\n反馈系数 $F$", color=SECONDARY, fc="#FCE9D6")
    _box(ax, 1.5, 2.72, 1.9, 0.5, "稳幅电路：幅度大时调小 $A$", color=GREEN, fc="#E3F1E9", fs=8.2)
    _arrow(ax, (0.02, 1.9), (0.56, 1.9))
    ax.text(0.02, 2.14, "噪声 / 扰动", fontsize=8.5, color="#555555")
    _arrow(ax, (0.83, 1.9), (1.5, 1.9))
    _arrow(ax, (3.05, 1.9), (3.8, 1.9))
    _arrow(ax, (5.35, 1.9), (6.15, 1.9))
    ax.text(6.22, 1.9, "$u_o$", fontsize=10, va="center")
    _arrow(ax, (5.6, 1.9), (5.6, 1.03))
    _arrow(ax, (5.6, 1.03), (5.35, 1.03))
    ax.text(5.68, 1.45, "取输出信号", fontsize=8.5, color="#555555")
    _arrow(ax, (3.8, 1.03), (0.7, 1.03))
    _arrow(ax, (0.7, 1.03), (0.7, 1.77))
    ax.text(2.25, 1.12, "反馈信号绕回输入（正反馈）", fontsize=8.5, color=SECONDARY)
    ax.text(0.86, 1.72, "$+$", fontsize=11, color="#333333")
    _arrow(ax, (5.6, 1.9), (5.6, 2.97), color=GREEN, ls="--")
    _arrow(ax, (5.6, 2.97), (3.4, 2.97), color=GREEN, ls="--")
    _arrow(ax, (2.45, 2.72), (2.45, 2.18), color=GREEN, ls="--")
    ax.text(4.5, 3.06, "检测幅度", fontsize=8.5, color=GREEN)
    ax.set_xlim(0, 6.7)
    ax.set_ylim(0.62, 3.35)
    ax.axis("off")
    ax.set_title("正弦波振荡器的四部分：放大、选频、正反馈、稳幅", fontsize=10)
    return save(fig, "2.11", "oscillator-blocks", output_dir)


def _wien_network(output_dir: Path | None) -> Path:
    """文氏桥 RC 串并联网络：左电路，右看两段相移在 f0 相等而抵消。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, width_ratios=[1.05, 1.0])
    import schemdraw.elements as elm

    def net(d):
        d += elm.Line().at((0, 0.2)).to((0, 2.2))
        d += elm.Dot().at((0, 2.2))
        d += elm.Label().at((-0.45, 2.35)).label("$u_i$", fontsize=10)
        d += elm.Resistor().at((0, 2.2)).to((2.4, 2.2)).label("$R$")
        d += elm.Capacitor().at((2.4, 2.2)).to((4.8, 2.2)).label("$C$")
        d += elm.Dot().at((4.8, 2.2))
        d += elm.Label().at((5.3, 2.2)).label("$u_o$", fontsize=10)
        d += elm.Line().at((4.8, 2.2)).to((4.8, 1.7))
        d += elm.Line().at((4.2, 1.7)).to((5.4, 1.7))
        d += elm.Resistor().at((4.2, 1.7)).down().length(1.5).label("$R$", loc="bottom")
        d += elm.Capacitor().at((5.4, 1.7)).down().length(1.5).label("$C$", loc="bottom")
        d += elm.Line().at((4.2, 0.2)).to((5.4, 0.2))
        d += elm.Line().at((0, 0.2)).to((4.2, 0.2))
        d += elm.Ground().at((2.4, 0.2))
        d += elm.Label().at((1.2, 2.75)).label("串联支路 $Z_1$", fontsize=9)
        d += elm.Label().at((5.2, 1.15)).label("并联支路 $Z_2$", fontsize=9)

    circuit(ax1, net, fontsize=9.5)
    ax1.set_xlim(-0.8, 6.1)
    ax1.set_ylim(-0.4, 3.5)
    ax1.set_title("(a) RC 串并联网络：$Z_2$ 上取输出电压", fontsize=10)

    x = np.logspace(-1, 1, 600)
    ph1 = -np.degrees(np.arctan(1.0 / x))
    ph2 = -np.degrees(np.arctan(x))
    ax2.semilogx(x, ph1, color=PRIMARY, lw=1.8, label="$Z_1$ 的相位")
    ax2.semilogx(x, ph2, color=SECONDARY, lw=1.8, label="$Z_2$ 的相位")
    ax2.axhline(-45, color=GREY, ls=":", lw=1.0)
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.plot([1.0], [-45], "o", color=ORANGE, ms=6)
    ax2.annotate("$\\omega RC=1$：两段都转 -45°\n相减为 0°，且 $|F|=1/3$", xy=(1.0, -45), xytext=(0.11, -44),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0.1, 10)
    ax2.set_ylim(-95, 5)
    ax2.set_xticks([0.1, 1.0, 10.0])
    ax2.set_xticklabels(["0.1", "1", "10"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("归一化频率 $f/f_0$")
    ax2.set_ylabel("阻抗相位 (°)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper center", frameon=False, fontsize=8)
    ax2.set_title("(b) 两段相移相等时，总相移为零", fontsize=10)
    return save(fig, "2.11", "wien-network", output_dir)


def _amplitude_stabilize(output_dir: Path | None) -> Path:
    """稳幅：环路增益随输出幅度下降，与 |AF|=1 的交点就是平衡幅度。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.4)
    a = np.linspace(0, 1.7, 500)
    af = 1.10 - 0.10 * a ** 2
    ax.plot(a, af, color=PRIMARY, lw=2.0, label="环路增益 $|AF|$（幅度越大，增益越低）")
    ax.axhline(1.0, color=GREY, ls="--", lw=1.1)
    ax.text(0.02, 1.012, "$|AF|=1$ 平衡线", fontsize=8.5, color="#555555")
    ax.axvspan(0, 1.0, color=ORANGE, alpha=0.10, lw=0)
    ax.axvspan(1.0, 1.7, color=SKY, alpha=0.10, lw=0)
    ax.plot([1.0], [1.0], "o", color=SECONDARY, ms=7, zorder=4)
    ax.annotate("平衡点：幅度停在 1\n$|AF|=1$，不再涨也不再缩", xy=(1.0, 1.0), xytext=(1.04, 1.045),
                fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("", xy=(0.9, 1.06), xytext=(0.2, 1.06), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax.text(0.55, 1.075, "$|AF|>1$：幅度涨", ha="center", fontsize=8.5, color=ORANGE)
    ax.annotate("", xy=(1.08, 0.98), xytext=(1.6, 0.98), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(1.36, 0.945, "$|AF|<1$：幅度回落", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(0, 1.7)
    ax.set_ylim(0.82, 1.15)
    ax.set_xlabel("输出幅度（归一化）")
    ax.set_ylabel("环路增益 $|AF|$")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("稳幅：增益随幅度自动下降，自己找到平衡点", fontsize=10)
    return save(fig, "2.11", "amplitude-stabilize", output_dir)


def _lc_resonance(output_dir: Path | None) -> Path:
    """LC 并联谐振：阻抗幅值与相位随频率变化，不同 Q 对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    x = np.logspace(-1.2, 1.2, 800)
    for Q, c, ls in ((2, SKY, ":"), (10, PRIMARY, "-"), (50, SECONDARY, "--")):
        Z = 1.0 / (1.0 / Q + 1j * (x - 1.0 / x))
        ax1.semilogx(x, np.abs(Z) / Q, color=c, ls=ls, lw=1.8, label="$Q=%d$" % Q)
        if Q in (10, 50):
            ax2.semilogx(x, np.degrees(np.angle(Z)), color=c, ls=ls, lw=1.8, label="$Q=%d$" % Q)
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0], [1.0], "o", color=ORANGE, ms=6)
    ax1.annotate("谐振点：$|Z|=Z_0=Q\\omega_0 L$\n$Q$ 越高，峰越尖", xy=(1.0, 1.0), xytext=(1.35, 0.70),
                 fontsize=8.3, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.set_xlim(10 ** -1.2, 10 ** 1.2)
    ax1.set_ylim(0, 1.1)
    ax1.set_xticks([0.1, 0.3, 1.0, 3.0, 10.0])
    ax1.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("归一化频率 $f/f_0$")
    ax1.set_ylabel("归一化阻抗 $|Z|/Z_0$")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("(a) 阻抗幅值：谐振时最大", fontsize=10)

    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.text(0.13, 60, "感性\n（电感主导）", fontsize=8.5, color="#555555")
    ax2.text(4.0, -80, "容性\n（电容主导）", fontsize=8.5, color="#555555")
    ax2.annotate("$f_0$ 处相位 0°：纯电阻", xy=(1.0, 0), xytext=(1.3, 34), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(10 ** -1.2, 10 ** 1.2)
    ax2.set_ylim(-95, 95)
    ax2.set_xticks([0.1, 0.3, 1.0, 3.0, 10.0])
    ax2.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("归一化频率 $f/f_0$")
    ax2.set_ylabel("阻抗相位 (°)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8)
    ax2.set_title("(b) 相位：谐振时纯电阻，两侧偏感性/容性", fontsize=10)
    return save(fig, "2.11", "lc-resonance", output_dir)


def _three_point(output_dir: Path | None) -> Path:
    """Hartley / Colpitts / Clapp 三种三点式并排：反馈取自分压点，Clapp 加小电容 C3 稳频。"""
    fig, axes = panel_grid(3, width=3.5, height=3.3)
    import schemdraw.elements as elm

    def amp(d):
        d += elm.RBox(w=1.3, h=0.75).at((0.9, 2.2)).label("放大 $A$", fontsize=8.5)
        d += elm.Dot().at((2.2, 2.2))

    def hartley(d):
        amp(d)
        d += elm.Line().at((2.2, 2.2)).to((3.2, 2.2))
        d += elm.Inductor().at((3.2, 2.2)).down().length(1.25).label("$L_1$", loc="bottom")
        d += elm.Dot().at((3.2, 0.95))
        d += elm.Inductor().at((3.2, 0.95)).down().length(1.25).label("$L_2$", loc="bottom")
        d += elm.Dot().at((3.2, -0.3))
        d += elm.Line().at((3.2, 2.2)).to((4.6, 2.2))
        d += elm.Capacitor().at((4.6, 2.2)).down().length(2.5).label("$C$", loc="bottom")
        d += elm.Line().at((4.6, -0.3)).to((3.2, -0.3))
        d += elm.Line().at((3.2, 0.95)).to((0.9, 0.95))
        d += elm.Line().at((0.9, 0.95)).to((0.9, 2.2))
        d += elm.Ground().at((3.2, -0.3))
        d += elm.Label().at((2.45, 0.95)).label("抽头", fontsize=8)

    def colpitts(d):
        amp(d)
        d += elm.Line().at((2.2, 2.2)).to((4.6, 2.2))
        d += elm.Dot().at((3.2, 2.2))
        d += elm.Capacitor().at((3.2, 2.2)).down().length(1.25).label("$C_1$", loc="bottom")
        d += elm.Dot().at((3.2, 0.95))
        d += elm.Capacitor().at((3.2, 0.95)).down().length(1.25).label("$C_2$", loc="bottom")
        d += elm.Dot().at((3.2, -0.3))
        d += elm.Inductor().at((4.6, 2.2)).down().length(2.5).label("$L$", loc="bottom")
        d += elm.Line().at((4.6, -0.3)).to((3.2, -0.3))
        d += elm.Line().at((3.2, 0.95)).to((0.9, 0.95))
        d += elm.Line().at((0.9, 0.95)).to((0.9, 2.2))
        d += elm.Ground().at((3.2, -0.3))
        d += elm.Label().at((2.45, 0.95)).label("抽头", fontsize=8)

    def clapp(d):
        amp(d)
        d += elm.Line().at((2.2, 2.2)).to((4.6, 2.2))
        d += elm.Dot().at((3.2, 2.2))
        d += elm.Capacitor().at((3.2, 2.2)).down().length(1.25).label("$C_1$", loc="bottom")
        d += elm.Dot().at((3.2, 0.95))
        d += elm.Capacitor().at((3.2, 0.95)).down().length(1.25).label("$C_2$", loc="bottom")
        d += elm.Dot().at((3.2, -0.3))
        d += elm.Inductor().at((4.6, 2.2)).down().length(1.25).label("$L$", loc="bottom")
        d += elm.Capacitor().at((4.6, 0.95)).down().length(1.25).label("$C_3$", loc="bottom")
        d += elm.Line().at((4.6, -0.3)).to((3.2, -0.3))
        d += elm.Line().at((3.2, 0.95)).to((0.9, 0.95))
        d += elm.Line().at((0.9, 0.95)).to((0.9, 2.2))
        d += elm.Ground().at((3.2, -0.3))
        d += elm.Label().at((2.45, 0.95)).label("抽头", fontsize=8)

    builders = (
        (hartley, "(a) Hartley 电感三点式\n反馈取自电感分压", "$f_0=1/(2\\pi\\sqrt{(L_1+L_2+2M)C})$"),
        (colpitts, "(b) Colpitts 电容三点式\n反馈取自电容分压", "$f_0=1/(2\\pi\\sqrt{L\\cdot C_1C_2/(C_1+C_2)})$"),
        (clapp, "(c) Clapp 克拉泼\n串联小电容 $C_3$", "$C_3\\ll C_1,C_2$ 时 $f_0\\approx 1/(2\\pi\\sqrt{LC_3})$"),
    )
    for ax, (fn, title, formula) in zip(axes, builders):
        circuit(ax, fn, fontsize=9)
        ax.set_xlim(-0.2, 5.4)
        ax.set_ylim(-0.75, 3.15)
        ax.set_title(title, fontsize=9.5)
        ax.text(0.5, -0.03, formula, transform=ax.transAxes, ha="center", va="top",
                fontsize=8.5, color=PRIMARY)
    return save(fig, "2.11", "three-point-oscillators", output_dir)


def _crystal(output_dir: Path | None) -> Path:
    """石英晶体：左等效电路，右电抗曲线标 fs、fp 与串联/并联型工作点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.05, 1.0])
    import schemdraw.elements as elm

    def xtal(d):
        d += elm.Dot().at((0, 2.4))
        d += elm.Label().at((-0.45, 2.4)).label("1", fontsize=10)
        d += elm.Line().at((0, 2.4)).to((0.5, 2.4))
        d += elm.Inductor().at((0.5, 2.4)).right().length(2.0).label("$L_q$")
        d += elm.Capacitor().right().length(2.0).label("$C_q$")
        d += elm.Resistor().right().length(2.0).label("$R_q$")
        d += elm.Line().to((7.0, 2.4))
        d += elm.Dot().at((7.0, 2.4))
        d += elm.Label().at((7.45, 2.4)).label("2", fontsize=10)
        d += elm.Line().at((0, 2.4)).down().length(1.3)
        d += elm.Capacitor().at((0, 1.1)).right().length(7.0).label("$C_0$", loc="bottom")
        d += elm.Line().at((7.0, 1.1)).up().to((7.0, 2.4))
        d += elm.Label().at((3.5, 3.05)).label("动态支路：机械振动", fontsize=8.5)
        d += elm.Label().at((3.5, 0.45)).label("封装电容", fontsize=8.5)

    circuit(ax1, xtal, fontsize=9.5)
    ax1.set_xlim(-0.9, 8.0)
    ax1.set_ylim(0.0, 3.7)
    ax1.set_title("(a) 石英晶体等效电路", fontsize=10)

    Lq, Cq, C0, Rq = 1.266, 0.02e-12, 5e-12, 50.0
    fs = 1.0 / (2 * np.pi * np.sqrt(Lq * Cq))
    fp = fs * np.sqrt(1 + Cq / C0)
    f = np.linspace(0.997 * fs, 1.006 * fs, 3000)
    w = 2 * np.pi * f
    zs = Rq + 1j * w * Lq + 1.0 / (1j * w * Cq)
    z = 1.0 / (1j * w * C0 + 1.0 / zs)
    x = np.clip(z.imag / 1e3, -40, 40)
    ax2.plot(f / fs, x, color=PRIMARY, lw=1.8)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(1.0, color=SECONDARY, ls="--", lw=1.0)
    ax2.axvline(fp / fs, color=ORANGE, ls="--", lw=1.0)
    ax2.axvspan(1.0, fp / fs, color=ORANGE, alpha=0.18, lw=0)
    ax2.annotate("感性区（$f_s$ 到 $f_p$，极窄）", xy=(1.001, 26), xytext=(1.0034, 36),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("串联谐振 $f_s$：$X=0$\n串联型工作点", xy=(1.0, 0), xytext=(0.9972, -32),
                 fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("并联谐振 $f_p$：$X$ 趋于无穷\n并联型工作点取在感性区内", xy=(fp / fs, 2), xytext=(1.0032, 10),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0.997, 1.006)
    ax2.set_ylim(-45, 45)
    ax2.set_xlabel("频率 $f/f_s$")
    ax2.set_ylabel("电抗 $X$ (kΩ)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 电抗曲线：只在 $f_s$ 与 $f_p$ 之间呈感性", fontsize=10)
    return save(fig, "2.11", "crystal-equivalent", output_dir)


def _bjt_multivibrator(output_dir: Path | None) -> Path:
    """BJT 非稳态多谐振荡器：交叉耦合电路 + 两管集电极/基极交替波形，标 0.69RC。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.2, 4.4))
    gs = fig.add_gridspec(3, 2, width_ratios=[1.05, 1.3], hspace=0.55)
    ax_c = fig.add_subplot(gs[:, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 1], sharex=ax1)
    ax3 = fig.add_subplot(gs[2, 1], sharex=ax1)
    import schemdraw.elements as elm

    def astable(d):
        q1 = d.add(elm.BjtNpn(circle=True).at((1.4, 1.6)).theta(0))
        q2 = d.add(elm.BjtNpn(circle=True).at((3.1, 1.6)).theta(0).reverse())
        c1, e1 = q1.absanchors["collector"], q1.absanchors["emitter"]
        c2, e2 = q2.absanchors["collector"], q2.absanchors["emitter"]
        b1, b2 = q1.absanchors["base"], q2.absanchors["base"]
        d += elm.Line().at((c1[0], 3.6)).to((c2[0], 3.6))
        d += elm.Label().at(((c1[0] + c2[0]) / 2, 3.32)).label("$+V_{CC}$", fontsize=9)
        d += elm.Resistor().at(c1).up().to((c1[0], 3.6)).label("$R_1$", loc="left")
        d += elm.Resistor().at(c2).up().to((c2[0], 3.6)).label("$R_2$", loc="right")
        d += elm.Line().at(e1).down().to((e1[0], 0.4))
        d += elm.Line().at(e2).down().to((e2[0], 0.4))
        d += elm.Line().at((e1[0], 0.4)).to((e2[0], 0.4))
        d += elm.Ground().at(((e1[0] + e2[0]) / 2, 0.4))
        d += elm.Line().at(c1).left().to((1.9, c1[1]))
        d += elm.Line().at((1.9, c1[1])).up().to((1.9, 3.9))
        d += elm.Line().at((1.9, 3.9)).to((2.55, 3.9))
        d += elm.Capacitor().at((2.55, 3.9)).right().length(1.2).label("$C_1$", loc="top")
        d += elm.Line().at((3.75, 3.9)).to((b2[0], 3.9))
        d += elm.Line().at((b2[0], 3.9)).down().to(b2)
        d += elm.Line().at(c2).right().to((5.3, c2[1]))
        d += elm.Line().at((5.3, c2[1])).down().to((5.3, -0.2))
        d += elm.Line().at((5.3, -0.2)).to((3.65, -0.2))
        d += elm.Capacitor().at((3.65, -0.2)).left().length(1.2).label("$C_2$", loc="bottom")
        d += elm.Line().at((2.45, -0.2)).to((0.9, -0.2))
        d += elm.Line().at((0.9, -0.2)).up().to((0.9, b1[1]))
        d += elm.Line().at((0.9, b1[1])).to(b1)
        d += elm.Label().at((1.2, 1.0)).label("$Q_1$", fontsize=9)
        d += elm.Label().at((4.72, 1.0)).label("$Q_2$", fontsize=9)

    circuit(ax_c, astable, fontsize=9.5)
    ax_c.set_xlim(0.4, 5.9)
    ax_c.set_ylim(-0.6, 4.3)
    ax_c.set_title("(a) 交叉耦合，$T = 0.69(R_1C_1 + R_2C_2)$", fontsize=10)

    Vcc = 1.0
    half = np.log(2.0)
    T = 2 * half
    t = np.linspace(0, 2 * T, 1600)
    u = t % T
    v_c1 = np.where(u < half, 1 - np.exp(-u / 0.10), np.exp(-(u - half) / 0.10)) * Vcc
    v_c2 = np.where(u < half, np.exp(-u / 0.10), 1 - np.exp(-(u - half) / 0.10)) * Vcc
    v_b1 = np.where(u < half, Vcc - 2 * Vcc * np.exp(-u), 0.7)
    ax1.plot(t, v_c1, color=PRIMARY, lw=1.6)
    ax1.set_ylim(-0.15, 1.25)
    ax1.set_ylabel("$v_{C1}$")
    ax1.grid(True, ls="--")
    ax1.set_title("(b) 集电极 $v_{C1}$：导通拉低、截止接近 $V_{CC}$", fontsize=9)
    ax2.plot(t, v_c2, color=SECONDARY, lw=1.6)
    ax2.set_ylim(-0.15, 1.25)
    ax2.set_ylabel("$v_{C2}$")
    ax2.grid(True, ls="--")
    ax2.set_title("(c) 集电极 $v_{C2}$：与 $v_{C1}$ 反相", fontsize=9)
    ax3.plot(t, v_b1, color=GREEN, lw=1.6)
    ax3.axhline(0, color=GREY, ls=":", lw=1.0)
    ax3.set_ylim(-1.85, 1.2)
    ax3.set_ylabel("$v_{B1}$")
    ax3.grid(True, ls="--")
    for ax in (ax1, ax2, ax3):
        ax.axvline(half, color=ORANGE, ls="--", lw=0.9)
        ax.axvline(T, color=ORANGE, ls="--", lw=0.9)
    ax3.annotate("$0.69RC$：基极从 $-V_{CC}$ 充到 0，\n晶体管由截止转为导通", xy=(half, 0), xytext=(0.78, -1.66),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.tick_params(labelbottom=False)
    ax2.tick_params(labelbottom=False)
    ax3.set_xlim(0, 2 * T)
    ax3.set_xlabel("时间（以 $RC$ 为单位）")
    return save_svg(fig, "2.11", "bjt-multivibrator", output_dir)


def _relaxation(output_dir: Path | None) -> Path:
    """方波振荡器（弛张振荡器）：滞回比较器 + RC，T = 2RC ln(1 + 2R1/R2)。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.6, 4.1))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.3], height_ratios=[1, 1.15], hspace=0.55)
    ax_c = fig.add_subplot(gs[:, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 1], sharex=ax1)
    import schemdraw.elements as elm

    def osc(d):
        op = d.add(elm.Opamp(leads=True).at((1.6, 1.8)))
        d += elm.Line().at(op.absanchors["out"]).to((5.6, 1.8))
        d += elm.Dot().at((5.6, 1.8))
        d += elm.Label().at((5.75, 1.8)).label("$v_O$", loc="left", fontsize=10)
        in1 = op.absanchors["in1"]
        d += elm.Line().at(in1).left().to((0.8, in1[1]))
        d += elm.Dot().at((0.8, in1[1]))
        d += elm.Capacitor().at((0.8, in1[1])).down().to((0.8, in1[1] - 0.9)).label("$C$", loc="bottom")
        d += elm.Ground().at((0.8, in1[1] - 0.9))
        d += elm.Line().at((0.8, in1[1])).up().to((0.8, 3.5))
        d += elm.Resistor().at((0.8, 3.5)).right().to((5.6, 3.5)).label("$R$", loc="top")
        d += elm.Line().at((5.6, 3.5)).down().to((5.6, 1.8))
        in2 = op.absanchors["in2"]
        d += elm.Line().at(in2).left().to((0.8, in2[1]))
        d += elm.Dot().at((0.8, in2[1]))
        d += elm.Resistor().at((0.8, in2[1])).down().to((0.8, 0.45)).label("$R_1$", loc="bottom")
        d += elm.Ground().at((0.8, 0.45))
        d += elm.Line().at((0.8, in2[1])).left().to((0.3, in2[1]))
        d += elm.Line().at((0.3, in2[1])).down().to((0.3, -0.2))
        d += elm.Resistor().at((0.3, -0.2)).right().to((5.6, -0.2)).label("$R_2$", loc="bottom")
        d += elm.Line().at((5.6, -0.2)).up().to((5.6, 1.8))

    circuit(ax_c, osc, fontsize=9.5)
    ax_c.set_xlim(-0.2, 6.7)
    ax_c.set_ylim(-0.7, 4.0)
    ax_c.set_title("(a) 滞回比较器 + RC：电容到阈值就翻转", fontsize=10)

    T = 2.0 * np.log(3.0)
    t = np.linspace(0, 2 * T, 800)
    u = t % T
    vc = np.where(u < T / 2, -0.5 + u / (T / 2), 1.5 - u / (T / 2))
    vo = np.where(u < T / 2, 1.0, -1.0)
    ax1.plot(t, vo, color=PRIMARY, lw=1.8)
    ax1.set_ylim(-1.4, 1.4)
    ax1.set_yticks([-1, 1], ["$-V_{sat}$", "$+V_{sat}$"])
    ax1.grid(True, ls="--")
    ax1.set_title("(b) 比较器输出：方波", fontsize=9.5)
    ax2.plot(t, vc, color=SECONDARY, lw=1.8)
    ax2.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax2.axhline(-0.5, color=GREY, ls=":", lw=1.0)
    for k in range(1, 5):
        ax1.axvline(k * T / 2, color=ORANGE, ls="--", lw=0.9)
        ax2.axvline(k * T / 2, color=ORANGE, ls="--", lw=0.9)
    ax2.annotate("翻转点：$v_C$ 到达 $\\pm V_T$", xy=(1.0, 0.5), xytext=(1.25, 0.72), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_ylim(-0.85, 0.95)
    ax2.set_xlim(0, 2 * T)
    ax2.set_xlabel("时间（以 $RC$ 为单位）")
    ax2.set_ylabel("$v_C$")
    ax2.set_yticks([-0.5, 0, 0.5], ["$-V_T$", "0", "$+V_T$"])
    ax2.grid(True, ls="--")
    ax2.set_title("(c) 电容电压：在 $\\pm V_T$ 间指数充放电（$R_1=R_2$ 时 $T$ 约 $2.2RC$）", fontsize=9.2)
    ax1.tick_params(labelbottom=False)
    return save_svg(fig, "2.11", "relaxation-oscillator", output_dir)


def _triangle_generator(output_dir: Path | None) -> Path:
    """三角波发生器：滞回比较器 + 积分器闭环，方波与三角波时序对照。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.6, 4.0))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.3], height_ratios=[1, 1.15], hspace=0.55)
    ax_c = fig.add_subplot(gs[:, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 1], sharex=ax1)
    _box(ax_c, 0.08, 2.05, 1.5, 0.72, "滞回比较器\n阈值 $\\pm V_T$")
    _box(ax_c, 2.35, 2.05, 1.45, 0.72, "积分器\n$R$、$C$")
    _arrow(ax_c, (1.58, 2.41), (2.35, 2.41))
    ax_c.text(1.96, 2.56, "$v_O$ 方波", ha="center", fontsize=8, color=PRIMARY)
    _arrow(ax_c, (3.8, 2.41), (4.65, 2.41))
    ax_c.text(4.75, 2.41, "三角波\n$v_C$", va="center", fontsize=8.5)
    _arrow(ax_c, (4.2, 2.41), (4.2, 1.2))
    _arrow(ax_c, (4.2, 1.2), (0.83, 1.2))
    _arrow(ax_c, (0.83, 1.2), (0.83, 2.05))
    ax_c.text(2.5, 1.28, "反馈：三角波到阈值就翻转", ha="center", fontsize=8, color=SECONDARY)
    ax_c.text(2.4, 0.55, "比较器输出 $\\pm V_{sat}$，\n三角波斜率 $\\pm V_{sat}/(RC)$", ha="center", fontsize=8.3, color="#333333")
    ax_c.set_xlim(0, 5.8)
    ax_c.set_ylim(0.3, 3.0)
    ax_c.axis("off")
    ax_c.set_title("(a) 滞回比较器 + 积分器闭环", fontsize=10)

    T = 2.0
    t = np.linspace(0, 2 * T, 800)
    u = t % T
    vc = np.where(u < T / 2, -0.5 + u / (T / 2), 1.5 - u / (T / 2))
    vo = np.where(u < T / 2, 1.0, -1.0)
    ax1.plot(t, vo, color=PRIMARY, lw=1.8)
    ax1.set_ylim(-1.4, 1.4)
    ax1.set_yticks([-1, 1], ["$-V_{sat}$", "$+V_{sat}$"])
    ax1.grid(True, ls="--")
    ax1.set_title("(b) 比较器输出：方波", fontsize=9.5)
    ax2.plot(t, vc, color=SECONDARY, lw=1.8)
    ax2.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax2.axhline(-0.5, color=GREY, ls=":", lw=1.0)
    for k in range(1, 5):
        ax1.axvline(k * T / 2, color=ORANGE, ls="--", lw=0.9)
        ax2.axvline(k * T / 2, color=ORANGE, ls="--", lw=0.9)
    ax2.annotate("翻转点：$v_C$ 到达 $\\pm V_T$", xy=(1.0, 0.5), xytext=(1.2, 0.72), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_ylim(-0.85, 0.95)
    ax2.set_xlim(0, 2 * T)
    ax2.set_xlabel("时间（以 $RC$ 为单位）")
    ax2.set_ylabel("$v_C$")
    ax2.set_yticks([-0.5, 0, 0.5], ["$-V_T$", "0", "$+V_T$"])
    ax2.grid(True, ls="--")
    ax2.set_title("(c) 积分器输出：三角波", fontsize=9.5)
    ax1.tick_params(labelbottom=False)
    return save_svg(fig, "2.11", "triangle-generator", output_dir)


def _function_gen(output_dir: Path | None) -> Path:
    """函数发生器的频率调节：恒流源充放电 + 滞回比较器，f = I_C/(2 C ΔV)。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4, width_ratios=[1.15, 1.0])
    _box(ax1, 0.05, 2.15, 1.25, 0.68, "恒流源\n$I_C$（可调）", fs=8.3)
    _box(ax1, 1.55, 2.15, 1.1, 0.68, "换向开关\n$\\pm I_C$", color=SECONDARY, fc="#FCE9D6", fs=8.3)
    _box(ax1, 2.9, 2.15, 1.0, 0.68, "定时电容\n$C$", fs=8.3)
    _box(ax1, 4.15, 2.15, 1.35, 0.68, "滞回比较器\n阈值 $\\pm\\Delta V/2$", fs=8.3)
    _arrow(ax1, (1.3, 2.49), (1.55, 2.49))
    _arrow(ax1, (2.65, 2.49), (2.9, 2.49))
    _arrow(ax1, (3.9, 2.49), (4.15, 2.49))
    _arrow(ax1, (5.5, 2.49), (6.1, 2.49))
    ax1.text(6.15, 2.49, "方波", va="center", fontsize=8.5)
    _arrow(ax1, (3.4, 2.83), (3.4, 3.25))
    ax1.text(3.45, 3.3, "三角波 $v_C$", fontsize=8.5, color=PRIMARY)
    _arrow(ax1, (4.8, 2.15), (4.8, 1.35), color=SECONDARY)
    _arrow(ax1, (4.8, 1.35), (2.1, 1.35), color=SECONDARY)
    _arrow(ax1, (2.1, 1.35), (2.1, 2.15), color=SECONDARY)
    ax1.text(3.45, 1.43, "到阈值就反向充电", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(3.2, 0.72, "$f = \\frac{I_C}{2 C \\Delta V}$", ha="center", fontsize=11, color=PRIMARY)
    ax1.set_xlim(0, 6.7)
    ax1.set_ylim(0.55, 3.55)
    ax1.axis("off")
    ax1.set_title("(a) 恒流充放电 + 滞回比较器", fontsize=10)

    t = np.linspace(0, 2.2, 800)
    dv = 1.0

    def tri(t, I):
        half = dv / I
        u = t % (2 * half)
        return np.where(u < half, -dv / 2 + I * u, dv / 2 - I * (u - half))

    ax2.plot(t, tri(t, 1.0), color=PRIMARY, lw=1.8, label="$I_C$：频率 $f$")
    ax2.plot(t, tri(t, 2.0), color=SECONDARY, lw=1.8, label="$2I_C$：频率 $2f$")
    ax2.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax2.axhline(-0.5, color=GREY, ls=":", lw=1.0)
    ax2.text(2.15, 0.55, "$+\\Delta V/2$", ha="right", fontsize=8, color="#555555")
    ax2.text(2.15, -0.72, "$-\\Delta V/2$", ha="right", fontsize=8, color="#555555")
    ax2.annotate("电流加倍：斜率加倍\n周期减半，频率加倍", xy=(0.5, 0.0), xytext=(0.62, -0.98), fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 2.2)
    ax2.set_ylim(-1.2, 1.0)
    ax2.set_xlabel("时间（归一化）")
    ax2.set_ylabel("电容电压 $v_C$")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("(b) 斜率 = $I_C/C$，阈值差 $\\Delta V$", fontsize=10)
    return save(fig, "2.11", "function-gen-frequency", output_dir)


def _555_monostable(output_dir: Path | None) -> Path:
    """555 单稳态三行时序：触发脉冲、输出脉冲 T_W=1.1RC、电容充电波形。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.4)

    def vc(t):
        return np.where(
            t < 1.0,
            0.0,
            np.where(t < 2.1, 1 - np.exp(-(t - 1.0)), (1 - np.exp(-1.1)) * np.exp(-(t - 2.1) / 0.08)),
        )

    rows = [
        {"name": "触发 $v_I$", "kind": "levels", "levels": [(0, 1.0, 1), (1.0, 1.4, 0), (1.4, 4.6, 1)]},
        {"name": "输出 $v_O$", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 2.1, 1), (2.1, 4.6, 0)]},
        {"name": "电容 $v_C$", "kind": "analog", "fn": vc, "t0": 0, "t1": 4.6, "ylim": (0, 1.0), "xlabel": "时间（以 $RC$ 为单位）"},
    ]
    timing(ax, rows, t_max=4.6, marks=[(1.0, "触发脉冲"), (2.1, "$T_W = 1.1RC$")])
    y2 = -2 - 0.38 + 0.76 * (2 / 3)
    ax.plot([0.7, 3.0], [y2, y2], ls=":", color=GREY, lw=1.0)
    ax.text(3.05, y2, "2/3 $V_{CC}$ 阈值", va="center", fontsize=8, color="#555555")
    ax.text(3.5, -2.08, "到阈值自动放电；脉宽只由 $R$、$C$ 决定", fontsize=7.5, color="#333333")
    ax.set_title("555 单稳态：触发一下，输出宽度 $T_W = 1.1RC$ 的脉冲", fontsize=10)
    return save(fig, "2.11", "555-monostable", output_dir)


def _555_astable(output_dir: Path | None) -> Path:
    """555 无稳态：电容在 V_CC/3 与 2V_CC/3 间充放电，输出方波；R1=R2=1k, C=1uF。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.5)
    t_hi = 2.0 * np.log(2.0)   # (R1+R2)C ln2，ms
    t_lo = 1.0 * np.log(2.0)   # R2 C ln2，ms
    T = t_hi + t_lo

    def vc(t):
        u = t % T
        charge = 1 - (2 / 3) * np.exp(-u / 2.0)
        discharge = (2 / 3) * np.exp(-(u - t_hi) / 1.0)
        return np.where(u < t_hi, charge, discharge)

    levels = []
    for k in range(3):
        levels.append((k * T, k * T + t_hi, 1))
        levels.append((k * T + t_hi, (k + 1) * T, 0))
    rows = [
        {"name": "输出 $v_O$", "kind": "levels", "levels": levels},
        {"name": "电容 $v_C$", "kind": "analog", "fn": vc, "t0": 0, "t1": 3 * T, "ylim": (0.3, 0.7),
         "xlabel": "时间 (ms)，$R_1=R_2=1$ kΩ，$C=1$ μF，$T$ 约 2.08 ms（$f$ 约 481 Hz）"},
    ]
    timing(ax, rows, t_max=3 * T, marks=[(T, "$T$")])
    y2 = -1 - 0.38 + 0.76 * (2 / 3 - 0.3) / 0.4
    y1 = -1 - 0.38 + 0.76 * (1 / 3 - 0.3) / 0.4
    ax.plot([0.1, 3 * T - 0.05], [y2, y2], ls=":", color=GREY, lw=1.0)
    ax.plot([0.1, 3 * T - 0.05], [y1, y1], ls=":", color=GREY, lw=1.0)
    ax.text(0.15, y2 + 0.04, "$2V_{CC}/3$", fontsize=8, color="#555555",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=0.5))
    ax.text(0.15, y1 + 0.04, "$V_{CC}/3$", fontsize=8, color="#555555",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=0.5))
    ax.text(t_hi / 2, 0.42, "充电：$(R_1+R_2)C$", ha="center", fontsize=7.8, color=SECONDARY)
    ax.text(t_hi + t_lo / 2, -0.51, "放电：$R_2C$", ha="center", fontsize=7.5, color=PRIMARY)
    ax.set_title("555 无稳态：充放电路径不同，占空比 $D=(R_1+R_2)/(R_1+2R_2)=66.7\\%$", fontsize=10)
    return save(fig, "2.11", "555-astable", output_dir)


def _pll_lock(output_dir: Path | None) -> Path:
    """PLL 锁定过程：f_in 与 f_out 频率差收敛，鉴相器输出由拍频变为直流。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.8)
    f_in = 10.0

    def f_out(t):
        return f_in - 3.0 * np.exp(-t / 2.0)

    def v_pd(t):
        phi = 2 * np.pi * 6.0 * (1 - np.exp(-t / 2.0))
        return 0.5 + 0.45 * np.cos(phi)

    rows = [
        {"name": "输入 $f_{in}$", "kind": "analog", "fn": lambda t: np.full_like(t, f_in), "t0": 0, "t1": 10, "ylim": (6.5, 10.5)},
        {"name": "输出 $f_{out}$", "kind": "analog", "fn": f_out, "t0": 0, "t1": 10, "ylim": (6.5, 10.5)},
        {"name": "鉴相器 $v_{PD}$", "kind": "analog", "fn": v_pd, "t0": 0, "t1": 10, "ylim": (-0.05, 1.05), "xlabel": "时间"},
    ]
    timing(
        ax,
        rows,
        t_max=10,
        marks=[(5.5, "进入锁定")],
        phases=[(0, 5.5, "牵引：拍频越来越慢"), (5.5, 10, "锁定：$f_{out}=f_{in}$，相位差恒定")],
    )
    ax.set_title("PLL 锁定：频率差收敛到 0，鉴相器输出由拍频变成直流", fontsize=10)
    return save(fig, "2.11", "pll-lock", output_dir)


def _vco_characteristic(output_dir: Path | None) -> Path:
    """VCO 控制特性：f_out = f0 + K_VCO vc，控制电压一跳频率立刻跟上。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    vc = np.linspace(-2.0, 2.0, 300)
    f0, kvco = 10.0, 5.0
    ax1.plot(vc, f0 + kvco * vc, color=PRIMARY, lw=2.0, label="$f_{out}=f_0+K_{VCO}v_c$")
    ax1.plot([0], [f0], "o", color=SECONDARY, ms=6)
    ax1.annotate("中心频率 $f_0$（$v_c=0$）", xy=(0, f0), xytext=(0.22, 5.6), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([1, 1], [0, 15], ls=":", color=GREY, lw=1.0)
    ax1.plot([0, 1], [15, 15], ls=":", color=GREY, lw=1.0)
    ax1.plot([1], [15], "o", color=PRIMARY, ms=5)
    ax1.annotate("$v_c=1$ V 时升到 15 MHz", xy=(1, 15), xytext=(-0.15, 18.4), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("", xy=(1.6, 15.0), xytext=(1.0, 12.0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(1.62, 12.0, "斜率\n$K_{VCO}$", fontsize=8.3, color=ORANGE)
    ax1.set_xlim(-2.0, 2.0)
    ax1.set_ylim(0, 21)
    ax1.set_xlabel("控制电压 $v_c$ (V)")
    ax1.set_ylabel("输出频率 $f_{out}$ (MHz)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax1.set_title("(a) VCO 控制特性：频率随电压线性升降", fontsize=10)

    t = np.linspace(0, 2.0, 1200)
    f = np.where(t < 1.0, 3.0, 4.5)
    phase = 2 * np.pi * np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(t))])
    ax2.plot(t, np.sin(phase), color=PRIMARY, lw=1.3)
    ax2.axvline(1.0, color=ORANGE, ls="--", lw=1.0)
    ax2.annotate("$v_c$ 阶跃升高：波形变密", xy=(1.0, 0.9), xytext=(0.1, 1.2), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 2.0)
    ax2.set_ylim(-1.35, 1.45)
    ax2.set_xlabel("时间（归一化）")
    ax2.set_ylabel("输出波形")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 控制电压一跳，输出频率立刻跟上", fontsize=10)
    return save(fig, "2.11", "vco-characteristic", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _rc_oscillator(output_dir),
        _oscillation_condition(output_dir),
        _oscillator_blocks(output_dir),
        _wien_network(output_dir),
        _amplitude_stabilize(output_dir),
        _lc_resonance(output_dir),
        _three_point(output_dir),
        _crystal(output_dir),
        _bjt_multivibrator(output_dir),
        _relaxation(output_dir),
        _triangle_generator(output_dir),
        _function_gen(output_dir),
        _555_monostable(output_dir),
        _555_astable(output_dir),
        _pll_lock(output_dir),
        _vco_characteristic(output_dir),
    ]
