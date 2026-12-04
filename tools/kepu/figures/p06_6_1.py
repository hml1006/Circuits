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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_layer_encapsulation(output_dir)]
