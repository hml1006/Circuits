"""5.15 模拟信号数字化：抽样、量化与 PCM 编码三步。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, panel_grid, save

CHAPTERS = ["5.15"]


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.15）：抽样、量化、PCM 与差分编码配图
# ---------------------------------------------------------------------------


def _sampling_nyquist(output_dir: Path | None) -> Path:
    """1.2 奈奎斯特：f_m=4 kHz 的矩形频谱按 f_s 复制；f_s=10 kHz 不重叠，f_s=6 kHz 重叠混叠。"""
    from matplotlib.patches import Patch

    fig, axes = panel_grid(2, width=4.8, height=3.4)
    fm = 4.0

    def blocks(ax, fs, title, show_fc):
        for k in range(-3, 4):
            c = k * fs
            if c + fm < -14 or c - fm > 14:
                continue
            col = PRIMARY if k == 0 else SKY
            ax.fill_between([c - fm, c + fm], 0, 1, color=col, alpha=0.35, lw=0)
            ax.plot([c - fm, c - fm, c + fm, c + fm], [0, 1, 1, 0], color=col, lw=1.3)
        if show_fc:
            ax.axvline(fs / 2, color=GREY, ls="--", lw=1.0)
            ax.text(fs / 2 + 0.35, 1.72, "$f_s/2$", fontsize=9, color="#333333")
        ax.set_xlim(-14, 14)
        ax.set_ylim(0, 1.95)
        ax.set_xlabel("频率 (kHz)")
        ax.set_ylabel("频谱幅度（归一化）")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")

    ax = axes[0]
    blocks(ax, 10.0, "$f_s=10$ kHz $\\geq 2f_m$：副本隔开，可还原", True)
    ax.text(0, 1.08, "原频谱", ha="center", fontsize=9, color=PRIMARY)
    ax.text(10, 1.08, "副本", ha="center", fontsize=9, color="#0072B2")
    ax.annotate("", xy=(6, 0.4), xytext=(4, 0.4),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(5, 0.48, "空隙", ha="center", fontsize=8.5, color=ORANGE)

    ax = axes[1]
    blocks(ax, 6.0, "$f_s=6$ kHz $< 2f_m$：副本重叠 $\\to$ 混叠", False)
    for lo, hi in ((-4, -2), (2, 4)):
        ax.fill_between([lo, hi], 0, 1.0, color=SECONDARY, alpha=0.38, lw=0)
    ax.text(3, 1.22, "重叠区", ha="center", fontsize=9, color=SECONDARY)
    ax.text(-3, 1.22, "重叠区", ha="center", fontsize=9, color=SECONDARY)

    handles = [
        Patch(facecolor=PRIMARY, alpha=0.35, label="原频谱 $M(f)$"),
        Patch(facecolor=SKY, alpha=0.35, label="周期延拓副本"),
        Patch(facecolor=SECONDARY, alpha=0.38, label="重叠（混叠）"),
    ]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=7.8)
    return save(fig, "5.15", "sampling-nyquist-spectrum", output_dir)


def _sampling_bandpass(output_dir: Path | None) -> Path:
    """1.3 带通抽样：B=1、f_0=5B；f_s=2B 副本错开不重叠，f_s=0.8B 重叠混叠。"""
    fig, axes = panel_grid(2, width=4.8, height=3.3)
    bw, f0 = 1.0, 5.0

    def panel(ax, fs, title, mark_overlap):
        centers = []
        for k in range(-12, 13):
            for c in (k * fs + f0, k * fs - f0):
                if 0 < c < 11:
                    centers.append(round(c, 4))
        centers = sorted(set(centers))
        for c in centers:
            orig = abs(c - f0) < 1e-6
            col = PRIMARY if orig else SKY
            ax.fill_between([c - bw / 2, c + bw / 2], 0, 1, color=col, alpha=0.35, lw=0)
            ax.plot([c - bw / 2, c - bw / 2, c + bw / 2, c + bw / 2], [0, 1, 1, 0],
                    color=col, lw=1.3)
        if mark_overlap:
            for c1, c2 in zip(centers[:-1], centers[1:]):
                if c2 - c1 < bw - 1e-6:
                    ax.fill_between([c2 - bw / 2, c1 + bw / 2], 0, 1, color=SECONDARY, alpha=0.5, lw=0)
        ax.set_xlim(0, 11)
        ax.set_ylim(0, 1.55)
        ax.set_xlabel("频率（以带宽 $B$ 为单位）")
        ax.set_ylabel("幅度（示意）")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")

    ax = axes[0]
    panel(ax, 2.0, "$f_s=2B$：副本错开，互不重叠", False)
    ax.annotate("", xy=(2.5, 0.35), xytext=(1.5, 0.35),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.annotate("相邻副本间隔 $f_s=2B$", xy=(2.0, 0.6), xytext=(2.0, 1.3), ha="center",
                fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(f0, 1.14, "原谱（中心 $f_0$，带宽 $B$）", ha="center", fontsize=8.8, color=PRIMARY)
    ax.annotate("带通滤波器取出这一份", xy=(f0, 1.0), xytext=(6.9, 1.34), fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))

    ax = axes[1]
    panel(ax, 0.8, "$f_s=0.8B < 2B$：副本重叠 $\\to$ 混叠", True)
    ax.text(5.5, 1.14, "相邻副本间距 $0.8B < B$，红色为重叠区", ha="center", fontsize=8.8, color=SECONDARY)
    return save(fig, "5.15", "sampling-bandpass", output_dir)


def _sampling_types(output_dir: Path | None) -> Path:
    """1.4 理想/自然/平顶抽样波形与 sinc 频谱包络（脉宽 tau=0.5 T_s）。"""
    fig, axes = panel_grid(6, ncols=3, width=3.6, height=2.75)
    t = np.linspace(0, 1.2, 2000)
    m = 0.55 + 0.35 * np.sin(2 * np.pi * 1.0 * t)
    ts = 0.2
    tau = 0.5 * ts
    tn = np.arange(0.1, 1.2, ts)
    mn = 0.55 + 0.35 * np.sin(2 * np.pi * 1.0 * tn)

    top = axes[:3]
    titles = [
        "理想抽样：冲激取样",
        "自然抽样：脉冲顶部跟随信号",
        "平顶抽样：保持恒定电平",
    ]
    for ax, title in zip(top, titles):
        ax.plot(t, m, color=GREY, ls="--", lw=1.2)
        ax.set_xlim(0, 1.2)
        ax.set_ylim(0, 1.12)
        ax.set_xlabel("时间（归一化）")
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")

    top[0].set_ylabel("幅度 (V)")
    top[0].vlines(tn, 0, mn, color=PRIMARY, lw=1.7)
    top[0].plot(tn, mn, "o", color=PRIMARY, ms=4)
    top[0].text(0.6, 1.0, "窄脉冲（冲激）", ha="center", fontsize=8.5, color=PRIMARY)

    for t0 in tn:
        mask = (t >= t0 - tau / 2) & (t <= t0 + tau / 2)
        top[1].fill_between(t[mask], 0, m[mask], color=SKY, alpha=0.7, lw=0)
    top[1].text(0.6, 1.0, "脉宽 $\\tau$，顶部贴住曲线", ha="center", fontsize=8.5, color="#0072B2")

    for t0, h in zip(tn, mn):
        top[2].fill_between([t0 - tau / 2, t0 + tau / 2], 0, [h, h], color=SECONDARY, alpha=0.6, lw=0)
    top[2].text(0.6, 1.0, "脉宽 $\\tau$，顶部水平", ha="center", fontsize=8.5, color=SECONDARY)

    f = np.linspace(0, 2.2, 500)
    env = np.sinc(0.5 * f)  # sinc(f tau)，tau=0.5 T_s
    bot = axes[3:]
    for ax, title in zip(bot, ["理想：频谱包络平坦", "自然抽样：乘 sinc 因子", "平顶抽样：孔径失真需补偿"]):
        ax.set_xlim(0, 2.2)
        ax.set_ylim(-0.42, 1.25)
        ax.set_xlabel("频率（以 $f_s$ 为单位）")
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_title(title, fontsize=9.5)
        ax.grid(True, ls="--")

    bot[0].set_ylabel("包络因子")
    bot[0].axhline(1.0, color=PRIMARY, lw=1.8)
    bot[0].text(1.1, 0.55, "各副本等高，低通即可还原", ha="center", fontsize=8.5, color=PRIMARY)

    bot[1].plot(f, env, color=PRIMARY, lw=1.8)
    for k in (0, 1, 2):
        v = np.sinc(0.5 * k)
        bot[1].plot([k], [v], "o", color=SECONDARY, ms=5)
    bot[1].text(1.0, 0.82, "副本 1：0.64", ha="center", fontsize=8.5, color=SECONDARY)
    bot[1].annotate("零点 $f=1/\\tau=2f_s$", xy=(2.0, 0.0), xytext=(1.05, -0.3), ha="center",
                    fontsize=8, color="#333333",
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))

    bot[2].plot(f, env, color=SECONDARY, lw=1.8)
    bot[2].fill_between(f[f <= 1.0], 0, env[f <= 1.0], color=SECONDARY, alpha=0.18, lw=0)
    bot[2].text(0.55, 0.5, "基带内已滚降约 36%\n需补偿滤波器", ha="center", fontsize=8.2, color=SECONDARY)
    return save(fig, "5.15", "sampling-types", output_dir)


def _companding_curve(output_dir: Path | None) -> Path:
    """2.2 压扩：mu-law/A-law 曲线、4 位非均匀台阶、8 位 SNR 对比。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.0, 6.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.95])
    ax_top = fig.add_subplot(gs[0, :])
    ax1 = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[1, 1])

    mu, A = 255.0, 87.6
    x = np.linspace(-1, 1, 1001)
    y_mu = np.sign(x) * np.log1p(mu * np.abs(x)) / np.log1p(mu)
    xa = np.abs(x)
    y_A = np.where(
        xa <= 1 / A,
        A * x / (1 + np.log(A)),
        np.sign(x) * (1 + np.log(np.maximum(A * xa, 1e-12))) / (1 + np.log(A)),
    )

    ax_top.axvspan(-0.12, 0.12, color=GREEN, alpha=0.12, lw=0)
    ax_top.axvspan(0.65, 1.0, color=ORANGE, alpha=0.16, lw=0)
    ax_top.axvspan(-1.0, -0.65, color=ORANGE, alpha=0.16, lw=0)
    ax_top.plot(x, x, color=GREY, ls="--", lw=1.4, label="线性（不压扩）")
    ax_top.plot(x, y_mu, color=PRIMARY, lw=2.0, label="$\\mu$-law（$\\mu=255$）")
    ax_top.plot(x, y_A, color=SECONDARY, lw=1.8, ls="-.", label="A-law（$A=87.6$）")
    ax_top.annotate("小信号：斜率大 $\\to$ 台阶细", xy=(0.05, 0.42), xytext=(-0.92, -0.62),
                    fontsize=9, color="#00734f",
                    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax_top.annotate("大信号：斜率小 $\\to$ 台阶粗", xy=(0.82, 0.94), xytext=(0.28, 0.34),
                    fontsize=9, color=ORANGE,
                    arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax_top.set_xlim(-1, 1)
    ax_top.set_ylim(-1.05, 1.05)
    ax_top.set_xlabel("归一化输入 $x$")
    ax_top.set_ylabel("压扩后输出 $y$")
    ax_top.set_title("压扩特性：小信号放大、大信号压缩", fontsize=10)
    ax_top.grid(True, ls="--")
    ax_top.legend(loc="upper left", frameon=False, fontsize=8.5)

    # 左下：4 位台阶（均匀 vs mu-law），展示非均匀间隔。
    levels = 16
    xin = np.linspace(-1, 1, 4001)
    yin = np.sign(xin) * np.log1p(mu * np.abs(xin)) / np.log1p(mu)
    q_mu = np.round((yin + 1) / 2 * (levels - 1)) / (levels - 1) * 2 - 1
    x_rec = np.sign(q_mu) * ((1 + mu) ** np.abs(q_mu) - 1) / mu
    q_uni = np.round((xin + 1) / 2 * (levels - 1)) / (levels - 1) * 2 - 1
    ax1.plot(xin, q_uni, color=GREY, ls="--", lw=1.1, label="均匀 4 位")
    ax1.plot(xin, x_rec, color=PRIMARY, lw=1.5, label="$\\mu$-law 4 位")
    ax1.text(0.06, -0.78, "零点附近台阶细", fontsize=8.3, color=PRIMARY)
    ax1.annotate("大信号台阶粗", xy=(0.8, 0.86), xytext=(0.02, 0.72), fontsize=8.3, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax1.set_xlim(-1, 1)
    ax1.set_ylim(-1.05, 1.05)
    ax1.set_xlabel("输入 $x$")
    ax1.set_ylabel("量化后重建值")
    ax1.set_title("4 位台阶：均匀（灰）vs $\\mu$-law（蓝）", fontsize=9.5)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)

    # 右下：8 位 SNR 随输入电平变化。
    lvl = np.linspace(-60, 0, 400)
    snr_uni = 49.9 + lvl
    snr_mu = 38.1 + np.minimum(0.0, lvl + 45.0)
    ax2.plot(lvl, snr_uni, color=GREY, ls="--", lw=1.8, label="均匀 8 位")
    ax2.plot(lvl, snr_mu, color=PRIMARY, lw=2.0, label="$\\mu$-law 8 位")
    ax2.annotate("约 38 dB，覆盖约 45 dB 动态范围", xy=(-22, 38.1), xytext=(-59, 50),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.annotate("小信号跌到 10 dB 以下", xy=(-45, 4.9), xytext=(-58, 14),
                 fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9))
    ax2.set_xlim(-60, 0)
    ax2.set_ylim(-5, 60)
    ax2.set_xlabel("输入信号电平 (dBFS，满量程为 0)")
    ax2.set_ylabel("量化信噪比 (dB)")
    ax2.set_title("同样 8 位：均匀量化 vs 压扩量化", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "5.15", "companding-curve", output_dir)


def _snr_rate_tradeoff(output_dir: Path | None) -> Path:
    """3.3 SNR_q=6.02b+1.76 与 R_b=f_s*b（f_s=8 kHz）随位数 b 同图。"""
    fig, axes = panel_grid(1, width=7.6, height=3.9)
    ax = axes[0]
    b = np.arange(1, 17)
    snr = 6.02 * b + 1.76
    rb = 8.0 * b
    l1, = ax.plot(b, snr, color=PRIMARY, lw=2.0, marker="o", ms=4,
                  label="量化信噪比 $\\mathrm{SNR}_q=6.02b+1.76$（左轴）")
    ax.set_xlabel("量化位数 $b$ (bit)")
    ax.set_ylabel("量化信噪比 (dB)", color=PRIMARY)
    ax.set_ylim(0, 108)
    ax.set_xlim(1, 16)
    ax.grid(True, ls="--")
    ax.tick_params(axis="y", labelcolor=PRIMARY)

    ax2 = ax.twinx()
    l2, = ax2.plot(b, rb, color=SECONDARY, lw=2.0, ls="--", marker="s", ms=3.5,
                   label="码率 $R_b=f_s\\cdot b$，$f_s=8$ kHz（右轴）")
    ax2.set_ylabel("比特率 (kbit/s)", color=SECONDARY)
    ax2.set_ylim(0, 144)
    ax2.tick_params(axis="y", labelcolor=SECONDARY)

    ax.plot([8], [49.92], "o", color=PRIMARY, ms=8)
    ax.annotate("$b=8$：49.9 dB", xy=(8, 49.92), xytext=(9.8, 34), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax2.plot([8], [64], "s", color=SECONDARY, ms=8)
    ax2.annotate("$b=8$：64 kbit/s", xy=(8, 64), xytext=(1.8, 96), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.plot([7], [43.9], "o", color=PRIMARY, ms=6)
    ax.annotate("$b=7$：43.9 dB", xy=(7, 43.9), xytext=(2.0, 58), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(9.2, 92, "每加 1 位：+6.02 dB，同时 +8 kbit/s", fontsize=9, color="#333333")
    ax.legend(handles=[l1, l2], loc="upper left", frameon=False, fontsize=8.3)
    ax.set_title("位数 b 的收益与代价：精度每加 1 位涨 6 dB，码率也同步上涨", fontsize=10)
    return save(fig, "5.15", "snr-rate-tradeoff", output_dir)


def _pcm_phone_example(output_dir: Path | None) -> Path:
    """算一遍：f_s=8 kHz、b=8 位 -> 64 kbit/s、SNR_q=49.9 dB。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.15, 1.0])
    t = np.linspace(0, 2, 800)  # ms
    m = 0.5 + 0.4 * np.sin(2 * np.pi * 1.0 * t)
    tn = np.arange(0, 2.0001, 0.125)  # f_s = 8 kHz -> 0.125 ms
    mn = 0.5 + 0.4 * np.sin(2 * np.pi * 1.0 * tn)
    ax1.plot(t, m, color=PRIMARY, lw=1.8, label="模拟信号 $m(t)$")
    ax1.vlines(tn, 0, mn, color=SECONDARY, lw=1.3)
    ax1.plot(tn, mn, "o", color=SECONDARY, ms=4, label="抽样点（8 kHz）")
    ax1.set_xlim(0, 2)
    ax1.set_ylim(0, 1.12)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("幅度 (V)")
    ax1.set_title("① 抽样：$f_s=2f_m=8$ kHz（每 ms 取 8 点）", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")

    def box(y, text, color, fc):
        ax2.add_patch(FancyBboxPatch((0.5, y), 9.0, 1.35, boxstyle="round,pad=0.06,rounding_size=0.25",
                                     facecolor=fc, edgecolor=color, lw=1.3))
        ax2.text(5.0, y + 0.675, text, ha="center", va="center", fontsize=9, color="#222222")

    box(7.7, "① 抽样：$f_s=8$ kHz，8000 样本/秒", PRIMARY, "#EAF2F8")
    box(5.5, "② 量化：$b=8$ 位，$N=2^8=256$ 个电平", PRIMARY, "#EAF2F8")
    box(3.3, "③ 编码：每样本 8 bit", PRIMARY, "#EAF2F8")
    box(0.4, "码率 $R_b=8000\\times 8=64$ kbit/s\n$\\mathrm{SNR}_q=6.02\\times 8+1.76=49.9$ dB",
        SECONDARY, "#FDEDE6")
    for y_top, y_bot in ((7.55, 6.98), (5.35, 4.78), (3.15, 2.05)):
        ax2.annotate("", xy=(5.0, y_bot), xytext=(5.0, y_top),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax2.set_title("②③ 代入：8000 × 8 = 64 kbit/s，49.9 dB", fontsize=10)
    return save(fig, "5.15", "pcm-phone-example", output_dir)


def _dpcm_codec(output_dir: Path | None) -> Path:
    """4.1 DPCM 编码端与解码端框图（Graphviz）。"""
    enc = {"shape": "box", "style": "rounded,filled", "fillcolor": "#EAF2F8", "color": PRIMARY}
    dec = {"shape": "box", "style": "rounded,filled", "fillcolor": "#E8F5EE", "color": GREEN}
    io = {"shape": "box", "style": "rounded,filled", "fillcolor": "#F4F4F4", "color": GREY}
    add = {"shape": "box", "style": "rounded,filled", "fillcolor": "#FFF4E0", "color": ORANGE}
    nodes = [
        ("m", "输入 m(n)", io),
        ("sub", "减法器 (-)", enc),
        ("q", "量化器", enc),
        ("enc", "编码器", enc),
        ("s1", "加法器 (+)", add),
        ("p1", "预测器", enc),
        ("chan", "信道 / 码流", io),
        ("ddec", "解码器", dec),
        ("s2", "加法器 (+)", add),
        ("p2", "预测器", dec),
        ("out", "输出重建信号", io),
    ]
    edges = [
        ("m", "sub"),
        ("sub", "q", "差值 d(n)"),
        ("q", "enc", "量化后差值"),
        ("enc", "chan"),
        ("chan", "ddec"),
        ("ddec", "s2", "量化后差值"),
        ("s2", "out"),
        ("s2", "p2", "重建值"),
        ("p2", "s2", "预测值"),
        ("q", "s1", "量化后差值"),
        ("p1", "s1", "预测值"),
        ("s1", "p1", "重建值"),
        ("p1", "sub", "预测值"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        clusters=[
            ("enc", ["sub", "q", "enc", "s1", "p1"], "编码端（本地预测环）"),
            ("dec", ["ddec", "s2", "p2"], "解码端（与编码端用同一个预测器）"),
        ],
        graph_attrs={
            "ranksep": "0.42", "nodesep": "0.24",
            "label": "差值 d(n) = m(n) - 预测值；量化误差 e(n) = d(n) - 量化后差值（量化器丢掉的那部分）\\n"
                     "编码端用“预测值 + 量化后差值”重建，保证编解码两端预测器状态一致",
            "labelloc": "b", "fontsize": "11",
        },
    )
    return save_dot(dot, "5.15", "dpcm-codec", output_dir)


def _dm_tracking(output_dir: Path | None) -> Path:
    """4.2 增量调制：慢正弦 + 陡斜坡 + 平直段，步长 Delta=0.35，T_s=1。"""
    plt = setup_matplotlib()
    fig, (ax, axb) = plt.subplots(2, 1, figsize=(8.6, 4.9), sharex=True,
                                  gridspec_kw={"height_ratios": [3.0, 1.0]})
    delta = 0.35
    t = np.linspace(0, 30, 3001)

    def m_fn(tv):
        return np.where(tv < 9, 0.35 * np.sin(2 * np.pi * tv / 9.0),
                        np.where(tv < 12, (tv - 9) * (2.0 / 3.0), 2.0))

    tn = np.arange(0, 31, 1.0)
    mn = m_fn(tn)
    hat = [0.0]
    bits = []
    for i in range(1, len(tn)):
        b = 1 if mn[i] >= hat[-1] else -1
        bits.append(b)
        hat.append(hat[-1] + b * delta)
    hat = np.array(hat)

    ax.plot(t, m_fn(t), color=PRIMARY, lw=2.0, label="输入信号 $m(t)$")
    ax.step(np.append(tn, 30.0), np.append(hat, hat[-1]), where="post", color=SECONDARY, lw=1.7,
            label="阶梯逼近 $\\hat{m}(t)$（每拍 $\\pm\\Delta$）")
    ax.axvspan(9, 12, color=ORANGE, alpha=0.15, lw=0)
    ax.axvspan(17, 29, color=SKY, alpha=0.16, lw=0)
    ax.text(10.5, 2.56, "斜率过载：信号太陡\n阶梯每拍最多走 $\\Delta$", ha="center", fontsize=8.8, color=ORANGE)
    ax.text(23, 2.56, "颗粒噪声：信号不变\n阶梯在两侧来回抖", ha="center", fontsize=8.8, color="#0072B2")
    ax.set_xlim(0, 30)
    ax.set_ylim(-0.45, 2.95)
    ax.set_ylabel("幅度")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("增量调制：每拍只走一步（$+\\Delta$ 或 $-\\Delta$），追着信号跑", fontsize=10)

    axb.step(tn[:-1], bits, where="post", color=PRIMARY, lw=1.3)
    axb.set_ylim(-1.6, 1.6)
    axb.set_yticks([-1, 1], ["-1", "+1"])
    axb.set_ylabel("输出比特")
    axb.set_xlabel("时间（以抽样周期 $T_s$ 为单位）")
    axb.grid(True, ls="--")
    return save(fig, "5.15", "dm-tracking", output_dir)


def _voice_codec_bitrate(output_dir: Path | None) -> Path:
    """5 语音编码码率阶梯：G.711 64、G.726 32、CELP 8 kbit/s（均为 8 kHz 抽样）。"""
    fig, axes = panel_grid(1, width=7.8, height=3.4)
    ax = axes[0]
    names = ["CELP（参数编码）", "G.726（ADPCM）", "G.711（A-law / $\\mu$-law PCM）"]
    rates = [8, 32, 64]
    notes = ["8 kHz 抽样，只传模型参数", "8 kHz × 4 bit", "8 kHz × 8 bit"]
    colors = [GREEN, SKY, PRIMARY]
    y = np.arange(3)
    ax.barh(y, rates, color=colors, height=0.52, alpha=0.75)
    for yi, r, note in zip(y, rates, notes):
        ax.text(r + 1.5, yi, f"{r} kbit/s（{note}）", va="center", fontsize=8.8, color="#333333")
    ax.set_yticks(y, names)
    ax.set_xlim(0, 128)
    ax.set_xlabel("典型码率 (kbit/s)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("语音编码的码率阶梯：逐样本 8 位 $\\to$ 传差值 4 位 $\\to$ 只传模型参数", fontsize=10)
    return save(fig, "5.15", "voice-codec-bitrate", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()

    fs = 8.0
    t = np.linspace(0.0, 1.2, 2000)
    analog = 0.5 + 0.34 * np.sin(2 * np.pi * 1.0 * t) + 0.08 * np.sin(2 * np.pi * 3.0 * t)
    tn = np.arange(0.0, 1.2, 1 / fs)
    xn = 0.5 + 0.34 * np.sin(2 * np.pi * 1.0 * tn) + 0.08 * np.sin(2 * np.pi * 3.0 * tn)

    bits = 3
    levels = 2**bits
    qn = np.round(np.clip(xn, 0, 1) * (levels - 1)) / (levels - 1)
    codes = [format(int(round(v * (levels - 1))), f"0{bits}b") for v in qn]

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(8.8, 7.2), sharex=True,
        gridspec_kw={"height_ratios": [1.25, 1.0, 0.55]},
    )

    ax1.plot(t, analog, color=PRIMARY, lw=1.8, label="连续信号 $m(t)$")
    markerline, stemlines, baseline = ax1.stem(tn, xn, basefmt=" ")
    markerline.set_color(SECONDARY)
    stemlines.set_color(SECONDARY)
    stemlines.set_linestyle(":")
    baseline.set_visible(False)
    ax1.set_ylabel("幅度 (V)")
    ax1.set_title("第 1 步 抽样：每隔 $T_s$ 取一个样本")
    ax1.set_ylim(-0.02, 1.08)
    ax1.grid(True, linestyle="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=9)
    ax1.annotate("", xy=(tn[1], 1.02), xytext=(tn[0], 1.02),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.1))
    ax1.text((tn[0] + tn[1]) / 2, 1.03, "$T_s$", ha="center",
             fontsize=9, color=ACCENT)

    for lev in np.linspace(0, 1, levels):
        ax2.axhline(lev, color=OKABE_ITO["grey"], lw=0.6, linestyle="--")
    ax2.step(tn, qn, where="post", color=SECONDARY, lw=1.6, label="量化后电平")
    ax2.plot(tn, qn, "o", color=SECONDARY, ms=5)
    ax2.set_ylabel("量化电平")
    ax2.set_title("第 2 步 量化：把连续幅度吸附到 $N=2^b$ 个台阶")
    ax2.set_ylim(-0.06, 1.06)
    ax2.grid(True, axis="x", linestyle="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=9)
    ax2.annotate("量化间隔 $\\Delta$", xy=(0.82, 6 / 7), xytext=(0.92, 0.42),
                 fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax3.set_ylim(-0.2, 1.2)
    ax3.set_yticks([])
    ax3.set_xlabel("时间 (s)")
    ax3.set_title("第 3 步 编码：每个电平写成 3 位二进制码字")
    for x0, code in zip(tn, codes):
        ax3.text(x0, 0.5, code, ha="center", va="center", fontsize=8.5,
                 color=OKABE_ITO["black"],
                 bbox=dict(boxstyle="round,pad=0.18", facecolor="#EAF2F8",
                           edgecolor=PRIMARY, linewidth=0.8))
    ax3.axhline(0.5, color=OKABE_ITO["grey"], lw=0.8, zorder=0)
    ax3.set_xlim(0, 1.2)

    fig.tight_layout()
    return [
        save_svg(fig, "5.15", "sampling-quantization", output_dir),
        _sampling_nyquist(output_dir),
        _sampling_bandpass(output_dir),
        _sampling_types(output_dir),
        _companding_curve(output_dir),
        _snr_rate_tradeoff(output_dir),
        _pcm_phone_example(output_dir),
        _dpcm_codec(output_dir),
        _dm_tracking(output_dir),
        _voice_codec_bitrate(output_dir),
    ]
