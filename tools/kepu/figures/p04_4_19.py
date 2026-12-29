"""4.19 UVM 概述与核心组件：组件树与 phase/事务流水时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib
from primitives import GREEN, GREY, ORANGE, dot_graph, panel_grid, save

CHAPTERS = ["4.19"]

DOT = r"""
digraph uvm {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7];

  test  [label="uvm_test\n一条测试用例", fillcolor="#FFF4E0", color="#D55E00"];
  env   [label="uvm_env\n验证环境"];
  axi   [label="AXI Agent\n（一个接口一套）", fillcolor="#DCEBF7"];
  apb   [label="APB Agent", fillcolor="#DCEBF7"];
  scb   [label="uvm_scoreboard\n参考模型 + 比对", fillcolor="#E8F5EE", color="#009E73"];
  cov   [label="uvm_subscriber\n覆盖率收集", fillcolor="#E8F5EE", color="#009E73"];
  ral   [label="uvm_reg_block\nRAL 寄存器模型", fillcolor="#F5E6F0", color="#CC79A7"];

  axid [label="driver\nitem → 引脚波形"];
  axim [label="monitor\n引脚 → item"];
  axis [label="sequencer\n仲裁并转发"];
  apbd [label="driver"];
  apbm [label="monitor"];
  apbs [label="sequencer"];

  seq  [label="sequence\n（uvm_object，不在组件树里）", style="rounded,dashed", fillcolor="#FFF9E8", color="#B8860B"];
  dut  [label="DUT（不是 UVM 组件）", style="rounded,filled,dashed", fillcolor="#F2F2F2", color="#777777"];

  test -> env;
  env -> axi;
  env -> apb;
  env -> scb;
  env -> cov;
  env -> ral;
  axi -> axid [style=dotted, label="包含"];
  axi -> axim [style=dotted];
  axi -> axis [style=dotted];
  apb -> apbd [style=dotted, label="包含"];
  apb -> apbm [style=dotted];
  apb -> apbs [style=dotted];

  seq -> axis [style=dashed, label="start_item"];
  axis -> axid [style=dashed, constraint=false, label="item"];
  axid -> dut [style=dashed, label="驱动"];
  dut -> axim [style=dashed, label="采样"];
  axim -> scb [style=dashed, label="analysis_port"];
}
"""


def _tree(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.19", "uvm-component-tree", output_dir)


def _phase_timeline(output_dir: Path | None) -> Path:
    """上：phase 顺序与遍历方向；下：一次事务的组件流水。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, (ax_ph, ax_tx) = plt.subplots(
        2, 1, figsize=(10.2, 5.4), gridspec_kw={"height_ratios": [1.0, 1.05], "hspace": 0.18}
    )

    phases = [
        ("build\n建树", "#EAF2F8", PRIMARY),
        ("connect\n连线", "#EAF2F8", PRIMARY),
        ("elab\n收尾", "#EAF2F8", PRIMARY),
        ("start_sim\n预启动", "#EAF2F8", PRIMARY),
        ("run\n跑仿真", "#FFF4E0", SECONDARY),
        ("extract\n提取", "#E8F5EE", ACCENT),
        ("check\n检查", "#E8F5EE", ACCENT),
        ("report\n报告", "#E8F5EE", ACCENT),
        ("final\n清理", "#E8F5EE", ACCENT),
    ]
    width = 0.92
    gap = 0.12
    y0, h = 0.95, 0.62

    ax_ph.set_xlim(-0.2, len(phases) * (width + gap))
    ax_ph.set_ylim(0, 2.55)
    ax_ph.axis("off")

    for i, (label, fc, ec) in enumerate(phases):
        x = i * (width + gap)
        ax_ph.add_patch(
            FancyBboxPatch(
                (x, y0), width, h,
                boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, linewidth=1.3,
            )
        )
        ax_ph.text(x + width / 2, y0 + h / 2, label, ha="center", va="center", fontsize=8.5)

    def bracket(x0, x1, y, text, color):
        ax_ph.add_patch(
            FancyArrowPatch(
                (x0, y), (x1, y), arrowstyle="<->", color=color, linewidth=1.2,
                mutation_scale=9,
            )
        )
        ax_ph.text((x0 + x1) / 2, y + 0.12, text, ha="center", va="bottom",
                   fontsize=9, color=color)

    bracket(0, 4 * (width + gap) - gap, 2.05, "自顶向下：父组件先建、先连", PRIMARY)
    bracket(4 * (width + gap), 5 * (width + gap) - gap, 2.05,
            "并行执行，时间在这里流逝", SECONDARY)
    bracket(5 * (width + gap), 9 * (width + gap) - gap, 2.05,
            "自底向上：先收子组件结果", ACCENT)

    run_x = 4 * (width + gap) + width / 2
    ax_ph.plot([run_x, run_x], [0.25, y0], color=SECONDARY, linestyle=":", linewidth=1.2)
    ax_ph.text(run_x, 0.12, "objection: raise → drop 决定 run 何时结束",
               ha="center", va="bottom", fontsize=9, color=SECONDARY)
    ax_ph.text(-0.15, 2.55, "UVM Phase 骨架", fontsize=11, fontweight="bold", color="#333333")

    ax_tx.set_xlim(0, 10)
    ax_tx.set_ylim(0, 3.4)
    ax_tx.axis("off")
    tx = [
        (0.1, "sequence\n产生 item\n（约束随机）", "#FFF4E0", SECONDARY),
        (1.85, "sequencer\n仲裁并转发", "#EAF2F8", PRIMARY),
        (3.6, "driver\n取 item 拉波形", "#EAF2F8", PRIMARY),
        (5.35, "DUT\n被驱动 / 产生响应", "#F2F2F2", "#777777"),
        (7.1, "monitor\n采样并还原 item", "#EAF2F8", PRIMARY),
        (8.85, "scoreboard\n比对期望与实测", "#E8F5EE", ACCENT),
    ]
    bw, bh = 1.15, 0.78
    centers = []
    for x, label, fc, ec in tx:
        ax_tx.add_patch(
            FancyBboxPatch(
                (x, 1.55), bw, bh,
                boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec,
                linewidth=1.3, linestyle="dashed" if "DUT" in label else "solid",
            )
        )
        ax_tx.text(x + bw / 2, 1.55 + bh / 2, label, ha="center", va="center", fontsize=8)
        centers.append(x + bw / 2)

    for i in range(len(tx) - 1):
        ax_tx.add_patch(
            FancyArrowPatch(
                (tx[i][0] + bw + 0.02, 1.55 + bh / 2),
                (tx[i + 1][0] - 0.03, 1.55 + bh / 2),
                arrowstyle="-|>", color="#333333", linewidth=1.3, mutation_scale=10,
            )
        )

    ax_tx.annotate(
        "get_next_item / item_done",
        xy=(centers[2], 1.5),
        xytext=(centers[2], 0.62),
        fontsize=8.5, color=PRIMARY, ha="center",
        arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 1.0},
    )
    ax_tx.annotate(
        "analysis_port：只写不阻塞",
        xy=(centers[5] - 0.35, 2.36),
        xytext=(centers[5] - 1.6, 2.98),
        fontsize=8.5, color=ACCENT, ha="center",
        arrowprops={"arrowstyle": "->", "color": ACCENT, "lw": 1.0},
    )
    ax_tx.text(0.1, 3.15, "run_phase 内的一次事务流水", fontsize=11,
               fontweight="bold", color="#333333")
    ax_tx.text(5.0, 0.12, "driver 必须完成握手并 item_done，sequence 才能发下一条",
               ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.19", "uvm-phase-timeline", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.19）：演进时间线、方案对比、类层次、工厂与 config_db、
# phase 遍历顺序、component 与 object 对照
# ---------------------------------------------------------------------------


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.2, ls="solid", lw=1.2):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec,
            linewidth=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _arrow(ax, x0, y0, x1, y1, color="#333333", ls="-", lw=1.2, rad=0.0):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
            color=color, linewidth=lw, linestyle=ls,
            connectionstyle=f"arc3,rad={rad}",
        )
    )


