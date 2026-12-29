"""4.26 形式验证（三）：定理证明链条与一条 SVA 的三种用法。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.26"]

PROOF_CHAIN = r"""
digraph proof {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.42;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.16,0.08", fontsize=10.5];
  edge [color="#333333", penwidth=1.2, arrowsize=0.7, fontsize=9];

  axiom [label="公理与定义 Γ\n规格、数据类型"];
  rule  [label="推理规则\n归纳 / 重写 / 展开", fillcolor="#FFF4E0", color="#D55E00"];
  lemma [label="中间引理\n每条单独可检"];
  goal  [label="目标 φ\n设计性质成立", fillcolor="#E8F5EE", color="#009E73"];

  kernel [label="证明内核：逐步检查，不接受“显然”", shape=box, style="rounded,filled", fillcolor="#F2F2F2", color="#777777", fontsize=10];

  axiom -> rule -> lemma -> goal;
  kernel -> rule [style=dashed, color="#999999", label="校验"];
  kernel -> lemma [style=dashed, color="#999999"];
  kernel -> goal [style=dashed, color="#999999"];
}
"""


def _sva_three_uses(output_dir: Path | None) -> Path:
    """同一条 SVA 属性在仿真、形式证明与覆盖中的三种角色。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=9):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.04",
                facecolor=fc, edgecolor=ec, linewidth=1.4,
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    box(3.55, 2.25, 2.9, 0.85,
        "同一段 SVA 属性\nassert / assume / cover", "#FFF4E0", SECONDARY, 10)
    ax.text(5.0, 4.75, "一条属性，三种用法", fontsize=11.5,
            fontweight="bold", color="#333333", ha="center")

    targets = [
        (0.35, 0.55, "仿真中 assert\n每个时钟沿抽查\n出错即报错", "#EAF2F8", PRIMARY),
        (3.55, 0.55, "形式工具中 assert\n当证明目标\n全空间推到成立", "#E8F5EE", ACCENT),
        (6.75, 0.55, "仿真/形式中 cover\n统计是否发生\n衡量激励是否到位", "#F5E6F0", OKABE_ITO["reddish_purple"]),
    ]
    for x, y, text, fc, ec in targets:
        box(x, y, 2.9, 0.95, text, fc, ec, 8.8)
        ax.add_patch(
            FancyArrowPatch(
                (5.0, 2.2), (x + 1.45, y + 0.98),
                arrowstyle="-|>", color="#555555", linewidth=1.2,
                mutation_scale=11, connectionstyle="arc3,rad=0.05",
            )
        )

    box(0.35, 3.55, 9.3, 0.62,
        "assume 是前提：约束输入空间，但也可能把真 bug 一起挡在门外",
        "#F2F2F2", "#777777", 9)
    ax.text(5.0, 0.15, "写法相同，验证强度不同：抽查、穷举证明、覆盖统计",
            ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "4.26", "sva-three-uses", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.26）：HOL 量化层次、三种证明器对照、符号仿真对比与代价、
# 符号传播、BDD DAG、SVA 三类断言、assume/assert/cover 集合、
# 走一遍 req->grant、断言质量度量、AXI4 SVA 波形
# ---------------------------------------------------------------------------

import numpy as np
from primitives import GREEN, GREY, ORANGE, panel_grid, save, timing


def _rbox(ax, x, y, w, h, text, fc="white", ec=PRIMARY, fs=8.4, lw=1.2, ls="-", color="#333333"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color,
                linespacing=1.4)


def _arr(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0, ms=10):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, color=color, linewidth=lw,
                        linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad)
    )


