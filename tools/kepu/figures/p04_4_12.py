"""4.12 时序分析：建立/保持窗口、时钟路径与 STA 全流程。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.12"]


def _waveform(ax):
    t = np.linspace(0, 1.45, 3000)
    t_launch = 0.08
    t_capture = 1.12
    t_data = 0.17
    t_arrive = 0.77
    t_setup = 0.05
    t_hold = 0.04

    launch = 3.2 + 0.3 * ((t >= t_launch) & (t < t_launch + 0.5))
    capture = 2.2 + 0.3 * ((t >= t_capture) & (t < t_capture + 0.5))
    data = 0.9 + 0.3 * (t >= t_data)

    ax.step(t, launch, where="post", color=PRIMARY, linewidth=1.4)
    ax.step(t, capture, where="post", color=PRIMARY, linewidth=1.4)
    ax.step(t, data, where="post", color=ACCENT, linewidth=1.8)

    ax.axvline(t_capture, color=SECONDARY, linestyle="--", linewidth=1.0)
    ax.axvspan(t_capture - t_setup, t_capture, color=OKABE_ITO["orange"], alpha=0.25)
    ax.axvspan(t_capture, t_capture + t_hold, color=OKABE_ITO["reddish_purple"], alpha=0.25)

    ax.text(-0.04, 3.35, "发射时钟", ha="right", va="center", fontsize=9)
    ax.text(-0.04, 2.35, "捕获时钟", ha="right", va="center", fontsize=9)
    ax.text(-0.04, 1.05, "数据 D", ha="right", va="center", fontsize=9)

    def arrow(x0, x1, y, text, color="#444444"):
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="<->", color=color, lw=1.0))
        ax.text((x0 + x1) / 2, y + 0.09, text, ha="center", fontsize=8, color=color)

    arrow(t_launch, t_data, 1.55, "$T_{cq}$")
    arrow(t_data, t_arrive, 1.55, "$T_{logic}$")
    arrow(t_arrive, t_capture - t_setup, 0.55, "建立裕量 0.30 ns", ACCENT)

    ax.text((t_capture - t_setup + t_capture) / 2, 2.75, "建立窗", ha="center", fontsize=8)
    ax.text((t_capture + t_capture + t_hold) / 2, 1.45, "保持窗", ha="center", fontsize=8)
    ax.set_xlim(0, 1.45)
    ax.set_ylim(0.2, 3.9)
    ax.set_xlabel("时间 (ns)")
    ax.set_yticks([])
    ax.set_title("建立/保持检查：数据到达时间与捕获沿的时间关系", fontsize=11)
    ax.grid(True, axis="x", linestyle="--", alpha=0.5)


def _clock_path(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    def box(x, y, w, h, text, color="#EAF2F8", edge=PRIMARY):
        from matplotlib.patches import FancyBboxPatch

        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                    facecolor=color, edgecolor=edge, linewidth=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)

    def arrow(x0, y0, x1, y1, color="#444444", text=None, tx=None, ty=None):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1))
        if text:
            ax.text(tx if tx is not None else (x0 + x1) / 2,
                    ty if ty is not None else (y0 + y1) / 2 + 0.12,
                    text, ha="center", fontsize=8, color=color)

    box(0.3, 1.75, 1.5, 0.8, "时钟源")
    box(2.7, 3.0, 1.7, 0.8, "发射触发器")
    box(6.0, 3.0, 1.8, 0.8, "捕获触发器")
    box(4.7, 3.0, 1.0, 0.8, "组合逻辑", "#FFF4E0", SECONDARY)
    box(2.65, 1.35, 0.7, 0.55, "缓冲器", "#EEEEEE", "#777777")
    box(6.8, 1.35, 0.7, 0.55, "缓冲器", "#EEEEEE", "#777777")

    arrow(1.8, 2.15, 3.55, 3.0, PRIMARY, "$T_{launch}$", 2.55, 2.62)
    arrow(1.8, 2.15, 6.8, 1.62, PRIMARY)
    arrow(7.15, 1.9, 6.9, 3.0, PRIMARY, "$T_{capture}$", 7.45, 2.48)
    arrow(4.4, 3.4, 4.7, 3.4, ACCENT, "$T_{cq}$", 4.55, 3.95)
    arrow(5.7, 3.4, 6.0, 3.4, SECONDARY, "$T_{logic}$", 5.85, 3.95)

    ax.text(5.0, 0.55, "发射与捕获时钟各走一条时钟树：路径延迟差 $T_{capture}-T_{launch}$ 直接进入建立/保持不等式",
            ha="center", fontsize=9, color="#444444")
    ax.set_title("时钟路径：同一时钟源，两条不同的到达路径", fontsize=11)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.12）：按小节补齐图解
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    dot_graph,
    flow_nodes,
    heatmap,
    panel_grid,
    plt_rect,
    point,
    save,
    timing,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                                facecolor=fc, edgecolor=ec, linewidth=1.2))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _arr(ax, p0, p1, color="#444444", lw=1.1, rad=0.0, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                                connectionstyle="arc3,rad=%.2f" % rad))


def _blank(ax, xlim, ylim, title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)


# 2.2 STA 与动态仿真 ---------------------------------------------------------


def _sta_vs_sim(output_dir: Path | None) -> Path:
    """2.2 覆盖范围：STA 穷举全部路径，动态仿真只走激励覆盖到的路径。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.3)
    panels = [
        (ax1, "STA：穷举全部路径，逐条算裕量", set(range(8)),
         "不依赖测试向量：每条路径都给出到达与要求", "已算"),
        (ax2, "动态仿真：只走到激励碰过的路径", {2, 5},
         "没被激励覆盖的路径，仿真不会报错", "覆盖"),
    ]
    for ax, title, covered, note, ok_text in panels:
        _blank(ax, (0, 8.6), (0, 9.8), title)
        for i in range(8):
            y = 8.6 - i * 1.0
            ok = i in covered
            c = PRIMARY if ok else GREY
            ls = "-" if ok else ":"
            ax.text(0.1, y, "P%d" % (i + 1), ha="left", va="center", fontsize=8.5, color="#333333")
            _arr(ax, (0.85, y), (5.6, y), color=c, lw=1.7 if ok else 1.0, ls=ls)
            ax.text(5.85, y, ok_text if ok else "未覆盖", ha="left", va="center", fontsize=8.5,
                    color=PRIMARY if ok else GREY)
        ax.text(4.3, 0.1, note, ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.12", "sta-vs-sim-coverage", output_dir)


# 3.2 保持时间检查 -----------------------------------------------------------


def _hold_window_check(output_dir: Path | None) -> Path:
    """3.2 保持检查：同一时钟沿比较数据最早到达与保持窗终点（数值取自本章算一遍）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    cases = [
        (ax1, "满足：数据 770 ps 到达，晚于保持窗终点 160 ps", 900,
         [("$T_{launch}$", 0, 80, SKY), ("$T_{cq}$", 80, 170, ORANGE), ("$T_{logic}$", 170, 770, PRIMARY)],
         (3.25, 3.7, 3.25), 120, 40, 610, True),
        (ax2, "违例：数据 50 ps 就到达，早于保持窗起点 100 ps", 220,
         [("$T_{cq}$", 0, 30, ORANGE), ("$T_{logic}$", 30, 50, PRIMARY)],
         (3.25, 3.7), 100, 40, -90, False),
    ]
    for ax, title, xmax, segs, ytxts, t_cap, t_hold, slack, ok in cases:
        _blank(ax, (0, xmax * 1.05), (0, 4.6), title)
        for (name, x0, x1, c), ytxt in zip(segs, ytxts):
            ax.add_patch(plt_rect(x0, 2.6, x1 - x0, 0.5, facecolor=c, alpha=0.85, edgecolor="white"))
            ax.text((x0 + x1) / 2, ytxt, name, ha="center", va="bottom", fontsize=8.5, color=c)
        arrival = segs[-1][2]
        ha = "center" if 0.18 * xmax < arrival < 0.82 * xmax else ("left" if arrival <= 0.18 * xmax else "right")
        ax.text(arrival, 2.45, "数据最早到达 %d ps" % arrival, ha=ha, va="top", fontsize=8.5, color=PRIMARY)
        ax.axvline(t_cap, color=SECONDARY, ls="--", lw=1.2)
        ax.add_patch(plt_rect(t_cap, 1.2, t_hold, 0.55, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=0.9))
        ax.text(t_cap + t_hold / 2, 1.85, "保持窗 %d ps" % t_hold, ha="center", va="bottom",
                fontsize=8.5, color=SECONDARY)
        ha_cap = "left" if t_cap < 0.3 * xmax else "center"
        ax.text(t_cap + (8 if ha_cap == "left" else 0), 4.05, "捕获沿 $T_{capture}$=%d ps" % t_cap,
                ha=ha_cap, va="bottom", fontsize=8.5, color=SECONDARY)
        x0, x1 = (t_cap + t_hold, arrival) if ok else (arrival, t_cap + t_hold)
        c = GREEN if ok else "#D55E00"
        ax.annotate("", xy=(x1, 0.55), xytext=(x0, 0.55),
                    arrowprops=dict(arrowstyle="<->", color=c, lw=1.2))
        ax.text((x0 + x1) / 2, 0.68, "保持裕量 %+d ps" % slack, ha="center", fontsize=8.5, color=c,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    return save(fig, "4.12", "hold-window-check", output_dir)


# 3.3 建立与保持的关系 -------------------------------------------------------


def _slack_vs_period(output_dir: Path | None) -> Path:
    """3.3 降频只修建立：建立裕量随周期线性上涨，保持裕量不变（数值取自算一遍）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    tclk = np.linspace(400, 1600, 400)
    ax1.plot(tclk, tclk - 700.0, color=PRIMARY, lw=1.8, label="建立裕量 $=T_{clk}-700$ ps")
    ax1.plot(tclk, np.full_like(tclk, 610.0), color=SECONDARY, lw=1.8, ls="--",
             label="保持裕量 $=610$ ps（与 $T_{clk}$ 无关）")
    ax1.axhline(0, color=GREY, lw=0.9)
    ax1.axvline(700, color=GREY, ls=":", lw=1.0)
    ax1.axvspan(400, 700, color="#FDE8D7", alpha=0.6, lw=0)
    ax1.text(550, 850, "建立违例区\n降频可救", ha="center", fontsize=8.5, color=SECONDARY)
    point(ax1, 1000, 300, "1 GHz：建立 +300 ps", dx=12, dy=-26, color=PRIMARY)
    point(ax1, 1000, 610, "保持 +610 ps", dx=-100, dy=16, color=SECONDARY)
    ax1.set_xlim(400, 1600)
    ax1.set_ylim(-350, 1100)
    ax1.set_xlabel("时钟周期 $T_{clk}$ (ps)")
    ax1.set_ylabel("时序裕量 (ps)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title("降频：建立裕量线性上涨，保持裕量纹丝不动", fontsize=10)

    x = np.arange(2)
    w = 0.34
    ax2.bar(x - w / 2, [300, 610], width=w, color=PRIMARY, alpha=0.85, label="1 GHz（$T_{clk}$=1000 ps）")
    ax2.bar(x + w / 2, [1300, 610], width=w, color=ORANGE, alpha=0.85, label="0.5 GHz（$T_{clk}$=2000 ps）")
    for xi, v1, v2 in zip(x, [300, 610], [1300, 610]):
        ax2.text(xi - w / 2, v1 + 30, str(v1), ha="center", fontsize=8.5, color=PRIMARY)
        ax2.text(xi + w / 2, v2 + 30, str(v2), ha="center", fontsize=8.5, color=ORANGE)
    ax2.set_xticks(x)
    ax2.set_xticklabels(["建立裕量", "保持裕量"])
    ax2.set_ylim(0, 1600)
    ax2.set_ylabel("裕量 (ps)")
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="upper left")
    ax2.set_title("同一个设计，频率减半后的两项裕量", fontsize=10)
    return save(fig, "4.12", "slack-vs-period", output_dir)


# 4.1-4.4 四种时序路径 -------------------------------------------------------

_PATH_SPECS = {
    "in2reg": {
        "title": "输入到寄存器：输入延迟 + 逻辑 + 建立 $\\leq$ 周期",
        "blocks": [("in", "输入端口"), ("logic", "组合逻辑"), ("ff", "FF")],
        "terms": [("输入延迟", 200, SKY), ("组合逻辑", 600, PRIMARY), ("建立", 50, SECONDARY)],
        "limit": 1000, "limit_name": "$T_{clk}$=1000 ps", "slack": 150, "limit_desc": "一个时钟周期",
    },
    "reg2reg": {
        "title": "寄存器到寄存器：$T_{cq}$ + 逻辑 + 建立 $\\leq$ 周期",
        "blocks": [("ff", "FF1"), ("logic", "组合逻辑"), ("ff", "FF2")],
        "terms": [("$T_{cq}$", 90, ORANGE), ("组合逻辑", 600, PRIMARY), ("建立", 50, SECONDARY)],
        "limit": 1000, "limit_name": "$T_{clk}$=1000 ps", "slack": 260, "limit_desc": "一个时钟周期",
    },
    "reg2out": {
        "title": "寄存器到输出：$T_{cq}$ + 逻辑 + 输出延迟 $\\leq$ 周期",
        "blocks": [("ff", "FF"), ("logic", "组合逻辑"), ("out", "输出端口")],
        "terms": [("$T_{cq}$", 90, ORANGE), ("组合逻辑", 600, PRIMARY), ("输出延迟", 150, SKY)],
        "limit": 1000, "limit_name": "$T_{clk}$=1000 ps", "slack": 160, "limit_desc": "一个时钟周期",
    },
    "in2out": {
        "title": "输入到输出：输入延迟 + 逻辑 + 输出延迟 $\\leq$ 约束",
        "blocks": [("in", "输入端口"), ("logic", "组合逻辑"), ("out", "输出端口")],
        "terms": [("输入延迟", 200, SKY), ("组合逻辑", 600, PRIMARY), ("输出延迟", 150, SKY)],
        "limit": 1000, "limit_name": "$T_{constraint}$=1000 ps", "slack": 50, "limit_desc": "约束时间",
    },
}


def _path_schematic(ax, blocks, title):
    from matplotlib.patches import Rectangle

    _blank(ax, (0, 10), (0, 4.2), title)
    ax.add_patch(Rectangle((0.15, 0.6), 9.7, 3.15, facecolor="#FAFAFA", edgecolor=GREY, lw=1.0, ls="--"))
    ax.text(0.35, 3.8, "芯片边界", fontsize=8.5, color="#555555")
    widths = {"in": 1.6, "out": 1.6, "logic": 2.2, "ff": 1.4}
    total = sum(widths[k] for k, _ in blocks)
    gap = (9.4 - total) / (len(blocks) - 1)
    x = 0.4
    prev_end = None
    for kind, label in blocks:
        w = widths[kind]
        if kind == "ff":
            _box(ax, x, 1.65, w, 1.3, label, fc="#FDE8D7", ec=SECONDARY, fs=10)
            ax.plot([x + w * 0.3, x + w * 0.3 - 0.12, x + w * 0.3 + 0.12, x + w * 0.3],
                    [1.65, 1.42, 1.42, 1.65], color=SECONDARY, lw=1.1)
            ax.plot([x + w * 0.3, x + w * 0.3], [1.42, 1.1], color=SECONDARY, lw=1.1)
            ax.text(x + w * 0.3, 0.92, "CLK", ha="center", fontsize=8, color=SECONDARY)
        elif kind == "logic":
            _box(ax, x, 1.65, w, 1.3, label, fc="#FFF4E0", ec=ORANGE)
        else:
            _box(ax, x, 1.75, w, 1.1, label, fc="#EAF2F8", ec=PRIMARY, fs=8.5)
        if prev_end is not None:
            _arr(ax, (prev_end, 2.3), (x, 2.3), color=PRIMARY)
        prev_end = x + w
        x += w + gap


def _path_budget(ax, terms, limit, limit_name, slack, limit_desc):
    from matplotlib.patches import Rectangle

    _blank(ax, (0, limit * 1.18), (0, 5.2), "时间预算：各段耗时加起来，必须落在上限之内")
    y = 4.0
    start = 0
    for name, val, c in list(terms) + [("余量", slack, GREEN)]:
        ax.add_patch(Rectangle((start, y - 0.28), val, 0.56, facecolor=c, alpha=0.85, edgecolor="white"))
        ax.text(-0.03, y, name, ha="right", va="center", fontsize=9, transform=ax.get_yaxis_transform())
        ax.text(start + val + limit * 0.015, y, "%d ps" % val, ha="left", va="center", fontsize=8.5,
                color="#006644" if c == GREEN else c)
        start += val
        y -= 0.95
    ax.plot([limit, limit], [0.75, 4.5], color=SECONDARY, lw=1.5)
    ax.text(limit - limit * 0.012, 4.62, limit_name, ha="right", va="bottom", fontsize=9, color=SECONDARY)
    ax.text(limit * 0.5, 0.3,
            "三项耗时加起来 %d ps，比%s %d ps 少 %d ps"
            % (sum(v for _, v, _ in terms), limit_desc, limit, slack),
            ha="center", fontsize=8.5, color="#333333")


def _path_figure(slug, spec, output_dir):
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, gridspec_kw={"width_ratios": [1.05, 1.15]})
    _path_schematic(ax1, spec["blocks"], spec["title"])
    _path_budget(ax2, spec["terms"], spec["limit"], spec["limit_name"], spec["slack"], spec["limit_desc"])
    return save(fig, "4.12", slug, output_dir)


