"""4.43 数据转换器校准与时间交织：M 通道架构与分相采样时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.43"]

TI_DOT = r"""
digraph ti {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2",
        penwidth=1.2, margin="0.15,0.07", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  vin [label="Vin\n宽带输入", fillcolor="#FFF4E0", color="#D55E00"];
  clk [label="分相时钟\nφ0 … φM-1", shape=box, fillcolor="#F5E6F0", color="#CC79A7"];
  s0  [label="子 ADC 0\nfs/M"];
  s1  [label="子 ADC 1\nfs/M"];
  s2  [label="子 ADC 2\nfs/M"];
  s3  [label="子 ADC M-1\nfs/M"];
  mux [label="复接器\n按 φ 顺序拼接"];
  out [label="D[N-1:0]\nfs,total = M · fs/M", fillcolor="#E8F5EE", color="#009E73"];

  vin -> s0; vin -> s1; vin -> s2; vin -> s3;
  clk -> s0 [style=dashed]; clk -> s1 [style=dashed];
  clk -> s2 [style=dashed]; clk -> s3 [style=dashed];
  s0 -> mux; s1 -> mux; s2 -> mux; s3 -> mux;
  mux -> out;

  { rank=same; s0; s1; s2; s3; }
  s0 -> s1 [style=invis];
  s1 -> s2 [style=invis];
  s2 -> s3 [style=invis];
}
"""


def _phase_timeline(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(9.6, 4.6))

    m = 4
    ts = 1.0
    colors = [PRIMARY, SECONDARY, ACCENT, OKABE_ITO["orange"]]
    names = ["通道 0", "通道 1", "通道 2", "通道 3"]

    for ch in range(m):
        y = ch
        for k in range(5):
            t0 = k * ts + ch * ts / m
            if t0 > 4.0:
                continue
            ax.add_patch(
                Rectangle((t0, y + 0.18), 0.92 * ts, 0.64,
                          facecolor=colors[ch], edgecolor="white",
                          linewidth=1.0, alpha=0.28)
            )
            ax.plot([t0], [y + 0.5], marker="o", markersize=6,
                    color=colors[ch], zorder=3)
            ax.text(t0 + 0.03, y + 0.5, f"S{ch}", fontsize=7.6,
                    color=colors[ch], va="center")

    for t in [i * ts / m for i in range(17)]:
        ax.axvline(t, color="#dddddd", linewidth=0.8, zorder=0)
    for t in range(5):
        ax.axvline(t, color=OKABE_ITO["grey"], linewidth=1.0,
                   linestyle="--", zorder=0)
        ax.text(t, -0.42, f"{t} ns", ha="center", fontsize=8.2,
                color="#555555")

    ax.set_xlim(-0.15, 4.15)
    ax.set_ylim(-0.7, 4.35)
    ax.set_yticks([i + 0.5 for i in range(m)])
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xticks([])
    ax.set_xlabel("时间：每 0.25 ns 有一个通道采样，4 个通道轮流填满 4 GS/s")
    ax.tick_params(axis="y", length=0)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)

    ax.annotate(
        "",
        xy=(1.0, 3.92), xytext=(0.0, 3.92),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 1.0},
    )
    ax.text(0.5, 4.02, "单通道周期 $T_s=1$ ns", ha="center", fontsize=9,
            color="#333333")
    ax.annotate(
        "",
        xy=(0.25, -0.25), xytext=(0.0, -0.25),
        arrowprops={"arrowstyle": "<->", "color": SECONDARY, "lw": 1.0},
    )
    ax.text(0.32, -0.25, "总采样间隔 $T_s/M=0.25$ ns", va="center",
            fontsize=9, color=SECONDARY)
    ax.text(2.05, 4.2, "彩色块：该通道的采样与转换窗口", fontsize=9,
            color="#555555")
    ax.set_title("时间交织：4 个 1 GS/s 子 ADC 拼出 4 GS/s", fontsize=11.5,
                 fontweight="bold", color="#333333", pad=10)

    fig.tight_layout()
    return save_svg(fig, "4.43", "ti-adc-phase-timeline", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（4.43）：校准流程、失调存储、时间交织失配与算例
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from primitives import GREEN, GREY, ORANGE, circuit, dot_graph, panel_grid, save

FG_BG_DOT = dot_graph(
    [
        ("fg0", "停机、切断输入", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("fg1", "施加已知激励\n斜坡 / 阶跃", None),
        ("fg2", "测输出、算误差", None),
        ("fg3", "系数存入片上 RAM", None),
        ("fg4", "恢复工作、应用补偿", {"fillcolor": "#E8F5EE", "color": GREEN}),
        ("bg0", "正常转换、信号不停", {"fillcolor": "#FFF4E0", "color": ORANGE}),
        ("bg1", "冗余 / 空闲通道测误差", None),
        ("bg2", "数字逻辑更新系数", None),
        ("bg3", "实时补偿、持续输出", {"fillcolor": "#E8F5EE", "color": GREEN}),
    ],
    [
        ("fg0", "fg1"), ("fg1", "fg2"), ("fg2", "fg3"), ("fg3", "fg4"),
        ("bg0", "bg1"), ("bg1", "bg2"), ("bg2", "bg3"),
    ],
    rankdir="LR",
    graph_attrs={"nodesep": "0.22", "ranksep": "0.32"},
    clusters=[
        ("fg", ["fg0", "fg1", "fg2", "fg3", "fg4"], "前台校准：先停机，测完存好再工作"),
        ("bg", ["bg0", "bg1", "bg2", "bg3"], "后台校准：不停机，边工作边更新"),
    ],
)

def _cal_fg_bg_flow(output_dir: Path | None) -> Path:
    """前台校准（停机测）与后台校准（不停机）流程并排对比。"""
    return save_dot(FG_BG_DOT, "4.43", "cal-fg-bg-flow", output_dir)


def _box(ax, cx, cy, w, h, text, face="#EAF2F8", edge=PRIMARY, fs=8.4):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face, edgecolor=edge, lw=1.3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#222222")


def _arr(ax, x0, y0, x1, y1, color="#333333", lw=1.2, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="->", color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0))


def _route(ax, pts, color="#333333", lw=1.2, ls="-"):
    xs = [p[0] for p in pts[:-1]]
    ys = [p[1] for p in pts[:-1]]
    ax.plot(xs, ys, color=color, lw=lw, ls=ls)
    _arr(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, lw=lw, ls=ls)


def _cal_digital_assisted(output_dir: Path | None) -> Path:
    """数字辅助校准框图：模拟核心 + 误差检测 + 数字校准引擎 + 系数 RAM + 反馈校准 DAC。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.0)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0.25, 5.35)
    ax.axis("off")

    # 域框
    ax.add_patch(Rectangle((0.8, 0.55), 2.65, 3.95, facecolor="none", edgecolor=GREY,
                           lw=1.0, ls="--"))
    ax.text(0.85, 4.62, "模拟域", fontsize=8.8, color="#555555")
    ax.add_patch(Rectangle((4.15, 0.55), 6.2, 3.95, facecolor="none", edgecolor=GREY,
                           lw=1.0, ls="--"))
    ax.text(4.25, 4.62, "数字域（片上数字逻辑）", fontsize=8.8, color="#555555")

    # 主信号通路
    ax.text(0.18, 1.2, "Vin", fontsize=9.6, va="center", color="#222222")
    _arr(ax, 0.62, 1.2, 0.95, 1.2)
    _box(ax, 2.1, 1.2, 2.4, 0.95, "模拟核心\n比较器 / 电容阵列 / MDAC", face="#FFF4E0", edge=ORANGE)
    _arr(ax, 3.3, 1.2, 4.25, 1.2)
    ax.text(3.78, 1.36, "原始码", ha="center", fontsize=8.0, color="#555555")
    _box(ax, 5.4, 1.2, 2.2, 0.95, "数字补偿\n减偏置 / 归一化", face="#E8F5EE", edge=GREEN)
    _arr(ax, 6.5, 1.2, 7.35, 1.2)
    ax.text(7.5, 1.2, "Dout", fontsize=9.6, va="center", color="#222222")

    # 数字校准环路
    _box(ax, 6.4, 3.9, 2.3, 0.95, "数字误差检测\n相关运算 / 冗余位")
    _box(ax, 9.2, 3.9, 2.0, 0.95, "数字校准引擎\n迭代更新系数")
    _box(ax, 9.2, 2.55, 2.0, 0.75, "系数 RAM / 查找表", face="#E8F5EE", edge=GREEN)
    _box(ax, 2.1, 3.9, 2.4, 0.9, "反馈校准 DAC\n偏置 / 参考微调", face="#F5E6F0", edge="#CC79A7")

    # 原始码分出一路去误差检测
    _route(ax, [(3.78, 1.2), (3.78, 3.9), (5.25, 3.9)])
    _arr(ax, 7.55, 3.9, 8.2, 3.9)
    ax.text(7.88, 4.06, "误差估计", ha="center", fontsize=8.0, color="#555555")
    _arr(ax, 9.2, 3.42, 9.2, 2.93)
    ax.text(9.3, 3.17, "写系数", ha="left", va="center", fontsize=8.0, color="#555555")
    _route(ax, [(8.2, 2.55), (5.4, 2.55), (5.4, 1.68)])
    ax.text(6.7, 2.7, "系数", ha="center", fontsize=8.0, color="#555555")
    # 校准引擎到反馈 DAC（走上方）
    _route(ax, [(9.2, 4.38), (9.2, 4.95), (2.1, 4.95), (2.1, 4.35)], color="#CC79A7", ls="--")
    ax.text(5.65, 5.1, "校准量（偏置 / 参考微调）", ha="center", fontsize=8.0, color="#CC79A7")
    _arr(ax, 2.1, 3.45, 2.1, 1.68, color="#CC79A7", ls="--")
    ax.text(2.2, 2.55, "微调", ha="left", fontsize=8.0, color="#CC79A7")

    ax.set_title("数字辅助校准：模拟核心出原始码，数字逻辑估计误差并回写校准量", fontsize=10.5)
    return save(fig, "4.43", "cal-digital-assisted", output_dir)


