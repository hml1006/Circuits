"""5.10 定点实现与量化误差：Q1.15 位权布局与舍入误差。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

from common import (
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.10"]


def _q15_layout(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.2, 3.0))
    ax.set_xlim(-0.2, 16.2)
    ax.set_ylim(-2.0, 2.15)
    ax.axis("off")

    for i in range(16):
        bit = 15 - i
        is_sign = bit == 15
        ax.add_patch(
            Rectangle(
                (i, 0),
                1,
                0.9,
                facecolor="#F6D6C8" if is_sign else "#DCEEF8",
                edgecolor=SECONDARY if is_sign else PRIMARY,
                linewidth=1.4,
            )
        )
        ax.text(i + 0.5, 0.45, f"b{bit}", ha="center", va="center", fontsize=9)
        weight = "$-2^{0}$" if is_sign else f"$2^{{-{15 - bit}}}$"
        ax.text(
            i + 0.5,
            -0.3,
            weight,
            ha="center",
            va="center",
            fontsize=7.4,
            color=OKABE_ITO["grey"],
        )

    ax.annotate(
        "",
        xy=(1.02, 0.95),
        xytext=(1.02, 1.45),
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.3),
    )
    ax.text(1.18, 1.52, "隐含小数点", ha="left", va="bottom",
            fontsize=9.5, color=SECONDARY)

    ax.text(8, 1.86, "Q1.15（Q15）：1 位符号 + 15 位小数，共 16 位",
            ha="center", va="center", fontsize=12)
    ax.text(8, -1.0,
            "可表示范围 $[-1,\\;1-2^{-15}]$；LSB $=2^{-15}\\approx3.05\\times10^{-5}$",
            ha="center", va="center", fontsize=10.5, color=PRIMARY)
    ax.text(8, -1.55,
            "同一串比特，Q 格式不同则数值不同：格式是约定，不是数据本身",
            ha="center", va="center", fontsize=9.5, color=SECONDARY)

    fig.tight_layout()
    return save_svg(fig, "5.10", "q15-layout", output_dir)


def _rounding_error(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    rng = np.random.default_rng(7)
    lsb = 0.5

    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.2))

    ax = axes[0]
    x = np.linspace(-2.2, 2.2, 1000)
    q = np.round(x / lsb) * lsb
    ax.plot(x, q, color=PRIMARY, linewidth=1.8, label="量化输出")
    ax.plot(x, x, color=OKABE_ITO["grey"], linewidth=1.0,
            linestyle="--", label="$y=x$")
    ax.axvline(0.8, color=SECONDARY, linewidth=0.8, linestyle=":")
    ax.annotate(
        "误差 $\\leq$ LSB/2",
        xy=(0.8, 1.0),
        xytext=(0.15, 1.55),
        fontsize=9,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=1.0),
    )
    ax.set_xlabel("输入 $x$")
    ax.set_ylabel("量化值 $Q(x)$")
    ax.set_title("就近取格：误差有界")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(True, linestyle="--")

    ax = axes[1]
    n = np.arange(200)
    xin = rng.uniform(-2, 2, size=n.size)
    err = np.round(xin / lsb) * lsb - xin
    ax.plot(n, err, ".", color=PRIMARY, markersize=4)
    ax.axhline(lsb / 2, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.axhline(-lsb / 2, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax.set_xlabel("样本序号 $n$")
    ax.set_ylabel("误差 $e[n]$")
    ax.set_title("误差波形：限制在 $\\pm$LSB/2")
    ax.set_ylim(-0.42, 0.42)
    ax.grid(True, axis="y", linestyle="--")

    ax = axes[2]
    ax.hist(err, bins=15, density=True, color="#9EC9E2",
            edgecolor=PRIMARY, linewidth=0.8)
    ax.axhline(1 / lsb, color=SECONDARY, linewidth=1.4, linestyle="--",
               label="均匀分布 $1/\\mathrm{LSB}$")
    ax.set_xlabel("误差 $e$")
    ax.set_ylabel("概率密度")
    ax.set_title("方差 $=\\mathrm{LSB}^2/12$")
    ax.legend(frameon=False, loc="upper right")
    ax.grid(True, axis="y", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "5.10", "quantization-error", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.10）：Q 格式、乘法定标、噪声模型、极限环与溢出
# ---------------------------------------------------------------------------

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    bitfield,
    dot_graph,
    panel_grid,
    pole_zero,
    save,
)


def _box(ax, cx, cy, w, h, text, edge=PRIMARY, face="#EAF2F8", fontsize=8.5):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=face,
            edgecolor=edge,
            lw=1.1,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color="#222222")


def _bit_cells(ax, x0, y, bits, decimal_after, cell_w=0.55, h=0.5, sign_idx=0,
               highlight=(), fontsize=9, decimal_color=ORANGE):
    """一行比特格；x0 以格为单位，decimal_after 为小数点前的位数。"""
    for i, ch in enumerate(bits):
        fc, ec = "#DCEEF8", PRIMARY
        if i == sign_idx:
            fc, ec = "#F6D6C8", SECONDARY
        if i in highlight:
            fc, ec = "#FCE4C8", ORANGE
        ax.add_patch(
            Rectangle((x0 * cell_w + i * cell_w, y), cell_w, h, facecolor=fc, edgecolor=ec, lw=1.1)
        )
        ax.text(x0 * cell_w + (i + 0.5) * cell_w, y + h / 2, ch, ha="center", va="center", fontsize=fontsize)
    dx = x0 * cell_w + decimal_after * cell_w
    ax.plot([dx, dx], [y - 0.18, y + h + 0.18], color=decimal_color, ls="--", lw=1.0)
    return dx


def _q_format_interpret(output_dir: Path | None = None) -> Path:
    """1.1：同一串 16 位比特按 Q1.15 / Q7.8 / Q3.12 解读，以及范围与精度的取舍。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.8, 4.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.75, 1.0], wspace=0.22)

    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(-0.6, 16.8)
    ax.set_ylim(-1.8, 4.0)
    ax.axis("off")
    ax.set_title("同一串 16 位比特，按三种 Q 格式读出三个数", fontsize=10)
    bits = "0100110011001101"
    for i, ch in enumerate(bits):
        fc, ec = ("#F6D6C8", SECONDARY) if i == 0 else ("#DCEEF8", PRIMARY)
        ax.add_patch(Rectangle((i, 2.0), 1, 0.62, facecolor=fc, edgecolor=ec, lw=1.0))
        ax.text(i + 0.5, 2.31, ch, ha="center", va="center", fontsize=9)
        ax.text(i + 0.5, 2.68, f"b{15 - i}", ha="center", va="bottom", fontsize=6.8, color=GREY)
    for pos, label, color, ytext in (
        (1, "Q1.15 小数点", SECONDARY, 3.08),
        (4, "Q3.12 小数点", ORANGE, 3.48),
        (8, "Q7.8 小数点", GREEN, 3.08),
    ):
        ax.plot([pos, pos], [1.82, 3.0], color=color, ls="--", lw=1.2)
        ax.text(pos + 0.15, ytext, label, fontsize=8.5, color=color, va="bottom")
    rows = [
        ("Q1.15", "1 符号 + 15 小数", "19661 / $2^{15}$ = 0.6000",
         "$\\mathrm{LSB}=2^{-15}\\approx3.05\\times10^{-5}$", SECONDARY),
        ("Q7.8", "1 符号 + 7 整数 + 8 小数", "19661 / $2^{8}$ = 76.80",
         "$\\mathrm{LSB}=2^{-8}\\approx3.91\\times10^{-3}$", GREEN),
        ("Q3.12", "1 符号 + 3 整数 + 12 小数", "19661 / $2^{12}$ = 4.799",
         "$\\mathrm{LSB}=2^{-12}\\approx2.44\\times10^{-4}$", ORANGE),
    ]
    for k, (name, layout, val, lsb, color) in enumerate(rows):
        y = 1.3 - k * 0.95
        ax.text(0.0, y, "■", color=color, fontsize=10, va="center")
        ax.text(0.4, y, f"{name}（{layout}）", color=color, fontsize=8.8, va="center")
        ax.text(0.4, y - 0.4, f"{val}，{lsb}", color="#333333", fontsize=8.6, va="center")

    ax2 = fig.add_subplot(gs[0, 1])
    labels = ["Q1.15", "Q3.12", "Q7.8"]
    ranges = [2.0, 16.0, 256.0]
    levels = [2**15, 2**12, 2**8]
    ys = np.arange(3)
    ax2.barh(ys + 0.18, ranges, height=0.32, color=PRIMARY, alpha=0.85, label="可表示范围宽度")
    ax2.barh(ys - 0.18, levels, height=0.32, color=ORANGE, alpha=0.85, label="最小刻度分之一（1/LSB）")
    ax2.set_xscale("log")
    ax2.set_yticks(ys, labels)
    ax2.set_xlim(1, 2e6)
    ax2.set_xlabel("数值大小（对数刻度）")
    ax2.set_title("同一 16 位：范围越宽，刻度越粗", fontsize=10)
    for i, (r, lv) in enumerate(zip(ranges, levels)):
        ax2.text(r * 1.15, i + 0.18, f"{r:g}", va="center", fontsize=8, color=PRIMARY)
        ax2.text(lv * 1.15, i - 0.18, f"{lv:g}", va="center", fontsize=8, color=ORANGE)
    ax2.legend(loc="upper right", fontsize=8, frameon=False)
    ax2.grid(True, which="both", ls="--", alpha=0.5)

    fig.suptitle("Q 格式只是约定小数点位置：同样的比特，换格式就换数值", fontsize=11)
    return save(fig, "5.10", "q-format-interpret", output_dir)


