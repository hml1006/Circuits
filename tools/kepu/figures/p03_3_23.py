"""3.23 可靠性与安全：RAS 路径、TrustZone 与虚拟化。"""

from pathlib import Path

from common import PRIMARY, SECONDARY, save_dot

CHAPTERS = ["3.23"]

RAS = r"""
digraph ras {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.38;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  src [label="错误源\nSRAM/缓存 ECC\n总线 parity\n锁步比较器", fillcolor="#FFF4E0", color="#D55E00"];
  det [label="检测与纠正\nCE：纠正并计数\nUE：不可纠正"];
  rep [label="上报\nSError / MCE\nRAS 错误记录"];
  fw [label="固件优先处理\n记录、隔离、通知 OS"];
  act [label="动作\n重试 / 隔离页\n复位 / 降级", fillcolor="#E8F5EE", color="#009E73"];

  src -> det -> rep -> fw -> act;
}
"""

TRUSTZONE = r"""
digraph tz {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_ns {
    label="非安全世界（Normal World）";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    n0 [label="EL0 应用"];
    n1 [label="EL1 OS"];
    n2 [label="EL2 Hypervisor"];
    n0 -> n1 -> n2;
  }

  subgraph cluster_s {
    label="安全世界（Secure World）";
    fontsize=10.5; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    s0 [label="S-EL0 可信应用"];
    s1 [label="S-EL1 可信 OS"];
    s2 [label="EL3 Secure Monitor", fillcolor="#F5E6F0", color="#CC79A7"];
    s0 -> s1 -> s2;
  }

  n2 -> s2 [label="SMC", style=dashed, constraint=false];
  s2 -> n1 [label="返回 NS", style=dashed, constraint=false];
  mem [label="TZASC / TZPC\n内存与外设分区", fillcolor="#FFF9E8", color="#B8860B"];
  s2 -> mem [style=dashed, label="配置安全属性"];
}
"""

VIRT = r"""
digraph virt {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.11,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  guest [label="Guest VM\nEL0 / EL1", fillcolor="#FFF4E0", color="#D55E00"];
  hv [label="Hypervisor\nEL2 / VMX root", fillcolor="#E8F5EE", color="#009E73"];
  s2 [label="stage-2 翻译\nVTTBR + VMID"];
  pa [label="物理内存", fillcolor="#F2F2F2", color="#777777"];
  dev [label="设备 DMA\nSMMU / IOMMU", fillcolor="#F5E6F0", color="#CC79A7"];

  guest -> hv [label="HVC / 异常"];
  hv -> s2 [label="stage-2"];
  s2 -> pa [label="IPA→PA"];
  dev -> s2 [style=dashed, label="DMA"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.23）：结构、流程与时序补图
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Rectangle

from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    bitfield,
    dot_graph,
    flow_nodes,
    panel_grid,
    save,
    timing,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.6):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _fault_sources(output_dir: Path | None) -> Path:
    """1.1 四类故障源：来源、影响范围与对策对照。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    for x, w, head in ((0.5, 19, "故障源"), (22, 23, "怎么来的"), (48, 25, "会造成什么"), (75, 24.5, "对策")):
        ax.text(x + w / 2, 9.4, head, ha="center", va="center", fontsize=9.5, color="#333333", weight="bold")
    rows = [
        ("SEU\n单粒子翻转", "宇宙射线 / 封装杂质\n打中 SRAM 或触发器", "单个位 0 / 1 翻转\n范围小，但随时可能发生", "ECC / parity 纠正检测\nTMR、定期巡检 scrub", "#FFF4E0", ORANGE),
        ("老化\nBTI / HCI / EM", "阈值漂移、连线电迁移\n用久了器件变慢或断线", "延迟变大 -> 时序违例\n性能逐渐退化", "留时序裕量、老化监测\n必要时降频 / 调压", "#EAF2F8", PRIMARY),
        ("电源噪声\n电压跌落", "瞬态压降、去耦不足\n负载突变、地弹", "读写失败、锁存错误\n严重时波及全芯片", "去耦电容、PMIC 稳压\n欠压检测 -> 复位", "#F5E6F0", PURPLE),
        ("共因失效", "同一电源 / 时钟 / 复位\n同时影响多个副本", "冗余副本同时出错\n冗余失效", "独立电源 / 时钟\n错开布局、延迟校验核", "#E8F5EE", GREEN),
    ]
    for i, (name, src, imp, fix, fc, ec) in enumerate(rows):
        y = 7.4 - i * 2.05
        ax.add_patch(Rectangle((0.5, y - 0.8), 19, 1.6, facecolor=fc, edgecolor=ec, lw=1.2))
        ax.text(10, y, name, ha="center", va="center", fontsize=9, color=ec)
        ax.text(22, y, src, ha="left", va="center", fontsize=8.5, color="#333333")
        arrow(ax, (45.4, y), (47.6, y), color=GREY, lw=1.0)
        ax.text(48, y, imp, ha="left", va="center", fontsize=8.5, color="#333333")
        arrow(ax, (73.4, y), (74.6, y), color=GREY, lw=1.0)
        ax.add_patch(Rectangle((75, y - 0.8), 24.5, 1.6, facecolor="#FFFFFF", edgecolor=ec, lw=1.0, ls="--"))
        ax.text(87.2, y, fix, ha="center", va="center", fontsize=8.3, color="#222222")
    ax.set_title("四类故障源：从单比特偶发到系统性共因，各配各的对策", fontsize=10)
    return save(fig, "3.23", "fault-sources", output_dir)


