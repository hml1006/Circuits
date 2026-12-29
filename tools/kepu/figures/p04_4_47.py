"""4.47 RFIC 发射机与版图：发射链路与版图分区。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.47"]

DOT = r"""
digraph tx {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.36;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7];

  dac [label="DAC\n数字→模拟", fillcolor="#FFF4E0", color="#D55E00"];
  lpf [label="基带滤波\n去采样镜像"];
  iq  [label="I/Q 上变频\n×cos / ×(-sin)", fillcolor="#E8F5EE", color="#009E73"];
  sum [label="Σ", shape=circle, style="filled", fillcolor="#E8F5EE", color="#009E73", width=0.46, fixedsize=true];
  vga [label="可变增益\nVGA"];
  pa  [label="PA\n功率放大", fillcolor="#FDE8D7", color="#D55E00"];
  ant [label="匹配网络\n→ 天线", fillcolor="#F2F2F2", color="#777777"];
  lo  [label="LO = f_RF", shape=ellipse, style="filled", fillcolor="#F5E6F0", color="#CC79A7"];

  dac -> lpf -> iq -> sum -> vga -> pa -> ant;
  lo -> iq [style=dashed, label="正交本振"];
  iq -> sum [label="I"];
  iq -> sum [label="Q", style=dashed];
}
"""


def _chain(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.47", "tx-chain", output_dir)


def _layout(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.4, 5.6))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(
        Rectangle((0.3, 0.55), 9.9, 5.5, facecolor="#FAFAFA", edgecolor="#444444", linewidth=1.5)
    )
    ax.text(0.45, 6.2, "芯片版图分区（俯视）", fontsize=12, fontweight="bold", color="#333333")

    zones = [
        (0.55, 3.45, "RF 区", "#FDE8D7", SECONDARY),
        (3.75, 2.35, "模拟/偏置", "#EAF2F8", PRIMARY),
        (6.35, 3.55, "数字/基带", "#E8F5EE", ACCENT),
    ]
    for x, w, label, fc, ec in zones:
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.8), w, 4.9, boxstyle="round,pad=0.02",
                facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        label_y = 5.05 if label.startswith("RF") else 5.36
        ax.text(x + w / 2, label_y, label, ha="center", va="center", fontsize=10, color=ec)

    ax.add_patch(
        Rectangle((0.72, 0.98), 3.05, 4.52, fill=False, edgecolor=SECONDARY,
                  linewidth=1.2, linestyle="--")
    )
    ax.text(2.24, 1.14, "保护环 + 深 N 阱", ha="center", fontsize=8.5, color=SECONDARY)

    # 片上螺旋电感（示意）
    import numpy as np

    theta = np.linspace(0, 4.6 * np.pi, 240)
    r = 0.12 + 0.115 * theta / np.pi
    ax.plot(1.55 + r * np.cos(theta), 3.45 + r * np.sin(theta), color=PRIMARY, linewidth=1.4)
    ax.text(1.55, 2.42, "螺旋电感", ha="center", fontsize=8.5, color=PRIMARY)

    blocks = [
        (2.72, 3.85, "PA", SECONDARY),
        (2.72, 2.35, "匹配", "#666666"),
        (0.95, 1.45, "VCO", PRIMARY),
    ]
    for x, y, label, ec in blocks:
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.38, y - 0.22), 0.76, 0.44, boxstyle="round,pad=0.02",
                facecolor="white", edgecolor=ec, linewidth=1.2,
            )
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=9, color=ec)

    # 键合盘
    for x in (1.1, 3.0, 5.2, 7.4, 9.3):
        ax.add_patch(Rectangle((x - 0.18, 6.12), 0.36, 0.22, facecolor="#DDDDDD",
                               edgecolor="#777777", linewidth=0.9))
    ax.text(5.3, 6.55, "键合盘 / 电源地", ha="center", fontsize=8.5, color="#666666")

    ax.add_patch(
        FancyArrowPatch((3.05, 4.10), (3.0, 6.08), arrowstyle="-|>", color=SECONDARY,
                        linewidth=1.4, mutation_scale=11)
    )


    ax.add_patch(
        FancyArrowPatch((7.0, 3.3), (4.35, 3.3), arrowstyle="-|>", color=ACCENT,
                        linewidth=1.2, linestyle="--", mutation_scale=10)
    )
    ax.text(5.68, 3.1, "数字噪声", fontsize=8.5, color=ACCENT, ha="center")
    ax.text(5.68, 2.72, "被保护环/地屏蔽挡住", fontsize=8, color="#666666", ha="center")

    ax.text(0.45, 0.2, "原则：RF 区靠边、模拟居中、数字远离；大电流走线按 Jmax 加宽。",
            fontsize=8.5, color="#555555")

    return save_svg(fig, "4.47", "rfic-layout", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.47）：发射机架构、频谱、仿真与版图
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREY, GREEN, ORANGE, PURPLE, SKY, circuit, panel_grid, point, save


def _box(ax, xy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=8.3, color="#111111"):
    from matplotlib.patches import FancyBboxPatch

    x, y = xy
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc, edgecolor=ec, lw=1.3,
        )
    )
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=color)


def _arrow(ax, p0, p1, color="#333333", lw=1.4, ls="-", style="-|>"):
    ax.annotate(
        "", xy=p1, xytext=p0,
        arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls, shrinkA=1, shrinkB=1),
    )


def _ground(ax, x, y_top, y_bottom, color="#555555", width=0.42):
    ax.plot([x, x], [y_top, y_bottom], color=color, lw=1.2)
    for k, frac in enumerate((1.0, 0.62, 0.28)):
        yy = y_bottom - k * 0.09
        ax.plot([x - width * frac / 2, x + width * frac / 2], [yy, yy], color=color, lw=1.2)


def _square_spiral(turns=3, step=0.55):
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    x = y = 0.0
    pts = [(0.0, 0.0)]
    length = step
    for i in range(turns * 4):
        dx, dy = dirs[i % 4]
        x += dx * length
        y += dy * length
        pts.append((x, y))
        if i % 2 == 1:
            length += step
    pts = np.array(pts, dtype=float)
    pts -= pts.mean(axis=0)
    return pts


def _tx_arch_compare(output_dir: Path | None) -> Path:
    """1. 三种发射机架构并排：直接上变频、偏移锁相、极化调制。"""
    fig, axes = panel_grid(3, ncols=1, width=10.2, height=2.35)
    for ax in axes:
        ax.set_xlim(0, 10.4)
        ax.set_ylim(0, 3.0)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("(a) 直接上变频：基带一步搬到 RF，LO = $f_{RF}$", fontsize=9.5, loc="left")
    y = 2.0
    blocks = [(0.75, 1.0, "DAC"), (2.1, 1.25, "基带滤波"), (3.65, 1.35, "I/Q 上变频"),
              (5.25, 0.95, "合成"), (6.55, 0.95, "VGA"), (7.85, 0.9, "PA"), (9.35, 1.0, "天线")]
    for x, w, lab in blocks:
        fc = "#FDE8D7" if lab == "PA" else ("#FFF4E0" if lab == "DAC" else "#EAF2F8")
        ec = SECONDARY if lab == "PA" else (ORANGE if lab == "DAC" else PRIMARY)
        _box(ax, (x, y), w, 0.66, lab, fc=fc, ec=ec, fontsize=8.2)
    for (x0, w0, _), (x1, w1, _) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax, (x0 + w0 / 2, y), (x1 - w1 / 2, y))
    ax.plot([3.65], [0.55], "o", color=PURPLE, ms=5)
    ax.text(3.65, 0.2, "LO = $f_{RF}$", ha="center", fontsize=8.5, color=PURPLE)
    _arrow(ax, (3.65, 0.72), (3.65, y - 0.35), color=PURPLE, ls="--")
    ax.annotate("LO 泄漏 / PA 牵引", xy=(7.85, y - 0.35), xytext=(6.55, 0.62), fontsize=8.0,
                color=SECONDARY, arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2, ls="--"))
    ax.text(9.15, 0.55, "一步到位，最怕泄漏与牵引", ha="center", fontsize=7.6, color="#555555")

    ax = axes[1]
    ax.set_title("(b) 偏移锁相：VCO 锁到偏移频率，反馈先混频再分频", fontsize=9.5, loc="left")
    y = 2.05
    blocks = [(0.75, 0.95, "f_ref"), (2.05, 0.85, "PFD"), (3.35, 0.8, "LF"),
              (4.75, 0.95, "VCO"), (6.85, 0.85, "PA"), (8.75, 0.95, "天线")]
    for x, w, lab in blocks:
        fc = "#FDE8D7" if lab == "PA" else "#EAF2F8"
        ec = SECONDARY if lab == "PA" else PRIMARY
        _box(ax, (x, y), w, 0.66, lab, fc=fc, ec=ec, fontsize=8.3)
    for (x0, w0, _), (x1, w1, _) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax, (x0 + w0 / 2, y), (x1 - w1 / 2, y))
    _arrow(ax, (5.45, y - 0.33), (5.45, 1.02))
    _box(ax, (5.45, 0.72), 1.1, 0.56, "混频", fc="#F5E6F0", ec=PURPLE, fontsize=8.2)
    _arrow(ax, (4.9, 0.72), (4.38, 0.72))
    _box(ax, (3.85, 0.72), 1.0, 0.56, "$\\div N$", fc="#EAF2F8", ec=PRIMARY, fontsize=8.6)
    ax.plot([3.35, 2.05], [0.72, 0.72], color="#333333", lw=1.3)
    _arrow(ax, (2.05, 0.72), (2.05, y - 0.33))
    _box(ax, (7.05, 0.72), 1.35, 0.56, "$f_{offset}$", fc="#F5E6F0", ec=PURPLE, fontsize=8.4)
    _arrow(ax, (6.38, 0.72), (6.0, 0.72))
    ax.text(5.2, 0.14, "锁定条件：$f_{VCO} = N f_{ref} + f_{offset}$；VCO 输出即 RF，只适合恒包络",
            ha="center", fontsize=7.9, color="#555555")

    ax = axes[2]
    ax.set_title("(c) 极化调制：幅度 $A(t)$ 与相位 $\\phi(t)$ 分成两路走", fontsize=9.5, loc="left")
    _box(ax, (0.75, 1.9), 1.0, 0.66, "基带", fc="#FFF4E0", ec=ORANGE, fontsize=8.2)
    _box(ax, (2.35, 1.9), 1.5, 0.66, "极坐标变换\n($A$, $\\phi$)", fontsize=8.0)
    _box(ax, (4.55, 2.55), 1.7, 0.62, "相位调制 VCO/PLL", fontsize=7.8)
    _box(ax, (4.55, 1.2), 1.7, 0.62, "幅度/电源调制", fontsize=7.8, fc="#FFF4E0", ec=ORANGE)
    _box(ax, (6.95, 2.55), 1.25, 0.62, "开关 PA", fc="#FDE8D7", ec=SECONDARY, fontsize=8.0)
    _box(ax, (8.85, 2.55), 1.0, 0.62, "天线", fontsize=8.0)
    _arrow(ax, (1.25, 1.9), (1.6, 1.9))
    _arrow(ax, (3.1, 2.05), (3.7, 2.45))
    _arrow(ax, (3.1, 1.75), (3.7, 1.3))
    _arrow(ax, (5.4, 2.55), (6.32, 2.55))
    _arrow(ax, (5.4, 1.2), (6.95, 2.24), color=ORANGE)
    ax.text(6.15, 1.55, "调制 $V_{DD}$", fontsize=7.8, color="#B05A00")
    _arrow(ax, (7.58, 2.55), (8.35, 2.55))
    ax.text(5.2, 0.35, "两路需严格时间对齐；包络带宽是 RF 带宽的 3-5 倍", ha="center", fontsize=7.9, color="#555555")
    return save(fig, "4.47", "tx-arch-compare", output_dir)


def _direct_conv_tx(output_dir: Path | None) -> Path:
    """1.1 直接上变频链路（替换 ASCII 示意图），标出四类挑战点。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=3.5)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 4.1)
    ax.axis("off")
    y = 2.2
    blocks = [(0.75, 0.95, "DAC"), (2.05, 1.25, "基带滤波"), (3.6, 1.4, "I/Q 上变频"),
              (5.2, 0.95, "合成"), (6.5, 0.95, "VGA"), (7.8, 0.9, "PA"), (9.25, 1.0, "天线")]
    for x, w, lab in blocks:
        fc = "#FDE8D7" if lab == "PA" else ("#FFF4E0" if lab == "DAC" else "#EAF2F8")
        ec = SECONDARY if lab == "PA" else (ORANGE if lab == "DAC" else PRIMARY)
        _box(ax, (x, y), w, 0.68, lab, fc=fc, ec=ec, fontsize=8.4)
    for (x0, w0, _), (x1, w1, _) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax, (x0 + w0 / 2, y), (x1 - w1 / 2, y))
    ax.plot([3.6], [0.75], "o", color=PURPLE, ms=5)
    ax.text(3.6, 0.38, "LO = $f_{RF}$", ha="center", fontsize=8.6, color=PURPLE)
    _arrow(ax, (3.6, 0.92), (3.6, y - 0.36), color=PURPLE, ls="--")

    top_notes = [
        (3.25, 3.55, "I/Q 失配\n$\\to$ 镜像（要求 IRR > 40 dB）", (3.6, 2.58), SECONDARY),
        (6.55, 3.55, "PA 非线性\n$\\to$ 频谱再生 / ACLR", (7.7, 2.58), SECONDARY),
        (9.15, 3.55, "LO 泄漏\n经 PA/开关到天线", (9.25, 2.58), SECONDARY),
    ]
    for tx, ty, txt, xy, color in top_notes:
        ax.annotate(txt, xy=xy, xytext=(tx, ty), ha="center", fontsize=7.9, color=color,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, ls="--"))
    ax.annotate("PA 大信号牵引 VCO", xy=(4.1, 1.12), xytext=(5.6, 1.55), ha="center", fontsize=8.0,
                color=SECONDARY, arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2, ls="--",
                                                 connectionstyle="arc3,rad=-0.25"))
    ax.set_title("直接上变频发射链路：LO = $f_{RF}$，四个红色虚线是主要挑战点", fontsize=10)
    return save(fig, "4.47", "direct-conv-tx", output_dir)


