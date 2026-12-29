"""4.48 MEMS 概述与工艺：体硅湿法腐蚀与表面微加工释放流程。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["4.48"]


def _bulk_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, axes = plt.subplots(1, 4, figsize=(11.0, 3.0))
    depths = [0.0, 0.85, 1.7, 2.55]
    titles = ["① 开掩模窗口", "② 腐蚀开始", "③ {111} 面拦住", "④ 自停止成 V 槽"]

    for ax, depth, title in zip(axes, depths, titles):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.add_patch(Rectangle((0.5, 1.0), 9.0, 3.6, facecolor="#E6E6E6",
                               edgecolor="#555555", linewidth=1.0))
        ax.text(5, 0.5, "硅衬底 (100)", ha="center", fontsize=8.5, color="#555555")
        ax.text(5, 5.7, title, ha="center", fontsize=9.5, color="#333333")

        # 掩模层，中间留窗口
        ax.add_patch(Rectangle((0.5, 4.6), 2.9, 0.28, facecolor="#F0E442",
                               edgecolor="#B8860B", linewidth=0.9))
        ax.add_patch(Rectangle((6.6, 4.6), 2.9, 0.28, facecolor="#F0E442",
                               edgecolor="#B8860B", linewidth=0.9))

        if depth > 0:
            ax.add_patch(
                plt.Polygon(
                    [(3.4, 4.6), (5.0, 4.6 - depth * 1.35), (6.6, 4.6)],
                    closed=True, facecolor="white", edgecolor=SECONDARY, linewidth=1.4,
                )
            )

        if depth >= 1.7:
            ax.annotate(
                "54.74°", xy=(5.75, 4.05), xytext=(7.0, 3.4),
                fontsize=8, color=SECONDARY,
                arrowprops={"arrowstyle": "-", "color": SECONDARY, "lw": 0.9},
            )
            ax.text(3.05, 3.4, "{111}\n侧壁", fontsize=7.8, color=SECONDARY, ha="center")

    for i in range(3):
        fig.add_artist(
            FancyArrowPatch(
                (axes[i].get_position().x1 + 0.004, 0.5),
                (axes[i + 1].get_position().x0 - 0.004, 0.5),
                transform=fig.transFigure, arrowstyle="-|>", color="#777777",
                linewidth=1.2, mutation_scale=10,
            )
        )

    fig.text(0.5, 0.02, "腐蚀沿 <100> 快速推进，遇到 {111} 面几乎停止；开口越宽，槽越深。",
             ha="center", fontsize=8.5, color="#555555")
    return save_svg(fig, "4.48", "mems-bulk-flow", output_dir)


def _surface_flow(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, Rectangle

    fig, axes = plt.subplots(5, 1, figsize=(7.6, 7.4))
    titles = [
        "① 沉积牺牲层（SiO₂）",
        "② 刻出锚点窗口",
        "③ 沉积结构层（多晶硅）",
        "④ 刻出梁的形状",
        "⑤ 腐蚀牺牲层，结构释放",
    ]

    for i, (ax, title) in enumerate(zip(axes, titles)):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 3.0)
        ax.axis("off")
        ax.text(0.15, 2.62, title, fontsize=9.2, color="#333333")
        ax.add_patch(Rectangle((0.5, 0.45), 9.0, 0.75, facecolor="#E6E6E6",
                               edgecolor="#555555", linewidth=0.9))

        if i in (0, 1, 2, 3):
            # 牺牲层：第 2 步在锚点处开孔
            if i == 1:
                ax.add_patch(Rectangle((0.5, 1.2), 1.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.add_patch(Rectangle((2.1, 1.2), 5.8, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.add_patch(Rectangle((8.5, 1.2), 1.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))
                ax.annotate(
                    "锚点开孔", xy=(1.8, 1.95), xytext=(2.35, 2.35),
                    fontsize=8, color=SECONDARY,
                    arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9},
                )
            else:
                ax.add_patch(Rectangle((0.5, 1.2), 9.0, 0.75, facecolor="#FDE8D7",
                                       edgecolor=SECONDARY, linewidth=0.9))

        if i >= 2:
            if i == 2:
                ax.add_patch(Rectangle((0.5, 1.95), 9.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
            elif i == 3:
                ax.add_patch(Rectangle((1.5, 1.95), 7.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
                ax.text(5.0, 2.42, "梁 / 膜", ha="center", fontsize=8, color=PRIMARY)
            else:
                ax.add_patch(Rectangle((1.5, 1.95), 7.0, 0.45, facecolor="#DCEBF7",
                                       edgecolor=PRIMARY, linewidth=1.0))
                ax.add_patch(Rectangle((1.5, 1.2), 0.35, 0.75, facecolor="#CCCCCC",
                                       edgecolor="#555555", linewidth=0.8))
                ax.add_patch(Rectangle((8.15, 1.2), 0.35, 0.75, facecolor="#CCCCCC",
                                       edgecolor="#555555", linewidth=0.8))
                ax.text(5.0, 1.55, "悬空间隙", ha="center", fontsize=8, color=ACCENT)
                ax.annotate("锚点", xy=(1.68, 1.58), xytext=(0.55, 1.78),
                            fontsize=7.8, color="#555555",
                            arrowprops={"arrowstyle": "->", "color": "#777777", "lw": 0.8})
                ax.annotate("锚点", xy=(8.32, 1.58), xytext=(8.62, 1.78),
                            fontsize=7.8, color="#555555",
                            arrowprops={"arrowstyle": "->", "color": "#777777", "lw": 0.8})

    for i in range(4):
        fig.add_artist(
            FancyArrowPatch(
                (0.09, axes[i].get_position().y0 - 0.004),
                (0.09, axes[i + 1].get_position().y1 + 0.004),
                transform=fig.transFigure, arrowstyle="-|>", color="#999999",
                linewidth=1.0, mutation_scale=9,
            )
        )

    fig.text(0.5, 0.01, "最后一步把牺牲层全部腐蚀掉，结构层只靠两端锚点支撑，悬空部分才可动。",
             ha="center", fontsize=8.5, color="#555555")
    return save_svg(fig, "4.48", "mems-surface-flow", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.48）：工艺机理、数据与算例配图
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, arrow, panel_grid, save


def _mems_concept(output_dir: Path | None) -> Path:
    """MEMS 定义：机械结构与电路同片集成，传感器与执行器构成双向机电转换。"""
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax,) = panel_grid(1, width=8.6, height=3.6)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.3)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.15",
                                    facecolor=fc, edgecolor=ec, lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    box(0.3, 3.4, 2.2, 1.0, "机械量\n（力 / 位移 / 压力）", fc="#F4F4F4", ec=GREY, fs=8.5)
    box(3.1, 3.4, 2.1, 1.0, "传感器\n机械 $\\to$ 电", fc="#FDE8D7", ec=SECONDARY)
    box(5.8, 3.4, 2.1, 1.0, "信号处理\n电路")
    box(8.6, 3.4, 2.4, 1.0, "电信号输出\n（读出 / 控制）", fc="#E8F5EE", ec=ACCENT, fs=8.5)
    for x0, x1 in ((2.5, 3.1), (5.2, 5.8), (7.9, 8.6)):
        arrow(ax, (x0, 3.9), (x1, 3.9), color="#555555", lw=1.4)

    box(0.3, 1.0, 2.2, 1.0, "电控制信号", fc="#F4F4F4", ec=GREY, fs=9)
    box(3.1, 1.0, 2.1, 1.0, "执行器\n电 $\\to$ 机械", fc="#FDE8D7", ec=SECONDARY)
    box(5.8, 1.0, 2.1, 1.0, "机械运动\n（位移 / 力）", fc="#E8F5EE", ec=ACCENT, fs=8.5)
    for x0, x1 in ((2.5, 3.1), (5.2, 5.8)):
        arrow(ax, (x0, 1.5), (x1, 1.5), color="#555555", lw=1.4)

    ax.annotate("", xy=(6.85, 2.1), xytext=(6.85, 3.35),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2, ls="--"))
    ax.text(7.0, 2.7, "控制", fontsize=8.5, color=PRIMARY)

    ax.add_patch(Rectangle((0.12, 0.72), 11.1, 3.95, fill=False, ls="--", edgecolor=GREY, lw=1.0))
    ax.text(11.05, 4.98, "同一芯片 / 同一封装", fontsize=8.4, color="#555555", ha="right")
    ax.set_title("MEMS 的定义：机械结构 + 传感器 + 执行器 + 电路集成在一起", fontsize=10)
    return save(fig, "4.48", "mems-concept", output_dir)


def _mems_vs_ic(output_dir: Path | None) -> Path:
    """MEMS 与 IC 的结构差异：IC 是固态平面互连，MEMS 多了可动悬空结构。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(2, width=4.3, height=3.2)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("IC：固态平面结构，无可动部件", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.6), 9.0, 2.6, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.text(5.0, 1.2, "硅衬底 + 晶体管（表面薄层）", ha="center", fontsize=8.5, color="#555555")
    for y, w in ((3.3, 8.6), (3.75, 7.4), (4.2, 6.2)):
        ax.add_patch(Rectangle((0.7 + (8.6 - w) / 2, y), w, 0.22, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=0.8))
    ax.text(5.0, 4.75, "多层金属互连（只传电，不承力）", ha="center", fontsize=8.5, color=SECONDARY)
    ax.text(5.0, 5.4, "设计：EDA 自动化；封装：电互连 + 保护", ha="center", fontsize=8.2, color="#333333")

    ax = axes[1]
    ax.set_title("MEMS：多了可动悬空结构", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.6), 9.0, 2.0, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.text(2.2, 1.2, "硅衬底", ha="center", fontsize=8.5, color="#555555")
    ax.add_patch(Rectangle((1.3, 2.6), 0.5, 0.85, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((8.2, 2.6), 0.5, 0.85, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((1.8, 3.25), 6.4, 0.25, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.2))
    ax.text(5.0, 3.72, "可动结构（梁 / 膜 / 质量块）", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("悬空间隙", xy=(5.0, 2.95), xytext=(5.0, 2.15), ha="center", fontsize=8.5, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.text(5.0, 1.55, "封装：机械自由度 / 真空 / 气密", ha="center", fontsize=8.2, color="#333333")
    ax.text(5.0, 5.4, "设计：FEM + 电路协同；可靠性含疲劳、粘连", ha="center", fontsize=8.2, color="#333333")

    fig.text(0.5, 0.01, "两者共享光刻、刻蚀、沉积工艺平台，但 MEMS 必须把结构“解放”出来能动能感。",
             ha="center", fontsize=8.5, color="#555555")
    return save(fig, "4.48", "mems-vs-ic", output_dir)


def _market(output_dir: Path | None) -> Path:
    """MEMS 市场规模柱状图（数据取自 2.4 节表格：120/150/200/300 亿美元）。"""
    from matplotlib.patches import Patch

    fig, (ax,) = panel_grid(1, width=6.8, height=3.4)
    years = ["2015", "2020", "2025\n（预估）", "2030\n（预估）"]
    vals = [120, 150, 200, 300]
    colors = [PRIMARY, PRIMARY, SKY, SKY]
    bars = ax.bar(years, vals, color=colors, width=0.55, edgecolor="#333333", lw=0.8)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 8, "%d" % v, ha="center", fontsize=9.5, color="#222222")
    ax.set_ylim(0, 350)
    ax.set_xlabel("年份")
    ax.set_ylabel("全球 MEMS 市场规模（亿美元）")
    ax.grid(True, axis="y", ls="--")
    ax.legend(handles=[Patch(facecolor=PRIMARY, label="实际"), Patch(facecolor=SKY, label="预估")],
              loc="upper left", frameon=False)
    ax.set_title("MEMS 市场规模：2015 到 2030 约增长 2.5 倍", fontsize=10)
    return save(fig, "4.48", "mems-market", output_dir)


def _bulk_vs_surface(output_dir: Path | None) -> Path:
    """体硅（凿木头）与表面微加工（垫蜡做悬空件）的结构差异。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(2, width=4.3, height=3.3)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("体硅微加工：从衬底里挖掉一大块", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.6), 9.0, 4.4, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.add_patch(plt_polygon([(3.0, 5.0), (7.0, 5.0), (5.0, 2.17)], facecolor="white",
                             edgecolor=SECONDARY, lw=1.3))
    ax.text(5.0, 4.05, "V 形槽 / 深腔", ha="center", fontsize=8.5, color="#333333")
    ax.annotate("侧壁 {111} 面\n与表面成 54.74°", xy=(5.75, 3.85), xytext=(7.2, 3.2), fontsize=8.0,
                color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(2.1, 1.3, "衬底本体被去掉\n深度 10~500 μm", fontsize=8.4, color="#555555")

    ax = axes[1]
    ax.set_title("表面微加工：表面叠层，抽掉牺牲层", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.6), 9.0, 1.4, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((1.3, 2.0), 0.5, 0.95, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((8.2, 2.0), 0.5, 0.95, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
    ax.add_patch(Rectangle((1.8, 2.7), 6.4, 0.25, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.2))
    ax.text(5.0, 3.25, "结构层（多晶硅 / 金属）", ha="center", fontsize=8.4, color=PRIMARY)
    ax.annotate("悬空间隙（牺牲层已被腐蚀）", xy=(5.0, 2.35), xytext=(5.0, 1.55), ha="center",
                fontsize=8.2, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.text(1.55, 3.5, "锚点", ha="center", fontsize=8.0, color="#555555")
    ax.text(5.0, 0.85, "衬底基本不动；结构层厚 0.5~10 μm", ha="center", fontsize=8.4, color="#555555")

    fig.text(0.5, 0.01, "体硅像从整块木头里凿凹槽和薄壁；表面微加工像先垫一层可溶的蜡，再在上面做零件，最后把蜡化掉。",
             ha="center", fontsize=8.5, color="#555555")
    return save(fig, "4.48", "mems-bulk-vs-surface", output_dir)


def plt_polygon(points, **kw):
    from matplotlib.patches import Polygon

    return Polygon(points, closed=True, **kw)


def _bosch_cycle(output_dir: Path | None) -> Path:
    """Bosch 工艺：刻蚀（SF6）-钝化（C4F8）交替循环，侧壁留下扇贝纹（替代正文 ASCII 循环示意）。"""
    from matplotlib.patches import Rectangle

    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10.2, 5.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 0.9], hspace=0.42)
    tops = [fig.add_subplot(gs[0, i]) for i in range(4)]
    bottom = fig.add_subplot(gs[1, :])

    titles = [
        "① 刻蚀：SF$_6$（10~15 s）",
        "② 钝化：C$_4$F$_8$（7~10 s）",
        "③ 再刻蚀：底部先打开",
        "④ 循环 N 轮：形成深槽",
    ]
    notes = [
        "各向同性：向下也向两侧",
        "侧壁与底部镀氟碳聚合物",
        "侧壁被保护，只刻底部",
        "每轮留下 50~200 nm 扇贝纹",
    ]
    depths = [0.9, 0.9, 1.7, 3.2]

    def cavity(depth):
        cx, w = 5.0, 4.0
        xs = np.linspace(cx - w / 2, cx + w / 2, 100)
        ys = 4.5 - depth * np.sqrt(np.clip(1 - ((xs - cx) / (w / 2)) ** 2, 0, 1))
        return xs, ys

    for ax, title, note, depth in zip(tops, titles, notes, depths):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.2)
        ax.axis("off")
        ax.set_title(title, fontsize=9.6)
        ax.add_patch(Rectangle((0.5, 0.4), 9.0, 4.1, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
        ax.add_patch(Rectangle((0.5, 4.5), 2.5, 0.28, facecolor="#F0E442", edgecolor="#B8860B", lw=0.8))
        ax.add_patch(Rectangle((7.0, 4.5), 2.5, 0.28, facecolor="#F0E442", edgecolor="#B8860B", lw=0.8))
        xs, ys = cavity(depth)
        if depth < 3.0:
            ax.fill(np.concatenate([[3.0], xs, [7.0]]), np.concatenate([[4.5], ys, [4.5]]),
                    facecolor="white", edgecolor=PRIMARY, lw=1.2)
        else:
            ax.add_patch(plt_polygon([(3.0, 4.5), (3.35, 0.8), (6.65, 0.8), (7.0, 4.5)],
                                     facecolor="white", edgecolor=PRIMARY, lw=1.2))
            ax.annotate("侧壁放大\n见下图", xy=(3.35, 2.2), xytext=(1.2, 1.6), fontsize=8.0,
                        color="#333333", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
        if depth == 0.9 and "①" in title:
            pass
        if "②" in title:
            ax.plot(np.concatenate([[3.0], xs, [7.0]]), np.concatenate([[4.5], ys, [4.5]]),
                    color=ORANGE, lw=3.0, solid_capstyle="round")
            ax.annotate("氟碳聚合物", xy=(3.7, 3.95), xytext=(0.9, 2.4), fontsize=8.2, color=ORANGE,
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
        if "③" in title:
            left = xs < 4.1
            right = xs > 5.9
            for mask in (left, right):
                ax.plot(xs[mask], ys[mask], color=ORANGE, lw=3.0, solid_capstyle="round")
            ax.annotate("侧壁受保护", xy=(3.15, 3.65), xytext=(0.5, 1.8), fontsize=8.0, color=ORANGE,
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
            ax.annotate("底部继续刻", xy=(5.0, 2.85), xytext=(5.4, 1.35), ha="center", fontsize=8.0,
                        color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
        ax.text(5.0, 0.15, note, ha="center", fontsize=8.0, color="#555555")

    # 下图：侧壁扇贝纹放大
    ax = bottom
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    ax.axis("off")
    ax.set_title("侧壁剖面放大：每个“刻蚀-钝化”周期留下一层扇贝纹", fontsize=10)
    y = np.linspace(0.4, 3.6, 1200)
    period = 0.8
    phase = (y - 0.4) / period
    x_wall = 4.0 + 0.35 * np.abs(np.sin(np.pi * phase))
    ax.fill_betweenx(y, x_wall, 8.8, color="#E6E6E6", lw=0)
    ax.plot(x_wall, y, color=PRIMARY, lw=1.4)
    ax.axvline(4.0, color=GREY, ls="--", lw=1.0)
    ax.text(0.35, 3.35, "深槽（空）", fontsize=9, color="#555555")
    ax.text(7.4, 3.15, "硅侧壁", fontsize=9, color="#555555")
    ax.annotate("", xy=(4.0, 1.6), xytext=(4.35, 1.6),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.annotate("扇贝纹深度 50~200 nm", xy=(4.25, 1.9), xytext=(5.4, 2.55), fontsize=8.5, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("", xy=(3.72, 1.2), xytext=(3.72, 2.0),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(0.35, 1.5, "每轮一层（约 17 s）", fontsize=8.5, color=ORANGE)
    ax.text(0.35, 0.75, "垂直基准：侧壁倾角 89°~90°", fontsize=8.5, color="#555555")
    ax.text(5.3, 3.6, "深宽比 10:1~30:1", fontsize=8.5, color="#333333")

    return save(fig, "4.48", "mems-bosch-cycle", output_dir)


def _loading_effect(output_dir: Path | None) -> Path:
    """负载效应曲线：R_etch = R0 / (1 + alpha A_exposed)；alpha 为示意取值（正文未给数值）。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.6)
    area = np.linspace(0, 5, 400)
    r0 = 20.0
    for alpha, c, lab in ((0.2, PRIMARY, r"$\alpha=0.2$"), (0.5, ORANGE, r"$\alpha=0.5$"), (1.0, PURPLE, r"$\alpha=1.0$")):
        ax.plot(area, r0 / (1 + alpha * area), color=c, lw=1.8, label=lab)
    ax.axhline(r0, color=GREY, ls="--", lw=1.0)
    ax.text(0.05, r0 + 0.7, r"$R_0$：小面积极限速率（约 20 μm/min）", ha="left", fontsize=8.6, color="#555555")
    ax.annotate("面积越大，速率掉得越多", xy=(3.0, r0 / (1 + 0.5 * 3.0)), xytext=(2.3, 14.5),
                fontsize=9, color="#333333", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.9))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 25)
    ax.set_xlabel(r"暴露面积 $A_{exposed}$（相对单位）")
    ax.set_ylabel(r"刻蚀速率 $R_{etch}$ (μm/min)")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower left")
    ax.set_title(r"负载效应：$R_{etch}=R_0/(1+\alpha A_{exposed})$", fontsize=10)
    return save(fig, "4.48", "mems-loading-effect", output_dir)