def _path_in2reg(output_dir: Path | None) -> Path:
    """4.1 输入到寄存器路径。"""
    return _path_figure("path-in2reg", _PATH_SPECS["in2reg"], output_dir)


def _path_reg2reg(output_dir: Path | None) -> Path:
    """4.2 寄存器到寄存器路径。"""
    return _path_figure("path-reg2reg", _PATH_SPECS["reg2reg"], output_dir)


def _path_reg2out(output_dir: Path | None) -> Path:
    """4.3 寄存器到输出路径。"""
    return _path_figure("path-reg2out", _PATH_SPECS["reg2out"], output_dir)


def _path_in2out(output_dir: Path | None) -> Path:
    """4.4 输入到输出路径。"""
    return _path_figure("path-in2out", _PATH_SPECS["in2out"], output_dir)


# 5.1 时序弧 -----------------------------------------------------------------


def _timing_arc_pins(output_dir: Path | None) -> Path:
    """5.1 时序弧：单元引脚之间的四类延迟/约束关系。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, gridspec_kw={"width_ratios": [1.15, 1.0]})
    _blank(ax1, (0, 10), (0, 5.6), "时序弧：引脚之间的延迟与约束关系")
    _box(ax1, 0.9, 3.5, 1.7, 1.3, "AND2", fc="#FFF4E0", ec=ORANGE)
    for y, name in ((4.4, "A"), (3.9, "B")):
        ax1.plot([0.35, 0.9], [y, y], color="#333333", lw=1.2)
        ax1.plot([0.35], [y], "o", ms=4, color="#333333")
        ax1.text(0.25, y, name, ha="right", va="center", fontsize=9)
    ax1.plot([2.6, 3.1], [4.15, 4.15], color="#333333", lw=1.2)
    ax1.plot([3.1], [4.15], "o", ms=4, color="#333333")
    ax1.text(3.25, 4.15, "Z", ha="left", va="center", fontsize=9)
    _arr(ax1, (0.5, 4.7), (3.05, 4.45), color=PRIMARY, rad=-0.35, lw=1.4)
    ax1.text(1.8, 5.05, "组合弧 A$\\to$Z", ha="center", fontsize=8.5, color=PRIMARY)

    _box(ax1, 5.4, 2.6, 2.4, 2.2, "DFF", fc="#FDE8D7", ec=SECONDARY)
    ax1.plot([4.8, 5.4], [4.1, 4.1], color="#333333", lw=1.2)
    ax1.text(4.7, 4.1, "D", ha="right", va="center", fontsize=9)
    ax1.plot([7.8, 8.4], [4.1, 4.1], color="#333333", lw=1.2)
    ax1.text(8.5, 4.1, "Q", ha="left", va="center", fontsize=9)
    ax1.plot([5.9, 5.9], [2.0, 2.6], color="#333333", lw=1.2)
    ax1.plot([5.9], [2.6], "o", ms=4, color="#333333")
    ax1.text(5.9, 1.72, "CK", ha="center", fontsize=9)
    _arr(ax1, (6.15, 2.85), (7.95, 3.95), color=GREEN, rad=-0.3, lw=1.4)
    ax1.text(7.7, 2.05, "时序弧 CK$\\to$Q", ha="center", fontsize=8.5, color=GREEN)
    _arr(ax1, (5.2, 3.95), (5.78, 2.82), color=ORANGE, rad=0.35, lw=1.4)
    ax1.text(3.9, 2.35, "约束弧：D 相对 CK\n（建立 / 保持）", ha="center", fontsize=8.5, color=ORANGE)

    _blank(ax2, (0, 10), (0, 5.6), "四类时序弧")
    items = [
        (PRIMARY, "组合弧（A$\\to$Z）", "输入引脚到输出引脚的延迟，查表得到"),
        (GREEN, "时序弧（CK$\\to$Q）", "时钟沿到输出变化：触发器的 $T_{cq}$"),
        (ORANGE, "建立约束弧（D 对 CK）", "数据须在时钟沿前 $T_{setup}$ 稳定"),
        (PURPLE, "保持约束弧（D 对 CK）", "数据须在时钟沿后 $T_{hold}$ 不变"),
    ]
    for i, (c, name, desc) in enumerate(items):
        y = 4.7 - i * 1.2
        ax2.text(0.15, y, "■", fontsize=9, color=c, va="center")
        ax2.text(0.65, y + 0.18, name, fontsize=9, color=c, va="center")
        ax2.text(0.65, y - 0.32, desc, fontsize=8, color="#444444", va="center")
    return save(fig, "4.12", "timing-arc-pins", output_dir)


# 5.2 延迟计算 ---------------------------------------------------------------


def _delay_nldm_elmore(output_dir: Path | None) -> Path:
    """5.2 延迟计算：NLDM 查表、RC 梯形网络与长度平方律。"""
    fig, axes = panel_grid(3, width=3.9, height=3.4)

    ax = axes[0]
    c = np.linspace(0, 100, 200)
    for slew, col in ((20, GREEN), (60, PRIMARY), (120, SECONDARY)):
        d = 40 + 0.25 * slew + (60 + 0.5 * slew) * (1 - np.exp(-c / 60))
        ax.plot(c, d, color=col, lw=1.8, label="$S_{in}$=%d ps" % slew)
    ax.set_xlabel("负载电容 $C_{load}$ (fF)")
    ax.set_ylabel("单元延迟 $D$ (ps)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("NLDM 查表：slew 越大、负载越重，延迟越长", fontsize=9.5)

    ax = axes[1]
    _blank(ax, (0, 10), (0, 6.2), "RC 梯形网络：每段电阻给下游所有电容充电")
    ax.text(0.3, 4.5, "驱动端", fontsize=8.5, ha="left", va="center")
    ax.plot([1.3, 1.9], [4.5, 4.5], color=PRIMARY, lw=1.6)
    x = 1.9
    for i in range(3):
        ax.add_patch(plt_rect(x, 4.25, 1.1, 0.5, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
        ax.text(x + 0.55, 4.5, "$R_%d$" % (i + 1), ha="center", va="center", fontsize=9)
        ax.plot([x + 1.1, x + 1.6], [4.5, 4.5], color=PRIMARY, lw=1.6)
        cx = x + 1.6
        ax.plot([cx, cx], [4.5, 3.3], color=PRIMARY, lw=1.3)
        ax.plot([cx - 0.35, cx + 0.35], [3.3, 3.3], color=PRIMARY, lw=2.0)
        ax.plot([cx - 0.35, cx + 0.35], [3.05, 3.05], color=PRIMARY, lw=2.0)
        ax.plot([cx, cx], [3.05, 2.75], color=PRIMARY, lw=1.3)
        ax.plot([cx - 0.28, cx + 0.28], [2.75, 2.75], color="#333333", lw=1.4)
        ax.text(cx + 0.18, 3.18, "$C_%d$" % (i + 1), fontsize=9, va="center")
        x += 2.6
    ax.text(0.3, 1.9, "$t_{Elmore}=R_1(C_1{+}C_2{+}C_3)+R_2(C_2{+}C_3)+R_3C_3$",
            fontsize=8.5, ha="left")
    ax.text(0.3, 1.2, "$R$=100 $\\Omega$、$C$=10 fF：100x30 + 100x20 + 100x10 = 6 ps",
            fontsize=8, ha="left", color="#444444")

    ax = axes[2]
    L = np.linspace(0.2, 4, 100)
    ax.plot(L, L ** 2, color=PRIMARY, lw=1.9, label="$RC \\propto L^2$")
    ax.plot(L, 4 * L, color=GREY, lw=1.3, ls="--", label="线性参考")
    point(ax, 2, 4, "长度 x2：延迟 x4", dx=-95, dy=8, color=PRIMARY)
    ax.set_xlabel("互连线长度 $L$（相对值）")
    ax.set_ylabel("互连延迟（相对值）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("长线：长度翻倍，延迟变 4 倍", fontsize=9.5)
    return save(fig, "4.12", "delay-nldm-elmore", output_dir)


# 6 最差/最佳情况 ------------------------------------------------------------


def _mmmc_corners(output_dir: Path | None) -> Path:
    """6 建立与保持各自取哪一对角组合（四象限表）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, gridspec_kw={"width_ratios": [1.45, 1.0]})
    slow_c = "#F6D7B0"
    fast_c = "#CFE4F5"
    heatmap(
        ax1,
        [[0, 1], [2, 3]],
        rows=["建立检查", "保持检查"],
        cols=["发射路径（数据出发）", "捕获路径（时钟采样）"],
        texts=[
            ["取最慢 Max\nSS / 低压 / 高温", "取最快 Min\nFF / 高压 / 低温"],
            ["取最快 Min\nFF / 高压 / 低温", "取最慢 Max\nSS / 低压 / 高温"],
        ],
        cell_colors=[slow_c, fast_c, fast_c, slow_c],
        fontsize=9,
    )
    ax1.set_title("最坏情况：两项各自取最不利的一端", fontsize=10)
    _blank(ax2, (0, 10), (0, 6))
    notes = [
        "建立：到达取最大、要求取最小\n-> 裕量最小（最危险）",
        "保持：到达取最小、要求取最大\n-> 裕量最小（最危险）",
        "同一对寄存器要查两遍，\n用两套角组合",
        "SS = 慢工艺角；FF = 快工艺角；\nTT = 典型角",
    ]
    for i, t in enumerate(notes):
        ax2.text(0.1, 5.5 - i * 1.4, t, fontsize=8.5, va="top", color="#333333")
    return save(fig, "4.12", "mmmc-setup-hold-corners", output_dir)


