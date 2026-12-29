"""6.7 可靠性与失效分析：浴盆曲线与加速/失效机理。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.7"]


def _bathtub(output_dir: Path | None) -> Path:
    """失效率随时间的浴盆曲线与三段措施。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.4, 4.4))

    t = np.linspace(0.01, 10, 2000)
    y = 2.4 * np.exp(-t / 1.1) + 0.38 + 0.010 * np.exp((t - 5.5) / 0.9)
    ax.plot(t, y, color=PRIMARY, lw=2.2)
    ax.set_yscale("log")
    ax.set_ylim(0.2, 30)
    ax.set_xlim(0, 10)

    ax.axvspan(0, 3.0, color=SECONDARY, alpha=0.10)
    ax.axvspan(3.0, 7.0, color=ACCENT, alpha=0.10)
    ax.axvspan(7.0, 10, color=OKABE_ITO["orange"], alpha=0.12)
    ax.text(1.4, 0.28, "早期失效\n老化筛选 / 工艺控制", ha="center", fontsize=9,
            color=SECONDARY)
    ax.text(5.0, 0.28, "偶然失效\n降额 / 冗余 / 防护", ha="center", fontsize=9,
            color=ACCENT)
    ax.text(8.5, 0.28, "耗损失效\n寿命预测 / 热管理", ha="center", fontsize=9,
            color=OKABE_ITO["orange"])

    ax.set_xlabel("使用时间（寿命归一化）")
    ax.set_ylabel("失效率 λ(t)（对数刻度）")
    ax.set_title("浴盆曲线：三段失效率主导因素不同")
    ax.grid(True, which="both", ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.7", "6-7-bathtub", output_dir)


def _accel_and_mechanisms(output_dir: Path | None) -> Path:
    """左：Arrhenius 加速因子；右：应力—失效机理分布。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5))

    # (a) Arrhenius AF
    k = 8.617e-5
    t_use = 55 + 273.15
    ts = np.linspace(70, 150, 400)
    for ea, color, ls in [(0.7, PRIMARY, "-"), (1.0, SECONDARY, "--")]:
        af = np.exp((ea / k) * (1 / t_use - 1 / (ts + 273.15)))
        ax1.semilogy(ts, af, color=color, lw=1.9, ls=ls, label=f"Ea = {ea:.1f} eV")
    ax1.axvline(125, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax1.text(126, 2, "125°C 试验", fontsize=8.5, color=OKABE_ITO["grey"])
    ax1.set_xlim(70, 150)
    ax1.set_ylim(1, 1e4)
    ax1.set_xlabel("试验温度 (°C)")
    ax1.set_ylabel("加速因子 AF（相对 55°C）")
    ax1.set_title("Arrhenius：温度越高，失效越快")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(True, which="both", ls="--")

    # (b) 失效机理分布
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.set_xlabel("温度 / 温度循环 →")
    ax2.set_ylabel("电场 / 电流密度 →")
    ax2.set_title("典型失效机理落在不同应力区")
    boxes = [
        (2.3, 8.2, "TDDB\n栅氧击穿", SECONDARY),
        (2.0, 4.8, "HCI\n热载流子", OKABE_ITO["orange"]),
        (6.6, 7.8, "电迁移 EM\n大电流+高温", PRIMARY),
        (7.4, 3.8, "焊点疲劳\n温度循环", ACCENT),
        (4.6, 1.8, "ESD / EOS\n瞬态过应力", OKABE_ITO["grey"]),
    ]
    for x, y, text, color in boxes:
        ax2.add_patch(plt.Rectangle((x - 1.45, y - 0.75), 2.9, 1.5, facecolor=color,
                                    alpha=0.14, edgecolor=color, lw=1.3))
        ax2.text(x, y, text, ha="center", va="center", fontsize=8.5)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.grid(True, ls="--", alpha=0.5)

    fig.tight_layout()
    return save_svg(fig, "6.7", "6-7-accel-mech", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.7）：可靠性函数、框图、FTA、失效机理与 FA 流程
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save  # noqa: E402


def _reliability_metrics(output_dir: Path | None) -> Path:
    """1.1 失效率与寿命：FIT-MTBF 互为倒数，B10 是 10% 失效时间。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)

    mtbf = np.logspace(4, 10, 400)
    ax1.loglog(mtbf, 1e9 / mtbf, color=PRIMARY, lw=1.9, label=r"$\mathrm{FIT}=10^9/\mathrm{MTBF}$")
    for x, lab, off, ha in (
        (1e6, "1000 FIT\n$10^6$ h $\\approx$ 114 年", (-8, -38), "right"),
        (1e7, "100 FIT\n$10^7$ h", (8, 12), "left"),
        (1e9, "1 FIT\n$10^9$ h", (-8, -38), "right"),
    ):
        ax1.plot([x], [1e9 / x], "o", color=SECONDARY, ms=6)
        ax1.annotate(lab, xy=(x, 1e9 / x), xytext=off, textcoords="offset points",
                     fontsize=8, color=SECONDARY, ha=ha,
                     bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.0))
    ax1.set_xlim(1e4, 1e10)
    ax1.set_ylim(0.1, 1e5)
    ax1.set_xlabel("MTBF（h，对数）")
    ax1.set_ylabel("失效率（FIT，对数）")
    ax1.set_title("FIT 与 MTBF 互为倒数", fontsize=10)
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", fontsize=8, frameon=False)

    eta, beta = 1e5, 2.2
    t = np.linspace(0, 2.5e5, 500)
    F = 1 - np.exp(-(t / eta) ** beta)
    ax2.plot(t / 1e4, F, color=PRIMARY, lw=1.9, label=r"$F(t)=1-e^{-(t/\eta)^\beta}$")
    ax2.axhline(0.1, color=GREY, ls="--", lw=1.0)
    ax2.axhline(0.5, color=GREY, ls=":", lw=1.0)
    t10 = eta * (-np.log(0.9)) ** (1 / beta)
    t50 = eta * (-np.log(0.5)) ** (1 / beta)
    ax2.plot([t10 / 1e4], [0.1], "o", color=SECONDARY, ms=6)
    ax2.plot([t50 / 1e4], [0.5], "o", color=ACCENT, ms=6)
    ax2.annotate("$B_{10}$：10% 失效\n$\\approx$ 3.6 万 h", xy=(t10 / 1e4, 0.1),
                 xytext=(8, 18), textcoords="offset points", fontsize=8.3, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("中位寿命：50% 失效\n$\\approx$ 8.5 万 h", xy=(t50 / 1e4, 0.5),
                 xytext=(8, -24), textcoords="offset points", fontsize=8.3, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.set_xlim(0, 25)
    ax2.set_ylim(0, 1.02)
    ax2.set_xlabel("使用时间（万小时）")
    ax2.set_ylabel("累积失效比例 $F(t)$")
    ax2.set_title("$B_{10}$ 是 10% 失效的时间", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", fontsize=8, frameon=False)
    ax2.text(1.0, 0.9, "不是平均寿命", fontsize=8.5, color="#555555")
    return save(fig, "6.7", "6-7-metrics", output_dir)


def _reliability_functions(output_dir: Path | None) -> Path:
    """1.2 f/F/R 与 lambda 联动：下方 lambda 呈浴盆形。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.4, height=3.1)
    t = np.linspace(0, 10, 900)
    lam_early = 0.45 * np.exp(-t / 1.1)
    lam_rand = 0.04
    eta, m = 8.0, 10.0
    lam_wear = m / eta * (t / eta) ** (m - 1)
    lam = lam_early + lam_rand + lam_wear
    R = np.exp(-(0.45 * 1.1 * (1 - np.exp(-t / 1.1)) + 0.04 * t + (t / eta) ** m))
    F = 1 - R
    f = lam * R
    ax1.plot(t, f, color=PRIMARY, lw=1.9, label="$f(t)$ 失效密度")
    ax1.plot(t, F, color=SECONDARY, lw=1.9, label="$F(t)$ 累积失效")
    ax1.plot(t, R, color=ACCENT, lw=1.9, label="$R(t)$ 可靠度")
    ax1.text(4.8, 0.10, "$F(t)=1-R(t)$，$f(t)=\\mathrm{d}F/\\mathrm{d}t$", fontsize=9, color="#333333")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(-0.03, 1.38)
    ax1.set_xlabel("时间（归一化）")
    ax1.set_ylabel("概率 / 比例")
    ax1.set_title("失效密度 $f(t)$、累积失效 $F(t)$ 与可靠度 $R(t)$", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper center", ncol=3, fontsize=8.2, frameon=False)

    ax2.semilogy(t, lam, color=PRIMARY, lw=2.0)
    ax2.axvspan(0, 2.5, color=ORANGE, alpha=0.10)
    ax2.axvspan(2.5, 5.5, color=ACCENT, alpha=0.10)
    ax2.axvspan(5.5, 10, color=SECONDARY, alpha=0.10)
    ax2.text(1.25, 0.021, "早期\n$\\lambda$ 下降", ha="center", fontsize=8.5, color="#8a5a00")
    ax2.text(4.0, 0.021, "偶然\n$\\lambda$ 近似恒定", ha="center", fontsize=8.5, color="#006b4f")
    ax2.text(7.75, 0.021, "耗损\n$\\lambda$ 上升", ha="center", fontsize=8.5, color="#9a3b00")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.01, 20)
    ax2.set_xlabel("时间（归一化）")
    ax2.set_ylabel("失效率 $\\lambda(t)$（对数）")
    ax2.set_title("$\\lambda(t)=f(t)/R(t)$：浴盆曲线三段", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    return save(fig, "6.7", "6-7-relfunc", output_dir)


def _series_parallel_reliability(output_dir: Path | None) -> Path:
    """1.3 串并联可靠性框图与 R=0.9 时的数值对比。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")

    def box(x, y, w, h, text, color):
        ax1.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=color, alpha=0.18,
                                    ec=color, lw=1.4))
        ax1.text(x, y, text, ha="center", va="center", fontsize=9)

    ax1.text(0.2, 5.85, "串联：任一失效则失效", fontsize=9.5, color=PRIMARY)
    ax1.text(0.2, 5.42, "$R_s=\\prod R_i$", fontsize=10, color=PRIMARY)
    for i, xc in enumerate((2.1, 5.0, 7.9)):
        box(xc, 4.35, 1.9, 0.75, f"$R_{i+1}$", PRIMARY)
    for x0, x1 in ((0.4, 1.15), (3.05, 4.05), (5.95, 6.95), (8.85, 9.6)):
        ax1.plot([x0, x1], [4.35, 4.35], color="#333333", lw=1.4)
    ax1.text(5.0, 3.55, "R=0.9 时 $0.9^3=0.729$", ha="center", fontsize=8.5, color="#555555")

    ax1.text(0.2, 3.05, "并联：全部失效才失效", fontsize=9.5, color=ACCENT)
    ax1.text(0.2, 2.62, "$R_p=1-\\prod(1-R_i)$", fontsize=10, color=ACCENT)
    ax1.plot([0.9, 0.9], [0.75, 2.25], color="#333333", lw=1.4)
    ax1.plot([9.1, 9.1], [0.75, 2.25], color="#333333", lw=1.4)
    for i, yc in enumerate((1.0, 1.5, 2.0)):
        box(5.0, yc, 6.0, 0.4, f"$R_{i+1}$", ACCENT)
        ax1.plot([0.9, 2.0], [yc, yc], color="#333333", lw=1.2)
        ax1.plot([8.0, 9.1], [yc, yc], color="#333333", lw=1.2)
    ax1.text(5.0, 0.3, "R=0.9 时 $1-0.1^3=0.999$", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("可靠性框图：串联怕单点，并联靠冗余", fontsize=10)

    names = ["串联 2", "单模块", "2/3 表决", "并联 2", "并联 3"]
    vals = [0.81, 0.90, 0.972, 0.99, 0.999]
    colors = [GREY, PRIMARY, ORANGE, ACCENT, SECONDARY]
    bars = ax2.bar(names, vals, color=colors, alpha=0.85, width=0.62)
    ax2.axhline(0.9, color=GREY, ls=":", lw=1.0)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.004, f"{v:.3f}", ha="center", fontsize=8.5)
    ax2.set_ylim(0.75, 1.015)
    ax2.set_ylabel("系统可靠度 $R_s$")
    ax2.set_title("R=0.9 时的系统可靠度", fontsize=10)
    ax2.tick_params(axis="x", labelsize=8.5)
    ax2.grid(True, axis="y", ls="--")
    ax2.text(0.02, 0.90, "2/3 表决：$3R^2(1-R)+R^3$\n并联：$1-\\prod(1-R_i)$",
             transform=ax2.transAxes, fontsize=8, color="#333333")
    return save(fig, "6.7", "6-7-series-parallel", output_dir)


def _arrhenius_linear(output_dir: Path | None) -> Path:
    """3.1 Arrhenius 的直线形式：ln AF 对 1/T 作图，斜率 -Ea/k。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    k = 8.617e-5
    t_use = 55 + 273.15
    inv_t = np.linspace(1 / 423.15, 1 / 313.15, 300)
    for ea, c, ls in ((0.7, PRIMARY, "-"), (1.0, SECONDARY, "--")):
        ln_af = (ea / k) * (1 / t_use - inv_t)
        ax.plot(inv_t * 1000, ln_af, color=c, lw=1.9, ls=ls, label=f"$E_a$={ea:.1f} eV")
    inv125 = 1000 / (125 + 273.15)
    ln125 = (0.7 / k) * (1 / t_use - 1 / (125 + 273.15))
    ax.plot([inv125], [ln125], "o", color=ORANGE, ms=7)
    ax.annotate("125$^\\circ$C：ln AF $\\approx$ 4.35\nAF $\\approx$ 78（相对 55$^\\circ$C）",
                xy=(inv125, ln125), xytext=(12, -34), textcoords="offset points",
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.0))
    inv55 = 1000 / t_use
    ax.plot([inv55], [0], "o", color=ACCENT, ms=7)
    ax.annotate("55$^\\circ$C：AF=1", xy=(inv55, 0), xytext=(-10, 14),
                textcoords="offset points", fontsize=8.5, color=ACCENT, ha="right")
    ax.annotate("斜率 $=-E_a/k$", xy=(2.72, 3.79), xytext=(2.58, 5.6), fontsize=9.5,
                color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(2.35, 3.22)
    ax.set_ylim(-1.5, 8.9)
    ax.set_xlabel("1000 / T（1/K）")
    ax.set_ylabel("ln AF（相对 55$^\\circ$C）")
    ax.set_title("Arrhenius 直线：$\\ln AF=\\frac{E_a}{k}(\\frac{1}{T_{use}}-\\frac{1}{T})$", fontsize=10, pad=28)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=9, frameon=False)
    sec = ax.secondary_xaxis("top", functions=(lambda x: 1000 / x - 273.15, lambda c: 1000 / (c + 273.15)))
    sec.set_xlabel("温度（$^\\circ$C）", labelpad=2)
    sec.set_xticks([40, 60, 80, 100, 125, 150])
    sec.tick_params(labelsize=8)
    return save(fig, "6.7", "6-7-arrhenius-linear", output_dir)


def _accel_models(output_dir: Path | None) -> Path:
    """3.2 四种加速模型：电压、湿度、温度循环、电流密度。"""
    fig, axes = panel_grid(4, ncols=2, width=4.7, height=3.2)

    ax = axes[0]
    dv = np.linspace(0, 2, 200)
    for beta, c, ls in ((1.0, SKY, ":"), (2.0, PRIMARY, "-"), (3.0, SECONDARY, "--")):
        ax.semilogy(dv, np.exp(beta * dv), color=c, lw=1.8, ls=ls, label=f"$\\beta$={beta:.0f}")
    ax.plot([0.5], [np.exp(1.0)], "o", color=ORANGE, ms=6)
    ax.annotate("多 0.5 V：AF $\\approx$ 2.7", xy=(0.5, np.exp(1.0)), xytext=(0.55, 15),
                fontsize=8, color=ORANGE)
    ax.set_xlim(0, 2)
    ax.set_ylim(1, 500)
    ax.set_xlabel("过压 $\\Delta V$ (V)")
    ax.set_ylabel("AF（对数）")
    ax.set_title("电压加速：$AF_V=e^{\\beta\\Delta V}$", fontsize=10)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.grid(True, which="both", ls="--")

    ax = axes[1]
    rh = np.linspace(60, 95, 200)
    ax.plot(rh, (rh / 50) ** 2.7, color=PRIMARY, lw=1.9)
    ax.plot([85], [(85 / 50) ** 2.7], "o", color=SECONDARY, ms=6)
    ax.annotate("85%RH（相对 50%）：AF $\\approx$ 4.2", xy=(85, (85 / 50) ** 2.7),
                xytext=(61, 5.2), fontsize=8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(60, 95)
    ax.set_ylim(1, 7)
    ax.set_xlabel("应力湿度 RH (%)")
    ax.set_ylabel("AF")
    ax.set_title("湿度加速：$AF_H=(RH_s/RH_u)^{2.7}$", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[2]
    dt = np.linspace(40, 120, 200)
    ax.semilogy(dt, (100 / dt) ** 2 * 1000, color=PRIMARY, lw=1.9)
    for d, lab in ((100, "1000 次"), (60, "2780 次")):
        ax.plot([d], [(100 / d) ** 2 * 1000], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(d, (100 / d) ** 2 * 1000), xytext=(6, 8), textcoords="offset points",
                    fontsize=8, color=SECONDARY)
    ax.set_xlim(40, 120)
    ax.set_ylim(500, 1e4)
    ax.set_xlabel("循环温差 $\\Delta T$ ($^\\circ$C)")
    ax.set_ylabel("循环寿命 $N_f$（次）")
    ax.set_title("温度循环：$N_f\\propto(\\Delta T)^{-2}$", fontsize=10)
    ax.grid(True, which="both", ls="--")

    ax = axes[3]
    j = np.linspace(1, 4, 200)
    ax.semilogy(j, (1 / j) ** 2, color=PRIMARY, lw=1.9)
    ax.plot([2], [0.25], "o", color=SECONDARY, ms=6)
    ax.annotate("$J$ 翻倍：寿命降到 1/4", xy=(2, 0.25), xytext=(2.2, 0.6), fontsize=8,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(1, 4)
    ax.set_ylim(0.05, 1.1)
    ax.set_xlabel("电流密度 $J$（相对值）")
    ax.set_ylabel("归一化 MTTF")
    ax.set_title("电迁移：$\\mathrm{MTTF}\\propto J^{-2}$", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "6.7", "6-7-accel-models", output_dir)


def _fmea_rpn(output_dir: Path | None) -> Path:
    """4.1 FMEA 五步闭环与 RPN 示例排序。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8, width_ratios=[0.9, 1.15])
    ax1.set_xlim(-0.2, 6)
    ax1.set_ylim(0.4, 5.8)
    ax1.axis("off")
    steps = [
        "1 列功能与失效模式",
        "2 评估严重度 S / 发生度 O / 探测度 D",
        "3 计算 $\\mathrm{RPN}=S\\times O\\times D$",
        "4 高 RPN 或高 S 项改进",
        "5 跟踪验证、闭环",
    ]
    ys = [5.2, 4.2, 3.2, 2.2, 1.2]
    for i, (txt, y) in enumerate(zip(steps, ys)):
        ax1.add_patch(FancyBboxPatch((0.7, y - 0.3), 4.0, 0.6, boxstyle="round,pad=0.05",
                                     fc="#EAF2F8" if i < 3 else "#FFF4E0",
                                     ec=PRIMARY if i < 3 else ORANGE, lw=1.3))
        ax1.text(2.7, y, txt, ha="center", va="center", fontsize=8.8)
        if i < 4:
            ax1.annotate("", xy=(2.7, ys[i + 1] + 0.34), xytext=(2.7, y - 0.34),
                         arrowprops=dict(arrowstyle="->", color=GREY, lw=1.3))
    ax1.annotate("", xy=(0.25, 5.2), xytext=(0.25, 1.2),
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
    ax1.text(0.02, 3.2, "闭环", rotation=90, fontsize=8.5, color=ACCENT, va="center")
    ax1.set_title("FMEA 五步：自下而上归纳", fontsize=10)

    items = [
        ("焊点开裂\nS8 O4 D5", 160, SECONDARY),
        ("固件死机\nS6 O5 D4", 120, ORANGE),
        ("电容短路\nS9 O2 D3", 54, ORANGE),
        ("连接器松动\nS5 O3 D2", 30, GREY),
    ]
    labels = [x[0] for x in items][::-1]
    vals = [x[1] for x in items][::-1]
    cols = [x[2] for x in items][::-1]
    ax2.barh(labels, vals, color=cols, alpha=0.85, height=0.6)
    ax2.axvline(100, color=PRIMARY, ls="--", lw=1.2)
    ax2.text(102, 3.35, "改进线 RPN=100", fontsize=8, color=PRIMARY)
    for i, v in enumerate(vals):
        ax2.text(v + 3, i, str(v), va="center", fontsize=8.5)
    ax2.annotate("S=9：RPN 不高也要先处理", xy=(54, 1), xytext=(78, 0.55),
                 fontsize=8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 200)
    ax2.set_xlabel("风险优先数 RPN")
    ax2.tick_params(axis="y", labelsize=8)
    ax2.set_title("RPN 排序：高严重度优先", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "6.7", "6-7-fmea", output_dir)


def _fta_tree(output_dir: Path | None) -> Path:
    """4.2 FTA：电源失效故障树，标与门/或门与概率计算。"""
    from matplotlib.patches import PathPatch, Rectangle, Wedge
    from matplotlib.path import Path

    fig, (ax,) = panel_grid(1, width=10.8, height=5.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0.3, 10.6)
    ax.axis("off")

    def box(x, y, w, h, text, color, fs=8.5):
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=color, alpha=0.18, ec=color, lw=1.3))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs)

    def and_gate(x, y):
        ax.add_patch(Rectangle((x - 0.5, y - 0.3), 0.5, 0.6, fc="#EAF2F8", ec=PRIMARY, lw=1.4))
        ax.add_patch(Wedge((x, y), 0.3, -90, 90, fc="#EAF2F8", ec=PRIMARY, lw=1.4))

    def or_gate(x, y):
        verts = [(x - 0.5, y + 0.34), (x + 0.25, y + 0.34), (x + 0.5, y),
                 (x + 0.25, y - 0.34), (x - 0.5, y - 0.34), (x - 0.22, y), (x - 0.5, y + 0.34)]
        codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3]
        ax.add_patch(PathPatch(Path(verts, codes), fc="#FFF4E0", ec=ORANGE, lw=1.4))

    box(6.0, 9.5, 4.2, 0.8, "顶事件：电源失效  $P\\approx 4.4\\%$", SECONDARY, fs=9.5)
    or_gate(6.0, 8.25)
    ax.text(6.75, 8.25, "或门", fontsize=8.5, va="center", color=ORANGE)
    ax.plot([6.0, 6.0], [9.1, 8.59], color=GREY, lw=1.2)

    mids = [(2.0, "欠压\n$P\\approx 0.030$"), (6.0, "过流\n$P\\approx 0.0002$"), (10.0, "过热\n$P\\approx 0.015$")]
    ax.plot([2.0, 10.0], [7.25, 7.25], color=GREY, lw=1.2)
    ax.plot([6.0, 6.0], [7.95, 7.25], color=GREY, lw=1.2)
    for x, txt in mids:
        ax.plot([x, x], [7.25, 6.68], color=GREY, lw=1.2)
        box(x, 6.3, 2.4, 0.75, txt, PRIMARY, fs=8.5)

    or_gate(2.0, 5.1)
    and_gate(6.0, 5.1)
    or_gate(10.0, 5.1)
    ax.text(2.65, 5.1, "或门", fontsize=8, va="center", color=ORANGE)
    ax.text(6.65, 5.1, "与门", fontsize=8, va="center", color=PRIMARY)
    ax.text(10.65, 5.1, "或门", fontsize=8, va="center", color=ORANGE)
    for x, _ in mids:
        ax.plot([x, x], [5.92, 5.44], color=GREY, lw=1.2)

    basics = [
        (1.0, "输入跌落\n0.02"), (3.0, "基准失效\n0.01"),
        (5.0, "负载短路\n0.01"), (7.0, "限流失效\n0.02"),
        (9.0, "散热堵塞\n0.01"), (11.0, "温度检测失效\n0.005"),
    ]
    for gate_x, xs in ((2.0, (1.0, 3.0)), (6.0, (5.0, 7.0)), (10.0, (9.0, 11.0))):
        ax.plot([gate_x, gate_x], [4.76, 4.4], color=GREY, lw=1.2)
        ax.plot([xs[0], xs[1]], [4.4, 4.4], color=GREY, lw=1.2)
        for x in xs:
            ax.plot([x, x], [4.4, 3.4], color=GREY, lw=1.2)
    for x, txt in basics:
        box(x, 3.0, 1.85, 0.8, txt, GREY, fs=8)

    ax.text(0.2, 1.85, "或门：$P_{OR}=1-\\prod_i(1-P_i)$（任一底事件发生）", fontsize=9, color=ORANGE)
    ax.text(0.2, 1.25, "与门：$P_{AND}=\\prod_i P_i$（全部同时发生）", fontsize=9, color=PRIMARY)
    ax.text(0.2, 0.6, "顶事件 $P=1-(1-0.030)(1-0.0002)(1-0.015)\\approx 4.4\\%$；FTA 自上而下演绎",
            fontsize=9, color="#333333")
    ax.set_title("故障树（FTA）：顶事件由与门/或门逐层分解到底事件", fontsize=11)
    return save(fig, "6.7", "6-7-fta", output_dir)


