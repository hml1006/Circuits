"""1.21 电路基本概念与定律：参考方向、KCL 与 KVL。"""

from pathlib import Path

from matplotlib.patches import Circle, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.21"]


def _reference_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(Rectangle((4.2, 2.8), 1.6, 2.4, fill=False, edgecolor=PRIMARY, lw=2.4))
    ax.plot([5.0, 5.0], [7.2, 5.2], color="black", lw=1.4)
    ax.plot([5.0, 5.0], [2.8, 1.4], color="black", lw=1.4)
    ax.annotate("", xy=(5.0, 6.2), xytext=(5.0, 7.0),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
    ax.text(5.25, 6.6, "$i$", color=SECONDARY, fontsize=13)

    ax.annotate("", xy=(7.0, 5.2), xytext=(7.0, 2.8),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8))
    ax.text(6.75, 5.35, "$+$", color=ACCENT, fontsize=14)
    ax.text(6.75, 2.5, "$-$", color=ACCENT, fontsize=14)
    ax.text(7.2, 4.0, "$u$", color=ACCENT, fontsize=13)

    ax.text(5.0, 0.7, "关联参考方向：电流从电压“+”端流入\n$P=ui>0$ 表示吸收功率",
            ha="center", fontsize=10)
    ax.set_title("（a）参考方向与功率符号", fontsize=11, pad=8)


def _kcl_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.add_patch(Circle((5.0, 4.2), 0.18, facecolor="black"))
    ax.annotate("", xy=(4.85, 4.2), xytext=(1.6, 4.2),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=(5.0, 4.4), xytext=(5.0, 7.0),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.0))
    ax.annotate("", xy=(8.4, 4.2), xytext=(5.15, 4.2),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.0))
    ax.text(2.6, 4.55, "$i_1$", color=PRIMARY, fontsize=12)
    ax.text(5.2, 6.2, "$i_2$", color=PRIMARY, fontsize=12)
    ax.text(7.4, 4.55, "$i_3$", color=SECONDARY, fontsize=12)

    ax.text(5.0, 1.6, "$i_1+i_2-i_3=0$\n流入之和 = 流出之和",
            ha="center", fontsize=11)
    ax.set_title("（b）KCL：节点电流代数和为零", fontsize=11, pad=8)


