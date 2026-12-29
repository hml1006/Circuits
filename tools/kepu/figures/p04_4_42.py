"""4.42 ΣΔ ADC 与 DAC：噪声整形曲线与分段电流舵 DAC 架构。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.42"]

DAC_DOT = r"""
digraph dac {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  code  [label="12 位码字\nD[11:0]"];
  split [label="分段译码", fillcolor="#FFF4E0", color="#D55E00"];
  therm [label="高 6 位\n温度计译码"];
  bin   [label="低 6 位\n二进制"];
  tcell [label="63 个单位电流源\n+ 差分开关"];
  bcell [label="二进制加权电流源\n1,2,4,…,32 I_u"];
  out   [label="差分电流输出\nI_out / I_outB", fillcolor="#E8F5EE", color="#009E73"];

  code -> split;
  split -> therm -> tcell -> out;
  split -> bin -> bcell -> out;
}
"""


def _noise_shaping(output_dir: Path | None) -> Path:
    """一、二、三阶 NTF 的幅频：低频挖坑，高频堆山。"""
    plt = setup_matplotlib()

    osr = 64
    f = np.logspace(-4, np.log10(0.5), 1200)
    fig, ax = plt.subplots(figsize=(7.0, 4.4))

    colors = [PRIMARY, SECONDARY, ACCENT]
    for order, color in zip((1, 2, 3), colors):
        ntf_db = 20 * order * np.log10(2 * np.sin(np.pi * f))
        ax.plot(f, ntf_db, color=color, label=f"{order} 阶 NTF")

    f_b = 1 / (2 * osr)
    ax.axvspan(1e-4, f_b, color=OKABE_ITO["yellow"], alpha=0.35)
    ax.axvline(f_b, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.text(f_b * 1.1, -57, "信号带边界\n$f_B=f_s/128$", fontsize=9, color="#555555")
    ax.text(1.2e-3, -20, "带内：阶数越高，坑越深", fontsize=9.5, color="#333333")
    ax.text(0.04, 13, "带外：噪声被抬高\n再交给抽取滤波器", fontsize=9.5, color="#333333")

    ax.set_xscale("log")
    ax.set_xlim(1e-4, 0.5)
    ax.set_ylim(-60, 25)
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("$|NTF|$ (dB)")
    ax.set_title("ΣΔ 噪声整形：把量化噪声从低频搬到高频")
    ax.grid(True, which="both", linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "4.42", "sigma-delta-noise-shaping", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.42）：过采样、线性化模型、MASH、抽取链与 DAC 非理想
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, YELLOW, circuit, dot_graph, panel_grid, save


def _box(ax, cx, cy, w, h, text, face="#EAF2F8", edge=PRIMARY, fs=8.8, lw=1.3):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face, edgecolor=edge, lw=lw))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#222222")


def _arr(ax, x0, y0, x1, y1, color="#333333", lw=1.1, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="->", color=color, lw=lw, linestyle=ls))


def _sum_node(ax, cx, cy, r=0.2, signs=None):
    ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor="#333333", lw=1.2))
    signs = signs or {"l": "+", "b": "-"}
    pos = {
        "l": (cx - r * 0.62, cy),
        "r": (cx + r * 0.62, cy),
        "t": (cx, cy + r * 0.58),
        "b": (cx, cy - r * 0.66),
    }
    for key, val in signs.items():
        ax.text(*pos[key], val, ha="center", va="center", fontsize=9.5)


def _osr_noise_psd(output_dir: Path | None) -> Path:
    """1.1 过采样：同一份量化噪声摊到更宽频带；带内只剩 1/OSR，每 2 倍 OSR 换 3 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)

    # (a) 归一化 PSD（取 P_q = 1），f_B = 20 kHz
    f_b = 20e3
    fs_nyq = 2 * f_b
    osr = 64
    fs_osr = osr * fs_nyq
    s_nyq = 1.0 / (fs_nyq / 2)
    s_osr = 1.0 / (fs_osr / 2)
    f = np.logspace(3, np.log10(1.6e6), 800)
    y_nyq = np.where(f <= fs_nyq / 2, s_nyq, np.nan)
    y_osr = np.where(f <= fs_osr / 2, s_osr, np.nan)
    ax1.loglog(f, y_nyq, color=SECONDARY, lw=2.0, label="奈奎斯特采样：$f_s$=40 kHz")
    ax1.loglog(f, y_osr, color=PRIMARY, lw=2.0, label="过采样 64 倍：$f_s$=2.56 MHz")
    band = f <= f_b
    ax1.fill_between(f[band], 1e-7, y_nyq[band], color=SECONDARY, alpha=0.18, lw=0)
    ax1.fill_between(f[band], 1e-7, y_osr[band], color=PRIMARY, alpha=0.35, lw=0)
    ax1.axvline(f_b, color=GREY, ls="--", lw=1.0)
    ax1.text(f_b * 1.25, 2.0e-5, "信号带\n$f_B$=20 kHz", fontsize=8, color="#555555")
    ax1.text(1.3e3, 2.6e-4, "带内噪声面积：1 → 1/64（-18 dB）", fontsize=8, color="#333333")
    ax1.text(1.3e3, s_nyq * 1.75, "奈奎斯特：$S_q=\\Delta^2/(6f_s)$", fontsize=8, color=SECONDARY)
    ax1.text(2.6e4, s_osr * 1.9, "过采样：高度降到 1/64", fontsize=8, color=PRIMARY)
    ax1.set_xlim(1e3, 2e6)
    ax1.set_ylim(1e-7, 6e-4)
    ax1.set_xticks([1e3, 1e4, 1e5, 1e6])
    ax1.set_xticklabels(["$10^{3}$", "$10^{4}$", "$10^{5}$", "$10^{6}$"])
    ax1.set_yticks([1e-7, 1e-6, 1e-5, 1e-4])
    ax1.set_yticklabels(["$10^{-7}$", "$10^{-6}$", "$10^{-5}$", "$10^{-4}$"])
    from matplotlib.ticker import NullFormatter
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (Hz，对数刻度)")
    ax1.set_ylabel("噪声谱密度 (1/Hz)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=7.8)
    ax1.set_title("(a) 同一份噪声摊到 64 倍宽：高度降到 1/64", fontsize=9.6)

    # (b) 相对 OSR=1 的带内 SNR 增益：无整形 / 1 阶 / 2 阶
    ax = ax2
    o = np.logspace(0, np.log10(256), 300)
    ax.semilogx(o, 10 * np.log10(o), color=GREY, lw=1.8, label="无整形：$10\\lg$OSR")
    ax.semilogx(o, 30 * np.log10(o) - 5.17, color=PRIMARY, lw=1.8, label="1 阶：$30\\lg$OSR-5.17")
    ax.semilogx(o, 50 * np.log10(o) - 12.9, color=SECONDARY, lw=1.8, label="2 阶：$50\\lg$OSR-12.9")
    ax.axvline(64, color=GREY, ls=":", lw=1.0)
    for yv, txt, c in ((18.1, "+18.1 dB", GREY), (48.9, "+48.9 dB", PRIMARY), (77.4, "+77.4 dB", SECONDARY)):
        ax.plot([64], [yv], "o", color=c, ms=5)
        ax.text(70, yv - 9, txt, fontsize=8, color=c)
    ax.text(1.15, 108, "OSR 每加倍：无整形 +3 dB、1 阶 +9 dB、2 阶 +15 dB", fontsize=8, color="#333333")
    ax.set_xlim(1, 256)
    ax.set_ylim(-5, 122)
    ax.set_xlabel("过采样率 OSR（对数刻度）")
    ax.set_ylabel("相对 OSR=1 的 SNR 增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=7.8)
    ax.set_title("(b) 整形阶数决定 OSR 换 SNR 的斜率", fontsize=9.6)
    return save(fig, "4.42", "osr-noise-psd", output_dir)


def _sigma_delta_linear_model(output_dir: Path | None) -> Path:
    """1.2.1 一阶 ΣΔ 环路与线性化模型：信号走 STF，噪声走 NTF。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.4)

    ax = ax1
    ax.set_xlim(0, 6.8)
    ax.set_ylim(0.3, 4.3)
    ax.axis("off")
    ax.text(0.1, 2.7, "$V_{in}$", fontsize=9.5, va="center")
    _arr(ax, 0.65, 2.7, 1.0, 2.7)
    _sum_node(ax, 1.2, 2.7)
    _arr(ax, 1.4, 2.7, 1.85, 2.7)
    _box(ax, 2.65, 2.7, 1.6, 0.72, "积分器\n$\\frac{z^{-1}}{1-z^{-1}}$", fs=8.2)
    _arr(ax, 3.45, 2.7, 3.95, 2.7)
    _box(ax, 4.75, 2.7, 1.5, 0.72, "1 位\n量化器", face="#FFF4E0", edge=ORANGE, fs=8.5)
    _arr(ax, 5.5, 2.7, 6.05, 2.7)
    ax.text(6.2, 2.7, "$Y$", fontsize=9.5, va="center")
    # 反馈回路
    ax.plot([5.75, 5.75], [2.7, 1.0], color="#333333", lw=1.1)
    _arr(ax, 5.75, 1.0, 4.47, 1.0)
    _box(ax, 3.7, 1.0, 1.5, 0.52, "反馈 DAC", face="#E8F5EE", edge=GREEN, fs=8.5)
    _arr(ax, 2.95, 1.0, 1.2, 1.0)
    _arr(ax, 1.2, 1.0, 1.2, 2.48)
    # 量化噪声注入点
    _arr(ax, 3.7, 3.72, 3.7, 2.88, color=ORANGE)
    ax.text(3.82, 3.78, "量化噪声 $E$（等效注入）", fontsize=8, color=ORANGE)
    ax.set_title("(a) 一阶 ΣΔ 环路：积分器 + 量化器 + 反馈 DAC", fontsize=9.5)

    ax = ax2
    ax.set_xlim(0, 6.8)
    ax.set_ylim(0.3, 4.6)
    ax.axis("off")
    ax.text(0.1, 3.6, "$X(z)$", fontsize=9.5, va="center")
    _arr(ax, 0.75, 3.6, 1.05, 3.6)
    _box(ax, 2.0, 3.6, 1.7, 0.72, "STF $=z^{-1}$\n信号路径", face="#EAF2F8", edge=PRIMARY, fs=8.5)
    ax.plot([2.85, 4.6], [3.6, 3.6], color="#333333", lw=1.1)
    _arr(ax, 4.6, 3.6, 4.6, 2.72)
    ax.text(0.1, 1.5, "$E(z)$", fontsize=9.5, va="center")
    _arr(ax, 0.75, 1.5, 1.05, 1.5)
    _box(ax, 2.0, 1.5, 1.7, 0.72, "NTF $=(1-z^{-1})^L$\n噪声路径", face="#FFF4E0", edge=ORANGE, fs=8.5)
    ax.plot([2.85, 4.6], [1.5, 1.5], color="#333333", lw=1.1)
    _arr(ax, 4.6, 1.5, 4.6, 2.28)
    _sum_node(ax, 4.8, 2.5, signs={"t": "+", "b": "+"})
    _arr(ax, 5.0, 2.5, 5.5, 2.5)
    ax.text(5.65, 2.5, "$Y(z)$", fontsize=9.5, va="center")
    ax.text(2.2, 0.85, "量化器非线性换成“加法器 + 噪声源 $E$”", fontsize=8.2, ha="center", color="#333333")
    ax.text(2.2, 0.45, "$Y(z)=z^{-1}X(z)+(1-z^{-1})^L E(z)$", fontsize=8.8, ha="center", color="#222222")
    ax.set_title("(b) 线性化：信号只延迟，噪声被高通整形", fontsize=9.5)
    return save(fig, "4.42", "sigma-delta-linear-model", output_dir)


def _sigma_delta_single_loop(output_dir: Path | None) -> Path:
    """1.3.1 单环高阶：反馈型（DAC 回到每一级）与前馈型（各级经系数前馈到量化器前）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.5)
    intg = "$\\frac{1}{1-z^{-1}}$"

    ax = ax1
    ax.set_xlim(0, 9.1)
    ax.set_ylim(0.2, 4.3)
    ax.axis("off")
    ax.text(0.05, 2.7, "$V_{in}$", fontsize=9, va="center")
    _arr(ax, 0.55, 2.7, 0.75, 2.7)
    _sum_node(ax, 0.95, 2.7)
    _arr(ax, 1.15, 2.7, 1.4, 2.7)
    _box(ax, 2.0, 2.7, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 2.58, 2.7, 2.85, 2.7)
    _sum_node(ax, 3.05, 2.7)
    _arr(ax, 3.25, 2.7, 3.45, 2.7)
    _box(ax, 4.05, 2.7, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 4.63, 2.7, 4.92, 2.7)
    ax.text(5.05, 2.7, "…", fontsize=12, va="center")
    _arr(ax, 5.22, 2.7, 5.5, 2.7)
    _sum_node(ax, 5.72, 2.7)
    _arr(ax, 5.92, 2.7, 6.12, 2.7)
    _box(ax, 6.72, 2.7, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 7.3, 2.7, 7.55, 2.7)
    _box(ax, 8.02, 2.7, 0.92, 0.62, "量化器", face="#FFF4E0", edge=ORANGE, fs=8)
    _arr(ax, 8.48, 2.7, 8.85, 2.7)
    ax.text(8.92, 2.7, "$Y$", fontsize=9, va="center")
    # 反馈总线
    ax.plot([8.62, 8.62], [2.7, 0.85], color="#333333", lw=1.1)
    ax.plot([8.62, 5.2], [0.85, 0.85], color="#333333", lw=1.1)
    _box(ax, 4.5, 0.85, 1.4, 0.5, "反馈 DAC", face="#E8F5EE", edge=GREEN, fs=8.5)
    ax.plot([3.8, 0.95], [0.85, 0.85], color="#333333", lw=1.1)
    _arr(ax, 0.95, 0.85, 0.95, 2.48)
    for x in (3.05, 5.72):
        _arr(ax, x, 0.85, x, 2.48, color=ORANGE, ls="--")
    ax.text(4.4, 0.32, "反馈 DAC 把输出回灌到每一级输入", ha="center", fontsize=8.2, color="#333333")
    ax.set_title("(a) 反馈型单环：DAC 回到每一级", fontsize=9.5)

    ax = ax2
    ax.set_xlim(0, 9.1)
    ax.set_ylim(0.2, 4.3)
    ax.axis("off")
    ax.text(0.05, 3.5, "$V_{in}$", fontsize=9, va="center")
    _arr(ax, 0.55, 3.5, 0.75, 3.5)
    _sum_node(ax, 0.95, 3.5)
    _arr(ax, 1.15, 3.5, 1.4, 3.5)
    _box(ax, 2.0, 3.5, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 2.58, 3.5, 2.88, 3.5)
    _box(ax, 3.5, 3.5, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 4.08, 3.5, 4.33, 3.5)
    ax.text(4.46, 3.5, "…", fontsize=12, va="center")
    _arr(ax, 4.62, 3.5, 4.92, 3.5)
    _box(ax, 5.52, 3.5, 1.15, 0.62, intg, fs=8.2)
    _arr(ax, 6.1, 3.5, 6.35, 3.5)
    _sum_node(ax, 6.58, 3.5, signs={"l": "+", "b": "+"})
    _arr(ax, 6.78, 3.5, 7.0, 3.5)
    _box(ax, 7.5, 3.5, 0.92, 0.62, "量化器", face="#FFF4E0", edge=ORANGE, fs=8)
    _arr(ax, 7.96, 3.5, 8.35, 3.5)
    ax.text(8.45, 3.5, "$Y$", fontsize=9, va="center")
    # 前馈抽头
    for tx, lab in ((2.72, "$a_1$"), (4.2, "$a_2$"), (6.2, "$a_L$")):
        ax.plot([tx, tx], [3.5, 2.0], color=SKY, lw=1.1)
        ax.text(tx + 0.07, 2.72, lab, fontsize=8, color=SKY)
    ax.plot([2.72, 6.58], [2.0, 2.0], color=SKY, lw=1.1)
    _arr(ax, 6.58, 2.0, 6.58, 3.28, color=SKY)
    # 反馈只到第一级
    ax.plot([8.15, 8.15], [3.5, 0.85], color="#333333", lw=1.1)
    ax.plot([8.15, 5.0], [0.85, 0.85], color="#333333", lw=1.1)
    _box(ax, 4.3, 0.85, 1.4, 0.5, "反馈 DAC", face="#E8F5EE", edge=GREEN, fs=8.5)
    ax.plot([3.6, 0.95], [0.85, 0.85], color="#333333", lw=1.1)
    _arr(ax, 0.95, 0.85, 0.95, 3.28)
    ax.text(4.4, 0.32, "前馈：各级输出经 $a_i$ 直接送到量化器前，摆幅小", ha="center", fontsize=8.2, color="#333333")
    ax.set_title("(b) 前馈型单环：反馈只到第一级", fontsize=9.5)
    return save(fig, "4.42", "sigma-delta-single-loop", output_dir)


def _sigma_delta_mash21(output_dir: Path | None) -> Path:
    """1.3.2 MASH 2-1：两级低阶串联，数字抵消掉 E1；级间失配让 E1 漏回来。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.4)
    ax.set_xlim(0, 8.2)
    ax.set_ylim(0.25, 4.6)
    ax.axis("off")
    ax.text(0.05, 3.6, "$V_{in}$", fontsize=9.5, va="center")
    _arr(ax, 0.55, 3.6, 0.85, 3.6)
    _box(ax, 1.75, 3.6, 1.7, 0.75, "级 1：2 阶 ΣΔ\n低阶、绝对稳定", fs=8.3)
    _arr(ax, 2.6, 3.6, 2.92, 3.6)
    ax.text(3.0, 3.6, "$Y_1$", fontsize=9, va="center")
    _arr(ax, 3.3, 3.6, 3.55, 3.6)
    _box(ax, 4.45, 3.6, 1.6, 0.72, "数字延迟\n$z^{-2}$", face="#EAF2F8", edge=PRIMARY, fs=8.3)
    _arr(ax, 5.25, 3.6, 6.35, 3.6)
    _sum_node(ax, 6.6, 3.6, signs={"l": "+", "b": "+"})
    _arr(ax, 6.8, 3.6, 7.25, 3.6)
    ax.text(7.35, 3.6, "$Y$", fontsize=9.5, va="center")
    # 级 1 的量化误差送给级 2
    ax.plot([1.75, 1.75], [3.22, 1.85], color="#333333", lw=1.1)
    _arr(ax, 1.75, 1.85, 2.3, 1.85)
    ax.text(1.9, 2.35, "E1", fontsize=8.5, color=ORANGE)
    _box(ax, 3.15, 1.85, 1.7, 0.72, "级 2：1 阶 ΣΔ\n输入 = 级 1 误差", fs=8.3)
    _arr(ax, 4.0, 1.85, 4.3, 1.85)
    ax.text(4.38, 1.85, "$Y_2$", fontsize=9, va="center")
    _arr(ax, 4.68, 1.85, 4.95, 1.85)
    _box(ax, 5.75, 1.85, 1.6, 0.72, "数字抵消\n$(1-z^{-1})^2$", face="#EAF2F8", edge=PRIMARY, fs=8.3)
    ax.plot([6.55, 6.6], [1.85, 1.85], color="#333333", lw=1.1)
    _arr(ax, 6.6, 1.85, 6.6, 3.38)
    ax.text(4.1, 0.92, "E1 的两条路径等幅反相 → 抵消，输出只剩 $(1-z^{-1})^3 E_2$", ha="center", fontsize=8.4)
    ax.text(4.1, 0.48, "级间增益失配 δ：抵消不干净，泄漏 $(1-z^{-1})^2\\delta E_1$（低频近似白噪声）",
            ha="center", fontsize=8.4, color=ORANGE)
    ax.set_title("MASH 2-1：两级低阶串联 + 数字抵消，整体得到三阶噪声整形", fontsize=10)
    return save(fig, "4.42", "sigma-delta-mash21", output_dir)


def _sigma_delta_decimation_chain(output_dir: Path | None) -> Path:
    """1.4 抽取链：每一级降速回到 Nyquist 速率；CIC 通带跌落由 FIR 补偿拉平。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.8)

    ax = ax1
    ax.set_xlim(0, 10)
    ax.set_ylim(0.2, 3.3)
    ax.axis("off")
    ax.text(0.55, 2.0, "1 位流\n5.12 MHz", ha="center", va="center", fontsize=8.5)
    _arr(ax, 1.15, 2.0, 1.5, 2.0)
    _box(ax, 2.5, 2.0, 1.9, 0.8, "CIC\n4 级, R=64", fs=8.5)
    _arr(ax, 3.45, 2.0, 3.85, 2.0)
    ax.text(3.65, 2.5, "80 kHz", ha="center", fontsize=8, color=PRIMARY)
    _box(ax, 4.7, 2.0, 1.6, 0.8, "半带\nR=2", fs=8.5)
    _arr(ax, 5.5, 2.0, 5.9, 2.0)
    ax.text(5.7, 2.5, "40 kHz", ha="center", fontsize=8, color=PRIMARY)
    _box(ax, 6.75, 2.0, 1.6, 0.8, "FIR 补偿\n拉平通带", fs=8.5)
    _arr(ax, 7.55, 2.0, 7.95, 2.0)
    ax.text(8.75, 2.0, "16 位\n40 kHz = $2f_B$", ha="center", va="center", fontsize=8.5)
    ax.text(5.0, 0.65, "每一级都在降速：5.12 MHz $\\to$ 80 kHz $\\to$ 40 kHz（Nyquist 速率），位数从 1 位涨到 16 位",
            ha="center", fontsize=8.4)
    ax.set_title("(a) 抽取链：高速 1 位流 → 低速多位码", fontsize=9.8)

    ax = ax2
    n_stage, r_dec, m_diff, fs = 4, 64, 1, 5.12e6
    f = np.linspace(1e3, 20e3, 500)
    w = 2 * np.pi * f / fs
    h = (np.sin(w * r_dec * m_diff / 2) / (r_dec * np.sin(w / 2))) ** n_stage
    mag_db = 20 * np.log10(h)
    ax.plot(f / 1e3, mag_db, color=PRIMARY, lw=2.0, label="CIC 幅度（4 级, R=64）")
    ax.plot(f / 1e3, -mag_db, color=ORANGE, lw=1.8, ls="--", label="FIR 补偿 $1/|H_{CIC}|$")
    ax.plot(f / 1e3, np.zeros_like(f), color=GREEN, lw=2.0, label="补偿后合计：0 dB")
    ax.axvline(20, color=GREY, ls=":", lw=1.0)
    ax.plot([20], [mag_db[-1]], "o", color=PRIMARY, ms=5)
    ax.annotate("20 kHz 处跌落 %.1f dB" % abs(mag_db[-1]), xy=(20, mag_db[-1]), xytext=(12.0, -0.7),
                fontsize=8.3, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 21.5)
    ax.set_ylim(-4.6, 4.6)
    ax.set_xlabel("频率 (kHz)")
    ax.set_ylabel("相对直流增益 (dB)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=7.8)
    ax.set_title("(b) CIC 通带跌落 3.6 dB，FIR 反向抬回", fontsize=9.8)
    return save(fig, "4.42", "sigma-delta-decimation-chain", output_dir)


def _cic_integrator_comb(output_dir: Path | None) -> Path:
    """1.4.1 CIC：积分器组 → 降速 → 梳状器组，全程只用加法器。"""
    nodes = [
        ("inp", "输入\n高速低位流 fs", {"shape": "plaintext", "style": "", "color": "#333333"}),
        ("integ", "积分器 x N\n每级一个累加器", None),
        ("dec", "降速 R 倍\n只留 1/R 的样本", {"fillcolor": "#FFF4E0", "color": "#D55E00"}),
        ("comb", "梳状器 x N\n当前值减延迟 M 拍", None),
        ("out", "输出\n速率 fs/R", {"fillcolor": "#E8F5EE", "color": "#009E73"}),
    ]
    edges = [("inp", "integ"), ("integ", "dec"), ("dec", "comb"), ("comb", "out")]
    src = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={
            "label": "CIC 抽取：积分 - 降速 - 梳状，结构里没有乘法器",
            "labelloc": "t",
            "fontsize": "12",
            "nodesep": "0.4",
            "ranksep": "0.5",
        },
    )
    return save_dot(src, "4.42", "cic-integrator-comb", output_dir)


