"""1.20 磁场与磁路：磁滞回线与含气隙磁路。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.20"]


def _hysteresis(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.2, 4.6))

    hm = 400.0
    hc = 100.0
    bs = 1.45
    h0 = 120.0
    h = np.linspace(-hm, hm, 800)
    b_up = bs * np.tanh((h - hc) / h0)
    b_down = bs * np.tanh((h + hc) / h0)

    ax.fill_between(h, b_up, b_down, color=SECONDARY, alpha=0.12)
    ax.plot(h, b_up, color=PRIMARY, lw=2.0, label="H 增大（上行支）")
    ax.plot(h, b_down, color=ACCENT, lw=2.0, label="H 减小（下行支）")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)

    br = bs * np.tanh(hc / h0)
    ax.plot([0], [br], "o", color=ACCENT, ms=6)
    ax.annotate("剩磁 $B_r$", xy=(0, br), xytext=(-170, 1.35),
                fontsize=10, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax.plot([-hc], [0], "o", color=SECONDARY, ms=6)
    ax.annotate("矫顽力 $H_c$", xy=(-hc, 0), xytext=(40, -1.05),
                fontsize=10, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.plot([hm], [b_up[-1]], "o", color=PRIMARY, ms=6)
    ax.annotate("饱和 $B_s$", xy=(hm, b_up[-1]), xytext=(230, 1.3),
                fontsize=10, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.text(-380, 0.55, "回线面积 ∝\n每周期单位体积损耗", fontsize=9, color=SECONDARY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
    ax.set_xlim(-hm * 1.1, hm * 1.1)
    ax.set_ylim(-1.8, 1.8)
    ax.set_xlabel("磁场强度 $H$ (A/m)")
    ax.set_ylabel("磁感应强度 $B$ (T)")
    ax.set_title("磁滞回线：窄而高宜做铁芯，宽而胖宜做永磁")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    return save_svg(fig, "1.20", "hysteresis-loop", output_dir)


def _magnetic_circuit(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(7.8, 5.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_aspect("equal")

    core_color = OKABE_ITO["grey"]
    ax.add_patch(Rectangle((2, 1.0), 6.0, 4.5, facecolor=core_color, edgecolor="none"))
    ax.add_patch(Rectangle((3, 2.0), 4.0, 2.5, facecolor="white", edgecolor="none"))
    ax.add_patch(Rectangle((7.2, 2.5), 1.1, 1.0, facecolor="white", edgecolor="none"))

    # 线圈
    for y in np.linspace(2.0, 4.5, 6):
        ax.add_patch(Ellipse((2.35, y), 0.85, 0.32, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(0.55, 3.25, "线圈 $N$ 匝\n电流 $I$", ha="center", fontsize=10, color=SECONDARY)

    # 磁通方向
    for x in (3.4, 4.6, 5.8):
        ax.annotate("", xy=(x + 0.7, 5.0), xytext=(x, 5.0),
                    arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(4.6, 5.5, "磁通 $\\Phi$", ha="center", color=PRIMARY, fontsize=10)

    # 气隙
    ax.annotate("", xy=(9.4, 3.45), xytext=(9.4, 2.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.6))
    ax.text(9.6, 3.0, "气隙 $\\delta$", color=SECONDARY, fontsize=10)
    ax.text(9.1, 4.35, "气隙磁阻\n远大于铁芯", color=SECONDARY, fontsize=9)

    # 平均磁路长度
    ax.plot([2.5, 7.5, 7.5, 2.5, 2.5], [1.5, 1.5, 5.0, 5.0, 1.5],
            color=OKABE_ITO["orange"], lw=1.2, ls="--")
    ax.text(5.6, 1.25, "平均磁路长度 $l$", ha="center", color=OKABE_ITO["orange"], fontsize=9,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))

    ax.text(5.5, 0.15,
            "$\\Phi=\\dfrac{NI}{l/(\\mu S)+\\delta/(\\mu_0 S)}$：气隙虽短，磁阻却常占主导",
            ha="center", fontsize=10)
    ax.set_title("含气隙磁路：铁芯导磁，气隙限流", fontsize=12, pad=6)
    fig.tight_layout()
    return save_svg(fig, "1.20", "magnetic-circuit", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.20）：公式配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save


def _b_field_scale(output_dir: Path | None) -> Path:
    """§1.1 磁感应强度数量级：数值取自正文（地磁到实验室强磁场）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.0)
    rows = [
        ("地磁场", 5e-5, 5e-5, SKY, "约 $5\\times10^{-5}$ T"),
        ("永磁体表面", 0.1, 1.0, ORANGE, "0.1 ~ 1 T"),
        ("医用 MRI", 1.5, 3.0, PRIMARY, "1.5 ~ 3 T"),
        ("实验室强磁场", 45.0, 45.0, SECONDARY, "可达 45 T 以上"),
    ]
    for i, (name, lo, hi, color, lab) in enumerate(rows):
        y = len(rows) - 1 - i
        if lo == hi:
            ax.plot([lo], [y], "o", color=color, ms=8)
        else:
            ax.hlines(y, lo, hi, color=color, lw=7, alpha=0.85)
        ax.text(hi * 1.6, y, lab, va="center", fontsize=9, color="#333333")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.set_xscale("log")
    ax.set_xlim(1e-5, 5e3)
    ax.set_xticks([1e-5, 1e-3, 1e-1, 10, 1e3])
    ax.set_xticklabels(["1e-5", "1e-3", "1e-1", "10", "1e3"])
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel("磁感应强度 $B$ (T，对数刻度)")
    ax.grid(True, which="both", axis="x", ls="--")
    ax.set_title("磁感应强度 $B$ 的数量级：从地磁场到强磁场", fontsize=10)
    return save(fig, "1.20", "b-field-scale", output_dir)