def _tx_spectrum(output_dir: Path | None) -> Path:
    """1.1 发射频谱：有用信号、镜像、LO 泄漏与 ACLR 肩部。"""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    x = np.linspace(-8, 8, 1200)
    for c in (-3.7, 3.7):
        hump = -35 - 8 * ((x - c) / 1.3) ** 2
        mask = (x > c - 1.9) & (x < c + 1.9)
        ax.fill_between(x[mask], -62, hump[mask], color=GREEN, alpha=0.25, lw=0)
        ax.plot(x[mask], hump[mask], color=GREEN, lw=1.2)
    ax.axhline(-62, color=GREY, ls=":", lw=1.0)
    ax.plot([0, 0], [-62, -25], color=SECONDARY, lw=2.4)
    ax.plot([0], [-25], "o", color=SECONDARY, ms=5)
    ax.plot([1, 1], [-62, 0], color=PRIMARY, lw=2.4)
    ax.plot([1], [0], "o", color=PRIMARY, ms=5)
    ax.plot([-1, -1], [-62, -42], color=ORANGE, lw=2.0, ls="--")
    ax.plot([-1], [-42], "o", color=ORANGE, ms=5)
    ax.annotate("有用信号 +1 MHz", xy=(1, 0), xytext=(2.1, 2.5), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.0))
    ax.annotate("LO 泄漏\n（中心载波）", xy=(0, -25), xytext=(-3.1, -11), fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.0))
    ax.annotate("镜像 -1 MHz\n（约 -42 dBc）", xy=(-1, -42), xytext=(-7.7, -25), fontsize=8.2, color=ORANGE,
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.0))
    ax.annotate("ACLR 肩部\n（PA 非线性）", xy=(3.7, -35), xytext=(4.5, -20), fontsize=8.2, color=GREEN,
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.0))
    ax.annotate("", xy=(1, -53), xytext=(-1, -53),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax.text(0, -59, "相差 > 40 dB（IRR > 40 dB）", ha="center", fontsize=8.2, color="#333333",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.5))
    ax.text(7.8, -60, "噪声本底（示意）", ha="right", fontsize=8.0, color="#666666")
    ax.set_xlim(-8, 8)
    ax.set_ylim(-70, 9)
    ax.set_xlabel("相对 2.4 GHz 的频率偏移 (MHz)")
    ax.set_ylabel("相对有用信号的功率 (dBc)")
    ax.grid(True, ls="--")
    handles = [
        Line2D([], [], color=PRIMARY, lw=2.2, label="有用信号"),
        Line2D([], [], color=ORANGE, lw=2.0, ls="--", label="镜像"),
        Line2D([], [], color=SECONDARY, lw=2.2, label="LO 泄漏"),
        Patch(facecolor=GREEN, alpha=0.35, label="ACLR 肩部"),
        Line2D([], [], color=GREY, lw=1.0, ls=":", label="噪声本底"),
    ]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=7.8, ncol=2)
    ax.set_title("发射频谱：LO 泄漏、镜像与 PA 非线性造成的 ACLR 扩展", fontsize=10)
    return save(fig, "4.47", "tx-spectrum", output_dir)


