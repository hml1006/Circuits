"""4.53 芯片测试与硅后验证：CP/FT/SLT 流程与 bring-up 分层。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.53"]

DOT = r"""
digraph test {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.34;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#444444", penwidth=1.0, arrowsize=0.65];

  wafer [label="晶圆", fillcolor="#F2F2F2", color="#777777"];
  cp    [label="CP\n晶圆测试", fillcolor="#FFF4E0", color="#D55E00"];
  pkg   [label="封装", fillcolor="#F2F2F2", color="#777777"];
  ft    [label="FT\n成品测试", fillcolor="#FFF4E0", color="#D55E00"];
  slt   [label="SLT\n系统级测试", fillcolor="#E8F5EE", color="#009E73"];
  ship  [label="出货", fillcolor="#F2F2F2", color="#777777"];
  fa    [label="失效分析 FA\n电学定位 → 物理根因", fillcolor="#F5E6F0", color="#CC79A7"];
  fix   [label="设计 / 工艺 / 封装 / 测试改进", fillcolor="#F5E6F0", color="#CC79A7"];

  wafer -> cp -> pkg -> ft -> slt -> ship;
  cp -> fa [style=dashed, color="#D55E00", label="fail"];
  ft -> fa [style=dashed, color="#D55E00", label="fail"];
  slt -> fa [style=dashed, color="#D55E00", label="fail"];
  fa -> fix [style=dashed, color="#CC79A7"];
  fix -> cp [style=dashed, color="#CC79A7", constraint=false, label="回归"];
}
"""

STEPS = [
    ("① 断电检查：焊接、短路、上下拉", "#EAF2F8", PRIMARY),
    ("② 分路上电：电压、电流、复位", "#E3F0FA", PRIMARY),
    ("③ JTAG：TAP、IDCODE、BYPASS", "#EAF2F8", PRIMARY),
    ("④ 寄存器：默认值、读写掩码", "#FFF4E0", SECONDARY),
    ("⑤ 时钟：参考时钟、PLL lock", "#FFF4E0", SECONDARY),
    ("⑥ 接口：内部/外部回环", "#E8F5EE", ACCENT),
    ("⑦ 系统：并发、压力、低功耗", "#E8F5EE", ACCENT),
]


def _flow(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.53", "test-flow", output_dir)


def _ladder(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    for i, (label, fc, ec) in enumerate(STEPS):
        y = 0.75 + i * 0.95
        width = 5.6 + i * 0.38
        ax.add_patch(
            FancyBboxPatch(
                (0.55, y), width, 0.66, boxstyle="round,pad=0.02",
                facecolor=fc, edgecolor=ec, linewidth=1.2,
            )
        )
        ax.text(0.75, y + 0.33, label, va="center", fontsize=8.8, color="#333333")

    ax.add_patch(
        FancyArrowPatch((9.9, 0.75), (9.9, 7.05), arrowstyle="-|>", color="#777777",
                        linewidth=1.2, mutation_scale=11)
    )
    ax.text(10.12, 3.9, "越往上越接近真实系统", rotation=90, va="center",
            fontsize=8.5, color="#777777")

    ax.add_patch(
        Rectangle((0.42, 3.55), 7.9, 0.9, fill=False, edgecolor=SECONDARY,
                  linewidth=1.1, linestyle="--")
    )
    ax.text(8.55, 3.62, "失败即停\n不带病上跑", fontsize=8.2, color=SECONDARY, va="bottom")

    ax.text(0.45, 7.75, "硅后 Bring-up：一层一层点亮的阶梯", fontsize=11.5,
            fontweight="bold", color="#333333")
    ax.text(0.45, 0.25, "每层记录通过证据；电源与复位不正常时，不要先怀疑 die。",
            fontsize=8.5, color="#555555")

    return save_svg(fig, "4.53", "bringup-ladder", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.53）：数据图形、流程图与算例配图
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, dot_graph, flow_nodes, panel_grid, save


def _roles(output_dir: Path | None) -> Path:
    """四个角色分工：各自回答一个问题，共享数据但不能互相替代。"""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=10.0, height=4.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0.55, 6.5)
    ax.axis("off")

    roles = [
        ("制造测试", "问：有没有可检测的制造缺陷？\n特点：稳定、快速、可重复", "#EAF2F8", PRIMARY),
        ("硅后验证", "问：真实板上是否实现设计意图？\n特点：板级、固件、接口、余量", "#FFF4E0", SECONDARY),
        ("可靠性评价", "问：应力和时间下会不会退化？\n特点：抽样、加速、置信度", "#E8F5EE", ACCENT),
        ("失效分析 FA", "问：电学签名对应什么物理根因？\n特点：无损优先、证据链", "#F5E6F0", PURPLE),
    ]
    centers = [1.35, 3.75, 6.15, 8.55]
    for (title, desc, fc, ec), cx in zip(roles, centers):
        ax.add_patch(
            FancyBboxPatch(
                (cx - 1.07, 3.75), 2.14, 1.7, boxstyle="round,pad=0.03",
                facecolor=fc, edgecolor=ec, linewidth=1.2,
            )
        )
        ax.text(cx, 5.18, title, ha="center", va="center", fontsize=10.5, fontweight="bold", color=ec)
        ax.text(cx, 4.35, desc, ha="center", va="center", fontsize=8.2, color="#333333", linespacing=1.5)
        ax.add_patch(
            FancyArrowPatch((cx, 3.75), (cx, 2.95), arrowstyle="<->", mutation_scale=10, color=GREY, linewidth=1.0)
        )

    ax.add_patch(
        FancyBboxPatch(
            (0.25, 2.35), 9.5, 0.58, boxstyle="round,pad=0.02",
            facecolor="#F2F2F2", edgecolor="#777777", linewidth=1.0,
        )
    )
    ax.text(
        5.0, 2.64,
        "共享数据：CP/FT/SLT 结果、应力条件、复测记录、FA 证据（同一器件身份串联）",
        ha="center", va="center", fontsize=9, color="#333333",
    )

    ax.add_patch(
        FancyBboxPatch(
            (0.25, 0.85), 4.85, 0.9, boxstyle="round,pad=0.02",
            facecolor="#FFFFFF", edgecolor=SECONDARY, linewidth=1.1, linestyle="--",
        )
    )
    ax.text(
        2.675, 1.3,
        "提醒：任一通过 $\\neq$ 全生命周期正确\nATE 全过不证明系统无缺陷；首片正常不证明批量良率",
        ha="center", va="center", fontsize=8.4, color="#333333", linespacing=1.5,
    )
    ax.add_patch(
        FancyBboxPatch(
            (5.45, 0.85), 4.3, 0.9, boxstyle="round,pad=0.02",
            facecolor="#F5E6F0", edgecolor=PURPLE, linewidth=1.1,
        )
    )
    ax.text(
        7.6, 1.3,
        "FA 结论反馈 $\\to$ 设计 / 工艺 / 封装 / 测试改进\n改进后再回到测试与验证，形成闭环",
        ha="center", va="center", fontsize=8.4, color="#333333", linespacing=1.5,
    )
    ax.add_patch(
        FancyArrowPatch((8.55, 2.35), (8.55, 1.75), arrowstyle="-|>", mutation_scale=10, color=PURPLE, linewidth=1.1)
    )
    ax.text(8.68, 2.05, "FA 结论", fontsize=8, color=PURPLE, va="center")
    ax.add_patch(
        FancyArrowPatch((6.0, 1.75), (6.0, 2.35), arrowstyle="-|>", mutation_scale=10, color=ACCENT,
                        linewidth=1.1, linestyle="--")
    )
    ax.text(6.13, 2.05, "回归验证", fontsize=8, color=ACCENT, va="center")
    ax.text(0.25, 6.25, "四个角色各回答一个问题：共享同一批数据，但不能互相替代", fontsize=12,
            fontweight="bold", color="#333333")
    return save(fig, "4.53", "test-roles", output_dir)


def _cost(output_dir: Path | None) -> Path:
    """成本公式逐项示例。

    示例取值：R_cell=0.5 元/s，C_consumable=0.02 元，C_dev=5 万元，C_retest=0.01 元。
    改善前：t_test+t_index=2.2 s，N_eff=16，N_unit=50 万颗 -> 合计约 0.20 元/颗。
    改善后：t_test+t_index=1.1 s，N_eff=64，N_unit=100 万颗 -> 合计约 0.09 元/颗。
    """
    import numpy as np

    fig, (ax,) = panel_grid(1, width=8.4, height=3.8)
    labels = [
        "测试时间项\n$(t_{test}+t_{index})R_{cell}/N_{eff}$",
        "耗材\n$C_{consumable}$",
        "开发摊销\n$C_{development}/N_{unit}$",
        "复测\n$C_{retest}$",
    ]
    before = [0.06875, 0.02, 0.10, 0.01]
    after = [0.00859375, 0.02, 0.05, 0.01]
    y = np.arange(len(labels))
    h = 0.34
    ax.barh(y - h / 2, before, height=h, color=SECONDARY, alpha=0.85, label="改善前：约 0.20 元/颗")
    ax.barh(y + h / 2, after, height=h, color=PRIMARY, alpha=0.85, label="改善后：约 0.09 元/颗")
    for yi, (b, a) in enumerate(zip(before, after)):
        ax.text(b + 0.002, yi - h / 2, f"{b:.3f}", va="center", fontsize=8, color="#333333")
        ax.text(a + 0.002, yi + h / 2, f"{a:.3f}", va="center", fontsize=8, color="#333333")
    ax.set_yticks(y, labels, fontsize=8.6)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.14)
    ax.set_xlabel("单颗成本（元）")
    ax.grid(True, axis="x", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("单颗测试成本：四项相加，先压最重的那一项", fontsize=10.5)
    return save(fig, "4.53", "test-cost", output_dir)


def _binning(output_dir: Path | None) -> Path:
    """Binning 分档图：频率 x 功耗的阶梯限值。"""
    from matplotlib.patches import Polygon, Rectangle

    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    ax.set_xlim(800, 1920)
    ax.set_ylim(0.15, 2.65)

    ax.add_patch(
        Rectangle((800, 0.4), 200, 2.25, facecolor="#F4CCCC", edgecolor=SECONDARY,
                  hatch="//", linewidth=0.8, alpha=0.55)
    )
    ax.text(900, 1.55, "不合格\n频率 < 1000 MHz", ha="center", va="center", fontsize=8.5, color="#7A2E0E")

    bins = [
        (1600, 300, 0.4, 0.8, "#E8F5EE", ACCENT, "Bin1 最高等级\n$f \\geq 1600$ MHz\n$P \\leq 1.2$ W"),
        (1300, 300, 0.4, 1.2, "#EAF2F8", PRIMARY, "Bin2 标准档\n$f \\geq 1300$ MHz\n$P \\leq 1.6$ W"),
        (1000, 300, 0.4, 1.6, "#FFF4E0", SECONDARY, "Bin3 基础档\n$f \\geq 1000$ MHz\n$P \\leq 2.0$ W"),
    ]
    for x, w, y0, h, fc, ec, txt in bins:
        ax.add_patch(Rectangle((x, y0), w, h, facecolor=fc, edgecolor=ec, linewidth=1.3))
        ax.text(x + w / 2, y0 + h / 2, txt, ha="center", va="center", fontsize=8.3,
                color="#333333", linespacing=1.35)

    xs = [1000, 1300, 1300, 1600, 1600, 1900, 1900, 1000]
    ys = [2.0, 2.0, 1.6, 1.6, 1.2, 1.2, 2.6, 2.6]
    ax.add_patch(
        Polygon(list(zip(xs, ys)), closed=True, facecolor="#F4CCCC", edgecolor=SECONDARY,
                hatch="//", linewidth=0.8, alpha=0.55)
    )
    ax.plot([1000, 1300, 1300, 1600, 1600, 1900], [2.0, 2.0, 1.6, 1.6, 1.2, 1.2],
            color=SECONDARY, linewidth=2.0)
    ax.text(1450, 2.25, "不合格：功耗超过该档上限", ha="center", va="center", fontsize=8.6, color="#7A2E0E")
    ax.set_xlabel("最高工作频率 (MHz)")
    ax.set_ylabel("功耗 (W)")
    ax.set_xticks([900, 1000, 1150, 1300, 1450, 1600, 1750, 1900])
    ax.set_yticks([0.5, 1.0, 1.5, 2.0, 2.5])
    ax.grid(True, ls="--", alpha=0.5)
    ax.set_title("Binning：按频率与功耗把合格品分档，每档独立限值与追溯", fontsize=10.5)
    ax.text(800, 0.24, "安全关键参数不合格不能改名放行；分档看分布尾部，不能只看平均性能。",
            fontsize=8.2, color="#555555")
    return save(fig, "4.53", "binning-map", output_dir)


def _shmoo(output_dir: Path | None) -> Path:
    """Shmoo 网格：电压 x 频率。

    首败边界取 f_max = 250 + 400*(V - 0.7) MHz；1.1 V/250 MHz 设为异常孤岛，
    1.2 V/150 MHz 与 0.8 V/200 MHz 设为随机接触坏点。
    """
    import numpy as np
    from matplotlib.colors import ListedColormap
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, (ax,) = panel_grid(1, width=7.6, height=4.6)
    freqs = [150, 200, 250, 300, 350, 400, 450, 500]
    volts = [0.7, 0.8, 0.9, 1.0, 1.1, 1.2]
    grid = np.zeros((len(volts), len(freqs)))
    for i, v in enumerate(volts):
        fmax = 250 + 400 * (v - 0.7)
        for j, f in enumerate(freqs):
            grid[i, j] = 1 if f <= fmax else 0
    grid[4, 2] = 0  # 1.1 V, 250 MHz 异常孤岛
    grid[5, 0] = 0  # 1.2 V, 150 MHz 随机接触坏点
    grid[1, 1] = 0  # 0.8 V, 200 MHz 随机接触坏点

    cmap = ListedColormap(["#F4CCCC", "#D9EAD3"])
    ax.imshow(grid, origin="lower", aspect="auto", cmap=cmap, extent=[125, 525, 0.65, 1.25],
              interpolation="nearest")
    ax.set_xticks(freqs)
    ax.set_yticks(volts)
    ax.set_xticks(np.arange(125, 526, 50), minor=True)
    ax.set_yticks(np.arange(0.65, 1.26, 0.05), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.4)
    ax.tick_params(which="minor", length=0)
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("电压 (V)")

    bx = [275, 275, 325, 325, 375, 375, 425, 425, 475, 475]
    by = [0.65, 0.85, 0.85, 0.95, 0.95, 1.05, 1.05, 1.15, 1.15, 1.25]
    ax.plot(bx, by, color=SECONDARY, linewidth=2.0, linestyle="--")
    ax.text(340, 1.21, "首败边界", color=SECONDARY, fontsize=8.5, ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.0))

    ax.plot([300], [1.0], marker="o", color="#000000", ms=8, mec="white", mew=1.2)
    ax.annotate("", xy=(375, 1.0), xytext=(300, 1.0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(337, 1.035, "频率余量", color=PRIMARY, fontsize=7.8, ha="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.8))
    ax.annotate("", xy=(300, 1.20), xytext=(300, 1.0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax.text(285, 1.10, "电压余量", color=PRIMARY, fontsize=7.8, ha="right", va="center", rotation=90,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.8))

    ax.plot([250], [1.1], marker="s", color=PURPLE, ms=8, mec="white", mew=1.2)
    ax.plot([150, 200], [1.2, 0.8], marker="x", color=PRIMARY, ms=8, mew=2.0, ls="none")

    handles = [
        Patch(facecolor="#D9EAD3", edgecolor="#999999", label="PASS"),
        Patch(facecolor="#F4CCCC", edgecolor="#999999", label="FAIL"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#000000", markersize=8,
               label="基准工作点 (1.0 V, 300 MHz)"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=PURPLE, markersize=8,
               label="异常孤岛 (1.1 V, 250 MHz)"),
        Line2D([0], [0], marker="x", color=PRIMARY, lw=0, markersize=8, mew=2, label="随机接触坏点"),
        Line2D([0], [0], color=SECONDARY, lw=2, ls="--", label="首败边界"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3,
              frameon=False, fontsize=8.0)
    ax.set_title("Shmoo 图：电压-频率网格上的 PASS/FAIL 与余量方向", fontsize=10.5)
    return save(fig, "4.53", "shmoo-map", output_dir)


def _bathtub(output_dir: Path | None) -> Path:
    """浴盆曲线（示意）：早期失效、随机失效、损耗期三段。"""
    import numpy as np

    fig, (ax,) = panel_grid(1, width=7.8, height=4.0)
    t = np.logspace(-1, 2, 700)
    early = 1.2 / (1 + 25 * t) ** 0.85
    rand = 0.075
    wear = 0.0008 * np.exp((t - 20) / 12.0)
    lam = early + rand + wear
    ax.semilogx(t, lam, color=PRIMARY, lw=2.2)
    ax.set_yscale("log")
    ax.set_xlim(0.1, 100)
    ax.set_ylim(0.008, 1.5)
    ax.axvspan(0.1, 2, color="#FFF4E0", alpha=0.65)
    ax.axvspan(2, 20, color="#E8F5EE", alpha=0.65)
    ax.axvspan(20, 100, color="#F5E6F0", alpha=0.55)
    for xv in (2, 20):
        ax.axvline(xv, color=GREY, ls="--", lw=1.0)
    ax.text(0.45, 1.05, "早期失效\nBurn-in 筛选", ha="center", va="top", fontsize=8.6, color="#8A5A00")
    ax.text(6.3, 1.05, "随机失效\nHTOL 抽样评估", ha="center", va="top", fontsize=8.6, color="#006B4F")
    ax.text(45, 1.05, "损耗期\nHTOL 外推寿命", ha="center", va="top", fontsize=8.6, color="#8A3D6E")
    ax.annotate("失效率曲线（示意）", xy=(4.0, 0.09), xytext=(3.5, 0.28), fontsize=8.3, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(
        0.13, 0.012,
        "ESD / LU：瞬时过应力，测损伤阈值，不落在时间轴上；\nBurn-in 不能把应力时间直接换算成通用寿命。",
        fontsize=8.0, color="#444444", va="bottom",
        bbox=dict(facecolor="white", edgecolor="#BBBBBB", alpha=0.9, pad=3),
    )
    ax.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax.set_yticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    ax.minorticks_off()
    ax.set_xlabel("时间（对数刻度，示意）")
    ax.set_ylabel("失效率（对数刻度，示意）")
    ax.grid(True, ls="--", alpha=0.6)
    ax.set_title("浴盆曲线：三类失效区段对应不同可靠性试验", fontsize=10.5)
    return save(fig, "4.53", "reliability-bathtub", output_dir)


def _jtag(output_dir: Path | None) -> Path:
    """走一遍：首片 JTAG 无响应的五步排查与返修前后电压/电流。"""
    import numpy as np
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9, width_ratios=[1.15, 1.0])
    ax1.set_xlim(0, 5.2)
    ax1.set_ylim(0.2, 6.3)
    ax1.axis("off")

    steps = [
        ("P01 记录身份\nlot、die、板卡、固件、程序版本", "#EAF2F8", PRIMARY),
        ("P02 断电检查\n焊接方向、电源对地短路、TCK/TMS 上下拉（无异常）", "#EAF2F8", PRIMARY),
        ("P03 分路上电\n1.8 V 域只有 0.2 V，电流却接近限流 -> 短路或过载", "#FFF4E0", SECONDARY),
        ("P04 定位电源域\n万用表 + 热像找发热点 -> BGA 下去耦电容桥连；返修", "#F5E6F0", PURPLE),
        ("P05 重走链路\n复位释放、TCK 有波形 -> 读出正确 IDCODE", "#E8F5EE", ACCENT),
    ]
    y_top = 5.75
    box_h = 0.82
    gap = 0.25
    for i, (txt, fc, ec) in enumerate(steps):
        y = y_top - i * (box_h + gap) - box_h
        ax1.add_patch(
            FancyBboxPatch((0.15, y), 4.85, box_h, boxstyle="round,pad=0.02",
                           facecolor=fc, edgecolor=ec, linewidth=1.1)
        )
        ax1.text(0.3, y + box_h / 2, txt, va="center", ha="left", fontsize=8.3,
                 color="#333333", linespacing=1.4)
        if i < len(steps) - 1:
            ax1.add_patch(
                FancyArrowPatch((2.57, y), (2.57, y - gap + 0.02), arrowstyle="-|>",
                                mutation_scale=10, color=GREY, linewidth=1.1)
            )
    ax1.set_title("首片不上电：按 P01-P05 排查，不先换芯片", fontsize=10.2)

    t = np.linspace(0, 10, 600)
    v = np.where(t < 4.0, 0.2 * (1 - np.exp(-t / 0.5)),
                 np.where(t < 4.8, 0.0, 1.8 * (1 - np.exp(-(t - 4.8) / 0.6))))
    cur = np.where(t < 4.0, 500 * (1 - np.exp(-t / 0.4)),
                   np.where(t < 4.8, 0.0, 60 * (1 - np.exp(-(t - 4.8) / 0.4))))
    ax2.plot(t, v, color=PRIMARY, lw=1.9, label="1.8 V 域电压")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 2.1)
    ax2.set_xlabel("时间（s，示意）")
    ax2.set_ylabel("电压 (V)", color=PRIMARY)
    ax2.tick_params(axis="y", colors=PRIMARY)
    ax2.grid(True, ls="--", alpha=0.5)

    ax3 = ax2.twinx()
    ax3.plot(t, cur, color=SECONDARY, lw=1.7, ls="--", label="电流")
    ax3.set_ylim(0, 560)
    ax3.set_ylabel("电流 (mA)", color=SECONDARY)
    ax3.tick_params(axis="y", colors=SECONDARY)

    ax2.axvline(4.8, color=GREY, ls=":", lw=1.2)
    ax2.text(4.9, 1.98, "返修去耦电容", fontsize=7.8, color="#555555", va="top")
    ax2.annotate("只有 0.2 V", xy=(2.5, 0.2), xytext=(1.1, 0.65), fontsize=8.0, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax3.annotate("电流逼近限流 500 mA", xy=(2.5, 500), xytext=(0.4, 400), fontsize=8.0, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("返修后 1.8 V 正常\nJTAG 读到 IDCODE", xy=(8.0, 1.8), xytext=(5.2, 1.15),
                 fontsize=8.0, color=ACCENT,
                 arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.set_title("返修前后：电压与电流先说话", fontsize=10.2)
    lines = ax2.get_lines() + ax3.get_lines()
    labels = [line.get_label() for line in lines]
    ax2.legend(lines, labels, loc="upper left", frameon=False, fontsize=7.6)
    return save(fig, "4.53", "jtag-bringup", output_dir)


def _triage(output_dir: Path | None) -> Path:
    """故障分诊流程：把 ASCII 流程图改成正式流程图并标出分流出口。"""
    nodes = flow_nodes([
        ("stop", "安全停机并保存现场", "start"),
        ("repro", "固定版本与环境\n确认能否复现", "box"),
        ("dec", "能否复现？", "decision"),
        ("classify", "按层级分类\n供电/复位 -> JTAG/寄存器 -> 时钟 -> 接口 -> 功能/性能", "box"),
        ("min", "最小用例 + 单变量实验\ngolden 样品/板卡交叉替换", "box"),
        ("diag", "必要时 shmoo、scan/MBIST 诊断\nCP/FT 数据相关", "box"),
        ("hyp", "形成可检验假设", "box"),
        ("fa", "无损优先 -> 破坏性 FA\n破坏性需样品与证据评审", "box"),
        ("root", "根因验证\n能解释失效签名或经对照样品验证", "box"),
        ("fix", "纠正与预防\n临时遏制、受影响批次、设计/工艺/封装/测试修改、回归", "end"),
    ])
    nodes.extend([
        ("norepro", "不可复现 != 没问题\n记录首败时间/温度/电压/软件事件\n加触发器、计数器、快照",
         {"fillcolor": "#FFF4E0", "color": SECONDARY, "style": "rounded,filled,dashed"}),
        ("cross", "交叉替换看故障跟谁走\n芯片随板走 / 故障随芯片走 / 特定组合",
         {"fillcolor": "#F5F5F5", "color": GREY, "style": "rounded,filled,dashed"}),
        ("cand", "诊断候选 != 物理根因\n需解释签名或经对照验证",
         {"fillcolor": "#F5E6F0", "color": PURPLE, "style": "rounded,filled,dashed"}),
    ])
    edges = [
        ("stop", "repro"),
        ("repro", "dec"),
        ("dec", "classify", "能", {"color": ACCENT}),
        ("dec", "norepro", "不能", {"color": SECONDARY, "style": "dashed"}),
        ("classify", "min"),
        ("min", "diag"),
        ("diag", "hyp"),
        ("hyp", "fa"),
        ("fa", "root"),
        ("root", "fix"),
        ("fix", "classify", "回归验证", {"color": ACCENT, "style": "dashed", "constraint": "false"}),
        ("cross", "min", "", {"style": "dotted", "dir": "none", "color": GREY}),
        ("cand", "root", "", {"style": "dotted", "dir": "none", "color": PURPLE}),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="TB",
        graph_attrs={"nodesep": "0.32", "ranksep": "0.34"},
        node_attrs={"fontsize": 9.5, "margin": "0.10,0.05"},
        edge_attrs={"fontsize": 8.5},
    )
    return save_dot(dot, "4.53", "triage-flow", output_dir)


def _fa_funnel(output_dir: Path | None) -> Path:
    """FA 闭环漏斗：候选逐步收窄，第 5 步才是根因验证。"""
    from matplotlib.patches import Polygon

    fig, (ax,) = panel_grid(1, width=9.6, height=4.8)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0.3, 6.7)
    ax.axis("off")
    stages = [
        ("1 电学定位", "#EAF2F8", PRIMARY, "scan log / MBIST 位图 / 误码位置\n寄存器快照 -> 缩小候选范围"),
        ("2 无损检查", "#E3F0FA", SKY, "外观、X 射线、声学扫描\n热/发光 -> 先保护证据"),
        ("3 进一步定位", "#E8F5EE", ACCENT, "曲线追踪、热成像\n光子发射、激光扫描"),
        ("4 破坏性分析", "#FFF4E0", SECONDARY, "开封、去层、切片、FIB\n需评审并保留对照样品"),
        ("5 根因验证", "#F5E6F0", PURPLE, "裂纹/桥接/异常必须解释\n失效签名或经对照验证"),
        ("6 纠正与预防", "#E8F5EE", ACCENT, "临时遏制、受影响批次\n设计/工艺/封装/测试修改与回归"),
    ]
    widths_top = [5.6, 5.0, 4.4, 3.8, 3.2, 2.6]
    widths_bot = [5.0, 4.4, 3.8, 3.2, 2.6, 2.2]
    y_top = 5.85
    row_h = 0.84
    cx = 2.9
    for i, ((name, fc, ec, note), wt, wb) in enumerate(zip(stages, widths_top, widths_bot)):
        yt = y_top - i * row_h
        yb = yt - row_h
        ax.add_patch(
            Polygon(
                [(cx - wt / 2, yt), (cx + wt / 2, yt), (cx + wb / 2, yb), (cx - wb / 2, yb)],
                closed=True, facecolor=fc, edgecolor="white", linewidth=1.8,
            )
        )
        ax.text(cx, (yt + yb) / 2, name, ha="center", va="center", fontsize=8.8,
                color="#333333", fontweight="bold")
        ax.text(5.95, (yt + yb) / 2, note, ha="left", va="center", fontsize=8.1,
                color="#333333", linespacing=1.45)
    y_bound = y_top - 4 * row_h
    ax.plot([0.1, 5.7], [y_bound, y_bound], ls="--", color=SECONDARY, lw=1.4)
    ax.text(5.95, y_bound, "分界：候选 $\\neq$ 根因", color=SECONDARY, fontsize=8.2, va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
    ax.text(0.15, 6.45, "失效定位与 FA 闭环：从电学签名走到经验证的物理根因", fontsize=11.5,
            fontweight="bold", color="#333333")
    ax.text(0.15, 6.15, "前四步产出的是候选与证据；只有第 5 步能解释失效签名并通过对照验证，才升级为根因。",
            fontsize=8.5, color="#555555")
    return save(fig, "4.53", "fa-funnel", output_dir)


def _wafer_maps(output_dir: Path | None) -> Path:
    """晶圆图典型缺陷图案：边缘环状、中心簇、条带、局部簇。"""
    import numpy as np
    from matplotlib.patches import Circle, Rectangle

    fig, axes = panel_grid(4, ncols=2, width=4.3, height=3.4)
    n = 11
    step = 0.165
    pos = (np.arange(n) - (n - 1) / 2) * step
    cell = 0.145

    def pattern(kind: str, x: float, y: float) -> bool:
        r = float(np.hypot(x, y))
        if kind == "ring":
            return 0.78 <= r <= 0.98
        if kind == "center":
            return r <= 0.36
        if kind == "stripe":
            return abs(x - 0.33) < 0.12 or abs(x + 0.33) < 0.12
        if kind == "cluster":
            return float(np.hypot(x - 0.30, y - 0.25)) <= 0.30
        return False

    specs = [
        ("ring", "边缘环状", "可能原因：边缘温度、刻蚀或涂胶不均"),
        ("center", "中心簇", "可能原因：中心温度、气流或旋涂不均"),
        ("stripe", "条带", "可能原因：步进曝光条带、CMP 方向或扫描异常"),
        ("cluster", "局部簇", "可能原因：局部颗粒、划伤或探针污染"),
    ]
    for ax, (kind, title, cause) in zip(axes, specs):
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.45, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Circle((0, 0), 1.03, facecolor="#FBFBFB", edgecolor="#555555", lw=1.2))
        for yy in pos:
            for xx in pos:
                if xx * xx + yy * yy <= 0.99**2:
                    fail = pattern(kind, xx, yy)
                    ax.add_patch(
                        Rectangle(
                            (xx - cell / 2, yy - cell / 2), cell, cell,
                            facecolor="#D55E00" if fail else "#CFE2F3",
                            edgecolor="white", lw=0.5, alpha=0.85 if fail else 0.95,
                        )
                    )
        ax.set_title(title, fontsize=10.0, color="#333333", pad=4)
        ax.text(0, -1.34, cause, ha="center", va="center", fontsize=8.0, color="#444444")
    fig.suptitle("晶圆图缺陷图案：形状指向工艺原因（每个小格 = 一颗 die）", fontsize=11.2,
                 fontweight="bold", color="#333333")
    return save(fig, "4.53", "wafer-map", output_dir)


def _spc(output_dir: Path | None) -> Path:
    """SPC 控制图：控制限与规格限两套线（示例参数值单位 mV）。"""
    import numpy as np

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6)
    x = np.arange(1, 21)
    y1 = np.array([1007.8, 1008.6, 1009.5, 1010.4, 1008.9, 1009.8, 1010.6, 1008.2, 1007.6, 1009.1,
                   1010.3, 1008.4, 1009.9, 1010.7, 1008.0, 1007.9, 1009.3, 1010.1, 1008.7, 1009.6])
    y2 = np.array([1000.2, 999.4, 1000.8, 999.1, 1000.5, 1001.0, 999.7, 1000.3, 998.9, 1000.6,
                   1000.1, 1006.5, 999.8, 1000.4, 999.6, 1001.1, 999.9, 1000.7, 999.5, 1000.2])
    panels = [
        (ax1, y1, 1012.5, 1003.5, 1010.0, 990.0, "受控但超规格（均值偏移）"),
        (ax2, y2, 1004.5, 995.5, 1010.0, 990.0, "超控制限但合格（特殊原因点）"),
    ]
    for ax, y, ucl, lcl, usl, lsl, title in panels:
        ax.plot(x, y, "-o", color=PRIMARY, lw=1.2, ms=4)
        ax.axhline(ucl, color=SECONDARY, ls="--", lw=1.2)
        ax.axhline(lcl, color=SECONDARY, ls="--", lw=1.2)
        ax.axhline(usl, color=ORANGE, ls=":", lw=1.4)
        ax.axhline(lsl, color=ORANGE, ls=":", lw=1.4)
        ax.text(20.6, ucl, "UCL", fontsize=7.5, color=SECONDARY, va="center")
        ax.text(20.6, lcl, "LCL", fontsize=7.5, color=SECONDARY, va="center")
        ax.text(20.6, usl, "USL", fontsize=7.5, color=ORANGE, va="center")
        ax.text(20.6, lsl, "LSL", fontsize=7.5, color=ORANGE, va="center")
        ax.set_xlim(0.5, 22.5)
        ax.set_ylim(988, 1016)
        ax.set_xlabel("样本序号")
        ax.set_ylabel("参数值 (mV)")
        ax.grid(True, ls="--", alpha=0.5)
        ax.set_title(title, fontsize=9.8)
    ax1.annotate("多次超过 USL\n但都在控制限内", xy=(14, 1010.7), xytext=(5.0, 1014.0),
                 fontsize=8.0, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("第 12 点超出 UCL\n但仍在规格内", xy=(12, 1006.5), xytext=(3.0, 1012.2),
                 fontsize=8.0, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    fig.suptitle("SPC 控制限与产品规格限是两套线：受控不等于合格，超限不等于失效", fontsize=10.8,
                 fontweight="bold", color="#333333")
    return save(fig, "4.53", "spc-vs-spec", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _flow(output_dir),
        _ladder(output_dir),
        _roles(output_dir),
        _cost(output_dir),
        _binning(output_dir),
        _shmoo(output_dir),
        _bathtub(output_dir),
        _jtag(output_dir),
        _triage(output_dir),
        _fa_funnel(output_dir),
        _wafer_maps(output_dir),
        _spc(output_dir),
    ]
