"""4.31.1 PLL 环路模型与噪声：闭环框图、噪声传递高低通特性。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, bode, panel_grid, save

CHAPTERS = ["4.31.1"]

LOOP = r"""
digraph pll {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.46;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=11];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  ref [label="参考\n$\\phi_{ref}$", shape=plaintext, fillcolor="transparent", color="transparent"];
  pfd [label="PFD + CP\n$K_{PD}I_{cp}/2\\pi$"];
  lf  [label="环路滤波器\n$Z_{LF}(s)$"];
  vco [label="VCO\n$K_{VCO}/s$"];
  out [label="输出\n$\\phi_{out}$", shape=plaintext, fillcolor="transparent", color="transparent"];
  div [label="÷N\n$1/N$"];

  ref -> pfd [label="+"];
  pfd -> lf [label="误差电流"];
  lf -> vco [label="$V_{ctrl}$"];
  vco -> out;
  vco -> div [label="分频"];
  div -> pfd [label="−", style=dashed, color="#D55E00", fontcolor="#D55E00"];
}
"""


def _noise_transfer(ax):
    ratio = np.logspace(-2, 2, 800)
    h_vco = ratio / np.sqrt(1 + ratio**2)
    h_ref = 1 / np.sqrt(1 + ratio**2)

    ax.semilogx(ratio, 20 * np.log10(h_vco), color=SECONDARY, lw=2.0,
                label="VCO → 输出（高通）")
    ax.semilogx(ratio, 20 * np.log10(h_ref), color=PRIMARY, lw=2.0,
                label="参考 / PFD-CP → 输出（低通，已除以 N）")
    ax.axvline(1, color=ACCENT, ls="--", lw=1.3)
    ax.axhline(-3, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax.text(1.12, -36, "环路带宽 $\\omega_c$", fontsize=9, color=ACCENT, va="bottom")
    ax.text(0.012, -13, "参考 / PFD/CP 噪声\n低频乘 N、环路内主导",
            fontsize=8.5, color=PRIMARY)
    ax.text(6, -17, "VCO 噪声\n高频直通", fontsize=8.5, color=SECONDARY)
    ax.set_xlabel("偏移频率 $\\omega/\\omega_c$")
    ax.set_ylabel("归一化传递幅度 (dB)")
    ax.set_xlim(1e-2, 1e2)
    ax.set_ylim(-42, 3)
    ax.grid(True, which="both", ls="--")
    ax.set_title("两条互补的传递曲线：交点决定最优带宽", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.31.1）：公式配图与算例图
# ---------------------------------------------------------------------------

# 曲线与算例共用的一组 CP-PLL 参数（与 4.31 章常用量级一致）：
# I_cp=100 μA, K_VCO=2π×500 MHz/V, N=100, f_ref=10 MHz,
# R1=1.2 kΩ, C1=3.9 nF, C2=130 pF -> f_z~34 kHz, ω_c~98 kHz, f_p~1.05 MHz, PM~66°
_PLL = dict(I_cp=100e-6, K_vco=2 * np.pi * 500e6, N=100, R1=1.2e3, C1=3.9e-9, C2=130e-12)


def _open_loop_G(f, p=_PLL):
    """标准 CP-PLL 开环 G(jω)=K(1+s/ω_z)/[s^2(1+s/ω_p)]，返回 dB、相位与转折频率。"""
    w = 2 * np.pi * f
    wz = 1 / (p["R1"] * p["C1"])
    wp = (p["C1"] + p["C2"]) / (p["R1"] * p["C1"] * p["C2"])
    k = p["I_cp"] * p["K_vco"] / (2 * np.pi * p["N"] * (p["C1"] + p["C2"]))
    mag_db = 20 * np.log10(k * np.sqrt(1 + (w / wz) ** 2) / (w**2 * np.sqrt(1 + (w / wp) ** 2)))
    phase_deg = -180 + np.degrees(np.arctan(w / wz)) - np.degrees(np.arctan(w / wp))
    return mag_db, phase_deg, wz, wp, k


def _open_loop_bode(output_dir: Path | None) -> Path:
    """1.1 开环 Bode：低频 -40 dB/dec，零点后 -20 dB/dec，穿越 0 dB 处即 ω_c。"""
    f = np.logspace(3, 8, 1200)
    mag, ph, wz, wp, _ = _open_loop_G(f)
    fz, fp = wz / (2 * np.pi), wp / (2 * np.pi)
    idx = int(np.argmin(np.abs(mag)))
    fc, pm = f[idx], 180 + ph[idx]

    fig, (axm, axp) = panel_grid(2, ncols=1, width=7.4, height=3.0)
    bode(axm, axp, f, mag, ph, mag_lim=(-105, 85), phase_lim=(-200, -60), gain_label="开环增益 (dB)")
    for ax in (axm, axp):
        ax.axvline(fz, color=ORANGE, ls="--", lw=1.0)
        ax.axvline(fc, color=GREEN, ls="--", lw=1.2)
        ax.axvline(fp, color=GREY, ls="--", lw=1.0)
    axm.text(fz * 0.85, 56, f"零点 $f_z\\approx${fz/1e3:.0f} kHz", fontsize=8.5, color=ORANGE, ha="right")
    axm.text(fp * 1.12, 72, f"极点 $f_p\\approx${fp/1e6:.2f} MHz", fontsize=8.5, color="#555555")
    axm.text(fc * 1.2, 10, f"$\\omega_c\\approx${fc/1e3:.0f} kHz\n穿越 0 dB", fontsize=8.5, color=GREEN)
    axm.text(1.3e3, 35, "-40 dB/dec", fontsize=9, color=PRIMARY)
    axm.text(1.6e5, -27, "-20 dB/dec", fontsize=9, color=PRIMARY)
    axp.annotate("", xy=(fc, -180), xytext=(fc, -180 + pm),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    axp.text(fc * 1.12, -180 + pm / 2, f"PM $\\approx${pm:.0f}$^\\circ$", color=GREEN, fontsize=9, va="center")
    axp.set_title("相位：穿越频率处离 -180° 的距离就是相位裕度", fontsize=9)
    axm.set_title("开环 Bode：-40 dB/dec 经零点转 -20 dB/dec，在 $\\omega_c$ 穿越 0 dB", fontsize=10)
    return save(fig, "4.31.1", "pll-open-loop-bode", output_dir)


def _closed_loop_lp(output_dir: Path | None) -> Path:
    """1.2 闭环低通：低频平台 1/N（N=100 -> -40 dB），ω_c 处降 3 dB，高频滚降。"""
    f = np.logspace(3, 8, 1200)
    w = 2 * np.pi * f
    mag_db, _, wz, wp, k = _open_loop_G(f)
    # 闭环按正文归一化：H = (1/N) * G/(1+G)，低频平台即 1/N
    g = k * (1 + 1j * w / wz) / (-(w**2) * (1 + 1j * w / wp))
    h_db = 20 * np.log10(np.abs((1 / _PLL["N"]) * g / (1 + g)))
    fc = f[int(np.argmin(np.abs(mag_db)))]
    plateau = 20 * np.log10(1 / _PLL["N"])

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)
    ax1.semilogx(f, mag_db, color=PRIMARY, lw=1.8)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(fc, color=GREEN, ls="--", lw=1.1)
    ax1.text(fc * 1.2, 22, f"$|G|=1$：$\\omega_c\\approx${fc/1e3:.0f} kHz", fontsize=8.5, color=GREEN)
    ax1.text(1.5e3, 40, "-40 dB/dec", fontsize=9, color=PRIMARY)
    ax1.text(2.2e5, -25, "-20 dB/dec", fontsize=9, color=PRIMARY)
    ax1.set_ylim(-100, 85)
    ax1.set_xlabel("偏移频率 (Hz)")
    ax1.set_ylabel("开环增益 (dB)")
    ax1.set_title("(a) 开环 $|G|$：低频 -40 dB/dec，零点后 -20 dB/dec", fontsize=9.5)

    ax2.semilogx(f, h_db, color=SECONDARY, lw=2.0)
    ax2.axhline(plateau, color=GREY, ls="--", lw=1.0)
    ax2.axvline(fc, color=GREEN, ls="--", lw=1.1)
    ax2.text(1.4e3, plateau + 4, f"低频平台 $H(0)=1/N$（{plateau:.0f} dB，$N=100$）", fontsize=8.3, color="#333333")
    ax2.annotate(f"$\\omega_c$ 处降 3 dB（{plateau - 3:.0f} dB）", xy=(fc, plateau - 3),
                 xytext=(fc * 2.6, plateau + 24), fontsize=8.3, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.plot([fc], [plateau - 3], "o", color=GREEN, ms=5)
    ax2.annotate("高频滚降\n$H(\\infty)\\to 0$", xy=(9e6, -101), xytext=(6e5, -128), fontsize=8.5, color="#555555",
                 arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax2.set_xlim(1e3, 1e8)
    ax2.set_ylim(-150, 0)
    ax2.set_xlabel("偏移频率 (Hz)")
    ax2.set_ylabel("闭环增益 (dB)")
    ax2.set_title("(b) 闭环 $|H|$：低频平台 $1/N$，$\\omega_c$ 处 -3 dB，高频滚降", fontsize=9.5)
    return save(fig, "4.31.1", "pll-closed-loop-lp", output_dir)


def _lock_transient(output_dir: Path | None) -> Path:
    """1.3 锁定两阶段：频率锁定 36 ns 快速拉升 + 相位锁定 9 μs 阻尼振荡（算例参数）。"""
    wn = 2 * np.pi * 100e3
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    t_ns = np.linspace(0, 60, 500)
    v = 1 - np.exp(-t_ns / 12.0)
    ax1.plot(t_ns, v, color=PRIMARY, lw=2.0)
    ax1.axhline(1.0, color=GREY, ls="--", lw=0.9)
    ax1.axhline(0.95, color=GREY, ls=":", lw=0.9)
    ax1.axvline(36, color=ORANGE, ls="--", lw=1.2)
    ax1.text(37, 0.45, "$t_{freq-lock}$\n$\\approx 36$ ns", fontsize=9, color=ORANGE)
    ax1.text(58, 0.90, "$\\pm$5% 锁定带", ha="right", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 60)
    ax1.set_ylim(0, 1.1)
    ax1.set_xlabel("时间 (ns)")
    ax1.set_ylabel("归一化 $V_{ctrl}$")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 频率锁定段：大斜率拉升，约 36 ns", fontsize=9.5)

    t_us = np.linspace(0, 15, 700)
    ts = t_us * 1e-6
    for z, c, lab in ((0.5, ORANGE, "ζ=0.5：过冲大"),
                      (0.707, PRIMARY, "ζ=0.707：推荐"),
                      (1.0, GREEN, "ζ=1.0：无过冲")):
        if abs(z - 1.0) < 1e-9:
            e = (1 + wn * ts) * np.exp(-wn * ts)
        else:
            wd = wn * np.sqrt(1 - z ** 2)
            e = np.exp(-z * wn * ts) / np.sqrt(1 - z ** 2) * np.sin(wd * ts + np.arccos(z))
        ax2.plot(t_us, e, color=c, lw=1.8, label=lab)
    ax2.axhspan(-0.02, 0.02, color=GREEN, alpha=0.15, lw=0)
    ax2.axhline(0, color=GREY, ls="--", lw=0.9)
    ax2.axvline(9, color=ORANGE, ls="--", lw=1.2)
    ax2.text(9.4, 0.36, "$t_{phase-lock}$\n$\\approx 9$ μs", fontsize=9, color=ORANGE)
    ax2.text(14.8, 0.12, "$\\pm$2% 稳态带", ha="right", fontsize=8.3, color=GREEN)
    ax2.set_xlim(0, 15)
    ax2.set_ylim(-0.3, 1.05)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("归一化相位误差")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("(b) 相位锁定段：阻尼振荡收敛，约 9 μs", fontsize=9.5)
    return save(fig, "4.31.1", "pll-lock-transient", output_dir)


def _noise_injection(output_dir: Path | None) -> Path:
    """1.4 四个噪声注入点及各自到输出的传递形式。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.5)
    ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=8.8, ls="-"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", facecolor=fc,
                                    edgecolor=ec, linewidth=1.3, linestyle=ls))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, linespacing=1.35)

    def arr(p0, p1, color="#333333", ls="-", lw=1.4):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", color=color, lw=lw,
                                     linestyle=ls, mutation_scale=11))

    # 主信号链
    box(1.55, 2.25, 1.85, 0.9, "PFD + CP\n$K_{PD}I_{cp}/2\\pi$", "#EAF2F8", PRIMARY)
    box(3.95, 2.25, 1.75, 0.9, "环路滤波器\n$Z_{LF}(s)$", "#EAF2F8", PRIMARY)
    box(6.25, 2.25, 1.85, 0.9, "VCO\n$K_{VCO}/s$", "#EAF2F8", PRIMARY)
    arr((0.55, 2.7), (1.50, 2.7))
    ax.text(0.50, 2.95, "参考 $\\phi_{ref}$", ha="left", fontsize=9, color="#333333")
    arr((3.40, 2.7), (3.90, 2.7))
    ax.text(3.65, 2.98, "误差电流", ha="center", fontsize=8, color="#555555")
    arr((5.70, 2.7), (6.20, 2.7))
    ax.text(5.95, 2.98, "$V_{ctrl}$", ha="center", fontsize=8.5, color="#555555")
    arr((8.10, 2.7), (9.30, 2.7))
    ax.text(9.35, 2.7, "输出\n$\\phi_{out}$", ha="left", va="center", fontsize=9, color="#333333")

    # 分频反馈
    ax.plot([8.55, 8.55], [2.7, 1.25], color=SECONDARY, lw=1.4, ls="--")
    arr((8.55, 1.25), (7.85, 1.25), color=SECONDARY, ls="--")
    box(6.40, 0.90, 1.40, 0.70, "$\\div N$\n$1/N$", "#FFF4E0", ORANGE)
    ax.plot([6.35, 1.20], [1.25, 1.25], color=SECONDARY, lw=1.4, ls="--")
    arr((1.20, 1.25), (1.20, 2.20), color=SECONDARY, ls="--")
    ax.text(3.6, 1.38, "反馈 $\\phi_{fb}$（-）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(8.65, 1.95, "分频", fontsize=8, color=SECONDARY)

    # 四个噪声注入点
    box(0.10, 4.0, 2.50, 1.05, "[1] 参考噪声\n$H_{ref}=\\frac{N\\omega_c}{s+\\omega_c}$\n低通 $\\times N$",
        "#FDF1E3", ORANGE, fs=8.3, ls="--")
    box(2.75, 4.0, 2.95, 1.05, "[2] PFD/CP 噪声\n$H_{PFD/CP}=\\frac{N\\omega_c}{s+\\omega_c}$\n低通 $\\times N$",
        "#FDF1E3", ORANGE, fs=8.3, ls="--")
    box(5.85, 4.0, 2.60, 1.05, "[3] VCO 噪声\n$H_{VCO}=\\frac{s}{s+\\omega_c}$\n高通（环路外直通）",
        "#FDF1E3", ORANGE, fs=8.3, ls="--")
    arr((1.05, 3.98), (1.05, 2.78), color=ORANGE, ls="--", lw=1.2)
    arr((3.05, 3.98), (3.05, 3.19), color=ORANGE, ls="--", lw=1.2)
    arr((7.00, 3.98), (7.00, 3.19), color=ORANGE, ls="--", lw=1.2)

    box(2.70, 0.05, 3.10, 0.72, "[4] 分频器噪声：低通 $\\times N$（与参考同路）",
        "#FDF1E3", ORANGE, fs=8.3, ls="--")
    arr((5.82, 0.50), (6.55, 0.87), color=ORANGE, ls="--", lw=1.2)

    ax.text(10.15, 0.25, "低通 $\\times N$：带宽内原样放大 $N$ 倍\n高通：带宽内被环路压低", ha="right",
            fontsize=8.3, color="#555555")
    ax.text(5.1, 5.32, "四个噪声注入点：参考与 PFD/CP 低通乘 $N$，VCO 高通", ha="center", fontsize=11)
    fig.tight_layout()
    return save_svg(fig, "4.31.1", "pll-noise-injection", output_dir)


def _bandwidth_opt(output_dir: Path | None) -> Path:
    """1.5 带宽优化：二阶环路下 VCO 与参考/CP 贡献交点即最优 ω_c，偏窄/偏宽总噪声变差。"""
    f = np.logspace(3, 7, 1400)
    l_vco_db = -120 + 20 * np.log10(1e6 / f)   # VCO 裸噪声：-20 dB/dec，1 MHz 处 -120 dBc/Hz
    p_in_db = -95.0                            # 带内参考/CP 折算到输出的噪声平台
    zeta = 0.707

    def lin(db):
        return 10 ** (db / 10)

    def curves(fn):
        r = f / fn
        den = (1 - r ** 2) + 1j * 2 * zeta * r
        h_ref = 1 / den                       # 二阶低通：带内平、带外 -40 dB/dec
        h_vco = 1 - h_ref                     # 互补高通：带内压低、带外直通
        pv = lin(l_vco_db) * np.abs(h_vco) ** 2
        pr = lin(p_in_db) * np.abs(h_ref) ** 2
        return pv, pr, 10 * np.log10(pv + pr)

    pv, pr, tot = curves(100e3)
    _, _, tot_narrow = curves(30e3)
    _, _, tot_wide = curves(300e3)

    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    ax.semilogx(f, 10 * np.log10(pv), color=GREEN, lw=1.6, label="VCO 贡献（高通，带外 -20 dB/dec）")
    ax.semilogx(f, 10 * np.log10(pr), color=ORANGE, lw=1.6, label="参考/CP 贡献（低通，$\\times N$）")
    ax.semilogx(f, tot, color=PRIMARY, lw=2.6, label="总噪声（$\\omega_c=100$ kHz 最优）")
    ax.semilogx(f, tot_narrow, color=SECONDARY, lw=1.6, ls="--", label="总噪声（$\\omega_c=30$ kHz 偏窄）")
    ax.semilogx(f, tot_wide, color=PURPLE, lw=1.6, ls="-.", label="总噪声（$\\omega_c=300$ kHz 偏宽）")
    ax.axvline(100e3, color=GREY, ls=":", lw=1.2)
    ax.plot([100e3], [-98.2], "o", color="#333333", ms=5)
    ax.text(112e3, -83, "交点：$\\omega_{c,opt}\\approx 100$ kHz", fontsize=9, color="#333333")
    ax.annotate("偏窄：VCO 噪声压不住", xy=(1e4, -86.5), xytext=(1.3e3, -80), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("偏宽：参考/CP 噪声直通", xy=(1e6, -115.8), xytext=(1.3e6, -104), fontsize=8.5, color=PURPLE,
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.set_xlim(1e3, 1e7)
    ax.set_ylim(-155, -76)
    ax.set_xlabel("偏移频率 (Hz)")
    ax.set_ylabel("输出相位噪声 (dBc/Hz)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title("总输出相位噪声：两类贡献的交点决定最优带宽", fontsize=10)
    return save(fig, "4.31.1", "pll-noise-crossover", output_dir)


def _lock_time_example(output_dir: Path | None) -> Path:
    """算一遍：锁定时间 36 ns 与 9 μs 的对比与代入过程。"""
    wn = 2 * np.pi * 100e3
    zeta = 0.707
    t_freq_ns = 0.1 / (2 * np.pi * zeta * wn) * 1e9
    t_phase_ns = 4 / (zeta * wn) * 1e9
    t_lock_ns = t_freq_ns + t_phase_ns

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.35, 1.0])
    labels = ["$t_{freq}$ 频率锁定", "$t_{phase}$ 相位锁定", "$t_{lock}$ 总锁定"]
    vals = [t_freq_ns, t_phase_ns, t_lock_ns]
    colors = [ORANGE, PRIMARY, GREEN]
    y = [2, 1, 0]
    ax1.barh(y, vals, color=colors, height=0.55, alpha=0.85)
    ax1.set_xscale("log")
    ax1.set_yticks(y, labels)
    ax1.set_xlim(10, 3e4)
    ax1.set_xlabel("时间 (ns，对数刻度)")
    ax1.grid(True, axis="x", which="both", ls="--")
    ax1.text(t_freq_ns * 1.3, 2, "36 ns", va="center", fontsize=9, color=ORANGE)
    ax1.text(t_phase_ns * 1.15, 1, "9 μs", va="center", fontsize=9, color=PRIMARY)
    ax1.text(t_lock_ns * 1.15, 0, "$\\approx$ 9 μs", va="center", fontsize=9, color=GREEN)
    ax1.annotate("相位项慢约 250 倍", xy=(t_phase_ns * 0.5, 1.35), xytext=(40, 0.55), fontsize=8.8,
                 color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax1.set_title("(a) 两段时间对比（对数坐标）", fontsize=9.5)

    ax2.axis("off")
    lines = [
        "已知：$\\omega_n=2\\pi\\times100$ kHz，",
        "$\\zeta=0.707$，频差/推频 $=0.1$",
        "",
        "$t_{freq}=0.1/(2\\pi\\zeta\\omega_n)=36$ ns",
        "$t_{phase}=4/(\\zeta\\omega_n)=9$ μs",
        "$t_{lock}=t_{freq}+t_{phase}$",
        "$\\quad\\approx 9.04$ μs $\\approx 9$ μs",
        "",
        "合理性检查：相位项慢约 250 倍，",
        "总锁定时间几乎全由相位锁定决定",
    ]
    ax2.text(0.04, 0.95, "\n".join(lines), va="top", ha="left", fontsize=9.2, linespacing=1.55,
             bbox=dict(boxstyle="round,pad=0.5", facecolor="#F7F9FC", edgecolor=GREY, lw=1.0),
             transform=ax2.transAxes)
    ax2.set_title("(b) 代入过程与合理性检查", fontsize=9.5)
    return save(fig, "4.31.1", "pll-lock-time-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    _noise_transfer(ax)
    fig.tight_layout()

    return [
        save_dot(LOOP, "4.31.1", "pll-loop-model", output_dir),
        save_svg(fig, "4.31.1", "pll-noise-transfer", output_dir),
        _open_loop_bode(output_dir),
        _closed_loop_lp(output_dir),
        _lock_transient(output_dir),
        _noise_injection(output_dir),
        _bandwidth_opt(output_dir),
        _lock_time_example(output_dir),
    ]
