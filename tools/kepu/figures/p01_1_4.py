"""1.4 电荷与电流：电流的微观模型与两种速度。"""

from pathlib import Path

import numpy as np

from common import OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.4"]


def _micro_current(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_c, ax_v) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    # 左：导体内部的电子漂移
    ax_c.add_patch(
        plt.Rectangle(
            (0, 0), 1, 0.44, facecolor=OKABE_ITO["sky_blue"], alpha=0.12,
            edgecolor=OKABE_ITO["grey"], lw=1.2,
        )
    )
    for x in np.linspace(0.06, 0.94, 9):
        for y in (0.06, 0.19, 0.32, 0.40):
            ax_c.text(x, y, "+", ha="center", va="center", fontsize=8,
                      color=OKABE_ITO["grey"])
    for x in np.linspace(0.12, 0.88, 5):
        for y in (0.12, 0.26):
            ax_c.plot(x, y, "o", markersize=6, color=PRIMARY)
            ax_c.annotate(
                "",
                xy=(x - 0.06, y),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0),
            )
    ax_c.annotate(
        "",
        xy=(0.9, 0.52),
        xytext=(0.1, 0.52),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8),
    )
    ax_c.text(0.5, 0.56, "常规电流 I", ha="center", fontsize=11, color=SECONDARY)
    ax_c.text(0.5, -0.075, "蓝色电子向左漂移，方向与 I 相反", ha="center", fontsize=9)
    ax_c.text(0.5, -0.135, "I = n e S v（数密度 × 电荷 × 面积 × 漂移速度）",
              ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax_c.set_xlim(-0.03, 1.03)
    ax_c.set_ylim(-0.17, 0.62)
    ax_c.axis("off")
    ax_c.set_title("金属导体内的电流：电子缓慢定向漂移")

    # 右：三种速度的数量级
    names = ["电子漂移", "电子热运动", "电场传播"]
    speeds = [1e-4, 1e5, 3e8]
    colors = [PRIMARY, OKABE_ITO["orange"], SECONDARY]
    y = np.arange(len(names))
    ax_v.barh(y, speeds, color=colors, height=0.5)
    ax_v.set_yticks(y)
    ax_v.set_yticklabels(names)
    ax_v.invert_yaxis()
    ax_v.set_xscale("log")
    ax_v.set_xlim(1e-7, 1e13)
    ax_v.set_xticks([1e-6, 1e-2, 1e2, 1e6, 1e10])
    ax_v.set_xticklabels(["1e-6", "1e-2", "1e2", "1e6", "1e10"])
    for yi, sp in zip(y, speeds):
        ax_v.text(sp * 2.5, yi, f"{sp:.0e} m/s", va="center", fontsize=9)
    ax_v.set_xlabel("速度 (m/s，对数轴)")
    ax_v.set_title("电场近光速，电子漂移极慢")
    ax_v.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("电流是“全场同时动”，不是电子从电源跑到灯")
    fig.tight_layout()
    return save_svg(fig, "1.4", "charge-current-micro", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.4）：清单 6 张 + 补足覆盖率的 4 张
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, YELLOW, circuit, panel_grid, save


def _micro_express(output_dir: Path | None) -> Path:
    """电流的微观表达式：长度 vt 的一段电子在 t 内全部穿过截面 S。

    取值依据：正文推导 Q = n e S v t；图中 vt 为示意长度，蓝色点的疏密示意 n。
    """
    from matplotlib.patches import Ellipse, Rectangle

    fig, (ax, ax_k) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.75, 1.0])

    # 圆柱导体：侧面矩形 + 两端椭圆
    ax.add_patch(Rectangle((0, -0.55), 4.0, 1.1, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.2))
    ax.add_patch(Ellipse((0, 0), 0.24, 1.1, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.2))
    ax.add_patch(Ellipse((4.0, 0), 0.24, 1.1, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.2))

    # 时间 t 内会穿过截面的那一段：长度 vt
    x_s, x_e = 2.2, 3.2
    ax.add_patch(Rectangle((x_s, -0.55), x_e - x_s, 1.1, facecolor=ORANGE, alpha=0.28, edgecolor="none"))
    ax.add_patch(Ellipse((x_e, 0), 0.24, 1.1, facecolor="none", edgecolor=ORANGE, lw=2.0))

    # 晶格（灰色 +）与自由电子（蓝色点 + 小箭头）
    for x in np.linspace(0.25, 3.85, 13):
        if x_s < x < x_e:
            continue
        for y in (-0.32, 0.0, 0.32):
            ax.text(x, y, "+", ha="center", va="center", fontsize=7, color=GREY)
    for x in (2.4, 2.7, 3.0):
        for y in (-0.32, 0.0, 0.32):
            ax.plot([x], [y], "o", ms=5, color=PRIMARY)
            ax.annotate("", xy=(x + 0.2, y), xytext=(x + 0.03, y),
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))

    # 标注
    ax.annotate("", xy=(3.05, 0.72), xytext=(2.25, 0.72),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax.text(2.65, 0.84, "漂移速度 $v$", ha="center", fontsize=9, color=PRIMARY)
    ax.text(x_e + 0.12, 0.72, "截面 $S$", ha="left", fontsize=9, color=ORANGE)
    ax.annotate("", xy=(x_e, -0.85), xytext=(x_s, -0.85),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text((x_s + x_e) / 2, -1.1, "长度 $vt$", ha="center", fontsize=9, color=ORANGE)
    ax.text(2.0, 1.45, "整根导体里，每立方米有 $n$ 个自由电子", ha="center", fontsize=9.5)
    ax.text(2.0, -1.5, "$t$ 内橙色段里的电子全部穿过 $S$：电子数 $n \\cdot S \\cdot vt$，电荷量 $Q = neSvt$",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(-0.3, 4.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("一段导体：$t$ 内要穿过截面 $S$ 的电子", fontsize=10)

    # 右：公式里每个符号对应图上哪一段
    ax_k.axis("off")
    ax_k.set_xlim(0, 1)
    ax_k.set_ylim(0, 1)
    ax_k.set_title("公式里每个量在图上是哪一段", fontsize=10)
    rows = [
        ("$n$", "数密度：每立方米有多少个自由电子（点的疏密）", PRIMARY),
        ("$e$", "每个电子带的电荷量，约 $1.6\\times10^{-19}$ C", PRIMARY),
        ("$S$", "横截面积：橙色椭圆有多大（管子多粗）", ORANGE),
        ("$v$", "漂移速度：电子每秒往前走多远（小箭头）", PRIMARY),
        ("$t$", "时间；$vt$ 是这段时间里电子走出的长度（橙色段）", ORANGE),
    ]
    for i, (sym, desc, c) in enumerate(rows):
        y = 0.86 - i * 0.15
        ax_k.text(0.0, y, sym, fontsize=10.5, color=c, va="center")
        ax_k.text(0.1, y, desc, fontsize=8.5, color="#333333", va="center")
    ax_k.text(0.0, 0.02, "四个量相乘，就是每秒通过截面的电荷量：$I = neSv$",
              fontsize=8.5, color=SECONDARY, va="bottom")
    return save(fig, "1.4", "micro-express", output_dir)


def _switch_timeline(output_dir: Path | None) -> Path:
    """合上开关灯立刻亮：电场 7 ns 走完 2 m，单个电子走完 2 m 要 5.6 小时。

    取值依据：正文「走一遍」：2 m 导线、电场 3e8 m/s（2/3e8 = 6.7e-9 s，约 7 ns）、
    电子漂移 1e-4 m/s（2/1e-4 = 2e4 s，约 5.6 h）；两帧取中间时刻 3.5 ns。
    """
    from matplotlib.patches import Rectangle

    fig, (ax_f, ax_t) = panel_grid(2, ncols=1, width=10.4, height=2.45)
    ax_f.set_xlim(-0.15, 3 * 6.6)
    ax_f.set_ylim(-0.4, 1.62)
    ax_f.axis("off")

    def frame(off, title, front, lit):
        ax_f.add_patch(Rectangle((off + 0.4, 0.38), 5.2, 0.26, facecolor=SKY, alpha=0.2, edgecolor=GREY, lw=1.0))
        ax_f.plot([off + 0.2], [0.51], "s", ms=15, markerfacecolor="#FFF4E0", markeredgecolor=ORANGE, mew=1.2)
        ax_f.text(off + 0.2, 0.22, "电源\n开关", ha="center", va="top", fontsize=7.5, color="#555555")
        ax_f.plot([off + 5.92], [0.51], "o", ms=16, markerfacecolor=YELLOW if lit else "#F4F4F4",
                  markeredgecolor=GREY, mew=1.2)
        ax_f.text(off + 5.92, 0.22, "灯", ha="center", va="top", fontsize=8.5)
        local_front = 0.4 + front * 5.2
        for x in np.linspace(0.62, 5.45, 11):
            on = x <= local_front + 1e-9
            ax_f.plot([off + x], [0.51], "o", ms=5, color=PRIMARY if on else GREY)
            if on:
                ax_f.annotate("", xy=(off + x + 0.2, 0.51), xytext=(off + x + 0.04, 0.51),
                              arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
        ax_f.plot([off + local_front, off + local_front], [0.32, 0.72], color=ORANGE, ls="--", lw=1.3)
        if front < 1:
            ax_f.annotate("", xy=(off + local_front + 0.15, 0.88), xytext=(off + local_front - 0.25, 0.88),
                          arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
            ax_f.text(off + local_front + 0.02, 0.96, "电场波前", ha="center", fontsize=8, color=ORANGE)
        else:
            ax_f.text(off + 5.55, 0.96, "波前到灯", ha="right", fontsize=8, color=ORANGE)
        if lit:
            ax_f.text(off + 5.92, 0.84, "亮", ha="center", fontsize=10, color=SECONDARY)
        ax_f.text(off + 3.1, 1.1, title, ha="center", va="bottom", fontsize=9.5)

    frame(0.0, "t = 0：合闸瞬间\n电场刚要出发", 0.0, False)
    frame(6.6, "t = 3.5 ns：波前走过一半（1 m）\n已扫过的电子立刻开始漂移", 0.5, False)
    frame(13.2, "t = 7 ns：波前到达灯\n全线电子同时起步，灯立刻亮", 1.0, True)

    # 下：同一根对数时间轴对比 7 ns 与 5.6 h
    ax_t.set_xscale("log")
    ax_t.set_xlim(2e-11, 1e8)
    ax_t.set_ylim(-0.95, 1.15)
    ax_t.set_yticks([])
    ax_t.axhline(0, color=GREY, lw=1.2)
    ax_t.plot([1.2e-10, 7e-9, 2e4], [0, 0, 0], "o", ms=7, color=ORANGE)
    for x in (7e-9, 2e4):
        ax_t.axvline(x, color=GREY, ls=":", lw=1.0)
    ax_t.text(2.4e-10, -0.16, "0：合闸", fontsize=9, color=ORANGE, va="top")
    ax_t.text(1.3e-8, 0.16, "7 ns：电场走完 2 m", fontsize=9, color=ORANGE, va="bottom")
    ax_t.text(3.2e4, -0.16, "5.6 h：单个电子走完 2 m", fontsize=9, color=PRIMARY, va="top")
    ax_t.annotate("", xy=(2e4, 0.66), xytext=(7e-9, 0.66),
                  arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax_t.text(1.2e-2, 0.78, "两者相差约 $3\\times10^{12}$ 倍", fontsize=9, color=GREEN, ha="center", va="bottom")
    ax_t.set_xticks([1e-9, 1e-6, 1e-3, 1.0, 1e3, 1e6],
                    ["1 ns", "$1\\,\\mu$s", "1 ms", "1 s", "$10^3$ s", "$10^6$ s"])
    ax_t.set_xlabel("时间（对数刻度）")
    ax_t.grid(True, which="major", ls="--", alpha=0.6)
    return save(fig, "1.4", "switch-timeline", output_dir)


def _current_direction(output_dir: Path | None) -> Path:
    """电流方向：约定按正电荷向右，实际电子向左漂移，两者相反。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=9.0, height=3.8)
    ax.set_xlim(-2.9, 10.5)
    ax.set_ylim(0.0, 4.5)
    ax.axis("off")

    def wire(y):
        ax.add_patch(Rectangle((0.3, y - 0.38), 9.4, 0.76, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.2))

    # 上排：约定的正电荷方向
    y1 = 3.15
    wire(y1)
    for x in np.linspace(1.2, 8.8, 6):
        ax.text(x, y1, "+", ha="center", va="center", fontsize=13, color=SECONDARY)
        ax.annotate("", xy=(x + 0.48, y1), xytext=(x + 0.1, y1),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax.text(-2.8, y1, "按约定\n正电荷", ha="left", va="center", fontsize=9, color=SECONDARY)
    ax.annotate("", xy=(9.5, y1 + 0.72), xytext=(0.6, y1 + 0.72),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(5.0, y1 + 0.86, "电流方向 $I$：规定为正电荷定向移动的方向", ha="center", fontsize=10, color=SECONDARY)

    # 下排：实际的自由电子方向
    y2 = 1.25
    wire(y2)
    for x in np.linspace(1.2, 8.8, 6):
        ax.plot([x], [y2], "o", ms=8, color=PRIMARY)
        ax.annotate("", xy=(x - 0.48, y2), xytext=(x - 0.1, y2),
                    arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(-2.8, y2, "实际情况\n自由电子", ha="left", va="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(9.5, y2 + 0.72), xytext=(0.6, y2 + 0.72),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(5.0, y2 + 0.86, "同一根导线的电流方向 $I$ 仍标成向右", ha="center", fontsize=10, color=SECONDARY)

    ax.text(5.0, 0.3, "电子带负电：它向左漂移，等效于正电荷向右移动，所以电流一律按正电荷约定",
            ha="center", fontsize=9.5, color="#333333")
    return save(fig, "1.4", "current-direction", output_dir)


def _current_definition(output_dir: Path | None) -> Path:
    """电流的定义 I = Q/t：每秒通过截面的电荷量；Q-t 直线的斜率就是电流。

    取值依据：示意算例 2 C / 1 s = 2 A；右图三条直线斜率分别为 0.5 A、1 A、2 A。
    """
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    ax1.add_patch(Rectangle((0.2, 0.55), 5.6, 0.8, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.2))
    ax1.plot([3.1, 3.1], [0.38, 1.55], color=ORANGE, ls="--", lw=1.6)
    ax1.text(3.1, 1.64, "横截面", ha="center", fontsize=9, color=ORANGE)
    ax1.add_patch(Rectangle((1.35, 0.66), 1.6, 0.58, facecolor=PRIMARY, alpha=0.22, edgecolor=PRIMARY, lw=1.2))
    ax1.text(2.15, 0.95, "2 C", ha="center", va="center", fontsize=11, color=PRIMARY)
    ax1.annotate("", xy=(3.0, 0.95), xytext=(2.5, 0.95),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax1.text(2.15, 0.3, "1 s 内通过截面的电荷", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(3.1, 0.02, "$I = Q/t = 2\\ \\mathrm{C} / 1\\ \\mathrm{s} = 2$ A", ha="center", fontsize=10)
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.08, 1.85)
    ax1.axis("off")
    ax1.set_title("电流：每秒通过截面的电荷量", fontsize=10)

    t = np.linspace(0, 4, 200)
    for cur, c in ((0.5, GREY), (1.0, SKY), (2.0, PRIMARY)):
        ax2.plot(t, cur * t, color=c, lw=1.8, label="$I$ = %g A" % cur)
    ax2.annotate("斜率就是 $I$", xy=(2.6, 5.2), xytext=(1.1, 6.6), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 8.5)
    ax2.set_xlabel("时间 t (s)")
    ax2.set_ylabel("通过截面的电荷量 Q (C)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=9)
    ax2.set_title("直线越陡，电流越大", fontsize=10)
    return save(fig, "1.4", "current-definition", output_dir)


def _ammeter_rules(output_dir: Path | None) -> Path:
    """电流表接法：正确串联 vs 错误地直接并在电源两端（近似短路）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)

    def correct(d):
        d += elm.Battery().up().label("$U$")
        d += elm.Line().right().length(0.5)
        d += elm.Switch().right().label("S", loc="top")
        d += elm.Line().right().length(0.4)
        d += elm.MeterA().right().label("电流表", loc="top")
        d += elm.Line().right().length(0.4)
        d += elm.Lamp().right().label("灯", loc="top")
        d += elm.Line().down().length(1.6)
        d += elm.Line().left().tox(d.elements[0].absanchors["start"][0])
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax1, correct)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("正确：电流表串联在回路里", fontsize=10)
    ax1.text(0.5, -0.06, "电流全部经过电流表，正进负出、不超过量程",
             transform=ax1.transAxes, ha="center", va="top", fontsize=8.5, color="#333333")

    def wrong(d):
        d += elm.Battery().up().label("$U$")
        d += elm.Line().right().length(1.6)
        d += elm.MeterA().down().label("电流表", loc="bottom")
        d += elm.Line().left().length(1.6)
        d += elm.Line().up().to(d.elements[0].absanchors["start"])

    circuit(ax2, wrong)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_title("错误：电流表直接并在电源两端", fontsize=10, color=SECONDARY)
    ax2.text(0.5, -0.06, "电流表内阻极小相当于导线：直接接电源两端就是短路，会烧坏电表或电源",
             transform=ax2.transAxes, ha="center", va="top", fontsize=8.5, color=SECONDARY)
    return save(fig, "1.4", "ammeter-rule", output_dir)


def _ammeter_reading(output_dir: Path | None) -> Path:
    """双量程电流表表盘：同一指针位置，0~0.6 A 量程读 0.24 A，0~3 A 量程读 1.2 A。

    取值依据：正文「电流表的读数」：0~0.6 A 量程分度值 0.02 A（30 小格），
    0~3 A 量程分度值 0.1 A；指针停在第 12 格。
    """
    from matplotlib.patches import Arc, Circle

    fig, (ax,) = panel_grid(1, width=6.2, height=3.9)
    R = 1.0
    ax.add_patch(Arc((0, 0), 2 * R, 2 * R, theta1=0, theta2=180, color="#333333", lw=1.6))
    n_div = 30
    for k in range(n_div + 1):
        frac = k / n_div
        ang = np.pi * (1 - frac)
        major = k % 5 == 0
        r0 = R - (0.15 if major else 0.075)
        ax.plot([r0 * np.cos(ang), R * np.cos(ang)], [r0 * np.sin(ang), R * np.sin(ang)],
                color="#333333", lw=1.3 if major else 0.8)
        if major:
            ax.text(0.74 * np.cos(ang), 0.74 * np.sin(ang) - 0.01, "%g" % round(0.6 * frac, 2),
                    ha="center", va="center", fontsize=8.5, color=PRIMARY)
            ax.text(1.14 * np.cos(ang), 1.14 * np.sin(ang), "%g" % round(3.0 * frac, 1),
                    ha="center", va="center", fontsize=8.5, color=SECONDARY)
    ang_p = np.pi * (1 - 0.4)
    ax.annotate("", xy=(0.97 * np.cos(ang_p), 0.97 * np.sin(ang_p)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2, mutation_scale=14))
    ax.add_patch(Circle((0, 0), 0.06, color="#333333"))
    ax.text(0.0, -0.26, "蓝色内圈 0~0.6 A：每小格 0.02 A，指针第 12 格读 0.24 A",
            ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.0, -0.5, "红色外圈 0~3 A：每小格 0.1 A，同一位置读 1.2 A",
            ha="center", fontsize=9, color=SECONDARY)
    ax.text(-1.33, -0.12, "+", ha="center", fontsize=11, color="#555555")
    ax.text(1.33, -0.12, "-", ha="center", fontsize=11, color="#555555")
    ax.set_xlim(-1.62, 1.62)
    ax.set_ylim(-0.68, 1.48)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("双量程电流表：指针不动，换量程读数差 5 倍", fontsize=10)
    return save(fig, "1.4", "ammeter-reading", output_dir)


def _tc_curve(output_dir: Path | None) -> Path:
    """临界温度：温度降到 Tc 以下电阻突降为零，与普通金属对比。

    取值依据：正文「临界温度」；Tc 取 90 K 作示意（典型高温超导 YBCO 约 92 K）。
    """
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    Tc = 90.0
    T_hi = np.linspace(Tc, 120, 300)
    T_lo = np.linspace(0, Tc, 300)
    ax.axvspan(0, Tc, color=SKY, alpha=0.12, lw=0)
    ax.plot(T_hi, T_hi / 120, color=PRIMARY, lw=2.0, label="超导体")
    ax.plot(T_lo, np.zeros_like(T_lo), color=PRIMARY, lw=2.0)
    ax.plot([Tc, Tc], [0, Tc / 120], color=PRIMARY, lw=2.0)
    T_all = np.linspace(0, 120, 300)
    ax.plot(T_all, 0.12 + 0.88 * T_all / 120, color=GREY, ls="--", lw=1.6, label="普通金属（如铜）")
    ax.axvline(Tc, color=ORANGE, ls=":", lw=1.2)
    ax.text(Tc - 2, 0.95, "$T_c$：临界温度", fontsize=10, color=ORANGE, ha="right")
    ax.text(30, 0.32, "超导态：电阻为零\n（电流可以一直流下去）", ha="center", fontsize=9, color="#333333")
    ax.text(104, 0.3, "普通金属：越冷电阻越小\n但不会变成零", ha="center", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 120)
    ax.set_ylim(-0.03, 1.12)
    ax.set_xlabel("温度 T (K)")
    ax.set_ylabel("电阻（相对值）")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("降温到 $T_c$ 时电阻突降为零", fontsize=10)
    return save(fig, "1.4", "tc-curve", output_dir)


def _meissner(output_dir: Path | None) -> Path:
    """迈斯纳效应：超导体把磁感线排出体外；理想导体把磁通冻结在体内。"""
    from matplotlib.patches import Circle

    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=4.0)
    a = 1.0
    x0s = [-1.9, -1.3, -0.7, 0.7, 1.3, 1.9]
    xg = np.linspace(-2.4, 2.4, 600)
    X, Y = np.meshgrid(xg, xg)
    r2 = X ** 2 + Y ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        psi = -X * (1 - a ** 2 / r2)
    psi[r2 <= a ** 2] = np.nan

    ax1.contour(X, Y, psi, levels=sorted(-x0 for x0 in x0s), colors=[PRIMARY], linewidths=1.3, linestyles="solid")
    ax1.plot([0, 0], [a, 2.2], color=PRIMARY, lw=1.3)
    ax1.plot([0, 0], [-a, -2.2], color=PRIMARY, lw=1.3)
    for x0 in x0s:
        grid = np.linspace(0, 4.0, 4001)
        g = grid * (1 - a * a / (grid ** 2 + 2.0 ** 2)) - abs(x0)
        idx = np.where(np.sign(g[:-1]) * np.sign(g[1:]) < 0)[0][-1]
        xr = grid[idx] - g[idx] * (grid[idx + 1] - grid[idx]) / (g[idx + 1] - g[idx])
        ax1.annotate("", xy=(np.sign(x0) * xr, 2.15), xytext=(np.sign(x0) * xr, 1.85),
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.3))
    ax1.annotate("", xy=(0, 2.15), xytext=(0, 1.85),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.3))
    ax1.add_patch(Circle((0, 0), a, facecolor=GREEN, alpha=0.18, edgecolor="#333333", lw=1.4))
    ax1.text(0, 0, "$B = 0$", ha="center", va="center", fontsize=12, color="#333333")
    ax1.set_title("超导体：磁感线被排出体外", fontsize=10)
    ax1.text(0, -2.55, "迈斯纳效应：体内没有磁感线穿过", ha="center", fontsize=9, color="#333333")

    for x0 in x0s + [0.0]:
        ax2.plot([x0, x0], [-2.2, 2.2], color=PRIMARY, lw=1.3)
        ax2.annotate("", xy=(x0, 2.15), xytext=(x0, 1.85),
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.3))
        if abs(x0) < a:
            half = np.sqrt(a * a - x0 * x0)
            ax2.plot([x0, x0], [-half, half], color=ORANGE, lw=1.8)
    ax2.add_patch(Circle((0, 0), a, facecolor=ORANGE, alpha=0.14, edgecolor="#333333", lw=1.4))
    ax2.text(0, 0, "磁通\n冻结", ha="center", va="center", fontsize=10, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
    ax2.set_title("理想导体：磁通被冻结在体内", fontsize=10)
    ax2.text(0, -2.55, "只有零电阻：磁感线照旧穿过", ha="center", fontsize=9, color="#333333")

    for ax in (ax1, ax2):
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-2.8, 2.45)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "1.4", "meissner", output_dir)


