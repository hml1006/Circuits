"""6.1 PCIe 详解：三层封装条带与一次配置读的时序。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["6.1"]


def _layer_encapsulation(output_dir: Path | None) -> Path:
    """左图：TLP 经数据链路层、物理层逐层加头尾的示意条带。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.6, 4.8), gridspec_kw={"width_ratios": [1.15, 1.0]}
    )

    ax1.set_xlim(-2.7, 12.2)
    ax1.set_ylim(0, 5.9)
    ax1.axis("off")
    ax1.set_title("一次配置读：三层逐层封装（示意，非字节比例）")

    def block(ax, x0, x1, y0, h, text, color, dashed=False, fill_alpha=0.20, fs=8.5):
        ax.add_patch(
            plt.Rectangle(
                (x0, y0),
                x1 - x0,
                h,
                facecolor=color,
                alpha=fill_alpha,
                edgecolor=color,
                linewidth=1.4,
                linestyle="--" if dashed else "-",
            )
        )
        ax.text(
            (x0 + x1) / 2,
            y0 + h / 2,
            text,
            ha="center",
            va="center",
            fontsize=fs,
            color="#222222",
        )

    h = 1.0
    # 事务层
    y_tx = 4.0
    block(ax1, 2.4, 6.2, y_tx, h, "TLP 头 12 B\nFmt/Type·Tag·BDF", PRIMARY)
    block(ax1, 6.2, 7.8, y_tx, h, "Data 0 B\n（配置读无载荷）", OKABE_ITO["sky_blue"], fs=8)
    block(ax1, 7.8, 9.0, y_tx, h, "ECRC\n4 B\n可选", OKABE_ITO["grey"], dashed=True, fs=8)
    ax1.text(-2.6, y_tx + h / 2, "事务层\n生成 TLP", ha="left", va="center", fontsize=9.5)

    # 数据链路层
    y_dl = 2.3
    block(ax1, 1.6, 2.4, y_dl, h, "Seq\n2 B", SECONDARY, fs=8)
    block(ax1, 2.4, 9.0, y_dl, h, "TLP（原样透传）", PRIMARY, fill_alpha=0.10)
    block(ax1, 9.0, 9.9, y_dl, h, "LCRC\n4 B", SECONDARY, fs=8)
    ax1.text(-2.6, y_dl + h / 2, "数据链路层\n加 Seq / LCRC", ha="left", va="center", fontsize=9.5)
    ax1.text(
        5.7,
        y_dl + h + 0.18,
        "未确认副本留在重放缓冲，收到 ACK 才释放",
        ha="center",
        va="bottom",
        fontsize=8.5,
        color=OKABE_ITO["grey"],
    )

    # 物理层
    y_ph = 0.6
    block(ax1, 0.8, 1.6, y_ph, h, "STP", ACCENT, fs=8)
    block(ax1, 1.6, 2.4, y_ph, h, "Seq", SECONDARY, fill_alpha=0.10, fs=8)
    block(ax1, 2.4, 9.0, y_ph, h, "加扰 · 128b/130b 编码\n串行化 · 差分 lane", ACCENT, fs=8)
    block(ax1, 9.0, 9.9, y_ph, h, "LCRC", SECONDARY, fill_alpha=0.10, fs=8)
    block(ax1, 9.9, 10.8, y_ph, h, "END", ACCENT, fs=8)
    ax1.text(-2.6, y_ph + h / 2, "物理层\n加帧界并发送", ha="left", va="center", fontsize=9.5)

    # 封装 / 解封装方向
    ax1.annotate(
        "",
        xy=(11.2, 4.7),
        xytext=(11.2, 0.9),
        arrowprops={"arrowstyle": "<|-|>", "color": OKABE_ITO["grey"], "lw": 1.4},
    )
    ax1.text(11.55, 2.8, "封装 ↓  解封装 ↑", rotation=90, ha="center", va="center", fontsize=8.5)
    ax1.text(
        5.7,
        5.65,
        "接收端逐层剥去帧界与 LCRC，再用 Tag 把 Completion 交回原请求",
        ha="center",
        va="top",
        fontsize=8.5,
        color="#333333",
    )

    # 右图：配置读时序
    ax2.set_xlim(-0.5, 10.0)
    ax2.set_ylim(0, 10.0)
    ax2.axis("off")
    ax2.set_title("配置读：请求下去，完成包按 Tag 回来")

    nodes = {"RC": 1.5, "SW": 5.0, "EP": 8.5}
    labels = {"RC": "根复合体 RC\n（发起者）", "SW": "交换器 Switch", "EP": "端点 EP\n（完成者）"}
    for key, x in nodes.items():
        ax2.add_patch(
            plt.Rectangle((x - 1.0, 9.0), 2.0, 0.8, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.3)
        )
        ax2.text(x, 9.4, labels[key], ha="center", va="center", fontsize=9)
        ax2.plot([x, x], [9.0, 0.7], linestyle="--", color=OKABE_ITO["grey"], lw=0.9)

    def arrow(y, x_from, x_to, text, color, dashed=False, above=True, fs=7.5):
        ax2.annotate(
            "",
            xy=(x_to, y),
            xytext=(x_from, y),
            arrowprops={
                "arrowstyle": "-|>",
                "color": color,
                "lw": 1.5,
                "linestyle": "--" if dashed else "-",
            },
        )
        ax2.text(
            (x_from + x_to) / 2,
            y + (0.12 if above else -0.12),
            text,
            ha="center",
            va="bottom" if above else "top",
            fontsize=fs,
            color=color,
            linespacing=1.3,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 0.6},
        )

    arrow(8.45, nodes["RC"], nodes["SW"], "① CfgRd TLP\nTag=0x07, BDF=01:00.0", PRIMARY)
    arrow(7.85, nodes["SW"], nodes["EP"], "② 按 Bus / ID 路由", PRIMARY)
    arrow(7.2, nodes["EP"], nodes["SW"], "ACK DLLP（逐跳）", OKABE_ITO["grey"], dashed=True, above=False)
    arrow(6.95, nodes["SW"], nodes["RC"], "", OKABE_ITO["grey"], dashed=True, above=False)
    arrow(6.0, nodes["EP"], nodes["SW"], "③ CplD\nTag=0x07, Status=SC, 0x8086", ACCENT)
    arrow(5.4, nodes["SW"], nodes["RC"], "④ 按 Tag 匹配未完成请求", ACCENT)

    ax2.add_patch(
        plt.Rectangle((0.3, 1.9), 9.4, 2.65, facecolor="#F7F7F7", edgecolor="#BBBBBB", lw=1.0)
    )
    ax2.text(0.5, 4.35, "检查点", ha="left", va="top", fontsize=9.5, color=SECONDARY)
    ax2.text(
        0.5,
        3.95,
        "· Tag 必须与未完成请求 0x07 匹配\n"
        "· Status=SC 成功；UR 功能不存在；CRS 未就绪需重试\n"
        "· Seq/LCRC 由链路层逐跳保证，事务层只见可靠链路",
        ha="left",
        va="top",
        fontsize=8,
        color="#222222",
        linespacing=1.6,
    )
    ax2.annotate(
        "",
        xy=(0.0, 0.7),
        xytext=(0.0, 8.95),
        arrowprops={"arrowstyle": "-|>", "color": OKABE_ITO["grey"], "lw": 1.0},
    )
    ax2.text(-0.2, 4.8, "时间", rotation=90, ha="center", va="center", fontsize=8.5)

    fig.tight_layout()
    return save_svg(fig, "6.1", "6-1-cfg-rd", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（6.1）：协议核心配图
# ---------------------------------------------------------------------------

import numpy as np

from primitives import GREEN, GREY, ORANGE, SKY, bitfield, panel_grid, save


def _box(ax, x, y, w, h, text, color=PRIMARY, fs=8.5, alpha=0.16, ls="-", tc="#222222"):
    """画一个半透明圆角感方框并居中写字。"""
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, alpha=alpha, edgecolor=color, lw=1.3, linestyle=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, linespacing=1.35)


def _arr(ax, p0, p1, color=PRIMARY, lw=1.5, ls="-", text=None, fs=7.5, dy=0.12, style="-|>", ha="center"):
    """带可选文字的箭头。"""
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=12, color=color, lw=lw, linestyle=ls,
                        shrinkA=0, shrinkB=0)
    )
    if text:
        ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + dy, text, ha=ha, va="bottom", fontsize=fs, color=color)


def _canvas(ax, xlim, ylim, title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)


