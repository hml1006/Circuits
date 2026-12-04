"""4.37.2 DRAM 与新兴非易失存储器的定位对比。"""

from pathlib import Path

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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_memory_table(output_dir), _chip_structure(output_dir)]
