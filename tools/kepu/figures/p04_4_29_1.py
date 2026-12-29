"""4.29.1 运放频率补偿：密勒等效模型、极点分裂与相位裕度。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.29.1"]


def _amp(ax, x, y, w, h, label, color=PRIMARY, flip=False):
    from matplotlib.patches import Polygon

    if flip:
        tri = [(x, y), (x + w, y + h / 2), (x, y + h)]
    else:
        tri = [(x, y), (x + w, y + h / 2), (x, y + h)]
    ax.add_patch(Polygon(tri, closed=True, facecolor="#EAF2F8", edgecolor=color, linewidth=1.4))
    ax.text(x + w * 0.35, y + h / 2, label, ha="center", va="center", fontsize=10)


def _cap(ax, x, y, label, color=SECONDARY, horizontal=True):
    if horizontal:
        ax.plot([x - 0.28, x - 0.28], [y - 0.32, y + 0.32], color=color, lw=2.2)
        ax.plot([x + 0.28, x + 0.28], [y - 0.32, y + 0.32], color=color, lw=2.2)
        ax.text(x, y + 0.5, label, ha="center", va="bottom", fontsize=10, color=color)
    else:
        ax.plot([x - 0.32, x + 0.32], [y + 0.28, y + 0.28], color=color, lw=2.2)
        ax.plot([x - 0.32, x + 0.32], [y - 0.28, y - 0.28], color=color, lw=2.2)
        ax.text(x + 0.45, y, label, ha="left", va="center", fontsize=10, color=color)


def _miller_model(ax):
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.plot([0.3, 1.1], [3.0, 3.0], color="#333333", lw=1.4)
    ax.text(0.3, 3.25, "$V_{in}$", fontsize=10)
    _amp(ax, 1.1, 2.2, 1.5, 1.6, "$A_{v1}$")
    ax.plot([2.6, 4.6], [3.0, 3.0], color="#333333", lw=1.4)
    ax.plot([4.6], [3.0], "o", color=PRIMARY, ms=4)
    ax.text(4.35, 3.25, "X", fontsize=10, color=PRIMARY)

    ax.plot([4.6, 4.6], [3.0, 1.55], color="#333333", lw=1.2)
    ax.plot([4.25, 4.95], [1.55, 1.55], color="#333333", lw=2.2)
    ax.plot([4.25, 4.95], [1.3, 1.3], color="#333333", lw=2.2)
    ax.plot([4.6, 4.6], [1.3, 0.85], color="#333333", lw=1.2)
    ax.plot([4.15, 5.05], [0.85, 0.85], color="#333333", lw=1.8)

    ax.plot([4.6, 5.4], [3.0, 3.0], color="#333333", lw=1.4)
    _amp(ax, 5.4, 2.2, 1.7, 1.6, "$-A_{v2}$", flip=True)
    ax.plot([7.1, 8.1], [3.0, 3.0], color="#333333", lw=1.4)
    ax.plot([8.1], [3.0], "o", color=SECONDARY, ms=4)
    ax.plot([8.1, 9.0], [3.0, 3.0], color="#333333", lw=1.4)
    ax.text(9.05, 3.0, "$V_{out}$", fontsize=10, va="center")

    ax.annotate("", xy=(8.1, 4.75), xytext=(4.6, 4.75),
                arrowprops={"arrowstyle": "-", "color": SECONDARY, "lw": 1.6})
    ax.plot([4.6, 4.6], [3.0, 4.75], color=SECONDARY, lw=1.6)
    ax.plot([8.1, 8.1], [3.0, 4.75], color=SECONDARY, lw=1.6)
    _cap(ax, 6.35, 4.75, "$C_C$")

    ax.text(5.0, 5.55, "$C_{Miller}=C_C(1+A_{v2})\\approx C_C A_{v2}$",
            fontsize=10, color=SECONDARY)
    ax.text(4.35, 0.45, "$R_1\\parallel C_1$", fontsize=9, color="#333333")
    ax.set_title("两级运放的小信号模型：Cc 跨接在第二级输入与输出之间", fontsize=10)


def _pm_curve(ax):
    ratio = np.logspace(-0.5, 1.2, 500)
    pm = 90 - np.degrees(np.arctan(1 / ratio))
    ax.semilogx(ratio, pm, color=PRIMARY, lw=2.0)
    ax.axhline(60, color=ACCENT, ls="--", lw=1.2)
    ax.axvline(2.2, color=SECONDARY, ls=":", lw=1.3)
    pm22 = 90 - np.degrees(np.arctan(1 / 2.2))
    ax.plot([2.2], [pm22], "o", color=SECONDARY)
    ax.annotate(f"$2.2\\,GBW$\n$PM\\approx{pm22:.0f}^\\circ$",
                xy=(2.2, pm22), xytext=(0.42, 36), fontsize=9, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0})
    ax.text(0.42, 62, "60° 下限", fontsize=9, color=ACCENT, va="bottom")
    ax.set_xlabel("$|p_2|/GBW$")
    ax.set_ylabel("相位裕度 (°)")
    ax.set_ylim(0, 95)
    ax.set_xlim(0.3, 15)
    ax.grid(True, which="both", ls="--")
    ax.set_title("非主极点越远，相位裕度越接近 90°", fontsize=10)


def _pole_splitting(ax_mag, ax_ph):
    freq = np.logspace(1, 9, 1200)

    f_p1_u, f_p2_u, a0 = 1e3, 1e6, 1e5
    f_p1_c, f_p2_c = 1e2, 22e6

    def resp(fp1, fp2):
        s = 1j * freq
        return a0 / ((1 + s / (2 * np.pi * fp1)) * (1 + s / (2 * np.pi * fp2)))

    hu, hc = resp(f_p1_u, f_p2_u), resp(f_p1_c, f_p2_c)

    ax_mag.loglog(freq, np.abs(hu), color=SECONDARY, ls="--", lw=1.6, label="未补偿")
    ax_mag.loglog(freq, np.abs(hc), color=PRIMARY, lw=1.9, label="密勒补偿后")
    ax_mag.axhline(1, color=OKABE_ITO["grey"], lw=1.0)
    ax_mag.axvline(1e7, color=ACCENT, ls=":", lw=1.2)
    ax_mag.text(1.1e7, 1.6e3, "GBW≈10 MHz", fontsize=9, color=ACCENT)
    ax_mag.set_ylabel("开环增益 (V/V)")
    ax_mag.set_ylim(1e-1, 3e5)
    ax_mag.legend(loc="lower left", frameon=False, prop={"family": FONT_FAMILY, "size": 9})
    ax_mag.grid(True, which="both", ls="--")
    ax_mag.set_title("极点分裂：主极点左移、非主极点右移", fontsize=11)

    ax_ph.semilogx(freq, np.angle(hu, deg=True), color=SECONDARY, ls="--", lw=1.6)
    ax_ph.semilogx(freq, np.angle(hc, deg=True), color=PRIMARY, lw=1.9)
    ax_ph.axhline(-180, color=OKABE_ITO["grey"], lw=1.0)
    ax_ph.axvline(1e7, color=ACCENT, ls=":", lw=1.2)
    pm = 180 + np.angle(resp(f_p1_c, f_p2_c)[np.argmin(np.abs(freq - 1e7))], deg=True)
    ax_ph.annotate(f"PM≈{pm:.0f}°", xy=(1e7, np.angle(resp(f_p1_c, f_p2_c)[np.argmin(np.abs(freq - 1e7))], deg=True)),
                   xytext=(2.0e7, -150), fontsize=9, color=ACCENT,
                   arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0})
    ax_ph.set_ylabel("相位 (°)")
    ax_ph.set_xlabel("频率 (Hz)")
    ax_ph.set_ylim(-190, 0)
    ax_ph.grid(True, which="both", ls="--")


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.29.1）：拓扑原理图、RHP 零点、摆率、增益提升与算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, circuit, panel_grid, point, save


def _fbox(ax, cx, cy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9.0):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, lw=1.3,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#222222")


def _farrow(ax, p0, p1, color="#333333", lw=1.5):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=13, color=color, lw=lw))


def _two_stage_schematic(output_dir: Path | None) -> Path:
    """1.1 完整两级米勒运放原理图：M1~M8 角色、节点 1/2 与 C_C+R_z。

    器件编号与角色按正文 1.1 节：M1/M2 NMOS 差分对、M3/M4 PMOS 电流镜负载、
    M5 尾电流源、M6 PMOS 共源放大、M7 NMOS 电流源负载、M8 偏置电路。
    """
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=9.8, height=5.0)

    def build(d):
        rail_y = 8.0
        d += elm.SourceV().at((-3.6, 0.0)).up().to((-3.6, rail_y)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((-3.6, 0.0))
        d += elm.Line().at((-3.6, rail_y)).to((9.2, rail_y))
        # 第一级：M3/M4 PMOS 电流镜负载
        m3 = d.add(elm.PFet().at((1.4, rail_y)).right())
        m4 = d.add(elm.PFet().at((4.4, rail_y)).right().reverse())
        d += elm.Dot().at((1.4, rail_y))
        d += elm.Dot().at((4.4, rail_y))
        g3, g4 = m3.absanchors["gate"], m4.absanchors["gate"]
        d += elm.Line().at(g3).to(g4)
        # M3 二极管接法：栅漏短接
        d += elm.Line().at(g3).down().to((g3[0], 6.5))
        d += elm.Line().at((g3[0], 6.5)).to(m3.absanchors["drain"])
        # 输入对 M1/M2
        m1 = d.add(elm.NFet().at((1.4, 5.6)).right().reverse())
        m2 = d.add(elm.NFet().at((4.4, 5.6)).right())
        d += elm.Line().at(m3.absanchors["drain"]).to(m1.absanchors["drain"])
        d += elm.Line().at(m4.absanchors["drain"]).to(m2.absanchors["drain"])
        d += elm.Dot().at((1.4, 6.5))
        d += elm.Dot().at((4.4, 6.0))
        # 尾电流源 M5
        s1, s2 = m1.absanchors["source"], m2.absanchors["source"]
        d += elm.Line().at(s1).down().to((s1[0], 3.4))
        d += elm.Line().at(s2).down().to((s2[0], 3.4))
        d += elm.Line().at((s1[0], 3.4)).to((s2[0], 3.4))
        d += elm.Dot().at((2.9, 3.4))
        d += elm.SourceI().at((2.9, 3.4)).down().to((2.9, 2.0))
        d += elm.Ground().at((2.9, 2.0))
        # 输入端口
        g1, g2 = m1.absanchors["gate"], m2.absanchors["gate"]
        d += elm.Line().at(g1).left().to((-0.5, g1[1]))
        d += elm.Dot(open=True).at((-0.5, g1[1]))
        d += elm.Line().at(g2).right().to((6.1, g2[1]))
        d += elm.Line().at((6.1, g2[1])).down().to((6.1, 2.4))
        d += elm.Dot(open=True).at((6.1, 2.4))
        # M8 偏置：二极管接法 PMOS 产生 V_bias,p
        m8 = d.add(elm.PFet().at((-2.0, rail_y)).right())
        d += elm.Dot().at((-1.0, rail_y))
        g8 = m8.absanchors["gate"]
        d += elm.Line().at(g8).to(g3)
        d += elm.Line().at(g8).down().to((g8[0], 6.0))
        d += elm.Line().at(m8.absanchors["drain"]).down().to((m8.absanchors["drain"][0], 6.0))
        d += elm.Line().at((g8[0], 6.0)).to((m8.absanchors["drain"][0], 6.0))
        d += elm.Dot().at((m8.absanchors["drain"][0], 6.0))
        d += elm.SourceI().at((m8.absanchors["drain"][0], 6.0)).down().to(
            (m8.absanchors["drain"][0], 4.5))
        d += elm.Ground().at((m8.absanchors["drain"][0], 4.5))
        # 第二级：M6 PMOS 共源 + M7 NMOS 电流源负载
        m6 = d.add(elm.PFet().at((9.2, rail_y)).right().reverse())
        d += elm.Dot().at((9.2, rail_y))
        m7 = d.add(elm.NFet().at((9.2, 5.4)).right().reverse())
        d += elm.Line().at(m6.absanchors["drain"]).to(m7.absanchors["drain"])
        d += elm.Dot().at((9.2, 6.0))
        d += elm.Line().at(m7.absanchors["source"]).down().to((9.2, 3.1))
        d += elm.Ground().at((9.2, 3.1))
        # 节点 1（X）到 M6 栅极
        d += elm.Line().at((4.4, 6.0)).right().to((5.0, 6.0))
        d += elm.Dot().at((5.0, 6.0))
        d += elm.Line().at((5.0, 6.0)).up().to((5.0, 7.25))
        d += elm.Line().at((5.0, 7.25)).to(m6.absanchors["gate"])
        # 密勒补偿支路：C_C 串 R_z 跨接节点 1 与节点 2
        d += elm.Line().at((5.0, 6.0)).to((5.6, 6.0))
        d += elm.Capacitor().at((5.6, 6.0)).right().to((6.6, 6.0)).label("$C_C$", loc="top")
        d += elm.Resistor().at((6.6, 6.0)).right().to((7.7, 6.0)).label("$R_z$", loc="top")
        d += elm.Line().at((7.7, 6.0)).to((11.3, 6.0))
        d += elm.Dot().at((9.2, 6.0))
        d += elm.Dot().at((10.6, 6.0))
        d += elm.Dot(open=True).at((11.3, 6.0))
        # 负载电容 C_L
        d += elm.Line().at((10.6, 6.0)).down().to((10.6, 5.4))
        d += elm.Capacitor().at((10.6, 5.4)).down().to((10.6, 4.5))
        d += elm.Ground().at((10.6, 4.5))
        # M7 栅极偏置
        g7 = m7.absanchors["gate"]
        d += elm.Line().at(g7).left().to((7.3, g7[1]))
        d += elm.Dot(open=True).at((7.3, g7[1]))

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-4.4, 13.4)
    ax.set_ylim(-0.2, 9.6)
    ax.text(-3.4, 8.4, "$V_{DD}$=3.3 V", ha="left", fontsize=8.5, color="#555555")
    ax.text(2.9, 8.45, "第一级：差分输入对 + 电流镜负载", ha="center", fontsize=9, color=PRIMARY)
    ax.text(9.2, 8.45, "第二级：共源放大 + 电流源负载", ha="center", fontsize=9, color=PRIMARY)
    ax.text(4.15, 6.32, "节点 1（X）", ha="right", fontsize=8.5, color=PRIMARY)
    ax.text(9.35, 6.35, "节点 2（输出）", ha="left", fontsize=8.5, color=PRIMARY)
    ax.text(7.0, 5.35, "密勒补偿 $C_C$ 串 $R_z$：跨接节点 1 与节点 2",
            ha="center", fontsize=8.3, color=SECONDARY)
    ax.text(7.25, 4.3, "$V_{bias,n}$", ha="right", fontsize=8.5)
    ax.text(3.5, 2.65, "$M_5$ 尾电流源 $I_5$", ha="left", fontsize=8.5)
    ax.text(-2.55, 5.35, "$M_8$ 偏置", ha="right", fontsize=8.5)
    ax.text(-0.55, 5.15, "$v_{in+}$", ha="right", fontsize=9)
    ax.text(6.25, 2.3, "$v_{in-}$", ha="left", fontsize=9)
    ax.text(0.95, 7.0, "$M_3$", fontsize=9)
    ax.text(4.85, 7.0, "$M_4$", fontsize=9)
    ax.text(0.9, 4.5, "$M_1$", fontsize=9)
    ax.text(4.85, 4.5, "$M_2$", fontsize=9)
    ax.text(9.55, 7.3, "$M_6$", fontsize=9)
    ax.text(9.55, 4.4, "$M_7$", fontsize=9)
    ax.text(-2.55, 7.3, "$M_8$", ha="right", fontsize=9)
    ax.text(10.75, 4.95, "$C_L$", fontsize=9)
    ax.text(11.4, 6.25, "$V_{out}$", fontsize=9.5)
    ax.set_title("两级米勒运放：M1/M2 差分输入，M6 共源放大；$C_C$ 串 $R_z$ 跨接节点 1 与节点 2",
                 fontsize=10)
    return save(fig, "4.29.1", "two-stage-opamp-schematic", output_dir)


def _gain_chain(output_dir: Path | None) -> Path:
    """1.2 两级增益相乘：每级都是 电压->电流->电压。

    取值依据：与 1.6 节 80 dB 目标一致，取 A_v1=500（54 dB）、A_v2=20（26 dB），
    乘积 10^4=80 dB。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, width_ratios=[1.55, 1.0])
    ax1.set_xlim(0, 12.4)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    y = 3.6
    _fbox(ax1, 0.9, y, 1.3, 0.9, "$v_{in}$", fc="#F4F4F4", ec=GREY, fs=9)
    _fbox(ax1, 3.0, y, 1.7, 1.0, "$g_{m1}$\n电压 $\\to$ 电流", fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _fbox(ax1, 5.5, y, 2.0, 1.0, "$R_1=r_{o2}\\parallel r_{o4}$\n电流 $\\to$ 电压", fc="#EAF2F8",
          ec=PRIMARY, fs=8.5)
    _fbox(ax1, 8.1, y, 1.7, 1.0, "$g_{m6}$\n电压 $\\to$ 电流", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _fbox(ax1, 10.6, y, 2.0, 1.0, "$R_2=r_{o6}\\parallel r_{o7}$\n电流 $\\to$ 电压", fc="#FFF4E0",
          ec=ORANGE, fs=8.5)
    for x0, x1 in ((1.55, 2.15), (3.85, 4.5), (6.5, 7.25), (8.95, 9.6)):
        _farrow(ax1, (x0, y), (x1, y))
    _farrow(ax1, (11.6, y), (12.2, y))
    ax1.text(12.25, y, "$v_{out}$", va="center", fontsize=9)
    # 第一级/第二级括号
    for x0, x1, lab, col in ((2.15, 6.5, "第一级 $A_{v1}=g_{m1}R_1=500$（54 dB）", PRIMARY),
                             (7.25, 11.6, "第二级 $A_{v2}=g_{m6}R_2=20$（26 dB）", ORANGE)):
        ax1.plot([x0, x1], [2.6, 2.6], color=col, lw=1.4)
        ax1.plot([x0, x0], [2.45, 2.75], color=col, lw=1.4)
        ax1.plot([x1, x1], [2.45, 2.75], color=col, lw=1.4)
        ax1.text((x0 + x1) / 2, 2.2, lab, ha="center", fontsize=8.5, color=col)
    ax1.text(6.2, 1.1, "总直流增益 $A_{v0}=A_{v1}\\cdot A_{v2}=500\\times20=10^4$（80 dB）",
             ha="center", fontsize=9, color="#222222")
    ax1.text(6.2, 0.45, "第一级把电压变成电流再换回电压，第二级同样再来一次：增益是两级相乘",
             ha="center", fontsize=8, color="#555555")
    ax1.set_title("(a) 两级接力：电压 $\\to$ 电流 $\\to$ 电压，增益相乘", fontsize=9.5)

    names = ["第一级", "第二级", "合计"]
    vals = [53.98, 26.02, 80.0]
    cols = [PRIMARY, ORANGE, GREEN]
    ax2.bar(names, vals, color=cols, width=0.55)
    for i, v in enumerate(vals):
        ax2.text(i, v + 1.5, f"{v:.0f} dB", ha="center", fontsize=9)
    ax2.axhline(80, color=GREY, ls=":", lw=1.0)
    ax2.set_ylim(0, 95)
    ax2.set_ylabel("增益 (dB)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 分贝相加：54 + 26 = 80 dB", fontsize=9.5)
    return save(fig, "4.29.1", "two-stage-gain-chain", output_dir)


def _miller_rhp_paths(output_dir: Path | None) -> Path:
    """1.3 C_C 的两条路径（放大反馈与前馈直通）与 RHP 零点，串 R_z 后零点移动。"""
    from matplotlib.patches import FancyArrowPatch, Polygon

    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=4.3, width_ratios=[1.3, 1.0])
    ax1.set_xlim(0, 10.2)
    ax1.set_ylim(0, 7.2)
    ax1.axis("off")
    # 放大路径
    ax1.plot([0.5, 1.0], [3.0, 3.0], color="#333333", lw=1.4)
    ax1.plot([1.0], [3.0], "o", color=PRIMARY, ms=5)
    ax1.text(0.95, 3.35, "X", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.add_patch(Polygon([(2.4, 2.2), (2.4, 3.8), (4.3, 3.0)], closed=True,
                          facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(3.1, 3.0, "$-A_{v2}$", ha="center", va="center", fontsize=10)
    _farrow(ax1, (1.05, 3.0), (2.4, 3.0), color=PRIMARY, lw=1.6)
    _farrow(ax1, (4.3, 3.0), (5.4, 3.0), color=PRIMARY, lw=1.6)
    ax1.plot([5.4], [3.0], "o", color=SECONDARY, ms=5)
    ax1.text(5.45, 3.35, "Y（输出）", ha="left", fontsize=9, color=SECONDARY)
    ax1.text(3.3, 1.95, "路径 1：经第二级放大，反相 180°", ha="center", fontsize=8.5, color=PRIMARY)
    # 前馈路径
    ax1.plot([1.0, 1.0], [3.0, 5.6], color=SECONDARY, lw=1.4)
    ax1.plot([1.0, 2.5], [5.6, 5.6], color=SECONDARY, lw=1.4)
    ax1.plot([2.5, 2.5], [5.3, 5.9], color=SECONDARY, lw=2.2)
    ax1.plot([2.8, 2.8], [5.3, 5.9], color=SECONDARY, lw=2.2)
    ax1.text(2.65, 6.05, "$C_C$", ha="center", fontsize=9.5, color=SECONDARY)
    # 可选 R_z（虚线框）
    ax1.add_patch(FancyArrowPatch((3.3, 5.6), (4.3, 5.6), arrowstyle="-", color=SECONDARY, lw=1.4))
    ax1.plot([3.35, 4.25], [5.85, 5.85], color=ORANGE, lw=1.2, ls="--")
    ax1.plot([3.35, 4.25], [5.35, 5.35], color=ORANGE, lw=1.2, ls="--")
    ax1.plot([3.35, 3.35], [5.35, 5.85], color=ORANGE, lw=1.2, ls="--")
    ax1.plot([4.25, 4.25], [5.35, 5.85], color=ORANGE, lw=1.2, ls="--")
    ax1.text(3.8, 4.95, "$R_z$（可选）", ha="center", fontsize=8, color=ORANGE)
    ax1.plot([4.3, 5.4], [5.6, 5.6], color=SECONDARY, lw=1.4)
    ax1.plot([5.4, 5.4], [5.6, 3.0], color=SECONDARY, lw=1.4)
    ax1.text(3.3, 6.55, "路径 2：经 $C_C$ 前馈直通（同相，高频才显眼）",
             ha="center", fontsize=8.5, color=SECONDARY)
    # 结论
    ax1.text(5.6, 2.0, "两路在输出反相叠加：高频增益被抬高、相位更滞后",
             ha="left", fontsize=8.5, color=SECONDARY)
    ax1.text(5.6, 1.35, "这就是 RHP 零点 $z=+g_{m6}/C_C$", ha="left", fontsize=9, color=SECONDARY)
    ax1.text(0.3, 0.65, "串 $R_z$：前馈被抵消 $\\to$ 零点移到无穷远（$R_z=1/g_{m6}$）",
             ha="left", fontsize=8.5, color=ORANGE)
    ax1.text(0.3, 0.15, "或移到左半平面（$R_z>1/g_{m6}$），不再帮倒忙",
             ha="left", fontsize=8.5, color=ORANGE)
    ax1.set_title("(a) $C_C$ 带来两条路径：放大反相与前馈直通", fontsize=9.5)

    # 右：s 平面零极点
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(0, color=GREY, lw=0.8)
    ax2.axvspan(0, 3.4, color="#FDECEA", lw=0)
    ax2.text(1.7, 2.45, "右半平面 RHP\n零点帮倒忙", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(-1.8, 2.45, "左半平面 LHP\n（稳定）", ha="center", fontsize=8.5, color=GREEN)
    ax2.plot([-1.1, -2.2], [0, 0], "x", color=PRIMARY, ms=9, mew=2.2)
    ax2.text(-2.25, -0.42, "$p_2$", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(-1.05, -0.42, "$p_1$", ha="center", fontsize=9, color=PRIMARY)
    ax2.plot([2.0], [0], "o", mfc="none", mec=SKY, ms=10, mew=2.0)
    ax2.text(2.0, 0.35, "$z=+g_{m6}/C_C$", ha="center", fontsize=8.5, color=SKY)
    ax2.add_patch(FancyArrowPatch((1.8, -0.55), (-2.6, -0.55), arrowstyle="-|>",
                                  mutation_scale=12, color=ORANGE, lw=1.4, ls="--",
                                  connectionstyle="arc3,rad=0.25"))
    ax2.text(0.0, -1.5, "加 $R_z$ 后零点向左移\n（$R_z=1/g_{m6}$ 时到无穷远）",
             ha="center", fontsize=8.2, color=ORANGE)
    ax2.set_xlim(-3.3, 3.4)
    ax2.set_ylim(-2.1, 2.9)
    ax2.set_xlabel("实轴")
    ax2.set_ylabel("虚轴")
    ax2.set_title("(b) s 平面：RHP 零点与 $R_z$ 的移动方向", fontsize=9.5)
    ax2.grid(True, ls=":")
    return save(fig, "4.29.1", "miller-rhp-zero-paths", output_dir)


def _pm_cc_design(output_dir: Path | None) -> Path:
    """1.4 相位裕度曲线（1->45°、2.2->66°）与补偿电容约束的推导链。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.1, 1.0])
    ratio = np.logspace(-0.3, 1.3, 400)
    pm = 90 - np.degrees(np.arctan(1 / ratio))
    ax1.semilogx(ratio, pm, color=PRIMARY, lw=2.0)
    ax1.axhline(60, color=ACCENT, ls="--", lw=1.1)
    ax1.axvspan(2.2, 20, color="#E8F5EE", lw=0)
    ax1.text(6.0, 30, "PM $\\geq$ 60° 可用区", ha="center", fontsize=8.5, color=GREEN)
    ax1.text(0.55, 62, "60° 下限", fontsize=8.5, color=ACCENT, va="bottom")
    for r, lab, col, dx, dy in ((1.0, "$1\\to45°$", SECONDARY, -55, 8),
                                (2.2, "$2.2\\to66°$", GREEN, -22, 22)):
        v = 90 - np.degrees(np.arctan(1 / r))
        ax1.plot([r], [v], "o", color=col, ms=6)
        ax1.annotate(lab, xy=(r, v), xytext=(dx, dy), textcoords="offset points",
                     fontsize=8.5, color=col,
                     arrowprops=dict(arrowstyle="-|>", color=col, lw=0.9))
    ax1.set_xlim(0.5, 20)
    ax1.set_ylim(0, 95)
    ax1.set_xlabel("$|p_2|/GBW$")
    ax1.set_ylabel("相位裕度 (°)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 非主极点离 GBW 越远，PM 越高", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    _fbox(ax2, 5.0, 5.45, 8.4, 0.8, "要求 $PM\\geq60°$", fc="#FFF4E0", ec=ORANGE, fs=9)
    _fbox(ax2, 5.0, 4.05, 8.4, 0.8, "查曲线：$|p_2|\\geq2.2\\,GBW$", fs=9)
    _fbox(ax2, 5.0, 2.65, 8.4, 0.8, "代入 $|p_2|$ 与 $GBW$ 的表达式", fs=9)
    _fbox(ax2, 5.0, 1.15, 8.4, 0.95, "$C_C\\geq0.44\\,(C_1+C_2)\\,g_{m1}/g_{m6}$",
          fc="#E8F5EE", ec=GREEN, fs=9.5)
    for y0, y1 in ((5.05, 4.45), (3.65, 3.05), (2.25, 1.65)):
        _farrow(ax2, (5.0, y0), (5.0, y1), color="#333333", lw=1.5)
    ax2.text(5.0, 0.3, "（正文工程近似，系数 0.44）", ha="center", fontsize=8, color="#555555")
    ax2.set_title("(b) 从 PM 要求反推 $C_C$ 下限", fontsize=9.5)
    return save(fig, "4.29.1", "miller-pm-cc-design", output_dir)


def _slew_waveform(output_dir: Path | None) -> Path:
    """1.5 摆率限制段与线性建立段；C_C 同时压低 SR 与 GBW。

    取值依据：正文 1.6 节设计值 I5=80 uA、C_C=3 pF、gm1=0.94 mA/V：
    SR=I5/C_C=26.7 V/us，GBW=gm1/(2pi C_C)=50 MHz，tau=1/(2pi GBW)=3.2 ns。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.15, 1.0])
    SR = 80e-6 / 3e-12 / 1e6  # V/us = 26.7
    tau = 1 / (2 * np.pi * 50e6) * 1e6  # us = 0.00318
    Vf = 1.0
    tj = (Vf - SR * tau) / SR  # 分界：输出离终值还差 SR*tau 时进入线性建立
    t = np.linspace(0, 0.06, 1200)
    y = np.where(t < tj, SR * t, Vf - SR * tau * np.exp(-(t - tj) / tau))
    ax1.plot(t, y, color=PRIMARY, lw=2.0)
    ax1.axhline(Vf, color=GREY, ls=":", lw=1.0)
    ax1.axvline(tj, color=ORANGE, ls="--", lw=1.1)
    ax1.plot([0, tj], [0, SR * tj], "--", color=ORANGE, lw=1.2)
    ax1.annotate("摆率限制段\n$I_5$ 全流入 $C_C$\n斜率 $=I_5/C_C=26.7$ V/μs",
                 xy=(tj * 0.55, SR * tj * 0.55), xytext=(0.0015, 0.72), fontsize=8, color=ORANGE,
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.9))
    ax1.annotate("线性建立段\n小信号指数\n$\\tau=1/(2\\pi GBW)\\approx3.2$ ns",
                 xy=(tj + 2 * tau, Vf - 0.045), xytext=(0.039, 0.40), fontsize=7.8, color=PRIMARY,
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=0.9))
    ax1.annotate("分界点：离终值还差 $SR\\cdot\\tau\\approx0.085$ V",
                 xy=(tj, SR * tj), xytext=(0.033, 1.11), fontsize=8, color=ORANGE, ha="right",
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.9))
    ax1.set_xlim(0, 0.063)
    ax1.set_ylim(0, 1.18)
    ax1.set_xlabel("时间 (μs)")
    ax1.set_ylabel("输出 (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 1 V 阶跃：先按 SR 匀速爬升，再指数收敛", fontsize=9.5)

    cc = np.linspace(1.0, 8.0, 200)
    sr = 80.0 / cc  # V/us
    gbw = 0.94e-3 / (2 * np.pi * cc * 1e-12) / 1e6  # MHz
    ax2.plot(cc, sr, color=ORANGE, lw=1.8, label="SR = $I_5/C_C$ (V/μs)")
    ax2.set_xlabel("补偿电容 $C_C$ (pF)")
    ax2.set_ylabel("摆率 SR (V/μs)", color=ORANGE)
    ax2.tick_params(axis="y", colors=ORANGE)
    ax2.axhline(20, color=ORANGE, ls=":", lw=1.0)
    ax2.text(6.3, 21.5, "SR 下限 20 V/μs", fontsize=8, color=ORANGE)
    ax2.axvline(3, color=GREY, ls="--", lw=1.0)
    ax2.plot([3], [80 / 3], "o", color=ORANGE, ms=6)
    ax2.text(3.15, 10, "$C_C=3$ pF\nSR=26.7 V/μs", fontsize=8, color=ORANGE)
    ax2b = ax2.twinx()
    ax2b.plot(cc, gbw, color=PRIMARY, lw=1.8, ls="--", label="GBW (MHz)")
    ax2b.set_ylabel("GBW (MHz)", color=PRIMARY)
    ax2b.tick_params(axis="y", colors=PRIMARY)
    ax2b.plot([3], [0.94e-3 / (2 * np.pi * 3e-12) / 1e6], "o", color=PRIMARY, ms=6)
    ax2b.text(3.2, 112, "GBW=50 MHz", fontsize=8, color=PRIMARY)
    ax2b.set_ylim(0, 170)
    ax2.set_ylim(0, 90)
    ax2.set_title("(b) 加大 $C_C$：SR 与 GBW 一起被压低", fontsize=9.5)
    ax2.grid(True, ls="--")
    return save(fig, "4.29.1", "slew-rate-waveform", output_dir)


TWO_STAGE_DESIGN_FLOW = r"""
digraph two_stage_design {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.26;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.15,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="规格：Av0 >= 80 dB，GBW >= 50 MHz\nPM >= 60°，SR >= 20 V/μs，CL = 5 pF", fillcolor="#FFF4E0", color="#D55E00"];
  cc   [label="1 补偿电容：C_C >= 0.44 CL = 2.2 pF\n取 C_C = 3 pF"];
  i5   [label="2 尾电流：I_5 = SR · C_C = 60 μA\n取 I_5 = 80 μA（留余量）"];
  gm1  [label="3 输入对跨导：g_m1 = 2π GBW · C_C\n约 0.94 mA/V"];
  size [label="4 输入对尺寸：ID1 = I_5/2 = 40 μA\n(W/L)_1 = g_m1^2 / (2 μnCox ID1) 约 65"];
  gm6  [label="5 第二级跨导：g_m6 >= 2.2 · 2π GBW · CL\n约 3.5 mA/V"];
  gain [label="6 验证增益：A_v0 = A_v1 · A_v2\n需 >= 80 dB"];
  done [label="满足规格", fillcolor="#E8F5EE", color="#009E73"];

  spec -> cc -> i5 -> gm1 -> size -> gm6 -> gain -> done;
  gain -> size [label=" 不足：调尺寸 / 电流", style=dashed, color="#D55E00", fontcolor="#D55E00", constraint=false];
}
"""


def _design_flow(output_dir: Path | None) -> Path:
    """1.6 两级运放六步设计流程（数值取自正文 1.6 节设计示例）。"""
    from common import save_dot

    return save_dot(TWO_STAGE_DESIGN_FLOW, "4.29.1", "two-stage-design-flow", output_dir)


def _gbw_cc_example(output_dir: Path | None) -> Path:
    """算一遍：由 GBW=80 MHz、CL=4 pF、SR>=25 V/us 定 C_C、I5、gm1。

    数值全部取自正文算例：C_C=0.44*4=1.76 pF 取 2 pF；I5=25e6*2e-12=50 uA；
    gm1=2*pi*80e6*2e-12=1.0 mA/V；ID1=25 uA，gm1/ID1=40 V^-1，V_ov=2/40=0.05 V。
    """
    fig, (ax,) = panel_grid(1, width=9.8, height=3.6)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    y = 3.6
    _fbox(ax, 1.3, y, 2.1, 1.8, "已知\n$GBW=80$ MHz\n$C_L=4$ pF\n$SR\\geq25$ V/μs",
          fc="#F4F4F4", ec=GREY, fs=8.5)
    _fbox(ax, 3.95, y, 2.5, 1.8, "① 补偿电容\n$C_C=0.44\\,C_L=1.76$ pF\n取 $C_C=2$ pF",
          fs=8.5)
    _fbox(ax, 6.85, y, 2.8, 1.8, "② 尾电流\n$I_5=SR\\cdot C_C$\n$=25\\times10^6\\times2\\times10^{-12}$\n$=50$ μA",
          fs=8.5)
    _fbox(ax, 10.35, y, 3.5, 1.8, "③ 输入跨导\n$g_{m1}=2\\pi GBW\\cdot C_C$\n$=2\\pi\\times80\\times10^6\\times2\\times10^{-12}$\n$\\approx1.0$ mA/V",
          fs=8.5)
    for x0, x1 in ((2.4, 2.65), (5.25, 5.4), (8.3, 8.55)):
        _farrow(ax, (x0, y), (x1, y))
    _fbox(ax, 6.35, 1.15, 12.0, 1.3,
          "合理性检查：$I_{D1}=I_5/2=25$ μA，$g_{m1}/I_{D1}=40$ V$^{-1}$ $\\to$ 过驱动 $V_{ov}=2/(g_m/I_D)\\approx0.05$ V\n"
          "过驱动太紧就加 $I_5$ 或 $(W/L)_1$，代价是功耗",
          fc="#E8F5EE", ec=GREEN, fs=8.8)
    ax.annotate("", xy=(6.35, 1.85), xytext=(6.35, 2.6),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.4))
    ax.set_title("算一遍：由 GBW、$C_L$ 与 SR 依次定 $C_C$、$I_5$ 与 $g_{m1}$", fontsize=10)
    return save(fig, "4.29.1", "gbw-cc-example", output_dir)