def _gen_roadmap(output_dir: Path | None) -> Path:
    """1.2 代数演进：每 lane 单向带宽，标注编码/调制换挡。"""
    from matplotlib.patches import Patch

    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=4.0)
    gens = ["1.0\n2003", "2.0\n2007", "3.0\n2010", "4.0\n2017", "5.0\n2019", "6.0\n2022", "7.0\n2025"]
    rate = [2.5, 5.0, 8.0, 16.0, 32.0, 64.0, 128.0]
    bw = [0.25, 0.5, 0.985, 1.969, 3.938, 7.563, 15.125]
    colors = [ORANGE, ORANGE, PRIMARY, PRIMARY, PRIMARY, GREEN, GREEN]
    ax.bar(range(7), bw, color=colors, alpha=0.72, width=0.62)
    for i, (b, r) in enumerate(zip(bw, rate)):
        ax.text(i, b + 0.35, f"{r:g} GT/s\n{b:g} GB/s", ha="center", va="bottom", fontsize=7.8)
    ax.set_xticks(range(7), gens)
    ax.set_ylim(0, 19.5)
    ax.set_ylabel("单向每 lane 带宽 (GB/s)")
    ax.set_xlabel("PCIe 代数与发布年份")
    ax.grid(True, axis="y", ls="--")
    ax.legend(
        handles=[
            Patch(facecolor=ORANGE, alpha=0.72, label="8b/10b（有效 80%）"),
            Patch(facecolor=PRIMARY, alpha=0.72, label="128b/130b（有效 98.5%）"),
            Patch(facecolor=GREEN, alpha=0.72, label="PAM-4 + FEC + FLIT"),
        ],
        loc="upper left", frameon=False, fontsize=8,
    )
    ax.set_title("每代翻倍：速率之外，编码与调制也在换挡", fontsize=10)
    return save(fig, "6.1", "pcie-gen-roadmap", output_dir)


def _par_vs_serial(output_dir: Path | None) -> Path:
    """2.1 并行总线的 skew 限制 vs 串行差分的内嵌时钟。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    # 左：8 条并行线，上升沿参差到达
    for i in range(8):
        y = i
        t = 0.25 + 0.09 * i
        ax1.plot([0, t, t, 4.0], [y - 0.26, y - 0.26, y + 0.26, y + 0.26], color=PRIMARY, lw=1.2, alpha=0.85)
    ax1.axvline(1.45, color=ORANGE, ls="--", lw=1.2)
    ax1.text(1.52, 7.45, "时钟采样沿", color=ORANGE, fontsize=8.5)
    ax1.annotate("", xy=(0.25, -0.7), xytext=(0.88, -0.7),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax1.text(0.15, -1.3, "skew：各线到达时间差", ha="left", fontsize=8, color=SECONDARY)
    ax1.text(2.05, 1.2, "字宽越宽、线越多\nskew 越大，时钟周期\n必须大于最大 skew\n-> 上限数百 MHz",
             fontsize=8, color="#333333", ha="center", va="center",
             bbox=dict(facecolor="#F7F7F7", edgecolor="#CCCCCC", boxstyle="round,pad=0.4"))
    ax1.set_xlim(0, 4.1)
    ax1.set_ylim(-1.7, 8.2)
    ax1.set_yticks([])
    ax1.set_xlabel("时间")
    ax1.set_title("并行总线：同时发出、不同时到达", fontsize=9.5)

    # 右：一对差分线，边沿里藏着时钟
    t = np.linspace(0, 4, 1200)
    bits = np.where(np.floor(t) % 2 == 0, -1.0, 1.0)
    ax2.plot(t, 1.0 + 0.42 * bits, color=PRIMARY, lw=1.4)
    ax2.plot(t, 1.0 - 0.42 * bits, color=SECONDARY, lw=1.4)
    ax2.text(3.85, 1.62, "D+", ha="right", fontsize=8, color=PRIMARY)
    ax2.text(3.85, 0.32, "D-", ha="right", fontsize=8, color=SECONDARY)
    for tt in (1, 2, 3):
        ax2.axvline(tt, color=GREY, ls=":", lw=1.0)
        ax2.text(tt, 0.08, "边沿", ha="center", fontsize=7.5, color="#555555")
    ax2.annotate("", xy=(1.0, 1.95), xytext=(2.0, 1.95),
                 arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.2))
    ax2.text(1.5, 2.02, "CDR 从边沿恢复时钟", ha="center", fontsize=8, color=GREEN)
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 2.3)
    ax2.set_yticks([])
    ax2.set_xlabel("时间")
    ax2.set_title("串行差分：无 lane 间 skew、时钟内嵌", fontsize=9.5)
    return save(fig, "6.1", "pcie-par-vs-serial", output_dir)


def _protocol_stack(output_dir: Path | None) -> Path:
    """3. 分层协议栈：双端三层并排与逐层作用范围。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.4, height=4.8)
    _canvas(ax, (0, 10), (-0.5, 8.6))
    layers = [
        (0.5, "物理层·电气（PMA）", "差分驱动 · 接收均衡 · CDR · 端接", ORANGE),
        (2.0, "物理层·逻辑（MAC/PCS）", "LTSSM · 加扰 · 8b/10b 或 128b/130b", ACCENT),
        (3.5, "数据链路层", "Seq · LCRC · ACK/NAK 重放 · 信用", SKY),
        (5.0, "事务层", "TLP 生成/解析 · 路由 · 分事务 · 中断", PRIMARY),
    ]
    for y, name, duty, c in layers:
        _box(ax, 0.5, y, 3.4, 1.25, f"{name}\n{duty}", c, fs=8)
        _box(ax, 6.1, y, 3.4, 1.25, f"{name}\n{duty}", c, fs=8)
    ax.text(2.2, 6.75, "RC 端（根复合体）", ha="center", fontsize=10, color="#222222")
    ax.text(7.8, 6.75, "EP 端（端点）", ha="center", fontsize=10, color="#222222")
    # 中间 lane：双单工
    _arr(ax, (3.95, 1.35), (6.05, 1.35), color=PRIMARY, text="发送差分对", fs=7.5, dy=0.1)
    _arr(ax, (6.05, 0.8), (3.95, 0.8), color=SECONDARY, text="接收差分对", fs=7.5, dy=-0.42)
    ax.text(5.0, -0.15, "一条 lane = 4 根线（双单工）", ha="center", fontsize=7.5, color="#555555")
    # 作用范围箭头
    _arr(ax, (3.92, 5.6), (6.08, 5.6), color=PRIMARY, ls="--", style="<|-|>", lw=1.2)
    ax.text(5.0, 5.72, "TLP：端到端", ha="center", fontsize=8, color=PRIMARY)
    _arr(ax, (3.92, 4.1), (6.08, 4.1), color=SKY, ls="--", style="<|-|>", lw=1.2)
    ax.text(5.0, 4.22, "DLLP：逐跳", ha="center", fontsize=8, color=SKY)
    ax.text(5.0, 2.55, "比特流：每段链路\n编码/解码、加扰/解扰", ha="center", va="center", fontsize=7.5, color="#333333")
    ax.text(5.0, 8.1, "下层为上层服务，层层封装；每一层只与对端同名层“对话”", ha="center", fontsize=9, color="#333333")
    return save(fig, "6.1", "pcie-protocol-stack", output_dir)