def _tc_materials(output_dir: Path | None) -> Path:
    """常见超导材料的临界温度与液氦 4.2 K / 液氮 77 K 的对比。

    取值依据：正文表格——低温超导 NbTi、Nb3Sn 的 Tc 低于 30 K，高温超导 YBCO、BSCCO 的 Tc 高于 77 K；
    具体数值取常见典型值（NbTi 约 9 K，Nb3Sn 约 18 K，YBCO 约 92 K，BSCCO 约 110 K）。
    """
    fig, (ax,) = panel_grid(1, width=7.2, height=3.5)
    names = ["NbTi", "Nb$_3$Sn", "YBCO", "BSCCO"]
    tcs = [9, 18, 92, 110]
    colors = [SKY, SKY, ORANGE, ORANGE]
    y = np.arange(len(names))
    ax.axvspan(0, 30, color=SKY, alpha=0.12, lw=0)
    ax.axvspan(77, 120, color=ORANGE, alpha=0.12, lw=0)
    ax.barh(y, tcs, color=colors, height=0.5)
    ax.set_yticks(y, names)
    ax.axvline(4.2, color=GREY, ls="--", lw=1.2)
    ax.axvline(77, color=GREEN, ls="--", lw=1.2)
    ax.text(4.2 + 1.2, -0.78, "液氦 4.2 K", fontsize=8.5, color="#555555", va="center")
    ax.text(77 + 1.2, -0.78, "液氮 77 K", fontsize=8.5, color=GREEN, va="center")
    ax.text(15, 3.92, "低温超导区\n（只能液氦冷却）", ha="center", va="center", fontsize=9, color="#333333")
    ax.text(98, 3.92, "高温超导区\n（液氮即可冷却）", ha="center", va="center", fontsize=9, color="#333333")
    for yi, tc in zip(y, tcs):
        ax.text(tc + 1.5, yi, "%d K" % tc, va="center", fontsize=9)
    ax.set_xlim(0, 120)
    ax.set_ylim(4.45, -1.15)
    ax.set_xlabel("临界温度 $T_c$ (K)")
    ax.set_title("常见超导材料的临界温度：77 K 是液氮分界线", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "1.4", "tc-materials", output_dir)


