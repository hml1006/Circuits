"""4.40 数据转换器：采样量化台阶与 StrongARM 比较器拓扑。"""

from pathlib import Path

import numpy as np

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_schemdraw, save_svg, setup_matplotlib

CHAPTERS = ["4.40"]


def _quantization(output_dir: Path | None) -> Path:
    """4 位量化：输入—输出台阶与量化误差。"""
    plt = setup_matplotlib()

    nbits = 4
    vfs = 1.0
    lsb = vfs / 2**nbits
    vin = np.linspace(0, vfs, 2000)
    code = np.round(vin / lsb)
    vq = code * lsb
    err_lsb = (vq - vin) / lsb

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.0, 5.2), sharex=True,
        gridspec_kw={"height_ratios": [2.1, 1.0], "hspace": 0.12},
    )
    ax1.plot(vin, vin / lsb, "--", color=OKABE_ITO["grey"], linewidth=1.0, label="理想直线")
    ax1.step(vin, code, where="mid", color=PRIMARY, linewidth=1.5, label="量化输出")
    ax1.set_ylabel("数字码 (LSB)")
    ax1.set_title("采样量化：把连续电压切成 LSB 台阶")
    ax1.set_ylim(-0.5, 2**nbits - 0.5)
    ax1.grid(True, linestyle="--", alpha=0.6)
    ax1.legend(loc="upper left", frameon=False)
    ax1.text(
        0.52, 1.2,
        f"$N={nbits}$，$V_{{FS}}=1$ V\n$V_{{LSB}}=V_{{FS}}/2^N={lsb*1e3:.1f}$ mV",
        fontsize=9.5, color="#333333",
        bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "pad": 3},
    )

    ax2.plot(vin, err_lsb, color=SECONDARY, linewidth=1.2)
    ax2.axhline(0.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax2.axhline(-0.5, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0)
    ax2.set_xlabel("输入电压 $V_{in}$ (V)")
    ax2.set_ylabel("误差 (LSB)")
    ax2.set_ylim(-0.8, 0.8)
    ax2.set_yticks([-0.5, 0, 0.5])
    ax2.grid(True, linestyle="--", alpha=0.6)
    ax2.text(0.02, 0.58, "最大误差 ±0.5 LSB", fontsize=9, color="#555555")
    fig.tight_layout()
    return save_svg(fig, "4.40", "sampling-quantization", output_dir)


def _strongarm(output_dir: Path | None) -> Path:
    """StrongARM 锁存比较器：预充 PMOS、交叉耦合 NMOS、输入对与尾开关。"""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.config(font=FONT_FAMILY, fontsize=9)
    d = schemdraw.Drawing()
    d.config(unit=1.2)

    # VDD 轨
    d += elm.Line().at((3.4, 7.6)).to((8.6, 7.6))
    d += elm.Label().at((5.4, 7.95)).label("VDD")

    # 左右两条支路：预充 PMOS → 输出节点 → 锁存 NMOS → 输入 NMOS
    for x in (4.0, 8.0):
        d += elm.PMos(theta=0).at((x, 7.6))
        d += elm.Dot().at((x, 5.6))
        d += elm.NMos(theta=0).at((x, 5.6))
        d += elm.NMos(theta=0).at((x, 3.6))

    # 尾节点与尾开关
    d += elm.Line().at((4.0, 1.6)).to((8.0, 1.6))
    d += elm.Line().at((6.0, 1.6)).down().to((6.0, 1.2))
    d += elm.NMos(theta=0).at((6.0, 1.2))
    d += elm.Ground().at((6.0, -0.8))

    # 预充管栅极：同名为 CLK，短引线标注，避免长线穿过器件
    d += elm.Line().at((3.0, 7.0)).left().to((2.5, 7.0))
    d += elm.Label().at((2.15, 7.2)).label("CLK")
    d += elm.Line().at((7.0, 7.0)).left().to((6.5, 7.0))
    d += elm.Label().at((6.15, 7.2)).label("CLK")

    # 交叉耦合：栅极接对侧输出
    d += elm.Line().at((3.0, 5.0)).to((8.0, 5.6)).color("#777777").linestyle("--")
    d += elm.Line().at((7.0, 5.0)).to((4.0, 5.6)).color("#777777").linestyle("--")

    # 输入对栅极
    d += elm.Line().at((3.0, 3.0)).left().to((1.9, 3.0))
    d += elm.Label().at((1.55, 3.2)).label("$V_{in+}$")
    d += elm.Line().at((7.0, 3.0)).right().to((8.1, 3.0))
    d += elm.Label().at((8.45, 3.2)).label("$V_{in-}$")

    # 尾开关栅极
    d += elm.Line().at((5.0, 1.0)).left().to((4.2, 1.0))
    d += elm.Label().at((3.85, 1.2)).label("CLK")

    # 输出
    d += elm.Line().at((4.0, 5.6)).left().to((3.2, 5.6))
    d += elm.Label().at((2.85, 5.8)).label("OUTP")
    d += elm.Line().at((8.0, 5.6)).right().to((8.8, 5.6))
    d += elm.Label().at((9.15, 5.8)).label("OUTN")

    # 阶段标注
    d += elm.Label().at((9.0, 6.85)).label("预充")
    d += elm.Label().at((9.0, 4.65)).label("锁存")
    d += elm.Label().at((9.0, 2.55)).label("输入")
    d += elm.Label().at((6.9, 0.35)).label("尾开关")

    return save_schemdraw(d, "4.40", "strongarm-comparator", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.40）：指标可视化、比较器结构与内部波形
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, point, save, timing
from matplotlib.ticker import NullFormatter


def _inl_dnl(output_dir: Path | None) -> Path:
    """3 位 ADC 的 DNL/INL：第 5 码宽度为 0（失码），DNL_5=-1 LSB，INL 是 DNL 的累加。"""
    fig, axes = panel_grid(3, ncols=1, width=6.2, height=2.2)
    widths = np.array([1.10, 0.85, 1.30, 1.05, 1.35, 0.00, 1.25, 1.10])
    edges = np.concatenate([[0.0], np.cumsum(widths)])
    codes = np.arange(8)
    dnl = widths - 1.0
    inl = np.concatenate([[0.0], np.cumsum(dnl)[:-1]])

    ax = axes[0]
    ax.step(np.arange(9), np.arange(9), where="post", color=GREY, ls="--", lw=1.1, label="理想台阶：每格恰好 1 LSB")
    ax.step(edges, np.arange(9), where="post", color=PRIMARY, lw=1.7, label="实际台阶")
    ax.annotate(
        "第 5 码宽度为 0：输出从 4 直接跳到 6（失码）",
        xy=(edges[5], 5.0), xytext=(2.1, 7.0), fontsize=8.5, color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.set_xlim(0, 8)
    ax.set_ylim(-0.3, 8.0)
    ax.set_ylabel("输出码")
    ax.set_title("(a) 实际台阶 vs 理想台阶：台阶宽度不匀", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="center left", frameon=False, fontsize=8.5)

    ax = axes[1]
    bar_colors = [SECONDARY if d <= -1.0 else PRIMARY for d in dnl]
    ax.bar(codes, dnl, width=0.6, color=bar_colors, alpha=0.85)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax.axhline(-0.5, color=GREY, ls=":", lw=1.0)
    ax.text(-0.45, 0.55, "+0.5 LSB", fontsize=8, color="#555555")
    ax.text(-0.45, -0.74, "-0.5 LSB", fontsize=8, color="#555555")
    ax.annotate(
        "$DNL_5=-1$ LSB：这一码整格消失", xy=(4.68, -1.0), xytext=(0.75, -0.92),
        fontsize=8.5, color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9),
    )
    ax.set_xlim(-0.7, 7.7)
    ax.set_ylim(-1.32, 0.82)
    ax.set_xticks(codes)
    ax.set_ylabel("DNL (LSB)")
    ax.set_xlabel("码值 k")
    ax.set_title("(b) $DNL_k=(V_{k+1}-V_k)/V_{LSB}-1$：单级台阶比 1 LSB 宽或窄多少", fontsize=10)
    ax.grid(True, axis="y", ls="--")

    ax = axes[2]
    ax.axhspan(-0.5, 0.5, color=GREEN, alpha=0.08, lw=0)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax.axhline(-0.5, color=GREY, ls=":", lw=1.0)
    ax.plot(codes, inl, "o-", color=SECONDARY, lw=1.6, ms=4.5)
    point(ax, 5, inl[5], "累计偏到 0.65 LSB", dx=-92, dy=4, color=SECONDARY)
    ax.text(0.05, 0.55, "±0.5 LSB 参考带", fontsize=8, color=GREEN)
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(-0.62, 0.92)
    ax.set_xticks(codes)
    ax.set_xlabel("码值 k")
    ax.set_ylabel("INL (LSB)")
    ax.set_title("(c) $INL_k=\\sum DNL_i$：把前面每一级的偏差一路累加", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "4.40", "inl-dnl", output_dir)


def _adc_spectrum(output_dir: Path | None) -> Path:
    """ADC 输出 FFT：基波 61 MHz、谐波合成 THD 约 -72 dB、最大杂散 HD3 定 SFDR=74 dBc、噪声底定 SNR=70 dB。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.8)
    rng = np.random.default_rng(7)
    fs = 1000.0
    f_in = 61.0
    harms = [(2, -82.0), (3, -74.0), (4, -88.0), (5, -79.0), (6, -92.0), (7, -85.0)]
    freqs = np.linspace(2, fs / 2, 700)
    floor = -97.0 + rng.uniform(-1.8, 1.8, freqs.size)
    ax.fill_between(freqs, -110, floor, color=GREY, alpha=0.18, lw=0)
    ax.plot(freqs, floor, color=GREY, lw=0.6)
    ax.vlines(f_in, -110, 0.0, color=PRIMARY, lw=2.2)
    ax.plot([f_in], [0.0], "o", color=PRIMARY, ms=5)
    ax.text(f_in + 9, -3.0, "基波 61 MHz（0 dBFS）", color=PRIMARY, fontsize=9)
    for k, amp in harms:
        fk = k * f_in
        ax.vlines(fk, -110, amp, color=SECONDARY, lw=1.6)
        ax.plot([fk], [amp], "o", color=SECONDARY, ms=3.5)
        if k == 3:
            ax.text(fk - 4, amp + 2.0, "HD%d" % k, ha="right", va="bottom", fontsize=8.5, color=SECONDARY)
        else:
            ax.text(fk, amp + 2.0, "HD%d" % k, ha="center", va="bottom", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(183, 0), xytext=(183, -74), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text(190, -42, "SFDR = 74 dBc\n（基波与最大杂散 HD3 之差）", color=ORANGE, fontsize=8.8)
    ax.text(250, -62, "各次谐波合成 THD = -72 dB", color="#333333", fontsize=8.8)
    ax.annotate("噪声底：积分后 SNR = 70 dB", xy=(36, -94), xytext=(4, 6.5), fontsize=8.8, color="#555555",
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.text(
        0.985, 0.96, "SNDR = 68 dB\n（噪声 + 谐波合起来）", transform=ax.transAxes, ha="right", va="top",
        fontsize=8.8, bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "pad": 3},
    )
    ax.set_xlim(0, 500)
    ax.set_ylim(-110, 16)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("幅度 (dBFS)")
    ax.set_title("ADC 输出频谱：SFDR 看最大杂散，THD 看谐波总和，SNR 看噪声底", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "4.40", "adc-spectrum", output_dir)


def _comparator_count(output_dir: Path | None) -> Path:
    """比较器数量：Flash 需 2^N-1 个并行比较器，SAR 只用 1 个逐次复用。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    ns = np.arange(4, 13)
    flash = 2.0 ** ns - 1
    ax.bar(ns, flash, bottom=0.8, width=0.6, color=PRIMARY, alpha=0.82, label="Flash：$2^N-1$ 个并行比较器")
    ax.plot(ns, np.ones_like(ns, dtype=float), "o-", color=SECONDARY, lw=1.8, ms=6,
            label="SAR：1 个比较器逐次复用")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 3e5)
    for n in (4, 8, 12):
        ax.text(n, 2 ** n - 1, "%d" % (2 ** n - 1), ha="center", va="bottom", fontsize=8.5, color=PRIMARY)
    ax.annotate(
        "每多 1 位比较器翻一倍\n12 位要 4095 个，面积功耗都不可接受",
        xy=(11.75, 4400), xytext=(12.0, 1.1e4), ha="right", fontsize=8.8, color="#333333",
        arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9),
    )
    ax.set_xlabel("分辨率 N (bit)")
    ax.set_ylabel("比较器数量（对数刻度）")
    ax.set_xticks(ns)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.8)
    ax.set_title("比较器数量：Flash 指数增长，SAR 恒定 1 个", fontsize=10)
    return save(fig, "4.40", "comparator-count", output_dir)