def _q_format_arith(output_dir: Path | None = None) -> Path:
    """1.2：定点加减的对齐与进位保护、定点乘法的小数位相加与位宽翻倍。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.1,
                                 gridspec_kw={"width_ratios": [1.0, 1.35]})

    ax1.set_xlim(-5.6, 9.6)
    ax1.set_ylim(-1.5, 3.7)
    ax1.axis("off")
    ax1.set_title("加法：小数点先对齐，结果多留 1 位保护位", fontsize=10)
    cw = 0.55
    _bit_cells(ax1, 0, 2.45, "01100000", 2, cell_w=cw, sign_idx=0)
    _bit_cells(ax1, 0, 1.7, "01000000", 2, cell_w=cw, sign_idx=0)
    _bit_cells(ax1, -1, 0.45, "010100000", 3, cell_w=cw, sign_idx=0, highlight=(0,))
    for y, lab in ((2.45, "1.5（Q1.6）"), (1.7, "1.0（Q1.6）"), (0.45, "和 2.5（9 位）")):
        ax1.text(-0.78, y + 0.25, lab, ha="right", va="center", fontsize=8.5, color="#333333")
    ax1.plot([2 * cw, 2 * cw], [0.15, 3.25], color=ORANGE, ls="--", lw=1.2)
    ax1.text(2 * cw + 0.08, 3.3, "小数点对齐", color=ORANGE, fontsize=8.5, va="bottom")
    ax1.text(-0.55, -0.4, "只留 8 位：10.100000 被读成 -1.5（溢出回绕）", fontsize=8.2, color=SECONDARY)
    ax1.text(-0.55, -0.92, "多留 1 位保护位：010.100000 = 2.5（正确）", fontsize=8.2, color=ORANGE)

    ax2.set_xlim(-5.0, 9.8)
    ax2.set_ylim(-1.8, 3.7)
    ax2.axis("off")
    ax2.set_title("乘法：小数位数相加，位宽翻倍", fontsize=10)
    _bit_cells(ax2, 0, 2.6, "01100000", 2, cell_w=cw, sign_idx=0)
    _bit_cells(ax2, 0, 1.85, "00110000", 2, cell_w=cw, sign_idx=0)
    _bit_cells(ax2, 0, 0.6, "0001001000000000", 4, cell_w=cw, sign_idx=0)
    for y, lab in ((2.6, "1.5（Q1.6）"), (1.85, "0.75（Q1.6）"), (0.6, "乘积 1.125（16 位）")):
        ax2.text(-0.3, y + 0.25, lab, ha="right", va="center", fontsize=8.5, color="#333333")
    ax2.annotate("", xy=(0, 0.38), xytext=(4 * cw, 0.38),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax2.text(2 * cw, 0.12, "4 位（含符号扩展）", ha="center", va="top", fontsize=7.8, color=ORANGE)
    ax2.annotate("", xy=(4 * cw, 0.38), xytext=(16 * cw, 0.38),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax2.text(10 * cw, 0.12, "12 位小数 = 6 + 6", ha="center", va="top", fontsize=8, color=PRIMARY)
    ax2.text(-0.3, -0.62, "回到 Q1.6：右移 6 位并舍入 $\\to$ 01.001000 = 1.125", fontsize=8.2, color="#333333")
    ax2.text(-0.3, -1.14, "右移丢弃低位（产生舍入误差），左移可能溢出", fontsize=8.2, color=GREY)

    fig.suptitle("定点运算三条规则：对齐小数点、位数相加、移位要防溢出", fontsize=10.5)
    return save(fig, "5.10", "q-format-arith", output_dir)


def _q30_bitfield(output_dir: Path | None = None) -> Path:
    """1.3：Q15 x Q15 的 32 位 Q30 乘积位域与右移 15 位取 Q15。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(12.2, 3.9))
    fields = [
        {"name": "扩展", "hi": 31, "lo": 31, "color": GREY},
        {"name": "符号", "hi": 30, "lo": 30, "color": ORANGE},
        {"name": "Q15 结果的小数位 [29:15]", "hi": 29, "lo": 15, "color": PRIMARY,
         "val": "010011001100110"},
        {"name": "被丢弃的低 15 位 [14:0]", "hi": 14, "lo": 0, "color": SECONDARY,
         "val": "100000000000000"},
    ]
    bitfield(ax, fields, width=32, y=0.0, h=0.95, bit_ticks=False)
    ax.set_ylim(-2.05, 2.55)
    ax.plot([2, 2], [-0.35, 1.35], color=ORANGE, ls="--", lw=1.3)
    ax.text(2.15, 1.42, "隐含小数点（Q2.30：bit30 之后）", color=ORANGE, fontsize=8.8, va="bottom")
    ax.text(0, 2.2, "Q15 $\\times$ Q15 的 32 位乘积（Q2.30）：取 [30:15] 即回到 16 位 Q15",
            fontsize=10.5, ha="left", va="center")
    ax.text(0, -0.72,
            "例：19661 $\\times$ 16384 = 322,125,824 = 0x13334000；右移 15 位 = 9830.5，"
            "四舍五入得 9831 = 0x2667",
            fontsize=9, color="#222222")
    ax.text(0, -1.22,
            "右移 15 位：整数部分来自 [30:15]，余下 0.5 LSB 看 bit14；[14:0] 被丢弃产生舍入误差",
            fontsize=8.6, color=GREY)
    ax.text(0, -1.72,
            "bit31 只是符号扩展；真正参与结果的是 bit30（符号）+ bit29..15（15 位小数）",
            fontsize=8.6, color=GREY)
    return save(fig, "5.10", "q30-product", output_dir)


