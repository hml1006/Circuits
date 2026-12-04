"""4.32 开关电容电路：两相时钟与电荷转移、等效电阻、非理想误差。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.32"]


def _clock(ax):
    t = np.linspace(0, 4, 4000)
    period = 1.0
    phi1 = ((t % period) < 0.4).astype(float)
    phi2 = (((t % period) >= 0.5) & ((t % period) < 0.9)).astype(float)

    ax.step(t, phi1 + 1.35, where="post", color=PRIMARY, lw=1.8)
    ax.step(t, phi2, where="post", color=SECONDARY, lw=1.8)
    ax.text(0.12, 2.44, "$\\phi_1$", fontsize=10, color=PRIMARY)
    ax.text(0.65, 1.12, "$\\phi_2$", fontsize=10, color=SECONDARY)
    ax.text(0.05, 0.55, "非交叠间隙", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 4)
    ax.set_ylim(-0.15, 2.6)
    ax.set_yticks([0, 1, 1.35, 2.35])
    ax.set_yticklabels(["0", "1", "0", "1"])
    ax.set_xlabel("时间（周期 $T_s$）")
    ax.set_ylabel("时钟电平")
    ax.grid(True, ls="--")
    ax.set_title("两相非交叠时钟：先断后合", fontsize=10)


def _charge(ax):
    t = np.linspace(0, 3, 3000)
    period = 1.0
    phase = t % period
    current = np.where(phase < 0.05, 1.0, 0.0)
    current = current + np.where((phase > 0.5) & (phase < 0.55), -1.0, 0.0)

    ax.step(t, current, where="post", color=PRIMARY, lw=1.4)
    ax.fill_between(t, 0, current, step="post", color=PRIMARY, alpha=0.20)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.annotate("", xy=(0.5, 0.55), xytext=(0.02, 0.55),
                arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.1})
    ax.text(0.24, 0.62, "$\\Delta Q=C\\Delta V$", fontsize=9, color=SECONDARY, ha="center")
    ax.text(0.6, -0.45, "每周期搬一次电荷", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_xlabel("时间（周期 $T_s$）")
    ax.set_ylabel("归一化电流")
    ax.grid(True, ls="--")
    ax.set_title("电荷转移形成电流脉冲，平均后等效为电阻", fontsize=10)


def _req(ax):
    fs = np.logspace(3, 7, 400)
    for cap, color in ((1e-12, PRIMARY), (10e-12, SECONDARY),
                       (20e-12, OKABE_ITO["orange"]), (100e-12, ACCENT)):
        ax.loglog(fs, 1 / (fs * cap), color=color, lw=1.9, label=f"C = {cap*1e12:g} pF")
    ax.plot([1e6], [5e4], "o", color=OKABE_ITO["orange"], ms=6)
    ax.annotate("1 MHz、20 pF → 50 kΩ", xy=(1e6, 5e4), xytext=(2.2e3, 2.2e4),
                fontsize=8.5, color=OKABE_ITO["orange"],
                arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 1.0})
    ax.set_xlabel("时钟频率 $f_s$ (Hz)")
    ax.set_ylabel("等效电阻 $R_{eq}$ (Ω)")
    ax.set_ylim(1e2, 1e9)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("$R_{eq}=1/(f_sC)$：调频率就是调电阻", fontsize=10)


def _settling(ax):
    t_ns = np.linspace(0, 80, 800)
    threshold = 2**-13
    for gbw, color in ((10e6, SECONDARY), (30e6, PRIMARY), (100e6, ACCENT)):
        tau_ns = 1e9 / (2 * np.pi * gbw)
        ax.semilogy(t_ns, np.exp(-t_ns / tau_ns), color=color, lw=1.8,
                    label=f"GBW = {gbw/1e6:.0f} MHz")
    ax.axhline(threshold, color=OKABE_ITO["grey"], ls="--", lw=1.1)
    ax.text(58, threshold * 1.3, "12 bit 半 LSB", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("归一化建立误差")
    ax.set_xlim(0, 80)
    ax.set_ylim(1e-6, 1.2)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("有限 GBW 决定建立时间", fontsize=10)


def _errors(ax):
    cap = np.logspace(np.log10(0.2e-12), np.log10(20e-12), 400)
    kt_c = np.sqrt(1.38e-23 * 300 / cap)
    injection = 50e-15 / cap

    ax.loglog(cap * 1e12, injection, color=SECONDARY, lw=1.9, label="电荷注入 $Q_{inj}/C$")
    ax.loglog(cap * 1e12, kt_c, color=PRIMARY, lw=1.9, label="kT/C 噪声（rms）")
    ax.axhline(2.0 / 4096, color=ACCENT, ls="--", lw=1.1)
    ax.text(0.22, 2.0 / 4096 * 1.35, "12 bit LSB（2 V 满量程）", fontsize=8.5, color=ACCENT)
    ax.text(1.3, 30e-3, "注入 ≈ 1/C", fontsize=8.5, color=SECONDARY)
    ax.text(3.0, 1.2e-4, "kT/C ∝ 1/√C", fontsize=8.5, color=PRIMARY)
    ax.set_xlabel("采样电容 $C$ (pF)")
    ax.set_ylabel("误差电压 (V)")
    ax.set_xlim(0.2, 20)
    ax.set_ylim(1e-6, 1)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, prop={"size": 9})
    ax.set_title("电容越大：注入误差降得快，kT/C 降得慢", fontsize=10)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1 = plt.figure(figsize=(11.2, 6.2))
    gs = fig1.add_gridspec(2, 2, height_ratios=[1.0, 1.05], hspace=0.36, wspace=0.24)
    _clock(fig1.add_subplot(gs[0, 0]))
    _charge(fig1.add_subplot(gs[0, 1]))
    _req(fig1.add_subplot(gs[1, :]))
    fig1.tight_layout()

    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5),
                                    gridspec_kw={"wspace": 0.26})
    _settling(ax1)
    _errors(ax2)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.32", "sc-equivalent-resistor", output_dir),
        save_svg(fig2, "4.32", "sc-nonidealities", output_dir),
    ]