def _offset_pll_tx(output_dir: Path | None) -> Path:
    """1.2 偏移锁相发射机（替换 ASCII 示意图），标锁定条件。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.6)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    y = 2.45
    blocks = [(0.85, 1.0, "$f_{ref}$"), (2.25, 0.9, "PFD"), (3.6, 0.85, "LF"),
              (5.05, 1.0, "VCO"), (7.2, 0.9, "PA"), (9.15, 1.0, "天线")]
    for x, w, lab in blocks:
        fc = "#FDE8D7" if lab == "PA" else ("#F5E6F0" if lab == "$f_{ref}$" else "#EAF2F8")
        ec = SECONDARY if lab == "PA" else (PURPLE if lab == "$f_{ref}$" else PRIMARY)
        _box(ax, (x, y), w, 0.68, lab, fc=fc, ec=ec, fontsize=8.6)
    for (x0, w0, _), (x1, w1, _) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax, (x0 + w0 / 2, y), (x1 - w1 / 2, y))
    _arrow(ax, (5.75, y - 0.34), (5.75, 1.33))
    _box(ax, (5.75, 1.05), 1.15, 0.56, "混频", fc="#F5E6F0", ec=PURPLE, fontsize=8.4)
    _arrow(ax, (5.18, 1.05), (4.53, 1.05))
    _box(ax, (4.0, 1.05), 1.0, 0.56, "$\\div N$", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    ax.plot([3.5, 2.25], [1.05, 1.05], color="#333333", lw=1.3)
    _arrow(ax, (2.25, 1.05), (2.25, y - 0.34))
    _box(ax, (7.45, 1.05), 1.45, 0.56, "$f_{offset}$", fc="#F5E6F0", ec=PURPLE, fontsize=8.6)
    _arrow(ax, (6.73, 1.05), (6.33, 1.05))
    ax.annotate("反馈取 VCO 输出", xy=(5.75, 1.75), xytext=(4.55, 1.78), fontsize=8.0, color="#444444",
                arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9))
    ax.annotate("PA 直接放大 VCO 输出", xy=(6.1, y + 0.34), xytext=(6.1, 3.05), fontsize=8.0,
                color=SECONDARY, arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=0.9, ls="--"))
    ax.text(5.1, 0.42, "锁定条件：$f_{VCO} = N f_{ref} + f_{offset}$", ha="center", fontsize=8.6, color=PRIMARY)
    ax.text(5.1, 0.12, "仅适合恒包络信号（如 GMSK）；非恒包络（如 OFDM）需结合极化调制",
            ha="center", fontsize=8.0, color="#555555")
    ax.set_title("偏移锁相发射机：反馈经混频扣掉 $f_{offset}$ 再分频，VCO 锁在偏移频率上", fontsize=10)
    return save(fig, "4.47", "offset-pll-tx", output_dir)


def _polar_tx(output_dir: Path | None) -> Path:
    """1.3 极化调制：幅度/相位两路分解与合路。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    t = np.linspace(0, 4, 1200)
    A = 0.45 + 0.35 * np.sin(2 * np.pi * 0.32 * t + 0.4) ** 2
    phi = 0.9 * np.sin(2 * np.pi * 0.22 * t)
    carrier = A * np.cos(2 * np.pi * 5 * t + phi)
    ax1.plot(t, carrier, color=PRIMARY, lw=0.9, label="RF 波形")
    ax1.plot(t, A, color=ORANGE, lw=1.8, ls="--", label="包络 $A(t)$")
    ax1.plot(t, -A, color=ORANGE, lw=1.8, ls="--")
    ax1.set_xlim(0, 4)
    ax1.set_ylim(-1.1, 1.25)
    ax1.set_xlabel("时间（示意）")
    ax1.set_ylabel("幅度")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=8)
    ax1.set_title("极坐标分解：包络 $A(t)$ 与相位 $\\phi(t)$", fontsize=9.5)

    ax2.set_xlim(0, 10.4)
    ax2.set_ylim(0.2, 3.5)
    ax2.axis("off")
    _box(ax2, (0.8, 2.0), 0.95, 0.68, "基带", fc="#FFF4E0", ec=ORANGE, fontsize=8.4)
    _box(ax2, (2.4, 2.0), 1.5, 0.68, "极坐标变换\n($A$, $\\phi$)", fontsize=8.0)
    _box(ax2, (4.7, 2.75), 2.2, 0.64, "相位调制 VCO/PLL", fontsize=7.6)
    _box(ax2, (4.7, 1.25), 2.0, 0.64, "幅度/电源调制", fontsize=7.8, fc="#FFF4E0", ec=ORANGE)
    _box(ax2, (7.0, 2.75), 1.25, 0.64, "开关 PA", fc="#FDE8D7", ec=SECONDARY, fontsize=8.2)
    _box(ax2, (8.95, 2.75), 1.0, 0.64, "天线", fontsize=8.2)
    _arrow(ax2, (1.3, 2.0), (1.62, 2.0))
    _arrow(ax2, (3.17, 2.15), (3.6, 2.6))
    _arrow(ax2, (3.17, 1.85), (3.68, 1.4))
    _arrow(ax2, (5.8, 2.75), (6.37, 2.75))
    _arrow(ax2, (5.72, 1.25), (7.0, 2.42), color=ORANGE)
    ax2.text(6.35, 1.65, "调制 $V_{DD}$", fontsize=8.0, color="#B05A00")
    _arrow(ax2, (7.65, 2.75), (8.43, 2.75))
    ax2.text(5.0, 0.62, "两路延时必须严格对齐", ha="center", fontsize=8.2, color=SECONDARY)
    ax2.text(5.0, 0.32, "包络带宽是 RF 带宽的 3-5 倍", ha="center", fontsize=8.0, color="#555555")
    ax2.set_title("幅度与相位分开处理，在 PA 处合路", fontsize=9.5)
    return save(fig, "4.47", "polar-tx", output_dir)


