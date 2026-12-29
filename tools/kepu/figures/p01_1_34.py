"""1.34 实验测量与 SPICE 入门：面包板接线与“手算—仿真—实测”闭环。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["1.34"]

DOT = r"""
digraph measure_loop {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.65];

  手算 [label="手算预测\nτ = RC、vC(t)", fillcolor="#E8F5E9", color="#009E73"];
  网表 [label="写 SPICE 网表\n节点 0、单位、.tran"];
  仿真 [label="ngspice 批处理\n.op / .tran / .meas"];
  面包板 [label="面包板接线\n断电查短路后再上电"];
  测量 [label="万用表 / 示波器\n原始读数与波形", fillcolor="#FDF2E3", color="#E69F00"];
  比对 [label="比对与解释\n误差、负载、公差", fillcolor="#FDE8D7", color="#D55E00"];

  安全 [label="上电前口诀\n电压·限流·极性·地·负载·量程", fillcolor="#F2F2F2", color="#999999"];
  记录 [label="记录条件\n网表版本、挡位、探头倍率", fillcolor="#F2F2F2", color="#999999"];

  手算 -> 网表;
  网表 -> 仿真;
  仿真 -> 面包板 [label="先仿真后上电"];
  安全 -> 面包板 [style=dashed, color="#999999"];
  面包板 -> 测量;
  测量 -> 比对;
  记录 -> 比对 [style=dashed, color="#999999"];
  比对 -> 手算 [label="修正模型或重测", style=dashed, color="#D55E00", constraint=false];
}
"""


def _breadboard_and_probe(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.3))

    # 左：面包板孔位规则。
    board = FancyBboxPatch(
        (0.0, 0.0), 6.4, 3.2, boxstyle="round,pad=0.05",
        facecolor="#f7f7f0", edgecolor=OKABE_ITO["grey"], lw=1.2,
    )
    ax1.add_patch(board)
    ax1.plot([0.35, 6.05], [2.9, 2.9], color=SECONDARY, lw=2.0)
    ax1.plot([0.35, 6.05], [0.3, 0.3], color=PRIMARY, lw=2.0)
    ax1.text(0.42, 2.98, "+", color=SECONDARY, fontsize=10)
    ax1.text(0.42, 0.12, "−", color=PRIMARY, fontsize=10)
    ax1.text(5.95, 2.98, "电源轨（可能分段）", color=SECONDARY, fontsize=9, ha="right")
    ax1.text(5.95, 0.12, "电源轨（可能分段）", color=PRIMARY, fontsize=9, ha="right")

    channel = Rectangle((3.05, 0.55), 0.3, 2.1, facecolor="#dcdcd4", edgecolor="none")
    ax1.add_patch(channel)
    ax1.text(3.2, 1.6, "中央凹槽", rotation=90, ha="center", va="center", fontsize=9)

    rows = [1.0, 1.35, 1.7, 2.05, 2.4]
    left_x = [0.55, 0.9, 1.25, 1.6, 1.95]
    right_x = [4.45, 4.8, 5.15, 5.5, 5.85]
    for y in rows:
        for x in left_x + right_x:
            ax1.plot(x, y, "o", color=OKABE_ITO["black"], ms=3.2)
    ax1.add_patch(
        FancyBboxPatch((0.42, 1.57), 1.7, 0.26, boxstyle="round,pad=0.04",
                       facecolor="none", edgecolor=ACCENT, lw=1.6)
    )
    ax1.annotate("同一行五孔\n内部相连", xy=(1.25, 1.7), xytext=(0.55, 0.58),
                 fontsize=9, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax1.annotate("两侧不连通", xy=(3.2, 1.1), xytext=(3.35, 0.62),
                 fontsize=9, color=OKABE_ITO["black"],
                 arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9))
    ax1.set_xlim(-0.2, 6.6)
    ax1.set_ylim(-0.1, 3.3)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("面包板：先断电用蜂鸣挡确认孔位")

    # 右：RC 电路与示波器探头接法。
    from matplotlib.patches import Circle

    ax2.plot([0.3, 0.3], [0.45, 1.32], color=OKABE_ITO["black"], lw=1.4)
    ax2.add_patch(Circle((0.3, 1.6), 0.28, facecolor="white", edgecolor=OKABE_ITO["black"],
                         lw=1.4, zorder=3))
    ax2.text(0.3, 1.72, "+", ha="center", va="center", fontsize=9, zorder=4)
    ax2.text(0.3, 1.48, "−", ha="center", va="center", fontsize=9, zorder=4)
    ax2.plot([0.3, 0.3], [1.88, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([0.3, 1.0], [2.6, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.add_patch(Rectangle((1.0, 2.42), 1.2, 0.36, facecolor="#eef4fb",
                            edgecolor=PRIMARY, lw=1.4))
    ax2.text(1.6, 2.6, "$R_1$ 1 kΩ", ha="center", va="center", fontsize=9)
    ax2.plot([2.2, 3.4], [2.6, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([3.4, 3.4], [1.45, 2.6], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([3.18, 3.62], [1.45, 1.45], color=PRIMARY, lw=2.4)
    ax2.plot([3.18, 3.62], [1.28, 1.28], color=PRIMARY, lw=2.4)
    ax2.plot([3.4, 3.4], [0.45, 1.28], color=OKABE_ITO["black"], lw=1.4)
    ax2.plot([0.3, 4.1], [0.45, 0.45], color=OKABE_ITO["black"], lw=1.4)
    ax2.text(3.45, 1.9, "$C_1$", fontsize=10, color=PRIMARY)
    ax2.text(3.45, 1.12, "1 µF", fontsize=9, color=PRIMARY)
    ax2.text(-0.28, 1.6, "5 V", rotation=90, va="center", ha="right", fontsize=9)
    ax2.text(0.3, 0.28, "0", fontsize=9)
    ax2.plot(3.4, 2.6, "o", color=SECONDARY, ms=5)
    ax2.text(3.4, 2.78, "out", fontsize=9, color=SECONDARY, ha="center")

    # 探头：尖端接 out，地夹接 0。
    ax2.plot([3.4, 4.0, 4.0], [2.6, 2.6, 3.2], color=SECONDARY, lw=1.3)
    ax2.add_patch(Rectangle((4.0, 3.05), 1.5, 0.7, facecolor="#fdf2e3",
                            edgecolor=SECONDARY, lw=1.2))
    ax2.text(4.75, 3.4, "示波器", ha="center", va="center", fontsize=10)
    ax2.text(4.75, 3.2, "×10 探头", ha="center", va="center", fontsize=8)
    ax2.plot([4.0, 3.9, 3.9], [3.1, 3.1, 0.45], color=OKABE_ITO["grey"], lw=1.2, ls="--")
    ax2.text(3.55, 0.2, "地夹先接 0 V 参考", fontsize=8, color=OKABE_ITO["grey"])
    ax2.set_xlim(-0.5, 5.7)
    ax2.set_ylim(0.0, 3.9)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("探头：地夹接参考地，尖端接被测点")

    fig.suptitle("面包板连接规则与 RC 测量接法")
    fig.tight_layout()
    return save_svg(fig, "1.34", "breadboard-probe", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.34）：网表、仪表与示波器图示
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, circuit, panel_grid, point, save


def _node_notation(output_dir: Path | None) -> Path:
    """原理图三种读法：T 形带实心点=相连，十字无点=不相连，同名网络标号=同一节点。"""
    fig, axes = panel_grid(3, width=3.5, height=2.9)
    wire = "#333333"

    ax = axes[0]
    ax.plot([0.3, 2.7], [1.55, 1.55], color=wire, lw=1.8)
    ax.plot([1.5, 1.5], [0.45, 1.55], color=wire, lw=1.8)
    ax.plot([1.5], [1.55], "o", color=wire, ms=7)
    ax.text(1.5, 0.12, "两条导线相连，是同一个节点", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_title("T 形 + 实心点：相连", fontsize=9.5)

    ax = axes[1]
    ax.plot([0.3, 2.7], [1.55, 1.55], color=wire, lw=1.8)
    ax.plot([1.5, 1.5], [0.45, 2.45], color=wire, lw=1.8)
    ax.annotate("交叉处没有点：不相连", xy=(1.5, 1.55), xytext=(1.62, 2.1), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(1.5, 0.12, "两条导线只是跨过对方", ha="center", fontsize=8.5, color=SECONDARY)
    ax.set_title("十字交叉无点：不相连", fontsize=9.5)

    ax = axes[2]
    ax.plot([0.35, 0.95], [1.9, 1.9], color=wire, lw=1.8)
    ax.plot([1.45, 2.05], [0.95, 0.95], color=wire, lw=1.8)
    for x, y in ((1.55, 1.9), (2.65, 0.95)):
        ax.text(x, y, "VOUT", ha="center", va="center", fontsize=9, color=PRIMARY,
                bbox=dict(boxstyle="round,pad=0.2", fc="#EAF2F8", ec=PRIMARY, lw=1.0))
    ax.text(1.5, 0.12, "没有画线，也是同一个节点", ha="center", fontsize=8.5, color=PRIMARY)
    ax.set_title("同名网络标号：同一节点", fontsize=9.5)

    for ax in axes:
        ax.set_xlim(-0.1, 3.1)
        ax.set_ylim(-0.1, 2.8)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.suptitle("读原理图的三条规则：有点才连、无点不连、同名即连", fontsize=10)
    return save(fig, "1.34", "node-notation", output_dir)


def _dmm_loading(output_dir: Path | None) -> Path:
    """电压表负载效应：Vth=5 V、Rth=1 MΩ 串 Rv=10 MΩ，读数 5×10/11=4.545 V，偏低 9.09%。

    取值依据：正文 4.2 节算例 Vth=5 V、Rth=1 MΩ、Rv=10 MΩ。
    """
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.2, width_ratios=[1.25, 1.0])

    def dmm(d):
        d += elm.SourceV().at((0, 0)).up().length(2.4)
        d += elm.Line().at((0, 2.4)).to((0.6, 2.4))
        d += elm.Resistor().at((0.6, 2.4)).right().length(2.0).label("$R_{th}$ = 1 MΩ", loc="top")
        d += elm.Line().at((2.6, 2.4)).to((3.2, 2.4))
        d += elm.Dot().at((3.2, 2.4))
        d += elm.Line().at((3.2, 2.4)).to((4.4, 2.4))
        d += elm.Line().at((4.4, 2.4)).to((4.4, 0))
        d += elm.Line().at((4.4, 0)).to((0, 0))
        d += elm.Ground().at((0, 0))
        d += elm.Line().at((3.2, 2.4)).down().to((3.2, 1.7))
        d += elm.MeterV().at((3.2, 1.7)).down().length(1.0)
        d += elm.Line().at((3.2, 0.7)).down().to((3.2, 0))
        d += elm.Dot().at((3.2, 0))

    circuit(ax1, dmm)
    ax1.text(-0.5, 1.2, "$V_{th}$ = 5 V", rotation=90, ha="center", va="center", fontsize=9)
    ax1.text(3.2, 2.72, "out", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(2.55, 1.38, "$R_V$ = 10 MΩ", ha="right", va="center", fontsize=9, color=PRIMARY)
    ax1.text(2.55, 1.05, "读数 4.545 V", ha="right", va="center", fontsize=9, color=SECONDARY)
    ax1.set_xlim(-1.1, 5.4)
    ax1.set_ylim(-0.8, 3.2)
    ax1.set_title("电压表并在 out 与 0 之间：多接了 10 MΩ 负载", fontsize=9.5)

    values = [5.0, 4.545]
    labels = ["开路（不接表）", "接 10 MΩ 电压表"]
    colors = [GREY, SECONDARY]
    y = np.arange(2)
    ax2.barh(y, values, color=colors, height=0.45)
    for yi, val in zip(y, values):
        ax2.text(val + 0.1, yi, "%.3f V" % val, va="center", fontsize=9)
    ax2.annotate("低 9.09%", xy=(4.55, 1.0), xytext=(2.8, 1.45), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 6.2)
    ax2.set_ylim(1.7, -0.6)
    ax2.set_xlabel("电压 (V)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title(r"$V_{read}=5\times\frac{10}{1+10}=4.545$ V", fontsize=9.5)
    fig.suptitle("电压表不是“只看不碰”：内阻会分走电压", fontsize=10)
    return save(fig, "1.34", "dmm-loading", output_dir)


def _probe_compensation(output_dir: Path | None) -> Path:
    """探头补偿的三种方波：正确（顶部平坦）、过补偿（边沿尖峰）、欠补偿（边沿圆角）。

    模型：方波周期 4 ms（1-3 ms 高、3-5 ms 低）；欠补偿取一阶低通 tau=0.45 ms；
    过补偿在原方波上加 0.55 倍高通分量（tau=0.25 ms）；正确取 tau=0.02 ms。
    """
    fig, (ax,) = panel_grid(1, width=7.4, height=4.0)
    dt = 0.002
    t = np.arange(0, 8 + dt, dt)
    phase = t % 4.0
    square = np.where((phase >= 1.0) & (phase < 3.0), 1.0, 0.0)

    def lowpass(x, tau):
        kernel = np.exp(-np.arange(0, 6 * tau, dt) / tau)
        kernel /= kernel.sum()
        return np.convolve(x, kernel, mode="full")[: len(x)]

    correct = lowpass(square, 0.02)
    under = lowpass(square, 0.45)
    over = square + 0.55 * (square - lowpass(square, 0.25))

    for offset, curve, label, color, note in (
        (5.2, correct, "正确", GREEN, "顶部平坦：补偿到位"),
        (2.8, over, "过补偿", ORANGE, "边沿冒出尖峰（过冲）"),
        (0.4, under, "欠补偿", SECONDARY, "边沿变圆角（上升变慢）"),
    ):
        ax.axhline(offset + 1.0, color=GREY, ls=":", lw=0.9)
        ax.axhline(offset, color=GREY, ls=":", lw=0.9)
        ax.plot(t, offset + curve, color=color, lw=1.8)
        ax.text(-0.15, offset + 0.5, label, ha="right", va="center", fontsize=10, color=color)
        ax.text(1.25, offset + 1.30, note, ha="left", va="bottom", fontsize=9, color=color)
    ax.set_xlim(0, 8)
    ax.set_ylim(-0.2, 6.9)
    ax.set_yticks([])
    ax.set_xlabel("时间 (ms)，校准方波周期 4 ms")
    ax.set_title("探头补偿：接校准方波，只调顶部形状（过补偿尖峰、欠补偿圆角）", fontsize=10)
    return save(fig, "1.34", "probe-compensation", output_dir)


def _scope_trigger(output_dir: Path | None) -> Path:
    """示波器屏幕：0-5 V 方波，触发源该通道、上升沿、电平 2.5 V，波形起点与触发点对齐。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    t = np.arange(0, 10, 0.002)
    phase = t % 4.0
    v = np.where((phase >= 1.0) & (phase < 3.0), 5.0, 0.0)
    ax.plot(t, v, color=PRIMARY, lw=2.0)
    ax.axhline(2.5, color=ORANGE, ls="--", lw=1.2)
    ax.text(1.12, 2.62, "触发电平 2.5 V", ha="left", fontsize=9, color=ORANGE)
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.plot([1.0], [2.5], "o", color=SECONDARY, ms=7)
    ax.annotate("触发点：上升沿越过 2.5 V\n每次扫描都从这里开始", xy=(1.0, 2.5), xytext=(1.7, 0.6),
                fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("下一个周期\n也在同一位置触发", xy=(5.0, 2.5), xytext=(5.7, 0.6), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(5.0, 5.35, "触发源：该通道    边沿：上升    模式：Auto 找信号 / Normal 确认偶发",
            ha="center", fontsize=8.5, color="#333333")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 5.9)
    ax.set_xticks(range(0, 11))
    ax.set_yticks(range(0, 6))
    ax.set_xlabel("时间 (ms)，水平 1 ms/div")
    ax.set_ylabel("电压 (V)，垂直 1 V/div")
    ax.grid(True, ls="--")
    ax.set_title("示波器触发：波形起点对齐触发点，屏幕上的波形才不动", fontsize=10)
    return save(fig, "1.34", "scope-trigger", output_dir)


def _ground_clip_safety(output_dir: Path | None) -> Path:
    """地夹安全：左图示波器 BNC 外壳、地夹与保护地相通；右图地夹夹到非地节点形成短路回路。"""
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4)

    def earth(ax, x, y, color="#333333"):
        ax.plot([x - 0.28, x + 0.28], [y, y], color=color, lw=1.6)
        ax.plot([x - 0.18, x + 0.18], [y - 0.11, y - 0.11], color=color, lw=1.6)
        ax.plot([x - 0.08, x + 0.08], [y - 0.22, y - 0.22], color=color, lw=1.6)

    # 左：BNC 外壳、地夹、保护地、插座地是一条线
    ax1.add_patch(FancyBboxPatch((0.2, 1.1), 2.3, 1.5, boxstyle="round,pad=0.04",
                                 facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax1.text(1.35, 2.42, "示波器内部", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(0.4, 1.95, "BNC 外壳", fontsize=9)
    ax1.text(0.4, 1.45, "通道地夹", fontsize=9)
    ax1.plot([1.65, 2.5], [2.0, 2.0], color="#333333", lw=1.4)
    ax1.plot([1.65, 2.5], [1.5, 1.5], color="#333333", lw=1.4)
    ax1.plot([2.5, 2.5], [1.5, 2.0], color="#333333", lw=1.4)
    ax1.plot([2.5, 2.9], [1.75, 1.75], color="#333333", lw=1.4)
    ax1.add_patch(FancyBboxPatch((2.9, 1.1), 1.6, 1.5, boxstyle="round,pad=0.04",
                                 facecolor="#FDF2E3", edgecolor=ORANGE, lw=1.4))
    ax1.text(3.7, 2.05, "保护地 PE", ha="center", fontsize=9.5, color=ORANGE)
    ax1.text(3.7, 1.55, "电源线第 3 脚", ha="center", fontsize=8.5, color="#555555")
    ax1.plot([4.5, 4.9], [1.75, 1.75], color="#333333", lw=1.4)
    ax1.add_patch(FancyBboxPatch((4.9, 1.1), 1.5, 1.5, boxstyle="round,pad=0.04",
                                 facecolor="#F2F2F2", edgecolor=GREY, lw=1.4))
    ax1.text(5.65, 2.05, "插座地", ha="center", fontsize=9.5)
    ax1.text(5.65, 1.55, "大地", ha="center", fontsize=8.5, color="#555555")
    earth(ax1, 5.65, 1.02)
    ax1.text(3.5, 0.3, "三者内部相连：地夹本身就是地，不是第二根信号探头", ha="center", fontsize=8.5,
             color="#333333")
    ax1.set_xlim(0, 6.9)
    ax1.set_ylim(0.0, 2.9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("示波器内部：BNC 外壳、地夹、保护地相通", fontsize=9.5)

    # 右：地夹夹到 +5V 节点，经保护地与电源机壳形成短路回路
    ax2.add_patch(FancyBboxPatch((0.2, 2.9), 1.7, 1.0, boxstyle="round,pad=0.04",
                                 facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
    ax2.text(1.05, 3.4, "示波器", ha="center", va="center", fontsize=9.5, color=PRIMARY)
    ax2.add_patch(FancyBboxPatch((0.2, 0.3), 1.7, 1.2, boxstyle="round,pad=0.04",
                                 facecolor="#F2F2F2", edgecolor=GREY, lw=1.4))
    ax2.text(1.05, 1.15, "5 V 电源", ha="center", fontsize=9.5)
    ax2.text(1.05, 0.72, "负端接机壳与 PE", ha="center", fontsize=8, color="#555555")
    ax2.plot([1.05, 1.05], [2.9, 1.5], color=SECONDARY, ls="--", lw=1.4)
    ax2.text(0.08, 2.2, "保护地 PE", fontsize=8, color=SECONDARY, ha="left", va="center")

    ax2.plot([1.9, 2.4], [1.0, 1.0], color="#333333", lw=1.4)
    ax2.plot([2.4], [1.0], "o", color="#333333", ms=5)
    ax2.text(2.25, 0.8, "+5V", ha="center", fontsize=9)
    ax2.add_patch(Rectangle((2.4, 0.88), 1.5, 0.24, facecolor="#eef4fb", edgecolor=PRIMARY, lw=1.3))
    ax2.text(3.15, 1.28, "$R_1$ 1 kΩ", ha="center", fontsize=8.5)
    ax2.plot([3.9, 4.5], [1.0, 1.0], color="#333333", lw=1.4)
    ax2.plot([4.5], [1.0], "o", color="#333333", ms=5)
    ax2.text(4.6, 1.2, "out", fontsize=9)
    ax2.plot([4.5, 4.5], [1.0, 0.55], color="#333333", lw=1.4)
    ax2.plot([4.28, 4.72], [0.55, 0.55], color=PRIMARY, lw=2.2)
    ax2.plot([4.28, 4.72], [0.42, 0.42], color=PRIMARY, lw=2.2)
    ax2.plot([4.5, 4.5], [0.42, 0.3], color="#333333", lw=1.4)
    ax2.plot([4.5, 1.9], [0.3, 0.3], color="#333333", lw=1.4)
    ax2.text(4.78, 0.42, "$C_1$", fontsize=8.5, color=PRIMARY)
    ax2.text(4.62, 0.1, "0", fontsize=8.5)

    # 探头尖端接 out（正确做法）
    ax2.plot([1.9, 5.9, 5.9, 4.6], [3.65, 3.65, 1.0, 1.0], color=GREEN, lw=1.4)
    ax2.text(2.1, 3.82, "探头尖端接 out（正确）", fontsize=8.5, color=GREEN)

    # 地夹夹到 +5V（错误做法）：红虚线即短路回路
    ax2.plot([1.65, 2.4], [2.9, 1.05], color=SECONDARY, ls="--", lw=1.6)
    ax2.plot([1.97, 2.13], [1.94, 2.10], color=SECONDARY, lw=2.0)
    ax2.plot([1.97, 2.13], [2.10, 1.94], color=SECONDARY, lw=2.0)
    ax2.text(2.55, 2.35, "地夹夹到 +5V：错", fontsize=8.5, color=SECONDARY)
    ax2.annotate("", xy=(2.22, 1.95), xytext=(2.6, 2.28),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(3.6, -0.32, "红虚线：+5V 经地夹、保护地、电源机壳回到负端，形成短路大电流",
             ha="center", fontsize=8.5, color=SECONDARY)
    ax2.set_xlim(0, 7.2)
    ax2.set_ylim(-0.6, 4.05)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("地夹夹到非地节点：经保护地形成短路回路", fontsize=9.5)

    fig.suptitle("地夹安全：先确认待夹点真的是公共地", fontsize=10)
    return save(fig, "1.34", "ground-clip-safety", output_dir)


def _pulse_waveform(output_dir: Path | None) -> Path:
    """PULSE(0 5 0 1n 1n 10m 20m)：初值 0、幅值 5 V、延迟 0、上升/下降 1 ns、脉宽 10 ms、周期 20 ms。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.6)
    t = [0, 0, 10, 10, 20, 20, 30, 30, 40]
    v = [0, 5, 5, 0, 0, 5, 5, 0, 0]
    ax.plot(t, v, color=PRIMARY, lw=1.9)
    ax.text(5.0, 5.25, "幅值 5 V", ha="center", fontsize=9, color=PRIMARY)
    ax.text(15.0, 0.45, "低电平回到初值 0 V", ha="center", fontsize=9, color="#555555")
    ax.annotate("", xy=(20, 5.8), xytext=(0, 5.8),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(10.0, 5.9, "周期 20 ms", ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax.annotate("", xy=(10, 3.4), xytext=(0, 3.4),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.text(5.0, 3.5, "脉宽 10 ms", ha="center", va="bottom", fontsize=9, color=PRIMARY)
    ax.annotate("延迟 0：t=0 立刻上升", xy=(0, 0.8), xytext=(0.9, 1.5), fontsize=8.5, color="#333333",
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.annotate("上升 1 ns", xy=(0, 4.3), xytext=(1.0, 4.6), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.annotate("下降 1 ns", xy=(10, 4.3), xytext=(11.2, 4.6), fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(20.0, -0.72, "同一个源：DC 0 决定 .op 起点，AC 1 供 .ac 扫频，PULSE 决定 .tran 波形",
            ha="center", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 40)
    ax.set_ylim(-0.9, 6.6)
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("电压 (V)")
    ax.grid(True, ls="--")
    ax.set_title("PULSE(0 5 0 1n 1n 10m 20m)：七个参数分别管哪一段", fontsize=10)
    return save(fig, "1.34", "pulse-waveform", output_dir)


def _netlist_circuit(output_dir: Path | None) -> Path:
    """RC 网表三行与电路图节点名一一对应：in（蓝）、out（橙）、0（绿）。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.2, width_ratios=[1.2, 1.0])
    node_color = {"in": PRIMARY, "out": SECONDARY, "0": GREEN}
    mono = {"family": "monospace"}
    rows = [
        ("V1", "in", "0", "DC 0 AC 1", "PULSE(...)"),
        ("R1", "in", "out", "1k", ""),
        ("C1", "out", "0", "1u", ""),
    ]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.text(0.15, 5.55, "器件", fontsize=8.5, color=GREY)
    ax1.text(1.1, 5.55, "节点 A", fontsize=8.5, color=GREY)
    ax1.text(2.35, 5.55, "节点 B", fontsize=8.5, color=GREY)
    ax1.text(3.65, 5.55, "数值/源", fontsize=8.5, color=GREY)
    for i, (dev, n1, n2, val, extra) in enumerate(rows):
        y = 4.8 - i * 0.85
        ax1.text(0.15, y, dev, color="#333333", va="center", fontsize=10.5, **mono)
        ax1.text(1.1, y, n1, color=node_color[n1], va="center", fontsize=10.5, **mono)
        ax1.text(2.35, y, n2, color=node_color[n2], va="center", fontsize=10.5, **mono)
        ax1.text(3.65, y, val, color="#333333", va="center", fontsize=10.5, **mono)
        if extra:
            ax1.text(5.65, y, extra, color=GREY, va="center", fontsize=10.5, **mono)
    ax1.text(0.15, 2.1, "每一行 = 器件 + 它两端的两个节点 + 数值", fontsize=9, color="#333333")
    ax1.text(0.15, 1.55, "首字母 V/R/C 决定器件类型；节点 0 是全局参考地", fontsize=9, color="#333333")
    ax1.text(0.15, 1.0, "颜色相同的节点名 = 电路里的同一个点", fontsize=9, color="#333333")
    ax1.set_title("网表三行：谁和谁相连，元件是什么", fontsize=9.5)

    def rc(d):
        d += elm.SourceV().at((0, 0)).up().length(2.4)
        d += elm.Line().at((0, 2.4)).to((0.8, 2.4))
        d += elm.Dot().at((0.8, 2.4))
        d += elm.Resistor().at((0.8, 2.4)).right().length(2.0).label("$R_1$ 1 kΩ", loc="top")
        d += elm.Dot().at((2.8, 2.4))
        d += elm.Line().at((2.8, 2.4)).to((3.8, 2.4))
        d += elm.Capacitor().at((3.8, 2.4)).down().length(1.6).label("$C_1$ 1 µF", loc="bottom")
        d += elm.Line().at((3.8, 0.8)).down().to((3.8, 0.0))
        d += elm.Line().at((3.8, 0.0)).left().to((0, 0))
        d += elm.Ground().at((0, 0))

    circuit(ax2, rc)
    ax2.text(-0.6, 1.2, "$V_1$\n脉冲源", ha="right", va="center", fontsize=9)
    ax2.text(0.8, 2.7, "in", ha="center", fontsize=10.5, color=PRIMARY)
    ax2.text(2.8, 2.7, "out", ha="center", fontsize=10.5, color=SECONDARY)
    ax2.text(3.95, -0.42, "0", ha="left", fontsize=10.5, color=GREEN)
    ax2.set_xlim(-1.4, 5.0)
    ax2.set_ylim(-1.0, 3.3)
    ax2.set_title("同一电路的画法：节点名与网表一致", fontsize=9.5)
    fig.suptitle("网表不是密码：三行文字就是一张电路图", fontsize=10)
    return save(fig, "1.34", "netlist-circuit", output_dir)


def _four_analyses(output_dir: Path | None) -> Path:
    """同一份 RC 网表的四种分析输出：.op 一点、.dc 直线、.tran 充电曲线、.ac 幅频曲线。

    取值依据：R=1 kΩ、C=1 µF，τ=1 ms，5 V 阶跃 v(τ)=3.1606 V、v(5τ)=4.9663 V，
    fc=1/(2πRC)=159.155 Hz。
    """
    fig, axes = panel_grid(4, ncols=2, width=4.5, height=3.2)

    ax = axes[0]
    ax.axhline(5.0, color=GREY, ls=":", lw=1.0)
    ax.text(1.0, 5.12, "PULSE 幅值 5 V（.op 不看它）", ha="center", fontsize=8.5, color=GREY)
    ax.plot([0, 1], [0, 0], "o", color=PRIMARY, ms=7)
    ax.text(0.0, 0.4, "v(in) = 0 V", ha="center", fontsize=9, color=PRIMARY)
    ax.text(1.0, 0.4, "v(out) = 0 V", ha="center", fontsize=9, color=SECONDARY)
    ax.set_xlim(-0.4, 2.0)
    ax.set_ylim(-0.5, 5.8)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["v(in)", "v(out)"])
    ax.set_ylabel("节点电压 (V)")
    ax.grid(True, ls="--")
    ax.set_title(".op：源 DC=0，工作点只有一个点", fontsize=9.5)

    ax = axes[1]
    sweep = np.arange(0, 6, 1.0)
    ax.plot(sweep, sweep, "-", color=PRIMARY, lw=1.8)
    ax.plot(sweep, sweep, "o", color=PRIMARY, ms=6, label="v(out)")
    ax.plot(sweep, sweep, "x", color=SECONDARY, ms=8, mew=1.6, label="v(in)")
    ax.set_xlim(-0.2, 5.4)
    ax.set_ylim(-0.2, 5.4)
    ax.set_xlabel("V1 扫描电压 (V)")
    ax.set_ylabel("节点电压 (V)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.set_title(".dc：电容直流开路，v(out)=v(in)", fontsize=9.5)

    ax = axes[2]
    t = np.linspace(0, 5, 400)
    ax.plot(t, 5 * (1 - np.exp(-t)), color=PRIMARY, lw=1.8)
    ax.axhline(5, color=GREY, ls="--", lw=1.0)
    point(ax, 1, 3.1606, "1 ms：3.16 V", dx=10, dy=-18, color=SECONDARY)
    ax.annotate("5 ms：4.97 V", xy=(5, 4.9663), xytext=(1.9, 5.2), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5.6)
    ax.set_xlabel("时间 (ms)")
    ax.set_ylabel("v(out) (V)")
    ax.grid(True, ls="--")
    ax.set_title(r".tran：$5(1-e^{-t/\tau})$，$\tau$=1 ms", fontsize=9.5)

    ax = axes[3]
    f = np.logspace(0, 5, 400)
    fc = 1 / (2 * np.pi * 1e3 * 1e-6)
    ax.semilogx(f, -10 * np.log10(1 + (f / fc) ** 2), color=PRIMARY, lw=1.8)
    ax.axhline(-3.0103, color=GREY, ls="--", lw=1.0)
    ax.axvline(fc, color=GREY, ls=":", lw=1.0)
    point(ax, fc, -3.0103, "159 Hz：-3.01 dB", dx=12, dy=14, color=SECONDARY)
    ax.text(1.6e2, -36, "-20 dB/十倍频", fontsize=8.5, color="#555555")
    ax.set_xlim(1, 1e5)
    ax.set_ylim(-45, 5)
    ax.set_xlabel("频率 (Hz，对数轴)")
    ax.set_ylabel("增益 (dB)")
    ax.grid(True, which="both", ls="--")
    ax.set_title(".ac：每十倍频 20 点，1 Hz-100 kHz", fontsize=9.5)

    fig.suptitle("同一份 RC 网表，四种分析各回答一个问题", fontsize=10)
    return save(fig, "1.34", "four-analyses", output_dir)


def _rc_step_scope(output_dir: Path | None) -> Path:
    """走一遍：示波器抓 RC 阶跃，垂直 1 V/div、水平 1 ms/div、触发上升沿 2.5 V，1 ms 后读 3.16 V。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    t = np.linspace(0, 10, 2000)
    v = np.where(t >= 1.0, 5 * (1 - np.exp(-(t - 1.0) / 1.0)), 0.0)
    ax.plot(t, v, color=PRIMARY, lw=2.0)
    ax.axhline(2.5, color=ORANGE, ls="--", lw=1.1)
    ax.text(9.85, 2.62, "触发电平 2.5 V", ha="right", fontsize=9, color=ORANGE)
    t_trig = 1.0 + np.log(2)
    ax.plot([t_trig], [2.5], "o", color=ORANGE, ms=6)
    ax.annotate("触发点：上升沿过 2.5 V（%.2f ms）" % t_trig, xy=(t_trig, 2.5), xytext=(3.1, 1.2),
                fontsize=8.5, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.plot([2.0], [3.1606], "o", color=SECONDARY, ms=6)
    ax.annotate("阶跃后向右一格（1 ms）：3.16 V", xy=(2.0, 3.1606), xytext=(2.9, 3.3), fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([6.0], [4.9663], "o", color=SECONDARY, ms=6)
    ax.annotate("5 ms 后：4.97 V，接近 5 V", xy=(6.0, 4.9663), xytext=(6.4, 3.75), fontsize=9,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(0.12, 0.32, "阶跃起点", fontsize=8.5, color="#555555")
    ax.text(0.15, 5.35, "探头 ×10，通道也设 ×10；垂直 1 V/div；水平 1 ms/div；触发：该通道、上升沿、2.5 V",
            fontsize=8.5, color="#333333")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.4, 5.9)
    ax.set_xticks(range(0, 11))
    ax.set_yticks(range(0, 6))
    ax.set_xlabel("时间 (ms)，每格 1 ms")
    ax.set_ylabel("v(out) (V)，每格 1 V")
    ax.grid(True, ls="--")
    ax.set_title("示波器抓 RC 阶跃：触发对齐后，向右一格读出 63%", fontsize=10)
    return save(fig, "1.34", "rc-step-scope", output_dir)


def _scope_vs_logic(output_dir: Path | None) -> Path:
    """同一路数字信号：示波器看到 2.6 V 的高电平与边沿振铃，逻辑分析仪只看到干净的 0/1。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)
    t = np.arange(0, 8, 0.005)
    phase = t % 4.0
    high = (phase >= 1.0) & (phase < 3.0)
    v = np.where(
        high,
        2.6 + 1.7 * np.exp(-(phase - 1.0) / 0.12),
        np.where(phase >= 3.0, -0.9 * np.exp(-(phase - 3.0) / 0.12), 0.0),
    )
    ax1.plot(t, np.where(high, 5.0, 0.0), color=GREY, ls="--", lw=1.1)
    ax1.plot(t, v, color=PRIMARY, lw=1.8)
    ax1.axhline(1.4, color=ORANGE, ls="-.", lw=1.1)
    ax1.text(2.05, 1.6, "逻辑阈值 1.4 V", ha="left", fontsize=8.5, color=ORANGE)
    ax1.text(0.1, -1.15, "灰虚线：理想 5 V 方波", fontsize=8, color=GREY)
    ax1.annotate("高电平只有 2.6 V", xy=(2.2, 2.62), xytext=(3.3, 3.55), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("边沿过冲与振铃", xy=(1.08, 4.15), xytext=(2.5, 4.75), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-1.3, 5.6)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("电压 (V)")
    ax1.grid(True, ls="--")
    ax1.set_title("示波器：看电压形状", fontsize=9.5)

    logic = np.where(high, 1.0, 0.0)
    ax2.plot(t, logic, color=GREEN, lw=1.8, drawstyle="steps-post")
    ax2.text(4.0, 1.15, "2.6 V 仍高于阈值，照样判成 1；振铃被阈值切掉", ha="center", fontsize=8.5,
             color="#333333")
    ax2.text(4.0, -0.72, "逻辑分析仪显示：干净方波，看不出 2.6 V 与振铃", ha="center", fontsize=8.5, color=GREEN)
    ax2.set_xlim(0, 8)
    ax2.set_ylim(-0.95, 1.4)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["0（低）", "1（高）"])
    ax2.set_xlabel("时间 (ms)")
    ax2.grid(True, ls="--")
    ax2.set_title("逻辑分析仪：只比阈值，看 0/1 先后", fontsize=9.5)

    fig.suptitle("同一路信号，两种仪器看到的不同：示波器看形状，逻辑分析仪看事件顺序", fontsize=10)
    return save(fig, "1.34", "scope-vs-logic", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _breadboard_and_probe(output_dir),
        save_dot(DOT, "1.34", "measure-loop", output_dir),
        _node_notation(output_dir),
        _dmm_loading(output_dir),
        _probe_compensation(output_dir),
        _scope_trigger(output_dir),
        _ground_clip_safety(output_dir),
        _pulse_waveform(output_dir),
        _netlist_circuit(output_dir),
        _four_analyses(output_dir),
        _rc_step_scope(output_dir),
        _scope_vs_logic(output_dir),
    ]