def _ct_comparator(output_dir: Path | None) -> Path:
    """连续时间比较器：差分对 + 尾电流源，传递特性限幅；增益有限时小差值只放大一点点。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)

    def ct(d):
        d += elm.Line().at((0.9, 5.2)).to((5.9, 5.2))
        d += elm.Label().at((3.4, 5.55)).label("VDD")
        for x in (1.6, 5.2):
            d += elm.Resistor().at((x, 5.2)).down().to((x, 3.6)).label("$R_D$", loc="top")
            d += elm.Dot().at((x, 3.6))
            d += elm.NMos(theta=0).at((x, 3.6))
        d += elm.Line().at((1.6, 1.6)).to((5.2, 1.6))
        d += elm.Dot().at((3.4, 1.6))
        d += elm.SourceI().at((3.4, 1.6)).down().to((3.4, 0.2)).label("$I_{SS}$", loc="bottom")
        d += elm.Ground().at((3.4, 0.2))
        d += elm.Line().at((0.6, 3.0)).left().to((0.15, 3.0))
        d += elm.Label().at((-0.15, 3.25)).label("$V_{IN+}$")
        d += elm.Line().at((4.2, 3.0)).left().to((3.3, 3.0))
        d += elm.Label().at((3.05, 3.25)).label("$V_{IN-}$")
        d += elm.Label().at((2.05, 2.55)).label("M1")
        d += elm.Label().at((5.65, 2.55)).label("M2")
        d += elm.Line().at((5.2, 3.6)).right().to((6.1, 3.6))
        d += elm.Label().at((6.45, 3.8)).label("$V_{out}$")

    circuit(ax1, ct)
    ax1.set_title("(a) 差分对 + 尾电流源：开环高增益放大", fontsize=10)

    ax = ax2
    av, vdd = 50.0, 1.0
    vid = np.linspace(-50, 50, 1000)
    vout = np.clip(vdd / 2 + av * vid * 1e-3, 0.0, vdd)
    ax.plot(vid, vout, color=PRIMARY, lw=2.0, label="$V_{out}=A_v\\,(V_{IN+}-V_{IN-})$，超出即限幅")
    ax.axhline(vdd, color=GREY, ls=":", lw=1.0)
    ax.axhline(0.0, color=GREY, ls=":", lw=1.0)
    ax.axvline(0.0, color=GREY, lw=0.8)
    ax.axvspan(-10, 10, color=SKY, alpha=0.18, lw=0)
    ax.text(-48, 0.06, "饱和：判为低电平", fontsize=8.5, color="#555555")
    ax.text(-48, 0.90, "饱和：判为高电平", fontsize=8.5, color="#555555")
    ax.annotate("线性放大区 $\\pm$10 mV\n斜率 $A_v$=50", xy=(4, 0.70), xytext=(-46, 0.50),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("$V_{LSB}$=244 $\\mu$V 只换来 12 mV 输出变化", xy=(0.244, 0.512), xytext=(5, 0.18),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(-50, 50)
    ax.set_ylim(-0.08, 1.12)
    ax.set_xlabel("输入差 $V_{IN+}-V_{IN-}$ (mV)")
    ax.set_ylabel("$V_{out}$ (V)")
    ax.set_title("(b) 传递特性：增益越大，小差值越容易分开", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "4.40", "ct-comparator", output_dir)


def _dt_comparator_timing(output_dir: Path | None) -> Path:
    """离散时间比较器：预放大级 + 锁存级；CLK 低时预放大，CLK 高时再生锁存。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4, width_ratios=[1.0, 1.35])

    ax1.set_xlim(-0.1, 6.5)
    ax1.set_ylim(0.3, 3.3)
    ax1.axis("off")
    for x0, txt, edge, face in ((1.6, "预放大级", PRIMARY, "#EAF2F8"), (4.0, "锁存级", SECONDARY, "#FBEDE6")):
        ax1.add_patch(FancyBboxPatch((x0, 1.75), 1.4, 1.0, boxstyle="round,pad=0.06",
                                     facecolor=face, edgecolor=edge, lw=1.4))
        ax1.text(x0 + 0.7, 2.25, txt, ha="center", va="center", fontsize=10)

    def arrow(x0, y0, x1, y1):
        ax1.annotate("", xy=(x1, y1), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))

    arrow(0.55, 2.55, 1.6, 2.55)
    arrow(0.55, 1.95, 1.6, 1.95)
    ax1.text(0.45, 2.72, "$V_{in+}$", ha="right", fontsize=9.5)
    ax1.text(0.45, 1.72, "$V_{in-}$", ha="right", fontsize=9.5)
    arrow(3.0, 2.25, 4.0, 2.25)
    arrow(5.4, 2.25, 6.15, 2.25)
    ax1.text(6.25, 2.25, "Q", ha="left", va="center", fontsize=10.5, color=PRIMARY)
    ax1.plot([2.3, 4.7], [0.95, 0.95], color="#333333", lw=1.2)
    arrow(2.3, 0.95, 2.3, 1.65)
    arrow(4.7, 0.95, 4.7, 1.65)
    ax1.text(3.5, 0.62, "CLK", ha="center", va="center", fontsize=10, color=ORANGE)
    ax1.set_title("(a) 结构：预放大级 + 锁存级，共用一只时钟", fontsize=10)

    def vpre(t):
        ph = np.mod(t, 2.0)
        return np.where(ph < 1.0, 0.8 * (1 - np.exp(-ph / 0.22)), 0.8 * (1 - np.exp(-1.0 / 0.22)))

    def qout(t):
        ph = np.mod(t, 2.0)
        return np.where(ph < 1.0, 0.0, 1 - np.exp(-(ph - 1.0) / 0.12))

    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 2, "period": 2},
        {"name": "$V_{pre}$", "kind": "analog", "fn": vpre, "t0": 0, "t1": 2, "ylim": (0, 1), "color": PRIMARY},
        {"name": "Q", "kind": "analog", "fn": qout, "t0": 0, "t1": 2, "ylim": (0, 1), "color": SECONDARY,
         "xlabel": "时间（单位：比较周期 T）"},
    ]
    timing(ax2, rows, t_max=2.0,
           phases=[(0, 1, "复位/预放大（CLK 低）"), (1, 2, "再生/锁存（CLK 高）")],
           marks=[(1.0, "CLK 上升沿")])
    ax2.set_title("(b) 两拍：先放大输入差，再由正反馈拉成逻辑电平", fontsize=10)
    return save(fig, "4.40", "dt-comparator-timing", output_dir)


