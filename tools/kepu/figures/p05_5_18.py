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


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.18）：差错控制、伴随式、CRC、卷积码、交织与 Turbo
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle
from primitives import GREEN, GREY, ORANGE, SKY, matrix, panel_grid, save


def _kbox(ax, x, y, w, h, text, face="#EAF2F8", edge=PRIMARY, fontsize=9.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def _karrow(ax, p0, p1, color="#333333", lw=1.2, ls="-"):
    ax.annotate(
        "",
        xy=p1,
        xytext=p0,
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0),
    )


def _xor(ax, x, y, r=0.17):
    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#333333", lw=1.1, zorder=3))
    ax.text(x, y, r"$\oplus$", ha="center", va="center", fontsize=10, zorder=4)


def _arq_fec_harq(output_dir: Path | None = None) -> Path:
    """1.1 差错控制三方式时序对比：ARQ 重传、FEC 自纠、H-ARQ 合并。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.2)
    ax.set_xlim(-1.7, 8.8)
    ax.set_ylim(-0.15, 4.5)
    ax.axis("off")

    for y, name in ((3.4, "ARQ 检错重传"), (2.05, "FEC 前向纠错"), (0.7, "H-ARQ 混合")):
        ax.text(-1.6, y + 0.28, name, ha="left", va="center", fontsize=9.5, color=PRIMARY)

    # ARQ
    y = 3.4
    _kbox(ax, 0.15, y, 1.5, 0.56, "发送帧")
    _karrow(ax, (1.65, y + 0.28), (2.05, y + 0.28))
    _kbox(ax, 2.05, y, 1.65, 0.56, "接收端检错")
    _karrow(ax, (3.7, y - 0.14), (1.65, y - 0.14), color=SECONDARY, ls="--")
    ax.text(2.68, y - 0.34, "NAK 请求重传（需反向信道）", ha="center", fontsize=8.3, color=SECONDARY)
    _kbox(ax, 4.25, y, 1.45, 0.56, "重传")
    _karrow(ax, (5.7, y + 0.28), (6.05, y + 0.28))
    _kbox(ax, 6.05, y, 1.85, 0.56, "检错通过", face="#E8F5EE", edge=GREEN)

    # FEC
    y = 2.05
    _kbox(ax, 0.15, y, 1.7, 0.56, "加冗余后发送")
    _karrow(ax, (1.85, y + 0.28), (2.25, y + 0.28))
    _kbox(ax, 2.25, y, 2.0, 0.56, "接收端直接纠错")
    _karrow(ax, (4.25, y + 0.28), (4.65, y + 0.28))
    _kbox(ax, 4.65, y, 1.55, 0.56, "一次通过", face="#E8F5EE", edge=GREEN)
    ax.text(3.1, y - 0.32, "不需要反向信道", ha="center", fontsize=8.3, color=ACCENT)

    # H-ARQ
    y = 0.7
    _kbox(ax, 0.15, y, 1.4, 0.56, "发送")
    _karrow(ax, (1.55, y + 0.28), (1.95, y + 0.28))
    _kbox(ax, 1.95, y, 2.1, 0.56, "检错 + 保存软信息")
    _karrow(ax, (4.05, y - 0.14), (1.55, y - 0.14), color=SECONDARY, ls="--")
    ax.text(2.8, y - 0.34, "NACK", ha="center", fontsize=8.3, color=SECONDARY)
    _kbox(ax, 4.4, y, 1.6, 0.56, "补发冗余位")
    _karrow(ax, (6.0, y + 0.28), (6.35, y + 0.28))
    _kbox(ax, 6.35, y, 1.75, 0.56, "合并译码成功", face="#E8F5EE", edge=GREEN)

    ax.set_title("三种差错控制方式：ARQ 重传、FEC 自纠、H-ARQ 合并", fontsize=11)
    return save(fig, "5.18", "arq-fec-harq", output_dir)


def _codeword_balls(output_dir: Path | None = None) -> Path:
    """1.2 码字空间球填充：d_min=5 时 t=2 的两个纠错球不重叠。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    ax.set_aspect("equal")
    ax.set_xlim(-0.9, 8.9)
    ax.set_ylim(-1.0, 4.8)
    ax.axis("off")

    xa, xb, yc = 1.2, 6.2, 1.75
    t = 2.0
    ax.add_patch(Circle((xa, yc), t, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.5, alpha=0.85))
    ax.add_patch(Circle((xb, yc), t, facecolor="#FBE3D6", edgecolor=SECONDARY, lw=1.5, alpha=0.85))
    ax.plot([xa], [yc], "o", color=PRIMARY, ms=10, zorder=4)
    ax.plot([xb], [yc], "o", color=SECONDARY, ms=10, zorder=4)
    ax.text(xa, yc - 0.42, "码字 A", ha="center", fontsize=10, color=PRIMARY)
    ax.text(xb, yc - 0.42, "码字 B", ha="center", fontsize=10, color=SECONDARY)
    ax.text(xa, yc + 0.95, "纠错球\n半径 $t=2$", ha="center", va="center", fontsize=9, color=PRIMARY)
    ax.text(xb, yc + 0.95, "纠错球\n半径 $t=2$", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax.plot([2.55], [2.45], "x", color="#333333", ms=8, mew=1.8)
    ax.text(2.55, 2.72, "收错的字", ha="center", fontsize=8.5, color="#333333")
    _karrow(ax, (2.45, 2.28), (1.55, 1.98), color="#333333", lw=1.0)
    ax.text(2.15, 1.55, "改回 A", fontsize=8.5, color="#333333", ha="center")
    ax.annotate("", xy=(xb, 4.15), xytext=(xa, 4.15),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text((xa + xb) / 2, 4.3, "最小距离 $d_{\\min}=5$", ha="center", fontsize=9.5, color=ORANGE)
    ax.text(3.7, 0.35, "两球不重叠", ha="center", fontsize=9, color="#333333")
    ax.text(4.0, -0.45,
            "纠错：$t=\\lfloor(d_{\\min}-1)/2\\rfloor=\\lfloor(5-1)/2\\rfloor=2$；"
            "检错：最多 $d_{\\min}-1=4$ 位",
            ha="center", fontsize=9, color="#333333")
    ax.text(4.0, -0.82, "两球不重叠的条件：$2t+1 \\leq d_{\\min}$",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_title("码字空间球填充：$d_{\\min}=5$ 时能纠 2 位错、检 4 位错", fontsize=10.5)
    return save(fig, "5.18", "codeword-balls", output_dir)


def _linear_block_code(output_dir: Path | None = None) -> Path:
    """2.1 线性分组码：m(1x4) 乘 G(4x7) 得 c(1x7)，码率 R_c=4/7。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    ax.set_xlim(-0.2, 10.6)
    ax.set_ylim(0.0, 4.9)
    ax.axis("off")

    col_w, row_h = 0.40, 0.44
    cy = 3.35
    matrix(ax, (0.9, cy), [["1", "0", "1", "1"]], fontsize=10.5, col_w=col_w, row_h=0.62,
           cell_colors=[[PRIMARY] * 4])
    ax.text(2.3, cy, "$\\times$", fontsize=12, ha="center", va="center")

    g_rows = [
        ["1", "1", "1", "0", "0", "0", "0"],
        ["1", "0", "0", "1", "1", "0", "0"],
        ["0", "1", "0", "1", "0", "1", "0"],
        ["1", "1", "0", "1", "0", "0", "1"],
    ]
    g_colors = [[ORANGE, ORANGE, PRIMARY, ORANGE, PRIMARY, PRIMARY, PRIMARY] for _ in range(4)]
    gx = 4.3
    matrix(ax, (gx, cy), g_rows, fontsize=10.0, col_w=col_w, row_h=row_h, cell_colors=g_colors)
    g_left = gx - 7 * col_w / 2
    col_names = ["$p_1$", "$p_2$", "$d_1$", "$p_4$", "$d_2$", "$d_3$", "$d_4$"]
    for c, name in enumerate(col_names):
        ax.text(g_left + (c + 0.5) * col_w, cy + 4 * row_h / 2 + 0.2, name, ha="center", fontsize=8.5)

    ax.text(6.35, cy, "$=$", fontsize=12, ha="center", va="center")
    c_bits = ["0", "1", "1", "0", "0", "1", "1"]
    cx = 8.6
    matrix(ax, (cx, cy), [c_bits], fontsize=10.5, col_w=col_w, row_h=0.62,
           cell_colors=[[ORANGE, ORANGE, PRIMARY, ORANGE, PRIMARY, PRIMARY, PRIMARY]])

    ax.text(0.9, 2.0, "$\\mathbf{m}$：4 bit 信息", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(4.3, 2.0, "$\\mathbf{G}$：$4\\times 7$ 生成矩阵", ha="center", fontsize=8.8, color="#333333")
    ax.text(8.6, 2.0, "$\\mathbf{c}$：7 bit 码字", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(0.2, 1.35,
            "码率 $R_c = k/n = 4/7 \\approx 0.57$：每传 4 bit 信息，多花 3 bit 冗余（橙色列为校验位 $p_1,p_2,p_4$）",
            fontsize=8.8, color="#333333")
    ax.text(0.2, 0.8,
            "$\\mathbf{G}$ 的 4 行分别对应 $d_1,d_2,d_3,d_4$ 取 1 时的基码字，编码就是按 $\\mathbf{m}$ 的 1 位做异或",
            fontsize=8.8, color="#333333")
    ax.text(0.2, 0.25,
            "$\\mathbf{m}=[1,0,1,1]$ 取第 1、3、4 行异或得 $\\mathbf{c}=0110011$",
            fontsize=8.8, color="#333333")
    ax.set_title("线性分组码：$\\mathbf{c}=\\mathbf{m}\\mathbf{G}$，4 位信息编成 7 位码字", fontsize=10.5)
    return save(fig, "5.18", "linear-block-code", output_dir)


def _syndrome_table(output_dir: Path | None = None) -> Path:
    """2.2 Hamming(7,4) 伴随式查表：H 的列就是位号二进制，s=rH^T 直接读出错误位置。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.3, width_ratios=[1.55, 1.0])
    ax1.set_xlim(0.0, 8.4)
    ax1.set_ylim(0.0, 4.9)
    ax1.axis("off")

    h_rows = [
        ["0", "0", "0", "1", "1", "1", "1"],
        ["0", "1", "1", "0", "0", "1", "1"],
        ["1", "0", "1", "0", "1", "0", "1"],
    ]
    col_w, row_h = 0.46, 0.5
    hx, hy = 4.15, 3.05
    matrix(ax1, (hx, hy), h_rows, fontsize=10, col_w=col_w, row_h=row_h)
    left = hx - 7 * col_w / 2
    top = hy + 3 * row_h / 2
    for c in range(7):
        ax1.text(left + (c + 0.5) * col_w, top + 0.2, str(c + 1), ha="center", fontsize=8.5,
                 color=ORANGE if c == 5 else "#333333")
    for r, name in enumerate(["$s_4$", "$s_2$", "$s_1$"]):
        ax1.text(left - 0.22, top - (r + 0.5) * row_h, name, ha="right", va="center", fontsize=9)
    ax1.add_patch(Rectangle((left + 5 * col_w, hy - 3 * row_h / 2), col_w, 3 * row_h,
                            facecolor="none", edgecolor=ORANGE, lw=1.8))
    ax1.text(hx, top + 0.62, "校验矩阵 $\\mathbf{H}$（行 $s_4,s_2,s_1$，列 1~7）",
             ha="center", fontsize=9.2)

    ax1.text(0.15, 1.72, "收到 $\\mathbf{r}=0110001$（第 6 位错），逐条校验方程做异或：",
             fontsize=8.4, color="#333333")
    ax1.text(0.15, 1.28, "$s_4 = r_4\\oplus r_5\\oplus r_6\\oplus r_7 = 0\\oplus 0\\oplus 0\\oplus 1 = 1$",
             fontsize=8.2)
    ax1.text(0.15, 0.84, "$s_2 = r_2\\oplus r_3\\oplus r_6\\oplus r_7 = 1\\oplus 1\\oplus 0\\oplus 1 = 1$",
             fontsize=8.2)
    ax1.text(0.15, 0.40, "$s_1 = r_1\\oplus r_3\\oplus r_5\\oplus r_7 = 0\\oplus 1\\oplus 0\\oplus 1 = 0$",
             fontsize=8.2)
    ax1.text(0.15, 0.02, "$\\mathbf{s}=(s_4,s_2,s_1)=110$（二进制）$= 6$：第 6 位出错",
             fontsize=8.4, color=SECONDARY)

    ax2.set_xlim(0.0, 3.2)
    ax2.set_ylim(0.0, 4.9)
    ax2.axis("off")
    table = [("000", "无错"), ("001", "第 1 位"), ("010", "第 2 位"), ("011", "第 3 位"),
             ("100", "第 4 位"), ("101", "第 5 位"), ("110", "第 6 位"), ("111", "第 7 位")]
    ax2.text(1.6, 4.45, "伴随式查表", ha="center", fontsize=9.5)
    ax2.text(0.72, 4.1, "$s_4s_2s_1$", ha="center", fontsize=8.5)
    ax2.text(2.22, 4.1, "含义", ha="center", fontsize=8.5)
    for i, (s, meaning) in enumerate(table):
        y = 3.72 - i * 0.44
        hit = s == "110"
        face = "#FBE3D6" if hit else "#F4F4F4"
        edge = ORANGE if hit else "#CCCCCC"
        ax2.add_patch(Rectangle((0.1, y - 0.19), 1.25, 0.38, facecolor=face, edgecolor=edge, lw=1.2))
        ax2.add_patch(Rectangle((1.42, y - 0.19), 1.6, 0.38, facecolor=face, edgecolor=edge, lw=1.2))
        ax2.text(0.72, y, s, ha="center", va="center", fontsize=9.5)
        ax2.text(2.22, y, meaning, ha="center", va="center", fontsize=8.8,
                 color=SECONDARY if hit else "#333333")
    ax2.text(1.6, 0.12, "非零 s 直接当二进制数读出出错位置", ha="center", fontsize=8.3, color="#333333")
    return save(fig, "5.18", "syndrome-table", output_dir)


def _hamming_decode_walk(output_dir: Path | None = None) -> Path:
    """走一遍：1011 -> 0110011 -> 第 6 位错 0110001 -> 伴随式 110=6 -> 恢复 1011。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=5.2)
    ax.set_xlim(-1.9, 9.4)
    ax.set_ylim(-0.4, 6.55)
    ax.axis("off")

    w, h, gap = 0.78, 0.56, 0.06
    x0 = 0.2
    orange_fill, blue_fill = "#FBE3D6", "#DCEEF8"

    def bitrow(y, bits, fills=None, edges=None, highlight=None, roles=None, pos_labels=False):
        for i, b in enumerate(bits):
            x = x0 + i * (w + gap)
            face = fills[i] if fills else "#FFFFFF"
            edge = edges[i] if edges else "#333333"
            lw = 2.0 if highlight and i in highlight else 1.1
            ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=lw))
            ax.text(x + w / 2, y + h / 2, b, ha="center", va="center", fontsize=11)
            if roles:
                ax.text(x + w / 2, y - 0.16, roles[i], ha="center", va="top", fontsize=8, color=GREY)
            if pos_labels:
                ax.text(x + w / 2, y + h + 0.08, str(i + 1), ha="center", va="bottom",
                        fontsize=8, color=GREY)

    y1 = 5.55
    ax.text(-0.15, y1 + h / 2, "1 排位", ha="right", va="center", fontsize=9.5)
    bitrow(y1, ["?", "?", "1", "?", "0", "1", "1"],
           fills=[orange_fill, orange_fill, blue_fill, orange_fill, blue_fill, blue_fill, blue_fill],
           roles=["$p_1$", "$p_2$", "$d_1$", "$p_4$", "$d_2$", "$d_3$", "$d_4$"], pos_labels=True)

    y2 = 4.45
    ax.text(-0.15, y2 + h / 2, "2 算校验", ha="right", va="center", fontsize=9.5)
    ax.text(x0 + 0.05, y2 + h / 2, "$p_1 = 1\\oplus 0\\oplus 1 = 0$", va="center", fontsize=9.5)
    ax.text(x0 + 2.55, y2 + h / 2, "$p_2 = 1\\oplus 1\\oplus 1 = 1$", va="center", fontsize=9.5)
    ax.text(x0 + 5.05, y2 + h / 2, "$p_4 = 0\\oplus 1\\oplus 1 = 0$", va="center", fontsize=9.5)

    y3 = 3.35
    ax.text(-0.15, y3 + h / 2, "3 成码字", ha="right", va="center", fontsize=9.5)
    fills3 = [orange_fill, orange_fill, blue_fill, orange_fill, blue_fill, blue_fill, blue_fill]
    bitrow(y3, ["0", "1", "1", "0", "0", "1", "1"], fills=fills3)
    ax.text(6.35, y3 + h / 2, "码字 0110011", va="center", fontsize=9, color=PRIMARY)

    y4 = 2.25
    ax.text(-0.15, y4 + h / 2, "4 第 6 位错", ha="right", va="center", fontsize=9.5)
    edges4 = ["#333333"] * 7
    edges4[5] = SECONDARY
    bitrow(y4, ["0", "1", "1", "0", "0", "0", "1"], fills=fills3, edges=edges4, highlight=[5])
    ax.text(6.35, y4 + h / 2, "第 6 位被翻成 0", va="center", fontsize=9, color=SECONDARY)

    y5 = 1.15
    ax.text(-0.15, y5 + h / 2, "5 伴随式", ha="right", va="center", fontsize=9.5)
    ax.text(x0 + 0.05, y5 + h / 2, "$s=(s_4,s_2,s_1)=(1,1,0)=6$", va="center", fontsize=9.5)
    ax.text(6.35, y5 + h / 2, "翻回第 6 位", va="center", fontsize=9, color=ACCENT)

    y6 = 0.12
    ax.text(-0.15, y6 + h / 2, "6 取信息", ha="right", va="center", fontsize=9.5)
    bitrow(y6, ["1", "0", "1", "1"], fills=[blue_fill] * 4,
           roles=["$d_1$", "$d_2$", "$d_3$", "$d_4$"])
    ax.text(6.35, y6 + h / 2, "恢复 1011", va="center", fontsize=9.5, color=GREEN)

    ax.set_title("走一遍：1011 编成 0110011，第 6 位出错后由伴随式 110 定位并纠正",
                 fontsize=10.5)
    return save(fig, "5.18", "hamming-decode-walk", output_dir)


def _cyclic_shift(output_dir: Path | None = None) -> Path:
    """3.1 循环码：码字循环移位后仍是码字（7 位 Hamming 码示例）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.6, width_ratios=[1.0, 1.45])
    ax1.set_aspect("equal")
    ax1.set_xlim(-2.6, 2.6)
    ax1.set_ylim(-2.7, 2.6)
    ax1.axis("off")

    bits = [1, 0, 0, 0, 1, 0, 1]
    radius = 1.8
    for i, b in enumerate(bits):
        ang = np.deg2rad(90 - i * 360 / 7)
        x, y = radius * np.cos(ang), radius * np.sin(ang)
        ax1.add_patch(Circle((x, y), 0.33, facecolor="#DCEEF8" if b else "#FFFFFF",
                             edgecolor=PRIMARY, lw=1.3, zorder=3))
        ax1.text(x, y, str(b), ha="center", va="center", fontsize=10.5, zorder=4)
        ax1.text(1.35 * x, 1.35 * y, str(i + 1), ha="center", va="center", fontsize=8, color=GREY)
    ax1.add_patch(FancyArrowPatch((1.25, -1.95), (2.0, -1.15), connectionstyle="arc3,rad=0.25",
                                  arrowstyle="-|>", mutation_scale=12, color=SECONDARY, lw=1.4))
    ax1.text(0.0, -2.5, "循环左移 1 位（各位向前挪一格）", ha="center", fontsize=8.8, color=SECONDARY)
    ax1.set_title("码字 1000101 首尾相接成环", fontsize=9.8)

    ax2.set_xlim(0.0, 10.2)
    ax2.set_ylim(0.0, 5.2)
    ax2.axis("off")

    def bitrow(y, bits_, label, color, face):
        ax2.text(0.1, y + 0.26, label, va="center", fontsize=8.8, color=color)
        for i, b in enumerate(bits_):
            x = 3.0 + i * 0.66
            ax2.add_patch(Rectangle((x, y), 0.56, 0.52, facecolor=face, edgecolor=color, lw=1.1))
            ax2.text(x + 0.28, y + 0.26, str(b), ha="center", va="center", fontsize=9.5)

    bitrow(4.15, [1, 0, 0, 0, 1, 0, 1], "c(x) 系数", PRIMARY, "#DCEEF8")
    ax2.text(3.05, 3.83, "循环左移 1 位", fontsize=8.3, color=GREY)
    bitrow(3.05, [0, 0, 0, 1, 0, 1, 1], "移位后", SECONDARY, "#FBE3D6")
    ax2.text(0.1, 2.35, "$g(x)=x^3+x+1$（3 次生成多项式）", fontsize=8.8)
    ax2.text(0.1, 1.85, "$m(x)=x^3+x+1$", fontsize=8.8)
    ax2.text(0.1, 1.35, "$c(x)=m(x)g(x)=x^6+x^2+1$", fontsize=8.8)
    ax2.text(0.1, 0.82, "$x\\,c(x)$ 模 $x^7+1$ $=x^3+x+1$", fontsize=8.8)
    ax2.text(0.1, 0.28, "两行都能被 $g(x)$ 整除，都是合法码字", fontsize=8.5, color=PRIMARY)
    ax2.set_title("移位后仍是码字（示例）", fontsize=9.8)
    return save(fig, "5.18", "cyclic-shift", output_dir)


def _crc_lfsr(output_dir: Path | None = None) -> Path:
    """3.2 CRC 除法电路：g(x)=x^4+x+1 的移位寄存器 + 异或门，1011 得余数 1110。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.8)
    ax.set_xlim(0.0, 11.0)
    ax.set_ylim(0.0, 5.4)
    ax.axis("off")

    ym = 3.45
    x_xor1, x_xor2 = 1.05, 2.45
    cells = [(1.45, "$r_0$"), (2.75, "$r_1$"), (3.75, "$r_2$"), (4.75, "$r_3$")]
    _karrow(ax, (0.1, ym), (0.86, ym))
    ax.text(0.08, ym + 0.28, "$m(x)$ 逐位移入", fontsize=8.8)
    _xor(ax, x_xor1, ym)
    _xor(ax, x_xor2, ym)
    for x, name in cells:
        _kbox(ax, x, ym - 0.3, 0.7, 0.6, name, face="#DCEEF8", edge=PRIMARY, fontsize=9.5)
    _karrow(ax, (1.24, ym), (1.45, ym))
    _karrow(ax, (2.15, ym), (2.26, ym))
    _karrow(ax, (2.66, ym), (2.75, ym))
    _karrow(ax, (3.45, ym), (3.75, ym))
    _karrow(ax, (4.45, ym), (4.75, ym))

    # 反馈：从 r3 输出绕到输入侧与 r0/r1 之间
    ax.plot([5.45, 5.85, 5.85, x_xor1, x_xor1],
            [ym, ym, 4.45, 4.45, ym + 0.32], color=SECONDARY, lw=1.2)
    ax.plot([x_xor2, x_xor2], [4.45, ym + 0.32], color=SECONDARY, lw=1.2)
    _karrow(ax, (x_xor1, ym + 0.5), (x_xor1, ym + 0.18), color=SECONDARY, lw=1.2)
    _karrow(ax, (x_xor2, ym + 0.5), (x_xor2, ym + 0.18), color=SECONDARY, lw=1.2)
    ax.text(5.95, 4.45, "反馈 = $r_3$（最高位）", va="center", fontsize=8.8, color=SECONDARY)
    ax.text(0.1, 5.05,
            "$g(x)=x^4+x+1$：$x^4$ 项决定反馈取 $r_3$；$x$ 项决定反馈再接到 $r_0$ 与 $r_1$ 之间",
            fontsize=8.8, color="#333333")

    # 逐拍状态表
    in_bits = ["1", "0", "1", "1", "0", "0", "0", "0"]
    rems = ["0001", "0010", "0101", "1011", "0101", "1010", "0111", "1110"]
    cw, ch, pitch = 0.72, 0.42, 0.76
    sx, y1, y2 = 1.9, 2.3, 1.65
    ax.text(sx - 0.15, y1 + ch / 2, "移入位", ha="right", va="center", fontsize=8.6)
    ax.text(sx - 0.15, y2 + ch / 2, "余数 $r_3r_2r_1r_0$", ha="right", va="center", fontsize=8.6)
    for i, (b, rem) in enumerate(zip(in_bits, rems)):
        x = sx + i * pitch
        pad = i >= 4
        ax.add_patch(Rectangle((x, y1), cw, ch, facecolor="#F4F4F4" if pad else "#DCEEF8",
                               edgecolor=GREY if pad else PRIMARY, lw=1.0))
        ax.text(x + cw / 2, y1 + ch / 2, b, ha="center", va="center", fontsize=9.0)
        hit = i == 7
        ax.add_patch(Rectangle((x, y2), cw, ch, facecolor="#FBE3D6" if hit else "#FFFFFF",
                               edgecolor=ORANGE if hit else "#333333", lw=1.6 if hit else 0.9))
        ax.text(x + cw / 2, y2 + ch / 2, rem, ha="center", va="center", fontsize=7.8,
                color=SECONDARY if hit else "#333333")
    ax.text(sx + 5.5 * pitch, 2.85, "补 4 个 0（$n-k=4$）", ha="center", fontsize=8.3, color=GREY)

    ax.text(8.35, 2.45, "余数 1110 附在数据后", fontsize=8.6, color=SECONDARY)
    ax.text(8.35, 2.05, "发送码字：1011 1110", fontsize=8.6, color="#333333")
    ax.text(8.35, 1.65, "接收端整帧移入：", fontsize=8.6, color="#333333")
    ax.text(8.35, 1.25, "余数为 0 判无错，", fontsize=8.6, color="#333333")
    ax.text(8.35, 0.85, "非 0 检出错误", fontsize=8.6, color="#333333")
    ax.text(0.1, 0.8, "每移入 1 位 = 乘 $x$ 再模 $g(x)$；4 个寄存器初值为 0", fontsize=8.6, color="#333333")
    ax.text(0.1, 0.3,
            "生成多项式阶数 $r$ 越高，可保证检出的突发错误越长（长度 $\\leq r$ 的突发错全能检出）",
            fontsize=8.6, color="#333333")
    ax.set_title("CRC 除法电路：移位寄存器 + 异或门按 $g(x)$ 连接，算出余数附在数据后",
                 fontsize=10.5)
    return save(fig, "5.18", "crc-lfsr", output_dir)


def _conv_encoder(output_dir: Path | None = None) -> Path:
    """4.1 (2,1,3) 卷积码编码器：两级移位寄存器 + 两个异或，输入 1011 输出 11100001。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=4.6)
    ax.set_xlim(0.0, 10.6)
    ax.set_ylim(0.0, 5.4)
    ax.axis("off")

    yreg = 2.85
    _karrow(ax, (0.55, yreg), (1.55, yreg))
    ax.text(0.08, yreg + 0.28, "$u$（输入）", fontsize=8.8)
    ax.plot([1.0], [yreg], "o", color="#333333", ms=4, zorder=5)
    _kbox(ax, 1.55, yreg - 0.32, 0.75, 0.64, "$a$", fontsize=10)
    _kbox(ax, 2.65, yreg - 0.32, 0.75, 0.64, "$b$", fontsize=10)
    _karrow(ax, (2.30, yreg), (2.65, yreg))
    ax.text(2.48, yreg + 0.52, "移位寄存器", ha="center", fontsize=8.5, color="#333333")

    _xor(ax, 2.15, 1.35)
    _xor(ax, 2.15, 4.0)
    # u 分支
    ax.plot([1.0, 1.0], [yreg, 1.35], color="#333333", lw=1.2)
    _karrow(ax, (1.0, 1.6), (1.0, 1.35))
    ax.plot([1.0, 1.98], [1.35, 1.35], color="#333333", lw=1.2)
    ax.plot([1.0, 1.0], [yreg, 4.0], color="#333333", lw=1.2)
    ax.plot([1.0, 1.98], [4.0, 4.0], color="#333333", lw=1.2)
    # a 抽头 -> v1
    ax.plot([1.925, 1.925], [yreg - 0.32, 1.52], color="#333333", lw=1.2)
    _karrow(ax, (1.925, 1.75), (1.925, 1.52))
    # b 抽头 -> v1 / v2
    ax.plot([3.025, 3.025], [yreg - 0.32, 1.35], color="#333333", lw=1.2)
    ax.plot([3.025, 2.32], [1.35, 1.35], color="#333333", lw=1.2)
    _karrow(ax, (2.55, 1.35), (2.32, 1.35))
    ax.plot([3.025, 3.025], [yreg + 0.32, 4.0], color="#333333", lw=1.2)
    ax.plot([3.025, 2.32], [4.0, 4.0], color="#333333", lw=1.2)
    _karrow(ax, (2.55, 4.0), (2.32, 4.0))
    # 输出
    ax.plot([2.15, 2.15, 4.6], [1.18, 0.7, 0.7], color=PRIMARY, lw=1.3)
    _karrow(ax, (4.4, 0.7), (4.6, 0.7), color=PRIMARY, lw=1.3)
    ax.text(4.75, 0.7, "$v_1$", va="center", fontsize=10, color=PRIMARY)
    ax.text(2.75, 0.98, "$v_1 = u\\oplus a\\oplus b$", fontsize=8.8, color=PRIMARY)
    ax.plot([2.15, 2.15, 4.6], [4.17, 4.78, 4.78], color=SECONDARY, lw=1.3)
    _karrow(ax, (4.4, 4.78), (4.6, 4.78), color=SECONDARY, lw=1.3)
    ax.text(4.75, 4.78, "$v_2$", va="center", fontsize=10, color=SECONDARY)
    ax.text(2.75, 4.38, "$v_2 = u\\oplus b$", fontsize=8.8, color=SECONDARY)
    ax.text(0.15, 0.2, "模 2 加法（异或）；每来 1 bit 寄存器右移一次", fontsize=8.5, color=GREY)

    # 右侧逐拍输出
    ax.text(5.55, 4.9, "逐拍输出（初态 $a=b=0$）", fontsize=9.3)
    ax.text(5.55, 4.35, "输入 $u$", fontsize=9)
    ax.text(5.55, 3.8, "输出 $v_1v_2$", fontsize=9)
    for i, (b, pair) in enumerate(zip(["1", "0", "1", "1"], ["11", "10", "00", "01"])):
        x = 7.0 + i * 0.72
        ax.add_patch(Rectangle((x, 4.25), 0.55, 0.4, facecolor="#DCEEF8", edgecolor=PRIMARY, lw=1.0))
        ax.text(x + 0.275, 4.45, b, ha="center", va="center", fontsize=9.5)
        ax.add_patch(Rectangle((x, 3.7), 0.55, 0.4, facecolor="#FBE3D6", edgecolor=SECONDARY, lw=1.0))
        ax.text(x + 0.275, 3.9, pair, ha="center", va="center", fontsize=9.0)
    ax.text(5.55, 3.1, "串行输出：11 10 00 01 $\\to$ 11100001", fontsize=9)
    ax.text(5.55, 2.55, "若末尾补 2 个 0 使状态归零，", fontsize=8.8, color="#333333")
    ax.text(5.55, 2.1, "再输出 01 11（共 6 组、12 bit）", fontsize=8.8, color="#333333")
    ax.text(5.55, 1.4, "约束长度 $N=m+1=3$，码率 $R_c=1/2$", fontsize=8.8, color=PRIMARY)
    ax.set_title("(2,1,3) 卷积码编码器：每输入 1 bit 输出 2 bit", fontsize=10.5)
    return save(fig, "5.18", "conv-encoder", output_dir)


