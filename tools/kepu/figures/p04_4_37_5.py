"""4.37.5 存储器可靠性与测试：MBIST 修复流程与四类故障模型。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.37.5"]

FLOW_DOT = r"""
digraph repair {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.2, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  mbist  [label="MBIST\n跑 March C-", fillcolor="#FFF4E0", color="#D55E00"];
  log    [label="记录失效地址\n(row, col)"];
  map    [label="失效图分析\n行失效 / 列失效"];
  alloc  [label="冗余分配\n行/列覆盖"];
  fuse   [label="编程熔丝\n改道备用行/列", fillcolor="#E8F5EE", color="#009E73"];
  retest [label="复测\nMarch C- 再跑"];
  ok     [label="修复通过\n出货", fillcolor="#E8F5EE", color="#009E73"];
  fail   [label="仍失效\n降级/报废", fillcolor="#FDECEA", color="#B03A2E"];

  mbist -> log -> map -> alloc -> fuse -> retest;
  retest -> ok [label=" 通过"];
  retest -> fail [label=" 失败"];
}
"""


def _fault_models(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, axes = plt.subplots(2, 2, figsize=(9.2, 7.0))
    names = [
        ("固定故障 SAF：某格永远读同一个值", "SAF"),
        ("转换故障 TF：0→1 或 1→0 翻不动", "TF"),
        ("耦合故障 CF：邻居一写，它跟着变", "CF"),
        ("邻域敏感 NPSF：结果取决于周围图案", "NPSF"),
    ]
    n = 4

    for idx, (ax, (title, kind)) in enumerate(zip(axes.ravel(), names)):
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=9.6, pad=8)
        for spine in ax.spines.values():
            spine.set_color("#cccccc")

        for r in range(n):
            for c in range(n):
                ax.add_patch(
                    Rectangle((c + 0.04, r + 0.04), 0.92, 0.92,
                              facecolor="#F4F8FB", edgecolor="#B8C6D1",
                              linewidth=0.8)
                )

        if kind == "SAF":
            ax.add_patch(Rectangle((1.04, 2.04), 0.92, 0.92,
                                   facecolor="#FDECEA", edgecolor=SECONDARY,
                                   linewidth=1.6))
            ax.text(1.5, 2.5, "0/1", ha="center", va="center",
                    fontsize=9, color=SECONDARY, fontweight="bold")
        elif kind == "TF":
            ax.add_patch(Rectangle((2.04, 1.04), 0.92, 0.92,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY,
                                   linewidth=1.6))
            ax.text(2.5, 1.5, "0→1\n卡住", ha="center", va="center",
                    fontsize=7.6, color=SECONDARY, fontweight="bold")
        elif kind == "CF":
            for c in (1, 2):
                ax.add_patch(Rectangle((c + 0.04, 1.04), 0.92, 0.92,
                                       facecolor="#FFF4E0", edgecolor=SECONDARY,
                                       linewidth=1.6))
            ax.annotate(
                "写入\n影响邻居",
                xy=(2.0, 1.5), xytext=(1.5, 2.62),
                ha="center", fontsize=8.4, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 1.3},
            )
        else:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    ax.add_patch(Rectangle((1 + dc + 0.04, 1 + dr + 0.04), 0.92, 0.92,
                                           facecolor="#EAF2F8", edgecolor=PRIMARY,
                                           linewidth=1.0))
            ax.add_patch(Rectangle((1.04, 1.04), 0.92, 0.92,
                                   facecolor="#FFF4E0", edgecolor=SECONDARY,
                                   linewidth=1.8))
            ax.text(1.5, 1.5, "受害", ha="center", va="center", fontsize=8.2,
                    color=SECONDARY)

    fig.suptitle("四类存储器故障模型：测试图案要分别针对", fontsize=12.2,
                 fontweight="bold", color="#333333")
    fig.text(0.5, 0.015,
             "March C- 用固定读写序列覆盖 SAF/TF，CF 覆盖大部分；NPSF 需要专门的邻域图案。",
             ha="center", fontsize=8.8, color=OKABE_ITO["grey"])
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    return save_svg(fig, "4.37.5", "memory-fault-models", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.37.5）：Hamming 开销、On-die ECC 分工、March C-、
# MBIST 失效记录、二分图匹配冗余分配、走一遍修复
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, panel_grid, save

ON_DIE_DOT = r"""
digraph ondie {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.2, margin="0.14,0.08", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=9];

  subgraph cluster_die {
    label="NAND 芯片内部（die）";
    style="dashed";
    color="#999999";
    fontsize=10;
    arr [label="NAND 存储阵列\n原始误码 RBER 约 1e-2", fillcolor="#FDECEA", color="#B03A2E"];
    od  [label="On-die ECC\n片上硬件纠 1~4 位", fillcolor="#FFF4E0", color="#D55E00"];
    ifc [label="芯片输出接口\n残留误码约 1e-5", fillcolor="#E8F5EE", color="#009E73"];
  }
  subgraph cluster_ctl {
    label="主控 / 控制器";
    style="dashed";
    color="#999999";
    fontsize=10;
    ldpc [label="主控 ECC（LDPC 软判决）\n再纠一批错误", fillcolor="#EAF2F8", color="#0072B2"];
    host [label="交给主机\n误码约 1e-15", fillcolor="#E8F5EE", color="#009E73"];
  }
  arr -> od [label=" 读出"];
  od -> ifc [label=" 已纠正"];
  ifc -> ldpc [label=" 交付主控"];
  ldpc -> host [label=" 兜底"];
}
"""

def _hamming_overhead(output_dir: Path | None) -> Path:
    """1.2 Hamming 校验开销：最小校验位数 r 与冗余占比随数据位宽 k 的变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    ks = np.arange(1, 257)
    rs = np.array([next(r for r in range(1, 12) if 2 ** r >= k + r + 1) for k in ks])

    ax1.step(ks, rs, where="post", color=PRIMARY, lw=1.9, label="最小校验位数 $r$")
    ax1.plot(ks, np.log2(ks + 1), ls="--", color=GREY, lw=1.2, label="$\\log_2(k+1)$ 参考线")
    for k in (4, 8, 16, 32, 64, 128):
        ax1.plot([k], [rs[k - 1]], "o", color=SECONDARY, ms=5)
    ax1.annotate("$k$=4 时 $r$=3\n$2^3$=8 与 $k+r+1$=8 刚好", xy=(4, 3), xytext=(1.15, 8.4),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xscale("log")
    ax1.set_xlim(1, 256)
    ax1.set_ylim(0, 10)
    ax1.set_xlabel("数据位数 $k$（对数刻度）")
    ax1.set_ylabel("最小校验位数 $r$")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower right", frameon=False, fontsize=8.0)
    ax1.set_title("数据位翻倍，校验位只加约 1 位", fontsize=10)

    ratio = rs / (ks + rs) * 100
    ax2.plot(ks, ratio, color=ACCENT, lw=1.9)
    for k, off in ((4, (6, 6)), (16, (6, 8)), (64, (-10, 12)), (256, (-62, 10))):
        v = ratio[k - 1]
        ax2.plot([k], [v], "o", color=ACCENT, ms=5)
        ax2.annotate("%d 位：%.0f%%" % (k, v), xy=(k, v), xytext=off, textcoords="offset points",
                     fontsize=8.2, color="#333333")
    ax2.set_xscale("log")
    ax2.set_xlim(1, 256)
    ax2.set_ylim(0, 55)
    ax2.set_xlabel("数据位数 $k$（对数刻度）")
    ax2.set_ylabel("校验位占比 $r/(k+r)$ (%)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("数据越宽，校验位占比越低", fontsize=10)
    return save(fig, "4.37.5", "hamming-overhead", output_dir)


def _on_die_ecc_split(output_dir: Path | None) -> Path:
    """1.4 On-die ECC 与主控 ECC 的分工：芯片内先纠一遍，主控再用强码兜底。"""
    return save_dot(ON_DIE_DOT, "4.37.5", "on-die-ecc-split", output_dir)


def _march_c_faults(output_dir: Path | None) -> Path:
    """2.2 March C-：六个元素的扫描方向、每格操作与能检出的故障（与正文公式一致）。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=9.4, height=4.6)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("March C- 的六个元素：每个元素都把全部 $N$ 个地址扫一遍", fontsize=10.5)

    rows = [
        ("M0", "up", "w0", "初始化：全阵列写 0（不检出故障）"),
        ("M1", "up", "r0, w1", "SAF：固定为 0 的格读不出 0；TF：0 到 1 翻不动"),
        ("M2", "up", "r1, w0", "SAF：固定为 1 的格读不出 1；TF：1 到 0 翻不动"),
        ("M3", "up", "r0, w1", "CF：邻居写 1 时被带偏（反相/状态耦合）"),
        ("M4", "up", "r1, w0", "CF：邻居写 0 时被带偏"),
        ("M5", "down", "r0", "SAF：降序再确认一遍 0；部分耦合"),
    ]
    x0, x1 = 1.15, 3.15
    ax.text(0.35, 6.62, "元素", ha="center", va="center", fontsize=9.0, color="#555555")
    ax.text((x0 + x1) / 2, 6.62, "扫描方向", ha="center", va="center", fontsize=9.0, color="#555555")
    ax.text(4.45, 6.62, "每格操作", ha="center", va="center", fontsize=9.0, color="#555555")
    ax.text(5.55, 6.62, "能检出的故障", ha="left", va="center", fontsize=9.0, color="#555555")

    for i, (name, d, ops, fault) in enumerate(rows):
        y = 5.9 - i * 0.88
        ax.text(0.35, y, name, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#333333")
        if d == "up":
            ax.annotate("", xy=(x1, y), xytext=(x0, y),
                        arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.8))
        else:
            ax.annotate("", xy=(x0, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
        ax.text(x0 - 0.1, y, "0", ha="right", va="center", fontsize=7.2, color=GREY)
        ax.text(x1 + 0.1, y, "N-1", ha="left", va="center", fontsize=7.2, color=GREY)
        ax.add_patch(Rectangle((3.65, y - 0.26), 1.6, 0.52, facecolor="#FFF4E0",
                               edgecolor=ORANGE, lw=1.0))
        ax.text(4.45, y, ops, ha="center", va="center", fontsize=8.8, color="#333333")
        ax.text(5.55, y, fault, ha="left", va="center", fontsize=8.6, color="#333333")

    ax.text(6.2, 0.38,
            "每趟扫 $N$ 格、共 6 趟：时间随容量线性增长（复杂度 $O(N)$）；"
            "覆盖率 SAF/TF 100%、CF 约 98%，NPSF 需另配邻域图案。",
            ha="center", va="center", fontsize=8.6, color="#333333")
    return save(fig, "4.37.5", "march-c-faults", output_dir)


def _mbist_architecture(output_dir: Path | None) -> Path:
    """2.3 MBIST 架构：图形生成、地址计数、比较器、诊断逻辑与失效地址表。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=9.4, height=4.6)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.3)
    ax.axis("off")
    ax.set_title("MBIST：自动生成测试图形、逐地址比对，把失效地址记下来交给冗余修复", fontsize=10.5)

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.6, lw=1.2):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    def arrow(p0, p1, color="#333333", lw=1.2, ls="-", label=None, off=(0, 0.12), fs=7.8):
        ax.annotate("", xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls))
        if label:
            ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], label,
                    ha="center", va="center", fontsize=fs, color=color)

    box(0.3, 4.2, 2.1, 0.95, "控制器状态机\n按 March 步骤推进", fc="#FFF4E0", ec=ORANGE)
    box(3.1, 4.95, 2.35, 0.8, "测试图形生成器\n写 0 / 写 1 序列")
    box(3.1, 3.75, 2.35, 0.8, "地址计数器\n递增 / 递减")
    box(6.5, 3.9, 2.3, 1.75, "存储器阵列\nSRAM / DRAM", fc="#F7FAFC", lw=1.6)
    box(6.5, 2.1, 2.3, 0.8, "比较器\n读回值与期望值比对", fc="#E8F5EE", ec=GREEN)
    box(9.6, 2.1, 2.2, 0.8, "故障诊断逻辑\n记下失效地址")
    box(9.6, 0.65, 2.2, 0.8, "失效地址表\n(row, col)", fc="#FDECEA", ec=SECONDARY)
    box(6.5, 0.55, 2.3, 0.85, "交给冗余修复\n备用行/列替换", fc="#E8F5EE", ec=GREEN)

    arrow((2.4, 5.05), (3.1, 5.25), color=ORANGE, lw=1.0, ls="--")
    arrow((2.4, 4.4), (3.1, 4.1), color=ORANGE, lw=1.0, ls="--")
    arrow((5.45, 5.25), (6.5, 5.05), label="写数据")
    arrow((5.45, 4.15), (6.5, 4.45), label="地址")
    arrow((7.65, 3.9), (7.65, 2.9), color=GREEN, label="读回数据", off=(0.75, 0))
    arrow((8.8, 2.5), (9.6, 2.5))
    ax.text(9.2, 3.08, "不一致 = 失效", ha="center", va="center", fontsize=7.4, color="#333333")
    arrow((10.7, 2.1), (10.7, 1.45), label="(row, col)", off=(0.65, 0))
    arrow((9.6, 1.05), (8.8, 0.98), color=GREEN, label="修复输入", off=(0, 0.22))

    ax.text(6.1, 5.95, "橙色虚线 = 控制器按算法步下发：哪一趟、哪个方向、读还是写",
            ha="center", va="center", fontsize=8.2, color=ORANGE)
    return save(fig, "4.37.5", "mbist-fail-log-arch", output_dir)


