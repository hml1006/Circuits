"""kepu 绘图原语：把全书反复出现的图型封装成一次调用。

所有原语只负责“画到 matplotlib 的 Axes 上”，保存仍走 ``common.save_svg`` /
``common.save_schemdraw`` / ``common.save_dot``，保证中文标签、Okabe-Ito 配色、无时间戳。

用法示意::

    from primitives import timing, panel_grid, save

    def _fig(output_dir):
        fig, axes = panel_grid(2)
        timing(axes[0], [{"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2},
                         {"name": "D", "kind": "bits", "t0": 0, "dt": 1, "seq": "01011"}],
               marks=[(1.5, "采样点")])
        return save(fig, "3.5", "ff-timing", output_dir)
"""

from __future__ import annotations

import math
from typing import Callable, Iterable, Sequence

from common import ACCENT, GRID_COLOR, OKABE_ITO, PRIMARY, SECONDARY, setup_matplotlib

GREY = OKABE_ITO["grey"]
ORANGE = OKABE_ITO["orange"]
SKY = OKABE_ITO["sky_blue"]
GREEN = OKABE_ITO["bluish_green"]
PURPLE = OKABE_ITO["reddish_purple"]
YELLOW = OKABE_ITO["yellow"]


def panel_grid(n: int, ncols: int | None = None, width: float = 4.6, height: float = 3.6, **kw):
    """新建 n 个子图排成的网格，返回 (fig, axes 列表)。多余子图自动隐藏。"""
    plt = setup_matplotlib()
    ncols = ncols or (n if n <= 3 else math.ceil(math.sqrt(n)))
    nrows = math.ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(width * ncols, height * nrows), **kw)
    axes = [axes] if n == 1 else list(axes.flat)
    for ax in axes[n:]:
        ax.set_visible(False)
    return fig, axes[:n]


def save(fig, chapter_id: str, slug: str, output_dir=None):
    """统一保存入口：先紧凑布局，再输出 kepu-<slug>.svg。"""
    from common import save_svg

    fig.tight_layout()
    return save_svg(fig, chapter_id, slug, output_dir)


def point(ax, x, y, text: str, dx: float = 10, dy: float = 10, color: str = "black", arrow: bool = True, fontsize: float = 9):
    """在曲线上标一个点并写说明（偏移单位为屏幕点）。"""
    ax.plot([x], [y], "o", color=color, ms=5)
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=fontsize,
        color=color,
        arrowprops=dict(arrowstyle="->", color=color, lw=0.9) if arrow else None,
    )


# ---------------------------------------------------------------------------
# A4 时序图
# ---------------------------------------------------------------------------