def _encoding_overhead(output_dir: Path | None) -> Path:
    """4.2 8b/10b 与 128b/130b 的编码开销。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=3.6)
    _canvas(ax, (0, 12), (0, 6))
    ax.text(0.2, 5.4, "8b/10b（Gen1/Gen2）：每 8 bit 数据加 2 bit", fontsize=9.5)
    for i in range(8):
        _box(ax, 0.2 + i * 0.72, 4.2, 0.68, 0.75, f"D{i}", PRIMARY, fs=8)
    for i in range(2):
        _box(ax, 0.2 + 8 * 0.72 + i * 0.55, 4.2, 0.5, 0.75, "ov", SECONDARY, fs=8)
    ax.text(0.2, 3.75, "开销 = 2/10 = 20%，有效 80%", fontsize=8.5, color=SECONDARY)

    ax.text(0.2, 2.75, "128b/130b（Gen3 及以上）：每 128 bit 只加 2 bit 同步头", fontsize=9.5)
    _box(ax, 0.2, 1.55, 7.6, 0.75, "128 bit 数据", PRIMARY, fs=8.5)
    _box(ax, 7.85, 1.55, 0.35, 0.75, "", SECONDARY, fs=8)
    _box(ax, 8.25, 1.55, 0.35, 0.75, "", SECONDARY, fs=8)
    ax.text(8.2, 2.4, "2 bit 同步头", ha="center", fontsize=7.5, color=SECONDARY)
    ax.text(0.2, 1.1, "开销 = 2/130 = 1.54%，有效 98.5%", fontsize=8.5, color=SECONDARY)

    ax.text(0.2, 0.35, "目的：保证直流平衡与连续相同位受限，接收端 CDR 才能持续从边沿恢复时钟；接收端再 XOR 解扰",
            fontsize=8, color="#333333")
    ax.set_title("编码开销：从 20% 降到 1.54%", fontsize=10)
    return save(fig, "6.1", "pcie-encoding-overhead", output_dir)


def _lane_striping(output_dir: Path | None) -> Path:
    """4.3 多 lane 数据条带与 De-skew 重组。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=4.0)
    _canvas(ax, (0, 12), (-0.3, 7))
    for lane in range(4):
        y = 5.6 - lane * 1.05
        ax.text(0.15, y + 0.32, f"Lane {lane}", ha="left", va="center", fontsize=8.5)
        shift = 0.0 if lane < 3 else 0.45
        for k in range(3):
            byte = lane + 4 * k
            _box(ax, 1.25 + k * 1.55 + shift, y, 1.25, 0.64, f"B{byte}", PRIMARY if lane < 3 else ORANGE, fs=8.5)
    ax.text(1.2, 6.55, "条带（Striping）：第 n 个字节发往第 (n mod 4) 条 lane", fontsize=9)
    ax.text(7.2, 5.0, "Lane 3 因走线更长\n晚到 0.45 格（skew）", fontsize=8, color=ORANGE, ha="left")
    _arr(ax, (6.1, 2.6), (6.1, 1.55), color=GREY, lw=1.5)
    ax.text(6.3, 2.05, "De-skew 缓冲重对齐", ha="left", fontsize=8, color="#333333")
    for i in range(12):
        _box(ax, 0.9 + i * 0.88, 0.45, 0.78, 0.64, f"B{i}", GREEN, fs=7.5)
    ax.text(0.9, 0.1, "按序重组后的字节流：硬件缓冲吸收 lane 间歪斜（2.5/5/8 GT/s 约束 20/8/6 ns）",
            fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-lane-striping", output_dir)


def _eye(ax, amp, jitter, noise, seed=0, n=40):
    """叠加多条 3 位轨迹（跳变在 0.5 与 1.5 UI），在 t=1 UI 处形成眼图。"""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2, 300)
    for _ in range(n):
        b0, b1, b2 = rng.integers(0, 2, 3)
        j1 = 0.5 + rng.normal(0, jitter)
        j2 = 1.5 + rng.normal(0, jitter)
        nz = rng.normal(0, noise)
        s0, s1, s2 = (2 * b0 - 1), (2 * b1 - 1), (2 * b2 - 1)
        e1 = 0.5 * (1 + np.tanh((t - j1) / 0.05))
        e2 = 0.5 * (1 + np.tanh((t - j2) / 0.05))
        y = amp * (s0 * (1 - e1) + s1 * (e1 - e2) + s2 * e2) + nz
        ax.plot(t, y, color=PRIMARY, lw=0.7, alpha=0.30)


def _retimer_redriver(output_dir: Path | None) -> Path:
    """4.5 长走线衰减后：Redriver 线性放大 vs Retimer 重切片。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.6, height=3.3)
    specs = [
        (0.45, 0.17, 0.16, "长走线 + 连接器后\n衰减与抖动累积：眼几乎闭合", GREY),
        (0.88, 0.16, 0.14, "Redriver：模拟线性均衡放大\n眼高回来，抖动仍在", ORANGE),
        (1.0, 0.02, 0.045, "Retimer：CDR 重采样再驱动\n眼图重新干净张开", GREEN),
    ]
    for ax, (amp, jit, noi, title, c) in zip(axes, specs):
        _eye(ax, amp, jit, noi, seed=int(amp * 100))
        ax.axhline(0, color=GREY, lw=0.6)
        ax.set_xlim(0, 2)
        ax.set_ylim(-1.45, 1.45)
        ax.set_xticks([1.0], ["眼中心"])
        ax.set_yticks([])
        ax.set_xlabel("时间（2 UI）")
        ax.set_title(title, fontsize=8.8, color=c)
        for spine in ("left", "right"):
            ax.spines[spine].set_visible(False)
    axes[2].annotate("", xy=(1.0, 0.95), xytext=(1.0, -0.95),
                     arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    axes[2].text(1.05, 0.0, "眼高", fontsize=8, color=SECONDARY)
    return save(fig, "6.1", "pcie-retimer-redriver", output_dir)


def _gen_bandwidth(output_dir: Path | None) -> Path:
    """4.6 每 lane 与 x16 单向带宽柱状对比。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.6)
    gens = ["Gen1", "Gen2", "Gen3", "Gen4", "Gen5", "Gen6", "Gen7"]
    lane = [0.25, 0.5, 0.985, 1.969, 3.938, 7.563, 15.125]
    x16 = [4, 8, 15.754, 31.508, 63.015, 121, 242]
    ax1.bar(range(7), lane, color=PRIMARY, alpha=0.75, width=0.62)
    for i, v in enumerate(lane):
        ax1.text(i, v + 0.3, f"{v:g}", ha="center", va="bottom", fontsize=7.5)
    ax1.set_xticks(range(7), gens, fontsize=8)
    ax1.set_ylim(0, 18)
    ax1.set_ylabel("单向每 lane 带宽 (GB/s)")
    ax1.grid(True, axis="y", ls="--")
    ax1.set_title("每 lane 单向带宽 = 传输率 x 编码效率 / 8", fontsize=9)
    ax2.bar(range(7), x16, color=ACCENT, alpha=0.75, width=0.62)
    for i, v in enumerate(x16):
        ax2.text(i, v + 5, f"{v:g}", ha="center", va="bottom", fontsize=7.5)
    ax2.set_xticks(range(7), gens, fontsize=8)
    ax2.set_ylim(0, 280)
    ax2.set_ylabel("x16 单向带宽 (GB/s)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("x16 链路：Gen5 约 63 GB/s，Gen6 约 121 GB/s", fontsize=9)
    return save(fig, "6.1", "pcie-gen-bandwidth", output_dir)


def _pam4_flit(output_dir: Path | None) -> Path:
    """4.7 PAM-4 电平/眼图、FLIT 256B 结构、开销对比（三联）。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=4.2, height=3.5)
    ax = axes[0]
    _canvas(ax, (0, 6), (-1.8, 1.8), "NRZ vs PAM-4：同速率用一半符号率")
    ax.text(0.15, 1.55, "NRZ（PAM-2）", fontsize=8.5, color=PRIMARY)
    ax.plot([0.1, 2.4], [1.0, 1.0], color=PRIMARY, lw=1.5)
    ax.plot([0.1, 2.4], [-1.0, -1.0], color=PRIMARY, lw=1.5)
    ax.plot([0.1, 0.7, 0.7, 1.3, 1.3, 1.9, 1.9, 2.4], [-1, -1, 1, 1, -1, -1, 1, 1], color=PRIMARY, lw=1.0, alpha=0.5)
    ax.annotate("", xy=(1.2, 1.0), xytext=(1.2, -1.0), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax.text(1.28, 0.0, "1 个眼", fontsize=7.5, color=SECONDARY)
    ax.text(3.1, 1.55, "PAM-4（4 电平）", fontsize=8.5, color=GREEN)
    levels = [1.0, 0.33, -0.33, -1.0]
    labels = ["10", "11", "01", "00"]
    for lv, lb in zip(levels, labels):
        ax.plot([3.0, 5.9], [lv, lv], color=GREEN, lw=1.2, alpha=0.7)
        ax.text(5.95, lv, lb, fontsize=7.5, va="center", color="#333333")
    for th in (0.665, 0.0, -0.665):
        ax.plot([3.0, 5.9], [th, th], color=GREY, ls=":", lw=0.9)
    seq = [0, 2, 3, 1, 2]
    xs, ys = [3.0], [levels[seq[0]]]
    for k, s in enumerate(seq):
        xs += [3.0 + 0.55 * (k + 1), 3.0 + 0.55 * (k + 1)]
        ys += [levels[s], levels[s]]
    ax.plot(xs[:-1], ys[:-1], color=GREEN, lw=1.1)
    ax.text(4.45, -1.62, "3 个眼，眼高约 1/3；BER 1e-12 -> 1e-6", ha="center", fontsize=7.5, color=SECONDARY)

    ax = axes[1]
    _canvas(ax, (0, 256), (-0.9, 1.7), "FLIT：Gen6 固定 256 B 介质块")
    _box(ax, 0, 0, 242, 0.9, "242 B 数据（打包 TLP 与 DLLP，可跨边界）", PRIMARY, fs=8)
    _box(ax, 242, 0, 8, 0.9, "", ORANGE, fs=6.5)
    _box(ax, 250, 0, 6, 0.9, "", SECONDARY, fs=6.5)
    ax.annotate("8 B CRC：链路级检错（承接 LCRC 角色）", xy=(246, 0.0), xytext=(232, -0.5),
                fontsize=7.5, color=ORANGE, ha="right",
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("6 B FEC：前向纠错，接收端本地纠错", xy=(253, 0.0), xytext=(232, -0.8),
                fontsize=7.5, color=SECONDARY, ha="right",
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.text(121, 1.25, "242 + 8 + 6 = 256 B，结构紧凑", ha="center", fontsize=8, color="#333333")

    ax = axes[2]
    names = ["8b/10b\nGen1/2", "128b/130b\nGen3~5", "FLIT\nGen6"]
    vals = [20.0, 1.54, 5.47]
    colors = [ORANGE, PRIMARY, GREEN]
    ax.bar(range(3), vals, color=colors, alpha=0.75, width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.5, f"{v:g}%", ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(range(3), names, fontsize=8)
    ax.set_ylim(0, 24)
    ax.set_ylabel("线路开销 (%)")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("开销对比：FLIT 14/256 = 5.47%", fontsize=9)
    return save(fig, "6.1", "pcie-pam4-flit", output_dir)


def _dll_ack_nak(output_dir: Path | None) -> Path:
    """5. 数据链路层：ACK/NAK 与重放缓冲时序。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.0, height=4.8)
    _canvas(ax, (0, 10), (0, 10), "Seq + LCRC + ACK/NAK：把不可靠介质变成可靠链路")
    for x, name, c in ((1.6, "发送端 Tx", PRIMARY), (8.4, "接收端 Rx", ACCENT)):
        _box(ax, x - 1.3, 8.8, 2.6, 0.8, name, c, fs=9)
        ax.plot([x, x], [8.8, 3.3], ls="--", color=GREY, lw=0.9)
    msgs = [
        (8.3, 1.6, 8.4, "① TLP Seq=k", PRIMARY, "-", 0.12),
        (7.55, 8.4, 1.6, "② ACK DLLP（确认到 k）", GREY, "--", 0.12),
        (6.8, 1.6, 8.4, "③ TLP Seq=k+1（LCRC 出错）", PRIMARY, "-", 0.12),
        (6.05, 8.4, 1.6, "④ NAK(k+1)", SECONDARY, "-", 0.12),
        (5.1, 1.6, 8.4, "⑤ 重传 Seq=k+1（从重放缓冲）", GREEN, "-", 0.12),
        (4.35, 8.4, 1.6, "⑥ ACK(k+1)", GREY, "--", 0.12),
    ]
    for y, x0, x1, txt, c, ls, dy in msgs:
        _arr(ax, (x0, y), (x1, y), color=c, ls=ls, lw=1.4, text=txt, fs=7.8, dy=dy)
    _box(ax, 0.2, 0.4, 4.6, 2.4,
         "发送端重放缓冲\n保留未确认（in-flight）TLP 副本\n收到 ACK 才释放\nREPLAY_TIMER 超时也重传", PRIMARY, fs=7.8)
    _box(ax, 5.2, 0.4, 4.6, 2.4,
         "接收端\nLCRC 错或序号不连续 -> 丢弃该包及其后 TLP\n发 NAK 请求重传\n校验通过 -> 送事务层并回 ACK", ACCENT, fs=7.8)
    return save(fig, "6.1", "pcie-dll-ack-nak", output_dir)