def _q15_mul_walkthrough(output_dir: Path | None = None) -> Path:
    """算一遍：0.6 x 0.5 在 Q15 中量化、相乘、右移 15 位、四舍五入的数值流程。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.6, 4.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.3)
    ax.axis("off")
    ax.set_title("算一遍：0.6 $\\times$ 0.5 在 Q15 里走一遍", fontsize=10.5)
    steps = [
        (1.55, "量化到 Q15\n0.6 $\\to$ 19661 (0x4CCD)\n0.5 $\\to$ 16384 (0x4000)", PRIMARY, "#EAF2F8"),
        (4.55, "Q15 $\\times$ Q15 $\\to$ Q30\n19661 $\\times$ 16384\n= 322,125,824 (0x13334000)", PRIMARY, "#EAF2F8"),
        (7.55, "右移 15 位\n322,125,824 / 32768\n= 9830.5（余 0.5 LSB）", SECONDARY, "#F6D6C8"),
        (10.45, "四舍五入取整\n9831 = 0x2667\n= 0.300018", GREEN, "#E8F5EE"),
    ]
    for cx, txt, edge, face in steps:
        _box(ax, cx, 4.85, 2.5, 1.35, txt, edge=edge, face=face, fontsize=8.4)
    for i in range(3):
        arrow(ax, (steps[i][0] + 1.25, 4.85), (steps[i + 1][0] - 1.25, 4.85), color="#333333", lw=1.3)

    x0, x1 = 1.5, 10.5
    vmin, vmax = 9828.5, 9832.5

    def xmap(v):
        return x0 + (v - vmin) / (vmax - vmin) * (x1 - x0)

    ax.plot([x0, x1], [2.55, 2.55], color=GREY, lw=1.2)
    for v in range(9829, 9833):
        ax.plot([xmap(v), xmap(v)], [2.45, 2.65], color=GREY, lw=1.0)
        ax.text(xmap(v), 2.32, str(v), ha="center", va="top", fontsize=8.5, color=GREY)
    ax.plot([xmap(9830.4), xmap(9830.4)], [2.25, 2.95], color=SECONDARY, ls="--", lw=1.2)
    ax.text(xmap(9830.4), 3.0, "理想 0.3 $\\times$ 32768 = 9830.4", ha="center", va="bottom",
            fontsize=8.8, color=SECONDARY)
    ax.plot([xmap(9831)], [2.55], "o", color=GREEN, ms=8)
    ax.text(xmap(9831) + 0.12, 2.78, "实际 9831", ha="left", va="bottom", fontsize=8.8, color=GREEN)
    ax.annotate("", xy=(xmap(9830.4), 1.98), xytext=(xmap(9831), 1.98),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(xmap(9830.7), 1.72, "误差 +0.6 LSB（约 1 LSB）", ha="center", va="top",
            fontsize=8.8, color=ORANGE)
    ax.text(6.0, 0.82, "结果：9831 / 32768 = 0.300018 $\\approx$ 0.30002（理想 0.3）",
            ha="center", fontsize=9.5, color="#222222")
    ax.text(6.0, 0.28,
            "检查点：右移 15 位；累加器只留 16 位会在相乘时截断；低位 bit14 = 1 时四舍五入进位",
            ha="center", fontsize=8.4, color=GREY)
    return save(fig, "5.10", "q15-mul-walkthrough", output_dir)


def _quant_noise_model(output_dir: Path | None = None) -> Path:
    """2.2：直接 I 型各乘法节点的量化噪声源经 H_i(z) 到输出求和的噪声模型。"""
    noise = {"shape": "box", "style": "rounded,filled", "fillcolor": "#FFF4E0",
             "color": ORANGE, "fontname": "WenQuanYi Zen Hei"}
    hbox = {"shape": "box", "style": "rounded,filled", "fillcolor": "#EAF2F8",
            "color": PRIMARY, "fontname": "WenQuanYi Zen Hei"}
    nodes = []
    for i, src in enumerate(["b0", "b1", "b2", "-a1", "-a2"]):
        nodes.append((f"e{i}", f"e_{i}[n]\n来自 {src} 乘法器\n方差 sigma_e^2", noise))
        nodes.append((f"h{i}", f"H_{i}(z)\n= 1/A(z)", hbox))
    nodes += [
        ("sum", "Σ", {"shape": "circle", "style": "filled", "fillcolor": "#F4F4F4",
                      "color": "#333333", "fontname": "WenQuanYi Zen Hei"}),
        ("y", "y_n[n]\n输出噪声", {"shape": "box", "style": "rounded,filled",
                                    "fillcolor": "#E8F5EE", "color": GREEN,
                                    "fontname": "WenQuanYi Zen Hei"}),
    ]
    edges = []
    for i in range(5):
        edges += [(f"e{i}", f"h{i}"), (f"h{i}", "sum")]
    edges.append(("sum", "y"))
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.45", "nodesep": "0.22",
            "label": "直接 I 型（M=N=2）噪声模型：5 个乘法节点各注入噪声源 e_i[n]，经 H_i(z)=1/A(z) 到输出求和\n"
                     "示例 a_1=0, a_2=0.81（极点 z=+/-j0.9）：G_i = 1/(1-0.81^2) 约 2.91（+4.6 dB），"
                     "总 sigma_y^2 约 5 x 2.91 x sigma_e^2 约 14.6 sigma_e^2",
            "labelloc": "t", "fontsize": "12", "fontname": "WenQuanYi Zen Hei",
        },
    )
    return save_dot(dot, "5.10", "quant-noise-model", output_dir)


def _coeff_quant_poles(output_dir: Path | None = None) -> Path:
    """3.1：8 阶巴特沃斯低通（fc=0.05 fs）系数保留 10 位小数，直接型与二阶节级联的极点偏移。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.4)
    n, fc, bits = 8, 0.05, 10
    wc = np.tan(np.pi * fc)
    poles = np.array([
        (1 + wc * np.exp(1j * np.pi * (2 * k + n + 1) / (2 * n)))
        / (1 - wc * np.exp(1j * np.pi * (2 * k + n + 1) / (2 * n)))
        for k in range(n)
    ])
    scale = 2**bits
    den = np.poly(poles).real
    roots_direct = np.roots(np.round(den * scale) / scale)
    roots_sos = []
    for p in poles:
        if p.imag > 0:
            a = np.array([1.0, -2 * p.real, abs(p) ** 2])
            roots_sos.extend(np.roots(np.round(a * scale) / scale))
    roots_sos = np.array(roots_sos)

    pole_zero(ax1, poles=poles, unit_circle=True, xlim=(-1.35, 1.35), ylim=(-1.35, 1.35),
              title="8 阶直接型：系数量化后极点大幅偏移")
    ax1.plot(roots_direct.real, roots_direct.imag, "o", color=PURPLE, ms=6, mfc="none", mew=1.6)
    for p in poles:
        q = roots_direct[np.argmin(np.abs(roots_direct - p))]
        ax1.annotate("", xy=(q.real, q.imag), xytext=(p.real, p.imag),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9, shrinkA=4, shrinkB=4))
    ax1.text(-1.28, 1.28, "$\\times$ 理想极点\n○ 量化后极点", fontsize=8, va="top", color="#333333")
    ax1.text(-1.28, -0.92, "最大偏移 0.256\n4 个根落到 |z| $\\geq$ 1\n（圆上或圆外）$\\to$ 可能发散",
             fontsize=8, color=ORANGE, va="top")

    pole_zero(ax2, poles=poles, unit_circle=True, xlim=(-1.35, 1.35), ylim=(-1.35, 1.35),
              title="4 个二阶节级联：同样 10 位小数，偏移局部化")
    ax2.plot(roots_sos.real, roots_sos.imag, "o", color=GREEN, ms=7, mfc="none", mew=1.6)
    for p in poles:
        q = roots_sos[np.argmin(np.abs(roots_sos - p))]
        ax2.annotate("", xy=(q.real, q.imag), xytext=(p.real, p.imag),
                     arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9, shrinkA=4, shrinkB=4))
    ax2.text(-1.28, 1.28, "$\\times$ 理想极点\n○ 量化后极点", fontsize=8, va="top", color="#333333")
    ax2.text(-1.28, -0.92, "最大偏移仅 0.0024\n（约 0.3% 半径）\n每个二阶节只管一对极点",
             fontsize=8, color=GREEN, va="top")

    p_zoom = poles[np.argmax(np.abs(poles))]
    q_zoom = roots_sos[np.argmin(np.abs(roots_sos - p_zoom))]
    axins = ax2.inset_axes([0.60, 0.62, 0.37, 0.34])
    axins.plot([p_zoom.real], [p_zoom.imag], "x", color=ORANGE, ms=8, mew=2.0)
    axins.plot([q_zoom.real], [q_zoom.imag], "o", color=GREEN, ms=7, mfc="none", mew=1.6)
    axins.set_xlim(p_zoom.real - 0.008, p_zoom.real + 0.008)
    axins.set_ylim(p_zoom.imag - 0.006, p_zoom.imag + 0.006)
    axins.set_title("最外侧极点放大", fontsize=7.5)
    axins.tick_params(labelsize=6)
    axins.grid(True, ls=":")
    return save(fig, "5.10", "coeff-quant-poles", output_dir)