def _cal_bg_rotation(output_dir: Path | None) -> Path:
    """后台校准的冗余通道轮换：4 个工作通道 + 1 个冗余通道 D，每时段 1 路离线校准、D 顶替。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.5)
    states = {
        "采样": ("#EAF2F8", PRIMARY, "#1F3A52"),
        "校准": ("#FDE3C8", ORANGE, "#7A4A00"),
        "顶替": ("#DFF3E8", GREEN, "#14523B"),
    }
    row_names = ["通道 0", "通道 1", "通道 2", "通道 3", "冗余通道 D"]
    for slot in range(4):
        for ch in range(5):
            y = 4 - ch
            if ch == 4:
                state, label = "顶替", "顶替 CH%d" % slot
            elif ch == slot:
                state, label = "校准", "离线校准"
            else:
                state, label = "采样", "采样"
            face, _edge, tcol = states[state]
            ax.add_patch(Rectangle((slot, y), 1.0, 1.0, facecolor=face, edgecolor="white", lw=2.0))
            ax.text(slot + 0.5, y + 0.5, label, ha="center", va="center", fontsize=8.6, color=tcol)
    for ch, name in enumerate(row_names):
        ax.text(-0.12, 4 - ch + 0.5, name, ha="right", va="center", fontsize=9, color="#333333")
    for slot in range(4):
        ax.text(slot + 0.5, -0.18, "时段 %d" % slot, ha="center", va="top", fontsize=9, color="#555555")
    ax.text(2.0, -0.82, "每个时段 1 路离线校准，D 顶替它采样：输出始终 4 路、全程不停机",
            ha="center", fontsize=8.8, color="#333333")
    ax.set_xlim(-1.25, 4.1)
    ax.set_ylim(-1.15, 5.35)
    ax.axis("off")
    ax.set_title("后台校准：冗余通道 D 轮换顶班，永远 4 路采样、1 路测误差", fontsize=10.5)
    return save(fig, "4.43", "cal-bg-rotation", output_dir)


def _cal_offset_storage_phases(output_dir: Path | None) -> Path:
    """输入失调存储法两相开关状态：校准相短接把 V_os 存到 C_cal，工作相串入 C_cal 抵消失调。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=5.1, height=3.4)

    def build(d, phi1_closed: bool):
        op = d.add(elm.Opamp(sign=False).at((4.4, 2.2)).label("比较器", loc="center"))
        yt = 3.5
        d += elm.Label().at((0.22, 3.74)).label("$V_{in+}$")
        d += elm.Line().at((0.5, yt)).to((0.85, yt))
        if phi1_closed:
            d += elm.Switch().at((0.85, yt)).right().length(0.85).label("$\\phi_2$", loc="top").color(SECONDARY)
        else:
            d += elm.Switch(nc=True).at((0.85, yt)).right().length(0.85).label("$\\phi_2$", loc="top").color(GREEN)
        d += elm.Line().at((1.7, yt)).to((1.95, yt))
        d += elm.Dot().at((1.95, yt))
        d += elm.Capacitor().at((1.95, yt)).right().length(1.15).label("$C_{cal}$", loc="top")
        d += elm.Line().at((3.1, yt)).to((3.7, yt))
        d += elm.Line().at((3.7, yt)).down().to((3.7, op.in1[1]))
        d += elm.Line().at((3.7, op.in1[1])).right().to(op.in1)
        if phi1_closed:
            d += elm.Switch(nc=True).at((1.95, yt)).down().length(0.85).label("$\\phi_1$", loc="left").color(GREEN)
        else:
            d += elm.Switch().at((1.95, yt)).down().length(0.85).label("$\\phi_1$", loc="left").color(SECONDARY)
        d += elm.Line().at((1.95, 2.65)).to((1.95, 2.2))
        d += elm.Dot().at((1.95, 2.2))
        d += elm.Label().at((1.5, 1.98)).label("$V_{CM}$")
        d += elm.Line().at((1.95, 2.2)).right().to((3.7, 2.2))
        d += elm.Line().at((3.7, 2.2)).down().to((3.7, op.in2[1]))
        d += elm.Line().at((3.7, op.in2[1])).right().to(op.in2)
        d += elm.Line().at(op.out).right().to((7.1, 2.2))
        d += elm.Label().at((7.42, 2.36)).label("OUT")

    circuit(ax1, lambda d: build(d, True))
    ax1.text(4.75, 2.83, "+", ha="center", va="center", fontsize=11, color="#222222")
    ax1.text(4.75, 1.58, "-", ha="center", va="center", fontsize=11, color="#222222")
    ax1.text(2.9, 2.88, "存 $V_{os}$", ha="center", fontsize=8.6, color=ORANGE)
    ax1.set_title("(a) 校准相：$\\phi_1$ 闭合、$\\phi_2$ 断开", fontsize=9.6)

    circuit(ax2, lambda d: build(d, False))
    ax2.text(4.75, 2.83, "+", ha="center", va="center", fontsize=11, color="#222222")
    ax2.text(4.75, 1.58, "-", ha="center", va="center", fontsize=11, color="#222222")
    ax2.text(3.05, 2.72, "有效输入\n$V_{in+}-V_{os}$", ha="center", fontsize=8.2, color=GREEN)
    ax2.set_title("(b) 工作相：$\\phi_1$ 断开、$\\phi_2$ 闭合", fontsize=9.6)
    return save(fig, "4.43", "cal-offset-storage-phases", output_dir)


