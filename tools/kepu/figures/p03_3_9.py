"""3.9 数模与模数转换：采样保持、量化误差与 SAR ADC 架构。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.9"]


def _sample_hold(ax):
    plt = setup_matplotlib()
    t = np.linspace(0, 2, 1600)
    signal = 1.0 + 0.8 * np.sin(2 * np.pi * 1.0 * t)
    sample_t = np.arange(0, 2.0001, 0.25)
    sample_v = 1.0 + 0.8 * np.sin(2 * np.pi * 1.0 * sample_t)
    held = sample_v[np.searchsorted(sample_t, t, side="right") - 1]

    ax.plot(t, signal, color=OKABE_ITO["grey"], linewidth=1.2, label="模拟输入")
    ax.plot(t, held, color=PRIMARY, drawstyle="steps-post", linewidth=2.0, label="保持输出")
    ax.plot(sample_t, sample_v, "o", color=SECONDARY, markersize=4.5)
    ax.annotate("", xy=(0.75, 0.18), xytext=(0.5, 0.18),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], linewidth=1.0))
    ax.text(0.625, 0.24, "$T_s$", ha="center", fontsize=10)
    ax.text(0.62, 2.02, "取样瞬间记下电压", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2.2)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("电压 (V)")
    ax.set_title("采样保持：按 $T_s$ 取样，其余时间保持", fontsize=11, pad=6)
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper right", fontsize=8.5, frameon=False)


def _quantization(ax):
    plt = setup_matplotlib()
    levels = 8
    x = np.linspace(0, 1, 800)
    q = np.floor(x * levels) / levels + 0.5 / levels
    ax.plot([0, 1], [0, 1], color=OKABE_ITO["grey"], linestyle="--", linewidth=1.1)
    ax.plot(x, q, color=PRIMARY, drawstyle="steps-post", linewidth=2.0)
    ax.axhspan(6 / levels, 7 / levels, color=SECONDARY, alpha=0.12)
    ax.annotate("", xy=(0.88, 6 / levels), xytext=(0.88, 7 / levels),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, linewidth=1.1))
    ax.text(0.9, 6.5 / levels, "LSB", fontsize=10, color=SECONDARY, va="center")
    ax.annotate("", xy=(0.5, 4 / levels), xytext=(0.5, 4.5 / levels),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.1))
    ax.text(0.52, 4.25 / levels, "$\\frac{1}{2}$LSB", fontsize=9, color=ACCENT, va="center")
    ax.text(0.05, 0.93, "量化误差不超过半格", fontsize=9, color=OKABE_ITO["grey"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("输入电压 / $V_{ref}$")
    ax.set_ylabel("量化输出 / $V_{ref}$")
    ax.set_title("量化：阶梯近似，误差 $\\leq\\pm\\frac{1}{2}$LSB", fontsize=11, pad=6)
    ax.grid(True, linestyle="--")


def _sar_arch(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("SAR ADC：DAC 逐位试探，$n$ 个时钟定 $n$ 位", fontsize=11, pad=6)

    boxes = [
        ((0.1, 4.1), 1.5, 1.2, "抗混叠\n低通"),
        ((2.1, 4.1), 1.4, 1.2, "采样\n保持"),
        ((4.0, 4.1), 1.3, 1.2, "比较器"),
        ((6.0, 4.1), 1.7, 1.2, "SAR\n逻辑"),
        ((4.0, 1.9), 1.3, 1.0, "DAC"),
    ]
    for (xy, w, h, text) in boxes:
        ax.add_patch(plt.Rectangle(xy, w, h, facecolor="white", edgecolor=PRIMARY, linewidth=1.6))
        ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center",
                fontsize=10, color=PRIMARY)

    def arrow(start, end, color=OKABE_ITO["black"]):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle="->", color=color, linewidth=1.3))

    arrow((0.0, 4.7), (0.1, 4.7))
    ax.text(-0.05, 4.95, "$V_{in}$", ha="left", fontsize=10)
    arrow((1.6, 4.7), (2.1, 4.7))
    arrow((3.5, 4.7), (4.0, 4.7))
    arrow((5.3, 4.7), (6.0, 4.7), SECONDARY)
    arrow((7.7, 4.7), (8.6, 4.7), ACCENT)
    ax.text(8.65, 4.7, "数字码", va="center", fontsize=10, color=ACCENT)
    arrow((6.6, 4.1), (6.6, 3.3), PRIMARY)
    arrow((6.6, 2.9), (5.3, 2.4), PRIMARY)
    arrow((4.65, 2.9), (4.65, 4.1), PRIMARY)
    ax.text(5.6, 2.05, "反馈试探", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(4.05, 1.45, "$V_{ref}$", fontsize=9, color=OKABE_ITO["grey"])
    ax.annotate("", xy=(4.65, 1.9), xytext=(4.65, 1.55),
                arrowprops=dict(arrowstyle="->", color=OKABE_ITO["grey"], linewidth=1.0))
    ax.text(0.1, 5.45, "模拟输入", fontsize=9, color=OKABE_ITO["grey"])
    ax.text(2.0, 3.45, "转换期间电压不变，比较才有效", fontsize=9, color=OKABE_ITO["grey"])


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.9）：公式配图与算例配图
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, YELLOW, circuit, panel_grid, save, timing


def _box(ax, x, y, w, h, text, color=PRIMARY, fill="white", fontsize=9):
    import matplotlib.patches as mp

    ax.add_patch(mp.Rectangle((x, y), w, h, facecolor=fill, edgecolor=color, lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _arr(ax, start, end, color="#333333", lw=1.3):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", color=color, lw=lw))


def _sample_quantize_encode(output_dir: Path | None) -> Path:
    """采样 -> 量化 -> 编码 三步：3 位、Vref=1 V、8 个样本。"""
    fig, axes = panel_grid(3, width=4.3, height=3.3)
    t = np.linspace(0, 1, 800)
    x = 0.5 + 0.35 * np.sin(2 * np.pi * t)
    k = np.arange(8)
    ts = k / 8.0
    xs = 0.5 + 0.35 * np.sin(2 * np.pi * ts)
    lsb = 1.0 / 8
    code = np.clip(np.floor(xs / lsb), 0, 7).astype(int)
    qv = (code + 0.5) * lsb

    ax = axes[0]
    for tt in ts:
        ax.axvline(tt, color=SKY, lw=0.6, ls=":", alpha=0.8)
    ax.plot(t, x, color=GREY, lw=1.4, label="模拟输入 $x(t)$")
    ax.plot(ts, xs, "o", color=PRIMARY, ms=5.5, label="采样点（每 $T_s$）")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.set_title("1 采样：只在 $T_s$ 时刻取值", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=7.5, frameon=False)

    ax = axes[1]
    for lv in np.arange(0.5 * lsb, 1.0, lsb):
        ax.axhline(lv, color=SKY, lw=0.6, ls=":")
    ax.plot(t, x, color=GREY, lw=1.2, ls="--", label="模拟输入")
    ax.step(np.append(ts, 1.0), np.append(qv, qv[-1]), where="post", color=PRIMARY, lw=2.0, label="量化输出")
    ax.annotate("", xy=(0.96, 1.5 * lsb), xytext=(0.96, 0.5 * lsb),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(0.93, 1.0 * lsb, "LSB", ha="right", va="center", fontsize=8, color=SECONDARY)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.set_title("2 量化：幅度对齐到 8 个格子", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=7.5, frameon=False)

    ax = axes[2]
    bits = [format(c, "03b") for c in code]
    rows = [
        {"name": "b2", "kind": "bits", "t0": 0, "dt": 1, "seq": "".join(b[0] for b in bits)},
        {"name": "b1", "kind": "bits", "t0": 0, "dt": 1, "seq": "".join(b[1] for b in bits)},
        {"name": "b0", "kind": "bits", "t0": 0, "dt": 1, "seq": "".join(b[2] for b in bits),
         "xlabel": "样本序号 k"},
    ]
    timing(ax, rows, t_max=8)
    ax.set_title("3 编码：每个值写成 3 位二进制", fontsize=10)
    return save(fig, "3.9", "sample-quantize-encode", output_dir)


def _nyquist_aliasing(output_dir: Path | None) -> Path:
    """时间域混叠：1 kHz 信号在 fs=8 kHz 下可还原，在 fs=1.5 kHz 下变成 0.5 kHz 假波。"""
    fig, axes = panel_grid(2, width=4.7, height=3.4)
    f = 1.0
    t = np.linspace(0, 2, 2000)

    ax = axes[0]
    fs = 8.0
    ts = np.arange(0, 1.0001, 1 / fs)
    mask = t <= 1.0
    ax.plot(t[mask], np.sin(2 * np.pi * f * t[mask]), color=GREY, lw=1.4, label="原信号 1 kHz")
    ax.plot(ts, np.sin(2 * np.pi * f * ts), "o", color=PRIMARY, ms=5, label="采样点 $f_s$=8 kHz")
    ax.set_xlim(0, 1)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("幅度 (V)")
    ax.set_title("$f_s=8$ kHz $\\geq 2f$：点连起来还是原波", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower left", fontsize=7.8, frameon=True, facecolor="white",
              edgecolor="none", framealpha=0.88)

    ax = axes[1]
    fs2 = 1.5
    ts2 = np.arange(0, 2.0001, 1 / fs2)
    ax.plot(t, np.sin(2 * np.pi * f * t), color=GREY, lw=1.3, ls="--", label="原信号 1 kHz")
    ax.plot(ts2, np.sin(2 * np.pi * f * ts2), "o", color=PRIMARY, ms=6, label="采样点 $f_s$=1.5 kHz")
    ax.plot(t, -np.sin(2 * np.pi * 0.5 * t), color=SECONDARY, lw=1.9, label="连成的假波 0.5 kHz")
    ax.text(1.02, 1.08, "混叠频率 $=|1-1.5|=0.5$ kHz", fontsize=8.5, color=SECONDARY)
    ax.set_xlim(0, 2)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("幅度 (V)")
    ax.set_title("$f_s=1.5$ kHz $< 2f$：高频伪装成低频", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", fontsize=7.8, frameon=True, facecolor="white",
              edgecolor="none", framealpha=0.88)
    return save(fig, "3.9", "nyquist-aliasing-time", output_dir)


def _quantize_error(output_dir: Path | None) -> Path:
    """量化误差锯齿（正负半个 LSB）与 LSB 随位数减半（Vref=3.3 V）。"""
    fig, axes = panel_grid(2, width=4.8, height=3.4, width_ratios=[1.05, 1.0])
    ax = axes[0]
    x = np.linspace(0, 3, 3000)
    err = x - (np.floor(x) + 0.5)
    ax.axhspan(-0.5, 0.5, color=SKY, alpha=0.12, lw=0)
    ax.plot(x, err, color=PRIMARY, lw=1.7)
    ax.axhline(0.5, color=SECONDARY, ls="--", lw=1.0)
    ax.axhline(-0.5, color=SECONDARY, ls="--", lw=1.0)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.text(0.06, 0.57, "$+\\frac{1}{2}$LSB", color=SECONDARY, fontsize=9)
    ax.text(0.06, -0.78, "$-\\frac{1}{2}$LSB", color=SECONDARY, fontsize=9)
    ax.text(2.96, -0.68, "有效值约 0.29 LSB", ha="right", fontsize=8.2, color="#333333")
    ax.set_xlim(0, 3)
    ax.set_ylim(-0.85, 0.85)
    ax.set_xlabel("输入（以 LSB 为单位）")
    ax.set_ylabel("量化误差 $\\epsilon$ (LSB)")
    ax.set_title("量化误差是锯齿：不超过半格", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    ns = np.arange(4, 21)
    lsb_mv = 3.3 / 2.0 ** ns * 1e3
    ax.semilogy(ns, lsb_mv, color=PRIMARY, lw=1.8, marker="o", ms=3.5)
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter
    ax.yaxis.set_major_locator(FixedLocator([0.01, 0.1, 1, 10, 100]))
    ax.yaxis.set_major_formatter(FixedFormatter(["0.01", "0.1", "1", "10", "100"]))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.plot([12], [3.3 / 4096 * 1e3], "o", color=SECONDARY, ms=7)
    ax.annotate("n=12：0.806 mV", xy=(12, 0.806), xytext=(4.6, 3.2), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.set_xlabel("分辨率位数 n (bit)")
    ax.set_ylabel("LSB (mV)")
    ax.set_title("每多 1 位，LSB 减半（$V_{ref}$=3.3 V）", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "3.9", "quantize-error-sawtooth", output_dir)


def _nyquist_spectrum(output_dir: Path | None) -> Path:
    """频域混叠：采样把频谱按 fs 复制；fs<2f 时复制谱折回基带。"""
    fig, axes = panel_grid(2, width=4.8, height=3.4)
    f0 = 1.0

    def panel(ax, fs, title, alias_freq=None):
        freq = np.linspace(0, 4.2, 600)
        lp = 1.0 / (1.0 + (freq / (fs / 2)) ** 10)
        ax.axvspan(0, fs / 2, color=YELLOW, alpha=0.18, lw=0)
        ax.plot(freq, lp, color=GREY, ls="--", lw=1.2, label="低通滤波器")
        for k in range(0, 4):
            for sgn in (1, -1):
                fc = k * fs + sgn * f0
                if not (0 < fc <= 4.2):
                    continue
                if k == 0 and sgn == 1:
                    ax.vlines(fc, 0, 1.0, color=PRIMARY, lw=2.6)
                    ax.plot([fc], [1.0], "^", color=PRIMARY, ms=7)
                    ax.text(fc, 1.06, "信号", ha="center", fontsize=8.5, color=PRIMARY)
                elif alias_freq is not None and abs(fc - alias_freq) < 1e-6:
                    ax.vlines(fc, 0, 1.0, color=SECONDARY, lw=2.6, ls="-.")
                    ax.plot([fc], [1.0], "^", color=SECONDARY, ms=7)
                    ax.text(fc, 1.06, "混叠", ha="center", fontsize=8.5, color=SECONDARY)
                else:
                    ax.vlines(fc, 0, 0.85, color=SKY, lw=1.6)
                    ax.plot([fc], [0.85], "^", color=SKY, ms=5)
        ax.axvline(fs / 2, color="#333333", ls=":", lw=1.0)
        ax.text(fs / 2 + 0.05, 0.42, "$f_s/2$", fontsize=9)
        ax.set_xlim(0, 4.2)
        ax.set_ylim(0, 1.3)
        ax.set_xticks([0, 1, 2, 3, 4])
        ax.set_xlabel("频率 (kHz)")
        ax.set_ylabel("幅度（示意）")
        ax.set_title(title, fontsize=10)
        ax.grid(True, ls="--")

    panel(axes[0], 3.0, "$f_s=3$ kHz：复制谱隔开，低通能还原")
    panel(axes[1], 1.5, "$f_s=1.5$ kHz：复制谱折回基带 $\\to$ 混叠", alias_freq=0.5)
    axes[0].legend(loc="upper right", fontsize=8, frameon=False)
    return save(fig, "3.9", "nyquist-spectrum-fold", output_dir)


def _weighted_resistor_dac(output_dir: Path | None) -> Path:
    """4 位权电阻 DAC：R、2R、4R、8R 经开关汇入运放反相端求和。"""
    import schemdraw.elements as elm

    fig, (ax,) = panel_grid(1, width=8.0, height=5.2)

    def dac(d):
        op = d.add(elm.Opamp().at((6.6, 2.6)))
        in1 = op.absanchors["in1"]
        in2 = op.absanchors["in2"]
        out = op.absanchors["out"]

        d += elm.SourceV().at((0.4, 0.0)).up().toy(1.2)
        d += elm.Ground().at((0.4, 0.0))
        d += elm.Line().at((0.4, 1.2)).up().toy(6.2)
        for y, sw, rlab in ((6.0, "D3", "R"), (4.8, "D2", "2R"), (3.6, "D1", "4R"), (2.4, "D0", "8R")):
            d += elm.Dot().at((0.4, y))
            d += elm.Switch().at((0.4, y)).right().tox(1.3).label(sw, loc="top", fontsize=9)
            d += elm.Resistor().at((1.3, y)).right().tox(2.9).label(rlab, loc="top", fontsize=9)
            d += elm.Line().at((2.9, y)).right().tox(5.0)

        d += elm.Line().at((5.0, 2.4)).up().toy(6.0)
        d += elm.Dot().at((5.0, in1[1]))
        d += elm.Line().at((5.0, in1[1])).right().tox(in1[0])
        d += elm.Line().at((5.0, in1[1])).up().toy(7.0)
        d += elm.Resistor().at((5.0, 7.0)).right().tox(out[0]).label("$R_f$", loc="top")
        d += elm.Line().at((out[0], 7.0)).down().toy(out[1])
        d += elm.Line().at(out).right().tox(9.6)

        d += elm.Line().at(in2).left().tox(4.2)
        d += elm.Ground()

    circuit(ax, dac, fontsize=9)
    ax.set_xlim(-1.4, 11.4)
    ax.set_ylim(-1.9, 8.2)
    ax.text(9.7, 2.6, "$V_{out}$", va="center", fontsize=10)
    ax.text(-0.25, 0.6, "$V_{ref}$", ha="right", va="center", fontsize=9)
    ax.set_title("4 位权电阻 DAC：R、2R、4R、8R 汇入反相端求和", fontsize=10.5)
    ax.text(4.7, -1.15, "D3 为最高位（R，权重 1），D0 为最低位（8R，权重 1/8）；"
            "$D_i$=1 时开关接 $V_{ref}$", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "3.9", "weighted-resistor-dac", output_dir)


def _dac_inl_dnl(output_dir: Path | None) -> Path:
    """3 位 DAC 实际阶梯 vs 理想：INL 是整体偏差，DNL 是相邻步长偏差（误差放大示意）。"""
    fig, axes = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.1, 1.0])
    codes = np.arange(8)
    ideal = codes.astype(float)
    actual = np.array([0.0, 0.95, 2.10, 3.05, 3.60, 4.55, 5.65, 6.50])

    ax = axes[0]
    ax.step(codes, ideal, where="post", color=GREY, ls="--", lw=1.4, label="理想：每步 1 LSB")
    ax.step(codes, actual, where="post", color=PRIMARY, lw=2.0, label="实际输出")
    ax.plot(codes, actual, "o", color=PRIMARY, ms=4)
    ax.annotate("", xy=(7.25, 7.0), xytext=(7.25, 6.5),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(7.35, 6.75, "INL=-0.5", fontsize=8.2, color=SECONDARY, va="center")
    ax.annotate("", xy=(3.5, 3.05), xytext=(3.5, 3.60),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(2.55, 3.72, "步长 0.55 LSB\nDNL=-0.45", fontsize=8.2, color=ORANGE)
    ax.set_xlim(-0.3, 8.6)
    ax.set_ylim(-0.4, 7.8)
    ax.set_xlabel("数字码 D")
    ax.set_ylabel("输出 (LSB)")
    ax.set_title("实际阶梯 vs 理想（误差放大示意）", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", fontsize=7.8, frameon=False)

    ax = axes[1]
    inl = actual - ideal
    dnl = np.diff(actual, prepend=actual[0])
    ax.axhline(0, color=GREY, lw=0.8)
    ax.plot(codes, inl, "o-", color=PRIMARY, lw=1.6, ms=4, label="INL：离理想值差多少")
    ax.plot(codes[1:], dnl[1:], "s--", color=SECONDARY, lw=1.4, ms=4, label="DNL：这一步多宽")
    ax.set_xlabel("数字码 D")
    ax.set_ylabel("误差 (LSB)")
    ax.set_xticks(codes)
    ax.set_ylim(-0.62, 0.32)
    ax.set_title("逐码看：整体偏 vs 单步偏", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=7.6, frameon=False)
    return save(fig, "3.9", "dac-inl-dnl", output_dir)


def _sar_trial(output_dir: Path | None) -> Path:
    """3 位 SAR：Vin=0.65 Vref，逐位试 100 -> 110 -> 101。"""
    fig, axes = panel_grid(2, width=5.0, height=3.5, width_ratios=[1.05, 1.0])
    vin = 0.65
    trials = [
        ("试 100", "0.500", "低于 $V_{in}$，留 1", GREEN),
        ("试 110", "0.750", "高于 $V_{in}$，清 0", SECONDARY),
        ("试 101", "0.625", "低于 $V_{in}$，留 1", GREEN),
    ]
    ax = axes[0]
    ax.step([0, 1, 2, 3, 3.4], [0.5, 0.75, 0.625, 0.625, 0.625], where="post",
            color=PRIMARY, lw=2.0, label="$V_{DAC}$")
    ax.axhline(vin, color=SECONDARY, ls="--", lw=1.3)
    ax.text(0.03, vin + 0.025, "$V_{in}$=0.650$V_{ref}$", color=SECONDARY, fontsize=8.5)
    for i, (name, val, dec, col) in enumerate(trials):
        ax.plot([i + 0.5], [[0.5, 0.75, 0.625][i]], "o", color=PRIMARY, ms=5)
        ax.text(i + 0.5, 0.43, "%s\n%s\n%s" % (name, val, dec), ha="center", va="top",
                fontsize=7.8, color=col)
    ax.set_xlim(0, 3.4)
    ax.set_ylim(0.22, 0.86)
    ax.set_xticks([0.5, 1.5, 2.5], ["第 1 拍", "第 2 拍", "第 3 拍"])
    ax.set_ylabel("$V_{DAC}/V_{ref}$")
    ax.set_title("二分搜索：每位试一次，大了就清 0", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper right", fontsize=8, frameon=False)

    ax = axes[1]
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 3, "period": 1},
        {"name": "比较", "kind": "bits", "t0": 0, "dt": 1, "seq": "101"},
        {"name": "b2", "kind": "bits", "t0": 0, "dt": 1, "seq": "111"},
        {"name": "b1", "kind": "bits", "t0": 0, "dt": 1, "seq": "010"},
        {"name": "b0", "kind": "bits", "t0": 0, "dt": 1, "seq": "001", "xlabel": "时钟周期"},
    ]
    timing(ax, rows, t_max=3, phases=[(0, 1, "试 b2"), (1, 2, "试 b1"), (2, 3, "试 b0")])
    ax.set_title("3 个时钟定 3 位：最终 101", fontsize=10)
    return save(fig, "3.9", "sar-trial-staircase", output_dir)


def _dual_slope(output_dir: Path | None) -> Path:
    """双积分 ADC：固定 T1 对 Vin 积分，再用 -Vref 放回 0，T2 正比 Vin。"""
    fig, axes = panel_grid(2, width=4.9, height=3.5)
    ax = axes[0]
    t1 = 2.0
    vref = 1.0
    vin = 0.4
    t2 = vin / vref * t1
    t = np.linspace(0, t1 + t2, 400)
    y = np.where(t <= t1, -vin * t, -vin * t1 + vref * (t - t1))
    ax.axvspan(0, t1, color=SKY, alpha=0.12, lw=0)
    ax.axvspan(t1, t1 + t2, color=ORANGE, alpha=0.14, lw=0)
    ax.plot(t, y, color=PRIMARY, lw=2.0)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(t1, color=GREY, ls=":", lw=1.0)
    ax.annotate("", xy=(t1, 0.22), xytext=(0, 0.22),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
    ax.text(t1 / 2, 0.26, "$T_1$（固定）", ha="center", fontsize=8.5)
    ax.annotate("", xy=(t1 + t2, 0.22), xytext=(t1, 0.22),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.0))
    ax.text(t1 + t2 / 2, 0.26, "$T_2$", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(0.08, -0.34, "斜率 $\\propto -V_{in}$", fontsize=8.2, color=PRIMARY)
    ax.text(t1 + 0.05, -0.12, "斜率 $\\propto +V_{ref}$", fontsize=8.0, color=PRIMARY)
    ax.plot([t1], [-vin * t1], "o", color=SECONDARY, ms=5)
    ax.text(t1 - 0.08, -0.92, "谷值 $\\propto V_{in}$", ha="right", fontsize=8.2, color=SECONDARY)
    ax.set_xlim(0, t1 + t2 + 0.25)
    ax.set_ylim(-1.05, 0.42)
    ax.set_xlabel("时间（以 RC 为单位）")
    ax.set_ylabel("积分器输出")
    ax.set_title("两阶段波形：先积 $V_{in}$，再反积 $-V_{ref}$", fontsize=10)
    ax.grid(True, ls="--")

    ax = axes[1]
    vins = np.linspace(0, 1, 100)
    ax.plot(vins, vins, color=PRIMARY, lw=1.8)
    for v, lab, off in ((0.4, "$V_{in}=0.4$：$T_2=0.8T_1$", (8, -14)),
                        (0.7, "$V_{in}=0.7$：$T_2=1.4T_1$", (6, 8))):
        ax.plot([v], [v], "o", color=SECONDARY, ms=6)
        ax.annotate(lab, xy=(v, v), xytext=off, textcoords="offset points", fontsize=8.2, color=SECONDARY)
    ax.set_xlim(0, 1.2)
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("$V_{in}/V_{ref}$")
    ax.set_ylabel("$T_2/T_1$")
    ax.set_title("放回 0 的时间正比输入：$D=(T_2/T_1)\\times 2^n$", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "3.9", "dual-slope-waveform", output_dir)


def _sigma_delta(output_dir: Path | None) -> Path:
    """Σ-Δ 调制器（积分器 + 比较器 + 1 位 DAC 反馈）+ 抽取滤波器 + 噪声整形频谱。"""
    fig, axes = panel_grid(2, width=5.2, height=3.6, width_ratios=[1.3, 1.0])
    ax = axes[0]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("Σ-Δ ADC：1 位高速调制 + 数字抽取滤波", fontsize=10)

    _box(ax, 0.1, 3.6, 1.2, 1.1, "输入\n$x(t)$", color=GREY, fill="#F4F4F4", fontsize=8.5)
    import matplotlib.patches as mp
    ax.add_patch(mp.Circle((2.4, 4.15), 0.33, facecolor="white", edgecolor=PRIMARY, lw=1.5))
    ax.text(2.4, 4.15, "$\\Sigma$", ha="center", va="center", fontsize=10)
    ax.text(2.15, 3.95, "+", ha="center", va="center", fontsize=9)
    ax.text(2.6, 3.85, "$-$", ha="center", va="center", fontsize=10)
    _box(ax, 3.3, 3.55, 1.4, 1.2, "积分器\n$\\int$", fontsize=8.5)
    _box(ax, 5.3, 3.55, 1.5, 1.2, "比较器\n1 位量化", fontsize=8.5)
    _box(ax, 7.7, 3.55, 2.2, 1.2, "抽取滤波器\n低通 + 降采样", fontsize=8.5)
    ax.text(10.55, 4.15, "低速\n多位码", ha="left", va="center", fontsize=8.5, color=ACCENT)
    _box(ax, 5.2, 1.3, 1.7, 0.95, "1 位 DAC", color=ORANGE, fill="#FFF4E0", fontsize=8.5)

    _arr(ax, (1.3, 4.15), (2.05, 4.15))
    _arr(ax, (2.75, 4.15), (3.3, 4.15))
    _arr(ax, (4.7, 4.15), (5.3, 4.15))
    _arr(ax, (6.8, 4.15), (7.7, 4.15), color=PRIMARY, lw=1.5)
    ax.text(7.25, 5.05, "1 位流（高速）", ha="center", fontsize=7.8, color=PRIMARY)
    _arr(ax, (9.9, 4.15), (10.45, 4.15), color=ACCENT, lw=1.5)
    _arr(ax, (6.05, 3.55), (6.05, 2.25), color=ORANGE)
    _arr(ax, (5.2, 1.78), (2.4, 1.78), color=ORANGE)
    _arr(ax, (2.4, 1.78), (2.4, 3.82), color=ORANGE)
    ax.text(3.4, 1.35, "反馈：把上一次的 1 位判决减回去", ha="center", fontsize=7.8, color=ORANGE)

    ax = axes[1]
    f = np.linspace(0, 0.5, 500)
    shaped = 20 * np.log10(2 * np.sin(np.pi * f) + 1e-6)
    ax.plot(f, np.zeros_like(f), color=GREY, ls="--", lw=1.4, label="未整形：噪声平坦")
    ax.plot(f, shaped, color=PRIMARY, lw=1.9, label="整形后：低频低、高频高")
    fc = 0.04
    filt = -20 * np.log10(1 + (f / fc) ** 4)
    ax.plot(f, filt, color=SECONDARY, lw=1.6, ls="-.", label="抽取滤波器低通")
    ax.axvspan(0, fc, color=YELLOW, alpha=0.25, lw=0)
    ax.text(0.07, -50, "信号带内\n噪声被压低", fontsize=8.2, color="#333333")
    ax.text(0.28, 13, "带外噪声被滤掉", fontsize=8.2, color=SECONDARY)
    ax.set_xlim(0, 0.5)
    ax.set_ylim(-58, 24)
    ax.set_xlabel("归一化频率 $f/f_s$")
    ax.set_ylabel("噪声增益 (dB)")
    ax.set_title("噪声整形：把误差推到高频再滤掉", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", fontsize=7.2, frameon=False)
    return save(fig, "3.9", "sigma-delta-modulator", output_dir)


def _adc_snr_enob(output_dir: Path | None) -> Path:
    """SNR=6.02n+1.76 直线与 ENOB 换算（12 位、实测 70 dB）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    n = np.linspace(4, 20, 100)
    snr = 6.02 * n + 1.76
    ax.plot(n, snr, color=PRIMARY, lw=2.0, label="理想 $SNR=6.02n+1.76$")
    ax.plot([12], [74.0], "o", color=PRIMARY, ms=7)
    ax.annotate("n=12：理论 74.0 dB", xy=(12, 74.0), xytext=(4.5, 92), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))
    ax.axhline(70, color=SECONDARY, ls="--", lw=1.3)
    ax.text(19.8, 71.6, "实测 SNR = 70 dB", ha="right", fontsize=9, color=SECONDARY)
    n_eff = (70 - 1.76) / 6.02
    ax.plot([n_eff], [70], "o", color=SECONDARY, ms=7)
    ax.vlines(n_eff, 20, 70, color=SECONDARY, ls=":", lw=1.1)
    ax.annotate("ENOB = (70-1.76)/6.02 = 11.3 位", xy=(n_eff, 70), xytext=(12.3, 28),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("", xy=(16, 6.02 * 16 + 1.76), xytext=(14, 6.02 * 14 + 1.76),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
    ax.text(13.9, 6.02 * 14 + 1.76 + 5, "每多 1 位：+6.02 dB", fontsize=9, color=ACCENT)
    ax.set_xlim(4, 20)
    ax.set_ylim(20, 135)
    ax.set_xlabel("分辨率位数 n (bit)")
    ax.set_ylabel("SNR (dB)")
    ax.set_title("理想信噪比随位数线性上升：每加一位多 6 dB", fontsize=10.5)
    ax.grid(True, ls="--")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    return save(fig, "3.9", "adc-snr-enob-line", output_dir)


def _adc12_example(output_dir: Path | None) -> Path:
    """算一遍：Vref=3.3 V、n=12 时 LSB=0.806 mV、理论 74.0 dB、实测 70 dB 得 ENOB 11.3。"""
    fig, axes = panel_grid(2, width=4.9, height=3.5)
    ax = axes[0]
    ns = np.arange(8, 17)
    lsb_mv = 3.3 / 2.0 ** ns * 1e3
    colors = [SECONDARY if k == 12 else PRIMARY for k in ns]
    ax.bar(ns, lsb_mv, color=colors, width=0.62)
    ax.set_yscale("log")
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter
    ax.yaxis.set_major_locator(FixedLocator([0.05, 0.1, 1, 10]))
    ax.yaxis.set_major_formatter(FixedFormatter(["0.05", "0.1", "1", "10"]))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.text(12, lsb_mv[4] * 1.7, "0.806 mV", ha="center", fontsize=8.5, color=SECONDARY)
    for k, v in zip(ns, lsb_mv):
        if k != 12:
            ax.text(k, v * 1.4, "%.3g" % v, ha="center", fontsize=6.8, color="#333333")
    ax.set_xlabel("位数 n (bit)")
    ax.set_ylabel("LSB (mV，对数刻度)")
    ax.set_ylim(0.02, 40)
    ax.set_title("$V_{ref}$=3.3 V：12 位 LSB=0.806 mV", fontsize=10)
    ax.grid(True, axis="y", which="both", ls="--")

    ax = axes[1]
    ax.bar([0, 1], [74.0, 70.0], width=0.5, color=[PRIMARY, SECONDARY], alpha=0.65)
    ax.text(0, 75.5, "74.0 dB", ha="center", fontsize=9, color=PRIMARY)
    ax.text(1, 71.5, "70.0 dB", ha="center", fontsize=9, color=SECONDARY)
    ax.set_xticks([0, 1], ["理论（12 位）", "实测"])
    ax.set_ylim(0, 88)
    ax.set_ylabel("SNR (dB)")
    ax.set_title("少 4 dB 相当于少 0.7 位：ENOB=11.3", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    ax.annotate("", xy=(0.3, 74.0), xytext=(0.3, 70.0),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(0.36, 72.0, "4 dB", fontsize=8.5, color=ORANGE, va="center")
    return save(fig, "3.9", "adc-12bit-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(13.4, 4.4), gridspec_kw={"width_ratios": [1.0, 0.95, 1.15]}
    )
    _sample_hold(ax1)
    _quantization(ax2)
    _sar_arch(ax3)
    fig.tight_layout()
    return [
        save_svg(fig, "3.9", "sample-quantize-adc", output_dir),
        _sample_quantize_encode(output_dir),
        _nyquist_aliasing(output_dir),
        _quantize_error(output_dir),
        _nyquist_spectrum(output_dir),
        _weighted_resistor_dac(output_dir),
        _dac_inl_dnl(output_dir),
        _sar_trial(output_dir),
        _dual_slope(output_dir),
        _sigma_delta(output_dir),
        _adc_snr_enob(output_dir),
        _adc12_example(output_dir),
    ]