def _flux_tilted(output_dir: Path | None) -> Path:
    """§1.2 磁通量：平面斜放时有效截面积按 cos theta 缩小。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    theta = np.deg2rad(35.0)
    for y in np.linspace(0.45, 3.55, 7):
        ax.annotate("", xy=(5.6, y), xytext=(0.4, y),
                    arrowprops=dict(arrowstyle="-|>", color=SKY, lw=1.3))
    ax.text(5.75, 2.0, "$\\mathbf{B}$", color=SKY, fontsize=13, va="center")

    cx, cy, half = 3.0, 2.0, 1.25
    nx, ny = np.cos(theta), np.sin(theta)
    tx, ty = -ny, nx
    p1 = (cx - half * tx, cy - half * ty)
    p2 = (cx + half * tx, cy + half * ty)
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=PRIMARY, lw=3.2, solid_capstyle="round")
    ax.text(p1[0] - 0.28, p1[1] - 0.15, "$S$", color=PRIMARY, fontsize=12)
    ax.annotate("", xy=(cx + 1.1 * nx, cy + 1.1 * ny), xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax.text(cx + 1.0 * nx - 0.1, cy + 1.05 * ny + 0.08, "法线 $\\mathbf{n}$", color=SECONDARY, fontsize=9)
    ax.add_patch(Arc((cx, cy), 1.5, 1.5, theta1=0, theta2=np.degrees(theta),
                     color=OKABE_ITO["black"], lw=1.0))
    ax.text(cx + 0.82, cy + 0.2, "$\\theta$", fontsize=11)
    # 有效高度 = 平面在垂直于 B 方向上的投影
    ax.plot([p1[0], 4.75], [p1[1], p1[1]], color=GREY, ls=":", lw=1.0)
    ax.plot([p2[0], 4.75], [p2[1], p2[1]], color=GREY, ls=":", lw=1.0)
    ax.annotate("", xy=(4.65, p2[1]), xytext=(4.65, p1[1]),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.4))
    ax.text(4.78, 2.0, "有效高度\n$\\propto S\\cos\\theta$", va="center", fontsize=9, color=GREEN)
    ax.text(2.6, 0.08, "穿过平面的磁通 $\\Phi = B S \\cos\\theta$", ha="center", fontsize=11, color=PRIMARY)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(-0.1, 3.9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("磁通量：平面斜放，接住的磁感线变少", fontsize=10)
    return save(fig, "1.20", "flux-tilted-surface", output_dir)


def _relative_permeability(output_dir: Path | None) -> Path:
    """§1.3 相对磁导率：抗磁/顺磁约等于 1，铁磁可达 10^5（对数刻度）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.0)
    ax.axvline(1.0, color=GREY, ls="--", lw=1.2)
    ax.text(1.0, 2.62, "真空 $\\mu_r=1$", ha="center", fontsize=9, color=GREY)
    ax.plot([1.0], [2.0], "o", color=SKY, ms=8)
    ax.text(1.6, 2.0, "略小于 1（约差 $10^{-5}$ 量级）：铜、水", va="center", fontsize=8.5, color="#333333")
    ax.plot([1.0], [1.0], "o", color=ORANGE, ms=8)
    ax.text(1.6, 1.0, "略大于 1（约差 $10^{-5}$ 量级）：铝、空气", va="center", fontsize=8.5, color="#333333")
    ax.hlines(0.0, 100, 1e5, color=PRIMARY, lw=8, alpha=0.85)
    ax.text(1.5e5, 0.0, "可达 $10^5$：铁、钴、镍", va="center", fontsize=8.5, color=PRIMARY)
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["铁磁性材料", "顺磁性材料", "抗磁性材料"])
    ax.set_xscale("log")
    ax.set_xlim(0.3, 1e7)
    ax.set_ylim(-0.6, 3.0)
    ax.set_xlabel("相对磁导率 $\\mu_r$（对数刻度）")
    ax.grid(True, which="both", axis="x", ls="--")
    ax.set_title("相对磁导率 $\\mu_r$：铁磁材料比真空大上万倍", fontsize=10)
    return save(fig, "1.20", "relative-permeability", output_dir)


