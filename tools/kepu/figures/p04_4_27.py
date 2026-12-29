"""4.27 形式验证（四）：应用版图与典型性质清单。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.27"]

APP_MAP = r"""
digraph apps {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  root [label="形式验证\n用在哪", fillcolor="#FFF4E0", color="#D55E00", fontsize=11];

  ctrl [label="控制逻辑", fillcolor="#DCEBF7"];
  arb  [label="仲裁器\n互斥 / 公平"];
  fifo [label="FIFO\n满空 / 顺序"];
  fsm  [label="状态机\n可达 / 死锁"];

  proto [label="协议接口", fillcolor="#DCEBF7"];
  axi [label="AXI\n握手 / 响应"];
  pcie [label="PCIe\n长度 / 流控"];

  data [label="数据通路", fillcolor="#E8F5EE", color="#009E73"];
  alu [label="ALU\n运算 / 标志"];

  scope [label="验证层次", fillcolor="#F5E6F0", color="#CC79A7"];
  mod [label="模块级\n可证明完整性质"];
  sub [label="子系统级\n抽象 + 黑盒"];
  sys [label="系统级\n主要查接口"];

  root -> ctrl; root -> proto; root -> data; root -> scope;
  ctrl -> arb; ctrl -> fifo; ctrl -> fsm;
  proto -> axi; proto -> pcie;
  data -> alu;
  scope -> mod; scope -> sub; scope -> sys;
}
"""


def _property_table(output_dir: Path | None) -> Path:
    """按应用列典型性质与最易漏的风险。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.4, 4.0))
    ax.axis("off")

    rows = [
        ["应用", "先证什么性质", "最容易漏的点"],
        ["仲裁器", "互斥 grant、无 req 不发 grant", "长期无 grant 的饿死"],
        ["FIFO", "满空标志、指针回绕、顺序", "异步跨时钟域的同步延迟"],
        ["状态机", "非法状态不可达、无死锁", "紧急输入下的跳转"],
        ["协议接口", "VALID 保持、必有响应、流控", "反压时的超时与边界长度"],
        ["数据通路", "运算结果、标志位与位宽", "进位、溢出、符号扩展"],
    ]
    colors = [PRIMARY] + [OKABE_ITO["black"]] * 5
    table = ax.table(cellText=rows, cellLoc="left", loc="center",
                     colWidths=[0.17, 0.43, 0.40])
    table.auto_set_font_size(False)
    table.set_fontsize(9.2)
    table.scale(1.0, 1.75)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor("#EAF2F8")
            cell.set_text_props(fontweight="bold", color=colors[0])
        elif r % 2 == 0:
            cell.set_facecolor("#F7F9FB")
        else:
            cell.set_facecolor("white")

    ax.set_title("应用不同，性质清单不同：先写“最怕什么”，再写断言",
                 fontsize=11, fontweight="bold", color="#333333", pad=14)
    fig.tight_layout()
    return save_svg(fig, "4.27", "formal-app-properties", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.27）：应用场景波形、状态图与性质对应
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, save, timing

TRAFFIC_FSM = r"""
digraph traffic {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.4;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  rst [label="复位 rst_n=0", fillcolor="#F2F2F2", color="#777777"];
  red [label="S_RED\n2'b00\n（红灯）", fillcolor="#FBE3E0", color="#D55E00"];
  green [label="S_GREEN\n2'b01\n（绿灯）", fillcolor="#E8F5EE", color="#009E73"];
  yellow [label="S_YELLOW\n2'b10\n（黄灯）", fillcolor="#FFF4E0", color="#E69F00"];
  bad [label="2'b11\n非法状态\n（不可达）", fillcolor="#FFFFFF", color="#D55E00", style="dashed,rounded,filled"];

  rst -> red [label="a_reset：复位后 state == S_RED"];
  red -> green [label="计时到：a_no_deadlock\n（20 拍内必须离开 S_RED）"];
  green -> yellow [label="计时到：a_legal_trans\n（GREEN && !emergency 只能去 GREEN 或 YELLOW）"];
  yellow -> red [label="计时到"];
  green -> red [label="emergency：a_emergency\n（emergency |=> state == S_RED）", color="#D55E00", fontcolor="#D55E00", penwidth=1.5];
  red -> red [label="emergency 仍保持 RED", color="#D55E00", fontcolor="#D55E00"];
  red -> bad [label="任何时刻禁止进入\na_no_illegal：state != 2'b11", style=dashed, color="#D55E00", fontcolor="#D55E00", arrowhead="none", constraint=false];
}
"""


def _arbiter_wave(output_dir: Path | None) -> Path:
    """走一遍：4 路仲裁器固定优先级饿死 bit1，改轮转后 bit1 拿到授权。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.8, height=2.9)

    rows1 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 1},
        {"name": "req[2]", "kind": "levels", "levels": [(0, 1, 0), (1, 12, 1)]},
        {"name": "req[1]", "kind": "levels", "levels": [(0, 1, 0), (1, 12, 1)]},
        {"name": "grant[2]", "kind": "levels", "levels": [(0, 1, 0), (1, 12, 1)]},
        {"name": "grant[1]", "kind": "levels", "levels": [(0, 12, 0)], "color": SECONDARY},
    ]
    timing(ax1, rows1, t_max=12, lane_h=0.78, level=0.27,
           marks=[(1, "t=1：req=4'b0110 同时到达")],
           phases=[(1, 12, "固定优先级：grant[1] 一直为 0，$onehot0(grant) 成立但 s_eventually grant[1] 失败", "#FBE3E0")])
    ax1.set_title("反例：req[1] 持续有效 100 拍，grant 却一直给 req[2]，bit1 被饿死", fontsize=9.6)
    ax1.set_xlabel("时钟周期（拍）")

    rows2 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 12, "period": 1},
        {"name": "req[2]", "kind": "levels", "levels": [(0, 1, 0), (1, 12, 1)]},
        {"name": "req[1]", "kind": "levels", "levels": [(0, 1, 0), (1, 12, 1)]},
        {"name": "grant[2]", "kind": "levels",
         "levels": [(0, 1, 0), (1, 3, 1), (3, 5, 0), (5, 7, 1), (7, 9, 0), (9, 11, 1), (11, 12, 0)]},
        {"name": "grant[1]", "kind": "levels",
         "levels": [(0, 3, 0), (3, 5, 1), (5, 7, 0), (7, 9, 1), (9, 11, 0), (11, 12, 1)], "color": GREEN},
    ]
    timing(ax2, rows2, t_max=12, lane_h=0.78, level=0.27,
           marks=[(3, "轮转到 bit1"), (5, "轮转到 bit2")],
           phases=[(1, 12, "改轮转优先级：两路交替授权，$onehot0(grant) 仍成立且 s_eventually grant[1] 通过", "#E8F5EE")])
    ax2.set_title("修复后：轮转优先级，每次只授权一位，bit1 在 2 拍内拿到 grant", fontsize=9.6)
    ax2.set_xlabel("时钟周期（拍）")
    return save(fig, "4.27", "arbiter-fairness-wave", output_dir)


def _traffic_fsm(output_dir: Path | None) -> Path:
    """1.1 状态机：交通灯三个合法状态、非法态 2'b11 与每条 property 落在哪条边。"""
    return save_dot(TRAFFIC_FSM, "4.27", "traffic-fsm-props", output_dir)


def _fifo_ring(output_dir: Path | None) -> Path:
    """1.1 FIFO：16 格指针环上的空、满、回绕三种位置与对应断言。"""
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

    fig, (ax, ax2) = panel_grid(2, width=4.9, height=4.4,
                                gridspec_kw={"width_ratios": [1.12, 1.0]})
    ax.set_xlim(-2.25, 2.35)
    ax.set_ylim(-1.95, 1.95)
    ax.set_aspect("equal")
    ax.axis("off")

    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(th), np.sin(th), color=GREY, lw=1.2, zorder=1)
    for k in range(16):
        ang = np.deg2rad(90 - k * 360 / 16)
        x, y = np.cos(ang), np.sin(ang)
        if k == 5:
            fc, ec = "#FBE3E0", SECONDARY
        elif k in (0, 15):
            fc, ec = "#FFF4E0", ORANGE
        else:
            fc, ec = "white", GREY
        ax.add_patch(Circle((x, y), 0.15, facecolor=fc, edgecolor=ec, lw=1.2, zorder=3))
        ax.text(x, y, str(k), ha="center", va="center", fontsize=8, zorder=4, color="#222222")

    ang5 = np.deg2rad(90 - 5 * 360 / 16)
    x5, y5 = np.cos(ang5), np.sin(ang5)
    # rd_ptr = 5（蓝点，空时 wr_ptr 与它重合，用绿圈表示）
    ax.plot([0.78 * x5], [0.78 * y5], "o", color=PRIMARY, ms=7, zorder=5)
    ax.plot([0.78 * x5], [0.78 * y5], "o", mfc="none", mec=GREEN, ms=12, mew=1.8, zorder=5)
    # 满时 wr_ptr = 21，低 4 位同指 5，最高位相反（红点在外圈）
    ax.plot([1.23 * x5], [1.23 * y5], "o", color=SECONDARY, ms=7, zorder=5)

    ax.text(-0.05, 0.52, "空：wr_ptr = rd_ptr", ha="center", fontsize=7.8, color=GREEN)
    ax.annotate("", xy=(0.78 * x5 - 0.06, 0.78 * y5 + 0.08), xytext=(0.3, 0.4),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax.text(-0.15, -0.62, "rd_ptr = 5", ha="center", fontsize=7.8, color=PRIMARY)
    ax.annotate("", xy=(0.78 * x5 - 0.06, 0.78 * y5 - 0.04), xytext=(0.3, -0.5),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ang0 = np.deg2rad(90)
    ang15 = np.deg2rad(90 - 15 * 360 / 16)
    p0 = (1.38 * np.cos(ang0), 1.38 * np.sin(ang0))
    p15 = (1.38 * np.cos(ang15), 1.38 * np.sin(ang15))
    ax.add_patch(FancyArrowPatch(p15, p0, arrowstyle="-|>", mutation_scale=11,
                                 color=ORANGE, lw=1.6, connectionstyle="arc3,rad=0.55"))
    ax.text(0.35, 1.72, "回绕：15 -> 0", fontsize=8.2, color=ORANGE, ha="center")
    ax.plot([-2.1], [-1.08], "o", color=SECONDARY, ms=6)
    ax.text(-1.9, -1.08, "满：wr_ptr = 21（gray 11111）", fontsize=7.6, color=SECONDARY,
            ha="left", va="center")
    ax.text(-1.9, -1.45, "低 4 位同指 5 号格，最高位相反", fontsize=7.5, color="#333333",
            ha="left", va="center")
    ax.text(-2.1, -1.82, "depth=16；指针 5 位，最高位区分空/满", fontsize=7.4,
            color="#555555", ha="left", va="center")
    ax.set_title("16 格指针环：空、满、回绕落在哪里", fontsize=9.8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(0.15, 9.72, "五条断言各查什么", fontsize=9.8, fontweight="bold", color="#333333", va="top")
    rows = [
        ("a_empty", "rd_ptr_gray == wr_ptr_sync\n两指针完全相等就是空", GREEN, "#E8F5EE"),
        ("a_full", "wr_ptr_gray == {~rd[4:3], rd[2:0]}\n差 DEPTH=16，格雷码最高两位取反", SECONDARY, "#FBE3E0"),
        ("a_ptr_wrap", "(wr_ptr == 15 && wr_en && !full)\n|=> (wr_ptr == 0)  写完第 16 格回 0", ORANGE, "#FFF4E0"),
        ("a_no_overflow", "full |-> !wr_en\n满时不许再写，否则覆盖未读数据", PRIMARY, "#EAF2F8"),
        ("a_no_underflow", "empty |-> !rd_en || rd_data == 0\n空时不许再读，否则读出无效值", PRIMARY, "#EAF2F8"),
    ]
    y = 8.35
    for name, desc, ec, fc in rows:
        ax2.add_patch(Rectangle((0.15, y - 1.25), 9.7, 1.3, facecolor=fc, edgecolor=ec, lw=1.0))
        ax2.text(0.38, y - 0.10, name, fontsize=8.8, fontweight="bold", color=ec, va="top")
        ax2.text(0.38, y - 0.48, desc, fontsize=7.7, color="#333333", va="top", linespacing=1.35)
        y -= 1.68
    return save(fig, "4.27", "fifo-pointer-ring", output_dir)


def _axi_valid_timing(output_dir: Path | None) -> Path:
    """1.2 AXI：VALID 等 READY 时保持、wlast 落在 ##[1:awlen+1] 窗口内，以及撤销违例。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.8, height=3.1)

    rows1 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1},
        {"name": "awvalid", "kind": "levels", "levels": [(0, 1, 0), (1, 3, 1), (3, 8, 0)]},
        {"name": "awready", "kind": "levels", "levels": [(0, 2, 0), (2, 3, 1), (3, 8, 0)]},
        {"name": "wvalid", "kind": "levels", "levels": [(0, 3, 0), (3, 7, 1), (7, 8, 0)]},
        {"name": "wready", "kind": "levels", "levels": [(0, 3, 0), (3, 7, 1), (7, 8, 0)]},
        {"name": "wlast", "kind": "levels", "levels": [(0, 6, 0), (6, 7, 1), (7, 8, 0)], "color": GREEN},
    ]
    timing(ax1, rows1, t_max=8, lane_h=0.8, level=0.27,
           marks=[(2.5, "AW 握手"), (6.5, "wlast")],
           phases=[(3, 7, "wlast 必须落在 ##[1:awlen+1] = ##[1:4] 窗口内", "#E8F5EE")])
    ax1.set_title("合规：!awready 时 awvalid 保持到握手；awlen=3 时第 4 拍出现 wlast（a_awvalid_stable、a_wlen）",
                  fontsize=9.4)
    ax1.set_xlabel("时钟周期（拍）")

    rows2 = [
        {"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 1},
        {"name": "awvalid", "kind": "levels", "levels": [(0, 1, 0), (1, 2, 1), (2, 8, 0)], "color": SECONDARY},
        {"name": "awready", "kind": "levels", "levels": [(0, 3, 0), (3, 4, 1), (4, 8, 0)]},
        {"name": "wvalid", "kind": "levels", "levels": [(0, 1, 0), (1, 4, 1), (4, 5, 0), (5, 6, 1), (6, 8, 0)],
         "color": SECONDARY},
        {"name": "wready", "kind": "levels", "levels": [(0, 1, 0), (1, 6, 1), (6, 8, 0)]},
        {"name": "wlast", "kind": "levels", "levels": [(0, 8, 0)], "color": GREEN},
    ]
    timing(ax2, rows2, t_max=8, lane_h=0.8, level=0.27,
           marks=[(2, "awvalid 提前撤销"), (4, "wvalid 中途撤销")],
           phases=[(1, 6, "a_awvalid_stable / a_wvalid_stable 反例，且 wlast 始终没来", "#FBE3E0")])
    ax2.set_title("违规：awready 未到就撤销 awvalid，突发中途撤销 wvalid，且 wlast 从未出现",
                  fontsize=9.4)
    ax2.set_xlabel("时钟周期（拍）")
    return save(fig, "4.27", "axi-valid-stability", output_dir)


def _pcie_credit(output_dir: Path | None) -> Path:
    """1.2 PCIe 流控：credit 随 TLP 消耗阶梯下降，fc_update 上跳，credit < tlp_length 违规。"""
    fig, (ax,) = panel_grid(1, width=8.2, height=4.0)
    xs = [0, 1, 3, 5, 6, 7, 9, 10]
    ys = [512, 384, 128, 128, 640, 384, 256, 256]
    ax.step(xs, ys, where="post", color=PRIMARY, lw=1.8,
            label="fc_credit：发送 TLP 扣减，fc_update 补充")
    ax.plot([1, 3, 7, 9], [384, 128, 384, 256], "v", color=SECONDARY, ms=7,
            label="发送 TLP（扣减 tlp_length）")
    ax.plot([6], [640], "^", color=GREEN, ms=9, label="fc_update（补充 credit）")
    ax.plot([5], [128], "X", color="#B22222", ms=11, label="违规点：credit < tlp_length")
    ax.axhline(0, color=GREY, ls="--", lw=1.0)
    ax.text(0.15, 22, "0 下限：a_credit_nonneg", fontsize=8.2, color="#555555")

    for tx, ty, lab in ((1.08, 415, "TLP 128 DW"), (3.08, 165, "TLP 256 DW"),
                        (7.08, 415, "TLP 256 DW"), (9.08, 290, "TLP 128 DW")):
        ax.text(tx, ty, lab, fontsize=8.2, color=SECONDARY)
    ax.annotate("t=5 违规：credit=128 < tlp_length=256\n（a_credit 反例）",
                xy=(4.98, 118), xytext=(4.3, 78), fontsize=8.2, color="#B22222", va="top",
                arrowprops=dict(arrowstyle="->", color="#B22222", lw=1.0))
    ax.text(5.95, 740, "fc_update 到达：128 -> 640 DW\n（a_credit_inc：$past <= 当前，单调不降）",
            fontsize=8.2, color=GREEN)

    ax.set_xlim(0, 10.6)
    ax.set_ylim(-60, 1000)
    ax.set_xlabel("时间（拍）")
    ax.set_ylabel("流控信用 fc_credit（DW）")
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("PCIe 流控：credit 随 TLP 消耗下降、随 fc_update 上跳，不足时发 TLP 即违规", fontsize=9.8)
    return save(fig, "4.27", "pcie-credit-curve", output_dir)


def _alu_bits(output_dir: Path | None) -> Path:
    """1.3 ALU：32 位加法器进位链、overflow 只看最高三位、zero 看全部 32 位。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig = plt.figure(figsize=(10.4, 4.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.18], width_ratios=[1.35, 1.0],
                          hspace=0.38, wspace=0.12)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # 上：32 位加法器位切片（只画 31、30、1、0，中间用省略号）
    ax1.set_xlim(0, 11.6)
    ax1.set_ylim(0.7, 5.2)
    ax1.axis("off")
    cols = [(1.35, "31"), (2.95, "30"), (4.55, "..."), (6.15, "1"), (7.75, "0")]
    for xc, lab in cols:
        if lab == "...":
            ax1.text(xc, 3.05, "...", ha="center", va="center", fontsize=12, color="#555555")
            continue
        hl = lab == "31"
        fc, ec = ("#FFF4E0", ORANGE) if hl else ("#EAF2F8", PRIMARY)
        ax1.add_patch(Rectangle((xc - 0.5, 2.5), 1.0, 1.1, facecolor=fc, edgecolor=ec, lw=1.4))
        ax1.text(xc, 3.05, "FA", ha="center", va="center", fontsize=8.5, color=ec, fontweight="bold")
        ax1.text(xc, 2.68, "bit " + lab, ha="center", va="center", fontsize=7.5, color="#333333")
        ax1.text(xc - 0.27, 4.22, "a[" + lab + "]", ha="center", va="bottom", fontsize=8, color="#333333")
        ax1.text(xc + 0.27, 4.22, "b[" + lab + "]", ha="center", va="bottom", fontsize=8, color="#333333")
        ax1.add_patch(FancyArrowPatch((xc - 0.27, 4.18), (xc - 0.27, 3.62), arrowstyle="-|>",
                                      mutation_scale=8, color="#555555", lw=0.9))
        ax1.add_patch(FancyArrowPatch((xc + 0.27, 4.18), (xc + 0.27, 3.62), arrowstyle="-|>",
                                      mutation_scale=8, color="#555555", lw=0.9))
        ax1.add_patch(FancyArrowPatch((xc, 2.48), (xc, 1.98), arrowstyle="-|>",
                                      mutation_scale=8, color="#555555", lw=0.9))
        ax1.text(xc, 1.82, "result[" + lab + "]", ha="center", va="top", fontsize=8, color="#333333")

    # 进位链从右向左（bit0 -> bit31）
    for x0, x1 in ((7.75, 6.65), (6.15, 5.05), (2.95, 2.0)):
        ax1.add_patch(FancyArrowPatch((x0 - 0.55, 3.05), (x1, 3.05), arrowstyle="-|>",
                                      mutation_scale=9, color=SKY, lw=1.3))
    ax1.add_patch(FancyArrowPatch((8.75, 3.05), (8.3, 3.05), arrowstyle="-|>",
                                  mutation_scale=9, color=SKY, lw=1.3))
    ax1.text(9.55, 3.05, "c_in = 0", ha="center", va="center", fontsize=8.2, color=SKY)
    ax1.add_patch(FancyArrowPatch((0.82, 3.05), (0.38, 3.05), arrowstyle="-|>",
                                  mutation_scale=9, color=SKY, lw=1.3))
    ax1.text(0.32, 3.05, "c_out", ha="right", va="center", fontsize=8.2, color=SKY)

    # overflow 只看最高三位
    ax1.plot([0.8, 0.8, 1.9, 1.9], [4.7, 4.88, 4.88, 4.7], color=SECONDARY, lw=1.2)
    ax1.text(2.05, 4.85, "overflow 只看这三位：a[31]、b[31]、result[31]", fontsize=8.4,
             color=SECONDARY, va="center")
    ax1.set_title("32 位加法器：进位从 bit0 一路传到 bit31，溢出只由最高位三位决定", fontsize=9.8)

    # 左下：overflow 真值表
    ax2.axis("off")
    rows = [
        ["a[31]", "b[31]", "result[31]", "overflow", "含义"],
        ["0", "0", "0", "0", "正 + 正 = 正，正常"],
        ["0", "0", "1", "1", "正 + 正 = 负，溢出"],
        ["1", "1", "1", "0", "负 + 负 = 负，正常"],
        ["1", "1", "0", "1", "负 + 负 = 正，溢出"],
        ["0", "1", "x", "0", "异号相加，不会溢出"],
        ["1", "0", "x", "0", "异号相加，不会溢出"],
    ]
    table = ax2.table(cellText=rows, cellLoc="center", loc="center",
                      colWidths=[0.11, 0.11, 0.16, 0.16, 0.46])
    table.auto_set_font_size(False)
    table.set_fontsize(8.2)
    table.scale(1.0, 1.42)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor("#EAF2F8")
            cell.set_text_props(fontweight="bold", color=PRIMARY)
        elif r in (2, 4):
            cell.set_facecolor("#FBE3E0")
        else:
            cell.set_facecolor("white")
    ax2.set_title("a_overflow：a[31]==b[31] 且 result[31]!=a[31] 时溢出", fontsize=9.4)

    # 右下：zero 检测
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=8.4):
        ax3.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                                     facecolor=fc, edgecolor=ec, lw=1.3))
        ax3.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                 color="#222222", linespacing=1.4)

    box(0.15, 7.5, 2.5, 1.3, "result[31:0]\n32 位结果总线", "#EAF2F8", PRIMARY)
    box(3.65, 7.5, 2.5, 1.3, "32 输入或门\n任一位为 1 就输出 1", "#FFF4E0", ORANGE)
    box(7.15, 7.5, 1.7, 1.3, "取反", "#E8F5EE", GREEN)
    for x0, x1 in ((2.65, 3.65), (6.15, 7.15)):
        ax3.add_patch(FancyArrowPatch((x0 + 0.05, 8.15), (x1 - 0.05, 8.15), arrowstyle="-|>",
                                      mutation_scale=10, color="#333333", lw=1.3))
    ax3.add_patch(FancyArrowPatch((8.85, 8.15), (9.6, 8.15), arrowstyle="-|>",
                                  mutation_scale=10, color=GREEN, lw=1.4))
    ax3.text(9.72, 8.15, "zero", ha="left", va="center", fontsize=9.5, color=GREEN, fontweight="bold")

    ax3.text(0.2, 6.3, "result = 32'b0  ->  或门输出 0  ->  取反  ->  zero = 1", fontsize=8.4,
             color="#333333", va="center")
    ax3.text(0.2, 5.15, "任一位为 1      ->  或门输出 1  ->  取反  ->  zero = 0", fontsize=8.4,
             color="#333333", va="center")
    ax3.text(0.2, 4.0, "a_zero：(result == 0) == zero", fontsize=8.8, color=PRIMARY,
             fontweight="bold", va="center")
    ax3.text(0.2, 3.2, "overflow 与 zero 是两条独立性质：\n一位管符号，一位管全零。", fontsize=8.0,
             color="#555555", linespacing=1.4, va="top")
    ax3.set_title("a_zero：32 位全 0 时 zero 必须为 1", fontsize=9.4)
    return save_svg(fig, "4.27", "alu-adder-bits", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(APP_MAP, "4.27", "formal-app-map", output_dir),
        _property_table(output_dir),
        _arbiter_wave(output_dir),
        _traffic_fsm(output_dir),
        _fifo_ring(output_dir),
        _axi_valid_timing(output_dir),
        _pcie_credit(output_dir),
        _alu_bits(output_dir),
    ]
