"""6.5 光电子与光子学：能带/发光谱与光纤/损耗窗口。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.5"]


def _band_and_spectrum(output_dir: Path | None) -> Path:
    """左：能带与吸收/复合发光；右：LED 宽谱与激光窄谱。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4))

    # (a) 能带示意
    ax1.set_xlim(0, 6)
    ax1.set_ylim(-0.4, 5.2)
    ax1.axis("off")
    ax1.set_title("光子能量跨过 Eg，才能被吸收或复合发光")
    ax1.plot([0.5, 5.5], [1.0, 1.0], color=PRIMARY, lw=2.0)
    ax1.plot([0.5, 5.5], [3.4, 3.4], color=SECONDARY, lw=2.0)
    ax1.text(0.6, 0.75, "价带", fontsize=9, color=PRIMARY, va="top")
    ax1.text(0.6, 3.6, "导带", fontsize=9, color=SECONDARY)
    ax1.annotate("", xy=(2.2, 3.4), xytext=(2.2, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.4))
    ax1.text(2.32, 2.2, "Eg", fontsize=10, color=OKABE_ITO["grey"], va="center")

    ax1.annotate("", xy=(3.5, 3.2), xytext=(3.5, 1.2),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax1.text(3.62, 2.2, "吸收\nhf > Eg", fontsize=8.5, color=PRIMARY, va="center")
    ax1.annotate("", xy=(4.7, 1.2), xytext=(4.7, 3.2),
                 arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8))
    ax1.text(4.82, 2.2, "复合\nhf ≈ Eg", fontsize=8.5, color=ACCENT, va="center")
    ax1.text(0.5, 4.4, "电子从价带跃迁到导带（吸收）\n或从导带落回价带（发光）",
             fontsize=8.5, color="#333333")

    # (b) 光谱
    wl = np.linspace(1250, 1370, 1200)
    led = np.exp(-0.5 * ((wl - 1310) / 22.0) ** 2)
    laser = np.exp(-0.5 * ((wl - 1310) / 0.7) ** 2)
    ax2.plot(wl, led, color=SECONDARY, lw=1.8, label="LED：自发辐射，谱宽几十 nm")
    ax2.plot(wl, laser, color=PRIMARY, lw=1.8, label="激光器：受激辐射，谱线很窄")
    ax2.fill_between(wl, 0, led, color=SECONDARY, alpha=0.10)
    ax2.set_xlim(1250, 1370)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("相对光强")
    ax2.set_title("同一中心波长，LED 宽谱 vs 激光窄谱")
    ax2.legend(loc="upper right", fontsize=8)
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.5", "6-5-band-emission", output_dir)


def _fiber_and_windows(output_dir: Path | None) -> Path:
    """左：光纤全反射；右：三个低损耗窗口。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4))

    # (a) 光纤示意
    ax1.set_xlim(0, 7)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.set_title("光纤：纤芯/包层折射率差把光关在芯内")
    ax1.add_patch(plt.Rectangle((0.4, 0.8), 6.2, 3.0, facecolor=OKABE_ITO["sky_blue"],
                                alpha=0.08, edgecolor=OKABE_ITO["sky_blue"], lw=1.2))
    ax1.add_patch(plt.Rectangle((0.4, 1.45), 6.2, 1.7, facecolor=PRIMARY, alpha=0.10,
                                edgecolor=PRIMARY, lw=1.2))
    ax1.text(3.5, 3.55, "包层 n$_2$", ha="center", fontsize=9, color=OKABE_ITO["sky_blue"])
    ax1.text(3.5, 2.3, "纤芯 n$_1$ > n$_2$", ha="center", fontsize=9, color=PRIMARY)
    xs = [0.6, 1.8, 3.0, 4.2, 5.4, 6.4]
    ys = [2.3, 1.5, 3.1, 1.5, 3.1, 1.5]
    ax1.plot(xs, ys, color=SECONDARY, lw=1.8)
    ax1.annotate("全反射", xy=(1.8, 1.5), xytext=(1.3, 0.95), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax1.text(0.4, 0.25, "入射角 > 临界角 θc 时，光在芯/包层界面被弹回", fontsize=8.5)

    # (b) 损耗窗口
    wl = np.linspace(780, 1650, 1200)
    loss = (0.18 + 0.9 * np.exp(-0.5 * ((wl - 850) / 35) ** 2)
            + 1.6 * np.exp(-0.5 * ((wl - 1380) / 60) ** 2)
            + 2.6 * np.exp(-0.5 * ((wl - 950) / 40) ** 2))
    loss = np.maximum(loss, 0.16)
    ax2.plot(wl, loss, color=PRIMARY, lw=1.8)
    for center, name in [(850, "850 nm\n多模短距"), (1310, "1310 nm\n零色散"), (1550, "1550 nm\n最低损耗")]:
        ax2.axvline(center, color=ACCENT, ls="--", lw=0.9, alpha=0.8)
        ax2.text(center, 3.3, name, ha="center", fontsize=8, color=ACCENT)
    ax2.set_xlim(780, 1650)
    ax2.set_ylim(0, 4.0)
    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("损耗 (dB/km，示意)")
    ax2.set_title("三个低损耗窗口：1550 nm 最低")
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.5", "6-5-fiber-windows", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.5）：公式配图与器件结构图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, YELLOW, arrow, panel_grid, point, save


def _photon_energy(output_dir: Path | None) -> Path:
    """E(eV)=1.24/lambda(um) 曲线与 Si/GaAs/InGaAs 带隙对应的截止波长。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8)
    lam = np.linspace(0.4, 2.0, 600)
    ax1.plot(lam, 1.24 / lam, color=PRIMARY, lw=2.0, label=r"$E=1.24/\lambda$")
    ax1.axvspan(0.4, 0.7, color=YELLOW, alpha=0.22, lw=0)
    ax1.text(0.55, 3.35, "可见光", ha="center", fontsize=8.5, color="#7a6a00")
    marks = [
        (0.5, "0.5 $\\mu$m：2.48 eV", (-6, 16)),
        (0.85, "850 nm：1.46 eV", (-20, 18)),
        (1.31, "1310 nm：0.95 eV", (-32, -28)),
        (1.55, "1550 nm：0.80 eV", (-18, -38)),
    ]
    for x, lab, off in marks:
        y = 1.24 / x
        ax1.plot([x], [y], "o", color=SECONDARY, ms=5)
        ax1.annotate(lab, xy=(x, y), xytext=off, textcoords="offset points", fontsize=8, color=SECONDARY)
    ax1.set_xlim(0.4, 2.0)
    ax1.set_ylim(0, 3.7)
    ax1.set_xlabel(r"波长 $\lambda$ ($\mu$m)")
    ax1.set_ylabel("光子能量 E (eV)")
    ax1.set_title("波长越短，单光子能量越高", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)

    names = ["Si", "GaAs", "InGaAs"]
    egs = [1.12, 1.42, 0.75]
    cuts = [1.24 / e for e in egs]
    y = np.arange(len(names))
    ax2.barh(y, cuts, color=[SKY, ORANGE, GREEN], height=0.42)
    for i, (e, c) in enumerate(zip(egs, cuts)):
        ax2.text(c + 0.04, i, f"Eg={e:.2f} eV，截止 {c:.2f} $\\mu$m", va="center", fontsize=8.2)
    for wl, lab, yy, ha in ((0.85, "850 nm", 2.55, "center"), (1.31, "1310 nm", 2.55, "right"),
                            (1.55, "1550 nm", 2.72, "left")):
        ax2.axvline(wl, color=GREY, ls=":", lw=1.0)
        ax2.text(wl, yy, lab, ha=ha, fontsize=7.5, color="#555555")
    ax2.set_yticks(y, names)
    ax2.set_xlim(0, 3.25)
    ax2.set_ylim(-0.5, 2.8)
    ax2.set_xlabel(r"截止波长 $\lambda_c=1.24/E_g$ ($\mu$m)")
    ax2.set_title("带隙决定能吸收/发光的最长波长", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "6.5", "6-5-photon-energy", output_dir)


