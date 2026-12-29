"""3.14 存储层次与缓存一致性：MESI 状态机与嗅探/目录两种一致性组织。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.14"]

MESI = r"""
digraph mesi {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.45;
  ranksep=0.6;
  node [shape=circle, style="filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.5, fontsize=13, margin="0.04,0.02"];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7, fontsize=10];

  M [label="M\n已修改", fillcolor="#F5E6F0", color="#CC79A7"];
  E [label="E\n独占", fillcolor="#E8F5EE", color="#009E73"];
  S [label="S\n共享", fillcolor="#EAF2F8", color="#0072B2"];
  I [label="I\n无效", fillcolor="#F2F2F2", color="#999999"];

  I -> E [label="本地读 / 无他核副本"];
  I -> S [label="本地读 / 他核有副本"];
  I -> M [label="本地写 / RFO"];
  E -> M [label="本地写 / 不再通知"];
  E -> S [label="收到 BusRd"];
  E -> I [label="被驱逐"];
  S -> M [label="本地写 / BusUpgrade"];
  S -> I [label="收到 BusRdX"];
  M -> S [label="收到 BusRd / 写回并转发"];
  M -> I [label="收到 BusRdX / 写回"];
}
"""

ORGANIZATION = r"""
digraph coherence_org {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_snoop {
    label="嗅探式：广播到总线，人人自查";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    c0 [label="Core0\nL1/L2"];
    c1 [label="Core1\nL1/L2"];
    c2 [label="Core2\nL1/L2"];
    bus [label="共享总线 / 互连\n广播 Read、Invalidate", fillcolor="#FFF4E0", color="#D55E00"];
    mem0 [label="主存 / 共享 L3", fillcolor="#F2F2F2", color="#777777"];
    c0 -> bus [dir=both];
    c1 -> bus [dir=both];
    c2 -> bus [dir=both];
    bus -> mem0 [dir=both];
  }

  subgraph cluster_dir {
    label="目录式：查目录，只通知持有者";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    d0 [label="Core0\nL1/L2"];
    d1 [label="Core1\nL1/L2"];
    d2 [label="Core2\nL1/L2"];
    dir [label="目录 Directory\n记录每行的持有者与状态", fillcolor="#E8F5EE", color="#009E73"];
    mem1 [label="主存 / 共享 L3", fillcolor="#F2F2F2", color="#777777"];
    d0 -> dir [dir=both, label="查询/应答"];
    d1 -> dir [dir=both];
    d2 -> dir [dir=both];
    dir -> mem1 [dir=both];
  }
}
"""


ATOMIC = r"""
digraph atomic {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_llsc {
    label="ARM / RISC-V：LL/SC 独占监视器";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    ld [label="LDXR / lr\n读并登记 reservation", fillcolor="#FFF4E0", color="#D55E00"];
    mon [label="Exclusive Monitor\n地址 + valid 位", fillcolor="#E8F5EE", color="#009E73"];
    calc [label="ADD\n寄存器内计算"];
    st [label="STXR / sc\n检查登记是否仍有效", fillcolor="#FFF4E0", color="#D55E00"];
    ok [label="成功\n返回 0", fillcolor="#E8F5EE", color="#009E73"];
    bad [label="失败\n返回 1", fillcolor="#F5E6F0", color="#CC79A7"];
    ld -> mon [label="登记"];
    mon -> calc;
    calc -> st;
    st -> ok [label="有效"];
    st -> bad [label="已失效"];
    bad -> ld [style=dashed, label="重读重试"];
  }

  subgraph cluster_x86 {
    label="x86：LOCK 缓存锁";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    lk [label="LOCK CMPXCHG\n锁住目标缓存行", fillcolor="#FFF4E0", color="#D55E00"];
    mesi [label="MESI：行置 M\n阻止其他核写入", fillcolor="#E8F5EE", color="#009E73"];
    done [label="原子完成\n释放缓存行", fillcolor="#E8F5EE", color="#009E73"];
    lk -> mesi -> done;
  }
}
"""

ORDER = r"""
digraph order {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7, fontsize=9];

  subgraph cluster_prod {
    label="生产者核心";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    p1 [label="data = 42\n普通存储"];
    p2 [label="STLR ready = 1\nrelease：之前的访存先可见", fillcolor="#FFF4E0", color="#D55E00"];
    p1 -> p2 [label="不许越过"];
  }

  subgraph cluster_cons {
    label="消费者核心";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    c1 [label="LDAR ready\nacquire：之后的访存不提前", fillcolor="#E8F5EE", color="#009E73"];
    c2 [label="读 data\n保证看到 42"];
    c1 -> c2 [label="不许越过"];
  }

  p2 -> c1 [label="通过缓存一致性可见", style=dashed];
}
"""


# ---------------------------------------------------------------------------
# 第二轮图解整改（3.14）：清单建议图与缺口小节配图
# ---------------------------------------------------------------------------

from common import PRIMARY, SECONDARY, setup_matplotlib  # noqa: E402
from primitives import (  # noqa: E402
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    bitfield,
    heatmap,
    panel_grid,
    plt_rect,
    save,
)


def _box(ax, x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fontsize=9, lw=1.2, color="#222222", ls="-"):
    ax.add_patch(plt_rect(x, y, w, h, facecolor=fc, edgecolor=ec, lw=lw, linestyle=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, color=color, zorder=3)


def _frame(ax, x, y, w, h, label, fc="#F8F8F8", ec=GREY, label_color="#333333", alpha=1.0):
    ax.add_patch(plt_rect(x, y, w, h, facecolor=fc, edgecolor=ec, lw=1.2, alpha=alpha, zorder=1))
    ax.text(x + 0.18, y + h - 0.18, label, ha="left", va="top", fontsize=9, color=label_color, zorder=3)


def _blank(ax, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")


def _mem_pyramid(output_dir: Path | None) -> Path:
    """1.1 存储层次：延迟对数条形图（1/4/15/50/200/百万周期）。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.8, height=3.6)
    levels = [
        "寄存器（几十字节）",
        "L1 缓存（32~64 KB）",
        "L2 缓存（256~512 KB）",
        "L3 缓存（8~64 MB）",
        "主存 DRAM（8~128 GB）",
        "SSD / 磁盘（TB 级）",
    ]
    latency = [1, 4, 15, 50, 200, 1e6]
    labels = ["1 周期", "2~4 周期", "10~15 周期", "30~50 周期", "100~300 周期", "百万~上亿周期"]
    colors = [SKY, PRIMARY, PRIMARY, PRIMARY, SECONDARY, ORANGE]
    y = list(range(len(levels)))
    ax.barh(y, latency, color=colors, alpha=0.85, height=0.62)
    ax.set_xscale("log")
    for i, (v, lab) in enumerate(zip(latency, labels)):
        ax.text(v * 1.5, i, lab, va="center", ha="left", fontsize=9, color="#333333")
    ax.set_yticks(y, levels, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0.7, 1e9)
    ax.set_xlabel("访问延迟（周期，对数刻度）")
    ax.grid(True, axis="x", which="both", ls="--")
    ax.set_title("存储层次金字塔：越往下越慢、越大，延迟跨约 6 个数量级", fontsize=10)
    return save(fig, "3.14", "mem-pyramid", output_dir)


