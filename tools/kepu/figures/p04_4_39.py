"""4.39 热管理与可靠性：结到环境热阻网络与结温预算。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.39"]


def _thermal_network(output_dir: Path | None) -> Path:
    """结—壳—散热器—环境的热阻串联网络。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(9.6, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")

    nodes = [
        (1.0, "结温\n$T_j$", "#FDECEA", "#B03A2E"),
        (3.8, "壳温\n$T_c$", "#EAF2F8", "#0072B2"),
        (6.6, "散热器\n$T_s$", "#E8F5EE", "#009E73"),
        (9.4, "环境\n$T_a$", "#F4F6F7", "#555555"),
    ]
    for x, label, face, edge in nodes:
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.75, 1.75), 1.5, 1.1,
                boxstyle="round,pad=0.03,rounding_size=0.12",
                facecolor=face, edgecolor=edge, linewidth=1.4,
            )
        )
        ax.text(x, 2.3, label, ha="center", va="center", fontsize=10)

    links = [
        (1.75, 3.05, "$R_{th(j-c)}$\n0.1～5 °C/W", PRIMARY),
        (4.55, 5.85, "$R_{th(c-s)}$\nTIM 0.1～1", ACCENT),
        (7.35, 8.65, "$R_{th(s-a)}$\n0.5～20", SECONDARY),
    ]
    for x0, x1, label, color in links:
        ax.add_patch(
            FancyArrowPatch(
                (x0, 2.3), (x1, 2.3),
                arrowstyle="<|-|>", mutation_scale=12, linewidth=1.4, color=color,
            )
        )
        ax.text((x0 + x1) / 2, 2.55, label, ha="center", va="bottom", fontsize=8.5, color=color)

    ax.annotate(
        "热流 $P$（W）→",
        xy=(10.7, 1.35), xytext=(1.0, 1.35),
        fontsize=9.5, color=OKABE_ITO["orange"],
        arrowprops={"arrowstyle": "->", "color": OKABE_ITO["orange"], "lw": 1.3},
    )
    ax.text(
        6.0, 0.55,
        "$T_j = T_a + P\\,(R_{th(j-c)} + R_{th(c-s)} + R_{th(s-a)})$",
        ha="center", fontsize=11.5,
    )
    ax.text(6.0, 4.55, "热阻串联：热量像电流，温差像电压", ha="center", fontsize=12)
    fig.tight_layout()
    return save_svg(fig, "4.39", "thermal-resistance-network", output_dir)