# 6.1 MMMC -------------------------------------------------------------------


def _pvt_corner_grid(output_dir: Path | None) -> Path:
    """6.1 MMMC：P、V、T 三个因子合成工艺角。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    _blank(ax1, (0, 10), (0, 6), "工艺角 = 工艺 P + 电压 V + 温度 T 的组合")
    cards = [
        (4.7, "P 工艺：SS / TT / FF", SKY),
        (3.0, "V 电压：低 / 标称 / 高", ORANGE),
        (1.3, "T 温度：高 / 常温 / 低", PURPLE),
    ]
    for y, text, c in cards:
        _box(ax1, 0.3, y - 0.35, 3.7, 0.9, text, fc="#FBFBFB", ec=c, fs=8)
        _arr(ax1, (4.05, y + 0.1), (5.35, 3.15), color=c, lw=1.1)
    ax1.plot([5.35], [3.15], "o", ms=5, color="#333333")
    ax1.text(5.35, 3.55, "组合", ha="center", fontsize=8, color="#333333")
    _arr(ax1, (5.5, 3.3), (6.15, 3.45), color=SECONDARY, lw=1.2)
    _arr(ax1, (5.5, 3.0), (6.15, 1.9), color=PRIMARY, lw=1.2)
    _box(ax1, 6.2, 2.8, 3.5, 0.95, "最差 Slow\nSS + 低压 + 高温", fc="#F6D7B0", ec=SECONDARY, fs=8.5)
    _box(ax1, 6.2, 1.3, 3.5, 0.95, "最佳 Fast\nFF + 高压 + 低温", fc="#CFE4F5", ec=PRIMARY, fs=8.5)

    heatmap(
        ax2,
        [[0, 1], [2, 3], [4, 5], [6, 7]],
        rows=["工艺 P", "电压 V", "温度 T", "延迟"],
        cols=["最差情况（Slow）", "最佳情况（Fast）"],
        texts=[["SS 慢", "FF 快"], ["低", "高"], ["高温", "低温"], ["最慢 Max", "最快 Min"]],
        cell_colors=["#F6D7B0", "#CFE4F5"] * 4,
        fontsize=9,
    )
    ax2.set_title("两个极端角：一个查最慢，一个查最快", fontsize=10)
    return save(fig, "4.12", "pvt-corner-grid", output_dir)


# 6.2 / 6.3 建立与保持各取哪个极值 -------------------------------------------


def _setup_max_min(output_dir: Path | None) -> Path:
    """6.2 建立分析：发射取最慢、捕获取最快（数值与本章算一遍一致）。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.0)
    _blank(ax, (0, 1260), (0, 5.0), "建立检查：到达时间取最大，要求时间取最小")
    segs = [(0, 80, "$T_{launch}$", SKY), (80, 170, "$T_{cq}$", ORANGE), (170, 770, "$T_{logic}$", PRIMARY)]
    for x0, x1, name, c in segs:
        ax.add_patch(plt_rect(x0, 3.5, x1 - x0, 0.55, facecolor=c, alpha=0.85, edgecolor="white"))
        ax.text((x0 + x1) / 2, 4.15, name, ha="center", va="bottom", fontsize=8.5, color=c)
    ax.text(770, 3.4, "最慢到达 770 ps（Max）", ha="right", va="top", fontsize=8.5, color=PRIMARY)
    ax.add_patch(plt_rect(0, 2.75, 400, 0.3, facecolor=GREY, alpha=0.35, edgecolor="none"))
    ax.text(415, 2.9, "快路径 400 ps（不取）", ha="left", va="center", fontsize=8, color="#555555")
    ax.axvline(1120, color=GREEN, ls="--", lw=1.2)
    ax.text(1112, 4.72, "最快捕获沿 1120（Min）", ha="right", va="bottom", fontsize=8, color=GREEN)
    ax.axvline(1160, color=GREY, ls=":", lw=1.2)
    ax.text(1152, 2.45, "慢捕获沿 1160（不取）", ha="right", va="bottom", fontsize=8, color="#555555")
    ax.add_patch(plt_rect(1070, 1.75, 50, 0.6, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=0.9))
    ax.text(1095, 1.62, "建立窗 50", ha="center", va="top", fontsize=8, color=SECONDARY)
    ax.annotate("", xy=(1070, 0.95), xytext=(770, 0.95),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax.text(920, 1.05, "建立裕量 300 ps", ha="center", fontsize=8.5, color=GREEN)
    ax.text(0, 0.25, "要求时间 = 最快捕获沿 1120 - 建立 50 = 1070 ps；裕量 = 1070 - 770 = 300 ps",
            ha="left", fontsize=8.5, color="#333333")
    return save(fig, "4.12", "setup-max-min-paths", output_dir)


def _hold_min_max(output_dir: Path | None) -> Path:
    """6.3 保持分析：发射取最快、捕获取最慢。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.0)
    _blank(ax, (0, 400), (0, 5.6), "保持检查：到达时间取最小，要求时间取最大")
    segs = [(0, 60, "$T_{launch}$", SKY), (60, 130, "$T_{cq}$", ORANGE), (130, 150, "$T_{logic}$", PRIMARY)]
    for (x0, x1, name, c), ytxt in zip(segs, (4.15, 4.15, 4.6)):
        ax.add_patch(plt_rect(x0, 3.5, x1 - x0, 0.55, facecolor=c, alpha=0.85, edgecolor="white"))
        ax.text((x0 + x1) / 2, ytxt, name, ha="center", va="bottom", fontsize=8.5, color=c)
    ax.text(150, 3.4, "最快到达 150 ps（Min）", ha="right", va="top", fontsize=8.5, color=PRIMARY)
    ax.add_patch(plt_rect(0, 2.75, 260, 0.3, facecolor=GREY, alpha=0.35, edgecolor="none"))
    ax.text(270, 2.9, "慢路径 260 ps（不取）", ha="left", va="center", fontsize=8, color="#555555")
    ax.axvline(140, color=SECONDARY, ls="--", lw=1.2)
    ax.text(146, 5.15, "最慢捕获沿 140（Max）", ha="left", va="bottom", fontsize=8, color=SECONDARY)
    ax.axvline(120, color=GREY, ls=":", lw=1.2)
    ax.text(126, 2.45, "快捕获沿 120（不取）", ha="left", va="bottom", fontsize=8, color="#555555")
    ax.add_patch(plt_rect(140, 1.75, 40, 0.6, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=0.9))
    ax.text(160, 1.62, "保持窗 40", ha="center", va="top", fontsize=8, color=SECONDARY)
    ax.annotate("", xy=(180, 0.95), xytext=(150, 0.95),
                arrowprops=dict(arrowstyle="<->", color="#D55E00", lw=1.2))
    ax.text(165, 1.05, "保持裕量 -30 ps（违例）", ha="left", fontsize=8.5, color="#D55E00")
    ax.text(0, 0.25, "要求时间 = 最慢捕获沿 140 + 保持 40 = 180 ps；裕量 = 150 - 180 = -30 ps",
            ha="left", fontsize=8.5, color="#333333")
    return save(fig, "4.12", "hold-min-max-paths", output_dir)


# 7.2 OCV 分析方法 -----------------------------------------------------------


def _ocv_derate_ssta(output_dir: Path | None) -> Path:
    """7.2 OCV：传统 derate、AOCV 随深度收敛、SSTA 延迟分布。"""
    fig, axes = panel_grid(3, width=3.9, height=3.4)

    ax = axes[0]
    ax.bar([0, 1, 2], [90, 100, 110], width=0.55, color=[SKY, GREY, ORANGE], alpha=0.9)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["最快\nx(1-$\\beta$)", "标称", "最慢\nx(1+$\\alpha$)"], fontsize=8.5)
    for x, v in zip([0, 1, 2], [90, 100, 110]):
        ax.text(x, v + 2, "%d ps" % v, ha="center", fontsize=8.5)
    ax.set_ylim(0, 135)
    ax.set_ylabel("延迟 (ps)")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("传统 OCV：一对固定系数套所有路径", fontsize=9.5)

    ax = axes[1]
    depth = np.array([1, 2, 4, 8, 16, 32])
    derate = np.array([1.12, 1.10, 1.08, 1.06, 1.04, 1.03])
    ax.plot(depth, derate, "o-", color=PRIMARY, lw=1.8)
    ax.axhline(1.0, color=GREY, ls="--", lw=1.0)
    ax.set_xscale("log", base=2)
    ax.set_xticks(depth)
    ax.set_xticklabels([str(d) for d in depth])
    ax.set_xlabel("路径深度（级数）")
    ax.set_ylabel("derating 系数")
    ax.set_ylim(0.98, 1.16)
    ax.grid(True, ls="--")
    ax.set_title("AOCV：路径越深，系数越接近 1", fontsize=9.5)

    ax = axes[2]
    x = np.linspace(70, 130, 400)
    mu, sig = 100.0, 8.0
    pdf = np.exp(-(x - mu) ** 2 / (2 * sig ** 2)) / (sig * np.sqrt(2 * np.pi))
    ax.plot(x, pdf, color=PRIMARY, lw=1.8)
    req = 118
    mask = x >= req
    ax.fill_between(x[mask], 0, pdf[mask], color=SECONDARY, alpha=0.45)
    ax.axvline(req, color=SECONDARY, ls="--", lw=1.2)
    top = float(pdf.max())
    ax.set_ylim(0, top * 1.32)
    ax.text(req - 1.5, top * 1.12, "要求 118 ps", ha="right", fontsize=8.5, color=SECONDARY)
    ax.text(91, top * 0.88, "$\\mu$=100", fontsize=9, color=PRIMARY)
    y_tail = float(np.exp(-(121 - mu) ** 2 / (2 * sig ** 2)) / (sig * np.sqrt(2 * np.pi)))
    ax.annotate("尾部面积 = 违例概率", xy=(121, y_tail), xytext=(72, top * 0.55), fontsize=8.5,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlabel("路径延迟 (ps)")
    ax.set_ylabel("概率密度")
    ax.grid(True, ls="--")
    ax.set_title("SSTA：延迟是分布，不是单点", fontsize=9.5)
    return save(fig, "4.12", "ocv-derate-ssta", output_dir)


# 8.1 Slack 计算 -------------------------------------------------------------


def _slack_arrival_required(output_dir: Path | None) -> Path:
    """8.1 Slack：要求时间减到达时间，正负两种情形。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=2.8)
    cases = [
        (ax1, 770, 1070, "到达早于要求：通过", "Slack = +300 ps", GREEN),
        (ax2, 1150, 1070, "到达晚于要求：违例", "Slack = -80 ps", "#D55E00"),
    ]
    for ax, arr, req, title, slack_text, c in cases:
        _blank(ax, (0, 1300), (-1.1, 1.5), title)
        ax.plot([0, 1250], [0, 0], color=GREY, lw=1.0)
        ax.plot([arr], [0], "o", ms=8, color=PRIMARY)
        ax.text(arr, -0.28, "到达 $T_{arrival}$=%d" % arr, ha="center", va="top", fontsize=8.5, color=PRIMARY)
        ax.plot([req, req], [-0.25, 0.6], color=SECONDARY, lw=1.5)
        ax.text(req, 0.72, "要求 $T_{required}$=%d" % req, ha="center", va="bottom",
                fontsize=8.5, color=SECONDARY)
        ax.annotate("", xy=(max(arr, req), 0.28), xytext=(min(arr, req), 0.28),
                    arrowprops=dict(arrowstyle="<->", color=c, lw=1.2))
        ax.text((arr + req) / 2, 0.36, slack_text, ha="center", va="bottom", fontsize=9, color=c,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
        ax.text(650, -0.92, "时间 (ps)", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.12", "slack-arrival-required", output_dir)


# 8.2 关键路径 ---------------------------------------------------------------


def _critical_path_report(output_dir: Path | None) -> Path:
    """8.2 关键路径：把 timing report 画成路径链（数值与本章算一遍一致）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.3)
    _blank(ax, (0, 11.2), (0, 5.2), "timing report 画成路径：每段 incr 累加成 arrival")
    cells = [
        ("时钟网络", 80, 80, SKY),
        ("FF1 CK$\\to$Q", 90, 170, SECONDARY),
        ("U1 NAND2", 120, 290, PRIMARY),
        ("U2 NOR2", 180, 470, PRIMARY),
        ("U3 INV", 300, 770, PRIMARY),
    ]
    x = 0.15
    prev = None
    for name, incr, arr, c in cells:
        _box(ax, x, 2.6, 1.5, 1.5, "", fc="#FBFBFB", ec=c)
        ax.text(x + 0.75, 3.72, name, ha="center", va="center", fontsize=8, color=c)
        ax.text(x + 0.75, 3.3, "incr %d" % incr, ha="center", va="center", fontsize=8, color="#333333")
        ax.text(x + 0.75, 2.95, "arr %d" % arr, ha="center", va="center", fontsize=8, color=PRIMARY)
        if prev is not None:
            _arr(ax, (prev, 3.35), (x, 3.35), color="#666666")
        prev = x + 1.5
        x += 1.85
    _box(ax, x, 2.6, 1.5, 1.5, "", fc="#E8F5EE", ec=GREEN)
    ax.text(x + 0.75, 3.72, "终点 FF", ha="center", va="center", fontsize=8, color=GREEN)
    ax.text(x + 0.75, 3.3, "setup 50", ha="center", va="center", fontsize=8, color="#333333")
    ax.text(x + 0.75, 2.95, "要求 1070", ha="center", va="center", fontsize=8, color=GREEN)
    _arr(ax, (prev, 3.35), (x, 3.35), color="#666666")
    ax.text(5.6, 1.65, "Slack = 要求 1070 - 到达 770 = +300 ps（裕量最小的这条就是关键路径）",
            ha="center", fontsize=9, color=GREEN)
    ax.text(5.6, 0.8, "$f_{max}=1/(T_{clk}-Slack_{min})=1/(1000-300)$ ps = 1.43 GHz",
            ha="center", fontsize=9, color=PRIMARY)
    return save(fig, "4.12", "critical-path-report", output_dir)


# 9 时钟门控检查 -------------------------------------------------------------


def _clock_gating_enable(output_dir: Path | None) -> Path:
    """9 时钟门控：EN 必须在 CLK 低电平期间变化，否则切出半个脉冲。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.0)
    phases = [(0, 2, "低"), (2, 4, "高"), (4, 6, "低"), (6, 8, "高"), (8, 10, "低"), (10, 12, "高")]
    rows_ok = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 4},
        {"name": "EN", "kind": "levels", "levels": [(0, 1, 0), (1, 9, 1), (9, 12, 0)], "color": ORANGE},
        {"name": "GCLK", "kind": "levels", "levels": [(0, 2, 0), (2, 4, 1), (4, 6, 0), (6, 8, 1), (8, 12, 0)],
         "color": GREEN, "xlabel": "时间 (ns)"},
    ]
    timing(ax1, rows_ok, t_max=12, marks=[(1.0, "EN 在 CLK 低电平变化")], phases=phases)
    ax1.set_title("正确：EN 只在 CLK 低电平期间变化", fontsize=10)

    rows_bad = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 4},
        {"name": "EN", "kind": "levels", "levels": [(0, 3, 0), (3, 7, 1), (7, 12, 0)], "color": ORANGE},
        {"name": "GCLK", "kind": "levels", "levels": [(0, 3, 0), (3, 4, 1), (4, 6, 0), (6, 7, 1), (7, 12, 0)],
         "color": GREEN, "xlabel": "时间 (ns)"},
    ]
    timing(ax2, rows_bad, t_max=12, marks=[(3.0, "EN 在 CLK 高电平变化")], phases=phases)
    ax2.set_title("错误：高电平期间变化，切出半个脉冲（毛刺）", fontsize=10)
    ax2.annotate("毛刺：半个脉冲", xy=(3.55, -1.7), xytext=(4.6, -2.78), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "4.12", "clock-gating-enable", output_dir)