def _soft_hard_decision(output_dir: Path | None = None) -> Path:
    """4.3 硬判决只看正负丢掉幅度；软判决保留接收值大小作为可信度。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)
    ax1.axvspan(-3.2, 0, color="#DCEEF8", lw=0)
    ax1.axvspan(0, 3.2, color="#FBE3D6", lw=0)
    ax1.axhline(0, color=GREY, lw=1.0)
    ax1.axvline(0, color="#333333", lw=1.3, ls="--")
    pts = [(-2.2, "判 0，很确定", "below", SECONDARY),
           (-0.35, "判 0，把握小", "below", SECONDARY),
           (0.4, "判 1，把握小", "above", PRIMARY),
           (2.4, "判 1，很确定", "above", PRIMARY)]
    for x, lab, where, color in pts:
        ax1.plot([x], [0], "o", color=color, ms=8, zorder=4)
        if where == "above":
            ax1.text(x, 0.14, lab, ha="center", va="bottom", fontsize=8.3, color="#333333")
        else:
            ax1.text(x, -0.14, lab, ha="center", va="top", fontsize=8.3, color="#333333")
    ax1.text(-1.6, 0.68, "判决为 0", ha="center", fontsize=9.5, color=SECONDARY)
    ax1.text(1.6, 0.68, "判决为 1", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(0.08, -0.68, "门限 0", fontsize=8.3, color="#333333")
    ax1.set_xlim(-3.2, 3.2)
    ax1.set_ylim(-0.85, 0.9)
    ax1.set_yticks([])
    ax1.set_xlabel("接收值 $y$")
    ax1.set_title("硬判决：只留 0/1，丢掉离门限多远", fontsize=9.8)

    vals = [(-2.2, "判 0，很确定", SECONDARY), (-0.35, "判 0，不确定", SECONDARY),
            (0.4, "判 1，不确定", PRIMARY), (2.4, "判 1，很确定", PRIMARY)]
    ys = np.arange(4)
    ax2.barh(ys, [v[0] for v in vals], color=[v[2] for v in vals], height=0.55, alpha=0.8)
    ax2.axvline(0, color="#333333", lw=1.0)
    ax2.set_yticks(ys, [v[1] for v in vals], fontsize=8.5)
    for y, v in zip(ys, vals):
        ax2.text(v[0] + (0.12 if v[0] > 0 else -0.12), y, "%+.2f" % v[0],
                 va="center", ha="left" if v[0] > 0 else "right", fontsize=8.5)
    ax2.set_xlim(-3.2, 3.2)
    ax2.set_ylim(-0.7, 3.9)
    ax2.set_xlabel("软度量 $y$（BPSK 下与 LLR 成正比）")
    ax2.set_title("软判决：幅度越大越可信，直接进度量", fontsize=9.8)
    ax2.grid(True, axis="x", ls="--")
    ax2.text(0.0, 3.62, "软判决相对硬判决约多 2 dB 增益", ha="center", fontsize=8.3, color=ACCENT)
    return save(fig, "5.18", "soft-hard-decision", output_dir)


def _block_interleaver(output_dir: Path | None = None) -> Path:
    """5.1 块交织器：按行写入、按列读出；4 连发突发错被拆成 4 个码字各 1 bit。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    ax.set_xlim(0.0, 12.4)
    ax.set_ylim(0.0, 5.9)
    ax.axis("off")

    rows, cols = 4, 6
    w, h = 0.74, 0.54
    gx, gy = 0.55, 2.75
    row_names = ["A", "B", "C", "D"]
    ax.text(gx + cols * w / 2, gy + rows * h + 0.3, "写入：按行（每行一个码字）",
            ha="center", fontsize=9.2)
    for r in range(rows):
        y = gy + (rows - 1 - r) * h
        ax.text(gx - 0.12, y + h / 2, "码字 " + row_names[r], ha="right", va="center", fontsize=8.8)
        for c in range(cols):
            x = gx + c * w
            burst = c == 1
            ax.add_patch(Rectangle((x, y), w, h,
                                   facecolor="#FBE3D6" if burst else ("#DCEEF8" if r % 2 == 0 else "#EEF6FC"),
                                   edgecolor=SECONDARY if burst else PRIMARY,
                                   lw=1.4 if burst else 0.9))
            ax.text(x + w / 2, y + h / 2, "%s%d" % (row_names[r], c + 1),
                    ha="center", va="center", fontsize=8.0)

    sx, sy = 5.9, 3.95
    sw, sh = 0.5, 0.5
    ax.text(sx, 5.4, "读出：按列（发送顺序）", fontsize=9.2)
    seq = []
    for c in range(3):
        for r in range(rows):
            seq.append("%s%d" % (row_names[r], c + 1))
    for i, tag in enumerate(seq):
        x = sx + i * sw
        burst = 4 <= i < 8
        ax.add_patch(Rectangle((x, sy), sw, sh,
                               facecolor="#FBE3D6" if burst else "#FFFFFF",
                               edgecolor=SECONDARY if burst else "#333333",
                               lw=1.3 if burst else 0.9))
        ax.text(x + sw / 2, sy + sh / 2, tag, ha="center", va="center", fontsize=7.2)
    ax.annotate("", xy=(sx + 8 * sw, sy + sh + 0.12), xytext=(sx + 4 * sw, sy + sh + 0.12),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(sx + 6 * sw, sy + sh + 0.28, "连续 4 bit 突发错", ha="center", fontsize=8.3,
            color=SECONDARY)
    _karrow(ax, (5.05, 4.2), (5.82, 4.2))

    ax.text(0.4, 1.95, "解交织：接收端把序列重新按行放回 4 个码字", fontsize=9)
    ax.text(0.4, 1.45, "结果：连续 4 bit 突发错（A2 B2 C2 D2）被拆成 4 个码字各错 1 bit",
            fontsize=9, color=PRIMARY)
    ax.text(0.4, 0.85, "对比：不交织时 4 个错集中在 1 个码字里，可能超出它的纠错能力",
            fontsize=8.8, color="#333333")
    ax.text(0.4, 0.35, "代价：发送端要等一整块写入后再按列读出，引入处理时延",
            fontsize=8.8, color="#333333")
    ax.set_title("块交织器：按行写入、按列读出，把突发错拆成随机错", fontsize=10.5)
    return save(fig, "5.18", "block-interleaver", output_dir)


def _turbo_code(output_dir: Path | None = None) -> Path:
    """5.2 Turbo 码：两个 RSC 并行级联 + 交织器；译码端两个 DEC 交换外信息迭代。"""
    fig, axes = panel_grid(2, ncols=1, width=10.2, height=2.9)

    ax = axes[0]
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 3.0)
    ax.axis("off")
    ax.text(0.1, 2.65, "编码：两个 RSC 并行工作，交织器让两路看到不同顺序，从两个角度保护同一组信息",
            fontsize=8.6, color=PRIMARY)
    ax.text(0.1, 1.95, "$u$", fontsize=10.5, va="center")
    _karrow(ax, (0.45, 1.95), (1.15, 1.95))
    ax.plot([0.78], [1.95], "o", color="#333333", ms=4, zorder=5)
    _kbox(ax, 1.15, 1.55, 1.9, 0.8, "RSC1\n递归系统卷积码", fontsize=8.6)
    _kbox(ax, 1.15, 0.35, 1.9, 0.62, "交织器（打乱顺序）", face="#FFF4E0", edge=ORANGE, fontsize=8.6)
    _kbox(ax, 3.55, 0.35, 1.7, 0.62, "RSC2", fontsize=8.8)
    ax.plot([0.78, 0.78], [1.95, 0.66], color="#333333", lw=1.2)
    _karrow(ax, (0.78, 0.85), (0.78, 0.66))
    _karrow(ax, (0.78, 0.66), (1.15, 0.66))
    _karrow(ax, (3.05, 0.66), (3.55, 0.66))
    _kbox(ax, 5.75, 1.15, 1.8, 1.1, "删余 + 复用\n输出 $x, p_1, p_2$", face="#E8F5EE",
          edge=GREEN, fontsize=8.4)
    _karrow(ax, (3.05, 1.95), (5.75, 1.95))
    ax.text(4.35, 2.12, "$x, p_1$", ha="center", fontsize=9)
    ax.plot([5.25, 5.55, 5.55], [0.66, 0.66, 1.15], color="#333333", lw=1.2)
    _karrow(ax, (5.55, 0.95), (5.55, 1.15))
    ax.text(5.72, 0.8, "$p_2$", fontsize=9)
    _karrow(ax, (7.55, 1.7), (8.35, 1.7))
    ax.text(8.45, 1.7, "发送序列", va="center", fontsize=9.5)
    ax.set_title("Turbo 编码器", fontsize=10)

    ax = axes[1]
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 3.0)
    ax.axis("off")
    ax.text(0.1, 2.85, "译码：两个 DEC 来回交换外信息，迭代 3~5 轮后输出硬判决",
            fontsize=8.6, color=PRIMARY)
    _kbox(ax, 1.3, 1.1, 1.8, 0.9, "DEC1\n软输入软输出", fontsize=8.6)
    _kbox(ax, 5.5, 1.1, 1.8, 0.9, "DEC2\n软输入软输出", fontsize=8.6)
    _kbox(ax, 3.4, 2.1, 1.5, 0.55, "交织器", face="#FFF4E0", edge=ORANGE, fontsize=8.6)
    _kbox(ax, 3.4, 0.35, 1.5, 0.55, "解交织", face="#FFF4E0", edge=ORANGE, fontsize=8.6)
    _karrow(ax, (0.4, 1.55), (1.3, 1.55))
    ax.text(0.15, 1.78, "$x, p_1$", fontsize=8.8)
    # DEC1 -> 交织器 -> DEC2（上路径）
    ax.plot([2.2, 2.2, 3.4], [2.0, 2.375, 2.375], color="#333333", lw=1.2)
    _karrow(ax, (3.2, 2.375), (3.4, 2.375))
    ax.plot([4.9, 6.4, 6.4], [2.375, 2.375, 2.0], color="#333333", lw=1.2)
    _karrow(ax, (6.4, 2.2), (6.4, 2.0))
    ax.text(2.85, 2.56, "外信息（软值）", ha="center", fontsize=8.3, color=SECONDARY)
    # DEC2 -> 解交织 -> DEC1（下路径）
    ax.plot([5.8, 5.8, 4.9], [1.1, 0.625, 0.625], color="#333333", lw=1.2)
    _karrow(ax, (5.2, 0.625), (4.9, 0.625))
    ax.plot([3.4, 2.2, 2.2], [0.625, 0.625, 1.1], color="#333333", lw=1.2)
    _karrow(ax, (2.2, 0.85), (2.2, 1.1))
    ax.text(4.15, 0.12, "外信息（软值）", ha="center", fontsize=8.3, color=SECONDARY)
    # DEC2 输入与输出
    _karrow(ax, (8.3, 1.85), (7.3, 1.85))
    ax.text(8.4, 1.85, "$x, p_2$", va="center", fontsize=8.8)
    ax.plot([6.9, 6.9, 8.0], [1.1, 0.75, 0.75], color=GREEN, lw=1.3)
    _karrow(ax, (7.85, 0.75), (8.0, 0.75), color=GREEN, lw=1.3)
    ax.text(8.1, 0.75, "硬判决输出", va="center", fontsize=8.8, color=GREEN)
    ax.set_title("Turbo 迭代译码", fontsize=10)
    return save(fig, "5.18", "turbo-code", output_dir)


