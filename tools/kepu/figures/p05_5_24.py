"""5.24 控制系统基本概念：反馈控制环与扰动注入点。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, PURPLE, panel_grid, save

CHAPTERS = ["5.24"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=10):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=1.3, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=4)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.5):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=10,
                                 color=color, linewidth=lw, zorder=2))


def _sum_point(ax, x, y, sign_top="+", sign_bottom="-"):
    ax.add_patch(Circle((x, y), 0.28, facecolor="white", edgecolor=PRIMARY,
                        linewidth=1.4, zorder=4))
    ax.text(x, y, "Σ", ha="center", va="center", fontsize=11, zorder=5)
    ax.text(x - 0.38, y + 0.30, sign_top, fontsize=11, color=PRIMARY)
    ax.text(x - 0.38, y - 0.42, sign_bottom, fontsize=11, color=SECONDARY)


def _feedback_loop(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.4, 5.8))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.text(0.15, 3.6, "参考 $r$", ha="left", va="center", fontsize=10)
    _arrow(ax, (0.95, 3.6), (1.72, 3.6))

    _sum_point(ax, 2.0, 3.6)
    ax.text(2.55, 4.30, "$e=r-Hy$", fontsize=8.6, color=OKABE_ITO["grey"])

    _arrow(ax, (2.28, 3.6), (2.9, 3.6))
    _box(ax, 2.9, 3.25, 1.55, 0.7, "控制器\n$G_c(s)$")
    _arrow(ax, (4.45, 3.6), (5.0, 3.6))

    _sum_point(ax, 5.25, 3.6, "+", "+")
    _arrow(ax, (5.53, 3.6), (6.15, 3.6))
    _box(ax, 6.15, 3.25, 1.55, 0.7, "被控对象\n$G(s)$")
    _arrow(ax, (7.7, 3.6), (8.5, 3.6))
    ax.text(8.6, 3.6, "输出 $y$", ha="left", va="center", fontsize=10)

    # 扰动
    ax.text(4.65, 5.65, "扰动 $d$", ha="center", fontsize=9.5, color=SECONDARY)
    _arrow(ax, (5.25, 5.4), (5.25, 3.9), color=SECONDARY)

    # 反馈通路
    ax.plot([8.05, 8.05], [3.6, 1.35], color=ACCENT, lw=1.4)
    ax.plot([8.05, 2.0], [1.35, 1.35], color=ACCENT, lw=1.4)
    _box(ax, 4.55, 1.0, 1.6, 0.7, "反馈网络\n$H(s)$", fc="#DFF1EA", ec=ACCENT)
    ax.plot([2.0, 2.0], [1.35, 3.32], color=ACCENT, lw=1.4)
    ax.text(3.05, 1.5, "反馈量 $Hy$", fontsize=8.5, color=ACCENT)

    ax.text(5.5, 6.05,
            "反馈控制环：比较 → 修正 → 作用 → 检测",
            ha="center", fontsize=12)
    ax.text(5.5, 0.45,
            "闭环增益 $\\Phi = \\frac{G_cG}{1+G_cGH}$：环路增益越大，误差越小，但相位裕度也越小",
            ha="center", fontsize=9.5)
    ax.text(5.5, -0.12,
            "稳定性看闭环极点：全部落在 $s$ 左半平面才收敛；工程上还要留足稳定裕度",
            ha="center", fontsize=8.8, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.24", "feedback-loop", output_dir)


def _control_common_skeleton(output_dir: Path | None = None) -> Path:
    """三个生活/工程例子对照共同骨架（章首概念）。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.4, 5.0))
    ax.set_xlim(0, 11.6)
    ax.set_ylim(-0.05, 6.5)
    ax.axis("off")
    ax.text(5.8, 6.22, "控制系统的共同骨架：被控量、期望值、修正机制",
            ha="center", va="center", fontsize=12)
    cards = [
        (0.3, "空调", "被控量：室温\n期望值：设定温度\n修正：压缩机功率"),
        (4.15, "巡航系统", "被控量：车速\n期望值：设定车速\n修正：油门开度"),
        (8.0, "锁相环 PLL", "被控量：输出相位\n期望值：参考相位\n修正：VCO 频率"),
    ]
    for x0, title, body in cards:
        ax.add_patch(Rectangle((x0, 2.95), 3.3, 2.85, facecolor="#F7F9FB",
                               edgecolor=GREY, lw=1.1, zorder=1))
        ax.add_patch(Rectangle((x0, 5.3), 3.3, 0.5, facecolor="#DCEEF8",
                               edgecolor=PRIMARY, lw=1.1, zorder=2))
        ax.text(x0 + 1.65, 5.55, title, ha="center", va="center",
                fontsize=10.5, color=PRIMARY, zorder=3)
        ax.text(x0 + 1.65, 4.12, body, ha="center", va="center",
                fontsize=9.8, linespacing=1.9, zorder=3)
        _arrow(ax, (x0 + 1.65, 2.95), (x0 + 1.65, 2.38), color=GREY, lw=1.3)
    ax.text(5.8, 2.12, "抽出共性：都有一个被控量、一个期望值、一个据此修正的机制",
            ha="center", va="center", fontsize=10, color="#333333")
    boxes = [
        (0.3, "参考 $r$", "#DCEEF8", PRIMARY),
        (2.55, "比较 $e=r-Hy$", "#F3E8F5", PURPLE),
        (4.8, "控制器 $G_c$", "#FDF0DC", ORANGE),
        (7.05, "对象 + 执行器", "#DFF1EA", ACCENT),
        (9.3, "被控量 $y$", "#DFF1EA", ACCENT),
    ]
    for x0, label, fc, ec in boxes:
        _box(ax, x0, 0.95, 1.85, 0.62, label, fc=fc, ec=ec, fs=9.5)
    for x0 in (2.15, 4.4, 6.65, 8.9):
        _arrow(ax, (x0, 1.26), (x0 + 0.4, 1.26), color=OKABE_ITO["black"], lw=1.4)
    ax.plot([11.15, 11.35, 11.35, 1.225], [1.26, 1.26, 0.35, 0.35], color=ACCENT, lw=1.3)
    _arrow(ax, (1.225, 0.35), (1.225, 0.95), color=ACCENT, lw=1.3)
    ax.text(6.3, 0.64, "检测 / 反馈 $H(s)$：把输出送回比较点",
            ha="center", va="center", fontsize=9, color=ACCENT)
    return save(fig, "5.24", "control-common-skeleton", output_dir)