# 10.1 异步时钟域 ------------------------------------------------------------


def _cdc_sync_two_ff(output_dir: Path | None) -> Path:
    """10.1 异步时钟域：两级同步器与亚稳态恢复。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    _blank(ax1, (0, 10), (0, 5.6), "跨时钟域：两级同步器给亚稳态留一拍")
    _box(ax1, 0.3, 3.4, 2.2, 1.1, "FF_a\nclk_a 域", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax1, 3.6, 3.4, 2.2, 1.1, "FF_s1\nclk_b 域", fc="#FDE8D7", ec=SECONDARY, fs=8.5)
    _box(ax1, 6.9, 3.4, 2.2, 1.1, "FF_s2\nclk_b 域", fc="#FDE8D7", ec=SECONDARY, fs=8.5)
    _arr(ax1, (2.5, 3.95), (3.6, 3.95), color=PRIMARY)
    _arr(ax1, (5.8, 3.95), (6.9, 3.95), color=PRIMARY)
    ax1.text(6.35, 4.7, "可能亚稳态", ha="center", fontsize=8, color=SECONDARY)
    ax1.plot([0.9, 0.9], [3.4, 2.3], color=PRIMARY, lw=1.2)
    ax1.text(0.9, 1.95, "clk_a", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.plot([4.7, 4.7, 8.0, 8.0], [3.4, 2.7, 2.7, 3.4], color=SECONDARY, lw=1.2)
    ax1.text(6.15, 2.35, "clk_b（与 clk_a 无固定相位关系）", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(5.0, 1.0, "第一级可能停在 0 与 1 之间（亚稳态），\n第二级多等一拍才输出确定值",
             ha="center", fontsize=8.5, color="#333333")

    rows = [
        {"name": "clk_a", "kind": "clk", "t0": 0, "t1": 12, "period": 2},
        {"name": "clk_b", "kind": "clk", "t0": 0, "t1": 12, "period": 3},
        {"name": "D_a", "kind": "levels", "levels": [(0, 4.4, 0), (4.4, 12, 1)], "color": ORANGE},
        {"name": "Q_s1", "kind": "levels", "levels": [(0, 4.5, 0), (4.5, 5.4, "x"), (5.4, 12, 1)],
         "color": SECONDARY},
        {"name": "Q_s2", "kind": "levels", "levels": [(0, 7.5, 0), (7.5, 12, 1)], "color": GREEN,
         "xlabel": "时间 (ns)"},
    ]
    timing(ax2, rows, t_max=12, marks=[(4.5, "clk_b 沿落在数据变化附近")])
    ax2.set_title("波形：第一级不确定，第二级等一拍", fontsize=10)
    return save(fig, "4.12", "cdc-sync-two-ff", output_dir)


# 11 SDC 时序约束 ------------------------------------------------------------


def _sdc_multicycle_genclk(output_dir: Path | None) -> Path:
    """11 SDC：生成时钟、多周期路径、false path 三种约束的波形。"""
    fig, (ax1, ax2, ax3) = panel_grid(3, width=4.2, height=2.9)

    rows_a = [
        {"name": "sys_clk", "kind": "clk", "t0": 0, "t1": 50, "period": 10},
        {"name": "div_clk", "kind": "clk", "t0": 0, "t1": 50, "period": 20, "xlabel": "时间 (ns)"},
    ]
    timing(ax1, rows_a, t_max=50, marks=[(20, "分频沿"), (40, "分频沿")])
    ax1.set_title("生成时钟：二分频，周期 20 ns", fontsize=10)

    rows_b = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 40, "period": 10},
        {"name": "Q", "kind": "levels", "levels": [(0, 14, 0), (14, 40, 1)], "color": ORANGE,
         "xlabel": "时间 (ns)"},
    ]
    timing(ax2, rows_b, t_max=40, marks=[(10, "默认捕获沿"), (20, "多周期捕获沿")])
    ax2.set_title("多周期路径：-setup 2 把捕获沿推迟一拍", fontsize=10)
    ax2.text(20, -1.85, "数据 14 ns 到达：10 ns 采违例，20 ns 采通过", ha="center", fontsize=8,
             color="#333333")

    rows_c = [
        {"name": "clk_a", "kind": "clk", "t0": 0, "t1": 42, "period": 7},
        {"name": "clk_b", "kind": "clk", "t0": 0, "t1": 42, "period": 14},
        {"name": "D", "kind": "levels", "levels": [(0, 6, 0), (6, 42, 1)], "color": ORANGE,
         "xlabel": "时间 (ns)"},
    ]
    timing(ax3, rows_c, t_max=42)
    ax3.set_title("异步路径：set_false_path 不做检查", fontsize=10)
    ax3.plot([12.5, 15.5], [-1.78, -2.22], color=SECONDARY, lw=1.6)
    ax3.plot([12.5, 15.5], [-2.22, -1.78], color=SECONDARY, lw=1.6)
    ax3.text(21, -2.75, "两个时钟无固定关系，STA 跳过这条路径", ha="center", fontsize=8,
             color="#333333")
    return save(fig, "4.12", "sdc-multicycle-genclk", output_dir)


# 12 STA 工具 ----------------------------------------------------------------


def _sta_tool_flow(output_dir: Path | None) -> Path:
    """12 STA 工具：输入文件 -> 时序引擎 -> 三份报告。"""
    nodes = flow_nodes([
        ("v", "门级网表\ntop_synth.v", "box"),
        ("lib", "Liberty 时序库\n-max 慢角 / -min 快角", "box"),
        ("sdc", "SDC 约束\n时钟 / IO 延迟 / 例外", "box"),
        ("spef", "寄生参数\ntop.spef", "box"),
        ("eng", "时序引擎\nupdate_timing\n穷举路径、算到达与要求", "start"),
        ("setup", "setup.rpt\n最差建立路径", "end"),
        ("hold", "hold.rpt\n最差保持路径", "end"),
        ("cov", "coverage.rpt\n哪些路径没被检查", "end"),
    ])
    edges = [
        ("v", "eng"), ("lib", "eng"), ("sdc", "eng"), ("spef", "eng"),
        ("eng", "setup"), ("eng", "hold"), ("eng", "cov"),
    ]
    src = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": "0.28", "ranksep": "0.45"})
    return save_dot(src, "4.12", "sta-tool-flow", output_dir)


# 13.1 建立违例修复 ----------------------------------------------------------


def _setup_fix_options(output_dir: Path | None) -> Path:
    """13.1 建立违例修复：先看违例在哪，再列五种手段各能补多少。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, gridspec_kw={"width_ratios": [1.0, 1.25]})
    _blank(ax1, (0, 850), (0, 4.6), "违例：$T_{clk}$=600 ps 时要求 670、到达 770")
    segs = [(0, 80, "$T_{launch}$", SKY), (80, 170, "$T_{cq}$", ORANGE), (170, 770, "$T_{logic}$", PRIMARY)]
    for x0, x1, name, c in segs:
        ax1.add_patch(plt_rect(x0, 2.6, x1 - x0, 0.55, facecolor=c, alpha=0.85, edgecolor="white"))
        ax1.text((x0 + x1) / 2, 3.25, name, ha="center", va="bottom", fontsize=8.5, color=c)
    ax1.axvline(670, color=SECONDARY, ls="--", lw=1.3)
    ax1.text(670, 4.15, "要求 670", ha="right", va="bottom", fontsize=8.5, color=SECONDARY)
    ax1.add_patch(plt_rect(670, 1.95, 100, 0.35, facecolor=SECONDARY, alpha=0.25, edgecolor=SECONDARY, lw=0.8))
    ax1.text(720, 1.8, "迟到 100 ps", ha="center", va="top", fontsize=8.5, color=SECONDARY)
    ax1.text(425, 0.75, "要求 = 捕获 120 + 周期 600 - 建立 50 = 670 ps\n到达 = 80 + 90 + 600 = 770 ps -> Slack = -100 ps",
             ha="center", fontsize=8, color="#333333")

    fixes = [
        ("原始（违例）", -100, SECONDARY),
        ("降低时钟频率", 100, GREEN),
        ("插入流水线（逻辑减半）", 200, GREEN),
        ("减少组合逻辑级数", 50, GREEN),
        ("换更高驱动单元", 30, GREEN),
        ("逻辑复制减负载", 20, GREEN),
    ][::-1]
    y = np.arange(len(fixes))
    vals = [f[1] for f in fixes]
    ax2.barh(y, vals, height=0.55, color=[f[2] for f in fixes], alpha=0.85)
    ax2.axvline(0, color=GREY, lw=1.0)
    ax2.set_yticks(y)
    ax2.set_yticklabels([f[0] for f in fixes], fontsize=8)
    for yy, v in zip(y, vals):
        ax2.text(v + (10 if v >= 0 else -10), yy, "%+d" % v, va="center",
                 ha="left" if v >= 0 else "right", fontsize=8.5, color="#333333")
    ax2.set_xlim(-220, 320)
    ax2.set_xlabel("修复后建立裕量 (ps)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("五种手段各能补回多少裕量", fontsize=10)
    return save(fig, "4.12", "setup-fix-options", output_dir)


# 13.2 保持违例修复 ----------------------------------------------------------


def _hold_fix_buffer(output_dir: Path | None) -> Path:
    """13.2 保持违例修复：加延迟有效，降频无效。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    _blank(ax1, (0, 10), (0, 5.6), "保持违例：数据到得太早，插入缓冲器补延迟")
    ax1.text(0.2, 5.05, "修复前：数据 150 ps 到达，保持窗到 180 ps", fontsize=8.5, color=SECONDARY)
    _box(ax1, 0.4, 3.4, 1.4, 0.9, "FF1", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _box(ax1, 3.6, 3.4, 2.0, 0.9, "短逻辑 20 ps", fc="#FFF4E0", ec=ORANGE, fs=8)
    _box(ax1, 7.4, 3.4, 1.4, 0.9, "FF2", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax1, (1.8, 3.85), (3.6, 3.85), color=PRIMARY)
    _arr(ax1, (5.6, 3.85), (7.4, 3.85), color=PRIMARY)
    ax1.text(6.5, 4.05, "最早 150", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(8.1, 4.55, "Slack = -30 ps", ha="center", fontsize=8.5, color=SECONDARY)

    ax1.text(0.2, 2.55, "修复后：插入缓冲器 +80 ps", fontsize=8.5, color=GREEN)
    _box(ax1, 0.4, 0.9, 1.4, 0.9, "FF1", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _box(ax1, 2.3, 0.9, 1.4, 0.9, "BUF", fc="#E8F5EE", ec=GREEN, fs=9)
    _box(ax1, 4.4, 0.9, 2.0, 0.9, "短逻辑 20 ps", fc="#FFF4E0", ec=ORANGE, fs=8)
    _box(ax1, 7.4, 0.9, 1.4, 0.9, "FF2", fc="#FDE8D7", ec=SECONDARY, fs=9)
    _arr(ax1, (1.8, 1.35), (2.3, 1.35), color=PRIMARY)
    _arr(ax1, (3.7, 1.35), (4.4, 1.35), color=PRIMARY)
    _arr(ax1, (6.4, 1.35), (7.4, 1.35), color=PRIMARY)
    ax1.text(8.1, 2.1, "Slack = +50 ps", ha="center", fontsize=8.5, color=GREEN)

    fixes = [
        ("原始（违例）", -30, SECONDARY),
        ("降频到 0.5 GHz", -30, SECONDARY),
        ("加延迟缓冲器", 50, GREEN),
        ("换更慢的单元", 20, GREEN),
        ("加长走线", 10, GREEN),
    ][::-1]
    y = np.arange(len(fixes))
    vals = [f[1] for f in fixes]
    ax2.barh(y, vals, height=0.55, color=[f[2] for f in fixes], alpha=0.85)
    ax2.axvline(0, color=GREY, lw=1.0)
    ax2.set_yticks(y)
    ax2.set_yticklabels([f[0] for f in fixes], fontsize=8.5)
    for yy, v in zip(y, vals):
        ax2.text(v + (3 if v >= 0 else -3), yy, "%+d" % v, va="center",
                 ha="left" if v >= 0 else "right", fontsize=8.5, color="#333333")
    ax2.set_xlim(-95, 95)
    ax2.set_xlabel("修复后保持裕量 (ps)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("降频后仍是 -30：保持只能靠加延迟", fontsize=10)
    return save(fig, "4.12", "hold-fix-buffer", output_dir)


# 13.3 设计阶段时序收敛 ------------------------------------------------------


def _timing_closure_stages(output_dir: Path | None) -> Path:
    """13.3 设计阶段时序收敛：每个阶段各管一段延迟。"""
    nodes = flow_nodes([
        ("rtl", "RTL 设计\n合理流水线\n避免过深组合逻辑", "start"),
        ("syn", "逻辑综合\n正确约束\n结构优化", "box"),
        ("fp", "布图规划\n模块布局\n减少长互连", "box"),
        ("place", "布局\n关键路径单元\n靠近放置", "box"),
        ("cts", "CTS\n平衡时钟树\n减小 skew", "box"),
        ("route", "布线\n优化长线延迟\n减少串扰", "box"),
        ("sign", "签核\n完整 STA\n修复所有违例", "end"),
    ])
    edges = [("rtl", "syn"), ("syn", "fp"), ("fp", "place"), ("place", "cts"), ("cts", "route"),
             ("route", "sign")]
    src = dot_graph(nodes, edges, rankdir="LR",
                    graph_attrs={"nodesep": "0.22", "ranksep": "0.32"}, edge_attrs={"fontsize": 8})
    return save_dot(src, "4.12", "timing-closure-stages", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(9.2, 6.6))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.15, 1.0], hspace=0.38)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    _waveform(ax1)
    _clock_path(ax2)
    fig.tight_layout()

    return [
        save_svg(fig, "4.12", "setup-hold-clock-path", output_dir),
        _sta_vs_sim(output_dir),
        _hold_window_check(output_dir),
        _slack_vs_period(output_dir),
        _path_in2reg(output_dir),
        _path_reg2reg(output_dir),
        _path_reg2out(output_dir),
        _path_in2out(output_dir),
        _timing_arc_pins(output_dir),
        _delay_nldm_elmore(output_dir),
        _mmmc_corners(output_dir),
        _pvt_corner_grid(output_dir),
        _setup_max_min(output_dir),
        _hold_min_max(output_dir),
        _ocv_derate_ssta(output_dir),
        _slack_arrival_required(output_dir),
        _critical_path_report(output_dir),
        _clock_gating_enable(output_dir),
        _cdc_sync_two_ff(output_dir),
        _sdc_multicycle_genclk(output_dir),
        _sta_tool_flow(output_dir),
        _setup_fix_options(output_dir),
        _hold_fix_buffer(output_dir),
        _timing_closure_stages(output_dir),
    ]
