"""5.6 FIR 滤波器：抽头延迟线结构与线性相位频率响应。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_dot,
    save_svg,
    setup_matplotlib,
)
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    YELLOW,
    dot_graph,
    flow_nodes,
    panel_grid,
    point,
    pole_zero,
    save,
)

CHAPTERS = ["5.6"]


def _fir_taps(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    h = [0.1, 0.2, 0.4, 0.2, 0.1]
    taps = [0.4, 1.5, 2.6, 3.7, 4.8]
    top, adder = 1.4, -0.55

    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.plot([0.1, 5.9], [top, top], color=OKABE_ITO["black"], linewidth=1.4)
    ax.annotate("", xy=(5.95, top), xytext=(5.75, top),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(0.05, top + 0.2, "$x[n]$", ha="right", fontsize=11)

    for i in range(4):
        cx = (taps[i] + taps[i + 1]) / 2
        ax.add_patch(Rectangle((cx - 0.28, top - 0.22), 0.56, 0.44,
                               facecolor="#EAF2F8", edgecolor=PRIMARY,
                               linewidth=1.2, zorder=3))
        ax.text(cx, top, "$z^{-1}$", ha="center", va="center",
                fontsize=10, zorder=4)
        ax.plot(cx, top - 0.22, marker="v", color=OKABE_ITO["black"],
                markersize=4)

    for i, (x, coeff) in enumerate(zip(taps, h)):
        ax.add_patch(Circle((x, top), 0.055, color=OKABE_ITO["black"],
                            zorder=5))
        ax.plot([x, x], [top - 0.1, 0.35], color=OKABE_ITO["black"],
                linewidth=1.1)
        tri = Polygon([[x - 0.17, 0.28], [x + 0.17, 0.28], [x, 0.02]],
                      closed=True, facecolor="#FDF2E3", edgecolor=SECONDARY,
                      linewidth=1.2, zorder=4)
        ax.add_patch(tri)
        ax.text(x + 0.24, 0.16, f"$h_{i}$", fontsize=10, va="center")
        ax.plot([x, x], [0.0, adder], color=SECONDARY, linewidth=1.1)

    ax.plot([0.4, 5.7], [adder, adder], color=OKABE_ITO["black"], linewidth=1.3)
    for x in taps:
        ax.add_patch(Circle((x, adder), 0.10, facecolor="white",
                            edgecolor=OKABE_ITO["black"], linewidth=1.2,
                            zorder=5))
        ax.text(x, adder, "+", ha="center", va="center", fontsize=9, zorder=6)
    ax.annotate("", xy=(5.95, adder), xytext=(5.75, adder),
                arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["black"],
                                linewidth=1.4))
    ax.text(6.0, adder, "$y[n]$", ha="left", va="center", fontsize=11)

    ax.annotate("", xy=(4.8, 2.05), xytext=(0.4, 2.05),
                arrowprops=dict(arrowstyle="<->", color=ACCENT,
                                linewidth=1.1, linestyle="--"))
    ax.text(2.6, 2.18, "$h[k]=h[M-1-k]$：群延迟恒为 $(M-1)/2=2$ 个样本",
            ha="center", fontsize=9, color=ACCENT)
    ax.text(2.6, -1.35, "抽头 5 个、乘法器 5 个；对称系数合并后只需 3 次乘法",
            ha="center", fontsize=9.5)

    ax.set_xlim(-0.55, 6.55)
    ax.set_ylim(-1.6, 2.55)
    ax.axis("off")
    ax.set_title("FIR 横向（抽头延迟线）结构：每个抽头把延迟样本乘系数后相加")
    fig.tight_layout()

    return save_svg(fig, "5.6", "fir-taps", output_dir)


def _fir_response(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    M, wc = 31, 0.4 * np.pi
    n = np.arange(M)
    alpha = (M - 1) / 2
    ideal = wc / np.pi * np.sinc(wc * (n - alpha) / np.pi)
    win = np.hamming(M)
    h = ideal * win
    w = np.linspace(0, np.pi, 1600)
    H = np.array([np.sum(h * np.exp(-1j * ww * n)) for ww in w])
    mag = 20 * np.log10(np.maximum(np.abs(H) / np.abs(H[0]), 1e-6))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.4))

    ax1.plot(w / np.pi, mag, color=PRIMARY, linewidth=1.5)
    ax1.axhline(-53, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax1.text(0.06, -49, "汉明窗阻带约 −53 dB", color=SECONDARY, fontsize=9)
    ax1.axvspan(0.4, 0.5, color=OKABE_ITO["yellow"], alpha=0.18)
    ax1.text(0.455, -12, "过渡带", color=OKABE_ITO["grey"], fontsize=9,
             ha="center")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-85, 8)
    ax1.set_xlabel("归一化频率 $\\omega/\\pi$")
    ax1.set_ylabel("幅度 (dB)")
    ax1.set_title("31 抽头汉明窗低通：主瓣宽度定过渡带，旁瓣高度定阻带")
    ax1.grid(True, linestyle="--")

    phase = np.unwrap(np.angle(H))
    ax2.plot(w / np.pi, phase, color=ACCENT, linewidth=1.6)
    ax2.set_xlim(0, 0.4)
    ax2.set_xlabel("归一化频率 $\\omega/\\pi$（通带内）")
    ax2.set_ylabel("相位 (rad)")
    ax2.set_title("通带内相位是一条直线：斜率 $-\\alpha=-15$ 个样本，波形不失真")
    ax2.grid(True, linestyle="--")
    ax2.annotate("斜率 $=-15$", xy=(0.2, -np.pi * 3), xytext=(0.25, -2.0),
                 fontsize=9.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=1.1))

    fig.tight_layout()
    return save_svg(fig, "5.6", "fir-response", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.6）：公式配图、算例配图与结构对比
# ---------------------------------------------------------------------------


def _fir_definition(output_dir: Path | None) -> Path:
    """1.1 FIR 定义：有限长冲激响应与全原点极点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.4)
    h = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
    n = np.arange(-1, 8)
    hv = np.zeros_like(n, dtype=float)
    hv[(n >= 0) & (n < 5)] = h
    ax1.vlines(n, 0, hv, color=PRIMARY, lw=1.6)
    ax1.plot(n, hv, "o", color=PRIMARY, ms=5)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.annotate(
        "n=0..M-1 共 M 个非零样本\nn>=M 后恒为 0",
        xy=(6, 0),
        xytext=(2.4, 0.46),
        fontsize=8.5,
        arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9),
    )
    ax1.set_xlim(-1.5, 7.5)
    ax1.set_ylim(-0.08, 0.58)
    ax1.set_xlabel("样本 n")
    ax1.set_ylabel("h[n]")
    ax1.set_title("冲激响应有限长（M=5）", fontsize=10)
    ax1.grid(True, ls="--")

    zeros = np.roots(h)
    pole_zero(
        ax2,
        zeros=zeros,
        poles=[(0.0, 0.0)],
        unit_circle=True,
        xlim=(-1.45, 1.45),
        ylim=(-1.45, 1.45),
        title="z 平面：极点全在原点",
    )
    ax2.text(
        -1.4,
        1.42,
        "M 个极点重根在 z=0\n全在单位圆内 -> 必然稳定",
        ha="left",
        va="top",
        fontsize=8.2,
        color="#333333",
    )
    ax2.set_title("z 平面：极点全在原点", fontsize=10)
    fig.suptitle("FIR 定义：冲激响应有限长、无反馈，极点全在单位圆内", fontsize=11)
    return save(fig, "5.6", "fir-definition", output_dir)