def _folded_cascode_schematic(output_dir: Path | None) -> Path:
    """2.1 折叠 Cascode 原理图：输入对的电流在折叠点转向共栅管。

    M1/M2 NMOS 输入对，M3/M4 顶部 PMOS 电流源，M5 尾电流，M6/M7 PMOS 共栅，
    M8/M9 NMOS 共栅，M10 底部电流镜（与正文 2.1 编号一致）。
    """
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=9.6, height=5.4)

    def build(d):
        rail_y = 8.5
        d += elm.SourceV().at((-1.6, 0.0)).up().to((-1.6, rail_y)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((-1.6, 0.0))
        d += elm.Line().at((-1.6, rail_y)).to((8.4, rail_y))
        # 顶部 PMOS 电流源 M3/M4
        m3 = d.add(elm.PFet().at((1.6, rail_y)).right())
        m4 = d.add(elm.PFet().at((8.4, rail_y)).right().reverse())
        d += elm.Dot().at((1.6, rail_y))
        d += elm.Dot().at((8.4, rail_y))
        g3, g4 = m3.absanchors["gate"], m4.absanchors["gate"]
        d += elm.Line().at(g3).to(g4)
        d += elm.Dot(open=True).at((5.0, g3[1]))
        # 折叠点与 PMOS 共栅 M6/M7
        m6 = d.add(elm.PFet().at((1.6, 6.5)).right())
        m7 = d.add(elm.PFet().at((8.4, 6.5)).right().reverse())
        d += elm.Line().at(m3.absanchors["drain"]).to(m6.absanchors["source"])
        d += elm.Line().at(m4.absanchors["drain"]).to(m7.absanchors["source"])
        d += elm.Dot().at((1.6, 6.5))
        d += elm.Dot().at((8.4, 6.5))
        g6, g7 = m6.absanchors["gate"], m7.absanchors["gate"]
        d += elm.Line().at(g6).right().to((3.35, g6[1]))
        d += elm.Dot(open=True).at((3.35, g6[1]))
        d += elm.Line().at(g7).left().to((6.65, g7[1]))
        d += elm.Dot(open=True).at((6.65, g7[1]))
        # 输入对 M1/M2 与尾电流 M5
        m1 = d.add(elm.NFet().at((4.2, 3.0)).right().reverse())
        m2 = d.add(elm.NFet().at((5.8, 3.0)).right())
        d += elm.Line().at(m1.absanchors["drain"]).up().to((4.2, 6.5))
        d += elm.Line().at((4.2, 6.5)).left().to((1.6, 6.5))
        d += elm.Line().at(m2.absanchors["drain"]).up().to((5.8, 6.5))
        d += elm.Line().at((5.8, 6.5)).right().to((8.4, 6.5))
        g1, g2 = m1.absanchors["gate"], m2.absanchors["gate"]
        d += elm.Line().at(g1).left().to((2.4, g1[1]))
        d += elm.Dot(open=True).at((2.4, g1[1]))
        d += elm.Line().at(g2).right().to((7.6, g2[1]))
        d += elm.Dot(open=True).at((7.6, g2[1]))
        s1, s2 = m1.absanchors["source"], m2.absanchors["source"]
        d += elm.Line().at(s1).down().to((s1[0], 1.1))
        d += elm.Line().at(s2).down().to((s2[0], 1.1))
        d += elm.Line().at((s1[0], 1.1)).to((s2[0], 1.1))
        d += elm.Dot().at((5.0, 1.1))
        d += elm.SourceI().at((5.0, 1.1)).down().to((5.0, 0.1))
        d += elm.Ground().at((5.0, 0.1))
        # NMOS 共栅 M8/M9
        m8 = d.add(elm.NFet().at((1.6, 4.7)).right())
        m9 = d.add(elm.NFet().at((8.4, 4.7)).right().reverse())
        d += elm.Line().at(m6.absanchors["drain"]).to(m8.absanchors["drain"])
        d += elm.Line().at(m7.absanchors["drain"]).to(m9.absanchors["drain"])
        d += elm.Dot().at((1.6, 4.85))
        d += elm.Dot().at((8.4, 4.85))
        g8, g9 = m8.absanchors["gate"], m9.absanchors["gate"]
        d += elm.Line().at(g8).right().to((3.35, g8[1]))
        d += elm.Dot(open=True).at((3.35, g8[1]))
        d += elm.Line().at(g9).left().to((6.65, g9[1]))
        d += elm.Dot(open=True).at((6.65, g9[1]))
        # 底部电流镜 M10
        d += elm.SourceI().at(m8.absanchors["source"]).down().to((1.6, 2.3))
        d += elm.Ground().at((1.6, 2.3))
        d += elm.SourceI().at(m9.absanchors["source"]).down().to((8.4, 2.3))
        d += elm.Ground().at((8.4, 2.3))
        # 输出端口
        d += elm.Line().at((1.6, 4.85)).left().to((-0.4, 4.85))
        d += elm.Dot(open=True).at((-0.4, 4.85))
        d += elm.Line().at((8.4, 4.85)).right().to((10.4, 4.85))
        d += elm.Dot(open=True).at((10.4, 4.85))

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-1.9, 11.4)
    ax.set_ylim(-1.2, 9.5)
    arrow(ax, (4.2, 3.9), (4.2, 5.6), color=ORANGE, lw=1.7)
    arrow(ax, (3.9, 6.5), (2.2, 6.5), color=ORANGE, lw=1.7)
    arrow(ax, (1.6, 7.2), (1.6, 6.65), color=ORANGE, lw=1.7)
    ax.text(5.0, 8.95, "M3/M4：PMOS 顶部电流源", ha="center", fontsize=9, color=PRIMARY)
    ax.text(5.0, 7.3, "折叠点 F1/F2：输入对电流在此转向流入 M6/M7",
            ha="center", fontsize=8.5, color=ORANGE)
    ax.text(5.0, 4.55, "M1/M2\nNMOS 输入对", ha="center", fontsize=8.5)
    ax.text(5.0, 2.1, "M5 尾电流源", ha="center", fontsize=8.5)
    ax.text(0.85, 7.0, "$M_3$", fontsize=9)
    ax.text(8.95, 7.0, "$M_4$", fontsize=9)
    ax.text(0.85, 5.35, "$M_6$", fontsize=9)
    ax.text(8.95, 5.35, "$M_7$", fontsize=9)
    ax.text(0.85, 3.55, "$M_8$", fontsize=9)
    ax.text(8.95, 3.55, "$M_9$", fontsize=9)
    ax.text(3.75, 2.65, "$M_1$", fontsize=9)
    ax.text(6.25, 2.65, "$M_2$", fontsize=9)
    ax.text(5.0, 7.95, "$V_{bias,p}$", ha="center", fontsize=8.5)
    ax.text(3.45, 6.05, "$V_{bias,p2}$", ha="left", fontsize=8.5)
    ax.text(6.55, 6.05, "$V_{bias,p2}$", ha="right", fontsize=8.5)
    ax.text(3.45, 3.65, "$V_{bias,n}$", ha="left", fontsize=8.5)
    ax.text(6.55, 3.65, "$V_{bias,n}$", ha="right", fontsize=8.5)
    ax.text(2.35, 1.95, "$v_{in+}$", ha="right", fontsize=9)
    ax.text(7.65, 1.95, "$v_{in-}$", ha="left", fontsize=9)
    ax.text(0.95, 2.75, "$M_{10}$", ha="right", fontsize=8.5)
    ax.text(9.05, 2.75, "$M_{10}$ 电流镜", ha="left", fontsize=8.5)
    ax.text(-0.45, 5.15, "$V_{out+}$", ha="right", fontsize=9)
    ax.text(10.45, 5.15, "$V_{out-}$", ha="left", fontsize=9)
    ax.text(5.0, -0.9, "折叠：M1/M2 漏极电流转向 M6/M7；输出电阻仍为 $g_m r_o^2$ 量级",
            ha="center", fontsize=8.5, color=ORANGE)
    ax.set_title("折叠 Cascode：M1/M2 输入对的电流在折叠点转向，经 M6/M7 共栅管送到输出",
                 fontsize=10)
    return save(fig, "4.29.1", "folded-cascode-schematic", output_dir)