def _qpsk_tx_freqplan(output_dir: Path | None) -> Path:
    """走一遍：2.4 GHz 直接上变频的频率规划与功率预算。"""
    from matplotlib.lines import Line2D

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.7)

    f = np.linspace(2.392, 2.408, 1600)
    for c in (2.4034, 2.3966):
        hump = -35 - 8 * ((f - c) / 0.0015) ** 2
        mask = (f > c - 0.0024) & (f < c + 0.0024)
        ax1.fill_between(f[mask], -70, hump[mask], color=GREEN, alpha=0.25, lw=0)
        ax1.plot(f[mask], hump[mask], color=GREEN, lw=1.1)
    ax1.axhline(-62, color=GREY, ls=":", lw=1.0)
    tones = [(2.400, -25, SECONDARY, "LO 泄漏", "o", "-"),
             (2.401, 0, PRIMARY, "有用信号", "o", "-"),
             (2.399, -45, ORANGE, "镜像", "o", "--")]
    for ft, lvl, c, lab, mk, ls in tones:
        ax1.plot([ft, ft], [-62, lvl], color=c, lw=2.2, ls=ls)
        ax1.plot([ft], [lvl], mk, color=c, ms=5)
    ax1.annotate("LO 2.400 GHz\n泄漏 -25 dBc", xy=(2.400, -25), xytext=(2.3935, -12),
                 fontsize=8.0, color=SECONDARY, arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=0.9))
    ax1.annotate("有用 2.401 GHz\n0 dBc", xy=(2.401, 0), xytext=(2.4022, 3),
                 fontsize=8.0, color=PRIMARY, arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=0.9))
    ax1.annotate("镜像 2.399 GHz\n-45 dBc", xy=(2.399, -45), xytext=(2.3922, -36),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.9))
    ax1.text(2.4048, -58, "ACLR 肩部", fontsize=7.8, color=GREEN)
    ax1.set_xlim(2.392, 2.408)
    ax1.set_ylim(-70, 9)
    ax1.set_xlabel("频率 (GHz)")
    ax1.set_ylabel("相对有用信号功率 (dBc)")
    ax1.grid(True, ls="--")
    ax1.set_title("频率规划：2.4 GHz LO 加 1 MHz 基带", fontsize=9.5)

    stages = ["DAC", "滤波", "上变频", "VGA", "PA", "天线"]
    levels = [-10, -10, -10, 0, 20, 20]
    xs = np.arange(len(stages))
    ax2.plot(xs, levels, color=PRIMARY, lw=1.8, marker="o", ms=5)
    ax2.axhline(0, color=GREY, ls=":", lw=1.0)
    ax2.axhline(20, color=GREY, ls=":", lw=1.0)
    ax2.annotate("PA 增益 20 dB\n0 dBm 到 20 dBm（100 mW）", xy=(4, 20), xytext=(1.3, 23),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=0.9))
    ax2.annotate("匹配网络：输出阻抗\n变换到 50 $\\Omega$", xy=(5, 20), xytext=(3.2, 8),
                 fontsize=8.0, color=PRIMARY,
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=0.9))
    ax2.set_xticks(xs, stages)
    ax2.set_xlim(-0.4, 5.4)
    ax2.set_ylim(-15, 28)
    ax2.set_xlabel("链路节点")
    ax2.set_ylabel("功率 (dBm)")
    ax2.grid(True, ls="--")
    ax2.set_title("功率预算：VGA 输出 0 dBm，PA 放大到 20 dBm", fontsize=9.5)
    return save(fig, "4.47", "qpsk-tx-freqplan", output_dir)


