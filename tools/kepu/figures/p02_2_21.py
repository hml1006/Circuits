"""2.21 晶闸管：SCR 伏安特性与触发角对输出直流电压的影响。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.21"]


def _characteristics(output_dir: Path | None) -> Path:
    """左：SCR 伏安特性；右：触发角对单相可控整流输出平均值的影响。"""
    plt = setup_matplotlib()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3))

    # ---- 左：伏安特性 ----
    ax.plot([-3.4, 0], [-0.05, -0.05], color=OKABE_ITO["grey"], linewidth=1.2)
    ax.plot([-3.4, -3.55], [-0.05, -1.6], color=OKABE_ITO["grey"], linewidth=1.2)
    ax.plot([0, 2.55], [0.03, 0.10], color=PRIMARY, linewidth=1.4)
    ax.plot([2.55, 1.15, 1.05, 1.1, 1.3], [0.10, 0.35, 1.4, 4.5, 8.5],
            color=SECONDARY, linewidth=1.6)
    ax.plot([0, 1.05, 0.95], [0.03, 0.35, 2.0], color=ACCENT,
            linestyle="--", linewidth=1.2)

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)

    ax.annotate("正向转折 $V_{BO}$", xy=(2.55, 0.10), xytext=(1.55, 5.4),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))
    ax.annotate("门极触发后\n提前转折", xy=(0.98, 1.8), xytext=(-0.2, 5.2),
                fontsize=8.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.annotate("导通区\n约 1–2 V", xy=(1.2, 6.0), xytext=(1.9, 8.2),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("维持电流 $I_H$", xy=(1.1, 0.7), xytext=(1.9, 2.3),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("反向阻断", xy=(-2.2, -0.05), xytext=(-2.85, -2.6),
                fontsize=8.5, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9))
    ax.text(-3.4, -0.45, "$V_{RRM}$", fontsize=8.5, color=OKABE_ITO["grey"])

    ax.set_xlim(-3.8, 3.2)
    ax.set_ylim(-3.2, 10)
    ax.set_xlabel("阳极电压 $V_{AK}$ (V)")
    ax.set_ylabel("阳极电流 $I_A$ (A)")
    ax.set_title("(a) 伏安特性：导通后门极失控制")
    ax.grid(True, linestyle="--")

    # ---- 右：触发角 ----
    alpha = np.linspace(0, np.pi, 400)
    half = (1 + np.cos(alpha)) / (2 * np.pi)
    full = (1 + np.cos(alpha)) / np.pi

    ax2.plot(np.degrees(alpha), full, color=PRIMARY, label="单相全波（电阻负载）")
    ax2.plot(np.degrees(alpha), half, color=SECONDARY, label="单相半波（电阻负载）")
    ax2.axvline(90, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)
    ax2.plot([90], [0.318], "o", color=PRIMARY, markersize=6)
    ax2.plot([90], [0.159], "o", color=SECONDARY, markersize=6)
    ax2.annotate("$\\alpha=90°$\n全波 0.318$V_m$", xy=(90, 0.318), xytext=(105, 0.47),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, linewidth=0.9))

    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 0.7)
    ax2.set_xlabel("触发延迟角 $\\alpha$ (°)")
    ax2.set_ylabel("$V_{dc}/V_m$")
    ax2.set_title("(b) 触发越晚，输出直流越低")
    ax2.grid(True, linestyle="--")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return save_svg(fig, "2.21", "scr-iv-trigger", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.21）：器件结构、触发/换流时序、可控整流与选型
# ---------------------------------------------------------------------------

import matplotlib.patches as mp
from matplotlib.ticker import NullFormatter

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, save


def _box(ax, x, y, w, h, txt, fc="#EAF2F8", ec=PRIMARY, fontsize=9.0, lw=1.2):
    """圆角文字框，中心在 (x, y)。"""
    ax.add_patch(
        mp.FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.05,rounding_size=0.18",
            facecolor=fc,
            edgecolor=ec,
            lw=lw,
        )
    )
    ax.text(x, y, txt, ha="center", va="center", fontsize=fontsize)


def _scr_two_transistor(output_dir: Path | None) -> Path:
    """双晶体管等效：PNP 与 NPN 互耦成正反馈，alpha1+alpha2 逼近 1 时 I_A 发散。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.25, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    _box(ax1, 3.0, 7.5, 4.2, 1.4, "$Q_1$ PNP\n($\\alpha_1$)", "#EAF2F8", PRIMARY, 9.5)
    _box(ax1, 7.0, 2.8, 4.2, 1.4, "$Q_2$ NPN\n($\\alpha_2$)", "#FFF4E0", ORANGE, 9.5)

    # 阳极 A 与 I_A
    ax1.annotate("", xy=(3.0, 8.2), xytext=(3.0, 9.3),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.text(3.0, 9.55, "A 阳极", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(3.45, 8.75, "$I_A$", fontsize=10, color=PRIMARY)

    # Q1 输出 -> Q2 输入
    ax1.plot([3.0, 3.0, 5.6], [6.8, 4.6, 4.6], color=SECONDARY, lw=1.4)
    ax1.annotate("", xy=(5.6, 3.5), xytext=(5.6, 4.6),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
    ax1.text(4.15, 4.9, "$I_{C1}$", fontsize=9.5, color=SECONDARY)

    # Q2 输出 -> Q1 输入
    ax1.plot([7.8, 7.8, 0.4, 0.4], [3.5, 5.7, 5.7, 7.5], color=ACCENT, lw=1.4)
    ax1.annotate("", xy=(0.9, 7.5), xytext=(0.4, 7.5),
                 arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))
    ax1.text(5.2, 6.0, "$I_{C2}$", fontsize=9.5, color=ACCENT)

    # 门极 G 与阴极 K
    ax1.annotate("", xy=(6.0, 2.1), xytext=(6.0, 0.8),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    ax1.text(6.0, 0.35, "G 门极", ha="center", fontsize=9, color=ORANGE)
    ax1.text(6.5, 1.35, "$I_G$", fontsize=9.5, color=ORANGE)
    ax1.plot([8.4, 8.4], [2.1, 0.9], color="#333333", lw=1.4)
    ax1.text(8.4, 0.45, "K 阴极", ha="center", fontsize=9, color="#333333")

    ax1.text(0.25, 2.6,
             "正反馈环路：\n"
             "$Q_1$ 的输出电流 $I_{C1}$ 注入 $Q_2$ 基极\n"
             "$Q_2$ 的输出电流 $I_{C2}$ 又回灌 $Q_1$ 基极\n"
             "当 $\\alpha_1+\\alpha_2 \\to 1$ 时 $I_A \\to \\infty$",
             fontsize=8.0, color="#333333", va="center")
    ax1.set_title("(a) PNPN 拆成 PNP + NPN 互耦", fontsize=10)

    s = np.linspace(0.3, 0.985, 400)
    ia = 1.0 / (1.0 - s)
    ax2.plot(s, ia, color=PRIMARY, lw=2.0)
    ax2.set_ylim(0, 25)
    ax2.set_xlim(0.3, 1.05)
    ax2.axvline(1.0, color=ORANGE, ls="--", lw=1.2)
    ax2.text(0.985, 21, "$\\alpha_1+\\alpha_2=1$\n自锁临界", ha="right", fontsize=8.5, color=ORANGE)
    ax2.plot([0.8], [5.0], "o", color=SECONDARY, ms=6)
    ax2.annotate("0.8 时只有 5 倍", xy=(0.8, 5.0), xytext=(0.36, 12),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlabel("两管增益之和 $\\alpha_1+\\alpha_2$（环路增益）")
    ax2.set_ylabel("归一化阳极电流 $I_A$（任意单位）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 环路增益逼近 1，电流发散", fontsize=10)
    return save(fig, "2.21", "scr-two-transistor", output_dir)


def _scr_trigger_timing(output_dir: Path | None) -> Path:
    """触发与关断时序：门极只在点火时需要，关断靠 I_A 低于 I_H 并保持 t_q。"""
    fig, axes = panel_grid(3, ncols=1, width=7.0, height=2.05)
    t = np.linspace(0, 10, 2000)
    t_trig, t_goff, t_off, t_rec = 1.2, 1.6, 6.4, 6.9

    i_g = np.where((t >= 1.0) & (t <= 1.4), 1.0, 0.0)
    rise = np.clip((t - t_trig) / 0.12, 0, 1)
    fall = np.clip((t - t_off) / 0.12, 0, 1)
    i_a = 10.0 * rise * (1 - fall)
    v_ak = 100.0 - 98.0 * np.clip((t - t_trig) / 0.12, 0, 1) + 98.0 * np.clip((t - t_rec) / 0.12, 0, 1)

    ax = axes[0]
    ax.fill_between(t, 0, i_g, color=ORANGE, alpha=0.45, lw=0)
    ax.plot(t, i_g, color=ORANGE, lw=1.6)
    ax.set_ylim(-0.15, 1.45)
    ax.set_ylabel("$I_G$（示意）")
    ax.set_title("触发导通与关断时序：门极只在点火时用，关断靠 $I_A < I_H$ 并保持 $t_q$", fontsize=10)
    ax.annotate("门极触发脉冲", xy=(1.2, 1.0), xytext=(2.0, 1.15), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))

    ax = axes[1]
    ax.fill_between(t, 0, i_a, color=PRIMARY, alpha=0.12, lw=0)
    ax.plot(t, i_a, color=PRIMARY, lw=1.8)
    ax.axhline(0.5, color=SECONDARY, ls="--", lw=1.0)
    ax.text(9.9, 0.9, "$I_H$ 维持电流", ha="right", fontsize=8.5, color=SECONDARY)
    ax.set_ylim(-0.5, 12.5)
    ax.set_ylabel("$I_A$（示意）")
    ax.text(3.6, 8.6, "已导通并自锁：撤去门极仍保持", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("$I_A < I_H$，开始关断", xy=(6.4, 0.6), xytext=(4.2, 3.0), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))

    ax = axes[2]
    ax.plot(t, v_ak, color=ACCENT, lw=1.8)
    ax.axvspan(t_off, t_rec, color=SKY, alpha=0.25, lw=0)
    ax.set_ylim(-5, 118)
    ax.set_ylabel("$V_{AK}$ (V)")
    ax.set_xlabel("时间（示意）")
    ax.text(3.4, 55, "正向阻断，约 100 V", fontsize=8.5, color=ACCENT)
    ax.text(3.4, 12, "导通压降约 1-2 V", fontsize=8.5, color=ACCENT)
    ax.text(6.65, 70, "$t_q$\n数十到数百 $\\mu$s", ha="center", fontsize=8.5, color=PRIMARY)

    for ax in axes:
        ax.axvline(t_trig, color=GREY, ls="--", lw=0.9)
        ax.axvline(t_off, color=GREY, ls="--", lw=0.9)
        ax.grid(True, ls="--")
    axes[0].text(t_trig, 1.32, "触发", ha="center", fontsize=8.5, color="#333333")
    axes[0].text(t_off, 1.32, "电流过零/被拉低", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "2.21", "scr-trigger-timing", output_dir)


def _scr_trigger_ways(output_dir: Path | None) -> Path:
    """除门极外的三种触发方式：过电压、高温漏电、dv/dt 耦合。"""
    fig, axes = panel_grid(3, width=3.1, height=2.9)

    t = np.linspace(0, 1, 500)
    v = np.where(t < 0.5, 160 * t, 80 - 156 * (t - 0.5))
    v = np.clip(v, 2, 100)
    axes[0].plot(t, v, color=PRIMARY, lw=1.8)
    axes[0].axhline(80, color=ORANGE, ls="--", lw=1.0)
    axes[0].text(0.03, 84, "$V_{BO}$ 正向转折电压", fontsize=8.5, color=ORANGE)
    axes[0].annotate("电压超过 $V_{BO}$\n突然转折到 1-2 V", xy=(0.5, 80), xytext=(0.12, 30),
                     fontsize=8.5, color=PRIMARY,
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axes[0].set_xlim(0, 1)
    axes[0].set_ylim(0, 110)
    axes[0].set_xlabel("时间（示意）")
    axes[0].set_ylabel("$V_{AK}$ (V)")
    axes[0].grid(True, ls="--")
    axes[0].set_title("(a) 过电压触发", fontsize=9.5)

    temp = np.linspace(25, 150, 300)
    leak = 10 ** ((temp - 25) / 25 - 2)
    axes[1].semilogy(temp, leak, color=PRIMARY, lw=1.8)
    axes[1].axhline(1e0, color=ORANGE, ls="--", lw=1.0)
    axes[1].text(30, 1.4, "足以触发导通的量级", fontsize=8.5, color=ORANGE)
    axes[1].axvline(125, color=GREY, ls=":", lw=1.0)
    axes[1].text(123, 1e-2, "约 125 °C", ha="right", fontsize=8.5, color="#555555")
    axes[1].set_xlabel("结温 (°C)")
    axes[1].set_ylabel("漏电流（相对值，对数）")
    axes[1].set_yticks([1e-2, 1e-1, 1e0], ["0.01", "0.1", "1"])
    axes[1].yaxis.set_minor_formatter(NullFormatter())
    axes[1].grid(True, which="both", ls="--")
    axes[1].set_title("(b) 高温触发：漏电指数上升", fontsize=9.5)

    tt = np.linspace(0, 1, 500)
    slow = 60 * tt
    fast = np.where(tt < 0.25, 320 * tt, 80.0)
    axes[2].plot(tt, slow, color=SKY, lw=1.8, label="慢上升：不触发")
    axes[2].plot(tt, fast, color=SECONDARY, lw=1.8, label="快上升：结电容耦合触发")
    axes[2].axhline(70, color=GREY, ls=":", lw=1.0)
    axes[2].text(0.03, 74, "耦合到门极的阈值", fontsize=8.5, color="#555555")
    axes[2].set_xlim(0, 1)
    axes[2].set_ylim(0, 100)
    axes[2].set_xlabel("时间（示意）")
    axes[2].set_ylabel("$V_{AK}$ (V)")
    axes[2].legend(loc="center right", fontsize=7.5, frameon=False)
    axes[2].grid(True, ls="--")
    axes[2].set_title("(c) $dv/dt$ 触发", fontsize=9.5)
    return save(fig, "2.21", "scr-trigger-ways", output_dir)


def _scr_turnoff(output_dir: Path | None) -> Path:
    """关断条件：电流降到 I_H 以下，并保持足够长的 t_q。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.15, 1.0])
    t = np.linspace(0, 6, 1200)
    i_a = np.where(t < 2.0, 10.0, np.where(t < 4.5, 0.3, 0.3))
    i_a = np.convolve(i_a, np.ones(40) / 40, mode="same")
    v_ak = np.where(t < 4.5, 2.0, 100.0)
    v_ak = np.convolve(v_ak, np.ones(40) / 40, mode="same")

    ax1.plot(t, i_a, color=PRIMARY, lw=1.9, label="$I_A$（示意）")
    ax1.axhline(0.5, color=SECONDARY, ls="--", lw=1.0)
    ax1.text(0.1, 0.9, "$I_H$ 维持电流", fontsize=8.5, color=SECONDARY)
    ax1.axvspan(2.0, 4.5, color=SKY, alpha=0.22, lw=0)
    ax1.text(3.25, 6.0, "$t_q$：电流必须保持\n在 $I_H$ 以下", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.annotate("$I_A$ 降到 $I_H$ 以下", xy=(2.05, 0.3), xytext=(0.15, 3.2), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 12)
    ax1.set_xlabel("时间（示意）")
    ax1.set_ylabel("阳极电流（示意）")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 关断：降电流 + 等 $t_q$", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    steps = [
        (8.7, "门极已失去控制：\n只能从主回路想办法", "#F4F4F4", GREY),
        (6.7, "第 1 步：让 $I_A$ 降到 $I_H$ 以下", "#EAF2F8", PRIMARY),
        (4.7, "第 2 步：保持 $t_q$（数十到数百 $\\mu$s）", "#FFF4E0", ORANGE),
        (2.7, "第 3 步：结恢复阻断能力", "#EAF2F8", PRIMARY),
        (0.7, "SCR 重新承受正向电压", "#E8F5EE", GREEN),
    ]
    for y, txt, fc, ec in steps:
        _box(ax2, 5.0, y, 8.4, 1.35, txt, fc, ec, 8.8)
    for y0, y1 in ((7.95, 7.4), (5.95, 5.4), (3.95, 3.4), (1.95, 1.4)):
        arrow(ax2, (5.0, y0), (5.0, y1), color="#333333", lw=1.3)
    ax2.set_title("(b) 关断三要素", fontsize=10)
    return save(fig, "2.21", "scr-turnoff", output_dir)


def _scr_commutation(output_dir: Path | None) -> Path:
    """换流：交流自然过零关断，直流需辅助电路强制反向。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    th = np.linspace(0, 2 * np.pi, 1600)
    alpha = np.deg2rad(30)
    i = np.where((th >= alpha) & (th <= np.pi), np.sin(th), 0.0)
    ax1.plot(np.degrees(th), np.sin(th), color=GREY, ls="--", lw=1.0, label="电源电压")
    ax1.plot(np.degrees(th), i, color=PRIMARY, lw=1.8, label="SCR 电流")
    ax1.fill_between(np.degrees(th), 0, i, color=PRIMARY, alpha=0.12, lw=0)
    for x in (180, 360):
        ax1.axvline(x, color=ORANGE, ls=":", lw=1.1)
    ax1.annotate("电流自然过零\nSCR 关断", xy=(180, 0.05), xytext=(200, 0.55), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.text(240, -0.75, "反向阻断", fontsize=8.5, color="#555555")
    ax1.text(30, 0.75, "触发角 $\\alpha$", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 360)
    ax1.set_ylim(-1.15, 1.15)
    ax1.set_xlabel("相位 (°)")
    ax1.set_ylabel("归一化电压 / 电流")
    ax1.legend(loc="lower left", fontsize=8, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 交流自然换流：靠过零关断", fontsize=10)

    t = np.linspace(0, 6, 800)
    ia = np.where(t < 2.0, 10.0,
                  np.where(t < 2.15, 10.0 - 14.0 * (t - 2.0) / 0.15,
                           np.where(t < 2.55, -4.0,
                                    np.where(t < 2.70, -4.0 * (1 - (t - 2.55) / 0.15), 0.0))))
    ax2.plot(t, ia, color=PRIMARY, lw=1.9)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvspan(2.0, 2.7, color=SKY, alpha=0.25, lw=0)
    ax2.annotate("辅助电路注入反向电流\n强迫 $I_A$ 过零", xy=(2.35, -3.0), xytext=(2.9, -8.0),
                 fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(0.15, 5.0, "直流主电流", fontsize=8.5, color=PRIMARY)
    ax2.set_xlim(0, 6)
    ax2.set_ylim(-11, 12)
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("$I_A$（示意）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 直流强制换流：辅助电路反向抽流", fontsize=10)
    return save(fig, "2.21", "scr-commutation", output_dir)


def _tirac_quadrants(output_dir: Path | None) -> Path:
    """TRIAC 四象限灵敏度：I+ 与 III- 最灵敏，III+ 最低应避免。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=3.9)
    cells = [
        (0, 1, "象限 I+\nMT2 为正，门极为正\n灵敏度：高", "#009E73", 0.45),
        (1, 1, "象限 I-\nMT2 为正，门极为负\n灵敏度：中等", "#E69F00", 0.40),
        (0, 0, "象限 III+\nMT2 为负，门极为正\n灵敏度：较低（应避免）", "#D55E00", 0.55),
        (1, 0, "象限 III-\nMT2 为负，门极为负\n灵敏度：高", "#009E73", 0.45),
    ]
    for cx, cy, txt, color, alpha in cells:
        ax.add_patch(mp.Rectangle((cx + 0.04, cy + 0.04), 0.92, 0.92,
                                  facecolor=color, alpha=alpha, edgecolor="#333333", lw=1.0))
        ax.text(cx + 0.5, cy + 0.5, txt, ha="center", va="center", fontsize=9.2)
    ax.text(0.5, 2.05, "门极相对 MT1 为正（+）", ha="center", fontsize=9.5)
    ax.text(1.5, 2.05, "门极相对 MT1 为负（-）", ha="center", fontsize=9.5)
    ax.text(-0.08, 1.5, "MT2 相对\nMT1 为正（+）", ha="right", va="center", fontsize=9.5)
    ax.text(-0.08, 0.5, "MT2 相对\nMT1 为负（-）", ha="right", va="center", fontsize=9.5)
    ax.set_xlim(-0.62, 2.05)
    ax.set_ylim(-0.15, 2.35)
    ax.axis("off")
    ax.set_title("TRIAC 四象限：灵敏度不同，设计尽量避开 III+", fontsize=10)
    return save(fig, "2.21", "tirac-quadrants", output_dir)


def _gto_turnoff_gain(output_dir: Path | None) -> Path:
    """GTO 关断增益只有 3-5：关掉 100 A 需要抽走 20-33 A。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    beta = np.linspace(2.0, 8.0, 300)
    ax1.plot(beta, 100.0 / beta, color=PRIMARY, lw=2.0)
    ax1.axvspan(3, 5, color=SKY, alpha=0.25, lw=0)
    ax1.plot([3, 5], [100 / 3, 20], "o", color=SECONDARY, ms=6)
    ax1.annotate("$\\beta_{off}=3$：需 33 A", xy=(3, 33.3), xytext=(3.4, 42),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("$\\beta_{off}=5$：需 20 A", xy=(5, 20), xytext=(5.3, 32),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(3.1, 8, "典型范围 3-5\n（$I_A=100$ A）", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(2, 8)
    ax1.set_ylim(0, 55)
    ax1.set_xlabel("关断增益 $\\beta_{off}$")
    ax1.set_ylabel("门极反向电流 $I_{G(off)}$ (A)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 关断增益低，门极要抽大电流", fontsize=10)

    t = np.linspace(0, 10, 1000)
    i_g = np.where((t >= 1) & (t <= 1.6), 1.0, np.where((t >= 5.0) & (t <= 5.5), -1.0, 0.0))
    i_a = np.where(t < 1.2, 0.0, np.where(t < 5.4, 10.0, 0.0))
    i_a = np.convolve(i_a, np.ones(50) / 50, mode="same")
    ax2.plot(t, i_a, color=PRIMARY, lw=1.9, label="$I_A$（示意）")
    ax2.plot(t, 8 * i_g, color=ORANGE, lw=1.5, label="$I_G$（放大 8 倍）")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.annotate("正脉冲开通", xy=(1.3, 8.0), xytext=(2.0, 11.8), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("负脉冲抽流关断", xy=(5.25, -8.0), xytext=(5.7, -6.5), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-11, 13.5)
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("归一化波形")
    ax2.legend(loc="upper right", fontsize=8, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 正脉冲开、负脉冲关", fontsize=10)
    return save(fig, "2.21", "gto-turnoff-gain", output_dir)


def _thyristor_family(output_dir: Path | None) -> Path:
    """晶闸管家族与派生器件：从半控走向全控。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=3.5)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    nodes = {
        "scr": (1.9, 5.4, "SCR 半控\n门极只能开通", "#EAF2F8", PRIMARY),
        "gto": (6.0, 5.4, "GTO\n门极负脉冲可关断", "#FFF4E0", ORANGE),
        "igct": (10.1, 5.4, "IGCT\nGTO + 集成门极驱动", "#E8F5EE", GREEN),
        "triac": (1.9, 3.3, "TRIAC\n两 SCR 反并联，双向导通", "#EAF2F8", PRIMARY),
        "mosfet": (6.0, 3.3, "MOSFET\n电压控制、全控", "#EAF2F8", PRIMARY),
        "igbt": (10.1, 3.3, "IGBT\nMOS 输入 + 双极输出", "#E8F5EE", GREEN),
        "mct": (6.0, 1.2, "MCT\nMOSFET + SCR 结合", "#FFF4E0", ORANGE),
    }
    for x, y, txt, fc, ec in nodes.values():
        _box(ax, x, y, 3.2, 1.05, txt, fc, ec, 8.2)
    edges = [
        ((3.55, 5.4), (4.35, 5.4), "", 0.0),
        ((7.65, 5.4), (8.45, 5.4), "", 0.0),
        ((1.9, 4.85), (1.9, 3.85), "反并联", 0.0),
        ((6.0, 4.85), (6.0, 3.85), "加双极输出", 0.0),
        ((1.9, 2.75), (4.20, 1.35), "结合", 0.12),
        ((6.0, 2.75), (6.0, 1.75), "与 SCR 结合", 0.0),
    ]
    for (x0, y0), (x1, y1), lab, dy in edges:
        arrow(ax, (x0, y0), (x1, y1), color="#333333", lw=1.2)
        if not lab:
            continue
        if dy == 0.0:
            ax.text((x0 + x1) / 2 + 0.18, (y0 + y1) / 2, lab, ha="left", va="center",
                    fontsize=7.5, color="#555555")
        else:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, lab, ha="center", fontsize=7.5, color="#555555")
    ax.set_title("晶闸管家族与派生器件：半控到全控、单向到双向", fontsize=10)
    return save(fig, "2.21", "thyristor-family", output_dir)


def _rc_diac_dimmer(output_dir: Path | None) -> Path:
    """RC 移相 + DIAC 触发 TRIAC：R 改变触发角，电容电压达 30 V 时放电触发。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.2, 5.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.15], height_ratios=[1.0, 1.0],
                          hspace=0.42, wspace=0.28)
    ax_c = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_d = fig.add_subplot(gs[1, 1])

    def dimmer(d):
        d += elm.SourceSin().at((0, 0)).up().to((0, 3.0)).label("$v_s$", loc="left")
        d += elm.Resistor().at((0, 3.0)).right().length(1.3).label("$R_L$", loc="top")
        d += elm.Line().at((1.3, 3.0)).right().to((2.2, 3.0))
        tr = d.add(elm.Triac().at((2.2, 3.0)).down().length(1.8).label("TRIAC", loc="bottom"))
        d += elm.Line().at(tr.absanchors["end"]).down().to((2.2, 0))
        d += elm.Line().at((2.2, 0)).left().to((0, 0))
        # RC 移相支路：接在 TRIAC 两端
        d += elm.Line().at((2.2, 3.0)).right().to((4.4, 3.0))
        d += elm.ResistorVar().at((4.4, 3.0)).down().length(1.2).label("$R$", loc="bottom")
        d += elm.Dot().at((4.4, 1.8))
        d += elm.Capacitor().at((4.4, 1.8)).down().length(1.3).label("$C$", loc="bottom")
        d += elm.Line().at((4.4, 0.5)).down().to((4.4, 0))
        d += elm.Line().at((4.4, 0)).left().to((2.2, 0))
        # DIAC 从电容节点连到 TRIAC 门极
        d += elm.Diac().at((4.4, 1.8)).left().length(1.0).label("DIAC", loc="top")
        gate = tr.absanchors["gate"]
        d += elm.Line().at((3.4, 1.8)).left().to((3.4, gate[1]))
        d += elm.Line().at((3.4, gate[1])).left().to(gate)

    circuit(ax_c, dimmer, fontsize=9)
    ax_c.set_title("(a) 调光电路：RC 移相 + DIAC + TRIAC", fontsize=10)

    th = np.linspace(0, np.pi, 500)
    v_thr = 30.0
    for tau, color, lab, alpha_deg in ((10.3, PRIMARY, "R 小：$\\alpha_1$=60°", 60),
                                        (20.6, SECONDARY, "R 大：$\\alpha_2$=120°", 120)):
        vc = 311 * (1 - np.exp(-th / tau))
        mask = th <= np.deg2rad(alpha_deg)
        ax_b.plot(np.degrees(th[mask]), vc[mask], color=color, lw=1.8, label=lab)
        ax_b.plot([alpha_deg], [v_thr], "o", color=color, ms=5)
        ax_b.plot([alpha_deg, np.degrees(th[-1])], [2, 2], color=color, lw=1.0, ls=":")
    ax_b.axhline(v_thr, color=ORANGE, ls="--", lw=1.0)
    ax_b.text(2, 36, "DIAC 击穿约 30 V", fontsize=8.5, color=ORANGE)
    ax_b.annotate("$\\alpha_1$", xy=(60, 30), xytext=(45, 60), fontsize=9, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_b.annotate("$\\alpha_2$", xy=(120, 30), xytext=(135, 55), fontsize=9, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_b.set_xlim(0, 180)
    ax_b.set_ylim(0, 85)
    ax_b.set_xlabel("半周内的相位 (°)")
    ax_b.set_ylabel("电容电压 $v_C$ (V)")
    ax_b.legend(loc="upper left", fontsize=7.5, frameon=False)
    ax_b.grid(True, ls="--")
    ax_b.set_title("(b) R 越大，电容充电越慢，触发越晚", fontsize=9.5)

    th2 = np.linspace(0, 2 * np.pi, 1600)
    vs = 311 * np.sin(th2)
    for alpha_deg, color, lab in ((60, PRIMARY, "$\\alpha_1$=60°"), (120, SECONDARY, "$\\alpha_2$=120°")):
        a = np.deg2rad(alpha_deg)
        vout = np.where(((th2 >= a) & (th2 <= np.pi)) | ((th2 >= np.pi + a) & (th2 <= 2 * np.pi)), vs, 0.0)
        ax_d.plot(np.degrees(th2), vout, color=color, lw=1.6, label=lab)
    ax_d.axhline(0, color=GREY, lw=0.8)
    ax_d.set_xlim(0, 360)
    ax_d.set_ylim(-340, 340)
    ax_d.set_xlabel("相位 (°)")
    ax_d.set_ylabel("负载电压 $v_L$ (V)")
    ax_d.legend(loc="lower left", fontsize=7.5, frameon=False)
    ax_d.grid(True, ls="--")
    ax_d.set_title("(c) 触发越晚，负载波形被切掉越多", fontsize=9.5)
    return save(fig, "2.21", "rc-diac-dimmer", output_dir)


def _diac_iv(output_dir: Path | None) -> Path:
    """DIAC 双向击穿特性：电压到约 30 V 就转折导通，正负半周对称。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    ax1.plot([0, 0.5], [0, 30], color=PRIMARY, lw=1.8)
    ax1.plot([0.5, 60], [30, 10], color=PRIMARY, lw=1.8)
    ax1.plot([0, -0.5], [0, -30], color=PRIMARY, lw=1.8)
    ax1.plot([-0.5, -60], [-30, -10], color=PRIMARY, lw=1.8)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.axhline(30, color=ORANGE, ls=":", lw=1.0)
    ax1.axhline(-30, color=ORANGE, ls=":", lw=1.0)
    ax1.text(3, 33, "击穿约 30 V", fontsize=8.5, color=ORANGE)
    ax1.annotate("转折后电压回落\n电流迅速增大", xy=(40, 13), xytext=(12, 42), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.text(-55, -43, "第三象限：对称", fontsize=8.5, color="#555555")
    ax1.set_xlim(-65, 65)
    ax1.set_ylim(-48, 55)
    ax1.set_xlabel("电流 $I$ (mA)")
    ax1.set_ylabel("端电压 $V$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) DIAC 双向负阻特性", fontsize=10)

    th = np.linspace(0, 2 * np.pi, 1200)
    alpha = np.deg2rad(90)
    vc = np.where(((th < alpha) | ((th > np.pi) & (th < np.pi + alpha))),
                  30 * np.sin(th / alpha * np.pi / 2), 2.0)
    ax2.plot(np.degrees(th), vc, color=PRIMARY, lw=1.6, label="电容电压 $v_C$")
    for x in (90, 270):
        ax2.annotate("", xy=(x, 28), xytext=(x, -28),
                     arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.4))
    ax2.text(96, 20, "触发脉冲", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(-40, 40)
    ax2.set_xlabel("相位 (°)")
    ax2.set_ylabel("电压 (V)")
    ax2.legend(loc="lower right", fontsize=8, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 正负半周各给一次对称触发", fontsize=10)
    return save(fig, "2.21", "diac-iv", output_dir)


def _pulse_transformer(output_dir: Path | None) -> Path:
    """脉冲变压器触发：控制侧与主电路侧电气隔离，只传脉冲。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3, width_ratios=[1.25, 1.0])

    def trig(d):
        d += elm.SourcePulse().at((0, 0.9)).up().to((0, 2.5)).label("控制脉冲", loc="left")
        d += elm.Line().at((0, 2.5)).right().to((1.9, 2.5))
        d += elm.Line().at((0, 0.9)).right().to((1.9, 0.9))
        tr = d.add(elm.Transformer(t1=4, t2=4).at((1.9, 0.9)))
        # 二次侧：上端经 R_g 接门极，下端接阴极
        d += elm.Line().at(tr.absanchors["s1"]).right().to((3.5, 2.5))
        d += elm.Resistor().at((3.5, 2.5)).right().length(0.8).label("$R_g$", loc="top")
        scr = d.add(elm.SCR().at((4.8, 2.5)).down().length(1.4).label("SCR", loc="bottom"))
        gate = scr.absanchors["gate"]
        d += elm.Line().at((4.3, 2.5)).down().to((4.3, gate[1]))
        d += elm.Line().at((4.8, 2.5)).right().to((5.5, 2.5))
        d += elm.Dot(open=True).at((5.5, 2.5))
        d += elm.Label().at((5.75, 2.5)).label("接主电路", fontsize=8)
        d += elm.Line().at(scr.absanchors["end"]).down().to((4.8, 0.9))
        d += elm.Line().at((4.8, 0.9)).left().to(tr.absanchors["s2"])

    circuit(ax1, trig, fontsize=8)
    ax1.axvline(2.45, color=ORANGE, ls="--", lw=1.2)
    ax1.text(1.0, 3.35, "控制侧（低压）", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(4.2, 3.35, "主电路侧（高压）", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(2.55, 0.35, "隔离边界", fontsize=8, color=ORANGE)
    ax1.set_title("(a) 脉冲变压器隔离触发", fontsize=10)

    t = np.linspace(0, 4, 600)
    pri = np.where((t >= 1) & (t <= 1.6), 1.0, 0.0)
    sec = np.where((t >= 1.02) & (t <= 1.62), 1.0, 0.0)
    ax2.plot(t, pri, color=PRIMARY, lw=1.8, label="一次侧脉冲")
    ax2.plot(t, sec - 1.6, color=SECONDARY, lw=1.8, label="二次侧脉冲（隔离后）")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axhline(-1.6, color=GREY, lw=0.8)
    ax2.text(2.2, 0.35, "两侧无电气连接", fontsize=8.5, color="#555555")
    ax2.text(2.2, -1.25, "脉冲形状保留，共模干扰被隔开", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-2.2, 1.4)
    ax2.set_xlabel("时间（示意）")
    ax2.set_yticks([])
    ax2.legend(loc="upper right", fontsize=7.5, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 一次、二次脉冲对照", fontsize=10)
    return save(fig, "2.21", "pulse-transformer", output_dir)


def _controlled_rectifier(output_dir: Path | None) -> Path:
    """可控整流：半波、全波桥、三相全控桥波形与 V_dc 随 alpha 的曲线。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=3.0)
    alpha = np.deg2rad(60)
    th = np.linspace(0, 2 * np.pi, 1600)
    deg = np.degrees(th)

    ax = axes[0]
    vin = np.sin(th)
    vout = np.where((th >= alpha) & (th <= np.pi), vin, 0.0)
    ax.plot(deg, vin, color=GREY, ls="--", lw=1.0)
    ax.plot(deg, vout, color=PRIMARY, lw=1.8)
    ax.fill_between(deg, 0, vout, color=PRIMARY, alpha=0.15, lw=0)
    ax.axvline(60, color=ORANGE, ls=":", lw=1.1)
    ax.text(63, 0.82, "$\\alpha$=60°", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 360)
    ax.set_ylim(-1.15, 1.15)
    ax.set_xlabel("相位 (°)")
    ax.set_ylabel("$v/V_m$")
    ax.grid(True, ls="--")
    ax.set_title("(a) 单相半波：$V_{dc}=V_m(1+\\cos\\alpha)/(2\\pi)$", fontsize=9.5)

    ax = axes[1]
    vout = np.where(((th >= alpha) & (th <= np.pi)) | ((th >= np.pi + alpha) & (th <= 2 * np.pi)),
                    np.abs(vin), 0.0)
    ax.plot(deg, vin, color=GREY, ls="--", lw=1.0)
    ax.plot(deg, vout, color=PRIMARY, lw=1.8)
    ax.fill_between(deg, 0, vout, color=PRIMARY, alpha=0.15, lw=0)
    for x in (60, 240):
        ax.axvline(x, color=ORANGE, ls=":", lw=1.1)
    ax.text(63, 0.82, "$\\alpha$", fontsize=9, color=ORANGE)
    ax.set_xlim(0, 360)
    ax.set_ylim(-1.15, 1.15)
    ax.set_xlabel("相位 (°)")
    ax.set_ylabel("$v_d/V_m$")
    ax.grid(True, ls="--")
    ax.set_title("(b) 单相全波桥：$V_{dc}=V_m(1+\\cos\\alpha)/\\pi$", fontsize=9.5)

    ax = axes[2]
    a_deg = 30.0
    v3 = np.zeros_like(deg)
    for k in range(6):
        start = k * 60 + a_deg
        stop = (k + 1) * 60 + a_deg
        mask = (deg >= start) & (deg <= stop)
        v3[mask] = np.cos(np.deg2rad(deg[mask] - k * 60 - 30))
    mask = deg <= 360
    ax.plot(deg[mask], v3[mask], color=PRIMARY, lw=1.8)
    ax.fill_between(deg[mask], 0, v3[mask], color=PRIMARY, alpha=0.15, lw=0)
    ax.axvline(a_deg, color=ORANGE, ls=":", lw=1.1)
    ax.text(33, 0.95, "$\\alpha$=30°", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("相位 (°)")
    ax.set_ylabel("$v_d/V_{LL,peak}$")
    ax.grid(True, ls="--")
    ax.set_title("(c) 三相全控桥：每 60° 换相一次", fontsize=9.5)

    ax = axes[3]
    a = np.linspace(0, np.pi, 400)
    ax.plot(np.degrees(a), (1 + np.cos(a)) / (2 * np.pi), color=SKY, lw=1.8, label="半波")
    ax.plot(np.degrees(a), (1 + np.cos(a)) / np.pi, color=PRIMARY, lw=1.8, label="全波桥")
    ax.plot(np.degrees(a), 3 * np.sqrt(3) / np.pi * np.cos(a), color=SECONDARY, lw=1.8, label="三相全控桥")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(90, color=GREY, ls="--", lw=0.9)
    ax.set_xlim(0, 180)
    ax.set_ylim(-0.4, 1.8)
    ax.set_xlabel("触发延迟角 $\\alpha$ (°)")
    ax.set_ylabel("$V_{dc}/V_m$")
    ax.legend(loc="upper right", fontsize=7.5, frameon=False)
    ax.grid(True, ls="--")
    ax.set_title("(d) 触发越晚，平均直流越低", fontsize=9.5)
    return save(fig, "2.21", "controlled-rectifier", output_dir)


def _dimmer_90deg(output_dir: Path | None) -> Path:
    """算一遍：alpha=90° 调光器，V_o(rms)=155.6 V，P=242 W（全导通 484 W 的一半）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    deg = np.linspace(0, 360, 1600)
    th = np.deg2rad(deg)
    vin = 311.1 * np.sin(th)
    vout = np.where(((deg >= 90) & (deg <= 180)) | ((deg >= 270) & (deg <= 360)), vin, 0.0)
    ax1.plot(deg, vin, color=GREY, ls="--", lw=1.0, label="输入 220 V 有效值")
    ax1.plot(deg, vout, color=PRIMARY, lw=1.8, label="灯两端电压")
    ax1.fill_between(deg, 0, vout, color=PRIMARY, alpha=0.14, lw=0)
    for x in (90, 270):
        ax1.axvline(x, color=ORANGE, ls=":", lw=1.1)
    ax1.text(94, 240, "$\\alpha$=90°", fontsize=8.5, color=ORANGE)
    ax1.text(180, -368, "有效值 155.6 V（全导通 220 V 的 70.7%）", ha="center", fontsize=8.3, color=PRIMARY)
    ax1.set_xlim(0, 360)
    ax1.set_ylim(-395, 350)
    ax1.set_xlabel("相位 (°)")
    ax1.set_ylabel("电压 (V)")
    ax1.legend(loc="upper right", fontsize=7.5, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 触发角 90° 时每半周只导通一半", fontsize=9.5)

    a = np.linspace(0, np.pi, 500)
    p = 220.0 ** 2 / 100.0 * (1 / np.pi) * (np.pi - a + np.sin(2 * a) / 2)
    ax2.plot(np.degrees(a), p, color=PRIMARY, lw=2.0)
    ax2.plot([90], [242], "o", color=SECONDARY, ms=7)
    ax2.annotate("$\\alpha$=90°：242 W", xy=(90, 242), xytext=(98, 330), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.plot([0], [484], "o", color=GREEN, ms=6)
    ax2.annotate("全导通：484 W", xy=(0, 484), xytext=(35, 520), fontsize=8.5, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.axhline(242, color=GREY, ls=":", lw=1.0)
    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 560)
    ax2.set_xlabel("触发角 $\\alpha$ (°)")
    ax2.set_ylabel("负载功率 (W)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 功率随触发角下降：$R_L=100\\ \\Omega$", fontsize=9.5)
    return save(fig, "2.21", "dimmer-90deg-example", output_dir)


def _pmos_structure(output_dir: Path | None) -> Path:
    """功率 MOSFET 结构：垂直导电、栅氧绝缘、单极性导电。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6, width_ratios=[1.15, 1.0])

    ax1.add_patch(mp.Rectangle((0.3, 0.15), 3.4, 0.18, facecolor=GREY, edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((0.3, 0.33), 3.4, 0.4, facecolor="#7fb3d5", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((0.3, 0.73), 3.4, 1.45, facecolor="#d6eaf8", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((0.3, 2.18), 1.35, 0.72, facecolor="#f5cba7", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((2.35, 2.18), 1.35, 0.72, facecolor="#f5cba7", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((0.45, 2.62), 0.75, 0.28, facecolor="#2e86c1", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((2.80, 2.62), 0.75, 0.28, facecolor="#2e86c1", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((1.65, 2.90), 1.55, 0.10, facecolor="#eeeeee", edgecolor="#333333", lw=0.8))
    ax1.add_patch(mp.Rectangle((1.65, 3.00), 1.55, 0.22, facecolor=ORANGE, edgecolor="#333333", lw=0.8, alpha=0.75))

    ax1.text(2.0, 0.24, "漏极 D（底部金属）", ha="center", va="center", fontsize=7.2, color="white")
    ax1.text(2.0, 0.53, "N+ 衬底", ha="center", va="center", fontsize=8)
    ax1.text(0.42, 1.35, "N- 漂移区\n（承受耐压）", ha="left", va="center", fontsize=8.0)
    ax1.text(0.97, 2.42, "P 体区", ha="center", va="center", fontsize=7.5)
    ax1.text(3.02, 2.42, "P 体区", ha="center", va="center", fontsize=7.5)
    ax1.text(0.82, 2.76, "N+ 源极", ha="center", va="center", fontsize=7.0)
    ax1.text(3.17, 2.76, "N+ 源极", ha="center", va="center", fontsize=7.0)
    ax1.text(2.42, 3.38, "栅极 G（SiO2 绝缘）", ha="center", fontsize=8.0, color="#8a5a00")
    ax1.annotate("", xy=(2.0, 0.75), xytext=(2.0, 2.85),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax1.text(2.22, 1.7, "电流垂直流动", fontsize=8.3, color=PRIMARY, rotation=90, va="center")
    ax1.text(0.32, 3.35, "源极 S 在顶部", fontsize=8.0, color="#333333")
    ax1.set_xlim(0.15, 3.85)
    ax1.set_ylim(0.05, 3.62)
    ax1.axis("off")
    ax1.set_title("(a) VDMOS 剖面：电流从上往下走", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    feats = [
        (8.2, "垂直导电结构\n电流沿垂直方向流动\n耐压与电流容量更高", "#EAF2F8", PRIMARY),
        (5.0, "栅极绝缘（SiO2）\n输入阻抗极高\n所需驱动功率很小", "#FFF4E0", ORANGE),
        (1.8, "单极性导电\n只靠多数载流子\n无少子存储，关断快", "#E8F5EE", GREEN),
    ]
    for y, txt, fc, ec in feats:
        _box(ax2, 5.0, y, 8.6, 2.2, txt, fc, ec, 8.8)
    ax2.set_title("(b) 三个结构特点", fontsize=9.5)
    return save(fig, "2.21", "pmos-structure", output_dir)


def _rdson_bv(output_dir: Path | None) -> Path:
    """导通电阻：耐压越高 R_DS(on) 越大；正温度系数使并联自动均流。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    bv = np.logspace(np.log10(30), np.log10(1000), 300)
    ron = 0.3 * (bv / 30.0) ** 2.5
    ax1.loglog(bv, ron, color=PRIMARY, lw=2.0)
    for b, lab, off, ha in ((100, "100 V：约 6", (8, -20), "left"),
                            (600, "600 V：约 540", (-8, 16), "right")):
        r = 0.3 * (b / 30.0) ** 2.5
        ax1.plot([b], [r], "o", color=SECONDARY, ms=6)
        ax1.annotate(lab, xy=(b, r), xytext=off, textcoords="offset points", ha=ha,
                     fontsize=8.5, color=SECONDARY)
    ax1.text(38, 1500, "耐压每升 10 倍\n$R_{DS(on)}$ 约升 300 倍", fontsize=8.5, color=PRIMARY)
    ax1.set_xlim(30, 1000)
    ax1.set_ylim(0.1, 5000)
    ax1.set_xticks([30, 100, 300, 1000])
    ax1.set_xticklabels(["30", "100", "300", "1000"])
    ax1.set_yticks([0.1, 1, 10, 100, 1000], ["0.1", "1", "10", "100", "1000"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("击穿电压 (V)")
    ax1.set_ylabel("比导通电阻 $R_{on,sp}$ ($m\\Omega\\cdot$cm$^2$，示意)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 耐压越高，漂移区电阻越大", fontsize=10)

    temp = np.linspace(-40, 175, 300)
    ax2.plot(temp, 1 + 0.006 * (temp - 25), color=PRIMARY, lw=2.0)
    ax2.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.axvline(25, color=GREY, ls=":", lw=1.0)
    ax2.text(2, 0.68, "正温度系数：越热电阻越大\n并联时电流自动流向较冷的管子", fontsize=8.0, color=PRIMARY)
    ax2.set_xlim(-40, 175)
    ax2.set_ylim(0.5, 2.2)
    ax2.set_xlabel("结温 (°C)")
    ax2.set_ylabel("归一化 $R_{DS(on)}$")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 天然均流，方便多管并联", fontsize=10)
    return save(fig, "2.21", "rdson-bv", output_dir)


def _mosfet_switching(output_dir: Path | None) -> Path:
    """开关特性：栅极电荷曲线有米勒平台，开关过程无少子存储。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    q = np.linspace(0, 60, 500)
    vgs = np.where(q < 3, 3.0 / 3 * q,
                   np.where(q < 5, 3.0 + (q - 3) * 0.75,
                            np.where(q < 35, 4.5, 4.5 + (q - 35) * 5.5 / 25)))
    ax1.plot(q, vgs, color=PRIMARY, lw=2.0)
    ax1.axvspan(5, 35, color=SKY, alpha=0.22, lw=0)
    ax1.text(20, 5.3, "米勒平台：栅漏电容充电\n$V_{GS}$ 几乎不变", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.annotate("$Q_{gd}$", xy=(20, 4.5), xytext=(20, 2.2), ha="center", fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.axhline(10, color=GREY, ls=":", lw=1.0)
    ax1.text(58, 10.3, "驱动电压 10 V", ha="right", fontsize=8.0, color="#555555")
    ax1.set_xlim(0, 60)
    ax1.set_ylim(0, 11.5)
    ax1.set_xlabel("栅极电荷 $Q_g$ (nC)")
    ax1.set_ylabel("$V_{GS}$ (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 栅极电荷曲线与米勒平台", fontsize=10)

    t = np.linspace(0, 4, 800)
    vgs2 = 10 / (1 + np.exp(-8 * (t - 1.0)))
    vds = 400 / (1 + np.exp(10 * (t - 1.35)))
    idc = 10 / (1 + np.exp(-10 * (t - 1.35)))
    ax2.plot(t, vgs2, color=PRIMARY, lw=1.7, label="$V_{GS}$ (V)")
    ax2.plot(t, vds, color=SECONDARY, lw=1.7, label="$V_{DS}$ (V)")
    ax2.plot(t, idc * 40, color=GREEN, lw=1.7, label="$I_D$ (A，放大 40 倍)")
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.axvline(1.35, color=GREY, ls=":", lw=1.0)
    ax2.text(1.0, 430, "栅压先升", ha="center", fontsize=8.0, color="#555555")
    ax2.text(2.05, 430, "电流上升、电压下降", ha="center", fontsize=8.0, color="#555555")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-20, 470)
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("电压 (V) / 电流（缩放）")
    ax2.legend(loc="center right", fontsize=7.5, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 开通波形：电压、电流交叉才有开关损耗", fontsize=10)
    return save(fig, "2.21", "mosfet-switching", output_dir)


def _mosfet_igbt_section(output_dir: Path | None) -> Path:
    """MOSFET 与 IGBT 剖面对比：IGBT 底部多一层 P+ 注入，靠电导调制降低导通压降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.8)

    def draw_base(ax, igbt):
        ax.add_patch(mp.Rectangle((0.3, 0.15), 3.4, 0.18, facecolor=GREY, edgecolor="#333333", lw=0.8))
        if igbt:
            ax.add_patch(mp.Rectangle((0.3, 0.33), 3.4, 0.5, facecolor="#e6b0aa", edgecolor="#333333", lw=0.8))
            ax.text(2.0, 0.58, "P+ 集电极（注入空穴）", ha="center", va="center", fontsize=7.6)
            ax.add_patch(mp.Rectangle((0.3, 0.83), 3.4, 1.35, facecolor="#d6eaf8", edgecolor="#333333", lw=0.8))
        else:
            ax.add_patch(mp.Rectangle((0.3, 0.33), 3.4, 0.4, facecolor="#7fb3d5", edgecolor="#333333", lw=0.8))
            ax.text(2.0, 0.53, "N+ 衬底", ha="center", va="center", fontsize=8.0)
            ax.add_patch(mp.Rectangle((0.3, 0.73), 3.4, 1.45, facecolor="#d6eaf8", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((0.3, 2.18), 1.35, 0.72, facecolor="#f5cba7", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((2.35, 2.18), 1.35, 0.72, facecolor="#f5cba7", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((0.45, 2.62), 0.75, 0.28, facecolor="#2e86c1", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((2.80, 2.62), 0.75, 0.28, facecolor="#2e86c1", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((1.65, 2.90), 1.55, 0.10, facecolor="#eeeeee", edgecolor="#333333", lw=0.8))
        ax.add_patch(mp.Rectangle((1.65, 3.00), 1.55, 0.22, facecolor=ORANGE, edgecolor="#333333", lw=0.8, alpha=0.75))
        ax.text(0.82, 2.76, "N+", ha="center", va="center", fontsize=7.5)
        ax.text(3.17, 2.76, "N+", ha="center", va="center", fontsize=7.5)
        ax.text(0.62, 2.40, "P 体", ha="center", va="center", fontsize=6.8)
        ax.text(3.38, 2.40, "P 体", ha="center", va="center", fontsize=6.8)
        ax.text(2.42, 3.38, "栅极 G（SiO2 绝缘）", ha="center", fontsize=7.8, color="#8a5a00")
        ax.set_xlim(0.15, 3.85)
        ax.set_ylim(0.05, 3.62)
        ax.axis("off")

    draw_base(ax1, False)
    arrow(ax1, (2.0, 2.85), (2.0, 0.6), color=PRIMARY, lw=1.8)
    ax1.text(2.20, 1.75, "电子流", fontsize=8.2, color=PRIMARY, rotation=90, va="center")
    ax1.text(0.42, 1.45, "N- 漂移区", ha="left", va="center", fontsize=7.8)
    ax1.text(0.32, 0.02, "漏极 D（底部）", fontsize=7.8, color="#333333")
    ax1.set_title("(a) 功率 MOSFET：单极性导电", fontsize=9.8)

    draw_base(ax2, True)
    arrow(ax2, (1.35, 2.85), (1.35, 0.55), color=PRIMARY, lw=1.6)
    ax2.text(1.18, 1.75, "电子", fontsize=8.0, color=PRIMARY, rotation=90, va="center")
    arrow(ax2, (2.75, 0.95), (2.75, 2.55), color=SECONDARY, lw=1.6)
    ax2.text(2.95, 1.75, "空穴", fontsize=8.0, color=SECONDARY, rotation=90, va="center")
    ax2.text(0.42, 1.45, "N- 漂移区", ha="left", va="center", fontsize=7.8)
    ax2.text(0.32, 0.02, "集电极 C（底部）", fontsize=7.8, color="#333333")
    ax2.set_title("(b) IGBT：MOS 输入 + 双极输出", fontsize=9.8)
    return save(fig, "2.21", "mosfet-igbt-section", output_dir)


def _power_freq_map(output_dir: Path | None) -> Path:
    """功率-频率平面上的器件适用范围。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=4.1)
    regions = [
        (1.4, 2.4, 5.6, 7.2, "SCR / GTO\n大功率、低频", SKY, 0.35),
        (3.3, 5.2, 2.6, 6.8, "IGBT\n中高压、中大功率", PRIMARY, 0.28),
        (4.5, 5.9, 1.0, 4.2, "Si MOSFET\n高频、中小功率", GREEN, 0.28),
        (4.8, 6.4, 3.4, 6.2, "SiC MOSFET\n高压高频", ORANGE, 0.26),
        (5.7, 7.1, 0.6, 3.2, "GaN\n超高频、中小功率", SECONDARY, 0.26),
    ]
    for x0, x1, y0, y1, txt, color, alpha in regions:
        ax.add_patch(mp.FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                       boxstyle="round,pad=0.02,rounding_size=0.18",
                                       facecolor=color, alpha=alpha, edgecolor=color, lw=1.3))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, txt, ha="center", va="center", fontsize=8.8)
    ax.set_xlim(0.8, 7.3)
    ax.set_ylim(0, 8.0)
    ticks = [0, 1, 2, 3, 4, 5, 6, 7]
    labels = ["1", "10", "100", "1k", "10k", "100k", "1M", "10M"]
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.set_xlabel("开关频率 (Hz)")
    ax.set_ylabel("功率等级 (W)")
    ax.grid(True, ls="--")
    ax.text(0.9, 7.62, "高压大电流时 MOSFET 的 $R_{DS(on)}$ 迅速变大，IGBT 的 $V_{CE(sat)}$ 近似恒定",
            fontsize=8.0, color="#333333")
    ax.set_title("功率-频率平面：不同器件的适用区域（示意）", fontsize=10)
    return save(fig, "2.21", "power-freq-map", output_dir)


def _conduction_loss_cmp(output_dir: Path | None) -> Path:
    """导通压降与损耗对比：小电流 MOSFET 低，大电流 IGBT 低。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    i = np.linspace(0, 200, 400)
    v_mos = 0.05 * i
    v_igbt = 1.5 + 0.02 * i
    ax1.plot(i, v_mos, color=PRIMARY, lw=1.9, label="MOSFET：$I_D R_{DS(on)}$")
    ax1.plot(i, v_igbt, color=SECONDARY, lw=1.9, label="IGBT：$V_{CE(sat)}+r I_C$")
    ax1.plot([50], [2.5], "o", color=GREEN, ms=6)
    ax1.annotate("交点约 50 A", xy=(50, 2.5), xytext=(70, 1.0), fontsize=8.5, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.text(5, 9.6, "小电流：MOSFET 压降更低", fontsize=8.2, color=PRIMARY)
    ax1.text(105, 4.5, "大电流：IGBT 更低", fontsize=8.2, color=SECONDARY)
    ax1.set_xlim(0, 200)
    ax1.set_ylim(0, 12)
    ax1.set_xlabel("导通电流 (A)")
    ax1.set_ylabel("导通压降 (V)")
    ax1.legend(loc="lower right", fontsize=7.5, frameon=False)
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 导通压降：电阻性 vs 近似恒压", fontsize=10)

    p_mos = v_mos * i
    p_igbt = v_igbt * i
    ax2.plot(i, p_mos, color=PRIMARY, lw=1.9, label="MOSFET：$I_D^2R_{DS(on)}$")
    ax2.plot(i, p_igbt, color=SECONDARY, lw=1.9, label="IGBT：$I_C V_{CE(sat)}$")
    ax2.plot([100], [500], "o", color=PRIMARY, ms=6)
    ax2.plot([100], [350], "o", color=SECONDARY, ms=6)
    ax2.annotate("100 A：500 W", xy=(100, 500), xytext=(105, 780), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("100 A：350 W", xy=(100, 350), xytext=(105, 190), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 200)
    ax2.set_ylim(0, 1000)
    ax2.set_xlabel("导通电流 (A)")
    ax2.set_ylabel("导通损耗 (W)")
    ax2.legend(loc="upper left", fontsize=7.5, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 大电流时 IGBT 导通损耗更低", fontsize=10)
    return save(fig, "2.21", "conduction-loss-cmp", output_dir)


def _wbg_bandgap(output_dir: Path | None) -> Path:
    """宽禁带半导体：Si / SiC / GaN 的禁带宽度与关键物性对比。"""
    fig, axes = panel_grid(4, width=2.8, height=3.1)
    mats = ["Si", "SiC", "GaN"]
    colors = [GREY, PRIMARY, SECONDARY]
    eg = [1.12, 3.26, 3.4]

    ax = axes[0]
    for k, (m, e, c) in enumerate(zip(mats, eg, colors)):
        ax.add_patch(mp.Rectangle((k - 0.32, -1.2), 0.64, 1.2, facecolor=c, alpha=0.35, edgecolor=c))
        ax.add_patch(mp.Rectangle((k - 0.32, e), 0.64, 1.2, facecolor=c, alpha=0.65, edgecolor=c))
        ax.annotate("", xy=(k, e), xytext=(k, 0),
                    arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
        ax.text(k, e / 2, "%.2f" % e, ha="center", va="center", fontsize=8.0,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.text(0, 2.0, "导带", ha="center", va="center", fontsize=7.5, color="#333333")
    ax.text(0, -0.6, "价带", ha="center", va="center", fontsize=7.5, color="#333333")
    ax.set_xticks(range(3), mats)
    ax.set_xlim(-0.55, 2.55)
    ax.set_ylim(-1.4, 5.2)
    ax.set_ylabel("能量 (eV)")
    ax.set_title("(a) 禁带宽度 $E_g$ (eV)", fontsize=9.2)

    metrics = [
        ("(b) 击穿场强 (MV/cm)", [0.3, 3.0, 3.3], 3.8),
        ("(c) 热导率 (W/cm·K)", [1.5, 4.9, 1.3], 5.6),
        ("(d) 饱和漂移速度 ($10^7$ cm/s)", [1.0, 2.0, 2.5], 3.0),
    ]
    for ax, (title, vals, ymax) in zip(axes[1:], metrics):
        ax.bar(range(3), vals, color=colors, width=0.62)
        for k, v in enumerate(vals):
            ax.text(k, v + ymax * 0.03, ("%.1f" % v) if v >= 1 else ("%.2f" % v),
                    ha="center", fontsize=8.0)
        ax.set_xticks(range(3), mats)
        ax.set_ylim(0, ymax)
        ax.grid(True, axis="y", ls="--")
        ax.set_title(title, fontsize=9.0)
    return save(fig, "2.21", "wbg-bandgap", output_dir)


def _sic_vs_si(output_dir: Path | None) -> Path:
    """SiC 相比 Si：同耐压下比导通电阻低约两个数量级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    bv = np.logspace(np.log10(100), np.log10(10000), 300)
    si = 0.3 * (bv / 30.0) ** 2.5
    sic = si / 300.0
    ax1.loglog(bv, si, color=GREY, lw=1.9, label="Si 理论极限")
    ax1.loglog(bv, sic, color=PRIMARY, lw=2.0, label="SiC 理论极限")
    ax1.axvline(1200, color=ORANGE, ls=":", lw=1.0)
    ax1.text(1250, 2, "1200 V", fontsize=8.5, color=ORANGE)
    ax1.set_xlim(100, 10000)
    ax1.set_ylim(1, 2e5)
    ax1.set_xticks([100, 300, 1000, 3000, 10000])
    ax1.set_xticklabels(["100", "300", "1k", "3k", "10k"])
    ax1.set_yticks([1, 10, 100, 1000, 10000, 100000], ["1", "10", "100", "1k", "10k", "100k"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("击穿电压 (V)")
    ax1.set_ylabel("比导通电阻 $R_{on,sp}$ ($m\\Omega\\cdot$cm$^2$，示意)")
    ax1.legend(loc="lower right", fontsize=8, frameon=False)
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("(a) 同耐压下 SiC 漂移区更薄、电阻更低", fontsize=9.8)

    ax2.barh([1, 0], [300, 1], color=[GREY, PRIMARY], height=0.5)
    ax2.set_yticks([1, 0], ["Si", "SiC"])
    ax2.set_xscale("log")
    ax2.set_xlim(0.5, 6000)
    ax2.set_ylim(-0.6, 1.6)
    ax2.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1000"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.text(360, 1.0, "约 300 倍", ha="left", va="center", fontsize=8.8, color=GREY)
    ax2.text(1.15, 0.0, "1 倍", ha="left", va="center", fontsize=8.8, color=PRIMARY)
    ax2.set_xlabel("1200 V 等级比导通电阻（相对 SiC，对数刻度）")
    ax2.grid(True, axis="x", which="both", ls="--")
    ax2.set_title("(b) 1200 V 等级：Si 约为 SiC 的 300 倍", fontsize=9.8)
    return save(fig, "2.21", "sic-vs-si", output_dir)


def _gan_frequency(output_dir: Path | None) -> Path:
    """GaN 的超高频优势与更小的栅极驱动损耗。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    names = ["晶闸管 / GTO", "IGBT", "Si MOSFET", "SiC MOSFET", "GaN"]
    lo = [50, 1e3, 2e4, 5e4, 2e5]
    hi = [1e3, 5e4, 1e6, 2e6, 1e7]
    colors = [SKY, PRIMARY, GREEN, ORANGE, SECONDARY]
    for k, (l, h, c) in enumerate(zip(lo, hi, colors)):
        ax1.plot([l, h], [k, k], color=c, lw=7, solid_capstyle="round", alpha=0.75)
    ax1.set_yticks(range(len(names)), names)
    ax1.set_xscale("log")
    ax1.set_xlim(30, 2e7)
    ax1.set_xticks([100, 1e3, 1e4, 1e5, 1e6, 1e7], ["100", "1k", "10k", "100k", "1M", "10M"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("典型开关频率 (Hz，对数刻度)")
    ax1.grid(True, axis="x", which="both", ls="--")
    ax1.set_title("(a) 器件典型开关频率范围", fontsize=10)

    f = np.logspace(4, 7, 400)
    for qg, c, lab in ((30e-9, GREY, "Si MOSFET：$Q_g$=30 nC"),
                       (15e-9, PRIMARY, "SiC MOSFET：$Q_g$=15 nC"),
                       (5e-9, SECONDARY, "GaN：$Q_g$=5 nC")):
        ax2.loglog(f, qg * 10 * f, color=c, lw=1.9, label=lab)
    ax2.axvline(1e6, color=ORANGE, ls=":", lw=1.0)
    ax2.text(1.1e6, 2e-3, "1 MHz", fontsize=8.5, color=ORANGE)
    ax2.set_xlim(1e4, 1e7)
    ax2.set_ylim(1e-3, 3)
    ax2.set_xticks([1e4, 1e5, 1e6, 1e7], ["10k", "100k", "1M", "10M"])
    ax2.set_yticks([1e-3, 1e-2, 1e-1, 1e0], ["0.001", "0.01", "0.1", "1"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("开关频率 (Hz)")
    ax2.set_ylabel("栅极驱动损耗 (W)")
    ax2.legend(loc="upper left", fontsize=7.2, frameon=False)
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 栅极电荷小，高频驱动损耗低", fontsize=10)
    return save(fig, "2.21", "gan-frequency", output_dir)


def _gate_drive_block(output_dir: Path | None) -> Path:
    """全控器件栅极驱动链路：低压控制、隔离、强驱动到栅极。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=2.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    blocks = [
        (1.4, "控制逻辑\n3.3 V / 5 V", "#EAF2F8", PRIMARY),
        (4.4, "隔离级\n光耦 / 脉冲变压器", "#FFF4E0", ORANGE),
        (7.4, "栅极驱动器\n+15 V / -5 V\n峰值充放电电流", "#EAF2F8", PRIMARY),
        (10.4, "MOSFET / IGBT\n栅极", "#E8F5EE", GREEN),
    ]
    for x, txt, fc, ec in blocks:
        _box(ax, x, 3.2, 2.6, 1.7, txt, fc, ec, 8.4)
    for x0, x1 in ((2.75, 3.05), (5.75, 6.05), (8.75, 9.05)):
        arrow(ax, (x0, 3.2), (x1, 3.2), color="#333333", lw=1.4)
    ax.plot([2.95, 2.95], [0.6, 4.8], color=ORANGE, ls="--", lw=1.2)
    ax.text(2.95, 5.0, "电气隔离边界", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(1.4, 1.4, "控制侧（低压）", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(8.4, 1.4, "主电路侧（高压）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(6.0, 0.35, "驱动要求：足够的正 / 负栅压、足够的充放电电流、主电路与控制电路电气隔离",
            ha="center", fontsize=8.3, color="#333333")
    ax.set_title("栅极驱动链路：低压控制到高压开关管", fontsize=10)
    return save(fig, "2.21", "gate-drive-block", output_dir)


def _protection_block(output_dir: Path | None) -> Path:
    """功率器件保护：过压、过流、过温三条采样-判断-动作回路。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    headers = [(2.0, "采样"), (6.0, "判断 / 手段"), (10.0, "保护动作")]
    for x, txt in headers:
        ax.text(x, 7.1, txt, ha="center", fontsize=9.2, color="#555555")
    rows = [
        (5.6, "关断电压尖峰", "RCD 钳位、TVS、压敏电阻", "把尖峰限制在耐压以内"),
        (3.7, "集电极 / 漏极电流", "去饱和检测、逐周期限流", "超限时快速关断"),
        (1.8, "结温 / 散热器温度", "热敏电阻、结温估算", "超温时降额或停机"),
    ]
    for y, a, b, c in rows:
        _box(ax, 2.0, y, 3.0, 1.25, a, "#EAF2F8", PRIMARY, 8.4)
        _box(ax, 6.0, y, 3.6, 1.25, b, "#FFF4E0", ORANGE, 8.4)
        _box(ax, 10.0, y, 3.2, 1.25, c, "#E8F5EE", GREEN, 8.4)
        arrow(ax, (3.55, y), (4.15, y), color="#333333", lw=1.2)
        arrow(ax, (7.85, y), (8.35, y), color="#333333", lw=1.2)
    ax.set_title("功率器件保护：过压、过流、过温三条回路", fontsize=10)
    return save(fig, "2.21", "protection-block", output_dir)


def _snubber(output_dir: Path | None) -> Path:
    """缓冲电路：RCD 钳位关断电压尖峰，RC 抑制 dv/dt 与振荡。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.2, 1.0])

    def rcd(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 4.0)).label("$V_{dc}$", loc="left")
        d += elm.Line().at((0, 4.0)).right().to((5.6, 4.0))
        d += elm.Resistor().at((5.6, 4.0)).down().length(0.9).label("$R_L$", loc="right")
        d += elm.Dot().at((5.6, 3.1))
        sw = d.add(elm.Switch().at((5.6, 3.1)).down().length(1.5).label("开关管 S", loc="right"))
        d += elm.Line().at(sw.absanchors["end"]).down().to((5.6, 0))
        d += elm.Line().at((5.6, 0)).left().to((0, 0))
        # RCD 支路：D 从开关上端到 X，C 与 R 并联到 +V 母线
        d += elm.Diode().at((5.6, 3.1)).left().length(1.4).label("$D$", loc="top")
        d += elm.Line().at((4.2, 3.1)).left().to((3.7, 3.1))
        d += elm.Capacitor().at((3.7, 3.1)).up().to((3.7, 4.0)).label("$C$", loc="left")
        d += elm.Line().at((3.7, 3.1)).left().to((2.9, 3.1))
        d += elm.Resistor().at((2.9, 3.1)).up().to((2.9, 4.0)).label("$R$", loc="right")

    circuit(ax1, rcd, fontsize=8)
    ax1.text(4.4, 0.55, "RCD 跨接在开关两端：关断时 D 导通，电流转入 C", ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("(a) RCD 缓冲电路", fontsize=10)

    t = np.linspace(0, 5, 800)
    v_no = np.where(t < 2.0, 2.0, np.where(t < 2.25, 2.0 + (880 - 2) * (t - 2.0) / 0.25,
                                            880 - (880 - 600) * np.exp(-(t - 2.25) * 3)))
    v_sn = np.where(t < 2.0, 2.0, np.where(t < 2.25, 2.0 + (650 - 2) * (t - 2.0) / 0.25, 650.0))
    ax2.plot(t, v_no, color=SECONDARY, lw=1.8, label="无缓冲：尖峰约 880 V")
    ax2.plot(t, v_sn, color=PRIMARY, lw=1.8, label="有 RCD：钳位在约 650 V")
    ax2.axhline(600, color=GREY, ls="--", lw=1.0)
    ax2.text(0.1, 570, "母线电压 600 V", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 5)
    ax2.set_ylim(0, 980)
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("$V_{CE}$ (V)")
    ax2.legend(loc="lower right", fontsize=7.8, frameon=False)
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 关断尖峰被钳位（RC 缓冲抑制 dv/dt）", fontsize=10)
    return save(fig, "2.21", "snubber", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _characteristics(output_dir),
        _scr_two_transistor(output_dir),
        _scr_trigger_timing(output_dir),
        _scr_trigger_ways(output_dir),
        _scr_turnoff(output_dir),
        _scr_commutation(output_dir),
        _tirac_quadrants(output_dir),
        _gto_turnoff_gain(output_dir),
        _thyristor_family(output_dir),
        _rc_diac_dimmer(output_dir),
        _diac_iv(output_dir),
        _pulse_transformer(output_dir),
        _controlled_rectifier(output_dir),
        _dimmer_90deg(output_dir),
        _pmos_structure(output_dir),
        _rdson_bv(output_dir),
        _mosfet_switching(output_dir),
        _mosfet_igbt_section(output_dir),
        _power_freq_map(output_dir),
        _conduction_loss_cmp(output_dir),
        _wbg_bandgap(output_dir),
        _sic_vs_si(output_dir),
        _gan_frequency(output_dir),
        _gate_drive_block(output_dir),
        _protection_block(output_dir),
        _snubber(output_dir),
    ]