def _credit_flow(output_dir: Path | None) -> Path:
    """5.4 信用流控：6 类信用、计数器与归还 DLLP。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    _canvas(ax, (0, 12), (0, 7), "信用流控：先记账再发送，回传延迟不影响吞吐")
    _box(ax, 0.4, 3.6, 4.4, 2.6,
         "发送端 Tx\n\n信用计数（模运算）\nLimit：对端公告的信用上限\nConsumed：已发 TLP 消耗的信用\n仅当 Consumed < Limit 才允许发送",
         PRIMARY, fs=8)
    _box(ax, 7.2, 3.6, 4.4, 2.6,
         "接收端 Rx\n\n6 类接收缓冲：\nPosted / Non-Posted / Completion\n的 Header 与 Data 分开计\n处理完即归还信用",
         ACCENT, fs=8)
    _arr(ax, (4.8, 5.6), (7.2, 5.6), color=PRIMARY, text="TLP：消耗 1 份信用", fs=8, dy=0.12)
    _arr(ax, (7.2, 4.4), (4.8, 4.4), color=SECONDARY, text="InitFC / 归还信用 DLLP：Limit 上调", fs=8, dy=-0.42)
    _box(ax, 0.4, 0.4, 11.2, 2.4,
         "为什么比“发一个等一个确认”快\n"
         "只要每个设备的缓冲足够大、不触及信用上限，发送就无需停顿；信用回传的往返延迟被“额度”吸收\n"
         "同时承载的未确认 TLP 数受两个上限约束：发送端重放缓冲区大小、接收端发放的信用额度",
         SKY, fs=8)
    return save(fig, "6.1", "pcie-credit-flow", output_dir)


def _split_transaction(output_dir: Path | None) -> Path:
    """6.1 分事务：阻塞等待 vs 请求与完成分离。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, ncols=1, width=8.6, height=3.0)
    ax = axes[0]
    _canvas(ax, (0, 12), (0, 3), "阻塞式（等待目标端）：链路被一个事务占住")
    _box(ax, 0.2, 1.0, 2.6, 1.2, "读请求", PRIMARY, fs=8.5)
    _box(ax, 2.9, 1.0, 4.6, 1.2, "链路空等：目标端准备数据", GREY, fs=8.5, ls="--", alpha=0.20)
    _box(ax, 7.6, 1.0, 2.2, 1.2, "完成包", ACCENT, fs=8.5)
    _box(ax, 9.9, 1.0, 1.9, 1.2, "下一请求", PRIMARY, fs=8.5)
    ax.text(0.2, 0.45, "时间 ->", fontsize=8, color="#555555")
    ax = axes[1]
    _canvas(ax, (0, 12), (0, 3), "分事务（Split Transaction）：请求发出即可处理其他流量")
    _box(ax, 0.2, 1.0, 2.4, 1.2, "读请求\nTag=3", PRIMARY, fs=8.5)
    _box(ax, 2.7, 1.0, 2.2, 1.2, "其他 TLP\nTag=4", SKY, fs=8.5)
    _box(ax, 5.0, 1.0, 2.2, 1.2, "其他 TLP\nTag=5", SKY, fs=8.5)
    _box(ax, 7.3, 1.0, 2.0, 1.2, "其他 TLP\nTag=6", SKY, fs=8.5)
    _box(ax, 9.4, 1.0, 2.4, 1.2, "CplD\nTag=3", ACCENT, fs=8.5)
    _arr(ax, (10.6, 2.35), (1.4, 2.35), color=ACCENT, ls="--", style="-|>", lw=1.2)
    ax.text(6.0, 2.45, "完成包按 Tag=3 找回原请求（目标端备货期间链路照常跑）", ha="center", fontsize=8, color=ACCENT)
    return save(fig, "6.1", "pcie-split-transaction", output_dir)


