"""4.51 MEMS 封装与流程：晶圆级硅帽封装与气压-Q 关系。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.51"]

DOT = r"""
digraph wlp {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.5;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#444444", penwidth=1.1, arrowsize=0.7];

  mems [label="MEMS 晶圆\n结构已释放", fillcolor="#FDE8D7", color="#D55E00"];
  cap  [label="帽晶圆\n刻出空腔", fillcolor="#F5E6F0", color="#CC79A7"];
  bond [label="对准键合\n±2 μm", fillcolor="#E8F5EE", color="#009E73"];
  seal [label="整片密封\n每颗 die 一个腔"];
  dice [label="划片"];
  pkg  [label="塑封 / QFN\n硅帽挡住塑封料", fillcolor="#F2F2F2", color="#777777"];

  mems -> bond [label="结构面朝上"];
  cap  -> bond [label="腔面朝下"];
  bond -> seal [label="300~450°C"];
  seal -> dice -> pkg;
}
"""

VACUUM = [
    ((100, 760), 55, "加速度计 / 压力传感器", "#EAF2F8", PRIMARY),
    ((1, 10), 320, "麦克风", "#FFF4E0", SECONDARY),
    ((0.01, 0.1), 3200, "陀螺仪", "#E8F5EE", ACCENT),
    ((0.0001, 0.001), 32000, "谐振器 / 滤波器", "#F5E6F0", "#CC79A7"),
]


def _wlp(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.51", "mems-wlp-flow", output_dir)


def _vacuum_q(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    for (p_lo, p_hi), q, label, fc, ec in VACUUM:
        ax.hlines(q, p_lo, p_hi, color=ec, linewidth=4.0, alpha=0.85)
        ax.text(p_hi * 1.15, q, label, va="center", fontsize=9, color=ec)
        ax.plot([p_hi, p_hi], [q / 3, q * 3], color=ec, linewidth=0.9, linestyle=":")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-4, 1e5)
    ax.set_ylim(10, 1e5)
    ax.set_xticks([1e-4, 1e-2, 1, 1e2, 1e4])
    ax.set_xticklabels(["0.0001", "0.01", "1", "100", "10000"])
    ax.set_yticks([10, 100, 1000, 10000, 100000])
    ax.set_xlabel("封装气压（Torr，对数刻度）")
    ax.set_ylabel("典型 Q 值（对数刻度）")
    ax.grid(True, which="major", linestyle="--", linewidth=0.6)
    ax.set_title("气压越低，Q 越高：按应用选封装等级", fontsize=12)
    ax.text(1.5e-4, 1.35e4, "示意：取表中小跨度数量级\n的中点，非精确曲线",
            fontsize=8.5, color="#666666")
    return save_svg(fig, "4.51", "mems-vacuum-q", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_wlp(output_dir), _vacuum_q(output_dir)]