def _fit_mtbf(output_dir: Path | None) -> Path:
    """1.2 FIT 与 MTBF 互为倒数（MTBF = 10^9 / FIT），以及 CE / UE 两条去向。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    fit = np.logspace(0, 3, 200)
    ax1.loglog(fit, 1e9 / fit, color=PRIMARY, lw=2.0)
    for f in (1, 100, 1000):
        ax1.plot([f], [1e9 / f], "o", color=SECONDARY, ms=6)
    ax1.text(
        13,
        1.8e9,
        "1 FIT -> $10^9$ h（约 11.4 万年）\n100 FIT -> $10^7$ h（约 1141 年）\n1000 FIT -> $10^6$ h（约 114 年）",
        fontsize=8.0,
        va="top",
        color="#333333",
    )
    ax1.set_xlim(0.7, 1500)
    ax1.set_ylim(4e5, 4e9)
    ax1.set_xlabel("FIT（每十亿小时失效次数）")
    ax1.set_ylabel("MTBF（小时，对数刻度）")
    ax1.grid(True, which="both", ls="--")
    ax1.set_title("FIT 与 MTBF：MTBF = $10^9$ / FIT", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.axis("off")
    _box(ax2, 2.6, 6.3, 4.8, 1.2, "检测到错误\n（ECC / parity / 锁步）", "#FFF4E0", ORANGE, 8.6)
    _box(ax2, 0.4, 3.2, 4.3, 1.9, "CE 可纠正\n纠正 + 计数\n系统继续运行", "#E8F5EE", GREEN, 8.6)
    _box(ax2, 5.3, 3.2, 4.3, 1.9, "UE 不可纠正\n记录 syndrome\n异常 / 复位 / 隔离", "#FBE5E0", SECONDARY, 8.6)
    arrow(ax2, (4.2, 6.25), (2.6, 5.15), color=GREY, lw=1.1)
    arrow(ax2, (5.8, 6.25), (7.4, 5.15), color=GREY, lw=1.1)
    ax2.text(5, 2.2, "CE 像错别字被自动纠正；\nUE 像整页丢失，必须停下来处理", ha="center", fontsize=8.6, color="#555555")
    ax2.set_title("错误分级：CE 继续跑，UE 要处理", fontsize=10)
    return save(fig, "3.23", "fit-mtbf", output_dir)


def _hamming_ecc(output_dir: Path | None) -> Path:
    """2.1 汉明码(7,4) 位布局与 syndrome 定位：单错纠正、双错报 UE。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.3)

    def cells(ax, y0, vals, hi=(), h=0.8, fc="#EAF2F8"):
        for i, v in enumerate(vals):
            x0 = i + 0.5
            hl = i in hi
            ax.add_patch(
                Rectangle(
                    (x0, y0), 1.0, h,
                    facecolor="#FBE5E0" if hl else fc,
                    edgecolor=SECONDARY if hl else "#666666",
                    lw=1.8 if hl else 0.9,
                )
            )
            ax.text(x0 + 0.5, y0 + h / 2, str(v), ha="center", va="center", fontsize=9.5,
                    color=SECONDARY if hl else "#222222")
            ax.text(x0 + 0.5, y0 - 0.16, str(i + 1), ha="center", va="top", fontsize=8, color="#555555")

    ax1.set_xlim(-0.4, 11.6)
    ax1.set_ylim(0.0, 7.2)
    ax1.axis("off")
    cells(ax1, 3.3, ["P1", "P2", "D1", "P4", "D2", "D3", "D4"], h=0.85, fc="#FFF4E0")
    cells(ax1, 1.9, [0, 1, 1, 0, 0, 1, 1], h=0.85)
    for name, pos, y in (("P1", [1, 3, 5, 7], 4.75), ("P2", [2, 3, 6, 7], 5.45), ("P4", [4, 5, 6, 7], 6.15)):
        ax1.plot([min(pos), max(pos)], [y, y], color=GREY, lw=1.1)
        for p in pos:
            ax1.plot([p, p], [y - 0.12, y + 0.12], color=GREY, lw=1.1)
        ax1.text(7.7, y, "%s 管 %s" % (name, ",".join(str(p) for p in pos)), va="center", fontsize=8.3, color="#333333")
    ax1.text(0.5, 0.8, "例子：数据 D1~D4 = 1011，偶数校验得 P1=0、P2=1、P4=0", fontsize=8.0)
    ax1.text(0.5, 0.3, "码字 0 1 1 0 0 1 1；再加一位总校验 P0 就是 SECDED", fontsize=8.0, color="#555555")
    ax1.set_title("汉明码(7,4)：校验位在 1、2、4 号位，各组覆盖的 1 为偶数", fontsize=9.8)

    ax2.set_xlim(-0.3, 8.8)
    ax2.set_ylim(0.0, 7.0)
    ax2.axis("off")
    ax2.text(0.5, 6.6, "单比特错：位 5 从 0 翻成 1", fontsize=8.8, color=SECONDARY)
    cells(ax2, 5.3, [0, 1, 1, 0, 1, 1, 1], hi=(4,), h=0.8)
    ax2.text(0.5, 4.65, "s1=1, s2=0, s4=1 -> syndrome = 101 = 5", fontsize=8.2)
    ax2.text(0.5, 4.05, "总校验为奇 -> 单错：翻转位 5，得回 0 1 1 0 0 1 1", fontsize=8.2, color=GREEN)
    ax2.text(0.5, 3.25, "双比特错：位 2 和位 5 同时翻转", fontsize=8.8, color=SECONDARY)
    cells(ax2, 1.95, [0, 0, 1, 0, 1, 1, 1], hi=(1, 4), h=0.8)
    ax2.text(0.5, 1.3, "s1=1, s2=1, s4=1 -> syndrome = 111 = 7，指向位 7", fontsize=8.2)
    ax2.text(0.5, 0.7, "总校验为偶 -> 双错：不纠正，直接报 UE", fontsize=8.2, color=SECONDARY)
    ax2.set_title("读时重算 syndrome：非零指出错位，双错只能报 UE", fontsize=9.8)
    return save(fig, "3.23", "hamming-ecc", output_dir)


