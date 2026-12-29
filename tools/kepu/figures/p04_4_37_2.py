"""4.37.2 DRAM 与新兴非易失存储器的定位对比。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.37.2"]


def _memory_table(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.2, 4.3))
    ax.axis("off")

    rows = [
        ["类型", "易失性", "读速度", "单元面积", "耐久性", "存储 / 写机理"],
        ["SRAM", "易失", "最快", "大", "无限", "双稳态锁存，无需刷新"],
        ["DRAM", "易失，需刷新", "较快", "小", "高", "1T1C 电荷存储，电荷分享读出"],
        ["NAND", "非易失", "慢（按页）", "最小", "有限", "浮栅注入电子，块擦除"],
        ["STT-MRAM", "非易失", "快", "较小", "高", "自旋极化电流翻转磁化"],
        ["RRAM", "非易失", "中等", "小", "中等偏高", "导电细丝形成 / 断开"],
        ["PCM", "非易失", "中等", "小", "中等", "焦耳热驱动晶态 / 非晶态"],
    ]
    table = ax.table(cellText=rows, cellLoc="left", loc="center",
                     colWidths=[0.14, 0.15, 0.15, 0.10, 0.12, 0.34])
    table.auto_set_font_size(False)
    table.set_fontsize(9.0)
    table.scale(1.0, 1.72)

    tint = {
        "DRAM": "#FFF4E0",
        "NAND": "#F5E6F0",
        "STT-MRAM": "#E8F5EE",
        "RRAM": "#E8F5EE",
        "PCM": "#E8F5EE",
    }
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor("#EAF2F8")
            cell.set_text_props(fontweight="bold", color=PRIMARY)
        else:
            name = rows[r][0]
            cell.set_facecolor(tint.get(name, "white"))
            if c == 0:
                cell.set_text_props(fontweight="bold")

    ax.set_title("从 SRAM 到新兴 NVM：速度、面积、耐久与写机理的取舍",
                 fontsize=11.5, fontweight="bold", color="#333333", pad=14)
    ax.text(0.5, -0.02,
            "DRAM 靠电容电荷、必须刷新；NVM 靠阻态或阈值态，断电后仍保留数据。",
            transform=ax.transAxes, ha="center", va="top",
            fontsize=9, color=OKABE_ITO["grey"])
    fig.tight_layout()
    return save_svg(fig, "4.37.2", "memory-positioning", output_dir)


def _chip_structure(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(13.0, 7.1))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.15)
    ax.axis("off")

    def box(x, y, w, h, face, edge, lw=1.1, ls="-"):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.012,rounding_size=0.035",
                facecolor=face, edgecolor=edge, linewidth=lw, linestyle=ls,
            )
        )

    def label(x, y, text, size=6.6, color="#222222", weight="normal",
              rotation=0, ha="center", va="center"):
        ax.text(x, y, text, fontsize=size, color=color, fontweight=weight,
                rotation=rotation, ha=ha, va=va, linespacing=1.2)

    def arrow(xy0, xy1, color="#444444", ls="-", lw=1.1):
        ax.add_patch(
            FancyArrowPatch(
                xy0, xy1, arrowstyle="-|>", color=color, linewidth=lw,
                linestyle=ls, mutation_scale=8,
            )
        )

    # ---------------- (a) 层级树 ----------------
    ax.text(0.15, 6.98, "(a) 层级：从 1T1C 单元到 Die",
            fontsize=10.5, fontweight="bold", color="#333333")

    levels = [
        ("Die / Channel", "一颗芯片；DDR5 每片可分为 2 个独立子通道",
         "#EAF2F8", PRIMARY),
        ("Bank Group", "DDR4 典型 4 组；DDR5 每子通道最多 8 组",
         "#E8F5EE", ACCENT),
        ("Bank", "多个 Subarray + 行列译码，可独立 ACT / PRE",
         "#FFF4E0", SECONDARY),
        ("Subarray（子阵列）", "典型数百至上千行，按位线分段",
         "#F5E6F0", OKABE_ITO["reddish_purple"]),
        ("1T1C Cell", "1 个访问管 + 1 个存储电容",
         "#F2F2F2", "#777777"),
    ]
    y = 5.59
    centers = []
    for i, (title, detail, face, edge) in enumerate(levels):
        box(0.32, y, 2.95, 0.90, face, edge)
        label(1.795, y + 0.60, title, size=9.5, weight="bold", color=edge)
        if i == 3:
            label(1.795, y + 0.37, detail, size=8.0, color="#555555")
            label(1.795, y + 0.18, "边缘是本地灵敏放大器条", size=8.0, color="#555555")
        else:
            label(1.795, y + 0.28, detail, size=8.0, color="#555555")
        centers.append(y)
        y -= 1.26

    for y0 in centers[:-1]:
        arrow((1.795, y0 - 0.01), (1.795, y0 - 0.34))

    # ---------------- (b) Die floorplan ----------------
    ax.text(4.0, 6.98,
            "(b) Die floorplan（DDR4：4 Bank Group × 4 Bank = 16 Bank）",
            fontsize=10.5, fontweight="bold", color="#333333")
    ax.text(4.0, 6.72,
            "ACT 只开一个 Bank 的一个 Subarray 一行；"
            "Bank Group 交错隐藏 tCCD/tFAW/tRC",
            fontsize=8.5, color=OKABE_ITO["grey"])

    ax.add_patch(Rectangle((4.0, 0.52), 8.85, 5.95, facecolor="#FCFCFC",
                           edgecolor="#555555", linewidth=1.6))

    groups = [
        (4.55, 4.02, 0), (8.15, 4.02, 1),
        (4.55, 1.55, 2), (8.15, 1.55, 3),
    ]
    for gx, gy, gid in groups:
        ax.add_patch(Rectangle((gx, gy), 2.85, 2.35, facecolor="#F4F8FB",
                               edgecolor=PRIMARY, linewidth=1.3))
        label(gx + 0.07, gy + 2.24,
              f"Bank Group {gid}（4 Bank）", size=9.0,
              color=PRIMARY, weight="bold", ha="left")
        label(gx + 0.07, gy + 2.06,
              "Subarray ×N + 本地 SA", size=9.0,
              color="#555555", ha="left")

        for bx, by in (
            (gx + 0.07, gy + 0.98), (gx + 1.46, gy + 0.98),
            (gx + 0.07, gy + 0.06), (gx + 1.46, gy + 0.06),
        ):
            ax.add_patch(Rectangle((bx, by), 1.32, 0.84, facecolor="#EAF2F8",
                                   edgecolor="#7EA8C4", linewidth=0.9))
            # 行译码条
            ax.add_patch(Rectangle((bx + 0.04, by + 0.05), 0.08, 0.74,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY,
                                   linewidth=0.7))
            # 2×2 Subarray 网格
            for sx in (bx + 0.18, bx + 0.76):
                for sy, sh in ((by + 0.05, 0.30), (by + 0.39, 0.30)):
                    ax.add_patch(Rectangle((sx, sy), 0.52, sh,
                                           facecolor="white", edgecolor="#B8C6D1",
                                           linewidth=0.55))
            # 本地灵敏放大器条
            for sy in (by + 0.355, by + 0.695):
                ax.add_patch(Rectangle((bx + 0.18, sy), 1.10, 0.025,
                                       facecolor=SECONDARY, edgecolor="none"))

    # 列选择 / 全局 I/O 总线
    ax.add_patch(Rectangle((7.45, 1.55), 0.62, 4.82, facecolor="#E8F5EE",
                           edgecolor=ACCENT, linewidth=1.2))
    label(7.76, 3.96, "列选择 / 全局 I/O 总线", size=9.0, color=ACCENT,
          rotation=90)

    # 右侧外围
    for y0, h, text, face, edge in (
        (4.75, 1.60, "全局 I/O\nDQ 驱动", "#E8F5EE", ACCENT),
        (3.15, 1.45, "ZQ 校准\nDLL", "#F2F2F2", "#777777"),
        (1.55, 1.45, "冗余修复\n备用行 / 列", "#FFF4E0", SECONDARY),
    ):
        box(11.15, y0, 1.58, h, face, edge, lw=1.0)
        label(11.94, y0 + h / 2, text, size=9.0, color=edge)

    # 底部焊盘与配置/电源
    for x0, w, text, face, edge in (
        (4.12, 1.53, "命令 / 地址\n焊盘（CA）", "#FFF4E0", SECONDARY),
        (5.75, 1.40, "模式寄存器\nMR", "#EAF2F8", PRIMARY),
        (7.25, 2.30, "电荷泵\nVPP / VBB / VDDQ", "#F5E6F0",
         OKABE_ITO["reddish_purple"]),
        (9.65, 3.07, "DQ 焊盘（经全局 I/O 输出）", "#E8F5EE", ACCENT),
    ):
        box(x0, 0.68, w, 0.68, face, edge, lw=1.0)
        label(x0 + w / 2, 1.02, text, size=9.0, color=edge)

    # 图例
    legend = [
        (3.95, "#FFFFFF", "#B8C6D1", "Subarray 单元阵列"),
        (5.80, SECONDARY, SECONDARY, "本地灵敏放大器"),
        (7.60, "#FFF4E0", SECONDARY, "行译码器"),
        (9.35, "#E8F5EE", ACCENT, "列选 / 全局 I/O"),
        (11.10, "#F5E6F0", OKABE_ITO["reddish_purple"], "电源 / 冗余"),
    ]
    for x, face, edge, text in legend:
        ax.add_patch(Rectangle((x, 0.26), 0.14, 0.14, facecolor=face,
                               edgecolor=edge, linewidth=0.9))
        label(x + 0.19, 0.33, text, size=8.0, color="#555555", ha="left")

    ax.plot([3.68, 3.68], [0.35, 6.60], color="#DDDDDD",
            linewidth=1.0, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "4.37.2", "dram-chip-structure", output_dir)


def _dram_read_waveform(output_dir: Path | None) -> Path:
    """走一遍：一次 DRAM 读的电压演变（Cs=25 fF，CBL=250 fF，VDD=1.8 V，预充 0.9 V）。"""
    from primitives import GREY, ORANGE, panel_grid, save

    fig, (ax, axb) = panel_grid(2, width=4.8, height=4.3, width_ratios=[1.65, 1.0])

    vdd, vmid = 1.8, 0.9
    vsh = vmid + 25.0 / (25.0 + 250.0) * (vdd - vmid)  # 0.9818 V，约 +82 mV

    # 阶段色带
    phases = [
        (0.0, 1.0, "#EAF2F8", "① 预充"),
        (1.0, 2.0, "#FFF4E0", "② 开 WL\n电荷分享"),
        (2.0, 3.8, "#E8F5EE", "③ SA 使能\n放大 + 回写"),
        (3.8, 5.0, "#F5E6F0", "④ 关 WL\n再预充"),
    ]
    for t0, t1, face, name in phases:
        ax.axvspan(t0, t1, color=face, lw=0, zorder=0)
        ax.text((t0 + t1) / 2, -0.22, name, ha="center", va="center",
                fontsize=8.2, color="#444444")

    # WL 逻辑泳道（顶部）
    ax.plot([0, 1.0, 1.0, 3.8, 3.8, 5.0], [2.0, 2.0, 2.3, 2.3, 2.0, 2.0],
            color="#555555", lw=1.5, zorder=3)
    ax.text(-0.08, 2.15, "WL", ha="right", va="center", fontsize=9.5, color="#555555")
    ax.axhline(1.98, color="#DDDDDD", lw=0.8, ls="--", zorder=1)

    def hseg(x0, x1, y, color, ls="-", lw=1.8, z=3):
        ax.plot([x0, x1], [y, y], color=color, ls=ls, lw=lw, zorder=z)

    def expseg(t0, t1, fn, color, ls="-", lw=1.8, z=3):
        tt = np.linspace(t0, t1, 50)
        ax.plot(tt, fn(tt), color=color, ls=ls, lw=lw, zorder=z)

    # BL：0.9 -> 0.982 -> 1.8 -> 0.9
    hseg(0.0, 1.0, vmid, PRIMARY)
    ax.plot([1.0, 1.0], [vmid, vsh], color=PRIMARY, lw=1.8, zorder=3)
    hseg(1.0, 2.0, vsh, PRIMARY)
    expseg(2.0, 2.45, lambda t: vdd - (vdd - vsh) * np.exp(-(t - 2.0) / 0.10), PRIMARY)
    hseg(2.45, 3.8, vdd, PRIMARY)
    expseg(3.8, 4.25, lambda t: vmid + (vdd - vmid) * np.exp(-(t - 3.8) / 0.10), PRIMARY)
    hseg(4.25, 5.0, vmid, PRIMARY)

    # BLB：0.9 -> 0 -> 0.9
    hseg(0.0, 2.0, vmid, ACCENT)
    expseg(2.0, 2.45, lambda t: vmid * np.exp(-(t - 2.0) / 0.10), ACCENT)
    hseg(2.45, 3.8, 0.0, ACCENT)
    expseg(3.8, 4.25, lambda t: vmid * (1 - np.exp(-(t - 3.8) / 0.10)), ACCENT)
    hseg(4.25, 5.0, vmid, ACCENT)

    # Cs：1.8 -> 0.982 -> 1.8
    hseg(0.0, 1.0, vdd, SECONDARY, ls="--", lw=2.0, z=4)
    ax.plot([1.0, 1.0], [vdd, vsh], color=SECONDARY, ls="--", lw=2.0, zorder=4)
    hseg(1.0, 2.0, vsh, SECONDARY, ls="--", lw=2.0, z=4)
    expseg(2.0, 2.45, lambda t: vdd - (vdd - vsh) * np.exp(-(t - 2.0) / 0.10),
           SECONDARY, ls="--", lw=2.0, z=4)
    hseg(2.45, 5.0, vdd, SECONDARY, ls="--", lw=2.0, z=4)

    # 标注
    ax.text(0.5, 1.68, "Cs = 1.8 V", ha="center", va="center", fontsize=8.4, color=SECONDARY)
    ax.text(0.5, 0.68, "BL = BLB = 0.9 V", ha="center", va="center", fontsize=8.2, color=PRIMARY)
    ax.annotate("", xy=(1.22, vsh), xytext=(1.22, vmid),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax.annotate("BL +82 mV", xy=(1.23, 0.96), xytext=(1.34, 1.22),
                ha="left", va="center", fontsize=8.4, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.text(1.50, 1.55, "Cs: 1.8$\\to$0.98 V", ha="center", va="center",
            fontsize=8.4, color=SECONDARY)
    ax.text(3.05, 1.60, "BL = Cs = 1.8 V（回写）", ha="center", va="center",
            fontsize=8.4, color="#333333")
    ax.text(3.05, 0.14, "BLB = 0 V", ha="center", va="center", fontsize=8.4, color=ACCENT)
    ax.text(4.40, 1.62, "Cs 保持 1.8 V", ha="center", va="center", fontsize=8.4, color=SECONDARY)
    ax.text(4.40, 0.68, "BL = BLB = 0.9 V", ha="center", va="center", fontsize=8.2, color=PRIMARY)

    ax.set_xlim(0, 5.0)
    ax.set_ylim(-0.38, 2.48)
    ax.set_xticks([])
    ax.set_yticks([0, 0.9, 1.8])
    ax.set_ylabel("电压 (V)")
    ax.set_xlabel("时间（示意）")
    ax.grid(True, axis="y", ls=":", color="#DDDDDD")
    ax.set_axisbelow(True)
    ax.set_title("(a) 一次 DRAM 读的电压演变（$C_s$=25 fF，$C_{BL}$=250 fF）", fontsize=9.5)

    # 右侧：三个时刻的电压读数
    groups = ["分享前\n(预充后)", "分享后\n(WL 开)", "放大回写后\n(SA 使能)"]
    cs_vals = [vdd, vsh, vdd]
    bl_vals = [vmid, vsh, vdd]
    blb_vals = [vmid, vmid, 0.0]
    x = np.arange(3)
    w = 0.24
    for off, vals, color, lab in (
        (-w, cs_vals, SECONDARY, "$C_s$"),
        (0.0, bl_vals, PRIMARY, "BL"),
        (w, blb_vals, ACCENT, "BLB"),
    ):
        bars = axb.bar(x + off, vals, width=w, color=color, label=lab)
        for rect in bars:
            h = rect.get_height()
            axb.text(rect.get_x() + rect.get_width() / 2, h + 0.04, f"{h:.2f}",
                     ha="center", va="bottom", fontsize=6.8, color="#333333")
    axb.set_xticks(x)
    axb.set_xticklabels(groups, fontsize=8.0)
    axb.set_ylim(0, 2.45)
    axb.set_ylabel("电压 (V)")
    axb.set_xlabel("$\\Delta V_{BL}=\\frac{C_s}{C_s+C_{BL}}(V_{cell}-V_{DD}/2)\\approx 82$ mV",
                   fontsize=9)
    axb.grid(True, axis="y", ls="--")
    axb.set_axisbelow(True)
    axb.legend(loc="upper center", ncol=3, frameon=False, fontsize=7.4,
               handlelength=1.0, columnspacing=0.8)
    axb.set_title("(b) 三个时刻的电压读数", fontsize=9.5)

    return save(fig, "4.37.2", "dram-read-waveform", output_dir)


def _dram_cell_section(output_dir: Path | None) -> Path:
    """1T1C 单元剖面：堆叠电容（向上叠）与沟槽电容（向下挖）两种高深宽比结构。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.0))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    # ---------------- (a) 堆叠电容 ----------------
    ax = axes[0]
    ax.set_title("(a) 堆叠电容（Stacked）：电容向上叠", fontsize=10.5, fontweight="bold")
    ax.add_patch(Rectangle((0.6, 0.8), 8.8, 2.4, facecolor="#ECE8DC",
                           edgecolor="#999999", lw=1.0))
    ax.text(8.9, 1.15, "衬底", ha="right", va="center", fontsize=9, color="#555555")
    # 源 / 漏
    ax.add_patch(Rectangle((1.9, 3.2), 0.9, 0.45, facecolor="#CFE3F2",
                           edgecolor="#7EA8C4", lw=0.8))
    ax.add_patch(Rectangle((3.5, 3.2), 0.9, 0.45, facecolor="#CFE3F2",
                           edgecolor="#7EA8C4", lw=0.8))
    # 栅氧 + 栅极（WL）
    ax.add_patch(Rectangle((2.8, 3.2), 0.7, 0.12, facecolor="#F2F2F2",
                           edgecolor="#777777", lw=0.6))
    ax.add_patch(Rectangle((2.8, 3.32), 0.7, 0.55, facecolor="#FFF4E0",
                           edgecolor=SECONDARY, lw=1.2))
    ax.text(3.40, 4.50, "WL（字线）", ha="center", va="bottom", fontsize=8.8, color=SECONDARY)
    ax.text(3.15, 2.15, "访问管", ha="center", va="center", fontsize=8.8, color="#333333")
    ax.annotate("", xy=(3.15, 2.98), xytext=(3.15, 2.42),
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    # BL 接触
    ax.add_patch(Rectangle((2.15, 3.65), 0.4, 1.05, facecolor="#B8C6D1",
                           edgecolor="#555555", lw=0.7))
    ax.plot([0.9, 2.35], [4.85, 4.85], color=PRIMARY, lw=2.2)
    ax.text(0.95, 5.02, "BL（位线）", ha="left", va="bottom", fontsize=8.8, color=PRIMARY)
    # 存储节点接触
    ax.add_patch(Rectangle((3.75, 3.65), 0.4, 0.62, facecolor="#B8C6D1",
                           edgecolor="#555555", lw=0.7))
    # 堆叠电容：下极板 U 形
    ax.add_patch(Rectangle((4.15, 4.25), 0.32, 4.35, facecolor="#FFE3D0",
                           edgecolor=SECONDARY, lw=1.0))
    ax.add_patch(Rectangle((4.15, 4.25), 1.65, 0.32, facecolor="#FFE3D0",
                           edgecolor=SECONDARY, lw=1.0))
    ax.add_patch(Rectangle((5.48, 4.25), 0.32, 4.35, facecolor="#FFE3D0",
                           edgecolor=SECONDARY, lw=1.0))
    # 上极板（槽内填充 + 顶部封盖）
    ax.add_patch(Rectangle((4.50, 4.60), 0.95, 4.00, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.0))
    ax.add_patch(Rectangle((4.10, 8.60), 1.75, 0.35, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.0))
    ax.text(4.98, 6.40, "$C_s$", ha="center", va="center", fontsize=13,
            color=PRIMARY, fontweight="bold")
    ax.annotate("上极板（公共板）", xy=(5.55, 7.60), xytext=(6.35, 7.60),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("下极板（接访问管）", xy=(4.25, 5.30), xytext=(6.20, 5.20),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(5.0, 9.42, "高深宽比：把电容向上做高", ha="center", fontsize=9, color="#333333")

    # ---------------- (b) 沟槽电容 ----------------
    ax = axes[1]
    ax.set_title("(b) 沟槽电容（Trench）：电容向下挖深", fontsize=10.5, fontweight="bold")
    ax.add_patch(Rectangle((0.6, 0.8), 8.8, 4.6, facecolor="#ECE8DC",
                           edgecolor="#999999", lw=1.0))
    ax.text(8.9, 1.15, "衬底", ha="right", va="center", fontsize=9, color="#555555")
    # 沟槽
    tx, tw = 5.45, 1.30
    top_y, bot_y = 5.4, 1.15
    ax.add_patch(Rectangle((tx, bot_y), 0.26, top_y - bot_y, facecolor="#FFE3D0",
                           edgecolor=SECONDARY, lw=1.0))
    ax.add_patch(Rectangle((tx + tw - 0.26, bot_y), 0.26, top_y - bot_y,
                           facecolor="#FFE3D0", edgecolor=SECONDARY, lw=1.0))
    ax.add_patch(Rectangle((tx, bot_y), tw, 0.26, facecolor="#FFE3D0",
                           edgecolor=SECONDARY, lw=1.0))
    ax.add_patch(Rectangle((tx + 0.30, bot_y + 0.30), tw - 0.60, top_y - bot_y - 0.30,
                           facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax.text(tx + tw / 2, 3.15, "$C_s$", ha="center", va="center", fontsize=13,
            color=PRIMARY, fontweight="bold")
    # 表面访问管
    ax.add_patch(Rectangle((2.5, 5.4), 0.9, 0.45, facecolor="#CFE3F2",
                           edgecolor="#7EA8C4", lw=0.8))
    ax.add_patch(Rectangle((4.1, 5.4), 0.9, 0.45, facecolor="#CFE3F2",
                           edgecolor="#7EA8C4", lw=0.8))
    ax.add_patch(Rectangle((3.4, 5.4), 0.7, 0.12, facecolor="#F2F2F2",
                           edgecolor="#777777", lw=0.6))
    ax.add_patch(Rectangle((3.4, 5.52), 0.7, 0.55, facecolor="#FFF4E0",
                           edgecolor=SECONDARY, lw=1.2))
    ax.text(3.75, 6.22, "WL（字线）", ha="center", va="bottom", fontsize=8.8, color=SECONDARY)
    # 表面连接（漏端到沟槽下极板）
    ax.plot([5.0, tx + 0.13], [5.62, 5.62], color="#555555", lw=1.5)
    ax.plot([tx + 0.13, tx + 0.13], [5.62, top_y], color="#555555", lw=1.5)
    # BL 接触
    ax.add_patch(Rectangle((2.45, 5.85), 0.4, 0.85, facecolor="#B8C6D1",
                           edgecolor="#555555", lw=0.7))
    ax.plot([1.0, 2.65], [7.05, 7.05], color=PRIMARY, lw=2.2)
    ax.text(1.05, 7.22, "BL（位线）", ha="left", va="bottom", fontsize=8.8, color=PRIMARY)
    ax.text(3.75, 4.45, "访问管", ha="center", va="center", fontsize=8.8, color="#333333")
    ax.annotate("", xy=(3.75, 5.32), xytext=(3.75, 4.78),
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.annotate("下极板（接访问管）", xy=(tx + 0.10, 3.90), xytext=(7.00, 3.70),
                fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("上极板（公共板）", xy=(tx + tw / 2 + 0.15, 2.10), xytext=(7.00, 2.10),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(5.0, 8.15, "高深宽比：把电容向下挖深", ha="center", fontsize=9, color="#333333")

    fig.text(0.5, 0.025,
             "两者都在有限的单元面积里把极板做高 / 做深来增大 $C_s$，让电荷分享的位线摆幅不至于太小；"
             "代价是工艺更难、漏电与电容一致性要控制。",
             ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    return save_svg(fig, "4.37.2", "dram-cell-section", output_dir)


def _hbm_stack(output_dir: Path | None) -> Path:
    """HBM 堆叠剖面：多层 DRAM die 经 TSV、微凸点堆叠，经中介层连到逻辑芯片。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(12.2, 6.2))
    ax.set_xlim(0, 14.6)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    ax.text(0.25, 8.22, "HBM：多层 DRAM die 用 TSV 垂直堆叠，经中介层连到逻辑芯片",
            fontsize=12, fontweight="bold", color="#333333")
    ax.text(0.25, 7.86,
            "TSV 是穿过硅片的垂直导线，微凸点把上下层 die 接起来；层数越多、通道越宽，单位面积带宽越高。",
            fontsize=8.8, color=OKABE_ITO["grey"])

    # 封装基板与 C4 凸点
    ax.add_patch(Rectangle((0.5, 0.42), 13.2, 0.72, facecolor="#ECE8DC",
                           edgecolor="#999999", lw=1.1))
    ax.text(0.72, 0.78, "封装基板（Substrate）", ha="left", va="center",
            fontsize=9, color="#555555")
    for cx in np.arange(1.2, 13.0, 1.55):
        ax.add_patch(Circle((cx, 1.30), 0.11, facecolor="#B8C6D1",
                            edgecolor="#555555", lw=0.7))
    ax.annotate("C4 凸点", xy=(12.55, 1.30), xytext=(13.55, 1.30),
                fontsize=8.6, color="#555555", va="center",
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))

    # 硅中介层
    ax.add_patch(Rectangle((0.8, 1.58), 12.6, 0.78, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.3))
    ax.text(0.98, 1.74, "中介层（Interposer，含 TSV 与布线）", ha="left", va="center",
            fontsize=9, color=PRIMARY)
    for cx in list(np.arange(1.2, 13.0, 1.55)) + [8.85, 9.57, 10.29, 11.01, 11.73, 12.45]:
        ax.plot([cx, cx], [1.60, 2.34], color="#E69F00", lw=0.9, alpha=0.8, zorder=1)

    # HBM 堆叠
    hx0, hx1 = 1.7, 6.5
    hcx = (hx0 + hx1) / 2
    tsv_xs = [2.35, 3.25, 4.15, 5.05, 5.95]

    # 基础逻辑 die
    ax.add_patch(Rectangle((hx0, 2.62), hx1 - hx0, 0.68, facecolor="#E8F5EE",
                           edgecolor=ACCENT, lw=1.2))
    ax.text(hcx, 2.96, "基础逻辑 die（Base Logic）", ha="center", va="center",
            fontsize=8.6, color=ACCENT, fontweight="bold")
    # 微凸点：中介层 <-> 基础逻辑 die
    for cx in tsv_xs:
        ax.add_patch(Circle((cx, 2.50), 0.085, facecolor="#E69F00",
                            edgecolor="#8A5A00", lw=0.6))

    # DRAM 核心 die（5 层示意）
    die_h = 0.60
    gaps = 0.16
    y = 3.42
    for i in range(5):
        ax.add_patch(Rectangle((hx0, y), hx1 - hx0, die_h, facecolor="#F4F8FB",
                               edgecolor=PRIMARY, lw=1.0))
        # TSV 穿过每一层
        for cx in tsv_xs:
            ax.plot([cx, cx], [y, y + die_h], color="#E69F00", lw=1.4, zorder=3)
        # 层间微凸点
        if i < 4:
            for cx in tsv_xs:
                ax.add_patch(Circle((cx, y + die_h + gaps / 2), 0.075,
                                    facecolor="#E69F00", edgecolor="#8A5A00", lw=0.5))
        y += die_h + gaps
    ax.text(hcx, 3.42 + 4 * (die_h + gaps) + die_h / 2, "DRAM 核心 die",
            ha="center", va="center", fontsize=8.8, color=PRIMARY, fontweight="bold")
    ax.text(hx0 + 0.06, 7.28, "HBM（High Bandwidth Memory）", ha="left", va="bottom",
            fontsize=10.5, color="#333333", fontweight="bold")

    # TSV 与微凸点标注
    ax.annotate("TSV（硅通孔）", xy=(5.95, 6.80), xytext=(6.72, 6.95),
                fontsize=8.6, color="#8A5A00", va="center",
                arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.9))
    ax.annotate("微凸点（die 之间）", xy=(6.40, 5.48), xytext=(6.72, 5.55),
                fontsize=8.6, color="#8A5A00", va="center",
                arrowprops=dict(arrowstyle="->", color="#8A5A00", lw=0.9))

    # 逻辑芯片
    ax.add_patch(Rectangle((8.45, 2.62), 4.15, 1.78, facecolor="#EAF2F8",
                           edgecolor=PRIMARY, lw=1.2))
    ax.text(10.52, 3.51, "逻辑芯片\n（GPU / ASIC / SoC）", ha="center", va="center",
            fontsize=9.2, color=PRIMARY, fontweight="bold", linespacing=1.3)
    for cx in np.arange(8.85, 12.45, 0.72):
        ax.add_patch(Circle((cx, 2.50), 0.085, facecolor="#E69F00",
                            edgecolor="#8A5A00", lw=0.6))

    # 中介层布线：HBM 与逻辑芯片之间的通道
    for yy in (1.88, 2.03, 2.18):
        ax.plot([hx1 + 0.08, 8.37], [yy, yy], color=ACCENT, lw=1.2)
    ax.annotate("通道（Channel）\n经中介层布线互连", xy=(7.45, 2.15), xytext=(7.45, 3.35),
                ha="center", va="bottom", fontsize=8.6, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))

    fig.tight_layout()
    return save_svg(fig, "4.37.2", "hbm-stack", output_dir)


def _otp_polarity(output_dir: Path | None) -> Path:
    """掩模 ROM / eFuse / anti-fuse：编程前后状态、极性与编程条件并排对比。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyBboxPatch, Rectangle
    from primitives import ORANGE

    fig, ax = plt.subplots(figsize=(12.0, 6.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.4)
    ax.axis("off")

    ax.text(0.2, 7.08, "掩模 ROM、eFuse 与 anti-fuse：编程前后状态与极性对比",
            fontsize=12.5, fontweight="bold", color="#333333")
    ax.text(0.2, 6.68,
            "三者都只能编程一次、可多次读取；eFuse 与 anti-fuse 的阻态变化方向正好相反，0/1 极性以数据手册为准。",
            fontsize=8.8, color=OKABE_ITO["grey"])

    def cell_box(x0, y0, w, h, title, face, edge, state, state_color, note):
        ax.add_patch(FancyBboxPatch((x0, y0), w, h,
                                    boxstyle="round,pad=0.015,rounding_size=0.06",
                                    facecolor=face, edgecolor=edge, lw=1.1))
        ax.text(x0 + w / 2, y0 + h - 0.24, title, ha="center", va="center",
                fontsize=8.4, color=edge, fontweight="bold")
        ax.text(x0 + w / 2, y0 + 0.78, state, ha="center", va="center",
                fontsize=9.0, color=state_color, fontweight="bold")
        ax.text(x0 + w / 2, y0 + 0.34, note, ha="center", va="center",
                fontsize=8.2, color="#444444")

    # ---------------- 图标 ----------------
    def icon_transistor(cx, cy):
        ax.plot([cx - 0.72, cx + 0.42], [cy + 0.46, cy + 0.46], color=PRIMARY, lw=1.8)
        ax.text(cx + 0.48, cy + 0.46, "BL", ha="left", va="center", fontsize=8, color=PRIMARY)
        ax.plot([cx - 0.28, cx - 0.28], [cy + 0.46, cy + 0.16], color="#555555", lw=1.4)
        ax.plot([cx - 0.28, cx - 0.28], [cy - 0.16, cy - 0.46], color="#555555", lw=1.4)
        ax.plot([cx - 0.42, cx - 0.42], [cy - 0.20, cy + 0.20], color=SECONDARY, lw=2.0)
        ax.plot([cx - 0.62, cx - 0.42], [cy, cy], color=SECONDARY, lw=1.4)
        ax.text(cx - 0.58, cy + 0.16, "WL", ha="center", va="bottom",
                fontsize=7.5, color=SECONDARY)
        ax.plot([cx - 0.46, cx - 0.10], [cy - 0.46, cy - 0.46], color="#555555", lw=1.4)

    def icon_open(cx, cy):
        ax.plot([cx - 0.72, cx + 0.42], [cy + 0.46, cy + 0.46], color=PRIMARY, lw=1.8)
        ax.text(cx + 0.48, cy + 0.46, "BL", ha="left", va="center", fontsize=8, color=PRIMARY)
        ax.plot([cx - 0.28, cx - 0.28], [cy + 0.46, cy + 0.14], color="#555555", lw=1.4)
        ax.plot([cx - 0.28, cx - 0.28], [cy - 0.14, cy - 0.46], color="#555555", lw=1.4)
        ax.plot([cx - 0.42, cx - 0.14], [cy, cy], color=SECONDARY, ls="--", lw=1.2)
        ax.text(cx + 0.05, cy, "断开", ha="left", va="center", fontsize=8, color="#777777")

    def icon_fuse(cx, cy, blown=False):
        ax.plot([cx - 0.78, cx - 0.34], [cy, cy], color="#555555", lw=2.0)
        ax.plot([cx + 0.34, cx + 0.78], [cy, cy], color="#555555", lw=2.0)
        if not blown:
            ax.add_patch(Rectangle((cx - 0.34, cy - 0.13), 0.68, 0.26,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.3))
            ax.text(cx, cy + 0.34, "熔丝完整", ha="center", va="center",
                    fontsize=8, color=SECONDARY)
        else:
            ax.plot([cx - 0.34, cx - 0.20], [cy, cy], color=SECONDARY, lw=2.0)
            ax.plot([cx + 0.20, cx + 0.34], [cy, cy], color=SECONDARY, lw=2.0)
            ax.plot([cx - 0.20, cx - 0.06], [cy + 0.10, cy - 0.10], color=SECONDARY, lw=1.2)
            ax.plot([cx + 0.20, cx + 0.06], [cy - 0.10, cy + 0.10], color=SECONDARY, lw=1.2)
            ax.text(cx, cy + 0.34, "熔丝熔断", ha="center", va="center",
                    fontsize=8, color=SECONDARY)

    def icon_antifuse(cx, cy, broken=False):
        ax.plot([cx, cx], [cy + 0.58, cy + 0.16], color="#555555", lw=1.8)
        ax.plot([cx, cx], [cy - 0.16, cy - 0.58], color="#555555", lw=1.8)
        ax.plot([cx - 0.52, cx + 0.52], [cy + 0.16, cy + 0.16], color=PRIMARY, lw=2.2)
        ax.plot([cx - 0.52, cx + 0.52], [cy - 0.16, cy - 0.16], color=PRIMARY, lw=2.2)
        if not broken:
            ax.text(cx + 0.24, cy + 0.42, "绝缘层", ha="left", va="center",
                    fontsize=8, color=PRIMARY)
        else:
            ax.plot([cx, cx], [cy - 0.16, cy + 0.16], color=SECONDARY, lw=2.0)
            ax.plot([cx - 0.08, cx + 0.08], [cy + 0.04, cy - 0.04], color=SECONDARY, lw=1.4)
            ax.text(cx + 0.24, cy + 0.42, "击穿", ha="left", va="center",
                    fontsize=8, color=SECONDARY)

    # ---------------- 三列 ----------------
    cols = [
        {
            "cx": 2.1, "name": "掩模 ROM", "color": PRIMARY, "face": "#EAF2F8",
            "left": ("制造：有晶体管", icon_transistor, "选中放电 $\\to$ 读 0", "读 0", "单元接入位线"),
            "right": ("制造：无晶体管", icon_open, "预充保持 $\\to$ 读 1", "读 1", "单元不接入位线"),
            "cond": "编程条件：掩模 / 注入层定义\n制造时一次成型，之后不可更改",
        },
        {
            "cx": 6.0, "name": "eFuse（电子熔丝）", "color": SECONDARY, "face": "#FFF4E0",
            "left": ("初始：未编程", lambda cx, cy: icon_fuse(cx, cy, False), "低阻 $\\to$ 读 0", "读 0", "熔丝完整、通路导通"),
            "right": ("编程后：已编程", lambda cx, cy: icon_fuse(cx, cy, True), "高阻 $\\to$ 读 1", "读 1", "熔丝熔断、通路断开"),
            "cond": "编程条件：大电流熔断\nmA 级电流烧断细金属 / 多晶硅",
        },
        {
            "cx": 9.9, "name": "anti-fuse（反熔丝）", "color": ACCENT, "face": "#E8F5EE",
            "left": ("初始：未编程", lambda cx, cy: icon_antifuse(cx, cy, False), "高阻 $\\to$ 读 0", "读 0", "两极之间绝缘"),
            "right": ("编程后：已编程", lambda cx, cy: icon_antifuse(cx, cy, True), "低阻 $\\to$ 读 1", "读 1", "氧化层击穿、形成通路"),
            "cond": "编程条件：高电压击穿\n>10 V 击穿薄氧化层形成导电通路",
        },
    ]

    y0, h = 3.18, 2.45
    for col in cols:
        cx = col["cx"]
        ax.text(cx, 6.08, col["name"], ha="center", va="center",
                fontsize=10.8, fontweight="bold", color=col["color"])
        for key, x0 in (("left", cx - 1.85), ("right", cx + 0.05)):
            title, icon, state, _badge, note = col[key]
            cell_box(x0, y0, 1.80, h, title, col["face"], col["color"], state, col["color"], note)
            icon(x0 + 0.90, y0 + 1.48)
        ax.add_patch(FancyBboxPatch((cx - 1.85, 1.62), 3.70, 1.02,
                                    boxstyle="round,pad=0.015,rounding_size=0.06",
                                    facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=1.0))
        ax.text(cx, 2.13, col["cond"], ha="center", va="center",
                fontsize=8.4, color="#333333", linespacing=1.45)

    ax.add_patch(FancyBboxPatch((0.35, 0.35), 11.30, 0.88,
                                boxstyle="round,pad=0.015,rounding_size=0.08",
                                facecolor="#FFF8E8", edgecolor=ORANGE, lw=1.0))
    ax.text(6.0, 0.79,
            "极性对照：eFuse 由低阻（0）变高阻（1）；anti-fuse 由高阻（0）变低阻（1）；"
            "掩模 ROM 靠制造时有无晶体管定 0/1。",
            ha="center", va="center", fontsize=9.2, color="#333333")

    fig.tight_layout()
    return save_svg(fig, "4.37.2", "otp-polarity", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _memory_table(output_dir),
        _chip_structure(output_dir),
        _dram_read_waveform(output_dir),
        _dram_cell_section(output_dir),
        _hbm_stack(output_dir),
        _otp_polarity(output_dir),
    ]