def _drie_example(output_dir: Path | None) -> Path:
    """算一遍：5 μm 宽、100 μm 深槽，10 μm/min 刻蚀速率、每轮 17 s，约 10 min / 35 轮。"""
    from matplotlib.patches import Rectangle

    fig, (ax, ax2) = panel_grid(2, width=4.0, height=3.3, width_ratios=[1.0, 1.35])

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.set_title("目标结构：5 μm 宽、100 μm 深", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.4), 9.0, 5.0, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((4.75, 0.4), 0.3, 5.0, facecolor="white", edgecolor=PRIMARY, lw=1.0))
    ax.add_patch(Rectangle((0.5, 5.4), 4.25, 0.3, facecolor="#F0E442", edgecolor="#B8860B", lw=0.8))
    ax.add_patch(Rectangle((5.05, 5.4), 4.45, 0.3, facecolor="#F0E442", edgecolor="#B8860B", lw=0.8))
    ax.text(1.9, 0.75, "硅衬底", fontsize=8.5, color="#555555")
    ax.annotate("", xy=(4.75, 5.88), xytext=(5.05, 5.88),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(5.15, 5.95, "宽 5 μm", fontsize=8.5, color=SECONDARY, va="bottom")
    ax.annotate("", xy=(6.2, 0.4), xytext=(6.2, 5.4),
                arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(6.4, 2.7, "深 100 μm", fontsize=8.5, color=SECONDARY, rotation=90, va="center")
    ax.text(2.2, 2.9, "深宽比\n100 / 5 = 20:1\n（典型 10:1~30:1 内）", fontsize=8.2, color="#333333", ha="center")

    t = np.linspace(0, 12, 100)
    ax2.plot(t, 10 * t, color=PRIMARY, lw=2.0, label=r"$d = 10\,\mu m/min \times t$")
    ax2.axhline(100, color=GREY, ls="--", lw=1.0)
    ax2.plot([10], [100], "o", color=SECONDARY, ms=6)
    ax2.annotate("10 min：100 μm", xy=(10, 100), xytext=(6.2, 118), fontsize=9, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.6, 40, "600 s / 17 s 约 35 轮\n侧壁约 35 层扇贝纹", fontsize=8.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF4E0", edgecolor=ORANGE, lw=0.8))
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 135)
    ax2.set_xlabel("刻蚀时间 (min)")
    ax2.set_ylabel("槽深 (μm)")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax2.set_title("按 10 μm/min 线性推进", fontsize=10)
    return save(fig, "4.48", "mems-drie-example", output_dir)


def _stiction(output_dir: Path | None) -> Path:
    """粘连机理：湿法释放干燥时毛细力把梁拉向衬底，干法/临界点干燥则保持悬空。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(2, width=4.3, height=3.2)
    titles = ["湿法释放后干燥：液膜把梁吸下去", "干法释放 / 临界点干燥：梁保持悬空"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.add_patch(Rectangle((0.5, 0.6), 9.0, 1.0, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
        ax.add_patch(Rectangle((1.3, 1.6), 0.5, 0.9, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
        ax.add_patch(Rectangle((8.2, 1.6), 0.5, 0.9, facecolor="#CCCCCC", edgecolor="#555555", lw=0.8))
        ax.text(5.0, 0.95, "衬底", ha="center", fontsize=8.5, color="#555555")

    ax = axes[0]
    x = np.linspace(1.8, 8.2, 300)
    sag = 1.64 + (2.5 - 1.64) * ((x - 5.0) / 3.2) ** 2
    ax.fill_between(x, 1.6, sag, color=SKY, alpha=0.35, lw=0)
    ax.fill_between(x, sag, sag + 0.18, color="#DCEBF7", edgecolor=PRIMARY, lw=1.2)
    for xa in (3.2, 6.8):
        ya = sag[int(np.argmin(np.abs(x - xa)))] + 0.18
        arrow(ax, (xa, 2.85), (xa, ya + 0.06), color=SECONDARY, lw=1.5)
    ax.text(5.0, 3.45, "毛细力 $F_{capillary}$ 把梁往下拉", ha="center", fontsize=8.8, color=SECONDARY)
    ax.annotate("残留液膜", xy=(3.2, 1.7), xytext=(0.65, 2.95), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(5.0, 2.28, "梁被吸住并粘在衬底", ha="center", fontsize=8.4, color="#333333")
    ax.annotate("", xy=(2.35, 1.6), xytext=(2.35, 2.2),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=0.9))
    ax.text(2.5, 1.72, "间隙 $d$ 很小", fontsize=8.0, color="#555555")

    ax = axes[1]
    ax.add_patch(Rectangle((1.8, 2.5), 6.4, 0.18, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.2))
    ax.annotate("", xy=(2.35, 1.6), xytext=(2.35, 2.48),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=0.9))
    ax.text(2.5, 1.95, "间隙 $d$ 保留", fontsize=8.0, color="#555555")
    ax.text(5.0, 3.45, "没有液体：无液气界面，毛细力为零", ha="center", fontsize=8.8, color=ACCENT)
    ax.text(6.4, 2.0, "结构保持悬空", ha="center", fontsize=9, color=ACCENT)

    fig.text(0.5, 0.01, "毛细力正比于结构面积、反比于间隙平方：间隙减半，拉力变成 4 倍。",
             ha="center", fontsize=8.5, color="#555555")
    return save(fig, "4.48", "mems-stiction", output_dir)


def _liga_steps(output_dir: Path | None) -> Path:
    """LIGA 三步流程剖面：X 射线光刻厚胶、电铸金属、注塑复制。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(3, width=3.5, height=3.3)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.2)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("L：深度 X 射线光刻", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.5), 9.0, 0.9, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    ax.add_patch(Rectangle((0.5, 1.4), 9.0, 3.2, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.0))
    for x0 in (2.2, 6.0):
        ax.add_patch(Rectangle((x0, 1.4), 1.8, 3.2, facecolor="#F7C6A8", edgecolor="none"))
    for x0, x1 in ((0.5, 2.2), (4.0, 6.0), (7.8, 9.5)):
        ax.add_patch(Rectangle((x0, 4.75), x1 - x0, 0.3, facecolor="#555555", edgecolor="none"))
    for xa in (2.8, 3.1, 6.6, 6.9):
        arrow(ax, (xa, 5.55), (xa, 4.8), color=PURPLE, lw=1.4)
    ax.text(5.0, 5.95, "同步辐射 X 射线", ha="center", fontsize=8.5, color=PURPLE)
    ax.text(0.6, 4.3, "掩模", fontsize=8.0, color="#333333")
    ax.text(0.65, 2.9, "厚 PMMA\n（约 1 mm）", fontsize=8.0, color="#8A4B2A", va="center")
    ax.text(5.0, 0.2, "曝光区深宽比可达 100:1", ha="center", fontsize=8.3, color="#333333")

    ax = axes[1]
    ax.set_title("I：电铸（在胶模具中镀金属）", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.5), 9.0, 0.9, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    for x0, x1 in ((0.5, 2.2), (4.0, 6.0), (7.8, 9.5)):
        ax.add_patch(Rectangle((x0, 1.4), x1 - x0, 3.2, facecolor="#FDE8D7", edgecolor=SECONDARY, lw=1.0))
    for x0 in (2.2, 6.0):
        ax.add_patch(Rectangle((x0, 1.4), 1.8, 3.2, facecolor="#C9C9C9", edgecolor="#333333", lw=1.0))
    ax.text(3.1, 3.0, "金属\nNi/Cu/Au", ha="center", fontsize=8.0, color="#333333")
    ax.text(0.62, 3.0, "胶\n模\n具", fontsize=8.0, color="#8A4B2A", va="center")
    ax.text(5.0, 0.2, "以胶为模，电镀出高深宽比金属件", ha="center", fontsize=8.3, color="#333333")

    ax = axes[2]
    ax.set_title("G：注塑复制（批量生产）", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.4), 9.0, 0.6, facecolor="#E6E6E6", edgecolor="#555555", lw=1.0))
    for x0 in (2.2, 6.0):
        ax.add_patch(Rectangle((x0, 1.0), 1.8, 1.7, facecolor="#C9C9C9", edgecolor="#333333", lw=1.0))
    ax.text(5.0, 1.85, "金属模具", ha="center", fontsize=8.2, color="#333333")
    for x0 in (2.2, 6.0):
        ax.add_patch(Rectangle((x0, 3.3), 1.8, 1.7, facecolor="#DCEBF7", edgecolor=PRIMARY, lw=1.0))
    ax.text(5.0, 4.15, "塑料零件\n（复制品）", ha="center", fontsize=8.2, color=PRIMARY)
    arrow(ax, (5.0, 2.8), (5.0, 3.25), color=ORANGE, lw=1.5)
    ax.text(5.3, 3.02, "注塑", fontsize=8.2, color=ORANGE)
    ax.text(5.0, 5.45, "一件模具，反复注塑", ha="center", fontsize=8.3, color="#333333")
    return save(fig, "4.48", "mems-liga-steps", output_dir)


