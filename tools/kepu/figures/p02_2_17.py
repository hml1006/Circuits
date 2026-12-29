"""2.17 传输线：分布参数微元模型与反射/驻波包络。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["2.17"]


def _section(d, x0: float, label: str):
    """画一节 R-L 串联、G-C 并联的分布参数微元。"""
    d += elm.Resistor().at((x0, 2)).right().to((x0 + 0.75, 2)).label("$R\\Delta z$")
    d += elm.Line().at((x0 + 0.75, 2)).to((x0 + 0.98, 2))
    d += elm.Inductor().at((x0 + 0.98, 2)).right().to((x0 + 1.8, 2)).label("$L\\Delta z$")
    d += elm.Dot().at((x0 + 0.75, 2))
    d += elm.Line().at((x0 + 0.75, 2)).down().to((x0 + 0.75, 1.75))
    d += elm.Resistor().at((x0 + 0.75, 1.75)).down().to((x0 + 0.75, 1.1)).label("$G\\Delta z$")
    d += elm.Dot().at((x0 + 0.75, 1.1))
    d += elm.Line().at((x0 + 0.75, 1.1)).to((x0 + 0.75, 0.95))
    d += elm.Capacitor().at((x0 + 0.75, 0.95)).down().to((x0 + 0.75, 0.1)).label("$C\\Delta z$")
    d += elm.Line().at((x0 + 0.75, 0.1)).to((x0 + 0.75, 0))
    d += elm.Dot().at((x0 + 0.9, 0))
    d += elm.Label().at((x0 + 0.9, -0.45)).label(label, color=OKABE_ITO["grey"])


def _model(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)

    d += elm.Dot(open=True).at((0, 2))
    d += elm.Dot(open=True).at((0, 0))
    d += elm.Label().at((-0.15, 2.28)).label("$v(z)$", loc="left")
    d += elm.Label().at((-0.15, -0.28)).label("$i(z)$", loc="left")

    d += elm.Line().at((0, 2)).to((0.35, 2))
    _section(d, 0.35, "第 1 节 $\\Delta z$")
    _section(d, 2.15, "第 2 节 $\\Delta z$")
    d += elm.Line().at((3.95, 2)).to((4.35, 2))
    d += elm.Line().at((0, 0)).to((4.35, 0))

    d += elm.Dot(open=True).at((4.35, 2))
    d += elm.Dot(open=True).at((4.35, 0))
    d += elm.Label().at((4.5, 2.28)).label("$v(z+\\Delta z)$", loc="right")
    d += elm.Label().at((4.5, -0.28)).label("$i(z+\\Delta z)$", loc="right")

    d += elm.Label().at((2.2, 2.75)).label(
        "把线切成无数 $\\Delta z$：串联 R、L，并联 G、C", color=OKABE_ITO["grey"]
    )
    return save_schemdraw(d, "2.17", "tl-distributed-model", output_dir)


def _standing(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    z = np.linspace(0, 2.0, 2000)
    beta = 2 * np.pi

    cases = [
        (0.0, "匹配 $|\\Gamma|=0$，VSWR=1", PRIMARY),
        (1 / 3, "$|\\Gamma|=1/3$，VSWR=2", ACCENT),
        (2 / 3, "$|\\Gamma|=2/3$，VSWR=5", SECONDARY),
        (1.0, "全反射 $|\\Gamma|=1$", OKABE_ITO["grey"]),
    ]

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for gamma, label, color in cases:
        envelope = np.abs(1 + gamma * np.exp(-1j * 2 * beta * z))
        ax.plot(z, envelope, color=color, label=label)

    ax.axhline(1, color=OKABE_ITO["black"], linewidth=0.8, linestyle=":")
    ax.annotate(
        "波腹：入射与反射同相",
        xy=(0.5, 2.0),
        xytext=(0.58, 2.22),
        fontsize=8.5,
        color=OKABE_ITO["grey"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.annotate(
        "波节：两者反相抵消",
        xy=(0.25, 0.0),
        xytext=(0.3, 0.45),
        fontsize=8.5,
        color=OKABE_ITO["grey"],
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=0.9),
    )
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2.35)
    ax.set_xlabel("沿线位置 $z/\\lambda$")
    ax.set_ylabel("归一化电压幅值 $|V(z)|/|V^+|$")
    ax.set_title("反射越强，驻波起伏越大；匹配时沿线平坦")
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0])
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper right", framealpha=0.9)

    fig.tight_layout()
    return save_svg(fig, "2.17", "tl-standing-wave", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.17）：按图解清单补图与公式配图
# ---------------------------------------------------------------------------

from primitives import (
    GREEN,
    GREY,
    ORANGE,
    SKY,
    arrow,
    circuit,
    panel_grid,
    plt_rect,
    point,
    save,
)


def _lambda10_boundary(output_dir: Path | None) -> Path:
    """2.1 何时必须使用传输线模型：频率-长度平面上的 lambda/10 边界（FR-4，v=1.5e8 m/s）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    f = np.logspace(7, 10, 400)
    lam_cm = 1.5e8 / f * 100
    bound = lam_cm / 10
    ax.loglog(f, bound, color=PRIMARY, lw=2.2, label="边界 $l=\\lambda/10$")
    ax.loglog(f, lam_cm, color=GREY, lw=1.2, ls="--", label="一个波长 $l=\\lambda$")
    ax.fill_between(f, 0.1, bound, color=SKY, alpha=0.18, lw=0)
    ax.fill_between(f, bound, 1e3, color=ORANGE, alpha=0.15, lw=0)
    ax.text(1.6e7, 0.22, "集总参数区：$l<\\lambda/10$\n导线当等电位，处处一样", fontsize=8.8, color="#1f5f8b")
    ax.text(1.3e9, 220, "传输线区：$l\\geq\\lambda/10$\n沿线幅值、相位都不同", fontsize=8.8, color="#9a5b00", va="top")
    for fx, lx, txt, dx, dy in (
        (1e9, 1.5, "1 GHz $\\to$ 1.5 cm", 10, 10),
        (1e8, 15, "100 MHz $\\to$ 15 cm", 10, 10),
    ):
        ax.plot([fx], [lx], "o", color=SECONDARY, ms=6)
        ax.annotate(txt, xy=(fx, lx), xytext=(dx, dy), textcoords="offset points", fontsize=9, color=SECONDARY)
    ax.set_xlim(1e7, 1e10)
    ax.set_ylim(0.1, 1e3)
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("走线长度 $l$ (cm)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", framealpha=0.92, fontsize=8.5)
    ax.set_title("FR-4 上 $v\\approx1.5\\times10^8$ m/s：落在边界线上方就要用传输线模型", fontsize=10.5)
    return save(fig, "2.17", "tl-lambda10-boundary", output_dir)


