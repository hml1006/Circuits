"""1.15 电感：自感、互感与磁场储能。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.15"]


def _coil(ax, x0, y0, turns=5, pitch=0.3, radius=0.16, color=PRIMARY, vertical=False):
    from matplotlib.patches import Arc

    ax.plot([x0, x0 + turns * pitch], [y0, y0], color=color, lw=1.2)
    for i in range(turns):
        if vertical:
            center = (x0, y0 + i * pitch + radius)
            arc = Arc(center, 2 * radius, 2 * radius, theta1=-90, theta2=90)
        else:
            center = (x0 + i * pitch + radius, y0)
            arc = Arc(center, 2 * radius, 2 * radius, theta1=0, theta2=180)
        ax.add_patch(arc)
        arc.set_color(color)
        arc.set_linewidth(1.8)


def _self_mutual_energy(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.6, 3.9))

    # 左：自感——电流变化时，感应电动势总与变化趋势相反。
    _coil(ax1, 0.25, 1.0, turns=5)
    ax1.add_patch(
        FancyArrowPatch((0.35, 1.82), (1.25, 1.82), arrowstyle="->", color=ACCENT,
                        lw=2.0, mutation_scale=13)
    )
    ax1.text(0.8, 1.95, "电流 $i$ 增大", color=ACCENT, ha="center", fontsize=10)
    ax1.add_patch(
        FancyArrowPatch((1.45, 0.62), (0.55, 0.62), arrowstyle="->", color=SECONDARY,
                        lw=2.0, mutation_scale=13)
    )
    ax1.text(1.0, 0.38, "$e_L$ 阻碍电流增大", color=SECONDARY, ha="center", fontsize=10)
    ax1.text(0.9, 2.55, "$e_L = -L\\,\\mathrm{d}i/\\mathrm{d}t$", ha="center", fontsize=13,
             color=PRIMARY)
    ax1.set_xlim(-0.15, 2.1)
    ax1.set_ylim(0.0, 2.85)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("自感：电磁惯性，阻碍电流变化")

    # 中：互感——一个线圈的磁通穿过另一个线圈。
    _coil(ax2, 0.35, 0.35, turns=5, pitch=0.32, vertical=True)
    _coil(ax2, 1.45, 0.35, turns=5, pitch=0.32, vertical=True, color=SECONDARY)
    for y in (0.75, 1.25, 1.75):
        ax2.add_patch(
            FancyArrowPatch((0.62, y), (1.25, y), arrowstyle="->", color=ACCENT,
                            lw=1.3, mutation_scale=10)
        )
    ax2.plot([0.35], [2.1], "o", color=PRIMARY, ms=6)
    ax2.plot([1.45], [2.1], "o", color=SECONDARY, ms=6)
    ax2.text(0.3, 2.2, "同名端", fontsize=9, ha="left", color=OKABE_ITO["black"])
    ax2.text(0.9, 0.05, "磁通 $\\Phi_{21}$", color=ACCENT, ha="center", fontsize=10)
    ax2.text(0.95, 2.55, "$M = k\\sqrt{L_1L_2}$", ha="center", fontsize=13, color=PRIMARY)
    ax2.set_xlim(-0.1, 2.0)
    ax2.set_ylim(-0.1, 2.85)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("互感：变化的磁通“隔空传话”")

    # 右：储能与电流的平方成正比。
    current = np.linspace(0.0, 2.0, 300)
    energy = 0.5 * current ** 2
    ax3.plot(current, energy, color=PRIMARY, lw=2.0)
    ax3.plot([1.0, 2.0], [0.5, 2.0], "o", color=SECONDARY)
    ax3.annotate("$I_0$：$\\frac{1}{2}LI_0^2$", xy=(1.0, 0.5), xytext=(1.05, 0.15),
                 fontsize=9, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.annotate("$2I_0$：能量变 4 倍", xy=(2.0, 2.0), xytext=(0.85, 1.55),
                 fontsize=9, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax3.set_xlim(0, 2.15)
    ax3.set_ylim(0, 2.2)
    ax3.set_xlabel("电流 $I$")
    ax3.set_ylabel("磁场能 $W$")
    ax3.set_title("储能：$W = \\frac{1}{2}LI^2$")
    ax3.grid(True, linestyle="--")

    fig.suptitle("电感三件事：自感抗变化、互感传磁通、储能看电流平方")
    fig.tight_layout()
    return save_svg(fig, "1.15", "inductor-self-mutual", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.15）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, panel_grid, point, save  # noqa: E402


def _self_emf_waveform(output_dir: Path | None) -> Path:
    """自感电动势：电流变化才有 e_L，负号表示方向总与变化趋势相反。

    取 L = 10 mH、电流斜率 +/-200 A/s（与“走一遍”算例一致），故 e_L = -/+2 V。
    """
    fig, axes = panel_grid(2, ncols=1, width=7.2, height=2.6)
    t = np.linspace(0, 4, 801)
    i = np.where(t <= 1, 0.2 * t, np.where(t <= 2, 0.2, np.where(t <= 3, 0.2 * (3 - t), 0.0)))
    e = np.where((t > 0) & (t < 1), -2.0, np.where((t > 2) & (t < 3), 2.0, 0.0))
    for ax in axes:
        for k in (1, 2, 3):
            ax.axvline(k, color=GREY, ls=":", lw=0.9)
        ax.set_xlim(0, 4)
        ax.grid(True, ls="--")
    axes[0].plot(t, i, color=PRIMARY, lw=2.0)
    axes[0].set_ylim(-0.02, 0.27)
    axes[0].set_ylabel("电流 $i$ (A)")
    axes[0].text(0.5, 0.22, "电流增大", ha="center", fontsize=9, color=PRIMARY)
    axes[0].text(1.5, 0.22, "不变", ha="center", fontsize=9, color="#555555")
    axes[0].text(2.5, 0.22, "电流减小", ha="center", fontsize=9, color=PRIMARY)
    axes[0].set_title("同一电感中电流先升、停、再降（L = 10 mH）", fontsize=10)
    axes[1].plot(t, e, color=SECONDARY, lw=2.0)
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].set_ylim(-3.2, 3.2)
    axes[1].set_yticks([-2, 0, 2])
    axes[1].set_ylabel("$e_L$ (V)")
    axes[1].set_xlabel("时间 (ms)")
    axes[1].text(0.5, -2.75, "$-2$ V：阻碍电流增大", ha="center", fontsize=9, color=SECONDARY)
    axes[1].text(1.5, 0.45, "0 V：电流不变", ha="center", fontsize=9, color="#555555")
    axes[1].text(2.5, 2.45, "$+2$ V：阻碍电流减小", ha="center", fontsize=9, color=SECONDARY)
    axes[1].set_title("自感电动势 $e_L=-L\\,\\mathrm{d}i/\\mathrm{d}t$", fontsize=10)
    return save(fig, "1.15", "self-emf-waveform", output_dir)


def _self_app_curve(output_dir: Path | None) -> Path:
    """通电/断电自感：有电感时电流按指数慢慢变，无电感时是阶跃。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)
    t = np.linspace(0, 5, 400)
    ax1.plot(t, np.ones_like(t), "--", color=GREY, lw=1.4, label="无电感：阶跃")
    ax1.plot(t, 1 - np.exp(-t), color=PRIMARY, lw=2.0, label="有电感：$1-e^{-t/\\tau}$")
    ax1.plot([1], [1 - np.exp(-1)], "o", color=SECONDARY)
    point(ax1, 1, 1 - np.exp(-1), "$t=\\tau$：63%", dx=10, dy=-18, color=SECONDARY)
    ax1.set_xlim(0, 5)
    ax1.set_ylim(-0.03, 1.12)
    ax1.set_xlabel("时间（以 τ 为单位）")
    ax1.set_ylabel("电流 / 亮度")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax1.set_title("通电：灯泡逐渐变亮", fontsize=10)

    ax2.plot(t, np.zeros_like(t), "--", color=GREY, lw=1.4, label="无电感：阶跃")
    ax2.plot(t, np.exp(-t), color=SECONDARY, lw=2.0, label="有电感：$e^{-t/\\tau}$")
    point(ax2, 1, np.exp(-1), "$t=\\tau$：37%", dx=10, dy=10, color=SECONDARY)
    ax2.set_xlim(0, 5)
    ax2.set_ylim(-0.03, 1.12)
    ax2.set_xlabel("时间（以 τ 为单位）")
    ax2.set_ylabel("电流 / 亮度")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax2.set_title("断电：电流慢慢衰减（可能闪亮一下）", fontsize=10)
    return save(fig, "1.15", "self-app-curve", output_dir)