def _tmr_lockstep(output_dir: Path | None) -> Path:
    """2.2 锁步双核 + 比较器（只检测） vs TMR 三副本 + 投票器（能纠正）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.axis("off")

    ax1.text(0.3, 6.4, "锁步：两份副本 + 比较器", ha="left", fontsize=9.5)
    _box(ax1, 0.4, 2.9, 2.4, 1.0, "相同输入\n同一时钟", "#FFF4E0", ORANGE, 8.2)
    _box(ax1, 3.6, 4.5, 2.3, 1.0, "Core A", "#EAF2F8", PRIMARY)
    _box(ax1, 3.6, 2.0, 2.3, 1.0, "Core B", "#EAF2F8", PRIMARY)
    _box(ax1, 6.5, 3.0, 2.9, 1.0, "比较器\n逐周期比较输出", "#F5E6F0", PURPLE, 8.2)
    _box(ax1, 6.5, 4.6, 2.9, 1.0, "正常输出", "#E8F5EE", GREEN, 8.4)
    _box(ax1, 6.5, 1.0, 2.9, 1.0, "不一致 -> 报错\n（只检测，不纠正）", "#FBE5E0", SECONDARY, 8.0)
    arrow(ax1, (2.85, 3.6), (3.55, 4.9), color=GREY, lw=1.0)
    arrow(ax1, (2.85, 3.2), (3.55, 2.6), color=GREY, lw=1.0)
    arrow(ax1, (5.95, 5.0), (6.45, 3.9), color=GREY, lw=1.0)
    arrow(ax1, (5.95, 2.5), (6.45, 3.3), color=GREY, lw=1.0)
    arrow(ax1, (7.95, 4.05), (7.95, 4.55), color=GREY, lw=1.0)
    arrow(ax1, (7.95, 2.95), (7.95, 2.05), color=GREY, lw=1.0)
    ax1.text(0.3, 0.3, "共因失效会让两核同时错 -> 需独立电源/时钟、错开布局", fontsize=7.6, color="#555555")

    ax2.text(0.3, 6.4, "TMR：三份副本 + 多数投票", ha="left", fontsize=9.5)
    _box(ax2, 0.4, 4.8, 2.5, 0.9, "Core A", "#EAF2F8", PRIMARY)
    _box(ax2, 0.4, 3.4, 2.5, 0.9, "Core B", "#EAF2F8", PRIMARY)
    _box(ax2, 0.4, 2.0, 2.5, 0.9, "Core C", "#EAF2F8", PRIMARY)
    _box(ax2, 4.2, 2.9, 2.7, 1.5, "多数投票器\n取 2 份以上\n一致的值", "#F5E6F0", PURPLE, 8.2)
    _box(ax2, 7.6, 3.2, 2.1, 0.9, "正确输出", "#E8F5EE", GREEN, 8.4)
    for y in (5.25, 3.85, 2.45):
        arrow(ax2, (2.95, y), (4.15, 3.65), color=GREY, lw=1.0)
    arrow(ax2, (6.95, 3.65), (7.55, 3.65), color=GREY, lw=1.0)
    ax2.text(0.3, 1.2, "1 份出错 -> 投票仍输出正确值（能纠正）", fontsize=8.3, color=GREEN)
    ax2.text(0.3, 0.6, "代价：3 倍面积 + 投票器，功耗也高", fontsize=8.3, color="#555555")
    return save(fig, "3.23", "tmr-lockstep", output_dir)


def _ras_firmware_first(output_dir: Path | None) -> Path:
    """3.1 firmware-first：UE 先锁存进 ERR<n>，固件记录隔离后再通知 OS。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    rows = [
        {"name": "ECC UE", "kind": "levels", "levels": [(0, 1.5, 0), (1.5, 1.9, 1), (1.9, 8, 0)]},
        {"name": "ERR<n> 记录", "kind": "levels", "levels": [(0, 1.5, 0), (1.5, 8, 1)], "color": SECONDARY},
        {"name": "EL3 固件", "kind": "levels", "levels": [(0, 1.8, 0), (1.8, 4.5, 1), (4.5, 8, 0)], "color": GREEN},
        {"name": "OS（GHES）", "kind": "levels", "levels": [(0, 4.5, 0), (4.5, 8, 1)]},
    ]
    timing(
        ax, rows, t_max=8,
        phases=[(0, 1.5, "正常运行"), (1.5, 4.5, "固件记录 / 隔离"), (4.5, 8, "通知 OS 或复位")],
    )
    for t, label in ((1.5, "t1 错误锁存"), (4.5, "t2 交给 OS")):
        ax.axvline(t, color=ORANGE, ls="--", lw=1.0)
        ax.text(t, 0.85, label, ha="center", va="bottom", fontsize=9, color=ORANGE,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.set_ylim(-4.8, 1.4)
    ax.set_xlabel("时间（示意）  |  对比 OS-first：OS 先崩溃可能来不及保存 ERR<n> 线索")
    ax.set_title("firmware-first：错误先锁存，固件记录后再决定通知 OS", fontsize=10)
    return save(fig, "3.23", "ras-firmware-first", output_dir)


def _watchdog_window(output_dir: Path | None) -> Path:
    """4.1 窗口看门狗喂狗时间窗（太早/太晚都复位）与预超时时序。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    ax1.axvspan(0, 4, color="#FFF4E0", alpha=0.6, lw=0)
    ax1.axvspan(4, 8, color="#E8F5EE", alpha=0.8, lw=0)
    ax1.axvspan(8, 10, color="#FBE5E0", alpha=0.6, lw=0)
    for x in (4, 8):
        ax1.axvline(x, color=GREY, ls="--", lw=1.0)
    ax1.text(2, 8.4, "0~4：太早", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.text(6, 8.4, "4~8：允许喂狗窗口", ha="center", fontsize=8.2, color=GREEN)
    ax1.text(9, 8.4, ">8：太晚", ha="center", fontsize=8.2, color=SECONDARY)
    t = np.linspace(0, 10, 501)
    y1 = np.where(t < 2, 5.8 + 1.3 * t / 8.0, 5.8)
    ax1.plot(t, y1, color=PRIMARY, lw=1.8)
    ax1.plot([2], [5.8 + 1.3 * 2 / 8.0], "v", color=SECONDARY, ms=7)
    ax1.text(0.15, 7.25, "① 太早喂狗", fontsize=8.0, color="#333333")
    ax1.text(2.15, 6.35, "t=2 太早 -> 复位", fontsize=8.0, color=SECONDARY)
    y2 = np.where(t < 6, 3.1 + 1.3 * t / 8.0, 3.1 + 1.3 * (t - 6) / 8.0)
    ax1.plot(t, y2, color=PRIMARY, lw=1.8)
    ax1.plot([6], [3.1 + 1.3 * 6 / 8.0], "v", color=GREEN, ms=7)
    ax1.text(0.15, 4.55, "② 窗口内喂狗", fontsize=8.0, color="#333333")
    ax1.text(5.9, 4.5, "t=6 窗口内喂 -> 清零", ha="right", fontsize=8.0, color=GREEN)
    y3 = np.where(t < 8, 0.4 + 1.3 * t / 8.0, 0.4)
    ax1.plot(t, y3, color=PRIMARY, lw=1.8)
    ax1.plot([8], [0.4 + 1.3], "v", color=SECONDARY, ms=7)
    ax1.text(0.15, 1.85, "③ 一直没喂", fontsize=8.0, color="#333333")
    ax1.text(7.9, 2.0, "t=8 超时 -> 复位", ha="right", fontsize=8.0, color=SECONDARY)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 9.0)
    ax1.set_yticks([])
    ax1.set_xlabel("时间（示意）")
    ax1.set_ylabel("计数值")
    ax1.set_title("窗口看门狗：只有窗口内喂狗有效", fontsize=10)

    rows = [
        {"name": "看门狗计数", "kind": "analog", "fn": lambda x: np.minimum(x / 8.0, 1.0),
         "ylim": (0, 1), "t0": 0, "t1": 10, "color": PRIMARY},
        {"name": "预超时中断", "kind": "levels", "levels": [(0, 5, 0), (5, 5.6, 1), (5.6, 10, 0)], "color": ORANGE},
        {"name": "固件保存现场", "kind": "levels", "levels": [(0, 5.2, 0), (5.2, 7.8, 1), (7.8, 10, 0)], "color": GREEN},
        {"name": "看门狗复位", "kind": "levels", "levels": [(0, 8, 0), (8, 8.4, 1), (8.4, 10, 0)], "color": SECONDARY},
    ]
    timing(
        ax2, rows, t_max=10,
        marks=[(5, "预超时"), (8, "超时")],
        phases=[(0, 5, "正常计数"), (5, 8, "保存现场 / 切备用"), (8, 10, "复位")],
    )
    ax2.set_xlabel("时间（示意）")
    ax2.set_title("预超时：先中断保存现场，超时再复位", fontsize=10)
    return save(fig, "3.23", "watchdog-window", output_dir)


RESET_RECOVERY = dot_graph(
    flow_nodes([
        ("rst", "上电 / 看门狗 / 软件复位", "start"),
        ("cause", "1 读复位原因寄存器\nPOR / WDT / 软件 / 欠压"),
        ("save", "2 记录故障现场\n关键寄存器、栈、日志"),
        ("judge", "3 需要恢复分区\n或安全模式？", "decision"),
        ("normal", "4 清看门狗标志\n正常初始化，启动应用", "end"),
        ("safe", "4' 清看门狗标志\n进入恢复分区 / 安全模式", "end"),
    ]),
    [
        ("rst", "cause"),
        ("cause", "save"),
        ("save", "judge"),
        ("judge", "normal", "否"),
        ("judge", "safe", "是：反复复位 / 严重故障"),
    ],
    rankdir="TB",
    graph_attrs={"nodesep": "0.3", "ranksep": "0.28"},
    node_attrs={"fontsize": "9.5", "margin": "0.1,0.05"},
    edge_attrs={"fontsize": "8.5", "color": "#555555"},
)


def _reset_recovery(output_dir: Path | None) -> Path:
    """4.2 复位后的恢复流程：先读原因、记录现场，再决定正常启动还是进恢复分区。"""
    return save_dot(RESET_RECOVERY, "3.23", "reset-recovery", output_dir)


def _trustzone_a_switch(output_dir: Path | None) -> Path:
    """5.1 TrustZone-A：一次 SMC 从非安全世界切到安全世界再返回，SCR_EL3.NS 随世界翻转。"""
    fig, (ax,) = panel_grid(1, width=8.4, height=3.6)
    rows = [
        {"name": "NS 世界 EL0/EL1", "kind": "levels", "levels": [(0, 2, 1), (2, 3.6, 0), (3.6, 6, 1)]},
        {"name": "SMC 指令", "kind": "levels", "levels": [(0, 2, 0), (2, 2.5, 1), (2.5, 6, 0)], "color": ORANGE},
        {"name": "Secure Monitor EL3", "kind": "levels", "levels": [(0, 2, 0), (2, 3.6, 1), (3.6, 6, 0)], "color": PURPLE},
        {"name": "安全世界 S-EL1", "kind": "levels", "levels": [(0, 2.4, 0), (2.4, 3.4, 1), (3.4, 6, 0)], "color": GREEN},
        {"name": "SCR_EL3.NS", "kind": "levels", "levels": [(0, 2, 1), (2, 3.6, 0), (3.6, 6, 1)], "color": SECONDARY},
    ]
    timing(
        ax, rows, t_max=6,
        phases=[(0, 2, "非安全世界"), (2, 3.6, "安全世界（EL3 / S-EL1）"), (3.6, 6, "返回非安全世界")],
    )
    for t, label in ((2, "SMC 陷入 EL3"), (3.6, "ERET 返回 NS")):
        ax.axvline(t, color=ORANGE, ls="--", lw=1.0)
        ax.text(t, 0.95, label, ha="center", va="bottom", fontsize=9, color=ORANGE,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.set_ylim(-5.75, 1.45)
    ax.set_xlabel("时间（示意）")
    ax.set_title("一次 SMC 的世界切换：SCR_EL3.NS 决定当前世界，安全中断走 GIC Group 0 / FIQ", fontsize=9.8)
    return save(fig, "3.23", "trustzone-a-switch", output_dir)


def _trustzone_m(output_dir: Path | None) -> Path:
    """5.2 TrustZone-M：SAU/IDAU 地址归属划分、安全/非安全双栈与 SG/veneer 调用。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.5)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    ax1.text(5, 6.5, "地址归属：SAU 配置 + IDAU 固定属性", ha="center", fontsize=9.2)
    segs = [
        (0.4, 3.1, "安全 Flash\n（S）", "#EAF2F8", PRIMARY),
        (3.5, 1.4, "NSC\nveneer", "#FFF4E0", ORANGE),
        (4.9, 2.7, "非安全 Flash\n（NS）", "#E8F5EE", GREEN),
        (7.6, 2.0, "外设\n（按区配）", "#F5E6F0", PURPLE),
    ]
    for x, w, name, fc, ec in segs:
        ax1.add_patch(Rectangle((x, 4.2), w, 1.4, facecolor=fc, edgecolor=ec, lw=1.2))
        ax1.text(x + w / 2, 4.9, name, ha="center", va="center", fontsize=8.2)
    ax1.annotate("", xy=(0.4, 3.95), xytext=(9.6, 3.95), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.9))
    ax1.text(5, 3.6, "地址从低到高", ha="center", fontsize=7.8, color="#555555")
    ax1.text(0.4, 3.0, "SAU：软件可配，最多 8 个区域，可收紧权限", fontsize=8.2, va="top")
    ax1.text(0.4, 2.3, "IDAU：芯片固定属性，软件改不了", fontsize=8.2, va="top")
    ax1.text(0.4, 1.4, "最终归属 = 两者取更严格的一方：\nIDAU 标成安全，SAU 改不成非安全", fontsize=8.2, va="top", color=SECONDARY)
    ax1.set_title("TrustZone-M：地址空间按安全属性划分", fontsize=9.8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 7)
    ax2.axis("off")
    ax2.text(5, 6.5, "双栈与跨世界调用：SG 必须经 NSC veneer", ha="center", fontsize=9.2)
    _box(ax2, 0.4, 5.0, 4.0, 1.1, "非安全代码\n栈：MSP_NS / PSP_NS", "#E8F5EE", GREEN, 8.2)
    _box(ax2, 5.6, 5.0, 4.0, 1.1, "安全代码 / 密钥\n栈：MSP_S / PSP_S", "#EAF2F8", PRIMARY, 8.2)
    _box(ax2, 2.8, 2.9, 4.4, 1.1, "NSC veneer\n只放 SG 指令", "#FFF4E0", ORANGE, 8.2)
    _box(ax2, 5.6, 0.8, 4.0, 1.2, "安全函数\n（安全 MPU 保护）", "#EAF2F8", PRIMARY, 8.2)
    arrow(ax2, (2.4, 4.95), (4.2, 4.05), color=GREY, lw=1.1)
    arrow(ax2, (5.2, 2.85), (7.0, 2.05), color=GREY, lw=1.1)
    ax2.text(2.5, 4.75, "调用", fontsize=8.2, color="#555555")
    ax2.text(5.3, 2.55, "SG 切换", fontsize=8.2, color="#555555")
    ax2.text(0.4, 1.75, "进入安全世界只能经 NSC veneer 的 SG 指令；\n安全/非安全各有独立栈，切换时硬件换栈指针；\n返回时回到 veneer，再切回非安全栈。", fontsize=8.0, va="top")
    ax2.set_title("TrustZone-M：双栈 + SG / veneer 调用", fontsize=9.8)
    return save(fig, "3.23", "trustzone-m", output_dir)