def _lumped_vs_distributed(output_dir: Path | None) -> Path:
    """2.2 集总假设（处处等电位）与分布参数（沿线幅相变化）的对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)
    z1 = np.linspace(0, 0.1, 300)
    ax1.plot(z1, np.cos(2 * np.pi * z1), color=PRIMARY, lw=2.2, label="实际电压 $\\cos(2\\pi z/\\lambda)$")
    ax1.axhline(1, color=GREY, ls="--", lw=1.3, label="集总假设：处处相等")
    ax1.plot([0.1], [np.cos(2 * np.pi * 0.1)], "o", color=SECONDARY, ms=6)
    ax1.annotate("末端低 19%\n相位滞后 36°", xy=(0.1, np.cos(2 * np.pi * 0.1)), xytext=(-92, -38),
                 textcoords="offset points", fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 0.1)
    ax1.set_ylim(0.55, 1.15)
    ax1.set_xlabel("沿线位置 $z/\\lambda$")
    ax1.set_ylabel("瞬时电压（归一化）")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    ax1.set_title("长度 $l=\\lambda/10$：略有差别", fontsize=10)

    z2 = np.linspace(0, 0.5, 400)
    ax2.plot(z2, np.cos(2 * np.pi * z2), color=PRIMARY, lw=2.2)
    ax2.axhline(1, color=GREY, ls="--", lw=1.3)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.plot([0.5], [-1.0], "o", color=SECONDARY, ms=6)
    ax2.text(0.03, -0.88, "末端 = -1：\n与首端完全反相", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 0.5)
    ax2.set_ylim(-1.3, 1.3)
    ax2.set_xlabel("沿线位置 $z/\\lambda$")
    ax2.grid(True, ls="--")
    ax2.set_title("长度 $l=\\lambda/2$：末端已反相", fontsize=10)
    return save(fig, "2.17", "tl-lumped-vs-distributed", output_dir)


def _derivation_flow(output_dir: Path | None) -> Path:
    """4 电报方程到波动方程：四步推导路线（清单第 6 条的总览）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.6)
    boxes = [
        (0.03, 0.58, 0.44, 0.34, "#EAF2F8", PRIMARY,
         "① 把线切成微元 $\\Delta z$\n每节串 $R\\Delta z$、$L\\Delta z$\n并 $G\\Delta z$、$C\\Delta z$"),
        (0.53, 0.58, 0.44, 0.34, "#FFF4E0", ORANGE,
         "② 列 KVL、KCL，除以 $\\Delta z$ 令 $\\Delta z\\to0$\n$\\partial v/\\partial z=-Ri-L\\,\\partial i/\\partial t$\n$\\partial i/\\partial z=-Gv-C\\,\\partial v/\\partial t$"),
        (0.53, 0.06, 0.44, 0.34, "#E8F5EE", GREEN,
         "③ 换相量 $\\partial/\\partial t\\to j\\omega$，\n再对 $z$ 求导并互代消元\n$d^2V/dz^2=\\gamma^2V$"),
        (0.03, 0.06, 0.44, 0.34, "#F4F4F4", GREY,
         "④ 解：入射波 + 反射波\n$V=V^+e^{-\\gamma z}+V^-e^{+\\gamma z}$\n$\\gamma=\\alpha+j\\beta$，$Z_0$ 由 $L$、$C$ 定"),
    ]
    for x, y, w, h, fc, ec, txt in boxes:
        ax.add_patch(plt_rect(x, y, w, h, facecolor=fc, edgecolor=ec, lw=1.4))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8.6)
    arrow(ax, (0.475, 0.75), (0.525, 0.75), color="#333333", lw=1.6)
    arrow(ax, (0.75, 0.57), (0.75, 0.41), color="#333333", lw=1.6)
    arrow(ax, (0.525, 0.23), (0.475, 0.23), color="#333333", lw=1.6)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("从一节微元到波动方程：四步推导路线", fontsize=11)
    return save(fig, "2.17", "tl-derivation-flow", output_dir)


