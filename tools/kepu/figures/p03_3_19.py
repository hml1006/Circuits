"""3.19 复位、启动与安全启动：启动链、信任根与多核启动。"""

from pathlib import Path

from common import SECONDARY, save_dot

CHAPTERS = ["3.19"]

BOOT_CHAIN = r"""
digraph boot {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.2;
  ranksep=0.28;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.08,0.05", fontsize=9];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8];

  subgraph cluster_arm {
    label="ARMv8 + TF-A";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    a0 [label="复位\nRVBAR_EL3", fillcolor="#FFF4E0", color="#D55E00"];
    a1 [label="BootROM\n选启动介质"];
    a2 [label="BL1\n信任根扩展"];
    a3 [label="BL2\n加载并验签"];
    a4 [label="BL31\nEL3 运行时"];
    a5 [label="BL33\nU-Boot/UEFI"];
    a6 [label="OS", fillcolor="#E8F5EE", color="#009E73"];
    a0 -> a1 -> a2 -> a3 -> a4 -> a5 -> a6;
  }

  subgraph cluster_rv {
    label="RISC-V";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    r0 [label="复位\n实现定义地址", fillcolor="#FFF4E0", color="#D55E00"];
    r1 [label="Mask ROM"];
    r2 [label="FSBL / OpenSBI\nM-mode"];
    r3 [label="U-Boot\nS-mode"];
    r4 [label="Linux\nS-mode", fillcolor="#E8F5EE", color="#009E73"];
    r0 -> r1 -> r2 -> r3 -> r4;
  }

  subgraph cluster_x86 {
    label="x86 + UEFI";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x0 [label="复位\n0xFFFF_FFF0", fillcolor="#FFF4E0", color="#D55E00"];
    x1 [label="SEC / PEI\n早期初始化"];
    x2 [label="DXE\n驱动分发"];
    x3 [label="BDS\n选启动项"];
    x4 [label="OS", fillcolor="#E8F5EE", color="#009E73"];
    x0 -> x1 -> x2 -> x3 -> x4;
  }
}
"""

SECURE_BOOT = r"""
digraph secure {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  fuse [label="eFuse / OTP\n公钥哈希、防回滚计数、调试授权位", fillcolor="#F5E6F0", color="#CC79A7"];
  rom  [label="BootROM（不可修改）\n信任根：用 eFuse 哈希校验公钥", fillcolor="#FFF4E0", color="#D55E00"];
  bl1  [label="BL1\n验签通过才执行"];
  bl2  [label="BL2\n验签 + 防回滚"];
  bl33 [label="BL33 / OS\n逐级验签", fillcolor="#E8F5EE", color="#009E73"];
  bad  [label="验签失败\n停止启动 / 进入恢复模式", fillcolor="#F2F2F2", color="#777777"];
  dbg  [label="调试授权\n未授权则锁调试口", fillcolor="#FFF9E8", color="#B8860B"];

  fuse -> rom [label="上电读取"];
  rom -> bl1 [label="哈希 + 签名"];
  bl1 -> bl2 [label="哈希 + 签名"];
  bl2 -> bl33 [label="哈希 + 签名"];
  rom -> bad [label="失败", style=dashed, color="#D55E00"];
  bl1 -> bad [style=dashed, color="#D55E00"];
  dbg -> rom [style=dashed, label="决定是否开放调试"];
}
"""