def _hol_levels(output_dir: Path | None) -> Path:
    """1.2 高阶逻辑：一阶只能量化个体变量，高阶还能量化谓词与函数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.2)

    ax1.set_xlim(0, 6.6)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.text(0.05, 6.1, "能对什么说“对所有 / 存在”", fontsize=10.2, fontweight="bold",
             color="#333333", va="top")
    rows = [
        (4.35, "一阶逻辑", "只能量化个体变量", r"$\forall x.\; P(x)$",
         "x 是某一个具体对象，P 是一条固定规则", "#EAF2F8", PRIMARY),
        (2.55, "高阶逻辑", "可以量化谓词", r"$\forall P.\; P(x) \to Q(x)$",
         "P 是整条判断规则，可被整体替换", "#E8F5EE", GREEN),
        (0.75, "高阶逻辑", "还可以量化函数", r"$\exists f.\; \forall x.\; f(x) = g(x)$",
         "f 是整张输入到输出的映射表", "#FFF4E0", ORANGE),
    ]
    for y, tag, sub, expr, note, fc, ec in rows:
        _rbox(ax1, 0.1, y, 5.15, 1.4, "", fc=fc, ec=ec)
        ax1.text(0.3, y + 1.1, tag, fontsize=9.0, color=ec, va="center", fontweight="bold")
        ax1.text(1.35, y + 1.1, sub, fontsize=8.4, color="#333333", va="center")
        ax1.text(0.3, y + 0.66, expr, fontsize=10.2, color="#333333", va="center")
        ax1.text(0.3, y + 0.24, note, fontsize=7.8, color="#555555", va="center")
    _arr(ax1, (5.65, 1.2), (5.65, 5.7), color=GREY, lw=1.3, ms=11)
    ax1.text(6.0, 3.45, "表\n达\n能\n力\n增\n强", ha="center", va="center", fontsize=8.4,
             color="#555555", linespacing=1.2)

    ax2.set_xlim(0, 6.6)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.text(0.05, 6.1, "同一个加法器在 HOL 里的写法", fontsize=10.2, fontweight="bold",
             color="#333333", va="top")
    blocks = [
        (4.35, "#F4F4F4", GREY, "① 定义：把电路写成逻辑函数", [
            "DEFINE adder(a:bool, b:bool, cin:bool) =",
            "  (sum = a XOR b XOR cin,",
            "   cout = (a AND b) OR (b AND cin) OR (a AND cin))",
        ]),
        (2.55, "#EAF2F8", PRIMARY, "② 目标：要证的就是这条等式", [
            "GOAL: FORALL (a:n_word) (b:n_word):",
            "  ripple_adder(a, b, 0) = (a + b)",
        ]),
        (0.75, "#E8F5EE", GREEN, "③ 为什么必须用高阶", [
            "FORALL 直接量化了两个 n 位字 a、b，",
            "位宽 n 取多少都成立：参数化设计一次证完。",
        ]),
    ]
    for y, fc, ec, title, lines in blocks:
        _rbox(ax2, 0.1, y, 6.35, 1.4, "", fc=fc, ec=ec)
        ax2.text(0.28, y + 1.1, title, fontsize=8.6, color=ec, va="center", fontweight="bold")
        for k, line in enumerate(lines):
            ax2.text(0.28, y + 0.72 - k * 0.26, line, fontsize=7.4, color="#333333", va="center")
    return save(fig, "4.26", "hol-quantify-levels", output_dir)


def _provers_side_by_side(output_dir: Path | None) -> Path:
    """1.3 定理证明器：Coq / HOL Light / Isabelle 写同一条全加器正确性定理。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=5.0)
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 9.2)
    ax.axis("off")
    ax.text(0.1, 9.15, "三家证明器写同一条“全加器正确”定理：骨架相同，语法不同",
            fontsize=10.8, fontweight="bold", color="#333333", va="top")

    col_x = [1.55, 5.25, 8.95]
    col_w = 3.55
    heads = [
        ("Coq", "归纳构造演算，交互式", PRIMARY, "#EAF2F8"),
        ("HOL Light", "经典高阶逻辑，OCaml 脚本", GREEN, "#E8F5EE"),
        ("Isabelle/HOL", "通用证明器，结构化证明", ORANGE, "#FFF4E0"),
    ]
    for (name, sub, ec, fc), x in zip(heads, col_x):
        _rbox(ax, x, 7.55, col_w, 0.78, "", fc=fc, ec=ec)
        ax.text(x + col_w / 2, 8.11, name, ha="center", va="center", fontsize=9.6,
                color=ec, fontweight="bold")
        ax.text(x + col_w / 2, 7.78, sub, ha="center", va="center", fontsize=7.6, color="#555555")

    rows = [
        (5.25, 1.95, "定义", "先定义函数或数据类型", [
            ["Fixpoint ripple_carry_adder", "  (a b : list bool) (cin : bool)", "  : list bool * bool := ..."],
            ["SUM(a,b,cin) = (a <=> b <=> cin)", "CARRY(a,b,cin) = (a /\\ b)", "  \\/ (b /\\ cin) \\/ (a /\\ cin)"],
            ["definition full_adder ::", "  \"bool => bool => bool => bool x bool\"", "  where \"full_adder a b cin = ...\""],
        ]),
        (2.95, 1.95, "定理", "再说清要证什么", [
            ["Theorem adder_correct :", "  forall (a b : nat),", "  nat_of_bool_list (...) = (a+b) mod (2^n)"],
            ["prove (`!a b cin.", "  SUM(a,b,cin) = (a <=> b <=> cin) /\\", "  CARRY(a,b,cin) = ...`, ...)"],
            ["theorem full_adder_correct:", "  assumes \"bitval a + bitval b + ... < 4\"", "  shows \"fst (full_adder a b cin) <-> ...\""],
        ]),
        (0.65, 1.95, "证明", "最后给可机检的策略", [
            ["Proof.", "  induction a, b; simpl.", "Qed."],
            ["REPEAT GEN_TAC THEN", "REWRITE_TAC[SUM; CARRY] THEN", "BOOL_TAC"],
            ["proof -", "  (* 展开定义、按位分类讨论 *)", "qed"],
        ]),
    ]
    for y, h, tag, sub, cells in rows:
        ax.text(0.72, y + h * 0.68, tag, ha="center", va="center", fontsize=9.6,
                color="#333333", fontweight="bold")
        ax.text(0.72, y + h * 0.3, sub, ha="center", va="center", fontsize=6.8, color="#777777")
        for (name, _, ec, fc), x, lines in zip(heads, col_x, cells):
            _rbox(ax, x, y, col_w, h, "", fc=fc, ec=ec, lw=1.1)
            for k, line in enumerate(lines):
                ax.text(x + 0.12, y + h - 0.36 - k * 0.46, line, fontsize=6.9, color="#333333",
                        va="center")
    ax.text(0.1, 0.18, "三家都是“证明助手”：人写策略、工具逐步机检每一步；换工具只改语法，"
                       "不变的是 定义 $\\to$ 定理陈述 $\\to$ 证明策略 这三步。",
            fontsize=8.4, color="#555555", va="center")
    return save(fig, "4.26", "provers-side-by-side", output_dir)


