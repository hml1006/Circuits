"""6.2.1 DRAM 底层原理：1T1C 单元与保持时间/刷新。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib
from primitives import ORANGE, panel_grid, save, timing

CHAPTERS = ["6.2.1"]


def _cell_and_refresh(output_dir: Path | None) -> Path:
    """左：1T1C 单元结构；右：电荷泄漏与周期刷新。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5))

    # (a) 1T1C 示意
    ax1.set_xlim(0, 6)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.set_title("1T1C：一个存取晶体管 + 一个存储电容")

    ax1.plot([0.4, 1.6], [4.3, 4.3], color=PRIMARY, lw=2.0)
    ax1.text(0.35, 4.3, "WL", ha="right", va="center", fontsize=9, color=PRIMARY)
    ax1.plot([1.6, 1.6], [3.95, 4.65], color=PRIMARY, lw=3.0)
    ax1.plot([1.85, 1.85], [3.75, 4.85], color=OKABE_ITO["grey"], lw=2.0)
    ax1.plot([1.85, 2.55], [4.65, 4.65], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([1.85, 2.55], [3.95, 3.95], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([2.55, 2.55], [0.9, 3.95], color=OKABE_ITO["sky_blue"], lw=2.0)
    ax1.text(2.55, 0.72, "BL", ha="center", fontsize=9, color=OKABE_ITO["sky_blue"])

    ax1.plot([2.55, 4.35], [4.65, 4.65], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([4.35, 4.35], [4.65, 2.9], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([3.85, 4.85], [2.9, 2.9], color=SECONDARY, lw=3.0)
    ax1.plot([3.85, 4.85], [2.6, 2.6], color=SECONDARY, lw=3.0)
    ax1.plot([4.35, 4.35], [2.6, 1.9], color=OKABE_ITO["grey"], lw=1.4)
    ax1.plot([4.0, 4.7], [1.9, 1.9], color=OKABE_ITO["grey"], lw=2.0)
    ax1.plot([4.1, 4.6], [1.75, 1.75], color=OKABE_ITO["grey"], lw=1.6)
    ax1.plot([4.2, 4.5], [1.6, 1.6], color=OKABE_ITO["grey"], lw=1.2)

    ax1.text(2.15, 3.3, "存取\n晶体管", ha="center", fontsize=8.5)
    ax1.text(5.05, 2.75, "C$_s$", ha="left", va="center", fontsize=10, color=SECONDARY)
    ax1.text(4.35, 1.35, "GND", ha="center", fontsize=8, color=OKABE_ITO["grey"])
    ax1.text(0.4, 1.0, "WL 选中 → 电容与 BL 连通\n读后必须回写（破坏性读出）",
             ha="left", fontsize=8.5)

    # (b) 保持时间与刷新
    tau = 30.0
    t = np.linspace(0, 200, 3000)
    v64 = np.exp(-np.mod(t, 64.0) / tau)
    ax2.plot(t, v64, color=PRIMARY, lw=1.8, label="每 64 ms 刷新")
    v32 = np.exp(-np.mod(t, 32.0) / tau)
    ax2.plot(t, v32, color=ACCENT, lw=1.2, alpha=0.8, label="每 32 ms 刷新（高温/ DDR5）")
    ax2.axhline(0.5, color=SECONDARY, ls="--", lw=1.0)
    ax2.text(2, 0.53, "判决门限", color=SECONDARY, fontsize=8.5)
    ax2.annotate("", xy=(64, 1.0), xytext=(0, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=OKABE_ITO["grey"], lw=1.0))
    ax2.text(32, 1.04, "tREFI", ha="center", fontsize=9, color=OKABE_ITO["grey"])
    ax2.set_xlim(0, 200)
    ax2.set_ylim(0, 1.15)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电容电压（归一化）")
    ax2.set_title("电荷泄漏与刷新：漏到门限前必须补回")
    ax2.legend(loc="lower left", fontsize=8)
    ax2.grid(True, ls="--")

    fig.tight_layout()
    return save_svg(fig, "6.2.1", "6-2-1-cell-refresh", output_dir)


def _charge_sharing_calc(output_dir: Path | None) -> Path:
    """算例配图：电荷共享前后位线电压，以及感测放大前后压差对比。

    取值依据正文算例：Cs=25 fF@1.0 V，CBL=250 fF@0.5 V；
    共享后存 1 为 0.545 V、存 0 为 0.455 V，压差约 90 mV；感测后满摆幅 0/1 V。
    """
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)

    # (a) 共享前后电压
    labels = ["共享前\n$C_s$=25 fF", "共享前\n$C_{BL}$=250 fF", "共享后\n存 1", "共享后\n存 0"]
    vals = [1.0, 0.5, 0.545, 0.455]
    colors = [SECONDARY, PRIMARY, SECONDARY, PRIMARY]
    x = np.arange(4)
    ax1.bar(x, vals, width=0.58, color=colors, alpha=0.78)
    for xi, v in zip(x, vals):
        ax1.text(xi, v + 0.025, "%.3f V" % v if v not in (1.0, 0.5) else "%.1f V" % v,
                 ha="center", va="bottom", fontsize=8.5)
    ax1.axhline(0.5, color=OKABE_ITO["grey"], ls="--", lw=1.0)
    ax1.set_xlim(-1.55, 3.65)
    ax1.text(-1.5, 0.5, "预充 0.5 V", ha="left", va="bottom", fontsize=8, color="#555555")
    ax1.annotate("", xy=(2.5, 0.545), xytext=(2.5, 0.455),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(2.5, 0.72, "压差约 90 mV", ha="center", va="bottom", fontsize=8.5, color=ORANGE,
             bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
    ax1.text(1.5, 1.17, "$V=(25\\times1.0+250\\times0.5)/(25+250)=150/275\\approx0.545$ V",
             ha="center", va="bottom", fontsize=8.2)
    ax1.set_xticks(x, labels, fontsize=8.5)
    ax1.set_ylim(0, 1.38)
    ax1.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax1.set_ylabel("电压 (V)")
    ax1.set_title("电荷共享：小电容向大位线分电荷")
    ax1.grid(True, axis="y", ls="--")

    # (b) 感测放大前后压差
    cats = ["共享后位线", "感测放大后"]
    v0 = [0.455, 0.0]
    v1 = [0.545, 1.0]
    x2 = np.arange(2)
    w = 0.30
    ax2.bar(x2 - w / 2, v0, width=w, color=PRIMARY, alpha=0.82, label="存 0")
    ax2.bar(x2 + w / 2, v1, width=w, color=SECONDARY, alpha=0.82, label="存 1")
    for xi, v, ha in ((0 - w / 2, 0.455, "center"), (0 + w / 2, 0.545, "center"),
                      (1 - w / 2, 0.0, "center"), (1 + w / 2, 1.0, "center")):
        ax2.text(xi, v + 0.03, "%.3f V" % v if v not in (0.0, 1.0) else "%.1f V" % v,
                 ha=ha, va="bottom", fontsize=8.2)
    ax2.text(0, 1.13, "压差约 90 mV", ha="center", va="bottom", fontsize=8.8, color=ORANGE)
    ax2.text(1, 1.13, "压差 1.0 V（约 11 倍）", ha="center", va="bottom", fontsize=8.8, color=ACCENT)
    ax2.set_xticks(x2, cats, fontsize=9)
    ax2.set_ylim(0, 1.38)
    ax2.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("感测放大：把 90 mV 压差放大到满摆幅")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(True, axis="y", ls="--")

    return save(fig, "6.2.1", "dram-charge-sharing-calc", output_dir)


def _async_dram_timing(output_dir: Path | None) -> Path:
    """异步 DRAM 一次读的时序参数溯源（50 ns 档数据手册：tRCD=11、tRAC=50、tRAS=50、tRP=30、tRC=84、tPC=20 ns）。"""
    fig, (ax,) = panel_grid(1, width=9.4, height=4.4)
    rows = [
        {"name": "/RAS", "kind": "levels", "xlabel": "时间 (ns)",
         "levels": [(0, 54, 0), (54, 84, 1), (84, 90, 0)], "color": PRIMARY},
        {"name": "/CAS", "kind": "levels",
         "levels": [(0, 11, 1), (11, 22, 0), (22, 31, 1), (31, 42, 0), (42, 90, 1)], "color": ACCENT},
        {"name": "DQ", "kind": "levels",
         "levels": [(0, 50, 0), (50, 64, 1), (64, 90, 0)], "color": SECONDARY},
    ]
    timing(ax, rows, t_max=90)
    ax.set_ylim(-5.35, 0.65)
    ax.text(57, -2, "数据有效", ha="center", va="center", fontsize=8.2, color=SECONDARY)
    ax.text(25, -2, "高阻", ha="center", va="center", fontsize=8.2, color="#777777")
    ax.text(5.5, 0.28, "开行", ha="center", va="center", fontsize=8.2, color=PRIMARY)

    for xv in (0, 11, 31, 50, 54, 84):
        ax.plot([xv, xv], [-5.15, 0.38], ls=":", lw=0.7, color="#BBBBBB", zorder=0)

    def dim(x0, x1, y, text, color=OKABE_ITO["grey"]):
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="<->", color=color, lw=1.1))
        ax.text((x0 + x1) / 2, y + 0.14, text, ha="center", va="bottom", fontsize=8.4, color=color)

    dim(0, 11, -3.05, "tRCD = 11 ns")
    dim(11, 31, -3.05, "tPC = 20 ns（页模式）")
    dim(0, 50, -3.65, "tRAC = 50 ns（/RAS 低到数据有效）", color=SECONDARY)
    dim(0, 54, -4.25, "tRAS $\\geq$ 50 ns（图中 54 ns）")
    dim(54, 84, -4.25, "tRP = 30 ns")
    dim(0, 84, -4.85, "tRC = 84 ns（下一次开行最早时刻）", color=PRIMARY)

    ax.set_title("异步 DRAM 一次读（50 ns 档）：每个参数对应哪段物理操作")
    return save(fig, "6.2.1", "dram-async-timing", output_dir)


def _row_hammer(output_dir: Path | None) -> Path:
    """Row Hammer 机理与对策：反复激活行 N，邻行 N+/-1 漏电翻转；TRR 刷新邻居行。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9)

    # (a) 阵列示意
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0.2, 6.7)
    ax1.axis("off")
    row_names = ["行 N+1", "行 N（被反复激活）", "行 N-1"]
    ys = [4.8, 3.0, 1.2]
    for idx, (name, y) in enumerate(zip(row_names, ys)):
        for c in range(5):
            x0 = 2.8 + c * 1.35
            if idx == 1:
                fc, ec = "#FDE9D9", ORANGE
            else:
                fc, ec = "#EAF2F8", PRIMARY
            ax1.add_patch(Rectangle((x0, y), 1.1, 0.8, facecolor=fc, edgecolor=ec, lw=1.1))
            ax1.text(x0 + 0.55, y + 0.4, "1", ha="center", va="center", fontsize=9)
        ax1.text(2.65, y + 0.4, name, ha="right", va="center", fontsize=8.6,
                 color=ORANGE if idx == 1 else PRIMARY)
    # 翻转的邻行单元
    ax1.add_patch(Rectangle((5.5, 4.8), 1.1, 0.8, facecolor="#FADBD8", edgecolor=SECONDARY, lw=1.8))
    ax1.text(6.05, 5.2, "0", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax1.text(6.05, 5.72, "翻转：1 $\\to$ 0", ha="center", va="bottom", fontsize=8.2, color=SECONDARY)
    ax1.add_patch(Rectangle((5.5, 1.2), 1.1, 0.8, facecolor="#FADBD8", edgecolor=SECONDARY, lw=1.8))
    ax1.text(6.05, 1.6, "0", ha="center", va="center", fontsize=9, color=SECONDARY)
    ax1.text(6.05, 1.05, "翻转：1 $\\to$ 0", ha="center", va="top", fontsize=8.2, color=SECONDARY)
    # 反复激活脉冲
    for i in range(4):
        x0 = 2.8 + i * 0.75
        ax1.plot([x0, x0, x0 + 0.38, x0 + 0.38], [3.98, 4.28, 4.28, 3.98], color=ORANGE, lw=1.0)
    ax1.text(6.35, 4.13, "反复 ACT/PRE", ha="left", va="center", fontsize=8.2, color=ORANGE)
    ax1.annotate("", xy=(6.05, 4.78), xytext=(6.05, 3.85),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax1.annotate("", xy=(6.05, 2.02), xytext=(6.05, 2.98),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax1.text(5.0, 6.42, "行 N 被反复打开，电场耦合让邻行漏电", ha="center", va="center", fontsize=8.6)
    ax1.set_title("(a) 阵列里的扰动路径")

    # (b) 邻行单元电压：有无 TRR 对比
    t = np.linspace(0, 100, 600)
    v_no = np.exp(-t / 55.0)
    v_trr = np.exp(-np.mod(t, 30.0) / 55.0)
    ax2.plot(t, v_no, color=SECONDARY, lw=1.8, label="无 TRR：持续衰减")
    ax2.plot(t, v_trr, color=ACCENT, lw=1.6, label="有 TRR：周期刷新邻居行")
    ax2.axhline(0.5, color=OKABE_ITO["grey"], ls="--", lw=1.0)
    ax2.text(1.5, 0.53, "判决门限", fontsize=8, color="#555555")
    cross = 55.0 * np.log(2)
    ax2.plot([cross], [0.5], "o", color=SECONDARY, ms=6)
    ax2.annotate("跌破门限即翻转", xy=(cross, 0.5), xytext=(cross + 6, 0.10),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 1.32)
    ax2.set_xlabel("时间（相对单位）")
    ax2.set_ylabel("邻行单元电压（归一化）")
    ax2.set_title("(b) 邻行漏电与 TRR 刷新")
    ax2.legend(loc="lower left", fontsize=8)
    ax2.grid(True, ls="--")
    ax2.text(98, 1.28, "对策：访问节流 + TRR + ECC（SEC-DED 纠单 bit、检双 bit）",
             ha="right", va="top", fontsize=7.6, color="#444444")

    return save(fig, "6.2.1", "dram-row-hammer", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _cell_and_refresh(output_dir),
        _charge_sharing_calc(output_dir),
        _async_dram_timing(output_dir),
        _row_hammer(output_dir),
    ]
