"""5.17 数字调制：星座图对比与眼图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.17"]


def _constellation(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4))

    # BPSK
    ax = axes[0]
    ax.plot([-1, 1], [0, 0], "o", ms=11, color=PRIMARY)
    for x0, lab in [(-1, "0"), (1, "1")]:
        ax.text(x0, 0.1, lab, ha="center", fontsize=10)
    ax.annotate("", xy=(-1, -0.22), xytext=(1, -0.22),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(0, -0.33, "最小距离 $2A$", ha="center", fontsize=9, color=SECONDARY)
    ax.set_title("BPSK：2 点，1 bit/符号")

    # QPSK
    ax = axes[1]
    s = 1 / np.sqrt(2)
    pts = [(s, s, "00"), (-s, s, "01"), (-s, -s, "11"), (s, -s, "10")]
    theta = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(theta), np.sin(theta), "--", color=OKABE_ITO["grey"], lw=0.8)
    for x0, y0, lab in pts:
        ax.plot(x0, y0, "o", ms=11, color=PRIMARY)
        ax.text(x0 * 1.22, y0 * 1.22, lab, ha="center", va="center", fontsize=9)
    ax.plot([s, s], [s, s - np.sqrt(2)], ":", color=SECONDARY, lw=1.0)
    ax.text(0.42, 0.06, "$\\sqrt{2}A$", fontsize=9, color=SECONDARY)
    ax.set_title("QPSK：4 点，2 bit/符号")

    # 16-QAM
    ax = axes[2]
    amps = [-3, -1, 1, 3]
    for i, y0 in enumerate(amps):
        for j, x0 in enumerate(amps):
            ax.plot(x0, y0, "o", ms=8, color=PRIMARY)
            if i == 3 and j == 3:
                ax.text(x0, y0 + 0.28, "1111", ha="center", fontsize=8)
            elif i == 0 and j == 0:
                ax.text(x0, y0 - 0.32, "0000", ha="center", fontsize=8)
    ax.annotate("", xy=(1, 3), xytext=(3, 3),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(2, 3.22, "$2A$", ha="center", fontsize=9, color=SECONDARY)
    ax.set_title("16-QAM：16 点，4 bit/符号")

    for ax in axes:
        ax.axhline(0, color=OKABE_ITO["grey"], lw=0.7)
        ax.axvline(0, color=OKABE_ITO["grey"], lw=0.7)
        ax.set_xlim(-4.2, 4.2)
        ax.set_ylim(-4.2, 4.2)
        ax.set_aspect("equal")
        ax.set_xlabel("同相 $I$")
        ax.set_ylabel("正交 $Q$")
        ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.17", "constellation-compare", output_dir)


def _eye_diagram(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    rng = np.random.default_rng(7)
    sps = 24
    n_sym = 240
    bits = rng.integers(0, 2, n_sym) * 2.0 - 1.0

    # 根升余弦脉冲（滚降 0.35）
    span = 6
    beta = 0.35
    t = np.arange(-span * sps, span * sps + 1) / sps
    h = np.sinc(t) * np.cos(np.pi * beta * t) / (1 - (2 * beta * t) ** 2 + 1e-12)
    h /= np.sqrt(np.sum(h**2))

    up = np.zeros(n_sym * sps)
    up[::sps] = bits
    wave = np.convolve(up, h, mode="same")

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    seg = 2 * sps
    for start in range(2 * sps, len(wave) - seg, sps):
        ax.plot(np.arange(seg) / sps, wave[start:start + seg],
                color=PRIMARY, lw=0.55, alpha=0.28)
    ax.axvline(0.5, color=SECONDARY, lw=1.4, linestyle="--")
    ax.axvline(1.5, color=SECONDARY, lw=1.4, linestyle="--")
    ax.axhline(1, color=OKABE_ITO["grey"], lw=0.7, linestyle=":")
    ax.axhline(-1, color=OKABE_ITO["grey"], lw=0.7, linestyle=":")
    ax.annotate("最佳采样时刻\n眼张开最大", xy=(0.5, 0.55), xytext=(0.68, 1.72),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("", xy=(1.5, -0.62), xytext=(1.5, 0.62),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.3))
    ax.text(1.56, 0, "眼高", fontsize=9, color=ACCENT, va="center")
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.9, 2.1)
    ax.set_xlabel("时间（以符号周期 $T_s$ 计）")
    ax.set_ylabel("归一化幅度")
    ax.set_title("眼图：轨迹越张开，判决余量越大")
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.17", "eye-diagram", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.17）：波形、框图、BER 与 OFDM
# ---------------------------------------------------------------------------

import math

from matplotlib.patches import Rectangle

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, flow_nodes, panel_grid, save


def _blk_box(ax, x, y, w, h, text, edge=PRIMARY, face="#EAF2F8", fontsize=9.2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _blk_arrow(ax, p0, p1, color="#333333", lw=1.3):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=0, shrinkB=0))


def _qfunc(x):
    arr = np.asarray(x, dtype=float)
    vals = np.array([0.5 * math.erfc(v / math.sqrt(2.0)) for v in arr.ravel()])
    vals = vals.reshape(arr.shape)
    return float(vals) if vals.ndim == 0 else vals


def _pb_curve(kind, eb_db):
    eb = 10 ** (np.asarray(eb_db, dtype=float) / 10.0)
    if kind == "bpsk":
        return _qfunc(np.sqrt(2 * eb))
    if kind == "8psk":
        return (2.0 / 3.0) * _qfunc(np.sqrt(2 * 3 * eb) * np.sin(np.pi / 8))
    if kind == "16qam":
        return 0.75 * _qfunc(np.sqrt(0.8 * eb))
    if kind == "64qam":
        return (4.0 / 6.0) * (1 - 1 / 8) * _qfunc(np.sqrt((3 * 6 / 63) * eb))
    raise ValueError(kind)


def _ebn0_required(kind, target=1e-5):
    lo, hi = 0.0, 35.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if _pb_curve(kind, mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _qam_required(m, target=1e-5):
    a_coef = (4.0 / math.log2(m)) * (1 - 1 / math.sqrt(m))
    scale = 3 * math.log2(m) / (m - 1)
    lo, hi = 0.0, 40.0
    for _ in range(80):
        mid = (lo + hi) / 2
        x = math.sqrt(scale * 10 ** (mid / 10.0))
        if a_coef * _qfunc(x) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _ask_fsk_wave(output_dir: Path | None = None) -> Path:
    """1.1 同一比特序列 1 0 1 1 0 的 2ASK / 2FSK 波形与频谱示意。"""
    fig, axes = panel_grid(4, ncols=2, width=4.7, height=2.5)
    bits = [1, 0, 1, 1, 0]
    ts = 1.0
    t = np.linspace(0, len(bits) * ts, 3000)
    fc = 4.0

    ax = axes[0]
    ask = np.zeros_like(t)
    for k, b in enumerate(bits):
        mask = (t >= k * ts) & (t < (k + 1) * ts)
        if b:
            ask[mask] = np.cos(2 * np.pi * fc * t[mask])
    ax.plot(t, ask, color=PRIMARY, lw=1.5)
    for k, b in enumerate(bits):
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.8)
        ax.text(k * ts + ts / 2, 1.28, str(b), ha="center", fontsize=10)
    ax.axvline(len(bits) * ts, color=GREY, ls=":", lw=0.8)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.text(0.5, -1.42, "有载波", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(1.5, -1.42, "无载波", ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.65, 1.55)
    ax.set_yticks([-1, 0, 1])
    ax.set_xlabel("时间（以 $T_s$ 计）")
    ax.set_ylabel("幅度")
    ax.set_title("2ASK：1 发载波、0 不发", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    f1, f2 = 4.0, 2.0
    seg_t = np.linspace(0, ts, 601)
    phi = 0.0
    for k, b in enumerate(bits):
        f = f1 if b else f2
        ax.plot(k * ts + seg_t, np.cos(2 * np.pi * f * seg_t + phi), color=PRIMARY, lw=1.5)
        phi = (phi + 2 * np.pi * f * ts) % (2 * np.pi)
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.8)
        ax.text(k * ts + ts / 2, 1.28, str(b), ha="center", fontsize=10)
        ax.text(k * ts + ts / 2, -1.42, "$f_1$" if b else "$f_2$", ha="center", fontsize=8.5,
                color=PRIMARY)
    ax.axvline(len(bits) * ts, color=GREY, ls=":", lw=0.8)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.65, 1.55)
    ax.set_yticks([-1, 0, 1])
    ax.set_xlabel("时间（以 $T_s$ 计）")
    ax.set_ylabel("幅度")
    ax.set_title("2FSK：1 用 $f_1$、0 用 $f_2$", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[2]
    f = np.arange(0, 9)
    amp = np.zeros(len(f))
    amp[3], amp[4], amp[5] = 0.5, 1.0, 0.5
    ax.vlines(f, 0, amp, color=PRIMARY, lw=1.8)
    ax.plot(f, amp, "o", color=PRIMARY, ms=4)
    ax.text(4, 1.08, "载波 $f_c$", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("下边带", xy=(3, 0.5), xytext=(1.0, 0.85), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("上边带", xy=(5, 0.5), xytext=(5.9, 0.85), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("", xy=(5, 0.25), xytext=(3, 0.25),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(4, 0.31, "带宽 $2R_s$", ha="center", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 8.5)
    ax.set_ylim(0, 1.3)
    ax.set_xlabel("频率（以 $R_s$ 计）")
    ax.set_ylabel("相对幅度（示意）")
    ax.set_title("2ASK 频谱（示意）：载波与上下边带", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[3]
    f = np.arange(0, 9)
    amp = np.zeros(len(f))
    amp[2], amp[4] = 1.0, 1.0
    ax.vlines(f, 0, amp, color=PRIMARY, lw=1.8)
    ax.plot(f, amp, "o", color=PRIMARY, ms=4)
    ax.text(2, 1.08, "$f_2$", ha="center", fontsize=9, color=PRIMARY)
    ax.text(4, 1.08, "$f_1$", ha="center", fontsize=9, color=PRIMARY)
    ax.annotate("", xy=(4, 0.25), xytext=(2, 0.25),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(3, 0.31, "$\\Delta f$", ha="center", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 8.5)
    ax.set_ylim(0, 1.3)
    ax.set_xlabel("频率（以 $R_s$ 计）")
    ax.set_ylabel("相对幅度（示意）")
    ax.set_title("2FSK 频谱（示意）：两根谱线", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "5.17", "ask-fsk-wave", output_dir)


def _bpsk_dpsk_wave(output_dir: Path | None = None) -> Path:
    """1.2 同一比特序列 1 0 1 1 0 的 BPSK 与 2DPSK 波形（DPSK 约定 1 翻转、0 不变）。"""
    fig, axes = panel_grid(2, ncols=1, width=8.6, height=2.9)
    bits = [1, 0, 1, 1, 0]
    ts = 1.0
    fc = 3.0
    t = np.linspace(0, len(bits) * ts, 3000)

    ax = axes[0]
    phases = [0.0 if b == 1 else np.pi for b in bits]
    y = np.zeros_like(t)
    for k, ph in enumerate(phases):
        mask = (t >= k * ts) & (t < (k + 1) * ts)
        y[mask] = np.cos(2 * np.pi * fc * t[mask] + ph)
    ax.plot(t, y, color=PRIMARY, lw=1.5)
    for k in range(len(bits) + 1):
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.8)
    for k, b in enumerate(bits):
        ax.text(k * ts + ts / 2, 1.36, str(b), ha="center", fontsize=10)
        ax.text(k * ts + ts / 2, -1.55, r"$\varphi=0$" if phases[k] == 0 else r"$\varphi=\pi$",
                ha="center", fontsize=8.5, color="#333333")
    for k in range(1, len(bits)):
        if phases[k] != phases[k - 1]:
            ax.axvline(k * ts, color=SECONDARY, ls="--", lw=1.2)
    ax.annotate("相位翻转 180°", xy=(1.02, 0.9), xytext=(2.0, 1.82), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.85, 2.05)
    ax.set_yticks([-1, 0, 1])
    ax.set_ylabel("幅度")
    ax.set_title("BPSK：1 对应 $\\varphi=0$、0 对应 $\\varphi=\\pi$", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    cur = 0.0
    dphases = []
    dphi = []
    for b in bits:
        dphi.append(np.pi if b == 1 else 0.0)
        cur = (cur + dphi[-1]) % (2 * np.pi)
        dphases.append(cur)
    y = np.zeros_like(t)
    for k, ph in enumerate(dphases):
        mask = (t >= k * ts) & (t < (k + 1) * ts)
        y[mask] = np.cos(2 * np.pi * fc * t[mask] + ph)
    ax.plot(t, y, color=PRIMARY, lw=1.5)
    for k in range(len(bits) + 1):
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.8)
    for k, b in enumerate(bits):
        ax.text(k * ts + ts / 2, 1.36, str(b), ha="center", fontsize=10)
        ax.text(k * ts + ts / 2, -1.55,
                r"$\Delta\varphi=\pi$" if dphi[k] else r"$\Delta\varphi=0$",
                ha="center", fontsize=8.5, color="#333333")
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.85, 1.75)
    ax.set_yticks([-1, 0, 1])
    ax.set_xlabel("时间（以 $T_s$ 计）")
    ax.set_ylabel("幅度")
    ax.set_title("2DPSK：用相邻符号的相位差表示比特（本图约定 1 翻转、0 不变）", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "5.17", "bpsk-dpsk-wave", output_dir)


def _qpsk_modulator(output_dir: Path | None = None) -> Path:
    """1.3 QPSK 调制框图：串/并 -> I/Q 两路分别乘正交载波 -> 相加。"""
    nodes = flow_nodes([
        ("in", "比特流（每 2 bit 一组）", "io"),
        ("sp", "串/并变换", "box"),
        ("ib", "I 支路（同相比特）", "box"),
        ("qb", "Q 支路（正交比特）", "box"),
        ("ci", "本地载波\ncos(2πfc t)", "io"),
        ("cq", "正交载波\n-sin(2πfc t)", "io"),
        ("mi", "乘法器", "box"),
        ("mq", "乘法器", "box"),
        ("sum", "加法器 (+)", "box"),
        ("out", "QPSK 信号 s(t)", "end"),
    ])
    edges = [
        ("in", "sp"),
        ("sp", "ib", "I"),
        ("sp", "qb", "Q"),
        ("ib", "mi"),
        ("qb", "mq"),
        ("ci", "mi"),
        ("cq", "mq"),
        ("mi", "sum"),
        ("mq", "sum"),
        ("sum", "out"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.42", "nodesep": "0.28",
            "label": "相位映射（格雷码）：00 -> 45°, 01 -> 135°, 11 -> 225°, 10 -> 315°\\n"
                     "I/Q 两路各带 1 bit，相乘后相加得到 4 个相位点；相邻点只差 1 bit",
            "labelloc": "b", "fontsize": "11",
        },
    )
    return save_dot(dot, "5.17", "qpsk-modulator", output_dir)


def _qam_iq_mapping(output_dir: Path | None = None) -> Path:
    """1.4 I/Q 两路各 4 电平（2 bit 格雷码）组合成 16-QAM 的 4x4 网格。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    levels = [-3, -1, 1, 3]
    codes = ["00", "01", "11", "10"]
    ax1.axhline(0, color=GREY, lw=0.8)
    for lv, cd in zip(levels, codes):
        ax1.vlines(lv, -0.22, 0.22, color=PRIMARY, lw=2.2)
        ax1.plot([lv], [0.22], "o", color=PRIMARY, ms=6)
        ax1.text(lv, 0.35, cd, ha="center", fontsize=9, color=PRIMARY)
        ax1.text(lv, -0.40, r"$%d$" % lv, ha="center", fontsize=9, color="#333333")
    ax1.text(0, 0.98, "I 路与 Q 路各自独立地选 4 个电平之一", ha="center", fontsize=9, color="#333333")
    ax1.text(0, 0.72, "每一路带 2 bit（格雷码）", ha="center", fontsize=9, color="#333333")
    ax1.set_xlim(-4, 4)
    ax1.set_ylim(-1.05, 1.2)
    ax1.set_yticks([])
    ax1.set_xlabel("电平幅度（$-3,-1,+1,+3$）")
    ax1.set_title("每一路：4 电平 = 2 bit", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    for x0 in levels:
        for y0 in levels:
            ax2.plot(x0, y0, "o", color=PRIMARY, ms=8)
    for g in (-2, 0, 2):
        ax2.axhline(g, color=GREY, ls=":", lw=0.7)
        ax2.axvline(g, color=GREY, ls=":", lw=0.7)
    tick_labels = ["00\n-3", "01\n-1", "11\n+1", "10\n+3"]
    ax2.set_xticks(levels, tick_labels)
    ax2.set_yticks(levels, tick_labels)
    ax2.set_xlim(-4, 4)
    ax2.set_ylim(-4, 4)
    ax2.set_aspect("equal")
    ax2.set_xlabel("同相电平 $a_k$")
    ax2.set_ylabel("正交电平 $b_k$")
    ax2.set_title("两路组合：$4\\times4=16$ 点，每符号 4 bit", fontsize=10)
    ax2.grid(True, ls="--", alpha=0.4)
    ax2.plot([1], [-1], "o", color=SECONDARY, ms=12, mfc="none", mew=1.8)
    ax2.annotate("$a_k=+1$（11），$b_k=-1$（01）\n$\\to$ 符号 1101", xy=(1, -1), xytext=(-3.9, -2.2),
                 fontsize=8.5, color=SECONDARY, va="center",
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "5.17", "qam-iq-mapping", output_dir)


def _16qam_example(output_dir: Path | None = None) -> Path:
    """算一遍：20 Mbit/s 用 16-QAM -> 5 MBd、5 MHz、eta=4 bit/s/Hz。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.8, 3.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.85, 1.0], wspace=0.26)
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3)
    ax.axis("off")
    boxes = [
        (0.05, 2.15, "$R_b$ = 20 Mbit/s", "已知比特率", PRIMARY, "#EAF2F8"),
        (2.70, 2.15, "每符号 4 bit\n($\\log_2 16$)", "16-QAM 阶数", SECONDARY, "#FDF2E3"),
        (5.35, 1.90, "$R_s$ = 5 MBd", "符号率 = 20/4", PRIMARY, "#EAF2F8"),
        (7.75, 2.05, "$B$ $\\approx$ 5 MHz", "带宽 $\\approx$ 符号率", ACCENT, "#E8F5EE"),
        (10.30, 1.60, "$\\eta$ = 4", "bit/s/Hz", ORANGE, "#FFF4E0"),
    ]
    y0, h = 1.25, 0.85
    for x, w, label, sub, edge, face in boxes:
        _blk_box(ax, x, y0, w, h, label, edge=edge, face=face, fontsize=8.8)
        ax.text(x + w / 2, y0 - 0.22, sub, ha="center", va="top", fontsize=8.2, color="#555555")
    for x0, x1 in ((2.20, 2.70), (4.85, 5.35), (7.25, 7.75), (9.80, 10.30)):
        _blk_arrow(ax, (x0, y0 + h / 2), (x1, y0 + h / 2))
    ax.set_title("算一遍：20 Mbit/s 用 16-QAM 只需要 5 MHz", fontsize=10)
    ax.text(0.05, 0.32,
            "合理性检查：$\\eta=\\log_2 16=4$ bit/s/Hz，与 20/5 一致；\n"
            "同样 20 Mbit/s 用 QPSK 要 10 MHz，用 BPSK 要 20 MHz",
            fontsize=8.8, color="#333333", va="center")

    ax2 = fig.add_subplot(gs[0, 1])
    names = ["BPSK\n1 bit/符号", "QPSK\n2 bit/符号", "16-QAM\n4 bit/符号"]
    bw = [20, 10, 5]
    bars = ax2.bar(names, bw, color=[SKY, ORANGE, PRIMARY], width=0.55)
    for bar, v in zip(bars, bw):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.5, "%d MHz" % v, ha="center", fontsize=9)
    ax2.set_ylim(0, 24)
    ax2.set_ylabel("占用带宽 (MHz)")
    ax2.set_title("同样 20 Mbit/s：阶数越高带宽越窄", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "5.17", "16qam-example", output_dir)


def _cpfsk_msk_wave(output_dir: Path | None = None) -> Path:
    """1.5 普通 FSK 与 MSK（h=0.5）波形及频谱对比。"""
    fig, axes = panel_grid(3, ncols=1, width=8.4, height=2.15)
    bits = [1, 0, 1, 1, 0, 0, 1, 0]
    ts = 1.0
    seg_t = np.linspace(0, ts, 401)

    ax = axes[0]
    f1, f2 = 4.5, 2.5
    for k, b in enumerate(bits):
        f = f1 if b else f2
        ax.plot(k * ts + seg_t, np.cos(2 * np.pi * f * seg_t), color=PRIMARY, lw=1.4)
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.7)
        ax.text(k * ts + ts / 2, 1.28, str(b), ha="center", fontsize=9)
    ax.axvline(len(bits) * ts, color=GREY, ls=":", lw=0.7)
    ax.annotate("相位跳变", xy=(1.0, -0.85), xytext=(1.15, -1.38), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.6, 1.55)
    ax.set_yticks([-1, 0, 1])
    ax.set_ylabel("幅度")
    ax.set_title("普通 FSK：每个符号从相位 0 重新开始，边界出现相位跳变", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    phi = 0.0
    for k, b in enumerate(bits):
        f = 4.25 if b else 3.75
        ax.plot(k * ts + seg_t, np.cos(2 * np.pi * f * seg_t + phi), color=ACCENT, lw=1.4)
        phi = (phi + 2 * np.pi * f * ts) % (2 * np.pi)
        ax.axvline(k * ts, color=GREY, ls=":", lw=0.7)
        ax.text(k * ts + ts / 2, 1.28, str(b), ha="center", fontsize=9)
    ax.axvline(len(bits) * ts, color=GREY, ls=":", lw=0.7)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlim(0, len(bits))
    ax.set_ylim(-1.6, 1.55)
    ax.set_yticks([-1, 0, 1])
    ax.set_ylabel("幅度")
    ax.set_title("MSK（$h=0.5$）：相位连续、包络恒定，边界平滑过渡", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[2]
    rng = np.random.default_rng(5)
    n_bits = 256
    bits_long = rng.integers(0, 2, n_bits)
    sps = 64
    dt = 1.0 / sps
    n_total = n_bits * sps
    fc = 8.0
    tt = np.arange(sps) * dt

    def synth(f1v, f2v, reset):
        out = np.zeros(n_total)
        ph = 0.0
        for k, b in enumerate(bits_long):
            fv = f1v if b else f2v
            if reset:
                out[k * sps:(k + 1) * sps] = np.cos(2 * np.pi * fv * tt)
            else:
                out[k * sps:(k + 1) * sps] = np.cos(2 * np.pi * fv * tt + ph)
                ph = (ph + 2 * np.pi * fv * dt * sps) % (2 * np.pi)
        return out

    def psd_db(x):
        nfft = 512
        nseg = len(x) // nfft
        win = np.hanning(nfft)
        acc = np.zeros(nfft)
        for i in range(nseg):
            seg = x[i * nfft:(i + 1) * nfft] * win
            acc += np.abs(np.fft.fft(seg)) ** 2
        acc /= nseg
        freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=dt))
        acc = np.fft.fftshift(acc)
        return freqs - fc, 10 * np.log10(acc / acc.max() + 1e-15)

    f_a, p_a = psd_db(synth(fc + 1.0, fc - 1.0, True))
    f_m, p_m = psd_db(synth(fc + 0.25, fc - 0.25, False))
    ax.plot(f_a, p_a, color=SECONDARY, lw=1.4, label="普通 FSK（$\\Delta f=1/T_s$）")
    ax.plot(f_m, p_m, color=ACCENT, lw=1.4, label="MSK（$\\Delta f=0.25/T_s$）")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-60, 5)
    ax.set_xlabel("频率偏移（以 $1/T_s$ 计）")
    ax.set_ylabel("归一化谱密度 (dB)")
    ax.set_title("频谱对比：MSK 主瓣更窄、旁瓣更低", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    return save(fig, "5.17", "cpfsk-msk-wave", output_dir)


def _spectral_efficiency_tradeoff(output_dir: Path | None = None) -> Path:
    """2.2 频带利用率 eta=log2 M 与达到 Pb=1e-5 所需 Eb/N0 的折中。"""
    fig, (ax1,) = panel_grid(1, width=7.4, height=4.0)
    ms = [2, 4, 16, 64, 256]
    names = ["BPSK\n$M=2$", "QPSK\n$M=4$", "16-QAM\n$M=16$", "64-QAM\n$M=64$", "256-QAM\n$M=256$"]
    eta = [math.log2(m) for m in ms]
    req = [_ebn0_required("bpsk") if m <= 4 else _qam_required(m) for m in ms]
    x = np.arange(len(ms))
    ax1.bar(x, eta, width=0.55, color=SKY, alpha=0.45, edgecolor=SKY,
            label="频带利用率 $\\eta=\\log_2 M$")
    for xi, e in zip(x, eta):
        ax1.text(xi, e / 2, "$\\eta=%d$" % e, ha="center", va="center", fontsize=9, color="#005580")
    ax1.set_xticks(x, names)
    ax1.set_ylim(0, 9.6)
    ax1.set_ylabel("频带利用率 $\\eta$ (bit/s/Hz)")
    ax1.set_title("折中：阶数越高，效率越高，但要更高的信噪比", fontsize=10)
    ax1.grid(True, axis="y", ls="--")
    ax2 = ax1.twinx()
    ax2.plot(x, req, color=SECONDARY, lw=1.8, marker="o", ms=6,
             label="达到 $P_b=10^{-5}$ 所需 $E_b/N_0$")
    for xi, r in zip(x, req):
        ax2.text(xi, r + 0.9, "%.1f dB" % r, ha="center", va="bottom", fontsize=8.5,
                 color=SECONDARY, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=0.6))
    ax2.set_ylim(0, 24)
    ax2.set_ylabel("所需 $E_b/N_0$ (dB)")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "5.17", "spectral-efficiency-tradeoff", output_dir)


def _coherent_demod(output_dir: Path | None = None) -> Path:
    """3.1 相干解调框图与相位误差代价 cos(dphi)。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.4, 3.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.75, 1.0], wspace=0.24)
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    ax.text(0.1, 2.72, "同频同相要求：本地载波与发端同频同相，解调输出才最大",
            fontsize=8.8, color="#333333")
    yb, hb = 1.50, 0.78
    _blk_box(ax, 0.75, yb, 1.65, hb, "带通滤波\n$f_c$ 附近", PRIMARY, "#EAF2F8")
    _blk_box(ax, 2.85, yb, 1.25, hb, "乘法器", PRIMARY, "#EAF2F8")
    _blk_box(ax, 4.65, yb, 1.70, hb, "低通滤波", PRIMARY, "#EAF2F8")
    _blk_box(ax, 6.90, yb, 2.10, hb, "抽样判决\n每 $T_s$ 一次", PRIMARY, "#EAF2F8")
    _blk_box(ax, 2.30, 0.30, 2.35, 0.72, "载波恢复（PLL）\n同频同相本地载波", SECONDARY, "#FDF2E3")
    ax.text(0.10, yb + hb / 2, "$r(t)$", fontsize=10, va="center")
    ax.text(9.60, yb + hb / 2, "比特", fontsize=10, va="center")
    for x0, x1 in ((0.55, 0.75), (2.40, 2.85), (4.10, 4.65), (6.35, 6.90), (9.00, 9.50)):
        _blk_arrow(ax, (x0, yb + hb / 2), (x1, yb + hb / 2))
    _blk_arrow(ax, (3.48, 1.02), (3.48, yb))
    ax.text(3.58, 1.26, "$\\cos(2\\pi f_c t+\\Delta\\varphi)$", fontsize=8.5, color="#333333")
    ax.set_title("相干解调：恢复同频同相本地载波，再相乘 + 低通", fontsize=10)

    ax2 = fig.add_subplot(gs[0, 1])
    dphi = np.linspace(-90, 90, 400)
    ax2.plot(dphi, np.cos(np.deg2rad(dphi)), color=PRIMARY, lw=2.0)
    ax2.axhline(0, color=GREY, lw=0.7)
    for deg, val, dx, dy in ((0, 1.0, 6, 6), (60, 0.5, 6, 6), (90, 0.0, -4, 12)):
        ax2.plot([deg], [val], "o", color=SECONDARY, ms=5)
        ax2.annotate("%d°: %.2f" % (deg, val), xy=(deg, val), xytext=(dx, dy),
                     textcoords="offset points", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(-90, 90)
    ax2.set_ylim(-0.05, 1.15)
    ax2.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax2.set_xlabel("相位误差 $\\Delta\\varphi$ (°)")
    ax2.set_ylabel("输出相对幅度 $\\cos\\Delta\\varphi$")
    ax2.set_title("相位误差的代价", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.17", "coherent-demod", output_dir)


def _noncoherent_demod(output_dir: Path | None = None) -> Path:
    """3.2 包络检波（ASK/FSK）与差分检测（DPSK）框图。"""
    fig, axes = panel_grid(2, ncols=1, width=10.0, height=2.5)
    ax = axes[0]
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 2.4)
    ax.axis("off")
    ax.text(0.1, 2.15, "适用 ASK / FSK：取包络后抽样判决，不需要载波恢复",
            fontsize=8.8, color="#333333")
    yb, hb = 0.80, 0.75
    _blk_box(ax, 0.75, yb, 1.55, hb, "带通滤波", PRIMARY, "#EAF2F8")
    _blk_box(ax, 2.75, yb, 1.95, hb, "包络检波\n取信号包络", PRIMARY, "#EAF2F8")
    _blk_box(ax, 5.15, yb, 1.75, hb, "抽样判决", PRIMARY, "#EAF2F8")
    ax.text(0.10, yb + hb / 2, "$r(t)$", fontsize=10, va="center")
    ax.text(7.30, yb + hb / 2, "比特", fontsize=10, va="center")
    for x0, x1 in ((0.55, 0.75), (2.30, 2.75), (4.70, 5.15), (6.90, 7.20)):
        _blk_arrow(ax, (x0, yb + hb / 2), (x1, yb + hb / 2))
    ax.set_title("包络检波（ASK / FSK）", fontsize=10)

    ax = axes[1]
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 2.4)
    ax.axis("off")
    ax.text(0.1, 2.15, "适用 DPSK：延迟 $T_s$ 后与自身相乘，比较相邻符号相位，不需要载波恢复",
            fontsize=8.8, color="#333333")
    _blk_box(ax, 0.75, 0.80, 1.50, 0.75, "带通滤波", PRIMARY, "#EAF2F8")
    _blk_box(ax, 2.70, 0.58, 1.05, 0.58, "延迟 $T_s$", SECONDARY, "#FDF2E3", fontsize=8.8)
    _blk_box(ax, 4.05, 0.55, 1.20, 1.05, "相乘", PRIMARY, "#EAF2F8")
    _blk_box(ax, 5.75, 0.70, 1.60, 0.75, "低通滤波", PRIMARY, "#EAF2F8")
    _blk_box(ax, 7.85, 0.70, 1.80, 0.75, "抽样判决", PRIMARY, "#EAF2F8")
    ax.text(0.10, 1.18, "$r(t)$", fontsize=10, va="center")
    ax.text(10.15, 1.08, "比特", fontsize=10, va="center")
    _blk_arrow(ax, (0.55, 1.18), (0.75, 1.18))
    _blk_arrow(ax, (2.25, 1.18), (2.45, 1.18))
    # 直通支路：上绕进入乘法器上输入
    ax.plot([2.45, 2.45, 4.05], [1.18, 1.40, 1.40], color="#333333", lw=1.3)
    ax.annotate("", xy=(4.05, 1.40), xytext=(4.03, 1.40),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.3))
    # 延迟支路
    _blk_arrow(ax, (2.45, 1.18), (2.45, 0.87))
    _blk_arrow(ax, (2.45, 0.87), (2.70, 0.87))
    _blk_arrow(ax, (3.75, 0.87), (4.05, 0.87))
    _blk_arrow(ax, (5.25, 1.08), (5.75, 1.08))
    _blk_arrow(ax, (7.35, 1.08), (7.85, 1.08))
    _blk_arrow(ax, (9.65, 1.08), (10.05, 1.08))
    ax.text(0.1, 0.12, "两者在 AWGN 下比相干解调损失约 1~3 dB", fontsize=8.5, color="#555555")
    ax.set_title("差分检测（DPSK）", fontsize=10)
    return save(fig, "5.17", "noncoherent-demod", output_dir)


