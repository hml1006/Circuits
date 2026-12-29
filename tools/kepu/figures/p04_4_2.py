"""4.2 集成电路设计流程：从规格到流片的主干与回流路径。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from common import ACCENT, PRIMARY, SECONDARY, save_dot
from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, point, save

CHAPTERS = ["4.2"]

FLOW_DOT = r"""
digraph icflow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7, fontsize=9];

  spec [label="规格书\n功能 / 性能 / 功耗", fillcolor="#FFF4E0", color="#E69F00"];
  arch [label="架构设计\n模块划分 / 数据通路"];
  rtl  [label="RTL 编码\nVerilog / SystemVerilog"];
  sim  [label="功能验证\n仿真 / 断言 / 覆盖率"];
  syn  [label="逻辑综合\nRTL → 门级网表"];
  dft  [label="DFT 插入\n扫描链 / 测试架构"];
  eqv  [label="等价性检查\nRTL ↔ 网表"];
  pd   [label="物理设计\n布局 / 时钟树 / 布线"];
  pex  [label="寄生提取\nRC 参数"];
  sign [label="签核\nSTA / DRC / LVS / 功耗", fillcolor="#E8F5EE", color="#009E73"];
  tape [label="流片\nGDSII 交付", fillcolor="#F3E8F2", color="#CC79A7"];
  pkg  [label="封装与测试\nCP / FT", fillcolor="#F3E8F2", color="#CC79A7"];

  spec -> arch -> rtl -> sim -> syn -> dft -> eqv -> pd -> pex -> sign -> tape -> pkg;

  sim -> rtl  [style=dashed, color="#D55E00", label="有 bug"];
  sign -> pd  [style=dashed, color="#D55E00", label="不收敛"];
  eqv -> rtl  [style=dashed, color="#D55E00", label="不一致"];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.2）：产物泳道、算例、流片/封装/形式验证配图
# ---------------------------------------------------------------------------


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9, lw=1.2, ls="-"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04", facecolor=fc, edgecolor=ec,
            linewidth=lw, linestyle=ls,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, linespacing=1.35)


def _arrow(ax, x0, y0, x1, y1, color="#444444", lw=1.1, ls="-", rad=0.0):
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls,
                        mutation_scale=12, connectionstyle=f"arc3,rad={rad}"),
    )