def _coding_map(output_dir: Path | None = None) -> Path:
    """6. 工程应用：常见信道编码与典型场景对应。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=4.6)
    ax.set_xlim(0.0, 12.0)
    ax.set_ylim(0.0, 5.7)
    ax.axis("off")
    items = [
        ("CRC", "检错强、实现简单", "网络数据帧检错 + ARQ 重传", PRIMARY),
        ("BCH / RS 码", "纠随机错 / 突发错", "存储与高速接口（RAID、NAND）", GREEN),
        ("Turbo 码", "并行级联 + 迭代译码", "3G / 4G 数据信道", ORANGE),
        ("LDPC 码", "稀疏校验 + 置信传播", "Wi-Fi / LTE / 5G 数据信道", SKY),
        ("Polar 码", "信道极化 + SC/SCL", "5G 控制信道", SECONDARY),
    ]
    y0 = 4.85
    for i, (name, feat, app, color) in enumerate(items):
        y = y0 - i * 0.92
        _kbox(ax, 0.25, y - 0.32, 2.15, 0.64, name, face="#FFFFFF", edge=color, fontsize=9.5)
        _kbox(ax, 4.55, y - 0.32, 3.0, 0.64, feat, face="#F4F4F4", edge=GREY, fontsize=8.8)
        _kbox(ax, 9.05, y - 0.32, 2.75, 0.64, app, face="#EAF2F8", edge=color, fontsize=8.5)
        _karrow(ax, (2.42, y), (4.53, y), color=color)
        _karrow(ax, (7.57, y), (9.03, y), color=color)
    ax.text(1.32, y0 + 0.62, "码型", ha="center", fontsize=9.5, color="#333333")
    ax.text(6.05, y0 + 0.62, "特点", ha="center", fontsize=9.5, color="#333333")
    ax.text(10.42, y0 + 0.62, "典型应用", ha="center", fontsize=9.5, color="#333333")
    ax.text(0.25, 0.42,
            "共同点：用冗余位（码率 $R_c=k/n<1$）换纠错增益；软判决 + 迭代译码让实际系统逼近香农容量",
            fontsize=8.8, color=PRIMARY)
    ax.text(0.25, 0.02,
            "折中：冗余越多纠错越强，但占带宽、降有效速率；码率与纠错增益要按信道质量选",
            fontsize=8.8, color="#333333")
    ax.set_title("工程版图：不同信道编码用在什么场景", fontsize=10.5)
    return save(fig, "5.18", "coding-map", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _hamming_grid(output_dir),
        _trellis(output_dir),
        _arq_fec_harq(output_dir),
        _codeword_balls(output_dir),
        _linear_block_code(output_dir),
        _syndrome_table(output_dir),
        _hamming_decode_walk(output_dir),
        _cyclic_shift(output_dir),
        _crc_lfsr(output_dir),
        _conv_encoder(output_dir),
        _soft_hard_decision(output_dir),
        _block_interleaver(output_dir),
        _turbo_code(output_dir),
        _coding_map(output_dir),
    ]
