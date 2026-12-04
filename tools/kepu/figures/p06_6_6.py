"""6.6 嵌入式系统：启动/构建流程与 RTOS 调度时间线。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.6"]


def _box(ax, x, y, w, h, text, color, fs=8.8):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            facecolor=color,
            alpha=0.12,
            edgecolor=color,
            linewidth=1.4,
        )
    )
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, linespacing=1.35)


def _flow(ax, x, ys, items, colors, title):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(items) + 1.4)
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    for i, (item, y, color) in enumerate(zip(items, ys, colors)):
        _box(ax, x, y, 8.4, 0.68, item, color)
        if i < len(items) - 1:
            ax.add_patch(
                FancyArrowPatch((x, y - 0.36), (x, ys[i + 1] + 0.36),
                                arrowstyle="-|>", mutation_scale=11,
                                color=OKABE_ITO["grey"], lw=1.2)
            )


def _boot_and_build(output_dir: Path | None) -> Path:
    """左：上电到 main；右：.c 到 .bin 的构建链。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 5.0))

    boot = [
        "上电复位 → 取向量表",
        "BootROM：初始化时钟/判断介质",
        "Bootloader：加载应用镜像",
        "拷贝 .data，清零 .bss",
        "初始化栈、堆与 C 库",
        "调用 main()",
    ]
    col1 = [OKABE_ITO["grey"], PRIMARY, PRIMARY, ACCENT, ACCENT, SECONDARY]
    _flow(ax1, 5.0, np.linspace(6.5, 1.0, len(boot)), boot, col1, "启动：从上电到 main")

    build = [
        "main.c / *.c",
        "预处理 → main.i",
        "编译 → main.s",
        "汇编 → main.o",
        "链接（linker.ld）→ firmware.elf",
        "objcopy → firmware.bin / .hex",
    ]
    col2 = [SECONDARY, OKABE_ITO["orange"], OKABE_ITO["orange"], PRIMARY, ACCENT,
            OKABE_ITO["bluish_green"]]
    _flow(ax2, 5.0, np.linspace(6.5, 1.0, len(build)), build, col2,
          "构建：从源文件到可烧录镜像")

    fig.tight_layout()
    return save_svg(fig, "6.6", "6-6-boot-build", output_dir)


def _scheduling(output_dir: Path | None) -> Path:
    """RTOS 优先级调度与优先级反转时间线。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.6, 4.3))
    ax.set_xlim(0, 12)
    ax.set_ylim(0.3, 4.1)

    rows = {"低优先级 L": 1.2, "中优先级 M": 2.2, "高优先级 H": 3.2}
    for name, y in rows.items():
        ax.axhline(y, color="#EEEEEE", lw=8, zorder=0)
        ax.text(-0.1, y, name, ha="right", va="center", fontsize=9.5)

    def seg(x0, x1, y, color, label="", alpha=0.35, hatch=None):
        ax.barh(y, x1 - x0, left=x0, height=0.5, color=color, alpha=alpha,
                edgecolor=color, hatch=hatch)
        if label:
            ax.text((x0 + x1) / 2, y, label, ha="center", va="center", fontsize=8.5)

    seg(0, 3.0, rows["低优先级 L"], PRIMARY, "运行（持锁）")
    seg(3.0, 6.5, rows["低优先级 L"], OKABE_ITO["grey"], "就绪", alpha=0.15, hatch="//")
    seg(6.5, 8.0, rows["低优先级 L"], PRIMARY, "运行")
    seg(8.0, 12.0, rows["低优先级 L"], OKABE_ITO["grey"], "就绪", alpha=0.15, hatch="//")

    seg(3.0, 6.5, rows["中优先级 M"], SECONDARY, "运行（抢占 L）")
    seg(6.5, 8.0, rows["中优先级 M"], OKABE_ITO["grey"], "就绪", alpha=0.15, hatch="//")
    seg(8.0, 11.0, rows["中优先级 M"], SECONDARY, "运行")

    seg(3.0, 8.0, rows["高优先级 H"], ACCENT, "阻塞：等 L 释放锁", alpha=0.2, hatch="xx")
    seg(8.0, 10.0, rows["高优先级 H"], ACCENT, "运行")
    seg(10.0, 12.0, rows["高优先级 H"], OKABE_ITO["grey"], "就绪", alpha=0.15, hatch="//")

    ax.annotate("", xy=(3.0, 3.55), xytext=(8.0, 3.55),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(5.5, 3.68, "优先级反转窗口：M 抢占了持锁的 L", ha="center",
            fontsize=9, color=SECONDARY)
    ax.set_xticks(range(0, 13, 2))
    ax.set_xlabel("时间 (ms，示意)")
    ax.set_yticks([])
    ax.set_title("RTOS 调度：高优先级就绪即抢占，长临界区会把反转窗口拉长")
    ax.grid(True, axis="x", ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.6", "6-6-scheduling", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_boot_and_build(output_dir), _scheduling(output_dir)]
