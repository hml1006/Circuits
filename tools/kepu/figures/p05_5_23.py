"""5.23 MIMO 与 WLAN 基础：2×2 MIMO 信道与 MIMO-OFDM 资源网格。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.23"]


def _antenna(ax, x, y, label):
    ax.plot([x, x], [y - 0.55, y + 0.55], color=OKABE_ITO["black"], lw=2.0)
    ax.plot([x - 0.16, x, x + 0.16], [y + 0.42, y + 0.62, y + 0.42],
            color=OKABE_ITO["black"], lw=1.6)
    ax.text(x, y - 0.78, label, ha="center", va="top", fontsize=10)


def _mimo_channel(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")

    _antenna(ax, 1.5, 4.6, "$x_1$")
    _antenna(ax, 1.5, 2.2, "$x_2$")
    _antenna(ax, 8.5, 4.6, "$y_1$")
    _antenna(ax, 8.5, 2.2, "$y_2$")

    paths = [
        ((1.7, 4.6), (8.3, 4.6), PRIMARY, "$h_{11}$", 5.0, 4.9),
        ((1.7, 4.6), (8.3, 2.2), ACCENT, "$h_{12}$", 3.2, 3.75),
        ((1.7, 2.2), (8.3, 4.6), SECONDARY, "$h_{21}$", 3.2, 2.42),
        ((1.7, 2.2), (8.3, 2.2), OKABE_ITO["reddish_purple"], "$h_{22}$", 5.0, 1.72),
    ]
    for start, end, color, label, x_text, y_text in paths:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                     mutation_scale=10, color=color,
                                     linewidth=1.6, alpha=0.85,
                                     connectionstyle="arc3,rad=0.0"))
        ax.text(x_text, y_text, label, ha="center", va="center", fontsize=10,
                color=color,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    ax.text(1.5, 6.35, "发射天线", ha="center", fontsize=10)
    ax.text(8.5, 6.35, "接收天线", ha="center", fontsize=10)

    ax.text(5.0, 6.55, "$\\mathbf{y} = \\mathbf{H}\\,\\mathbf{x} + \\mathbf{n}$",
            ha="center", fontsize=15)
    ax.text(5.0, 0.95,
            "信道矩阵 H = [[h11, h12], [h21, h22]]；秩为 2 时可同时发两条空间流",
            ha="center", fontsize=10)
    ax.text(5.0, 0.30,
            "每条路径是独立的衰落系数：散射越丰富，四条路径越不相关、秩越高",
            ha="center", fontsize=8.8, color=OKABE_ITO["grey"])

    ax.set_title("2×2 MIMO：同一时频资源上并行发两路数据，靠信道矩阵分离",
                 fontsize=11.5)
    fig.tight_layout()
    return save_svg(fig, "5.23", "mimo-channel", output_dir)


def _mimo_ofdm_grid(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.4, 5.4))

    n_sub, n_sym = 12, 10
    for k in range(n_sub):
        for t in range(n_sym):
            is_pilot = (k % 4 == 0 and t % 3 == 0)
            face = "#FCE9B8" if is_pilot else "#DCEEF8"
            edge = SECONDARY if is_pilot else PRIMARY
            ax.add_patch(Rectangle((t, k), 0.92, 0.92, facecolor=face,
                                   edgecolor=edge, linewidth=0.7))

    ax.annotate("导频 RE：估计 $H_k$", xy=(6, 8), xytext=(7.4, 12.5),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("数据 RE：本子载波做\n2×2 MIMO 检测", xy=(3.4, 7.4),
                xytext=(2.4, 12.35), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.add_patch(Rectangle((-0.15, 6.85), 10.3, 1.2, fill=False,
                           edgecolor=SECONDARY, linewidth=1.8, linestyle="--"))
    ax.text(10.35, 7.45, "第 $k$ 个子载波\n$\\mathbf{y}_k=\\mathbf{H}_k\\mathbf{x}_k+\mathbf{n}_k$",
            fontsize=8.5, va="center", color=SECONDARY)

    ax.set_xlim(-0.2, 13.6)
    ax.set_ylim(-0.4, 13.4)
    ax.set_xlabel("OFDM 符号（时间）→")
    ax.set_ylabel("子载波（频率）→")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("MIMO-OFDM：频率选择性信道被切成多个平坦子载波，逐格做 MIMO",
                 fontsize=11)
    fig.text(0.5, 0.015,
             "每个 RE 只占一个子载波、一个符号；CP 吸收多径后，子载波内近似平坦衰落",
             ha="center", fontsize=8.6, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.23", "mimo-ofdm-grid", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _mimo_channel(output_dir),
        _mimo_ofdm_grid(output_dir),
    ]