def _telegrapher_element(output_dir: Path | None) -> Path:
    """4.1 电报方程：一个 Δz 微元上的 KVL 回路与 KCL 节点（清单第 6 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.3, width_ratios=[1.35, 1.0])

    def elem(d):
        d += elm.Dot(open=True).at((0, 2))
        d += elm.Dot(open=True).at((0, 0))
        d += elm.Label().at((-0.08, 2.3)).label("$v(z)$", loc="left")
        d += elm.Label().at((-0.08, -0.3)).label("$i(z)$", loc="left")
        d += elm.Line().at((0, 2)).to((0.4, 2))
        d += elm.Resistor().at((0.4, 2)).right().to((1.3, 2)).label("$R\\Delta z$")
        d += elm.Line().at((1.3, 2)).to((1.5, 2))
        d += elm.Inductor().at((1.5, 2)).right().to((2.3, 2)).label("$L\\Delta z$")
        d += elm.Dot(radius=0.05).at((2.8, 2))
        d += elm.Line().at((2.3, 2)).to((2.45, 2))
        d += elm.Resistor().at((2.45, 2)).down().to((2.45, 0.9))
        d += elm.Label().at((2.05, 1.35)).label("$G\\Delta z$")
        d += elm.Line().at((2.45, 2)).to((3.15, 2))
        d += elm.Capacitor().at((3.15, 2)).down().to((3.15, 0.9))
        d += elm.Label().at((3.52, 1.35)).label("$C\\Delta z$")
        d += elm.Line().at((2.45, 0.9)).down().to((2.45, 0.35))
        d += elm.Line().at((3.15, 0.9)).down().to((3.15, 0.35))
        d += elm.Line().at((2.45, 0.35)).to((3.15, 0.35))
        d += elm.Line().at((2.8, 0.35)).down().to((2.8, 0))
        d += elm.Line().at((2.8, 2)).to((3.7, 2))
        d += elm.Line().at((0, 0)).to((3.7, 0))
        d += elm.Dot(open=True).at((3.7, 2))
        d += elm.Dot(open=True).at((3.7, 0))
        d += elm.Label().at((3.78, 2.3)).label("$v(z+\\Delta z)$", loc="left")
        d += elm.Label().at((3.78, -0.3)).label("$i(z+\\Delta z)$", loc="left")

    circuit(ax1, elem, fontsize=10)
    ax1.text(0.55, 1.35, "① KVL 回路", fontsize=9.5, color=SECONDARY)
    ax1.annotate("② KCL 节点", xy=(2.8, 2.1), xytext=(2.5, 2.62), fontsize=9.5, color=SECONDARY, ha="center",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_title("一节 $\\Delta z$ 微元：① 左回路列 KVL，② 上方节点列 KCL", fontsize=10)

    lines = [
        (0.95, "① 左回路 KVL", 9.5, SECONDARY),
        (0.82, "$v(z)-R\\Delta z\\,i-L\\Delta z\\,\\frac{\\partial i}{\\partial t}=v(z+\\Delta z)$", 9.0, "#222222"),
        (0.69, "$\\div\\Delta z$，$\\Delta z\\to0$：$\\frac{\\partial v}{\\partial z}=-Ri-L\\frac{\\partial i}{\\partial t}$", 9.0, "#222222"),
        (0.46, "② 节点 KCL", 9.5, SECONDARY),
        (0.33, "$i(z)-i(z+\\Delta z)=G\\Delta z\\,v+C\\Delta z\\,\\frac{\\partial v}{\\partial t}$", 9.0, "#222222"),
        (0.20, "$\\div\\Delta z$，$\\Delta z\\to0$：$\\frac{\\partial i}{\\partial z}=-Gv-C\\frac{\\partial v}{\\partial t}$", 9.0, "#222222"),
    ]
    for y, txt, fs, color in lines:
        ax2.text(0.02, y, txt, fontsize=fs, color=color, va="center")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0.05, 1.05)
    ax2.axis("off")
    ax2.set_title("除以 $\\Delta z$、令 $\\Delta z\\to0$：得到电报方程", fontsize=10)
    return save(fig, "2.17", "tl-telegrapher-element", output_dir)


def _gamma_attenuation(output_dir: Path | None) -> Path:
    """5.1 传播常数 gamma = alpha + j beta：幅度按 e^{-alpha z} 衰减、相位按 beta z 滞后。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    z = np.linspace(0, 4, 900)
    alpha = 0.25
    beta = 2 * np.pi
    ax.plot(z, np.exp(-alpha * z) * np.cos(beta * z), color=PRIMARY, lw=1.6,
            label="瞬时波形 $e^{-\\alpha z}\\cos(\\omega t-\\beta z)$")
    ax.plot(z, np.exp(-alpha * z), color=SECONDARY, ls="--", lw=1.3, label="包络 $e^{-\\alpha z}$")
    ax.plot(z, -np.exp(-alpha * z), color=SECONDARY, ls="--", lw=1.3)
    ax.annotate("", xy=(1.0, 1.1), xytext=(0.0, 1.1),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(0.5, 1.15, "$\\lambda=2\\pi/\\beta=1$ m", ha="center", fontsize=9, color="#333333")
    ax.text(0.02, 0.05, "虚线是包络 $e^{-\\alpha z}$：$\\alpha=0.25$ Np/m，走 4 m 只剩 37%",
            transform=ax.transAxes, fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 4)
    ax.set_ylim(-1.25, 1.45)
    ax.set_xlabel("沿线位置 $z$ (m)")
    ax.set_ylabel("归一化电压")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax.set_title("$\\gamma=\\alpha+j\\beta$：$\\alpha$ 让幅度缩小，$\\beta$ 让相位滞后", fontsize=10.5)
    return save(fig, "2.17", "tl-gamma-attenuation", output_dir)


def _z0_frequency(output_dir: Path | None) -> Path:
    """5.2 特征阻抗随频率：低频趋于 sqrt(R/G)，高频趋于 sqrt(L/C)（与频率、线长无关）。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    R, L, G, C = 4.0, 250e-9, 1e-3, 100e-12
    f = np.logspace(5, 10, 700)
    w = 2 * np.pi * f
    z0 = np.sqrt((R + 1j * w * L) / (G + 1j * w * C))
    ax.semilogx(f, np.abs(z0), color=PRIMARY, lw=2.2, label="$|Z_0|$")
    ax.axhline(np.sqrt(L / C), color=GREEN, ls="--", lw=1.3, label="高频极限 $\\sqrt{L/C}=50\\,\\Omega$")
    ax.axhline(np.sqrt(R / G), color=SECONDARY, ls=":", lw=1.3, label="低频极限 $\\sqrt{R/G}=63\\,\\Omega$")
    point(ax, 1e10, np.abs(z0[-1]), "高频趋于 $\\sqrt{L/C}=50\\,\\Omega$：与频率、线长无关", dx=-218, dy=14,
          color=GREEN, fontsize=8.5)
    point(ax, 1e5, np.abs(z0[0]), "", dx=0, dy=0, color=SECONDARY, arrow=False)
    ax.text(1.3e5, 64.9, "低频极限 $\\sqrt{R/G}=63\\,\\Omega$", fontsize=8.5, color=SECONDARY)
    ax.annotate("约 2 MHz 转折：\n$R=\\omega L$、$G=\\omega C$", xy=(2e6, 56.3), xytext=(6e6, 63.2),
                fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.text(0.02, 0.93, "取 $R=4\\,\\Omega$/m，$L=250$ nH/m，$G=1$ mS/m，$C=100$ pF/m（典型 FR-4 量级）",
            transform=ax.transAxes, fontsize=8, color="#555555", va="top")
    ax.set_xlim(1e5, 1e10)
    ax.set_ylim(44, 70)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("特征阻抗模 $|Z_0|$ ($\\Omega$)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", framealpha=0.9, fontsize=8.5)
    ax.set_title("特征阻抗由 $L$、$C$ 决定：高频段基本不随频率变化", fontsize=10.5)
    return save(fig, "2.17", "tl-z0-frequency", output_dir)


def _phase_velocity(output_dir: Path | None) -> Path:
    """5.3 相速度与波长：等相位面在 Δt 内右移 vp·Δt；λ = vp/f。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.5)
    lam = 1.0
    vp = 2.0e8
    dt = 2.0e-9
    z = np.linspace(0, 2.5, 900)
    ax.plot(z, np.cos(2 * np.pi * (z - vp * 0.0) / lam), color=PRIMARY, lw=1.8, label="$t=0$")
    ax.plot(z, np.cos(2 * np.pi * (z - vp * dt) / lam), color=SECONDARY, lw=1.8, ls="--",
            label="$t=\\Delta t=2$ ns 后")
    ax.annotate("", xy=(0.4, 1.12), xytext=(0.0, 1.12),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.text(0.45, 1.06, "等相位面右移 $v_p\\Delta t=0.4$ m", ha="left", fontsize=8.8, color="#9a5b00")
    ax.annotate("", xy=(1.0, 1.42), xytext=(0.0, 1.42),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(0.5, 1.47, "$\\lambda=1$ m", ha="center", fontsize=9, color="#333333")
    ax.text(0.02, -1.47, "$f=v_p/\\lambda=200$ MHz，$v_p=\\omega/\\beta=2\\times10^8$ m/s",
            fontsize=8.8, color="#333333")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0, 2.5)
    ax.set_ylim(-1.62, 1.72)
    ax.set_xlabel("沿线位置 $z$ (m)")
    ax.set_ylabel("瞬时电压（归一化）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax.set_title("相速度就是等相位面前进的速度：同样波形整体右移 $v_p\\Delta t$", fontsize=10.5)
    return save(fig, "2.17", "tl-phase-velocity", output_dir)


def _lossless_region(output_dir: Path | None) -> Path:
    """6.1 无损近似：R/(omega L) 与 G/(omega C) 都远小于 1 的高频段。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.6)
    R, L, G, C = 4.0, 250e-9, 1e-3, 100e-12
    f = np.logspace(5, 10, 500)
    w = 2 * np.pi * f
    rl = R / (w * L)
    gc = G / (w * C)
    ax.loglog(f, rl, color=PRIMARY, lw=2.0, label="$R/(\\omega L)$：串联损耗 / 感抗")
    ax.loglog(f, gc, color=SECONDARY, lw=2.0, label="$G/(\\omega C)$：并联损耗 / 容抗")
    ax.axhline(1.0, color=GREY, ls="--", lw=1.2)
    ax.text(4.5e7, 1.3, "比值 = 1：损耗与储能相当，不能忽略", fontsize=8.5, color="#555555")
    ax.axhline(0.1, color=GREEN, ls=":", lw=1.2)
    ax.text(1.3e5, 0.125, "比值 = 0.1：损耗小一个数量级", fontsize=8.5, color=GREEN)
    ax.axvspan(2.6e7, 1e10, color=GREEN, alpha=0.08, lw=0)
    ax.text(2.8e7, 16, "高频段（约 30 MHz 以上）：两条线都 < 0.1\n$R\\ll\\omega L$、$G\\ll\\omega C$ $\\to$ 无损线近似（$\\alpha\\approx0$）",
            fontsize=8.8, color="#1a6b4f", va="top")
    ax.axvline(2.6e7, color=GREY, ls="--", lw=1.0)
    ax.text(2.2e7, 4.5, "约 26 MHz", fontsize=8.5, color="#555555", ha="right")
    ax.set_xlim(1e5, 1e10)
    ax.set_ylim(1e-4, 20)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("损耗项 / 储能项")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("频率够高时 $R\\ll\\omega L$、$G\\ll\\omega C$，才可用无损传输线", fontsize=10.5)
    return save(fig, "2.17", "tl-lossless-region", output_dir)


def _incident_reflected(output_dir: Path | None) -> Path:
    """6.2 入射波与反射波在三个时刻的瞬时波形，叠加后形成驻波（清单第 3 条）。"""
    fig, axes = panel_grid(3, ncols=1, width=6.8, height=1.95)
    d = np.linspace(0, 1.5, 900)
    gamma = 0.5
    for k, (ax, wt, tname) in enumerate(zip(axes, (0.0, np.pi / 2, np.pi), ("$t=0$", "$t=T/4$", "$t=T/2$"))):
        inc = np.cos(wt + 2 * np.pi * d)
        ref = gamma * np.cos(wt - 2 * np.pi * d)
        ax.plot(d, inc, color=PRIMARY, lw=1.3, label="入射波（朝负载，向左）")
        ax.plot(d, ref, color=ORANGE, lw=1.3, label="反射波（离负载，向右）")
        ax.plot(d, inc + ref, color="#000000", lw=2.1, label="叠加 = 驻波")
        ax.axvline(0.25, color=GREY, ls=":", lw=1.0)
        ax.text(0.012, 1.85, tname, fontsize=9.5, color="#333333")
        ax.set_xlim(0, 1.5)
        ax.set_ylim(-1.95, 2.65)
        ax.set_yticks([-1.5, 0, 1.5])
        ax.grid(True, ls="--")
        if k == 0:
            ax.text(0.03, 2.32, "d=0 负载端：波腹", fontsize=8.2, color="#555555")
            ax.text(0.37, 2.32, "d=λ/4：波节", fontsize=8.2, color="#555555")
            ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=8,
                      frameon=False, handlelength=1.4, columnspacing=1.2)
        if k == 2:
            ax.set_xlabel("距负载的距离 $d/\\lambda$（0 为负载端）")
    fig.suptitle("入射波与反射波反向行走，叠加后每 $T/2$ 反相一次，包络固定不动", fontsize=11)
    return save(fig, "2.17", "tl-incident-reflected", output_dir)


def _reflection_coeff(output_dir: Path | None) -> Path:
    """7.1 反射系数：纯电阻负载的 Gamma 落在实轴上，圆内无源、圆上全反射。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.9)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=GREY, lw=1.2, ls="--")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    pts = [
        (-1.0, "短路 $-1$", -1.0, 0.24),
        (0.0, "匹配 $0$", 0.0, -0.26),
        (1.0, "开路 $+1$", 1.0, 0.24),
        (1 / 3, "$+1/3$", 1 / 3, -0.24),
        (-1 / 3, "$-1/3$", -1 / 3, 0.24),
    ]
    for g, lab, lx, ly in pts:
        if g != 0:
            ax.annotate("", xy=(g, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
        ax.plot([g], [0], "o", color=SECONDARY, ms=7)
        ax.text(lx, ly, lab, fontsize=8.5, color=SECONDARY, ha="center")
    ax.text(1.42, 0.82, "纯电阻负载：$\\Gamma$ 是实数", fontsize=9.5, color="#333333")
    rows = [
        ("短路 $Z_L=0$", "$\\Gamma=-1$（反相全反射）"),
        ("匹配 $Z_L=Z_0$", "$\\Gamma=0$（无反射）"),
        ("开路 $Z_L\\to\\infty$", "$\\Gamma=+1$（同相全反射）"),
        ("$Z_L=2Z_0$", "$\\Gamma=+1/3$"),
        ("$Z_L=0.5Z_0$", "$\\Gamma=-1/3$"),
    ]
    for i, (a, b) in enumerate(rows):
        ax.text(1.42, 0.52 - i * 0.25, a + " $\\to$ " + b, fontsize=8.3, color="#333333", va="center")
    ax.text(1.42, -0.82, "圆内 $|\\Gamma|<1$：无源负载\n圆上 $|\\Gamma|=1$：全反射\n右半轴：$Z_L>Z_0$（同相）\n左半轴：$Z_L<Z_0$（反相）",
            fontsize=8.3, color="#555555", va="center")
    ax.set_xlim(-1.35, 3.0)
    ax.set_ylim(-1.45, 1.25)
    ax.set_aspect("equal")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    ax.set_title("反射系数平面：匹配落在圆心，短路/开路落在圆的两端", fontsize=10.5)
    return save(fig, "2.17", "tl-reflection-coeff", output_dir)


def _input_impedance(output_dir: Path | None) -> Path:
    """7.2 输入阻抗随长度：短路线 jZ0 tan(beta d) 与开路线 -jZ0 cot(beta d) 的周期曲线（清单第 2 条）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    x = np.linspace(0.001, 1.499, 4000)
    with np.errstate(divide="ignore", invalid="ignore"):
        short = np.tan(2 * np.pi * x)
        open_ = -1.0 / np.tan(2 * np.pi * x)
    ax.plot(x, short, color=PRIMARY, lw=1.8, label="短路线：$Z_{in}/Z_0=j\\tan\\beta d$")
    ax.plot(x, open_, color=SECONDARY, lw=1.8, label="开路线：$Z_{in}/Z_0=-j\\cot\\beta d$")
    ax.axhline(0, color=GREY, lw=0.8)
    for k in range(1, 6):
        ax.axvline(0.25 * k, color=GREY, ls=":", lw=0.9)
    ax.plot([0.25], [0.0], "o", color=SECONDARY, ms=6)
    box = dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.88)
    ax.annotate("$d=\\lambda/4$：开路线短路（0），\n短路线开路（无穷）", xy=(0.25, 0.0), xytext=(0.31, 1.85),
                fontsize=8.5, color="#333333", bbox=box,
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.annotate("每 $\\lambda/2$ 重复一次\n（$d=\\lambda/2$ 回到 $d=0$ 的状态）", xy=(0.5, 0.0), xytext=(0.56, -2.55),
                fontsize=8.5, color="#555555", bbox=box,
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.annotate("$d=0$：短路线短路（0）", xy=(0.0, 0.0), xytext=(0.03, -1.6), fontsize=8.5, color="#555555", bbox=box,
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.set_xlim(0, 1.5)
    ax.set_ylim(-3.3, 3.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5])
    ax.set_xlabel("距负载的距离 $d/\\lambda$")
    ax.set_ylabel("归一化输入电抗 $X_{in}/Z_0$\n（上：感性，下：容性）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax.set_title("短路与开路线的输入电抗互补：在 $\\lambda/4$ 互换、每 $\\lambda/2$ 重复", fontsize=10.5)
    return save(fig, "2.17", "tl-input-impedance", output_dir)


def _termination_standing(output_dir: Path | None) -> Path:
    """8 三种终端的沿线电压幅值：短路末端波节、开路末端波腹、匹配处处相等（清单第 1 条）。"""
    fig, axes = panel_grid(3, width=3.2, height=3.3)
    d = np.linspace(0, 1.0, 900)
    cases = [
        ("短路：末端是波节", np.abs(1 - np.exp(-1j * 4 * np.pi * d)), "$\\Gamma_L=-1$，VSWR $\\to\\infty$", SECONDARY),
        ("开路：末端是波腹", np.abs(1 + np.exp(-1j * 4 * np.pi * d)), "$\\Gamma_L=+1$，VSWR $\\to\\infty$", GREEN),
        ("匹配：处处相等", np.ones_like(d), "$\\Gamma_L=0$，VSWR = 1", PRIMARY),
    ]
    for k, (ax, (title, env, note, color)) in enumerate(zip(axes, cases)):
        ax.plot(d, env, color=color, lw=2.0)
        ax.axhline(1, color=GREY, ls="--", lw=1.0)
        ax.plot([0], [env[0]], "o", color="#000000", ms=5)
        ax.annotate("末端 $d=0$", xy=(0, env[0]), xytext=(10, 16 if env[0] < 1.5 else -18),
                    textcoords="offset points", fontsize=8.5, color="#333333")
        ax.text(0.04, 2.88, note, fontsize=8.8, color=color)
        ax.set_xlim(0, 1.0)
        ax.set_ylim(0, 3.1)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_xlabel("$d/\\lambda$（0 为负载端）")
        if k == 0:
            ax.set_ylabel("$|V(d)|/|V^+|$")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=10)
    fig.suptitle("三种终端的沿线电压幅值：短路末端为 0、开路末端最大、匹配处处为 1", fontsize=11)
    return save(fig, "2.17", "tl-termination-standing", output_dir)


def _quarter_wave(output_dir: Path | None) -> Path:
    """8.4 四分之一波长变换器：主传输线 - lambda/4 段 Z_T - 负载（清单第 5 条）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.1, width_ratios=[1.2, 1.0])

    # 左：结构示意，两条导轨代表传输线
    y_top, y_bot = 0.62, 0.38
    ax1.plot([0.06, 0.34], [y_top, y_top], color=PRIMARY, lw=2.4)
    ax1.plot([0.06, 0.34], [y_bot, y_bot], color=PRIMARY, lw=2.4)
    ax1.plot([0.34, 0.72], [y_top, y_top], color=ORANGE, lw=3.0)
    ax1.plot([0.34, 0.72], [y_bot, y_bot], color=ORANGE, lw=3.0)
    ax1.add_patch(plt_rect(0.72, y_bot, 0.06, y_top - y_bot, facecolor="#F4F4F4", edgecolor=SECONDARY, lw=1.6))
    ax1.plot([0.75, 0.75], [y_bot, y_top], color=SECONDARY, lw=1.0)
    ax1.text(0.18, 0.78, "主传输线\n$Z_0=50\\,\\Omega$", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(0.53, 0.78, "$\\lambda/4$ 变换段\n$Z_T=\\sqrt{Z_0Z_L}$", ha="center", fontsize=9, color="#9a5b00")
    ax1.text(0.75, 0.26, "负载 $Z_L$", ha="center", fontsize=9, color=SECONDARY)
    ax1.annotate("", xy=(0.05, 0.5), xytext=(-0.02, 0.5), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.6))
    ax1.text(0.47, 0.24, "$d=\\lambda/4$，$\\beta d=\\pi/2$", ha="center", fontsize=8.8, color="#333333")
    ax1.text(0.02, 0.08, "从左边看进去：$Z_{in}=Z_T^2/Z_L$", fontsize=9, color="#333333")
    ax1.set_xlim(-0.05, 0.85)
    ax1.set_ylim(0.02, 0.98)
    ax1.axis("off")
    ax1.set_title("把 $\\lambda/4$ 段插在主线与负载之间", fontsize=10)

    lines = [
        (0.92, "当 $d=\\lambda/4$（$\\beta d=\\pi/2$）时 $\\tan\\beta d\\to\\infty$：", 9.0, "#222222"),
        (0.74, "$Z_{in}=Z_0\\frac{Z_L+jZ_0\\tan\\beta d}{Z_0+jZ_L\\tan\\beta d}\\to\\frac{Z_0^2}{Z_L}$", 9.5, PRIMARY),
        (0.50, "取 $Z_T=\\sqrt{Z_0Z_L}$，就把 $Z_L$ 变成 $Z_0$：", 9.0, "#222222"),
        (0.34, "$Z_{in}=\\frac{Z_T^2}{Z_L}=\\frac{Z_0Z_L}{Z_L}=Z_0$", 9.5, GREEN),
        (0.14, "例：$Z_0=50\\,\\Omega$，$Z_L=100\\,\\Omega$ $\\to$ $Z_T=70.7\\,\\Omega$", 9.0, "#333333"),
    ]
    for y, txt, fs, color in lines:
        ax2.text(0.02, y, txt, fontsize=fs, color=color, va="center")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0.02, 1.0)
    ax2.axis("off")
    ax2.set_title("$\\lambda/4$ 段把阻抗按 $Z_T^2$ 倒过去", fontsize=10)
    return save(fig, "2.17", "tl-quarter-wave", output_dir)