def _symsim_two_ways(output_dir: Path | None) -> Path:
    """2.1 符号仿真原理：左传统仿真一次算一个值，右符号仿真一次算一条覆盖 8 种组合的表达式。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=4.5)

    cells = [("000", "0"), ("001", "1"), ("010", "0"), ("011", "1"),
             ("100", "0"), ("101", "1"), ("110", "1"), ("111", "1")]

    def grid_cells(ax, on):
        for i, (inp, out) in enumerate(cells):
            col, row = i % 4, i // 4
            x0 = 0.35 + col * 1.45
            y0 = 1.45 - row * 0.72
            hit = i in on
            fc = "#E8F5EE" if hit else "#F5F5F5"
            ec = GREEN if hit else "#CCCCCC"
            ax.add_patch(Rectangle((x0, y0), 1.33, 0.6, facecolor=fc, edgecolor=ec,
                                   lw=1.4 if hit else 0.9))
            ax.text(x0 + 0.665, y0 + 0.3, inp + " : " + out, ha="center", va="center",
                    fontsize=8.2, color="#333333" if hit else "#999999")

    def gate_chain(ax, in_labels, in_fc, in_ec):
        for (x, y, t) in ((0.35, 4.95, in_labels[0]), (0.35, 4.25, in_labels[1]),
                          (0.35, 3.05, in_labels[2])):
            _rbox(ax, x, y, 1.0, 0.55, t, fc=in_fc, ec=in_ec, fs=9.4)
        _rbox(ax, 1.95, 4.5, 1.15, 0.7, "AND", fc="white", ec=PRIMARY, fs=8.6)
        _rbox(ax, 3.6, 4.0, 1.05, 0.7, "OR", fc="white", ec=PRIMARY, fs=8.6)
        _arr(ax, (1.38, 5.22), (1.93, 4.95))
        _arr(ax, (1.38, 4.52), (1.93, 4.75))
        _arr(ax, (3.12, 4.85), (3.58, 4.5))
        _arr(ax, (1.38, 3.32), (3.58, 4.15), rad=-0.12)

    ax1.set_xlim(0, 6.1)
    ax1.set_ylim(0, 6.4)
    ax1.axis("off")
    ax1.text(0.05, 6.3, "传统仿真：给输入填一个具体 0/1", fontsize=9.8, fontweight="bold",
             color="#333333", va="top")
    gate_chain(ax1, ["a = 1", "b = 0", "c = 1"], "#EAF2F8", PRIMARY)
    _arr(ax1, (4.67, 4.35), (4.98, 4.35))
    _rbox(ax1, 5.0, 4.0, 0.95, 0.7, "y = 1", fc="#E8F5EE", ec=GREEN, fs=8.8)
    ax1.text(0.35, 2.62, "8 种输入组合里，这次只算了 1 种：", fontsize=8.2, color="#555555", va="center")
    grid_cells(ax1, {5})
    ax1.text(0.35, 0.5, "覆盖 1 / 8", fontsize=9.2, color=SECONDARY, va="center")

    ax2.set_xlim(0, 6.1)
    ax2.set_ylim(0, 6.4)
    ax2.axis("off")
    ax2.text(0.05, 6.3, "符号仿真：给输入填未知数，一次算出整张表", fontsize=9.8,
             fontweight="bold", color="#333333", va="top")
    gate_chain(ax2, [r"$x_a$", r"$x_b$", r"$x_c$"], "#FFF4E0", ORANGE)
    _arr(ax2, (4.67, 4.35), (4.83, 4.35))
    _rbox(ax2, 4.85, 3.7, 1.15, 1.3, r"$y = (x_a \wedge x_b)$" "\n" r"$\vee\; x_c$",
          fc="#E8F5EE", ec=GREEN, fs=8.4)
    ax2.text(0.35, 2.62, "8 种输入组合被这一条表达式全部覆盖：", fontsize=8.2, color="#555555",
             va="center")
    grid_cells(ax2, set(range(8)))
    ax2.text(0.35, 0.5, "覆盖 8 / 8（位宽每加 1，翻一倍）", fontsize=9.2, color=GREEN, va="center")
    return save(fig, "4.26", "symsim-concrete-vs-symbolic", output_dir)


def _sim_vs_symsim_cost(output_dir: Path | None) -> Path:
    """2.2 与传统仿真的区别：一次覆盖多少输入，以及表达式随深度的增长。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8)

    ax1.bar([0, 1], [1, 8], width=0.5, color=[PRIMARY, ORANGE])
    ax1.set_xticks([0, 1], ["传统仿真", "符号仿真"])
    ax1.set_ylim(0, 9.6)
    ax1.set_ylabel("一次运行覆盖的输入组合数")
    ax1.set_title("3 位输入共 8 种组合：一次运行覆盖多少", fontsize=9.8)
    ax1.text(0, 1.35, "1 / 8", ha="center", fontsize=9.5, color=PRIMARY)
    ax1.text(1, 8.35, "8 / 8", ha="center", fontsize=9.5, color=ORANGE)
    ax1.text(0.5, 5.4, "n 位输入共 $2^n$ 种：\n传统仿真要跑 $2^n$ 次", ha="center",
             fontsize=8.4, color="#555555")
    ax1.grid(True, axis="y", ls="--")

    d = np.arange(1, 9)
    ax2.semilogy(d, 2.0 ** d, "o-", color=ORANGE, ms=4, label="符号表达式项数（约 $2^d$）")
    ax2.semilogy(d, np.ones_like(d), "s-", color=PRIMARY, ms=4, label="传统仿真：始终 1 个值")
    ax2.annotate("深度 8：约 256 项", xy=(8, 256), xytext=(4.7, 2.4), fontsize=8.4,
                 color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlabel("电路深度 d（级数）")
    ax2.set_ylabel("项数（对数刻度）")
    ax2.set_title("代价：符号表达式随深度指数膨胀", fontsize=9.8)
    ax2.grid(True, which="both", ls="--")
    ax2.legend(frameon=False, fontsize=7.6, loc="upper left")
    return save(fig, "4.26", "sim-vs-symsim-cost", output_dir)


def _symsim_propagation(output_dir: Path | None) -> Path:
    """2.3 符号变量的传播：每个门把输入表达式拼起来，层数一多表达式指数膨胀。"""
    fig, (ax1, ax2) = panel_grid(
        2, width=4.9, height=4.1, gridspec_kw={"width_ratios": [1.8, 1.0], "wspace": 0.12}
    )
    ax1.set_xlim(0, 11.2)
    ax1.set_ylim(0, 6.6)
    ax1.axis("off")
    ax1.text(0.1, 6.5, "每个节点上都挂着一个越拼越长的布尔表达式", fontsize=10.0,
             fontweight="bold", color="#333333", va="top")

    for y, t in ((5.5, r"$x_1$"), (4.7, r"$x_2$"), (3.4, r"$x_3$"), (2.4, r"$x_4$")):
        _rbox(ax1, 0.2, y, 0.8, 0.5, t, fc="#FFF4E0", ec=ORANGE, fs=9.0)
    _rbox(ax1, 1.9, 4.85, 0.95, 0.55, "AND", fc="white", ec=PRIMARY, fs=8.2)
    _rbox(ax1, 1.9, 3.4, 0.95, 0.55, "NOT", fc="white", ec=PRIMARY, fs=8.2)
    _rbox(ax1, 1.9, 2.4, 0.95, 0.55, "XOR", fc="white", ec=PRIMARY, fs=8.2)
    _rbox(ax1, 4.7, 3.9, 0.95, 0.55, "OR", fc="white", ec=PRIMARY, fs=8.2)
    _rbox(ax1, 4.7, 1.85, 0.95, 0.55, "MUX", fc="white", ec=PRIMARY, fs=8.2)
    _rbox(ax1, 8.6, 3.4, 0.95, 0.55, "XOR", fc="#E8F5EE", ec=GREEN, fs=8.2)

    ax1.text(2.95, 5.2, "x1 AND x2", fontsize=7.2, color="#333333", va="center")
    ax1.text(2.95, 3.15, "NOT x3", fontsize=7.2, color="#333333", va="center")
    ax1.text(2.95, 2.67, "x3 XOR x4", fontsize=7.2, color="#333333", va="center")
    ax1.text(4.7, 3.55, "(x1 AND x2) OR (NOT x3)", fontsize=7.2, color="#333333", va="center")
    ax1.text(4.7, 1.5, "((x3 XOR x4) AND (x1 AND x2))", fontsize=7.0, color="#333333", va="center")
    ax1.text(4.7, 1.22, "OR (NOT (x3 XOR x4) AND (NOT x3))", fontsize=7.0, color="#333333", va="center")
    ax1.text(8.6, 3.1, "g4 XOR g5", fontsize=7.2, color=GREEN, va="center")
    ax1.text(8.6, 2.82, "展开后约 93 个字符", fontsize=7.2, color=GREEN, va="center")

    _arr(ax1, (1.02, 5.75), (1.88, 5.15))
    _arr(ax1, (1.02, 4.95), (1.88, 5.05))
    _arr(ax1, (1.02, 3.65), (1.88, 3.65))
    _arr(ax1, (1.02, 3.58), (1.88, 2.55))
    _arr(ax1, (1.02, 2.65), (1.88, 2.65))
    _arr(ax1, (2.87, 4.93), (4.68, 4.28))
    _arr(ax1, (2.87, 3.65), (4.68, 4.05))
    _arr(ax1, (2.6, 4.83), (4.68, 2.2), rad=0.06)
    _arr(ax1, (2.87, 2.55), (4.68, 2.1))
    _arr(ax1, (5.67, 4.17), (8.58, 3.88))
    _arr(ax1, (5.67, 2.12), (8.58, 3.45))
    ax1.text(0.1, 0.45, "MUX 展开成 (s AND a) OR (NOT s AND b)：共享的子表达式每被引用一次就要重写一遍",
             fontsize=7.8, color="#555555", va="center")

    layers = ["输入", "第1层", "第2层", "第3层", "第4层"]
    vals = [2, 9, 24, 64, 93]
    ax2.bar(layers, vals, width=0.55, color=[GREY, PRIMARY, PRIMARY, ORANGE, ORANGE])
    for i, v in enumerate(vals):
        ax2.text(i, v + 2.5, str(v), ha="center", fontsize=8.4, color="#333333")
    ax2.set_ylim(0, 110)
    ax2.set_ylabel("最长表达式的字符数")
    ax2.set_title("逐层变长：深度 20 就是百万级", fontsize=9.6)
    ax2.grid(True, axis="y", ls="--")
    ax2.tick_params(axis="x", labelsize=8.2)
    return save(fig, "4.26", "symsim-propagation", output_dir)


def _bdd_dag(output_dir: Path | None) -> Path:
    """2.4 BDD：f = (x1 AND x2) OR (x3 AND x4) 的约简有序 BDD（左）与真值表（右）。"""
    from matplotlib.patches import Circle, FancyArrowPatch

    from primitives import heatmap

    fig, (ax1, ax2) = panel_grid(
        2, width=5.0, height=4.4, gridspec_kw={"width_ratios": [1.25, 1.0], "wspace": 0.1}
    )
    ax1.set_xlim(0, 6.6)
    ax1.set_ylim(0, 6.6)
    ax1.axis("off")
    ax1.text(0.05, 6.5, "约简有序 BDD：同构子图只留一份", fontsize=10.0, fontweight="bold",
             color="#333333", va="top")

    nodes = {
        "x1": (3.3, 5.35),
        "x2": (4.75, 4.05),
        "x3": (1.95, 4.05),
        "x4": (1.95, 2.65),
        "T": (4.3, 1.15),
        "F": (0.7, 1.15),
    }
    edges = [
        ("x1", "x3", "0", True, (2.35, 4.78)),
        ("x1", "x2", "1", False, (4.38, 4.78)),
        ("x2", "x3", "0", True, (3.35, 4.3)),
        ("x2", "T", "1", False, (4.92, 2.6)),
        ("x3", "F", "0", True, (0.98, 2.6)),
        ("x3", "x4", "1", False, (2.28, 3.35)),
        ("x4", "F", "0", True, (0.98, 1.9)),
        ("x4", "T", "1", False, (3.45, 1.9)),
    ]
    for src, dst, lab, dashed, (lx, ly) in edges:
        ax1.add_patch(
            FancyArrowPatch(
                nodes[src], nodes[dst], arrowstyle="-|>", mutation_scale=9,
                color=GREY if dashed else "#333333", linewidth=1.1,
                linestyle="--" if dashed else "-", shrinkA=12, shrinkB=12,
            )
        )
        ax1.text(lx, ly, lab, fontsize=8.0, color="#555555", ha="center", va="center")

    for name, (x, y) in nodes.items():
        if name in ("T", "F"):
            fc, ec = ("#E8F5EE", GREEN) if name == "T" else ("#FBE3E0", SECONDARY)
            ax1.add_patch(Circle((x, y), 0.33, facecolor=fc, edgecolor=ec, lw=1.4))
            ax1.text(x, y, name, ha="center", va="center", fontsize=9.4, color=ec,
                     fontweight="bold")
        else:
            ax1.add_patch(Circle((x, y), 0.38, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.4))
            ax1.text(x, y, r"$" + name[0] + "_" + name[1] + r"$", ha="center", va="center",
                     fontsize=8.8, color=PRIMARY)
    ax1.text(0.05, 0.62, "虚线 = 该变量取 0，实线 = 取 1；变量按 $x_1 \\to x_2 \\to x_3 \\to x_4$ 顺序出现",
             fontsize=7.8, color="#555555", va="center")
    ax1.text(0.05, 0.25, "$x_3 \\to x_4$ 子图被两条 0 边共享，只画一份（合并同构子图）",
             fontsize=7.8, color="#555555", va="center")

    grid = [[0] * 4 for _ in range(4)]
    texts = [["0"] * 4 for _ in range(4)]
    texts[3] = ["1"] * 4
    texts[0][3] = texts[1][3] = texts[2][3] = "1"
    colors = ["#CFEBD9" if v else "#FFFFFF" for row in texts for v in [int(x) for x in row]]
    heatmap(ax2, grid, rows=["x1x2=00", "01", "10", "11"], cols=["x3x4=00", "01", "10", "11"],
            cell_colors=colors, texts=texts, fontsize=8.6)
    ax2.set_title("f 的真值表：x1=x2=1 整行为 1，其余行看 x3、x4", fontsize=9.6)
    ax2.tick_params(labelsize=8.2)
    return save(fig, "4.26", "bdd-dag-f", output_dir)


def _sva_kinds(output_dir: Path | None) -> Path:
    """3.1 SVA 断言深入：立即/并发/覆盖断言在同一波形上的检查点，以及 [*4] 重复序列。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.4, gridspec_kw={"wspace": 0.34})

    rows1 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1},
        {"name": "req", "kind": "levels", "levels": [(0, 2, 0), (2, 5, 1), (5, 8, 0)]},
        {"name": "grant", "kind": "levels", "levels": [(0, 3, 0), (3, 4, 1), (4, 8, 0)]},
        {"name": "valid", "kind": "levels", "levels": [(0, 2, 0), (2, 3, 1), (3, 4, 0), (4, 5, 1), (5, 8, 0)]},
        {"name": "ready", "kind": "levels", "levels": [(0, 4, 0), (4, 7, 1), (7, 8, 0)]},
    ]
    timing(ax1, rows1, t_max=8, lane_h=0.9, level=0.3,
           marks=[(2, "valid 拉高"), (4, "ready 到位")],
           phases=[(2, 5, "并发断言窗口 ##[1:3]（第 3 到 5 拍）", "#EAF2F8")])
    ax1.set_title("立即断言逐拍查、并发断言看窗口、cover 只统计", fontsize=9.6)
    ax1.set_xlabel("时钟周期（拍）")

    rows2 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 13, "period": 1},
        {"name": "wr_en", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 13, 0)]},
        {"name": "burst_done", "kind": "levels", "levels": [(0, 10, 0), (10, 11, 1), (11, 13, 0)]},
    ]
    timing(ax2, rows2, t_max=13, lane_h=0.9, level=0.3,
           marks=[(1, "开始"), (5, "4 拍结束"), (10, "##5 后")],
           phases=[(1,5, "wr_en[*4]：连续 4 拍为 1", "#FFF4E0")])
    ax2.annotate("", xy=(10, -2.5), xytext=(5, -2.5),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0))
    ax2.text(7.5, -2.34, "再等 5 拍（##5）", ha="center", fontsize=7.8, color=ORANGE)
    ax2.set_title("sequence s_burst：##1 wr_en[*4] 要连续 4 拍", fontsize=9.6)
    ax2.set_xlabel("时钟周期（拍）")
    return save(fig, "4.26", "sva-three-kinds-timing", output_dir)


def _assume_assert_cover_space(output_dir: Path | None) -> Path:
    """3.2 断言与形式验证的结合：assume 划出的输入空间、assert 目标、cover 非空与两种假通过。"""
    from matplotlib.patches import Circle, Ellipse, Rectangle

    fig, (ax,) = panel_grid(1, width=10.2, height=4.8)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    _rbox(ax, 0.15, 0.45, 6.85, 5.65, "", fc="#FAFAFA", ec="#BBBBBB", lw=1.2)
    ax.text(0.32, 5.88, "全部可能的输入序列（n 位输入共 $2^n$ 条）", fontsize=8.4, color="#555555",
            va="center")
    _rbox(ax, 0.7, 1.0, 4.4, 4.5, "", fc="#E8F5EE", ec=GREEN, lw=1.3, ls="--")
    ax.text(0.85, 5.28, "assume：工具只在这块里找反例", fontsize=8.2, color=GREEN, va="center")
    _rbox(ax, 1.0, 1.45, 2.55, 3.0, "", fc="#EAF2F8", ec=PRIMARY, lw=1.2)
    ax.text(2.28, 3.7, "assert 成立\n工具报 proved", ha="center", va="center", fontsize=8.4,
            color=PRIMARY, linespacing=1.5)
    ax.add_patch(Circle((2.28, 2.2), 0.42, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2, ls="--"))
    ax.text(2.28, 2.2, "cover\n命中", ha="center", va="center", fontsize=7.0, color=ORANGE,
            linespacing=1.3)
    ax.text(1.05, 1.18, "cover 命中：性质真的触发过，证明不是空的", fontsize=7.4, color="#555555",
            va="center")
    ax.add_patch(Ellipse((4.3, 3.1), 1.45, 1.6, facecolor="#FBE3E0", edgecolor=SECONDARY, lw=1.3))
    ax.text(4.3, 3.1, "反例\n真 bug", ha="center", va="center", fontsize=7.8, color=SECONDARY,
            linespacing=1.4)
    ax.add_patch(Rectangle((5.3, 2.2), 1.4, 1.7, facecolor="#FDE6DC", edgecolor=SECONDARY,
                           lw=1.2, ls="--", hatch="//"))
    ax.text(6.0, 3.05, "被 assume\n切掉的\n真 bug", ha="center", va="center", fontsize=7.4,
            color=SECONDARY, linespacing=1.35,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))

    cards = [
        (3.6, "假通过 ①：assume 过强", PRIMARY, "#EAF2F8", [
            "把不该排除的输入也假设掉了：真 bug 落在",
            "assume 切掉的区域里，工具报 proved、仿真",
            "也抓不到。修法：逐条核对 assume 是否真的",
            "对所有环境都成立。",
        ]),
        (0.85, "假通过 ②：性质从不触发", ORANGE, "#FFF4E0", [
            "前提条件永远不成立（或 cover 从未命中），",
            "蕴含式真空成立，proved 只是一句空话。",
            "修法：用 cover 确认前提和结果都真的",
            "发生过。",
        ]),
    ]
    for y, title, ec, fc, lines in cards:
        _rbox(ax, 7.15, y, 4.9, 2.45, "", fc=fc, ec=ec, lw=1.2)
        ax.text(7.35, y + 2.1, title, fontsize=8.8, color=ec, fontweight="bold", va="center")
        for k, line in enumerate(lines):
            ax.text(7.35, y + 1.65 - k * 0.38, line, fontsize=7.8, color="#333333", va="center")
    return save(fig, "4.26", "assume-assert-cover-space", output_dir)


def _req_grant_walk(output_dir: Path | None) -> Path:
    """走一遍：req 到 grant 断言的六步流程，以及反例与修复后的波形。"""
    fig, (ax1, ax2) = panel_grid(
        2, width=4.9, height=4.6, gridspec_kw={"width_ratios": [0.95, 1.25], "wspace": 0.34}
    )
    ax1.set_xlim(0, 5.4)
    ax1.set_ylim(0, 6.6)
    ax1.axis("off")
    ax1.text(0.05, 6.5, "六步走完：抽查 + 穷举互补", fontsize=10.0, fontweight="bold",
             color="#333333", va="top")
    steps = [
        (4.55, 0.1, "1 写属性", "req |-> ##[1:3] grant", "#EAF2F8", PRIMARY),
        (4.55, 2.75, "2 仿真抽查", "500 条随机激励每拍检查", "#EAF2F8", PRIMARY),
        (2.85, 0.1, "3 形式证明", "同一属性当目标 + assume", "#E8F5EE", GREEN),
        (2.85, 2.75, "4 读结果", "proved 或反例波形", "#FFF4E0", ORANGE),
        (1.15, 0.1, "5 回灌复现", "反例写成定向用例", "#FFF4E0", ORANGE),
        (1.15, 2.75, "6 修复重跑", "改 RTL 后再证一次", "#E8F5EE", GREEN),
    ]
    for y, x, title, sub, fc, ec in steps:
        _rbox(ax1, x, y, 2.45, 0.95, "", fc=fc, ec=ec, lw=1.2)
        ax1.text(x + 0.14, y + 0.62, title, fontsize=8.6, color=ec, fontweight="bold", va="center")
        ax1.text(x + 0.14, y + 0.26, sub, fontsize=7.4, color="#333333", va="center")
    _arr(ax1, (2.57, 5.02), (2.73, 5.02))
    _arr(ax1, (3.975, 4.53), (1.3, 3.82), rad=0.0)
    _arr(ax1, (2.57, 3.32), (2.73, 3.32))
    _arr(ax1, (3.975, 2.83), (1.3, 2.12), rad=0.0, color=ORANGE)
    _arr(ax1, (2.57, 1.62), (2.73, 1.62))
    ax1.text(2.15, 4.22, "通过", fontsize=7.2, color="#555555", ha="center")
    ax1.text(2.75, 2.42, "反例波形", fontsize=7.2, color=ORANGE, ha="center")
    ax1.text(0.05, 0.5, "反例变成定向用例，修完 RTL 回到第 3 步重证", fontsize=7.8,
             color="#555555", va="center")

    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 7, "period": 1},
        {"name": "req", "kind": "levels", "levels": [(0, 1, 0), (1, 5, 1), (5, 7, 0)]},
        {"name": "grant 反例", "kind": "levels", "levels": [(0, 7, 0)], "color": SECONDARY},
        {"name": "grant 修复后", "kind": "levels", "levels": [(0, 2, 0), (2, 3, 1), (3, 7, 0)],
         "color": GREEN},
    ]
    timing(ax2, rows, t_max=7, lane_h=0.95, level=0.3,
           marks=[(2, "##1 最早允许"), (5, "窗口结束")],
           phases=[(2, 5, "req 拉高后的 ##[1:3] 窗口", "#EAF2F8")])
    ax2.set_title("反例：req 连续 4 拍为 1，grant 一直为 0", fontsize=9.6)
    ax2.set_xlabel("时钟周期（拍）")
    return save(fig, "4.26", "req-grant-walk", output_dir)


def _assert_metrics(output_dir: Path | None) -> Path:
    """3.3 断言质量度量：120 条 assert 的三种去向与 20 条 cover 的覆盖情况。"""
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = panel_grid(
        2, width=4.9, height=3.9, gridspec_kw={"width_ratios": [1.3, 1.0], "wspace": 0.12}
    )
    ax1.set_xlim(-22, 136)
    ax1.set_ylim(0, 5.4)
    ax1.axis("off")
    ax1.text(-21, 5.25, "120 条 assert 与 20 条 cover 的去向", fontsize=9.8, fontweight="bold",
             color="#333333", va="top")

    ax1.text(-4, 3.5, "assert", ha="right", va="center", fontsize=8.6, color="#333333")
    for start, width, fc, ec, txt, tx in (
        (0, 96, "#CFEBD9", GREEN, "96 已证明（proved）", 48),
        (96, 4, "#FBE3E0", SECONDARY, "", 0),
        (100, 20, "#EEEEEE", GREY, "", 0),
    ):
        ax1.add_patch(Rectangle((start, 3.2), width, 0.6, facecolor=fc, edgecolor=ec, lw=1.0))
        if txt:
            ax1.text(tx, 3.5, txt, ha="center", va="center", fontsize=8.0, color="#333333")
    ax1.text(97, 2.85, "4 反例", ha="center", va="center", fontsize=7.8, color=SECONDARY)
    ax1.text(113, 2.85, "20 未知", ha="center", va="center", fontsize=7.8, color="#555555")

    ax1.text(-4, 1.7, "cover", ha="right", va="center", fontsize=8.6, color="#333333")
    for start, width, fc, ec in (
        (0, 18, "#CFEBD9", GREEN),
        (18, 2, "#FBE3E0", SECONDARY),
    ):
        ax1.add_patch(Rectangle((start, 1.4), width, 0.6, facecolor=fc, edgecolor=ec, lw=1.0))
    ax1.text(9, 2.2, "18 已覆盖", ha="center", va="center", fontsize=7.8, color=GREEN)
    ax1.text(21, 1.05, "2 未覆盖", ha="left", va="center", fontsize=7.8, color=SECONDARY)
    ax1.text(-21, 0.35, "证明率 80% 不等于全过：4 条反例要改设计，20 条未知要加约束或拆小性质。",
             fontsize=7.8, color="#555555", va="center")

    ax2.set_xlim(0, 6.0)
    ax2.set_ylim(0, 5.4)
    ax2.axis("off")
    cards = [
        (4.1, "断言密度", "120 条 / 1000 行 = 0.12 条/行", "#EAF2F8", PRIMARY),
        (3.0, "证明率", "96 / 120 = 80%", "#E8F5EE", GREEN),
        (1.9, "覆盖断言比例", "18 / 20 = 90%", "#E8F5EE", GREEN),
        (0.8, "反例数", "4 条断言触发反例", "#FFF4E0", ORANGE),
    ]
    for y, name, val, fc, ec in cards:
        _rbox(ax2, 0.1, y, 5.8, 0.9, "", fc=fc, ec=ec)
        ax2.text(0.3, y + 0.62, name, fontsize=8.6, color=ec, va="center", fontweight="bold")
        ax2.text(0.3, y + 0.27, val, fontsize=8.4, color="#333333", va="center")
    return save(fig, "4.26", "assert-quality-metrics", output_dir)


def _axi_sva_waveform(output_dir: Path | None) -> Path:
    """3.4 SVA 实战：AXI4 写地址通道的 awvalid 保持、awaddr 稳定与 bvalid 响应窗口。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=10.0, height=4.2)
    rows = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 1},
        {"name": "awvalid", "kind": "levels", "levels": [(0, 1, 0), (1, 4, 1), (4, 7, 0), (7, 9, 1), (9, 12, 0)]},
        {"name": "awready", "kind": "levels", "levels": [(0, 3, 0), (3, 4, 1), (4, 12, 0)]},
        {"name": "awaddr", "kind": "levels", "levels": []},
        {"name": "bvalid", "kind": "levels", "levels": [(0, 5, 0), (5, 6, 1), (6, 12, 0)]},
    ]
    timing(ax, rows, t_max=12, lane_h=0.95, level=0.3,
           marks=[(3, "握手：awvalid && awready"), (5, "##2 后 bvalid"), (9, "awvalid 撤销：违例")],
           phases=[(1, 4, "合规：等 awready 时 awvalid 保持", "#E8F5EE"),
                   (7, 9, "违规：awready 未到就撤销 awvalid", "#FBE3E0")])
    for t0, t1, txt, fc in ((1, 4, "A0", "#EAF2F8"), (7, 9, "B1", "#FFF4E0")):
        ax.add_patch(Rectangle((t0, -3.05), t1 - t0, 0.4, facecolor=fc, edgecolor=PRIMARY, lw=1.0))
        ax.text((t0 + t1) / 2, -2.85, txt, ha="center", va="center", fontsize=8.0, color=PRIMARY)
    ax.plot([0, 1], [-2.85, -2.85], color=GREY, lw=1.0)
    ax.plot([4, 7], [-2.85, -2.85], color=GREY, lw=1.0)
    ax.plot([9, 12], [-2.85, -2.85], color=GREY, lw=1.0)
    ax.set_title("AXI4 写地址通道：awvalid 等 awready 时要保持；握手后 1 到 100 拍内要有 bvalid",
                 fontsize=9.8)
    ax.set_xlabel("时钟周期（拍）")
    return save(fig, "4.26", "axi-sva-waveform", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PROOF_CHAIN, "4.26", "theorem-proof-chain", output_dir),
        _sva_three_uses(output_dir),
        _hol_levels(output_dir),
        _provers_side_by_side(output_dir),
        _symsim_two_ways(output_dir),
        _sim_vs_symsim_cost(output_dir),
        _symsim_propagation(output_dir),
        _bdd_dag(output_dir),
        _sva_kinds(output_dir),
        _assume_assert_cover_space(output_dir),
        _req_grant_walk(output_dir),
        _assert_metrics(output_dir),
        _axi_sva_waveform(output_dir),
    ]
