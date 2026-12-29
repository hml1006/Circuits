"""2.5 多级放大：级联框图与增益/带宽分配。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.5"]


def _cascade_block(output_dir: Path | None) -> Path:
    dot = r"""
digraph cascade {
  rankdir=LR;
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded", color="#0072B2", fontcolor="#000000", fontsize=11];
  edge [color="#555555", arrowsize=0.8];

  输入 [label="输入\nvi", shape=plaintext, fontcolor="#0072B2"];
  级1 [label="第一级\n共射\nAv1=-58.2\n(-35.3 dB)"];
  级2 [label="第二级\n共射\nAv2=-76.6\n(-37.7 dB)"];
  输入 -> 级1 [label=" Ri=1.97 kΩ"];
  级1 -> 级2 [label=" Ri2=1.97 kΩ\n作为前级负载"];
  级2 -> 输出 [label=" Ro=4.7 kΩ"];
  输出 [label="输出\nAv=4458\n(73 dB)", shape=plaintext, fontcolor="#D55E00"];
}
"""
    return save_dot(dot, "2.5", "cascade-block", output_dir)


def _gain_bandwidth(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_bar, ax_bw) = plt.subplots(
        1, 2, figsize=(11.0, 3.8), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    labels = ["第一级", "第二级", "总增益"]
    values = [35.3, 37.7, 73.0]
    colors = [PRIMARY, SECONDARY, ACCENT]
    bars = ax_bar.bar(labels, values, color=colors, width=0.55)
    for bar, value in zip(bars, values):
        ax_bar.text(bar.get_x() + bar.get_width() / 2, value + 1.5,
                    f"{value:.1f} dB", ha="center", va="bottom", fontsize=9)
    ax_bar.set_ylim(0, 84)
    ax_bar.set_ylabel("电压增益 (dB)")
    ax_bar.set_title("(a) 分贝相加：35.3+37.7≈73 dB")
    ax_bar.grid(True, axis="y", linestyle="--")

    f_ratio = np.logspace(-1, 2, 500)
    single = 1.0 / np.sqrt(1.0 + f_ratio ** 2)
    for n, color, style in ((2, SECONDARY, "-"), (3, ACCENT, "--")):
        fh_total = np.sqrt(2.0 ** (1.0 / n) - 1.0)
        total = (1.0 / np.sqrt(1.0 + (f_ratio / fh_total) ** 2)) ** n
        ax_bw.plot(f_ratio, 20 * np.log10(total), color=color,
                   linestyle=style, label=f"{n} 级级联")
    ax_bw.plot(f_ratio, 20 * np.log10(single), color=PRIMARY, label="单级")
    ax_bw.axhline(-3, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_bw.annotate("单级 -3 dB", xy=(1.0, -3), xytext=(1.15, -1.0),
                   fontsize=8.5, color=PRIMARY)
    ax_bw.annotate("两级 -3 dB\n0.64$f_H$", xy=(0.64, -3), xytext=(0.08, -11),
                   fontsize=8.5, color=SECONDARY,
                   arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.8))
    ax_bw.set_xscale("log")
    ax_bw.set_xlim(0.1, 100)
    ax_bw.set_ylim(-32, 3)
    ax_bw.set_xlabel("频率 $f/f_H$")
    ax_bw.set_ylabel("归一化增益 (dB)")
    ax_bw.set_title("(b) 级数越多，总带宽越窄")
    ax_bw.grid(True, which="both", linestyle="--")
    ax_bw.legend(loc="lower left", frameon=False, fontsize=8)

    fig.tight_layout()
    return save_svg(fig, "2.5", "gain-bandwidth", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.5）：耦合对比、变压器耦合、零漂、递推、算例标注
# ---------------------------------------------------------------------------

import schemdraw.elements as elm  # noqa: E402

from primitives import GREY, ORANGE, arrow, circuit, heatmap, panel_grid, save  # noqa: E402


def _coupling_compare(output_dir: Path | None) -> Path:
    """三种耦合方式的幅频形状与特性对照。

    幅频曲线按一阶近似取示意拐点（横轴为相对频率）：阻容耦合 f_L=1、f_H=100；
    直接耦合无下限、f_H=100；变压器耦合 f_L=5、f_H=50（铁芯与漏感使两端都收窄）。
    """
    fig, (ax_f, ax_t) = panel_grid(2, width=4.9, height=3.6, width_ratios=[1.2, 1.0])

    f = np.logspace(-2, 3, 800)
    rc = (1j * f) / (1 + 1j * f) * 1 / (1 + 1j * f / 100.0)
    dc = 1 / (1 + 1j * f / 100.0)
    tr = (1j * f / 5.0) / (1 + 1j * f / 5.0) * 1 / (1 + 1j * f / 50.0)
    ax_f.semilogx(f, 20 * np.log10(np.abs(rc)), color=PRIMARY, lw=1.8, label="阻容耦合")
    ax_f.semilogx(f, 20 * np.log10(np.abs(dc)), color=SECONDARY, lw=1.8, label="直接耦合")
    ax_f.semilogx(f, 20 * np.log10(np.abs(tr)), color=ACCENT, lw=1.8, ls="--", label="变压器耦合")
    ax_f.axhline(-3, color=GREY, ls=":", lw=0.9)
    ax_f.text(0.0115, -4.3, "$-3$ dB", fontsize=8, color="#555555")
    ax_f.annotate("低频跌落\n（电容隔直流）", xy=(0.2, -14.0), xytext=(0.014, -21.0),
                  fontsize=8.5, color=PRIMARY,
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax_f.annotate("从直流起平坦\n（能放大缓变信号）", xy=(0.03, 0.2), xytext=(0.013, 8.2),
                  fontsize=8.5, color=SECONDARY,
                  arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax_f.annotate("两端都跌落\n（铁芯与漏感）", xy=(400, -18.0), xytext=(45, -29.0),
                  fontsize=8.5, color=ACCENT,
                  arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax_f.set_xlim(0.01, 1000)
    ax_f.set_ylim(-36, 14)
    ax_f.set_xticks([0.01, 0.1, 1, 10, 100, 1000], ["0.01", "0.1", "1", "10", "100", "1000"])
    ax_f.set_xlabel("频率（相对值，对数刻度）")
    ax_f.set_ylabel("归一化增益 (dB)")
    ax_f.set_title("(a) 幅频形状：谁丢低频、谁丢两端", fontsize=10)
    ax_f.grid(True, which="both", ls="--")
    ax_f.legend(loc="upper right", frameon=False, fontsize=8)

    rows = ["阻容耦合", "直接耦合", "变压器耦合"]
    cols = ["静态工作点", "放大直流", "低频特性", "便于集成"]
    good, bad = "#DFF0E4", "#FBE7D3"
    texts = [
        ["各级独立", "不能", "差", "不能"],
        ["互相影响", "能", "好", "能"],
        ["各级独立", "不能", "差", "不能"],
    ]
    flags = [[1, 0, 0, 0], [0, 1, 1, 1], [1, 0, 0, 0]]
    grid = [[0.0] * 4 for _ in rows]
    flat = [good if flags[r][c] else bad for r in range(3) for c in range(4)]
    heatmap(ax_t, grid, rows=rows, cols=cols, texts=texts, fontsize=8.5, cell_colors=flat)
    ax_t.tick_params(labelsize=8.5)
    ax_t.set_title("(b) 特性对照：绿=有利，橙=不利", fontsize=10)
    ax_t.text(0.5, -0.30, "只有直接耦合能放大直流，\n所以零漂问题只出在直接耦合。",
              transform=ax_t.transAxes, ha="center", va="top", fontsize=8.5, color="#333333")
    return save(fig, "2.5", "coupling-compare", output_dir)


def _transformer_coupling(output_dir: Path | None) -> Path:
    """变压器耦合两级电路（a）与折算到原边的负载（b）。

    （b）取 R_L = 8 Ω，原边等效负载 (N1/N2)^2 R_L 随匝比平方增长，n=3 时为 72 Ω。
    """
    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=3.8, width_ratios=[1.55, 1.0])

    def two_stage(d):
        d += elm.Line().at((1.05, 4.0)).to((5.65, 4.0))
        d += elm.Label().at((5.8, 4.0)).label("$+V_{CC}$", loc="right", fontsize=10)
        # 第一级
        d += elm.SourceSin().at((0.0, 0.0)).up().to((0.0, 1.6)).label("$v_i$", loc="bottom")
        d += elm.Line().at((0.0, 1.6)).to((0.3, 1.6))
        d += elm.Capacitor().at((0.3, 1.6)).to((0.85, 1.6)).label("$C_1$", loc="top")
        d += elm.Dot().at((1.05, 1.6))
        d += elm.Resistor().at((1.05, 4.0)).down().to((1.05, 1.6)).label("$R_{B1}$")
        d += elm.Line().at((1.05, 1.6)).to((1.2, 1.6))
        q1 = d.add(elm.BjtNpn(circle=True).at((1.2, 1.6)))
        d += elm.Label().at((1.3, 2.5)).label("$Q_1$", fontsize=9)
        e1 = q1.absanchors["emitter"]
        d += elm.Line().at(e1).to((e1[0], 0.0))
        d += elm.Ground().at((e1[0], 0.0))
        c1 = q1.absanchors["collector"]
        # 级间变压器：原边接第一级集电极与 V_CC，副边接第二级基极（一端接地作直流回路）
        t1 = d.add(elm.Transformer(t1=4, t2=2).theta(0).at((2.9, c1[1])))
        d += elm.Line().at(c1).to(t1.absanchors["p2"])
        d += elm.Line().at(t1.absanchors["p1"]).to((2.9, 4.0))
        d += elm.Dot().at((2.9, 4.0))
        d += elm.Label().at((2.6, 3.05)).label("$T_1$", loc="left", fontsize=9)
        s1, s2 = t1.absanchors["s1"], t1.absanchors["s2"]
        d += elm.Line().at(s2).down().to((s2[0], 0.0))
        d += elm.Ground().at((s2[0], 0.0))
        d += elm.Line().at(s1).to((4.35, s1[1]))
        d += elm.Line().at((4.35, s1[1])).down().to((4.35, 1.6))
        d += elm.Line().at((4.35, 1.6)).to((4.75, 1.6))
        # 第二级
        d += elm.Dot().at((4.75, 1.6))
        d += elm.Resistor().at((4.75, 4.0)).down().to((4.75, 1.6)).label("$R_{B2}$")
        d += elm.Line().at((4.75, 1.6)).to((4.9, 1.6))
        q2 = d.add(elm.BjtNpn(circle=True).at((4.9, 1.6)))
        d += elm.Label().at((5.0, 2.5)).label("$Q_2$", fontsize=9)
        e2 = q2.absanchors["emitter"]
        d += elm.Line().at(e2).to((e2[0], 0.0))
        d += elm.Ground().at((e2[0], 0.0))
        c2 = q2.absanchors["collector"]
        d += elm.Resistor().at((c2[0], 4.0)).down().to(c2).label("$R_C$")
        d += elm.Dot().at(c2)
        d += elm.Line().at(c2).to((6.55, c2[1]))
        d += elm.Label().at((6.65, c2[1])).label("$v_o$", loc="left", fontsize=10)

    circuit(ax1, two_stage, fontsize=9)
    ax1.set_xlim(-0.5, 7.2)
    ax1.set_ylim(-1.6, 5.3)
    ax1.text(3.3, -0.95, "变压器只传交流：直流被隔开 $\\to$ 两级 Q 点各自独立",
             ha="center", fontsize=9, color="#333333")
    ax1.set_title("(a) 两级变压器耦合：隔直 + 变阻抗", fontsize=10)

    n = np.linspace(0.5, 4.0, 300)
    ax2.plot(n, n ** 2 * 8.0, color=PRIMARY, lw=1.9, label="$R'_{L}=(N_1/N_2)^2R_L$")
    ax2.plot([1.0], [8.0], "o", color=GREY, ms=6)
    ax2.plot([3.0], [72.0], "o", color=ORANGE, ms=7, zorder=4)
    ax2.annotate("$n=1$：直接接 8 $\\Omega$", xy=(1.0, 8.0), xytext=(1.25, 22.0), fontsize=8.5, color="#555555",
                 arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax2.annotate("$n=3$：原边看到 72 $\\Omega$", xy=(3.0, 72.0), xytext=(1.45, 86.0), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0.5, 4.0)
    ax2.set_ylim(0, 135)
    ax2.set_xlabel("匝比 $n=N_1/N_2$")
    ax2.set_ylabel("原边等效负载 ($\\Omega$)")
    ax2.set_title("(b) 阻抗变换：按匝比平方放大", fontsize=10)
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    return save(fig, "2.5", "transformer-coupling", output_dir)


def _zero_drift(output_dir: Path | None) -> Path:
    """零漂波形与折算：输入短路时直接耦合输出缓慢漂移，阻容耦合保持 0。

    示意曲线终点取 ΔV_O = 0.5 V；配本章算例总增益 A_V = 4458，
    折算到输入端 V_id = 0.5 / 4458 ≈ 112 μV。
    """
    fig, (ax_w, ax_c) = panel_grid(2, width=4.9, height=3.5, width_ratios=[1.3, 1.0])
    t = np.linspace(0, 10, 600)
    raw = 0.45 * (1 - np.exp(-t / 5.0)) + 0.04 * np.sin(0.9 * t) + 0.015 * np.sin(2.3 * t + 0.7)
    drift = raw / raw.max() * 0.5
    ax_w.plot(t, drift, color=SECONDARY, lw=1.9, label="直接耦合：缓慢漂移")
    ax_w.plot(t, np.zeros_like(t), color=PRIMARY, lw=1.9, label="阻容耦合：保持 0")
    ax_w.axhline(0, color=GREY, lw=0.8)
    ax_w.annotate("", xy=(9.7, 0.5), xytext=(9.7, 0.0),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax_w.text(9.5, 0.26, "$\\Delta V_O$\n0.5 V", ha="right", va="center", fontsize=9, color=SECONDARY)
    ax_w.text(5.0, 0.575, "输入短路 $v_i=0$", ha="center", fontsize=9, color="#333333")
    ax_w.set_xlim(0, 10)
    ax_w.set_ylim(-0.1, 0.66)
    ax_w.set_xlabel("时间 (s)")
    ax_w.set_ylabel("输出偏移 (V)")
    ax_w.set_title("(a) 输入短路，输出还在慢慢跑", fontsize=10)
    ax_w.grid(True, ls="--")
    ax_w.legend(loc="upper left", frameon=False, fontsize=8)

    v_id = 0.5 / 4458.0
    ax_c.hlines(1, 1e-6, 0.5, color=SECONDARY, lw=11)
    ax_c.hlines(0, 1e-6, v_id, color=PRIMARY, lw=11)
    ax_c.text(0.55, 1.0, "0.5 V", va="center", fontsize=9, color=SECONDARY)
    ax_c.text(v_id * 1.4, 0.0, "112 $\\mu$V", va="center", fontsize=9, color=PRIMARY)
    ax_c.text(2.5e-3, 0.52, "除以总增益 $A_V=4458$", ha="center", fontsize=9, color="#333333")
    ax_c.set_xscale("log")
    ax_c.set_xlim(1e-6, 5)
    ax_c.set_ylim(-0.6, 1.6)
    ax_c.set_xticks([1e-6, 1e-4, 1e-2, 1], ["1 $\\mu$V", "100 $\\mu$V", "10 mV", "1 V"])
    ax_c.set_yticks([1, 0], ["输出端\n$\\Delta V_O$", "折算到输入\n$V_{id}$"])
    ax_c.tick_params(labelsize=9)
    ax_c.set_xlabel("电压（对数刻度，V）")
    ax_c.set_title("(b) 折算回输入：0.5 V $\\to$ 112 $\\mu$V", fontsize=10)
    ax_c.grid(True, which="both", axis="x", ls="--")
    return save(fig, "2.5", "zero-drift", output_dir)


def _ri_ro_recursion(output_dir: Path | None) -> Path:
    """三级级联：总输入电阻只看第一级、总输出电阻只看末级，递推从末级往前。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.6, height=4.3)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    w, h, y0 = 2.6, 1.3, 3.3
    boxes = [
        (1.7, "第一级", "$A_{v1}$，$R_{i1}$"),
        (5.0, "第二级", "$A_{v2}$，$R_{i2}$"),
        (8.3, "第三级（末级）", "$A_{v3}$，$R_{i3}$"),
    ]
    for x, name, sub in boxes:
        ax.add_patch(Rectangle((x, y0), w, h, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
        ax.text(x + w / 2, y0 + h * 0.68, name, ha="center", va="center", fontsize=10, fontweight="bold")
        ax.text(x + w / 2, y0 + h * 0.28, sub, ha="center", va="center", fontsize=9.5)

    yc = y0 + h / 2
    ax.annotate("", xy=(1.7, yc), xytext=(0.35, yc), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.text(0.95, yc + 0.22, "输入 $v_i$", ha="center", fontsize=9)
    for x0, x1 in ((4.3, 5.0), (7.6, 8.3)):
        ax.annotate("", xy=(x1, yc), xytext=(x0, yc), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.annotate("", xy=(11.7, yc), xytext=(10.9, yc), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.3))
    ax.text(11.85, yc, "输出 $v_o$", va="center", fontsize=9)

    for x0, x1, label in (
        (1.7, 4.3, "总输入电阻 $R_i=R_{i1}$（只看第一级）"),
        (8.3, 10.9, "总输出电阻 $R_o=R_{o3}$（只看末级）"),
    ):
        ax.plot([x0, x0, x1, x1], [4.72, 4.92, 4.92, 4.72], color=ORANGE, lw=1.2)
        ax.text((x0 + x1) / 2, 5.08, label, ha="center", fontsize=9, color=ORANGE)

    for x, label in ((3.0, "负载 $R'_{L1}=R_{C1}\\parallel R_{i2}$"),
                     (6.3, "负载 $R'_{L2}=R_{C2}\\parallel R_{i3}$"),
                     (9.6, "负载 $R_L$")):
        ax.text(x, y0 - 0.28, label, ha="center", fontsize=8.5, color="#555555")

    arrow(ax, (9.3, 2.15), (6.6, 2.15), text="$R_{i3}$ 当作第二级负载 $\\to$ 求 $R_{i2}$",
          color=ORANGE, lw=1.6, text_offset=(0, 0.3))
    arrow(ax, (6.0, 1.2), (3.3, 1.2), text="$R_{i2}$ 当作第一级负载 $\\to$ 求 $R_{i1}$",
          color=ORANGE, lw=1.6, text_offset=(0, 0.3))

    ax.text(6.1, 0.3,
            "递推顺序：① 先求末级 $R_{i3}$  $\\to$  ② 往前一级，把后级输入电阻当负载  $\\to$  ③ 直到 $R_{i1}=R_i$；"
            "$R_o$ 直接取末级 $R_{C3}$",
            ha="center", fontsize=9, color="#333333")
    ax.set_title("多级放大：输入电阻看第一级、输出电阻看末级，算增益要从末级往回推", fontsize=10)
    return save(fig, "2.5", "ri-ro-recursion", output_dir)


def _two_stage_circuit(output_dir: Path | None) -> Path:
    """算例电路：两级阻容耦合共射，参数取自正文（V_CC=12 V，R_B1=47 kΩ，R_B2=15 kΩ，
    R_C=4.7 kΩ，R_E=2 kΩ，β=100，R_L=3 kΩ）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)

    def two_stage(d):
        d += elm.Line().at((1.05, 4.2)).to((5.4, 4.2))
        d += elm.Label().at((5.55, 4.2)).label("$+V_{CC}=12$ V", loc="right", fontsize=9)
        # 第一级
        d += elm.SourceSin().at((-0.85, 0.0)).up().to((-0.85, 1.9)).label("$v_i$", loc="bottom", fontsize=9)
        d += elm.Line().at((-0.85, 1.9)).to((-0.35, 1.9))
        d += elm.Capacitor().at((-0.35, 1.9)).to((0.45, 1.9)).label("$C_1$", loc="top", fontsize=9)
        d += elm.Line().at((0.45, 1.9)).to((1.05, 1.9))
        d += elm.Dot().at((1.05, 1.9))
        d += elm.Resistor().at((1.05, 4.2)).down().to((1.05, 1.9)).label("$R_{B1}$=47k", fontsize=9)
        d += elm.Resistor().at((1.05, 1.9)).down().to((1.05, 0.0)).label("$R_{B2}$=15k", fontsize=9)
        d += elm.Ground().at((1.05, 0.0))
        d += elm.Line().at((1.05, 1.9)).to((1.45, 1.9))
        q1 = d.add(elm.BjtNpn(circle=True).at((1.45, 1.9)))
        d += elm.Label().at((1.35, 2.55)).label("$Q_1$", fontsize=9)
        e1, c1 = q1.absanchors["emitter"], q1.absanchors["collector"]
        d += elm.Resistor().at(e1).down().to((e1[0], 0.0)).label("$R_E$=2k", fontsize=9)
        d += elm.Ground().at((e1[0], 0.0))
        d += elm.Resistor().at((c1[0], 4.2)).down().to(c1).label("$R_C$=4.7k", fontsize=9)
        d += elm.Dot().at(c1)
        # 级间耦合
        d += elm.Line().at(c1).to((2.65, c1[1]))
        d += elm.Capacitor().at((2.65, c1[1])).to((3.35, c1[1])).label("$C_2$", loc="top", fontsize=9)
        d += elm.Line().at((3.35, c1[1])).to((3.75, c1[1]))
        d += elm.Line().at((3.75, c1[1])).down().to((3.75, 1.9))
        d += elm.Line().at((3.75, 1.9)).to((4.25, 1.9))
        # 第二级
        d += elm.Dot().at((4.25, 1.9))
        d += elm.Resistor().at((4.25, 4.2)).down().to((4.25, 1.9)).label("$R_{B1}$=47k", fontsize=9)
        d += elm.Resistor().at((4.25, 1.9)).down().to((4.25, 0.0)).label("$R_{B2}$=15k", fontsize=9)
        d += elm.Ground().at((4.25, 0.0))
        d += elm.Line().at((4.25, 1.9)).to((4.65, 1.9))
        q2 = d.add(elm.BjtNpn(circle=True).at((4.65, 1.9)))
        d += elm.Label().at((4.55, 2.55)).label("$Q_2$", fontsize=9)
        e2, c2 = q2.absanchors["emitter"], q2.absanchors["collector"]
        d += elm.Resistor().at(e2).down().to((e2[0], 0.0)).label("$R_E$=2k", fontsize=9)
        d += elm.Ground().at((e2[0], 0.0))
        d += elm.Resistor().at((c2[0], 4.2)).down().to(c2).label("$R_C$=4.7k", fontsize=9)
        d += elm.Dot().at(c2)
        # 输出
        d += elm.Line().at(c2).to((5.85, c2[1]))
        d += elm.Capacitor().at((5.85, c2[1])).to((6.55, c2[1])).label("$C_3$", loc="top", fontsize=9)
        d += elm.Line().at((6.55, c2[1])).to((6.9, c2[1]))
        d += elm.Resistor().at((6.9, c2[1])).down().to((6.9, 0.0)).label("$R_L$=3k", fontsize=9)
        d += elm.Ground().at((6.9, 0.0))
        d += elm.Label().at((7.15, c2[1])).label("$v_o$", loc="left", fontsize=10)

    circuit(ax, two_stage, fontsize=9)
    ax.set_xlim(-1.4, 7.9)
    ax.set_ylim(-2.2, 5.5)
    ax.text(1.7, 4.75, "第一级", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(4.9, 4.75, "第二级（参数相同）", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(3.6, -1.1,
            "两级相同：$V_{CC}=12$ V，$R_{B1}=47$ kΩ，$R_{B2}=15$ kΩ，$R_C=4.7$ kΩ，$R_E=2$ kΩ，"
            "$\\beta=100$，$R_L=3$ kΩ",
            ha="center", fontsize=9, color="#333333")
    ax.text(3.6, -1.75, "$C_1$、$C_2$、$C_3$ 隔直流通交流 $\\to$ 两级静态工作点互不影响",
            ha="center", fontsize=9, color="#555555")
    ax.set_title("算例电路：两级阻容耦合共射放大电路（求总增益、输入电阻、输出电阻）", fontsize=10)
    return save(fig, "2.5", "two-stage-circuit", output_dir)


def _two_stage_numbers(output_dir: Path | None) -> Path:
    """算例数值标注：递推链上的每个数，以及把后级当开路时的错误对比。

    数值取自正文：R_i2=1.97 kΩ，R'_L1=1.39 kΩ，A_v1=-58.2，R'_L2=1.83 kΩ，
    A_v2=-76.6，总 A_v=4458（73 dB）；错误做法 A_v1=-196.7 → 总 15067（83.6 dB）。
    """
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=3.9, width_ratios=[1.5, 1.0])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.6)
    ax1.axis("off")

    def box(x, y, w, h, text, color="#EAF2F8", edge=PRIMARY, fs=9.5):
        ax1.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, lw=1.3))
        ax1.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(1.5, 3.9, 2.7, 1.3, "第一级共射\n$r_{be1}=2.39$ kΩ")
    box(5.8, 3.9, 2.7, 1.3, "第二级共射\n$r_{be2}=2.39$ kΩ")
    box(8.9, 4.05, 1.0, 1.0, "$R_L$\n3 kΩ", color="#F4F4F4", edge=GREY, fs=8.5)

    ax1.annotate("", xy=(1.5, 4.55), xytext=(0.25, 4.55), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax1.text(0.85, 4.8, "$v_i$", ha="center", fontsize=9.5)
    ax1.annotate("", xy=(5.8, 4.55), xytext=(4.2, 4.55), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax1.text(5.0, 5.4, "$R_{i2}=1.97$ kΩ\n当第一级负载", ha="center", va="bottom", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(8.9, 4.55), xytext=(8.5, 4.55), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))

    ax1.text(2.85, 3.5, "$R'_{L1}=1.39$ kΩ", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(2.85, 3.05, "$A_{v1}=-58.2$", ha="center", fontsize=10, color=PRIMARY, fontweight="bold")
    ax1.text(7.15, 3.5, "$R'_{L2}=1.83$ kΩ", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(7.15, 3.05, "$A_{v2}=-76.6$", ha="center", fontsize=10, color=PRIMARY, fontweight="bold")

    arrow(ax1, (8.0, 2.25), (4.2, 2.25), text="① 先算末级 $R_{i2}=1.97$ kΩ  $\\to$  ② 回推 $R'_{L1}=4.7$k$\\parallel$1.97k$=1.39$ kΩ",
          color=ORANGE, lw=1.6, text_offset=(0, 0.32), fontsize=8.5)
    ax1.text(5.0, 0.95, "③ 再算 $A_v=A_{v1}\\cdot A_{v2}=(-58.2)\\times(-76.6)=4458\\approx73$ dB（同相）",
             ha="center", fontsize=9, color="#333333")
    ax1.text(5.0, 0.4, "$R_i=R_{i1}=1.97$ kΩ；$R_o=R_C=4.7$ kΩ",
             ha="center", fontsize=9, color="#333333")
    ax1.set_title("(a) 数值落在每一步上：从末级往前推", fontsize=10)

    labels = ["正确：\n把 $R_{i2}$ 当负载", "错误：\n把后级当开路"]
    vals = [73.0, 83.6]
    bars = ax2.bar(labels, vals, color=[PRIMARY, SECONDARY], width=0.5)
    for bar, v in zip(bars, vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 1.2, f"{v:.1f} dB", ha="center", fontsize=9)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("总增益 (dB)")
    ax2.grid(True, axis="y", ls="--")
    ax2.text(0.5, 0.93, "$A_{v1}$：$-58.2$ $\\to$ $-196.7$（高估 3.4 倍）",
             transform=ax2.transAxes, ha="center", fontsize=8.5, color=SECONDARY,
             bbox=dict(boxstyle="round,pad=0.3", fc="#FBE7D3", ec=SECONDARY, lw=0.6))
    ax2.set_title("(b) 少算后级负载的代价", fontsize=10)
    return save(fig, "2.5", "two-stage-numbers", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _cascade_block(output_dir),
        _gain_bandwidth(output_dir),
        _coupling_compare(output_dir),
        _transformer_coupling(output_dir),
        _zero_drift(output_dir),
        _ri_ro_recursion(output_dir),
        _two_stage_circuit(output_dir),
        _two_stage_numbers(output_dir),
    ]