def timing(
    ax,
    rows: Sequence[dict],
    t_max: float | None = None,
    marks: Sequence = (),
    phases: Sequence = (),
    marks_bottom: bool = False,
    lane_h: float = 1.0,
    level: float = 0.36,
):
    """多泳道时序图。

    rows 每个元素是一个泳道，自上而下排列：
      * ``{"name": "CLK", "kind": "clk", "t0": 0, "t1": 8, "period": 2}``
      * ``{"name": "D", "kind": "bits", "t0": 0, "dt": 1, "seq": "01011"}``  每格一比特，支持 0/1/x
      * ``{"name": "D", "kind": "levels", "levels": [(0, 0.5, 0), (0.5, 2, 1)]}``  (t0, t1, 0/1)
      * ``{"name": "i_L", "kind": "analog", "fn": callable, "ylim": (0, 1)}``

    marks: ``[(t, "标签"), ...]`` 竖向虚线；phases: ``[(t0, t1, "阶段名"), ...]`` 背景色带。
    """
    lanes = len(rows)
    t_end = t_max
    if t_end is None:
        t_end = 0.0
        for row in rows:
            t_end = max(t_end, row.get("t1", 0), row.get("t0", 0) + row.get("dt", 0) * len(row.get("seq", "")),
                        max((l[1] for l in row.get("levels", [])), default=0))

    # 阶段色带放在所有泳道之下（数据坐标，紧贴最后一泳道下方）。
    base_y = -lanes * lane_h
    band_y0, band_y1 = base_y - 0.12, base_y - 0.5
    for i, (p0, p1, name, *rest) in enumerate(phases):
        color = rest[0] if rest else (["#FFF4E0", "#E8F5EE", "#EAF2F8"][i % 3])
        ax.add_patch(plt_rect(p0, band_y1, p1 - p0, band_y0 - band_y1, facecolor=color, edgecolor="none", lw=0))
        ax.text((p0 + p1) / 2, (band_y0 + band_y1) / 2, name, ha="center", va="center", fontsize=9, color="#333333")

    for k, row in enumerate(rows):
        y = -k * lane_h
        name = row["name"]
        kind = row.get("kind", "levels")
        ax.text(-0.04, y, name, ha="right", va="center", fontsize=10, transform=ax.get_yaxis_transform())
        if kind == "clk":
            t0, period = row["t0"], row["period"]
            t = t0
            cur = y - level
            pts_x, pts_y = [t0], [cur]
            while t < row["t1"] - 1e-9:
                t_next = min(t + period / 2, row["t1"])
                pts_x += [t_next, t_next]
                pts_y += [cur, y + level if cur < y else y - level]
                cur = pts_y[-1]
                t = t_next
            ax.plot(pts_x, pts_y, color=PRIMARY, lw=1.6)
        elif kind in ("bits", "levels"):
            if kind == "bits":
                dt, t0, seq = row.get("dt", 1), row.get("t0", 0), row["seq"]
                levels = [(t0 + i * dt, t0 + (i + 1) * dt, ch) for i, ch in enumerate(seq)]
            else:
                levels = row["levels"]
            cur = None
            xs, ys = [], []
            for t0, t1, lv in levels:
                if lv == "x":
                    ax.fill_between([t0, t1], y - level, y + level, color=GREY, alpha=0.45, lw=0)
                    cur = None
                    continue
                yy = y + level if lv in (1, "1", True) else y - level
                if cur is not None and yy != cur:
                    xs.append(t0)
                    ys.append(cur)
                    xs.append(t0)
                    ys.append(yy)
                else:
                    xs.append(t0)
                    ys.append(yy)
                xs.append(t1)
                ys.append(yy)
                cur = yy
            if xs:
                ax.plot(xs, ys, color=row.get("color", PRIMARY), lw=1.6)
        elif kind == "analog":
            import numpy as np

            t = np.linspace(row.get("t0", 0), row.get("t1", t_end), 400)
            yv = row["fn"](t)
            lo, hi = row.get("ylim", (float(np.min(yv)), float(np.max(yv))))
            span = (hi - lo) or 1.0
            scaled = y - 0.38 + 0.76 * (yv - lo) / span
            ax.plot(t, scaled, color=row.get("color", SECONDARY), lw=1.8)
        ax.axhline(y - level - 0.1, color=GRID_COLOR, lw=0.6)

    top = level + 0.15
    bottom = band_y1 if phases else base_y - 0.1
    for t, label, *rest in marks:
        color = rest[0] if rest else ORANGE
        ax.axvline(t, color=color, ls="--", lw=1.0, ymin=0.0, ymax=1.0)
        ytxt = bottom - 0.05 if marks_bottom else top + 0.02
        ax.text(t, ytxt, label, ha="center", va="bottom", fontsize=9, color=color)
    ax.set_xlim(0, t_end)
    ax.set_ylim(bottom - (0.55 if marks_bottom else 0.05), top + (0.55 if marks else 0.0) + 0.1)
    ax.set_yticks([])
    ax.set_xlabel(row.get("xlabel", "时间"))
    for spine in ("left", "right"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", left=False)


# ---------------------------------------------------------------------------
# A8 位域图
# ---------------------------------------------------------------------------


def bitfield(
    ax,
    fields: Sequence[dict],
    width: int = 32,
    y: float = 0.0,
    h: float = 0.7,
    row_label: str | None = None,
    bit_ticks: bool = True,
):
    """位域条：fields = [{"name": "opcode", "hi": 31, "lo": 25, "val": "0101011"}, ...]，左边为最高位。"""
    palette = [PRIMARY, SKY, GREEN, ORANGE, PURPLE, SECONDARY]
    ax.add_patch(plt_rect(0, y, width, h, facecolor="#FFFFFF", edgecolor="#333333", lw=1.2))
    for i, f in enumerate(fields):
        hi, lo = f["hi"], f["lo"]
        x0 = width - 1 - hi
        w = hi - lo + 1
        color = f.get("color", palette[i % len(palette)])
        ax.add_patch(plt_rect(x0, y, w, h, facecolor=color, edgecolor="#333333", lw=1.0, alpha=0.35))
        name = f["name"]
        if w >= 4:
            ax.text(x0 + w / 2, y + h * (0.68 if f.get("val") else 0.5), name, ha="center", va="center", fontsize=9)
        else:
            ax.text(x0 + w / 2, y + h + 0.12, name, ha="center", va="bottom", fontsize=8, rotation=0)
        if f.get("val"):
            ax.text(x0 + w / 2, y + h * 0.28, f["val"], ha="center", va="center", fontsize=8, family="monospace")
        if w >= 3:
            ax.text(x0 + w / 2, y - 0.12, f"[{hi}:{lo}]" if hi != lo else f"[{hi}]", ha="center", va="top", fontsize=8)
    if bit_ticks:
        for b in range(0, width + 1, max(1, width // 16)):
            ax.text(b, y + h + 0.08, str(width - 1 - b) if b < width else str(width - 1 - b + 1), ha="center", va="bottom", fontsize=7, color="#555555")
    if row_label:
        ax.text(-0.3, y + h / 2, row_label, ha="right", va="center", fontsize=10, transform=ax.transData)
    ax.set_xlim(-0.5, width + 0.5)
    ax.set_ylim(y - 0.6, y + h + 0.7)
    ax.axis("off")


def plt_rect(x, y, w, h, **kw):
    from matplotlib.patches import Rectangle

    return Rectangle((x, y), w, h, **kw)


def circuit(ax, builder, fontsize: float = 10):
    """在子图上画 schemdraw 电路。builder(d) 负责用 ``d += elm.Xxx()...`` 搭电路。

    示例::

        def rc(d):
            d += elm.SourceV().up().label('$U$')
            d += elm.Resistor().right().label('$R$')
            d += elm.Capacitor().down().label('$C$')
            d += elm.Line().left().tox(d.elements[0].absanchors['start'][0])
        circuit(ax, rc)
    """
    import schemdraw
    import schemdraw.elements as elm  # noqa: F401

    d = schemdraw.Drawing()
    d.config(fontsize=fontsize, font="WenQuanYi Zen Hei")
    builder(d)
    d.draw(show=False, canvas=ax)
    ax.set_axis_off()
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo - 0.3, hi + 1.0)  # 顶部留出标题与元件标签的位置
    return d


def matrix(ax, xy, rows: Sequence[Sequence[str]], fontsize: float = 11.5, col_w: float = 0.9, row_h: float = 0.6,
           cell_colors=None):
    """手绘矩阵（matplotlib 的 mathtext 不支持 pmatrix）。
    rows：每个元素一行；xy：矩阵中心；cell_colors：同形状的颜色矩阵。返回 (宽, 高)。"""
    import matplotlib.patches as mp

    cx, cy = xy
    n_r, n_c = len(rows), len(rows[0])
    w, h = n_c * col_w, n_r * row_h
    for r, row in enumerate(rows):
        for c, txt in enumerate(row):
            color = cell_colors[r][c] if cell_colors else "#000000"
            ax.text(cx - w / 2 + (c + 0.5) * col_w, cy + h / 2 - (r + 0.5) * row_h, txt, ha="center", va="center",
                    fontsize=fontsize, color=color)
    for sx, th1, th2 in ((cx - w / 2 - 0.15, 90, 270), (cx + w / 2 + 0.15, -90, 90)):
        ax.add_patch(mp.Arc((sx, cy), 0.5, h + 0.3, theta1=th1, theta2=th2, color="#000000", lw=1.1))
    return w, h


# ---------------------------------------------------------------------------
# A5 / A6 框图与流程图（Graphviz）
# ---------------------------------------------------------------------------

DEFAULT_NODE = {
    "shape": "box",
    "style": "rounded,filled",
    "fillcolor": "#EAF2F8",
    "color": PRIMARY,
    "fontname": "WenQuanYi Zen Hei",
}
DEFAULT_EDGE = {"color": "#333333", "arrowsize": 0.7, "fontsize": 9, "fontname": "WenQuanYi Zen Hei"}


def dot_graph(nodes, edges, rankdir="LR", graph_attrs=None, node_attrs=None, edge_attrs=None, clusters=None):
    """生成 dot 源码（字符串），配合 common.save_dot 保存。

    nodes: [(id, label, attrs_dict_or_None), ...]
    edges: [(src, dst), (src, dst, label), (src, dst, label, attrs_dict), ...]
    clusters: [(name, [node_id, ...], label), ...] 用虚线框把一组节点圈起来。
    """
    g = {"rankdir": rankdir, "bgcolor": "transparent", "nodesep": 0.35, "ranksep": 0.4, "splines": "spline"}
    if graph_attrs:
        g.update(graph_attrs)
    n = dict(DEFAULT_NODE)
    if node_attrs:
        n.update(node_attrs)
    e = dict(DEFAULT_EDGE)
    if edge_attrs:
        e.update(edge_attrs)

    def fmt(d):
        return " ".join('%s="%s"' % (k, v) if isinstance(v, str) else "%s=%s" % (k, v) for k, v in d.items())

    lines = ["digraph G {", "  " + fmt(g) + ";", "  node [" + fmt(n) + "];", "  edge [" + fmt(e) + "];"]
    node_ids = {n_[0] for n_ in nodes}
    for cid, label, attrs in nodes:
        a = fmt(attrs) if attrs else ""
        lines.append('  %s [label="%s"%s];' % (cid, label.replace('"', '\\"'), (" , " + a) if a else ""))
    if clusters:
        for i, (name, members, label) in enumerate(clusters):
            lines.append('  subgraph cluster_%d { label="%s"; style="dashed"; color="%s"; fontsize=10; %s }' % (i, label, GREY, "; ".join(m for m in members if m in node_ids)))
    for ed in edges:
        src, dst = ed[0], ed[1]
        label = ed[2] if len(ed) > 2 and not isinstance(ed[2], dict) else None
        attrs = ed[3] if len(ed) > 3 else (ed[2] if len(ed) > 2 and isinstance(ed[2], dict) else None)
        a = fmt(attrs) if attrs else ""
        lbl = ' [label="%s"%s]' % (label.replace('"', '\\"'), (", " + a) if a else "") if (label or a) else ""
        lines.append("  %s -> %s%s;" % (src, dst, lbl))
    lines.append("}")
    return "\n".join(lines)


def flow_nodes(items):
    """把 [(id, text, kind)] 转成 nodes；kind 可为 'box'（默认）、'decision'（菱形）、'start'（圆角橙）、'io'。"""
    out = []
    for i, it in enumerate(items):
        nid, text = it[0], it[1]
        kind = it[2] if len(it) > 2 else "box"
        attrs = None
        if kind == "decision":
            attrs = {"shape": "diamond", "style": "filled", "fillcolor": "#FFF4E0", "color": ORANGE}
        elif kind == "start":
            attrs = {"shape": "box", "style": "rounded,filled", "fillcolor": "#FFF4E0", "color": ORANGE}
        elif kind == "end":
            attrs = {"shape": "box", "style": "rounded,filled", "fillcolor": "#E8F5EE", "color": GREEN}
        elif kind == "io":
            attrs = {"shape": "parallelogram", "style": "filled", "fillcolor": "#F4F4F4", "color": GREY}
        out.append((nid, text, attrs))
    return out


# ---------------------------------------------------------------------------
# A3 Bode 图
# ---------------------------------------------------------------------------


def bode(axm, axp, f, mag_db, phase_deg, events=(), mag_lim=None, phase_lim=(-270, 0), gain_label="增益 (dB)"):
    """双联 Bode 图：上幅频、下相频；events=[(f, "标签"), ...] 画竖线。"""
    import numpy as np

    phase_deg = np.degrees(np.unwrap(np.radians(np.asarray(phase_deg, dtype=float))))
    axm.semilogx(f, mag_db, color=PRIMARY, lw=1.8)
    axm.axhline(0, color=GREY, lw=0.8)
    axp.semilogx(f, phase_deg, color=SECONDARY, lw=1.8)
    axp.axhline(-180, color=GREY, lw=0.8, ls="--")
    top = max(mag_db) if mag_lim is None else mag_lim[1]
    for f0, label, *rest in events:
        c = rest[0] if rest else ORANGE
        for ax in (axm, axp):
            ax.axvline(f0, color=c, ls="--", lw=1.0)
        axm.text(f0, top, label + " ", ha="center", va="top", fontsize=8, color=c)
    if mag_lim:
        axm.set_ylim(*mag_lim)
    axp.set_ylim(*phase_lim)
    axp.set_yticks([t for t in (-270, -225, -180, -135, -90, -45, 0) if phase_lim[0] <= t <= phase_lim[1]])
    axm.set_ylabel(gain_label)
    axp.set_ylabel("相位 (°)")
    axp.set_xlabel("频率 (Hz)")
    for ax in (axm, axp):
        ax.grid(True, which="both", ls="--")
    axm.set_xticklabels([])


def mark_margins(axm, axp, fc, pm_deg, gm=None, fg=None):
    """在穿越频率 fc 处标注相位裕度 pm；增益裕度 gm 在相位 -180° 的 fg 处标注。"""
    axp.annotate("", xy=(fc, -180), xytext=(fc, -180 + pm_deg),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    axp.text(fc, -180 + pm_deg / 2, " PM=%d°" % round(pm_deg), color=GREEN, fontsize=9, va="center")
    if gm is not None and fg is not None:
        axm.annotate("", xy=(fg, 0), xytext=(fg, -gm),
                     arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
        axm.text(fg, -gm / 2, " GM=%d dB" % round(gm), color=ORANGE, fontsize=9, va="center")


# ---------------------------------------------------------------------------
# A1 分层剖面
# ---------------------------------------------------------------------------


def cross_section(ax, layers, x0=0.0, width=10.0, highlight=None, title=None, side_labels=True):
    """layers 自下而上：[{"name": "P 衬底", "th": 2.0, "color": "#eeeeee", "edge": None, "hatch": None}, ...]
    highlight：需要强调的层号（列表或单个），边框加粗变红。"""
    import matplotlib.patches as mp

    hl = highlight if isinstance(highlight, (list, tuple)) else ([highlight] if highlight is not None else [])
    y = 0.0
    for i, layer in enumerate(layers):
        th = layer["th"]
        rect = mp.Rectangle((x0, y), width, th, facecolor=layer.get("color", "#eeeeee"),
                            hatch=layer.get("hatch"), edgecolor=SECONDARY if i in hl else "#666666",
                            lw=2.0 if i in hl else 0.8)
        ax.add_patch(rect)
        if layer.get("name"):
            ax.text(x0 + width / 2, y + th / 2, layer["name"], ha="center", va="center", fontsize=9)
        y += th
    if side_labels:
        ax.set_ylabel("深度 →")
    ax.set_xlim(x0 - 0.2, x0 + width + 0.2)
    ax.set_ylim(-0.1, y + 0.1)
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, fontsize=10)
    for spine in ax.spines.values():
        spine.set_visible(False)


def arrow(ax, xy_from, xy_to, text=None, color=ORANGE, lw=1.8, style="-|>", text_offset=(0, 0.1), fontsize=9, ls="-"):
    """带箭头的标注线（电流路径、信号流向、热流等）。"""
    import matplotlib.patches as mp

    ax.add_patch(mp.FancyArrowPatch(xy_from, xy_to, arrowstyle=style, mutation_scale=14, color=color, lw=lw, linestyle=ls))
    if text:
        mx, my = (xy_from[0] + xy_to[0]) / 2 + text_offset[0], (xy_from[1] + xy_to[1]) / 2 + text_offset[1]
        ax.text(mx, my, text, color=color, fontsize=fontsize, ha="center", va="center")


# ---------------------------------------------------------------------------
# A7 / A9 零极点图与相量图
# ---------------------------------------------------------------------------


def pole_zero(ax, zeros=(), poles=(), unit_circle=False, xlim=(-3, 3), ylim=(-2.5, 2.5), vectors_from=None,
              labels=None, title=None, show_grid=True):
    """零点 ○、极点 ×。unit_circle=True 时画单位圆并把圆外涂浅灰（z 域稳定区在圆内）；
    vectors_from=(x, y) 时从该点向每个零极点画向量（用于几何求 |H|）。"""
    import numpy as np

    if unit_circle:
        th = np.linspace(0, 2 * np.pi, 400)
        ax.fill(np.cos(th) * 50, np.sin(th) * 50, color="#F2F2F2", lw=0)
        ax.fill(np.cos(th), np.sin(th), color="white", lw=0)
        ax.plot(np.cos(th), np.sin(th), color="#333333", lw=1.2, label="单位圆")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    if show_grid:
        ax.grid(True, ls=":")

    def _pt(v):
        if isinstance(v, (tuple, list)):
            return (float(v[0]), float(v[1]))
        if isinstance(v, complex):
            return (v.real, v.imag)
        return (float(v), 0.0)

    pts = [(_pt(z), "z") for z in zeros] + [(_pt(p), "p") for p in poles]
    if vectors_from is not None:
        for (x, y), kind in pts:
            ax.plot([vectors_from[0], x], [vectors_from[1], y], color=SKY if kind == "z" else ORANGE, lw=1.1)
    for (x, y), kind in pts:
        if kind == "z":
            ax.plot([x], [y], "o", mfc="none", mec=SKY, ms=10, mew=2.0)
        else:
            ax.plot([x], [y], "x", color=ORANGE, ms=10, mew=2.2)
    if labels:
        for (x, y), text in labels:
            ax.text(x + 0.08, y + 0.08, text, fontsize=9)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实轴")
    ax.set_ylabel("虚轴")
    if title:
        ax.set_title(title, fontsize=10)


def phasor(ax, vectors, arcs=(), xlim=(-1.4, 1.6), ylim=(-1.2, 1.4), unit_circle=False, title=None):
    """vectors=[(re, im, "标签", color), ...]；arcs=[(theta_deg, "标签", radius), ...]。"""
    import numpy as np

    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvline(0, color=GREY, lw=0.8)
    if unit_circle:
        th = np.linspace(0, 2 * np.pi, 400)
        ax.plot(np.cos(th), np.sin(th), color=GREY, lw=0.8)
    for re, im, label, *rest in vectors:
        color = rest[0] if rest else PRIMARY
        ls = rest[1] if len(rest) > 1 else "-"
        ax.annotate("", xy=(re, im), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=color, lw=1.8, linestyle=ls))
        ax.text(re * 1.06 + 0.02, im * 1.06 + 0.02, label, color=color, fontsize=9)
    for deg, label, radius, *rest in arcs:
        color = rest[0] if rest else "#333333"
        th = np.deg2rad(np.linspace(0, deg, 60))
        ax.plot(radius * np.cos(th), radius * np.sin(th), color=color, lw=1.0)
        ax.text(radius * 1.15 * np.cos(np.deg2rad(deg / 2)), radius * 1.15 * np.sin(np.deg2rad(deg / 2)), label,
                color=color, fontsize=9, ha="center", va="center")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("实部")
    ax.set_ylabel("虚部")
    if title:
        ax.set_title(title, fontsize=10)


# ---------------------------------------------------------------------------
# A12 热力 / 表格图
# ---------------------------------------------------------------------------


def heatmap(ax, grid, rows=None, cols=None, cmap="Blues", vmin=None, vmax=None, texts=None, fontsize=9,
            fmt="{:.2f}", cbar=False, cell_colors=None, row_label=None, col_label=None):
    """grid：二维数值（None 表示空格）；texts：与 grid 同形状的字符串矩阵，覆盖默认标注；
    cell_colors：同形状的颜色矩阵（'#rrggbb'），传入时忽略 cmap，用于 PASS/FAIL 之类的分类格。"""
    import numpy as np
    from matplotlib.colors import ListedColormap

    g = np.array([[np.nan if v is None else v for v in row] for row in grid], dtype=float)
    nr, nc = g.shape
    if cell_colors is not None:
        cmap = ListedColormap(cell_colors)
        im = ax.imshow(np.arange(nr * nc).reshape(nr, nc), cmap=cmap, vmin=-0.5, vmax=nr * nc - 0.5, aspect="auto")
        im.set_array(np.arange(nr * nc).reshape(nr, nc))
    else:
        im = ax.imshow(g, cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto")
        if cbar:
            ax.figure.colorbar(im, ax=ax, fraction=0.046)
    for r in range(nr):
        for c in range(nc):
            txt = texts[r][c] if texts else ("" if np.isnan(g[r, c]) else fmt.format(g[r, c]))
            if txt:
                ax.text(c, r, txt, ha="center", va="center", fontsize=fontsize)
    if rows:
        ax.set_yticks(range(len(rows)), rows)
    if cols:
        ax.set_xticks(range(len(cols)), cols)
    if row_label:
        ax.set_ylabel(row_label)
    if col_label:
        ax.set_xlabel(col_label)
    ax.set_xticks(np.arange(-0.5, nc, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, nr, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="minor", length=0)
