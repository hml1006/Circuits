"""5.11 DSP 硬件结构：哈佛结构 MAC 通路与四级流水线时序。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from common import (
    ACCENT,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["5.11"]


def _box(ax, x, y, w, h, text, fc="#DCEEF8", ec=PRIMARY, fontsize=9.5):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.3,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize)


def _arrow(ax, start, end, color=OKABE_ITO["grey"], style="-|>",
           lw=1.2, rad=0.0, ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle=style,
            mutation_scale=10,
            color=color,
            linewidth=lw,
            linestyle=ls,
            connectionstyle=f"arc3,rad={rad}",
        )
    )


def _mac_harvard(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.0, 6.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.15, 1.0], hspace=0.32)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.7, 4.9)
    ax.axis("off")

    _box(ax, 0.2, 3.5, 1.8, 0.78, "指令存储器")
    _box(ax, 2.6, 3.5, 1.5, 0.78, "控制器")
    _box(ax, 0.2, 2.0, 1.8, 0.78, "数据存储器")
    _box(ax, 2.6, 2.0, 1.5, 0.78, "寄存器堆")
    _box(ax, 4.9, 2.45, 1.4, 0.78, "乘法器", fc="#FBE3D6",
         ec=SECONDARY)
    _box(ax, 6.8, 2.45, 1.5, 0.78, "累加器", fc="#FBE3D6",
         ec=SECONDARY)
    _box(ax, 8.8, 2.45, 1.1, 0.78, "输出", fc="#E3F2E8", ec=ACCENT)

    _arrow(ax, (2.0, 3.89), (2.6, 3.89))
    ax.text(2.3, 4.38, "指令总线", ha="center", fontsize=8.0,
            color=OKABE_ITO["grey"])
    _arrow(ax, (2.0, 2.39), (2.6, 2.39))
    ax.text(2.3, 1.84, "数据总线", ha="center", fontsize=8.0,
            color=OKABE_ITO["grey"])

    _arrow(ax, (4.1, 2.55), (4.9, 2.75))
    _arrow(ax, (4.1, 2.2), (4.9, 2.55))
    ax.text(4.45, 2.22, "$A/B$", fontsize=9, color=SECONDARY)

    _arrow(ax, (6.3, 2.84), (6.8, 2.84))
    _arrow(ax, (8.3, 2.84), (8.8, 2.84))
    _arrow(ax, (7.55, 2.45), (7.55, 1.85), color=SECONDARY, rad=0.0)
    ax.text(7.62, 1.95, "ACC += A×B", fontsize=8.5, color=SECONDARY)

    _arrow(ax, (3.35, 3.5), (3.35, 2.78), color=PRIMARY, lw=1.0, ls="--")
    ax.text(3.42, 3.05, "控制", fontsize=8.5, color=PRIMARY)

    ax.plot([0.1, 9.9], [3.25, 3.25], color=OKABE_ITO["grey"],
            linewidth=0.8, linestyle=":")
    ax.text(5.05, 4.62, "哈佛结构：指令与数据各走各的总线，MAC 就地累加",
            ha="center", fontsize=12)
    ax.text(0.25, 1.62, "系数 / 样本由双数据总线同拍送入乘法器",
            fontsize=8.8, color=OKABE_ITO["grey"])

    ax2 = fig.add_subplot(gs[1])
    ax2.set_xlim(0.4, 7.8)
    ax2.set_ylim(-0.4, 4.4)
    stages = ["IF", "ID/R", "MAC", "WB"]
    colors = ["#DCEEF8", "#E3F2E8", "#FBE3D6", "#F3E6F2"]
    for i in range(4):
        for j, stage in enumerate(stages):
            x = i + j + 0.08
            y = 3.2 - i * 0.85
            ax2.add_patch(
                Rectangle((x, y), 0.84, 0.62, facecolor=colors[j],
                          edgecolor=OKABE_ITO["grey"], linewidth=0.9)
            )
            ax2.text(x + 0.42, y + 0.31, stage, ha="center", va="center",
                     fontsize=8.5)
        ax2.text(0.42, 3.2 - i * 0.85 + 0.31, f"I{i + 1}", ha="right",
                 va="center", fontsize=9.5)
    ax2.axvline(4.5, color=SECONDARY, linewidth=1.0, linestyle="--")
    ax2.text(4.56, 3.95, "第 4 拍：4 条指令各占一段", fontsize=9,
             color=SECONDARY)
    ax2.set_xticks([1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5])
    ax2.set_xticklabels(["1", "2", "3", "4", "5", "6", "7"])
    ax2.set_xlabel("时钟周期")
    ax2.set_yticks([])
    ax2.set_title("流水线：填满后每个时钟仍完成一条指令", fontsize=11)
    for spine in ax2.spines.values():
        spine.set_visible(False)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.6)

    return save_svg(fig, "5.11", "mac-harvard-pipeline", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.11）：MAC 通路、4 拍 FIR、循环寻址、DMA、FPGA、SIMD/VLIW、位反转、冒险
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    SKY,
    bitfield,
    heatmap,
    panel_grid,
    save,
)


def _mac_datapath(output_dir: Path | None = None) -> Path:
    """1.2：MAC 数据通路：32 位乘法器 -> 40 位累加器（32 数据 + 8 保护位）-> 饱和 -> 输出。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.6, 5.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.45, 1.0], hspace=0.32)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 4.7)
    ax.axis("off")
    ax.set_title("MAC 数据通路：乘法结果不搬出，直接在宽累加器里累加", fontsize=10.5)

    _box(ax, 0.3, 3.35, 1.25, 0.62, "A（32 位）", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    _box(ax, 0.3, 2.45, 1.25, 0.62, "B（32 位）", fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
    _box(ax, 2.05, 2.55, 1.45, 1.25, "乘法器\n32 $\\times$ 32", fc="#FBE3D6", ec=SECONDARY, fontsize=9)
    _box(ax, 4.05, 2.75, 1.35, 0.85, "乘积\n64 位", fc="#F4F4F4", ec=GREY, fontsize=8.8)
    _box(ax, 5.95, 2.55, 1.85, 1.25, "40 位累加器\n32 位数据 + 8 位保护位", fc="#FFF4E0", ec=ORANGE, fontsize=8.6)
    _box(ax, 8.3, 2.75, 1.35, 0.85, "饱和逻辑", fc="#FBE3D6", ec=SECONDARY, fontsize=8.8)
    _box(ax, 10.1, 2.75, 1.25, 0.85, "输出\n32 位", fc="#E8F5EE", ec=ACCENT, fontsize=8.8)

    _arrow(ax, (1.55, 3.66), (2.05, 3.42))
    _arrow(ax, (1.55, 2.76), (2.05, 2.95))
    _arrow(ax, (3.5, 3.18), (4.05, 3.18))
    _arrow(ax, (5.4, 3.18), (5.95, 3.18))
    _arrow(ax, (7.8, 3.18), (8.3, 3.18))
    _arrow(ax, (9.65, 3.18), (10.1, 3.18))

    # 累加回馈路径
    _arrow(ax, (6.88, 2.55), (6.88, 1.9), color=ORANGE, lw=1.3)
    _arrow(ax, (6.88, 1.9), (3.2, 1.9), color=ORANGE, lw=1.3)
    _arrow(ax, (3.2, 1.9), (3.2, 2.55), color=ORANGE, lw=1.3)
    ax.text(5.05, 1.58, "回馈：$\\mathrm{ACC} += A \\times B$（乘积直接进累加器，不回写普通寄存器）",
            ha="center", fontsize=8.6, color=ORANGE)

    # 溢出标志
    _arrow(ax, (7.9, 3.8), (7.9, 4.35), color=SECONDARY, lw=1.1, ls="--")
    ax.text(8.0, 4.38, "溢出标志 V（保护位也装不下时置位）", fontsize=8.4, color=SECONDARY, va="center")
    ax.text(0.3, 0.55, "工程要点：单周期、流水化；多数现代 DSP 配 2~4 个 MAC 并行；"
                       "保护位给连续累加留余量，饱和逻辑把溢出结果钳位而不是翻转符号",
            fontsize=8.5, color="#333333")

    ax2 = fig.add_subplot(gs[1])
    bitfield(ax2, [
        {"name": "保护位 [39:32]（8 位）", "hi": 39, "lo": 32, "color": ORANGE},
        {"name": "数据位 [31:0]（32 位，含符号）", "hi": 31, "lo": 0, "color": PRIMARY},
    ], width=40, y=0.0, h=0.85, bit_ticks=False)
    ax2.set_ylim(-1.55, 1.85)
    ax2.text(20, 1.45, "40 位累加器的位宽分配：32 位数据 + 8 位保护位（guard bits）",
             ha="center", fontsize=10)
    ax2.text(0, -0.72, "8 位保护位可容纳最多 256 项同号累加而不溢出；输出前右移并饱和回目标位宽",
             fontsize=8.8, color="#333333")
    ax2.text(0, -1.22, "位宽越宽越不容易中间溢出，这是 DSP 宽累加器相对普通 32 位寄存器的关键优势",
             fontsize=8.4, color=GREY)
    return save(fig, "5.11", "mac-datapath", output_dir)


def _fir_4tap_walkthrough(output_dir: Path | None = None) -> Path:
    """走一遍：4 阶 FIR 的 4 个时钟，h=[0.1,0.2,0.3,0.4]，x[n..n-3]=4,3,2,1。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=3.9,
                                 gridspec_kw={"width_ratios": [1.6, 1.0]})
    cols = ["第 1 拍", "第 2 拍", "第 3 拍", "第 4 拍", "第 5 拍"]
    rows = ["系数 $h_k$", "样本 $x[n-k]$", "部分积", "累加器 ACC"]
    texts = [
        ["$h_0$=0.1", "$h_1$=0.2", "$h_2$=0.3", "$h_3$=0.4", "回绕 $h_0$"],
        ["$x[n]$=4", "$x[n-1]$=3", "$x[n-2]$=2", "$x[n-3]$=1", "新样本"],
        ["0.4", "0.6", "0.6", "0.4", "-"],
        ["0.4", "1.0", "1.6", "2.0", "-"],
    ]
    colors = ["#EAF2F8"] * 10 + ["#FFF4E0"] * 5 + ["#E8F5EE"] * 3 + ["#FCE4C8"] + ["#F4F4F4"]
    heatmap(ax1, [[0.0] * 5 for _ in rows], rows=rows, cols=cols, texts=texts,
            cell_colors=colors, fontsize=8.6)
    ax1.set_title("逐拍时序表：系数与样本同序递增", fontsize=10)

    cyc = [1, 2, 3, 4]
    acc = [0.4, 1.0, 1.6, 2.0]
    ax2.step(cyc, acc, where="post", color=PRIMARY, lw=1.8, label="累加器 ACC")
    ax2.plot(cyc, acc, "o", color=PRIMARY, ms=6)
    for c, v in zip(cyc, acc):
        ax2.text(c, v + 0.1, f"{v:.1f}", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.axhline(2.0, color=GREY, ls="--", lw=1.0)
    ax2.text(1.05, 2.12, "输出 $y[n]$=2.0", fontsize=8.8, color=GREY)
    ax2.axvline(4.5, color=ORANGE, ls=":", lw=1.2)
    ax2.text(4.58, 0.3, "第 5 拍\n指针回绕", fontsize=8.4, color=ORANGE)
    ax2.set_xlim(0.5, 5.45)
    ax2.set_ylim(0, 2.45)
    ax2.set_xticks([1, 2, 3, 4, 5])
    ax2.set_xlabel("时钟周期（拍）")
    ax2.set_ylabel("累加器数值")
    ax2.set_title("4 拍累加得结果，第 4 拍写入输出", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "5.11", "fir-4tap-walkthrough", output_dir)


def _circular_addressing(output_dir: Path | None = None) -> Path:
    """3.1：长度 8 的环形缓冲区，指针 7 -> 0 自动回绕，以及掩码取模的位运算。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.3,
                                 gridspec_kw={"width_ratios": [1.15, 1.0]})
    ax1.set_xlim(-2.0, 2.0)
    ax1.set_ylim(-1.95, 1.95)
    ax1.set_aspect("equal")
    ax1.axis("off")
    labels = ["$x[n-7]$", "$x[n-6]$", "$x[n-5]$", "$x[n-4]$",
              "$x[n-3]$", "$x[n-2]$", "$x[n-1]$", "$x[n]$"]
    R = 1.0
    for i in range(8):
        ang = np.deg2rad(90 - i * 45)
        cx, cy = R * np.cos(ang), R * np.sin(ang)
        is_ptr = i == 7
        ax1.add_patch(
            FancyBboxPatch(
                (cx - 0.21, cy - 0.15), 0.42, 0.30,
                boxstyle="round,pad=0.02,rounding_size=0.05",
                facecolor="#FFF4E0" if is_ptr else "#EAF2F8",
                edgecolor=ORANGE if is_ptr else PRIMARY,
                lw=1.5 if is_ptr else 1.0,
            )
        )
        ax1.text(cx, cy, str(i), ha="center", va="center", fontsize=9.5,
                 color=ORANGE if is_ptr else "#222222")
        ax1.text(cx * 1.48, cy * 1.48, labels[i], ha="center", va="center",
                 fontsize=7.4, color=GREY)
    ax1.text(-1.92, 1.72, "指针在 7（写下一格）", fontsize=8.6, color=ORANGE)
    ax1.annotate("", xy=(R * np.cos(np.deg2rad(135 + 18)), R * np.sin(np.deg2rad(135 + 18))),
                 xytext=(R * np.cos(np.deg2rad(135 - 18)), R * np.sin(np.deg2rad(135 - 18))),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6,
                                 connectionstyle="arc3,rad=-0.4"))
    ax1.text(0.05, 1.72, "7 之后回到 0", fontsize=8.4, color=ORANGE)
    ax1.set_title("长度 N=8 的环形缓冲区", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.set_title("长度取 2 的幂：回绕 = 掩码取模", fontsize=10)

    def bits_row(y, bits, label, hi=(), color=PRIMARY, face="#EAF2F8"):
        x0 = 3.05
        for i, b in enumerate(bits):
            hl = i in hi
            ax2.add_patch(
                Rectangle((x0 + i * 0.55, y), 0.55, 0.52,
                          facecolor="#F6D6C8" if hl else face,
                          edgecolor=SECONDARY if hl else color, lw=1.2)
            )
            ax2.text(x0 + (i + 0.5) * 0.55, y + 0.26, b, ha="center", va="center", fontsize=10)
        ax2.text(x0 - 0.25, y + 0.26, label, ha="right", va="center", fontsize=8.8)

    bits_row(4.95, "0111", "ptr = 7")
    bits_row(3.95, "1000", "ptr + 1 = 8", hi=(0,), color=ORANGE, face="#FFF4E0")
    bits_row(2.85, "0111", "& 掩码 7", color=GREY, face="#F4F4F4")
    bits_row(1.65, "0000", "= 下一指针 0", color=GREEN, face="#E8F5EE")
    ax2.annotate("第 4 位进位被丢弃", xy=(3.33, 4.47), xytext=(2.95, 5.85),
                 fontsize=8.4, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.05, 0.95, "软件：addr % 8，要除法/取模", fontsize=8.4, color="#333333")
    ax2.text(0.05, 0.5, "硬件：与 0b111 相与，只保留低 3 位，一拍完成", fontsize=8.4, color="#333333")
    ax2.text(0.05, 0.08, "指针到边界自动回绕，滑窗不用软件取模", fontsize=8.2, color=GREY)
    return save(fig, "5.11", "circular-addressing", output_dir)


def _dma_pingpong(output_dir: Path | None = None) -> Path:
    """1.4：乒乓缓冲时序：DMA 搬入、DSP 计算、DMA 搬出三路并行。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.4, height=3.9)
    y_int, y_in, y_dsp, y_out = 3.45, 2.6, 1.75, 0.9
    for k in range(6):
        buf = "A" if k % 2 == 0 else "B"
        ax.add_patch(Rectangle((k + 0.04, y_in - 0.22), 0.92, 0.44,
                               facecolor="#DCEEF8", edgecolor=SKY, lw=1.0))
        ax.text(k + 0.5, y_in, f"搬入 {buf}", ha="center", va="center", fontsize=8.4)
        ax.add_patch(Rectangle((k + 0.04, y_int - 0.14), 0.14, 0.28,
                               facecolor="#F6D6C8", edgecolor=SECONDARY, lw=0.8))
    for k in range(5):
        buf = "A" if k % 2 == 0 else "B"
        ax.add_patch(Rectangle((k + 1.04, y_dsp - 0.22), 0.92, 0.44,
                               facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
        ax.text(k + 1.5, y_dsp, f"算 {buf}", ha="center", va="center", fontsize=8.4)
    for k in range(4):
        buf = "A" if k % 2 == 0 else "B"
        ax.add_patch(Rectangle((k + 2.04, y_out - 0.22), 0.92, 0.44,
                               facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
        ax.text(k + 2.5, y_out, f"搬出 {buf}", ha="center", va="center", fontsize=8.4)
    for y, name in ((y_int, "ADC 采样中断"), (y_in, "DMA 搬入"), (y_dsp, "DSP 计算"), (y_out, "DMA 搬出")):
        ax.text(-0.12, y, name, ha="right", va="center", fontsize=8.8)
    ax.axvline(2.0, color=GREY, ls="--", lw=1.0)
    ax.axvline(3.0, color=GREY, ls="--", lw=1.0)
    ax.annotate("这一帧三路同时进行：\n搬入 A || 算 B || 搬出 A", xy=(2.5, y_dsp + 0.25),
                xytext=(3.05, 3.9), fontsize=8.4, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(0.0, 0.22, "乒乓缓冲：A/B 两块交替，DSP 算 A 时 DMA 搬 B，CPU 不花指令等数据",
            fontsize=8.4, color="#333333")
    ax.set_xlim(-1.35, 6.15)
    ax.set_ylim(0.05, 4.35)
    ax.set_xticks(range(7))
    ax.set_xlabel("时间（每个采样周期为一帧）")
    ax.set_yticks([])
    ax.set_title("DMA 与 DSP 并行：搬入、计算、搬出重叠进行", fontsize=10.5)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    ax.grid(True, axis="x", ls=":", alpha=0.6)
    return save(fig, "5.11", "dma-pingpong", output_dir)


def _fpga_transposed_fir(output_dir: Path | None = None) -> Path:
    """5.：FPGA 转置型 4 阶 FIR：输入广播到 4 个 DSP48 乘法器，加法链每拍出 1 个结果。"""
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(11.6, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[2.35, 1.0], wspace=0.1)
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 8.0)
    ax.set_ylim(0.2, 4.9)
    ax.axis("off")
    ax.set_title("FPGA 转置型 FIR：乘法器并行，结果沿加法链前移", fontsize=10.5)

    ys = [4.0, 3.0, 2.0, 1.0]
    hs = ["$h_0$", "$h_1$", "$h_2$", "$h_3$"]
    ax.text(0.35, 2.4, "$x[n]$", ha="center", va="center", fontsize=10, color=PRIMARY)
    ax.plot([0.9, 0.9], [1.0, 4.0], color=PRIMARY, lw=1.4)
    for y, h in zip(ys, hs):
        _box(ax, 1.55, y - 0.25, 0.85, 0.5, f"$\\times$ {h}", fc="#FBE3D6", ec=SECONDARY, fontsize=9)
        _arrow(ax, (0.9, y), (1.55, y), color=PRIMARY, lw=1.1)
        ax.text(1.975, y - 0.42, "DSP48", ha="center", fontsize=6.8, color=GREY)
    ax.text(0.62, 4.25, "广播", fontsize=7.6, color=PRIMARY)

    adders = [(3.6, 2.0), (4.8, 3.0), (6.0, 4.0)]
    for cx, cy in adders:
        ax.add_patch(plt_circle((cx, cy), 0.18, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
        ax.text(cx, cy, "+", ha="center", va="center", fontsize=12, color=ORANGE)
    # h3 -> 寄存器 -> 第一个加法器
    ax.plot([2.4, 3.6], [1.0, 1.0], color="#333333", lw=1.1)
    ax.plot([3.6, 3.6], [1.0, 1.32], color="#333333", lw=1.1)
    _box(ax, 3.39, 1.32, 0.42, 0.26, "$z^{-1}$", fc="#F4F4F4", ec=GREY, fontsize=8)
    _arrow(ax, (3.6, 1.58), (3.6, 1.82), color="#333333", lw=1.1)
    # h2 -> 第一个加法器
    _arrow(ax, (2.4, 2.0), (3.42, 2.0), color="#333333", lw=1.1)
    # 加法器 1 -> 寄存器 -> 加法器 2
    ax.plot([3.78, 4.8], [2.0, 2.0], color="#333333", lw=1.1)
    ax.plot([4.8, 4.8], [2.0, 2.32], color="#333333", lw=1.1)
    _box(ax, 4.59, 2.32, 0.42, 0.26, "$z^{-1}$", fc="#F4F4F4", ec=GREY, fontsize=8)
    _arrow(ax, (4.8, 2.58), (4.8, 2.82), color="#333333", lw=1.1)
    # h1 -> 加法器 2
    _arrow(ax, (2.4, 3.0), (4.62, 3.0), color="#333333", lw=1.1)
    # 加法器 2 -> 寄存器 -> 加法器 3
    ax.plot([4.98, 6.0], [3.0, 3.0], color="#333333", lw=1.1)
    ax.plot([6.0, 6.0], [3.0, 3.32], color="#333333", lw=1.1)
    _box(ax, 5.79, 3.32, 0.42, 0.26, "$z^{-1}$", fc="#F4F4F4", ec=GREY, fontsize=8)
    _arrow(ax, (6.0, 3.58), (6.0, 3.82), color="#333333", lw=1.1)
    # h0 -> 加法器 3
    _arrow(ax, (2.4, 4.0), (5.82, 4.0), color="#333333", lw=1.1)
    # 输出
    _arrow(ax, (6.18, 4.0), (7.15, 4.0), color=GREEN, lw=1.5)
    ax.text(7.45, 4.0, "$y[n]$", ha="center", va="center", fontsize=10, color=GREEN)
    ax.text(4.0, 0.45, "输入广播到 M=4 个乘法器并行相乘，结果沿寄存器-加法链前移：流水后每拍输出 1 个 y[n]",
            ha="center", fontsize=8.4, color="#333333")

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 6.4)
    ax2.set_ylim(0, 3.2)
    ax2.axis("off")
    ax2.set_title("出 1 个样本要几拍", fontsize=10)
    for i in range(4):
        ax2.add_patch(Rectangle((0.4 + i, 2.1), 0.92, 0.45,
                                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax2.text(0.4 + i + 0.46, 2.32, f"MAC{i + 1}", ha="center", va="center", fontsize=8.4)
    ax2.text(0.4, 2.78, "串行 MAC：4 拍才凑齐 1 个 $y[n]$", fontsize=8.8, color=PRIMARY)
    for i in range(4):
        ax2.add_patch(Rectangle((0.4 + i, 1.1), 0.92, 0.45,
                                facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
        ax2.text(0.4 + i + 0.46, 1.32, f"$y_{i + 1}$", ha="center", va="center", fontsize=8.4)
    ax2.text(0.4, 1.78, "FPGA 并行：流水填满后每拍 1 个 $y[n]$", fontsize=8.8, color=GREEN)
    ax2.text(0.4, 0.45, "代价：乘法器从 1 个变 4 个，\n用面积换吞吐，时钟频率可降低", fontsize=8.2, color=GREY)
    return save(fig, "5.11", "fpga-transposed-fir", output_dir)


def plt_circle(c, r, **kw):
    from matplotlib.patches import Circle

    return Circle(c, r, **kw)


def _simd_vliw(output_dir: Path | None = None) -> Path:
    """3.3：SIMD（一条指令 4 路 MAC）与 VLIW（一条宽指令 3 个槽并行）并排。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.3)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 6.0)
        ax.set_ylim(0, 5.7)
        ax.axis("off")

    ax1.set_title("SIMD：一条指令同时驱动 4 路 MAC", fontsize=10)
    _box(ax1, 1.0, 4.75, 4.0, 0.55, "指令：MAC $x[0..3] \\times h[0..3]$",
         fc="#FFF4E0", ec=ORANGE, fontsize=9)
    lanes = ["$x_0, h_0$", "$x_1, h_1$", "$x_2, h_2$", "$x_3, h_3$"]
    for i, pair in enumerate(lanes):
        x = 0.35 + i * 1.38
        _box(ax1, x, 3.55, 1.15, 0.5, pair, fc="#EAF2F8", ec=PRIMARY, fontsize=8.8)
        _box(ax1, x, 2.55, 1.15, 0.5, "MAC", fc="#FBE3D6", ec=SECONDARY, fontsize=8.8)
        _box(ax1, x, 1.55, 1.15, 0.5, f"ACC {i}", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
        _arrow(ax1, (x + 0.575, 4.75), (x + 0.575, 4.05), color=ORANGE, lw=1.0, ls="--")
        _arrow(ax1, (x + 0.575, 3.55), (x + 0.575, 3.05))
        _arrow(ax1, (x + 0.575, 2.55), (x + 0.575, 2.05))
    ax1.text(3.0, 0.85, "取指与译码只做一次，4 路乘法器同拍执行同一运算；\n"
                        "适合批量乘累加与向量 FFT", ha="center", fontsize=8.4, color="#333333")

    ax2.set_title("VLIW：一条宽指令装 3 个操作槽", fontsize=10)
    slots = [("槽 1\nMAC", 0.35, "#FBE3D6", SECONDARY),
             ("槽 2\nLoad", 2.1, "#EAF2F8", PRIMARY),
             ("槽 3\nStore", 3.85, "#E8F5EE", GREEN)]
    for label, x, fc, ec in slots:
        _box(ax2, x, 4.3, 1.5, 0.8, label, fc=fc, ec=ec, fontsize=9)
    units = [("乘法器", 0.35, "#FBE3D6", SECONDARY),
             ("数据存储器读", 2.1, "#EAF2F8", PRIMARY),
             ("数据存储器写", 3.85, "#E8F5EE", GREEN)]
    for label, x, fc, ec in units:
        _box(ax2, x, 2.0, 1.5, 0.8, label, fc=fc, ec=ec, fontsize=8.2)
    for i in range(3):
        cx = 0.35 + i * 1.75 + 0.75
        _arrow(ax2, (cx, 4.3), (cx, 2.8), color="#333333", lw=1.1)
    ax2.text(3.0, 0.95, "一条宽指令编码 3 个互不依赖的操作，三个单元同拍各干各的；\n"
                        "硬件不动态调度，并行判断交给编译器（如 TI C6x）",
             ha="center", fontsize=8.4, color="#333333")
    return save(fig, "5.11", "simd-vliw", output_dir)


def _bit_reversal_fft(output_dir: Path | None = None) -> Path:
    """4.：3 位地址位反转映射 0..7 -> 0,4,2,6,1,5,3,7 与蝶形取数。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.1,
                                 gridspec_kw={"width_ratios": [1.4, 1.0]})
    ax1.set_xlim(-0.6, 8.6)
    ax1.set_ylim(-0.2, 4.5)
    ax1.axis("off")
    ax1.set_title("8 点位反转寻址：地址线交叉，不搬数据", fontsize=10)
    bitrev = [0, 4, 2, 6, 1, 5, 3, 7]
    for i in range(8):
        ax1.add_patch(Rectangle((i + 0.1, 3.2), 0.8, 0.55,
                                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax1.text(i + 0.5, 3.475, f"$x_{{{i}}}$", ha="center", va="center", fontsize=8.6)
        ax1.add_patch(Rectangle((i + 0.1, 0.8), 0.8, 0.55,
                                facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
        ax1.text(i + 0.5, 1.075, f"$x_{{{bitrev[i]}}}$", ha="center", va="center", fontsize=8.6)
    for i in range(8):
        ax1.plot([i + 0.5, bitrev[i] + 0.5], [3.2, 1.35], color=GREY, lw=0.8, alpha=0.85)
    ax1.text(4.0, 3.98, "上排：自然序存储（地址 0..7）", ha="center", fontsize=8.8, color=PRIMARY)
    ax1.text(4.0, 0.42, "下排：按位反转地址读出的顺序", ha="center", fontsize=8.8, color=GREEN)
    ax1.text(4.0, 1.62, "蝶形第 1 级要取的两输入，按反转地址一次取齐", ha="center",
             fontsize=8.2, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5))

    ax2.set_xlim(0, 6.0)
    ax2.set_ylim(0, 5.4)
    ax2.axis("off")
    ax2.set_title("位反转 = 把地址位倒过来读", fontsize=10)
    examples = [("001", "100", 1, 4), ("011", "110", 3, 6), ("101", "101", 5, 5)]
    for k, (a, b, ia, ib) in enumerate(examples):
        y = 4.1 - k * 1.15
        for j, ch in enumerate(a):
            ax2.add_patch(Rectangle((0.3 + j * 0.5, y), 0.5, 0.5,
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
            ax2.text(0.55 + j * 0.5, y + 0.25, ch, ha="center", va="center", fontsize=10)
        ax2.annotate("", xy=(2.35, y + 0.25), xytext=(1.85, y + 0.25),
                     arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.3))
        for j, ch in enumerate(b):
            ax2.add_patch(Rectangle((2.45 + j * 0.5, y), 0.5, 0.5,
                                    facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
            ax2.text(2.7 + j * 0.5, y + 0.25, ch, ha="center", va="center", fontsize=10)
        ax2.text(4.15, y + 0.25, f"地址 {ia} $\\to$ {ib}", fontsize=9, va="center", color="#333333")
    ax2.text(0.15, 1.1, "3 位地址：bit2 与 bit0 对调", fontsize=8.6, color="#333333")
    ax2.text(0.15, 0.62, "蝶形按反转地址直接取数，", fontsize=8.6, color="#333333")
    ax2.text(0.15, 0.22, "省去整块数据重排的额外循环", fontsize=8.6, color=GREY)
    return save(fig, "5.11", "bit-reversal-fft", output_dir)


def _pipeline_hazard(output_dir: Path | None = None) -> Path:
    """2.1：RAW 数据冒险：无旁路停 1 拍 vs 有旁路直接前递；零开销循环消除分支冲刷。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=4.4,
                                 gridspec_kw={"width_ratios": [1.35, 1.0]})
    ax1.set_xlim(0, 8.6)
    ax1.set_ylim(0, 7.4)
    ax1.axis("off")
    ax1.set_title("RAW 数据冒险：等写回 vs 旁路前递", fontsize=10)
    colors = {"IF": "#DCEEF8", "ID": "#E3F2E8", "R": "#D6E8F7",
              "MAC": "#FBE3D6", "WB": "#F3E6F2", "停顿": "#DDDDDD"}

    def pipe_row(y, label, cells):
        ax1.text(-0.15, y + 0.25, label, ha="right", va="center", fontsize=8.6)
        for cyc, st in cells:
            ax1.add_patch(Rectangle((cyc - 0.92, y), 0.8, 0.5,
                                    facecolor=colors[st], edgecolor=GREY, lw=0.9))
            ax1.text(cyc - 0.52, y + 0.25, st, ha="center", va="center", fontsize=7.8)

    ax1.text(0.05, 6.85, "无旁路：I2 要等 I1 写回，多停 1 拍", fontsize=8.8, color=SECONDARY)
    pipe_row(5.9, "I1", [(1, "IF"), (2, "ID"), (3, "R"), (4, "MAC"), (5, "WB")])
    pipe_row(5.2, "I2", [(2, "IF"), (3, "ID"), (4, "停顿"), (5, "R"), (6, "MAC"), (7, "WB")])
    ax1.text(0.05, 4.45, "有旁路：结果从 MAC 直接前递，不停顿", fontsize=8.8, color=GREEN)
    pipe_row(3.4, "I1", [(1, "IF"), (2, "ID"), (3, "R"), (4, "MAC"), (5, "WB")])
    pipe_row(2.4, "I2", [(2, "IF"), (3, "ID"), (4, "R"), (5, "MAC"), (6, "WB")])
    ax1.annotate("", xy=(4.02, 2.85), xytext=(3.5, 3.4),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4,
                                 connectionstyle="arc3,rad=-0.3"))
    ax1.text(3.62, 3.12, "前递", fontsize=8.2, color=ORANGE)
    for cyc in range(1, 8):
        ax1.text(cyc - 0.52, 0.85, str(cyc), ha="center", va="center", fontsize=8, color=GREY)
    ax1.text(3.3, 0.3, "时钟周期（I1 写寄存器 R1，I2 读 R1）", ha="center", fontsize=8.2, color="#333333")

    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 4.2)
    ax2.axis("off")
    ax2.set_title("零开销循环：省掉分支与冲刷", fontsize=10)
    for i in range(4):
        ax2.add_patch(Rectangle((0.4 + i, 2.7), 0.92, 0.5,
                                facecolor="#FBE3D6", edgecolor=SECONDARY, lw=1.0))
        ax2.text(0.4 + i + 0.46, 2.95, "MAC", ha="center", va="center", fontsize=8)
    ax2.add_patch(Rectangle((0.4 + 4, 2.7), 1.84, 0.5,
                            facecolor="#DDDDDD", edgecolor=GREY, lw=1.0))
    ax2.text(0.4 + 4 + 0.92, 2.95, "分支 + 冲刷", ha="center", va="center", fontsize=8)
    ax2.text(0.4, 3.45, "普通循环：4 MAC + 2 拍开销 = 6 拍/样本", fontsize=8.6, color=SECONDARY)
    for i in range(4):
        ax2.add_patch(Rectangle((0.4 + i, 1.3), 0.92, 0.5,
                                facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
        ax2.text(0.4 + i + 0.46, 1.55, "MAC", ha="center", va="center", fontsize=8)
    ax2.text(0.4, 2.05, "零开销循环（RPT/REP）：4 拍/样本", fontsize=8.6, color=GREEN)
    ax2.text(0.4, 0.45, "硬件循环计数器在后台减 1，循环体末尾没有跳转，\n流水线不冲刷",
             fontsize=8.2, color="#333333")
    return save(fig, "5.11", "pipeline-hazard", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _mac_harvard(output_dir),
        _mac_datapath(output_dir),
        _fir_4tap_walkthrough(output_dir),
        _circular_addressing(output_dir),
        _dma_pingpong(output_dir),
        _fpga_transposed_fir(output_dir),
        _simd_vliw(output_dir),
        _bit_reversal_fft(output_dir),
        _pipeline_hazard(output_dir),
    ]
