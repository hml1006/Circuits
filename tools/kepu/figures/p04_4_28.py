"""4.28 形式验证（五）：收敛闭环与状态空间规模。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.28"]

CONVERGE = r"""
digraph converge {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="从规格抽出属性\nassert / assume / cover"];
  shrink [label="缩小问题\n不变式、假设、黑盒、抽象", fillcolor="#FFF4E0", color="#D55E00"];
  engine [label="形式引擎\nBMC / k-归纳 / 模型检查"];
  decide [label="判定", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  proved [label="性质证明成立", fillcolor="#E8F5EE", color="#009E73"];
  cex [label="得到反例\n（波形 / 轨迹）"];
  analyze [label="反例分析：真 bug 还是抽象过度？", fillcolor="#F2F2F2", color="#777777"];
  fix [label="修 RTL / 补假设 / 精化抽象", fillcolor="#FFF4E0", color="#D55E00"];
  signoff [label="形式覆盖率检查 → 签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> shrink -> engine -> decide;
  decide -> proved [label=" 证明"];
  decide -> cex [label=" 反例"];
  cex -> analyze;
  analyze -> fix [label=" 抽象过度"];
  fix -> shrink [style=dashed, label=" 再来一轮"];
  analyze -> spec [label=" 真 bug", style=dashed, color="#D55E00", fontcolor="#D55E00"];
  proved -> signoff;
}
"""


def _state_growth(output_dir: Path | None) -> Path:
    """状态数随状态变量指数增长，标注各方法的可处理区间。"""
    plt = setup_matplotlib()

    n = np.arange(1, 201)
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.semilogy(n, 2.0 ** n, color=PRIMARY, lw=2.0, label="状态数 $2^{n_v}$")

    ax.axvspan(0, 40, color="#E8F5EE", alpha=0.55)
    ax.axvspan(40, 100, color="#FFF4E0", alpha=0.55)
    ax.axvspan(100, 200, color="#F5E6F0", alpha=0.45)

    ax.text(18, 1e3, "模型检查\n可直接穷举", fontsize=9, color=ACCENT, ha="center")
    ax.text(70, 1e3, "需要抽象 / 黑盒\n/ 不变式", fontsize=9, color=SECONDARY, ha="center")
    ax.text(150, 1e3, "定理证明或\n分而治之", fontsize=9,
            color=OKABE_ITO["reddish_purple"], ha="center")

    for nv in (30, 50, 100):
        ax.axvline(nv, color=OKABE_ITO["grey"], ls=":", lw=1.0)
        ax.text(nv + 2, 8, f"$n_v$={nv}\n$2^{{{nv}}}$",
                fontsize=8, color=OKABE_ITO["grey"], va="bottom")

    ax.set_xlabel("状态变量数 $n_v$")
    ax.set_ylabel("状态数（对数坐标）")
    ax.set_xlim(0, 200)
    ax.set_ylim(1, 1e30)
    ax.grid(True, which="major", ls="--")
    ax.legend(loc="lower right", frameon=False)
    ax.set_title("状态空间爆炸：变量每加一个，状态翻一倍", fontsize=11,
                 fontweight="bold", color="#333333")
    fig.tight_layout()
    return save_svg(fig, "4.28", "state-space-growth", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.28）：收敛技术、k-归纳、混合策略与决策流程
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, panel_grid, save, timing

BLACKBOX = r"""
digraph blackbox {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_top {
    label="Top Module（待证性质落在 Mod A 与 Mod C 之间）";
    style="rounded,dashed"; color="#999999"; fontsize=10;
    A [label="Mod A\n（保留，参与验证）"];
    B [label="Mod B\n（黑盒化：只留接口）", fillcolor="#F2F2F2", color="#777777", style="dashed,rounded,filled"];
    C [label="Mod C\n（保留，参与验证）"];
    A -> B [label=" 接口信号"];
    B -> C [label=" 接口信号"];
  }

  note [shape=note, style="filled", fillcolor="#FFF4E0", color="#D55E00", fontsize=9,
        label="黑盒后：B 的内部状态不再展开，\n输出端口当作自由输入（结果更保守）\n注意：不能黑盒掉待证性质依赖的逻辑"];
  B -> note [style=dashed, arrowhead=none, color="#D55E00", constraint=false];
}
"""

REFINE = r"""
digraph refine {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  abs [label="1. 构造抽象模型 M_abs\n删细节、并状态、缩位宽"];
  verify [label="2. 在 M_abs 上验证性质 φ"];
  dec [label="抽象模型上\n性质成立？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  ok [label="性质在抽象模型成立\n（过近似：原模型也成立）", fillcolor="#E8F5EE", color="#009E73"];
  cex [label="得到抽象反例轨迹"];
  check [label="3. 在原始模型 M 上复核反例"];
  dec2 [label="原模型也违反？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  real [label="真实反例：bug 确认\n回去改 RTL", fillcolor="#FBE3E0", color="#D55E00"];
  fake [label="假反例：抽象过度\n4. 精化 M_abs，重试", fillcolor="#FFF4E0", color="#D55E00"];

  abs -> verify -> dec;
  dec -> ok [label=" 是"];
  dec -> cex [label=" 否"];
  cex -> check -> dec2;
  dec2 -> real [label=" 是"];
  dec2 -> fake [label=" 否"];
  fake -> abs [style=dashed, label=" 加回被删的细节"];
}
"""

HYBRID = r"""
digraph hybrid {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.5;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.08", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  sim [label="仿真验证\nUVM 环境 / 随机激励 / 覆盖率"];
  formal [label="形式验证\nSVA 断言 / 模型检查 / 等价性检查", fillcolor="#E8F5EE", color="#009E73"];
  signoff [label="验证签核（Sign-off）\n仿真覆盖率 + 形式覆盖率", fillcolor="#FFF4E0", color="#D55E00"];

  formal -> sim [label=" 反例波形\n固化为激励种子", color="#D55E00", fontcolor="#D55E00", penwidth=1.4];
  sim -> formal [label=" 可疑场景补成断言", color="#0072B2", fontcolor="#0072B2", style=dashed];
  sim -> signoff;
  formal -> signoff;
}
"""

DECISION = r"""
digraph decision {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.26;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=9.5];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  start [label="开始：待验证对象", fillcolor="#FFF4E0", color="#D55E00"];
  eq [label="网表等价性？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  eq_yes [label="等价性检查\nFormality / Conformal", fillcolor="#E8F5EE", color="#009E73"];
  math [label="算法 / 复杂数学性质？\n（浮点、加密）", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  math_yes [label="定理证明\nCoq / HOL Light / Isabelle", fillcolor="#E8F5EE", color="#009E73"];
  small [label="状态变量数 < 100？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  ctrl [label="控制逻辑为主？\n（含复位 / 低功耗控制）", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  formal [label="形式验证为主\n加不变式 / 假设 / 黑盒", fillcolor="#E8F5EE", color="#009E73"];
  proto [label="协议接口？\n（AXI / PCIe）", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  both [label="形式验证 + 仿真\n形式查握手 / 流控，仿真跑场景", fillcolor="#FFF4E0", color="#D55E00"];
  datapath [label="大位宽数据通路 /\n大型 SoC？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  sim [label="仿真为主（UVM 等）\n形式验证补关键接口属性"];
  signoff [label="签核：仿真覆盖率 + 形式覆盖率", fillcolor="#E8F5EE", color="#009E73"];

  start -> eq;
  eq -> eq_yes [label=" 是"];
  eq -> math [label=" 否"];
  math -> math_yes [label=" 是"];
  math -> small [label=" 否"];
  small -> ctrl [label=" 是"];
  small -> datapath [label=" 否"];
  ctrl -> formal [label=" 是"];
  ctrl -> proto [label=" 否"];
  proto -> both [label=" 是"];
  proto -> sim [label=" 否"];
  datapath -> sim [label=" 是"];
  datapath -> both [label=" 否（关键属性）"];
  eq_yes -> signoff;
  math_yes -> signoff;
  formal -> signoff;
  both -> signoff;
  sim -> signoff;
}
"""

CORE_FLOW = r"""
digraph coreflow {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  s1 [label="1 规格分析\n功能点、时序性质"];
  s2 [label="2 属性规约\nSVA / PSL 断言"];
  s3 [label="3 模型构建\nRTL / 网表 → Kripke 结构"];
  s4 [label="4 模型检查\nBDD / SAT / 归纳"];
  s5 [label="5 反例分析\n调试、修复"];
  s6 [label="6 收敛签核\n形式覆盖率、完备性", fillcolor="#E8F5EE", color="#009E73"];

  s1 -> s2 -> s3 -> s4 -> s5 -> s6;
}
"""


def _space_sets(output_dir: Path | None) -> Path:
    """A9 嵌套集合：全空间、Reach、不变式护栏、假设切口与抽象合并。"""
    from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, (ax,) = panel_grid(1, width=9.8, height=4.8)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    # 外框：全部状态空间
    ax.add_patch(FancyBboxPatch((0.25, 0.35), 6.55, 5.5,
                                boxstyle="round,pad=0.02,rounding_size=0.15",
                                facecolor="#F7F7F7", edgecolor=GREY, lw=1.2))
    ax.text(0.45, 5.6, r"全状态空间 $|S| = 2^{n_v}$", fontsize=10,
            color="#333333", va="top")

    # 不变式护栏椭圆
    ax.add_patch(Ellipse((3.9, 2.95), 4.6, 3.2, facecolor="#E8F5EE",
                         edgecolor=GREEN, lw=1.6, alpha=0.85))
    # Reach 椭圆
    ax.add_patch(Ellipse((3.95, 2.95), 2.7, 1.9, facecolor="#DCEBF7",
                         edgecolor=PRIMARY, lw=1.5))
    ax.text(3.95, 2.95, r"Reach($S_0$)" + "\n从复位可达的状态", ha="center",
            va="center", fontsize=9, color=PRIMARY)
    ax.text(4.55, 4.08, r"不变式 $I$：包住 Reach 的护栏", ha="center",
            va="center", fontsize=8.8, color=GREEN)

    # 假设切掉的输入空间
    ax.add_patch(Rectangle((0.32, 1.35), 2.65, 3.2, facecolor=ORANGE,
                           edgecolor=ORANGE, lw=1.2, alpha=0.22, hatch="///"))
    ax.text(1.42, 4.4, "假设 assume\n切掉的输入", ha="center", va="center",
            fontsize=8.4, color="#8A5A00",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=1.5))

    # 危险区：假设切进 Reach
    ax.add_patch(Rectangle((2.58, 2.35), 0.45, 1.2, facecolor=SECONDARY,
                           edgecolor=SECONDARY, lw=1.2, alpha=0.55, hatch="xxx"))
    ax.annotate("危险区：假设过强切进 Reach\n真 bug 被一起切掉",
                xy=(2.8, 2.55), xytext=(0.55, 0.72), fontsize=8.4,
                color=SECONDARY, va="center",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))

    # 右侧图例
    def swatch(y, fc, ec, text, hatch=None):
        ax.add_patch(Rectangle((7.1, y - 0.16), 0.32, 0.32, facecolor=fc,
                               edgecolor=ec, lw=1.1, hatch=hatch))
        ax.text(7.56, y, text, fontsize=8.5, va="center", color="#333333")

    swatch(5.5, "#F7F7F7", GREY, r"外框：全状态空间 $2^{n_v}$（指数大）")
    swatch(4.9, "#DCEBF7", PRIMARY, r"蓝块：Reach($S_0$)，真正走得到的状态")
    swatch(4.3, "#E8F5EE", GREEN, r"绿圈：不变式 $I$，包住 Reach 的护栏")
    swatch(3.7, ORANGE, ORANGE, "橙区：假设 assume 切掉的输入", hatch="///")
    swatch(3.1, SECONDARY, SECONDARY, "红块：假设过强切进 Reach（危险）", hatch="xxx")

    # 黑盒/抽象：状态合并示意
    y0 = 2.1
    ax.add_patch(Circle((7.26, y0), 0.13, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax.add_patch(Circle((7.62, y0), 0.13, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    ax.add_patch(FancyArrowPatch((7.8, y0), (8.2, y0), arrowstyle="-|>",
                                 mutation_scale=10, color="#555555", lw=1.1))
    ax.add_patch(Circle((8.38, y0), 0.13, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.1))
    ax.text(8.62, y0, "黑盒 / 抽象：合并等价状态、\n只留接口，删掉无关逻辑",
            fontsize=8.5, va="center", color="#333333")
    ax.text(7.1, 1.35, "不变式 + 假设 + 黑盒 + 抽象\n一起把搜索空间从外框压到蓝块",
            fontsize=8.6, va="center", color="#555555")

    ax.set_title("把状态空间一层层削小：不变式护栏、假设切口、抽象合并",
                 fontsize=10.8, color="#333333", pad=10)
    return save(fig, "4.28", "formal-space-sets", output_dir)


def _abstraction_refine(output_dir: Path | None) -> Path:
    """A6 抽象-精化循环：构造抽象、验证、原模型复核，假反例走精化重试。"""
    return save_dot(REFINE, "4.28", "abstraction-refine-loop", output_dir)


def _k_induction(output_dir: Path | None) -> Path:
    """A4 k-归纳时间轴：base case 覆盖前 k 步，inductive step 滑动 k 步窗口。"""
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.2, height=2.9)
    k = 4
    n_steps = 12

    def draw_steps(ax, highlight, target=None):
        for i in range(n_steps):
            x = 0.35 + i * 0.92
            if i in highlight:
                fc, ec, lab = "#E8F5EE", GREEN, r"$\varphi$"
            elif i == target:
                fc, ec, lab = "#FFF4E0", ORANGE, r"$\varphi$"
            else:
                fc, ec, lab = "#F2F2F2", GREY, "?"
            ax.add_patch(Rectangle((x, 0.85), 0.72, 0.72, facecolor=fc,
                                   edgecolor=ec, lw=1.3))
            ax.text(x + 0.36, 1.21, lab, ha="center", va="center",
                    fontsize=9, color=ec if i in highlight or i == target else "#777777")
            ax.text(x + 0.36, 0.68, r"$s_{%d}$" % i, ha="center", va="top",
                    fontsize=8, color="#333333")
        ax.set_xlim(0, 11.7)
        ax.set_ylim(0.15, 2.55)
        ax.axis("off")

    # 上：Base case
    draw_steps(ax1, highlight=set(range(k)))
    x0, x1 = 0.35, 0.35 + (k - 1) * 0.92 + 0.72
    ax1.plot([x0, x0, x1, x1], [1.74, 1.86, 1.86, 1.74], color=GREEN, lw=1.2)
    ax1.text((x0 + x1) / 2, 1.98, r"Base case：从复位 $s_0$ 起连续 $k=4$ 步都满足 $\varphi$",
             ha="center", va="bottom", fontsize=9, color=GREEN)
    ax1.add_patch(FancyArrowPatch((0.72, 0.78), (0.72, 0.42), arrowstyle="-|>",
                                  mutation_scale=9, color=PRIMARY, lw=1.1))
    ax1.text(0.82, 0.36, "复位起点", fontsize=8.3, color=PRIMARY, va="center")
    ax1.text(4.6, 0.36, "第 k 步之后：工具只搜到有限深度，不继续展开",
             fontsize=8.4, color="#777777", va="center")
    ax1.set_title(r"Base case：从复位起前 $k$ 步内性质成立", fontsize=9.8, color="#333333")

    # 下：Inductive step
    window = set(range(4, 4 + k))
    draw_steps(ax2, highlight=window, target=8)
    wx0 = 0.35 + 4 * 0.92
    wx1 = 0.35 + 7 * 0.92 + 0.72
    ax2.plot([wx0, wx0, wx1, wx1], [1.74, 1.86, 1.86, 1.74], color=GREEN, lw=1.2)
    ax2.text((wx0 + wx1) / 2, 1.98, r"假设任意连续 $k=4$ 步都满足 $\varphi$（起点不必是复位）",
             ha="center", va="bottom", fontsize=9, color=GREEN)
    ax2.annotate("", xy=(0.35 + 8 * 0.92 + 0.36, 1.6), xytext=(wx1 + 0.12, 1.8),
                 arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.3,
                                 connectionstyle="arc3,rad=-0.25"))
    ax2.text(wx1 + 0.2, 1.72, r"第 $k+1$ 步也成立", fontsize=8.4,
             color=ORANGE, va="bottom")
    ax2.text(0.35, 0.36, "窗口可滑到任意位置；归纳步若对任意起点不成立，就要补不变式把“任意”收回“可达”才能闭合",
             fontsize=8.3, color="#555555", va="center")
    ax2.set_title(r"Inductive step：任意连续 $k$ 步成立 $\Rightarrow$ 下一步也成立",
                  fontsize=9.8, color="#333333")
    return save(fig, "4.28", "k-induction-timeline", output_dir)


def _blackbox_module(output_dir: Path | None) -> Path:
    """9.2.3 黑盒化：Top Module 内只把 Mod B 留接口，A、C 仍参与验证。"""
    return save_dot(BLACKBOX, "4.28", "formal-blackbox", output_dir)


def _fifo_converge(output_dir: Path | None) -> Path:
    """走一遍：FIFO 满标志证明三步收敛，状态变量 52 -> 11 -> 11 且时间从小时级到分钟级。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.9,
                                 gridspec_kw={"width_ratios": [1.12, 1.0]})

    # 左：状态变量构成（原始 8+32+12=52 位；黑盒后 8+3=11 位）
    stages = ["原始模型", "黑盒数据通路后", "加不变式与假设后"]
    parts = [
        ("FIFO 指针（4+4）", [8, 8, 8], PRIMARY),
        ("32 位数据通路", [32, 0, 0], SKY),
        ("读逻辑", [12, 0, 0], ORANGE),
        ("满/空与写使能标志", [0, 3, 3], GREEN),
    ]
    xs = np.arange(len(stages))
    bottom = np.zeros(len(stages))
    for name, vals, color in parts:
        vals = np.array(vals)
        ax1.bar(xs, vals, bottom=bottom, width=0.56, color=color, alpha=0.8,
                edgecolor="white", label=name)
        bottom += vals
    for x, total, lab in ((0, 52, r"52 位 $\to 2^{52}$"),
                          (1, 11, r"11 位 $\to 2^{11}$"),
                          (2, 11, r"11 位（可达状态再压缩）")):
        ax1.text(x, total + 1.8, lab, ha="center", va="bottom", fontsize=8.2,
                 color="#333333")
    ax1.set_xticks(xs, ["原始\n模型", "黑盒\n数据通路后", "加不变式\n与假设后"])
    ax1.set_ylim(0, 64)
    ax1.set_ylabel("状态变量数（位）")
    ax1.grid(True, axis="y", ls="--")
    ax1.legend(loc="upper right", frameon=False, fontsize=7.4)
    ax1.set_title("状态变量：去掉数据通路与读逻辑，52 位降到 11 位", fontsize=9.4)

    # 右：证明时间随 FIFO 深度变化（示意：原始随深度指数涨，缩小后稳定在分钟级）
    depth = np.array([4, 6, 8, 10, 12, 16])
    t_orig = 3600.0 * 2.0 ** ((depth - 8) / 2.0)
    t_small = np.full_like(depth, 120.0)
    ax2.semilogy(depth, t_orig, "o-", color=SECONDARY, lw=1.8, ms=5,
                 label="原始模型（含 32 位数据通路）")
    ax2.semilogy(depth, t_small, "s-", color=GREEN, lw=1.8, ms=5,
                 label="黑盒 + 不变式 + 假设")
    ax2.axhline(3600, color=GREY, ls=":", lw=1.0)
    ax2.text(4.2, 4400, "1 小时", fontsize=8, color="#555555")
    ax2.annotate("8 深度：约 1 小时", xy=(8, 3600), xytext=(8.6, 20000),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("约 2 分钟", xy=(11, 120), xytext=(11.2, 30),
                 fontsize=8.2, color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax2.set_xlabel("FIFO 深度")
    ax2.set_ylabel("证明时间（秒，对数）")
    ax2.set_xlim(3.5, 17)
    ax2.set_ylim(10, 3e5)
    ax2.grid(True, which="major", ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=7.4)
    ax2.set_title("深度每加 2，状态空间约乘 4；缩小后停在分钟级", fontsize=9.4)
    return save(fig, "4.28", "fifo-converge-steps", output_dir)


def _hybrid_strategy(output_dir: Path | None) -> Path:
    """2.1 混合验证策略：仿真与形式双向互补，汇总到签核。"""
    return save_dot(HYBRID, "4.28", "formal-sim-hybrid", output_dir)


def _sim_formal_map(output_dir: Path | None) -> Path:
    """2.2 仿真与形式分工地图：横轴状态变量数、纵轴数据位宽。"""
    from matplotlib.patches import Ellipse, Rectangle

    fig, (ax,) = panel_grid(1, width=8.4, height=4.6)
    ax.set_xscale("log")
    ax.set_yscale("log")

    # 仿真占优区：大位宽数据通路
    ax.add_patch(Rectangle((1, 32), 999, 224, facecolor="#FFF4E0",
                           edgecolor=ORANGE, lw=1.1, alpha=0.65))
    ax.text(2.2, 170, "仿真占优：大位宽数据通路（ALU / MAC）、\n多模块交互、复杂激励场景",
            fontsize=8.8, color="#8A5A00", va="center")
    # 形式占优区：小状态控制
    ax.add_patch(Rectangle((1, 1), 29, 31, facecolor="#E8F5EE",
                           edgecolor=GREEN, lw=1.1, alpha=0.8))
    ax.text(1.35, 2.0, "形式占优：小状态控制逻辑\n（仲裁器 / FIFO / FSM /\n复位与低功耗控制）",
            fontsize=8.5, color=GREEN, va="center")
    # 交叠区：协议接口
    ax.add_patch(Rectangle((6, 6), 114, 58, facecolor="#F5E6F0",
                           edgecolor=PURPLE, lw=1.4, alpha=0.55, hatch="//"))
    ax.text(32, 40, "交叠区：协议接口（AXI / PCIe）\n形式查握手与流控，\n仿真跑激励与多模块",
            fontsize=8.5, color="#8B4A72", ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=2))

    # 典型对象落点
    marks = [
        (3.5, 4.0, "复位 / 低功耗", PRIMARY),
        (14, 3.0, "FIFO / 仲裁器", PRIMARY),
        (45, 22, "AXI 接口", PURPLE),
        (10, 128, "32 位 ALU / MAC", "#8A5A00"),
        (420, 96, "大型 SoC", "#8A5A00"),
    ]
    for x, y, lab, c in marks:
        ax.plot([x], [y], "o", color=c, ms=5.5)
        ax.annotate(lab, xy=(x, y), xytext=(5, 5), textcoords="offset points",
                    fontsize=8.2, color=c,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))

    ax.set_xlim(1, 1000)
    ax.set_ylim(1, 256)
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1000"])
    ax.set_yticks([1, 8, 32, 128, 256], ["1", "8", "32", "128", "256"])
    ax.set_xlabel(r"状态变量数 $n_v$（对数刻度）")
    ax.set_ylabel("数据位宽（bit，对数刻度）")
    ax.grid(True, which="major", ls="--", alpha=0.6)
    ax.set_title("仿真与形式的分工地图：状态少靠形式，位宽大靠仿真，协议接口两者都用",
                 fontsize=10.2, color="#333333")
    return save(fig, "4.28", "sim-formal-map", output_dir)


def _cex_to_sim_wave(output_dir: Path | None) -> Path:
    """2.3 形式反例波形：req 保持 5 拍、ready 始终为 0，固化为 UVM sequence 种子。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=3.4)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 10, "period": 1},
        {"name": "req", "kind": "levels", "levels": [(0, 1, 0), (1, 8, 1), (8, 10, 0)],
         "color": SECONDARY},
        {"name": "ready", "kind": "levels", "levels": [(0, 10, 0)]},
    ]
    timing(ax, rows, t_max=10, lane_h=0.8, level=0.27,
           marks=[(1, "反例起点：req 拉高"), (6, "第 5 拍仍无 ready：超时反例")],
           phases=[(1, 8, "反例：req 持续 5 拍、ready 一直为 0（ready_timeout = 5）", "#FBE3E0")])
    ax.set_title("形式反例波形：req 有效 5 拍仍等不到 ready，对应断言的失败轨迹",
                 fontsize=10, color="#333333")
    ax.set_xlabel("时钟周期（拍）")
    return save(fig, "4.28", "cex-to-sim-wave", output_dir)


def _decision_flow(output_dir: Path | None) -> Path:
    """2.4 验证方法学决策流程：补上数据通路位宽、复位/低功耗、算法→定理证明分支。"""
    return save_dot(DECISION, "4.28", "methodology-decision", output_dir)


def _core_flow(output_dir: Path | None) -> Path:
    """小结：形式验证核心流程六步。"""
    return save_dot(CORE_FLOW, "4.28", "formal-core-flow", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CONVERGE, "4.28", "formal-converge-loop", output_dir),
        _state_growth(output_dir),
        _space_sets(output_dir),
        _abstraction_refine(output_dir),
        _k_induction(output_dir),
        _blackbox_module(output_dir),
        _fifo_converge(output_dir),
        _hybrid_strategy(output_dir),
        _sim_formal_map(output_dir),
        _cex_to_sim_wave(output_dir),
        _decision_flow(output_dir),
        _core_flow(output_dir),
    ]
