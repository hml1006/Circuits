"""5.22 差错与链路预算：误码率瀑布曲线与链路功率预算。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.22"]


def _q(x):
    from math import erfc, sqrt

    return np.array([0.5 * erfc(v / sqrt(2)) for v in np.atleast_1d(x)])


def _ber_waterfall(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    ebn0_db = np.linspace(0, 22, 500)
    ebn0 = 10 ** (ebn0_db / 10)

    pb_bpsk = _q(np.sqrt(2 * ebn0))
    pb_16qam = (4 / 4) * (1 - 1 / 4) * _q(np.sqrt(3 * 4 / 15 * ebn0))
    pb_64qam = (4 / 6) * (1 - 1 / 8) * _q(np.sqrt(3 * 6 / 63 * ebn0))

    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    ax.semilogy(ebn0_db, pb_bpsk, color=PRIMARY, lw=2.0, label="BPSK / QPSK")
    ax.semilogy(ebn0_db, pb_16qam, color=ACCENT, lw=2.0, label="16-QAM")
    ax.semilogy(ebn0_db, pb_64qam, color=SECONDARY, lw=2.0, label="64-QAM")

    ax.axhline(1e-5, color=OKABE_ITO["grey"], lw=0.9, linestyle="--")
    ax.text(0.4, 1.3e-5, "目标 $P_b=10^{-5}$", fontsize=9, color=OKABE_ITO["grey"])

    def crossing(pb):
        idx = np.argmin(np.abs(np.log10(pb) - np.log10(1e-5)))
        return ebn0_db[idx]

    annotations = [
        (pb_bpsk, PRIMARY, -0.45, 2.2e-5, "right"),
        (pb_16qam, ACCENT, 0.45, 1.4e-4, "left"),
        (pb_64qam, SECONDARY, -0.45, 1.6e-6, "right"),
    ]
    for pb, color, dx, ytext, ha in annotations:
        x0 = crossing(pb)
        ax.plot([x0], [1e-5], "o", ms=5, color=color)
        ax.annotate(
            "%.1f dB" % x0,
            xy=(x0, 1e-5),
            xytext=(x0 + dx, ytext),
            fontsize=8.5,
            color=color,
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color=color, lw=0.8),
        )

    ax.set_xlim(0, 22)
    ax.set_ylim(1e-8, 1)
    ax.set_xlabel("每比特信噪比 $E_b/N_0$ (dB)")
    ax.set_ylabel("误比特率 $P_b$")
    ax.set_title("AWGN 误码率瀑布：阶数越高，门限越右")
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="lower left", frameon=False, fontsize=9)

    fig.tight_layout()
    return save_svg(fig, "5.22", "ber-waterfall", output_dir)


def _link_budget(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    labels = ["发射功率", "+发射\n天线增益", "+接收\n天线增益",
              "-自由空间\n损耗", "-其他损耗", "接收功率"]
    deltas = [20, 10, 10, -100, 0]
    cumulative = [0]
    for d in deltas:
        cumulative.append(cumulative[-1] + d)

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    xs = np.arange(len(labels))
    colors = [PRIMARY, ACCENT, ACCENT, SECONDARY, OKABE_ITO["grey"], PRIMARY]

    for i, d in enumerate(deltas):
        bottom = min(cumulative[i], cumulative[i + 1])
        height = abs(d)
        ax.bar(xs[i], height, bottom=bottom, width=0.58,
               color=colors[i], alpha=0.85)
        ax.text(xs[i], bottom + height + 3,
                ("+%d" % d) if d > 0 else ("%d" % d),
                ha="center", fontsize=9)
        if i < len(deltas) - 1:
            ax.plot([xs[i] + 0.29, xs[i + 1] - 0.29],
                    [cumulative[i + 1], cumulative[i + 1]],
                    color=OKABE_ITO["grey"], lw=0.8, linestyle="--")

    ax.bar(xs[-1], 0.6, bottom=cumulative[-1], width=0.58, color=PRIMARY)
    ax.text(xs[-1], cumulative[-1] + 3, "%d dBm" % cumulative[-1],
            ha="center", fontsize=9)
    for i, v in enumerate(cumulative):
        ax.text(xs[i], v - 5, "%d" % v, ha="center", va="top",
                fontsize=8.5, color=OKABE_ITO["black"])

    ax.axhline(-85, color=SECONDARY, lw=1.3, linestyle="-.")
    ax.text(5.28, -92, "灵敏度 -85 dBm", ha="right", fontsize=9,
            color=SECONDARY)
    ax.annotate("", xy=(4.55, -85), xytext=(4.55, -60),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.4))
    ax.text(4.62, -72, "裕量\n25 dB", fontsize=9, color=ACCENT, va="center")

    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(-110, 55)
    ax.set_ylabel("功率 (dBm)")
    ax.set_title("链路预算：各项增益/损耗逐级相加，余量要覆盖衰落")
    ax.grid(True, axis="y", linestyle="--")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.6)

    fig.tight_layout()
    return save_svg(fig, "5.22", "link-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _ber_waterfall(output_dir),
        _link_budget(output_dir),
        _fspl_distance(output_dir),
        _link_margin_calc(output_dir),
        _ebn0_psd(output_dir),
        _coding_gain(output_dir),
        _fading_scales(output_dir),
        _freq_selective(output_dir),
        _diversity_combining(output_dir),
        _diversity_dims(output_dir),
        _linear_eq(output_dir),
        _dfe_structure(output_dir),
        _reliability_loop(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.22）：链路预算算例、Eb/N0、编码增益、衰落、分集、均衡
# ---------------------------------------------------------------------------

import math

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, flow_nodes, panel_grid, save, timing


def _fspl_distance(output_dir: Path | None = None) -> Path:
    """自由空间损耗随距离变化（2.4 GHz 与 5 GHz），对应 1.1 的对数式。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    d_km = np.logspace(-1, 2, 400)
    l24 = 92.45 + 20 * np.log10(2.4) + 20 * np.log10(d_km)
    l50 = 92.45 + 20 * np.log10(5.0) + 20 * np.log10(d_km)
    ax.semilogx(d_km, l24, color=PRIMARY, lw=2.0, label="2.4 GHz")
    ax.semilogx(d_km, l50, color=SECONDARY, lw=1.8, ls="--", label="5 GHz（整体高约 6.4 dB）")
    for d, off in ((0.1, (24, -14)), (1.0, (0, -18)), (10.0, (0, -18))):
        y = 92.45 + 20 * np.log10(2.4) + 20 * np.log10(d)
        ax.plot([d], [y], "o", color=PRIMARY, ms=6)
        ax.annotate("%.0f dB" % round(y), xy=(d, y), xytext=off, textcoords="offset points",
                    ha="center", fontsize=9, color=PRIMARY)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(1.1, 63, "算例：1 km 处约 100 dB", fontsize=9, color="#333333")
    ax.text(0.13, 132, "距离每乘 10，损耗加 20 dB\n频率每乘 10，损耗也加 20 dB", fontsize=9, color="#333333")
    import matplotlib.ticker as mticker

    ax.set_xticks([0.1, 0.3, 1, 3, 10, 30, 100])
    ax.set_xticklabels(["0.1", "0.3", "1", "3", "10", "30", "100"])
    ax.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax.set_xlim(0.1, 100)
    ax.set_ylim(60, 145)
    ax.set_xlabel("距离 d (km，对数刻度)")
    ax.set_ylabel("自由空间损耗 $L_{FS}$ (dB)")
    ax.set_title("自由空间损耗：1 km、2.4 GHz 约 100 dB", fontsize=10.5)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    return save(fig, "5.22", "fspl-distance", output_dir)