def _tlp_frame(output_dir: Path | None) -> Path:
    """6.3 TLP 帧位域与 3 DW 头字段布局（替换原 ASCII 示意）。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(2, ncols=1, width=9.8, height=5.2)
    ax = axes[0]
    _canvas(ax, (0, 17.4), (0, 3.4), "物理层看到的帧（Gen2，示意，非字节比例）")
    segs = [
        (0.0, 0.9, "STP\n1B", ORANGE),
        (0.9, 1.7, "Seq\n2B", SECONDARY),
        (2.6, 4.0, "TLP Header\n12/16 B", PRIMARY),
        (6.6, 6.8, "Payload\n0~4 KB", SKY),
        (13.4, 1.7, "ECRC\n4B 可选", GREY),
        (15.1, 1.5, "LCRC\n4B", SECONDARY),
        (16.6, 0.8, "END\n1B", ORANGE),
    ]
    for x0, w, txt, c in segs:
        _box(ax, x0, 1.2, w, 1.1, txt, c, fs=7.5, ls="--" if c == GREY else "-")
    ax.annotate("", xy=(0.9, 2.55), xytext=(0.0, 2.55), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.2))
    ax.text(0.45, 2.62, "物理层帧界", ha="center", fontsize=7.5, color=ORANGE)
    ax.annotate("", xy=(15.1, 2.55), xytext=(0.9, 2.55), arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.2))
    ax.text(8.0, 2.62, "数据链路层加：Seq + LCRC（逐跳校验与重传）", ha="center", fontsize=7.5, color=SECONDARY)
    ax.annotate("", xy=(13.4, 0.85), xytext=(2.6, 0.85), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax.text(8.0, 0.5, "事务层生成：TLP 头 + 载荷（ECRC 可选，端到端）", ha="center", fontsize=7.5, color=PRIMARY)

    ax = axes[1]
    _canvas(ax, (-0.2, 12.2), (-1.3, 2.3), "3 DW 头（12 B）字段：配置读时 DW2 是寄存器号，内存读写时是地址")
    cells = [
        "Fmt\nType", "TC\nAttr", "Len\n[9:8]", "Len\n[7:0]",
        "Requester ID\n[15:8]", "Requester ID\n[7:0]", "Tag", "Last/First\nDW BE",
        "Addr[31:24]\n或 Reg#", "Addr[23:16]", "Addr[15:8]", "Addr[7:0]",
    ]
    cols = [PRIMARY, PRIMARY, PRIMARY, PRIMARY, SKY, SKY, ORANGE, ORANGE, ACCENT, ACCENT, ACCENT, ACCENT]
    for i, (txt, c) in enumerate(zip(cells, cols)):
        _box(ax, i, 0.0, 0.96, 1.0, txt, c, fs=6.8)
    for dw, (a, b) in enumerate(((0, 4), (4, 8), (8, 12))):
        ax.annotate("", xy=(b - 0.04, 1.25), xytext=(a, 1.25),
                    arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.0))
        ax.text((a + b) / 2 - 0.02, 1.32, f"DW{dw}（4 B）", ha="center", fontsize=8, color="#333333")
    ax.text(6.0, -0.45, "Fmt/Type 区分读/写/完成/配置；Tag 用于请求与完成匹配；Requester ID 是发起者 BDF",
            ha="center", fontsize=7.8, color="#333333")
    ax.text(6.0, -0.95, "Length 以 DW（4 字节）为单位；BE 标记首/末 DW 中哪些字节有效",
            ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-tlp-frame", output_dir)


def _link_efficiency(output_dir: Path | None) -> Path:
    """6.4 包效率随载荷大小变化，标 4B/128B/1024B 三点。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.4, height=3.8)
    p = np.logspace(np.log10(4), np.log10(4096), 300)
    ax.semilogx(p, p / (p + 20), color=PRIMARY, lw=1.8, label="Gen2：开销 20 B")
    ax.semilogx(p, p / (p + 22), color=SECONDARY, lw=1.5, ls="--", label="Gen3：开销 22 B")
    for pv, txt, off in ((4, "4 B -> 16.7%", (8, 16)), (128, "128 B -> 86.5%", (-14, 12)),
                         (1024, "1024 B -> 98.1%", (-46, 12))):
        eta = pv / (pv + 20)
        ax.plot([pv], [eta], "o", color=PRIMARY, ms=6)
        ax.annotate(txt, xy=(pv, eta), xytext=off, textcoords="offset points", fontsize=8.5, color=PRIMARY)
    ax.axhline(128 / 148, color=GREY, ls=":", lw=1.0)
    ax.text(3900, 0.80, "MPS=128 B 时上限约 86%", ha="right", fontsize=8, color="#555555")
    ax.set_xlim(4, 4096)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel("TLP 载荷 (B，对数刻度)")
    ax.set_ylabel("包效率 η = 载荷 / (载荷 + 开销)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("小包开销占比大：4 B 寄存器访问效率仅约 16%", fontsize=10)
    return save(fig, "6.1", "pcie-link-efficiency", output_dir)


def _routing_modes(output_dir: Path | None) -> Path:
    """7.1 地址路由 / ID 路由 / 隐式路由三联通示意。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.6, height=3.4)

    def base(ax, title):
        _canvas(ax, (0, 10), (0, 6.4), title)
        _box(ax, 0.15, 4.9, 2.0, 0.95, "RC", PRIMARY, fs=8.5)
        _box(ax, 3.5, 4.9, 2.4, 0.95, "Switch", SKY, fs=8.5)
        _box(ax, 7.3, 5.2, 2.5, 0.85, "EP0", ACCENT, fs=8.5)
        _box(ax, 7.3, 2.7, 2.5, 0.85, "EP1", ACCENT, fs=8.5)
        _arr(ax, (2.15, 5.37), (3.5, 5.37), color=GREY, lw=1.2)
        _arr(ax, (5.9, 5.45), (7.3, 5.62), color=GREY, lw=1.2)
        _arr(ax, (5.9, 5.3), (7.3, 3.12), color=GREY, lw=1.2)

    ax = axes[0]
    base(ax, "① 地址路由（内存 / I/O）")
    _arr(ax, (0.4, 4.3), (5.9, 4.3), color=PRIMARY, lw=1.4)
    ax.text(3.1, 3.9, "TLP Addr = 0x8000_1234", ha="center", fontsize=7.5, color=PRIMARY)
    _arr(ax, (6.0, 4.9), (7.6, 5.3), color=PRIMARY, lw=1.4)
    ax.text(8.55, 4.35, "EP0 窗口\n0x8000_0000~\n0x8000_FFFF", ha="center", fontsize=7, color="#333333")
    ax.text(5.0, 1.2, "按地址窗口匹配\n落到哪个窗口就转给哪个端口", ha="center", fontsize=7.5, color="#333333")

    ax = axes[1]
    base(ax, "② ID 路由（Completion / 配置）")
    _arr(ax, (8.5, 3.1), (5.9, 5.2), color=ACCENT, lw=1.4)
    ax.text(4.7, 4.1, "BDF 表：01:00.0 -> 端口 0", ha="center", fontsize=7.2, color=SKY)
    ax.text(5.0, 1.2, "按 BDF 查表定位\nCompletion 沿发起路径逐跳返回", ha="center", fontsize=7.5, color="#333333")

    ax = axes[2]
    base(ax, "③ 隐式路由（广播消息）")
    _arr(ax, (5.9, 5.55), (7.3, 5.62), color=ORANGE, lw=1.6)
    _arr(ax, (5.9, 5.15), (7.3, 3.05), color=ORANGE, lw=1.6)
    ax.text(4.2, 2.2, "PME / 电源管理消息\n发往所有下游端口", ha="center", fontsize=7.2, color=ORANGE)
    ax.text(5.0, 1.2, "广播型消息由 RC 或 Switch\n按路由规则发给所有端口", ha="center", fontsize=7.5, color="#333333")
    return save(fig, "6.1", "pcie-routing-modes", output_dir)


def _bdf_enum(output_dir: Path | None) -> Path:
    """7.3 BDF 位域与深度优先枚举树。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)
    ax1.set_title("BDF：Bus 8 bit + Device 5 bit + Function 3 bit = 16 bit", fontsize=9.5)
    bitfield(
        ax1,
        [
            {"name": "Bus", "hi": 15, "lo": 8, "val": "0000 0001", "color": PRIMARY},
            {"name": "Device", "hi": 7, "lo": 3, "val": "00000", "color": SKY},
            {"name": "Func", "hi": 2, "lo": 0, "val": "000", "color": ORANGE},
        ],
        width=16, h=0.9, bit_ticks=False,
    )
    ax1.set_xlim(-0.5, 16.8)
    ax1.set_ylim(-1.1, 2.2)
    ax1.text(8.0, -0.55, "示例 01:00.0：Bus=0x01, Device=0, Function=0", ha="center", fontsize=8.5, color="#333333")
    ax1.text(8.0, -0.95, "ARI 把 Function 字段加宽，可寻址功能扩展到数千个", ha="center", fontsize=8, color=GREEN)

    _canvas(ax2, (0, 10), (0, 8), "深度优先枚举：遇桥就分配新 Bus 并递归")
    _box(ax2, 0.2, 5.8, 2.0, 0.95, "RC（Bus 0）", PRIMARY, fs=8.5)
    _box(ax2, 3.3, 5.8, 2.2, 0.95, "Switch / 桥\nType 1 Header", ORANGE, fs=7.8)
    _box(ax2, 6.9, 6.0, 2.7, 0.9, "EP 01:00.0\nBus 1, Dev 0, Fn 0", ACCENT, fs=7.8)
    _box(ax2, 6.9, 3.4, 2.7, 0.9, "EP 00:02.0\nBus 0, Dev 2, Fn 0", ACCENT, fs=7.8)
    _arr(ax2, (2.2, 6.27), (3.3, 6.27), color=PRIMARY, lw=1.4)
    _arr(ax2, (5.5, 6.4), (6.9, 6.45), color=ACCENT, lw=1.4)
    _arr(ax2, (2.2, 5.9), (6.9, 3.9), color=GREY, lw=1.1)
    ax2.text(2.75, 6.45, "①", ha="center", fontsize=9, color=PRIMARY)
    ax2.text(6.2, 6.6, "②", ha="center", fontsize=9, color=ACCENT)
    ax2.text(0.6, 2.1, "① 读 Vendor ID != 0xFFFF 判定设备存在\n② 遇桥分配新 Bus 1，对其递归扫描\n③ 每步写 Secondary / Subordinate Bus 寄存器\n④ 记录每个端点的 BDF 与拓扑关系表",
             fontsize=7.5, color="#333333", va="top")
    return save(fig, "6.1", "pcie-bdf-enum", output_dir)


