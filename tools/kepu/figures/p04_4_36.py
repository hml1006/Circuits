"""4.36 充电管理：CC-CV 曲线与 PMIC 多路电源框图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.36"]


def _rect(ax, x, y, w, h, text, color="#EAF2F8", edge="#0072B2", fontsize=9, ls="-"):
    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, linewidth=1.2,
                  linestyle=ls)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _charge_curve(output_dir: Path | None):
    plt = setup_matplotlib()

    t = np.linspace(0, 2.6, 1400)
    t_trickle, t_cc, t_term = 0.15, 1.2, 2.4

    v = np.piecewise(
        t,
        [t < t_trickle, (t >= t_trickle) & (t < t_cc), t >= t_cc],
        [
            lambda x: 2.7 + (2.9 - 2.7) * x / t_trickle,
            lambda x: 2.9 + (4.2 - 2.9) * (x - t_trickle) / (t_cc - t_trickle),
            4.2,
        ],
    )
    i = np.piecewise(
        t,
        [t < t_trickle, (t >= t_trickle) & (t < t_cc),
         (t >= t_cc) & (t < t_term), t >= t_term],
        [
            0.3,
            3.0,
            lambda x: 3.0 * np.exp(-(x - t_cc) / 0.5),
            0.0,
        ],
    )

    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.plot(t, v, color=PRIMARY, linewidth=2.2, label="电池电压")
    ax.set_xlabel("时间 (h)")
    ax.set_ylabel("电池电压 (V)", color=PRIMARY)
    ax.set_ylim(2.5, 4.45)
    ax.tick_params(axis="y", colors=PRIMARY)

    ax2 = ax.twinx()
    ax2.plot(t, i, color=SECONDARY, linewidth=2.0, label="充电电流")
    ax2.set_ylabel("充电电流 (A)", color=SECONDARY)
    ax2.set_ylim(0, 3.6)
    ax2.tick_params(axis="y", colors=SECONDARY)

    for x0, x1, label, color, y_text in (
        (0, t_trickle, "涓流\n0.1C", OKABE_ITO["yellow"], 3.25),
        (t_trickle, t_cc, "CC 恒流\n1C", OKABE_ITO["sky_blue"], 2.62),
        (t_cc, t_term, "CV 恒压\n电流衰减", OKABE_ITO["orange"], 2.62),
    ):
        ax.axvspan(x0, x1, color=color, alpha=0.12, linewidth=0)
        ax.text((x0 + x1) / 2, y_text, label, ha="center", fontsize=8.5, color="#555555")

    ax.axvline(t_term, color=OKABE_ITO["grey"], linestyle="--", linewidth=1.0)
    ax.text(t_term + 0.04, 3.0, "0.1C\n终止", fontsize=8.5, color=OKABE_ITO["grey"])
    ax.set_title("锂电池 CC-CV 充电曲线（3 Ah，1C = 3 A）", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.6)

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=False,
              prop={"size": 9})

    return save_svg(fig, "4.36", "charge-cccv", output_dir)


def _pmic_block(output_dir: Path | None):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    from matplotlib.patches import Rectangle

    ax.add_patch(
        Rectangle((2.9, 1.4), 4.2, 4.9, fill=False, edgecolor=ACCENT,
                  linewidth=1.6, linestyle="--")
    )
    ax.text(3.05, 1.55, "PMIC", fontsize=10, color=ACCENT)

    _rect(ax, 0.2, 3.25, 1.8, 0.9, "VIN\n适配器 / 电池", fontsize=9)
    ax.annotate(
        "",
        xy=(2.88, 3.7),
        xytext=(2.02, 3.7),
        arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.5},
    )

    rails = [
        (5.35, "Buck1\n1.2 V / 3 A", OKABE_ITO["orange"], "1.2 V / 3 A"),
        (4.35, "Buck2\n1.8 V / 2 A", OKABE_ITO["orange"], "1.8 V / 2 A"),
        (3.00, "LDO1\n3.3 V / 300 mA", PRIMARY, "3.3 V / 300 mA"),
        (2.05, "LDO2\n2.5 V / 200 mA", PRIMARY, "2.5 V / 200 mA"),
    ]
    for y, label, color, out in rails:
        _rect(ax, 3.25, y, 3.7, 0.72, label, color="#EAF2F8", edge=color, fontsize=8.5)
        ax.annotate(
            "",
            xy=(7.55, y + 0.36),
            xytext=(6.95, y + 0.36),
            arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.3},
        )
        ax.text(7.68, y + 0.36, out, fontsize=8.5, va="center")

    _rect(ax, 3.25, 0.15, 3.7, 0.75, "数字控制\nI2C/SMBus · DVS · 上电时序",
          color="#E8F5EE", edge=ACCENT, fontsize=8)
    _rect(ax, 3.25, 6.45, 3.7, 0.6, "保护\nOVP / UVP / OCP / OTP",
          color="#FDE8E8", edge=OKABE_ITO["vermillion"], fontsize=8)

    ax.annotate(
        "",
        xy=(5.1, 6.45),
        xytext=(5.1, 6.3),
        arrowprops={"arrowstyle": "->", "color": OKABE_ITO["vermillion"], "lw": 1.2,
                    "ls": "--"},
    )
    ax.annotate(
        "",
        xy=(5.1, 1.4),
        xytext=(5.1, 0.9),
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.2, "ls": "--"},
    )
    ax.set_title("PMIC 多路电源与数字控制/保护接口", fontsize=11)

    return save_svg(fig, "4.36", "pmic-block", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.36）：状态机、热调节、时序、工艺剖面与散热路径
# ---------------------------------------------------------------------------

from matplotlib.patches import FancyArrowPatch, Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, YELLOW, panel_grid, point, save, timing


def _kbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, lw=1.2, ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _karrow(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw,
            linestyle=ls, connectionstyle=f"arc3,rad={rad}",
        )
    )


def _charge_state_machine(output_dir: Path | None) -> Path:
    """充电状态机：涓流 -> CC -> CV -> 终止 -> 重充，条件与正文一致。"""
    fig, (ax,) = panel_grid(1, width=10.8, height=4.6)
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    boxes = [
        (0.1, 1.7, "待机\n未接入适配器"),
        (2.5, 1.8, "涓流充电\n0.1C\n$V_{BAT}<2.9$ V"),
        (5.0, 1.8, "恒流 CC\n1C\n2.9~4.1 V"),
        (7.5, 1.8, "恒压 CV\n4.2 V\n电流衰减"),
        (10.0, 1.9, "充电终止\n$I_{CHG}<0.1C$"),
    ]
    for x, w, text in boxes:
        _kbox(ax, x, 2.7, w, 1.1, text, fs=8)

    _karrow(ax, (1.8, 3.25), (2.5, 3.25))
    _karrow(ax, (4.3, 3.25), (5.0, 3.25))
    _karrow(ax, (6.8, 3.25), (7.5, 3.25))
    _karrow(ax, (9.3, 3.25), (10.0, 3.25))

    conditions = [
        (2.15, "插入适配器\n$V_{BAT}<2.9$ V"),
        (4.65, "$V_{BAT}\\geq 2.9$ V\n进入恒流"),
        (7.15, "$V_{BAT}$ 升到 4.2 V\n进入恒压"),
        (9.65, "$I_{CHG}<0.1C$\n判定充满"),
    ]
    for x, text in conditions:
        ax.text(x, 4.0, text, ha="center", va="bottom", fontsize=7.5, color="#333333")

    # 重充回环：终止 -> 回到 CC
    ax.plot([10.95, 10.95, 5.9], [2.7, 1.65, 1.65], color=SECONDARY, lw=1.3)
    _karrow(ax, (5.9, 1.65), (5.9, 2.7), color=SECONDARY)
    ax.text(8.4, 1.38, "重充：$V_{BAT}$ 降到 4.1 V 以下，先判断是否回到涓流",
            ha="center", fontsize=8, color=SECONDARY)

    _kbox(ax, 1.0, 0.15, 10.4, 0.75,
          "热调节（CC/CV 期间）：$T_j>120$ °C 时按比例降低 $I_{CHG}$，温度回落再恢复；$T_j>150$ °C 过温保护关断",
          fc="#FFF4E0", ec=ORANGE, fs=8, ls="--")
    ax.set_title("充电状态机：电池电压、充电电流与温度决定状态转移", fontsize=10.5)
    return save(fig, "4.36", "charge-state-machine", output_dir)


def _charge_ic_block(output_dir: Path | None) -> Path:
    """充电 IC 多环路框图：CC/CV/热调节/输入限流取最小值控制功率级。"""
    fig, (ax,) = panel_grid(1, width=11.0, height=5.4)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    ax.text(0.1, 6.1, "VIN", fontsize=10)
    _kbox(ax, 0.9, 5.6, 1.8, 0.8, "输入限流\n$I_{IN,limit}$", fs=8)
    _kbox(ax, 3.3, 5.6, 1.9, 0.8, "功率级\nBuck/线性管", fs=8)
    _kbox(ax, 5.8, 5.6, 1.3, 0.8, "$R_{sense}$", fs=8.5)
    ax.text(7.55, 6.1, "VBAT", fontsize=10)

    _karrow(ax, (0.55, 6.0), (0.9, 6.0))
    _karrow(ax, (2.7, 6.0), (3.3, 6.0))
    _karrow(ax, (5.2, 6.0), (5.8, 6.0))
    _karrow(ax, (7.1, 6.0), (7.55, 6.0))

    _kbox(ax, 2.8, 4.2, 2.4, 0.85, "CC 误差放大器\n基准 $V_{CC,ref}$", fs=8)
    _kbox(ax, 6.0, 4.2, 2.4, 0.85, "CV 误差放大器\n基准 $V_{CV,ref}$", fs=8)

    # 电流采样进入 CC 放大器
    ax.plot([6.45, 6.45], [5.6, 4.62], color=PRIMARY, lw=1.2)
    _karrow(ax, (6.45, 4.62), (5.2, 4.62), color=PRIMARY)
    ax.text(7.25, 5.25, "$I_{CHG}$ 采样", fontsize=7.5, color=PRIMARY, ha="left")

    # VBAT 分压进入 CV 放大器
    ax.plot([7.9, 10.1, 10.1], [6.0, 6.0, 5.5], color=SECONDARY, lw=1.2)
    _kbox(ax, 9.8, 5.0, 0.6, 0.5, "$R_1$", fs=7.5)
    _kbox(ax, 9.8, 4.0, 0.6, 0.5, "$R_2$", fs=7.5)
    ax.plot([10.1, 10.1], [5.0, 4.5], color=SECONDARY, lw=1.2)
    ax.plot([10.1, 10.1], [4.0, 3.65], color=SECONDARY, lw=1.2)
    ax.plot([9.85, 10.35], [3.65, 3.65], color="#333333", lw=1.2)
    ax.plot([9.95, 10.25], [3.57, 3.57], color="#333333", lw=1.0)
    ax.plot([10.1, 8.4], [4.75, 4.75], color=SECONDARY, lw=1.2)
    _karrow(ax, (10.1, 4.75), (8.4, 4.75), color=SECONDARY)
    ax.text(10.5, 4.75, "$V_{BAT}$ 分压", fontsize=7.5, color=SECONDARY, ha="left", va="center")

    _kbox(ax, 3.3, 2.8, 2.8, 1.0, "多环路取最小\nmin(CC, CV, 热调节, 输入限流)", fc="#FFF4E0", ec=ORANGE, fs=7.8)
    _karrow(ax, (4.0, 4.2), (4.0, 3.8))
    _karrow(ax, (7.2, 4.2), (5.9, 3.8), color=PRIMARY)

    _kbox(ax, 0.4, 1.2, 2.1, 0.85, "热调节环路\n$T_j$ 采样与折返", fc="#FFF4E0", ec=ORANGE, fs=8)
    _karrow(ax, (2.5, 1.75), (3.7, 2.8), color=ORANGE, ls="--")
    ax.plot([1.7, 1.7], [5.6, 3.3], color=GREY, lw=1.0, ls=":")
    _karrow(ax, (1.7, 3.3), (3.3, 3.3), color=GREY, ls="--")

    _kbox(ax, 3.3, 1.0, 2.8, 1.0, "PWM / 栅驱动\n状态机：涓流/CC/CV/终止", fc="#E8F5EE", ec=ACCENT, fs=8)
    _karrow(ax, (4.7, 2.8), (4.7, 2.0))
    ax.plot([3.4, 2.3, 2.3, 3.7], [1.5, 1.5, 5.1, 5.1], color="#333333", lw=1.1)
    _karrow(ax, (3.7, 5.1), (3.7, 5.6))

    _kbox(ax, 7.2, 2.8, 2.4, 0.85, "终止检测\n$I_{CHG}<0.1C$", fc="#FDE8E8", ec=SECONDARY, fs=8)
    ax.plot([6.45, 6.45], [5.6, 3.2], color=SECONDARY, lw=1.1)
    _karrow(ax, (6.45, 3.2), (7.2, 3.2), color=SECONDARY)
    ax.plot([8.4, 8.4], [2.8, 1.5], color=SECONDARY, lw=1.1)
    _karrow(ax, (8.4, 1.5), (6.1, 1.5), color=SECONDARY)

    ax.text(6.1, 6.75, "多环路谁最紧听谁的：任一环路压低目标，充电电流就跟着降",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_title("充电 IC 框图：功率级 + 电流/电压采样 + 多环路取最小值", fontsize=10.5)
    return save(fig, "4.36", "charge-ic-block", output_dir)


def _thermal_foldback(output_dir: Path | None) -> Path:
    """热调节折返曲线与输入限流对充电电流的压制（算例参数：Tamb=40°C，Tth=120°C）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    tj = np.linspace(40, 160, 500)
    ichg = np.where(tj <= 120, 1.0, 1.0 * (120 - 40) / np.maximum(tj - 40, 1e-6))
    ax1.plot(tj, ichg, color=PRIMARY, lw=2.0, label="$I_{CHG,thermal}$（$I_{CHG}$=1 A）")
    ax1.axvline(120, color=ORANGE, ls="--", lw=1.2)
    ax1.axvline(150, color=SECONDARY, ls="--", lw=1.2)
    ax1.text(118, 1.22, "$T_{th}$=120°C", ha="right", fontsize=8, color=ORANGE)
    ax1.text(148, 1.22, "OTP 150°C", ha="right", fontsize=8, color=SECONDARY)
    ax1.plot([120], [1.0], "o", color=ORANGE, ms=5)
    ax1.plot([150], [80 / 110], "o", color=SECONDARY, ms=5)
    point(ax1, 150, 80 / 110, "150°C：0.73 A", dx=-72, dy=18, color=SECONDARY, fontsize=8)
    ax1.set_xlim(40, 160)
    ax1.set_ylim(0, 1.32)
    ax1.set_xlabel("结温 $T_j$ (°C)")
    ax1.set_ylabel("充电电流 $I_{CHG}$ (A)")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower left", fontsize=8)
    ax1.set_title("热调节：超过 120°C 后按比例降流", fontsize=9.5)

    iin = np.linspace(0, 1.6, 400)
    ichg2 = np.minimum(1.0, iin * 5.0 / 3.7)
    ax2.plot(iin, ichg2, color=PRIMARY, lw=2.0, label="实际 $I_{CHG}$（5 V 到 3.7 V）")
    ax2.axhline(1.0, color=GREY, ls="--", lw=1.0)
    ax2.text(0.02, 1.04, "CC 设定 1 A", ha="left", fontsize=8, color="#555555")
    ax2.axvline(0.74, color=GREY, ls=":", lw=1.0)
    ax2.text(0.78, 0.18, "拐点 0.74 A", fontsize=8, color="#555555")
    for x, lab, col, off in (
        (0.5, "USB 2.0\n500 mA", SECONDARY, (-8, -30)),
        (0.9, "USB 3.0\n900 mA", ORANGE, (-58, 8)),
        (1.5, "BC 1.2\n1.5 A", GREEN, (-8, 14)),
    ):
        y = min(1.0, x * 5.0 / 3.7)
        ax2.plot([x], [y], "o", color=col, ms=6)
        ax2.annotate(lab, xy=(x, y), xytext=off, textcoords="offset points", fontsize=7.5, color=col)
    ax2.set_xlim(0, 1.6)
    ax2.set_ylim(0, 1.3)
    ax2.set_xlabel("输入限流 $I_{IN,limit}$ (A)")
    ax2.set_ylabel("实际充电电流 $I_{CHG}$ (A)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="lower right", fontsize=7.5)
    ax2.set_title("输入限流：500 mA 只够 0.68 A 充电", fontsize=9.5)
    return save(fig, "4.36", "thermal-foldback", output_dir)


def _charge_loss_example(output_dir: Path | None) -> Path:
    """算一遍：5 V/3.7 V/1 A/θJA=40°C/W/Tamb=40°C -> Pdiss=1.3 W, ΔT=52°C, Tj=92°C。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    vin = np.linspace(4.5, 9.5, 400)
    tj = 40 + 40 * (vin - 3.7) * 1.0
    ax1.plot(vin, tj, color=PRIMARY, lw=2.0, label="$T_j=T_{amb}+P_{diss}\\theta_{JA}$")
    ax1.axhline(120, color=ORANGE, ls="--", lw=1.1)
    ax1.axhline(150, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(9.42, 123, "热调节 120°C", ha="right", fontsize=7.5, color=ORANGE)
    ax1.text(9.42, 153, "OTP 150°C", ha="right", fontsize=7.5, color=SECONDARY)
    ax1.plot([5], [92], "o", color=PRIMARY, ms=6)
    ax1.plot([9], [252], "o", color=SECONDARY, ms=6)
    ax1.annotate("5 V：1.3 W，$T_j$=92°C", xy=(5, 92), xytext=(18, -14),
                 textcoords="offset points", fontsize=8, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("9 V：5.3 W，$T_j$=252°C", xy=(9, 252), xytext=(-105, -18),
                 textcoords="offset points", fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(4.5, 9.5)
    ax1.set_ylim(20, 290)
    ax1.set_xlabel("输入电压 $V_{IN}$ (V)")
    ax1.set_ylabel("结温 $T_j$ (°C)")
    ax1.grid(True, ls="--")
    ax1.set_title("恒流 1 A 时结温随输入电压线性上升", fontsize=9.5)

    vals = [1.3, 5.3]
    ax2.bar([0, 1], vals, width=0.5, color=[PRIMARY, SECONDARY], alpha=0.85)
    ax2.axhline(2.0, color=ORANGE, ls="--", lw=1.2)
    ax2.text(-0.45, 2.12, "120°C 对应 2.0 W", ha="left", fontsize=8, color=ORANGE)
    for x, v, dt in ((0, 1.3, "ΔT=52°C"), (1, 5.3, "ΔT=212°C")):
        ax2.text(x, v + 0.15, f"{v:.1f} W\n{dt}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks([0, 1], ["5 V 输入", "9 V 输入"])
    ax2.set_xlim(-0.5, 1.5)
    ax2.set_ylim(0, 6.4)
    ax2.set_ylabel("损耗功率 $P_{diss}$ (W)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("同样灌 1 A：9 V 损耗是 5 V 的 4 倍", fontsize=9.5)
    return save(fig, "4.36", "charge-loss-temp", output_dir)


def _wireless_qi(output_dir: Path | None) -> Path:
    """Qi 无线充电 TX/RX 框图：逆变、线圈耦合、同步整流、ASK 回传与 FOD。"""
    fig, (ax,) = panel_grid(1, width=11.4, height=4.6)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.add_patch(Rectangle((0.15, 0.5), 5.3, 5.3, fill=False, edgecolor=GREY, lw=1.2, ls="--"))
    ax.add_patch(Rectangle((6.55, 0.5), 6.5, 5.3, fill=False, edgecolor=GREY, lw=1.2, ls="--"))
    ax.text(0.3, 5.55, "发射端 TX", fontsize=9, color="#555555")
    ax.text(6.7, 5.55, "接收端 RX", fontsize=9, color="#555555")

    _kbox(ax, 0.4, 4.3, 1.5, 0.85, "适配器\n5/9/12 V", fs=8)
    _kbox(ax, 2.2, 4.3, 1.8, 0.85, "逆变器\n110~205 kHz", fs=8)
    _kbox(ax, 4.4, 2.9, 0.95, 1.2, "TX\n线圈", fs=8.5)
    _karrow(ax, (1.9, 4.72), (2.2, 4.72))
    ax.plot([4.0, 4.85], [4.72, 4.72], color="#333333", lw=1.2)
    _karrow(ax, (4.85, 4.72), (4.85, 4.1))

    _kbox(ax, 6.85, 2.9, 0.95, 1.2, "RX\n线圈", fs=8.5)
    _kbox(ax, 8.1, 4.3, 1.6, 0.85, "同步整流\n（低损耗）", fs=8)
    _kbox(ax, 10.1, 4.3, 1.8, 0.85, "电压调节\nBuck/LDO", fs=8)
    _kbox(ax, 12.15, 4.3, 0.95, 0.85, "电池", fs=8.5)
    ax.plot([7.8, 7.8], [4.1, 4.72], color="#333333", lw=1.2)
    _karrow(ax, (7.8, 4.72), (8.1, 4.72))
    _karrow(ax, (9.7, 4.72), (10.1, 4.72))
    _karrow(ax, (11.9, 4.72), (12.15, 4.72))

    ax.annotate("", xy=(6.85, 3.5), xytext=(5.35, 3.5),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.6))
    ax.text(6.1, 3.75, "磁场耦合", ha="center", fontsize=8, color=PRIMARY)
    ax.text(6.1, 3.05, "5 W / 15 W / 50 W+", ha="center", fontsize=7.5, color="#555555")

    _kbox(ax, 1.4, 1.2, 3.0, 0.95, "TX 控制器\nASK 解调 / 功率调节", fc="#E8F5EE", ec=ACCENT, fs=8)
    _karrow(ax, (2.9, 2.15), (3.0, 4.3), color=ACCENT, ls="--")
    _kbox(ax, 7.5, 1.2, 3.8, 0.95, "RX 控制：ASK 负载调制回传\nFOD 异物检测", fc="#E8F5EE", ec=ACCENT, fs=8)
    _karrow(ax, (9.4, 2.15), (9.0, 4.3), color=ACCENT, ls="--")
    _karrow(ax, (7.5, 1.68), (4.4, 1.68), color=PRIMARY, ls="--")
    ax.text(5.95, 1.9, "ASK 回传：RX 用负载变化告诉 TX 要多少功率", ha="center", fontsize=7.5, color=PRIMARY)
    ax.set_title("Qi 无线充电：TX 逆变驱动线圈，RX 同步整流稳压，ASK 回传控制信息", fontsize=10.5)
    return save(fig, "4.36", "wireless-charging-qi", output_dir)


def _power_sequencing(output_dir: Path | None) -> Path:
    """四路电源上电时序：Core 1.2V -> PLL 2.5V -> I/O 3.3V -> Memory 1.8V，PG 链式触发，关断逆序。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.4)
    rows = [
        {"name": "Core 1.2 V", "kind": "levels", "levels": [(0, 2, 0), (2, 38, 1), (38, 39, 0)],
         "color": PRIMARY, "xlabel": "时间 (ms)"},
        {"name": "PLL 2.5 V", "kind": "levels", "levels": [(0, 7, 0), (7, 36, 1), (36, 37, 0)],
         "color": SECONDARY},
        {"name": "I/O 3.3 V", "kind": "levels", "levels": [(0, 12, 0), (12, 34, 1), (34, 35, 0)],
         "color": GREEN},
        {"name": "Memory 1.8 V", "kind": "levels", "levels": [(0, 22, 0), (22, 32, 1), (32, 33, 0)],
         "color": ORANGE},
    ]
    timing(
        ax, rows, t_max=41,
        marks=[(3, "PG1"), (8, "PG2"), (13, "PG3")],
        phases=[(0, 2, "待机"), (2, 32, "PG 链式上电：Core 到 PLL 到 I/O 到 Memory"),
                (32, 41, "关断逆序")],
    )
    for t0, y, lab, col in ((2.15, 0.40, "0 ms", PRIMARY), (7.15, -0.60, "+5 ms", SECONDARY),
                            (12.15, -1.60, "+10 ms", GREEN), (22.15, -2.60, "+20 ms", ORANGE)):
        ax.text(t0, y, lab, fontsize=8, color=col,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=0.5))
    ax.set_title("四路电源上电时序：PG 逐级触发，关断按相反顺序", fontsize=10)
    return save(fig, "4.36", "power-sequencing", output_dir)


