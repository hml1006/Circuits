"""2.1 半导体物理基础：能带与掺杂、PN 结耗尽层、载流子随温度。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.1"]


def _bands(ax):
    """三种半导体的能带、费米能级与杂质能级。"""
    columns = [
        ("本征", 0.75, None),
        ("N 型", 1.16, "donor"),
        ("P 型", 0.34, "acceptor"),
    ]
    for i, (name, ef, dopant) in enumerate(columns):
        cx = 0.55 + i * 1.05
        ax.add_patch(
            Rectangle((cx - 0.30, 0.28), 0.60, 0.92, facecolor="#EAF2F8",
                      edgecolor="none", zorder=1)
        )
        ax.plot([cx - 0.30, cx + 0.30], [0.28, 0.28], color=PRIMARY, lw=2.0)
        ax.plot([cx - 0.30, cx + 0.30], [1.20, 1.20], color=PRIMARY, lw=2.0)
        ax.plot([cx - 0.34, cx + 0.34], [ef, ef], color=SECONDARY, lw=1.2, ls="--")
        ax.text(cx + 0.36, ef, "$E_F$", color=SECONDARY, va="center", fontsize=9)

        if dopant == "donor":
            ax.plot([cx - 0.14, cx + 0.14], [1.06, 1.06], color=ACCENT, lw=1.4)
            ax.text(cx + 0.16, 1.06, "施主", color=ACCENT, va="center", fontsize=8.5)
        elif dopant == "acceptor":
            ax.plot([cx - 0.14, cx + 0.14], [0.42, 0.42], color=ACCENT, lw=1.4)
            ax.text(cx + 0.16, 0.42, "受主", color=ACCENT, va="center", fontsize=8.5)

        ax.text(cx, 0.10, name, ha="center", fontsize=10)

    ax.annotate("", xy=(0.12, 1.20), xytext=(0.12, 0.28),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.0))
    ax.text(0.16, 0.74, "$E_g$≈1.12 eV", rotation=90, va="center",
            color=OKABE_ITO["grey"], fontsize=8.5)
    ax.text(0.13, 1.26, "$E_c$", color=PRIMARY, fontsize=9)
    ax.text(0.13, 0.21, "$E_v$", color=PRIMARY, fontsize=9)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 1.45)
    ax.axis("off")
    ax.set_title("(a) 掺杂把费米能级推向导带或价带", fontsize=10)


def _pn_junction(ax):
    """PN 结空间电荷区、扩散与漂移。"""
    ax.add_patch(Rectangle((0.08, 0.22), 0.60, 0.66, facecolor="#FCE9D6",
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.68, 0.22), 0.44, 0.66, facecolor="#E3F1E9",
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.52, 0.22), 0.16, 0.66, facecolor="#E8E8E8",
                           edgecolor=OKABE_ITO["grey"], lw=0.8, zorder=1))
    ax.text(0.22, 0.94, "P 区（多空穴）", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0.90, 0.94, "N 区（多电子）", ha="center", fontsize=9, color=PRIMARY)
    ax.text(0.60, 0.94, "耗尽层", ha="center", fontsize=8.5, color="black")

    rng = np.random.default_rng(3)
    for _ in range(9):
        x, y = 0.12 + rng.random() * 0.36, 0.30 + rng.random() * 0.50
        ax.add_patch(plt_circle(x, y, 0.026, facecolor="white",
                                edgecolor=SECONDARY, lw=1.1, zorder=3))
    for _ in range(10):
        x, y = 0.86 + rng.random() * 0.22, 0.30 + rng.random() * 0.50
        ax.plot(x, y, "o", color=PRIMARY, ms=3.8, zorder=3)

    for y in (0.42, 0.58, 0.74):
        ax.text(0.55, y, "-", ha="center", va="center", color=SECONDARY, fontsize=13)
        ax.text(0.65, y, "+", ha="center", va="center", color=PRIMARY, fontsize=12)

    ax.annotate("", xy=(1.18, 0.80), xytext=(0.40, 0.80),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax.text(0.76, 0.87, "空穴扩散", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(0.40, 0.34), xytext=(1.18, 0.34),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(0.76, 0.38, "电子扩散", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(0.50, 0.62), xytext=(0.70, 0.62),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
    ax.text(0.44, 0.66, "内建电场 $E$", ha="right", fontsize=8.5, color=ACCENT)

    ax.set_xlim(0.02, 1.30)
    ax.set_ylim(0.16, 1.02)
    ax.axis("off")
    ax.set_title("(b) 扩散留下离子，漂移与之平衡", fontsize=10)


def plt_circle(x, y, r, **kwargs):
    """小圆辅助函数（避免在模块级导入 Circle）。"""
    from matplotlib.patches import Circle

    return Circle((x, y), r, **kwargs)


def _carriers(ax):
    """N 型硅中多子、少子与本征浓度随温度变化。"""
    temp = np.linspace(250, 800, 500)
    k = 8.617e-5
    eg = 1.12
    ni300 = 1.0e10
    ni = ni300 * (temp / 300.0) ** 1.5 * np.exp(-eg / (2 * k) * (1 / temp - 1 / 300))
    nd = 1.0e16
    n = 0.5 * (nd + np.sqrt(nd**2 + 4 * ni**2))
    p = ni**2 / n

    ax.semilogy(temp, ni, color=OKABE_ITO["grey"], ls="--", label="$n_i$（本征）")
    ax.semilogy(temp, n, color=PRIMARY, label="多子 $n_n$")
    ax.semilogy(temp, p, color=SECONDARY, label="少子 $p_n$")
    ax.axvline(300, color=ACCENT, lw=0.9, ls=":")
    ax.axhline(nd, color=PRIMARY, lw=0.8, ls=":")
    ax.text(305, nd * 1.5, "$N_D=10^{16}$ cm$^{-3}$", color=PRIMARY, fontsize=8.5)
    ax.annotate("本征激发接管\n掺杂失效", xy=(710, 2e16), xytext=(520, 2e13),
                fontsize=8.5, color=OKABE_ITO["grey"],
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], lw=0.9))
    ax.set_xlabel("温度 (K)")
    ax.set_ylabel("载流子浓度 (cm$^{-3}$)")
    ax.set_xlim(250, 800)
    ax.set_ylim(1e3, 1e18)
    ax.grid(True, which="both", ls="--", alpha=0.5)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("(c) 少子随温度暴涨，高温下不再“听话”", fontsize=10)


def _panels(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.7))
    _bands(axes[0])
    _pn_junction(axes[1])
    _carriers(axes[2])
    fig.tight_layout()
    return save_svg(fig, "2.1", "pn-band-carrier", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.1）：公式配图
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, arrow, panel_grid, save


def _ni_temp(output_dir: Path | None) -> Path:
    """Si、Ge 的本征载流子浓度随温度指数上升，室温下相差约 3 个量级。

    取值：Si Eg=1.12 eV、n_i(300 K)=1.0e10 cm^-3；Ge Eg=0.67 eV、n_i(300 K)=2.4e13 cm^-3；
    温度依赖用 n_i 正比于 T^(3/2) exp(-Eg/2kT) 归一化到 300 K。
    """
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    temp = np.linspace(250, 500, 500)
    k = 8.617e-5

    def ni_of(eg, ni300):
        return ni300 * (temp / 300.0) ** 1.5 * np.exp(-eg / (2 * k) * (1 / temp - 1 / 300))

    ax.semilogy(temp, ni_of(1.12, 1.0e10), color=PRIMARY, lw=2.0, label="硅 Si：$E_g$=1.12 eV")
    ax.semilogy(temp, ni_of(0.67, 2.4e13), color=SECONDARY, lw=2.0, label="锗 Ge：$E_g$=0.67 eV")
    ax.axvline(300, color=GREY, ls=":", lw=1.0)
    ax.plot([300], [1.0e10], "o", color=PRIMARY, ms=6)
    ax.plot([300], [2.4e13], "o", color=SECONDARY, ms=6)
    ax.annotate("300 K：Si 约 $10^{10}$ cm$^{-3}$", xy=(300, 1.0e10), xytext=(318, 2e8),
                fontsize=9, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("300 K：Ge 约 $2\\times10^{13}$ cm$^{-3}$", xy=(300, 2.4e13), xytext=(335, 3e15),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("", xy=(292, 2.4e13), xytext=(292, 1.0e10),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text(285, 1e11, "相差约 3 个量级", ha="right", va="center", rotation=90, fontsize=9, color=ORANGE)
    ax.text(432, 2e9, "$E_g$ 越小，本征激发越容易\n温度越高，$n_i$ 指数上升", fontsize=9, color="#333333")
    ax.set_xlim(250, 500)
    ax.set_ylim(1e7, 1e17)
    ax.set_xlabel("温度 T (K)")
    ax.set_ylabel("本征载流子浓度 $n_i$ (cm$^{-3}$)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("本征载流子浓度：随温度指数上升，$E_g$ 小的材料高得多", fontsize=10)
    return save(fig, "2.1", "ni-temp", output_dir)


def _lattice_np(output_dir: Path | None) -> Path:
    """N 型（掺五价磷 P）与 P 型（掺三价硼 B）晶格共价键并排对比。"""
    fig, axes = panel_grid(2, width=4.5, height=3.9)
    xs = [0.0, 1.0, 2.0]
    ys = [0.0, 1.0, 2.0]
    for ax, kind in zip(axes, ("n", "p")):
        for y in ys:
            for x in xs[:-1]:
                ax.plot([x, x + 1], [y, y], color=GREY, lw=2.2, zorder=1)
        for x in xs:
            for y in ys[:-1]:
                ax.plot([x, x], [y, y + 1], color=GREY, lw=2.2, zorder=1)
        for x in xs:
            for y in ys:
                if (x, y) == (1.0, 1.0):
                    continue
                ax.add_patch(plt_circle(x, y, 0.19, facecolor="white", edgecolor=PRIMARY, lw=1.3, zorder=3))
                ax.text(x, y, "Si", ha="center", va="center", fontsize=7, zorder=4)
        if kind == "n":
            ax.add_patch(plt_circle(1.0, 1.0, 0.21, facecolor="#FFE7C2", edgecolor=ORANGE, lw=1.8, zorder=3))
            ax.text(1.0, 1.0, "P", ha="center", va="center", fontsize=10, zorder=4)
            ax.plot([1.42], [1.42], "o", color=PRIMARY, ms=6, zorder=4)
            ax.text(1.52, 1.5, "$e^-$", color=PRIMARY, fontsize=9, zorder=4)
            ax.add_patch(plt_circle(0.5, 2.0, 0.09, facecolor="white", edgecolor=SECONDARY, lw=1.4, zorder=4))
            ax.text(0.5, 2.27, "少子：空穴", ha="center", fontsize=8, color=SECONDARY)
            ax.text(2.35, 1.75, "多余电子成为\n自由电子（多子）", fontsize=8.5, color=PRIMARY, va="center")
            ax.annotate("", xy=(1.56, 1.56), xytext=(2.3, 1.75),
                        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
            ax.text(2.35, 0.62, "P 失去电子后成为\n固定正离子 P$^+$", fontsize=8.5, color=ORANGE, va="center")
            ax.annotate("", xy=(1.22, 0.92), xytext=(2.3, 0.62),
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
            ax.text(1.0, -0.62, "$n_n \\approx N_D$（多子）\n$p_n = n_i^2/N_D$（少子）",
                    ha="center", fontsize=9, color="#333333")
            ax.set_title("(a) N 型：掺五价磷 P，多 1 个电子", fontsize=10)
        else:
            ax.add_patch(plt_circle(1.0, 1.0, 0.21, facecolor="#EADCF2", edgecolor=PURPLE, lw=1.8, zorder=3))
            ax.text(1.0, 1.0, "B", ha="center", va="center", fontsize=10, zorder=4)
            ax.add_patch(plt_circle(1.5, 1.0, 0.10, facecolor="white", edgecolor=SECONDARY, lw=1.6, zorder=4))
            ax.text(1.5, 1.24, "空穴", ha="center", fontsize=8, color=SECONDARY)
            ax.plot([0.5], [0.0], "o", color=PRIMARY, ms=4, zorder=4)
            ax.text(0.5, -0.24, "少子：电子", ha="center", fontsize=8, color=PRIMARY)
            ax.text(2.35, 1.75, "缺 1 个电子\n成为空穴（多子）", fontsize=8.5, color=SECONDARY, va="center")
            ax.annotate("", xy=(1.6, 1.08), xytext=(2.3, 1.75),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
            ax.text(2.35, 0.62, "B 得到电子后成为\n固定负离子 B$^-$", fontsize=8.5, color=PURPLE, va="center")
            ax.annotate("", xy=(1.22, 0.92), xytext=(2.3, 0.62),
                        arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
            ax.text(1.0, -0.62, "$p_p \\approx N_A$（多子）\n$n_p = n_i^2/N_A$（少子）",
                    ha="center", fontsize=9, color="#333333")
            ax.set_title("(b) P 型：掺三价硼 B，缺 1 个电子", fontsize=10)
        ax.set_xlim(-0.55, 3.75)
        ax.set_ylim(-1.05, 2.55)
        ax.set_aspect("equal")
        ax.axis("off")
    return save(fig, "2.1", "lattice-np", output_dir)


def _bias_three(output_dir: Path | None) -> Path:
    """零偏 / 正偏 / 反偏三联剖面：耗尽层宽度、内建与外加电场、势垒高度、扩散与漂移。

    数值沿用正文算例：V_bi=0.71 V；正偏 0.6 V 后势垒 0.11 V；反偏 2 V 时势垒 2.71 V。
    """
    fig, axes = panel_grid(3, width=3.6, height=3.6)
    cases = [
        ("zero", "(a) 零偏：扩散 = 漂移", 0.45, 0.71, 1.7, 1.5, 1.7, 1.5),
        ("fwd", "(b) 正偏 0.6 V：导通", 0.22, 0.11, 3.5, 2.6, 0.5, 0.9),
        ("rev", "(c) 反偏 2 V：截止", 0.85, 2.71, 0.5, 0.9, 3.2, 2.0),
    ]
    for ax, (name, title, w, barrier, ld, lwd, lr, lwr) in zip(axes, cases):
        ax.add_patch(Rectangle((0.4, 1.5), 5 - w - 0.4, 2.6, facecolor="#FCE9D6", edgecolor="none", zorder=0))
        ax.add_patch(Rectangle((5 + w, 1.5), 9.6 - 5 - w, 2.6, facecolor="#E3F1E9", edgecolor="none", zorder=0))
        ax.add_patch(Rectangle((5 - w, 1.5), 2 * w, 2.6, facecolor="#E8E8E8", edgecolor=GREY, lw=0.8, zorder=1))
        ax.text(2.1, 4.28, "P 区", ha="center", fontsize=9, color=SECONDARY)
        ax.text(7.9, 4.28, "N 区", ha="center", fontsize=9, color=PRIMARY)
        ax.text(5.0, 4.28, "耗尽层", ha="center", fontsize=8, color="#333333")
        for y in (1.95, 3.65):
            ax.text(5 - w * 0.55, y, "-", ha="center", va="center", fontsize=8.5, color=SECONDARY)
            ax.text(5 + w * 0.55, y, "+", ha="center", va="center", fontsize=8.5, color=PRIMARY)
        arrow(ax, (5 + w * 0.85, 2.95), (5 - w * 0.85, 2.95), color=ACCENT, lw=1.6)
        ax.text(5 + w * 0.85 + 0.12, 2.95, "$E_{in}$", color=ACCENT, fontsize=8, va="center")
        if name == "fwd":
            arrow(ax, (5 - w * 0.85, 2.25), (5 + w * 0.85, 2.25), color=ORANGE, lw=1.5)
            ax.text(5 + w * 0.85 + 0.12, 2.25, "$E_{ext}$", color=ORANGE, fontsize=8, va="center")
        elif name == "rev":
            arrow(ax, (5 + w * 0.85, 2.25), (5 - w * 0.85, 2.25), color=ORANGE, lw=1.5)
            ax.text(5 + w * 0.85 + 0.12, 2.25, "$E_{ext}$", color=ORANGE, fontsize=8, va="center")
        ax.text(0.45, 5.55, "扩散", fontsize=8.5, color=SECONDARY, va="center")
        arrow(ax, (5 - ld, 5.55), (5 + ld, 5.55), color=SECONDARY, lw=lwd, style="<|-|>")
        ax.text(0.45, 4.95, "漂移", fontsize=8.5, color=PRIMARY, va="center")
        arrow(ax, (5 - lr, 4.95), (5 + lr, 4.95), color=PRIMARY, lw=lwr, style="<|-|>")
        h = barrier * 0.15
        ax.plot([0.5, 5 - w, 5 + w, 9.5], [0.55, 0.55, 0.55 + h, 0.55 + h], color="#333333", lw=1.4)
        ax.text(7.4, 0.55 + h + 0.10, "势垒 %.2f V" % barrier, ha="center", fontsize=8.5, color="#333333")
        note = {
            "zero": "无外加电压：净电流为零",
            "fwd": "耗尽层变窄、势垒降低，扩散电流大",
            "rev": "耗尽层变宽、势垒升高，仅剩 $I_S$",
        }[name]
        ax.text(5.0, 0.08, note, ha="center", fontsize=7.6, color="#333333")
        ax.set_xlim(0.2, 9.8)
        ax.set_ylim(0.0, 6.2)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    return save(fig, "2.1", "bias-three", output_dir)


def _bias_barrier(output_dir: Path | None) -> Path:
    """算一遍配图：零偏 0.71 V、正偏 0.6 V 后剩 0.11 V、反偏垫高的能带三联图。"""
    fig, axes = panel_grid(3, width=3.8, height=3.5)
    ec_p = 1.6
    eg = 1.12
    cases = [
        ("(a) 零偏", 0.71, 0.55, "(a) 零偏：势垒 0.71 V\n扩散与漂移平衡"),
        ("(b) 正偏 0.6 V", 0.11, 0.28, "(b) 势垒 0.71 - 0.60 = 0.11 V\n耗尽层变窄，电流指数上升"),
        ("(c) 反偏 2 V", 2.71, 1.05, "(c) 势垒 0.71 + 2 = 2.71 V\n耗尽层变宽，仅剩 $I_S$"),
    ]
    x = np.linspace(0.3, 9.7, 600)
    for ax, (title, barrier, hw, note) in zip(axes, cases):
        s = hw * 0.55
        ec = ec_p - barrier * 0.5 * (1 - np.tanh((x - 5.0) / s))
        ev = ec - eg
        ec_n = ec_p - barrier
        ax.axvspan(5 - hw, 5 + hw, color="#EDEDED", lw=0, zorder=0)
        ax.plot(x, ec, color=PRIMARY, lw=1.8)
        ax.plot(x, ev, color=SECONDARY, lw=1.8)
        ax.fill_between(x, ev, ec, color=PRIMARY, alpha=0.06, lw=0)
        ax.plot([4.2, 6.45], [ec_p, ec_p], ls=":", color=GREY, lw=0.9)
        ax.plot([5.5, 6.45], [ec_n, ec_n], ls=":", color=GREY, lw=0.9)
        ax.annotate("", xy=(6.4, ec_p), xytext=(6.4, ec_n),
                    arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
        ax.text(6.5, (ec_p + ec_n) / 2, "%.2f V" % barrier, color=ORANGE, fontsize=9, va="center")
        ax.text(0.4, 2.12, "P 区（空穴多）", color=SECONDARY, fontsize=8.5, ha="left")
        ax.text(9.6, 2.12, "N 区（电子多）", color=PRIMARY, fontsize=8.5, ha="right")
        ax.text(9.6, ec_n + 0.12, "导带 $E_c$", color=PRIMARY, fontsize=8, ha="right")
        ax.text(9.6, ec_n - eg - 0.18, "价带 $E_v$", color=SECONDARY, fontsize=8, ha="right")
        if title.startswith("(a)"):
            ax.text(5.0, 1.96, "扩散 = 漂移", ha="center", fontsize=8, color="#333333")
        elif title.startswith("(b)"):
            arrow(ax, (8.6, 1.78), (1.4, 1.78), color=PRIMARY, lw=1.5)
            ax.text(5.0, 1.96, "电子大量扩散", ha="center", fontsize=8, color=PRIMARY)
        else:
            arrow(ax, (5.8, 1.78), (4.2, 1.78), color=PRIMARY, lw=1.0)
            ax.text(5.0, 1.96, "仅少子漂移", ha="center", fontsize=8, color=PRIMARY)
        ax.set_xlim(0.3, 9.7)
        ax.set_ylim(-2.6, 2.35)
        ax.set_xticks([])
        ax.set_ylabel("能量 (eV，相对值)")
        ax.set_xlabel(note, fontsize=8.2)
        ax.set_title(title, fontsize=10)
        ax.grid(True, axis="y", ls="--", alpha=0.6)
    return save(fig, "2.1", "bias-barrier", output_dir)


def _breakdown_compare(output_dir: Path | None) -> Path:
    """齐纳（高掺杂、窄耗尽层、强场拉断共价键）vs 雪崩（低掺杂、宽耗尽层、碰撞倍增）+ 反向 I-V。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(9.0, 6.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1.0])
    ax_z = fig.add_subplot(gs[0, 0])
    ax_a = fig.add_subplot(gs[0, 1])
    ax_iv = fig.add_subplot(gs[1, :])

    # (a) 齐纳击穿
    ax_z.add_patch(Rectangle((0.4, 1.6), 4.4, 2.0, facecolor="#FCE9D6", edgecolor="none", zorder=0))
    ax_z.add_patch(Rectangle((4.8, 1.6), 0.4, 2.0, facecolor="#E8E8E8", edgecolor=GREY, lw=0.8, zorder=1))
    ax_z.add_patch(Rectangle((5.2, 1.6), 4.4, 2.0, facecolor="#E3F1E9", edgecolor="none", zorder=0))
    ax_z.text(2.4, 3.75, "P 区（重掺杂）", ha="center", fontsize=8.5, color=SECONDARY)
    ax_z.text(7.6, 3.75, "N 区（重掺杂）", ha="center", fontsize=8.5, color=PRIMARY)
    ax_z.text(5.0, 3.75, "窄耗尽层", ha="center", fontsize=7.5, color="#333333")
    for y in (1.9, 3.3):
        ax_z.text(4.86, y, "-", ha="center", va="center", fontsize=8.5, color=SECONDARY)
        ax_z.text(5.14, y, "+", ha="center", va="center", fontsize=8.5, color=PRIMARY)
    arrow(ax_z, (5.55, 2.6), (4.45, 2.6), color=ACCENT, lw=2.4)
    ax_z.text(5.68, 2.6, "$E$ 很强", color=ACCENT, fontsize=8.5, va="center")
    ax_z.text(5.0, 4.55, "高掺杂：耗尽层很窄，电场很强", ha="center", fontsize=8.5, color="#333333")
    ax_z.text(5.0, 5.25, "强场直接拉断共价键，产生电子-空穴对", ha="center", fontsize=8.5, color="#333333")
    ax_z.text(5.0, 0.85, "机制：强场直接拉断共价键（可逆，限流即不损坏）", ha="center", fontsize=8, color="#333333")
    ax_z.text(5.0, 0.25, "典型：高掺杂、$V_{BR}$ < 5 V", ha="center", fontsize=8, color=SECONDARY)
    ax_z.set_xlim(0.2, 9.8)
    ax_z.set_ylim(0.0, 6.6)
    ax_z.axis("off")
    ax_z.set_title("(a) 齐纳击穿：强场直接拉断共价键", fontsize=10)

    # (b) 雪崩击穿
    ax_a.add_patch(Rectangle((0.4, 1.6), 2.5, 2.0, facecolor="#FCE9D6", edgecolor="none", zorder=0))
    ax_a.add_patch(Rectangle((2.9, 1.6), 4.2, 2.0, facecolor="#E8E8E8", edgecolor=GREY, lw=0.8, zorder=1))
    ax_a.add_patch(Rectangle((7.1, 1.6), 2.5, 2.0, facecolor="#E3F1E9", edgecolor="none", zorder=0))
    ax_a.text(1.65, 3.75, "P 区（轻掺杂）", ha="center", fontsize=8.5, color=SECONDARY)
    ax_a.text(8.35, 3.75, "N 区（轻掺杂）", ha="center", fontsize=8.5, color=PRIMARY)
    ax_a.text(5.0, 3.75, "宽耗尽层", ha="center", fontsize=7.5, color="#333333")
    for y in (1.9, 3.3):
        ax_a.text(3.1, y, "-", ha="center", va="center", fontsize=8.5, color=SECONDARY)
        ax_a.text(6.9, y, "+", ha="center", va="center", fontsize=8.5, color=PRIMARY)
    arrow(ax_a, (6.7, 1.75), (3.3, 1.75), color=ACCENT, lw=1.2)
    ax_a.text(5.0, 1.28, "$E$ 较弱，但加速距离长", ha="center", fontsize=8, color=ACCENT)
    # 碰撞电离倍增链：1 个 -> 2 个 -> 4 个
    chain_pts = [(3.5, 2.6), (5.0, 2.2), (5.0, 3.0), (6.0, 1.9), (6.0, 2.5), (6.0, 2.7), (6.0, 3.3)]
    for p in chain_pts:
        ax_a.plot([p[0]], [p[1]], "o", color=PRIMARY, ms=4, zorder=4)
    ax_a.plot([4.2], [2.6], "*", color=ORANGE, ms=10, zorder=4)
    for a, b in (((3.5, 2.6), (4.15, 2.6)), ((4.25, 2.6), (4.95, 2.25)), ((4.25, 2.6), (4.95, 2.95)),
                 ((5.05, 2.2), (5.95, 1.95)), ((5.05, 2.2), (5.95, 2.45)),
                 ((5.05, 3.0), (5.95, 2.75)), ((5.05, 3.0), (5.95, 3.25))):
        ax_a.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax_a.text(5.0, 4.55, "低掺杂：耗尽层很宽，电场较弱但路径长", ha="center", fontsize=8.5, color="#333333")
    ax_a.text(5.0, 5.25, "载流子加速后碰撞晶格，成倍产生新载流子", ha="center", fontsize=8.5, color="#333333")
    ax_a.text(5.0, 0.85, "碰撞电离：1 个变 2 个、2 个变 4 个（可逆，限流不损坏）", ha="center", fontsize=8, color="#333333")
    ax_a.text(5.0, 0.25, "典型：低掺杂、$V_{BR}$ > 7 V", ha="center", fontsize=8, color=PRIMARY)
    ax_a.set_xlim(0.2, 9.8)
    ax_a.set_ylim(0.0, 6.6)
    ax_a.axis("off")
    ax_a.set_title("(b) 雪崩击穿：碰撞电离逐级倍增", fontsize=10)

    # 下排：反向 I-V 曲线，V_BR 与 N 成反比
    vr = np.linspace(0, 55, 1200)
    i_s = 1e-9
    for vbr, color, label in (
        (4.0, SECONDARY, "N = $10^{17}$ cm$^{-3}$：$V_{BR}$ = 4 V"),
        (40.0, PRIMARY, "N = $10^{16}$ cm$^{-3}$：$V_{BR}$ = 40 V"),
    ):
        cur = i_s * (1 + np.exp(np.clip((vr - vbr) / 0.5, -50, 20)))
        ax_iv.semilogy(vr, cur, color=color, lw=1.9, label=label)
        ax_iv.plot([vbr], [2 * i_s], "o", color=color, ms=6)
    ax_iv.annotate("4 V", xy=(4.0, 2e-9), xytext=(8.5, 3e-8), fontsize=9, color=SECONDARY,
                   arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_iv.annotate("40 V", xy=(40.0, 2e-9), xytext=(28, 4e-7), fontsize=9, color=PRIMARY,
                   arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_iv.axhline(i_s, color=GREY, ls=":", lw=1.0)
    ax_iv.text(53, 2.5e-9, "反向饱和电流 $I_S$", ha="right", fontsize=8.5, color="#555555")
    ax_iv.axvspan(0, 5, color="#FCE9D6", alpha=0.45, lw=0)
    ax_iv.axvspan(7, 55, color="#E3F1E9", alpha=0.30, lw=0)
    ax_iv.text(2.5, 2e0, "齐纳区\n(<5 V)", ha="center", va="top", fontsize=8.5, color=SECONDARY)
    ax_iv.text(20, 2e0, "雪崩区（>7 V）", ha="center", va="top", fontsize=8.5, color=PRIMARY)
    ax_iv.text(15, 2e-5, "$V_{BR} \\propto 1/N$：掺杂越高，\n耗尽层越窄，击穿电压越低", fontsize=9, color="#333333")
    ax_iv.set_xlim(0, 55)
    ax_iv.set_ylim(1e-10, 1e2)
    ax_iv.set_yticks([1e-9, 1e-6, 1e-3, 1e0])
    ax_iv.set_yticklabels(["1 nA", "1 uA", "1 mA", "1 A"])
    ax_iv.set_xlabel("反向电压 $V_R$ (V)")
    ax_iv.set_ylabel("反向电流 $|I|$（对数刻度）")
    ax_iv.grid(True, which="both", ls="--")
    ax_iv.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax_iv.set_title("反向 I-V：击穿电压由掺杂浓度决定", fontsize=10)
    return save(fig, "2.1", "breakdown-compare", output_dir)


def _ct_curve(output_dir: Path | None) -> Path:
    """势垒电容随反偏电压下降：突变结 m=1/2 与缓变结 m=1/3。

    归一化 C_T/C_T0 = (1 + V_R/V_bi)^(-m)，取 V_bi=0.71 V（与算例一致）。
    """
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    vr = np.linspace(0, 10, 500)
    vbi = 0.71
    ct_half = (1 + vr / vbi) ** (-0.5)
    ct_third = (1 + vr / vbi) ** (-1.0 / 3.0)
    ax.plot(vr, ct_half, color=PRIMARY, lw=2.0, label="突变结 m=1/2")
    ax.plot(vr, ct_third, color=SECONDARY, lw=2.0, label="缓变结 m=1/3")
    ax.plot([0], [1], "o", color=PRIMARY, ms=6)
    ax.annotate("零偏 $V_R=0$：$C_T=C_{T0}$\n耗尽层最窄，电容最大", xy=(0, 1.0), xytext=(1.3, 0.93),
                fontsize=9, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    for xv in (2, 6):
        ax.plot([xv], [(1 + xv / vbi) ** (-0.5)], "o", color=PRIMARY, ms=4)
        ax.plot([xv], [(1 + xv / vbi) ** (-1.0 / 3.0)], "o", color=SECONDARY, ms=4)
    ax.annotate("", xy=(8.0, (1 + 8 / vbi) ** (-0.5)), xytext=(8.0, (1 + 8 / vbi) ** (-1.0 / 3.0)),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax.text(8.15, 0.34, "m 越大降得越快", color=ORANGE, fontsize=9)
    ax.text(3.0, 0.82, "反偏越深：耗尽层越宽，$C_T$ 越小\n（反偏时 $C_T$ 主导）", fontsize=9, color="#333333")
    ax.set_xlim(0, 10)
    ax.set_ylim(0.2, 1.05)
    ax.set_xlabel("反向偏置电压 $V_R$ (V)")
    ax.set_ylabel("归一化势垒电容 $C_T/C_{T0}$")
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title("势垒电容：反偏越深，耗尽层越宽，电容越小", fontsize=10)
    return save(fig, "2.1", "ct-curve", output_dir)


def _cd_curve(output_dir: Path | None) -> Path:
    """扩散电容来自正向偏置时少子的存储：Q 约等于 I*tau，C_D 与正向电流成正比。

    取 tau=100 ns、T=300 K（kT/q 约 25.9 mV，q/kT 约 38.6 V^-1），
    于是 C_D = 38.6 * I * 100 ns，约 3.9 nF/mA。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.5)
    i_ma = np.linspace(0, 10, 300)
    tau = 100e-9
    q_over_kt = 1.0 / 0.0259
    q_nc = i_ma * 1e-3 * tau * 1e9
    cd_nf = q_over_kt * i_ma * 1e-3 * tau * 1e9
    ax1.plot(i_ma, q_nc, color=PRIMARY, lw=2.0)
    ax1.plot([1], [0.1], "o", color=SECONDARY, ms=5)
    ax1.annotate("1 mA：0.1 nC", xy=(1, 0.1), xytext=(2.4, 0.32), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(4.6, 0.72, "斜率 = $\\tau$ = 100 ns\n少子存得越多，电荷越多", fontsize=8.8, color="#333333")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 1.1)
    ax1.set_xlabel("正向电流 $I$ (mA)")
    ax1.set_ylabel("存储电荷 $Q$ (nC)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 正偏存储电荷：$Q \\approx I\\tau$", fontsize=10)

    ax2.plot(i_ma, cd_nf, color=SECONDARY, lw=2.0)
    ax2.plot([1], [q_over_kt * 1e-3 * tau * 1e9], "o", color=PRIMARY, ms=5)
    ax2.annotate("1 mA：约 3.9 nF", xy=(1, 3.86), xytext=(1.9, 17), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(3.6, 30, "斜率 = $q\\tau/kT$\n正偏时 $C_D$ 主导", fontsize=8.8, color="#333333")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 42)
    ax2.set_xlabel("正向电流 $I$ (mA)")
    ax2.set_ylabel("扩散电容 $C_D$ (nF)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 扩散电容：$C_D=(q/kT)I\\tau$", fontsize=10)
    return save(fig, "2.1", "cd-curve", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _panels(output_dir),
        _ni_temp(output_dir),
        _lattice_np(output_dir),
        _bias_three(output_dir),
        _bias_barrier(output_dir),
        _breakdown_compare(output_dir),
        _ct_curve(output_dir),
        _cd_curve(output_dir),
    ]
