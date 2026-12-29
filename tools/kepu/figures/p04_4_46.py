"""4.46 PA 与频综：导通角—效率曲线与小数 N 频率综合器框图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from matplotlib.patches import Arc, FancyBboxPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, arrow, circuit, heatmap, panel_grid, point, save, timing

CHAPTERS = ["4.46"]

SYNTH_DOT = r"""
digraph synth {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.15,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  ref [label="参考\nf_ref"];
  pfd [label="鉴频鉴相器\nPFD"];
  cp  [label="电荷泵\nCP"];
  lf  [label="环路滤波器\nLF"];
  vco [label="VCO"];
  out [label="本振输出\nf_out=(N+F)·f_ref", fillcolor="#E8F5EE", color="#009E73"];
  mmd [label="多模分频器\n÷N / ÷(N+1)"];
  sdm [label="ΣΔ 调制器\n小数 F", fillcolor="#FFF4E0", color="#D55E00"];

  ref -> pfd -> cp -> lf -> vco -> out;
  vco -> mmd [label="反馈"];
  mmd -> pfd;
  sdm -> mmd [label="0/1 控制", style=dashed];
}
"""


def _pa_classes(output_dir: Path | None) -> Path:
    """导通角与理论漏极效率：A/B/C 类的折中。"""
    plt = setup_matplotlib()

    half = np.linspace(1e-4, np.pi, 1200)
    eta = 0.25 * (2 * half - np.sin(2 * half)) / (
        np.sin(half) - half * np.cos(half)
    )
    conduction = np.degrees(2 * half)

    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.plot(conduction, eta * 100, color=PRIMARY, linewidth=2.0)

    marks = [
        (360, "A 类 50%", (272, 64)),
        (180, "B 类 78.5%", (128, 66)),
        (90, "C 类：更高但失真", (10, 84)),
    ]
    for angle, text, text_xy in marks:
        value = np.interp(angle, conduction, eta * 100)
        ax.plot([angle], [value], "o", color=SECONDARY, markersize=6)
        ax.annotate(
            text,
            xy=(angle, value),
            xytext=text_xy,
            fontsize=9.5,
            color="#333333",
            arrowprops={"arrowstyle": "-", "color": OKABE_ITO["grey"], "lw": 0.9},
        )

    ax.axvspan(180, 360, color=OKABE_ITO["yellow"], alpha=0.22)
    ax.text(232, 45, "线性区（AB / B / A）", fontsize=9.5, color="#555555")

    ax.set_xlim(0, 370)
    ax.set_ylim(40, 102)
    ax.set_xlabel("导通角 $\\theta$ (°)")
    ax.set_ylabel("理论最大漏极效率 (%)")
    ax.set_title("PA 用导通角换效率：越窄越省电，也越失真")
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    return save_svg(fig, "4.46", "pa-conduction-efficiency", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.46）：PA 与频综配图
# ---------------------------------------------------------------------------


def _box(ax, xy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9.0, color="#111111"):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.10",
                                facecolor=fc, edgecolor=ec, lw=1.3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=color)


def _arrow(ax, p0, p1, color="#333333", lw=1.4, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                                shrinkA=1, shrinkB=1))


def _pa_metrics(output_dir: Path | None) -> Path:
    """1.1 PA 指标：Pout-Pin 压缩曲线（P1dB = Psat - 3 dB）与 ACLR 频谱示意。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    G, psat = 25.0, 30.0
    pin = np.linspace(-15, 12, 500)
    lin = pin + G
    d = psat - lin
    pout = psat - 0.5 * (d + np.sqrt(d**2 + 12.0))
    ax1.plot(pin, lin, "--", color=GREY, lw=1.3, label="小信号线性外推")
    ax1.plot(pin, pout, color=PRIMARY, lw=2.0, label="实际 $P_{out}$")
    ax1.axhline(psat, color=SECONDARY, ls=":", lw=1.1)
    ax1.text(-14.5, psat + 0.8, "$P_{sat}$ = +30 dBm", color=SECONDARY, fontsize=8.5)
    p1db_in, p1db_out = 3.0, 27.0
    ax1.plot([p1db_in], [p1db_out], "o", color=GREEN, ms=6)
    ax1.plot([p1db_in], [p1db_in + G], "o", color=GREY, ms=5)
    ax1.annotate("", xy=(p1db_in, p1db_out), xytext=(p1db_in, p1db_in + G),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.0))
    ax1.annotate("$P_{1dB}$ = +27 dBm\n实际比线性外推低 1 dB\n（$P_{sat}$ 低 3 dB）",
                 xy=(p1db_in, p1db_out), xytext=(-12.8, 13.5),
                 fontsize=8.0, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.text(-13.5, 24.0, "线性增益 25 dB", fontsize=8, color="#555555")
    ax1.set_xlim(-15, 12)
    ax1.set_ylim(0, 36)
    ax1.set_xlabel("输入功率 $P_{in}$ (dBm)")
    ax1.set_ylabel("输出功率 $P_{out}$ (dBm)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title("压缩曲线：$P_{1dB}$ 是线性上限，$P_{sat}$ 是功率天花板", fontsize=9.5)

    ax2.fill_between([-2, 2], [0, 0], [-0.1, -0.1], color=PRIMARY, alpha=0.35)
    ax2.plot([-2, -2, 2, 2], [-60, 0, 0, -60], color=PRIMARY, lw=1.6)
    for x0, x1 in ((-7, -3), (3, 7)):
        ax2.plot([x0, x0, x1, x1], [-60, -45, -45, -60], color=ORANGE, lw=1.6)
        ax2.fill_between([x0, x1], [-45, -45], [-60, -60], color=ORANGE, alpha=0.25)
    ax2.text(0, 3, "主信道\n0 dBc", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.text(5, -41, "邻道\n-45 dBc", ha="center", fontsize=8.0, color="#B05A00")
    ax2.annotate("", xy=(8.4, 0), xytext=(8.4, -45),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax2.text(8.7, -22, "ACLR\n> 45 dB", fontsize=8.0, color=SECONDARY)
    ax2.text(0, -67, "WCDMA 要求 < -45 dBc；PA 非线性会把主信道能量泄漏到邻道",
             ha="center", fontsize=7.6, color="#555555")
    ax2.set_xlim(-11, 13)
    ax2.set_ylim(-74, 9)
    ax2.set_xlabel("频率偏移 (MHz)")
    ax2.set_ylabel("相对功率 (dBc)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("邻道泄漏比 ACLR：邻道功率比主信道低 45 dB 以上", fontsize=9.5)
    return save(fig, "4.46", "pa-metrics", output_dir)


def _pa_current_waveforms(output_dir: Path | None) -> Path:
    """1.2 A/AB/B/C 漏极电流波形与调谐后的输出正弦：导通角 360/270/180/90 度。"""
    classes = [
        ("A 类", 360.0, "50%", "线性优"),
        ("AB 类", 270.0, "50%~78.5%", "线性良"),
        ("B 类", 180.0, "78.5%", "交越失真"),
        ("C 类", 90.0, ">78.5%", "强非线性"),
    ]
    fig, axes = panel_grid(4, ncols=2, width=3.5, height=2.75)
    phi = np.linspace(-np.pi, np.pi, 1200)
    deg = np.degrees(phi)
    for ax, (name, theta, eta, lin) in zip(axes, classes):
        half = np.deg2rad(theta / 2.0)
        cur = np.where(np.abs(phi) <= half,
                       (np.cos(phi) - np.cos(half)) / (1 - np.cos(half)), 0.0)
        ax.fill_between(deg, 0, cur, color=PRIMARY, alpha=0.22, lw=0)
        ax.plot(deg, cur, color=PRIMARY, lw=1.8, label="漏极电流 $i_D$")
        ax.plot(deg, 0.78 * np.cos(phi), color=SECONDARY, lw=1.4, ls="--", label="输出正弦")
        for s in (-theta / 2, theta / 2):
            ax.axvline(s, color=GREY, ls=":", lw=0.9)
        ax.axhline(0, color="#333333", lw=0.7)
        ax.set_xlim(-180, 180)
        ax.set_ylim(-0.08, 1.32)
        ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_xlabel("相位（度）")
        if ax in (axes[0], axes[2]):
            ax.set_ylabel("归一化幅度")
        ax.grid(True, ls="--")
        ax.set_title("%s：$\\theta$=%d$^\\circ$，效率上限 %s" % (name, int(theta), eta), fontsize=9.5)
        ax.text(-172, 1.15, "导通角内：%s" % lin, fontsize=8, color="#444444")
    axes[0].legend(frameon=False, fontsize=7.6, loc="upper right")
    fig.tight_layout()
    return save(fig, "4.46", "pa-current-waveforms", output_dir)


def _pa_load_line(output_dir: Path | None) -> Path:
    """1.3 负载线：Id-Vds 输出特性上的交流负载线与 A/B 工作点（示意值 3.3 V/0.3 V/1 A）。"""
    vdd, vknee, imax = 3.3, 0.3, 1.0
    vds = np.linspace(0, 2 * vdd - vknee + 0.4, 600)
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    for frac in (0.25, 0.5, 0.75, 1.0):
        vk = 0.10
        ids = frac * imax * (vds / vk) / np.sqrt(1 + (vds / vk) ** 2)
        ax.plot(vds, ids, color=SKY, lw=1.3)
    ax.text(4.9, 0.92, "$V_{GS}$ 增大", fontsize=8.5, color=SKY)
    ax.plot([vknee, 2 * vdd - vknee], [imax, 0], color=SECONDARY, lw=2.2,
            label="交流负载线，斜率 $-1/R_{opt}$")
    ax.plot([vdd], [imax / 2], "o", color=GREEN, ms=7)
    ax.annotate("A 类 Q 点\n（整周期导通）", xy=(vdd, imax / 2), xytext=(3.55, 0.80),
                fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.plot([vdd], [0], "s", color=ORANGE, ms=6)
    ax.annotate("B 类 Q 点（截止边界，半周期导通）", xy=(vdd, 0), xytext=(2.55, 0.10),
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    for x, txt, ha in ((vknee, "$V_{knee}$=0.3 V", "left"),
                       (vdd, "$V_{DD}$=3.3 V", "center"),
                       (2 * vdd - vknee, "$2V_{DD}-V_{knee}$=6.3 V", "right")):
        ax.axvline(x, color=GREY, ls=":", lw=0.9)
        ax.text(x, 1.24, txt, ha=ha, fontsize=7.8, color="#555555")
    ax.axhline(imax, color=GREY, ls=":", lw=0.9)
    ax.text(0.05, imax + 0.03, "$I_{max}$=1 A", fontsize=8.5, color="#555555")
    ax.axhline(imax / 2, color=GREY, ls=":", lw=0.9)
    ax.text(0.05, imax / 2 + 0.03, "$I_{max}/2$=0.5 A", fontsize=8.5, color="#555555")
    ax.text(3.4, 1.43, "$R_{opt}=\\frac{V_{DD}-V_{knee}}{I_{max}/2}=6\\ \\Omega$（示意值）",
            ha="center", fontsize=9.5, color=PRIMARY)
    ax.set_xlim(0, 7.2)
    ax.set_ylim(-0.05, 1.58)
    ax.set_xlabel("漏源电压 $V_{DS}$ (V)")
    ax.set_ylabel("漏极电流 $I_D$ (A)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="center right")
    ax.set_title("负载线匹配：电压余量除以电流摆幅，定出最佳负载电阻", fontsize=10)
    return save(fig, "4.46", "pa-load-line", output_dir)


def _doherty_backoff(output_dir: Path | None) -> Path:
    """1.4 Doherty 回退效率：单管 B 类与 Doherty 在 6 dB 回退处的效率对比。"""
    x = np.linspace(0.01, 1.0, 800)
    backoff = -10 * np.log10(x)
    eta_single = 78.5 * np.sqrt(x)
    eta_doherty = np.where(x <= 0.25, 60.0 * np.sqrt(x / 0.25),
                           60.0 + (78.5 - 60.0) * (x - 0.25) / 0.75)
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    ax.plot(backoff, eta_single, color=GREY, lw=1.8, ls="--", label="单管 B 类（理想）")
    ax.plot(backoff, eta_doherty, color=PRIMARY, lw=2.2, label="Doherty（载波 AB + 峰值 C）")
    ax.axvspan(4, 10, color=YELLOW, alpha=0.18, lw=0)
    ax.text(7.0, 8, "高峰均比信号\n多数时间在回退区", ha="center", fontsize=8, color="#7A6A00")
    ax.axvline(6, color=SECONDARY, ls=":", lw=1.2)
    ax.plot([6], [60], "o", color=PRIMARY, ms=7)
    ax.plot([6], [78.5 * 0.5], "o", color=GREY, ms=6)
    ax.annotate("6 dB 回退：60%", xy=(6, 60), xytext=(7.4, 66), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("单管约 39%", xy=(6, 39.25), xytext=(7.4, 34), fontsize=8.5, color="#555555",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.set_xlim(12, 0)
    ax.set_ylim(0, 88)
    ax.set_xticks([12, 10, 8, 6, 4, 2, 0])
    ax.set_xlabel("输出功率回退 (dB)（0 = 饱和功率）")
    ax.set_ylabel("漏极效率 (%)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_title("Doherty：6 dB 回退处效率仍约 60%，适合高峰均比信号", fontsize=10)
    return save(fig, "4.46", "doherty-backoff-efficiency", output_dir)


def _doherty_eer_block(output_dir: Path | None) -> Path:
    """1.4 Doherty 与 EER 框图并排（替换原 Doherty ASCII 示意图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.6)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10.2)
        ax.set_ylim(0, 6.0)
        ax.axis("off")

    _box(ax1, (0.9, 3.0), 1.4, 0.75, "输入", fc="#FFF4E0", ec=ORANGE, fontsize=8.5)
    _box(ax1, (2.6, 3.0), 1.2, 0.75, "功分", fontsize=8.5)
    _box(ax1, (5.0, 4.3), 2.2, 0.85, "载波 PA\nClass AB", fontsize=8.3)
    _box(ax1, (5.0, 1.7), 2.2, 0.85, "峰值 PA\nClass C", fc="#FFF4E0", ec=ORANGE, fontsize=8.3)
    _box(ax1, (7.2, 4.3), 1.5, 0.85, "$1/4\\lambda$\n阻抗变换", fc="#F4F4F4", ec=GREY, fontsize=8.0)
    _box(ax1, (8.75, 3.0), 1.5, 0.95, "合成\n输出", fc="#E8F5EE", ec=GREEN, fontsize=8.3)
    _arrow(ax1, (1.6, 3.0), (2.0, 3.0))
    _arrow(ax1, (3.2, 3.15), (3.9, 4.05))
    _arrow(ax1, (3.2, 2.85), (3.9, 1.95))
    _arrow(ax1, (6.1, 4.3), (6.45, 4.3))
    _arrow(ax1, (7.95, 4.3), (8.25, 3.5))
    _arrow(ax1, (6.1, 1.7), (8.2, 2.65))
    ax1.text(5.0, 0.55, "6 dB 回退：载波先饱和、峰值关断；\n峰值开启后两路同相叠加，回退仍高效",
             ha="center", fontsize=7.8, color="#444444")
    ax1.set_title("Doherty：主辅两路 PA 并联合成", fontsize=9.5)

    _box(ax2, (0.8, 3.0), 1.3, 0.75, "RF 输入", fc="#FFF4E0", ec=ORANGE, fontsize=8.3)
    _box(ax2, (3.1, 4.3), 1.9, 0.85, "限幅器\n（恒包络相位）", fontsize=8.0)
    _box(ax2, (3.1, 1.7), 1.9, 0.85, "包络检波\n（幅度信息）", fontsize=8.0)
    _box(ax2, (5.9, 4.3), 2.0, 0.85, "开关型 PA\nClass E", fc="#EAF2F8", ec=PRIMARY, fontsize=8.2)
    _box(ax2, (5.9, 1.7), 2.0, 0.85, "包络放大\n（电源调制）", fc="#FFF4E0", ec=ORANGE, fontsize=8.0)
    _box(ax2, (8.6, 4.3), 1.6, 0.8, "输出 RF", fc="#E8F5EE", ec=GREEN, fontsize=8.3)
    ax2.plot([1.45, 1.75], [3.0, 3.0], color="#333333", lw=1.4)
    _arrow(ax2, (1.75, 3.0), (2.15, 4.0))
    _arrow(ax2, (1.75, 3.0), (2.15, 2.0))
    _arrow(ax2, (4.05, 4.3), (4.9, 4.3))
    _arrow(ax2, (4.05, 1.7), (4.9, 1.7))
    _arrow(ax2, (5.9, 2.15), (5.9, 3.85), color=ORANGE)
    ax2.text(6.05, 3.0, "调制 $V_{DD}$", fontsize=7.8, color="#B05A00")
    _arrow(ax2, (6.9, 4.3), (7.8, 4.3))
    ax2.text(5.0, 0.55, "包络带宽需为 RF 带宽的 3~5 倍；\nPA 始终开关工作，线性由电源调制决定",
             ha="center", fontsize=7.8, color="#444444")
    ax2.set_title("EER：相位走开关 PA，包络调电源", fontsize=9.5)
    return save(fig, "4.46", "doherty-eer-block", output_dir)


def _coil_v(ax, x, yc, length, n=4, side=1, color=PRIMARY, lw=1.5):
    dy = length / n
    for k in range(n):
        cy = yc - length / 2 + (k + 0.5) * dy
        ax.add_patch(Arc((x, cy), 0.30, dy,
                         theta1=-90 if side > 0 else 90,
                         theta2=90 if side > 0 else 270, color=color, lw=lw))


def _coil_h(ax, x0, x1, y, n=4, side=1, color=PRIMARY, lw=1.5):
    dx = (x1 - x0) / n
    for k in range(n):
        cx = x0 + (k + 0.5) * dx
        ax.add_patch(Arc((cx, y), dx, 0.50,
                         theta1=0 if side > 0 else 180,
                         theta2=180 if side > 0 else 360, color=color, lw=lw))


def _pa_combining_stacked(output_dir: Path | None) -> Path:
    """1.5 CMOS PA：3 路变压器合成与 3 管堆叠 cascode 承受高压。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8)

    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0.6, 5.4)
    ax1.axis("off")
    ys = [4.1, 3.0, 1.9]
    for i, yc in enumerate(ys):
        _box(ax1, (1.1, yc), 1.6, 0.62, "PA 单元 %d\n1.2 V 摆幅" % (i + 1),
             fc="#EAF2F8", ec=PRIMARY, fontsize=7.8)
        _arrow(ax1, (1.9, yc), (2.42, yc), color=PRIMARY)
        ax1.plot([2.42, 2.55], [yc, yc], color=PRIMARY, lw=1.3)
        _coil_v(ax1, 2.55, yc, 0.62, n=3, side=1, color=PRIMARY, lw=1.5)
    ax1.plot([3.0, 3.0], [1.35, 4.65], color=GREY, lw=1.8)
    ax1.plot([3.18, 3.18], [1.35, 4.65], color=GREY, lw=1.8)
    ax1.text(3.09, 4.80, "磁芯", ha="center", fontsize=7.5, color="#666666")
    _coil_v(ax1, 3.55, 3.0, 2.4, n=5, side=-1, color=ORANGE, lw=1.8)
    ax1.plot([3.55, 3.55, 4.65], [4.2, 4.55, 4.55], color=ORANGE, lw=1.4)
    ax1.plot([3.55, 3.55, 4.65], [1.8, 1.45, 1.45], color=ORANGE, lw=1.4)
    ax1.add_patch(Rectangle((4.4, 2.4), 0.5, 1.2, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.3))
    ax1.text(4.65, 3.0, "50\n$\\Omega$", ha="center", va="center", fontsize=8)
    ax1.plot([4.65, 4.65], [4.55, 3.6], color=GREEN, lw=1.4)
    ax1.plot([4.65, 4.65], [2.4, 1.45], color=GREEN, lw=1.4)
    _arrow(ax1, (4.9, 3.0), (5.55, 3.0), color=GREEN)
    ax1.text(5.25, 3.3, "输出", ha="center", fontsize=7.8, color=GREEN)
    ax1.text(5.25, 2.55, "总功率\n约 3 倍", ha="center", fontsize=7.6, color="#333333")
    ax1.text(3.1, 0.82, "3 路磁通在次级相加：功率相加，单管电压摆幅不叠加",
             ha="center", fontsize=7.8, color="#444444")
    ax1.set_title("分布式有源变压器：3 路 PA 功率合成", fontsize=9.5)

    def stack(d):
        d += elm.Line().at((1.0, 7.6)).to((4.4, 7.6))
        d += elm.Label().at((2.7, 7.9)).label("VDD = 3.6 V", fontsize=8.8)
        d += elm.Inductor().at((2.7, 7.6)).down().to((2.7, 6.7)).label("$L_{load}$", loc="bottom")
        d += elm.Dot().at((2.7, 6.7))
        d += elm.Line().at((2.7, 6.7)).right().to((4.4, 6.7))
        d += elm.Dot(open=True).at((4.4, 6.7))
        d += elm.Label().at((4.62, 7.0)).label("RF 输出", fontsize=8.2)
        m3 = d.add(elm.NFet().at((2.7, 5.8)).reverse())
        m2 = d.add(elm.NFet().at((2.7, 4.3)).reverse())
        m1 = d.add(elm.NFet().at((2.7, 2.8)).reverse())
        d += elm.Line().at((2.7, 5.8)).up().to((2.7, 6.7))
        d += elm.Line().at((2.7, 1.3)).down().to((2.7, 0.9))
        d += elm.Ground().at((2.7, 0.9))
        g1 = m1.absanchors["gate"]
        d += elm.Line().at(g1).left().to((0.45, g1[1]))
        d += elm.Dot(open=True).at((0.45, g1[1]))
        d += elm.Label().at((0.05, g1[1] + 0.28)).label("RF 输入", fontsize=8.2)
        for m, vb, cname in ((m2, "1.8 V", "$C_{b2}$"), (m3, "3.0 V", "$C_{b3}$")):
            g = m.absanchors["gate"]
            d += elm.Line().at(g).left().to((0.75, g[1]))
            d += elm.Dot().at((0.75, g[1]))
            d += elm.Capacitor().at((0.75, g[1])).down().to((0.75, g[1] - 0.65))
            d += elm.Label().at((1.02, g[1] - 0.33)).label(cname, fontsize=7.6)
            d += elm.Ground().at((0.75, g[1] - 0.65))
            d += elm.Line().at((0.75, g[1])).left().to((0.2, g[1]))
            d += elm.Label().at((0.05, g[1] + 0.18)).label("Vb=" + vb, fontsize=7.2)

    circuit(ax2, stack, fontsize=8.2)
    ax2.set_xlim(-0.5, 5.1)
    ax2.set_ylim(0.6, 8.4)
    ax2.text(4.0, 2.8, "3 管堆叠\n总摆幅 3.6 V\n每管约 1.2 V",
             ha="center", fontsize=8.2, color="#333333")
    ax2.set_title("堆叠 cascode：3 只 1.2 V 管子串起来承受 3.6 V", fontsize=9.5)
    return save(fig, "4.46", "pa-combining-stacked", output_dir)


def _cmos_pa_example(output_dir: Path | None) -> Path:
    """1.6 2.4 GHz CMOS PA 设计实例：架构链与仿真结果对规格。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.25, 1.15])
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    blocks = [
        (5.9, "输入：2.4 GHz RF", "#FFF4E0", ORANGE),
        (4.7, "驱动级：Class AB cascode", "#EAF2F8", PRIMARY),
        (3.5, "功放级：3 管堆叠 cascode\n（每管 1.2 V，共 3.6 V）", "#EAF2F8", PRIMARY),
        (2.3, "3 路分布式有源变压器 DAT\n（功率合成）", "#E8F5EE", GREEN),
        (1.1, "1.3:1 匹配变压器 $\\to$ 50 $\\Omega$", "#F4F4F4", GREY),
    ]
    for y, text, fc, ec in blocks:
        _box(ax1, (3.0, y), 4.6, 0.78, text, fc=fc, ec=ec, fontsize=8.4)
    for y0, y1 in zip([5.9, 4.7, 3.5, 2.3], [4.7, 3.5, 2.3, 1.1]):
        _arrow(ax1, (3.0, y0 - 0.39), (3.0, y1 + 0.39), color="#333333")
    ax1.text(3.0, 0.28, "$R_{opt}\\approx 29\\ \\Omega$：$(3.6-1.2)^2/(2\\times 0.1\\ \\mathrm{W})$",
             ha="center", fontsize=8.0, color=PRIMARY)
    ax1.set_title("2.4 GHz CMOS PA 架构：两级 + 3 路合成", fontsize=9.5)

    rows = ["$P_{out}$", "PAE", "增益", "ACLR"]
    cols = ["规格", "仿真结果", "判定"]
    texts = [
        ["+20 dBm", "$P_{sat}$=+22 dBm", "达标"],
        ["> 30%", "34%", "达标"],
        ["> 20 dB", "24 dB", "达标"],
        ["< -45 dBc", "-48 dBc（DPD）", "达标"],
    ]
    colors = ["#EAF2F8", "#FFF4E0", "#E8F5EE"]
    heatmap(ax2, [[0] * 3] * 4, rows=rows, cols=cols, texts=texts,
            cell_colors=colors * 4, fontsize=8.2)
    ax2.set_title("仿真结果对规格：四项全部达标", fontsize=9.5)
    ax2.tick_params(axis="x", labelsize=8)
    ax2.tick_params(axis="y", labelsize=8.5)
    return save(fig, "4.46", "cmos-pa-example", output_dir)


def _pa_loadline_example(output_dir: Path | None) -> Path:
    """算一遍：+30 dBm PA 的负载线、5.1 Ω 到 50 Ω 变换与效率 70%。"""
    vdd, vknee, imax = 3.6, 0.4, 1.25
    vds = np.linspace(0, 2 * vdd - vknee + 0.4, 600)
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.4, height=3.5)

    for frac in (0.25, 0.5, 0.75, 1.0):
        vk = 0.12
        ids = frac * imax * (vds / vk) / np.sqrt(1 + (vds / vk) ** 2)
        ax1.plot(vds, ids, color=SKY, lw=1.2)
    ax1.plot([vknee, 2 * vdd - vknee], [imax, 0], color=SECONDARY, lw=2.2)
    ax1.plot([vdd], [imax / 2], "o", color=GREEN, ms=6)
    ax1.annotate("$V_{knee}$=0.4 V\n$I_{max}$=1.25 A", xy=(vknee, imax), xytext=(1.05, 1.43),
                 fontsize=7.6, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax1.annotate("Q：$V_{DD}$=3.6 V\n$I_{max}/2$=0.625 A", xy=(vdd, imax / 2), xytext=(3.3, 1.34),
                 fontsize=7.6, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))
    ax1.text(0.35, 0.07, "$R_{opt}=3.2/0.625=5.1\\ \\Omega$", fontsize=8.0, color=PRIMARY)
    ax1.set_xlim(0, 7.4)
    ax1.set_ylim(0, 1.65)
    ax1.set_xlabel("$V_{DS}$ (V)")
    ax1.set_ylabel("$I_D$ (A)")
    ax1.grid(True, ls="--")
    ax1.set_title("负载线：$R_{opt}$=5.1 $\\Omega$", fontsize=9.5)

    ax2.set_xlim(0, 5.6)
    ax2.set_ylim(0.7, 5.4)
    ax2.axis("off")
    _box(ax2, (0.85, 3.2), 1.3, 0.8, "$R_{opt}$\n5.1 $\\Omega$", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    _box(ax2, (4.75, 3.2), 1.3, 0.8, "$R_L$\n50 $\\Omega$", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    ax2.plot([1.5, 1.7], [3.2, 3.2], color=PRIMARY, lw=1.4)
    _coil_h(ax2, 1.7, 2.5, 3.2, n=3, side=1, color=PRIMARY)
    ax2.plot([2.5, 2.62], [3.2, 3.2], color=PRIMARY, lw=1.4)
    ax2.plot([2.93, 3.05], [3.2, 3.2], color=GREEN, lw=1.4)
    _coil_h(ax2, 3.05, 3.85, 3.2, n=3, side=1, color=GREEN)
    ax2.plot([3.85, 4.1], [3.2, 3.2], color=GREEN, lw=1.4)
    ax2.plot([2.70, 2.70], [2.45, 3.95], color=GREY, lw=1.6)
    ax2.plot([2.85, 2.85], [2.45, 3.95], color=GREY, lw=1.6)
    ax2.text(2.78, 4.25, "匝数比 1 : 3.1", ha="center", fontsize=8.4, color="#333333")
    ax2.text(2.78, 2.05, "阻抗比 $1:3.1^2\\approx 10:1$", ha="center", fontsize=8.0, color="#333333")
    ax2.text(2.78, 1.25, "电压升 3.1 倍，电流降 3.1 倍\n把 5.1 $\\Omega$ 变换到 50 $\\Omega$",
             ha="center", fontsize=7.8, color="#555555")
    ax2.set_title("阻抗变换：约 10:1", fontsize=9.5)

    ax3.bar([0, 1], [78.5, 70.0], width=0.55, color=[GREY, PRIMARY])
    ax3.text(0, 80, "78.5%", ha="center", fontsize=8.5, color="#555555")
    ax3.text(1, 71.5, "70%", ha="center", fontsize=8.5, color=PRIMARY)
    ax3.annotate("", xy=(1.30, 70), xytext=(1.30, 78.5),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax3.text(1.36, 74.2, "-8.5\n个百分点", ha="left", fontsize=7.5, color=SECONDARY)
    ax3.set_xlim(-0.55, 2.05)
    ax3.set_ylim(0, 96)
    ax3.set_xticks([0, 1], ["理想 B 类", "本算例"])
    ax3.set_ylabel("漏极效率 (%)")
    ax3.text(0.65, 90, "$P_{out}$=1 W，$P_{DC}$=1.43 W", ha="center", fontsize=7.6, color="#333333")
    ax3.grid(True, axis="y", ls="--")
    ax3.set_title("效率：膝电压压掉 8.5 个点", fontsize=9.5)
    return save(fig, "4.46", "pa-loadline-example", output_dir)


def _synthesizer_role(output_dir: Path | None) -> Path:
    """2.1 频率综合器在收发机中的角色：给 RX/TX 混频器供 LO，并给基带供时钟。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    _box(ax, (1.0, 4.0), 1.3, 0.8, "天线", fc="#F4F4F4", ec=GREY, fontsize=8.5)
    _box(ax, (3.0, 5.5), 1.6, 0.75, "LNA\n低噪放", fontsize=8.3)
    _box(ax, (5.4, 5.5), 1.8, 0.75, "RX 混频器\n$f_{RF}-f_{LO}$", fontsize=8.0)
    _box(ax, (8.0, 5.5), 2.1, 0.75, "IF / 基带\nADC", fontsize=8.3)
    _box(ax, (3.0, 2.5), 1.6, 0.75, "PA\n功放", fontsize=8.3)
    _box(ax, (5.4, 2.5), 1.8, 0.75, "TX 混频器\n$f_{RF}+f_{LO}$", fontsize=8.0)
    _box(ax, (8.0, 2.5), 2.1, 0.75, "基带 / DAC\n调制信号", fontsize=8.3)
    _box(ax, (5.4, 0.9), 4.6, 0.95, "频率综合器（PLL + VCO + 分频器）\n$f_{LO}=N f_{ref}$ 或 $(N+F)f_{ref}$",
         fc="#FFF4E0", ec=ORANGE, fontsize=8.3)
    _arrow(ax, (1.65, 4.15), (2.2, 5.3), color=PRIMARY)
    _arrow(ax, (3.8, 5.5), (4.5, 5.5), color=PRIMARY)
    _arrow(ax, (6.3, 5.5), (6.95, 5.5), color=PRIMARY)
    _arrow(ax, (2.2, 2.7), (1.65, 3.85), color=SECONDARY)
    _arrow(ax, (8.0, 2.5), (6.3, 2.5), color=SECONDARY)
    _arrow(ax, (4.5, 2.5), (3.8, 2.5), color=SECONDARY)
    ax.plot([5.0, 5.0, 5.4], [1.38, 6.45, 6.45], color=ORANGE, lw=1.3, ls="--")
    _arrow(ax, (5.4, 6.45), (5.4, 5.9), color=ORANGE, ls="--")
    ax.text(5.12, 4.2, "LO", fontsize=8, color=ORANGE)
    _arrow(ax, (5.8, 1.38), (5.8, 2.1), color=ORANGE, ls="--")
    ax.text(5.95, 1.72, "LO", fontsize=8, color=ORANGE)
    _arrow(ax, (7.4, 1.38), (8.0, 2.1), color=ORANGE, ls="--")
    ax.text(7.68, 1.60, "同步时钟", fontsize=7.4, color=ORANGE)
    ax.text(9.95, 4.1, "频综的 5 个角色：\n1. 本振产生\n2. 信道选择（改 N）\n3. 频段切换\n4. 调制 / 解调\n5. 基带同步时钟",
            fontsize=8.0, va="center", color="#333333")
    ax.set_title("频率综合器是收发机的“心脏”：给混频器供 LO，给基带供时钟", fontsize=9.5)
    return save(fig, "4.46", "synthesizer-role", output_dir)


def _integer_n_pll(output_dir: Path | None) -> Path:
    """2.2 整数 N PLL 框图（替换原 ASCII）：锁定时 f_out/N = f_ref。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    _box(ax, (0.8, 4.3), 1.3, 0.75, "参考时钟\n$f_{ref}$", fc="#FFF4E0", ec=ORANGE, fontsize=8.2)
    _box(ax, (2.5, 4.3), 1.8, 0.8, "鉴频鉴相器\nPFD", fontsize=8.3)
    _box(ax, (4.4, 4.3), 1.4, 0.8, "电荷泵\nCP", fontsize=8.3)
    _box(ax, (6.0, 4.3), 1.6, 0.8, "环路滤波\nLF", fontsize=8.3)
    _box(ax, (7.9, 4.3), 1.5, 0.8, "VCO\n压控振荡", fontsize=8.2)
    _box(ax, (10.5, 4.3), 2.1, 0.85, "输出\n$f_{out}=N f_{ref}$", fc="#E8F5EE", ec=GREEN, fontsize=8.2)
    _box(ax, (7.9, 1.4), 1.6, 0.8, "分频器\n$\\div N$", fc="#F4F4F4", ec=GREY, fontsize=8.3)
    _arrow(ax, (1.45, 4.3), (1.6, 4.3))
    _arrow(ax, (3.4, 4.3), (3.7, 4.3))
    _arrow(ax, (5.1, 4.3), (5.2, 4.3))
    _arrow(ax, (6.8, 4.3), (7.15, 4.3))
    _arrow(ax, (8.65, 4.3), (9.45, 4.3))
    ax.plot([9.2, 9.2], [4.3, 1.4], color="#333333", lw=1.4)
    _arrow(ax, (9.2, 1.4), (8.7, 1.4))
    ax.plot([7.1, 2.5], [1.4, 1.4], color="#333333", lw=1.4)
    _arrow(ax, (2.5, 1.4), (2.5, 3.9))
    ax.text(9.35, 2.85, "反馈 $f_{out}/N$", fontsize=8.2, color="#333333", rotation=90, va="center")
    ax.text(5.0, 1.65, "锁定后：$f_{out}/N = f_{ref}$，两路输入同频同相", ha="center",
            fontsize=8.3, color=PRIMARY)
    ax.text(2.5, 5.35, "比较 $f_{ref}$ 与 $f_{out}/N$ 的相位差", ha="center", fontsize=7.8, color="#555555")
    ax.text(6.0, 5.15, "$V_{ctrl}$", ha="center", fontsize=8.0, color="#555555")
    ax.text(6.0, 0.45, "步进 = $f_{ref}$ = 信道间隔；改 N 切换信道，但分辨率受 $f_{ref}$ 限制",
            ha="center", fontsize=8.0, color="#333333")
    ax.set_title("整数 N PLL：反馈必须回到 $f_{ref}$，输出只能是 $f_{ref}$ 的整数倍", fontsize=9.5)
    return save(fig, "4.46", "integer-n-pll", output_dir)


def _fractional_sd_shaping(output_dir: Path | None) -> Path:
    """2.3.1 ΣΔ 噪声整形：阶数 L=1/2/3 的整形因子随归一化频率上升。"""
    u = np.logspace(-4, np.log10(0.5), 800)
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    for L, c, lab in ((1, SKY, "L=1：-20 dB/dec"), (2, PRIMARY, "L=2：-40 dB/dec"),
                      (3, ORANGE, "L=3：-60 dB/dec")):
        shape = (2 * np.sin(np.pi * u)) ** (2 * L)
        ax.semilogx(u, 10 * np.log10(shape), color=c, lw=1.9, label=lab)
    ax.axvline(0.01, color=GREY, ls="--", lw=1.0)
    ax.axvspan(1e-4, 0.01, color=GREEN, alpha=0.10, lw=0)
    ax.text(3.2e-4, 34, "环路带宽内：\n被环路滤波器压住", fontsize=8, color="#1B6B4E")
    ax.text(0.028, -2, "带外：量化噪声被推到高频", fontsize=8, color="#555555")
    ax.set_xlim(1e-4, 0.5)
    ax.set_ylim(-90, 45)
    ax.set_xticks([1e-4, 1e-3, 1e-2, 0.1], ["1e-4", "1e-3", "1e-2", "0.1"])
    ax.set_xlabel("归一化频率 $f/f_{ref}$（对数）")
    ax.set_ylabel("整形因子 $|2\\sin(\\pi f/f_{ref})|^{2L}$ (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("$\\Sigma\\Delta$ 噪声整形：阶数 L 越高，带内噪声压得越低", fontsize=10)
    return save(fig, "4.46", "fractional-sd-noise-shaping", output_dir)


def _vco_leeson_q_psig(output_dir: Path | None) -> Path:
    """2.4.2 Leeson：Q 值（10/20/40）与腔功率（-10/0/+10 dBm）对相位噪声的影响。"""
    f0, F, T, k, fc = 2e9, 4.0, 300.0, 1.38e-23, 10e3
    df = np.logspace(3, 8, 800)

    def leeson(q, p_sig):
        base = F * k * T / p_sig
        return 10 * np.log10(base * (1 + (f0 / (2 * q * df)) ** 2) * (1 + fc / df))

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    for q, c in ((10, GREY), (20, PRIMARY), (40, GREEN)):
        ax1.semilogx(df, leeson(q, 1e-3), color=c, lw=1.9, label="Q=%d" % q)
    ax1.plot([6e5], [-133], marker="*", color=SECONDARY, ms=9)
    ax1.annotate("GSM 示例要求\n600 kHz 处 < -133 dBc/Hz", xy=(6e5, -133), xytext=(2.4e3, -143),
                 fontsize=7.6, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax1.axvline(fc, color=GREY, ls=":", lw=0.9)
    ax1.text(fc * 1.25, -62, "$f_c$=10 kHz", fontsize=7.4, color="#555555")
    ax1.text(1.15e3, -170, "1/f$^3$ 区", fontsize=7.8, color="#555555")
    ax1.text(1.5e5, -170, "1/f$^2$ 区", fontsize=7.8, color="#555555")
    ax1.text(1.0e7, -172, "噪声底", fontsize=7.8, color="#555555")
    ax1.set_xlim(1e3, 1e8)
    ax1.set_ylim(-175, -50)
    ax1.set_xlabel("偏移频率 $f_m$ (Hz)")
    ax1.set_ylabel("相位噪声 (dBc/Hz)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax1.set_title("Q 越高，近载波 1/f$^2$ 区越低", fontsize=9.5)

    for p_dbm, c in ((-10, GREY), (0, PRIMARY), (10, GREEN)):
        ax2.semilogx(df, leeson(20, 10 ** ((p_dbm - 30) / 10)), color=c, lw=1.9,
                     label="$P_{sig}$=%+d dBm" % p_dbm)
    ax2.set_xlim(1e3, 1e8)
    ax2.set_ylim(-185, -45)
    ax2.set_xlabel("偏移频率 $f_m$ (Hz)")
    ax2.set_ylabel("相位噪声 (dBc/Hz)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax2.set_title("$P_{sig}$ 每 +10 dB，整条曲线下移 10 dB", fontsize=9.5)
    return save(fig, "4.46", "vco-leeson-q-psig", output_dir)


def _lc_vco_tuning(output_dir: Path | None) -> Path:
    """2.4.1 LC-VCO：交叉耦合对 + 开关电容阵列粗调 + 变容管细调，拼出 4.9~7.1 GHz。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=4.3, width_ratios=[1.18, 1.0])

    def lc_vco(d):
        d += elm.Dot().at((4.5, 7.0))
        d += elm.Label().at((4.5, 7.32)).label("VDD", fontsize=8.8)
        d += elm.Inductor().at((4.5, 7.0)).left().to((1.5, 7.0)).label("$L$", loc="top")
        d += elm.Inductor().at((4.5, 7.0)).right().to((7.5, 7.0)).label("$L$", loc="top")
        d += elm.Line().at((1.5, 7.0)).down().to((1.5, 2.8))
        d += elm.Line().at((7.5, 7.0)).down().to((7.5, 2.8))
        d += elm.Label().at((1.15, 5.75)).label("out+", fontsize=8.3, color=PRIMARY)
        d += elm.Label().at((7.85, 5.75)).label("out-", fontsize=8.3, color=PRIMARY)
        # 变容管支路（细调）
        d += elm.Line().at((1.5, 6.1)).right().to((2.7, 6.1))
        d += elm.Varactor().at((2.7, 6.1)).right().to((6.3, 6.1))
        d += elm.Line().at((6.3, 6.1)).right().to((7.5, 6.1))
        d += elm.Label().at((4.5, 6.38)).label("$C_{var}$ 细调（$V_{ctrl}$ 控制）", fontsize=7.8)
        # 开关电容阵列（粗调）
        d += elm.Line().at((1.5, 5.3)).right().to((2.6, 5.3))
        d += elm.Line().at((7.5, 5.3)).left().to((6.4, 5.3))
        # 固定电容
        d += elm.Line().at((1.5, 4.6)).right().to((2.9, 4.6))
        d += elm.Capacitor().at((2.9, 4.6)).right().to((6.1, 4.6)).label("$C_{fix}$", loc="bottom")
        d += elm.Line().at((6.1, 4.6)).right().to((7.5, 4.6))
        # 交叉耦合对
        m1 = d.add(elm.NFet().at((1.5, 2.0)))
        m2 = d.add(elm.NFet().at((7.5, 2.0)).reverse())
        d += elm.Label().at((1.05, 1.75)).label("M1", fontsize=7.8)
        d += elm.Label().at((7.95, 1.75)).label("M2", fontsize=7.8)
        d += elm.Line().at(m1.absanchors["drain"]).up().to((1.5, 2.8))
        d += elm.Line().at(m2.absanchors["drain"]).up().to((7.5, 2.8))
        g1 = m1.absanchors["gate"]
        g2 = m2.absanchors["gate"]
        d += elm.Line().at(g1).right().to((5.0, g1[1]))
        d += elm.Line().at((5.0, g1[1])).up().to((5.0, 4.1))
        d += elm.Line().at((5.0, 4.1)).right().to((7.5, 4.1))
        d += elm.Dot().at((7.5, 4.1))
        d += elm.Line().at(g2).left().to((4.0, g2[1]))
        d += elm.Line().at((4.0, g2[1])).up().to((4.0, 3.5))
        d += elm.Line().at((4.0, 3.5)).left().to((1.5, 3.5))
        d += elm.Dot().at((1.5, 3.5))
        # 源极与尾电流
        d += elm.Line().at(m1.absanchors["source"]).down().to((1.5, 1.0))
        d += elm.Line().at(m2.absanchors["source"]).down().to((7.5, 1.0))
        d += elm.Line().at((1.5, 1.0)).right().to((7.5, 1.0))
        d += elm.Dot().at((4.5, 1.0))
        d += elm.SourceI().at((4.5, 1.0)).down().to((4.5, 0.0))
        d += elm.Label().at((4.85, 0.5)).label("$I_{tail}$", fontsize=8.3)
        d += elm.Ground().at((4.5, 0.0))

    circuit(ax1, lc_vco, fontsize=8.0)
    ax1.set_xlim(0.5, 8.5)
    ax1.set_ylim(-0.4, 7.6)
    ax1.add_patch(FancyBboxPatch((2.6, 5.02), 3.8, 0.56,
                                 boxstyle="round,pad=0.02,rounding_size=0.08",
                                 facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(4.5, 5.30, "开关电容阵列 3 bit（粗调）\n$C_0$、$C_1$、$C_2$ + 开关",
             ha="center", va="center", fontsize=7.2, color="#7A4A00")
    ax1.set_title("交叉耦合 LC-VCO：开关电容粗调 + 变容管细调", fontsize=9.5)

    L = 1e-9
    c0, c1 = 0.20e-12, 0.10e-12
    v = np.linspace(0, 1.2, 200)
    cvar = c0 + (c1 - c0) * (v / 1.2)
    ctot_lo = 1 / ((2 * np.pi * 4.9e9) ** 2 * L)
    ctot_hi = 1 / ((2 * np.pi * 7.1e9) ** 2 * L)
    cfix = np.geomspace(ctot_lo - c0, ctot_hi - c1, 8)
    for i, cf in enumerate(cfix):
        f = 1 / (2 * np.pi * np.sqrt(L * (cf + cvar)))
        color = ORANGE if i in (0, 7) else PRIMARY
        ax2.plot(v, f / 1e9, color=color, lw=1.9 if i in (0, 7) else 1.2)
    ax2.plot([0], [4.9], "o", color=ORANGE, ms=6)
    ax2.annotate("4.9 GHz", xy=(0, 4.9), xytext=(0.22, 4.84), fontsize=7.8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax2.plot([1.2], [7.1], "o", color=ORANGE, ms=6)
    ax2.annotate("7.1 GHz", xy=(1.2, 7.1), xytext=(0.78, 6.98), fontsize=7.8, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax2.text(0.04, 7.18, "粗调：开关电容阵列 3 bit（8 档）\n细调：每档变容管扫 0~1.2 V\nTR=(7.1-4.9)/6.0=36.7%",
             fontsize=7.4, color="#333333", va="top")
    ax2.set_xlim(0, 1.2)
    ax2.set_ylim(4.7, 7.32)
    ax2.set_xlabel("变容管控制电压 $V_{ctrl}$ (V)")
    ax2.set_ylabel("振荡频率 (GHz)")
    ax2.grid(True, ls="--")
    ax2.set_title("调谐曲线：8 条粗调子带拼出 4.9~7.1 GHz", fontsize=9.5)
    return save(fig, "4.46", "lc-vco-tuning", output_dir)


def _cml_mmd_divider(output_dir: Path | None) -> Path:
    """2.5 CML ÷2 分频器与 2/3 多模分频单元级联（替换原 ASCII）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.0)

    ax1.set_xlim(0, 9.2)
    ax1.set_ylim(0, 6.0)
    ax1.axis("off")
    _box(ax1, (1.2, 4.4), 1.6, 0.8, "LO 输入\n60 GHz", fc="#FFF4E0", ec=ORANGE, fontsize=8.2)
    _box(ax1, (3.5, 4.4), 1.8, 0.85, "CML 锁存器 1\n（主）", fontsize=8.3)
    _box(ax1, (6.0, 4.4), 1.8, 0.85, "CML 锁存器 2\n（从）", fontsize=8.3)
    _box(ax1, (8.0, 4.4), 1.5, 0.8, "$\\div 2$ 输出\n30 GHz", fc="#E8F5EE", ec=GREEN, fontsize=8.2)
    _arrow(ax1, (2.0, 4.4), (2.6, 4.4))
    _arrow(ax1, (4.4, 4.4), (5.1, 4.4))
    _arrow(ax1, (6.9, 4.4), (7.25, 4.4))
    ax1.plot([7.5, 7.5, 2.3], [4.0, 2.85, 2.85], color=PRIMARY, lw=1.4)
    _arrow(ax1, (2.3, 2.85), (2.3, 3.95))
    ax1.text(4.8, 2.55, "输出反相回送到主锁存器（每拍翻转一次）", ha="center",
             fontsize=7.8, color=PRIMARY)
    t = np.linspace(1.0, 8.2, 1400)
    clk = 0.42 * np.sign(np.sin(2 * np.pi * (t - 1.0) / 1.0))
    q = 0.42 * np.sign(np.sin(2 * np.pi * (t - 1.0) / 2.0 + 1e-6))
    ax1.plot(t, 1.75 + clk, color=GREY, lw=1.3)
    ax1.text(0.9, 1.75, "CLK", ha="right", fontsize=8, color="#555555")
    ax1.plot(t, 0.75 + q, color=GREEN, lw=1.5)
    ax1.text(0.9, 0.75, "Q", ha="right", fontsize=8, color=GREEN)
    ax1.text(8.2, 2.28, "CLK 60 GHz", ha="right", fontsize=7.4, color="#555555")
    ax1.text(8.2, 1.28, "Q 30 GHz（频率减半）", ha="right", fontsize=7.4, color=GREEN)
    ax1.set_title("CML $\\div 2$：两级锁存器交替锁存，输出频率减半", fontsize=9.5)

    ax2.set_xlim(0, 9.4)
    ax2.set_ylim(0, 6.0)
    ax2.axis("off")
    _box(ax2, (0.65, 4.3), 1.15, 0.75, "输入\n$f_{in}$", fc="#FFF4E0", ec=ORANGE, fontsize=8.0)
    xs = [2.2, 3.8, 5.4, 7.0]
    for i, x in enumerate(xs):
        _box(ax2, (x, 4.3), 1.35, 0.85, "2/3 单元\n$p_%d$" % i, fontsize=8.0)
    _box(ax2, (8.65, 4.3), 1.25, 0.75, "输出\n$f_{out}$", fc="#E8F5EE", ec=GREEN, fontsize=8.0)
    _arrow(ax2, (1.23, 4.3), (1.52, 4.3))
    for x0, x1 in zip(xs[:-1], xs[1:]):
        _arrow(ax2, (x0 + 0.68, 4.3), (x1 - 0.68, 4.3))
    _arrow(ax2, (xs[-1] + 0.68, 4.3), (8.02, 4.3))
    bits = [0, 1, 1, 0]
    for i, x in enumerate(xs):
        ax2.plot([x, x], [2.0, 3.85], color=ORANGE, ls="--", lw=1.0)
        ax2.add_patch(Rectangle((x - 0.35, 1.35), 0.7, 0.65,
                                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax2.text(x, 1.68, str(bits[i]), ha="center", va="center", fontsize=11, color=PRIMARY)
        ax2.text(x, 2.12, "$p_%d$" % i, ha="center", fontsize=8.2, color="#333333")
        ax2.text(x, 1.10, "权重 $2^%d$=%d" % (i, 2 ** i), ha="center", fontsize=7.2, color="#555555")
    ax2.text(4.6, 0.45, "$n$=4：$N=2^4+p_0\\cdot1+p_1\\cdot2+p_2\\cdot4+p_3\\cdot8$；"
             "示例 $p_2=p_1=1$，$N=16+4+2=22$", ha="center", fontsize=7.6, color="#333333")
    ax2.set_title("多模分频器：n 级 2/3 单元级联，控制位给二进制权重", fontsize=9.5)
    return save(fig, "4.46", "cml-mmd-divider", output_dir)


def _phase_noise_budget(output_dir: Path | None) -> Path:
    """2.6 相位噪声预算示例：5 GHz WLAN LO 四个频偏目标。"""
    offsets = np.array([10e3, 100e3, 1e6, 10e6])
    targets = np.array([-70, -90, -115, -135])
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    ax.semilogx(offsets, targets, "-o", color=PRIMARY, lw=1.8, ms=7)
    for x, y in zip(offsets, targets):
        ax.annotate("%d dBc/Hz" % y, xy=(x, y), xytext=(0, 10), textcoords="offset points",
                    ha="center", fontsize=8.2, color=PRIMARY)
    ax.set_xlim(5e3, 2e7)
    ax.set_ylim(-145, -60)
    ax.set_xlabel("偏移频率 (Hz)")
    ax.set_ylabel("相位噪声目标 (dBc/Hz)")
    ax.grid(True, which="both", ls="--")
    ax.set_xticks([1e4, 1e5, 1e6, 1e7], ["10 kHz", "100 kHz", "1 MHz", "10 MHz"])
    ax.text(6e3, -136, "近载波最难做：靠 VCO 高 Q 与高 $P_{sig}$", fontsize=8, color="#555555")
    ax.text(1.1e6, -80, "越远越容易：环路带宽外按 $f_m^{-2}$ 下降", fontsize=8, color="#555555")
    ax.set_title("5 GHz WLAN LO 相位噪声预算：每远 10 倍频偏，目标再降 20~25 dB", fontsize=10)
    return save(fig, "4.46", "phase-noise-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _pa_classes(output_dir),
        save_dot(SYNTH_DOT, "4.46", "fractional-n-synthesizer", output_dir),
        _pa_metrics(output_dir),
        _pa_current_waveforms(output_dir),
        _pa_load_line(output_dir),
        _doherty_backoff(output_dir),
        _doherty_eer_block(output_dir),
        _pa_combining_stacked(output_dir),
        _cmos_pa_example(output_dir),
        _pa_loadline_example(output_dir),
        _synthesizer_role(output_dir),
        _integer_n_pll(output_dir),
        _fractional_sd_shaping(output_dir),
        _vco_leeson_q_psig(output_dir),
        _lc_vco_tuning(output_dir),
        _cml_mmd_divider(output_dir),
        _phase_noise_budget(output_dir),
    ]
