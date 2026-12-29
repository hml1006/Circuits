"""1.3 量子力学基础：无限深势阱与能带示意。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.3"]


def _infinite_well(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    a = 1.0  # nm
    e1 = 0.376  # eV，1 nm 阱的基态能量
    x = np.linspace(0.0, a, 400)

    fig, (ax_w, ax_e) = plt.subplots(1, 2, figsize=(8.6, 4.0))

    ax_w.plot([0, 0], [0, 6.6], color=OKABE_ITO["black"], lw=2.0)
    ax_w.plot([a, a], [0, 6.6], color=OKABE_ITO["black"], lw=2.0)
    for n, color in zip((1, 2, 3), (PRIMARY, SECONDARY, ACCENT)):
        energy = e1 * n**2
        psi = np.sqrt(2.0 / a) * np.sin(n * np.pi * x / a)
        ax_w.plot(x, energy + 0.16 * psi, color=color, label=f"n={n}，E={energy:.2f} eV")
        ax_w.axhline(energy, color=OKABE_ITO["grey"], ls=":", lw=0.8)
    ax_w.set_xlim(-0.08, a + 0.08)
    ax_w.set_ylim(0, 6.6)
    ax_w.set_xlabel("位置 x (nm)")
    ax_w.set_ylabel("能量 (eV)")
    ax_w.set_title("无限深势阱：波函数与能级")
    ax_w.grid(True, axis="y", linestyle="--")
    ax_w.legend(loc="upper left", fontsize=8)

    n = np.arange(1, 5)
    energy = e1 * n**2
    ax_e.plot(n, energy, "o-", color=PRIMARY)
    offsets = [(8, 8), (-42, 10), (-42, 10), (-42, 8)]
    for nn, ee, offset in zip(n, energy, offsets):
        ax_e.annotate(
            f"{ee:.2f} eV",
            xy=(nn, ee),
            xytext=offset,
            textcoords="offset points",
            fontsize=9,
            color=PRIMARY,
        )
    ax_e.set_xlim(0.5, 4.5)
    ax_e.set_ylim(0, 6.8)
    ax_e.set_xticks(n)
    ax_e.set_xlabel("量子数 n")
    ax_e.set_ylabel(r"能级 $E_n$ (eV)")
    ax_e.set_title(r"能级按 $n^2$ 增长")
    ax_e.grid(True, linestyle="--")

    fig.suptitle("一维无限深势阱：边界条件把能量分成离散台阶")
    fig.tight_layout()
    return save_svg(fig, "1.3", "infinite-well", output_dir)


def _band_diagram(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.8), sharey=True)
    cases = [
        ("导体", None, "导带与价带重叠，部分填充"),
        ("半导体", 2.6, "Eg ≈ 1.12 eV（Si）"),
        ("绝缘体", 5.2, "Eg ≈ 9 eV（SiO₂）"),
    ]

    for ax, (name, gap, note) in zip(axes, cases):
        if gap is None:
            ax.add_patch(
                plt.Rectangle((0, 0), 1, 4.0, facecolor=OKABE_ITO["sky_blue"],
                              alpha=0.45, edgecolor=OKABE_ITO["blue"])
            )
            ax.axhline(2.0, color=OKABE_ITO["black"], ls="--", lw=1.0)
            ax.text(0.5, 3.55, "导带", ha="center", va="center", fontsize=11)
            ax.text(0.5, 0.55, "价带", ha="center", va="center", fontsize=11)
            ax.text(0.5, 2.12, "E_F", ha="center", va="bottom", fontsize=9)
        else:
            ax.add_patch(
                plt.Rectangle((0, 0), 1, 2.0, facecolor=OKABE_ITO["sky_blue"],
                              alpha=0.45, edgecolor=OKABE_ITO["blue"])
            )
            ax.add_patch(
                plt.Rectangle((0, 2.0 + gap), 1, 2.0, facecolor=OKABE_ITO["orange"],
                              alpha=0.35, edgecolor=OKABE_ITO["orange"])
            )
            ax.text(0.5, 1.0, "价带（满）", ha="center", va="center", fontsize=10)
            ax.text(0.5, 3.0 + gap, "导带（空）", ha="center", va="center", fontsize=10)
            ax.annotate(
                "",
                xy=(0.5, 2.0),
                xytext=(0.5, 2.0 + gap),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], lw=1.0),
            )
            ax.text(0.55, 2.0 + gap / 2, "禁带", va="center", fontsize=10)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 10.2)
        ax.set_xticks([])
        ax.set_title(name)
        ax.text(0.5, 9.6, note, ha="center", va="top", fontsize=9, color=OKABE_ITO["grey"])

    axes[0].set_ylabel("能量（示意）")
    fig.suptitle("导体、半导体与绝缘体的能带对比（带隙高度非严格按比例）")
    fig.tight_layout()
    return save_svg(fig, "1.3", "band-diagram", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.3）：历史叙述与核心公式的配图
# ---------------------------------------------------------------------------

from common import save_dot
from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, dot_graph, panel_grid, plt_rect, save


def _wavy(ax, p0, p1, color=PRIMARY, lw=1.6, amp=0.07, waves=5.0):
    """从 p0 到 p1 画一条波浪线（代表光子），末端带箭头。"""
    p0 = np.asarray(p0, float)
    p1 = np.asarray(p1, float)
    d = p1 - p0
    length = float(np.hypot(*d))
    u = d / length
    nrm = np.array([-u[1], u[0]])
    end = p1 - 0.3 * u
    length2 = float(np.hypot(*(end - p0)))
    t = np.linspace(0, 1, 240)
    off = amp * np.sin(2 * np.pi * waves * t) * np.minimum(1, 8 * t) * np.minimum(1, 8 * (1 - t))
    pts = p0 + np.outer(t * length2, u) + np.outer(off, nrm)
    ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw)
    ax.annotate("", xy=p1, xytext=end, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=14))


def _bohr_orbits(output_dir: Path | None) -> Path:
    """玻尔模型：分立轨道与能级并列，跃迁放出光子 hν。
    取值：氢原子 E_n = -13.6/n^2 eV，轨道半径 r_n = 0.0529 n^2 nm；
    巴尔末系 3→2、4→2、5→2 的光子能量 1.89、2.55、2.86 eV，莱曼系 2→1 为 10.2 eV。"""
    fig, (ax_o, ax_e) = panel_grid(2, width=4.7, height=4.3)
    th = np.linspace(0, 2 * np.pi, 400)
    r1 = 0.42
    for n, c in ((1, PRIMARY), (2, SECONDARY), (3, GREEN)):
        ax_o.plot(r1 * n * n * np.cos(th), r1 * n * n * np.sin(th), color=c, lw=1.3)
        ax_o.text(0, -r1 * n * n - 0.12, f"n={n}  r={0.0529 * n * n:.2f} nm", ha="center", va="top", fontsize=8.5, color=c)
    ax_o.plot([0], [0], "o", color=ORANGE, ms=8)
    ax_o.text(0.12, 0.12, "原子核", fontsize=9, color=ORANGE)
    ang = np.deg2rad(50)
    direction = np.array([np.cos(ang), np.sin(ang)])
    p_from = r1 * 9 * direction
    p_to = r1 * 4 * direction
    ax_o.annotate("", xy=p_to, xytext=p_from, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.2))
    ax_o.text(p_from[0] + 0.3, p_from[1] + 0.4, "电子从 n=3 跳回 n=2", fontsize=8.5, color=ORANGE, ha="left",
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    out = np.array([np.cos(np.deg2rad(105)), np.sin(np.deg2rad(105))])
    _wavy(ax_o, p_to + 0.12 * out, p_to + 3.1 * out, color=PURPLE, amp=0.06, waves=5)
    ax_o.text(*(p_to + 3.3 * out), "放出光子\n$h\\nu = 1.89$ eV（656 nm）", fontsize=8.5, color=PURPLE, ha="center", va="bottom")
    ax_o.set_xlim(-5.1, 5.7)
    ax_o.set_ylim(-4.9, 6.9)
    ax_o.set_aspect("equal")
    ax_o.axis("off")
    ax_o.set_title("只允许特定轨道：周长 = 整数个波长", fontsize=10)

    ns = np.arange(1, 6)
    energy = -13.6 / ns**2
    dy_label = {1: 0.0, 2: 0.0, 3: -0.3, 4: -0.32, 5: 0.32}
    for n, e in zip(ns, energy):
        ax_e.hlines(e, 0, 0.8, color=PRIMARY, lw=2)
        ax_e.text(-0.05, e + dy_label[int(n)], f"n={n}  {e:.2f} eV", ha="right", va="center", fontsize=8.5)
    ax_e.axhline(0, color=GREY, ls="--", lw=1)
    ax_e.text(0.85, 0, "n=$\\infty$：0 eV（电离）", va="center", fontsize=8.5, color="#555555")
    for ni, nf, x, c in ((3, 2, 0.14, ORANGE), (4, 2, 0.30, ORANGE), (5, 2, 0.46, ORANGE), (2, 1, 0.62, PURPLE)):
        top, bot = -13.6 / ni**2, -13.6 / nf**2
        ax_e.annotate("", xy=(x, bot), xytext=(x, top), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.8))
    ax_e.text(0.72, -8.4, "箭头：电子向下跳，放出光子\n巴尔末系（落到 n=2，可见光）\n  3→2：1.89 eV（656 nm 红光）\n  4→2：2.55 eV\n  5→2：2.86 eV\n莱曼系（落到 n=1，紫外）\n  2→1：10.2 eV",
              fontsize=8, color="#333333", va="center")
    ax_e.set_xlim(-1.0, 2.6)
    ax_e.set_ylim(-14.7, 1.4)
    ax_e.axis("off")
    ax_e.set_title("能级像楼梯：间距越往上越密", fontsize=10)
    return save(fig, "1.3", "bohr-orbits", output_dir)


def _compton_scattering(output_dir: Path | None) -> Path:
    """康普顿散射：光子与电子的弹性碰撞几何，以及波长偏移随散射角的变化。
    取值：康普顿波长 h/(m_e c) = 0.00243 nm（正文值）；示意取 X 射线 0.071 nm、散射角 90°，
    由动量守恒算得反冲电子方向约 44°（tan φ = p'/(p − p' cos θ)）。"""
    fig, (ax_g, ax_c) = panel_grid(2, width=4.6, height=3.8, width_ratios=[1.0, 1.1])
    ax_g.set_xlim(-2.6, 2.4)
    ax_g.set_ylim(-1.7, 2.7)
    ax_g.set_aspect("equal")
    ax_g.axis("off")
    _wavy(ax_g, (-2.5, 0), (-0.15, 0), color=PRIMARY, waves=5)
    ax_g.text(-2.5, 0.18, "入射光子\n$\\lambda$，动量 $h/\\lambda$", fontsize=8.5, color=PRIMARY)
    _wavy(ax_g, (0.1, 0.1), (0.1, 2.4), color=SKY, waves=4)
    ax_g.text(0.25, 2.1, "散射光子\n$\\lambda' > \\lambda$", fontsize=8.5, color=SKY)
    ax_g.plot([0], [0], "o", color=SECONDARY, ms=9)
    ax_g.text(-0.1, -0.2, "电子（静止）", fontsize=8.5, color=SECONDARY, ha="right", va="top")
    phi = np.deg2rad(-44)
    ax_g.annotate("", xy=(1.6 * np.cos(phi), 1.6 * np.sin(phi)), xytext=(0, 0),
                  arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax_g.text(1.2, -0.75, "反冲电子", fontsize=8.5, color=SECONDARY)
    ax_g.plot([0, 2.1], [0, 0], color=GREY, ls=":", lw=0.9)
    th = np.deg2rad(np.linspace(0, 90, 60))
    ax_g.plot(0.8 * np.cos(th), 0.8 * np.sin(th), color="#333333", lw=1.0)
    ax_g.text(0.95, 0.55, "$\\theta$", fontsize=11)
    th2 = np.deg2rad(np.linspace(0, -44, 40))
    ax_g.plot(1.1 * np.cos(th2), 1.1 * np.sin(th2), color="#333333", lw=1.0)
    ax_g.text(1.3, -0.2, "$\\varphi$", fontsize=11)
    ax_g.set_title("光子像台球一样撞电子：碰完各走一边", fontsize=10)

    theta = np.linspace(0, 180, 400)
    lam_c = 0.00243
    ax_c.plot(theta, lam_c * (1 - np.cos(np.deg2rad(theta))), color=PRIMARY, lw=2.0)
    for t0, txt, xt in ((90, "90°：偏移 1 个\n康普顿波长", (22, 0.0031)), (180, "180°：偏移 2 个\n康普顿波长", (55, 0.0047))):
        y0 = lam_c * (1 - np.cos(np.deg2rad(t0)))
        ax_c.plot([t0], [y0], "o", color=SECONDARY, ms=6)
        ax_c.annotate(txt, xy=(t0, y0), xytext=xt, fontsize=8.5, color=SECONDARY,
                      arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_c.axhline(lam_c, color=GREY, ls=":", lw=1.0)
    ax_c.text(5, lam_c - 0.00028, "$h/m_ec$ = 0.00243 nm", fontsize=8.5, color="#555555")
    ax_c.set_xlim(0, 180)
    ax_c.set_ylim(0, 0.0060)
    ax_c.set_xticks([0, 30, 60, 90, 120, 150, 180])
    ax_c.set_xlabel("散射角 θ (°)")
    ax_c.set_ylabel("波长偏移 Δλ (nm)")
    ax_c.grid(True, ls="--")
    ax_c.set_title("偏移只取决于散射角，与入射波长无关", fontsize=10)
    return save(fig, "1.3", "compton-scattering", output_dir)


def _de_broglie_standing_wave(output_dir: Path | None) -> Path:
    """德布罗意把玻尔量子化条件解释为轨道驻波：周长等于整数个波长。
    取值：示意图，r(θ) = R + A sin(nθ)；n=3、4 时首尾相接，n=3.3 时转一圈回不到起点。"""
    fig, axes = panel_grid(3, width=2.8, height=2.8)
    th = np.linspace(0, 2 * np.pi, 600)
    cases = ((3, "n=3：周长 = 3 个波长\n首尾相接，波存在", PRIMARY),
             (4, "n=4：周长 = 4 个波长\n首尾相接，波存在", PRIMARY),
             (3.3, "n=3.3：转一圈回不到起点\n自己把自己抵消", SECONDARY))
    for ax, (n, title, c) in zip(axes, cases):
        r = 1.0 + 0.12 * np.sin(n * th)
        ax.plot(r * np.cos(th), r * np.sin(th), color=c, lw=1.6)
        ax.plot(np.cos(th), np.sin(th), color=GREY, ls=":", lw=0.8)
        ax.plot([0], [0], "o", color=ORANGE, ms=6)
        if n == 3.3:
            ax.plot([r[-1] * np.cos(th[-1])], [r[-1] * np.sin(th[-1])], "o", color=SECONDARY, ms=9, mfc="none", mew=2)
            ax.text(0.0, -1.42, "接缝处：起点在半径 1.00，终点却在 1.11", ha="center", fontsize=7.5, color=SECONDARY)
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.6, 1.35)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9)
    return save(fig, "1.3", "de-broglie-standing-wave", output_dir)


def _uncertainty_wavepacket(output_dir: Path | None) -> Path:
    """不确定原理的波包图景：位置波包越窄，动量谱越宽。
    取值：高斯波包，以 ħ=1 的单位画，Δx·Δp = 1/2 为理论下限；σ = 0.5 与 2.0 两组。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(8.4, 5.0))
    x = np.linspace(-6, 6, 800)
    p = np.linspace(-3, 3, 800)
    for row, sig in enumerate((0.5, 2.0)):
        env = np.exp(-(x**2) / (4 * sig**2))
        psi = env * np.cos(4 * x)
        spec = np.exp(-2 * sig**2 * p**2)
        ax = axes[row][0]
        ax.fill_between(x, 0, env, color=PRIMARY, alpha=0.12, lw=0)
        ax.plot(x, env, color=GREY, lw=0.8, ls="--")
        ax.plot(x, -env, color=GREY, lw=0.8, ls="--")
        ax.plot(x, psi, color=PRIMARY, lw=1.1)
        ax.annotate("", xy=(-sig, -1.05), xytext=(sig, -1.05), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
        ax.text(0, -1.5, "$\\Delta x$" + (" 小" if sig < 1 else " 大"), ha="center", fontsize=9, color=ORANGE)
        ax.set_ylim(-1.85, 1.15)
        ax.set_xlim(-6, 6)
        ax.set_yticks([])
        ax.set_xlabel("位置 x（任意单位）")
        ax.set_title(("窄波包" if sig < 1 else "宽波包") + "：$\\psi(x)$ 的包络（虚线）", fontsize=10)
        ax = axes[row][1]
        ax.fill_between(p, 0, spec, color=SECONDARY, alpha=0.15, lw=0)
        ax.plot(p, spec, color=SECONDARY, lw=1.8)
        dp = 1 / (2 * sig)
        ax.annotate("", xy=(-dp, -0.34), xytext=(dp, -0.34), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
        ax.text(0, -0.72, "$\\Delta p$" + (" 大" if sig < 1 else " 小"), ha="center", fontsize=9, color=ORANGE)
        ax.set_ylim(-1.05, 1.1)
        ax.set_xlim(-3, 3)
        ax.set_yticks([])
        ax.set_xlabel("动量 p（任意单位）")
        ax.set_title(("动量谱很宽：含很多不同波长" if sig < 1 else "动量谱很窄：几乎是单一波长"), fontsize=10)
    fig.suptitle("同一列波在位置空间与动量空间的两种读法：一边变窄，另一边必然变宽（$\\Delta x\\,\\Delta p \\geq \\hbar/2$）", fontsize=10)
    return save(fig, "1.3", "uncertainty-wavepacket", output_dir)


def _tunneling_barrier(output_dir: Path | None) -> Path:
    """方形势垒隧穿：势垒内波函数指数衰减，透射波变小；透射概率随厚度骤降。
    取值：电子 E = 1 eV，V0 = 2 eV，k = κ = sqrt(2mE)/ħ = 5.1 nm^-1（波长 1.22 nm）；
    左图取 a = 0.5 nm；右图按正文近似式 T ≈ e^{-2κa} 画 0.1~2 nm。为看清衰减，左图未画反射波。"""
    hbar, m, eV = 1.055e-34, 9.11e-31, 1.602e-19
    E, V0, a = 1.0, 2.0, 0.5
    k = np.sqrt(2 * m * E * eV) / hbar * 1e-9
    kappa = np.sqrt(2 * m * (V0 - E) * eV) / hbar * 1e-9
    fig, (ax_w, ax_t) = panel_grid(2, width=4.8, height=3.6, width_ratios=[1.3, 1.0])
    x1 = np.linspace(-2.0, 0, 400)
    x2 = np.linspace(0, a, 200)
    x3 = np.linspace(a, 2.0 + a, 400)
    amp = np.exp(-kappa * a)
    scale = 0.38
    ax_w.fill_between([0, a], [0, 0], [V0, V0], color=ORANGE, alpha=0.3, lw=0)
    ax_w.hlines(V0, 0, a, color=ORANGE, lw=1.5)
    ax_w.hlines(0, -2.2, a + 2.2, color="#333333", lw=1.0)
    ax_w.hlines(E, -2.2, a + 2.2, color=GREY, ls="--", lw=1.0)
    ax_w.text(-2.15, E + 0.08, "粒子能量 E = 1 eV", fontsize=8.5, color="#555555")
    ax_w.text(a / 2, V0 + 0.1, "势垒 V0 = 2 eV\n厚度 a", ha="center", fontsize=8.5, color=ORANGE)
    ax_w.plot(x1, E + scale * np.cos(k * x1), color=PRIMARY, lw=1.5, label="入射波")
    ax_w.plot(x2, E + scale * np.exp(-kappa * x2), color=SECONDARY, lw=1.8, label="势垒内：指数衰减")
    ax_w.plot(x3, E + scale * amp * np.cos(k * (x3 - a)), color=GREEN, lw=1.5, label="透射波（振幅 ×%.2f）" % amp)
    ax_w.annotate("", xy=(a, E + scale * amp), xytext=(a, E + scale), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax_w.text(a + 0.08, E + scale * (1 + amp) / 2 + 0.04, "e^{-κa}", fontsize=9, color=SECONDARY)
    ax_w.set_xlim(-2.2, a + 2.2)
    ax_w.set_ylim(-0.1, 2.5)
    ax_w.set_xlabel("位置 x (nm)")
    ax_w.set_ylabel("能量 (eV)")
    ax_w.set_yticks([0, 1, 2])
    ax_w.legend(loc="upper left", fontsize=8, frameon=False)
    ax_w.set_title("波穿进势垒后按指数衰减，出来时变小", fontsize=10)

    thick = np.linspace(0.1, 2.0, 400)
    ax_t.semilogy(thick, np.exp(-2 * kappa * thick), color=PRIMARY, lw=2.0)
    # 对数刻度标签改用 mathtext，避免 \mathdefault 回退到中文字体缺 U+2212 字形。
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax_t.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
    ax_t.yaxis.set_minor_formatter(NullFormatter())
    for aa, ha, dx in ((0.5, "left", -0.12), (1.0, "left", -0.12), (2.0, "right", 0.0)):
        tt = np.exp(-2 * kappa * aa)
        ax_t.plot([aa], [tt], "o", color=SECONDARY, ms=6)
        label = "%.1f nm：%.1f%%" % (aa, 100 * tt) if tt > 1e-3 else "%.1f nm：%.1e" % (aa, tt)
        ax_t.annotate(label, xy=(aa, tt), xytext=(aa + dx, tt * 4.0), fontsize=8.5, color=SECONDARY, ha=ha)
    ax_t.set_xlim(0, 2.05)
    ax_t.set_ylim(1e-10, 1)
    ax_t.set_xlabel("势垒厚度 a (nm)")
    ax_t.set_ylabel("透射概率 T")
    ax_t.grid(True, which="both", ls="--")
    ax_t.set_title("$T \\approx e^{-2\\kappa a}$：每厚 1 nm，小约 4.5 个数量级", fontsize=10)
    return save(fig, "1.3", "tunneling-barrier", output_dir)


def _band_formation(output_dir: Path | None) -> Path:
    """能带形成：原子间距缩小，孤立原子的分立能级分裂展宽为能带，带间留下禁带。
    取值：示意，纵轴为任意能量单位；两条原子能级取 1.0 与 3.4，最大半宽 0.85 与 0.9，
    半宽按 (1 - s)^1.6 随间距 s 增大而收窄，在晶体间距 s=0.18 处留出约 1.1 的禁带。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    s = np.linspace(0, 1, 300)
    for e0, wmax, c, name in ((1.0, 0.85, SKY, "低能级"), (3.4, 0.9, ORANGE, "高能级")):
        half = wmax * (1 - s) ** 1.6
        ax.fill_between(s, e0 - half, e0 + half, color=c, alpha=0.35, lw=0)
        for j in range(-6, 7):
            ax.plot(s, e0 + half * j / 6, color=c, lw=0.6)
        ax.plot([1.0], [e0], "o", color=c, ms=7)
        ax.text(1.03, e0, f"孤立原子{name}", fontsize=9, color=c, va="center")
    xa = 0.18
    lo_top = 1.0 + 0.85 * (1 - xa) ** 1.6
    hi_bot = 3.4 - 0.9 * (1 - xa) ** 1.6
    ax.axvline(xa, color="#333333", ls="--", lw=1.0)
    ax.annotate("", xy=(xa, hi_bot), xytext=(xa, lo_top), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.2))
    ax.text(0.60, 2.15, "禁带：没有允许态", fontsize=9, va="center")
    ax.text(xa + 0.02, 4.92, "晶体中的实际原子间距", ha="left", fontsize=9, color="#333333")
    ax.annotate("原子靠得很近：\n能级分裂成许多条，连成能带", xy=(0.30, 1.0 - 0.85 * 0.70**1.6), xytext=(0.05, -0.62),
                fontsize=8.5, color=SKY, arrowprops=dict(arrowstyle="->", color=SKY, lw=0.9))
    ax.set_xlim(-0.02, 1.38)
    ax.set_ylim(-1.0, 5.35)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.set_xlabel("原子间距（从左到右增大）")
    ax.set_ylabel("电子能量")
    ax.set_title("原子靠得越近，能级越宽：分立能级 → 能带，中间留下禁带", fontsize=10)
    return save(fig, "1.3", "band-formation", output_dir)


def _fermi_distribution(output_dir: Path | None) -> Path:
    """费米-狄拉克分布与半导体态密度。
    取值：Si 禁带 1.12 eV（正文表）；kT 在 300 K 为 25.85 meV；E_F 取禁带中央；
    f(E_F ± kT) = 1/(e ± 1) = 0.27 / 0.73；态密度 g(E) ∝ sqrt(E − E_c) 仅示意形状。"""
    plt = setup_matplotlib()
    fig, (ax_f, ax_g) = plt.subplots(2, 1, figsize=(7.2, 5.4), sharex=True)
    E = np.linspace(-0.8, 0.8, 800)
    kT = 0.02585
    f300 = 1 / (np.exp(E / kT) + 1)
    ax_f.axvspan(-kT, kT, color=ORANGE, alpha=0.3, lw=0)
    ax_f.plot(E, (E < 0).astype(float), color=GREY, lw=2.2, label="T = 0 K：陡直台阶")
    ax_f.plot(E, f300, color=PRIMARY, lw=2.2, label="T = 300 K：台阶被抹圆")
    ax_f.axvline(0, color="#333333", ls=":", lw=1.0)
    ax_f.plot([0], [0.5], "o", color=SECONDARY, ms=7)
    ax_f.annotate("E = E_F 处，f = 1/2", xy=(0, 0.5), xytext=(0.2, 0.62), fontsize=9, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_f.text(0.05, 0.24, "橙色带 = ±kT = ±26 meV 的模糊区：f 从 0.73 降到 0.27", ha="left", fontsize=8.5,
              color="#B37A00", va="center")
    ax_f.set_ylim(-0.05, 1.08)
    ax_f.set_ylabel("占据概率 f(E)")
    ax_f.grid(True, ls="--")
    ax_f.legend(loc="center left", fontsize=9, frameon=False)
    ax_f.set_title("费米分布：费米能级以下几乎全占，以上几乎全空，过渡带宽约 kT", fontsize=10)

    Ec, Ev = 0.56, -0.56
    g_c = 2.5 * np.sqrt(np.clip(E - Ec, 0, None))
    g_v = 2.5 * np.sqrt(np.clip(Ev - E, 0, None))
    ax_g.axvspan(Ev, Ec, color="#F2F2F2", lw=0)
    ax_g.text(0, 2.52, "禁带 1.12 eV：没有允许态", ha="center", fontsize=9, color="#555555")
    ax_g.plot(E, g_c, color=ORANGE, lw=2.2)
    ax_g.plot(E, g_v, color=SKY, lw=2.2)
    ax_g.plot(E, 2.0 * f300, color=PRIMARY, lw=1.4, ls="--")
    ax_g.text(0.60, 2.22, "导带态密度 g(E)", ha="center", fontsize=8.5, color="#B37A00")
    ax_g.text(-0.60, 2.22, "价带态密度 g(E)", ha="center", fontsize=8.5, color=PRIMARY)
    ax_g.annotate("f(E)（高度放大 2 倍）", xy=(-0.02, 1.36), xytext=(0.14, 1.78), fontsize=8.5, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_g.set_ylim(0, 2.78)
    ax_g.set_xlim(-0.8, 0.8)
    ax_g.set_xlabel("电子能量 E（以费米能级 E_F 为零点，eV）")
    ax_g.set_ylabel("态密度（任意单位）")
    ax_g.grid(True, ls="--")
    ax_g.set_title("Si 的 E_F 在禁带中央：导带底、价带顶离“模糊带”都很远 → 导带几乎全空、价带几乎全满", fontsize=9.5)
    return save(fig, "1.3", "fermi-distribution", output_dir)


def _doping_bands(output_dir: Path | None) -> Path:
    """本征、N 型、P 型半导体的能带与费米能级位置。
    取值：Si 禁带 1.12 eV；P、B 杂质在 Si 中的电离能约 45 meV，图上放大画在带边 0.12 eV 处；
    E_F 位置为示意：本征在禁带中央（0.56），N 型靠近导带底（0.80），P 型靠近价带顶（0.32）。"""
    fig, axes = panel_grid(3, width=3.0, height=3.5)
    Eg, edge, band_h = 1.12, 0.12, 0.45
    cases = (("本征（纯净 Si）", 0.56, "本征"), ("N 型：掺施主（P）", 0.80, "N"), ("P 型：掺受主（B）", 0.32, "P"))
    for ax, (title, ef, kind) in zip(axes, cases):
        ax.fill_between([0, 1], [Eg, Eg], [Eg + band_h, Eg + band_h], color=ORANGE, alpha=0.35, lw=0)
        ax.fill_between([0, 1], [0, 0], [-band_h, -band_h], color=SKY, alpha=0.5, lw=0)
        ax.text(0.5, Eg + band_h - 0.09, "导带", ha="center", va="center", fontsize=10)
        ax.text(0.5, -band_h + 0.09, "价带", ha="center", va="center", fontsize=10)
        ax.hlines(Eg, 0, 1, color="#333333", lw=1.0)
        ax.hlines(0, 0, 1, color="#333333", lw=1.0)
        ax.text(1.03, Eg, "$E_c$", va="center", fontsize=9)
        ax.text(1.03, 0, "$E_v$", va="center", fontsize=9)
        ax.hlines(ef, 0, 1, color=SECONDARY, lw=1.6, ls="--")
        ax.text(1.03, ef, "$E_F$", va="center", fontsize=9, color=SECONDARY)
        if kind == "N":
            ax.hlines(Eg - edge, 0.25, 0.75, color=GREEN, lw=2.0, ls=":")
            ax.annotate("施主能级 $E_D$\n（距 $E_c$ 约 45 meV，图示放大）", xy=(0.5, Eg - edge), xytext=(0.5, 0.52),
                        ha="center", va="center", fontsize=8, color=GREEN,
                        arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
            for xx in (0.15, 0.38, 0.62, 0.85):
                ax.plot([xx], [Eg + 0.17], "o", color="#333333", ms=6)
            ax.plot([0.78], [-0.17], "o", color="white", mec="#333333", ms=6)
        elif kind == "P":
            ax.hlines(edge, 0.25, 0.75, color=PURPLE, lw=2.0, ls=":")
            ax.annotate("受主能级 $E_A$\n（距 $E_v$ 约 45 meV，图示放大）", xy=(0.5, edge), xytext=(0.5, 0.62),
                        ha="center", va="center", fontsize=8, color=PURPLE,
                        arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
            for xx in (0.15, 0.38, 0.62, 0.85):
                ax.plot([xx], [-0.17], "o", color="white", mec="#333333", ms=6)
            ax.plot([0.22], [Eg + 0.17], "o", color="#333333", ms=6)
        else:
            ax.plot([0.3], [Eg + 0.17], "o", color="#333333", ms=6)
            ax.plot([0.7], [-0.17], "o", color="white", mec="#333333", ms=6)
        if kind == "本征":
            ax.text(0.5, -0.78, "● 电子　○ 空穴（成对）", ha="center", fontsize=8, color="#333333")
        elif kind == "N":
            ax.text(0.5, -0.78, "● 电子多　○ 空穴少", ha="center", fontsize=8, color="#333333")
        else:
            ax.text(0.5, -0.78, "○ 空穴多　● 电子少", ha="center", fontsize=8, color="#333333")
        ax.set_xlim(0, 1.45)
        ax.set_ylim(-1.0, 1.78)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=10)
    axes[0].set_ylabel("能量（eV，以价带顶为零）")
    return save(fig, "1.3", "doping-bands", output_dir)


def _pn_junction_bands(output_dir: Path | None) -> Path:
    """PN 结：两侧载流子浓度、空间电荷、内建电势与能带弯曲对照。
    取值：Si，N_A = N_D = 1e16 cm^-3，n_i = 1.5e10 cm^-3，kT/q = 25.85 mV；
    V_bi = (kT/q) ln(N_A N_D / n_i^2) = 25.85 mV × 26.8 = 0.69 V；
    耗尽层 W = sqrt(2 ε_s V_bi (1/N_A + 1/N_D)/q) = 0.42 μm，两侧各 0.21 μm；
    少子浓度 n_i^2/N = 2.25e4 cm^-3；费米能级取两侧对称位置（距带边 0.215 eV）。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=True)
    x = np.linspace(-1.0, 1.0, 1200)
    xp = xn = 0.21
    Vbi = 0.69
    n_major, n_minor = 1e16, 2.25e4
    V = np.where(x < -xp, 0.0,
                 np.where(x < 0, Vbi / 2 * ((x + xp) / xp) ** 2,
                          np.where(x < xn, Vbi - Vbi / 2 * ((xn - x) / xn) ** 2, Vbi)))
    L = 0.008
    n = np.where(x > xn, n_major, n_minor + (n_major - n_minor) * np.exp((x - xn) / L))
    p = np.where(x < -xp, n_major, n_minor + (n_major - n_minor) * np.exp(-(x + xp) / L))

    ax = axes[0]
    ax.axvspan(-xp, xn, color="#F2F2F2", lw=0)
    ax.semilogy(x, n, color="#333333", lw=1.8, label="电子浓度 n")
    ax.semilogy(x, p, color=SECONDARY, lw=1.8, ls="--", label="空穴浓度 p")
    ax.set_ylim(7e2, 1e18)
    ax.set_ylabel("浓度 (cm$^{-3}$)")
    ax.text(-0.6, 3e16, "P 型侧", ha="center", fontsize=10)
    ax.text(0.6, 3e16, "N 型侧", ha="center", fontsize=10)
    ax.text(0, 1.6e3, "耗尽层 W = 0.42 μm", ha="center", va="center", fontsize=8.5, color="#555555")
    ax.grid(True, ls="--")
    ax.legend(loc="center right", fontsize=9, frameon=False)
    ax.set_title("载流子：耗尽层里几乎没有自由载流子", fontsize=10)

    ax = axes[1]
    rho = np.where(x < -xp, 0.0, np.where(x < 0, -1.0, np.where(x < xn, 1.0, 0.0)))
    ax.fill_between(x, 0, rho, step="mid", color=PURPLE, alpha=0.5, lw=0)
    ax.plot(x, rho, color=PURPLE, lw=1.5)
    ax.text(-xp / 2, -0.5, "受主\n负离子", ha="center", va="center", fontsize=8, color="#333333")
    ax.text(xn / 2, 0.5, "施主\n正离子", ha="center", va="center", fontsize=8, color="#333333")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.text(0, -1.45, "耗尽层里只剩固定离子：P 侧带负电、N 侧带正电 → 内建电场由 N 指向 P",
            ha="center", va="center", fontsize=8, color="#555555")
    ax.set_ylim(-1.7, 1.3)
    ax.set_yticks([])
    ax.set_ylabel("空间电荷")
    ax.set_title("电荷：耗尽层两侧留下符号相反的固定离子", fontsize=10)

    ax = axes[2]
    ax.plot(x, 1.81 - V, color=ORANGE, lw=2.0)
    ax.plot(x, 1.81 - V - 1.12, color=SKY, lw=2.0)
    ax.axhline(0.905, color=SECONDARY, ls="--", lw=1.2)
    ax.annotate("", xy=(xn, 1.12), xytext=(xn, 1.81), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(xn + 0.03, 1.47, "qV_bi = 0.69 eV", fontsize=9, va="center")
    ax.text(1.03, 1.81, "$E_c$", va="center", fontsize=9, color="#B37A00")
    ax.text(1.03, 0.69, "$E_v$", va="center", fontsize=9, color=PRIMARY)
    ax.text(1.03, 0.905, "$E_F$", va="center", fontsize=9, color=SECONDARY)
    ax.text(-0.97, 2.12, "能带随位置弯曲：P 侧整体比 N 侧高 0.69 eV，$E_F$ 拉平", ha="left", fontsize=8.5, color="#555555")
    ax.set_xlim(-1.0, 1.4)
    ax.set_ylim(-0.3, 2.35)
    ax.set_yticks([])
    ax.set_xlabel("位置 x (μm)，x = 0 为 PN 结")
    ax.set_ylabel("能量 (eV)")
    ax.set_title("能带：P 侧高、N 侧低，弯掉的这段就是内建电势", fontsize=10)
    return save(fig, "1.3", "pn-junction-bands", output_dir)


def _well_example(output_dir: Path | None) -> Path:
    """算一遍：1 nm 势阱的电子能级。
    取值：E1 = π²ħ²/(2ma²) = 0.376 eV（ħ = 1.055e-34 J·s，m = 9.11e-31 kg，1 eV = 1.602e-19 J），
    E2 = 4E1 = 1.51 eV，间隔 1.13 eV；右图 E1 ∝ 1/a²，a 从 1 nm 缩到 0.1 nm 时升高 100 倍。"""
    hbar, m, eV = 1.055e-34, 9.11e-31, 1.602e-19

    def e1(a_nm: float) -> float:
        return np.pi**2 * hbar**2 / (2 * m * (a_nm * 1e-9) ** 2) / eV

    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    ns = np.arange(1, 5)
    en = e1(1.0) * ns**2
    for n, e in zip(ns, en):
        ax1.hlines(e, 0, 0.9, color=PRIMARY, lw=2)
        ax1.text(0.96, e, f"n={n}：{e:.2f} eV", va="center", fontsize=8.5)
    ax1.annotate("", xy=(0.28, en[1]), xytext=(0.28, en[0]), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax1.text(0.34, (en[0] + en[1]) / 2, "间隔 1.13 eV", fontsize=8.5, color=ORANGE, va="center")
    ax1.text(0.45, -0.55, "基态 0.38 eV 不为零（零点能）", ha="center", fontsize=8.5, color="#555555")
    ax1.set_xlim(0, 1.75)
    ax1.set_ylim(-0.95, 6.5)
    ax1.set_xticks([])
    ax1.set_ylabel("能量 (eV)")
    ax1.set_title("a = 1 nm：能级按 $n^2$ 拉开", fontsize=10)

    from matplotlib.ticker import FuncFormatter, NullFormatter

    a = np.logspace(-0.7, 1.0, 300)
    ax2.loglog(a, e1(a), color=PRIMARY, lw=2.0)
    for aa in (0.5, 1.0, 2.0, 5.0):
        ax2.plot([aa], [e1(aa)], "o", color=SECONDARY, ms=6)
        off = (-74, -14) if aa > 4 else (6, 6)
        ax2.annotate(f"{aa} nm：{e1(aa):.2f} eV", xy=(aa, e1(aa)), xytext=off, textcoords="offset points",
                     fontsize=8, color=SECONDARY)
    for axis in (ax2.xaxis, ax2.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
        axis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("势阱宽度 a (nm)")
    ax2.set_ylabel("基态能量 $E_1$ (eV)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("阱窄 10 倍，$E_1$ 高 100 倍（$E_1 \\propto 1/a^2$）", fontsize=10)
    return save(fig, "1.3", "well-example", output_dir)


def _two_clouds(output_dir: Path | None) -> Path:
    """经典物理的大厦与两朵乌云：两条线索分别通向相对论和量子力学。"""
    nodes = [
        ("classical", "19 世纪末的经典物理\\n牛顿力学、麦克斯韦电磁理论\\n热力学与统计物理", None),
        ("c1", "乌云 1：迈克尔逊-莫雷实验（1887）\\n找不到“以太”，光速对谁都一样",
         {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("c2", "乌云 2：黑体辐射（1900）\\n经典公式在短波处发散（紫外灾难）",
         {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("rel", "相对论（1905）\\n时空不再绝对", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("q", "量子力学（1900-1926）\\n能量与状态只能取分立值", {"fillcolor": "#E8F5EE", "color": GREEN}),
    ]
    edges = [("classical", "c1"), ("classical", "c2"), ("c1", "rel"), ("c2", "q")]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.6", "nodesep": "0.3"})
    return save_dot(dot, "1.3", "two-clouds", output_dir)


def _commutator(output_dir: Path | None) -> Path:
    """对易关系：先测位置再测动量，与先测动量再测位置，最后塌缩到的状态不同。
    取值：示意图，高斯波包 σ = 0.6（位置窄）与 σ = 1.8（动量窄），ħ = 1 单位。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(2, 2, figsize=(8.4, 4.6))
    x = np.linspace(-6, 6, 800)
    p = np.linspace(-3, 3, 800)

    def _pos(ax, title, narrow=True):
        ax.set_xlim(-6, 6)
        ax.set_ylim(-0.2, 1.35)
        ax.set_yticks([])
        if narrow:
            y = np.exp(-(x**2) / (2 * 0.6**2))
            ax.plot(x, y, color=PRIMARY, lw=1.8)
            ax.fill_between(x, 0, y, color=PRIMARY, alpha=0.15, lw=0)
            ax.text(0, 1.15, "位置收窄：又准又集中", ha="center", fontsize=9, color=PRIMARY)
        else:
            ax.plot(x, 0.6 + 0.25 * np.cos(4 * x), color=PRIMARY, lw=1.1)
            ax.text(0, 1.15, "位置摊开：到处都可能", ha="center", fontsize=9, color=PRIMARY)
        ax.set_xlabel("位置 x")
        ax.set_title(title, fontsize=10)

    def _mom(ax, title, narrow=True):
        ax.set_xlim(-3, 3)
        ax.set_ylim(-0.2, 1.35)
        ax.set_yticks([])
        if narrow:
            ax.annotate("", xy=(0, 0.1), xytext=(0, 1.05), arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
            ax.text(0.12, 0.75, "动量收窄：几乎单一波长", fontsize=9, color=SECONDARY)
        else:
            y = np.exp(-2 * 0.6**2 * p**2)
            ax.plot(p, y, color=SECONDARY, lw=1.8)
            ax.fill_between(p, 0, y, color=SECONDARY, alpha=0.15, lw=0)
            ax.text(0, 1.15, "动量摊开：含很多波长", ha="center", fontsize=9, color=SECONDARY)
        ax.set_xlabel("动量 p")
        ax.set_title(title, fontsize=10)

    _pos(axes[0][0], "顺序 A 第 1 步：测位置")
    _mom(axes[0][1], "顺序 A 第 2 步：再测动量", narrow=False)
    _mom(axes[1][0], "顺序 B 第 1 步：测动量")
    _pos(axes[1][1], "顺序 B 第 2 步：再测位置", narrow=False)
    fig.suptitle("换一下测量顺序，结果就不同：$\\hat{x}\\hat{p} - \\hat{p}\\hat{x} = i\\hbar$", fontsize=10)
    return save(fig, "1.3", "commutator", output_dir)


def _pauli_spin(output_dir: Path | None) -> Path:
    """泡利不相容与自旋：一组量子数（一个“座位”）最多一个电子，自旋只有两种朝向。
    取值：以氧原子 8 个电子为例：1s² 2s² 2p⁴，2p 三个方向分别占 2、1、1。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=2.8)
    groups = [("1s", 0.6, [("up", "down")]), ("2s", 2.0, [("up", "down")]),
              ("2p", 3.6, [("up", "down"), ("up", None), ("up", None)])]
    for name, x0, orbitals in groups:
        ax.text(x0 + 0.5 * (len(orbitals) - 1), 2.32, name, ha="center", fontsize=11)
        for i, occ in enumerate(orbitals):
            x = x0 + i
            for k in range(2):
                seat_x = x - 0.21 + 0.42 * k
                ax.add_patch(plt_rect(seat_x - 0.18, 0.6, 0.36, 0.9, facecolor="#F7F9FC", edgecolor=PRIMARY, lw=1.1))
                sym = occ[k]
                if sym:
                    ax.text(seat_x, 1.05, "$\\uparrow$" if sym == "up" else "$\\downarrow$", ha="center", va="center",
                            fontsize=15, color=PRIMARY if sym == "up" else SECONDARY)
    ax.text(3.0, 0.28, "每个小格 = 一组量子数（n、l、$m_l$、$m_s$）；泡利原理：每格最多 1 个电子",
            ha="center", fontsize=8.5, color="#555555")
    ax.text(3.0, 2.85, "自旋只有两种朝向（$\\uparrow$ 与 $\\downarrow$），所以每个轨道最多坐 2 个电子",
            ha="center", fontsize=9, color="#333333")
    ax.set_xlim(0.1, 6.25)
    ax.set_ylim(0.05, 3.15)
    ax.axis("off")
    ax.set_title("电子住“单间”：同一组量子数只许一个电子", fontsize=10)
    return save(fig, "1.3", "pauli-spin", output_dir)


def _epr_bell(output_dir: Path | None) -> Path:
    """EPR 纠缠与贝尔检验：一对纠缠粒子分到两端，测量关联随夹角按 -cosθ 变化，
    超过经典隐变量理论允许的范围。取值：量子关联 E(θ) = -cosθ；经典隐变量上界 ±(1 - 2θ/180°)，
    两者在 0°、90°、180° 重合，在 45° 差得最多（-0.707 对 -0.5）。"""
    fig, (ax_s, ax_c) = panel_grid(2, width=4.3, height=3.5)
    ax_s.set_xlim(-3.2, 3.2)
    ax_s.set_ylim(-1.5, 1.9)
    ax_s.axis("off")
    ax_s.plot([0], [0], "o", color=ORANGE, ms=9)
    ax_s.text(0, -0.42, "纠缠源（同时放出两个粒子）", ha="center", fontsize=8.5, color=ORANGE)
    _wavy(ax_s, (-0.15, 0.1), (-2.2, 1.0), color=PRIMARY, amp=0.05, waves=4)
    _wavy(ax_s, (0.15, 0.1), (2.2, 1.0), color=PRIMARY, amp=0.05, waves=4)
    for x0, ang, lab in ((-2.3, 35, "A 端：测方向 a"), (2.3, 75, "B 端：测方向 b")):
        th = np.deg2rad(ang)
        ax_s.plot([x0 - 0.35 * np.cos(th), x0 + 0.35 * np.cos(th)], [1.05 - 0.35 * np.sin(th), 1.05 + 0.35 * np.sin(th)],
                  color="#333333", lw=2.5)
        ax_s.text(x0, 1.65, lab, ha="center", fontsize=8.5, color="#333333")
    ax_s.text(0, -1.15, "不管两个粒子隔多远，测一个立刻知道另一个的关联", ha="center", fontsize=8.5, color="#555555")
    ax_s.set_title("EPR 实验：一对纠缠粒子分到两端", fontsize=10)

    theta = np.linspace(0, 180, 400)
    quantum = -np.cos(np.deg2rad(theta))
    bound = 1 - 2 * theta / 180
    ax_c.plot(theta, quantum, color=PRIMARY, lw=2.2, label="量子力学：$-\\cos\\theta$")
    ax_c.plot(theta, bound, color=GREY, ls="--", lw=1.4, label="经典隐变量上限 $1-2\\theta/180°$")
    ax_c.plot(theta, -bound, color=GREY, ls="--", lw=1.4)
    ax_c.fill_between(theta, bound, np.maximum(quantum, -bound), where=quantum > bound, color=PRIMARY, alpha=0.12, lw=0)
    ax_c.fill_between(theta, -bound, np.minimum(quantum, bound), where=quantum < -bound, color=PRIMARY, alpha=0.12, lw=0)
    ax_c.set_xlim(0, 180)
    ax_c.set_ylim(-1.2, 1.2)
    ax_c.set_xticks([0, 45, 90, 135, 180])
    ax_c.set_xlabel("两端测量方向的夹角 θ (°)")
    ax_c.set_ylabel("关联强度 E")
    ax_c.grid(True, ls="--")
    ax_c.legend(loc="lower right", fontsize=7.5, frameon=False)
    ax_c.set_title("实验点落在蓝线上、超出虚线 → 隐变量理论被排除", fontsize=9.5)
    return save(fig, "1.3", "epr-bell", output_dir)


def _quantum_timeline(output_dir: Path | None) -> Path:
    """量子力学发展时间线（事件取自正文 1.12 表格）：旧量子论、量子力学建立、诠释与检验。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=4.6)
    events = [
        (1900, "普朗克：能量量子化假设", ORANGE),
        (1905, "爱因斯坦：光量子与光电效应", ORANGE),
        (1911, "卢瑟福：原子核式结构", ORANGE),
        (1913, "玻尔：氢原子量子模型", ORANGE),
        (1923, "康普顿散射：光子动量确认", ORANGE),
        (1924, "德布罗意：物质波假设", ORANGE),
        (1925, "泡利不相容原理；海森堡矩阵力学", PRIMARY),
        (1926, "薛定谔方程；玻恩概率解释", PRIMARY),
        (1927, "不确定原理；电子衍射实验", PRIMARY),
        (1928, "狄拉克方程、预言反物质", PRIMARY),
        (1935, "EPR 佯谬：量子纠缠", GREEN),
        (1948, "费曼等：量子电动力学", GREEN),
        (1964, "贝尔不等式", GREEN),
        (1982, "Aspect 实验验证贝尔不等式", GREEN),
    ]
    ax.plot([0, 0], [0, len(events) - 1], color=GREY, lw=1.2)
    for i, (year, txt, c) in enumerate(events):
        y = len(events) - 1 - i
        ax.plot([0], [y], "o", color=c, ms=7)
        ax.text(-0.12, y, str(year), ha="right", va="center", fontsize=9, color=c)
        ax.text(0.12, y, txt, ha="left", va="center", fontsize=9, color="#333333")
    ax.set_xlim(-0.6, 6.0)
    ax.set_ylim(-1.4, len(events) - 0.3)
    ax.axis("off")
    ax.text(-0.55, -1.0, "橙色 = 旧量子论（半经典）", fontsize=8.5, color=ORANGE)
    ax.text(1.0, -1.0, "蓝色 = 量子力学建立", fontsize=8.5, color=PRIMARY)
    ax.text(2.35, -1.0, "绿色 = 诠释与实验检验", fontsize=8.5, color=GREEN)
    ax.set_title("量子力学发展时间线：从“两朵乌云”到贝尔实验", fontsize=10)
    return save(fig, "1.3", "quantum-timeline", output_dir)


def _de_broglie_wavelength(output_dir: Path | None) -> Path:
    """德布罗意波长 λ = h/p 的数值感：电子 0.12 nm，宏观物体 6.6e-31 m。
    取值：h = 6.626e-34 J·s；100 eV 电子 p = sqrt(2mE) = 5.4e-24 kg·m/s；
    1 g 小球以 1 m/s 运动 p = 1e-3 kg·m/s。"""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    h = 6.626e-34
    p = np.logspace(-28, -2, 400)
    ax.loglog(p, h / p, color=PRIMARY, lw=2.0)
    for pp, txt, off in ((5.4e-24, "电子（100 eV）：$\\lambda$ ≈ 0.12 nm\n与 X 射线波长相当", (10, 16)),
                         (1e-3, "1 g 小球、1 m/s：$\\lambda$ ≈ 6.6e-31 m\n比原子核还小得多，无法观测", (-170, 26))):
        ax.plot([pp], [h / pp], "o", color=SECONDARY, ms=7)
        ax.annotate(txt, xy=(pp, h / pp), xytext=off, textcoords="offset points", fontsize=8.5, color=SECONDARY)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
        axis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("动量 p (kg·m/s)")
    ax.set_ylabel("物质波波长 $\\lambda$ (m)")
    ax.grid(True, which="both", ls="--")
    ax.set_title("动量越大，波长越短：宏观物体的“波”小到看不见", fontsize=10)
    return save(fig, "1.3", "de-broglie-wavelength", output_dir)


def _electron_diffraction(output_dir: Path | None) -> Path:
    """戴维孙-革末实验：54 eV 电子束打镍晶体，在 50° 出现衍射峰。
    取值：E = 54 eV → λ = h/sqrt(2mE) = 0.165 nm；镍表面原子间距 d = 0.215 nm，
    d sin50° = 0.165 nm，与德布罗意波长一致；右图强度曲线为示意。"""
    fig, (ax_s, ax_d) = panel_grid(2, width=4.3, height=3.4)
    ax_s.set_xlim(-0.1, 3.7)
    ax_s.set_ylim(-1.25, 1.55)
    ax_s.axis("off")
    for i in range(7):
        ax_s.plot([0.9 + 0.32 * i], [-0.55], "o", color="#333333", ms=6)
    ax_s.annotate("", xy=(1.45, -0.3), xytext=(0.15, -0.3), arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax_s.text(0.1, -0.12, "电子枪（54 eV）", fontsize=8.5, color=PRIMARY)
    ang = np.deg2rad(50)
    ax_s.annotate("", xy=(1.6 + 1.25 * np.cos(ang), -0.3 + 1.25 * np.sin(ang)), xytext=(1.6, -0.3),
                  arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    th = np.deg2rad(np.linspace(0, 50, 60))
    ax_s.plot(1.6 + 0.6 * np.cos(th), -0.3 + 0.6 * np.sin(th), color="#333333", lw=1.0)
    ax_s.text(2.28, -0.1, "θ", fontsize=11)
    ax_s.add_patch(plt_rect(2.35, 0.55, 0.42, 0.32, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax_s.text(2.56, 1.02, "探测器", ha="center", fontsize=8.5, color=PRIMARY)
    ax_s.annotate("", xy=(1.6, -0.72), xytext=(1.92, -0.72), arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax_s.text(1.76, -0.98, "d = 0.215 nm", ha="center", fontsize=8, color="#333333")
    ax_s.text(1.85, -1.18, "d sin50° = 0.165 nm = $h/\\sqrt{2mE}$", ha="center", fontsize=8, color="#555555")
    ax_s.set_title("电子打到镍晶体上，被晶格“衍射”", fontsize=10)

    th2 = np.linspace(0, 90, 400)
    inten = 0.25 * np.exp(-((th2 - 10) / 7) ** 2) + np.exp(-((th2 - 50) / 7) ** 2) + 0.12 * np.exp(-((th2 - 78) / 6) ** 2)
    ax_d.plot(th2, inten, color=PRIMARY, lw=1.8)
    ax_d.annotate("50°：峰最强\n满足 d sinθ = λ", xy=(50, 1.0), xytext=(8, 0.86), fontsize=8.5, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_d.set_xlim(0, 90)
    ax_d.set_ylim(0, 1.25)
    ax_d.set_xlabel("探测器角度 θ (°)")
    ax_d.set_ylabel("电子计数（任意单位）")
    ax_d.grid(True, ls="--")
    ax_d.set_title("只有特定角度出现强峰：电子有波长", fontsize=10)
    return save(fig, "1.3", "electron-diffraction", output_dir)


def _probability_density(output_dir: Path | None) -> Path:
    """波函数的统计解释：|ψ|² 是概率密度，大量测量（或大量电子）的落点分布与它吻合。
    取值：无限深势阱 n=2：ψ = sqrt(2/a) sin(2πx/a)，a = 1（任意单位）；
    直方图由 3000 次按 |ψ|² 抽样的落点统计（固定随机种子）。"""
    fig, (ax_p, ax_h) = panel_grid(2, width=4.2, height=3.4)
    x = np.linspace(0, 1, 400)
    psi2 = 2 * np.sin(2 * np.pi * x) ** 2
    ax_p.plot(x, psi2, color=PRIMARY, lw=2.0)
    ax_p.fill_between(x, 0, psi2, color=PRIMARY, alpha=0.15, lw=0)
    ax_p.set_xlabel("位置 x")
    ax_p.set_ylabel("$|\\psi|^2$（概率密度）")
    ax_p.set_ylim(0, 2.75)
    ax_p.text(0.5, 2.55, "中间是波节：几乎找不到电子", ha="center", fontsize=8.5, color="#555555")
    ax_p.text(0.25, 2.2, "面积 = 概率", ha="center", fontsize=8.5, color=PRIMARY)
    ax_p.set_title("理论：概率密度曲线", fontsize=10)

    rng = np.random.default_rng(7)
    xs = rng.uniform(0, 1, 30000)
    keep = xs[rng.uniform(0, 1, xs.size) < np.sin(2 * np.pi * xs) ** 2][:3000]
    ax_h.hist(keep, bins=40, density=True, color=SKY, alpha=0.6, edgecolor="white")
    ax_h.plot(x, psi2, color=PRIMARY, lw=1.8)
    ax_h.set_xlabel("位置 x")
    ax_h.set_ylabel("落点频率")
    ax_h.set_ylim(0, 2.75)
    ax_h.set_title("3000 个电子（或 3000 次测量）的落点", fontsize=10)
    ax_h.text(0.5, 2.55, "柱高越来越像曲线：只能谈分布", ha="center", fontsize=8.5, color="#555555")
    return save(fig, "1.3", "probability-density", output_dir)


def _uncertainty_tradeoff(output_dir: Path | None) -> Path:
    """不确定原理的取舍曲线 Δx·Δp ≥ ħ/2：曲线以下是禁止区。
    取值：ħ/2 = 5.27e-35 J·s；原子中电子 Δx = 0.1 nm → Δp ≥ 5.3e-25 kg·m/s → Δv ≥ 5.8e5 m/s；
    1 g 物体 Δx = 1 μm → Δp ≥ 5.3e-29 kg·m/s → Δv ≥ 5.3e-26 m/s。"""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    half = 1.055e-34 / 2
    dx = np.logspace(-11, 0, 400)
    dp = half / dx
    ax.loglog(dx, dp, color=PRIMARY, lw=2.0)
    ax.fill_between(dx, 1e-40, dp, color=SECONDARY, alpha=0.10, lw=0)
    ax.set_ylim(1e-40, 3e-21)
    ax.text(1e-5, 3e-24, "允许区：曲线以上\n（两个不确定度不同时太小）", fontsize=9, color=PRIMARY)
    ax.text(8e-4, 2e-39, "禁止区", fontsize=9, color=SECONDARY)
    for xx, yy, txt, off in (
        (1e-10, half / 1e-10, "原子中电子：$\\Delta x$ = 0.1 nm\n$\\Delta p$ ≥ 5.3e-25，$\\Delta v$ ≥ 5.8e5 m/s", (12, 10)),
        (1e-6, half / 1e-6, "1 g 小球：$\\Delta x$ = 1 μm\n$\\Delta p$ ≥ 5.3e-29，$\\Delta v$ ≥ 5e-26 m/s", (-40, -46)),
    ):
        ax.plot([xx], [yy], "o", color=ORANGE, ms=7)
        ax.annotate(txt, xy=(xx, yy), xytext=off, textcoords="offset points", fontsize=8.5, color=ORANGE)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda v, _: "$10^{%d}$" % int(round(np.log10(v)))))
        axis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("位置不确定度 $\\Delta x$ (m)")
    ax.set_ylabel("动量不确定度 $\\Delta p$ (kg·m/s)")
    ax.grid(True, which="both", ls="--")
    ax.set_title("位置越准，动量越不准：$\\Delta x\\,\\Delta p \\geq \\hbar/2$", fontsize=10)
    return save(fig, "1.3", "uncertainty-tradeoff", output_dir)


def _stationary_eq(output_dir: Path | None) -> Path:
    """定态薛定谔方程：给定势场，只有特定能量的波形能稳定站住（束缚态），
    能量高过势垒则不再束缚（连续谱）。取值：示意，有限深势阱宽 2、深 1.2（任意单位）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=4.0)
    L, V0 = 2.0, 1.2
    x = np.linspace(-3.2, 3.2, 800)
    V = np.where(np.abs(x) < L / 2, 0.0, V0)
    ax.plot(x, V, color="#333333", lw=1.6)
    ax.fill_between(x, 0, V, color=ORANGE, alpha=0.12, lw=0)
    ax.text(-2.75, V0 + 0.12, "势垒 V0", fontsize=8.5, color="#555555")
    amp = 0.2

    def bound(E, fn):
        psi = np.where(np.abs(x) < L / 2, fn(x), 0.0)
        edge = fn(np.array([L / 2]))[0]
        decay = edge * np.exp(-(np.abs(x) - L / 2) / 0.35)
        psi = np.where(x >= L / 2, decay, np.where(x <= -L / 2, decay, psi))
        return E + amp * psi

    for E, fn, lab in ((0.35, lambda t: np.cos(np.pi * t / L), "E1：1 个峰，能站住"),
                       (0.9, lambda t: np.sin(2 * np.pi * t / L), "E2：2 个峰，能站住")):
        ax.axhline(E, color=GREY, ls=":", lw=0.9)
        ax.plot(x, bound(E, fn), color=PRIMARY, lw=1.8)
        ax.text(0, E + amp + 0.06, lab, ha="center", fontsize=8.5, color=PRIMARY)
    E3 = 1.7
    ax.axhline(E3, color=GREY, ls=":", lw=0.9)
    k_in, k_out = np.pi / L * 1.55, np.pi / L * 1.15
    psi3 = np.where(np.abs(x) < L / 2, np.cos(k_in * x), np.cos(k_in * L / 2) * np.cos(k_out * (np.abs(x) - L / 2)))
    ax.plot(x, E3 + amp * psi3, color=SECONDARY, lw=1.8)
    ax.text(0, E3 + amp + 0.06, "E3 > V0：不被束缚，连续谱（任何能量都行）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(1.55, 0), xytext=(1.55, V0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax.text(1.62, V0 / 2, "势阱", fontsize=8.5, color=ORANGE, va="center")
    ax.set_xlim(-3.2, 3.2)
    ax.set_ylim(-0.15, 2.25)
    ax.set_xlabel("位置 x（任意单位）")
    ax.set_ylabel("能量（任意单位）")
    ax.set_yticks([])
    ax.set_title("定态方程在问：给定势场，哪些能量的波形能稳定站住", fontsize=10)
    return save(fig, "1.3", "stationary-eq", output_dir)


def _mosfet_band_bending(output_dir: Path | None) -> Path:
    """MOSFET 的能带弯曲：栅压超过阈值电压后，表面能带下弯、形成反型层；栅氧极薄时电子隧穿。
    取值：示意，禁带 1.12 eV；平带时费米能级在禁带中央 0.56 eV；
    右图表面能带下弯 0.9 eV，使表面导带底低于费米能级（反型）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    x = np.linspace(0, 1.0, 400)
    for ax, bend, title in ((ax1, 0.0, "$V_{GS}=0$：能带平直，表面没有电子沟道"),
                            (ax2, 0.9, "$V_{GS}>V_T$：表面能带下弯，形成反型层")):
        d = bend * np.exp(-x / 0.22)
        ec = 1.0 - d
        ax.plot(x, ec, color=ORANGE, lw=2.0)
        ax.plot(x, ec - 1.12, color=SKY, lw=2.0)
        ax.axhline(0.56, color=SECONDARY, ls="--", lw=1.2)
        ax.axvspan(-0.2, 0, color="#F2F2F2", lw=0)
        ax.text(-0.1, 1.35, "栅氧", ha="center", va="center", fontsize=8.5, color="#555555", rotation=90)
        ax.text(1.03, ec[-1], "$E_c$", va="center", fontsize=9, color="#B37A00")
        ax.text(1.03, ec[-1] - 1.12, "$E_v$", va="center", fontsize=9, color=PRIMARY)
        ax.text(1.03, 0.56, "$E_F$", va="center", fontsize=9, color=SECONDARY)
        if bend > 0:
            for xx in (0.015, 0.035, 0.055, 0.075, 0.095):
                ax.plot([xx], [1.0 - bend * np.exp(-xx / 0.22) - 0.07], "o", color="#333333", ms=5)
            ax.annotate("反型层：表面 $E_c$ 低于 $E_F$，\n电子在此聚集（沟道）", xy=(0.07, 0.2), xytext=(0.3, 0.2),
                        fontsize=8.5, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
            ax.text(0.42, -0.5, "栅氧薄到 1~2 nm：电子直接隧穿 → 栅漏电", ha="center", fontsize=8, color=SECONDARY)
        else:
            ax.text(0.42, -0.5, "阈值电压 $V_T$：刚好形成强反型所需的最小栅压", ha="center", fontsize=8, color="#555555")
        ax.set_xlim(-0.22, 1.18)
        ax.set_ylim(-0.7, 1.75)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=9.5)
    axes_ylabel = fig.axes[0]
    axes_ylabel.set_ylabel("能量 (eV)")
    axes_ylabel.set_xlabel("距氧化物界面的深度 →")
    fig.axes[1].set_xlabel("距氧化物界面的深度 →")
    return save(fig, "1.3", "mosfet-band-bending", output_dir)


def _logic_chain(output_dir: Path | None) -> Path:
    """量子力学发展的内在逻辑链（取自正文 7.1 小节）。"""
    steps = [
        ("s1", "1. 经典物理遇到危机\\n黑体辐射、光电效应、原子稳定性"),
        ("s2", "2. 旧量子论（半经典）\\n普朗克、光量子、玻尔模型"),
        ("s3", "3. 物质波与波粒二象性\\n德布罗意、电子衍射"),
        ("s4", "4. 量子力学的建立\\n矩阵力学、波动力学（两者等价）"),
        ("s5", "5. 量子力学的诠释\\n玻恩概率解释、不确定原理、哥本哈根"),
        ("s6", "6. 相对论量子力学\\n狄拉克方程、反物质"),
        ("s7", "7. 量子场论\\nQED、标准模型"),
        ("s8", "8. 量子力学的应用\\n半导体物理、激光、核磁共振、量子计算"),
    ]
    nodes = [(sid, txt, None) for sid, txt in steps]
    edges = [("s%d" % i, "s%d" % (i + 1)) for i in range(1, len(steps))]
    dot = dot_graph(nodes, edges, rankdir="TB", graph_attrs={"ranksep": "0.28", "nodesep": "0.25"})
    return save_dot(dot, "1.3", "logic-chain", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _infinite_well(output_dir),
        _band_diagram(output_dir),
        _bohr_orbits(output_dir),
        _compton_scattering(output_dir),
        _de_broglie_standing_wave(output_dir),
        _uncertainty_wavepacket(output_dir),
        _tunneling_barrier(output_dir),
        _band_formation(output_dir),
        _fermi_distribution(output_dir),
        _doping_bands(output_dir),
        _pn_junction_bands(output_dir),
        _well_example(output_dir),
        _two_clouds(output_dir),
        _commutator(output_dir),
        _pauli_spin(output_dir),
        _epr_bell(output_dir),
        _quantum_timeline(output_dir),
        _de_broglie_wavelength(output_dir),
        _electron_diffraction(output_dir),
        _probability_density(output_dir),
        _uncertainty_tradeoff(output_dir),
        _stationary_eq(output_dir),
        _mosfet_band_bending(output_dir),
        _logic_chain(output_dir),
    ]