def _anodic_bond(output_dir: Path | None) -> Path:
    """阳极键合机理：高温高压下 Na+ 向阴极漂移，界面耗尽层形成强电场把玻璃与硅吸紧。"""
    from matplotlib.patches import Rectangle

    fig, (ax,) = panel_grid(1, width=7.6, height=4.0)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_title("阳极键合机理：加热 300~400 °C，加压 500~1000 V", fontsize=10)
    ax.add_patch(Rectangle((0.8, 0.35), 8.0, 0.35, facecolor="#BFBFBF", edgecolor="#555555", lw=0.9))
    ax.text(4.8, 0.52, "阳极（+）", ha="center", va="center", fontsize=8.5, color="#222222")
    ax.add_patch(Rectangle((1.0, 0.7), 7.6, 1.25, facecolor="#D9D9D9", edgecolor="#555555", lw=1.0))
    ax.text(2.1, 1.32, "硅片 Si", fontsize=9, color="#222222")
    ax.add_patch(Rectangle((1.0, 1.95), 7.6, 2.9, facecolor="#DCEBF7", edgecolor="#555555", lw=1.0))
    ax.text(1.15, 4.55, "Pyrex 7740 玻璃", fontsize=9, color="#222222")
    ax.add_patch(Rectangle((1.0, 1.95), 7.6, 0.55, facecolor="#F4C7A8", edgecolor="none"))
    for xa in np.arange(1.5, 8.2, 0.85):
        ax.text(xa, 2.22, "$-$", ha="center", va="center", fontsize=10, color="#8B3A0F")
    ax.text(4.8, 2.75, "耗尽层：固定负电荷（空间电荷区）", ha="center", fontsize=8.5, color="#8B3A0F")
    for xa, ya in ((1.7, 3.35), (2.9, 3.5), (4.1, 3.3), (5.3, 3.55), (6.5, 3.3), (7.6, 3.5)):
        ax.text(xa, ya, "$Na^+$", ha="center", va="center", fontsize=8.5, color=PRIMARY)
        arrow(ax, (xa, ya + 0.18), (xa, ya + 0.5), color=PRIMARY, lw=1.0)
    ax.text(3.5, 4.55, "Na$^+$ 向阴极漂移", fontsize=8.5, color=PRIMARY)
    ax.add_patch(Rectangle((0.8, 4.85), 8.0, 0.35, facecolor="#BFBFBF", edgecolor="#555555", lw=0.9))
    ax.text(4.8, 5.02, "阴极（-）", ha="center", va="center", fontsize=8.5, color="#222222")
    ax.annotate("", xy=(9.35, 5.05), xytext=(9.35, 0.5),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4))
    ax.text(9.55, 2.75, "$V$ = 500~1000 V", fontsize=8.8, color=ORANGE, rotation=90, va="center")
    arrow(ax, (7.9, 3.1), (7.9, 1.2), color=SECONDARY, lw=1.6)
    ax.text(8.32, 2.15, "强电场约 10$^6$ V/cm", fontsize=7.8, color=SECONDARY, rotation=90, va="center")
    ax.text(0.2, 6.35, "界面处强电场把玻璃与硅吸紧，形成 Si-O-Si 共价键，实现气密永久封接。",
            fontsize=8.6, color="#333333")
    return save(fig, "4.48", "mems-anodic-bond", output_dir)


