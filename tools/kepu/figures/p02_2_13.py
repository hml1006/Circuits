"""2.13 噪声分析：噪声谱密度与运放等效输入噪声模型。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["2.13"]


def _spectrum(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    f = np.logspace(1, 6, 1200)
    fc = 1e3
    en_white = 5.0
    en = en_white * np.sqrt(1.0 + fc / f)

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.loglog(f, en, color=PRIMARY)
    ax.axvline(fc, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.axhline(en_white, color=SECONDARY, linestyle=":", linewidth=1.0)
    ax.plot([fc], [en_white * np.sqrt(2)], "o", color=SECONDARY, markersize=6)

    ax.annotate(
        "1/f 噪声段\n低频处迅速上升",
        xy=(30, en_white * np.sqrt(1 + fc / 30)),
        xytext=(12, 60),
        fontsize=8.5,
        color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9),
    )
    ax.annotate(
        "白噪声平台\n$e_n$ 与频率无关",
        xy=(2e5, en_white),
        xytext=(6e4, 14),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.annotate(
        "拐角频率 $f_c$\n1/f 与白噪声相等",
        xy=(fc, en_white * np.sqrt(2)),
        xytext=(1.6e3, 22),
        fontsize=8.5,
        color=OKABE_ITO["black"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.set_xlim(10, 1e6)
    ax.set_ylim(4, 80)
    ax.set_xticks([10, 100, 1e3, 1e4, 1e5, 1e6])
    ax.set_xticklabels(["10", "100", "1k", "10k", "100k", "1M"])
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("输入噪声电压密度 $e_n$ (nV/$\\sqrt{\\mathrm{Hz}}$)")
    ax.set_title("运放噪声谱：低频看 1/f，高频看白噪声")
    ax.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.13", "noise-spectrum", output_dir)


def _model(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    op = d.add(elm.Opamp().at((0, 0)).label("$A$"))

    # 反相输入端与 i_n-
    d.add(elm.Line().at(op.in1).left().to((-2.0, 0.625)))
    d.add(elm.SourceI().at((-2.0, 0.625)).down().to((-2.0, -0.3)).label("$i_{n-}$", loc="bottom"))
    d.add(elm.Ground().at((-2.0, -0.3)))

    # 同相输入端经 en 与 i_n+ 到地
    d.add(elm.Line().at(op.in2).left().to((-0.9, -0.625)))
    d.add(elm.Line().at((-0.9, -0.625)).down().to((-0.9, -1.4)))
    d.add(elm.Line().at((-0.9, -1.4)).left().to((-3.4, -1.4)))
    d.add(elm.SourceV().at((-3.4, -1.4)).right().to((-2.4, -1.4)).label("$e_n$"))
    d.add(elm.Dot().at((-0.9, -1.4)))
    d.add(elm.SourceI().at((-0.9, -1.4)).down().to((-0.9, -2.5)).label("$i_{n+}$", loc="bottom"))
    d.add(elm.Ground().at((-0.9, -2.5)))

    # 输出
    d.add(elm.Line().at(op.out).right().to((3.3, 0)))
    d.add(elm.Dot(open=True).at((3.3, 0)))
    d.add(elm.Label().at((3.55, 0.3)).label("$v_o$"))

    d.add(elm.Label().at((0.15, -2.55)).label("噪声源均等效到输入端", loc="right", color=OKABE_ITO["grey"]))
    d.add(elm.Label().at((0.15, -2.9)).label("$e_n$ 为电压源，$i_{n\\pm}$ 为电流源", loc="right", color=OKABE_ITO["grey"]))

    return save_schemdraw(d, "2.13", "opamp-noise-model", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.13）：按图解清单补图与公式配图
# ---------------------------------------------------------------------------

from common import save_dot
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    SKY,
    arrow,
    circuit,
    dot_graph,
    panel_grid,
    plt_rect,
    point,
    save,
)

K_BOLTZ = 1.38e-23
Q_ELEC = 1.6e-19


def _classify(output_dir: Path | None) -> Path:
    """噪声按来源分类：外部干扰与三种内部噪声（正文 1.1）。"""
    nodes = [
        ("ext", "电源纹波 / 无线电干扰 / 开关噪声", {"fillcolor": "#FCE9D6", "color": ORANGE}),
        ("int", "元件自身的物理机制", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("th", "热噪声\n电阻中电子随机热运动", {"fillcolor": "#E3F1E9", "color": GREEN}),
        ("sh", "散粒噪声\n载流子越过势垒的随机性", {"fillcolor": "#E3F1E9", "color": GREEN}),
        ("fl", "闪烁噪声 1/f\n缺陷俘获与释放载流子", {"fillcolor": "#E3F1E9", "color": GREEN}),
        ("tot", "噪声：电路中不希望出现的随机波动", {"fillcolor": "#F4F4F4", "color": GREY}),
    ]
    edges = [
        ("ext", "tot"),
        ("int", "th"), ("int", "sh"), ("int", "fl"),
        ("th", "tot"), ("sh", "tot"), ("fl", "tot"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"label": "噪声按来源分两类：外部干扰与元件内部的物理噪声", "labelloc": "t", "fontsize": "12"},
        clusters=[
            ("ext", ["ext"], "外部噪声（EMI，来自电路外部）"),
            ("int", ["int", "th", "sh", "fl"], "内部噪声（本章重点）"),
        ],
    )
    return save_dot(dot, "2.13", "noise-classify", output_dir)


def _snr_db(output_dir: Path | None) -> Path:
    """信噪比：1 V 信号叠不同大小噪声的波形与 SNR 刻度（正文 1.2）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    rng = np.random.default_rng(13)
    t = np.linspace(0, 0.04, 2000)
    sig = np.sqrt(2.0) * np.sin(2 * np.pi * 50 * t)
    for off, vrms, lab, c in ((3.4, 0.01, "SNR = 40 dB（噪声 10 mV）", PRIMARY),
                              (0.0, 0.1, "SNR = 20 dB（噪声 100 mV）", SECONDARY)):
        ax1.plot(t * 1e3, sig + rng.normal(0, vrms, t.size) + off, color=c, lw=0.7, label=lab)
    ax1.set_xlim(0, 40)
    ax1.set_ylim(-2.0, 6.6)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ms)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax1.set_title("同一个 1 V 信号，噪声越大波形越毛", fontsize=10)

    vn = np.logspace(-1, 3, 400)
    ax2.semilogx(vn, 20 * np.log10(1.0 / (vn * 1e-3)), color=PRIMARY, lw=1.8)
    for v, s, dx in ((1, 60, 6), (10, 40, 6), (100, 20, -70)):
        ax2.plot([v], [s], "o", color=SECONDARY, ms=5)
        ax2.annotate("%d mV $\\to$ %d dB" % (v, s), xy=(v, s), xytext=(dx, 8), textcoords="offset points",
                     fontsize=8.5, color="#333333")
    ax2.set_xlim(0.1, 1000)
    ax2.set_ylim(0, 80)
    ax2.set_xticks([0.1, 1, 10, 100, 1000])
    ax2.set_xticklabels(["0.1", "1", "10", "100", "1000"])
    ax2.set_xlabel("噪声有效值 $V_{noise}$ (mV)")
    ax2.set_ylabel("信噪比 SNR (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("噪声每大 10 倍，SNR 降 20 dB", fontsize=10)
    return save(fig, "2.13", "noise-snr-db", output_dir)


def _nf_block(output_dir: Path | None) -> Path:
    """噪声系数：放大器框图上的 SNR_in、SNR_out 与附加噪声（正文 1.3）。"""
    nodes = [
        ("in", "输入：信号 + 源噪声\n信噪比 SNR_in = 40 dB", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("amp", "放大器\n增益 G = 10（10 dB）\n自身加进噪声 N_added", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("out", "输出：信号 + 总噪声\n信噪比 SNR_out = 37 dB", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("note", "噪声因子 F = 1 + N_added / (N_in * G)\n噪声系数 NF = 10 lg(SNR_in / SNR_out)\n例：NF = 3 dB，SNR 从 40 dB 降到 37 dB",
         {"shape": "note", "style": "filled", "fillcolor": "#E3F1E9", "color": GREEN}),
    ]
    edges = [
        ("in", "amp", "信号与噪声一起放大"),
        ("amp", "out"),
        ("amp", "note", "看信噪比掉了多少", {"style": "dashed"}),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR",
                    graph_attrs={"label": "噪声系数：放大器自己添了多少噪声", "labelloc": "t", "fontsize": "12"})
    return save_dot(dot, "2.13", "noise-figure-block", output_dir)


def _friis(output_dir: Path | None) -> Path:
    """Friis 公式：三级级联框与各级贡献柱状图（正文 1.4，清单第 4 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2, width_ratios=[1.25, 1.0])
    stages = [
        ("第 1 级 LNA\n$F_1$=1.5, $G_1$=10", "1.5"),
        ("第 2 级\n$F_2$=4, $G_2$=10", "(4-1)/10 = 0.3"),
        ("第 3 级\n$F_3$=4, $G_3$=10", "(4-1)/100 = 0.03"),
    ]
    for (txt, contrib), xi in zip(stages, (0.02, 0.37, 0.72)):
        ax1.add_patch(plt_rect(xi, 0.55, 0.26, 0.3, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax1.text(xi + 0.13, 0.70, txt, ha="center", va="center", fontsize=8.5)
        ax1.text(xi + 0.13, 0.36, "贡献 " + contrib, ha="center", va="center", fontsize=8.5, color=SECONDARY)
    for x0, x1 in ((0.28, 0.37), (0.63, 0.72)):
        arrow(ax1, (x0, 0.70), (x1, 0.70), color=GREY, lw=1.2)
    ax1.text(0.02, 0.16, "总噪声因子 $F_{total}$ = 1.5 + 0.3 + 0.03 = 1.83", fontsize=8.5, color="#333333")
    ax1.text(0.02, 0.04, "换成 dB：NF = 10 lg 1.83 = 2.6 dB", fontsize=8.5, color="#333333")
    ax1.set_xlim(0, 1.02)
    ax1.set_ylim(0, 1.05)
    ax1.axis("off")
    ax1.set_title("三级级联：后级噪声先被前级增益除掉", fontsize=10)

    vals = [1.5, 0.3, 0.03]
    bars = ax2.bar(["第 1 级", "第 2 级", "第 3 级"], vals, color=[PRIMARY, SKY, ORANGE], width=0.55)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.05, ("%.2f" % v).rstrip("0").rstrip("."),
                 ha="center", fontsize=9)
    ax2.axhline(1.83, color=GREY, ls="--", lw=1.0)
    ax2.text(2.45, 1.55, "合计 1.83", ha="right", fontsize=8.5, color="#555555")
    ax2.set_ylabel("对 $F_{total}$ 的贡献")
    ax2.set_ylim(0, 2.1)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("第一级占 82%：换低噪声 LNA 最有效", fontsize=10)
    return save(fig, "2.13", "noise-friis", output_dir)


def _thermal_origin(output_dir: Path | None) -> Path:
    """热噪声产生机理：电子乱撞，电阻两端出现随机电压（正文 2.1）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2, width_ratios=[1.0, 1.25])
    rng = np.random.default_rng(7)
    ax1.add_patch(plt_rect(0.18, 0.38, 0.64, 0.24, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.plot([0.0, 0.18], [0.5, 0.5], color=PRIMARY, lw=1.4)
    ax1.plot([0.82, 1.0], [0.5, 0.5], color=PRIMARY, lw=1.4)
    for px, py in rng.uniform([0.24, 0.42], [0.76, 0.58], size=(14, 2)):
        ang = rng.uniform(0, 2 * np.pi)
        ax1.annotate("", xy=(px + 0.05 * np.cos(ang), py + 0.05 * np.sin(ang)), xytext=(px, py),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
        ax1.plot([px], [py], "o", color=PRIMARY, ms=3)
    ax1.text(0.5, 0.72, "电阻 $R$，温度 $T$", ha="center", fontsize=9.5)
    ax1.text(0.5, 0.22, "电子无规则热运动\n两端出现随机电压 $v_n$", ha="center", fontsize=9, color="#333333")
    ax1.text(0.5, 0.04, "与有没有电流无关", ha="center", fontsize=8.5, color=GREY)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 0.85)
    ax1.axis("off")
    ax1.set_title("产生机理", fontsize=10)

    t = np.linspace(0, 50, 600)
    v = rng.normal(0, 4.07, t.size)
    ax2.plot(t, v, color=PRIMARY, lw=0.8)
    for s in (1, -1):
        ax2.axhline(s * 4.07, color=SECONDARY, ls="--", lw=1.0)
    ax2.text(1.0, 10.5, "虚线 = $\\pm$1 倍标准差 4.07 $\\mu$V", ha="left", va="center",
             fontsize=8.5, color=SECONDARY, bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.85))
    ax2.set_xlim(0, 50)
    ax2.set_ylim(-14, 14)
    ax2.set_xlabel("时间 ($\\mu$s)")
    ax2.set_ylabel("噪声电压 ($\\mu$V)")
    ax2.grid(True, ls="--")
    ax2.set_title("R=1 k$\\Omega$、T=300 K、B=1 MHz 的随机波形", fontsize=9.5)
    return save(fig, "2.13", "noise-thermal-origin", output_dir)


def _thermal_vn(output_dir: Path | None) -> Path:
    """v_n 随 R 与 B 都按平方根增长（正文 2.2）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    R = np.logspace(1, 6, 400)
    for B, c, ls, lab in ((1e6, PRIMARY, "-", "B = 1 MHz"), (10e6, SECONDARY, "--", "B = 10 MHz")):
        v = np.sqrt(4 * K_BOLTZ * 300 * R * B) * 1e6
        ax.loglog(R, v, color=c, ls=ls, lw=1.8, label=lab)
    point(ax, 1e3, 4.07, "R=1 k$\\Omega$、B=1 MHz：4.07 $\\mu$V", dx=14, dy=-26, color=PRIMARY)
    ax.plot([1e3], [12.87], "o", color=SECONDARY, ms=5)
    ax.annotate("同电阻、B 大 10 倍：12.9 $\\mu$V", xy=(1e3, 12.87), xytext=(-10, 8), textcoords="offset points",
                ha="right", fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(2e4, 0.35, "R 大 100 倍 $\\to$ $v_n$ 只大 10 倍\n（斜率为 1/2 的直线）", fontsize=9, color="#333333")
    ax.set_xlim(10, 1e6)
    ax.set_ylim(0.2, 600)
    ax.set_xlabel("电阻 $R$ ($\\Omega$)")
    ax.set_ylabel("热噪声有效值 $v_n$ ($\\mu$V)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False)
    ax.set_title("热噪声电压随电阻和带宽都按平方根增长（T=300 K）", fontsize=10)
    return save(fig, "2.13", "noise-thermal-vn", output_dir)


def _thermal_equiv(output_dir: Path | None) -> Path:
    """电阻热噪声的两种等效模型：串联电压源与并联电流源（正文 2.3，清单第 7 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)

    def series(d):
        d += elm.Dot(open=True).at((0, 1.0))
        d += elm.Line().right().length(0.4)
        d += elm.Resistor().right().length(1.4).label("$R$", loc="top")
        d += elm.SourceV().right().length(1.0).label("$v_n$", loc="top")
        d += elm.Line().right().length(0.4)
        d += elm.Dot(open=True)

    def parallel(d):
        d += elm.Dot(open=True).at((0, 1.0))
        d += elm.Line().right().length(0.4)
        d += elm.Dot().at((0.4, 1.0))
        d += elm.Line().right().to((2.4, 1.0))
        d += elm.Dot().at((2.4, 1.0))
        d += elm.Line().right().length(0.4)
        d += elm.Dot(open=True)
        d += elm.Resistor().at((0.4, 1.0)).down().length(1.3).label("$R$", loc="bottom")
        d += elm.Line().at((0.4, -0.3)).to((2.4, -0.3))
        d += elm.SourceI().at((2.4, 1.0)).down().length(1.3).label("$i_n$", loc="bottom")
        d += elm.Line().at((2.4, -0.3)).to((0.4, -0.3))

    circuit(ax1, series)
    ax1.set_title("串联电压源模型（戴维南）", fontsize=10)
    ax1.text(0.5, -0.06, "$\\overline{v_n^2} = 4kTRB$", transform=ax1.transAxes, ha="center", fontsize=10, color=PRIMARY)
    circuit(ax2, parallel)
    ax2.set_title("并联电流源模型（诺顿）", fontsize=10)
    ax2.text(0.5, -0.06, "$\\overline{i_n^2} = 4kTGB = 4kTB/R$", transform=ax2.transAxes, ha="center",
             fontsize=10, color=PRIMARY)
    return save(fig, "2.13", "noise-thermal-equiv", output_dir)


def _thermal_psd(output_dir: Path | None) -> Path:
    """热噪声谱密度对频率是水平线（正文 2.4）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    f = np.logspace(1, 7, 50)
    for R, c in ((100, SKY), (1e3, PRIMARY), (1e4, SECONDARY)):
        dens = np.sqrt(4 * K_BOLTZ * 290 * R) * 1e9
        ax.semilogx(f, np.full_like(f, dens), color=c, lw=2.0,
                    label="R = %g $\\Omega$：%.2f nV/$\\sqrt{Hz}$" % (R, dens))
    ax.text(1.3e1, 14.6, "总量 = 密度 $\\times\\sqrt{B}$：1 k$\\Omega$ 在 1 MHz 内 $\\approx$ 4.0 $\\mu$V",
            fontsize=9, color="#333333")
    ax.set_xlim(10, 1e7)
    ax.set_ylim(0, 16)
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("噪声电压密度 $\\sqrt{S_v(f)}$ (nV/$\\sqrt{Hz}$)")
    ax.set_xticks([10, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7])
    ax.set_xticklabels(["10", "100", "1k", "10k", "100k", "1M", "10M"])
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="center left", frameon=False, fontsize=9)
    ax.set_title("白噪声：谱密度 $S_v(f)=4kTR$ 与频率无关（T=290 K）", fontsize=10)
    return save(fig, "2.13", "noise-thermal-psd", output_dir)


def _thermal_example(output_dir: Path | None) -> Path:
    """算一遍：1 kΩ 电阻在 1 MHz 带宽内的热噪声（正文 2.2 算例）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    B = np.linspace(0, 10e6, 500)
    v = np.sqrt(4 * K_BOLTZ * 300 * 1e3 * B) * 1e6
    ax.plot(B / 1e6, v, color=PRIMARY, lw=2.0)
    point(ax, 1.0, 4.07, "B=1 MHz：$v_n$=4.07 $\\mu$V", dx=12, dy=-18, color=SECONDARY)
    point(ax, 4.0, 8.14, "B=4 MHz：8.14 $\\mu$V", dx=8, dy=-24, color=SECONDARY)
    ax.plot([10.0], [12.87], "o", color=SECONDARY, ms=5)
    ax.annotate("B=10 MHz：12.9 $\\mu$V", xy=(10.0, 12.87), xytext=(-8, 6), textcoords="offset points",
                ha="right", fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(4.6, 1.0, "带宽 $\\times$10 $\\to$ 噪声 $\\times\\sqrt{10}$\n4.07 $\\mu$V $\\to$ 12.9 $\\mu$V", fontsize=8.5, color="#333333")
    ax.text(0.25, 10.9,
            "代入：$v_n=\\sqrt{4kTRB}$\n= $\\sqrt{4\\times1.38\\times10^{-23}\\times300\\times1000\\times10^6}$\n$\\approx$ 4.07 $\\mu$V",
            fontsize=9.5, color="#333333",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF4E0", edgecolor=ORANGE, lw=0.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 15)
    ax.set_xlabel("噪声带宽 B (MHz)")
    ax.set_ylabel("热噪声有效值 $v_n$ ($\\mu$V)")
    ax.grid(True, ls="--")
    ax.set_title("R=1 k$\\Omega$、T=300 K：噪声随带宽按平方根增长", fontsize=10)
    return save(fig, "2.13", "noise-thermal-example", output_dir)


def _shot_curve(output_dir: Path | None) -> Path:
    """散粒噪声随偏置电流与带宽按平方根增长（正文 3.2）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    I = np.logspace(-6, -1, 400)
    for B, c, ls, lab in ((1e6, PRIMARY, "-", "B = 1 MHz"), (1e4, SECONDARY, "--", "B = 10 kHz")):
        ax.loglog(I, np.sqrt(2 * Q_ELEC * I * B) * 1e9, color=c, ls=ls, lw=1.8, label=lab)
    point(ax, 1e-3, 17.9, "I=1 mA、B=1 MHz：$i_{sh}$=17.9 nA", dx=-10, dy=20, color=PRIMARY)
    point(ax, 1e-6, 0.566, "I=1 $\\mu$A：0.57 nA", dx=10, dy=-22, color=PRIMARY)
    ax.text(2.5e-6, 150, "电流大 100 倍 $\\to$ 噪声只大 10 倍（$\\sqrt{I}$）", fontsize=9, color="#333333")
    ax.set_xlim(1e-6, 1e-1)
    ax.set_ylim(0.1, 400)
    ax.set_xticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1])
    ax.set_xticklabels(["1 $\\mu$A", "10 $\\mu$A", "100 $\\mu$A", "1 mA", "10 mA", "100 mA"])
    ax.set_yticks([0.1, 1, 10, 100])
    ax.set_yticklabels(["0.1", "1", "10", "100"])
    ax.set_xlabel("直流偏置电流 $I_{DC}$")
    ax.set_ylabel("散粒噪声电流有效值 $i_{sh}$ (nA)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.set_title("散粒噪声电流：随偏置电流和带宽都按平方根增长", fontsize=10)
    return save(fig, "2.13", "noise-shot-curve", output_dir)


def _flicker_alpha(output_dir: Path | None) -> Path:
    """1/f 噪声：指数 alpha 决定低频段的陡峭程度（正文 4.2）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    f = np.logspace(-1, 4, 400)
    for a, c, ls in ((0.8, SKY, "--"), (1.0, PRIMARY, "-"), (1.2, SECONDARY, "-.")):
        ax.loglog(f, f ** (-a), color=c, ls=ls, lw=1.8, label="$\\alpha$ = %.1f" % a)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(1.15, 11, "f = 1 Hz 处归一化", fontsize=8.5, color="#555555")
    ax.text(2.0, 1.6e-4, "$\\alpha$ 越大，低频翘得越高\n频率降 10 倍，谱密度涨 $10^\\alpha$ 倍", fontsize=9, color="#333333")
    ax.set_xlim(0.1, 1e4)
    ax.set_ylim(1e-5, 40)
    ax.set_xticks([0.1, 1, 10, 100, 1e3, 1e4])
    ax.set_xticklabels(["0.1", "1", "10", "100", "1k", "10k"])
    ax.set_yticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10])
    ax.set_yticklabels(["1e-5", "1e-4", "1e-3", "0.01", "0.1", "1", "10"])
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("归一化谱密度 $S_{1/f}/K_f$ (1/Hz)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("闪烁噪声 $S_{1/f}=K_f/f^\\alpha$：通常取 $\\alpha$=1", fontsize=10)
    return save(fig, "2.13", "noise-flicker-alpha", output_dir)


def _bjt_model(output_dir: Path | None) -> Path:
    """BJT 混合 pi 模型上的四个噪声源与等效输入 e_n、i_n（正文 5.1，清单第 1 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=3.9, width_ratios=[1.85, 1.0])

    def bjt(d):
        d += elm.Dot(open=True).at((0, 3.0)).label("B", loc="left")
        d += elm.Line().at((0, 3.0)).right().length(0.4)
        d += elm.Resistor().at((0.4, 3.0)).right().length(1.1).label("$r_b$", loc="top")
        d += elm.SourceV().at((1.5, 3.0)).right().length(1.0).label("$v_{bb}$", loc="top")
        d += elm.Dot().at((2.5, 3.0))
        d += elm.Line().at((2.5, 3.0)).right().to((5.4, 3.0))
        d += elm.Resistor().at((2.6, 3.0)).down().length(1.5).label("$r_{b'e}$", loc="left", ofst=0.3)
        d += elm.Dot().at((4.0, 3.0))
        d += elm.SourceI().at((4.0, 3.0)).down().length(1.5).label("$i_b$", loc="left", ofst=0.3)
        d += elm.SourceI().at((5.4, 3.0)).down().length(1.5).label("$i_{bf}$", loc="left", ofst=0.3)
        d += elm.Line().at((2.6, 1.5)).right().to((8.8, 1.5))
        d += elm.Dot().at((6.3, 1.5))
        d += elm.Line().at((6.3, 1.5)).down().length(0.6)
        d += elm.Dot(open=True).label("E", loc="bottom")
        d += elm.SourceControlledI().at((7.2, 3.0)).down().length(1.5).label("$g_m v_{b'e}$", loc="left", ofst=0.3)
        d += elm.SourceI().at((8.8, 3.0)).down().length(1.5).label("$i_c$", loc="right", ofst=0.3)
        d += elm.Line().at((7.2, 3.0)).to((8.8, 3.0))
        d += elm.Line().at((8.8, 3.0)).right().length(0.5)
        d += elm.Dot(open=True).label("C", loc="right")

    circuit(ax1, bjt, fontsize=9.5)
    ax1.set_ylim(-1.15, 5.2)
    ax1.text(0.2, -0.35, "$v_{bb}$：基极电阻热噪声 $4kTr_bB$    $i_b$：基极散粒 $2qI_BB$", fontsize=8.5, color="#333333")
    ax1.text(0.2, -0.85, "$i_c$：集电极散粒 $2qI_CB$    $i_{bf}$：基极 1/f 闪烁噪声", fontsize=8.5, color="#333333")
    ax1.set_title("混合 $\\pi$ 模型上的四个噪声源", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.plot([0.3, 1.5], [6.4, 6.4], color=PRIMARY, lw=1.4)
    ax2.text(0.3, 6.9, "输入", fontsize=9, ha="left")
    ax2.add_patch(plt_rect(1.5, 5.8, 1.6, 1.2, facecolor="#FCE9D6", edgecolor=ORANGE, lw=1.2))
    ax2.text(2.3, 6.4, "$e_n$", ha="center", va="center", fontsize=11)
    ax2.plot([3.1, 4.4], [6.4, 6.4], color=PRIMARY, lw=1.4)
    ax2.add_patch(plt_rect(4.4, 4.9, 3.8, 3.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax2.text(6.3, 6.4, "无噪声\nBJT 放大器", ha="center", va="center", fontsize=9.5)
    ax2.plot([8.2, 9.5], [6.4, 6.4], color=PRIMARY, lw=1.4)
    ax2.text(9.5, 6.9, "输出", fontsize=9, ha="right")
    ax2.plot([3.1, 3.1], [6.4, 3.2], color=PRIMARY, lw=1.4)
    ax2.text(3.35, 4.6, "$i_n$", fontsize=11, color=PRIMARY)
    ax2.plot([2.6, 3.6], [3.2, 3.2], color=PRIMARY, lw=1.4)
    for w, yy in ((1.0, 2.8), (0.6, 2.4), (0.25, 2.0)):
        ax2.plot([3.1 - w / 2, 3.1 + w / 2], [yy, yy], color=PRIMARY, lw=1.4)
    ax2.text(0.2, 1.0, "四个源折算到输入端：\n一个串联电压源 $e_n$ + 一个并联电流源 $i_n$", fontsize=8.5, color="#333333")
    ax2.set_title("等效输入噪声模型", fontsize=10)
    return save(fig, "2.13", "noise-bjt-model", output_dir)


def _mosfet_model(output_dir: Path | None) -> Path:
    """MOSFET 噪声模型：沟道热噪声、栅电阻热噪声与 1/f 电压噪声（正文 5.2，清单第 2 条）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)

    def mos(d):
        d += elm.Dot(open=True).at((0, 3.0)).label("G", loc="left")
        d += elm.Line().at((0, 3.0)).right().length(0.4)
        d += elm.Resistor().at((0.4, 3.0)).right().length(1.1).label("$R_g$", loc="top")
        d += elm.SourceV().at((1.5, 3.0)).right().length(1.0).label("$v_{ng}$", loc="top")
        d += elm.Dot().at((2.5, 3.0))
        d += elm.Line().at((2.5, 3.0)).right().to((3.6, 3.0))
        d += elm.SourceV().at((3.6, 3.0)).down().length(1.5).label("$v_{nf}$", loc="right", ofst=0.3)
        d += elm.Line().at((3.6, 1.5)).right().to((7.0, 1.5))
        d += elm.Dot().at((4.6, 1.5))
        d += elm.Line().at((4.6, 1.5)).down().length(0.6)
        d += elm.Dot(open=True).label("S", loc="bottom")
        d += elm.SourceControlledI().at((5.6, 3.0)).down().length(1.5).label("$g_m v_{gs}$", loc="left", ofst=0.3)
        d += elm.SourceI().at((7.0, 3.0)).down().length(1.5).label("$i_{nd}$", loc="right", ofst=0.3)
        d += elm.Line().at((5.6, 3.0)).to((8.0, 3.0))
        d += elm.Dot(open=True).at((8.0, 3.0)).label("D", loc="right")

    circuit(ax, mos, fontsize=9.5)
    ax.set_ylim(-1.6, 5.2)
    ax.text(0.2, -0.5, "$i_{nd}$：沟道热噪声 $4kT\\gamma g_m B$（漏源之间）    $v_{ng}$：栅电阻热噪声 $4kTR_gB$",
            fontsize=8.5, color="#333333")
    ax.text(0.2, -1.0, "$v_{nf}$：闪烁噪声 $K_f/(C_{ox}WL)\\cdot 1/f$；1/f 比 BJT 大：沟道在 Si-SiO$_2$ 表面，缺陷多",
            fontsize=8.5, color="#333333")
    ax.set_title("MOSFET 小信号模型上的噪声源", fontsize=10)
    return save(fig, "2.13", "noise-mosfet-model", output_dir)


def _rs_opt(output_dir: Path | None) -> Path:
    """总输出噪声：e_n、i_n·R_s、电阻热噪声与 R_opt（正文 6.2，清单第 3 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    R = np.logspace(2, 6, 500)
    en = 5.0
    iR = 1e-12 * R * 1e9
    th = np.sqrt(4 * K_BOLTZ * 300 * R) * 1e9
    tot = np.sqrt(en ** 2 + iR ** 2)
    ax1.loglog(R, np.full_like(R, en), color=PRIMARY, lw=1.8, label="$e_n$（水平）")
    ax1.loglog(R, iR, color=SECONDARY, lw=1.8, label="$i_n R_s$（线性上升）")
    ax1.loglog(R, th, color=GREEN, lw=1.8, ls="--", label="$\\sqrt{4kTR_s}$（缓慢上升）")
    ax1.loglog(R, tot, color=ORANGE, lw=2.2, label="运放自身合计（平方和开方）")
    ax1.plot([5e3], [7.07], "o", color=ORANGE, ms=6)
    ax1.annotate("$R_{opt}=e_n/i_n$=5 k$\\Omega$\n合计最低 7.07 nV/$\\sqrt{Hz}$", xy=(5e3, 7.07),
                 xytext=(1.8e3, 300), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.set_xlim(100, 1e6)
    ax1.set_ylim(0.5, 3000)
    ax1.set_xlabel("源电阻 $R_s$ ($\\Omega$)")
    ax1.set_ylabel("折算到输入端的噪声密度 (nV/$\\sqrt{Hz}$)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=7)
    ax1.set_title("$e_n$=5 nV/$\\sqrt{Hz}$，$i_n$=1 pA/$\\sqrt{Hz}$", fontsize=9.5)

    nf = 10 * np.log10(1 + (en ** 2 + iR ** 2) / th ** 2)
    ax2.semilogx(R, nf, color=PRIMARY, lw=1.8)
    ax2.plot([5e3], [2.05], "o", color=SECONDARY, ms=6)
    ax2.annotate("最低 NF $\\approx$ 2.0 dB", xy=(5e3, 2.05), xytext=(10, 22), textcoords="offset points",
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(100, 1e6)
    ax2.set_ylim(0, 12)
    ax2.set_xlabel("源电阻 $R_s$ ($\\Omega$)")
    ax2.set_ylabel("噪声系数 NF (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("含源电阻热噪声的噪声系数：最低点就在 $R_{opt}$", fontsize=9.5)
    return save(fig, "2.13", "noise-rs-opt", output_dir)


def _opamp_spec(output_dir: Path | None) -> Path:
    """运放数据手册的两个读数：1 kHz 噪声密度与 0.1~10 Hz 峰峰值（正文 6.3）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    f = np.logspace(-1, 5, 600)
    for name, white, fc, c in (("LT1028", 0.9, 2.0, PRIMARY), ("OP27", 3.0, 3.0, GREEN),
                               ("通用运放", 15.0, 50.0, SECONDARY)):
        ax1.loglog(f, white * np.sqrt(1 + fc / f), color=c, lw=1.8,
                   label="%s（平台 %.1f nV/$\\sqrt{Hz}$）" % (name, white))
    ax1.axvline(1e3, color=GREY, ls="--", lw=1.0)
    ax1.text(1.3e3, 45, "读数①：1 kHz 处\n就是白噪声平台", fontsize=8.5, color="#333333", va="bottom")
    ax1.set_xlim(0.1, 1e5)
    ax1.set_ylim(0.5, 1000)
    ax1.set_xticks([0.1, 1, 10, 100, 1e3, 1e4, 1e5])
    ax1.set_xticklabels(["0.1", "1", "10", "100", "1k", "10k", "100k"])
    ax1.set_xlabel("频率 $f$ (Hz)")
    ax1.set_ylabel("输入噪声密度 $e_n$ (nV/$\\sqrt{Hz}$)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=7)
    ax1.set_title("高频看平台：低噪声运放平台更低", fontsize=10)

    rng = np.random.default_rng(21)
    t = np.linspace(0, 10, 1200)
    drift = np.cumsum(rng.normal(size=t.size))
    drift -= np.linspace(drift[0], drift[-1], t.size)
    y = drift / (drift.max() - drift.min()) * 0.2
    y -= (y.max() + y.min()) / 2
    ax2.plot(t, y, color=PRIMARY, lw=1.2)
    ax2.annotate("", xy=(9.9, y.max()), xytext=(9.9, y.min()),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax2.text(9.5, 0.0, "峰峰值\n约 0.2 $\\mu$V", ha="right", va="center", fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-0.16, 0.16)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("输入噪声电压 ($\\mu$V)")
    ax2.grid(True, ls="--")
    ax2.set_title("读数②：0.1~10 Hz 内的峰峰值", fontsize=10)
    return save(fig, "2.13", "noise-opamp-spec", output_dir)


def _noise_bandwidth(output_dir: Path | None) -> Path:
    """噪声带宽：一阶低通曲线下的面积与砖墙矩形等面积（正文 6.4，清单第 5 条）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    fc = 10.0
    f = np.linspace(0, 3 * fc, 600)
    h2 = 1 / (1 + (f / fc) ** 2)
    ax.plot(f, h2, color=PRIMARY, lw=2.0, label="$|H(f)|^2 = 1/[1+(f/f_c)^2]$")
    ax.fill_between(f, 0, h2, color=PRIMARY, alpha=0.18, lw=0)
    bn = np.pi / 2 * fc
    ax.plot([0, bn, bn], [1, 1, 0], color=ORANGE, ls="--", lw=1.6, label="砖墙等效：宽 $B_n$、高 1")
    ax.plot([fc], [0.5], "o", color=SECONDARY, ms=6)
    ax.annotate("$f_c$=10 kHz：$|H|^2$=0.5（-3 dB）", xy=(fc, 0.5), xytext=(-96, 40),
                textcoords="offset points", fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("$B_n=\\frac{\\pi}{2}f_c$=15.7 kHz\n两块面积相等", xy=(bn, 0.55), xytext=(10, 36),
                textcoords="offset points", fontsize=9, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(0, 3 * fc)
    ax.set_ylim(0, 1.25)
    ax.set_xlabel("频率 (kHz)")
    ax.set_ylabel("噪声功率增益 $|H(f)|^2$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("噪声带宽比 -3 dB 带宽宽 57%：$B_n$=1.57 $f_c$", fontsize=10)
    return save(fig, "2.13", "noise-bandwidth", output_dir)


def _r_opt(output_dir: Path | None) -> Path:
    """噪声最优源阻抗：e_n 水平线与 i_n·R_s 上升线的交点（正文 7.1）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    R = np.logspace(2, 7, 500)
    for name, en, in_, c, ropt_txt in (("BJT 输入级", 3.0, 1e-12, PRIMARY, "3 k$\\Omega$"),
                                       ("FET 输入级", 10.0, 1e-14, GREEN, "1 M$\\Omega$")):
        iR = in_ * R * 1e9
        ax.loglog(R, np.full_like(R, en), color=c, lw=1.8, label="%s：$e_n$=%.0f nV/$\\sqrt{Hz}$" % (name, en))
        ax.loglog(R, iR, color=c, lw=1.8, ls="--", label="%s：$i_n R_s$" % name)
        ropt = en / (in_ * 1e9)
        ax.plot([ropt], [en], "o", color=c, ms=6)
        ax.annotate("%s：$R_{opt}$=%s" % (name, ropt_txt), xy=(ropt, en), xytext=(-10, 26),
                    textcoords="offset points", ha="center", fontsize=8.5, color=c,
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.9))
    ax.set_xlim(100, 1e7)
    ax.set_ylim(1e-3, 1e4)
    ax.set_yticks([1e-3, 1e-2, 0.1, 1, 10, 100, 1e3, 1e4])
    ax.set_yticklabels(["0.001", "0.01", "0.1", "1", "10", "100", "1k", "10k"])
    ax.set_xlabel("信号源阻抗 $R_s$ ($\\Omega$)")
    ax.set_ylabel("折算到输入的噪声密度 (nV/$\\sqrt{Hz}$)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=7.5)
    ax.set_title("电压噪声线与电流噪声线的交点就是 $R_{opt}=e_n/i_n$", fontsize=10)
    return save(fig, "2.13", "noise-r-opt", output_dir)


def _device_pick(output_dir: Path | None) -> Path:
    """低噪声器件选型：BJT 与 FET 的 NF 随源阻抗交叉（正文 7.2）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    R = np.logspace(2, 6, 600)
    th2 = 4 * K_BOLTZ * 300 * R * 1e18
    for name, en, in_, c in (("BJT 输入级（3 nV / 1 pA）", 3.0, 1e-12, PRIMARY),
                             ("FET 输入级（10 nV / 0.01 pA）", 10.0, 1e-14, GREEN)):
        iR = in_ * R * 1e9
        ax.semilogx(R, 10 * np.log10(1 + (en ** 2 + iR ** 2) / th2), color=c, lw=2.0, label=name)
    ax.axvspan(100, 1e3, color="#EAF2F8", lw=0)
    ax.axvspan(1e5, 1e6, color="#E3F1E9", lw=0)
    ax.axvline(1e3, color=GREY, ls=":", lw=1.0)
    ax.axvline(1e5, color=GREY, ls=":", lw=1.0)
    ax.text(1.3e2, 20, "源阻抗 < 1 k$\\Omega$\nBJT 噪声更低", fontsize=9, color=PRIMARY)
    ax.text(1.5e5, 20, "源阻抗 > 100 k$\\Omega$\nFET 噪声更低", fontsize=9, color=GREEN)
    ax.set_xlim(100, 1e6)
    ax.set_ylim(0, 27)
    ax.set_xlabel("信号源阻抗 $R_s$ ($\\Omega$)")
    ax.set_ylabel("噪声系数 NF (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper center", frameon=False, fontsize=8)
    ax.set_title("同一源阻抗下挑 NF 更低的那种器件", fontsize=10)
    return save(fig, "2.13", "noise-device-pick", output_dir)


def _limit_band(output_dir: Path | None) -> Path:
    """限带降噪：把噪声带宽从 1 MHz 压到 15.7 kHz，总噪声降为 1/8（正文 7.3）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    en = 10.0
    B = np.logspace(2, 7, 400)
    ax1.loglog(B, en * np.sqrt(B) * 1e-3, color=PRIMARY, lw=2.0)
    for b0, lab, dx, dy in ((1e6, "B=1 MHz：总噪声 10 $\\mu$V", -10, 18),
                            (np.pi / 2 * 1e4, "B=15.7 kHz：总噪声 1.25 $\\mu$V", 8, -24)):
        v = en * np.sqrt(b0) * 1e-3
        ax1.plot([b0], [v], "o", color=SECONDARY, ms=6)
        ax1.annotate(lab, xy=(b0, v), xytext=(dx, dy), textcoords="offset points", fontsize=8.5,
                     color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(1e2, 1e7)
    ax1.set_ylim(0.5, 40)
    ax1.set_xlabel("噪声等效带宽 B (Hz)")
    ax1.set_ylabel("积分后的总噪声 ($\\mu$V)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("总噪声随带宽按 $\\sqrt{B}$ 增长（$e_n$=10 nV/$\\sqrt{Hz}$）", fontsize=9.5)

    ax2.bar(["不限制带宽\n（1 MHz）", "反馈电阻并 $C_f$\n（$f_c$=10 kHz）"], [10.0, 1.25],
            color=[SKY, PRIMARY], width=0.5)
    for i, v in enumerate([10.0, 1.25]):
        ax2.text(i, v + 0.3, "%.3g $\\mu$V" % v, ha="center", fontsize=9)
    ax2.annotate("降为 1/8", xy=(1, 1.25), xytext=(0.45, 6.2), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_ylabel("总噪声有效值 ($\\mu$V)")
    ax2.set_ylim(0, 12)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("限带最省事：带宽缩到 1/64，噪声降为 1/8", fontsize=9.5)
    return save(fig, "2.13", "noise-limit-band", output_dir)


def _measures(output_dir: Path | None) -> Path:
    """低噪声的其他措施：干扰来源与抑制手段一一对应（正文 7.4）。"""
    nodes = [
        ("s1", "电源纹波", {"fillcolor": "#FCE9D6", "color": ORANGE}),
        ("s2", "空间电磁干扰", {"fillcolor": "#FCE9D6", "color": ORANGE}),
        ("s3", "地环路噪声", {"fillcolor": "#FCE9D6", "color": ORANGE}),
        ("s4", "数字高频串扰", {"fillcolor": "#FCE9D6", "color": ORANGE}),
        ("m1", "电源去耦\n旁路电容 + π 型滤波", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("m2", "屏蔽\n金属屏蔽盒", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("m3", "接地\n星形接地 / 接地平面", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("m4", "PCB 布局\n模拟与数字分区", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("ok", "敏感模拟前端\n噪声更低", {"fillcolor": "#E3F1E9", "color": GREEN}),
    ]
    edges = [("s1", "m1"), ("s2", "m2"), ("s3", "m3"), ("s4", "m4"),
             ("m1", "ok"), ("m2", "ok"), ("m3", "ok"), ("m4", "ok")]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"label": "噪声来源与抑制措施一一对应", "labelloc": "t", "fontsize": "12"},
        clusters=[
            ("src", ["s1", "s2", "s3", "s4"], "干扰来源"),
            ("fix", ["m1", "m2", "m3", "m4"], "抑制措施"),
        ],
    )
    return save_dot(dot, "2.13", "noise-measures", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _spectrum(output_dir),
        _model(output_dir),
        _classify(output_dir),
        _snr_db(output_dir),
        _nf_block(output_dir),
        _friis(output_dir),
        _thermal_origin(output_dir),
        _thermal_vn(output_dir),
        _thermal_equiv(output_dir),
        _thermal_psd(output_dir),
        _thermal_example(output_dir),
        _shot_curve(output_dir),
        _flicker_alpha(output_dir),
        _bjt_model(output_dir),
        _mosfet_model(output_dir),
        _rs_opt(output_dir),
        _opamp_spec(output_dir),
        _noise_bandwidth(output_dir),
        _r_opt(output_dir),
        _device_pick(output_dir),
        _limit_band(output_dir),
        _measures(output_dir),
    ]