def _rfic_sim_four(output_dir: Path | None) -> Path:
    """2. 四类 RF 仿真并排：S 参数、HB、包络、EM。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.2)

    # (a) S 参数
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    _box(ax, (5, 3.4), 3.4, 1.9, "二端口\n网络", fontsize=9.5)
    _arrow(ax, (0.6, 4.1), (3.3, 4.1))
    ax.text(0.7, 4.35, "$a_1$", fontsize=10, color=PRIMARY)
    _arrow(ax, (3.3, 2.7), (0.6, 2.7), color=SECONDARY)
    ax.text(0.7, 2.15, "$b_1$", fontsize=10, color=SECONDARY)
    _arrow(ax, (9.4, 4.1), (6.7, 4.1))
    ax.text(8.9, 4.35, "$a_2$", fontsize=10, color=PRIMARY)
    _arrow(ax, (6.7, 2.7), (9.4, 2.7), color=SECONDARY)
    ax.text(8.9, 2.15, "$b_2$", fontsize=10, color=SECONDARY)
    ax.text(5, 1.15, "小信号线性：频域 $S_{11}$ / $S_{21}$", ha="center", fontsize=8.2, color="#333333")
    ax.text(5, 0.55, "适用：LNA、匹配网络、滤波器", ha="center", fontsize=7.9, color="#666666")
    ax.set_title("(a) S 参数：小信号线性", fontsize=9.5)

    # (b) HB
    ax = axes[1]
    ks = np.arange(1, 6)
    amps = [1.0, 0.35, 0.18, 0.10, 0.06]
    ax.bar(ks, amps, width=0.55, color=PRIMARY, alpha=0.75)
    ax.set_xticks(ks, ["$f_0$", "$2f_0$", "$3f_0$", "$4f_0$", "$5f_0$"])
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("谐波幅度（归一化）")
    ax.set_xlabel("谐波次数")
    ax.grid(True, axis="y", ls="--")
    ax.text(3.0, 0.92, "非线性周期稳态", ha="center", fontsize=8.2, color="#333333")
    ax.text(0.5, -0.34, "适用：PA、混频器、振荡器", ha="center", fontsize=7.9, color="#666666",
            transform=ax.transAxes)
    ax.set_title("(b) 谐波平衡 HB：各次谐波一次解出", fontsize=9.5)

    # (c) Envelope
    ax = axes[2]
    t = np.linspace(0, 6, 1200)
    env = 0.3 + 0.7 * np.exp(-((t - 3) / 1.1) ** 2)
    sig = env * np.cos(2 * np.pi * 8 * t)
    ax.plot(t, sig, color=PRIMARY, lw=0.8, label="RF 波形")
    ax.plot(t, env, color=ORANGE, lw=1.8, ls="--", label="慢包络 $A(t)$")
    ax.plot(t, -env, color=ORANGE, lw=1.8, ls="--")
    ax.set_xlim(0, 6)
    ax.set_ylim(-1.1, 1.25)
    ax.set_xlabel("时间")
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=7.8)
    ax.set_title("(c) 包络仿真：载波 HB + 包络 SPICE", fontsize=9.5)
    ax.text(0.5, -0.34, "适用：EVM、ACLR、星座图", ha="center", fontsize=7.9, color="#666666",
            transform=ax.transAxes)

    # (d) EM
    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    pts = _square_spiral(turns=2, step=0.32)
    ax.plot(5.0 + pts[:, 0], 3.6 + pts[:, 1], color=PRIMARY, lw=4.0, solid_capstyle="butt")
    for yy in np.linspace(2.2, 4.9, 6):
        ax.plot([3.0, 7.0], [yy, yy], color="#DDDDDD", lw=0.6, zorder=0)
    for xx in np.linspace(3.0, 7.0, 6):
        ax.plot([xx, xx], [2.2, 4.9], color="#DDDDDD", lw=0.6, zorder=0)
    ax.text(5, 1.15, "无源结构提取 S 参数", ha="center", fontsize=8.2, color="#333333")
    ax.text(5, 0.55, "适用：电感、变压器、传输线、键合线", ha="center", fontsize=7.9, color="#666666")
    ax.set_title("(d) 电磁仿真 EM：无源寄生", fontsize=9.5)
    return save(fig, "4.47", "rfic-sim-four", output_dir)


def _sparam_twoport(output_dir: Path | None) -> Path:
    """2.2 二端口 S 参数定义、S11/S21 曲线与 Smith 圆图。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.9, height=3.6)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    _box(ax1, (5, 3.2), 2.8, 2.1, "二端口\n网络", fontsize=9.5)
    _arrow(ax1, (0.7, 3.9), (3.5, 3.9), color=PRIMARY)
    ax1.text(0.8, 4.2, "$a_1$（入射）", fontsize=8.8, color=PRIMARY)
    _arrow(ax1, (3.5, 2.5), (0.7, 2.5), color=SECONDARY)
    ax1.text(0.8, 1.85, "$b_1$（出射）", fontsize=8.8, color=SECONDARY)
    _arrow(ax1, (9.3, 3.9), (6.5, 3.9), color=PRIMARY)
    ax1.text(7.1, 4.2, "$a_2$（入射）", fontsize=8.8, color=PRIMARY)
    _arrow(ax1, (6.5, 2.5), (9.3, 2.5), color=SECONDARY)
    ax1.text(7.1, 1.85, "$b_2$（出射）", fontsize=8.8, color=SECONDARY)
    ax1.text(5, 0.75, "$b = S \\cdot a$：行是出、列是入", ha="center", fontsize=8.2, color="#333333")
    ax1.set_title("(a) 二端口波的进出定义", fontsize=9.5)

    R0, L, C = 50.0, 5e-9, 0.88e-12
    f = np.linspace(1e9, 4e9, 600)
    w = 2 * np.pi * f
    Z = R0 + 1j * (w * L - 1 / (w * C))
    gamma = (Z - R0) / (Z + R0)
    s11 = 20 * np.log10(np.maximum(np.abs(gamma), 1e-3))
    s21 = 10 * np.log10(np.maximum(1 - np.abs(gamma) ** 2, 1e-4))
    ax2.plot(f / 1e9, s11, color=PRIMARY, lw=1.8, label="$|S_{11}|$（反射）")
    ax2.plot(f / 1e9, s21, color=GREEN, lw=1.8, label="$|S_{21}|$（传输）")
    ax2.axvline(2.4, color=GREY, ls="--", lw=1.0)
    ax2.plot([2.4], [0], "o", color=GREEN, ms=5)
    ax2.annotate("2.4 GHz 匹配点\n$|S_{11}|$ 最低、$|S_{21}|$ 最高", xy=(2.4, 0), xytext=(1.06, -27),
                 fontsize=7.9, color="#333333", arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.9))
    ax2.set_xlim(1, 4)
    ax2.set_ylim(-42, 4)
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("dB")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=7.8)
    ax2.set_title("(b) $S_{11}$ 与 $S_{21}$ 随频率变化", fontsize=9.5)

    th = np.linspace(0, 2 * np.pi, 400)
    ax3.plot(np.cos(th), np.sin(th), color="#333333", lw=1.2)
    for r in (0.2, 0.5, 1.0, 2.0, 5.0):
        c, rad = r / (1 + r), 1 / (1 + r)
        ax3.plot(c + rad * np.cos(th), rad * np.sin(th), color="#DDDDDD", lw=0.8)
    for xv in (-5, -2, -1, -0.5, 0.5, 1, 2, 5):
        cx, cy, rad = 1.0, 1.0 / xv, 1.0 / abs(xv)
        ang = np.linspace(0, 2 * np.pi, 720)
        xs = cx + rad * np.cos(ang)
        ys = cy + rad * np.sin(ang)
        inside = xs**2 + ys**2 <= 1.0001
        ax3.plot(np.where(inside, xs, np.nan), np.where(inside, ys, np.nan), color="#DDDDDD", lw=0.8)
    ax3.plot(gamma.real, gamma.imag, color=PRIMARY, lw=1.8)
    ax3.plot([0], [0], "o", color=SECONDARY, ms=6)
    ax3.annotate("2.4 GHz：$S_{11} \\approx 0$", xy=(0, 0), xytext=(-0.95, -0.55),
                 fontsize=7.9, color=SECONDARY, arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=0.9))
    ax3.plot([gamma[0].real], [gamma[0].imag], "o", color=PRIMARY, ms=4)
    ax3.plot([gamma[-1].real], [gamma[-1].imag], "o", color=PRIMARY, ms=4)
    ax3.text(gamma[0].real - 0.05, gamma[0].imag - 0.17, "1 GHz", fontsize=7.5, color=PRIMARY, ha="center")
    ax3.text(gamma[-1].real + 0.05, gamma[-1].imag + 0.10, "4 GHz", fontsize=7.5, color=PRIMARY, ha="center")
    ax3.set_xlim(-1.1, 1.1)
    ax3.set_ylim(-1.1, 1.1)
    ax3.set_aspect("equal")
    ax3.axis("off")
    ax3.set_title("(c) Smith 圆图：$S_{11}$ 轨迹", fontsize=9.5)
    return save(fig, "4.47", "sparam-twoport", output_dir)


