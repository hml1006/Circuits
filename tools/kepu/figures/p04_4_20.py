"""4.20 UVM TLM 与序列：TLM 连接拓扑与 sequence 握手流水。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.20"]

TLM_DOT = r"""
digraph tlm {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=11];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  seq [label="sequence\n造 item（树外）", style="rounded,dashed", fillcolor="#FFF9E8", color="#B8860B"];
  sqr [label="sequencer\n仲裁队列"];
  drv [label="driver\nitem → 引脚"];
  dut [label="DUT", style="rounded,filled,dashed", fillcolor="#F2F2F2", color="#777777"];
  mon [label="monitor\n引脚 → item", fillcolor="#DCEBF7"];
  sb  [label="scoreboard\n参考模型 + 比对", fillcolor="#E8F5EE", color="#009E73"];
  cov [label="coverage\n订阅事务", fillcolor="#F5E6F0", color="#CC79A7"];

  seq -> sqr [label="start_item / finish_item", style=dashed];
  sqr -> drv [label="seq_item_port → export"];
  drv -> dut [label="按时钟拉信号"];
  dut -> mon [label="采样"];
  mon -> sb [label="analysis_port\n一对一也可广播"];
  mon -> cov [label="analysis_port", style=dashed];
}
"""


def _topology(output_dir: Path | None) -> Path:
    return save_dot(TLM_DOT, "4.20", "tlm-topology", output_dir)


def _handshake(output_dir: Path | None) -> Path:
    """sequence / sequencer / driver 三条泳道的握手流水。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10.2, 4.0))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    lanes = [
        (3.05, "sequence", "#FFF9E8", "#B8860B"),
        (1.95, "sequencer", "#EAF2F8", PRIMARY),
        (0.85, "driver", "#E8F5EE", ACCENT),
    ]
    for y, name, fc, ec in lanes:
        ax.add_patch(
            FancyBboxPatch(
                (0.05, y - 0.28), 10.2, 0.6,
                boxstyle="round,pad=0.01", facecolor=fc, edgecolor=ec,
                linewidth=0.9, alpha=0.35,
            )
        )
        ax.text(0.18, y, name, ha="left", va="center", fontsize=10,
                fontweight="bold", color=ec)

    def box(x, y, w, text, fc, ec, fs=7.8):
        ax.add_patch(
            FancyBboxPatch(
                (x, y - 0.22), w, 0.44,
                boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec,
                linewidth=1.2,
            )
        )
        ax.text(x + w / 2, y, text, ha="center", va="center", fontsize=fs)

    # sequence 泳道
    box(1.05, 3.05, 1.35, "create item\n填地址/长度", "#FFFFFF", "#B8860B")
    box(2.75, 3.05, 1.25, "start_item\n挂到 sequencer", "#FFFFFF", "#B8860B")
    box(4.35, 3.05, 1.55, "randomize() with\n场景约束", "#FFFFFF", "#B8860B")
    box(6.25, 3.05, 1.6, "finish_item\n阻塞等 item_done", "#FFFFFF", "#B8860B")
    box(8.25, 3.05, 1.75, "下一条 item\n（循环 burst）", "#FFFFFF", "#B8860B")

    # sequencer 泳道
    box(2.55, 1.95, 1.55, "入仲裁队列\n多 sequence 排队", "#FFFFFF", PRIMARY)
    box(4.45, 1.95, 1.85, "仲裁选一条\nFIFO / 优先级 / 权重", "#EAF2F8", PRIMARY)
    box(6.65, 1.95, 1.6, "转成 seq_item\n交给 driver", "#FFFFFF", PRIMARY)

    # driver 泳道
    box(5.95, 0.85, 1.35, "get_next_item\n取到 item", "#FFFFFF", ACCENT)
    box(7.65, 0.85, 1.55, "按协议拉信号\n等握手完成", "#FFFFFF", ACCENT)
    box(9.35, 0.85, 0.9, "item_done", "#E8F5EE", ACCENT)

    def arrow(x0, y0, x1, y1, color="#333333", style="-|>", dashed=False):
        ax.add_patch(
            FancyArrowPatch(
                (x0, y0), (x1, y1), arrowstyle=style, mutation_scale=10,
                color=color, linewidth=1.2,
                linestyle="dashed" if dashed else "solid",
            )
        )

    arrow(2.42, 3.05, 2.72, 3.05)
    arrow(4.0, 3.05, 4.32, 3.05)
    arrow(5.9, 3.05, 6.22, 3.05)
    arrow(7.85, 3.0, 8.22, 3.0)

    arrow(3.33, 2.82, 3.33, 2.20, dashed=True, color="#B8860B")
    arrow(5.38, 2.82, 5.38, 2.20, dashed=True, color="#B8860B")
    arrow(7.05, 3.02, 7.05, 2.20, dashed=True, color="#B8860B")

    arrow(4.1, 1.95, 4.42, 1.95)
    arrow(6.3, 1.95, 6.62, 1.95)
    arrow(7.45, 1.72, 6.63, 1.10, color=PRIMARY)
    arrow(7.3, 0.85, 7.62, 0.85, color=ACCENT)
    arrow(9.2, 0.85, 9.32, 0.85, color=ACCENT)
    arrow(9.8, 1.10, 8.7, 2.78, color=ACCENT, dashed=True)

    ax.text(8.95, 3.62, "item_done 之前，finish_item 不会返回",
            ha="center", va="center", fontsize=8.3, color=SECONDARY)
    ax.text(0.18, 3.98, "一条 burst 写 sequence 的握手流水（4 拍）",
            ha="left", va="center", fontsize=11, fontweight="bold", color="#333333")
    ax.text(5.2, 0.22, "item 是数据，sequencer 只排队转发，真正改变引脚的是 driver",
            ha="center", va="center", fontsize=8.3, color=OKABE_ITO["grey"])

    return save_svg(fig, "4.20", "sequence-handshake", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.20）：端口对照、FIFO、sequence、仲裁与算例
# ---------------------------------------------------------------------------

from primitives import GREEN, GREY, ORANGE, SKY, panel_grid, plt_rect, save, timing


def _box(ax, x, y, w, h, text, fc="#FFFFFF", ec=PRIMARY, fs=8.2, lw=1.2):
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        )
    )
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                color="#222222", linespacing=1.4)