MULTICORE = r"""
digraph multicore {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_boot {
    label="Boot core（主核）";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    b0 [label="复位\n最先执行", fillcolor="#FFF4E0", color="#D55E00"];
    b1 [label="初始化时钟 / 内存\n建立栈与页表"];
    b2 [label="写 secondary 入口\n发 SEV / IPI / PSCI CPU_ON"];
    b3 [label="继续启动 OS", fillcolor="#E8F5EE", color="#009E73"];
    b0 -> b1 -> b2 -> b3;
  }

  subgraph cluster_sec {
    label="Secondary core（从核）";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    s0 [label="上电 / 复位\n停在等待循环", fillcolor="#FFF4E0", color="#D55E00"];
    s1 [label="poll release 地址\n或等待 PSCI 命令"];
    s2 [label="读入口地址\n设自己的栈 / MMU"];
    s3 [label="跳 entry\n进入 OS", fillcolor="#E8F5EE", color="#009E73"];
    s0 -> s1 -> s2 -> s3;
  }

  b2 -> s1 [label="release / IPI", style=dashed, constraint=false];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.19）：复位源、复位域、启动阶梯、验签流程与多核释放
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PRIMARY,
    PURPLE,
    SKY,
    bitfield,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
    timing,
)


def _reset_sources(output_dir: Path | None) -> Path:
    """五种复位源对比：触发条件、留下的线索、固件动作（第 1.1 节配图）。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.2)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.9)
    ax.axis("off")

    cols = [
        (0.05, 1.75, "复位源"),
        (1.90, 2.35, "触发条件"),
        (4.30, 2.75, "留下的线索（案发现场）"),
        (7.10, 3.00, "固件动作"),
    ]
    ax.add_patch(Rectangle((0.05, 5.05), 10.05, 0.62, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    for x, w, name in cols:
        ax.text(x + w / 2, 5.36, name, ha="center", va="center", fontsize=9.4, color="#222222")

    rows = [
        ("POR\n上电复位", "电源刚稳定", "无故障标志，寄存器为默认值", "完整初始化，采样 strap 引脚\n选择启动介质"),
        ("BOR\n欠压复位", "电源跌落到阈值以下", "掉电 / 欠压标志位", "判断是否掉电，保护关键数据"),
        ("看门狗复位", "软件未按时喂狗", "看门狗超时标志", "读复位原因，记录故障并恢复"),
        ("软件复位", "写复位控制寄存器", "软件复位标志", "区分“有意重启”与“异常”"),
        ("调试复位", "调试器发起", "调试复位标志、调试上下文", "保留调试上下文，不破坏现场"),
    ]
    colors = [ORANGE, SECONDARY, ORANGE, PRIMARY, PURPLE]
    y0, rh = 4.35, 0.72
    for i, (src, trig, clue, act) in enumerate(rows):
        y = y0 - i * rh
        ax.add_patch(Rectangle((0.05, y), 1.75, 0.62, facecolor="#FFF4E0", edgecolor=colors[i], lw=1.0))
        ax.add_patch(Rectangle((1.90, y), 2.35, 0.62, facecolor="#FFFFFF", edgecolor="#CCCCCC", lw=0.8))
        ax.add_patch(Rectangle((4.30, y), 2.75, 0.62, facecolor="#FFFFFF", edgecolor="#CCCCCC", lw=0.8))
        ax.add_patch(Rectangle((7.10, y), 3.00, 0.62, facecolor="#E8F5EE", edgecolor="#CCCCCC", lw=0.8))
        ax.text(0.925, y + 0.31, src, ha="center", va="center", fontsize=8.4, color="#222222")
        ax.text(3.075, y + 0.31, trig, ha="center", va="center", fontsize=8.2, color="#222222")
        ax.text(5.675, y + 0.31, clue, ha="center", va="center", fontsize=8.2, color="#222222")
        ax.text(8.60, y + 0.31, act, ha="center", va="center", fontsize=8.2, color="#222222")
    ax.text(0.10, 0.30,
            "固件启动第一件事：读复位原因寄存器，再决定冷启动 / 热重启 / 故障恢复。\n"
            "不读就会把看门狗复位当成正常上电，把故障线索丢掉。",
            fontsize=8.6, color="#333333", va="center")
    ax.set_title("五种复位源：触发条件、留下的线索与固件动作对比", fontsize=10.5)
    return save(fig, "3.19", "reset-sources", output_dir)


def _reset_domain_order(output_dir: Path | None) -> Path:
    """复位释放顺序与各复位域释放时刻（第 1.2 节配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.6)

    rows_a = [
        {"name": "电源 VDD", "kind": "levels", "color": ORANGE,
         "levels": [(0, 2, 0), (2, 12, 1)]},
        {"name": "时钟 PLL 锁定", "kind": "levels", "color": SKY,
         "levels": [(0, 4, 0), (4, 12, 1)]},
        {"name": "复位（低=释放）", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 6, 1), (6, 12, 0)]},
        {"name": "总线可用", "kind": "levels", "color": GREEN,
         "levels": [(0, 8, 0), (8, 12, 1)]},
        {"name": "外设可用", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 10, 0), (10, 12, 1)]},
    ]
    timing(ax1, rows_a, t_max=12,
           marks=[(2, "1 电源"), (4, "2 时钟"), (6, "3 复位"), (8, "4 总线"), (10, "5 外设")])
    ax1.set_title("(a) 资源就绪顺序：电源 $\\to$ 时钟 $\\to$ 复位 $\\to$ 总线 $\\to$ 外设", fontsize=9.4, pad=16)
    ax1.set_xlabel("时间（示意，非比例）")

    rows_b = [
        {"name": "复位（低=释放）", "kind": "levels", "color": SECONDARY,
         "levels": [(0, 6, 1), (6, 12, 0)]},
        {"name": "always-on 域", "kind": "levels", "color": GREEN,
         "levels": [(0, 12, 1)]},
        {"name": "CPU 域", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 6, 0), (6, 12, 1)]},
        {"name": "外设域", "kind": "levels", "color": ORANGE,
         "levels": [(0, 10, 0), (10, 12, 1)]},
    ]
    timing(ax2, rows_b, t_max=12, marks=[(6, "CPU 域释放"), (10, "外设域释放")])
    ax2.set_title("(b) 复位域释放：always-on 域从 t=0 起运行", fontsize=9.4, pad=16)
    ax2.set_xlabel("时间（示意，非比例）")
    return save(fig, "3.19", "reset-domain-order", output_dir)


def _reset_cpu_state(output_dir: Path | None) -> Path:
    """复位后与正常运行时的 CPU 状态对比（第 1.3 节配图）。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.4)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 8.0)
    ax.axis("off")

    rows = [
        ("特权级", "最高实现的 EL（通常 EL3）", "按需在 EL0-EL2 之间切换"),
        ("MMU / 页表", "关闭，还没有页表", "打开，虚拟地址经页表翻译"),
        ("D-cache / I-cache", "关闭", "打开，取指与数据走缓存"),
        ("中断屏蔽 DAIF", "全部置位，中断被屏蔽", "按需开放"),
        ("PC / 取指入口", "RVBAR_EL3（固定入口）", "OS 内核入口"),
        ("时钟", "慢速振荡器，PLL 未锁定", "主频 PLL 已锁定"),
        ("栈与 BSS", "未建立，不能直接跑 C 代码", "已建立，可运行 C 与 OS"),
    ]
    ax.add_patch(Rectangle((0.05, 7.15), 1.85, 0.55, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax.add_patch(Rectangle((1.95, 7.15), 3.95, 0.55, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax.add_patch(Rectangle((5.95, 7.15), 4.20, 0.55, facecolor="#E8F5EE", edgecolor=GREEN, lw=1.0))
    ax.text(0.975, 7.42, "状态项", ha="center", va="center", fontsize=9.0)
    ax.text(3.925, 7.42, "复位刚释放：裸机中的裸机", ha="center", va="center", fontsize=9.0)
    ax.text(8.05, 7.42, "正常运行（OS 已启动）", ha="center", va="center", fontsize=9.0)

    y0, rh = 6.45, 0.82
    for i, (item, rst, run) in enumerate(rows):
        y = y0 - i * rh
        ax.add_patch(Rectangle((0.05, y), 1.85, 0.70, facecolor="#F4F4F4", edgecolor="#CCCCCC", lw=0.8))
        ax.add_patch(Rectangle((1.95, y), 3.95, 0.70, facecolor="#FFF9EE", edgecolor="#E6D5B8", lw=0.8))
        ax.add_patch(Rectangle((5.95, y), 4.20, 0.70, facecolor="#F1FAF4", edgecolor="#BFE0CC", lw=0.8))
        ax.text(0.975, y + 0.35, item, ha="center", va="center", fontsize=8.6, color="#222222")
        ax.text(3.925, y + 0.35, rst, ha="center", va="center", fontsize=8.5, color=SECONDARY)
        ax.text(8.05, y + 0.35, run, ha="center", va="center", fontsize=8.5, color=GREEN)
    ax.text(0.10, 0.28,
            "x86 复位从 0xFFFF_FFF0 取指并处于实模式；RISC-V 复位向量由实现定义，通常在 Mask ROM。\n"
            "复位只保证 CPU 回到已知入口；缓存、页表、时钟、栈都要由固件或 OS 逐步打开。",
            fontsize=8.5, color="#333333", va="center")
    ax.set_title("复位后的 CPU 状态：没有页表、没有缓存、没有中断", fontsize=10.5)
    return save(fig, "3.19", "reset-cpu-state", output_dir)


def _boot_stage_ladder(output_dir: Path | None) -> Path:
    """TF-A 各阶段的存储位置与运行级别双轴阶梯（第 2.1 节配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.3, height=4.0)
    stages = ["BootROM", "BL1", "BL2", "BL31", "BL32", "BL33", "OS"]
    x = np.arange(len(stages))

    storage = [0, 1, 1, 2, 2, 2, 2]
    store_colors = [ORANGE, PRIMARY, PRIMARY, GREEN, GREEN, GREEN, GREEN]
    ax1.axhspan(-0.5, 0.5, color="#FFF4E0", alpha=0.55, lw=0)
    ax1.axhspan(0.5, 1.5, color="#EAF2F8", alpha=0.75, lw=0)
    ax1.axhspan(1.5, 2.5, color="#E8F5EE", alpha=0.75, lw=0)
    ax1.step(x, storage, where="mid", color="#555555", lw=1.3)
    for xi, yi, c in zip(x, storage, store_colors):
        ax1.plot([xi], [yi], "o", color=c, ms=8)
    ax1.set_yticks([0, 1, 2], ["Mask ROM\n（片内掩模）", "SRAM\n（片上小内存）", "DRAM\n（需先初始化）"])
    ax1.set_xticks(x, stages)
    ax1.set_xlim(-0.5, len(stages) - 0.5)
    ax1.set_ylim(-0.55, 3.35)
    ax1.set_ylabel("存储位置")
    ax1.set_xlabel("启动阶段（时间从左到右）")
    ax1.grid(True, axis="x", ls="--")
    ax1.set_title("(a) 存储位置：Mask ROM $\\to$ SRAM $\\to$ DRAM", fontsize=9.8)
    ax1.text(-0.4, 3.12, "Mask ROM 流片固化、不可改；SRAM 上电即用；DRAM 必须先由 BL2 初始化",
             fontsize=7.6, color="#333333", va="center")
    ax1.annotate("SRAM 或 DRAM", xy=(2, 1), xytext=(1.55, 1.62), fontsize=7.4, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))

    priv = [2, 2, 2, 2, 1, 0, 0]
    priv_colors = [PURPLE, PURPLE, PURPLE, PURPLE, GREEN, PRIMARY, PRIMARY]
    ax2.axhspan(1.5, 2.5, color="#F5E6F0", alpha=0.75, lw=0)
    ax2.axhspan(0.5, 1.5, color="#E8F5EE", alpha=0.75, lw=0)
    ax2.axhspan(-0.5, 0.5, color="#EAF2F8", alpha=0.75, lw=0)
    ax2.step(x, priv, where="mid", color="#555555", lw=1.3)
    for xi, yi, c in zip(x, priv, priv_colors):
        ax2.plot([xi], [yi], "o", color=c, ms=8)
    ax2.set_yticks([0, 1, 2], ["EL2 / EL1\n（普通世界）", "S-EL1\n（安全世界）", "EL3\n（最高特权）"])
    ax2.set_xticks(x, stages)
    ax2.set_xlim(-0.5, len(stages) - 0.5)
    ax2.set_ylim(-0.55, 3.35)
    ax2.set_ylabel("运行级别")
    ax2.set_xlabel("启动阶段（时间从左到右）")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("(b) 运行级别：EL3 $\\to$ S-EL1 $\\to$ EL2/EL1", fontsize=9.8)
    ax2.text(-0.4, 3.12, "BL31 常驻 EL3；BL32 可选（如 OP-TEE）；BL33 在 EL2/EL1 启动 OS",
             fontsize=7.4, color="#333333", va="center")
    return save(fig, "3.19", "boot-stage-ladder", output_dir)


def _multicore_release_timing(output_dir: Path | None) -> Path:
    """spin-table 与 PSCI CPU_ON 的释放时序对比（第 3.1 节配图）。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.7)

    rows_a = [
        {"name": "主核：写 release 地址", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 2.0, 0), (2.0, 3.4, 1), (3.4, 8.0, 0)]},
        {"name": "从核：轮询 release", "kind": "levels", "color": ORANGE,
         "levels": [(0, 3.8, 1), (3.8, 8.0, 0)]},
        {"name": "从核：进入入口", "kind": "levels", "color": GREEN,
         "levels": [(0, 3.8, 0), (3.8, 8.0, 1)]},
    ]
    timing(ax1, rows_a, t_max=8.0,
           marks=[(2.0, "写地址"), (3.4, "SEV")],
           phases=[(0, 2.0, "主核初始化"), (2.0, 3.8, "写地址 + SEV"), (3.8, 8.0, "从核启动")])
    ax1.set_title("(a) spin-table：从核自己轮询，主核写地址并 SEV", fontsize=9.4, pad=16)
    ax1.set_xlabel("时间（示意）：从核在 release 地址自旋，读到入口地址才跳出")

    rows_b = [
        {"name": "主核：SMC / HVC 调用", "kind": "levels", "color": PRIMARY,
         "levels": [(0, 1.6, 0), (1.6, 2.6, 1), (2.6, 8.0, 0)]},
        {"name": "EL3 固件：受理与上电", "kind": "levels", "color": PURPLE,
         "levels": [(0, 2.6, 0), (2.6, 4.0, 1), (4.0, 8.0, 0)]},
        {"name": "从核：从复位到入口", "kind": "levels", "color": GREEN,
         "levels": [(0, 4.0, 0), (4.0, 8.0, 1)]},
    ]
    timing(ax2, rows_b, t_max=8.0,
           marks=[(1.6, "CPU_ON"), (4.0, "从核取指")],
           phases=[(0, 1.6, "主核准备"), (1.6, 2.6, "陷入\nEL3"), (2.6, 4.0, "固件上电"), (4.0, 8.0, "从核启动")])
    ax2.set_title("(b) PSCI CPU_ON：主核陷入固件，由 EL3 给从核上电", fontsize=9.4, pad=16)
    ax2.set_xlabel("时间（示意）：入口地址与上下文由主核通过寄存器传入")
    return save(fig, "3.19", "multicore-release-timing", output_dir)


def _efuse_bitfield(output_dir: Path | None) -> Path:
    """eFuse / OTP 位域：公钥哈希、防回滚计数、生命周期与调试授权（第 4.1 节配图）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.8)
    bitfield(ax, [{"name": "公钥哈希摘要（SHA-256 的一个 32 位字，共 8 个字）", "hi": 31, "lo": 0, "color": PRIMARY}],
             width=32, y=2.55, h=0.75, row_label="字 0", bit_ticks=False)
    bitfield(ax, [{"name": "防回滚计数", "hi": 31, "lo": 16, "color": ORANGE},
                  {"name": "生命周期", "hi": 15, "lo": 12, "color": GREEN},
                  {"name": "调试授权", "hi": 11, "lo": 8, "color": PURPLE},
                  {"name": "保留", "hi": 7, "lo": 0, "color": GREY}],
             width=32, y=0.85, h=0.75, row_label="字 1", bit_ticks=False)
    ax.set_xlim(-3.8, 33.0)
    ax.set_ylim(-2.25, 4.05)
    ax.axis("off")
    ax.text(16, 3.55, "BootROM 读 eFuse 校验下一级公钥：哈希对不上就拒绝启动",
            ha="center", va="center", fontsize=8.6, color=PRIMARY)
    ax.text(8, 0.38, "镜像版本号 $\\geq$ 此计数\n只能单调增加", ha="center", va="top", fontsize=8.0, color=ORANGE)
    ax.text(18, 0.38, "开发 / 量产\n返修 / 报废", ha="center", va="top", fontsize=8.0, color=GREEN)
    ax.text(22, 0.38, "0 = 锁死\nJTAG / SWD", ha="center", va="top", fontsize=8.0, color=PURPLE)
    ax.text(28, 0.38, "留待扩展", ha="center", va="top", fontsize=8.0, color="#555555")
    lines = [
        "公钥哈希：信任根钉在不可修改的熔丝里，攻击者替换 Flash 镜像也换不掉公钥",
        "防回滚计数：每级镜像版本必须不低于该值，防止刷回有漏洞的旧版本",
        "生命周期：开发 / 量产 / 返修 / 报废，决定允许的启动与调试路径",
        "调试授权：未授权时硬件锁死 JTAG / SWD，量产设备不能接调试器",
    ]
    for i, line in enumerate(lines):
        ax.text(-3.6, -0.35 - i * 0.42, line, ha="left", va="top", fontsize=8.3, color="#333333")
    ax.set_title("eFuse / OTP 位域：信任根钉在一次性熔丝里", fontsize=10.5)
    return save(fig, "3.19", "efuse-bitfield", output_dir)


def _bl1_verify_bl2_flow(output_dir: Path | None) -> Path:
    """走一遍：BL1 验证 BL2 的五步流程与失败路径（走一遍小节配图）。"""
    nodes = flow_nodes([
        ("s0", "BL1 已通过 BootROM 验签\n信任链的下一棒", "start"),
        ("s1", "1 读头\n长度 / 版本 / 哈希算法 / 签名", "box"),
        ("s2", "2 算哈希\n对 BL2 镜像体算 SHA-256", "box"),
        ("s3", "3 验签（执行之前）\n用 BL1 内置公钥验证签名", "box"),
        ("d1", "签名通过？", "decision"),
        ("s4", "4 查版本\nBL2 版本 >= eFuse 防回滚计数", "box"),
        ("d2", "版本合规？", "decision"),
        ("s5", "5 跳转\n搬入 SRAM/DRAM，跳入口", "end"),
        ("fail", "失败：停机 / 恢复模式\n不得回落到未验签镜像", "box"),
    ])
    nodes[-1] = ("fail", nodes[-1][1],
                 {"shape": "box", "style": "rounded,filled", "fillcolor": "#F2F2F2", "color": "#777777"})
    edges = [
        ("s0", "s1"),
        ("s1", "s2"),
        ("s2", "s3"),
        ("s3", "d1"),
        ("d1", "s4", "通过"),
        ("d1", "fail", "失败", {"style": "dashed", "color": "#D55E00"}),
        ("s4", "d2"),
        ("d2", "s5", "通过"),
        ("d2", "fail", "失败", {"style": "dashed", "color": "#D55E00"}),
    ]
    dot = dot_graph(nodes, edges, rankdir="TB",
                    graph_attrs={"ranksep": "0.36", "nodesep": "0.5"})
    return save_dot(dot, "3.19", "bl1-verify-bl2-flow", output_dir)


def _quad_core_boot_walk(output_dir: Path | None) -> Path:
    """走一遍：四核 SoC 从 POR 到 Linux 的时间线（走一遍小节配图）。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.0)
    colors = {
        "boot": ("#FFF4E0", ORANGE),
        "sram": ("#EAF2F8", PRIMARY),
        "el3": ("#F5E6F0", PURPLE),
        "os": ("#E8F5EE", GREEN),
        "wait": ("#F2F2F2", GREY),
    }
    core0 = [
        (0, 1.5, "boot", "1 POR\nBootROM"),
        (1.5, 3.0, "sram", "2 加载 BL1\n验签 -> SRAM"),
        (3.0, 4.4, "sram", "3 BL1->BL2\n串口 / 时钟"),
        (4.4, 6.0, "sram", "4 BL2->BL31\nDRAM 初始化"),
        (6.0, 7.0, "el3", "5 BL31\nEL3 常驻"),
        (7.0, 8.4, "sram", "6 U-Boot\n加载内核"),
        (8.4, 9.6, "os", "7 Linux\n启动"),
        (9.6, 11.2, "os", "8 PSCI\nCPU_ON"),
    ]
    sec = [
        (0, 1.5, "boot", "POR 进\nBootROM"),
        (1.5, 9.6, "wait", "等待循环：WFI / 轮询 release 地址"),
        (9.6, 11.2, "os", "从核入口\n设栈 / 开 MMU"),
    ]
    rows = [
        ("Core 0（主核）", core0),
        ("Core 1（从核）", sec),
        ("Core 2（从核）", sec),
        ("Core 3（从核）", sec),
    ]
    ax.set_xlim(-0.2, 11.4)
    ax.set_ylim(-1.75, 4.7)
    ax.axis("off")
    for t in range(0, 12):
        ax.plot([t, t], [-0.35, 4.0], color="#e8e8e8", lw=0.5, zorder=0)
    for idx, (label, blocks) in enumerate(rows):
        y = 3 - idx
        ax.text(-0.25, y + 0.36, label, ha="right", va="center", fontsize=8.8)
        for t0, t1, kind, text in blocks:
            face, edge = colors[kind]
            ax.add_patch(Rectangle((t0, y), t1 - t0, 0.72, facecolor=face, edgecolor=edge, lw=0.9, zorder=2))
            ax.text((t0 + t1) / 2, y + 0.36, text, ha="center", va="center", fontsize=7.0, zorder=3)
    ax.axvline(9.6, color=ORANGE, ls="--", lw=1.2, zorder=4)
    ax.text(9.5, 4.35, "Linux 发 PSCI CPU_ON 释放从核", ha="right", fontsize=8.4, color=ORANGE)
    ax.text(0.05, -0.55, "存储路径：QSPI Flash -> SRAM（BL1/BL2）-> DRAM（BL31 / U-Boot / Linux）；每级验签通过才跳转",
            fontsize=8.3, color="#333333")
    ax.text(0.05, -1.05, "检查点：从核停在等待循环、入口地址对齐、栈独立、页表对从核可见、DRAM 就绪后才释放",
            fontsize=8.3, color="#333333")
    ax.text(0.05, -1.55, "从核醒来后：读 MPIDR_EL1 取核号 -> 设自己的栈 -> 开 MMU 与缓存 -> 初始化本地中断 -> 跳 OS 从核入口",
            fontsize=8.3, color="#555555")
    ax.set_title("走一遍：四核 SoC 从 POR 到 Linux（主核跑启动链，从核等待后被 PSCI 释放）", fontsize=10.2)
    return save(fig, "3.19", "quad-core-boot-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(BOOT_CHAIN, "3.19", "boot-chain", output_dir),
        save_dot(SECURE_BOOT, "3.19", "secure-boot", output_dir),
        save_dot(MULTICORE, "3.19", "multicore-boot", output_dir),
        _reset_sources(output_dir),
        _reset_domain_order(output_dir),
        _reset_cpu_state(output_dir),
        _boot_stage_ladder(output_dir),
        _multicore_release_timing(output_dir),
        _efuse_bitfield(output_dir),
        _bl1_verify_bl2_flow(output_dir),
        _quad_core_boot_walk(output_dir),
    ]