def _strongarm_waveform(output_dir: Path | None) -> Path:
    """StrongARM 内部节点：复位预充、共同放电、正反馈分离；t_res 随输入差按对数增长。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.9)

    def vtail(t):
        return np.where(t < 1.0, 0.85, 0.15 + 0.70 * np.exp(-(t - 1.0) / 0.05))

    def outp(t):
        y = np.where(t < 1.0, 1.0, 1.0 - 0.28 * np.clip((t - 1.0) / 0.35, 0, 1))
        return np.where(t >= 1.35, 0.72 * (1 - np.clip((t - 1.35) / 0.30, 0, 1)), y)

    def outn(t):
        y = np.where(t < 1.0, 1.0, 1.0 - 0.28 * np.clip((t - 1.0) / 0.35, 0, 1))
        return np.where(t >= 1.35, 0.72 + 0.28 * np.clip((t - 1.35) / 0.30, 0, 1), y)

    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 2, "period": 2},
        {"name": "$V_{tail}$", "kind": "analog", "fn": vtail, "t0": 0, "t1": 2, "ylim": (0, 1), "color": GREEN},
        {"name": "OUTP", "kind": "analog", "fn": outp, "t0": 0, "t1": 2, "ylim": (0, 1), "color": PRIMARY},
        {"name": "OUTN", "kind": "analog", "fn": outn, "t0": 0, "t1": 2, "ylim": (0, 1), "color": SECONDARY,
         "xlabel": "时间（单位：比较周期 T）"},
    ]
    timing(ax1, rows, t_max=2.0,
           phases=[(0, 1, "复位：输出预充到 VDD"), (1, 2, "比较：共同放电 $\\to$ 再生分离")],
           marks=[(1.0, "CLK 上升沿"), (1.35, "开始分离"), (1.65, "判决完成")])
    ax1.set_title("(a) 一拍的内部波形（设 $V_{in+}>V_{in-}$，OUTP 被拉低）", fontsize=10)

    tau_ps, vdd, apre = 10.0, 1.0, 4.0
    dvin = np.logspace(-4, -2, 400)
    tres = tau_ps * np.log(vdd / (dvin * apre))
    ax2.semilogx(dvin * 1e3, tres, color=PRIMARY, lw=2.0)
    lsb_mv = 1.0 / 2 ** 12 * 1e3
    t_lsb = tau_ps * np.log(vdd / (lsb_mv * 1e-3 * apre))
    ax2.plot([lsb_mv], [t_lsb], "o", color=ORANGE, ms=5)
    ax2.annotate("$V_{LSB}$=244 $\\mu$V 时约 69 ps", xy=(lsb_mv, t_lsb), xytext=(0.115, 80.5),
                 fontsize=8.8, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.annotate("$\\Delta V_{in}$ 每小 10 倍，$t_{res}$ 只多 $\\ln 10\\cdot\\tau\\approx$23 ps",
                 xy=(0.3, 66), xytext=(0.115, 46), fontsize=8.8, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.set_xlim(0.1, 10)
    ax2.set_ylim(20, 90)
    ax2.set_xticks([0.1, 0.3, 1, 3, 10])
    ax2.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("输入差 $\\Delta V_{in}$ (mV，对数刻度)")
    ax2.set_ylabel("分辨率时间 $t_{res}$ (ps)")
    ax2.set_title("(b) $t_{res}=\\tau_{regen}\\ln\\,[V_{DD}/(\\Delta V_{in}A_{pre})]$：输入越小等得越久，但只按对数变久", fontsize=10)
    ax2.grid(True, which="both", ls="--")
    return save(fig, "4.40", "strongarm-waveform", output_dir)


def _double_tail(output_dir: Path | None) -> Path:
    """双尾比较器：第一级输入对 + 下尾管预放大，第二级交叉耦合对 + 上尾管再生；总时间 = 两段相加。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.8, width_ratios=[1.5, 1.0])

    def dt(d):
        # ---------- 第一级：预放大 ----------
        d += elm.Line().at((0.6, 5.4)).to((4.8, 5.4))
        d += elm.Label().at((2.7, 5.75)).label("VDD")
        d += elm.PMos(theta=0).at((1.4, 5.4))
        d += elm.PMos(theta=0).at((4.0, 5.4)).flip()
        d += elm.Dot().at((1.4, 3.4))
        d += elm.Dot().at((4.0, 3.4))
        d += elm.NMos(theta=0).at((1.4, 3.4))
        d += elm.NMos(theta=0).at((4.0, 3.4)).flip()
        # 二极管连接负载：栅极绕到外侧再接自己的漏
        d += elm.Line().at((0.4, 4.8)).left().to((0.1, 4.8))
        d += elm.Line().at((0.1, 4.8)).down().to((0.1, 3.4))
        d += elm.Line().at((0.1, 3.4)).right().to((1.4, 3.4))
        d += elm.Line().at((5.0, 4.8)).right().to((5.3, 4.8))
        d += elm.Line().at((5.3, 4.8)).down().to((5.3, 3.4))
        d += elm.Line().at((5.3, 3.4)).left().to((4.0, 3.4))
        # 输入对栅极
        d += elm.Line().at((0.4, 2.8)).left().to((-0.1, 2.8))
        d += elm.Label().at((-0.45, 3.0)).label("$V_{in+}$")
        d += elm.Line().at((5.0, 2.8)).right().to((5.5, 2.8))
        d += elm.Label().at((5.85, 3.0)).label("$V_{in-}$")
        # 源极汇合 + 下尾管（NMOS，CLK）
        d += elm.Line().at((1.4, 1.4)).to((4.0, 1.4))
        d += elm.Dot().at((2.7, 1.4))
        d += elm.NMos(theta=0).at((2.7, 1.4))
        d += elm.Ground().at((2.7, -0.6))
        d += elm.Line().at((1.7, 0.8)).left().to((1.2, 0.8))
        d += elm.Label().at((0.95, 0.95)).label("CLK")
        d += elm.Label().at((0.95, 3.7)).label("$V_{1+}$")
        d += elm.Label().at((4.6, 3.7)).label("$V_{1-}$")
        d += elm.Label().at((3.3, 0.45)).label("下尾管")
        d += elm.Label().at((2.7, -1.55)).label("第一级：预放大")
        # ---------- 第二级：再生锁存 ----------
        d += elm.Line().at((6.1, 5.4)).to((11.5, 5.4))
        d += elm.Label().at((8.8, 5.75)).label("VDD")
        d += elm.PMos(theta=0).at((8.8, 5.4))
        d += elm.Line().at((7.8, 4.8)).left().to((7.3, 4.8))
        d += elm.Label().at((7.05, 4.95)).label("CLK")
        d += elm.Dot().at((8.8, 3.4))
        d += elm.Line().at((7.2, 3.4)).to((10.4, 3.4))
        d += elm.Dot().at((7.2, 1.4))
        d += elm.Dot().at((10.4, 1.4))
        d += elm.PMos(theta=0).at((7.2, 3.4))
        d += elm.PMos(theta=0).at((10.4, 3.4)).flip()
        d += elm.NMos(theta=0).at((7.2, 1.4))
        d += elm.NMos(theta=0).at((10.4, 1.4)).flip()
        d += elm.Line().at((7.2, -0.6)).to((10.4, -0.6))
        d += elm.Dot().at((8.8, -0.6))
        d += elm.Ground().at((8.8, -0.6))
        # 交叉耦合：左管栅极接右输出，右管栅极接左输出
        d += elm.Line().at((6.2, 2.8)).to((6.2, 0.8))
        d += elm.Line().at((11.4, 2.8)).to((11.4, 0.8))
        d += elm.Line().at((6.2, 1.8)).to((10.4, 1.4)).color("#777777").linestyle("--")
        d += elm.Line().at((11.4, 1.8)).to((7.2, 1.4)).color("#777777").linestyle("--")
        # 输出
        d += elm.Line().at((7.2, 1.4)).left().to((6.4, 1.4))
        d += elm.Label().at((5.75, 1.55)).label("OUTP")
        d += elm.Line().at((10.4, 1.4)).right().to((11.15, 1.4))
        d += elm.Label().at((11.85, 1.55)).label("OUTN")
        d += elm.Label().at((9.45, 4.4)).label("上尾管")
        d += elm.Label().at((8.8, 2.55)).label("交叉耦合对")
        d += elm.Label().at((8.8, -1.55)).label("第二级：再生")

    circuit(ax1, dt)
    ax1.set_title("(a) 双尾结构：两级尾管分别控制预放大与再生", fontsize=10)

    ax = ax2
    t = np.linspace(0, 2, 1200)
    clk = np.where(t < 1.0, 0.0, 1.0)
    ax.plot(t, 2.35 + 0.35 * clk, color="#333333", lw=1.4)
    ax.text(-0.07, 2.52, "CLK", ha="right", va="center", fontsize=10)
    v1p = np.where(t < 1.0, 1.0, 0.05 + 0.95 * np.exp(-(t - 1.0) / 0.22))
    v1n = np.where(t < 1.0, 1.0, 0.42 + 0.58 * np.exp(-(t - 1.0) / 0.35))
    ax.plot(t, 1.15 + 0.9 * v1p, color=PRIMARY, lw=1.6)
    ax.plot(t, 1.15 + 0.9 * v1n, color=PRIMARY, lw=1.6, ls="--")
    ax.text(-0.07, 1.60, "$V_1$", ha="right", va="center", fontsize=10)
    ax.text(1.52, 1.06, "$V_{1+}$", color=PRIMARY, fontsize=8.5)
    ax.text(1.52, 1.74, "$V_{1-}$", color=PRIMARY, fontsize=8.5)
    outp = np.where(t < 1.0, 1.0,
                    np.where(t < 1.3, 1.0 - 0.15 * (t - 1.0) / 0.3,
                             np.where(t < 1.8, 0.85 * (1 - (t - 1.3) / 0.5), 0.0)))
    outn = np.where(t < 1.0, 1.0,
                    np.where(t < 1.3, 1.0 - 0.15 * (t - 1.0) / 0.3,
                             np.where(t < 1.8, 0.85 + 0.15 * (t - 1.3) / 0.5, 1.0)))
    ax.plot(t, outp, color=SECONDARY, lw=1.7)
    ax.plot(t, outn, color=GREEN, lw=1.7)
    ax.text(-0.07, 0.50, "OUT", ha="right", va="center", fontsize=10)
    ax.text(1.55, 0.62, "OUTN", color=GREEN, fontsize=8.5, ha="center")
    ax.text(1.55, 0.14, "OUTP", color=SECONDARY, fontsize=8.5, ha="center")
    for tt in (1.0, 1.3, 1.8):
        ax.axvline(tt, color=GREY, ls=":", lw=1.0)
    ax.annotate("", xy=(1.3, 2.95), xytext=(1.0, 2.95), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(1.15, 2.76, "$t_{pre}$", ha="center", fontsize=9, color=ORANGE)
    ax.annotate("", xy=(1.8, 2.95), xytext=(1.3, 2.95), arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.2))
    ax.text(1.55, 2.76, "$t_{regen}$", ha="center", fontsize=9, color=PURPLE)
    ax.text(1.0, 3.18, "CLK 上升", ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-0.15, 3.45)
    ax.set_yticks([])
    ax.set_xlabel("时间（单位：比较周期 T）")
    ax.set_title("(b) 两级接力：$t_{res,DT}\\approx t_{pre}+t_{regen}$", fontsize=10)
    for sp in ("left", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(True, axis="x", ls="--")
    return save(fig, "4.40", "double-tail", output_dir)


def _regen_growth(output_dir: Path | None) -> Path:
    """再生比较器：交叉耦合反相器形成正反馈，差值按指数增长；初始差值越小，到阈值越久（对数关系）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    ax1.set_xlim(0, 6.2)
    ax1.set_ylim(0, 3.4)
    ax1.axis("off")
    for x0, name in ((1.0, "INV1"), (3.4, "INV2")):
        ax1.add_patch(Rectangle((x0, 1.7), 1.4, 1.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
        ax1.text(x0 + 0.7, 2.2, name, ha="center", va="center", fontsize=10)
    ax1.plot([2.4, 3.4], [2.2, 2.2], color="#333333", lw=1.4)
    ax1.plot([2.9], [2.2], "o", color="#333333", ms=4)
    ax1.text(2.9, 2.42, "Q", ha="center", fontsize=11, color=PRIMARY)
    ax1.plot([4.8, 5.5, 5.5, 0.4, 0.4, 1.0], [2.2, 2.2, 0.9, 0.9, 2.2, 2.2], color="#333333", lw=1.4)
    ax1.text(5.6, 1.55, "QB", fontsize=11, color=SECONDARY)
    ax1.annotate("", xy=(5.5, 1.12), xytext=(5.5, 1.48), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax1.annotate("", xy=(0.4, 1.48), xytext=(0.4, 1.12), arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax1.text(2.9, 0.32, "Q 越高 $\\to$ 把 QB 压得越低 $\\to$ 又把 Q 推得更高", ha="center", fontsize=9, color="#333333")
    ax1.set_title("(a) 交叉耦合反相器对：首尾相接形成正反馈", fontsize=10)

    ax = ax2
    tau_ps = 10.0
    t = np.linspace(0, 130, 600)
    for dv0, col, lab in ((1e-3, GREEN, "$\\Delta V_0$=1 mV"), (10e-3, PRIMARY, "$\\Delta V_0$=10 mV"),
                          (100e-3, SECONDARY, "$\\Delta V_0$=100 mV")):
        ax.semilogy(t, dv0 * np.exp(t / tau_ps), color=col, lw=1.8, label=lab)
    ax.axhline(0.5, color=ORANGE, ls="--", lw=1.2)
    ax.text(74, 0.115, "逻辑阈值 $V_{logic}$=0.5 V", fontsize=8.5, color=ORANGE)
    for dv0, col in ((1e-3, GREEN), (10e-3, PRIMARY), (100e-3, SECONDARY)):
        tt = tau_ps * np.log(0.5 / dv0)
        ax.plot([tt], [0.5], "o", color=col, ms=5)
        ax.plot([tt, tt], [1e-4, 0.5], ls=":", color=col, lw=0.9)
        ax.text(tt + 1.5, 1.35e-4, "%.0f ps" % tt, fontsize=8, color=col)
    ax.text(128, 2.2, "$\\Delta V_0$ 小 10 倍\n$t_{res}$ 多 $\\ln 10\\cdot\\tau\\approx$23 ps", ha="right", va="center",
            fontsize=8.5, color="#333333")
    ax.set_xlim(0, 130)
    ax.set_ylim(1e-4, 5.0)
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1, 5])
    ax.set_yticklabels(["1e-4", "1e-3", "1e-2", "0.1", "1", "5"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("时间 t (ps)")
    ax.set_ylabel("差值 $|\\Delta V|$ (V，对数刻度)")
    ax.set_title("(b) $\\Delta V(t)=\\Delta V_0 e^{t/\\tau_{regen}}$：到阈值的时间按对数走", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    return save(fig, "4.40", "regen-growth", output_dir)


def _comparator_nonideal(output_dir: Path | None) -> Path:
    """比较器三件非理想：失调（翻转点偏移）、回踢（输入尖峰）、亚稳态（概率随时间指数下降）。"""
    fig, axes = panel_grid(3, width=3.7, height=3.3)

    ax = axes[0]
    vid = np.linspace(-20, 20, 800)
    vos = 5.0
    ax.plot(vid, 1.0 / (1.0 + np.exp(-vid / 0.5)), "--", color=GREY, lw=1.3, label="理想：在 0 翻转")
    ax.plot(vid, 1.0 / (1.0 + np.exp(-(vid - vos) / 0.5)), color=PRIMARY, lw=1.9, label="实际：在 $V_{os}$ 翻转")
    ax.axvline(0.0, color=GREY, lw=0.8)
    ax.axvline(vos, color=ORANGE, ls=":", lw=1.2)
    ax.annotate("$V_{os}$=5 mV", xy=(vos, 0.5), xytext=(8.5, 0.2), color=ORANGE, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(0.97, 0.08, "$\\sigma_{V_{os}}\\approx A_{VT}/\\sqrt{WL}$", transform=ax.transAxes,
            ha="right", fontsize=8.5, color="#333333")
    ax.set_xlim(-20, 20)
    ax.set_ylim(-0.05, 1.15)
    ax.set_xlabel("输入差 (mV)")
    ax.set_ylabel("输出（归一化）")
    ax.set_title("(a) 失调：翻转点偏离 0", fontsize=9.5)
    ax.legend(loc="upper left", frameon=False, fontsize=7.5)
    ax.grid(True, ls="--")

    ax = axes[1]
    t = np.linspace(0, 3.0, 900)
    kick = np.where(t < 1.0, 0.0, 30.0 * np.exp(-(t - 1.0) / 0.35))
    ax.plot(t, kick, color=SECONDARY, lw=1.8)
    ax.axhline(0.0, color=GREY, lw=0.8)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(1.06, 29.0, "判决瞬间", fontsize=8.5, color="#555555")
    ax.text(0.05, 21.5, "输入被顶起 30 mV，\n随后按 RC 衰减", fontsize=8.5, color=SECONDARY)
    ax.text(0.05, 3.5, "$V_{kickback}\\approx\\frac{C_{GD}}{C_{GD}+C_{in}}\\Delta V_{out}$",
            fontsize=9.5, color="#333333")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-3, 35)
    ax.set_xlabel("时间 (ns)")
    ax.set_ylabel("输入扰动 (mV)")
    ax.set_title("(b) 回踢：输出跳变经 $C_{GD}$ 顶回输入", fontsize=9.5)
    ax.grid(True, ls="--")

    ax = axes[2]
    tr = np.linspace(0, 150, 500)
    p = 2.44e-4 * np.exp(-tr / 10.0)
    ax.semilogy(tr, p, color=PRIMARY, lw=1.9)
    ax.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(2, 0.35, "$V_{LSB}/V_{DD}$", fontsize=8.5, color="#555555")
    for tt, col in ((50.0, ORANGE), (100.0, GREEN)):
        pp = 2.44e-4 * np.exp(-tt / 10.0)
        ax.plot([tt], [pp], "o", color=col, ms=5)
        ax.annotate("%.0f ps：%.1e" % (tt, pp), xy=(tt, pp), xytext=(-10, 14), textcoords="offset points",
                    fontsize=8, color=col, arrowprops=dict(arrowstyle="->", color=col, lw=0.8))
    ax.set_xlim(0, 150)
    ax.set_ylim(1e-10, 2.0)
    ax.set_yticks([1e-10, 1e-8, 1e-6, 1e-4, 1e-2, 1])
    ax.set_yticklabels(["1e-10", "1e-8", "1e-6", "1e-4", "1e-2", "1"])
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("允许等待的时间 $t_{res}$ (ps)")
    ax.set_ylabel("亚稳态概率 $P_{meta}$")
    ax.set_title("(c) 亚稳态：多等 $\\tau$，概率乘 1/e", fontsize=9.5)
    ax.grid(True, which="both", ls="--")
    return save(fig, "4.40", "comparator-nonideal", output_dir)


def _offset_storage(output_dir: Path | None) -> Path:
    """输入失调存储：校准相 phi1 短接输入把 V_os 存到 C_cal，比较相 phi2 串入信号把 V_os 抵消。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4, width_ratios=[1.2, 1.0])

    def oos(d):
        op = d.add(elm.Opamp().at((4.6, 2.1)).label("比较器", loc="center"))
        yt, yb = 3.4, 0.8
        for y, vname, vlab_y, side in ((yt, "$V_{in+}$", 3.58, "top"), (yb, "$V_{in-}$", 0.56, "bottom")):
            d += elm.Label().at((0.3, vlab_y)).label(vname)
            d += elm.Line().at((0.5, y)).to((0.8, y))
            d += elm.Switch().at((0.8, y)).right().to((1.7, y)).label("$\\phi_2$", loc=side)
            d += elm.Line().at((1.7, y)).to((2.0, y))
            d += elm.Dot().at((2.0, y))
            d += elm.Line().at((2.0, y)).to((2.4, y))
            d += elm.Capacitor().at((2.4, y)).right().to((3.3, y)).label("$C_{cal}$", loc="top")
        d += elm.Line().at((3.3, yt)).right().to((4.1, yt))
        d += elm.Line().at((4.1, yt)).down().to((4.1, op.in1[1]))
        d += elm.Line().at((4.1, op.in1[1])).right().to(op.in1)
        d += elm.Line().at((3.3, yb)).right().to((4.1, yb))
        d += elm.Line().at((4.1, yb)).up().to((4.1, op.in2[1]))
        d += elm.Line().at((4.1, op.in2[1])).right().to(op.in2)
        # 校准开关 phi1：节点 A、B 经开关接到 VCM
        d += elm.Line().at((2.0, yt)).down().to((2.0, 3.3))
        d += elm.Switch().at((2.0, 3.3)).down().to((2.0, 2.5))
        d += elm.Label().at((1.42, 2.9)).label("$\\phi_1$")
        d += elm.Line().at((2.0, 2.5)).to((2.0, 2.15))
        d += elm.Dot().at((2.0, 2.1))
        d += elm.Switch().at((2.0, 2.05)).down().to((2.0, 1.25))
        d += elm.Label().at((1.42, 1.65)).label("$\\phi_1$")
        d += elm.Line().at((2.0, 1.25)).to((2.0, yb))
        d += elm.Line().at((2.0, 2.1)).right().to((2.6, 2.1))
        d += elm.Label().at((2.95, 2.1)).label("$V_{CM}$")
        d += elm.Line().at(op.out).right().to((7.4, 2.1))
        d += elm.Label().at((7.75, 2.25)).label("OUT")

    circuit(ax1, oos)
    ax1.set_title("(a) 输入失调存储：$C_{cal}$ 串在输入上，$\\phi_1$ 校准、$\\phi_2$ 比较", fontsize=9.5)

    def vc(t):
        return np.where(t < 0.3, 0.4 * (1 - np.exp(-t / 0.07)), 0.4)

    rows = [
        {"name": "$\\phi_1$", "kind": "levels", "color": PRIMARY, "levels": [(0, 1, 1), (1, 2, 0)]},
        {"name": "$\\phi_2$", "kind": "levels", "color": SECONDARY, "levels": [(0, 1, 0), (1, 2, 1)]},
        {"name": "$V_{C}$", "kind": "analog", "fn": vc, "t0": 0, "t1": 2, "ylim": (0, 1), "color": GREEN,
         "xlabel": "时间（单位：比较周期 T）"},
    ]
    timing(ax2, rows, t_max=2.0, phases=[(0, 1, "校准：存 $V_{os}$"), (1, 2, "比较：抵消 $V_{os}$")])
    ax2.set_title("(b) 两相开关：校准相存失调，比较相把它减掉", fontsize=9.5)
    return save(fig, "4.40", "offset-storage", output_dir)