def _fa_flow(output_dir: Path | None) -> Path:
    """5 失效分析八步流程：先非破坏后破坏、先定位后分析。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=10.6, height=4.4)
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 8)
    ax.axis("off")
    steps = [
        ("1 失效确认\n复现、记录测试条件", PRIMARY),
        ("2 外观与 X-ray\n封装裂纹、焊点空洞", PRIMARY),
        ("3 电学定位\n曲线追踪 / OBIRCH / EMMI", PRIMARY),
        ("4 开封与去层\n化学 / 等离子去层", ORANGE),
        ("5 显微分析\nSEM / TEM / FIB", ORANGE),
        ("6 成分分析\nEDS / SIMS", ORANGE),
        ("7 根因判定\n设计 / 工艺 / 使用条件", ACCENT),
        ("8 纠正措施\n变更并验证", ACCENT),
    ]
    centers = [(1.7, 6.1), (4.7, 6.1), (7.7, 6.1), (10.7, 6.1),
               (10.7, 2.6), (7.7, 2.6), (4.7, 2.6), (1.7, 2.6)]
    for i, ((txt, col), (x, y)) in enumerate(zip(steps, centers)):
        ax.add_patch(FancyBboxPatch((x - 1.2, y - 0.55), 2.4, 1.1, boxstyle="round,pad=0.05",
                                    fc=col, alpha=0.16, ec=col, lw=1.4))
        ax.text(x, y, txt, ha="center", va="center", fontsize=8.2)
        if i < 7:
            nx, ny = centers[i + 1]
            if ny == y:
                sx = x + (1.3 if nx > x else -1.3)
                ex = nx - (1.3 if nx > x else -1.3)
                ax.annotate("", xy=(ex, y), xytext=(sx, y),
                            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
            elif nx == x:
                ax.annotate("", xy=(x, ny + 0.65), xytext=(x, y - 0.65),
                            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
            else:
                ax.annotate("", xy=(nx, ny + 0.65), xytext=(x, y - 0.65),
                            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4,
                                            connectionstyle="arc3,rad=-0.2"))
    ax.text(0.4, 7.45, "非破坏定位（先定位）", fontsize=9.5, color=PRIMARY)
    ax.text(7.3, 3.65, "开封破坏分析（后破坏）", fontsize=9.5, color=ORANGE)
    ax.text(0.4, 3.65, "根因与纠正闭环", fontsize=9.5, color=ACCENT)
    ax.text(0.4, 1.15, "原则：先非破坏、后破坏；先定位、后分析；保留证据链",
            fontsize=9.5, color="#333333")
    ax.text(0.4, 0.55, "OBIRCH：光束诱导电阻变化  EMMI：光发射显微  SEM/TEM/FIB：电子显微/聚焦离子束  EDS/SIMS：成分分析",
            fontsize=7.6, color="#555555")
    ax.set_title("失效分析（FA）八步流程", fontsize=11)
    return save(fig, "6.7", "6-7-fa-flow", output_dir)


def _electromigration(output_dir: Path | None) -> Path:
    """6.1 电迁移：空洞/小丘示意 + Black 方程（J 项与 T 项）。"""
    from matplotlib.patches import Ellipse, Rectangle

    fig, axes = panel_grid(3, width=4.2, height=3.5, width_ratios=[1.55, 1.0, 1.0])
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.add_patch(Rectangle((0.3, 0.6), 9.4, 3.2, fc="#F2F2F2", ec=GREY, lw=1.0))
    ax.text(0.45, 3.6, "介质", fontsize=8, color="#555555")
    ax.add_patch(Rectangle((0.6, 1.2), 8.8, 1.0, fc=SKY, alpha=0.45, ec=PRIMARY, lw=1.5))
    ax.add_patch(Ellipse((2.2, 1.25), 1.1, 0.75, fc="white", ec=SECONDARY, lw=1.4, zorder=3))
    ax.add_patch(Ellipse((8.0, 2.25), 1.2, 0.85, fc=SKY, alpha=0.6, ec=PRIMARY, lw=1.4, zorder=3))
    ax.annotate("空洞（开路）", xy=(2.2, 1.3), xytext=(1.2, 4.35), fontsize=8.3, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("小丘（可能短路）", xy=(8.0, 2.5), xytext=(5.6, 4.35), fontsize=8.3, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("", xy=(8.6, 3.05), xytext=(1.2, 3.05),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.0))
    ax.text(4.9, 3.2, "电子流 $e^-$ / 原子迁移", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(0.75, 0.85, "阴极 (-)", fontsize=8.5, color="#333333")
    ax.text(9.25, 0.85, "阳极 (+)", ha="right", fontsize=8.5, color="#333333")
    ax.set_title("电子风把金属原子推向阳极", fontsize=10)

    ax = axes[1]
    j = np.linspace(0.6, 3.0, 200)
    for n, c, ls in ((1, SKY, ":"), (2, PRIMARY, "-")):
        ax.loglog(j, j ** (-n), color=c, lw=1.8, ls=ls, label=f"$n$={n}")
    ax.plot([2.0], [0.25], "o", color=SECONDARY, ms=6)
    ax.annotate("$J$ 翻倍\n寿命 1/4", xy=(2.0, 0.25), xytext=(2.2, 0.06), fontsize=8,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0.6, 3.0)
    ax.set_ylim(0.04, 2.0)
    ax.set_xlabel("电流密度 $J$（相对值）")
    ax.set_ylabel("归一化 MTTF")
    ax.set_title("Black 方程：$J^{-n}$", fontsize=10)
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.grid(True, which="both", ls="--")

    ax = axes[2]
    k = 8.617e-5
    temp = np.linspace(50, 150, 300)
    mttf = np.exp((0.7 / k) * (1 / (55 + 273.15) - 1 / (temp + 273.15)))
    ax.semilogy(temp, mttf, color=PRIMARY, lw=1.8)
    ax.plot([125], [np.exp((0.7 / k) * (1 / 328.15 - 1 / 398.15))], "o", color=SECONDARY, ms=6)
    ax.annotate("125$^\\circ$C：AF $\\approx$ 78", xy=(125, 78), xytext=(72, 500), fontsize=8,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(50, 150)
    ax.set_ylim(0.5, 3000)
    ax.set_xlabel("温度（$^\\circ$C）")
    ax.set_ylabel("相对 MTTF")
    ax.set_title("温度项：$e^{E_a/kT}$", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "6.7", "6-7-em", output_dir)


def _hci(output_dir: Path | None) -> Path:
    """6.2 热载流子注入：MOS 剖面与 Vth 漂移曲线。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6, width_ratios=[1.35, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.4, 0.6), 9.2, 2.4, fc="#F2F2F2", ec=GREY, lw=1.0))
    ax1.text(0.65, 0.95, "p 衬底", fontsize=8.5, color="#555555")
    ax1.add_patch(Rectangle((0.8, 1.9), 2.1, 1.1, fc=SKY, alpha=0.5, ec=PRIMARY, lw=1.2))
    ax1.add_patch(Rectangle((7.1, 1.9), 2.1, 1.1, fc=SKY, alpha=0.5, ec=PRIMARY, lw=1.2))
    ax1.text(1.85, 2.45, "n+ 源", ha="center", fontsize=8.5)
    ax1.text(8.15, 2.45, "n+ 漏", ha="center", fontsize=8.5)
    ax1.add_patch(Rectangle((3.2, 3.0), 3.5, 0.32, fc="#F0E442", alpha=0.55, ec=ORANGE, lw=1.1))
    ax1.text(4.95, 3.16, "栅氧", ha="center", va="center", fontsize=7.8)
    ax1.add_patch(Rectangle((3.2, 3.32), 3.5, 0.75, fc="#BDBDBD", ec="#555555", lw=1.1))
    ax1.text(4.95, 3.7, "栅极", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(7.0, 2.95), xytext=(3.0, 2.95),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax1.text(4.7, 2.68, "沟道电子被漏端高场加速", ha="center", fontsize=8, color=PRIMARY)
    ax1.add_patch(Rectangle((6.4, 1.9), 0.7, 1.1, fc=SECONDARY, alpha=0.18, ec="none"))
    ax1.text(7.25, 1.45, "漏端高场", fontsize=8, color=SECONDARY)
    for x0 in (6.15, 6.45, 6.75):
        ax1.annotate("", xy=(x0 + 0.15, 3.55), xytext=(x0, 3.05),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1))
    ax1.text(6.0, 4.45, "热载流子注入栅氧\n形成陷阱 $\\to$ $V_{th}$ 漂移、$g_m$ 退化",
             ha="center", fontsize=8.3, color=SECONDARY)
    ax1.set_title("HCI：短沟道漏端高场更易注入", fontsize=10)

    t = np.logspace(0, 4, 200)
    ax2.loglog(t, 0.008 * t ** 0.45, color=PRIMARY, lw=1.8, label="长沟道")
    ax2.loglog(t, 0.02 * t ** 0.5, color=SECONDARY, lw=1.8, ls="--", label="短沟道")
    ax2.set_xlim(1, 1e4)
    ax2.set_ylim(5e-3, 5)
    ax2.set_xlabel("应力时间 (h)")
    ax2.set_ylabel("阈值漂移 $\\Delta V_{th}$ (V)")
    ax2.set_title("退化随时间幂律增长", fontsize=10)
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    ax2.grid(True, which="both", ls="--")
    ax2.text(10, 0.01, "$\\Delta V_{th}\\propto t^n$，$n\\approx 0.4$-0.5", fontsize=8, color="#333333")
    return save(fig, "6.7", "6-7-hci", output_dir)