def _ic_flow_artifacts(output_dir: Path | None) -> Path:
    """2. 从设计到芯片全流程：阶段与产物泳道，标三处回流。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=7.0)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 8.6)
    ax.axis("off")
    rows = [
        ("规格书", "《规格书》：功能 / 性能 / 功耗 / 面积"),
        ("RTL 编码", "rtl/*.v：RTL 源码"),
        ("功能验证", "验证报告：用例通过率 + 覆盖率"),
        ("逻辑综合", "netlist.v + constraints.sdc"),
        ("物理设计", "chip.def + chip.gds（版图）"),
        ("签核", "签核报告：STA / DRC / LVS"),
        ("流片", "掩模 + 晶圆"),
        ("封装测试", "封装芯片 + 测试结果"),
    ]
    y0, step, h = 7.55, 0.88, 0.56
    ys = [y0 - i * step for i in range(len(rows))]
    ax.set_title("每个阶段都留下一个文件：阶段与产物泳道", fontsize=11)
    ax.text(2.3, 8.2, "设计阶段", ha="center", fontsize=10, color="#333333")
    ax.text(7.55, 8.2, "产物：交给下一步的文件", ha="center", fontsize=10, color="#333333")
    for y, (stage, art) in zip(ys, rows):
        _box(ax, 1.05, y, 2.5, h, stage, fs=9)
        _box(ax, 5.15, y, 4.9, h, art, fc="#E8F5EE", ec=ACCENT, fs=9)
        _arrow(ax, 3.55, y + h / 2, 5.15, y + h / 2, color=GREY)
    # 三处回流：验证不通过、等价性不一致、签核不收敛
    for src, dst, num in ((2, 1, 1), (3, 1, 2), (5, 4, 3)):
        y_src, y_dst = ys[src] + h / 2, ys[dst] + h / 2
        _arrow(ax, 1.05, y_src, 1.05, y_dst, color=SECONDARY, ls="--", rad=-0.32)
        ym = (y_src + y_dst) / 2
        ax.add_patch(Circle((0.42, ym), 0.17, facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.0))
        ax.text(0.42, ym, str(num), ha="center", va="center", fontsize=9, color=SECONDARY)
    ax.text(0.15, 0.3, "虚线是回流：1 验证不通过回 RTL；2 等价性不一致回 RTL；3 签核不收敛回物理设计",
            fontsize=8.5, color=SECONDARY)
    return save(fig, "4.2", "ic-flow-artifacts", output_dir)


def _frontend_dft_flow(output_dir: Path | None) -> Path:
    """2.1 前端设计流程：七步链条与 DFT 协同的三处落点。"""
    fig, (ax,) = panel_grid(1, width=11.0, height=4.8)
    ax.set_xlim(0, 10.8)
    ax.set_ylim(0, 5.1)
    ax.axis("off")
    steps = [
        ("1 规格", "功能 / 性能\n功耗 / 面积", "规格书"),
        ("2 架构", "模块划分\n数据通路", "架构方案"),
        ("3 RTL 编码", "Verilog\nSystemVerilog", "rtl/*.v"),
        ("4 功能验证", "仿真 + 断言\n覆盖率", "验证报告"),
        ("5 逻辑综合", "RTL 到门级网表", "netlist.v"),
        ("6 DFT 插入", "扫描链\n测试架构", "带扫描链网表"),
        ("7 形式验证", "等价性检查", "等价性报告"),
    ]
    w, gap = 1.35, 0.17
    xs = [0.2 + i * (w + gap) for i in range(len(steps))]
    for i, (name, sub, out) in enumerate(steps):
        x = xs[i]
        _box(ax, x, 2.65, w, 0.95, name + "\n" + sub, fs=8)
        _box(ax, x, 1.65, w, 0.55, out, fc="#E8F5EE", ec=ACCENT, fs=7.5)
        _arrow(ax, x + w / 2, 2.65, x + w / 2, 2.2, color=GREY, lw=0.9)
        if i < len(steps) - 1:
            _arrow(ax, x + w, 3.12, xs[i + 1], 3.12)
    _arrow(ax, xs[6] + w / 2, 3.7, xs[2] + w / 2, 3.7, color=SECONDARY, ls="--", rad=0.3)
    ax.text(0.3, 4.6, "有 bug 或等价性不一致：回 RTL 重改", ha="left", fontsize=8.5, color=SECONDARY)
    for k, txt in enumerate(("综合前：规划\n测试架构", "综合中：插入\n扫描链", "综合后：验证\n测试结构")):
        _box(ax, xs[4 + k], 0.5, w, 0.75, txt, fc="#FFF4E0", ec=ORANGE, fs=7.5)
        _arrow(ax, xs[4 + k] + w / 2, 1.65, xs[4 + k] + w / 2, 1.25, color=ORANGE, lw=0.9)
    ax.text(0.25, 0.95, "DFT 协同（可测性设计）", fontsize=9, color=ORANGE, va="center")
    ax.text(0.25, 0.5, "测试结构跟着综合一起进网表，\n不是流片前再补", fontsize=8, color="#333333", va="center")
    return save(fig, "4.2", "frontend-dft-flow", output_dir)


def _backend_flow(output_dir: Path | None) -> Path:
    """2.2 后端设计流程：物理设计四小步 -> 寄生提取 -> 签核 -> 流片，不收敛回流。"""
    fig, (ax,) = panel_grid(1, width=10.4, height=5.4)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.text(0.25, 5.1, "后端四步：把门级网表变成能交付制造的版图", fontsize=10, color="#333333")
    # 1 物理设计
    ax.add_patch(FancyBboxPatch((0.35, 3.55), 9.0, 1.35, boxstyle="round,pad=0.04",
                                facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.2))
    ax.text(0.55, 4.68, "1 物理设计（Physical Design）", fontsize=9.5, color=PRIMARY, va="center")
    subs = ["布图规划\n面积 / 宏单元", "布局\n摆标准单元", "时钟树综合\n降 skew", "布线\n连信号"]
    for i, txt in enumerate(subs):
        x = 0.65 + i * 2.15
        _box(ax, x, 3.72, 1.85, 0.72, txt, fs=8)
        if i < 3:
            _arrow(ax, x + 1.85, 4.08, x + 2.15, 4.08)
    _arrow(ax, 4.85, 3.55, 4.85, 3.15)
    _box(ax, 2.5, 2.6, 4.7, 0.55, "2 寄生参数提取 PEX：抽出导线 R、C（SPEF）", fs=8.5)
    _arrow(ax, 4.85, 2.6, 4.85, 2.25)
    _box(ax, 1.4, 1.6, 7.4, 0.65, "3 签核分析：STA / 功耗 / DRC / LVS 全绿", fc="#E8F5EE", ec=ACCENT, fs=8.5)
    _arrow(ax, 4.85, 1.6, 4.85, 1.2)
    _box(ax, 3.0, 0.55, 4.2, 0.65, "4 流片 Tape-out：GDSII 交晶圆厂", fc="#F3E8F2", ec="#CC79A7", fs=8.5)
    _arrow(ax, 8.8, 1.92, 9.35, 4.2, color=SECONDARY, ls="--", rad=0.45)
    ax.text(8.3, 3.0, "不收敛\n回物理设计", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(0.25, 0.2, "PEX 抽出的寄生 RC 是签核分析的输入：没有它，STA 和功耗都只能估个大概",
            fontsize=8, color="#333333")
    return save(fig, "4.2", "backend-flow", output_dir)


def _counter_journey(output_dir: Path | None) -> Path:
    """走一遍：8 位计数器从 RTL 到签核的四站（数值取自正文：-0.35 ns 违例、0.02 mm^2、500 MHz）。"""
    fig, axes = panel_grid(4, ncols=2, width=5.0, height=3.5)

    # 1 RTL
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(0.3, 6.7, "1 RTL 编码：8 位计数器", fontsize=10, va="top")
    code = ("always @(posedge clk or negedge rst_n)\n"
            "  if (!rst_n) cnt <= 8'd0;\n"
            "  else if (en) cnt <= cnt + 1;")
    ax.text(0.3, 5.7, code, fontsize=8.5, family="monospace", va="top", linespacing=1.8)
    ax.text(0.3, 2.7, "异步复位清零，使能时每个上升沿加 1", fontsize=8.5, va="top", color="#333333")

    # 2 网表
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(0.3, 6.7, "2 逻辑综合：8 个 DFF + 8 位加法器", fontsize=10, va="top")
    for i in range(8):
        x = 0.6 + i * 1.1
        _box(ax, x, 0.9, 0.9, 0.55, "DFF", fs=7.5)
        _arrow(ax, x + 0.45, 1.45, x + 0.45, 2.85, color=GREY, lw=0.8)
    _box(ax, 0.4, 2.85, 9.2, 0.7, "8 位加法器：cnt + 1", fc="#FFF4E0", ec=ORANGE, fs=8.5)
    ax.plot([5.0, 5.0, 0.2, 0.2], [3.55, 4.25, 4.25, 1.175], color=PRIMARY, lw=1.1)
    ax.annotate("", xy=(0.6, 1.175), xytext=(0.2, 1.175),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.1))
    ax.text(2.5, 4.4, "cnt 回写到 D 端", fontsize=8, color=PRIMARY)
    ax.text(0.4, 0.3, "clk 500 MHz / 异步复位 rst_n / 使能 en", fontsize=8, color="#333333")

    # 3 版图
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.text(0.3, 6.7, "3 物理设计：布局布线后的小版图", fontsize=10, va="top")
    ax.add_patch(Rectangle((0.8, 1.1), 8.4, 4.6, facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.2))
    for i in range(8):
        ax.add_patch(Rectangle((1.1 + i * 0.66, 1.5), 0.52, 1.0, facecolor="#EAF2F8",
                               edgecolor=PRIMARY, lw=0.8))
        ax.plot([1.36 + i * 0.66, 1.36 + i * 0.66], [2.5, 3.4], color=GREY, lw=0.6)
    ax.text(1.1, 2.72, "8 个 DFF 排成一行", fontsize=7.5, color="#333333")
    ax.add_patch(Rectangle((1.1, 3.4), 5.3, 1.7, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax.text(3.75, 4.25, "加法器（组合逻辑）", ha="center", va="center", fontsize=8)
    ax.text(7.4, 3.7, "布线：\n线长决定\n寄生 RC", fontsize=8, color=SECONDARY, va="center")
    ax.text(0.8, 0.55, r"面积预算 $\leq 0.02\,\mathrm{mm}^2$（40 nm 工艺）", fontsize=8, color="#333333")

    # 4 签核
    ax = axes[3]
    ax.set_xlim(-0.5, 0.45)
    ax.set_ylim(-0.75, 1.8)
    ax.barh([1], [-0.35], height=0.5, color=SECONDARY)
    ax.barh([0], [0.15], height=0.5, color=ACCENT)
    ax.axvline(0, color="#333333", lw=1.0)
    ax.set_yticks([0, 1], ["修后\n流水 + LVT", "修前"])
    ax.text(-0.17, 1.34, "-0.35 ns 违例", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(0.0, 0.38, "转正（示意 +0.15 ns）", ha="left", fontsize=8, color=ACCENT)
    ax.set_xlabel("时序裕量 slack (ns)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("4 签核：STA 从违例到转正", fontsize=10)
    ax.text(-0.48, -0.62, "另：DRC 报两处间距错误，修完重跑 LVS 通过", fontsize=7.5, color="#333333")
    return save(fig, "4.2", "counter-journey", output_dir)


def _spec_to_constraints(output_dir: Path | None) -> Path:
    """3. 设计规格：八条规格各自落到哪个环节、变成什么约束（数值取自走一遍算例）。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=6.4)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0.9, 9.4)
    ax.axis("off")
    rows = [
        ("功能描述", "RTL / 功能验证", "测试用例、断言、覆盖率目标"),
        ("接口定义", "逻辑综合 / STA", "引脚表、I/O 时序约束"),
        ("性能指标", "逻辑综合 / 签核", "时钟周期（500 MHz 对应 2 ns）"),
        ("功耗预算", "功耗签核", "最大 / 待机功耗上限"),
        ("面积约束", "布图规划", r"面积预算（如 $0.02\,\mathrm{mm}^2$）"),
        ("工艺节点", "选库 / 签核", "标准单元库、工艺角、电压温度范围"),
        ("测试策略", "DFT", "扫描链、测试覆盖率目标"),
        ("合规性", "协议验证", "标准一致性检查（USB / PCIe 等）"),
    ]
    ax.set_title("规格书上的每一条，最后都变成某个环节的一条约束", fontsize=11)
    ax.text(1.3, 8.95, "规格书条目", ha="center", fontsize=10, color="#333333")
    ax.text(4.42, 8.95, "用在哪个环节", ha="center", fontsize=10, color="#333333")
    ax.text(8.42, 8.95, "变成什么约束", ha="center", fontsize=10, color="#333333")
    for i, (a, b, c) in enumerate(rows):
        y = 8.25 - i * 0.98
        _box(ax, 0.15, y - 0.31, 2.3, 0.62, a, fs=9)
        _box(ax, 3.05, y - 0.31, 2.75, 0.62, b, fs=8.5)
        _box(ax, 6.4, y - 0.31, 4.05, 0.62, c, fc="#E8F5EE", ec=ACCENT, fs=8.5)
        _arrow(ax, 2.45, y, 3.05, y, color=GREY, lw=0.9)
        _arrow(ax, 5.8, y, 6.4, y, color=GREY, lw=0.9)
    return save(fig, "4.2", "spec-to-constraints", output_dir)


