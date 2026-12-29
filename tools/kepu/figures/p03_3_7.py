"""3.7 半导体存储器：存储阵列结构与 DRAM 读时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["3.7"]


def _array_structure(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("存储阵列：地址拆成行、列，数据从感测放大器取出", fontsize=11, pad=6)

    # 4x4 存储单元
    x0, y0, cw, ch = 3.2, 2.2, 0.95, 0.72
    for r in range(4):
        for c in range(4):
            ax.add_patch(
                plt.Rectangle(
                    (x0 + c * cw, y0 + r * ch),
                    cw * 0.92,
                    ch * 0.82,
                    facecolor="#EAF2F8",
                    edgecolor=PRIMARY,
                    linewidth=0.8,
                )
            )
    ax.text(x0 + 2 * cw, 5.28, "存储阵列", ha="center", va="bottom",
            fontsize=9, color=PRIMARY)

    # 行译码器 / 列译码器 / 感测放大
    ax.add_patch(plt.Rectangle((1.35, 2.2), 1.35, 3.0, facecolor="white",
                               edgecolor=SECONDARY, linewidth=1.5))
    ax.text(2.02, 3.7, "行\n译\n码\n器", ha="center", va="center", fontsize=10,
            color=SECONDARY)

    ax.add_patch(plt.Rectangle((3.2, 0.85), 3.8, 0.75, facecolor="white",
                               edgecolor=SECONDARY, linewidth=1.5))
    ax.text(5.1, 1.22, "列译码器", ha="center", va="center", fontsize=10, color=SECONDARY)

    ax.add_patch(plt.Rectangle((7.55, 2.2), 1.35, 3.0, facecolor="white",
                               edgecolor=ACCENT, linewidth=1.5))
    ax.text(8.22, 3.7, "感测放大\n与数据\n缓冲", ha="center", va="center", fontsize=9.5,
            color=ACCENT)

    def arrow(start, end, color=OKABE_ITO["black"], style="-|>"):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle=style, color=color, linewidth=1.3))

    # 行地址进译码器，列地址进列译码器
    arrow((0.15, 4.9), (1.35, 4.9))
    ax.text(0.1, 5.15, "行地址", fontsize=9, color=OKABE_ITO["grey"])
    arrow((0.15, 1.2), (3.2, 1.2))
    ax.text(0.1, 1.45, "列地址", fontsize=9, color=OKABE_ITO["grey"])
    ax.plot([0.15, 0.15], [1.2, 4.9], color=OKABE_ITO["grey"], linewidth=1.0, linestyle="--")

    # 译码器到阵列
    for yy in (2.9, 3.7, 4.5):
        arrow((2.7, yy), (3.2, yy), SECONDARY, "-")
    for xx in (4.2, 5.15, 6.1):
        arrow((xx, 1.6), (xx, 2.2), SECONDARY, "-")

    # 阵列到感测放大，再到数据总线
    for yy in (3.0, 3.8, 4.6):
        arrow((6.95, yy), (7.55, yy), ACCENT, "-")
    arrow((8.9, 3.7), (9.9, 3.7), ACCENT)
    ax.text(9.6, 3.95, "数据", ha="center", fontsize=9, color=ACCENT)

    ax.text(0.15, 6.55, "2^n 行 × 2^m 列：一次只选中一个单元", fontsize=9,
            color=OKABE_ITO["grey"])


def _read_timing(ax):
    times = [0, 1, 1.8, 2.6, 3.4, 5.2]

    # WL：t=1 拉高，t=5.2 拉低
    ax.plot([0, 1, 1, 5.2, 5.2], [5.0, 5.0, 5.6, 5.6, 5.0], color=SECONDARY, linewidth=1.8)
    # BL / BL'
    bl = [(0, 3.0), (1, 3.0), (1.8, 3.07), (2.6, 3.62), (5.2, 3.62)]
    blb = [(0, 3.0), (1, 3.0), (1.8, 2.93), (2.6, 2.38), (5.2, 2.38)]
    ax.plot(*zip(*bl), color=PRIMARY, linewidth=1.8)
    ax.plot(*zip(*blb), color=OKABE_ITO["sky_blue"], linewidth=1.8, linestyle="--")
    # SAE：t=2.6 使能
    ax.plot([0, 2.6, 2.6, 4.8, 4.8], [1.25, 1.25, 1.65, 1.65, 1.25],
            color=OKABE_ITO["orange"], linewidth=1.6)
    # Dout：t=3.4 后有效
    ax.plot([0, 3.4, 3.4, 5.2], [0.45, 0.45, 0.95, 0.95], color=ACCENT, linewidth=1.8)

    for y, label, color in [
        (5.35, "WL", SECONDARY),
        (3.0, "BL / BL'", PRIMARY),
        (1.45, "SAE", OKABE_ITO["orange"]),
        (0.7, "Dout", ACCENT),
    ]:
        ax.text(-0.15, y, label, ha="right", va="center", fontsize=9.5, color=color)

    ax.text(0.55, 3.22, "预充电 $V_{DD}/2$", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(1.75, 2.05, "电荷共享：$\\Delta V$ 仅几十 mV", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(3.9, 1.95, "感测放大：拉到满摆幅", fontsize=8.5,
            color=OKABE_ITO["grey"])
    ax.text(4.45, 0.72, "输出有效", fontsize=8.5, color=ACCENT)

    # 小 ΔV 标注
    ax.annotate("", xy=(2.35, 2.93), xytext=(2.35, 3.07),
                arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["black"], linewidth=0.9))
    ax.text(2.5, 3.0, "$\\Delta V$", fontsize=8.5, va="center")

    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 5.95)
    ax.set_xlabel("时间（相对周期）")
    ax.set_yticks([])
    ax.set_title("DRAM 读时序：预充 → 打开字线 → 电荷共享 → 感测 → 回写", fontsize=11, pad=6)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.7）：清单补图
# ---------------------------------------------------------------------------

import numpy as np

from primitives import (GREEN, GREY, ORANGE, PURPLE, SKY, arrow, heatmap,
                        panel_grid, save, timing)


def _mask_rom_cell(output_dir):
    """掩模 ROM：交点有无 MOS 管决定存 0 还是 1。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    xs = [2.2, 4.0, 5.8, 7.6]
    ys = [5.3, 4.0, 2.7, 1.4]
    for i, x in enumerate(xs):
        ax1.plot([x, x], [0.9, 5.9], color=GREY, lw=1.0)
        ax1.text(x, 5.95, "BL%d" % i, ha="center", va="bottom", fontsize=9, color=PRIMARY)
    for j, y in enumerate(ys):
        ax1.plot([1.4, 8.6], [y, y], color=GREY, lw=1.0)
        ax1.text(1.25, y, "WL%d" % j, ha="right", va="center", fontsize=9, color=SECONDARY)
    for ci, rj in [(0, 0), (2, 0), (1, 1), (3, 1), (0, 2), (2, 3), (3, 3)]:
        ax1.plot([xs[ci]], [ys[rj]], "o", color=PRIMARY, ms=7)
    ax1.text(0.15, 0.15, "圆点 = 交点做了 MOS 管（存 0）；无点 = 没做管子（存 1）",
             fontsize=8.3, color="#333333")
    ax1.set_title("掩模 ROM 阵列：掩模版决定哪些交点有管子", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.plot([0.6, 9.3], [3.0, 3.0], color=SECONDARY, lw=1.4)
    ax2.text(9.4, 3.0, "WL", ha="left", va="center", fontsize=9, color=SECONDARY)
    for xc, has_mos, label in ((2.7, True, "有管：WL=1 导通，BL 被拉低 = 0"),
                               (7.3, False, "无管：WL=1 也不导通，BL 保持高 = 1")):
        ax2.plot([xc, xc], [1.3, 5.3], color=PRIMARY, lw=1.6)
        ax2.text(xc, 5.45, "BL", ha="center", va="bottom", fontsize=9, color=PRIMARY)
        ax2.add_patch(plt.Rectangle((xc - 0.36, 4.55), 0.72, 0.5, facecolor="#FFF4E0",
                                    edgecolor=ORANGE, lw=1.0))
        ax2.text(xc, 4.8, "上拉", ha="center", va="center", fontsize=7.8, color=ORANGE)
        ax2.text(xc, 5.85, "VDD", ha="center", fontsize=7.8, color=GREY)
        ax2.plot([xc - 0.25, xc, xc + 0.25], [3.0, 3.18, 3.0], color=SECONDARY, lw=1.4)
        if has_mos:
            ax2.plot([xc, xc - 0.72], [2.2, 2.2], color="#333333", lw=1.2)
            ax2.plot([xc - 0.72, xc - 0.72], [1.45, 2.2], color="#333333", lw=1.4)
            ax2.plot([xc - 1.32, xc - 1.32], [1.7, 2.65], color="#333333", lw=1.6)
            ax2.plot([xc - 1.32, xc - 1.32], [2.65, 3.0], color=SECONDARY, lw=1.2)
            ax2.plot([xc - 1.25, xc - 0.25], [1.35, 1.35], color=GREY, lw=1.2)
            ax2.text(xc - 1.55, 1.7, "MOS", ha="right", va="center", fontsize=8.2, color="#333333")
            ax2.text(xc - 0.72, 1.15, "GND", ha="center", va="top", fontsize=7.8, color=GREY)
        ax2.text(xc, 0.5, label, ha="center", fontsize=8.4, color="#333333")
    ax2.set_title("单个交点：管子就是连到地的开关", fontsize=10)
    return save(fig, "3.7", "mask-rom-cell", output_dir)


def _rom_types(output_dir):
    """ROM 家族对比：写入/擦除方式、粒度与寿命。"""
    plt = setup_matplotlib()
    headers = ["类型", "存储单元", "编程（写入）", "擦除方式", "擦除粒度 / 擦写次数", "典型用途"]
    rows = [
        ["掩模 ROM", "交点有无 MOS 管", "制造时由掩模定死", "不可擦除", "一次成型", "大批量固件"],
        ["PROM", "熔丝", "编程器大电流熔断", "不可擦除", "一次写入", "小批量、样机"],
        ["EPROM", "浮栅 MOS", "高电压注入电荷", "紫外线照射 15-20 分钟", "整片 / 约百次", "早期开发调试"],
        ["EEPROM", "浮栅 + 隧道氧化层", "电写入", "电擦除", "按字节 / 约 $10^5$ 次", "参数配置、小数据"],
        ["Flash", "浮栅 MOS", "电写入（FN 隧穿）", "电擦除（FN 隧穿）", "按块 / 约 $10^3$-$10^5$ 次", "U 盘、SSD、固件"],
    ]
    data = [headers] + rows
    nr, nc = len(data), len(headers)
    colors = []
    for r in range(nr):
        for c in range(nc):
            if r == 0:
                colors.append("#FDEBD0")
            elif r % 2 == 1:
                colors.append("#FFFFFF")
            else:
                colors.append("#F4F8FB")
    fig, (ax,) = panel_grid(1, width=12.2, height=4.3)
    heatmap(ax, [[0] * nc for _ in range(nr)], texts=data, cell_colors=colors, fontsize=8.6)
    ax.axis("off")
    ax.set_title("ROM 家族：写入与擦除方式决定了擦除粒度和用途", fontsize=11)
    return save(fig, "3.7", "rom-types-comparison", output_dir)


def _nand_nor(output_dir):
    """NAND 串联与 NOR 并联：结构决定读写粒度与密度。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.2)

    def cell_box(ax, x, y, w=2.0, h=0.58):
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, facecolor="#EAF2F8",
                                   edgecolor=PRIMARY, lw=1.1))
        ax.text(x, y, "浮栅管", ha="center", va="center", fontsize=8.0, color="#333333")

    ys = [4.75, 3.85, 2.95, 2.05]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    xc = 7.2
    ax1.plot([xc, xc], [1.45, 5.9], color=PRIMARY, lw=1.8)
    ax1.text(xc, 6.0, "BL", ha="center", va="bottom", fontsize=9.5, color=PRIMARY)
    for i, y in enumerate(ys):
        ax1.plot([1.0, xc - 1.0], [y, y], color=SECONDARY, lw=1.1)
        ax1.text(0.9, y, "WL%d" % i, ha="right", va="center", fontsize=8.5, color=SECONDARY)
        cell_box(ax1, xc, y)
        ax1.plot([xc, xc], [y - 0.29, y + 0.29], color=PRIMARY, lw=1.8)
    ax1.plot([xc - 0.45, xc + 0.45], [1.35, 1.35], color=GREY, lw=1.2)
    ax1.text(xc, 1.25, "源线 S（GND）", ha="center", va="top", fontsize=8.3, color=GREY)
    ax1.text(0.25, 0.9, "串联：一位截止，整串到 BL 的通路就断", fontsize=8.5, color="#333333")
    ax1.text(0.25, 0.3, "读/写按页，擦除按块", fontsize=8.5, color="#333333")
    ax1.set_title("NAND Flash：单元串联，密度高", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    x_src, x_bl = 3.8, 8.8
    ax2.plot([x_src, x_src], [1.45, 5.3], color=GREY, lw=1.5)
    ax2.plot([x_bl, x_bl], [1.45, 5.8], color=PRIMARY, lw=1.8)
    ax2.text(x_bl, 5.9, "BL", ha="center", va="bottom", fontsize=9.5, color=PRIMARY)
    ax2.text(x_src, 1.35, "源线 S（GND）", ha="center", va="top", fontsize=8.3, color=GREY)
    for i, y in enumerate(ys):
        ax2.plot([x_src, x_bl], [y, y], color=PRIMARY, lw=1.2)
        cell_box(ax2, (x_src + x_bl) / 2 + 0.3, y, w=1.9)
        ax2.plot([4.35, 5.65], [y, y], color=SECONDARY, lw=1.1)
        ax2.text(5.0, y + 0.2, "WL%d" % i, ha="center", va="bottom", fontsize=7.8, color=SECONDARY)
    ax2.text(0.25, 0.9, "并联：每行各自连到 BL，可单独读出", fontsize=8.5, color="#333333")
    ax2.text(0.25, 0.3, "字节/字随机读，擦除按扇区/块", fontsize=8.5, color="#333333")
    ax2.set_title("NOR Flash：单元并联，随机读快", fontsize=10)
    return save(fig, "3.7", "nand-nor-array", output_dir)


def _flash_fn_tunneling(output_dir):
    """浮栅 MOS 剖面：编程与擦除时电子隧穿方向，以及阈值电压变化。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=4.4, height=3.7)

    def stack(ax, mode):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.4)
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0.4, 0.5), 9.2, 2.5, facecolor="#F2F2F2",
                                   edgecolor="#888888", lw=1.0))
        ax.text(5.0, 0.85, "P 型衬底（P-well）", ha="center", va="center",
                fontsize=8.4, color="#333333")
        ax.add_patch(plt.Rectangle((0.7, 2.3), 1.4, 0.7, facecolor=SKY, alpha=0.45,
                                   edgecolor=SKY, lw=1.0))
        ax.text(1.4, 2.65, "S", ha="center", va="center", fontsize=8.5)
        ax.add_patch(plt.Rectangle((7.9, 2.3), 1.4, 0.7, facecolor=SKY, alpha=0.45,
                                   edgecolor=SKY, lw=1.0))
        ax.text(8.6, 2.65, "D", ha="center", va="center", fontsize=8.5)
        ax.plot([2.1, 7.9], [2.3, 2.3], color="#333333", lw=1.2)
        ax.add_patch(plt.Rectangle((3.2, 3.0), 3.6, 0.3, facecolor="#D6EAF8",
                                   edgecolor="#666666", lw=0.8))
        ax.add_patch(plt.Rectangle((3.35, 3.3), 3.3, 0.75, facecolor="#F0E442", alpha=0.55,
                                   edgecolor="#666666", lw=0.9))
        ax.text(5.0, 3.67, "浮栅 FG", ha="center", va="center", fontsize=8.5)
        ax.add_patch(plt.Rectangle((3.2, 4.05), 3.6, 0.25, facecolor="#D6EAF8",
                                   edgecolor="#666666", lw=0.8))
        ax.add_patch(plt.Rectangle((3.0, 4.3), 4.0, 0.6, facecolor=ORANGE, alpha=0.4,
                                   edgecolor=ORANGE, lw=1.0))
        ax.text(5.0, 4.6, "控制栅 CG", ha="center", va="center", fontsize=8.5)
        ax.text(3.05, 3.15, "隧道氧化层", ha="right", va="center", fontsize=7.3, color="#333333")
        ax.text(3.05, 4.17, "层间氧化层", ha="right", va="center", fontsize=7.3, color="#333333")
        if mode == "program":
            ax.text(5.0, 5.25, "CG = +15~20 V，S / D = 0 V", ha="center",
                    fontsize=8.6, color=SECONDARY)
            for x in np.linspace(3.6, 6.4, 5):
                ax.plot([x], [2.55], "o", color=PRIMARY, ms=4)
                ax.annotate("", xy=(x, 3.55), xytext=(x, 2.62),
                            arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.1))
            ax.text(5.0, 5.95, "编程（写 0）：电子隧穿进入浮栅", ha="center",
                    fontsize=9.0, color="#333333")
            ax.text(5.0, 0.15, "$V_{th}$ 升高 $\\to$ 读 0 V 不导通 = 0", ha="center",
                    fontsize=8.4, color=PRIMARY)
        else:
            ax.text(5.0, 5.25, "CG = 0 V，P-well = +15~20 V", ha="center",
                    fontsize=8.6, color=SECONDARY)
            for x in np.linspace(3.6, 6.4, 5):
                ax.plot([x], [3.55], "o", color=PRIMARY, ms=4)
                ax.annotate("", xy=(x, 2.55), xytext=(x, 3.48),
                            arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.1))
            ax.text(5.0, 5.95, "擦除（写 1）：电子被拉回衬底", ha="center",
                    fontsize=9.0, color="#333333")
            ax.text(5.0, 0.15, "$V_{th}$ 降低 $\\to$ 读 0 V 导通 = 1", ha="center",
                    fontsize=8.4, color=PRIMARY)

    stack(axes[0], "program")
    stack(axes[1], "erase")

    ax = axes[2]
    v = np.linspace(-3.2, 3.2, 500)

    def gauss(mu, sig):
        return np.exp(-0.5 * ((v - mu) / sig) ** 2)

    ax.plot(v, gauss(-1.5, 0.55), color=GREEN, lw=1.8)
    ax.fill_between(v, 0, gauss(-1.5, 0.55), color=GREEN, alpha=0.18, lw=0)
    ax.plot(v, gauss(1.5, 0.55), color=SECONDARY, lw=1.8)
    ax.fill_between(v, 0, gauss(1.5, 0.55), color=SECONDARY, alpha=0.18, lw=0)
    ax.axvline(0, color=GREY, ls="--", lw=1.2)
    ax.text(0.12, 0.86, "读电压 $V_G=0$", fontsize=8.3, color="#333333")
    ax.text(-1.5, 1.08, "擦除态（1）", ha="center", fontsize=8.3, color=GREEN)
    ax.text(1.5, 1.08, "编程态（0）", ha="center", fontsize=8.3, color=SECONDARY)
    ax.text(-1.5, 0.28, "$V_{th}<0$", ha="center", fontsize=8.3, color=GREEN)
    ax.text(1.5, 0.28, "$V_{th}>0$", ha="center", fontsize=8.3, color=SECONDARY)
    ax.set_xlim(-3.2, 3.2)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([])
    ax.set_xlabel("阈值电压 $V_{th}$（V）")
    ax.grid(True, ls="--")
    ax.set_title("读 0 V 时：导通 = 1，截止 = 0", fontsize=10)
    return save(fig, "3.7", "flash-fn-tunneling", output_dir)


