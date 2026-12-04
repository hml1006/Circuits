"""4.53 芯片测试与硅后验证：CP/FT/SLT 流程与 bring-up 分层。"""

from pathlib import Path

from common import ACCENT, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.53"]

DOT = r"""
digraph test {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.34;
  ranksep=0.42;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.12,0.06", fontsize=9.5];
  edge [color="#444444", penwidth=1.0, arrowsize=0.65];

  wafer [label="晶圆", fillcolor="#F2F2F2", color="#777777"];
  cp    [label="CP\n晶圆测试", fillcolor="#FFF4E0", color="#D55E00"];
  pkg   [label="封装", fillcolor="#F2F2F2", color="#777777"];
  ft    [label="FT\n成品测试", fillcolor="#FFF4E0", color="#D55E00"];
  slt   [label="SLT\n系统级测试", fillcolor="#E8F5EE", color="#009E73"];
  ship  [label="出货", fillcolor="#F2F2F2", color="#777777"];
  fa    [label="失效分析 FA\n电学定位 → 物理根因", fillcolor="#F5E6F0", color="#CC79A7"];
  fix   [label="设计 / 工艺 / 封装 / 测试改进", fillcolor="#F5E6F0", color="#CC79A7"];

  wafer -> cp -> pkg -> ft -> slt -> ship;
  cp -> fa [style=dashed, color="#D55E00", label="fail"];
  ft -> fa [style=dashed, color="#D55E00", label="fail"];
  slt -> fa [style=dashed, color="#D55E00", label="fail"];
  fa -> fix [style=dashed, color="#CC79A7"];
  fix -> cp [style=dashed, color="#CC79A7", constraint=false, label="回归"];
}
"""

STEPS = [
    ("① 断电检查：焊接、短路、上下拉", "#EAF2F8", PRIMARY),
    ("② 分路上电：电压、电流、复位", "#E3F0FA", PRIMARY),
    ("③ JTAG：TAP、IDCODE、BYPASS", "#EAF2F8", PRIMARY),
    ("④ 寄存器：默认值、读写掩码", "#FFF4E0", SECONDARY),
    ("⑤ 时钟：参考时钟、PLL lock", "#FFF4E0", SECONDARY),
    ("⑥ 接口：内部/外部回环", "#E8F5EE", ACCENT),
    ("⑦ 系统：并发、压力、低功耗", "#E8F5EE", ACCENT),
]


def _flow(output_dir: Path | None) -> Path:
    return save_dot(DOT, "4.53", "test-flow", output_dir)


def _ladder(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    for i, (label, fc, ec) in enumerate(STEPS):
        y = 0.75 + i * 0.95
        width = 5.6 + i * 0.38
        ax.add_patch(
            FancyBboxPatch(
                (0.55, y), width, 0.66, boxstyle="round,pad=0.02",
                facecolor=fc, edgecolor=ec, linewidth=1.2,
            )
        )
        ax.text(0.75, y + 0.33, label, va="center", fontsize=8.8, color="#333333")

    ax.add_patch(
        FancyArrowPatch((9.9, 0.75), (9.9, 7.05), arrowstyle="-|>", color="#777777",
                        linewidth=1.2, mutation_scale=11)
    )
    ax.text(10.12, 3.9, "越往上越接近真实系统", rotation=90, va="center",
            fontsize=8.5, color="#777777")

    ax.add_patch(
        Rectangle((0.42, 3.55), 7.9, 0.9, fill=False, edgecolor=SECONDARY,
                  linewidth=1.1, linestyle="--")
    )
    ax.text(8.55, 3.62, "失败即停\n不带病上跑", fontsize=8.2, color=SECONDARY, va="bottom")

    ax.text(0.45, 7.75, "硅后 Bring-up：一层一层点亮的阶梯", fontsize=11.5,
            fontweight="bold", color="#333333")
    ax.text(0.45, 0.25, "每层记录通过证据；电源与复位不正常时，不要先怀疑 die。",
            fontsize=8.5, color="#555555")

    return save_svg(fig, "4.53", "bringup-ladder", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_flow(output_dir), _ladder(output_dir)]
