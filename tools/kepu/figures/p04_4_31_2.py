"""4.31.2 全集成 PLL：集成设计闭环与噪声耦合路径。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.31.2"]

PLL_FLOW = r"""
digraph pllflow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="1 规格：相位噪声 / 杂散 / 抖动 / 功耗", fillcolor="#FFF4E0", color="#D55E00"];
  loop [label="2 环路参数：带宽、相位裕度、分频比"];
  block [label="3 模块设计\nVCO / CP / PFD / 分频器"];
  budget [label="4 噪声预算：各模块分到多少"];
  layout [label="5 版图：匹配、屏蔽、去耦、电感"];
  post [label="6 提取寄生后仿真"];
  check [label="7 噪声 / 杂散 / 锁定达标？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> loop -> block -> budget -> layout -> post -> check;
  check -> sign [label=" 是"];
  check -> block [label=" 否：改模块 / 版图", style=dashed, color="#D55E00", fontcolor="#D55E00"];
}
"""


def _coupling_paths(output_dir: Path | None) -> Path:
    """数字开关、电源纹波与衬底噪声耦合进 PLL 敏感模块的路径。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(9.6, 4.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=8.8, dashed=False):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.04",
                facecolor=fc, edgecolor=ec, linewidth=1.3,
                linestyle="dashed" if dashed else "solid",
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    # 干扰源
    box(0.2, 3.65, 2.3, 0.9, "数字开关\nΔI / 地弹", "#F2F2F2", "#777777")
    box(0.2, 2.25, 2.3, 0.9, "DC-DC 纹波\n电源波动", "#F2F2F2", "#777777")
    box(0.2, 0.85, 2.3, 0.9, "衬底注入\n电阻 / 结电容", "#F2F2F2", "#777777")

    # PLL 模块
    box(4.0, 3.55, 2.2, 0.95, "VCO\n控制电压被调制", "#EAF2F8", PRIMARY)
    box(4.0, 2.15, 2.2, 0.95, "电荷泵\n电流被调制", "#EAF2F8", PRIMARY)
    box(4.0, 0.75, 2.2, 0.95, "分频器\n时序抖动", "#EAF2F8", PRIMARY)

    # 后果
    box(7.3, 3.55, 2.4, 0.95, "相位噪声上升", "#F5E6F0", OKABE_ITO["reddish_purple"])
    box(7.3, 2.15, 2.4, 0.95, "参考杂散", "#F5E6F0", OKABE_ITO["reddish_purple"])
    box(7.3, 0.75, 2.4, 0.95, "抖动 / 误码", "#F5E6F0", OKABE_ITO["reddish_purple"])

    for yc in (4.025, 2.625, 1.225):
        ax.add_patch(FancyArrowPatch((2.55, yc), (3.95, yc), arrowstyle="-|>",
                                     color=SECONDARY, lw=1.2, mutation_scale=10))
        ax.add_patch(FancyArrowPatch((6.25, yc), (7.25, yc),
                                     arrowstyle="-|>", color="#555555", lw=1.2,
                                     mutation_scale=10))

    # 抑制手段
    ax.text(0.2, 5.08, "抑制：LDO 净化电源 · 片内去耦 · 差分结构 · 保护环 / 深 N 阱 · 电源域隔离",
            fontsize=9, color=ACCENT, va="bottom")

    ax.text(5.0, 0.05, "噪声先耦合到敏感模块，再变成相位噪声、杂散和抖动",
            ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "4.31.2", "pll-noise-coupling", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.31.2）：衬底隔离、电源去耦、版图平面与杂散算例
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, arrow, panel_grid, point, save


def _box(ax, x, y, w, h, text, fc, ec, fs=9.0, lw=1.2, dashed=False, tc="#222222"):
    """带圆角的方框，可带居中文字。"""
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.03",
            facecolor=fc, edgecolor=ec, linewidth=lw,
            linestyle="--" if dashed else "-",
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc)


