"""3.21 嵌入式与实时处理器核：Cortex-M 框图、锁步与 TCM/Cache 对比。"""

from pathlib import Path

from common import SECONDARY, save_dot

CHAPTERS = ["3.21"]

CORTEX_M = r"""
digraph cm {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  core [label="Cortex-M 处理器核\n取指 / 译码 / 执行 + 寄存器组", fillcolor="#FFF4E0", color="#D55E00"];

  subgraph cluster_core {
    label="核内紧耦合";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    nvic [label="NVIC\n中断使能 / pending / 优先级"];
    mpu [label="MPU\n区域权限"];
    fpu [label="FPU / DSP\n浮点与 SIMD"];
    systick [label="SysTick\n系统节拍"];
    dwt [label="DWT / ITM\n计数与跟踪"];
  }

  tcm [label="TCM\nITCM / DTCM\n零等待、确定性", fillcolor="#E8F5EE", color="#009E73"];
  bus [label="总线矩阵 / AHB-Lite"];
  apb [label="APB 桥"];
  periph [label="GPIO / UART / 定时器 / DMA", fillcolor="#E8F5EE", color="#009E73"];

  core -> nvic;
  core -> mpu;
  core -> fpu;
  core -> systick;
  core -> dwt [style=dashed];
  core -> tcm [label="取指 / 数据"];
  core -> bus;
  bus -> apb -> periph;
}
"""

LOCKSTEP = r"""
digraph lockstep {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  inp [label="相同输入\n时钟 / 复位 / 中断 / 总线", fillcolor="#FFF4E0", color="#D55E00"];
  c0 [label="CPU0\n主核"];
  c1 [label="CPU1\n校验核（可延迟若干拍）"];
  cmp [label="比较器\n逐周期比较输出与总线"];
  out [label="正常输出\n驱动外设 / 存储器", fillcolor="#E8F5EE", color="#009E73"];
  err [label="不一致\n错误信号 / 复位 / 切安全模式", fillcolor="#F5E6F0", color="#CC79A7"];

  inp -> c0;
  inp -> c1;
  c0 -> cmp;
  c1 -> cmp;
  cmp -> out [label="一致"];
  cmp -> err [label="不一致", style=dashed, color="#D55E00"];
}
"""

