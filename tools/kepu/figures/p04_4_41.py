"""4.41 SAR 与流水线 ADC：逐次逼近流程与流水线时空图。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.41"]

DOT = r"""
digraph sar {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.75];

  sample [label="采样\nVin 到 CDAC"];
  init   [label="置当前位=1\n其余低位=0"];
  dac    [label="CDAC 输出\nVDAC"];
  cmp    [label="比较器\nVin > VDAC ?"];
  keep   [label="保留该位 = 1", fillcolor="#E8F5EE", color="#009E73"];
  clear  [label="该位清零", fillcolor="#FDECEA", color="#B03A2E"];
  next   [label="移到下一位"];
  done   [label="N 位完成\n输出 D[N-1:0]", fillcolor="#FFF4E0", color="#D55E00"];

  sample -> init -> dac -> cmp;
  cmp -> keep  [label="是"];
  cmp -> clear [label="否"];
  keep -> next;
  clear -> next;
  next -> dac [label="还有位", style=dashed];
  next -> done [label="N 次后"];
}
"""


def _pipeline_timing(output_dir: Path | None) -> Path:
    """5 级流水线：每个时钟推进一级，延迟 5 拍、吞吐 1 拍/样本。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(8.4, 3.8))

    n_stages = 5
    n_cycles = 10
    colors = [PRIMARY, SECONDARY, ACCENT, OKABE_ITO["orange"], OKABE_ITO["reddish_purple"]]

    for sample in range(6):
        for stage in range(n_stages):
            cycle = sample + stage
            if cycle >= n_cycles:
                continue
            ax.add_patch(
                Rectangle(
                    (cycle + 0.05, n_stages - stage - 0.9), 0.9, 0.8,
                    facecolor=colors[sample % len(colors)], edgecolor="white",
                    linewidth=1.0, alpha=0.85,
                )
            )
            ax.text(
                cycle + 0.5, n_stages - stage - 0.5,
                f"S{sample + 1}", ha="center", va="center", fontsize=8.5, color="white",
            )

    ax.set_xlim(0, n_cycles)
    ax.set_ylim(0, n_stages + 0.5)
    ax.set_xticks(range(n_cycles + 1))
    ax.set_yticks([i + 0.5 for i in range(n_stages)])
    ax.set_yticklabels([f"第 {n_stages - i} 级" for i in range(n_stages)])
    ax.set_xlabel("时钟周期")
    ax.set_title("流水线时空图：同一拍各级都在处理不同样本")
    ax.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax.tick_params(axis="y", length=0)

    ax.annotate(
        "", xy=(5.0, 5.18), xytext=(0.0, 5.18),
        arrowprops={"arrowstyle": "<->", "color": OKABE_ITO["grey"], "lw": 1.0},
    )
    ax.text(2.5, 5.28, "单样本延迟 5 拍", ha="center", fontsize=9, color="#555555")
    ax.text(0.25, 0.12, "之后每拍吐出一个结果", fontsize=9, color="#555555")

    fig.tight_layout()
    return save_svg(fig, "4.41", "pipeline-timing", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.41）：CDAC 结构、SAR 时序与流水线原理
# ---------------------------------------------------------------------------

from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, SKY, arrow, circuit, dot_graph, panel_grid, point, save, timing


def _sar_architecture(output_dir: Path | None) -> Path:
    """SAR 闭环：采样保持、比较器、SAR 逻辑与 CDAC 反馈；替换原 ASCII 框图。"""
    nodes = [
        ("vin", "Vin", {"shape": "plaintext", "style": "", "color": "#333333"}),
        ("sh", "S/H\n采样保持", None),
        ("cmp", "比较器\nVin > VDAC ?", None),
        ("logic", "SAR 逻辑\n逐位试探", {"fillcolor": "#FFF4E0", "color": "#D55E00"}),
        ("dout", "D[N-1:0]\nN 位数字码", {"fillcolor": "#E8F5EE", "color": "#009E73"}),
        ("cdac", "CDAC\n电容阵列", None),
    ]
    edges = [
        ("vin", "sh"),
        ("sh", "cmp"),
        ("cmp", "logic", "比较结果"),
        ("logic", "dout", "逐位定码"),
        ("logic", "cdac", "当前位开关", {"style": "dashed", "color": "#D55E00", "constraint": "false"}),
        ("cdac", "cmp", "VDAC", {"style": "dashed", "color": "#0072B2", "constraint": "false"}),
    ]
    src = dot_graph(
        nodes,
        edges,
        rankdir="LR",
        graph_attrs={
            "label": "SAR 一次转换的闭环：比较结果决定当前位，CDAC 随之切换试探电压",
            "labelloc": "t",
            "fontsize": "12",
            "fontname": "WenQuanYi Zen Hei",
            "nodesep": "0.35",
            "ranksep": "0.55",
        },
    )
    return save_dot(src, "4.41", "sar-architecture", output_dir)


def _cdac_binary(output_dir: Path | None) -> Path:
    """二进制加权 CDAC：4 位电容阵列 + Vin=0.60 Vref 的 4 次试探阶梯。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.35, 1.0])

    def cdac(d):
        d += elm.Label().at((0.05, 3.55)).label("$V_{in}$")
        d += elm.Switch().at((0.15, 3.2)).right().to((1.0, 3.2)).label("$\\phi_s$", loc="top")
        d += elm.Line().at((1.0, 3.2)).to((7.2, 3.2))
        for x, cl, bl in ((1.5, "$C_u$", "$b_0$"), (3.0, "$2C_u$", "$b_1$"),
                          (4.5, "$4C_u$", "$b_2$"), (6.0, "$8C_u$", "$b_3$")):
            d += elm.Dot().at((x, 3.2))
            d += elm.Capacitor().at((x, 3.2)).down().length(1.1)
            d += elm.Label().at((x + 0.42, 2.72)).label(cl, fontsize=8.5)
            d += elm.Switch().at((x, 2.1)).down().length(0.9)
            d += elm.Label().at((x + 0.42, 1.58)).label(bl, fontsize=8.5)
            d += elm.Line().down().length(0.2)
            d += elm.Ground()
        d += elm.Line().at((7.2, 3.2)).right().to((7.8, 3.2))
        d += elm.Label().at((8.3, 3.2)).label("$V_x$")

    circuit(ax1, cdac, fontsize=8.5)
    x0, x1 = ax1.get_xlim()
    y0, y1 = ax1.get_ylim()
    ax1.set_xlim(x0 - 0.1, x1 + 1.5)
    ax1.set_ylim(y0 - 0.8, y1)
    ax1.set_title("(a) 4 位二进制加权 CDAC：$b_k$=1 接 $V_{ref}$，0 接 GND", fontsize=9.5)

    ax = ax2
    vin = 0.60
    trials = [0.5, 0.75, 0.625, 0.5625]
    keep = [True, False, False, True]
    ax.axhline(vin, color=ORANGE, ls="--", lw=1.3)
    ax.step([0, 1, 2, 3, 4], trials + [trials[-1]], where="post", color=PRIMARY, lw=1.8)
    labels = ["第 1 位 MSB", "第 2 位", "第 3 位", "第 4 位 LSB"]
    for i, (v, k, lab) in enumerate(zip(trials, keep, labels)):
        c = GREEN if k else SECONDARY
        ax.plot([i + 0.5], [v], "o", color=c, ms=6)
        dy = -0.05 if v > 0.65 else 0.045
        ax.text(i + 0.5, v + dy, ("保留 1" if k else "清零 0"), ha="center", fontsize=8, color=c)
        ax.text(i + 0.5, 0.335, lab, ha="center", fontsize=7.8, color="#555555")
    ax.text(0.05, vin + 0.015, "$V_{in}$=0.60 V", ha="left", va="bottom", fontsize=8, color=ORANGE)
    ax.text(3.96, 0.49, "$V_{DAC}$ 试探电压", ha="right", va="top", fontsize=8, color=PRIMARY)
    ax.set_xlim(0, 4)
    ax.set_ylim(0.31, 0.88)
    ax.set_xticks([])
    ax.set_xlabel("4 次逐位试探（MSB $\\to$ LSB）")
    ax.set_ylabel("CDAC 输出电压 (V)")
    ax.grid(True, ls="--")
    ax.text(0.03, 0.965, "结果 1001（0.5625 V）\n误差 37.5 mV < 1 LSB（62.5 mV）",
            transform=ax.transAxes, fontsize=8, va="top",
            bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "pad": 3})
    ax.set_title("(b) $V_{in}=0.60$ V：4 次试探得 1001", fontsize=9.5)
    return save(fig, "4.41", "cdac-binary", output_dir)


def _cdac_split_c2c(output_dir: Path | None) -> Path:
    """分段 CDAC 与 C-2C 结构并排；替换原两个 ASCII 结构块。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.9)

    def cap_v(ax, x, y0, y1, color=PRIMARY):
        ym = (y0 + y1) / 2
        ax.plot([x, x], [y0, ym + 0.07], color="#333333", lw=1.1)
        ax.plot([x, x], [ym - 0.07, y1], color="#333333", lw=1.1)
        ax.plot([x - 0.15, x + 0.15], [ym + 0.07, ym + 0.07], color=color, lw=1.8)
        ax.plot([x - 0.15, x + 0.15], [ym - 0.07, ym - 0.07], color=color, lw=1.8)

    def cap_h(ax, x, y, color=PRIMARY):
        ax.plot([x - 0.08, x - 0.08], [y - 0.16, y + 0.16], color=color, lw=1.8)
        ax.plot([x + 0.08, x + 0.08], [y - 0.16, y + 0.16], color=color, lw=1.8)

    def switch_to_gnd(ax, x, y_top):
        ax.plot([x, x], [y_top, y_top - 0.25], color="#333333", lw=1.0)
        ax.plot([x - 0.1, x + 0.12], [y_top - 0.42, y_top - 0.27], color="#333333", lw=1.0)
        ax.plot([x, x], [y_top - 0.42, y_top - 0.62], color="#333333", lw=1.0)
        for k, half in enumerate((0.14, 0.09, 0.04)):
            ax.plot([x - half, x + half], [y_top - 0.62 - k * 0.07] * 2, color="#333333", lw=0.9)

    # (a) 分段 CDAC
    ax = ax1
    ax.set_xlim(0, 7.6)
    ax.set_ylim(-0.3, 4.35)
    ax.axis("off")
    ax.plot([0.65, 2.9], [3.3, 3.3], color="#333333", lw=1.2)
    for x in (0.95, 1.65, 2.35):
        ax.plot([x], [3.3], "o", color="#333333", ms=3)
        cap_v(ax, x, 3.3, 2.0)
        switch_to_gnd(ax, x, 2.0)
    ax.plot([2.9], [3.3], "o", color="#333333", ms=4)
    ax.plot([2.9, 3.35], [3.3, 3.3], color="#333333", lw=1.2)
    cap_h(ax, 3.45, 3.3, color=ORANGE)
    ax.plot([3.55, 4.0], [3.3, 3.3], color="#333333", lw=1.2)
    ax.text(3.45, 3.62, "$C_{bridge}$", ha="center", fontsize=9, color=ORANGE)
    ax.plot([4.0, 6.15], [3.3, 3.3], color="#333333", lw=1.2)
    for x in (4.4, 5.1, 5.8):
        ax.plot([x], [3.3], "o", color="#333333", ms=3)
        cap_v(ax, x, 3.3, 2.0)
        switch_to_gnd(ax, x, 2.0)
    ax.text(1.65, 4.02, "MSB 段（高 $N_1$ 位）", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(5.1, 4.02, "LSB 段（低 $N_2$ 位）", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(1.65, 0.58, "MSB 段：$C_{u,M}, 2C_{u,M}, ..., 2^{N_1-1}C_{u,M}$", ha="center", fontsize=8)
    ax.text(5.1, 0.58, "LSB 段：$C_{u,L}, 2C_{u,L}, ..., 2^{N_2-1}C_{u,L}$", ha="center", fontsize=8)
    ax.text(3.8, -0.02, "$C_{bridge}=\\frac{C_{u,M}\\,C_{u,L}}{C_{u,M}-C_{u,L}}$，取 $C_{u,M}=2^{N_2}C_{u,L}$ 时 $C_{bridge}=C_{u,L}$",
            ha="center", fontsize=8.5)
    ax.set_title("(a) 分段 CDAC：MSB 段 + 桥接电容 + LSB 段", fontsize=9.5)

    # (b) C-2C 梯形
    ax = ax2
    ax.set_xlim(0, 7.6)
    ax.set_ylim(-0.3, 4.35)
    ax.axis("off")
    series_x = (1.2, 2.4, 3.6, 4.8, 6.0)
    ax.text(0.15, 3.35, "$V_{in}$", fontsize=9.5)
    ax.text(6.9, 3.35, "$V_{DAC}$", fontsize=9.5)
    segs = [(0.45, series_x[0] - 0.08)]
    for i in range(len(series_x) - 1):
        segs.append((series_x[i] + 0.08, series_x[i + 1] - 0.08))
    segs.append((series_x[-1] + 0.08, 6.75))
    for x0, x1 in segs:
        ax.plot([x0, x1], [3.1, 3.1], color="#333333", lw=1.2)
    for x in series_x:
        cap_h(ax, x, 3.1)
        ax.text(x, 3.42, "$C$", ha="center", fontsize=8.5, color=PRIMARY)
    shunt_x = (1.8, 3.0, 4.2, 5.4)
    bit_labels = ("$b_{N-1}$", "$b_{N-2}$", "...", "$b_0$")
    for x, bl in zip(shunt_x, bit_labels):
        ax.plot([x], [3.1], "o", color="#333333", ms=3)
        cap_v(ax, x, 3.1, 1.85)
        ax.text(x + 0.22, 2.48, "$2C$", fontsize=8.5, va="center", color=SECONDARY)
        switch_to_gnd(ax, x, 1.85)
        ax.text(x, 0.98, bl, ha="center", fontsize=8.5)
    ax.text(3.8, 0.55, "串联全是 $C$、并联全是 $2C$：只有两种电容值", ha="center", fontsize=8.5)
    ax.text(3.8, 0.12, "面积：二进制 $O(2^N)$ $\\to$ 分段 $O(2^{N_1}+2^{N_2})$，C-2C 为 $O(N)$",
            ha="center", fontsize=8.5)
    ax.set_title("(b) C-2C 梯形网络：匹配好、面积小", fontsize=9.5)
    return save(fig, "4.41", "cdac-split-c2c", output_dir)


def _bottom_plate_timing(output_dir: Path | None) -> Path:
    """底板采样：电路 + phi_sb 先断、phi_s 后断的时序；替换原 ASCII 块。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4, width_ratios=[1.0, 1.25])

    def bp(d):
        d += elm.Label().at((0.0, 3.05)).label("$V_{in}$")
        d += elm.Line().at((0.15, 2.75)).to((0.5, 2.75))
        d += elm.Switch().at((0.5, 2.75)).right().to((1.6, 2.75)).label("$\\phi_s$", loc="top")
        d += elm.Line().at((1.6, 2.75)).to((2.2, 2.75))
        d += elm.Dot().at((2.2, 2.75))
        d += elm.Capacitor().at((2.2, 2.75)).down().length(1.2)
        d += elm.Label().at((2.65, 2.15)).label("$C_s$", fontsize=9.5)
        d += elm.Dot().at((2.2, 1.55))
        d += elm.Switch().at((2.2, 1.55)).down().length(0.9).label("$\\phi_{sb}$", loc="bottom")
        d += elm.Ground().at((2.2, 0.65))
        d += elm.Line().at((2.2, 2.75)).right().to((3.4, 2.75))
        d += elm.Label().at((3.85, 2.75)).label("$V_c$")

    circuit(ax1, bp, fontsize=9)
    x0, x1 = ax1.get_xlim()
    y0, y1 = ax1.get_ylim()
    ax1.set_xlim(x0 - 0.1, x1 + 1.0)
    ax1.set_ylim(y0 - 0.8, y1)
    ax1.set_title("(a) 底板采样开关：$\\phi_{sb}$ 接底板到地，$\\phi_s$ 接输入", fontsize=9.5)

    def vc(t):
        return np.where(t < 2.0, 1 - np.exp(-t / 0.35), 1 - np.exp(-2.0 / 0.35))

    rows = [
        {"name": "$\\phi_{sb}$", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 2.0, 1), (2.0, 3.0, 0)]},
        {"name": "$\\phi_s$", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 2.2, 1), (2.2, 3.0, 0)]},
        {"name": "$V_c$", "kind": "analog", "fn": vc, "t0": 0, "t1": 3.0,
         "ylim": (0, 1), "color": GREEN, "xlabel": "时间（任意单位）"},
    ]
    timing(ax2, rows, t_max=3.0, phases=[(0, 2.0, "采样"), (2.0, 3.0, "保持")])
    for t0 in (2.0, 2.2):
        ax2.axvline(t0, color=ORANGE, ls="--", lw=1.0)
    lo, hi = ax2.get_ylim()
    ax2.set_ylim(lo, hi + 0.3)
    ax2.text(2.1, hi + 0.05, "$\\phi_{sb}$ 先断，$\\phi_s$ 后断", ha="center", va="bottom",
             fontsize=8.5, color=ORANGE)
    ax2.set_title("(b) 两开关先后关断：注入电荷不落在 $C_s$ 上", fontsize=9.5)
    return save(fig, "4.41", "bottom-plate-timing", output_dir)


def _sar_sync_async_timing(output_dir: Path | None) -> Path:
    """同步 vs 异步 SAR 时序对比；替换原两个 ASCII 逻辑框图。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.0, height=2.35)
    n = 5

    ax = ax1
    for i in range(n):
        ax.add_patch(Rectangle((i, 0.32), 0.6, 0.32, facecolor=PRIMARY, alpha=0.88, lw=0))
        ax.add_patch(Rectangle((i + 0.6, 0.32), 0.4, 0.32, facecolor=GREY, alpha=0.22, lw=0))
        ax.text(i + 0.3, 0.48, "b%d" % (9 - i), ha="center", va="center", color="white", fontsize=8.5)
        ax.text(i + 0.8, 0.48, "等", ha="center", va="center", color="#555555", fontsize=7.5)
    clk_x, clk_y = [], []
    for i in range(n):
        clk_x += [i, i, i + 0.5, i + 0.5]
        clk_y += [0.9, 1.1, 1.1, 0.9]
    ax.plot(clk_x, clk_y, color="#333333", lw=1.3)
    ax.text(-0.08, 1.0, "CLK", ha="right", va="center", fontsize=9.5)
    ax.text(-0.08, 0.48, "当前位", ha="right", va="center", fontsize=9.5)
    ax.annotate("", xy=(5.0, 0.08), xytext=(0.0, 0.08),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(2.5, -0.02, "总时间 = 5 个 $T_{CLK}$（比较器做完只能干等）", ha="center", va="top",
            fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.30, 1.25)
    ax.set_yticks([])
    ax.set_xticks(range(6))
    ax.set_xlabel("时间（以同步 $T_{CLK}$ 为单位）")
    ax.grid(True, axis="x", ls="--")
    for sp in ("left", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_title("(a) 同步 SAR：每位固定 1 个 $T_{CLK}$", fontsize=10)

    ax = ax2
    durs = [0.6, 0.35, 0.7, 0.3, 0.45]
    x = 0.0
    for i, d in enumerate(durs):
        ax.add_patch(Rectangle((x, 0.32), d, 0.32, facecolor=PRIMARY, alpha=0.88, lw=0))
        ax.text(x + d / 2, 0.48, "b%d" % (9 - i), ha="center", va="center", color="white", fontsize=8.5)
        ax.axvline(x, color=ORANGE, ls=":", lw=0.8, ymin=0.05, ymax=0.95)
        x += d
    total = x
    ax.annotate("", xy=(total, 0.08), xytext=(0.0, 0.08),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
    ax.text(total / 2, -0.02, "实际只用 %.1f 拍" % total, ha="center", va="top",
            fontsize=8.5, color=GREEN)
    ax.annotate("", xy=(5.0, 0.08), xytext=(total, 0.08),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax.text((total + 5.0) / 2, -0.02, "省下 %.1f 拍" % (5.0 - total), ha="center", va="top",
            fontsize=8.5, color="#555555")
    ax.text(0.02, 0.78, "Ready 一到就触发下一位：大差值快、小差值慢", fontsize=8.8, color="#333333")
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.30, 1.05)
    ax.set_yticks([])
    ax.set_xticks(range(6))
    ax.set_xlabel("时间（以同步 $T_{CLK}$ 为单位）")
    ax.grid(True, axis="x", ls="--")
    for sp in ("left", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_title("(b) 异步 SAR：比较完立即触发下一位", fontsize=10)
    return save(fig, "4.41", "sar-sync-async-timing", output_dir)


def _sar_nonideal(output_dir: Path | None) -> Path:
    """SAR 非理想：电容失配 INL 随位数指数增长；比较器噪声叠加使 SNR 下降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    ax = ax1
    ns = np.arange(8, 17)
    ax.plot(ns, 1e-3 * 2.0 ** (ns - 1), "o-", color=PRIMARY, lw=1.8, ms=4.5,
            label="$\\sigma(\\Delta C)/C=0.1\\%$")
    ax.plot(ns, 5e-4 * 2.0 ** (ns - 1), "s--", color=SECONDARY, lw=1.5, ms=4,
            label="$\\sigma(\\Delta C)/C=0.05\\%$")
    ax.axhline(0.5, color=GREY, ls=":", lw=1.0)
    ax.text(15.9, 0.56, "±0.5 LSB 指标线", ha="right", fontsize=8, color="#555555")
    point(ax, 10, 0.001 * 2 ** 9, "10 位：0.51 LSB", dx=10, dy=-22, color=PRIMARY, fontsize=8.5)
    ax.set_yscale("log")
    ax.set_xlim(7.7, 16.3)
    ax.set_ylim(0.05, 60)
    ax.set_xticks(range(8, 17, 2))
    ax.set_yticks([0.1, 0.5, 1, 5, 10, 50])
    ax.set_yticklabels(["0.1", "0.5", "1", "5", "10", "50"])
    from matplotlib.ticker import NullFormatter
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("分辨率 $N$ (bit)")
    ax.set_ylabel("$\\sigma_{INL,max}$ (LSB)")
    ax.set_title("(a) 电容失配：位数每加 1，INL 翻倍", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)

    ax = ax2
    x = np.logspace(-2, 0.3, 400)
    n_bits = 10
    sig_q = 1.0 / np.sqrt(12.0)
    snr = 20 * np.log10((2.0 ** n_bits / (2 * np.sqrt(2))) / np.sqrt(sig_q ** 2 + x ** 2))
    ax.semilogx(x, snr, color=PRIMARY, lw=2.0)
    ideal = 6.02 * n_bits + 1.76
    ax.axhline(ideal, color=GREY, ls="--", lw=1.0)
    ax.text(0.011, ideal + 0.5, "理想 10 位：61.96 dB", fontsize=8.3, color="#555555")
    x0 = 1.0 / np.sqrt(12.0)
    y0 = 20 * np.log10((2.0 ** n_bits / (2 * np.sqrt(2))) / np.sqrt(2 * sig_q ** 2))
    ax.annotate("比较器噪声=量化噪声：掉 3 dB", xy=(x0, y0), xytext=(0.011, 54.0),
                fontsize=8.3, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(0.01, 2.0)
    ax.set_ylim(42, 64)
    ax.set_xticks([0.01, 0.03, 0.1, 0.3, 1, 2])
    ax.set_xticklabels(["0.01", "0.03", "0.1", "0.3", "1", "2"])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("$\\sigma_{cmp}/V_{LSB}$（对数刻度）")
    ax.set_ylabel("SNR (dB)")
    ax.set_title("(b) 比较器噪声与量化噪声平方和叠加", fontsize=10)
    ax.grid(True, which="both", ls="--")
    return save(fig, "4.41", "sar-nonideal", output_dir)


def _sar_design_example(output_dir: Path | None) -> Path:
    """10 位 1 MS/s SAR 设计实例：电容预算与噪声预算（VFS=1.2 V，Cu=50 fF）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    ax = ax1
    items = ["单位电容 $C_u$", "kT/C 要求 $C_s$ 下限", "阵列总电容"]
    vals = [0.05, 0.6, 3.4]
    labels = ["50 fF", "0.6 pF（正文取值）", "3.4 pF（$32C_u\\times2+C_{bridge}$）"]
    colors = [GREY, ORANGE, PRIMARY]
    y = np.arange(len(items))
    ax.barh(y, vals, color=colors, alpha=0.85, height=0.55)
    ax.set_xscale("log")
    for yy, v, txt in zip(y, vals, labels):
        ax.text(v * 1.25, yy, txt, va="center", fontsize=8.3, color="#333333")
    ax.set_yticks(y)
    ax.set_yticklabels(items, fontsize=8.8)
    ax.set_xlim(0.03, 20)
    ax.set_xticks([0.05, 0.5, 5])
    ax.set_xticklabels(["0.05", "0.5", "5"])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.invert_yaxis()
    ax.set_xlabel("电容 (pF，对数刻度)")
    ax.set_title("(a) 电容预算：阵列总电容远高于噪声下限", fontsize=9.8)
    ax.grid(True, axis="x", which="both", ls="--")

    ax = ax2
    items = ["最小刻度 $V_{LSB}$", "量化噪声 $V_{LSB}/\\sqrt{12}$", "比较器噪声预算", "kT/C @ 3.4 pF"]
    vals = [1.17, 0.338, 0.30, 0.035]
    labels = ["1.17 mV", "0.34 mV", "0.30 mV", "0.035 mV"]
    colors = [GREY, GREEN, ORANGE, PRIMARY]
    y = np.arange(len(items))
    ax.barh(y, vals, color=colors, alpha=0.85, height=0.55)
    ax.set_xscale("log")
    for yy, v, txt in zip(y, vals, labels):
        ax.text(v * 1.25, yy, txt, va="center", fontsize=8.3, color="#333333")
    ax.set_yticks(y)
    ax.set_yticklabels(items, fontsize=8.6)
    ax.set_xlim(0.015, 3.5)
    ax.set_xticks([0.02, 0.1, 0.5, 2])
    ax.set_xticklabels(["0.02", "0.1", "0.5", "2"])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.invert_yaxis()
    ax.set_xlabel("等效输入电压 (mV，对数刻度)")
    ax.set_title("(b) 噪声预算：比较器与量化噪声同量级", fontsize=9.8)
    ax.grid(True, axis="x", which="both", ls="--")
    return save(fig, "4.41", "sar-design-example", output_dir)


def _pipeline_block(output_dir: Path | None) -> Path:
    """流水线总览与单级框图；替换原两个 ASCII 结构块。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5, width_ratios=[1.35, 1.0])

    def box(ax, cx, cy, w, h, text, face="#EAF2F8", edge=PRIMARY, fs=8.8):
        ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face, edgecolor=edge, lw=1.3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)

    def arr(ax, x0, y0, x1, y1, color="#333333"):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.1))

    ax = ax1
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.text(0.15, 2.65, "$V_{in}$", fontsize=9.5)
    arr(ax, 0.55, 2.6, 0.95, 2.6)
    stages = [(1.55, "级 1"), (3.0, "级 2"), (4.75, "级 M")]
    for cx, name in stages:
        box(ax, cx, 2.6, 1.15, 0.65, name)
    arr(ax, 2.15, 2.6, 2.4, 2.6)
    arr(ax, 3.6, 2.6, 4.15, 2.6)
    ax.text(3.88, 2.6, "…", ha="center", va="center", fontsize=12)
    arr(ax, 5.35, 2.6, 6.1, 2.6)
    box(ax, 7.05, 2.6, 1.7, 0.65, "数字错位相加", face="#FFF4E0", edge=ORANGE, fs=8.5)
    arr(ax, 7.9, 2.6, 8.55, 2.6)
    ax.text(8.65, 2.6, "D[N-1:0]", fontsize=9, va="center")
    for cx, dname in ((1.55, "$D_1$"), (3.0, "$D_2$"), (4.75, "$D_M$")):
        ax.plot([cx, cx], [2.25, 1.25], color="#333333", lw=1.0)
        ax.text(cx + 0.12, 1.72, dname, fontsize=8.3, color=ORANGE)
    ax.plot([1.55, 7.05], [1.25, 1.25], color="#333333", lw=1.0)
    arr(ax, 7.05, 1.25, 7.05, 2.25, color=ORANGE)
    ax.text(4.3, 0.65, "各级子码一起送数字错位相加", ha="center", fontsize=8.5)
    ax.set_title("(a) 流水线总览：多级串联，每拍推进一级", fontsize=9.5)

    ax = ax2
    ax.set_xlim(0, 7.6)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.text(0.1, 5.0, "$V_{in}$", fontsize=9.5)
    arr(ax, 0.5, 5.0, 0.75, 5.0)
    box(ax, 1.4, 5.0, 1.15, 0.65, "SHA")
    arr(ax, 1.98, 5.0, 2.55, 5.0)
    box(ax, 3.25, 5.0, 1.35, 0.65, "Sub-ADC")
    arr(ax, 3.93, 5.0, 4.45, 5.0)
    ax.text(4.55, 5.0, "数字码 $D_i$", fontsize=8.8, va="center")
    box(ax, 3.25, 3.55, 1.35, 0.65, "Sub-DAC", face="#FFF4E0", edge=ORANGE)
    arr(ax, 3.25, 4.65, 3.25, 3.9, color=ORANGE)
    ax.text(3.38, 4.28, "按 $D_i$ 选档", fontsize=7.8, color=ORANGE)
    ax.plot([1.4, 1.4], [4.65, 3.55], color="#333333", lw=1.1)
    ax.plot([2.6, 1.7], [3.55, 3.55], color="#333333", lw=1.1)
    ax.annotate("", xy=(1.62, 3.55), xytext=(1.9, 3.55),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1))
    ax.add_patch(plt_circle((1.4, 3.55), 0.2, facecolor="white", edgecolor="#333333", lw=1.2))
    ax.text(1.4, 3.55, "-", ha="center", va="center", fontsize=12)
    ax.text(0.25, 3.55, "求和", fontsize=8.3, va="center")
    arr(ax, 1.4, 3.33, 1.4, 2.45)
    box(ax, 1.4, 2.05, 1.55, 0.65, "余量放大 ×2")
    arr(ax, 2.2, 2.05, 3.0, 2.05)
    ax.text(3.1, 2.05, "$V_{res}$ 到下一级", fontsize=8.8, va="center")
    ax.text(4.6, 1.0, "MDAC = Sub-DAC + 求差 + 余量放大", ha="center", fontsize=8.3, color="#333333")
    ax.set_title("(b) 单级结构：粗判、求差、放大余量", fontsize=9.5)
    return save(fig, "4.41", "pipeline-block", output_dir)


def plt_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _mdac_residue_curve(output_dir: Path | None) -> Path:
    """1.5 位/级余量传递曲线：三段斜率 2，阈值 ±Vref/4 处折返。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.9)
    ax.axhspan(-1, 1, color=SKY, alpha=0.08, lw=0)
    ax.axhline(1, color=GREY, ls="--", lw=1.0)
    ax.axhline(-1, color=GREY, ls="--", lw=1.0)
    ax.text(-0.98, 1.07, "下一级可接收量程 $\\pm V_{ref}$", fontsize=8.5, color="#555555")
    x1 = np.linspace(-1, -0.25, 100)
    x2 = np.linspace(-0.25, 0.25, 100)
    x3 = np.linspace(0.25, 1, 100)
    ax.plot(x1, 2 * x1 + 1, color=PRIMARY, lw=2.0, label="码 00：$2V_{in}+V_{ref}$")
    ax.plot(x2, 2 * x2, color=GREEN, lw=2.0, label="码 01：$2V_{in}$")
    ax.plot(x3, 2 * x3 - 1, color=ORANGE, lw=2.0, label="码 10：$2V_{in}-V_{ref}$")
    for xv in (-0.25, 0.25):
        ax.axvline(xv, color=GREY, ls=":", lw=1.0)
        ax.plot([xv, xv], [-0.5, 0.5], color="#333333", ls=":", lw=1.0)
    ax.text(-0.25, -1.45, "阈值 $-V_{ref}/4$", ha="center", fontsize=8.5)
    ax.text(0.25, -1.45, "阈值 $+V_{ref}/4$", ha="center", fontsize=8.5)
    ax.annotate("边界处从 $+V_{ref}/2$ 跳到 $-V_{ref}/2$\n两侧都离 $\\pm V_{ref}$ 还有余量",
                xy=(0.25, 0.0), xytext=(0.45, 0.75), fontsize=8.3, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.55, 1.5)
    ax.set_xlabel("$V_{in}/V_{ref}$")
    ax.set_ylabel("$V_{res}/V_{ref}$")
    ax.grid(True, ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.3)
    ax.set_title("1.5 位/级余量曲线：三段斜率都是 2，阈值处折返", fontsize=10)
    return save(fig, "4.41", "mdac-residue-curve", output_dir)


def _mdac_switched_cap(output_dir: Path | None) -> Path:
    """1.5 位/级开关电容 MDAC：采样相与放大相的电荷重分配。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9, width_ratios=[1.45, 1.0])

    def mdac(d):
        op = d.add(elm.Opamp().at((5.6, 2.4)).label("运放", loc="center"))
        ytop = op.in1[1]
        ybot = op.in2[1]
        xv = 4.0
        d += elm.Line().at((xv, ytop)).right().to(op.in1)
        d += elm.Dot().at((xv, ytop))
        d += elm.Line().at(op.in2).left().to((4.7, ybot))
        d += elm.Ground().at((4.7, ybot))
        for y in (ytop + 0.95, ybot - 0.95):
            d += elm.Line().at((xv, ytop)).to((xv, y))
            d += elm.Dot().at((xv, y))
            d += elm.Line().at((xv, y)).left().to((3.4, y))
            d += elm.Capacitor().at((3.4, y)).left().length(1.0)
            d += elm.Label().at((3.9, y + 0.22)).label("$C_s$", fontsize=8.5)
            d += elm.Line().at((2.4, y)).left().to((1.9, y))
            d += elm.Switch().at((1.9, y)).left().to((0.9, y)).label("$\\phi_1$", loc="top")
            d += elm.Label().at((0.42, y)).label("$V_{in}$", fontsize=8.5)
        d += elm.Line().at((xv, ytop)).up().to((xv, 4.55))
        d += elm.Line().at((xv, 4.55)).right().to((4.4, 4.55))
        d += elm.Capacitor().at((4.4, 4.55)).right().length(1.1)
        d += elm.Label().at((4.95, 4.85)).label("$C_f$", fontsize=8.5)
        d += elm.Line().at((5.5, 4.55)).right().to((7.0, 4.55))
        d += elm.Line().at((7.0, 4.55)).down().to((7.0, 2.4))
        d += elm.Line().at(op.out).right().to((7.0, 2.4))
        d += elm.Dot().at((7.0, 2.4))
        d += elm.Line().at((7.0, 2.4)).right().to((7.6, 2.4))
        d += elm.Label().at((8.05, 2.4)).label("$V_{res}$", fontsize=9)
        d += elm.Label().at((1.4, 0.15)).label("采样相：左板接 $V_{in}$", fontsize=8)
        d += elm.Label().at((5.0, 0.15)).label("放大相：左板改接 Sub-DAC 档位", fontsize=8)

    circuit(ax1, mdac, fontsize=8.5)
    x0, x1 = ax1.get_xlim()
    y0, y1 = ax1.get_ylim()
    ax1.set_xlim(x0 - 0.1, x1 + 0.8)
    ax1.set_ylim(y0 - 0.6, y1)
    ax1.set_title("(a) 1.5 位/级 MDAC：两采样电容 + 反馈电容 + 运放", fontsize=9.5)

    ax = ax2
    ax.set_xlim(0, 5.2)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    boxes = [
        (4.35, "采样相 $\\phi_1$", "两电容左板接 $V_{in}$，右板接虚地\n存下电荷 $Q=2C_s V_{in}$", "#EAF2F8", PRIMARY),
        (2.65, "放大相 $\\phi_2$", "左板按 $D$ 接 $-V_{ref}$ / 0 / $+V_{ref}$\n电荷搬到 $C_f$，输出 $V_{res}$", "#FFF4E0", ORANGE),
        (0.95, "结果", "$V_{res}=2(V_{in}-D\\,V_{ref}/2)$\n放大 2 倍，留给下一级", "#E8F5EE", GREEN),
    ]
    for y, title, body, face, edge in boxes:
        ax.add_patch(Rectangle((0.25, y - 0.6), 4.7, 1.2, facecolor=face, edgecolor=edge, lw=1.3))
        ax.text(0.45, y + 0.32, title, fontsize=9.5, color=edge, va="center")
        ax.text(0.45, y - 0.18, body, fontsize=8.4, va="center", color="#333333")
    for y_top, y_bot in ((3.75, 3.25), (2.05, 1.55)):
        ax.annotate("", xy=(2.6, y_bot), xytext=(2.6, y_top),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax.set_title("(b) 两相工作：先采样存电荷，再搬运得余量", fontsize=9.5)
    return save(fig, "4.41", "mdac-switched-cap", output_dir)


def _digital_correction_bits(output_dir: Path | None) -> Path:
    """各级 2 位码错位相加位域图；替换原 ASCII 错位相加块。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.4)
    ax.set_xlim(-1.15, 6.1)
    ax.set_ylim(-0.15, 4.45)
    ax.axis("off")
    for col in (1, 2, 3):
        ax.add_patch(Rectangle((col, 0.1), 0.95, 3.9, facecolor=ORANGE, alpha=0.08, lw=0))
        ax.text(col + 0.475, 4.12, "重叠位", ha="center", fontsize=8, color=ORANGE)
    for r in range(4):
        y = 3.3 - r * 0.78
        ax.text(-0.15, y + 0.3, "级 %d" % (r + 1), ha="right", va="center", fontsize=9)
        for j in range(2):
            col = r + j
            face = "#FDEBD0" if j == 0 else "#EAF2F8"
            ax.add_patch(Rectangle((col, y), 0.95, 0.6, facecolor=face, edgecolor="#333333", lw=1.0))
            ax.text(col + 0.475, y + 0.3, "$D_{%d,%d}$" % (r + 1, 1 - j),
                    ha="center", va="center", fontsize=8.5)
    y_out = 0.1
    for col in range(5):
        ax.add_patch(Rectangle((col, y_out), 0.95, 0.6, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.2))
        ax.text(col + 0.475, y_out + 0.3, "$b_%d$" % (4 - col), ha="center", va="center", fontsize=8.5)
    ax.text(-0.15, y_out + 0.3, "最终输出", ha="right", va="center", fontsize=9)
    ax.annotate("", xy=(2.5, 0.75), xytext=(2.5, 1.1),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax.text(2.72, 0.86, "错位相加：重叠列把下一级的码补进来", fontsize=8.5, va="center", color="#333333")
    ax.text(0.0, 4.32, "每级 2 位码 = 有效位 + 冗余位，相邻级错开 1 位", fontsize=8.8, color="#333333")
    ax.set_title("数字校正：各级码错位相加，冗余位吸收级间失调", fontsize=10)
    return save(fig, "4.41", "digital-correction-bits", output_dir)


def _digital_correction_redundancy(output_dir: Path | None) -> Path:
    """Sub-ADC 失调在 ±Vref/4 内被冗余吸收，超出则余量越界失码。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    def curve(ax, delta, title, ok):
        ax.axhspan(-1, 1, color=SKY, alpha=0.08, lw=0)
        ax.axhline(1, color=GREY, ls="--", lw=1.0)
        ax.axhline(-1, color=GREY, ls="--", lw=1.0)
        t1, t2 = -0.25 + delta, 0.25 + delta
        # 理想曲线
        xn1, xn2, xn3 = np.linspace(-1, -0.25, 60), np.linspace(-0.25, 0.25, 60), np.linspace(0.25, 1, 60)
        ax.plot(xn1, 2 * xn1 + 1, color=GREY, lw=1.1, ls="--", label="理想阈值")
        ax.plot(xn2, 2 * xn2, color=GREY, lw=1.1, ls="--")
        ax.plot(xn3, 2 * xn3 - 1, color=GREY, lw=1.1, ls="--")
        x1, x2, x3 = np.linspace(-1, t1, 60), np.linspace(t1, t2, 60), np.linspace(t2, 1, 60)
        color = PRIMARY if ok else SECONDARY
        ax.plot(x1, 2 * x1 + 1, color=color, lw=2.0)
        ax.plot(x2, 2 * x2, color=color, lw=2.0)
        ax.plot(x3, 2 * x3 - 1, color=color, lw=2.0)
        for tv in (t1, t2):
            ax.axvline(tv, color=color, ls=":", lw=1.0)
            yb = 2 * tv + 1 if tv == t1 else 2 * tv - 1
            yt = 2 * tv if tv == t1 else 2 * tv
            ax.plot([tv, tv], [yb, yt], color=color, ls=":", lw=1.0)
        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(-1.55, 1.55)
        ax.set_xlabel("$V_{in}/V_{ref}$")
        ax.set_ylabel("$V_{res}/V_{ref}$")
        ax.grid(True, ls="--")
        ax.set_title(title, fontsize=9.6)

    ax = ax1
    delta = 0.15
    curve(ax, delta, "(a) 失调 $\\delta=0.15V_{ref}$（在 $\\pm0.25V_{ref}$ 内）", True)
    ax.annotate("判决点偏到 %.2f$V_{ref}$\n余量最高 0.80$V_{ref}$，未越界" % (-0.25 + delta),
                xy=(-0.10, 0.80), xytext=(-0.98, 1.12), fontsize=8, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(0.02, -1.45, "灰色虚线：理想阈值 $\\pm V_{ref}/4$", fontsize=7.8, color="#555555")

    ax = ax2
    delta = 0.40
    curve(ax, delta, "(b) 失调 $\\delta=0.40V_{ref}$（超出 $\\pm0.25V_{ref}$）", False)
    ax.axhspan(1, 1.55, color=SECONDARY, alpha=0.12, lw=0)
    ax.axhspan(-1.55, -1, color=SECONDARY, alpha=0.12, lw=0)
    ax.annotate("余量冲到 1.30$V_{ref}$\n超出下一级量程：饱和失码",
                xy=(0.15, 1.30), xytext=(-0.98, 1.22), fontsize=8, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "4.41", "digital-correction-redundancy", output_dir)


def _pipeline_nonideal(output_dir: Path | None) -> Path:
    """流水线非理想：运放建立误差按指数下降，SHA 热噪声随采样电容平方根下降。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)

    ax = ax1
    x = np.linspace(0, 12, 400)
    ax.semilogy(x, np.exp(-x), color=PRIMARY, lw=2.0)
    for bits, c, dy in ((10, SKY, 1.8), (12, ORANGE, 2.2), (14, GREEN, 2.6)):
        thr = 2.0 ** (-(bits + 1))
        xr = np.log(1.0 / thr)
        ax.axhline(thr, color=c, ls=":", lw=1.0)
        ax.plot([xr], [thr], "o", color=c, ms=5)
        ax.annotate("%d 位：%.1f 个 $\\tau$" % (bits, xr), xy=(xr, thr),
                    xytext=(xr + 0.25, thr * dy), fontsize=8, color=c)
    ax.set_xlim(0, 12)
    ax.set_ylim(1e-6, 2)
    ax.set_yticks([1e-6, 1e-4, 1e-2, 1])
    ax.set_yticklabels(["1e-6", "1e-4", "1e-2", "1"])
    from matplotlib.ticker import NullFormatter
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("$T_s/(2\\tau)$（时间常数个数）")
    ax.set_ylabel("建立误差 $\\epsilon_{settling}$")
    ax.set_title("(a) 建立误差：12 位约需 9 个时间常数", fontsize=10)
    ax.grid(True, which="both", ls="--")

    ax = ax2
    kt = 4.14e-21
    cs_pf = np.linspace(0.2, 5.0, 300)
    sigma_uv = np.sqrt(kt / (cs_pf * 1e-12)) * 1e6
    ax.plot(cs_pf, sigma_uv, color=PRIMARY, lw=2.0)
    vlsb_uv = 244.1
    ax.axhline(vlsb_uv / np.sqrt(12), color=ORANGE, ls="--", lw=1.1)
    ax.axhline(vlsb_uv / 4, color=GREY, ls=":", lw=1.0)
    ax.text(2.55, vlsb_uv / np.sqrt(12) + 2.5, "要求 $V_{LSB}/\\sqrt{12}=70.5\\,\\mu$V",
            fontsize=8, color=ORANGE)
    ax.text(2.55, vlsb_uv / 4 - 7.0, "$V_{LSB}/4=61\\,\\mu$V", fontsize=8, color="#555555")
    s2 = np.sqrt(kt / 2e-12) * 1e6
    ax.plot([2.0], [s2], "o", color=GREEN, ms=6)
    ax.annotate("设计取 $C_s$=2 pF\n$\\sigma_{SHA}$=45.5 $\\mu$V", xy=(2.0, s2), xytext=(2.35, 18),
                fontsize=8, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(0.2, 5.0)
    ax.set_ylim(0, 100)
    ax.set_xlabel("采样电容 $C_s$ (pF)")
    ax.set_ylabel("$\\sigma_{SHA}$ ($\\mu$V)")
    ax.set_title("(b) SHA 热噪声：$C_s$ 越大噪声越小", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "4.41", "pipeline-nonideal", output_dir)


def _sar_example_budget(output_dir: Path | None) -> Path:
    """算一遍：10 位 SAR 的 1 us 时间预算与最高采样率随 T_cmp 的变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)

    ax = ax1
    ax.axvline(1000, color=SECONDARY, ls="--", lw=1.2)
    ax.text(1000, 2.55, "1 $\\mu$s 周期上限", ha="center", fontsize=8.5, color=SECONDARY)
    ax.barh(1.5, 20, left=0, height=0.5, color=GREEN, alpha=0.85)
    ax.barh(1.5, 600, left=20, height=0.5, color=PRIMARY, alpha=0.85)
    ax.barh(1.5, 380, left=620, height=0.5, color=GREY, alpha=0.25)
    ax.text(310, 2.02, "采样 20 ns + 10×60 ns = 620 ns，余 380 ns",
            ha="center", fontsize=8.2, color="#333333")
    ax.barh(0.55, 20, left=0, height=0.5, color=GREEN, alpha=0.85)
    ax.barh(0.55, 1000, left=20, height=0.5, color=SECONDARY, alpha=0.85)
    ax.text(310, 1.07, "20 + 10×100 = 1020 ns > 1000 ns：达不到 1 MS/s",
            ha="center", fontsize=8.2, color=SECONDARY)
    ax.set_yticks([0.55, 1.5])
    ax.set_yticklabels(["$T_{cmp}$=100 ns", "$T_{cmp}$=60 ns"], fontsize=8.8)
    ax.set_xlim(0, 1150)
    ax.set_ylim(0.1, 2.85)
    ax.set_xlabel("时间 (ns)")
    ax.set_title("(a) 10 位 SAR 一拍预算：620 ns < 1 $\\mu$s", fontsize=10)
    ax.grid(True, axis="x", ls="--")

    ax = ax2
    tcmp = np.linspace(10, 120, 300)
    fs = 1000.0 / (20 + 10 * tcmp)
    ax.plot(tcmp, fs, color=PRIMARY, lw=2.0)
    ax.axhline(1.0, color=ORANGE, ls="--", lw=1.2)
    ax.axvline(60, color=GREY, ls=":", lw=1.0)
    ax.plot([60], [1000 / 620], "o", color=GREEN, ms=6)
    ax.annotate("$T_{cmp}$=60 ns\n$f_{s,max}$=1.61 MS/s", xy=(60, 1000 / 620),
                xytext=(66, 1.78), fontsize=8.2, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.plot([98], [1.0], "o", color=ORANGE, ms=6)
    ax.annotate("要跑 1 MS/s，$T_{cmp}$ 须 < 98 ns", xy=(98, 1.0), xytext=(62, 0.68),
                fontsize=8.2, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(12, 1.05, "目标 1 MS/s", fontsize=8, color=ORANGE)
    ax.set_xlim(10, 120)
    ax.set_ylim(0.5, 2.05)
    ax.set_xlabel("单次比较时间 $T_{cmp}$ (ns)")
    ax.set_ylabel("最高采样率 $f_{s,max}$ (MS/s)")
    ax.set_title("(b) 比较器越慢，最高采样率越低", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "4.41", "sar-example-budget", output_dir)


def _pipeline_design_example(output_dir: Path | None) -> Path:
    """12 位 100 MS/s 流水线设计实例：10 级 1.5 位 + 2 位末级 = 12 位有效、17 位原始码。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=2.7)
    ax.set_xlim(-0.3, 11.2)
    ax.set_ylim(-1.15, 1.55)
    ax.axis("off")
    for i in range(10):
        x = 0.0 + i * 1.0
        face = "#EAF2F8" if i % 2 == 0 else "#FDEBD0"
        ax.add_patch(Rectangle((x + 0.04, 0.15), 0.92, 0.75, facecolor=face, edgecolor=PRIMARY, lw=1.1))
        ax.text(x + 0.5, 0.62, "级 %d" % (i + 1), ha="center", va="center", fontsize=8)
        ax.text(x + 0.5, 0.38, "1.5 位", ha="center", va="center", fontsize=8, color=PRIMARY)
    ax.add_patch(Rectangle((10.04, 0.15), 0.92, 0.75, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.3))
    ax.text(10.5, 0.62, "末级", ha="center", va="center", fontsize=8)
    ax.text(10.5, 0.38, "2 位", ha="center", va="center", fontsize=8, color=GREEN)
    ax.annotate("", xy=(10.04, -0.35), xytext=(0.04, -0.35),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.text(5.0, -0.52, "10 级 × 1.5 位 + 2 位末级：原始码 17 位",
            ha="center", va="top", fontsize=8.8, color=ORANGE)
    ax.annotate("", xy=(10.0, -0.85), xytext=(0.0, -0.85),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
    ax.text(5.0, -1.02, "错位相加后：净有效 10 位 + 末级 2 位 = 12 位，其余 5 位为冗余",
            ha="center", va="top", fontsize=8.8, color=GREEN)
    ax.set_title("12 位流水线级数分配：每级 1.5 位含半位冗余，逐级缩小电容降低功耗", fontsize=10)
    return save(fig, "4.41", "pipeline-design-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "4.41", "sar-successive-approximation", output_dir),
        _pipeline_timing(output_dir),
        _sar_architecture(output_dir),
        _cdac_binary(output_dir),
        _cdac_split_c2c(output_dir),
        _bottom_plate_timing(output_dir),
        _sar_sync_async_timing(output_dir),
        _sar_nonideal(output_dir),
        _sar_design_example(output_dir),
        _pipeline_block(output_dir),
        _mdac_residue_curve(output_dir),
        _mdac_switched_cap(output_dir),
        _digital_correction_bits(output_dir),
        _digital_correction_redundancy(output_dir),
        _pipeline_nonideal(output_dir),
        _sar_example_budget(output_dir),
        _pipeline_design_example(output_dir),
    ]
