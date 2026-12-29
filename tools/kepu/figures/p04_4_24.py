"""4.24 形式验证概述与等价性：等价性检查流程与各阶段检查点。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.24"]

EC_DOT = r"""
digraph ec {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  gold [label="Golden\n参考设计（RTL）", fillcolor="#E8F5EE", color="#009E73"];
  rev  [label="Revised\n待验证（网表/新 RTL）", fillcolor="#FFF4E0", color="#D55E00"];
  read [label="读入 + set_top\n约束扫描/时钟"];
  match [label="match\n比较点配对"];
  unm  [label="未映射点\nreport_unmatched", shape=diamond, style="filled", fillcolor="#FFF6CC", color="#E69F00", margin="0.02,0.02"];
  cone [label="逻辑锥展开\n向后追到寄存器/输入"];
  sat  [label="SAT / BDD 求解\nD1(x) == D2(x) ?"];
  ok   [label="等价\n（可签核）", fillcolor="#E8F5EE", color="#009E73"];
  bad  [label="不等价\n最小反例", fillcolor="#FBE3E0", color="#D55E00"];

  gold -> read;
  rev -> read;
  read -> match;
  match -> unm;
  unm -> match [label="手动补配对", style=dashed];
  unm -> cone [label="全部映射"];
  cone -> sat;
  sat -> ok [label="恒等"];
  sat -> bad [label="存在反例"];
}
"""


def _stages(output_dir: Path | None) -> Path:
    """设计阶段与对应的等价性检查对象。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.4, 4.2))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    stages = [
        (0.2, "RTL\n手写 / 重构", "#EAF2F8", PRIMARY),
        (2.65, "综合\nRTL → 门级", "#FFF4E0", SECONDARY),
        (5.1, "布局布线\n门级 → 物理网表", "#FFF4E0", SECONDARY),
        (7.55, "ECO / 工艺替换\n局部改网表", "#F5E6F0", "#CC79A7"),
    ]
    for x, text, fc, ec in stages:
        ax.add_patch(
            FancyBboxPatch(
                (x, 2.55), 2.3, 0.95,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        ax.text(x + 1.15, 3.025, text, ha="center", va="center", fontsize=8.8)
    for i in range(len(stages) - 1):
        ax.add_patch(
            FancyArrowPatch(
                (stages[i][0] + 2.32, 3.025), (stages[i + 1][0] - 0.03, 3.025),
                arrowstyle="-|>", mutation_scale=11, color="#333333", linewidth=1.3,
            )
        )

    checks = [
        (0.35, "RTL vs RTL\n功能 ECO / 重定时"),
        (2.8, "RTL vs Gate\n综合后必做"),
        (5.25, "Gate vs Gate\n布局布线后"),
        (7.7, "Gate vs Gate\nECO 前后"),
    ]
    for x, text in checks:
        ax.add_patch(
            FancyBboxPatch(
                (x, 1.15), 2.3, 0.8,
                boxstyle="round,pad=0.03", facecolor="#E8F5EE", edgecolor=ACCENT,
                linewidth=1.3,
            )
        )
        ax.text(x + 1.15, 1.55, text, ha="center", va="center", fontsize=8.4)
        ax.add_patch(
            FancyArrowPatch(
                (x + 1.15, 2.52), (x + 1.15, 1.98),
                arrowstyle="-|>", mutation_scale=9, color=ACCENT, linewidth=1.2,
                linestyle="dashed",
            )
        )

    ax.text(0.2, 4.18, "每个设计阶段都留下一份「功能快照」，用等价性检查对账",
            fontsize=10.8, fontweight="bold", color="#333333", va="top")
    ax.text(5.2, 0.35, "检查对象始终是两个版本；变化的是粒度，不变的是逐比较点等价",
            ha="center", va="center", fontsize=8.6, color=OKABE_ITO["grey"])
    ax.text(0.2, 0.72, "虚线箭头：该阶段结束后立即对账，越早发现越便宜",
            fontsize=8.4, color=ACCENT)

    return save_svg(fig, "4.24", "ec-stages", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.24）：M 满足 φ 的拆解、状态空间覆盖对比、形式验证家族树、
# 逻辑锥、RTL-to-RTL 四种差异、RTL-to-Gate 流程、失败点排查决策树、
# Formality 脚本地图与 FIFO 走一遍
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, SKY, dot_graph, flow_nodes, panel_grid, save


def _rbox(ax, x, y, w, h, text, fc="white", ec=PRIMARY, fs=8.4, lw=1.2, ls="-", color="#333333"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, linespacing=1.45)


def _arr(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=color, linewidth=lw,
                        linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad)
    )


def _models_phi(output_dir: Path | None) -> Path:
    """2.1 形式验证的定义：M 满足 phi 的三个成分；仿真只点亮试过的序列，形式点亮全部。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=10.2, height=4.9)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.35)
    ax.axis("off")

    ax.text(0.15, 5.25, "把 $M \\models \\varphi$ 拆成三个成分：模型、满足关系、性质", fontsize=10.8,
            fontweight="bold", color="#333333", va="top")

    _rbox(ax, 0.3, 3.55, 2.7, 1.15, "$M$：模型\n被验证的电路：状态 + 状态迁移", fc="#EAF2F8", ec=PRIMARY, fs=8.6)
    ax.text(3.42, 4.26, r"$\models$", ha="center", va="center", fontsize=22, color=ORANGE)
    ax.text(3.42, 3.79, "满足关系\n读作『满足』", ha="center", va="center", fontsize=7.2, color=ORANGE, linespacing=1.3)
    _rbox(ax, 3.85, 3.55, 2.75, 1.15, "$\\varphi$：性质\n时序逻辑公式：如『req 之后必有 ack』", fc="#E8F5EE", ec=ACCENT, fs=8.6)
    _arr(ax, (6.66, 4.12), (7.18, 4.12))
    ax.text(7.28, 4.3, "读作：模型 $M$ 满足性质 $\\varphi$", fontsize=8.8, color="#333333", va="center")
    ax.text(7.28, 3.93, "意思是：在模型允许的每一种输入下，\n性质都不会被违反。", fontsize=8.0,
            color=OKABE_ITO["grey"], va="center", linespacing=1.4)

    ax.axhline(3.25, color=OKABE_ITO["grey"], lw=0.8, ls=":")

    ax.text(0.3, 2.98, "仿真：$M, v_i \\models \\varphi$（逐条试）", fontsize=9.2, color=PRIMARY, va="center")
    ax.text(0.3, 2.62, "只点亮试过的 $v_1, v_2, v_3$；其余输入序列没试过", fontsize=7.8, color="#555555", va="center")
    ax.text(5.35, 2.98, "形式：$\\forall v : M, v \\models \\varphi$（一起证）", fontsize=9.2, color=ACCENT, va="center")
    ax.text(5.35, 2.62, "$\\forall$ 读作『对每一个』：倒过来的 A，一个都不许漏", fontsize=7.8, color="#555555", va="center")

    cw, ch, gap = 0.5, 0.36, 0.07

    def _grid(x0, y0, fill):
        for r in range(3):
            for c in range(8):
                idx = r * 8 + c
                x = x0 + c * (cw + gap)
                y = y0 + (2 - r) * (ch + gap)
                fc, ec, txt, tc = fill(idx)
                ax.add_patch(Rectangle((x, y), cw, ch, facecolor=fc, edgecolor=ec, lw=0.9))
                if txt:
                    ax.text(x + cw / 2, y + ch / 2, txt, ha="center", va="center", fontsize=7, color=tc)

    def _sim(idx):
        if idx < 3:
            return ORANGE, ORANGE, "试", "white"
        return "white", GREY, "?", GREY

    def _formal(idx):
        return "#CFE4F2", PRIMARY, "证", PRIMARY

    _grid(0.3, 0.55, _sim)
    _grid(5.35, 0.55, _formal)
    ax.text(0.3, 0.28, "橙色『试』= 仿真跑过的序列；灰色『?』= 没试过，不能断言都对", fontsize=7.4, color="#555555", va="center")
    ax.text(5.35, 0.28, "蓝色『证』= 形式对每条序列都给出证明（穷举）", fontsize=7.4, color="#555555", va="center")
    return save(fig, "4.24", "formal-models-phi", output_dir)


def _formal_vs_sim_space(output_dir: Path | None) -> Path:
    """2.2 形式 vs 仿真：同一张状态空间图，仿真只点亮几条路径，形式覆盖全部可达状态。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=4.0)
    nodes = [(0.55, 3.2), (1.45, 3.45), (2.45, 3.2), (3.45, 3.35), (3.95, 2.45), (2.95, 2.05),
             (1.85, 2.3), (0.95, 1.85), (1.75, 1.15), (2.95, 1.1), (3.85, 1.15), (0.65, 0.65)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10),
             (1, 6), (2, 5), (5, 9), (6, 8), (0, 7), (7, 11), (11, 8), (4, 10)]
    path = [(0, 1), (1, 2), (2, 5), (5, 9), (9, 10)]
    visited = {0, 1, 2, 5, 9, 10}
    for ax, formal in ((ax1, False), (ax2, True)):
        ax.set_xlim(0, 4.6)
        ax.set_ylim(0, 4.4)
        ax.axis("off")
        for a, b in edges:
            on_path = (a, b) in path
            if formal:
                ax.plot([nodes[a][0], nodes[b][0]], [nodes[a][1], nodes[b][1]], color=PRIMARY, lw=1.1,
                        alpha=0.75, zorder=1)
            else:
                ax.plot([nodes[a][0], nodes[b][0]], [nodes[a][1], nodes[b][1]],
                        color=ORANGE if on_path else GREY, lw=2.0 if on_path else 0.8,
                        alpha=0.9 if on_path else 0.6, zorder=1)
        for i, (x, y) in enumerate(nodes):
            if formal:
                fc, ec = "#CFE4F2", PRIMARY
            elif i in visited:
                fc, ec = ORANGE, ORANGE
            else:
                fc, ec = "white", GREY
            ax.plot([x], [y], "o", ms=13, mfc=fc, mec=ec, mew=1.4, zorder=2)
        if formal:
            ax.text(0.1, 4.3, "形式：从初态可达的状态全部覆盖", fontsize=9.6, fontweight="bold",
                    color=ACCENT, va="top")
            ax.text(2.3, 0.12, "12/12 个可达状态都纳入证明：不存在没走过的反例", ha="center",
                    fontsize=7.8, color=ACCENT)
        else:
            ax.text(0.1, 4.3, "仿真：只抽查少数几条路径", fontsize=9.6, fontweight="bold",
                    color=PRIMARY, va="top")
            ax.text(2.3, 0.12, "只走过 6/12 个状态：其余 6 个状态是未知区", ha="center",
                    fontsize=7.8, color=PRIMARY)
    return save(fig, "4.24", "formal-vs-sim-space", output_dir)