def _linear_phase_types(output_dir: Path | None) -> Path:
    """1.2 线性相位：四类对称系数与线性/非线性相位波形对比。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 5.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1.35], hspace=0.68, wspace=0.38)
    top = [fig.add_subplot(gs[0, i]) for i in range(4)]
    ax_lin = fig.add_subplot(gs[1, 0:2])
    ax_non = fig.add_subplot(gs[1, 2:4])

    cases = [
        ("I 型：偶对称，M=5（奇）", [0.1, 0.2, 0.4, 0.2, 0.1], "全类型（含高通）", PRIMARY),
        ("II 型：偶对称，M=6（偶）", [0.1, 0.2, 0.3, 0.3, 0.2, 0.1], "z=-1 处必为零，不宜高通", SKY),
        ("III 型：奇对称，M=5（奇）", [0.2, 0.1, 0.0, -0.1, -0.2], "90 度相移：微分器", GREEN),
        ("IV 型：奇对称，M=6（偶）", [0.2, 0.1, 0.05, -0.05, -0.1, -0.2], "90 度相移：微分器", ORANGE),
    ]
    for ax, (title, hv, note, c) in zip(top, cases):
        nn = np.arange(len(hv))
        ax.vlines(nn, 0, hv, color=c, lw=1.4)
        ax.plot(nn, hv, "o", color=c, ms=4.5)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline((len(hv) - 1) / 2, color=GREY, ls="--", lw=0.9)
        ax.set_xlim(-0.6, len(hv) - 0.4)
        ax.set_ylim(-0.32, 0.62)
        ax.set_xticks(nn)
        ax.set_xlabel("n", fontsize=8.5)
        ax.set_title(title, fontsize=8.6)
        ax.text(len(hv) / 2 - 0.5, 0.51, note, ha="center", fontsize=7.3, color="#444444")
        ax.tick_params(labelsize=7.5)
        ax.grid(True, ls=":", lw=0.5)

    t = np.linspace(0, 2, 2400)
    tau = 0.15
    beta = 0.000424

    def square(t_arr, phase=None):
        y = np.zeros_like(t_arr)
        for k in range(1, 32, 2):
            amp = 4 / (np.pi * k)
            if phase is None:
                y += amp * np.sin(2 * np.pi * k * t_arr)
            else:
                y += amp * np.sin(2 * np.pi * k * t_arr - phase(k))
        return y

    x = square(t)
    y_lin = square(t, lambda k: 2 * np.pi * k * tau)
    y_non = square(t, lambda k: 2 * np.pi * k * tau + beta * (2 * np.pi * k) ** 2)
    for ax, y, c, title, note in (
        (ax_lin, y_lin, PRIMARY, "线性相位：各频率同延迟，波形不变", "输出整体右移 0.15 s，边沿形状不变"),
        (ax_non, y_non, SECONDARY, "非线性相位：各频率延迟不同，边沿畸变", "高频比低频晚更多，边沿被抹平并振铃"),
    ):
        ax.plot(t, x, color=GREY, ls="--", lw=1.0, label="输入方波")
        ax.plot(t, y, color=c, lw=1.6, label="滤波输出")
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.95, 2.35)
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("幅度")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")
        ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
        ax.text(0.04, -1.75, note, fontsize=8.5, color="#444444")
    fig.suptitle("四类线性相位 FIR 的系数形状，以及线性/非线性相位对同一方波的影响", fontsize=11)
    return save(fig, "5.6", "linear-phase-types", output_dir)


def _fir_window_principle(output_dir: Path | None) -> Path:
    """2.1 窗函数法原理：理想矩形 -> 无限 sinc -> 加窗 -> 实际频响。"""
    fig, axes = panel_grid(4, ncols=2, width=4.1, height=3.0)
    M, wc = 31, 0.4 * np.pi
    n = np.arange(M)
    alpha = (M - 1) / 2
    ideal = wc / np.pi * np.sinc(wc * (n - alpha) / np.pi)
    win = np.hamming(M)
    h = ideal * win
    w = np.linspace(0, np.pi, 1600)
    H = np.array([np.sum(h * np.exp(-1j * ww * n)) for ww in w])
    mag = 20 * np.log10(np.maximum(np.abs(H) / np.abs(H[0]), 1e-6))

    ax = axes[0]
    ax.plot([0, 0.4, 0.4, 1.0], [1, 1, 0, 0], color=PRIMARY, lw=2.0)
    ax.axvline(0.4, color=GREY, ls="--", lw=1.0)
    ax.text(0.43, 0.55, r"$\omega_c=0.4\pi$", fontsize=9, color="#444444")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.1, 1.25)
    ax.set_xlabel(r"归一化频率 $\omega/\pi$")
    ax.set_ylabel("幅度")
    ax.set_title("目标：理想低通（频域一刀切）", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[1]
    ni = np.arange(-40, 71)
    hi = wc / np.pi * np.sinc(wc * (ni - alpha) / np.pi)
    ax.axvspan(0, 30, color=YELLOW, alpha=0.28, lw=0, label="保留区间 n=0..M-1")
    ax.vlines(ni, 0, hi, color=PRIMARY, lw=1.0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-40, 70)
    ax.set_ylim(-0.1, 0.5)
    ax.set_xlabel("样本 n")
    ax.set_ylabel(r"$h_{id}[n]$")
    ax.set_title("理想冲激响应：无限长 sinc", fontsize=9.5)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.grid(True, ls="--")

    ax = axes[2]
    ax.vlines(n, 0, h, color=SECONDARY, lw=1.3, label="加窗后 h[n]")
    ax.plot(n, win * 0.42, color=SKY, lw=1.4, ls="--", label="汉明窗（缩放）")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(-1, 31)
    ax.set_ylim(-0.12, 0.52)
    ax.set_xlabel("样本 n")
    ax.set_ylabel("系数")
    ax.set_title("时域相乘 = 频域卷积", fontsize=9.5)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.grid(True, ls="--")

    ax = axes[3]
    ax.plot(w / np.pi, mag, color=PRIMARY, lw=1.5)
    ax.axhline(-53, color=SECONDARY, ls="--", lw=1.0)
    ax.axvspan(0.30, 0.50, color=YELLOW, alpha=0.25, lw=0)
    ax.text(0.40, -14, "过渡带", ha="center", fontsize=8.5, color="#444444")
    ax.text(0.05, -47, "旁瓣封顶约 -53 dB", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 1)
    ax.set_ylim(-90, 6)
    ax.set_xlabel(r"归一化频率 $\omega/\pi$")
    ax.set_ylabel("幅度 (dB)")
    ax.set_title("加窗后的实际频响", fontsize=9.5)
    ax.grid(True, ls="--")

    fig.suptitle("窗函数设计原理：截断无限 sinc，主瓣定过渡带、旁瓣定阻带", fontsize=11)
    return save(fig, "5.6", "fir-window-principle", output_dir)


def _fir_window_design_flow(output_dir: Path | None) -> Path:
    """2.2 设计步骤：选窗 -> 定长 -> 生成 sinc -> 加窗 -> 验证回环。"""
    nodes = flow_nodes(
        [
            ("spec", "指标：阻带衰减 As、过渡带宽度", "start"),
            ("win", "按 As 选窗型\n矩形 / 汉宁 / 汉明 / 布莱克曼", "box"),
            ("length", "定窗长 M：M 约 3.3*pi/dw\n例：dw=0.1*pi 得 M 约 33，取奇数", "box"),
            ("sinc", "生成理想 sinc\n按中心 alpha=(M-1)/2 移位", "box"),
            ("mul", "加窗 h[n] = w[n] * h_id[n]", "box"),
            ("check", "算 |H(e^jw)|\n检查通带 / 阻带", "decision"),
            ("ok", "达标：输出系数 h[n]", "end"),
            ("fix", "换低旁瓣窗或加大 M", "box"),
        ]
    )
    edges = [
        ("spec", "win"),
        ("win", "length"),
        ("length", "sinc"),
        ("sinc", "mul"),
        ("mul", "check"),
        ("check", "ok", "满足"),
        ("check", "fix", "不满足", {"color": SECONDARY, "style": "dashed"}),
        ("fix", "win", "重新选窗", {"color": SECONDARY, "style": "dashed", "constraint": False}),
    ]
    dot = dot_graph(nodes, edges, rankdir="TB", graph_attrs={"nodesep": "0.3", "ranksep": "0.35"})
    return save_dot(dot, "5.6", "fir-window-design-flow", output_dir)


def _fir_window_compare(output_dir: Path | None) -> Path:
    """2.3 常用窗对比：时域形状与“阻带衰减-过渡带”权衡。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    M = 33
    n = np.arange(M)
    wins = [
        ("矩形", np.ones(M), GREY, 0.9, -21, (8, 6), "left"),
        ("汉宁", np.hanning(M), SKY, 3.1, -44, (-8, 8), "right"),
        ("汉明", np.hamming(M), PRIMARY, 3.3, -53, (8, -10), "left"),
        ("布莱克曼", np.blackman(M), SECONDARY, 5.5, -74, (-8, 8), "right"),
    ]
    for i, (name, wv, c, coeff, att, _, _) in enumerate(wins):
        off = 1.45 * (3 - i)
        ax1.plot(n, wv + off, color=c, lw=1.5)
        ax1.text(M / 2, off + 1.12, "%s（%d dB）" % (name, att), ha="center", va="bottom", fontsize=8.5, color=c)
    ax1.set_xlim(0, M - 1)
    ax1.set_ylim(-0.1, 6.2)
    ax1.set_xlabel("样本 n")
    ax1.set_ylabel("窗值（上下错开）")
    ax1.set_yticks([])
    ax1.set_title("四种常用窗（M=33，各自归一化）", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    for name, wv, c, coeff, att, off1, ha in wins:
        x = coeff / M
        ax2.plot([x], [att], "o", color=c, ms=8)
        ax2.annotate(
            "%s %d dB" % (name, att),
            xy=(x, att),
            xytext=off1,
            textcoords="offset points",
            fontsize=8.8,
            color=c,
            ha=ha,
        )
    ax2.set_xlim(0, 0.2)
    ax2.set_ylim(-82, -12)
    ax2.set_xlabel(r"过渡带宽度 $\Delta\omega/\pi$（M=33）")
    ax2.set_ylabel("阻带衰减 (dB)")
    ax2.set_title("设计权衡：窗型定阻带、窗长定过渡带", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.text(0.006, -70, "过渡带按 1/M 缩放：\nM 加倍则横坐标减半，纵坐标不变", fontsize=8.3, color="#444444")
    return save(fig, "5.6", "fir-window-compare", output_dir)


def _fir_3tap_walkthrough(output_dir: Path | None) -> Path:
    """走一遍：h=[0.25,0.5,0.25] 对斜坡输入的时域延迟与频域低通。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    n = np.arange(0, 8)
    x = n + 1.0
    h = np.array([0.25, 0.5, 0.25])
    y = np.array(
        [sum(h[k] * (x[nn - k] if nn - k >= 0 else 0.0) for k in range(3)) for nn in n]
    )
    ax1.vlines(n - 0.08, 0, x, color=PRIMARY, lw=1.4, label="$x[n]=n+1$")
    ax1.plot(n - 0.08, x, "o", color=PRIMARY, ms=4.5)
    ax1.vlines(n + 0.08, 0, y, color=SECONDARY, lw=1.4, label="$y[n]$")
    ax1.plot(n + 0.08, y, "s", color=SECONDARY, ms=4.0)
    ax1.annotate(
        "首拍 y[0]=0.25\n（初值未清）",
        xy=(0.08, 0.25),
        xytext=(0.35, 5.0),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax1.annotate(
        "暂态后 y[n]=x[n-1]\n输出整体晚 1 拍",
        xy=(4.08, 4),
        xytext=(0.3, 7.8),
        fontsize=8.5,
        color="#444444",
        arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9),
    )
    ax1.set_xlim(-0.5, 7.6)
    ax1.set_ylim(0, 9.4)
    ax1.set_xlabel("样本 n")
    ax1.set_ylabel("数值")
    ax1.set_title("时域：斜坡输入与输出", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8.5)

    w = np.linspace(0, np.pi, 400)
    H = 0.5 + 0.5 * np.cos(w)
    ax2.plot(w / np.pi, H, color=PRIMARY, lw=2.0)
    ax2.plot([0], [1], "o", color=SECONDARY, ms=6)
    ax2.plot([1], [0], "o", color=SECONDARY, ms=6)
    ax2.annotate("H(0)=1：直流全通", xy=(0, 1), xytext=(0.1, 0.86), fontsize=8.5, color=SECONDARY)
    ax2.annotate(
        "H(pi)=0：最高频全阻",
        xy=(1, 0),
        xytext=(0.98, 0.95),
        ha="right",
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-0.05, 1.15)
    ax2.set_xlabel(r"归一化频率 $\omega/\pi$")
    ax2.set_ylabel(r"$|H(e^{j\omega})|$")
    ax2.set_title("频域：0.5+0.5cos(w)，群延迟 1 拍", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.text(0.03, 0.03, "系数和 0.25+0.5+0.25=1\n对称轴在 n=1 -> 群延迟 1", fontsize=8.5, color="#444444")
    return save(fig, "5.6", "fir-3tap-walkthrough", output_dir)


def _fir_freq_sampling(output_dir: Path | None) -> Path:
    """3. 频率采样设计法：H[k] 采样 -> IDFT -> 点间起伏。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.5)
    N = 15
    alpha = (N - 1) / 2
    A = np.zeros(N // 2 + 1)
    A[:5] = 1.0
    A[5] = 0.6
    A[6] = 0.2
    A[7] = 0.0
    Hk = np.zeros(N, dtype=complex)
    for k in range(N // 2 + 1):
        Hk[k] = A[k] * np.exp(-1j * 2 * np.pi * k * alpha / N)
    for k in range(1, N // 2):
        Hk[N - k] = np.conj(Hk[k])
    h = np.fft.ifft(Hk).real
    w = np.linspace(0, np.pi, 1200)
    H = np.array([np.sum(h * np.exp(-1j * ww * np.arange(N))) for ww in w])
    mag = np.abs(H)
    kk = np.arange(N // 2 + 1)
    wk = 2 * np.pi * kk / N
    ax1.plot(w / np.pi, mag, color=PRIMARY, lw=1.8, label="内插出的连续幅频")
    ax1.vlines(wk / np.pi, 0, A, color=SECONDARY, lw=1.3, label="采样点 H[k]（期望）")
    ax1.plot(wk / np.pi, A, "o", color=SECONDARY, ms=5)
    ax1.axvspan(2 * np.pi * 5 / N / np.pi, 2 * np.pi * 6 / N / np.pi, color=YELLOW, alpha=0.35, lw=0)
    ax1.annotate(
        "过渡带自由点",
        xy=(2 * np.pi * 5.5 / N / np.pi, 0.6),
        xytext=(0.42, 0.35),
        fontsize=8.2,
        color="#444444",
        arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9),
    )
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.3)
    ax1.set_xlabel(r"归一化频率 $\omega/\pi$")
    ax1.set_ylabel("幅度")
    ax1.set_title("频域采样：采样点精确、点间起伏", fontsize=10)
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.grid(True, ls="--")

    n = np.arange(N)
    ax2.vlines(n, 0, h, color=PRIMARY, lw=1.4)
    ax2.plot(n, h, "o", color=PRIMARY, ms=4.5)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axvline(alpha, color=GREY, ls="--", lw=1.0)
    ax2.text(alpha + 0.3, 0.72, "对称轴 n=7", fontsize=8.5, color="#444444")
    ax2.set_xlim(-0.6, N - 0.4)
    ax2.set_ylim(-0.25, 0.85)
    ax2.set_xlabel("样本 n")
    ax2.set_ylabel("h[n]")
    ax2.set_title("IDFT 得到 N=15 个对称抽头", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.6", "fir-freq-sampling", output_dir)


def _remez_lowpass(numtaps=31, fpass=0.30, fstop=0.50, weight=(1.0, 1.0), max_iter=80):
    """Type I 对称 FIR 低通的 Remez 交换算法（仅用 numpy）。"""
    L = (numtaps - 1) // 2
    n_ext = L + 2
    wp, ws = fpass * np.pi, fstop * np.pi
    npts = 16 * numtaps
    gp = np.linspace(0, wp, npts)
    gs = np.linspace(ws, np.pi, npts)
    wg = np.concatenate([gp, gs])
    Dg = np.concatenate([np.ones_like(gp), np.zeros_like(gs)])
    Wg = np.concatenate([np.full_like(gp, weight[0]), np.full_like(gs, weight[1])])
    band = np.concatenate([np.zeros_like(gp, dtype=int), np.ones_like(gs, dtype=int)])

    frac = wp / (wp + (np.pi - ws))
    npass = max(2, int(round(n_ext * frac)))
    nstop = max(2, n_ext - npass)
    if npass + nstop > n_ext:
        npass = n_ext - nstop
    cheb = lambda n, a, b: a + (b - a) * (1 - np.cos(np.pi * np.arange(n) / (n - 1))) / 2
    w_ext = np.concatenate([cheb(npass, 0, wp), cheb(nstop, ws, np.pi)])

    a = np.zeros(L + 1)
    delta = 0.0
    for _ in range(max_iter):
        A = np.zeros((n_ext, n_ext))
        b = np.zeros(n_ext)
        for i, wi in enumerate(w_ext):
            A[i, : L + 1] = [np.cos(kk * wi) for kk in range(L + 1)]
            if wi <= wp + 1e-9:
                Ww, Dd = weight[0], 1.0
            else:
                Ww, Dd = weight[1], 0.0
            A[i, L + 1] = ((-1) ** i) / Ww
            b[i] = Dd
        sol = np.linalg.solve(A, b)
        a = sol[: L + 1]
        delta = sol[L + 1]
        Aall = np.zeros_like(wg)
        for kk in range(L + 1):
            Aall += a[kk] * np.cos(kk * wg)
        E = Wg * (Aall - Dg)
        absE = np.abs(E)

        cand = []
        for b_id in (0, 1):
            idx = np.where(band == b_id)[0]
            e = absE[idx]
            local = []
            for j in range(len(idx)):
                left = e[j - 1] if j > 0 else -1.0
                right = e[j + 1] if j < len(idx) - 1 else -1.0
                if e[j] >= left and e[j] >= right:
                    local.append(idx[j])
            for endpoint in (idx[0], idx[-1]):
                if endpoint not in local:
                    local.append(endpoint)
            local.sort()
            comp = []
            for gi in local:
                if comp and np.sign(E[gi]) == np.sign(E[comp[-1]]):
                    if absE[gi] > absE[comp[-1]]:
                        comp[-1] = gi
                else:
                    comp.append(gi)
            cand.extend(comp)
        cand.sort()
        comp = []
        for gi in cand:
            if comp and np.sign(E[gi]) == np.sign(E[comp[-1]]):
                if absE[gi] > absE[comp[-1]]:
                    comp[-1] = gi
            else:
                comp.append(gi)
        cand = comp
        if len(cand) > n_ext:
            cand = sorted(sorted(cand, key=lambda gi: absE[gi], reverse=True)[:n_ext])
        if len(cand) < n_ext:
            for gi in sorted(range(len(wg)), key=lambda i: absE[i], reverse=True):
                if gi not in cand:
                    cand.append(gi)
                if len(cand) >= n_ext:
                    break
            cand = sorted(cand)
        w_new = wg[cand]
        if len(w_new) == n_ext and np.max(np.abs(w_new - w_ext)) < 1e-9:
            w_ext = w_new
            break
        w_ext = w_new

    h = np.zeros(numtaps)
    h[L] = a[0]
    for kk in range(1, L + 1):
        h[L - kk] = a[kk] / 2
        h[L + kk] = a[kk] / 2
    return h, delta


def _fir_equiripple(output_dir: Path | None) -> Path:
    """4. 等纹波优化：同阶数同过渡带下，窗函数法与 Parks-McClellan 对比。"""
    fig, axes = panel_grid(4, ncols=2, width=4.2, height=3.1)
    M = 31
    n = np.arange(M)
    alpha = (M - 1) / 2
    wc = 0.4 * np.pi
    h_win = (wc / np.pi * np.sinc(wc * (n - alpha) / np.pi)) * np.hamming(M)
    h_eq, _delta = _remez_lowpass(M, 0.30, 0.50, (1.0, 1.0))
    w = np.linspace(0, np.pi, 1600)

    def resp(h):
        return np.array([np.sum(h * np.exp(-1j * ww * n)) for ww in w])

    Hw = resp(h_win)
    He = resp(h_eq)
    mag_w = np.abs(Hw)
    mag_e = np.abs(He)
    db_w = 20 * np.log10(np.maximum(mag_w, 1e-6))
    db_e = 20 * np.log10(np.maximum(mag_e, 1e-6))
    pass_mask = w <= 0.30 * np.pi
    dp_w = 1 - mag_w[pass_mask].min()
    dp_e = mag_e[pass_mask].max() - 1
    ds_w = 20 * np.log10(mag_w[w >= 0.50 * np.pi].max())
    ds_e = 20 * np.log10(mag_e[w >= 0.50 * np.pi].max())

    for ax_db, ax_pb, db, mag, title, dp, ds, c in (
        (axes[0], axes[2], db_w, mag_w, "窗函数法（汉明窗，M=31）", dp_w, ds_w, PRIMARY),
        (axes[1], axes[3], db_e, mag_e, "等纹波法（Parks-McClellan，M=31）", dp_e, ds_e, SECONDARY),
    ):
        ax_db.plot(w / np.pi, db, color=c, lw=1.5)
        ax_db.axvspan(0.30, 0.50, color=YELLOW, alpha=0.25, lw=0)
        ax_db.axhline(ds, color=GREY, ls=":", lw=1.0)
        ax_db.set_xlim(0, 1)
        ax_db.set_ylim(-85, 5)
        ax_db.set_xlabel(r"归一化频率 $\omega/\pi$")
        ax_db.set_ylabel("幅度 (dB)")
        ax_db.set_title(title, fontsize=9.5)
        ax_db.grid(True, ls="--")
        ax_db.text(0.40, -12, "过渡带", ha="center", fontsize=8.5, color="#444444")
        if c == PRIMARY:
            ax_db.text(0.03, ds - 7, "0.50pi 处约 %.0f dB\n旁瓣继续衰减" % ds, fontsize=8.5, color=c)
        else:
            ax_db.text(0.03, ds - 7, "阻带等幅约 %.0f dB" % ds, fontsize=8.5, color=c)

        wm = w <= 0.30 * np.pi
        ax_pb.plot(w[wm] / np.pi, mag[wm] - 1, color=c, lw=1.5)
        ax_pb.axhline(0, color=GREY, lw=0.8)
        ax_pb.axhline(dp, color=GREY, ls=":", lw=1.0)
        ax_pb.axhline(-dp, color=GREY, ls=":", lw=1.0)
        ax_pb.set_xlim(0, 0.30)
        ax_pb.set_ylim(-0.009, 0.004)
        ax_pb.set_xlabel(r"通带内 $\omega/\pi$")
        ax_pb.set_ylabel(r"$|H|-1$")
        ax_pb.grid(True, ls="--")
        ax_pb.set_title("通带放大：最大偏差 dp=%.4f" % dp, fontsize=9)

    axes[0].text(0.58, -27, "旁瓣单调下降\n阻带误差不均", fontsize=8.5, color="#444444")
    axes[1].text(0.56, -27, "阻带纹波等幅\n最大误差最小化", fontsize=8.5, color="#444444")
    fig.suptitle("同阶数 M=31、目标过渡带 0.30pi~0.50pi：窗函数法与等纹波法对比", fontsize=11)
    return save(fig, "5.6", "fir-equiripple", output_dir)


def _fir_transposed_form(output_dir: Path | None) -> Path:
    """5.2 转置型：直接型与转置直接型并排，标关键路径。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.2, 5.0))

    def tri(ax, x, y_top, label, color=SECONDARY):
        ax.add_patch(
            Polygon(
                [[x - 0.18, y_top], [x + 0.18, y_top], [x, y_top - 0.68]],
                closed=True,
                facecolor="#FDF2E3",
                edgecolor=color,
                lw=1.2,
                zorder=4,
            )
        )
        ax.text(x + 0.28, y_top - 0.34, label, fontsize=9.5, va="center")

    def delay(ax, cx, cy):
        ax.add_patch(
            Rectangle(
                (cx - 0.32, cy - 0.22),
                0.64,
                0.44,
                facecolor="#EAF2F8",
                edgecolor=PRIMARY,
                lw=1.2,
                zorder=3,
            )
        )
        ax.text(cx, cy, r"$z^{-1}$", ha="center", va="center", fontsize=9.5, zorder=4)

    def adder(ax, x, y):
        ax.add_patch(Circle((x, y), 0.12, facecolor="white", edgecolor="#000000", lw=1.1, zorder=5))
        ax.text(x, y, "+", ha="center", va="center", fontsize=8.5, zorder=6)

    taps = [1.0, 3.0, 5.0, 7.0]
    labels = [r"$h_0$", r"$h_1$", r"$h_2$", r"$h_3$"]

    # 直接型
    ax1.plot([0.4, 8.7], [3.1, 3.1], color="#000000", lw=1.4)
    ax1.add_patch(FancyArrowPatch((8.7, 3.1), (9.1, 3.1), arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.4))
    ax1.text(0.35, 3.32, r"$x[n]$", fontsize=10.5)
    for cx in (2.0, 4.0, 6.0):
        delay(ax1, cx, 3.1)
    for x, lab in zip(taps, labels):
        ax1.plot([x, x], [3.1, 2.25], color="#000000", lw=1.1)
        tri(ax1, x, 2.25, lab)
        ax1.plot([x, x], [1.57, 0.75], color=SECONDARY, lw=1.1)
        adder(ax1, x, 0.75)
    ax1.plot([0.7, 8.7], [0.75, 0.75], color="#000000", lw=1.3)
    ax1.add_patch(FancyArrowPatch((8.7, 0.75), (9.1, 0.75), arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.4))
    ax1.text(9.15, 0.75, r"$y[n]$", va="center", fontsize=10.5)
    ax1.text(0.7, 0.25, "关键路径：1 次乘法 + 3 次加法串联", fontsize=8.8, color=ORANGE)
    ax1.set_xlim(-0.2, 10.2)
    ax1.set_ylim(0, 3.9)
    ax1.axis("off")
    ax1.set_title("直接型：先延迟再乘加，加法链串在输出通路上", fontsize=10)

    # 转置型
    ax2.plot([0.4, 7.0], [2.75, 2.75], color="#000000", lw=1.4)
    ax2.text(0.35, 2.97, r"$x[n]$", fontsize=10.5)
    for x, lab in zip(taps, labels):
        ax2.plot([x, x], [2.75, 2.25], color="#000000", lw=1.1)
        tri(ax2, x, 2.25, lab)
    ax2.plot([1.0, 1.0], [1.57, 0.75], color=SECONDARY, lw=1.1)
    for x in taps[1:]:
        ax2.plot([x, x], [1.57, 0.75], color=SECONDARY, lw=1.1)
    for cx in (2.0, 4.0, 6.0):
        delay(ax2, cx, 0.75)
    for x in taps[1:]:
        adder(ax2, x, 0.75)
    ax2.plot([0.7, 1.0], [0.75, 0.75], color="#000000", lw=1.3)
    ax2.plot([7.0, 8.7], [0.75, 0.75], color="#000000", lw=1.3)
    ax2.add_patch(FancyArrowPatch((8.7, 0.75), (9.1, 0.75), arrowstyle="-|>", mutation_scale=12, color="#000000", lw=1.4))
    ax2.text(9.15, 0.75, r"$y[n]$", va="center", fontsize=10.5)
    ax2.text(0.7, 0.25, "关键路径：1 次乘法 + 1 次加法（便于流水线）", fontsize=8.8, color=ACCENT)
    ax2.set_xlim(-0.2, 10.2)
    ax2.set_ylim(0, 3.9)
    ax2.axis("off")
    ax2.set_title("转置型：输入广播到各乘法器，加法链前移并插入延迟", fontsize=10)

    fig.suptitle("直接型与转置型 FIR：传递函数相同，关键路径不同", fontsize=11)
    return save(fig, "5.6", "fir-transposed-form", output_dir)


def _fir_polyphase(output_dir: Path | None) -> Path:
    """5.3 多相实现：偶奇两相分解，半速率计算。"""
    nodes = flow_nodes(
        [
            ("x", "输入 x[n]", "start"),
            ("d0", "2 倍抽取", "box"),
            ("e0", "E0(z)：h[0], h[2], h[4]", "box"),
            ("del", "延迟 z^-1", "box"),
            ("d1", "2 倍抽取", "box"),
            ("e1", "E1(z)：h[1], h[3], h[5]", "box"),
            ("add", "相加 +", "box"),
            ("y", "输出 y[m]", "end"),
        ]
    )
    edges = [
        ("x", "d0"),
        ("d0", "e0"),
        ("x", "del"),
        ("del", "d1"),
        ("d1", "e1"),
        ("e0", "add"),
        ("e1", "add"),
        ("add", "y"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR")
    return save_dot(dot, "5.6", "fir-polyphase", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _fir_taps(output_dir),
        _fir_response(output_dir),
        _fir_definition(output_dir),
        _linear_phase_types(output_dir),
        _fir_window_principle(output_dir),
        _fir_window_design_flow(output_dir),
        _fir_window_compare(output_dir),
        _fir_3tap_walkthrough(output_dir),
        _fir_freq_sampling(output_dir),
        _fir_equiripple(output_dir),
        _fir_transposed_form(output_dir),
        _fir_polyphase(output_dir),
    ]