def _arch_block_diagram(output_dir: Path | None) -> Path:
    """4. 架构设计：规格拆成数据通路 + 控制 FSM + 存储 + 总线，标握手与 PPA 账本。"""
    fig, (ax,) = panel_grid(1, width=9.8, height=6.0)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.set_title("架构设计：把规格书拆成四个框", fontsize=11)
    _box(ax, 0.9, 4.4, 4.3, 1.15, "数据通路\n加法器 / 流水线寄存器 / 多路选择", fs=9)
    _box(ax, 6.0, 4.4, 4.3, 1.15, "存储\n寄存器堆 / SRAM / ROM", fs=9)
    _box(ax, 0.9, 2.75, 9.4, 0.85, "片上总线（AMBA / AXI）：谁用总线谁先握手 valid / ready",
         fc="#FFF4E0", ec=ORANGE, fs=9)
    _box(ax, 0.9, 1.0, 4.3, 1.15, "控制 FSM\n状态机 + 握手协议 + 仲裁", fs=9)
    _box(ax, 6.0, 1.0, 4.3, 1.15, "输入 / 输出接口\n引脚、协议、缓冲", fs=9)
    _arrow(ax, 3.05, 4.4, 3.05, 3.6)
    _arrow(ax, 8.15, 4.4, 8.15, 3.6)
    _arrow(ax, 3.05, 2.75, 3.05, 2.15)
    _arrow(ax, 8.15, 2.75, 8.15, 2.15)
    ax.text(3.25, 4.0, "握手：valid / ready", fontsize=7.5, color="#333333", va="center")
    ax.text(8.35, 4.0, "握手：valid / ready", fontsize=7.5, color="#333333", va="center")
    ax.text(0.9, 0.45, "PPA 预算怎么分：性能压在数据通路的最长路径上；面积大头在存储；功耗看总线和时钟翻转",
            fontsize=8.5, color="#333333")
    return save(fig, "4.2", "arch-block-diagram", output_dir)


