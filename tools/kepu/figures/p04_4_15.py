"""4.15 可测性设计：扫描链移位/捕获与 ATPG/MISR 闭环。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.15"]


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)


def _arrow(ax, x0, y0, x1, y1, color="#444444", style="-|>", ls="-", rad=0.0):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle=style, color=color, lw=1.1, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}"),
    )


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.9))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    y = 3.0
    _box(ax, 0.2, y - 0.42, 1.35, 0.84, "ATPG\n生成向量", "#FDF2E0", OKABE_ITO["orange"])
    _box(ax, 1.95, y - 0.42, 1.15, 0.84, "SFF 1\nSI / D / Q")
    _box(ax, 3.5, y - 0.42, 1.15, 0.84, "SFF 2\nSI / D / Q")
    _box(ax, 5.05, y - 0.42, 1.15, 0.84, "SFF 3\nSI / D / Q")
    _box(ax, 7.05, y - 0.42, 1.35, 0.84, "MISR\n签名压缩", "#F3E8F2", OKABE_ITO["reddish_purple"])
    _box(ax, 8.95, y - 0.42, 1.55, 0.84, "与金标准\n签名比对", "#E8F5EE", ACCENT)

    for x0, x1, label in (
        (1.55, 1.95, "向量"),
        (3.1, 3.5, "移位"),
        (4.65, 5.05, "移位"),
        (6.2, 7.05, "SO 移出"),
        (8.4, 8.95, "签名"),
    ):
        _arrow(ax, x0, y, x1, y)
        ax.text((x0 + x1) / 2, y + 0.14, label, ha="center", fontsize=7.5)
    ax.text(2.05, y - 0.65, "SI", ha="center", fontsize=7.5)
    ax.text(6.1, y - 0.65, "SE=1：整条链当移位寄存器", ha="center", fontsize=7.8)

    # 捕获通路：Q -> 组合逻辑 -> 下一级 D
    _box(ax, 2.25, 4.25, 1.35, 0.55, "组合逻辑 C1", "#EEEEEE", "#777777")
    _box(ax, 3.8, 4.25, 1.35, 0.55, "组合逻辑 C2", "#EEEEEE", "#777777")
    _arrow(ax, 3.0, y + 0.42, 2.68, 4.25, SECONDARY, ls="--")
    _arrow(ax, 2.95, 4.25, 3.95, y + 0.42, SECONDARY, ls="--")
    _arrow(ax, 4.55, y + 0.42, 4.2, 4.25, SECONDARY, ls="--")
    _arrow(ax, 4.45, 4.25, 5.5, y + 0.42, SECONDARY, ls="--")
    ax.text(3.0, 5.0, "SE=0：D 端捕获组合逻辑响应", ha="center", fontsize=7.8,
            color=SECONDARY)

    # SE 扇出总线，避免连线交叉
    _box(ax, 0.2, 1.15, 1.35, 0.62, "SE\n1 移位 / 0 捕获", "#FFF6CC", OKABE_ITO["orange"])
    ax.plot([1.55, 5.6], [1.46, 1.46], color=OKABE_ITO["orange"], linewidth=1.1,
            linestyle=":")
    for xc in (2.52, 4.07, 5.62):
        ax.plot([xc, xc], [1.46, y - 0.42], color=OKABE_ITO["orange"],
                linewidth=1.0, linestyle=":")
    ax.text(1.6, 1.65, "SE 同时送到每个 SFF", ha="left", fontsize=7.5,
            color=OKABE_ITO["orange"])

    ax.text(0.2, 0.25, "ATPG 向量经 SI 移入；捕获一拍后，响应再沿链移出，压成签名与金标准比对",
            ha="left", fontsize=8.2)
    return [
        save_svg(fig, "4.15", "scan-atpg", output_dir),
        _test_cost(output_dir),
        _fault_overview(output_dir),
        _stuck_at_cover(output_dir),
        _transition_fault(output_dir),
        _bridging_fault(output_dir),
        _other_faults(output_dir),
        _atpg_d_podem(output_dir),
        _scan_ff_mux(output_dir),
        _scan_walkthrough(output_dir),
        _scan_chain_balance(output_dir),
        _scan_compression(output_dir),
        _jtag_pins(output_dir),
        _bs_board_test(output_dir),
        _tap_fsm(output_dir),
        _bist_architecture(output_dir),
        _lfsr_4bit(output_dir),
        _misr_signature(output_dir),
        _mem_fault_models(output_dir),
        _march_c(output_dir),
        _mbist_architecture(output_dir),
        _fault_coverage_ratio(output_dir),
        _coverage_targets(output_dir),
        _yield_vs_area(output_dir),
        _wafer_yield_map(output_dir),
    ]


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.15）：故障模型、ATPG、扫描波形、JTAG、BIST 与良率
# ---------------------------------------------------------------------------

import numpy as np

from common import save_dot
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    YELLOW,
    dot_graph,
    heatmap,
    panel_grid,
    plt_rect,
    point,
    save,
    timing,
)


def _rbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, lw=1.2, color="#111111"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fc, edgecolor=ec, lw=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=color, linespacing=1.35)
    return (x + w / 2, y + h / 2)


def _arrow2(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0, style="-|>", ms=11):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
            linestyle=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1,
        )
    )


def _wire(ax, pts, color="#333333", lw=1.2, ls="-"):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, ls=ls,
            solid_capstyle="round")


def _canvas(ax, xlim, ylim, title=None, fs=10.0):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=fs)


def _test_cost(output_dir: Path | None) -> Path:
    """2.2 测试成本：四项构成随量产规模变化；固定成本被摊薄，时间成本成下限。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.2, gridspec_kw={"width_ratios": [1.15, 1.0]})
    cats = ["ATE 折旧", "测试程序", "分选/探针", "测试时间"]
    colors = [PRIMARY, SKY, GREEN, ORANGE]
    small = [40, 30, 20, 10]
    large = [25, 5, 20, 50]
    y = np.arange(len(cats))
    ax1.barh(y + 0.18, small, height=0.34, color=colors, alpha=0.35, edgecolor=colors, lw=1.1)
    ax1.barh(y - 0.18, large, height=0.34, color=colors, edgecolor="#333333", lw=0.8)
    for yi, (a, b) in enumerate(zip(small, large)):
        ax1.text(a + 1.0, yi + 0.18, f"{a}%", va="center", fontsize=8)
        ax1.text(b + 1.0, yi - 0.18, f"{b}%", va="center", fontsize=8)
    ax1.set_yticks(y, cats)
    ax1.set_xlim(0, 62)
    ax1.set_xlabel("占单颗测试成本的比例 (%)")
    ax1.set_title("四项构成（浅色：小批量 / 深色：大批量）", fontsize=9.2)
    ax1.grid(True, axis="x", ls="--")

    n = np.logspace(3, 8, 300)
    fixed = 1.2e6
    time_cost = 0.18
    total = fixed / n + time_cost
    ax2.semilogx(n, total, color=PRIMARY, lw=2.0, label="单颗总测试成本")
    ax2.axhline(time_cost, color=ORANGE, ls="--", lw=1.2, label="时间成本（不随产量降）")
    ax2.fill_between(n, time_cost, total, color=PRIMARY, alpha=0.08)
    ax2.text(1.3e4, 0.62, "固定成本被摊薄", fontsize=8.2, color=PRIMARY)
    ax2.set_ylim(0, 1.6)
    ax2.set_xlabel("产量（颗，对数刻度）")
    ax2.set_ylabel("单颗成本（元，示意）")
    ax2.set_title("产量越大，固定成本摊得越薄", fontsize=9.5)
    ax2.legend(frameon=False, fontsize=7.2, loc="upper right")
    ax2.grid(True, which="both", ls="--")
    return save(fig, "4.15", "test-cost-breakdown", output_dir)


