"""4.37 存储器：SRAM 阵列/灵敏放大器与读访问时序。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=8.5):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _array(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")

    _rect(ax, 1.5, 7.15, 6.2, 0.6, "预充电路（BL/BLB → VDD）", color="#FFF4E0",
          edge="#D55E00", fontsize=9)

    for x in (2.3, 3.7, 5.5, 6.9):
        ax.plot([x, x], [7.15, 1.4], color=PRIMARY, linewidth=1.4)
    ax.text(2.3, 6.98, "BL", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(3.7, 6.98, "BLB", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(5.5, 6.98, "BL", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})
    ax.text(6.9, 6.98, "BLB", fontsize=9, color=PRIMARY, ha="center",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6})

    for y in (5.4, 3.4):
        ax.plot([0.5, 8.3], [y, y], color=SECONDARY, linewidth=1.6)
    ax.text(0.35, 5.4, "WL0", fontsize=9, color=SECONDARY, ha="right", va="center")
    ax.text(0.35, 3.4, "WL1", fontsize=9, color=SECONDARY, ha="right", va="center")

    for y in (5.4, 3.4):
        for x in (3.0, 6.2):
            _rect(ax, x - 1.0, y - 0.6, 2.0, 1.2, "6T\n单元", color="#EAF2F8",
                  edge="#0072B2", fontsize=8.5)

    _rect(ax, 1.5, 0.35, 3.0, 0.8, "灵敏放大器 SA", color="#E8F5EE", edge="#009E73",
          fontsize=9)
    ax.annotate("", xy=(2.3, 1.15), xytext=(2.3, 1.4),
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})
    ax.annotate("", xy=(3.7, 1.15), xytext=(3.7, 1.4),
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})
    ax.annotate("", xy=(5.1, 0.75), xytext=(4.5, 0.75),
                arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.4})
    ax.text(4.55, 0.9, "Dout", fontsize=9, va="bottom")

    _rect(ax, 5.5, 0.35, 3.5, 0.8, "列选择 / 写驱动", color="#EAF2F8", edge="#0072B2",
          fontsize=8.5)
    for x in (5.5, 6.9):
        ax.annotate("", xy=(x, 1.15), xytext=(x, 1.4),
                    arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.2})

    ax.text(4.8, 7.95, "SRAM 阵列：字线点名、位线传差分、SA 锁存", fontsize=10,
            ha="center")
    ax.text(0.4, 1.0, "行译码\n选 WL", fontsize=8.5, color="#555555")


def _timing(axs):
    t = np.linspace(0, 6, 1200)
    t_wl, t_sa, t_out = 1.0, 3.0, 3.3

    pre = np.where(t < t_wl, 1.0, 0.0)
    wl = np.where((t >= t_wl) & (t < 5.0), 1.0, 0.0)
    bl = np.where(t < t_wl, 1.0, 1.0 - 0.15 * np.clip((t - t_wl) / 1.0, 0, 1))
    blb = np.ones_like(t)
    sae = np.where((t >= t_sa) & (t < 4.0), 1.0, 0.0)
    dout = np.where(t >= t_out, 1.0, 0.0)

    axs[0].step(t, pre, where="post", color=PRIMARY)
    axs[0].set_ylabel("预充")
    axs[0].set_ylim(-0.1, 1.3)

    axs[1].step(t, wl, where="post", color=SECONDARY)
    axs[1].set_ylabel("WL")
    axs[1].set_ylim(-0.1, 1.3)

    axs[2].plot(t, blb, color=PRIMARY, linewidth=1.6, label="BLB")
    axs[2].plot(t, bl, color=SECONDARY, linewidth=1.6, label="BL")
    axs[2].set_ylabel("位线 (V)")
    axs[2].set_ylim(0.8, 1.05)
    axs[2].set_yticks([0.85, 0.95, 1.0])
    axs[2].set_yticklabels(["0.85", "0.95", "1.0"])
    axs[2].legend(loc="lower left", frameon=False, prop={"size": 8})
    axs[2].annotate(
        "",
        xy=(t_sa + 0.35, 0.85),
        xytext=(t_sa + 0.35, 1.0),
        arrowprops={"arrowstyle": "<->", "color": ACCENT, "lw": 1.0},
    )
    axs[2].text(t_sa + 0.45, 0.89, "ΔVBL≈150 mV", fontsize=8, color=ACCENT)

    axs[3].step(t, sae, where="post", color=ACCENT)
    axs[3].set_ylabel("SAE")
    axs[3].set_ylim(-0.1, 1.3)

    axs[4].step(t, dout, where="post", color=OKABE_ITO["orange"])
    axs[4].set_ylabel("Dout")
    axs[4].set_ylim(-0.1, 1.3)
    axs[4].set_xlabel("时间 (ns)")

    for ax in (axs[0], axs[1], axs[3], axs[4]):
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["0", "1"])
        for x in (t_wl, t_sa, 4.0, 5.0):
            ax.axvline(x, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    axs[2].grid(True, linestyle="--", alpha=0.6)
    for x in (t_wl, t_sa, 4.0, 5.0):
        axs[2].axvline(x, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)

    axs[1].text(t_wl + 0.05, 1.12, "$t_{WL}$", fontsize=8, color="#555555")
    axs[2].text(t_wl + 0.8, 0.90, "$t_{dev}$", fontsize=8, color="#555555")
    axs[3].text(t_sa + 0.05, 1.12, "$t_{SA}$", fontsize=8, color="#555555")
    axs[4].text(t_out + 0.05, 1.12, "$t_{out}$", fontsize=8, color="#555555")
    axs[0].set_xlim(0, 6)
    axs[0].set_title("SRAM 读访问时序：预充→字线→位线建立→灵敏放大→输出", fontsize=10)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.37）：读/写操作、SNM、单元对比、阵列与译码、算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save


def _box(ax, x, y, w, h, text, face="#EAF2F8", edge=PRIMARY, fontsize=8.5, lw=1.1):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor=face, edgecolor=edge, linewidth=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, linespacing=1.25)


def _inv(ax, x, y, direction, label=None, label_dy=0.72):
    from matplotlib.patches import Circle, Polygon

    if direction == "right":
        tri = [(x, y - 0.45), (x, y + 0.45), (x + 1.0, y)]
        bx = x + 1.12
    else:
        tri = [(x, y - 0.45), (x, y + 0.45), (x - 1.0, y)]
        bx = x - 1.12
    ax.add_patch(Polygon(tri, closed=True, facecolor="#F4F8FB", edgecolor=PRIMARY, lw=1.3))
    ax.add_patch(Circle((bx, y), 0.10, facecolor="white", edgecolor=PRIMARY, lw=1.2))
    if label:
        ax.text((x + bx) / 2, y + label_dy, label, ha="center",
                va="bottom" if label_dy > 0 else "top", fontsize=8, color="#333333")


def _cell_skeleton(ax, mode):
    """6T 单元读/写示意图骨架：两个交叉耦合反相器 + 两个访问管。"""
    from matplotlib.patches import FancyArrowPatch

    ax.set_xlim(0, 10)
    ax.set_ylim(0.4, 7.2)
    ax.axis("off")

    qx, qbx = 2.9, 7.3
    ax.plot([qx, qx], [2.3, 5.6], color=PRIMARY, lw=1.4)
    ax.plot([qbx, qbx], [2.3, 5.6], color=PRIMARY, lw=1.4)

    # 上：反相器 2（Q -> QB）；下：反相器 1（QB -> Q）
    ax.plot([qx, 4.0], [5.6, 5.6], color=PRIMARY, lw=1.4)
    _inv(ax, 4.0, 5.6, "right", "反相器 2（M3/M4）")
    ax.plot([5.22, qbx], [5.6, 5.6], color=PRIMARY, lw=1.4)
    ax.plot([qbx, 6.2], [2.3, 2.3], color=PRIMARY, lw=1.4)
    _inv(ax, 6.2, 2.3, "left", "反相器 1（M1/M2）", label_dy=-0.62)
    ax.plot([4.98, qx], [2.3, 2.3], color=PRIMARY, lw=1.4)

    ax.text(qx - 0.15, 5.75, "Q", ha="right", va="bottom", fontsize=10)
    ax.text(qbx + 0.15, 5.75, "QB", ha="left", va="bottom", fontsize=10)

    # 访问管 M5 / M6
    _box(ax, 1.15, 3.75, 1.15, 0.85, "M5", fontsize=8.5)
    _box(ax, 7.85, 3.75, 1.15, 0.85, "M6", fontsize=8.5)
    ax.plot([0.65, 0.65], [0.9, 6.3], color=PRIMARY, lw=1.4)
    ax.plot([9.35, 9.35], [0.9, 6.3], color=PRIMARY, lw=1.4)
    ax.plot([0.65, 1.15], [4.18, 4.18], color=PRIMARY, lw=1.4)
    ax.plot([2.30, qx], [4.18, 4.18], color=PRIMARY, lw=1.4)
    ax.plot([qbx, 7.85], [4.18, 4.18], color=PRIMARY, lw=1.4)
    ax.plot([9.00, 9.35], [4.18, 4.18], color=PRIMARY, lw=1.4)

    # 字线 WL 同时接两个访问管栅极
    ax.plot([1.72, 1.72], [3.75, 1.2], color=SECONDARY, lw=1.3)
    ax.plot([8.42, 8.42], [3.75, 1.2], color=SECONDARY, lw=1.3)
    ax.plot([1.72, 8.42], [1.2, 1.2], color=SECONDARY, lw=1.3)
    ax.text(5.05, 0.82, "WL = VDD（字线选中）", ha="center", va="center",
            fontsize=8.5, color=SECONDARY)

    if mode == "read":
        ax.text(0.65, 6.5, "BL（预充 VDD）", ha="center", va="bottom", fontsize=8.5)
        ax.text(9.35, 6.5, "BLB（预充 VDD）", ha="center", va="bottom", fontsize=8.5)
        ax.add_patch(FancyArrowPatch((0.75, 4.82), (2.2, 4.82), arrowstyle="-|>",
                                     mutation_scale=11, color=SECONDARY, lw=1.4))
        ax.text(1.47, 5.0, "读电流", ha="center", va="bottom", fontsize=8, color=SECONDARY)
        ax.add_patch(FancyArrowPatch((qx, 4.6), (qx, 3.1), arrowstyle="-|>",
                                     mutation_scale=11, color=SECONDARY, lw=1.4))
        ax.text(5.0, 4.38, "BL 经 M5 拉 Q\nQ 经 M1 入地", ha="center", va="center",
                fontsize=8, color="#333333")
        ax.text(5.0, 3.62, "M5 与 M1 分压：\n$V_{Q,read}$ 被抬高", ha="center", va="center",
                fontsize=8, color=SECONDARY)
    else:
        ax.text(0.65, 6.5, "BL = 0（写 0）", ha="center", va="bottom", fontsize=8.5)
        ax.text(9.35, 6.5, "BLB = VDD", ha="center", va="bottom", fontsize=8.5)
        ax.add_patch(FancyArrowPatch((2.2, 4.82), (0.75, 4.82), arrowstyle="-|>",
                                     mutation_scale=11, color=SECONDARY, lw=1.4))
        ax.text(1.47, 5.0, "写电流", ha="center", va="bottom", fontsize=8, color=SECONDARY)
        ax.add_patch(FancyArrowPatch((qx, 4.6), (qx, 3.1), arrowstyle="-|>",
                                     mutation_scale=11, color=SECONDARY, lw=1.4))
        ax.text(5.0, 4.38, "M5 强拉 Q 向 0\n对抗 M2 上拉", ha="center", va="center",
                fontsize=8, color="#333333")
        ax.text(5.0, 3.62, "必须压过翻转条件\n$V_Q < V_{DD}-|V_{tp}|$", ha="center", va="center",
                fontsize=8, color=SECONDARY)
    return ax


def _read_cell(output_dir: Path | None) -> Path:
    """2.2 读操作：WL 选中后 BL 经 M5 与 M1 分压，Q 被抬高但不许越过翻转阈值。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.55, 1.0])
    _cell_skeleton(ax1, "read")
    ax1.set_title("6T 读操作：BL 经 M5 把 Q 点抬高", fontsize=10)

    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1.12)
    ax2.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.text(0.02, 1.02, "$V_{DD}$=1.0 V", fontsize=8.5, color="#555555")
    ax2.axhline(0.45, color=ORANGE, ls="--", lw=1.3)
    ax2.text(0.02, 0.47, "$V_{trip,inv}\\approx$0.45 V", fontsize=8.5, color=ORANGE)
    ax2.bar([0.30], [0.15], width=0.18, color=PRIMARY, alpha=0.55)
    ax2.text(0.30, 0.19, "$V_{Q,read}$\n$\\approx$0.15 V", ha="center", va="bottom",
             fontsize=8.5, color=PRIMARY)
    ax2.annotate("", xy=(0.62, 0.45), xytext=(0.62, 0.15),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.4))
    ax2.text(0.66, 0.30, "$RM_{read}$\n$\\approx$0.30 V", fontsize=8.5, color=GREEN, va="center")
    ax2.text(0.62, 0.04, "保持态 Q=0", ha="center", va="bottom", fontsize=8, color="#555555")
    ax2.set_ylabel("节点电压 (V)")
    ax2.set_xticks([])
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("读裕量：离翻转阈值还有多远", fontsize=9.5)
    return save(fig, "4.37", "sram-read-cell", output_dir)


