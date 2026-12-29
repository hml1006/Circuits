"""4.1 半导体工艺基础：光刻四步与 N 阱 CMOS 剖面。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.1"]

SUB = "#d9d9d9"
SUB_EDGE = "#555555"
RESIST = "#E69F00"
RESIST_EXPOSED = "#F6D08A"
MASK = "#4d4d4d"
NWELL = "#cfe3f5"
PWELL = "#f4d7d2"
NPLUS = "#9fd8c2"
PPLUS = "#f2b6c8"
POLY = "#b07aa1"
OXIDE = "#f0c808"
STI = "#bdbdbd"


def _litho_step(ax, step):
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.7, 6.8)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.4, 0.4, 9.2, 2.8, SUB, SUB_EDGE))
    windows = ((2.0, 3.6), (6.2, 7.8))

    if step == 1:
        ax.add_patch(_rect(0.4, 3.2, 9.2, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        ax.text(5, 4.9, "① 涂胶", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "旋涂感光胶", ha="center", va="bottom", fontsize=7)
        ax.text(8.0, 3.55, "光刻胶", ha="left", va="center", fontsize=7)
        return

    if step == 2:
        ax.add_patch(_rect(0.4, 3.2, 9.2, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        for x0, x1 in windows:
            ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST_EXPOSED, SUB_EDGE))
        ax.add_patch(_rect(0.4, 5.4, 9.2, 0.55, MASK, "#222222"))
        for x0, x1 in windows:
            ax.add_patch(_rect(x0, 5.4, x1 - x0, 0.55, "white", "white"))
        for x in (2.8, 7.0):
            ax.annotate("", xy=(x, 4.7), xytext=(x, 6.25),
                        arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.2))
        ax.text(5, 6.25, "② 曝光", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "掩模挡光", ha="center", va="bottom", fontsize=7)
        return

    if step == 3:
        for x0, x1 in ((0.4, 2.0), (3.6, 6.2), (7.8, 9.6)):
            ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST, SUB_EDGE, alpha=0.85))
        ax.text(5, 4.9, "③ 显影", ha="center", va="bottom", fontsize=9)
        ax.text(5, -0.18, "洗掉曝光的胶", ha="center", va="bottom", fontsize=7)
        return

    for x0, x1 in windows:
        ax.add_patch(_rect(x0, 1.3, x1 - x0, 1.9, "white", "white"))
        ax.add_patch(_rect(x0, 1.3, x1 - x0, 0.08, SUB_EDGE, SUB_EDGE))
    for x0, x1 in ((0.4, 2.0), (3.6, 6.2), (7.8, 9.6)):
        ax.add_patch(_rect(x0, 3.2, x1 - x0, 1.4, RESIST, SUB_EDGE, alpha=0.85))
    ax.text(5, 4.9, "④ 刻蚀", ha="center", va="bottom", fontsize=9)
    ax.text(5, -0.18, "图形进入衬底", ha="center", va="bottom", fontsize=7)


def _cmos(ax):
    ax.set_xlim(-0.3, 10.3)
    ax.set_ylim(-1.1, 4.2)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(_rect(0.2, 0.3, 9.6, 2.5, SUB, SUB_EDGE))
    ax.add_patch(_rect(5.6, 1.3, 4.0, 1.5, NWELL, "#7aa6c2"))

    # STI
    ax.add_patch(_rect(4.6, 2.35, 0.7, 0.45, STI, SUB_EDGE))
    ax.add_patch(_rect(0.2, 2.35, 0.2, 0.45, STI, SUB_EDGE))
    ax.add_patch(_rect(9.6, 2.35, 0.2, 0.45, STI, SUB_EDGE))

    # NMOS 源漏
    ax.add_patch(_rect(1.2, 2.35, 1.0, 0.45, NPLUS, "#3f7f63"))
    ax.add_patch(_rect(2.9, 2.35, 1.0, 0.45, NPLUS, "#3f7f63"))
    # PMOS 源漏
    ax.add_patch(_rect(6.3, 2.35, 0.9, 0.45, PPLUS, "#a34d6d"))
    ax.add_patch(_rect(7.9, 2.35, 0.9, 0.45, PPLUS, "#a34d6d"))

    # 栅氧与多晶硅栅
    ax.add_patch(_rect(2.2, 2.35, 0.7, 0.08, OXIDE, "#8a6d00"))
    ax.add_patch(_rect(2.2, 2.43, 0.7, 0.65, POLY, "#5b3a5b"))
    ax.add_patch(_rect(7.2, 2.35, 0.7, 0.08, OXIDE, "#8a6d00"))
    ax.add_patch(_rect(7.2, 2.43, 0.7, 0.65, POLY, "#5b3a5b"))

    # 侧墙
    for x in (2.08, 2.9, 7.08, 7.9):
        ax.add_patch(_rect(x, 2.43, 0.12, 0.55, "#d0d0d0", "#777777"))

    # 接触孔
    for x, y in ((1.55, 2.8), (3.25, 2.8), (2.45, 3.08), (6.6, 2.8), (8.25, 2.8), (7.45, 3.08)):
        ax.add_patch(_rect(x - 0.07, y - 0.08, 0.14, 0.5, "#333333", "#111111"))

    ax.text(2.55, 3.62, "G", ha="center", va="bottom", fontsize=10)
    ax.text(1.55, 2.62, "S", ha="center", va="top", fontsize=10)
    ax.text(3.25, 2.62, "D", ha="center", va="top", fontsize=10)
    ax.text(6.6, 2.62, "D", ha="center", va="top", fontsize=10)
    ax.text(8.25, 2.62, "S", ha="center", va="top", fontsize=10)
    ax.text(7.55, 3.62, "G", ha="center", va="bottom", fontsize=10)

    ax.text(3.1, 0.85, "P 衬底", ha="center", fontsize=10)
    ax.text(7.6, 0.85, "N 阱", ha="center", fontsize=10)
    ax.text(4.95, 3.55, "STI", ha="center", fontsize=8)
    ax.text(2.55, 1.35, "NMOS", ha="center", fontsize=10, color="#2f5f4b")
    ax.text(7.55, 1.35, "PMOS", ha="center", fontsize=10, color="#7a3350")
    ax.text(1.7, 2.1, "N+", ha="center", fontsize=8)
    ax.text(3.4, 2.1, "N+", ha="center", fontsize=8)
    ax.text(6.75, 2.1, "P+", ha="center", fontsize=8)
    ax.text(8.35, 2.1, "P+", ha="center", fontsize=8)
    ax.text(5.0, 3.95, "N 阱 CMOS 剖面：栅氧只留栅下，源漏注入落在各自阱内", ha="center", fontsize=10)


def _rect(x, y, w, h, face, edge, alpha=1.0):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=0.8, alpha=alpha)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.1）：工艺原理、公式曲线与流程配图
# ---------------------------------------------------------------------------

import math

import numpy as np

from common import save_dot
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, dot_graph, flow_nodes, panel_grid, save

NITRIDE = "#c8bfe0"
DIELECTRIC = "#cfe0ee"
METAL = "#c9a66b"


def _box(ax, x, y, w, h, face, edge="#555555", lw=0.8, alpha=1.0):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw, alpha=alpha))


def _frame(ax, xlim, ylim, title=None, fs=9.5):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _oxide_growth(output_dir: Path | None) -> Path:
    """4.1 氧化原理：氧穿过已有氧化层，在 Si/SiO2 界面生成新氧化层。"""
    fig, axes = panel_grid(2, width=4.6, height=3.4)
    cases = [
        (axes[0], 0.5, "干氧：$\\mathrm{Si+O_2\\to SiO_2}$（慢，膜致密）", r"O$_2$", PRIMARY, "同温度同时间约 30 nm"),
        (axes[1], 1.5, "湿氧：$\\mathrm{Si+2H_2O\\to SiO_2+2H_2}$（快，膜疏松）", r"H$_2$O", SKY, "同温度同时间约 150 nm"),
    ]
    for ax, tox, title, mol, color, note in cases:
        _frame(ax, (0, 10), (0, 5.4), title, fs=9)
        _box(ax, 0.3, 0.3, 9.4, 2.2, SUB, SUB_EDGE)
        consumed = 0.44 * tox
        y_int = 2.5 - consumed
        y_top = 2.5 + 0.56 * tox
        _box(ax, 0.3, y_int, 9.4, y_top - y_int, OXIDE, "#8a6d00", lw=1.4)
        ax.axhline(2.5, color=SUB_EDGE, ls="--", lw=0.8)
        ax.text(9.55, 2.56, "原硅表面", ha="right", va="bottom", fontsize=7, color="#555555")
        ax.text(5.0, (y_int + y_top) / 2, "SiO$_2$", ha="center", va="center", fontsize=8)
        for x in (1.6, 5.0, 8.4):
            arrow(ax, (x, 4.85), (x, y_int + 0.06), color=color, lw=1.3)
        ax.text(5.0, 4.98, mol + " 穿过氧化层扩散到界面", ha="center", va="bottom", fontsize=8, color=color)
        ax.annotate("", xy=(0.75, y_int), xytext=(0.75, 2.5), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
        ax.text(0.9, (y_int + 2.5) / 2, "消耗 0.44$t_{ox}$ 的硅", va="center", fontsize=7.5, color=SECONDARY)
        ax.annotate("", xy=(9.05, y_top), xytext=(9.05, 2.5), arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.0))
        ax.text(8.9, (y_top + 2.5) / 2, "表面抬高 0.56$t_{ox}$", ha="right", va="center", fontsize=7.5, color=ACCENT)
        ax.text(2.4, 0.62, note, ha="left", fontsize=8, color="#333333")
        ax.text(6.8, 0.62, "反应界面", ha="center", fontsize=8, color="#6b5200")
        ax.annotate("", xy=(6.8, y_int), xytext=(6.8, 0.75), arrowprops=dict(arrowstyle="->", color="#6b5200", lw=0.9))
    fig.suptitle("热氧化：新氧化层在硅/氧化层界面长出来，把硅吃掉一层", fontsize=12)
    return save(fig, "4.1", "oxide-growth", output_dir)


def _oxide_kinetics(output_dir: Path | None) -> Path:
    """4.2 氧化动力学：1000 °C 干氧/湿氧的厚度-时间曲线（Deal-Grove 典型量级）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    t = np.linspace(0, 4, 400)
    params = {"干氧": (0.0117, 0.165, PRIMARY), "湿氧": (0.287, 0.72, SECONDARY)}
    for name, (B, BA, color) in params.items():
        A = B / BA
        x = (-A + np.sqrt(A * A + 4 * B * t)) / 2
        ax.plot(t, x, color=color, lw=2.2)
        ax.plot(t[t <= 1.6], BA * t[t <= 1.6], ls="--", color=color, lw=1.0, alpha=0.7)
        ax.plot(t[t >= 1.0], np.sqrt(B * t[t >= 1.0]), ls=":", color=color, lw=1.3, alpha=0.9)
    ax.text(3.42, 0.80, "湿氧", color=SECONDARY, fontsize=9)
    ax.text(3.42, 0.19, "干氧", color=PRIMARY, fontsize=9)
    ax.annotate("薄层：切线斜率 = B/A（表面反应控制）", xy=(0.85, 0.61), xytext=(1.0, 0.66),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("厚层：$x_0 \\approx \\sqrt{Bt}$（扩散控制）", xy=(2.75, 0.88), xytext=(1.75, 1.04),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([1.0], [0.372], "o", color=SECONDARY, ms=5)
    ax.annotate("1 h：0.37 μm", xy=(1.0, 0.372), xytext=(8, 8), textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax.plot([1.0], [0.078], "o", color=PRIMARY, ms=5)
    ax.annotate("1 h：0.08 μm", xy=(1.0, 0.078), xytext=(8, -16), textcoords="offset points", fontsize=8.5, color=PRIMARY)
    ax.text(0.02, 0.97, "Deal-Grove：$x_0^2+Ax_0=B(t+\\tau)$\n"
            "1000 °C 典型值：干氧 B=0.0117 μm$^2$/h，B/A=0.165 μm/h\n"
            "湿氧 B=0.287 μm$^2$/h，B/A=0.72 μm/h",
            transform=ax.transAxes, va="top", fontsize=8, color="#333333",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#cccccc", alpha=0.9))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 1.16)
    ax.set_xlabel("氧化时间 t (h)")
    ax.set_ylabel("氧化层厚度 $x_0$ (μm)")
    ax.set_title("Deal-Grove：先线性、后抛物线，越厚越慢", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "4.1", "oxide-kinetics", output_dir)


def _litho_resolution(output_dir: Path | None) -> Path:
    """5.2 分辨率与焦深：R 是线宽，DOF 是对焦上下容差。"""
    from matplotlib.patches import FancyBboxPatch

    fig, axes = panel_grid(2, width=4.5, height=3.6)
    ax = axes[0]
    _frame(ax, (0, 10), (0, 6.2), "R：能画多细（线宽）", fs=10)
    _box(ax, 1.0, 4.9, 8.0, 0.55, MASK, "#222222")
    for x0 in (2.2, 4.2, 6.2):
        _box(ax, x0, 4.9, 1.2, 0.55, "white", "#222222")
    ax.text(5.0, 5.62, "掩模版（透光 / 挡光相间）", ha="center", fontsize=8)
    for x in (2.8, 4.8, 6.8):
        arrow(ax, (x, 4.72), (x, 3.62), color=ORANGE, lw=1.1)
    ax.text(5.0, 3.86, "镜头投影缩小", ha="center", fontsize=8, color=ORANGE)
    _box(ax, 0.8, 1.0, 8.4, 1.1, SUB, SUB_EDGE)
    for x0 in (2.6, 4.4, 6.2):
        _box(ax, x0, 2.1, 0.8, 0.9, RESIST, "#8a6d00", lw=1.2)
    ax.text(5.0, 0.45, "光刻胶图形：等线宽、等间距", ha="center", fontsize=8)
    ax.annotate("", xy=(2.6, 3.15), xytext=(3.4, 3.15), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(3.0, 3.26, "R", ha="center", va="bottom", fontsize=10, color=SECONDARY)
    ax.text(5.0, 1.55, "线宽 = 最小可分辨尺寸", ha="center", fontsize=8, color="#333333")

    ax = axes[1]
    _frame(ax, (0, 10), (0, 6.2), "DOF：能容忍的上下对焦偏差", fs=10)
    _box(ax, 0.6, 2.35, 8.8, 1.5, "#dff0e2", "#7bbf8e", lw=1.0, alpha=0.8)
    ax.text(9.2, 3.62, "DOF 窗口", ha="right", va="bottom", fontsize=8.5, color="#2f6b45")
    for y, label, sharp in ((4.75, "上偏焦：图形模糊", False), (3.1, "最佳焦面：图形清晰", True), (1.25, "下偏焦：图形模糊", False)):
        _box(ax, 0.8, y - 0.45, 4.3, 0.5, SUB, SUB_EDGE)
        for i in range(3):
            x0 = 1.1 + i * 1.25
            if sharp:
                _box(ax, x0, y + 0.05, 0.7, 0.42, RESIST, "#8a6d00", lw=1.0)
            else:
                ax.add_patch(FancyBboxPatch((x0, y + 0.05), 0.7, 0.42, boxstyle="round,pad=0,rounding_size=0.2",
                                            facecolor=RESIST_EXPOSED, edgecolor="#8a6d00", lw=0.8))
        ax.text(5.35, y - 0.15, label, va="center", fontsize=8.5, color="#333333")
    fig.suptitle("光刻的两个指标：R 看能画多细，DOF 看对焦能偏多少", fontsize=12)
    return save(fig, "4.1", "litho-resolution-dof", output_dir)


def _litho_na_sweep(output_dir: Path | None) -> Path:
    """算一遍：193 nm 光源下 R、DOF 随 NA 的变化，工作点 NA=0.93。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.4)
    na = np.linspace(0.5, 1.4, 300)
    lam, k1, k2 = 193.0, 0.35, 0.5
    R = k1 * lam / na
    DOF = k2 * lam / na ** 2
    ax.plot(na, R, color=PRIMARY, lw=2.2, label=r"$R=k_1\lambda/NA$（最小线宽）")
    ax.plot(na, DOF, color=SECONDARY, lw=2.2, label=r"$DOF=k_2\lambda/NA^2$（焦深）")
    ax.axvline(0.93, color=GREY, ls="--", lw=1.0)
    ax.plot([0.93], [72.6], "o", color=PRIMARY, ms=6)
    ax.plot([0.93], [111.6], "o", color=SECONDARY, ms=6)
    ax.annotate("NA=0.93（算一遍工作点）\n$R\\approx$72.6 nm，$DOF\\approx$111.6 nm", xy=(0.93, 111.6),
                xytext=(0.72, 168), fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.plot([1.35], [50.0], "o", color=PRIMARY, ms=5)
    ax.plot([1.35], [52.9], "o", color=SECONDARY, ms=5)
    ax.annotate("NA=1.35：R 约 50 nm\nDOF 只剩约 53 nm", xy=(1.35, 52.9), xytext=(1.02, 22),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(0.52, 205, "DOF 按 $1/NA^2$ 下降，比 R 快得多", fontsize=9, color=SECONDARY)
    ax.set_xlim(0.5, 1.4)
    ax.set_ylim(0, 225)
    ax.set_xlabel("数值孔径 NA")
    ax.set_ylabel("尺寸 (nm)")
    ax.set_title("193 nm 光源：加大 NA 能画更细，但焦深掉得更快", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    return save(fig, "4.1", "litho-na-sweep", output_dir)


def _litho_wavelength(output_dir: Path | None) -> Path:
    """5.3 光刻光源演进：波长随节点台阶式下降。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    segs = [
        (2.0, 0.5, 436, "g-line 436 nm", SKY),
        (0.5, 0.35, 365, "i-line 365 nm", GREEN),
        (0.35, 0.13, 248, "KrF 248 nm", ORANGE),
        (0.13, 0.007, 193, "ArF 193 nm", PRIMARY),
        (0.007, 0.003, 13.5, "EUV 13.5 nm", PURPLE),
    ]
    for x0, x1, wl, name, c in segs:
        ax.plot([x0, x1], [wl, wl], color=c, lw=5, solid_capstyle="butt")
        ax.plot([x1], [wl], "o", color=c, ms=5)
        xm = (x0 * x1) ** 0.5
        ax.text(xm, wl * 1.45, name, ha="center", va="bottom", fontsize=8, color=c)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(2.5, 0.0025)
    ax.set_ylim(7, 1100)
    ax.set_xticks([1, 0.35, 0.13, 0.045, 0.016, 0.005], ["1", "0.35", "0.13", "0.045", "0.016", "0.005"])
    ax.set_yticks([13.5, 193, 248, 365, 436], ["13.5", "193", "248", "365", "436"])
    ax.set_xlabel("技术节点 (μm，越往右越小)")
    ax.set_ylabel("曝光波长 (nm)")
    ax.text(1.8, 760, "ArF 193 nm：加浸没式与多重曝光，从 130 nm 一路用到 7 nm", fontsize=8.5, color=PRIMARY)
    ax.text(0.012, 26, "EUV：全反射光学、需真空", fontsize=8, color=PURPLE)
    ax.set_title("光刻光源演进：每一代节点都要更短的波长", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "4.1", "litho-wavelength-evolution", output_dir)


def _etch_profile_compare(output_dir: Path | None) -> Path:
    """6.1/6.2 刻蚀剖面：各向同性湿法、KOH 各向异性湿法、干法各向异性。"""
    from matplotlib.patches import Polygon, Wedge

    fig, axes = panel_grid(3, width=3.5, height=3.2)
    titles = ["湿法：各向同性", "KOH 湿法：各向异性", "干法等离子体：各向异性"]
    notes = [
        "横向与纵向一样快\n钻蚀、侧壁圆角",
        "<111> 晶面刻蚀极慢\n侧壁斜而平（约 54.7°）",
        "离子垂直轰击\n侧壁垂直、线宽不变",
    ]
    for ax, title, note in zip(axes, titles, notes):
        _frame(ax, (0, 10), (-1.4, 3.9), title, fs=9.5)
        ax.text(5.0, -1.05, note, ha="center", va="center", fontsize=8, color="#333333")
        _box(ax, 0.3, 0.3, 9.4, 2.2, SUB, SUB_EDGE)
    # 1 各向同性
    ax = axes[0]
    _box(ax, 0.3, 2.5, 3.5, 0.35, MASK, "#222222")
    _box(ax, 6.2, 2.5, 3.5, 0.35, MASK, "#222222")
    ax.add_patch(Wedge((5.0, 2.5), 2.0, 180, 360, facecolor="white", edgecolor=SUB_EDGE, lw=0.9))
    ax.annotate("钻蚀", xy=(2.95, 2.32), xytext=(1.0, 1.55), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("侧壁圆角", xy=(4.3, 1.1), xytext=(5.3, 0.75), fontsize=8, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    # 2 KOH 各向异性
    ax = axes[1]
    _box(ax, 0.3, 2.5, 2.9, 0.35, MASK, "#222222")
    _box(ax, 6.8, 2.5, 2.9, 0.35, MASK, "#222222")
    ax.add_patch(Polygon([(3.2, 2.5), (6.8, 2.5), (5.7, 0.6), (4.3, 0.6)], closed=True,
                         facecolor="white", edgecolor=SUB_EDGE, lw=0.9))
    ax.annotate("<111> 面", xy=(6.25, 1.55), xytext=(7.0, 1.15), fontsize=8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(4.45, 1.9, "54.7°", fontsize=8, color="#333333")
    # 3 干法各向异性
    ax = axes[2]
    _box(ax, 0.3, 2.5, 3.9, 0.35, MASK, "#222222")
    _box(ax, 5.8, 2.5, 3.9, 0.35, MASK, "#222222")
    ax.add_patch(Polygon([(4.2, 2.5), (5.8, 2.5), (5.8, 0.6), (4.2, 0.6)], closed=True,
                         facecolor="white", edgecolor=SUB_EDGE, lw=0.9))
    ax.annotate("掩模", xy=(8.0, 2.68), xytext=(7.5, 3.45), fontsize=8, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax.text(5.0, 3.25, "各向异性度 A = 1 - 横向/纵向 $\\approx$ 1\n选择比 = 目标速率 / 掩模速率",
            ha="center", fontsize=7.5, color=PRIMARY)
    fig.suptitle("刻蚀剖面：湿法往四周掏，干法只往下挖", fontsize=12)
    return save(fig, "4.1", "etch-profile-compare", output_dir)


def _dry_etch_rate(output_dir: Path | None) -> Path:
    """6.2 干法刻蚀：离子+自由基机制，以及 ER 与通量成正比。"""
    from matplotlib.patches import Polygon

    fig, axes = panel_grid(2, width=4.5, height=3.6)
    ax = axes[0]
    _frame(ax, (0, 10), (0, 5.6), "干法刻蚀：离子垂直轰击 + 自由基化学刻蚀", fs=9.5)
    _box(ax, 0.3, 0.3, 9.4, 2.2, SUB, SUB_EDGE)
    _box(ax, 0.3, 2.5, 3.8, 0.35, MASK, "#222222")
    _box(ax, 5.9, 2.5, 3.8, 0.35, MASK, "#222222")
    ax.add_patch(Polygon([(4.1, 2.5), (5.9, 2.5), (5.9, 0.8), (4.1, 0.8)],
                         closed=True, facecolor="white", edgecolor=SUB_EDGE, lw=0.9))
    for x in (4.5, 5.0, 5.5):
        arrow(ax, (x, 4.9), (x, 0.95), color=PRIMARY, lw=1.2)
    ax.text(5.0, 5.15, "等离子体：正离子向下加速", ha="center", fontsize=8, color=PRIMARY)
    for x0, x1 in ((1.2, 3.6), (8.4, 6.4)):
        arrow(ax, (x0, 3.3), (x1, 2.75), color=GREEN, lw=1.1, style="<->")
    ax.text(1.2, 3.6, "自由基：各向同性", fontsize=7.5, color=GREEN)
    ax.text(7.3, 3.6, "自由基", fontsize=7.5, color=GREEN)
    ax.text(5.0, 0.45, "侧壁有钝化保护，横向几乎不动", ha="center", fontsize=8, color="#333333")
    ax.text(2.2, 1.2, "掩模", ha="center", fontsize=8, color="#333333")

    ax = axes[1]
    gamma = np.linspace(0, 2e16, 100)
    NA = 6.022e23
    M_si, rho_si = 28.09, 2.33
    er = (1 / rho_si) * (M_si / NA) * gamma * 1e7 * 60
    ax.plot(gamma / 1e16, er, color=PRIMARY, lw=2.2, label="Si：M=28，ρ=2.33 g/cm$^3$")
    ax.plot(gamma / 1e16, er / 2, ls="--", color=GREY, lw=1.4, label="同通量、密度加倍的材料")
    ax.plot([1.0], [120], "o", color=PRIMARY, ms=5)
    ax.annotate("Γ=1e16：约 120 nm/min", xy=(1.0, 120), xytext=(0.35, 150), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([2.0], [240], "o", color=PRIMARY, ms=5)
    ax.annotate("Γ=2e16：约 240 nm/min（翻倍）", xy=(2.0, 240), xytext=(1.05, 205), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 2.1)
    ax.set_ylim(0, 280)
    ax.set_xlabel("反应物通量 Γ（10$^{16}$ cm$^{-2}$s$^{-1}$）")
    ax.set_ylabel("刻蚀速率 ER (nm/min)")
    ax.set_title("ER = M·Γ / (ρ·N$_A$)：通量越大越快，越密越慢", fontsize=9.5)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    return save(fig, "4.1", "dry-etch-rate", output_dir)


def _diffusion_profiles(output_dir: Path | None) -> Path:
    """7.1 扩散掺杂：浓度剖面随时间的推进，以及 D 随温度的指数上升。"""
    fig, axes = panel_grid(2, width=4.4, height=3.5)
    ax = axes[0]
    x = np.linspace(0, 1.2, 400)
    Cs = 1e20
    for s, c, lab in ((0.08, SKY, "t$_1$"), (0.16, PRIMARY, "t$_2$"), (0.28, SECONDARY, "t$_3$")):
        C = Cs * np.array([math.erfc(v / (2 * s)) for v in x])
        ax.semilogy(x, C, color=c, lw=2.0)
        ax.text(0.02, Cs * math.erfc(0.02 / (2 * s)) * 0.55, lab, color=c, fontsize=9)
    ax.axhline(Cs, color=GREY, ls=":", lw=1.0)
    ax.text(1.18, Cs * 1.3, "表面浓度 $C_s$ 固定", ha="right", fontsize=8, color="#555555")
    ax.annotate("时间越长，杂质扩散越深、曲线越平缓", xy=(0.55, 4e18), xytext=(0.2, 3e17),
                fontsize=8, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax.set_xlim(0, 1.2)
    ax.set_ylim(1e16, 5e20)
    ax.set_xlabel("深度 x (μm)")
    ax.set_ylabel("杂质浓度 C (cm$^{-3}$)")
    ax.set_title("扩散：表面最高，越往里越低、越平", fontsize=9.5)
    ax.grid(True, which="both", ls="--")

    ax = axes[1]
    Tc = np.linspace(800, 1200, 300)
    Tk = Tc + 273.15
    D0, Ea, k = 1.0, 3.5, 8.617e-5
    D = D0 * np.exp(-Ea / (k * Tk))
    ax.semilogy(Tc, D, color=PRIMARY, lw=2.2)
    ax.plot([1000, 1100], [1.4e-14, 1.43e-13], "o", color=SECONDARY, ms=5)
    ax.annotate("1000 °C：1.4e-14 cm$^2$/s", xy=(1000, 1.4e-14), xytext=(830, 2e-14), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("1100 °C：1.4e-13 cm$^2$/s（约 10 倍）", xy=(1100, 1.43e-13), xytext=(860, 8e-13), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(820, 2e-17, "D = D$_0$ exp(-E$_a$/kT)\n每升约 100 °C，D 约涨 10 倍", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(800, 1200)
    ax.set_ylim(1e-18, 1e-10)
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: "1e%d" % int(round(math.log10(v)))))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("温度 (°C)")
    ax.set_ylabel("扩散系数 D (cm$^2$/s)")
    ax.set_title("Arrhenius：温度稍升，扩散系数暴涨", fontsize=9.5)
    ax.grid(True, which="both", ls="--")
    return save(fig, "4.1", "diffusion-profiles", output_dir)


def _implant_profile(output_dir: Path | None) -> Path:
    """7.2 离子注入：注入高斯峰在 Rp 处，扩散在表面最高，退火后峰变矮变宽。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.2)
    x = np.linspace(0, 1.6, 500)

    def gauss(Rp, dRp, Q=1e15):
        sig = dRp * 1e-4
        peak = Q / (np.sqrt(2 * np.pi) * sig)
        return peak * np.exp(-((x - Rp) * 1e-4) ** 2 / (2 * sig ** 2))

    ax.semilogy(x, gauss(0.5, 0.12), color=PRIMARY, lw=2.2, label="注入后（$R_p$=0.5 μm，$\\Delta R_p$=0.12 μm）")
    ax.semilogy(x, gauss(0.5, 0.20), color=SKY, lw=2.0, ls="--", label="退火后（峰变矮、变宽）")
    Cs, s = 5e19, 0.25
    ax.semilogy(x, Cs * np.array([math.erfc(v / (2 * s)) for v in x]), color=SECONDARY, lw=2.0,
                label="扩散掺杂（表面最高，单调下降）")
    ax.axvline(0.5, color=GREY, ls=":", lw=1.1)
    ax.annotate("峰值在 $R_p$=0.5 μm，不在表面", xy=(0.5, 3.32e19), xytext=(0.06, 1.3e20),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("", xy=(0.38, 6e18), xytext=(0.62, 6e18), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(0.5, 7.2e18, "$\\Delta R_p$：峰的宽度", ha="center", fontsize=8, color="#333333")
    ax.annotate("退火让杂质向两侧扩散", xy=(0.78, 8e18), xytext=(0.95, 3e18), fontsize=8, color=SKY,
                arrowprops=dict(arrowstyle="->", color=SKY, lw=0.8))
    ax.set_xlim(0, 1.6)
    ax.set_ylim(1e16, 3e20)
    ax.set_xlabel("深度 x (μm)")
    ax.set_ylabel("杂质浓度 (cm$^{-3}$)")
    ax.set_title("离子注入 vs 扩散：一个峰在体内，一个峰在表面", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "4.1", "implant-profile", output_dir)


def _cvd_regimes(output_dir: Path | None) -> Path:
    """8.1 CVD：四步过程与速率控制机制（低温表面反应 / 高温质量传输）。"""
    fig, axes = panel_grid(2, width=4.6, height=3.6)
    ax = axes[0]
    _frame(ax, (0, 10), (0, 5.2), "CVD 四步：送气、吸附、反应、脱附", fs=9.5)
    _box(ax, 0.3, 0.3, 9.4, 1.3, SUB, SUB_EDGE)
    _box(ax, 0.3, 1.6, 9.4, 0.3, OXIDE, "#8a6d00")
    ax.text(1.1, 0.75, "衬底", fontsize=8)
    ax.text(1.1, 1.75, "薄膜（密度 ρ）", fontsize=7.5, color="#6b5200")
    ax.axhline(2.75, color=GREY, ls="--", lw=1.0)
    ax.text(0.45, 2.85, "边界层", fontsize=7.5, color="#555555")
    arrow(ax, (0.5, 4.45), (4.2, 4.45), color=SKY, lw=1.5)
    ax.text(4.4, 4.45, "主气流：前驱体浓度 $C_g$", va="center", fontsize=8, color=SKY)
    arrow(ax, (1.9, 4.2), (1.9, 1.98), color=PRIMARY, lw=1.2)
    ax.text(2.05, 3.3, "① 气相传输\n（穿过边界层扩散）", fontsize=7.5, color=PRIMARY)
    arrow(ax, (4.2, 2.5), (4.2, 2.0), color=SECONDARY, lw=1.1)
    ax.text(4.35, 2.35, "② 表面吸附", fontsize=7.5, color=SECONDARY)
    arrow(ax, (6.4, 2.5), (6.4, 2.0), color=SECONDARY, lw=1.1)
    ax.text(6.55, 2.35, "③ 表面反应生成薄膜", fontsize=7.5, color=SECONDARY)
    arrow(ax, (8.6, 2.0), (8.6, 4.2), color=GREEN, lw=1.2)
    ax.text(8.05, 4.35, "④ 副产物脱附", fontsize=7.5, color=GREEN)

    ax = axes[1]
    x = np.linspace(0.6, 1.0, 300)
    T = 1000.0 / x
    G_surf = 5.6e7 * np.exp(-1.6 / (8.617e-5 * T))
    G_mass = 50.0
    G = 1.0 / (1.0 / G_surf + 1.0 / G_mass)
    ax.axvspan(0.6, 0.75, color="#e8f0f8", alpha=0.8, lw=0)
    ax.axvspan(0.75, 1.0, color="#fdf1dc", alpha=0.8, lw=0)
    ax.plot(x, G, color=PRIMARY, lw=2.4, label="实际速率 G")
    ax.plot(x, G_surf, ls="--", color=SECONDARY, lw=1.4, label="表面反应极限 $k_sC_g/\\rho$")
    ax.plot(x, np.full_like(x, G_mass), ls=":", color=GREEN, lw=1.6, label="供气极限 $h_gC_g/\\rho$")
    ax.axvline(0.75, color=GREY, ls="--", lw=1.0)
    ax.text(0.615, 50, "高温：质量传输控制\n供气决定，再升温也不快", fontsize=7.5, color=GREEN)
    ax.text(0.80, 36, "低温：表面反应控制\n斜率大，温度敏感", fontsize=8, color=SECONDARY)
    ax.annotate("两步一样慢（过渡点）", xy=(0.75, 25), xytext=(0.82, 22), fontsize=8, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax.set_xlim(0.6, 1.0)
    ax.set_ylim(0, 62)
    ax.set_xticks([0.6, 0.7, 0.8, 0.9, 1.0], ["1394", "1156", "977", "838", "727"])
    ax.set_xlabel("1000/T（K$^{-1}$，刻度数字为温度 °C）")
    ax.set_ylabel("沉积速率 G（相对值）")
    ax.set_title("哪一步慢就卡在哪一步", fontsize=9.5)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    return save(fig, "4.1", "cvd-regimes", output_dir)


def _pecvd_temperature(output_dir: Path | None) -> Path:
    """8.3 PECVD：工艺温度落在后道热预算内。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    rows = [
        ("热氧化（前道）", 800, 1200, ORANGE, "800~1200 °C"),
        ("热 CVD", 600, 900, ORANGE, "600~900 °C"),
        ("PECVD", 200, 400, PRIMARY, "200~400 °C"),
    ]
    for i, (name, lo, hi, c, lab) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, hi - lo, left=lo, height=0.5, color=c, alpha=0.85, edgecolor=c)
        ax.text((lo + hi) / 2, y, lab, ha="center", va="center", fontsize=9, color="white")
    ax.axvline(425, color=SECONDARY, ls="--", lw=1.5)
    ax.text(435, 2.42, "后道热预算上限\n约 400~450 °C", color=SECONDARY, fontsize=8.5, va="top")
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_xlim(0, 1350)
    ax.set_ylim(-0.6, 2.75)
    ax.set_xlabel("工艺温度 (°C)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("PECVD 的低温窗口：不烤坏已有的掺杂结与金属互连", fontsize=10)
    ax.text(0.01, 0.04, "热 CVD（600~900 °C）放到后道会把金属互连和浅结烤坏，所以层间介质、钝化层改用 PECVD",
            transform=ax.transAxes, fontsize=8, color="#333333")
    return save(fig, "4.1", "pecvd-temperature", output_dir)


def _ald_cycle(output_dir: Path | None) -> Path:
    """8.4 ALD：自限制饱和曲线与脉冲循环时序。"""
    fig, axes = panel_grid(2, width=4.5, height=3.5)
    ax = axes[0]
    dose = np.linspace(0, 2.0, 300)
    gpc = 1.0 * (1 - np.exp(-dose / 0.25))
    ax.plot(dose, gpc, color=PRIMARY, lw=2.2)
    ax.axhline(1.0, color=GREY, ls="--", lw=1.0)
    ax.text(1.98, 1.03, "饱和：约 1 Å/循环", ha="right", fontsize=8.5, color="#333333")
    ax.annotate("表面位点被占满后再喷也不长\n（自限制）", xy=(1.1, 0.99), xytext=(0.55, 0.62), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 2.0)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("前驱体剂量（相对值）")
    ax.set_ylabel("每循环生长量 (Å/cycle)")
    ax.set_title("ALD：喷够就饱和，厚度由循环数决定", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[1]
    _frame(ax, (-1.9, 4.15), (0.5, 2.45), "一个 ALD 循环：A 脉冲 - 吹扫 - B 脉冲 - 吹扫", fs=9)
    lanes = [("前驱体 A", 1.85, PRIMARY, [(0, 0.5), (2, 2.5)]),
             ("吹扫", 1.35, GREY, [(0.5, 1.0), (1.5, 2.0), (2.5, 3.0), (3.5, 4.0)]),
             ("反应物 B", 0.85, SECONDARY, [(1.0, 1.5), (3.0, 3.5)])]
    for name, y, c, blocks in lanes:
        ax.text(-0.12, y + 0.15, name, ha="right", va="center", fontsize=8.5)
        for x0, x1 in blocks:
            _box(ax, x0, y, x1 - x0, 0.32, c, c, lw=0.8, alpha=0.85)
    ax.annotate("", xy=(0, 0.62), xytext=(2, 0.62), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(1.0, 0.68, "1 个循环 $\\approx$ 1 Å", ha="center", fontsize=8.5, color="#333333")
    ax.annotate("", xy=(2, 0.62), xytext=(4, 0.62), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(3.0, 0.68, "再 1 个循环 $\\approx$ 再 +1 Å", ha="center", fontsize=8.5, color="#333333")
    ax.text(1.0, 2.28, "一个循环 ≈ 1 Å；20 个循环 ≈ 2 nm", ha="center", fontsize=7.5, color=PRIMARY)
    return save(fig, "4.1", "ald-cycle", output_dir)


def _cmp_planarization(output_dir: Path | None) -> Path:
    """9 CMP：抛光前后剖面与 Preston 方程 RR=Kp·P·V。"""
    fig, axes = panel_grid(2, width=4.5, height=3.8)
    ax = axes[0]
    _frame(ax, (0, 10), (0, 6.0), "CMP 前起伏，CMP 后全局平坦", fs=9.5)
    # CMP 前
    ax.text(0.4, 5.75, "CMP 前", fontsize=8.5, color="#333333", va="top")
    _box(ax, 0.4, 3.2, 9.2, 0.5, SUB, SUB_EDGE)
    profile = [(0.4, 4.25), (1.2, 4.25), (1.2, 4.75), (2.1, 4.75), (2.1, 4.25), (3.0, 4.25), (3.0, 4.75),
               (3.9, 4.75), (3.9, 4.25), (4.8, 4.25), (4.8, 4.75), (5.7, 4.75), (5.7, 4.25), (6.6, 4.25),
               (6.6, 4.75), (7.5, 4.75), (7.5, 4.25), (9.6, 4.25)]
    ax.fill([0.4] + [p[0] for p in profile] + [9.6], [3.7] + [p[1] for p in profile] + [3.7],
            facecolor=DIELECTRIC, edgecolor=SUB_EDGE, lw=0.8)
    for x0 in (1.2, 3.0, 4.8, 6.6):
        _box(ax, x0, 3.7, 0.9, 0.7, METAL, "#7a5a2a")
    ax.axhline(4.3, color=SECONDARY, ls="--", lw=1.0)
    ax.text(9.5, 4.36, "要磨到的平面", ha="right", va="bottom", fontsize=7.5, color=SECONDARY)
    ax.text(0.6, 3.42, "金属线 + 介质：表面高低起伏", fontsize=7.5, color="#333333")
    # CMP 后
    ax.text(0.4, 2.7, "CMP 后", fontsize=8.5, color="#333333", va="top")
    _box(ax, 0.4, 0.3, 9.2, 0.5, SUB, SUB_EDGE)
    _box(ax, 0.4, 0.8, 9.2, 0.75, DIELECTRIC, SUB_EDGE)
    for x0 in (1.2, 3.0, 4.8, 6.6):
        _box(ax, x0, 0.8, 0.9, 0.75, METAL, "#7a5a2a")
    ax.plot([0.4, 9.6], [1.55, 1.55], color=PRIMARY, lw=1.6)
    ax.text(9.5, 1.62, "表面齐平", ha="right", va="bottom", fontsize=7.5, color=PRIMARY)
    ax.text(0.6, 0.42, "同一平面：后续光刻才能对准", fontsize=7.5, color="#333333")

    ax = axes[1]
    P = np.linspace(0, 5, 100)
    Kp = 66.7
    ax.plot(P, Kp * P * 0.5, color=PRIMARY, lw=2.2, label="V=0.5 m/s")
    ax.plot(P, Kp * P * 1.0, color=SECONDARY, lw=2.2, label="V=1.0 m/s")
    ax.plot([3.0], [100.0], "o", color=PRIMARY, ms=6)
    ax.annotate("P=3 psi，V=0.5 m/s\nRR=100 nm/min", xy=(3.0, 100.0), xytext=(3.25, 60),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(0.15, 300, "RR = $K_p$·P·V\n压力翻倍或转速翻倍，速率就翻倍", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 360)
    ax.set_xlabel("施加压力 P (psi)")
    ax.set_ylabel("抛光速率 RR (nm/min)")
    ax.set_title("Preston 方程：速率正比于压力与转速", fontsize=9.5)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    return save(fig, "4.1", "cmp-planarization", output_dir)


def _cmos_feol(ax):
    """画已完成的 FEOL 结构：衬底、N 阱、STI、源漏、栅、侧墙。"""
    _box(ax, 0.2, 0.2, 9.6, 1.9, SUB, SUB_EDGE)
    _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
    for x, w in ((0.2, 0.7), (4.3, 0.9), (9.1, 0.7)):
        _box(ax, x, 1.65, w, 0.45, STI, SUB_EDGE)
    _box(ax, 0.9, 1.75, 0.75, 0.35, NPLUS, "#3f7f63")
    _box(ax, 3.55, 1.75, 0.75, 0.35, NPLUS, "#3f7f63")
    _box(ax, 5.2, 1.75, 1.0, 0.35, PPLUS, "#a34d6d")
    _box(ax, 8.1, 1.75, 1.0, 0.35, PPLUS, "#a34d6d")
    _box(ax, 1.65, 1.92, 0.45, 0.18, "#bfe6d4", "#6aa88f")
    _box(ax, 3.1, 1.92, 0.45, 0.18, "#bfe6d4", "#6aa88f")
    _box(ax, 6.2, 1.92, 0.45, 0.18, "#f6d0de", "#c78aa1")
    _box(ax, 7.65, 1.92, 0.45, 0.18, "#f6d0de", "#c78aa1")
    _box(ax, 0.9, 2.1, 3.4, 0.09, OXIDE, "#8a6d00")
    _box(ax, 5.2, 2.1, 3.9, 0.09, OXIDE, "#8a6d00")
    _box(ax, 2.1, 2.19, 1.0, 0.6, POLY, "#5b3a5b")
    _box(ax, 6.65, 2.19, 1.0, 0.6, POLY, "#5b3a5b")
    for x in (1.92, 3.1, 6.47, 7.65):
        _box(ax, x, 2.19, 0.18, 0.6, "#d9d9d9", "#777777")


def _cmos_step(ax, step):
    _frame(ax, (0, 10), (-1.35, 5.0), None)
    titles = {
        1: "1 垫氧化", 2: "2 氮化硅沉积", 3: "3 有源区光刻刻蚀", 4: "4 N 阱注入与推阱",
        5: "5 STI 形成", 6: "6 栅氧化层生长", 7: "7 多晶硅栅沉积刻蚀", 8: "8 LDD 注入",
        9: "9 侧墙形成", 10: "10 源漏重掺杂注入", 11: "11 快速热退火 RTA",
        12: "12 接触孔形成", 13: "13 金属化（M1）", 14: "14 钝化层",
    }
    notes = {
        1: "在硅表面热氧化一层 SiO$_2$（垫氧化）",
        2: "再淀积 Si$_3$N$_4$，作为 STI 的硬掩模",
        3: "刻出有源区窗口，露出待做隔离的位置",
        4: "右侧注入 P 离子并推阱，形成 N 阱",
        5: "沟槽填氧化物并磨平，STI 隔开器件",
        6: "去掉垫氧化，重新长薄栅氧（只在有源区）",
        7: "淀积多晶硅并刻出两条栅",
        8: "以栅为掩模轻掺杂，形成 LDD",
        9: "栅两侧做侧墙，把 LDD 推到侧墙下",
        10: "以栅 + 侧墙为掩模重掺杂，形成源漏",
        11: "RTA：约 1000 °C 数秒，激活杂质、修复晶格",
        12: "淀积层间介质，刻出接触孔到源漏和栅",
        13: "填金属并刻出 M1，把器件连起来",
        14: "最上面盖钝化层，只在焊盘处开窗",
    }
    ax.set_title(titles[step], fontsize=9)
    ax.text(5.0, -0.95, notes[step], ha="center", va="center", fontsize=7.5, color="#333333")
    _box(ax, 0.2, 0.2, 9.6, 1.9, SUB, SUB_EDGE)

    if step == 1:
        _box(ax, 0.2, 2.1, 9.6, 0.2, OXIDE, SECONDARY, lw=1.6)
        ax.text(5.0, 2.48, "垫氧化层", ha="center", fontsize=7.5)
    elif step == 2:
        _box(ax, 0.2, 2.1, 9.6, 0.2, OXIDE, "#8a6d00")
        _box(ax, 0.2, 2.3, 9.6, 0.35, NITRIDE, SECONDARY, lw=1.6)
        ax.text(5.0, 2.62, "Si$_3$N$_4$", ha="center", fontsize=7.5)
    elif step == 3:
        for x, w in ((0.9, 3.4), (5.2, 3.9)):
            _box(ax, x, 2.1, w, 0.2, OXIDE, "#8a6d00")
            _box(ax, x, 2.3, w, 0.35, NITRIDE, SECONDARY, lw=1.4)
        ax.annotate("刻出窗口", xy=(4.75, 2.25), xytext=(4.75, 3.1), ha="center", fontsize=7.5,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    elif step == 4:
        for x, w in ((0.9, 3.4), (5.2, 3.9)):
            _box(ax, x, 2.1, w, 0.2, OXIDE, "#8a6d00")
            _box(ax, x, 2.3, w, 0.35, NITRIDE, "#6b6280")
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, SECONDARY, lw=1.6)
        ax.text(7.15, 1.5, "N 阱", ha="center", fontsize=7.5)
        for x in (6.1, 7.15, 8.2):
            arrow(ax, (x, 3.55), (x, 2.72), color=SECONDARY, lw=1.1)
        ax.text(7.15, 3.68, "P 离子注入 + 推阱", ha="center", fontsize=7.5, color=SECONDARY)
    elif step == 5:
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
        _box(ax, 4.3, 1.65, 0.9, 0.45, STI, SECONDARY, lw=1.6)
        _box(ax, 0.2, 1.65, 0.7, 0.45, STI, SUB_EDGE)
        _box(ax, 9.1, 1.65, 0.7, 0.45, STI, SUB_EDGE)
        ax.text(4.75, 2.25, "STI", ha="center", fontsize=7.5)
    elif step == 6:
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
        for x, w in ((0.2, 0.7), (4.3, 0.9), (9.1, 0.7)):
            _box(ax, x, 1.65, w, 0.45, STI, SUB_EDGE)
        _box(ax, 0.9, 2.1, 3.4, 0.09, OXIDE, SECONDARY, lw=1.6)
        _box(ax, 5.2, 2.1, 3.9, 0.09, OXIDE, SECONDARY, lw=1.6)
        ax.annotate("薄栅氧", xy=(2.6, 2.16), xytext=(2.6, 2.75), ha="center", fontsize=7.5,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    elif step == 7:
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
        for x, w in ((0.2, 0.7), (4.3, 0.9), (9.1, 0.7)):
            _box(ax, x, 1.65, w, 0.45, STI, SUB_EDGE)
        _box(ax, 0.9, 2.1, 3.4, 0.09, OXIDE, "#8a6d00")
        _box(ax, 5.2, 2.1, 3.9, 0.09, OXIDE, "#8a6d00")
        for x in (2.1, 6.65):
            _box(ax, x, 2.19, 1.0, 0.6, POLY, SECONDARY, lw=1.6)
        ax.text(2.6, 2.49, "栅", ha="center", va="center", fontsize=7.5, color="white")
        ax.text(7.15, 2.49, "栅", ha="center", va="center", fontsize=7.5, color="white")
    elif step == 8:
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
        for x, w in ((0.2, 0.7), (4.3, 0.9), (9.1, 0.7)):
            _box(ax, x, 1.65, w, 0.45, STI, SUB_EDGE)
        _box(ax, 0.9, 2.1, 3.4, 0.09, OXIDE, "#8a6d00")
        _box(ax, 5.2, 2.1, 3.9, 0.09, OXIDE, "#8a6d00")
        for x in (2.1, 6.65):
            _box(ax, x, 2.19, 1.0, 0.6, POLY, "#5b3a5b")
        for x in (1.65, 3.1):
            _box(ax, x, 1.92, 0.45, 0.18, "#bfe6d4", SECONDARY, lw=1.4)
        for x in (6.2, 7.65):
            _box(ax, x, 1.92, 0.45, 0.18, "#f6d0de", SECONDARY, lw=1.4)
        ax.annotate("LDD 浅结", xy=(1.85, 2.02), xytext=(1.6, 1.35), ha="center", fontsize=7.5,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    elif step == 9:
        _box(ax, 5.2, 0.95, 3.9, 1.15, NWELL, "#7aa6c2")
        for x, w in ((0.2, 0.7), (4.3, 0.9), (9.1, 0.7)):
            _box(ax, x, 1.65, w, 0.45, STI, SUB_EDGE)
        _box(ax, 0.9, 2.1, 3.4, 0.09, OXIDE, "#8a6d00")
        _box(ax, 5.2, 2.1, 3.9, 0.09, OXIDE, "#8a6d00")
        for x in (2.1, 6.65):
            _box(ax, x, 2.19, 1.0, 0.6, POLY, "#5b3a5b")
        for x in (1.65, 3.1):
            _box(ax, x, 1.92, 0.45, 0.18, "#bfe6d4", "#6aa88f")
        for x in (6.2, 7.65):
            _box(ax, x, 1.92, 0.45, 0.18, "#f6d0de", "#c78aa1")
        for x in (1.92, 3.1, 6.47, 7.65):
            _box(ax, x, 2.19, 0.18, 0.6, "#d9d9d9", SECONDARY, lw=1.4)
        ax.annotate("侧墙", xy=(2.0, 2.7), xytext=(1.15, 3.15), fontsize=7.5,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    elif step in (10, 11):
        _cmos_feol(ax)
        if step == 11:
            for x in (1.2, 3.0, 5.0, 7.0, 8.8):
                arrow(ax, (x, 3.15), (x, 3.65), color=ORANGE, lw=1.2)
            ax.text(5.0, 3.85, "退火：激活杂质、修复晶格", ha="center", fontsize=7.5, color=ORANGE)
        else:
            ax.text(1.27, 1.92, "N+", ha="center", va="center", fontsize=6.5)
            ax.text(3.92, 1.92, "N+", ha="center", va="center", fontsize=6.5)
            ax.text(5.7, 1.92, "P+", ha="center", va="center", fontsize=6.5)
            ax.text(8.6, 1.92, "P+", ha="center", va="center", fontsize=6.5)
    elif step in (12, 13, 14):
        _cmos_feol(ax)
        _box(ax, 0.2, 2.1, 9.6, 1.45, "#e8eef5", SECONDARY, lw=1.4, alpha=0.82)
        for x in (1.275, 3.925, 5.7, 8.6):
            _box(ax, x - 0.11, 2.1, 0.22, 1.45, "#333333", "#111111")
        for x in (2.6, 7.15):
            _box(ax, x - 0.11, 2.79, 0.22, 0.76, "#333333", "#111111")
        if step == 12:
            ax.text(4.7, 3.3, "层间介质", ha="center", fontsize=7.5)
        elif step == 13:
            for x in (0.85, 3.5):
                _box(ax, x, 3.55, 0.85, 0.3, METAL, SECONDARY, lw=1.4)
            for x in (2.25, 5.35, 6.8, 8.25):
                _box(ax, x, 3.55, 0.7, 0.3, METAL, SECONDARY, lw=1.4)
            ax.text(5.0, 4.0, "M1 金属互连", ha="center", fontsize=7.5)
        else:
            for x in (0.85, 3.5):
                _box(ax, x, 3.55, 0.85, 0.3, METAL, "#7a5a2a")
            for x in (2.25, 5.35, 6.8, 8.25):
                _box(ax, x, 3.55, 0.7, 0.3, METAL, "#7a5a2a")
            _box(ax, 0.2, 3.85, 9.6, 0.3, "#dfe8d8", SECONDARY, lw=1.6)
            _box(ax, 1.0, 3.85, 0.55, 0.3, "white", "#888888")
            ax.text(5.0, 4.35, "钝化层（焊盘处开窗）", ha="center", fontsize=7.5)


def _cmos_14step(output_dir: Path | None) -> Path:
    """10.1 N 阱 CMOS 14 步截面演进（每格高亮本步新增/改变的层）。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.6, 8.8))
    gs = fig.add_gridspec(3, 5, hspace=0.3, wspace=0.06)
    for i in range(14):
        ax = fig.add_subplot(gs[i // 5, i % 5])
        _cmos_step(ax, i + 1)
    ax_note = fig.add_subplot(gs[2, 4])
    ax_note.axis("off")
    ax_note.text(0.5, 0.55, "每格红框 = 本步新增或改变的层\n\n顺序：先做隔离与阱，\n再做栅与源漏，最后连线",
                 ha="center", va="center", fontsize=9, color="#333333", transform=ax_note.transAxes)
    fig.suptitle("N 阱 CMOS 14 步截面演进：每格只高亮本步新增的层", fontsize=13)
    return save_svg(fig, "4.1", "cmos-14step", output_dir)


def _well_compare(output_dir: Path | None) -> Path:
    """10.2 N 阱、P 阱与双阱工艺的衬底/阱布局对比。"""
    fig, axes = panel_grid(3, width=3.5, height=3.2)
    cases = [
        ("N 阱工艺（P 衬底）", "P 衬底", "NMOS 做在 P 衬底上，PMOS 做在 N 阱里", False),
        ("P 阱工艺（N 衬底）", "N 衬底", "NMOS 做在 P 阱里，PMOS 做在 N 衬底上", True),
        ("双阱工艺（N+ 衬底 + N- 外延）", "N- 外延", "N 阱与 P 阱分别注入，浓度可独立优化", None),
    ]
    for ax, (title, subname, note, flip) in zip(axes, cases):
        _frame(ax, (0, 10), (-1.15, 4.4), title, fs=9)
        ax.text(5.0, -0.75, note, ha="center", va="center", fontsize=7.5, color="#333333")
        if flip is None:
            _box(ax, 0.3, 0.4, 9.4, 0.5, "#cfe3f5", SUB_EDGE)
            ax.text(5.0, 0.65, "N+ 衬底", ha="center", va="center", fontsize=7)
            _box(ax, 0.3, 0.9, 9.4, 1.6, "#e6eef5", SUB_EDGE)
            ax.text(5.0, 2.25, subname, ha="center", va="center", fontsize=7.5)
            _box(ax, 0.8, 1.2, 3.9, 1.3, PWELL, "#b06a5e", lw=1.2)
            _box(ax, 5.3, 1.2, 3.9, 1.3, NWELL, "#7aa6c2", lw=1.2)
            ax.text(2.75, 1.85, "P 阱", ha="center", fontsize=8)
            ax.text(7.25, 1.85, "N 阱", ha="center", fontsize=8)
            ax.text(2.75, 3.15, "NMOS", ha="center", fontsize=8.5, color="#2f5f4b")
            ax.text(7.25, 3.15, "PMOS", ha="center", fontsize=8.5, color="#7a3350")
        elif flip:
            _box(ax, 0.3, 0.4, 9.4, 2.1, "#dfe9f2", SUB_EDGE)
            ax.text(7.3, 1.95, "N 衬底", ha="center", fontsize=8)
            _box(ax, 0.8, 1.0, 4.0, 1.5, PWELL, "#b06a5e", lw=1.2)
            ax.text(2.8, 1.75, "P 阱", ha="center", fontsize=8)
            ax.text(2.8, 3.15, "NMOS", ha="center", fontsize=8.5, color="#2f5f4b")
            ax.text(7.3, 3.15, "PMOS", ha="center", fontsize=8.5, color="#7a3350")
        else:
            _box(ax, 0.3, 0.4, 9.4, 2.1, "#e9e2d8", SUB_EDGE)
            ax.text(2.6, 1.95, "P 衬底", ha="center", fontsize=8)
            _box(ax, 5.3, 1.0, 4.0, 1.5, NWELL, "#7aa6c2", lw=1.2)
            ax.text(7.3, 1.75, "N 阱", ha="center", fontsize=8)
            ax.text(2.6, 3.15, "NMOS", ha="center", fontsize=8.5, color="#2f5f4b")
            ax.text(7.3, 3.15, "PMOS", ha="center", fontsize=8.5, color="#7a3350")
    fig.suptitle("三种阱工艺：NMOS 和 PMOS 各自做在什么衬底上", fontsize=12)
    return save(fig, "4.1", "well-compare", output_dir)


def _moore_law(output_dir: Path | None) -> Path:
    """11.1 摩尔定律：典型处理器晶体管数（对数轴）与每两年翻倍参考线。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    data = [(1971, 2.3e3, "4004"), (1978, 2.9e4, "8086"), (1989, 1.18e6, "486"), (2000, 4.2e7, "Pentium 4"),
            (2006, 2.9e8, "Core 2"), (2012, 1.4e9, "Ivy Bridge"), (2020, 1.6e10, "M1"), (2022, 1.14e11, "M1 Ultra")]
    yrs = np.array([d[0] for d in data], dtype=float)
    cnt = np.array([d[1] for d in data])
    ax.semilogy(yrs, cnt, "o", color=PRIMARY, ms=6, label="典型处理器晶体管数")
    y_line = np.linspace(1971, 2024, 200)
    ax.semilogy(y_line, 2.3e3 * 2 ** ((y_line - 1971) / 2), "--", color=SECONDARY, lw=1.6, label="每 2 年翻倍")
    for yr, c, name in data:
        ax.annotate(name, (yr, c), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=7.5, color="#333333")
    ax.set_xlim(1968, 2027)
    ax.set_ylim(1e3, 5e11)
    ax.set_xlabel("年份")
    ax.set_ylabel("晶体管数量（对数轴）")
    ax.set_title("摩尔定律：晶体管数约每 18~24 个月翻一番", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, loc="upper left")
    return save(fig, "4.1", "moore-law", output_dir)


def _node_timeline(output_dir: Path | None) -> Path:
    """11.2 工艺节点演进：节点尺寸与栅结构的代际切换。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    years = [1985, 1995, 2001, 2004, 2006, 2008, 2011, 2014, 2018, 2020, 2022]
    nodes = [1000, 350, 130, 90, 65, 45, 28, 16, 7, 5, 3]
    ax.plot(years, nodes, "-o", color=PRIMARY, lw=1.8)
    ax.set_yscale("log")
    ax.set_ylim(2, 5000)
    ax.set_xlim(1982, 2025)
    ax.set_yticks([1000, 300, 100, 30, 10, 3], ["1000", "300", "100", "30", "10", "3"])
    ax.set_ylabel("工艺节点 (nm，对数轴)")
    ax.set_xlabel("量产年份")
    bands = [
        (1985, 2004, "Poly-Si 栅", "#e8f0f8"),
        (2004, 2011, "HKMG", "#fdf1dc"),
        (2011, 2020, "FinFET", "#e6f5ee"),
        (2020, 2024, "GAAFET", "#f7e6f0"),
    ]
    for x0, x1, name, c in bands:
        ax.axvspan(x0, x1, color=c, alpha=0.8, lw=0)
        ax.text((x0 + x1) / 2, 3200, name, ha="center", va="top", fontsize=8, color="#333333")
    for yr, nd in zip(years, nodes):
        ax.annotate(f"{nd} nm", (yr, nd), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=7.5, color="#333333")
    ax.set_title("工艺节点演进：数字越来越小，栅结构从平面走向三维", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "4.1", "node-timeline", output_dir)


def _dennard_scaling(output_dir: Path | None) -> Path:
    """11.3 Dennard 缩放：尺寸缩小为 1/k 时各参数怎么变（k=2 举例）。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    rows = [
        ("栅长 $L$", "$L \\to L/k$", "100 nm -> 50 nm", "变小", PRIMARY),
        ("栅氧厚度 $t_{ox}$", "$t_{ox} \\to t_{ox}/k$", "2.0 nm -> 1.0 nm", "变小", PRIMARY),
        ("掺杂浓度 $N_A$", "$N_A \\to k N_A$", "1e17 -> 2e17 cm$^{-3}$", "变大", ORANGE),
        ("电源电压 $V_{DD}$", "$V_{DD} \\to V_{DD}/k$", "1.2 V -> 0.6 V", "变小", PRIMARY),
        ("电流密度", "不变", "不变", "不变", GREEN),
        ("门延迟 $\\tau$", "$\\tau \\to \\tau/k$", "10 ps -> 5 ps", "变小", PRIMARY),
        ("功耗密度", "不变", "不变", "不变", GREEN),
    ]
    ax.text(0.4, 7.9, "参数", fontsize=10, color="#333333")
    ax.text(3.1, 7.9, "缩放规则", fontsize=10, color="#333333")
    ax.text(5.9, 7.9, "k=2 的例子", fontsize=10, color="#333333")
    ax.text(8.6, 7.9, "方向", fontsize=10, color="#333333")
    for i, (name, rule, ex, trend, c) in enumerate(rows):
        y = 7.2 - i * 0.9
        if i % 2 == 0:
            _box(ax, 0.25, y - 0.32, 9.5, 0.72, "#f5f5f5", "#f5f5f5", lw=0)
        ax.text(0.4, y, name, fontsize=9.5, va="center", color="#333333")
        ax.text(3.1, y, rule, fontsize=9.5, va="center", color="#333333")
        ax.text(5.9, y, ex, fontsize=9, va="center", color="#333333")
        ax.text(8.6, y, trend, fontsize=9.5, va="center", color=c)
    ax.text(5.0, 0.45, "结果：同样面积器件数变成 $k^2$=4 倍，速度翻倍，功耗密度不升", ha="center", fontsize=9, color=PRIMARY)
    ax.set_title("Dennard 缩放（k=2）：尺寸、电压、延迟一起减半，功耗密度不变", fontsize=10)
    return save(fig, "4.1", "dennard-scaling", output_dir)


def _process_flow(output_dir: Path | None) -> Path:
    """3. 半导体制造基本流程：核心循环每层重复一次。"""
    nodes = flow_nodes([
        ("wafer", "硅晶圆", "start"),
        ("ox", "1 氧化", "box"),
        ("litho", "2 光刻", "box"),
        ("etch", "3 刻蚀", "box"),
        ("dope", "4 掺杂", "box"),
        ("dep", "5 薄膜沉积", "box"),
        ("cmp", "6 CMP 平坦化", "box"),
        ("metal", "7 金属化（多层互连）", "box"),
        ("test", "8 测试", "end"),
    ])
    edges = [
        ("wafer", "ox"),
        ("ox", "litho"),
        ("litho", "etch"),
        ("etch", "dope"),
        ("dope", "dep"),
        ("dep", "cmp"),
        ("cmp", "metal"),
        ("metal", "test"),
        ("cmp", "ox", "重复 N 次（每层一张掩模）", {"constraint": "false", "color": SECONDARY, "style": "dashed"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": "0.28", "ranksep": "0.35"},
        clusters=[("core", ["ox", "litho", "etch", "dope", "dep", "cmp"], "核心循环：每做一层就重复一遍")],
    )
    return save_dot(src, "4.1", "process-flow-loop", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(10.2, 7.2))
    gs = GridSpec(2, 4, figure=fig, height_ratios=[1.0, 1.35], hspace=0.18, wspace=0.05)
    for i in range(4):
        ax = fig.add_subplot(gs[0, i])
        _litho_step(ax, i + 1)
    ax_cmos = fig.add_subplot(gs[1, :])
    _cmos(ax_cmos)
    fig.suptitle("从光刻到 CMOS 剖面：图形与掺杂逐层叠加", fontsize=13)

    return [
        save_svg(fig, "4.1", "cmos-litho-cross-section", output_dir),
        _process_flow(output_dir),
        _oxide_growth(output_dir),
        _oxide_kinetics(output_dir),
        _litho_resolution(output_dir),
        _litho_na_sweep(output_dir),
        _litho_wavelength(output_dir),
        _etch_profile_compare(output_dir),
        _dry_etch_rate(output_dir),
        _diffusion_profiles(output_dir),
        _implant_profile(output_dir),
        _cvd_regimes(output_dir),
        _pecvd_temperature(output_dir),
        _ald_cycle(output_dir),
        _cmp_planarization(output_dir),
        _cmos_14step(output_dir),
        _well_compare(output_dir),
        _moore_law(output_dir),
        _node_timeline(output_dir),
        _dennard_scaling(output_dir),
    ]
