"""5.18 信道编码：Hamming(7,4) 校验覆盖与卷积码网格图。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.18"]


def _hamming_grid(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(-1.2, 9.6)
    ax.set_ylim(-0.2, 4.9)
    ax.axis("off")

    bits = [0, 1, 1, 0, 0, 1, 1]
    roles = ["$p_1$", "$p_2$", "$d_1$", "$p_4$", "$d_2$", "$d_3$", "$d_4$"]
    parity_pos = {1, 2, 4}

    for i, (bit, role) in enumerate(zip(bits, roles), start=1):
        x = i - 1
        is_parity = i in parity_pos
        ax.add_patch(
            Rectangle(
                (x, 2.9),
                0.9,
                0.8,
                facecolor="#FBE3D6" if is_parity else "#DCEEF8",
                edgecolor=SECONDARY if is_parity else PRIMARY,
                linewidth=1.3,
            )
        )
        ax.text(x + 0.45, 3.3, str(bit), ha="center", va="center",
                fontsize=11)
        ax.text(x + 0.45, 2.62, role, ha="center", va="center",
                fontsize=9.5)
        ax.text(x + 0.45, 4.15, f"位置 {i}", ha="center", va="center",
                fontsize=8, color=OKABE_ITO["grey"])

    groups = [
        (1, [1, 3, 5, 7], "$p_1$ 管 1,3,5,7"),
        (2, [2, 3, 6, 7], "$p_2$ 管 2,3,6,7"),
        (3, [4, 5, 6, 7], "$p_4$ 管 4,5,6,7"),
    ]
    y_rows = [1.85, 1.25, 0.65]
    for (row, positions, label), y in zip(groups, y_rows):
        ax.text(-0.15, y, label, ha="right", va="center", fontsize=9,
                color=OKABE_ITO["grey"])
        for pos in range(1, 8):
            x = pos - 1 + 0.45
            if pos in positions:
                ax.plot(x, y, "o", color=SECONDARY, markersize=7)
            else:
                ax.plot(x, y, "o", color="#e6e6e6", markersize=7)

    ax.text(4.5, 4.65, "Hamming(7,4)：信息 1011 → 码字 0110011",
            ha="center", fontsize=12)
    ax.text(4.5, 0.05, "每个校验位覆盖一组数据位；单比特出错时，"
                       "三个方程的“对/错”组合就是出错位置",
            ha="center", fontsize=9, color=PRIMARY)

    fig.tight_layout()
    return save_svg(fig, "5.18", "hamming-encode", output_dir)


def _trellis(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    ax.set_xlim(-1.0, 4.6)
    ax.set_ylim(-0.8, 3.9)
    ax.axis("off")

    # 状态 (a,b) 的编号为 2a+b，a 为较新的输入比特。
    states = [0, 1, 2, 3]
    labels = {0: "00", 1: "01", 2: "10", 3: "11"}

    def node_xy(t, idx):
        return t, idx

    edges = []
    for t in range(3):
        for idx in states:
            a, b = divmod(idx, 2)
            for u in (0, 1):
                nxt = 2 * u + a
                out1 = u ^ a ^ b
                out2 = u ^ b
                edges.append((t, idx, t + 1, nxt, u, f"{out1}{out2}"))

    for t, i, t2, j, u, out in edges:
        x0, y0 = node_xy(t, i)
        x1, y1 = node_xy(t2, j)
        ax.add_patch(
            FancyArrowPatch(
                (x0 + 0.07, y0),
                (x1 - 0.07, y1),
                arrowstyle="-|>",
                mutation_scale=7,
                color="#c8c8c8",
                linewidth=0.9,
                connectionstyle="arc3,rad=0.0",
            )
        )

    survivor = [(0, 0, 1, 2), (1, 2, 2, 1), (2, 1, 3, 2)]
    bits = ["11", "10", "00"]
    for (t, i, t2, j), lab in zip(survivor, bits):
        ax.add_patch(
            FancyArrowPatch(
                (t + 0.07, i),
                (t2 - 0.07, j),
                arrowstyle="-|>",
                mutation_scale=10,
                color=PRIMARY,
                linewidth=2.4,
            )
        )
        ax.text((t + t2) / 2, (i + j) / 2 + 0.16, lab, ha="center",
                fontsize=9, color=PRIMARY)

    for t in range(4):
        for idx in states:
            face = "#DCEEF8" if (t, idx) not in [(0, 0), (1, 2), (2, 1),
                                                 (3, 2)] else "#FBE3D6"
            ax.plot(t, idx, "o", markersize=11,
                    markerfacecolor=face,
                    markeredgecolor=PRIMARY, markeredgewidth=1.2,
                    zorder=4)
            if t == 0:
                ax.text(-0.22, idx, labels[idx], ha="right", va="center",
                        fontsize=9.5)

    ax.add_patch(
        FancyArrowPatch(
            (1.0, 0.0),
            (2.0, 0.0),
            arrowstyle="-|>",
            mutation_scale=8,
            color=SECONDARY,
            linewidth=1.2,
        )
    )
    ax.plot(1.5, 0.0, "x", color=SECONDARY, markersize=10, mew=2.2,
            zorder=5)
    ax.text(1.55, -0.32, "度量过大 → 丢弃", fontsize=8.8, color=SECONDARY)

    ax.text(2.0, 3.55, "卷积码网格图与维特比译码（示意）", ha="center",
            fontsize=12)
    ax.text(2.0, 3.18, "蓝线：每步保留的幸存路径；终点回溯得到最可能比特序列",
            ha="center", fontsize=9, color=PRIMARY)
    ax.set_xticks(range(4))
    ax.set_xticklabels(["$t_0$", "$t_1$", "$t_2$", "$t_3$"])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.tight_layout()
    return save_svg(fig, "5.18", "trellis-viterbi", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _hamming_grid(output_dir),
        _trellis(output_dir),
    ]