def _cmos_order(output_dir: Path | None) -> Path:
    """Pre / Intra / Post-CMOS 三种集成顺序对比（对应 3.5 节表格）。"""
    from matplotlib.patches import Rectangle

    fig, axes = panel_grid(3, ncols=1, width=7.6, height=1.45)
    rows = [
        ("Pre-CMOS：先做 MEMS，再做 CMOS",
         [("MEMS 工艺（灵活，常需高温）", "#FDE8D7", SECONDARY, 0.2, 4.6),
          ("CMOS 标准工艺", "#DCEBF7", PRIMARY, 5.0, 9.4)],
         "风险：MEMS 结构可能被后续 CMOS 工艺损坏（代表：Sandia SUMMiT）"),
        ("Intra-CMOS：MEMS 与 CMOS 交叉进行",
         [("CMOS 前段", "#DCEBF7", PRIMARY, 0.2, 2.6),
          ("MEMS 模块", "#FDE8D7", SECONDARY, 3.0, 6.4),
          ("CMOS 后段", "#DCEBF7", PRIMARY, 6.8, 9.4)],
         "折中优化，但流程极其复杂，未大规模应用"),
        ("Post-CMOS：先做 CMOS，再做 MEMS（业界主流）",
         [("CMOS 标准工艺（先完成电路）", "#DCEBF7", PRIMARY, 0.2, 5.4),
          ("MEMS 后道（BEOL，温度 < 450 °C）", "#FDE8D7", SECONDARY, 5.8, 9.4)],
         "受 CMOS 热预算约束（< 450 °C）；代表：TI DMD、ADI iMEMS"),
    ]
    for ax, (title, segs, note) in zip(axes, rows):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 1.25)
        ax.axis("off")
        ax.text(0.0, 1.1, title, fontsize=9.8, color="#222222", va="center")
        for label, fc, ec, x0, x1 in segs:
            ax.add_patch(Rectangle((x0, 0.45), x1 - x0, 0.36, facecolor=fc, edgecolor=ec, lw=1.1))
            ax.text((x0 + x1) / 2, 0.63, label, ha="center", va="center", fontsize=8.4, color="#222222")
        for (_, _, _, _, x1), nxt in zip(segs[:-1], segs[1:]):
            arrow(ax, (x1 + 0.02, 0.63), (nxt[3] - 0.02, 0.63), color="#555555", lw=1.2)
        ax.text(0.0, 0.16, note, fontsize=8.3, color="#555555", va="center")
    return save(fig, "4.48", "mems-cmos-order", output_dir)


