"""4.52 数字设计签核与可制造性：签核证据链与 CDC 握手时序。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, panel_grid, save, timing

CHAPTERS = ["4.52"]

DOT = r"""
digraph signoff {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#444444", penwidth=1.0, arrowsize=0.65];

  ver  [label="设计版本\nRTL/网表 + 校验和", fillcolor="#FFF4E0", color="#D55E00"];
  env  [label="约束 / 库 / 规则\n模式与工艺角", fillcolor="#F5E6F0", color="#CC79A7"];

  subgraph cluster_checks {
    label="并行检查";
    fontsize=9;
    color="#BBBBBB";
    style="rounded,dashed";
    lint [label="Lint"];
    cdc  [label="CDC"];
    rdc  [label="RDC"];
    sta  [label="STA"];
    dfm  [label="DFM/DFY"];
  }

  wv   [label="例外审批\nwaiver + 责任人", fillcolor="#FDE8D7", color="#D55E00"];
  rep  [label="报告归档\n可复现证据", fillcolor="#E8F5EE", color="#009E73"];
  tape [label="流片候选", fillcolor="#F2F2F2", color="#777777"];

  ver -> env [label="固化"];
  env -> lint; env -> cdc; env -> rdc; env -> sta; env -> dfm;
  lint -> wv; cdc -> wv; rdc -> wv; sta -> wv; dfm -> wv;
  wv -> rep -> tape;
}
"""


def _chain(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.52", "signoff-chain", output_dir)


def _handshake(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    ax.set_xlim(0, 31)
    ax.set_ylim(0, 8.4)
    ax.axis("off")

    def wave(y, segments, label, color, height=0.55):
        for t0, t1, level in segments:
            ax.plot([t0, t1], [y + level * height] * 2, color=color, linewidth=2.0,
                    solid_capstyle="butt")
            if t1 < 30:
                ax.plot([t1, t1], [y, y + height], color=color, linewidth=1.2,
                        linestyle=":")
        ax.text(-0.6, y + height / 2, label, ha="right", va="center",
                fontsize=9, color=color)

    wave(7.2, [(0, 4, 0), (4, 24, 1), (24, 30, 0)], "req_s", SECONDARY)
    wave(6.1, [(0, 8, 0), (8, 26, 1), (26, 30, 0)], "sync1", PRIMARY)
    wave(5.0, [(0, 14, 0), (14, 27, 1), (27, 30, 0)], "req_d", PRIMARY)
    wave(3.9, [(0, 16, 0), (16, 28, 1), (28, 30, 0)], "ack_d", ACCENT)
    wave(2.8, [(0, 24, 0), (24, 30, 1)], "ack_s", ACCENT)

    ax.add_patch(
        plt.Rectangle((2, 1.02), 22, 0.42, facecolor="#FFF4E0", edgecolor=SECONDARY,
                      linewidth=1.2)
    )
    ax.text(13, 0.72, "data_s 保持有效", ha="center", fontsize=8.8, color=SECONDARY)

    for x, text in [(0, "0"), (5, "5"), (10, "10"), (15, "15"), (20, "20"),
                    (25, "25"), (30, "30")]:
        ax.text(x, 0.1, text, ha="center", fontsize=8, color="#777777")
    ax.text(15, -0.35, "时间 / ns（示意：源 100 MHz，目的 150 MHz）",
            ha="center", fontsize=9, color="#555555")

    ax.annotate("两级同步\n约 2 个目的时钟", xy=(8, 6.2), xytext=(9.2, 8.0),
                fontsize=8.2, color=PRIMARY,
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 0.9})
    ax.annotate("见到 ack 才撤 req", xy=(24, 7.3), xytext=(18.5, 8.0),
                fontsize=8.2, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9})

    return save_svg(fig, "4.52", "cdc-handshake", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.52）：Lint、同步器边界、FIFO、RDC、STA 盲区与 DFM
# ---------------------------------------------------------------------------


def _rbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=8.0, lw=1.1, color="#222222"):
    """圆角方框 + 居中标签（框图节点）。"""
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0,rounding_size=0.08",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color=color)


def _arrow(ax, p0, p1, color="#333333", lw=1.1, style="-|>"):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=10, color=color, lw=lw,
            shrinkA=0, shrinkB=0,
        )
    )


def _poly_arrow(ax, pts, color="#333333", lw=1.1):
    """折线箭头：前面画直线，最后一段带箭头。"""
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw)
    _arrow(ax, pts[-2], pts[-1], color=color, lw=lw)


def _lint_patterns(output_dir: Path | None) -> Path:
    """Lint 三类结构歧义：代码片段与综合后电路、告警并排对照。"""
    fig, axes = panel_grid(3, width=3.9, height=4.4)
    code_kw = dict(fontsize=7.4, family="monospace", va="top", ha="left", color="#222222", linespacing=1.5)

    # (a) 多驱动
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("多驱动：两处驱动同一信号", fontsize=9.5)
    ax.add_patch(Rectangle((0.25, 6.85), 9.5, 2.65, facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.9))
    ax.text(0.5, 9.35, "always_ff @(posedge clk)\n  q <= a;\nalways_ff @(posedge clk)\n  q <= b;", **code_kw)
    _rbox(ax, 0.7, 4.45, 2.2, 1.1, "FF1", fontsize=8.5)
    _rbox(ax, 0.7, 2.25, 2.2, 1.1, "FF2", fontsize=8.5)
    ax.text(0.35, 5.0, "a", fontsize=8, ha="center", va="center")
    ax.text(0.35, 2.8, "b", fontsize=8, ha="center", va="center")
    ax.plot([2.9, 5.6], [5.0, 5.0], color="#333333", lw=1.1)
    ax.plot([2.9, 5.6], [2.8, 2.8], color="#333333", lw=1.1)
    ax.plot([5.6, 5.6], [2.8, 5.0], color="#333333", lw=1.1)
    _arrow(ax, (5.6, 3.9), (7.4, 3.9), color=SECONDARY)
    ax.text(7.65, 3.9, "q", fontsize=9, va="center")
    ax.plot([5.35, 5.85], [3.65, 4.15], color=SECONDARY, lw=1.8)
    ax.plot([5.35, 5.85], [4.15, 3.65], color=SECONDARY, lw=1.8)
    ax.text(5.0, 1.35, "Lint：q 有多个驱动\n网表出现竞争或非预期三态", ha="center", va="center",
            fontsize=7.8, color=SECONDARY)

    # (b) 推断 latch
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("推断 latch：组合分支没写全", fontsize=9.5)
    ax.add_patch(Rectangle((0.25, 6.85), 9.5, 2.65, facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.9))
    ax.text(0.5, 9.35, "always_comb\n  if (en) q = d;\n  // no else: q holds", **code_kw)
    _rbox(ax, 2.6, 2.75, 3.4, 2.4, "LATCH\n透明锁存", fc="#FFF4E0", ec=ORANGE, fontsize=8.2)
    _arrow(ax, (0.7, 4.45), (2.6, 4.45), color=PRIMARY)
    ax.text(0.45, 4.65, "d", fontsize=8, color=PRIMARY, ha="center")
    _arrow(ax, (0.7, 3.25), (2.6, 3.25), color=SECONDARY)
    ax.text(0.4, 3.45, "en", fontsize=8, color=SECONDARY, ha="center")
    _arrow(ax, (6.0, 3.95), (7.8, 3.95), color=PRIMARY)
    ax.text(7.95, 3.95, "q", fontsize=9, va="center")
    ax.plot([6.8, 6.8, 1.55, 1.55], [3.95, 1.85, 1.85, 2.95], color=GREY, lw=1.0, ls="--")
    _arrow(ax, (1.55, 2.95), (2.6, 2.95), color=GREY, lw=1.0)
    ax.text(3.9, 2.3, "保持回路", ha="center", fontsize=7.2, color=GREY)
    ax.text(5.0, 0.8, "Lint：推断出 latch\n缺默认赋值 -> 意外保持状态", ha="center", va="center",
            fontsize=7.8, color=SECONDARY)

    # (c) 位宽截断
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("位宽截断：高位悄悄丢失", fontsize=9.5)
    ax.add_patch(Rectangle((0.25, 6.85), 9.5, 2.65, facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.9))
    ax.text(0.5, 9.35, "logic [7:0] sum;\nsum = a + b;\n// 9-bit result cut to 8", **code_kw)
    _rbox(ax, 2.0, 3.1, 2.9, 1.8, "加法器\n9 位结果", fontsize=8.2)
    _arrow(ax, (0.6, 4.4), (2.0, 4.4), color=PRIMARY)
    ax.text(0.35, 4.6, "a", fontsize=8, color=PRIMARY, ha="center")
    _arrow(ax, (0.6, 3.6), (2.0, 3.6), color=PRIMARY)
    ax.text(0.35, 3.8, "b", fontsize=8, color=PRIMARY, ha="center")
    _arrow(ax, (4.9, 4.0), (8.4, 4.0), color=PRIMARY)
    ax.text(8.55, 4.0, "sum[7:0]", fontsize=8, va="center")
    ax.plot([6.3, 6.3], [4.0, 5.4], color=SECONDARY, lw=1.2, ls="--")
    ax.plot([6.05, 6.55], [5.15, 5.65], color=SECONDARY, lw=1.6)
    ax.plot([6.05, 6.55], [5.65, 5.15], color=SECONDARY, lw=1.6)
    ax.text(6.3, 5.95, "bit[8] 被丢掉", ha="center", fontsize=7.6, color=SECONDARY)
    ax.text(5.0, 1.3, "Lint：位宽不匹配\n溢出位静默丢失", ha="center", va="center",
            fontsize=7.8, color=SECONDARY)

    return save(fig, "4.52", "s52-lint-patterns", output_dir)


def _sync_limits(output_dir: Path | None) -> Path:
    """双触发同步器的三类边界：短脉冲丢失、多位错位、级间组合逻辑；附 MTBF 曲线。"""
    fig, axes = panel_grid(4, ncols=2, width=4.7, height=3.0)

    # (a) 短脉冲丢失
    ax = axes[0]
    rows = [
        {"name": "dst_clk", "kind": "clk", "t0": 0, "t1": 6, "period": 1.0},
        {"name": "async_in", "kind": "levels",
         "levels": [(0, 1.65, 0), (1.65, 1.9, 1), (1.9, 6, 0)], "color": SECONDARY},
        {"name": "sync_ff1", "kind": "levels", "levels": [(0, 6, 0)]},
        {"name": "sync_ff2", "kind": "levels", "levels": [(0, 6, 0)]},
    ]
    timing(ax, rows, t_max=6, marks=[(1.5, "采样沿"), (2.5, "采样沿")],
           phases=[(1.5, 2.5, "两沿之间")], lane_h=0.85, level=0.30)
    ax.set_title("短脉冲：没被采到，加级也丢失", fontsize=9.5)

    # (b) 多位总线错位
    ax = axes[1]
    rows = [
        {"name": "dst_clk", "kind": "clk", "t0": 0, "t1": 5, "period": 1.0},
        {"name": "src_b1", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1)], "color": GREY},
        {"name": "src_b0", "kind": "levels", "levels": [(0, 1, 1), (1, 5, 0)], "color": GREY},
        {"name": "dst_b1", "kind": "levels", "levels": [(0, 3, 0), (3, 5, 1)], "color": PRIMARY},
        {"name": "dst_b0", "kind": "levels", "levels": [(0, 2, 1), (2, 5, 0)], "color": SECONDARY},
    ]
    timing(ax, rows, t_max=5, marks=[(2.5, "采样沿")], phases=[(2, 3, "拼出 00")],
           lane_h=0.72, level=0.26)
    ax.set_title("多位总线：各位不同拍到达，拼出错值", fontsize=9.5)

    # (c) 同步级间组合逻辑
    ax = axes[2]
    ax.set_xlim(0.2, 9.8)
    ax.set_ylim(0.2, 6.8)
    ax.axis("off")
    ax.set_title("级间插组合逻辑：解析时间被压缩", fontsize=9.5)
    _rbox(ax, 0.6, 4.9, 1.7, 1.0, "FF1", fontsize=8.2)
    _rbox(ax, 3.5, 4.9, 2.6, 1.0, "组合逻辑", fc="#FFF4E0", ec=ORANGE, fontsize=8.2)
    _rbox(ax, 7.7, 4.9, 1.7, 1.0, "FF2", fontsize=8.2)
    _arrow(ax, (2.3, 5.4), (3.5, 5.4))
    _arrow(ax, (6.1, 5.4), (7.7, 5.4))
    ax.axvline(8.55, color=SECONDARY, ls="--", lw=1.0)
    ax.text(8.55, 6.35, "FF2 采样沿", ha="center", fontsize=7.4, color=SECONDARY)
    ax.axhspan(2.55, 2.88, color="#EEEEEE", lw=0)
    ax.text(0.45, 2.66, "不确定区", fontsize=6.8, color=GREY)
    xs = np.linspace(0.6, 9.6, 400)
    y1 = np.where(xs >= 1.0, 2.3 + 0.8 * (1 - np.exp(-(xs - 1.0) / 1.2)), 2.3)
    y2 = np.where(xs >= 3.8, 2.3 + 0.8 * (1 - np.exp(-(xs - 3.8) / 4.5)), 2.3)
    ax.plot(xs, y1, color=PRIMARY, lw=1.6)
    ax.plot(xs, y2, color=ORANGE, lw=1.6)
    ax.text(1.1, 3.35, "FF1 输出：很快解析", fontsize=7.2, color=PRIMARY)
    ax.text(3.3, 1.75, "经组合逻辑：延迟后才到 FF2", fontsize=7.2, color=ORANGE)
    ys = np.interp(8.55, xs, y2)
    ax.plot([8.55], [ys], "o", color=SECONDARY, ms=4)
    ax.annotate("采样时还在不确定区", xy=(8.55, ys), xytext=(5.4, 1.15),
                fontsize=7.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))

    # (d) MTBF 随解析时间指数增长
    ax = axes[3]
    tr = np.linspace(0, 12, 200)
    ax.plot(tr, np.log10(np.exp(tr)), color=PRIMARY, lw=1.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.set_xlabel(r"解析时间 $T_r/\tau$")
    ax.set_ylabel("相对 MTBF（log10）")
    ax.grid(True, ls="--")
    ax.set_title(r"MTBF：解析时间每多 1 个 $\tau$ 乘 e", fontsize=9.5)
    ax.plot([6], [np.log10(np.exp(6))], "o", color=SECONDARY, ms=5)
    ax.annotate("多等 1 个 tau\nMTBF 乘 2.72", xy=(6, np.log10(np.exp(6))), xytext=(0.8, 4.1),
                fontsize=7.6, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.text(0.3, 5.55, r"$e^{T_r/\tau}/(K f_c f_d)$", fontsize=8.5, color="#333333")
    ax.text(0.3, 0.25, "f_c、f_d 增大：整条线下移", fontsize=7.2, color="#555555")

    return save(fig, "4.52", "s52-sync-limits", output_dir)


def _reconvergence(output_dir: Path | None) -> Path:
    """Reconvergence：独立同步使 valid 与 data 错位；握手或 FIFO 后对齐。"""
    fig, axes = panel_grid(2, ncols=1, width=8.6, height=2.6)

    rows_top = [
        {"name": "dst_clk", "kind": "clk", "t0": 0, "t1": 7, "period": 1.0},
        {"name": "valid_d", "kind": "levels", "levels": [(0, 2.5, 0), (2.5, 7, 1)], "color": PRIMARY},
        {"name": "data_d", "kind": "levels", "levels": [(0, 4.2, 0), (4.2, 7, 1)], "color": SECONDARY},
    ]
    timing(axes[0], rows_top, t_max=7, marks=[(3.5, "采样到旧值")],
           phases=[(2.5, 4.2, "错位窗口")], lane_h=0.9, level=0.30)
    axes[0].set_title("各自独立同步：valid 先到、data 后到，目的域采到旧值", fontsize=9.5)

    rows_bot = [
        {"name": "dst_clk", "kind": "clk", "t0": 0, "t1": 7, "period": 1.0},
        {"name": "data_d", "kind": "levels", "levels": [(0, 2.0, 0), (2.0, 7, 1)], "color": SECONDARY},
        {"name": "valid_d", "kind": "levels", "levels": [(0, 3.0, 0), (3.0, 7, 1)], "color": PRIMARY},
    ]
    timing(axes[1], rows_bot, t_max=7, marks=[(3.5, "采样到新值")],
           phases=[(2.0, 3.0, "先稳后报")], lane_h=0.9, level=0.30)
    axes[1].set_title("握手或异步 FIFO：data 先稳定，valid 后到，采到新值", fontsize=9.5)

    return save(fig, "4.52", "s52-reconvergence-mismatch", output_dir)


def _gray_fifo(output_dir: Path | None) -> Path:
    """Gray 指针相邻只变一位；异步 FIFO 双向同步与空满判据结构。"""
    fig, axes = panel_grid(2, width=4.4, height=4.0, width_ratios=[1.0, 1.6])

    # 左：二进制 vs Gray 翻转位数
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.set_title("指针 7 变 8：二进制翻 4 位，Gray 只翻 1 位", fontsize=9.0)

    def cells(x0, y0, bits, changed):
        for i, (b, ch) in enumerate(zip(bits, changed)):
            x = x0 + i * 0.86
            fc = "#FDE8D7" if ch else "#EAF2F8"
            ec = ORANGE if ch else PRIMARY
            ax.add_patch(Rectangle((x, y0), 0.78, 0.82, facecolor=fc, edgecolor=ec, lw=1.4 if ch else 1.0))
            ax.text(x + 0.39, y0 + 0.41, b, ha="center", va="center", fontsize=10, family="monospace")

    ax.text(0.4, 6.7, "二进制：7 -> 8", fontsize=8.5, color="#333333")
    cells(0.4, 5.35, "0111", [True] * 4)
    ax.text(4.05, 5.76, "->", fontsize=11, ha="center", va="center", color="#333333")
    cells(4.75, 5.35, "1000", [True] * 4)
    ax.text(0.4, 4.72, "4 位同时翻转：跨域采样可能采到中间值", fontsize=7.4, color=SECONDARY)

    ax.text(0.4, 3.5, "Gray 码：7 -> 8", fontsize=8.5, color="#333333")
    cells(0.4, 2.15, "0100", [True, False, False, False])
    ax.text(4.05, 2.56, "->", fontsize=11, ha="center", va="center", color="#333333")
    cells(4.75, 2.15, "1100", [True, False, False, False])
    ax.text(0.4, 1.52, "只翻最高 1 位：采样结果只能是旧值或新值", fontsize=7.4, color=GREEN)
    ax.text(0.4, 0.75, "左起依次为 bit3..bit0；橙色 = 翻转的位", fontsize=7.2, color="#555555")

    # 右：异步 FIFO 结构与跨域同步
    ax = axes[1]
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 9.2)
    ax.axis("off")
    ax.set_title("异步 FIFO：指针 Gray 跨域，读写域各自比较空满", fontsize=9.0)

    ax.add_patch(Rectangle((0.15, 0.9), 4.9, 7.8, facecolor="none", edgecolor=GREY, lw=1.0, ls="--"))
    ax.add_patch(Rectangle((7.55, 0.9), 4.8, 7.8, facecolor="none", edgecolor=GREY, lw=1.0, ls="--"))
    ax.text(0.3, 8.42, "写时钟域 wclk", fontsize=8.2, color=GREY)
    ax.text(7.7, 8.42, "读时钟域 rclk", fontsize=8.2, color=GREY)

    _rbox(ax, 0.4, 6.9, 3.95, 0.82, "wbin：二进制写指针", fontsize=7.8)
    _rbox(ax, 0.4, 5.55, 3.95, 0.82, "wgray = wbin ^ (wbin>>1)", fontsize=7.8)
    _rbox(ax, 0.4, 3.75, 3.95, 1.0, "满比较器\n读指针高 2 位取反 == wgray_next",
          fc="#FFF4E0", ec=ORANGE, fontsize=7.2)
    _rbox(ax, 0.4, 1.9, 3.95, 0.82, "读 Gray 两级同步 (rgray_s)", fontsize=7.6)

    _rbox(ax, 7.8, 6.9, 3.95, 0.82, "rbin：二进制读指针", fontsize=7.8)
    _rbox(ax, 7.8, 5.55, 3.95, 0.82, "rgray = rbin ^ (rbin>>1)", fontsize=7.8)
    _rbox(ax, 7.8, 3.75, 3.95, 1.0, "空比较器\nwgray_s == rgray_next",
          fc="#FFF4E0", ec=ORANGE, fontsize=7.4)
    _rbox(ax, 7.8, 1.9, 3.95, 0.82, "写 Gray 两级同步 (wgray_s)", fontsize=7.6)

    _rbox(ax, 5.45, 3.0, 1.7, 4.6, "双端口\nRAM\n\n数据不\n逐位同步",
          fc="#F2F2F2", ec=GREY, fontsize=7.0, color="#333333")

    _arrow(ax, (2.37, 6.9), (2.37, 6.37))
    _arrow(ax, (2.37, 5.55), (2.37, 4.75))
    _arrow(ax, (9.77, 6.9), (9.77, 6.37))
    _arrow(ax, (9.77, 5.55), (9.77, 4.75))
    _arrow(ax, (2.37, 3.75), (2.37, 3.42), color=SECONDARY)
    ax.text(2.37, 3.2, "wfull：满则停写", ha="center", fontsize=7.0, color=SECONDARY)
    _arrow(ax, (9.77, 3.75), (9.77, 3.42), color=SECONDARY)
    ax.text(9.77, 3.2, "rempty：空则停读", ha="center", fontsize=7.0, color=SECONDARY)

    _arrow(ax, (4.35, 7.3), (5.45, 7.15), color=PRIMARY)
    ax.text(4.9, 7.58, "写地址", ha="center", fontsize=6.8, color=PRIMARY)
    _arrow(ax, (7.8, 7.3), (7.15, 7.15), color=PRIMARY)
    ax.text(7.45, 7.58, "读地址", ha="center", fontsize=6.8, color=PRIMARY)

    _poly_arrow(ax, [(4.35, 5.96), (4.85, 5.96), (4.85, 8.2), (12.15, 8.2), (12.15, 2.31), (11.75, 2.31)],
                color=PRIMARY)
    ax.text(6.3, 8.47, "写 Gray 跨域", ha="center", fontsize=7.2, color=PRIMARY)
    _poly_arrow(ax, [(7.8, 5.96), (7.4, 5.96), (7.4, 1.55), (2.37, 1.55), (2.37, 1.9)], color=SECONDARY)
    ax.text(6.3, 2.25, "读 Gray 跨域", ha="center", fontsize=7.2, color=SECONDARY)

    return save(fig, "4.52", "s52-gray-fifo", output_dir)


def _reset_tree(output_dir: Path | None) -> Path:
    """复位树与异步断言、同步释放波形。"""
    fig, axes = panel_grid(2, ncols=1, width=8.8, height=2.9)

    ax = axes[0]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("复位树：复位源汇合后，各时钟域各自同步释放", fontsize=9.5)
    for name, y in [("POR 上电复位", 3.9), ("外部复位", 2.95), ("看门狗", 2.0), ("软件复位", 1.05)]:
        _rbox(ax, 0.2, y, 2.4, 0.72, name, fontsize=7.8)
        _arrow(ax, (2.6, y + 0.36), (3.35, 2.8), color="#555555")
    _rbox(ax, 3.35, 1.35, 1.75, 2.9, "复位合并\n复位树", fc="#FFF4E0", ec=ORANGE, fontsize=8.0)
    for text, y in [
        ("clk_A 域：rst_a_n 异步断言、本域同步释放", 3.75),
        ("clk_B 域：rst_b_n 异步断言、本域同步释放", 2.35),
        ("clk_C 域：rst_c_n 异步断言、本域同步释放", 0.95),
    ]:
        _rbox(ax, 6.0, y, 5.75, 0.82, text, fontsize=7.8)
        _arrow(ax, (5.1, 2.8), (6.0, y + 0.41), color="#555555")
    ax.text(5.55, 4.75, "各域独立释放", ha="center", fontsize=7.6, color=GREY)

    ax = axes[1]
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 7, "period": 1.0},
        {"name": "rst_async_n", "kind": "levels",
         "levels": [(0, 1.2, 1), (1.2, 3.2, 0), (3.2, 7, 1)], "color": SECONDARY},
        {"name": "rst_sync_n", "kind": "levels", "levels": [(0, 4.5, 0), (4.5, 7, 1)], "color": PRIMARY},
    ]
    timing(ax, rows, t_max=7, marks=[(3.5, "采样沿 1"), (4.5, "采样沿 2")],
           phases=[(2.95, 4.05, "recovery/removal")], lane_h=0.9, level=0.30)
    ax.set_title("异步断言立即生效，释放等本域两个时钟沿（避开 recovery/removal）", fontsize=9.5)
    ax.annotate("异步断言：立即清零", xy=(1.2, -0.9 + 0.3), xytext=(0.25, 0.82),
                fontsize=7.8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.annotate("同步释放：等两个时钟沿", xy=(4.5, -1.8 + 0.3), xytext=(5.1, 0.82),
                fontsize=7.8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))

    return save(fig, "4.52", "s52-reset-release", output_dir)


def _sta_venn(output_dir: Path | None) -> Path:
    """时序路径集合：报告覆盖、真实约束与报告盲区。"""
    fig, axes = panel_grid(1, width=6.6, height=4.6)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("时序路径集合：报告之外的部分才是盲区", fontsize=10)

    ax.add_patch(FancyBboxPatch((0.3, 0.25), 9.4, 5.85, boxstyle="round,pad=0,rounding_size=0.15",
                                facecolor="none", edgecolor="#888888", lw=1.1, ls="--"))
    ax.text(0.55, 5.82, "全部时序路径", fontsize=8.8, color="#555555")

    ax.add_patch(Circle((3.85, 3.55), 1.95, facecolor=PRIMARY, alpha=0.13, edgecolor=PRIMARY, lw=1.5))
    ax.add_patch(Circle((6.15, 3.55), 1.95, facecolor=ORANGE, alpha=0.15, edgecolor=ORANGE, lw=1.5))

    ax.text(2.95, 4.75, "STA 报告实际\n检查的路径", ha="center", va="center", fontsize=8.0, color=PRIMARY)
    ax.text(7.05, 4.75, "真正需要\n满足时序的路径", ha="center", va="center", fontsize=8.0, color="#B36B00")
    ax.text(3.15, 3.55, "有报告但\n约束不真实", ha="center", va="center", fontsize=8.0, color=PRIMARY)
    ax.text(5.0, 3.55, "已证明\n满足时序", ha="center", va="center", fontsize=8.2, color="#1B6B3A")
    ax.text(6.95, 3.55, "报告盲区\n未约束端点\n被 false path 掩盖", ha="center", va="center", fontsize=7.8,
            color=SECONDARY,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FDECEA", edgecolor=SECONDARY, lw=0.9))
    ax.text(0.65, 0.95, "左圈 = 工具真的逐条验算过的路径；右圈 = 协议上必须满足时序的路径。",
            fontsize=8.0, color="#333333")
    ax.text(0.65, 0.55, "修复：清零未约束端点，逐条证明 false path / multicycle 例外的范围。",
            fontsize=8.0, color="#333333")

    return save(fig, "4.52", "s52-sta-blind-spots", output_dir)


def _dfm_checks(output_dir: Path | None) -> Path:
    """DFM 重点：冗余 via、密度与 dummy fill、天线效应及跳线修复。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.9)

    # (a) 冗余 via
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("冗余 via/contact：并联降低单点失效", fontsize=9.2)
    for dx in (0.0, 5.2):
        ax.add_patch(Rectangle((0.4 + dx, 1.2), 3.6, 0.5, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
        ax.add_patch(Rectangle((0.4 + dx, 1.7), 3.6, 1.5, facecolor="#F2F2F2", edgecolor="#AAAAAA", lw=0.6))
        ax.add_patch(Rectangle((0.4 + dx, 3.2), 3.6, 0.5, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
    ax.add_patch(Rectangle((2.0, 1.7), 0.42, 1.5, facecolor="#F6C28B", edgecolor=ORANGE, lw=0.9))
    ax.add_patch(Rectangle((2.06, 2.25), 0.30, 0.32, facecolor="white", edgecolor=SECONDARY, lw=1.0))
    ax.plot([2.06, 2.36], [2.25, 2.57], color=SECONDARY, lw=1.4)
    ax.plot([2.06, 2.36], [2.57, 2.25], color=SECONDARY, lw=1.4)
    ax.text(2.2, 0.62, "单 via：一处空洞即开路", ha="center", fontsize=7.2, color=SECONDARY)
    ax.add_patch(Rectangle((6.7, 1.7), 0.42, 1.5, facecolor="#F6C28B", edgecolor=ORANGE, lw=0.9))
    ax.add_patch(Rectangle((6.76, 2.25), 0.30, 0.32, facecolor="white", edgecolor=SECONDARY, lw=1.0))
    ax.plot([6.76, 7.06], [2.25, 2.57], color=SECONDARY, lw=1.4)
    ax.plot([6.76, 7.06], [2.57, 2.25], color=SECONDARY, lw=1.4)
    ax.add_patch(Rectangle((8.15, 1.7), 0.42, 1.5, facecolor="#F6C28B", edgecolor=ORANGE, lw=0.9))
    ax.text(7.6, 0.62, "冗余 via 两路：一路失效仍连通", ha="center", fontsize=7.2, color=GREEN)

    # (b) 密度与 dummy fill / CMP
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("密度与 dummy fill：CMP 后表面更平", fontsize=9.2)
    ax.add_patch(Rectangle((0.4, 0.9), 9.2, 1.5, facecolor="#F2F2F2", edgecolor="#AAAAAA", lw=0.6))
    ax.add_patch(Rectangle((1.0, 2.4), 2.4, 0.5, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
    for x in (4.0, 4.9):
        ax.add_patch(Rectangle((x, 2.4), 0.5, 0.5, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
    for x in (6.1, 6.9, 7.7, 8.5):
        ax.add_patch(Rectangle((x, 2.4), 0.5, 0.5, facecolor="#FDE8D7", edgecolor=ORANGE, lw=0.8, ls="--"))
    xs = np.linspace(0.4, 9.6, 300)
    ax.plot(xs, np.full_like(xs, 3.05), color=GREY, ls="--", lw=0.9)
    surf = 3.05 - 0.38 * np.exp(-((xs - 2.2) / 1.0) ** 2)
    ax.plot(xs, surf, color=SECONDARY, lw=1.5)
    ax.annotate("碟形凹陷", xy=(2.2, 2.68), xytext=(1.5, 4.2), fontsize=7.6, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.annotate("dummy fill 补图形", xy=(7.5, 2.92), xytext=(5.4, 4.2), fontsize=7.4, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax.text(5.0, 0.35, "稀疏区加填充，降低密度梯度；填充后重提寄生、时序", ha="center",
            fontsize=7.0, color="#444444")

    # (c) 天线效应
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("天线效应：长金属刻蚀时收集电荷", fontsize=9.2)
    ax.add_patch(Rectangle((0.5, 0.8), 9.0, 0.5, facecolor="#E8E8E8", edgecolor="#AAAAAA", lw=0.6))
    ax.add_patch(Rectangle((7.4, 1.3), 1.2, 0.16, facecolor="#FDE8D7", edgecolor=ORANGE, lw=0.9))
    ax.add_patch(Rectangle((7.65, 1.46), 0.35, 1.4, facecolor="#D9C2E9", edgecolor="#6A4C93", lw=0.9))
    ax.add_patch(Rectangle((1.0, 2.86), 7.0, 0.34, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
    for x in (1.8, 2.8, 3.8, 4.8, 5.8, 6.8):
        ax.text(x, 3.03, "+", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax.annotate("", xy=(4.0, 3.45), xytext=(4.0, 5.35),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4))
    ax.text(4.0, 5.55, "等离子刻蚀：电荷沿金属积累", ha="center", fontsize=7.2, color=ORANGE)
    ax.text(8.7, 1.38, "栅氧可能\n被击穿", fontsize=7.0, color=SECONDARY, va="center")
    ax.text(5.0, 0.35, "接栅极的金属越长，天线比值越大", ha="center", fontsize=7.2, color="#444444")

    # (d) 向上跳线修复
    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("修复：向上跳线到高层金属", fontsize=9.2)
    ax.add_patch(Rectangle((0.5, 0.65), 9.0, 0.45, facecolor="#E8E8E8", edgecolor="#AAAAAA", lw=0.6))
    ax.add_patch(Rectangle((7.4, 1.1), 1.2, 0.16, facecolor="#FDE8D7", edgecolor=ORANGE, lw=0.9))
    ax.add_patch(Rectangle((7.65, 1.26), 0.35, 1.25, facecolor="#D9C2E9", edgecolor="#6A4C93", lw=0.9))
    ax.add_patch(Rectangle((5.0, 2.51), 3.0, 0.32, facecolor="#BBD6EA", edgecolor=PRIMARY, lw=0.9))
    ax.add_patch(Rectangle((5.05, 2.83), 0.32, 0.62, facecolor="#F6C28B", edgecolor=ORANGE, lw=0.9))
    ax.add_patch(Rectangle((1.0, 3.45), 4.37, 0.32, facecolor="#D7E8F5", edgecolor=PRIMARY, lw=0.9))
    for x in (1.8, 2.8, 3.8):
        ax.text(x, 3.61, "+", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax.annotate("向上跳线", xy=(5.2, 3.15), xytext=(6.4, 4.55), fontsize=7.6, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    ax.annotate("接栅极的金属变短", xy=(6.6, 2.7), xytext=(5.9, 1.95), fontsize=7.2, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.text(5.0, 0.22, "修复后重跑 DRC/LVS、天线检查与寄生提取", ha="center", fontsize=6.9, color="#444444")

    return save(fig, "4.52", "s52-dfm-checks", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _chain(output_dir),
        _handshake(output_dir),
        _lint_patterns(output_dir),
        _sync_limits(output_dir),
        _reconvergence(output_dir),
        _gray_fifo(output_dir),
        _reset_tree(output_dir),
        _sta_venn(output_dir),
        _dfm_checks(output_dir),
    ]