def _envelope_sim(output_dir: Path | None) -> Path:
    """2.4 包络仿真：慢包络乘快载波，时域与频域各看什么。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3)

    t = np.linspace(0, 6, 1200)
    env = 0.3 + 0.7 * np.exp(-((t - 3) / 1.1) ** 2)
    sig = env * np.cos(2 * np.pi * 8 * t)
    ax1.plot(t, sig, color=PRIMARY, lw=0.8, label="调制后 RF 波形")
    ax1.plot(t, env, color=ORANGE, lw=1.8, ls="--", label="慢包络 $A(t)$")
    ax1.plot(t, -env, color=ORANGE, lw=1.8, ls="--")
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-1.1, 1.25)
    ax1.set_xlabel("时间（示意）")
    ax1.set_ylabel("幅度")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=8)
    ax1.set_title("时域：慢包络 $A(t)$ 乘快载波", fontsize=9.5)

    f = np.linspace(-3, 3, 600)
    spec = np.exp(-(f / 1.0) ** 2)
    ax2.fill_between(f, 0, spec, color=PRIMARY, alpha=0.25, lw=0)
    ax2.plot(f, spec, color=PRIMARY, lw=1.8)
    ax2.axvline(0, color=GREY, ls="--", lw=1.0)
    ax2.text(0, 1.06, "载波 $f_c$", ha="center", fontsize=8.5, color="#555555")
    ax2.annotate("调制边带", xy=(0.9, 0.45), xytext=(1.35, 0.78), fontsize=8.2, color=PRIMARY,
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=0.9))
    ax2.text(-2.9, 0.88, "载波由 HB 求，包络由 SPICE 求\n一次得到 EVM / ACLR", fontsize=8.0, color="#333333")
    ax2.set_xlim(-3, 3)
    ax2.set_ylim(0, 1.2)
    ax2.set_xlabel("相对载波频率 (MHz)")
    ax2.set_ylabel("幅度（示意）")
    ax2.grid(True, ls="--")
    ax2.set_title("频域：载波与调制边带", fontsize=9.5)
    return save(fig, "4.47", "envelope-sim", output_dir)


def _substrate_isolation(output_dir: Path | None) -> Path:
    """3.2 衬底隔离剖面：噪声路径与保护环、深 N 阱、屏蔽层。"""
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.add_patch(Rectangle((0.25, 0.45), 9.7, 1.95, facecolor="#EFEFEF", edgecolor="#666666", lw=1.2))
    ax.text(0.5, 0.5, "P 型衬底（公共、可导电）", fontsize=8.5, color="#555555")
    _box(ax, (1.75, 2.95), 1.85, 1.1, "数字/基带\n（噪声源）", fc="#E8F5EE", ec=ACCENT, fontsize=8.6)
    _box(ax, (8.1, 2.95), 2.1, 1.1, "RF 敏感电路\n（VCO / LNA）", fc="#FDE8D7", ec=SECONDARY, fontsize=8.6)

    for gx in (0.38, 2.78):
        ax.add_patch(Rectangle((gx, 1.2), 0.36, 1.2, facecolor="#D9D9D9", edgecolor="#555555", lw=1.0))
    ax.text(1.9, 1.15, "保护环（p+ 接地）", ha="center", fontsize=8.0, color="#444444")
    ax.plot([2.96, 2.96], [2.4, 2.72], color="#555555", lw=1.2)
    for k, frac in enumerate((1.0, 0.62, 0.28)):
        yy = 2.72 - k * 0.09
        ax.plot([2.96 - 0.21 * frac, 2.96 + 0.21 * frac], [yy, yy], color="#555555", lw=1.2)
    ax.text(2.96, 2.95, "GND", ha="center", fontsize=7.5, color="#555555")

    ax.add_patch(Rectangle((6.55, 1.45), 3.25, 0.95, facecolor="#EAF2F8", edgecolor=PRIMARY,
                           lw=1.3, hatch="///"))
    ax.text(8.15, 1.92, "深 N 阱（隔离桶）", ha="center", va="center", fontsize=8.2, color=PRIMARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.78, pad=1))
    ax.add_patch(Rectangle((9.55, 2.4), 0.25, 0.3, facecolor="#CFE3F2", edgecolor=PRIMARY, lw=1.0))
    ax.plot([9.67, 9.67], [2.7, 3.45], color=PRIMARY, lw=1.1)
    ax.text(9.67, 3.55, "VDD", ha="center", fontsize=7.5, color=PRIMARY)

    ax.add_patch(Rectangle((6.85, 3.82), 2.55, 0.12, facecolor="#999999", edgecolor="#555555", lw=0.9))
    ax.text(8.12, 4.12, "接地屏蔽层", ha="center", fontsize=8.2, color="#444444")
    _ground(ax, 9.2, 3.94, 4.35, width=0.34)
    ax.text(9.2, 4.58, "GND", ha="center", fontsize=7.4, color="#555555")

    ax.add_patch(FancyArrowPatch((1.7, 2.4), (2.78, 1.62), arrowstyle="-|>", mutation_scale=12,
                                 color=SECONDARY, lw=1.6, ls="--", connectionstyle="arc3,rad=-0.18"))
    ax.plot([2.82, 2.82], [1.35, 1.95], color=SECONDARY, lw=3.0)
    ax.text(1.75, 0.82, "1. 保护环就近吸收", fontsize=8.0, color=SECONDARY)
    ax.add_patch(FancyArrowPatch((3.15, 1.75), (6.5, 1.75), arrowstyle="-|>", mutation_scale=12,
                                 color=GREY, lw=1.3, ls="--"))
    ax.plot([6.52, 6.52], [1.35, 2.15], color=SECONDARY, lw=3.0)
    ax.text(4.95, 2.02, "2. 深 N 阱阻断", fontsize=8.0, color="#444444")
    ax.add_patch(FancyArrowPatch((2.75, 3.35), (6.78, 3.45), arrowstyle="-|>", mutation_scale=12,
                                 color=SECONDARY, lw=1.4, ls="--", connectionstyle="arc3,rad=-0.2"))
    ax.plot([6.76, 6.76], [3.2, 3.72], color=SECONDARY, lw=3.0)
    ax.text(4.95, 4.35, "3. 屏蔽层挡住上方耦合", fontsize=8.0, color=SECONDARY)

    for cx in np.arange(4.6, 7.3, 0.55):
        ax.plot([cx], [0.78], "o", color="#555555", ms=4)
    ax.text(5.95, 0.56, "衬底接触阵列（多点接地降低衬底阻抗）", ha="center", fontsize=8.0, color="#555555")
    ax.text(5.1, 0.16, "要点：数字/RF 边界用深 N 阱 + 保护环 + 物理距离 > 100 $\\mu$m；高阻衬底或 SOI 可进一步切断衬底通路。",
            ha="center", fontsize=8.1, color="#444444")
    ax.set_title("衬底噪声的耦合路径与三种阻断手段（剖面示意）", fontsize=10)
    return save(fig, "4.47", "substrate-isolation", output_dir)


def _power_decoupling(output_dir: Path | None) -> Path:
    """3.3 电源去耦网络（替换 ASCII 示意图）与阻抗-频率曲线。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.05, 1.2])

    def decap(d):
        d += elm.Line().at((0.0, 3.2)).right().length(0.8)
        d += elm.Dot().at((0.8, 3.2))
        d += elm.Capacitor().at((0.8, 3.2)).down().length(1.6).label("1 $\\mu$F\nPCB", loc="bottom", fontsize=7.4)
        d += elm.Ground().at((0.8, 1.6))
        d += elm.Line().at((0.8, 3.2)).right().length(1.0)
        d += elm.Inductor2().right().length(1.6).label("键合线\n约 1 nH", loc="top", fontsize=7.6)
        d += elm.Line().right().length(0.4)
        d += elm.Dot()
        d += elm.Line().at((3.8, 3.2)).right().length(0.4)
        d += elm.Capacitor().at((4.2, 3.2)).down().length(1.6).label("10 nF", loc="bottom", fontsize=7.4)
        d += elm.Ground().at((4.2, 1.6))
        d += elm.Line().at((4.2, 3.2)).right().length(1.5)
        d += elm.Dot().at((5.7, 3.2))
        d += elm.Capacitor().at((5.7, 3.2)).down().length(1.6).label("100 pF", loc="bottom", fontsize=7.4)
        d += elm.Ground().at((5.7, 1.6))
        d += elm.Line().at((5.7, 3.2)).right().length(1.5)
        d += elm.Dot().at((7.2, 3.2))
        d += elm.Capacitor().at((7.2, 3.2)).down().length(1.6).label("1 pF", loc="bottom", fontsize=7.4)
        d += elm.Ground().at((7.2, 1.6))
        d += elm.Line().at((7.2, 3.2)).right().length(0.9)
        d += elm.Label().at((8.7, 3.2)).label("至电路", fontsize=8.0)

    circuit(ax1, decap, fontsize=8.5)
    ax1.set_title("多层去耦：PCB 电容 + 键合线 + 片上电容", fontsize=9.3)

    f = np.logspace(5, 10, 1200)
    w = 2 * np.pi * f
    Lbw, Lpcb = 1e-9, 1e-9
    Zpcb = 1j * w * Lpcb + 1 / (1j * w * 1e-6)
    Zchip = 1 / (1j * w * (10e-9 + 100e-12 + 1e-12))
    Ztot = 1 / (1 / Zpcb + 1 / (1j * w * Lbw + Zchip))
    ax2.loglog(f, np.abs(Ztot), color=PRIMARY, lw=2.0)
    ax2.text(4e8, 18.0, "总阻抗（含键合线）", fontsize=7.2, color=PRIMARY, ha="left",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2))
    for C, lab, col, fx, fy in ((1e-6, "PCB 1 $\\mu$F", ORANGE, 1e6, 0.45),
                                (10e-9, "10 nF", GREEN, 1e7, 5.0),
                                (100e-12, "100 pF", SKY, 2e8, 30.0),
                                (1e-12, "1 pF", PURPLE, 2e9, 250.0)):
        ax2.loglog(f, 1 / (w * C), ls="--", lw=1.0, color=col, alpha=0.75)
        ax2.text(fx, fy, lab, fontsize=7.2, color=col, ha="left")
    ax2.loglog(f, w * Lbw, ls=":", color=GREY, lw=1.4)
    ax2.text(3e8, 5.0, "键合线 1 nH", fontsize=7.2, color="#666666", ha="left")
    for f0 in (3.56e7, 5.01e7):
        ax2.axvline(f0, color=SECONDARY, ls=":", lw=1.0)
    box = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5)
    ax2.annotate("并联谐振峰 35.6 MHz\nPCB 与片上电容经键合线互相顶住", xy=(3.56e7, 39.9),
                 xytext=(1.2e5, 1.1e2), fontsize=7.2, color=SECONDARY, bbox=box,
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=0.9))
    ax2.annotate("串联谐振谷 50 MHz\n键合线 + 片上电容", xy=(5.01e7, 3.1e-4),
                 xytext=(1.2e8, 1.5e-3), fontsize=7.2, color=PRIMARY, bbox=box,
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=0.9))
    ax2.annotate("PCB 自谐振 5 MHz", xy=(5.0e6, 2.1e-5), xytext=(1.5e5, 1.6e-5),
                 fontsize=7.2, color=ORANGE, bbox=box,
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.9))
    ax2.set_xlim(1e5, 1e10)
    ax2.set_ylim(1e-5, 1e3)
    xticks = [1e5, 1e6, 1e7, 1e8, 1e9, 1e10]
    ax2.set_xticks(xticks, ["1e5", "1e6", "1e7", "1e8", "1e9", "1e10"])
    yticks = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1e0, 1e1, 1e2, 1e3]
    ax2.set_yticks(yticks, ["1e-5", "1e-4", "1e-3", "1e-2", "1e-1", "1", "10", "100", "1000"])
    ax2.minorticks_off()
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("阻抗 ($\\Omega$)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("去耦阻抗随频率变化：串联谐振谷与并联谐振峰", fontsize=9.3)
    return save(fig, "4.47", "power-decoupling", output_dir)


def _shielding_ground(output_dir: Path | None) -> Path:
    """3.4 屏蔽与接地：屏蔽信号线剖面与 PGS 电感剖面。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.8)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.4, 0.3), 9.2, 1.25, facecolor="#EFEFEF", edgecolor="#666666", lw=1.0))
    ax1.text(0.7, 0.6, "衬底", fontsize=8.2, color="#555555")
    ax1.add_patch(Rectangle((0.4, 1.55), 9.2, 0.14, facecolor="#999999", edgecolor="#555555", lw=0.9))
    ax1.text(0.7, 1.9, "底层接地金属", fontsize=8.0, color="#444444")
    ax1.add_patch(Rectangle((0.4, 1.69), 9.2, 1.38, facecolor="#FAFAFA", edgecolor="#BBBBBB", lw=0.8))
    ax1.text(1.05, 2.35, "氧化物", fontsize=8.0, color="#777777")
    for vx in (3.15, 6.6):
        for yy in np.arange(1.72, 3.02, 0.26):
            ax1.add_patch(Rectangle((vx, yy), 0.22, 0.2, facecolor="#777777", edgecolor="none"))
    ax1.add_patch(Rectangle((0.4, 3.07), 2.97, 0.22, facecolor="#999999", edgecolor="#555555", lw=0.9))
    ax1.add_patch(Rectangle((6.82, 3.07), 2.78, 0.22, facecolor="#999999", edgecolor="#555555", lw=0.9))
    ax1.add_patch(Rectangle((4.2, 3.07), 1.6, 0.22, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.2))
    ax1.text(5.0, 3.58, "顶层信号线", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(1.85, 3.58, "顶层接地", ha="center", fontsize=8.2, color="#444444")
    ax1.text(8.2, 3.58, "顶层接地", ha="center", fontsize=8.2, color="#444444")
    ax1.annotate("接地过孔墙", xy=(3.26, 2.45), xytext=(1.1, 2.75), fontsize=7.9, color="#444444",
                 arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9))
    ax1.text(5.0, 1.1, "上下接地金属 + 两侧过孔墙把电场约束在信号线周围", ha="center",
             fontsize=7.8, color="#555555")
    ax1.set_title("(a) 屏蔽 RF 信号线剖面（GCPW / 屏蔽微带）", fontsize=9.3)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 4.6)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.4, 0.3), 9.2, 1.15, facecolor="#EFEFEF", edgecolor="#666666", lw=1.0))
    ax2.text(0.7, 0.55, "衬底", fontsize=8.2, color="#555555")
    ax2.add_patch(Rectangle((0.4, 1.45), 9.2, 1.6, facecolor="#FAFAFA", edgecolor="#BBBBBB", lw=0.8))
    ax2.text(0.75, 2.7, "氧化物", fontsize=8.0, color="#777777")
    for sx in np.arange(0.75, 9.0, 0.6):
        ax2.add_patch(Rectangle((sx, 1.45), 0.32, 0.14, facecolor="#999999", edgecolor="#555555", lw=0.6))
    ax2.annotate("PGS：图案接地屏蔽\n切槽切断衬底涡流", xy=(5.15, 1.52), xytext=(6.1, 0.72),
                 fontsize=7.8, color="#444444", arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9))
    for cx in (2.4, 4.6, 6.8):
        ax2.add_patch(Rectangle((cx, 3.05), 0.85, 0.36, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.2))
    ax2.text(5.0, 3.72, "顶层厚金属线圈", ha="center", fontsize=8.2, color=SECONDARY)
    ax2.set_title("(b) 螺旋电感剖面：下方加 PGS", fontsize=9.3)
    ax2.set_xlabel("要点：PGS 降低衬底损耗但增加对地电容；高频多点接地，数字地与模拟地单点汇合。", fontsize=7.8)
    return save(fig, "4.47", "shielding-ground", output_dir)


def _spiral_inductor(output_dir: Path | None) -> Path:
    """3.5 螺旋电感：版图参数、剖面与对称差分/堆叠对比。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.8, height=3.6)

    pts = _square_spiral(turns=3, step=0.55)
    pts = pts * (3.0 / 3.3)
    ax1.plot(pts[:, 0], pts[:, 1], color=PRIMARY, lw=5.2, solid_capstyle="butt", solid_joinstyle="miter")
    ax1.annotate("", xy=(-1.5, -1.95), xytext=(1.5, -1.95),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax1.text(0, -2.32, "$D_{out}$（外径）", ha="center", fontsize=8.0)
    ax1.annotate("$D_{in}$（内径）", xy=(0.35, 0.25), xytext=(1.95, -0.55), fontsize=7.8,
                 arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.9))
    ax1.annotate("W（线宽）", xy=(1.45, 1.35), xytext=(1.9, 1.9), fontsize=7.8,
                 arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.9))
    ax1.annotate("S（间距）", xy=(1.28, 0.35), xytext=(1.95, 0.75), fontsize=7.8,
                 arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.9))
    ax1.text(0, 0, "N = 3 圈", ha="center", va="center", fontsize=7.6, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1))
    ax1.text(0, -2.95, "N 升：L 与 R/C 同升；W 升：Q 升；S 增：互感与电容同升", ha="center",
             fontsize=7.0, color="#555555")
    ax1.set_xlim(-2.0, 3.4)
    ax1.set_ylim(-3.25, 2.4)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("(a) 方形螺旋版图：N、W、S、$D_{in}$", fontsize=9.3)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 4.4)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.5, 0.4), 9.0, 1.1, facecolor="#EFEFEF", edgecolor="#666666", lw=1.0))
    ax2.text(0.8, 0.65, "衬底", fontsize=8.0, color="#555555")
    ax2.add_patch(Rectangle((0.5, 1.5), 9.0, 1.6, facecolor="#FAFAFA", edgecolor="#BBBBBB", lw=0.8))
    ax2.text(0.85, 2.7, "氧化物", fontsize=8.0, color="#777777")
    for sx in np.arange(0.85, 9.2, 0.65):
        ax2.add_patch(Rectangle((sx, 1.5), 0.34, 0.14, facecolor="#999999", edgecolor="#555555", lw=0.6))
    ax2.annotate("PGS（图案接地屏蔽）", xy=(5.1, 1.57), xytext=(5.6, 1.0),
                 fontsize=7.7, color="#444444", arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9))
    for cx in (2.0, 4.4, 6.8):
        ax2.add_patch(Rectangle((cx, 3.05), 0.85, 0.4, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.2))
    ax2.text(5.0, 3.78, "顶层厚金属（最厚，Q 最高）", ha="center", fontsize=8.0, color=SECONDARY)
    ax2.set_title("(b) 剖面：顶层厚金属 + PGS", fontsize=9.3)

    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 4.6)
    ax3.axis("off")
    p2 = _square_spiral(turns=2, step=0.32)
    p2 = p2 * 0.85
    ax3.plot(2.2 + p2[:, 0], 3.0 + p2[:, 1], color=PRIMARY, lw=3.2, solid_capstyle="butt")
    ax3.plot(3.1 - p2[:, 0], 3.0 + p2[:, 1], color=SECONDARY, lw=3.2, solid_capstyle="butt")
    ax3.text(2.65, 1.75, "对称差分", ha="center", fontsize=8.2, color="#333333")
    ax3.text(2.65, 1.3, "Q 提升 20%-40%", ha="center", fontsize=7.6, color="#555555")
    ax3.plot(7.5 + p2[:, 0], 3.0 + p2[:, 1], color=PRIMARY, lw=3.2, solid_capstyle="butt")
    ax3.plot(7.65 + p2[:, 0], 2.85 + p2[:, 1], color=ORANGE, lw=2.6, ls="--", solid_capstyle="butt")
    ax3.text(7.55, 1.75, "堆叠（多层并联）", ha="center", fontsize=8.2, color="#333333")
    ax3.text(7.55, 1.3, "电阻降、Q 升；寄生电容增", ha="center", fontsize=7.6, color="#555555")
    ax3.text(5.0, 0.45, "蓝实线：顶层；橙虚线：下层或镜像支路", ha="center", fontsize=7.4, color="#666666")
    ax3.set_title("(c) 对称差分 vs 堆叠", fontsize=9.3)
    return save(fig, "4.47", "spiral-inductor", output_dir)