def _fault_overview(output_dir: Path | None) -> Path:
    """3 故障模型总览：同一电路上的 SA0/SA1、桥接短路与慢上升边沿。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.4)
    _canvas(ax, (0, 12), (0, 6.2), "同一小块电路上的三类典型故障")
    _wire(ax, [(0.5, 4.4), (2.4, 4.4)])
    _wire(ax, [(0.5, 3.4), (2.4, 3.4)])
    ax.text(0.35, 4.4, "A", ha="right", va="center", fontsize=10)
    ax.text(0.35, 3.4, "B", ha="right", va="center", fontsize=10)
    _rbox(ax, 2.4, 3.2, 1.2, 1.4, "AND", fc="#EEEEEE", ec="#666666", fs=9)
    _wire(ax, [(3.6, 3.9), (5.4, 3.9)])
    ax.plot([4.3], [3.9], "o", color=SECONDARY, ms=6)
    ax.text(4.3, 4.15, "N1", ha="center", fontsize=9, color=SECONDARY)
    _rbox(ax, 5.4, 3.5, 1.1, 0.8, "INV", fc="#EEEEEE", ec="#666666", fs=9)
    _wire(ax, [(6.5, 3.9), (8.2, 3.9)])
    ax.text(8.3, 3.9, "Y", ha="left", va="center", fontsize=10)
    ax.annotate("SA0：N1 恒为 0", xy=(4.3, 3.9), xytext=(3.4, 5.3), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("SA1：N1 恒为 1", xy=(4.3, 3.9), xytext=(3.4, 2.35), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    _wire(ax, [(1.4, 4.4), (1.4, 3.4)], color=ORANGE, ls="--", lw=1.3)
    ax.plot([1.4], [3.9], "s", color=ORANGE, ms=7)
    ax.text(1.55, 3.9, "桥接短路", fontsize=8.5, color=ORANGE, va="center")

    # 右侧：慢上升边沿
    x0, x1, yb, yt = 8.9, 11.6, 1.1, 1.9
    _wire(ax, [(x0, yb), (x0 + 0.9, yb)], lw=1.5)
    _wire(ax, [(x0 + 0.9, yb), (x0 + 1.15, yt)], color=PRIMARY, lw=1.5)
    _wire(ax, [(x0 + 1.15, yt), (x1, yt)], color=PRIMARY, lw=1.5)
    _wire(ax, [(x0, yb), (x0 + 1.55, yb)], color=ORANGE, lw=1.5, ls="--")
    _wire(ax, [(x0 + 1.55, yb), (x0 + 2.0, yt)], color=ORANGE, lw=1.5, ls="--")
    _wire(ax, [(x0 + 2.0, yt), (x1, yt)], color=ORANGE, lw=1.5, ls="--")
    _wire(ax, [(x0 + 1.3, yb - 0.15), (x0 + 1.3, yt + 0.15)], color=GREY, ls=":", lw=1.2)
    ax.text(x0 + 1.3, yt + 0.28, "采样边沿", ha="center", fontsize=8, color="#555555")
    ax.text(x0 - 0.08, yb, "0", ha="right", va="center", fontsize=8)
    ax.text(x0 - 0.08, yt, "1", ha="right", va="center", fontsize=8)
    ax.text(x0, 2.45, "跳变延迟（慢上升）：边沿迟到", fontsize=8.5, color=ORANGE)
    ax.text(x0 + 1.4, yt + 0.02, "正常", fontsize=7.8, color=PRIMARY)
    ax.text(x0 + 2.05, yb - 0.28, "慢上升", fontsize=7.8, color=ORANGE)
    ax.text(0.4, 0.55, "三类故障都发生在电路内部节点：固定型看电平（卡 0/卡 1），桥接看相邻两线互相拉扯，跳变型看边沿是否迟到。",
            fontsize=8.3)
    return save(fig, "4.15", "dft-fault-overview", output_dir)


def _stuck_at_cover(output_dir: Path | None) -> Path:
    """3.1 固定型故障覆盖率算例：4 节点 x 2 种故障 = 8 个，检出 6 个得 75%。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.0, gridspec_kw={"width_ratios": [1.05, 1.0]})
    nodes = ["A", "B", "N1", "Y"]
    detected = [[True, True], [True, True], [True, False], [True, False]]
    for r, node in enumerate(nodes):
        for c, fault in enumerate(["SA0", "SA1"]):
            ok = detected[r][c]
            fc = "#D9F0E4" if ok else "#F8D7DA"
            ec = GREEN if ok else SECONDARY
            ax1.add_patch(plt_rect(c, 3 - r, 1, 1, facecolor=fc, edgecolor=ec, lw=1.2))
            ax1.text(c + 0.5, 3 - r + 0.64, fault, ha="center", va="center", fontsize=9)
            ax1.text(c + 0.5, 3 - r + 0.3, "检出" if ok else "未检出", ha="center", va="center",
                     fontsize=8, color=ec)
        ax1.text(-0.12, 3 - r + 0.5, node, ha="right", va="center", fontsize=9.5)
    ax1.set_xlim(-0.9, 2.1)
    ax1.set_ylim(-0.4, 4.4)
    ax1.axis("off")
    ax1.set_title("每个节点按 SA0、SA1 各算 1 个故障", fontsize=9.5)
    ax2.axis("off")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.text(0.5, 0.74, r"$FC_{SA}=\frac{N_{detected}}{2 \times N_{nodes}}$",
             ha="center", va="center", fontsize=15)
    ax2.text(0.5, 0.44, r"$=\frac{6}{2 \times 4}=75\%$", ha="center", va="center",
             fontsize=13, color=PRIMARY)
    ax2.text(0.5, 0.16, "未检出的 2 个要回到 ATPG 补向量", ha="center", va="center",
             fontsize=8.5, color="#555555")
    return save(fig, "4.15", "stuck-at-cover", output_dir)


def _transition_fault(output_dir: Path | None) -> Path:
    """3.2 跳变延迟：慢上升/慢下降在采样边沿仍停在旧值。"""
    fig, axes = panel_grid(2, width=4.4, height=3.1)
    for ax, title, kind in zip(axes, ["慢上升（Slow-to-Rise）", "慢下降（Slow-to-Fall）"], ["rise", "fall"]):
        _canvas(ax, (0, 3.2), (-0.1, 3.95), title, fs=10)
        clo, chi = 2.95, 3.4
        _wire(ax, [(0.2, clo), (1.0, clo), (1.0, chi), (2.0, chi), (2.0, clo), (3.0, clo)],
              color=PRIMARY, lw=1.6)
        ax.text(0.08, 3.18, "CLK", ha="right", va="center", fontsize=9)
        ylo, yhi = 1.0, 1.8
        if kind == "rise":
            normal = [(0.2, ylo), (0.65, ylo), (0.8, yhi), (3.0, yhi)]
            slow = [(0.2, ylo), (1.15, ylo), (1.45, yhi), (3.0, yhi)]
            cap_normal, cap_slow = "采到 1", "采到 0（应为 1）"
        else:
            normal = [(0.2, yhi), (0.65, yhi), (0.8, ylo), (3.0, ylo)]
            slow = [(0.2, yhi), (1.15, yhi), (1.45, ylo), (3.0, ylo)]
            cap_normal, cap_slow = "采到 0", "采到 1（应为 0）"
        ax.plot([p[0] for p in normal], [p[1] for p in normal], color=PRIMARY, lw=1.8)
        ax.plot([p[0] for p in slow], [p[1] for p in slow], color=ORANGE, lw=1.8, ls="--")
        ax.plot([1.0, 1.0], [0.45, 3.55], color=GREY, ls=":", lw=1.2)
        ax.text(1.08, 3.68, "采样边沿", ha="left", fontsize=8.2, color="#555555")
        ax.text(0.08, yhi, "1", ha="right", va="center", fontsize=8)
        ax.text(0.08, ylo, "0", ha="right", va="center", fontsize=8)
        ax.text(2.95, yhi + 0.22, cap_normal, ha="right", fontsize=8, color=PRIMARY)
        ax.text(2.95, ylo - 0.3, cap_slow, ha="right", fontsize=8, color=ORANGE)
        ax.text(0.2, 0.15, "实线 = 正常边沿，虚线 = 延迟边沿", fontsize=7.5, color="#555555")
    fig.suptitle("跳变延迟故障：时钟采样那一刻，边沿还没走到终点", fontsize=10)
    return save(fig, "4.15", "transition-delay", output_dir)