def _limit_cycle(output_dir: Path | None = None) -> Path:
    """4.：零输入二阶 IIR（极点 r=0.97, w=0.2 pi）在 Q15 舍入下的周期 10、±10 LSB 极限环。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    Q = 2**15
    r, w = 0.97, 0.20
    a1q = np.round(2 * r * np.cos(np.pi * w) * Q) / Q
    a2q = np.round(-r * r * Q) / Q
    N = 700
    y_fx = np.zeros(N)
    y_id = np.zeros(N)
    y_fx[0] = y_id[0] = 0.5
    y_fx[1] = y_id[1] = 0.2
    for k in range(2, N):
        y_fx[k] = np.round((a1q * y_fx[k - 1] + a2q * y_fx[k - 2]) * Q) / Q
        y_id[k] = a1q * y_id[k - 1] + a2q * y_id[k - 2]
    n = np.arange(N)
    ax1.plot(n, y_id * Q, color=PRIMARY, lw=1.8, label="理想（不量化）")
    ax1.plot(n, y_fx * Q, color=SECONDARY, lw=1.3, label="定点（Q15 舍入）")
    ax1.set_xlim(0, 450)
    ax1.set_ylim(-18500, 18500)
    ax1.set_xlabel("样本序号 n")
    ax1.set_ylabel("输出（LSB）")
    ax1.set_title("零输入：理想衰减到 0，定点停在尾巴", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8)
    ax1.text(0.04, 0.08, "初值 0.5 与 0.2；$a_1$=1.56949, $a_2$=-0.94089（Q15）",
             transform=ax1.transAxes, fontsize=8, color=GREY)

    m = (n >= 590) & (n <= 640)
    ax2.plot(n[m], y_fx[m] * Q, "o-", color=SECONDARY, lw=1.2, ms=4, label="定点输出")
    ax2.axhline(10, color=ORANGE, ls="--", lw=1.0)
    ax2.axhline(-10, color=ORANGE, ls="--", lw=1.0)
    ax2.axhline(0, color=PRIMARY, ls=":", lw=1.0, label="理想输出 $\\approx$ 0")
    ax2.set_xlim(590, 640)
    ax2.set_ylim(-16, 16)
    ax2.set_xlabel("样本序号 n")
    ax2.set_ylabel("输出（LSB）")
    ax2.set_title("尾巴放大：周期 10 的小幅自振荡", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.text(0.04, 0.90, "幅度 $\\pm$10 LSB $\\approx \\pm3.1\\times10^{-4}$",
             transform=ax2.transAxes, fontsize=8.5, color=ORANGE)
    return save(fig, "5.10", "limit-cycle", output_dir)


def _overflow_wrap_sat(output_dir: Path | None = None) -> Path:
    """5.1：Q15 累加每步加 0.15，超出 1 后回绕与饱和的对比；下方 4 位补码数值环。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.7,
                                 gridspec_kw={"width_ratios": [1.35, 1.0]})
    Q = 2**15
    step = int(round(0.15 * Q))
    nsteps = 13
    n = np.arange(nsteps)
    ideal = (n + 1) * step / Q
    acc, wrap, sat = 0, [], []
    for _ in range(nsteps):
        acc += step
        wrap.append((((acc + Q) % (2 * Q)) - Q) / Q)
        sat.append(min(max(acc, -Q), Q - 1) / Q)
    ax1.plot(n, ideal, "--", color=GREY, lw=1.4, label="理想累加（不截断）")
    ax1.plot(n, wrap, "o-", color=PURPLE, lw=1.6, ms=4, label="回绕（wrap-around）")
    ax1.plot(n, sat, "s-", color=GREEN, lw=1.6, ms=4, label="饱和（saturation）")
    ax1.axhline(1 - 1 / Q, color=GREY, ls=":", lw=1.0)
    ax1.axhline(-1, color=GREY, ls=":", lw=1.0)
    ax1.text(11.8, 1.13, "Q15 上限 0.99997", ha="right", fontsize=8, color=GREY)
    ax1.text(11.8, -1.14, "Q15 下限 -1", ha="right", fontsize=8, color=GREY)
    ax1.annotate("1.05 溢出 $\\to$ 回绕成 -0.95\n（符号翻转）", xy=(6, wrap[6]),
                 xytext=(1.3, -0.72), fontsize=8.2, color=PURPLE,
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax1.annotate("钳位在 0.99997", xy=(9, sat[9]), xytext=(5.4, 0.58), fontsize=8.2, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.set_xlim(0, 12)
    ax1.set_ylim(-1.25, 2.05)
    ax1.set_xlabel("累加步数 n")
    ax1.set_ylabel("累加值（满量程归一化）")
    ax1.set_title("同一累加结果：回绕 vs 饱和", fontsize=10)
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, fontsize=8)

    ax2.set_xlim(-1.45, 1.45)
    ax2.set_ylim(-1.45, 1.45)
    ax2.axis("off")
    ax2.set_aspect("equal")
    th = np.linspace(0, 2 * np.pi, 200)
    ax2.plot(np.cos(th), np.sin(th), color=GREY, lw=1.0)
    vals = list(range(0, 8)) + list(range(-8, 0))
    for k, v in enumerate(vals):
        ang = np.deg2rad(k * 22.5)
        color = ORANGE if v == 7 else (PURPLE if v == -8 else PRIMARY)
        ax2.plot([np.cos(ang)], [np.sin(ang)], "o", color=color, ms=5)
        ax2.text(1.2 * np.cos(ang), 1.2 * np.sin(ang), str(v), ha="center", va="center",
                 fontsize=8.5, color=color)
    ang1, ang2 = np.deg2rad(157.5), np.deg2rad(180)
    ax2.annotate("", xy=(1.06 * np.cos(ang2), 1.06 * np.sin(ang2)),
                 xytext=(1.06 * np.cos(ang1), 1.06 * np.sin(ang1)),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.6, connectionstyle="arc3,rad=0.35"))
    ax2.text(-1.38, 1.18, "回绕：+7 再 +1 $\\to$ -8", fontsize=8.5, color=PURPLE, ha="left")
    ax2.text(1.38, 1.18, "饱和：停在 +7", fontsize=8.5, color=GREEN, ha="right")
    ax2.set_title("4 位补码数值环", fontsize=10)
    return save(fig, "5.10", "overflow-wrap-sat", output_dir)