def _cache_line_layout(output_dir: Path | None) -> Path:
    """1.2 缓存行：32 位地址位域 + 32KB/8 路/64B 组相联结构。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.2, height=3.5, width_ratios=[1.55, 1.0])
    bitfield(
        ax1,
        [
            {"name": "Tag", "hi": 31, "lo": 12, "color": PRIMARY},
            {"name": "Index", "hi": 11, "lo": 6, "color": GREEN},
            {"name": "Offset", "hi": 5, "lo": 0, "color": ORANGE},
        ],
        width=32,
        y=0.0,
        h=0.8,
    )
    ax1.set_ylim(-0.95, 1.55)
    ax1.text(10, 1.28, "20 位", ha="center", fontsize=9, color=PRIMARY)
    ax1.text(23, 1.28, "6 位", ha="center", fontsize=9, color=GREEN)
    ax1.text(29, 1.28, "6 位", ha="center", fontsize=9, color=ORANGE)
    ax1.text(
        16,
        -0.62,
        "64 组 = 32 KB / (64 B x 8 路)  $\\to$  Index 6 位\n"
        "64 B = $2^6$  $\\to$  Offset 6 位；Tag = 32 - 6 - 6 = 20 位",
        ha="center",
        va="center",
        fontsize=8.5,
        color="#333333",
    )
    ax1.set_title("32 位地址拆成 Tag | Index | Offset", fontsize=10)

    rows = ["组 0", "组 1", "组 k", "组 63"]
    sel = 1
    for r in range(4):
        ax2.text(-0.12, r + 0.42, rows[r], ha="right", va="center", fontsize=9)
        for c in range(8):
            fc = "#E8F5EE" if r == sel else "#F5F5F5"
            ec = GREEN if r == sel else GREY
            lw = 1.6 if r == sel else 0.8
            ax2.add_patch(plt_rect(c + 0.04, r + 0.04, 0.92, 0.76, facecolor=fc, edgecolor=ec, lw=lw))
            ax2.text(c + 0.5, r + 0.42, "路 %d" % c if r == 0 else "Tag", ha="center", va="center", fontsize=7.5)
    ax2.text(3.5, -0.4, "Index 选中 1 组（绿色），组内 8 路并行比 Tag", ha="center", fontsize=8.5, color=GREEN)
    _blank(ax2, (-0.85, 8.15), (-0.75, 4.15))
    ax2.set_title("8 路组相联：64 组选 1，组内 8 路选 1", fontsize=10)
    return save(fig, "3.14", "cache-line-layout", output_dir)


def _write_policy(output_dir: Path | None) -> Path:
    """1.4 写策略：写直达 4 次写内存 vs 写回只在驱逐时写 1 次。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.3)
    for ax, mode in ((ax1, "wt"), (ax2, "wb")):
        xs = [0.3, 1.4, 2.5, 3.6]
        for x in xs:
            _box(ax, x, 2.0, 0.55, 0.42, "写", fc="#EAF2F8", ec=PRIMARY, fontsize=8)
        ax.text(-0.15, 2.21, "缓存写", ha="right", va="center", fontsize=9)
        if mode == "wt":
            for x in xs:
                _box(ax, x, 0.45, 0.55, 0.42, "写", fc="#FFF4E0", ec=ORANGE, fontsize=8)
                arrow(ax, (x + 0.275, 1.96), (x + 0.275, 0.89), color=GREY, lw=1.0)
            ax.text(-0.15, 0.66, "主存写", ha="right", va="center", fontsize=9)
            ax.text(2.2, 0.06, "写直达：每次写都同步写内存，共 4 次总线事务", ha="center", fontsize=8.5, color=ORANGE)
            ax.set_title("写直达（Write-Through）", fontsize=10)
        else:
            ax.add_patch(plt_rect(0.3, 1.25, 3.85, 0.35, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
            ax.text(2.22, 1.42, "脏位 = 1，先不写内存", ha="center", va="center", fontsize=8.5, color=ORANGE)
            _box(ax, 3.6, 0.45, 0.55, 0.42, "写回", fc="#FFF4E0", ec=ORANGE, fontsize=8)
            arrow(ax, (3.875, 1.23), (3.875, 0.89), color=GREY, lw=1.0)
            ax.text(-0.15, 0.66, "主存写", ha="right", va="center", fontsize=9)
            ax.text(2.2, 0.06, "写回：4 次写只在驱逐时写内存 1 次，总线流量少", ha="center", fontsize=8.5, color=PRIMARY)
            ax.set_title("写回（Write-Back）", fontsize=10)
        _blank(ax, (-0.85, 4.7), (-0.05, 2.65))
    return save(fig, "3.14", "cache-write-policy", output_dir)


def _miss_types(output_dir: Path | None) -> Path:
    """1.5 缺失三分类：冷启动、容量不足、冲突挤压。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.4, height=3.2)
    rows = [
        ("强制性", ["A", "B", "C"], ["缺", "缺", "缺"], "首次访问，数据从没进过缓存\n只能靠预取缓解"),
        ("容量", ["A", "B", "C", "D", "E", "A"], ["冷", "冷", "冷", "冷", "缺", "缺"], "4 行装不下 5 个变量，E 挤走 A\n加大缓存可缓解"),
        ("冲突", ["A", "E", "A", "E"], ["缺", "缺", "缺", "缺"], "A、E 映射到同一组，互相挤走\n其他组还空着，提高相联度可缓解"),
    ]
    for i, (name, seq, marks, note) in enumerate(rows):
        y = 2.4 - i * 1.15
        ax.text(0.05, y + 0.22, name, ha="left", va="center", fontsize=10, color="#222222")
        for j, (ch, mk) in enumerate(zip(seq, marks)):
            x = 1.55 + j * 0.72
            _box(ax, x, y, 0.55, 0.45, ch, fc="#EAF2F8", ec=PRIMARY, fontsize=9)
            ax.text(x + 0.275, y - 0.16, mk, ha="center", va="top", fontsize=8, color=SECONDARY if mk == "缺" else GREY)
        ax.text(6.1, y + 0.22, note, ha="left", va="center", fontsize=8.5, color="#333333")
    _blank(ax, (0.0, 11.2), (0.2, 3.0))
    ax.set_title("三类缓存缺失：冷启动、装不下、挤在同一组", fontsize=10)
    return save(fig, "3.14", "cache-miss-types", output_dir)


def _inclusion_policy(output_dir: Path | None) -> Path:
    """1.6 多级缓存包含策略：Inclusive / Exclusive / NINE。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.9, height=3.2)
    specs = [
        ("包含式 Inclusive", "inclusive", "L2 包含 L1 的所有行（A 两级都有）\n探测只查 L2；代价是占外层容量"),
        ("排他式 Exclusive", "exclusive", "同一行只在一级（A 升级到 L1）\n有效容量 = 各级容量之和"),
        ("非包含非排他 NINE", "nine", "无强制约束：可重叠也可不重叠\n探测可能要查多处"),
    ]
    for ax, (title, kind, note) in zip(axes, specs):
        if kind == "inclusive":
            _frame(ax, 0.4, 1.2, 4.0, 3.2, "L1", fc="#EAF2F8", ec=PRIMARY, label_color=PRIMARY)
            _frame(ax, 4.4, 0.6, 5.0, 4.4, "L2")
            _box(ax, 1.3, 2.4, 1.1, 0.7, "A", fc="#E8F5EE", ec=GREEN, fontsize=9)
            _box(ax, 5.3, 2.4, 1.1, 0.7, "A", fc="#E8F5EE", ec=GREEN, fontsize=9)
            _box(ax, 7.0, 2.4, 1.1, 0.7, "B", fc="#FFF4E0", ec=ORANGE, fontsize=9)
            _box(ax, 5.3, 1.1, 1.1, 0.7, "C", fc="#FFF4E0", ec=ORANGE, fontsize=9)
        elif kind == "exclusive":
            _frame(ax, 0.4, 1.2, 4.0, 3.2, "L1", fc="#EAF2F8", ec=PRIMARY, label_color=PRIMARY)
            _frame(ax, 5.0, 1.2, 4.4, 3.2, "L2")
            _box(ax, 1.5, 2.4, 1.1, 0.7, "A", fc="#E8F5EE", ec=GREEN, fontsize=9)
            _box(ax, 6.1, 2.4, 1.1, 0.7, "B", fc="#FFF4E0", ec=ORANGE, fontsize=9)
            _box(ax, 7.7, 2.4, 1.1, 0.7, "C", fc="#FFF4E0", ec=ORANGE, fontsize=9)
        else:
            _frame(ax, 0.6, 1.2, 4.6, 3.2, "L1", fc="#EAF2F8", ec=PRIMARY, label_color=PRIMARY)
            _frame(ax, 4.0, 0.8, 5.0, 3.6, "L2", fc="#FFF4E0", ec=ORANGE, label_color=ORANGE, alpha=0.35)
            _box(ax, 1.7, 2.4, 1.1, 0.7, "A", fc="#E8F5EE", ec=GREEN, fontsize=9)
            _box(ax, 4.9, 2.4, 1.1, 0.7, "A", fc="#E8F5EE", ec=GREEN, fontsize=9)
            _box(ax, 6.5, 2.4, 1.1, 0.7, "B", fc="#FFF4E0", ec=ORANGE, fontsize=9)
        ax.text(4.9, 0.1, note, ha="center", va="bottom", fontsize=8, color="#333333")
        _blank(ax, (0.0, 9.6), (-0.6, 5.2))
        ax.set_title(title, fontsize=10)
    return save(fig, "3.14", "cache-inclusion-policy", output_dir)


def _addr_index_timing(output_dir: Path | None) -> Path:
    """1.7 VIVT / VIPT / PIPT 下 TLB 与 Cache 的并行或串行时序。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.4, height=3.4)
    rows = [
        ("VIVT", [("VA 索引 + Tag", 0, 1.0, GREEN)], "1 周期：不需要 TLB\n但有虚拟别名，切进程要刷新"),
        (
            "VIPT",
            [("VA 索引", 0, 1.0, PRIMARY), ("TLB 翻译", 0, 1.0, ORANGE), ("PA Tag", 1.0, 1.0, GREEN)],
            "2 周期：索引与 TLB 并行\n索引位在页内偏移内 $\\to$ 无别名",
        ),
        (
            "PIPT",
            [("TLB 翻译", 0, 1.0, ORANGE), ("PA 索引", 1.0, 1.0, PRIMARY), ("PA Tag", 2.0, 1.0, GREEN)],
            "3 周期：先翻译再索引\n无别名，L2 / L3 常用",
        ),
    ]
    for i, (name, segs, note) in enumerate(rows):
        y = 2 - i
        if name == "VIPT":
            for (lab, left, w, c), dy in zip(segs[:2], (0.13, -0.13)):
                ax.barh(y + dy, w, left=left, height=0.24, color=c, alpha=0.85, edgecolor="white")
                ax.text(left + w / 2, y + dy, lab, ha="center", va="center", fontsize=7.5)
            lab, left, w, c = segs[2]
            ax.barh(y, w, left=left, height=0.5, color=c, alpha=0.85, edgecolor="white")
            ax.text(left + w / 2, y, lab, ha="center", va="center", fontsize=7.5)
        else:
            for lab, left, w, c in segs:
                ax.barh(y, w, left=left, height=0.5, color=c, alpha=0.85, edgecolor="white")
                ax.text(left + w / 2, y, lab, ha="center", va="center", fontsize=7.5)
        ax.text(3.2, y, note, ha="left", va="center", fontsize=8.5, color="#333333")
    ax.set_yticks([2, 1, 0], ["VIVT", "VIPT", "PIPT"])
    ax.set_xlim(0, 7.6)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel("时间（周期）")
    ax.set_xticks([0, 1, 2, 3, 4])
    ax.grid(True, axis="x", ls="--")
    ax.set_title("VIVT / VIPT / PIPT：TLB 与 Cache 是并行还是串行", fontsize=10)
    return save(fig, "3.14", "cache-addr-index-timing", output_dir)


def _moesi(output_dir: Path | None) -> Path:
    """2.2 MOESI：O 态持有最新值，同时允许其他核以 S 共享。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.4)
    for ax, title, c0, c1, writeback in (
        (ax1, "MESI：M 态独占最新值", "M", "I", True),
        (ax2, "MOESI：O 态持有最新值并允许共享", "O", "S", False),
    ):
        _box(ax, 0.5, 3.4, 3.0, 1.7, "Core0\n状态 %s\nA = 7" % c0, fc="#FFF4E0", ec=ORANGE, fontsize=9)
        _box(
            ax,
            6.5,
            3.4,
            3.0,
            1.7,
            "Core1\n状态 %s\nA = %s" % (c1, "7" if c1 == "S" else "无效"),
            fc="#EAF2F8",
            ec=PRIMARY,
            fontsize=9,
        )
        _box(ax, 3.0, 0.5, 4.0, 1.3, "主存\nA = 5（旧值）", fc="#F2F2F2", ec=GREY, fontsize=9)
        arrow(ax, (3.55, 4.25), (6.45, 4.25), text="转发 A = 7", color=GREEN, lw=1.4, text_offset=(0, 0.22), fontsize=8)
        if writeback:
            arrow(ax, (2.0, 3.38), (4.2, 1.83), text="写回", color=ORANGE, lw=1.2, text_offset=(-0.35, 0.0), fontsize=8)
        else:
            ax.text(5.0, 2.4, "O 态负责转发，主存先不写回", ha="center", fontsize=8.5, color=GREEN)
        ax.text(5.0, 0.12, "其他核读时：由持有最新值的核提供数据", ha="center", fontsize=8, color="#555555")
        _blank(ax, (0.0, 10.0), (-0.1, 5.5))
        ax.set_title(title, fontsize=10)
    return save(fig, "3.14", "moesi-owned", output_dir)