TCM = r"""
digraph tcm {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_tcm {
    label="TCM：紧耦合 SRAM";
    fontsize=10.5; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    c0 [label="CPU", fillcolor="#FFF4E0", color="#D55E00"];
    t0 [label="ITCM / DTCM", fillcolor="#E8F5EE", color="#009E73"];
    n0 [label="固定 1～2 周期\n无 miss、无抖动", shape=note, fillcolor="#FFF9E8", color="#B8860B"];
    c0 -> t0 -> n0;
  }

  subgraph cluster_cache {
    label="Cache：命中 / 缺失";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    c1 [label="CPU", fillcolor="#FFF4E0", color="#D55E00"];
    ca [label="L1 Cache\n命中 1～4 周期"];
    mem [label="DRAM\n缺失几十～几百周期", fillcolor="#F2F2F2", color="#777777"];
    n1 [label="延迟随命中率波动\n实时性难保证", shape=note, fillcolor="#FFF9E8", color="#B8860B"];
    c1 -> ca [label="命中"];
    ca -> mem [label="缺失"];
    ca -> n1 [style=dashed, arrowhead=none];
  }
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.21）：分布、流水线、地址空间、PPB、TrustZone-M、定位矩阵、
# 分裂-锁步、功能安全映射、中断延迟、走一遍时序、CLIC/NVIC/PLIC 路径
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402

from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PRIMARY,
    PURPLE,
    SKY,
    YELLOW,
    heatmap,
    panel_grid,
    save,
)


def _ooo_vs_inorder_latency(output_dir: Path | None) -> Path:
    """乱序核 + Cache 与顺序核 + TCM 的访存延迟分布对比（示意值）。

    取值依据：正文“TCM 固定 1～2 周期”“Cache 命中 1～4 周期、缺失几十到几百周期”
    “乱序核最坏延迟可能差几十倍”。概率为示意分布，用来对比平均值与最坏值。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    edges = np.array([1, 2, 4, 8, 16, 32, 64, 128, 256], dtype=float)
    inorder = np.array([0.15, 0.80, 0.05, 0, 0, 0, 0, 0])
    ooo = np.array([0.42, 0.44, 0.09, 0.03, 0.012, 0.005, 0.002, 0.001])
    centers = np.sqrt(edges[:-1] * edges[1:])
    widths = np.diff(edges)

    ax1.bar(edges[:-1], inorder, width=widths, align="edge", color=GREEN, alpha=0.70,
            edgecolor=GREEN, label="顺序核 + TCM")
    ax1.bar(edges[:-1], ooo, width=widths, align="edge", color=SECONDARY, alpha=0.50,
            edgecolor=SECONDARY, label="乱序核 + Cache")
    ax1.set_xscale("log")
    ax1.set_xlim(1, 256)
    ax1.set_ylim(0, 0.98)
    ax1.set_xlabel("单次访存延迟（周期，对数刻度）")
    ax1.set_ylabel("出现概率（示意）")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax1.annotate("顺序核：平均 2.8 周期\n最坏 4 周期", xy=(4, 0.05), xytext=(7.5, 0.62),
                 fontsize=8.3, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax1.annotate("乱序核：平均 3.5 周期\n最坏 256 周期", xy=(128, 0.004), xytext=(24, 0.30),
                 fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_title("(a) 延迟分布：平均值接近，尾巴差 64 倍", fontsize=9.8)

    xs = edges
    ax2.step(xs, np.r_[0.0, np.cumsum(inorder)], where="post", color=GREEN, lw=1.8, label="顺序核 + TCM")
    ax2.step(xs, np.r_[0.0, np.cumsum(ooo)], where="post", color=SECONDARY, lw=1.8, label="乱序核 + Cache")
    ax2.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax2.set_xscale("log")
    ax2.set_xlim(1, 256)
    ax2.set_ylim(0, 1.12)
    ax2.set_xlabel("单次访存延迟（周期，对数刻度）")
    ax2.set_ylabel("累计概率")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="center left", frameon=False, fontsize=8.5)
    ax2.annotate("WCET = 右端点 4 周期\n（可静态证明）", xy=(4, 1.0), xytext=(6.5, 0.62),
                 fontsize=8.3, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.annotate("WCET = 256 周期\n（只能测量 / 仿真）", xy=(256, 1.0), xytext=(22, 0.22),
                 fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_title("(b) 累计分布：实时系统只看右端点", fontsize=9.8)
    return save(fig, "3.21", "ooo-vs-inorder-latency", output_dir)


def _cortex_m_pipeline_stages(output_dir: Path | None) -> Path:
    """M0+ 2 级、M3 3 级、M7 6 级流水线结构与分支误预测代价（代价为示意典型值）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.6, height=3.4, width_ratios=[1.8, 1.0])
    cores = [
        ("Cortex-M0+", "2 级", ["IF 取指", "EX 执行\n译码+执行"]),
        ("Cortex-M3/M4", "3 级", ["IF 取指", "ID 译码", "EX 执行"]),
        ("Cortex-M7", "6 级", ["IF 取指", "ID 译码", "IS 发射", "EX 执行", "MEM 访存", "WB 写回"]),
    ]
    for r, (name, depth, stages) in enumerate(cores):
        y = 2 - r
        ax1.text(-0.18, y + 0.42, name, ha="right", va="center", fontsize=9.0)
        for i, st in enumerate(stages):
            is_ex = st.startswith("EX")
            ax1.add_patch(Rectangle((i, y), 0.92, 0.82,
                                    facecolor="#FDE0C5" if is_ex else "#EAF2F8",
                                    edgecolor=ORANGE if is_ex else PRIMARY, lw=1.2))
            ax1.text(i + 0.46, y + 0.41, st, ha="center", va="center", fontsize=7.8)
        ax1.text(len(stages) + 0.12, y + 0.42, depth, ha="left", va="center", fontsize=8.4, color=GREY)
    ax1.set_xlim(-2.1, 7.3)
    ax1.set_ylim(-0.75, 3.0)
    ax1.axis("off")
    ax1.text(0, -0.5, "橙色 = 分支在 EX 解析；级数越深，误预测时要作废的已取指令越多",
             fontsize=8.2, color="#333333")
    ax1.set_title("(a) 流水线级数对比：浅流水线换来小分支代价", fontsize=9.8)

    names = ["M0+", "M3/M4", "M7"]
    ranges = [(1, 2), (2, 3), (5, 7)]
    bar_colors = [GREEN, PRIMARY, ORANGE]
    for i, ((a, b), c) in enumerate(zip(ranges, bar_colors)):
        y = 2 - i
        ax2.barh(y, b - a, left=a, height=0.46, color=c, alpha=0.75)
        ax2.text(b + 0.25, y, "%d~%d 周期" % (a, b), va="center", fontsize=8.4, color="#333333")
    ax2.set_yticks([2, 1, 0], names)
    ax2.set_xlim(0, 9.6)
    ax2.set_ylim(-0.7, 2.7)
    ax2.set_xlabel("分支误预测代价（周期，示意）")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("(b) 误预测一次要白等几拍", fontsize=9.8)
    return save(fig, "3.21", "cortex-m-pipeline-stages", output_dir)


def _cortex_m_4gb_map(output_dir: Path | None) -> Path:
    """Cortex-M 统一 4GB 地址空间的固定分区（示意，段高不按容量比例）。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.0, height=4.6)
    regions = [
        ("0x0000_0000", "0x1FFF_FFFF", "代码区", "512 MB", "Flash / 向量表（VTOR 默认指向 0x0）", "#EAF2F8", PRIMARY),
        ("0x2000_0000", "0x3FFF_FFFF", "片内 SRAM", "512 MB", "栈、全局数据；TCM 常映射于此", "#E8F5EE", GREEN),
        ("0x4000_0000", "0x5FFF_FFFF", "外设", "512 MB", "GPIO / UART / 定时器寄存器（APB、AHB）", "#FFF4E0", ORANGE),
        ("0x6000_0000", "0x9FFF_FFFF", "外部 RAM", "1 GB", "可选，片外存储器", "#F2F2F2", GREY),
        ("0xA000_0000", "0xDFFF_FFFF", "外部设备", "1 GB", "可选，片外外设", "#F2F2F2", GREY),
        ("0xE000_0000", "0xE00F_FFFF", "PPB 私有外设", "1 MB", "NVIC / SCB / SysTick / DWT / ITM", "#F5E6F0", PURPLE),
        ("0xE010_0000", "0xFFFF_FFFF", "厂商自定义", "约 511 MB", "芯片厂商定义或保留", "#FAFAFA", GREY),
    ]
    for i, (lo, hi, name, size, desc, face, edge) in enumerate(regions):
        y = i * 0.95
        hl = name.startswith("PPB")
        ax.add_patch(Rectangle((1.7, y), 2.2, 0.78, facecolor=face, edgecolor=edge, lw=2.0 if hl else 1.1))
        ax.text(2.8, y + 0.39, name, ha="center", va="center", fontsize=9.0)
        ax.text(1.55, y + 0.39, lo, ha="right", va="center", fontsize=7.9, family="monospace", color="#333333")
        ax.text(4.1, y + 0.39, hi, ha="left", va="center", fontsize=7.9, family="monospace", color="#777777")
        ax.text(6.15, y + 0.39, size, ha="left", va="center", fontsize=8.5, color="#333333")
        ax.text(7.3, y + 0.39, desc, ha="left", va="center", fontsize=8.4, color="#333333")
    ax.annotate("", xy=(0.3, 6.75), xytext=(0.3, -0.05), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.3))
    ax.text(0.08, 3.3, "地址升高", rotation=90, ha="center", va="center", fontsize=8.4, color=GREY)
    ax.text(1.7, 7.0, "起始地址", fontsize=8.2, color=GREY)
    ax.text(4.1, 7.0, "结束地址", fontsize=8.2, color=GREY)
    ax.text(6.15, 7.0, "容量", fontsize=8.2, color=GREY)
    ax.text(7.3, 7.0, "内容", fontsize=8.2, color=GREY)
    ax.set_xlim(-0.15, 11.1)
    ax.set_ylim(-0.55, 7.45)
    ax.axis("off")
    ax.text(1.7, -0.42, "示意：各段等高，不按容量比例；PPB 只有 1 MB，却集中了全部核内控制寄存器（固定访问延迟）。",
            fontsize=8.2, color="#333333")
    ax.set_title("Cortex-M 的 4 GB 统一地址空间：代码、SRAM、外设、PPB 各有固定区域", fontsize=10.2)
    return save(fig, "3.21", "cortex-m-4gb-map", output_dir)


def _ppb_address_map(output_dir: Path | None) -> Path:
    """PPB 私有外设总线的地址分区（左）与 SysTick 24 位递减计数器时序（右）。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8, width_ratios=[1.3, 1.0])
    blocks = [
        ("0xE000_0000", "ITM", "仪器跟踪宏单元：写激励端口输出跟踪字"),
        ("0xE000_1000", "DWT", "数据观察点与跟踪：CYCCNT 周期计数器"),
        ("0xE000_E010", "SysTick", "24 位递减计数器：CTRL / LOAD / VAL / CALIB"),
        ("0xE000_E100", "NVIC", "使能 / 挂起 / 优先级：ISER / ISPR / ICPR / IPR"),
        ("0xE000_ED00", "SCB", "系统控制块：VTOR / ICSR / AIRCR / SHPR"),
        ("0xE000_EF00", "NVIC STIR", "软件触发中断寄存器"),
    ]
    for i, (addr, name, desc) in enumerate(blocks):
        y = 5 - i
        ax1.add_patch(Rectangle((0, y - 0.32), 1.62, 0.64, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax1.text(0.81, y, addr, ha="center", va="center", fontsize=8.0, family="monospace")
        ax1.text(1.8, y + 0.17, name, ha="left", va="center", fontsize=8.8, color=PRIMARY)
        ax1.text(1.8, y - 0.17, desc, ha="left", va="center", fontsize=7.9, color="#333333")
    ax1.set_xlim(-0.2, 11.6)
    ax1.set_ylim(-0.75, 5.75)
    ax1.axis("off")
    ax1.text(0, 5.5, "地址（0xE000_0000 起）", fontsize=8.3, color=GREY)
    ax1.text(0, -0.6, "全部挂在 PPB 上：访问延迟固定，不经过外部总线仲裁。", fontsize=8.2, color="#333333")
    ax1.set_title("(a) PPB 私有外设总线：核内控制器都在这里", fontsize=9.8)

    load = 4
    t = np.arange(0, 13)
    val = np.array([(load - k) % (load + 1) for k in t], dtype=float)
    ax2.step(t, val, where="post", color=PRIMARY, lw=1.8)
    for k in (5, 10):
        ax2.axvline(k, color=ORANGE, ls="--", lw=1.1)
    ax2.plot([4, 9], [0, 0], "o", color=GREEN, ms=6)
    ax2.annotate("减到 0", xy=(4, 0), xytext=(1.6, 1.5), fontsize=8.3, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.annotate("重装 LOAD=4，置 COUNTFLAG\n请求 SysTick 异常", xy=(5.1, 4), xytext=(5.6, 5.0),
                 fontsize=8.0, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(0, 13)
    ax2.set_ylim(-0.5, 6.9)
    ax2.set_yticks([0, 4], ["0", "LOAD=4"])
    ax2.set_xlabel("时钟周期")
    ax2.set_ylabel("VAL 计数值（示意）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) SysTick：减到 0 的下一拍重装并请求异常", fontsize=9.8)
    return save(fig, "3.21", "ppb-address-map", output_dir)


def _trustzone_m_sau(output_dir: Path | None) -> Path:
    """TrustZone-M：SAU/IDAU 的地址归属划分（左）与 SG + veneer 跨世界调用（右）。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=4.0, width_ratios=[1.25, 1.0])
    segs = [
        ("0x2000_8000 - 0x2000_FFFF", "非安全 SRAM", "应用数据 / 非安全栈", "IDAU 默认非安全", False),
        ("0x2000_0000 - 0x2000_7FFF", "安全 SRAM", "安全数据 / 安全栈 MSP_S", "SAU 区域 1 划为安全", True),
        ("0x0002_0000 - 0x000F_FFFF", "非安全 Flash", "应用代码（非安全世界）", "IDAU 默认非安全", False),
        ("0x0000_0000 - 0x0001_FFFF", "安全 Flash", "安全启动 / 密钥 / veneer", "SAU 区域 0 划为安全", True),
    ]
    for i, (rng, name, desc, who, safe) in enumerate(segs):
        y = 3 - i
        face, edge = ("#DDF2E6", GREEN) if safe else ("#EAF2F8", PRIMARY)
        ax1.add_patch(Rectangle((0.45, y - 0.36), 2.9, 0.72, facecolor=face, edgecolor=edge, lw=1.2))
        ax1.text(1.9, y + 0.14, name, ha="center", va="center", fontsize=8.8)
        ax1.text(1.9, y - 0.18, rng, ha="center", va="center", fontsize=7.0, family="monospace")
        ax1.text(3.5, y + 0.14, desc, ha="left", va="center", fontsize=8.0, color="#333333")
        ax1.text(3.5, y - 0.18, who, ha="left", va="center", fontsize=7.8, color=ORANGE if safe else GREY)
    ax1.annotate("", xy=(0.22, 3.45), xytext=(0.22, -0.5), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1))
    ax1.text(0.0, 1.45, "地址升高", rotation=90, ha="center", va="center", fontsize=7.8, color=GREY)
    ax1.text(0.45, -0.85, "SAU 最多 8 个区域；SAU 未覆盖的地址按 IDAU 默认归属（由芯片厂商定义）。",
             fontsize=8.0, color="#333333")
    ax1.set_xlim(-0.4, 9.1)
    ax1.set_ylim(-1.15, 3.8)
    ax1.axis("off")
    ax1.set_title("(a) 地址归属：IDAU 给默认，SAU 按区域覆盖", fontsize=9.8)

    def box(cx, cy, text, face, edge):
        ax2.add_patch(FancyBboxPatch((cx - 1.45, cy - 0.34), 2.9, 0.68,
                                     boxstyle="round,pad=0.03,rounding_size=0.1",
                                     facecolor=face, edgecolor=edge, lw=1.2, zorder=2))
        ax2.text(cx, cy, text, ha="center", va="center", fontsize=8.2, zorder=3)

    def arr(p0, p1, label):
        ax2.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=GREY, lw=1.2, zorder=1))
        ax2.text((p0[0] + p1[0]) / 2 + 0.12, (p0[1] + p1[1]) / 2, label, ha="left", va="center",
                 fontsize=7.9, color=ORANGE)

    box(1.45, 3.25, "非安全世界\n（MSP_NS / PSP_NS）", "#EAF2F8", PRIMARY)
    box(1.45, 2.15, "安全入口 veneer\n（安全代码，先做检查）", "#FFF4E0", ORANGE)
    box(1.45, 1.05, "安全函数\n（用安全栈 MSP_S）", "#DDF2E6", GREEN)
    box(1.45, -0.05, "非安全世界继续执行", "#EAF2F8", PRIMARY)
    arr((1.45, 2.9), (1.45, 2.5), "SG 指令（Secure Gateway）")
    arr((1.45, 1.8), (1.45, 1.4), "合法调用：跳入安全函数")
    arr((1.45, 0.7), (1.45, 0.3), "BXNS 返回非安全")
    ax2.text(-1.35, -0.78,
             "SG 只能落到 veneer 入口，不能直接跳进安全函数内部（防止绕过检查）；\n"
             "跨世界时硬件自动切栈指针：安全用 MSP_S，非安全用 MSP_NS / PSP_NS。",
             fontsize=7.9, color="#333333", va="top")
    ax2.set_xlim(-1.45, 3.3)
    ax2.set_ylim(-1.45, 3.85)
    ax2.axis("off")
    ax2.set_title("(b) 跨世界调用：SG -> veneer -> 安全函数 -> BXNS", fontsize=9.8)
    return save(fig, "3.21", "trustzone-m-sau", output_dir)


