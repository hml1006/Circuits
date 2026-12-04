"""5.12 通信系统概述：数字通信收发链与调制/信道频谱。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.12"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fontsize=9.5):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.3,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize)


def _arrow(ax, start, end, color=OKABE_ITO["grey"], lw=1.3):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            color=color,
            linewidth=lw,
        )
    )


def _comm_chain(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.5, 5.6)
    ax.axis("off")

    top_y = 3.7
    _box(ax, 0.2, top_y, 1.5, 0.75, "信源")
    _box(ax, 2.1, top_y, 1.6, 0.75, "信源编码")
    _box(ax, 4.1, top_y, 1.6, 0.75, "信道编码")
    _box(ax, 6.1, top_y, 1.4, 0.75, "调制")
    _box(ax, 8.2, top_y, 1.6, 0.75, "信道", fc="#FBE3D6", ec=SECONDARY)

    labels = ["数字化", "压缩", "加冗余", "搬频"]
    for i, text in enumerate(labels):
        x0 = [1.7, 3.7, 5.7, 7.5][i]
        x1 = [2.1, 4.1, 6.1, 8.2][i]
        _arrow(ax, (x0, top_y + 0.37), (x1, top_y + 0.37))
        ax.text((x0 + x1) / 2, top_y + 0.80, text, ha="center",
                fontsize=8.3, color=OKABE_ITO["grey"])

    bot_y = 1.6
    _box(ax, 8.2, bot_y, 1.6, 0.75, "解调")
    _box(ax, 6.1, bot_y, 1.6, 0.75, "信道译码")
    _box(ax, 4.1, bot_y, 1.6, 0.75, "信源译码")
    _box(ax, 2.1, bot_y, 1.6, 0.75, "信宿")

    _arrow(ax, (9.0, top_y), (9.0, bot_y + 0.75), color=SECONDARY)
    ax.text(9.08, 2.75, "衰减 + 噪声", fontsize=8.5, color=SECONDARY,
            rotation=90, va="center")
    _arrow(ax, (8.2, bot_y + 0.37), (7.7, bot_y + 0.37))
    ax.text(7.95, bot_y + 0.80, "判决", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])
    _arrow(ax, (6.1, bot_y + 0.37), (5.7, bot_y + 0.37))
    ax.text(5.9, bot_y + 0.80, "纠错", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])
    _arrow(ax, (4.1, bot_y + 0.37), (3.7, bot_y + 0.37))
    ax.text(3.9, bot_y + 0.80, "还原", ha="center", fontsize=8.3,
            color=OKABE_ITO["grey"])

    ax.add_patch(
        FancyBboxPatch(
            (8.05, 5.0),
            0.55,
            0.36,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="#F6D6C8",
            edgecolor=SECONDARY,
            linewidth=1.2,
        )
    )
    ax.text(8.33, 5.18, "噪声", ha="center", va="center", fontsize=8.5)
    _arrow(ax, (8.33, 5.0), (9.0, 4.45), color=SECONDARY, lw=1.0)
    ax.text(6.3, 5.25, "发送端（数字 → 模拟）", fontsize=9.5, color=PRIMARY)
    ax.text(2.5, 0.85, "接收端（模拟 → 数字）", fontsize=9.5, color=PRIMARY)
    ax.text(5.0, 2.75, "同一条链的逆过程", ha="center", fontsize=10,
            color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.12", "comm-chain", output_dir)


def _modulation_channel(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.4))

    ax = axes[0]
    f = np.linspace(-3, 3, 1200)
    base = np.where(np.abs(f) <= 1.0, 1.0, 0.0)
    ax.fill_between(f, base, color="#9EC9E2", alpha=0.8)
    ax.plot(f, base, color=PRIMARY, linewidth=1.6)
    ax.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax.set_xlim(-3.2, 3.2)
    ax.set_ylim(0, 1.25)
    ax.set_xlabel("频率")
    ax.set_ylabel("幅度")
    ax.set_title("基带信号：能量集中在 0 附近")
    ax.grid(True, linestyle="--")
    ax.annotate("带宽 $B$", xy=(-0.5, 0.55), xytext=(-2.7, 0.95),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY))
    ax.annotate("", xy=(-1.0, 0.35), xytext=(1.0, 0.35),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY))

    ax = axes[1]
    fc = 4.0
    b = 1.0
    f2 = np.linspace(-6, 6, 1600)
    upper = np.where(np.abs(f2 - fc) <= b, 0.5, 0.0)
    lower = np.where(np.abs(f2 + fc) <= b, 0.5, 0.0)
    ax.fill_between(f2, upper, color="#9EC9E2", alpha=0.8)
    ax.fill_between(f2, lower, color="#9EC9E2", alpha=0.8)
    ax.plot(f2, upper, color=PRIMARY, linewidth=1.4)
    ax.plot(f2, lower, color=PRIMARY, linewidth=1.4)
    ax.axhline(0.13, color=OKABE_ITO["grey"], linewidth=1.1,
               linestyle="--")
    ax.text(-5.8, 0.19, "噪声底", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.annotate("", xy=(fc - b, 0.68), xytext=(fc + b, 0.68),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY))
    ax.text(fc, 0.74, "搬移到 $\\pm f_c$", ha="center", fontsize=9,
            color=SECONDARY)
    ax.set_xlim(-6, 6)
    ax.set_ylim(0, 1.25)
    ax.set_xlabel("频率")
    ax.set_ylabel("幅度")
    ax.set_title("调制后：频谱搬到载频，信道衰减并加噪")
    ax.set_xticks([-4, 0, 4])
    ax.set_xticklabels(["$-f_c$", "0", "$f_c$"])
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.12", "modulation-channel", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _comm_chain(output_dir),
        _modulation_channel(output_dir),
    ]
