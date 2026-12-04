"""2.9 功率放大：乙类交越失真与甲乙类偏置。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.9"]


def _transfer(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, (ax_t, ax_w) = plt.subplots(1, 2, figsize=(10.6, 3.9))

    vbe = 0.6
    vi = np.linspace(-1.6, 1.6, 800)
    vo_b = np.where(np.abs(vi) <= vbe, 0.0, vi - np.sign(vi) * vbe)

    ax_t.axvspan(-vbe, vbe, color=SECONDARY, alpha=0.10)
    ax_t.plot(vi, vi, color=PRIMARY, label="甲乙类（加偏置）")
    ax_t.plot(vi, vo_b, color=SECONDARY, linestyle="--", label="乙类（无偏置）")
    ax_t.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.annotate(
        "死区 $\\pm0.6$ V\n两管均截止",
        xy=(0, 0),
        xytext=(-1.45, 0.85),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax_t.set_xlim(-1.6, 1.6)
    ax_t.set_ylim(-1.6, 1.6)
    ax_t.set_xlabel("输入电压 $v_i$ (V)")
    ax_t.set_ylabel("输出电压 $v_o$ (V)")
    ax_t.set_title("(a) 传输特性：偏置把死区填平")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="lower right", frameon=False, fontsize=8)

    t_ms = np.linspace(0, 2, 2000)
    vi_w = 1.2 * np.sin(2 * np.pi * t_ms)
    vo_bw = np.where(np.abs(vi_w) <= vbe, 0.0, vi_w - np.sign(vi_w) * vbe)
    ax_w.plot(t_ms, vi_w, color=OKABE_ITO["grey"], linestyle=":", label="输入 $v_i$")
    ax_w.plot(t_ms, vo_bw, color=SECONDARY, label="乙类输出")
    ax_w.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_w.annotate(
        "交越失真\n（缺口）",
        xy=(1.0, 0.0),
        xytext=(0.18, -1.35),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax_w.set_xlim(0, 2)
    ax_w.set_ylim(-1.5, 1.5)
    ax_w.set_xlabel("时间 $t$ (ms)，$f=1$ kHz")
    ax_w.set_ylabel("电压 (V)")
    ax_w.set_title("(b) 乙类输出在过零处丢失一段波形")
    ax_w.grid(True, linestyle="--")
    ax_w.legend(loc="upper right", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.9", "class-b-crossover", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_transfer(output_dir)]