def _ber_curves(output_dir: Path | None = None) -> Path:
    """3.3 BPSK/QPSK、16-QAM、8PSK、64-QAM 的误比特率曲线与 1e-5 门限。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.5)
    eb = np.linspace(0, 20, 401)
    curves = [
        ("bpsk", "BPSK / QPSK", PRIMARY),
        ("16qam", "16-QAM", GREEN),
        ("8psk", "8PSK", ORANGE),
        ("64qam", "64-QAM", SECONDARY),
    ]
    for kind, name, color in curves:
        pb = _pb_curve(kind, eb)
        req = _ebn0_required(kind)
        ax.semilogy(eb, pb, color=color, lw=1.8, label="%s（%.1f dB）" % (name, req))
        ax.plot([req], [1e-5], "o", color=color, ms=5)
        ax.plot([req, req], [1e-6, 1e-5], color=color, ls=":", lw=0.9)
    ax.axhline(1e-5, color=GREY, ls="--", lw=1.0)
    ax.text(0.2, 1.35e-5, "目标 $P_b=10^{-5}$", fontsize=9, color="#555555")
    ax.set_xlim(0, 20)
    ax.set_ylim(1e-6, 0.5)
    from matplotlib.ticker import NullFormatter
    yticks = [1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1]
    ax.set_yticks(yticks)
    ax.set_yticklabels(["1e-6", "1e-5", "1e-4", "1e-3", "1e-2", "1e-1"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("$E_b/N_0$ (dB)")
    ax.set_ylabel("误比特率 $P_b$")
    ax.set_title("误码率曲线：同一目标 $P_b$ 下各调制方式所需 $E_b/N_0$ 不同", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5,
              title="括号内为 $P_b=10^{-5}$ 所需 $E_b/N_0$", title_fontsize=8.5)
    return save(fig, "5.17", "ber-curves", output_dir)


def _ofdm_orthogonality(output_dir: Path | None = None) -> Path:
    """4.1 OFDM 子载波正交性：时域整数周期 + 频域 sinc 零点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.4)
    t = np.linspace(0, 1, 800)
    colors = [PRIMARY, SECONDARY, ACCENT, ORANGE]
    for k in range(1, 5):
        offset = (k - 1) * 2.0
        ax1.plot(t, offset + 0.8 * np.cos(2 * np.pi * k * t), color=colors[k - 1], lw=1.5)
    ax1.set_yticks([0, 2, 4, 6], ["$f_1=1/T$", "$f_2=2/T$", "$f_3=3/T$", "$f_4=4/T$"])
    for tick, c in zip(ax1.get_yticklabels(), colors):
        tick.set_color(c)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-1.0, 7.0)
    ax1.set_xlabel("时间（一个符号周期 $T$）")
    ax1.set_title("时域：每个子载波在 $T$ 内都是整数个周期", fontsize=10)
    ax1.grid(True, axis="x", ls="--")

    f = np.linspace(0.05, 5.0, 2000)
    for k in range(1, 5):
        ax2.plot(f, np.abs(np.sinc(f - k)), color=colors[k - 1], lw=1.6, label="$f_%d$" % k)
        ax2.plot([k], [1], "o", color=colors[k - 1], ms=5)
    for k in range(1, 5):
        ax2.axvline(k, color=GREY, ls=":", lw=0.8)
    ax2.set_xlim(0, 5)
    ax2.set_ylim(0, 1.25)
    ax2.set_xlabel("频率（以 $1/T$ 计）")
    ax2.set_ylabel("归一化幅度谱")
    ax2.set_title("频域：一个子载波的峰值落在其他子载波的零点", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, ncol=4, fontsize=8.5)
    return save(fig, "5.17", "ofdm-orthogonality", output_dir)