def _sigma_delta_nonideal(output_dir: Path | None) -> Path:
    """1.5 非理想：积分器有限增益把 NTF 的坑垫高；时钟抖动给 SNR 封顶。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)

    ax = ax1
    f = np.logspace(-4, np.log10(0.5), 900)
    w = 2 * np.pi * f
    ax.axvspan(1e-4, 1 / 128, color=YELLOW, alpha=0.3, lw=0)
    ax.plot(f, 20 * np.log10(2 * np.sin(np.pi * f)), color=GREY, lw=1.6, label="理想 $A_{DC}\\to\\infty$")
    for adc, c in ((60, PRIMARY), (40, ORANGE)):
        a = 10 ** (adc / 20)
        ntf = np.abs(1 - np.exp(-1j * w) + 1 / a) / (1 + 1 / a)
        ax.plot(f, 20 * np.log10(ntf), color=c, lw=1.7, label="$A_{DC}$=%d dB" % adc)
    ax.axvline(1 / 128, color=GREY, ls="--", lw=1.0)
    ax.text(1 / 128 * 1.15, -74, "信号带 $f_B$", fontsize=8, color="#555555")
    ax.text(1.6e-4, 6, "带内噪声被垫高\n坑底只到 $-A_{DC}$ dB", fontsize=8.3, color="#333333")
    ax.set_xscale("log")
    ax.set_xlim(1e-4, 0.5)
    ax.set_ylim(-82, 25)
    ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1])
    ax.set_xticklabels(["$10^{-4}$", "$10^{-3}$", "$10^{-2}$", "$10^{-1}$"])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("$|NTF|$ (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=7.6)
    ax.set_title("(a) 积分器增益有限：低频坑变浅", fontsize=9.8)

    ax = ax2
    sigma = np.logspace(-12, -8, 400)
    for fin, c, lab in ((20e3, PRIMARY, "$f_{in}$=20 kHz"), (1e6, SECONDARY, "$f_{in}$=1 MHz")):
        ax.semilogx(sigma * 1e12, -20 * np.log10(2 * np.pi * fin * sigma), color=c, lw=1.8, label=lab)
    ax.plot([100], [98.0], "o", color=PRIMARY, ms=6)
    ax.annotate("100 ps @ 20 kHz：98 dB\n（音频设计上限）", xy=(100, 98), xytext=(2.2, 60),
                fontsize=8.2, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(1, 10000)
    ax.set_ylim(20, 150)
    ax.set_xlabel("时钟抖动 $\\sigma_t$ (ps，对数刻度)")
    ax.set_ylabel("抖动限制的 SNR (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("(b) 输入频率越高，抖动要求越严", fontsize=9.8)
    return save(fig, "4.42", "sigma-delta-nonideal", output_dir)


def _sigma_delta_audio_budget(output_dir: Path | None) -> Path:
    """1.6 16 位音频实例：理论 134 dB 有余量，真正封顶的是抖动与热噪声。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)

    ax = ax1
    items = ["3 阶理论 SNR\n(1 位, OSR=128)", "时钟抖动上限\n(100 ps @ 20 kHz)", "16 位理想 = 规格"]
    vals = [134.0, 98.0, 98.1]
    colors = [PRIMARY, ORANGE, GREEN]
    y = np.arange(len(items))
    ax.barh(y, vals, color=colors, alpha=0.85, height=0.55)
    for yy, v in zip(y, vals):
        ax.text(v + 1.2, yy, "%.1f dB" % v, va="center", fontsize=8.3)
    ax.axvline(98, color=GREEN, ls="--", lw=1.1)
    ax.set_yticks(y)
    ax.set_yticklabels(items, fontsize=8.2)
    ax.invert_yaxis()
    ax.set_xlim(80, 150)
    ax.set_xlabel("SNR (dB)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("(a) 理论比规格高 36 dB，实际被抖动封顶", fontsize=9.6)

    ax = ax2
    labels = ["调制器输出", "CIC 除 64 后", "半带除 2 后 = $2f_B$"]
    rates = [5.12e6, 8e4, 4e4]
    colors2 = [PRIMARY, SKY, GREEN]
    y = np.arange(len(labels))
    ax.barh(y, rates, color=colors2, alpha=0.85, height=0.5)
    ax.set_xscale("log")
    for yy, v, t in zip(y, rates, ("5.12 MHz", "80 kHz", "40 kHz")):
        ax.text(v * 1.3, yy, t, va="center", fontsize=8.3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.2)
    ax.invert_yaxis()
    ax.set_ylim(2.75, -0.55)
    ax.set_xlim(2e4, 4e7)
    ax.set_xlabel("采样速率 (Hz，对数刻度)")
    ax.grid(True, axis="x", which="both", ls="--")
    ax.text(2.4e4, 2.55, "OSR = 5.12 MHz / (2 x 20 kHz) = 128", fontsize=8, color="#333333")
    ax.set_title("(b) 5.12 MHz 除 64 再除 2 得 40 kHz", fontsize=9.6)
    return save(fig, "4.42", "sigma-delta-audio-budget", output_dir)


def _sigma_delta_example_snr(output_dir: Path | None) -> Path:
    """算一遍：二阶 ΣΔ 在 OSR=64 时 SNR=85.2 dB、ENOB=13.9 位。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)

    ax = ax1
    o = np.logspace(0, np.log10(256), 300)
    base = 6.02 * 1 + 1.76
    ax.semilogx(o, base - 5.17 + 30 * np.log10(o), color=SKY, lw=1.7, label="1 阶")
    ax.semilogx(o, base - 12.9 + 50 * np.log10(o), color=PRIMARY, lw=2.0, label="2 阶")
    ax.semilogx(o, base - 21.38 + 70 * np.log10(o), color=SECONDARY, lw=1.7, label="3 阶")
    ax.axvline(64, color=GREY, ls=":", lw=1.0)
    ax.axhline(85.2, color=GREY, ls=":", lw=1.0)
    ax.plot([64], [85.2], "o", color=PRIMARY, ms=6)
    ax.annotate("二阶 OSR=64：85.2 dB", xy=(64, 85.2), xytext=(1.5, 55), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(8, 9, "N=1：阶数每加 1，斜率多 20 dB/十倍频", fontsize=8, color="#333333")
    ax.set_xlim(1, 256)
    ax.set_ylim(0, 172)
    ax.set_xlabel("过采样率 OSR（对数刻度）")
    ax.set_ylabel("带内 SNR (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("(a) 同一 OSR 下阶数越高 SNR 越高", fontsize=9.8)

    ax = ax2
    terms = [("$6.02N$", 6.02, PRIMARY), ("$+1.76$", 1.76, SKY), ("$-12.9$", -12.9, ORANGE), ("$50\\lg 64$", 90.3, GREEN)]
    cum = 0.0
    for i, (name, val, c) in enumerate(terms):
        bottom = min(cum, cum + val)
        ax.bar(i, abs(val), bottom=bottom, color=c, alpha=0.85, width=0.62)
        ax.text(i, max(cum, cum + val) + 1.8, "%+.2f" % val, ha="center", fontsize=8.2, color=c)
        cum += val
    ax.bar(4, cum, color=PRIMARY, alpha=0.85, width=0.62)
    ax.text(4, cum + 1.8, "%.1f dB" % cum, ha="center", fontsize=8.5, color=PRIMARY)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xticks(range(5))
    ax.set_xticklabels([t[0] for t in terms] + ["合计"], fontsize=8.5)
    ax.set_xlim(-0.6, 4.6)
    ax.set_ylim(-14, 112)
    ax.set_ylabel("SNR (dB)")
    ax.grid(True, axis="y", ls="--")
    ax.text(-0.5, 103, "ENOB = (85.2 - 1.76)/6.02 = 13.9 位", fontsize=8.2, color="#333333")
    ax.set_title("(b) 四项相加：7.78 - 12.9 + 90.3 = 85.2 dB", fontsize=9.8)
    return save(fig, "4.42", "sigma-delta-example-snr", output_dir)


def _current_steering_code_switch(output_dir: Path | None) -> Path:
    """2.1.2 二进制 vs 温度计：同一个 0111→1000 进位，二进制四位全翻、温度计只多开一个单元。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4)
    t = np.linspace(0, 5, 1600)
    tau, t_off, t_on, t_ideal = 0.18, 1.0, 1.45, 1.22
    ideal = np.where(t < t_ideal, 7.0, 8.0)

    ax = ax1
    i_bin = np.where(
        t < t_off,
        7.0,
        7.0 * np.exp(-(t - t_off) / tau) + 8.0 * np.where(t > t_on, 1 - np.exp(-(t - t_on) / tau), 0.0),
    )
    ax.plot(t, i_bin, color=SECONDARY, lw=1.9, label="实际输出")
    ax.plot(t, ideal, color=GREY, lw=1.3, ls="--", label="理想：只涨 1 个 $I_u$")
    ax.fill_between(t, i_bin, ideal, where=(np.abs(i_bin - ideal) > 0.02), color=SECONDARY, alpha=0.2, lw=0)
    ax.text(0.12, 8.55, "1, 2, 4 先关断，8 后导通", fontsize=8, color="#333333")
    ax.text(2.35, 3.4, "输出先跌到近 0\n再升到 8", fontsize=8, color=SECONDARY)
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.4, 9.4)
    ax.set_xlabel("时间（以开关时间常数 τ 为单位）")
    ax.set_ylabel("输出电流（单位 $I_u$）")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("(a) 二进制加权：4 位同时翻转，毛刺大", fontsize=9.6)

    ax = ax2
    i_th = np.where(t < t_ideal, 7.0, 7.0 + (1 - np.exp(-(t - t_ideal) / tau)))
    ax.plot(t, i_th, color=PRIMARY, lw=1.9, label="实际输出")
    ax.plot(t, ideal, color=GREY, lw=1.3, ls="--", label="理想：只涨 1 个 $I_u$")
    ax.fill_between(t, i_th, ideal, where=(np.abs(i_th - ideal) > 0.02), color=PRIMARY, alpha=0.2, lw=0)
    ax.text(0.12, 8.55, "只多开 1 个单元（第 8 个）", fontsize=8, color="#333333")
    ax.text(0.12, 6.52, "4 位温度计要 15 个单元 + 译码器", fontsize=8, color="#555555")
    ax.set_xlim(0, 5)
    ax.set_ylim(6.2, 9.4)
    ax.set_xlabel("时间（以开关时间常数 τ 为单位）")
    ax.set_ylabel("输出电流（单位 $I_u$）")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("(b) 温度计编码：单调、毛刺小", fontsize=9.6)
    return save(fig, "4.42", "current-steering-code-switch", output_dir)