def _solenoid_geometry(output_dir: Path | None) -> Path:
    """长直螺线管的几何量：匝数 N、长度 l、截面积 S、磁导率 mu。"""
    from matplotlib.patches import Circle, Ellipse, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2, width_ratios=[1.55, 1.0])
    ax1.add_patch(Rectangle((0.4, 0.8), 3.0, 0.9, facecolor="#E2E2E2", edgecolor="#666666", lw=1.0))
    for x in np.linspace(0.62, 3.18, 8):
        ax1.add_patch(Ellipse((x, 1.25), 0.18, 1.08, fill=False, edgecolor=PRIMARY, lw=1.5))
    ax1.annotate("", xy=(3.4, 0.45), xytext=(0.4, 0.45),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax1.text(1.9, 0.18, "长度 $l$", ha="center", fontsize=10)
    ax1.text(1.9, 2.02, "$N$ 匝线圈", ha="center", fontsize=10, color=PRIMARY)
    ax1.text(1.9, 1.25, "磁芯 $\\mu$", ha="center", va="center", fontsize=10, color="#333333",
             bbox=dict(facecolor="#E2E2E2", edgecolor="none", pad=1.5))
    ax1.set_xlim(0.1, 3.7)
    ax1.set_ylim(0.0, 2.25)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("长直螺线管：结构决定电感量", fontsize=10)

    ax2.add_patch(Circle((0, 0.45), 0.55, facecolor="#E2E2E2", edgecolor="#666666", lw=1.0))
    ax2.text(0, 0.45, "$S$", ha="center", va="center", fontsize=12)
    ax2.text(0, 1.25, "横截面积 $S$", ha="center", fontsize=10)
    ax2.text(0, -0.35, "磁导率 $\\mu$", ha="center", fontsize=10)
    ax2.text(0, -0.95, "$L=\\mu\\dfrac{N^2}{l}S=\\mu n^2V$", ha="center", fontsize=13, color=PRIMARY)
    ax2.set_xlim(-1.35, 1.35)
    ax2.set_ylim(-1.25, 1.55)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("截面积与公式", fontsize=10)
    return save(fig, "1.15", "solenoid-geometry", output_dir)


def _inductance_factors(output_dir: Path | None) -> Path:
    """四个因素对电感量的方向：N 平方增、S 正比增、l 反比减、铁芯显著增。"""
    from matplotlib.patches import Circle, Ellipse, Rectangle

    fig, axes = panel_grid(4, ncols=2, width=3.4, height=2.5)
    # 匝数：少 -> 多，L 按平方增大。
    ax = axes[0]
    _coil(ax, 0.15, 0.95, turns=2, pitch=0.32, radius=0.15, color=GREY)
    _coil(ax, 0.15, 0.25, turns=4, pitch=0.25, radius=0.14, color=PRIMARY)
    ax.text(1.75, 0.95, "少", fontsize=9, color=GREY, va="center")
    ax.text(1.75, 0.25, "多", fontsize=9, color=PRIMARY, va="center")
    ax.text(0.85, 1.55, "$L$ 按 $N^2$ 增大", ha="center", fontsize=9)
    ax.set_xlim(-0.1, 2.15)
    ax.set_ylim(0.0, 1.75)
    ax.axis("off")
    ax.set_title("匝数 $N$ 增大", fontsize=10)

    # 面积：小圆 -> 大圆。
    ax = axes[1]
    ax.add_patch(Circle((0.45, 0.7), 0.25, fill=False, edgecolor=GREY, lw=1.4))
    ax.add_patch(Circle((1.45, 0.7), 0.45, fill=False, edgecolor=PRIMARY, lw=1.6))
    ax.text(0.45, 0.25, "小 $S$", ha="center", fontsize=9, color=GREY)
    ax.text(1.45, 0.13, "大 $S$", ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.95, 1.45, "$L$ 成正比增大", ha="center", fontsize=9)
    ax.set_xlim(0, 2.0)
    ax.set_ylim(0, 1.75)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("面积 $S$ 增大", fontsize=10)

    # 长度：短 -> 长。
    ax = axes[2]
    _coil(ax, 0.15, 0.9, turns=2, pitch=0.22, radius=0.13, color=GREY)
    _coil(ax, 0.15, 0.25, turns=5, pitch=0.25, radius=0.13, color=PRIMARY)
    ax.text(1.55, 0.9, "短", fontsize=9, color=GREY, va="center")
    ax.text(1.55, 0.25, "长", fontsize=9, color=PRIMARY, va="center")
    ax.text(0.85, 1.55, "$L$ 成反比减小", ha="center", fontsize=9)
    ax.set_xlim(-0.1, 2.0)
    ax.set_ylim(0.0, 1.75)
    ax.axis("off")
    ax.set_title("长度 $l$ 增大", fontsize=10)

    # 铁芯：空芯 -> 磁芯。
    ax = axes[3]
    ax.add_patch(Rectangle((0.35, 0.55), 0.55, 0.5, facecolor="white", edgecolor=GREY, lw=1.2))
    ax.add_patch(Rectangle((1.25, 0.55), 0.55, 0.5, facecolor="#BFBFBF", edgecolor="#555555", lw=1.2))
    for x in (0.55, 0.7):
        ax.add_patch(Ellipse((x, 0.8), 0.1, 0.65, fill=False, edgecolor=GREY, lw=1.2))
    for x in (1.45, 1.6):
        ax.add_patch(Ellipse((x, 0.8), 0.1, 0.65, fill=False, edgecolor=PRIMARY, lw=1.3))
    ax.text(0.62, 0.35, "空芯", ha="center", fontsize=9, color=GREY)
    ax.text(1.52, 0.35, "铁芯", ha="center", fontsize=9, color=PRIMARY)
    ax.text(1.05, 1.45, "$\\mu$ 大增，$L$ 显著增大", ha="center", fontsize=9)
    ax.set_xlim(0, 2.15)
    ax.set_ylim(0, 1.75)
    ax.axis("off")
    ax.set_title("插入铁芯", fontsize=10)
    return save(fig, "1.15", "inductance-factors", output_dir)


def _inductor_ac_dc(output_dir: Path | None) -> Path:
    """电感元件的特性：直流相当于短路，交流感抗 X_L = 2 pi f L 随频率线性增大。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.4)
    f = np.linspace(0, 1000, 400)
    xl = 2 * np.pi * f * 0.01
    ax.plot(f, xl, color=PRIMARY, lw=2.0, label="$X_L=2\\pi fL$（L=10 mH）")
    for ff, lab, xytext in ((50, "50 Hz：3.1 $\\Omega$", (150, 3.0)),
                            (1000, "1 kHz：63 $\\Omega$", (820, 67))):
        x0 = 2 * np.pi * ff * 0.01
        ax.plot([ff], [x0], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(ff, x0), xytext=xytext, fontsize=9, color=SECONDARY, ha="left", va="bottom",
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax.annotate("$f=0$（直流）：$X_L=0$，相当于短路", xy=(0, 0), xytext=(30, 42), fontsize=9,
                color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 72)
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("感抗 $X_L$ ($\\Omega$)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("感抗与频率成正比：直流短路，交流越频繁阻碍越大", fontsize=10)
    return save(fig, "1.15", "inductor-ac-dc", output_dir)


def _mutual_emf_waveform(output_dir: Path | None) -> Path:
    """互感电动势：线圈 1 电流变化才在线圈 2 中感应出 e_21。

    取 M = 5 mH、di_1/dt = +/-200 A/s，故 e_21 = -/+1 V。
    """
    fig, axes = panel_grid(2, ncols=1, width=7.2, height=2.6)
    t = np.linspace(0, 4, 801)
    i1 = np.where(t <= 1, 0.2 * t, np.where(t <= 2, 0.2, np.where(t <= 3, 0.2 * (3 - t), 0.0)))
    e21 = np.where((t > 0) & (t < 1), -1.0, np.where((t > 2) & (t < 3), 1.0, 0.0))
    for ax in axes:
        for k in (1, 2, 3):
            ax.axvline(k, color=GREY, ls=":", lw=0.9)
        ax.set_xlim(0, 4)
        ax.grid(True, ls="--")
    axes[0].plot(t, i1, color=PRIMARY, lw=2.0)
    axes[0].set_ylim(-0.02, 0.27)
    axes[0].set_ylabel("$i_1$ (A)")
    axes[0].text(0.5, 0.22, "线圈 1 电流增大", ha="center", fontsize=9, color=PRIMARY)
    axes[0].text(1.5, 0.22, "不变", ha="center", fontsize=9, color="#555555")
    axes[0].text(2.5, 0.22, "电流减小", ha="center", fontsize=9, color=PRIMARY)
    axes[0].set_title("线圈 1 的电流变化（M = 5 mH）", fontsize=10)
    axes[1].plot(t, e21, color=SECONDARY, lw=2.0)
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].set_ylim(-1.6, 1.6)
    axes[1].set_yticks([-1, 0, 1])
    axes[1].set_ylabel("$e_{21}$ (V)")
    axes[1].set_xlabel("时间 (ms)")
    axes[1].text(0.5, -1.35, "$-1$ V：阻碍 $i_1$ 增大", ha="center", fontsize=9, color=SECONDARY)
    axes[1].text(1.5, 0.25, "0 V", ha="center", fontsize=9, color="#555555")
    axes[1].text(2.5, 1.2, "$+1$ V：阻碍 $i_1$ 减小", ha="center", fontsize=9, color=SECONDARY)
    axes[1].set_title("线圈 2 的互感电动势 $e_{21}=-M\\,\\mathrm{d}i_1/\\mathrm{d}t$", fontsize=10)
    return save(fig, "1.15", "mutual-emf-waveform", output_dir)


def _mutual_coupling(output_dir: Path | None) -> Path:
    """耦合系数：紧耦合共享磁通多、M 大；松耦合漏磁多、M 小。"""
    from matplotlib.patches import Ellipse, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    # 左：同一铁芯上的两个线圈，磁通几乎全部共享。
    ax1.add_patch(Rectangle((0.2, 0.75), 3.0, 0.8, facecolor="#E2E2E2", edgecolor="#666666", lw=1.0))
    for x in (0.65, 0.85):
        ax1.add_patch(Ellipse((x, 1.15), 0.16, 1.0, fill=False, edgecolor=PRIMARY, lw=1.6))
    for x in (2.45, 2.65):
        ax1.add_patch(Ellipse((x, 1.15), 0.16, 1.0, fill=False, edgecolor=SECONDARY, lw=1.6))
    arrow(ax1, (1.15, 1.15), (2.05, 1.15), color=ACCENT, lw=1.8)
    ax1.text(1.6, 1.78, "共享磁通", ha="center", fontsize=9, color=ACCENT)
    ax1.text(0.75, 0.35, "线圈 1", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(2.55, 0.35, "线圈 2", ha="center", fontsize=9, color=SECONDARY)
    ax1.text(1.6, 2.35, "k = 1（紧耦合）：$M\\approx\\sqrt{L_1L_2}$", ha="center", fontsize=10, color=PRIMARY)
    ax1.set_xlim(0, 3.4)
    ax1.set_ylim(0.1, 2.6)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("贴合紧：磁通几乎全共享", fontsize=10)

    # 右：两线圈相距很远，大部分磁通漏掉。
    for x in (0.35, 0.55):
        ax2.add_patch(Ellipse((x, 1.15), 0.16, 1.0, fill=False, edgecolor=PRIMARY, lw=1.6))
    for x in (2.75, 2.95):
        ax2.add_patch(Ellipse((x, 1.15), 0.16, 1.0, fill=False, edgecolor=SECONDARY, lw=1.6))
    for w, h, ls in ((0.95, 1.35, "--"), (1.35, 1.75, ":")):
        ax2.add_patch(Ellipse((0.75, 1.15), w, h, fill=False, edgecolor=ORANGE, lw=1.2, ls=ls))
    arrow(ax2, (1.5, 1.15), (2.55, 1.15), color=GREY, lw=1.0, ls="--")
    ax2.text(0.75, 2.2, "漏磁（没穿过线圈 2）", ha="center", fontsize=9, color=ORANGE)
    ax2.text(1.75, 0.5, "穿过线圈 2 的很少", ha="center", fontsize=9, color="#555555")
    ax2.text(1.65, 2.52, "k 很小（松耦合）：$M$ 很小", ha="center", fontsize=10, color=SECONDARY)
    ax2.text(0.45, 0.22, "线圈 1", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(2.85, 0.22, "线圈 2", ha="center", fontsize=9, color=SECONDARY)
    ax2.set_xlim(0, 3.4)
    ax2.set_ylim(0.1, 2.75)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("离得远：大部分磁通漏掉", fontsize=10)
    return save(fig, "1.15", "mutual-coupling", output_dir)


def _eddy_laminated(output_dir: Path | None) -> Path:
    """涡流抑制：整块铁芯里涡流回路大，叠片铁芯把涡流限制在薄片内。"""
    from matplotlib.patches import Ellipse, Rectangle

    def loop(ax, cx, cy, w, h, color):
        ax.add_patch(Ellipse((cx, cy), w, h, fill=False, edgecolor=color, lw=1.5))
        ax.annotate("", xy=(cx + w * 0.22, cy + h / 2), xytext=(cx - w * 0.22, cy + h / 2),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.3))
        ax.annotate("", xy=(cx - w * 0.22, cy - h / 2), xytext=(cx + w * 0.22, cy - h / 2),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.3))

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    ax1.add_patch(Rectangle((0.5, 0.6), 2.4, 2.0, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    loop(ax1, 1.7, 1.6, 1.8, 1.35, SECONDARY)
    loop(ax1, 1.7, 1.6, 0.85, 0.65, SECONDARY)
    ax1.text(1.7, 0.2, "整块铁芯：回路大，涡流损耗大", ha="center", fontsize=9, color=SECONDARY)
    ax1.set_xlim(0.2, 3.2)
    ax1.set_ylim(0.0, 2.85)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("整块铁芯：大涡流回路", fontsize=10)

    for i in range(4):
        x0 = 0.5 + i * 0.63
        ax2.add_patch(Rectangle((x0, 0.6), 0.5, 2.0, facecolor="#D9D9D9", edgecolor="#555555", lw=0.8))
        loop(ax2, x0 + 0.25, 1.6, 0.3, 1.1, ACCENT)
    ax2.annotate("片间绝缘", xy=(1.19, 2.15), xytext=(1.6, 2.65), fontsize=9, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(1.7, 0.2, "叠片铁芯：涡流被限制在薄片内，损耗小", ha="center", fontsize=9, color=ACCENT)
    ax2.set_xlim(0.2, 3.2)
    ax2.set_ylim(0.0, 2.85)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("叠片铁芯：小涡流回路", fontsize=10)
    return save(fig, "1.15", "eddy-laminated", output_dir)


def _skin_cross_section(output_dir: Path | None) -> Path:
    """趋肤效应：低频电流均匀分布，高频电流集中在表面 delta 薄层。"""
    from matplotlib.patches import Circle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)
    ax1.add_patch(Circle((0, 0), 1.0, facecolor="#DCEBF7", edgecolor="#333333", lw=1.2))
    for x in np.linspace(-0.7, 0.7, 5):
        for y in np.linspace(-0.7, 0.7, 5):
            if x * x + y * y <= 0.78:
                ax1.annotate("", xy=(x, y - 0.1), xytext=(x, y + 0.1),
                             arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax1.text(0, -1.35, "低频：电流在整个截面均匀分布", ha="center", fontsize=9)
    ax1.set_xlim(-1.35, 1.35)
    ax1.set_ylim(-1.55, 1.25)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("低频（均匀）", fontsize=10)

    ax2.add_patch(Circle((0, 0), 1.0, facecolor="#8FBFE0", edgecolor="#333333", lw=1.2))
    ax2.add_patch(Circle((0, 0), 0.8, facecolor="white", edgecolor="#777777", lw=0.9))
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        r = 0.9
        ax2.annotate("", xy=(r * np.cos(ang) - 0.04 * np.sin(ang), r * np.sin(ang) + 0.04 * np.cos(ang)),
                     xytext=(r * np.cos(ang) + 0.04 * np.sin(ang), r * np.sin(ang) - 0.04 * np.cos(ang)),
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax2.annotate("", xy=(0.8, 1.22), xytext=(1.0, 1.22),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax2.text(0.9, 1.32, "趋肤深度 $\\delta$", ha="center", fontsize=9, color=SECONDARY)
    ax2.text(0, 0, "几乎\n无电流", ha="center", va="center", fontsize=9, color="#777777")
    ax2.text(0, -1.35, "高频：电流挤在表面薄层", ha="center", fontsize=9)
    ax2.set_xlim(-1.35, 1.35)
    ax2.set_ylim(-1.55, 1.55)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("高频（集中表面）", fontsize=10)
    return save(fig, "1.15", "skin-cross-section", output_dir)


def _skin_decay(output_dir: Path | None) -> Path:
    """趋肤深度定义：电流密度从表面向内按指数衰减，降到 37% 的深度就是 delta。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.4)
    x = np.linspace(0, 4, 400)
    y = np.exp(-x)
    ax.plot(x, y, color=PRIMARY, lw=2.0, label="$J/J_s=e^{-x/\\delta}$")
    for k, val in ((1, 0.368), (2, 0.135), (3, 0.050)):
        ax.plot([k], [val], "o", color=SECONDARY, ms=5)
        ax.annotate("%d$\\delta$：%d%%" % (k, round(val * 100)), xy=(k, val), xytext=(8, 8),
                    textcoords="offset points", fontsize=9, color=SECONDARY)
    ax.axhline(0.368, color=GREY, ls="--", lw=1.0)
    ax.text(3.95, 0.40, "37%", ha="right", fontsize=9, color="#555555")
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("距表面的深度 $x$（以 $\\delta$ 为单位）")
    ax.set_ylabel("电流密度相对值 $J/J_s$")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("越往导体内部，电流密度衰减越快", fontsize=10)
    return save(fig, "1.15", "skin-decay", output_dir)