def _mesif(output_dir: Path | None) -> Path:
    """2.3 MESIF：把多个共享副本中的一个标成 F 负责转发。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.3)
    for ax, title, states, arrows_from in (
        (ax1, "没有 F：多个 S 都能应答，需要仲裁", ["S", "S", "I"], [0, 1]),
        (ax2, "有 F：指定一个 F 负责转发", ["F", "S", "I"], [0]),
    ):
        for i, st in enumerate(states):
            fc = "#FFF4E0" if st == "F" else ("#EAF2F8" if st == "S" else "#F2F2F2")
            ec = ORANGE if st == "F" else (PRIMARY if st == "S" else GREY)
            _box(ax, 0.5 + i * 3.2, 3.6, 2.4, 1.4, "Core%d\n%s" % (i, st), fc=fc, ec=ec, fontsize=9)
        ax.plot([0.5, 9.0], [2.2, 2.2], color=GREY, lw=1.4)
        ax.text(9.1, 2.2, "总线", ha="left", va="center", fontsize=8.5, color=GREY)
        _box(ax, 3.5, 0.5, 2.8, 1.0, "请求核 Core3\n发读请求", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
        for i in arrows_from:
            x = 0.5 + i * 3.2 + 1.2
            arrow(ax, (x, 3.58), (5.0 if i == 0 else 4.6, 1.52), color=GREEN if states[i] == "F" else PRIMARY, lw=1.2)
        if len(arrows_from) > 1:
            ax.text(5.0, 0.18, "两份副本都要应答，仲裁慢", ha="center", fontsize=8.5, color=SECONDARY)
        else:
            ax.text(5.0, 0.18, "只由 F 应答，转发快", ha="center", fontsize=8.5, color=GREEN)
        _blank(ax, (0.0, 10.4), (0.0, 5.4))
        ax.set_title(title, fontsize=10)
    return save(fig, "3.14", "mesif-forward", output_dir)


def _false_sharing(output_dir: Path | None) -> Path:
    """2.5 假共享：两核交替写同一行不同变量，缓存行在 M/I 间来回转移。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    actions = ["Core0 写 x", "Core1 写 y"] * 3
    s0 = ["M", "I", "M", "I", "M", "I"]
    s1 = ["I", "M", "I", "M", "I", "M"]
    tx = ["升级独占", "抢走整行", "升级独占", "抢走整行", "升级独占", "抢走整行"]
    for j in range(6):
        x = 1.4 + j * 1.2
        ax.text(x + 0.5, 3.35, actions[j], ha="center", fontsize=8.5, color=PRIMARY if j % 2 == 0 else SECONDARY)
        for r, (lab, st) in enumerate((("Core0 缓存行", s0[j]), ("Core1 缓存行", s1[j]))):
            y = 2.0 - r * 0.95
            fc = "#FFF4E0" if st == "M" else "#F2F2F2"
            ec = ORANGE if st == "M" else GREY
            _box(ax, x, y, 1.0, 0.7, st, fc=fc, ec=ec, fontsize=10)
        _box(ax, x, 0.15, 1.0, 0.6, tx[j], fc="#EAF2F8", ec=PRIMARY, fontsize=7.5)
    ax.text(0.55, 2.35, "Core0 缓存行", ha="right", va="center", fontsize=9)
    ax.text(0.55, 1.40, "Core1 缓存行", ha="right", va="center", fontsize=9)
    ax.text(0.55, 0.45, "总线事务", ha="right", va="center", fontsize=9)
    ax.text(4.9, -0.35, "每次写都要把整行从对方手里抢过来：缓存行在 M / I 之间来回转移",
            ha="center", fontsize=8.5, color="#333333")
    _blank(ax, (0.0, 8.9), (-0.65, 3.7))
    ax.set_title("假共享：x、y 落在同一 64 B 行，两核轮流写", fontsize=10)
    return save(fig, "3.14", "false-sharing-timeline", output_dir)


