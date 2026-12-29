"""4.38 封装技术：引线键合与倒装芯片的封装剖面。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.38"]


def _panel_title(ax, text):
    ax.text(0.5, 1.06, text, transform=ax.transAxes, ha="center", va="bottom", fontsize=11)


def _wire_bond(ax):
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.3)
    ax.axis("off")
    _panel_title(ax, "（a）引线键合 BGA：走“明线”")

    # PCB 与基板
    ax.add_patch(Rectangle((0.3, 0.25), 9.4, 0.65, facecolor="#D9EAD3", edgecolor="#666666"))
    ax.text(0.55, 0.58, "PCB", fontsize=9, va="center")
    ax.add_patch(Rectangle((0.8, 0.9), 8.4, 1.0, facecolor="#E8EEF7", edgecolor="#666666"))
    ax.text(1.0, 1.4, "封装基板", fontsize=9, va="center")

    # 焊球
    for x in (1.7, 3.2, 4.7, 6.2, 7.7, 8.8):
        ax.add_patch(Circle((x, 0.45), 0.26, facecolor="#C9C9C9", edgecolor="#555555"))
    ax.text(9.0, 1.15, "焊球", fontsize=8.5, ha="right")

    # 芯片与塑封
    ax.add_patch(Rectangle((2.7, 1.9), 4.6, 1.35, facecolor="#BFBFBF", edgecolor="#333333"))
    ax.text(5.0, 2.57, "裸芯片 Die", fontsize=9, ha="center", va="center")
    ax.add_patch(
        FancyBboxPatch(
            (0.95, 1.75), 8.1, 2.55,
            boxstyle="round,pad=0.02,rounding_size=0.25",
            facecolor="none", edgecolor=SECONDARY, linewidth=1.3, linestyle="--",
        )
    )
    ax.annotate(
        "塑封料", xy=(8.3, 4.28), xytext=(8.55, 4.72),
        fontsize=9, color=SECONDARY, ha="right",
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9},
    )

    # 键合线
    for x_pad, x_sub in ((2.9, 2.1), (4.2, 3.1), (5.8, 6.9), (7.1, 7.9)):
        xs = [x_pad, (x_pad + x_sub) / 2, x_sub]
        ys = [3.25, 4.1, 1.9]
        ax.plot(xs, ys, color=PRIMARY, linewidth=1.4, solid_capstyle="round")
    ax.annotate(
        "键合线 $L_{wire}\\approx1\\sim2$ nH/mm",
        xy=(2.45, 3.9), xytext=(0.35, 4.62),
        fontsize=8.5, color=PRIMARY,
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 0.9},
    )
    ax.text(5.0, 5.02, "互连路径：焊盘 → 引线 → 基板 → 焊球 → PCB", fontsize=8.5, ha="center", color="#555555")


def _flip_chip(ax):
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.3)
    ax.axis("off")
    _panel_title(ax, "（b）倒装芯片：芯片面朝下“贴插座”")

    ax.add_patch(Rectangle((0.3, 0.25), 9.4, 0.65, facecolor="#D9EAD3", edgecolor="#666666"))
    ax.text(0.55, 0.58, "PCB", fontsize=9, va="center")
    ax.add_patch(Rectangle((0.8, 0.9), 8.4, 1.0, facecolor="#E8EEF7", edgecolor="#666666"))
    ax.text(1.0, 1.4, "封装基板", fontsize=9, va="center")
    for x in (1.7, 3.2, 4.7, 6.2, 7.7, 8.8):
        ax.add_patch(Circle((x, 0.45), 0.26, facecolor="#C9C9C9", edgecolor="#555555"))

    # 芯片（有源面朝下）
    ax.add_patch(Rectangle((2.4, 2.75), 5.2, 1.25, facecolor="#BFBFBF", edgecolor="#333333"))
    ax.text(5.0, 3.38, "裸芯片（有源面朝下）", fontsize=9, ha="center", va="center")

    # 凸点
    for x in (2.9, 3.7, 4.5, 5.3, 6.1, 6.9):
        ax.add_patch(
            Polygon(
                [[x - 0.12, 1.95], [x + 0.12, 1.95], [x + 0.08, 2.7], [x - 0.08, 2.7]],
                closed=True, facecolor="#E69F00", edgecolor="#8A5A00",
            )
        )
    ax.annotate(
        "凸点 Bump",
        xy=(6.9, 2.35), xytext=(7.55, 1.65), fontsize=8.5, color="#8A5A00",
        arrowprops={"arrowstyle": "->", "color": "#8A5A00", "lw": 1.0},
    )

    # 底部填充
    ax.add_patch(
        Rectangle((2.45, 1.95), 5.1, 0.55, facecolor=ACCENT, alpha=0.28, edgecolor="none")
    )
    ax.annotate(
        "底部填充 Underfill",
        xy=(2.55, 2.18), xytext=(0.35, 2.55), fontsize=8.5, color=ACCENT,
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0},
    )

    # 散热盖
    ax.add_patch(
        FancyBboxPatch(
            (2.1, 4.15), 5.8, 0.32,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="#F4CCCC", edgecolor="#990000",
        )
    )
    ax.text(5.0, 4.75, "散热盖 / TIM", fontsize=8.5, ha="center", color="#990000")
    ax.annotate(
        "", xy=(5.0, 4.18), xytext=(5.0, 4.62),
        arrowprops={"arrowstyle": "->", "color": "#990000", "lw": 1.1},
    )
    ax.text(5.0, 5.02, "互连路径短：凸点直接落在基板焊盘上", fontsize=8.5, ha="center", color="#555555")


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.38）：先进封装剖面、寄生模型与 PDN
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save


def _cowos_2p5d(output_dir: Path | None) -> Path:
    """CoWoS 2.5D 剖面：逻辑芯片与 HBM 并排在硅中介层上。
    尺寸依据正文：TSV 直径 10 μm、深 100 μm；微凸点间距 10~40 μm；C4 凸点 150~200 μm；
    基板 4~12 层；中介层面积 <= 2.5 倍光罩（当前约 2500 mm²）。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax,) = panel_grid(1, width=10.6, height=5.0)
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 6.1)
    ax.axis("off")
    ax.set_title("2.5D 封装（CoWoS）：逻辑芯片与 HBM 并排放在硅中介层上", fontsize=11)

    ax.add_patch(Rectangle((0.4, 0.22), 11.2, 0.55, facecolor="#D9EAD3", edgecolor="#666666", lw=0.8))
    ax.text(0.65, 0.5, "PCB", fontsize=9, va="center")
    ax.add_patch(Rectangle((0.9, 1.15), 10.2, 0.85, facecolor="#E8EEF7", edgecolor="#666666", lw=0.8))
    ax.text(1.15, 1.58, "封装基板（4~12 层）", fontsize=9, va="center")

    for x in np.linspace(1.4, 10.6, 12):
        ax.add_patch(Circle((x, 0.98), 0.16, facecolor="#C9C9C9", edgecolor="#555555", lw=0.6))
    ax.annotate("BGA 焊球", xy=(10.6, 0.98), xytext=(11.7, 0.98), fontsize=8.5, va="center",
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))

    for x in np.linspace(1.5, 10.5, 10):
        ax.add_patch(Rectangle((x - 0.12, 2.05), 0.24, 0.3, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.6))
    ax.annotate("C4 凸点\n间距 150~200 μm", xy=(10.5, 2.2), xytext=(11.7, 2.35), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.8))

    ax.add_patch(Rectangle((1.0, 2.5), 10.0, 0.62, facecolor="#B7C9E2", edgecolor="#4A6A8A", lw=0.9))
    for x in np.arange(1.6, 10.5, 0.34):
        ax.plot([x, x], [2.5, 3.12], color=ORANGE, lw=1.4, solid_capstyle="butt")
    ax.text(5.9, 2.81, "硅中介层 + TSV（直径 10 μm / 深 100 μm）", fontsize=8.8, ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=1.5))
    ax.annotate("TSV", xy=(2.0, 2.62), xytext=(0.45, 3.35), fontsize=8.5, color="#8A5A00",
                arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.8))

    for x in np.concatenate([np.arange(1.75, 5.35, 0.17), np.arange(6.35, 10.35, 0.17)]):
        ax.add_patch(Circle((x, 3.22), 0.045, facecolor=ORANGE, edgecolor="none"))
    ax.annotate("微凸点\n间距 10~40 μm", xy=(10.3, 3.22), xytext=(11.7, 3.55), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.8))
    ax.add_patch(Rectangle((1.55, 3.14), 9.0, 0.16, facecolor=ACCENT, alpha=0.22, edgecolor="none"))

    ax.add_patch(Rectangle((1.6, 3.35), 3.8, 1.35, facecolor="#BFBFBF", edgecolor="#333333", lw=0.9))
    ax.text(3.5, 4.02, "逻辑芯片\n（SoC / GPU）", fontsize=9.5, ha="center", va="center")

    ax.add_patch(Rectangle((6.2, 3.35), 4.2, 0.3, facecolor="#D0D0D0", edgecolor="#333333", lw=0.7))
    ax.text(8.3, 3.5, "基础逻辑层", fontsize=7.5, ha="center", va="center")
    y0 = 3.72
    for k in range(5):
        yk = y0 + k * 0.27
        ax.add_patch(Rectangle((6.2, yk), 4.2, 0.22, facecolor="#BFD3EA" if k % 2 == 0 else "#D6E3F3",
                               edgecolor="#4A6A8A", lw=0.6))
    for x in np.arange(6.55, 10.2, 0.35):
        ax.plot([x, x], [3.35, 3.72 + 4 * 0.27 + 0.22], color=ORANGE, lw=1.0, alpha=0.85)
    ax.text(8.3, 5.05, "HBM：DRAM 堆叠 4~8 层（经 TSV 垂直互连）", fontsize=8.8, ha="center")
    ax.text(5.9, 5.62, "中介层面积 $\\leq$ 2.5 x 光罩面积（当前约 2500 mm$^2$）", fontsize=9.2,
            ha="center", color="#333333")
    return save(fig, "4.38", "pkg-cowos-2p5d", output_dir)


