"""4.52 数字设计签核与可制造性：签核证据链与 CDC 握手时序。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.52"]

DOT = r"""
digraph signoff {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#444444", penwidth=1.0, arrowsize=0.65];

  ver  [label="设计版本\nRTL/网表 + 校验和", fillcolor="#FFF4E0", color="#D55E00"];
  env  [label="约束 / 库 / 规则\n模式与工艺角", fillcolor="#F5E6F0", color="#CC79A7"];

  subgraph cluster_checks {
    label="并行检查";
    fontsize=9;
    color="#BBBBBB";
    style="rounded,dashed";
    lint [label="Lint"];
    cdc  [label="CDC"];
    rdc  [label="RDC"];
    sta  [label="STA"];
    dfm  [label="DFM/DFY"];
  }

  wv   [label="例外审批\nwaiver + 责任人", fillcolor="#FDE8D7", color="#D55E00"];
  rep  [label="报告归档\n可复现证据", fillcolor="#E8F5EE", color="#009E73"];
  tape [label="流片候选", fillcolor="#F2F2F2", color="#777777"];

  ver -> env [label="固化"];
  env -> lint; env -> cdc; env -> rdc; env -> sta; env -> dfm;
  lint -> wv; cdc -> wv; rdc -> wv; sta -> wv; dfm -> wv;
  wv -> rep -> tape;
}
"""


def _chain(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.52", "signoff-chain", output_dir)


def _handshake(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    ax.set_xlim(0, 31)
    ax.set_ylim(0, 8.4)
    ax.axis("off")

    def wave(y, segments, label, color, height=0.55):
        for t0, t1, level in segments:
            ax.plot([t0, t1], [y + level * height] * 2, color=color, linewidth=2.0,
                    solid_capstyle="butt")
            if t1 < 30:
                ax.plot([t1, t1], [y, y + height], color=color, linewidth=1.2,
                        linestyle=":")
        ax.text(-0.6, y + height / 2, label, ha="right", va="center",
                fontsize=9, color=color)

    wave(7.2, [(0, 4, 0), (4, 24, 1), (24, 30, 0)], "req_s", SECONDARY)
    wave(6.1, [(0, 8, 0), (8, 26, 1), (26, 30, 0)], "sync1", PRIMARY)
    wave(5.0, [(0, 14, 0), (14, 27, 1), (27, 30, 0)], "req_d", PRIMARY)
    wave(3.9, [(0, 16, 0), (16, 28, 1), (28, 30, 0)], "ack_d", ACCENT)
    wave(2.8, [(0, 24, 0), (24, 30, 1)], "ack_s", ACCENT)

    ax.add_patch(
        plt.Rectangle((2, 1.02), 22, 0.42, facecolor="#FFF4E0", edgecolor=SECONDARY,
                      linewidth=1.2)
    )
    ax.text(13, 0.72, "data_s 保持有效", ha="center", fontsize=8.8, color=SECONDARY)

    for x, text in [(0, "0"), (5, "5"), (10, "10"), (15, "15"), (20, "20"),
                    (25, "25"), (30, "30")]:
        ax.text(x, 0.1, text, ha="center", fontsize=8, color="#777777")
    ax.text(15, -0.35, "时间 / ns（示意：源 100 MHz，目的 150 MHz）",
            ha="center", fontsize=9, color="#555555")

    ax.annotate("两级同步\n约 2 个目的时钟", xy=(8, 6.2), xytext=(9.2, 8.0),
                fontsize=8.2, color=PRIMARY,
                arrowprops={"arrowstyle": "->", "color": PRIMARY, "lw": 0.9})
    ax.annotate("见到 ack 才撤 req", xy=(24, 7.3), xytext=(18.5, 8.0),
                fontsize=8.2, color=SECONDARY,
                arrowprops={"arrowstyle": "->", "color": SECONDARY, "lw": 0.9})

    return save_svg(fig, "4.52", "cdc-handshake", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_chain(output_dir), _handshake(output_dir)]