def _family_tree(output_dir: Path | None) -> Path:
    """2.3 形式验证的分类：三主支 + 三个旁支，各标输入、输出与典型工具。"""
    nodes = [
        ("root", "形式验证\\nFormal Verification", {"shape": "box", "style": "rounded,filled",
                                                 "fillcolor": "#FFF6CC", "color": ORANGE, "penwidth": 1.4}),
        ("ec", "等价性检查\\nEquivalence Checking\\n输入：两个设计（Golden / Revised）\\n输出：等价 或 最小反例\\n"
               "工具：Formality、Conformal", {"fillcolor": "#EAF2F8", "color": PRIMARY}),
        ("mc", "模型检查\\nModel Checking\\n输入：设计 + 性质\\n输出：证明 或 反例\\n"
               "工具：VC Formal、JasperGold", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("tp", "定理证明\\nTheorem Proving\\n输入：设计 + 性质\\n输出：人工构造的数学证明\\n"
               "工具：Coq、HOL Light、Isabelle", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
        ("sym", "符号仿真\\n符号变量代替具体值", {"fillcolor": "#F4F4F4", "color": GREY, "penwidth": 1.0}),
        ("abv", "断言验证 ABV\\n断言 + 形式引擎", {"fillcolor": "#F4F4F4", "color": GREY, "penwidth": 1.0}),
        ("fcov", "形式覆盖率\\n度量证过多少性质", {"fillcolor": "#F4F4F4", "color": GREY, "penwidth": 1.0}),
    ]
    edges = [
        ("root", "ec", "两个设计比等价"),
        ("root", "mc", "设计 + 性质"),
        ("root", "tp", "设计 + 性质"),
        ("root", "sym", "旁支", {"style": "dashed", "color": GREY}),
        ("root", "abv", "旁支", {"style": "dashed", "color": GREY}),
        ("root", "fcov", "旁支", {"style": "dashed", "color": GREY}),
    ]
    src = dot_graph(nodes, edges, rankdir="LR", graph_attrs={"nodesep": 0.26, "ranksep": 0.65})
    return save_dot(src, "4.24", "formal-family-tree", output_dir)


def _logic_cone(output_dir: Path | None) -> Path:
    """3.1 等价性检查原理：逻辑锥几何、比较点与未映射点（替换正文 ASCII 示意图）。"""
    from matplotlib.patches import Polygon

    fig, (ax,) = panel_grid(1, width=9.8, height=4.7)
    ax.set_xlim(0, 9.8)
    ax.set_ylim(0, 5.05)
    ax.axis("off")

    ax.text(0.1, 4.95, "逻辑锥：从一个比较点向后追到 DFF / 输入，锥内的差异才影响这个比较点", fontsize=10.4,
            fontweight="bold", color="#333333", va="top")

    top, bot = 3.55, 1.5

    def _cone(xl, xr, apex_x, color, fc, ls="-", lw=1.3):
        ax.add_patch(Polygon([(xl, top), (xr, top), (apex_x + 0.14, bot), (apex_x - 0.14, bot)],
                             closed=True, facecolor=fc, edgecolor="none", alpha=0.22, zorder=1))
        ax.add_patch(Polygon([(xl, top), (xr, top), (apex_x + 0.14, bot), (apex_x - 0.14, bot)],
                             closed=True, fill=False, edgecolor=color, linewidth=lw, linestyle=ls, zorder=2))
        for k, lab in enumerate(("DFF", "DFF", "输入")):
            bx = xl + 0.06 + k * ((xr - xl - 0.12) / 3)
            bw = (xr - xl - 0.12) / 3 - 0.06
            _rbox(ax, bx, top, bw, 0.4, lab, fc="white", ec=color, fs=7.0, lw=1.0)

    _cone(0.45, 3.05, 1.75, PRIMARY, PRIMARY)
    _cone(3.6, 6.2, 4.9, SECONDARY, SECONDARY)
    _cone(6.75, 9.35, 8.05, ORANGE, ORANGE, ls="--")

    ax.text(1.75, 4.35, "Golden 逻辑锥（参考设计）", ha="center", fontsize=8.8, color=PRIMARY)
    ax.text(4.9, 4.35, "Revised 逻辑锥（待验证设计）", ha="center", fontsize=8.8, color=SECONDARY)
    ax.text(8.05, 4.35, "未映射点：Revised 有、Golden 没配上", ha="center", fontsize=8.8, color=ORANGE)

    ax.text(1.75, 2.75, "锥内：参与比较\n的组合逻辑", ha="center", va="center", fontsize=7.4,
            color=PRIMARY, linespacing=1.4)
    ax.text(4.9, 2.75, "锥内：参与比较\n的组合逻辑", ha="center", va="center", fontsize=7.4,
            color=SECONDARY, linespacing=1.4)

    _rbox(ax, 1.15, 1.32, 1.2, 0.36, "比较点 A", fc="#EAF2F8", ec=PRIMARY, fs=7.6, lw=1.2)
    _rbox(ax, 4.3, 1.32, 1.2, 0.36, "比较点 A", fc="#FFF4E0", ec=SECONDARY, fs=7.6, lw=1.2)
    _rbox(ax, 7.45, 1.32, 1.2, 0.36, "比较点 B", fc="#FFFFFF", ec=ORANGE, fs=7.6, lw=1.2, ls="--")

    _rbox(ax, 1.85, 0.3, 2.95, 0.62, "SAT / BDD 求解：$D_1(x) = D_2(x)$ ？\n恒等 → 等价；不等 → 最小反例",
          fc="#F7F9FC", ec=PRIMARY, fs=7.8, lw=1.2)
    _arr(ax, (1.75, 1.3), (2.55, 0.94), color=PRIMARY)
    _arr(ax, (4.9, 1.3), (4.1, 0.94), color=SECONDARY)

    ax.text(8.05, 0.72, "虚线锥：不报错，但等于没验\n必须手动补齐对应", ha="center", va="center",
            fontsize=7.6, color=ORANGE, linespacing=1.4)

    _rbox(ax, 0.08, 2.25, 0.82, 0.5, "锥外\n逻辑", fc="#F4F4F4", ec=GREY, fs=7.0, lw=0.9)
    ax.text(0.1, 2.05, "不在锥内：\n改了也不影响\n本比较点", fontsize=7.0, color=GREY, va="top", linespacing=1.35)
    return save(fig, "4.24", "ec-logic-cone", output_dir)


def _rtl2rtl_diffs(output_dir: Path | None) -> Path:
    """3.2 RTL-to-RTL：四种结构差异的改前 / 改后（每格标出是否需要手动映射）。"""
    fig, axes = panel_grid(4, ncols=2, width=4.7, height=3.0)

    def _chain(ax, y, items, x0=0.12, x1=4.58, h=0.34, gap=0.1, fs=7.0, color=PRIMARY, fc="white"):
        n = len(items)
        w = (x1 - x0 - (n - 1) * gap) / n
        for i, it in enumerate(items):
            x = x0 + i * (w + gap)
            _rbox(ax, x, y, w, h, it, fc=fc, ec=color, fs=fs, lw=1.0)
            if i < n - 1:
                _arr(ax, (x + w + 0.005, y + h / 2), (x + w + gap - 0.005, y + h / 2), color=color, lw=1.0)

    for ax in axes:
        ax.set_xlim(0, 4.7)
        ax.set_ylim(0, 3.0)
        ax.axis("off")

    # ① 状态编码
    ax = axes[0]
    ax.text(0.12, 2.86, "① 状态编码：one-hot vs binary", fontsize=8.8, fontweight="bold", color="#333333", va="top")
    ax.text(0.12, 2.42, "改前 one-hot（3 个触发器）", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 2.0, ["S0 = 001", "S1 = 010", "S2 = 100"], color=PRIMARY)
    ax.text(0.12, 1.52, "改后 binary（2 个触发器）", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 1.1, ["S0 = 00", "S1 = 01", "S2 = 10"], color=SECONDARY)
    ax.text(0.12, 0.52, "状态名相同、编码位不同\n→ 需要 FSM 提取或手动映射状态", fontsize=7.2,
            color=SECONDARY, va="center", linespacing=1.4)

    # ② 寄存器重定时
    ax = axes[1]
    ax.text(0.12, 2.86, "② 寄存器重定时：寄存器跨组合逻辑移动", fontsize=8.8, fontweight="bold",
            color="#333333", va="top")
    ax.text(0.12, 2.42, "改前", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 2.0, ["in", "FF", "组合 A", "组合 B", "FF", "out"], fs=6.6)
    ax.text(0.12, 1.52, "改后", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 1.1, ["in", "组合 A", "FF", "组合 B", "FF", "out"], fs=6.6, color=SECONDARY)
    ax.text(0.12, 0.52, "寄存器位置变了：同一条逻辑被切成两段\n→ 按重定时后的对应关系建立映射", fontsize=7.2,
            color=SECONDARY, va="center", linespacing=1.4)

    # ③ 流水线级数
    ax = axes[2]
    ax.text(0.12, 2.86, "③ 流水线级数：1 级 vs 2 级", fontsize=8.8, fontweight="bold", color="#333333", va="top")
    ax.text(0.12, 2.42, "改前：1 级，输出晚 1 拍", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 2.0, ["组合逻辑", "FF", "out"], fs=7.0)
    ax.text(0.12, 1.52, "改后：2 级，输出晚 2 拍", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 1.1, ["组合 1", "FF", "组合 2", "FF", "out"], fs=6.8, color=SECONDARY)
    ax.text(0.12, 0.52, "输出晚一拍：比较点要按拍对齐\n或设寄存器初值，否则报伪不等价", fontsize=7.2,
            color=SECONDARY, va="center", linespacing=1.4)

    # ④ 位宽调整
    ax = axes[3]
    ax.text(0.12, 2.86, "④ 数据通路：位宽拆分 / 重排", fontsize=8.8, fontweight="bold", color="#333333", va="top")
    ax.text(0.12, 2.42, "改前：8 位加法一次算完", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 2.0, ["a[7:0]", "+", "b[7:0]", "=", "s[7:0]"], fs=6.8)
    ax.text(0.12, 1.52, "改后：拆成两个 4 位，中间传进位", fontsize=7.2, color="#555555", va="center")
    _chain(ax, 1.1, ["a[3:0]", "+", "b[3:0]", "=", "s_lo"], fs=6.8, color=SECONDARY)
    ax.text(0.12, 0.78, "高位：a[7:4] + b[7:4] + carry = s_hi", fontsize=7.0, color="#555555", va="center")
    ax.text(0.12, 0.4, "运算等价但结构不同 → 确认比较点仍是同一个和", fontsize=7.2,
            color=SECONDARY, va="center")
    return save(fig, "4.24", "rtl2rtl-diffs", output_dir)


def _rtl2gate_flow(output_dir: Path | None) -> Path:
    """3.3 RTL-to-Gate：RTL 与网表一起送进工具，输出等价或反例；下方是五步流程（替换 ASCII 示意图）。"""
    fig, (ax,) = panel_grid(1, width=10.0, height=4.2)
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    ax.text(0.15, 4.3, "RTL-to-Gate：把 RTL 和综合网表并排送进工具，逐比较点证明功能没变", fontsize=10.4,
            fontweight="bold", color="#333333", va="top")

    _rbox(ax, 0.3, 2.95, 1.95, 0.62, "RTL（Golden）", fc="#E8F5EE", ec=ACCENT, fs=8.6)
    _rbox(ax, 0.3, 1.85, 1.95, 0.62, "门级网表（Revised）", fc="#FFF4E0", ec=SECONDARY, fs=8.6)
    _rbox(ax, 2.95, 2.2, 2.3, 1.05, "等价性检查工具\nFormality / Conformal", fc="#EAF2F8", ec=PRIMARY, fs=8.8)
    _arr(ax, (2.27, 3.26), (2.93, 2.95))
    _arr(ax, (2.27, 2.16), (2.93, 2.5))
    _rbox(ax, 5.95, 3.0, 2.0, 0.58, "等价（可签核）", fc="#E8F5EE", ec=ACCENT, fs=8.6)
    _rbox(ax, 5.95, 1.95, 2.0, 0.58, "不等价：给出反例", fc="#FBE3E0", ec=SECONDARY, fs=8.6)
    _arr(ax, (5.27, 2.9), (5.93, 3.24))
    _arr(ax, (5.27, 2.55), (5.93, 2.24))
    ax.text(8.15, 3.29, "两侧功能一致 → 综合没改功能", fontsize=7.8, color=ACCENT, va="center")
    ax.text(8.15, 2.24, "从反例回溯：约束、映射还是真 bug", fontsize=7.8, color=SECONDARY, va="center")

    ax.axhline(1.55, color=OKABE_ITO["grey"], lw=0.8, ls=":")
    steps = ["1 读入设计\nRTL + 门级网表", "2 映射比较点\n寄存器 / 输出配对", "3 逻辑锥展开\n向后追到 DFF / 输入",
             "4 BDD / SAT 求解\n两侧锥是否恒等", "5 报告结果\n等价或最小反例"]
    x0, w, gap = 0.3, 1.72, 0.14
    for i, s in enumerate(steps):
        x = x0 + i * (w + gap)
        _rbox(ax, x, 0.5, w, 0.72, s, fc="#F7F9FC", ec=PRIMARY, fs=7.4)
        if i < len(steps) - 1:
            _arr(ax, (x + w + 0.01, 0.86), (x + w + gap - 0.01, 0.86))
    ax.text(0.3, 1.33, "关键步骤：比较点对不上就先补 match，否则后面展开的锥没有意义", fontsize=7.8,
            color="#555555", va="center")
    return save(fig, "4.24", "ec-rtl2gate-flow", output_dir)


def _neq_triage(output_dir: Path | None) -> Path:
    """3.6 常见不等价原因：失败点排查决策树，每支标出对应的 report 命令。"""
    items = [
        ("start", "verify 报失败点 / 未验证点\\n先看 report_unmatched_points", "start"),
        ("q1", "① 未映射点清零？", "decision"),
        ("fix1", "手动建立对应 → 重新 match\\n看 report_unmatched_points", "box"),
        ("q2", "② 两侧约束一致？", "decision"),
        ("fix2", "补齐 set_constant / set_clock_group / 黑盒版本\\n看 report_constants、report_black_boxes", "box"),
        ("q3", "③ 有已知结构差异？", "decision"),
        ("fix3", "加 setup：FSM 提取、用户匹配\\n看 report_failing_points 的反例", "box"),
        ("bug", "④ 判定为真 bug", "box"),
        ("act", "改 RTL 或综合脚本 → 重跑 verify", "end"),
    ]
    nodes = flow_nodes(items)
    edges = [
        ("start", "q1"),
        ("q1", "fix1", "有"),
        ("q1", "q2", "没有"),
        ("fix1", "q2", "补齐后", {"style": "dashed"}),
        ("q2", "fix2", "不一致"),
        ("q2", "q3", "一致"),
        ("fix2", "q3", "补齐后", {"style": "dashed"}),
        ("q3", "fix3", "是（黑盒 / CDC / FSM 编码）"),
        ("q3", "bug", "否"),
        ("fix3", "act", "加 setup 后仍失败", {"style": "dashed"}),
        ("bug", "act"),
    ]
    src = dot_graph(nodes, edges, rankdir="TB",
                    graph_attrs={"nodesep": 0.32, "ranksep": 0.36, "label": "失败点排查顺序：先映射，再约束，再已知差异，最后才判真 bug",
                                 "labelloc": "t", "fontsize": 13})
    return save_dot(src, "4.24", "neq-triage-tree", output_dir)


def _formality_script_map(output_dir: Path | None) -> Path:
    """3.7 Formality 脚本：每条命令对应流程的哪一步。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=4.8)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.text(0.15, 5.1, "Formality 脚本：左边是流程步骤，右边是这一步用到的命令", fontsize=10.4,
            fontweight="bold", color="#333333", va="top")

    rows = [
        ("① 读入 Golden（参考 RTL）", "read_sverilog -r { fifo_ctrl.sv arbiter.sv top_module.sv }",
         "set_top r:/WORK/top_module", "#E8F5EE", ACCENT),
        ("② 读入 Revised（综合网表）", "read_db -tech_library { ./lib/saed32.lib }",
         "read_verilog -n { ../syn/output/top_module_netlist.v }   set_top n:/WORK/top_module", "#FFF4E0", SECONDARY),
        ("③ 加约束", "set_constant r:/WORK/top_module/scan_mode 0   set_constant n:/WORK/top_module/scan_mode 0",
         "set_clock_group -name clk_dft -async { clk scan_clk }", "#FFF6CC", ORANGE),
        ("④ 配对比较点", "match", "report_unmatched_points > unmatched.rpt", "#EAF2F8", PRIMARY),
        ("⑤ 验证", "set verification_timeout_limit 0", "verify", "#EAF2F8", PRIMARY),
        ("⑥ 看报告", "report_pass_points / report_failing_points",
         "report_aborted_points / report_unverified_points", "#F4F4F4", GREY),
    ]
    top, step = 4.72, 0.74
    for i, (name, cmd1, cmd2, fc, ec) in enumerate(rows):
        y = top - i * step
        _rbox(ax, 0.25, y - 0.52, 2.35, 0.56, name, fc=fc, ec=ec, fs=8.4)
        _rbox(ax, 2.75, y - 0.52, 7.4, 0.56, "", fc="#FCFCFC", ec="#BBBBBB", lw=0.9)
        ax.text(2.86, y - 0.23, cmd1, ha="left", va="center", fontsize=7.6, family="monospace", color="#333333")
        ax.text(2.86, y - 0.43, cmd2, ha="left", va="center", fontsize=7.6, family="monospace", color="#555555")
        _arr(ax, (2.62, y - 0.24), (2.73, y - 0.24), color="#999999", lw=1.0)
    ax.text(0.25, 0.16, "命令顺序有依赖：两侧都读完才能 match，约束要在 verify 前设好；报告别只看 pass，未验证与中止的点要单独处理",
            fontsize=7.8, color="#555555", va="center")
    return save(fig, "4.24", "ec-formality-script", output_dir)


def _fifo_walk(output_dir: Path | None) -> Path:
    """走一遍：FIFO 控制器 RTL 与综合网表的等价性检查，从未映射点到失败反例。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=4.6)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 4.8)
    ax.axis("off")
    ax.text(0.15, 4.7, "走一遍：FIFO 控制器 RTL vs 综合网表，从读入到定位一个失败点", fontsize=10.4,
            fontweight="bold", color="#333333", va="top")

    cols = [
        ("① 读入两侧", "r:/WORK/top_module 读 RTL\nn:/WORK/top_module 读网表\n工艺库 saed32.lib", "#E8F5EE", ACCENT),
        ("② 加约束", "两侧 scan_mode 设 0\nclk 与 scan_clk\n声明为异步时钟", "#FFF6CC", ORANGE),
        ("③ match", "report_unmatched_points\n2 个状态寄存器\n因综合改名没配上", "#FFF4E0", SECONDARY),
        ("④ 手动对应后 verify", "重新 match 后未映射点 0\nSAT 逐点证明逻辑锥\n1 个比较点报不等价", "#EAF2F8", PRIMARY),
        ("⑤ 看失败点", "反例：full && wr_en 时\nrd_ptr 次态不同\n网表把异步复位同步化了", "#FBE3E0", SECONDARY),
    ]
    x0, w, gap = 0.25, 1.9, 0.12
    for i, (name, body, fc, ec) in enumerate(cols):
        x = x0 + i * (w + gap)
        _rbox(ax, x, 2.55, w, 1.65, "", fc=fc, ec=ec, lw=1.3)
        ax.text(x + w / 2, 3.98, name, ha="center", va="center", fontsize=8.4, color=ec, fontweight="bold")
        ax.text(x + w / 2, 3.15, body, ha="center", va="center", fontsize=7.4, color="#333333", linespacing=1.5)
        if i < len(cols) - 1:
            _arr(ax, (x + w + 0.01, 3.37), (x + w + gap - 0.01, 3.37))

    _rbox(ax, 0.25, 0.5, 9.95, 1.6, "", fc="#F7FBF8", ec=ACCENT, lw=1.2)
    ax.text(0.45, 1.78, "结果与结论", fontsize=8.8, color=ACCENT, va="center", fontweight="bold")
    ax.text(0.45, 1.33, "1. 未映射点清零后才看失败点：2 个状态寄存器按功能手动建立对应，重新 match 后为 0。",
            fontsize=7.8, color="#333333", va="center")
    ax.text(0.45, 1.0, "2. 唯一失败点：反例显示 full && wr_en 时 rd_ptr 次态不同；追查是网表把异步复位分支同步化，属真实差异。",
            fontsize=7.8, color="#333333", va="center")
    ax.text(0.45, 0.67, "3. 反馈综合脚本修正后重跑：全部比较点 PASS；检查点：未映射点 0、两侧约束一致、反例输入合法、别把“未验证”当“通过”。",
            fontsize=7.8, color="#333333", va="center")
    return save(fig, "4.24", "ec-fifo-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(EC_DOT, "4.24", "ec-flow", output_dir),
        _stages(output_dir),
        _models_phi(output_dir),
        _formal_vs_sim_space(output_dir),
        _family_tree(output_dir),
        _logic_cone(output_dir),
        _rtl2rtl_diffs(output_dir),
        _rtl2gate_flow(output_dir),
        _neq_triage(output_dir),
        _formality_script_map(output_dir),
        _fifo_walk(output_dir),
    ]