def _process_compare(output_dir: Path | None) -> Path:
    """五种工艺的结构深度范围与深宽比对比（数据取自 3.6 节表格）。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=3.4)
    data = [
        ("各向异性湿法腐蚀", 10, 500, "10~500 μm", "~1:1", "低", PRIMARY),
        ("DRIE", 10, 500, "10~500 μm", "10:1~30:1", "中", PRIMARY),
        ("表面微加工", 0.5, 10, "0.5~10 μm", "~5:1", "中", PRIMARY),
        ("LIGA", 10, 1000, "10~1000 μm", "~100:1", "极高", SECONDARY),
        ("UV-LIGA", 10, 500, "10~500 μm", "~10:1", "中", PRIMARY),
    ]
    ys = list(range(len(data)))[::-1]
    for y, (name, lo, hi, rng, ar, cost, c) in zip(ys, data):
        ax.hlines(y, lo, hi, color=c, lw=7, alpha=0.85)
        ax.plot([lo, hi], [y, y], "o", color=c, ms=5)
        ax.text(1.03, y, rng, transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color="#333333")
        ax.text(1.42, y, "深宽比 " + ar + "，成本" + cost, transform=ax.get_yaxis_transform(),
                va="center", fontsize=8.5, color="#333333")
    ax.set_xscale("log")
    ax.set_xlim(0.3, 2000)
    ax.set_yticks(ys, [d[0] for d in data])
    ax.set_xlabel("结构深度 (μm，对数刻度)")
    ax.set_title("五种工艺：能做多深、深宽比多高", fontsize=10)
    ax.grid(True, axis="x", which="both", ls="--")
    return save(fig, "4.48", "mems-process-compare", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _bulk_flow(output_dir),
        _surface_flow(output_dir),
        _mems_concept(output_dir),
        _mems_vs_ic(output_dir),
        _market(output_dir),
        _bulk_vs_surface(output_dir),
        _bosch_cycle(output_dir),
        _loading_effect(output_dir),
        _drie_example(output_dir),
        _stiction(output_dir),
        _liga_steps(output_dir),
        _anodic_bond(output_dir),
        _cmos_order(output_dir),
        _process_compare(output_dir),
    ]