def _substrate_isolation(output_dir: Path | None) -> Path:
    """衬底剖面（P+/N+ 保护环、深 N 阱）与四种隔离手段的隔离度对比。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax, ax2) = panel_grid(2, width=5.1, height=4.3, width_ratios=[1.75, 1.0])

    # ---- 左：衬底剖面 ----
    ax.set_xlim(0, 13.2)
    ax.set_ylim(-1.55, 6.2)
    ax.axis("off")

    ax.add_patch(Rectangle((0.2, 0.4), 12.8, 3.0, facecolor="#EDEDED", edgecolor="#666666", lw=1.1))
    ax.text(0.45, 0.62, "P 衬底", fontsize=9.2, color="#444444")

    # 数字噪声源注入
    _box(ax, 0.4, 4.0, 2.0, 0.85, "数字开关", "#F2F2F2", "#777777", fs=9)
    arrow(ax, (1.4, 3.95), (1.4, 2.25), color=ORANGE, lw=1.6)
    ax.text(0.45, 2.85, "噪声电流\n$I_{sub}$", fontsize=8.2, color=ORANGE, va="center")

    # P+ 保护环（接地）
    for rx in (2.0, 4.7):
        ax.add_patch(Rectangle((rx, 2.0), 0.32, 1.4, facecolor="#F3D2B3", edgecolor="#B5651D", lw=0.9))
        ax.text(rx + 0.16, 3.55, "GND", ha="center", fontsize=7.6, color="#B5651D")

    # 敏感 NMOS
    _box(ax, 2.65, 2.55, 1.7, 0.85, "NMOS\n模拟器件", "#CFE8F7", PRIMARY, fs=8.0)

    # N+ 保护环（接 VDD）
    for rx in (5.55, 9.35):
        ax.add_patch(Rectangle((rx, 2.0), 0.32, 1.4, facecolor="#C9E5D2", edgecolor=GREEN, lw=0.9))
        ax.text(rx + 0.16, 3.55, "VDD", ha="center", fontsize=7.6, color=GREEN)

    # 深 N 阱与 N 阱 PMOS
    ax.add_patch(Rectangle((6.2, 1.1), 2.8, 2.0, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.1, ls="--"))
    ax.text(7.6, 1.42, "深 N 阱", ha="center", fontsize=8.2, color=PRIMARY)
    _box(ax, 6.6, 1.9, 2.0, 1.1, "PMOS", "#B7D7EF", PRIMARY, fs=8.4)

    # 编号标记
    for (mx, my), num, col in (
        ((1.4, 1.85), "1", ORANGE),
        ((2.16, 1.55), "2", "#B5651D"),
        ((5.71, 1.55), "3", GREEN),
    ):
        ax.add_patch(Circle((mx, my), 0.27, facecolor="white", edgecolor=col, lw=1.2))
        ax.text(mx, my, num, ha="center", va="center", fontsize=8.2, color=col)

    legend = [
        "1 数字开关电流注入衬底，沿 P 衬底向四周扩散",
        "2 P+ 保护环接地：就近收走衬底电流（隔离 10~20 dB）",
        "3 N+ 保护环接 VDD + 深 N 阱：反偏结阻挡（隔离 20~30 dB）",
    ]
    for i, line in enumerate(legend):
        ax.text(0.3, -0.25 - i * 0.42, line, fontsize=8.2, color="#333333", va="center")
    ax.set_title("衬底剖面：保护环收电流，反偏结挡电流", fontsize=10)

    # ---- 右：隔离手段对比 ----
    labels = ["保护环", "深 N 阱", "SOI 工艺", "物理隔离"]
    lo = [10, 20, 40, 30]
    hi = [20, 30, 45, 40]
    notes = ["10~20 dB（面积中）", "20~30 dB（面积大）", ">40 dB（面积小）", "30~40 dB（面积很大）"]
    colors = [GREEN, PRIMARY, PURPLE, ORANGE]
    ypos = [3, 2, 1, 0]
    ax2.barh(ypos, [h - l for l, h in zip(lo, hi)], left=lo, height=0.5, color=colors, alpha=0.75)
    ax2.set_yticks(ypos, labels)
    ax2.set_xlim(0, 105)
    ax2.set_xlabel("隔离度 (dB)")
    ax2.grid(True, axis="x", ls="--")
    for y, h, note in zip(ypos, hi, notes):
        ax2.text(h + 1.5, y, note, va="center", fontsize=8.0)
    ax2.set_title("隔离手段：效果与面积取舍", fontsize=10)

    return save(fig, "4.31.2", "pll-substrate-isolation", output_dir)


def _psrr_decoupling(output_dir: Path | None) -> Path:
    """LDO 的 PSRR 曲线与大小去耦电容并联后的电源阻抗。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6)

    # ---- 左：LDO PSRR ----
    f = np.logspace(2, 8, 600)
    psrr = np.where(
        f <= 1e5, 60.0,
        np.where(f <= 1e6, 60.0 - 20.0 * np.log10(f / 1e5), 40.0),
    )
    ax1.semilogx(f, psrr, color=PRIMARY, lw=2.0, label="LDO PSRR")
    ax1.axhline(40, color=ORANGE, ls="--", lw=1.2, label="目标：>40 dB")
    ax1.axvline(1e6, color=GREY, ls=":", lw=1.0)
    point(ax1, 1e6, 40, "1 MHz：40 dB", dx=-78, dy=20, color=ORANGE, fontsize=8.5)
    ax1.set_xlim(1e2, 1e8)
    ax1.set_ylim(25, 72)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("PSRR (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax1.set_title("LDO：低频稳压，高频靠去耦兜底", fontsize=10)

    # ---- 右：去耦电容阻抗 ----
    fz = np.logspace(3, 9, 700)

    def zcap(c, esr, esl, ff):
        return np.abs(esr + 1j * 2 * np.pi * ff * esl + 1 / (1j * 2 * np.pi * ff * c))

    z_big = zcap(100e-9, 0.02, 1e-9, fz)
    z_small = zcap(1e-9, 0.05, 1e-9, fz)
    z_tot = 1 / (1 / z_big + 1 / z_small)
    ax2.loglog(fz, z_big * 1e3, color=PRIMARY, lw=1.6, label="100 nF：滤低频（自谐振 16 MHz）")
    ax2.loglog(fz, z_small * 1e3, color=SECONDARY, lw=1.6, label="1 nF：滤高频（自谐振 159 MHz）")
    ax2.loglog(fz, z_tot * 1e3, color="#333333", lw=2.2, label="并联后：AVDD 阻抗")
    srf_big = 1 / (2 * np.pi * np.sqrt(1e-9 * 100e-9))
    srf_small = 1 / (2 * np.pi * np.sqrt(1e-9 * 1e-9))
    ax2.plot([srf_big], [zcap(100e-9, 0.02, 1e-9, np.array([srf_big]))[0] * 1e3], "o", color=PRIMARY, ms=5)
    ax2.plot([srf_small], [zcap(1e-9, 0.05, 1e-9, np.array([srf_small]))[0] * 1e3], "o", color=SECONDARY, ms=5)
    ax2.set_xlim(1e3, 1e9)
    ax2.set_ylim(8, 5e6)
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("$|Z|$ (mΩ)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=7.6)
    ax2.set_title("大小电容并联：低频靠大电容，高频靠小电容", fontsize=10)

    return save(fig, "4.31.2", "pll-psrr-decoupling", output_dir)


def _layout_floorplan(output_dir: Path | None) -> Path:
    """PLL 版图平面：VCO 居中、分频器远离、电流源共质心、保护环与对称电源。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax,) = panel_grid(1, width=9.2, height=4.9)
    ax.set_xlim(0, 14.4)
    ax.set_ylim(-0.25, 7.35)
    ax.axis("off")

    # 芯片边框
    ax.add_patch(Rectangle((0.3, 0.4), 13.4, 6.2, facecolor="#FAFAFA", edgecolor="#444444", lw=1.4))
    # 电源 / 地轨上下对称
    ax.plot([0.8, 13.2], [6.15, 6.15], color=SECONDARY, lw=1.6)
    ax.text(13.1, 6.3, "AVDD（模拟电源）", ha="right", fontsize=8.4, color=SECONDARY)
    ax.plot([0.8, 13.2], [0.82, 0.82], color=PRIMARY, lw=1.6)
    ax.text(13.1, 0.52, "AGND（模拟地）", ha="right", fontsize=8.4, color=PRIMARY)

    # 保护环
    ax.add_patch(Rectangle((0.6, 1.05), 12.8, 4.9, fill=False, edgecolor=GREEN, lw=1.4, ls="--"))
    ax.text(0.75, 1.45, "保护环环绕敏感模拟区", fontsize=8.0, color=GREEN, va="center")

    # PFD
    _box(ax, 0.95, 4.35, 2.35, 1.3, "PFD / 参考输入", "#EAF2F8", PRIMARY, fs=8.4)

    # 电荷泵：共质心电流源
    _box(ax, 0.95, 2.35, 2.35, 1.65, "", "#EAF2F8", PRIMARY)
    ax.text(2.125, 3.82, "电荷泵电流源", ha="center", fontsize=8.4)
    cell = 0.42
    x0, y0 = 1.51, 2.78
    for r in range(2):
        for c in range(2):
            lab = "A" if (r + c) % 2 == 0 else "B"
            col = "#F3D2B3" if lab == "A" else "#CFE8F7"
            ax.add_patch(Rectangle((x0 + c * cell, y0 + (1 - r) * cell), cell, cell,
                                   facecolor=col, edgecolor="#555555", lw=0.8))
            ax.text(x0 + (c + 0.5) * cell, y0 + (1.5 - r) * cell, lab,
                    ha="center", va="center", fontsize=8.4)
    ax.text(2.125, 2.52, "共质心 ABBA", ha="center", fontsize=8.0)

    # VCO：对称电感
    _box(ax, 4.2, 2.5, 3.8, 2.7, "", "#EAF2F8", PRIMARY)
    for cx in (5.45, 6.75):
        ax.add_patch(Circle((cx, 4.15), 0.42, fill=False, edgecolor=SECONDARY, lw=1.6))
    ax.plot([5.87, 6.33], [4.15, 4.15], color=SECONDARY, lw=1.6)
    ax.text(6.1, 3.1, "VCO（对称电感）", ha="center", fontsize=8.4)
    ax.annotate(
        "电感下方禁止走线\n顶层厚金属、远离衬底",
        xy=(6.1, 4.6), xytext=(6.1, 5.3),
        ha="center", va="bottom", fontsize=8.0, color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0),
    )

    # 数字分频器与环路滤波器
    _box(ax, 9.7, 4.25, 3.3, 1.55, "数字分频器\n（远离电感）", "#F2F2F2", "#777777", fs=8.4)
    _box(ax, 9.7, 2.5, 3.3, 1.35, "环路滤波器", "#EAF2F8", PRIMARY, fs=8.4)
    arrow(ax, (8.05, 4.55), (9.65, 4.55), style="<->", color=GREY, lw=1.1)
    ax.text(8.85, 4.78, "隔离间距", ha="center", fontsize=8.0, color="#555555")

    ax.text(4.35, 1.52, "差分对交叉匹配 + dummy；AVDD / AGND 上下对称，模拟与数字电源域分开",
            fontsize=8.0, color="#444444", ha="left")
    ax.set_title("PLL 版图平面：敏感模拟区居中，数字分频器远离电感", fontsize=10)

    return save(fig, "4.31.2", "pll-layout-floorplan", output_dir)


def _ripple_spur(output_dir: Path | None) -> Path:
    """走一遍：1 MHz 纹波调制 VCO 产生 ±1 MHz 边带，三级抑制后降到 -70 dBc。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.7)

    # ---- 左：V_ctrl 纹波与频偏 ----
    t = np.linspace(0, 2, 800)
    v = 900 + 25 * np.sin(2 * np.pi * t)
    ax1.plot(t, v, color=PRIMARY, lw=1.8)
    ax1.set_xlim(0, 2)
    ax1.set_ylim(840, 960)
    ax1.set_xlabel("时间 (μs)")
    ax1.set_ylabel("$V_{ctrl}$ (mV)")
    ax1.grid(True, ls="--")
    ax1.annotate("", xy=(0.25, 925), xytext=(0.25, 875),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax1.text(0.33, 900, "50 mVpp\n@ 1 MHz", fontsize=8.2, color=PRIMARY, va="center")
    ax1b = ax1.twinx()
    ax1b.plot(t, 100 * (v - 900) * 1e-3, color=ORANGE, lw=1.2, ls="--")
    ax1b.set_ylim(-3.2, 3.2)
    ax1b.set_yticks([-2.5, 0, 2.5])
    ax1b.set_ylabel("频偏 (MHz)", color=ORANGE)
    ax1b.tick_params(axis="y", colors=ORANGE)
    ax1.text(0.03, 950, "$K_{VCO}=100$ MHz/V：50 mV x 100 MHz/V = 5 MHz 频偏",
             ha="left", fontsize=7.8, color=ORANGE)
    ax1.set_title("1 MHz 纹波加到控制电压，频偏 5 MHz", fontsize=10)

    # ---- 右：输出频谱 ----
    x = np.linspace(0.4, 3.2, 1400)

    def spec(floor, peaks):
        y = np.full_like(x, floor)
        for f0, amp in peaks:
            y = np.maximum(y, amp - 200.0 * (x - f0) ** 2)
        return y

    floor = -90.0
    s0 = spec(floor, [(1.0, -10.0), (2.0, -27.0)])
    s1 = spec(floor, [(1.0, -32.0), (2.0, -44.0)])
    s2 = spec(floor, [(1.0, -70.0), (2.0, -78.0)])
    ax2.plot(x, s0, color=SECONDARY, lw=1.5, label="基线（无抑制）")
    ax2.plot(x, s1, color=PRIMARY, lw=1.5, label="LDO 40 dB 后")
    ax2.plot(x, s2, color=GREEN, lw=1.6, label="再加 1 nF + 电源域 + 保护环")
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.axhline(-70, color=GREEN, ls="--", lw=0.9)
    for amp, col in ((-10.0, SECONDARY), (-32.0, PRIMARY), (-70.0, GREEN)):
        ax2.text(1.06, amp + 2.5, "%d dBc" % amp, fontsize=8.0, color=col)
    ax2.text(3.15, -48, "纹波每降 20 dB\n边带降约 20 dB", ha="right", fontsize=8.2, color="#555555")
    ax2.set_xlim(0.4, 3.2)
    ax2.set_ylim(-95, 4)
    ax2.set_xlabel("相对载波的频偏 (MHz)")
    ax2.set_ylabel("边带电平 (dBc)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=7.8)
    ax2.set_title("输出频谱：载波两侧 $\\pm 1$ MHz 出现杂散边带", fontsize=10)

    return save(fig, "4.31.2", "pll-ripple-spur", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PLL_FLOW, "4.31.2", "pll-integration-flow", output_dir),
        _coupling_paths(output_dir),
        _psrr_decoupling(output_dir),
        _substrate_isolation(output_dir),
        _layout_floorplan(output_dir),
        _ripple_spur(output_dir),
    ]
