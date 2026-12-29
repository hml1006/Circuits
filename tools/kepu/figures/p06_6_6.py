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


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.6）：启动/链接/中断/RTOS/内存/驱动图解
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, panel_grid, save  # noqa: E402


def _arrow(ax, p0, p1, color=GREY, lw=1.2, rad=0.0, style="-|>", ms=11):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
            connectionstyle="arc3,rad=%.2f" % rad, shrinkA=2, shrinkB=2,
        )
    )


def _system_layers(output_dir: Path | None) -> Path:
    """第 1 节：硬件组成与软件分层栈。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4))

    ax1.set_xlim(-5.0, 5.0)
    ax1.set_ylim(-4.0, 4.2)
    ax1.axis("off")
    ax1.set_title("硬件组成：MCU/SoC 与外围芯片", fontsize=10.5)
    _box(ax1, 0.0, 0.0, 3.6, 1.3, "MCU / SoC\nCPU + 总线 + 片上外设", PRIMARY, fs=9)
    parts = [
        ("电源", -3.4, 2.7, SECONDARY),
        ("时钟", 0.0, 3.1, ACCENT),
        ("复位", 3.4, 2.7, SECONDARY),
        ("存储", -3.4, -2.7, ORANGE),
        ("外设", 0.0, -3.1, ORANGE),
    ]
    for name, x, y, c in parts:
        _box(ax1, x, y, 1.7, 0.75, name, c, fs=9.5)
        _arrow(ax1, (x * 0.62, y * 0.62), (x * 0.28, y * 0.28), color=c)
    ax1.text(3.4, -2.7, "（再加上软件）", ha="center", va="center", fontsize=8.5, color="#555555")

    ax2.set_xlim(-4.8, 4.8)
    ax2.set_ylim(-0.5, 4.9)
    ax2.axis("off")
    ax2.set_title("软件分层：从硬件到应用", fontsize=10.5)
    layers = [
        ("硬件", "CPU、存储器、外设、总线", GREY),
        ("启动代码", "Boot ROM、Bootloader", SECONDARY),
        ("内核", "RTOS/Linux、任务调度、内存管理", PRIMARY),
        ("驱动", "UART、SPI、I2C、GPIO、ADC、DMA", ACCENT),
        ("应用", "控制算法、通信协议、UI", ORANGE),
    ]
    for i, (name, desc, c) in enumerate(layers):
        y = 0.35 + i * 0.86
        ax2.add_patch(plt.Rectangle((-4.2, y - 0.34), 8.4, 0.68, facecolor=c, alpha=0.14,
                                    edgecolor=c, lw=1.3))
        ax2.text(-4.0, y, name, ha="left", va="center", fontsize=9.5, color=c)
        ax2.text(-1.9, y, desc, ha="left", va="center", fontsize=8.5, color="#333333")
    _arrow(ax2, (-4.55, 0.2), (-4.55, 4.2), color=GREY)
    ax2.text(-4.75, 2.2, "抽象层次升高", rotation=90, ha="center", va="center",
             fontsize=8.5, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-system-layers", output_dir)


def _address_space(output_dir: Path | None) -> Path:
    """2.2 链接脚本：Flash/RAM 段布局与 .data 拷贝、.bss 清零。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.8, 4.9))
    ax.set_xlim(-0.6, 11.2)
    ax.set_ylim(-1.3, 8.4)
    ax.axis("off")
    ax.set_title("链接脚本：Flash 与 RAM 的地址空间（高度示意，不按字节比例）", fontsize=11)

    def seg(x, y, w, h, text, color, fs=8.8):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, alpha=0.18, edgecolor=color, lw=1.3))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    xf, wb = 0.2, 3.4
    ax.text(xf + wb / 2, 8.0, "FLASH  512 KB  (rx)", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(xf - 0.1, 0.2, "0x08000000", ha="right", va="bottom", fontsize=8.5, color="#555555")
    ax.text(xf - 0.1, 7.6, "0x08080000", ha="right", va="top", fontsize=8.5, color="#555555")
    seg(xf, 0.2, wb, 3.4, ".text\n代码", PRIMARY)
    seg(xf, 3.6, wb, 1.5, ".rodata\n常量", SKY)
    seg(xf, 5.1, wb, 1.1, ".data 初值\n（存在 Flash）", SECONDARY)
    ax.add_patch(plt.Rectangle((xf, 6.2), wb, 1.4, facecolor="none", edgecolor=GREY, lw=1.0, ls="--"))
    ax.text(xf + wb / 2, 6.9, "空闲", ha="center", va="center", fontsize=8.5, color="#666666")

    xr = 7.2
    ax.text(xr + wb / 2, 8.0, "RAM  128 KB  (rwx)", ha="center", fontsize=9.5, color=PRIMARY)
    ax.text(xr - 0.1, 0.2, "0x20000000", ha="right", va="bottom", fontsize=8.5, color="#555555")
    ax.text(xr - 0.1, 7.6, "0x20020000", ha="right", va="top", fontsize=8.5, color="#555555")
    seg(xr, 0.2, wb, 1.1, ".data", SECONDARY)
    seg(xr, 1.3, wb, 1.2, ".bss\n（启动清零）", ACCENT)
    seg(xr, 2.5, wb, 1.5, "heap 堆\n向上增长", ORANGE)
    ax.add_patch(plt.Rectangle((xr, 4.0), wb, 1.6, facecolor="none", edgecolor=GREY, lw=1.0, ls="--"))
    ax.text(xr + wb / 2, 4.8, "剩余空间\n（堆栈余量）", ha="center", va="center", fontsize=8.5, color="#666666")
    seg(xr, 5.6, wb, 2.0, "stack 栈\n向下增长\n（栈顶 0x20020000）", PURPLE, fs=8.2)

    _arrow(ax, (xf + wb + 0.05, 5.65), (xr - 0.05, 0.75), color=SECONDARY, lw=1.8, rad=-0.18)
    ax.text(5.6, 4.55, "启动拷贝 .data\nFlash $\\to$ RAM", ha="center", va="center", fontsize=9,
            color=SECONDARY, bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.annotate("启动清零 .bss", xy=(xr - 0.05, 1.9), xytext=(5.5, 1.9), fontsize=9, color=ACCENT,
                va="center", ha="center", arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2))
    ax.annotate("", xy=(xr + 0.35, 3.9), xytext=(xr + 0.35, 2.7),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    ax.annotate("", xy=(xr + 0.35, 5.7), xytext=(xr + 0.35, 7.4),
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.5))
    ax.text(5.5, -0.85, "栈与堆相向增长，中间余量不足就会栈溢出；.data 初值在 Flash，运行期在 RAM",
            ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-address-space", output_dir)


def _vector_table(output_dir: Path | None) -> Path:
    """2.3 向量表布局与 VTOR 重定位。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5))
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.set_title("向量表：地址 0x00 存栈顶，0x04 存复位入口", fontsize=10.3)
    rows = [
        ("0x00", "MSP 初值（栈顶 0x20020000）", PRIMARY),
        ("0x04", "Reset_Handler（复位入口）", SECONDARY),
        ("0x08", "NMI", ACCENT),
        ("0x0C", "HardFault", ACCENT),
        ("0x10", "... 其他异常", GREY),
        ("0x40", "IRQ0 ... 外设中断入口", ORANGE),
    ]
    for i, (addr, name, c) in enumerate(rows):
        y = 5.6 - i * 0.85
        ax1.add_patch(plt.Rectangle((0.3, y - 0.32), 5.4, 0.64, facecolor=c, alpha=0.14,
                                    edgecolor=c, lw=1.2))
        ax1.text(0.55, y, addr, ha="left", va="center", fontsize=9, family="monospace", color=c)
        ax1.text(1.55, y, name, ha="left", va="center", fontsize=8.8, color="#222222")
    ax1.text(0.3, 0.15, "每项 4 字节，CPU 取入口地址 = *(VTOR + 4 x 异常号)", fontsize=8.5, color="#555555")

    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.set_title("VTOR 重定位：Bootloader 跳到 App", fontsize=10.3)
    _box(ax2, 2.0, 4.9, 3.2, 1.0, "Bootloader 向量表\n0x08000000", SECONDARY, fs=8.8)
    _box(ax2, 4.0, 2.0, 3.2, 1.0, "App 向量表\n0x08008000", PRIMARY, fs=8.8)
    _arrow(ax2, (2.6, 4.3), (4.0, 2.55), color=ORANGE, lw=1.8)
    ax2.text(1.7, 2.5, "跳转前设置\nVTOR = 0x08008000", ha="center", va="center", fontsize=8.8, color=ORANGE)
    ax2.text(3.0, 0.8, "VTOR 变了，同一个异常号\n就从新向量表里取入口", ha="center", va="center", fontsize=8.8, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-vector-table", output_dir)


def _toolchain(output_dir: Path | None) -> Path:
    """3.1 工具链：交叉编译 host 到 target。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10.8, 4.4))
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("交叉编译：在 PC 上生成目标板能执行的代码", fontsize=11)
    _box(ax, 1.8, 3.2, 3.0, 1.5, "开发主机 (x86_64)\nmain.c + linker.ld\n编辑器 / make", PRIMARY, fs=8.8)
    _box(ax, 6.2, 4.5, 3.2, 1.0, "arm-none-eabi-gcc\n裸机 / RTOS", ACCENT, fs=8.8)
    _box(ax, 6.2, 3.2, 3.2, 1.0, "aarch64-linux-gnu-gcc\nLinux 应用", ACCENT, fs=8.8)
    _box(ax, 6.2, 1.8, 3.2, 0.85, "clang / llvm（可选）", GREY, fs=8.8)
    _box(ax, 10.6, 3.2, 3.0, 1.5, "目标板\nCortex-M4 / aarch64\n运行 firmware.bin", SECONDARY, fs=8.8)
    for y in (4.5, 3.2):
        _arrow(ax, (3.35, 3.2), (4.55, y), color=PRIMARY)
        _arrow(ax, (7.85, y), (9.05, 3.2), color=PRIMARY)
    ax.text(6.2, 0.75, "编译器在 PC 上运行，产出的是目标 CPU 的指令；本地编译则是 PC 编译、PC 运行",
            ha="center", fontsize=8.8, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-toolchain", output_dir)


def _volatile_opt(output_dir: Path | None) -> Path:
    """3.3 优化与调试：volatile 对寄存器读的影响。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.2))

    def panel(ax, title, lines, result, color, cached):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.2)
        ax.axis("off")
        ax.set_title(title, fontsize=10.2)
        ax.add_patch(plt.Rectangle((0.3, 3.3), 9.4, 2.4, facecolor="#F7F7F7", edgecolor=GREY, lw=1.0))
        for i, ln in enumerate(lines):
            ax.text(0.55, 5.25 - i * 0.48, ln, ha="left", va="center", fontsize=8.4,
                    color=color if i == 0 else "#222222")
        ax.text(0.3, 2.55, "REG 实际值", ha="left", va="center", fontsize=8.5)
        ax.text(0.3, 1.55, "CPU 读到的值", ha="left", va="center", fontsize=8.5)
        ax.plot([2.6, 4.5, 4.5, 9.4], [2.75, 2.75, 2.25, 2.25], color=PRIMARY, lw=1.6)
        ax.text(3.55, 2.95, "0", ha="center", fontsize=8)
        ax.text(6.9, 2.45, "1", ha="center", fontsize=8)
        if cached:
            ax.plot([2.6, 9.4], [1.75, 1.75], color=SECONDARY, lw=1.6)
            ax.text(6.0, 1.35, "一直读到缓存的 0", ha="center", fontsize=8.3, color=SECONDARY)
        else:
            ax.plot([2.6, 4.7, 4.7, 9.4], [1.75, 1.75, 1.25, 1.25], color=ACCENT, lw=1.6)
            ax.text(6.9, 0.95, "每轮重读，看到 1", ha="center", fontsize=8.3, color=ACCENT)
        ax.text(5.0, 0.55, result, ha="center", va="center", fontsize=9, color=color)

    panel(ax1, "-O2 且无 volatile：寄存器只读一次", [
        "loop:",
        "  TST  r0, #READY   ; LDR 被移到循环外",
        "  BEQ  loop         ; 永远等缓存值",
    ], "结果：外设把 READY 置 1，程序仍卡死", SECONDARY, cached=True)
    panel(ax2, "-O2 且加 volatile：每轮都真的去读", [
        "loop:",
        "  LDR  r0, [REG]    ; volatile：每轮重读",
        "  TST  r0, #READY",
        "  BEQ  loop",
    ], "结果：看到 READY = 1，循环正常退出", ACCENT, cached=False)
    fig.tight_layout()
    return save(fig, "6.6", "6-6-volatile-opt", output_dir)


def _boot_walk(output_dir: Path | None) -> Path:
    """走一遍：上电到 main 的地址与数据动作。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.4, 5.2))
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    ax.set_title("走一遍：上电到 main 的五个动作（Cortex-M4 示意）", fontsize=11)

    def seg(x, y, w, h, text, color, fs=8.2):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, alpha=0.18, edgecolor=color, lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    ax.text(1.7, 7.25, "FLASH  0x08000000", ha="center", fontsize=9, color=PRIMARY)
    seg(0.2, 1.0, 3.0, 1.2, "向量表\nMSP / Reset", SKY)
    seg(0.2, 2.2, 3.0, 2.4, ".text / .rodata", PRIMARY)
    seg(0.2, 4.6, 3.0, 1.2, ".data 初值\n0x100 B（示意）", SECONDARY)
    ax.text(11.0, 7.25, "RAM  0x20000000", ha="center", fontsize=9, color=PRIMARY)
    seg(9.5, 1.0, 3.0, 1.2, ".data\n0x20000000", SECONDARY)
    seg(9.5, 2.2, 3.0, 1.0, ".bss\n0x20000100", ACCENT)
    seg(9.5, 3.2, 3.0, 1.3, "heap", ORANGE)
    seg(9.5, 4.5, 3.0, 2.2, "stack\nMSP = 0x20020000", PURPLE)

    steps = [
        ("1", "取向量", "MSP = *(0x08000000)\nPC = *(0x08000004)", PRIMARY),
        ("2", "SystemInit", "设时钟、VTOR = 0x08000000", SKY),
        ("3", "拷贝 .data", "Flash 0x0800xxxx $\\to$ RAM 0x20000000\n共 0x100 B（示意）", SECONDARY),
        ("4", ".bss 清零", "RAM 0x20000100..0x20000180 写 0", ACCENT),
        ("5", "调用 main()", "全局变量就绪，未初始化变量为 0", ORANGE),
    ]
    for i, (num, name, detail, c) in enumerate(steps):
        y = 6.0 - i * 1.05
        ax.add_patch(plt.Circle((3.95, y), 0.24, facecolor=c, edgecolor=c))
        ax.text(3.95, y, num, ha="center", va="center", fontsize=8.5, color="white")
        _box(ax, 5.6, y, 3.0, 0.86, name + "\n" + detail, c, fs=7.8)
    ax.plot([3.2, 3.2, 9.5], [5.2, 0.85, 0.85], color=SECONDARY, lw=1.4)
    _arrow(ax, (9.4, 0.85), (9.5, 1.0), color=SECONDARY, lw=1.4, ms=9)
    ax.text(6.3, 0.62, ".data 拷贝到 RAM", ha="center", fontsize=8.2, color=SECONDARY)
    _arrow(ax, (7.1, 2.85), (9.5, 2.7), color=ACCENT, lw=1.4)
    ax.text(6.2, 0.2, "检查点：.data 拷贝错、VTOR 没设好，都会在进 main 之前异常",
            ha="center", fontsize=8.8, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-boot-walk", output_dir)


def _irq_timing(output_dir: Path | None) -> Path:
    """4.1 Cortex-M 中断时序与硬件压栈。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3),
                                   gridspec_kw={"width_ratios": [1.35, 1.0]})
    ax1.set_xlim(0, 9.8)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.set_title("Cortex-M 中断时序：从 IRQ 置位到异常返回", fontsize=10.3)
    blocks = [
        (0.0, 1.2, "外设\nIRQ 置位", SECONDARY),
        (1.2, 2.0, "NVIC\n判优先级", PRIMARY),
        (2.0, 3.6, "硬件压栈\n8 个寄存器", ACCENT),
        (3.6, 4.4, "取向量", SKY),
        (4.4, 7.6, "ISR 执行\n清标志、处理数据", ORANGE),
        (7.6, 9.4, "异常返回\n自动出栈", ACCENT),
    ]
    for x0, x1, label, c in blocks:
        ax1.add_patch(plt.Rectangle((x0, 2.4), x1 - x0, 1.4, facecolor=c, alpha=0.2,
                                    edgecolor=c, lw=1.3))
        ax1.text((x0 + x1) / 2, 3.1, label, ha="center", va="center", fontsize=7.8)
    for (_, x1, _, _), (nx0, _, _, _) in zip(blocks[:-1], blocks[1:]):
        _arrow(ax1, (x1, 3.1), (nx0, 3.1), color=GREY, lw=1.0, ms=9)
    ax1.annotate("", xy=(0.0, 1.85), xytext=(4.4, 1.85),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(2.2, 1.45, "中断延迟 = 硬件响应 + 保存现场 + 跳转", ha="center",
             fontsize=8.8, color=SECONDARY)
    ax1.text(0.0, 0.7, "保存现场由硬件自动完成，ISR 里只管清标志和处理数据", fontsize=8.5, color="#555555")
    ax1.text(4.9, 0.15, "时间（示意）", ha="center", fontsize=8.5, color="#555555")

    ax2.set_xlim(0, 6)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.set_title("硬件自动压栈的 8 个寄存器", fontsize=10.3)
    regs = ["xPSR", "PC（返回地址）", "LR", "R12", "R3", "R2", "R1", "R0"]
    for i, r in enumerate(regs):
        y = 5.7 - i * 0.62
        ax2.add_patch(plt.Rectangle((0.7, y - 0.27), 4.6, 0.54, facecolor=PRIMARY, alpha=0.12,
                                    edgecolor=PRIMARY, lw=1.1))
        ax2.text(3.0, y, r, ha="center", va="center", fontsize=8.8)
    ax2.annotate("", xy=(0.45, 1.3), xytext=(0.45, 5.8),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax2.text(0.28, 3.5, "栈向下长", rotation=90, ha="center", va="center", fontsize=8, color="#555555")
    ax2.text(3.0, 0.35, "栈帧布局（高地址在上），返回时自动出栈", ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-irq-timing", output_dir)


def _irq_latency(output_dir: Path | None) -> Path:
    """4.2 中断延迟组成与嵌套抢占最坏延迟。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.2),
                                   gridspec_kw={"width_ratios": [1.0, 1.25]})
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.0)
    ax1.axis("off")
    ax1.set_title("延迟组成（示例：84 MHz 下 24 周期 $\\approx$ 0.29 us）", fontsize=10.0)
    parts = [(0.0, 4.5, "硬件响应\n12 周期", SECONDARY),
             (4.5, 7.5, "保存现场\n8 周期", ACCENT),
             (7.5, 9.0, "跳转\n4 周期", PRIMARY)]
    for x0, x1, label, c in parts:
        ax1.add_patch(plt.Rectangle((0.5 + x0, 3.0), x1 - x0, 1.3, facecolor=c, alpha=0.2,
                                    edgecolor=c, lw=1.3))
        ax1.text(0.5 + (x0 + x1) / 2, 3.65, label, ha="center", va="center", fontsize=8.2)
    ax1.text(5.0, 2.2, "总延迟 = 12 + 8 + 4 = 24 周期", ha="center", fontsize=9)
    ax1.text(5.0, 1.3, "24 / 84 MHz $\\approx$ 0.29 us", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(5.0, 0.4, "优先级抢占与关中断会把等待时间再拉长", ha="center", fontsize=8.3, color="#555555")

    ax2.set_xlim(0, 10.5)
    ax2.set_ylim(0.3, 4.4)
    ax2.set_title("嵌套抢占：长 ISR 阻塞高优先级", fontsize=10.2)
    rows = {"主程序": 1.0, "ISR_A 低优先级": 2.2, "ISR_B 高优先级": 3.4}
    for name, y in rows.items():
        ax2.axhline(y, color="#EEEEEE", lw=8, zorder=0)
        ax2.text(-0.1, y, name, ha="right", va="center", fontsize=8.2)

    def seg(x0, x1, y, color, label="", alpha=0.35, hatch=None):
        ax2.barh(y, x1 - x0, left=x0, height=0.46, color=color, alpha=alpha, edgecolor=color, hatch=hatch)
        if label:
            ax2.text((x0 + x1) / 2, y, label, ha="center", va="center", fontsize=7.8)

    seg(0, 1.0, rows["主程序"], PRIMARY, "main")
    seg(1.0, 7.4, rows["主程序"], GREY, "被抢占", alpha=0.12, hatch="//")
    seg(7.4, 10.0, rows["主程序"], PRIMARY, "main")
    seg(1.0, 7.4, rows["ISR_A 低优先级"], SECONDARY, "长 ISR")
    ax2.add_patch(plt.Rectangle((1.4, 1.85), 1.8, 0.7, facecolor=ORANGE, alpha=0.28,
                                edgecolor=ORANGE, lw=1.1))
    ax2.text(2.3, 2.2, "临界区\n关中断", ha="center", va="center", fontsize=7.5, color=ORANGE)
    seg(3.2, 4.7, rows["ISR_B 高优先级"], ACCENT, "ISR_B")
    ax2.annotate("B 到达", xy=(1.8, 3.4), xytext=(1.2, 4.0), fontsize=8, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.annotate("", xy=(3.2, 3.85), xytext=(1.8, 3.85),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.0))
    ax2.text(2.5, 3.98, "等待被拉长", ha="center", fontsize=7.8, color=ACCENT)
    ax2.set_xticks(range(0, 11, 2))
    ax2.set_xlabel("时间（示意）", fontsize=8.5)
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-irq-latency", output_dir)


def _clock_tree(output_dir: Path | None) -> Path:
    """4.3 STM32 时钟树：HSE 到 PLL、总线分频与看门狗时钟。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.6, 4.8))
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("STM32 时钟树（示例）：8 MHz 晶振倍频到 168 MHz，再分频给总线", fontsize=10.6)
    _box(ax, 1.1, 4.7, 1.9, 0.9, "HSE 晶振\n8 MHz", SECONDARY, fs=8.5)
    _box(ax, 4.3, 4.7, 3.6, 1.1, "PLL: M=8, N=336, P=2\n1 MHz x 336 / 2 = 168 MHz", PRIMARY, fs=7.9)
    _box(ax, 7.55, 4.7, 2.1, 0.9, "SYSCLK\n168 MHz", PRIMARY, fs=8.5)
    _box(ax, 9.9, 4.7, 1.8, 0.9, "AHB /1", SKY, fs=8.5)
    _box(ax, 12.3, 4.7, 2.1, 0.9, "HCLK\n168 MHz", ACCENT, fs=8.5)
    _box(ax, 12.3, 2.5, 2.1, 0.95, "APB2 /2\n84 MHz", ORANGE, fs=8.5)
    _box(ax, 9.9, 2.5, 2.1, 0.95, "APB1 /4\n42 MHz", ORANGE, fs=8.5)
    _box(ax, 1.1, 1.3, 1.9, 0.9, "LSI 32 kHz\n内部低速", GREY, fs=8.5)
    _box(ax, 4.3, 1.3, 3.6, 0.9, "IWDG 看门狗\n主时钟挂了也能复位", GREY, fs=8.2)
    for x0, x1 in ((2.05, 2.5), (6.1, 6.5), (8.6, 9.0), (10.8, 11.25)):
        _arrow(ax, (x0, 4.7), (x1, 4.7), color=PRIMARY)
    _arrow(ax, (12.3, 4.25), (12.3, 2.98), color=PRIMARY)
    _arrow(ax, (11.8, 4.25), (10.9, 2.98), color=PRIMARY)
    _arrow(ax, (2.05, 1.3), (2.5, 1.3), color=GREY)
    ax.text(6.0, 3.55, "定时器 / PWM / 串口 / ADC 的时钟由 APB 分频得到",
            ha="center", fontsize=8.5, color="#555555")
    ax.text(6.0, 0.55, "先倍频到系统时钟，再按总线分频；看门狗用独立低速时钟",
            ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-clock-tree", output_dir)


def _task_states(output_dir: Path | None) -> Path:
    """5.1 任务状态机与抢占式优先级调度。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4),
                                   gridspec_kw={"width_ratios": [0.95, 1.25]})
    ax1.set_xlim(0, 9)
    ax1.set_ylim(0, 5.8)
    ax1.axis("off")
    ax1.set_title("任务三状态：就绪 / 运行 / 阻塞", fontsize=10.5)
    _box(ax1, 2.1, 4.5, 2.3, 0.85, "就绪 Ready", PRIMARY, fs=9)
    _box(ax1, 6.8, 4.5, 2.3, 0.85, "运行 Running", ACCENT, fs=9)
    _box(ax1, 4.5, 1.5, 2.3, 0.85, "阻塞 Blocked", SECONDARY, fs=9)
    _arrow(ax1, (3.3, 4.5), (5.6, 4.5), color=PRIMARY, lw=1.5)
    ax1.text(4.45, 4.8, "调度器选中", ha="center", fontsize=8.2)
    _arrow(ax1, (5.6, 4.2), (3.3, 4.2), color=PRIMARY, lw=1.5)
    ax1.text(4.45, 3.78, "被抢占 / 时间片到", ha="center", fontsize=8.2)
    _arrow(ax1, (6.2, 4.05), (5.1, 1.95), color=SECONDARY, lw=1.5)
    ax1.text(6.55, 2.85, "等信号量\n或延时", ha="left", fontsize=8.2, color=SECONDARY)
    _arrow(ax1, (3.9, 1.95), (2.7, 4.05), color=SECONDARY, lw=1.5)
    ax1.text(1.55, 2.85, "事件到达\n或超时", ha="right", fontsize=8.2, color=SECONDARY)

    ax2.set_xlim(0, 10.5)
    ax2.set_ylim(0.3, 4.2)
    ax2.set_title("抢占式优先级调度：高优先级就绪立即抢占", fontsize=10.2)
    rows = {"高优先级 H": 3.2, "中优先级 M": 2.2, "低优先级 L": 1.2}
    for name, y in rows.items():
        ax2.axhline(y, color="#EEEEEE", lw=8, zorder=0)
        ax2.text(-0.1, y, name, ha="right", va="center", fontsize=8.5)

    def seg(x0, x1, y, color, label="", alpha=0.35, hatch=None):
        ax2.barh(y, x1 - x0, left=x0, height=0.46, color=color, alpha=alpha, edgecolor=color, hatch=hatch)
        if label:
            ax2.text((x0 + x1) / 2, y, label, ha="center", va="center", fontsize=8)

    seg(0, 2.0, rows["低优先级 L"], PRIMARY, "L")
    seg(2.0, 4.0, rows["低优先级 L"], GREY, "就绪", alpha=0.12, hatch="//")
    seg(4.0, 6.0, rows["低优先级 L"], PRIMARY, "L")
    seg(6.0, 8.0, rows["低优先级 L"], GREY, "就绪", alpha=0.12, hatch="//")
    seg(8.0, 10.0, rows["低优先级 L"], PRIMARY, "L")
    seg(2.0, 4.0, rows["高优先级 H"], ACCENT, "H 运行")
    seg(6.0, 8.0, rows["中优先级 M"], SECONDARY, "M 运行")
    ax2.annotate("H 就绪", xy=(2.0, 3.2), xytext=(1.6, 3.85), fontsize=8, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
    ax2.annotate("M 就绪", xy=(6.0, 2.2), xytext=(5.6, 2.85), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax2.set_xticks(range(0, 11, 2))
    ax2.set_xlabel("时间（示意）", fontsize=8.5)
    ax2.set_yticks([])
    ax2.grid(True, axis="x", ls="--")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-task-states", output_dir)


def _sync_primitives(output_dir: Path | None) -> Path:
    """5.2 信号量、互斥量、消息队列、事件标志对比。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(4, ncols=2, width=4.9, height=2.9)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("(a) 信号量：资源计数", fontsize=9.8)
    _box(ax, 2.0, 3.2, 2.4, 0.9, "计数 = 2", PRIMARY, fs=8.8)
    for i, filled in enumerate((True, True, False)):
        cx = 1.3 + i * 0.7
        ax.add_patch(plt.Circle((cx, 1.9), 0.22, facecolor=PRIMARY if filled else "white",
                                edgecolor=PRIMARY, alpha=0.6 if filled else 1.0))
    ax.text(3.9, 1.9, "take 减 1，give 加 1\n计数为 0 时 take 阻塞", ha="left", va="center", fontsize=7.8)
    ax.text(0.2, 0.5, "用途：资源池计数 / 任务同步", fontsize=7.8, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("(b) 互斥量：锁与优先级继承", fontsize=9.8)
    _box(ax, 1.8, 3.3, 2.2, 0.85, "任务 A 持锁", SECONDARY, fs=8.5)
    _box(ax, 6.0, 3.3, 2.6, 0.85, "任务 B 等锁", ACCENT, fs=8.5)
    _arrow(ax, (5.0, 3.3), (3.0, 3.3), color=ORANGE, lw=1.4)
    ax.text(4.0, 3.75, "优先级继承", ha="center", fontsize=8, color=ORANGE)
    ax.text(0.2, 1.7, "A 临时升到 B 的优先级，防止被中优先级抢占\n只缩短阻塞时间，临界区仍要短",
            fontsize=7.6, color="#333333")
    ax.text(0.2, 0.5, "保护共享资源", fontsize=7.8, color="#555555")

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("(c) 消息队列：任务间传数据", fontsize=9.8)
    _box(ax, 1.2, 3.2, 1.8, 0.85, "生产者", PRIMARY, fs=8.5)
    for i in range(3):
        ax.add_patch(plt.Rectangle((3.0 + i * 1.25, 2.75), 1.15, 0.9, facecolor=ORANGE,
                                   alpha=0.18, edgecolor=ORANGE, lw=1.2))
        ax.text(3.575 + i * 1.25, 3.2, "msg%d" % (i + 1), ha="center", va="center", fontsize=7.5)
    _box(ax, 8.6, 3.2, 1.8, 0.85, "消费者", ACCENT, fs=8.5)
    _arrow(ax, (2.1, 3.2), (3.0, 3.2), color=PRIMARY)
    _arrow(ax, (6.75, 3.2), (7.7, 3.2), color=ACCENT)
    ax.text(4.9, 1.9, "FIFO：满时生产者等，空时消费者等", ha="center", fontsize=7.8)
    ax.text(0.2, 0.5, "用途：传数据块 / 命令", fontsize=7.8, color="#555555")

    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("(d) 事件标志：多事件等待", fontsize=9.8)
    for i, v in enumerate(("1", "0", "1", "0")):
        ax.add_patch(plt.Rectangle((1.0 + i * 1.25, 2.8), 1.1, 0.8,
                                   facecolor=PRIMARY if v == "1" else "white",
                                   alpha=0.25 if v == "1" else 1.0, edgecolor=PRIMARY, lw=1.2))
        ax.text(1.55 + i * 1.25, 3.2, "bit%d=%s" % (i, v), ha="center", va="center", fontsize=7.2)
    ax.text(5.0, 1.9, "等 bit0 与 bit2 同时为 1（all）\n或任一位为 1（any）", ha="center", fontsize=7.8)
    ax.text(0.2, 0.5, "用途：多条件汇合 / 状态广播", fontsize=7.8, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-sync-primitives", output_dir)


def _memory_layout(output_dir: Path | None) -> Path:
    """6.1 裸机内存：堆栈相向增长与栈溢出。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.6),
                                   gridspec_kw={"width_ratios": [1.0, 1.15]})
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.set_title("RAM 布局：堆向上、栈向下", fontsize=10.5)

    def seg(y0, y1, text, color, fs=8.5):
        ax1.add_patch(plt.Rectangle((1.2, y0), 3.2, y1 - y0, facecolor=color, alpha=0.16,
                                    edgecolor=color, lw=1.2))
        ax1.text(2.8, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs)

    seg(0.5, 1.2, ".data", SECONDARY)
    seg(1.2, 1.9, ".bss", ACCENT)
    seg(1.9, 3.0, "heap", ORANGE)
    seg(3.0, 4.1, "空闲余量", GREY, fs=8.2)
    seg(4.1, 5.9, "stack", PURPLE)
    ax1.text(4.55, 5.9, "高端 0x20020000", ha="left", va="top", fontsize=8, color="#555555")
    ax1.text(4.55, 0.5, "低端 0x20000000", ha="left", va="bottom", fontsize=8, color="#555555")
    ax1.annotate("", xy=(3.95, 2.85), xytext=(3.95, 2.0),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.5))
    ax1.annotate("", xy=(3.95, 4.25), xytext=(3.95, 5.8),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.5))
    ax1.text(2.8, 3.55, "相向增长", ha="center", fontsize=8, color="#555555")
    ax1.text(2.8, 0.15, "栈向下 / 向上由架构决定；余量不足即栈溢出", ha="center",
             fontsize=7.8, color="#555555")

    ax2.set_xlim(0, 8)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.set_title("栈帧与溢出：返回地址和局部变量被踩", fontsize=10.5)
    for name, y in (("main 栈帧", 4.7), ("foo 栈帧", 3.4), ("bar 栈帧", 2.1)):
        ax2.add_patch(plt.Rectangle((1.0, y), 3.2, 1.05, facecolor=PRIMARY, alpha=0.14,
                                    edgecolor=PRIMARY, lw=1.2))
        ax2.text(2.6, y + 0.52, name + "\n返回地址 / 局部变量", ha="center", va="center", fontsize=8)
    ax2.add_patch(plt.Rectangle((1.0, 0.7), 3.2, 1.05, facecolor=SECONDARY, alpha=0.16,
                                edgecolor=SECONDARY, lw=1.4, ls="--"))
    ax2.text(2.6, 1.22, ".bss / 相邻变量", ha="center", va="center", fontsize=8.2, color=SECONDARY)
    ax2.annotate("", xy=(4.6, 1.2), xytext=(4.6, 3.2),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax2.text(4.85, 2.2, "栈向下长过头\n覆盖别的数据", ha="left", va="center", fontsize=8, color=SECONDARY)
    ax2.text(4.0, 0.15, "现象：变量莫名改变、HardFault；检查栈大小与最坏调用深度",
             ha="center", fontsize=7.6, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-memory-layout", output_dir)


def _mmu_mpu(output_dir: Path | None) -> Path:
    """6.2 MMU 页表翻译与 MPU 区域属性对比。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5))
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.set_title("MMU：虚拟地址经页表翻译成物理地址", fontsize=10.3)
    _box(ax1, 1.8, 4.7, 2.8, 1.1, "进程 A\nVA 0x00001000", PRIMARY, fs=8.5)
    _box(ax1, 1.8, 2.3, 2.8, 1.1, "进程 B\nVA 0x00001000", PRIMARY, fs=8.5)
    _box(ax1, 5.0, 3.5, 2.6, 1.5, "页表\nVA $\\to$ PA\n+ 权限 R/W/X", ACCENT, fs=8.5)
    _box(ax1, 8.3, 4.7, 2.8, 1.1, "物理页\nPA 0x20001000", SECONDARY, fs=8.5)
    _box(ax1, 8.3, 2.3, 2.8, 1.1, "物理页\nPA 0x20005000", SECONDARY, fs=8.5)
    _arrow(ax1, (3.2, 4.7), (3.7, 4.0), color=PRIMARY)
    _arrow(ax1, (3.2, 2.3), (3.7, 3.0), color=PRIMARY)
    _arrow(ax1, (6.3, 4.0), (6.9, 4.7), color=ACCENT)
    _arrow(ax1, (6.3, 3.0), (6.9, 2.3), color=ACCENT)
    ax1.text(5.0, 0.9, "同一个虚拟地址在不同进程映射到不同物理页\n进程之间互相看不到对方的内存",
             ha="center", fontsize=8.3, color="#555555")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.set_title("MPU：不翻译地址，只给区域贴属性", fontsize=10.3)
    regions = [
        (5.2, 0.95, "Flash：只读、可执行（RO / X）", PRIMARY),
        (4.0, 0.95, "SRAM：可读写（RW）", ACCENT),
        (2.8, 0.95, "外设寄存器：可读写、禁止执行（RW / XN）", ORANGE),
        (1.6, 0.95, "栈保护区：禁止访问（No access）", SECONDARY),
    ]
    for y, h, text, c in regions:
        ax2.add_patch(plt.Rectangle((0.7, y - h / 2), 8.6, h, facecolor=c, alpha=0.16,
                                    edgecolor=c, lw=1.3))
        ax2.text(5.0, y, text, ha="center", va="center", fontsize=8.4)
    ax2.annotate("", xy=(0.45, 1.0), xytext=(0.45, 5.8),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax2.text(0.25, 3.4, "物理地址空间", rotation=90, ha="center", va="center", fontsize=8, color="#555555")
    ax2.text(5.0, 0.55, "地址不翻译，越权访问触发 MemManage / HardFault\n适合没有 MMU 的 MCU",
             ha="center", fontsize=8.3, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-mmu-mpu", output_dir)


def _driver_layers(output_dir: Path | None) -> Path:
    """6.3 驱动三层框图与 Linux/RTOS 对应。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(11.0, 4.6))
    ax.set_xlim(0, 13.4)
    ax.set_ylim(-0.7, 6.4)
    ax.axis("off")
    ax.set_title("驱动三层：应用只认接口，底层只碰寄存器", fontsize=11)
    layers = [
        ("应用层", "控制算法 / 通信协议 / UI", ORANGE, "调用 read / write", 5.4),
        ("设备抽象层", "open / read / write / ioctl", PRIMARY, "Linux: file_operations\nprobe/remove + 设备树", 3.9),
        ("寄存器操作层", "按偏移读写寄存器、拼位域", ACCENT, "readl / writel\n寄存器偏移 + 掩码", 2.4),
        ("硬件外设", "UART、SPI、I2C、GPIO、ADC、DMA", GREY, "总线 / 引脚 / 中断", 0.9),
    ]
    for name, desc, c, note, y in layers:
        ax.add_patch(plt.Rectangle((0.5, y - 0.55), 7.4, 1.1, facecolor=c, alpha=0.14,
                                   edgecolor=c, lw=1.4))
        ax.text(1.0, y + 0.18, name, ha="left", va="center", fontsize=9.5, color=c)
        ax.text(1.0, y - 0.24, desc, ha="left", va="center", fontsize=8.3, color="#333333")
        ax.add_patch(plt.Rectangle((8.6, y - 0.55), 4.2, 1.1, facecolor="none", edgecolor=c,
                                   lw=1.0, ls="--"))
        ax.text(10.7, y, note, ha="center", va="center", fontsize=8.2, color=c)
    for y0, y1 in ((4.85, 4.45), (3.35, 2.95), (1.85, 1.45)):
        _arrow(ax, (4.2, y0), (4.2, y1), color=PRIMARY, lw=1.4)
    ax.text(4.35, 4.65, "接口调用向下", ha="left", fontsize=8, color=PRIMARY)
    ax.text(6.6, -0.35, "好处：换硬件只改寄存器层，换系统只改抽象层；应用代码不动",
            ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout()
    return save(fig, "6.6", "6-6-driver-layers", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _boot_and_build(output_dir),
        _scheduling(output_dir),
        _system_layers(output_dir),
        _address_space(output_dir),
        _vector_table(output_dir),
        _toolchain(output_dir),
        _volatile_opt(output_dir),
        _boot_walk(output_dir),
        _irq_timing(output_dir),
        _irq_latency(output_dir),
        _clock_tree(output_dir),
        _task_states(output_dir),
        _sync_primitives(output_dir),
        _memory_layout(output_dir),
        _mmu_mpu(output_dir),
        _driver_layers(output_dir),
    ]