def _write_cell(output_dir: Path | None) -> Path:
    """2.3 写操作：BL=0 经 M5 强拉 Q，越过 V_DD-|V_tp| 后正反馈翻转。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[1.55, 1.0])
    _cell_skeleton(ax1, "write")
    ax1.set_title("6T 写 0：BL 经 M5 强拉 Q 点", fontsize=10)

    t = np.linspace(0, 1, 600)
    twl = 0.15
    pull = 1 - 0.40 * (1 - np.exp(-np.clip(t - twl, 0, None) / 0.12))
    s = 1 / (1 + np.exp(-(t - 0.40) / 0.025))
    q = np.where(t < twl, 1.0, pull * (1 - s) + 0.05 * s)
    qb = 1 - q
    t_cross = t[np.argmin(np.abs(q - 0.70))]

    ax2.plot(t, q, color=PRIMARY, lw=1.9, label="$V_Q$")
    ax2.plot(t, qb, color=SECONDARY, lw=1.9, label="$V_{QB}$")
    ax2.axhline(0.70, color=ORANGE, ls="--", lw=1.2)
    ax2.text(0.62, 0.74, "$V_{DD}-|V_{tp}|\\approx$0.70 V", fontsize=8, color=ORANGE)
    ax2.axvline(twl, color=GREY, ls=":", lw=1.0)
    ax2.text(twl + 0.02, 0.06, "WL 开启", fontsize=8, color="#555555")
    ax2.axvline(t_cross, color=GREY, ls=":", lw=1.0)
    ax2.annotate("越过门槛\n正反馈翻转", xy=(t_cross, 0.70), xytext=(t_cross + 0.10, 0.90),
                 fontsize=8, color="#555555",
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-0.05, 1.15)
    ax2.set_xlabel("时间（归一化）")
    ax2.set_ylabel("节点电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("Q 拉过门槛后，QB 被反相器 2 拉高", fontsize=9.5)
    return save(fig, "4.37", "sram-write-cell", output_dir)


def _snm_butterfly(output_dir: Path | None) -> Path:
    """2.4 蝴蝶曲线：两条反相器 VTC 互为镜像，内接最大正方形边长即 SNM。"""
    from matplotlib.patches import Polygon

    fig, axes = panel_grid(2, width=4.4, height=3.9)
    vm, n = 0.42, 5

    def f(x):
        return 1.0 / (1.0 + (x / vm) ** n)

    def max_square(lift):
        def g(y):
            return f(y) + lift * y ** 3

        ys = np.linspace(0, 1, 20001)
        gv = g(ys)
        xs = np.linspace(0, 0.45, 901)
        yl = np.interp(xs, gv[::-1], ys[::-1])
        ss = np.linspace(0, 0.6, 1201)
        best_s, best_xy = 0.0, (0.0, 0.0)
        for x0, y0 in zip(xs, yl):
            val = g(x0 + ss) - y0 - ss
            ok = np.where(val >= 0)[0]
            if len(ok):
                s = ss[ok[-1]]
                if s > best_s:
                    best_s, best_xy = s, (x0, y0)
        return best_s, best_xy, g

    x = np.linspace(0, 1, 600)
    for ax, lift, title in (
        (axes[0], 0.0, "(a) 保持态：眼图大"),
        (axes[1], 0.18, "(b) 读态（WL 选中）：Q 被抬升，眼图变小"),
    ):
        s, (x0, y0), g = max_square(lift)
        ax.plot(x, g(x), color=PRIMARY, lw=1.8, label="反相器 2 的 VTC（$V_Q\\to V_{QB}$）")
        ax.plot(g(x), x, color=SECONDARY, lw=1.8, label="反相器 1 的 VTC（旋转 $90^\\circ$）")
        ax.plot([x0, x0 + s, x0 + s, x0, x0], [y0, y0, y0 + s, y0 + s, y0],
                color=ORANGE, lw=1.5)
        ax.fill([x0, x0 + s, x0 + s, x0], [y0, y0, y0 + s, y0 + s],
                color=ORANGE, alpha=0.18, lw=0)
        ax.plot([y0, y0 + s, y0 + s, y0, y0], [x0, x0, x0 + s, x0 + s, x0],
                color=ORANGE, lw=1.5)
        ax.fill([y0, y0 + s, y0 + s, y0], [x0, x0, x0 + s, x0 + s],
                color=ORANGE, alpha=0.18, lw=0)
        ax.text(x0 + s / 2, y0 + s / 2, "SNM\n%.2f V" % s, ha="center", va="center",
                fontsize=8, color=ORANGE)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("$V_Q$ (V)")
        ax.set_ylabel("$V_{QB}$ (V)")
        ax.grid(True, ls="--")
        ax.legend(loc="lower left", frameon=False, fontsize=7)
        ax.set_title(title, fontsize=9.5)
    return save(fig, "4.37", "sram-snm-butterfly", output_dir)


def _snm_ncurve(output_dir: Path | None) -> Path:
    """2.4 N 曲线：差分电流对差分电压的峰谷，标临界电压与临界电流。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    vit = 0.45
    i_crit = 25.0
    a = i_crit * 3 * np.sqrt(3) / (2 * vit ** 3)
    v = np.linspace(-0.6, 0.6, 600)
    i = a * v * (vit ** 2 - v ** 2)
    vcrit = vit / np.sqrt(3)

    ax.plot(v, i, color=PRIMARY, lw=2.0, label="$I_{diff}$ 随 $V_{diff}$ 变化的 N 曲线")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.plot([vcrit], [i_crit], "o", color=ORANGE, ms=6)
    ax.plot([-vcrit], [-i_crit], "o", color=GREY, ms=5)
    ax.plot([vcrit, vcrit], [0, i_crit], ls=":", color=ORANGE, lw=1.0)
    ax.plot([0, vcrit], [i_crit, i_crit], ls=":", color=ORANGE, lw=1.0)
    ax.plot([vit, -vit], [0, 0], "o", color=SECONDARY, ms=5)
    ax.text(vcrit + 0.02, i_crit + 2, "$V_{crit}$\n$I_{crit}\\approx$25 $\\mu$A",
            fontsize=8.5, color=ORANGE, va="bottom")
    ax.text(vit + 0.02, 12, "$V_{it}$", fontsize=8.5, color=SECONDARY)
    ax.text(-vit - 0.02, -15, "$-V_{it}$", fontsize=8.5, color=SECONDARY, ha="right")
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(-75, 75)
    ax.set_xlabel("$V_{diff}=V_Q-V_{QB}$ (V)")
    ax.set_ylabel("$I_{diff}=I_Q-I_{QB}$ ($\\mu$A)")
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("N 曲线：峰顶的电压和电流就是 $V_{crit}$、$I_{crit}$", fontsize=10)
    return save(fig, "4.37", "sram-ncurve", output_dir)