def _bcd_section(output_dir: Path | None) -> Path:
    """BCD 工艺剖面：同一 P 型衬底上的 Bipolar、CMOS、DMOS 三个区域。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.3)
    ax.axis("off")

    ax.add_patch(Rectangle((0.3, 1.0), 9.4, 1.6, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.text(5.0, 1.35, "P 型衬底（共用，器件之间用反偏 PN 结隔离）", ha="center", fontsize=8.5)

    titles = [
        (1.95, "Bipolar 区", "高精度模拟：带隙基准 / EA / 电流源"),
        (5.1, "CMOS 区", "数字控制 / I2C 接口：高密度、低功耗"),
        (8.15, "DMOS 区", "功率管与驱动：高压、大电流"),
    ]
    for x, t1, t2 in titles:
        ax.text(x, 5.9, t1, ha="center", fontsize=9.5, weight="bold")
        ax.text(x, 5.45, t2, ha="center", fontsize=7.8, color="#555555")

    # Bipolar: N-epi / P-base / N+ emitter / N+ collector contact
    ax.add_patch(Rectangle((0.55, 2.6), 2.8, 1.4, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
    ax.text(1.95, 2.85, "N 外延（集电区）", ha="center", fontsize=7.5)
    ax.add_patch(Rectangle((1.1, 3.6), 1.3, 0.75, facecolor="#FBE3E3", edgecolor=SECONDARY, lw=1.0))
    ax.text(1.75, 3.97, "P 基区", ha="center", fontsize=7.5)
    ax.add_patch(Rectangle((1.35, 4.35), 0.55, 0.35, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax.text(1.63, 4.52, "N+", ha="center", va="center", fontsize=7, color="white")
    ax.add_patch(Rectangle((2.7, 4.0), 0.5, 0.35, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax.text(2.95, 4.17, "N+", ha="center", va="center", fontsize=7, color="white")
    ax.text(1.95, 4.9, "发射极 / 基极 / 集电极", ha="center", fontsize=7.3, color="#555555")

    # CMOS: NMOS in P-sub, PMOS in N-well
    ax.add_patch(Rectangle((4.85, 2.6), 1.7, 1.4, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
    ax.text(5.7, 2.8, "N 阱", ha="center", fontsize=7.2)
    for x in (3.75, 4.25):
        ax.add_patch(Rectangle((x, 3.05), 0.35, 0.4, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax.text(4.18, 2.8, "N+ 源/漏", ha="center", fontsize=6.8)
    ax.add_patch(Rectangle((3.7, 3.6), 0.95, 0.25, facecolor=ORANGE, edgecolor="#333333", lw=0.8))
    ax.text(4.18, 4.0, "NMOS 栅", ha="center", fontsize=7.2)
    for x in (5.0, 5.85):
        ax.add_patch(Rectangle((x, 3.05), 0.35, 0.4, facecolor=SECONDARY, edgecolor="#333333", lw=0.8))
    ax.text(5.7, 4.45, "P+ 源/漏", ha="center", fontsize=6.8)
    ax.add_patch(Rectangle((5.0, 3.6), 0.95, 0.25, facecolor=ORANGE, edgecolor="#333333", lw=0.8))
    ax.text(5.47, 4.0, "PMOS 栅", ha="center", fontsize=7.2)
    ax.text(3.95, 4.9, "NMOS", ha="center", fontsize=7.3, color="#555555")
    ax.text(5.7, 4.9, "PMOS", ha="center", fontsize=7.3, color="#555555")

    # DMOS: P-body + N-drift + N+ source/drain + gate
    ax.add_patch(Rectangle((6.95, 2.6), 0.9, 1.4, facecolor="#FBE3E3", edgecolor=SECONDARY, lw=1.0))
    ax.text(7.4, 2.8, "P 体区", ha="center", fontsize=7.2)
    ax.add_patch(Rectangle((7.85, 2.6), 1.55, 1.4, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
    ax.text(8.62, 2.8, "N 漂移区", ha="center", fontsize=7.2)
    ax.add_patch(Rectangle((7.1, 4.0), 0.45, 0.35, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax.text(7.32, 4.17, "N+", ha="center", va="center", fontsize=7, color="white")
    ax.add_patch(Rectangle((8.75, 4.0), 0.45, 0.35, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax.text(8.97, 4.17, "N+", ha="center", va="center", fontsize=7, color="white")
    ax.text(7.32, 3.8, "源", ha="center", fontsize=7)
    ax.text(8.97, 3.8, "漏", ha="center", fontsize=7)
    ax.add_patch(Rectangle((7.55, 4.35), 0.95, 0.25, facecolor=ORANGE, edgecolor="#333333", lw=0.8))
    ax.text(8.02, 4.9, "栅极", ha="center", fontsize=7.3, color="#555555")
    ax.set_title("BCD 工艺剖面：Bipolar、CMOS、DMOS 三种器件集成在同一芯片", fontsize=10.5)
    return save(fig, "4.36", "bcd-process-section", output_dir)


def _ldmos_vdmos(output_dir: Path | None) -> Path:
    """LDMOS 横向与 VDMOS 纵向结构并排对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.0)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.3, 0.8), 9.4, 1.4, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax1.text(5.0, 1.2, "P 型衬底", ha="center", fontsize=8)
    ax1.add_patch(Rectangle((0.7, 2.2), 2.3, 1.2, facecolor="#FBE3E3", edgecolor=SECONDARY, lw=1.0))
    ax1.text(1.85, 2.5, "P 体区", ha="center", fontsize=8)
    ax1.add_patch(Rectangle((3.0, 2.2), 4.1, 1.2, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
    ax1.text(5.05, 2.5, "N 漂移区（轻掺杂，承受高压）", ha="center", fontsize=7.5)
    ax1.add_patch(Rectangle((0.95, 3.4), 0.9, 0.45, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax1.text(1.4, 3.62, "N+ 源", ha="center", va="center", fontsize=7, color="white")
    ax1.add_patch(Rectangle((6.1, 3.4), 0.9, 0.45, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
    ax1.text(6.55, 3.62, "N+ 漏", ha="center", va="center", fontsize=7, color="white")
    ax1.add_patch(Rectangle((2.1, 4.05), 2.6, 0.3, facecolor=ORANGE, edgecolor="#333333", lw=0.8))
    ax1.text(3.4, 4.52, "栅极（跨过沟道与部分漂移区）", ha="center", fontsize=7.3)
    ax1.annotate("沟道", xy=(2.2, 3.35), xytext=(1.55, 4.85), fontsize=7.5, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax1.annotate("", xy=(6.0, 2.85), xytext=(1.9, 2.85),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax1.text(3.95, 3.0, "电流横向流动", ha="center", fontsize=7.5, color=SECONDARY)
    ax1.text(5.0, 5.55, "$BV_{DSS}\\approx \\varepsilon_{si}E_c^2/(2qN_{drift})$", ha="center", fontsize=8.5)
    ax1.set_title("LDMOS：横向结构，易与 CMOS 集成（20~100 V）", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.8, 0.5), 8.4, 0.45, facecolor="#999999", edgecolor="#333333", lw=1.0))
    ax2.text(5.0, 0.72, "漏极（背面）", ha="center", va="center", fontsize=8, color="white")
    ax2.add_patch(Rectangle((0.8, 0.95), 8.4, 0.7, facecolor="#C8C8C8", edgecolor="#333333", lw=1.0))
    ax2.text(5.0, 1.3, "N+ 衬底", ha="center", fontsize=8)
    ax2.add_patch(Rectangle((0.8, 1.65), 8.4, 2.2, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
    ax2.text(5.0, 2.05, "N 漂移区（纵向承受高压）", ha="center", fontsize=8)
    for x in (0.8, 6.2):
        ax2.add_patch(Rectangle((x, 3.85), 2.6, 0.95, facecolor="#FBE3E3", edgecolor=SECONDARY, lw=1.0))
        ax2.text(x + 1.3, 4.35, "P 体区", ha="center", fontsize=7.5)
        ax2.add_patch(Rectangle((x + 0.2, 4.8), 0.9, 0.4, facecolor=PRIMARY, edgecolor="#333333", lw=0.8))
        ax2.text(x + 0.65, 5.0, "N+ 源", ha="center", va="center", fontsize=6.8, color="white")
        ax2.add_patch(Rectangle((x, 5.25), 2.6, 0.35, facecolor="#999999", edgecolor="#333333", lw=0.8))
        ax2.text(x + 1.3, 5.42, "源极", ha="center", va="center", fontsize=7.3, color="white")
    ax2.add_patch(Rectangle((3.0, 4.85), 3.6, 0.3, facecolor=ORANGE, edgecolor="#333333", lw=0.8))
    ax2.text(4.8, 5.75, "栅极", ha="center", fontsize=7.8)
    ax2.annotate("", xy=(5.0, 1.3), xytext=(5.0, 4.6),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax2.text(5.15, 2.8, "电流\n纵向流动", ha="left", fontsize=7.5, color=SECONDARY)
    ax2.text(5.0, 0.05, "40~600 V，导通电阻更低，但难与 CMOS 集成", ha="center", fontsize=7.5)
    ax2.set_title("VDMOS：纵向结构，耐压高但集成度差（40~600 V）", fontsize=9.5)
    return save(fig, "4.36", "ldmos-vdmos-section", output_dir)


def _package_thermal(output_dir: Path | None) -> Path:
    """QFN 裸露焊盘封装剖面与散热路径，标 θJC / θCS / θSA。"""
    fig, (ax,) = panel_grid(1, width=10.8, height=4.6)
    ax.set_xlim(0, 12.8)
    ax.set_ylim(-0.25, 6.3)
    ax.axis("off")

    # PCB 与铜箔
    ax.add_patch(Rectangle((0.3, 0.25), 8.0, 1.35, facecolor="#D9EAD3", edgecolor="#555555", lw=1.0))
    for y in (0.42, 0.82, 1.22):
        ax.add_patch(Rectangle((0.45, y), 7.7, 0.18, facecolor="#B45F06", alpha=0.75, lw=0))
    ax.text(0.5, 1.72, "PCB 铜箔层（多层）", fontsize=7.5, color="#555555", va="bottom")

    # 热通孔
    for x in (3.6, 4.15, 4.7, 5.25, 5.8):
        ax.add_patch(Rectangle((x, 0.4), 0.16, 1.45, facecolor="#B45F06", edgecolor="none"))
    ax.text(4.7, -0.1, "热通孔阵列", ha="center", va="center", fontsize=7.3, color="#B45F06")

    # 塑封料
    ax.add_patch(Rectangle((0.7, 2.3), 7.4, 3.35, facecolor="#EFEFEF", edgecolor="#888888", lw=1.0))
    ax.text(1.9, 4.4, "塑封料", fontsize=8.5, color="#555555")

    # 引脚
    ax.add_patch(Rectangle((0.9, 1.85), 1.4, 0.45, facecolor="#999999", edgecolor="#333333", lw=0.8))
    ax.add_patch(Rectangle((7.4, 1.85), 1.0, 0.45, facecolor="#999999", edgecolor="#333333", lw=0.8))
    ax.text(1.6, 2.08, "引脚", ha="center", va="center", fontsize=7.3, color="white")
    ax.text(7.9, 2.08, "引脚", ha="center", va="center", fontsize=7.3, color="white")

    # 裸露焊盘、焊料、芯片
    ax.add_patch(Rectangle((3.1, 1.85), 3.6, 0.45, facecolor="#777777", edgecolor="#333333", lw=1.0))
    ax.text(4.9, 2.08, "裸露焊盘", ha="center", va="center", fontsize=7.8, color="white")
    ax.add_patch(Rectangle((3.1, 2.3), 3.6, 0.2, facecolor="#C0C0C0", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((3.3, 2.5), 3.2, 0.6, facecolor="#F4B183", edgecolor=SECONDARY, lw=1.2))
    ax.text(4.9, 2.8, "芯片（结温 $T_j$）", ha="center", va="center", fontsize=8)
    ax.annotate("焊料", xy=(6.55, 2.4), xytext=(7.15, 3.35), fontsize=7.5, color="#555555",
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8))

    # 热流箭头
    ax.annotate("", xy=(4.35, 2.5), xytext=(4.35, 3.05),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax.annotate("", xy=(4.35, 2.3), xytext=(4.35, 2.5),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax.annotate("", xy=(4.35, 1.85), xytext=(4.35, 2.3),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax.annotate("", xy=(4.35, 0.45), xytext=(4.35, 1.85),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8))
    ax.annotate("", xy=(1.0, 0.95), xytext=(3.6, 0.95),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3, ls="--"))
    ax.annotate("", xy=(8.1, 0.95), xytext=(5.95, 0.95),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.3, ls="--"))
    ax.text(2.3, 0.62, "铜箔横向扩散", ha="center", fontsize=7.2, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.5))

    # 右侧热阻分段标注
    def _span(y0, y1, lab, col):
        ax.annotate("", xy=(9.1, y0), xytext=(9.1, y1),
                    arrowprops=dict(arrowstyle="<->", color=col, lw=1.4))
        ax.text(9.3, (y0 + y1) / 2, lab, va="center", fontsize=8, color=col)

    _span(2.5, 3.1, "θJC：结 到 壳（焊盘）", PRIMARY)
    _span(1.25, 2.5, "θCS：壳 到 PCB（焊料 + 热通孔）", ORANGE)
    _span(0.3, 1.25, "θSA：PCB 到 环境", GREEN)
    ax.text(10.4, 4.9, "$T_j = T_{amb} + P_{diss}\\theta_{JA}$", fontsize=9)
    ax.text(10.4, 4.35, "θJA = θJC + θCS + θSA", fontsize=9)
    ax.text(10.4, 3.7, "QFN 典型 θJA：30~50 °C/W", fontsize=8, color="#555555")
    ax.set_title("QFN 裸露焊盘散热路径：芯片到焊盘到热通孔到 PCB 铜箔到环境", fontsize=10.5)
    return save(fig, "4.36", "package-thermal-path", output_dir)


def _dvs(output_dir: Path | None) -> Path:
    """DVS 控制链路与负载切换时的电压阶跃（1.2 V -> 1.0 V，100 μs 内完成）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    _kbox(ax1, 0.2, 4.1, 2.0, 0.9, "负载监测", fs=8)
    _kbox(ax1, 2.7, 4.1, 2.2, 0.9, "DVS 控制器", fs=8)
    _kbox(ax1, 5.4, 4.1, 1.3, 0.9, "DAC", fs=8.5)
    _kbox(ax1, 7.2, 4.1, 1.5, 0.9, "VREF", fs=8.5)
    _karrow(ax1, (2.2, 4.55), (2.7, 4.55))
    _karrow(ax1, (4.9, 4.55), (5.4, 4.55))
    _karrow(ax1, (6.7, 4.55), (7.2, 4.55))
    _kbox(ax1, 6.0, 1.9, 2.7, 0.9, "Buck 反馈 / 环路", fc="#E8F5EE", ec=ACCENT, fs=8)
    _karrow(ax1, (7.95, 4.1), (7.6, 2.8), color=ACCENT)
    ax1.plot([6.0, 1.2], [2.35, 2.35], color=PRIMARY, lw=1.1, ls="--")
    _karrow(ax1, (1.2, 2.35), (1.2, 4.1), color=PRIMARY)
    ax1.text(3.6, 2.55, "输出电压 / 负载电流反馈", ha="center", fontsize=7.5, color=PRIMARY)
    ax1.text(5.0, 5.55, "DVS 控制链路", ha="center", fontsize=9.5)
    ax1.text(5.0, 1.25, "寄存器改 DAC 码，改 VREF，Buck 跟随调压", ha="center", fontsize=7.5, color="#555555")

    t = np.linspace(0, 300, 600)
    v = np.where(t < 80, 1.2, 1.0 + 0.2 * np.exp(-(t - 80) / 15.0))
    ax2.plot(t, v, color=PRIMARY, lw=2.0)
    ax2.axhline(1.2, color=GREY, ls=":", lw=0.9)
    ax2.axhline(1.0, color=GREY, ls=":", lw=0.9)
    ax2.text(10, 1.215, "重载：1.2 V", fontsize=8, color="#555555")
    ax2.text(290, 1.015, "轻载：1.0 V", ha="right", fontsize=8, color="#555555")
    ax2.annotate("", xy=(180, 1.1), xytext=(80, 1.1),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(130, 1.125, "切换 < 100 μs", ha="center", fontsize=8, color=ORANGE)
    ax2.text(150, 0.94, "同频下 $P\\propto CV^2f$：1.0/1.2 的平方约 0.69\n动态功耗降约 31%",
             ha="center", fontsize=7.8, color="#333333")
    ax2.set_xlim(0, 300)
    ax2.set_ylim(0.9, 1.28)
    ax2.set_xlabel("时间 (μs)")
    ax2.set_ylabel("输出电压 (V)")
    ax2.grid(True, ls="--")
    ax2.set_title("DVS 降压：1.2 V 降到 1.0 V", fontsize=9.5)
    return save(fig, "4.36", "dvs-voltage-step", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _charge_curve(output_dir),
        _pmic_block(output_dir),
        _charge_state_machine(output_dir),
        _charge_ic_block(output_dir),
        _thermal_foldback(output_dir),
        _charge_loss_example(output_dir),
        _wireless_qi(output_dir),
        _power_sequencing(output_dir),
        _bcd_section(output_dir),
        _ldmos_vdmos(output_dir),
        _package_thermal(output_dir),
        _dvs(output_dir),
    ]
