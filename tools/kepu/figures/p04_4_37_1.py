"""4.37.1 SRAM 可靠性：6T 单元拓扑与 Vmin 良率分布。"""

from pathlib import Path

import math

import numpy as np

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_dot,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)
from primitives import GREEN, GREY, ORANGE, SKY, arrow, panel_grid, save, timing

CHAPTERS = ["4.37.1"]


def _sram_cell(output_dir: Path | None) -> Path:
    """6T SRAM 单元：两个交叉耦合反相器 + 两个传输管。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=10)

    d = schemdraw.Drawing()
    d.config(unit=1.35)

    # 左右两个反相器：PMOS 上拉 + NMOS 下拉
    for x in (4.0, 8.0):
        d += elm.PMos(theta=0).at((x, 7.2))
        d += elm.NMos(theta=0).at((x, 5.4))

    # 栅极竖线
    d += elm.Line().at((3.167, 6.7)).to((3.167, 4.233))
    d += elm.Line().at((7.167, 6.7)).to((7.167, 4.233))

    # 交叉耦合：用灰色虚线表示“栅极接对侧输出”
    d += elm.Line().at((3.167, 5.9)).to((8.0, 5.4)).color("#777777").linestyle("--")
    d += elm.Line().at((7.167, 5.9)).to((4.0, 5.4)).color("#777777").linestyle("--")

    # 输出节点 Q / QB
    d += elm.Dot().at((4.0, 5.4))
    d += elm.Dot().at((8.0, 5.4))
    d += elm.Label().at((4.45, 6.15)).label("Q")
    d += elm.Label().at((8.45, 6.15)).label("$\\overline{Q}$")
    d += elm.Label().at((6.0, 4.85)).label("交叉耦合")

    # 电源与地
    d += elm.Line().at((4.0, 7.2)).up().length(0.45)
    d += elm.Label().at((4.0, 7.9)).label("VDD")
    d += elm.Line().at((8.0, 7.2)).up().length(0.45)
    d += elm.Label().at((8.0, 7.9)).label("VDD")
    d += elm.Line().at((4.0, 3.733)).down().length(0.35)
    d += elm.Line().at((8.0, 3.733)).down().length(0.35)
    d += elm.Line().at((4.0, 3.383)).to((8.0, 3.383))
    d += elm.Line().at((6.0, 3.383)).down().length(0.35)
    d += elm.Line().at((5.6, 3.033)).to((6.4, 3.033))
    d += elm.Line().at((5.75, 2.883)).to((6.25, 2.883))
    d += elm.Line().at((5.9, 2.733)).to((6.1, 2.733))
    d += elm.Label().at((6.0, 2.42)).label("GND")

    # 传输管：PG1 接 BL 与 Q，PG2 接 QB 与 BLB
    d += elm.NMos(theta=270).at((2.6, 5.4))
    d += elm.Line().at((1.93, 5.4)).left().to((0.8, 5.4))
    d += elm.Label().at((0.55, 5.7)).label("BL")
    d += elm.Line().at((2.6, 5.4)).right().to((4.0, 5.4))

    d += elm.NMos(theta=270).at((9.4, 5.4))
    d += elm.Line().at((8.73, 5.4)).left().to((8.0, 5.4))
    d += elm.Line().at((9.4, 5.4)).right().to((10.5, 5.4))
    d += elm.Label().at((10.75, 5.7)).label("BLB")

    # 字线 WL：两个传输管栅极共线
    d += elm.Line().at((2.43, 6.23)).left().to((1.5, 6.23))
    d += elm.Line().at((1.5, 6.23)).up().to((1.5, 8.7))
    d += elm.Line().at((1.5, 8.7)).right().to((10.1, 8.7))
    d += elm.Line().at((10.1, 8.7)).down().to((10.1, 6.23))
    d += elm.Line().at((10.1, 6.23)).left().to((9.23, 6.23))
    d += elm.Label().at((5.8, 8.98)).label("WL（字线）")

    # 器件与端口标注
    d += elm.Label().at((4.35, 6.85)).label("PU1")
    d += elm.Label().at((4.35, 4.65)).label("PD1")
    d += elm.Label().at((8.35, 6.85)).label("PU2")
    d += elm.Label().at((8.35, 4.65)).label("PD2")
    d += elm.Label().at((2.6, 4.35)).label("PG1")
    d += elm.Label().at((9.4, 4.35)).label("PG2")
    d += elm.Label().at((6.0, 0.55)).label("6T 单元：两个反相器锁存，两个传输管接入位线")
    return save_schemdraw(d, "4.37.1", "sram-6t-cell", output_dir)


def _vmin_yield(output_dir: Path | None) -> Path:
    """Vmin 分布与良率尾部：辅助技术把分布左移，尾部面积缩小。"""
    plt = setup_matplotlib()

    vmin = np.linspace(0.35, 1.05, 1000)
    sigma = 0.018
    pdf = np.exp(-0.5 * ((vmin - 0.70) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))
    pdf_assist = np.exp(-0.5 * ((vmin - 0.64) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))

    vdd = 0.75

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.plot(vmin, pdf, color=PRIMARY, label="无辅助技术")
    ax.plot(vmin, pdf_assist, color=ACCENT, label="负位线/字线下冲")
    ax.fill_between(vmin, pdf, where=vmin > vdd, color=SECONDARY, alpha=0.25)
    ax.axvline(vdd, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax.text(vdd + 0.01, 18.0, "目标工作电压\n$V_{DD}=0.75$ V", fontsize=9, color="#555555")

    tail = 1 - 0.5 * (1 + math.erf((vdd - 0.70) / (sigma * math.sqrt(2))))
    tail_assist = 1 - 0.5 * (1 + math.erf((vdd - 0.64) / (sigma * math.sqrt(2))))
    ax.annotate(
        f"失效尾部\n{tail:.1e} → {tail_assist:.1e}",
        xy=(0.84, 0.25),
        xytext=(0.86, 10.0),
        fontsize=9,
        color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.1},
    )

    ax.set_xlabel("最小工作电压 $V_{min}$ (V)")
    ax.set_ylabel("单元概率密度")
    ax.set_title("SRAM 良率由 Vmin 分布的尾部决定：辅助技术把尾部整体左移")
    ax.set_xlim(0.4, 1.02)
    ax.set_ylim(0, 25.5)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.37.1", "vmin-yield-tail", output_dir)


# ---------------------------------------------------------------------------
# 科普化整改：辅助技术、冗余修复、寄存器文件与存储器编译器
# ---------------------------------------------------------------------------


def _assist_waveforms(output_dir: Path | None) -> Path:
    """1.3 三种辅助偏置波形：负位线写入、字线下冲、读时 VDD 塌陷。"""
    fig, axes = panel_grid(3, ncols=1, width=7.8, height=2.45)

    def lane_y(k: int, v: float, lo: float, hi: float) -> float:
        return -k - 0.38 + 0.76 * (v - lo) / (hi - lo)

    # (a) 负位线写入：写周期把 BL 拉到 -0.1 V
    bl = lambda t: np.interp(t, [0, 0.85, 1.0, 1.9, 2.05, 3.0], [0.8, 0.8, -0.1, -0.1, 0.8, 0.8])
    blb = lambda t: np.full_like(t, 0.8)
    rows = [
        {"name": "WL", "kind": "levels", "levels": [(0, 0.5, 0), (0.5, 2.0, 1), (2.0, 3.0, 0)]},
        {"name": "BL", "kind": "analog", "fn": bl, "ylim": (-0.15, 0.85), "color": SECONDARY},
        {"name": "BLB", "kind": "analog", "fn": blb, "ylim": (-0.15, 0.85), "color": PRIMARY},
    ]
    timing(axes[0], rows, t_max=3.0, phases=[(0.5, 2.0, "写周期")])
    axes[0].set_xlim(0, 4.9)
    axes[0].set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    axes[0].text(3.08, 0.36, "0 V $\\to$ 0.8 V", fontsize=8.2, color=PRIMARY, va="center")
    axes[0].text(3.08, lane_y(1, 0.8, -0.15, 0.85), "预充 0.8 V", fontsize=8.2, color=PRIMARY, va="center")
    axes[0].text(3.08, lane_y(1, -0.1, -0.15, 0.85), "写 0 拉到 -0.1 V", fontsize=8.2, color=SECONDARY, va="center")
    axes[0].text(3.08, lane_y(2, 0.8, -0.15, 0.85), "保持 0.8 V", fontsize=8.2, color=PRIMARY, va="center")
    axes[0].set_title("(a) 负位线写入：BL 比地还低 0.1 V，写裕量增加 $|\\Delta V_{BL,neg}|$", fontsize=10)

    # (b) 字线下冲：WL 先下冲到 -50 mV 再拉高
    def wl_under(t):
        return np.interp(t, [0, 0.45, 0.55, 0.8, 1.85, 2.05, 3.0], [0, 0, -0.05, 0.8, 0.8, 0, 0])

    def i_access(t):
        return np.clip(wl_under(t) - 0.3, 0, None) ** 2

    rows = [
        {"name": "WL", "kind": "analog", "fn": wl_under, "ylim": (-0.1, 0.85), "color": PRIMARY},
        {"name": "$I_{access}$", "kind": "analog", "fn": i_access, "ylim": (0, 0.35), "color": SECONDARY},
    ]
    timing(axes[1], rows, t_max=3.0, phases=[(0.55, 1.9, "访问窗口")])
    axes[1].set_xlim(0, 4.9)
    axes[1].set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    axes[1].text(3.08, lane_y(0, 0.8, -0.1, 0.85), "激活 0.8 V", fontsize=8.2, color=PRIMARY, va="center")
    axes[1].text(3.08, lane_y(0, -0.05, -0.1, 0.85), "下冲 -50 mV", fontsize=8.2, color=ORANGE, va="center")
    axes[1].text(3.08, lane_y(1, 0.2, 0, 0.35), "过驱动 +50 mV\n电流约 +21%", fontsize=7.9, color=SECONDARY, va="center")
    axes[1].set_title("(b) 字线下冲：WL 先下冲到 -50 mV 再拉高，$I_{access} \\propto (V_{WL}-V_{th})^2$", fontsize=10)

    # (c) 读时 VDD 塌陷：读前降、读后恢复
    vdd = lambda t: np.interp(t, [0, 0.65, 0.8, 1.95, 2.1, 3.0], [0.8, 0.8, 0.72, 0.72, 0.8, 0.8])
    rows = [
        {"name": "WL", "kind": "levels", "levels": [(0, 0.75, 0), (0.75, 1.95, 1), (1.95, 3.0, 0)]},
        {"name": "$V_{DD,array}$", "kind": "analog", "fn": vdd, "ylim": (0.7, 0.82), "color": SECONDARY},
    ]
    timing(axes[2], rows, t_max=3.0, phases=[(0.75, 1.95, "读周期")])
    axes[2].set_xlim(0, 4.9)
    axes[2].set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    axes[2].text(3.08, lane_y(1, 0.8, 0.7, 0.82), "读前 0.80 V", fontsize=8.2, color=PRIMARY, va="center")
    axes[2].text(3.08, lane_y(1, 0.72, 0.7, 0.82), "读中 0.72 V", fontsize=8.2, color=SECONDARY, va="center")
    axes[2].set_title("(c) 读时 VDD 塌陷：读前降 $\\Delta V_{read}$=0.08 V，读后恢复，减小读干扰", fontsize=10)
    return save(fig, "4.37.1", "assist-waveforms", output_dir)


def _redundancy_repair(output_dir: Path | None) -> Path:
    """1.4 冗余修复：带备用行/列的阵列、失效单元、熔丝盒与重定向译码。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=9.4, height=6.3)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 9.5)
    ax.set_aspect("equal")
    ax.axis("off")

    w, h = 0.9, 0.68
    x0, y0 = 2.6, 3.0
    ncol, nrow = 6, 5
    for r in range(nrow):
        for c in range(ncol):
            ax.add_patch(mp.Rectangle((x0 + c * w, y0 + r * h), w, h, facecolor="#EAF2F8",
                                      edgecolor=PRIMARY, lw=0.8))
    y_sp = y0 + nrow * h + 0.25
    for c in range(ncol):
        ax.add_patch(mp.Rectangle((x0 + c * w, y_sp), w, h, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    x_sp = x0 + ncol * w + 0.25
    for r in range(nrow):
        ax.add_patch(mp.Rectangle((x_sp, y0 + r * h), w, h, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))

    # 失效单元：行 2、列 3（从 0 数）
    fx, fy = x0 + 3 * w, y0 + 2 * h
    ax.add_patch(mp.Rectangle((fx, fy), w, h, facecolor="#FDECEA", edgecolor=SECONDARY, lw=1.8))
    ax.text(fx + w / 2, fy + h / 2, "失效", ha="center", va="center", fontsize=7, color=SECONDARY)
    ax.add_patch(mp.Rectangle((fx, y_sp), w, h, facecolor="#FDE3C0", edgecolor=SECONDARY, lw=1.6, linestyle="--"))
    ax.text(fx + w / 2, y_sp + h / 2, "顶替", ha="center", va="center", fontsize=7, color=SECONDARY)
    ax.annotate("", xy=(fx - 0.05, y_sp + 0.02), xytext=(fx - 0.05, fy + h / 2),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2, ls="--",
                                connectionstyle="arc3,rad=-0.25"))
    ax.text(fx - 0.55, (fy + y_sp) / 2, "重定向", rotation=90, ha="center", va="center", fontsize=8,
            color=SECONDARY, bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))

    def box(x, y, ww, hh, text, fc="#EAF2F8", ec=PRIMARY, fs=8.6, lw=1.2):
        ax.add_patch(mp.Rectangle((x, y), ww, hh, facecolor=fc, edgecolor=ec, lw=lw))
        ax.text(x + ww / 2, y + hh / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    box(0.4, y0, 1.7, nrow * h, "行译码器\n（驱动字线 WL）")
    box(0.4, y_sp, 1.7, h, "冗余行译码", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    box(x0, 1.55, ncol * w, 0.8, "列译码器 / 列选择（BL、BLB 多路选择）", fs=8.4)
    box(x_sp, 1.55, 1.9, 0.8, "冗余列译码", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    box(0.4, 7.95, 1.7, 0.85, "熔丝 / 反熔丝盒\n记录失效行/列地址", fc="#F4F4F4", ec=GREY, fs=8.0)

    arrow(ax, (2.1, 4.7), (2.6, 4.7), color=PRIMARY, lw=1.1)
    arrow(ax, (2.1, y_sp + h / 2), (2.6, y_sp + h / 2), color=ORANGE, lw=1.1)
    arrow(ax, (5.3, 2.35), (5.3, 3.0), color=PRIMARY, lw=1.1)
    arrow(ax, (8.7, 2.35), (8.7, 3.0), color=ORANGE, lw=1.1)
    arrow(ax, (1.25, 7.95), (1.25, y_sp + h), color=GREY, lw=1.1)
    ax.plot([2.1, 10.9, 10.9, 10.35], [8.375, 8.375, 1.95, 1.95], color=GREY, lw=1.0, ls="--")
    arrow(ax, (10.5, 1.95), (10.15, 1.95), color=GREY, lw=1.1)

    ax.text(x0 + ncol * w / 2, 7.6, "备用行（Redundant WL）", ha="center", va="center",
            fontsize=8.5, color=ORANGE)
    ax.text(9.55, y0 + nrow * h / 2, "备用列（Redundant BL）", ha="center", va="center",
            fontsize=8.5, color=ORANGE, rotation=90)
    ax.text(5.6, 9.12, "红框 = 失效单元；橙色 = 备用行/列；虚线 = 重定向路径",
            ha="center", va="center", fontsize=8.5, color="#555555")
    ax.text(5.0, 1.0, "修复流程：测试发现失效 $\\to$ 编程熔丝记录地址 $\\to$ 访问时自动重定向到备用行/列",
            ha="center", va="center", fontsize=8.6, color="#333333")
    ax.text(5.0, 0.45, "典型冗余度：2%-5% 的额外行/列；行冗余 + 列冗余 = 混合冗余，修复效率最高",
            ha="center", va="center", fontsize=8.6, color="#333333")
    ax.set_title("冗余修复：用备用行/列替换失效行/列，把良率从缺陷手里抢回来", fontsize=11)
    return save(fig, "4.37.1", "redundancy-repair", output_dir)


def _regfile_structure(output_dir: Path | None) -> Path:
    """2.1 寄存器文件基本结构：地址译码、阵列、读/写端口与数据。"""
    dot = r"""
digraph regfile {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.6;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.08", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75, fontsize=9];

  raddr [label="读地址 1 / 2", fillcolor="#F4F4F4", color="#999999"];
  waddr [label="写地址", fillcolor="#F4F4F4", color="#999999"];
  wdata [label="写数据", fillcolor="#F4F4F4", color="#999999"];
  dec   [label="地址译码器\n选中目标字线"];
  arr   [label="寄存器阵列\n字宽 32/64 位、字深 32/64/128", fillcolor="#FFF4E0", color="#D55E00"];
  wport [label="写端口\n写驱动 + 写位线"];
  rport [label="读端口 1 / 2\n读出放大 + 读位线"];
  rdata [label="读数据 1 / 2", fillcolor="#E8F5EE", color="#009E73"];

  raddr -> dec;
  waddr -> dec;
  dec -> arr;
  wdata -> wport;
  wport -> arr [label="写"];
  arr -> rport [label="读"];
  rport -> rdata;
}
"""
    return save_dot(dot, "4.37.1", "regfile-structure", output_dir)


def _multiport_regfile(output_dir: Path | None) -> Path:
    """2.2 多端口寄存器文件：2R1W 端口示意与端口数-面积关系。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")

    def box(x, y, ww, hh, text, fc="#EAF2F8", ec=PRIMARY, fs=8.4):
        ax1.add_patch(mp.Rectangle((x, y), ww, hh, facecolor=fc, edgecolor=ec, lw=1.2))
        ax1.text(x + ww / 2, y + hh / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    box(0.3, 2.35, 2.1, 1.3, "写端口\nWWL / WBL / WBLB", fc="#FFF4E0", ec=ORANGE, fs=7.3)
    box(3.4, 1.9, 2.6, 2.2, "存储节点\nQ / QB\n（交叉耦合反相器）", fs=8.2)
    box(7.0, 3.65, 2.7, 1.1, "读端口 1\nRWL1 / RBL1", fc="#E8F5EE", ec=GREEN, fs=8.0)
    box(7.0, 1.25, 2.7, 1.1, "读端口 2\nRWL2 / RBL2", fc="#E8F5EE", ec=GREEN, fs=8.0)

    arrow(ax1, (2.4, 3.0), (3.4, 3.0), color=ORANGE, lw=1.4)
    arrow(ax1, (6.0, 3.5), (7.0, 4.2), color=GREEN, lw=1.4)
    arrow(ax1, (6.0, 2.5), (7.0, 1.8), color=GREEN, lw=1.4)
    ax1.text(5.0, 0.72, "每个端口一套独立字线/位线\n2R1W：2 条读字线 + 1 条写字线，单元 8T/10T",
             ha="center", va="center", fontsize=8.3, color="#333333")
    ax1.set_title("2R1W 多端口单元：读、写各走各的线", fontsize=10)

    ports = np.array([1, 2, 3, 4])
    area = np.array([1.0, 1.75, 2.5, 3.25])
    cells = ["6T", "8T", "10T", "12T"]
    ax2.bar(ports, area, width=0.55, color=[PRIMARY, ORANGE, ORANGE, ORANGE], alpha=0.85)
    for p, a, c in zip(ports, area, cells):
        ax2.text(p, a + 0.08, "%s\n%.2f" % (c, a), ha="center", va="bottom", fontsize=8.3, color="#333333")
    ax2.set_xticks(ports)
    ax2.set_xticklabels(["1R1W", "2R1W", "3 端口", "4 端口"], fontsize=8.8)
    ax2.set_ylim(0, 4.3)
    ax2.set_xlabel("端口数 $N_{ports}$")
    ax2.set_ylabel("相对面积（1R1W = 1）")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("面积随端口数近似线性增长", fontsize=10)
    return save(fig, "4.37.1", "multiport-regfile", output_dir)


def _regfile_vs_sram(output_dir: Path | None) -> Path:
    """2.3 寄存器文件与 SRAM 并排对比：阵列规模、端口数与位线长度。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.4)

    def cell_grid(ax, x0, y0, nr, nc, w, h, fc, ec):
        for r in range(nr):
            for c in range(nc):
                ax.add_patch(mp.Rectangle((x0 + c * w, y0 + r * h), w, h, facecolor=fc, edgecolor=ec, lw=0.8))

    # 左：寄存器文件（小阵列、多端口）
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 8)
    ax1.axis("off")
    cell_grid(ax1, 2.8, 4.5, 2, 4, 1.15, 0.85, "#E8F5EE", GREEN)
    arrow(ax1, (1.5, 6.9), (2.9, 5.9), color=ORANGE, lw=1.4)
    ax1.text(0.3, 7.15, "写端口（1 套）\nWWL / WBL", fontsize=8.0, color=ORANGE)
    arrow(ax1, (5.2, 6.95), (5.2, 6.2), color=GREEN, lw=1.4)
    ax1.text(4.6, 7.15, "读端口 1", fontsize=8.0, color=GREEN)
    arrow(ax1, (6.9, 6.95), (6.9, 6.2), color=GREEN, lw=1.4)
    ax1.text(6.35, 7.15, "读端口 2", fontsize=8.0, color=GREEN)
    notes_left = [
        "单元：8T / 10T 多端口",
        "位线：短（阵列小）",
        "速度：<100 ps，关键路径",
        "面积效率：较低",
        "应用：处理器核心",
    ]
    for i, line in enumerate(notes_left):
        ax1.text(0.5, 3.75 - i * 0.62, line, fontsize=8.5, color="#333333", va="center")
    ax1.set_title("寄存器文件（Register File）", fontsize=10)

    # 右：SRAM（大阵列、单端口、长位线）
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.axis("off")
    cell_grid(ax2, 3.4, 3.9, 5, 5, 0.9, 0.55, "#EAF2F8", PRIMARY)
    ax2.add_patch(mp.Rectangle((1.2, 4.55), 1.4, 1.3, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax2.text(1.9, 5.2, "行译码器", ha="center", va="center", fontsize=8.2, color="#222222")
    arrow(ax2, (2.6, 5.2), (3.4, 5.2), color=PRIMARY, lw=1.1)
    ax2.add_patch(mp.Rectangle((3.9, 2.85), 3.6, 0.65, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(5.7, 3.175, "灵敏放大器 + 列选择", ha="center", va="center", fontsize=8.2, color="#222222")
    arrow(ax2, (5.65, 3.9), (5.65, 3.5), color=PRIMARY, lw=1.1)
    ax2.text(8.15, 5.2, "位线长\n$C_{BL}$ 大", fontsize=8.2, color=SECONDARY, va="center")
    notes_right = [
        "单元：6T 单端口",
        "位线：长（容量大）",
        "速度：1-5 ns，非关键路径",
        "面积效率：高",
        "应用：缓存（Cache）",
    ]
    for i, line in enumerate(notes_right):
        ax2.text(0.5, 2.25 - i * 0.5, line, fontsize=8.3, color="#333333", va="center")
    ax2.set_title("SRAM（静态随机存储器）", fontsize=10)
    return save(fig, "4.37.1", "regfile-vs-sram", output_dir)


def _compiler_concept(output_dir: Path | None) -> Path:
    """3.1 存储器编译器：参数输入 -> 编译器 -> 四类交付文件。"""
    dot = r"""
digraph compiler {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.75;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.08", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75, fontsize=9];

  subgraph cluster_in {
    label="输入参数";
    style="dashed";
    color="#999999";
    fontsize=10;
    p1 [label="字宽（Word Width）", fillcolor="#F4F4F4", color="#999999"];
    p2 [label="字深（Word Depth）", fillcolor="#F4F4F4", color="#999999"];
    p3 [label="端口数（Number of Ports）", fillcolor="#F4F4F4", color="#999999"];
    p4 [label="位宽（Bit Width）", fillcolor="#F4F4F4", color="#999999"];
  }
  comp [label="存储器编译器\n参数验证 + 阵列组织\n版图自动生成", fillcolor="#FFF4E0", color="#D55E00", penwidth=1.6];

  subgraph cluster_out {
    label="输出结果";
    style="dashed";
    color="#999999";
    fontsize=10;
    o1 [label="GDSII 版图", fillcolor="#E8F5EE", color="#009E73"];
    o2 [label="LEF 物理抽象", fillcolor="#E8F5EE", color="#009E73"];
    o3 [label="Liberty 时序模型", fillcolor="#E8F5EE", color="#009E73"];
    o4 [label="SPICE 仿真模型", fillcolor="#E8F5EE", color="#009E73"];
  }
  p1 -> comp; p2 -> comp; p3 -> comp; p4 -> comp;
  comp -> o1; comp -> o2; comp -> o3; comp -> o4;
}
"""
    return save_dot(dot, "4.37.1", "compiler-concept", output_dir)


def _compiler_flow(output_dir: Path | None) -> Path:
    """3.3 编译器自动化生成流程：五步与每步产出。"""
    dot = r"""
digraph flow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.09", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75, fontsize=9];

  s1 [label="1 参数验证\n检查参数合法性、计算阵列组织"];
  s2 [label="2 阵列布局\n放置存储单元、布 WL/BL"];
  s3 [label="3 外围电路\n解码器、灵敏放大器、电源/地"];
  s4 [label="4 物理验证\nDRC 设计规则 / LVS 一致性", fillcolor="#FFF4E0", color="#D55E00"];
  s5 [label="5 模型提取\n时序仿真、功耗分析、面积统计"];
  out [label="交付：GDSII / LEF\nLiberty / SPICE", fillcolor="#E8F5EE", color="#009E73"];

  s1 -> s2 [label="阵列组织方案"];
  s2 -> s3 [label="阵列版图"];
  s3 -> s4 [label="完整版图"];
  s4 -> s5 [label="通过签核的版图"];
  s5 -> out [label="模型与报告"];
}
"""
    return save_dot(dot, "4.37.1", "compiler-flow", output_dir)


def _compiler_scaling(output_dir: Path | None) -> Path:
    """3.4 访问延迟与面积随字深（行数）的变化；面积按 A_cell=0.15 um^2、字宽 64 位估算。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9)

    rows = np.logspace(np.log10(32), np.log10(4096), 200)
    t0, k = 0.25, 1.65 / 4096
    ax1.semilogx(rows, t0 + k * rows, color=PRIMARY, lw=1.9, label="基准 $I_{drive}$")
    ax1.semilogx(rows, t0 + k * rows / 2, color=ACCENT, lw=1.9, ls="--", label="$I_{drive}$ 加倍")
    for r, lab, off in ((32, "32 行：0.26 ns", (6, 16)), (1024, "1024 行：0.66 ns", (-12, 14)),
                        (4096, "4096 行：1.90 ns", (-78, -20))):
        tt = t0 + k * r
        ax1.plot([r], [tt], "o", color=PRIMARY, ms=5)
        ax1.annotate(lab, xy=(r, tt), xytext=off, textcoords="offset points", fontsize=8.5, color=PRIMARY)
    ax1.text(70, 1.25, "$C_{BL} \\propto N_{rows}$\n位线越长，电容越大", fontsize=8.4, color=SECONDARY)
    ax1.set_xlabel("字深（行数 $N_{rows}$，对数刻度）")
    ax1.set_ylabel("访问延迟 (ns)")
    ax1.set_ylim(0, 2.1)
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax1.set_title("行数越多，位线越长、$C_{BL}$ 越大，读得越慢", fontsize=10)

    depths = np.array([64, 256, 1024, 4096])
    bits = depths * 64
    a_array = bits * 0.15
    a_peri = 0.25 * a_array + 200
    a_route = 0.10 * a_array
    x = np.arange(len(depths))
    ax2.bar(x, a_array, width=0.55, color=PRIMARY, label="阵列 $A_{array}$")
    ax2.bar(x, a_peri, width=0.55, bottom=a_array, color=ORANGE, label="外围 $A_{periphery}$")
    ax2.bar(x, a_route, width=0.55, bottom=a_array + a_peri, color=SKY, label="走线 $A_{routing}$")
    for xi, tot in zip(x, a_array + a_peri + a_route):
        ax2.text(xi, tot + 1400, "%d" % round(tot), ha="center", fontsize=8, color="#333333")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["64 行\n(4 kbit)", "256 行\n(16 kbit)", "1024 行\n(64 kbit)", "4096 行\n(256 kbit)"],
                        fontsize=8.0)
    ax2.set_xlabel("字深（行数，字宽 64 位）")
    ax2.set_ylabel("面积 ($\\mu$m$^2$)")
    ax2.set_ylim(0, 62000)
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("面积 = 阵列 + 外围 + 走线（$A_{cell}$=0.15 $\\mu$m$^2$）", fontsize=10)
    return save(fig, "4.37.1", "compiler-scaling", output_dir)


def _defect_yield_example(output_dir: Path | None) -> Path:
    """算一遍：p=1e-8/bit、N=1e6 bit、可修 2 个时的良率与失效率。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9)

    lam = np.linspace(0, 0.12, 400)
    y0 = np.exp(-lam)
    y2 = np.exp(-lam) * (1 + lam + lam ** 2 / 2)
    ax1.plot(lam, 100 * y0, color=SECONDARY, lw=1.9, label="无修复：$P(0)=e^{-\\lambda}$")
    ax1.plot(lam, 100 * y2, color=ACCENT, lw=1.9, label="可修 2 个：$P(\\leq 2)$")
    for lv, lab0, lab2 in ((0.01, "$\\lambda$=0.01\n99.0%", "近 100%"), (0.1, "$\\lambda$=0.1\n90.5%", "99.985%")):
        y0v = 100 * np.exp(-lv)
        y2v = 100 * np.exp(-lv) * (1 + lv + lv ** 2 / 2)
        ax1.plot([lv], [y0v], "o", color=SECONDARY, ms=5)
        ax1.plot([lv], [y2v], "o", color=ACCENT, ms=5)
        ax1.axvline(lv, color=GREY, ls=":", lw=0.9)
        ax1.annotate(lab0, xy=(lv, y0v), xytext=(-10, -30), textcoords="offset points",
                     fontsize=8.2, color=SECONDARY)
        ax1.annotate(lab2, xy=(lv, y2v), xytext=(-22, 10), textcoords="offset points",
                     fontsize=8.2, color=ACCENT)
    ax1.set_xlim(0, 0.12)
    ax1.set_ylim(88, 101.8)
    ax1.set_xlabel("平均缺陷数 $\\lambda = N \\times p$")
    ax1.set_ylabel("良率 (%)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8.0)
    ax1.set_title("2 个备用把良率尾巴几乎抹平", fontsize=10)

    labels = ["$p=10^{-8}$\n无修复", "$p=10^{-8}$\n可修 2 个", "$p=10^{-7}$\n无修复", "$p=10^{-7}$\n可修 2 个"]
    fail = [1 - np.exp(-0.01), 1 - np.exp(-0.01) * (1 + 0.01 + 0.01 ** 2 / 2),
            1 - np.exp(-0.1), 1 - np.exp(-0.1) * (1 + 0.1 + 0.1 ** 2 / 2)]
    colors = [SECONDARY, ACCENT, SECONDARY, ACCENT]
    ax2.bar(range(4), fail, width=0.55, color=colors, alpha=0.88)
    ax2.set_yscale("log")
    ax2.set_ylim(1e-8, 1)
    ax2.set_yticks([1e-8, 1e-6, 1e-4, 1e-2, 1])
    ax2.set_yticklabels(["1e-8", "1e-6", "1e-4", "1e-2", "1"])
    ax2.minorticks_off()
    for i, v in enumerate(fail):
        ax2.text(i, v * 1.9, "%.2e" % v, ha="center", fontsize=7.8, color="#333333")
    ax2.set_xticks(range(4))
    ax2.set_xticklabels(labels, fontsize=8.0)
    ax2.set_ylabel("失效率（对数刻度）")
    ax2.grid(True, axis="y", which="both", ls="--")
    ax2.set_title("冗余把失效率压低 4 个数量级以上", fontsize=10)
    return save(fig, "4.37.1", "defect-yield-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _sram_cell(output_dir),
        _vmin_yield(output_dir),
        _assist_waveforms(output_dir),
        _redundancy_repair(output_dir),
        _regfile_structure(output_dir),
        _multiport_regfile(output_dir),
        _regfile_vs_sram(output_dir),
        _compiler_concept(output_dir),
        _compiler_flow(output_dir),
        _compiler_scaling(output_dir),
        _defect_yield_example(output_dir),
    ]
