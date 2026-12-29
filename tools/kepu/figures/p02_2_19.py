"""2.19 S 参数：二端口信号流图与回波损耗-驻波比曲线。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["2.19"]


def _flow(output_dir: Path | None) -> Path:
    dot = """
digraph sflow {
  rankdir=TB;
  graph [bgcolor="transparent", pad="0.25", nodesep="2.2", ranksep="1.2"];
  node [shape=circle, style=filled, fillcolor="#eaf2fb", color="#0072B2", fontsize=13, width=0.7];
  edge [color="#333333", fontsize=12];
  label="二端口 S 参数流图";
  labelloc="t";
  fontsize=15;

  a1 [label="a₁"];
  a2 [label="a₂"];
  b1 [label="b₁"];
  b2 [label="b₂"];

  { rank=same; a1; a2; }
  { rank=same; b1; b2; }

  a1 -> b1 [label="S₁₁"];
  a1 -> b2 [label="S₂₁"];
  a2 -> b1 [label="S₁₂"];
  a2 -> b2 [label="S₂₂"];
  b2 -> a2 [label="ΓL", style=dashed, color="#D55E00"];
}
"""
    return save_dot(dot, "2.19", "s-parameter-flow", output_dir)


def _return_loss(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    vswr = np.linspace(1.02, 10, 600)
    gamma = (vswr - 1) / (vswr + 1)
    rl = -20 * np.log10(gamma)

    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.fill_between(vswr, 10, 40, color=ACCENT, alpha=0.10)
    ax.semilogx(vswr, rl, color=PRIMARY)
    ax.axhline(10, color=SECONDARY, linestyle="--", linewidth=1.0)

    ax.plot([2], [9.54], "o", color=SECONDARY, markersize=6)
    ax.annotate(
        "VSWR=2\n$|S_{11}|=1/3$\nRL≈9.5 dB",
        xy=(2, 9.54),
        xytext=(2.5, 17),
        fontsize=8.5,
        color=SECONDARY,
        arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9),
    )
    ax.text(1.08, 30, "合格区：RL > 10 dB", fontsize=9, color=ACCENT)

    ax.set_xlim(1, 10)
    ax.set_ylim(0, 40)
    ax.set_xticks([1, 1.5, 2, 3, 5, 10])
    ax.set_xticklabels(["1", "1.5", "2", "3", "5", "10"])
    ax.set_xlabel("电压驻波比 VSWR")
    ax.set_ylabel("回波损耗 RL (dB)")
    ax.set_title("驻波比越大，回波损耗越小，反射越严重")
    ax.grid(True, which="both", linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.19", "s-return-loss", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.19）：S 参数测量、换算与放大器应用
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, panel_grid, save


def _two_port_params(output_dir: Path | None) -> Path:
    """Z / Y / ABCD 三种参数的测量条件与高频寄生失效示意。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(3, width=3.4, height=3.2)

    def frame(ax, title):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.4)
        ax.axis("off")
        ax.add_patch(mp.Rectangle((3.4, 2.4), 3.2, 1.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(5.0, 3.3, "二端口\n网络", ha="center", va="center", fontsize=10)
        ax.plot([0.7, 3.4], [3.3, 3.3], color="#333333", lw=1.2)
        ax.plot([6.6, 9.3], [3.3, 3.3], color="#333333", lw=1.2)
        ax.plot([0.7], [3.3], "o", color="#333333", ms=4)
        ax.text(0.6, 3.8, "端口 1", fontsize=8.5, ha="left")
        ax.text(9.4, 3.8, "端口 2", fontsize=8.5, ha="right")
        ax.text(5.0, 5.9, title, ha="center", fontsize=10.5)

    def ground(ax, x, y):
        ax.plot([x, x], [y, y - 0.35], color="#333333", lw=1.0)
        for k, half in enumerate((0.45, 0.3, 0.15)):
            yy = y - 0.35 - k * 0.15
            ax.plot([x - half, x + half], [yy, yy], color="#333333", lw=1.0)

    ax = axes[0]
    frame(ax, "Z 参数：端口 2 开路")
    ax.plot([8.9], [3.3], "o", mfc="white", mec="#333333", ms=6)
    ax.plot([8.9, 8.9], [3.3, 2.85], ls="--", color=ORANGE, lw=1.2)
    ax.plot([8.45, 9.35], [2.85, 2.85], color=ORANGE, lw=1.6)
    ax.plot([8.45, 9.35], [2.55, 2.55], color=ORANGE, lw=1.6)
    ax.plot([8.9, 8.9], [2.55, 2.2], ls="--", color=ORANGE, lw=1.2)
    ground(ax, 8.9, 2.2)
    ax.text(7.05, 1.55, "$C_p$ 寄生电容\n把开路旁路", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(5.0, 0.65, "$I_2=0$ 才测得出 $Z$\n高频下开路不真开路", ha="center", fontsize=8.5, color="#444444")

    ax = axes[1]
    frame(ax, "Y 参数：端口 2 短路")
    ax.plot([8.9, 8.9], [3.3, 2.9], color="#333333", lw=1.2)
    ax.plot([8.9, 8.6, 9.2, 8.6, 9.2, 8.6, 9.2, 8.9], [2.9, 2.72, 2.54, 2.36, 2.18, 2.0, 1.82, 1.64],
            color=ORANGE, lw=1.4)
    ax.plot([8.9, 8.9], [1.64, 1.3], color="#333333", lw=1.2)
    ground(ax, 8.9, 1.3)
    ax.text(7.0, 1.55, "$L_s$ 寄生电感\n挡住短路", ha="center", fontsize=8.5, color=ORANGE)
    ax.text(5.0, 0.65, "$V_2=0$ 才测得出 $Y$\n高频下短路不理想", ha="center", fontsize=8.5, color="#444444")

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.add_patch(mp.Rectangle((0.9, 2.6), 2.8, 1.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax.text(2.3, 3.4, "网络 A", ha="center", va="center", fontsize=10)
    ax.add_patch(mp.Rectangle((6.3, 2.6), 2.8, 1.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax.text(7.7, 3.4, "网络 B", ha="center", va="center", fontsize=10)
    ax.annotate("", xy=(6.25, 3.4), xytext=(3.75, 3.4),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax.text(5.0, 3.75, "$[A][B]$", ha="center", fontsize=9.5)
    ax.plot([0.3, 0.9], [3.4, 3.4], color="#333333", lw=1.2)
    ax.plot([9.1, 9.7], [3.4, 3.4], color="#333333", lw=1.2)
    ax.text(5.0, 5.9, "ABCD 参数：级联", ha="center", fontsize=10.5)
    ax.text(5.0, 1.55, "两级级联，矩阵直接相乘", ha="center", fontsize=8.5, color="#444444")
    ax.text(5.0, 0.65, "端口条件仍靠开路/短路\n高频下同样不准", ha="center", fontsize=8.5, color="#444444")
    return save(fig, "2.19", "s-two-port-params", output_dir)


def _incident_reflect(output_dir: Path | None) -> Path:
    """端口入射/反射波分解与源-网络-负载间的往返反射。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(-0.3, 6.2)
    ax1.axis("off")
    ax1.add_patch(mp.Rectangle((5.0, 1.8), 4.4, 2.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(7.2, 3.1, "网络\n（S 矩阵）", ha="center", va="center", fontsize=10)
    ax1.plot([0.4, 5.0], [3.1, 3.1], color="#333333", lw=1.4)
    ax1.plot([5.0, 5.0], [1.4, 4.8], ls=":", color=GREY, lw=1.0)
    ax1.annotate("", xy=(4.6, 3.85), xytext=(1.0, 3.85),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax1.text(2.6, 4.2, "$a_1$ 入射", color=PRIMARY, fontsize=10, ha="center")
    ax1.annotate("", xy=(1.0, 2.35), xytext=(4.6, 2.35),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.text(2.6, 1.85, "$b_1$ 反射", color=SECONDARY, fontsize=10, ha="center")
    ax1.text(5.2, 5.55, "$V_1 = V_1^+ + V_1^-$", fontsize=11, ha="center")
    ax1.text(5.0, 1.0, "$a_1=\\frac{V_1^+}{\\sqrt{Z_0}},\\quad b_1=\\frac{V_1^-}{\\sqrt{Z_0}}$",
             ha="center", fontsize=10.5)
    ax1.text(5.0, 0.15, "$|a_1|^2$ 是入射功率，$|b_1|^2$ 是反射功率",
             ha="center", fontsize=8.5, color="#444444")
    ax1.set_title("端口上：波分成进网络与出网络两股", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(-0.3, 6.2)
    ax2.axis("off")
    ax2.add_patch(mp.Circle((1.0, 3.2), 0.55, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(1.0, 3.2, "源", ha="center", va="center", fontsize=9.5)
    ax2.text(1.0, 2.35, "$Z_s=Z_0$", ha="center", fontsize=9, color=ORANGE)
    ax2.add_patch(mp.Rectangle((3.7, 2.1), 2.6, 2.0, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax2.text(5.0, 3.1, "网络\n（S 矩阵）", ha="center", va="center", fontsize=9.5)
    ax2.add_patch(mp.Rectangle((8.7, 2.5), 1.1, 1.4, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(9.25, 3.2, "负载\n$Z_L$", ha="center", va="center", fontsize=8.5)
    ax2.plot([1.55, 3.7], [3.2, 3.2], color="#333333", lw=1.0)
    ax2.plot([6.3, 8.7], [3.2, 3.2], color="#333333", lw=1.0)
    ax2.annotate("", xy=(3.55, 3.85), xytext=(1.75, 3.85),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax2.text(2.65, 4.18, "$a_1$", color=PRIMARY, fontsize=10, ha="center")
    ax2.annotate("", xy=(1.75, 2.6), xytext=(3.55, 2.6),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax2.text(2.65, 2.2, "$b_1$", color=SECONDARY, fontsize=10, ha="center")
    ax2.annotate("", xy=(8.55, 3.85), xytext=(6.45, 3.85),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax2.text(7.5, 4.18, "$a_2$", color=PRIMARY, fontsize=10, ha="center")
    ax2.annotate("", xy=(6.45, 2.6), xytext=(8.55, 2.6),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax2.text(7.5, 2.2, "$b_2$", color=SECONDARY, fontsize=10, ha="center")
    ax2.annotate("", xy=(3.55, 4.75), xytext=(1.75, 4.75),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4, ls="--"))
    ax2.text(2.65, 5.08, "$a_1'$（仅当 $Z_s \\neq Z_0$）", color="#666666", fontsize=8.5, ha="center")
    ax2.text(5.0, 1.35, "源匹配 $Z_s=Z_0$：$b_1$ 被源吸收，不再弹回",
             ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(5.0, 0.55, "负载反射的 $b_2$ 在 $a_2=0$ 时被匹配负载吸收",
             ha="center", fontsize=8.5, color="#444444")
    ax2.set_title("源—网络—负载：匹配源没有二次反射", fontsize=10)
    return save(fig, "2.19", "s-incident-reflect", output_dir)


def _s_measure(output_dir: Path | None) -> Path:
    """四种测量设置：端口激励、另一端接匹配负载。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(4, ncols=2, width=4.3, height=2.9)

    def base(ax, title, note):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.2)
        ax.axis("off")
        ax.add_patch(mp.Rectangle((3.7, 1.8), 2.6, 1.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
        ax.text(5.0, 2.65, "二端口\n网络", ha="center", va="center", fontsize=9.5)
        ax.plot([0.8, 3.7], [2.65, 2.65], color="#333333", lw=1.2)
        ax.plot([6.3, 9.2], [2.65, 2.65], color="#333333", lw=1.2)
        ax.text(5.0, 4.8, title, ha="center", fontsize=9.5)
        ax.text(5.0, 0.3, note, ha="center", fontsize=8.5, color="#444444")

    def matched(ax, side):
        x = 0.8 if side == "left" else 9.2
        ax.plot([x, x], [2.65, 2.0], color="#333333", lw=1.2)
        ax.add_patch(mp.Rectangle((x - 0.25, 1.3), 0.5, 0.7, facecolor="white", edgecolor=PRIMARY, lw=1.1))
        ax.text(x, 1.0, "$Z_0$", ha="center", fontsize=8.5, color=PRIMARY)
        ax.plot([x, x], [1.3, 0.95], color="#333333", lw=1.0)
        ax.text(x + (0.45 if side == "left" else -0.45), 1.65, "匹配", fontsize=8, color=PRIMARY,
                ha="left" if side == "left" else "right")

    ax = axes[0]
    base(ax, "$S_{11}=b_1/a_1$（$a_2=0$）", "端口 2 接匹配负载：看输入反射")
    matched(ax, "right")
    ax.annotate("", xy=(3.5, 3.1), xytext=(1.3, 3.1),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(2.4, 3.35, "$a_1$", color=PRIMARY, fontsize=10, ha="center")
    ax.annotate("", xy=(1.3, 2.15), xytext=(3.5, 2.15),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(2.4, 1.75, "$b_1$", color=SECONDARY, fontsize=10, ha="center")

    ax = axes[1]
    base(ax, "$S_{21}=b_2/a_1$（$a_2=0$）", "端口 2 接匹配负载：看正向传输")
    matched(ax, "right")
    ax.annotate("", xy=(3.5, 3.1), xytext=(1.3, 3.1),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(2.4, 3.35, "$a_1$", color=PRIMARY, fontsize=10, ha="center")
    ax.annotate("", xy=(8.9, 2.65), xytext=(6.5, 2.65),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(7.7, 2.95, "$b_2$", color=SECONDARY, fontsize=10, ha="center")

    ax = axes[2]
    base(ax, "$S_{22}=b_2/a_2$（$a_1=0$）", "端口 1 接匹配负载：看输出反射")
    matched(ax, "left")
    ax.annotate("", xy=(6.5, 3.1), xytext=(8.7, 3.1),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(7.6, 3.35, "$a_2$", color=PRIMARY, fontsize=10, ha="center")
    ax.annotate("", xy=(8.7, 2.15), xytext=(6.5, 2.15),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(7.6, 1.75, "$b_2$", color=SECONDARY, fontsize=10, ha="center")

    ax = axes[3]
    base(ax, "$S_{12}=b_1/a_2$（$a_1=0$）", "端口 1 接匹配负载：看反向传输")
    matched(ax, "left")
    ax.annotate("", xy=(6.5, 3.1), xytext=(8.7, 3.1),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax.text(7.6, 3.35, "$a_2$", color=PRIMARY, fontsize=10, ha="center")
    ax.annotate("", xy=(1.1, 2.65), xytext=(3.5, 2.65),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax.text(2.3, 2.95, "$b_1$", color=SECONDARY, fontsize=10, ha="center")
    return save(fig, "2.19", "s-param-measure", output_dir)


def _zin_multireflect(output_dir: Path | None) -> Path:
    """Γin 的多重反射信号流：直射 S11 与往返回路 S12S21ΓL/(1-S22ΓL)。"""
    import matplotlib.patches as mp

    fig, (ax,) = panel_grid(1, width=7.2, height=4.2)
    ax.set_xlim(-0.4, 11.0)
    ax.set_ylim(0.3, 5.0)
    ax.axis("off")
    nodes = {"a1": (0.9, 4.1), "b1": (5.0, 4.1), "a2": (0.9, 2.0), "b2": (5.0, 2.0)}
    labels = {"a1": "$a_1$", "b1": "$b_1$", "a2": "$a_2$", "b2": "$b_2$"}
    for key, (x, y) in nodes.items():
        ax.add_patch(mp.Circle((x, y), 0.36, facecolor="#EAF2FB", edgecolor=PRIMARY, lw=1.2))
        ax.text(x, y, labels[key], ha="center", va="center", fontsize=11)
    ax.annotate("", xy=(4.6, 4.1), xytext=(1.3, 4.1),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
    ax.text(2.95, 4.42, "$S_{11}$（直接反射）", ha="center", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(4.7, 2.25), xytext=(1.2, 3.85),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6,
                                connectionstyle="arc3,rad=-0.12"))
    ax.text(1.85, 3.25, "$S_{21}$", fontsize=9.5, color=PRIMARY)
    ax.annotate("", xy=(1.3, 2.0), xytext=(4.6, 2.0),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
    ax.text(2.95, 1.62, "$\\Gamma_L$（负载反射）", ha="center", fontsize=9.5, color=ORANGE)
    ax.annotate("", xy=(4.6, 1.85), xytext=(1.3, 1.85),
                arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.6,
                                connectionstyle="arc3,rad=-0.35"))
    ax.text(2.95, 1.05, "$S_{22}$（多绕一圈再乘一次）", ha="center", fontsize=9.5, color=PURPLE)
    ax.annotate("", xy=(4.65, 3.85), xytext=(1.2, 2.25),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6,
                                connectionstyle="arc3,rad=-0.12"))
    ax.text(4.15, 3.3, "$S_{12}$", fontsize=9.5, color=PRIMARY)
    ax.text(7.9, 4.25, "$\\Gamma_{in}=S_{11}+\\frac{S_{12}S_{21}\\Gamma_L}{1-S_{22}\\Gamma_L}$",
            ha="center", fontsize=12)
    ax.text(7.9, 3.05, "分母展开：", ha="center", fontsize=9, color="#333333")
    ax.text(7.9, 2.55, "$1+S_{22}\\Gamma_L+(S_{22}\\Gamma_L)^2+\\cdots$",
            ha="center", fontsize=10)
    ax.text(7.9, 1.65, "每在端口 2 多往返一次\n就多乘一个 $S_{22}\\Gamma_L$",
            ha="center", fontsize=9, color="#444444")
    ax.text(7.9, 0.75, "端口 2 匹配（$\\Gamma_L=0$）时只剩 $S_{11}$",
            ha="center", fontsize=9, color=PRIMARY)
    ax.set_title("输入反射系数：直接反射 + 来回反射的无穷级数", fontsize=10)
    return save(fig, "2.19", "s-zin-multireflect", output_dir)


def _z_to_s(output_dir: Path | None) -> Path:
    """Z 参数到 S 参数的换算，以及串联阻抗 Z 的算例曲线。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6, width_ratios=[1.0, 1.15])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.add_patch(mp.Rectangle((0.2, 3.7), 3.4, 1.2, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(1.9, 4.3, "Z 参数（开路测）", ha="center", va="center", fontsize=8.5)
    ax1.annotate("", xy=(5.95, 4.3), xytext=(3.65, 4.3),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax1.text(4.8, 4.62, "换算", ha="center", fontsize=9, color="#333333")
    ax1.add_patch(mp.Rectangle((6.0, 3.7), 3.8, 1.2, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(7.9, 4.3, "S 参数（匹配参考）", ha="center", va="center", fontsize=8.5)
    ax1.text(5.0, 2.85, "$\\Delta Z=(Z_{11}+Z_0)(Z_{22}+Z_0)-Z_{12}Z_{21}$",
             ha="center", fontsize=9.5)
    ax1.plot([0.6, 2.6], [1.5, 1.5], color="#333333", lw=1.4)
    ax1.add_patch(mp.Rectangle((2.6, 1.2), 1.8, 0.6, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(3.5, 1.5, "$Z$", ha="center", va="center", fontsize=10)
    ax1.plot([4.4, 6.4], [1.5, 1.5], color="#333333", lw=1.4)
    ax1.plot([0.6], [1.5], "o", color="#333333", ms=4)
    ax1.plot([6.4], [1.5], "o", color="#333333", ms=4)
    ax1.text(0.7, 1.85, "端口 1", fontsize=8.5)
    ax1.text(6.3, 1.85, "端口 2", fontsize=8.5, ha="right")
    ax1.text(5.0, 0.65, "串联阻抗例子：$Z_{11}=Z_{22}=Z_{12}=Z_{21}=Z$",
             ha="center", fontsize=9, color="#444444")
    ax1.set_title("两套参数描述同一个网络", fontsize=10)

    z = np.linspace(0.05, 4.0, 400)
    s11 = 1.0 / (1.0 + 2.0 * z)
    s21 = 2.0 * z / (1.0 + 2.0 * z)
    ax2.plot(z, s11, color=SECONDARY, lw=1.8, label="$|S_{11}|$（反射）")
    ax2.plot(z, s21, color=PRIMARY, lw=1.8, label="$|S_{21}|$（传输）")
    ax2.plot([1.0], [1.0 / 3.0], "o", color=SECONDARY, ms=6)
    ax2.plot([1.0], [2.0 / 3.0], "o", color=PRIMARY, ms=6)
    ax2.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.annotate("$Z=Z_0$ 时\n$|S_{11}|=1/3$，$|S_{21}|=2/3$", xy=(1.0, 0.5), xytext=(2.1, 0.02),
                 fontsize=8, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("归一化阻抗 $Z/Z_0$")
    ax2.set_ylabel("S 参数幅度")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="center right", fontsize=8.5)
    ax2.set_title("串联阻抗 Z：Z 越大越接近直通", fontsize=10)
    return save(fig, "2.19", "s-z-to-s", output_dir)


def _zin_from_s11(output_dir: Path | None) -> Path:
    """端口 2 匹配时，S11 与输入阻抗的一一对应。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6)

    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    pts = [(0.0, "$S_{11}=0$：$Z_{in}=Z_0$", (0.55, -0.45), PRIMARY),
           (1.0 / 3.0, "$S_{11}=1/3$：$Z_{in}=2Z_0$", (0.50, 0.62), SECONDARY),
           (-1.0 / 3.0, "$S_{11}=-1/3$：$Z_{in}=0.5Z_0$", (-0.65, -0.85), ACCENT)]
    for x, txt, txt_xy, c in pts:
        ax1.plot([x], [0], "o", color=c, ms=6)
        ax1.annotate(txt, xy=(x, 0), xytext=txt_xy, fontsize=8.5, color=c, ha="center",
                     arrowprops=dict(arrowstyle="->", color=c, lw=0.9))
    ax1.set_xlim(-1.25, 1.35)
    ax1.set_ylim(-1.15, 1.15)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel("$\\Gamma$ 实部")
    ax1.set_ylabel("$\\Gamma$ 虚部")
    ax1.set_title("单位圆内一个点就是一个输入阻抗", fontsize=10)

    g = np.linspace(-0.6, 0.6, 400)
    ax2.plot(g, (1 + g) / (1 - g), color=PRIMARY, lw=1.8)
    for x, y, txt, c, off in ((0.0, 1.0, "$S_{11}=0$", PRIMARY, (10, -18)),
                              (1 / 3, 2.0, "$S_{11}=1/3$", SECONDARY, (12, 8)),
                              (-1 / 3, 0.5, "$S_{11}=-1/3$", ACCENT, (-12, 12))):
        ax2.plot([x], [y], "o", color=c, ms=6)
        ax2.annotate(txt, xy=(x, y), xytext=off, textcoords="offset points", fontsize=8.5, color=c)
    ax2.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.text(-0.58, 1.08, "$Z_{in}=Z_0$", fontsize=8.5, color="#555555")
    ax2.set_xlim(-0.65, 0.65)
    ax2.set_ylim(0, 4)
    ax2.set_xlabel("$S_{11}$（实数情形）")
    ax2.set_ylabel("$Z_{in}/Z_0$")
    ax2.grid(True, ls="--")
    ax2.set_title("$Z_{in}=Z_0(1+S_{11})/(1-S_{11})$", fontsize=10)
    return save(fig, "2.19", "s-zin-from-s11", output_dir)


def _rl_power(output_dir: Path | None) -> Path:
    """回波损耗与反射功率占比：|S11|=1/3 对应 9.5 dB、约 11% 反射。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)

    g = np.logspace(-2, 0, 400)
    rl = -20 * np.log10(g)
    ax1.semilogx(g, rl, color=PRIMARY, lw=1.8)
    ax1.axhline(10, color=SECONDARY, ls="--", lw=1.0)
    ax1.text(0.012, 11.2, "工程合格线 10 dB", fontsize=8.5, color=SECONDARY)
    ax1.plot([1 / 3], [9.54], "o", color=SECONDARY, ms=6)
    ax1.annotate("$|S_{11}|=1/3$\nRL 约 9.5 dB", xy=(1 / 3, 9.54), xytext=(0.42, 16),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.plot([0.1], [20], "o", color=ACCENT, ms=6)
    ax1.annotate("$|S_{11}|=0.1$\nRL = 20 dB", xy=(0.1, 20), xytext=(0.011, 15.5),
                 fontsize=8.5, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    from matplotlib.ticker import NullFormatter

    ax1.set_xlim(0.01, 1)
    ax1.set_ylim(0, 42)
    ax1.set_xticks([0.01, 0.03, 0.1, 0.3, 1.0])
    ax1.set_xticklabels(["0.01", "0.03", "0.1", "0.3", "1"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("反射系数幅度 $|S_{11}|$（对数刻度）")
    ax1.set_ylabel("回波损耗 RL (dB)")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("反射越小，回波损耗越大", fontsize=10)

    labels = ["$|S_{11}|=0.1$", "$|S_{11}|=1/3$", "$|S_{11}|=0.5$", "$|S_{11}|=1$"]
    vals = [0.1**2, (1 / 3) ** 2, 0.5**2, 1.0]
    ypos = np.arange(len(vals))[::-1]
    for y, v, lab in zip(ypos, vals, labels):
        ax2.barh(y, v * 100, color=SECONDARY, alpha=0.75, height=0.55)
        ax2.barh(y, (1 - v) * 100, left=v * 100, color=ACCENT, alpha=0.35, height=0.55)
        ax2.text(v * 100 + 1.5, y, "%.0f%%" % (v * 100), va="center", fontsize=8.5, color=SECONDARY)
    ax2.set_yticks(ypos, labels)
    ax2.set_xlim(0, 118)
    ax2.set_xlabel("功率占比 (%)")
    ax2.set_title("反射功率（红）与其余功率（绿）", fontsize=10)
    ax2.grid(True, axis="x", ls="--")
    return save(fig, "2.19", "s-rl-power", output_dir)


def _insertion_loss(output_dir: Path | None) -> Path:
    """插入损耗：低通滤波器响应与衰减器 |S21| 对照。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)

    x = np.linspace(0.05, 4, 500)
    il = 1.0 + 10 * np.log10(1 + x**4)
    ax1.plot(x, il, color=PRIMARY, lw=1.8)
    ax1.axhline(1, color=GREY, ls=":", lw=1.0)
    ax1.text(2.6, 1.5, "通带约 1 dB", fontsize=8.5, color="#555555")
    ax1.plot([1], [1 + 10 * np.log10(2)], "o", color=SECONDARY, ms=6)
    ax1.annotate("截止处约 4 dB", xy=(1, 1 + 10 * np.log10(2)), xytext=(0.12, 11),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(0, 4)
    ax1.set_ylim(0, 26)
    ax1.set_xlabel("频率 $f/f_c$")
    ax1.set_ylabel("插入损耗 IL (dB)")
    ax1.grid(True, ls="--")
    ax1.set_title("低通滤波器：阻带损耗迅速增大", fontsize=10)

    names = ["理想无损", "3 dB 衰减", "6 dB 衰减"]
    mags = [1.0, 10 ** (-3 / 20), 0.5]
    ils = [-20 * np.log10(m) for m in mags]
    xs = np.arange(3)
    ax2.bar(xs, ils, color=[ACCENT, PRIMARY, SECONDARY], alpha=0.8, width=0.55)
    for xi, il_v, m in zip(xs, ils, mags):
        ax2.text(xi, il_v + 0.25, "%.1f dB\n$|S_{21}|$=%.3f" % (il_v, m), ha="center", fontsize=8.5)
    ax2.set_xticks(xs, names)
    ax2.set_ylim(0, 8.2)
    ax2.set_ylabel("插入损耗 IL (dB)")
    ax2.set_title("IL = -20 log $|S_{21}|$", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    return save(fig, "2.19", "s-insertion-loss", output_dir)


def _isolation(output_dir: Path | None) -> Path:
    """隔离度：反向泄漏路径与 dB 换算。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.5)
    ax1.axis("off")
    ax1.add_patch(mp.Rectangle((3.5, 1.55), 3.0, 1.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(5.0, 2.45, "放大器 / 开关", ha="center", va="center", fontsize=9.5)
    ax1.plot([0.8, 3.5], [2.45, 2.45], color="#333333", lw=1.2)
    ax1.plot([6.5, 9.2], [2.45, 2.45], color="#333333", lw=1.2)
    ax1.text(0.7, 2.75, "端口 1", fontsize=8.5)
    ax1.text(9.3, 2.75, "端口 2", fontsize=8.5, ha="right")
    ax1.annotate("", xy=(6.4, 3.85), xytext=(1.2, 3.85),
                 arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.4))
    ax1.text(3.8, 4.18, "$S_{21}$ 正向信号（大）", color=PRIMARY, fontsize=9, ha="center")
    ax1.annotate("", xy=(1.2, 1.05), xytext=(6.4, 1.05),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2, ls="--"))
    ax1.text(3.8, 0.6, "$S_{12}$ 反向泄漏（小）", color=SECONDARY, fontsize=9, ha="center")
    ax1.set_title("隔离度看反向漏过去的那一点信号", fontsize=10)

    g = np.logspace(-3, 0, 400)
    ax2.semilogx(g, -20 * np.log10(g), color=PRIMARY, lw=1.8)
    for v, c in ((0.1, SECONDARY), (0.01, ACCENT), (0.001, ORANGE)):
        ax2.plot([v], [-20 * np.log10(v)], "o", color=c, ms=6)
        ax2.annotate("%d dB" % round(-20 * np.log10(v)), xy=(v, -20 * np.log10(v)),
                     xytext=(8, 8), textcoords="offset points", fontsize=8.5, color=c)
    ax2.text(0.0012, 12, "40 dB：只漏过 1%\n电压", fontsize=8.5, color=ACCENT)
    from matplotlib.ticker import NullFormatter

    ax2.set_xlim(0.001, 1)
    ax2.set_ylim(0, 75)
    ax2.set_xticks([0.001, 0.01, 0.1, 1.0])
    ax2.set_xticklabels(["0.001", "0.01", "0.1", "1"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("反向传输系数幅度 $|S_{12}|$（对数刻度）")
    ax2.set_ylabel("隔离度 (dB)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("泄漏越小，隔离度越大", fontsize=10)
    return save(fig, "2.19", "s-isolation", output_dir)


def _solt_cal(output_dir: Path | None) -> Path:
    """SOLT 校准标准：短路、开路、负载三个反射点与直通传输。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8)

    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    ax1.plot([1], [0], "o", color=PRIMARY, ms=7)
    ax1.text(1.0, 0.25, "开路 OPEN\n$\\Gamma=+1$", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.plot([-1], [0], "o", color=SECONDARY, ms=7)
    ax1.text(-1.0, 0.25, "短路 SHORT\n$\\Gamma=-1$", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.plot([0], [0], "o", color=ACCENT, ms=7)
    ax1.text(0.0, -0.55, "负载 LOAD\n$\\Gamma=0$", ha="center", fontsize=8.5, color=ACCENT)
    ax1.set_xlim(-1.55, 1.55)
    ax1.set_ylim(-1.25, 1.1)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel("$\\Gamma$ 实部")
    ax1.set_ylabel("$\\Gamma$ 虚部")
    ax1.set_title("反射标准：已知 $\\Gamma$ 的三个点", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.add_patch(mp.Rectangle((0.6, 3.2), 2.2, 1.2, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(1.7, 3.8, "端口 1", ha="center", va="center", fontsize=9)
    ax2.add_patch(mp.Rectangle((7.2, 3.2), 2.2, 1.2, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax2.text(8.3, 3.8, "端口 2", ha="center", va="center", fontsize=9)
    ax2.plot([2.8, 7.2], [3.8, 3.8], color=PRIMARY, lw=2.4)
    ax2.text(5.0, 4.15, "直通 THRU", ha="center", fontsize=9.5, color=PRIMARY)
    ax2.text(5.0, 2.35, "$S_{21}=1$，$S_{11}=S_{22}=0$", ha="center", fontsize=9.5)
    ax2.text(5.0, 1.05, "短路、开路、负载、直通四个已知标准\n足以列方程解出 VNA 的 12 项系统误差",
             ha="center", fontsize=8.5, color="#444444")
    ax2.set_title("传输标准：直通", fontsize=10)
    return save(fig, "2.19", "s-solt-cal", output_dir)


def _error_model(output_dir: Path | None) -> Path:
    """VNA 12 项误差模型：正向 6 项与反向 6 项信号流。"""
    import matplotlib.patches as mp

    fig, axes = panel_grid(2, ncols=1, width=8.6, height=2.35)

    def draw_row(ax, title, src_txt, dst_txt, terms, refl_txt, refl_dst, cross_txt, mirror):
        def X(x):
            return 10 - x if mirror else x

        ax.set_xlim(0, 10.4)
        ax.set_ylim(0, 3.35)
        ax.axis("off")
        ax.set_title(title, fontsize=9.5)
        y = 1.9
        ax.text(X(0.1), y, src_txt, ha="left" if not mirror else "right", va="center", fontsize=9)
        ax.text(X(9.2), y, dst_txt, ha="left" if not mirror else "right", va="center", fontsize=9)
        boxes = [(1.1, 2.0, terms[0]), (2.3, 3.2, terms[1]), (6.75, 7.65, terms[2]), (7.95, 8.85, terms[3])]
        for x0, x1, lab in boxes:
            xa, xb = sorted((X(x0), X(x1)))
            ax.add_patch(mp.Rectangle((xa, y - 0.3), xb - xa, 0.6,
                                      facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
            ax.text((xa + xb) / 2, y, lab, ha="center", va="center", fontsize=7.5)
        xa, xb = sorted((X(4.35), X(5.65)))
        ax.add_patch(mp.Rectangle((xa, y - 0.48), xb - xa, 0.96,
                                  facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
        ax.text((xa + xb) / 2, y, "被测件\nDUT", ha="center", va="center", fontsize=8.5)
        segs = [(0.75, 1.1), (2.0, 2.3), (3.2, 4.35), (5.65, 6.75), (7.65, 7.95), (8.85, 9.15)]
        for a, b in segs:
            ax.annotate("", xy=(X(b), y), xytext=(X(a), y),
                        arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.1))
        xa, xb = sorted((X(2.45), X(3.45)))
        ax.add_patch(mp.Rectangle((xa, 0.45), xb - xa, 0.6,
                                  facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax.text((xa + xb) / 2, 0.75, refl_txt, ha="center", va="center", fontsize=7.5)
        ax.annotate("", xy=(X(3.45), 0.78), xytext=(X(4.35), 1.42),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.0))
        ax.annotate("", xy=(X(1.85), 0.75), xytext=(X(2.45), 0.75),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.0))
        ax.text(X(1.75), 0.75, refl_dst, ha="right" if not mirror else "left", va="center", fontsize=9)
        ax.annotate("", xy=(X(8.6), 2.85), xytext=(X(1.3), 2.85),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0, ls="--"))
        ax.text(X(4.95), 3.12, cross_txt, ha="center", va="center", fontsize=8, color="#555555")

    draw_row(axes[0], "正向（端口 1 激励）：6 项误差 EDF / ESF / ERF / ELF / ETF / EXF",
             "源 1", "接收机 2",
             ["方向性\nEDF", "源匹配\nESF", "负载匹配\nELF", "传输跟踪\nETF"],
             "反射跟踪\nERF", "接收机 1", "串扰 EXF（虚线：不经网络直接漏过去）", False)
    draw_row(axes[1], "反向（端口 2 激励）：6 项误差 EDR / ESR / ERR / ELR / ETR / EXR",
             "源 2", "接收机 1",
             ["方向性\nEDR", "源匹配\nESR", "负载匹配\nELR", "传输跟踪\nETR"],
             "反射跟踪\nERR", "接收机 2", "串扰 EXR（虚线：不经网络直接漏过去）", True)
    return save(fig, "2.19", "s-error-model", output_dir)


def _stability_circle(output_dir: Path | None) -> Path:
    """输出稳定圆与单位圆：无条件稳定 vs 潜在不稳定。"""
    fig, axes = panel_grid(2, width=4.3, height=4.0)

    cases = [
        dict(s11=0.2, s22=0.2, s12=0.05, s21=3.0,
             title="无条件稳定：$K=3.1>1$，$|\\Delta|=0.11<1$",
             note="稳定圆整个在单位圆外，圆内都稳定",
             ann=("稳定圆在单位圆外", (2.58, 0.0), (0.85, -1.15))),
        dict(s11=0.4, s22=0.5, s12=0.2, s21=4.0,
             title="潜在不稳定：$K=0.59<1$（$|\\Delta|=0.6<1$）",
             note="稳定圆切进单位圆，红色区可能自激",
             ann=("潜在不稳定区", (0.55, 0.35), (-1.35, -1.05))),
    ]
    for ax, c in zip(axes, cases):
        s11, s22, s12, s21 = c["s11"], c["s22"], c["s12"], c["s21"]
        delta = s11 * s22 - s12 * s21
        den = abs(s22) ** 2 - abs(delta) ** 2
        c_l = (s22 - delta * s11) / den
        r_l = abs(s12 * s21) / abs(den)
        xg = np.linspace(-1.6, 3.0, 500)
        yg = np.linspace(-1.6, 1.6, 400)
        Xg, Yg = np.meshgrid(xg, yg)
        in_unit = Xg**2 + Yg**2 <= 1.0
        d = np.sqrt((Xg - c_l) ** 2 + Yg**2)
        origin_inside = abs(c_l) < r_l
        stable = (d <= r_l) if origin_inside else (d >= r_l)
        stable_in = in_unit & stable
        unstable_in = in_unit & (~stable)
        ax.contourf(Xg, Yg, stable_in.astype(float), levels=[0.5, 1.5], colors=["#E8F5EE"])
        if unstable_in.any():
            ax.contourf(Xg, Yg, unstable_in.astype(float), levels=[0.5, 1.5], colors=["#FBE3DC"])
        th = np.linspace(0, 2 * np.pi, 400)
        ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.4)
        ax.plot(c_l + r_l * np.cos(th), r_l * np.sin(th), color=SECONDARY, lw=1.7)
        ax.axhline(0, color=GREY, lw=0.7, ls=":")
        ax.axvline(0, color=GREY, lw=0.7, ls=":")
        ax.text(0.0, 1.08, "$|\\Gamma_L|=1$", ha="center", fontsize=8.5, color="#333333")
        ax.annotate(c["ann"][0], xy=c["ann"][1], xytext=c["ann"][2], fontsize=8.5,
                    color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
        ax.set_xlim(-1.6, 3.0)
        ax.set_ylim(-1.6, 1.6)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("$\\Gamma_L$ 实部")
        ax.set_ylabel("$\\Gamma_L$ 虚部")
        ax.set_title(c["title"] + "\n" + c["note"], fontsize=9)
        ax.text(-1.5, -1.45, "绿：稳定  红：可能振荡", fontsize=8, color="#444444")
    return save(fig, "2.19", "s-stability-circle", output_dir)


def _gain_circles(output_dir: Path | None) -> Path:
    """ΓS 平面上的等增益圆与等噪声圆：两个最优点不重合。"""
    fig, (ax,) = panel_grid(1, width=6.0, height=5.2)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3, label="单位圆 $|\\Gamma_S|=1$")
    ax.axhline(0, color=GREY, lw=0.7)
    ax.axvline(0, color=GREY, lw=0.7)

    s11 = 0.5
    for g in (0.25, 0.5, 0.75, 1.0, 1.2):
        den = 1 + g * s11**2
        c = g * s11 / den
        r = np.sqrt(1 - g * (1 - s11**2)) / den
        ax.plot(c + r * np.cos(th), r * np.sin(th), color=PRIMARY, lw=1.2)
    ax.plot([], [], color=PRIMARY, lw=1.4, label="等增益圆（越往里越大）")

    gamma_opt = 0.5 * np.exp(1j * np.deg2rad(40))
    fmin = 10 ** (1.0 / 10)
    rn = 0.2
    denom_f = abs(1 + gamma_opt) ** 2
    for nf_db in (1.2, 1.5, 2.0, 3.0):
        f_lin = 10 ** (nf_db / 10)
        n_val = (f_lin - fmin) * denom_f / (4 * rn)
        c = gamma_opt / (1 + n_val)
        r = np.sqrt(n_val * (1 + n_val - abs(gamma_opt) ** 2)) / (1 + n_val)
        ax.plot(c.real + r * np.cos(th), c.imag + r * np.sin(th), color=ORANGE, lw=1.2, ls="--")
    ax.plot([], [], color=ORANGE, lw=1.4, ls="--", label="等噪声圆（越往里越小）")

    ax.plot([0.5], [0], "o", color=PRIMARY, ms=7)
    ax.annotate("增益最大点\n$\\Gamma_S=S_{11}^*=0.5$", xy=(0.5, 0), xytext=(-0.95, -0.88),
                fontsize=8.5, color=PRIMARY, ha="left",
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.plot([gamma_opt.real], [gamma_opt.imag], "o", color=ORANGE, ms=7)
    ax.annotate("噪声最小点\n$\\Gamma_{opt}=0.5\\angle 40^\\circ$", xy=(gamma_opt.real, gamma_opt.imag),
                xytext=(-0.95, 0.80), fontsize=8.5, color=ORANGE, ha="left",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("", xy=(gamma_opt.real, gamma_opt.imag), xytext=(0.5, 0),
                arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.3, ls="--"))
    ax.annotate("两点不重合\n增益与噪声\n要折中", xy=(0.44, 0.16), xytext=(0.78, 0.95),
                fontsize=8.5, color=PURPLE, ha="left",
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax.set_xlim(-1.25, 1.6)
    ax.set_ylim(-1.25, 1.25)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("$\\Gamma_S$ 实部")
    ax.set_ylabel("$\\Gamma_S$ 虚部")
    ax.set_title("$\\Gamma_S$ 平面：等增益圆（蓝）与等噪声圆（橙）", fontsize=10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=8, frameon=False)
    return save(fig, "2.19", "s-gain-circles", output_dir)


def _noise_circles(output_dir: Path | None) -> Path:
    """等噪声圆与沿 Γopt 方向的噪声曲线。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.8)

    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(np.cos(th), np.sin(th), color="#333333", lw=1.3)
    ax1.axhline(0, color=GREY, lw=0.7)
    ax1.axvline(0, color=GREY, lw=0.7)
    gamma_opt = 0.5 * np.exp(1j * np.deg2rad(40))
    fmin = 10 ** (1.0 / 10)
    rn = 0.2
    denom_f = abs(1 + gamma_opt) ** 2
    labels = (("1.2 dB", 1.2, 140), ("1.5 dB", 1.5, 40), ("2.0 dB", 2.0, -40), ("3.0 dB", 3.0, 220))
    for txt, nf_db, ang in labels:
        f_lin = 10 ** (nf_db / 10)
        n_val = (f_lin - fmin) * denom_f / (4 * rn)
        c = gamma_opt / (1 + n_val)
        r = np.sqrt(n_val * (1 + n_val - abs(gamma_opt) ** 2)) / (1 + n_val)
        ax1.plot(c.real + r * np.cos(th), c.imag + r * np.sin(th), color=ORANGE, lw=1.3)
        pa = np.deg2rad(ang)
        px, py = c.real + r * np.cos(pa), c.imag + r * np.sin(pa)
        dx, dy = 10 * np.cos(pa), 10 * np.sin(pa)
        ax1.annotate("F=%s" % txt, xy=(px, py), xytext=(dx, dy), textcoords="offset points",
                     fontsize=8, color=ORANGE, ha="center",
                     arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.7))
    ax1.plot([gamma_opt.real], [gamma_opt.imag], "o", color=PRIMARY, ms=7)
    ax1.text(gamma_opt.real + 0.05, gamma_opt.imag - 0.18, "$\\Gamma_{opt}$", fontsize=9.5, color=PRIMARY)
    ax1.set_xlim(-1.15, 1.15)
    ax1.set_ylim(-1.15, 1.15)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel("$\\Gamma_S$ 实部")
    ax1.set_ylabel("$\\Gamma_S$ 虚部")
    ax1.set_title("等噪声圆：圆心沿 $\\Gamma_{opt}$ 方向", fontsize=10)

    u = gamma_opt / abs(gamma_opt)
    rmag = np.linspace(0, 0.95, 500)
    gs = rmag * u
    f_lin = fmin + (4 * rn / denom_f) * np.abs(gs - gamma_opt) ** 2 / (1 - rmag**2)
    ax2.plot(rmag, 10 * np.log10(f_lin), color=PRIMARY, lw=1.8)
    ax2.plot([0.5], [1.0], "o", color=SECONDARY, ms=6)
    ax2.annotate("$\\Gamma_S=\\Gamma_{opt}$\nF=1 dB", xy=(0.5, 1.0), xytext=(0.15, 1.9),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 0.97)
    ax2.set_ylim(0.8, 3.2)
    ax2.set_xlabel("$|\\Gamma_S|$（沿 $\\Gamma_{opt}$ 方向）")
    ax2.set_ylabel("噪声系数 NF (dB)")
    ax2.grid(True, ls="--")
    ax2.set_title("离开 $\\Gamma_{opt}$ 越远，噪声越大", fontsize=10)
    return save(fig, "2.19", "s-noise-circles", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _flow(output_dir),
        _return_loss(output_dir),
        _two_port_params(output_dir),
        _incident_reflect(output_dir),
        _s_measure(output_dir),
        _zin_multireflect(output_dir),
        _z_to_s(output_dir),
        _zin_from_s11(output_dir),
        _rl_power(output_dir),
        _insertion_loss(output_dir),
        _isolation(output_dir),
        _solt_cal(output_dir),
        _error_model(output_dir),
        _stability_circle(output_dir),
        _gain_circles(output_dir),
        _noise_circles(output_dir),
    ]