def _folded_rout(output_dir: Path | None) -> Path:
    """2.2 折叠 Cascode 输出阻抗：单管 r_o -> Cascode g_m r_o^2 -> 两支路并联。

    数值依据：正文算一遍取 g_m=1 mS、r_o=100 kΩ，得 g_m r_o^2=10 MΩ，并联 5 MΩ。
    """
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    labels = ["单管 $r_o$", "Cascode 支路\n$g_m r_o^2$", "两支路并联\n$R_{out}$"]
    vals = [100e3, 10e6, 5e6]
    cols = [SKY, PRIMARY, GREEN]
    ax1.bar(labels, vals, color=cols, width=0.55)
    ax1.set_yscale("log")
    ax1.set_ylim(1e4, 5e7)
    ax1.set_ylabel("电阻 (Ω，对数刻度)")
    for i, v in enumerate(vals):
        txt = "100 kΩ" if v < 1e6 else ("10 MΩ" if v >= 9e6 else "5 MΩ")
        ax1.text(i, v * 1.35, txt, ha="center", fontsize=9)
    ax1.text(1, 2.2e5, "乘 $g_m r_o$\n（约 100 倍）", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(2, 2.2e5, "并联减半", ha="center", fontsize=8.5, color=GREEN)
    ax1.grid(True, axis="y", which="both", ls="--")
    ax1.set_title("(a) 每叠一层乘 $g_m r_o$，两支路并联减半", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    # 小信号等效：电流源 gm1*vin 注入节点，两个输出电阻并联到地
    ax2.plot([2.2, 8.0], [4.6, 4.6], color="#333333", lw=1.5)
    ax2.plot([5.1], [4.6], "o", color=PRIMARY, ms=5)
    ax2.text(5.1, 5.05, "$V_{out}$", ha="center", fontsize=9.5, color=PRIMARY)
    for x, lab, col in ((2.2, "$R_{out,n}$", PRIMARY), (8.0, "$R_{out,p}$", SKY)):
        ax2.plot([x, x], [4.6, 3.9], color="#333333", lw=1.3)
        ax2.add_patch(Rectangle((x - 0.32, 3.0), 0.64, 0.9, facecolor="#EAF2F8", edgecolor=col, lw=1.4))
        ax2.text(x + (0.45 if x < 5 else -0.45), 3.45, lab, ha="left" if x < 5 else "right",
                 fontsize=9, color=col)
        ax2.plot([x, x], [3.0, 2.3], color="#333333", lw=1.3)
        ax2.plot([x - 0.4, x + 0.4], [2.3, 2.3], color="#333333", lw=1.6)
        ax2.plot([x - 0.25, x + 0.25], [2.15, 2.15], color="#333333", lw=1.2)
        ax2.plot([x - 0.12, x + 0.12], [2.0, 2.0], color="#333333", lw=1.0)
    # 电流源 gm1*vin
    ax2.plot([5.1, 5.1], [1.4, 2.7], color="#333333", lw=1.3)
    plt_circle_ax(ax2, (5.1, 3.45), 0.32)
    ax2.annotate("", xy=(5.1, 3.78), xytext=(5.1, 3.12),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.5))
    ax2.plot([5.1, 5.1], [4.2, 4.6], color="#333333", lw=1.3)
    ax2.text(5.35, 3.45, "$g_{m1}v_{in}$", ha="left", va="center", fontsize=9, color=ORANGE)
    ax2.plot([5.1, 5.1], [1.4, 1.1], color="#333333", lw=1.3)
    ax2.plot([4.7, 5.5], [1.1, 1.1], color="#333333", lw=1.6)
    ax2.text(5.1, 0.55, "$R_{out}=R_{out,n}\\parallel R_{out,p}$，$A_v=g_{m1}R_{out}$",
             ha="center", fontsize=8.5)
    ax2.set_title("(b) 小信号等效：电流源乘总输出电阻", fontsize=9.5)
    return save(fig, "4.29.1", "folded-cascode-rout", output_dir)


def plt_circle_ax(ax, xy, r):
    from matplotlib.patches import Circle

    ax.add_patch(Circle(xy, r, facecolor="white", edgecolor="#333333", lw=1.3))


def _swing_stack(output_dir: Path | None) -> Path:
    """2.4 输出摆幅电压阶梯：两级 2 个、折叠 2 个、Telescopic 4 个 V_DS,sat。

    按正文口径取 V_DD=3.3 V、每个 V_DS,sat 约 0.2 V 作示意。
    """
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    vdd, vds = 3.3, 0.2
    cases = [
        ("两级米勒", 1, 1, "输出级 M6/M7 各 1 个"),
        ("折叠 Cascode", 1, 1, "输出支路 M6/M8 各 1 个"),
        ("Telescopic", 2, 2, "上 M7+M5，下 M3+M1 各 2 个"),
    ]
    xs = np.arange(len(cases))
    for i, (name, top, bot, note) in enumerate(cases):
        hb, ht = bot * vds, top * vds
        hs = vdd - hb - ht
        ax.bar(i, hb, bottom=0, width=0.5, color=ORANGE, edgecolor="white")
        ax.bar(i, hs, bottom=hb, width=0.5, color=PRIMARY, edgecolor="white")
        ax.bar(i, ht, bottom=hb + hs, width=0.5, color=ORANGE, edgecolor="white")
        ax.text(i, vdd + 0.16, f"共 {top + bot} 个 V_DS,sat", ha="center", fontsize=8.5, color=ORANGE)
        ax.text(i, hb + hs / 2, f"摆幅\n{hs:.1f} V", ha="center", va="center", fontsize=8.5,
                color="white")
        ax.text(i, -0.62, note, ha="center", va="top", fontsize=7.8, color="#555555")
    ax.axhline(vdd, color=GREY, ls="--", lw=1.0)
    ax.set_xticks(xs, [c[0] for c in cases])
    ax.set_ylim(0, 4.25)
    ax.set_ylabel("电压 (V)")
    ax.set_title("输出摆幅：从 $V_{DD}$ 到地逐层扣掉 $V_{DS,sat}$（取 0.2 V 示意）", fontsize=9.5)
    ax.text(0.02, 0.93, "$V_{DD}$=3.3 V（虚线）；橙色 = 被 $V_{DS,sat}$ 挤占的裕度；蓝色 = 可用输出摆幅",
            transform=ax.transAxes, fontsize=8.5, color="#333333")
    ax.text(0.5, -0.34, "输入共模范围：两级最宽，折叠居中，Telescopic 最窄（M1/M3/M5/M7 都要饱和）",
            transform=ax.transAxes, ha="center", fontsize=8.2, color=SECONDARY)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "4.29.1", "swing-voltage-stack", output_dir)