def _ppa_tradeoff(output_dir: Path | None) -> Path:
    """4.2 架构评估：性能 / 功耗 / 面积三角互相牵制，改一个另两个要还债。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=5.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.add_patch(Polygon([(5.0, 6.3), (1.8, 1.9), (8.2, 1.9)], closed=True,
                         facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.2))
    _box(ax, 3.5, 5.95, 3.0, 0.7, "性能：跑多快", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _box(ax, 0.2, 1.55, 3.2, 0.7, "功耗：费多少电", fc="#EAF2F8", ec=PRIMARY, fs=9)
    _box(ax, 6.4, 1.55, 3.2, 0.7, "面积：占多大", fc="#EAF2F8", ec=PRIMARY, fs=9)
    ax.text(2.45, 4.5, "提频率\n面积 + 功耗都涨", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(7.55, 4.5, "缩面积\n并行度降，速度变慢", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(5.0, 1.3, "降功耗：降频或关掉空闲模块，速度跟着降", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(5.0, 3.7, "同一个规格书，\n三个指标不能同时最优：\n改一个，另外两个要还债", ha="center",
            fontsize=9, color="#333333")
    ax.text(0.2, 0.35, "评估手段：C / C++ / SystemC 性能模型 + 面积估算 + 功耗估算，先算账再动手",
            fontsize=8.5, color="#333333")
    return save(fig, "4.2", "ppa-tradeoff", output_dir)


def _formal_verification(output_dir: Path | None) -> Path:
    """8. 形式验证：等价性检查按寄存器切锥逐个比；模型检查穷举状态，仿真只走一条路。"""
    fig, axes = panel_grid(2, width=5.2, height=3.9)

    # 左：等价性检查
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("等价性检查：按寄存器切锥逐个比", fontsize=10)
    ax.text(2.5, 6.75, "RTL 源码", ha="center", fontsize=9, color=PRIMARY)
    ax.text(7.5, 6.75, "门级网表", ha="center", fontsize=9, color=PRIMARY)
    for x0, lab in ((0.5, "RTL 逻辑锥"), (5.5, "网表逻辑锥")):
        ax.add_patch(Polygon([(x0, 2.2), (x0 + 3.8, 2.2), (x0 + 2.9, 5.4), (x0 + 0.9, 5.4)],
                             closed=True, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax.text(x0 + 1.9, 3.9, lab, ha="center", va="center", fontsize=8.5)
        _box(ax, x0 + 1.2, 5.75, 1.4, 0.55, "FF", fs=8.5)
    ax.add_patch(Circle((5.0, 1.3), 0.42, facecolor="#FFF4E0", edgecolor=SECONDARY, lw=1.2))
    ax.text(5.0, 1.3, "=", ha="center", va="center", fontsize=14, color=SECONDARY)
    _arrow(ax, 3.0, 2.2, 4.65, 1.42, color=SECONDARY, lw=1.0)
    _arrow(ax, 7.0, 2.2, 5.35, 1.42, color=SECONDARY, lw=1.0)
    ax.text(5.0, 0.5, "每个寄存器切一个锥，两侧输出必须一致；\n不需要激励，所有输入组合都被比到",
            ha="center", fontsize=8, color="#333333")

    # 右：模型检查 vs 仿真
    ax = axes[1]
    ax.set_xlim(0, 8.8)
    ax.set_ylim(0.0, 5.7)
    ax.axis("off")
    ax.set_title("模型检查 vs 仿真：一个走遍所有路", fontsize=10)
    nodes = {
        0: (0.9, 3.1), 1: (2.0, 4.3), 2: (1.9, 1.9), 3: (3.1, 4.9), 4: (3.0, 3.2),
        5: (3.2, 1.5), 6: (4.2, 4.2), 7: (4.3, 2.5), 8: (5.3, 3.4), 9: (5.6, 1.5),
        10: (6.5, 2.7), 11: (7.2, 4.2),
    }
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 4), (2, 5), (3, 6), (4, 6), (4, 7),
             (5, 7), (6, 8), (7, 8), (7, 9), (8, 10), (9, 10), (10, 11), (8, 11)]
    path = [(0, 1), (1, 4), (4, 7), (7, 8), (8, 10)]
    for a, b in edges:
        xa, ya = nodes[a]
        xb, yb = nodes[b]
        if (a, b) in path:
            _arrow(ax, xa, ya, xb, yb, color=SECONDARY, lw=1.8)
        else:
            _arrow(ax, xa, ya, xb, yb, color=GREY, lw=0.8)
    for k, (x, y) in nodes.items():
        if k == 9:
            ax.add_patch(Circle((x, y), 0.2, facecolor=SECONDARY, edgecolor=SECONDARY))
            ax.text(x, y, "X", ha="center", va="center", fontsize=9, color="white")
        else:
            ax.add_patch(Circle((x, y), 0.2, facecolor=ORANGE if k == 0 else SKY,
                                edgecolor=PRIMARY, lw=0.8))
    ax.text(0.35, 3.55, "复位态", fontsize=8, color=ORANGE)
    ax.text(5.9, 0.95, "属性 P 不成立（仿真没走到）", ha="center", fontsize=8, color=SECONDARY)
    ax.text(0.15, 0.55, "蓝点：模型检查穷举所有可达状态，逐个验属性 P", fontsize=7.5, color="#333333")
    ax.text(0.15, 0.2, "橙线：仿真只走一条路径；红叉：P 不成立的状态", fontsize=7.5, color="#333333")
    return save(fig, "4.2", "formal-verification", output_dir)


def _tapeout_mask_wafer(output_dir: Path | None) -> Path:
    """10. 流片：版图分层 -> 每层一张掩模 -> 逐层曝光到晶圆，并标交付物去向。"""
    fig, (ax,) = panel_grid(1, width=11.0, height=6.4)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    layers = [("N 阱", "#D6EAF8"), ("有源区 AA", "#D5F5E3"), ("多晶硅 Poly", "#FDEBD0"),
              ("接触孔 Contact", "#E5E7E9"), ("金属 M1", "#E8DAEF")]
    ys = [5.55 - i * 0.75 for i in range(5)]
    ax.text(0.3, 6.65, "版图：GDSII 里的 5 个图层", fontsize=10, color=PRIMARY)
    ax.text(4.3, 6.65, "掩模：一层一张", fontsize=10, color="#333333")
    ax.text(8.2, 6.65, "晶圆：掩模逐层曝光", fontsize=10, color=ACCENT)
    for i, ((name, c), y) in enumerate(zip(layers, ys)):
        ax.add_patch(Rectangle((0.3 + i * 0.12, y), 2.6, 0.52, facecolor=c, edgecolor="#555555", lw=0.8))
        ax.text(1.6 + i * 0.12, y + 0.26, name, ha="center", va="center", fontsize=8.5)
        ax.add_patch(Rectangle((4.3, y), 2.2, 0.52, facecolor="#F8F9F9", edgecolor="#555555",
                               lw=0.8, hatch="///"))
        ax.text(5.4, y + 0.26, "掩模 %d" % (i + 1), ha="center", va="center", fontsize=8.5,
                bbox=dict(fc="white", ec="none", pad=0.6))
        _arrow(ax, 3.1 + i * 0.12, y + 0.26, 4.3, y + 0.26, color=GREY, lw=0.9)
        ax.plot([6.5, 6.9], [y + 0.26, y + 0.26], color=GREY, lw=0.9)
    ax.plot([6.9, 6.9], [ys[4] + 0.26, ys[0] + 0.26], color=GREY, lw=1.0)
    _arrow(ax, 6.9, 4.0, 8.05, 3.9, color=GREY, lw=1.0)
    ax.text(7.15, 4.35, "逐层曝光", fontsize=8, color="#333333")
    wafer = Circle((10.0, 3.7), 1.85, facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.3)
    ax.add_patch(wafer)
    for ix in range(5):
        for iy in range(5):
            r = Rectangle((8.25 + ix * 0.7, 1.95 + iy * 0.7), 0.6, 0.6, facecolor="#EAF2F8",
                          edgecolor=PRIMARY, lw=0.5)
            ax.add_patch(r)
            r.set_clip_path(wafer)
    deliver = [
        (0.3, "GDSII / OASIS 版图数据\n去向：掩模厂制版 + 晶圆厂留档"),
        (4.2, "掩模制作数据\n去向：掩模厂，一层版图一张掩模"),
        (8.1, "测试向量与测试程序\n去向：测试厂做 CP / FT"),
    ]
    for x, txt in deliver:
        _box(ax, x, 0.35, 3.7, 0.8, txt, fc="#E8F5EE", ec=ACCENT, fs=8)
    return save(fig, "4.2", "tapeout-mask-wafer", output_dir)


def _tapeout_deliverables(output_dir: Path | None) -> Path:
    """10.2 流片数据：五类交付物各交给谁、用来做什么。"""
    fig, (ax,) = panel_grid(1, width=10.2, height=4.8)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    ax.set_title("流片交付包：五类数据，各有各的接收方", fontsize=11)
    ax.text(2.2, 4.78, "流片要交的数据", ha="center", fontsize=10, color="#333333")
    ax.text(8.4, 4.78, "交给谁 / 用来做什么", ha="center", fontsize=10, color="#333333")
    items = [
        ("GDSII / OASIS 版图数据", 4.2, 3.85),
        ("掩模版制作数据", 3.45, 3.65),
        ("工艺参数文件", 2.7, 2.7),
        ("测试向量与测试程序", 1.95, 1.95),
        ("封装信息", 1.2, 1.2),
    ]
    for txt, y, _y2 in items:
        _box(ax, 0.2, y - 0.28, 4.0, 0.56, txt, fs=9)
    recipients = [
        (3.45, 0.7, "掩模厂\n一层版图做一张掩模", "#EAF2F8", PRIMARY),
        (2.35, 0.7, "晶圆厂\n按工艺参数与工艺角流片", "#EAF2F8", PRIMARY),
        (1.6, 0.7, "测试厂\n用测试向量跑 CP / FT", "#E8F5EE", ACCENT),
        (0.85, 0.7, "封装厂\n按外形、引脚与材料封装", "#F3E8F2", "#CC79A7"),
    ]
    for y, h, txt, fc, ec in recipients:
        _box(ax, 6.6, y, 3.6, h, txt, fc=fc, ec=ec, fs=8.5)
    for _txt, y, y2 in items:
        _arrow(ax, 4.2, y, 6.6, y2, color=GREY, lw=0.9)
    return save(fig, "4.2", "tapeout-deliverables", output_dir)


def _package_types(output_dir: Path | None) -> Path:
    """11.1 封装：五种常见封装外形、引脚密度与场景，下方标出封装在流程中的位置。"""
    fig, (ax,) = panel_grid(1, width=11.0, height=6.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_title("五种常见封装：引脚越多，封装越贴近芯片底面", fontsize=11)
    centers = [1.0, 3.0, 5.0, 7.0, 9.0]

    # DIP
    cx = centers[0]
    ax.add_patch(Rectangle((cx - 0.55, 4.4), 1.1, 0.45, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    for k in range(5):
        x = cx - 0.42 + k * 0.21
        ax.plot([x, x], [4.4, 4.05], color="#555555", lw=0.9)
        ax.plot([x, x], [4.85, 5.2], color="#555555", lw=0.9)

    # QFP
    cx = centers[1]
    ax.add_patch(Rectangle((cx - 0.5, 4.35), 1.0, 0.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    for k in range(4):
        t = cx - 0.33 + k * 0.22
        ax.plot([t, t], [4.95, 5.25], color="#555555", lw=0.9)
        ax.plot([t, t], [4.35, 4.05], color="#555555", lw=0.9)
        ax.plot([cx - 0.5, cx - 0.8], [4.47 + k * 0.12, 4.47 + k * 0.12], color="#555555", lw=0.9)
        ax.plot([cx + 0.5, cx + 0.8], [4.47 + k * 0.12, 4.47 + k * 0.12], color="#555555", lw=0.9)

    # BGA
    cx = centers[2]
    ax.add_patch(Rectangle((cx - 0.55, 4.3), 1.1, 0.7, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    for ix in range(5):
        for iy in range(3):
            ax.add_patch(Circle((cx - 0.42 + ix * 0.21, 4.42 + iy * 0.22), 0.055,
                                facecolor=ORANGE, edgecolor="#555555", lw=0.4))

    # CSP
    cx = centers[3]
    ax.add_patch(Rectangle((cx - 0.35, 4.42), 0.7, 0.5, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    for ix in range(4):
        for iy in range(3):
            ax.add_patch(Circle((cx - 0.24 + ix * 0.16, 4.52 + iy * 0.16), 0.045,
                                facecolor=ORANGE, edgecolor="#555555", lw=0.4))

    # SiP
    cx = centers[4]
    ax.add_patch(Rectangle((cx - 0.6, 4.2), 1.2, 0.85, facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.0))
    for dx, w, lab in ((-0.52, 0.34, "RF"), (-0.14, 0.34, "数字"), (0.24, 0.30, "模拟")):
        ax.add_patch(Rectangle((cx + dx, 4.45), w, 0.42, facecolor="#FFFFFF", edgecolor=ACCENT, lw=0.8))
        ax.text(cx + dx + w / 2, 4.66, lab, ha="center", va="center", fontsize=6)
        ax.plot([cx + dx + w / 2, cx + dx + w / 2], [4.45, 4.3], color=GREY, lw=0.7)

    info = [
        ("DIP 双列直插", "引脚密度：低", "场景：教学、原型、低引脚"),
        ("QFP 四方扁平", "引脚密度：中", "场景：MCU、中低引脚"),
        ("BGA 球栅阵列", "引脚密度：高", "场景：CPU / SoC 高引脚"),
        ("CSP 芯片级封装", "密度：高（体积小）", "场景：手机等便携设备"),
        ("SiP 系统级封装", "密度：按所含芯片", "场景：RF + 数字 + 模拟合封"),
    ]
    for cx, (name, dens, scene) in zip(centers, info):
        ax.text(cx, 3.55, name, ha="center", fontsize=9.5)
        ax.text(cx, 3.15, dens, ha="center", fontsize=8, color=PRIMARY)
        ax.text(cx, 2.75, scene, ha="center", fontsize=7.5, color="#333333")

    # 流程位置
    ax.text(0.3, 1.85, "封装在流程中的位置", fontsize=9.5, color="#333333")
    flow = [
        (0.3, 1.8, "晶圆", "#EAF2F8", PRIMARY),
        (2.7, 2.3, "CP 测试\n探针，封装前", "#EAF2F8", PRIMARY),
        (5.6, 1.8, "封装", "#FFF4E0", ORANGE),
        (8.0, 2.0, "FT 测试\n成品，封装后", "#E8F5EE", ACCENT),
    ]
    for x, w, txt, fc, ec in flow:
        _box(ax, x, 0.6, w, 0.8, txt, fc=fc, ec=ec, fs=8.5)
    for x0, x1 in ((2.1, 2.7), (5.0, 5.6), (7.4, 8.0)):
        _arrow(ax, x0, 1.0, x1, 1.0)
    return save(fig, "4.2", "package-types", output_dir)


def _cp_ft_test(output_dir: Path | None) -> Path:
    """11.2 测试：CP 在封装前用探针，FT 在封装后全温全速，可靠性另做抽检。"""
    fig, (ax,) = panel_grid(1, width=10.6, height=5.4)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    # CP
    wafer = Circle((1.7, 3.5), 1.25, facecolor="#F4F8FC", edgecolor=PRIMARY, lw=1.2)
    ax.add_patch(wafer)
    for ix in range(4):
        for iy in range(4):
            r = Rectangle((0.85 + ix * 0.45, 2.65 + iy * 0.45), 0.38, 0.38, facecolor="#EAF2F8",
                          edgecolor=PRIMARY, lw=0.5)
            ax.add_patch(r)
            r.set_clip_path(wafer)
    ax.add_patch(Rectangle((1.47, 3.53), 0.38, 0.38, facecolor=ORANGE, edgecolor=ORANGE, lw=0.8))
    for dx in (-0.35, 0.0, 0.35):
        ax.plot([1.66 + dx, 1.66], [5.1, 3.9], color="#333333", lw=1.0)
    ax.add_patch(Rectangle((1.1, 5.1), 1.15, 0.22, facecolor="#E5E7E9", edgecolor="#555555", lw=0.8))
    ax.text(1.66, 5.48, "探针卡", ha="center", fontsize=8, color="#333333")
    ax.text(0.2, 1.75, "CP：晶圆测试", fontsize=10, color=PRIMARY)
    ax.text(0.2, 1.3, "探针接触焊盘，封装前先剔除坏片", fontsize=8, color="#333333")
    # FT
    ax.add_patch(Rectangle((4.15, 2.55), 2.2, 1.6, facecolor="#F8F9F9", edgecolor=GREY, lw=1.0, ls="--"))
    ax.add_patch(Rectangle((4.55, 3.05), 1.4, 0.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    for k in range(4):
        x = 4.7 + k * 0.33
        ax.plot([x, x], [3.05, 2.8], color="#555555", lw=0.9)
    ax.text(5.25, 3.35, "封装成品", ha="center", va="center", fontsize=7.5)
    ax.text(4.28, 2.68, "测试座", ha="left", va="center", fontsize=7.5, color=GREY)
    _box(ax, 6.6, 2.95, 1.6, 0.8, "测试机\n全温全速", fs=8)
    _arrow(ax, 6.35, 3.35, 6.6, 3.35, color=GREY, lw=1.0)
    ax.text(4.15, 1.75, "FT：成品测试", fontsize=10, color=PRIMARY)
    ax.text(4.15, 1.3, "封装后跑测试向量，全温度全速", fontsize=8, color="#333333")
    # 可靠性
    ax.text(8.5, 4.65, "可靠性测试（抽一批）", fontsize=9.5, color=ORANGE)
    for y, txt in ((3.75, "HTOL\n高温加电老化"), (2.85, "温度循环\n冷热冲击"), (1.95, "ESD\n静电放电")):
        _box(ax, 8.5, y, 1.9, 0.68, txt, fc="#FFF4E0", ec=ORANGE, fs=8)
    ax.text(0.3, 0.5, "流程顺序：CP（晶圆）-> 封装 -> FT（成品）-> 可靠性抽检", fontsize=9, color="#333333")
    return save(fig, "4.2", "cp-ft-test", output_dir)


def _asic_cost_curve(output_dir: Path | None) -> Path:
    """12.2 ASIC：NRE 一次性付费、单颗便宜；批量越大越划算（示意数字）。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=4.2)
    x = np.linspace(0, 30, 300)
    asic = 5 + 0.05 * x
    fpga = 0.5 * x
    ax.plot(x, asic, color=PRIMARY, lw=2.0, label="ASIC：NRE 500 万 + 单颗 5 美元")
    ax.plot(x, fpga, color=ORANGE, lw=2.0, label="FPGA：单颗 50 美元，无 NRE")
    xc = 5 / (0.5 - 0.05)
    ax.axvline(xc, color=GREY, ls=":", lw=1.0)
    point(ax, xc, 5 + 0.05 * xc, "交叉点：约 %.0f 万颗" % xc, dx=12, dy=-24, color=SECONDARY)
    ax.annotate("ASIC 先付掉 NRE\n（设计 + 掩模）", xy=(0.6, 5.05), xytext=(1.2, 9.4),
                fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(18.0, 4.6, "FPGA：批量越大总价越高", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 16)
    ax.set_xlabel("批量（万颗）")
    ax.set_ylabel("总成本（百万美元）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("ASIC 与 FPGA 的总成本：批量越大，ASIC 越划算（示意数字）", fontsize=10)
    return save(fig, "4.2", "asic-cost-curve", output_dir)


def _soc_block(output_dir: Path | None) -> Path:
    """12.3 SoC：处理器、存储、总线、外设、模拟 IP 集成在一颗芯片上。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=5.8)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.8)
    ax.axis("off")
    _box(ax, 0.3, 4.35, 4.2, 1.15, "处理器核心\nCPU / GPU / DSP / NPU", fs=9)
    _box(ax, 5.4, 4.35, 4.8, 1.15, "存储器\nSRAM / Cache / ROM", fs=9)
    _box(ax, 0.3, 2.75, 9.9, 0.85, "片上总线：AMBA / AXI / CHI（谁用总线谁先握手）",
         fc="#FFF4E0", ec=ORANGE, fs=9)
    _box(ax, 0.3, 1.0, 4.6, 1.15, "外设接口\nUART / SPI / I2C / USB / PCIe", fs=9)
    _box(ax, 5.7, 1.0, 4.5, 1.15, "模拟 IP\nPLL / ADC / DAC / PMU", fs=9)
    _arrow(ax, 2.4, 4.35, 2.4, 3.6)
    _arrow(ax, 7.8, 4.35, 7.8, 3.6)
    _arrow(ax, 2.6, 2.75, 2.6, 2.15)
    _arrow(ax, 7.95, 2.75, 7.95, 2.15)
    ax.text(0.3, 0.45, "一颗芯片装下整个系统：各块按自己的电压域和工艺需求设计，再靠总线和握手接起来",
            fontsize=8.5, color="#333333")
    return save(fig, "4.2", "soc-block", output_dir)


def _sip_vs_soc(output_dir: Path | None) -> Path:
    """12.4 SiP：多颗不同工艺的芯片装进同一个封装，与单芯片 SoC 对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 8)
    ax1.axis("off")
    ax1.set_title("SoC：一颗裸片装下全部功能", fontsize=10)
    ax1.add_patch(Rectangle((0.8, 1.6), 8.4, 4.6, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.2))
    ax1.text(5.0, 6.55, "同一工艺、同一块硅片", ha="center", fontsize=8.5, color=PRIMARY)
    for x, name in ((1.2, "数字逻辑"), (4.0, "RF 射频"), (6.8, "模拟 IP")):
        ax1.add_patch(Rectangle((x, 2.6), 2.2, 2.4, facecolor="#FFFFFF", edgecolor=PRIMARY, lw=0.9))
        ax1.text(x + 1.1, 3.8, name, ha="center", va="center", fontsize=8.5)
    ax1.text(5.0, 1.0, "射频和数字要互相迁就：折中工艺、面积、噪声", ha="center", fontsize=8, color="#333333")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8)
    ax2.axis("off")
    ax2.set_title("SiP：多颗芯片装进同一个封装", fontsize=10)
    ax2.add_patch(Rectangle((0.6, 1.5), 8.8, 5.2, facecolor="#F8F9F9", edgecolor=GREY, lw=1.0, ls="--"))
    ax2.text(9.2, 6.85, "封装外壳", ha="right", fontsize=8, color=GREY)
    ax2.add_patch(Rectangle((1.0, 2.4), 8.0, 1.0, facecolor="#E8F5EE", edgecolor=ACCENT, lw=1.0))
    ax2.text(5.0, 2.9, "封装基板（走线与凸点）", ha="center", va="center", fontsize=8.5)
    for x, name in ((1.2, "RF 芯片\n专长工艺"), (3.9, "数字芯片\n先进节点"), (6.6, "模拟芯片\n成熟节点")):
        ax2.add_patch(Rectangle((x, 3.5), 2.1, 1.5, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
        ax2.text(x + 1.05, 4.25, name, ha="center", va="center", fontsize=8)
        for k in range(3):
            ax2.plot([x + 0.35 + k * 0.7, x + 0.35 + k * 0.7], [3.5, 3.4], color=GREY, lw=0.8)
    ax2.text(5.0, 1.0, "各用最合适的工艺：开发周期短、混合工艺可行", ha="center", fontsize=8, color="#333333")
    return save(fig, "4.2", "sip-vs-soc", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(FLOW_DOT, "4.2", "ic-design-flow", output_dir),
        _ic_flow_artifacts(output_dir),
        _frontend_dft_flow(output_dir),
        _backend_flow(output_dir),
        _counter_journey(output_dir),
        _spec_to_constraints(output_dir),
        _arch_block_diagram(output_dir),
        _ppa_tradeoff(output_dir),
        _formal_verification(output_dir),
        _tapeout_mask_wafer(output_dir),
        _tapeout_deliverables(output_dir),
        _package_types(output_dir),
        _cp_ft_test(output_dir),
        _asic_cost_curve(output_dir),
        _soc_block(output_dir),
        _sip_vs_soc(output_dir),
    ]