def _skin_depth_curve(output_dir: Path | None) -> Path:
    """铜的趋肤深度随频率变化：delta = sqrt(1/(pi f mu sigma))，与正文表格一致。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    sigma, mu = 5.8e7, 4 * np.pi * 1e-7
    f = np.logspace(1, 9, 500)
    delta_mm = np.sqrt(1 / (np.pi * f * mu * sigma)) * 1e3
    ax.loglog(f, delta_mm, color=PRIMARY, lw=2.0, label="$\\delta=\\sqrt{1/(\\pi f\\mu\\sigma)}$")
    for ff, lab, off in ((50, "50 Hz：9.3 mm", (8, 10)), (1e3, "1 kHz：2.1 mm", (8, 10)),
                         (1e6, "1 MHz：66 $\\mu$m", (10, 14)), (1e9, "1 GHz：2.1 $\\mu$m", (-8, -16))):
        d = np.sqrt(1 / (np.pi * ff * mu * sigma)) * 1e3
        ax.plot([ff], [d], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(ff, d), xytext=off, textcoords="offset points", fontsize=9, color=SECONDARY,
                    ha="left" if off[0] > 0 else "right",
                    va="bottom" if off[1] > 0 else "top")
    ax.set_xlim(10, 1e9)
    ax.set_ylim(5e-4, 30)
    from matplotlib.ticker import NullFormatter
    ax.set_xticks([10, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9],
                  ["10", "100", "1k", "10k", "100k", "1M", "10M", "100M", "1G"])
    ax.set_yticks([1e-3, 1e-2, 1e-1, 1, 10], ["0.001", "0.01", "0.1", "1", "10"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("趋肤深度 $\\delta$ (mm)")
    ax.grid(True, which="both", ls="--")
    ax.legend(frameon=False, loc="lower left")
    ax.set_title("频率越高，电流挤进的表面层越薄（铜）", fontsize=10)
    return save(fig, "1.15", "skin-depth-curve", output_dir)


def _inductor_energy_compare(output_dir: Path | None) -> Path:
    """电感储能与电容储能对照：都与“激励量”的平方成正比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    i = np.linspace(0, 0.4, 300)
    wl = 0.5 * 0.01 * i ** 2 * 1e3
    ax1.plot(i, wl, color=PRIMARY, lw=2.0)
    for ii, lab in ((0.2, "0.2 A：0.2 mJ"), (0.4, "0.4 A：0.8 mJ（4 倍）")):
        w = 0.5 * 0.01 * ii ** 2 * 1e3
        ax1.plot([ii], [w], "o", color=SECONDARY, ms=6)
        ax1.annotate(lab, xy=(ii, w), xytext=(-8 if ii > 0.3 else 8, -16), textcoords="offset points",
                     fontsize=9, color=SECONDARY, ha="right" if ii > 0.3 else "left")
    ax1.set_xlim(0, 0.44)
    ax1.set_ylim(0, 0.9)
    ax1.set_xlabel("电流 $I$ (A)")
    ax1.set_ylabel("磁场能 $W$ (mJ)")
    ax1.grid(True, ls="--")
    ax1.set_title("电感：$W=\\frac{1}{2}LI^2$（L=10 mH）", fontsize=10)

    u = np.linspace(0, 20, 300)
    wc = 0.5 * 100e-6 * u ** 2 * 1e3
    ax2.plot(u, wc, color=SECONDARY, lw=2.0)
    for uu, lab in ((10, "10 V：5 mJ"), (20, "20 V：20 mJ（4 倍）")):
        w = 0.5 * 100e-6 * uu ** 2 * 1e3
        ax2.plot([uu], [w], "o", color=PRIMARY, ms=6)
        ax2.annotate(lab, xy=(uu, w), xytext=(-8 if uu > 15 else 8, -16), textcoords="offset points",
                     fontsize=9, color=PRIMARY, ha="right" if uu > 15 else "left")
    ax2.set_xlim(0, 22)
    ax2.set_ylim(0, 22.5)
    ax2.set_xlabel("电压 $U$ (V)")
    ax2.set_ylabel("电场能 $W$ (mJ)")
    ax2.grid(True, ls="--")
    ax2.set_title("电容：$W=\\frac{1}{2}CU^2$（C=100 $\\mu$F）", fontsize=10)
    return save(fig, "1.15", "inductor-energy-compare", output_dir)


