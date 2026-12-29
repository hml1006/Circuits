"""1.11 恒定电流：电流的微观图像与电阻定律。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.11"]


def _current_micro(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

    fig, (ax_m, ax_r) = plt.subplots(1, 2, figsize=(9.4, 3.8))

    # 左：导体内的载流子定向漂移。
    ax_m.add_patch(
        Rectangle((0.0, 0.0), 6.0, 1.2, facecolor="#eef4fb", edgecolor=PRIMARY, lw=1.8)
    )
    ax_m.add_patch(
        Ellipse((0.0, 0.6), width=0.28, height=1.2, facecolor="#dbe9f8", edgecolor=PRIMARY, lw=1.4)
    )
    rng = np.random.default_rng(4)
    for _ in range(46):
        x = rng.uniform(0.25, 5.85)
        y = rng.uniform(0.12, 1.08)
        ax_m.plot(x, y, "o", color=SECONDARY, ms=4.2)
        ax_m.add_patch(
            FancyArrowPatch(
                (x, y), (x + 0.32, y), arrowstyle="->", color=SECONDARY, lw=0.7, mutation_scale=7
            )
        )
    ax_m.annotate(
        "",
        xy=(5.3, 1.42),
        xytext=(3.6, 1.42),
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.8),
    )
    ax_m.text(4.45, 1.5, r"漂移速度 $v$", color=ACCENT, ha="center", fontsize=10)
    ax_m.annotate(
        "",
        xy=(0.0, -0.18),
        xytext=(0.0, 1.2),
        arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
    )
    ax_m.text(-0.16, 0.55, "$S$", ha="right", va="center", fontsize=12)
    ax_m.text(6.0, -0.28, "载流子浓度 $n$，每个电荷 $e$", ha="right", fontsize=9)
    ax_m.text(3.0, -0.62, "$I = n e S v$", ha="center", fontsize=13, color=PRIMARY)
    ax_m.set_xlim(-0.55, 6.35)
    ax_m.set_ylim(-0.85, 1.75)
    ax_m.set_aspect("equal")
    ax_m.axis("off")
    ax_m.set_title("电流的微观图像：单位时间穿过截面的电荷")

    # 右：同材料、同长度下，截面积越大电阻越小。
    length = np.linspace(0.0, 100.0, 300)
    rho = 1.7e-8  # 铜，Ω·m
    for area, color, label in (
        (1.0e-6, PRIMARY, "1 mm²"),
        (2.0e-6, SECONDARY, "2 mm²"),
    ):
        ax_r.plot(length, rho * length / area, color=color, label=f"截面积 {label}")
    ax_r.annotate(
        "截面积加倍\n电阻减半",
        xy=(60.0, rho * 60.0 / 2.0e-6),
        xytext=(38.0, 1.35),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax_r.set_xlim(0, 100)
    ax_r.set_ylim(0, 2.0)
    ax_r.set_xlabel("导线长度 $L$ (m)")
    ax_r.set_ylabel("电阻 $R$ (Ω)")
    ax_r.set_title("铜导线：$R = \\rho L / S$")
    ax_r.grid(True, linestyle="--")
    ax_r.legend(loc="upper left", fontsize=9)

    fig.suptitle("微观看电流，宏观算电阻")
    fig.tight_layout()
    return save_svg(fig, "1.11", "current-micro-resistance", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.11）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, circuit, panel_grid, point, save


def _current_formation(output_dir: Path | None) -> Path:
    """电流的形成：导体两端有电势差，自由电子逆着电场漂移，规定电流方向与之相反。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=3.4)

    ax.add_patch(mp.Rectangle((0.6, 1.0), 6.0, 1.3, facecolor="#EEF4FB", edgecolor=PRIMARY, lw=1.6))
    ax.text(0.6, 2.55, "+", fontsize=17, color=SECONDARY, ha="center", va="center")
    ax.text(6.6, 2.55, "-", fontsize=20, color=PRIMARY, ha="center", va="center")
    ax.text(0.6, 0.72, "高电势", fontsize=8.5, ha="center", color=SECONDARY)
    ax.text(6.6, 0.72, "低电势", fontsize=8.5, ha="center", color=PRIMARY)
    # 电场方向（由高电势指向低电势）
    ax.annotate("", xy=(6.0, 2.05), xytext=(1.2, 2.05),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(3.6, 2.13, "电场方向", ha="center", fontsize=8.5, color=GREEN,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    # 自由电子逆电场漂移
    rng = np.random.default_rng(7)
    for _ in range(26):
        x = rng.uniform(1.1, 5.7)
        y = rng.uniform(1.12, 1.68)
        ax.plot(x, y, "o", color=SECONDARY, ms=3.6)
        ax.annotate("", xy=(x - 0.45, y), xytext=(x - 0.06, y),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.annotate("", xy=(5.1, 2.88), xytext=(2.1, 2.88),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.text(3.6, 3.0, "规定电流方向：正电荷移动方向（与电子相反）", ha="center", fontsize=9, color=PRIMARY)
    ax.text(3.6, 0.38, "导体两端有电势差 $\\to$ 内部产生电场 $\\to$ 自由电子定向移动形成电流",
            ha="center", fontsize=9, color="#333333")
    ax.text(3.6, -0.02, "每秒穿过截面的电荷量就是电流：$I = Q/t$", ha="center", fontsize=10, color=PRIMARY)
    ax.set_xlim(0.1, 7.1)
    ax.set_ylim(-0.25, 3.25)
    ax.axis("off")
    ax.set_title("电流的形成：电荷定向移动，方向约定为正电荷移动方向", fontsize=10)
    return save(fig, "1.11", "current-formation", output_dir)


def _resistance_law_factors(output_dir: Path | None) -> Path:
    """电阻定律的三因素：以同材料、同长度、同截面的导线为 1 倍基准。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    rows = [
        ("基准：长 $L$，截面积 $S$，材料 $\\rho$", 2.6, 0.55, "1 倍", PRIMARY),
        ("长度加倍：长 $2L$，截面积 $S$", 5.2, 0.55, "2 倍", SECONDARY),
        ("截面加倍：长 $L$，截面积 $2S$", 2.6, 0.78, "1/2 倍", GREEN),
        ("换高电阻率材料：$\\rho$ 加倍", 2.6, 0.55, "2 倍", ORANGE),
    ]
    for i, (label, length, thick, rtxt, color) in enumerate(rows):
        y = 3.4 - i * 1.15
        ax.add_patch(mp.Rectangle((0.4, y - thick / 2), length, thick, facecolor=color, alpha=0.28,
                                  edgecolor=color, lw=1.4))
        ax.text(0.4, y + 0.55, label, fontsize=8.8, color="#333333", va="bottom")
        ax.text(0.55 + length + 0.15, y, "电阻 = " + rtxt, fontsize=9.5, color=color, va="center")
    ax.text(3.6, -0.72, "长度越长电阻越大，截面越粗电阻越小，材料电阻率越大电阻越大",
            ha="center", fontsize=9, color="#333333")
    ax.text(3.6, -1.18, "$R = \\rho L / S$", ha="center", fontsize=13, color=PRIMARY)
    ax.set_xlim(0.2, 8.0)
    ax.set_ylim(-1.45, 4.35)
    ax.axis("off")
    ax.set_title("电阻定律：长度、截面、材料各管一个方向", fontsize=10)
    return save(fig, "1.11", "resistance-law-factors", output_dir)


def _resistivity_temperature(output_dir: Path | None) -> Path:
    """金属、半导体、超导体的电阻率随温度变化（归一化到室温值）。"""
    fig, axes = panel_grid(3, width=2.9, height=2.9)

    T = np.linspace(50, 500, 300)
    ax = axes[0]
    ax.plot(T, 1 + 0.0039 * (T - 300), color=PRIMARY, lw=1.8)
    ax.plot([300], [1.0], "o", color=PRIMARY, ms=5)
    ax.annotate("室温 300 K", xy=(300, 1.0), xytext=(130, 1.55), fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.text(350, 0.25, "温度升高\n电阻率增大", ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(50, 500)
    ax.set_ylim(0, 2.0)
    ax.set_xlabel("温度 T (K)")
    ax.set_ylabel("$\\rho / \\rho_{300}$")
    ax.set_title("金属：正温度系数", fontsize=10)
    ax.grid(True, ls="--")

    T2 = np.linspace(150, 500, 300)
    ax = axes[1]
    ax.plot(T2, (300 / T2) ** 2, color=SECONDARY, lw=1.8)
    ax.plot([300], [1.0], "o", color=SECONDARY, ms=5)
    ax.annotate("室温 300 K", xy=(300, 1.0), xytext=(345, 2.5), fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.text(390, 3.4, "温度升高\n电阻率显著减小", ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(150, 500)
    ax.set_ylim(0, 4.5)
    ax.set_xlabel("温度 T (K)")
    ax.set_ylabel("$\\rho / \\rho_{300}$")
    ax.set_title("半导体：负温度系数", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[2]
    Tc = 90.0
    ax.plot([0, Tc, Tc, 150], [0, 0, 1, 1], color=GREEN, lw=2.0)
    ax.axvline(Tc, color=GREY, ls="--", lw=1.0)
    ax.plot([Tc], [0], "o", color=GREEN, ms=5)
    ax.annotate("$T_c$ = 90 K", xy=(Tc, 0), xytext=(18, 0.52), fontsize=9, color="#333333",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax.text(112, 0.35, "电阻率\n突变为 0", ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 150)
    ax.set_ylim(0, 1.35)
    ax.set_xlabel("温度 T (K)")
    ax.set_ylabel("$\\rho / \\rho_{0}$")
    ax.set_title("超导体：低于 $T_c$ 突变为零", fontsize=10)
    ax.grid(True, ls="--")

    fig.suptitle("电阻率与温度：三类材料三种走势", fontsize=10)
    return save(fig, "1.11", "resistivity-temperature", output_dir)


def _internal_external_circuit(output_dir: Path | None) -> Path:
    """闭合电路分内、外两段：内电路含电动势 E 与内阻 r，外电路为负载 R。"""
    import matplotlib.patches as mp
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)

    def loop(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8)
        d += elm.Resistor().at((0, 1.8)).right().length(1.4).label("$r$", loc="top")
        d += elm.Line().at((1.4, 1.8)).to((2.4, 1.8))
        d += elm.Dot().at((2.4, 1.8))
        d += elm.Resistor().at((2.4, 1.8)).to((5.0, 1.8)).label("$R$", loc="top")
        d += elm.Dot().at((5.0, 1.8))
        d += elm.Line().at((5.0, 1.8)).to((5.8, 1.8))
        d += elm.Line().at((5.8, 1.8)).to((5.8, 0))
        d += elm.Line().at((5.8, 0)).to((0, 0))

    circuit(ax, loop)
    ax.add_patch(mp.Rectangle((-0.85, -0.35), 2.95, 2.95, fill=False, ls="--", ec=ORANGE, lw=1.3))
    ax.text(-0.55, 0.9, "$E$", ha="center", va="center", fontsize=12)
    ax.text(0.6, 2.78, "内电路（电源内部）", ha="center", fontsize=9, color=ORANGE)
    ax.text(3.75, 2.78, "外电路（负载）", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(2.3, 2.12), xytext=(1.55, 2.12),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(1.92, 2.24, "$I$", ha="center", fontsize=10, color=PRIMARY)
    ax.annotate("", xy=(5.0, 0.75), xytext=(2.4, 0.75),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(3.7, 0.42, "$U$：路端电压", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0.0, -0.75, "电动势 $E$ 在内电路把正电荷从负极搬到正极（升压）；内阻 $r$ 与外电阻 $R$ 分压（降压）",
            fontsize=8.8, color="#333333")
    ax.set_xlim(-1.2, 6.4)
    ax.set_ylim(-0.95, 3.3)
    ax.set_title("闭合电路：内电路（$E$ 与 $r$）与外电路（$R$）", fontsize=10)
    return save(fig, "1.11", "internal-external-circuit", output_dir)


def _terminal_voltage_ui(output_dir: Path | None) -> Path:
    """路端电压随电流下降：U=E-Ir，截距 E，斜率 -r；标开路、短路与算例工作点。"""
    E, r = 12.0, 0.5
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    I = np.linspace(0, 24, 300)
    ax.plot(I, E - r * I, color=PRIMARY, lw=2.0, label="$U = E - Ir$（E=12 V，r=0.5 Ω）")
    point(ax, 0, E, "开路：I=0，U=E=12 V", dx=10, dy=16, color=PRIMARY)
    point(ax, 24, 0, "短路：I=E/r=24 A，U=0", dx=-165, dy=20, color=SECONDARY)
    point(ax, 2, 11, "工作点：I=2 A，U=11 V", dx=22, dy=-32, color=ORANGE)
    ax.plot([10, 18, 18], [7, 7, 3], color=GREY, lw=1.0, ls="--")
    ax.text(14, 7.4, "斜率 = $-r$", ha="center", fontsize=9, color="#555555")
    ax.text(18.5, 4.2, "内阻越大，直线越陡", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 13.5)
    ax.set_xlabel("电流 I (A)")
    ax.set_ylabel("路端电压 U (V)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("路端电压随电流下降：截距是电动势，斜率是内阻的负值", fontsize=10)
    return save(fig, "1.11", "terminal-voltage-ui", output_dir)


def _emf_non_electrostatic(output_dir: Path | None) -> Path:
    """电动势：电源内部非静电力把正电荷从负极搬到正极，外电路电场力做功。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=8.0, height=3.9)

    # 电源内部（左）与外电路（右）
    ax.add_patch(mp.Rectangle((0.7, 1.0), 2.6, 2.6, facecolor="#FFF4E0", edgecolor=ORANGE,
                              lw=1.4, ls="--"))
    ax.text(2.0, 3.78, "电源内部", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(6.2, 3.78, "外电路", ha="center", fontsize=9.5, color=PRIMARY)

    # 导线回路
    ax.plot([3.3, 7.6], [3.4, 3.4], color="#333333", lw=1.6)
    ax.plot([7.6, 7.6], [3.4, 2.9], color="#333333", lw=1.6)
    ax.plot([7.6, 7.6], [2.2, 1.2], color="#333333", lw=1.6)
    ax.plot([7.6, 3.3], [1.2, 1.2], color="#333333", lw=1.6)
    ax.add_patch(mp.Rectangle((7.35, 2.2), 0.5, 0.7, facecolor="white", edgecolor="#333333", lw=1.4))
    ax.text(7.6, 2.55, "$R$", ha="center", va="center", fontsize=11)
    ax.text(8.05, 2.55, "负载", ha="left", va="center", fontsize=9, color="#333333")

    ax.text(3.08, 3.22, "+", fontsize=17, color=SECONDARY, ha="right", va="center")
    ax.text(3.08, 1.38, "-", fontsize=20, color=PRIMARY, ha="right", va="center")

    # 内部：非静电力把正电荷从负极搬到正极
    ax.annotate("", xy=(1.45, 3.2), xytext=(1.45, 1.4),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.2))
    ax.text(1.65, 2.3, "非静电力做功 $W$", ha="left", va="center", fontsize=9, color=ORANGE)
    ax.text(2.0, 0.62, "把正电荷从负极搬到正极，电荷获得能量", ha="center", fontsize=8.5, color="#333333")

    # 外电路：电场力做正功，电流从正极经负载回到负极
    ax.annotate("", xy=(5.9, 3.4), xytext=(4.2, 3.4),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.text(5.05, 3.56, "$I$", ha="center", fontsize=10, color=PRIMARY)
    ax.text(5.6, 2.35, "电场力做正功\n电能交给负载", ha="center", fontsize=8.8, color="#333333")

    ax.text(4.5, 0.28, "$E = W/q$：把 1 C 正电荷从负极搬到正极，非静电力做的功就是电动势",
            ha="center", fontsize=9.5, color=PRIMARY)
    ax.set_xlim(0.2, 9.0)
    ax.set_ylim(0, 4.15)
    ax.axis("off")
    ax.set_title("电动势：电源内部非静电力搬运电荷，外电路电场力做功", fontsize=10)
    return save(fig, "1.11", "emf-non-electrostatic", output_dir)


def _internal_resistance_drop(output_dir: Path | None) -> Path:
    """内阻分压：1.5 V 电池带 5 Ω 负载，新电池 r=0.1 Ω 与旧电池 r=1.0 Ω 对比。"""
    E, R = 1.5, 5.0
    fig, (ax,) = panel_grid(1, width=7.2, height=3.0)
    for i, r in enumerate((0.1, 1.0)):
        I = E / (R + r)
        U = E - I * r
        y = 1.0 - i
        ax.barh(y, U, height=0.5, color=PRIMARY, alpha=0.78, label="路端电压 U" if i == 0 else None)
        ax.barh(y, I * r, left=U, height=0.5, color=ORANGE, alpha=0.9, label="内阻压降 Ir" if i == 0 else None)
        ax.text(U / 2, y, "U = %.2f V" % U, ha="center", va="center", fontsize=9, color="white")
        ax.text(E + 0.04, y, "Ir = %.2f V" % (I * r), ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax.axvline(E, color=GREY, ls=":", lw=1.0)
    ax.text(E, 1.62, "电动势 E = 1.5 V", ha="right", fontsize=9, color="#555555")
    ax.set_yticks([1.0, 0.0], ["新电池  r = 0.1 Ω", "旧电池  r = 1.0 Ω"])
    ax.set_xlim(0, 2.2)
    ax.set_ylim(-0.5, 1.85)
    ax.set_xlabel("电压 (V)")
    ax.grid(True, axis="x", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("内阻越大，带同一负载（R = 5 Ω）时掉压越多", fontsize=10)
    return save(fig, "1.11", "internal-resistance-drop", output_dir)


def _battery_load_example(output_dir: Path | None) -> Path:
    """算一遍：E=12 V、r=0.5 Ω、R=5.5 Ω，I=2 A、U=11 V、P出=22 W、η 约 91.7%。"""
    import matplotlib.patches as mp
    import schemdraw.elements as elm

    fig, (ax, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.25, 1.0])

    def load(d):
        d += elm.SourceV().at((0, 0)).up().length(1.8)
        d += elm.Resistor().at((0, 1.8)).right().length(1.4).label("$r$=0.5 Ω", loc="top")
        d += elm.Line().at((1.4, 1.8)).to((2.2, 1.8))
        d += elm.Dot().at((2.2, 1.8))
        d += elm.Resistor().at((2.2, 1.8)).to((5.0, 1.8)).label("$R$=5.5 Ω", loc="top")
        d += elm.Dot().at((5.0, 1.8))
        d += elm.Line().at((5.0, 1.8)).to((5.8, 1.8))
        d += elm.Line().at((5.8, 1.8)).to((5.8, 0))
        d += elm.Line().at((5.8, 0)).to((0, 0))

    circuit(ax, load)
    ax.add_patch(mp.Rectangle((-1.45, -0.35), 3.5, 2.95, fill=False, ls="--", ec=ORANGE, lw=1.2))
    ax.text(-0.95, 0.9, "$E$=12 V", ha="center", va="center", fontsize=9)
    ax.text(0.55, 2.72, "内电路", ha="center", fontsize=9, color=ORANGE)
    ax.annotate("", xy=(3.4, 0.32), xytext=(4.6, 0.32),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(4.05, 0.5, "$I$ = 2 A", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(5.0, 0.85), xytext=(2.2, 0.85),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(3.6, 1.0, "$U$ = 11 V", ha="center", fontsize=9, color=SECONDARY)
    ax.set_xlim(-1.8, 6.3)
    ax.set_ylim(-0.7, 3.4)
    ax.set_title("电路：12 V 电源带 5.5 Ω 负载", fontsize=10)

    ax2.barh(1.0, 91.7, height=0.42, color=PRIMARY, alpha=0.8)
    ax2.barh(1.0, 8.3, left=91.7, height=0.42, color=ORANGE, alpha=0.9)
    ax2.text(45, 1.0, "U = 11 V（91.7%）", ha="center", va="center", fontsize=9, color="white")
    ax2.text(102, 1.0, "Ir = 1 V", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax2.barh(0.15, 91.7, height=0.42, color=PRIMARY, alpha=0.8)
    ax2.barh(0.15, 8.3, left=91.7, height=0.42, color=ORANGE, alpha=0.9)
    ax2.text(45, 0.15, "P出 = 22 W（91.7%）", ha="center", va="center", fontsize=9, color="white")
    ax2.text(102, 0.15, "P内 = 2 W", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax2.set_yticks([1.0, 0.15], ["电压", "功率"])
    ax2.set_xlim(0, 128)
    ax2.set_xticks([0, 20, 40, 60, 80, 100])
    ax2.set_ylim(-0.15, 1.55)
    ax2.set_xlabel("占比 (%)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("效率 η = 91.7%：九成输出、一成内耗", fontsize=10)
    return save(fig, "1.11", "battery-load-example", output_dir)


def _internal_power_loss(output_dir: Path | None) -> Path:
    """内阻消耗功率 P=I^2 r：E=12 V、r=0.5 Ω，随电流平方增长，短路时全部变热。"""
    r = 0.5
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    I = np.linspace(0, 24, 300)
    P = I ** 2 * r
    ax.plot(I, P, color=SECONDARY, lw=2.0, label="$P = I^2 r$（r = 0.5 Ω）")
    ax.fill_between(I, 0, P, color=SECONDARY, alpha=0.08, lw=0)
    point(ax, 2, 4 * r, "正常工作：I=2 A，内耗 2 W", dx=12, dy=62, color=PRIMARY)
    point(ax, 24, 24 ** 2 * r, "短路：I=24 A，288 W 全变成热", dx=-170, dy=-14, color=SECONDARY)
    ax.axvline(24, color=GREY, ls=":", lw=1.0)
    ax.set_xlim(0, 25)
    ax.set_ylim(0, 330)
    ax.set_xlabel("电流 I (A)")
    ax.set_ylabel("内阻消耗的功率 (W)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("内阻的功率：随电流平方增长，短路时最危险", fontsize=10)
    return save(fig, "1.11", "internal-power-loss", output_dir)


def _power_efficiency_vs_load(output_dir: Path | None) -> Path:
    """输出功率与效率随负载比 R/r 的变化：R=r 时 P 最大（72 W），但 η 只有 50%。"""
    E, r = 12.0, 0.5
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    x = np.linspace(0.02, 6, 400)
    P = E ** 2 / r * x / (1 + x) ** 2
    eta = x / (1 + x) * 100
    ax.plot(x, P, color=PRIMARY, lw=2.0, label="输出功率 $P$（左轴）")
    ax2 = ax.twinx()
    ax2.plot(x, eta, color=SECONDARY, lw=2.0, label="效率 η（右轴）")
    ax.axvline(1.0, color=GREY, ls="--", lw=1.0)
    ax.plot([1], [72], "o", color=PRIMARY, ms=6)
    ax2.plot([1], [50], "o", color=SECONDARY, ms=6)
    ax.annotate("$R=r$：P 最大 72 W", xy=(1, 72), xytext=(0.25, 79), fontsize=9, color="#333333",
                arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.annotate("η 只有 50%", xy=(1, 50), xytext=(1.25, 40), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("R 越大：效率越接近 100%\n输出功率越小", xy=(5.6, E ** 2 / r * 5.6 / 6.6 ** 2), xytext=(2.9, 25),
                fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 85)
    ax2.set_ylim(0, 105)
    ax.set_xlabel("负载与内阻之比 R/r")
    ax.set_ylabel("输出功率 (W)")
    ax2.set_ylabel("效率 η (%)")
    ax.grid(True, ls="--")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("最大输出功率与效率：$R=r$ 时功率最大，效率只有一半", fontsize=10)
    return save(fig, "1.11", "power-efficiency-vs-load", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _current_micro(output_dir),
        _current_formation(output_dir),
        _resistance_law_factors(output_dir),
        _resistivity_temperature(output_dir),
        _internal_external_circuit(output_dir),
        _terminal_voltage_ui(output_dir),
        _emf_non_electrostatic(output_dir),
        _internal_resistance_drop(output_dir),
        _battery_load_example(output_dir),
        _internal_power_loss(output_dir),
        _power_efficiency_vs_load(output_dir),
    ]