def _history_timeline(output_dir: Path | None) -> Path:
    """2.1 演进时间线：六个节点取自正文“发展历程”六条。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=3.7)
    events = [
        ("2005 年前", "各家私有验证库\nVera / e 语言", False),
        ("2006-2008", "Cadence + Mentor 推 OVM\nSynopsys 推 VMM", False),
        ("2008-2009", "Accellera 启动\n标准化工作", False),
        ("2010", "UVM 1.0 发布\n融合工厂模式 + Phase", True),
        ("2010-2017", "UVM 1.1 -> 1.1d -> 1.2\n逐步完善", False),
        ("2020 至今", "IEEE 1800.2\n持续演进", False),
    ]
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    ax.annotate("", xy=(10.85, 2.0), xytext=(0.2, 2.0),
                arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.6))
    ax.text(10.78, 2.14, "时间", ha="right", va="bottom", fontsize=9, color="#555555")
    w, h = 1.68, 1.35
    for i, (year, body, hi) in enumerate(events):
        cx = 0.95 + i * 1.82
        x = cx - w / 2
        if i % 2 == 0:
            y = 2.55
            y_stem = (2.0, 2.55)
        else:
            y = 0.25
            y_stem = (0.25 + h, 2.0)
        ax.plot([cx, cx], [y_stem[0], y_stem[1]], color=GREY, lw=1.0)
        ax.plot([cx], [2.0], "o", color=ORANGE if hi else "#555555", ms=5)
        _box(ax, x, y, w, h, "", fc="#FFF4E0" if hi else "#EAF2F8",
             ec=ORANGE if hi else PRIMARY, lw=1.5 if hi else 1.2)
        ax.text(cx, y + h - 0.32, year, ha="center", va="center", fontsize=8.6,
                fontweight="bold", color="#333333")
        ax.text(cx, y + 0.42, body, ha="center", va="center", fontsize=7.8, color="#333333")
    ax.set_title("从各家私有验证库到 IEEE 标准：UVM 的演进", fontsize=10.5)
    return save(fig, "4.19", "uvm-history-timeline", output_dir)


def _tb_vs_uvm(output_dir: Path | None) -> Path:
    """2.3 直接 Testbench 与 UVM 并排对比 + T_total 随用例数增长。

    曲线取值示意：固定 N_func=12；直接 TB 的 T_env=12、每条用例 1.2；
    UVM 的 T_env=62、每条用例 0.2；两者在 N_case=50 处相等，
    对应正文“N_func > 10 且 N_case > 50 时 UVM 更优”的结论。
    """
    plt = setup_matplotlib()
    import numpy as np

    fig = plt.figure(figsize=(10.2, 6.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 0.92], hspace=0.34, wspace=0.1)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, :])

    for ax in (ax_l, ax_r):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    _box(ax_l, 0.3, 0.5, 9.4, 8.4, "", fc="#F7F7F7", ec="#777777", lw=1.3)
    ax_l.text(5.0, 9.35, "直接 Testbench：一个模块包办", ha="center", va="center",
              fontsize=10, fontweight="bold", color="#333333")
    _box(ax_l, 0.8, 6.1, 3.9, 1.5, "产生激励：功能 1", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax_l, 5.3, 6.1, 3.9, 1.5, "产生激励：功能 2", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax_l, 0.8, 4.1, 3.9, 1.5, "产生激励：... 功能 N", fc="#FFF4E0", ec=ORANGE, fs=8.4)
    _box(ax_l, 5.3, 4.1, 3.9, 1.5, "手工检查：波形 / 断言", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _box(ax_l, 0.8, 1.6, 8.4, 1.8,
         "每加 1 个功能点：整块代码改一遍\n旧功能可能被改坏，全部用例要重跑",
         fc="#FDECEA", ec=SECONDARY, fs=8.4)

    _box(ax_r, 0.3, 3.2, 9.4, 5.4, "", fc="#F2F8FC", ec=PRIMARY, lw=1.3)
    ax_r.text(5.0, 9.35, "UVM：环境搭一次，用例只加一条 sequence", ha="center", va="center",
              fontsize=10, fontweight="bold", color="#333333")
    ax_r.text(5.0, 8.25, "uvm_env（搭一次，反复用）", ha="center", va="center",
              fontsize=9, color=PRIMARY)
    _box(ax_r, 0.7, 5.8, 2.6, 1.5, "AXI agent\n复用", fc="#DCEBF7", ec=PRIMARY, fs=8.4)
    _box(ax_r, 3.7, 5.8, 2.6, 1.5, "APB agent\n复用", fc="#DCEBF7", ec=PRIMARY, fs=8.4)
    _box(ax_r, 6.7, 5.8, 2.6, 1.5, "scoreboard\n复用", fc="#E8F5EE", ec=GREEN, fs=8.4)
    _box(ax_r, 0.7, 3.8, 8.6, 1.5, "环境结构不动：新功能点只多一个 agent 或一条 sequence",
         fc="#FFFFFF", ec=GREY, fs=8.4)
    _box(ax_r, 0.3, 0.5, 9.4, 2.2, "新用例 test_51\n只新增一条 sequence（剧本），不碰 env",
         fc="#FFF9E8", ec=ORANGE, fs=8.6)
    _arrow(ax_r, 5.0, 2.7, 5.0, 3.2, color=ORANGE)

    n = np.linspace(1, 100, 400)
    direct = 12 + 1.2 * n
    uvm = 62 + 0.2 * n
    ax_c.plot(n, direct, color=SECONDARY, lw=2.0,
              label=r"直接 Testbench（$T_{tc}\propto N_{func}\times N_{case}$）")
    ax_c.plot(n, uvm, color=PRIMARY, lw=2.0,
              label=r"UVM（$T_{tc}\propto N_{case}$）")
    ax_c.axvline(50, color=GREY, ls=":", lw=1.0)
    ax_c.plot([50], [72], "o", color="#333333", ms=6)
    ax_c.annotate(r"交叉点 $N_{case}\approx 50$（$N_{func}=12$）", xy=(50, 72), xytext=(56, 42),
                  fontsize=9, color="#333333",
                  arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax_c.text(76, 30, "50 条以后 UVM 更省", fontsize=9, color=PRIMARY)
    ax_c.text(2, 2, r"只画 $T_{env}+T_{tc}$；$T_{debug}$ 与 $T_{signoff}$ 对两者近似相同",
              fontsize=8.2, color="#555555")
    ax_c.set_xlim(1, 100)
    ax_c.set_ylim(0, 175)
    ax_c.set_xlabel(r"测试用例数 $N_{case}$（固定 $N_{func}=12$）")
    ax_c.set_ylabel(r"总验证时间 $T_{total}$（相对单位）")
    ax_c.set_title("总时间随用例数增长：直接 TB 斜率更陡，约 50 条后被 UVM 反超", fontsize=10)
    ax_c.grid(True, ls="--")
    ax_c.legend(frameon=False, loc="upper left", fontsize=8.5)
    return save(fig, "4.19", "uvm-vs-direct-tb", output_dir)


def _class_hierarchy(output_dir: Path | None) -> Path:
    """3.1 两棵继承树：左 uvm_object、右 uvm_component，橙色虚线标出 item 跨树流向。"""
    base = {
        "shape": "box", "style": "rounded,filled", "fillcolor": "#EAF2F8",
        "color": PRIMARY, "fontname": "WenQuanYi Zen Hei", "fontsize": 10,
        "margin": "0.12,0.05",
    }
    nodes = [
        ("obj", "uvm_object\n数据基类：可 copy / compare，无 phase",
         {"fillcolor": "#FFF9E8", "color": ORANGE}),
        ("tr", "uvm_transaction\n事务基类（带时间戳）", None),
        ("item", "uvm_sequence_item\n事务数据：字段 + 约束",
         {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("cfg", "uvm_config_object\n配置数据", None),
        ("rep", "uvm_report_object\n报告工具", None),
        ("seq", "uvm_sequence\n一串 item 的剧本",
         {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("comp", "uvm_component\n组件基类：有 parent，按 phase 执行",
         {"fillcolor": "#DCEBF7", "color": PRIMARY}),
        ("drv", "uvm_driver\nitem -> 引脚波形", {"fillcolor": "#EAF2F8"}),
        ("mon", "uvm_monitor\n引脚 -> item", None),
        ("sqr", "uvm_sequencer\n仲裁并转发 item", None),
        ("scb", "uvm_scoreboard\n期望与实测比对", None),
        ("agt", "uvm_agent\n打包 driver / monitor / sequencer", None),
        ("env", "uvm_env\n验证环境", None),
        ("test", "uvm_test\n测试用例", None),
        ("sub", "uvm_subscriber\n覆盖率收集", None),
    ]
    inherit = {"arrowhead": "none", "color": "#555555"}
    edges = [
        ("obj", "tr", "", inherit), ("tr", "item", "", inherit),
        ("obj", "cfg", "", inherit), ("obj", "rep", "", inherit),
        ("obj", "seq", "", inherit),
        ("comp", "drv", "", inherit), ("comp", "mon", "", inherit), ("comp", "sqr", "", inherit),
        ("comp", "scb", "", inherit), ("comp", "agt", "", inherit), ("comp", "env", "", inherit),
        ("comp", "test", "", inherit), ("comp", "sub", "", inherit),
        ("seq", "drv", "item 跨树",
         {"style": "dashed", "color": ORANGE, "constraint": "false", "fontcolor": ORANGE,
          "fontsize": "9"}),
    ]
    clusters = [
        ("objtree", ["obj", "tr", "item", "cfg", "rep", "seq"],
         "uvm_object：非层次对象（不挂树、没有 phase）"),
        ("comptree", ["comp", "drv", "mon", "sqr", "scb", "agt", "env", "test", "sub"],
         "uvm_component：层次化组件（挂树、按 phase 执行）"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="TB",
        graph_attrs={"ranksep": "0.45", "nodesep": "0.4"},
        node_attrs=base, clusters=clusters,
    )
    return save_dot(dot, "4.19", "uvm-class-hierarchy", output_dir)


def _factory_config(output_dir: Path | None) -> Path:
    """3.2 工厂挂树、config_db 路径匹配（写错走默认值）、override 替换。"""
    fig, (ax,) = panel_grid(1, width=10.8, height=4.5)
    ax.set_xlim(0, 108)
    ax.set_ylim(0, 46)
    ax.axis("off")

    for x, t in (
        (1, "（1）工厂造对象并挂树"),
        (37, "（2）config_db 按路径存取"),
        (73, "（3）override 不改原码替换"),
    ):
        ax.text(x + 15.5, 43.2, t, ha="center", va="center", fontsize=10,
                fontweight="bold", color="#333333")
    for x in (34.5, 70.5):
        ax.plot([x, x], [2.5, 41.0], color="#DDDDDD", ls="--", lw=1.0)

    # 列 1：create(name, parent) 挂树
    _box(ax, 3, 33.0, 27, 6.0, "uvm_test\n顶层组件，parent 为空", fc="#FFF4E0", ec=SECONDARY, fs=8.2)
    _arrow(ax, 16.5, 33.0, 16.5, 28.8)
    ax.text(17.5, 30.9, "parent", fontsize=7.6, color="#555555", va="center")
    _box(ax, 3, 22.8, 27, 6.0, "uvm_env\nparent = test", fc="#EAF2F8", ec=PRIMARY, fs=8.2)
    _arrow(ax, 16.5, 22.8, 16.5, 18.6)
    ax.text(17.5, 20.7, "parent", fontsize=7.6, color="#555555", va="center")
    _box(ax, 3, 9.5, 27, 9.0,
         "my_driver\ntype_id::create(\"drv\", this)\n名字查工厂表 -> 造对象 -> 挂到 parent 下",
         fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    ax.text(16.5, 4.6, "create 的第二个参数决定挂在树哪一支\n名字进工厂表，可被 override 替换",
            ha="center", va="center", fontsize=7.6, color="#555555")

    # 列 2：config_db set/get
    _box(ax, 38, 29.5, 29, 9.5,
         "set(this, \"env.agent.drv\", \"num\", 250)\n把 250 存到路径 env.agent.drv",
         fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _arrow(ax, 52.5, 29.5, 52.5, 25.8)
    _box(ax, 38, 17.0, 29, 8.8,
         "get(this, \"\", \"num\", num)\n从当前组件的位置往下查表",
         fc="#EAF2F8", ec=PRIMARY, fs=7.8)
    _arrow(ax, 46.5, 17.0, 44.8, 14.0, color=GREEN)
    _arrow(ax, 58.5, 17.0, 60.2, 14.0, color=SECONDARY)
    _box(ax, 36.5, 6.0, 14.5, 8.0, "路径对上\nget 返回 1\nnum = 250",
         fc="#E8F5EE", ec=GREEN, fs=8.0)
    _box(ax, 54.0, 6.0, 14.5, 8.0, "路径写错\nget 返回 0\nnum 用默认值 100",
         fc="#FDECEA", ec=SECONDARY, fs=8.0)
    ax.text(52.5, 3.0, "set 与 get 必须写同一条路径；get 失败不报错，直接走默认值分支",
            ha="center", va="center", fontsize=7.6, color="#555555")

    # 列 3：override
    _box(ax, 74, 32.0, 30, 7.0, "原代码：create(\"drv\", this)\n写的是 my_driver",
         fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _arrow(ax, 89, 32.0, 89, 28.0)
    ax.text(90.2, 30.0, "create 时查表", fontsize=7.4, color="#555555", va="center")
    _box(ax, 74, 20.0, 30, 8.0,
         "test 里加一行：\nset_type_override_by_type\n(my_driver, new_driver)",
         fc="#FFF9E8", ec=ORANGE, fs=7.8)
    _arrow(ax, 89, 20.0, 89, 16.0)
    _box(ax, 74, 7.5, 30, 8.5, "create 实际造出 new_driver\n原代码一行没改，旧用例照常跑",
         fc="#E8F5EE", ec=GREEN, fs=8.0)
    ax.text(89, 3.5, "override 只换“按名字造出来的是谁”",
            ha="center", va="center", fontsize=7.6, color="#555555")
    return save(fig, "4.19", "uvm-factory-config", output_dir)


def _phase_traversal(output_dir: Path | None) -> Path:
    """3.3 组件树上的两个遍历方向 + 三段执行顺序表。"""
    fig, (ax1, ax2) = panel_grid(2, width=5.0, height=4.3, width_ratios=[1.0, 1.2])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    levels = [
        (8.4, "uvm_test（根）", "#FFF4E0", SECONDARY),
        (6.3, "uvm_env", "#EAF2F8", PRIMARY),
        (4.2, "uvm_agent", "#EAF2F8", PRIMARY),
        (2.1, "uvm_driver（叶子）", "#EAF2F8", PRIMARY),
    ]
    for i, (y, label, fc, ec) in enumerate(levels):
        _box(ax1, 2.4, y, 5.2, 1.15, label, fc=fc, ec=ec, fs=8.6)
        if i < len(levels) - 1:
            ax1.plot([5.0, 5.0], [y, levels[i + 1][0] + 1.15], color="#555555", lw=1.1)
    _arrow(ax1, 1.5, 9.5, 1.5, 2.0, color=PRIMARY, lw=1.8)
    ax1.text(0.75, 5.7, "建树：父先子后", rotation=90, ha="center", va="center",
             fontsize=8.6, color=PRIMARY)
    _arrow(ax1, 8.5, 2.0, 8.5, 9.5, color=GREEN, lw=1.8)
    ax1.text(9.25, 5.7, "收尾：子先父后", rotation=90, ha="center", va="center",
             fontsize=8.6, color=GREEN)
    ax1.text(5.0, 0.9, "run_phase：四层同时跑，时间只在这里流逝", ha="center", va="center",
             fontsize=8.4, color=SECONDARY)
    ax1.set_title("同一棵组件树，两个遍历方向", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.text(0.1, 5.45, "建树阶段：父先子后（自上而下）", fontsize=8.8, color=PRIMARY, va="center")
    for i, t in enumerate(["1 test", "2 env", "3 agent", "4 driver"]):
        _box(ax2, 0.2 + i * 2.45, 4.35, 2.35, 0.8, t, fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    ax2.text(0.1, 3.75, "运行阶段：四层并行，不排先后", fontsize=8.8, color=SECONDARY, va="center")
    _box(ax2, 0.2, 2.65, 9.6, 0.8,
         "run_phase：driver / monitor / sequencer 同时工作；objection 归零才结束",
         fc="#FFF4E0", ec=SECONDARY, fs=8.2)
    ax2.text(0.1, 2.05, "收尾阶段：子先父后（自下而上）", fontsize=8.8, color=GREEN, va="center")
    for i, t in enumerate(["1 driver", "2 agent", "3 env", "4 test"]):
        _box(ax2, 0.2 + i * 2.45, 0.95, 2.35, 0.8, t, fc="#E8F5EE", ec=GREEN, fs=8.4)
    ax2.text(5.0, 0.25, "数字是执行顺序：build 从根开始，extract 从叶子开始",
             ha="center", va="center", fontsize=8.0, color="#555555")
    ax2.set_title("三段里各层的先后顺序", fontsize=10)
    return save(fig, "4.19", "uvm-phase-traversal", output_dir)


def _component_vs_object(output_dir: Path | None) -> Path:
    """3.4 component 与 object 六维对照 + 同一 axi_transaction 的三种用法。"""
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig = plt.figure(figsize=(10.0, 6.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.28, 0.95], hspace=0.16)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 7.6)
    ax1.axis("off")
    ax1.text(5.0, 7.42, "component 与 object 的六维对照", ha="center", va="center",
             fontsize=10.5, fontweight="bold", color="#333333")
    xs = [0.15, 2.35, 6.15]
    ws = [2.15, 3.75, 3.75]
    cols = ["对比维度", "uvm_component（层次化组件）", "uvm_object（非层次对象）"]
    fcs = ["#F0F0F0", "#EAF2F8", "#FFF9E8"]
    hdr_y, hdr_h = 6.05, 0.85
    for x, w, c, fc in zip(xs, ws, cols, fcs):
        ax1.add_patch(Rectangle((x, hdr_y), w, hdr_h, facecolor=fc, edgecolor="#999999", lw=0.8))
        ax1.text(x + w / 2, hdr_y + hdr_h / 2, c, ha="center", va="center", fontsize=8.8,
                 fontweight="bold", color="#333333")
    rows = [
        ("层次", "有 parent，挂在组件树上，可按路径查找", "没有 parent，不挂树，只是传着用的数据"),
        ("生命周期", "随仿真一起建好，整个仿真都在", "临时 create，传完就丢"),
        ("创建方式", "type_id::create(name, parent)", "type_id::create(name)"),
        ("copy / compare", "一般不需要", "内建 do_copy / do_compare / convert2string"),
        ("典型子类", "driver、monitor、sequencer、env、test", "sequence_item、sequence、config_object"),
        ("谁消费", "phase 按顺序调度它", "sequence 造、driver 取、scoreboard 比"),
    ]
    row_h = 0.92
    for r, (dim, comp, obj) in enumerate(rows):
        y = hdr_y - (r + 1) * row_h
        for x, w, txt, fc, fs in zip(xs, ws, [dim, comp, obj], fcs, [8.4, 8.2, 8.2]):
            ax1.add_patch(Rectangle((x, y), w, row_h, facecolor=fc, edgecolor="#FFFFFF", lw=1.6))
            ax1.text(x + w / 2, y + row_h / 2, txt, ha="center", va="center",
                     fontsize=fs, color="#333333")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.2)
    ax2.axis("off")
    ax2.text(5.0, 4.95, "同一个 axi_transaction（object）的三种用法", ha="center", va="center",
             fontsize=10.5, fontweight="bold", color="#333333")
    _box(ax2, 3.2, 3.55, 3.6, 1.1, "同一个 axi_transaction\nawaddr / awid / awlen / wdata",
         fc="#FFF4E0", ec=ORANGE, fs=8.2)
    uses = [
        (0.2, "（1）randomize()", "按约束随机出字段：\nawaddr 4 字节对齐、awlen 0..15", "#EAF2F8", PRIMARY),
        (3.5, "（2）driver 驱动", "把字段拉成 AXI 波形：\nawvalid / wdata 握手", "#EAF2F8", PRIMARY),
        (6.8, "（3）scoreboard 比对", "do_compare 逐字段比：\n不等就报 uvm_error", "#E8F5EE", GREEN),
    ]
    for x, head, body, fc, ec in uses:
        _box(ax2, x, 0.6, 3.0, 2.0, "", fc=fc, ec=ec)
        ax2.text(x + 1.5, 2.25, head, ha="center", va="center", fontsize=8.8,
                 fontweight="bold", color=ec)
        ax2.text(x + 1.5, 1.45, body, ha="center", va="center", fontsize=8.0, color="#333333")
        _arrow(ax2, 5.0, 3.55, x + 1.5, 2.65, color=ec, lw=1.2, rad=0.08)
    return save(fig, "4.19", "uvm-component-vs-object", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _tree(output_dir),
        _phase_timeline(output_dir),
        _history_timeline(output_dir),
        _tb_vs_uvm(output_dir),
        _class_hierarchy(output_dir),
        _factory_config(output_dir),
        _phase_traversal(output_dir),
        _component_vs_object(output_dir),
    ]