def _quarter_wave_example(output_dir: Path | None) -> Path:
    """算一遍：1 GHz、Z_L=100 Ω 的 λ/4 匹配（Z_T=70.7 Ω，d=5 cm）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.3, width_ratios=[1.0, 1.1])
    lines = [
        (0.92, "已知：$Z_0=50\\,\\Omega$，$Z_L=100\\,\\Omega$", 9.0, "#222222"),
        (0.81, "$f=1$ GHz，$v=2\\times10^8$ m/s", 9.0, "#222222"),
        (0.64, "① $Z_T=\\sqrt{50\\times100}=70.7\\,\\Omega$", 9.2, PRIMARY),
        (0.50, "② $\\lambda=v/f=0.2$ m = 20 cm", 9.2, PRIMARY),
        (0.36, "③ $d=\\lambda/4=5$ cm", 9.2, PRIMARY),
        (0.18, "检查：$Z_T^2/Z_L=70.7^2/100$", 9.0, GREEN),
        (0.07, "$\\approx 50\\,\\Omega$，与主传输线匹配", 9.0, GREEN),
    ]
    for y, txt, fs, color in lines:
        ax1.text(0.02, y, txt, fontsize=fs, color=color, va="center")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0.0, 1.0)
    ax1.axis("off")
    ax1.set_title("代入：三步各算一次", fontsize=10)

    zt, zl = 70.7, 100.0
    x = np.linspace(0.0, 0.25, 500)
    tan = np.tan(2 * np.pi * x)
    zin = zt * (zl + 1j * zt * tan) / (zt + 1j * zl * tan)
    ax2.plot(x, np.abs(zin), color=PRIMARY, lw=2.0, label="$|Z_{in}|$")
    ax2.axhline(50, color=GREY, ls="--", lw=1.2)
    ax2.text(0.006, 52.5, "主传输线 50 $\\Omega$：匹配", fontsize=8.5, color="#555555")
    for xx, lab, dx, dy, ha in ((0.0, "$d=0$：100 $\\Omega$", 8, 10, "left"),
                                (0.125, "$\\lambda/8$：70.7 $\\Omega$", 8, 6, "left"),
                                (0.25, "$\\lambda/4$：50 $\\Omega$", -6, 12, "right")):
        yy = np.abs(zin[np.argmin(np.abs(x - xx))])
        ax2.plot([xx], [yy], "o", color=SECONDARY, ms=6)
        ax2.annotate(lab, xy=(xx, yy), xytext=(dx, dy), textcoords="offset points", fontsize=8.5,
                     color=SECONDARY, ha=ha)
    ax2.set_xlim(-0.005, 0.27)
    ax2.set_ylim(40, 114)
    ax2.set_xticks([0, 0.125, 0.25])
    ax2.set_xticklabels(["0", "$\\lambda/8$", "$\\lambda/4$"])
    ax2.set_xlabel("距负载 $d$")
    ax2.set_ylabel("$|Z_{in}|$ ($\\Omega$)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax2.set_title("看进去的阻抗从 100 $\\Omega$ 降到 50 $\\Omega$", fontsize=10)
    return save(fig, "2.17", "tl-quarter-wave-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _model(output_dir),
        _standing(output_dir),
        _lambda10_boundary(output_dir),
        _lumped_vs_distributed(output_dir),
        _derivation_flow(output_dir),
        _telegrapher_element(output_dir),
        _gamma_attenuation(output_dir),
        _z0_frequency(output_dir),
        _phase_velocity(output_dir),
        _lossless_region(output_dir),
        _incident_reflected(output_dir),
        _reflection_coeff(output_dir),
        _input_impedance(output_dir),
        _termination_standing(output_dir),
        _quarter_wave(output_dir),
        _quarter_wave_example(output_dir),
    ]