def _kvl_panel(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.plot([2.0, 2.0], [2.0, 6.0], color="black", lw=1.6)
    ax.plot([2.0, 4.0], [6.0, 6.0], color="black", lw=1.6)
    ax.plot([6.0, 8.0], [6.0, 6.0], color="black", lw=1.6)
    ax.plot([8.0, 8.0], [6.0, 2.0], color="black", lw=1.6)
    ax.plot([2.0, 8.0], [2.0, 2.0], color="black", lw=1.6)
    ax.add_patch(Rectangle((4.0, 5.65), 2.0, 0.7, facecolor="white", edgecolor=PRIMARY, lw=2.0))
    ax.add_patch(Rectangle((7.65, 3.6), 0.7, 1.8, facecolor="white", edgecolor=PRIMARY, lw=2.0))
    ax.text(5.0, 6.45, "$R_1$", ha="center", color=PRIMARY, fontsize=10)
    ax.text(8.65, 4.5, "$R_2$", color=PRIMARY, fontsize=10)

    ax.add_patch(Circle((2.0, 4.0), 0.55, fill=False, edgecolor=SECONDARY, lw=2.0))
    ax.text(2.0, 4.45, "$+$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(2.0, 3.55, "$-$", ha="center", color=SECONDARY, fontsize=11)
    ax.text(1.35, 4.0, "$u_S$", ha="right", color=SECONDARY, fontsize=10)

    for xy, xytext in (
        ((5.5, 5.3), (4.6, 5.3)),
        ((7.2, 3.3), (7.2, 4.3)),
        ((4.5, 2.5), (5.4, 2.5)),
        ((2.7, 4.7), (2.7, 3.7)),
    ):
        ax.annotate("", xy=xy, xytext=xytext,
                    arrowprops=dict(arrowstyle="-|>", color=OKABE_ITO["orange"], lw=1.8))
    ax.text(5.0, 4.15, "绕行方向", ha="center", color=OKABE_ITO["orange"], fontsize=9)
    ax.text(5.0, 0.7, "沿同一绕行方向：$\\sum u_k=0$", ha="center", fontsize=11)
    ax.set_title("（c）KVL：回路电压代数和为零", fontsize=11, pad=8)


def _reference_kcl_kvl(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.9))
    _reference_panel(axes[0])
    _kcl_panel(axes[1])
    _kvl_panel(axes[2])
    fig.tight_layout()
    return save_svg(fig, "1.21", "reference-kcl-kvl", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（1.21）：模型抽象、功率符号、受控源、特勒根、算例
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Arc, Polygon

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, save


def _model_abstraction(output_dir: Path | None) -> Path:
    """实物器件到理想元件的抽象：电池、电阻器、电容器、电感线圈各占一行。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.15, 10.4)
    ax.axis("off")
    ax.set_aspect("equal")

    rows = [
        (8.6, "电池", "理想电压源", "$u = u_S$（恒定）\n电流由外电路决定"),
        (6.4, "电阻器", "电阻 $R$", "$u = Ri$"),
        (4.2, "电容器（平行板）", "电容 $C$", "$i = C\\,du/dt$"),
        (2.0, "电感线圈", "电感 $L$", "$u = L\\,di/dt$"),
    ]
    ax.text(1.8, 9.85, "实物器件", ha="center", fontsize=10.5, color="#333333")
    ax.text(6.2, 9.85, "理想元件模型", ha="center", fontsize=10.5, color="#333333")
    ax.text(9.5, 9.85, "模型关系", ha="center", fontsize=10.5, color="#333333")

    for y, real_name, ideal_name, relation in rows:
        # 左列：实物示意
        if real_name == "电池":
            ax.plot([0.8, 1.5], [y, y], color="black", lw=1.4)
            ax.plot([1.5, 1.5], [y - 0.55, y + 0.55], color="black", lw=2.2)
            ax.plot([1.85, 1.85], [y - 0.3, y + 0.3], color="black", lw=3.6)
            ax.plot([1.85, 2.55], [y, y], color="black", lw=1.4)
        elif real_name == "电阻器":
            ax.plot([0.55, 0.95], [y, y], color="black", lw=1.4)
            ax.add_patch(Rectangle((0.95, y - 0.28), 1.7, 0.56, facecolor="#F5E6C8",
                                   edgecolor="#8C6D3F", lw=1.5))
            for k, c in ((1.25, ORANGE), (1.55, PRIMARY), (1.85, GREEN)):
                ax.plot([k, k], [y - 0.28, y + 0.28], color=c, lw=3.0)
            ax.plot([2.65, 3.05], [y, y], color="black", lw=1.4)
        elif real_name.startswith("电容器"):
            ax.plot([0.7, 1.72], [y, y], color="black", lw=1.4)
            ax.plot([1.72, 1.72], [y - 0.45, y + 0.45], color="black", lw=2.6)
            ax.plot([1.98, 1.98], [y - 0.45, y + 0.45], color="black", lw=2.6)
            ax.plot([1.98, 3.0], [y, y], color="black", lw=1.4)
        else:
            ax.plot([0.65, 1.0], [y, y], color="black", lw=1.4)
            for k in range(3):
                ax.add_patch(Arc((1.1 + k * 0.55, y), 0.55, 0.75, theta1=0, theta2=180,
                                 color="black", lw=1.9))
            ax.plot([2.45, 3.1], [y, y], color="black", lw=1.4)
        ax.text(1.8, y - 0.95, real_name, ha="center", va="center", fontsize=9, color="#333333")

        # 中列：抽象箭头
        ax.annotate("", xy=(4.65, y), xytext=(3.3, y),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.6))
        ax.text(3.98, y + 0.32, "抽象", ha="center", va="bottom", fontsize=8.5, color=GREY)

        # 右列：理想元件符号
        if ideal_name == "理想电压源":
            ax.plot([5.1, 5.78], [y, y], color="black", lw=1.4)
            ax.add_patch(Circle((6.2, y), 0.42, fill=False, edgecolor=PRIMARY, lw=2.0))
            ax.text(6.2, y + 0.18, "$+$", ha="center", va="center", fontsize=10, color=PRIMARY)
            ax.text(6.2, y - 0.2, "$-$", ha="center", va="center", fontsize=10, color=PRIMARY)
            ax.plot([6.62, 7.3], [y, y], color="black", lw=1.4)
        elif ideal_name == "电阻 $R$":
            ax.plot([5.1, 5.75], [y, y], color="black", lw=1.4)
            ax.add_patch(Rectangle((5.75, y - 0.25), 0.9, 0.5, facecolor="white",
                                   edgecolor=PRIMARY, lw=2.0))
            ax.plot([6.65, 7.3], [y, y], color="black", lw=1.4)
        elif ideal_name == "电容 $C$":
            ax.plot([5.1, 6.08], [y, y], color="black", lw=1.4)
            ax.plot([6.08, 6.08], [y - 0.42, y + 0.42], color=PRIMARY, lw=2.4)
            ax.plot([6.32, 6.32], [y - 0.42, y + 0.42], color=PRIMARY, lw=2.4)
            ax.plot([6.32, 7.3], [y, y], color="black", lw=1.4)
        else:
            ax.plot([5.1, 5.75], [y, y], color="black", lw=1.4)
            for k in range(3):
                ax.add_patch(Arc((5.9 + k * 0.3, y), 0.3, 0.42, theta1=0, theta2=180,
                                 color=PRIMARY, lw=2.0))
            ax.plot([6.65, 7.3], [y, y], color="black", lw=1.4)
        ax.text(6.2, y - 0.95, ideal_name, ha="center", va="center", fontsize=9, color=PRIMARY)

        # 模型关系
        ax.text(8.15, y, relation, ha="left", va="center", fontsize=9.5, color="#333333")

    ax.text(6.0, 0.32,
            "抽象原则：只保留对电路行为起主导作用的特性，忽略导线电阻、寄生电容、温漂等次要因素。\n"
            "理想模型有适用条件：如理想电压源不允许短路，理想电流源不允许开路。",
            ha="center", va="center", fontsize=8.8, color="#555555")
    ax.set_title("实物器件到理想元件：每个器件只留一条主特性", fontsize=11)
    return save(fig, "1.21", "model-abstraction", output_dir)


def _power_reference(output_dir: Path | None) -> Path:
    """关联与非关联参考方向：u = 5 V、i = 2 A 时 P = +10 W 吸收 / -10 W 发出。"""
    fig, axes = panel_grid(2, width=4.4, height=3.6)

    def panel(ax, associated: bool):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis("off")
        ax.set_aspect("equal")

        ax.add_patch(Rectangle((4.2, 3.2), 1.6, 2.4, fill=False, edgecolor=PRIMARY, lw=2.2))
        ax.text(5.0, 4.4, "$N$", ha="center", va="center", fontsize=12, color=PRIMARY)
        ax.plot([5.0, 5.0], [5.6, 6.8], color="black", lw=1.4)
        ax.plot([5.0, 5.0], [3.2, 2.0], color="black", lw=1.4)
        if associated:
            ax.annotate("", xy=(5.0, 5.72), xytext=(5.0, 6.82),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
        else:
            ax.annotate("", xy=(5.0, 6.82), xytext=(5.0, 5.72),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=2.2))
        ax.text(5.25, 6.3, "$i$", color=SECONDARY, fontsize=12)

        ax.text(6.9, 5.35, "$+$", color=ACCENT, fontsize=14, ha="center")
        ax.text(6.9, 3.05, "$-$", color=ACCENT, fontsize=14, ha="center")
        ax.text(7.25, 4.2, "$u$", color=ACCENT, fontsize=12)

        if associated:
            ax.text(5.0, 1.45, "关联：电流从电压 $+$ 端流入", ha="center", fontsize=9.5)
            ax.text(5.0, 0.85, "$P = ui = 5 \\times 2 = +10$ W", ha="center", fontsize=9.5,
                    color=SECONDARY)
            ax.text(5.0, 0.28, "$P>0$：元件吸收功率（负载）", ha="center", fontsize=9,
                    color=SECONDARY)
            ax.set_title("（a）关联参考方向", fontsize=11, pad=6)
        else:
            ax.text(5.0, 1.45, "非关联：电流从电压 $+$ 端流出", ha="center", fontsize=9.5)
            ax.text(5.0, 0.85, "$P = -ui = -5 \\times 2 = -10$ W", ha="center", fontsize=9.5,
                    color=ACCENT)
            ax.text(5.0, 0.28, "$P<0$：元件发出功率（电源）", ha="center", fontsize=9,
                    color=ACCENT)
            ax.set_title("（b）非关联参考方向", fontsize=11, pad=6)

    panel(axes[0], True)
    panel(axes[1], False)
    fig.suptitle("参考方向反过来取，公式要多一个负号，物理结论不变", fontsize=10.5)
    return save(fig, "1.21", "power-reference", output_dir)


def _controlled_sources(output_dir: Path | None) -> Path:
    """四种受控源：左边控制支路、右边受控输出支路，菱形为受控源符号。"""
    fig, axes = panel_grid(4, ncols=2, width=4.3, height=3.2)
    kinds = [
        ("VCVS", "电压控制电压源", True, True, "$\\mu u_1$",
         "$u_2 = \\mu u_1$，$\\mu$ 为电压放大倍数"),
        ("VCCS", "电压控制电流源", True, False, "$g u_1$",
         "$i_2 = g u_1$，$g$ 为转移电导（单位 S）"),
        ("CCVS", "电流控制电压源", False, True, "$r i_1$",
         "$u_2 = r i_1$，$r$ 为转移电阻（单位 $\\Omega$）"),
        ("CCCS", "电流控制电流源", False, False, "$\\beta i_1$",
         "$i_2 = \\beta i_1$，$\\beta$ 为电流放大倍数"),
    ]
    for i, (ax, (code, name, ctrl_v, out_v, sym, rel)) in enumerate(zip(axes, kinds)):
        ax.set_xlim(0, 9.4)
        ax.set_ylim(0, 6.4)
        ax.axis("off")
        ax.set_aspect("equal")

        # 控制支路
        ax.add_patch(Rectangle((0.35, 1.6), 2.0, 3.3, fill=False, edgecolor=GREY, lw=1.0, ls="--"))
        ax.text(1.35, 5.12, "控制支路", ha="center", va="bottom", fontsize=8.5, color="#555555")
        if ctrl_v:
            ax.add_patch(Circle((1.35, 4.45), 0.11, facecolor="white", edgecolor="black", lw=1.3))
            ax.add_patch(Circle((1.35, 2.0), 0.11, facecolor="white", edgecolor="black", lw=1.3))
            ax.text(1.6, 4.45, "$+$", ha="left", va="center", fontsize=11, color=ACCENT)
            ax.text(1.6, 2.0, "$-$", ha="left", va="center", fontsize=11, color=ACCENT)
            ax.text(1.35, 3.22, "$u_1$", ha="center", va="center", fontsize=11, color=SECONDARY)
        else:
            ax.plot([1.35, 1.35], [4.45, 2.0], color="black", lw=1.4)
            ax.add_patch(Circle((1.35, 4.45), 0.11, facecolor="white", edgecolor="black", lw=1.3))
            ax.add_patch(Circle((1.35, 2.0), 0.11, facecolor="white", edgecolor="black", lw=1.3))
            ax.annotate("", xy=(1.35, 2.85), xytext=(1.35, 3.65),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
            ax.text(1.55, 3.22, "$i_1$", ha="left", va="center", fontsize=11, color=SECONDARY)

        # 受控输出支路
        ax.add_patch(Rectangle((4.35, 1.6), 2.0, 3.3, fill=False, edgecolor=GREY, lw=1.0, ls="--"))
        ax.text(5.35, 5.12, "受控输出支路", ha="center", va="bottom", fontsize=8.5, color="#555555")
        cx, cy = 5.35, 3.22
        ax.add_patch(Polygon([(cx, cy + 0.85), (cx + 0.85, cy), (cx, cy - 0.85), (cx - 0.85, cy)],
                             closed=True, facecolor="white", edgecolor=PRIMARY, lw=2.0))
        ax.plot([cx, cx], [cy + 0.85, cy + 1.5], color="black", lw=1.4)
        ax.plot([cx, cx], [cy - 0.85, cy - 1.5], color="black", lw=1.4)
        ax.add_patch(Circle((cx, cy + 1.5), 0.11, facecolor="white", edgecolor="black", lw=1.3))
        ax.add_patch(Circle((cx, cy - 1.5), 0.11, facecolor="white", edgecolor="black", lw=1.3))
        if out_v:
            ax.text(cx, cy + 0.38, "$+$", ha="center", va="center", fontsize=11, color=ACCENT)
            ax.text(cx, cy - 0.38, "$-$", ha="center", va="center", fontsize=11, color=ACCENT)
        else:
            ax.annotate("", xy=(cx, cy + 0.5), xytext=(cx, cy - 0.5),
                        arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.8))
        ax.text(6.55, cy, sym, ha="left", va="center", fontsize=11, color=SECONDARY)

        ax.set_title("（%s）%s：%s" % ("abcd"[i], code, name), fontsize=10, pad=6)
        ax.text(4.7, 0.72, rel, ha="center", va="center", fontsize=9, color="#333333")

    fig.suptitle("四种受控源：控制量取自别处，输出端只服从菱形里的那条规律", fontsize=10.5)
    return save(fig, "1.21", "controlled-sources", output_dir)


def _tiegen_net(ax, hat: bool, title: str):
    """画一个 2 节点 3 支路网络；hat=True 时用带帽符号表示另一个网络。"""
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    ax.set_aspect("equal")

    ax.plot([1.4, 8.6], [5.9, 5.9], color="black", lw=1.5)
    ax.plot([1.4, 8.6], [1.4, 1.4], color="black", lw=1.5)
    ax.text(5.0, 6.35, "$A$", ha="center", va="bottom", fontsize=11)
    ax.text(5.0, 0.95, "$B$", ha="center", va="top", fontsize=11)

    for k, x in enumerate((2.2, 5.0, 7.8), start=1):
        ax.plot([x, x], [4.5, 5.9], color="black", lw=1.4)
        ax.plot([x, x], [1.4, 3.0], color="black", lw=1.4)
        ax.add_patch(Rectangle((x - 0.5, 3.0), 1.0, 1.5, facecolor="white",
                               edgecolor=PRIMARY, lw=1.8))
        ax.text(x, 4.15, "$+$", ha="center", va="center", fontsize=10, color=ACCENT)
        ax.text(x, 3.35, "$-$", ha="center", va="center", fontsize=10, color=ACCENT)
        ax.annotate("", xy=(x, 4.72), xytext=(x, 5.68),
                    arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
        if hat:
            ax.text(x + 0.14, 5.2, "$\\hat{i}_%d$" % k, ha="left", va="center",
                    fontsize=10, color=SECONDARY)
            ax.text(x + 0.62, 3.75, "$\\hat{u}_%d$" % k, ha="left", va="center",
                    fontsize=10, color=ACCENT)
        else:
            ax.text(x + 0.14, 5.2, "$i_%d$" % k, ha="left", va="center",
                    fontsize=10, color=SECONDARY)
            ax.text(x + 0.62, 3.75, "$u_%d$" % k, ha="left", va="center",
                    fontsize=10, color=ACCENT)
    ax.set_title(title, fontsize=10, pad=6)


def _tiegen(output_dir: Path | None) -> Path:
    """特勒根定理：同一拓扑的 N 与 N_hat，电压与电流交叉相乘后求和为零。"""
    fig, axes = panel_grid(3, width=4.1, height=3.6, width_ratios=[1.0, 1.0, 1.3])
    _tiegen_net(axes[0], False, "（a）网络 $N$：支路电压 $u_k$、电流 $i_k$")
    _tiegen_net(axes[1], True, "（b）网络 $\\hat{N}$：同拓扑，支路电压 $\\hat{u}_k$、电流 $\\hat{i}_k$")

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    ax.set_title("（c）交叉相乘，各自求和为零", fontsize=10, pad=6)
    ax.text(0.15, 7.1, "功率形式（$\\hat{N}=N$ 的特例）", ha="left", va="center",
            fontsize=9.5, color="#333333")
    ax.text(0.15, 6.35, "$\\sum u_k i_k = u_1i_1 + u_2i_2 + u_3i_3 = 0$", ha="left", va="center",
            fontsize=10)
    ax.text(0.15, 5.25, "似功率形式（两个网络交叉配对）", ha="left", va="center",
            fontsize=9.5, color="#333333")
    ax.text(0.15, 4.5, "$\\sum u_k \\hat{i}_k = u_1\\hat{i}_1 + u_2\\hat{i}_2 + u_3\\hat{i}_3 = 0$",
            ha="left", va="center", fontsize=10)
    ax.text(0.15, 3.75, "$\\sum \\hat{u}_k i_k = \\hat{u}_1i_1 + \\hat{u}_2i_2 + \\hat{u}_3i_3 = 0$",
            ha="left", va="center", fontsize=10)
    ax.text(0.15, 2.35,
            "两个网络拓扑相同，支路元件可以完全不同；\n"
            "交叉乘积只是“似功率”，本身没有功率含义，\n"
            "但按同一拓扑配对后，代数和必为零。",
            ha="left", va="center", fontsize=8.8, color="#555555")
    fig.suptitle("特勒根定理：把 KCL 与 KVL 的约束写成支路电压、电流的配对求和",
                 fontsize=10.5)
    return save(fig, "1.21", "tiegen", output_dir)


def _kcl_kvl_example(output_dir: Path | None) -> Path:
    """算一遍：10 V 串 2 kΩ 到节点 A，A 经 3 kΩ 与 5 kΩ 并联接地。

    数值取自正文：R23 = 1.875 kΩ，I = 2.58 mA，V_A = 4.84 V，
    I2 = 1.61 mA，I3 = 0.968 mA；功率：电源 25.8 mW，R1 13.3 mW，R2 7.8 mW，R3 4.7 mW。
    """
    import schemdraw.elements as elm

    fig, (ax_c, ax_p) = panel_grid(2, width=4.6, height=3.3, width_ratios=[1.85, 1.0])

    def net(d):
        d += elm.SourceV().at((0.0, 0.0)).to((0.0, 3.4))
        d += elm.Line().at((0.0, 3.4)).to((0.6, 3.4))
        d += elm.ResistorIEC().at((0.6, 3.4)).to((2.4, 3.4))
        d += elm.Line().at((2.4, 3.4)).to((6.4, 3.4))
        d += elm.Dot().at((3.0, 3.4))
        d += elm.ResistorIEC().at((3.0, 3.4)).to((3.0, 0.4))
        d += elm.ResistorIEC().at((6.4, 3.4)).to((6.4, 0.4))
        d += elm.Line().at((3.0, 0.4)).to((3.0, 0.0))
        d += elm.Line().at((6.4, 0.4)).to((6.4, 0.0))
        d += elm.Line().at((0.0, 0.0)).to((6.4, 0.0))
        d += elm.Ground().at((4.7, 0.0))

    circuit(ax_c, net, fontsize=9)

    ax_c.text(-1.0, 1.7, "10 V", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax_c.text(0.32, 2.45, "$+$", ha="center", va="center", fontsize=10, color=SECONDARY)
    ax_c.text(0.32, 0.85, "$-$", ha="center", va="center", fontsize=10, color=SECONDARY)

    ax_c.text(1.5, 3.72, "$R_1$ = 2 k$\\Omega$", ha="center", va="bottom", fontsize=8.5,
              color=PRIMARY)
    ax_c.annotate("", xy=(2.25, 2.95), xytext=(0.75, 2.95),
                  arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.5))
    ax_c.text(1.5, 2.8, "$I$ = 2.58 mA", ha="center", va="top", fontsize=8.5,
              color=PRIMARY)

    ax_c.annotate("", xy=(3.0, 4.5), xytext=(3.0, 3.92),
                  arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.3))
    ax_c.text(3.15, 4.6, "$V_A$ = 4.84 V", ha="left", va="center", fontsize=9, color=ORANGE)

    ax_c.text(3.35, 1.25, "$R_2$ = 3 k$\\Omega$", ha="left", va="center", fontsize=8.5,
              color=PRIMARY)
    ax_c.annotate("", xy=(2.65, 1.6), xytext=(2.65, 2.5),
                  arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax_c.text(2.52, 2.1, "$I_2$ = 1.61 mA", ha="right", va="center", fontsize=8.5,
              color=SECONDARY)

    ax_c.text(6.75, 1.25, "$R_3$ = 5 k$\\Omega$", ha="left", va="center", fontsize=8.5,
              color=PRIMARY)
    ax_c.annotate("", xy=(6.05, 1.6), xytext=(6.05, 2.5),
                  arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.5))
    ax_c.text(5.92, 2.1, "$I_3$ = 0.968 mA", ha="right", va="center", fontsize=8.5,
              color=SECONDARY)

    ax_c.set_xlim(-1.6, 8.1)
    ax_c.set_ylim(-0.75, 5.05)
    ax_c.set_aspect("equal", adjustable="box")
    ax_c.set_title("电路：三条支路汇于节点 A（设地 0 V）", fontsize=10)

    # 右：功率守恒条形对比
    ax_p.barh(1.0, 25.8, height=0.36, color=SECONDARY, alpha=0.85)
    ax_p.text(12.9, 1.0, "电源发出 25.8 mW", ha="center", va="center", fontsize=8.5,
              color="white")
    ax_p.barh(0.35, 13.3, height=0.36, color=PRIMARY, alpha=0.85)
    ax_p.barh(0.35, 7.8, left=13.3, height=0.36, color=SKY, alpha=0.85)
    ax_p.barh(0.35, 4.7, left=21.1, height=0.36, color=GREEN, alpha=0.85)
    ax_p.text(6.65, 0.35, "13.3", ha="center", va="center", fontsize=8, color="white")
    ax_p.text(17.2, 0.35, "7.8", ha="center", va="center", fontsize=8, color="#222222")
    ax_p.text(23.45, 0.35, "4.7", ha="center", va="center", fontsize=8, color="white")
    ax_p.text(6.65, 0.02, "$R_1$", ha="center", va="top", fontsize=8, color=PRIMARY)
    ax_p.text(17.2, 0.02, "$R_2$", ha="center", va="top", fontsize=8, color=SKY)
    ax_p.text(23.45, 0.02, "$R_3$", ha="center", va="top", fontsize=8, color=GREEN)
    ax_p.text(26.8, 0.35, "合计 25.8", ha="left", va="center", fontsize=8.5, color="#333333")
    ax_p.set_yticks([1.0, 0.35])
    ax_p.set_yticklabels(["电源发出", "电阻吸收"])
    ax_p.set_xlim(0, 35)
    ax_p.set_ylim(-0.55, 1.55)
    ax_p.set_xticks([0, 10, 20, 30])
    ax_p.set_xlabel("功率 (mW)")
    ax_p.grid(True, axis="x", ls="--")
    ax_p.set_title("功率守恒校验", fontsize=10)

    fig.suptitle("算一遍：$V_A$ = 4.84 V，$I$ = 2.58 mA，进出功率均为 25.8 mW", fontsize=10.5)
    return save(fig, "1.21", "kcl-kvl-example", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _reference_kcl_kvl(output_dir),
        _model_abstraction(output_dir),
        _power_reference(output_dir),
        _controlled_sources(output_dir),
        _tiegen(output_dir),
        _kcl_kvl_example(output_dir),
    ]