def _junction_budget(output_dir: Path | None) -> Path:
    """不同总热阻下，结温随功耗上升；125 °C 为常见上限。"""
    plt = setup_matplotlib()

    power = np.linspace(0, 500, 500)
    ambient = 40.0
    limit = 125.0

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    for rth, color, label in (
        (0.15, ACCENT, "$R_{th}=0.15$ °C/W"),
        (0.25, PRIMARY, "$R_{th}=0.25$ °C/W"),
        (0.35, SECONDARY, "$R_{th}=0.35$ °C/W"),
    ):
        ax.plot(power, ambient + power * rth, color=color, label=label)

    ax.axhline(limit, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.2)
    ax.text(8, limit + 3, "常见上限 $T_j=125$ °C", fontsize=9, color="#555555")

    p_example = 250.0
    ax.plot([p_example], [ambient + p_example * 0.25], "o", color=PRIMARY, markersize=6)
    ax.annotate(
        f"250 W, 0.25 °C/W\n$T_j={ambient + p_example * 0.25:.1f}$ °C",
        xy=(p_example, ambient + p_example * 0.25),
        xytext=(265, 70), fontsize=9, color=PRIMARY,
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0},
    )

    ax.set_xlabel("芯片功耗 $P$ (W)")
    ax.set_ylabel("结温 $T_j$ (°C)")
    ax.set_title("热阻每降 0.1 °C/W，500 W 时结温就降 50 °C")
    ax.set_xlim(0, 500)
    ax.set_ylim(30, 230)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    return save_svg(fig, "4.39", "junction-temperature-budget", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.39）：公式配图、机理剖面与流程图
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, flow_nodes, panel_grid, save  # noqa: E402


def _thermal_electric_analogy(output_dir: Path | None) -> Path:
    """热-电类比：三级热阻串联对应三级电阻，温度折线对应电压折线。

    数值依据：P=100 W，A=1 cm^2；Si 100 um (k=150)、TIM 50 um (k=5)、Cu 2 mm (k=400)，
    三层温降 0.67 / 10 / 5 °C，合计 15.67 °C，与 R_th = L/(kA) 一致。
    """
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9, width_ratios=[1.0, 1.15])

    def zigzag(ax, x0, x1, y, color, amp=0.16):
        lead = 0.16
        xa, xb = x0 + lead, x1 - lead
        n = 6
        xs, ys = [x0, xa], [y, y]
        for i in range(n):
            xs.append(xa + (xb - xa) * (i + 0.5) / n)
            ys.append(y + (amp if i % 2 == 0 else -amp))
        xs += [xb, x1]
        ys += [y, y]
        ax.plot(xs, ys, color=color, lw=1.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    xs = [0.7, 3.4, 6.0, 9.2]

    # 热路（上）
    for x in xs:
        ax1.plot([x], [4.6], "o", color=PRIMARY, ms=5)
    for x, lab in zip(xs, ["$T_j$", "$T_1$", "$T_2$", "$T_a$"]):
        ax1.text(x, 4.95, lab, ha="center", fontsize=10, color=PRIMARY)
    for (x0, x1), lab in zip(zip(xs[:-1], xs[1:]), ["$R_{th1}$", "$R_{th2}$", "$R_{th3}$"]):
        zigzag(ax1, x0 + 0.1, x1 - 0.1, 4.6, PRIMARY)
        ax1.text((x0 + x1) / 2, 4.25, lab, ha="center", fontsize=9, color=PRIMARY)
    ax1.annotate("", xy=(9.9, 4.6), xytext=(0.1, 4.6),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(0.1, 5.55, "热路：热流 $P$（W）", fontsize=9.5, color=ORANGE)

    # 电路（下）
    for x in xs:
        ax1.plot([x], [1.4], "o", color=SECONDARY, ms=5)
    for x, lab in zip(xs, ["$V_j$", "$V_1$", "$V_2$", "0"]):
        ax1.text(x, 1.75, lab, ha="center", fontsize=10, color=SECONDARY)
    for (x0, x1), lab in zip(zip(xs[:-1], xs[1:]), ["$R_1$", "$R_2$", "$R_3$"]):
        zigzag(ax1, x0 + 0.1, x1 - 0.1, 1.4, SECONDARY)
        ax1.text((x0 + x1) / 2, 1.05, lab, ha="center", fontsize=9, color=SECONDARY)
    ax1.annotate("", xy=(9.9, 1.4), xytext=(0.1, 1.4),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(0.1, 2.35, "电路：电流 $I$（A）", fontsize=9.5, color=ORANGE)

    ax1.text(5.0, 3.18, "热流 $P$ 对应电流 $I$    温差 $\\Delta T$ 对应电压 $V$",
             ha="center", fontsize=9.5, color="#333333")
    ax1.text(5.0, 2.80, "热阻 $R_{th}$ 对应电阻 $R$    每段温降 $P R$ 对应每段压降 $I R$",
             ha="center", fontsize=9.5, color="#333333")
    ax1.set_title("热路与电路一一对应（串联相加）", fontsize=10)

    # 右图：多层温度分布
    t_j = 100.0
    drops = [0.67, 10.0, 5.0]
    widths = [2.0, 2.0, 4.0]
    edges_x = [0, 2, 4, 8]
    temps = [t_j]
    for d in drops:
        temps.append(temps[-1] - d)
    colors = ["#EAF2F8", "#FDEBD0", "#F4F6F7"]
    labels = ["Si\n100 $\\mu$m, k=150\n降 0.7 °C",
              "TIM\n50 $\\mu$m, k=5\n降 10 °C",
              "Cu\n2 mm, k=400\n降 5 °C"]
    for i in range(3):
        ax2.add_patch(mp.Rectangle((edges_x[i], 78), widths[i], 25,
                                   facecolor=colors[i], edgecolor="none"))
        ax2.text((edges_x[i] + edges_x[i + 1]) / 2, 79.2, labels[i],
                 ha="center", va="bottom", fontsize=7.8, color="#333333")
    ax2.plot(edges_x, temps, color=PRIMARY, lw=2.4, label="温度 $T(x)$")
    ax2.plot(edges_x, temps, color=ORANGE, lw=1.6, ls="--", label="等效电压 $V(x)$（与温度线重合）")
    ax2.text(0.15, 100.7, "$T_j$ = 100 °C", fontsize=9, color=PRIMARY)
    ax2.annotate(f"$T_a$ = {temps[-1]:.1f} °C", xy=(8, temps[-1]), xytext=(-16, 14),
                 textcoords="offset points", fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.15, 102.6, "总温差 $\\Delta T = P \\cdot R_{th,total}$ = 15.7 °C（P=100 W, A=1 cm$^2$）",
             ha="left", fontsize=8.2, color="#333333")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(78, 104.5)
    ax2.set_xticks([])
    ax2.set_ylabel("温度 (°C)")
    ax2.grid(True, axis="y", ls="--")
    ax2.legend(loc="center right", frameon=False, fontsize=7.2)
    ax2.set_title("多层结构的温度分布 $T(x)$：越难导热，折线越陡", fontsize=10)
    return save(fig, "4.39", "thermal-electric-analogy", output_dir)


def _tim_microgap(output_dir: Path | None) -> Path:
    """TIM 填充微观空隙：无 TIM 时空气隙热阻大，有 TIM 后降为 t/(kA)。

    数值依据：A=1 cm^2；20 um 空气 (k=0.026) 热阻 7.7 °C/W；
    100 um 导热膏 (k=5) 热阻 0.2 °C/W，均按 R = L/(kA) 计算。
    """
    fig, axes = panel_grid(2, width=4.4, height=3.7)
    x = np.linspace(0.5, 5.5, 300)
    chip_top = 1.45 + 0.07 * np.sin(2 * np.pi * (x - 0.5) * 3.0) + 0.035 * np.sin(2 * np.pi * (x - 0.5) * 7.1)
    sink_bot = 2.25 + 0.07 * np.sin(2 * np.pi * (x - 0.5) * 3.0 + 1.3) + 0.035 * np.sin(2 * np.pi * (x - 0.5) * 6.3)

    for ax, with_tim, title in (
        (axes[0], False, "无 TIM：粗糙面之间只剩空气"),
        (axes[1], True, "有 TIM：空隙被填满，热阻大降"),
    ):
        ax.fill_between(x, 0.15, chip_top, color="#EAF2F8", edgecolor=PRIMARY, lw=1.0)
        ax.fill_between(x, sink_bot, 3.65, color="#F2F2F2", edgecolor="#555555", lw=1.0)
        ax.text(3.4, 0.75, "芯片（发热面）", ha="center", fontsize=9.5, color=PRIMARY)
        ax.text(3.6, 3.05, "散热器", ha="center", fontsize=9.5, color="#333333")
        if with_tim:
            ax.fill_between(x, chip_top, sink_bot, color=ORANGE, alpha=0.55, lw=0)
            ax.annotate("", xy=(4.1, sink_bot[210]), xytext=(4.1, chip_top[210]),
                        arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
            ax.text(4.25, 1.85, "BLT\n$t_{BLT}$\n50~100 $\\mu$m", fontsize=8.2, va="center")
            ax.text(1.1, 1.85, "TIM\n$k$=3~8\nW/(m·K)", ha="center", va="center", fontsize=8.2, color="#333333")
            ax.text(3.0, -0.35, "$R_{TIM}=\\dfrac{t_{BLT}}{k_{TIM} A}$\n"
                               "100 $\\mu$m, k=5, A=1 cm$^2$ 时约 0.2 °C/W",
                    ha="center", va="top", fontsize=8.5)
        else:
            ax.fill_between(x, chip_top, sink_bot, color="#FFF7DC", lw=0)
            ax.annotate("空气间隙\n$k$=0.026 W/(m·K)", xy=(3.3, 1.85), xytext=(0.85, 3.05),
                        fontsize=8.5, color="#8a6d00",
                        arrowprops=dict(arrowstyle="->", color="#8a6d00", lw=0.9))
            ax.text(3.0, -0.35, "粗糙表面只有点接触，其余是空气\n"
                               "20 $\\mu$m 空气隙约 7.7 °C/W（A=1 cm$^2$）",
                    ha="center", va="top", fontsize=8.5)
        ax.annotate("", xy=(2.2, 3.4), xytext=(2.2, 0.5),
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
        ax.text(2.32, 2.32, "热流", fontsize=8.5, color=SECONDARY)
        ax.set_xlim(0.2, 5.8)
        ax.set_ylim(-1.05, 3.85)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    return save(fig, "4.39", "tim-microgap", output_dir)


def _chip_level_cooling(output_dir: Path | None) -> Path:
    """芯片级散热两板斧：热通孔阵列（左）与微通道液冷（右）。

    数值依据：热通孔 L=1 mm, r=0.15 mm, N=100, k_Cu=400 -> R=0.35 °C/W；
    微通道 A=1 cm^2, h=2e4 W/(m^2 K), t_Si=100 um, k_Si=150 -> 0.5 + 0.007 = 0.51 °C/W。
    """
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)

    # 左：热通孔阵列
    ax1.add_patch(mp.Rectangle((0.5, 3.1), 5.0, 0.55, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax1.text(3.7, 3.37, "芯片（发热）", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax1.add_patch(mp.Rectangle((0.5, 1.0), 5.0, 2.1, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    ax1.text(4.6, 2.75, "基板 / PCB", ha="center", va="center", fontsize=9, color="#1b6b4f",
             bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=2))
    ax1.add_patch(mp.Rectangle((0.5, 0.6), 5.0, 0.4, facecolor=ORANGE, alpha=0.65, edgecolor="#8a6d00", lw=0.9))
    ax1.text(3.0, 0.8, "背面铜平面（散热）", ha="center", va="center", fontsize=8.5)
    for xc in np.linspace(0.9, 5.1, 9):
        ax1.add_patch(mp.Rectangle((xc - 0.09, 1.0), 0.18, 2.1, facecolor=ORANGE, edgecolor="#8a6d00", lw=0.5))
    ax1.annotate("", xy=(1.35, 0.75), xytext=(1.35, 3.5),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax1.text(1.47, 3.42, "热流向下", fontsize=8, color=SECONDARY)
    ax1.annotate("热通孔：直径 0.3 mm\n间距 1.0~1.2 mm，N 数十到数百",
                 xy=(4.35, 2.0), xytext=(2.55, 1.45), fontsize=8,
                 bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=2),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax1.text(3.0, -0.15, "$R_{th,via}=\\dfrac{L}{k_{Cu}\\,\\pi r^2 N}$\n"
                        "L=1 mm, r=0.15 mm, N=100 时约 0.35 °C/W",
             ha="center", va="top", fontsize=8.5)
    ax1.set_xlim(0.2, 5.8)
    ax1.set_ylim(-0.95, 3.85)
    ax1.axis("off")
    ax1.set_title("热通孔阵列：把热从芯片引到背面", fontsize=10)

    # 右：微通道液冷
    ax2.add_patch(mp.Rectangle((0.5, 1.0), 5.0, 0.9, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax2.text(3.0, 1.45, "硅芯片（背面朝上）", ha="center", va="center", fontsize=9, color=PRIMARY)
    n_ch = 5
    fin_w = 0.28
    pitch = 5.0 / n_ch
    for i in range(n_ch):
        x0 = 0.5 + i * pitch
        ax2.add_patch(mp.Rectangle((x0, 1.9), fin_w, 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.8))
        xc0, xc1 = x0 + fin_w, x0 + pitch
        ax2.add_patch(mp.Rectangle((xc0, 1.9), xc1 - xc0, 0.85, facecolor="#D6ECF7", edgecolor=SKY, lw=0.6))
        ax2.annotate("", xy=(xc1 - 0.12, 2.32), xytext=(xc0 + 0.12, 2.32),
                     arrowprops=dict(arrowstyle="->", color=SKY, lw=1.3))
    ax2.text(3.0, 2.98, "冷却液（去离子水）从左向右流过微通道",
             ha="center", fontsize=8.5, color="#1f6f9c")
    ax2.text(3.0, 0.55, "通道宽 50~200 $\\mu$m，深 200~500 $\\mu$m\n"
                        "$h$ 可达 $10^4$~$10^5$ W/(m$^2$·K)，散热能力 > 1 kW/cm$^2$",
             ha="center", va="center", fontsize=8.0)
    ax2.text(3.0, -0.35, "$R_{th,micro}=\\dfrac{1}{h_{micro} A}+\\dfrac{t_{Si}}{k_{Si} A}$\n"
                        "A=1 cm$^2$, h=2$\\times10^4$ 时 0.5+0.007 约 0.51 °C/W",
             ha="center", va="top", fontsize=8.5)
    ax2.set_xlim(0.2, 5.8)
    ax2.set_ylim(-1.05, 3.4)
    ax2.axis("off")
    ax2.set_title("微通道液冷：冷却液贴着芯片背面", fontsize=10)
    return save(fig, "4.39", "chip-level-cooling", output_dir)


def _vapor_chamber_loop(output_dir: Path | None) -> Path:
    """均热板剖面：蒸发段、蒸汽段、冷凝段、毛细回流段。

    数值依据：正文给出等效热导率 5000~20000 W/(m·K)，为铜的 10~50 倍。
    """
    import matplotlib.patches as mp
    from matplotlib.patches import FancyArrowPatch

    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    ax.set_xlim(0, 13)
    ax.set_ylim(-1.3, 5.4)
    ax.axis("off")

    ax.add_patch(mp.FancyBboxPatch((0.6, 0.6), 9.0, 4.0, boxstyle="round,pad=0.02,rounding_size=0.25",
                                   facecolor="#F7F9FA", edgecolor="#333333", lw=1.4))
    wick_kw = dict(facecolor="#FDEBD0", edgecolor="#C98A2B", hatch="///", lw=0.7)
    ax.add_patch(mp.Rectangle((0.85, 0.85), 8.5, 0.38, **wick_kw))
    ax.add_patch(mp.Rectangle((0.85, 3.97), 8.5, 0.38, **wick_kw))
    ax.add_patch(mp.Rectangle((0.85, 1.23), 0.38, 2.74, **wick_kw))
    ax.add_patch(mp.Rectangle((8.97, 1.23), 0.38, 2.74, **wick_kw))
    ax.text(3.2, 1.04, "毛细吸液芯（沿内壁铺开）", ha="center", va="center", fontsize=7.8,
            color="#8a5a12", bbox=dict(facecolor="#FDEBD0", alpha=0.9, edgecolor="none", pad=1.5))

    ax.add_patch(mp.Rectangle((4.3, -0.75), 1.6, 0.75, facecolor="#FDECEA", edgecolor=SECONDARY, lw=1.2))
    ax.text(5.1, -0.38, "芯片 250 W", ha="center", va="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(5.1, 1.3), xytext=(5.1, -0.05),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))

    ax.text(5.1, 1.52, "蒸发段：工质吸热汽化", ha="center", fontsize=8.8, color=SECONDARY)

    for (x1, y1, rad) in ((2.5, 3.55, 0.25), (7.7, 3.55, -0.25), (5.1, 3.75, 0.0)):
        ax.add_patch(FancyArrowPatch((5.1, 1.85), (x1, y1), connectionstyle=f"arc3,rad={rad}",
                                     arrowstyle="-|>", mutation_scale=12, color=PRIMARY, lw=1.3, ls="--"))
    ax.text(5.1, 2.75, "蒸汽段：蒸汽扩散到整个腔体", ha="center", fontsize=8.8, color=PRIMARY,
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=2))

    for xd in (1.7, 2.8, 3.9, 5.1, 6.3, 7.4, 8.5):
        ax.add_patch(mp.Circle((xd, 3.88), 0.09, facecolor=SKY, edgecolor="none"))
    ax.annotate("冷凝段：蒸汽放热液化", xy=(5.1, 4.1), xytext=(5.1, 4.85),
                ha="center", fontsize=8.8, color="#1f6f9c",
                arrowprops=dict(arrowstyle="->", color="#1f6f9c", lw=0.9))

    ax.add_patch(FancyArrowPatch((1.04, 3.7), (1.04, 1.55), arrowstyle="-|>", mutation_scale=12,
                                 color=GREEN, lw=1.4))
    ax.add_patch(FancyArrowPatch((9.16, 3.7), (9.16, 1.55), arrowstyle="-|>", mutation_scale=12,
                                 color=GREEN, lw=1.4))
    ax.text(1.65, 1.55, "回流段：毛细结构送回液体", ha="left", va="center", fontsize=8.2, color="#1b6b4f")

    ax.add_patch(mp.FancyBboxPatch((10.1, 1.25), 2.75, 2.55, boxstyle="round,pad=0.05,rounding_size=0.12",
                                   facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax.text(11.48, 3.35, "等效热导率", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(11.48, 2.65, "$k_{eff}=\\dfrac{Q L}{A \\Delta T}$", ha="center", fontsize=9.5)
    ax.text(11.48, 1.82, "约 5000~20000\nW/(m·K)\n是铜的 10~50 倍", ha="center", va="center", fontsize=8.0)
    ax.set_title("均热板：蒸发 - 扩散 - 冷凝 - 毛细回流四段循环", fontsize=10.5)
    return save(fig, "4.39", "vapor-chamber-loop", output_dir)


def _hotspot_map(output_dir: Path | None) -> Path:
    """芯片表面温度分布：局部热点比平均值高 20 多摄氏度。

    取值依据：平均约 81 °C，热点约 107 °C，温差约 26 °C，落在正文 5~30 °C 的典型范围。
    """
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    nx, ny = 160, 96
    xs = np.linspace(0, 10, nx)
    ys = np.linspace(0, 6, ny)
    X, Y = np.meshgrid(xs, ys)
    T = 80.0 + 27.0 * np.exp(-(((X - 3.2) / 0.85) ** 2 + ((Y - 3.7) / 0.65) ** 2))
    T += 6.0 * np.exp(-(((X - 7.6) / 1.1) ** 2 + ((Y - 2.0) / 0.9) ** 2))
    t_avg = float(T.mean())
    t_hot = float(T.max())
    im = ax.imshow(T, extent=(0, 10, 0, 6), origin="lower", cmap="inferno", aspect="auto")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cbar.set_label("温度 (°C)")
    ax.plot([3.2], [3.7], marker="+", color="black", ms=12, mew=2.0)
    ax.annotate(f"热点 $T_{{hotspot}}$ = {t_hot:.1f} °C\n（ALU 局部功耗密度高）",
                xy=(3.2, 3.7), xytext=(4.9, 4.7), fontsize=8.8, color="black",
                bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=2.5),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.1))
    ax.annotate(f"平均 $T_{{avg}}$ = {t_avg:.1f} °C",
                xy=(6.0, 1.0), xytext=(4.9, 0.35), fontsize=8.8, color="black",
                bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=2.5))
    ax.text(0.25, 5.42,
            f"$T_{{hotspot}} = T_{{avg}} + \\Delta T_{{hotspot}}$，"
            f"$\\Delta T_{{hotspot}}$ = {t_hot - t_avg:.1f} °C（典型 5~30 °C）",
            fontsize=8.6, color="black",
            bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=3))
    ax.set_xlabel("芯片横向位置 (mm)")
    ax.set_ylabel("芯片纵向位置 (mm)")
    ax.set_title("芯片表面温度分布（俯视）：失效常从热点开始", fontsize=10)
    return save(fig, "4.39", "hotspot-map", output_dir)


def _electro_thermal_loop(output_dir: Path | None) -> Path:
    """热-电协同仿真闭环：电仿真 -> 热仿真 -> 未收敛则更新电模型参数再迭代。"""
    nodes = flow_nodes([
        ("e", "电仿真\n给定温度分布，算出\n功耗分布 P(x,y,z)", "start"),
        ("t", "热仿真\n给定功耗分布，算出\n温度分布 T(x,y,z)", "box"),
        ("d", "相邻两次迭代\n最大温差 < 1 °C？", "decision"),
        ("u", "更新电模型参数\n迁移率、阈值电压、电阻、漏电\n都随温度改变", "box"),
        ("out", "收敛输出\n温度场与功耗分布", "end"),
    ])
    edges = [
        ("e", "t", "功耗 P"),
        ("t", "d", "温度 T"),
        ("d", "out", "是"),
        ("d", "u", "否"),
        ("u", "e", "按新温度重算"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"ranksep": "0.55", "nodesep": "0.45",
                     "label": "热-电协同仿真：电算热、热回头改电，迭代到收敛",
                     "labelloc": "t", "fontsize": "13", "fontname": "WenQuanYi Zen Hei"},
    )
    return save_dot(dot, "4.39", "electro-thermal-loop", output_dir)


def _cte_mismatch(output_dir: Path | None) -> Path:
    """CTE 失配：升温后有机基板比硅芯片伸长得更多，边角焊点被剪切。

    数值依据：Δα=(17-2.6) ppm/°C，ΔT=100 °C -> Δα·ΔT=1.44e-3；图中变形已夸大。
    """
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8)

    def draw(ax, sub_w, bump_bottoms, shear, title):
        x_sub0 = 3.5 - sub_w / 2
        ax.add_patch(mp.Rectangle((x_sub0, 0.45), sub_w, 0.85, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.1))
        ax.text(3.5, 0.875, "有机基板（CTE 15~18 ppm/°C）", ha="center", va="center", fontsize=8.3, color="#1b6b4f")
        ax.add_patch(mp.Rectangle((1.8, 2.35), 3.4, 0.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax.text(3.5, 2.7, "硅芯片（CTE 2.6 ppm/°C）", ha="center", va="center", fontsize=8.3, color=PRIMARY)
        for xt, xb in zip((2.1, 3.5, 4.9), bump_bottoms):
            w = 0.34
            poly = mp.Polygon([
                (xt - w / 2, 2.35), (xt + w / 2, 2.35),
                (xb + w / 2, 1.3), (xb - w / 2, 1.3),
            ], closed=True, facecolor=ORANGE, edgecolor="#8a6d00", lw=0.9)
            ax.add_patch(poly)
        if shear:
            ax.annotate("边角焊点被剪切\n（应变最大）", xy=(1.88, 1.85),
                        xytext=(0.35, 1.75), fontsize=8.3, color=SECONDARY,
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
            ax.text(3.5, -0.55, "$\\Delta\\alpha\\,\\Delta T$ = (17 - 2.6) ppm/°C $\\times$ 100 °C = 0.00144\n"
                              "边角错位量 = $\\Delta\\alpha\\,\\Delta T \\times$ 到中心距离",
                    ha="center", va="top", fontsize=8.3)
        else:
            ax.text(3.5, -0.55, "25 °C：各层一样长\n焊点保持方正，没有剪切",
                    ha="center", va="top", fontsize=8.3)
        ax.set_xlim(0.1, 6.9)
        ax.set_ylim(-1.35, 3.75)
        ax.axis("off")
        ax.set_title(title, fontsize=10)

    draw(ax1, 6.0, (2.1, 3.5, 4.9), False, "室温：芯片与基板一样长")
    draw(ax2, 6.5, (1.65, 3.5, 5.35), True, "升温 100 °C：基板伸得更多")
    ax2.annotate("", xy=(6.25, 3.45), xytext=(6.25, 3.05),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax2.text(6.35, 3.25, "升温", fontsize=8.3, color=SECONDARY)
    ax2.text(3.5, 3.35, "$\\sigma = E\\,\\Delta\\alpha\\,\\Delta T$（变形夸大示意）",
             ha="center", fontsize=8.8)
    return save(fig, "4.39", "cte-mismatch", output_dir)


def _solder_coffin_manson(output_dir: Path | None) -> Path:
    """Coffin-Manson：Nf = C (Δγ)^-n，双对数坐标下是直线。

    数值依据：以 Condition G（-40~125 °C，ΔT=165 °C）Δγ=0.010、Nf=1000 为参考点，
    得 n=2 时 C=0.1、n=3 时 C=0.001；Condition J（-40~85 °C，ΔT=125 °C）按应变
    与 ΔT 成正比，Δγ=0.010×125/165=0.0076，n=2 时 Nf 约 1730。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7)

    dg = np.logspace(np.log10(0.004), np.log10(0.02), 200)
    for n, color, lab in ((2, PRIMARY, "n=2（C=0.1）"), (3, SECONDARY, "n=3（C=0.001）")):
        C = 1000.0 * (0.01 ** n)
        ax1.loglog(dg, C * dg ** (-n), color=color, lw=1.8, label=lab)
    ax1.plot([0.01], [1000], "o", color="black", ms=6)
    ax1.annotate("Condition G\n-40~125 °C\n$\\Delta\\gamma$=0.010\n$N_f$=1000",
                 xy=(0.01, 1000), xytext=(0.0106, 2400), fontsize=8.2,
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9))
    dg_j = 0.01 * 125 / 165
    nf_j = 0.1 * dg_j ** (-2)
    ax1.plot([dg_j], [nf_j], "s", color=ACCENT, ms=6)
    ax1.annotate(f"Condition J\n-40~85 °C\n$\\Delta\\gamma$={dg_j:.4f}\n$N_f$ 约 {nf_j:.0f}",
                 xy=(dg_j, nf_j), xytext=(0.0041, 270), fontsize=8.2, color="#1b6b4f",
                 arrowprops=dict(arrowstyle="->", color="#1b6b4f", lw=0.9))
    ax1.text(0.00415, 5.5e4, "斜率 = -n\n应变越大，寿命越短", fontsize=8.5, color="#333333")
    ax1.set_xlim(0.004, 0.02)
    ax1.set_ylim(200, 2e5)
    from matplotlib.ticker import NullFormatter
    ax1.set_xticks([0.004, 0.006, 0.008, 0.01, 0.015, 0.02])
    ax1.set_xticklabels(["0.004", "0.006", "0.008", "0.01", "0.015", "0.02"])
    ax1.set_yticks([200, 1000, 10000, 100000])
    ax1.set_yticklabels(["200", "1000", "10000", "100000"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("剪切应变范围 $\\Delta\\gamma$（每循环）")
    ax1.set_ylabel("失效循环次数 $N_f$")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.set_title("双对数坐标下 Coffin-Manson 是一条直线", fontsize=10)

    t = np.linspace(0, 2, 400)
    for tmax, color, lab in ((125, SECONDARY, "Condition G：-40 至 125 °C（$\\Delta T$=165 °C）"),
                             (85, PRIMARY, "Condition J：-40 至 85 °C（$\\Delta T$=125 °C）")):
        temp = -40 + (tmax + 40) * (0.5 - 0.5 * np.cos(2 * np.pi * t))
        ax2.plot(t, temp, color=color, lw=1.8, label=lab)
    ax2.text(0.03, 145, "每个循环焊点被剪切一次：\n裂纹萌生 $\\to$ 沿晶扩展 $\\to$ 贯穿失效",
             fontsize=8.2, color="#333333")
    ax2.text(1.0, 132, "10~15 次/天", ha="center", fontsize=8.3, color="#333333")
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-85, 172)
    ax2.set_xlabel("时间（循环次数）")
    ax2.set_ylabel("温度 (°C)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=7.2)
    ax2.set_title("温度循环条件：G 比 J 摆幅更大", fontsize=10)
    return save(fig, "4.39", "solder-coffin-manson", output_dir)


def _popcorn_effect(output_dir: Path | None) -> Path:
    """爆米花效应：吸湿 -> 回流焊升温 -> 界面水汽汽化 -> 蒸汽压超粘附力 -> 分层。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.1, width_ratios=[1.0, 1.1])

    steps = [
        ("1. 吸湿", "塑封料吸收 0.1~0.3% 水汽", "#FFF4E0", ORANGE),
        ("2. 回流焊升温", "几十秒内升到 240~260 °C", "#FFF4E0", ORANGE),
        ("3. 水汽汽化膨胀", "芯片/基板界面处湿气变成蒸汽", "#FDEBD0", SECONDARY),
        ("4. 蒸汽压超过粘附力", "界面被撑开，应力集中", "#FDECEA", SECONDARY),
        ("5. 分层 / 开裂", "爆米花效应：鼓包、分层、失效", "#FDECEA", SECONDARY),
    ]
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.axis("off")
    h = 0.15
    gap = 0.055
    y0 = 0.97
    for i, (head, sub, face, edge) in enumerate(steps):
        y = y0 - (i + 1) * h - i * gap
        ax1.add_patch(mp.FancyBboxPatch((0.05, y), 0.9, h,
                                        boxstyle="round,pad=0.012,rounding_size=0.03",
                                        facecolor=face, edgecolor=edge, lw=1.1))
        ax1.text(0.5, y + h * 0.66, head, ha="center", va="center", fontsize=9, color="#222222")
        ax1.text(0.5, y + h * 0.30, sub, ha="center", va="center", fontsize=7.6, color="#444444")
        if i < len(steps) - 1:
            ax1.annotate("", xy=(0.5, y - gap + 0.004), xytext=(0.5, y - 0.004),
                         arrowprops=dict(arrowstyle="->", color="#555555", lw=1.2))
    ax1.set_title("爆米花效应的五步链条", fontsize=10)

    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 5)
    ax2.axis("off")
    ax2.add_patch(mp.Rectangle((0.5, 0.5), 5.0, 0.6, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.1))
    ax2.text(3.0, 0.8, "基板", ha="center", va="center", fontsize=8.8, color="#1b6b4f")
    ax2.add_patch(mp.Rectangle((0.5, 1.1), 5.0, 2.5, facecolor="#F2F2F2", edgecolor="#555555", lw=1.1))
    ax2.add_patch(mp.Rectangle((1.6, 1.1), 2.8, 0.9, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax2.text(3.0, 1.55, "芯片", ha="center", va="center", fontsize=8.8, color=PRIMARY)
    ax2.text(1.15, 3.15, "塑封料", ha="center", va="center", fontsize=8.8, color="#333333")
    rng = np.random.default_rng(7)
    for _ in range(28):
        mx = rng.uniform(0.75, 5.25)
        my = rng.uniform(2.15, 3.45)
        ax2.add_patch(mp.Circle((mx, my), 0.055, facecolor=SKY, edgecolor="none"))
    cx = np.linspace(1.65, 4.35, 22)
    cy = 1.1 + 0.06 * np.where(np.arange(22) % 2 == 0, 1, -1)
    ax2.plot(cx, cy, color="white", lw=3.2, solid_capstyle="round")
    ax2.plot(cx, cy, color=SECONDARY, lw=1.2)
    for bx in (2.2, 3.0, 3.8):
        ax2.add_patch(mp.Circle((bx, 1.24), 0.1, facecolor="white", edgecolor=SECONDARY, lw=0.9))
    ax2.annotate("水汽在界面汽化\n蒸汽压把界面撑开", xy=(3.0, 1.25), xytext=(3.65, 2.1),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("分层裂纹", xy=(1.85, 1.1), xytext=(0.65, 1.68),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(3.0, 4.45, "回流焊 240~260 °C 时的剖面", ha="center", fontsize=9.5)
    ax2.text(3.0, 0.18, "吸湿后不烘烤直接回流焊，就会触发这条链",
             ha="center", fontsize=7.8, color="#555555")
    ax2.set_title("界面处的水汽是“爆米花”的推手", fontsize=10)
    return save(fig, "4.39", "popcorn-effect", output_dir)


def _thermal_budget_margin(output_dir: Path | None) -> Path:
    """算一遍：P=250 W，Ta=40 °C，Rth=0.25 与 0.35 °C/W 两种方案对照 125 °C 上限。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.6)
    ta = 40.0
    p = 250.0
    limit = 125.0
    schemes = [
        ("方案 B：$R_{th}$=0.35 °C/W", 0.35, SECONDARY),
        ("方案 A：$R_{th}$=0.25 °C/W", 0.25, PRIMARY),
    ]
    for i, (name, rth, color) in enumerate(schemes):
        rise = p * rth
        tj = ta + rise
        ax.barh(i, ta, height=0.45, color="#BFBFBF", edgecolor="none")
        ax.barh(i, rise, left=ta, height=0.45, color=color, alpha=0.85, edgecolor="none")
        ax.text(ta / 2, i, f"环境 {ta:.0f} °C", ha="center", va="center", fontsize=8.5, color="#222222")
        ax.text(ta + rise / 2, i, f"温升 $P\\cdot R$ = {rise:.1f} °C", ha="center", va="center",
                fontsize=8.5, color="white")
        if tj <= limit:
            ax.text(tj + 2, i + 0.28, f"$T_j$={tj:.1f} °C，余量 {limit - tj:.1f} °C",
                    fontsize=8.8, color=PRIMARY)
            ax.annotate("", xy=(limit, i + 0.10), xytext=(tj, i + 0.10),
                        arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
        else:
            ax.text(tj + 2, i + 0.28, f"$T_j$={tj:.1f} °C，超标 {tj - limit:.1f} °C",
                    fontsize=8.8, color=SECONDARY)
            ax.annotate("", xy=(tj, i + 0.10), xytext=(limit, i + 0.10),
                        arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.axvline(limit, color=SECONDARY, ls="--", lw=1.3)
    ax.text(limit + 1.0, 1.68, "上限 $T_j$ = 125 °C", fontsize=9, color=SECONDARY)
    ax.text(0.5, -0.86,
            "方案 B 要回到 125 °C：把功耗降到 (125 - 40) / 0.35 约 243 W，\n"
            "或把总热阻压到 0.34 °C/W 以下（即 (125 - 40) / 250）",
            fontsize=8.8, color="#333333", va="top")
    ax.set_yticks([0, 1], [s[0] for s in schemes])
    ax.set_xlim(0, 195)
    ax.set_ylim(-1.25, 1.85)
    ax.set_xlabel("温度 (°C)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("算一遍：250 W、40 °C 环境下的两种热阻方案", fontsize=10)
    return save(fig, "4.39", "thermal-budget-margin", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _thermal_network(output_dir),
        _junction_budget(output_dir),
        _thermal_electric_analogy(output_dir),
        _tim_microgap(output_dir),
        _chip_level_cooling(output_dir),
        _vapor_chamber_loop(output_dir),
        _hotspot_map(output_dir),
        _electro_thermal_loop(output_dir),
        _cte_mismatch(output_dir),
        _solder_coffin_manson(output_dir),
        _popcorn_effect(output_dir),
        _thermal_budget_margin(output_dir),
    ]