def _cell_compare(output_dir: Path | None) -> Path:
    """2.5 6T / 8T / 10T 单元并排：读写共用、读写分离、再加反馈/缓冲。"""
    from matplotlib.patches import FancyArrowPatch

    fig, axes = panel_grid(3, width=3.5, height=3.7)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0.3, 7.2)
        ax.axis("off")

    # (a) 6T
    ax = axes[0]
    qx, qbx = 3.2, 6.8
    ax.plot([qx, qx], [2.6, 5.2], color=PRIMARY, lw=1.3)
    ax.plot([qbx, qbx], [2.6, 5.2], color=PRIMARY, lw=1.3)
    ax.plot([qx, 4.0], [5.2, 5.2], color=PRIMARY, lw=1.3)
    _inv(ax, 4.0, 5.2, "right")
    ax.plot([5.22, qbx], [5.2, 5.2], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 6.0], [2.6, 2.6], color=PRIMARY, lw=1.3)
    _inv(ax, 6.0, 2.6, "left")
    ax.plot([4.78, qx], [2.6, 2.6], color=PRIMARY, lw=1.3)
    _box(ax, 1.5, 3.8, 0.9, 0.8, "M5", fontsize=8)
    _box(ax, 7.6, 3.8, 0.9, 0.8, "M6", fontsize=8)
    ax.plot([1.0, 1.0], [2.4, 5.8], color=PRIMARY, lw=1.3)
    ax.plot([9.0, 9.0], [2.4, 5.8], color=PRIMARY, lw=1.3)
    ax.plot([1.0, 1.5], [4.2, 4.2], color=PRIMARY, lw=1.3)
    ax.plot([2.4, qx], [4.2, 4.2], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 7.6], [4.2, 4.2], color=PRIMARY, lw=1.3)
    ax.plot([8.5, 9.0], [4.2, 4.2], color=PRIMARY, lw=1.3)
    ax.plot([1.95, 1.95], [3.8, 1.2], color=SECONDARY, lw=1.2)
    ax.plot([8.05, 8.05], [3.8, 1.2], color=SECONDARY, lw=1.2)
    ax.plot([1.95, 8.05], [1.2, 1.2], color=SECONDARY, lw=1.2)
    ax.text(5.0, 0.82, "WL", ha="center", va="center", fontsize=8.5, color=SECONDARY)
    ax.text(1.0, 6.0, "BL", ha="center", fontsize=8.5)
    ax.text(9.0, 6.0, "BLB", ha="center", fontsize=8.5)
    ax.text(qx - 0.15, 5.35, "Q", ha="right", fontsize=8.5)
    ax.text(qbx + 0.15, 5.35, "QB", ha="left", fontsize=8.5)
    ax.text(5.0, 0.35, "1 对反相器 + 2 访问管", ha="center", fontsize=7.5, color="#555555")
    ax.set_title("(a) 6T：读写共用", fontsize=9.5)

    # (b) 8T：左侧 6T 写端口 + 右侧独立读端口 M7/M8
    ax = axes[1]
    qx, qbx = 2.2, 4.4
    ax.plot([qx, qx], [2.7, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qbx, qbx], [2.7, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qx, 2.8], [4.9, 4.9], color=PRIMARY, lw=1.3)
    _inv(ax, 2.8, 4.9, "right")
    ax.plot([3.92, qbx], [4.9, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 3.8], [2.7, 2.7], color=PRIMARY, lw=1.3)
    _inv(ax, 3.8, 2.7, "left")
    ax.plot([2.68, qx], [2.7, 2.7], color=PRIMARY, lw=1.3)
    _box(ax, 0.9, 3.6, 0.7, 0.7, "M5", fontsize=7.5)
    _box(ax, 5.0, 3.6, 0.7, 0.7, "M6", fontsize=7.5)
    ax.plot([0.55, 0.55], [2.5, 5.5], color=PRIMARY, lw=1.3)
    ax.plot([6.0, 6.0], [2.5, 5.5], color=PRIMARY, lw=1.3)
    ax.plot([0.55, 0.9], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([1.6, qx], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 5.0], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([5.7, 6.0], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([1.25, 1.25], [3.6, 1.5], color=SECONDARY, lw=1.2)
    ax.plot([5.35, 5.35], [3.6, 1.5], color=SECONDARY, lw=1.2)
    ax.plot([1.25, 5.35], [1.5, 1.5], color=SECONDARY, lw=1.2)
    ax.text(3.3, 1.15, "WL（写端口）", ha="center", va="center", fontsize=7.5, color=SECONDARY)
    ax.text(0.55, 5.7, "BL", ha="center", fontsize=8)
    ax.text(6.0, 5.7, "BLB", ha="center", fontsize=8)
    ax.text(qx - 0.12, 5.05, "Q", ha="right", fontsize=8)
    ax.text(qbx + 0.12, 5.05, "QB", ha="left", fontsize=8)
    # 读端口
    _box(ax, 7.6, 4.1, 1.2, 0.75, "M7", fontsize=7.5, face="#E8F5EE", edge=GREEN)
    _box(ax, 7.6, 2.5, 1.2, 0.75, "M8", fontsize=7.5, face="#E8F5EE", edge=GREEN)
    ax.plot([8.2, 8.2], [6.2, 4.85], color=PRIMARY, lw=1.3)
    ax.plot([8.2, 8.2], [4.1, 3.25], color=PRIMARY, lw=1.3)
    ax.plot([8.2, 8.2], [2.5, 2.05], color=PRIMARY, lw=1.3)
    ax.plot([7.95, 8.45], [2.05, 2.05], color="#333333", lw=1.2)
    ax.plot([8.08, 8.32], [1.9, 1.9], color="#333333", lw=1.1)
    ax.text(8.05, 5.95, "RBL", ha="right", fontsize=8)
    ax.text(8.2, 1.55, "GND", ha="center", fontsize=7)
    ax.plot([qbx, 6.9, 6.9, 7.6], [4.7, 4.7, 4.47, 4.47], color=GREY, lw=1.1, ls="--")
    ax.text(6.55, 5.0, "栅接 QB", ha="center", fontsize=7, color="#555555")
    ax.plot([6.9, 7.6], [2.87, 2.87], color=SECONDARY, lw=1.2)
    ax.text(6.85, 2.87, "RWL", ha="right", va="center", fontsize=7.5, color=SECONDARY)
    ax.text(5.0, 0.35, "6T 写端口 + 独立读端口 M7/M8", ha="center", fontsize=7.5, color="#555555")
    ax.set_title("(b) 8T：加独立读端口", fontsize=9.5)

    # (c) 10T：8T 再加 2 管做反馈增强/缓冲
    ax = axes[2]
    qx, qbx = 2.0, 4.2
    ax.plot([qx, qx], [2.7, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qbx, qbx], [2.7, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qx, 2.6], [4.9, 4.9], color=PRIMARY, lw=1.3)
    _inv(ax, 2.6, 4.9, "right")
    ax.plot([3.72, qbx], [4.9, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 3.6], [2.7, 2.7], color=PRIMARY, lw=1.3)
    _inv(ax, 3.6, 2.7, "left")
    ax.plot([2.48, qx], [2.7, 2.7], color=PRIMARY, lw=1.3)
    _box(ax, 0.8, 3.6, 0.7, 0.7, "M5", fontsize=7.5)
    _box(ax, 4.8, 3.6, 0.7, 0.7, "M6", fontsize=7.5)
    ax.plot([0.45, 0.45], [2.5, 5.5], color=PRIMARY, lw=1.3)
    ax.plot([5.8, 5.8], [2.5, 5.5], color=PRIMARY, lw=1.3)
    ax.plot([0.45, 0.8], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([1.5, qx], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([qbx, 4.8], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([5.5, 5.8], [3.95, 3.95], color=PRIMARY, lw=1.3)
    ax.plot([1.15, 1.15], [3.6, 1.5], color=SECONDARY, lw=1.2)
    ax.plot([5.15, 5.15], [3.6, 1.5], color=SECONDARY, lw=1.2)
    ax.plot([1.15, 5.15], [1.5, 1.5], color=SECONDARY, lw=1.2)
    ax.text(3.15, 1.15, "WL", ha="center", va="center", fontsize=7.5, color=SECONDARY)
    ax.text(0.45, 5.7, "BL", ha="center", fontsize=8)
    ax.text(5.8, 5.7, "BLB", ha="center", fontsize=8)
    ax.text(qx - 0.12, 5.05, "Q", ha="right", fontsize=8)
    ax.text(qbx + 0.12, 5.05, "QB", ha="left", fontsize=8)
    # 读端口
    _box(ax, 6.6, 4.2, 1.0, 0.7, "M7", fontsize=7.5, face="#E8F5EE", edge=GREEN)
    _box(ax, 6.6, 2.7, 1.0, 0.7, "M8", fontsize=7.5, face="#E8F5EE", edge=GREEN)
    ax.plot([7.1, 7.1], [6.1, 4.9], color=PRIMARY, lw=1.3)
    ax.plot([7.1, 7.1], [4.2, 3.4], color=PRIMARY, lw=1.3)
    ax.plot([7.1, 7.1], [2.7, 2.2], color=PRIMARY, lw=1.3)
    ax.plot([6.85, 7.35], [2.2, 2.2], color="#333333", lw=1.2)
    ax.plot([6.98, 7.22], [2.05, 2.05], color="#333333", lw=1.1)
    ax.text(6.95, 5.95, "RBL", ha="right", fontsize=7.5)
    ax.plot([qbx, 6.0, 6.0, 6.6], [4.7, 4.7, 4.55, 4.55], color=GREY, lw=1.0, ls="--")
    ax.plot([6.0, 6.6], [3.05, 3.05], color=SECONDARY, lw=1.1)
    ax.text(6.52, 3.22, "RWL", ha="right", va="center", fontsize=7, color=SECONDARY)
    # 额外 2 管
    _box(ax, 8.2, 4.2, 1.4, 0.7, "M9", fontsize=7.5, face="#FFF4E0", edge=ORANGE)
    _box(ax, 8.2, 2.7, 1.4, 0.7, "M10", fontsize=7.5, face="#FFF4E0", edge=ORANGE)
    ax.plot([8.9, 8.9], [6.0, 4.9], color=ORANGE, lw=1.2)
    ax.plot([8.9, 8.9], [4.2, 3.4], color=ORANGE, lw=1.2)
    ax.plot([8.9, 8.9], [2.7, 2.2], color=ORANGE, lw=1.2)
    ax.plot([8.65, 9.15], [2.2, 2.2], color="#333333", lw=1.1)
    ax.add_patch(FancyArrowPatch((4.2, 5.15), (8.2, 5.15), arrowstyle="-|>",
                                 mutation_scale=8, color=ORANGE, lw=1.0, ls="--"))
    ax.text(8.9, 6.05, "反馈/缓冲", ha="center", fontsize=7, color=ORANGE)
    ax.text(5.0, 0.35, "8T + M9/M10（反馈增强或读写缓冲）", ha="center", fontsize=7.5, color="#555555")
    ax.set_title("(c) 10T：再加反馈/缓冲", fontsize=9.5)
    return save(fig, "4.37", "sram-cell-compare", output_dir)


def _array_org(output_dir: Path | None) -> Path:
    """3.1 阵列组织：行译码点名、位线传话、列选择送 SA 与写驱动。"""
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, (ax,) = panel_grid(1, width=9.6, height=5.7)
    ax.set_xlim(-1.6, 11.6)
    ax.set_ylim(0, 7.1)
    ax.axis("off")

    def arrow(p0, p1, color="#444444", lw=1.1, ls="-"):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9,
                                     color=color, lw=lw, linestyle=ls))

    _box(ax, 0.4, 2.0, 1.8, 3.1, "行译码\n+\n字线驱动", face="#EAF2F8", edge=PRIMARY, fontsize=9)
    arrow((-0.9, 3.55), (0.4, 3.55))
    ax.text(-1.55, 3.75, "行地址 $A_{row}$", fontsize=8, color="#333333", ha="left")

    # 阵列：4 行 4 列单元
    xs = [3.6, 4.75, 5.9, 7.05]
    ys = [1.65, 2.7, 3.75, 4.8]
    for r, y in enumerate(ys):
        ax.plot([2.2, 8.2], [y + 0.3, y + 0.3], color=SECONDARY, lw=1.3)
        ax.text(2.25, y + 0.42, "WL%d" % r, fontsize=7.5, color=SECONDARY)
        arrow((2.2, y + 0.3), (2.5, y + 0.3), color=SECONDARY, lw=1.0)
        for x in xs:
            ax.add_patch(Rectangle((x, y), 0.85, 0.62, facecolor="#F4F8FB",
                                   edgecolor=PRIMARY, lw=0.9))
    for x in (4.48, 5.63, 6.78, 7.93):
        ax.plot([x, x], [0.95, 6.05], color=PRIMARY, lw=1.1)
    ax.text(8.2, 5.65, "BL/BLB", fontsize=7.5, color=PRIMARY, ha="left")
    ax.text(5.6, 1.3, "存储单元阵列 $2^m$ 行 $\\times$ $2^n$ 列", ha="center", va="center",
            fontsize=8.5, color="#333333",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))

    _box(ax, 3.3, 5.85, 4.8, 0.62, "预充电电路（BL/BLB $\\to$ VDD）",
         face="#FFF4E0", edge=ORANGE, fontsize=8.5)
    for x in (4.48, 5.63, 6.78, 7.93):
        arrow((x, 5.85), (x, 6.08), color=ORANGE, lw=1.0)

    _box(ax, 0.4, 0.35, 1.8, 0.62, "列地址 $A_{col}$", face="#F4F4F4", edge=GREY, fontsize=8)
    arrow((2.2, 0.66), (3.1, 0.66))
    _box(ax, 3.1, 0.35, 5.1, 0.62, "列选择 / 多路开关（CSL 选通一列）",
         face="#EAF2F8", edge=PRIMARY, fontsize=8.5)
    for x in (4.48, 5.63, 6.78, 7.93):
        arrow((x, 1.0), (x, 0.97), color=PRIMARY, lw=1.0)

    _box(ax, 8.9, 2.5, 2.1, 0.85, "灵敏放大器 SA", face="#E8F5EE", edge=GREEN, fontsize=8.5)
    _box(ax, 8.9, 1.15, 2.1, 0.85, "写驱动器", face="#E8F5EE", edge=GREEN, fontsize=8.5)
    # 列选择输出经右侧走线送到 SA 与写驱动器，避免穿过方框
    ax.plot([8.2, 8.55], [0.85, 0.85], color=PRIMARY, lw=1.1)
    ax.plot([8.55, 8.55], [0.85, 2.92], color=PRIMARY, lw=1.1)
    arrow((8.55, 2.92), (8.9, 2.92), color=PRIMARY)
    ax.plot([8.55, 8.55], [1.57, 1.57], color=PRIMARY, lw=1.1)
    arrow((8.55, 1.57), (8.9, 1.57), color=PRIMARY)
    arrow((11.0, 3.35), (11.35, 3.35))
    ax.text(11.4, 3.35, "Dout", fontsize=8.5, va="center")
    arrow((11.35, 1.57), (11.0, 1.57))
    ax.text(11.4, 1.57, "Din", fontsize=8.5, va="center")

    ax.text(0.4, 6.78, "SRAM 阵列组织：行译码点名、位线传差分、列选通接 SA / 写驱动",
            fontsize=10, ha="left", va="center")
    return save(fig, "4.37", "sram-array-org", output_dir)


def _decoder(output_dir: Path | None) -> Path:
    """3.4 行列译码：2-4 全译码 one-hot 与 6-64 预译码结构。"""
    from matplotlib.patches import FancyArrowPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)

    def arrow(ax, p0, p1, color="#444444", lw=1.1):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9,
                                     color=color, lw=lw))

    # (a) 2-4 全译码
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    _box(ax1, 0.2, 2.9, 1.1, 0.7, "$A_1$=1", fontsize=8.5)
    _box(ax1, 0.2, 1.9, 1.1, 0.7, "$A_0$=0", fontsize=8.5)
    arrow(ax1, (1.3, 3.25), (2.0, 3.25))
    arrow(ax1, (1.3, 2.25), (2.0, 2.25))
    _box(ax1, 2.0, 1.45, 2.1, 2.8, "2-4\n行译码器", face="#EAF2F8", edge=PRIMARY, fontsize=9)
    levels = [("WL0", 0, "#999999"), ("WL1", 0, "#999999"),
              ("WL2", 1, SECONDARY), ("WL3", 0, "#999999")]
    for i, (name, hi, color) in enumerate(levels):
        y = 4.15 - i * 0.85
        arrow(ax1, (4.1, y), (4.9, y), color=color, lw=1.3 if hi else 0.9)
        ax1.plot([4.9, 5.7], [y + (0.28 if hi else 0.0)] * 2, color=color,
                 lw=2.4 if hi else 1.2)
        ax1.text(5.85, y + (0.28 if hi else 0.0), name, va="center", fontsize=8.5, color=color)
        ax1.text(7.4, y + (0.28 if hi else 0.0),
                 "VDD（选中）" if hi else "0", va="center", fontsize=8, color=color)
    ax1.set_title("(a) 行地址 10 $\\to$ 只有 WL2 为高（$2^n$ 选 1）", fontsize=9.5)

    # (b) 预译码
    ax2.set_xlim(0, 10.8)
    ax2.set_ylim(0, 5.4)
    ax2.axis("off")
    _box(ax2, 0.2, 0.6, 2.5, 0.6, "地址位 $A_{row}[5:0]$", face="#F4F4F4", edge=GREY, fontsize=8)
    for i, hi in enumerate(("5:4", "3:2", "1:0")):
        y = 3.9 - i * 1.15
        _box(ax2, 3.0, y, 2.6, 0.75, "2-4 预译码\n$A_{row}[%s]$" % hi,
             face="#EAF2F8", edge=PRIMARY, fontsize=7.5)
        arrow(ax2, (2.7, 0.9), (3.0, y + 0.375))
        for k in range(4):
            ax2.plot([5.6, 6.2], [y + 0.1 + k * 0.18] * 2, color=PRIMARY, lw=0.9)
    _box(ax2, 6.2, 1.2, 1.9, 2.9, "AND\n阵列\n$4\\times4\\times4$\n= 64", face="#E8F5EE", edge=GREEN, fontsize=8)
    arrow(ax2, (8.1, 2.65), (8.6, 2.65), color=GREEN)
    ax2.text(8.65, 2.65, "WL0..WL63\n每次只 1 条为高", fontsize=7.5, va="center")
    ax2.text(6.0, 0.95, "每组 4 条预译码线送入 AND 阵列", ha="center", fontsize=7, color="#555555")
    ax2.set_title("(b) 预译码：把 6 输入拆成 3 组 2 输入", fontsize=9.5)
    return save(fig, "4.37", "sram-decoder", output_dir)