def _bridging_fault(output_dir: Path | None) -> Path:
    """3.3 桥接故障：两线短接后成线与（AND 型）或线或（OR 型）。"""
    fig, axes = panel_grid(2, width=4.5, height=3.1)
    cases = [
        ("线与（AND 型）：net = A AND B", [0, 0, 0, 1], GREEN),
        ("线或（OR 型）：net = A OR B", [0, 1, 1, 1], SECONDARY),
    ]
    for ax, (title, outs, color) in zip(axes, cases):
        _canvas(ax, (0, 5), (0, 4.6), title, fs=9.5)
        _wire(ax, [(0.4, 3.7), (2.2, 3.7)], color=PRIMARY, lw=1.6)
        _wire(ax, [(0.4, 2.5), (2.2, 2.5)], color=ORANGE, lw=1.6)
        ax.text(0.25, 3.7, "A", ha="right", va="center", fontsize=9)
        ax.text(0.25, 2.5, "B", ha="right", va="center", fontsize=9)
        _wire(ax, [(1.3, 3.7), (1.3, 2.5)], color="#666666", lw=1.2)
        ax.add_patch(plt_rect(1.12, 2.92, 0.36, 0.36, facecolor="white", edgecolor="#666666",
                              lw=1.0, zorder=3))
        ax.text(1.3, 2.2, "$R_{short}$", ha="center", fontsize=8.5)
        _arrow2(ax, (2.2, 3.1), (3.6, 3.1), color=color, lw=1.8)
        ax.text(3.7, 3.1, "net", ha="left", va="center", fontsize=9, color=color)
        pairs = [("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")]
        for i, (a, b) in enumerate(pairs):
            x = 0.55 + i * 1.05
            ax.add_patch(plt_rect(x, 0.55, 0.9, 0.85, facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=0.8))
            ax.text(x + 0.45, 1.18, f"{a}{b}", ha="center", fontsize=8.5)
            ax.text(x + 0.45, 0.82, str(outs[i]), ha="center", fontsize=10, color=color)
        ax.text(0.5, 0.2, "上行 = 输入 AB，下行 = 短路后网络电平", fontsize=7.8, color="#555555")
    fig.suptitle("桥接故障：两条相邻线短接后互相拉扯（电阻型还会分压、拖慢边沿）", fontsize=10)
    return save(fig, "4.15", "bridging-fault", output_dir)


def _other_faults(output_dir: Path | None) -> Path:
    """3.4 其他故障：开路悬空、路径延迟、IDDQ 静态电流异常。"""
    fig, axes = panel_grid(3, width=3.5, height=2.9)
    ax = axes[0]
    _canvas(ax, (0, 5), (0, 4), "(a) 开路故障：导线断裂", fs=9.5)
    _wire(ax, [(0.4, 2.4), (1.9, 2.4)], color=PRIMARY, lw=1.6)
    _wire(ax, [(2.5, 2.4), (4.4, 2.4)], color=PRIMARY, lw=1.6)
    ax.plot([2.2], [2.4], "x", color=SECONDARY, ms=10, mew=2.2)
    ax.text(2.2, 2.78, "断裂", ha="center", fontsize=8.5, color=SECONDARY)
    ax.plot([2.5], [2.4], "o", color=ORANGE, ms=6)
    ax.text(2.65, 3.25, "悬空节点：电平不确定", ha="left", fontsize=8.0, color=ORANGE)
    ax.text(0.4, 1.0, "后级可能读到任意值，或停在上一次电平", fontsize=8, color="#555555")

    ax = axes[1]
    _canvas(ax, (0, 5), (0, 4), "(b) 延迟故障：路径太慢", fs=9.5)
    _wire(ax, [(0.4, 2.6), (1.5, 2.6), (1.5, 2.2), (2.6, 2.2), (2.6, 2.6), (4.4, 2.6)],
          color=PRIMARY, lw=1.5)
    ax.text(2.4, 1.7, "长路径", ha="center", fontsize=8.5, color=PRIMARY)
    ax.plot([3.7, 3.7], [1.2, 3.4], color=GREY, ls=":", lw=1.1)
    ax.text(3.7, 3.55, "时钟沿", ha="center", fontsize=8, color="#555555")
    _arrow2(ax, (3.7, 3.0), (4.2, 3.0), color=ORANGE)
    ax.text(4.25, 3.0, "迟到", ha="left", va="center", fontsize=8, color=ORANGE)
    ax.text(0.4, 0.7, "路径延迟超过一个时钟周期", fontsize=8, color="#555555")

    ax = axes[2]
    ax.bar([0, 1], [1.0, 120.0], color=[GREEN, SECONDARY], width=0.55)
    ax.set_yscale("log")
    ax.set_xticks([0, 1], ["正常芯片", "缺陷芯片"])
    ax.set_ylabel("静态电流（相对值）")
    ax.set_title("(c) IDDQ：静态电流异常", fontsize=9.5)
    ax.text(0, 1.8, "1x", ha="center", fontsize=8.5)
    ax.text(1, 200, "约 100x", ha="center", fontsize=8.5, color=SECONDARY)
    ax.grid(True, axis="y", ls="--")
    ax.set_ylim(0.5, 600)
    return save(fig, "4.15", "other-fault-models", output_dir)


