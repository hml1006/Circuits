"""1.6 欧姆定律：线性伏安特性与电子漂移。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.6"]


def _vi_drift(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_vi, ax_d) = plt.subplots(1, 2, figsize=(8.8, 3.8))

    u = np.linspace(0.0, 10.0, 200)
    for resistance, color, label in (
        (1.0e3, PRIMARY, r"$R=1\,\mathrm{k\Omega}$"),
        (2.0e3, SECONDARY, r"$R=2\,\mathrm{k\Omega}$"),
    ):
        ax_vi.plot(u, u / resistance * 1.0e3, color=color, label=label)
    ax_vi.set_xlim(0, 10)
    ax_vi.set_ylim(0, 10)
    ax_vi.set_xlabel("电压 U (V)")
    ax_vi.set_ylabel("电流 I (mA)")
    ax_vi.set_title("线性电阻：I-U 是过原点直线")
    ax_vi.grid(True, linestyle="--")
    ax_vi.legend(loc="upper left")
    ax_vi.text(5.0, 1.1, "斜率 = 1/R", fontsize=10, color=OKABE_ITO["grey"])

    # 导体中的电子漂移示意
    ax_d.add_patch(
        plt.Rectangle(
            (0, 0), 1, 0.42, facecolor=OKABE_ITO["sky_blue"], alpha=0.15,
            edgecolor=OKABE_ITO["grey"],
        )
    )
    for x in np.linspace(0.08, 0.92, 8):
        for y in (0.08, 0.21, 0.34):
            ax_d.text(x, y, "+", ha="center", va="center", fontsize=9,
                      color=OKABE_ITO["grey"])
    for x in np.linspace(0.14, 0.86, 5):
        for y in (0.14, 0.28):
            ax_d.plot(x, y, "o", markersize=5, color=PRIMARY)
            ax_d.annotate(
                "",
                xy=(x - 0.055, y),
                xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
            )
    ax_d.annotate(
        "",
        xy=(0.88, 0.52),
        xytext=(0.12, 0.52),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6),
    )
    ax_d.text(0.5, 0.555, "电场 E", ha="center", fontsize=10, color=SECONDARY)
    ax_d.text(0.5, -0.075, "常规电流方向 →（电子漂移方向相反）",
              ha="center", fontsize=9)
    ax_d.text(0.5, -0.14, "电子漂移速度约 0.1 mm/s，远小于电场传播速度",
              ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax_d.set_xlim(-0.03, 1.03)
    ax_d.set_ylim(-0.17, 0.64)
    ax_d.axis("off")
    ax_d.set_title("电场驱动电子漂移（示意）")

    fig.suptitle("宏观欧姆定律与微观漂移图像")
    fig.tight_layout()
    return save_svg(fig, "1.6", "ohm-vi-drift", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.6）：公式配图
# ---------------------------------------------------------------------------

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, circuit, dot_graph, flow_nodes, panel_grid, save


def _ohm_triangle(output_dir: Path | None) -> Path:
    """水压类比与三量换算三角。
    左图取水位差对应水压差 U、细管对应管阻 R、流量对应电流 I；右图为 U-I-R 三角记忆图。"""
    import matplotlib.patches as mp

    fig, (ax_w, ax_t) = panel_grid(2, width=4.5, height=3.6, width_ratios=[1.3, 1.0])

    # 左图：两个水箱 + 细管
    ax_w.add_patch(mp.Rectangle((0.5, 0.8), 1.7, 3.0, fill=False, ec=PRIMARY, lw=1.4))
    ax_w.add_patch(mp.Rectangle((0.5, 0.8), 1.7, 2.6, fc=SKY, alpha=0.35, ec="none"))
    ax_w.add_patch(mp.Rectangle((6.9, 0.8), 1.7, 3.0, fill=False, ec=PRIMARY, lw=1.4))
    ax_w.add_patch(mp.Rectangle((6.9, 0.8), 1.7, 1.2, fc=SKY, alpha=0.35, ec="none"))
    ax_w.add_patch(mp.Rectangle((2.2, 1.05), 4.7, 0.5, fc="#EEEEEE", ec=GREY, lw=1.0))
    ax_w.add_patch(mp.Rectangle((4.0, 1.2), 1.2, 0.2, fc=ORANGE, alpha=0.75, ec="none"))
    ax_w.annotate("", xy=(3.9, 1.3), xytext=(2.45, 1.3), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax_w.annotate("", xy=(6.75, 1.3), xytext=(5.35, 1.3), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax_w.text(2.85, 1.62, "流量 $I$", fontsize=9, color=PRIMARY)
    ax_w.text(4.6, 1.74, "细管 = 管阻 $R$", ha="center", fontsize=9, color=ORANGE)
    ax_w.plot([0.5, 5.7], [3.4, 3.4], color=GREY, ls=":", lw=1.0)
    ax_w.plot([6.9, 5.7], [2.0, 2.0], color=GREY, ls=":", lw=1.0)
    ax_w.annotate("", xy=(5.75, 3.4), xytext=(5.75, 2.0), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax_w.text(5.62, 2.7, "水压差\n$U$", ha="right", va="center", fontsize=9, color=SECONDARY)
    ax_w.text(1.35, 2.0, "水位高", ha="center", fontsize=8.5, color=PRIMARY)
    ax_w.text(7.75, 2.55, "水位低", ha="center", fontsize=8.5, color=PRIMARY)
    ax_w.text(0.3, 0.22, "水压差大（$U$ 大）$\\to$ 流量大；管细（$R$ 大）$\\to$ 流量小", fontsize=8.5, color="#333333")
    ax_w.set_xlim(0.2, 8.9)
    ax_w.set_ylim(0, 4.15)
    ax_w.axis("off")
    ax_w.set_title("水压类比：水位差推水流，细管挡水流", fontsize=10)

    # 右图：三量换算三角
    ax_t.plot([5.0, 1.5, 8.5, 5.0], [8.6, 3.4, 3.4, 8.6], color="#333333", lw=1.4)
    ax_t.plot([3.2, 6.8], [6.0, 6.0], color="#333333", lw=1.2)
    ax_t.plot([5.0, 5.0], [3.4, 6.0], color="#333333", lw=1.2)
    ax_t.text(5.0, 7.25, "$I$", ha="center", va="center", fontsize=15, color=PRIMARY)
    ax_t.text(3.25, 4.55, "$U$", ha="center", va="center", fontsize=15, color=SECONDARY)
    ax_t.text(6.75, 4.55, "$R$", ha="center", va="center", fontsize=15, color=GREEN)
    ax_t.text(5.0, 2.35, "遮住 $I$：$U$ 在 $R$ 上方 $\\to I=U/R$", ha="center", fontsize=8.5)
    ax_t.text(5.0, 1.45, "$I$ 与 $R$ 并排 $\\to U=I\\times R$", ha="center", fontsize=8.5)
    ax_t.text(5.0, 0.55, "$U$ 在 $I$ 上方 $\\to R=U/I$", ha="center", fontsize=8.5)
    ax_t.set_xlim(0.6, 9.4)
    ax_t.set_ylim(0, 9.2)
    ax_t.axis("off")
    ax_t.set_title("三量换算三角：知道两个求第三个", fontsize=10)
    return save(fig, "1.6", "ohm-triangle", output_dir)


def _va_flow(output_dir: Path | None) -> Path:
    """伏安法测电阻的四步流程与“多测几组”回路。"""
    nodes = flow_nodes([
        ("s", "1. 按图连线：开关断开、滑片置于最大阻值", "start"),
        ("m", "2. 闭合开关，调节滑动变阻器改变电压电流", "box"),
        ("r", "3. 记录多组电压表、电流表示数", "box"),
        ("c", "4. 逐组算 R=U/I，取平均值减小误差", "end"),
    ])
    edges = [
        ("s", "m"),
        ("m", "r"),
        ("r", "c"),
        ("r", "m", "换一组滑片位置，再测", {"constraint": "false", "style": "dashed"}),
    ]
    return save_dot(dot_graph(nodes, edges, rankdir="LR"), "1.6", "va-flow", output_dir)


def _meter_conn(output_dir: Path | None) -> Path:
    """电流表外接与内接并排：外接电压表分流使 R 测偏小，内接电流表分压使 R 测偏大。"""
    import schemdraw.elements as elm

    fig, (ax_o, ax_i) = panel_grid(2, width=4.7, height=3.5)

    def outer(d):
        d += elm.SourceV().at((0, 0)).up().length(2.4).label("$U$", loc="left")
        d += elm.Line().at((0, 2.4)).to((0.7, 2.4))
        d += elm.MeterA().at((0.7, 2.4)).right().length(1.2)
        d += elm.Line().at((1.9, 2.4)).to((2.6, 2.4))
        d += elm.Dot().at((2.6, 2.4))
        d += elm.Resistor().at((2.6, 2.4)).to((4.6, 2.4)).label("$R_x$", loc="top")
        d += elm.Dot().at((4.6, 2.4))
        d += elm.Line().at((4.6, 2.4)).to((5.6, 2.4))
        d += elm.Line().at((5.6, 2.4)).to((5.6, 0))
        d += elm.Line().at((5.6, 0)).to((0, 0))
        d += elm.Line().at((2.6, 2.4)).to((2.6, 1.2))
        d += elm.MeterV().at((2.6, 1.2)).right().length(1.2)
        d += elm.Line().at((3.8, 1.2)).to((4.6, 1.2))
        d += elm.Line().at((4.6, 1.2)).to((4.6, 2.4))

    def inner(d):
        d += elm.SourceV().at((0, 0)).up().length(2.4).label("$U$", loc="left")
        d += elm.Line().at((0, 2.4)).to((0.6, 2.4))
        d += elm.Dot().at((0.6, 2.4))
        d += elm.MeterA().at((0.6, 2.4)).right().length(1.2)
        d += elm.Line().at((1.8, 2.4)).to((2.2, 2.4))
        d += elm.Resistor().at((2.2, 2.4)).to((4.2, 2.4)).label("$R_x$", loc="top")
        d += elm.Dot().at((4.2, 2.4))
        d += elm.Line().at((4.2, 2.4)).to((5.6, 2.4))
        d += elm.Line().at((5.6, 2.4)).to((5.6, 0))
        d += elm.Line().at((5.6, 0)).to((0, 0))
        d += elm.Line().at((0.6, 2.4)).to((0.6, 1.2))
        d += elm.MeterV().at((0.6, 1.2)).right().length(1.2)
        d += elm.Line().at((1.8, 1.2)).to((4.2, 1.2))
        d += elm.Line().at((4.2, 1.2)).to((4.2, 2.4))

    circuit(ax_o, outer)
    ax_o.annotate("电压表分流 $I_V$", xy=(2.42, 1.85), xytext=(1.3, 0.42), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_o.text(0.0, 3.3, "电流表读到 $I_x+I_V$", fontsize=8.5, color=PRIMARY)
    ax_o.text(3.6, 1.92, "$I_x$", fontsize=9.5, color=PRIMARY, ha="center", va="center")
    ax_o.text(0.0, -0.62, "外接：测量值 $R=U/(I_x+I_V)$ 小于真实值（偏小）", fontsize=8.5, color=SECONDARY)
    ax_o.text(0.0, -1.05, "适用：待测电阻较小", fontsize=8.5, color="#555555")
    ax_o.set_xlim(-0.5, 6.1)
    ax_o.set_ylim(-1.35, 4.1)
    ax_o.set_title("电流表外接（适合小电阻）", fontsize=10)

    circuit(ax_i, inner)
    ax_i.annotate("电流表分压 $U_A$", xy=(1.42, 1.78), xytext=(2.05, 0.35), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_i.text(0.0, 3.3, "电压表读到 $U_x+U_A$", fontsize=8.5, color=PRIMARY)
    ax_i.text(3.2, 1.92, "$I_x$", fontsize=9.5, color=PRIMARY, ha="center", va="center")
    ax_i.text(0.0, -0.62, "内接：测量值 $R=(U_x+U_A)/I_x$ 大于真实值（偏大）", fontsize=8.5, color=SECONDARY)
    ax_i.text(0.0, -1.05, "适用：待测电阻较大", fontsize=8.5, color="#555555")
    ax_i.set_xlim(-0.5, 6.1)
    ax_i.set_ylim(-1.35, 4.1)
    ax_i.set_title("电流表内接（适合大电阻）", fontsize=10)

    fig.suptitle("两种接法：电压表分流让结果偏小，电流表分压让结果偏大", fontsize=10)
    return save(fig, "1.6", "meter-conn", output_dir)


def _series_iu(output_dir: Path | None) -> Path:
    """串联电阻的 I-U 直线族：R1=1 kΩ、R2=2 kΩ、串联 3 kΩ；12 V 时电流分别为 12、6、4 mA。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    u = np.linspace(0, 12, 200)
    for r_ohm, color, label in (
        (1.0e3, PRIMARY, "$R_1=1$ k$\\Omega$"),
        (2.0e3, SECONDARY, "$R_2=2$ k$\\Omega$"),
        (3.0e3, GREEN, "串联 $R_1+R_2=3$ k$\\Omega$"),
    ):
        ax.plot(u, u / r_ohm * 1.0e3, color=color, lw=1.9, label=label)
    ax.axvline(12, color=GREY, ls=":", lw=1.0)
    for i_ma, color in ((12, PRIMARY), (6, SECONDARY), (4, GREEN)):
        ax.plot([12], [i_ma], "o", color=color, ms=5)
        ax.text(11.75, i_ma + 0.45, "%d mA" % i_ma, ha="right", va="center", fontsize=8.5, color=color)
    ax.text(4.3, 10.0, "斜率 = 1/R：电阻越大，直线越平", fontsize=9, color="#333333")
    ax.text(4.4, 0.45, "电阻翻倍 $\\to$ 同一电压下电流减半", fontsize=9, color=GREEN)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 13)
    ax.set_xlabel("电压 U (V)")
    ax.set_ylabel("电流 I (mA)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("串联电阻相加：总电阻的直线最低，电流最小", fontsize=10)
    return save(fig, "1.6", "series-iu", output_dir)


def _ohm_example(output_dir: Path | None) -> Path:
    """算例：12 V 加在 1.5 kΩ 上，I=8 mA，P=96 mW；电阻减半 0.75 kΩ 时 I=16 mA。"""
    import schemdraw.elements as elm

    fig, (ax_c, ax_p) = panel_grid(2, width=4.3, height=3.4, width_ratios=[1.0, 1.3])

    def one_r(d):
        d += elm.SourceV().at((0, 0)).up().length(2.2).label("$U=12$ V", loc="left")
        d += elm.Line().at((0, 2.2)).to((0.9, 2.2))
        d += elm.Resistor().at((0.9, 2.2)).to((3.3, 2.2)).label("$R=1.5\\ \\mathrm{k\\Omega}$", loc="top")
        d += elm.Line().at((3.3, 2.2)).to((3.9, 2.2))
        d += elm.Line().at((3.9, 2.2)).to((3.9, 0))
        d += elm.Line().at((3.9, 0)).to((0, 0))

    circuit(ax_c, one_r)
    ax_c.annotate("", xy=(0.85, 2.55), xytext=(0.15, 2.55), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax_c.text(0.5, 2.7, "$I$", fontsize=10, color=PRIMARY, ha="center")
    ax_c.set_title("12 V 加在 1.5 kΩ 上", fontsize=10)

    u = np.linspace(0, 16, 300)
    ax_p.plot(u, u / 1500 * 1000, color=PRIMARY, lw=2.0, label="$R=1.5$ k$\\Omega$")
    ax_p.plot(u, u / 750 * 1000, color=ORANGE, lw=1.6, ls="--", label="$R$ 减半（0.75 k$\\Omega$）")
    ax_p.plot([12], [8], "o", color=PRIMARY, ms=6)
    ax_p.plot([12], [16], "o", color=ORANGE, ms=6)
    ax_p.plot([12, 12], [0, 8], ls=":", color=GREY, lw=1.0)
    ax_p.plot([0, 12], [8, 8], ls=":", color=GREY, lw=1.0)
    ax_p.annotate("12 V -> 8 mA", xy=(11.8, 7.8), xytext=(1.8, 1.6), fontsize=9, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_p.annotate("电阻减半 -> 16 mA", xy=(11.8, 15.8), xytext=(1.0, 13.2), fontsize=9, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax_p.text(0.4, 19.8, "$P=UI=12\\times0.008=0.096$ W = 96 mW", fontsize=9, color="#333333")
    ax_p.text(0.4, 18.6, "96 mW 低于 1/4 W 电阻的 250 mW 额定值", fontsize=8.5, color="#555555")
    ax_p.set_xlim(0, 16)
    ax_p.set_ylim(0, 21.5)
    ax_p.set_xlabel("电压 U (V)")
    ax_p.set_ylabel("电流 I (mA)")
    ax_p.grid(True, ls="--")
    ax_p.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax_p.set_title("I-U 直线上的工作点", fontsize=10)
    return save(fig, "1.6", "ohm-example", output_dir)


def _current_density(output_dir: Path | None) -> Path:
    """电流密度：同一 I=1 A 穿过 S=1 mm^2 与 4 mm^2，J 分别为 1e6 与 2.5e5 A/m^2。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    cases = (
        (ax1, 0.28, "细导线：截面小", "$S=1\\,\\mathrm{mm^2}$", "$J=1\\times10^{6}$ A/m$^2$"),
        (ax2, 0.95, "粗导线：截面大", "$S=4\\,\\mathrm{mm^2}$", "$J=2.5\\times10^{5}$ A/m$^2$"),
    )
    for ax, half, title, s_txt, j_txt in cases:
        ax.add_patch(mp.Rectangle((0.6, 2.0 - half), 3.8, 2 * half, fc=SKY, alpha=0.18, ec=GREY, lw=1.2))
        for y in np.linspace(2.0 - half * 0.55, 2.0 + half * 0.55, 3):
            ax.annotate("", xy=(4.25, y), xytext=(0.75, y), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
        ax.text(0.6, 3.15, "电流 $I=1$ A（两图相同）", fontsize=9, color="#333333")
        ax.text(0.6, 0.8, s_txt + "，" + j_txt, fontsize=9, color="#333333")
        ax.set_xlim(0.3, 4.7)
        ax.set_ylim(0.5, 3.5)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    fig.suptitle("同一电流：截面越小，电流密度越大（$J=I/S$）", fontsize=10)
    return save(fig, "1.6", "current-density", output_dir)


def _micro_geometry(output_dir: Path | None) -> Path:
    """均匀导体几何关系：U=EL、R=rho*L/S、J=I/S 三步代换得到 J=sigma*E。"""
    import matplotlib.patches as mp

    fig, (ax_g, ax_c) = panel_grid(2, width=4.6, height=3.5, width_ratios=[1.35, 1.0])

    # 左图：圆柱形导体侧面
    ax_g.add_patch(mp.Rectangle((1.2, 1.5), 5.0, 1.6, fc=SKY, alpha=0.18, ec=GREY, lw=1.2))
    ax_g.add_patch(mp.Ellipse((1.2, 2.3), 0.5, 1.6, fc="#DCEBF7", ec=GREY, lw=1.2))
    ax_g.add_patch(mp.Ellipse((6.2, 2.3), 0.5, 1.6, fc=SKY, alpha=0.25, ec=GREY, lw=1.2))
    for y in (1.8, 2.3, 2.8):
        ax_g.annotate("", xy=(0.95, y), xytext=(0.35, y), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax_g.text(0.05, 3.12, "电流 $I$", fontsize=9, color=PRIMARY)
    ax_g.annotate("", xy=(5.7, 2.3), xytext=(1.7, 2.3), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax_g.text(2.9, 2.46, "均匀电场 $E=U/L$", fontsize=9, color=SECONDARY)
    ax_g.annotate("", xy=(6.2, 1.05), xytext=(1.2, 1.05), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax_g.plot([1.2, 1.2], [0.92, 1.2], color="#333333", lw=1.0)
    ax_g.plot([6.2, 6.2], [0.92, 1.2], color="#333333", lw=1.0)
    ax_g.text(3.7, 0.62, "导体长度 $L$", ha="center", fontsize=9)
    ax_g.annotate("截面积 $S$", xy=(1.22, 2.8), xytext=(1.75, 3.62), fontsize=9,
                  arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax_g.text(1.2, 0.14, "电流均匀穿过截面：$J=I/S$", fontsize=8.5, color="#333333")
    ax_g.set_xlim(0, 6.6)
    ax_g.set_ylim(0, 4.1)
    ax_g.axis("off")
    ax_g.set_title("均匀导体：长度 L、截面积 S、电场 E", fontsize=10)

    # 右图：三步代换
    ax_c.set_xlim(0, 4.2)
    ax_c.set_ylim(0, 4.4)
    ax_c.axis("off")
    for y, txt in (
        (3.6, "$U=EL$（$L$：导体长度）"),
        (2.65, "$R=\\rho L/S$（$\\rho$：电阻率）"),
        (1.7, "$J=I/S$（$S$：横截面积）"),
    ):
        ax_c.add_patch(mp.FancyBboxPatch((0.25, y - 0.32), 3.7, 0.64, boxstyle="round,pad=0.02,rounding_size=0.1",
                                         fc="#F2F2F2", ec="#333333", lw=1.0))
        ax_c.text(2.1, y, txt, ha="center", va="center", fontsize=9.5)
    for y0, y1 in ((3.28, 2.97), (2.33, 2.02), (1.38, 1.12)):
        ax_c.annotate("", xy=(2.1, y1), xytext=(2.1, y0), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1))
    ax_c.add_patch(mp.FancyBboxPatch((0.25, 0.3), 3.7, 0.8, boxstyle="round,pad=0.02,rounding_size=0.1",
                                     fc="#E8F5EE", ec=GREEN, lw=1.4))
    ax_c.text(2.1, 0.7, "$J=\\frac{I}{S}=\\frac{E}{\\rho}=\\sigma E$", ha="center", va="center", fontsize=11)
    ax_c.set_title("三步代换：宏观规律变局部规律", fontsize=10)
    return save(fig, "1.6", "micro-geometry", output_dir)


def _nonlinear_vi(output_dir: Path | None) -> Path:
    """线性电阻与三种非线性元件的 U-I 曲线对比（示意值）。
    线性电阻取 R=100 欧；二极管取 Is=1 nA、n*VT=52 mV；热敏电阻取 R0=100 欧、
    发热后阻值按 1/(1+1.2U^2) 下降；压敏电阻阈值取 0.75 V。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    u = np.linspace(0, 1.0, 600)
    ax.plot(u, 10 * u, color=PRIMARY, lw=2.0, label="线性电阻（斜率 1/R 恒定）")
    ax.plot(u, 1e-9 * (np.exp(u / 0.052) - 1) * 1e3, color=SECONDARY, lw=1.8, label="二极管（正向指数上升）")
    ax.plot(u, 10 * u * (1 + 1.2 * u**2), color=GREEN, lw=1.8, label="热敏电阻（发热后阻值下降）")
    ax.plot(u, 0.05 + 300 * np.maximum(0, u - 0.75) ** 2, color=ORANGE, lw=1.8, label="压敏电阻（过阈值急升）")
    ax.axvline(0.75, color=GREY, ls=":", lw=1.0)
    ax.text(0.755, 20.0, "压敏阈值 0.75 V", fontsize=8.5, color=GREY)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 22)
    ax.set_xlabel("电压 U (V)")
    ax.set_ylabel("电流 I (mA)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("只有线性电阻是直线；二极管、热敏、压敏电阻都弯", fontsize=10)
    return save(fig, "1.6", "nonlinear-vi", output_dir)


def _gas_pn(output_dir: Path | None) -> Path:
    """气体放电与 PN 结伏安曲线（示意值）。
    气体放电：暗电流 1 nA、起辉电压 120 V、辉光段电压 80-95 V、弧光段升到 300 V / 1 A；
    PN 结：肖克利方程取 Is=1 nA、n*VT=50 mV，反向击穿取 -4.5 V。"""
    fig, (ax_g, ax_d) = panel_grid(2, width=4.7, height=3.7)

    u_path = [0, 120, 120, 80, 80, 95, 160, 300]
    i_path = [1e-9, 1e-9, 1e-4, 1e-4, 1e-4, 1e-2, 1e-1, 1.0]
    ax_g.plot(u_path, i_path, color=PRIMARY, lw=2.0)
    ax_g.set_yscale("log")
    ax_g.set_xlim(0, 320)
    ax_g.set_ylim(5e-10, 5)
    ax_g.set_yticks([1e-9, 1e-6, 1e-3, 1e-1, 1.0], ["1e-9", "1e-6", "1e-3", "0.1", "1"])
    ax_g.minorticks_off()
    ax_g.set_xlabel("电压 U (V)")
    ax_g.set_ylabel("电流 I (A，对数刻度)")
    ax_g.grid(True, which="both", ls="--")
    ax_g.text(6, 2.2e-9, "暗放电：几乎不导电", fontsize=8.5, color=GREY)
    ax_g.annotate("起辉：气体被击穿\n电流骤增、电压回落", xy=(120, 1e-6), xytext=(135, 2e-8), fontsize=8.5,
                  color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_g.annotate("辉光放电：\n电压几乎不变", xy=(80, 2.5e-4), xytext=(140, 5e-5), fontsize=8.5,
                  color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax_g.text(190, 0.012, "弧光段：电压再升，电流急增", fontsize=8.5, color=SECONDARY)
    ax_g.set_title("气体放电：不是直线", fontsize=10)

    u = np.linspace(-6, 0.85, 900)
    i_fwd = 1e-9 * (np.exp(u / 0.05) - 1) * 1e3
    i_rev = np.where(u < -4.5, -1e-3 * np.exp(-(u + 4.5) / 0.04), -1e-3)
    ax_d.plot(u, np.where(u >= 0, i_fwd, i_rev), color=PRIMARY, lw=2.0)
    ax_d.axhline(0, color=GREY, lw=0.8)
    ax_d.axvline(0, color=GREY, lw=0.8)
    ax_d.set_xlim(-6, 1.0)
    ax_d.set_ylim(-6, 15)
    ax_d.set_xlabel("电压 U (V)")
    ax_d.set_ylabel("电流 I (mA)")
    ax_d.grid(True, ls="--")
    ax_d.annotate("正向：电压稍增\n电流成倍上升", xy=(0.78, 5.5), xytext=(-5.6, 11.2), fontsize=8.5,
                  color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax_d.annotate("反向：只有极小漏电流\n（近似截止）", xy=(-2.5, -0.05), xytext=(-5.6, 3.6), fontsize=8.5,
                  color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax_d.annotate("反向击穿", xy=(-4.85, -3.0), xytext=(-3.4, -4.9), fontsize=8.5, color=ORANGE,
                  arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_d.set_title("PN 结：正向指数、反向截止", fontsize=10)
    fig.suptitle("气体放电与 PN 结都不满足欧姆定律", fontsize=10)
    return save(fig, "1.6", "gas-pn", output_dir)


def _high_field(output_dir: Path | None) -> Path:
    """极高电场下的偏离：低场 J 与 E 成正比，超过临界场后雪崩使电流急增（归一化示意）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    e = np.linspace(0, 10, 400)
    e_c = 5.5
    j_lin = e
    j_act = np.where(e <= e_c, e, e * (1 + 0.12 * (e - e_c) ** 2))
    ax.axvspan(e_c, 10, color=ORANGE, alpha=0.10, lw=0)
    ax.plot(e, j_lin, ls="--", color=GREY, lw=1.5, label="欧姆定律外推 $J=\\sigma E$")
    ax.plot(e, j_act, color=PRIMARY, lw=2.2, label="实际电流密度（高场雪崩）")
    ax.axvline(e_c, color=ORANGE, ls=":", lw=1.2)
    ax.text(e_c + 0.1, 31.5, "临界电场：开始偏离", fontsize=8.5, color=ORANGE)
    ax.text(0.8, 5.2, "低场：直线，斜率 = $\\sigma$", fontsize=9, color=GREY)
    ax.annotate("电子获得足够能量，碰撞电离出更多电子\n电流不再与电压成正比", xy=(8.4, 17.0), xytext=(3.9, 21.0),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 36)
    ax.set_xlabel("电场强度 E（归一化）")
    ax.set_ylabel("电流密度 J（归一化）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("低场是直线，高场向上翘：金属在极强场下也偏离欧姆定律", fontsize=10)
    return save(fig, "1.6", "high-field", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _vi_drift(output_dir),
        _ohm_triangle(output_dir),
        _va_flow(output_dir),
        _meter_conn(output_dir),
        _series_iu(output_dir),
        _ohm_example(output_dir),
        _current_density(output_dir),
        _micro_geometry(output_dir),
        _nonlinear_vi(output_dir),
        _gas_pn(output_dir),
        _high_field(output_dir),
    ]
