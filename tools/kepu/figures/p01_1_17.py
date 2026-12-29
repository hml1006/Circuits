"""1.17 变压器与电能传输：互感结构、线路损耗随电压下降、变压/变流/阻抗折算与输电链路。"""

from pathlib import Path

import numpy as np
import schemdraw
import schemdraw.elements as elm

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["1.17"]


def _transformer(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=12, font=FONT_FAMILY)

    t = elm.Transformer(t1=8, t2=4).at((3.2, 3.0))
    d += t

    d += elm.SourceV().at((0.6, 3.0)).up().to((0.6, 6.2))
    d += elm.Line().at((0.6, 6.2)).to((3.2, 6.2))
    d += elm.Line().at((0.6, 3.0)).to((3.2, 3.0))

    d += elm.Line().at((4.2, 5.4)).to((6.4, 5.4))
    d += elm.Resistor().at((6.4, 5.4)).down().to((6.4, 3.8)).label("$R_L$", loc="right")
    d += elm.Line().at((6.4, 3.8)).to((4.2, 3.8))

    d += elm.Label().at((1.9, 6.7)).label("原线圈 $N_1$")
    d += elm.Label().at((5.3, 5.95)).label("副线圈 $N_2$")
    d += elm.Label().at((3.05, 5.0)).label("$\\Phi$", fontsize=14)
    d += elm.Label().at((1.55, 4.6)).label("$u_1$")
    d += elm.Label().at((5.5, 3.5)).label("$U_2$")
    d += elm.Label().at((3.55, 2.55)).label("铁芯")

    return save_schemdraw(d, "1.17", "transformer-principle", output_dir)


