"""1.10 家庭电路：配电链路、火零地与漏电路径。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["1.10"]

DOT = r"""
digraph home_circuit {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65];

  进户线 [label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="1">
    <TR><TD><FONT COLOR="#D55E00">L 火线 220 V</FONT></TD></TR>
    <TR><TD><FONT COLOR="#0072B2">N 零线 0 V</FONT></TD></TR>
    <TR><TD><FONT COLOR="#009E73">PE 地线</FONT></TD></TR>
  </TABLE>>];
  电能表 [label="电能表\n计量用电量"];
  总开关 [label="总开关\n全屋通断"];
  漏保 [label="漏电保护器\n比对 L/N 电流", fillcolor="#FDE8D7", color="#D55E00"];
  分路 [label="分路开关\n照明 / 插座分开"];
  照明 [label="照明回路", fillcolor="#FDF2E3"];
  插座 [label="三孔插座\n左零 右火 上地", fillcolor="#FDF2E3"];
  外壳 [label="金属外壳", fillcolor="#F2F2F2", color="#999999"];
  大地 [label="大地", shape=ellipse, fillcolor="#E8F5E9", color="#009E73"];

  进户线 -> 电能表 [label="L / N / PE"];
  电能表 -> 总开关;
  总开关 -> 漏保;
  漏保 -> 分路;
  分路 -> 照明;
  分路 -> 插座;
  插座 -> 外壳 [label="火线碰壳", color="#D55E00", style=bold];
  外壳 -> 大地 [label="漏电流", color="#009E73", style=bold];
  大地 -> 漏保 [label="L/N 差 30 mA\n0.1 s 内跳闸", color="#D55E00", style=dashed, constraint=false];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "1.10", "home-circuit-protection", output_dir),
        _live_neutral_earth(output_dir),
        _test_pen_loop(output_dir),
        _socket_wiring(output_dir),
        _ground_protection(output_dir),
        _rcd_principle(output_dir),
        _leak_trip_walkthrough(output_dir),
        _shock_types(output_dir),
        _safe_voltage(output_dir),
        _body_current_zones(output_dir),
        _fault_flow(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.10）：实物接线、电流路径与漏保原理
# ---------------------------------------------------------------------------

import numpy as np

from common import PRIMARY, SECONDARY, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, YELLOW, arrow, dot_graph, flow_nodes, panel_grid, save


def _ground_symbol(ax, x, y, color=GREEN, scale=1.0, label=None, label_y=None):
    """向下画接地符号：竖线 + 三条递减横线。"""
    ax.plot([x, x], [y, y - 0.3 * scale], color=color, lw=1.6)
    for k, half in enumerate((0.32, 0.22, 0.12)):
        yy = y - 0.3 * scale - k * 0.12 * scale
        ax.plot([x - half * scale, x + half * scale], [yy, yy], color=color, lw=1.6)
    if label:
        ax.text(x, label_y if label_y is not None else y - 0.68 * scale, label,
                ha="center", va="top", fontsize=8.5, color=color)


def _person(ax, x, y, s=1.0, color="#333333", lw=1.5):
    """简笔人：脚在 (x, y)，返回头、肩、两脚坐标。"""
    from matplotlib.patches import Circle

    head_y = y + 1.25 * s
    ax.add_patch(Circle((x, head_y), 0.22 * s, facecolor="white", edgecolor=color, lw=lw))
    ax.plot([x, x], [head_y - 0.22 * s, y + 0.35 * s], color=color, lw=lw + 0.2)
    shoulder = (x, y + 0.85 * s)
    ax.plot([x - 0.35 * s, x + 0.35 * s], [shoulder[1], shoulder[1]], color=color, lw=lw)
    ax.plot([x, x - 0.24 * s], [y + 0.35 * s, y], color=color, lw=lw)
    ax.plot([x, x + 0.24 * s], [y + 0.35 * s, y], color=color, lw=lw)
    return {"head": (x, head_y), "shoulder": shoulder, "foot_l": (x - 0.24 * s, y), "foot_r": (x + 0.24 * s, y)}


def _live_neutral_earth(output_dir: Path | None) -> Path:
    """火线与零线的区别：变压器副边中性点接地，L 对地 220 V，N、PE 对地 0 V。"""
    from matplotlib.patches import Circle

    fig, (ax, ax_b) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.5, 1.0])

    ax.add_patch(Circle((0.8, 3.0), 0.5, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax.text(0.8, 3.0, "~", ha="center", va="center", fontsize=14, color=ORANGE)
    ax.text(0.8, 3.72, "变压器副边", ha="center", fontsize=8.5, color="#333333")
    ax.plot([0.8, 0.8, 1.6], [3.5, 4.2, 4.2], color=SECONDARY, lw=1.8)
    ax.plot([1.6, 8.6], [4.2, 4.2], color=SECONDARY, lw=1.8)
    ax.plot([0.8, 0.8, 1.6], [2.5, 2.0, 2.0], color=PRIMARY, lw=1.8)
    ax.plot([1.6, 8.6], [2.0, 2.0], color=PRIMARY, lw=1.8)
    ax.plot([1.6, 1.6], [2.0, 1.4], color=PRIMARY, lw=1.4)
    _ground_symbol(ax, 1.6, 1.4, color=PRIMARY, scale=0.8)
    ax.text(1.95, 1.15, "中性点接地", ha="left", va="center", fontsize=8, color=PRIMARY)
    ax.plot([1.6, 1.6, 8.6], [0.97, 0.65, 0.65], color=GREEN, lw=1.8)
    ax.plot([7.2, 7.2], [4.2, 3.3], color="#333333", lw=1.3)
    ax.add_patch(Circle((7.2, 3.0), 0.3, facecolor="white", edgecolor="#333333", lw=1.3))
    ax.plot([7.0, 7.4], [3.2, 2.8], color="#333333", lw=1.1)
    ax.plot([7.0, 7.4], [2.8, 3.2], color="#333333", lw=1.1)
    ax.plot([7.2, 7.2], [2.7, 2.0], color="#333333", lw=1.3)
    ax.text(7.45, 3.0, "用电器\n（并联）", ha="left", va="center", fontsize=8.5, color="#333333")
    ax.annotate("", xy=(5.8, 4.2), xytext=(5.8, 2.0),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(5.65, 3.1, "L-N 间 220 V", ha="right", va="center", fontsize=8.5, color=ORANGE)
    ax.text(1.8, 4.45, "L 火线：对地 220 V", ha="left", va="bottom", fontsize=9, color=SECONDARY)
    ax.text(1.8, 1.78, "N 零线：对地 0 V", ha="left", va="top", fontsize=9, color=PRIMARY)
    ax.text(4.0, 0.42, "PE 地线：对地 0 V", ha="left", va="top", fontsize=9, color=GREEN)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.2, 5.0)
    ax.axis("off")
    ax.set_title("变压器中性点接地：三条线对地电压不同", fontsize=9.5)

    names = ["L 火线", "N 零线", "PE 地线"]
    vals = [220, 0, 0]
    colors = [SECONDARY, PRIMARY, GREEN]
    y = np.arange(3)
    ax_b.barh(y, vals, color=colors, height=0.5)
    ax_b.set_yticks(y, names)
    ax_b.invert_yaxis()
    ax_b.axvline(36, color=GREY, ls="--", lw=1.1)
    ax_b.text(42, 2.35, "36 V 安全电压上限", fontsize=8, color="#555555")
    ax_b.text(224, 0, "220 V", va="center", fontsize=9, color=SECONDARY)
    ax_b.text(4, 1, "0 V", va="center", fontsize=9, color=PRIMARY)
    ax_b.text(4, 2, "0 V", va="center", fontsize=9, color=GREEN)
    ax_b.set_xlim(0, 270)
    ax_b.set_xlabel("对地电压 (V)")
    ax_b.grid(True, axis="x", ls="--")
    ax_b.set_title("对地电压对比", fontsize=9.5)
    return save(fig, "1.10", "live-neutral-earth", output_dir)


def _test_pen_loop(output_dir: Path | None) -> Path:
    """测电笔回路：笔尖—1 MΩ 电阻—氖管—弹簧—人体—大地，电流约 0.22 mA。"""
    from matplotlib.patches import Circle, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=8.8, height=3.8)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.0, 5.2)
    ax.axis("off")

    # 左侧：火线对地 220 V 电源
    ax.plot([0.8, 0.8], [1.15, 1.55], color="#333333", lw=1.5)
    _ground_symbol(ax, 0.8, 1.15, color="#333333", scale=0.9)
    ax.add_patch(Circle((0.8, 1.95), 0.4, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax.text(0.8, 1.95, "~", ha="center", va="center", fontsize=13, color=ORANGE)
    ax.plot([0.8, 0.8], [2.35, 3.6], color=SECONDARY, lw=1.8)
    ax.plot([0.8, 1.9], [3.6, 3.6], color=SECONDARY, lw=1.8)
    ax.text(0.95, 2.75, "L 火线\n对地 220 V", ha="left", va="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(0.8, 3.3), xytext=(0.8, 2.6),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax.text(0.95, 3.15, r"$I \approx 0.22$ mA", ha="left", va="center", fontsize=8.5, color=SECONDARY)

    # 测电笔虚线框
    ax.add_patch(FancyBboxPatch((1.55, 3.05), 4.9, 1.25, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fill=False, edgecolor=GREY, lw=1.1, ls="--"))
    ax.text(4.0, 4.42, "测电笔（笔尖到笔尾）", ha="center", va="bottom", fontsize=8.5, color="#555555")

    ax.add_patch(FancyBboxPatch((1.95, 3.4), 1.25, 0.4, boxstyle="square,pad=0", facecolor="white",
                                edgecolor="#333333", lw=1.3))
    ax.text(2.575, 3.25, r"$1\ \mathrm{M\Omega}$", ha="center", va="top", fontsize=9, color="#333333")
    ax.plot([1.9, 1.95], [3.6, 3.6], color="#333333", lw=1.5)
    ax.plot([3.2, 3.75], [3.6, 3.6], color="#333333", lw=1.5)
    ax.add_patch(Circle((4.05, 3.6), 0.27, facecolor=YELLOW, edgecolor=ORANGE, lw=1.4))
    ax.text(4.05, 4.0, "氖管发光", ha="center", va="bottom", fontsize=8.5, color=ORANGE)
    ax.plot([4.32, 4.75], [3.6, 3.6], color="#333333", lw=1.5)
    xs = np.linspace(4.75, 5.35, 9)
    ys = 3.6 + np.array([0, 0.1, -0.1, 0.1, -0.1, 0.1, -0.1, 0.1, 0])
    ax.plot(xs, ys, color="#333333", lw=1.3)
    ax.text(5.05, 3.95, "弹簧", ha="center", va="bottom", fontsize=8.5, color="#333333")
    ax.plot([5.35, 5.85], [3.6, 3.6], color="#333333", lw=1.5)

    # 人体
    ax.plot([5.85, 6.45], [3.6, 3.45], color="#333333", lw=1.5)
    _person(ax, 6.75, 1.85, s=1.0)
    ax.plot([6.75, 6.45], [2.7, 3.45], color="#333333", lw=1.5)
    ax.text(7.25, 2.55, "人体\n（手按笔尾）", ha="left", va="center", fontsize=8.5, color="#333333")
    ax.plot([6.75, 6.75], [1.85, 1.45], color="#333333", lw=1.5)
    _ground_symbol(ax, 6.75, 1.45, color="#333333", scale=0.9)
    ax.text(7.1, 1.0, "大地", ha="left", va="center", fontsize=8.5, color="#333333")

    ax.text(5.1, 0.62, r"$I = U/R = 220\ \mathrm{V} / 1\ \mathrm{M\Omega} \approx 0.22\ \mathrm{mA}$",
            ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(5.1, 0.2, "人体电阻只有几千欧，远小于 1 MΩ；电流由 1 MΩ 决定，0.2 mA 只让人轻微麻刺",
            ha="center", fontsize=8.3, color="#333333")
    ax.set_title("测电笔：1 MΩ 大电阻把电流限制在 0.2 mA 左右", fontsize=10.5)
    return save(fig, "1.10", "test-pen-loop", output_dir)


def _socket_wiring(output_dir: Path | None) -> Path:
    """三孔插座与三线插头：左零（N）、右火（L）、上地（PE）。"""
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 6.4)
        ax.set_ylim(0.1, 5.5)
        ax.set_aspect("equal")
        ax.axis("off")

    # 左：插座正视图
    ax1.add_patch(FancyBboxPatch((1.5, 1.4), 3.0, 3.2, boxstyle="round,pad=0.08,rounding_size=0.35",
                                 facecolor="#F7F7F7", edgecolor="#555555", lw=1.5))
    ax1.add_patch(Rectangle((2.86, 3.45), 0.28, 0.55, facecolor=GREEN, edgecolor="none"))
    ax1.add_patch(Rectangle((2.0, 2.05), 0.28, 0.6, facecolor=PRIMARY, edgecolor="none"))
    ax1.add_patch(Rectangle((3.72, 2.05), 0.28, 0.6, facecolor=SECONDARY, edgecolor="none"))
    ax1.plot([3.0, 3.0], [4.0, 4.55], color=GREEN, lw=1.8)
    ax1.plot([2.0, 0.85, 0.85], [2.35, 2.35, 1.55], color=PRIMARY, lw=1.8)
    ax1.plot([4.0, 5.25, 5.25], [2.35, 2.35, 1.55], color=SECONDARY, lw=1.8)
    ax1.text(3.0, 4.78, "上孔：PE 地线（黄绿）", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(0.55, 1.15, "左孔：N 零线（蓝）", ha="left", fontsize=8.5, color=PRIMARY)
    ax1.text(5.6, 1.15, "右孔：L 火线（红/棕）", ha="right", fontsize=8.5, color=SECONDARY)
    ax1.text(3.0, 0.65, "面对插座：左零、右火、上地", ha="center", fontsize=9, color="#333333")
    ax1.set_title("三孔插座正视图", fontsize=10)

    # 右：三线插头正视图
    ax2.add_patch(FancyBboxPatch((1.6, 1.4), 3.2, 3.0, boxstyle="round,pad=0.08,rounding_size=0.35",
                                 facecolor="#F7F7F7", edgecolor="#555555", lw=1.5))
    ax2.add_patch(Rectangle((2.95, 3.45), 0.28, 0.55, facecolor=GREEN, edgecolor="none"))
    ax2.add_patch(Rectangle((2.15, 2.05), 0.28, 0.6, facecolor=PRIMARY, edgecolor="none"))
    ax2.add_patch(Rectangle((3.97, 2.05), 0.28, 0.6, facecolor=SECONDARY, edgecolor="none"))
    ax2.add_patch(Rectangle((2.95, 0.9), 0.5, 0.5, facecolor="#DDDDDD", edgecolor="#555555", lw=1.0))
    ax2.plot([3.08, 3.08], [0.9, 0.55], color=PRIMARY, lw=2.2)
    ax2.plot([3.2, 3.2], [0.9, 0.55], color=SECONDARY, lw=2.2)
    ax2.plot([3.32, 3.32], [0.9, 0.55], color=GREEN, lw=2.2)
    ax2.text(3.55, 0.72, "三芯电缆", ha="left", va="center", fontsize=8.5, color="#333333")
    ax2.text(3.0, 4.78, "上脚：PE 地线", ha="center", fontsize=8.5, color=GREEN)
    ax2.text(0.6, 1.35, "左脚：N 零线", ha="left", fontsize=8.5, color=PRIMARY)
    ax2.text(5.7, 1.35, "右脚：L 火线", ha="right", fontsize=8.5, color=SECONDARY)
    ax2.text(3.2, 0.3, "插脚与插孔一一对应，上脚不能空着", ha="center", fontsize=9, color="#333333")
    ax2.set_title("三线插头正视图", fontsize=10)
    return save(fig, "1.10", "socket-wiring", output_dir)


def _ground_protection(output_dir: Path | None) -> Path:
    """金属外壳接地保护：接地时漏电流经 PE 入地；上孔空着时漏电经人体入地。"""
    from matplotlib.patches import Circle, FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)

    def draw(ax, connected: bool):
        ax.set_xlim(0, 10.6)
        ax.set_ylim(0.4, 5.9)
        ax.axis("off")
        case_color = "#F4F4F4" if connected else "#FDE0D0"
        edge_color = "#555555" if connected else SECONDARY
        ax.add_patch(FancyBboxPatch((4.8, 2.3), 3.2, 2.2, boxstyle="round,pad=0.05,rounding_size=0.12",
                                    facecolor=case_color, edgecolor=edge_color, lw=1.6))
        ax.text(6.4, 2.55, "金属外壳", ha="center", va="center", fontsize=8.5, color="#333333")
        ax.add_patch(Circle((6.4, 3.55), 0.32, facecolor="white", edgecolor="#333333", lw=1.2))
        ax.plot([6.18, 6.62], [3.77, 3.33], color="#333333", lw=1.0)
        ax.plot([6.18, 6.62], [3.33, 3.77], color="#333333", lw=1.0)
        ax.plot([6.4, 6.4], [4.5, 3.87], color=SECONDARY, lw=1.6)
        ax.plot([6.4, 6.4], [3.23, 2.3], color=PRIMARY, lw=1.6)
        ax.plot([0.4, 6.4], [4.9, 4.9], color=SECONDARY, lw=1.8)
        ax.plot([0.4, 4.8], [4.0, 4.0], color=PRIMARY, lw=1.8)
        ax.plot([4.8, 4.8], [4.0, 3.55], color=PRIMARY, lw=1.8)
        ax.plot([4.8, 6.08], [3.55, 3.55], color=PRIMARY, lw=1.8)
        ax.text(0.5, 5.12, "L 火线", ha="left", fontsize=8.5, color=SECONDARY)
        ax.text(0.5, 4.2, "N 零线", ha="left", fontsize=8.5, color=PRIMARY)
        ax.plot([5.3, 5.3], [4.9, 4.5], color=SECONDARY, lw=1.8)
        ax.plot([5.3], [4.9], "o", color=SECONDARY, ms=6)
        ax.text(5.15, 5.12, "火线碰壳", ha="right", fontsize=8.5, color=SECONDARY)
        if connected:
            ax.plot([4.8, 4.8], [1.2, 2.3], color=GREEN, lw=1.8)
            ax.plot([0.4, 4.8], [1.2, 1.2], color=GREEN, lw=1.8)
            _ground_symbol(ax, 0.9, 1.2, color=GREEN, scale=0.9)
            ax.annotate("", xy=(2.4, 1.2), xytext=(4.2, 1.2),
                        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.8))
            ax.text(3.0, 1.45, "30 mA 经 PE 入地", ha="center", fontsize=8.5, color=GREEN)
            ax.text(0.4, 0.55, "PE 地线", ha="left", va="top", fontsize=8.5, color=GREEN)
        else:
            ax.plot([0.4, 3.4], [1.2, 1.2], color=GREY, lw=1.5, ls="--")
            ax.plot([3.4, 3.4], [1.0, 1.4], color=GREY, lw=1.5)
            ax.plot([3.4, 3.8], [1.4, 1.0], color=GREY, lw=1.5)
            ax.text(1.9, 1.45, "PE 未接（上孔空着）", ha="center", fontsize=8.5, color=GREY)
        _person(ax, 9.2, 1.7, s=1.0)
        ax.plot([9.2, 8.3], [2.55, 2.9], color="#333333", lw=1.5)
        ax.text(9.35, 3.55, "人碰外壳", ha="left", fontsize=8.5, color="#333333")
        if connected:
            ax.text(5.3, 0.65, "外壳被地线钳在 0 V，人体几乎不分到电流", ha="center", fontsize=8.5, color=GREEN)
            ax.set_title("正确：上孔接 PE，漏电走地线", fontsize=10, color=GREEN)
        else:
            ax.plot([9.2, 9.2], [1.7, 1.0], color="#333333", lw=1.5)
            _ground_symbol(ax, 9.2, 1.0, color=SECONDARY, scale=0.8)
            ax.annotate("", xy=(9.2, 1.35), xytext=(8.4, 2.8),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
            ax.text(7.95, 1.75, "电流经人体入地", ha="right", fontsize=8.5, color=SECONDARY)
            ax.text(5.3, 0.65, "外壳带 220 V，人一碰就触电", ha="center", fontsize=8.5, color=SECONDARY)
            ax.set_title("错误：上孔空着，漏电走人体", fontsize=10, color=SECONDARY)

    draw(ax1, True)
    draw(ax2, False)
    return save(fig, "1.10", "ground-protection", output_dir)


def _rcd_principle(output_dir: Path | None) -> Path:
    """漏电保护器原理：零序电流互感器比较 L、N 电流，差值达到 30 mA 就跳闸。"""
    from matplotlib.patches import Circle, FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.7)

    def draw(ax, leak: bool):
        ax.set_xlim(0, 10.4)
        ax.set_ylim(0.2, 6.4)
        ax.axis("off")
        cx, cy = 4.8, 3.0
        ax.add_patch(Circle((cx, cy), 1.55, facecolor="#E6E6E6", edgecolor="#555555", lw=1.4))
        ax.add_patch(Circle((cx, cy), 1.12, facecolor="white", edgecolor="#555555", lw=1.4))
        ax.text(cx, cy - 1.95, "零序电流互感器铁芯", ha="center", va="top", fontsize=8.3, color="#555555")
        for k in range(4):
            ax.add_patch(Circle((cx - 0.45 + k * 0.3, cy + 1.72), 0.11, facecolor="none",
                                edgecolor=ORANGE, lw=1.2))
        ax.plot([cx, cx], [cy + 1.85, cy + 2.55], color=ORANGE, lw=1.2)
        ax.add_patch(FancyBboxPatch((cx - 1.0, cy + 2.55), 2.0, 0.65, boxstyle="round,pad=0.03,rounding_size=0.1",
                                    facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
        ax.text(cx, cy + 2.88, "脱扣器", ha="center", va="center", fontsize=8.5, color="#333333")
        ax.text(cx - 1.15, cy + 1.75, "二次绕组", ha="right", va="center", fontsize=8, color=ORANGE)
        y_l, y_n = cy + 0.35, cy - 0.35
        ax.plot([0.3, 8.9], [y_l, y_l], color=SECONDARY, lw=1.9)
        ax.plot([0.3, 8.9], [y_n, y_n], color=PRIMARY, lw=1.9)
        ax.text(0.35, y_l + 0.28, "L 火线", ha="left", va="bottom", fontsize=8.5, color=SECONDARY)
        ax.text(0.35, y_n - 0.28, "N 零线", ha="left", va="top", fontsize=8.5, color=PRIMARY)
        il = "0.48 A" if leak else "0.45 A"
        ax.annotate("", xy=(7.9, y_l), xytext=(7.1, y_l),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
        ax.annotate("", xy=(7.1, y_n), xytext=(7.9, y_n),
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
        ax.text(7.5, y_l + 0.25, r"$I_L$ = " + il, ha="center", va="bottom", fontsize=8.5, color=SECONDARY)
        ax.text(7.5, y_n - 0.25, r"$I_N$ = 0.45 A", ha="center", va="top", fontsize=8.5, color=PRIMARY)
        ax.plot([8.25, 8.65], [y_l, y_l], color=SECONDARY, lw=1.9)
        ax.plot([8.25], [y_l], "o", color=SECONDARY, ms=4.5)
        if leak:
            ax.plot([8.65], [y_l], "o", color=SECONDARY, ms=4.5)
            ax.plot([8.25, 8.6], [y_l, y_l + 0.35], color=SECONDARY, lw=1.9)
            ax.text(8.45, y_l + 0.55, "跳闸\n断开", ha="center", va="bottom", fontsize=8, color=SECONDARY)
        else:
            ax.text(8.45, y_l + 0.55, "开关\n闭合", ha="center", va="bottom", fontsize=8, color="#555555")
        if leak:
            ax.plot([6.5, 6.5], [y_l, 1.5], color=GREEN, lw=1.8)
            ax.plot([6.5], [y_l], "o", color=GREEN, ms=5)
            _ground_symbol(ax, 6.5, 1.5, color=GREEN, scale=0.8)
            ax.annotate("", xy=(6.5, 1.85), xytext=(6.5, 2.6),
                        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
            ax.text(6.75, 2.15, "30 mA 漏向大地\n（不经过 N 线）", ha="left", va="center", fontsize=8, color=GREEN)
            ax.text(4.9, 0.5, r"$I_L - I_N = 30\ \mathrm{mA} \geq 30\ \mathrm{mA}$：磁通不抵消，驱动脱扣",
                    ha="center", fontsize=8.5, color=SECONDARY)
            ax.set_title("漏电时：L/N 差值 30 mA，0.1 s 内跳闸", fontsize=9.5, color=SECONDARY)
        else:
            ax.text(4.9, 0.5, r"$I_L = I_N$：一去一回，磁通抵消，二次输出为 0",
                    ha="center", fontsize=8.5, color=GREEN)
            ax.set_title("正常时：L/N 电流相等，磁通抵消", fontsize=9.5, color=GREEN)

    draw(ax1, False)
    draw(ax2, True)
    return save(fig, "1.10", "rcd-principle", output_dir)


def _leak_trip_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：220 V、100 W 台灯外壳漏电，L/N 差 30 mA，漏保 0.1 s 内跳闸。

    取值依据：正文「走一遍」——正常电流 100 W / 220 V = 0.45 A；
    碰壳后 30 mA 经外壳入地，L 电流 0.48 A、N 电流 0.45 A、差值 30 mA，动作时间小于 0.1 s。
    """
    from matplotlib.patches import Circle, FancyBboxPatch

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.6, 4.7))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.5, 1.0], height_ratios=[1.0, 1.0])
    ax = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_t = fig.add_subplot(gs[1, 1])

    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.0, 6.1)
    ax.axis("off")

    ax.add_patch(Circle((0.8, 3.45), 0.42, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.4))
    ax.text(0.8, 3.45, "~", ha="center", va="center", fontsize=14, color=ORANGE)
    ax.text(0.8, 2.85, "220 V\n50 Hz", ha="center", va="top", fontsize=8.5, color="#333333")
    ax.plot([0.8, 0.8, 1.2], [3.87, 4.6, 4.6], color=SECONDARY, lw=1.9)
    ax.plot([0.8, 0.8, 1.2], [3.03, 2.3, 2.3], color=PRIMARY, lw=1.9)
    ax.plot([1.2, 9.0], [4.6, 4.6], color=SECONDARY, lw=1.9)
    ax.plot([1.2, 9.0], [2.3, 2.3], color=PRIMARY, lw=1.9)
    ax.add_patch(FancyBboxPatch((1.85, 1.95), 1.6, 3.0, boxstyle="round,pad=0.04,rounding_size=0.12",
                                facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.5))
    ax.text(2.65, 3.45, "漏电保护器\nRCD\n\n" + r"$\Delta I = 30\ \mathrm{mA}$",
            ha="center", va="center", fontsize=8.3, color="#333333")
    ax.annotate("", xy=(5.3, 4.6), xytext=(4.2, 4.6),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.7))
    ax.text(4.75, 4.85, r"$I_L = 0.48$ A", ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax.annotate("", xy=(4.2, 2.3), xytext=(5.3, 2.3),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.7))
    ax.text(4.75, 2.05, r"$I_N = 0.45$ A", ha="center", va="top", fontsize=9, color=PRIMARY)
    ax.add_patch(FancyBboxPatch((5.95, 2.8), 2.0, 1.45, boxstyle="round,pad=0.03,rounding_size=0.1",
                                facecolor="#E8E8E8", edgecolor="#666666", lw=1.3, alpha=0.55, zorder=0))
    ax.plot([7.0, 7.0], [4.6, 3.85], color=SECONDARY, lw=1.7)
    ax.add_patch(Circle((7.0, 3.5), 0.35, facecolor="white", edgecolor="#333333", lw=1.4, zorder=3))
    ax.plot([6.75, 7.25], [3.75, 3.25], color="#333333", lw=1.1, zorder=4)
    ax.plot([6.75, 7.25], [3.25, 3.75], color="#333333", lw=1.1, zorder=4)
    ax.plot([7.0, 7.0], [3.15, 2.3], color=PRIMARY, lw=1.7)
    ax.text(8.1, 3.5, "台灯\n100 W\n0.45 A", ha="left", va="center", fontsize=8.5, color="#333333")
    ax.text(6.05, 3.05, "金属外壳", ha="left", va="bottom", fontsize=8, color="#555555")
    ax.plot([5.55, 5.55], [4.6, 4.25], color=SECONDARY, lw=1.8)
    ax.plot([5.55], [4.6], "o", color=SECONDARY, ms=6.5, zorder=5)
    ax.text(5.45, 4.42, "火线碰壳", ha="right", va="bottom", fontsize=8.5, color=SECONDARY)
    ax.plot([6.65, 6.65], [2.8, 1.2], color=GREEN, lw=1.9)
    ax.plot([4.3, 6.65], [1.2, 1.2], color=GREEN, lw=1.9)
    ax.annotate("", xy=(4.7, 1.2), xytext=(6.2, 1.2),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.8))
    ax.text(5.4, 1.45, "30 mA 经外壳入地", ha="center", va="bottom", fontsize=8.5, color=GREEN)
    _ground_symbol(ax, 4.3, 1.2, color=GREEN, scale=0.85)
    ax.text(4.3, 0.55, "大地", ha="center", va="top", fontsize=8.3, color=GREEN)
    ax.text(0.15, 5.7, "正常：0.45 A 全部经 N 返回，L/N 相等；碰壳后多出的 30 mA 走地线",
            ha="left", va="center", fontsize=8.5, color="#333333")
    ax.set_title("台灯外壳漏电：漏保为什么 0.1 s 内跳闸", fontsize=10.5)

    names = ["L 火线", "N 零线", "差值 " + r"$\Delta I$"]
    vals = [0.48, 0.45, 0.03]
    colors = [SECONDARY, PRIMARY, ORANGE]
    y = np.arange(3)
    ax_b.barh(y, vals, color=colors, height=0.5)
    ax_b.set_yticks(y, names)
    ax_b.invert_yaxis()
    ax_b.axvline(0.03, color=ORANGE, ls="--", lw=1.2)
    ax_b.text(0.035, -0.38, "跳闸阈值 30 mA", ha="left", va="bottom", fontsize=8, color=ORANGE)
    ax_b.text(0.485, 0, "0.48 A", va="center", fontsize=8.5, color=SECONDARY)
    ax_b.text(0.455, 1, "0.45 A", va="center", fontsize=8.5, color=PRIMARY)
    ax_b.text(0.045, 2, "30 mA", va="center", fontsize=8.5, color=ORANGE)
    ax_b.set_xlim(0, 0.58)
    ax_b.set_ylim(2.6, -0.65)
    ax_b.set_xlabel("电流 (A)")
    ax_b.grid(True, axis="x", ls="--")
    ax_b.set_title("漏保比较 L 与 N：差值 30 mA 达到阈值", fontsize=9.5)

    ax_t.set_xlim(-0.008, 0.125)
    ax_t.set_ylim(-0.95, 0.85)
    ax_t.axvspan(0, 0.1, color=SKY, alpha=0.16, lw=0)
    ax_t.axhline(0, color="#333333", lw=1.2)
    ax_t.plot([0.0], [0], "o", color=ORANGE, ms=6)
    ax_t.text(0.0, 0.18, "火线碰壳\n30 mA 入地", ha="left", va="bottom", fontsize=8, color="#333333")
    ax_t.plot([0.015], [0], "o", color=ORANGE, ms=4)
    ax_t.text(0.018, -0.18, r"检测到 $\Delta I \geq 30\ \mathrm{mA}$", ha="left", va="top", fontsize=8, color="#333333")
    ax_t.plot([0.1], [0], "o", color=GREEN, ms=6)
    ax_t.text(0.1, 0.18, "0.1 s 内断开", ha="center", va="bottom", fontsize=8, color="#333333")
    ax_t.annotate("", xy=(0.1, -0.55), xytext=(0.0, -0.55),
                  arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax_t.text(0.05, -0.62, r"动作时间 < 0.1 s", ha="center", va="top", fontsize=8.5, color=ORANGE)
    ax_t.set_xticks([0, 0.05, 0.1], ["0", "0.05", "0.1"])
    ax_t.set_yticks([])
    ax_t.set_xlabel("时间 (s)")
    ax_t.set_title("从碰壳到切断：0.1 s 内完成", fontsize=9.5)
    return save(fig, "1.10", "leak-trip-walkthrough", output_dir)


def _shock_types(output_dir: Path | None) -> Path:
    """四种触电类型：单线、双线、高压电弧、跨步电压的电流路径。"""
    from matplotlib.patches import Arc, Circle

    fig, axes = panel_grid(4, ncols=2, width=4.4, height=3.2)
    for ax in axes:
        ax.set_xlim(-0.2, 10.2)
        ax.set_ylim(0, 6.2)
        ax.set_aspect("equal")
        ax.axis("off")

    # (a) 单线触电
    ax = axes[0]
    ax.plot([0.4, 9.6], [1.0, 1.0], color=GREY, lw=2.5)
    ax.text(9.5, 0.65, "大地", ha="right", va="top", fontsize=8, color="#555555")
    ax.plot([0.6, 9.4], [4.9, 4.9], color=SECONDARY, lw=2.0)
    ax.text(0.7, 5.15, "L 火线 220 V", ha="left", va="bottom", fontsize=8.5, color=SECONDARY)
    p = _person(ax, 4.0, 1.0, s=1.05)
    ax.plot([4.0, 4.8], [p["shoulder"][1], 4.9], color="#333333", lw=1.5)
    ax.plot([4.8], [4.9], "o", color=SECONDARY, ms=6)
    arrow(ax, (5.6, 4.9), (4.85, 4.9), color=ORANGE, lw=2.0)
    arrow(ax, (4.55, 4.5), (4.05, 2.1), color=ORANGE, lw=2.0)
    arrow(ax, (4.0, 1.75), (4.0, 1.05), color=ORANGE, lw=2.0)
    ax.text(6.1, 3.4, "电流：火线\n经人体入地", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax.set_title("单线触电：碰一根火线", fontsize=9.5)

    # (b) 双线触电
    ax = axes[1]
    ax.plot([0.6, 9.4], [5.1, 5.1], color=SECONDARY, lw=2.0)
    ax.plot([0.6, 9.4], [1.9, 1.9], color=PRIMARY, lw=2.0)
    ax.text(0.7, 5.35, "L 火线 220 V", ha="left", va="bottom", fontsize=8.5, color=SECONDARY)
    ax.text(0.7, 1.55, "N 零线 0 V", ha="left", va="top", fontsize=8.5, color=PRIMARY)
    p = _person(ax, 5.0, 1.0, s=1.05)
    ax.plot([5.0, 4.2], [p["shoulder"][1], 5.1], color="#333333", lw=1.5)
    ax.plot([5.0, 5.9], [p["shoulder"][1], 1.9], color="#333333", lw=1.5)
    ax.plot([4.2], [5.1], "o", color=SECONDARY, ms=6)
    ax.plot([5.9], [1.9], "o", color=PRIMARY, ms=6)
    arrow(ax, (3.4, 5.1), (4.2, 5.1), color=ORANGE, lw=2.0)
    arrow(ax, (4.6, 4.6), (5.0, 2.6), color=ORANGE, lw=2.0)
    arrow(ax, (5.0, 2.4), (5.9, 1.95), color=ORANGE, lw=2.0)
    ax.text(6.6, 3.5, "电流：火线\n经人体回零线", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax.set_title("双线触电：同时碰 L 与 N", fontsize=9.5)

    # (c) 高压电弧触电
    ax = axes[2]
    ax.plot([0.4, 9.6], [0.9, 0.9], color=GREY, lw=2.5)
    ax.plot([0.6, 9.4], [5.0, 5.0], color="#8B0000", lw=2.4)
    ax.text(0.7, 5.25, "高压线（如 10 kV）", ha="left", va="bottom", fontsize=8.5, color="#8B0000")
    _person(ax, 4.3, 0.9, s=1.05)
    arc_x = [4.4, 4.1, 4.5, 4.0, 4.3]
    arc_y = [4.9, 4.2, 3.5, 2.8, 2.35]
    ax.plot(arc_x, arc_y, color=ORANGE, lw=2.0)
    ax.text(5.0, 3.9, "空气被击穿\n电弧放电", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax.text(6.3, 1.6, "没碰到也会触电", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax.set_title("高压电弧触电：靠太近", fontsize=9.5)

    # (d) 跨步电压触电
    ax = axes[3]
    ax.plot([0.4, 9.6], [1.0, 1.0], color=GREY, lw=2.5)
    ax.plot([3.0, 3.0], [5.0, 1.0], color="#8B0000", lw=2.2)
    ax.plot([3.0], [1.0], "o", color="#8B0000", ms=7)
    ax.text(3.15, 5.15, "高压线落地", ha="left", va="bottom", fontsize=8.5, color="#8B0000")
    for r, alpha in ((1.0, 0.9), (1.9, 0.7), (2.8, 0.5), (3.7, 0.35)):
        ax.add_patch(Arc((3.0, 1.0), 2 * r, 2 * r, theta1=0, theta2=180, color=ORANGE, lw=1.3, alpha=alpha))
    ax.text(6.8, 4.4, "同心电位圈\n越远电位越低", ha="left", va="center", fontsize=8.5, color=ORANGE)
    x_c = 6.25
    ax.plot([x_c - 0.45, x_c], [1.0, 2.2], color="#333333", lw=1.6)
    ax.plot([x_c + 0.45, x_c], [1.0, 2.2], color="#333333", lw=1.6)
    ax.add_patch(Circle((x_c, 2.5), 0.22, facecolor="white", edgecolor="#333333", lw=1.4))
    ax.plot([x_c - 0.35, x_c + 0.35], [2.05, 2.05], color="#333333", lw=1.5)
    ax.plot([x_c - 0.45], [1.0], "o", color=SECONDARY, ms=5)
    ax.plot([x_c + 0.45], [1.0], "o", color=SECONDARY, ms=5)
    arrow(ax, (x_c - 0.45, 0.65), (x_c + 0.45, 0.65), color=ORANGE, lw=1.6, style="<->")
    ax.text(x_c, 0.4, "跨步电压", ha="center", va="top", fontsize=8.5, color=ORANGE)
    ax.set_title("跨步电压触电：两脚电位不同", fontsize=9.5)
    return save(fig, "1.10", "shock-types", output_dir)


def _safe_voltage(output_dir: Path | None) -> Path:
    """人体安全电压：干燥不高于 36 V，潮湿不高于 12 V；潮湿时皮肤电阻大幅下降。

    取值依据：正文——安全电压不高于 36 V，潮湿环境不高于 12 V。
    右图皮肤电阻取示意值：干燥约 100 kΩ、潮湿约 1 kΩ，仅用于说明潮湿更危险。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    names = ["潮湿环境安全上限", "干燥环境安全上限", "家庭电路电压"]
    vals = [12, 36, 220]
    colors = [GREEN, YELLOW, SECONDARY]
    y = np.arange(3)
    ax1.barh(y, vals, color=colors, height=0.5)
    ax1.set_yticks(y, names)
    ax1.invert_yaxis()
    ax1.axvline(36, color=GREY, ls="--", lw=1.1)
    ax1.text(16, 0, "12 V", va="center", fontsize=9, color="#333333")
    ax1.text(40, 1, "36 V", va="center", fontsize=9, color="#333333")
    ax1.text(224, 2, "220 V", va="center", fontsize=9, color=SECONDARY)
    ax1.set_xlim(0, 265)
    ax1.set_xlabel("电压 (V)")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("安全电压：干燥 36 V，潮湿 12 V", fontsize=9.5)

    names2 = ["干燥皮肤（约 100 kΩ）", "潮湿皮肤（约 1 kΩ）"]
    currents = [0.36, 36.0]
    y2 = np.arange(2)
    ax2.barh(y2, [0.36 - 0.1, 36.0 - 0.1], left=0.1, color=[GREEN, SECONDARY], height=0.45)
    ax2.set_yticks(y2, names2)
    ax2.invert_yaxis()
    ax2.set_xscale("log")
    ax2.set_xlim(0.1, 150)
    ax2.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax2.set_ylim(1.65, -0.55)
    ax2.axvline(50, color="#8B0000", ls="--", lw=1.2)
    ax2.text(55, -0.35, "50 mA\n危险线", fontsize=7.8, color="#8B0000", va="top")
    ax2.text(0.45, 0, "0.36 mA：几乎无感", va="center", fontsize=8.3, color=GREEN)
    ax2.text(1.2, 1, "36 mA：呼吸困难", va="center", fontsize=8.3, color="white")
    ax2.set_xlabel("通过人体的电流 (mA，对数轴)")
    ax2.grid(True, axis="x", ls="--", which="both")
    ax2.set_title("同样是 36 V：潮湿时电流大 100 倍", fontsize=9.5)
    return save(fig, "1.10", "safe-voltage", output_dir)


def _body_current_zones(output_dir: Path | None) -> Path:
    """电流对人体的危害分区：0.22 mA 测电笔安全，30 mA 漏保阈值落在呼吸困难区之前。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=3.0)
    zones = [
        (0.1, 1, "#F0F0F0", "几乎无感"),
        (1, 5, "#D8EFD8", "麻刺感"),
        (5, 20, "#F6F0B8", "肌肉痉挛\n无法摆脱"),
        (20, 50, "#F8D9B0", "呼吸困难\n可能昏迷"),
        (50, 100, "#F2B8A0", "心室颤动"),
        (100, 200, "#D55E00", "致死"),
    ]
    for lo, hi, color, label in zones:
        ax.axvspan(lo, hi, ymin=0.22, ymax=0.72, color=color, lw=0)
        xm = np.sqrt(lo * hi)
        ax.text(xm, 0.47, label, ha="center", va="center", fontsize=8,
                rotation=90 if hi / lo < 3 else 0, color="#333333")
    ax.set_xscale("log")
    ax.set_xlim(0.1, 200)
    ax.set_ylim(0, 1.25)
    ax.axvline(0.22, color=GREEN, ls="--", lw=1.3)
    ax.annotate("测电笔 0.22 mA\n仅轻微麻刺", xy=(0.22, 0.72), xytext=(0.3, 0.98),
                fontsize=8.3, color=GREEN, ha="left", va="bottom",
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.axvline(30, color=ORANGE, ls="--", lw=1.3)
    ax.annotate("漏保阈值 30 mA\n在呼吸困难区之前切断", xy=(30, 0.72), xytext=(45, 0.98),
                fontsize=8.3, color=ORANGE, ha="left", va="bottom",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xticks([0.1, 0.2, 1, 5, 20, 50, 100, 200],
                  ["0.1", "0.2", "1", "5", "20", "50", "100", "200"])
    ax.set_yticks([])
    ax.set_xlabel("通过人体的电流 (mA，对数轴)")
    ax.set_title("电流对人体的危害：从麻刺到致命", fontsize=10)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    return save(fig, "1.10", "body-current-zones", output_dir)


def _fault_flow(output_dir: Path | None) -> Path:
    """家庭电路故障排查流程：全不亮、单灯不亮、跳闸、漏保跳闸。"""
    nodes = flow_nodes([
        ("q0", "灯不亮 / 跳闸", "start"),
        ("q1", "全屋都不亮？", "decision"),
        ("a1", "查总开关、总保险丝\n是否停电", "box"),
        ("e1", "全屋停电类故障", "end"),
        ("q2", "只有一盏灯不亮？", "decision"),
        ("a2", "查灯泡、灯座、\n该支路是否断路", "box"),
        ("e2", "单灯支路故障", "end"),
        ("q3", "一合开关就跳闸？", "decision"),
        ("a3", "该支路短路：\n查火线零线是否碰线", "box"),
        ("e3", "支路短路", "end"),
        ("q4", "漏电保护器跳闸？", "decision"),
        ("a4", "某处漏电：\n查火线/零线对地漏电", "box"),
        ("e4", "漏电故障", "end"),
        ("a5", "灯忽明忽暗：\n查接触不良、电压不稳", "box"),
        ("e5", "接触不良 / 电压不稳", "end"),
    ])
    edges = [
        ("q0", "q1"),
        ("q1", "a1", "是"),
        ("a1", "e1"),
        ("q1", "q2", "否"),
        ("q2", "a2", "是"),
        ("a2", "e2"),
        ("q2", "q3", "否"),
        ("q3", "a3", "是"),
        ("a3", "e3"),
        ("q3", "q4", "否"),
        ("q4", "a4", "是"),
        ("a4", "e4"),
        ("q4", "a5", "否"),
        ("a5", "e5"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.5", "nodesep": "0.35"})
    return save_dot(dot, "1.10", "fault-flow", output_dir)
