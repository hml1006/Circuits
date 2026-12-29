"""3.6 时序逻辑电路：模 4 状态转移与同步计数器时序。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.6"]


def _state_diagram(ax):
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.set_title("模 4 计数器：每个时钟沿走一步", fontsize=11.5, pad=8)

    states = {
        "00": (1.6, 1.5),
        "01": (5.2, 1.5),
        "10": (5.2, 4.8),
        "11": (1.6, 4.8),
    }
    for label, (x, y) in states.items():
        ax.add_patch(plt.Circle((x, y), 0.62, facecolor="white", edgecolor=PRIMARY, linewidth=1.8))
        ax.text(x, y, label, ha="center", va="center", fontsize=12, color=PRIMARY)

    arrows = [
        ("00", "01", 0.15, (3.4, 1.05)),
        ("01", "10", 0.15, (5.75, 3.15)),
        ("10", "11", 0.15, (3.4, 5.25)),
        ("11", "00", 0.15, (1.05, 3.15)),
    ]
    for start, end, rad, label_xy in arrows:
        x0, y0 = states[start]
        x1, y1 = states[end]
        ax.annotate(
            "",
            xy=(x1, y1),
            xytext=(x0, y0),
            arrowprops=dict(
                arrowstyle="->",
                color=SECONDARY,
                linewidth=1.6,
                shrinkA=16,
                shrinkB=16,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )
        ax.text(*label_xy, "↑", fontsize=10, color=SECONDARY, ha="center", va="center")

    ax.text(3.4, 0.25, "计满 11 后回到 00，共 4 个状态", ha="center", fontsize=9.5,
            color=OKABE_ITO["grey"])


def _counter_timing(ax):
    plt = setup_matplotlib()
    t = np.linspace(0, 5.5, 2000)
    edges = [0.5 + k for k in range(6)]
    state = np.zeros_like(t)
    for idx, edge in enumerate(edges):
        state[t >= edge] = idx % 4

    clk = np.where((np.mod(t, 1.0) >= 0.5), 1.0, 0.0)
    q0 = np.mod(state, 2)
    q1 = np.mod(np.floor(state / 2), 2)

    ax.plot(t, clk + 3.4, color=PRIMARY, drawstyle="steps-post", linewidth=1.7)
    ax.plot(t, q0 + 2.0, color=SECONDARY, drawstyle="steps-post", linewidth=1.8)
    ax.plot(t, q1 + 0.6, color=ACCENT, drawstyle="steps-post", linewidth=1.8)
    for edge in edges:
        ax.axvline(edge, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)

    for idx in range(5):
        ax.text(0.5 + idx + 0.5, 0.12, str(idx % 4), ha="center", fontsize=10,
                color=OKABE_ITO["grey"])

    ax.text(-0.1, 3.55, "CLK", ha="right", va="center", fontsize=10, color=PRIMARY)
    ax.text(-0.1, 2.15, "$Q_0$", ha="right", va="center", fontsize=10, color=SECONDARY)
    ax.text(-0.1, 0.75, "$Q_1$", ha="right", va="center", fontsize=10, color=ACCENT)
    ax.set_xlim(-0.2, 5.5)
    ax.set_ylim(0, 4.65)
    ax.set_xlabel("时间 / 时钟周期")
    ax.set_yticks([])
    ax.set_title("同步计数时序：$Q_0$ 二分频，$Q_1$ 四分频", fontsize=11.5, pad=8)
    ax.grid(True, axis="x", linestyle="--")


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.6）：清单建议图与缺口小节补图
# ---------------------------------------------------------------------------

from matplotlib.patches import Circle  # noqa: E402

from common import save_dot  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    circuit,
    dot_graph,
    flow_nodes,
    panel_grid,
    plt_rect,
    save,
    timing,
)


def _async_sync_delay(output_dir: Path | None) -> Path:
    """1.1 异步 vs 同步计数器：时钟来源与延迟逐级累积。取 t_pd=0.4 ns、CLK 周期 4 ns。"""
    plt = setup_matplotlib()
    fig, axes = plt.subplots(
        2, 2, figsize=(10.4, 6.0), gridspec_kw={"height_ratios": [1.0, 2.0]}
    )

    # 上排左：异步接法（前级输出当时钟）
    ax = axes[0, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.set_title("(a) 异步（行波）：前级输出当时钟", fontsize=10.5)
    for i, x in enumerate((2.2, 6.4)):
        ax.add_patch(plt_rect(x, 1.6, 2.0, 1.5, facecolor="white", edgecolor=PRIMARY, lw=1.5))
        ax.text(x + 1.0, 2.35, "FF%d\n上升沿" % i, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(2.2, 2.35), xytext=(0.3, 2.35),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(0.3, 2.72, "CLK", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(6.4, 2.35), xytext=(4.2, 2.35),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax.text(5.3, 2.72, "$Q_0$ 接时钟", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(9.4, 2.35), xytext=(8.4, 2.35),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.5))
    ax.text(8.9, 2.72, "$Q_1$", ha="center", fontsize=9, color=ACCENT)

    # 上排右：同步接法（共同时钟）
    ax = axes[0, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.set_title("(b) 同步：所有触发器共用 CLK", fontsize=10.5)
    for i, x in enumerate((2.2, 6.4)):
        ax.add_patch(plt_rect(x, 1.6, 2.0, 1.5, facecolor="white", edgecolor=PRIMARY, lw=1.5))
        ax.text(x + 1.0, 2.35, "FF%d\n上升沿" % i, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(2.2, 1.95), xytext=(0.3, 1.95),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(0.3, 2.3, "CLK", fontsize=9.5, color=PRIMARY)
    ax.plot([1.1, 1.1, 6.4], [1.95, 0.85, 0.85], color=PRIMARY, lw=1.3)
    ax.annotate("", xy=(6.4, 1.95), xytext=(6.4, 0.85),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.3))
    ax.annotate("", xy=(6.4, 2.8), xytext=(4.2, 2.8),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax.text(5.3, 3.15, "$J_1=K_1=Q_0$", ha="center", fontsize=8.5, color=SECONDARY)
    ax.annotate("", xy=(9.4, 2.35), xytext=(8.4, 2.35),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.5))
    ax.text(8.9, 2.72, "$Q_1$", ha="center", fontsize=9, color=ACCENT)

    # 下排：延迟累积波形
    t = np.linspace(0, 10, 5000)
    clk = np.where((t >= 1) & (np.mod(t - 1, 4) < 2), 1.0, 0.0)
    q0 = np.where(t >= 9.4, 1.0, np.where(t >= 5.4, 0.0, np.where(t >= 1.4, 1.0, 0.0)))
    q1_async = np.where(t >= 9.8, 0.0, np.where(t >= 5.8, 1.0, 0.0))
    q1_sync = np.where(t >= 9.4, 0.0, np.where(t >= 5.4, 1.0, 0.0))

    for ax, q1, title, span, note, xy in (
        (axes[1, 0], q1_async, "(a) 异步：Q1 比时钟沿晚 2 t_pd = 0.8 ns",
         (5.0, 5.8), "延迟逐级累积", (5.8, 0.96)),
        (axes[1, 1], q1_sync, "(b) 同步：Q0、Q1 同一沿后同时翻转",
         (5.0, 5.4), "都只延迟 t_pd = 0.4 ns", (5.4, 0.96)),
    ):
        ax.axvspan(span[0], span[1], color=ORANGE, alpha=0.18, lw=0)
        ax.plot(t, clk + 3.2, color=PRIMARY, drawstyle="steps-post", lw=1.7)
        ax.plot(t, q0 + 1.9, color=SECONDARY, drawstyle="steps-post", lw=1.8)
        ax.plot(t, q1 + 0.6, color=ACCENT, drawstyle="steps-post", lw=1.8)
        for e in (1, 5, 9):
            ax.axvline(e, color=GREY, ls=":", lw=0.9)
        ax.annotate(note, xy=xy, xytext=(6.3, 3.95), fontsize=9, color=ORANGE,
                    arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
        ax.text(-0.12, 3.35, "CLK", ha="right", va="center", fontsize=10, color=PRIMARY)
        ax.text(-0.12, 2.05, "$Q_0$", ha="right", va="center", fontsize=10, color=SECONDARY)
        ax.text(-0.12, 0.75, "$Q_1$", ha="right", va="center", fontsize=10, color=ACCENT)
        ax.set_xlim(-0.2, 10)
        ax.set_ylim(0, 4.3)
        ax.set_yticks([])
        ax.set_xlabel("时间 (ns)")
        ax.set_title(title, fontsize=10.5)
        ax.grid(True, axis="x", ls="--")

    return save(fig, "3.6", "async-sync-counter-delay", output_dir)


def _analysis_flow(output_dir: Path | None) -> Path:
    """2.1 时序电路分析七步流程。"""
    nodes = flow_nodes([
        ("src", "逻辑图", "start"),
        ("d", "1 驱动方程\n触发器输入端怎么接", "box"),
        ("s", "2 状态方程\n代入特性方程", "box"),
        ("y", "3 输出方程\n输出与现态、输入的关系", "box"),
        ("tab", "4 状态表\n现态、输入 到 次态、输出", "box"),
        ("dg", "5 状态图\n圆圈和箭头", "box"),
        ("tw", "6 时序图\nCLK、输入、输出波形", "box"),
        ("fn", "7 逻辑功能\n总结电路用途", "end"),
    ])
    edges = [
        ("src", "d"),
        ("d", "s"),
        ("s", "tab"),
        ("y", "tab"),
        ("tab", "dg"),
        ("tab", "tw"),
        ("dg", "fn"),
        ("tw", "fn"),
    ]
    dot = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"ranksep": "0.45", "nodesep": "0.35"})
    return save_dot(dot, "3.6", "seq-analysis-flow", output_dir)


def _jk_mod4_circuit(output_dir: Path | None) -> Path:
    """2.2 两级 JK 构成模 4 计数器：J0=K0=1、J1=K1=Q0 与状态图。"""
    import schemdraw.elements as elm

    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.8, width_ratios=[1.5, 1.0])

    def builder(d):
        ff0 = d.add(elm.JKFlipFlop().at((0, 0)))
        ff1 = d.add(elm.JKFlipFlop().at((5.4, 0)))
        # J0、K0 并接逻辑 1
        d += elm.Line().at(ff0.J).left().length(0.7)
        d += elm.Line().at(ff0.K).left().length(0.7)
        d += elm.Line().at((-1.2, 2.5)).down().toy(ff0.K.y)
        d += elm.Dot().at((-1.2, 1.5))
        d += elm.Label().at((-1.55, 1.5)).label("1")
        # 公共时钟从下方绕到两级
        d += elm.Line().at(ff0.CLK).down().length(2.4)
        d += elm.Line().at((-0.5, -0.9)).right().to((ff1.CLK.x, -0.9))
        d += elm.Line().at((ff1.CLK.x, -0.9)).up().to(ff1.CLK)
        d += elm.Dot().at((-0.5, -0.9))
        d += elm.Line().at((-1.8, -0.9)).right().to((-0.5, -0.9))
        d += elm.Label().at((-2.05, -0.9)).label("CLK")
        # Q0 接 J1、K1
        d += elm.Line().at(ff0.Q).to(ff1.J)
        d += elm.Dot().at((3.9, 2.5))
        d += elm.Line().at((3.9, 2.5)).down().to((3.9, ff1.K.y))
        d += elm.Line().at((3.9, ff1.K.y)).right().to(ff1.K)
        d += elm.Label().at((3.0, 2.78)).label("$Q_0$")
        # Q1 输出
        d += elm.Line().at(ff1.Q).right().length(0.8)
        d += elm.Label().at((ff1.Q.x + 1.05, ff1.Q.y + 0.18)).label("$Q_1$")
        d += elm.Label().at(ff0.center).label("FF0", fontsize=9)
        d += elm.Label().at(ff1.center).label("FF1", fontsize=9)

    circuit(ax1, builder, fontsize=9.5)
    ax1.set_title("两级 JK 触发器：J0=K0=1，J1=K1=Q0", fontsize=10)

    ax2.set_xlim(0, 7)
    ax2.set_ylim(0, 6.6)
    ax2.axis("off")
    ax2.set_title("状态图：每拍加 1（模 4）", fontsize=10)
    states = {"00": (1.6, 1.5), "01": (5.2, 1.5), "10": (5.2, 4.8), "11": (1.6, 4.8)}
    for label, (x, y) in states.items():
        ax2.add_patch(Circle((x, y), 0.62, facecolor="white", edgecolor=PRIMARY, lw=1.8))
        ax2.text(x, y, label, ha="center", va="center", fontsize=12, color=PRIMARY)
    for start, end, label_xy in (
        ("00", "01", (3.4, 1.05)),
        ("01", "10", (5.75, 3.15)),
        ("10", "11", (3.4, 5.25)),
        ("11", "00", (1.05, 3.15)),
    ):
        x0, y0 = states[start]
        x1, y1 = states[end]
        ax2.annotate("", xy=(x1, y1), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6,
                                     shrinkA=16, shrinkB=16, connectionstyle="arc3,rad=0.15"))
        ax2.text(*label_xy, "$\\uparrow$", fontsize=10, color=SECONDARY, ha="center", va="center")
    ax2.text(3.4, 0.25, "$Q_0$ 每拍翻转；$Q_0=1$ 时 $Q_1$ 也翻转", ha="center", fontsize=9, color=GREY)
    return save(fig, "3.6", "jk-mod4-counter", output_dir)


def _ring_counter_4bit(output_dir: Path | None) -> Path:
    """5.3 4 位环形计数器：Q3 接回 D0，状态 1000->0100->0010->0001。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("4 位环形计数器：末位 $Q_3$ 直接接回首位 $D_0$", fontsize=11)

    xs = [1.0, 4.2, 7.4, 10.6]
    y0, h = 4.0, 1.6
    cy = y0 + h / 2
    for i, x in enumerate(xs):
        ax.add_patch(plt_rect(x, y0, 2.0, h, facecolor="white", edgecolor=PRIMARY, lw=1.6))
        ax.text(x + 1.0, cy, "D 触发器\nFF%d" % i, ha="center", va="center", fontsize=9)
        ax.text(x + 0.28, y0 + h + 0.14, "$D_%d$" % i, ha="center", fontsize=9, color=PRIMARY)
        ax.text(x + 1.72, y0 + h + 0.14, "$Q_%d$" % i, ha="center", fontsize=9, color=SECONDARY)
    for i in range(3):
        ax.annotate("", xy=(xs[i + 1], cy), xytext=(xs[i] + 2.0, cy),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    # 反馈 Q3 -> D0
    ax.plot([xs[3] + 2.0, 13.4, 13.4, 0.4, 0.4], [cy, cy, 6.4, 6.4, cy], color=ORANGE, lw=1.6)
    ax.annotate("", xy=(xs[0], cy), xytext=(0.4, cy),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.text(6.9, 6.65, "$Q_3$ 反馈到 $D_0$（不使用外部数据输入）", ha="center", fontsize=9.5, color=ORANGE)

    seq = ["1000", "0100", "0010", "0001"]
    sx = [1.6, 4.4, 7.2, 10.0]
    sy = 2.0
    for i, (x, s) in enumerate(zip(sx, seq)):
        ax.add_patch(plt_rect(x, sy, 1.6, 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(x + 0.8, sy + 0.42, s, ha="center", va="center", fontsize=10.5)
        if i < 3:
            ax.annotate("", xy=(sx[i + 1], sy + 0.42), xytext=(x + 1.6, sy + 0.42),
                        arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax.plot([sx[3] + 0.8, sx[3] + 0.8, sx[0] + 0.8], [sy, 1.0, 1.0], color=GREY, lw=1.2)
    ax.annotate("", xy=(sx[0] + 0.8, sy), xytext=(sx[0] + 0.8, 1.0),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax.text(6.8, 1.28, "每拍右移 1 位，4 个时钟循环一次", ha="center", fontsize=9, color=GREY)
    ax.text(6.8, 0.35, "4 个触发器只用 4 个状态（4/16），输出只需看哪一位是 1", ha="center",
            fontsize=9, color=GREY)
    return save(fig, "3.6", "ring-counter-4bit", output_dir)


def _ring_vs_johnson(output_dir: Path | None) -> Path:
    """5.4 环形 vs 约翰逊：反馈接法与状态序列（4 位：4 态 vs 8 态）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.4)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 8)
    ax1.axis("off")
    ax1.set_title("环形计数器：$Q_3$ 直接回 $D_0$", fontsize=10.5)
    ax1.add_patch(plt_rect(0.6, 6.2, 8.8, 1.3, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(5.0, 6.85, "反馈：$Q_3$ 接到 $D_0$\n4 位只有 4 个状态（利用率 4/16）",
             ha="center", va="center", fontsize=9.5)
    seq = ["1000", "0100", "0010", "0001"]
    for i, s in enumerate(seq):
        x = 0.6 + i * 2.4
        ax1.add_patch(plt_rect(x, 3.8, 1.5, 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax1.text(x + 0.75, 4.22, s, ha="center", va="center", fontsize=10)
        if i < 3:
            ax1.annotate("", xy=(x + 2.4, 4.22), xytext=(x + 1.5, 4.22),
                         arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax1.plot([8.55, 8.55, 1.35], [3.8, 3.1, 3.1], color=GREY, lw=1.2)
    ax1.annotate("", xy=(1.35, 3.8), xytext=(1.35, 3.1),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax1.text(5.0, 2.72, "回到 1000：每 4 个时钟循环一次", ha="center", fontsize=9, color=GREY)
    ax1.text(5.0, 1.6, "优点：译码只看哪一位是 1\n缺点：状态利用率低", ha="center",
             fontsize=9, color="#333333")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.axis("off")
    ax2.set_title("约翰逊计数器：$\\overline{Q_3}$ 取反后回 $D_0$", fontsize=10.5)
    ax2.add_patch(plt_rect(0.6, 6.2, 8.8, 1.3, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax2.text(5.0, 6.85, "反馈：$\\overline{Q_3}$ 接到 $D_0$\n4 位有 8 个状态（利用率 8/16）",
             ha="center", va="center", fontsize=9.5)
    row1 = ["0000", "1000", "1100", "1110"]
    row2 = ["1111", "0111", "0011", "0001"]
    for i, s in enumerate(row1):
        x = 0.6 + i * 2.4
        ax2.add_patch(plt_rect(x, 4.6, 1.5, 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax2.text(x + 0.75, 5.02, s, ha="center", va="center", fontsize=10)
        if i < 3:
            ax2.annotate("", xy=(x + 2.4, 5.02), xytext=(x + 1.5, 5.02),
                         arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    for i, s in enumerate(row2):
        x = 7.8 - i * 2.4
        ax2.add_patch(plt_rect(x, 3.1, 1.5, 0.85, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax2.text(x + 0.75, 3.52, s, ha="center", va="center", fontsize=10)
        if i < 3:
            ax2.annotate("", xy=(x - 0.9, 3.52), xytext=(x, 3.52),
                         arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax2.annotate("", xy=(8.55, 3.95), xytext=(8.55, 4.6),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax2.annotate("", xy=(1.35, 4.6), xytext=(1.35, 3.95),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax2.text(2.1, 4.28, "回到 0000", ha="left", va="center", fontsize=8.5, color=ORANGE)
    ax2.text(5.0, 2.3, "每 8 个时钟循环一次（2n 个状态）", ha="center", fontsize=9, color=GREY)
    ax2.text(5.0, 1.4, "状态利用率比环形高一倍\n译码仍较简单", ha="center",
             fontsize=9, color="#333333")
    return save(fig, "3.6", "ring-vs-johnson", output_dir)


def _mod7_reset_circuit(output_dir: Path | None) -> Path:
    """5.7.1 74LS161 置零法构成七进制：Q2Q1Q0 经三输入与非门接 CR 反相端。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("七进制计数器：74LS161 + 三输入与非门（置零法）", fontsize=11)

    x0, y0, w, h = 3.2, 1.8, 4.4, 3.0
    ax.add_patch(plt_rect(x0, y0, w, h, facecolor="white", edgecolor=PRIMARY, lw=1.8))
    ax.text(x0 + w / 2, y0 + h - 0.32, "74LS161", ha="center", va="center", fontsize=12,
            color=PRIMARY, fontweight="bold")
    ax.text(x0 + w / 2, y0 + h - 0.72, "4 位同步二进制计数器（模 16）", ha="center", va="center",
            fontsize=8.5, color="#333333")

    # 左侧引脚：CR 反相、LD 反相、CP
    pins_left = [
        ("$\\overline{CR}$", 3.75, "清零（低有效）"),
        ("$\\overline{LD}$", 3.05, "置数（低有效）"),
        ("CP", 2.35, "时钟"),
    ]
    for label, y, note in pins_left:
        ax.plot([3.2 - 0.8, x0], [y, y], color=PRIMARY, lw=1.4)
        ax.text(x0 + 0.15, y, label, ha="left", va="center", fontsize=10)
    ax.annotate("", xy=(3.2, 2.35), xytext=(1.2, 2.35),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax.text(1.2, 2.65, "CP（时钟）", fontsize=9, color=PRIMARY)
    ax.text(1.2, 3.32, "接高电平 1（不用置数）", fontsize=8.5, color="#555555")
    ax.plot([2.2, 3.2], [3.05, 3.05], color=PRIMARY, lw=1.4)

    # 右侧引脚：Q3..Q0
    pins_right = [("$Q_3$", 4.35), ("$Q_2$", 3.75), ("$Q_1$", 3.15), ("$Q_0$", 2.55)]
    for label, y in pins_right:
        ax.plot([x0 + w, 8.3], [y, y], color=PRIMARY, lw=1.4)
        ax.text(x0 + w - 0.15, y, label, ha="right", va="center", fontsize=10)
    ax.plot([8.3, 8.8], [4.35, 4.35], color=PRIMARY, lw=1.4)
    ax.text(8.85, 4.35, "$Q_3$（最高位，本图不用）", ha="left", va="center", fontsize=8.5,
            color="#555555")

    # 三输入与非门：Q2、Q1、Q0 直连输入，输出经上方反馈回 CR
    ax.add_patch(plt_rect(9.2, 2.2, 1.3, 1.9, facecolor="white", edgecolor=PRIMARY, lw=1.6))
    ax.text(9.85, 3.15, "三输入\n与非门", ha="center", va="center", fontsize=9)
    for y in (3.75, 3.15, 2.55):
        ax.plot([8.3, 9.2], [y, y], color=ORANGE, lw=1.4)
    ax.add_patch(Circle((10.6, 3.15), 0.11, facecolor="white", edgecolor=PRIMARY, lw=1.4))
    ax.plot([10.71, 11.4], [3.15, 3.15], color=ORANGE, lw=1.4)
    ax.plot([11.4, 12.0, 12.0, 2.0, 2.0, 3.2],
            [3.15, 3.15, 5.8, 5.8, 3.75, 3.75], color=ORANGE, lw=1.6)
    ax.annotate("", xy=(3.2, 3.75), xytext=(2.6, 3.75),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.text(6.4, 5.98, "$\\overline{CR}=\\overline{Q_2Q_1Q_0}$：计到 0111 时输出 0，立即清零",
            ha="center", fontsize=9.5, color=ORANGE)
    ax.text(8.7, 1.95, "清零值 0111", ha="center", fontsize=9, color=ORANGE)
    ax.text(5.4, 1.25, "计数序列：0000 $\\to$ 0001 $\\to$ ... $\\to$ 0110 $\\to$ (0111 瞬间) $\\to$ 0000",
            ha="center", fontsize=9, color="#333333")
    ax.text(5.4, 0.62, "0 到 6 内 Q2Q1Q0 不会同时为 111，因此不会误触发清零",
            ha="center", fontsize=9, color=GREY)
    return save(fig, "3.6", "mod7-reset-circuit", output_dir)


def _bit_levels(segments, bit):
    """把 [(t0, t1, 状态值), ...] 拆成某一位的 0/1 电平段。"""
    out = []
    for t0, t1, state in segments:
        value = (state >> bit) & 1
        if out and out[-1][1] == t0 and out[-1][2] == value:
            out[-1] = (out[-1][0], t1, value)
        else:
            out.append((t0, t1, value))
    return out


def _mod7_reset_load_wave(output_dir: Path | None) -> Path:
    """5.7 置零法（异步，有过渡态毛刺）vs 置数法（同步，下一沿装入，无毛刺）。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.6, height=2.9)

    # (a) 置零法：0 到 6，到 0111 瞬间清零（6.6~6.75 的窄脉冲）
    reset_seg = [
        (0, 0.6, 0), (0.6, 1.6, 1), (1.6, 2.6, 2), (2.6, 3.6, 3),
        (3.6, 4.6, 4), (4.6, 5.6, 5), (5.6, 6.6, 6), (6.6, 6.75, 7),
        (6.75, 7.6, 0), (7.6, 8.0, 1),
    ]
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1.0},
        {"name": "$\\overline{CR}$", "kind": "levels",
         "levels": [(0, 6.6, 1), (6.6, 6.75, 0), (6.75, 8, 1)], "color": ORANGE},
        {"name": "$Q_2$", "kind": "levels", "levels": _bit_levels(reset_seg, 2)},
        {"name": "$Q_1$", "kind": "levels", "levels": _bit_levels(reset_seg, 1)},
        {"name": "$Q_0$", "kind": "levels", "levels": _bit_levels(reset_seg, 0)},
    ]
    timing(
        ax1, rows, t_max=8,
        marks=[(6.675, "0111 瞬间出现，立即清零")],
        phases=[(0, 6.6, "计数 0 到 6"), (6.75, 8, "回到 0000 重新计数")],
    )
    ax1.set_title("(a) 置零法（异步清零）：计到 0111 出现过渡态毛刺", fontsize=10.5)
    ax1.set_xlabel("时间（时钟周期）")

    # (b) 置数法：74LS160 五进制，0 到 4，到 0100 后等下一个时钟沿装入 0000
    load_seg = [
        (0, 0.6, 0), (0.6, 1.6, 1), (1.6, 2.6, 2), (2.6, 3.6, 3),
        (3.6, 4.6, 4), (4.6, 5.6, 0), (5.6, 6.6, 1), (6.6, 7.6, 2),
        (7.6, 8.0, 3),
    ]
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1.0},
        {"name": "$\\overline{LD}$", "kind": "levels",
         "levels": [(0, 3.6, 1), (3.6, 4.5, 0), (4.5, 8, 1)], "color": ORANGE},
        {"name": "$Q_2$", "kind": "levels", "levels": _bit_levels(load_seg, 2)},
        {"name": "$Q_1$", "kind": "levels", "levels": _bit_levels(load_seg, 1)},
        {"name": "$Q_0$", "kind": "levels", "levels": _bit_levels(load_seg, 0)},
    ]
    timing(
        ax2, rows, t_max=8,
        marks=[(4.5, "下一时钟沿装入 0000")],
        phases=[(0, 4.5, "计数 0 到 4，停在 0100 等时钟沿"), (4.6, 8, "装入 0000 后重新计数")],
    )
    ax2.set_title("(b) 置数法（同步预置）：下一时钟沿装入，无毛刺", fontsize=10.5)
    ax2.set_xlabel("时间（时钟周期）")
    return save(fig, "3.6", "mod7-reset-load-wave", output_dir)


def _reset_vs_load_method(output_dir: Path | None) -> Path:
    """5.7 置零法 vs 置数法：触发时刻、过渡态、起点与连线对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.0)

    def card(ax, title, color, lines, seq_left, seq_right, note):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.add_patch(plt_rect(0.3, 0.5, 9.4, 9.0, facecolor="#FFFFFF", edgecolor=color, lw=1.6))
        ax.add_patch(plt_rect(0.3, 8.6, 9.4, 0.9, facecolor=color, edgecolor=color, lw=1.0, alpha=0.22))
        ax.text(5.0, 9.05, title, ha="center", va="center", fontsize=11.5, color=color)
        for i, line in enumerate(lines):
            ax.text(0.75, 8.0 - i * 0.82, line, ha="left", va="center", fontsize=9.3, color="#222222")
        # 关键序列
        y = 2.9
        ax.add_patch(plt_rect(1.1, y, 1.9, 0.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(2.05, y + 0.4, seq_left, ha="center", va="center", fontsize=9.5)
        ax.annotate("", xy=(5.5, y + 0.4), xytext=(3.0, y + 0.4),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        ax.add_patch(plt_rect(5.6, y, 1.9, 0.8, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
        ax.text(6.55, y + 0.4, seq_right, ha="center", va="center", fontsize=9.5)
        ax.annotate("", xy=(8.7, y + 0.4), xytext=(7.5, y + 0.4),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        ax.add_patch(plt_rect(8.7, y, 0.9, 0.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(9.15, y + 0.4, "0", ha="center", va="center", fontsize=9.5)
        ax.text(5.0, 1.75, note, ha="center", fontsize=9, color=color)

    card(
        ax1,
        "置零法（复位法，异步清零）",
        ORANGE,
        [
            "触发：清零信号一到立即生效，不等时钟",
            "过渡态：会短暂出现 0111（毛刺）",
            "起点：固定从 0000 开始计数",
            "连线：$\\overline{CR}=\\overline{Q_2Q_1Q_0}$（与非门检测）",
        ],
        "0110", "0111 过渡", "异步：有毛刺，结构简单",
    )
    card(
        ax2,
        "置数法（置位法，同步预置）",
        GREEN,
        [
            "触发：下一个时钟上升沿才生效",
            "过渡态：无毛刺，输出干净",
            "起点：任意，由 $D_3D_2D_1D_0$ 设定",
            "连线：$\\overline{LD}=\\overline{Q_2}$（五进制例）",
        ],
        "0100", "等时钟沿", "同步：无毛刺，起点灵活",
    )
    return save(fig, "3.6", "reset-vs-load-method", output_dir)


def _shift_register_modes(output_dir: Path | None) -> Path:
    """6.2 移位寄存器 4 种工作模式：SISO / SIPO / PISO / PIPO 并排。"""
    fig, axes = panel_grid(4, ncols=2, width=4.8, height=2.6)

    def panel(ax, title, in_parallel, out_parallel):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5)
        ax.axis("off")
        ax.set_title(title, fontsize=10.5)
        ax.add_patch(plt_rect(3.0, 1.6, 4.0, 1.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.6))
        ax.text(5.0, 2.5, "n 位移位寄存器", ha="center", va="center", fontsize=9.5)
        if in_parallel:
            ys = [3.1, 2.7, 2.3, 1.9]
            for i, y in enumerate(ys):
                ax.annotate("", xy=(3.0, y), xytext=(1.2, y),
                            arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
                ax.text(1.05, y, "$D_%d$" % i, ha="right", va="center", fontsize=9, color=SECONDARY)
            ax.text(1.9, 3.65, "并行输入", ha="center", fontsize=8.5, color=SECONDARY)
        else:
            ax.annotate("", xy=(3.0, 2.5), xytext=(1.2, 2.5),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
            ax.text(1.05, 2.5, "Din", ha="right", va="center", fontsize=9.5, color=SECONDARY)
            ax.text(2.0, 3.0, "串行输入", ha="center", fontsize=8.5, color=SECONDARY)
        if out_parallel:
            ys = [3.1, 2.7, 2.3, 1.9]
            for i, y in enumerate(ys):
                ax.annotate("", xy=(8.8, y), xytext=(7.0, y),
                            arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.4))
                ax.text(8.95, y, "$Q_%d$" % i, ha="left", va="center", fontsize=9, color=ACCENT)
            ax.text(8.0, 3.65, "并行输出", ha="center", fontsize=8.5, color=ACCENT)
        else:
            ax.annotate("", xy=(8.8, 2.5), xytext=(7.0, 2.5),
                        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.6))
            ax.text(8.95, 2.5, "Dout", ha="left", va="center", fontsize=9.5, color=ACCENT)
            ax.text(7.9, 3.0, "串行输出", ha="center", fontsize=8.5, color=ACCENT)

    panel(axes[0], "串入串出（SISO）", False, False)
    panel(axes[1], "串入并出（SIPO）", False, True)
    panel(axes[2], "并入串出（PISO）", True, False)
    panel(axes[3], "并入并出（PIPO）", True, True)
    return save(fig, "3.6", "shift-register-modes", output_dir)


def _siso_shift_timing(output_dir: Path | None) -> Path:
    """6.3 4 位 SISO：数据 1011 先送最低位（1,1,0,1），逐拍右移。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.0)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 5, "period": 1.0},
        {"name": "Din", "kind": "bits", "t0": 0, "dt": 1, "seq": "1101", "color": ORANGE},
        {"name": "$Q_3$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 1), (1.5, 2.5, 1), (2.5, 3.5, 0), (3.5, 5, 1)]},
        {"name": "$Q_2$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 1), (2.5, 3.5, 1), (3.5, 5, 0)]},
        {"name": "$Q_1$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 0), (2.5, 3.5, 1), (3.5, 5, 1)]},
        {"name": "$Q_0$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 0), (2.5, 3.5, 0), (3.5, 5, 1)]},
    ]
    timing(
        ax, rows, t_max=5,
        phases=[(0.5, 1.5, "1000"), (1.5, 2.5, "1100"), (2.5, 3.5, "0110"), (3.5, 4.5, "1011")],
    )
    ax.set_title("4 位 SISO：串行送入 1011（先送最低位 1,1,0,1），每拍右移一位", fontsize=10.5)
    ax.set_xlabel("时间（时钟周期）")
    return save(fig, "3.6", "siso-shift-timing", output_dir)


def _sipo_parallel_timing(output_dir: Path | None) -> Path:
    """6.4 4 位 SIPO：串行移入 1011，使能后并行读出全部 4 位。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.4)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 5, "period": 1.0},
        {"name": "Din", "kind": "bits", "t0": 0, "dt": 1, "seq": "1101", "color": ORANGE},
        {"name": "$Q_3$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 1), (1.5, 2.5, 1), (2.5, 3.5, 0), (3.5, 5, 1)]},
        {"name": "$Q_2$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 1), (2.5, 3.5, 1), (3.5, 5, 0)]},
        {"name": "$Q_1$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 0), (2.5, 3.5, 1), (3.5, 5, 1)]},
        {"name": "$Q_0$", "kind": "levels",
         "levels": [(0, 0.5, 0), (0.5, 1.5, 0), (1.5, 2.5, 0), (2.5, 3.5, 0), (3.5, 5, 1)]},
        {"name": "输出使能", "kind": "levels",
         "levels": [(0, 4.0, 0), (4.0, 5.0, 1)], "color": GREEN},
    ]
    timing(
        ax, rows, t_max=5,
        phases=[(0, 4.0, "串行移入 4 位"), (4.0, 5.0, "并行输出 1011")],
    )
    ax.set_title("4 位 SIPO：串行移入 1011，输出使能后 4 位同时并行读出", fontsize=10.5)
    ax.set_xlabel("时间（时钟周期）")
    return save(fig, "3.6", "sipo-parallel-timing", output_dir)


def _timing_budget_example(output_dir: Path | None) -> Path:
    """算一遍：0.3 + 0.8 + 0.4 = 1.5 ns，f_max 约 667 MHz；保持裕量 1.1 - 0.15 = 0.95 ns。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)

    # 左：两条约束的堆叠条
    ax1.set_xlim(-0.05, 1.85)
    ax1.set_ylim(-0.35, 2.35)
    setup = [(0.0, 0.3, "0.3", PRIMARY), (0.3, 1.1, "0.8", SECONDARY), (1.1, 1.5, "0.4", ACCENT)]
    for x0, x1, val, c in setup:
        ax1.add_patch(plt_rect(x0, 1.35, x1 - x0, 0.45, facecolor=c, edgecolor="white", lw=0.8, alpha=0.85))
        ax1.text((x0 + x1) / 2, 1.575, val, ha="center", va="center", fontsize=9,
                 color="white" if c != ACCENT else "#0B3B2C")
    ax1.annotate("", xy=(0, 1.95), xytext=(1.5, 1.95),
                 arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax1.text(0.75, 2.06, "$T_{clk(min)}=1.5$ ns", ha="center", fontsize=9.5, color="#333333")

    hold = [(0.0, 0.3, PRIMARY), (0.3, 1.1, SECONDARY)]
    for x0, x1, c in hold:
        ax1.add_patch(plt_rect(x0, 0.35, x1 - x0, 0.45, facecolor=c, edgecolor="white", lw=0.8, alpha=0.85))
    ax1.add_patch(plt_rect(0.15, 0.35, 0.95, 0.45, facecolor=GREEN, edgecolor="none", alpha=0.55))
    ax1.plot([0.15, 0.15], [0.28, 0.87], color=ORANGE, lw=1.6)
    ax1.text(0.15, 0.98, "$T_{hold}=0.15$", ha="center", fontsize=9, color=ORANGE)
    ax1.text(0.63, 0.575, "裕量 0.95", ha="center", va="center", fontsize=9, color="#0B3B2C")
    ax1.text(1.12, 0.575, "$T_{cq}+T_{logic}=1.1$", ha="left", va="center", fontsize=9, color="#333333")
    ax1.set_yticks([1.575, 0.575], ["建立约束", "保持约束"])
    ax1.set_xlabel("时间 (ns)")
    ax1.set_title("建立预算 0.3+0.8+0.4=1.5 ns；保持 0.15 $\\leq$ 1.1 ns", fontsize=10)
    ax1.grid(True, axis="x", ls="--")
    ax1.text(0.72, -0.18, "$f_{max}=1/1.5\\,\\mathrm{ns}\\approx 667$ MHz", ha="center",
             fontsize=9.5, color="#333333")

    # 右：一条路径上的时间轴
    ax2.set_xlim(0, 1.8)
    ax2.set_ylim(0, 4.3)
    ax2.axis("off")
    ax2.set_title("同一周期内：出数 0.3，逻辑 0.8，站稳 0.4", fontsize=10)

    def lane(y, segments, color, label):
        xs, ys = [], []
        for t0, t1, lv in segments:
            xs += [t0, t1]
            ys += [y + lv * 0.32, y + lv * 0.32]
        # 画成阶梯：在每段起点跳变
        px, py = [], []
        prev = None
        for t0, t1, lv in segments:
            yy = y + lv * 0.32
            if prev is not None:
                px += [t0, t0]
                py += [prev, yy]
            else:
                px += [t0]
                py += [yy]
            px += [t1]
            py += [yy]
            prev = yy
        ax2.plot(px, py, color=color, lw=1.7)
        ax2.text(-0.06, y + 0.16, label, ha="right", va="center", fontsize=9.5, color=color)

    lane(3.3, [(0, 0.75, 1), (0.75, 1.5, 0), (1.5, 1.8, 1)], PRIMARY, "CLK")
    lane(2.25, [(0, 0.3, 0), (0.3, 1.8, 1)], SECONDARY, "$Q_1$")
    lane(1.2, [(0, 0.3, 0), (0.3, 1.1, 0), (1.1, 1.8, 1)], ACCENT, "$D_2$")
    ax2.axvline(0, color=GREY, ls="--", lw=1.0)
    ax2.axvline(1.5, color=GREY, ls="--", lw=1.0)
    ax2.axvspan(1.1, 1.5, color=ORANGE, alpha=0.16, lw=0)
    ax2.axvspan(0.3, 1.1, color=SKY, alpha=0.12, lw=0)
    ax2.annotate("", xy=(0.3, 1.62), xytext=(0, 1.62),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax2.text(0.15, 1.72, "0.3", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.annotate("", xy=(1.1, 1.62), xytext=(0.3, 1.62),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax2.text(0.7, 1.72, "0.8", ha="center", fontsize=8.5, color=SECONDARY)
    ax2.text(1.3, 1.88, "T_setup 0.4", ha="center", fontsize=8.5, color=ORANGE)
    ax2.text(0.72, 2.85, "数据传播中", ha="center", fontsize=8.5, color=SKY)
    ax2.text(0.75, 0.75, "0.3 ns 出数 + 0.8 ns 逻辑 = 1.1 ns 到达", ha="center", fontsize=8.8,
             color="#333333")
    ax2.text(0.75, 0.38, "再留 0.4 ns 建立时间，恰好 1.5 ns", ha="center", fontsize=8.8,
             color="#333333")
    ax2.set_xlabel("时间 (ns)")
    return save(fig, "3.6", "timing-budget-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 4.4), gridspec_kw={"width_ratios": [0.92, 1.25]}
    )
    _state_diagram(ax1)
    _counter_timing(ax2)
    fig.tight_layout()
    return [
        save_svg(fig, "3.6", "counter-state-timing", output_dir),
        _async_sync_delay(output_dir),
        _analysis_flow(output_dir),
        _jk_mod4_circuit(output_dir),
        _ring_counter_4bit(output_dir),
        _ring_vs_johnson(output_dir),
        _mod7_reset_circuit(output_dir),
        _mod7_reset_load_wave(output_dir),
        _reset_vs_load_method(output_dir),
        _shift_register_modes(output_dir),
        _siso_shift_timing(output_dir),
        _sipo_parallel_timing(output_dir),
        _timing_budget_example(output_dir),
    ]