def _tlb_vmid(output_dir: Path | None) -> Path:
    """6.1 为什么需要 stage-2：VA -> IPA -> PA 两次翻译，TLB 项带 VMID 区分 Guest。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.4)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7)
    ax1.axis("off")
    _box(ax1, 0.3, 4.4, 2.4, 1.2, "Guest VA", "#FFF4E0", ORANGE)
    _box(ax1, 3.8, 4.4, 2.4, 1.2, "IPA\n中间物理地址", "#EAF2F8", PRIMARY, 8.3)
    _box(ax1, 7.3, 4.4, 2.4, 1.2, "PA\n真实物理地址", "#E8F5EE", GREEN, 8.3)
    arrow(ax1, (2.75, 5.0), (3.75, 5.0), color=GREY, lw=1.1)
    arrow(ax1, (6.25, 5.0), (7.25, 5.0), color=GREY, lw=1.1)
    ax1.text(3.25, 5.95, "stage-1\nGuest 页表", ha="center", fontsize=8.0, color=PRIMARY)
    ax1.text(6.75, 5.95, "stage-2\nVTTBR_EL2", ha="center", fontsize=8.0, color=GREEN)
    ax1.text(1.5, 3.9, "Guest 自己管", ha="center", fontsize=8.0, color="#555555")
    ax1.text(6.75, 3.9, "Hypervisor 管", ha="center", fontsize=8.0, color="#555555")
    ax1.text(0.3, 2.7, "Guest 改自己的页表，只能改 VA 到 IPA 这一段；\nIPA 落到哪个 PA 由 Hypervisor 的 stage-2 决定，\n所以 Guest 逃不出 stage-2 的边界。", fontsize=8.3, va="top")
    ax1.set_title("两级翻译串联：VA -> IPA -> PA", fontsize=9.8)

    bitfield(ax2, [
        {"name": "VA 标签", "hi": 31, "lo": 16, "val": "0x4000", "color": PRIMARY},
        {"name": "VMID", "hi": 15, "lo": 8, "val": "0x01", "color": ORANGE},
        {"name": "权限", "hi": 7, "lo": 4, "val": "RW", "color": SKY},
        {"name": "PA 页", "hi": 3, "lo": 0, "val": "PA1", "color": GREEN},
    ], width=32, y=2.0, h=0.8, bit_ticks=False)
    bitfield(ax2, [
        {"name": "VA 标签", "hi": 31, "lo": 16, "val": "0x4000", "color": PRIMARY},
        {"name": "VMID", "hi": 15, "lo": 8, "val": "0x02", "color": ORANGE},
        {"name": "权限", "hi": 7, "lo": 4, "val": "RW", "color": SKY},
        {"name": "PA 页", "hi": 3, "lo": 0, "val": "PA2", "color": GREEN},
    ], width=32, y=0.2, h=0.8, bit_ticks=False)
    ax2.set_ylim(-1.2, 3.8)
    ax2.text(0, 3.3, "TLB 项 1：VA 0x4000 + VMID 0x01 -> PA1（Guest 1）", fontsize=8.2)
    ax2.text(0, 1.5, "TLB 项 2：VA 0x4000 + VMID 0x02 -> PA2（Guest 2）", fontsize=8.2)
    ax2.text(16, -0.6, "同一个 VA，VMID 不同就是两个 TLB 项 -> 不同 Guest 不串味", ha="center", fontsize=8.0)
    ax2.text(16, -1.0, "TLBI 可按 VMID 只失效某个 Guest 的旧翻译", ha="center", fontsize=8.0, color="#555555")
    ax2.set_title("TLB 项带 VMID：同一个 VA 各查各的", fontsize=9.8)
    return save(fig, "3.23", "tlb-vmid", output_dir)


SMMU_PATH = dot_graph(
    flow_nodes([
        ("dev", "设备 DMA 请求\n携带 StreamID", "start"),
        ("ctx", "SMMU 查上下文表\n按 StreamID 找配置"),
        ("s1", "stage-1 翻译\n设备侧页表"),
        ("s2", "stage-2 翻译\nIPA -> PA"),
        ("ok", "映射与权限有效？", "decision"),
        ("mem", "访问物理内存\nDMA 完成", "end"),
        ("deny", "拒绝 DMA\n上报 SMMU fault", "end"),
    ]),
    [
        ("dev", "ctx", "StreamID"),
        ("ctx", "s1"),
        ("s1", "s2"),
        ("s2", "ok"),
        ("ok", "mem", "是"),
        ("ok", "deny", "否：越界 / 无权限"),
        ("dev", "mem", "无 SMMU：绕过 stage-2 直达", {"style": "dashed", "color": "#D55E00"}),
    ],
    rankdir="LR",
    graph_attrs={"nodesep": "0.3", "ranksep": "0.42"},
    node_attrs={"fontsize": "9.5", "margin": "0.1,0.05"},
    edge_attrs={"fontsize": "8.5", "color": "#555555"},
)


def _smmu_path(output_dir: Path | None) -> Path:
    """6.3 SMMU 翻译路径：StreamID -> 上下文表 -> stage-1/2 页表 -> PA，越权则拒绝。"""
    return save_dot(SMMU_PATH, "3.23", "smmu-path", output_dir)


def _stage2_fault(output_dir: Path | None) -> Path:
    """走一遍：一次 stage-2 缺页，硬件与 Hypervisor 各自的动作。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=3.3)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.9)
    ax.axis("off")
    steps = [
        ("sw", "1 Guest 访问 VA\nstage-1 命中 -> IPA"),
        ("hw", "2 stage-2 缺失\nPTE 无效"),
        ("hw", "3 陷入 EL2\nESR_EL2 记 IPA"),
        ("sw", "4 Hypervisor\n分配页 + 建映射"),
        ("sw", "5 TLBI 失效\n旧翻译作废"),
        ("sw", "6 返回 Guest\n重执行，命中成功"),
    ]
    lanes = {"hw": 3.55, "sw": 1.2}
    w, h = 1.45, 1.1
    xs = [0.3 + i * 1.7 for i in range(len(steps))]
    for x, (lane, text) in zip(xs, steps):
        y = lanes[lane] - h / 2
        fc, ec = ("#EAF2F8", PRIMARY) if lane == "hw" else ("#E8F5EE", GREEN)
        _box(ax, x, y, w, h, text, fc, ec, fs=7.8)
    for i in range(len(steps) - 1):
        l0, l1 = steps[i][0], steps[i + 1][0]
        if l0 == l1:
            arrow(ax, (xs[i] + w + 0.02, lanes[l0]), (xs[i + 1] - 0.02, lanes[l0]), color=GREY, lw=1.1)
        elif lanes[l1] > lanes[l0]:
            arrow(ax, (xs[i] + w / 2 + 0.35, lanes[l0] + h / 2 + 0.02),
                  (xs[i + 1] + w / 2 - 0.35, lanes[l1] - h / 2 - 0.02), color=GREY, lw=1.1)
        else:
            arrow(ax, (xs[i] + w / 2 + 0.35, lanes[l0] - h / 2 - 0.02),
                  (xs[i + 1] + w / 2 - 0.35, lanes[l1] + h / 2 + 0.02), color=GREY, lw=1.1)
    ax.text(0.3, 4.45, "硬件（MMU / TLB）", ha="left", fontsize=9, color=PRIMARY)
    ax.text(0.3, 2.1, "软件（Hypervisor / Guest）", ha="left", fontsize=9, color=GREEN)
    ax.text(0.3, 0.25, "全过程对 Guest 透明：Guest 只看到自己的访存指令重试了一次", fontsize=8.3, color="#555555")
    ax.set_title("走一遍：一次 stage-2 缺页，硬件与软件各做什么", fontsize=10)
    return save(fig, "3.23", "stage2-fault", output_dir)