def _tddb(output_dir: Path | None) -> Path:
    """6.3 TDDB：栅氧陷阱渗流击穿与不同电场的失效分布。"""
    from matplotlib.patches import Rectangle

    rng = np.random.default_rng(7)
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.3, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.4, 0.5), 9.2, 1.3, fc="#F2F2F2", ec=GREY, lw=1.0))
    ax1.text(0.65, 0.78, "衬底 / 沟道", fontsize=8.5, color="#555555")
    ax1.add_patch(Rectangle((0.4, 1.8), 9.2, 0.95, fc="#F0E442", alpha=0.45, ec=ORANGE, lw=1.2))
    ax1.text(0.65, 2.12, "栅氧", fontsize=8.5, color="#8a5a00")
    ax1.add_patch(Rectangle((0.4, 2.75), 9.2, 0.95, fc="#BDBDBD", ec="#555555", lw=1.1))
    ax1.text(0.65, 3.08, "栅极", fontsize=8.5)
    xs = rng.uniform(1.1, 9.4, 26)
    ys = rng.uniform(1.95, 2.6, 26)
    ax1.plot(xs, ys, "o", color=SECONDARY, ms=4, alpha=0.8)
    path_x = [5.0, 4.7, 5.2, 4.8, 5.1, 4.85, 5.0]
    path_y = [2.75, 2.62, 2.42, 2.25, 2.1, 1.95, 1.8]
    ax1.plot(path_x, path_y, color=SECONDARY, lw=2.0)
    ax1.annotate("渗流路径 $\\to$ 击穿", xy=(5.1, 2.1), xytext=(5.8, 1.2), fontsize=8.3,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.65, 4.35, "电场 E、温度 T 越高 $\\to$ 陷阱产生越快、越多",
             fontsize=8.3, color="#333333")
    ax1.text(6.2, 2.12, "陷阱", fontsize=8, color=SECONDARY)
    ax1.set_title("TDDB：陷阱连成通路就击穿", fontsize=10)

    t = np.logspace(2, 4.6, 400)
    beta = 2.5
    for eta, c, lab in ((2.0e4, ACCENT, "5 MV/cm"), (5.0e3, PRIMARY, "6 MV/cm"),
                        (1.2e3, SECONDARY, "7 MV/cm")):
        F = 1 - np.exp(-(t / eta) ** beta)
        ax2.semilogx(t, F, color=c, lw=1.8, label=lab)
    ax2.set_xlim(1e2, 4e4)
    ax2.set_ylim(0, 1.02)
    ax2.set_xlabel("应力时间 (h)")
    ax2.set_ylabel("累积失效比例 $F(t)$")
    ax2.set_title("电场越高，击穿越早", fontsize=10)
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    ax2.grid(True, which="both", ls="--")
    return save(fig, "6.7", "6-7-tddb", output_dir)


