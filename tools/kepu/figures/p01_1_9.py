"""1.9 电功与电功率：铭牌电流与 1 度电可用时长。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.9"]


def _nameplate_energy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    names = ["电灯", "电视", "电水壶", "空调"]
    power = np.array([10.0, 100.0, 1500.0, 2200.0])
    current = power / 220.0
    hours = 1000.0 / power

    fig, (ax_i, ax_t) = plt.subplots(1, 2, figsize=(9.2, 3.9))

    y = np.arange(len(names))
    bars = ax_i.barh(y, current, color=[ACCENT, ACCENT, SECONDARY, SECONDARY], height=0.55)
    ax_i.set_yticks(y)
    ax_i.set_yticklabels(names)
    ax_i.invert_yaxis()
    for bar, p, i in zip(bars, power, current):
        ax_i.text(
            bar.get_width() + 0.15,
            bar.get_y() + bar.get_height() / 2,
            f"{p:.0f} W → {i:.2f} A",
            va="center",
            fontsize=9,
        )
    ax_i.set_xlim(0, max(current) + 3.2)
    ax_i.set_xlabel("工作电流 (A)")
    ax_i.set_title("220 V 下：功率越大，电流越大")
    ax_i.grid(True, axis="x", linestyle="--")

    bars2 = ax_t.barh(y, hours, color=[ACCENT, ACCENT, SECONDARY, SECONDARY], height=0.55)
    ax_t.set_yticks(y)
    ax_t.set_yticklabels(names)
    ax_t.invert_yaxis()
    ax_t.set_xscale("log")
    for bar, t, p in zip(bars2, hours, power):
        ax_t.text(
            t * 1.15,
            bar.get_y() + bar.get_height() / 2,
            f"{t:.2f} h" if t < 1 else f"{t:.0f} h",
            va="center",
            fontsize=9,
        )
    ax_t.set_xlim(0.3, 260)
    ax_t.set_xlabel("消耗 1 kW·h 可用时间 (h，对数轴)")
    ax_t.set_title("同样 1 度电：功率小就用得久")
    ax_t.grid(True, axis="x", linestyle="--", which="both")

    fig.suptitle("铭牌上的功率：既决定电流，也决定一度电能用多久")
    fig.tight_layout()
    return save_svg(fig, "1.9", "power-nameplate-energy", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.9）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save


def _work_derive(output_dir: Path | None) -> Path:
    """电功的两种纯电阻写法：由 W=UIt 与欧姆定律 U=IR、I=U/R 代入得到。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=10.5):
        ax.add_patch(
            mp.FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                fc=fc, ec=ec, lw=1.4,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(0.3, 3.9, 2.4, 1.0, "$W = UIt$")
    box(3.5, 3.9, 3.2, 1.0, "欧姆定律\n$U = IR$ 或 $I = U/R$", fc="#FFF4E0", ec=ORANGE, fs=9.5)
    box(0.7, 1.5, 4.0, 1.5, "$W = I^2 R t$\n把 $U = IR$ 代入", fs=10)
    box(5.4, 1.5, 4.3, 1.5, "$W = \\frac{U^2}{R} t$\n把 $I = U/R$ 代入", fs=10)

    # 汇流线：W=UIt 与欧姆定律共同推出两条分支。
    ax.plot([1.5, 1.5], [3.9, 3.35], color="#333333", lw=1.2)
    ax.plot([5.1, 5.1], [3.9, 3.35], color="#333333", lw=1.2)
    ax.plot([1.5, 7.55], [3.35, 3.35], color="#333333", lw=1.2)
    for x in (2.7, 7.55):
        ax.annotate(
            "", xy=(x, 3.0), xytext=(x, 3.35),
            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2),
        )
    ax.text(3.05, 3.52, "代入欧姆定律（仅纯电阻）", ha="center", fontsize=9, color=ORANGE)
    ax.text(
        0.4, 0.55,
        "两条分支都只在纯电阻电路成立：电能全部变成热，$W = Q$；电动机等非纯电阻不能用。",
        fontsize=9, color="#333333",
    )
    ax.set_title("电功的另两种写法：用欧姆定律把电压或电流换掉", fontsize=10)
    return save(fig, "1.9", "work-derive", output_dir)


