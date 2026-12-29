"""2.7 负反馈放大：闭环框图与四种反馈组态。"""

from pathlib import Path

from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.7"]


def _box(ax, xy, wh, text, color):
    ax.add_patch(
        FancyBboxPatch(
            xy,
            wh[0],
            wh[1],
            boxstyle="round,pad=0.06",
            facecolor="#eef4fb",
            edgecolor=color,
            linewidth=1.3,
        )
    )
    ax.text(xy[0] + wh[0] / 2, xy[1] + wh[1] / 2, text, ha="center", va="center", fontsize=10)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.3):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(arrowstyle="->", color=color, linewidth=lw, shrinkA=0, shrinkB=0),
    )


def _block_diagram(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Circle((2.2, 3.2), 0.34, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.3))
    ax.text(2.05, 3.42, "$+$", fontsize=12, ha="center", va="center")
    ax.text(2.05, 2.93, "$-$", fontsize=12, ha="center", va="center")

    _box(ax, (4.0, 2.6), (2.0, 1.2), "基本放大电路\n$A$", PRIMARY)
    _box(ax, (4.0, 0.9), (2.0, 0.95), "反馈网络\n$F$", SECONDARY)

    _arrow(ax, (0.3, 3.2), (1.86, 3.2))
    ax.text(1.0, 3.4, "$X_i$", fontsize=11, color=OKABE_ITO["black"])
    _arrow(ax, (2.54, 3.2), (4.0, 3.2))
    ax.text(3.28, 3.42, "$X_i-X_f$", fontsize=9.5, ha="center")
    _arrow(ax, (6.0, 3.2), (9.2, 3.2))
    ax.text(8.6, 3.4, "$X_o$", fontsize=11)

    ax.plot([8.0, 8.0], [3.2, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax, (8.0, 1.38), (6.0, 1.38), color=SECONDARY)
    ax.plot([4.0, 1.55], [1.38, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax, (1.55, 1.38), (1.55, 2.9), color=SECONDARY)
    ax.text(3.0, 1.55, "$X_f$", fontsize=11, color=SECONDARY)

    ax.set_title("(a) 负反馈闭环：用误差 $X_i-X_f$ 驱动放大", fontsize=10.5)


def _mini(ax, title, sampling, comparison, effect):
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 2)
    ax.axis("off")
    color = ACCENT if sampling == "电压" else SECONDARY

    ax.text(1.5, 1.88, title, ha="center", va="center", fontsize=9, color=OKABE_ITO["blue"])

    _arrow(ax, (0.08, 1.25), (0.5, 1.25), lw=1.1)
    if comparison == "串联":
        ax.add_patch(Circle((0.62, 1.25), 0.12, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.0))
        ax.text(0.54, 1.36, "$+$", fontsize=7, ha="center")
        ax.text(0.54, 1.1, "$-$", fontsize=7, ha="center")
    else:
        ax.plot([0.62], [1.25], "o", color=OKABE_ITO["black"], markersize=4.5)

    _arrow(ax, (0.76, 1.25), (1.1, 1.25), lw=1.1)
    _box(ax, (1.1, 0.98), (0.85, 0.54), "$A$", PRIMARY)
    _arrow(ax, (1.95, 1.25), (2.9, 1.25), lw=1.1)

    if sampling == "电压":
        ax.plot([2.3, 2.3], [1.25, 0.58], color=color, linewidth=1.1)
        ax.plot([2.3], [1.25], "o", color=color, markersize=4)
    else:
        ax.add_patch(Rectangle((2.18, 1.15), 0.26, 0.2, fill=False, edgecolor=color, linewidth=1.0))
        ax.plot([2.62, 2.62], [1.25, 0.58], color=color, linewidth=1.1)
        ax.plot([2.62], [1.25], "o", color=color, markersize=4)

    ax.add_patch(
        Rectangle((1.15, 0.36), 0.75, 0.26, fill=False, edgecolor=SECONDARY, linewidth=1.1)
    )
    ax.text(1.525, 0.49, "$F$", ha="center", va="center", fontsize=9)
    ax.plot([2.3 if sampling == "电压" else 2.62, 1.9], [0.58, 0.58], color=color, linewidth=1.1)
    ax.plot([1.15, 0.62], [0.49, 0.49], color=color, linewidth=1.1)
    ax.plot([0.62, 0.62], [0.49, 1.13], color=color, linewidth=1.1)

    ax.text(1.5, 0.08, effect, ha="center", va="center", fontsize=7.5, color=OKABE_ITO["black"])


def _configurations(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.2, 4.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.08)

    _block_diagram(fig.add_subplot(gs[0, 0]))

    inner = gs[0, 1].subgridspec(2, 2, wspace=0.04, hspace=0.12)
    panels = [
        ("电压串联", "电压", "串联", "稳定 $v_o$；$R_i\\uparrow$，$R_o\\downarrow$"),
        ("电压并联", "电压", "并联", "稳定 $v_o$；$R_i\\downarrow$，$R_o\\downarrow$"),
        ("电流串联", "电流", "串联", "稳定 $i_o$；$R_i\\uparrow$，$R_o\\uparrow$"),
        ("电流并联", "电流", "并联", "稳定 $i_o$；$R_i\\downarrow$，$R_o\\uparrow$"),
    ]
    for idx, (name, sampling, comparison, effect) in enumerate(panels):
        ax = fig.add_subplot(inner[idx // 2, idx % 2])
        _mini(ax, name, sampling, comparison, effect)

    fig.suptitle("四种负反馈组态：取样决定稳定谁，比较决定输入电阻怎么变", fontsize=11, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return save_svg(fig, "2.7", "feedback-loop-configs", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.7）：框图推导、组态判断流程、开环/闭环对比、算例、
# 稳定裕度与频率补偿
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, circuit, panel_grid, save


def _block_derive(output_dir: Path | None) -> Path:
    """基本框图与闭环增益推导：x_o = A x_d，x_f = F x_o，x_d = x_i - x_f。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9, width_ratios=[1.05, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")

    ax1.add_patch(Circle((2.0, 3.4), 0.32, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.3))
    ax1.text(1.86, 3.6, "$+$", fontsize=11, ha="center", va="center")
    ax1.text(1.86, 3.12, "$-$", fontsize=11, ha="center", va="center")
    _box(ax1, (3.5, 2.8), (2.0, 1.2), "基本放大电路\n$A$", PRIMARY)
    _box(ax1, (3.5, 0.9), (2.0, 0.95), "反馈网络\n$F$", SECONDARY)

    _arrow(ax1, (0.3, 3.4), (1.68, 3.4))
    ax1.text(0.85, 3.62, "$x_i$", fontsize=11)
    _arrow(ax1, (2.32, 3.4), (3.5, 3.4))
    ax1.text(2.9, 3.62, "$x_d$", fontsize=10, ha="center")
    _arrow(ax1, (5.5, 3.4), (9.3, 3.4))
    ax1.text(8.95, 3.62, "$x_o$", fontsize=11)
    ax1.text(7.2, 3.02, "$x_o = A\\,x_d$", fontsize=9, color=PRIMARY, ha="center")

    ax1.plot([8.2, 8.2], [3.4, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax1, (8.2, 1.38), (5.5, 1.38), color=SECONDARY)
    ax1.plot([3.5, 1.35], [1.38, 1.38], color=SECONDARY, linewidth=1.3)
    _arrow(ax1, (1.35, 1.38), (1.35, 3.1), color=SECONDARY)
    ax1.text(6.7, 1.1, "$x_f = F\\,x_o$", fontsize=9, color=SECONDARY, ha="center")
    ax1.text(2.35, 1.58, "$x_f$", fontsize=10, color=SECONDARY)
    ax1.set_title("(a) 三个关系：$x_o=Ax_d$，$x_f=Fx_o$，$x_d=x_i-x_f$", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.4)
    ax2.axis("off")
    ax2.text(0.2, 4.9, "把后两式代入第一式：", fontsize=9.5, color="#333333")
    ax2.text(0.8, 4.05, "$x_o = A\\,(x_i - F\\,x_o)$", fontsize=11.5)
    ax2.text(0.8, 3.2, "$x_o\\,(1 + AF) = A\\,x_i$", fontsize=11.5)
    ax2.text(0.2, 2.5, "两边相除，得到闭环增益：", fontsize=9.5, color="#333333")
    ax2.text(1.0, 1.55, "$A_f = \\dfrac{x_o}{x_i} = \\dfrac{A}{1 + AF}$", fontsize=14, color=PRIMARY)
    ax2.text(0.2, 0.45, "环路增益 $AF$：信号绕一圈回来的放大倍数\n反馈深度 $1+AF$：把 $A$ 压小的倍数", fontsize=8.6, color="#555555")
    ax2.set_title("(b) 消去中间量 $x_d$、$x_f$", fontsize=9.5)
    return save(fig, "2.7", "feedback-block-derive", output_dir)


def _classify_flow(output_dir: Path | None) -> Path:
    """反馈类型判断四步流程，配同相放大器上的瞬时极性标注。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.4, width_ratios=[1.2, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 11.2)
    ax1.axis("off")
    steps = [
        ("① 找反馈网络", "连接输出与输入的元件\n（如跨接的 $R_f$）", PRIMARY),
        ("② 瞬时极性法定正负", "设输入瞬时为正，沿正向通路逐级推\n再看反馈回来的信号：削弱输入 = 负反馈", SECONDARY),
        ("③ 判取样：输出短路", "令 $v_o=0$：反馈消失 = 电压反馈\n反馈仍在 = 电流反馈", ACCENT),
        ("④ 判比较：看汇合点", "反馈与输入在同一节点汇合 = 并联\n分别接输入两端 = 串联", OKABE_ITO["orange"]),
    ]
    y = 8.7
    for title, body, color in steps:
        ax1.add_patch(
            FancyBboxPatch((0.5, y), 9.0, 1.75, boxstyle="round,pad=0.08",
                           facecolor="#eef4fb", edgecolor=color, linewidth=1.3)
        )
        ax1.text(5.0, y + 1.35, title, ha="center", va="center", fontsize=9.5, color=color)
        ax1.text(5.0, y + 0.62, body, ha="center", va="center", fontsize=8.2, color="#222222")
        if y > 1.5:
            _arrow(ax1, (5.0, y - 0.08), (5.0, y - 0.68), color="#555555", lw=1.2)
        y -= 2.45
    ax1.set_title("(a) 四步判断反馈组态", fontsize=10)

    def amp(d):
        op = d.add(elm.Opamp().at((0, 0)))
        d.add(elm.Line().at(op.in2).left().to((-0.4, -0.625)))
        d.add(elm.Line().at((-0.4, -0.625)).down().to((-0.4, -1.3)))
        d.add(elm.Line().at((-0.4, -1.3)).left().to((-2.4, -1.3)))
        d.add(elm.SourceV().at((-2.4, -2.6)).up().to((-2.4, -1.3)).label("$v_i$", loc="left"))
        d.add(elm.Ground().at((-2.4, -2.6)))
        d.add(elm.Line().at(op.in1).left().to((-1.2, 0.625)))
        d.add(elm.Dot().at((-1.2, 0.625)))
        d.add(elm.Resistor().at((-1.2, 0.625)).down().to((-1.2, -0.25)).label("$R_1$", loc="bottom"))
        d.add(elm.Ground().at((-1.2, -0.25)))
        d.add(elm.Line().at(op.out).right().to((4.4, 0)))
        d.add(elm.Dot(open=True).at((4.4, 0)))
        d.add(elm.Label().at((4.75, 0.32)).label("$v_o$"))
        d.add(elm.Line().at((3.6, 0)).up().to((3.6, 2.1)))
        d.add(elm.Line().at((3.6, 2.1)).left().to((-1.2, 2.1)))
        d.add(elm.Resistor().at((-1.2, 2.1)).down().to((-1.2, 0.625)).label("$R_f$", loc="top"))
        d.add(elm.Label().at((-2.75, -1.0)).label("$+$", color=PRIMARY))
        d.add(elm.Label().at((-1.72, 1.0)).label("$+$", color=PRIMARY))
        d.add(elm.Label().at((3.9, 0.45)).label("$+$", color=PRIMARY))
        d.add(elm.Label().at((0.4, -1.95)).label("反馈回到反相端，削弱净输入：负反馈", color=OKABE_ITO["grey"]))

    circuit(ax2, amp)
    ax2.set_title("(b) 同相放大器：设输入为 $+$ 逐级推极性", fontsize=10)
    return save(fig, "2.7", "feedback-classify-flow", output_dir)


def _af_response(f, A0, poles, zeros=()):
    """环路增益 AF(f)：各极点、零点一阶因子的乘积。"""
    h = np.full_like(f, A0, dtype=complex)
    for p in poles:
        h = h / (1 + 1j * f / p)
    for z in zeros:
        h = h * (1 + 1j * f / z)
    return h


def _cross_margins(f, mag, phase):
    """由幅频、相频曲线读出 (穿越频率 fc, 相位裕度 pm, -180° 频率 fg, 增益裕度 gm)。"""
    ic = int(np.where(np.diff(np.sign(mag)))[0][0])
    ig = int(np.where(np.diff(np.sign(phase + 180)))[0][0])
    return f[ic], 180.0 + phase[ic], f[ig], -mag[ig]


def _open_closed_bw(output_dir: Path | None) -> Path:
    """开环与闭环幅频：A0=1000（60 dB）、fH=1 kHz、F=0.01，闭环 90.9 倍（39.2 dB）、fHf=11 kHz。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.9)
    f = np.logspace(1, 6, 1200)
    A0, fH, F = 1000.0, 1e3, 0.01
    a = A0 / (1 + 1j * f / fH)
    af = a / (1 + F * a)
    mag_a = 20 * np.log10(np.abs(a))
    mag_af = 20 * np.log10(np.abs(af))

    ax.semilogx(f, mag_a, color=PRIMARY, lw=1.9, label="开环 $A$：60 dB，$f_H$=1 kHz")
    ax.semilogx(f, mag_af, color=SECONDARY, lw=1.9, label="闭环 $A_f$：39.2 dB，$f_{Hf}$=11 kHz")
    ax.axhline(40, color=GREY, ls=":", lw=1.0)
    ax.text(1.3e1, 33.5, "$1/F$=100（40 dB）：深反馈时的理想闭环增益", fontsize=8.5, color="#555555")
    ax.axvline(1e3, color=GREY, ls="--", lw=0.8)
    ax.axvline(1.1e4, color=GREY, ls="--", lw=0.8)

    ax.annotate("开环 -3 dB：$f_H$=1 kHz", xy=(1e3, 57.0), xytext=(1.3e1, 64.5), fontsize=8.5, color=PRIMARY,
                va="center", arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([1e3], [57.0], "o", color=PRIMARY, ms=5)
    ax.annotate("闭环 -3 dB：$f_{Hf}$=11 kHz", xy=(1.1e4, 36.2), xytext=(1.3e4, 13), fontsize=8.5, color=SECONDARY,
                va="center", arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([1.1e4], [36.2], "o", color=SECONDARY, ms=5)
    ax.annotate("", xy=(100, 60), xytext=(100, 39.2),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax.text(128, 49, "增益降 11 倍\n（-20.8 dB）", fontsize=8.8, color=ORANGE, va="center")
    ax.annotate("", xy=(1.1e4, 31), xytext=(1e3, 31),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    ax.text(3.3e3, 26.5, "带宽宽 11 倍：1 kHz 到 11 kHz", fontsize=8.8, color=GREEN, ha="center")
    ax.text(1.3e1, 6, "增益带宽积不变：\n1000×1 kHz = 90.9×11 kHz = 1 MHz", fontsize=8.8, color="#555555")

    ax.set_xlim(10, 1e6)
    ax.set_ylim(0, 70)
    ax.set_xlabel("频率 $f$ (Hz)")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("负反馈：增益降 11 倍，带宽宽 11 倍，两者乘积不变", fontsize=10)
    return save(fig, "2.7", "open-closed-bandwidth", output_dir)


def _closed_loop_distortion(output_dir: Path | None) -> Path:
    """同一输出峰值 9 V：开环削顶失真约 12%，闭环 F=0.05 失真约 2.9%。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=6.8, height=2.5)
    a0, vsat, F = 100.0, 10.0, 0.05
    th = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    deg = np.degrees(th)

    def amp(u):
        return vsat * np.tanh(a0 * u / vsat)

    def closed(vi):
        lo = np.full_like(vi, -vsat)
        hi = np.full_like(vi, vsat)
        for _ in range(60):
            mid = (lo + hi) / 2
            val = amp(vi - F * mid)
            lo = np.where(val - mid > 0, mid, lo)
            hi = np.where(val - mid > 0, hi, mid)
        return (lo + hi) / 2

    def thd(v):
        spec = np.abs(np.fft.rfft(v))
        return 100.0 * np.sqrt(np.sum(spec[2:21] ** 2)) / spec[1]

    peak = 9.0
    amp_ol = np.arctanh(peak / vsat) / (a0 / vsat)
    v_ol = amp(amp_ol * np.sin(th))
    lo, hi = 0.0, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if closed(mid * np.sin(th)).max() < peak:
            lo = mid
        else:
            hi = mid
    amp_cl = (lo + hi) / 2
    v_cl = closed(amp_cl * np.sin(th))

    ref = peak * np.sin(th)
    panels = (
        (ax1, v_ol, PRIMARY, "(a) 开环：A=100，输入 0.147 V，峰值 9 V 被削平，失真约 %.0f%%" % thd(v_ol)),
        (ax2, v_cl, SECONDARY, "(b) 闭环：F=0.05，输入 0.597 V，同峰值接近正弦，失真约 %.1f%%" % thd(v_cl)),
    )
    for ax, v, color, title in panels:
        ax.plot(deg, ref, color=GREY, ls="--", lw=1.0, label="理想正弦")
        ax.plot(deg, v, color=color, lw=1.8, label="实际输出")
        ax.axhline(vsat, color=ORANGE, ls=":", lw=0.9)
        ax.axhline(-vsat, color=ORANGE, ls=":", lw=0.9)
        ax.set_xlim(0, 360)
        ax.set_ylim(-11.5, 12.5)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.set_xlabel("相位 (°)")
        ax.set_ylabel("输出 (V)")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")
    ax1.text(4, 10.6, "限幅线 10 V", ha="left", fontsize=8, color=ORANGE)
    ax1.legend(loc="lower left", frameon=False, fontsize=8)
    return save(fig, "2.7", "closed-loop-distortion", output_dir)


def _deep_feedback_example(output_dir: Path | None) -> Path:
    """算一遍：同相放大器 R_f=190 kΩ、R_1=10 kΩ，F_v=0.05，A_vf≈1/F_v=20。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.05, 1.0])

    def amp(d):
        op = d.add(elm.Opamp().at((0, 0)).label("$A$"))
        d.add(elm.Line().at(op.in2).left().to((-0.4, -0.625)))
        d.add(elm.Line().at((-0.4, -0.625)).down().to((-0.4, -1.3)))
        d.add(elm.Line().at((-0.4, -1.3)).left().to((-2.4, -1.3)))
        d.add(elm.SourceV().at((-2.4, -2.6)).up().to((-2.4, -1.3)).label("$v_i$", loc="left"))
        d.add(elm.Ground().at((-2.4, -2.6)))
        d.add(elm.Line().at(op.in1).left().to((-1.2, 0.625)))
        d.add(elm.Dot().at((-1.2, 0.625)))
        d.add(elm.Resistor().at((-1.2, 0.625)).down().to((-1.2, -0.25)).label("$R_1$=10 kΩ"))
        d.add(elm.Ground().at((-1.2, -0.25)))
        d.add(elm.Line().at(op.out).right().to((4.4, 0)))
        d.add(elm.Dot(open=True).at((4.4, 0)))
        d.add(elm.Label().at((4.75, 0.35)).label("$v_o$"))
        d.add(elm.Line().at((3.6, 0)).up().to((3.6, 2.1)))
        d.add(elm.Line().at((3.6, 2.1)).left().to((-1.2, 2.1)))
        d.add(elm.Resistor().at((-1.2, 2.1)).down().to((-1.2, 0.625)).label("$R_f$=190 kΩ", loc="top"))

    circuit(ax1, amp)
    ax1.set_title("(a) 同相放大电路：电压串联负反馈", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(0.1, 9.4, "① 判组态", fontsize=9.5, color=PRIMARY)
    ax2.text(0.1, 8.7, "$R_f$ 取自输出端 $\\to$ 电压反馈\n与输入串联比较 $\\to$ 串联反馈\n故为电压串联负反馈", fontsize=8.8, color="#333333", va="top")
    ax2.text(0.1, 6.1, "② 虚短虚断", fontsize=9.5, color=PRIMARY)
    ax2.text(0.1, 5.4, "$v_- \\approx v_+ = v_i$，$i_- = 0$\n$\\dfrac{v_-}{R_1} = \\dfrac{v_o - v_-}{R_f}$", fontsize=9.5, color="#333333", va="top")
    ax2.text(0.1, 3.1, "③ 反馈系数与闭环增益", fontsize=9.5, color=PRIMARY)
    ax2.text(0.1, 2.4, "$F_v = \\dfrac{R_1}{R_1+R_f} = \\dfrac{10}{200} = 0.05$", fontsize=10, color="#333333", va="top")
    ax2.text(0.1, 0.95, "$A_{vf} \\approx 1/F_v = 20$，$v_o = 20\\,v_i$", fontsize=10.5, color=SECONDARY, va="top",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#eef4fb", edgecolor=PRIMARY, lw=1.1))
    ax2.set_title("(b) 三步估算：闭环增益由反馈网络定", fontsize=10)
    return save(fig, "2.7", "deep-feedback-example", output_dir)


def _loop_margins(output_dir: Path | None) -> Path:
    """环路增益波特图与稳定裕度：A0=60 dB、极点 1 kHz / 300 kHz / 3 MHz，读得 pm≈22°、gm≈10 dB。"""
    fig, (axm, axp) = panel_grid(2, ncols=1, width=6.8, height=2.7, sharex=True,
                                 gridspec_kw={"height_ratios": [1.35, 1.0]})
    f = np.logspace(1, 7, 1200)
    h = _af_response(f, 1000.0, (1e3, 3e5, 3e6))
    mag = 20 * np.log10(np.abs(h))
    phase = np.degrees(np.unwrap(np.angle(h)))
    fc, pm, fg, gm = _cross_margins(f, mag, phase)
    ph_fc = phase[int(np.argmin(np.abs(f - fc)))]

    axm.semilogx(f, mag, color=PRIMARY, lw=1.8)
    axm.axhline(0, color=GREY, lw=0.8)
    axm.axvline(fc, color=GREEN, ls="--", lw=1.0)
    axm.axvline(fg, color=ORANGE, ls="--", lw=1.0)
    axm.annotate("", xy=(fg, 0), xytext=(fg, -gm),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    axm.text(fg * 1.15, 10, "增益裕度\n$G_m$=%.0f dB" % gm, color=ORANGE, fontsize=9, va="center")
    axm.text(fc * 0.85, 50, "$|AF|=1$ 的穿越频率\n$f_c$=%.0f kHz" % (fc / 1e3), color=GREEN, fontsize=9, ha="right")
    axm.text(fg * 0.85, -50, "$\\varphi=-180^\\circ$ 的频率\n$f_g$=%.0f kHz" % (fg / 1e3), color=ORANGE, fontsize=9, ha="right")
    axm.set_xlim(10, 1e7)
    axm.set_ylim(-62, 70)
    axm.set_ylabel("环路增益 $|AF|$ (dB)")
    axm.set_title("环路增益波特图：两个穿越点各读一个裕度", fontsize=10)
    axm.grid(True, which="both", ls="--")

    axp.semilogx(f, phase, color=SECONDARY, lw=1.8)
    axp.axhline(-180, color=GREY, ls="--", lw=0.9)
    axp.axhline(-135, color=GREEN, ls=":", lw=1.1)
    axp.text(1.3e1, -131, "45° 要求线：$\\varphi_m \\geq 45^\\circ$（穿越处相位高于 $-135^\\circ$）",
             color=GREEN, fontsize=8.5, va="bottom")
    axp.axvline(fc, color=GREEN, ls="--", lw=1.0)
    axp.axvline(fg, color=ORANGE, ls="--", lw=1.0)
    axp.annotate("", xy=(fc, -180), xytext=(fc, ph_fc),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.3))
    axp.annotate("相位裕度 $\\varphi_m$=%.0f°，小于 45°" % pm, xy=(fc, (-180 + ph_fc) / 2),
                 xytext=(fc * 0.35, -238), fontsize=9, color=GREEN, ha="right",
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    axp.set_xlim(10, 1e7)
    axp.set_ylim(-285, 20)
    axp.set_yticks([-270, -225, -180, -135, -90, -45, 0])
    axp.set_ylabel("相位 (°)")
    axp.set_xlabel("频率 $f$ (Hz)")
    axp.grid(True, which="both", ls="--")
    return save(fig, "2.7", "loop-gain-margins", output_dir)


def _compensation(output_dir: Path | None) -> Path:
    """频率补偿对比：滞后补偿把主极点 1 kHz 移到 100 Hz；超前补偿加零点 300 kHz、极点 2 MHz。"""
    fig, (axm, axp) = panel_grid(2, ncols=1, width=6.8, height=2.8, sharex=True,
                                 gridspec_kw={"height_ratios": [1.35, 1.0]})
    f = np.logspace(1, 7, 1200)
    cases = (
        ("补偿前：三个极点", (1e3, 3e5, 3e6), (), SECONDARY, "-"),
        ("滞后补偿后：主极点移到 100 Hz", (100.0, 3e5, 3e6), (), PRIMARY, "-"),
        ("超前补偿：零点 300 kHz、极点 2 MHz", (1e3, 3e5, 3e6, 2e6), (3e5,), GREEN, "--"),
    )
    info = []
    for name, poles, zeros, color, ls in cases:
        h = _af_response(f, 1000.0, poles, zeros)
        mag = 20 * np.log10(np.abs(h))
        phase = np.degrees(np.unwrap(np.angle(h)))
        fc, pm, _fg, _gm = _cross_margins(f, mag, phase)
        ph_fc = phase[int(np.argmin(np.abs(f - fc)))]
        info.append((color, fc, pm, ph_fc))
        axm.semilogx(f, mag, color=color, ls=ls, lw=1.7, label=name)
        axm.plot([fc], [0], "o", color=color, ms=5)
        axp.semilogx(f, phase, color=color, ls=ls, lw=1.7)
        axp.annotate("", xy=(fc, -180), xytext=(fc, ph_fc),
                     arrowprops=dict(arrowstyle="<->", color=color, lw=1.2))
        axp.axvline(fc, color=color, ls=":", lw=0.8)

    axm.axhline(0, color=GREY, lw=0.8)
    axm.annotate("补偿前穿越处 -40 dB/dec", xy=(info[0][1], 0), xytext=(2.2e6, 24),
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    axm.annotate("滞后补偿后穿越处 -20 dB/dec", xy=(info[1][1], 0), xytext=(info[1][1] * 0.05, -28),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axm.annotate("主极点 1 kHz 移到 100 Hz", xy=(100, 56), xytext=(1.3e2, 22),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axm.set_xlim(10, 1e7)
    axm.set_ylim(-70, 70)
    axm.set_ylabel("环路增益 $|AF|$ (dB)")
    axm.set_title("频率补偿前后：穿越处的斜率从 -40 dB/dec 变成 -20 dB/dec", fontsize=10)
    axm.grid(True, which="both", ls="--")
    axm.legend(loc="lower left", frameon=False, fontsize=8)

    axp.axhline(-180, color=GREY, ls="--", lw=0.9)
    axp.axhline(-135, color=GREY, ls=":", lw=1.0)
    axp.text(1.3e1, -131, "45° 要求线（-135°）", color="#555555", fontsize=8.5, va="bottom")
    pm_lines = (
        ("补偿前：$\\varphi_m$=%.0f°（不合格）" % info[0][2], info[0][0], -205),
        ("滞后补偿后：$\\varphi_m$=%.0f°（合格）" % info[1][2], info[1][0], -232),
        ("超前补偿：$\\varphi_m$=%.0f°（合格）" % info[2][2], info[2][0], -259),
    )
    for text, color, ty in pm_lines:
        axp.text(1.3e1, ty, text, fontsize=8.8, color=color, va="center")
    axp.set_xlim(10, 1e7)
    axp.set_ylim(-285, 20)
    axp.set_yticks([-270, -225, -180, -135, -90, -45, 0])
    axp.set_ylabel("相位 (°)")
    axp.set_xlabel("频率 $f$ (Hz)")
    axp.grid(True, which="both", ls="--")
    return save(fig, "2.7", "compensation-bode", output_dir)


def _feedback_classification(output_dir: Path | None) -> Path:
    """反馈的三种分类：极性（正/负）、取样（电压/电流）、比较（串联/并联）。"""
    fig, axes = panel_grid(3, ncols=1, width=6.8, height=2.1)

    ax = axes[0]
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("(a) 按极性：反馈增强还是削弱净输入", fontsize=9.5, loc="left")
    for x0, positive in ((0.0, True), (10.0, False)):
        color = SECONDARY if positive else PRIMARY
        name = "正反馈" if positive else "负反馈"
        ax.text(x0 + 0.2, 4.55, name, fontsize=9.5, color=color)
        ax.add_patch(Circle((x0 + 2.0, 3.0), 0.32, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.2))
        ax.text(x0 + 1.84, 3.22, "$+$", fontsize=10, ha="center", va="center")
        ax.text(x0 + 1.84, 2.74, "$+$" if positive else "$-$", fontsize=10, ha="center", va="center")
        _arrow(ax, (x0 + 0.25, 3.0), (x0 + 1.68, 3.0))
        ax.text(x0 + 0.85, 3.3, "$x_i$", fontsize=10)
        _arrow(ax, (x0 + 2.32, 3.0), (x0 + 3.6, 3.0))
        _box(ax, (x0 + 3.6, 2.55), (1.3, 0.9), "$A$", color)
        _arrow(ax, (x0 + 4.9, 3.0), (x0 + 8.7, 3.0))
        ax.text(x0 + 8.35, 3.3, "$x_o$", fontsize=10)
        ax.plot([x0 + 7.8, x0 + 7.8], [3.0, 1.55], color=SECONDARY, lw=1.2)
        ax.plot([x0 + 7.8, x0 + 5.0], [1.55, 1.55], color=SECONDARY, lw=1.2)
        _box(ax, (x0 + 3.6, 1.3), (1.3, 0.5), "$F$", SECONDARY)
        ax.plot([x0 + 3.6, x0 + 2.0], [1.55, 1.55], color=SECONDARY, lw=1.2)
        _arrow(ax, (x0 + 2.0, 1.55), (x0 + 2.0, 2.68), color=SECONDARY, lw=1.2)
        ax.text(x0 + 5.4, 1.82, "$x_f$", fontsize=9.5, color=SECONDARY)
        if positive:
            ax.text(x0 + 0.2, 0.4, "$x_d=x_i+x_f$，$A_f=\\dfrac{A}{1-AF}$ 增大，用于振荡器", fontsize=8.3)
        else:
            ax.text(x0 + 0.2, 0.4, "$x_d=x_i-x_f$，$A_f=\\dfrac{A}{1+AF}$ 减小，用于放大器", fontsize=8.3)

    ax = axes[1]
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("(b) 按取样：反馈取自输出电压还是输出电流", fontsize=9.5, loc="left")
    for x0, is_voltage in ((0.0, True), (10.0, False)):
        color = ACCENT if is_voltage else SECONDARY
        ax.text(x0 + 0.2, 4.55, "电压取样" if is_voltage else "电流取样", fontsize=9.5, color=color)
        _box(ax, (x0 + 0.6, 2.35), (1.4, 1.0), "$A$", PRIMARY)
        if is_voltage:
            _arrow(ax, (x0 + 2.0, 2.85), (x0 + 8.5, 2.85))
            ax.text(x0 + 8.0, 3.18, "$v_o$", fontsize=10)
            ax.plot([x0 + 7.0], [2.85], "o", color=color, ms=4.5)
            ax.plot([x0 + 7.0, x0 + 7.0], [2.85, 1.85], color=color, lw=1.2)
            _box(ax, (x0 + 6.3, 1.35), (1.4, 0.5), "$F$", color)
            ax.plot([x0 + 7.0, x0 + 7.0], [1.35, 0.85], color=color, lw=1.2)
            ax.plot([x0 + 6.55, x0 + 7.45], [0.85, 0.85], color=color, lw=1.1)
            ax.plot([x0 + 6.72, x0 + 7.28], [0.72, 0.72], color=color, lw=1.1)
            ax.text(x0 + 0.2, 0.3, "并联在输出端：$x_f\\propto v_o$，$v_o=0$ 时反馈消失", fontsize=8.3)
        else:
            _arrow(ax, (x0 + 2.0, 2.85), (x0 + 3.6, 2.85))
            _box(ax, (x0 + 3.6, 2.6), (1.4, 0.5), "$F$", color)
            _arrow(ax, (x0 + 5.0, 2.85), (x0 + 8.5, 2.85))
            ax.text(x0 + 8.0, 3.18, "$i_o$", fontsize=10)
            ax.text(x0 + 0.2, 0.3, "串联在输出回路：$x_f\\propto i_o$，$v_o=0$ 时反馈仍在", fontsize=8.3)

    ax = axes[2]
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("(c) 按比较：反馈与输入在输入回路串联还是节点并联", fontsize=9.5, loc="left")
    for x0, series in ((0.0, True), (10.0, False)):
        color = PRIMARY if series else ORANGE
        ax.text(x0 + 0.2, 4.55, "串联比较（电压相减）" if series else "并联比较（电流相减）", fontsize=9.5, color=color)
        if series:
            ax.add_patch(Circle((x0 + 2.0, 2.85), 0.3, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.2))
            ax.text(x0 + 1.86, 3.05, "$+$", fontsize=9.5, ha="center", va="center")
            ax.text(x0 + 1.86, 2.6, "$-$", fontsize=9.5, ha="center", va="center")
            _arrow(ax, (x0 + 0.25, 2.85), (x0 + 1.7, 2.85))
            ax.text(x0 + 0.85, 3.15, "$x_i$", fontsize=10)
            _arrow(ax, (x0 + 2.3, 2.85), (x0 + 3.5, 2.85))
        else:
            ax.plot([x0 + 2.0], [2.85], "o", color=OKABE_ITO["black"], ms=5)
            _arrow(ax, (x0 + 0.25, 2.85), (x0 + 1.85, 2.85))
            ax.text(x0 + 0.85, 3.15, "$x_i$", fontsize=10)
            _arrow(ax, (x0 + 2.15, 2.85), (x0 + 3.5, 2.85))
        _box(ax, (x0 + 3.5, 2.4), (1.4, 0.9), "$A$", PRIMARY)
        _arrow(ax, (x0 + 4.9, 2.85), (x0 + 8.5, 2.85))
        ax.text(x0 + 8.05, 3.15, "$x_o$", fontsize=10)
        ax.plot([x0 + 7.6, x0 + 7.6], [2.85, 1.45], color=SECONDARY, lw=1.2)
        ax.plot([x0 + 7.6, x0 + 2.0], [1.45, 1.45], color=SECONDARY, lw=1.2)
        _arrow(ax, (x0 + 2.0, 1.45), (x0 + 2.0, 2.52), color=SECONDARY, lw=1.2)
        ax.text(x0 + 4.2, 1.72, "$x_f$", fontsize=9.5, color=SECONDARY)
        ax.text(x0 + 0.2, 0.3, "输入回路串入 $x_f$：输入电阻增大" if series else "输入节点并上 $x_f$：输入电阻减小",
                fontsize=8.3)
    return save(fig, "2.7", "feedback-classification", output_dir)


def _feedback_resistance(output_dir: Path | None) -> Path:
    """输入/输出电阻随环路增益 AF 的变化：串联/电流抬升，并联/电压压低。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    af = np.linspace(0, 20, 400)
    mark_af = 10.0

    ax1.plot(af, 1 + af, color=PRIMARY, lw=1.9, label="串联：$R_{if}=R_i(1+AF)$（增大）")
    ax1.plot(af, 1 / (1 + af), color=SECONDARY, lw=1.9, label="并联：$R_{if}=R_i/(1+AF)$（减小）")
    ax1.axhline(1, color=GREY, ls="--", lw=0.9)
    ax1.axvline(mark_af, color=GREY, ls=":", lw=0.9)
    ax1.plot([mark_af], [11], "o", color=PRIMARY, ms=5)
    ax1.plot([mark_af], [1 / 11], "o", color=SECONDARY, ms=5)
    ax1.annotate("AF=10：11 倍", xy=(mark_af, 11), xytext=(10.8, 16.5), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("AF=10：1/11", xy=(mark_af, 1 / 11), xytext=(11.0, 4.5), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 20)
    ax1.set_ylim(0, 23)
    ax1.set_xlabel("环路增益 $AF$")
    ax1.set_ylabel("$R_{if}/R_i$")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)
    ax1.set_title("(a) 输入电阻：串联抬升，并联压低", fontsize=9.5)

    ax2.plot(af, 1 / (1 + af), color=PRIMARY, lw=1.9, label="电压反馈：$R_{of}=R_o/(1+AF)$（减小）")
    ax2.plot(af, 1 + af, color=SECONDARY, lw=1.9, label="电流反馈：$R_{of}=R_o(1+AF)$（增大）")
    ax2.axhline(1, color=GREY, ls="--", lw=0.9)
    ax2.axvline(mark_af, color=GREY, ls=":", lw=0.9)
    ax2.plot([mark_af], [1 / 11], "o", color=PRIMARY, ms=5)
    ax2.plot([mark_af], [11], "o", color=SECONDARY, ms=5)
    ax2.annotate("AF=10：1/11", xy=(mark_af, 1 / 11), xytext=(10.8, 4.5), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("AF=10：11 倍", xy=(mark_af, 11), xytext=(10.8, 16.5), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 20)
    ax2.set_ylim(0, 23)
    ax2.set_xlabel("环路增益 $AF$")
    ax2.set_ylabel("$R_{of}/R_o$")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("(b) 输出电阻：电压反馈压低，电流反馈抬升", fontsize=9.5)
    return save(fig, "2.7", "feedback-resistance-rules", output_dir)


def _deep_feedback_configs(output_dir: Path | None) -> Path:
    """深度负反馈：x_f 约等于 x_i，闭环增益由反馈网络定；四种组态的 Af 表达式。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.8, width_ratios=[0.95, 1.3])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 9)
    ax1.axis("off")
    ax1.set_title("(a) 深度负反馈：误差趋零，$x_f \\approx x_i$", fontsize=9.5)
    _arrow(ax1, (0.3, 6.2), (1.68, 6.2))
    ax1.text(0.75, 6.55, "$x_i$", fontsize=10)
    ax1.add_patch(Circle((2.0, 6.2), 0.32, fill=False, edgecolor=OKABE_ITO["black"], linewidth=1.2))
    ax1.text(1.84, 6.42, "$+$", fontsize=10, ha="center", va="center")
    ax1.text(1.84, 5.94, "$-$", fontsize=10, ha="center", va="center")
    _arrow(ax1, (2.32, 6.2), (3.4, 6.2))
    ax1.text(2.85, 6.55, "$x_d \\approx 0$", fontsize=8.8, ha="center")
    _box(ax1, (3.4, 5.7), (1.7, 1.0), "基本放大\n$A \\gg 1$", PRIMARY)
    _arrow(ax1, (5.1, 6.2), (9.3, 6.2))
    ax1.text(8.7, 6.55, "$x_o$", fontsize=10)
    ax1.plot([8.2, 8.2], [6.2, 3.6], color=SECONDARY, lw=1.2)
    ax1.plot([8.2, 5.1], [3.6, 3.6], color=SECONDARY, lw=1.2)
    _box(ax1, (3.4, 3.35), (1.7, 0.5), "反馈网络 $F$", SECONDARY)
    ax1.plot([3.4, 1.5], [3.6, 3.6], color=SECONDARY, lw=1.2)
    _arrow(ax1, (1.5, 3.6), (1.5, 5.9), color=SECONDARY, lw=1.2)
    ax1.text(6.0, 3.9, "$x_f$", fontsize=9.5, color=SECONDARY)
    ax1.text(0.4, 1.75, "$A_f=\\dfrac{x_o}{x_i}=\\dfrac{A}{1+AF}\\approx\\dfrac{1}{F}$",
             fontsize=13.5, color=PRIMARY)
    ax1.text(0.3, 0.55, "条件：$1+AF \\gg 1$\n运放中体现为虚短 $v_+ \\approx v_-$、虚断 $i_+ = i_- = 0$",
             fontsize=8.3, color="#555555")

    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("(b) 四种组态的深度负反馈增益", fontsize=9.5)
    cards = [
        (0.2, 5.2, "电压串联：$v_i \\to v_o$", PRIMARY,
         "$A_{vf} \\approx \\dfrac{1}{F_v} = \\dfrac{R_1+R_f}{R_1} = 1+\\dfrac{R_f}{R_1}$",
         "例：$R_f$=190 k$\\Omega$，$R_1$=10 k$\\Omega$ $\\to$ 20"),
        (6.2, 5.2, "电压并联：$i_i \\to v_o$", SECONDARY,
         "$A_{rf} \\approx \\dfrac{1}{F_g} = -R_f$",
         "互阻，单位 $\\Omega$；$R_f$ 越大增益越大"),
        (0.2, 0.4, "电流串联：$v_i \\to i_o$", ACCENT,
         "$A_{gf} \\approx \\dfrac{1}{F_r} = \\dfrac{1}{R_f}$",
         "互导，单位 S；$R_f$ 越大增益越小"),
        (6.2, 0.4, "电流并联：$i_i \\to i_o$", ORANGE,
         "$A_{if} \\approx \\dfrac{1}{F_i} = 1+\\dfrac{R_f}{R_1}$",
         "电流比，无量纲；由 $R_f/R_1$ 定"),
    ]
    for x0, y0, title, color, formula, note in cards:
        ax2.add_patch(
            FancyBboxPatch((x0, y0), 5.6, 4.4, boxstyle="round,pad=0.08",
                           facecolor="#eef4fb", edgecolor=color, linewidth=1.2)
        )
        ax2.text(x0 + 0.25, y0 + 3.85, title, fontsize=8.8, color=color, va="center")
        ax2.text(x0 + 0.25, y0 + 2.35, formula, fontsize=10.5, color="#222222", va="center")
        ax2.text(x0 + 0.25, y0 + 0.65, note, fontsize=8.0, color="#555555", va="center")
    return save(fig, "2.7", "deep-feedback-configs", output_dir)


def _self_oscillation(output_dir: Path | None) -> Path:
    """自激振荡：|AF|=1 且相位 ±(2n+1)π 时等幅；小于 1 衰减、大于 1 增幅后被限幅。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(np.cos(th), np.sin(th), color=GREY, lw=1.0)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    for r, color, label, dy in ((0.8, GREEN, "0.8", 0.16), (1.0, ORANGE, "1.0", -0.2),
                                (1.25, SECONDARY, "1.25", 0.16)):
        ax1.plot([-r], [0], "o", color=color, ms=6)
        ax1.text(-r, dy, label, ha="center", va="bottom" if dy > 0 else "top", fontsize=8, color=color)
    ax1.annotate("", xy=(-1.0, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.0))
    ax1.text(-0.35, 0.1, "$|AF|=1$", fontsize=9, color=ORANGE)
    ax1.text(-1.65, 1.2, "临界点 $AF=-1$", fontsize=8.8, color=ORANGE, va="center")
    ax1.text(-1.65, -1.45, "幅度条件：$|AF|=1$\n相位条件：$\\varphi_{AF}=\\pm(2n+1)\\pi$\n负实轴上：0.8 衰减、1.0 等幅、1.25 增幅",
             fontsize=8.0, color="#333333", va="top")
    ax1.set_xlim(-1.7, 1.5)
    ax1.set_ylim(-2.35, 1.5)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel("实部")
    ax1.set_ylabel("虚部")
    ax1.grid(True, ls=":")
    ax1.set_title("(a) 复平面：绕一圈回到 -1 就满足自激条件", fontsize=9.5)

    t = np.linspace(0, 8, 1200)
    amp0 = 0.25
    for k, color, ls, label in ((0.8, GREEN, "-", "AF=0.8：振荡衰减"), (1.0, ORANGE, "-", "AF=1：等幅振荡"),
                                (1.2, SECONDARY, "--", "AF=1.2：增幅后被限幅")):
        env = amp0 * k ** t
        y = np.clip(env * np.sin(2 * np.pi * t), -1, 1)
        ax2.plot(t, y, color=color, ls=ls, lw=1.5, label=label)
    ax2.axhline(1, color=GREY, ls=":", lw=0.9)
    ax2.axhline(-1, color=GREY, ls=":", lw=0.9)
    ax2.text(0.2, 1.06, "限幅线（电源电压）", fontsize=8, color="#555555")
    ax2.set_xlim(0, 8)
    ax2.set_ylim(-1.45, 1.45)
    ax2.set_xlabel("时间（以振荡周期 $T$ 为单位）")
    ax2.set_ylabel("输出（相对幅度）")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, frameon=False, fontsize=7.5)
    ax2.set_title("(b) 三种幅度条件对应的波形", fontsize=9.5)
    return save(fig, "2.7", "self-oscillation-condition", output_dir)


def _gain_stability(output_dir: Path | None) -> Path:
    """增益稳定性：F=0.01，开环 A 从 1000 变到 1200（+20%）时闭环只变约 1.5%；漂移压缩比 1/(1+AF)。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    F = 0.01
    A = np.linspace(500, 1500, 400)
    af = A / (1 + F * A)
    ax1.plot(A, af, color=PRIMARY, lw=1.9, label="$A_f=A/(1+AF)$")
    ax1.axhline(100, color=GREY, ls="--", lw=1.0)
    ax1.text(520, 101.5, "理想上限 $1/F$=100", fontsize=8.3, color="#555555")
    a_lo, a_hi = 1000.0, 1200.0
    f_lo, f_hi = a_lo / (1 + F * a_lo), a_hi / (1 + F * a_hi)
    ax1.plot([a_lo, a_hi], [f_lo, f_hi], "o", color=SECONDARY, ms=5)
    ax1.annotate("A=1000 $\\to$ $A_f$=90.9", xy=(a_lo, f_lo), xytext=(560, 84),
                 fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("A=1200（+20%）$\\to$ $A_f$=92.3（+1.5%）", xy=(a_hi, f_hi), xytext=(650, 96.5),
                 fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(500, 1500)
    ax1.set_ylim(70, 106)
    ax1.set_xlabel("开环增益 $A$")
    ax1.set_ylabel("闭环增益 $A_f$")
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax1.set_title("(a) 开环大幅变化，闭环增益几乎不动", fontsize=9.5)

    x = np.linspace(0, 30, 400)
    ax2.plot(x, 1 / (1 + x), color=PRIMARY, lw=1.9)
    ax2.axhline(1, color=GREY, ls="--", lw=0.9)
    ax2.axvline(10, color=GREY, ls=":", lw=0.9)
    ax2.plot([10], [1 / 11], "o", color=SECONDARY, ms=5)
    ax2.annotate("AF=10：漂移只剩 1/11\n开环漂 10% $\\to$ 闭环约 0.9%", xy=(10, 1 / 11),
                 xytext=(11.5, 0.42), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.6, 0.92, "AF=0（无反馈）：漂移 1:1", fontsize=8.3, color="#555555")
    ax2.set_xlim(0, 30)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("环路增益 $AF$")
    ax2.set_ylabel("相对漂移之比 $\\dfrac{dA_f/A_f}{dA/A}$")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 漂移压缩比：$\\dfrac{dA_f/A_f}{dA/A}=\\dfrac{1}{1+AF}$", fontsize=9.5)
    return save(fig, "2.7", "gain-stability-sensitivity", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _configurations(output_dir),
        _block_derive(output_dir),
        _classify_flow(output_dir),
        _open_closed_bw(output_dir),
        _closed_loop_distortion(output_dir),
        _deep_feedback_example(output_dir),
        _loop_margins(output_dir),
        _compensation(output_dir),
        _feedback_classification(output_dir),
        _feedback_resistance(output_dir),
        _deep_feedback_configs(output_dir),
        _self_oscillation(output_dir),
        _gain_stability(output_dir),
    ]