def _ofdm_idft_cp(output_dir: Path | None = None) -> Path:
    """4.2 OFDM 收发链路：IDFT 调制、加 CP、多径信道、去 CP、DFT 解调。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=3.8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    y1, y2, hb = 2.65, 0.65, 0.85

    tx = [
        (0.15, 1.35, "输入\n比特", "#EAF2F8", PRIMARY),
        (1.80, 1.95, "星座映射\n+ 串/并", "#EAF2F8", PRIMARY),
        (4.05, 2.10, "N 点 IDFT\n$X_k\\to x_n$", "#EAF2F8", PRIMARY),
        (6.45, 1.95, "加循环前缀 CP\n尾部复制到头部", "#EAF2F8", PRIMARY),
        (8.70, 1.85, "并/串 + DAC\n上变频发射", "#EAF2F8", PRIMARY),
    ]
    for x, w, label, face, edge in tx:
        _blk_box(ax, x, y1, w, hb, label, edge=edge, face=face, fontsize=8.8)
    for x0, x1 in ((1.50, 1.80), (3.75, 4.05), (6.15, 6.45), (8.40, 8.70)):
        _blk_arrow(ax, (x0, y1 + hb / 2), (x1, y1 + hb / 2))

    _blk_box(ax, 9.25, 1.55, 2.0, 0.70, "多径信道\n时延扩展", SECONDARY, "#FDF2E3", fontsize=8.8)
    _blk_arrow(ax, (9.62, y1), (9.90, 2.25))

    rx = [
        (0.15, 2.05, "下变频 + ADC\n去循环前缀 CP", "#E8F5EE", ACCENT),
        (2.55, 2.05, "N 点 DFT\n$x_n\\to X_k$", "#E8F5EE", ACCENT),
        (4.95, 1.95, "并/串 + 解映射\n判决", "#E8F5EE", ACCENT),
        (7.25, 1.35, "恢复\n比特", "#E8F5EE", ACCENT),
    ]
    for x, w, label, face, edge in rx:
        _blk_box(ax, x, y2, w, hb, label, edge=edge, face=face, fontsize=8.8)
    for x0, x1 in ((2.20, 2.55), (4.60, 4.95), (6.90, 7.25)):
        _blk_arrow(ax, (x0, y2 + hb / 2), (x1, y2 + hb / 2))

    # 从信道左侧沿中缝回到接收端起点
    ax.plot([9.25, 1.18], [1.90, 1.90], color="#333333", lw=1.3)
    _blk_arrow(ax, (1.18, 1.90), (1.18, y2 + hb))
    ax.text(5.2, 2.02, "接收端：经多径信道后逐级解调", ha="center", fontsize=8.5, color="#555555")

    ax.text(0.15, 3.85, "发送端：IDFT/FFT 用快速算法把多载波调制变成一次数字变换（复杂度 $O(N\\log N)$）",
            fontsize=8.8, color=PRIMARY)
    ax.text(0.15, 0.18,
            "加 CP：把符号尾部复制到头部；只要 CP 长度大于最大多径时延，就能吸收多径、消除符号间串扰 ISI",
            fontsize=8.5, color="#555555")
    ax.set_title("OFDM 收发链路：一次 IDFT 调制、一次 DFT 解调，CP 吸收多径", fontsize=10)
    return save(fig, "5.17", "ofdm-idft-cp", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _constellation(output_dir),
        _eye_diagram(output_dir),
        _ask_fsk_wave(output_dir),
        _bpsk_dpsk_wave(output_dir),
        _qpsk_modulator(output_dir),
        _qam_iq_mapping(output_dir),
        _16qam_example(output_dir),
        _cpfsk_msk_wave(output_dir),
        _spectral_efficiency_tradeoff(output_dir),
        _coherent_demod(output_dir),
        _noncoherent_demod(output_dir),
        _ber_curves(output_dir),
        _ofdm_orthogonality(output_dir),
        _ofdm_idft_cp(output_dir),
    ]
