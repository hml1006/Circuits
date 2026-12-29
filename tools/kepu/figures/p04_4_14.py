"""4.14 版图设计：CMOS 剖面层次与共质心匹配。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.14"]


def _rect(ax, x, y, w, h, fc, ec, lw=1.0, ls="-"):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec,
                           linewidth=lw, linestyle=ls))


def _cross_section(ax):
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("CMOS 反相器剖面：从衬底到 M1 的层次", fontsize=10)

    _rect(ax, 0.3, 0.5, 9.6, 1.5, "#F2F2F2", "#888888")
    _rect(ax, 5.4, 1.5, 4.4, 1.0, "#FFF3C4", "#C9A227")
    ax.text(7.6, 1.85, "N 阱", ha="center", va="center", fontsize=8.5)
    ax.text(2.2, 0.9, "P 衬底", ha="center", va="center", fontsize=8.5)

    # 有源区（源/漏）
    for x in (1.2, 3.3, 6.0, 8.1):
        _rect(ax, x, 1.95, 1.0, 0.32, "#CDEBDD", ACCENT)
    ax.text(1.7, 2.11, "N+", ha="center", va="center", fontsize=7.5)
    ax.text(3.8, 2.11, "N+", ha="center", va="center", fontsize=7.5)
    ax.text(6.5, 2.11, "P+", ha="center", va="center", fontsize=7.5)
    ax.text(8.6, 2.11, "P+", ha="center", va="center", fontsize=7.5)

    # 栅氧与多晶硅栅
    for x in (2.35, 7.15):
        _rect(ax, x, 1.95, 0.85, 0.06, "#E8D5F2", "#7B4F9D")
        _rect(ax, x, 2.01, 0.85, 0.72, "#F6D5D5", SECONDARY)
    ax.text(2.78, 2.37, "POLY", ha="center", va="center", fontsize=7.5)
    ax.text(7.58, 2.37, "POLY", ha="center", va="center", fontsize=7.5)

    # 接触孔
    for x in (1.6, 3.7, 6.4, 8.5):
        _rect(ax, x, 2.27, 0.22, 0.6, "#333333", "#333333")
    ax.text(0.35, 2.55, "CONT\n接触孔", ha="left", va="center", fontsize=7)

    # M1（每段只压在接触孔上，避免把源漏短接）
    for x in (1.25, 3.42, 6.05, 8.22):
        _rect(ax, x, 2.95, 0.8, 0.22, "#D6E4F5", PRIMARY)
    ax.text(1.65, 3.3, "M1", ha="center", va="center", fontsize=8)

    # 栅长与 M1 间距标注
    ax.annotate("", xy=(2.35, 3.85), xytext=(3.2, 3.85),
                arrowprops=dict(arrowstyle="<->", color="#444444", lw=1.0))
    ax.text(2.78, 4.02, "L（栅长）", ha="center", fontsize=8)
    ax.annotate("", xy=(4.25, 3.45), xytext=(6.02, 3.45),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["orange"], lw=1.0))
    ax.text(5.14, 3.62, "M1 最小间距", ha="center", fontsize=8,
            color=OKABE_ITO["orange"])

    ax.text(0.3, 4.85, "同一剖面里同时检查：宽度、间距、包围、延伸",
            ha="left", fontsize=8.5)


def _matching(ax):
    from matplotlib.patches import Rectangle

    ax.set_xlim(0, 6.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("共质心 ABBA：把梯度做成对称差", fontsize=10)

    ax.add_patch(Rectangle((0.55, 0.55), 5.0, 5.0, facecolor="#F4F4F4",
                           edgecolor="#999999", linewidth=1.0, linestyle="--"))
    ax.text(0.65, 5.72, "Dummy 环", fontsize=7.5, color="#666666")

    pattern = [
        ["A", "B", "B", "A"],
        ["B", "A", "A", "B"],
        ["B", "A", "A", "B"],
        ["A", "B", "B", "A"],
    ]
    size = 1.0
    x0, y0 = 1.0, 1.0
    colors = {"A": ("#D6E4F5", PRIMARY), "B": ("#FDE7D3", OKABE_ITO["orange"])}
    for row in range(4):
        for col in range(4):
            label = pattern[row][col]
            fc, ec = colors[label]
            ax.add_patch(Rectangle((x0 + col * size, y0 + (3 - row) * size),
                                   size, size, facecolor=fc, edgecolor=ec,
                                   linewidth=1.1))
            ax.text(x0 + col * size + size / 2, y0 + (3 - row) * size + size / 2,
                    label, ha="center", va="center", fontsize=9)

    ax.plot([3.0], [3.0], marker="+", markersize=12, color=SECONDARY, markeredgewidth=1.6)
    ax.text(3.0, 0.15, "A、B 质心重合于芯片中心，线性梯度相互抵消",
            ha="center", fontsize=7.8)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.14）：版图几何、规则、验证与寄生
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save

C_NW = ("#FFF3C4", "#C9A227")
C_AA = ("#CDEBDD", ACCENT)
C_POLY = ("#F6D5D5", SECONDARY)
C_CONT = ("#333333", "#333333")
C_M1 = ("#D6E4F5", PRIMARY)
C_VIA = ("#E8D5F2", "#7B4F9D")
C_M2 = ("#D8F0F4", "#2B8A9E")


def _frame(ax, xlim, ylim, title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)


def _layer(ax, x, y, w, h, pair, alpha=1.0, lw=1.0, z=2, ls="-"):
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=pair[0], edgecolor=pair[1],
                           lw=lw, ls=ls, alpha=alpha, zorder=z))


def _dim(ax, p0, p1, text, color="#333333", dx=0.0, dy=0.0, fs=8.5, ha="center", va="center"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.0, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2 + dx, (p0[1] + p1[1]) / 2 + dy, text,
            ha=ha, va=va, fontsize=fs, color=color)


def _tbox(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.4, tc="#222222", ls="-"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, lw=1.1, ls=ls, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, zorder=4)


def _fa(ax, p0, p1, color="#444444", lw=1.4, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0))


def _layout_layer_stack(output_dir: Path | None) -> Path:
    """2.1 版图层次：同一位置的各层图形叠起来，每层对应一张掩模。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.4)
    _frame(ax, (0, 11.6), (0, 8.8), "版图层次：同一位置叠起多层图形，每层对应一张掩模")
    _layer(ax, 0.8, 4.3, 4.6, 3.4, C_NW)
    _layer(ax, 1.3, 0.8, 3.6, 1.6, C_AA)
    _layer(ax, 1.3, 5.0, 3.6, 1.6, C_AA)
    _layer(ax, 2.7, 0.3, 0.8, 7.8, C_POLY, z=3)
    for x, y in ((1.5, 1.15), (3.7, 1.15), (1.5, 5.35), (3.7, 5.35)):
        _layer(ax, x, y, 0.9, 0.9, C_M1, z=5)
    for x, y in ((1.75, 1.35), (3.95, 1.35), (1.75, 5.55), (3.95, 5.55)):
        _layer(ax, x, y, 0.4, 0.5, C_CONT, z=6)
    ax.text(1.05, 7.35, "NW", fontsize=7.5, color="#8a6d00")
    ax.text(1.25, 0.5, "AA", fontsize=7.5, color="#1d6b4f")
    ax.text(3.62, 0.42, "POLY", fontsize=7.5, color=SECONDARY)
    ax.annotate("CONT", xy=(1.95, 1.85), xytext=(0.7, 3.1), fontsize=7.5,
                arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax.annotate("M1", xy=(4.15, 2.05), xytext=(4.9, 3.1), fontsize=7.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax.text(0.8, 8.4, "俯视：反相器的一段", fontsize=8, color="#555555")
    rows = [
        ("NW", C_NW, "N 阱：PMOS 所在的 N 型区域"),
        ("AA", C_AA, "有源区：形成沟道的区域"),
        ("POLY", C_POLY, "多晶硅：栅极与局部互连"),
        ("CONT", C_CONT, "接触孔：有源区到金属的连接"),
        ("M1", C_M1, "金属 1：第一层互连"),
        ("VIA1", C_VIA, "通孔 1：M1 到 M2 的连接"),
        ("M2", C_M2, "金属 2：第二层互连"),
    ]
    for i, (name, pair, desc) in enumerate(rows):
        y = 7.9 - i * 1.1
        _layer(ax, 6.2, y - 0.28, 0.7, 0.56, pair, lw=0.9)
        ax.text(7.05, y, name, fontsize=8.2, va="center")
        ax.text(8.0, y, desc, fontsize=8.2, va="center")
    ax.text(6.2, 0.35, "越靠后的层在制造里越晚出现；DRC 每一层都单独查", fontsize=7.8, color="#555555")
    return save(fig, "4.14", "layout-layer-stack", output_dir)


def _rule_chain(output_dir: Path | None) -> Path:
    """2.2 设计规则：从工艺能力到 DRC 的一条链。"""
    fig, (ax,) = panel_grid(1, width=9.0, height=3.4)
    _frame(ax, (0, 12.4), (0, 5.2), "设计规则从哪来、怎么用")
    _tbox(ax, 0.2, 3.3, 3.3, 1.4, "工艺能力\n光刻分辨率、刻蚀偏差、CMP 平坦度", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _tbox(ax, 4.55, 3.3, 3.3, 1.4, "晶圆厂设计规则\n宽度 / 间距 / 包围 / 延伸 / 密度", fs=8.2)
    _tbox(ax, 8.9, 3.3, 3.3, 1.4, "画版图\n每条边都按规则留尺寸", fs=8.2)
    _fa(ax, (3.5, 4.0), (4.55, 4.0))
    _fa(ax, (7.85, 4.0), (8.9, 4.0))
    _tbox(ax, 8.9, 0.6, 3.3, 1.4, "DRC 逐条量\n哪条规则、差多少", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _fa(ax, (10.55, 3.3), (10.55, 2.0))
    _tbox(ax, 4.55, 0.6, 3.3, 1.4, "有违例：改版图重跑\n几何不改，制造就做不出", fc="#FBE9E7", ec=SECONDARY, fs=8.2)
    _fa(ax, (8.9, 1.3), (7.85, 1.3))
    _tbox(ax, 0.2, 0.6, 3.3, 1.4, "0 违例：进 LVS\n再查是不是这个电路", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _fa(ax, (4.55, 1.3), (3.5, 1.3))
    ax.text(0.2, 0.12, "规则不是建议：是制造能稳定做出来的几何下限。", fontsize=8.5, color="#333333")
    return save(fig, "4.14", "design-rule-chain", output_dir)


def _lambda_rules(output_dir: Path | None) -> Path:
    """3.2 Lambda 设计规则：用 λ 网格量宽度、间距、包围。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.8)
    _frame(ax, (-0.6, 15.6), (-1.0, 10.4),
           "Lambda 规则：每格 = 1$\\lambda$（$\\lambda$ = L_min/2 = 0.05 $\\mu$m，2$\\lambda$ = 0.10 $\\mu$m）")
    for i in range(0, 16):
        ax.plot([i, i], [-0.8, 10.0], color="#E4E4E4", lw=0.6, zorder=0)
    for j in range(-1, 11):
        ax.plot([0, 15], [j, j], color="#E4E4E4", lw=0.6, zorder=0)
    _layer(ax, 0.5, 6.6, 3.0, 1.6, C_AA)
    _layer(ax, 6.5, 6.6, 3.0, 1.6, C_AA)
    _dim(ax, (0.5, 8.75), (3.5, 8.75), "AA 宽 3$\\lambda$", dy=0.35)
    _dim(ax, (3.5, 8.75), (6.5, 8.75), "AA 间距 3$\\lambda$", dy=0.35)
    ax.text(0.5, 6.15, "有源区", fontsize=8, color="#1d6b4f")
    _layer(ax, 0.5, 3.5, 2.0, 1.6, C_POLY)
    _layer(ax, 4.5, 3.5, 2.0, 1.6, C_POLY)
    _dim(ax, (0.5, 3.0), (2.5, 3.0), "宽 2$\\lambda$", dy=-0.38)
    _dim(ax, (2.5, 3.0), (4.5, 3.0), "间距 2$\\lambda$", dy=-0.38)
    ax.text(0.5, 5.25, "多晶硅", fontsize=8, color=SECONDARY)
    _layer(ax, 0.5, 0.4, 3.0, 1.0, C_M1)
    _layer(ax, 6.5, 0.4, 3.0, 1.0, C_M1)
    _dim(ax, (3.5, 1.8), (6.5, 1.8), "M1 间距 3$\\lambda$", dy=0.38)
    ax.text(0.5, 0.0, "金属 1", fontsize=8, color=PRIMARY)
    _layer(ax, 10.8, 3.2, 4.0, 4.0, C_AA)
    _layer(ax, 11.8, 4.2, 2.0, 2.0, C_CONT, z=4)
    _dim(ax, (10.8, 2.75), (11.8, 2.75), "包围 1$\\lambda$", dy=-0.38)
    ax.text(12.8, 8.15, "接触孔 2$\\lambda$ x 2$\\lambda$", ha="center", fontsize=8, color="#333333")
    ax.text(12.8, 7.45, "AA 包围 >= 1$\\lambda$", ha="center", fontsize=7.8, color="#333333")
    ax.text(0.2, -0.75, "换工艺只换 $\\lambda$，图形按 $\\lambda$ 的整数倍画，比例不变。",
            fontsize=8, color="#333333")
    return save(fig, "4.14", "lambda-rules", output_dir)


def _lvs_checks(output_dir: Path | None) -> Path:
    """4. LVS：版图提取网表与原理图网表比三类一致性。"""
    fig, (ax,) = panel_grid(1, width=10.0, height=4.6)
    _frame(ax, (0, 13.2), (0, 7.6), "LVS：从版图提取网表 A，再和原理图网表 B 比三类一致性")
    _tbox(ax, 0.2, 5.7, 2.5, 1.2, "版图 GDS\n多层几何图形", fc="#F4F4F4", ec=GREY, fs=8.2)
    _tbox(ax, 3.3, 5.7, 2.9, 1.2, "提取\n器件类型 / 尺寸 / 连接", fs=8.2)
    _tbox(ax, 6.8, 5.7, 1.7, 1.2, "网表 A", fs=8.5)
    _fa(ax, (2.7, 6.3), (3.3, 6.3))
    _fa(ax, (6.2, 6.3), (6.8, 6.3))
    _tbox(ax, 0.2, 3.9, 2.5, 1.2, "原理图\n电路连接", fc="#F4F4F4", ec=GREY, fs=8.2)
    _tbox(ax, 3.3, 3.9, 2.9, 1.2, "网表 B", fs=8.5)
    _fa(ax, (2.7, 4.5), (3.3, 4.5))
    _tbox(ax, 9.0, 4.5, 2.0, 1.7, "比较\n图同构\n器件/连接/端口", fc="#FFF4E0", ec=ORANGE, fs=8.2)
    _fa(ax, (8.5, 6.3), (9.0, 5.7))
    _fa(ax, (6.2, 4.5), (9.0, 4.9))
    _tbox(ax, 11.4, 5.7, 1.7, 1.2, "一致\nLVS 通过", fc="#E8F5EE", ec=GREEN, fs=8.2)
    _tbox(ax, 11.4, 3.4, 1.7, 1.2, "不一致\n回查版图", fc="#FBE9E7", ec=SECONDARY, fs=8.2)
    _fa(ax, (11.0, 5.6), (11.4, 6.2), color=GREEN)
    _fa(ax, (11.0, 5.1), (11.4, 4.1), color=SECONDARY)
    rows = [
        ("器件一致性", "提取出 1 个 NMOS + 1 个 PMOS，尺寸与网表一致"),
        ("连接一致性", "漏极共接 Y，源极分别接 VDD / VSS"),
        ("端口一致性", "A、Y、VDD、VSS 四个端口齐全"),
    ]
    ax.text(0.2, 3.1, "三类一致性（以反相器为例）", fontsize=8.8, color="#333333")
    for i, (k, v) in enumerate(rows):
        y = 2.5 - i * 0.72
        _layer(ax, 0.2, y - 0.3, 12.9, 0.62, ("#F5F8FA" if i % 2 == 0 else "#FFFFFF", "#DDDDDD"), lw=0.6, z=1)
        ax.text(0.45, y, k, fontsize=8.4, va="center", color=PRIMARY)
        ax.text(2.9, y, v, fontsize=8.2, va="center", color="#333333")
        ax.text(12.2, y, "一致", fontsize=8.4, va="center", color=GREEN)
    ax.text(0.2, 0.25, "若 M1 把漏极和源极短接：网表 A 少一个节点，LVS 报连接不一致。",
            fontsize=8.3, color=SECONDARY)
    return save(fig, "4.14", "lvs-three-checks", output_dir)


def _antenna_ratio(output_dir: Path | None) -> Path:
    """8.1 天线效应：长金属收集电荷，AR = A_metal / A_gate。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.0, width_ratios=[1.0, 1.05])
    _frame(ax1, (0, 5.4), (0, 4.9), "刻蚀时：长金属收集电荷，经栅极冲进栅氧")
    _layer(ax1, 0.3, 0.4, 4.8, 1.0, ("#F0F0F0", "#888888"))
    ax1.text(1.4, 0.9, "硅衬底", ha="center", va="center", fontsize=8, color="#555555")
    _layer(ax1, 2.1, 1.4, 1.2, 0.1, ("#E8D5F2", "#7B4F9D"), lw=0.8)
    _layer(ax1, 2.1, 1.5, 1.2, 0.55, C_POLY)
    ax1.text(2.7, 1.78, "栅", ha="center", va="center", fontsize=7.5)
    _layer(ax1, 2.45, 2.05, 0.5, 0.45, C_CONT, z=4)
    _layer(ax1, 0.5, 2.5, 4.4, 0.25, C_M1)
    ax1.text(0.55, 2.92, "长金属线（面积 $A_{metal}$）", fontsize=8, color=PRIMARY)
    _layer(ax1, 0.3, 3.5, 4.8, 1.1, ("#F0E8F5", "#9B72B0"), alpha=0.55)
    ax1.text(2.7, 4.35, "等离子体：电荷被金属收集", ha="center", fontsize=8, color="#6a4a80")
    for x in (1.2, 2.0, 3.4, 4.2):
        ax1.annotate("", xy=(x, 2.8), xytext=(x, 3.45),
                     arrowprops=dict(arrowstyle="-|>", color="#6a4a80", lw=0.9))
    ax1.annotate("", xy=(2.7, 1.55), xytext=(2.7, 2.05),
                 arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.3))
    ax1.plot([2.7], [1.45], "*", color=SECONDARY, ms=13)
    ax1.annotate("栅压升过 V_bd：栅氧击穿", xy=(2.85, 1.45), xytext=(3.0, 0.75), fontsize=7.8,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.text(0.3, 0.08, "$A_{gate}$ = 栅面积（沟道宽 x 长）", fontsize=7.8, color="#333333")

    _frame(ax2, (0, 6.2), (0, 4.9), "天线比率 AR = 连到栅的金属面积 / 栅面积")
    _layer(ax2, 0.4, 3.9, 4.6, 0.55, C_M1)
    ax2.text(2.7, 4.68, "金属俯视：$A_{metal}$ = W_m x L_m", ha="center", fontsize=8, color=PRIMARY)
    _dim(ax2, (0.4, 3.6), (5.0, 3.6), "L_m = 15 $\\mu$m，W_m = 0.10 $\\mu$m", dy=-0.3)
    _layer(ax2, 0.9, 2.35, 1.5, 0.8, C_POLY)
    ax2.text(1.65, 2.75, "栅", ha="center", va="center", fontsize=8)
    ax2.text(2.6, 2.75, "W_g = 0.10 $\\mu$m", fontsize=7.8, va="center")
    ax2.text(2.6, 2.3, "L_g = 0.05 $\\mu$m", fontsize=7.8, va="center")
    ax2.text(0.4, 1.55, "$A_{metal}$ = 0.10 x 15 = 1.5 $\\mu$m$^2$", fontsize=8.4)
    ax2.text(0.4, 1.1, "$A_{gate}$ = 0.10 x 0.05 = 0.005 $\\mu$m$^2$", fontsize=8.4)
    ax2.text(0.4, 0.62, "AR = 1.5 / 0.005 = 300（本例工艺上限 300）", fontsize=8.4, color=PRIMARY)
    ax2.text(0.4, 0.16, "L_m = 20 $\\mu$m 时 AR = 400，超限", fontsize=8.4, color=SECONDARY)
    return save(fig, "4.14", "antenna-charge-ratio", output_dir)


def _antenna_fixes(output_dir: Path | None) -> Path:
    """8.2 天线效应预防：跳线、二极管、栅极保护三种修法。"""
    fig, axes = panel_grid(3, width=3.4, height=3.4)
    titles = ["跳线法：长线改走高层", "二极管插入：给电荷一条地路", "栅极保护：二极管贴近栅极"]
    for ax, title in zip(axes, titles):
        _frame(ax, (0, 4.6), (-0.3, 3.5), title)

    ax = axes[0]
    _layer(ax, 0.3, 0.4, 4.0, 0.6, ("#F0F0F0", "#888888"))
    _layer(ax, 1.7, 1.0, 0.7, 0.35, C_POLY)
    ax.text(2.05, 1.17, "栅", ha="center", va="center", fontsize=7)
    ax.plot([2.05, 2.05], [1.35, 1.7], color="#333333", lw=1.2)
    ax.plot([0.6, 2.05], [1.7, 1.7], color=PRIMARY, lw=2.2)
    ax.text(0.65, 1.9, "M1 只剩 2 $\\mu$m", fontsize=7.5, color=PRIMARY)
    ax.plot([2.05, 2.05], [1.7, 2.6], color="#333333", lw=0.9, ls=":")
    ax.plot([2.05, 4.1], [2.6, 2.6], color="#2B8A9E", lw=2.2)
    ax.plot([2.05], [2.6], "s", color="#333333", ms=5)
    ax.text(3.1, 2.85, "M2 走长线", fontsize=7.5, color="#2B8A9E", ha="center")
    ax.text(0.15, 0.05, "AR：400 降到 0.1x2/0.005 = 40", fontsize=7.6, color=GREEN)

    ax = axes[1]
    _layer(ax, 0.3, 0.4, 4.0, 0.6, ("#F0F0F0", "#888888"))
    _layer(ax, 0.8, 1.0, 0.6, 0.35, C_POLY)
    ax.plot([1.1, 1.1], [1.35, 2.2], color="#333333", lw=1.2)
    ax.plot([1.1, 4.1], [2.2, 2.2], color=PRIMARY, lw=2.2)
    ax.plot([2.8, 2.8], [2.2, 1.75], color="#333333", lw=1.1)
    ax.fill([2.55, 3.05, 2.8], [1.75, 1.75, 1.4], color=SKY, edgecolor=PRIMARY)
    ax.plot([2.55, 3.05], [1.35, 1.35], color="#333333", lw=1.4)
    ax.plot([2.8, 2.8], [1.35, 1.05], color="#333333", lw=1.1)
    ax.text(3.2, 1.55, "反偏二极管", fontsize=7.5, color=PRIMARY)
    ax.text(0.15, 0.05, "电荷经二极管泄放到地，栅压钳在约 0.7 V", fontsize=7.4, color=GREEN)

    ax = axes[2]
    _layer(ax, 0.3, 0.4, 4.0, 0.6, ("#F0F0F0", "#888888"))
    _layer(ax, 1.0, 1.0, 0.6, 0.35, C_POLY)
    ax.plot([1.3, 1.3], [1.35, 2.2], color="#333333", lw=1.2)
    ax.plot([1.3, 4.1], [2.2, 2.2], color=PRIMARY, lw=2.2)
    ax.plot([1.6, 1.6], [2.2, 1.8], color="#333333", lw=1.1)
    ax.fill([1.4, 1.8, 1.6], [1.8, 1.8, 1.45], color=SKY, edgecolor=PRIMARY)
    ax.plot([1.4, 1.8], [1.4, 1.4], color="#333333", lw=1.4)
    ax.plot([1.6, 1.6], [1.4, 1.1], color="#333333", lw=1.1)
    ax.text(2.15, 1.35, "保护二极管贴近栅极", fontsize=7.5, color=PRIMARY)
    ax.text(0.15, 0.05, "泄放路径最短，栅压最先被钳住", fontsize=7.6, color=GREEN)
    return save(fig, "4.14", "antenna-fix-options", output_dir)


def _latchup_measures(output_dir: Path | None) -> Path:
    """9.1 版图级预防：保护环、接触密度、间距、SOI。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.8)
    _frame(ax, (0, 14.4), (0, 7.6), "闩锁预防的版图措施：保护环围住器件、接触打密、NMOS 与 PMOS 拉开")
    _layer(ax, 0.3, 1.9, 13.8, 5.2, ("#F4F4F4", "#AAAAAA"))
    ax.text(0.45, 2.0, "P 型衬底", fontsize=7.8, color="#666666")
    # NMOS 及其 P+ 保护环
    _layer(ax, 1.0, 2.5, 5.4, 4.2, ("#FBE9E1", "#B5562E"), lw=1.1)
    _layer(ax, 1.5, 3.0, 4.4, 3.2, ("#F4F4F4", "#B5562E"), lw=0.8)
    _layer(ax, 2.3, 3.3, 2.8, 2.0, C_AA)
    _layer(ax, 3.2, 3.0, 0.7, 2.6, C_POLY, z=3)
    ax.text(4.5, 4.95, "NMOS", ha="center", fontsize=8.5)
    # PMOS 及其 N+ 保护环
    _layer(ax, 8.2, 2.5, 5.4, 4.2, ("#CDEBDD", "#2B6E9E"), lw=1.1)
    _layer(ax, 8.7, 3.0, 4.4, 3.2, ("#DCE8F2", "#2B6E9E"), lw=0.8)
    _layer(ax, 9.5, 3.3, 2.8, 2.0, C_AA)
    _layer(ax, 10.4, 3.0, 0.7, 2.6, C_POLY, z=3)
    ax.text(11.7, 4.95, "PMOS", ha="center", fontsize=8.5)
    # 保护环上密排接触孔
    for dx in (0.0, 7.2):
        for y in (2.85, 3.85, 4.85, 5.85):
            _layer(ax, 1.08 + dx, y, 0.34, 0.34, C_CONT, z=4)
            _layer(ax, 5.98 + dx, y, 0.34, 0.34, C_CONT, z=4)
        for x in (1.9, 3.0, 4.1, 5.2):
            _layer(ax, x + dx, 2.63, 0.34, 0.34, C_CONT, z=4)
            _layer(ax, x + dx, 6.23, 0.34, 0.34, C_CONT, z=4)
    # 少子收集
    ax.annotate("", xy=(1.6, 4.6), xytext=(2.25, 4.6),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2))
    ax.text(1.95, 4.9, "空穴", ha="center", fontsize=7.2, color=SECONDARY)
    ax.annotate("", xy=(13.2, 4.6), xytext=(12.55, 4.6),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.2))
    ax.text(12.85, 4.9, "电子", ha="center", fontsize=7.2, color=PRIMARY)
    ax.text(3.7, 2.15, "P+ 保护环（接 GND）", ha="center", fontsize=7.6, color="#B5562E")
    ax.text(10.9, 2.15, "N+ 保护环（接 VDD）", ha="center", fontsize=7.6, color="#2B6E9E")
    _dim(ax, (6.4, 4.1), (8.2, 4.1), "保持间距", color="#333333", dy=0.32, fs=7.8)
    notes = [
        "(1) 保护环：P+ 环围 NMOS、N+ 环围 PMOS，收集少子并降低衬底 / 阱电阻",
        "(2) 增加接触密度：环上密排接触孔，寄生电阻更小，寄生 BJT 更难被正偏",
        "(3) 保持间距：NMOS 与 PMOS 拉开，减少互相触发    (4) SOI：绝缘层隔开器件，从根源消除（不是版图手段）",
    ]
    for i, t in enumerate(notes):
        ax.text(0.3, 1.5 - i * 0.5, t, fontsize=7.8, color="#333333")
    return save(fig, "4.14", "latchup-layout-measures", output_dir)


def _guard_ring_dims(output_dir: Path | None) -> Path:
    """9.2 保护环设计：W_guard >= 3λ，S_guard <= 5λ。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=4.6, width_ratios=[1.0, 1.1])
    _frame(ax1, (-0.6, 17.6), (-1.0, 19.4), "保护环版图：每格 = 1$\\lambda$")
    for i in range(0, 18):
        ax1.plot([i, i], [-0.6, 18.6], color="#E6E6E6", lw=0.5, zorder=0)
    for j in range(0, 19):
        ax1.plot([0, 17], [j, j], color="#E6E6E6", lw=0.5, zorder=0)
    _layer(ax1, 0, 0, 3, 17, ("#FBE9E1", "#B5562E"), lw=1.0)
    _layer(ax1, 14, 0, 3, 17, ("#FBE9E1", "#B5562E"), lw=1.0)
    _layer(ax1, 0, 0, 17, 3, ("#FBE9E1", "#B5562E"), lw=1.0)
    _layer(ax1, 0, 14, 17, 3, ("#FBE9E1", "#B5562E"), lw=1.0)
    _layer(ax1, 8, 8, 4, 4, C_AA)
    _layer(ax1, 9, 6.5, 2, 7, C_POLY, z=3)
    for x in (1.0, 4.0, 7.0, 10.0, 13.0):
        _layer(ax1, x, 1.0, 1.0, 1.0, C_CONT, z=4)
        _layer(ax1, x, 15.0, 1.0, 1.0, C_CONT, z=4)
    for y in (4.0, 7.0, 10.0, 13.0):
        _layer(ax1, 1.0, y, 1.0, 1.0, C_CONT, z=4)
        _layer(ax1, 15.0, y, 1.0, 1.0, C_CONT, z=4)
    _dim(ax1, (2.5, 14.0), (2.5, 17.0), "W_guard >= 3$\\lambda$", dy=1.1, fs=7.8)
    _dim(ax1, (3.0, 10.0), (8.0, 10.0), "S_guard <= 5$\\lambda$", dy=0.9, fs=7.8)
    ax1.annotate("NMOS", xy=(8.3, 11.8), xytext=(3.2, 13.6), fontsize=8, color="#333333",
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=0.8))
    ax1.text(0.0, -0.65, "P+ 保护环（接 GND）：环宽取 3$\\lambda$，环到有源区取 5$\\lambda$",
             fontsize=7.6, color="#B5562E")

    _frame(ax2, (0, 10.6), (-0.4, 6.4), "剖面：少子被保护环收走，寄生 BJT 起不来")
    _layer(ax2, 0.3, 0.5, 10.0, 2.6, ("#F0F0F0", "#888888"))
    ax2.text(5.6, 0.9, "P 型衬底（寄生电阻 R_sub）", ha="center", fontsize=8, color="#555555")
    _layer(ax2, 0.6, 3.1, 1.3, 0.6, ("#FBE9E1", "#B5562E"))
    ax2.text(1.25, 4.0, "P+ 环（GND）", ha="center", fontsize=7.8, color="#B5562E")
    _layer(ax2, 3.4, 3.1, 1.2, 0.6, C_AA)
    _layer(ax2, 6.4, 3.1, 1.2, 0.6, C_AA)
    _layer(ax2, 4.6, 3.1, 1.8, 0.1, ("#E8D5F2", "#7B4F9D"), lw=0.8)
    _layer(ax2, 4.6, 3.2, 1.8, 0.7, C_POLY)
    ax2.text(5.5, 3.55, "栅", ha="center", va="center", fontsize=7.5)
    ax2.text(4.0, 2.82, "N+ 源", ha="center", fontsize=7.3)
    ax2.text(7.0, 2.82, "N+ 漏", ha="center", fontsize=7.3)
    for x0, x1, y0 in ((3.4, 1.9, 2.0), (4.4, 2.1, 1.7)):
        ax2.annotate("", xy=(x1, 2.9), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.2,
                                     connectionstyle="arc3,rad=0.25"))
    ax2.text(0.4, 1.45, "空穴（少子）被 P+ 环收走", fontsize=7.8, color=SECONDARY)
    ax2.text(0.3, 5.85, "少子一到环就被 GND 吸走，寄生 NPN 的发射结无法正偏", fontsize=7.8, color="#333333")
    ax2.text(0.3, 5.35, "环上密排接触孔，把 R_sub 压小", fontsize=7.8, color="#333333")
    ax2.text(0.3, 4.75, "W_guard 决定收集能力，S_guard 决定收集距离", fontsize=7.8, color="#333333")
    return save(fig, "4.14", "guard-ring-dimensions", output_dir)


def _esd_structures(output_dir: Path | None) -> Path:
    """10.2 常见 ESD 结构：GGNMOS、二极管串、SCR、RC 触发 PMOS。"""
    import schemdraw.elements as elm

    from primitives import circuit

    fig, axes = panel_grid(4, width=3.1, height=3.4)

    def ggnmos(d):
        m = d.add(elm.NFet().at((2.4, 2.6)).reverse())
        dr, sr, gt = m.absanchors["drain"], m.absanchors["source"], m.absanchors["gate"]
        d += elm.Line().at(dr).up().to((dr[0], 3.6))
        d += elm.Line().at((dr[0], 3.6)).right().to((3.4, 3.6))
        d += elm.Label().at((3.5, 3.6)).label("I/O", fontsize=9)
        d += elm.Line().at(sr).down().to((sr[0], 0.5))
        d += elm.Ground().at((sr[0], 0.5))
        d += elm.Line().at(gt).left().to((gt[0] - 0.8, gt[1]))
        d += elm.Line().at((gt[0] - 0.8, gt[1])).down().to((gt[0] - 0.8, 0.5))
        d += elm.Line().at((gt[0] - 0.8, 0.5)).right().to((sr[0], 0.5))

    circuit(axes[0], ggnmos, fontsize=9)
    axes[0].set_title("GGNMOS：栅接地，\n过压时寄生 BJT 回折", fontsize=9)

    def dstr(d):
        d += elm.Line().at((-0.4, 2.8)).right().to((0.8, 2.8))
        d += elm.Dot().at((0.8, 2.8))
        d += elm.Label().at((-0.4, 3.05)).label("I/O", fontsize=9)
        d += elm.Diode().at((0.8, 2.8)).up().to((0.8, 4.0)).label("$D_3$", loc="left")
        d += elm.Label().at((0.8, 4.2)).label("VDD", fontsize=9)
        d += elm.Diode().at((0.8, 2.8)).right().to((2.2, 2.8)).label("$D_1$", loc="top")
        d += elm.Diode().at((2.2, 2.8)).down().to((2.2, 1.4)).label("$D_2$", loc="right")
        d += elm.Line().at((2.2, 1.4)).down().to((2.2, 0.7))
        d += elm.Ground().at((2.2, 0.7))

    circuit(axes[1], dstr, fontsize=9)
    axes[1].set_title("二极管串：\n正向泄放到地，反向击穿到 VDD", fontsize=9)

    ax = axes[2]
    _frame(ax, (0, 4.2), (0, 4.4), "SCR：四层 PNPN 正反馈\n触发电压低，维持约 1.2~2 V")
    for i, col in enumerate(("#FBE9E1", "#DCE8F2", "#FBE9E1", "#DCE8F2")):
        y = 3.2 - i * 0.72
        _layer(ax, 1.5, y, 1.7, 0.7, (col, "#666666"), lw=0.9)
        ax.text(2.35, y + 0.35, "PN"[i % 2], ha="center", va="center", fontsize=8.5)
    ax.text(1.5, 4.05, "阳极 = I/O", fontsize=7.5)
    ax.text(1.5, 0.55, "阴极 = GND", fontsize=7.5)
    ax.annotate("", xy=(1.25, 1.1), xytext=(1.25, 3.2),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(1.05, 2.15, "正\n反\n馈", ha="right", va="center", fontsize=7.5, color=SECONDARY)

    ax = axes[3]
    _frame(ax, (0, 4.6), (0, 4.4), "RC 触发 PMOS：快脉冲才导通\n正常上电（ms 级）不触发")
    _tbox(ax, 0.2, 3.4, 1.0, 0.7, "VDD", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _tbox(ax, 1.7, 3.4, 0.9, 0.7, "R", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _tbox(ax, 1.7, 2.0, 0.9, 0.8, "C", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    _tbox(ax, 3.2, 2.0, 1.2, 2.1, "PMOS\n钳位", fc="#E8F5EE", ec=GREEN, fs=8)
    _tbox(ax, 1.4, 0.5, 1.5, 0.7, "GND", fc="#F4F4F4", ec=GREY, fs=8)
    _fa(ax, (1.2, 3.75), (1.7, 3.75))
    _fa(ax, (2.15, 3.4), (2.15, 2.8))
    _fa(ax, (2.15, 2.0), (2.15, 1.2))
    _fa(ax, (2.6, 3.1), (3.2, 3.1))
    ax.text(0.95, 3.0, "RC 节点", fontsize=7.2, color="#333333", ha="center")
    ax.text(0.15, 0.1, "ESD 脉冲（<1 $\\mu$s）：C 耦合拉低栅压", fontsize=7.0, color="#333333")
    return save(fig, "4.14", "esd-four-structures", output_dir)


def _esd_window(output_dir: Path | None) -> Path:
    """10.3 ESD 设计窗口：V_DD < V_hold < V_trigger < V_BD。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.0)
    ax.set_xlim(0, 7.6)
    ax.set_ylim(-0.2, 5.25)
    vdd, vhold, vtrig, vbd = 1.8, 2.2, 4.0, 5.5
    ax.axvspan(0, vdd, color="#E8F5EE", lw=0)
    ax.axvspan(vdd, vbd, color="#FFF4E0", lw=0)
    ax.axvspan(vbd, 7.6, color="#FBE9E7", lw=0)
    ax.axvline(vdd, color=GREEN, ls="--", lw=1.1)
    ax.axvline(vbd, color=SECONDARY, ls="--", lw=1.3)
    ax.plot([0, vtrig], [0.04, 0.16], color=PRIMARY, lw=1.8)
    ax.plot([vtrig, vhold], [0.16, 2.1], color=PRIMARY, lw=1.8)
    ax.plot([vhold, vhold + 0.75], [2.1, 4.3], color=PRIMARY, lw=1.8)
    ax.plot([vtrig], [0.16], "o", color=PRIMARY, ms=5)
    ax.plot([vhold], [2.1], "o", color=PRIMARY, ms=5)
    ax.annotate("V_t1 = 4.0 V 触发", xy=(vtrig, 0.16), xytext=(4.15, 0.55), fontsize=8.2, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("V_hold = 2.2 V 保持", xy=(vhold, 2.1), xytext=(2.45, 2.35), fontsize=8.2, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(1.86, 4.3, "V_DD = 1.8 V", fontsize=8.2, color=GREEN)
    ax.text(5.55, 3.9, "V_BD = 5.5 V（栅氧击穿）", fontsize=8.2, color=SECONDARY, rotation=90,
            ha="right", va="top")
    ax.text(0.9, 3.6, "正常工作\nV < V_DD", ha="center", fontsize=8, color=GREEN)
    ax.text(3.6, 3.35, "ESD 保护窗口\nV_DD 到 V_BD", ha="center", fontsize=8, color="#B26B00")
    ax.text(6.55, 2.9, "击穿区\nV > V_BD", ha="center", fontsize=8, color=SECONDARY)
    ax.text(0.15, 4.98, "窗口要求：V_DD < V_hold < V_t1 < V_BD", fontsize=8.5, color="#333333")
    ax.text(0.02, -0.26, "放电通道宽度决定能扛多大电流：电流全挤在一个指上会先烧断",
            transform=ax.transAxes, fontsize=8, color="#333333")
    ax.set_xlabel("保护器件两端电压 (V)")
    ax.set_ylabel("电流（示意）")
    ax.set_yticks([])
    ax.grid(True, axis="x", ls=":")
    ax.set_title("ESD 设计窗口：触发要低于栅氧击穿，保持要高于工作电压", fontsize=10)
    return save(fig, "4.14", "esd-design-window", output_dir)


def _parasitic_elements(output_dir: Path | None) -> Path:
    """11.1 寄生参数：线间耦合、对衬底电容、线电阻、通孔电阻。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    _frame(ax, (0, 10.4), (0, 5.6), "版图里的寄生参数：每条线都带 R、C、L")
    _layer(ax, 0.3, 0.4, 9.8, 1.2, ("#F0F0F0", "#888888"))
    ax.text(8.9, 1.0, "衬底", fontsize=8, color="#666666")
    _layer(ax, 0.9, 2.3, 3.2, 0.5, C_M1)
    _layer(ax, 4.7, 2.3, 3.2, 0.5, C_M1)
    ax.text(2.5, 2.55, "M1", ha="center", va="center", fontsize=8)
    ax.text(6.3, 2.55, "M1", ha="center", va="center", fontsize=8)
    _layer(ax, 0.9, 4.5, 7.0, 0.45, C_M2)
    ax.text(8.1, 4.72, "M2", fontsize=8, color="#2B8A9E", va="center")
    _layer(ax, 7.0, 2.8, 0.4, 1.7, C_VIA, lw=0.9)
    ax.text(7.55, 3.6, "通孔电阻 R_via", fontsize=7.8, color="#7B4F9D")
    for y in (2.42, 2.55, 2.68):
        ax.annotate("", xy=(4.7, y), xytext=(4.1, y),
                    arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text(4.4, 3.25, "线间耦合 C_c", ha="center", fontsize=7.8, color=SECONDARY)
    for x in (1.4, 3.6, 5.6, 7.6):
        ax.annotate("", xy=(x, 1.6), xytext=(x, 2.3),
                    arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text(8.0, 1.85, "对衬底 C_sub", fontsize=7.8, color=PRIMARY)
    _dim(ax, (0.9, 3.05), (4.1, 3.05), "R_wire = $\\rho$ L / (W T)", color=PRIMARY, dy=0.3)
    ax.text(0.9, 5.2, "L 越长、W 与 T 越小，电阻越大", fontsize=8, color="#333333")
    ax.text(0.9, 0.05, "高速设计才要算寄生电感 L；耦合电容会带来串扰", fontsize=8, color="#333333")
    return save(fig, "4.14", "parasitic-elements", output_dir)


def _rc_geometry(output_dir: Path | None) -> Path:
    """11.2 RC 提取公式：R 的立体尺寸、C_pp 的平行板、C_fringe 的边缘场。"""
    from matplotlib.patches import Polygon

    fig, axes = panel_grid(3, width=3.4, height=3.8)

    ax = axes[0]
    _frame(ax, (0, 5.0), (0, 5.4), "金属线电阻：R = $\\rho$ L / (W T)")
    _layer(ax, 0.5, 1.8, 3.6, 0.9, C_M1)
    ax.add_patch(Polygon([[0.5, 2.7], [1.0, 3.15], [4.6, 3.15], [4.1, 2.7]],
                         facecolor="#C3D8EE", edgecolor=PRIMARY, lw=1.0, zorder=2))
    ax.add_patch(Polygon([[4.1, 2.7], [4.6, 3.15], [4.6, 2.25], [4.1, 1.8]],
                         facecolor="#A9C6E4", edgecolor=PRIMARY, lw=1.0, zorder=2))
    _dim(ax, (0.5, 1.45), (4.1, 1.45), "L（长度）", dy=-0.32)
    _dim(ax, (0.2, 1.8), (0.2, 2.7), "T", dx=-0.25, ha="right")
    ax.text(2.3, 3.42, "W（宽度）", ha="center", fontsize=8)
    ax.text(0.35, 4.95, "$\\rho$ = 0.017 $\\Omega\\cdot\\mu$m（铜）", fontsize=8)
    ax.text(0.35, 4.5, "L=100 $\\mu$m，W=0.1 $\\mu$m，T=0.3 $\\mu$m", fontsize=8)
    ax.text(0.35, 0.75, "R = 0.017 x 100 / (0.1 x 0.3) $\\approx$ 57 $\\Omega$", fontsize=8, color=PRIMARY)

    ax = axes[1]
    _frame(ax, (0, 5.0), (0, 5.4), "平行板电容：C_pp = $\\varepsilon$ W L / H")
    _layer(ax, 0.5, 0.7, 4.0, 1.0, ("#F0F0F0", "#888888"))
    ax.text(2.5, 1.2, "衬底", ha="center", fontsize=7.8, color="#555555")
    _layer(ax, 0.5, 3.0, 4.0, 0.4, C_M1)
    ax.text(2.5, 3.62, "金属板 W x L", ha="center", fontsize=8, color=PRIMARY)
    for x in (0.9, 1.7, 2.5, 3.3, 4.1):
        ax.annotate("", xy=(x, 1.7), xytext=(x, 3.0),
                    arrowprops=dict(arrowstyle="<->", color=SKY, lw=0.9, shrinkA=0, shrinkB=0))
    _dim(ax, (4.55, 1.7), (4.55, 3.0), "H", dx=0.25, ha="left")
    ax.text(0.35, 4.95, "$\\varepsilon$ = 3.45e-17 F/$\\mu$m（氧化物）", fontsize=8)
    ax.text(0.35, 4.5, "W=0.1 $\\mu$m，L=100 $\\mu$m，H=0.5 $\\mu$m", fontsize=8)
    ax.text(0.35, 0.15, "C_pp = 3.45e-17 x (0.1 x 100 / 0.5) $\\approx$ 0.7 fF", fontsize=7.8, color=PRIMARY)

    ax = axes[2]
    _frame(ax, (0, 5.0), (0, 5.4), "边缘电容：C_fringe $\\approx$ $\\varepsilon$ 2$\\pi$ / ln(1 + 2H/S)")
    _layer(ax, 0.5, 0.8, 4.0, 1.0, ("#F0F0F0", "#888888"))
    _layer(ax, 0.8, 2.6, 1.4, 1.1, C_M1)
    _layer(ax, 2.9, 2.6, 1.4, 1.1, C_M1)
    ax.text(1.5, 3.15, "线 1", ha="center", va="center", fontsize=8)
    ax.text(3.6, 3.15, "线 2", ha="center", va="center", fontsize=8)
    _dim(ax, (2.2, 3.95), (2.9, 3.95), "S", dy=0.3)
    _dim(ax, (4.6, 1.8), (4.6, 2.6), "H", dx=0.25, ha="left")
    for p0, p1, rad in (((0.8, 2.6), (0.45, 1.85), -0.4), ((2.2, 2.6), (2.45, 1.85), 0.4),
                        ((2.2, 2.95), (2.9, 2.95), -0.7), ((2.2, 3.45), (2.9, 3.45), -0.6),
                        ((3.7, 2.6), (3.9, 1.85), 0.4)):
        ax.annotate("", xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle="-|>", color=SKY, lw=0.9,
                                    connectionstyle="arc3,rad=%.1f" % rad))
    ax.text(0.35, 4.95, "H：到衬底（或下层）的高度", fontsize=7.8)
    ax.text(0.35, 4.5, "S：到相邻线的间距", fontsize=7.8)
    ax.text(0.35, 0.15, "侧壁边缘场：按 2H/S 取对数后折算", fontsize=8, color=PRIMARY)
    return save(fig, "4.14", "rc-formula-geometry", output_dir)


def _rc_flow(output_dir: Path | None) -> Path:
    """11.3 寄生提取工具：从版图到 RC 网表的一条链。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.6)
    _frame(ax, (0, 13.2), (0, 5.4), "寄生提取：版图 + 工艺文件 $\\to$ RC 网表 $\\to$ 后仿真")
    _tbox(ax, 0.2, 3.4, 2.8, 1.4, "版图 GDS\n+ 工艺文件\n层厚、介电常数", fc="#F4F4F4", ec=GREY, fs=8)
    _tbox(ax, 3.6, 3.4, 3.4, 1.4, "寄生提取\nStarRC / QRC / Calibre xACT", fc="#FFF4E0", ec=ORANGE, fs=8)
    _tbox(ax, 7.6, 3.4, 2.3, 1.4, "RC 网表\nSPEF", fs=8)
    _tbox(ax, 10.5, 3.4, 2.4, 1.4, "后仿真\n时序 / 功耗", fc="#E8F5EE", ec=GREEN, fs=8)
    _fa(ax, (3.0, 4.1), (3.6, 4.1))
    _fa(ax, (7.0, 4.1), (7.6, 4.1))
    _fa(ax, (9.9, 4.1), (10.5, 4.1))
    _tbox(ax, 3.6, 0.6, 3.4, 1.5, "场求解器：直接解电场\nFastCap / 3D 提取\n准但慢，适合关键网络", fs=8)
    _tbox(ax, 7.6, 0.6, 5.3, 1.5, "规则 / 查表法：按图形查预标定表\n快，适合全芯片（StarRC / QRC 默认）", fs=8)
    ax.text(0.2, 1.35, "两种算法", fontsize=8.5, color="#333333")
    _fa(ax, (5.3, 3.4), (5.3, 2.1), color=GREY, ls="--")
    return save(fig, "4.14", "rc-extraction-flow", output_dir)


def _analog_partition(output_dir: Path | None) -> Path:
    """12.1 模拟电路版图：分区、保护环、地屏蔽、对称走线。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.8)
    _frame(ax, (0, 15.0), (0, 8.0), "混合信号版图：模拟区与数字区分开，敏感信号用屏蔽线")
    _layer(ax, 0.3, 1.5, 14.4, 6.2, ("#FAFAFA", "#AAAAAA"))
    _layer(ax, 0.8, 2.1, 6.0, 5.0, ("#EAF2F8", PRIMARY), lw=1.2)
    ax.text(3.8, 6.75, "模拟区", ha="center", fontsize=8.5, color=PRIMARY)
    _layer(ax, 0.55, 1.85, 6.5, 5.5, ("none", "#B5562E"), lw=1.5, ls="--")
    _layer(ax, 1.1, 4.1, 5.1, 2.5, ("none", "#2B6E9E"), lw=1.1, ls=":")
    _layer(ax, 1.5, 4.6, 1.7, 1.5, C_AA)
    _layer(ax, 4.1, 4.6, 1.7, 1.5, C_AA)
    ax.text(2.35, 5.35, "M1", ha="center", va="center", fontsize=8)
    ax.text(4.95, 5.35, "M2", ha="center", va="center", fontsize=8)
    ax.plot([3.65, 3.65], [4.2, 6.3], color=SECONDARY, ls="--", lw=1.0)
    ax.text(3.65, 3.0, "对称轴", ha="center", fontsize=7.5, color=SECONDARY)
    _layer(ax, 5.6, 5.6, 0.9, 0.9, ("#E8D5F2", "#7B4F9D"), lw=1.0)
    ax.text(6.05, 6.05, "C", ha="center", va="center", fontsize=8)
    ax.text(4.6, 2.35, "差分对镜像放置", ha="center", fontsize=7.5, color=PRIMARY)
    _layer(ax, 7.4, 2.1, 1.6, 5.0, ("#FBE9E1", "#B5562E"), lw=1.1)
    ax.text(8.2, 7.3, "保护环", ha="center", fontsize=7.5, color="#B5562E")
    _layer(ax, 9.6, 2.1, 4.6, 5.0, ("#F4F4F4", "#888888"), lw=1.2)
    ax.text(11.9, 6.75, "数字区（标准单元行）", ha="center", fontsize=8.5, color="#555555")
    for k in range(4):
        _layer(ax, 9.9, 2.4 + k * 1.15, 4.0, 0.75, ("#E6E6E6", "#AAAAAA"), lw=0.7)
    ax.plot([6.8, 9.6], [3.2, 3.2], color=PRIMARY, lw=1.6)
    ax.plot([6.8, 9.6], [2.95, 2.95], color="#333333", lw=0.8)
    ax.plot([6.8, 9.6], [3.45, 3.45], color="#333333", lw=0.8)
    ax.text(8.2, 3.62, "GND 屏蔽", ha="center", fontsize=7.3, color="#333333")
    notes = [
        "(1) 模拟 / 数字分区：数字开关噪声不进模拟区    (2) 保护环：收集噪声、隔开衬底耦合    (3) 地线屏蔽：敏感信号两边走地",
        "(4) 对称走线：差分对镜像放置，寄生一致    (5) 深 N 阱：把模拟器件与衬底噪声隔开    (6) 去耦电容：就近补电流",
    ]
    for i, t in enumerate(notes):
        ax.text(0.3, 0.9 - i * 0.5, t, fontsize=7.6, color="#333333")
    return save(fig, "4.14", "analog-layout-partition", output_dir)


def _tool_chain(output_dir: Path | None) -> Path:
    """13. 版图设计工具：编辑、验证、提取三段各用什么工具。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=3.4)
    _frame(ax, (0, 13.4), (0, 5.2), "版图工具链：画图 $\\to$ 验证 $\\to$ 提取，各有一段主力工具")
    _tbox(ax, 0.2, 3.3, 3.0, 1.6, "版图编辑（全定制）\nVirtuoso / IC Station\nLaker / Magic（开源）", fs=7.8)
    _tbox(ax, 3.9, 3.3, 3.0, 1.6, "物理验证 DRC / LVS\nCalibre / Assura\nICV", fc="#FFF4E0", ec=ORANGE, fs=7.8)
    _tbox(ax, 7.6, 3.3, 2.8, 1.6, "寄生提取\nStarRC / QRC\nCalibre xACT", fs=7.8)
    _tbox(ax, 11.0, 3.3, 2.2, 1.6, "后仿真\n签核", fc="#E8F5EE", ec=GREEN, fs=7.8)
    _fa(ax, (3.2, 4.1), (3.9, 4.1))
    _fa(ax, (6.9, 4.1), (7.6, 4.1))
    _fa(ax, (10.4, 4.1), (11.0, 4.1))
    _fa(ax, (5.4, 3.3), (1.7, 2.2), color=SECONDARY, ls="--")
    ax.text(3.0, 2.35, "有违例：回编辑改版图", fontsize=8, color=SECONDARY)
    ax.text(0.2, 0.6, "编辑工具画图形，验证工具查几何与网表，提取工具把寄生变成 RC 网表。", fontsize=8.2)
    return save(fig, "4.14", "layout-tool-chain", output_dir)


def _diffpair_layout(output_dir: Path | None) -> Path:
    """6.3 差分对：并排摆放 vs A-B-B-A 共质心 + Dummy。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8)
    _frame(ax1, (0, 6.4), (0, 5.6), "并排 A A B B：质心差 2 格，梯度直接变失配")
    _frame(ax2, (0, 6.4), (0, 5.6), "A B B A + Dummy：质心重合，梯度抵消")
    colors = {"A": ("#D6E4F5", PRIMARY), "B": ("#FDE7D3", ORANGE), "D": ("#F0F0F0", "#999999")}

    def cells(ax, seq, x0, w, y0, h):
        for i, ch in enumerate(seq):
            fc, ec = colors[ch]
            _layer(ax, x0 + i * w, y0, w, h, (fc, ec), lw=1.1)
            ax.text(x0 + i * w + w / 2, y0 + h / 2, ch, ha="center", va="center", fontsize=9.5)

    cells(ax1, "AABB", 0.7, 1.2, 2.6, 1.4)
    ax1.annotate("", xy=(5.9, 4.7), xytext=(0.6, 4.7),
                 arrowprops=dict(arrowstyle="-|>", color="#777777", lw=1.2))
    ax1.text(3.2, 4.95, "工艺梯度（每格差 g）", ha="center", fontsize=7.8, color="#555555")
    ax1.plot([1.9], [2.25], "v", color=PRIMARY, ms=7)
    ax1.plot([4.3], [2.25], "v", color=ORANGE, ms=7)
    _dim(ax1, (1.9, 1.75), (4.3, 1.75), "质心差 = 2 格", dy=-0.38)
    ax1.text(0.6, 0.65, "失配 $\\propto$ 2 格 x g", fontsize=8.2, color=SECONDARY)

    cells(ax2, "DABBAD", 0.4, 0.93, 2.6, 1.4)
    ax2.annotate("", xy=(6.0, 4.7), xytext=(0.4, 4.7),
                 arrowprops=dict(arrowstyle="-|>", color="#777777", lw=1.2))
    ax2.text(3.2, 4.95, "工艺梯度（每格差 g）", ha="center", fontsize=7.8, color="#555555")
    ax2.plot([3.19], [3.3], "+", color=SECONDARY, ms=13, mew=2.0)
    ax2.text(3.19, 1.95, "两个质心都落在 3.19：差 0", ha="center", fontsize=7.8, color=SECONDARY)
    ax2.text(0.4, 1.45, "Dummy", fontsize=7.2, color="#777777")
    ax2.text(5.0, 1.45, "Dummy", fontsize=7.2, color="#777777")
    ax2.text(0.4, 0.75, "同方向 + Dummy 包围：边缘环境也一致", fontsize=8.2, color="#333333")
    return save(fig, "4.14", "diffpair-common-centroid", output_dir)


def _matching_rules(output_dir: Path | None) -> Path:
    """6.4 匹配设计规则：同方向、同环境、远离热源、远离应力边缘。"""
    fig, axes = panel_grid(4, width=3.1, height=3.2)

    ax = axes[0]
    _frame(ax, (0, 4.0), (-1.2, 3.6), "同方向")
    _layer(ax, 0.5, 2.0, 1.2, 0.9, C_AA)
    ax.text(1.1, 2.45, "M1", ha="center", va="center", fontsize=8)
    _layer(ax, 2.3, 2.0, 1.2, 0.9, C_AA)
    ax.text(2.9, 2.45, "M2", ha="center", va="center", fontsize=8)
    ax.text(2.0, 3.25, "都朝同一方向：合规", ha="center", fontsize=8, color=GREEN)
    _layer(ax, 0.5, 0.5, 1.2, 0.9, C_AA)
    ax.text(1.1, 0.95, "M1", ha="center", va="center", fontsize=8)
    _layer(ax, 2.3, 0.5, 0.8, 1.2, C_AA)
    ax.text(2.7, 1.1, "M2", ha="center", va="center", fontsize=8)
    ax.text(2.0, -0.55, "转 90 度：刻蚀与应力方向变了", ha="center", fontsize=7.6, color=SECONDARY)

    ax = axes[1]
    _frame(ax, (0, 4.0), (-1.2, 3.6), "同环境")
    _layer(ax, 0.5, 2.0, 3.0, 1.0, ("#E6E6E6", "#AAAAAA"), lw=0.8)
    _layer(ax, 1.4, 2.2, 1.2, 0.6, C_AA)
    ax.text(2.0, 2.5, "M1", ha="center", va="center", fontsize=8)
    ax.text(2.0, 3.3, "孤零零一个：边缘环境不同", ha="center", fontsize=7.6, color=SECONDARY)
    for i in range(5):
        pair = C_AA if i == 2 else ("#F0F0F0", "#999999")
        _layer(ax, 0.4 + i * 0.65, 0.45, 0.6, 1.0, pair, lw=0.9)
    ax.text(2.0, 0.2, "两侧加 Dummy：环境一致", ha="center", fontsize=7.6, color=GREEN)

    ax = axes[2]
    _frame(ax, (0, 4.0), (-1.2, 3.6), "温度梯度")
    _layer(ax, 0.3, 1.9, 0.9, 1.2, ("#FBE9E1", SECONDARY), lw=1.0)
    ax.text(0.75, 2.5, "热源", ha="center", va="center", fontsize=7.5, color=SECONDARY)
    for r in (1.1, 1.5, 1.9):
        from matplotlib.patches import Arc
        ax.add_patch(Arc((0.75, 2.5), r * 1.2, r * 1.2, theta1=-60, theta2=60,
                         color=SECONDARY, lw=0.8, alpha=0.6))
    _layer(ax, 2.6, 2.1, 0.7, 0.7, C_AA)
    _layer(ax, 3.4, 2.1, 0.7, 0.7, C_AA)
    ax.text(2.8, 3.3, "匹配器件远离热源", ha="center", fontsize=7.6, color=GREEN)
    ax.text(2.0, 0.7, "大功率器件旁有温度梯度", ha="center", fontsize=7.6, color="#333333")

    ax = axes[3]
    _frame(ax, (0, 4.0), (-1.2, 3.6), "应力效应")
    _layer(ax, 0.4, 1.1, 3.2, 2.1, ("#F7F7F7", "#888888"), lw=1.0)
    _layer(ax, 0.4, 1.1, 3.2, 0.35, ("#E0E0E0", "#888888"), lw=0.6)
    _layer(ax, 0.4, 2.85, 3.2, 0.35, ("#E0E0E0", "#888888"), lw=0.6)
    ax.text(2.0, 3.45, "芯片边缘应力大", ha="center", fontsize=7.6, color=SECONDARY)
    _layer(ax, 1.5, 1.9, 0.6, 0.6, C_AA)
    _layer(ax, 2.2, 1.9, 0.6, 0.6, C_AA)
    ax.text(2.15, 0.6, "匹配器件放中间：应力一致", ha="center", fontsize=7.6, color=GREEN)
    return save(fig, "4.14", "matching-layout-rules", output_dir)


def _inverter_steps(output_dir: Path | None) -> Path:
    """走一遍：五步叠加画出 CMOS 反相器版图（λ = 0.05 um）。"""
    fig, axes = panel_grid(5, ncols=3, width=3.2, height=3.5)
    titles = ["第 1 步：N 阱", "第 2 步：有源区 AA", "第 3 步：多晶硅 POLY",
              "第 4 步：接触孔", "第 5 步：M1 与端口"]
    notes = [
        "N 阱包住 PMOS 并外扩 2$\\lambda$\n避免压到有源区",
        "NMOS 在 P 衬底、PMOS 在 N 阱\nAA 宽 3$\\lambda$，两区间距 3$\\lambda$",
        "栅宽 2$\\lambda$ = 0.10 $\\mu$m\npoly 跨过两条 AA 的那段定义栅长",
        "孔 2$\\lambda$ x 2$\\lambda$\nAA 包围不少于 1$\\lambda$",
        "M1 宽 3$\\lambda$、间距 3$\\lambda$\n漏极共接 Y，源极接 VDD / VSS\nDRC 0 违例，LVS 一致",
    ]
    for step, ax in enumerate(axes):
        _frame(ax, (-0.4, 14.4), (-5.4, 14.8), titles[step])
        if step > 0:
            _layer(ax, 0, 6, 14, 8, C_NW, alpha=0.35)
        else:
            _layer(ax, 0, 6, 14, 8, C_NW, lw=1.4)
        if step > 1:
            _layer(ax, 2, 1, 10, 4, C_AA, alpha=0.35)
            _layer(ax, 2, 8, 10, 4, C_AA, alpha=0.35)
        elif step == 1:
            _layer(ax, 2, 1, 10, 4, C_AA, lw=1.4)
            _layer(ax, 2, 8, 10, 4, C_AA, lw=1.4)
        if step > 2:
            _layer(ax, 6, 0, 2, 14, C_POLY, alpha=0.35, z=3)
        elif step == 2:
            _layer(ax, 6, 0, 2, 14, C_POLY, lw=1.4, z=3)
        if step > 3:
            for x, y in ((3, 2), (9, 2), (3, 9), (9, 9)):
                _layer(ax, x, y, 2, 2, C_CONT, alpha=0.35, z=4)
        elif step == 3:
            for x, y in ((3, 2), (9, 2), (3, 9), (9, 9)):
                _layer(ax, x, y, 2, 2, C_CONT, z=4)
        if step == 4:
            _layer(ax, 2, 1.5, 3.5, 3, C_M1, lw=1.4, z=5)
            _layer(ax, 2, 8.5, 3.5, 3, C_M1, lw=1.4, z=5)
            _layer(ax, 8.5, 1.5, 3, 11, C_M1, lw=1.4, z=5)
            ax.text(3.7, 0.5, "VSS", ha="center", fontsize=7.8)
            ax.text(3.7, 13.3, "VDD", ha="center", fontsize=7.8)
            ax.text(12.4, 7.0, "Y", ha="center", va="center", fontsize=8.5, color=PRIMARY)
            ax.text(7.0, -1.6, "A（输入栅）", ha="center", fontsize=7.8, color=SECONDARY)
        ax.text(7.0, -3.7, notes[step], ha="center", va="center", fontsize=7.4, color="#333333")
    return save(fig, "4.14", "inverter-layout-steps", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    plt = setup_matplotlib()
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 5.6))
    _cross_section(left)
    _matching(right)
    return [
        save_svg(fig, "4.14", "layout-cross-section", output_dir),
        _layout_layer_stack(output_dir),
        _rule_chain(output_dir),
        _lambda_rules(output_dir),
        _lvs_checks(output_dir),
        _antenna_ratio(output_dir),
        _antenna_fixes(output_dir),
        _latchup_measures(output_dir),
        _guard_ring_dims(output_dir),
        _esd_structures(output_dir),
        _esd_window(output_dir),
        _parasitic_elements(output_dir),
        _rc_geometry(output_dir),
        _rc_flow(output_dir),
        _analog_partition(output_dir),
        _tool_chain(output_dir),
        _diffpair_layout(output_dir),
        _matching_rules(output_dir),
        _inverter_steps(output_dir),
    ]