def _hbm_stack(output_dir: Path | None) -> Path:
    """HBM 堆叠剖面与各代带宽柱状图。
    带宽取正文表格：HBM 256、HBM2 460、HBM2E 460、HBM3 819、HBM3E 1200 GB/s；
    HBM3E = 1024 通道 x 9.6 Gbps 约 1.2 TB/s。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.2, gridspec_kw={"width_ratios": [1.35, 1.0]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.set_title("（a）HBM 堆叠剖面：DRAM 层经 TSV 垂直互连", fontsize=10)

    ax1.add_patch(Rectangle((0.8, 0.35), 8.4, 0.55, facecolor="#B7C9E2", edgecolor="#4A6A8A", lw=0.8))
    ax1.text(1.0, 0.62, "硅中介层", fontsize=8.5, va="center")
    for x in np.linspace(1.8, 8.2, 13):
        ax1.add_patch(Circle((x, 1.02), 0.08, facecolor=ORANGE, edgecolor="none"))
    ax1.add_patch(Rectangle((1.6, 1.15), 6.8, 0.5, facecolor="#D0D0D0", edgecolor="#333333", lw=0.8))
    ax1.text(5.0, 1.4, "基础逻辑层（Base Die）", fontsize=8.5, ha="center", va="center")

    y0 = 1.78
    h, gap = 0.32, 0.13
    for k in range(8):
        yk = y0 + k * (h + gap)
        ax1.add_patch(Rectangle((1.6, yk), 6.8, h, facecolor="#BFD3EA" if k % 2 == 0 else "#D6E3F3",
                                edgecolor="#4A6A8A", lw=0.6))
    top = y0 + 7 * (h + gap) + h
    for x in np.linspace(2.1, 7.9, 7):
        ax1.plot([x, x], [1.15, top], color=ORANGE, lw=1.2, alpha=0.9)
    for k in range(8):
        yk = y0 + k * (h + gap)
        for x in np.linspace(2.1, 7.9, 7):
            ax1.add_patch(Circle((x, yk - 0.065), 0.045, facecolor=ORANGE, edgecolor="none"))
    ax1.text(5.0, (y0 + top) / 2, "DRAM 层 x8（HBM3E 可达 12 层）", fontsize=9, ha="center", va="center",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax1.annotate("TSV 贯穿各层", xy=(2.1, 3.3), xytext=(0.35, 4.4), fontsize=8.5, color="#8A5A00",
                 arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.8))
    ax1.annotate("微凸点", xy=(7.9, 1.02), xytext=(8.9, 0.75), fontsize=8.5, color="#8A5A00",
                 arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.8))
    ax1.text(5.0, 0.05, "接口：每个 HBM 堆栈 1024 bit 宽总线", fontsize=8.5, ha="center")

    gens = ["HBM3E", "HBM3", "HBM2E", "HBM2", "HBM"]
    bw = [1200, 819, 460, 460, 256]
    colors = [SECONDARY, PRIMARY, ACCENT, SKY, GREY]
    ax2.barh(gens, bw, color=colors, height=0.55)
    for y, v in enumerate(bw):
        ax2.text(v + 30, y, "%d" % v, va="center", fontsize=8.5)
    ax2.set_xlim(0, 1500)
    ax2.set_xlabel("带宽 (GB/s)")
    ax2.set_title("（b）各代 HBM 带宽\nHBM3E = 1024 通道 x 9.6 Gbps $\\approx$ 1.2 TB/s", fontsize=9.5)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "4.38", "pkg-hbm-stack", output_dir)


def _tsv_via_stack(output_dir: Path | None) -> Path:
    """3D IC：Via-First/Middle/Last 三种 TSV 位置，以及微凸点与混合键合界面。
    数值来自正文表格：微凸点间距 10~40 μm、密度约 10³/mm²、电阻 10~50 mΩ、电容约 50 fF；
    混合键合间距 0.4~10 μm、密度约 10⁶/mm²、电阻 < 1 mΩ、电容约 5 fF。"""
    from matplotlib.patches import Circle, Rectangle

    fig, axes = panel_grid(5, ncols=3, width=3.5, height=3.0)
    titles = ["Via-First（先通孔）", "Via-Middle（中通孔）", "Via-Last（后通孔）"]
    notes = ["CMOS 之前做 TSV", "FEOL 后、BEOL 前做 TSV", "晶圆减薄后做 TSV"]
    bottom_notes = ["TSV 在晶体管之前形成", "TSV 接在 FEOL 与 BEOL 之间", "从背面打孔到 BEOL 金属"]
    for k in range(3):
        ax = axes[k]
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.4)
        ax.axis("off")
        ax.set_title(titles[k], fontsize=9.5)
        sub_h = 1.55 if k == 2 else 2.1
        sub_y0 = 0.75
        ax.add_patch(Rectangle((0.7, sub_y0), 8.6, sub_h, facecolor="#D9D9D9", edgecolor="#666666", lw=0.8))
        ax.text(0.85, sub_y0 + 0.12, "Si 衬底", fontsize=7.5, va="bottom")
        feol_y = sub_y0 + sub_h
        beol_y = feol_y + 0.28
        ax.add_patch(Rectangle((0.7, feol_y), 8.6, 0.26, facecolor="#C6E6C6", edgecolor="#3D7A3D", lw=0.6))
        ax.add_patch(Rectangle((0.7, beol_y), 8.6, 0.95, facecolor="#DCE8F7", edgecolor="#4A6A8A", lw=0.6))
        for yy in np.linspace(beol_y + 0.18, beol_y + 0.78, 3):
            ax.plot([0.9, 9.1], [yy, yy], color="#7A9CC0", lw=0.8)
        ax.text(0.85, beol_y + 0.82, "BEOL", fontsize=7.2, va="top")
        if k == 0:
            tsv_y0, tsv_y1 = 0.95, beol_y + 0.85
        elif k == 1:
            tsv_y0, tsv_y1 = 0.95, beol_y + 0.15
        else:
            tsv_y0, tsv_y1 = sub_y0, beol_y + 0.1
        ax.add_patch(Rectangle((4.6, tsv_y0), 0.8, tsv_y1 - tsv_y0, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.7))
        ax.text(5.0, 4.85, notes[k], fontsize=8.3, ha="center", color="#555555")
        ax.text(5.0, 0.28, bottom_notes[k], fontsize=7.5, ha="center", color="#555555")

    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("微凸点界面", fontsize=9.5)
    ax.add_patch(Rectangle((0.6, 3.6), 8.8, 1.5, facecolor="#BFBFBF", edgecolor="#333333", lw=0.8))
    ax.add_patch(Rectangle((0.6, 1.0), 8.8, 1.5, facecolor="#D6D6D6", edgecolor="#333333", lw=0.8))
    ax.text(5.0, 4.4, "芯片 A", fontsize=8.5, ha="center")
    ax.text(5.0, 1.7, "芯片 B", fontsize=8.5, ha="center")
    for x in (2.0, 5.0, 8.0):
        ax.add_patch(Rectangle((x - 0.35, 2.85), 0.7, 0.75, facecolor="#D9A066", edgecolor="#8A5A00", lw=0.6))
        ax.add_patch(Circle((x, 2.72), 0.22, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.6))
        ax.add_patch(Rectangle((x - 0.45, 2.5), 0.9, 0.12, facecolor="#B0B0B0", edgecolor="#555555", lw=0.5))
    ax.annotate("", xy=(2.0, 5.35), xytext=(5.0, 5.35),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax.text(3.5, 5.48, "间距 10~40 μm", fontsize=8, ha="center", color=PRIMARY)
    ax.text(5.0, 0.55, "密度 ~10$^3$/mm$^2$\n电阻 10~50 mΩ，电容 ~50 fF", fontsize=8, ha="center")

    ax = axes[4]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("混合键合界面", fontsize=9.5)
    ax.add_patch(Rectangle((0.6, 2.7), 8.8, 1.6, facecolor="#BFBFBF", edgecolor="#333333", lw=0.8))
    ax.add_patch(Rectangle((0.6, 1.0), 8.8, 1.7, facecolor="#D6D6D6", edgecolor="#333333", lw=0.8))
    ax.plot([0.6, 9.4], [2.7, 2.7], color="#4A6A8A", lw=1.2)
    for x in (2.0, 5.0, 8.0):
        ax.add_patch(Rectangle((x - 0.55, 2.4), 1.1, 0.6, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.6))
    ax.text(1.9, 3.9, "芯片 A", fontsize=8.5, ha="center")
    ax.text(1.9, 1.55, "芯片 B", fontsize=8.5, ha="center")
    ax.annotate("", xy=(2.0, 5.35), xytext=(5.0, 5.35),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax.text(3.5, 5.48, "间距 0.4~10 μm", fontsize=8, ha="center", color=PRIMARY)
    ax.text(5.6, 1.95, "Cu 焊盘 + 介质层\n同时直接键合（无凸点）", fontsize=7.6, ha="center")
    ax.text(5.0, 0.55, "密度 ~10$^6$/mm$^2$\n电阻 < 1 mΩ，电容 ~5 fF", fontsize=8, ha="center")
    return save(fig, "4.38", "pkg-tsv-via-stack", output_dir)


def _wlcsp_rdl(output_dir: Path | None) -> Path:
    """WLCSP 剖面与 RDL 扇出俯视。
    数值依据正文：焊盘间距 < 100 μm；RDL 线宽/线距 5/5 ~ 10/10 μm、1~4 层；
    凸点间距 0.3~0.5 mm、直径 0.2~0.4 mm；封装尺寸约等于芯片尺寸。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.0, gridspec_kw={"width_ratios": [1.25, 1.0]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.set_title("（a）WLCSP 剖面：RDL 把细间距焊盘扇出到焊球", fontsize=10)

    ax1.add_patch(Rectangle((0.8, 0.7), 8.4, 2.5, facecolor="#BFBFBF", edgecolor="#333333", lw=0.9))
    ax1.text(2.2, 1.6, "芯片\n（封装尺寸\n≈ 芯片尺寸）", fontsize=8.5, ha="center", va="center")
    ax1.add_patch(Rectangle((0.8, 3.2), 8.4, 0.95, facecolor="#CFE2F3", edgecolor="#4A6A8A", lw=0.7, alpha=0.75))
    ax1.text(7.0, 2.3, "PI 介质 + Cu RDL\n1~4 层\n线宽/线距\n5/5 ~ 10/10 μm", fontsize=7.8, ha="center", va="center")

    pads = [3.6, 4.2, 4.8]
    balls = [2.0, 4.2, 6.4]
    for xp, xb in zip(pads, balls):
        ax1.add_patch(Rectangle((xp - 0.12, 3.2), 0.24, 0.16, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.5))
        ax1.plot([xp, xp], [3.36, 3.78], color="#D55E00", lw=2.0)
        ax1.plot([xp, xb], [3.78, 3.78], color="#D55E00", lw=2.0)
        ax1.plot([xb, xb], [3.78, 4.22], color="#D55E00", lw=2.0)
        ax1.add_patch(Circle((xb, 4.5), 0.3, facecolor="#C9C9C9", edgecolor="#555555", lw=0.7))
    ax1.annotate("", xy=(3.6, 3.0), xytext=(4.8, 3.0),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax1.text(4.2, 2.84, "焊盘间距 < 100 μm", fontsize=7.8, ha="center", color=PRIMARY)
    ax1.annotate("", xy=(2.0, 5.15), xytext=(6.4, 5.15),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax1.text(4.2, 5.3, "焊球间距 0.3~0.5 mm（直径 0.2~0.4 mm）", fontsize=7.8, ha="center", color=SECONDARY)
    ax1.annotate("Cu RDL", xy=(4.8, 3.78), xytext=(7.6, 4.7), fontsize=8, color="#D55E00",
                 arrowprops=dict(arrowstyle="->", color="#D55E00", lw=0.8))

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 9)
    ax2.axis("off")
    ax2.set_title("（b）俯视：扇出把细间距铺开到整片芯片", fontsize=10)
    pads2 = [(4.0, 1.5), (5.0, 1.5), (6.0, 1.5)]
    balls2 = [(1.8, 7.0), (5.0, 7.0), (8.2, 7.0)]
    for (xp, yp), (xb, yb) in zip(pads2, balls2):
        ax2.plot([xp, xp], [yp, 2.6], color="#D55E00", lw=2.0)
        ax2.plot([xp, xb], [2.6, 2.6], color="#D55E00", lw=2.0)
        ax2.plot([xb, xb], [2.6, yb], color="#D55E00", lw=2.0)
        ax2.add_patch(Circle((xp, yp), 0.22, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.6))
        ax2.add_patch(Circle((xb, yb), 0.5, facecolor="#C9C9C9", edgecolor="#555555", lw=0.7))
    ax2.annotate("", xy=(4.0, 0.8), xytext=(6.0, 0.8),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax2.text(5.0, 0.35, "焊盘间距 p_pad", fontsize=8.5, ha="center", color=PRIMARY)
    ax2.annotate("", xy=(1.8, 8.0), xytext=(8.2, 8.0),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax2.text(5.0, 8.25, "焊球间距 p_ball > p_pad", fontsize=8.5, ha="center", color=SECONDARY)
    ax2.text(7.2, 4.6, "RDL 走线\n（线宽 w / 线距 s）", fontsize=8.5, ha="center", color="#D55E00")
    return save(fig, "4.38", "pkg-wlcsp-rdl", output_dir)


def _fowlp_flow(output_dir: Path | None) -> Path:
    """FOWLP 六步流程剖面：贴片、模塑、研磨、RDL、植球、切割。
    尺寸依据正文：芯片间距 100~500 μm；RDL 对准精度 1~2 μm；切割为单个扇出封装。"""
    from matplotlib.patches import Circle, Rectangle

    fig, axes = panel_grid(6, ncols=3, width=3.4, height=2.3)
    step_titles = [
        "1 贴片（Die-Attach）\n芯片间距 100~500 μm",
        "2 模塑（Molding）\n模塑料填满芯片间隙",
        "3 研磨（Grinding）\n磨到芯片与模塑料齐平",
        "4 RDL 重布线\nRDL 扇出到芯片外的模塑料上",
        "5 植球（Ball Attach）\n焊球落在 RDL 焊盘上",
        "6 切割（Singulation）\n切成单个扇出封装",
    ]
    for k, ax in enumerate(axes):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.2)
        ax.axis("off")
        ax.set_title(step_titles[k], fontsize=8.2)
        ax.add_patch(Rectangle((0.4, 0.4), 9.2, 0.6, facecolor="#D6E3F3", edgecolor="#4A6A8A", lw=0.7))
        ax.text(0.55, 0.7, "载体", fontsize=7, va="center")
        if k >= 1:
            mold_h = 1.5 if k == 1 else 1.4
            ax.add_patch(Rectangle((0.5, 1.0), 9.0, mold_h, facecolor="#F0E6D2", edgecolor="#B8A47A", lw=0.6))
        for xc in (2.0, 5.0, 8.0):
            ax.add_patch(Rectangle((xc - 0.95, 1.0), 1.9, 1.4, facecolor="#BFBFBF", edgecolor="#333333", lw=0.7))
        if k == 1:
            ax.plot([0.5, 9.5], [2.5, 2.5], color="#B8A47A", ls=":", lw=0.8)
        if k >= 3:
            ax.add_patch(Rectangle((0.6, 2.4), 8.8, 0.38, facecolor="#CFE2F3", edgecolor="#4A6A8A", lw=0.5, alpha=0.8))
            for xc in (1.2, 2.0, 3.0, 5.0, 6.8, 7.8, 8.8):
                ax.plot([xc, xc], [2.4, 2.78], color="#D55E00", lw=1.4)
            ax.plot([1.2, 8.8], [2.6, 2.6], color="#D55E00", lw=1.4)
        if k >= 4:
            for xc in (1.2, 2.5, 4.0, 5.5, 7.0, 8.5):
                ax.add_patch(Circle((xc, 3.05), 0.24, facecolor="#C9C9C9", edgecolor="#555555", lw=0.6))
        if k == 5:
            for xd in (3.5, 6.5):
                ax.plot([xd, xd], [0.3, 3.55], color=SECONDARY, ls="--", lw=1.1)
    fig.suptitle("扇出型晶圆级封装（FOWLP）：先重构晶圆，再做 RDL 与植球", fontsize=11)
    return save(fig, "4.38", "pkg-fowlp-flow", output_dir)


def _parasitic_rlc(output_dir: Path | None) -> Path:
    """封装寄生 RLC 等效电路、SSO 地弹电流路径与地弹波形。
    数值依据正文算例：L=2 nH、dI=20 mA、dt=100 ps -> V_bounce=0.4 V；
    R_wire<100 mΩ，L_wire 1~2 nH/mm，C_pad 0.1~0.5 pF，基板走线 0.3~1 nH/mm。"""
    import schemdraw.elements as elm
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, axes = panel_grid(3, width=4.1, height=3.5)
    ax1, ax2, ax3 = axes

    def rlc(d):
        d += elm.Dot().at((0, 1.4))
        d += elm.Resistor().at((0, 1.4)).right().length(1.3).label("$R_{wire}$", loc="top", fontsize=8.5)
        d += elm.Inductor().at((1.3, 1.4)).right().length(1.3).label("$L_{wire}$", loc="top", fontsize=8.5)
        d += elm.Dot().at((2.6, 1.4))
        d += elm.Capacitor().at((2.6, 1.4)).down().length(1.1).label("$C_{pad}$", loc="bottom", fontsize=8.5)
        d += elm.Ground().at((2.6, 0.3))
        d += elm.Resistor().at((2.6, 1.4)).right().length(1.2).label("$R_{sub}$", loc="top", fontsize=8.5)
        d += elm.Inductor().at((3.8, 1.4)).right().length(1.2).label("$L_{sub}$", loc="top", fontsize=8.5)
        d += elm.Dot().at((5.0, 1.4))
        d += elm.Label().at((-0.15, 1.0)).label("芯片焊盘", fontsize=8)
        d += elm.Label().at((5.1, 1.75)).label("PCB", fontsize=8)

    circuit(ax1, rlc, fontsize=8.5)
    ax1.set_title("（a）封装寄生 RLC 等效电路", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.set_title("（b）SSO：多路同时开关共用回地线", fontsize=9.5)
    for i, xc in enumerate((1.2, 3.0, 4.8, 6.6)):
        ax2.add_patch(FancyBboxPatch((xc, 4.2), 1.4, 0.9, boxstyle="round,pad=0.03,rounding_size=0.1",
                                     facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax2.text(xc + 0.7, 4.65, "驱动%d" % (i + 1), fontsize=8, ha="center", va="center")
        ax2.add_patch(FancyArrowPatch((xc + 0.7, 4.15), (xc + 0.7, 3.5), arrowstyle="-|>",
                                      mutation_scale=10, color=PRIMARY, lw=1.1))
        ax2.text(xc + 0.85, 3.8, "$di/dt$", fontsize=7.5, color=PRIMARY)
    ax2.plot([1.9, 8.0], [3.4, 3.4], color="#333333", lw=1.5)
    ax2.plot([5.0, 5.0], [3.4, 2.65], color="#333333", lw=1.5)
    for j in range(4):
        yy = np.linspace(0, np.pi, 30)
        ax2.plot(5.0 + 0.28 * np.sin(yy), 2.65 - 0.18 * j - yy / np.pi * 0.18, color="#333333", lw=1.3)
    ax2.plot([5.0, 5.0], [1.93, 1.5], color="#333333", lw=1.5)
    for w, yy in ((0.5, 1.5), (0.32, 1.36), (0.14, 1.22)):
        ax2.plot([5.0 - w, 5.0 + w], [yy, yy], color="#333333", lw=1.2)
    ax2.text(5.45, 2.15, "$L_{gnd}$", fontsize=8.5)
    ax2.text(4.75, 3.05, "N x $di/dt$", fontsize=8, ha="right")
    ax2.text(5.0, 0.5, "$V_{bounce,total} = N L_{wire} di/dt$", fontsize=9, ha="center")

    t = np.linspace(0, 3, 1200)
    v1 = np.where((t >= 1.0) & (t < 1.1), 0.4, 0.0)
    v4 = np.where((t >= 1.0) & (t < 1.1), 1.6, 0.0)
    ax3.plot(t, v1, color=PRIMARY, lw=1.8, label="单根：0.4 V")
    ax3.plot(t, v4, color=SECONDARY, lw=1.5, ls="--", label="4 根同时开关：1.6 V")
    ax3.annotate("Δt = 100 ps", xy=(1.1, 0.4), xytext=(1.35, 0.55), fontsize=8.5,
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax3.text(0.12, 1.72, "0.4 V = 2 nH x 20 mA / 100 ps", fontsize=8.5, color=PRIMARY)
    ax3.set_xlim(0, 3)
    ax3.set_ylim(0, 1.95)
    ax3.set_xlabel("时间 (ns)")
    ax3.set_ylabel("地弹电压 (V)")
    ax3.grid(True, ls="--")
    ax3.legend(frameon=False, fontsize=8, loc="upper right")
    ax3.set_title("（c）电流跳变越快，地弹尖峰越高", fontsize=9.5)
    return save(fig, "4.38", "pkg-parasitic-rlc", output_dir)


def _impedance_discontinuity(output_dir: Path | None) -> Path:
    """阻抗不连续：各段特征阻抗与反射系数，及多次反射造成的振铃。
    特征阻抗取正文表格区间，标称值取区间中值：芯片 40、键合线 65、基板 50、焊球 40、PCB 50 Ω。
    振铃波形为示意（反射叠加），不按特定几何尺寸计算。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    segs = ["芯片\n互连", "引线\n键合", "基板\n走线", "焊球\n阵列", "PCB\n走线"]
    lo = [30, 50, 40, 30, 50]
    hi = [50, 80, 60, 50, 50]
    nom = [40, 65, 50, 40, 50]
    colors = [PRIMARY, SECONDARY, ACCENT, SKY, GREY]
    x = np.arange(len(segs))
    for i in range(len(segs)):
        if hi[i] > lo[i]:
            ax1.add_patch(Rectangle((i - 0.35, lo[i]), 0.7, hi[i] - lo[i], facecolor=colors[i], alpha=0.28,
                                    edgecolor=colors[i], lw=1.0))
            ax1.text(i, hi[i] + 3, "%d~%d Ω" % (lo[i], hi[i]), ha="center", fontsize=8)
        else:
            ax1.plot([i - 0.35, i + 0.35], [hi[i], hi[i]], color=colors[i], lw=2.0)
            ax1.text(i, hi[i] + 3, "%d Ω" % hi[i], ha="center", fontsize=8)
        ax1.plot([i - 0.35, i + 0.35], [nom[i], nom[i]], color=colors[i], lw=2.0)
    ax1.plot(x, nom, color="#333333", lw=1.2, ls="--")
    ax1.set_xticks(x, segs)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("特征阻抗 (Ω)")
    ax1.grid(True, axis="y", ls="--")
    ax1.set_title("（a）信号路径各段的特征阻抗", fontsize=9.5)
    ax1.text(0.02, 0.03, "$\\Gamma=(Z_L-Z_0)/(Z_L+Z_0)$\n40 Ω $\\to$ 65 Ω: $\\Gamma=+0.24$\n65 Ω $\\to$ 40 Ω: $\\Gamma=-0.24$",
             transform=ax1.transAxes, va="bottom", fontsize=8.0,
             bbox=dict(facecolor="white", edgecolor="#CCCCCC", alpha=0.9))

    t = np.linspace(0, 6, 800)
    v_ideal = np.where(t >= 0.3, 0.5, 0.0)
    v = np.where(t >= 0.3, 0.5 + 0.15 * np.exp(-(t - 0.3) / 3.0) * np.cos(2 * np.pi * 1.2 * (t - 0.3)), 0.0)
    ax2.plot(t, v_ideal, color=GREY, lw=1.2, ls="--", label="理想阶跃 0.5 V")
    ax2.plot(t, v, color=PRIMARY, lw=1.8, label="接收端：过冲 + 振铃")
    ax2.axhline(0.5, color=GREY, lw=0.7, ls=":")
    ax2.annotate("反射来回叠加", xy=(0.65, 0.62), xytext=(1.4, 0.7), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 0.85)
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("接收端电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    ax2.set_title("（b）阻抗不连续引起振铃", fontsize=9.5)
    return save(fig, "4.38", "pkg-impedance-discontinuity", output_dir)


def _pdn_impedance(output_dir: Path | None) -> Path:
    """PDN 阻抗 vs 频率与去耦电容谐振频率。
    阻抗模型取四条并联支路（R, L, C）：VRM(2 mΩ, 10 nH)、大电容(3 mΩ, 100 pH, 100 μF)、
    封装电容(3 mΩ, 50 pH, 1 μF)、片上电容(10 mΩ, 2 pH, 50 nF)；
    由此在 157 kHz、12 MHz、121 MHz 出现反谐振峰。Z_target 取 50 mV / 10 A = 5 mΩ 示例。
    右图按正文 f_res = 1/(2*pi*sqrt(L_pkg*C_decap))，L_pkg = 100 pH。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)
    f = np.logspace(3, 9, 1500)
    w = 2 * np.pi * f
    branches = [
        (2e-3, 10e-9, None),
        (3e-3, 100e-12, 100e-6),
        (3e-3, 50e-12, 1e-6),
        (10e-3, 2e-12, 50e-9),
    ]
    y = np.zeros_like(f, dtype=complex)
    for R, L, C in branches:
        z = R + 1j * w * L
        if C is not None:
            z = z + 1 / (1j * w * C)
        y = y + 1 / z
    ztot = np.abs(1 / y) * 1e3
    ax1.loglog(f, ztot, color=PRIMARY, lw=1.9, label="PDN 阻抗 $|Z(f)|$")
    ax1.axhline(5.0, color=SECONDARY, ls="--", lw=1.3, label="$Z_{target}$ = 5 mΩ")
    ax1.axvspan(1e3, 1e6, color="#FFF4E0", alpha=0.6, lw=0)
    ax1.axvspan(1e6, 1e8, color="#E8F5EE", alpha=0.6, lw=0)
    ax1.axvspan(1e8, 1e9, color="#EAF2F8", alpha=0.6, lw=0)
    ax1.text(3e4, 450, "VRM 主导\n(< 1 MHz)", fontsize=8, ha="center", va="top")
    ax1.text(1e7, 450, "封装/基板电容\n(1~100 MHz)", fontsize=8, ha="center", va="top")
    ax1.text(3e8, 450, "片上电容\n(> 100 MHz)", fontsize=8, ha="center", va="top")
    ax1.axvline(5e7, color=GREY, ls=":", lw=1.0)
    ax1.text(5e7, 0.62, "f_res 示例 50 MHz", fontsize=7.5, ha="center", color="#555555")
    ax1.set_xlim(1e3, 1e9)
    ax1.set_ylim(0.5, 500)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("阻抗 (mΩ)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower left")
    ax1.set_title("（a）PDN 阻抗：三个频段接力，反谐振峰越过目标", fontsize=9.5)
    ax1.annotate("反谐振峰 21 mΩ\n@ 157 kHz", xy=(1.57e5, 21.1), xytext=(1.5e3, 60), fontsize=7.5,
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax1.annotate("12.7 mΩ @ 12 MHz", xy=(1.24e7, 12.7), xytext=(1.2e5, 2.3), fontsize=7.5,
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax1.annotate("反谐振峰 57 mΩ\n@ 121 MHz", xy=(1.21e8, 56.7), xytext=(1.5e6, 120), fontsize=7.5,
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))

    L = 100e-12
    C = np.logspace(-9, -5, 300)
    fr = 1 / (2 * np.pi * np.sqrt(L * C))
    ax2.loglog(C, fr, color=PRIMARY, lw=1.9)
    for c, lab in ((1e-8, "10 nF: 159 MHz"), (1e-7, "100 nF: 50 MHz"), (1e-6, "1 μF: 15.9 MHz")):
        fv = 1 / (2 * np.pi * np.sqrt(L * c))
        ax2.plot([c], [fv], "o", color=SECONDARY, ms=6)
        ax2.annotate(lab, xy=(c, fv), xytext=(-8, 14), textcoords="offset points", fontsize=8, color=SECONDARY)
    ax2.set_xlabel("去耦电容 $C_{decap}$ (F)")
    ax2.set_ylabel("谐振频率 $f_{res}$ (Hz)")
    ax2.set_title("（b）$f_{res}=1/(2\\pi\\sqrt{L_{pkg}C_{decap}})$\n$L_{pkg}$=100 pH 时电容越大频率越低", fontsize=9)
    ax2.grid(True, which="both", ls="--")
    ax2.set_ylim(1e7, 1e9)
    from matplotlib.ticker import FuncFormatter, NullFormatter

    for ax in (ax1, ax2):
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
        ax.yaxis.set_minor_formatter(NullFormatter())
    return save(fig, "4.38", "pkg-pdn-impedance", output_dir)


def _tsv_example(output_dir: Path | None) -> Path:
    """算一遍：TSV 电阻与电感。正文数值：d=10 μm（r=5 μm）、h=100 μm、
    rho_Cu=1.7e-8 Ω·m、mu0=4*pi*1e-7 H/m -> R=21.6 mΩ、L=60 pH。
    对比：1 mm 键合线 1~2 nH（取 1.5 nH）、R_wire < 100 mΩ。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(3, width=3.5, height=3.4)
    ax1, ax2, ax3 = axes
    ax1.set_xlim(0, 10)
    ax1.set_ylim(-1.4, 8.6)
    ax1.axis("off")
    ax1.set_title("（a）铜填充 TSV 几何", fontsize=9.5)
    ax1.add_patch(Rectangle((1.8, 1.0), 5.2, 5.6, facecolor="#D9D9D9", edgecolor="#666666", lw=0.9))
    ax1.text(2.05, 6.25, "Si 衬底", fontsize=8.5, va="top")
    ax1.add_patch(Rectangle((4.0, 1.0), 1.0, 5.6, facecolor=ORANGE, edgecolor="#8A5A00", lw=0.8))
    ax1.text(4.5, 3.8, "Cu", fontsize=9, ha="center", va="center", rotation=90)
    ax1.annotate("", xy=(5.7, 1.0), xytext=(5.7, 6.6),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax1.text(5.95, 3.8, "h = 100 μm", fontsize=8.5, va="center", color=PRIMARY)
    ax1.annotate("", xy=(4.0, 7.3), xytext=(5.0, 7.3),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax1.text(4.5, 7.55, "d = 10 μm（r = 5 μm）", fontsize=8.2, ha="center", color=SECONDARY)
    ax1.text(5.0, -0.15, "$R_{TSV}=\\rho h/(\\pi r^2)\\approx 21.6$ mΩ", fontsize=8.5, ha="center")
    ax1.text(5.0, -0.95, "$L_{TSV}=(\\mu_0 h/2\\pi)\\ln(h/r)\\approx 60$ pH", fontsize=8.5, ha="center")

    ax2.bar(["TSV", "1 mm\n键合线"], [60, 1500], color=[PRIMARY, SECONDARY], width=0.5)
    ax2.text(0, 100, "60 pH", ha="center", fontsize=8.5)
    ax2.text(1, 1560, "1~2 nH\n(取 1.5 nH)", ha="center", fontsize=8.2)
    ax2.set_ylim(0, 1900)
    ax2.set_ylabel("寄生电感 (pH)")
    ax2.set_title("（b）电感小约 25 倍", fontsize=9.5)
    ax2.grid(True, axis="y", ls="--")

    ax3.bar(["TSV", "键合线"], [21.6, 100], color=[PRIMARY, SECONDARY], width=0.5)
    ax3.text(0, 26, "21.6 mΩ", ha="center", fontsize=8.5)
    ax3.text(1, 105, "< 100 mΩ", ha="center", fontsize=8.5)
    ax3.set_ylim(0, 125)
    ax3.set_ylabel("寄生电阻 (mΩ)")
    ax3.set_title("（c）电阻同在 10~100 mΩ 量级", fontsize=9.5)
    ax3.grid(True, axis="y", ls="--")
    return save(fig, "4.38", "pkg-tsv-example", output_dir)


def _sip_hetero(output_dir: Path | None) -> Path:
    """SiP 异构集成：不同工艺/材料的芯片装进同一封装，及四个核心挑战。
    数值依据正文：逻辑 3nm/5nm、DRAM 1z nm、射频 SiGe/GaAs/SOI、光电 InP/Si Photonics；
    CTE：Si 2.6 ppm/°C，有机基板 15~18 ppm/°C。"""
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.2, gridspec_kw={"width_ratios": [1.45, 1.0]})
    ax1.set_xlim(0, 12)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.set_title("（a）异构集成：一颗封装里放不同工艺的芯片", fontsize=10)
    ax1.add_patch(Rectangle((0.4, 0.55), 11.2, 0.75, facecolor="#E8EEF7", edgecolor="#666666", lw=0.8))
    ax1.text(0.65, 0.92, "共享封装基板 / 中介层", fontsize=8.5, va="center")
    for x in np.linspace(1.0, 11.0, 12):
        ax1.add_patch(Circle((x, 1.45), 0.1, facecolor=ORANGE, edgecolor="none"))
    ax1.add_patch(Rectangle((0.8, 1.7), 2.8, 1.9, facecolor="#BFBFBF", edgecolor="#333333", lw=0.8))
    ax1.text(2.2, 2.65, "逻辑\n3 nm / 5 nm", fontsize=8.5, ha="center", va="center")
    for k in range(3):
        ax1.add_patch(Rectangle((4.0, 1.7 + k * 0.55), 1.8, 0.45, facecolor="#BFD3EA", edgecolor="#4A6A8A", lw=0.6))
    ax1.text(4.9, 3.5, "DRAM\n1z nm", fontsize=8.5, ha="center", va="center")
    ax1.add_patch(Rectangle((6.3, 1.7), 1.7, 1.6, facecolor="#F4CCCC", edgecolor="#990000", lw=0.8))
    ax1.text(7.15, 2.5, "射频\nSiGe/GaAs", fontsize=8.2, ha="center", va="center")
    ax1.add_patch(Rectangle((8.5, 1.7), 2.6, 1.4, facecolor="#D9EAD3", edgecolor="#3D7A3D", lw=0.8))
    ax1.text(9.8, 2.4, "光电器件\nInP / Si 光子", fontsize=8.2, ha="center", va="center")
    ax1.add_patch(FancyBboxPatch((0.65, 1.55), 10.9, 2.45, boxstyle="round,pad=0.02,rounding_size=0.15",
                                 facecolor="none", edgecolor=SECONDARY, lw=1.1, ls="--"))
    ax1.text(6.1, 4.3, "同一个封装体（SiP）", fontsize=8.5, ha="center", color=SECONDARY)
    ax1.text(6.1, 0.2, "挑战：CTE 失配、热密度差异大、KGD 测试、系统协同设计", fontsize=8.3, ha="center")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("（b）异构集成的四个核心挑战", fontsize=10)
    items = [
        ("CTE 匹配", "各芯片与基板热膨胀系数不同\n（Si 2.6 vs 有机基板 15~18 ppm/°C）", "#EAF2F8", PRIMARY),
        ("热管理", "逻辑芯片热密度高，\n存储与射频发热特点不同", "#FFF4E0", ORANGE),
        ("KGD 测试", "封装前先确认每颗裸片是好的\n（Known Good Die）", "#E8F5EE", ACCENT),
        ("系统级协同设计", "芯片、封装、软件一起定义\n接口与散热方案", "#F4F0FA", PURPLE),
    ]
    for i, (head, body, face, edge) in enumerate(items):
        y = 7.6 - i * 2.35
        ax2.add_patch(FancyBboxPatch((0.4, y), 9.2, 1.9, boxstyle="round,pad=0.05,rounding_size=0.2",
                                     facecolor=face, edgecolor=edge, lw=1.2))
        ax2.text(0.75, y + 1.45, head, fontsize=9.5, va="center", color=edge)
        ax2.text(0.75, y + 0.65, body, fontsize=7.8, va="center")
    return save(fig, "4.38", "pkg-sip-hetero", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6))
    _wire_bond(axes[0])
    _flip_chip(axes[1])
    fig.suptitle("封装剖面：同样是把芯片接出去，走线越短寄生越小", fontsize=12)
    fig.tight_layout()
    return [
        save_svg(fig, "4.38", "package-cross-section", output_dir),
        _cowos_2p5d(output_dir),
        _hbm_stack(output_dir),
        _tsv_via_stack(output_dir),
        _wlcsp_rdl(output_dir),
        _fowlp_flow(output_dir),
        _parasitic_rlc(output_dir),
        _impedance_discontinuity(output_dir),
        _pdn_impedance(output_dir),
        _tsv_example(output_dir),
        _sip_hetero(output_dir),
    ]