def _current_steering_cell(output_dir: Path | None) -> Path:
    """2.1 电流舵单元：共源共栅电流源 + 差分开关，输出阻抗决定 INL 与 SFDR。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=5.4, height=4.0)

    def cell(d):
        d += elm.NFet().at((2.6, 1.7)).flip().theta(180).label("$M_0$", loc="right", fontsize=8.5)
        d += elm.Ground().at((2.6, 0.2))
        d += elm.Label().at((0.72, 0.95)).label("$V_{b1}$", fontsize=8.5)
        d += elm.NFet().at((2.6, 3.5)).flip().theta(180).label("$M_1$", loc="right", fontsize=8.5)
        d += elm.Line().at((2.6, 1.7)).to((2.6, 2.0))
        d += elm.Label().at((0.72, 2.75)).label("$V_{b2}$", fontsize=8.5)
        d += elm.Line().at((2.6, 3.5)).to((2.6, 4.05))
        d += elm.Line().at((2.6, 4.05)).to((1.3, 4.05))
        d += elm.Line().at((2.6, 4.05)).to((3.9, 4.05))
        d += elm.NFet().at((1.3, 5.55)).flip().theta(180)
        d += elm.NFet().at((3.9, 5.55)).flip().theta(180)
        d += elm.Label().at((1.85, 5.95)).label("$M_2$", fontsize=8.5)
        d += elm.Label().at((4.55, 5.15)).label("$M_3$", fontsize=8.5)
        d += elm.Line().at((1.3, 5.55)).to((1.3, 6.25))
        d += elm.Line().at((3.9, 5.55)).to((3.9, 6.25))
        d += elm.Label().at((1.3, 6.55)).label("$I_{out}$", fontsize=9)
        d += elm.Label().at((3.9, 6.55)).label("$I_{outB}$", fontsize=9)
        d += elm.Label().at((-0.55, 4.8)).label("$D$", fontsize=9)
        d += elm.Label().at((2.0, 4.8)).label("$\\overline{D}$", fontsize=9)

    circuit(ax, cell, fontsize=8.5)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo - 1.0, hi)
    ax.set_title("电流舵单元：共源共栅电流源 + 差分电流开关", fontsize=9.8)
    ax.text(0.0, -0.05, "共源共栅抬高输出阻抗：$R_{out} > 2^N R_L \\approx 4\\,M\\Omega$（12 位）\n"
                         "差分开关按 $D$ / $\\overline{D}$ 把 $I_u$ 导向 $I_{out}$ 或 $I_{outB}$",
            transform=ax.transAxes, fontsize=8.2, va="top", color="#333333")
    return save(fig, "4.42", "current-steering-cell", output_dir)


def _resistor_string_dac(output_dir: Path | None) -> Path:
    """2.3 电阻串 DAC：8 个相等电阻串联，抽头经开关选到输出；码 101 选第 5 个抽头。"""
    fig, (ax,) = panel_grid(1, width=5.4, height=4.2)
    ax.set_xlim(-0.3, 6.8)
    ax.set_ylim(-0.6, 5.0)
    ax.axis("off")
    x0 = 1.3
    step = 0.5

    def zigzag(x, y0, y1):
        n = 4
        ys = np.linspace(y0, y1, 2 * n + 1)
        xs = [x] + [x + (0.11 if i % 2 == 1 else -0.11) for i in range(1, 2 * n)] + [x]
        ax.plot(xs, ys, color="#333333", lw=1.1)

    ax.text(x0 - 0.55, 4.3, "$V_{ref}$", fontsize=9.5)
    ax.plot([x0, x0], [4.0, 4.15], color="#333333", lw=1.2)
    for k in range(8):
        zigzag(x0, k * step, (k + 1) * step)
    ax.plot([x0, x0], [0.0, -0.12], color="#333333", lw=1.2)
    for j, hw in enumerate((0.16, 0.1, 0.05)):
        ax.plot([x0 - hw, x0 + hw], [-0.12 - j * 0.07] * 2, color="#333333", lw=1.0)
    ax.text(x0 + 0.35, 4.05, "8 个相等电阻", fontsize=8.2, color="#555555")

    code = 5
    bus_x = x0 + 1.95
    for k in range(1, 8):
        y = k * step
        ax.plot([x0, x0 + 0.35], [y, y], color="#333333", lw=1.0)
        closed = k == code
        color = GREEN if closed else "#999999"
        ax.plot([x0 + 0.35, x0 + 0.5], [y, y], color="#333333", lw=1.0)
        if closed:
            ax.plot([x0 + 0.5, x0 + 1.0], [y, y], color=color, lw=1.8)
        else:
            ax.plot([x0 + 0.5, x0 + 1.0], [y, y + 0.13], color=color, lw=1.2)
        ax.plot([x0 + 1.0, bus_x], [y, y], color="#333333", lw=1.0)
        ax.text(x0 + 1.28, y + 0.09, "%d/8" % k, fontsize=8, va="bottom",
                color=GREEN if closed else "#777777")
    # 输出母线
    ax.plot([bus_x, bus_x], [1 * step, 7 * step], color="#333333", lw=1.1)
    ax.plot([bus_x, bus_x + 0.75], [7 * step, 7 * step], color="#333333", lw=1.1)
    ax.plot([bus_x + 0.75], [7 * step], "o", color="#333333", ms=4)
    ax.text(bus_x + 0.87, 7 * step, "$V_{out}$", fontsize=9.5, va="center")
    ax.text(bus_x + 0.3, 5.9 * step, "码 101：第 5 个抽头闭合\n$V_{out}=\\frac{5}{8}V_{ref}$",
            fontsize=8.3, va="center", color=GREEN)
    ax.text(3.4, 0.75, "优点：单调性天然保证，理想 DNL = 0\n代价：电阻数随位数指数增长\n8 位需 256 个，10 位需 1024 个",
            fontsize=8.3, va="center", color="#333333")
    ax.set_title("电阻串 DAC：8 个相等电阻串联，开关选一个抽头", fontsize=9.8)
    return save(fig, "4.42", "resistor-string-dac", output_dir)


def _dac_glitch(output_dir: Path | None) -> Path:
    """2.4 毛刺：0111→1000 大进位时开关时序不对称，输出先跌后升，面积就是毛刺。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.4)
    t = np.linspace(0, 5, 1600)
    tau, t_off, t_on, t_ideal = 0.18, 1.0, 1.45, 1.22
    i_act = np.where(
        t < t_off,
        7.0,
        7.0 * np.exp(-(t - t_off) / tau) + 8.0 * np.where(t > t_on, 1 - np.exp(-(t - t_on) / tau), 0.0),
    )
    ideal = np.where(t < t_ideal, 7.0, 8.0)
    ax.plot(t, ideal, color=GREY, lw=1.4, ls="--", label="理想：0111→1000 只涨 1 个 LSB")
    ax.plot(t, i_act, color=SECONDARY, lw=1.9, label="实际输出（开关不同步）")
    ax.fill_between(t, i_act, ideal, where=(t >= t_off), color=SECONDARY, alpha=0.22, lw=0,
                    label="毛刺面积 $A_{glitch}=\\int V_{glitch}\\,dt$")
    ax.annotate("1、2、4 权重先关断，8 权重后导通\n输出先跌到近 0，再冲到 8", xy=(1.45, 0.9), xytext=(2.7, 4.1),
                fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(0.1, 8.55, "大进位（major carry）：所有位同时翻转", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.4, 9.4)
    ax.set_xlabel("时间（以开关时间常数 τ 为单位）")
    ax.set_ylabel("输出电流（单位 $I_u$）")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("毛刺：开关时序不对称留下的尖峰，面积 = 毛刺能量", fontsize=10)
    return save(fig, "4.42", "dac-glitch", output_dir)


def _sc_dac_charge_redistribution(output_dir: Path | None) -> Path:
    """2.2 开关电容 DAC：电荷重分配，Vout = Vref * sum(D_k C_k)/C_total；3 位阵列 C_total=7C。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)

    ax = ax1
    ax.set_xlim(0.2, 7.2)
    ax.set_ylim(0.45, 4.3)
    ax.axis("off")
    ax.plot([0.6, 5.9], [3.45, 3.45], color="#333333", lw=1.2)
    ax.plot([5.9, 6.45], [3.45, 3.45], color="#333333", lw=1.2)
    ax.text(6.5, 3.45, "$V_{out}$", fontsize=9.5, va="center")
    caps = [(1.1, "$C$", 0), (3.2, "$2C$", 1), (5.3, "$4C$", 2)]
    code = 0b101
    for x, name, bit in caps:
        ax.plot([x, x], [3.45, 3.15], color="#333333", lw=1.1)
        ax.plot([x - 0.28, x + 0.28], [3.15, 3.15], color=PRIMARY, lw=1.8)
        ax.plot([x - 0.28, x + 0.28], [2.95, 2.95], color=PRIMARY, lw=1.8)
        ax.plot([x, x], [2.95, 2.3], color="#333333", lw=1.1)
        ax.text(x + 0.42, 3.05, name, fontsize=8.8, va="center", color=PRIMARY)
        ax.text(x, 2.02, "$D_%d$" % bit, ha="center", fontsize=8.5, color="#333333")
        on = (code >> bit) & 1
        # 左档 = GND，右档 = Vref；粗实线为当前接入
        ax.plot([x, x - 0.45], [2.3, 1.6], color="#333333" if not on else "#BBBBBB",
                lw=1.9 if not on else 1.1, ls="-" if not on else "--")
        ax.plot([x, x + 0.45], [2.3, 1.6], color=GREEN if on else "#BBBBBB",
                lw=1.9 if on else 1.1, ls="-" if on else "--")
        ax.text(x - 0.52, 1.48, "GND", fontsize=8, ha="right", va="center",
                color="#333333" if not on else "#AAAAAA")
        ax.text(x + 0.52, 1.48, "$V_{ref}$", fontsize=8, va="center",
                color=GREEN if on else "#AAAAAA")
    ax.text(3.6, 0.98, "码 101：$D_2$、$D_0$ 接 $V_{ref}$，$D_1$ 接 GND", ha="center", fontsize=8.3)
    ax.text(3.6, 0.65, "左档 GND、右档 $V_{ref}$；粗线为当前接入", ha="center", fontsize=7.8, color="#555555")
    ax.set_title("(a) 3 位二进制加权电容阵列（$C_{total}=7C$）", fontsize=9.6)

    ax = ax2
    codes = np.arange(0, 8)
    vout = codes / 7.0
    ax.step(codes, vout, where="post", color=PRIMARY, lw=1.8)
    ax.plot(codes, vout, "o", color=PRIMARY, ms=4)
    ax.plot([5], [5 / 7], "o", color=GREEN, ms=7)
    ax.annotate("码 101 → $5/7 V_{ref}$", xy=(5, 5 / 7), xytext=(1.3, 0.86), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(0.15, 1.03, "$V_{ref}$", fontsize=8.3, color="#555555")
    ax.text(1.55, 0.05, "步长 = $V_{ref}/7$：码每加 1，多一份电荷分到 $C_{total}$", fontsize=8.2, color="#333333")
    ax.set_xlim(-0.2, 7.4)
    ax.set_ylim(0, 1.16)
    ax.set_xticks(range(8))
    ax.set_xlabel("输入码（3 位）")
    ax.set_ylabel("$V_{out}/V_{ref}$")
    ax.grid(True, ls="--")
    ax.set_title("(b) 输出与码成正比：$V_{out}=V_{ref}\\frac{\\sum D_k C_k}{C_{total}}$", fontsize=9.6)
    return save(fig, "4.42", "sc-dac-charge-redistribution", output_dir)


def _current_steering_dac_example(output_dir: Path | None) -> Path:
    """2.5 12 位 500 MS/s 实例：1 ps 抖动卡住 50 MHz 输出的 70 dB；分段把单元数压到 69 个。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)

    ax = ax1
    sigma = np.logspace(-13, -10, 400)
    ax.semilogx(sigma * 1e12, -20 * np.log10(2 * np.pi * 50e6 * sigma), color=PRIMARY, lw=2.0)
    ax.axhline(70, color=ORANGE, ls="--", lw=1.2)
    ax.text(11, 72.5, "SFDR 规格 70 dB @ 50 MHz", fontsize=8.2, color=ORANGE)
    ax.axvline(1, color=GREY, ls=":", lw=1.0)
    ax.plot([1], [70.1], "o", color=GREEN, ms=6)
    ax.annotate("$\\sigma_t$=1 ps → 70.1 dB\n刚好卡住规格", xy=(1, 70.1), xytext=(0.12, 92),
                fontsize=8.2, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(0.1, 100)
    ax.set_ylim(50, 112)
    ax.set_xticks([0.1, 1, 10, 100])
    ax.set_xticklabels(["0.1", "1", "10", "100"])
    ax.set_yticks([50, 60, 70, 80, 90, 100, 110])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("时钟抖动 $\\sigma_t$ (ps，对数刻度)")
    ax.set_ylabel("抖动限制的 SNR (dB)")
    ax.grid(True, which="both", ls="--")
    ax.set_title("(a) 50 MHz 输出：抖动预算只有 1 ps", fontsize=9.6)

    ax = ax2
    labels = ["全二进制\n12 位", "分段：6 位温度计\n+ 6 位二进制", "全温度计\n12 位"]
    vals = [12, 63 + 6, 4095]
    colors = [SKY, GREEN, SECONDARY]
    y = np.arange(len(labels))
    ax.barh(y, vals, color=colors, alpha=0.85, height=0.5)
    ax.set_xscale("log")
    for yy, v in zip(y, vals):
        ax.text(v * 1.3, yy, "%d 个单元" % v, va="center", fontsize=8.2)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.2)
    ax.invert_yaxis()
    ax.set_xlim(6, 1.2e4)
    ax.set_xlabel("电流源单元数（对数刻度）")
    ax.grid(True, axis="x", which="both", ls="--")
    ax.text(7, 2.62, "$I_u$=10 µA → 满量程 40.96 mA", fontsize=8, color="#333333")
    ax.set_ylim(2.75, -0.55)
    ax.set_title("(b) 分段：面积与毛刺的折中，69 个单元", fontsize=9.6)
    return save(fig, "4.42", "current-steering-dac-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _noise_shaping(output_dir),
        save_dot(DAC_DOT, "4.42", "current-steering-dac", output_dir),
        _osr_noise_psd(output_dir),
        _sigma_delta_linear_model(output_dir),
        _sigma_delta_single_loop(output_dir),
        _sigma_delta_mash21(output_dir),
        _sigma_delta_decimation_chain(output_dir),
        _cic_integrator_comb(output_dir),
        _sigma_delta_nonideal(output_dir),
        _sigma_delta_audio_budget(output_dir),
        _sigma_delta_example_snr(output_dir),
        _current_steering_code_switch(output_dir),
        _current_steering_cell(output_dir),
        _resistor_string_dac(output_dir),
        _dac_glitch(output_dir),
        _sc_dac_charge_redistribution(output_dir),
        _current_steering_dac_example(output_dir),
    ]