def _atpg_d_podem(output_dir: Path | None) -> Path:
    """4.2 ATPG：D 算法正向传播 D 并反向赋值；PODEM 从输出目标倒推分支。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.6, gridspec_kw={"width_ratios": [1.15, 1.0]})
    _canvas(ax1, (0, 8.6), (0, 6), "(a) D 算法：故障 D 传播到输出", fs=9.5)
    _wire(ax1, [(0.4, 4.6), (1.6, 4.6)])
    _wire(ax1, [(0.4, 3.6), (1.6, 3.6)])
    ax1.text(0.3, 4.6, "A", ha="right", va="center", fontsize=9)
    ax1.text(0.3, 3.6, "B", ha="right", va="center", fontsize=9)
    ax1.text(0.55, 4.78, "1", fontsize=9, color=PRIMARY)
    ax1.text(0.55, 3.78, "1", fontsize=9, color=PRIMARY)
    _rbox(ax1, 1.6, 3.4, 1.2, 1.4, "AND", fc="#EEEEEE", ec="#666666", fs=9)
    _wire(ax1, [(2.8, 4.1), (4.0, 4.1)])
    ax1.plot([3.3], [4.1], "o", color=SECONDARY, ms=6)
    ax1.text(3.3, 4.38, "N1 = D", ha="center", fontsize=8.5, color=SECONDARY)
    _rbox(ax1, 4.0, 3.6, 1.2, 1.0, "OR", fc="#EEEEEE", ec="#666666", fs=9)
    _wire(ax1, [(5.2, 4.1), (6.6, 4.1)])
    ax1.text(6.7, 4.1, "Y = D", ha="left", va="center", fontsize=9, color=SECONDARY)
    _wire(ax1, [(4.6, 2.3), (4.6, 3.6)])
    ax1.text(4.6, 2.05, "C = 0", ha="center", fontsize=9, color=PRIMARY)
    ax1.annotate("故障点注入 D = 1/0（好/坏）", xy=(3.3, 4.1), xytext=(1.2, 5.5), fontsize=8.2,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("敏化：OR 的非控制值 0", xy=(4.6, 3.4), xytext=(5.2, 2.5), fontsize=8.2,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(0.4, 0.9, "正向：D 沿 OR 传到 Y；反向：AND 输出 1 要求 A=1、B=1", fontsize=8, color="#555555")

    _canvas(ax2, (0, 6.4), (0, 6), "(b) PODEM：从输出目标倒推分支", fs=9.5)
    _rbox(ax2, 2.0, 5.0, 2.4, 0.7, "目标：Y = 1", fc="#FFF4E0", ec=ORANGE, fs=8.8)
    _rbox(ax2, 0.3, 3.4, 1.8, 0.65, "试 A = 0", fc="#F8D7DA", ec=SECONDARY, fs=8.5)
    _rbox(ax2, 3.9, 3.4, 1.8, 0.65, "试 A = 1", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _rbox(ax2, 2.5, 1.9, 1.8, 0.65, "试 B = 0", fc="#F8D7DA", ec=SECONDARY, fs=8.5)
    _rbox(ax2, 4.5, 1.9, 1.8, 0.65, "试 B = 1", fc="#D9F0E4", ec=GREEN, fs=8.5)
    _rbox(ax2, 3.6, 0.35, 2.7, 0.65, "成功：(A,B,C)=(1,1,0)", fc="#D9F0E4", ec=GREEN, fs=8.2)
    _arrow2(ax2, (2.8, 5.0), (1.2, 4.05), color=SECONDARY)
    _arrow2(ax2, (3.6, 5.0), (4.8, 4.05), color=PRIMARY)
    _arrow2(ax2, (4.5, 3.4), (3.4, 2.55), color=SECONDARY)
    _arrow2(ax2, (5.1, 3.4), (5.4, 2.55), color=GREEN)
    _arrow2(ax2, (5.4, 1.9), (4.95, 1.0), color=GREEN)
    ax2.text(0.35, 3.05, "矛盾，回溯", fontsize=7.8, color=SECONDARY)
    ax2.text(2.55, 1.55, "矛盾，回溯", fontsize=7.8, color=SECONDARY)
    return save(fig, "4.15", "atpg-d-podem", output_dir)


def _scan_ff_mux(output_dir: Path | None) -> Path:
    """5.2 扫描触发器：MUX 在 D 与 SI 之间选择，SE 控制正常/测试路径。"""
    fig, (ax,) = panel_grid(1, width=8.0, height=3.8)
    _canvas(ax, (0, 10.5), (0, 5.2),
            "MUX 型扫描触发器：SE=0 选 D（正常），SE=1 选 SI（扫描）")
    _arrow2(ax, (1.1, 3.6), (3.0, 3.6), color=PRIMARY, lw=1.8)
    _arrow2(ax, (1.1, 2.0), (3.0, 2.0), color=ORANGE, lw=1.8, ls="--")
    ax.text(0.95, 3.6, "D", ha="right", va="center", fontsize=10, color=PRIMARY)
    ax.text(0.95, 2.0, "SI", ha="right", va="center", fontsize=10, color=ORANGE)
    _rbox(ax, 3.0, 1.5, 1.5, 2.6, "MUX\n2:1", fc="#FFF4E0", ec=ORANGE, fs=9.5)
    _arrow2(ax, (4.5, 2.8), (5.6, 2.8), color="#333333", lw=1.5)
    _rbox(ax, 5.6, 1.9, 1.7, 1.8, "DFF\nD  Q", fc="#EAF2F8", ec=PRIMARY, fs=9.5)
    _arrow2(ax, (7.3, 2.8), (9.0, 2.8), color=PRIMARY, lw=1.8)
    ax.text(9.1, 2.8, "Q", ha="left", va="center", fontsize=10, color=PRIMARY)
    _rbox(ax, 3.35, 0.35, 0.8, 0.6, "SE", fc="#FFF6CC", ec=ORANGE, fs=9)
    _arrow2(ax, (3.75, 0.95), (3.75, 1.5), color=ORANGE, lw=1.4)
    _arrow2(ax, (6.45, 0.35), (6.45, 1.9), color="#333333", lw=1.4)
    ax.text(6.55, 0.72, "CLK", ha="left", va="center", fontsize=9)
    ax.text(1.2, 3.85, "正常路径：SE=0 选 D", fontsize=8.5, color=PRIMARY)
    ax.text(1.2, 1.5, "扫描路径：SE=1 选 SI", fontsize=8.5, color=ORANGE)
    ax.text(0.4, 4.75, "SE=0：D 进入 DFF，芯片正常工作；SE=1：SI 进入 DFF，触发器级联成移位链",
            fontsize=8.2)
    return save(fig, "4.15", "scan-ff-mux", output_dir)


def _scan_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：3 个扫描触发器 7 拍完成 101 -> 捕获 001 -> 移出 100。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    rows = [
        {"name": "SE", "kind": "levels", "levels": [(0, 6, 1), (6, 8, 0), (8, 14, 1)]},
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 14, "period": 2},
        {"name": "SI", "kind": "levels", "color": ORANGE,
         "levels": [(0, 3, 1), (3, 5, 0), (5, 7, 1), (7, 14, "x")]},
        {"name": "Q1", "kind": "levels",
         "levels": [(0, 1, 0), (1, 3, 1), (3, 5, 0), (5, 7, 1), (7, 9, 0), (9, 11, 0), (11, 13, 1), (13, 14, "x")]},
        {"name": "Q2", "kind": "levels",
         "levels": [(0, 3, 0), (3, 5, 1), (5, 9, 0), (9, 11, 1), (11, 14, "x")]},
        {"name": "Q3", "kind": "levels",
         "levels": [(0, 5, 0), (5, 9, 1), (9, 14, "x")]},
        {"name": "SO", "kind": "levels", "color": GREEN,
         "levels": [(0, 7, "x"), (7, 9, 1), (9, 11, 0), (11, 13, 0), (13, 14, "x")]},
    ]
    phases = [
        (0, 6, "移位 3 拍（灌 101）", "#FFF4E0"),
        (6, 8, "捕获 1 拍", "#E8F5EE"),
        (8, 14, "移出 3 拍（SO=100）", "#EAF2F8"),
    ]
    timing(ax, rows, t_max=14, phases=phases, lane_h=1.0, level=0.34)
    ax.set_xticks([1, 3, 5, 7, 9, 11, 13])
    ax.set_xticklabels(["1", "2", "3", "4", "5", "6", "7"])
    ax.set_xlabel("时钟周期（上升沿编号）")
    ax.set_title("3 个扫描触发器：移位 101 $\\to$ 捕获得 001 $\\to$ 移出 100，共 3+1+3=7 拍",
                 fontsize=10)
    return save(fig, "4.15", "scan-walkthrough", output_dir)


def _scan_chain_balance(output_dir: Path | None) -> Path:
    """5.4 链长平衡：测试时间由最长链决定，3 条链 170 位从 120 拍降到 57 拍。"""
    fig, axes = panel_grid(2, width=4.3, height=3.0, sharex=True)
    data = [("未平衡：最长链 120 位", [120, 40, 10]), ("平衡后：最长链 57 位", [57, 57, 56])]
    for ax, (title, lens) in zip(axes, data):
        ys = [2, 1, 0]
        ax.barh(ys, lens, color=[PRIMARY, SKY, GREEN], height=0.55)
        for yv, v in zip(ys, lens):
            ax.text(v + 3, yv, f"{v} 位", va="center", fontsize=8.5)
        mx = max(lens)
        ax.axvline(mx, color=ORANGE, ls="--", lw=1.2)
        ax.text(mx + 2, 2.72, f"移位拍数 = {mx}", fontsize=8.5, color=ORANGE)
        ax.set_yticks(ys, ["链 1", "链 2", "链 3"])
        ax.set_xlim(0, 148)
        ax.set_ylim(-0.6, 3.0)
        ax.set_xlabel("链长（位）")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, axis="x", ls="--")
    fig.suptitle("测试时间由最长链决定：把长链拆短、各链拉平，移位拍数才降下来", fontsize=10)
    return save(fig, "4.15", "scan-chain-balance", output_dir)


def _scan_compression(output_dir: Path | None) -> Path:
    """5.5 扫描压缩：4 入 4 出引脚经解压/压缩驱动 16 条短链，1024 拍降到 64 拍。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.8)
    _canvas(ax, (0, 12), (-0.15, 5.1), "扫描压缩：用少量引脚并行驱动多条短链")
    _rbox(ax, 0.3, 1.7, 1.6, 1.8, "ATE 通道\n4 入 / 4 出", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _rbox(ax, 2.5, 1.7, 1.1, 1.8, "解压器\nXOR", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _rbox(ax, 8.8, 1.7, 1.1, 1.8, "压缩器\nXOR/MISR", fc="#F3E8F2", ec=PURPLE, fs=8.2)
    _rbox(ax, 10.4, 1.7, 1.4, 1.8, "输出\n4 引脚", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    for i in range(4):
        y = 2.0 + i * 0.4
        _arrow2(ax, (1.9, y), (2.5, y), color=PRIMARY, lw=1.1)
        _arrow2(ax, (9.9, y), (10.4, y), color=PURPLE, lw=1.1)
    for i in range(16):
        y = 0.95 + i * 0.22
        ax.plot([4.2, 8.2], [y, y], color=SKY, lw=1.0)
    for i in (0, 4, 8, 12):
        y = 0.95 + i * 0.22
        _arrow2(ax, (3.6, 2.6), (4.2, y + 0.03), color=SKY, lw=0.8, ms=7)
        _arrow2(ax, (8.2, y + 0.03), (8.8, 2.6), color=SKY, lw=0.8, ms=7)
    ax.text(6.2, 4.55, "16 条内部扫描链，每条 64 位", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(6.2, 0.48, "标准：1 条链 1024 位 $\\to$ 移位 1024 拍；压缩：1024 / 16 = 64 拍",
            ha="center", fontsize=8.4)
    ax.text(6.2, 0.06, "压缩比 = 1024 / 64 = 16", ha="center", fontsize=9, color=SECONDARY)
    return save(fig, "4.15", "scan-compression", output_dir)


def _jtag_pins(output_dir: Path | None) -> Path:
    """6.2 JTAG 接口：5 个引脚方向与片内 TAP 控制器、边界扫描寄存器。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.9)
    _canvas(ax, (0, 12), (0, 5.4), "JTAG 5 个引脚：4 个必选 + TRST 可选")
    ax.add_patch(plt_rect(3.0, 0.6, 5.8, 4.3, facecolor="#F7FAFC", edgecolor=PRIMARY, lw=1.4))
    ax.text(3.15, 4.62, "芯片", ha="left", fontsize=9, color=PRIMARY)
    pins = [
        ("TDI", 3.9, "测试数据输入"),
        ("TCK", 2.9, "测试时钟"),
        ("TMS", 1.9, "测试模式选择"),
        ("TRST", 0.95, "测试复位（可选）"),
    ]
    for name, y, desc in pins:
        _arrow2(ax, (1.2, y), (3.0, y), color=PRIMARY, lw=1.5)
        ax.text(1.05, y, name, ha="right", va="center", fontsize=9.5, color=PRIMARY)
        ax.text(1.25, y - 0.27, desc, ha="left", va="center", fontsize=7.4, color="#555555")
    _arrow2(ax, (8.8, 2.9), (10.4, 2.9), color=SECONDARY, lw=1.5)
    ax.text(10.55, 2.9, "TDO", ha="left", va="center", fontsize=9.5, color=SECONDARY)
    ax.text(10.55, 2.62, "测试数据输出", ha="left", va="center", fontsize=7.4, color="#555555")
    _rbox(ax, 3.6, 1.0, 1.7, 1.4, "TAP\n控制器", fc="#FFF4E0", ec=ORANGE, fs=8.8)
    _rbox(ax, 5.9, 1.2, 2.4, 1.0, "内部逻辑", fc="#EEEEEE", ec="#666666", fs=8.8)
    for i in range(5):
        x = 5.8 + i * 0.55
        ax.add_patch(plt_rect(x, 3.75, 0.45, 0.45, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    ax.text(7.15, 4.38, "边界扫描寄存器 BSR（每个 I/O 一个 BSC）", ha="center",
            fontsize=8, color=GREEN)
    _wire(ax, [(3.0, 3.9), (5.8, 3.97)], color=PRIMARY, lw=1.0, ls=":")
    _wire(ax, [(3.0, 1.9), (3.6, 1.9)], color=PRIMARY, lw=1.0, ls=":")
    _wire(ax, [(3.0, 2.9), (3.6, 2.2)], color=PRIMARY, lw=1.0, ls=":")
    _wire(ax, [(3.0, 0.95), (3.6, 1.15)], color=PRIMARY, lw=1.0, ls=":")
    _wire(ax, [(4.45, 2.4), (4.45, 3.75)], color=ORANGE, lw=1.0, ls=":")
    _wire(ax, [(8.55, 3.97), (8.8, 2.9)], color=SECONDARY, lw=1.0, ls=":")
    ax.text(3.6, 0.25, "TAP 控制器按 TMS 在 16 个状态间跳转，控制 BSR 捕获 / 移位 / 更新",
            fontsize=8, color="#555555")
    return save(fig, "4.15", "jtag-pins", output_dir)


def _bs_board_test(output_dir: Path | None) -> Path:
    """6.3 边界扫描测试能力：板级互连测试主图 + 器件测试/编程/调试。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.9)
    _canvas(ax, (0, 12), (0, 5.4), "边界扫描：在 I/O 边上装 BSC，测板级互连")
    ax.add_patch(plt_rect(0.6, 1.5, 3.4, 2.8, facecolor="#F7FAFC", edgecolor=PRIMARY, lw=1.4))
    ax.add_patch(plt_rect(8.0, 1.5, 3.4, 2.8, facecolor="#F7FAFC", edgecolor=PRIMARY, lw=1.4))
    ax.text(2.3, 3.95, "芯片 A", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(9.7, 3.95, "芯片 B", ha="center", fontsize=9.5, color=PRIMARY)
    _rbox(ax, 1.4, 2.0, 1.8, 1.3, "内部逻辑", fc="#EEEEEE", ec="#666666", fs=8.5)
    _rbox(ax, 8.8, 2.0, 1.8, 1.3, "内部逻辑", fc="#EEEEEE", ec="#666666", fs=8.5)
    for y in (3.2, 2.5, 1.8):
        ax.add_patch(plt_rect(3.45, y, 0.45, 0.45, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
        ax.add_patch(plt_rect(8.0, y, 0.45, 0.45, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    _arrow2(ax, (3.9, 2.72), (8.0, 2.72), color=ORANGE, lw=1.8)
    ax.text(5.95, 2.98, "板级走线：1 移出 $\\to$ B 的 BSC 捕获", ha="center", fontsize=8.2, color=ORANGE)
    ax.text(5.95, 2.42, "再从 TDO 移回比对：开路 / 短路 / 桥接都能查出", ha="center",
            fontsize=8.2, color="#555555")
    _arrow2(ax, (0.1, 2.9), (0.6, 2.9), color=PRIMARY, lw=1.3)
    ax.text(0.05, 3.18, "TDI", ha="left", fontsize=8.5, color=PRIMARY)
    _wire(ax, [(4.0, 1.5), (4.0, 1.0), (9.0, 1.0), (9.0, 1.5)], color=PRIMARY, lw=1.0, ls=":")
    ax.text(6.5, 0.7, "JTAG 链：A 的 BSR $\\to$ A 的 TDO $\\to$ B 的 TDI $\\to$ B 的 BSR",
            ha="center", fontsize=8, color=PRIMARY)
    _arrow2(ax, (11.4, 2.9), (11.9, 2.9), color=SECONDARY, lw=1.3)
    ax.text(11.6, 3.18, "TDO", ha="right", fontsize=8.5, color=SECONDARY)
    tags = ["互连测试（主图）", "器件测试", "配置编程（FPGA/CPLD）", "调试与故障定位"]
    for i, t in enumerate(tags):
        x = 0.4 + i * 2.9
        _rbox(ax, x, 0.05, 2.65, 0.48, t, fc="#FFF6CC" if i == 0 else "#F4F4F4",
              ec=ORANGE if i == 0 else GREY, fs=7.8)
    return save(fig, "4.15", "bs-board-test", output_dir)


TAP_DOT = r"""
digraph tap {
  rankdir=LR;
  bgcolor="transparent";
  label="TAP 控制器 16 状态：边标 TMS 值（0 或 1），蓝粗线为主路径";
  labelloc="t";
  fontsize=12;
  nodesep=0.28;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.10,0.05", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65, fontsize=9];

  TLR  [label="Test-Logic-Reset\n(TLR)", fillcolor="#F8D7DA", color="#D55E00"];
  RTI  [label="Run-Test/Idle\n(RTI)", fillcolor="#E8F5EE", color="#009E73"];

  subgraph cluster_dr {
    label="DR 扫描（数据寄存器）";
    style="dashed"; color="#999999"; fontsize=10;
    SDR  [label="Select-DR-Scan"];
    CDR  [label="Capture-DR"];
    SHDR [label="Shift-DR"];
    E1DR [label="Exit1-DR"];
    PDR  [label="Pause-DR"];
    E2DR [label="Exit2-DR"];
    UDR  [label="Update-DR"];
  }
  subgraph cluster_ir {
    label="IR 扫描（指令寄存器）";
    style="dashed"; color="#999999"; fontsize=10;
    SIR  [label="Select-IR-Scan"];
    CIR  [label="Capture-IR"];
    SHIR [label="Shift-IR"];
    E1IR [label="Exit1-IR"];
    PIR  [label="Pause-IR"];
    E2IR [label="Exit2-IR"];
    UIR  [label="Update-IR"];
  }

  TLR -> RTI [label="0", color="#0072B2", penwidth=2.2];
  TLR -> TLR [label="1"];
  RTI -> RTI [label="0"];
  RTI -> SDR [label="1", color="#0072B2", penwidth=2.2];
  SDR -> CDR [label="0", color="#0072B2", penwidth=2.2];
  SDR -> SIR [label="1"];
  CDR -> SHDR [label="0", color="#0072B2", penwidth=2.2];
  CDR -> E1DR [label="1"];
  SHDR -> SHDR [label="0"];
  SHDR -> E1DR [label="1"];
  E1DR -> PDR [label="0"];
  E1DR -> UDR [label="1", color="#0072B2", penwidth=2.2];
  PDR -> PDR [label="0"];
  PDR -> E2DR [label="1"];
  E2DR -> SHDR [label="0"];
  E2DR -> UDR [label="1"];
  UDR -> RTI [label="0", color="#0072B2", penwidth=2.2];
  UDR -> SDR [label="1"];
  SIR -> CIR [label="0"];
  SIR -> TLR [label="1"];
  CIR -> SHIR [label="0"];
  CIR -> E1IR [label="1"];
  SHIR -> SHIR [label="0"];
  SHIR -> E1IR [label="1"];
  E1IR -> PIR [label="0"];
  E1IR -> UIR [label="1"];
  PIR -> PIR [label="0"];
  PIR -> E2IR [label="1"];
  E2IR -> SHIR [label="0"];
  E2IR -> UIR [label="1"];
  UIR -> RTI [label="0"];
  UIR -> SDR [label="1"];
}
"""


def _tap_fsm(output_dir: Path | None) -> Path:
    """6.4 TAP 控制器 16 状态机；蓝粗线为 TMS=1 前进、0 退回的主路径。"""
    return save_dot(TAP_DOT, "4.15", "tap-fsm", output_dir)


def _bist_architecture(output_dir: Path | None) -> Path:
    """7.2 BIST 基本结构：控制器 + TPG(LFSR) + CUT + ORA(MISR)。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    _canvas(ax, (0, 12), (0, 5.6),
            "BIST 三件套：出题（TPG）、被测电路（CUT）、判卷（ORA）")
    _rbox(ax, 4.4, 4.3, 3.2, 0.85, "BIST 控制器\nstart / done / SE / CLK",
          fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _rbox(ax, 0.5, 1.9, 2.4, 1.2, "TPG\nLFSR 伪随机向量", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _rbox(ax, 4.4, 1.9, 3.2, 1.2, "CUT 被测电路\n组合逻辑 + 扫描链",
          fc="#EEEEEE", ec="#666666", fs=8.5)
    _rbox(ax, 9.1, 1.9, 2.4, 1.2, "ORA\nMISR 压缩签名", fc="#F3E8F2", ec=PURPLE, fs=8.5)
    _rbox(ax, 9.4, 0.3, 1.8, 0.7, "pass / fail", fc="#E8F5EE", ec=GREEN, fs=8.8)
    _arrow2(ax, (2.9, 2.5), (4.4, 2.5), color=PRIMARY, lw=1.6)
    ax.text(3.65, 2.72, "测试向量", ha="center", fontsize=8.2, color=PRIMARY)
    _arrow2(ax, (7.6, 2.5), (9.1, 2.5), color=PURPLE, lw=1.6)
    ax.text(8.35, 2.72, "响应", ha="center", fontsize=8.2, color=PURPLE)
    _arrow2(ax, (10.3, 1.9), (10.3, 1.0), color=GREEN, lw=1.4)
    ax.text(10.45, 1.45, "签名比对", ha="left", fontsize=8, color=GREEN)
    for x0, y0, x1, y1 in ((5.0, 4.3, 1.7, 3.1), (6.0, 4.3, 6.0, 3.1), (8.0, 4.3, 10.3, 3.1)):
        _arrow2(ax, (x0, y0), (x1, y1), color=ORANGE, lw=1.0, ls="--")
    ax.text(1.6, 4.5, "控制：启动 / 停止、SE、时钟", ha="center", fontsize=7.8, color=ORANGE)
    ax.text(0.5, 0.75, "芯片自己出题、自己判卷，测试机只负责喊开始和读 pass/fail",
            fontsize=8.3)
    return save(fig, "4.15", "bist-architecture", output_dir)


def _lfsr_4bit(output_dir: Path | None) -> Path:
    """7.3 4 位 LFSR（x^4+x+1）：15 个非零状态循环，0000 是死锁态。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.8)
    _canvas(ax, (0, 10), (-1.7, 6.4), "4 位 LFSR（x$^4$ + x + 1）：反馈 = Q1 xor Q4")
    xs = [2.2, 3.8, 5.4, 7.0]
    names = ["Q1", "Q2", "Q3", "Q4"]
    for x, name in zip(xs, names):
        _rbox(ax, x, 3.4, 1.1, 0.9, name, fc="#EAF2F8", ec=PRIMARY, fs=9.5)
    for i in (3, 2, 1):
        _arrow2(ax, (xs[i], 3.85), (xs[i - 1] + 1.1, 3.85), color="#333333", lw=1.3)
    _rbox(ax, 4.6, 1.55, 1.0, 0.7, "XOR", fc="#FFF4E0", ec=ORANGE, fs=9)
    _wire(ax, [(2.75, 3.4), (2.75, 1.9), (4.6, 1.9)], color=ORANGE, lw=1.2)
    _wire(ax, [(7.55, 3.4), (7.55, 1.9), (5.6, 1.9)], color=ORANGE, lw=1.2)
    _wire(ax, [(5.6, 1.9), (8.6, 1.9), (8.6, 3.85)], color=ORANGE, lw=1.2)
    _arrow2(ax, (8.6, 3.85), (8.1, 3.85), color=ORANGE, lw=1.2)
    ax.text(5.1, 1.15, "反馈 = Q1 xor Q4（抽头对应 x$^4$ + x + 1）", ha="center",
            fontsize=8.5, color=ORANGE)
    ax.text(8.35, 4.15, "D", fontsize=8.5, color=ORANGE)

    states = [
        ["1000", "0001", "0011", "0111", "1111"],
        ["1110", "1101", "1010", "0101", "1011"],
        ["0110", "1100", "1001", "0010", "0100"],
    ]
    ys = [0.55, -0.05, -0.65]
    for r, row in enumerate(states):
        line = "  $\\to$  ".join(row)
        if r == 2:
            line = line + "  $\\to$  回到 1000"
        ax.text(0.5, ys[r], line, ha="left", va="center", fontsize=10)
    ax.text(0.5, -1.35, "全 0 状态 0000 是死锁：异或输出恒为 0，永远跳不出去",
            ha="left", fontsize=8.8, color=SECONDARY)
    return save(fig, "4.15", "lfsr-4bit", output_dir)


def _misr_signature(output_dir: Path | None) -> Path:
    """7.4 MISR：3 位线性反馈压缩，3 拍正常签名 111，注入 1 位错误后变 011。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8, gridspec_kw={"width_ratios": [1.3, 1.0]})
    _canvas(ax1, (0, 11.4), (0, 6.2), "(a) 3 位 MISR：每拍输入异或进寄存器", fs=9.5)
    xs = [3.2, 5.6, 8.0]
    names = ["R1", "R2", "R3"]
    for x, name in zip(xs, names):
        _rbox(ax1, x, 3.2, 1.0, 0.9, name, fc="#F3E8F2", ec=PURPLE, fs=9.5)
    # 输入异或门
    _rbox(ax1, 1.55, 3.25, 0.85, 0.6, "XOR", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _arrow2(ax1, (2.4, 3.55), (3.2, 3.55), color="#333333", lw=1.2)
    _arrow2(ax1, (4.2, 3.55), (4.4, 3.55), color="#333333", lw=1.2)
    _rbox(ax1, 4.4, 3.25, 0.8, 0.6, "XOR", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _arrow2(ax1, (5.2, 3.4), (5.6, 3.4), color="#333333", lw=1.2)
    _arrow2(ax1, (6.6, 3.55), (6.8, 3.55), color="#333333", lw=1.2)
    _rbox(ax1, 6.8, 3.25, 0.8, 0.6, "XOR", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _arrow2(ax1, (7.6, 3.4), (8.0, 3.4), color="#333333", lw=1.2)
    # X1 / X2 / X3
    _arrow2(ax1, (2.0, 4.9), (2.0, 3.85), color=PRIMARY, lw=1.2)
    ax1.text(2.0, 5.1, "X1", ha="center", fontsize=9, color=PRIMARY)
    _arrow2(ax1, (4.8, 4.15), (4.8, 3.85), color=PRIMARY, lw=1.2)
    ax1.text(4.8, 4.3, "X2", ha="center", fontsize=9, color=PRIMARY)
    _arrow2(ax1, (7.2, 4.15), (7.2, 3.85), color=PRIMARY, lw=1.2)
    ax1.text(7.2, 4.3, "X3", ha="center", fontsize=9, color=PRIMARY)
    # 反馈 f = R2 xor R3
    _rbox(ax1, 9.6, 4.15, 0.95, 0.65, "XOR", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _wire(ax1, [(6.1, 4.1), (6.1, 4.5), (9.6, 4.5)], color=ORANGE, lw=1.2)
    _wire(ax1, [(8.5, 4.1), (8.5, 4.5), (9.6, 4.5)], color=ORANGE, lw=1.2)
    ax1.plot([6.1, 8.5], [4.5, 4.5], "o", color=ORANGE, ms=4)
    _wire(ax1, [(10.55, 4.475), (11.0, 4.475), (11.0, 5.65), (1.1, 5.65), (1.1, 3.55), (1.55, 3.55)],
          color=ORANGE, lw=1.2)
    _arrow2(ax1, (1.15, 3.55), (1.55, 3.55), color=ORANGE, lw=1.2)
    ax1.text(9.9, 5.3, "f = R2 xor R3", ha="center", fontsize=8.2, color=ORANGE)
    ax1.text(0.4, 1.5, "S_new = S_old xor Input（通过线性反馈）", ha="left", fontsize=9, color=PURPLE)

    ax2.axis("off")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_title("(b) 3 拍后签名对比", fontsize=9.5)
    ax2.text(0.05, 0.9, "拍  输入     状态", fontsize=8.5)
    rows = [("1", "110", "110"), ("2", "011", "100"), ("3", "101", "111")]
    for i, (k, inp, st) in enumerate(rows):
        y = 0.78 - i * 0.13
        ax2.text(0.05, y, f" {k}   {inp}      {st}", fontsize=8.8, family="monospace")
    ax2.text(0.05, 0.42, "金标准签名：111", fontsize=9.2, color=GREEN)
    ax2.text(0.05, 0.30, "第 2 拍 X3 翻转（1 变 0）：", fontsize=8.3, color=SECONDARY)
    ax2.text(0.05, 0.20, "  拍 2 状态 101，拍 3 状态 011", fontsize=8.3)
    ax2.text(0.05, 0.08, "签名 011 与 111 不同 $\\to$ 判失败", fontsize=8.8, color=SECONDARY)
    return save(fig, "4.15", "misr-signature", output_dir)


def _mem_fault_models(output_dir: Path | None) -> Path:
    """8.2 存储器故障模型：4x4 阵列上标出 SAF、TF、CF、NPSF。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    _canvas(ax, (0, 12), (0, 5.2), "存储器阵列里的四类故障")
    cell = 0.85
    x0, y0 = 0.6, 0.9
    for r in range(4):
        for c in range(4):
            x = x0 + c * cell
            y = y0 + (3 - r) * cell
            fc, ec, txt = "#F4F4F4", "#BBBBBB", ""
            if (r, c) == (3, 0):
                fc, ec, txt = "#F8D7DA", SECONDARY, "SAF"
            elif (r, c) == (2, 3):
                fc, ec, txt = "#FFF4E0", ORANGE, "TF"
            elif (r, c) == (1, 1):
                fc, ec, txt = "#EAF2F8", PRIMARY, "CF"
            elif (r, c) == (1, 0):
                fc, ec, txt = "#FDF2E0", PRIMARY, "写"
            elif r in (2, 3) and c in (1, 2):
                fc, ec = "#F3E8F2", PURPLE
            ax.add_patch(plt_rect(x, y, cell - 0.08, cell - 0.08, facecolor=fc, edgecolor=ec, lw=1.2))
            if txt:
                ax.text(x + (cell - 0.08) / 2, y + (cell - 0.08) / 2, txt, ha="center",
                        va="center", fontsize=8.5, color=ec)
    ax.add_patch(plt_rect(x0 + 1 * cell - 0.05, y0 - 0.05, 2 * cell, 2 * cell,
                          facecolor="none", edgecolor=PURPLE, lw=1.8, ls="--"))
    ax.text(x0 + 2 * cell, y0 - 0.3, "NPSF：邻域图形敏感", ha="center",
            fontsize=8.2, color=PURPLE)
    legend = [
        ("SAF：存储单元固定为 0 或 1", SECONDARY),
        ("TF：写 1 后仍读 0（跳变失败）", ORANGE),
        ("CF：写邻格（写）会牵连本格翻转", PRIMARY),
        ("NPSF：本格读出取决于邻域图形", PURPLE),
    ]
    for i, (t, c) in enumerate(legend):
        y = 4.45 - i * 0.42
        ax.text(5.2, y, "■", fontsize=9, color=c, va="center")
        ax.text(5.55, y, t, fontsize=8.3, va="center")
    ax.text(0.6, 0.18, "阵列中的每个格子都可能成为故障点，March 算法用固定的读写序列逐个扫过",
            fontsize=8)
    return save(fig, "4.15", "mem-fault-models", output_dir)


def _march_c(output_dir: Path | None) -> Path:
    """8.3 March C-：6 趟递增/递减遍历，约 10n 次操作。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.9)
    _canvas(ax, (0, 12), (0, 5.6), "March C-：6 趟遍历，地址先增后减")
    steps = [
        ("1. 写 0", "w0", "up"),
        ("2. 读 0 写 1", "r0, w1", "up"),
        ("3. 读 1 写 0", "r1, w0", "up"),
        ("4. 读 0 写 1", "r0, w1", "down"),
        ("5. 读 1 写 0", "r1, w0", "down"),
        ("6. 读 0", "r0", "down"),
    ]
    xl, xr = 3.0, 9.6
    ax.plot([xl, xl], [0.9, 5.15], color=GREY, ls=":", lw=1.0)
    ax.plot([xr, xr], [0.9, 5.15], color=GREY, ls=":", lw=1.0)
    ax.text(xl, 5.35, "地址 0", ha="center", fontsize=8, color="#555555")
    ax.text(xr, 5.35, "地址 n-1", ha="center", fontsize=8, color="#555555")
    for i, (name, ops, d) in enumerate(steps):
        y = 4.85 - i * 0.7
        ax.text(0.4, y, name, va="center", fontsize=8.8)
        if d == "up":
            _arrow2(ax, (xl, y), (xr, y), color=PRIMARY, lw=1.6)
        else:
            _arrow2(ax, (xr, y), (xl, y), color=ORANGE, lw=1.6)
        ax.text((xl + xr) / 2, y + 0.12, ops, ha="center", va="bottom", fontsize=8.2,
                color=PRIMARY if d == "up" else ORANGE)
    ax.text(6.3, 0.48,
            "每趟扫过全部 n 个单元；6 趟合计约 10n 次操作，覆盖 SAF、TF、部分 CF/NPSF",
            ha="center", fontsize=8.2)
    return save(fig, "4.15", "march-c", output_dir)


def _mbist_architecture(output_dir: Path | None) -> Path:
    """8.4 MBIST 架构：控制器 + 地址/数据生成器 + 比较器 + SRAM 阵列。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    _canvas(ax, (0, 12), (0, 6.0), "MBIST：用状态机按 March 算法自动读写成千上万个单元")
    _rbox(ax, 4.3, 4.8, 3.2, 0.8, "BIST 控制器", fc="#FFF4E0", ec=ORANGE, fs=9)
    _rbox(ax, 0.5, 3.3, 2.0, 0.8, "地址生成器\n递增 / 递减", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _rbox(ax, 0.5, 1.9, 2.0, 0.8, "数据生成器\n写 0 / 写 1", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _rbox(ax, 0.5, 0.2, 2.0, 0.8, "比较器\n读回数据比对", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _rbox(ax, 3.0, 1.9, 1.2, 1.5, "MUX\n功能/测试", fc="#F4F4F4", ec=GREY, fs=8.2)
    _rbox(ax, 5.4, 1.7, 2.6, 2.0, "SRAM 阵列\nn 个存储单元", fc="#F7FAFC", ec=PRIMARY, fs=9)
    _rbox(ax, 9.0, 0.2, 1.7, 0.8, "pass / fail", fc="#E8F5EE", ec=GREEN, fs=8.8)
    _arrow2(ax, (2.5, 3.7), (3.0, 3.1), color=PRIMARY, lw=1.3)
    _arrow2(ax, (2.5, 2.3), (3.0, 2.5), color=PRIMARY, lw=1.3)
    _arrow2(ax, (4.2, 2.65), (5.4, 2.65), color="#333333", lw=1.4)
    ax.text(4.8, 2.85, "地址/数据", ha="center", fontsize=7.6)
    # SRAM 读回数据 -> 比较器
    _wire(ax, [(6.7, 1.7), (6.7, 0.95), (2.5, 0.95)], color=GREEN, lw=1.3)
    _arrow2(ax, (2.55, 0.95), (2.5, 0.6), color=GREEN, lw=1.3)
    ax.text(4.5, 1.1, "读回数据", ha="center", fontsize=7.8, color=GREEN)
    _arrow2(ax, (2.5, 0.6), (9.0, 0.6), color=GREEN, lw=1.2)
    ax.text(5.9, 0.72, "比对结果", ha="center", fontsize=7.8, color=GREEN)
    # 控制虚线
    _arrow2(ax, (4.3, 5.0), (1.5, 4.1), color=ORANGE, lw=1.0, ls="--")
    _arrow2(ax, (7.5, 5.0), (6.7, 3.7), color=ORANGE, lw=1.0, ls="--")
    ax.text(5.7, 4.45, "控制：算法步、地址方向、读 / 写", ha="center", fontsize=7.8, color=ORANGE)
    # 功能路径
    ax.text(3.6, 5.75, "功能地址 / 数据", ha="center", fontsize=7.8, color="#555555")
    _arrow2(ax, (3.6, 5.55), (3.6, 3.4), color=GREY, lw=1.0, ls=":")
    return save(fig, "4.15", "mbist-architecture", output_dir)


def _fault_coverage_ratio(output_dir: Path | None) -> Path:
    """9.1 故障覆盖率：1000 个故障检出 920 个得 92%；补向量收益递减。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, gridspec_kw={"width_ratios": [1.0, 1.15]})
    rng = np.random.default_rng(7)
    mask = np.ones((10, 10), dtype=int)
    idx = rng.choice(100, size=8, replace=False)
    mask.flat[idx] = 0
    colors = ["#D9F0E4" if v else "#F8D7DA" for v in mask.flatten()]
    texts = [["" for _ in range(10)] for _ in range(10)]
    heatmap(ax1, mask, texts=texts, cell_colors=colors, fontsize=7)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.set_title("100 个故障：92 个检出（绿），8 个漏掉（红）", fontsize=8.8)
    vectors = np.array([10, 20, 40, 80, 120, 180, 260, 400, 600])
    cov = np.array([38, 58, 72, 82, 87, 90, 91.5, 92, 92.2])
    ax2.plot(vectors, cov, "o-", color=PRIMARY, lw=1.8, ms=4)
    ax2.axhline(92, color=GREY, ls="--", lw=1.0)
    ax2.text(430, 93.4, "920 / 1000 = 92%", fontsize=8.2, color="#555555")
    ax2.set_xlim(0, 620)
    ax2.set_ylim(30, 100)
    ax2.set_xlabel("测试向量数")
    ax2.set_ylabel("累计故障覆盖率 (%)")
    ax2.grid(True, ls="--")
    ax2.set_title("向量越多覆盖率越高，后段收益递减", fontsize=8.8)
    return save(fig, "4.15", "fault-coverage-ratio", output_dir)


def _coverage_targets(output_dir: Path | None) -> Path:
    """9.2 测试覆盖率目标：不同应用对故障覆盖率的要求（横轴从 90% 起）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.2)
    apps = ["消费电子", "工业控制", "汽车电子", "航空航天", "医疗器件"]
    vals = [95.0, 98.0, 99.0, 99.5, 99.9]
    colors = [SKY, GREEN, ORANGE, PURPLE, SECONDARY]
    y = np.arange(len(apps))
    ax.barh(y, [v - 90 for v in vals], left=90, color=colors, height=0.55)
    for yi, v in zip(y, vals):
        ax.text(v + 0.08, yi, f"{v}%", va="center", fontsize=8.8)
    ax.set_yticks(y, apps)
    ax.set_xlim(90, 100.6)
    ax.set_xlabel("目标故障覆盖率 (%)（横轴从 90% 起，放大后几个百分点的差别）")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("应用越安全关键，要求的覆盖率越逼近 100%", fontsize=10)
    return save(fig, "4.15", "coverage-targets", output_dir)


def _yield_vs_area(output_dir: Path | None) -> Path:
    """9.3 良率与缺陷密度：Y = exp(-A D0)，面积或缺陷密度越大良率越低。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.4)
    A = np.linspace(0, 5, 400)
    for d, c in ((0.1, GREEN), (0.3, PRIMARY), (0.5, ORANGE), (1.0, SECONDARY)):
        ax.plot(A, np.exp(-A * d) * 100, color=c, lw=1.8, label=f"$D_0$ = {d} / cm$^2$")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 105)
    ax.set_xlabel("芯片面积 A (cm$^2$)")
    ax.set_ylabel("良率 Y (%)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.set_title("良率随面积和缺陷密度指数下降", fontsize=10)
    yv = np.exp(-2 * 0.3) * 100
    ax.plot([2], [yv], "o", color=PRIMARY, ms=6)
    ax.annotate("A=2 cm$^2$, $D_0$=0.3 $\\to$ 55%", xy=(2, yv), xytext=(2.35, 68),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    return save(fig, "4.15", "yield-vs-area", output_dir)


def _wafer_yield_map(output_dir: Path | None) -> Path:
    """10.2 良率分析：晶圆图上随机、边缘环、簇状三种缺陷分布模式。"""
    fig, axes = panel_grid(3, width=3.1, height=3.2)
    rng = np.random.default_rng(11)
    grid = [
        (x, y)
        for x in np.linspace(-0.95, 0.95, 17)
        for y in np.linspace(-0.95, 0.95, 17)
        if x * x + y * y <= 0.95 ** 2
    ]
    th = np.linspace(0, 2 * np.pi, 300)
    titles = ["(a) 随机分布", "(b) 边缘环状", "(c) 簇状（系统性）"]
    for ax, title, mode in zip(axes, titles, ["random", "edge", "cluster"]):
        ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.2)
        xs, ys, cs = [], [], []
        for (x, y) in grid:
            r = np.hypot(x, y)
            if mode == "random":
                fail = rng.random() < 0.08
            elif mode == "edge":
                fail = r > 0.82 and rng.random() < 0.65
            else:
                fail = np.hypot(x - 0.28, y + 0.22) < 0.34 and rng.random() < 0.8
            xs.append(x)
            ys.append(y)
            cs.append(SECONDARY if fail else "#CFE6F7")
        ax.scatter(xs, ys, c=cs, s=18, marker="s", edgecolors="none")
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.15, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9.5)
    fig.suptitle("晶圆图上的缺陷分布模式：随机 / 边缘 / 簇状，指向不同良率根因", fontsize=10)
    return save(fig, "4.15", "wafer-yield-map", output_dir)