def _guard_saturate_path(output_dir: Path | None = None) -> Path:
    """5.2：16x16 乘法 -> 40 位宽累加器（8 位保护位）-> 舍入与饱和 -> 16 位输出。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.8, 4.7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("宽累加器 + 饱和：给溢出留出保护位，再钳位回 Q15", fontsize=10.5)
    steps = [
        (1.15, "输入 x[n]\n16 位 Q15", PRIMARY, "#EAF2F8"),
        (3.7, "16 $\\times$ 16 乘法\n32 位乘积 Q2.30", PRIMARY, "#EAF2F8"),
        (6.45, "40 位累加器\n32 位 + 8 位保护位", ORANGE, "#FFF4E0"),
        (9.1, ">>15 舍入\n饱和钳位", SECONDARY, "#F6D6C8"),
        (11.1, "输出 y[n]\n16 位 Q15", GREEN, "#E8F5EE"),
    ]
    widths = [1.85, 2.05, 2.15, 1.95, 1.65]
    for (cx, txt, edge, face), w in zip(steps, widths):
        _box(ax, cx, 4.95, w, 1.15, txt, edge=edge, face=face, fontsize=8.4)
    for i in range(4):
        x_from = steps[i][0] + widths[i] / 2
        x_to = steps[i + 1][0] - widths[i + 1] / 2
        arrow(ax, (x_from, 4.95), (x_to, 4.95), color="#333333", lw=1.2)

    x0, total_w = 0.6, 10.8
    segs = [
        (8, "保护位 [39:32]\n8 位", "#FFF4E0", ORANGE, True),
        (1, "", "#EEEEEE", GREY, False),
        (16, "Q15 结果位 [30:15]\n16 位", "#DCEEF8", PRIMARY, True),
        (15, "待舍入低位 [14:0]\n15 位", "#F2F2F2", GREY, True),
    ]
    x = x0
    y_bar, h_bar = 2.15, 0.95
    for nb, label, face, edge, wide in segs:
        w = total_w * nb / 40
        ax.add_patch(Rectangle((x, y_bar), w, h_bar, facecolor=face, edgecolor=edge, lw=1.1))
        if wide:
            ax.text(x + w / 2, y_bar + h_bar / 2, label, ha="center", va="center", fontsize=8.4,
                    color="#222222")
        else:
            ax.annotate("bit31 符号扩展", xy=(x + w / 2, y_bar + h_bar), xytext=(x - 0.4, y_bar + h_bar + 0.55),
                        fontsize=7.8, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=0.8))
        x += w
    arrow(ax, (6.45, 4.32), (6.45, 3.2), color=ORANGE, lw=1.1, ls="--")
    ax.text(6.0, 1.55, "累加 8 项最多再涨 3 位（$\\log_2 8=3$）；留 8 位保护位足够，累加过程不溢出",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(6.0, 0.95, "最后：右移 15 位 + 舍入，再饱和到 $[-1,\\;1-2^{-15}]$，避免回绕翻转符号",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(6.0, 0.35, "定标：设计时按 L1/L2 范数缩放各级系数与中间信号，使峰值落在 $(-1,1)$ 内",
            ha="center", fontsize=8.5, color=GREY)
    return save(fig, "5.10", "guard-saturate-path", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _q15_layout(output_dir),
        _rounding_error(output_dir),
        _q_format_interpret(output_dir),
        _q_format_arith(output_dir),
        _q30_bitfield(output_dir),
        _q15_mul_walkthrough(output_dir),
        _quant_noise_model(output_dir),
        _coeff_quant_poles(output_dir),
        _limit_cycle(output_dir),
        _overflow_wrap_sat(output_dir),
        _guard_saturate_path(output_dir),
    ]