def _lifecycle_flow(output_dir: Path | None) -> Path:
    """7.4 从插卡到驱动就绪的 12 步蛇形流程。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=10.6, height=7.2)
    _canvas(ax, (0, 10.6), (1.0, 9.2), "从插卡到驱动就绪：12 步全生命周期（热插拔移除按逆向执行）")
    steps = [
        ("0 插卡与供电", "PRSNT1#/PRSNT2# 到位检测\n+3.3V / +12V / 3.3Vaux"),
        ("1 复位 Reset", "PERST# 拉低，数字逻辑\n与配置寄存器回到默认"),
        ("2 链路训练 LTSSM", "Detect -> Polling -> Config\n协商 lane 数与速率，进 L0"),
        ("3 链路层初始化", "DL Init 交换状态\n6 类流控信用额度"),
        ("4 配置读", "RC 按 BDF 读 Vendor ID\n设备“现身”"),
        ("5 枚举分配 BDF", "深度优先扫描，遇桥分新 Bus\n写 Secondary/Subordinate"),
        ("6 读 Header 与能力", "Type 0/1、Class Code\nCapability 链表（PM/MSI/AER）"),
        ("7 写 BAR", "先写全 1 读位宽\n再写基址分配内存窗口"),
        ("8 Command 与 Master", "Memory/IO Enable\nBus Master Enable（允许 DMA）"),
        ("9 中断资源配置", "MSI/MSI-X 的地址与数据\n或 INTx 路由到 I/O APIC"),
        ("10 驱动 probe", "ioremap 映射 BAR、注册 irq\n初始化队列与设备寄存器"),
        ("11 驱动就绪", "Driver ready\n可正常收发 I/O"),
    ]
    col_x = [0.2, 3.65, 7.1]
    row_y = [7.4, 5.7, 4.0, 2.3]
    pos = {}
    for idx, (title, body) in enumerate(steps):
        col = idx // 4
        k = idx % 4
        row = k if col != 1 else 3 - k
        x, y = col_x[col], row_y[row]
        color = ORANGE if idx == 0 else (GREEN if idx == 11 else PRIMARY)
        _box(ax, x, y, 3.2, 1.35, f"{title}\n{body}", color, fs=7.8, alpha=0.14)
        pos[idx] = (x, y)
    for idx in range(11):
        x0, y0 = pos[idx]
        x1, y1 = pos[idx + 1]
        if abs(x0 - x1) < 0.1:
            if y1 < y0:
                _arr(ax, (x0 + 1.6, y0), (x1 + 1.6, y1 + 1.35), color=GREY, lw=1.3)
            else:
                _arr(ax, (x0 + 1.6, y0 + 1.35), (x1 + 1.6, y1), color=GREY, lw=1.3)
        else:
            _arr(ax, (x0 + 3.2, y0 + 0.67), (x1, y1 + 0.67), color=GREY, lw=1.3)
    ax.text(0.2, 1.45, "热插拔/移除（逆向）：卸载驱动 -> 停止 I/O -> 释放 BAR 与中断 -> FLR/复位 -> 回收 BDF",
            fontsize=8.5, color=SECONDARY)
    ax.text(0.2, 1.05, "任何一环缺失，设备都无法被正常使用", fontsize=8.5, color="#333333")
    return save(fig, "6.1", "pcie-lifecycle-flow", output_dir)


def _msi_compare(output_dir: Path | None) -> Path:
    """8. INTx / MSI / MSI-X 三种中断机制对比。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.8, height=3.2)
    ax = axes[0]
    _canvas(ax, (0, 10), (0, 6), "① INTx：传统边带中断线")
    _box(ax, 0.2, 4.2, 2.6, 0.9, "EP", PRIMARY, fs=8.5)
    _box(ax, 3.8, 4.2, 2.6, 0.9, "I/O APIC", ORANGE, fs=8.5)
    _box(ax, 7.3, 4.2, 2.5, 0.9, "CPU", ACCENT, fs=8.5)
    _arr(ax, (2.8, 4.65), (3.8, 4.65), color=ORANGE, text="INTA#", fs=7.2, dy=0.08)
    _arr(ax, (6.4, 4.65), (7.3, 4.65), color=ORANGE, text="GSI", fs=7.2, dy=0.08)
    ax.text(5.0, 2.3, "共享中断线 A/B/C/D、需轮询\n需经 I/O APIC，性能较差", ha="center", fontsize=7.8, color="#333333")

    ax = axes[1]
    _canvas(ax, (0, 10), (0, 6), "② MSI：用内存写消息触发中断")
    _box(ax, 0.2, 4.2, 2.6, 0.9, "EP", PRIMARY, fs=8.5)
    _box(ax, 7.3, 4.2, 2.5, 0.9, "CPU", ACCENT, fs=8.5)
    _arr(ax, (2.8, 4.65), (7.3, 4.65), color=PRIMARY, text="内存写 TLP", fs=7.2, dy=0.08)
    ax.text(5.0, 2.3, "写 addr=0xFEE0_0000, data=向量\n无需中断线，绕过 I/O APIC 直达 CPU\n向量数较少、地址固定", ha="center", fontsize=7.8, color="#333333")

    ax = axes[2]
    _canvas(ax, (0, 10), (0, 6), "③ MSI-X：每向量独立地址与数据")
    _box(ax, 0.1, 3.9, 4.5, 1.5, "EP\nMSI-X Table\n向量 0..N：各自 addr + data", PRIMARY, fs=7.5)
    _box(ax, 7.3, 4.2, 2.5, 0.9, "CPU", ACCENT, fs=8.5)
    _arr(ax, (4.6, 4.65), (7.3, 4.65), color=ACCENT, text="按向量投递", fs=7.2, dy=0.08)
    ax.text(5.0, 2.0, "可配数千个向量、互不共享\nNVMe / 高性能网卡的标配", ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-msi-compare", output_dir)


def _tc_vc(output_dir: Path | None) -> Path:
    """9. TC 映射到 VC：独立缓冲与仲裁实现 HoL 隔离。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    _canvas(ax, (0, 12), (0, 7), "TC（流量类别）-> VC（虚拟通道）：各 VC 独立缓冲与信用")
    groups = [
        ("TC0 ~ TC3", "VC0", PRIMARY, 5.4),
        ("TC4 ~ TC5", "VC1", SKY, 3.5),
        ("TC6 ~ TC7", "VC2", ORANGE, 1.6),
    ]
    for tc, vc, c, y in groups:
        _box(ax, 0.3, y, 2.3, 1.2, tc, GREY, fs=8.5)
        _box(ax, 3.5, y, 2.9, 1.2, f"{vc}\n独立缓冲 + 独立信用", c, fs=8.2)
        _arr(ax, (2.6, y + 0.6), (3.5, y + 0.6), color=c, lw=1.3)
    _box(ax, 7.2, 2.2, 2.2, 4.4, "VC 仲裁\n\n严格优先级\n或\n加权轮询", ACCENT, fs=8.5)
    for _, vc, c, y in groups:
        _arr(ax, (6.4, y + 0.6), (7.2, 4.4), color=c, lw=1.2)
    _box(ax, 9.9, 3.4, 1.9, 2.0, "物理链路\nlane", PRIMARY, fs=8.5)
    _arr(ax, (9.4, 4.4), (9.9, 4.4), color=ACCENT, lw=1.4)
    ax.text(6.0, 0.55,
            "默认只有 VC0 对应 TC0，其余 TC 全部塌缩到 VC0；一条 VC 阻塞不影响其他 VC（头阻塞隔离）",
            ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-tc-vc", output_dir)


def _ordering(output_dir: Path | None) -> Path:
    """10. 有序性规则与 Producer-Consumer 保序。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.6)
    _canvas(ax1, (0, 10), (0, 7), "允许超越的两种情形（避免死锁）")
    ax1.annotate("", xy=(9.7, 1.0), xytext=(0.2, 1.0), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.1))
    ax1.text(9.6, 0.55, "时间 ->", ha="right", fontsize=7.5, color="#555555")
    _box(ax1, 0.3, 5.0, 7.6, 1.0, "Posted 写 A：占用时间最长", ORANGE, fs=8)
    _box(ax1, 2.2, 3.5, 2.4, 1.0, "NP 读 B", PRIMARY, fs=8)
    _box(ax1, 3.2, 2.0, 2.4, 1.0, "Cpl 返回", ACCENT, fs=8)
    ax1.text(4.85, 4.0, "结束早于 P -> 越过：写不堵读", ha="left", va="center", fontsize=7.5, color=SECONDARY)
    ax1.text(5.85, 2.5, "结束早于 P -> 越过：读不被写堵", ha="left", va="center", fontsize=7.5, color=SECONDARY)
    ax1.text(0.2, 0.15, "同类事务默认保序；Attr 中的 Relaxed Ordering 位可再放宽", fontsize=7.5, color="#333333")

    _canvas(ax2, (0, 10), (0, 7), "Producer-Consumer：保序保证标志可见时数据已就位")
    _box(ax2, 0.3, 4.4, 3.4, 1.4, "生产者\n1 写数据（Posted）\n2 写标志（Posted）", ORANGE, fs=7.8)
    _box(ax2, 6.0, 4.4, 3.6, 1.4, "消费者\n1 读标志（Non-Posted）\n2 读数据（Non-Posted）", PRIMARY, fs=7.8)
    _arr(ax2, (3.7, 5.1), (6.0, 5.1), color=ORANGE, text="数据先于标志可见", fs=7.2, dy=0.08)
    ax2.text(5.0, 2.3, "有序性模型的目标：在不死锁、\n不破坏同步语义的前提下尽量放宽顺序",
             ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-ordering", output_dir)


def _aer_severity(output_dir: Path | None) -> Path:
    """11. 错误分级与 AER 上报路径。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.8, height=4.4)
    _canvas(ax, (0, 12), (0, 7), "错误分级：先判严重程度，再经 AER 记录并由 MSI 上报")
    _box(ax, 3.4, 5.9, 5.2, 0.9, "错误检测：LCRC/CRC 失败 · 收到 Poisoned TLP · 链路失步", GREY, fs=8)
    boxes = [
        (0.3, "Correctable 可纠正\n上报但不中断\n例：重传成功、数据毛刺", GREEN),
        (4.15, "Non-Fatal 非致命\n驱动处理\n例：Poisoned TLP、未定义命令", ORANGE),
        (8.0, "Fatal 致命\n复位端点或链路\n例：链路/功能不可恢复", SECONDARY),
    ]
    for x, txt, c in boxes:
        _box(ax, x, 3.3, 3.7, 1.7, txt, c, fs=8)
        _arr(ax, (6.0, 5.9), (x + 1.85, 5.0), color=GREY, lw=1.1)
    _box(ax, 1.0, 1.2, 4.4, 1.1, "AER 能力寄存器：记录错误源与状态", PRIMARY, fs=8.5)
    _box(ax, 6.6, 1.2, 4.4, 1.1, "经 MSI 发错误消息 -> OS/驱动", ACCENT, fs=8.5)
    for x, target in ((0.3, 2.2), (4.15, 4.6), (8.0, 8.8)):
        _arr(ax, (x + 1.85, 3.3), (target, 2.3), color=GREY, lw=1.0)
    _arr(ax, (5.4, 1.75), (6.6, 1.75), color=ACCENT, lw=1.3)
    ax.text(6.0, 0.45, "Poisoned TLP：数据受损打上毒位继续传，接收方判定事务失败，防止静默篡改",
            ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-aer-severity", output_dir)


def _iommu_ats(output_dir: Path | None) -> Path:
    """12. 传统 DMA / IOMMU / ATS 三条地址路径对比。"""
    plt = setup_matplotlib()
    fig, axes = panel_grid(3, width=3.8, height=3.4)
    ax = axes[0]
    _canvas(ax, (0, 10), (0, 6), "① 传统 DMA：直接物理地址")
    _box(ax, 0.2, 4.2, 2.4, 0.9, "EP", PRIMARY, fs=8.5)
    _box(ax, 7.0, 4.2, 2.8, 0.9, "Host 内存", ACCENT, fs=8.5)
    _arr(ax, (2.6, 4.65), (7.0, 4.65), color=ORANGE, text="物理地址直写", fs=7.5, dy=0.08)
    ax.text(5.0, 2.2, "多设备共享物理地址，隔离差\nOS 只能靠 Bounce Buffer 中转", ha="center", fontsize=7.5, color="#333333")

    ax = axes[1]
    _canvas(ax, (0, 10), (0, 6), "② IOMMU：总线地址翻译 + 域隔离")
    _box(ax, 0.1, 4.2, 1.8, 0.9, "EP", PRIMARY, fs=8.5)
    _box(ax, 3.2, 3.5, 3.2, 2.0, "IOMMU\n页表翻译\n域隔离\n(VT-d / AMD-Vi)", ORANGE, fs=7.5)
    _box(ax, 7.5, 4.2, 2.4, 0.9, "Host 内存", ACCENT, fs=8.5)
    _arr(ax, (1.9, 4.65), (3.2, 4.6), color=PRIMARY, text="IOVA", fs=7.2, dy=0.08)
    _arr(ax, (6.4, 4.6), (7.5, 4.65), color=ACCENT, text="物理", fs=7.2, dy=0.08)
    ax.text(5.0, 1.9, "IOVA（总线地址）经页表翻译为物理地址\nDMA 安全与直通虚拟化（VFIO）的基础", ha="center", fontsize=7.5, color="#333333")

    ax = axes[2]
    _canvas(ax, (0, 10), (0, 6), "③ ATS：设备缓存翻译，减少穿越")
    _box(ax, 0.1, 3.5, 3.4, 2.1, "EP\nDevTLB\n缓存翻译结果", PRIMARY, fs=7.8)
    _box(ax, 7.4, 4.2, 2.5, 0.9, "Host 内存", ACCENT, fs=8.5)
    _arr(ax, (3.5, 4.65), (7.4, 4.65), color=GREEN, text="直接物理 DMA", fs=7.0, dy=0.15)
    _arr(ax, (3.5, 3.9), (5.4, 2.4), color=ORANGE, lw=1.2)
    ax.text(4.1, 3.2, "缺页 -> PRI 请求内核", ha="right", fontsize=7.0, color=ORANGE)
    ax.text(5.0, 1.2, "ACS 提供端点间 P2P 直访的隔离域", ha="center", fontsize=7.5, color="#333333")
    return save(fig, "6.1", "pcie-iommu-ats", output_dir)


def _bw_example(output_dir: Path | None) -> Path:
    """13. 例1 Gen4 x4 NVMe：换算流程与理论/实际吞吐。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9)
    _canvas(ax1, (0, 6), (0, 8), "Gen4 x4 单向带宽换算")
    flow = [
        ("16.0 GT/s（每 lane 线路速率）", PRIMARY),
        ("x 4 lane = 64.0 GT/s", PRIMARY),
        ("x 128/130 编码效率 = 63.015 GT/s", ACCENT),
        ("÷ 8 bit/B = 7.877 GB/s", GREEN),
    ]
    for i, (txt, c) in enumerate(flow):
        y = 6.4 - i * 1.7
        _box(ax1, 0.2, y, 5.6, 1.1, txt, c, fs=8.5)
        if i < 3:
            _arr(ax1, (3.0, y), (3.0, y - 0.6), color=GREY, lw=1.3)
    ax1.text(3.0, 0.6, "双向约 15.75 GB/s（理论）", ha="center", fontsize=8.5, color=SECONDARY)

    _canvas(ax2, (0, 10), (0, 8), "理论 vs 实际吞吐")
    labels = ["单向理论", "单向实际 70%", "单向实际 90%", "双向理论"]
    vals = [7.877, 7.877 * 0.7, 7.877 * 0.9, 15.754]
    colors = [PRIMARY, SKY, ACCENT, ORANGE]
    ax2.bar(range(4), vals, color=colors, alpha=0.75, width=0.55)
    for i, v in enumerate(vals):
        ax2.text(i, v + 0.3, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(range(4), labels, fontsize=7.5)
    ax2.set_ylim(0, 18.5)
    ax2.set_ylabel("带宽 (GB/s)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("应用层吞吐通常为理论值的 70%~90%", fontsize=9)
    return save(fig, "6.1", "pcie-bw-example", output_dir)


def _ber_budget(output_dir: Path | None) -> Path:
    """14. BER 与 Q 值：1e-12 与 1e-6 两点，说明 PAM-4 需要 FEC。"""
    import math

    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=7.4, height=3.9)
    q = np.linspace(3.0, 8.5, 400)
    ber = np.array([0.5 * math.erfc(x / math.sqrt(2)) for x in q])
    ax.semilogy(q, ber, color=PRIMARY, lw=2.0, label="BER = Q(眼图张开量 / 噪声+抖动)")
    for x, lab, c in ((7.03, "NRZ 目标 1e-12\n(Q ≈ 7.0)", GREEN), (4.75, "PAM-4 原始 1e-6\n(Q ≈ 4.8)", SECONDARY)):
        y = 0.5 * math.erfc(x / math.sqrt(2))
        ax.plot([x], [y], "o", color=c, ms=7)
        ax.annotate(lab, xy=(x, y), xytext=(-10 if x > 6 else 12, 12 if x > 6 else -28),
                    textcoords="offset points", fontsize=8.5, color=c,
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.9))
    ax.axhspan(1e-17, 1e-12, color=GREEN, alpha=0.06)
    ax.text(3.15, 3e-16, "FEC 纠错后可回到 1e-15 级", fontsize=8, color=GREEN)
    ax.set_xlim(3.0, 8.5)
    ax.set_ylim(1e-17, 1e-2)
    ax.set_yticks([1e-16, 1e-14, 1e-12, 1e-10, 1e-8, 1e-6, 1e-4, 1e-2])
    ax.set_yticklabels(["1e-16", "1e-14", "1e-12", "1e-10", "1e-8", "1e-6", "1e-4", "1e-2"])
    ax.minorticks_off()
    ax.set_xlabel("Q = aperture x swing / sigma(jitter + noise)：眼高除以噪声与抖动")
    ax.set_ylabel("误码率 BER（对数刻度）")
    ax.grid(True, which="major", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("误码率由眼图张开量与噪声/抖动之比决定", fontsize=10)
    return save(fig, "6.1", "pcie-ber-budget", output_dir)


def _hotplug_pins(output_dir: Path | None) -> Path:
    """15.2 热插拔引脚：长度不同的插卡引脚与关键信号。"""
    plt = setup_matplotlib()
    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.8)
    _canvas(ax1, (0, 8), (0, 6), "插卡引脚长短不同：PRSNT# 最短")
    from matplotlib.patches import Rectangle

    ax1.add_patch(Rectangle((0.2, 0.8), 1.5, 4.4, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.3))
    ax1.text(0.95, 3.0, "扩展卡\n金手指", ha="center", va="center", fontsize=8, rotation=90)
    pins = [(4.4, 3.9, "电源 / 地（长）", GREEN), (3.0, 3.1, "信号（中）", PRIMARY), (1.6, 2.3, "PRSNT1#/PRSNT2#（短）", SECONDARY)]
    for y, x_end, name, c in pins:
        ax1.plot([1.7, x_end], [y + 0.18, y + 0.18], color=c, lw=3.0)
        ax1.plot([1.7, x_end], [y - 0.18, y - 0.18], color=c, lw=3.0)
        ax1.text(x_end + 0.1, y, name, va="center", fontsize=7.8, color=c)
    ax1.axvline(3.6, color=GREY, ls="--", lw=1.1)
    ax1.text(3.6, 5.55, "插槽接触面", ha="center", fontsize=7.5, color="#555555")
    ax1.text(0.2, 0.25, "插到位顺序：长引脚先接通，PRSNT# 最后接通 -> 确认卡已到位", fontsize=7.5, color="#333333")

    _canvas(ax2, (0, 10), (0, 6), "热插拔与电源管理关键引脚")
    rows = [
        ("PRSNT1# / PRSNT2#", "到位检测：最短，卡完全插好才接通", SECONDARY),
        ("PERST#", "基本复位：拉低使数字逻辑与配置寄存器复位", ORANGE),
        ("WAKE#", "备用电源域：待机时拉低请求唤醒主机", GREEN),
        ("REFCLK+ / REFCLK-", "参考时钟差分对", PRIMARY),
        ("CLKREQ#", "运行所需时钟请求，配合 ASPM 省电", SKY),
    ]
    for i, (name, desc, c) in enumerate(rows):
        y = 4.9 - i * 1.05
        _box(ax2, 0.2, y, 3.0, 0.85, name, c, fs=7.8)
        ax2.text(3.4, y + 0.42, desc, va="center", fontsize=7.5, color="#333333")
    return save(fig, "6.1", "pcie-hotplug-pins", output_dir)


