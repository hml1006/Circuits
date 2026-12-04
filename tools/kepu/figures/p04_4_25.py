"""4.25 形式验证模型检查：可达状态、坏状态与 BMC 展开反例。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.25"]


def _space_and_bmc(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

    fig, (ax_s, ax_b) = plt.subplots(
        1, 2, figsize=(10.6, 4.6), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.12}
    )

    # 左：状态空间与可达/坏状态
    ax_s.set_xlim(0, 5.2)
    ax_s.set_ylim(0, 4.8)
    ax_s.axis("off")
    ax_s.text(0.1, 4.65, "状态空间：从初态能走到哪里", fontsize=10.8,
              fontweight="bold", color="#333333", va="top")

    ax_s.add_patch(Circle((2.0, 2.55), 1.75, facecolor="#EAF2F8", edgecolor=PRIMARY,
                          linewidth=1.2, linestyle="dashed"))
    ax_s.text(2.0, 4.18, "可达状态 Reach(S0)", ha="center", va="center",
              fontsize=8.6, color=PRIMARY)

    nodes = [(1.5, 2.9), (2.4, 3.15), (2.75, 2.45), (2.2, 1.95), (1.35, 2.15)]
    for i, (x, y) in enumerate(nodes):
        ax_s.add_patch(Circle((x, y), 0.15, facecolor="#FFFFFF", edgecolor=PRIMARY, linewidth=1.2))
        ax_s.text(x, y, f"s{i}", ha="center", va="center", fontsize=7.5)
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)]:
        ax_s.add_patch(
            FancyArrowPatch(nodes[a], nodes[b], arrowstyle="-|>", mutation_scale=8,
                            color="#777777", linewidth=0.9,
                            shrinkA=9, shrinkB=9)
        )

    ax_s.add_patch(Circle((3.95, 1.45), 0.55, facecolor="#FBE3E0", edgecolor=SECONDARY,
                          linewidth=1.5))
    ax_s.text(3.95, 1.45, "Bad\n坏状态", ha="center", va="center", fontsize=8,
              color=SECONDARY)
    ax_s.add_patch(
        FancyArrowPatch((2.85, 1.9), (3.5, 1.6), arrowstyle="-|>", mutation_scale=9,
                        color=SECONDARY, linewidth=1.4)
    )
    ax_s.text(2.95, 0.75, "问题：Reach(S0) ∩ Bad 是否为空？", ha="center",
              fontsize=8.8, color=SECONDARY)

    # 右：BMC 展开
    ax_b.set_xlim(0, 6.6)
    ax_b.set_ylim(0, 4.8)
    ax_b.axis("off")
    ax_b.text(0.1, 4.65, "BMC：只展开前 k 拍找反例", fontsize=10.8,
              fontweight="bold", color="#333333", va="top")

    xs = [0.45, 1.5, 2.55, 3.6, 4.65]
    for i, x in enumerate(xs):
        ec = SECONDARY if i == 4 else PRIMARY
        fc = "#FBE3E0" if i == 4 else "#FFFFFF"
        ax_b.add_patch(
            FancyBboxPatch((x, 2.6), 0.78, 0.62, boxstyle="round,pad=0.02",
                           facecolor=fc, edgecolor=ec, linewidth=1.4)
        )
        ax_b.text(x + 0.39, 2.91, f"s{i}", ha="center", va="center", fontsize=8.5,
                  color=ec)
        if i < len(xs) - 1:
            ax_b.add_patch(
                FancyArrowPatch((x + 0.8, 2.91), (xs[i + 1] - 0.02, 2.91),
                                arrowstyle="-|>", mutation_scale=9,
                                color=SECONDARY if i == 3 else "#333333", linewidth=1.3)
            )

    ax_b.text(4.05, 3.55, "第 k 拍违反性质", ha="center", fontsize=8.3, color=SECONDARY)
    ax_b.text(0.45, 2.15, "I(s0)", fontsize=8, color=OKABE_ITO["grey"])
    ax_b.text(2.55, 2.12, "T(si, si+1)", fontsize=8, color=OKABE_ITO["grey"])

    ax_b.add_patch(
        FancyBboxPatch((0.35, 0.55), 3.75, 0.75, boxstyle="round,pad=0.03",
                       facecolor="#E8F5EE", edgecolor=ACCENT, linewidth=1.2)
    )
    ax_b.text(2.225, 0.925, "SAT？有解 → 这条路径就是最短反例\n无解 → k+1，再试更大边界",
              ha="center", va="center", fontsize=8.4)
    ax_b.add_patch(
        FancyArrowPatch((4.2, 2.55), (3.4, 1.35), arrowstyle="-|>", mutation_scale=9,
                        color=ACCENT, linewidth=1.1, linestyle="dashed")
    )
    ax_b.text(5.35, 0.95, "k 有上限：\n超过仍未找到\n只能报 Unknown",
              ha="center", va="center", fontsize=8, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.25", "model-check-bmc", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_space_and_bmc(output_dir)]