def _arrow(ax, x0, y0, x1, y1, color="#333333", ls="-", lw=1.2):
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                        color=color, linewidth=lw, linestyle=ls)
    )


def _tlm_ports(output_dir: Path | None) -> Path:
    """四种 TLM 端口的对照：调用方向、是否缓冲、是否阻塞、是否一对多。"""
    fig, axes = panel_grid(4, ncols=2, width=4.8, height=2.7)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("(a) port 调 export 再转 imp：一对一", fontsize=10)
    _box(ax, 0.2, 2.8, 3.0, 1.5, "Driver 的\nseq_item_port\n（发起调用）", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _box(ax, 6.4, 2.8, 3.3, 1.5, "Sequencer 的\nseq_item_export\n转给内部 imp", fc="#E8F5EE", ec=ACCENT, fs=8)
    _arrow(ax, 3.25, 3.55, 6.35, 3.55)
    ax.text(4.8, 3.95, "get_next_item(txn)", ha="center", fontsize=8, color="#333333")
    ax.text(4.8, 3.1, "调用方等返回", ha="center", fontsize=7.6, color=SECONDARY)
    ax.text(5.0, 1.3, "缓冲：无    阻塞：调用方等返回    一对多：否", ha="center", fontsize=8.5, color="#333333")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("(b) analysis_port：一对多广播", fontsize=10)
    _box(ax, 0.2, 2.5, 3.0, 1.8, "Monitor 的\nanalysis_port\n（write 立刻返回）", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _box(ax, 6.3, 3.5, 3.4, 1.1, "Scoreboard 的 imp", fc="#E8F5EE", ec=ACCENT, fs=8)
    _box(ax, 6.3, 2.0, 3.4, 1.1, "Coverage 的 imp", fc="#F5E6F0", ec="#CC79A7", fs=8)
    _arrow(ax, 3.25, 3.55, 6.25, 4.05)
    _arrow(ax, 3.25, 3.25, 6.25, 2.55)
    ax.text(5.0, 1.0, "缓冲：无    阻塞：不阻塞    一对多：是", ha="center", fontsize=8.5, color="#333333")

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("(c) uvm_tlm_fifo：有容量的异步缓冲", fontsize=10)
    _box(ax, 0.2, 2.6, 2.6, 1.5, "Producer\nput(txn)", fc="#EAF2F8", ec=PRIMARY, fs=8)
    for k in range(8):
        fc = "#DCEBF7" if k < 5 else "#FFFFFF"
        ax.add_patch(plt_rect(3.3 + k * 0.42, 2.9, 0.36, 0.9, facecolor=fc, edgecolor=PRIMARY, lw=0.9))
    ax.text(4.98, 4.05, "队列（深度 16，已占 5）", ha="center", fontsize=8)
    _box(ax, 7.2, 2.6, 2.6, 1.5, "Consumer\nget(txn)", fc="#E8F5EE", ec=ACCENT, fs=8)
    _arrow(ax, 2.85, 3.35, 3.25, 3.35)
    _arrow(ax, 6.72, 3.35, 7.15, 3.35)
    ax.text(5.0, 1.55, "满 16 时 put 阻塞；空 0 时 get 阻塞", ha="center", fontsize=8.5, color="#333333")
    ax.text(5.0, 1.0, "缓冲：有    阻塞：put/get 都可能等    一对多：否", ha="center", fontsize=8.5, color="#333333")

    ax = axes[3]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("(d) uvm_tlm_analysis_fifo：写端不阻塞", fontsize=10)
    _box(ax, 0.2, 2.6, 3.0, 1.5, "Monitor 的\nanalysis_port\nwrite(txn)", fc="#EAF2F8", ec=PRIMARY, fs=8)
    _box(ax, 3.8, 2.6, 2.5, 1.5, "analysis_fifo\n默认无界", fc="#FFF4E0", ec=ORANGE, fs=8)
    _box(ax, 7.0, 2.6, 2.8, 1.5, "Scoreboard\nget(txn)", fc="#E8F5EE", ec=ACCENT, fs=8)
    _arrow(ax, 3.25, 3.35, 3.75, 3.35)
    _arrow(ax, 6.35, 3.35, 6.95, 3.35)
    ax.text(5.0, 1.55, "write 立即返回，不等接收端；接收慢也先排队", ha="center", fontsize=8.5, color="#333333")
    ax.text(5.0, 1.0, "缓冲：有    阻塞：写端不等    一对多：靠 analysis_port 分发", ha="center", fontsize=8.5, color="#333333")

    fig.suptitle("四种 TLM 端口：看方向、看是否缓冲、看会不会阻塞", fontsize=11)
    return save(fig, "4.20", "tlm-ports", output_dir)


def _tlm_fifo(output_dir: Path | None) -> Path:
    """深度 16 的 uvm_tlm_fifo 在空 / 满 / 半满时的行为，与 analysis_fifo 对比。"""
    fig, (ax, ax2) = panel_grid(2, width=5.0, height=3.4, width_ratios=[1.35, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("uvm_tlm_fifo：深度 16 的队列侧视图", fontsize=10)
    ax.text(1.35, 5.45, "写端 put(txn)", ha="left", fontsize=8.5, color=PRIMARY)
    ax.text(9.35, 5.45, "读端 get(txn)", ha="right", fontsize=8.5, color=ACCENT)
    rows = [
        (4.0, 0, "空 0/16：get() 阻塞，等写端 put()", GREY),
        (2.3, 16, "满 16/16：put() 阻塞，等读端 get()", SECONDARY),
        (0.6, 5, "占 5/16：put 和 get 都不阻塞", GREEN),
    ]
    for y, filled, note, color in rows:
        for k in range(16):
            ok = k < filled
            ax.add_patch(
                plt_rect(
                    1.35 + k * 0.5, y, 0.42, 0.62,
                    facecolor=color if ok else "#FFFFFF",
                    edgecolor=color if ok else GREY,
                    lw=0.9, alpha=0.55 if ok else 1.0,
                )
            )
        ax.text(1.35, y + 0.78, note, ha="left", fontsize=8.5, color=color)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.set_title("tlm_fifo 与 analysis_fifo 怎么选", fontsize=10)
    _box(ax2, 0.15, 3.45, 9.7, 2.2,
         "uvm_tlm_fifo\n容量可配（本例 16）\nput 满时阻塞，get 空时阻塞\n组件间缓冲，自带反压",
         fc="#EAF2F8", ec=PRIMARY, fs=8.5)
    _box(ax2, 0.15, 0.55, 9.7, 2.4,
         "uvm_tlm_analysis_fifo\nanalysis_port.write() 不阻塞，立刻返回\n默认无界（size=0），接收慢也不丢事务\n人为设了容量且已满时，这次写入失败（事务被丢）",
         fc="#FFF4E0", ec=ORANGE, fs=8.5)
    return save(fig, "4.20", "tlm-fifo", output_dir)


def _seq_item(output_dir: Path | None) -> Path:
    """mem_transaction 的字段、C1 如何把地址裁到字对齐，以及读写 / Burst 的采样分布。"""
    fig, axes = panel_grid(3, width=3.7, height=3.3)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("(a) 一个事务的四个字段", fontsize=10)
    fields = [
        ("addr", "rand bit [31:0]", "32 位地址，受 C1 管", PRIMARY),
        ("data", "rand bit [31:0]", "32 位数据", SKY),
        ("is_write", "rand bit", "1 写 / 0 读，受 C2 管", ORANGE),
        ("burst_type", "rand bit [1:0]", "0 FIXED / 1 INCR / 2 WRAP", GREEN),
    ]
    for i, (name, typ, note, color) in enumerate(fields):
        y = 4.55 - i * 1.15
        ax.add_patch(plt_rect(0.3, y, 2.6, 0.72, facecolor=color, alpha=0.28, edgecolor=color, lw=1.0))
        ax.text(1.6, y + 0.36, name, ha="center", va="center", fontsize=8.5, color="#222222")
        ax.text(3.1, y + 0.5, typ, ha="left", va="center", fontsize=7.8, color="#333333")
        ax.text(3.1, y + 0.14, note, ha="left", va="center", fontsize=7.4, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("(b) 约束 C1：地址字对齐", fontsize=10)
    ax.text(0.35, 4.7, "地址 0x1000 起连续 16 个字节地址的低 4 位", ha="left", fontsize=8.2)
    for k in range(16):
        ok = k % 4 == 0
        ax.add_patch(
            plt_rect(0.35 + k * 0.59, 3.3, 0.52, 0.78,
                     facecolor="#E8F5EE" if ok else "#F2F2F2",
                     edgecolor=GREEN if ok else GREY, lw=1.0)
        )
        ax.text(0.35 + k * 0.59 + 0.26, 3.69, "%X" % k, ha="center", va="center",
                fontsize=7.8, color=GREEN if ok else "#777777")
    ax.text(5.0, 2.75, "绿格 = 可采样（addr[1:0] == 0），灰格被 C1 排除", ha="center", fontsize=8.2, color="#333333")
    ax.text(5.0, 1.85, "64 KB 内共 65536 个字节地址", ha="center", fontsize=8.5, color="#333333")
    ax.text(5.0, 1.15, "字对齐后只剩 16384 个（去掉 3/4）", ha="center", fontsize=8.5, color=GREEN)

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("(c) 约束 C2 / C3：按权重采样", fontsize=10)
    ax.text(0.2, 5.05, "is_write：dist {1 := 60, 0 := 40}", ha="left", fontsize=8)
    ax.add_patch(plt_rect(0.2, 4.1, 9.4 * 0.6, 0.68, facecolor=ORANGE, alpha=0.45, edgecolor=ORANGE, lw=1.0))
    ax.add_patch(plt_rect(0.2 + 9.4 * 0.6, 4.1, 9.4 * 0.4, 0.68, facecolor=SKY, alpha=0.45, edgecolor=SKY, lw=1.0))
    ax.text(0.2 + 9.4 * 0.3, 4.44, "写 60%", ha="center", va="center", fontsize=8)
    ax.text(0.2 + 9.4 * 0.8, 4.44, "读 40%", ha="center", va="center", fontsize=8)
    ax.text(0.2, 3.25, "burst_type：inside {[0:2]}，三种等概率", ha="left", fontsize=8)
    for k, lab in enumerate(["FIXED", "INCR", "WRAP"]):
        ax.add_patch(
            plt_rect(0.2 + k * 9.4 / 3, 2.3, 9.4 / 3, 0.68, facecolor=PRIMARY, alpha=0.25, edgecolor=PRIMARY, lw=1.0)
        )
        ax.text(0.2 + (k + 0.5) * 9.4 / 3, 2.64, lab + " 33%", ha="center", va="center", fontsize=7.8)
    ax.text(5.0, 1.15, "权重只决定比例，归一化后就是采样概率", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "4.20", "seq-item", output_dir)


def _burst_sequence(output_dir: Path | None) -> Path:
    """burst_write_sequence：base_addr=0x1000、burst_len=4 时循环造出的 4 个 item。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=2.9)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.set_title("burst_write_sequence：base_addr=0x1000，burst_len=4", fontsize=10.5)
    addrs = [0x1000, 0x1004, 0x1008, 0x100C]
    for i in range(4):
        x = 0.25 + i * 2.45
        _box(
            ax, x, 2.4, 2.1, 1.9,
            "item i=%d\naddr = 0x%04X\ndata = 0x%08X\nis_write = 1" % (i, addrs[i], i * 0x11111111),
            fc="#FFF9E8", ec="#B8860B", fs=8,
        )
        if i < 3:
            _arrow(ax, x + 2.13, 3.35, x + 2.42, 3.35, color="#B8860B")
    ax.text(5.0, 1.5, r"for i in 0 .. burst_len-1：start_item $\to$ randomize() with $\to$ finish_item",
            ha="center", fontsize=8.5, color="#333333")
    ax.text(5.0, 0.7, "addr = base_addr + i*4；data = i*0x1111_1111；is_write = 1；finish_item 等 item_done 才返回",
            ha="center", fontsize=8.3, color="#555555")
    return save(fig, "4.20", "burst-sequence", output_dir)


def _sequencer_arbiter(output_dir: Path | None) -> Path:
    """uvm_sequencer 内部：两条 sequence 请求排队、仲裁选一条、经 seq_item_port 交 driver。"""
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(10.0, 4.3))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("uvm_sequencer 内部：排队、仲裁、交给 driver", fontsize=11)

    _box(ax, 0.15, 4.55, 1.85, 1.05, "Sequence1\n优先级 100", fc="#FFF9E8", ec="#B8860B", fs=8.2)
    _box(ax, 0.15, 2.95, 1.85, 1.05, "Sequence2\n优先级默认", fc="#FFF9E8", ec="#B8860B", fs=8.2)
    _box(ax, 2.55, 2.5, 2.3, 3.55,
         "仲裁器\n\nSEQ_ARB_FIFO\nSEQ_ARB_STRICT\nSEQ_ARB_WEIGHTED\n\n同一时刻只放行\n一条 item",
         fc="#EAF2F8", ec=PRIMARY, fs=8.0)
    _box(ax, 5.2, 3.05, 1.8, 2.25, "", fc="#FFFFFF", ec=PRIMARY)
    ax.text(6.1, 5.48, "仲裁队列", ha="center", fontsize=8.5, color=PRIMARY)
    for k, lab in enumerate(["item A", "item B", "item C"]):
        ax.add_patch(plt_rect(5.38, 4.49 - k * 0.62, 1.44, 0.5, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=0.9))
        ax.text(6.1, 4.74 - k * 0.62, lab, ha="center", va="center", fontsize=7.8)
    _box(ax, 8.1, 3.35, 1.9, 1.65, "Driver\nget_next_item\n拉波形", fc="#E8F5EE", ec=ACCENT, fs=8.2)
    _arrow(ax, 2.0, 5.05, 2.52, 4.85)
    _arrow(ax, 2.0, 3.5, 2.52, 3.6)
    ax.text(2.27, 5.12, "请求", ha="center", fontsize=7.5, color="#B8860B")
    _arrow(ax, 4.87, 4.15, 5.17, 4.15)
    _arrow(ax, 7.02, 4.15, 8.07, 4.15)
    ax.text(7.55, 4.55, "seq_item_port", ha="center", fontsize=7.2, color="#333333")

    ax.annotate("", xy=(9.95, 2.75), xytext=(8.15, 2.75),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.3))
    ax.plot([8.15, 8.15], [2.75, 3.3], color=SECONDARY, lw=1.0, ls="--")
    ax.plot([9.95, 9.95], [2.75, 3.3], color=SECONDARY, lw=1.0, ls="--")
    ax.text(8.85, 2.1, "get_next_item 到 item_done 之间\nsequencer 锁住，不放行下一条", ha="center", fontsize=8.0, color=SECONDARY)
    ax.text(5.1, 1.35, "1) 两条 sequence 的 start_item 请求先入队   2) 仲裁器按 FIFO / STRICT / WEIGHTED 选一条",
            ha="center", fontsize=8.3, color="#333333")
    ax.text(5.1, 0.6, "3) driver 用 get_next_item 取走并拉波形   4) item_done 返回后 sequencer 才放行下一条",
            ha="center", fontsize=8.3, color="#333333")
    return save(fig, "4.20", "sequencer-arbiter", output_dir)


def _crt_feasible(output_dir: Path | None) -> Path:
    """约束把定义域 D 筛成可行解 S；右侧是 dist 权重归一化成采样概率。"""
    from matplotlib.patches import Polygon

    fig, (ax, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.25, 1.0])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("约束把定义域 D 筛成可行解 S", fontsize=10)
    ax.add_patch(
        Polygon([(0.8, 5.6), (9.2, 5.6), (6.6, 1.5), (3.4, 1.5)], closed=True,
                facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0, alpha=0.55)
    )
    _box(ax, 0.8, 5.75, 8.4, 0.95, "定义域 D：addr x data x is_write x burst_type", fc="#FFFFFF", ec=PRIMARY, fs=8.2)
    filters = [
        (4.55, 1.4, 7.2, "C1：addr 在 64 KB 内且字对齐（16384 个地址）"),
        (3.55, 1.8, 6.4, "C2：is_write dist {1 := 60, 0 := 40}"),
        (2.55, 2.2, 5.6, "C3：burst_type inside {[0:2]}"),
    ]
    for y, x, w, txt in filters:
        _box(ax, x, y, w, 0.62, txt, fc="#FFF4E0", ec=ORANGE, fs=8.0)
    _arrow(ax, 5.0, 2.45, 5.0, 1.3, color=GREEN)
    _box(ax, 3.4, 0.35, 3.2, 0.85, "可行解 S\n= D 与 C1、C2、C3 的交集", fc="#E8F5EE", ec=GREEN, fs=8.0)

    names = ["NORMAL", "STRESS", "BOUNDARY"]
    weights = [50, 30, 20]
    probs = [w / sum(weights) for w in weights]
    colors = [PRIMARY, SECONDARY, ACCENT]
    bars = ax2.bar(names, weights, color=colors, alpha=0.5, edgecolor=colors, width=0.55, lw=1.2)
    for bar, w, p in zip(bars, weights, probs):
        ax2.text(bar.get_x() + bar.get_width() / 2, w + 1.5, "w=%d\nP=%.2f" % (w, p), ha="center", fontsize=8.5)
    ax2.set_ylim(0, 68)
    ax2.set_ylabel("权重 $w_i$（总和 100）")
    ax2.set_title("dist 权重归一化成采样概率", fontsize=10)
    ax2.grid(True, axis="y", ls="--")
    ax2.text(0.5, 0.88, r"$P(x=v_i)=w_i/\sum_j w_j$", transform=ax2.transAxes, ha="center", fontsize=9.5, color="#333333")
    return save(fig, "4.20", "crt-feasible", output_dir)


def _arbiter_modes(output_dir: Path | None) -> Path:
    """三种仲裁模式下 grant 顺序对比，标出 STRICT 模式下低优先级被饿死的区间。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.set_title("两条 sequence 同时请求：三种仲裁模式的授权顺序", fontsize=10.5)
    modes = [
        (5.6, "SEQ_ARB_FIFO", "先来先服务", ["H1", "L1", "H2", "L2", "H3", "H4"]),
        (3.8, "SEQ_ARB_STRICT", "严格优先级", ["H1", "H2", "H3", "H4", "H5", "H6"]),
        (1.9, "SEQ_ARB_WEIGHTED", "加权轮询 H:L = 2:1", ["H1", "H2", "L1", "H3", "H4", "L2"]),
    ]
    for y, name, desc, seq in modes:
        ax.text(0.1, y + 0.12, name, ha="left", va="center", fontsize=8.8, color="#333333")
        ax.text(0.1, y - 0.25, desc, ha="left", va="center", fontsize=7.5, color="#777777")
        for k, lab in enumerate(seq):
            x = 3.3 + k * 0.95
            high = lab.startswith("H")
            color = PRIMARY if high else ORANGE
            ax.add_patch(
                plt_rect(x, y - 0.32, 0.85, 0.64,
                         facecolor="#EAF2F8" if high else "#FFF4E0", edgecolor=color, lw=1.1)
            )
            ax.text(x + 0.425, y, lab, ha="center", va="center", fontsize=8.2, color=color)
    ax.annotate("", xy=(9.05, 3.15), xytext=(3.3, 3.15),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(6.2, 2.7, "L1、L2 全程没被授权：只要 H 一直有请求，低优先级被饿死",
            ha="center", fontsize=8.2, color=SECONDARY)
    ax.add_patch(plt_rect(3.3, 6.55, 0.4, 0.32, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax.text(3.8, 6.71, "H：高优先级 sequence（set_priority(100)）", va="center", fontsize=8)
    ax.add_patch(plt_rect(7.0, 6.55, 0.4, 0.32, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax.text(7.5, 6.71, "L：低优先级 sequence", va="center", fontsize=8)
    for k in range(6):
        ax.text(3.3 + k * 0.95 + 0.425, 1.25, str(k + 1), ha="center", fontsize=7.5, color="#777777")
    ax.text(5.0, 0.55, "授权顺序（每格一个 item，时间从左到右）；所有请求都在最左边同一时刻到达",
            ha="center", fontsize=8.3, color="#333333")
    return save(fig, "4.20", "arbiter-modes", output_dir)


def _burst_walk(output_dir: Path | None) -> Path:
    """走一遍：4 拍 burst 写事务穿过 TLM，4 个 item 对应 4 次写握手。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=9.6, height=2.2, gridspec_kw={"height_ratios": [1.0, 1.15]})

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 3.2)
    ax1.axis("off")
    ax1.set_title("造 item（sequence 侧）：base_addr=0x1000，burst_len=4，i=2 时 addr=0x1008", fontsize=10)
    addrs = [0x1000, 0x1004, 0x1008, 0x100C]
    for i in range(4):
        x = 0.25 + i * 2.45
        _box(
            ax1, x, 0.3, 2.1, 2.1,
            "item i=%d\naddr = 0x%04X\ndata = 0x%08X\nis_write = 1" % (i, addrs[i], i * 0x11111111),
            fc="#FFF9E8", ec="#B8860B", fs=8,
        )
        if i < 3:
            _arrow(ax1, x + 2.13, 1.35, x + 2.42, 1.35, color="#B8860B")

    awvalid = [(0, 0.3, 0), (0.3, 1.1, 1), (1.1, 2.3, 0), (2.3, 3.1, 1), (3.1, 4.3, 0),
               (4.3, 5.1, 1), (5.1, 6.3, 0), (6.3, 7.1, 1), (7.1, 8.0, 0)]
    timing(
        ax2,
        [
            {"name": "awvalid", "kind": "levels", "levels": awvalid},
            {"name": "awready", "kind": "levels", "levels": [(0, 8, 1)]},
        ],
        t_max=8.0,
        marks=[(0.7, "0x1000"), (2.7, "0x1004"), (4.7, "0x1008"), (6.7, "0x100C")],
    )
    ax2.set_title("driver 侧：4 次写握手，awaddr 从 0x1000 递增到 0x100C（步长 4）", fontsize=10)
    ax2.set_xlabel("时间（每拍 2 个单位）")
    return save(fig, "4.20", "burst-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _topology(output_dir),
        _handshake(output_dir),
        _tlm_ports(output_dir),
        _tlm_fifo(output_dir),
        _seq_item(output_dir),
        _burst_sequence(output_dir),
        _sequencer_arbiter(output_dir),
        _crt_feasible(output_dir),
        _arbiter_modes(output_dir),
        _burst_walk(output_dir),
    ]