MCA_FLOW = dot_graph(
    flow_nodes([
        ("mca", "MCA 寄存器组\nMCi_STATUS / ADDR / MISC\n记错误类型、地址、附加信息", "start"),
        ("ce", "判为 CE：纠正并计数"),
        ("cmci", "触发 CMCI 中断\nOS 统计 / 预警", "end"),
        ("ue", "判为 UE：不可纠正"),
        ("mce", "触发 MCE 异常\n隔离页 / 复位", "end"),
    ]),
    [
        ("mca", "ce", "可纠正"),
        ("ce", "cmci"),
        ("mca", "ue", "不可纠正"),
        ("ue", "mce", "严重时不可恢复"),
    ],
    rankdir="LR",
    graph_attrs={"nodesep": "0.3", "ranksep": "0.45"},
    node_attrs={"fontsize": "9.5", "margin": "0.1,0.05"},
    edge_attrs={"fontsize": "8.5", "color": "#555555"},
)


def _mca_flow(output_dir: Path | None) -> Path:
    """3.2 x86 MCA/MCE：CE 走 CMCI 计数，UE 走 MCE 异常。"""
    return save_dot(MCA_FLOW, "3.23", "mca-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(RAS, "3.23", "ras-path", output_dir),
        save_dot(TRUSTZONE, "3.23", "trustzone", output_dir),
        save_dot(VIRT, "3.23", "virtualization", output_dir),
        _fault_sources(output_dir),
        _fit_mtbf(output_dir),
        _hamming_ecc(output_dir),
        _tmr_lockstep(output_dir),
        _ras_firmware_first(output_dir),
        _mca_flow(output_dir),
        _watchdog_window(output_dir),
        _reset_recovery(output_dir),
        _trustzone_a_switch(output_dir),
        _trustzone_m(output_dir),
        _tlb_vmid(output_dir),
        _smmu_path(output_dir),
        _stage2_fault(output_dir),
    ]