def _snell(output_dir: Path | None) -> Path:
    """斯涅尔定律：空气到玻璃的折射与折射角曲线。"""
    from matplotlib.patches import Arc, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)
    ax1.set_xlim(-1.9, 1.9)
    ax1.set_ylim(-1.5, 1.6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((-1.9, -1.5), 3.8, 1.5, facecolor=SKY, alpha=0.12, lw=0))
    ax1.plot([-1.9, 1.9], [0, 0], color="#333333", lw=1.4)
    ax1.plot([0, 0], [-1.35, 1.4], color=GREY, ls="--", lw=1.0)
    ax1.text(1.8, 0.10, r"$n_1=1.0$（空气）", ha="right", fontsize=9)
    ax1.text(1.8, -0.28, r"$n_2=1.5$（玻璃）", ha="right", fontsize=9, color=PRIMARY)
    th1 = np.deg2rad(45.0)
    th2 = np.arcsin(np.sin(th1) / 1.5)
    ax1.annotate("", xy=(0, 0), xytext=(-1.15 * np.sin(th1), 1.15 * np.cos(th1)),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax1.annotate("", xy=(1.0 * np.sin(th2), -1.0 * np.cos(th2)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax1.annotate("", xy=(0.9 * np.sin(th1), 0.9 * np.cos(th1)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, ls="--"))
    ax1.add_patch(Arc((0, 0), 0.95, 0.95, theta1=90, theta2=135, color=SECONDARY, lw=1.1))
    ax1.text(-0.45, 0.66, r"$\theta_1=45^\circ$", color=SECONDARY, fontsize=9.5)
    ax1.add_patch(Arc((0, 0), 0.95, 0.95, theta1=270, theta2=270 + np.degrees(th2), color=PRIMARY, lw=1.1))
    ax1.text(0.52, -0.52, r"$\theta_2=28.1^\circ$", color=PRIMARY, fontsize=9.5)
    ax1.text(0, 1.46, r"$n_1\sin\theta_1=n_2\sin\theta_2$", ha="center", fontsize=10.5)
    ax1.text(0, -1.35, "虚线为反射光（部分反射）", ha="center", fontsize=8, color="#666666")
    ax1.set_title("光从空气进玻璃：向法线偏折", fontsize=10)

    th = np.linspace(0, 89.9, 500)
    ax2.plot(th, np.degrees(np.arcsin(np.sin(np.deg2rad(th)) / 1.5)), color=PRIMARY, lw=2.0,
             label=r"空气 $\to$ 玻璃（$n_1=1.0$，$n_2=1.5$）")
    thc = np.degrees(np.arcsin(1 / 1.5))
    th2s = np.linspace(0, thc, 400)
    ax2.plot(th2s, np.degrees(np.arcsin(1.5 * np.sin(np.deg2rad(th2s)))), color=SECONDARY, lw=2.0,
             label=r"玻璃 $\to$ 空气（$n_1=1.5$，$n_2=1.0$）")
    ax2.axvline(thc, color=GREY, ls=":", lw=1.0)
    ax2.text(thc + 2, 14, r"$\theta_c=41.8^\circ$", fontsize=8.5, color="#555555")
    point(ax2, 45, 28.1, r"$45^\circ \to 28.1^\circ$", dx=12, dy=8, color=PRIMARY, fontsize=8.5)
    ax2.set_xlim(0, 90)
    ax2.set_ylim(0, 90)
    ax2.set_xlabel(r"入射角 $\theta_1$ ($^\circ$)")
    ax2.set_ylabel(r"折射角 $\theta_2$ ($^\circ$)")
    ax2.set_title("折射角随入射角的变化", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="center right", fontsize=7.8, frameon=False)
    return save(fig, "6.5", "6-5-snell", output_dir)


def _critical_angle(output_dir: Path | None) -> Path:
    """全反射：临界角、小于/大于临界角的光路，以及临界角随折射率比的变化。"""
    from matplotlib.patches import Arc, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)
    ax1.set_xlim(-1.9, 1.9)
    ax1.set_ylim(-1.45, 1.55)
    ax1.axis("off")
    ax1.add_patch(Rectangle((-1.9, -1.45), 3.8, 1.45, facecolor=SKY, alpha=0.12, lw=0))
    ax1.plot([-1.9, 1.9], [0, 0], color="#333333", lw=1.4)
    ax1.plot([0, 0], [-1.3, 1.35], color=GREY, ls="--", lw=1.0)
    ax1.text(1.8, 0.12, r"$n_2=1.0$（光疏）", ha="right", fontsize=9)
    ax1.text(1.8, -0.28, r"$n_1=1.5$（光密）", ha="right", fontsize=9, color=PRIMARY)
    a1 = np.deg2rad(30)
    a2 = np.arcsin(1.5 * np.sin(a1))
    ax1.annotate("", xy=(0, 0), xytext=(-0.9 * np.sin(a1), -0.9 * np.cos(a1)),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
    ax1.annotate("", xy=(0.8 * np.sin(a2), 0.8 * np.cos(a2)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
    ax1.text(0.78, 0.75, r"$\theta_1=30^\circ<\theta_c$" "\n折射出去", fontsize=8.2, color=SECONDARY)
    b1 = np.deg2rad(60)
    ax1.annotate("", xy=(0, 0), xytext=(-0.85 * np.sin(b1), -0.85 * np.cos(b1)),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax1.annotate("", xy=(0.85 * np.sin(b1), -0.85 * np.cos(b1)), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax1.text(-1.85, -1.32, r"$\theta_1=60^\circ>\theta_c$：全反射回光密介质", fontsize=8.2, color=PRIMARY)
    thc = np.degrees(np.arcsin(1 / 1.5))
    ax1.add_patch(Arc((0, 0), 0.62, 0.62, theta1=90, theta2=90 + thc, color=ORANGE, lw=1.2))
    ax1.text(-0.18, 0.42, r"$\theta_c$", color=ORANGE, fontsize=9.5)
    ax1.text(0, 1.42, r"$\theta_c=\arcsin(n_2/n_1)=41.8^\circ$", ha="center", fontsize=9.5)
    ax1.set_title("光从光密射向光疏：超过临界角就全反射", fontsize=9.5)

    r = np.linspace(0.05, 0.995, 500)
    ax2.plot(r, np.degrees(np.arcsin(r)), color=PRIMARY, lw=2.0)
    for ratio, lab, off, ha in ((1 / 1.5, r"玻璃/空气 0.67" "\n" r"$\theta_c=41.8^\circ$", (12, -30), "left"),
                                (1.45 / 1.47, r"光纤 1.45/1.47" "\n" r"$\theta_c=80.6^\circ$", (-40, -40), "right")):
        y = np.degrees(np.arcsin(ratio))
        ax2.plot([ratio], [y], "o", color=SECONDARY, ms=5)
        ax2.annotate(lab, xy=(ratio, y), xytext=off, textcoords="offset points", fontsize=8,
                     color=SECONDARY, ha=ha)
    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 95)
    ax2.set_xlabel(r"折射率比 $n_2/n_1$")
    ax2.set_ylabel(r"临界角 $\theta_c$ ($^\circ$)")
    ax2.set_title("折射率比越接近 1，临界角越大", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "6.5", "6-5-critical-angle", output_dir)


def _fiber_modes(output_dir: Path | None) -> Path:
    """多模 vs 单模光纤：纤芯尺寸、射线路径与脉冲展宽。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=4.0)
    for ax, title in ((ax1, "多模光纤：纤芯 50/62.5 $\\mu$m"), (ax2, "单模光纤：纤芯 9 $\\mu$m")):
        ax.set_xlim(0, 6.6)
        ax.set_ylim(0, 4.0)
        ax.axis("off")
        ax.add_patch(Rectangle((0.4, 1.65), 5.8, 1.75, facecolor=SKY, alpha=0.14,
                               edgecolor=SKY, lw=1.0))
        ax.text(5.95, 3.28, "包层", ha="right", fontsize=8, color="#2b6f9e")
        ax.set_title(title, fontsize=10)

    ax1.add_patch(Rectangle((0.4, 1.85), 5.8, 1.35, facecolor=PRIMARY, alpha=0.12,
                            edgecolor=PRIMARY, lw=1.2))
    ax1.text(5.95, 1.72, r"纤芯 $n_1$", ha="right", fontsize=8, color=PRIMARY)
    for n_bounce, color in ((2.5, SECONDARY), (4.5, ORANGE), (6.5, GREEN)):
        xs, ys = [0.4], [2.525]
        seg = 5.8 / n_bounce
        for k in range(int(np.ceil(n_bounce))):
            x0 = 0.4 + k * seg
            x1 = min(x0 + seg, 6.2)
            y1 = 3.2 if k % 2 == 0 else 1.85
            xs += [x0, x1]
            ys += [ys[-1], y1]
        ax1.plot(xs, ys, color=color, lw=1.3, alpha=0.9)
    x = np.linspace(0.4, 6.2, 500)
    ax1.plot(x, 0.55 + 0.55 * np.exp(-0.5 * ((x - 0.9) / 0.10) ** 2), color=GREY, lw=1.2)
    ax1.plot(x, 0.55 + 0.30 * np.exp(-0.5 * ((x - 4.7) / 0.65) ** 2), color=SECONDARY, lw=1.5)
    ax1.text(0.9, 1.22, "输入脉冲", ha="center", fontsize=8, color="#555555")
    ax1.text(4.7, 1.22, "输出脉冲：模间色散使其展宽", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(0.4, 0.08, "多条射线以不同角度全反射，到达时间不同", fontsize=8, color="#333333")

    ax2.add_patch(Rectangle((0.4, 2.42), 5.8, 0.21, facecolor=PRIMARY, alpha=0.16,
                            edgecolor=PRIMARY, lw=1.2))
    ax2.plot([0.4, 6.2], [2.525, 2.525], color=PRIMARY, lw=1.6)
    ax2.plot(x, 0.55 + 0.55 * np.exp(-0.5 * ((x - 0.9) / 0.10) ** 2), color=GREY, lw=1.2)
    ax2.plot(x, 0.55 + 0.55 * np.exp(-0.5 * ((x - 4.7) / 0.12) ** 2), color=PRIMARY, lw=1.5)
    ax2.text(0.9, 1.22, "输入脉冲", ha="center", fontsize=8, color="#555555")
    ax2.text(4.7, 1.22, "输出脉冲：几乎不展宽", ha="center", fontsize=8, color=PRIMARY)
    ax2.text(0.4, 0.08, "纤芯极细，只允许基模沿轴向传输，色散小", fontsize=8, color="#333333")
    ax2.text(0.4, 3.55, r"数值孔径 $NA=\sqrt{n_1^2-n_2^2}$（典型约 0.2）", fontsize=8, color="#333333")
    return save(fig, "6.5", "6-5-fiber-modes", output_dir)


def _led_vs_laser(output_dir: Path | None) -> Path:
    """LED 与激光器：结构（自发 vs 谐振腔受激）与 P-I 曲线。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=4.0)
    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.5, 3.3), 2.0, 1.1, facecolor=ORANGE, alpha=0.15, edgecolor=ORANGE, lw=1.0))
    ax1.add_patch(Rectangle((2.5, 3.3), 2.0, 1.1, facecolor=SKY, alpha=0.15, edgecolor=SKY, lw=1.0))
    ax1.text(1.5, 3.85, "P", ha="center", va="center", fontsize=10)
    ax1.text(3.5, 3.85, "N", ha="center", va="center", fontsize=10)
    for tx, ty in ((0.9, 4.7), (1.1, 3.0), (3.9, 4.75), (4.0, 3.0), (4.4, 3.85)):
        arrow(ax1, (2.5, 3.85), (tx, ty), color=ORANGE, lw=1.3)
    ax1.text(0.5, 4.95, "LED：PN 结自发复合，方向随机", fontsize=9, color=ORANGE)
    ax1.add_patch(Rectangle((0.5, 0.75), 4.1, 1.2, facecolor=GREEN, alpha=0.15, edgecolor=GREEN, lw=1.0))
    ax1.plot([0.5, 0.5], [0.65, 2.05], color="#333333", lw=3.0)
    ax1.plot([4.6, 4.6], [0.65, 2.05], color="#333333", lw=3.0)
    ax1.text(0.1, 0.35, "解理面（反射镜）", ha="left", fontsize=8)
    ax1.text(4.9, 0.35, "解理面（反射镜）", ha="right", fontsize=8)
    ax1.text(2.55, 1.35, "增益介质（PN 结/量子阱）", ha="center", va="center", fontsize=8.5)
    ax1.plot([0.75, 4.35], [1.15, 1.55], color=PRIMARY, lw=1.3)
    ax1.plot([4.35, 0.75], [1.55, 1.5], color=PRIMARY, lw=1.3)
    arrow(ax1, (4.6, 1.35), (5.9, 1.35), color=SECONDARY, lw=1.8)
    ax1.text(5.25, 1.6, "输出", ha="center", fontsize=8, color=SECONDARY)
    ax1.text(0.5, 2.25, "激光器：谐振腔反馈 + 受激辐射，沿腔轴放大", fontsize=9, color=GREEN)
    ax1.set_title("结构对比：自发辐射 vs 受激辐射", fontsize=10)

    I = np.linspace(0, 100, 300)
    Ith = 25.0
    led = 0.015 * I
    ld = np.where(I > Ith, 0.05 * (I - Ith), 0.0)
    ax2.plot(I, led, color=ORANGE, lw=2.0, label="LED：线性增长，无阈值")
    ax2.plot(I, ld, color=PRIMARY, lw=2.0, label="激光器：阈值以上陡升")
    ax2.axvline(Ith, color=GREY, ls="--", lw=1.0)
    ax2.text(1.5, 1.0, r"阈值电流 $I_{th}$ 约 25 mA", fontsize=8.5, color="#555555")
    ax2.text(1.5, 2.2, "阈值以下：受激辐射不足\n主要是自发辐射", fontsize=8, color="#555555")
    ax2.text(55, 4.05, "阈值以上：受激辐射占优\n谱窄、相干性好", fontsize=8, color=PRIMARY)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 4.7)
    ax2.set_xlabel("注入电流 I (mA)")
    ax2.set_ylabel("输出光功率 P (mW)")
    ax2.set_title("P-I 曲线：激光器有阈值，LED 没有", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    return save(fig, "6.5", "6-5-led-vs-laser", output_dir)


def _laser_threshold(output_dir: Path | None) -> Path:
    """激光器谐振腔与阈值条件：增益等于损耗。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.9)
    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0, 4.4)
    ax1.axis("off")
    ax1.add_patch(Rectangle((1.1, 1.5), 3.8, 1.2, facecolor=GREEN, alpha=0.16, edgecolor=GREEN, lw=1.0))
    ax1.plot([1.1, 1.1], [1.35, 2.85], color="#333333", lw=3.2)
    ax1.plot([4.9, 4.9], [1.35, 2.85], color="#333333", lw=3.2)
    ax1.text(1.1, 3.05, "解理面 R", ha="center", fontsize=8.5)
    ax1.text(4.9, 3.05, "解理面 R", ha="center", fontsize=8.5)
    ax1.text(3.0, 2.1, "增益介质 g，损耗 α", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(4.75, 2.5), xytext=(1.25, 2.5),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.annotate("", xy=(1.25, 1.7), xytext=(4.75, 1.7),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6))
    ax1.text(3.0, 2.68, "光在腔内往返放大", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.annotate("", xy=(0.65, 2.1), xytext=(1.15, 2.1),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(0.35, 2.1, "腔长 L", rotation=90, ha="center", va="center", fontsize=8.5)
    arrow(ax1, (4.9, 1.1), (5.9, 1.1), color=SECONDARY, lw=1.6)
    ax1.text(5.4, 0.75, "输出光", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(0.2, 4.05, r"起振条件：$g_{th}=\alpha+\frac{1}{L}\ln\frac{1}{R}$", fontsize=10)
    ax1.text(0.2, 0.35, "条件：增益介质 + 泵浦 + 谐振腔 + 粒子数反转", fontsize=8.5, color="#333333")
    ax1.set_title("激光器的谐振腔与阈值", fontsize=10)

    I = np.linspace(0, 100, 400)
    loss = np.full_like(I, 10.0)
    gain = np.where(I > 10, 0.6 * (I - 10), 0.0)
    Ith = 10 + 10 / 0.6
    ax2.plot(I, gain, color=PRIMARY, lw=2.0, label=r"模式增益 $g(I)$")
    ax2.plot(I, loss, color=SECONDARY, lw=2.0, ls="--", label=r"总损耗 $\alpha+\frac{1}{L}\ln\frac{1}{R}$")
    ax2.axvline(Ith, color=GREY, ls=":", lw=1.0)
    ax2.fill_between(I, loss, gain, where=(I > Ith), color=GREEN, alpha=0.15, lw=0)
    ax2.plot([Ith], [10.0], "o", color=ORANGE, ms=6)
    ax2.text(Ith + 2, 2.0, r"$I_{th}\approx26.7$ mA", fontsize=8.5, color=ORANGE)
    ax2.text(30, 5.0, "增益 < 损耗：光被衰减", fontsize=8.5, color="#555555")
    ax2.text(50, 15.0, "增益 > 损耗：净增益，起振", fontsize=8.5, color=GREEN)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 42)
    ax2.set_xlabel("注入电流 I (mA)")
    ax2.set_ylabel(r"增益 / 损耗 ($\mathrm{cm}^{-1}$)")
    ax2.set_title("阈值：增益曲线追上损耗线", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", fontsize=8, frameon=False)
    return save(fig, "6.5", "6-5-laser-threshold", output_dir)


def _modulation_chirp(output_dir: Path | None) -> Path:
    """直接调制（有啁啾）与外调制（波长恒定）的脉冲/波长对比。"""
    fig, axes = panel_grid(4, ncols=2, width=4.4, height=2.8)
    t = np.linspace(0, 4, 1000)
    env = 0.5 * (np.tanh((t - 1.0) / 0.07) - np.tanh((t - 3.0) / 0.07))
    p_ext = env
    ring = 1 + 0.22 * np.exp(-np.maximum(t - 1.0, 0) / 0.35) * np.sin(2 * np.pi * np.maximum(t - 1.0, 0) / 0.55)
    p_dir = np.clip(env * np.where(t >= 1.0, ring, 1.0), 0, None)
    dlam = env * 0.15 * (2.0 - t)

    axes[0].plot(t, p_dir, color=SECONDARY, lw=1.8)
    axes[0].set_ylim(-0.08, 1.45)
    axes[0].set_title("直接调制：调激光器电流", fontsize=9.5)
    axes[0].set_ylabel("光功率（归一化）")
    axes[0].text(0.15, 1.3, "弛豫振荡", fontsize=8, color=SECONDARY)
    axes[0].grid(True, ls="--")

    axes[2].plot(t, dlam, color=ORANGE, lw=1.8)
    axes[2].axhline(0, color=GREY, lw=0.8)
    axes[2].set_ylim(-0.25, 0.25)
    axes[2].set_xlabel("时间 (ns)")
    axes[2].set_ylabel(r"波长漂移 $\Delta\lambda$ (nm)")
    axes[2].set_title("啁啾：波长随电流漂移", fontsize=9.5)
    axes[2].text(0.15, -0.21, "经色散光纤后脉冲展宽", fontsize=8, color=ORANGE)
    axes[2].grid(True, ls="--")

    axes[1].plot(t, p_ext, color=PRIMARY, lw=1.8)
    axes[1].set_ylim(-0.08, 1.45)
    axes[1].set_title("外调制：激光器恒流 + MZM", fontsize=9.5)
    axes[1].text(1.1, 1.25, "波形干净", fontsize=8, color=PRIMARY)
    axes[1].grid(True, ls="--")

    axes[3].plot(t, np.zeros_like(t), color=PRIMARY, lw=1.8)
    axes[3].axhline(0, color=GREY, lw=0.8)
    axes[3].set_ylim(-0.25, 0.25)
    axes[3].set_xlabel("时间 (ns)")
    axes[3].set_title("波长恒定，啁啾小", fontsize=9.5)
    axes[3].text(0.15, -0.21, "适合高速长距离", fontsize=8, color=PRIMARY)
    axes[3].grid(True, ls="--")
    return save(fig, "6.5", "6-5-modulation-chirp", output_dir)


def _pin_photodiode(output_dir: Path | None) -> Path:
    """PIN 剖面与反偏能带：光子在 I 区吸收并分离载流子。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.9)
    ax1.set_xlim(0, 6.0)
    ax1.set_ylim(0, 4.8)
    ax1.axis("off")
    ax1.add_patch(Rectangle((1.0, 2.55), 4.0, 0.45, facecolor=ORANGE, alpha=0.22, edgecolor=ORANGE, lw=1.0))
    ax1.add_patch(Rectangle((1.0, 0.75), 4.0, 1.8, facecolor=YELLOW, alpha=0.16, edgecolor="#b9a400", lw=1.0))
    ax1.add_patch(Rectangle((1.0, 0.35), 4.0, 0.4, facecolor=SKY, alpha=0.22, edgecolor=SKY, lw=1.0))
    ax1.text(5.15, 2.77, r"P$^+$（接 -）", va="center", fontsize=8.5)
    ax1.text(5.15, 1.65, "I 本征层\n（宽耗尽区）", va="center", fontsize=8.5)
    ax1.text(5.15, 0.55, r"N（接 +）", va="center", fontsize=8.5)
    ax1.annotate("", xy=(2.0, 1.9), xytext=(2.0, 4.5),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax1.text(2.12, 4.15, r"光子 $hf>E_g$", fontsize=8.5, color=SECONDARY)
    ax1.plot([3.3], [2.0], "o", color=PRIMARY, ms=7)
    ax1.text(3.42, 2.0, "e-", fontsize=8.5, color=PRIMARY, va="center")
    ax1.plot([2.6], [1.35], "o", mfc="white", mec=SECONDARY, ms=7, mew=1.5)
    ax1.text(2.72, 1.35, "h+", fontsize=8.5, color=SECONDARY, va="center")
    arrow(ax1, (3.35, 1.9), (3.35, 0.85), color=PRIMARY, lw=1.4)
    arrow(ax1, (2.55, 1.45), (2.55, 2.45), color=SECONDARY, lw=1.4)
    ax1.text(3.65, 1.25, "电子被电场\n扫向 N", fontsize=7.8, color=PRIMARY)
    ax1.text(1.15, 2.15, "空穴扫向 P+", fontsize=7.8, color=SECONDARY)
    ax1.text(0.2, 0.05, r"响应度 $R=\eta q/(hf)$：$\eta$ 越高、波长越短，R 越大", fontsize=8)
    ax1.set_title("PIN 剖面：光在 I 区被吸收", fontsize=10)

    ax2.set_xlim(0, 6.0)
    ax2.set_ylim(0, 4.8)
    ax2.axis("off")
    x = np.linspace(0.5, 5.5, 200)
    ec = 4.1 - 0.32 * (x - 0.5)
    ev = ec - 2.2
    ax2.plot(x, ec, color=PRIMARY, lw=2.0)
    ax2.plot(x, ev, color=SECONDARY, lw=2.0)
    ax2.fill_between(x, ev, ec, color=GREY, alpha=0.12, lw=0)
    ax2.text(5.55, ec[-1], "Ec", color=PRIMARY, fontsize=9, va="center")
    ax2.text(5.55, ev[-1], "Ev", color=SECONDARY, fontsize=9, va="center")
    ax2.annotate("", xy=(2.2, 4.1 - 0.32 * 1.7), xytext=(2.2, 4.1 - 0.32 * 1.7 - 2.2),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
    ax2.text(2.32, 2.6, r"吸收光子 $hf>E_g$", fontsize=8.5, color=ORANGE)
    xe = 2.2
    ax2.plot([xe], [4.1 - 0.32 * (xe - 0.5)], "o", color=PRIMARY, ms=6)
    ax2.plot([xe], [4.1 - 0.32 * (xe - 0.5) - 2.2], "o", mfc="white", mec=SECONDARY, ms=6, mew=1.5)
    arrow(ax2, (2.35, 3.55), (4.3, 2.9), color=PRIMARY, lw=1.4)
    ax2.text(3.3, 3.55, "e- 向 N 漂移", fontsize=8, color=PRIMARY)
    arrow(ax2, (2.05, 1.3), (0.9, 1.75), color=SECONDARY, lw=1.4)
    ax2.text(0.6, 1.15, "h+ 向 P+ 漂移", fontsize=8, color=SECONDARY)
    ax2.text(0.2, 0.35, "反偏电场把电子-空穴对迅速拉开，形成光电流", fontsize=8)
    ax2.text(0.2, 4.55, r"渡越时间 $t_{tr}=W/v_{sat}$ 与 RC 限制带宽", fontsize=8.2, color="#333333")
    ax2.set_title("反偏能带：光生载流子被扫出", fontsize=10)
    return save(fig, "6.5", "6-5-pin-photodiode", output_dir)


def _apd_avalanche(output_dir: Path | None) -> Path:
    """APD：碰撞电离倍增与增益-偏压曲线。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.9)
    ax1.set_xlim(0, 6.0)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.6, 0.6), 4.8, 3.4, facecolor=SKY, alpha=0.08, edgecolor=GREY, lw=1.0))
    ax1.text(0.8, 3.75, "高电场区（反偏接近击穿）", fontsize=8.5, color="#333333")
    ax1.annotate("", xy=(1.6, 2.3), xytext=(0.6, 2.3),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2.0))
    ax1.text(0.62, 2.55, "光子", fontsize=8.5, color=ORANGE)
    xs = [1.8, 2.6, 3.4, 4.2, 5.0]
    counts = [1, 2, 3, 5, 8]
    for i, (x, n) in enumerate(zip(xs, counts)):
        for k in range(n):
            yy = 2.3 + (k - (n - 1) / 2) * 0.28
            ax1.plot([x], [yy], "o", color=PRIMARY if i < 3 else SECONDARY, ms=5)
    for i in range(len(xs) - 1):
        arrow(ax1, (xs[i] + 0.1, 2.3), (xs[i + 1] - 0.1, 2.3), color=GREY, lw=1.0)
    ax1.text(2.6, 0.95, "碰撞电离：一个载流子撞出更多电子-空穴对", ha="center", fontsize=8.5)
    ax1.text(2.6, 0.55, "结果：光电流被倍增 M 倍（典型 M=10~30）", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.set_title("APD：雪崩倍增放大光电流", fontsize=10)

    Vbr = 50.0
    V = np.linspace(0, 49.6, 500)
    M = 1.0 / (1.0 - (V / Vbr) ** 3)
    ax2.plot(V, M, color=PRIMARY, lw=2.0)
    ax2.axvline(Vbr, color=SECONDARY, ls="--", lw=1.2)
    ax2.text(Vbr - 1, 22, r"击穿 $V_{BR}$", ha="right", fontsize=8.5, color=SECONDARY)
    Vop = Vbr * (1 - 0.1) ** (1 / 3)
    ax2.plot([Vop], [10], "o", color=ORANGE, ms=6)
    ax2.annotate("工作点 M=10\n约 48.3 V", xy=(Vop, 10), xytext=(-70, 20), textcoords="offset points",
                 fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 52)
    ax2.set_ylim(0, 30)
    ax2.set_xlabel("反向偏压 V (V)")
    ax2.set_ylabel("倍增因子 M")
    ax2.set_title("增益随反偏升高，越近击穿越陡", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.text(2, 25, "增益高 -> 灵敏度高\n但 excess noise 与带宽折中", fontsize=8, color="#333333")
    return save(fig, "6.5", "6-5-apd-avalanche", output_dir)


def _solar_iv(output_dir: Path | None) -> Path:
    """光伏 I-V 曲线：Isc、Voc、最大功率点与填充因子。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=4.1)
    nvt = 0.65 / 18.0
    I0 = 1.5e-8
    V = np.linspace(0, 0.74, 500)
    for iph, color, lab in ((0.5, SKY, "0.5 倍光强"), (1.0, PRIMARY, "1 倍光强"), (1.5, SECONDARY, "1.5 倍光强")):
        I = iph - I0 * (np.exp(V / nvt) - 1)
        mask = I >= 0
        ax.plot(V[mask], I[mask], color=color, lw=2.0, label=lab)
    I1 = 1.0 - I0 * (np.exp(V / nvt) - 1)
    P1 = V * np.maximum(I1, 0)
    idx = int(np.argmax(P1))
    vm, im, pm = V[idx], I1[idx], P1[idx]
    ax.plot([vm], [im], "o", color=ORANGE, ms=6)
    ax.plot([0, vm, vm], [im, im, 0], ls="--", color=ORANGE, lw=1.0)
    ax.annotate(f"最大功率点\nP_max={pm:.2f}（归一化）", xy=(vm, im), xytext=(0.04, 0.66),
                fontsize=8, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.plot([0], [1.0], "o", color=PRIMARY, ms=5)
    ax.text(0.02, 1.08, r"短路电流 $I_{sc}$", fontsize=8.5, color=PRIMARY)
    voc = nvt * np.log(1.0 / I0 + 1)
    ax.plot([voc], [0], "o", color=PRIMARY, ms=5)
    ax.annotate(r"开路电压 $V_{oc}$", xy=(voc, 0), xytext=(voc - 0.27, 0.30), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ff = pm / (1.0 * voc)
    ax.text(0.03, 0.15, r"填充因子 $FF=P_{max}/(V_{oc}I_{sc})=" + f"{ff:.2f}" + "$", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 0.74)
    ax.set_ylim(0, 1.9)
    ax.set_xlabel("输出电压 V (V)")
    ax.set_ylabel("输出电流 I（归一化）")
    ax.set_title("光伏 I-V 曲线：光强升高，电流按比例增大", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.9)
    return save(fig, "6.5", "6-5-solar-iv", output_dir)


def _mzm_transfer(output_dir: Path | None) -> Path:
    """MZM：双臂相位调制再合束，传输曲线与正交点。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.9)
    ax1.set_xlim(0, 6.3)
    ax1.set_ylim(0, 4.2)
    ax1.axis("off")
    arrow(ax1, (0.2, 2.0), (1.0, 2.0), color=PRIMARY, lw=2.0)
    ax1.text(0.15, 2.25, "输入光", fontsize=8.5, color=PRIMARY)
    ax1.plot([1.0, 1.35], [2.0, 3.0], color=PRIMARY, lw=1.6)
    ax1.plot([1.0, 1.35], [2.0, 1.0], color=PRIMARY, lw=1.6)
    ax1.plot([1.35, 4.45], [3.0, 3.0], color=PRIMARY, lw=1.6)
    ax1.plot([1.35, 4.45], [1.0, 1.0], color=PRIMARY, lw=1.6)
    ax1.plot([4.45, 5.0], [3.0, 2.0], color=PRIMARY, lw=1.6)
    ax1.plot([4.45, 5.0], [1.0, 2.0], color=PRIMARY, lw=1.6)
    ax1.plot([5.0, 5.4], [2.0, 2.0], color=PRIMARY, lw=1.6)
    arrow(ax1, (5.4, 2.0), (6.1, 2.0), color=PRIMARY, lw=2.0)
    ax1.text(5.45, 2.25, "输出光", fontsize=8.5, color=PRIMARY)
    ax1.add_patch(Rectangle((1.9, 3.15), 1.9, 0.38, facecolor=ORANGE, alpha=0.3, edgecolor=ORANGE, lw=1.0))
    ax1.add_patch(Rectangle((1.9, 0.47), 1.9, 0.38, facecolor=SKY, alpha=0.3, edgecolor=SKY, lw=1.0))
    ax1.text(2.85, 3.34, "相位调制电极 +", ha="center", va="center", fontsize=8)
    ax1.text(2.85, 0.66, "相位调制电极 -", ha="center", va="center", fontsize=8)
    ax1.text(2.85, 2.0, r"两臂相位差 $\Delta\phi$", ha="center", va="center", fontsize=8.5)
    ax1.text(0.2, 3.75, "推挽驱动：一臂加相位、一臂减相位，减小啁啾", fontsize=8.5, color="#333333")
    ax1.text(0.2, 0.05, r"合束干涉：$E_{out}=E_{in}\cos(\Delta\phi/2)$", fontsize=9)
    ax1.set_title("马赫-曾德尔调制器（MZM）结构", fontsize=10)

    dphi = np.linspace(0, 2 * np.pi, 500)
    p = np.cos(dphi / 2) ** 2
    ax2.plot(dphi / np.pi, p, color=PRIMARY, lw=2.0)
    ax2.axvline(0.5, color=ORANGE, ls="--", lw=1.1)
    ax2.plot([0.5], [0.5], "o", color=ORANGE, ms=6)
    ax2.annotate("正交点：斜率最大\n适合线性调制", xy=(0.5, 0.5), xytext=(0.62, 0.72), fontsize=8.5,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.axvspan(0.38, 0.62, color=ORANGE, alpha=0.12, lw=0)
    ax2.text(1.0, 0.08, "零点", ha="center", fontsize=8.5, color="#555555")
    ax2.text(1.75, 0.9, "峰值", ha="right", fontsize=8.5, color="#555555")
    ax2.set_xlim(0, 2)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel(r"相位差 $\Delta\phi/\pi$ (rad)")
    ax2.set_ylabel(r"归一化输出功率 $P_{out}/P_{in}$")
    ax2.set_title(r"传输曲线 $P_{out}/P_{in}=\cos^2(\Delta\phi/2)$", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "6.5", "6-5-mzm-transfer", output_dir)


def _link_budget(output_dir: Path | None) -> Path:
    """光链路预算瀑布图：发射功率逐项扣除损耗后与灵敏度比较。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    labels = ["发射 $P_t$", "光纤\n$L_{fiber}$", "连接器\n$L_{conn}$", "合波\n$L_{mux}$", "其他\n$L_{misc}$", "接收 $P_r$"]
    deltas = [-3.0, -1.0, -1.0, -0.5]
    levels = [0.0]
    for d in deltas:
        levels.append(levels[-1] + d)
    xs = np.arange(len(labels))
    ax.axhline(0, color=GREY, lw=0.9, ls="--")
    ax.plot([0], [0], "o", color=PRIMARY, ms=7)
    for i, d in enumerate(deltas, start=1):
        prev = levels[i - 1]
        ax.bar(i, d, bottom=prev, width=0.55, color=SECONDARY if i < 4 else ORANGE, alpha=0.85)
        if abs(d) >= 1.0:
            ax.text(i, prev + d / 2, f"{d:.1f} dB", ha="center", va="center", fontsize=8, color="white")
        else:
            ax.text(i, prev + 0.35, f"{d:.1f} dB", ha="center", fontsize=7.5, color=ORANGE)
        ax.plot([i - 1 + 0.275, i - 0.275], [prev, prev], color=GREY, ls=":", lw=0.9)
    pr = levels[-1]
    ax.plot([5], [pr], "o", color=PRIMARY, ms=7)
    ax.text(5, pr + 0.7, f"$P_r$={pr:.1f} dBm", ha="center", fontsize=8.5, color=PRIMARY)
    sens = -11.0
    ax.axhline(sens, color=SECONDARY, lw=1.4, ls="--")
    ax.text(0.0, sens - 1.1, f"接收灵敏度 = {sens:.1f} dBm（由探测器、带宽与 BER 决定）", fontsize=8.3, color=SECONDARY)
    margin = pr - sens
    ax.annotate("", xy=(5.45, sens), xytext=(5.45, pr),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.4))
    ax.text(5.58, (pr + sens) / 2, f"裕量 {margin:.1f} dB\n（工程留 3-6 dB）", fontsize=8.3, color=GREEN, va="center")
    ax.set_xticks(xs, labels)
    ax.set_xlim(-0.6, 7.2)
    ax.set_ylim(-13.5, 2.2)
    ax.set_ylabel("光功率 (dBm)")
    ax.set_title("光链路预算：逐项扣损耗，再看与灵敏度的余量", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "6.5", "6-5-link-budget", output_dir)


def _link_budget_20km(output_dir: Path | None) -> Path:
    """走一遍 20 km 链路：0 dBm 经 4+2+3 dB 到 -9 dBm，灵敏度 -20 dBm，裕量 11 dB。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.9)
    labels = ["发射\n0 dBm", "光纤 20 km\n0.2 dB/km", "连接器/WDM\n2 dB", "预留裕量\n3 dB", "接收"]
    deltas = [-4.0, -2.0, -3.0]
    levels = [0.0]
    for d in deltas:
        levels.append(levels[-1] + d)
    for i, d in enumerate(deltas, start=1):
        prev = levels[i - 1]
        ax.bar(i, d, bottom=prev, width=0.55, color=SECONDARY if i < 4 else ORANGE, alpha=0.85)
        ax.text(i, prev + d / 2, f"{d:.0f} dB", ha="center", va="center", fontsize=8.5, color="white")
        ax.plot([i - 1 + 0.275, i - 0.275], [prev, prev], color=GREY, ls=":", lw=0.9)
    ax.plot([0], [0], "o", color=PRIMARY, ms=7)
    ax.plot([4], [levels[-1]], "o", color=PRIMARY, ms=7)
    ax.text(4, levels[-1] + 0.9, "接收 -9 dBm\n总损耗 9 dB", ha="center", fontsize=8.5, color=PRIMARY)
    sens = -20.0
    ax.axhline(sens, color=SECONDARY, lw=1.4, ls="--")
    ax.text(0.0, sens - 1.2, "接收灵敏度 -20 dBm", fontsize=8.5, color=SECONDARY)
    margin = levels[-1] - sens
    ax.annotate("", xy=(4.35, sens), xytext=(4.35, levels[-1]),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.5))
    ax.text(4.5, (levels[-1] + sens) / 2, f"裕量 {margin:.0f} dB", fontsize=9, color=GREEN, va="center")
    ax.text(0.0, 2.0, "检查点：多模 850 nm 跑不了 20 km（模间色散限制）", fontsize=8.5, color="#333333")
    ax.set_xticks(range(len(labels)), labels)
    ax.set_xlim(-0.55, 5.9)
    ax.set_ylim(-23, 3.2)
    ax.set_ylabel("光功率 (dBm)")
    ax.set_title("走一遍：20 km 链路预算", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "6.5", "6-5-link-budget-20km", output_dir)


def _optical_module(output_dir: Path | None) -> Path:
    """光模块内部框图与常见封装速率。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.9, width_ratios=[1.25, 1.0])
    ax1.set_xlim(0, 7.4)
    ax1.set_ylim(0, 4.6)
    ax1.axis("off")

    def box(x, y, w, h, text, color):
        ax1.add_patch(Rectangle((x, y), w, h, facecolor=color, alpha=0.15, edgecolor=color, lw=1.1))
        ax1.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.2)

    box(0.2, 2.9, 1.1, 0.8, "电口", GREY)
    box(1.8, 2.9, 1.2, 0.8, "驱动器", PRIMARY)
    box(3.5, 2.9, 1.3, 0.8, "激光器", SECONDARY)
    box(0.2, 1.2, 1.1, 0.8, "电口", GREY)
    box(1.8, 1.2, 1.3, 0.8, "限幅放大", PRIMARY)
    box(3.6, 1.2, 1.4, 0.8, "PD/TIA", ACCENT)
    box(5.2, 0.3, 1.9, 0.95, "MCU\nDDM 诊断", ORANGE)
    arrow(ax1, (1.3, 3.3), (1.8, 3.3), color="#333333", lw=1.2)
    arrow(ax1, (3.0, 3.3), (3.5, 3.3), color="#333333", lw=1.2)
    arrow(ax1, (4.8, 3.3), (6.5, 3.3), color=SECONDARY, lw=1.5)
    ax1.text(5.9, 3.55, "光纤", fontsize=8.5, color=SECONDARY)
    arrow(ax1, (6.6, 1.6), (5.0, 1.6), color=ACCENT, lw=1.4)
    ax1.text(5.9, 1.85, "光纤", fontsize=8.5, color=ACCENT)
    arrow(ax1, (3.6, 1.6), (3.1, 1.6), color="#333333", lw=1.2)
    arrow(ax1, (1.8, 1.6), (1.3, 1.6), color="#333333", lw=1.2)
    arrow(ax1, (6.0, 1.25), (4.6, 2.85), color=ORANGE, lw=1.0, ls="--")
    ax1.text(0.2, 4.25, "发送：电 -> 光；接收：光 -> 电；DDM 监测温度、偏置与光功率", fontsize=8, color="#333333")
    ax1.text(0.2, 0.55, "选型看：速率、波长、距离、功耗", fontsize=8, color="#333333")
    ax1.set_title("光模块内部框图", fontsize=10)

    names = ["SFP", "SFP+", "QSFP", "QSFP-DD"]
    rates = [1, 10, 40, 400]
    lanes = ["1 通道", "1 通道", "4 x 10G", "8 x 50G"]
    y = np.arange(len(names))
    ax2.barh(y, rates, color=[SKY, PRIMARY, GREEN, ORANGE], height=0.5)
    ax2.set_xscale("log")
    for i, (r, l) in enumerate(zip(rates, lanes)):
        ax2.text(r * 1.12, i, f"{r}G\n{l}", va="center", fontsize=7.8)
    ax2.set_yticks(y, names)
    ax2.set_xlim(0.7, 2500)
    ax2.set_xlabel("典型速率 (Gbps，对数刻度)")
    ax2.set_title("常见光模块封装与速率", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "6.5", "6-5-optical-module", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _band_and_spectrum(output_dir),
        _fiber_and_windows(output_dir),
        _photon_energy(output_dir),
        _snell(output_dir),
        _critical_angle(output_dir),
        _fiber_modes(output_dir),
        _led_vs_laser(output_dir),
        _laser_threshold(output_dir),
        _modulation_chirp(output_dir),
        _pin_photodiode(output_dir),
        _apd_avalanche(output_dir),
        _solar_iv(output_dir),
        _mzm_transfer(output_dir),
        _link_budget(output_dir),
        _link_budget_20km(output_dir),
        _optical_module(output_dir),
    ]