def _folded_example(output_dir: Path | None) -> Path:
    """算一遍：折叠 Cascode 输出阻抗与增益（gm1=1 mA/V、gm=1 mS、r_o=100 kΩ）。

    数值取自正文算例：R_out,n=g_m r_o^2=10 MΩ，并联 5 MΩ，A_v=5000=74 dB；
    并给出 r_o 减半（50 kΩ）时 A_v 约 62 dB 的平方敏感度。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.45, 1.0])
    ax1.set_xlim(0, 12.8)
    ax1.set_ylim(0, 5.0)
    ax1.axis("off")
    y = 3.5
    _fbox(ax1, 1.75, y, 3.2, 1.5, "已知\n$g_{m1}=1$ mA/V，$g_m=1$ mS\n$r_o=100$ kΩ\n两支路对称",
          fc="#F4F4F4", ec=GREY, fs=7.4)
    _fbox(ax1, 4.75, y, 2.3, 1.5, "支路输出电阻\n$R_{out,n}=g_mr_o^2$\n$=10$ MΩ", fs=8.5)
    _fbox(ax1, 7.55, y, 2.6, 1.5, "两支路并联\n$R_{out}=R_{out,n}\\parallel R_{out,p}$\n$=5$ MΩ",
          fs=8.2)
    _fbox(ax1, 10.55, y, 2.9, 1.5, "总增益\n$A_v=g_{m1}R_{out}=5000$\n$=74$ dB",
          fc="#E8F5EE", ec=GREEN, fs=8.2)
    for x0, x1 in ((3.35, 3.55), (5.95, 6.2), (8.9, 9.05)):
        _farrow(ax1, (x0, y), (x1, y))
    ax1.text(6.2, 1.15, "合理性检查：74 dB 落在 60~80 dB；若 $r_o$ 减半到 50 kΩ，增益降到约 62 dB",
             ha="center", fontsize=8.3, color="#333333")
    ax1.set_title("(a) 数值链：$g_m r_o^2$ 到 74 dB", fontsize=9.5)

    ro = np.logspace(np.log10(2e4), np.log10(2e5), 400)
    av_db = 20 * np.log10(5e-7 * ro ** 2)
    ax2.semilogx(ro, av_db, color=PRIMARY, lw=2.0)
    ax2.axhspan(60, 80, color="#E8F5EE", lw=0)
    ax2.axhline(74, color=GREY, ls=":", lw=1.0)
    for r, c, lab in ((1e5, GREEN, "$r_o=100$ kΩ\n74 dB"), (5e4, ORANGE, "$r_o=50$ kΩ\n约 62 dB")):
        db = 20 * np.log10(5e-7 * r ** 2)
        ax2.plot([r], [db], "o", color=c, ms=6)
        ax2.annotate(lab, xy=(r, db), xytext=(8, -26) if r > 8e4 else (-64, -6),
                     textcoords="offset points", fontsize=8, color=c,
                     arrowprops=dict(arrowstyle="-|>", color=c, lw=0.9))
    ax2.text(2.2e4, 79, "60~80 dB 目标带", fontsize=8, color=GREEN, va="top")
    ax2.set_xlabel("$r_o$ (Ω)")
    ax2.set_ylabel("$A_v$ (dB)")
    ax2.set_ylim(40, 90)
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 增益随 $r_o$ 平方变化", fontsize=9.5)
    return save(fig, "4.29.1", "folded-cascode-example", output_dir)


def _telescopic_schematic(output_dir: Path | None) -> Path:
    """3.1 Telescopic Cascode 原理图：输入对与共栅管串成一条套筒。

    M1/M2 NMOS 输入对，M3/M4 NMOS 共栅，M5/M6 PMOS 共栅，M7/M8 PMOS 电流源，M9 尾电流。
    """
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=9.0, height=5.6)

    def build(d):
        rail_y = 9.0
        d += elm.SourceV().at((-1.4, 0.0)).up().to((-1.4, rail_y)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((-1.4, 0.0))
        d += elm.Line().at((-1.4, rail_y)).to((6.4, rail_y))
        m7 = d.add(elm.PFet().at((2.0, rail_y)).right())
        m8 = d.add(elm.PFet().at((6.4, rail_y)).right().reverse())
        d += elm.Dot().at((2.0, rail_y))
        d += elm.Dot().at((6.4, rail_y))
        m5 = d.add(elm.PFet().at((2.0, 7.5)).right())
        m6 = d.add(elm.PFet().at((6.4, 7.5)).right().reverse())
        d += elm.Line().at(m7.absanchors["drain"]).to(m5.absanchors["source"])
        d += elm.Line().at(m8.absanchors["drain"]).to(m6.absanchors["source"])
        m3 = d.add(elm.NFet().at((2.0, 6.0)).right().reverse())
        m4 = d.add(elm.NFet().at((6.4, 6.0)).right())
        d += elm.Line().at(m5.absanchors["drain"]).to(m3.absanchors["drain"])
        d += elm.Line().at(m6.absanchors["drain"]).to(m4.absanchors["drain"])
        d += elm.Dot().at((2.0, 6.0))
        d += elm.Dot().at((6.4, 6.0))
        m1 = d.add(elm.NFet().at((2.0, 4.5)).right().reverse())
        m2 = d.add(elm.NFet().at((6.4, 4.5)).right())
        d += elm.Line().at(m3.absanchors["source"]).to(m1.absanchors["drain"])
        d += elm.Line().at(m4.absanchors["source"]).to(m2.absanchors["drain"])
        s1, s2 = m1.absanchors["source"], m2.absanchors["source"]
        d += elm.Line().at(s1).down().to((s1[0], 2.6))
        d += elm.Line().at(s2).down().to((s2[0], 2.6))
        d += elm.Line().at((s1[0], 2.6)).to((s2[0], 2.6))
        d += elm.Dot().at((4.2, 2.6))
        d += elm.SourceI().at((4.2, 2.6)).down().to((4.2, 1.4))
        d += elm.Ground().at((4.2, 1.4))
        g7, g8 = m7.absanchors["gate"], m8.absanchors["gate"]
        d += elm.Line().at(g7).to(g8)
        d += elm.Dot(open=True).at((4.2, g7[1]))
        g5, g6 = m5.absanchors["gate"], m6.absanchors["gate"]
        d += elm.Line().at(g5).to(g6)
        d += elm.Dot(open=True).at((4.2, g5[1]))
        g3, g4 = m3.absanchors["gate"], m4.absanchors["gate"]
        d += elm.Line().at(g3).left().to((0.2, g3[1]))
        d += elm.Dot(open=True).at((0.2, g3[1]))
        d += elm.Line().at(g4).right().to((8.2, g4[1]))
        d += elm.Dot(open=True).at((8.2, g4[1]))
        g1, g2 = m1.absanchors["gate"], m2.absanchors["gate"]
        d += elm.Line().at(g1).left().to((0.2, g1[1]))
        d += elm.Dot(open=True).at((0.2, g1[1]))
        d += elm.Line().at(g2).right().to((8.2, g2[1]))
        d += elm.Dot(open=True).at((8.2, g2[1]))
        d += elm.Line().at((2.0, 6.0)).left().to((0.4, 6.0))
        d += elm.Dot(open=True).at((0.4, 6.0))
        d += elm.Line().at((6.4, 6.0)).right().to((8.0, 6.0))
        d += elm.Dot(open=True).at((8.0, 6.0))

    circuit(ax, build, fontsize=9)
    ax.set_xlim(-1.8, 9.2)
    ax.set_ylim(-0.8, 9.9)
    ax.text(4.2, 9.35, "M7/M8：PMOS 电流源", ha="center", fontsize=9, color=PRIMARY)
    ax.text(4.2, 8.55, "$V_{bias,p}$", ha="center", fontsize=8.5)
    ax.text(4.2, 7.2, "M5/M6：PMOS 共栅", ha="center", fontsize=8.5)
    ax.text(4.2, 6.45, "$V_{bias,p2}$", ha="center", fontsize=8.5)
    ax.text(4.2, 5.6, "M3/M4：NMOS 共栅", ha="center", fontsize=8.5)
    ax.text(4.2, 3.7, "M1/M2：NMOS 输入对", ha="center", fontsize=8.5)
    ax.text(4.75, 2.0, "$M_9$ 尾电流源", ha="left", fontsize=8.5)
    ax.text(1.45, 8.1, "$M_7$", fontsize=9)
    ax.text(6.95, 8.1, "$M_8$", fontsize=9)
    ax.text(1.45, 6.85, "$M_5$", fontsize=9)
    ax.text(6.95, 6.85, "$M_6$", fontsize=9)
    ax.text(1.45, 5.35, "$M_3$", fontsize=9)
    ax.text(6.95, 5.35, "$M_4$", fontsize=9)
    ax.text(1.45, 3.85, "$M_1$", fontsize=9)
    ax.text(6.95, 3.85, "$M_2$", fontsize=9)
    ax.text(0.45, 6.25, "$V_{out+}$", ha="left", fontsize=9)
    ax.text(8.05, 6.25, "$V_{out-}$", ha="left", fontsize=9)
    ax.text(0.15, 4.95, "$V_{bias,n}$", ha="right", fontsize=8.5)
    ax.text(8.25, 4.95, "$V_{bias,n}$", ha="left", fontsize=8.5)
    ax.text(0.15, 3.45, "$v_{in+}$", ha="right", fontsize=9)
    ax.text(8.25, 3.45, "$v_{in-}$", ha="left", fontsize=9)
    ax.text(4.2, -0.45,
            "套筒：一条电流路径从 $V_{DD}$ 串到地；摆幅被 4 个 $V_{DS,sat}$ 挤占，输入共模范围也最窄",
            ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_title("Telescopic Cascode：输入对与共栅管串成一条套筒，输出在中间",
                 fontsize=10)
    return save(fig, "4.29.1", "telescopic-cascode-schematic", output_dir)


def _telescopic_bode(output_dir: Path | None) -> Path:
    """3.2 Telescopic 单级频率特性：主极点在输出，非主极点很高，PM 接近 90°。

    取值依据：算一遍的 A_v=74 dB、R_out=5 MΩ，取 C_L=1 pF、gm1=1 mA/V：
    GBW=gm1/(2pi C_L)=159 MHz，f_p1=1/(2pi R_out C_L)=31.8 kHz，
    内部节点取 gm3=1 mS、C_gs3=50 fF，f_p2=gm3/(2pi C_gs3)=3.2 GHz。
    """
    from primitives import bode

    fig, (axm, axp) = panel_grid(2, ncols=1, width=6.8, height=2.5,
                                 gridspec_kw={"height_ratios": [1.35, 1.0]})
    f = np.logspace(3, 10, 2000)
    a0, fp1, fp2 = 5000.0, 31.8e3, 3.18e9
    h = a0 / ((1 + 1j * f / fp1) * (1 + 1j * f / fp2))
    mag = 20 * np.log10(np.abs(h))
    ph = np.degrees(np.unwrap(np.angle(h)))
    gbw = 159e6
    bode(axm, axp, f, mag, ph, events=[(gbw, ""), (fp2, "")],
         mag_lim=(-20, 85), phase_lim=(-190, 5))
    axm.axvline(fp1, color=GREY, ls=":", lw=1.0)
    axm.text(fp1 * 1.2, 74, "$f_{p1}=1/(2\\pi R_{out}C_L)\\approx32$ kHz", fontsize=8, color="#555555")
    axm.text(gbw * 0.55, 10, "GBW=$g_{m1}/(2\\pi C_L)\\approx159$ MHz", ha="right", fontsize=8,
             color=ACCENT)
    axm.text(fp2 * 0.9, 52, "$f_{p2}=g_{m3}/(2\\pi C_{gs3})$\n$\\approx3.2$ GHz",
             ha="right", fontsize=8, color=ORANGE)
    axm.set_title("Telescopic 单级运放：主极点在输出，非主极点远在 GBW 之后", fontsize=10)
    pm = 180 + np.interp(np.log10(gbw), np.log10(f), ph)
    axp.annotate("", xy=(gbw, -180), xytext=(gbw, -180 + pm),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    axp.text(gbw * 0.55, -180 + pm / 2, "PM $\\approx$ %.0f°" % pm, ha="center", va="center",
             fontsize=8.5, color=GREEN)
    axp.text(1.5e3, -152, "相位在 GBW 处只略低于 -90°：接近单极点", fontsize=8.5, color="#555555")
    return save(fig, "4.29.1", "telescopic-poles-bode", output_dir)


def _gain_boosting(output_dir: Path | None) -> Path:
    """4.1 增益提升：辅助放大器 A_aux 局部负反馈稳住 Cascode 源极电压。"""
    import schemdraw.elements as elm
    from matplotlib.patches import Polygon

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.3, width_ratios=[1.4, 1.0])

    def build(d):
        rail_y = 7.6
        d += elm.SourceV().at((-1.0, 0.0)).up().to((-1.0, rail_y)).label("$V_{DD}$", loc="bottom")
        d += elm.Ground().at((-1.0, 0.0))
        d += elm.Line().at((-1.0, rail_y)).to((2.6, rail_y))
        m3 = d.add(elm.PFet().at((1.8, rail_y)).right())
        d += elm.Dot().at((1.8, rail_y))
        g3 = m3.absanchors["gate"]
        d += elm.Line().at(g3).right().to((3.3, g3[1]))
        d += elm.Dot(open=True).at((3.3, g3[1]))
        mc = d.add(elm.NFet().at((1.8, 5.6)).right())
        min_ = d.add(elm.NFet().at((1.8, 4.0)).right().reverse())
        d += elm.Line().at(m3.absanchors["drain"]).to(mc.absanchors["drain"])
        d += elm.Dot().at((1.8, 5.9))
        d += elm.Line().at((1.8, 5.9)).left().to((0.4, 5.9))
        d += elm.Dot(open=True).at((0.4, 5.9))
        d += elm.Line().at(mc.absanchors["source"]).to(min_.absanchors["drain"])
        d += elm.Dot().at((1.8, 4.0))
        d += elm.SourceI().at(min_.absanchors["source"]).down().to((1.8, 2.1))
        d += elm.Ground().at((1.8, 2.1))
        g_in = min_.absanchors["gate"]
        d += elm.Line().at(g_in).left().to((0.4, g_in[1]))
        d += elm.Dot(open=True).at((0.4, g_in[1]))
        # 采样 S 点 -> 辅助放大器 + 输入
        d += elm.Line().at((1.8, 4.0)).right().to((3.0, 4.0))
        d += elm.Line().at((3.0, 4.0)).up().to((3.0, 4.7))
        d += elm.Line().at((3.0, 4.7)).right().to((4.8, 4.7))
        # V_ref -> 辅助放大器 - 输入
        d += elm.Line().at((4.8, 3.9)).left().to((3.9, 3.9))
        d += elm.Dot(open=True).at((3.9, 3.9))
        # 辅助放大器输出 -> M_c 栅极
        d += elm.Line().at((6.2, 4.3)).up().to((6.2, 6.4))
        d += elm.Line().at((6.2, 6.4)).left().to((3.17, 6.4))
        d += elm.Line().at((3.17, 6.4)).down().to((3.17, 4.85))

    circuit(ax1, build, fontsize=9)
    ax1.add_patch(Polygon([(4.8, 3.5), (4.8, 5.1), (6.2, 4.3)], closed=True,
                          facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(5.05, 4.72, "+", fontsize=11, color="#333333")
    ax1.text(5.05, 3.92, "-", fontsize=12, color="#333333")
    ax1.text(5.35, 4.3, "$A_{aux}$", fontsize=9, ha="center", va="center")
    ax1.set_xlim(-1.5, 7.3)
    ax1.set_ylim(0.4, 8.6)
    ax1.text(1.35, 7.05, "$M_3$", fontsize=9)
    ax1.text(1.35, 5.2, "$M_c$", fontsize=9)
    ax1.text(1.35, 3.6, "$M_{in}$", fontsize=9)
    ax1.text(3.35, 7.35, "$V_{bias,p}$", ha="left", fontsize=8.5)
    ax1.text(0.35, 6.15, "$V_{out}$", ha="right", fontsize=9)
    ax1.text(0.35, 2.95, "$v_{in}$", ha="right", fontsize=9)
    ax1.text(3.85, 3.55, "$V_{ref}$", ha="right", fontsize=8.5)
    ax1.text(1.95, 4.25, "S", ha="left", fontsize=8.5, color=ORANGE)
    ax1.text(4.7, 1.7, "S 升高 $\\to$ $A_{aux}$ 输出升高 $\\to$ $M_c$ 导通增强 $\\to$ S 被拉回\n"
                       "局部负反馈把 S 钉在 $V_{ref}$，$V_{DS}$ 恒定\n"
                       "$R_{out,boosted}\\approx A_{aux}\\cdot g_m r_o^2$",
             ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("(a) 辅助放大器 $A_{aux}$ 稳住 Cascode 源极", fontsize=9.5)

    ax2.set_xscale("log")
    gbw = 1e8
    ax2.axvspan(1e6, 3 * gbw, color="#FDECEA", lw=0)
    ax2.axvline(gbw, color=PRIMARY, lw=1.8)
    ax2.axvline(3 * gbw, color=ORANGE, ls="--", lw=1.4)
    ax2.plot([1.2e9], [0.45], "o", color=GREEN, ms=8)
    ax2.annotate("允许：$f_{p,aux}>3\\,GBW_{main}$", xy=(1.2e9, 0.45), xytext=(4e8, 0.78),
                 fontsize=8.2, color=GREEN,
                 arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=0.9))
    ax2.text(5e6, 0.55, "禁区：辅助极点\n太靠近主环路", fontsize=8.2, color=SECONDARY)
    ax2.text(gbw * 0.85, 0.06, "$GBW_{main}$", ha="right", fontsize=8, color=PRIMARY)
    ax2.text(3 * gbw * 1.15, 0.06, "$3\\,GBW_{main}$", ha="left", fontsize=8, color=ORANGE)
    ax2.set_xlim(1e6, 1e10)
    ax2.set_ylim(0, 1.0)
    ax2.set_yticks([])
    ax2.set_xlabel("频率 (Hz)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 辅助极点要远在主环路之后", fontsize=9.5)
    return save(fig, "4.29.1", "gain-boosting-loop", output_dir)


def _folded_bandwidth(output_dir: Path | None) -> Path:
    """2.3 折叠 Cascode 无密勒电容：主极点在输出、GBW 更宽、PM 更高。

    取值依据：A_v=74 dB（算一遍）、R_out=5 MΩ、C_L=1 pF、gm1=1 mA/V：
    折叠 f_p1=1/(2pi R_out C_L)=31.8 kHz、GBW=gm1/(2pi C_L)=159 MHz；
    两级补偿后取 C_C=3 pF，GBW=gm1/(2pi C_C)=53 MHz、PM=66°（正文 1.4 节）。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.35, 1.0])
    f = np.logspace(3, 10, 800)
    a0 = 5000.0
    fp1_fold = 31.8e3
    h_fold = a0 / (1 + 1j * f / fp1_fold)
    fp1_two = 10e3
    fp2_two = 110e6
    h_two = a0 / ((1 + 1j * f / fp1_two) * (1 + 1j * f / fp2_two))
    ax1.semilogx(f, 20 * np.log10(np.abs(h_fold)), color=PRIMARY, lw=2.0,
                 label="折叠 Cascode（无 $C_C$）")
    ax1.semilogx(f, 20 * np.log10(np.abs(h_two)), color=SECONDARY, lw=1.8, ls="--",
                 label="两级密勒（$C_C=3$ pF）")
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(159e6, color=PRIMARY, ls=":", lw=1.1)
    ax1.axvline(53e6, color=SECONDARY, ls=":", lw=1.1)
    ax1.text(159e6 * 1.15, 45, "GBW 159 MHz", fontsize=8, color=PRIMARY)
    ax1.text(53e6 * 0.85, 45, "GBW 53 MHz", fontsize=8, color=SECONDARY, ha="right")
    ax1.text(2e3, 79, "$f_{p1}=1/(2\\pi R_{out}C_L)\\approx32$ kHz", fontsize=8, color="#555555")
    ax1.set_xlim(1e3, 1e10)
    ax1.set_ylim(-40, 85)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("增益 (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("(a) 无密勒电容：带宽更宽", fontsize=9.5)

    names = ["两级密勒", "折叠 Cascode", "Telescopic"]
    pms = [66, 81, 87]
    cols = [SECONDARY, PRIMARY, GREEN]
    ax2.bar(names, pms, color=cols, width=0.55)
    ax2.axhline(60, color=GREY, ls="--", lw=1.0)
    for i, v in enumerate(pms):
        ax2.text(i, v + 2, f"{v}°", ha="center", fontsize=8.5)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("相位裕度 (°)")
    ax2.tick_params(axis="x", labelsize=8)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 无补偿电容：PM 更接近 90°", fontsize=9.5)
    ax2.text(0.5, -0.30, "取 $g_{m1}=1$ mA/V、$C_L=1$ pF、$A_v=74$ dB；折叠 $p_2$ 取 1 GHz 示意",
             transform=ax2.transAxes, ha="center", fontsize=7.8, color="#555555")
    return save(fig, "4.29.1", "folded-bandwidth-compare", output_dir)


TOPOLOGY_SELECT_FLOW = r"""
digraph topo_select {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.30;
  ranksep=0.24;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.2, margin="0.15,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  start [label="选运放拓扑：先看增益、摆幅、速度、功耗", fillcolor="#FFF4E0", color="#D55E00"];
  q1 [label="增益 > 80 dB\n或需要大摆幅？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  two [label="两级密勒\n增益高、摆幅大\n代价：需 C_C 补偿，GBW 与 SR 折中"];
  q2 [label="要最快 / 最省电 / 最低噪声？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  tel [label="Telescopic Cascode\n单级最快、最省电、噪声最低\n代价：摆幅最小、输入共模范围最窄"];
  q3 [label="要较宽输入共模\n或较大摆幅？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  fold [label="折叠 Cascode\n增益中等、摆幅与共模范围折中\n代价：多电流支路、折叠点噪声"];
  q4 [label="单级增益还差 20~30 dB？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  boost [label="加增益提升 A_aux\n输出电阻乘 A_aux\n检查 f_p,aux > 3 GBW_main"];
  done [label="按面积与功耗定稿", fillcolor="#E8F5EE", color="#009E73"];

  start -> q1;
  q1 -> two [label=" 是"];
  q1 -> q2 [label=" 否"];
  q2 -> tel [label=" 是"];
  q2 -> q3 [label=" 否"];
  q3 -> fold [label=" 是"];
  q3 -> q4 [label=" 否"];
  q4 -> boost [label=" 是"];
  q4 -> done [label=" 否"];
  two -> done;
  tel -> done;
  fold -> done;
  boost -> done;
}
"""


def _topology_select(output_dir: Path | None) -> Path:
    """3.5 适用场景：按增益、摆幅、速度与功耗选拓扑的决策流程。"""
    from common import save_dot

    return save_dot(TOPOLOGY_SELECT_FLOW, "4.29.1", "telescopic-selection-flow", output_dir)


def _aux_loop_phase(output_dir: Path | None) -> Path:
    """4.4 辅助环路稳定性：辅助极点位置决定它在 GBW 处吃掉多少相位裕度。

    取值依据：GBW_main=100 MHz、主环路本身 PM=80°、A_aux=30 dB（31.6）；
    辅助极点取 1.5*GBW（150 MHz）与 5*GBW（500 MHz），
    GBW 处附加相位滞后分别为 atan(1/1.5)=34° 与 atan(1/5)=11°，
    剩余 PM 约 46° 与 69°；设计规则 f_p,aux > 3 GBW 时滞后 < atan(1/3)=18°。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.2, 1.0])
    f = np.logspace(6, 10, 600)
    gbw = 1e8
    for fp, col, lab in ((1.5 * gbw, SECONDARY, "$f_{p,aux}=1.5\\,GBW$"),
                         (5 * gbw, GREEN, "$f_{p,aux}=5\\,GBW$")):
        lag = -np.degrees(np.arctan(f / fp))
        ax1.semilogx(f, lag, color=col, lw=1.8, label=lab)
        lag_at = -np.degrees(np.arctan(gbw / fp))
        ax1.plot([gbw], [lag_at], "o", color=col, ms=6)
        ax1.annotate(f"{lag_at:.0f}°", xy=(gbw, lag_at), xytext=(6, -14) if fp < gbw else (6, 10),
                     textcoords="offset points", fontsize=8.5, color=col)
    ax1.axvline(gbw, color=PRIMARY, ls="--", lw=1.1)
    ax1.text(gbw * 0.9, -80, "$GBW_{main}$", ha="right", fontsize=8.5, color=PRIMARY)
    ax1.axhline(-18.4, color=ORANGE, ls=":", lw=1.0)
    ax1.text(1.2e6, -17, "3 倍规则对应的滞后上限 18°", fontsize=7.8, color=ORANGE, va="bottom")
    ax1.set_xlim(1e6, 1e10)
    ax1.set_ylim(-90, 0)
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_ylabel("辅助环路附加相位滞后 (°)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("(a) 辅助极点越近，GBW 处相位被拖得越多", fontsize=9.5)

    names = ["只有主环路", "$f_{p,aux}=1.5\\,GBW$", "$f_{p,aux}=5\\,GBW$"]
    pms = [80, 80 - np.degrees(np.arctan(1 / 1.5)), 80 - np.degrees(np.arctan(1 / 5))]
    cols = [PRIMARY, SECONDARY, GREEN]
    ax2.bar(names, pms, color=cols, width=0.55)
    ax2.axhline(60, color=GREY, ls="--", lw=1.0)
    ax2.text(0.02, 0.63, "60° 下限", transform=ax2.transAxes, fontsize=8, color="#555555",
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    for i, v in enumerate(pms):
        ax2.text(i, v + 2, f"{v:.0f}°", ha="center", fontsize=8.5)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("主环路相位裕度 (°)")
    ax2.tick_params(axis="x", labelsize=7.5)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 辅助极点太近会吃掉相位裕度", fontsize=9.5)
    return save(fig, "4.29.1", "aux-loop-phase-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.8),
                                    gridspec_kw={"wspace": 0.24, "width_ratios": [1.25, 1.0]})
    _miller_model(ax1)
    _pm_curve(ax2)
    fig1.tight_layout()

    fig2, (ax_mag, ax_ph) = plt.subplots(2, 1, figsize=(7.0, 5.6), sharex=True,
                                         gridspec_kw={"hspace": 0.16})
    _pole_splitting(ax_mag, ax_ph)
    fig2.tight_layout()

    return [
        save_svg(fig1, "4.29.1", "miller-two-stage", output_dir),
        save_svg(fig2, "4.29.1", "miller-pole-splitting", output_dir),
        _two_stage_schematic(output_dir),
        _gain_chain(output_dir),
        _miller_rhp_paths(output_dir),
        _pm_cc_design(output_dir),
        _slew_waveform(output_dir),
        _design_flow(output_dir),
        _gbw_cc_example(output_dir),
        _folded_cascode_schematic(output_dir),
        _folded_rout(output_dir),
        _swing_stack(output_dir),
        _folded_example(output_dir),
        _telescopic_schematic(output_dir),
        _telescopic_bode(output_dir),
        _gain_boosting(output_dir),
        _folded_bandwidth(output_dir),
        _topology_select(output_dir),
        _aux_loop_phase(output_dir),
    ]