def _ti_mismatch_spectrum(output_dir: Path | None) -> Path:
    """输出频谱：fs=4 GS/s、M=4、fs/M=1 GHz、fin=0.9 GHz（与“走一遍”一致）。
    偏置杂散在 k*fs/M = 1、2 GHz；增益/相位杂散在 0.1、1.1、1.9 GHz。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.9)
    fs, m, fin = 4.0, 4, 0.9
    f_step = fs / m
    floor = -95.0
    ax.axhline(floor, color=GREY, ls=":", lw=1.1)
    ax.text(0.04, floor + 2.5, "噪声底（约 -95 dBc）", fontsize=8.5, color="#555555")
    for k in (1, 2):
        ax.axvline(k * f_step, color=GREY, ls="--", lw=0.9)
    ax.text(1.04, -32, "$f_s/M$\n1 GHz", fontsize=8.4, color="#555555")
    ax.text(1.97, -32, "$f_s/2$", fontsize=8.4, color="#555555", ha="right")

    def stem(f, a, color, lw=1.8):
        ax.vlines(f, floor, a, color=color, lw=lw)
        ax.plot([f], [a], "o", color=color, ms=6)

    stem(fin, 0.0, PRIMARY, lw=2.4)
    ax.text(fin, 5.0, "信号\n0.9 GHz", ha="center", fontsize=8.5, color=PRIMARY)
    for f, a in ((1.0, -62.0), (2.0, -64.0)):
        stem(f, a, ORANGE)
    for f, a in ((0.1, -55.0), (1.1, -58.0), (1.9, -52.0)):
        stem(f, a, SECONDARY)
    ax.text(0.1, -49.0, "0.1", ha="center", fontsize=8, color=SECONDARY)
    ax.text(1.1, -52.0, "1.1", ha="center", fontsize=8, color=SECONDARY)
    ax.text(1.9, -46.0, "1.9", ha="center", fontsize=8, color=SECONDARY)
    ax.text(1.0, -56.0, "1.0", ha="center", fontsize=8, color=ORANGE)
    ax.text(2.0, -58.0, "2.0", ha="center", fontsize=8, color=ORANGE)

    handles = [
        Line2D([0], [0], color=PRIMARY, marker="o", lw=2.2, label="信号 $f_{in}$"),
        Line2D([0], [0], color=ORANGE, marker="o", lw=1.8, label="偏置失配：$k f_s/M$"),
        Line2D([0], [0], color=SECONDARY, marker="o", lw=1.8, label="增益 / 相位失配：$\\pm f_{in}+k f_s/M$"),
        Line2D([0], [0], color=GREY, ls=":", lw=1.1, label="噪声底"),
    ]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=8.0)
    ax.set_xlim(0.0, 2.05)
    ax.set_ylim(-102, 22)
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
    ax.set_xlabel("频率 (GHz)")
    ax.set_ylabel("幅度 (dBc，相对信号)")
    ax.grid(True, ls="--", alpha=0.5)
    ax.set_title("时间交织输出频谱：失配在 $k f_s/M$ 与 $\\pm f_{in}+k f_s/M$ 处冒出杂散", fontsize=10.5)
    return save(fig, "4.43", "ti-mismatch-spectrum", output_dir)


def _ti_mismatch_time(output_dir: Path | None) -> Path:
    """4 通道拼回时域：fs=4 GS/s、fin=0.5 GHz（每周期 8 点，便于看清每 4 点一次的台阶）。"""
    fig, axes = panel_grid(3, ncols=1, width=6.4, height=2.05)
    fs, m, fin = 4.0, 4, 0.5
    ts = 1.0 / fs
    n = np.arange(16)
    t = n * ts
    ch = n % m
    ch_colors = [PRIMARY, SECONDARY, ACCENT, ORANGE]
    ideal = np.sin(2 * np.pi * fin * t)
    tt = np.linspace(0, 4.0, 400)
    ideal_line = np.sin(2 * np.pi * fin * tt)

    panels = []
    panels.append((
        ideal + np.where(ch == 1, 0.12, 0.0), t,
        "(a) 偏置失配：通道 1 直流偏高 0.12，每 4 点一次直流台阶",
        "通道 1（橙）整体抬高 0.12",
    ))
    panels.append((
        ideal * np.where(ch == 1, 1.15, 1.0), t,
        "(b) 增益失配：通道 1 增益 +15%，每 4 点一次幅度台阶",
        "通道 1（橙）幅度放大 1.15 倍",
    ))
    t_skew = t + np.where(ch == 1, 0.04, 0.0)
    panels.append((
        np.sin(2 * np.pi * fin * t_skew), t_skew,
        "(c) 相位失配：通道 1 采样晚 40 ps，采样点整体错位",
        "通道 1（橙）晚采 0.04 ns",
    ))

    for ax, (y, tx, title, note) in zip(axes, panels):
        ax.plot(tt, ideal_line, color=GREY, ls="--", lw=1.0, label="理想正弦")
        ax.step(np.r_[tx, tx[-1] + ts], np.r_[y, y[-1]], where="post", color="#999999", lw=0.9, alpha=0.8)
        for c in range(m):
            sel = ch == c
            ax.plot(tx[sel], y[sel], "o", color=ch_colors[c], ms=5.5, label="通道 %d" % c)
        ax.axhline(0, color=GREY, lw=0.7)
        ax.set_xlim(0, 3.95)
        ax.set_ylim(-1.55, 1.65)
        ax.set_ylabel("幅度（归一化）")
        ax.grid(True, ls="--", alpha=0.5)
        ax.set_title(title, fontsize=9.6)
        ax.text(0.985, 0.06, note, transform=ax.transAxes, ha="right", va="bottom",
                fontsize=8.2, color="#555555")
    axes[0].legend(loc="lower left", ncol=2, frameon=True, fontsize=7.0, framealpha=0.85, borderpad=0.3)
    axes[-1].set_xlabel("时间 (ns)：总采样间隔 $T_s/M$ = 0.25 ns")
    return save(fig, "4.43", "ti-mismatch-time", output_dir)


def _ti_phase_spur_curve(output_dir: Path | None) -> Path:
    """A_spur = 2*pi*fin*sigma_t：不同 sigma_t 下杂散幅度随 fin 变化，标 2 GHz 时 -60 dBc 对应约 80 fs。"""
    fig, (ax,) = panel_grid(1, width=7.0, height=3.8)
    fin = np.linspace(0.05, 5.0, 400)  # GHz
    for sig, c, lab in (
        (0.1, GREEN, "$\\sigma_t$ = 0.1 ps"),
        (0.5, PRIMARY, "$\\sigma_t$ = 0.5 ps"),
        (1.0, ORANGE, "$\\sigma_t$ = 1 ps"),
        (5.0, SECONDARY, "$\\sigma_t$ = 5 ps"),
    ):
        amp = 2 * np.pi * fin * 1e9 * sig * 1e-12
        ax.plot(fin, 20 * np.log10(amp), color=c, lw=1.8, label=lab)
    ax.axhline(-60, color=GREY, ls="--", lw=1.0)
    ax.text(2.55, -66.5, "-60 dBc 要求线", fontsize=8.5, color="#555555")
    ax.axvline(2.0, color=GREY, ls=":", lw=1.0)
    sig_req_ps = 10 ** (-60 / 20) / (2 * np.pi * 2e9) * 1e12
    ax.plot([2.0], [-60], "o", color=PRIMARY, ms=6)
    ax.annotate(
        "2 GHz 输入要压到 -60 dBc\n需 $\\sigma_t$ < %.0f fs" % (sig_req_ps * 1000),
        xy=(2.0, -60), xytext=(2.35, -84), fontsize=8.8, color=PRIMARY,
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9),
    )
    ax.set_xlim(0, 5.0)
    ax.set_ylim(-105, 5)
    ax.set_xlabel("输入频率 $f_{in}$ (GHz)")
    ax.set_ylabel("杂散幅度 (dBc，相对信号)")
    ax.grid(True, ls="--", alpha=0.5)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("相位失配杂散：幅度与输入频率、采样时刻抖动都成正比", fontsize=10.5)
    return save(fig, "4.43", "ti-phase-spur-curve", output_dir)


def _ti_walkthrough(output_dir: Path | None) -> Path:
    """走一遍配图：fs=4 GS/s、M=4、fin=0.9 GHz，通道 1 增益 +1%。
    (a) 重建误差每 4 点重复一次，校准后接近 0；
    (b) 频谱：校准前 0.1/1.1/1.9 GHz 杂散约 -52 dBc，校准后压到 -92 dBc。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.5)
    fs, m, fin = 4.0, 4, 0.9
    ts = 1.0 / fs
    n = np.arange(16)
    t = n * ts
    ch = n % m
    ch_colors = [PRIMARY, SECONDARY, ACCENT, ORANGE]
    ideal = np.sin(2 * np.pi * fin * t)
    err_before = ideal * np.where(ch == 1, 0.01, 0.0)
    err_after = err_before * 0.01

    for i in range(len(n)):
        ax1.vlines(n[i], 0, err_before[i], color=ch_colors[ch[i]], lw=1.3)
        ax1.plot([n[i]], [err_before[i]], "o", color=ch_colors[ch[i]], ms=4.2)
    ax1.plot(n, err_after, "o-", color=GREEN, ms=3.5, lw=1.0, label="校准后（残余 0.01%）")
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvspan(1 - 0.4, 1 + 0.4, color=ORANGE, alpha=0.10, lw=0)
    ax1.set_xlim(-0.6, 15.6)
    ax1.set_ylim(-0.012, 0.012)
    ax1.set_xlabel("采样序号 n（每 4 点一轮回）")
    ax1.set_ylabel("重建误差（相对信号）")
    ax1.set_title("(a) 通道 1 增益 +1%：误差每 4 点重复一次", fontsize=9.6)
    ax1.grid(True, ls="--", alpha=0.5)
    ax1.legend(loc="lower right", frameon=False, fontsize=7.8)
    ax1.text(8.2, 0.0090, "每 4 点重复一次\n周期 = 1 ns = $f_s/M$", ha="center", fontsize=7.8, color=ORANGE)

    before = [(0.9, 0.0), (0.1, -52.0), (1.1, -52.0), (1.9, -52.0)]
    after = [(0.1, -92.0), (1.1, -92.0), (1.9, -92.0)]
    floor = -95.0
    ax2.axhline(floor, color=GREY, ls=":", lw=1.0)
    ax2.axvline(1.0, color=GREY, ls="--", lw=0.8)
    for f, a in before:
        ax2.vlines(f, floor, a, color=SECONDARY, lw=1.8)
        ax2.plot([f], [a], "o", color=SECONDARY, ms=5)
    for f, a in after:
        ax2.vlines(f, floor, a, color=GREEN, lw=1.4, ls="--")
        ax2.plot([f], [a], "o", color=GREEN, ms=4.2)
    ax2.text(0.9, 6.0, "信号", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.text(1.0, -25.0, "$f_s/M$", ha="center", fontsize=8.4, color="#555555")
    handles = [
        Line2D([0], [0], color=SECONDARY, marker="o", lw=1.8, label="校准前：杂散约 -52 dBc"),
        Line2D([0], [0], color=GREEN, marker="o", lw=1.4, ls="--", label="校准后：约 -92 dBc"),
    ]
    ax2.legend(handles=handles, loc="upper right", frameon=False, fontsize=7.6)
    ax2.set_xlim(0, 2.05)
    ax2.set_ylim(-102, 20)
    ax2.set_xticks([0, 0.1, 0.9, 1.0, 1.1, 1.9, 2.0])
    ax2.set_xticklabels(["0", "0.1", "0.9", "1.0", "1.1", "1.9", "2.0"], fontsize=7.6)
    ax2.set_xlabel("频率 (GHz)")
    ax2.set_ylabel("幅度 (dBc)")
    ax2.set_title("(b) 校准把 $\\pm f_{in}+k f_s/M$ 杂散压下 40 dB", fontsize=9.6)
    ax2.grid(True, ls="--", alpha=0.5)
    return save(fig, "4.43", "ti-walkthrough", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(TI_DOT, "4.43", "ti-adc-architecture", output_dir),
        _phase_timeline(output_dir),
        _cal_fg_bg_flow(output_dir),
        _cal_bg_rotation(output_dir),
        _cal_digital_assisted(output_dir),
        _cal_offset_storage_phases(output_dir),
        _ti_mismatch_spectrum(output_dir),
        _ti_mismatch_time(output_dir),
        _ti_phase_spur_curve(output_dir),
        _ti_walkthrough(output_dir),
    ]