def _transmission_loss(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    voltage_kv = np.logspace(1.0, 3.0, 500)
    power_w = 100e6
    r_line = 10.0
    loss_w = (power_w / (voltage_kv * 1e3)) ** 2 * r_line
    loss_mw = loss_w / 1e6

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.loglog(voltage_kv, loss_mw, color=PRIMARY, lw=2.0)
    ax.axhline(100.0, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax.text(30, 300, "输送功率 100 MW", color=OKABE_ITO["grey"], fontsize=9)

    for u_kv, note, color, text_xy in (
        (10.0, "10 kV：1000 MW\n超过输送功率，无法直接输电", SECONDARY, (0.05, 0.60)),
        (100.0, "100 kV：10 MW", ACCENT, (0.55, 0.30)),
        (500.0, "500 kV：0.4 MW", OKABE_ITO["orange"], (0.66, 0.05)),
    ):
        y = (power_w / (u_kv * 1e3)) ** 2 * r_line / 1e6
        ax.plot([u_kv], [y], "o", color=color, ms=6)
        ax.annotate(
            note,
            xy=(u_kv, y),
            xycoords="data",
            xytext=text_xy,
            textcoords="axes fraction",
            fontsize=9,
            color=color,
            arrowprops=dict(arrowstyle="->", color=color, lw=0.9),
        )

    ax.set_xlim(10, 1000)
    ax.set_ylim(0.05, 3e3)
    ax.set_yticks([0.1, 1.0, 10.0, 100.0, 1000.0])
    ax.set_yticklabels(["0.1", "1", "10", "100", "1000"])
    ax.set_xticks([10, 20, 50, 100, 200, 500, 1000])
    ax.set_xticklabels(["10", "20", "50", "100", "200", "500", "1000"])
    ax.set_xlabel("输电电压 $U$ (kV)")
    ax.set_ylabel("线路损耗 (MW)")
    ax.set_title("输送 100 MW、线阻 10 Ω：电压升 10 倍，损耗降 100 倍")
    ax.grid(True, linestyle="--", which="major")

    fig.tight_layout()
    return save_svg(fig, "1.17", "transmission-loss", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.17）：链路图、算例对照与公式配图
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save


def _txr_symbol(ax, cx, cy, n1, n2, pitch=0.24, radius=0.13):
    """简化变压器符号：中间两条竖线是铁芯，左侧 n1 个半圆是原边，右侧 n2 个是副边。"""
    from matplotlib.patches import Arc

    h1, h2 = n1 * pitch, n2 * pitch
    h = max(h1, h2)
    for dx in (-0.05, 0.05):
        ax.plot([cx + dx, cx + dx], [cy - h / 2, cy + h / 2], color="#555555", lw=1.2)
    for i in range(n1):
        y = cy - h1 / 2 + (i + 0.5) * pitch
        ax.add_patch(
            Arc((cx - 0.05, y), 2 * radius, pitch, theta1=90, theta2=270, color=PRIMARY, lw=1.6)
        )
    for i in range(n2):
        y = cy - h2 / 2 + (i + 0.5) * pitch
        ax.add_patch(
            Arc((cx + 0.05, y), 2 * radius, pitch, theta1=-90, theta2=90, color=SECONDARY, lw=1.6)
        )


def _turns_ratio(output_dir: Path | None) -> Path:
    """升压与降压并排：取 100 匝 : 1000 匝、220 V / 10 A，电压按匝数比变，电流按反比变，功率都是 2200 W。

    正文没有这一组算例，数值为示意取值，与 txr-current-ratio 用同一组数。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    panels = (
        (
            ax1, 2, 6, "升压变压器：$N_1 < N_2$",
            "原边 $N_1$ = 100 匝\n$U_1$ = 220 V，$I_1$ = 10 A",
            "副边 $N_2$ = 1000 匝\n$U_2$ = 2200 V，$I_2$ = 1 A",
            "$k = N_1/N_2 = 1/10$：电压升 10 倍，电流降 10 倍",
        ),
        (
            ax2, 6, 2, "降压变压器：$N_1 > N_2$",
            "原边 $N_1$ = 1000 匝\n$U_1$ = 2200 V，$I_1$ = 1 A",
            "副边 $N_2$ = 100 匝\n$U_2$ = 220 V，$I_2$ = 10 A",
            "$k = N_1/N_2 = 10$：电压降 10 倍，电流升 10 倍",
        ),
    )
    for ax, n1, n2, title, left, right, foot in panels:
        _txr_symbol(ax, 0.0, 1.10, n1, n2)
        ax.text(-0.26, 1.10, left, ha="right", va="center", fontsize=8.5, color=PRIMARY)
        ax.text(0.26, 1.10, right, ha="left", va="center", fontsize=8.5, color=SECONDARY)
        ax.text(0.0, 0.12, foot, ha="center", va="center", fontsize=8.5, color="#333333")
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-0.12, 2.10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    fig.suptitle("电压比等于匝数比，电流比是它的倒数（两边功率都是 2200 W）", fontsize=10)
    return save(fig, "1.17", "txr-turns-ratio", output_dir)


def _current_ratio(output_dir: Path | None) -> Path:
    """220 V、10 A 经 1:10 升压后变成 2200 V、1 A：电压乘 10，电流除以 10，功率 2200 W 不变。

    示意取值，与 txr-turns-ratio 同一组数；正文无此算例。
    """
    fig, axes = panel_grid(3, width=2.9, height=3.4)
    labels = ["原边", "副边"]
    colors = [PRIMARY, SECONDARY]
    data = (
        ([220.0, 2200.0], ["220 V", "2200 V"], "电压：升 10 倍", "电压 (V)"),
        ([10.0, 1.0], ["10 A", "1 A"], "电流：降 10 倍", "电流 (A)"),
        ([2200.0, 2200.0], ["2200 W", "2200 W"], "功率：不变", "功率 (W)"),
    )
    for ax, (vals, texts, title, ylabel) in zip(axes, data):
        bars = ax.bar(labels, vals, color=colors, width=0.55)
        top = max(vals)
        for b, v, t in zip(bars, vals, texts):
            ax.text(b.get_x() + b.get_width() / 2, v + top * 0.03, t, ha="center", fontsize=9)
        ax.set_ylim(0, top * 1.22)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontsize=10)
        ax.grid(True, axis="y", ls="--")
    fig.suptitle(
        "理想变压器：$U_1 I_1 = U_2 I_2$，电压升 10 倍、电流降 10 倍，功率不变", fontsize=10
    )
    return save(fig, "1.17", "txr-current-ratio", output_dir)


def _flux_emf(output_dir: Path | None) -> Path:
    """取 N1=100、N2=1000（匝比 1:10）：e 比磁通滞后 90 度，e2 是 e1 的 10 倍。

    波形按归一化幅值绘制，匝数取值与变压比示意图一致。
    """
    fig, axes = panel_grid(2, ncols=1, width=7.2, height=2.5)
    deg = np.linspace(0, 360, 600)
    rad = np.deg2rad(deg)
    phi = np.cos(rad)

    axes[0].plot(deg, phi, color=ACCENT, lw=2.0)
    axes[0].axhline(0, color=GREY, lw=0.8)
    axes[0].set_ylim(-1.45, 1.55)
    axes[0].set_ylabel("$\\Phi/\\Phi_m$")
    axes[0].set_title("共同磁通 $\\Phi=\\Phi_m\\cos\\omega t$：同一份磁通穿过原、副线圈", fontsize=10)
    axes[0].text(6, 1.12, "0°：磁通最大，变化最慢", color=ACCENT, fontsize=9)
    axes[0].annotate("90°：磁通为零，变化最快", xy=(90, 0), xytext=(196, 0.86), color=ACCENT,
                     fontsize=9, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))

    axes[1].plot(deg, np.sin(rad), color=SECONDARY, lw=2.0, label="$e_2$（$N_2$ = 1000 匝）")
    axes[1].plot(deg, 0.25 * np.sin(rad), color=PRIMARY, lw=1.8, label="$e_1$（$N_1$ = 100 匝）")
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].set_ylim(-1.95, 1.45)
    axes[1].set_ylabel("$e/E_m$")
    axes[1].set_title(
        "感应电动势 $e=-N\\,\\mathrm{d}\\Phi/\\mathrm{d}t$：比磁通滞后 90°，$e_2=10\\,e_1$",
        fontsize=10,
    )
    axes[1].text(4, 1.05, "0°：电动势为 0", color=SECONDARY, fontsize=9)
    axes[1].annotate("90°：电动势最大", xy=(90, 1.0), xytext=(190, 1.12), color=SECONDARY,
                     fontsize=9, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axes[1].legend(loc="lower center", fontsize=8.5, frameon=False, ncol=2)

    for ax in axes:
        for d in (0, 90, 180, 270, 360):
            ax.axvline(d, color=GREY, ls=":", lw=0.8)
        ax.set_xlim(0, 360)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.grid(True, ls="--")
    axes[1].set_xlabel("相位 $\\omega t$ (°)")
    return save(fig, "1.17", "txr-flux-emf", output_dir)


def _impedance_reflect(output_dir: Path | None) -> Path:
    """k=2、Z2=8 Ω：折算到原边的等效阻抗 Z1 = k^2 Z2 = 32 Ω（示意取值，正文无此算例）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.2)

    def with_tx(d):
        d += elm.SourceV().at((0.2, 1.6)).up().to((0.2, 3.2)).label("$U_1$", loc="bottom")
        d += elm.Line().at((0.2, 3.2)).to((2.0, 3.2))
        d += elm.Line().at((0.2, 1.6)).to((2.0, 1.6))
        d += elm.Transformer(t1=4, t2=2).at((2.0, 1.6))
        d += elm.Line().at((3.0, 2.8)).to((4.4, 2.8))
        d += elm.Line().at((3.0, 2.0)).to((4.4, 2.0))

    def equiv(d):
        d += elm.SourceV().at((0.2, 1.6)).up().to((0.2, 3.2)).label("$U_1$", loc="bottom")
        d += elm.Line().at((0.2, 3.2)).to((2.6, 3.2))
        d += elm.Line().at((0.2, 1.6)).to((2.6, 1.6))

    circuit(ax1, with_tx)
    ax1.add_patch(Rectangle((4.15, 2.0), 0.5, 0.8, facecolor="#EAF2F8", edgecolor="#333333", lw=1.4))
    ax1.text(4.4, 3.0, "$Z_2$", ha="center", fontsize=10, color="#333333")
    ax1.text(2.3, 0.95, "$k = N_1/N_2 = 2$，$Z_2 = 8$ Ω", ha="center", fontsize=9, color="#333333")
    ax1.set_title("原电路：副边接负载 $Z_2$", fontsize=10)

    circuit(ax2, equiv)
    ax2.add_patch(Rectangle((2.35, 1.6), 0.5, 1.6, facecolor="#EAF2F8", edgecolor="#333333", lw=1.4))
    ax2.text(2.6, 3.38, "$Z_1$", ha="center", fontsize=10, color="#333333")
    ax2.text(1.4, 0.95, "$Z_1 = k^2 Z_2 = 4 \\times 8 = 32$ Ω", ha="center", fontsize=9,
             color="#333333")
    ax2.set_title("等效电路：从原边看进去", fontsize=10)

    fig.suptitle("阻抗折算：副边负载乘 $k^2$ 搬到原边，$k=2$、$Z_2=8$ Ω 时原边看到 32 Ω",
                 fontsize=10)
    return save(fig, "1.17", "txr-impedance-reflect", output_dir)


def _multi_secondary(output_dir: Path | None) -> Path:
    """一个原边带两个副边：每匝电压相同，安匝数相加 N1 I1 = N2 I2 + N3 I3。

    线圈圈数（6 / 3 / 2）只是示意匝数多少，关系式取自正文该小节的三个式子。
    """
    from matplotlib.patches import Arc

    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    pitch, radius = 0.32, 0.19
    for dx in (-0.07, 0.07):
        ax.plot([dx, dx], [-1.22, 1.40], color="#555555", lw=1.4)

    def winding(x, y0, turns, color, theta1, theta2):
        for i in range(turns):
            ax.add_patch(
                Arc((x, y0 + (i + 0.5) * pitch), 2 * radius, pitch, theta1=theta1,
                    theta2=theta2, color=color, lw=1.8)
            )

    winding(-0.07, -0.96, 6, PRIMARY, 90, 270)   # 原边 N1
    winding(0.07, 0.37, 3, SECONDARY, -90, 90)   # 副边 N2
    winding(0.07, -1.17, 2, ACCENT, -90, 90)     # 副边 N3

    ax.text(-0.42, 0.0, "原边 $N_1$\n电流 $I_1$", ha="right", va="center", fontsize=10,
            color=PRIMARY)
    ax.text(0.50, 0.85, "副边 1：$N_2$、$I_2$，接负载 1", ha="left", va="center", fontsize=10,
            color=SECONDARY)
    ax.text(0.50, -0.85, "副边 2：$N_3$、$I_3$，接负载 2", ha="left", va="center", fontsize=10,
            color=ACCENT)
    ax.text(0.0, 1.62, "共同磁通 $\\Phi$", ha="center", fontsize=9.5, color="#333333")
    ax.text(0.0, -1.62, "$N_1 I_1 = N_2 I_2 + N_3 I_3$（磁动势平衡）",
            ha="center", fontsize=10.5, color="#222222")
    ax.text(0.0, -2.00, "$U_1/N_1 = U_2/N_2 = U_3/N_3$，$U_1 I_1 = U_2 I_2 + U_3 I_3$",
            ha="center", fontsize=9.5, color="#333333")
    ax.set_xlim(-1.2, 2.5)
    ax.set_ylim(-2.25, 1.90)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("一个原边带两个副边：磁通只有一份，电压按匝数分，安匝数相加", fontsize=10)
    return save(fig, "1.17", "txr-multi-secondary", output_dir)


def _link_chain(output_dir: Path | None) -> Path:
    """典型计算七式的链路图：发电站、升压变压器、输电线、降压变压器、用户各管一段。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=11.2, height=3.6)
    w, h, y0 = 1.75, 0.95, 0.80
    boxes = (
        (0.15, "发电站\n输出功率 $P$", PRIMARY),
        (2.45, "升压变压器\n$k_1 = N_1/N_2 < 1$", SKY),
        (4.75, "输电线\n电阻 $R$", ORANGE),
        (7.05, "降压变压器\n$k_2 = N_3/N_4 > 1$", SKY),
        (9.35, "用户\n用电功率", ACCENT),
    )
    for x0, text, color in boxes:
        ax.add_patch(
            FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.04,rounding_size=0.1",
                           facecolor=color, edgecolor="#555555", lw=1.0, alpha=0.22)
        )
        ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=9.5)

    volts = ["$U_1$", "$U_2$", "$U_3$", "$U_4$"]
    for i in range(4):
        x_from = boxes[i][0] + w + 0.05
        x_to = boxes[i + 1][0] - 0.05
        ax.annotate("", xy=(x_to, y0 + h / 2), xytext=(x_from, y0 + h / 2),
                    arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.6))
        ax.text((x_from + x_to) / 2, y0 - 0.10, volts[i], ha="center", va="top", fontsize=10,
                color=PRIMARY)

    notes = (
        (1, 1.98, "$U_2 = U_1 / k_1$"),
        (2, 2.42, "$I = P / U_2$"),
        (2, 1.98, "线损 $= I^2 R$"),
        (3, 1.98, "$U_3 = U_2 - \\Delta U$"),
        (4, 1.98, "$U_4 = U_3 / k_2$"),
    )
    for idx, y, text in notes:
        ax.text(boxes[idx][0] + w / 2, y, text, ha="center", va="center", fontsize=9.5,
                color="#222222")
    ax.text(boxes[2][0] + w / 2, 0.42, "$\\Delta U = I R$", ha="center", va="center",
            fontsize=9.5, color=SECONDARY)
    ax.text(boxes[4][0] + w / 2, 0.42, "用户功率 $= P -$ 线损", ha="center", va="center",
            fontsize=9, color="#222222")

    ax.set_xlim(0.0, 11.25)
    ax.set_ylim(-0.05, 2.75)
    ax.axis("off")
    ax.set_title("一条链看完七个式子：先升压、沿线掉压降、再降压", fontsize=10)
    return save(fig, "1.17", "txr-link-chain", output_dir)


def _example_100mw(output_dir: Path | None) -> Path:
    """算例：P=100 MW、线阻 10 Ω；10 kV 直送 I=10^4 A、损耗 1000 MW；100 kV 输送 I=10^3 A、损耗 10 MW、效率 90%。"""
    fig, (ax1, ax2) = panel_grid(2, width=3.9, height=3.5)
    labels = ["10 kV 直送", "100 kV 升压"]
    colors = [SECONDARY, ACCENT]

    cur = [1.0e4, 1.0e3]
    bars = ax1.bar(labels, cur, color=colors, width=0.5)
    for b, v, t in zip(bars, cur, ["$10^4$ A", "$10^3$ A"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 350, t, ha="center", fontsize=9.5)
    ax1.set_ylim(0, 1.28e4)
    ax1.set_ylabel("输电线电流 (A)")
    ax1.set_title("电流：电压升 10 倍，电流降 10 倍", fontsize=10)
    ax1.grid(True, axis="y", ls="--")

    loss = [1000.0, 10.0]
    bars = ax2.bar(labels, loss, color=colors, width=0.5)
    for b, v, t in zip(bars, loss, ["1000 MW", "10 MW\n（效率 90%）"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 30, t, ha="center", fontsize=9.5)
    ax2.axhline(100.0, color=GREY, ls=":", lw=1.0)
    ax2.text(1.45, 250, "输送功率 100 MW", color=GREY, fontsize=8.5, ha="right")
    ax2.text(0.5, 1450, "损耗是输出的 10 倍，无法输电", ha="center", va="top", fontsize=8.5,
             color=SECONDARY)
    ax2.set_ylim(0, 1500)
    ax2.set_ylabel("线路损耗 (MW)")
    ax2.set_title("损耗：与电流平方成正比，降 100 倍", fontsize=10)
    ax2.grid(True, axis="y", ls="--")

    fig.suptitle("算一遍：100 MW、线阻 10 Ω，升压到 100 kV 后损耗从 1000 MW 降到 10 MW", fontsize=10)
    return save(fig, "1.17", "txr-example-100mw", output_dir)


def _efficiency_budget(output_dir: Path | None) -> Path:
    """输电效率：以 100 MW、100 kV 输送为例，线损 10 MW，用户得到 90 MW，效率 90%。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=2.6)
    ax.barh([0], [90.0], height=0.5, color=ACCENT, alpha=0.55, edgecolor="#555555")
    ax.barh([0], [10.0], left=[90.0], height=0.5, color=SECONDARY, alpha=0.65,
            edgecolor="#555555")
    ax.text(45.0, 0, "用户得到 90 MW（90%）", ha="center", va="center", fontsize=10)
    ax.annotate("线损 10 MW（10%）", xy=(95.0, 0.26), xytext=(62.0, 0.66), fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(0.0, -0.52, "发电站输出 $P$ = 100 MW", fontsize=9.5, color="#333333")
    ax.text(100.0, -0.52, "效率 $\\eta = 1 -$ 线损 $/$ 输出 $= 90$%", fontsize=9.5,
            color=PRIMARY, ha="right")
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.75, 0.95)
    ax.set_yticks([])
    ax.set_xlabel("功率 (MW)")
    ax.set_title("输电效率：发电站输出 100 MW，线损 10 MW，用户拿到 90 MW", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "1.17", "txr-efficiency-budget", output_dir)


def _voltage_classes(output_dir: Path | None) -> Path:
    """按正文表格：110/220/500 kV 与正负 800 kV 直流各自的距离区间与功率区间。"""
    fig, (ax,) = panel_grid(1, width=8.0, height=3.4)
    rows = (
        ("110 kV", 50, 150, "10 ~ 50 MW", SKY),
        ("220 kV", 100, 300, "100 ~ 200 MW", PRIMARY),
        ("500 kV", 200, 600, "500 ~ 1000 MW", ACCENT),
        ("$\\pm$800 kV 直流", 1000, 1350, "> 5000 MW", PURPLE),
    )
    for i, (name, d0, d1, power, color) in enumerate(rows):
        ax.barh([i], [d1 - d0], left=[d0], height=0.5, color=color, alpha=0.65,
                edgecolor="#555555")
        ax.text(d1 + 25, i, power, va="center", ha="left", fontsize=9, color="#333333")
    ax.text(1175, 2.58, "距离 1000 km 以上", ha="center", va="center", fontsize=8.5,
            color=PURPLE)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 1750)
    ax.set_xlabel("典型输送距离 (km)")
    ax.set_title("电压等级越高，能送得越远、送得越多", fontsize=10)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "1.17", "txr-voltage-classes", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _transformer(output_dir),
        _transmission_loss(output_dir),
        _turns_ratio(output_dir),
        _current_ratio(output_dir),
        _flux_emf(output_dir),
        _impedance_reflect(output_dir),
        _multi_secondary(output_dir),
        _link_chain(output_dir),
        _example_100mw(output_dir),
        _efficiency_budget(output_dir),
        _voltage_classes(output_dir),
    ]