def _link_margin_calc(output_dir: Path | None = None) -> Path:
    """算一遍：灵敏度账 -174+73+6+10=-85 dBm，接收功率 -60 dBm，裕量 25 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)

    bars = [
        ("热噪声底\n-174 dBm/Hz", -178, -174, GREY, "-174"),
        ("带宽 20 MHz\n+73 dB", -174, -101, SKY, "+73"),
        ("噪声系数\n+6 dB", -101, -95, ORANGE, "+6"),
        ("所需信噪比\n+10 dB", -95, -85, ACCENT, "+10"),
    ]
    for i, (name, lo, hi, c, lab) in enumerate(bars):
        ax1.bar(i, hi - lo, bottom=lo, width=0.58, color=c, alpha=0.85)
        ax1.text(i, hi + 1.5, lab, ha="center", va="bottom", fontsize=8.5, color="#333333")
    ax1.axhline(-85, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(-0.45, -82, "灵敏度 -85 dBm", ha="left", va="bottom", fontsize=8.5, color=SECONDARY)
    ax1.set_xticks(np.arange(len(bars)))
    ax1.set_xticklabels([b[0] for b in bars], fontsize=8)
    ax1.set_ylim(-185, -68)
    ax1.set_ylabel("功率 (dBm)")
    ax1.set_title("灵敏度账：四项相加得 -85 dBm", fontsize=10)
    ax1.grid(True, axis="y", ls="--")

    ax2.axhline(0, color=GREY, lw=1.0)
    for v in (-100, -90, -80, -70, -60, -50, -40):
        ax2.plot([v, v], [-0.06, 0.06], color=GREY, lw=0.8)
    ax2.plot([-85], [0], "o", color=SECONDARY, ms=8)
    ax2.plot([-60], [0], "o", color=PRIMARY, ms=8)
    ax2.annotate("", xy=(-60, 0.5), xytext=(-85, 0.5),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax2.text(-72.5, 0.60, "裕量 25 dB", ha="center", fontsize=9.5, color=ORANGE)
    ax2.text(-85, -0.28, "灵敏度\n-85 dBm", ha="center", va="top", fontsize=8.5, color=SECONDARY)
    ax2.text(-60, -0.28, "接收功率\n-60 dBm", ha="center", va="top", fontsize=8.5, color=PRIMARY)
    ax2.text(-70, 0.98, "$P_r = 20 + 10 + 10 - 100 = -60$ dBm", ha="center", fontsize=9, color="#333333")
    ax2.text(-70, -0.98, "灵敏度 = -174 + 73 + 6 + 10 = -85 dBm", ha="center", fontsize=9, color="#333333")
    ax2.set_xlim(-103, -37)
    ax2.set_ylim(-1.25, 1.35)
    ax2.set_yticks([])
    ax2.set_xlabel("功率 (dBm)")
    ax2.set_title("两本账相减：20 dBm 发射，1 km 后余 25 dB", fontsize=10)
    for spine in ("left", "top", "right"):
        ax2.spines[spine].set_visible(False)
    return save(fig, "5.22", "link-margin-calc", output_dir)


def _ebn0_psd(output_dir: Path | None = None) -> Path:
    """Eb/N0 的几何含义：信号功率摊在带宽 B 上；同一 C/N 下速率越高每比特能量越低。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)

    ax1.add_patch(mp.Rectangle((0, 0), 1.0, 10, facecolor=PRIMARY, alpha=0.18, edgecolor=PRIMARY, lw=1.4))
    ax1.text(0.5, 5.2, "信号功率 C\n摊在带宽 B 上", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax1.plot([0, 1.3], [1, 1], color=SECONDARY, lw=2.0)
    ax1.fill_between([0, 1.0], 0, 1, color=SECONDARY, alpha=0.25, lw=0)
    ax1.text(1.06, 1.25, "噪声谱密度 $N_0$\n（每赫兹底噪）", fontsize=8.5, color=SECONDARY, va="bottom")
    ax1.annotate("噪声总功率 $N=N_0 B$", xy=(0.25, 0.55), xytext=(0.12, 2.4), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("", xy=(1.0, -0.6), xytext=(0.0, -0.6), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax1.text(0.5, -1.05, "带宽 B", ha="center", fontsize=9)
    ax1.set_xlim(-0.08, 1.42)
    ax1.set_ylim(-1.5, 11.5)
    ax1.set_xlabel("频率")
    ax1.set_ylabel("功率谱密度（相对值）")
    ax1.set_title("信号功率 C 与噪声底 N0：$E_b=C/R_b$，$N_0=N/B$", fontsize=9.5)

    rb = np.logspace(0, 3, 300)
    cn = 35.0  # 由算一遍：P_r=-60 dBm，N=-174+73+6=-95 dBm
    ebn0 = cn + 10 * np.log10(20.0 / rb)
    ax2.semilogx(rb, ebn0, color=PRIMARY, lw=2.0)
    ax2.axhline(9.6, color=SECONDARY, ls="--", lw=1.1)
    ax2.text(1.05, 10.8, "BPSK 目标 $P_b=10^{-5}$ 约需 9.6 dB", fontsize=8.5, color=SECONDARY)
    ax2.plot([20], [35], "o", color=ACCENT, ms=6)
    ax2.annotate("$R_b$=20 Mbps：35 dB\n($B/R_b$=1)", xy=(20, 35), xytext=(1.5, 29), fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.plot([100], [28], "o", color=ORANGE, ms=6)
    ax2.annotate("$R_b$=100 Mbps：28 dB\n速率 x5，每比特能量降 7 dB", xy=(100, 28), xytext=(22, 16),
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(5, 50)
    ax2.set_xlabel("比特率 $R_b$ (Mbps，对数刻度)")
    ax2.set_ylabel("$E_b/N_0$ (dB)")
    ax2.set_title("C/N=35 dB、B=20 MHz：速率越高每比特能量越低", fontsize=9.5)
    ax2.grid(True, which="both", ls="--")
    return save(fig, "5.22", "ebn0-psd", output_dir)


def _coding_gain(output_dir: Path | None = None) -> Path:
    """编码增益：同一 P_b 下编码前后所需 Eb/N0 的水平差（1/2 码率示意，约 4.5 dB）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    x = np.linspace(0, 13, 500)
    ebn0 = 10 ** (x / 10)
    pb_raw = _q(np.sqrt(2 * ebn0))
    gain_db = 4.5
    pb_coded = _q(np.sqrt(2 * ebn0 * 10 ** (gain_db / 10)))
    ax.semilogy(x, pb_raw, color=PRIMARY, lw=2.0, label="未编码 BPSK")
    ax.semilogy(x, pb_coded, color=ACCENT, lw=2.0, label="编码后（1/2 码率，示意）")
    target = 1e-5
    x_raw = float(np.interp(np.log10(target), np.log10(pb_raw[::-1]), x[::-1]))
    x_coded = float(np.interp(np.log10(target), np.log10(pb_coded[::-1]), x[::-1]))
    ax.axhline(target, color=GREY, ls="--", lw=0.9)
    ax.text(0.3, 1.4e-5, "目标 $P_b$ = 1e-5", fontsize=9, color="#555555")
    for xv, c in ((x_raw, PRIMARY), (x_coded, ACCENT)):
        ax.plot([xv], [target], "o", color=c, ms=6)
    ax.annotate("", xy=(x_raw, 4e-6), xytext=(x_coded, 4e-6),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text((x_raw + x_coded) / 2, 2.2e-6, "编码增益约 %.1f dB" % (x_raw - x_coded),
            ha="center", fontsize=9, color=ORANGE)
    ax.annotate("%.1f dB" % x_raw, xy=(x_raw, target), xytext=(8, 10), textcoords="offset points",
                fontsize=8.5, color=PRIMARY, ha="left")
    ax.annotate("%.1f dB" % x_coded, xy=(x_coded, target), xytext=(8, 10), textcoords="offset points",
                fontsize=8.5, color=ACCENT, ha="left")
    ax.text(0.35, 4e-7, "代价：码率 1/2 表示 1 个信息比特配 1 个校验比特\n同样信息速率需要约 2 倍带宽，或同样带宽下速率减半",
            fontsize=8.5, color="#333333")
    import matplotlib.ticker as mticker

    ax.yaxis.set_major_locator(mticker.LogLocator(base=10, numticks=8))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: "1e%d" % round(np.log10(v))))
    ax.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax.set_xlim(0, 13)
    ax.set_ylim(1e-7, 1)
    ax.set_xlabel("每比特信噪比 $E_b/N_0$ (dB)")
    ax.set_ylabel("误比特率 $P_b$")
    ax.set_title("编码增益：曲线整体左移，同一误码率少花几 dB", fontsize=10.5)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    return save(fig, "5.22", "coding-gain", output_dir)


def _fading_scales(output_dir: Path | None = None) -> Path:
    """大尺度路径损耗 + 阴影慢起伏 + 小尺度瑞利快衰落；右侧瑞利/莱斯 PDF。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.7, width_ratios=[1.25, 1.0])
    rng = np.random.default_rng(7)
    d = np.logspace(1, 3, 1600)
    path = -30 - 20 * np.log10(d / 10.0)
    shadow = 4.0 * np.sin(2 * np.pi * np.log10(d) * 1.5) + 2.0 * np.sin(2 * np.pi * np.log10(d) * 3.1 + 0.7)
    fast = 10 * np.log10(rng.rayleigh(1.0, len(d)) ** 2 / 2.0)
    fast = np.clip(fast, -30, 10)
    ax1.semilogx(d, path, color=PRIMARY, lw=2.0, label="大尺度路径损耗（斜率 -20 dB/十倍距离）")
    ax1.semilogx(d, path + shadow, color=SKY, lw=1.5, label="阴影衰落（慢起伏，约 4 dB）")
    ax1.semilogx(d, path + shadow + fast, color=SECONDARY, lw=0.7, alpha=0.85, label="小尺度快衰落（瑞利，锯齿）")
    ax1.set_xlim(10, 1000)
    ax1.set_ylim(-110, 0)
    ax1.set_xlabel("距离 d (m，对数刻度)")
    ax1.set_ylabel("接收功率（相对 dB）")
    ax1.set_title("三种尺度的衰落叠在一起", fontsize=10)
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=7.5)

    r = np.linspace(0.01, 6.5, 600)
    sigma = 1.0
    rayleigh = r / sigma**2 * np.exp(-r**2 / (2 * sigma**2))
    ax2.plot(r, rayleigh, color=PRIMARY, lw=2.0, label="瑞利（K=0，无直达）")
    for k_db, c in ((3, SKY), (10, ACCENT)):
        k = 10 ** (k_db / 10)
        a = np.sqrt(2 * k) * sigma
        rice = r / sigma**2 * np.exp(-(r**2 + a**2) / (2 * sigma**2)) * np.i0(a * r / sigma**2)
        ax2.plot(r, rice, color=c, lw=1.6, label="莱斯 K=%d dB" % k_db)
    ax2.set_xlim(0, 6.5)
    ax2.set_ylim(0, 1.0)
    ax2.set_xlabel("接收幅度 r（归一化，$\\sigma=1$）")
    ax2.set_ylabel("概率密度")
    ax2.set_title("瑞利 / 莱斯：K 越大越集中", fontsize=10)
    ax2.text(0.25, 0.80, "K = $A^2/(2\\sigma^2)$\nK 越大，深衰落越少", fontsize=8.5, color="#333333")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "5.22", "fading-scales", output_dir)


def _freq_selective(output_dir: Path | None = None) -> Path:
    """信道频响起伏与相干带宽：窄带整体同衰（平坦），宽带部分陷落（频选）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    f = np.linspace(0, 30, 1500)
    taps = [(0.0, 1.0), (50e-9, 0.6 * np.exp(1j * 2.0)), (100e-9, 0.5 * np.exp(1j * 0.6))]
    h = sum(a * np.exp(-2j * np.pi * f * 1e6 * tau) for tau, a in taps)
    h_db = 20 * np.log10(np.abs(h) / np.sqrt(sum(abs(a) ** 2 for _, a in taps)))
    for ax in (ax1, ax2):
        ax.plot(f, h_db, color=GREY, lw=1.3)
        ax.axhline(0, color=GREY, lw=0.5, ls=":")
        ax.set_xlim(0, 30)
        ax.set_ylim(-35, 13)
        ax.set_xlabel("频率 (MHz)")
        ax.set_ylabel("$|H(f)|$ (dB)")
        ax.grid(True, ls="--")

    ax1.axvspan(14.5, 15.5, color=GREEN, alpha=0.45, lw=0)
    ax1.text(15.0, 9.5, "窄带 B=1 MHz", ha="center", fontsize=8.5, color=GREEN)
    y15 = float(np.interp(15.0, f, h_db))
    ax1.annotate("整个信号落在\n同一个增益上\n（平坦衰落）", xy=(15.0, y15), xytext=(1.5, -27),
                 fontsize=8.5, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax1.set_title("B 远小于 $B_c$：整体一起起伏（平坦）", fontsize=9.5)

    ax2.axvspan(5.0, 25.0, color=ORANGE, alpha=0.14, lw=0)
    subs = np.linspace(5.625, 24.375, 16)
    gains = np.interp(subs, f, h_db)
    ax2.plot(subs, gains, "o", ms=4, color=PRIMARY)
    kmin = int(np.argmin(gains))
    ax2.text(15.0, 9.5, "宽带 B=20 MHz（16 个 OFDM 子载波）", ha="center", fontsize=8.5, color=ORANGE)
    ax2.annotate("有的子载波落在深陷里\n（频率选择性衰落）", xy=(subs[kmin], gains[kmin]),
                 xytext=(15.5, -29), fontsize=8.5, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.set_title("B 大于 $B_c$：不同频率衰得不一样（频选）", fontsize=9.5)
    fig.suptitle("相干带宽 $B_c \\approx 1/\\tau$：时延扩展 100 ns 时 $B_c \\approx$ 10 MHz", fontsize=10.5)
    return save(fig, "5.22", "freq-selective", output_dir)


def _diversity_combining(output_dir: Path | None = None) -> Path:
    """分集合并框图（SC/MRC/EGC）与瑞利衰落下的 BER 对比（L=1/2/3）。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.4, height=2.9)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    for i in range(3):
        y = 3.55 - i * 1.05
        ax1.annotate("", xy=(1.35, y), xytext=(0.15, y), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
        ax1.text(0.15, y + 0.28, "天线 %d" % (i + 1), fontsize=8.5, color=PRIMARY)
        ax1.add_patch(mp.FancyBboxPatch((1.35, y - 0.27), 1.5, 0.54, boxstyle="round,pad=0.02",
                                        facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax1.text(2.1, y, "支路 %d：$\\mathrm{SNR}_%d$" % (i + 1, i + 1), ha="center", va="center", fontsize=8.5)
        ax1.annotate("", xy=(3.6, y), xytext=(2.9, y), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax1.add_patch(mp.FancyBboxPatch((3.6, 1.15), 2.3, 3.05, boxstyle="round,pad=0.04",
                                    facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(4.75, 3.85, "合并器", ha="center", fontsize=10, color=ORANGE)
    ax1.text(4.75, 3.35, "SC：选最大支路", ha="center", fontsize=8.2)
    ax1.text(4.75, 2.85, "MRC：$w_i \\propto \\mathrm{SNR}_i$", ha="center", fontsize=8.2)
    ax1.text(4.75, 2.35, "EGC：$w_i = 1$ 等权", ha="center", fontsize=8.2)
    ax1.text(4.75, 1.65, "MRC 输出 SNR 最高", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.annotate("", xy=(6.95, 2.6), xytext=(5.95, 2.6), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax1.add_patch(mp.FancyBboxPatch((6.95, 2.32), 1.5, 0.56, boxstyle="round,pad=0.02",
                                    facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    ax1.text(7.7, 2.6, "解调判决", ha="center", va="center", fontsize=8.5)
    ax1.text(8.8, 2.6, "$\\hat{a}_k$", ha="center", va="center", fontsize=10)
    ax1.text(4.75, 0.35, "三支路必须独立衰落；MRC 输出 SNR 等于各支路 SNR 之和",
             ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("三支路分集接收：SC / MRC / EGC 合并方式", fontsize=10)

    x = np.linspace(0, 35, 400)
    gamma = 10 ** (x / 10)
    mu = np.sqrt(gamma / (1 + gamma))
    ax2.axhline(1e-3, color=GREY, ls="--", lw=0.9)
    ax2.text(0.5, 1.3e-3, "目标 $P_b$ = 1e-3", fontsize=8.5, color="#555555")
    offs = {1: (0, 10), 2: (-14, 10), 3: (-14, 10)}
    for L, c in zip((1, 2, 3), (PRIMARY, ACCENT, ORANGE)):
        pb = np.zeros_like(gamma)
        for k in range(L):
            pb += math.comb(L - 1 + k, k) * ((1 + mu) / 2) ** k
        pb *= ((1 - mu) / 2) ** L
        ax2.semilogy(x, pb, color=c, lw=1.8, label="L=%d 条独立支路" % L)
        xc = float(np.interp(np.log10(1e-3), np.log10(pb[::-1]), x[::-1]))
        ax2.plot([xc], [1e-3], "o", color=c, ms=5)
        ax2.annotate("%.1f dB" % xc, xy=(xc, 1e-3), xytext=offs[L], textcoords="offset points",
                     ha="center", fontsize=8.5, color=c)
    import matplotlib.ticker as mticker

    ax2.yaxis.set_major_locator(mticker.LogLocator(base=10, numticks=8))
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: "1e%d" % round(np.log10(v))))
    ax2.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlim(0, 35)
    ax2.set_ylim(1e-5, 0.5)
    ax2.set_xlabel("每支路平均 $E_b/N_0$ (dB)")
    ax2.set_ylabel("误比特率 $P_b$")
    ax2.set_title("瑞利衰落 + BPSK：分集阶数越高，曲线越左移", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8.5)
    return save(fig, "5.22", "diversity-combining", output_dir)


def _diversity_dims(output_dir: Path | None = None) -> Path:
    """分集四个维度：空间、时间、频率、极化。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(4, ncols=2, width=4.4, height=2.9)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.plot([1.3], [3.0], "o", color=PRIMARY, ms=8)
    ax.text(1.3, 3.55, "发射", ha="center", fontsize=8.5)
    for yy in (4.5, 1.5):
        ax.plot([8.4], [yy], "o", color=ACCENT, ms=8)
        ax.annotate("", xy=(8.15, yy), xytext=(1.65, 3.0),
                    arrowprops=dict(arrowstyle="->", color=SKY, lw=1.1, ls="--"))
    ax.annotate("", xy=(9.1, 1.2), xytext=(9.1, 4.8),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(9.3, 3.0, "间距\n足够", fontsize=8, color=ORANGE, va="center")
    ax.text(4.6, 0.4, "空间分集：多天线相隔多个波长，衰落独立", ha="center", fontsize=8.3)
    ax.set_title("空间分集", fontsize=9.5)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    for xpos in (0.6, 1.35, 2.1):
        ax.add_patch(mp.Rectangle((xpos, 4.0), 0.6, 0.65, facecolor=PRIMARY, alpha=0.35, edgecolor=PRIMARY))
        ax.text(xpos + 0.3, 4.32, "A", ha="center", va="center", fontsize=9)
    ax.add_patch(mp.Rectangle((0.5, 3.85), 2.35, 0.95, facecolor=SECONDARY, alpha=0.14,
                              edgecolor=SECONDARY, lw=0.8, ls="--"))
    ax.text(5.6, 4.32, "直接重复：一次深衰落全丢", ha="center", va="center", fontsize=8.2, color=SECONDARY)
    for xpos in (0.6, 2.7, 4.8):
        ax.add_patch(mp.Rectangle((xpos, 2.0), 0.6, 0.65, facecolor=ACCENT, alpha=0.35, edgecolor=ACCENT))
        ax.text(xpos + 0.3, 2.32, "A", ha="center", va="center", fontsize=9)
    ax.add_patch(mp.Rectangle((0.5, 1.85), 0.8, 0.95, facecolor=SECONDARY, alpha=0.14,
                              edgecolor=SECONDARY, lw=0.8, ls="--"))
    ax.text(7.3, 2.32, "只打掉一份，可恢复", ha="center", va="center", fontsize=8.2, color=ACCENT)
    ax.text(5.0, 0.5, "时间分集：交织 + 编码把突发衰落摊开", ha="center", fontsize=8.3)
    ax.set_title("时间分集", fontsize=9.5)

    ax = axes[2]
    f = np.linspace(0, 1, 300)
    h_db = -8 * np.exp(-((f - 0.45) / 0.06) ** 2)
    ax.plot(f, h_db, color=GREY, lw=1.4)
    for xf, c in ((0.2, PRIMARY), (0.45, SECONDARY), (0.78, PRIMARY)):
        ax.plot([xf], [-8 * np.exp(-((xf - 0.45) / 0.06) ** 2)], "o", color=c, ms=7)
    ax.text(0.45, 1.2, "f2 落进深陷", ha="center", fontsize=8, color=SECONDARY)
    ax.text(0.5, -10.5, "频率分集：多载波 / 多频段重复传，\n不会所有频率同时深衰落", ha="center", fontsize=8.3)
    ax.set_xlim(0, 1)
    ax.set_ylim(-11, 3.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("频率分集", fontsize=9.5)
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)

    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.plot([1.2], [3.0], "o", color=PRIMARY, ms=8)
    ax.text(1.2, 3.55, "发射", ha="center", fontsize=8.5)
    ax.annotate("", xy=(8.4, 4.2), xytext=(1.6, 3.0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax.annotate("", xy=(8.4, 1.8), xytext=(1.6, 3.0),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6))
    ax.text(8.5, 4.3, "水平极化 H", fontsize=8.2, color=PRIMARY, va="bottom")
    ax.text(8.5, 1.7, "垂直极化 V", fontsize=8.2, color=ACCENT, va="top")
    ax.text(4.8, 0.5, "极化分集：两种正交极化去相关，各收一路", ha="center", fontsize=8.3)
    ax.set_title("极化分集", fontsize=9.5)
    return save(fig, "5.22", "diversity-dims", output_dir)


def _linear_eq(output_dir: Path | None = None) -> Path:
    """线性均衡：抽头延迟线结构 + 深陷处补偿会同时放大噪声。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.annotate("", xy=(0.95, 4.4), xytext=(0.1, 4.4), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax1.text(0.1, 4.75, "$y_k$", fontsize=10)
    ax1.plot([0.95, 8.2], [4.4, 4.4], color="#333333", lw=1.2)
    for x0 in (2.1, 4.2, 6.3):
        ax1.add_patch(mp.Rectangle((x0, 4.05), 0.9, 0.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax1.text(x0 + 0.45, 4.4, "$z^{-1}$", ha="center", va="center", fontsize=8.5)
    taps = [0.8, 3.3, 5.4, 7.5]
    for i, xt in enumerate(taps):
        ax1.plot([xt], [4.4], "o", color=PRIMARY, ms=4)
        ax1.annotate("", xy=(xt, 2.95), xytext=(xt, 4.3), arrowprops=dict(arrowstyle="->", color=SKY, lw=1.0))
        ax1.add_patch(mp.Rectangle((xt - 0.42, 2.2), 0.84, 0.7, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
        ax1.text(xt, 2.55, "$w_%d$" % i, ha="center", va="center", fontsize=9)
        ax1.annotate("", xy=(4.9, 1.05), xytext=(xt, 2.2), arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    ax1.add_patch(mp.Circle((4.9, 0.9), 0.32, facecolor="#FFFFFF", edgecolor="#333333", lw=1.2))
    ax1.text(4.9, 0.9, "$\\Sigma$", ha="center", va="center", fontsize=10)
    ax1.annotate("", xy=(6.9, 0.9), xytext=(5.25, 0.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax1.text(7.0, 0.9, "$\\hat{a}_k$", va="center", fontsize=10)
    ax1.text(4.9, 5.35, "抽头延迟线：每延迟一拍取一个样本，乘权重 $w_i$ 后求和", ha="center", fontsize=8.5)
    ax1.text(4.9, 5.8, "线性均衡器结构", ha="center", fontsize=10)
    ax1.text(2.0, 0.35, "输出 $\\hat{a}_k = \\sum_i w_i\\, y_{k-i}$", ha="center", fontsize=9, color=PRIMARY)

    f = np.linspace(0, 1, 400)
    h_db = -10 * np.exp(-((f - 0.45) / 0.07) ** 2)
    ax2.plot(f, h_db, color=PRIMARY, lw=2.0, label="信道 $|H(f)|$（深陷 10 dB）")
    ax2.plot(f, -h_db, color=SECONDARY, lw=2.0, ls="--", label="线性均衡 $1/H(f)$ 的补偿")
    ax2.fill_between(f, 0, -h_db, where=-h_db > 3, color=ORANGE, alpha=0.25, lw=0)
    ax2.text(0.45, 13.2, "陷波处补偿 10 dB\n噪声也被抬高 10 dB", ha="center", fontsize=8.5, color=ORANGE)
    ax2.axhline(0, color=GREY, lw=0.7)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-13, 17.5)
    ax2.set_xlabel("归一化频率 f")
    ax2.set_ylabel("增益 / 衰减 (dB)")
    ax2.set_title("线性均衡的代价：放大信号也放大噪声", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.8)
    return save(fig, "5.22", "linear-equalizer", output_dir)


def _dfe_structure(output_dir: Path | None = None) -> Path:
    """DFE 结构（前馈 + 反馈 + 判决）与误差传播示意。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.4, height=2.9)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    ax1.annotate("", xy=(1.2, 3.9), xytext=(0.1, 3.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax1.text(0.15, 4.25, "$y_k$", fontsize=10)
    ax1.add_patch(mp.FancyBboxPatch((1.2, 3.5), 1.8, 0.8, boxstyle="round,pad=0.03",
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax1.text(2.1, 3.9, "前馈滤波器 $w_i$", ha="center", va="center", fontsize=8.8)
    ax1.annotate("", xy=(3.9, 3.9), xytext=(3.0, 3.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax1.add_patch(mp.Circle((4.2, 3.9), 0.3, facecolor="#FFFFFF", edgecolor="#333333", lw=1.2))
    ax1.text(4.2, 3.9, "$+$", ha="center", va="center", fontsize=11)
    ax1.annotate("", xy=(5.7, 3.9), xytext=(4.5, 3.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax1.add_patch(mp.FancyBboxPatch((5.7, 3.5), 1.5, 0.8, boxstyle="round,pad=0.03",
                                    facecolor="#E8F5EE", edgecolor=GREEN, lw=1.1))
    ax1.text(6.45, 3.9, "判决器", ha="center", va="center", fontsize=8.8)
    ax1.annotate("", xy=(8.1, 3.9), xytext=(7.2, 3.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax1.text(8.2, 3.9, "$\\hat{a}_k$", va="center", fontsize=10)
    ax1.plot([7.65, 7.65], [3.9, 1.6], color=SECONDARY, lw=1.3, ls="--")
    ax1.annotate("", xy=(5.7, 1.6), xytext=(7.65, 1.6), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3, ls="--"))
    ax1.add_patch(mp.FancyBboxPatch((3.9, 1.2), 1.8, 0.8, boxstyle="round,pad=0.03",
                                    facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.1))
    ax1.text(4.8, 1.6, "反馈滤波器 $b_j$", ha="center", va="center", fontsize=8.8)
    ax1.annotate("", xy=(4.25, 3.55), xytext=(4.6, 2.0), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(4.05, 2.75, "$-$", fontsize=12, color=ORANGE)
    ax1.text(2.1, 2.75, "前馈：消前向 ISI", ha="center", fontsize=8.3, color=PRIMARY)
    ax1.text(0.3, 1.6, "反馈：减掉已判决符号的尾随 ISI", fontsize=8.3, color=ORANGE)
    ax1.text(6.6, 0.65, "红色虚线是误差传播路径：前一个判错，反馈把错误带进下一个",
             fontsize=8.3, color=SECONDARY)
    ax1.text(1.5, 0.65, "DFE = 前馈 + 反馈", fontsize=9, color="#333333")
    ax1.set_title("判决反馈均衡（DFE）：用已判决符号抵消尾随 ISI", fontsize=10)

    timing(ax2, [
        {"name": "发送 $a_k$", "kind": "bits", "t0": 0, "dt": 1, "seq": "10110101"},
        {"name": "判决 $\\hat a_k$", "kind": "bits", "t0": 0, "dt": 1, "seq": "10001101",
         "xlabel": "符号序号 k"},
    ], t_max=8, marks=[(2.5, "首次误判"), (4.5, "被反馈带错"), (5.5, "恢复正确")])
    ax2.set_title("误差传播：一次误判经反馈带出后续错误，之后恢复", fontsize=10)
    return save(fig, "5.22", "dfe-structure", output_dir)


def _reliability_loop(output_dir: Path | None = None) -> Path:
    """无线链路可靠性设计闭环：预算 -> Eb/N0 -> 门限比较 -> 分集/均衡 -> 重新核算。"""
    nodes = flow_nodes([
        ("s0", "1 链路预算\n算 Pr 与 C/N", "start"),
        ("s1", "2 换算 Eb/N0\n(C/N)(B/Rb)", "box"),
        ("s2", "3 对照目标 BER\n所需 Eb/N0 门限", "box"),
        ("d0", "裕量够吗？\n（含衰落余量）", "decision"),
        ("s3", "4 分集 + 交织\n抗小尺度深衰落", "box"),
        ("s4", "5 均衡 / OFDM 消 ISI\nAGC 稳定电平", "box"),
        ("s5", "实际 Eb/N0 高于门限\n满足 BER 指标", "end"),
    ])
    edges = [
        ("s0", "s1"),
        ("s1", "s2"),
        ("s2", "d0"),
        ("d0", "s5", "够"),
        ("d0", "s3", "不够"),
        ("s3", "s4"),
        ("s4", "s1", "重新核算", {"style": "dashed"}),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.42", "nodesep": "0.3"})
    return save_dot(dot, "5.22", "reliability-loop", output_dir)