def _latch_delay(output_dir: Path | None) -> Path:
    """算一遍：t_latch=(C_L/g_m)ln(V_DD/ΔV_BL)，标 150 mV→95 ps 与 50 mV→150 ps。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    dv = np.linspace(30, 300, 500) * 1e-3
    tau = 50.0  # ps, C_L/g_m = 50 fF / 1 mS
    t = tau * np.log(1.0 / dv)
    ax.plot(dv * 1e3, t, color=PRIMARY, lw=2.0,
            label="$t_{latch}=\\frac{C_L}{g_m}\\ln\\frac{V_{DD}}{\\Delta V_{BL}}$")
    for dv_mv, tt, txt, xytext in (
        (150, 94.9, "150 mV $\\to$ 95 ps", (178, 60)),
        (50, 149.8, "50 mV $\\to$ 150 ps", (72, 168)),
    ):
        ax.plot([dv_mv], [tt], "o", color=SECONDARY, ms=6)
        ax.plot([dv_mv, dv_mv], [0, tt], ls=":", color=GREY, lw=1.0)
        ax.plot([0, dv_mv], [tt, tt], ls=":", color=GREY, lw=1.0)
        ax.annotate(txt, xy=(dv_mv, tt), xytext=xytext, fontsize=8.5, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 190)
    ax.set_xlabel("位线差分 $\\Delta V_{BL}$ (mV)")
    ax.set_ylabel("锁存时间 $t_{latch}$ (ps)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("锁存延迟随差分对数增长：$C_L$=50 fF，$g_m$=1 mS，$V_{DD}$=1 V", fontsize=10)
    return save(fig, "4.37", "sram-latch-delay", output_dir)


def _vdd_tradeoff(output_dir: Path | None) -> Path:
    """1.3 设计挑战：降电压时动态功耗按平方降、延迟上升，漏电线性降。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    v = np.linspace(0.55, 1.1, 300)
    vth = 0.30
    p_dyn = v ** 2
    p_leak = v
    delay = ((1.0 - vth) / (v - vth)) ** 1.3

    l1, = ax.plot(v, p_dyn, color=PRIMARY, lw=1.9, label="$P_{dyn}/P_{dyn}(1V)\\propto V_{DD}^2$")
    l2, = ax.plot(v, p_leak, color=SECONDARY, lw=1.9, label="$P_{leak}/P_{leak}(1V)\\propto V_{DD}$")
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(1.01, 1.5, "1 V 参考点", fontsize=8, color="#555555")
    ax.set_xlim(0.55, 1.1)
    ax.set_ylim(0, 1.65)
    ax.set_xlabel("电源电压 $V_{DD}$ (V)")
    ax.set_ylabel("归一化功耗（1 V 处为 1）")
    ax.grid(True, ls="--")

    ax2 = ax.twinx()
    l3, = ax2.plot(v, delay, color=GREEN, lw=1.9, ls="--",
                   label="归一化延迟（$V_{th}$=0.3 V）")
    ax2.set_ylabel("归一化延迟")
    ax2.set_ylim(0, 4.6)

    lines = [l1, l2, l3]
    ax.legend(lines, [l.get_label() for l in lines], loc="upper left",
              frameon=False, fontsize=8)
    ax.set_title("四维权衡：降压省动态功耗，但延迟上升、噪声容限变小", fontsize=10)
    return save(fig, "4.37", "sram-vdd-tradeoff", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1, ax = plt.subplots(figsize=(8.6, 6.2))
    _array(ax)
    fig1.tight_layout()

    fig2, axs = plt.subplots(
        5, 1, figsize=(8.2, 6.4), sharex=True,
        gridspec_kw={"hspace": 0.12},
    )
    _timing(axs)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.37", "sram-array-sa", output_dir),
        save_svg(fig2, "4.37", "sram-timing", output_dir),
        _vdd_tradeoff(output_dir),
        _read_cell(output_dir),
        _write_cell(output_dir),
        _snm_butterfly(output_dir),
        _snm_ncurve(output_dir),
        _cell_compare(output_dir),
        _array_org(output_dir),
        _decoder(output_dir),
        _latch_delay(output_dir),
    ]
