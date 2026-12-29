"""1.5 电压与电阻：R=ρL/S 的尺寸效应与材料电阻率。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.5"]


def _resistivity(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_s, ax_r) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    # 左：同材料同长度，截面积变化带来的电阻变化
    areas = np.array([0.5, 1.0, 2.0])
    rho = 1.1e-6  # 镍铬合金
    resistance = rho * 1.0 / (areas * 1e-6)
    bars = ax_s.bar([f"{a:g}" for a in areas], resistance,
                    color=[SECONDARY, OKABE_ITO["orange"], ACCENT], width=0.55)
    for bar, r in zip(bars, resistance):
        ax_s.text(bar.get_x() + bar.get_width() / 2, r + 0.08, f"{r:.2f} Ω",
                  ha="center", fontsize=10)
    ax_s.set_ylim(0, max(resistance) * 1.28)
    ax_s.set_xlabel("横截面积 S (mm²)")
    ax_s.set_ylabel("电阻 R (Ω)")
    ax_s.set_title("同材料同长度：S 翻倍，R 减半")
    ax_s.text(1.0, max(resistance) * 1.15, "R = ρL/S，取 L = 1 m、镍铬 ρ = 1.1e-6 Ω·m",
              ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax_s.grid(True, axis="y", linestyle="--")

    # 右：不同材料的电阻率
    names = ["铜", "铝", "铁", "镍铬", "玻璃"]
    rho_values = [1.7e-8, 2.8e-8, 1.0e-7, 1.1e-6, 1e10]
    colors = [ACCENT, ACCENT, OKABE_ITO["orange"], SECONDARY, OKABE_ITO["grey"]]
    y = np.arange(len(names))
    ax_r.barh(y, rho_values, color=colors, height=0.55)
    ax_r.set_yticks(y)
    ax_r.set_yticklabels(names)
    ax_r.invert_yaxis()
    ax_r.set_xscale("log")
    ax_r.set_xlim(1e-9, 1e13)
    ax_r.set_xticks([1e-8, 1e-4, 1, 1e4, 1e8, 1e12])
    ax_r.set_xticklabels(["1e-8", "1e-4", "1", "1e4", "1e8", "1e12"])
    for yi, rv in zip(y, rho_values):
        ax_r.text(rv * 2.5, yi, f"{rv:.0e}", va="center", fontsize=9)
    ax_r.set_xlabel("电阻率 ρ (Ω·m，对数轴)")
    ax_r.set_title("导体到绝缘体：ρ 跨 18 个数量级")
    ax_r.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("电阻由材料与尺寸决定，不由电压电流决定")
    fig.tight_layout()
    return save_svg(fig, "1.5", "voltage-resistance-rho", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.5）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, circuit, panel_grid, save


def _iv_curves(output_dir: Path | None) -> Path:
    """伏安特性：左图四种元件的 U-I 曲线，右图在工作点 Q 画割线（静态电阻）与切线（动态电阻）。

    取值依据：曲线是形状示意，不是真实器件参数。横轴电流 0~20 mA，纵轴电压 0~3 V。
    线性电阻取 50 Ω（U = 0.05 I）；灯丝 U = 0.02 I^1.65（越热电阻越大，曲线向上弯）；
    热敏电阻 U = 0.5 sqrt(I)（越热电阻越小，曲线向下弯）；
    二极管 I = I_s exp(U / 50 mV)，I_s = 8.3e-6 mA，使 U = 0.7 V 时 I = 10 mA。
    Q 取灯丝曲线上 I = 12 mA（U = 1.21 V），静态电阻 U/I 约 101 Ω，动态电阻 dU/dI 约 166 Ω。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)
    u_lamp = lambda ii: 0.02 * ii**1.65
    u_lin = lambda ii: 0.05 * ii
    i = np.linspace(0.05, 20, 500)
    ax1.plot(i, u_lin(i), color=PRIMARY, lw=1.8, label="线性电阻（50 Ω）")
    ax1.plot(i, u_lamp(i), color=SECONDARY, lw=1.8, label="白炽灯丝（向上弯）")
    ax1.plot(i, 0.5 * np.sqrt(i), color=ORANGE, lw=1.8, label="热敏电阻（向下弯）")
    ax1.plot(i, 0.05 * np.log(i / 8.3e-6 + 1), color=GREEN, lw=1.8, label="二极管（正向）")
    ax1.set_xlim(0, 20)
    ax1.set_ylim(0, 3.2)
    ax1.set_xlabel("电流 I (mA)")
    ax1.set_ylabel("电压 U (V)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.set_title("线性元件是直线，非线性元件是曲线", fontsize=10)

    i_q = 12.0
    u_q = u_lamp(i_q)
    slope_static = u_q / i_q  # V/mA = kΩ
    slope_dynamic = 0.02 * 1.65 * i_q**0.65  # dU/dI，单位 V/mA = kΩ
    ax2.plot(i, u_lamp(i), color=SECONDARY, lw=2.0, label="灯丝曲线")
    ax2.plot([0, 20], [0, slope_static * 20], color=ORANGE, lw=1.4, ls="--",
             label="割线：静态电阻 $U_Q/I_Q$ = %d Ω" % round(slope_static * 1000))
    ax2.plot([6.5, 17.5], [u_q + slope_dynamic * (x - i_q) for x in (6.5, 17.5)], color=GREEN, lw=1.4,
             label="切线：动态电阻 $dU/dI$ = %d Ω" % round(slope_dynamic * 1000))
    ax2.plot(i, u_lin(i), color=GREY, lw=1.0, ls=":", label="线性电阻：割线与切线重合")
    ax2.plot([i_q], [u_q], "o", color="black", ms=6)
    ax2.annotate("工作点 Q", xy=(i_q, u_q), xytext=(-58, 44), textcoords="offset points", fontsize=9,
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9))
    ax2.plot([i_q, i_q], [0, u_q], color=GREY, ls=":", lw=1.0)
    ax2.plot([0, i_q], [u_q, u_q], color=GREY, ls=":", lw=1.0)
    ax2.text(i_q - 0.3, 0.08, "$I_Q$ = 12 mA", ha="right", fontsize=8.5, color="#333333")
    ax2.text(0.4, u_q + 0.08, "$U_Q$ = 1.21 V", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 20)
    ax2.set_ylim(0, 3.2)
    ax2.set_xlabel("电流 I (mA)")
    ax2.set_ylabel("电压 U (V)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=8, loc="upper left")
    ax2.set_title("同一点 Q：割线斜率与切线斜率不相等", fontsize=10)
    return save(fig, "1.5", "iv-curves-static-dynamic", output_dir)


def _voltmeter_loading(output_dir: Path | None) -> Path:
    """电压表内阻引起的负载误差：10 V 经两个 10 kΩ 分压。

    左图不接表：中点电压 5 V。右图并入 10 kΩ 电压表：下臂变成 5 kΩ，读数 10×5/(10+5) = 3.33 V，偏低 33%。
    取值依据：正文第 6 节算例。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.0, height=4.0)

    def divider(d, meter):
        d += elm.SourceV().at((0, 0)).up().length(1.2)
        d += elm.Label().at((-0.7, 0.6)).label("10 V", halign="right", fontsize=10)
        d += elm.Line().at((0, 1.2)).right().length(2.2)
        d += elm.Resistor().down().length(1.2)
        d += elm.Label().at((1.7, 0.6)).label("$R_1$ 10 kΩ", halign="right", fontsize=10)
        d += elm.Dot()
        mid = d.here
        d += elm.Resistor().down().length(1.2)
        d += elm.Label().at((1.7, -0.6)).label("$R_2$ 10 kΩ", halign="right", fontsize=10)
        low = d.here
        d += elm.Line().left().tox(0)
        d += elm.Line().up().toy(0)
        if meter:
            d += elm.Line().at(mid).right().length(1.4)
            d += elm.MeterV().down().length(1.2)
            d += elm.Label().at((4.25, -0.6)).label("内阻 10 kΩ", halign="left", fontsize=10)
            d += elm.Line().left().tox(low[0])
            d += elm.Dot().at(low)

    circuit(ax1, lambda d: divider(d, False))
    circuit(ax2, lambda d: divider(d, True))
    for ax, title, txt in (
        (ax1, "不接表：中点 5 V", "10 V × 10/(10+10) = 5 V"),
        (ax2, "并入 10 kΩ 电压表：读数 3.33 V", "下臂变成 5 kΩ\n10 V × 5/(10+5) = 3.33 V，偏低 33%"),
    ):
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - 1.2, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.text(0.5, 0.02, txt, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#333333")
        ax.set_title(title, fontsize=10)
    return save(fig, "1.5", "voltmeter-loading", output_dir)


def _derating_curve(output_dir: Path | None) -> Path:
    """电阻降额曲线：允许功率随环境温度下降。

    取值依据：按常见金属膜电阻数据手册，70 °C 以下允许 100% 额定功率，70~155 °C 线性降到 0。
    正文算例：100 Ω、1/4 W 电阻，50 mA 时 P = 0.25 W（100%，刚好贴线）；
    80 mA 时 P = 0.64 W（256%，远超允许值）；LED 算例的 60 mW 为 24%。
    """
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    t_rated, t_zero = 70, 155
    t = np.linspace(0, 160, 400)
    allow = np.clip((t_zero - t) / (t_zero - t_rated), 0, 1) * 100
    ax.plot(t, allow, color=PRIMARY, lw=2.0, label="允许功率（占额定值的比例）")
    ax.axvline(t_rated, color=GREY, ls="--", lw=1.0)
    ax.axvline(t_zero, color=GREY, ls="--", lw=1.0)
    ax.text(t_rated, 292, "额定温度 70 °C", ha="center", fontsize=9, color="#555555")
    ax.text(t_zero, 292, "155 °C 归零", ha="right", fontsize=9, color="#555555")
    t_half = (t_rated + t_zero) / 2
    ax.plot([0, t_half, t_half], [50, 50, 0], color=GREY, ls=":", lw=1.0)
    ax.plot([t_half], [50], "o", color=PRIMARY, ms=5)
    ax.annotate("约 112 °C：只剩 125 mW", xy=(t_half, 50), xytext=(60, 66), ha="right", fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    for ma, watt, pct, color, dx, dy in ((60, "0.06 W", 24, GREEN, 10, 8), (50, "0.25 W", 100, ORANGE, 10, 10),
                                         (80, "0.64 W", 256, SECONDARY, 10, -4)):
        ax.plot([25], [pct], "o", color=color, ms=7, zorder=5)
        ax.annotate("%d mA：%s = %d%% 额定" % (ma, watt, pct), xy=(25, pct), xytext=(25 + dx, pct + dy),
                    fontsize=9, color=color, va="center",
                    arrowprops=dict(arrowstyle="->", color=color, lw=0.9))
    ax.set_xlim(0, 160)
    ax.set_ylim(-20, 310)
    ax.set_xticks([0, 25, 70, 112, 155])
    ax.set_xticklabels(["0", "25", "70", "112", "155"])
    ax.text(25, -13, "室温 25 °C", ha="center", fontsize=9, color="#555555")
    ax.set_xlabel("环境温度 (°C)")
    ax.set_ylabel("允许功率 / 额定功率 (%)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="center right")
    ax.set_title("同一只 1/4 W 电阻：温度越高，允许发热越少", fontsize=10)
    return save(fig, "1.5", "resistor-derating", output_dir)


def _resistance_temperature(output_dir: Path | None) -> Path:
    """电阻随温度的变化：金属缓慢线性上升，半导体热敏电阻指数下降。

    取值依据：金属按铜的电阻温度系数 α ≈ 0.004 /°C，R(T)/R(0 °C) = 1 + αT；
    半导体按 NTC 公式 R(T)/R(0 °C) = exp[B(1/T - 1/T0)]，B 取 3000 K，T 为开尔文温度。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    tc = np.linspace(0, 100, 300)
    metal = 1 + 0.004 * tc
    ntc = np.exp(3000 * (1 / (tc + 273.15) - 1 / 273.15))
    ax1.plot(tc, metal, color=PRIMARY, lw=2.0)
    ax1.plot([100], [metal[-1]], "o", color=PRIMARY, ms=6)
    ax1.annotate("100 °C 时只增大 %d%%" % round((metal[-1] - 1) * 100), xy=(100, metal[-1]), xytext=(-12, 14),
                 textcoords="offset points", ha="right", fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.set_ylim(0.9, 1.6)
    ax1.set_title("金属：温度升高，电阻缓慢增大", fontsize=10)
    ax2.plot(tc, ntc, color=SECONDARY, lw=2.0)
    ax2.plot([100], [ntc[-1]], "o", color=SECONDARY, ms=6)
    ax2.annotate("100 °C 时只剩 %d%%" % round(ntc[-1] * 100), xy=(100, ntc[-1]), xytext=(-10, 22),
                 textcoords="offset points", ha="right", fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_ylim(0, 2.8)
    ax2.set_title("半导体：温度升高，电阻迅速减小", fontsize=10)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 100)
        ax.set_xlabel("温度 (°C)")
        ax.set_ylabel("电阻相对 0 °C 的倍数")
        ax.grid(True, ls="--")
    return save(fig, "1.5", "resistance-temperature", output_dir)


def _led_current_limit(output_dir: Path | None) -> Path:
    """走一遍：5 V 电源经 150 Ω 电阻点亮 LED（2 V / 20 mA）。

    取值依据：正文“走一遍”数值。左图标各段电压：电阻承担 3 V、LED 承担 2 V，电流 20 mA，
    电阻发热 P = I²R = 60 mW；右图把回路上的电势画成阶梯，5 V = 3 V + 2 V。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.25, 1.0])

    def loop(d):
        d += elm.SourceV().at((0, 0)).up().length(1.2)
        d += elm.Label().at((-0.7, 0.6)).label("5 V", halign="right", fontsize=10)
        d += elm.Line().at((0, 1.2)).right().length(0.5)
        d += elm.Resistor().right().length(1.6).label("$R$ = 150 Ω\n60 mW", loc="bottom")
        d += elm.LED().right().length(1.2).label("LED\n2 V / 20 mA", loc="bottom")
        d += elm.Line().right().length(0.4)
        d += elm.Line().down().toy(0)
        d += elm.Line().left().tox(0)

    circuit(ax1, loop)
    ax1.annotate("", xy=(0.5, 2.5), xytext=(2.1, 2.5), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(1.3, 2.6, "电阻降 3 V", ha="center", va="bottom", fontsize=9, color=ORANGE)
    ax1.annotate("", xy=(2.1, 2.5), xytext=(3.3, 2.5), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(2.7, 2.6, "LED 降 2 V", ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax1.annotate("", xy=(1.0, 3.3), xytext=(2.8, 3.3), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax1.text(1.9, 3.42, "$I$ = 20 mA", ha="center", va="bottom", fontsize=9, color=PRIMARY)
    ax1.set_xlim(-0.9, 4.0)
    ax1.set_ylim(-1.0, 4.0)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("5 V 电源、150 Ω、LED 串成一个回路", fontsize=10)
    ax2.step([0, 1, 2, 3], [5, 2, 0, 0], where="post", color=PRIMARY, lw=2.0)
    for x in (0, 1, 2, 3):
        ax2.axvline(x, color=GREY, ls=":", lw=0.8)
    for y in (5, 2, 0):
        ax2.axhline(y, color=GREY, ls=":", lw=0.8)
        ax2.text(-0.08, y, "%d V" % y, ha="right", va="center", fontsize=9, color="#333333")
    ax2.annotate("", xy=(0.5, 2), xytext=(0.5, 5), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(0.58, 3.5, "电阻降 3 V", fontsize=9, color=ORANGE)
    ax2.annotate("", xy=(1.5, 0), xytext=(1.5, 2), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax2.text(1.58, 1.0, "LED 降 2 V", fontsize=9, color=SECONDARY)
    ax2.set_xlim(-0.7, 2.8)
    ax2.set_ylim(-1.2, 6.2)
    ax2.set_xticks([0.5, 1.5, 2.5], ["电源 +", "过电阻后", "过 LED 后"])
    ax2.set_yticks([])
    ax2.set_xlabel("沿回路的位置")
    ax2.set_ylabel("电势 (V)")
    ax2.set_title("5 V = 电阻 3 V + LED 2 V", fontsize=10)
    return save(fig, "1.5", "led-current-limit", output_dir)


def _rheostat_wiring(output_dir: Path | None) -> Path:
    """滑动变阻器的两种接法：限流接法与分压接法并排，标“一上一下”的接线柱。

    取值依据：示意图，不含数值。左图电流经滑片 P（上）流入、从接线柱 A（下）流出，再过负载，
    只有 AP 段接入；右图 A、B 两端接电源，负载接在滑片 P 与 A 之间，分得 AP 段的电压。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=4.2)

    def pot(d):
        p = elm.Potentiometer().at((2.4, 2.0)).down().length(2.0)
        d += p
        return p.absanchors

    def current_limit(d):
        d += elm.SourceV().at((0, 0)).up().length(1.5)
        d += elm.Label().at((-0.7, 0.75)).label("$U$", halign="right", fontsize=10)
        a = pot(d)
        d += elm.Line().at((0, 1.5)).right().length(0.6)
        d += elm.Switch().right().length(0.8).label("$S$", loc="bottom")
        d += elm.Line().right().tox(a["tap"][0])
        d += elm.Line().down().toy(a["tap"][1])
        d += elm.Line().at(a["end"]).down().length(0.8)
        d += elm.Lamp().left().length(1.2).label("负载", loc="bottom")
        d += elm.Line().left().tox(0)
        d += elm.Line().up().toy(0)
        d += elm.Label().at((a["tap"][0] + 0.15, a["tap"][1])).label("P（上）", fontsize=9, halign="left")
        d += elm.Label().at((a["end"][0] + 0.15, a["end"][1] - 0.12)).label("A（下）", fontsize=9, halign="left")
        d += elm.Label().at((a["start"][0] + 0.15, a["start"][1])).label("B（下，不接）", fontsize=9, halign="left")

    def voltage_divider(d):
        d += elm.SourceV().at((0, 0)).up().length(2.0)
        d += elm.Label().at((-0.7, 1.0)).label("$U$", halign="right", fontsize=10)
        a = pot(d)
        d += elm.Line().at((0, 2.0)).right().tox(a["start"][0])
        d += elm.Line().at((0, 0)).right().tox(a["end"][0])
        d += elm.Line().at(a["tap"]).right().length(1.0)
        d += elm.Lamp().down().length(1.0)
        d += elm.Label().at((a["tap"][0] + 1.0, -0.35)).label("负载", halign="center", fontsize=10)
        d += elm.Line().left().tox(a["end"][0])
        d += elm.Label().at((a["tap"][0] + 0.05, a["tap"][1] + 0.25)).label("P（上）", fontsize=9, halign="left")
        d += elm.Label().at((a["end"][0] + 0.15, a["end"][1] - 0.12)).label("A（下）", fontsize=9, halign="left")
        d += elm.Label().at((a["start"][0] + 0.15, a["start"][1])).label("B（下）", fontsize=9, halign="left")

    circuit(ax1, current_limit)
    circuit(ax2, voltage_divider)
    for ax, title, txt in (
        (ax1, "限流接法：变阻器与负载串联", "电流走 P $\\to$ AP 段 $\\to$ A，只有 AP 段接入\n（一上一下）"),
        (ax2, "分压接法：负载分得一部分电压", "负载并接在 P 与 A 之间\n分得 AP 段的电压"),
    ):
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - 1.4, hi)
        ax.set_aspect("equal", adjustable="box")
        ax.text(0.5, 0.02, txt, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#333333")
        ax.set_title(title, fontsize=10)
    return save(fig, "1.5", "rheostat-wiring", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _resistivity(output_dir),
        _iv_curves(output_dir),
        _voltmeter_loading(output_dir),
        _derating_curve(output_dir),
        _resistance_temperature(output_dir),
        _led_current_limit(output_dir),
        _rheostat_wiring(output_dir),
    ]