def _aspm_states(output_dir: Path | None) -> Path:
    """15.3 ASPM 链路低功耗状态与唤醒路径。"""
    plt = setup_matplotlib()
    fig, (ax,) = panel_grid(1, width=8.8, height=3.6)
    _canvas(ax, (0, 12), (0, 6), "ASPM：链路空闲时逐级降功耗，唤醒延迟逐级变长")
    states = [
        (0.2, "L0\n正常工作\n数据收发", PRIMARY, "功耗 100%"),
        (3.05, "L0s\nlane 级快速待机\n唤醒最快", SKY, "功耗略降"),
        (5.9, "L1 / L1.1 / L1.2\n链路级休眠\n时钟可停走", ACCENT, "功耗更低"),
        (8.75, "L2\n深度休眠\n仅保留唤醒电路", ORANGE, "3.3Vaux 维持"),
    ]
    for x, txt, c, pw in states:
        _box(ax, x, 3.4, 2.45, 1.7, txt, c, fs=8.2)
        ax.text(x + 1.22, 3.05, pw, ha="center", fontsize=7.5, color="#555555")
    for i in range(3):
        x0 = states[i][0] + 2.45
        x1 = states[i + 1][0]
        _arr(ax, (x0, 4.65), (x1, 4.65), color=ORANGE, lw=1.3)
        _arr(ax, (x1, 3.85), (x0, 3.85), color=GREEN, lw=1.2, ls="--")
    ax.text(5.0, 5.55, "向右：空闲时逐级进入更深低功耗（橙色实线）；向左：唤醒回 L0（绿色虚线）", ha="center", fontsize=8, color="#333333")
    _arr(ax, (10.0, 2.35), (1.4, 2.35), color=SECONDARY, lw=1.4, style="-|>")
    ax.text(5.6, 2.55, "L2 退出靠 Wake# 或 Beacon 唤醒，重新训练后回到 L0", ha="center", fontsize=8, color=SECONDARY)
    ax.text(5.6, 1.45, "L0s 唤醒延迟最低，L2 最省电但唤醒最慢；ASPM 与 CLKREQ# 配合关时钟", ha="center", fontsize=7.8, color="#333333")
    return save(fig, "6.1", "pcie-aspm-states", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _layer_encapsulation(output_dir),
        _gen_roadmap(output_dir),
        _par_vs_serial(output_dir),
        _protocol_stack(output_dir),
        _encoding_overhead(output_dir),
        _lane_striping(output_dir),
        _retimer_redriver(output_dir),
        _gen_bandwidth(output_dir),
        _pam4_flit(output_dir),
        _dll_ack_nak(output_dir),
        _credit_flow(output_dir),
        _split_transaction(output_dir),
        _tlp_frame(output_dir),
        _link_efficiency(output_dir),
        _routing_modes(output_dir),
        _bdf_enum(output_dir),
        _lifecycle_flow(output_dir),
        _msi_compare(output_dir),
        _tc_vc(output_dir),
        _ordering(output_dir),
        _aer_severity(output_dir),
        _iommu_ats(output_dir),
        _bw_example(output_dir),
        _ber_budget(output_dir),
        _hotplug_pins(output_dir),
        _aspm_states(output_dir),
    ]