def _enob_budget(output_dir: Path | None) -> Path:
    """算一遍配图：SNDR 68 dB -> ENOB 11.0 bit；V_LSB=244 uV，量化噪声 70.5 uV 与比较器预算 70 uV 同量级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)

    sndr = np.linspace(50, 80, 300)
    enob = (sndr - 1.76) / 6.02
    ax1.plot(sndr, enob, color=PRIMARY, lw=2.0, label="$ENOB=(SNDR-1.76)/6.02$")
    ax1.axhline(12, color=GREY, ls=":", lw=1.0)
    ax1.axvline(74.0, color=GREY, ls=":", lw=1.0)
    ax1.plot([74.0], [12.0], "o", color=GREY, ms=5)
    ax1.annotate("理想 74 dB $\\to$ 12 bit", xy=(74.0, 12.0), xytext=(76.5, 13.15), ha="right",
                 fontsize=8.5, color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax1.plot([68.0], [11.0], "o", color=SECONDARY, ms=6)
    ax1.annotate("实测 68 dB $\\to$ 11 bit", xy=(68.0, 11.0), xytext=(70.0, 9.0), ha="left",
                 fontsize=8.8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(50, 82)
    ax1.set_ylim(7.5, 13.6)
    ax1.set_xlabel("实测 SNDR (dB)")
    ax1.set_ylabel("有效位数 ENOB (bit)")
    ax1.set_title("(a) 比理想少 6 dB 正好丢 1 位", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)

    ax = ax2
    items = ["满量程", "最小刻度 $V_{LSB}$", "量化噪声", "比较器噪声预算"]
    vals = [1e6, 244.1, 70.5, 70.0]
    labels = ["1 V", "244 $\\mu$V", "70.5 $\\mu$V", "70 $\\mu$V（约 0.29 LSB）"]
    cols = [GREY, PRIMARY, GREEN, SECONDARY]
    ypos = np.arange(len(items))
    ax.barh(ypos, vals, color=cols, alpha=0.85, height=0.55)
    ax.set_xscale("log")
    for y, v, txt in zip(ypos, vals, labels):
        ax.text(v * 1.3, y, txt, va="center", fontsize=8.8, color="#333333")
    ax.set_yticks(ypos)
    ax.set_yticklabels(items, fontsize=8.8)
    ax.set_xlim(30, 5e7)
    ax.invert_yaxis()
    ax.set_xlabel("等效输入电压 ($\\mu$V，对数刻度)")
    ax.set_title("(b) 噪声预算：比较器噪声与量化噪声同量级", fontsize=10)
    ax.grid(True, axis="x", which="both", ls="--")
    return save(fig, "4.40", "enob-budget", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _quantization(output_dir),
        _strongarm(output_dir),
        _inl_dnl(output_dir),
        _adc_spectrum(output_dir),
        _comparator_count(output_dir),
        _ct_comparator(output_dir),
        _dt_comparator_timing(output_dir),
        _strongarm_waveform(output_dir),
        _double_tail(output_dir),
        _regen_growth(output_dir),
        _comparator_nonideal(output_dir),
        _offset_storage(output_dir),
        _enob_budget(output_dir),
    ]