def _freewheel_example(output_dir: Path | None) -> Path:
    """走一遍：10 mH、0.2 A 断电，1 ms 顶出 2 V，1 us 顶出约 2 kV。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=10.0, height=3.4, width_ratios=[1.7, 1.0])

    def ckt(d):
        d += elm.SourceV().up().length(2.0).label("$V_s$")
        d += elm.Switch().right().length(1.2).label("S")
        d += elm.Dot()
        d += elm.Inductor().down().length(2.0)
        d += elm.Dot()
        d += elm.Line().left().length(1.2)
        d += elm.Line().up().length(2.0)
        d += elm.Line().at((1.2, 0.0)).right().length(2.6)
        d += elm.Diode().up().length(2.0)
        d += elm.Line().left().length(2.6)
        d += elm.Label().at((2.0, 1.35)).label("$i_L$=0.2 A", fontsize=9)
        d += elm.Label().at((2.0, 0.8)).label("$L$=10 mH", fontsize=9)
        d += elm.Label().at((3.15, 1.2)).label("D 续流", fontsize=9)

    circuit(ax1, ckt)
    ax1.set_aspect("equal")
    ax1.set_title("电感并联续流二极管", fontsize=10)

    labels = ["1 ms 断电", "1 $\\mu$s 断电"]
    vals = [2.0, 2000.0]
    bars = ax2.bar([0, 1], vals, width=0.5, color=[PRIMARY, SECONDARY], alpha=0.85)
    ax2.set_yscale("log")
    ax2.set_ylim(0.5, 2e4)
    ax2.set_xticks([0, 1], labels)
    ax2.set_ylabel("感应电压大小 (V，对数刻度)")
    for rect, v, lab in zip(bars, vals, ["2 V", "约 2 kV"]):
        ax2.text(rect.get_x() + rect.get_width() / 2, v * 1.35, lab, ha="center", fontsize=10,
                 color="#333333")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("$e_L=-L\\,\\Delta i/\\Delta t$：断得越快，电压越高", fontsize=10)
    return save(fig, "1.15", "freewheel-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _self_mutual_energy(output_dir),
        _self_emf_waveform(output_dir),
        _self_app_curve(output_dir),
        _solenoid_geometry(output_dir),
        _inductance_factors(output_dir),
        _inductor_ac_dc(output_dir),
        _mutual_emf_waveform(output_dir),
        _mutual_coupling(output_dir),
        _eddy_laminated(output_dir),
        _skin_cross_section(output_dir),
        _skin_decay(output_dir),
        _skin_depth_curve(output_dir),
        _inductor_energy_compare(output_dir),
        _freewheel_example(output_dir),
    ]
