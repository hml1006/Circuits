"""4.23 UVM 实战：testbench 架构与一条 test 的运行流程。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.23"]

TB_DOT = r"""
digraph tb {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  top [label="tb_top（module）\n时钟 / 复位 / run_test", fillcolor="#FFF4E0", color="#D55E00"];
  ifc [label="axi_if\nclocking block", fillcolor="#FFF9E8", color="#B8860B"];
  dut [label="DUT\naxi_slave_dut", fillcolor="#E8F5EE", color="#009E73"];
  test [label="axi_basic_test\nraise / drop objection"];
  env [label="my_env\n组装 agent + scoreboard"];
  mst [label="master agent\n发激励"];
  slv [label="slave agent\n回响应"];
  scb [label="scoreboard\n比对读写数据"];
  cov [label="coverage\n功能覆盖点", fillcolor="#F5E6F0", color="#CC79A7"];

  top -> ifc [label="例化 + 连接"];
  ifc -> dut [label="引脚"];
  top -> test [label="run_test()", style=dashed];
  test -> env [style=dotted, label="build"];
  env -> mst;
  env -> slv;
  env -> scb;
  env -> cov;
  mst -> ifc [label="vif 驱动", style=dashed];
  slv -> ifc [label="vif 响应", style=dashed];
  ifc -> scb [label="monitor 采样", style=dashed];
}
"""


def _runflow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    steps = [
        (4.25, "run_test()\n选 test 类型", "#FFF4E0", SECONDARY),
        (3.45, "build_phase\n建 env / agent / scoreboard", "#EAF2F8", PRIMARY),
        (2.65, "connect_phase\n接 TLM + 下发 vif", "#EAF2F8", PRIMARY),
        (1.85, "run_phase\nraise_objection", "#FFF4E0", SECONDARY),
        (1.05, "wr_seq / rd_seq\nstart 到 sequencer", "#FFF9E8", "#B8860B"),
        (0.25, "比对 + drop_objection\ncheck/report", "#E8F5EE", ACCENT),
    ]
    for i, (y, text, fc, ec) in enumerate(steps):
        ax.add_patch(
            FancyBboxPatch(
                (1.1, y), 4.6, 0.55,
                boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, linewidth=1.3,
            )
        )
        ax.text(3.4, y + 0.275, text, ha="center", va="center", fontsize=8.6)
        if i < len(steps) - 1:
            ax.add_patch(
                FancyArrowPatch(
                    (3.4, y - 0.02), (3.4, steps[i + 1][0] + 0.57),
                    arrowstyle="-|>", mutation_scale=10, color="#333333", linewidth=1.2,
                )
            )

    ax.add_patch(
        FancyBboxPatch(
            (6.35, 1.05), 3.65, 2.0,
            boxstyle="round,pad=0.04", facecolor="#F7F9FB", edgecolor="#999999",
            linewidth=1.1, linestyle="dashed",
        )
    )
    ax.text(8.175, 2.82, "run_phase 内部并行", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#333333")
    lanes = [
        "master driver：取 item 拉 AXI 信号",
        "slave driver：回 B/R 响应",
        "monitor：采事务送 scoreboard",
    ]
    for i, line in enumerate(lanes):
        ax.text(6.55, 2.35 - i * 0.42, "· " + line, ha="left", va="center", fontsize=8.4)

    ax.annotate(
        "objection 归零，run_phase 才结束",
        xy=(5.72, 1.32), xytext=(6.6, 0.62),
        fontsize=8.6, color=SECONDARY,
        arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(0.3, 4.78, "一条 axi_basic_test 从启动到报告",
            fontsize=11, fontweight="bold", color="#333333")
    ax.text(5.2, 0.02, "先建树、再连线、最后跑时间；顺序颠倒会出现空句柄或未连接端口",
            ha="center", va="bottom", fontsize=8.4, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.23", "test-run-flow", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.23）：VIP 端口约定、AXI 握手、monitor 流程、
# clocking/config_db、小结流程与知识地图
# ---------------------------------------------------------------------------

from primitives import GREY, ORANGE, PURPLE, dot_graph, panel_grid, save, timing


def _rbox(ax, x, y, w, h, text, fc="white", ec=PRIMARY, fs=8.4, lw=1.2, ls="-", color="#333333"):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color=color, linespacing=1.4)


def _arr(ax, p0, p1, color="#333333", lw=1.3, ls="-", rad=0.0):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=11, color=color, linewidth=lw,
            linestyle=ls, connectionstyle="arc3,rad=%.2f" % rad,
        )
    )


def _vip_port_flow(output_dir: Path | None) -> Path:
    """1. UVM实战示例 概览：VIP 的端口约定——sequence 经 sequencer 交 driver，monitor 只写 analysis_port。"""
    nodes = [
        ("seq", "sequence\nwr_seq / rd_seq", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
        ("sqr", "sequencer\n排队与仲裁 item", None),
        ("drv", "driver（axi_slave_driver）\nhandle_write_address / handle_read_data", {"fillcolor": "#EAF2F8"}),
        ("ifc", "virtual axi_if\nclocking block + AXI 信号", {"fillcolor": "#FFF9E8", "color": "#B8860B"}),
        ("dut", "DUT / 外部 master\naxi_slave_dut", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("mon", "monitor（axi_slave_monitor）\ncollect_write / collect_read", {"fillcolor": "#EAF2F8"}),
        ("scb", "scoreboard\n比对读写数据", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("cov", "coverage\n功能覆盖点", {"fillcolor": "#F5E6F0", "color": PURPLE}),
    ]
    edges = [
        ("seq", "sqr", "start"),
        ("sqr", "drv", "seq_item_port\nget_next_item / item_done"),
        ("drv", "ifc", "驱动 awready / rvalid"),
        ("ifc", "dut", "引脚"),
        ("ifc", "mon", "采样 valid 与 ready 握手"),
        ("mon", "scb", "ap.write(txn)"),
        ("mon", "cov", "广播事务", {"style": "dashed"}),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": 0.3, "ranksep": 0.45},
        clusters=[("slv", ["sqr", "drv", "mon"], "slave agent（vif 由 config_db 下发）")],
    )
    return save_dot(src, "4.23", "uvm-vip-port-flow", output_dir)


def _axi_write_timing(output_dir: Path | None) -> Path:
    """1.1 AXI 写事务握手：awlen=1（2 拍 W），valid 与 ready 同时为 1 的时钟上升沿才算握手。"""
    fig, (ax,) = panel_grid(1, width=11.4, height=5.2)
    rows = [
        {"name": "clk", "kind": "clk", "t0": 0, "t1": 20, "period": 2},
        {"name": "awvalid", "kind": "levels", "levels": [(0, 3, 0), (3, 9, 1), (9, 20, 0)]},
        {"name": "awready", "kind": "levels", "levels": [(0, 5, 0), (5, 11, 1), (11, 20, 0)]},
        {"name": "wvalid", "kind": "levels", "levels": [(0, 9, 0), (9, 15, 1), (15, 20, 0)]},
        {"name": "wready", "kind": "levels", "levels": [(0, 9, 0), (9, 15, 1), (15, 20, 0)]},
        {"name": "wlast", "kind": "levels", "levels": [(0, 13, 0), (13, 15, 1), (15, 20, 0)]},
        {"name": "bvalid", "kind": "levels", "levels": [(0, 15, 0), (15, 19, 1), (19, 20, 0)]},
        {"name": "bready", "kind": "levels", "levels": [(0, 15, 0), (15, 19, 1), (19, 20, 0)]},
    ]
    timing(
        ax, rows, t_max=20,
        marks=[(7, "AW 握手"), (11, "beat0"), (13, "beat1+wlast"), (17, "B 响应")],
        phases=[(0, 3, "等 AW"), (3, 9, "AW 握手"), (9, 15, "W 两拍（awlen=1）"),
                (15, 20, "B 响应 + 收尾")],
    )
    ax.set_ylim(-11.4, 1.25)
    ax.set_xlabel("时间（1 格 = 1 个时钟周期）")
    ax.text(0.0, -9.5,
            "driver：handle_write_address 每拍拉 awready，do-while 等到 awvalid 与 awready 同时为 1 才算握手；W 拍由 handle_write_data 驱动。",
            fontsize=8.8, color="#333333", va="center")
    ax.text(0.0, -10.6,
            "monitor：collect_write_transactions 等 AW 握手 -> 循环 awlen+1 = 2 拍采 W（wlast=1 是最后一拍）-> 组包 -> ap.write(txn)。",
            fontsize=8.8, color="#333333", va="center")
    ax.set_title("AXI 写事务握手：awlen=1 时 AW、两拍 W、B 各在哪个时钟沿完成", fontsize=10.6)
    return save(fig, "4.23", "axi-write-handshake", output_dir)


def _axi_monitor_flow(output_dir: Path | None) -> Path:
    """1.1 monitor 重建事务：写路径与读路径同构，各自等地址握手 -> 循环采数据 -> ap.write。"""
    nodes = [
        ("w_wait", "等 AW 握手\nawvalid 与 awready 同时为 1", {"fillcolor": "#EAF2F8"}),
        ("w_loop", "for i=0..awlen\n每拍等 W 握手\n记 wdata / wstrb", {"fillcolor": "#EAF2F8"}),
        ("w_pack", "组包 axi_transaction\nawaddr / awlen / wdata", {"fillcolor": "#EAF2F8"}),
        ("w_ap", "ap.write(txn)\n广播给 scoreboard", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
        ("r_wait", "等 AR 握手\narvalid 与 arready 同时为 1", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("r_loop", "for i=0..arlen\n每拍等 R 握手\n记 rdata", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("r_pack", "组包 axi_transaction\naraddr / arlen / rdata", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("r_ap", "ap.write(txn)\n广播给 scoreboard", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
    ]
    edges = [
        ("w_wait", "w_loop"), ("w_loop", "w_pack"), ("w_pack", "w_ap"),
        ("r_wait", "r_loop"), ("r_loop", "r_pack"), ("r_pack", "r_ap"),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": 0.28, "ranksep": 0.4},
        clusters=[
            ("wr", ["w_wait", "w_loop", "w_pack", "w_ap"], "collect_write_transactions（写事务）"),
            ("rd", ["r_wait", "r_loop", "r_pack", "r_ap"], "collect_read_transactions（读事务，同构）"),
        ],
    )
    return save_dot(src, "4.23", "axi-monitor-flow", output_dir)


def _clocking_mirror(output_dir: Path | None) -> Path:
    """1.2 axi_if 的 master_cb / slave_cb：同一组信号两侧 input/output 完全镜像。"""
    fig, (ax,) = panel_grid(1, width=11.6, height=4.9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.0)
    ax.axis("off")
    ax.set_title("clocking block 镜像：master_cb 的 output 就是 slave_cb 的 input", fontsize=10.8)

    headers = [
        (2.5, "master_cb（master driver 用）", PRIMARY),
        (6.0, "AXI 通道", "#333333"),
        (9.5, "slave_cb（slave driver 用）", ACCENT),
    ]
    for x, txt, c in headers:
        ax.text(x, 5.45, txt, ha="center", va="center", fontsize=9.2, color=c, fontweight="bold")

    rows = [
        ("AW", "output: awaddr awid awlen awsize awvalid\ninput: awready",
         "input: awaddr awid awlen awsize awvalid\noutput: awready"),
        ("W", "output: wdata wstrb wvalid wlast\ninput: wready",
         "input: wdata wstrb wvalid wlast\noutput: wready"),
        ("B", "input: bid bresp bvalid\noutput: bready",
         "output: bid bresp bvalid\ninput: bready"),
        ("AR", "output: araddr arid arlen arsize arvalid\ninput: arready",
         "input: araddr arid arlen arsize arvalid\noutput: arready"),
        ("R", "input: rid rdata rresp rvalid rlast\noutput: rready",
         "output: rid rdata rresp rvalid rlast\ninput: rready"),
    ]
    for i, (ch, left, right) in enumerate(rows):
        y = 4.5 - i * 0.88
        _rbox(ax, 0.3, y, 4.4, 0.74, left, fc="#EAF2F8", ec=PRIMARY, fs=8.0)
        _rbox(ax, 4.95, y, 2.1, 0.74, ch, fc="#F7F9FB", ec=GREY, fs=9.0)
        _rbox(ax, 7.3, y, 4.4, 0.74, right, fc="#E8F5EE", ec=ACCENT, fs=8.0)

    ax.text(0.3, 0.62,
            "读法：左边每个 output 都在右边变成 input，方向逐项镜像；monitor 只读 input 不驱动，master driver 用 master_cb、slave driver 用 slave_cb。",
            fontsize=8.4, color="#333333", va="center")
    ax.text(0.3, 0.18,
            "采样/驱动偏移：input 默认 #1step（在时钟沿前采样，避开沿上竞争）；output 默认 #0（在时钟沿驱动，下一沿才被对方采到）。",
            fontsize=8.4, color="#333333", va="center")
    return save(fig, "4.23", "clocking-block-mirror", output_dir)


def _config_db_path(output_dir: Path | None) -> Path:
    """1.2 config_db 路径匹配：通配路径命中 mst_agent 下的 driver/monitor；拼错路径 -> get 返回 0 -> vif 为 null -> uvm_fatal。"""
    fig, (ax, ax2) = panel_grid(2, width=5.6, height=4.2, width_ratios=[1.75, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.2)
    ax.axis("off")
    ax.set_title("set 的通配路径与 UVM 树逐层匹配", fontsize=10.2)
    _rbox(ax, 1.5, 7.1, 7.0, 0.75, 'set(null, "*.mst_agent.*", "vif", axi_intf)',
          fc="#FFF9E8", ec=ORANGE, fs=8.4)
    _rbox(ax, 3.4, 5.75, 3.2, 0.7, "axi_basic_test（uvm_test）", fc="#FFF4E0", ec=SECONDARY, fs=8.4)
    _rbox(ax, 3.4, 4.55, 3.2, 0.7, "my_env", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _rbox(ax, 0.9, 3.35, 2.6, 0.7, "axi_mst_agent", fc="#EAF2F8", ec=ORANGE, fs=8.4, lw=2.0)
    _rbox(ax, 6.5, 3.35, 2.6, 0.7, "axi_slv_agent", fc="#EAF2F8", ec=PRIMARY, fs=8.4)
    _rbox(ax, 0.3, 2.05, 1.7, 0.7, "driver", fc="white", ec=ORANGE, fs=8.4, lw=2.0)
    _rbox(ax, 2.3, 2.05, 1.7, 0.7, "monitor", fc="white", ec=ORANGE, fs=8.4, lw=2.0)
    _rbox(ax, 6.5, 2.05, 2.6, 0.7, "slv 下的 driver / monitor", fc="white", ec=GREY, fs=8.0)

    _arr(ax, (5.0, 5.73), (5.0, 5.27))
    _arr(ax, (4.4, 4.53), (2.2, 4.07))
    _arr(ax, (5.6, 4.53), (7.8, 4.07))
    _arr(ax, (1.7, 3.33), (1.15, 2.77))
    _arr(ax, (2.7, 3.33), (3.15, 2.77))
    _arr(ax, (7.8, 3.33), (7.8, 2.77))
    ax.text(5.15, 5.5, "build 建树", fontsize=7.6, color="#555555", ha="left")
    ax.text(4.05, 4.28, "build", fontsize=7.6, color="#555555", ha="right")
    ax.text(5.95, 4.28, "build", fontsize=7.6, color="#555555", ha="left")

    _arr(ax, (2.2, 7.08), (2.2, 4.07), color=ORANGE, lw=1.6, ls="--")
    ax.text(2.1, 6.35, '通配 "*" 可跨 0 层或多层\n命中 mst_agent 层', ha="right", va="center",
            fontsize=8.0, color=ORANGE, linespacing=1.4)
    ax.text(2.1, 1.55, "命中：driver 与 monitor 的 get 都拿到 axi_intf",
            ha="center", va="center", fontsize=8.2, color=ORANGE)

    ax2.set_xlim(0, 4.4)
    ax2.set_ylim(0, 8.2)
    ax2.axis("off")
    ax2.set_title("路径写错时的连锁反应", fontsize=10.2)
    chain = [
        (6.9, 'set 写成 "*.mst_agt.*"\n（agent 拼成 agt）'),
        (5.3, 'get(this, "", "vif", vif)\n没有命中，返回 0'),
        (3.7, "vif 保持 null\n（空句柄）"),
        (2.05, 'uvm_fatal("NOVIF", ...)\n仿真一开始就退出'),
    ]
    for i, (y, txt) in enumerate(chain):
        _rbox(ax2, 0.2, y, 4.0, 0.95, txt, fc="#FFF4E0", ec=SECONDARY, fs=8.2,
              lw=1.6 if i == len(chain) - 1 else 1.1)
        if i < len(chain) - 1:
            _arr(ax2, (2.2, y - 0.02), (2.2, chain[i + 1][0] + 0.97), color=SECONDARY, lw=1.3)
    ax2.text(2.2, 1.1, "build_phase 取不到 vif 立刻 uvm_fatal，\n路径拼错在 0 时刻暴露，不会拖到 run_phase",
             ha="center", va="center", fontsize=8.0, color="#333333", linespacing=1.4)
    return save(fig, "4.23", "config-db-path-match", output_dir)


def _flow_summary(output_dir: Path | None) -> Path:
    """小结：替换 ASCII 流程块——六步闭环，每步下方两行就是该步的产出。"""
    fig, (ax,) = panel_grid(1, width=11.8, height=3.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.9)
    ax.axis("off")
    stages = [
        ("验证计划", "功能点清单\n覆盖率模型", "#FFF4E0", SECONDARY),
        ("环境搭建", "Agent / SCB\nTLM 连接", "#EAF2F8", PRIMARY),
        ("激励开发", "Sequence\n约束随机", "#FFF9E8", "#B8860B"),
        ("仿真运行", "回归测试\n种子管理", "#EAF2F8", PRIMARY),
        ("覆盖率分析", "空洞识别\n激励调整", "#F5E6F0", PURPLE),
        ("结果评估", "Pass / Fail\nBug 追踪", "#E8F5EE", ACCENT),
    ]
    w, gap = 1.72, 0.22
    for i, (name, items, fc, ec) in enumerate(stages):
        x = 0.3 + i * (w + gap)
        _rbox(ax, x, 1.45, w, 1.35, "", fc=fc, ec=ec, lw=1.4)
        ax.text(x + w / 2, 2.48, name, ha="center", va="center", fontsize=9.2,
                fontweight="bold", color=ec)
        ax.text(x + w / 2, 1.92, items, ha="center", va="center", fontsize=8.2,
                color="#333333", linespacing=1.45)
        if i < len(stages) - 1:
            _arr(ax, (x + w + 0.02, 2.12), (x + w + gap - 0.02, 2.12), color="#333333", lw=1.4)
    ax.text(0.3, 0.95,
            "覆盖率分析发现空洞 -> 回到激励开发补约束，直到空洞清零才进入结果评估：这就是覆盖率驱动验证（CDV）的闭环。",
            fontsize=8.6, color=PURPLE, va="center")
    ax.text(0.3, 0.42,
            "结果评估不通过 -> 回到激励开发或环境搭建定位；每一步的产出都是下一步的输入，对应正文“UVM验证流程总结”。",
            fontsize=8.6, color="#333333", va="center")
    ax.set_title("UVM 验证流程总结：从功能点清单到 Pass/Fail 的六步闭环", fontsize=10.8)
    return save(fig, "4.23", "uvm-flow-summary", output_dir)


def _knowledge_map(output_dir: Path | None) -> Path:
    """小结：五章知识地图——九个知识块各标章节号与关键类名。"""
    nodes = [
        ("comp", "4.19 基础与组件\ncomponent / phase\nfactory / config_db", {"fillcolor": "#EAF2F8"}),
        ("tlm", "4.20 TLM 通信\nport / export / imp\nanalysis_port", {"fillcolor": "#FFF9E8", "color": "#B8860B"}),
        ("seq", "4.20 序列机制\nsequence / sequencer\nseq_item", {"fillcolor": "#FFF9E8", "color": "#B8860B"}),
        ("ral", "4.21 RAL\nuvm_reg / reg_block\nreg_map / adapter", {"fillcolor": "#F5E6F0", "color": PURPLE}),
        ("cdv", "4.21 覆盖率 CDV\ncovergroup / cross\n覆盖率合并", {"fillcolor": "#F5E6F0", "color": PURPLE}),
        ("vip", "4.22 VIP\nMaster / Slave Agent\nprotocol checker", {"fillcolor": "#E8F5EE", "color": ACCENT}),
        ("reg", "4.22 回归\n种子管理\nCI 集成", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
        ("lp", "4.22 低功耗验证\nUPF / 隔离 / 保持\n电源域", {"fillcolor": "#FFF4E0", "color": SECONDARY}),
        ("real", "4.23 实战与小结\ntb_top / run_test\naxi_basic_test", {"fillcolor": "#E8F5EE", "color": ACCENT}),
    ]
    edges = [
        ("comp", "tlm", "组件靠端口相连"),
        ("comp", "vip", "Agent 是 component"),
        ("tlm", "seq", "seq_item_port 取 item"),
        ("tlm", "ral", "adapter 转总线事务"),
        ("seq", "vip", "VIP 内含 sequencer / driver"),
        ("vip", "cdv", "monitor 事务送覆盖模型"),
        ("vip", "reg", "回归批量跑用例"),
        ("vip", "lp", "低功耗序列控电源域"),
        ("vip", "real", "拼进 tb_top"),
        ("cdv", "reg", "以覆盖率为签核标准"),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": 0.32, "ranksep": 0.55},
        node_attrs={"fontsize": 10, "margin": "0.12,0.05"},
    )
    return save_dot(src, "4.23", "uvm-knowledge-map", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TB_DOT, "4.23", "uvm-tb-architecture", output_dir),
        _runflow(output_dir),
        _vip_port_flow(output_dir),
        _axi_write_timing(output_dir),
        _axi_monitor_flow(output_dir),
        _clocking_mirror(output_dir),
        _config_db_path(output_dir),
        _flow_summary(output_dir),
        _knowledge_map(output_dir),
    ]