def _energy_kwh(output_dir: Path | None) -> Path:
    """1 kW·h 的三种功率-时间组合，以及换算成 3.6 MJ。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9.5):
        ax.add_patch(
            mp.FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                fc=fc, ec=ec, lw=1.3,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(3.3, 3.9, 3.4, 0.9, "1 度电 = $1\\,\\mathrm{kW\\cdot h}$", fc="#FFF4E0", ec=ORANGE, fs=10.5)
    box(0.2, 2.0, 2.9, 0.9, "1 kW 用 1 h")
    box(3.55, 2.0, 2.9, 0.9, "100 W 用 10 h")
    box(6.9, 2.0, 2.9, 0.9, "10 W 用 100 h")
    for x in (1.65, 5.0, 8.35):
        ax.annotate(
            "", xy=(x, 2.9), xytext=(5.0, 3.9),
            arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1),
        )
    ax.annotate(
        "", xy=(5.0, 1.35), xytext=(5.0, 2.0),
        arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1),
    )
    box(
        1.1, 0.4, 7.8, 0.95,
        "$1000\\ \\mathrm{W} \\times 3600\\ \\mathrm{s} = 3.6\\times10^{6}\\ \\mathrm{J} = 3.6\\ \\mathrm{MJ}$",
        fc="#E8F5EE", ec=GREEN, fs=10,
    )
    ax.set_title("1 度电 = 1 kW·h = 3.6 MJ：功率越小，同一度电用的时间越长", fontsize=10)
    return save(fig, "1.9", "energy-kwh", output_dir)


def _power_slope(output_dir: Path | None) -> Path:
    """功率是电功-时间直线的斜率：1500 W 与 100 W 两条直线，40 s 分别 60 kJ、4 kJ。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    t = np.linspace(0, 60, 200)
    ax.plot(t, 1.5 * t, color=PRIMARY, lw=2.0, label="电水壶 1500 W")
    ax.plot(t, 0.1 * t, color=SECONDARY, lw=2.0, label="电视 100 W")
    for t0, w0, color, lab in (
        (40, 60, PRIMARY, "40 s 做功 60 kJ"),
        (40, 4, SECONDARY, "40 s 做功 4 kJ"),
    ):
        ax.plot([t0], [w0], "o", color=color, ms=6)
        ax.plot([t0, t0], [0, w0], ls=":", color=GREY, lw=1.0)
    ax.annotate("40 s 做功 60 kJ", xy=(40, 60), xytext=(22, 74), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("40 s 做功 4 kJ", xy=(40, 4), xytext=(30, 18), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(2.0, 44, "斜率 = 功率 $P = W/t$", fontsize=9.5, color="#333333")
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 100)
    ax.set_xlabel("时间 t (s)")
    ax.set_ylabel("电功 W (kJ)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("功率 = 功-时间直线的斜率：斜率越大，做功越快", fontsize=10)
    return save(fig, "1.9", "power-slope", output_dir)


def _power_vs_r(output_dir: Path | None) -> Path:
    """固定 U=10 V 时 P=U^2/R 随 R 下降；固定 I=1 A 时 P=I^2R 随 R 上升；R=10 Ω 处都等于 10 W。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    r = np.linspace(0.8, 50, 500)
    ax.plot(r, 100.0 / r, color=PRIMARY, lw=2.0, label="固定 $U=10$ V：$P=U^2/R$（下降）")
    ax.plot(r, r, color=SECONDARY, lw=2.0, ls="--", label="固定 $I=1$ A：$P=I^2R$（上升）")
    ax.plot([10], [10], "o", color=ORANGE, ms=6)
    ax.annotate(
        "$R=10\\ \\Omega$ 时两式都是 10 W", xy=(10, 10), xytext=(17, 42),
        fontsize=9, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.text(19, 78, "两条线方向相反，因为固定住的量不同", fontsize=9, color="#333333")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 110)
    ax.set_xlabel("电阻 R ($\\Omega$)")
    ax.set_ylabel("功率 P (W)")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("固定电压看 $U^2/R$，固定电流看 $I^2R$：P 随 R 走向相反", fontsize=10)
    return save(fig, "1.9", "power-vs-r", output_dir)


def _joule_heat(output_dir: Path | None) -> Path:
    """焦耳定律 Q=I^2Rt：取 R=1 Ω、t=1 s，1/2/4 A 分别对应 1/4/16 J。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.8)
    i = np.linspace(0, 4.2, 400)
    ax.plot(i, i**2, color=PRIMARY, lw=2.2)
    for iv, c in ((1, GREEN), (2, ORANGE), (4, SECONDARY)):
        ax.plot([iv], [iv**2], "o", color=c, ms=6)
        ax.plot([iv, iv], [0, iv**2], ls=":", color=GREY, lw=1.0)
        ax.plot([0, iv], [iv**2, iv**2], ls=":", color=GREY, lw=1.0)
    ax.annotate("1 A 对应 1 J", xy=(1, 1), xytext=(0.15, 3.2), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate(
        "2 A 对应 4 J\n电流加倍，发热 4 倍", xy=(2, 4), xytext=(0.15, 8.2),
        fontsize=9, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
    )
    ax.annotate("4 A 对应 16 J", xy=(4, 16), xytext=(1.85, 15.2), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, 17.8)
    ax.set_xlabel("电流 I (A)")
    ax.set_ylabel("热量 Q (J)")
    ax.grid(True, ls="--")
    ax.set_title("焦耳定律：发热跟电流的平方成正比（取 $R=1\\ \\Omega$、$t=1$ s）", fontsize=10)
    return save(fig, "1.9", "joule-heat", output_dir)


def _energy_flow(output_dir: Path | None) -> Path:
    """纯电阻（电热器）W=Q 与非纯电阻（电动机）W>Q 的能量流向对比。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")

    def box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9.5):
        ax.add_patch(
            mp.FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                fc=fc, ec=ec, lw=1.3,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    # 左：纯电阻
    box(ax1, 0.3, 3.6, 3.5, 1.2, "电能 $W=UIt$")
    box(ax1, 5.7, 3.6, 3.8, 1.2, "内能（热）$Q$", fc="#FFF4E0", ec=ORANGE)
    ax1.annotate("", xy=(5.6, 4.2), xytext=(3.9, 4.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax1.text(4.75, 4.55, "全部", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(5.0, 2.6, "$W = Q$", ha="center", fontsize=12, color=GREEN)
    ax1.text(5.0, 1.4, "例：电热器、白炽灯\n（近似纯电阻）", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("纯电阻电路：电能全部变热", fontsize=10)

    # 右：非纯电阻
    box(ax2, 0.3, 2.4, 3.4, 1.2, "电能 $W=UIt$")
    box(ax2, 5.5, 3.9, 4.2, 1.1, "内能（热）$Q=I^2Rt$", fc="#FFF4E0", ec=ORANGE, fs=9)
    box(ax2, 5.5, 1.5, 4.2, 1.1, "机械能 $W-Q$", fc="#E8F5EE", ec=GREEN, fs=9.5)
    ax2.annotate("", xy=(5.4, 4.5), xytext=(3.8, 3.3),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax2.annotate("", xy=(5.4, 2.05), xytext=(3.8, 3.0),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
    ax2.text(4.45, 4.25, "部分", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(4.25, 2.25, "其余", ha="center", fontsize=8.5, color=GREEN)
    ax2.text(5.0, 0.55, "$W > Q$：算发热只能用 $Q=I^2Rt$", ha="center", fontsize=9, color=SECONDARY)
    ax2.set_title("非纯电阻电路：电能只有一部分变热", fontsize=10)
    return save(fig, "1.9", "energy-flow", output_dir)


def _rated_nameplate(output_dir: Path | None) -> Path:
    """用电器铭牌：额定电压 220 V、额定功率 1500 W、额定电流约 6.8 A。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.4, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.add_patch(mp.FancyBboxPatch(
        (0.3, 0.7), 4.1, 3.9, boxstyle="round,pad=0.02,rounding_size=0.15",
        fc="#F2F2F2", ec="#333333", lw=1.5,
    ))
    ax.text(2.35, 4.1, "用电器铭牌（电水壶）", ha="center", fontsize=10, color="#333333")
    rows = [
        ("额定电压", "220 V"),
        ("额定功率", "1500 W"),
        ("额定电流", "约 6.8 A"),
    ]
    for k, (name, val) in enumerate(rows):
        y = 3.25 - k * 0.85
        ax.text(0.65, y, name, fontsize=9.5, color="#555555", va="center")
        ax.text(3.95, y, val, fontsize=10.5, color=PRIMARY, va="center", ha="right")
        if k < len(rows) - 1:
            ax.plot([0.55, 4.15], [y - 0.43, y - 0.43], color=GREY, lw=0.8)
    notes = [
        (3.25, "额定电压：正常工作的电压，本机为 220 V"),
        (2.40, "额定功率：只在额定电压下才等于 1500 W"),
        (1.55, "额定电流：由功率除以电压算出，约 6.8 A"),
    ]
    for y, text in notes:
        ax.text(4.75, y, text, fontsize=9, color="#333333", va="center")
        ax.annotate("", xy=(4.45, y), xytext=(4.7, y),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.text(4.75, 0.85, "电压偏离 220 V 时，实际功率按电压比的平方变化", fontsize=9, color=SECONDARY)
    ax.set_title("用电器铭牌：额定值只在额定电压下同时成立", fontsize=10)
    return save(fig, "1.9", "rated-nameplate", output_dir)


def _actual_power(output_dir: Path | None) -> Path:
    """实际功率与电压比的平方关系：0.9 -> 0.81，1.1 -> 1.21。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.8)
    x = np.linspace(0, 1.3, 400)
    ax.plot(x, x**2, color=PRIMARY, lw=2.2, label="实际功率 / 额定功率")
    ax.axhline(1.0, color=GREY, ls="--", lw=0.9)
    ax.axvline(1.0, color=GREY, ls="--", lw=0.9)
    for xv, yv, color, text, pos in (
        (0.9, 0.81, ORANGE, "0.9 -> 0.81\n电压降 10%，功率降 19%", (0.06, 0.92)),
        (1.1, 1.21, SECONDARY, "1.1 -> 1.21\n电压升 10%，功率升 21%", (0.12, 1.38)),
    ):
        ax.plot([xv], [yv], "o", color=color, ms=6)
        ax.plot([xv, xv], [0, yv], ls=":", color=GREY, lw=1.0)
        ax.annotate(text, xy=(xv, yv), xytext=pos,
                    fontsize=8.5, color=color,
                    arrowprops=dict(arrowstyle="->", color=color, lw=0.9))
    ax.plot([1.0], [1.0], "o", color=PRIMARY, ms=5)
    ax.text(1.02, 0.86, "额定点", fontsize=8.5, color=PRIMARY)
    ax.set_xlim(0, 1.3)
    ax.set_ylim(0, 1.55)
    ax.set_xlabel("实际电压 / 额定电压")
    ax.set_ylabel("实际功率 / 额定功率")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("实际功率按电压比的平方缩放：电压偏离一点，功率变化更大", fontsize=10)
    return save(fig, "1.9", "actual-power", output_dir)


def _meter_nameplate(output_dir: Path | None) -> Path:
    """电能表铭牌四项参数：220 V、10(20) A、3000 r/(kW·h)、50 Hz。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.6, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.add_patch(mp.FancyBboxPatch(
        (0.3, 0.7), 4.0, 4.0, boxstyle="round,pad=0.02,rounding_size=0.15",
        fc="#F2F2F2", ec="#333333", lw=1.5,
    ))
    ax.text(2.3, 4.25, "电能表（电度表）", ha="center", fontsize=10, color="#333333")
    params = ["220 V", "10(20) A", "3000 r/(kW·h)", "50 Hz"]
    for k, p in enumerate(params):
        y = 3.5 - k * 0.78
        ax.text(2.3, y, p, ha="center", fontsize=10, color=PRIMARY, va="center")
        if k < len(params) - 1:
            ax.plot([0.55, 4.05], [y - 0.39, y - 0.39], color=GREY, lw=0.8)
    notes = [
        "220 V：额定电压",
        "10(20) A：标定电流 10 A，最大 20 A",
        "3000 r/(kW·h)：每用 1 度转 3000 圈",
        "50 Hz：交流电频率",
    ]
    for k, text in enumerate(notes):
        y = 3.5 - k * 0.78
        ax.text(4.7, y, text, fontsize=9, color="#333333", va="center")
        ax.annotate("", xy=(4.4, y), xytext=(4.65, y),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    ax.text(0.4, 0.2, "标定电流：电能表可以长期正常工作的电流；最大电流：短时允许的上限。",
            fontsize=8.5, color="#555555")
    ax.set_title("电能表铭牌：四个参数各管一件事", fontsize=10)
    return save(fig, "1.9", "meter-nameplate", output_dir)


def _meter_reading(output_dir: Path | None) -> Path:
    """电能表读数差：1242.1 - 1234.5 = 7.6 kW·h。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.2, height=3.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=10):
        ax.add_patch(
            mp.FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                fc=fc, ec=ec, lw=1.3,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(0.3, 2.9, 3.1, 1.5, "前次读数\n1234.5 度", fc="#F2F2F2", ec=GREY, fs=9.5)
    box(6.6, 2.9, 3.1, 1.5, "本次读数\n1242.1 度", fc="#F2F2F2", ec=GREY, fs=9.5)
    box(1.9, 0.7, 6.2, 1.2, "$W = 1242.1 - 1234.5 = 7.6$ 度", fc="#E8F5EE", ec=GREEN, fs=11)
    ax.annotate("", xy=(3.2, 1.9), xytext=(1.8, 2.9),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.annotate("", xy=(6.8, 1.9), xytext=(8.2, 2.9),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(5.0, 3.65, "本次 - 前次", ha="center", fontsize=10, color=PRIMARY)
    ax.text(5.0, 0.25, "读数本身是累计值，两次相减才是这段时间的用电量", ha="center",
            fontsize=8.5, color="#555555")
    ax.set_title("电能表读数：两次读数之差才是用电量", fontsize=10)
    return save(fig, "1.9", "meter-reading", output_dir)


def _kettle_example(output_dir: Path | None) -> Path:
    """算例：220 V、1500 W 电水壶烧 5 min，I≈6.8 A，W=450 kJ=0.125 度，电费约 0.08 元。"""
    import schemdraw.elements as elm

    fig, (ax_c, ax_p) = panel_grid(2, width=4.3, height=3.5, width_ratios=[1.0, 1.3])

    def kettle(d):
        d += elm.SourceV().at((0, 0)).up().length(2.2).label("$U=220$ V", loc="left")
        d += elm.Line().at((0, 2.2)).to((0.9, 2.2))
        d += elm.Resistor().at((0.9, 2.2)).to((3.3, 2.2)).label("电水壶 1500 W", loc="top")
        d += elm.Line().at((3.3, 2.2)).to((3.9, 2.2))
        d += elm.Line().at((3.9, 2.2)).to((3.9, 0))
        d += elm.Line().at((3.9, 0)).to((0, 0))

    circuit(ax_c, kettle)
    ax_c.annotate("", xy=(0.85, 2.55), xytext=(0.15, 2.55),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax_c.text(0.5, 2.72, "$I\\approx 6.8$ A", fontsize=9.5, color=PRIMARY, ha="center")
    ax_c.set_title("220 V 电源接 1500 W 电水壶", fontsize=10)

    t_min = np.linspace(0, 5, 200)
    ax_p.plot(t_min, 90 * t_min, color=PRIMARY, lw=2.0)
    ax_p.plot([5], [450], "o", color=SECONDARY, ms=6)
    ax_p.plot([5, 5], [0, 450], ls=":", color=GREY, lw=1.0)
    ax_p.annotate(
        "5 min：450 kJ = 0.125 度", xy=(5, 450), xytext=(1.0, 350),
        fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax_p.text(2.55, 48, "斜率 = P = 1500 W", fontsize=9, color="#333333")
    ax_p.text(0.25, 505, "电费 约 0.125 度 x 0.64 元/度 = 约 0.08 元", fontsize=8.5, color="#333333")
    ax_p.set_xlim(0, 5.3)
    ax_p.set_ylim(0, 560)
    ax_p.set_xlabel("时间 t (min)")
    ax_p.set_ylabel("电功 W (kJ)")
    ax_p.grid(True, ls="--")
    ax_p.set_title("5 min 内电功直线增长到 0.125 度", fontsize=10)
    return save(fig, "1.9", "kettle-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _nameplate_energy(output_dir),
        _work_derive(output_dir),
        _energy_kwh(output_dir),
        _power_slope(output_dir),
        _power_vs_r(output_dir),
        _joule_heat(output_dir),
        _energy_flow(output_dir),
        _rated_nameplate(output_dir),
        _actual_power(output_dir),
        _meter_nameplate(output_dir),
        _meter_reading(output_dir),
        _kettle_example(output_dir),
    ]
