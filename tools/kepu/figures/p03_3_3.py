"""3.3 基本逻辑门电路：CMOS 反相器结构、传输特性与真值表。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.3"]


def _mosfet(ax, x, y, kind):
    """在 (x, y) 附近画一个简化的增强型 MOSFET 符号。"""
    color = PRIMARY if kind == "PMOS" else SECONDARY
    gate_x = x - 0.45
    # 栅极与沟道
    ax.plot([gate_x, gate_x], [y - 0.55, y + 0.55], color=color, linewidth=1.8)
    ax.plot([x, x], [y - 0.62, y + 0.62], color=color, linewidth=1.8)
    # 源、漏引出线
    ax.plot([x, x + 1.15], [y + 0.62, y + 0.62], color=color, linewidth=1.8)
    ax.plot([x, x + 1.15], [y - 0.62, y - 0.62], color=color, linewidth=1.8)
    # 栅极连线与 PMOS 圆圈
    ax.plot([gate_x - 1.55, gate_x], [y, y], color=color, linewidth=1.8)
    if kind == "PMOS":
        ax.add_patch(Circle((gate_x - 0.1, y), 0.13, facecolor="white", edgecolor=color, linewidth=1.4))
    ax.text(x + 0.58, y + 0.82, kind, ha="center", fontsize=10, color=color)


def _cmos_inverter(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.2, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.25, 1.0, 0.8], wspace=0.3)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # 左：CMOS 反相器结构。
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title("CMOS 反相器：上拉 PMOS + 下拉 NMOS", fontsize=11.5, pad=8)

    ax1.plot([2.0, 8.2], [9.0, 9.0], color=OKABE_ITO["black"], linewidth=2.0)
    ax1.text(8.35, 9.0, "$V_{DD}$", va="center", fontsize=11)
    ax1.plot([6.2, 6.2], [8.15, 9.0], color=PRIMARY, linewidth=1.8)
    _mosfet(ax1, 5.0, 7.5, "PMOS")
    ax1.plot([6.2, 6.2], [6.88, 5.2], color=PRIMARY, linewidth=1.8)

    _mosfet(ax1, 5.0, 3.2, "NMOS")
    ax1.plot([6.2, 6.2], [3.82, 5.2], color=SECONDARY, linewidth=1.8)
    ax1.plot([6.2, 6.2], [2.58, 1.75], color=SECONDARY, linewidth=1.8)
    ax1.plot([5.6, 6.8], [1.75, 1.75], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([5.85, 6.55], [1.55, 1.55], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([6.1, 6.3], [1.35, 1.35], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.text(7.0, 1.5, "GND", fontsize=10)

    # 输入 A 同时驱动两个栅极
    ax1.plot([2.4, 2.4], [3.2, 7.5], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([2.4, 3.0], [7.5, 7.5], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([2.4, 3.0], [3.2, 3.2], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.text(2.05, 5.35, "A", fontsize=12)

    # 输出节点
    ax1.plot([6.2, 8.2], [5.2, 5.2], color=OKABE_ITO["black"], linewidth=1.8)
    ax1.plot([6.2], [5.2], "o", color=OKABE_ITO["black"], markersize=5)
    ax1.text(8.35, 5.2, "Y", fontsize=12)

    ax1.add_patch(
        FancyBboxPatch(
            (1.3, 0.9),
            7.4,
            8.5,
            boxstyle="round,pad=0.1,rounding_size=0.2",
            fill=False,
            edgecolor=OKABE_ITO["grey"],
            linewidth=0.8,
            linestyle="--",
        )
    )

    # 中：电压传输特性。
    vin = np.linspace(0, 5, 400)
    vout = 5.0 / (1.0 + np.exp((vin - 2.5) / 0.18))
    ax2.plot(vin, vout, color=ACCENT, linewidth=2.0)
    ax2.axhline(2.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax2.axvline(2.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax2.plot([2.5], [2.5], "o", color=SECONDARY, markersize=5)
    ax2.annotate(
        "$V_{DD}/2$",
        xy=(2.5, 2.5),
        xytext=(8, -12),
        textcoords="offset points",
        fontsize=9,
        color=SECONDARY,
    )
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.15, 5.15)
    ax2.set_xlabel("输入 $v_I$ (V)")
    ax2.set_ylabel("输出 $v_O$ (V)")
    ax2.set_title("电压传输特性", fontsize=11.5, pad=8)
    ax2.grid(True, linestyle="--")
    ax2.text(0.35, 4.55, "输出高", fontsize=9, color=PRIMARY)
    ax2.text(3.9, 0.35, "输出低", fontsize=9, color=SECONDARY)

    # 右：真值表。
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.axis("off")
    ax3.set_title("真值表", fontsize=11.5, pad=8)

    rows = [
        ["输入 A", "输出 Y"],
        ["0", "$V_{DD}$（逻辑 1）"],
        ["$V_{DD}$（逻辑 1）", "0"],
    ]
    x_left, width, cell_h = 0.3, 4.7, 1.5
    for i, row in enumerate(rows):
        y = 8.2 - i * cell_h
        for j, text in enumerate(row):
            ax3.add_patch(
                plt.Rectangle(
                    (x_left + j * width, y - cell_h),
                    width,
                    cell_h,
                    facecolor=OKABE_ITO["grey"] if i == 0 else "white",
                    edgecolor=OKABE_ITO["grey"],
                    alpha=0.25 if i == 0 else 1.0,
                )
            )
            ax3.text(
                x_left + (j + 0.5) * width,
                y - cell_h / 2,
                text,
                ha="center",
                va="center",
                fontsize=9.5,
                color=OKABE_ITO["black"],
            )
    ax3.text(
        5.0,
        2.6,
        "PMOS 与 NMOS\n始终一开一关",
        ha="center",
        va="center",
        fontsize=10,
        color=OKABE_ITO["grey"],
    )

    fig.tight_layout()
    return save_svg(fig, "3.3", "cmos-inverter", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.3）：解释性图、算例配图与 TTL 各门去重
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.ticker import NullFormatter  # noqa: E402

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save  # noqa: E402


def _block(ax, cx, cy, w, h, text, color=PRIMARY, fill="#EAF2F8", fontsize=10):
    """圆角方框 + 居中文字。"""
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.18",
            facecolor=fill,
            edgecolor=color,
            linewidth=1.4,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color=OKABE_ITO["black"])


def _arrow(ax, x0, y0, x1, y1, color=OKABE_ITO["black"], lw=1.5, style="-|>"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=12, color=color, lw=lw))


def _table(ax, cols, rows, title=None, x0=0.5, y0=5.4, cw=2.25, ch=1.0):
    for j, c in enumerate(cols):
        ax.add_patch(Rectangle((x0 + j * cw, y0 - ch), cw, ch, facecolor="#EAF2F8", edgecolor=GREY, lw=1.0))
        ax.text(x0 + (j + 0.5) * cw, y0 - ch / 2, c, ha="center", va="center", fontsize=10)
    for i, row in enumerate(rows):
        yy = y0 - ch * (i + 2)
        for j, val in enumerate(row):
            ax.add_patch(Rectangle((x0 + j * cw, yy), cw, ch, facecolor="white", edgecolor=GREY, lw=0.9))
            ax.text(x0 + (j + 0.5) * cw, yy + ch / 2, val, ha="center", va="center", fontsize=10)
    if title:
        ax.set_title(title, fontsize=10.5)


def _ttl_vtc(output_dir: Path | None) -> Path:
    """4.2 TTL 电压传输特性：AB/BC/CD/DE 四段与 0.6/1.3/1.4 V 拐点。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    vx = np.array([0.0, 0.6, 1.3, 1.4, 2.4])
    vy = np.array([3.6, 3.6, 2.4, 0.2, 0.2])
    for x0, x1, color in (
        (0.0, 0.6, "#EAF2F8"),
        (0.6, 1.3, "#FFF4E0"),
        (1.3, 1.4, "#FBE3E3"),
        (1.4, 2.4, "#E8F5EE"),
    ):
        ax.axvspan(x0, x1, color=color, alpha=0.85, lw=0, zorder=0)
    ax.plot(vx, vy, color=PRIMARY, lw=2.4, zorder=3)
    ax.text(0.3, 4.12, "AB 截止区", ha="center", fontsize=8.5, color="#444444")
    ax.text(0.95, 4.12, "BC 线性区", ha="center", fontsize=8.5, color="#444444")
    ax.text(1.9, 4.12, "DE 饱和区", ha="center", fontsize=8.5, color="#444444")
    ax.annotate(
        "CD 转折区\n$v_I\\approx 1.4$ V 急剧下降",
        xy=(1.35, 1.5),
        xytext=(1.68, 2.65),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0),
    )
    ax.axhline(3.6, color=GREY, ls="--", lw=1.0)
    ax.axhline(0.2, color=GREY, ls="--", lw=1.0)
    ax.text(2.44, 3.6, "$V_{OH}\\approx 3.6$ V", va="center", fontsize=9, color=PRIMARY)
    ax.text(2.44, 0.2, "$V_{OL}\\approx 0.2$ V", va="center", fontsize=9, color=SECONDARY)
    ax.axvline(0.8, color=ORANGE, ls=":", lw=1.1)
    ax.axvline(2.0, color=ORANGE, ls=":", lw=1.1)
    ax.text(0.8, 4.68, "$V_{IL(max)}=0.8$ V", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(2.0, 4.68, "$V_{IH(min)}=2.0$ V", ha="center", fontsize=8.5, color=ORANGE)
    for name, x, y, dx, dy in (
        ("A", 0.0, 3.6, 4, -16),
        ("B", 0.6, 3.6, 4, -16),
        ("C", 1.3, 2.4, -18, -14),
        ("D", 1.4, 0.2, 8, 12),
        ("E", 2.4, 0.2, -6, 14),
    ):
        ax.plot([x], [y], "o", color=PRIMARY, ms=5, zorder=4)
        ax.annotate(name, xy=(x, y), xytext=(dx, dy), textcoords="offset points", fontsize=10, color=PRIMARY)
    ax.set_xlim(0, 2.95)
    ax.set_ylim(-0.25, 4.95)
    ax.set_xticks([0, 0.6, 1.3, 2.0, 2.4])
    ax.set_xticklabels(["0", "0.6", "1.3", "2.0", "2.4"])
    ax.set_xlabel("输入电压 $v_I$ (V)")
    ax.set_ylabel("输出电压 $v_O$ (V)")
    ax.set_title("TTL 反相器电压传输特性：四段与关键拐点", fontsize=11)
    ax.grid(True, ls=":", alpha=0.5)
    return save(fig, "3.3", "ttl-vtc", output_dir)


def _gate_delay_timing(output_dir: Path | None) -> Path:
    """10.1/10.2 传输延迟与上升/下降时间：50% 与 10%/90% 定义。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)
    t = np.linspace(0, 8, 1200)

    def _seg(arr, a, b, va, vb):
        return va + (vb - va) * np.clip((arr - a) / (b - a), 0.0, 1.0)

    v_in = _seg(t, 1.0, 1.4, 0.0, 1.0)
    v_in = np.where(t < 4.0, v_in, _seg(t, 4.0, 4.4, 1.0, 0.0))
    v_out = 1.0 - _seg(t, 2.0, 3.0, 0.0, 1.0)
    v_out = np.where(t < 5.0, v_out, _seg(t, 5.0, 6.4, 0.0, 1.0))

    y_in = 1.7
    ax1.plot(t, y_in + v_in, color=PRIMARY, lw=1.9)
    ax1.plot(t, v_out, color=SECONDARY, lw=1.9)
    ax1.axhline(y_in + 0.5, color=GREY, ls=":", lw=1.0)
    ax1.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax1.text(7.95, y_in + 0.55, "50%", ha="right", fontsize=8, color=GREY)
    ax1.text(7.95, 0.55, "50%", ha="right", fontsize=8, color=GREY)
    for tt in (1.2, 2.5, 4.2, 5.7):
        ax1.axvline(tt, color=GREY, ls="--", lw=0.8)
    for a, b, label in ((1.2, 2.5, "$t_{PHL}=1.3$ ns"), (4.2, 5.7, "$t_{PLH}=1.5$ ns")):
        ax1.annotate("", xy=(b, 1.35), xytext=(a, 1.35), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
        ax1.text((a + b) / 2, 1.42, label, ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(0.1, 2.76, "输入 $v_I$", fontsize=9.5, color=PRIMARY)
    ax1.text(0.1, 1.12, "输出 $v_O$", fontsize=9.5, color=SECONDARY)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-0.25, 3.0)
    ax1.set_yticks([])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("50% 定义：$t_{PHL}$ 与 $t_{PLH}$", fontsize=10)
    ax1.grid(True, axis="x", ls=":")

    tb = np.linspace(1.8, 6.6, 800)
    vo_b = 1.0 - _seg(tb, 2.0, 3.0, 0.0, 1.0)
    vo_b = np.where(tb < 5.0, vo_b, _seg(tb, 5.0, 6.4, 0.0, 1.0))
    ax2.plot(tb, vo_b, color=SECONDARY, lw=2.0)
    for lv, lab in ((0.9, "90%"), (0.5, "50%"), (0.1, "10%")):
        ax2.axhline(lv, color=GREY, ls=":", lw=0.9)
        ax2.text(1.85, lv + 0.03, lab, fontsize=8, color="#555555")
    for tt, vv in ((2.1, 0.9), (2.9, 0.1), (5.14, 0.1), (6.26, 0.9)):
        ax2.plot([tt], [vv], "o", color=ORANGE, ms=4.5)
        ax2.axvline(tt, color=GREY, ls="--", lw=0.7)
    ax2.annotate("", xy=(2.9, 1.0), xytext=(2.1, 1.0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(2.5, 1.04, "$t_f\\approx 0.8$ ns", ha="center", fontsize=8.5, color=ORANGE)
    ax2.annotate("", xy=(6.26, 1.0), xytext=(5.14, 1.0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(5.7, 1.04, "$t_r\\approx 1.1$ ns", ha="center", fontsize=8.5, color=ORANGE)
    ax2.set_xlim(1.8, 6.6)
    ax2.set_ylim(-0.15, 1.3)
    ax2.set_yticks([0, 0.5, 1.0])
    ax2.set_xlabel("时间 (ns)")
    ax2.set_ylabel("归一化输出电平")
    ax2.set_title("10%/90% 定义：$t_r$ 与 $t_f$", fontsize=10)
    ax2.grid(True, ls=":")
    return save(fig, "3.3", "gate-delay-timing", output_dir)


def _mos_switch_model(output_dir: Path | None) -> Path:
    """8.1 NMOS/PMOS 开关模型：传强 0/弱 1 与传强 1/弱 0。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 5.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 0.95], hspace=0.38, wspace=0.18)
    specs = [
        (
            "NMOS",
            "G=1 导通 / G=0 关断",
            "输入 0",
            "输入 $V_{DD}$",
            0.0,
            4.0,
            "输出 0 V（强 0，满幅）",
            "输出 4 V（弱 1，少一个 $V_{TH}$）",
            "栅压最高 $V_{DD}$：输出升到 $V_{DD}-V_{TH}$ 后\n$V_{GS}<V_{TH}$，沟道关断",
            SECONDARY,
        ),
        (
            "PMOS",
            "G=0 导通 / G=1 关断",
            "输入 $V_{DD}$",
            "输入 0",
            5.0,
            1.0,
            "输出 $V_{DD}$（强 1，满幅）",
            "输出 1 V（弱 0，抬高 $V_{TH}$）",
            "栅压最低 0：输出降到 $V_{TH}$ 后\n$|V_{GS}|<|V_{TH}|$，沟道关断",
            PRIMARY,
        ),
    ]
    for col, (kind, cond, in0, in1, out0, out1, lab0, lab1, why, color) in enumerate(specs):
        axc = fig.add_subplot(gs[0, col])
        axb = fig.add_subplot(gs[1, col])
        axc.set_xlim(0, 10)
        axc.set_ylim(0, 10)
        axc.axis("off")
        axc.set_title(f"{kind} 当开关：{'传强 0、传弱 1' if kind == 'NMOS' else '传强 1、传弱 0'}", fontsize=10.5)
        axc.plot([0.5, 2.1], [6.2, 6.2], color=OKABE_ITO["black"], lw=1.6)
        axc.plot([5.9, 7.5], [6.2, 6.2], color=OKABE_ITO["black"], lw=1.6)
        axc.add_patch(Circle((2.1, 6.2), 0.16, facecolor="white", edgecolor=color, lw=1.6))
        axc.add_patch(Circle((5.9, 6.2), 0.16, facecolor="white", edgecolor=color, lw=1.6))
        axc.plot([2.26, 5.7], [6.32, 7.55], color=color, lw=2.0)
        axc.text(0.45, 7.0, "$V_{in}$", fontsize=11)
        axc.text(7.55, 7.0, "$V_{out}$", fontsize=11)
        axc.annotate("", xy=(4.0, 6.9), xytext=(4.0, 4.7), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
        axc.text(4.0, 4.2, "栅极 $G$", ha="center", fontsize=10)
        axc.text(4.0, 3.4, cond, ha="center", fontsize=9, color=color)
        axc.text(4.0, 2.1, why, ha="center", fontsize=8.4, color="#444444")

        axb.set_xlim(-0.2, 5.8)
        axb.set_ylim(-0.4, 2.15)
        axb.axvline(1.0, color=GREY, ls=":", lw=0.9)
        axb.axvline(4.0, color=GREY, ls=":", lw=0.9)
        axb.axvline(5.0, color=GREY, ls="--", lw=1.0)
        axb.text(1.0, 1.88, "$V_{TH}$", ha="center", fontsize=8.5, color=GREY)
        axb.text(4.0, 1.88, "$V_{DD}-V_{TH}$", ha="center", fontsize=8.5, color=GREY)
        axb.text(5.0, 1.88, "$V_{DD}$", ha="center", fontsize=8.5, color=GREY)
        for i, (inp, outv, lab, c) in enumerate(((in0, out0, lab0, GREEN), (in1, out1, lab1, ORANGE))):
            y = 1.18 - i * 0.8
            axb.barh(y, max(outv, 0.06), height=0.32, color=c, alpha=0.8)
            axb.text(0.12, y + 0.28, f"{inp}：{lab}", va="center", fontsize=8.2, color="#333333")
        axb.set_xticks([0, 1, 4, 5])
        axb.set_xticklabels(["0", "1", "4", "5"])
        axb.set_xlabel("输出电压 (V)")
        axb.set_yticks([])
        axb.grid(True, axis="x", ls=":", alpha=0.6)
    return save(fig, "3.3", "mos-switch-model", output_dir)


def _ptl_level_drop(output_dir: Path | None) -> Path:
    """9.1 NMOS 传输管传 1 停在 V_DD - V_TH，传输门满摆幅。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    t = np.linspace(0, 9, 900)
    v_in = np.clip((t - 1.0) / 0.5, 0, 1) * 5.0
    v_in = np.where(t > 5.0, np.clip(1 - (t - 5.0) / 0.5, 0, 1) * 5.0, v_in)

    def _resp(vfinal, tau_r, tau_f):
        up = vfinal * (1 - np.exp(-np.clip(t - 1.5, 0, None) / tau_r))
        hold = vfinal * (1 - np.exp(-(5.0 - 1.5) / tau_r))
        down = hold * np.exp(-np.clip(t - 5.0, 0, None) / tau_f)
        return np.where(t < 1.5, 0.0, np.where(t <= 5.0, up, down))

    v_nmos = _resp(4.0, 0.9, 0.35)
    v_tg = _resp(5.0, 0.6, 0.35)
    panels = (
        (ax1, v_nmos, "NMOS 传输管：传 1 停在 $V_{DD}-V_{TH}$", "弱 1：停在 4 V（少一个 $V_{TH}$）", (4.4, 3.9)),
        (ax2, v_tg, "CMOS 传输门：传 1 达到 $V_{DD}$", "满摆幅：升到 5 V", (3.4, 4.85)),
    )
    for ax, vout, title, note, xy in panels:
        ax.axhspan(4.0, 5.0, color=ORANGE, alpha=0.10, lw=0)
        ax.plot(t, v_in, color=GREY, ls="--", lw=1.4, label="输入 $v_I$")
        ax.plot(t, vout, color=PRIMARY, lw=2.1, label="输出 $v_O$")
        ax.axhline(5.0, color=GREY, ls=":", lw=0.9)
        ax.axhline(4.0, color=GREY, ls=":", lw=0.9)
        ax.text(0.15, 5.06, "$V_{DD}$", ha="left", fontsize=8.5, color="#555555")
        ax.text(0.15, 4.06, "$V_{DD}-V_{TH}$", ha="left", fontsize=8.5, color="#555555")
        ax.annotate(
            note,
            xy=xy,
            xytext=(4.7, 1.35),
            fontsize=8.5,
            color=SECONDARY,
            arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
        )
        ax.set_xlim(0, 9)
        ax.set_ylim(-0.3, 5.9)
        ax.set_xlabel("时间 (ns)")
        ax.set_ylabel("电压 (V)")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls=":")
        ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.text(0.15, 4.5, "少掉的 $V_{TH}$", fontsize=8, color=ORANGE)
    return save(fig, "3.3", "ptl-level-drop", output_dir)


def _level_restoration(output_dir: Path | None) -> Path:
    """9.3 电平恢复电路：传输管 + 反相器 + 弱 PMOS 反馈。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.0)
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.35, 7.0)
    ax.axis("off")
    ax.set_title("电平恢复：弱 PMOS 把节点 X 从 $V_{DD}-V_{TH}$ 拉回 $V_{DD}$", fontsize=10.5)
    ax.text(0.2, 4.55, "$V_{in}$", fontsize=11)
    _arrow(ax, 0.25, 4.2, 1.3, 4.2)
    _block(ax, 2.15, 4.2, 1.7, 1.2, "NMOS\n传输管", color=SECONDARY, fill="#FDF0EA", fontsize=9.5)
    _arrow(ax, 3.0, 4.2, 4.1, 4.2)
    ax.plot([4.2], [4.2], "o", color=OKABE_ITO["black"], ms=6)
    ax.text(4.2, 4.9, "节点 X", ha="center", fontsize=10, color=SECONDARY)
    _arrow(ax, 4.3, 4.2, 4.85, 4.2)
    ax.add_patch(Polygon([[4.9, 4.9], [4.9, 3.5], [6.3, 4.2]], closed=True, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax.add_patch(Circle((6.45, 4.2), 0.14, facecolor="white", edgecolor=PRIMARY, lw=1.4))
    ax.text(5.55, 4.2, "反相器", ha="center", va="center", fontsize=9)
    _arrow(ax, 6.6, 4.2, 8.2, 4.2)
    ax.plot([8.35], [4.2], "o", color=OKABE_ITO["black"], ms=6)
    ax.text(8.55, 4.2, "$V_{out}$", va="center", fontsize=11)
    # 反馈支路
    ax.plot([7.55, 7.55], [4.2, 1.8], color=OKABE_ITO["black"], lw=1.5)
    ax.plot([7.55, 6.75], [1.8, 1.8], color=OKABE_ITO["black"], lw=1.5)
    _block(ax, 5.85, 1.8, 1.7, 1.2, "弱 PMOS\n长沟道/小宽度", color=PRIMARY, fill="#EAF2F8", fontsize=8.5)
    _arrow(ax, 5.0, 1.8, 4.25, 1.8)
    ax.plot([4.2, 4.2], [1.8, 4.2], color=OKABE_ITO["black"], lw=1.5)
    ax.text(7.7, 3.0, "反馈", fontsize=8.5, color=GREY)
    ax.text(0.3, 0.55, "过程：X 为弱 1 → 反相器输出 0 → 弱 PMOS 导通 → 把 X 拉回 $V_{DD}$（强 1）", fontsize=9, color="#333333")
    ax.text(0.3, 0.02, "设计要点：恢复 PMOS 必须远弱于传输管的下拉能力，否则会与下拉路径冲突", fontsize=9, color="#333333")
    return save(fig, "3.3", "level-restoration", output_dir)


def _oc_wired_and(output_dir: Path | None) -> Path:
    """4.5 两个 OC 门输出并联、经上拉电阻实现线与。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("两个 OC 门输出并联：上拉电阻实现线与", fontsize=10.5)
    _block(ax, 2.0, 5.0, 2.2, 1.2, "OC 门 1\n$\\overline{AB}$", color=SECONDARY, fill="#FDF0EA", fontsize=9.5)
    _block(ax, 2.0, 2.6, 2.2, 1.2, "OC 门 2\n$\\overline{CD}$", color=SECONDARY, fill="#FDF0EA", fontsize=9.5)
    ax.text(0.05, 5.0, "$A,B$", fontsize=10, va="center")
    ax.text(0.05, 2.6, "$C,D$", fontsize=10, va="center")
    _arrow(ax, 0.55, 5.0, 0.85, 5.0)
    _arrow(ax, 0.55, 2.6, 0.85, 2.6)
    ax.plot([3.1, 5.0], [5.0, 5.0], color=OKABE_ITO["black"], lw=1.6)
    ax.plot([3.1, 5.0], [2.6, 2.6], color=OKABE_ITO["black"], lw=1.6)
    ax.plot([5.0, 5.0], [2.6, 5.0], color=OKABE_ITO["black"], lw=1.6)
    ax.plot([5.0], [3.8], "o", color=OKABE_ITO["black"], ms=6)
    ax.text(5.2, 3.55, "$Y$", fontsize=11)
    # 上拉电阻
    ax.plot([5.0, 5.0], [3.8, 4.7], color=OKABE_ITO["black"], lw=1.6)
    ax.add_patch(Rectangle((4.72, 4.7), 0.56, 1.2, facecolor="white", edgecolor=OKABE_ITO["black"], lw=1.4))
    ax.text(5.45, 5.3, "$R_L$", va="center", fontsize=10)
    ax.plot([5.0, 5.0], [5.9, 6.5], color=OKABE_ITO["black"], lw=1.6)
    ax.plot([4.2, 5.8], [6.5, 6.5], color=OKABE_ITO["black"], lw=1.6)
    ax.text(5.0, 6.85, "$V_{CC}'$（外部上拉电源）", ha="center", fontsize=9.5)
    ax.plot([5.0, 7.4], [3.8, 3.8], color=OKABE_ITO["black"], lw=1.6)
    ax.plot([7.4], [3.8], "o", color=OKABE_ITO["black"], ms=6)
    ax.text(7.55, 4.1, "$Y$", fontsize=11)
    ax.text(9.6, 4.5, "$Y=\\overline{AB}\\cdot\\overline{CD}=\\overline{AB+CD}$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(6.2, 1.55, "任一 OC 门输出低 → 公共端 Y 被拉低（灌电流）", fontsize=9, color="#333333")
    ax.text(6.2, 0.85, "全部 OC 门截止 → 由上拉电阻 $R_L$ 把 Y 拉到高电平", fontsize=9, color="#333333")
    return save(fig, "3.3", "oc-wired-and", output_dir)


def _logic_family_compare(output_dir: Path | None) -> Path:
    """6.1 TTL/CMOS/ECL/I2L 速度-功耗与电源、抗噪对比。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.6, 3.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.45], wspace=0.25)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    data = (
        ("ECL", 1.0, 25.0, (6, 6)),
        ("TTL", 9.0, 2.0, (6, 4)),
        ("$I^2L$", 10.0, 0.05, (6, 6)),
        ("CMOS", 25.0, 0.01, (6, 4)),
    )
    for name, td, pw, off in data:
        ax1.plot([td], [pw], "o", ms=8, color=PRIMARY if name == "CMOS" else SECONDARY)
        ax1.annotate(name, xy=(td, pw), xytext=off, textcoords="offset points", fontsize=9, color="#333333")
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(0.5, 60)
    ax1.set_ylim(0.004, 100)
    ax1.set_xticks([0.5, 1, 2, 5, 10, 20, 50])
    ax1.set_xticklabels(["0.5", "1", "2", "5", "10", "20", "50"])
    ax1.set_yticks([0.01, 0.1, 1, 10, 100])
    ax1.set_yticklabels(["0.01", "0.1", "1", "10", "100"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("传输延迟 $t_{pd}$ (ns)")
    ax1.set_ylabel("单门静态功耗 (mW)")
    ax1.set_title("速度与功耗（对数坐标）", fontsize=10.5)
    ax1.grid(True, which="both", ls=":")

    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    ax2.set_title("四类逻辑系列典型对比", fontsize=10.5)
    cols = ["系列", "延迟", "单门功耗", "电源", "噪声容限", "定位"]
    xs = [0.02, 0.13, 0.30, 0.49, 0.64, 0.83]
    rows = [
        ["TTL", "约 10 ns", "约 2 mW", "+5 V", "约 0.4 V", "通用经典"],
        ["CMOS", "10-50 ns", "静态约 0", "3-15 V", "约 1.5 V", "低功耗高集成"],
        ["ECL", "0.5-2 ns", "25-50 mW", "-5.2 V", "0.2-0.3 V", "超高速"],
        ["$I^2L$", "10-20 ns", "约 0.05 mW", "1-2 V", "较低", "早期高集成"],
    ]
    ax2.add_patch(Rectangle((0.0, 0.76), 1.0, 0.14, facecolor="#EAF2F8", edgecolor=GREY, lw=0.8))
    for x, c in zip(xs, cols):
        ax2.text(x, 0.83, c, fontsize=9, va="center", fontweight="bold")
    for i, row in enumerate(rows):
        y = 0.65 - i * 0.17
        if i % 2 == 1:
            ax2.add_patch(Rectangle((0.0, y - 0.085), 1.0, 0.17, facecolor="#F7F7F7", edgecolor="none"))
        for x, val in zip(xs, row):
            ax2.text(x, y, val, fontsize=8.8, va="center")
    ax2.text(0.0, 0.02, "注：数值为常见系列的典型量级，具体以器件手册为准。", fontsize=8, color="#666666")
    return save(fig, "3.3", "logic-family-compare", output_dir)


def _cmos_rc_delay(output_dir: Path | None) -> Path:
    """8.4 RC 充电 0.69 R_eq C_L 与串/并联 NMOS 路径延迟差异。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    x = np.linspace(0, 4, 500)
    ax1.plot(x, 1 - np.exp(-x), color=PRIMARY, lw=2.0)
    ax1.axhline(0.5, color=GREY, ls="--", lw=0.9)
    ax1.axhline(0.632, color=GREY, ls=":", lw=0.9)
    ax1.plot([0.69], [0.5], "o", color=SECONDARY, ms=6)
    ax1.annotate(
        "$t=0.69R_{eq}C_L$：充到 50%",
        xy=(0.69, 0.5),
        xytext=(1.2, 0.28),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.plot([1.0], [0.632], "o", color=ACCENT, ms=6)
    ax1.annotate(
        "$t=R_{eq}C_L$：充到 63%",
        xy=(1.0, 0.632),
        xytext=(1.6, 0.82),
        fontsize=8.5,
        color=ACCENT,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9),
    )
    ax1.set_xlim(0, 4)
    ax1.set_ylim(0, 1.05)
    ax1.set_xlabel("时间（以 $R_{eq}C_L$ 为单位）")
    ax1.set_ylabel("$v_{out}/V_{DD}$")
    ax1.set_title("RC 充电：延迟取充到 50% 的时间", fontsize=10)
    ax1.grid(True, ls=":")

    labels = ["单管导通\n（并联）", "两管串联\n（未加宽）", "两管串联\n（各加宽 2 倍）"]
    vals = [1.0, 2.0, 1.0]
    ax2.bar([0, 1, 2], vals, color=[ACCENT, SECONDARY, PRIMARY], width=0.55, alpha=0.85)
    for i, v in enumerate(vals):
        ax2.text(i, v + 0.08, "$%.1f\\,t_p$" % v, ha="center", fontsize=9)
    ax2.set_xticks([0, 1, 2], labels, fontsize=8.5)
    ax2.set_ylim(0, 2.7)
    ax2.set_ylabel("相对延迟（$R_{eq}$ 的倍数）")
    ax2.set_title("串联管越多，等效电阻越大", fontsize=10)
    ax2.grid(True, axis="y", ls=":")
    ax2.text(0.5, 2.42, "加宽可把串联多出的电阻抵消", ha="center", fontsize=8.5, color="#444444")
    return save(fig, "3.3", "cmos-rc-delay", output_dir)


def _fanout_noise_margin(output_dir: Path | None) -> Path:
    """算一遍：74LS 扇出 20 与高/低噪声容限 0.4 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    ax1.bar([0, 1], [20, 20], color=[PRIMARY, SECONDARY], width=0.5, alpha=0.85)
    ax1.axhline(20, color=GREY, ls="--", lw=1.0)
    ax1.text(0.5, 23.5, "$N=\\min(20,20)=20$", ha="center", fontsize=9.5, color="#333333")
    ax1.text(0, 20.8, "$8/0.4=20$", ha="center", fontsize=9)
    ax1.text(1, 20.8, "$0.4/0.02=20$", ha="center", fontsize=9)
    ax1.text(0.5, 22.3, "工程上常取 $\\leq 10$ 留裕量", ha="center", fontsize=8.5, color="#555555")
    ax1.set_xticks([0, 1], ["灌电流支路\n$I_{OL}/I_{IL}$", "拉电流支路\n$I_{OH}/I_{IH}$"], fontsize=9)
    ax1.set_ylim(0, 26)
    ax1.set_ylabel("可驱动的同类门数")
    ax1.set_title("扇出：两条约束取更紧的一条", fontsize=10)
    ax1.grid(True, axis="y", ls=":")

    ax2.set_xlim(0, 1.7)
    ax2.set_ylim(0, 2.8)
    ax2.axhspan(0.8, 2.0, color=GREY, alpha=0.15, lw=0)
    ax2.text(1.55, 1.4, "不确定区", ha="right", va="center", fontsize=8.5, color="#666666")
    for y, lab, c in (
        (0.4, "$V_{OL(max)}=0.4$ V", SECONDARY),
        (0.8, "$V_{IL(max)}=0.8$ V", SECONDARY),
        (2.0, "$V_{IH(min)}=2.0$ V", PRIMARY),
        (2.4, "$V_{OH(min)}=2.4$ V", PRIMARY),
    ):
        ax2.axhline(y, color=c, lw=1.2, ls="--")
        ax2.text(0.02, y + 0.06, lab, fontsize=8.3, color=c)
    ax2.annotate("", xy=(1.25, 0.8), xytext=(1.25, 0.4), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax2.text(1.3, 0.6, "$V_{NL}=0.4$ V", va="center", fontsize=8.5, color=ORANGE)
    ax2.annotate("", xy=(1.25, 2.4), xytext=(1.25, 2.0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax2.text(1.3, 2.2, "$V_{NH}=0.4$ V", va="center", fontsize=8.5, color=ORANGE)
    ax2.text(0.02, 0.05, "0.4 V 约为 5 V 电源的 8%", fontsize=8, color="#555555")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("噪声容限：高、低各 0.4 V 余量", fontsize=10)
    return save(fig, "3.3", "fanout-noise-margin", output_dir)


def _two_stage_gate(output_dir, slug, stage_box, stage_short, y1_expr, final_expr, rows, note):
    """TTL 门的两级结构（与非/或非/异或 + 反相器）与真值表。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(8.8, 3.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.18)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.set_title("两级结构：先" + stage_short + "，再取反", fontsize=10.5)
    ax1.text(0.15, 4.55, "$A$", fontsize=11)
    ax1.text(0.15, 3.15, "$B$", fontsize=11)
    _arrow(ax1, 0.5, 4.55, 1.45, 4.3)
    _arrow(ax1, 0.5, 3.15, 1.45, 3.4)
    _block(ax1, 2.55, 3.85, 2.1, 1.7, stage_box, color=PRIMARY, fontsize=9.5)
    _arrow(ax1, 3.6, 3.85, 5.9, 3.85)
    ax1.text(4.75, 4.35, "$Y_1=" + y1_expr + "$", ha="center", fontsize=9.5)
    _block(ax1, 6.95, 3.85, 2.1, 1.7, "TTL 反相器\n（第 2 节）", color=PRIMARY, fontsize=9.5)
    _arrow(ax1, 8.0, 3.85, 9.0, 3.85)
    ax1.text(9.2, 3.85, "$Y$", va="center", fontsize=11)
    ax1.text(5.0, 1.45, "$Y=" + final_expr + "$", ha="center", fontsize=10.5, color=PRIMARY)
    ax1.text(5.0, 0.55, note, ha="center", fontsize=8.5, color="#444444")
    _table(ax2, ["A", "B", "$Y_1$", "$Y$"], rows, title="真值表")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    return save(fig, "3.3", slug, output_dir)


def _ttl_and_gate(output_dir: Path | None) -> Path:
    """4.9 TTL 与门：与非门 + 反相器（区分 4.1 的与非门图）。"""
    return _two_stage_gate(
        output_dir,
        "ttl-and-gate",
        "TTL 与非门\n（4.1 节结构）",
        "与非",
        "\\overline{A\\cdot B}",
        "\\overline{\\overline{A\\cdot B}}=A\\cdot B",
        [["0", "0", "1", "0"], ["0", "1", "1", "0"], ["1", "0", "1", "0"], ["1", "1", "0", "1"]],
        "两级结构增加一级延迟；74LS08 是四路二输入与门",
    )


def _ttl_or_gate(output_dir: Path | None) -> Path:
    """4.10 TTL 或门：或非门 + 反相器（区分 4.7 的或非门图）。"""
    return _two_stage_gate(
        output_dir,
        "ttl-or-gate",
        "TTL 或非门\n（4.7 节结构）",
        "或非",
        "\\overline{A+B}",
        "\\overline{\\overline{A+B}}=A+B",
        [["0", "0", "1", "0"], ["0", "1", "0", "1"], ["1", "0", "0", "1"], ["1", "1", "0", "1"]],
        "与与门对称；74LS32 是四路二输入或门",
    )


def _ttl_xnor_gate(output_dir: Path | None) -> Path:
    """4.12 TTL 同或门：异或门 + 反相器（区分 4.11 的异或门图）。"""
    return _two_stage_gate(
        output_dir,
        "ttl-xnor-gate",
        "TTL 异或门\n（4.11 节结构）",
        "异或",
        "A\\oplus B",
        "\\overline{A\\oplus B}=A\\odot B",
        [["0", "0", "0", "1"], ["0", "1", "1", "0"], ["1", "0", "1", "0"], ["1", "1", "0", "1"]],
        "同或 = 异或取反；常用于比较器判断两数相等",
    )


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _cmos_inverter(output_dir),
        _ttl_vtc(output_dir),
        _gate_delay_timing(output_dir),
        _mos_switch_model(output_dir),
        _ptl_level_drop(output_dir),
        _level_restoration(output_dir),
        _oc_wired_and(output_dir),
        _logic_family_compare(output_dir),
        _cmos_rc_delay(output_dir),
        _fanout_noise_margin(output_dir),
        _ttl_and_gate(output_dir),
        _ttl_or_gate(output_dir),
        _ttl_xnor_gate(output_dir),
    ]