def _flash_vth_levels(output_dir):
    """SLC/MLC/TLC/QLC 的阈值电压区间：位数越多，区间越密。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(4, ncols=2, width=5.4, height=2.7)
    cases = [
        ("SLC", 2, "1 位/单元", "约 $10^5$ 次"),
        ("MLC", 4, "2 位/单元", "约 $10^4$ 次"),
        ("TLC", 8, "3 位/单元", "约 3000 次"),
        ("QLC", 16, "4 位/单元", "约 1000 次"),
    ]
    palette = [PRIMARY, SKY, GREEN, ORANGE, PURPLE, SECONDARY]
    for ax, (name, n, bits, endurance) in zip(axes, cases):
        centers = np.linspace(1.0, 9.0, n)
        spacing = 8.0 / (n - 1) if n > 1 else 8.0
        sigma = min(0.55, spacing / 5.2)
        for k, c in enumerate(centers):
            xl = np.linspace(max(0.0, c - 4 * sigma), min(10.0, c + 4 * sigma), 80)
            y = np.exp(-0.5 * ((xl - c) / sigma) ** 2)
            ax.fill_between(xl, 0, y, color=palette[k % len(palette)], alpha=0.22, lw=0)
            ax.plot(xl, y, color=palette[k % len(palette)], lw=0.9)
        for c in centers[:-1]:
            ax.axvline(c + spacing / 2, color=GREY, ls=":", lw=0.8)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 1.38)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.set_title("%s：%d 个区间（%s）" % (name, n, bits), fontsize=9.5)
        ax.text(0.2, 1.16, "擦写寿命%s" % endurance, fontsize=8.2, color="#333333")
        if n > 2:
            ax.text(0.2, 0.97, "间距约为 SLC 的 1/%d" % (n // 2), fontsize=7.8, color=GREY)
    axes[2].set_xlabel("阈值电压 $V_{th}$（相对位置）")
    axes[3].set_xlabel("阈值电压 $V_{th}$（相对位置）")
    fig.suptitle("阈值电压区间：每多存 1 位，区间数翻倍、间距减半", fontsize=10.5)
    return save(fig, "3.7", "flash-vth-distribution", output_dir)


def _ram_hierarchy(output_dir):
    """存储层次与三种记位方式：SRAM、DRAM、Flash 各记在哪。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=4.0)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    tiers = [
        (5.05, 3.2, "寄存器 / SRAM Cache", PRIMARY, "最快、最贵、容量最小"),
        (3.75, 5.0, "DRAM 主存", SKY, "中速、中等容量"),
        (2.45, 6.8, "Flash SSD / U 盘", ORANGE, "最慢、最便宜、断电不丢"),
    ]
    for y, w, label, color, note in tiers:
        ax1.add_patch(plt.Rectangle((5.2 - w / 2, y - 0.38), w, 0.76, facecolor=color,
                                    alpha=0.25, edgecolor=color, lw=1.4))
        ax1.text(5.2, y, label, ha="center", va="center", fontsize=9, color="#222222")
        ax1.text(5.2, y - 0.52, note, ha="center", va="top", fontsize=7.8, color=GREY)
    ax1.annotate("", xy=(0.65, 1.9), xytext=(0.65, 5.1),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax1.text(0.35, 3.5, "越靠上：越快、越贵、越小", rotation=90, ha="center",
             va="center", fontsize=8.4, color=GREY)
    ax1.set_title("存储层次：越靠近 CPU 越快越贵", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.add_patch(plt.Rectangle((0.35, 3.55), 2.8, 1.55, facecolor="#EAF2F8",
                                edgecolor=PRIMARY, lw=1.2))
    ax2.text(1.75, 4.32, "锁存器\n（6 管）", ha="center", va="center",
             fontsize=8.6, color="#222222")
    ax2.text(1.75, 2.95, "SRAM", ha="center", fontsize=9.5, color=PRIMARY)
    ax2.text(1.75, 2.45, "触发器保持，不刷新\n快、贵、断电即失", ha="center", va="top",
             fontsize=7.7, color="#333333")
    ax2.plot([4.7, 4.7], [4.2, 5.1], color="#333333", lw=1.3)
    ax2.plot([4.45, 4.95], [4.2, 4.2], color=SECONDARY, lw=2.0)
    ax2.plot([4.45, 4.95], [3.95, 3.95], color=SECONDARY, lw=2.0)
    ax2.plot([4.7, 4.7], [3.95, 3.3], color="#333333", lw=1.3)
    ax2.text(5.2, 4.75, "1T1C", fontsize=8.8, color="#222222")
    ax2.text(5.2, 4.2, "电容存电荷", fontsize=8.0, color="#222222")
    ax2.text(5.0, 2.95, "DRAM", ha="center", fontsize=9.5, color=SECONDARY)
    ax2.text(5.0, 2.45, "要刷新，读破坏后回写\n密、便宜、断电即失", ha="center", va="top",
             fontsize=7.7, color="#333333")
    ax2.add_patch(plt.Rectangle((7.3, 3.7), 2.2, 0.35, facecolor=ORANGE, alpha=0.45,
                                edgecolor=ORANGE, lw=0.9))
    ax2.add_patch(plt.Rectangle((7.4, 4.25), 2.0, 0.35, facecolor="#F0E442", alpha=0.6,
                                edgecolor="#666666", lw=0.9))
    ax2.add_patch(plt.Rectangle((7.3, 4.8), 2.2, 0.35, facecolor="#D6EAF8",
                                edgecolor="#666666", lw=0.9))
    ax2.text(8.4, 4.42, "浮栅", ha="center", va="center", fontsize=7.8, color="#222222")
    ax2.text(8.4, 3.2, "Flash", ha="center", fontsize=9.5, color=ORANGE)
    ax2.text(8.4, 2.45, "电荷锁在氧化层间\n非易失，按块擦", ha="center", va="top",
             fontsize=7.7, color="#333333")
    ax2.set_title("三种单元：触发器 / 电容 / 浮栅", fontsize=10)
    return save(fig, "3.7", "sram-dram-flash-compare", output_dir)


def _sram_read_ratios(output_dir):
    """SRAM 读时序与 PR/CR 尺寸比约束。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=6.6, height=3.8, width_ratios=[1.25, 1.0])

    def bl_fn(t):
        return np.where(t < 1.0, 1.0, 0.15 + 0.85 * np.exp(-(t - 1.0) / 0.8))

    def blb_fn(t):
        return np.ones_like(t)

    rows = [
        {"name": "WL", "kind": "levels", "levels": [(0, 1.0, 0), (1.0, 4.9, 1)],
         "color": SECONDARY},
        {"name": "BL", "kind": "analog", "fn": bl_fn, "t0": 0, "t1": 5.2,
         "ylim": (0, 1.05), "color": PRIMARY},
        {"name": "BL'", "kind": "analog", "fn": blb_fn, "t0": 0, "t1": 5.2,
         "ylim": (0, 1.05), "color": SKY},
        {"name": "SAE", "kind": "levels", "levels": [(0, 3.1, 0), (3.1, 4.8, 1), (4.8, 5.2, 0)],
         "color": ORANGE},
        {"name": "Dout", "kind": "levels", "levels": [(0, 3.7, "x"), (3.7, 5.2, 0)],
         "color": ACCENT},
    ]
    timing(ax1, rows, t_max=5.2,
           phases=[(0, 1.0, "预充电"), (1.0, 3.1, "开 WL，位线分化"), (3.1, 5.2, "感测放大")])
    ax1.text(4.5, -3.95, "输出 0", ha="center", fontsize=7.6, color=ACCENT)
    ax1.set_title("SRAM 读时序：预充 -> 开字线 -> 位线分化 -> 感测", fontsize=10)

    names = ["上拉 PMOS\n(PU)", "存取管 NMOS\n(AX)", "下拉管 NMOS\n(PD)"]
    vals = [1.0, 1.5, 3.0]
    colors = [SKY, ORANGE, PRIMARY]
    ax2.barh([2, 1, 0], vals, color=colors, alpha=0.55, edgecolor=colors, height=0.55)
    ax2.set_yticks([2, 1, 0], names, fontsize=8.3)
    ax2.set_xlim(0, 3.6)
    ax2.set_ylim(-0.6, 3.3)
    ax2.set_xlabel("相对宽长比 W/L（示例）\n2 个上拉 + 2 个下拉 + 2 个存取 = 6 管", fontsize=8.4)
    for y, v in zip([2, 1, 0], vals):
        ax2.text(v + 0.08, y, "%.1f" % v, va="center", fontsize=8.4, color="#333333")
    ax2.text(0.03, 0.98, "PR = PU/AX = 1.0/1.5 = 0.67 < 2\nCR = PD/AX = 3.0/1.5 = 2.0 > 1",
             transform=ax2.transAxes, va="top", fontsize=8.2,
             bbox=dict(boxstyle="round", fc="#FFF8EC", ec=ORANGE, lw=0.8))
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("尺寸比约束：PR 有上限，CR 有下限", fontsize=10)
    return save(fig, "3.7", "sram-read-ratios", output_dir)


def _bit_expansion(output_dir):
    """位扩展：8 片 1M×1 共用地址，数据线各自引出一位。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=9.8, height=5.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    chip_x0, chip_x1 = 4.2, 7.0
    rows_y = [7.15 - i * 0.76 for i in range(8)]
    for i, y in enumerate(rows_y):
        ax.add_patch(plt.Rectangle((chip_x0, y - 0.28), chip_x1 - chip_x0, 0.56,
                                   facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax.text((chip_x0 + chip_x1) / 2, y, "1M×1 芯片 %d" % i, ha="center",
                va="center", fontsize=7.8)
        ax.plot([3.3, chip_x0], [y, y], color=GREY, lw=0.9)
        ax.plot([chip_x1, 8.55], [y, y], color=ACCENT, lw=0.9)
        ax.text(7.78, y + 0.11, "D%d" % i, ha="center", va="bottom",
                fontsize=8.2, color=ACCENT)
    ax.plot([3.3, 3.3], [rows_y[-1] - 0.35, rows_y[0] + 0.35], color=GREY, lw=1.6)
    ax.text(3.3, 7.55, "地址总线 A0~A19\n片选 / 读写控制（共用）", ha="center", va="bottom",
            fontsize=8.4, color="#333333")
    ax.plot([9.8, 9.8], [rows_y[-1] - 0.35, rows_y[0] + 0.35], color=ACCENT, lw=1.6)
    for y in rows_y:
        ax.plot([8.55, 9.8], [y, y], color=ACCENT, lw=0.7, ls=":")
    ax.text(9.95, 4.5, "8 位数据总线 D0~D7", rotation=90, ha="center", va="center",
            fontsize=8.8, color=ACCENT)
    ax.text(0.2, 1.0, "地址线与片选并联共用，8 片同时收到同一地址；数据线分开，每片只出 1 位，合起来 8 位。",
            fontsize=8.8, color="#333333")
    ax.text(0.2, 0.35, "容量 = 1M × 8 = 1M×8（字数不变，位数由 1 位扩成 8 位）",
            fontsize=8.8, color=PRIMARY)
    ax.set_title("位扩展：8 片 1M×1 位拼成 1M×8 位", fontsize=11)
    return save(fig, "3.7", "memory-bit-expansion", output_dir)


def _word_expansion(output_dir):
    """字扩展：4 片 256K×8 通过 2-4 译码器片选，拼成 1M×8。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=10.0, height=5.0)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    chip_x0, chip_x1 = 5.4, 8.2
    rows_y = [6.3, 4.7, 3.1, 1.5]
    ax.plot([3.9, 3.9], [1.1, 7.0], color=GREY, lw=1.5)
    ax.text(3.9, 7.15, "低位地址 A0~A17（18 位，共用）", ha="center", va="bottom",
            fontsize=8.5, color="#333333")
    ax.add_patch(plt.Rectangle((0.8, 3.2), 1.6, 2.2, facecolor="#FFF4E0",
                               edgecolor=ORANGE, lw=1.3))
    ax.text(1.6, 4.3, "2-4\n译码器", ha="center", va="center", fontsize=8.8, color="#333333")
    ax.text(0.15, 5.6, "高位地址 A18 A19", fontsize=8.4, color=ORANGE)
    ax.annotate("", xy=(0.8, 4.3), xytext=(0.15, 4.3),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2))
    ax.plot([2.4, 2.9], [4.3, 4.3], color=ORANGE, lw=1.2)
    ax.plot([2.9, 2.9], [1.5, 6.3], color=ORANGE, lw=1.2)
    for i, y in enumerate(rows_y):
        ax.add_patch(plt.Rectangle((chip_x0, y - 0.5), chip_x1 - chip_x0, 1.0,
                                   facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax.text((chip_x0 + chip_x1) / 2, y, "256K×8 芯片 %d" % i, ha="center",
                va="center", fontsize=8.0)
        ax.plot([3.9, chip_x0], [y, y], color=GREY, lw=0.9)
        ax.annotate("", xy=(chip_x0, y), xytext=(2.9, y),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.1, ls="--"))
        ax.text(chip_x0 + 0.12, y + 0.12, "CS%d" % i, fontsize=7.5, color=ORANGE)
        ax.plot([chip_x1, 9.4], [y, y], color=ACCENT, lw=0.9)
    ax.plot([9.4, 9.4], [1.0, 6.8], color=ACCENT, lw=1.5)
    ax.text(9.55, 3.9, "数据总线 D0~D7（共用，未选中片输出高阻）", rotation=90,
            ha="center", va="center", fontsize=8.2, color=ACCENT)
    ax.text(0.2, 0.85, "片选把 1M 地址空间切成 4 段：CS0 对应 A19A18=00，依次到 CS3 对应 11。",
            fontsize=8.6, color="#333333")
    ax.text(0.2, 0.3, "容量 = 4 × 256K × 8 位 = 1M×8（位数不变，字数由 256K 扩成 1M）",
            fontsize=8.6, color=PRIMARY)
    ax.set_title("字扩展：4 片 256K×8 用片选划分地址空间，拼成 1M×8", fontsize=11)
    return save(fig, "3.7", "memory-word-expansion", output_dir)


def _word_bit_expansion(output_dir):
    """字位同时扩展：4 行（字）× 2 列（位）共 8 片 256K×4 拼成 1M×8。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=10.2, height=5.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.2)
    ax.axis("off")
    col_x = [4.8, 7.8]
    row_y = [6.1, 4.5, 2.9, 1.3]
    for r, y in enumerate(row_y):
        for c, x in enumerate(col_x):
            ax.add_patch(plt.Rectangle((x - 0.9, y - 0.42), 1.8, 0.84,
                                       facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
            ax.text(x, y, "256K×4\n片 %d-%d" % (r, c), ha="center", va="center", fontsize=7.5)
    for y in row_y:
        ax.plot([5.7, 6.3], [y, y], color=ACCENT, lw=0.9)
        ax.plot([8.7, 9.5], [y, y], color=ACCENT, lw=0.9)
    ax.plot([6.3, 6.3], [0.9, 6.6], color=ACCENT, lw=1.4)
    ax.plot([9.5, 9.5], [0.9, 6.6], color=ACCENT, lw=1.4)
    ax.text(6.3, 6.75, "D0~D3", ha="center", va="bottom", fontsize=8.2, color=ACCENT)
    ax.text(9.5, 6.75, "D4~D7", ha="center", va="bottom", fontsize=8.2, color=ACCENT)
    ax.plot([3.3, 3.3], [0.6, 7.0], color=GREY, lw=1.4)
    ax.text(3.3, 7.15, "低位地址 A0~A17（共用）", ha="center", va="bottom",
            fontsize=8.3, color="#333333")
    for y in row_y:
        ax.plot([3.3, 3.9], [y, y], color=GREY, lw=0.8)
        ax.plot([3.3, 7.8], [y - 0.58, y - 0.58], color=GREY, lw=0.7)
        ax.plot([7.8, 7.8], [y - 0.58, y - 0.42], color=GREY, lw=0.7)
    ax.add_patch(plt.Rectangle((0.5, 3.0), 1.6, 2.2, facecolor="#FFF4E0",
                               edgecolor=ORANGE, lw=1.3))
    ax.text(1.3, 4.1, "2-4\n译码器", ha="center", va="center", fontsize=8.6, color="#333333")
    ax.annotate("", xy=(0.5, 4.1), xytext=(0.05, 4.1),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2))
    ax.text(0.05, 5.45, "高位地址\nA18 A19", fontsize=7.8, color=ORANGE)
    ax.plot([2.1, 2.6], [4.1, 4.1], color=ORANGE, lw=1.2)
    ax.plot([2.6, 2.6], [1.3, 6.1], color=ORANGE, lw=1.2)
    for r, y in enumerate(row_y):
        ax.plot([2.6, 7.8], [y + 0.58, y + 0.58], color=ORANGE, lw=0.8, ls="--")
        ax.plot([4.8, 4.8], [y + 0.58, y + 0.42], color=ORANGE, lw=0.8, ls="--")
        ax.plot([7.8, 7.8], [y + 0.58, y + 0.42], color=ORANGE, lw=0.8, ls="--")
        ax.text(2.75, y + 0.68, "CS%d" % r, fontsize=7.5, color=ORANGE)
    ax.text(0.15, 0.25, "芯片数 = (1M / 256K) × (8 / 4) = 4 × 2 = 8 片：按字扩 4 行，按位扩 2 列。",
            fontsize=8.8, color=PRIMARY)
    ax.set_title("字位同时扩展：4 片一行（扩字）× 2 片一列（扩位）= 8 片 256K×4", fontsize=10.5)
    return save(fig, "3.7", "memory-word-bit-expansion", output_dir)


def _rom_full_adder(output_dir):
    """8×4 ROM 实现全加器：地址 (Ci, A, B) 查表输出 (Ci+1, S)。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=6.2, height=4.6, width_ratios=[1.15, 1.0])
    headers = ["$C_i$", "$A$", "$B$", "$D_3$", "$D_2$", "$D_1{=}C_{i+1}$", "$D_0{=}S$"]
    rows = [
        ["0", "0", "0", "0", "0", "0", "0"],
        ["0", "0", "1", "0", "0", "0", "1"],
        ["0", "1", "0", "0", "0", "0", "1"],
        ["0", "1", "1", "0", "0", "1", "0"],
        ["1", "0", "0", "0", "0", "0", "1"],
        ["1", "0", "1", "0", "0", "1", "0"],
        ["1", "1", "0", "0", "0", "1", "0"],
        ["1", "1", "1", "0", "0", "1", "1"],
    ]
    table = [headers] + rows
    nr, nc = len(table), len(headers)
    colors = []
    for r in range(nr):
        for c in range(nc):
            if r == 0:
                colors.append("#FDEBD0")
            elif table[r][c] == "1":
                colors.append("#D6EAF8")
            else:
                colors.append("#FFFFFF")
    heatmap(ax1, [[0] * nc for _ in range(nr)], texts=table, cell_colors=colors, fontsize=8.8)
    ax1.axis("off")
    ax1.set_title("真值表：地址 A2A1A0 = Ci A B", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 9.6)
    ax2.axis("off")
    ys = [7.9 - i * 0.88 for i in range(8)]
    xs = [4.1, 5.5, 6.9, 8.3]
    for i, y in enumerate(ys):
        ax2.plot([3.0, 9.0], [y, y], color=GREY, lw=0.9)
        ax2.text(2.85, y, "".join(rows[i][:3]), ha="right", va="center",
                 fontsize=7.8, family="monospace")
    for x, name in zip(xs, ["D3", "D2", "D1", "D0"]):
        ax2.plot([x, x], [1.5, 8.4], color=PRIMARY, lw=0.9)
        ax2.text(x, 8.55, name, ha="center", va="bottom", fontsize=8.4, color=PRIMARY)
    for i, row in enumerate(rows):
        for c, val in enumerate(row[3:]):
            if val == "1":
                ax2.plot([xs[c]], [ys[i]], "o", color=SECONDARY, ms=6)
    ax2.text(0.1, 0.95, "字线 = 地址行；位线 = 输出位；交点有管子（圆点）就输出 1",
             fontsize=8.0, color="#333333")
    ax2.text(0.1, 0.4, "D1 存进位 Ci+1，D0 存和 S；D3、D2 恒为 0", fontsize=8.0, color="#333333")
    ax2.set_title("8×4 ROM 点阵：真值表里的 1 落在交点上", fontsize=10)
    return save(fig, "3.7", "rom-full-adder", output_dir)


def _emerging_memory(output_dir):
    """新型存储器：速度-密度定位与特点对比。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=6.2, height=4.4, width_ratios=[1.05, 1.15])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.set_xlabel("读写速度（慢 $\\to$ 快）")
    ax1.set_ylabel("存储密度（低 $\\to$ 高）")
    ax1.grid(True, ls="--")
    ax1.axhspan(5.5, 7.9, color="#EAF2F8", alpha=0.6, lw=0)
    ax1.text(0.35, 7.55, "SCM：介于 DRAM 与 NAND 之间", fontsize=8.0, color=GREY)
    pts = [
        (8.6, 2.6, "SRAM", PRIMARY),
        (6.4, 5.0, "DRAM", SECONDARY),
        (2.2, 8.6, "NAND Flash", ORANGE),
        (5.2, 6.2, "SCM", GREY),
        (7.4, 3.6, "FRAM", GREEN),
        (7.8, 4.5, "MRAM", GREEN),
        (5.6, 7.4, "RRAM", GREEN),
        (4.9, 6.9, "PCRAM", GREEN),
    ]
    for x, y, name, color in pts:
        ax1.plot([x], [y], "o", color=color, ms=8)
        ax1.text(x + 0.15, y + 0.25, name, fontsize=8.3, color=color)
    ax1.set_title("速度与密度定位（示意）", fontsize=10)

    headers = ["类型", "原理", "速度", "密度", "耐久性", "现状"]
    rows = [
        ["FRAM", "铁电效应", "快", "低", "极高", "小规模应用"],
        ["MRAM", "磁阻效应", "快（近 SRAM）", "中", "极高", "嵌入式应用"],
        ["RRAM", "电阻变化", "快", "高", "高", "研发中"],
        ["PCRAM", "相变材料", "中", "高", "中", "曾商用（Optane）"],
        ["SCM", "介于 DRAM 与 NAND", "中", "高", "中", "定位填补空缺"],
    ]
    data = [headers] + rows
    nr, nc = len(data), len(headers)
    colors = []
    for r in range(nr):
        for c in range(nc):
            if r == 0:
                colors.append("#FDEBD0")
            elif r % 2 == 1:
                colors.append("#FFFFFF")
            else:
                colors.append("#F4F8FB")
    heatmap(ax2, [[0] * nc for _ in range(nr)], texts=data, cell_colors=colors, fontsize=7.8)
    ax2.axis("off")
    ax2.set_title("新型非易失存储器对比", fontsize=10)
    return save(fig, "3.7", "emerging-memory-map", output_dir)


def _memory_metrics(output_dir):
    """存取时间与存取周期：一次读多快、下一次最早何时开始。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=6.4, height=4.0, width_ratios=[1.1, 1.15])
    rows = [
        {"name": "地址/CS", "kind": "levels",
         "levels": [(0, 0.4, 0), (0.4, 2.4, 1), (2.4, 3.2, 0), (3.2, 5.2, 1), (5.2, 5.6, 0)],
         "color": SECONDARY},
        {"name": "数据 Dout", "kind": "levels",
         "levels": [(0, 1.9, "x"), (1.9, 2.4, 1), (2.4, 4.7, "x"), (4.7, 5.2, 1), (5.2, 5.6, "x")],
         "color": ACCENT},
    ]
    timing(ax1, rows, t_max=5.6)
    ax1.annotate("", xy=(1.9, -0.5), xytext=(0.4, -0.5),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax1.text(1.15, -0.5, " $t_{AA}$ ", ha="center", va="center", fontsize=8.4,
             color=PRIMARY, bbox=dict(fc="white", ec="none", pad=0.5))
    ax1.annotate("", xy=(3.2, -1.8), xytext=(0.4, -1.8),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3))
    ax1.text(1.8, -1.8, " $t_{RC}$ ", ha="center", va="center", fontsize=8.4,
             color=ORANGE, bbox=dict(fc="white", ec="none", pad=0.5))
    ax1.set_title("存取时间 $t_{AA}$ 与存取周期 $t_{RC}$（周期含恢复/预充）", fontsize=9.5)

    headers = ["类型", "存取时间", "存取周期", "刷新", "数据保持", "擦写次数", "容量 / 价格"]
    rows = [
        ["SRAM", "约 1 ns", "约 2 ns", "不需要", "断电即失", "读写无限", "小、贵"],
        ["DRAM", "约 50 ns", "约 60 ns", "每 64 ms 逐行", "断电即失", "读写约 $10^{15}$ 次", "大、便宜"],
        ["Flash", "约 50-100 $\\mu$s", "按页 / 块", "不需要", "断电约 10 年", "约 $10^3$-$10^5$ 次", "最大、最便宜"],
    ]
    data = [headers] + rows
    nr, nc = len(data), len(headers)
    colors = []
    for r in range(nr):
        for c in range(nc):
            if r == 0:
                colors.append("#FDEBD0")
            elif r % 2 == 1:
                colors.append("#FFFFFF")
            else:
                colors.append("#F4F8FB")
    heatmap(ax2, [[0] * nc for _ in range(nr)], texts=data, cell_colors=colors, fontsize=7.8)
    ax2.axis("off")
    ax2.set_title("三类存储器的主要指标", fontsize=10)
    return save(fig, "3.7", "memory-metrics-timing", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    global plt
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 4.6), gridspec_kw={"width_ratios": [1.0, 1.05]}
    )
    _array_structure(ax1)
    _read_timing(ax2)
    fig.tight_layout()
    paths = [save_svg(fig, "3.7", "memory-array-and-timing", output_dir)]
    paths += [
        _mask_rom_cell(output_dir),
        _rom_types(output_dir),
        _nand_nor(output_dir),
        _flash_fn_tunneling(output_dir),
        _flash_vth_levels(output_dir),
        _ram_hierarchy(output_dir),
        _sram_read_ratios(output_dir),
        _bit_expansion(output_dir),
        _word_expansion(output_dir),
        _word_bit_expansion(output_dir),
        _rom_full_adder(output_dir),
        _emerging_memory(output_dir),
        _memory_metrics(output_dir),
    ]
    return paths
