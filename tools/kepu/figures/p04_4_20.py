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


def build(output_dir: Path | None = None) -> list[Path]:
    return [_topology(output_dir), _handshake(output_dir)]