def _signal_roles(output_dir: Path | None = None) -> Path:
    """把参考、被控量、控制量、扰动与误差对号入座。"""
    fig, (ax, ax2) = panel_grid(2, width=5.2, height=4.5, width_ratios=[1.3, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0.55, 5.7)
    ax.axis("off")
    ax.set_title("信号对号入座：谁是被控量、谁是扰动", fontsize=10)

    ax.text(0.1, 4.15, "参考 $r$（设定电压）", ha="left", va="center",
            fontsize=8.6, color=PRIMARY)
    _arrow(ax, (0.25, 3.8), (1.7, 3.8), color=PRIMARY, lw=2.0)
    _sum_point(ax, 2.0, 3.8)
    _arrow(ax, (2.28, 3.8), (2.9, 3.8), color=PURPLE, lw=2.0)
    ax.text(2.55, 4.48, "误差 $e$", ha="center", va="center",
            fontsize=8.6, color=PURPLE)
    _box(ax, 2.9, 3.45, 1.55, 0.7, "控制器\n$G_c(s)$", fs=9.5)
    _arrow(ax, (4.45, 3.8), (5.05, 3.8), color=ORANGE, lw=2.0)
    ax.text(4.72, 4.48, "控制量 $u$", ha="center", va="center",
            fontsize=8.6, color=ORANGE)
    _sum_point(ax, 5.3, 3.8, "+", "+")
    _arrow(ax, (5.3, 5.25), (5.3, 4.08), color=SECONDARY, lw=1.8)
    ax.text(5.3, 5.45, "扰动 $d$（负载突变）", ha="center", va="center",
            fontsize=8.6, color=SECONDARY)
    _arrow(ax, (5.58, 3.8), (6.15, 3.8), color=OKABE_ITO["black"], lw=1.5)
    _box(ax, 6.15, 3.45, 1.55, 0.7, "被控对象\n$G(s)$", fs=9.5)
    _arrow(ax, (7.7, 3.8), (8.7, 3.8), color=GREEN, lw=2.0)
    ax.text(8.2, 4.48, "被控量 $y$（输出电压）", ha="center", va="center",
            fontsize=8.6, color=GREEN)
    ax.plot([8.1, 8.1, 2.0], [3.8, 1.55, 1.55], color=ACCENT, lw=1.4)
    _arrow(ax, (2.0, 1.55), (2.0, 3.52), color=ACCENT, lw=1.4)
    _box(ax, 4.3, 1.2, 1.6, 0.7, "反馈网络\n$H(s)$", fc="#DFF1EA", ec=ACCENT, fs=9.5)
    ax.text(6.2, 1.8, "反馈量 $Hy$", fontsize=8.8, color=ACCENT)
    ax.text(5.0, 0.78, "扰动从对象输入端注入：补偿越靠近注入点越有效",
            ha="center", va="center", fontsize=8.3, color="#555555")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.set_title("四个信号 + 一个误差", fontsize=10)
    rows = [
        (PRIMARY, "$r$ / $R(s)$", "给定输入（参考）\n期望输出，如设定电压"),
        (GREEN, "$y$ / $Y(s)$", "被控量（输出）\n实际输出，如输出电压"),
        (ORANGE, "$u$ / $U(s)$", "控制量\n控制器输出，如占空比"),
        (SECONDARY, "$d$ / $D(s)$", "扰动量\n不希望的外来干扰"),
        (PURPLE, "$e$", "误差\n$e=r-Hy$，驱动修正"),
    ]
    for i, (c, sym, desc) in enumerate(rows):
        y = 4.95 - i * 0.95
        ax2.add_patch(Rectangle((0.25, y - 0.13), 0.26, 0.26, facecolor=c, edgecolor="none"))
        ax2.text(0.75, y, sym, ha="left", va="center", fontsize=9.5, color=c)
        ax2.text(2.7, y, desc, ha="left", va="center", fontsize=9, color="#333333",
                 linespacing=1.5)
    ax2.text(5.0, 0.5, "量纲统一后，建模与补偿才有正确起点",
             ha="center", va="center", fontsize=8.3, color="#555555")
    return save(fig, "5.24", "signal-roles", output_dir)


def _open_closed_compare(output_dir: Path | None = None) -> Path:
    """同一对象在扰动与参数漂移下：开环偏离 vs 闭环拉回。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.5)

    t = np.linspace(0, 8, 800)
    t0 = 2.0
    open_dev = np.where(t >= t0, -0.5, 0.0)
    ax1.plot(t, open_dev, color=SECONDARY, ls="--", lw=1.8, label="开环：偏 0.5 V 后不回")
    for gh, c, lab in ((1, PRIMARY, "闭环 GH=1：残余 0.25 V"),
                       (10, GREEN, "闭环 GH=10：残余 0.045 V")):
        dev = np.where(t >= t0, -0.5 / (1 + gh) * (1 - np.exp(-(t - t0) / 0.45)), 0.0)
        ax1.plot(t, dev, color=c, lw=1.8, label=lab)
    ax1.axvline(t0, color=GREY, ls=":", lw=1.0)
    ax1.text(t0 + 0.1, 0.13, "扰动阶跃", fontsize=8.5, color="#555555")
    ax1.text(0.15, -0.60, "开环：扰动直接叠在输出上，不会自愈",
             fontsize=8.3, color=SECONDARY)
    ax1.text(3.4, -0.36, "闭环：环路反向修正", fontsize=8.3, color=PRIMARY)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-0.68, 0.22)
    ax1.set_xlabel("时间（示意）")
    ax1.set_ylabel("输出偏差 (V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.set_title("(a) 负载扰动阶跃：开环偏离，闭环拉回", fontsize=9.8)

    tau = 0.35
    open_y = np.where(t >= t0, 0.9, 1.0)
    ax2.plot(t, open_y, color=SECONDARY, ls="--", lw=1.8, label="开环")
    for gh, c, lab in ((1, PRIMARY, "闭环 GH=1"), (10, GREEN, "闭环 GH=10")):
        final = 1 - 0.1 / (1 + gh)
        y = np.where(t >= t0, final + (1 - final) * np.exp(-(t - t0) / tau), 1.0)
        ax2.plot(t, y, color=c, lw=1.8, label=lab)
    ax2.axvline(t0, color=GREY, ls=":", lw=1.0)
    ax2.text(t0 + 0.08, 1.025, "G 从 10 漂到 9（-10%）", fontsize=8.3, color="#555555")
    ax2.text(6.05, 0.895, "0.90（-10%）", fontsize=8.3, color=SECONDARY, va="top")
    ax2.text(6.05, 0.952, "0.947（-5.3%）", fontsize=8.3, color=PRIMARY, va="bottom")
    ax2.text(6.05, 0.995, "0.990（-1.0%）", fontsize=8.3, color=GREEN, va="bottom")
    ax2.set_xlim(0, 8.2)
    ax2.set_ylim(0.84, 1.04)
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("归一化输出 $y/y_0$")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8)
    ax2.set_title("(b) 参数漂移：开环掉 10%，闭环按 1/(1+GH) 缩小", fontsize=9.8)
    return save(fig, "5.24", "open-closed-compare", output_dir)


def _reg_vs_track(output_dir: Path | None = None) -> Path:
    """调节问题（参考恒定抗扰动）与跟踪问题（参考斜坡跟随）并排。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4)

    t = np.linspace(0, 8, 800)
    ref1 = np.full_like(t, 5.0)
    y1 = np.where(t < 3.0, 5.0, 4.88 - 0.33 * np.exp(-(t - 3.0) / 0.4))
    ax1.plot(t, ref1, color="#333333", ls="--", lw=1.4, label="参考 $r=5$ V")
    ax1.plot(t, y1, color=PRIMARY, lw=2.0, label="输出 $y$")
    ax1.axvline(3.0, color=GREY, ls=":", lw=1.0)
    ax1.text(3.1, 5.17, "负载扰动阶跃", fontsize=8.5, color="#555555")
    ax1.axhline(4.88, color=GREY, ls=":", lw=0.9)
    ax1.text(7.9, 4.90, "残差 0.12 V（2.4%）", ha="right", va="bottom",
             fontsize=8.5, color=GREEN)
    ax1.text(0.15, 4.45, "看稳态误差：扰动后输出与参考的残差",
             fontsize=8.3, color="#555555")
    ax1.set_xlim(0, 8)
    ax1.set_ylim(4.3, 5.25)
    ax1.set_xlabel("时间 (s)")
    ax1.set_ylabel("电压 (V)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax1.set_title("(a) 调节问题：参考恒定，扰动后回到设定", fontsize=9.8)

    t2 = np.linspace(0, 8, 801)
    ref2 = np.clip((t2 - 0.5) * 1.0, 0.0, 5.0)
    tau = 0.15
    y2 = np.zeros_like(t2)
    dt = t2[1] - t2[0]
    for i in range(1, len(t2)):
        y2[i] = y2[i - 1] + dt / tau * (ref2[i - 1] - y2[i - 1])
    ax2.plot(t2, ref2, color="#333333", ls="--", lw=1.4, label="参考 $r$（斜坡 1 V/s）")
    ax2.plot(t2, y2, color=PRIMARY, lw=2.0, label="输出 $y$")
    ax2.annotate("", xy=(3.0, 2.5), xytext=(3.0, 2.35),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax2.text(3.2, 2.36, "动态误差 0.15 V", fontsize=8.5, color=ORANGE)
    ax2.text(0.15, 5.12, "看动态误差：斜率 × 滞后时间", fontsize=8.3, color="#555555")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(-0.2, 5.4)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("(b) 跟踪问题：参考斜坡，输出跟随", fontsize=9.8)
    return save(fig, "5.24", "reg-vs-track", output_dir)


def _poles_to_response(output_dir: Path | None = None) -> Path:
    """s 平面极点位置与响应形态一一对应。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.0, 6.4))
    outer = fig.add_gridspec(2, 2)
    cases = [
        ("(a) 左半实极点：指数衰减（稳定）", [(-1.0, 0.0)], "-1",
         np.linspace(0, 6, 400), lambda t: np.exp(-t), "$e^{-t}$：收敛到 0", (-0.1, 1.15)),
        ("(b) 左半共轭极点：衰减振荡（稳定）", [(-0.5, 2.0), (-0.5, -2.0)], "-0.5 $\\pm$ j2",
         np.linspace(0, 8, 500), lambda t: np.exp(-0.5 * t) * np.cos(2 * t),
         "$e^{-0.5t}\\cos(2t)$：越摆越小", (-1.15, 1.15)),
        ("(c) 虚轴极点：等幅振荡（临界稳定）", [(0.0, 2.0), (0.0, -2.0)], "$\\pm$ j2",
         np.linspace(0, 8, 500), lambda t: np.cos(2 * t), "$\\cos(2t)$：等幅", (-1.15, 1.15)),
        ("(d) 右半实极点：指数发散（不稳定）", [(0.6, 0.0)], "+0.6",
         np.linspace(0, 4, 400), lambda t: np.exp(0.6 * t) / np.exp(2.4),
         "随时间指数发散", (-0.1, 1.15)),
    ]
    for k, (title, poles, plabel, t, fn, wlabel, wlim) in enumerate(cases):
        inner = outer[k // 2, k % 2].subgridspec(1, 2, width_ratios=[1.15, 1.0])
        axs = fig.add_subplot(inner[0])
        axw = fig.add_subplot(inner[1])
        axs.set_xlim(-2.6, 1.5)
        axs.set_ylim(-2.2, 2.2)
        axs.axvspan(-2.6, 0, color=GREEN, alpha=0.07)
        axs.axvspan(0, 1.5, color=SECONDARY, alpha=0.07)
        axs.axhline(0, color=GREY, lw=0.8)
        axs.axvline(0, color=GREY, lw=0.8)
        for px, py in poles:
            axs.plot([px], [py], "x", color=ORANGE, ms=10, mew=2.2)
        axs.text(-2.5, 1.92, "收敛区", fontsize=8, color=GREEN)
        axs.text(1.42, 1.92, "发散区", ha="right", fontsize=8, color=SECONDARY)
        axs.text(-2.5, -1.95, "极点：" + plabel, fontsize=8.2, color=ORANGE)
        axs.set_xlabel("实部", fontsize=9)
        axs.set_ylabel("虚部", fontsize=9)
        axs.tick_params(labelsize=8)
        axs.grid(True, ls=":", lw=0.6)
        axs.set_aspect("equal", adjustable="box")
        axs.set_title(title, fontsize=9.6)
        axw.plot(t, fn(t), color=PRIMARY, lw=1.7)
        axw.axhline(0, color=GREY, lw=0.8)
        axw.set_xlim(t[0], t[-1])
        axw.set_ylim(*wlim)
        axw.set_title(wlabel, fontsize=8.6, color=PRIMARY, pad=4)
        axw.set_xlabel("时间", fontsize=8.5)
        axw.set_ylabel("响应", fontsize=8.5)
        axw.tick_params(labelsize=7.5)
        axw.grid(True, ls="--", lw=0.6)
    return save(fig, "5.24", "poles-to-response", output_dir)


def _gain_stability_tradeoff(output_dir: Path | None = None) -> Path:
    """增益太小、恰当、过大三种响应：修过头就振荡。"""
    fig, axes = panel_grid(3, width=3.4, height=3.2)
    t = np.linspace(0, 8, 600)
    curves = [
        (1 - np.exp(-0.4 * t), "增益偏小：修正无力，慢慢爬", "过阻尼：回到设定很慢"),
        (1 - np.exp(-1.6 * t) * (1 + 1.6 * t), "增益恰当：每次修正，逐步收敛", "无过冲，很快到位"),
        (1 - np.exp(0.18 * t) * np.cos(2.4 * t), "增益过大：修过头，越修越振荡", "振荡发散（临界 / 不稳定）"),
    ]
    for ax, (y, title, note) in zip(axes, curves):
        ax.plot(t, y, color=PRIMARY, lw=1.8)
        ax.axhline(1.0, color=GREY, ls="--", lw=1.0)
        ax.text(0.2, 1.08, "设定值 1", fontsize=8.5, color="#555555")
        ax.set_xlim(0, 8)
        ax.set_ylim(-1.6, 2.8)
        ax.set_xlabel("时间")
        ax.set_ylabel("输出")
        ax.grid(True, ls="--")
        ax.set_title(title + "\n" + note, fontsize=9.6)
    return save(fig, "5.24", "gain-stability-tradeoff", output_dir)


def _feedback_gain_drift(output_dir: Path | None = None) -> Path:
    """G 漂移 10% 时开环与闭环的输出变化，以及灵敏度 1/(1+GH)。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4, width_ratios=[1.0, 1.15])
    H = 0.1
    cats = ["开环"]
    vals = [-10.0]
    for gh in (1, 10, 40):
        g0 = gh / H
        g1 = 0.9 * g0
        a0 = g0 / (1 + g0 * H)
        a1 = g1 / (1 + g1 * H)
        cats.append("闭环\nGH=%d" % gh)
        vals.append((a1 - a0) / a0 * 100)
    x = np.arange(len(cats))
    colors = [SECONDARY, PRIMARY, GREEN, ORANGE]
    ax1.bar(x, vals, color=colors, width=0.6)
    ax1.axhline(0, color=GREY, lw=0.8)
    for i, v in enumerate(vals):
        txt = ("%.2f%%" % v) if abs(v) < 1 else ("%.1f%%" % v)
        ax1.text(i, v - 0.5, txt, ha="center", va="top", fontsize=8.8, color="#333333")
    ax1.set_xticks(x, cats)
    ax1.tick_params(axis="x", labelsize=8.5)
    ax1.set_ylim(-12.5, 1.2)
    ax1.set_ylabel("输出相对变化 (%)")
    ax1.grid(True, axis="y", ls="--")
    ax1.text(0.98, 0.05, "H=0.1，闭环增益 $A_{cl}=G/(1+GH)$",
             transform=ax1.transAxes, ha="right", fontsize=8, color="#555555")
    ax1.set_title("G 漂移 10% 时输出跟着漂多少", fontsize=9.8)

    gh = np.logspace(-1, 2, 500)
    s = 1 / (1 + gh)
    ax2.semilogx(gh, s, color=PRIMARY, lw=2.0)
    ax2.set_yscale("log")
    ax2.plot([1], [0.5], "o", color=ORANGE, ms=5)
    ax2.annotate("GH=1：50%", xy=(1, 0.5), xytext=(0.12, 0.28), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.plot([10], [1 / 11], "o", color=ORANGE, ms=5)
    ax2.annotate("GH=10：9.1%", xy=(10, 1 / 11), xytext=(1.4, 0.16), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.plot([40], [1 / 41], "o", color=ORANGE, ms=5)
    ax2.annotate("GH=40：2.4%\n（Buck 算例 T=40）", xy=(40, 1 / 41), xytext=(1.0, 0.0072),
                 fontsize=8.3, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.plot([100], [1 / 101], "o", color=ORANGE, ms=5)
    ax2.annotate("GH=100：1%", xy=(100, 1 / 101), xytext=(35, 0.0048),
                 fontsize=8.3, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0.1, 100)
    ax2.set_ylim(0.004, 1.6)
    ax2.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax2.set_yticks([0.01, 0.1, 1.0], ["1%", "10%", "100%"])
    ax2.tick_params(axis="both", labelsize=8.5)
    ax2.set_xlabel("环路增益 GH（对数刻度）")
    ax2.set_ylabel("相对误差 / 漂移比例")
    ax2.grid(True, which="both", ls="--")
    ax2.text(0.97, 0.95, "GH >> 1 时闭环增益 $\\approx 1/H$，误差与漂移都被压低",
             transform=ax2.transAxes, ha="right", va="top", fontsize=8, color="#555555")
    ax2.set_title("灵敏度 1/(1+GH)：环路增益越大，漂移越传不过来", fontsize=9.8)
    return save(fig, "5.24", "feedback-gain-drift", output_dir)


def _buck_load_transient(output_dir: Path | None = None) -> Path:
    """Buck 负载阶跃（0.5 A 到 2 A）：跌落-恢复波形与相位裕度对比。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.4, height=2.75)
    t = np.linspace(0, 250, 2501)  # 单位：us
    i_load = 0.5 + 1.5 * np.clip((t - 20) / 10, 0, 1)
    ax1.plot(t, i_load, color=ORANGE, lw=2.0)
    ax1.text(5, 0.62, "0.5 A", fontsize=9, color="#333333")
    ax1.text(243, 2.15, "2 A", ha="right", fontsize=9, color="#333333")
    ax1.annotate("10 $\\mu$s 内跳变", xy=(25, 1.25), xytext=(48, 1.70), fontsize=8.8,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.set_xlim(0, 250)
    ax1.set_ylim(0, 2.65)
    ax1.set_ylabel("负载电流 (A)")
    ax1.grid(True, ls="--")
    ax1.set_xticklabels([])
    ax1.set_title("负载电流：10 $\\mu$s 内从 0.5 A 跳到 2 A", fontsize=10)

    v_base = np.full_like(t, 5.0)
    ramp = (t >= 20) & (t < 30)
    v_base[ramp] = 5.0 - 0.35 * (t[ramp] - 20) / 10

    def response(zeta):
        v = v_base.copy()
        wn = 2 * np.pi * 15e3
        wd = wn * np.sqrt(1 - zeta ** 2)
        post = t >= 30
        tau = (t[post] - 30) * 1e-6
        osc = np.exp(-zeta * wn * tau) * (
            np.cos(wd * tau) + zeta / np.sqrt(1 - zeta ** 2) * np.sin(wd * tau))
        v[post] = 4.88 + (4.65 - 4.88) * osc
        return v

    ax2.plot(t, response(0.6), color=PRIMARY, lw=2.0, label="相位裕度约 $60^\\circ$：基本无过冲")
    ax2.plot(t, response(0.08), color=SECONDARY, lw=1.7, ls="--", label="相位裕度小：反复振铃")
    ax2.axhline(5.0, color="#333333", ls="--", lw=1.0)
    ax2.axhline(4.88, color=GREY, ls=":", lw=1.0)
    ax2.text(5, 5.015, "5 V 设定", fontsize=8.5, color="#333333")
    ax2.plot([], [], color=GREY, ls=":", lw=1.0, label="4.88 V：残差 2.4%（T=40）")
    ax2.axvline(30, color=GREY, ls=":", lw=0.9)
    ax2.axvline(110, color=GREY, ls=":", lw=0.9)
    ax2.annotate("", xy=(110, 4.46), xytext=(30, 4.46),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax2.text(70, 4.48, "恢复时间（看带宽）", ha="center", va="bottom",
             fontsize=8.3, color="#555555")
    ax2.annotate("跌落深度：看电容/带宽", xy=(30, 4.65), xytext=(2, 4.54),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("过冲：看相位裕度", xy=(63, 5.06), xytext=(105, 5.15),
                 fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 250)
    ax2.set_ylim(4.40, 5.24)
    ax2.set_xlabel("时间 ($\\mu$s)")
    ax2.set_ylabel("输出电压 (V)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("输出电压：跌落后被环路拉回（T=40 时残差 2.4%）", fontsize=10)
    return save(fig, "5.24", "buck-load-transient", output_dir)


def _loop_unification(output_dir: Path | None = None) -> Path:
    """Buck、LDO、PLL、电机四个电子环路的统一框图。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 5.6))
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0.1, 6.45)
    ax.axis("off")
    cols = [
        ("Buck 稳压", "基准电压 1 V", "误差放大 + 补偿", "功率级 + LC", "输出电压 5 V", "分压电阻 H=0.2"),
        ("LDO", "基准电压", "内部放大器", "调整管 + 负载", "输出电压", "分压 / 直连"),
        ("PLL", "参考相位", "电荷泵 + 环路滤波", "VCO（压控振荡）", "输出相位", "分频器"),
        ("电机", "设定转速/位置", "PID / FOC", "电机 + 负载", "转速 / 位置", "编码器"),
    ]
    centers = [1.55, 4.45, 7.35, 10.25]
    w, h = 2.25, 0.5
    for cx, (name, ref, ctrl, plant, out, hdesc) in zip(centers, cols):
        ax.text(cx, 6.2, name, ha="center", va="center", fontsize=11, color=PRIMARY)
        _box(ax, cx - w / 2, 5.35, w, h, ref, fc="#DCEEF8", ec=PRIMARY, fs=8.8)
        ax.add_patch(Circle((cx, 4.98), 0.13, facecolor="white", edgecolor=PRIMARY, lw=1.2, zorder=4))
        ax.text(cx, 4.98, "Σ", ha="center", va="center", fontsize=7.5, zorder=5)
        _box(ax, cx - w / 2, 4.15, w, h, ctrl, fc="#FDF0DC", ec=ORANGE, fs=8.8)
        _box(ax, cx - w / 2, 3.05, w, h, plant, fc="#DFF1EA", ec=ACCENT, fs=8.8)
        _box(ax, cx - w / 2, 1.95, w, h, out, fc="#E8F5EE", ec=GREEN, fs=8.8)
        _arrow(ax, (cx, 5.35), (cx, 5.13), color=OKABE_ITO["black"], lw=1.3)
        _arrow(ax, (cx, 4.83), (cx, 4.65), color=OKABE_ITO["black"], lw=1.3)
        _arrow(ax, (cx, 4.15), (cx, 3.55), color=OKABE_ITO["black"], lw=1.3)
        _arrow(ax, (cx, 3.05), (cx, 2.45), color=OKABE_ITO["black"], lw=1.3)
        ax.plot([cx, cx, cx - 1.35], [1.95, 1.45, 1.45], color=ACCENT, lw=1.3)
        _arrow(ax, (cx - 1.35, 1.45), (cx - 1.35, 4.98), color=ACCENT, lw=1.3)
        _arrow(ax, (cx - 1.35, 4.98), (cx - 0.14, 4.98), color=ACCENT, lw=1.3)
        ax.text(cx - 0.45, 1.22, "反馈 $H$：" + hdesc, ha="center", va="center",
                fontsize=8.0, color=ACCENT)
    ax.text(5.8, 0.45, "同一个骨架：参考 $\\to$ 比较 $\\to$ 控制器 $\\to$ 对象 $\\to$ 被控量，再由 $H$ 检测回来",
            ha="center", va="center", fontsize=9.5, color="#333333")
    return save(fig, "5.24", "loop-unification", output_dir)


def _design_first_block(output_dir: Path | None = None) -> Path:
    """设计第一步画框图：三个问题对应框图上的三个位置。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 5.3))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.text(5.8, 6.18, "设计第一步：先把框图与三个问题画清楚",
            ha="center", va="center", fontsize=12)
    ax.text(0.15, 4.15, "参考 $r$", ha="left", va="center", fontsize=10)
    _arrow(ax, (0.85, 4.15), (1.55, 4.15))
    _sum_point(ax, 1.8, 4.15)
    _arrow(ax, (2.08, 4.15), (2.55, 4.15))
    _box(ax, 2.55, 3.8, 1.55, 0.7, "控制器\n$G_c(s)$")
    _arrow(ax, (4.1, 4.15), (4.55, 4.15))
    _sum_point(ax, 4.8, 4.15, "+", "+")
    _arrow(ax, (4.8, 5.35), (4.8, 4.43), color=SECONDARY, lw=1.6)
    ax.text(4.8, 5.55, "扰动 $d$", ha="center", va="center", fontsize=9.5, color=SECONDARY)
    _arrow(ax, (5.08, 4.15), (5.55, 4.15))
    _box(ax, 5.55, 3.8, 1.55, 0.7, "被控对象\n$G(s)$")
    _arrow(ax, (7.1, 4.15), (7.75, 4.15))
    ax.text(7.35, 4.46, "被控量 $y$", ha="center", va="center", fontsize=9.5)
    ax.plot([7.35, 7.35, 1.8], [4.15, 1.85, 1.85], color=ACCENT, lw=1.4)
    _arrow(ax, (1.8, 1.85), (1.8, 3.87), color=ACCENT, lw=1.4)
    _box(ax, 3.1, 1.5, 1.55, 0.7, "反馈网络\n$H(s)$", fc="#DFF1EA", ec=ACCENT)
    ax.text(5.2, 2.0, "反馈量 $Hy$", fontsize=8.8, color=ACCENT)
    for num, xy in (("1", (2.82, 2.05)), ("2", (5.15, 5.15)), ("3", (2.3, 4.58))):
        ax.add_patch(Circle(xy, 0.18, facecolor=ORANGE, edgecolor="none", zorder=6))
        ax.text(xy[0], xy[1], num, ha="center", va="center", fontsize=9, color="white", zorder=7)
    cards = [
        (4.15, "1", "被控量是什么、基准从哪里来\n$\\to$ 决定反馈网络 $H(s)$"),
        (2.85, "2", "扰动从哪进、带宽多大\n$\\to$ 决定注入点与要抑制的频段"),
        (1.55, "3", "需要多少增益、能承受多大增益\n$\\to$ 决定 $G_c(s)$ 与稳定裕度"),
    ]
    for y0, num, text in cards:
        ax.add_patch(Rectangle((8.2, y0), 3.85, 0.92, facecolor="#F7F9FB",
                               edgecolor=GREY, lw=1.0, zorder=1))
        ax.add_patch(Circle((8.5, y0 + 0.46), 0.17, facecolor=ORANGE, edgecolor="none", zorder=3))
        ax.text(8.5, y0 + 0.46, num, ha="center", va="center", fontsize=8.8, color="white", zorder=4)
        ax.text(8.8, y0 + 0.46, text, ha="left", va="center", fontsize=8.8,
                color="#333333", linespacing=1.6)
    ax.text(5.8, 0.5, "框图一定，被控量、基准与量纲（电压 / 电流 / 相位）就都明确了",
            ha="center", va="center", fontsize=9.5, color="#333333")
    return save(fig, "5.24", "design-first-block", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _feedback_loop(output_dir),
        _control_common_skeleton(output_dir),
        _signal_roles(output_dir),
        _open_closed_compare(output_dir),
        _reg_vs_track(output_dir),
        _poles_to_response(output_dir),
        _gain_stability_tradeoff(output_dir),
        _feedback_gain_drift(output_dir),
        _buck_load_transient(output_dir),
        _loop_unification(output_dir),
        _design_first_block(output_dir),
    ]