def _conductor_insulator(output_dir: Path | None) -> Path:
    """导体与绝缘体：差别在于电子能不能在晶格间自由移动。"""
    from matplotlib.patches import Circle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 6.0)
        ax.set_ylim(-1.6, 4.9)
        ax.set_aspect("equal")
        ax.axis("off")

    xs = [0.7 + i * 1.15 for i in range(5)]
    ys = [0.5 + j * 1.15 for j in range(4)]

    # 左：金属——晶格 + 在间隙中可移动的电子
    for x in xs:
        for y in ys:
            ax1.text(x, y, "+", ha="center", va="center", fontsize=13, color=GREY)
    for i in range(4):
        for j in range(3):
            if (i + j) % 3 == 2:
                continue
            ex, ey = xs[i] + 0.575, ys[j] + 0.575
            ax1.plot([ex], [ey], "o", ms=6.5, color=PRIMARY)
            if (i, j) in ((0, 0), (2, 1), (3, 2)):
                ax1.annotate("", xy=(ex + 0.42, ey + 0.1), xytext=(ex + 0.08, ey),
                             arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax1.set_title("导体（金属）：大量自由电子", fontsize=10)
    ax1.text(3.0, -1.15, "电子能在晶格间自由移动，加电压就形成定向漂移", ha="center", fontsize=8.5, color="#333333")

    # 右：绝缘体——电子被束缚在原子附近
    for x in xs:
        for y in ys:
            ax2.add_patch(Circle((x, y), 0.3, facecolor=SKY, alpha=0.15, edgecolor=GREY, lw=1.0))
            ax2.text(x, y, "+", ha="center", va="center", fontsize=11, color=GREY)
            ax2.plot([x + 0.3], [y], "o", ms=4.5, color=PRIMARY)
    ax2.set_title("绝缘体（橡胶、塑料）：几乎没有自由电子", fontsize=10)
    ax2.text(3.0, -1.15, "电子被拴在原子附近，加电压也几乎跑不动", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "1.4", "conductor-insulator", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _micro_current(output_dir),
        _micro_express(output_dir),
        _switch_timeline(output_dir),
        _current_direction(output_dir),
        _current_definition(output_dir),
        _ammeter_rules(output_dir),
        _ammeter_reading(output_dir),
        _tc_curve(output_dir),
        _meissner(output_dir),
        _tc_materials(output_dir),
        _conductor_insulator(output_dir),
    ]