def _onchip_transformer(output_dir: Path | None) -> Path:
    """3.5.2 片上变压器：同心/交织/堆叠版图与匝比、阻抗变换。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.7)

    ax1.set_xlim(0, 12)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")

    def square_ring(cx, cy, s, color, lw=2.4, ls="-"):
        xs = [cx - s, cx + s, cx + s, cx - s, cx - s]
        ys = [cy - s, cy - s, cy + s, cy + s, cy - s]
        ax1.plot(xs, ys, color=color, lw=lw, ls=ls)

    square_ring(2.0, 2.9, 1.15, PRIMARY)
    square_ring(2.0, 2.9, 0.62, SECONDARY)
    ax1.plot([0.8], [2.9], "o", color=PRIMARY, ms=4)
    ax1.plot([2.0], [4.05], "o", color=SECONDARY, ms=4)
    ax1.text(2.0, 1.15, "同心", ha="center", fontsize=8.4, color="#333333")
    ax1.text(2.0, 0.72, "初/次级内外套叠", ha="center", fontsize=7.4, color="#555555")

    for k, s in enumerate((1.15, 0.88, 0.61, 0.34)):
        square_ring(6.0, 2.9, s, PRIMARY if k % 2 == 0 else SECONDARY, lw=2.0)
    ax1.text(6.0, 1.15, "交织", ha="center", fontsize=8.4, color="#333333")
    ax1.text(6.0, 0.72, "初/次级逐匝交替", ha="center", fontsize=7.4, color="#555555")

    square_ring(10.0, 2.9, 1.15, PRIMARY, lw=2.4)
    square_ring(10.15, 2.75, 1.0, ORANGE, lw=2.0, ls="--")
    ax1.text(10.0, 1.15, "堆叠", ha="center", fontsize=8.4, color="#333333")
    ax1.text(10.0, 0.72, "上下层重合，k 高、电容大", ha="center", fontsize=7.4, color="#555555")
    ax1.text(6.0, 0.22, "耦合系数 $k$ 典型 0.6-0.9，由绕组几何决定", ha="center", fontsize=7.8, color="#444444")
    ax1.set_title("(a) 三种绕组版图：同心 / 交织 / 堆叠", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    for i in range(4):
        y0 = 2.2 + i * 0.55
        th = np.linspace(-np.pi / 2, np.pi / 2, 60)
        ax2.plot(2.7 + 0.38 * np.sin(th), y0 + 0.27 * np.cos(th), color=PRIMARY, lw=1.8)
        ax2.plot(6.3 - 0.38 * np.sin(th), y0 + 0.27 * np.cos(th), color=SECONDARY, lw=1.8)
    ax2.plot([4.15, 4.15], [2.0, 4.75], color="#555555", lw=1.2)
    ax2.plot([4.45, 4.45], [2.0, 4.75], color="#555555", lw=1.2)
    ax2.plot([2.45], [4.55], "o", color=PRIMARY, ms=5)
    ax2.plot([6.55], [4.55], "o", color=SECONDARY, ms=5)
    ax2.text(2.3, 4.85, "初级 $N_1$", ha="center", fontsize=8.4, color=PRIMARY)
    ax2.text(6.7, 4.85, "次级 $N_2$", ha="center", fontsize=8.4, color=SECONDARY)
    ax2.text(5.0, 5.5, "匝比 $n = N_1/N_2$，阻抗变换比 $n^2$：$Z_1 = n^2 Z_2$",
             ha="center", fontsize=8.6, color="#333333")
    ax2.text(5.0, 1.45, "耦合系数 $k$：0.6-0.9（几何决定）", ha="center", fontsize=8.2, color="#444444")
    ax2.text(5.0, 0.85, "应用：PA 阻抗变换（1:3 到 1:5）", ha="center", fontsize=8.2, color="#444444")
    ax2.text(5.0, 0.3, "LNA 输入巴伦、功率合成", ha="center", fontsize=8.2, color="#444444")
    ax2.set_title("(b) 变压器符号：匝比与阻抗变换", fontsize=9.5)
    return save(fig, "4.47", "onchip-transformer", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _chain(output_dir),
        _layout(output_dir),
        _tx_arch_compare(output_dir),
        _direct_conv_tx(output_dir),
        _tx_spectrum(output_dir),
        _offset_pll_tx(output_dir),
        _polar_tx(output_dir),
        _qpsk_tx_freqplan(output_dir),
        _rfic_sim_four(output_dir),
        _sparam_twoport(output_dir),
        _envelope_sim(output_dir),
        _substrate_isolation(output_dir),
        _power_decoupling(output_dir),
        _shielding_ground(output_dir),
        _spiral_inductor(output_dir),
        _onchip_transformer(output_dir),
    ]
