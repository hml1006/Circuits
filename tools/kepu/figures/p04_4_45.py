"""4.45 LNA 与混频器：源极电感负反馈 cascode LNA 的拓扑与匹配关系。"""

from pathlib import Path

import numpy as np

from common import PRIMARY, SECONDARY, save_dot
from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, heatmap, panel_grid, point, save, timing

CHAPTERS = ["4.45"]

LNA_DOT = r"""
digraph lna {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  input [label="RF 输入\nRs = 50 Ω", fillcolor="#FFF4E0", color="#D55E00"];
  lg    [label="串联电感 Lg\n抵消 Cgs 的容抗"];
  m1    [label="共源管 M1\ngm 把电压变成电流"];
  ls    [label="源极电感 Ls\nZin ≈ ωT·Ls"];
  gnd   [label="地", shape=ellipse, fillcolor="#F2F2F2", color="#777777"];
  m2    [label="共栅管 M2\n屏蔽 Miller、提高隔离"];
  load  [label="Lload ∥ C\n谐振负载"];
  vdd   [label="VDD", shape=ellipse, fillcolor="#F2F2F2", color="#777777"];
  out   [label="输出 Vout", fillcolor="#E8F5EE", color="#009E73"];
  vb    [label="偏置 Vbias", fillcolor="#F2F2F2", color="#777777"];

  input -> lg -> m1 [label="栅极"];
  m1 -> ls [label="源极"];
  ls -> gnd;
  m1 -> m2 [label="漏极 → 源极"];
  m2 -> load [label="漏极"];
  load -> vdd;
  m2 -> out [label="漏极"];
  vb -> m2 [label="栅极", style=dashed];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.45）：LNA 与混频器配图
# ---------------------------------------------------------------------------


def _lna_friis_budget(output_dir: Path | None) -> Path:
    """Friis 级联噪声贡献：LNA NF=2 dB、混频器 NF=10 dB、VGA NF=12 dB，对比 G1=10/15/20 dB。"""
    import math

    F1, F2, F3, G2 = 10 ** 0.2, 10 ** 1.0, 10 ** 1.2, 10 ** 1.5
    g1_list = [10, 15, 20]
    labels = ["$G_1$=10 dB", "$G_1$=15 dB\n（正文例）", "$G_1$=20 dB"]
    base = [1.0, 1.0, 1.0]
    lna = [F1 - 1] * 3
    mix = [(F2 - 1) / 10 ** (g / 10) for g in g1_list]
    vga = [(F3 - 1) / (10 ** (g / 10) * G2) for g in g1_list]

    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    x = np.arange(3)
    w = 0.52
    ax.bar(x, base, w, color="#DDDDDD", label="理想基底（$F=1$）")
    ax.bar(x, lna, w, bottom=base, color=PRIMARY, label="LNA 自身 $F_1$")
    ax.bar(x, mix, w, bottom=np.array(base) + np.array(lna), color=ORANGE,
           label="混频器折算 $(F_2-1)/G_1$")
    ax.bar(x, vga, w, bottom=np.array(base) + np.array(lna) + np.array(mix), color=GREEN,
           label="VGA 折算 $(F_3-1)/(G_1G_2)$")
    for i in range(3):
        total = 1 + (F1 - 1) + mix[i] + vga[i]
        ax.text(i, total + 0.08, "$F$=%.2f\nNF=%.2f dB" % (total, 10 * math.log10(total)),
                ha="center", fontsize=8.5, color="#333333")
        ax.text(i, 1 + (F1 - 1) / 2, "%.2f" % (F1 - 1), ha="center", va="center", fontsize=8, color="white")
        ax.text(i, 1 + (F1 - 1) + mix[i] / 2 + 0.02, "%.2f" % mix[i], ha="center", va="center",
                fontsize=8, color="#333333")
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 3.4)
    ax.set_ylabel("对总噪声系数 $F$ 的贡献（线性值）")
    ax.grid(True, axis="y", ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_title("Friis：第一级增益每 +10 dB，后级噪声贡献缩 10 倍", fontsize=10)
    return save(fig, "4.45", "lna-friis-budget", output_dir)


def _lna_noise_match_smith(output_dir: Path | None) -> Path:
    """Smith 圆图：功率匹配点（50 Ω 圆心）与噪声匹配点 Y_opt 分离，距离决定噪声恶化。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=4.6)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.4)
    ax.axhline(0, color=GREY, lw=0.8)
    for r in (0.3, 1.0, 3.0):
        c, rad = r / (1 + r), 1 / (1 + r)
        ax.plot(c + rad * np.cos(th), rad * np.sin(th), color=GREY, lw=0.8, ls="--")
    for xr in (0.5, 1.0, -0.5, -1.0):
        rad = 1 / abs(xr)
        ang = np.linspace(0, 2 * np.pi, 800)
        xs, ys = 1 + rad * np.cos(ang), 1 / xr + rad * np.sin(ang)
        mask = xs ** 2 + ys ** 2 <= 1.001
        ax.plot(xs[mask], ys[mask], color=GREY, lw=0.7)
    # 噪声匹配点 z_opt = 0.65 - j0.35（归一化到 50 Ω）
    z_opt = complex(0.65, -0.35)
    g_opt = (z_opt - 1) / (z_opt + 1)
    c, rad = 0.65 / 1.65, 1 / 1.65
    ax.plot(c + rad * np.cos(th), rad * np.sin(th), color=ORANGE, lw=1.8)
    rad2 = 1 / 0.35
    ang = np.linspace(0, 2 * np.pi, 1200)
    xs, ys = 1 + rad2 * np.cos(ang), -1 / 0.35 + rad2 * np.sin(ang)
    mask = xs ** 2 + ys ** 2 <= 1.001
    ax.plot(xs[mask], ys[mask], color=ORANGE, lw=1.8, ls="--")
    ax.plot([0], [0], "o", color=PRIMARY, ms=8)
    ax.plot([g_opt.real], [g_opt.imag], "o", color=ORANGE, ms=8)
    arrow(ax, (0, 0), (g_opt.real, g_opt.imag), color=SECONDARY, lw=1.8, style="<|-|>")
    ax.annotate("功率匹配点 $Y_s=Y_{in}^*$\n（50 Ω，圆心）", xy=(0, 0), xytext=(-1.05, 0.86),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("噪声匹配点 $Y_{opt}$\n（$F=F_{min}$）", xy=(g_opt.real, g_opt.imag), xytext=(-0.35, -0.88),
                fontsize=8.5, color="#B05A00", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(0.16, 0.10, "失配距离", fontsize=8, color=SECONDARY)
    ax.text(0.0, -1.28, "$F=F_{min}+\\frac{R_n}{G_s}\\left|Y_s-Y_{opt}\\right|^2$：两点离得越远，噪声系数越高",
            ha="center", fontsize=9, color="#333333")
    ax.text(0.0, -1.48, "源极电感 $L_s$ 的作用就是把 $Y_{in}^*$ 往 $Y_{opt}$ 拉近", ha="center",
            fontsize=8.5, color=GREEN)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.6, 1.15)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Smith 圆图：功率匹配与噪声匹配一般不在同一点", fontsize=10)
    return save(fig, "4.45", "lna-noise-match", output_dir)


def _zin_reactance(output_dir: Path | None) -> Path:
    """源极电感负反馈输入阻抗：实部恒为 ωT·Ls=50 Ω，虚部在 f0 过零（Lg 抵消 Cgs 容抗）。"""
    f0, Cgs, gm, Rs = 5.5e9, 400e-15, 28e-3, 50.0
    w0 = 2 * np.pi * f0
    wT = gm / Cgs
    Ls = Rs / wT
    Ltot = 1 / (w0 ** 2 * Cgs)
    f = np.linspace(1e9, 15e9, 600)
    w = 2 * np.pi * f
    imag = w * Ltot - 1 / (w * Cgs)
    imag_no_lg = w * Ls - 1 / (w * Cgs)

    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    ax.plot(f / 1e9, np.full_like(f, wT * Ls), color=PRIMARY, lw=2.0,
            label="实部 $\\omega_T L_s$=50 Ω（与频率无关）")
    ax.plot(f / 1e9, imag, color=ORANGE, lw=2.0, label="虚部 $\\omega(L_g+L_s)-1/(\\omega C_{gs})$")
    ax.plot(f / 1e9, imag_no_lg, color=GREY, lw=1.4, ls="--", label="去掉 $L_g$：容抗没人抵消")
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axvline(f0 / 1e9, color=GREEN, ls=":", lw=1.2)
    ax.plot([f0 / 1e9], [0], "o", color=GREEN, ms=6)
    point(ax, f0 / 1e9, 50, "$f_0$=5.5 GHz：虚部过零，$Z_{in}$=50 Ω", dx=10, dy=26,
          color=PRIMARY, fontsize=8.5)
    ax.annotate("$L_g$ 抵消 $C_{gs}$ 容抗\n$L_g+L_s$=2.09 nH", xy=(f0 / 1e9, 0), xytext=(7.0, -215),
                fontsize=8.5, color="#B05A00", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("没有 $L_g$：$f_0$ 处仍偏容性", xy=(f0 / 1e9, -47.6), xytext=(9.3, -125),
                fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.set_xlim(1, 15)
    ax.set_ylim(-420, 260)
    ax.set_xlabel("频率 (GHz)")
    ax.set_ylabel("输入阻抗分量 ($\\Omega$)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("$Z_{in}$ 的实部靠 $\\omega_T L_s$ 撑住，虚部由 $L_g$ 在 $f_0$ 处调零", fontsize=10)
    return save(fig, "4.45", "zin-reactance", output_dir)


def _lna_design_point(output_dir: Path | None) -> Path:
    """算一遍：5.5 GHz 下 Ls=0.71 nH、Lg=1.38 nH 的来源与 f0/fT 合理性检查。"""
    f0, Cgs, gm, Rs = 5.5e9, 400e-15, 28e-3, 50.0
    w0 = 2 * np.pi * f0
    wT = gm / Cgs
    Ls = Rs / wT * 1e9
    Ltot = 1 / (w0 ** 2 * Cgs) * 1e9
    Lg = Ltot - Ls
    fT = wT / (2 * np.pi)

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    ax1.barh([0], [Ls], color=PRIMARY, height=0.5, label="源极 $L_s$")
    ax1.barh([0], [Lg], left=[Ls], color=ORANGE, height=0.5, label="栅极 $L_g$")
    ax1.text(Ls / 2, 0, "%.2f nH" % Ls, ha="center", va="center", color="white", fontsize=9)
    ax1.text(Ls + Lg / 2, 0, "%.2f nH" % Lg, ha="center", va="center", color="white", fontsize=9)
    ax1.text(Ltot / 2, 0.42, "谐振总电感 $1/(\\omega_0^2 C_{gs})$=%.2f nH" % Ltot,
             ha="center", fontsize=8.5)
    ax1.set_xlim(0, 2.6)
    ax1.set_ylim(-0.8, 0.9)
    ax1.set_yticks([])
    ax1.set_xlabel("电感 (nH)")
    ax1.legend(frameon=False, fontsize=8, loc="lower center", ncol=2)
    ax1.set_title("$L_s$ 做 50 Ω，$L_g$ 补足谐振", fontsize=10)

    f = np.linspace(4e9, 11e9, 400)
    Lg_curve = (1 / ((2 * np.pi * f) ** 2 * Cgs) - Rs / wT) * 1e9
    ax2.plot(f / 1e9, Lg_curve, color=PRIMARY, lw=1.8)
    ax2.axhline(0, color="#333333", lw=0.8)
    ax2.axvline(fT / 1e9, color=SECONDARY, ls="--", lw=1.1)
    ax2.plot([f0 / 1e9], [Lg], "o", color=ORANGE, ms=6)
    point(ax2, f0 / 1e9, Lg, "$f_0$=5.5 GHz：$L_g$=%.2f nH\n$f_0/f_T$=0.5" % Lg,
          dx=8, dy=16, color="#B05A00", fontsize=8)
    ax2.text(fT / 1e9 - 0.15, 4.0, "$f_T$=%.1f GHz" % (fT / 1e9), ha="right", fontsize=8.5, color=SECONDARY)
    ax2.text(7.0, -0.95, "越接近 $f_T$，$L_g$ 越快掉到 0：匹配做不出来", ha="center", fontsize=8, color="#555555")
    ax2.set_xlim(4, 11)
    ax2.set_ylim(-1.4, 4.6)
    ax2.set_xlabel("工作频率 $f_0$ (GHz)")
    ax2.set_ylabel("所需 $L_g$ (nH)")
    ax2.grid(True, ls="--")
    ax2.set_title("合理性检查：$f_0$ 必须明显低于 $f_T$", fontsize=10)
    return save(fig, "4.45", "lna-design-point", output_dir)


def _cg_vs_cs_lna(output_dir: Path | None) -> Path:
    """共栅 LNA 与共源电感负反馈 LNA 并排，配输入阻抗/带宽/噪声对比表。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.3, height=3.4, width_ratios=[1.0, 1.0, 1.35])

    def cg(d):
        d += elm.Line().at((0, 6.0)).to((5.0, 6.0))
        d += elm.Label().at((2.5, 6.25)).label("VDD", fontsize=9)
        d += elm.Resistor().at((2.5, 6.0)).down().to((2.5, 4.4)).label("$R_L$", loc="bottom")
        m = d.add(elm.NFet().at((2.5, 4.4)))
        d += elm.Dot().at((2.5, 4.4))
        d += elm.Line().at((2.5, 4.4)).right().to((4.0, 4.4))
        d += elm.Dot(open=True).at((4.0, 4.4))
        d += elm.Label().at((4.35, 4.55)).label("输出", fontsize=8.5)
        g = m.absanchors["gate"]
        d += elm.Line().at(g).right().to((4.4, g[1]))
        d += elm.Dot().at((4.4, g[1]))
        d += elm.Capacitor().at((4.4, g[1])).down().to((4.4, 2.0)).label("$C_b$", loc="bottom")
        d += elm.Ground().at((4.4, 2.0))
        d += elm.Label().at((3.95, 4.0)).label("栅极 AC 地", fontsize=7.5)
        s = m.absanchors["source"]
        d += elm.Line().at(s).down().to((2.5, 2.0))
        d += elm.Dot().at((2.5, 2.0))
        d += elm.SourceI().at((2.5, 2.0)).down().to((2.5, 0.9)).label("$I_{bias}$", loc="bottom")
        d += elm.Ground().at((2.5, 0.9))
        d += elm.Line().at((2.5, 2.0)).left().to((0.8, 2.0))
        d += elm.Capacitor().at((0.8, 2.0)).left().to((-0.3, 2.0)).label("$C_c$", loc="bottom")
        d += elm.Dot(open=True).at((-0.3, 2.0))
        d += elm.Label().at((-0.55, 2.35)).label("RF 输入", fontsize=8)

    def cs(d):
        d += elm.Line().at((0, 6.0)).to((5.0, 6.0))
        d += elm.Label().at((2.5, 6.25)).label("VDD", fontsize=9)
        d += elm.Resistor().at((2.5, 6.0)).down().to((2.5, 4.4)).label("$R_L$", loc="bottom")
        m = d.add(elm.NFet().at((2.5, 4.4)).reverse())
        d += elm.Dot().at((2.5, 4.4))
        d += elm.Line().at((2.5, 4.4)).right().to((4.0, 4.4))
        d += elm.Dot(open=True).at((4.0, 4.4))
        d += elm.Label().at((4.35, 4.55)).label("输出", fontsize=8.5)
        g = m.absanchors["gate"]
        d += elm.Line().at(g).left().to((0.6, g[1]))
        d += elm.Inductor().at((0.6, g[1])).left().to((-0.6, g[1])).label("$L_g$", loc="top")
        d += elm.Dot(open=True).at((-0.6, g[1]))
        d += elm.Label().at((-0.8, g[1] + 0.35)).label("RF 输入", fontsize=8)
        s = m.absanchors["source"]
        d += elm.Inductor().at(s).down().to((2.5, 1.4)).label("$L_s$", loc="bottom")
        d += elm.Ground().at((2.5, 1.4))

    circuit(ax1, cg, fontsize=8.5)
    ax1.set_xlim(-0.9, 5.1)
    ax1.set_ylim(0.3, 6.9)
    ax1.set_title("共栅 LNA：$Z_{in}\\approx 1/g_m$", fontsize=9.5)
    circuit(ax2, cs, fontsize=8.5)
    ax2.set_xlim(-1.1, 4.7)
    ax2.set_ylim(0.8, 6.9)
    ax2.set_title("共源 + 源极电感：$Z_{in}\\approx\\omega_T L_s$", fontsize=9.5)

    rows = ["输入阻抗", "匹配带宽", "噪声系数", "片上电感", "典型用途"]
    texts = [
        ["$1/g_m$=50 Ω", "$\\omega_T L_s$=50 Ω"],
        ["宽带，无谐振限制", "窄带，靠 LC 谐振"],
        ["$1+\\gamma/\\alpha$≈2.2 dB", "可做到约 1.5 dB"],
        ["不需要", "需 $L_g$、$L_s$ 两个"],
        ["超宽带接收机", "窄带 WLAN / 蜂窝"],
    ]
    heatmap(ax3, [[0] * 2] * len(rows), rows=rows, cols=["共栅 CG", "共源 + $L_s$"],
            texts=texts, cell_colors=["#EAF2F8", "#FFF4E0"] * len(rows), fontsize=7.8)
    ax3.set_title("两种拓扑的取舍", fontsize=9.5)
    ax3.tick_params(axis="x", labelsize=8)
    ax3.tick_params(axis="y", labelsize=8)
    return save(fig, "4.45", "cg-vs-cs-lna", output_dir)


def _iip3_two_tone(output_dir: Path | None) -> Path:
    """双音测试：基波斜率 1、IM3 斜率 3，交点即 IIP3；P1dB 比 IIP3 低约 9.6 dB。"""
    G, IIP3 = 15.0, -5.0
    pin = np.linspace(-35, 2, 400)
    p_fund = pin + G
    p_im3 = 3 * pin - 2 * IIP3 + G

    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    ax.plot(pin, p_fund, color=PRIMARY, lw=2.0, label="基波输出：斜率 1 dB/dB")
    ax.plot(pin, p_im3, color=ORANGE, lw=2.0, label="三阶交调 IM3：斜率 3 dB/dB")
    ax.plot([IIP3], [IIP3 + G], "o", color=SECONDARY, ms=7)
    ax.annotate("IIP3 = -5 dBm\n（两条线延长线的交点）", xy=(IIP3, IIP3 + G),
                xytext=(-18.5, 24), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    p1db_in = IIP3 - 9.6
    ax.plot([p1db_in], [p1db_in + G - 1], "o", color=GREEN, ms=6)
    ax.annotate("$P_{1dB}$：输入 -14.6 dBm\n基波增益掉 1 dB", xy=(p1db_in, p1db_in + G - 1),
                xytext=(-33.5, 6), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("", xy=(IIP3, -22), xytext=(p1db_in, -22),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.1))
    ax.text((IIP3 + p1db_in) / 2, -19.5, "输入差 9.6 dB", ha="center", fontsize=8.5, color="#555555")
    ax.text(-32, -8, "小信号区：基波 +1 dB\nIM3 +3 dB", fontsize=8, color="#333333")
    ax.set_xlim(-35, 2)
    ax.set_ylim(-65, 40)
    ax.set_xlabel("输入功率 $P_{in}$ (dBm)")
    ax.set_ylabel("输出功率 (dBm)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_title("双音测试：基波与 IM3 的交点就是 IIP3", fontsize=10)
    return save(fig, "4.45", "iip3-two-tone", output_dir)


def _mixer_spectrum(output_dir: Path | None) -> Path:
    """频谱搬移：f_RF=5.0 GHz、f_LO=4.5 GHz → 差频 IF 0.5 GHz、和频 9.5 GHz、镜像 4.0 GHz。"""
    f_rf, f_lo = 5.0, 4.5
    f_if = f_rf - f_lo
    f_sum = f_rf + f_lo
    f_img = f_lo - f_if

    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.4, height=2.7)
    ax1.vlines([f_lo, f_rf], 0, [0.65, 1.0], color=[SKY, PRIMARY], lw=2.5)
    ax1.text(f_lo, 0.70, "LO\n4.5 GHz", ha="center", fontsize=8.5, color=SKY)
    ax1.text(f_rf, 1.04, "RF\n5.0 GHz", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 1.4)
    ax1.set_xticks(range(0, 11))
    ax1.set_yticks([])
    ax1.set_ylabel("混频前", rotation=0, ha="right", va="center", fontsize=9)
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("输入：RF 与 LO 两路正弦", fontsize=9.5)

    ax2.vlines([f_if, f_img, f_lo, f_rf, f_sum], 0, [0.55, 0.42, 0.18, 0.18, 0.42],
               color=[GREEN, GREY, "#CCCCCC", "#CCCCCC", ORANGE], lw=2.5)
    ax2.text(f_if + 0.15, 0.58, "差频 IF\n0.5 GHz", ha="left", fontsize=8.5, color=GREEN)
    ax2.text(9.95, 0.45, "和频\n9.5 GHz", ha="right", fontsize=8.5, color="#B05A00")
    ax2.text(f_img, 0.45, "镜像\n4.0 GHz", ha="center", fontsize=8, color="#555555")
    ax2.text(f_lo - 0.12, 0.24, "LO 泄漏", ha="right", fontsize=7.5, color="#777777")
    ax2.text(f_rf + 0.12, 0.24, "RF 泄漏", ha="left", fontsize=7.5, color="#777777")
    ax2.text(5.0, 1.0, "cos($\\omega_{RF}t$)·cos($\\omega_{LO}t$)=$\\frac{1}{2}$[cos($\\omega_{RF}-\\omega_{LO}$)$t$+cos($\\omega_{RF}+\\omega_{LO}$)$t$]",
             ha="center", fontsize=8.5, color="#333333")
    ax2.text(5.0, 0.76, "下变频取差频，上变频取和频", ha="center", fontsize=8, color=GREEN)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 1.2)
    ax2.set_xticks(range(0, 11))
    ax2.set_yticks([])
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("混频后", rotation=0, ha="right", va="center", fontsize=9)
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("输出：和频与差频成对出现，镜像在 $f_{LO}-f_{IF}$", fontsize=9.5)
    return save(fig, "4.45", "mixer-spectrum", output_dir)


def _gilbert_double_balanced(output_dir: Path | None) -> Path:
    """双平衡吉尔伯特混频器：M1a/M1b 跨导对 + M2~M5 开关四管 + RL 负载；右侧画 LO 切换与支路电流。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.4, width_ratios=[1.55, 1.0])

    def gilbert(d):
        rail_y = 8.4
        d += elm.Line().at((0.2, rail_y)).to((10.2, rail_y))
        d += elm.Label().at((5.2, rail_y + 0.25)).label("VDD", fontsize=9)
        # 负载电阻与 IF 输出
        d += elm.Resistor().at((1.2, rail_y)).down().to((1.2, 7.6)).label("$R_L$", loc="bottom")
        d += elm.Resistor().at((8.8, rail_y)).down().to((8.8, 7.0)).label("$R_L$", loc="bottom")
        d += elm.Dot().at((1.2, 7.6))
        d += elm.Line().at((1.2, 7.6)).left().to((0.3, 7.6))
        d += elm.Dot(open=True).at((0.3, 7.6))
        d += elm.Label().at((-0.1, 7.95)).label("IF+", fontsize=9, color=PRIMARY)
        d += elm.Dot().at((8.8, 7.0))
        d += elm.Line().at((8.8, 7.0)).right().to((9.7, 7.0))
        d += elm.Dot(open=True).at((9.7, 7.0))
        d += elm.Label().at((10.05, 7.35)).label("IF-", fontsize=9, color=PRIMARY)
        # 开关四管 M2~M5：M2/M4 栅极朝外（reverse），M3/M5 栅极朝内
        m2 = d.add(elm.NFet().at((1.2, 6.6)).reverse())
        m3 = d.add(elm.NFet().at((3.2, 6.6)))
        m4 = d.add(elm.NFet().at((6.8, 6.6)).reverse())
        m5 = d.add(elm.NFet().at((8.8, 6.6)))
        d += elm.Label().at((0.8, 6.35)).label("M2", fontsize=7.5)
        d += elm.Label().at((3.6, 6.35)).label("M3", fontsize=7.5)
        d += elm.Label().at((6.4, 6.35)).label("M4", fontsize=7.5)
        d += elm.Label().at((9.2, 6.35)).label("M5", fontsize=7.5)
        # IF+ 汇流：M2 与 M4 漏极
        d += elm.Line().at(m2.absanchors["drain"]).up().to((1.2, 7.6))
        d += elm.Line().at(m4.absanchors["drain"]).up().to((6.8, 7.6))
        d += elm.Line().at((1.2, 7.6)).to((6.8, 7.6))
        # IF- 汇流：M3 与 M5 漏极
        d += elm.Line().at(m3.absanchors["drain"]).up().to((3.2, 7.0))
        d += elm.Line().at(m5.absanchors["drain"]).up().to((8.8, 7.0))
        d += elm.Line().at((3.2, 7.0)).to((8.8, 7.0))
        # 栅极：LO+ 驱动 M2/M5，LO- 驱动 M3/M4（M3/M4 栅极直接相连）
        g2, g3 = m2.absanchors["gate"], m3.absanchors["gate"]
        g4, g5 = m4.absanchors["gate"], m5.absanchors["gate"]
        d += elm.Line().at(g2).left().to((g2[0] - 0.3, g2[1]))
        d += elm.Label().at((g2[0] - 0.75, g2[1])).label("LO+", fontsize=8.5, color=SECONDARY)
        d += elm.Line().at(g5).right().to((g5[0] + 0.3, g5[1]))
        d += elm.Label().at((g5[0] + 0.75, g5[1])).label("LO+", fontsize=8.5, color=SECONDARY)
        d += elm.Line().at(g3).to(g4)
        d += elm.Label().at(((g3[0] + g4[0]) / 2, g3[1] + 0.3)).label("LO-", fontsize=8.5, color=PRIMARY)
        # 开关对源极汇到 M1a / M1b 漏极
        for x_pair, x_tail in (((1.2, 3.2), 2.2), ((6.8, 8.8), 7.8)):
            d += elm.Line().at((x_pair[0], 5.1)).down().to((x_pair[0], 4.6))
            d += elm.Line().at((x_pair[1], 5.1)).down().to((x_pair[1], 4.6))
            d += elm.Line().at((x_pair[0], 4.6)).to((x_pair[1], 4.6))
            d += elm.Dot().at((x_tail, 4.6))
            d += elm.Line().at((x_tail, 4.6)).down().to((x_tail, 3.4))
        # 跨导对 M1a / M1b
        m1a = d.add(elm.NFet().at((2.2, 3.4)).reverse())
        m1b = d.add(elm.NFet().at((7.8, 3.4)))
        d += elm.Label().at((1.55, 3.1)).label("M1a", fontsize=8)
        d += elm.Label().at((8.35, 3.1)).label("M1b", fontsize=8)
        ga, gb = m1a.absanchors["gate"], m1b.absanchors["gate"]
        d += elm.Line().at(ga).left().to((0.2, ga[1]))
        d += elm.Dot(open=True).at((0.2, ga[1]))
        d += elm.Label().at((-0.35, ga[1] + 0.35)).label("RF+", fontsize=9, color=ORANGE)
        d += elm.Line().at(gb).right().to((9.8, gb[1]))
        d += elm.Dot(open=True).at((9.8, gb[1]))
        d += elm.Label().at((10.15, gb[1] + 0.35)).label("RF-", fontsize=9, color=ORANGE)
        # 尾电流源
        d += elm.Line().at((2.2, 1.9)).to((7.8, 1.9))
        d += elm.Dot().at((5.0, 1.9))
        d += elm.SourceI().at((5.0, 1.9)).down().to((5.0, 0.8)).label("$I_{tail}$", loc="bottom")
        d += elm.Ground().at((5.0, 0.8))
        d += elm.Label().at((5.0, 4.0)).label("RF 电压$\\to$电流", fontsize=7.5, color="#555555")

    circuit(ax1, gilbert, fontsize=8.5)
    ax1.set_xlim(-1.4, 10.9)
    ax1.set_ylim(0.3, 9.1)
    ax1.set_title("双平衡吉尔伯特混频器：跨导对 + 交叉开关四管 + 负载", fontsize=9.5)

    rows = [
        {"name": "LO+", "kind": "clk", "t0": 0, "t1": 4, "period": 2, "color": SECONDARY},
        {"name": "LO-", "kind": "levels", "levels": [(0, 1, 1), (1, 2, 0), (2, 3, 1), (3, 4, 0)],
         "color": PRIMARY},
        {"name": "IF+ 支路", "kind": "analog",
         "fn": lambda t: 0.5 + 0.34 * np.sign(np.sin(np.pi * t)) * np.sin(2 * np.pi * 2 * t),
         "ylim": (0.1, 0.9), "color": GREEN},
        {"name": "IF- 支路", "kind": "analog",
         "fn": lambda t: 0.5 - 0.34 * np.sign(np.sin(np.pi * t)) * np.sin(2 * np.pi * 2 * t),
         "ylim": (0.1, 0.9), "color": ORANGE},
    ]
    timing(ax2, rows, t_max=4)
    ax2.set_xlabel("时间（LO 周期）")
    ax2.set_title("LO 翻转：两条支路电流互换方向，相减得 IF", fontsize=9.5)
    return save(fig, "4.45", "gilbert-double-balanced", output_dir)


def _passive_mos_mixer(output_dir: Path | None) -> Path:
    """MOS 四管无源混频器（开关桥）与有源/无源对比表。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.0, width_ratios=[1.15, 1.0])

    def bridge(d):
        L, R, T, B = (1.4, 3.2), (7.6, 3.2), (4.5, 6.3), (4.5, 0.1)
        d += elm.Dot().at(L)
        d += elm.Label().at((L[0] - 0.55, L[1])).label("RF+", fontsize=9, color=ORANGE)
        d += elm.Dot().at(R)
        d += elm.Label().at((R[0] + 0.55, R[1])).label("RF-", fontsize=9, color=ORANGE)
        d += elm.Dot().at(T)
        d += elm.Label().at((T[0], T[1] + 0.3)).label("IF+", fontsize=9, color=PRIMARY)
        d += elm.Dot().at(B)
        d += elm.Label().at((B[0], B[1] - 0.35)).label("IF-", fontsize=9, color=PRIMARY)

        def seg(p0, p1, frac0, frac1):
            nonlocal d
            d += elm.Line().at(p0).to((p0[0] + (p1[0] - p0[0]) * frac0, p0[1] + (p1[1] - p0[1]) * frac0))
            d += elm.Line().at((p0[0] + (p1[0] - p0[0]) * frac1, p0[1] + (p1[1] - p0[1]) * frac1)).to(p1)

        # 四条边：每条边放一只开关管，角度沿边方向
        edges = [
            (L, T, 45, 0.30, 0.68, False, "M1", "LO+", SECONDARY),
            (T, R, -45, 0.32, 0.70, False, "M3", "LO-", PRIMARY),
            (L, B, -45, 0.30, 0.68, True, "M2", "LO-", PRIMARY),
            (B, R, 45, 0.32, 0.70, True, "M4", "LO+", SECONDARY),
        ]
        for p0, p1, ang, f0, f1, rev, name, lo, col in edges:
            seg(p0, p1, f0, f1)
            x0 = p0[0] + (p1[0] - p0[0]) * f0
            y0 = p0[1] + (p1[1] - p0[1]) * f0
            m = d.add(elm.NFet(theta=ang).at((x0, y0)).reverse() if rev else elm.NFet(theta=ang).at((x0, y0)))
            g = m.absanchors["gate"]
            vx, vy = g[0] - 4.5, g[1] - 3.2
            vn = (vx ** 2 + vy ** 2) ** 0.5 or 1.0
            d += elm.Label().at((g[0] + 0.38 * vx / vn, g[1] + 0.38 * vy / vn)).label(
                lo, fontsize=8, color=col)
            mx = x0 + (p1[0] - p0[0]) * 0.18
            my = y0 + (p1[1] - p0[1]) * 0.18
            nx, ny = mx - 4.5, my - 3.2
            nn = (nx ** 2 + ny ** 2) ** 0.5 or 1.0
            d += elm.Label().at((mx + 0.3 * nx / nn, my + 0.3 * ny / nn)).label(
                name, fontsize=7.5, color="#333333")

    circuit(ax1, bridge, fontsize=8.5)
    ax1.set_xlim(0.1, 8.9)
    ax1.set_ylim(-0.6, 6.9)
    ax1.set_title("MOS 四管开关桥：LO 控制对角管交替导通", fontsize=9.5)

    rows = ["转换增益", "IIP3", "1/f 噪声", "LO 摆幅", "直流功耗", "典型用途"]
    texts = [
        ["5~15 dB（有增益）", "-7~-4 dB（损耗）"],
        ["-5~+10 dBm", "> +15 dBm"],
        ["开关管 1/f 上变频", "无偏置，1/f 极低"],
        ["0.3~0.6 Vpp", "接近电源电压"],
        ["2~10 mW", "几乎为 0"],
        ["超外差接收机", "零中频 / 宽带"],
    ]
    heatmap(ax2, [[0] * 2] * len(rows), rows=rows, cols=["有源吉尔伯特", "无源 MOS 开关"],
            texts=texts, cell_colors=["#EAF2F8", "#FFF4E0"] * len(rows), fontsize=7.8)
    ax2.set_title("有源与无源混频器的取舍", fontsize=9.5)
    ax2.tick_params(axis="x", labelsize=8)
    ax2.tick_params(axis="y", labelsize=8)
    return save(fig, "4.45", "passive-mos-mixer", output_dir)


def _mixer_cg_budget(output_dir: Path | None) -> Path:
    """转换增益：LO 方波基频 4/π 取一半得 2/π；2/π·gm·RL=7.64 V/V（17.7 dB）对仿真 9.2 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    t = np.linspace(0, 2, 1000)
    sq = np.where((t % 1) < 0.5, 1.0, -1.0)
    fund = (4 / np.pi) * np.sin(2 * np.pi * t)
    ax1.plot(t, sq, color=PRIMARY, lw=1.8, label="LO 方波 $s(t)$（±1）")
    ax1.plot(t, fund, color=ORANGE, lw=1.8, label="基频 $\\frac{4}{\\pi}\\sin(2\\pi f_{LO}t)$")
    ax1.axhline(4 / np.pi, color=GREY, ls=":", lw=1.0)
    ax1.text(0.05, 4 / np.pi + 0.1, "$4/\\pi\\approx1.27$", fontsize=8.5, color="#555555")
    ax1.text(1.0, 1.75, "取一半：$\\frac{1}{2}\\cdot\\frac{4}{\\pi}=\\frac{2}{\\pi}\\approx0.637$",
             ha="center", fontsize=8.5, color="#B05A00")
    ax1.set_xlim(0, 2)
    ax1.set_ylim(-2.5, 2.15)
    ax1.set_xlabel("时间（LO 周期）")
    ax1.set_ylabel("幅度")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=7.2, loc="lower center", ncol=2)
    ax1.set_title("方波 LO 的基频幅度是 4/π", fontsize=10)

    cg_ideal = 20 * np.log10(2 / np.pi * 8e-3 * 1.5e3)
    vals = [cg_ideal, 9.2, 8.0]
    labels = ["理想 $CG_V=\\frac{2}{\\pi}g_mR_L$\n=7.64 V/V", "仿真（计入匹配与寄生）", "规格要求"]
    colors = [PRIMARY, ORANGE, GREEN]
    ypos = [2, 1, 0]
    ax2.barh(ypos, vals, color=colors, height=0.5)
    for y, v in zip(ypos, vals):
        ax2.text(v + 0.3, y, "%.1f dB" % v, va="center", fontsize=8.5)
    ax2.set_yticks(ypos, labels, fontsize=8)
    ax2.set_xlim(0, 21)
    ax2.set_xlabel("电压转换增益 (dB)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("$\\frac{2}{\\pi}\\times8$ mS$\\times1.5$ kΩ = 7.64 V/V", fontsize=10)
    return save(fig, "4.45", "mixer-cg-budget", output_dir)


def _lna_wlan_spec(output_dir: Path | None) -> Path:
    """5 GHz WLAN LNA：设计五步与规格/仿真对照表。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.9, height=3.6, width_ratios=[1.0, 1.25])

    steps = ["拓扑\nCascode 源极负反馈", "尺寸\nW/L=80/60 nm", "电感\n$L_s$=0.5 / $L_g$=1.8 nH",
             "负载\n5.5 GHz 谐振", "版图\n对称、电感间距"]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    for i, s in enumerate(steps):
        y = 8.6 - i * 1.85
        ax1.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
            (0.6, y - 0.55), 8.8, 1.1, facecolor="#EAF2F8" if i % 2 == 0 else "#FFF4E0",
            edgecolor=PRIMARY if i % 2 == 0 else ORANGE, lw=1.1))
        ax1.text(5.0, y, s, ha="center", va="center", fontsize=8)
        if i < len(steps) - 1:
            ax1.annotate("", xy=(5.0, y - 1.25), xytext=(5.0, y - 0.58),
                         arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0))
    ax1.set_title("设计五步", fontsize=10)

    rows = ["NF (dB)", "增益 (dB)", "$S_{11}$ (dB)", "IIP3 (dBm)", "功耗 (mW)"]
    texts = [
        ["< 2.5", "2.2", "达标"],
        ["> 15", "16", "达标"],
        ["< -15", "-18", "达标"],
        ["> -5", "+1", "达标"],
        ["< 8", "7.8", "达标"],
    ]
    heatmap(ax2, [[0] * 3] * len(rows), rows=rows, cols=["目标规格", "仿真结果", "结论"],
            texts=texts, cell_colors=["#FFF4E0", "#EAF2F8", "#E8F5EE"] * len(rows), fontsize=8.2)
    ax2.set_title("5 GHz WLAN LNA：规格与仿真对照", fontsize=10)
    ax2.tick_params(axis="x", labelsize=8)
    ax2.tick_params(axis="y", labelsize=8.2)
    return save(fig, "4.45", "lna-wlan-spec", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(LNA_DOT, "4.45", "cascode-lna", output_dir),
        _lna_friis_budget(output_dir),
        _lna_noise_match_smith(output_dir),
        _zin_reactance(output_dir),
        _lna_design_point(output_dir),
        _cg_vs_cs_lna(output_dir),
        _iip3_two_tone(output_dir),
        _mixer_spectrum(output_dir),
        _gilbert_double_balanced(output_dir),
        _passive_mos_mixer(output_dir),
        _mixer_cg_budget(output_dir),
        _lna_wlan_spec(output_dir),
    ]