def _redundancy_matching(output_dir: Path | None) -> Path:
    """2.4 冗余分配：失效单元与备用行/列的二分图匹配，选最少的备用资源。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=8.8, height=4.4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("冗余分配 = 二分图匹配：每个失效单元连到能盖住它的备用行或备用列", fontsize=10.2)

    fails = [("失效 A", "(37, 12)", 4.7), ("失效 B", "(37, 40)", 3.1), ("失效 C", "(52, 12)", 1.5)]
    spares = [("备用行 R37", 5.0, "row"), ("备用行 R52", 3.4, "row"), ("备用列 C12", 1.5, "col")]
    edges = [(0, 0), (0, 2), (1, 0), (2, 1), (2, 2)]
    matched = {(0, 0), (1, 0), (2, 2)}

    xl, xr = 2.7, 6.5
    ax.text(xl - 0.75, 5.62, "失效单元（行, 列）", ha="center", va="center", fontsize=9.2, color="#555555")
    ax.text(xr + 0.85, 5.62, "备用资源", ha="center", va="center", fontsize=9.2, color="#555555")

    for i, j in edges:
        y1 = fails[i][2]
        y2 = spares[j][1]
        if (i, j) in matched:
            ax.plot([xl, xr], [y1, y2], color=ORANGE, lw=2.0, zorder=1)
        else:
            ax.plot([xl, xr], [y1, y2], color=GREY, lw=1.0, ls="--", zorder=1)

    for name, addr, y in fails:
        ax.add_patch(Rectangle((xl - 1.5, y - 0.42), 1.5, 0.84, facecolor="#FDECEA",
                               edgecolor=SECONDARY, lw=1.4, zorder=2))
        ax.text(xl - 0.75, y + 0.17, name, ha="center", va="center", fontsize=8.6, color=SECONDARY)
        ax.text(xl - 0.75, y - 0.19, addr, ha="center", va="center", fontsize=8.4, color=SECONDARY)

    for name, y, kind in spares:
        fc, ec = ("#FFF4E0", ORANGE) if kind == "row" else ("#E8F5EE", GREEN)
        ax.add_patch(Rectangle((xr, y - 0.42), 1.7, 0.84, facecolor=fc, edgecolor=ec,
                               lw=1.4, zorder=2))
        ax.text(xr + 0.85, y, name, ha="center", va="center", fontsize=8.8, color="#333333")

    ax.annotate("行覆盖：R37 盖住 A、B", xy=(xr, 4.85), xytext=(xr + 2.0, 4.85),
                fontsize=8.2, color=ORANGE, va="center",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("列覆盖：C12 盖住 C", xy=(xr, 1.65), xytext=(xr + 2.0, 1.65),
                fontsize=8.2, color=GREEN, va="center",
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(5.0, 0.5,
            "实线 = 选中的匹配：R37 + C12 两个备用资源盖住 3 个失效单元；"
            "另一解 R37 + R52 同样省。盖不住时只能降级或报废。",
            ha="center", va="center", fontsize=8.4, color="#333333")
    return save(fig, "4.37.5", "redundancy-matching", output_dir)


def _sram_repair_walk(output_dir: Path | None) -> Path:
    """走一遍：第 37 行第 12 列失效，MBIST 记录、判行失效烧熔丝、复测通过。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(3, width=3.1, height=3.5)
    ncol, nrow = 6, 4
    w, h = 0.62, 0.5
    y_spare = -1.15
    titles = [
        "1 MBIST：记录失效地址",
        "2 判为行失效：备用行覆盖、烧熔丝",
        "3 复测：再跑 March C-",
    ]

    for k, ax in enumerate(axes):
        ax.set_xlim(-0.75, ncol * w + 0.68)
        ax.set_ylim(-2.15, nrow * h + 0.55)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(titles[k], fontsize=9.2)

        for r in range(nrow):
            for c in range(ncol):
                fc, ec, lw = "#EAF2F8", PRIMARY, 0.7
                if r == 2 and c in (0, 3) and k in (0, 1):
                    fc, ec, lw = "#FDECEA", SECONDARY, 1.6
                if k == 2:
                    if r == 2:
                        fc, ec, lw = "#EEEEEE", GREY, 0.7
                    else:
                        fc, ec, lw = "#E8F5EE", GREEN, 0.7
                ax.add_patch(Rectangle((c * w, r * h), w, h, facecolor=fc, edgecolor=ec, lw=lw))

        # 第 37 行（从下往上数第 3 行）与两处失效格标注
        ax.text(-0.1, 2 * h + h / 2, "行 37", ha="right", va="center", fontsize=7.6, color="#333333")
        if k in (0, 1):
            ax.text(0.5 * w, 2 * h + h / 2, "坏", ha="center", va="center", fontsize=7.0, color=SECONDARY)
            ax.text(3.5 * w, 2 * h + h / 2, "坏", ha="center", va="center", fontsize=7.0, color=SECONDARY)
        else:
            ax.text(ncol * w / 2, 2 * h + h / 2, "行 37 已屏蔽", ha="center", va="center",
                    fontsize=7.4, color=GREY,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85))
        ax.text(0.5 * w, -0.14, "列 12", ha="center", va="top", fontsize=7.2, color="#555555")
        ax.text(3.5 * w, -0.14, "列 40", ha="center", va="top", fontsize=7.2, color="#555555")

        # 备用行
        sp_fc, sp_ec = ("#F4F4F4", GREY) if k == 0 else (("#FFF4E0", ORANGE) if k == 1 else ("#E8F5EE", GREEN))
        for c in range(ncol):
            ax.add_patch(Rectangle((c * w, y_spare), w, h, facecolor=sp_fc, edgecolor=sp_ec, lw=0.9))
        sp_txt = ["备用行 SR0（未启用）", "备用行 SR0 顶替", "备用行 SR0 顶替"][k]
        ax.text(ncol * w / 2, y_spare - 0.16, sp_txt, ha="center", va="top", fontsize=7.4,
                color="#555555" if k == 0 else (ORANGE if k == 1 else GREEN))

        if k == 1:
            ax.annotate("", xy=(ncol * w + 0.1, y_spare + h / 2), xytext=(ncol * w + 0.1, 2 * h + h / 2),
                        arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.5))

        if k == 0:
            ax.text(ncol * w / 2, -1.86, "失效地址 (37, 12)、(37, 40)", ha="center", va="center",
                    fontsize=7.8, color=SECONDARY)
        elif k == 1:
            ax.text(ncol * w / 2, -1.9, "同行多处失效判为行失效\n熔丝记录：37 换到 SR0", ha="center",
                    va="center", fontsize=7.6, color="#333333")
        else:
            ax.text(ncol * w / 2, -1.86, "再跑 March C-：无失效，修复通过", ha="center", va="center",
                    fontsize=7.8, color=GREEN)
    return save(fig, "4.37.5", "sram-repair-walk", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(FLOW_DOT, "4.37.5", "memory-test-flow", output_dir),
        _fault_models(output_dir),
        _hamming_overhead(output_dir),
        _on_die_ecc_split(output_dir),
        _march_c_faults(output_dir),
        _mbist_architecture(output_dir),
        _redundancy_matching(output_dir),
        _sram_repair_walk(output_dir),
    ]