def _walk_mesi_write(output_dir: Path | None) -> Path:
    """走一遍：Core0 改写 0x1000 的五步状态迁移。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=9.0, height=3.8)
    cols = ["步骤 1", "步骤 2", "步骤 3", "步骤 4", "步骤 5"]
    rows = [
        ("Core0", ["写命中 S\n发 BusUpgrade", "等所有 ACK", "S $\\to$ M\n写 4 B，标脏", "M 态持有", "M $\\to$ S\n写回并转发"]),
        ("Core1", ["嗅探到请求", "S $\\to$ I\n回 ACK", "I", "发 BusRd\n读同一行", "收到新值\nS"]),
        ("总线 / 目录", ["BusUpgrade", "ACK", "完成", "BusRd", "整行转发"]),
        ("主存", ["旧值", "旧值", "旧值", "旧值", "仍旧\n等驱逐再写回"]),
    ]
    for j in range(5):
        x = 1.35 + j * 1.55
        ax.text(x + 0.7, 4.65, cols[j], ha="center", fontsize=9, color="#333333")
        for r, (name, cells) in enumerate(rows):
            y = 3.6 - r * 0.95
            fc = "#FFF4E0" if (r == 0 and "M" in cells[j]) else ("#F2F2F2" if r == 3 else "#EAF2F8")
            _box(ax, x, y, 1.4, 0.78, cells[j], fc=fc, ec=PRIMARY if r < 3 else GREY, fontsize=7.5)
    for r, (name, _) in enumerate(rows):
        ax.text(1.2, 3.6 - r * 0.95 + 0.39, name, ha="right", va="center", fontsize=9)
    ax.text(4.9, -0.3, "检查点：收齐 ACK 才进 M；Core1 必须变 I；主存可仍旧直到驱逐",
            ha="center", fontsize=8.5, color="#333333")
    _blank(ax, (0.0, 9.4), (-0.6, 5.0))
    ax.set_title("走一遍：Core0 改写 0x1000，Core1 随后读到新值", fontsize=10)
    return save(fig, "3.14", "mesi-write-walk", output_dir)


def _store_buffer(output_dir: Path | None) -> Path:
    """3.1 存储缓冲区：写先入队，流水线继续执行。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    _box(ax, 0.3, 2.8, 2.3, 1.5, "CPU 流水线\n继续发射后续指令", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    _box(
        ax,
        3.4,
        2.5,
        3.4,
        2.1,
        "Store Buffer\n[0x1000 | 7 | 等所有权]\n[0x1004 | 8 | 等所有权]",
        fc="#FFF4E0",
        ec=ORANGE,
        fontsize=8.5,
    )
    _box(ax, 7.6, 2.8, 2.2, 1.5, "L1 Cache", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    _box(ax, 10.5, 2.8, 1.9, 1.5, "总线 / 一致性", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    arrow(ax, (2.62, 3.55), (3.38, 3.55), text="写指令入队", color=ORANGE, lw=1.4, text_offset=(0, 0.22), fontsize=8)
    arrow(ax, (6.82, 3.55), (7.58, 3.55), text="行就绪后异步写", color=PRIMARY, lw=1.4, text_offset=(0, 0.22), fontsize=8)
    arrow(ax, (9.82, 3.55), (10.48, 3.55), color=GREY, lw=1.2)
    arrow(ax, (1.45, 2.78), (1.45, 1.5), color=PRIMARY, lw=1.4)
    ax.text(1.45, 1.15, "流水线不等待\n缓存行所有权", ha="center", fontsize=8.5, color=PRIMARY)
    arrow(ax, (5.1, 2.48), (5.1, 1.5), color=ORANGE, lw=1.2, ls="--")
    ax.text(5.25, 1.75, "同一行多次写可合并", ha="left", fontsize=8.5, color=ORANGE)
    _blank(ax, (0.0, 12.6), (0.7, 4.6))
    ax.set_title("存储缓冲区：写先入队，流水线继续跑", fontsize=10)
    return save(fig, "3.14", "store-buffer", output_dir)


def _store_forwarding(output_dir: Path | None) -> Path:
    """3.2 存储转发：刚写的地址，下一条读直接从 Store Buffer 取。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=3.4)
    _box(ax, 0.3, 4.0, 2.4, 0.95, "STR X0, [X1]", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    _box(ax, 3.6, 3.75, 2.6, 1.45, "Store Buffer\n[0x1000 | X0]", fc="#FFF4E0", ec=ORANGE, fontsize=8.5)
    _box(ax, 7.4, 4.0, 2.1, 0.95, "L1 缓存", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    arrow(ax, (2.72, 4.48), (3.58, 4.48), color=ORANGE, lw=1.3)
    arrow(ax, (6.22, 4.48), (7.38, 4.48), text="异步写回", color=PRIMARY, lw=1.3, text_offset=(0, 0.2), fontsize=8)
    _box(ax, 0.3, 1.2, 2.4, 0.95, "LDR X2, [X1]", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    _box(ax, 3.6, 1.2, 2.6, 0.95, "按地址查\nStore Buffer", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    _box(ax, 7.4, 1.2, 2.1, 0.95, "X2 = 新值", fc="#E8F5EE", ec=GREEN, fontsize=9)
    arrow(ax, (2.72, 1.68), (3.58, 1.68), color=PRIMARY, lw=1.3)
    arrow(ax, (6.22, 1.68), (7.38, 1.68), text="命中：1~2 周期", color=GREEN, lw=1.3, text_offset=(0, 0.2), fontsize=8)
    arrow(ax, (4.9, 3.73), (4.9, 2.17), text="转发路径", color=GREEN, lw=1.4, text_offset=(0.55, 0), fontsize=8)
    arrow(ax, (8.45, 3.98), (8.45, 2.17), text="未命中才读缓存", color=GREY, lw=1.2, ls="--", text_offset=(-0.65, 0), fontsize=8)
    _blank(ax, (0.0, 9.8), (0.8, 5.2))
    ax.set_title("存储转发：刚写的地址，下一条读直接从 Store Buffer 取", fontsize=10)
    return save(fig, "3.14", "store-forwarding", output_dir)


def _write_combining(output_dir: Path | None) -> Path:
    """3.3 写合并缓冲区：同一行的多次散写合成一次整行写。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, ncols=1, width=7.8, height=2.6)
    for ax, merged in ((axes[0], False), (axes[1], True)):
        for i, addr in enumerate(["A+0", "A+4", "A+8", "A+12"]):
            _box(ax, 0.4 + i * 1.15, 1.7, 0.95, 0.55, "写 " + addr, fc="#EAF2F8", ec=PRIMARY, fontsize=8)
        if not merged:
            for i in range(4):
                x = 0.4 + i * 1.15 + 0.475
                arrow(ax, (x, 1.68), (x, 1.27), color=SECONDARY, lw=1.2)
            _box(ax, 0.4, 0.65, 4.55, 0.58, "主存 / 总线：4 次事务，每次只写几个字节", fc="#FFF4E0", ec=SECONDARY, fontsize=8.5)
            ax.set_title("没有写合并：4 次散写 = 4 次总线事务", fontsize=10)
        else:
            for i in range(4):
                x = 0.4 + i * 1.15 + 0.475
                arrow(ax, (x, 1.68), (x, 1.25), color=PRIMARY, lw=1.2)
            _box(ax, 0.4, 0.65, 4.5, 0.58, "写合并缓冲区（4 槽 = 64 B 行）", fc="#FFF4E0", ec=ORANGE, fontsize=8.5)
            arrow(ax, (4.95, 0.94), (5.55, 0.94), text="1 次 64 B 突发写", color=GREEN, lw=1.4, text_offset=(0, 0.52), fontsize=8)
            _box(ax, 5.6, 0.65, 2.2, 0.58, "合并成 1 次事务", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
            ax.set_title("有写合并：同一行的 4 次散写合成 1 次整行写", fontsize=10)
        _blank(ax, (0.0, 8.2), (0.35, 2.55))
    return save(fig, "3.14", "write-combining", output_dir)


def _tso_reorder(output_dir: Path | None) -> Path:
    """4.2 x86 TSO：Store 暂存 Store Buffer，后面的 Load 可以越过它。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.2, height=3.0)
    ax.text(-0.05, 2.35, "程序顺序", ha="right", va="center", fontsize=9)
    _box(ax, 0.3, 2.05, 1.9, 0.6, "1. Store [a1]", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    _box(ax, 2.4, 2.05, 1.9, 0.6, "2. Load [a3]", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    ax.text(-0.05, 1.25, "实际执行", ha="right", va="center", fontsize=9)
    _box(ax, 0.3, 0.95, 1.9, 0.6, "Store 进 Store Buffer（等）", fc="#FFF4E0", ec=ORANGE, fontsize=8)
    _box(ax, 2.4, 0.95, 1.6, 0.6, "Load 读缓存旧值", fc="#E8F5EE", ec=GREEN, fontsize=8)
    _box(ax, 4.3, 0.95, 1.8, 0.6, "Store 稍后写缓存", fc="#FFF4E0", ec=ORANGE, fontsize=8)
    arrow(ax, (4.05, 1.25), (4.28, 1.25), color=GREY, lw=1.0)
    ax.text(2.7, 0.35, "从外部看：Load 先发生，Store 后发生（Store $\\to$ Load 重排）",
            ha="center", fontsize=8.5, color=SECONDARY)
    _blank(ax, (-1.0, 6.3), (0.1, 2.85))
    ax.set_title("x86 TSO：Store 暂存缓冲区，后面的 Load 可以越过它", fontsize=10)
    return save(fig, "3.14", "tso-reorder", output_dir)


def _memory_model_matrix(output_dir: Path | None) -> Path:
    """4.4 内存模型对比：2x2 重排矩阵，x86 TSO vs AArch64 RCsc。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    rows = ["先 Load", "先 Store"]
    cols = ["后 Load", "后 Store"]
    g = [[0, 0], [0, 0]]
    heatmap(
        ax1,
        g,
        rows=rows,
        cols=cols,
        cell_colors=["#E8F5EE", "#E8F5EE", "#FFF4E0", "#E8F5EE"],
        texts=[["不许重排", "不许重排"], ["可重排\nStore Buffer", "不许重排"]],
        fontsize=9,
    )
    ax1.tick_params(labelsize=9)
    ax1.set_title("x86_64 TSO", fontsize=10)
    ax1.set_xlabel("行=先执行，列=后执行\n绿色=保证顺序，橙色=允许重排", fontsize=8.5)
    heatmap(
        ax2,
        g,
        rows=rows,
        cols=cols,
        cell_colors=["#FFF4E0"] * 4,
        texts=[["允许重排", "允许重排"], ["允许重排", "允许重排"]],
        fontsize=9.5,
    )
    ax2.tick_params(labelsize=9)
    ax2.set_title("AArch64 RCsc（教学口径）", fontsize=10)
    ax2.set_xlabel("行=先执行，列=后执行\n弱序：靠 DMB / LDAR / STLR 约束", fontsize=8.5)
    return save(fig, "3.14", "memory-model-matrix", output_dir)


def _spinlock_order(output_dir: Path | None) -> Path:
    """4.5 自旋锁：加锁 acquire，解锁 release。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.4, height=3.2)
    _box(ax, 0.3, 2.2, 2.5, 1.2, "spin_lock\n__atomic_test_and_set\n(ACQUIRE)", fc="#FFF4E0", ec=ORANGE, fontsize=8)
    _box(ax, 3.4, 2.2, 3.0, 1.2, "临界区\n读改写共享数据", fc="#EAF2F8", ec=PRIMARY, fontsize=9)
    _box(ax, 7.0, 2.2, 2.5, 1.2, "spin_unlock\n__atomic_clear\n(RELEASE)", fc="#E8F5EE", ec=GREEN, fontsize=8)
    arrow(ax, (2.82, 2.8), (3.38, 2.8), color=PRIMARY, lw=1.4)
    arrow(ax, (6.42, 2.8), (6.98, 2.8), color=PRIMARY, lw=1.4)
    ax.annotate("", xy=(6.4, 1.85), xytext=(3.4, 1.85), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(4.9, 1.45, "acquire：之后的访存不能越过加锁", ha="center", fontsize=8.5, color=GREEN)
    ax.text(4.9, 1.1, "release：之前的访存不能越过解锁", ha="center", fontsize=8.5, color=GREEN)
    ax.text(0.3, 0.35, "x86_64：LOCK 前缀 / acquire 用普通 load（TSO 已足够）", ha="left", fontsize=8.5, color="#333333")
    ax.text(0.3, 0.0, "AArch64：ldaxr 加锁 / stlr 解锁", ha="left", fontsize=8.5, color="#333333")
    _blank(ax, (0.0, 9.8), (-0.2, 3.7))
    ax.set_title("自旋锁：加锁用 acquire，解锁用 release", fontsize=10)
    return save(fig, "3.14", "spinlock-order", output_dir)


def _barrier_buffers(output_dir: Path | None) -> Path:
    """4.6 核内 Store Buffer / Invalidate Queue / Load Buffer 与 DMB/DSB 差别。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.9, height=3.6)
    ax1.add_patch(plt_rect(0.2, 0.3, 7.4, 5.3, facecolor="#FAFAFA", edgecolor=GREY, lw=1.2, ls="--"))
    ax1.text(0.4, 5.4, "当前核心", fontsize=9, color=GREY)
    _box(ax1, 0.6, 3.6, 3.2, 1.3, "流水线\nLoad Buffer", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    _box(ax1, 0.6, 1.5, 3.2, 1.3, "Store Buffer", fc="#FFF4E0", ec=ORANGE, fontsize=8.5)
    _box(ax1, 4.5, 3.0, 2.7, 1.6, "L1 Cache", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    _box(ax1, 4.5, 1.0, 2.7, 1.3, "Invalidate\nQueue", fc="#F5E6F0", ec=PURPLE, fontsize=8.5)
    _box(ax1, 7.9, 3.0, 1.6, 1.6, "互联\n/ 总线", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    arrow(ax1, (3.82, 4.25), (4.48, 3.9), color=PRIMARY, lw=1.1)
    arrow(ax1, (2.2, 3.58), (2.2, 2.82), color=ORANGE, lw=1.1)
    arrow(ax1, (3.82, 2.15), (4.48, 3.2), text="写回", color=ORANGE, lw=1.1, text_offset=(0, 0.2), fontsize=7.5)
    arrow(ax1, (7.2, 3.8), (7.88, 3.8), color=GREY, lw=1.0)
    arrow(ax1, (8.6, 2.98), (7.22, 1.75), color=PURPLE, lw=1.1)
    arrow(ax1, (5.85, 2.32), (5.85, 2.98), color=PURPLE, lw=1.1)
    ax1.text(8.1, 2.3, "失效请求", ha="left", fontsize=7.5, color=PURPLE)
    _blank(ax1, (0.0, 9.8), (0.0, 5.9))
    ax1.set_title("核内三块缓冲的位置", fontsize=10)

    ax2.text(1.6, 5.4, "DMB", ha="center", fontsize=9, color=GREEN)
    ax2.add_patch(plt_rect(1.6, 4.2, 3.0, 0.8, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax2.text(3.1, 4.6, "标记前：写到缓存可见", ha="center", va="center", fontsize=8)
    ax2.add_patch(plt_rect(4.6, 4.2, 4.0, 0.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.0))
    ax2.text(6.6, 4.6, "标记后：继续执行", ha="center", va="center", fontsize=8)
    ax2.plot([4.6, 4.6], [4.0, 5.2], color=GREEN, lw=2.0)
    ax2.text(4.6, 5.3, "屏障标记", ha="center", fontsize=8, color=GREEN)
    ax2.text(1.6, 3.55, "只插标记，不阻塞流水线（约 5~15 周期）", ha="left", fontsize=8.5, color=GREEN)
    ax2.text(1.6, 2.3, "DSB", ha="center", fontsize=9, color=ORANGE)
    ax2.add_patch(plt_rect(1.6, 1.2, 7.0, 0.8, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.0))
    ax2.text(5.1, 1.6, "全部清空 + 等 Cache / TLB / 分支预测维护", ha="center", va="center", fontsize=8)
    ax2.text(1.6, 0.55, "阻塞流水线直到全部完成（约 50~200+ 周期）", ha="left", fontsize=8.5, color=ORANGE)
    _blank(ax2, (0.0, 9.0), (0.2, 5.7))
    ax2.set_title("DMB 只插标记，DSB 清空并等待维护", fontsize=10)
    return save(fig, "3.14", "barrier-buffers", output_dir)


def _barrier_timeline(output_dir: Path | None) -> Path:
    """4.7 四种屏障的流水线阶段时间线 + 典型开销范围。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=5.4, height=3.8, width_ratios=[1.6, 1.0])
    stages = ["IF", "PreDec", "Dec", "Rename", "IssQ", "Sch", "Exec", "WB", "Commit"]
    rows = [
        ("MFENCE", ["取指", "预解码", "serializing", "ROB", "等旧操作", "旧完才发", "清空 SB\n等 ACK/Load", "写回", "退休"]),
        ("DMB", ["取指", "预解码", "非 serial.", "ROB", "立即就绪", "可立即发", "插标记\n1~2 周期", "写回", "标记留 SB"]),
        ("DSB", ["取指", "预解码", "serializing", "ROB", "等旧操作", "旧完才发", "清空 SB\n等 Cache/TLB/BP", "写回", "退休"]),
        ("ISB", ["取指", "预解码", "特殊", "ROB", "正常就绪", "可立即发", "清空流水线\n重新取指", "-", "按新配置"]),
    ]
    for j, st in enumerate(stages):
        x = 1.25 + j * 0.98
        fc = "#EAF2F8" if j < 4 else ("#FFF4E0" if j < 8 else "#E8F5EE")
        ax1.add_patch(plt_rect(x, 4.6, 0.9, 0.42, facecolor=fc, edgecolor=GREY, lw=0.8))
        ax1.text(x + 0.45, 4.81, st, ha="center", va="center", fontsize=7.2)
        if j in (0, 4, 8):
            pass
    ax1.text(3.2, 5.22, "按序阶段", ha="center", fontsize=8, color=PRIMARY)
    ax1.text(6.3, 5.22, "乱序阶段", ha="center", fontsize=8, color=ORANGE)
    ax1.text(9.2, 5.22, "回归按序", ha="center", fontsize=8, color=GREEN)
    for r, (name, cells) in enumerate(rows):
        y = 3.7 - r * 0.95
        ax1.text(1.15, y + 0.36, name, ha="right", va="center", fontsize=8.5)
        for j, txt in enumerate(cells):
            x = 1.25 + j * 0.98
            fc = "#EAF2F8"
            ec = GREY
            if "等旧操作" in txt or "旧完才发" in txt or "清空 SB" in txt or "清空流水线" in txt:
                fc, ec = "#FFF4E0", ORANGE
            elif "插标记" in txt:
                fc, ec = "#E8F5EE", GREEN
            elif "标记留 SB" in txt or "按新配置" in txt:
                fc, ec = "#E8F5EE", GREEN
            ax1.add_patch(plt_rect(x, y, 0.9, 0.72, facecolor=fc, edgecolor=ec, lw=0.8))
            ax1.text(x + 0.45, y + 0.36, txt, ha="center", va="center", fontsize=6.4)
    _blank(ax1, (0.0, 10.35), (0.55, 5.5))
    ax1.set_title("MFENCE / DMB / DSB / ISB 在流水线各阶段的行为", fontsize=9.5)

    items = [
        ("普通 LOAD", 1, 4, PRIMARY),
        ("LDAR / STLR", 5, 10, SKY),
        ("DMB", 5, 15, GREEN),
        ("SFENCE / LFENCE", 10, 20, SKY),
        ("MFENCE", 20, 50, ORANGE),
        ("ISB", 50, 100, SECONDARY),
        ("DSB", 50, 200, PURPLE),
    ]
    for i, (name, lo, hi, c) in enumerate(items):
        ax2.barh(i, hi - lo, left=lo, height=0.55, color=c, alpha=0.85)
        ax2.text(hi + 4, i, "%d~%d" % (lo, hi), va="center", fontsize=8)
    ax2.set_yticks(range(len(items)), [it[0] for it in items], fontsize=8)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 235)
    ax2.set_xlabel("典型开销（周期）")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("典型开销范围", fontsize=10)
    return save(fig, "3.14", "barrier-timeline", output_dir)


def _hw_prefetch(output_dir: Path | None) -> Path:
    """6.1 硬件预取：顺序预取与步长预取。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, ncols=1, width=8.4, height=2.5)
    specs = [
        ("顺序预取：访问 0,1,2,3 后，提前取 4,5,6", [0, 1, 2, 3], [4, 5, 6], "访问过的行", "提前预取"),
        ("步长预取：每隔 3 行访问一次，提前取下一批", [0, 3, 6, 9], [12, 15], "访问过的行", "按步长 3 预取"),
    ]
    for ax, (title, used, pref, lu, lp) in zip(axes, specs):
        for i in range(16):
            if i in used:
                fc, ec = "#EAF2F8", PRIMARY
            elif i in pref:
                fc, ec = "#E8F5EE", GREEN
            else:
                fc, ec = "#F5F5F5", GREY
            _box(ax, 0.2 + i * 0.62, 0.8, 0.52, 0.6, str(i), fc=fc, ec=ec, fontsize=8)
        ax.text(0.2, 1.65, lu, ha="left", fontsize=8, color=PRIMARY)
        ax.text(0.2 + pref[0] * 0.62, 1.65, lp, ha="left", fontsize=8, color=GREEN)
        _blank(ax, (0.0, 10.4), (0.55, 1.95))
        ax.set_title(title, fontsize=10)
    return save(fig, "3.14", "hw-prefetch", output_dir)


def _mmio_posted(output_dir: Path | None) -> Path:
    """7.3 MMIO：Device 属性禁止合并/预取/乱序，posted write 需等排水。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5, width_ratios=[1.1, 1.0])
    rows = ["Device-nGnRnE", "Device-nGnRE", "Normal NC", "Normal WB"]
    cols = ["合并", "预取", "乱序"]
    texts = [["否", "否", "否"], ["否", "否", "是"], ["是", "是", "是"], ["是", "是", "是"]]
    colors = []
    for row in texts:
        for t in row:
            colors.append("#EAF2F8" if t == "否" else "#FFF4E0")
    heatmap(ax1, [[0] * 3 for _ in range(4)], rows=rows, cols=cols, texts=texts, cell_colors=colors, fontsize=9)
    ax1.tick_params(labelsize=8)
    ax1.set_title("内存属性：MMIO 用 Device 类型", fontsize=10)
    ax1.set_xlabel("蓝色=禁止，橙色=允许", fontsize=8)

    _box(ax2, 0.2, 3.8, 2.4, 0.9, "写配置寄存器", fc="#EAF2F8", ec=PRIMARY, fontsize=8.5)
    _box(ax2, 3.2, 3.8, 2.2, 0.9, "写缓冲\n(posted)", fc="#FFF4E0", ec=ORANGE, fontsize=8.5)
    _box(ax2, 6.0, 3.8, 2.2, 0.9, "外设寄存器", fc="#F2F2F2", ec=GREY, fontsize=8.5)
    arrow(ax2, (2.62, 4.25), (3.18, 4.25), color=PRIMARY, lw=1.2)
    arrow(ax2, (5.42, 4.25), (5.98, 4.25), text="稍后到达", color=ORANGE, lw=1.2, text_offset=(0, 0.2), fontsize=7.5)
    _box(ax2, 0.2, 1.6, 4.2, 0.9, "DSB SY / read-back 等写缓冲排水", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    arrow(ax2, (2.3, 3.78), (2.3, 2.52), color=GREEN, lw=1.2)
    _box(ax2, 5.0, 1.6, 3.2, 0.9, "再写 doorbell", fc="#E8F5EE", ec=GREEN, fontsize=8.5)
    arrow(ax2, (4.42, 2.05), (4.98, 2.05), color=GREEN, lw=1.2)
    ax2.text(4.3, 0.75, "顺序反了：外设可能先收到门铃、后收到配置", ha="center", fontsize=8.5, color=SECONDARY)
    _blank(ax2, (0.0, 8.6), (0.3, 5.0))
    ax2.set_title("posted write：敲门铃前先等写缓冲排水", fontsize=10)
    return save(fig, "3.14", "mmio-posted", output_dir)


def _cache_maint(output_dir: Path | None) -> Path:
    """7.4 缓存维护：DMA 发送/接收与自修改代码的 clean/invalidate 顺序。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    rows = [
        ("DMA 发送", ["CPU 写好缓冲区", "clean：脏行写回内存", "启动 DMA"], [PRIMARY, ORANGE, GREEN]),
        ("DMA 接收", ["DMA 写完内存", "invalidate：丢弃 CPU 旧行", "CPU 读新数据"], [PRIMARY, PURPLE, GREEN]),
        (
            "自修改代码",
            ["写完指令", "clean D-cache", "invalidate I-cache", "DSB + ISB", "执行"],
            [PRIMARY, ORANGE, PURPLE, SECONDARY, GREEN],
        ),
    ]
    for i, (name, steps, cols) in enumerate(rows):
        y = 2.6 - i * 1.15
        ax.text(0.05, y + 0.3, name, ha="left", va="center", fontsize=9)
        x = 1.6
        for k, (st, c) in enumerate(zip(steps, cols)):
            w = 1.55 if len(steps) == 3 else 1.25
            _box(ax, x, y, w, 0.62, st, fc="#EAF2F8" if k == 0 else "#FFF4E0", ec=c, fontsize=7.8)
            if k < len(steps) - 1:
                arrow(ax, (x + w + 0.03, y + 0.31), (x + w + 0.28, y + 0.31), color=GREY, lw=1.0)
            x += w + 0.32
    ax.text(5.0, -0.15, "顺序不能反：先 clean 再启动 DMA；先 invalidate 再读", ha="center", fontsize=8.5, color=SECONDARY)
    _blank(ax, (0.0, 11.0), (-0.6, 3.5))
    ax.set_title("缓存维护：谁写谁 clean，谁读谁 invalidate", fontsize=10)
    return save(fig, "3.14", "cache-maint-dma", output_dir)


def _llsc_walk(output_dir: Path | None) -> Path:
    """走一遍：LL/SC 无锁计数，STXR 失败后重读重试。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=9.2, height=3.6)
    cols = ["步骤 1", "步骤 2", "步骤 3", "步骤 4", "步骤 5", "步骤 6"]
    rows = [
        ("Core0", ["LDXR 读 cnt=5\n登记地址", "ADD 6", "STXR 失败\n返回 1", "重试 LDXR\n读到 6", "ADD 7", "STXR 成功\ncnt = 7"]),
        ("Core1", ["空闲", "LDXR 读 cnt=5\n登记地址", "STXR 成功\ncnt = 6", "登记失效", "空闲", "空闲"]),
        ("独占监视器", ["登记 Core0", "登记 Core0\n和 Core1", "Core1 成功\n清掉 Core0", "Core0 失效", "重新登记\nCore0", "完成"]),
    ]
    for j in range(6):
        x = 1.5 + j * 1.35
        ax.text(x + 0.6, 3.65, cols[j], ha="center", fontsize=8.5, color="#333333")
        for r, (name, cells) in enumerate(rows):
            y = 2.8 - r * 0.95
            bad = "STXR 失败" in cells[j] or "失效" in cells[j]
            _box(ax, x, y, 1.2, 0.75, cells[j], fc="#FFF4E0" if bad else "#EAF2F8",
                 ec=SECONDARY if bad else PRIMARY, fontsize=7.3)
    for r, (name, _) in enumerate(rows):
        ax.text(1.35, 2.8 - r * 0.95 + 0.375, name, ha="right", va="center", fontsize=9)
    ax.text(5.6, -0.25, "检查点：STXR 失败后必须重读，不能拿旧 w0 再写",
            ha="center", fontsize=8.5, color="#333333")
    _blank(ax, (0.0, 9.8), (-0.6, 4.1))
    ax.set_title("走一遍：LL/SC 无锁计数，失败就重读重试", fontsize=10)
    return save(fig, "3.14", "llsc-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(MESI, "3.14", "mesi-fsm", output_dir),
        save_dot(ORGANIZATION, "3.14", "coherence-organization", output_dir),
        save_dot(ATOMIC, "3.14", "atomic-exclusive", output_dir),
        save_dot(ORDER, "3.14", "memory-order", output_dir),
        _mem_pyramid(output_dir),
        _cache_line_layout(output_dir),
        _write_policy(output_dir),
        _miss_types(output_dir),
        _inclusion_policy(output_dir),
        _addr_index_timing(output_dir),
        _moesi(output_dir),
        _mesif(output_dir),
        _false_sharing(output_dir),
        _walk_mesi_write(output_dir),
        _store_buffer(output_dir),
        _store_forwarding(output_dir),
        _write_combining(output_dir),
        _tso_reorder(output_dir),
        _memory_model_matrix(output_dir),
        _spinlock_order(output_dir),
        _barrier_buffers(output_dir),
        _barrier_timeline(output_dir),
        _hw_prefetch(output_dir),
        _mmio_posted(output_dir),
        _cache_maint(output_dir),
        _llsc_walk(output_dir),
    ]
