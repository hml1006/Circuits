"""4.31 PLL 模拟前端：环路框图、环路滤波器 Bode、PFD/电荷泵时序。"""

from pathlib import Path

import numpy as np

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_dot,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["4.31"]

DOT = r"""
digraph pll {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.45;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.16,0.08"];
  edge [color="#333333", penwidth=1.2, arrowsize=0.8];

  ref  [label="参考时钟\nf_ref"];
  pfd  [label="鉴频鉴相器\nPFD"];
  cp   [label="电荷泵\nCP"];
  lf   [label="环路滤波器\nLF"];
  vco  [label="压控振荡器\nVCO"];
  div  [label="÷N 分频器"];
  out  [label="输出时钟\nf_out = N·f_ref"];

  ref -> pfd;
  pfd -> cp [label="UP / DN"];
  cp -> lf [label="I_CP"];
  lf -> vco [label="V_tune"];
  vco -> out;
  vco -> div [label="f_out"];
  div -> pfd [label="反馈"];
}
"""


def _loop_filter_bode(output_dir: Path | None) -> Path:
    """二阶 PPI 环路滤波器的阻抗幅频与相频。"""
    plt = setup_matplotlib()

    r1 = 1.4e3
    c1 = 1.2e-9
    c2 = 120e-12
    freq = np.logspace(3, 7.5, 900)
    s = 1j * 2 * np.pi * freq
    z_lf = (1 + s * r1 * c1) / (s * (c1 + c2) + s**2 * r1 * c1 * c2)

    fz = 1 / (2 * np.pi * r1 * c1)
    fp1 = 1 / (2 * np.pi * r1 * (c1 * c2 / (c1 + c2)))

    fig, (ax_mag, ax_ph) = plt.subplots(
        2, 1, figsize=(6.6, 5.0), sharex=True, gridspec_kw={"hspace": 0.18}
    )

    ax_mag.semilogx(freq, 20 * np.log10(np.abs(z_lf)), color=PRIMARY)
    ax_mag.set_ylabel("阻抗幅值 (dBΩ)")
    ax_mag.set_title("二阶 PLL 环路滤波器：零点抬相位，高频极点压纹波")
    ax_ph.semilogx(freq, np.angle(z_lf, deg=True), color=SECONDARY)
    ax_ph.set_ylabel("相位 (°)")
    ax_ph.set_xlabel("频率 (Hz)")

    for ax in (ax_mag, ax_ph):
        ax.axvline(fz, color=ACCENT, linestyle="--", linewidth=1.0)
        ax.axvline(fp1, color=OKABE_ITO["reddish_purple"], linestyle="--", linewidth=1.0)
        ax.grid(True, which="both", linestyle="--")
    ax_ph.set_ylim(-100, -10)

    ax_mag.text(
        fz,
        0.93,
        f"零点 $f_z$ ≈ {fz / 1e3:.0f} kHz",
        transform=ax_mag.get_xaxis_transform(),
        color=ACCENT,
        ha="right",
        va="top",
        fontsize=10,
    )
    ax_mag.text(
        fp1,
        0.93,
        f"高频极点 $f_{{p1}}$ ≈ {fp1 / 1e6:.1f} MHz",
        transform=ax_mag.get_xaxis_transform(),
        color=OKABE_ITO["reddish_purple"],
        ha="left",
        va="top",
        fontsize=10,
    )
    return save_svg(fig, "4.31", "loop-filter-bode", output_dir)


def _pfd_charge_pump_timing(output_dir: Path | None) -> Path:
    """参考超前反馈 15 ns 时，三态 PFD 与电荷泵的理想时序。"""
    plt = setup_matplotlib()

    period = 100.0  # ns，对应 10 MHz 参考
    delay = 15.0  # ns，反馈滞后量
    t = np.linspace(0, 3 * period, 1201)

    ref = ((t % period) < period / 2).astype(float)
    fb = (((t - delay) % period) < period / 2).astype(float)
    up = ((t % period) < delay).astype(float)
    cp_current = up * 100.0  # μA

    fig, axes = plt.subplots(
        4, 1, figsize=(6.8, 5.4), sharex=True, gridspec_kw={"hspace": 0.3}
    )

    axes[0].step(t, ref, where="post", color=PRIMARY)
    axes[0].set_ylabel("参考")
    axes[1].step(t, fb, where="post", color=SECONDARY)
    axes[1].set_ylabel("反馈")

    axes[2].step(t, up, where="post", color=SECONDARY, label="UP")
    axes[2].step(t, np.zeros_like(t), where="post", color=OKABE_ITO["grey"], label="DOWN")
    axes[2].set_ylabel("UP / DN")
    axes[2].set_ylim(-0.1, 1.45)
    axes[2].legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY})
    axes[2].annotate(
        "",
        xy=(0, 1.25),
        xytext=(delay, 1.25),
        arrowprops={"arrowstyle": "<->", "color": OKABE_ITO["grey"], "lw": 1.0},
    )
    axes[2].text(
        delay / 2,
        1.3,
        f"$\\Delta t$ = {delay:.0f} ns",
        ha="center",
        va="bottom",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )

    axes[3].fill_between(t, 0, cp_current, step="post", color=OKABE_ITO["sky_blue"], alpha=0.65)
    avg = 100.0 * delay / period
    axes[3].axhline(avg, color=ACCENT, linestyle="--", linewidth=1.1, label=f"平均 {avg:.0f} μA")
    axes[3].set_ylabel("$I_{CP}$ (μA)")
    axes[3].set_ylim(0, 115)
    axes[3].legend(loc="upper right", frameon=False, prop={"family": FONT_FAMILY})

    for ax in axes:
        ax.grid(True, linestyle="--")
        ax.set_yticks([0, 1])
    axes[0].set_title("PFD / 电荷泵时序：相位差 → 脉宽 → 平均电流")
    axes[3].set_xlabel("时间 (ns)")
    axes[3].set_xlim(0, 3 * period)
    axes[-1].set_xticks([0, 100, 200, 300])

    return save_svg(fig, "4.31", "pfd-cp-timing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "4.31", "pll-loop-block", output_dir),
        _loop_filter_bode(output_dir),
        _pfd_charge_pump_timing(output_dir),
    ]