def _bh_mu_lines(output_dir: Path | None) -> Path:
    """§2.1 定义：B=mu H，同一条 H 下直线斜率就是磁导率。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    mu0 = 4 * np.pi * 1e-7
    H = np.linspace(0, 400, 200)
    ax.plot(H, mu0 * H, color=SKY, lw=2.0, label="空气：$\\mu_r=1$，斜率 $\\mu_0$")
    ax.plot(H, 2000 * mu0 * H, color=PRIMARY, lw=2.0, label="铁芯：$\\mu_r=2000$，斜率 $2000\\mu_0$")
    ax.plot([400], [2000 * mu0 * 400], "o", color=PRIMARY, ms=6)
    ax.annotate("$B\\approx1.0$ T", xy=(400, 2000 * mu0 * 400), xytext=(220, 0.78),
                fontsize=9, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([400], [mu0 * 400], "o", color=SKY, ms=6)
    ax.annotate("$B\\approx0.0005$ T，几乎贴着横轴", xy=(400, mu0 * 400), xytext=(45, 0.2),
                fontsize=9, color=SKY, arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0))
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("磁场强度 $H$ (A/m)")
    ax.set_ylabel("磁感应强度 $B$ (T)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title("$B=\\mu H$：同一横坐标下，直线的斜率就是磁导率", fontsize=10)
    return save(fig, "1.20", "bh-mu-lines", output_dir)


def _b_vs_h_coil(output_dir: Path | None) -> Path:
    """§2.2 B 与 H 的区别：取 N=500、I=0.1 A、l=0.4 m，H=125 A/m。"""
    fig, axes = panel_grid(2, width=4.0, height=3.3)
    mu0 = 4 * np.pi * 1e-7
    H = 500 * 0.1 / 0.4
    B_air = mu0 * H
    B_fe = 2000 * mu0 * H
    panels = [
        (axes[0], False, B_air, SKY, "线圈在空气中", "$B=\\mu_0 H\\approx0.16$ mT"),
        (axes[1], True, B_fe, PRIMARY, "同一线圈加铁芯", "$B=\\mu_r\\mu_0 H\\approx0.31$ T（$\\times2000$）"),
    ]
    for ax, has_core, B, color, title, blab in panels:
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 4)
        ax.axis("off")
        ax.set_aspect("equal")
        if has_core:
            ax.add_patch(Rectangle((0.9, 1.45), 3.2, 1.1, facecolor="#E6E6E6", edgecolor="none"))
        for x in np.linspace(1.1, 3.9, 6):
            ax.add_patch(Ellipse((x, 2.0), 0.3, 1.7, fill=False, edgecolor=SECONDARY, lw=1.8))
        for y in (np.linspace(1.62, 2.38, 4) if has_core else np.array([2.0])):
            ax.annotate("", xy=(3.75, y), xytext=(1.25, y),
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6 if has_core else 1.0))
        ax.set_title(title, fontsize=10)
        ax.text(2.5, 3.25, "$H=NI/l=125$ A/m（由安匝决定，不变）", ha="center", fontsize=8.5, color="#333333")
        ax.text(2.5, 0.75, "N=500 匝，I=0.1 A", ha="center", fontsize=9, color=SECONDARY)
        ax.text(2.5, 0.25, blab, ha="center", fontsize=9, color=color)
    return save(fig, "1.20", "b-vs-h-coil", output_dir)


def _ampere_loop_h(output_dir: Path | None) -> Path:
    """§2.3 安培环路定律：环路套住的传导电流决定 H 的环量。"""
    fig, (ax,) = panel_grid(1, width=5.8, height=4.2)
    ax.add_patch(Circle((0, 0), 1.6, fill=False, color=PRIMARY, lw=1.8, ls="--"))
    for k in range(7):
        r = 0.0 if k == 0 else 0.28
        ang = 2 * np.pi * k / 6
        ax.plot([r * np.cos(ang)], [r * np.sin(ang)], "o", color=SECONDARY, ms=5)
    ax.text(0.0, -0.55, "套住的电流 $NI$", ha="center", fontsize=8.5, color=SECONDARY)
    for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        a1 = ang + 0.24
        ax.annotate("", xy=(1.6 * np.cos(a1), 1.6 * np.sin(a1)),
                    xytext=(1.6 * np.cos(ang), 1.6 * np.sin(ang)),
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.5))
    ax.text(1.8, 1.35, "环路 $L$", color=PRIMARY, fontsize=9)
    ax.text(1.75, -1.75, "$H$ 沿环路切向", color=GREEN, fontsize=9)
    ax.text(0, -2.25, "$\\oint_L \\mathbf{H}\\cdot d\\mathbf{l} = \\sum I = NI$", ha="center", fontsize=12)
    ax.text(0, -2.68, "例：$N=500$，$I=1$ A $\\to$ 套住 500 A，与环路形状无关",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(-2.5, 2.9)
    ax.set_ylim(-2.95, 2.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("安培环路定律：环上的 $H$ 累加一圈 = 套住的总电流", fontsize=10)
    return save(fig, "1.20", "ampere-loop-h", output_dir)


def _mmf_coil(output_dir: Path | None) -> Path:
    """§3.2 磁动势：F=NI，匝数或电流翻倍则 F 翻倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.2)
    ax1.set_xlim(0, 5.2)
    ax1.set_ylim(0, 4)
    ax1.axis("off")
    ax1.set_aspect("equal")
    ax1.add_patch(Rectangle((0.7, 1.5), 3.6, 0.9, facecolor="#EEF4FB", edgecolor=PRIMARY, lw=1.4))
    for x in np.linspace(1.0, 4.0, 6):
        ax1.add_patch(Ellipse((x, 1.95), 0.35, 1.45, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax1.annotate("", xy=(4.6, 2.45), xytext=(4.6, 1.45),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax1.text(4.72, 1.95, "$N$", color=GREEN, va="center", fontsize=10)
    ax1.text(2.5, 0.85, "电流 $I$ 流过 $N$ 匝线圈", ha="center", fontsize=9)
    ax1.text(2.5, 3.35, "$\\mathcal{F}=NI$", ha="center", fontsize=13, color=PRIMARY)
    ax1.set_title("磁动势 = 匝数 $\\times$ 电流", fontsize=10)

    cases = [("基准\nN=500, I=1 A", 500), ("匝数翻倍\nN=1000, I=1 A", 1000), ("电流翻倍\nN=500, I=2 A", 1000)]
    xs = np.arange(3)
    vals = [c[1] for c in cases]
    ax2.bar(xs, vals, color=[PRIMARY, SECONDARY, GREEN], width=0.55, alpha=0.85)
    for x, v in zip(xs, vals):
        ax2.text(x, v + 30, str(v), ha="center", fontsize=9)
    ax2.set_xticks(xs)
    ax2.set_xticklabels([c[0] for c in cases], fontsize=8)
    ax2.set_ylabel("磁动势 (A 匝)")
    ax2.set_ylim(0, 1200)
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("任一因子翻倍，$\\mathcal{F}$ 就翻倍", fontsize=10)
    return save(fig, "1.20", "mmf-coil", output_dir)


def _reluctance_factors(output_dir: Path | None) -> Path:
    """§3.3 磁阻：取算例参数 l=0.4 m、S=4 cm^2、mu_r=2000，基准 4.0e5 H^-1。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=3.2)
    mu0 = 4 * np.pi * 1e-7
    base = 0.4 / (2000 * mu0 * 4e-4)
    cases = [
        ("基准：铁芯\n$l=0.4$ m，$S=4\\ \\mathrm{cm^2}$，$\\mu_r=2000$", base, "$4.0\\times10^5$", PRIMARY),
        ("长度加倍\n$l=0.8$ m", 2 * base, "$8.0\\times10^5$", SECONDARY),
        ("截面减半\n$S=2\\ \\mathrm{cm^2}$", 2 * base, "$8.0\\times10^5$", SECONDARY),
        ("换成空气\n$\\mu_r=1$，尺寸不变", 2000 * base, "$8.0\\times10^8$", SKY),
    ]
    ys = list(range(len(cases)))[::-1]
    for y, (name, val, lab, color) in zip(ys, cases):
        ax.barh(y, val, color=color, alpha=0.85, height=0.55)
        ax.text(val * 1.5, y, lab + " $\\mathrm{H^{-1}}$", va="center", fontsize=9, color="#333333")
    ax.set_yticks(ys)
    ax.set_yticklabels([c[0] for c in cases], fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlim(1e5, 5e10)
    ax.set_ylim(-0.6, len(cases) - 0.4)
    ax.set_xlabel("磁阻 $\\mathcal{R}$ ($\\mathrm{H^{-1}}$，对数刻度)")
    ax.grid(True, which="both", axis="x", ls="--")
    ax.set_title("磁阻 $\\mathcal{R}=l/(\\mu S)$：路长、截面、磁导率三把旋钮", fontsize=10)
    return save(fig, "1.20", "reluctance-factors", output_dir)


def _airgap_example(output_dir: Path | None) -> Path:
    """算一遍：R_Fe=4.0e5、R_delta=2.0e6 H^-1，磁压降 83 A 对 417 A。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, width_ratios=[1.05, 1.0])
    ax1.set_xlim(0, 8.2)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.set_aspect("equal")
    core = OKABE_ITO["grey"]
    ax1.add_patch(Rectangle((1.2, 0.9), 5.0, 3.8, facecolor=core, edgecolor="none"))
    ax1.add_patch(Rectangle((1.9, 1.6), 3.6, 2.4, facecolor="white", edgecolor="none"))
    ax1.add_patch(Rectangle((5.4, 2.5), 0.9, 0.6, facecolor="white", edgecolor="none"))
    for y in np.linspace(1.85, 3.75, 5):
        ax1.add_patch(Ellipse((1.55, y), 0.55, 0.28, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax1.text(0.45, 2.8, "N=500\nI=1 A", ha="center", fontsize=9, color=SECONDARY)
    for x in (2.6, 3.4, 4.2):
        ax1.annotate("", xy=(x + 0.55, 4.35), xytext=(x, 4.35),
                     arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5))
    ax1.text(3.7, 4.85, "$\\Phi\\approx0.21$ mWb", ha="center", fontsize=9, color=PRIMARY)
    ax1.annotate("气隙 $\\delta=1$ mm", xy=(6.3, 2.8), xytext=(6.45, 4.0), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(4.1, 0.35, "铁芯 $l=0.4$ m，$S=4\\ \\mathrm{cm^2}$，$\\mu_r=2000$", ha="center", fontsize=8.5)
    ax1.set_title("含 1 mm 气隙的铁芯磁路", fontsize=10)

    rows = [
        ("磁阻", 4.0e5, 2.0e6, "$\\mathcal{R}_{\\mathrm{Fe}}\\approx4.0\\times10^5$", "$\\mathcal{R}_{\\delta}\\approx2.0\\times10^6$"),
        ("磁压降", 83.0, 417.0, "$F_{\\mathrm{Fe}}\\approx83$ A", "$F_{\\delta}\\approx417$ A"),
    ]
    for i, (name, a, b, la, lb) in enumerate(rows):
        y = 1 - i
        tot = a + b
        ax2.barh(y, a / tot, color=PRIMARY, height=0.45, alpha=0.85)
        ax2.barh(y, b / tot, left=a / tot, color=SECONDARY, height=0.45, alpha=0.85)
        ax2.text(a / tot / 2, y, "%.0f%%" % (100 * a / tot), ha="center", va="center", color="white", fontsize=9)
        ax2.text(a / tot + b / tot / 2, y, "%.0f%%" % (100 * b / tot), ha="center", va="center", color="white", fontsize=9)
        ax2.text(1.03, y + 0.16, la + "（铁芯）", fontsize=8, color=PRIMARY)
        ax2.text(1.03, y - 0.20, lb + "（气隙）", fontsize=8, color=SECONDARY)
    ax2.set_yticks([1, 0])
    ax2.set_yticklabels(["磁阻", "磁压降"])
    ax2.set_xlim(0, 1.95)
    ax2.set_ylim(-0.65, 1.55)
    ax2.set_xticks([])
    ax2.set_title("气隙吃掉约 83% 的磁动势", fontsize=10)
    ax2.text(0.98, -0.45, "$\\Phi=NI/(\\mathcal{R}_{\\mathrm{Fe}}+\\mathcal{R}_{\\delta})\\approx0.21$ mWb，$B\\approx0.52$ T",
             ha="center", fontsize=8, color="#333333")
    return save(fig, "1.20", "airgap-example", output_dir)


def _circuit_analogy(output_dir: Path | None) -> Path:
    """§4.1 类比关系：含气隙磁路对应串联电阻电路。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.5)

    def box(ax, cx, cy, w, h, label, color):
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor="white", edgecolor=color, lw=1.6))
        ax.text(cx, cy, label, ha="center", va="center", fontsize=8.5, color=color)

    for ax in (ax1, ax2):
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 4.3)
        ax.axis("off")
        ax.set_aspect("equal")
        ax.plot([1, 5, 5, 1, 1], [1.0, 1.0, 3.4, 3.4, 1.0], color="#333333", lw=1.4)

    # 左：电路
    ax1.plot([1, 1], [2.6, 3.4], color="#333333", lw=1.4)
    ax1.plot([1, 1], [1.0, 1.85], color="#333333", lw=1.4)
    ax1.plot([1, 1], [1.85, 2.15], color="#333333", lw=1.4)
    ax1.plot([0.72, 1.28], [2.45, 2.45], color=PRIMARY, lw=1.8)
    ax1.plot([0.86, 1.14], [2.15, 2.15], color=PRIMARY, lw=3.2)
    ax1.plot([1, 1], [2.15, 2.45], color=PRIMARY, lw=1.2)
    ax1.text(0.55, 2.3, "$\\mathcal{E}$", fontsize=12, color=PRIMARY, ha="right")
    box(ax1, 3.0, 3.4, 1.35, 0.55, "$R_{\\mathrm{Fe}}$", PRIMARY)
    box(ax1, 5.0, 2.2, 0.62, 1.2, "$R_{\\delta}$", SECONDARY)
    ax1.annotate("", xy=(3.0, 1.0), xytext=(2.1, 1.0),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.5))
    ax1.text(2.55, 0.68, "$I$", ha="center", fontsize=10, color=GREEN)
    ax1.text(3.0, 0.18, "推动：电动势   流量：电流   阻力：电阻", ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("电路：电动势推动电流", fontsize=10)

    # 右：磁路
    for y in (2.0, 2.35, 2.7):
        ax2.add_patch(Ellipse((1.0, y), 0.55, 0.26, fill=False, edgecolor=SECONDARY, lw=1.8))
    ax2.text(0.55, 2.3, "$\\mathcal{F}=NI$", fontsize=10, color=SECONDARY, ha="right")
    box(ax2, 3.0, 3.4, 1.5, 0.55, "$\\mathcal{R}_{\\mathrm{Fe}}$", PRIMARY)
    box(ax2, 5.0, 2.2, 0.68, 1.25, "$\\mathcal{R}_{\\delta}$", SECONDARY)
    ax2.annotate("", xy=(3.0, 1.0), xytext=(2.1, 1.0),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.5))
    ax2.text(2.55, 0.68, "$\\Phi$", ha="center", fontsize=10, color=GREEN)
    ax2.text(3.0, 0.18, "推动：磁动势   流量：磁通   阻力：磁阻", ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("磁路：磁动势推动磁通", fontsize=10)
    fig.suptitle("含气隙磁路 = 串联电阻电路：$\\mathcal{F}=\\Phi\\mathcal{R}$ 与 $U=IR$ 同形", fontsize=10.5)
    return save(fig, "1.20", "magnetic-circuit-analogy", output_dir)


def _permanent_magnet_curves(output_dir: Path | None) -> Path:
    """§5.2 四种永磁材料退磁曲线，Br、Hc 取正文典型值。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.8)
    mats = [
        ("铁氧体", 0.4, 200, SKY, 0.40),
        ("铝镍钴", 0.9, 100, ORANGE, 0.86),
        ("钐钴", 1.0, 700, GREEN, 1.04),
        ("钕铁硼", 1.3, 900, PRIMARY, 1.30),
    ]
    for name, br, hc, color, ytxt in mats:
        ax.plot([-hc, 0], [0, br], color=color, lw=2.0)
        ax.plot([0], [br], "o", color=color, ms=4.5)
        ax.text(25, ytxt, "%s：$B_r\\approx%.1f$ T，$H_c\\approx%d$ kA/m" % (name, br, hc),
                va="center", fontsize=8.5, color=color)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.text(-520, -0.17, "横轴截距 = $-H_c$（使 $B=0$ 的反向磁场），纵轴截距 = $B_r$（剩磁）",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(-1080, 700)
    ax.set_ylim(-0.24, 1.55)
    ax.set_xlabel("磁场强度 $H$ (kA/m，反向退磁方向)")
    ax.set_ylabel("磁感应强度 $B$ (T)")
    ax.grid(True, ls="--")
    ax.set_title("四种永磁材料的退磁曲线：钕铁硼又高又宽", fontsize=10)
    return save(fig, "1.20", "permanent-magnet-curves", output_dir)


def _bh_magnetization(output_dir: Path | None) -> Path:
    """§6.1 磁化曲线：起始区、陡峭区、饱和区，取 Bs=1.5 T。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    H = np.linspace(0, 500, 600)
    bs, hk = 1.5, 200.0
    B = bs * H**3 / (H**3 + hk**3)
    ax.axvspan(0, 120, color="#EAF2F8", alpha=0.9, lw=0)
    ax.axvspan(120, 260, color="#FDF0E0", alpha=0.9, lw=0)
    ax.axvspan(260, 500, color="#E8F5EE", alpha=0.9, lw=0)
    ax.plot(H, B, color=PRIMARY, lw=2.2)
    ax.axhline(bs, color=SECONDARY, ls="--", lw=1.2)
    ax.text(495, bs + 0.05, "$B_s$（饱和值）", ha="right", fontsize=9, color=SECONDARY)
    ax.text(60, 1.36, "起始区\n斜率小", ha="center", fontsize=9, color="#333333")
    ax.text(190, 1.36, "陡峭区\n斜率最大", ha="center", fontsize=9, color="#333333")
    ax.text(380, 1.36, "饱和区\n斜率接近 $\\mu_0$", ha="center", fontsize=9, color="#333333")
    ax.plot([120, 120], [0, 1.62], color=GREY, ls=":", lw=1.0)
    ax.plot([260, 260], [0, 1.62], color=GREY, ls=":", lw=1.0)
    h0 = 190.0
    b0 = bs * h0**3 / (h0**3 + hk**3)
    dB = bs * 3 * h0**2 * hk**3 / (h0**3 + hk**3) ** 2
    hline = np.array([140.0, 250.0])
    ax.plot(hline, b0 + dB * (hline - h0), color=ORANGE, lw=1.2, ls="--")
    ax.text(258, 0.76, "切线斜率 = $\\mu$", color=ORANGE, fontsize=9)
    ax.set_xlim(0, 500)
    ax.set_ylim(0, 1.65)
    ax.set_xlabel("磁场强度 $H$ (A/m)")
    ax.set_ylabel("磁感应强度 $B$ (T)")
    ax.set_title("磁化曲线：先慢、再陡、后饱和", fontsize=10)
    return save(fig, "1.20", "bh-magnetization-curve", output_dir)


def _core_loss_frequency(output_dir: Path | None) -> Path:
    """§6.3 磁滞损耗与涡流损耗随频率变化（双对数，取 Steinmetz 指数 n=2）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    f = np.logspace(np.log10(50), np.log10(5000), 300)
    ph = f / 50.0
    pe = (f / 50.0) ** 2
    ax.loglog(f, ph, color=PRIMARY, lw=2.0, label="磁滞损耗 $P_h\\propto f$")
    ax.loglog(f, pe, color=SECONDARY, lw=2.0, label="涡流损耗 $P_e\\propto f^2$")
    ax.loglog(f, ph + pe, color=GREY, lw=1.4, ls="--", label="总铁损 $P_{\\mathrm{Fe}}=P_h+P_e$")
    for ff in (50, 500, 5000):
        ax.axvline(ff, color=GREY, ls=":", lw=1.0)
    ax.annotate("频率 $\\times10$：$P_h$ 也 $\\times10$，$P_e$ 却 $\\times100$",
                xy=(500, 100), xytext=(800, 12), fontsize=9, color="#333333",
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(45, 6000)
    ax.set_ylim(0.8, 3e4)
    ax.set_xlabel("磁化频率 $f$ (Hz，对数刻度)")
    ax.set_ylabel("相对损耗（50 Hz 处 = 1，对数刻度）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("频率升高：涡流损耗涨得比磁滞损耗快", fontsize=10)
    return save(fig, "1.20", "core-loss-frequency", output_dir)


def _soft_hard_loops(output_dir: Path | None) -> Path:
    """§6.4 软磁与硬磁的磁滞回线对比：左窄右宽，注意横轴单位不同。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.1, height=3.5)

    def draw_loop(ax, hm, hc, h0, bs, title, xlabel, note):
        h = np.linspace(-hm, hm, 800)
        b_up = bs * np.tanh((h - hc) / h0)
        b_down = bs * np.tanh((h + hc) / h0)
        ax.fill_between(h, b_up, b_down, color=ORANGE, alpha=0.15)
        ax.plot(h, b_up, color=PRIMARY, lw=1.8)
        ax.plot(h, b_down, color=SECONDARY, lw=1.8)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.axvline(0, color=GREY, lw=0.8)
        br = bs * np.tanh(hc / h0)
        ax.plot([0], [br], "o", color=PRIMARY, ms=5)
        ax.plot([-hc], [0], "o", color=SECONDARY, ms=5)
        ax.annotate("$B_r$", xy=(0, br), xytext=(8, 6), textcoords="offset points",
                    fontsize=9, color=PRIMARY)
        ax.annotate("$-H_c$", xy=(-hc, 0), xytext=(-2, -16), textcoords="offset points",
                    fontsize=9, color=SECONDARY, ha="center")
        ax.text(0, -1.88, note, ha="center", fontsize=8.5, color="#333333")
        ax.set_xlim(-hm * 1.08, hm * 1.08)
        ax.set_ylim(-2.05, 1.95)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("磁感应强度 $B$ (T)")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=10)

    draw_loop(ax1, 500.0, 40.0, 45.0, 1.3,
              "软磁：回线窄，损耗小", "磁场强度 $H$ (A/m)", "矫顽力小，易磁化也易退磁")
    draw_loop(ax2, 1200.0, 700.0, 220.0, 1.4,
              "硬磁：回线宽，保持磁性", "磁场强度 $H$ (kA/m)", "矫顽力大，撤去外场仍留磁")
    return save(fig, "1.20", "soft-hard-loops", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _hysteresis(output_dir),
        _magnetic_circuit(output_dir),
        _b_field_scale(output_dir),
        _flux_tilted(output_dir),
        _relative_permeability(output_dir),
        _bh_mu_lines(output_dir),
        _b_vs_h_coil(output_dir),
        _ampere_loop_h(output_dir),
        _mmf_coil(output_dir),
        _reluctance_factors(output_dir),
        _airgap_example(output_dir),
        _circuit_analogy(output_dir),
        _permanent_magnet_curves(output_dir),
        _bh_magnetization(output_dir),
        _core_loss_frequency(output_dir),
        _soft_hard_loops(output_dir),
    ]