def _cortex_mra_matrix(output_dir: Path | None) -> Path:
    """Cortex-M / R / A 定位矩阵：流水线、发射、执行顺序与安全特性对比。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.4, height=3.7)
    rows = ["Cortex-M0+", "Cortex-M3", "Cortex-M7", "Cortex-R52", "Cortex-A53", "Cortex-A76"]
    cols = ["流水线", "发射", "执行顺序", "TCM", "Cache", "ECC", "锁步"]
    table = [
        ["2 级", "单发射", "顺序", "无", "无", "无", "无"],
        ["3 级", "单发射", "顺序", "无", "无", "无", "无"],
        ["6 级", "双发射", "顺序", "有", "有", "可选", "无"],
        ["约 8 级", "双发射", "顺序", "有", "有", "有", "有"],
        ["约 8 级", "双发射", "顺序", "无", "有", "可选", "无"],
        ["更深", "4 宽", "乱序", "无", "有", "可选", "无"],
    ]
    palette = {"有": "#DDF2E6", "无": "#F2F2F2", "可选": "#FFF4E0", "顺序": "#EAF2F8", "乱序": "#F5E6F0"}
    colors = [palette.get(v, "#FFFFFF") for row in table for v in row]
    grid = [[0] * len(cols) for _ in rows]
    heatmap(ax, grid, rows=rows, cols=cols, texts=table, cell_colors=colors, fontsize=8.8)
    ax.add_patch(Rectangle((-0.5, 2.5), len(cols), 1.0, fill=False, edgecolor=ORANGE, lw=2.2))
    ax.set_xlabel("橙框 = Cortex-R52：保留顺序与 TCM，再加 ECC 与锁步；A 系列换成乱序 + MMU，把确定性让给平均性能",
                  fontsize=8.4)
    ax.set_title("Cortex-M / R / A 定位矩阵：顺序 + TCM + ECC/锁步 是实时与功能安全的分界", fontsize=10.0)
    return save(fig, "3.21", "cortex-mra-matrix", output_dir)


def _lockstep_vs_split_lock(output_dir: Path | None) -> Path:
    """锁步（lockstep）与分裂-锁步（split-lock）两种形态的时序对比。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.5)
    colors = {"main": "#EAF2F8", "chk": "#E8F5EE", "cmp": "#FFF4E0", "bad": "#FBE3E3",
              "off": "#F2F2F2", "sw": "#FDE0C5", "lock": "#F5E6F0"}

    def row(ax, y, label, blocks, note=None):
        ax.text(-0.25, y + 0.4, label, ha="right", va="center", fontsize=8.8)
        for start, span, kind, text in blocks:
            ax.add_patch(Rectangle((start, y), span, 0.8, facecolor=colors[kind],
                                   edgecolor=SECONDARY if kind == "bad" else "#666666", lw=1.0, zorder=2))
            ax.text(start + span / 2, y + 0.4, text, ha="center", va="center", fontsize=7.8, zorder=3)
        if note:
            ax.text(-0.25, y - 0.32, note, fontsize=7.9, color="#555555", ha="left")

    # (a) 锁步
    ax1.set_xlim(-2.4, 10.6)
    ax1.set_ylim(-1.15, 3.75)
    ax1.axis("off")
    for t in range(0, 11):
        ax1.plot([t, t], [-0.1, 2.95], color="#e8e8e8", lw=0.5, zorder=0)
    ax1.text(0, -0.32, "周期（示意）", fontsize=7.9, color=GREY)
    row(ax1, 2, "CPU0 输出", [(i, 1, "main", "O%d" % i) for i in range(8)])
    row(ax1, 1, "CPU1 输出\n延迟 2 拍", [(i + 2, 1, "bad" if i == 6 else "chk", "O6'" if i == 6 else "O%d" % i)
                                    for i in range(8)])
    row(ax1, 0, "比较器", [(i + 2, 1, "bad" if i == 6 else "cmp", "不一致" if i == 6 else "一致")
                        for i in range(8)])
    ax1.axvline(8, color=SECONDARY, ls="--", lw=1.2)
    ax1.text(8, 3.25, "t=8：不一致 -> 错误信号", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(-2.3, -0.78,
             "校验核延迟若干拍、布局/时钟错开，避免共因失效；不一致只报错，\n是否恢复由系统决定（复位 / 切备用 / 降级）。",
             fontsize=7.9, color="#333333", va="top")
    ax1.set_title("(a) 锁步：两核永远同跑，比较器逐拍比对", fontsize=9.6, pad=10)

    # (b) 分裂-锁步
    ax2.set_xlim(-2.4, 10.6)
    ax2.set_ylim(-1.15, 3.75)
    ax2.axis("off")
    for t in range(0, 11):
        ax2.plot([t, t], [-0.1, 2.95], color="#e8e8e8", lw=0.5, zorder=0)
    ax2.text(0, -0.32, "周期（示意）", fontsize=7.9, color=GREY)
    row(ax2, 2, "核 0", [(0, 4, "main", "任务 A"), (4, 1, "sw", "切换"), (5, 4, "lock", "锁步：主核")])
    row(ax2, 1, "核 1", [(0, 4, "chk", "任务 B"), (4, 1, "sw", "切换"), (5, 4, "lock", "锁步：校验核")])
    row(ax2, 0, "比较器", [(0, 4, "off", "关"), (4, 1, "bad", "关"), (5, 4, "cmp", "开：逐拍比较")])
    ax2.axvline(4, color=ORANGE, ls="--", lw=1.1)
    ax2.axvline(5, color=ORANGE, ls="--", lw=1.1)
    ax2.text(4.5, 3.25, "切换窗口：没有比较保护", ha="center", fontsize=8.2, color=ORANGE)
    ax2.text(-2.3, -0.78,
             "平时两核各跑各的，性能翻倍但无保护；需要安全时由软件发起切换，\n切换窗口内两核仍未锁步。",
             fontsize=7.9, color="#333333", va="top")
    ax2.set_title("(b) 分裂-锁步：平时分头跑，需要时才锁步", fontsize=9.6, pad=10)
    return save(fig, "3.21", "lockstep-vs-split-lock", output_dir)


def _safety_mechanism_map(output_dir: Path | None) -> Path:
    """故障来源 -> 安全机制覆盖矩阵（覆盖 / 部分 / 不覆盖）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.0)
    rows = ["SEU 单比特翻转", "多位翻转 / 双比特", "老化 / 永久硬件故障", "电源噪声 / 时钟毛刺",
            "软件跑飞", "共因失效（同一干扰）"]
    cols = ["ECC / parity", "锁步 + 比较器", "看门狗", "LBIST / PBIST", "时钟/电源监控", "延迟+布局错开"]
    table = [
        ["覆盖", "覆盖", "无", "无", "无", "部分"],
        ["部分", "覆盖", "无", "无", "无", "部分"],
        ["部分", "覆盖", "无", "覆盖", "部分", "无"],
        ["无", "部分", "部分", "无", "覆盖", "部分"],
        ["无", "无", "覆盖", "无", "无", "无"],
        ["部分", "部分", "无", "无", "部分", "覆盖"],
    ]
    cmap = {"覆盖": "#DDF2E6", "部分": "#FFF4E0", "无": "#F2F2F2"}
    colors = [cmap[v] for row in table for v in row]
    grid = [[0] * len(cols) for _ in rows]
    heatmap(ax, grid, rows=rows, cols=cols, texts=table, cell_colors=colors, fontsize=8.6)
    ax.tick_params(axis="both", labelsize=8.2)
    ax.set_xlabel("绿 = 覆盖；黄 = 部分（有条件或只检测不纠正）；灰 = 不覆盖", fontsize=8.5)
    ax.set_title("功能安全机制覆盖矩阵：每种故障由谁兜底", fontsize=10.2)
    return save(fig, "3.21", "safety-mechanism-map", output_dir)


def _mcu_irq_latency_stack(output_dir: Path | None) -> Path:
    """中断延迟五段堆叠：向量表在 Flash 与在 TCM 的对比。

    取值依据：正文“硬件压栈（8 字，约 8 周期）”“向量取指（约 4 周期，Flash 等待周期会放大）”；
    外设同步 2、NVIC 仲裁 2、ISR prologue 4 与 Flash 取指 8 / TCM 取指 2 为示意典型值。
    """
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.4, height=3.5)
    bars = [
        ("向量表在 Flash\n（等待放大）", 2.1, [2, 2, 8, 8, 4]),
        ("向量表在 TCM\n（零等待）", 0.4, [2, 2, 8, 2, 4]),
    ]
    seg_colors = [SKY, GREEN, ORANGE, PURPLE, PRIMARY]
    seg_names = ["外设同步", "NVIC 仲裁", "压栈 8 字", "向量取指", "prologue"]
    for label, y, vals in bars:
        x = 0.0
        for name, v, c in zip(seg_names, vals, seg_colors):
            ax.add_patch(Rectangle((x, y), v, 0.58, facecolor=c, edgecolor="#FFFFFF", lw=1.2, alpha=0.9))
            if v >= 4:
                ax.text(x + v / 2, y + 0.29, "%s\n%d" % (name, v), ha="center", va="center", fontsize=8.2)
            else:
                ax.text(x + v / 2, y + 0.29, "%d" % v, ha="center", va="center", fontsize=8.2)
            x += v
        ax.text(x + 0.4, y + 0.29, "合计 %d 周期" % int(x), ha="left", va="center", fontsize=9.0, color="#333333")
        ax.text(-0.4, y + 0.29, label, ha="right", va="center", fontsize=8.4)
        ax.annotate("", xy=(0.0, y + 0.72), xytext=(4.0, y + 0.72),
                    arrowprops=dict(arrowstyle="-", color="#555555", lw=0.8))
        ax.text(2.0, y + 0.80, "外设同步 2 + NVIC 仲裁 2", ha="center", va="bottom", fontsize=7.6, color="#333333")
    ax.annotate("", xy=(18, -0.35), xytext=(24, -0.35),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(21, -0.55, "搬进 TCM 省 6 周期（约 25%）", ha="center", va="top", fontsize=8.2, color=ORANGE)
    ax.annotate("取向量 2", xy=(13.0, 0.72), xytext=(12.0, 1.32), ha="center", va="bottom",
                fontsize=7.8, color=PURPLE, arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.8))
    ax.text(-6.4, 3.65,
            "注：Cortex-M 入口约 12 周期 = 压栈 8 字（约 8 周期）+ 取向量（约 4 周期）。\n"
            "尾链可省掉重复的出栈 8 + 压栈 8，只花约 6 周期。",
            fontsize=8.0, color="#333333", va="center")
    ax.set_xlim(-6.6, 34.5)
    ax.set_ylim(-1.25, 4.0)
    ax.set_yticks([])
    ax.set_xticks([0, 4, 8, 12, 16, 20, 24, 28, 32])
    ax.set_xlabel("累计延迟（周期，示意值）")
    ax.spines["left"].set_visible(False)
    ax.grid(True, axis="x", ls="--")
    ax.set_title("MCU 中断延迟五段账：向量表放 Flash 还是 TCM，差在取向量那一段", fontsize=10.2)
    return save(fig, "3.21", "mcu-irq-latency-stack", output_dir)


def _cortex_m_isr_timeline(output_dir: Path | None) -> Path:
    """走一遍：Cortex-M 从按键到 ISR 的双泳道时间线（周期为示意，压栈 8 周期、取向量 4 周期取自正文）。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=9.4, height=3.9)
    colors = {"hw": "#FFF4E0", "sw": "#E8F5EE", "stack": "#F5E6F0", "idle": "#F2F2F2", "tail": "#FDE0C5"}
    rows = [
        ("硬件动作", [
            (0, 4, "hw", "同步+仲裁 4"),
            (4, 12, "hw", "压栈 8 字 8\nxPSR/PC/LR/R12/R3-R0"),
            (12, 16, "hw", "取向量 4"),
            (16, 26, "idle", "等待 / 取指"),
            (26, 34, "hw", "出栈 8 字 8"),
            (34, 40, "tail", "尾链 6（若有）"),
        ]),
        ("软件动作", [
            (0, 16, "idle", "线程代码"),
            (16, 26, "sw", "ISR：清 GPIO pending\n处理按键 -> 写 NVIC_ICPR"),
            (26, 40, "idle", "BX LR 返回线程"),
        ]),
        ("栈访问", [
            (4, 12, "stack", "写栈 8 字"),
            (26, 34, "stack", "读栈 8 字"),
        ]),
    ]
    for x in range(0, 41, 2):
        ax.plot([x, x], [-0.35, 3.15], color="#e8e8e8", lw=0.5, zorder=0)
    for idx, (label, blocks) in enumerate(rows):
        y = 2 - idx
        ax.text(-0.4, y + 0.4, label, ha="right", va="center", fontsize=9.2)
        for start, end, kind, text in blocks:
            ax.add_patch(Rectangle((start, y), end - start, 0.8, facecolor=colors[kind],
                                   edgecolor="#666666", lw=0.8, zorder=2))
            ax.text((start + end) / 2, y + 0.4, text, ha="center", va="center", fontsize=7.7, zorder=3)
    ax.axvline(16, color=ORANGE, ls="--", lw=1.2, zorder=4)
    ax.annotate("", xy=(0.0, 3.35), xytext=(16.0, 3.35),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(8, 3.45, "入口延迟 16 周期：从按键边沿到 ISR 第一条指令", ha="center", va="bottom",
            fontsize=8.4, color=ORANGE)
    ax.text(16.3, 3.05, "ISR 第一条指令（t=16）", ha="left", va="center", fontsize=8.4, color=ORANGE)
    ax.text(0.2, 2.95, "t=0 按键下降沿", ha="left", va="center", fontsize=8.2, color=SECONDARY)
    ax.axvline(23, color=GREEN, ls=":", lw=1.2, zorder=4)
    ax.text(23.3, -0.2, "t=23：写 NVIC_ICPR 清 pending", ha="left", va="center", fontsize=8.0, color=GREEN)
    ax.set_xlim(0, 40.5)
    ax.set_ylim(-0.6, 3.95)
    ax.axis("off")
    ax.set_xlabel("周期（示意：同步 2、仲裁 2、压栈 8、取向量 4、出栈 8、尾链 6）", fontsize=8.4)
    ax.set_title("走一遍：Cortex-M 从按键到 ISR 的双泳道时间线", fontsize=10.4)
    return save(fig, "3.21", "cortex-m-isr-timeline", output_dir)


def _clic_nvic_plic_paths(output_dir: Path | None) -> Path:
    """三条中断处理路径对比：Cortex-M NVIC、RISC-V CLIC、RISC-V PLIC。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=9.8, height=4.0)
    cols = ["外设请求", "仲裁位置", "现场保存", "取向量 / 入口", "中断号与完成"]
    rows = [
        ("Cortex-M\nNVIC", [
            ("外设 IRQ 置 pending", "core"),
            ("NVIC（核内）\n优先级编码器选最高", "core"),
            ("硬件压栈 8 字\n（入口约 12 周期）", "core"),
            ("VTOR + $4\\times$异常号\n直接进 ISR", "core"),
            ("无需读号\n返回硬件出栈 / 尾链", "core"),
        ]),
        ("RISC-V\nCLIC", [
            ("外设 IRQ 置 pending", "core"),
            ("CLIC（核内）\n可向量化 + 优先级嵌套", "core"),
            ("软件保存\n（部分实现可选硬件压栈）", "sw"),
            ("mtvec vectored\nCLIC 向量表项", "core"),
            ("向量化直达 ISR\n无需 claim / complete", "core"),
        ]),
        ("RISC-V\nPLIC", [
            ("外设 IRQ 进 gateway", "ext"),
            ("PLIC（核外 MMIO）\ngateway 去重 + 阈值仲裁", "ext"),
            ("软件保存现场\n由入口代码完成", "sw"),
            ("mtvec direct\n跳到统一入口", "sw"),
            ("读 claim 得中断号\nISR 末尾写 complete", "ext"),
        ]),
    ]
    styles = {"core": ("#E8F5EE", GREEN), "sw": ("#F2F2F2", GREY), "ext": ("#FFF4E0", ORANGE)}
    xs = [0.9, 2.9, 4.9, 6.9, 8.9]
    for cx, head in zip(xs, cols):
        ax.text(cx, 3.55, head, ha="center", va="center", fontsize=9.0, color=PRIMARY)
    for r, (label, cells) in enumerate(rows):
        y = 2.65 - r
        ax.text(-0.2, y, label, ha="right", va="center", fontsize=9.2)
        for i, (text, kind) in enumerate(cells):
            face, edge = styles[kind]
            ax.add_patch(FancyBboxPatch((xs[i] - 0.86, y - 0.34), 1.72, 0.68,
                                        boxstyle="round,pad=0.02,rounding_size=0.08",
                                        facecolor=face, edgecolor=edge, lw=1.2, zorder=2))
            ax.text(xs[i], y, text, ha="center", va="center", fontsize=7.6, zorder=3)
            if i < len(cells) - 1:
                ax.add_patch(FancyArrowPatch((xs[i] + 0.88, y), (xs[i + 1] - 0.88, y),
                                             arrowstyle="-|>", mutation_scale=10, color=GREY, lw=1.1, zorder=1))
    ax.text(-1.15, -0.55,
            "绿 = 核内完成；灰 = 软件保存；橙 = 核外 MMIO 访问。核内仲裁 + 硬件压栈 -> 延迟可数（NVIC / CLIC）；"
            "核外仲裁 + 软件保存 -> 多出总线往返与保存时间（PLIC）。",
            fontsize=8.2, color="#333333", va="center")
    ax.set_xlim(-1.25, 10.1)
    ax.set_ylim(-0.9, 3.9)
    ax.axis("off")
    ax.set_title("三条中断处理路径：NVIC / CLIC 在核内，PLIC 在核外走 MMIO", fontsize=10.4)
    return save(fig, "3.21", "clic-nvic-plic-paths", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CORTEX_M, "3.21", "cortex-m-block", output_dir),
        save_dot(LOCKSTEP, "3.21", "lockstep", output_dir),
        save_dot(TCM, "3.21", "tcm-vs-cache", output_dir),
        _ooo_vs_inorder_latency(output_dir),
        _cortex_m_pipeline_stages(output_dir),
        _cortex_m_4gb_map(output_dir),
        _ppb_address_map(output_dir),
        _trustzone_m_sau(output_dir),
        _cortex_mra_matrix(output_dir),
        _lockstep_vs_split_lock(output_dir),
        _safety_mechanism_map(output_dir),
        _mcu_irq_latency_stack(output_dir),
        _cortex_m_isr_timeline(output_dir),
        _clic_nvic_plic_paths(output_dir),
    ]