def _esd_eos(output_dir: Path | None) -> Path:
    """6.4 ESD/EOS：时间尺度对比与保护旁路。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.5, width_ratios=[1.15, 1.0])
    logt = np.linspace(-9, 1, 800)

    def pulse(center, width, amp):
        return amp * np.exp(-0.5 * ((logt - center) / width) ** 2)

    cdm = pulse(-8.6, 0.35, 1.0)
    hbm = pulse(-7.0, 0.65, 0.72)
    eos = np.where((logt > -4.0) & (logt < 0.3), 0.38, 0.0)
    ax1.fill_between(logt, 0, cdm, color=PRIMARY, alpha=0.25)
    ax1.plot(logt, cdm, color=PRIMARY, lw=1.8, label="CDM：1-10 ns")
    ax1.fill_between(logt, 0, hbm, color=ACCENT, alpha=0.20)
    ax1.plot(logt, hbm, color=ACCENT, lw=1.8, label="HBM：100-200 ns")
    ax1.fill_between(logt, 0, eos, color=ORANGE, alpha=0.30)
    ax1.plot(logt, eos, color=ORANGE, lw=1.8, label="EOS：ms-s")
    ax1.set_xlim(-9, 1)
    ax1.set_ylim(0, 1.15)
    ax1.set_xticks([-9, -6, -3, 0], ["1 ns", "1 $\\mu$s", "1 ms", "1 s"])
    ax1.set_xlabel("时间（对数刻度）")
    ax1.set_ylabel("相对幅度（示意）")
    ax1.set_title("ESD 短时高电压，EOS 长时发热", fontsize=10)
    ax1.legend(loc="upper right", fontsize=8, frameon=False)
    ax1.grid(True, ls="--")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")

    def box(x, y, w, h, text, col):
        ax2.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=col, alpha=0.16, ec=col, lw=1.3))
        ax2.text(x, y, text, ha="center", va="center", fontsize=8.2)

    box(1.4, 3.0, 1.8, 0.8, "I/O 焊盘", PRIMARY)
    box(3.6, 3.0, 1.4, 0.7, "限流\n电阻", GREY)
    box(8.2, 3.0, 2.4, 0.8, "内部电路\n（栅氧）", SECONDARY)
    box(5.6, 5.0, 2.2, 0.8, "VDD 钳位", ORANGE)
    box(5.6, 1.0, 2.2, 0.8, "VSS 钳位", ORANGE)
    ax2.plot([2.3, 2.9], [3.0, 3.0], color="#333333", lw=1.5)
    ax2.plot([4.3, 7.0], [3.0, 3.0], color="#333333", lw=1.5)
    ax2.plot([5.6, 5.6], [3.0, 4.6], color=ORANGE, lw=1.5)
    ax2.plot([5.6, 5.6], [3.0, 1.4], color=ORANGE, lw=1.5)
    ax2.annotate("ESD 电流被钳位器件旁路", xy=(5.6, 3.6), xytext=(2.0, 4.2),
                 fontsize=8.2, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax2.text(5.0, 0.25, "保护环 / 钳位 / 上电时序 / 热插拔限流", ha="center", fontsize=8, color="#333333")
    ax2.set_title("ESD 保护：电流引到电源轨", fontsize=10)
    return save(fig, "6.7", "6-7-esd-eos", output_dir)


def _latchup(output_dir: Path | None) -> Path:
    """6.5 闩锁：CMOS 剖面中的寄生 PNPN 与等效电路。"""
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.7, width_ratios=[1.15, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.4, 0.5), 9.2, 3.2, fc="#F2F2F2", ec=GREY, lw=1.0))
    ax1.text(0.6, 0.8, "p 衬底", fontsize=8.3, color="#555555")
    ax1.add_patch(Rectangle((4.9, 0.9), 4.3, 2.8, fc=SKY, alpha=0.25, ec=PRIMARY, lw=1.1))
    ax1.text(7.05, 1.15, "n 阱", ha="center", fontsize=8.3, color=PRIMARY)
    for x0 in (1.2, 2.6):
        ax1.add_patch(Rectangle((x0, 3.0), 1.0, 0.7, fc=SKY, alpha=0.55, ec=PRIMARY, lw=1.0))
    ax1.add_patch(Rectangle((1.9, 3.7), 1.0, 0.5, fc="#BDBDBD", ec="#555555", lw=1.0))
    ax1.text(1.85, 2.35, "NMOS", ha="center", fontsize=8.3)
    for x0 in (5.4, 7.2):
        ax1.add_patch(Rectangle((x0, 3.0), 1.0, 0.7, fc=SECONDARY, alpha=0.35, ec=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((6.4, 3.7), 0.8, 0.5, fc="#BDBDBD", ec="#555555", lw=1.0))
    ax1.text(6.8, 2.35, "PMOS", ha="center", fontsize=8.3)
    ax1.add_patch(Rectangle((0.55, 3.0), 0.45, 0.7, fc=SECONDARY, alpha=0.5, ec=SECONDARY, lw=1.0))
    ax1.add_patch(Rectangle((8.75, 3.0), 0.45, 0.7, fc=SKY, alpha=0.6, ec=PRIMARY, lw=1.0))
    ax1.text(1.7, 4.35, "GND", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(5.9, 4.35, "VDD", ha="center", fontsize=8, color=SECONDARY)
    ax1.annotate("p+ 衬底接触 / 保护环", xy=(0.75, 3.35), xytext=(0.2, 5.0), fontsize=7.8,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax1.annotate("n+ 阱接触 / 保护环", xy=(8.95, 3.35), xytext=(6.2, 5.0), fontsize=7.8,
                 color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax1.text(5.0, 5.55, "寄生 PNP：p+ / n 阱 / p 衬底    寄生 NPN：n 阱 / p 衬底 / n+",
             ha="center", fontsize=7.8, color="#333333")
    ax1.text(5.0, 1.55, "VDD $\\to$ p+ $\\to$ n 阱 $\\to$ p 衬底 $\\to$ n+ $\\to$ GND", ha="center",
             fontsize=8.0, color=SECONDARY)
    ax1.set_title("CMOS 剖面：寄生的 PNPN 可控硅", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")

    def tbox(x, y, text, col):
        ax2.add_patch(FancyBboxPatch((x - 0.85, y - 0.42), 1.7, 0.84, boxstyle="round,pad=0.04",
                                     fc=col, alpha=0.16, ec=col, lw=1.3))
        ax2.text(x, y, text, ha="center", va="center", fontsize=8.5)

    def res(x, y0, y1, label, col=GREY):
        ax2.add_patch(Rectangle((x - 0.16, y0), 0.32, y1 - y0, fc=col, alpha=0.35, ec=col, lw=1.0))
        ax2.text(x + 0.25, (y0 + y1) / 2, label, va="center", fontsize=8, color=col)

    ax2.plot([0.6, 9.4], [5.6, 5.6], color=SECONDARY, lw=1.6)
    ax2.text(0.6, 5.75, "VDD", fontsize=8.5, color=SECONDARY)
    ax2.plot([0.6, 9.4], [0.5, 0.5], color=PRIMARY, lw=1.6)
    ax2.text(0.6, 0.65, "GND", fontsize=8.5, color=PRIMARY)
    tbox(2.4, 4.0, "PNP", SECONDARY)
    tbox(7.6, 2.5, "NPN", PRIMARY)
    ax2.plot([2.4, 2.4], [4.42, 5.6], color=SECONDARY, lw=1.4)
    ax2.text(2.5, 5.05, "E", fontsize=8, color=SECONDARY)
    ax2.plot([3.25, 5.0], [4.0, 4.0], color="#333333", lw=1.4)
    ax2.plot([5.0, 5.0], [4.0, 5.6], color="#333333", lw=1.4)
    res(5.0, 4.5, 5.2, "$R_{well}$")
    ax2.plot([5.0], [4.0], "o", color="#333333", ms=4)
    ax2.text(5.12, 4.16, "A", fontsize=8.5)
    ax2.plot([7.6, 7.6], [2.92, 4.0], color="#333333", lw=1.4)
    ax2.plot([7.6, 5.0], [4.0, 4.0], color="#333333", lw=1.4)
    ax2.plot([2.4, 2.4], [3.58, 2.0], color="#333333", lw=1.4)
    ax2.plot([2.4, 6.0], [2.0, 2.0], color="#333333", lw=1.4)
    ax2.plot([6.0, 6.0], [2.0, 2.5], color="#333333", lw=1.4)
    ax2.plot([6.0, 6.75], [2.5, 2.5], color="#333333", lw=1.4)
    ax2.plot([6.0], [2.5], "o", color="#333333", ms=4)
    ax2.text(5.7, 2.75, "B", fontsize=8.5)
    ax2.plot([7.6, 7.6], [2.08, 0.5], color=PRIMARY, lw=1.4)
    ax2.text(7.7, 1.3, "E", fontsize=8, color=PRIMARY)
    ax2.plot([6.0, 6.0], [0.5, 2.0], color="#333333", lw=1.4)
    res(6.0, 0.9, 1.6, "$R_{sub}$")
    ax2.annotate("噪声 / 过压触发", xy=(5.0, 4.15), xytext=(3.8, 4.85), fontsize=8.0,
                 ha="center", color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax2.text(5.0, 0.15, "触发后 VDD $\\to$ PNP $\\to$ NPN $\\to$ GND 低阻大电流",
             ha="center", fontsize=8.2, color=SECONDARY)
    ax2.set_title("等效电路：PNP 与 NPN 互相激励", fontsize=10)
    return save(fig, "6.7", "6-7-latchup", output_dir)


def _solder_fatigue(output_dir: Path | None) -> Path:
    """6.6 焊点疲劳：CTE 失配剪切、裂纹与 Coffin-Manson。"""
    from matplotlib.patches import Circle, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.7, width_ratios=[1.1, 1.0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.5)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.8, 4.6), 8.4, 1.0, fc="#D9D9D9", ec="#555555", lw=1.2))
    ax1.text(5.0, 5.1, "芯片（Si，CTE 低 2.6 ppm/$^\\circ$C）", ha="center", va="center", fontsize=8.3)
    ax1.add_patch(Rectangle((0.8, 0.5), 8.4, 1.0, fc="#C8E6C9", ec=ACCENT, lw=1.2))
    ax1.text(5.0, 1.0, "基板（有机，CTE 高约 17 ppm/$^\\circ$C）", ha="center", va="center", fontsize=8.3)
    ax1.add_patch(Circle((5.0, 3.05), 1.25, fc="#BDBDBD", ec="#555555", lw=1.2))
    ax1.add_patch(Rectangle((3.9, 4.15), 2.2, 0.45, fc="#BDBDBD", ec="#555555", lw=1.0))
    ax1.add_patch(Rectangle((3.9, 1.5), 2.2, 0.45, fc="#BDBDBD", ec="#555555", lw=1.0))
    ax1.plot([5.0, 5.0], [4.6, 3.05], color=GREY, ls=":", lw=1.0)
    ax1.plot([5.0, 5.0], [3.05, 1.5], color=GREY, ls=":", lw=1.0)
    ax1.annotate("", xy=(8.6, 4.6), xytext=(8.6, 5.6),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(8.75, 5.1, "芯片伸得少", fontsize=7.8, color=SECONDARY, rotation=90, va="center")
    ax1.annotate("", xy=(8.6, 1.5), xytext=(8.6, 0.5),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    ax1.text(8.75, 1.0, "基板伸得多", fontsize=7.8, color=ACCENT, rotation=90, va="center")
    ax1.annotate("", xy=(6.2, 3.55), xytext=(7.3, 2.8),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    ax1.text(7.35, 2.65, "焊点受剪切", fontsize=8, color=ORANGE)
    ax1.plot([5.8, 6.35, 6.55], [3.85, 3.55, 3.15], color=SECONDARY, lw=2.0)
    ax1.annotate("裂纹：萌生 $\\to$ 扩展 $\\to$ 开路", xy=(6.45, 3.4), xytext=(6.5, 4.0),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.4, 6.15, "温度循环 -40~125$^\\circ$C：$\\Delta T$=165$^\\circ$C", fontsize=8.2, color="#333333")
    ax1.set_title("CTE 失配让焊点反复剪切", fontsize=10)

    dT = np.logspace(np.log10(40), np.log10(160), 200)
    ax2.loglog(dT, (100 / dT) ** 2 * 1000, color=PRIMARY, lw=1.9, label="无 underfill")
    ax2.loglog(dT, 3 * (100 / dT) ** 2 * 1000, color=ACCENT, lw=1.9, ls="--",
               label="有 underfill（寿命约 $\\times$3）")
    ax2.plot([100], [1000], "o", color=PRIMARY, ms=6)
    ax2.plot([100], [3000], "o", color=ACCENT, ms=6)
    ax2.annotate("$\\Delta T$=100$^\\circ$C\n1000 / 3000 次", xy=(100, 1000), xytext=(45, 300),
                 fontsize=8, color="#333333", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.set_xlim(40, 160)
    ax2.set_ylim(200, 2e4)
    ax2.set_xlabel("循环温差 $\\Delta T$ ($^\\circ$C)")
    ax2.set_ylabel("循环寿命 $N_f$（次）")
    ax2.set_title("Coffin-Manson：$N_f=C(\\Delta T)^{-2}$", fontsize=10)
    ax2.legend(loc="upper right", fontsize=7.8, frameon=False)
    ax2.grid(True, which="both", ls="--")
    return save(fig, "6.7", "6-7-solder-fatigue", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _bathtub(output_dir),
        _accel_and_mechanisms(output_dir),
        _reliability_metrics(output_dir),
        _reliability_functions(output_dir),
        _series_parallel_reliability(output_dir),
        _arrhenius_linear(output_dir),
        _accel_models(output_dir),
        _fmea_rpn(output_dir),
        _fta_tree(output_dir),
        _fa_flow(output_dir),
        _electromigration(output_dir),
        _hci(output_dir),
        _tddb(output_dir),
        _esd_eos(output_dir),
        _latchup(output_dir),
        _solder_fatigue(output_dir),
    ]
