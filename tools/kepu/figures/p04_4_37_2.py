"""4.37.2 DRAM 与新兴非易失存储器的定位对比。"""

from pathlib import Path

from common import OKABE_ITO, PRIMARY, save_svg, setup_matplotlib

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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_memory_table(output_dir)]
