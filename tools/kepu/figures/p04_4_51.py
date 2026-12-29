"""4.51 MEMS 封装与流程：晶圆级硅帽封装与气压-Q 关系。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.51"]

DOT = r"""
digraph wlp {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7];

  mems [label="MEMS 晶圆\n结构已释放", fillcolor="#FDE8D7", color="#D55E00"];
  cap  [label="帽晶圆\n刻出空腔", fillcolor="#F5E6F0", color="#CC79A7"];
  bond [label="对准键合\n±2 μm", fillcolor="#E8F5EE", color="#009E73"];
  seal [label="整片密封\n每颗 die 一个腔"];
  dice [label="划片"];
  pkg  [label="塑封 / QFN\n硅帽挡住塑封料", fillcolor="#F2F2F2", color="#777777"];

  mems -> bond [label="结构面朝上"];
  cap  -> bond [label="腔面朝下"];
  bond -> seal [label="300~450°C"];
  seal -> dice -> pkg;
}
"""

VACUUM = [
    ((100, 760), 55, "加速度计 / 压力传感器", "#EAF2F8", PRIMARY),
    ((1, 10), 320, "麦克风", "#FFF4E0", SECONDARY),
    ((0.01, 0.1), 3200, "陀螺仪", "#E8F5EE", ACCENT),
    ((0.0001, 0.001), 32000, "谐振器 / 滤波器", "#F5E6F0", "#CC79A7"),
]


def _wlp(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.51", "mems-wlp-flow", output_dir)


def _vacuum_q(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    for (p_lo, p_hi), q, label, fc, ec in VACUUM:
        ax.hlines(q, p_lo, p_hi, color=ec, linewidth=4.0, alpha=0.85)
        ax.text(p_hi * 1.15, q, label, va="center", fontsize=9, color=ec)
        ax.plot([p_hi, p_hi], [q / 3, q * 3], color=ec, linewidth=0.9, linestyle=":")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-4, 1e5)
    ax.set_ylim(10, 1e5)
    ax.set_xticks([1e-4, 1e-2, 1, 1e2, 1e4])
    ax.set_xticklabels(["0.0001", "0.01", "1", "100", "10000"])
    ax.set_yticks([10, 100, 1000, 10000, 100000])
    ax.set_xlabel("封装气压（Torr，对数刻度）")
    ax.set_ylabel("典型 Q 值（对数刻度）")
    ax.grid(True, which="major", linestyle="--", linewidth=0.6)
    ax.set_title("气压越低，Q 越高：按应用选封装等级", fontsize=12)
    ax.text(1.5e-4, 1.35e4, "示意：取表中小跨度数量级\n的中点，非精确曲线",
            fontsize=8.5, color="#666666")
    return save_svg(fig, "4.51", "mems-vacuum-q", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.51）：封装剖面、封装类型、等效电路、FEM 与版图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib import colormaps
from matplotlib.cm import ScalarMappable
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, circuit, panel_grid, save

CAP_FILL = "#E8DFF2"
CAP_EDGE = "#8E7CC3"

def _draw_mems_die(ax, x0=1.0, x1=9.0, y_base=0.6, y_sub=1.4, y_dev=2.4, mass_w=2.8):
    """画 MEMS 晶圆剖面：衬底、两侧锚点、悬空质量块、弹簧与梳齿。返回质量块中心横坐标。"""
    ax.add_patch(Rectangle((x0, y_base), x1 - x0, y_sub - y_base, facecolor="#DDDDDD",
                           edgecolor="#555555", lw=0.9))
    ax.add_patch(Rectangle((x0 + 0.4, y_sub), 0.7, y_dev - y_sub, facecolor="#BFC9D2",
                           edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((x1 - 1.1, y_sub), 0.7, y_dev - y_sub, facecolor="#BFC9D2",
                           edgecolor="#555555", lw=0.8))
    cx = (x0 + x1) / 2
    mx0, mx1 = cx - mass_w / 2, cx + mass_w / 2
    my0, my1 = y_sub + 0.22, y_dev
    ax.add_patch(Rectangle((mx0, my0), mass_w, my1 - my0, facecolor="#F5D6C3",
                           edgecolor=SECONDARY, lw=1.1))
    ys = my1 - 0.18
    for xa, xb in ((x0 + 1.1, mx0), (mx1, x1 - 1.1)):
        xs = np.linspace(xa, xb, 7)
        yy = np.array([ys + (0.06 if i % 2 else -0.06) for i in range(7)])
        yy[0], yy[-1] = ys, ys
        ax.plot(xs, yy, color=PRIMARY, lw=1.0)
    for dy in (0.04, 0.26):
        yy = my0 + dy
        ax.add_patch(Rectangle((mx0 - 0.36, yy), 0.36, 0.10, facecolor="#F5D6C3",
                               edgecolor=SECONDARY, lw=0.7))
        ax.add_patch(Rectangle((x0 + 1.1, yy + 0.13), 0.36, 0.10, facecolor="#BFC9D2",
                               edgecolor="#555555", lw=0.7))
        ax.add_patch(Rectangle((mx1, yy), 0.36, 0.10, facecolor="#F5D6C3",
                               edgecolor=SECONDARY, lw=0.7))
        ax.add_patch(Rectangle((x1 - 1.46, yy + 0.13), 0.36, 0.10, facecolor="#BFC9D2",
                               edgecolor="#555555", lw=0.7))
    return cx


def _env_pkg(output_dir: Path | None) -> Path:
    """1.1 特殊挑战：压力传感器通气、麦克风声孔、陀螺仪真空三种封装剖面。"""
    fig, axes = panel_grid(3, width=3.15, height=3.4)

    # (a) 压力传感器：塑封与硅帽都开通气孔，膜片直接感受大气压
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((0.6, 0.5), 8.8, 0.7, facecolor="#C9C9C9", edgecolor="#666666", lw=0.9))
    ax.text(5.0, 0.85, "基板", ha="center", va="center", fontsize=8.0, color="#333333")
    ax.add_patch(Rectangle((1.5, 1.2), 1.8, 1.3, facecolor="#DDDDDD", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((6.7, 1.2), 1.8, 1.3, facecolor="#DDDDDD", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((3.3, 1.2), 3.4, 1.3, facecolor="white", edgecolor="#999999", lw=0.6, ls="--"))
    ax.add_patch(Rectangle((2.3, 2.5), 5.4, 0.16, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.2))
    ax.add_patch(Rectangle((1.3, 2.66), 0.4, 1.7, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((8.3, 2.66), 0.4, 1.7, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.3, 4.36), 2.9, 0.35, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((5.8, 4.36), 2.9, 0.35, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((0.6, 1.2), 0.7, 3.85, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((8.7, 1.2), 0.7, 3.85, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((0.6, 4.71), 3.6, 0.32, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((5.8, 4.71), 3.6, 0.32, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    for xa in (4.45, 4.95, 5.45):
        arrow(ax, (xa, 6.5), (xa, 5.2), color=ORANGE, lw=1.3)
    ax.text(5.0, 6.75, "大气压", ha="center", fontsize=8.6, color=ORANGE)
    ax.text(6.5, 5.35, "通气孔", fontsize=8.0, color=ORANGE)
    ax.text(2.55, 4.535, "硅帽", ha="center", va="center", fontsize=7.6, color="#5B4A8A")
    ax.text(2.4, 4.87, "塑封料", ha="center", va="center", fontsize=7.6, color="#444444")
    ax.annotate("可动膜片", xy=(5.0, 2.52), xytext=(4.3, 1.85), fontsize=7.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.text(5.0, 1.38, "背腔（通大气）", ha="center", fontsize=7.4, color="#555555")
    ax.set_title("(a) 压力传感器：留通气孔", fontsize=9.6)

    # (b) 麦克风：塑封与硅帽留声孔，声波推动薄膜
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((0.6, 0.5), 8.8, 0.7, facecolor="#C9C9C9", edgecolor="#666666", lw=0.9))
    ax.text(5.0, 0.85, "基板", ha="center", va="center", fontsize=8.0, color="#333333")
    ax.add_patch(Rectangle((1.5, 1.2), 1.8, 1.2, facecolor="#DDDDDD", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((6.7, 1.2), 1.8, 1.2, facecolor="#DDDDDD", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((3.3, 1.2), 3.4, 1.2, facecolor="white", edgecolor="#999999", lw=0.6, ls="--"))
    ax.add_patch(Rectangle((2.3, 2.4), 5.4, 0.16, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.2))
    ax.add_patch(Rectangle((2.3, 3.05), 5.4, 0.14, facecolor="#B8C4CE", edgecolor="#555555", lw=0.8))
    for xh in (3.0, 3.8, 4.6, 5.4, 6.2):
        ax.add_patch(Rectangle((xh, 3.05), 0.18, 0.14, facecolor="white", edgecolor="none"))
    ax.add_patch(Rectangle((1.3, 2.56), 0.4, 1.75, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((8.3, 2.56), 0.4, 1.75, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.3, 4.31), 3.0, 0.35, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((5.7, 4.31), 3.0, 0.35, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((0.6, 1.2), 0.7, 3.78, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((8.7, 1.2), 0.7, 3.78, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((0.6, 4.66), 3.7, 0.32, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((5.7, 4.66), 3.7, 0.32, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    for xa in (4.45, 4.95, 5.45):
        arrow(ax, (xa, 6.5), (xa, 5.15), color=ORANGE, lw=1.3)
    ax.text(5.0, 6.75, "声波", ha="center", fontsize=8.6, color=ORANGE)
    ax.text(6.35, 5.3, "声孔", fontsize=8.0, color=ORANGE)
    ax.text(2.55, 4.485, "硅帽", ha="center", va="center", fontsize=7.6, color="#5B4A8A")
    ax.text(2.4, 4.82, "塑封料", ha="center", va="center", fontsize=7.6, color="#444444")
    ax.text(5.0, 2.78, "薄膜", ha="center", fontsize=7.8, color=PRIMARY)
    ax.text(5.0, 3.55, "背极板（带声学孔）", ha="center", fontsize=7.6, color="#333333")
    ax.text(5.0, 1.38, "背腔（声学通道）", ha="center", fontsize=7.4, color="#555555")
    ax.set_title("(b) 麦克风：留声孔", fontsize=9.6)

    # (c) 陀螺仪/谐振器：全密封并抽真空，腔内放吸气剂
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((0.6, 0.5), 8.8, 0.7, facecolor="#C9C9C9", edgecolor="#666666", lw=0.9))
    ax.text(5.0, 0.85, "基板", ha="center", va="center", fontsize=8.0, color="#333333")
    _draw_mems_die(ax, x0=1.5, x1=8.5, y_base=1.2, y_sub=2.0, y_dev=2.9, mass_w=2.6)
    ax.add_patch(Rectangle((1.9, 2.9), 0.7, 0.2, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((7.4, 2.9), 0.7, 0.2, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((1.9, 3.1), 0.7, 1.4, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((7.4, 3.1), 0.7, 1.4, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.4, 4.5), 7.2, 0.35, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((4.2, 4.2), 1.6, 0.3, facecolor="#9B7FBF", edgecolor="#5B4A8A", lw=0.8))
    ax.add_patch(Rectangle((0.6, 1.2), 0.8, 3.98, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((8.6, 1.2), 0.8, 3.98, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((0.6, 4.85), 8.8, 0.33, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.text(2.4, 5.015, "塑封料", ha="center", va="center", fontsize=7.6, color="#444444")
    ax.text(2.75, 4.675, "硅帽", ha="center", va="center", fontsize=7.6, color="#5B4A8A")
    ax.text(4.2, 3.95, "真空腔 0.01 Torr", ha="center", fontsize=8.0, color=ACCENT)
    ax.text(6.7, 3.95, "吸气剂", ha="center", fontsize=7.6, color="#5B4A8A")
    ax.annotate("可动结构", xy=(4.0, 2.78), xytext=(3.25, 3.25), fontsize=7.8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.set_title("(c) 陀螺仪/谐振器：全密封抽真空", fontsize=9.6)
    return save(fig, "4.51", "mems-env-pkg", output_dir)


def _cap_wafer(output_dir: Path | None) -> Path:
    """1.3 硅帽封装剖面：MEMS 晶圆 + 帽晶圆腔体 + 键合环 + 吸气剂。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.6)
    ax.set_xlim(-0.8, 11.8)
    ax.set_ylim(0.2, 7.2)
    ax.axis("off")
    _draw_mems_die(ax, x0=1.2, x1=10.8, y_base=0.8, y_sub=2.0, y_dev=3.0, mass_w=3.4)
    ax.add_patch(Rectangle((1.6, 3.0), 0.7, 0.28, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((9.7, 3.0), 0.7, 0.28, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((1.6, 3.28), 0.7, 2.0, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=1.0))
    ax.add_patch(Rectangle((9.7, 3.28), 0.7, 2.0, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=1.0))
    ax.add_patch(Rectangle((1.1, 5.28), 9.8, 0.55, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=1.0))
    ax.add_patch(Rectangle((6.4, 4.93), 1.6, 0.35, facecolor="#9B7FBF", edgecolor="#5B4A8A", lw=0.9))
    ax.annotate("", xy=(3.0, 5.28), xytext=(3.0, 3.28),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(3.15, 3.82, "腔深 ~50 $\\mu$m", fontsize=8.6, color=SECONDARY)
    ax.text(5.6, 4.15, "密封腔：0.01 Torr（共晶键合）", ha="center", fontsize=9.2, color="#222222")
    ax.text(7.2, 4.68, "吸气剂", ha="center", fontsize=8.4, color="#5B4A8A")
    ax.text(5.6, 5.55, "帽晶圆（Cap Wafer，刻腔）", ha="center", va="center", fontsize=9.6, color="#5B4A8A")
    ax.text(3.2, 1.4, "MEMS 晶圆（衬底）", ha="center", va="center", fontsize=9.2, color="#333333")
    ax.annotate("可动结构：质量块 + 梳齿", xy=(7.2, 2.4), xytext=(8.0, 1.4), fontsize=8.8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("键合环\n对准 $\\pm$2 $\\mu$m", xy=(1.6, 3.14), xytext=(-0.65, 2.55), fontsize=8.4,
                color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.text(5.6, 0.45, "每颗 die 一个腔：腔压决定 Q 值，腔深给可动结构留运动空间",
            ha="center", fontsize=8.6, color="#444444")
    ax.set_title("硅帽封装剖面：帽片刻腔扣住可动结构，键合环把腔封死", fontsize=11)
    return save(fig, "4.51", "mems-cap-wafer", output_dir)


def _gyro_walk(output_dir: Path | None) -> Path:
    """走一遍：陀螺仪硅帽真空封装四步剖面（50 um 腔深、±2 um 对准、0.01 Torr）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.2)

    # 1) 做结构：干法释放
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    _draw_mems_die(ax, x0=1.2, x1=8.8, y_base=0.7, y_sub=1.8, y_dev=2.8, mass_w=2.8)
    ax.text(5.0, 1.25, "MEMS 晶圆", ha="center", va="center", fontsize=8.6, color="#333333")
    ax.annotate("质量块 + 梳齿", xy=(6.3, 2.75), xytext=(6.3, 3.75), fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.text(5.0, 5.75, "干法释放：避免粘连", ha="center", fontsize=8.8, color=ACCENT)
    ax.set_title("1) 做结构：梳齿与质量块干法释放", fontsize=9.8)

    # 2) 刻帽腔：留键合环
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((1.2, 1.7), 0.8, 3.3, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((8.0, 1.7), 0.8, 3.3, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.2, 4.1), 7.6, 0.9, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.2, 1.7), 0.8, 0.18, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((8.0, 1.7), 0.8, 0.18, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.annotate("", xy=(3.0, 4.1), xytext=(3.0, 1.7),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(3.15, 2.95, "腔深 ~50 $\\mu$m", fontsize=8.4, color=SECONDARY)
    ax.text(6.1, 2.9, "空腔", ha="center", fontsize=9.0, color="#555555")
    ax.text(5.0, 4.55, "帽晶圆", ha="center", va="center", fontsize=8.6, color="#5B4A8A")
    ax.annotate("键合环", xy=(1.55, 1.74), xytext=(0.55, 0.95), fontsize=8.2, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.8))
    ax.set_title("2) 刻帽腔：约 50 $\\mu$m 深，留键合环", fontsize=9.8)

    # 3) 对准键合
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    _draw_mems_die(ax, x0=1.2, x1=8.8, y_base=0.4, y_sub=1.4, y_dev=2.4, mass_w=2.8)
    ax.add_patch(Rectangle((1.6, 2.4), 0.7, 0.22, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((7.7, 2.4), 0.7, 0.22, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((1.6, 2.62), 0.7, 1.9, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((7.7, 2.62), 0.7, 1.9, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.2, 4.52), 7.6, 0.55, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    arrow(ax, (0.3, 3.2), (1.45, 3.2), color=ORANGE, lw=1.4)
    arrow(ax, (9.7, 3.2), (8.55, 3.2), color=ORANGE, lw=1.4)
    ax.text(5.0, 5.75, "300~400$^\\circ$C + 加压", ha="center", fontsize=8.8, color=ORANGE)
    ax.text(5.0, 3.55, "0.01 Torr", ha="center", fontsize=9.2, color=ACCENT)
    ax.annotate("对准 $\\pm$2 $\\mu$m", xy=(1.95, 2.5), xytext=(2.5, 0.95), fontsize=8.2, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax.set_title("3) 对准键合：共晶键合环封住腔体", fontsize=9.8)

    # 4) 划片塑封
    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((0.6, 0.4), 8.8, 0.55, facecolor="#C9C9C9", edgecolor="#666666", lw=0.8))
    ax.text(5.0, 0.675, "基板", ha="center", va="center", fontsize=7.4, color="#333333")
    _draw_mems_die(ax, x0=1.4, x1=8.6, y_base=0.95, y_sub=1.75, y_dev=2.6, mass_w=2.6)
    ax.add_patch(Rectangle((1.8, 2.6), 0.7, 0.2, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((7.5, 2.6), 0.7, 0.2, facecolor=GREEN, edgecolor="none", alpha=0.8))
    ax.add_patch(Rectangle((1.8, 2.8), 0.7, 1.5, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((7.5, 2.8), 0.7, 1.5, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((1.4, 4.3), 7.2, 0.45, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.add_patch(Rectangle((0.6, 0.95), 0.8, 3.8, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((8.6, 0.95), 0.8, 3.8, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((0.6, 4.75), 8.8, 0.35, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.text(2.5, 4.925, "塑封料", ha="center", va="center", fontsize=8.0, color="#444444")
    ax.text(5.0, 4.525, "硅帽", ha="center", va="center", fontsize=8.0, color="#5B4A8A")
    ax.text(5.0, 3.65, "结构被罩住", ha="center", fontsize=8.6, color=ACCENT)
    ax.text(5.0, 5.85, "检查点：空洞漏气 / 对准碰梳齿 / 应力漂移", ha="center", fontsize=8.0, color=SECONDARY)
    ax.set_title("4) 划片塑封：硅帽挡住塑封料", fontsize=9.8)
    return save(fig, "4.51", "mems-gyro-pack", output_dir)


def _mini_die(ax, x=3.0, y=1.8, w=4.0, h=0.8, cap_h=0.4):
    """封装类型图里的小芯片：蓝色 MEMS 芯片 + 紫色硅帽。"""
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=0.9))
    ax.add_patch(Rectangle((x + 0.2, y + h), w - 0.4, cap_h, facecolor=CAP_FILL,
                           edgecolor=CAP_EDGE, lw=0.9))


def _pkg_types(output_dir: Path | None) -> Path:
    """1.5 MEMS 封装类型：陶瓷、塑封 QFN/LGA、WLCSP、SiP、引线框架五种剖面。"""
    fig, axes = panel_grid(6, ncols=3, width=3.15, height=2.9)

    # 1 预成型陶瓷封装
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((1.0, 0.7), 8.0, 1.0, facecolor="#E8D9C0", edgecolor="#8B7355", lw=0.9))
    ax.add_patch(Rectangle((1.0, 1.7), 1.0, 1.5, facecolor="#E8D9C0", edgecolor="#8B7355", lw=0.9))
    ax.add_patch(Rectangle((8.0, 1.7), 1.0, 1.5, facecolor="#E8D9C0", edgecolor="#8B7355", lw=0.9))
    _mini_die(ax, 3.0, 1.7, 4.0, 0.8, 0.4)
    ax.plot([3.2, 2.1], [2.9, 2.4], color=ORANGE, lw=1.0)
    ax.plot([6.8, 7.9], [2.9, 2.4], color=ORANGE, lw=1.0)
    ax.add_patch(Rectangle((0.8, 3.5), 8.4, 0.35, facecolor="#B8C4CE", edgecolor="#555555", lw=0.9))
    ax.text(5.0, 3.675, "金属盖（密封）", ha="center", va="center", fontsize=7.4, color="#222222")
    ax.text(5.0, 1.2, "陶瓷基板", ha="center", va="center", fontsize=7.6, color="#333333")
    ax.text(5.0, 2.15, "MEMS + 硅帽", ha="center", va="center", fontsize=7.2, color="#222222")
    ax.set_title("预成型陶瓷封装\n高可靠：汽车、航天", fontsize=9.4)

    # 2 塑封 QFN/LGA
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    for xp in (1.5, 3.1, 6.0, 7.6):
        ax.add_patch(Rectangle((xp, 0.55), 0.9, 0.35, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    ax.add_patch(Rectangle((1.0, 0.9), 8.0, 0.45, facecolor="#C9C9C9", edgecolor="#666666", lw=0.8))
    ax.add_patch(Rectangle((1.0, 1.35), 8.0, 1.8, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    _mini_die(ax, 3.0, 1.5, 4.0, 0.8, 0.4)
    ax.text(2.0, 2.85, "塑封料", ha="center", fontsize=7.4, color="#444444")
    ax.text(5.0, 2.92, "硅帽", ha="center", fontsize=7.2, color="#5B4A8A")
    ax.text(5.0, 2.1, "MEMS", ha="center", va="center", fontsize=7.2, color="#222222")
    ax.set_title("塑封 QFN / LGA\n消费级传感器", fontsize=9.4)

    # 3 WLCSP
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    for xb in (2.9, 4.2, 5.8, 7.1):
        ax.add_patch(plt_circle((xb, 1.15), 0.32, facecolor="#B8B8B8", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((2.2, 1.6), 5.6, 0.4, facecolor="#FBE3C8", edgecolor=ORANGE, lw=0.8))
    ax.add_patch(Rectangle((2.2, 2.0), 5.6, 1.1, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=0.9))
    ax.add_patch(Rectangle((2.4, 3.1), 5.2, 0.45, facecolor=CAP_FILL, edgecolor=CAP_EDGE, lw=0.9))
    ax.text(5.0, 3.32, "硅帽", ha="center", va="center", fontsize=7.2, color="#5B4A8A")
    ax.text(5.0, 2.55, "芯片", ha="center", va="center", fontsize=7.4, color="#222222")
    ax.text(5.0, 1.8, "RDL（重布线）", ha="center", va="center", fontsize=7.2, color="#B35A00")
    ax.text(5.0, 0.55, "焊球", ha="center", fontsize=7.4, color="#333333")
    ax.set_title("WLCSP\n超小型传感器", fontsize=9.4)

    # 4 SiP
    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    for xb in (1.8, 3.5, 5.5, 8.0):
        ax.add_patch(plt_circle((xb, 0.55), 0.3, facecolor="#B8B8B8", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((0.8, 0.9), 8.4, 0.5, facecolor="#C8D6C0", edgecolor="#6B8E5A", lw=0.8))
    ax.add_patch(Rectangle((0.8, 1.4), 8.4, 1.7, facecolor="#E6E6E6", edgecolor="#888888", lw=0.8))
    _mini_die(ax, 1.5, 1.5, 2.4, 0.7, 0.35)
    ax.add_patch(Rectangle((4.6, 1.5), 2.4, 0.9, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=0.9))
    ax.add_patch(Rectangle((7.3, 1.5), 0.9, 0.4, facecolor="#F5D6C3", edgecolor=SECONDARY, lw=0.8))
    ax.add_patch(Rectangle((7.3, 2.1), 0.9, 0.4, facecolor="#F5D6C3", edgecolor=SECONDARY, lw=0.8))
    ax.text(2.7, 2.75, "MEMS + 硅帽", ha="center", fontsize=7.0, color="#222222")
    ax.text(5.8, 1.95, "CMOS", ha="center", va="center", fontsize=7.2, color="#222222")
    ax.text(7.75, 2.75, "无源器件", ha="center", fontsize=7.0, color="#222222")
    ax.text(5.0, 1.15, "基板", ha="center", va="center", fontsize=7.4, color="#333333")
    ax.set_title("SiP\nIMU、麦克风", fontsize=9.4)

    # 5 引线框架封装
    ax = axes[4]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((0.8, 0.8), 8.4, 2.6, facecolor="#D9D9D9", edgecolor="#777777", lw=0.8))
    ax.add_patch(Rectangle((1.0, 0.9), 1.6, 0.3, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    ax.add_patch(Rectangle((7.4, 0.9), 1.6, 0.3, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    ax.add_patch(Rectangle((1.4, 0.45), 0.3, 0.45, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    ax.add_patch(Rectangle((8.3, 0.45), 0.3, 0.45, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    ax.add_patch(Rectangle((3.6, 1.2), 2.8, 0.25, facecolor="#B8B8B8", edgecolor="#666666", lw=0.7))
    _mini_die(ax, 3.6, 1.45, 2.8, 0.7, 0.4)
    ax.plot([3.8, 2.4], [2.55, 1.35], color=ORANGE, lw=1.0)
    ax.plot([6.2, 7.6], [2.55, 1.35], color=ORANGE, lw=1.0)
    ax.text(2.3, 2.2, "键合线", fontsize=7.0, color=ORANGE)
    ax.text(5.0, 2.3, "硅帽", ha="center", va="center", fontsize=7.0, color="#5B4A8A")
    ax.text(5.0, 0.62, "引线框架", ha="center", fontsize=7.4, color="#333333")
    ax.set_title("引线框架封装\n低成本压力传感器", fontsize=9.4)

    # 6 选型速查
    ax = axes[5]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(5.0, 5.9, "怎么选：按应用与成本权衡", ha="center", fontsize=9.4, color="#222222")
    picks = [
        ("高可靠（汽车、航天）", "预成型陶瓷"),
        ("消费级传感器", "塑封 QFN / LGA"),
        ("超小型", "WLCSP"),
        ("集成（IMU、麦克风）", "SiP"),
        ("低成本", "引线框架"),
    ]
    for k, (left, right) in enumerate(picks):
        y = 4.9 - k * 0.95
        ax.text(0.6, y, left, ha="left", fontsize=8.2, color=SECONDARY)
        ax.text(5.2, y, "$\\to$", ha="center", fontsize=9.0, color="#555555")
        ax.text(9.4, y, right, ha="right", fontsize=8.2, color=PRIMARY)
    ax.text(5.0, 0.4, "共同点：先保护可动结构，再决定留孔还是抽真空", ha="center", fontsize=7.8, color="#444444")
    ax.set_title("选型速查", fontsize=9.4)
    return save(fig, "4.51", "mems-pkg-types", output_dir)


def plt_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _mech_elec(output_dir: Path | None) -> Path:
    """2.1 系统级设计：质量-弹簧-阻尼与串联 RLC 的一一对应。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.15, height=3.5, width_ratios=[1.05, 0.9, 1.15])

    # (a) 机械模型
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.add_patch(Rectangle((1.6, 8.8), 6.8, 0.45, facecolor="#CCCCCC", edgecolor="#666666", lw=0.9))
    ax1.text(5.0, 9.02, "固定端", ha="center", va="center", fontsize=8.4, color="#333333")
    ys = np.linspace(8.75, 6.75, 11)
    xs = np.array([5.0 + (0.28 if i % 2 else -0.28) for i in range(11)])
    xs[0], xs[-1] = 5.0, 5.0
    ax1.plot(xs, ys, color=PRIMARY, lw=1.3)
    ax1.text(5.45, 7.75, "$k$", fontsize=11, color=PRIMARY)
    ax1.add_patch(Rectangle((3.7, 4.9), 2.6, 1.85, facecolor="#F5D6C3", edgecolor=SECONDARY, lw=1.2))
    ax1.text(5.0, 5.82, "$m$", ha="center", va="center", fontsize=12)
    ax1.plot([6.3, 7.5], [5.85, 5.85], color=GREEN, lw=1.3)
    ax1.plot([7.5, 7.5], [5.3, 6.4], color=GREEN, lw=1.5)
    ax1.add_patch(Rectangle((7.65, 5.15), 0.95, 1.4, facecolor="white", edgecolor=GREEN, lw=1.2))
    ax1.plot([8.6, 8.6], [4.8, 8.8], color="#666666", lw=1.6)
    ax1.text(7.95, 6.85, "$c$", fontsize=11, color=GREEN)
    arrow(ax1, (3.7, 6.3), (1.9, 6.3), color=ORANGE, lw=1.8)
    ax1.text(2.7, 6.62, "$F$", fontsize=11, color=ORANGE)
    arrow(ax1, (5.0, 4.35), (6.5, 4.35), color=SECONDARY, lw=1.6)
    ax1.text(5.75, 3.92, "$v$", fontsize=11, color=SECONDARY)
    ax1.text(5.0, 2.95, "位移 $x$，机械阻抗 $Z_m=F/v$", ha="center", fontsize=8.2, color="#333333")
    ax1.set_title("(a) 机械：质量-弹簧-阻尼", fontsize=9.8)

    # (b) 一一对应
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(2.5, 9.45, "机械量", ha="center", fontsize=9.2, color=SECONDARY)
    ax2.text(7.5, 9.45, "电学等效", ha="center", fontsize=9.2, color=PRIMARY)
    rows = [("力 $F$", "电压 $V$"), ("速度 $v$", "电流 $I$"), ("位移 $x$", "电荷 $Q$"),
            ("质量 $m$", "电感 $L$"), ("刚度 $1/k$", "电容 $C$"), ("阻尼 $c$", "电阻 $R$")]
    for i, (mech, elec) in enumerate(rows):
        y = 8.25 - i * 1.25
        ax2.text(2.5, y, mech, ha="center", va="center", fontsize=9.4, color=SECONDARY)
        ax2.text(7.5, y, elec, ha="center", va="center", fontsize=9.4, color=PRIMARY)
        ax2.annotate("", xy=(5.95, y), xytext=(4.05, y),
                     arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.0))
    ax2.text(5.0, 0.55, "机械阻抗 $F/v$ $\\leftrightarrow$ 电阻抗 $V/I$", ha="center", fontsize=8.2, color="#333333")
    ax2.set_title("(b) 一一对应", fontsize=9.8)

    # (c) 串联 RLC 等效电路
    def rlc(d):
        d += elm.SourceV().up().label("$V$", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Resistor().right().label("$R$", loc="top")
        d += elm.Inductor().right().label("$L$", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Line().down().length(0.4)
        d += elm.Capacitor().down().label("$C$", loc="bottom")
        d += elm.Line().down().length(0.4)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax3, rlc)
    ax3.set_title("(c) 电学：串联 RLC 等效", fontsize=9.8)
    ax3.text(0.5, -0.16, "同一速度 $v$ = 同一电流 $I$（串联电流处处相等）",
             transform=ax3.transAxes, ha="center", fontsize=8.0, color="#333333")
    ax3.text(0.5, -0.30, "SPICE：与 CMOS 读出电路同网表协同仿真",
             transform=ax3.transAxes, ha="center", fontsize=8.0, color=ACCENT)
    return save(fig, "4.51", "mems-mech-elec", output_dir)


def _fem_modal(output_dir: Path | None) -> Path:
    """2.2 器件级仿真：悬臂梁网格划分与一阶模态应力云图。"""
    fig, (ax, ax2) = panel_grid(2, width=4.5, height=3.6, width_ratios=[1.0, 1.15])

    # (a) 网格划分
    ax.set_xlim(-0.35, 1.35)
    ax.set_ylim(-0.55, 0.65)
    ax.axis("off")
    ax.add_patch(Rectangle((-0.22, -0.12), 0.22, 0.42, facecolor="#C9C9C9",
                           edgecolor="#555555", lw=0.9, hatch="///"))
    ax.add_patch(Rectangle((0.0, 0.0), 1.0, 0.16, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    nx, ny = 12, 3
    for i in range(1, nx):
        ax.plot([i / nx, i / nx], [0.0, 0.16], color=PRIMARY, lw=0.5)
    for j in range(1, ny):
        ax.plot([0.0, 1.0], [j * 0.16 / ny] * 2, color=PRIMARY, lw=0.5)
    for i in range(nx):
        for j in range(ny):
            x0c, y0c = i / nx, j * 0.16 / ny
            if (i + j) % 2 == 0:
                ax.plot([x0c, x0c + 1 / nx], [y0c, y0c + 0.16 / ny], color=PRIMARY, lw=0.4)
            else:
                ax.plot([x0c, x0c + 1 / nx], [y0c + 0.16 / ny, y0c], color=PRIMARY, lw=0.4)
    ax.annotate("", xy=(0.0, -0.16), xytext=(1.0, -0.16),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=0.9))
    ax.text(0.5, -0.30, "梁长 $L$", ha="center", fontsize=8.4, color="#555555")
    ax.annotate("", xy=(1.12, 0.0), xytext=(1.12, 0.16),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=0.9))
    ax.text(1.16, 0.08, "厚度 $h$", fontsize=8.0, color="#555555", va="center")
    ax.text(-0.11, 0.42, "固定端（锚点）", ha="center", fontsize=8.2, color="#333333")
    ax.text(0.5, -0.46, "锚点与尖角处加密；梳齿、膜片同理", ha="center", fontsize=8.0, color="#444444")
    ax.set_title("(a) 网格划分：把梁离散成小单元", fontsize=9.8)

    # (b) 一阶模态与应力云图（欧拉-伯努利悬臂梁一阶振型，beta*L = 1.875）
    beta_l = 1.875104
    sigma = 0.734096
    xi = np.linspace(0.0, 1.0, 160)
    phi = (np.cosh(beta_l * xi) - np.cos(beta_l * xi)
           - sigma * (np.sinh(beta_l * xi) - np.sin(beta_l * xi)))
    phi = phi / phi.max()
    kappa = (beta_l ** 2) * (np.cosh(beta_l * xi) + np.cos(beta_l * xi)
                             - sigma * (np.sinh(beta_l * xi) + np.sin(beta_l * xi)))
    kappa = np.abs(kappa) / np.max(np.abs(kappa))
    ax2.plot(xi, np.zeros_like(xi), ls="--", color=GREY, lw=1.0)
    pts = np.array([xi, 0.42 * phi]).T.reshape(-1, 1, 2)
    segs = np.concatenate([pts[:-1], pts[1:]], axis=1)
    cmap = colormaps["YlOrRd"]
    lc = LineCollection(segs, cmap=cmap, norm=Normalize(0, 1), linewidth=11, capstyle="round")
    lc.set_array(kappa[:-1])
    ax2.add_collection(lc)
    ax2.set_xlim(-0.02, 1.08)
    ax2.set_ylim(-0.14, 0.78)
    ax2.set_xlabel("沿梁长度 $x/L$", fontsize=9)
    ax2.set_ylabel("挠度（放大显示）", fontsize=9)
    ax2.set_xticks([0, 0.5, 1.0])
    ax2.set_yticks([])
    ax2.axvline(0.0, color="#555555", lw=2.0)
    ax2.annotate("固定端：弯矩、应力最大", xy=(0.03, 0.06), xytext=(0.15, 0.60),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("自由端：位移最大", xy=(0.98, 0.40), xytext=(0.52, 0.68),
                 fontsize=8.2, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.03, 0.50, "虚线 = 未变形", fontsize=8.0, color="#555555")
    sm = ScalarMappable(norm=Normalize(0, 1), cmap=cmap)
    cb = fig.colorbar(sm, ax=ax2, fraction=0.045, pad=0.02)
    cb.set_label("相对应力 $|y''|$", fontsize=8.2)
    cb.ax.tick_params(labelsize=7.5)
    ax2.set_title("(b) 一阶模态：变形形状 + 应力云图", fontsize=9.8)
    return save(fig, "4.51", "mems-fem-modal", output_dir)


def _layout(output_dir: Path | None) -> Path:
    """2.4 版图设计：MEMS 版图要点（锚点、释放孔、凸角补偿、对称）与 IC 版图对比。"""
    fig, (ax, ax2) = panel_grid(2, width=4.4, height=4.6)

    # (a) MEMS 版图
    ax.set_xlim(-0.4, 10.4)
    ax.set_ylim(-2.7, 10.5)
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9.0, 9.0, facecolor="#FAFAFA", edgecolor="#666666", lw=1.0))
    ax.add_patch(Rectangle((1.2, 1.2), 7.6, 7.6, facecolor="#F3EEF9", edgecolor=CAP_EDGE, lw=1.0, ls="--"))
    for x0c, y0c in ((0.95, 0.95), (8.55, 0.95), (0.95, 8.55), (8.55, 8.55)):
        ax.add_patch(Rectangle((x0c, y0c), 0.5, 0.5, facecolor="#D9C9EC", edgecolor=CAP_EDGE, lw=0.8))
    ax.add_patch(Rectangle((3.2, 3.0), 3.6, 4.0, facecolor="#F5D6C3", edgecolor=SECONDARY, lw=1.2))
    for i in range(4):
        for j in range(4):
            ax.add_patch(Rectangle((3.55 + i * 0.75, 3.35 + j * 0.85), 0.22, 0.22,
                                   facecolor="white", edgecolor="#B35A00", lw=0.6))
    for y0b in (4.45, 5.33):
        ax.add_patch(Rectangle((1.6, y0b), 1.6, 0.22, facecolor="#BFC9D2", edgecolor="#555555", lw=0.8))
        ax.add_patch(Rectangle((6.8, y0b), 1.6, 0.22, facecolor="#BFC9D2", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((1.35, 4.2), 0.45, 1.6, facecolor="#7F8C99", edgecolor="#333333", lw=0.9))
    ax.add_patch(Rectangle((8.2, 4.2), 0.45, 1.6, facecolor="#7F8C99", edgecolor="#333333", lw=0.9))
    ax.plot([5.0, 5.0], [0.8, 9.2], ls="--", color=ORANGE, lw=1.2)
    marks = [(1.58, 6.35, "1"), (4.785, 4.735, "2"), (1.68, 0.75, "3"), (5.0, 8.9, "4")]
    for mx, my, num in marks:
        ax.plot([mx], [my], "o", ms=11, mfc="white", mec=PRIMARY, mew=1.3)
        ax.text(mx, my, num, ha="center", va="center", fontsize=7.8, color=PRIMARY)
    legend = [
        "1 锚点：固定梁，决定刚度与应力",
        "2 释放孔：腐蚀液进入，加速释放",
        "3 凸角补偿：防各向异性腐蚀削角",
        "4 对称轴：左右对称，抑制热/应力漂移",
    ]
    for k, txt in enumerate(legend):
        ax.text(0.2, -0.35 - k * 0.55, txt, ha="left", fontsize=8.2, color="#333333")
    ax.set_title("(a) MEMS 版图：多了锚点、释放孔、凸角补偿、对称轴", fontsize=9.6)

    # (b) IC 版图
    ax2.set_xlim(-0.4, 10.4)
    ax2.set_ylim(-2.7, 10.5)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.5, 0.5), 9.0, 9.0, facecolor="#FAFAFA", edgecolor="#666666", lw=1.0))
    for r in range(4):
        y0r = 1.2 + r * 2.0
        ax2.add_patch(Rectangle((1.0, y0r), 8.0, 1.1, facecolor="#EAF2F8", edgecolor="#8FB8D8", lw=0.8))
        for xg in np.arange(1.4, 8.8, 0.8):
            ax2.plot([xg, xg], [y0r + 0.15, y0r + 0.95], color=SECONDARY, lw=0.8)
    for y0m in (2.6, 4.6, 6.6, 8.6):
        ax2.plot([1.0, 9.0], [y0m, y0m], color=PRIMARY, lw=1.4)
    ax2.plot([2.6, 2.6], [1.1, 8.9], color=PRIMARY, lw=1.0)
    ax2.plot([6.2, 6.2], [1.1, 8.9], color=PRIMARY, lw=1.0)
    ax2.text(5.0, 9.2, "标准单元行（浅蓝）+ 金属布线（深蓝）", ha="center", fontsize=8.0, color="#333333")
    legend2 = [
        "统一 DRC：最小线宽、间距、包围一次定死",
        "关键尺寸：晶体管尺寸、金属间距",
        "没有锚点、释放孔、凸角补偿这些力学结构",
    ]
    for k, txt in enumerate(legend2):
        ax2.text(0.2, -0.35 - k * 0.55, txt, ha="left", fontsize=8.2, color="#333333")
    ax2.set_title("(b) IC 版图：统一 DRC，只管电学尺寸与布线", fontsize=9.6)
    return save(fig, "4.51", "mems-layout", output_dir)


def _fab_flow(output_dir: Path | None) -> Path:
    """2.5 掩模制造与流片：设计到测试的两行蛇形流程（替代正文 ASCII 流程块）。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=10.6, height=3.8)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0.9, 5.35)
    ax.axis("off")

    w, h = 1.68, 1.0
    xcol = [0.25 + i * 1.95 for i in range(6)]
    y1, y2 = 4.05, 1.35

    def box(x0, y0, main, sub, face, edge):
        ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    facecolor=face, edgecolor=edge, lw=1.2))
        ax.text(x0 + w / 2, y0 + h * 0.66, main, ha="center", va="center", fontsize=9.0, color="#222222")
        ax.text(x0 + w / 2, y0 + h * 0.30, sub, ha="center", va="center", fontsize=7.8, color="#444444")

    row1 = [
        ("系统级设计", "等效电路建模", "#EAF2F8", PRIMARY),
        ("器件级 FEM", "模态 / 应力", "#EAF2F8", PRIMARY),
        ("工艺仿真", "刻蚀轮廓 / 残余应力", "#EAF2F8", PRIMARY),
        ("版图设计", "锚点 / 释放孔 / 凸角", "#EAF2F8", PRIMARY),
        ("版图输出", "GDSII", "#FFF4E0", ORANGE),
    ]
    for i, (main, sub, face, edge) in enumerate(row1):
        box(xcol[i], y1, main, sub, face, edge)
    row2 = [
        ("掩模制造", "Mask", "#F5E6F0", "#CC79A7"),
        ("流片：MPW / 全定制", "MPW 低费，全定制高费", "#E8F5EE", ACCENT),
        ("晶圆加工", "光刻 / 刻蚀 / 释放", "#EAF2F8", PRIMARY),
        ("划片", "切成单颗 die", "#EAF2F8", PRIMARY),
        ("封装", "硅帽键合 + 吸气剂", "#EAF2F8", PRIMARY),
        ("测试", "Q 值 / 灵敏度抽测", "#FFF4E0", ORANGE),
    ]
    for i, (main, sub, face, edge) in enumerate(row2):
        box(xcol[5 - i], y2, main, sub, face, edge)

    def harrow(x_from, x_to, y):
        ax.annotate("", xy=(x_to, y), xytext=(x_from, y),
                    arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.2, mutation_scale=11))

    for i in range(4):
        harrow(xcol[i] + w, xcol[i + 1], y1 + h / 2)
    for i in range(5):
        harrow(xcol[5 - i], xcol[4 - i] + w, y2 + h / 2)
    # 版图输出 GDSII 右端折线接到掩模制造顶部
    xg = xcol[4] + w
    xm = xcol[5] + w / 2
    ax.plot([xg, xm], [y1 + h / 2, y1 + h / 2], color="#444444", lw=1.2)
    ax.annotate("", xy=(xm, y2 + h), xytext=(xm, y1 + h / 2),
                arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.2, mutation_scale=11))
    # 测试不达标回到版图迭代（虚线）
    xt = xcol[0] + w / 2
    xd = xcol[3] + w / 2
    ymid = 2.85
    ax.plot([xt, xt, xd], [y2 + h, ymid, ymid], color=SECONDARY, lw=1.2, ls="--")
    ax.annotate("", xy=(xd, y1 - 0.02), xytext=(xd, ymid),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2, ls="--", mutation_scale=11))
    ax.text((xt + xd) / 2, ymid + 0.12, "测试不达标：回到版图 / 工艺迭代",
            ha="center", fontsize=8.2, color=SECONDARY)
    return save(fig, "4.51", "mems-fab-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _wlp(output_dir),
        _vacuum_q(output_dir),
        _env_pkg(output_dir),
        _cap_wafer(output_dir),
        _gyro_walk(output_dir),
        _pkg_types(output_dir),
        _mech_elec(output_dir),
        _fem_modal(output_dir),
        _layout(output_dir),
        _fab_flow(output_dir),
    ]
