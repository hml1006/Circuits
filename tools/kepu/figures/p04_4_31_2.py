"""4.31.2 全集成 PLL：集成设计闭环与噪声耦合路径。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.31.2"]

PLL_FLOW = r"""
digraph pllflow {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.38;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.06", fontsize=10];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  spec [label="1 规格：相位噪声 / 杂散 / 抖动 / 功耗", fillcolor="#FFF4E0", color="#D55E00"];
  loop [label="2 环路参数：带宽、相位裕度、分频比"];
  block [label="3 模块设计\nVCO / CP / PFD / 分频器"];
  budget [label="4 噪声预算：各模块分到多少"];
  layout [label="5 版图：匹配、屏蔽、去耦、电感"];
  post [label="6 提取寄生后仿真"];
  check [label="7 噪声 / 杂散 / 锁定达标？", shape=diamond, style="filled", fillcolor="#F5E6F0", color="#CC79A7", margin="0.02,0.02"];
  sign [label="签核", fillcolor="#E8F5EE", color="#009E73"];

  spec -> loop -> block -> budget -> layout -> post -> check;
  check -> sign [label=" 是"];
  check -> block [label=" 否：改模块 / 版图", style=dashed, color="#D55E00", fontcolor="#D55E00"];
}
"""


def _coupling_paths(output_dir: Path | None) -> Path:
    """数字开关、电源纹波与衬底噪声耦合进 PLL 敏感模块的路径。"""
    plt = setup_matplotlib()
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(9.6, 4.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fs=8.8, dashed=False):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.04",
                facecolor=fc, edgecolor=ec, linewidth=1.3,
                linestyle="dashed" if dashed else "solid",
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    # 干扰源
    box(0.2, 3.65, 2.3, 0.9, "数字开关\nΔI / 地弹", "#F2F2F2", "#777777")
    box(0.2, 2.25, 2.3, 0.9, "DC-DC 纹波\n电源波动", "#F2F2F2", "#777777")
    box(0.2, 0.85, 2.3, 0.9, "衬底注入\n电阻 / 结电容", "#F2F2F2", "#777777")

    # PLL 模块
    box(4.0, 3.55, 2.2, 0.95, "VCO\n控制电压被调制", "#EAF2F8", PRIMARY)
    box(4.0, 2.15, 2.2, 0.95, "电荷泵\n电流被调制", "#EAF2F8", PRIMARY)
    box(4.0, 0.75, 2.2, 0.95, "分频器\n时序抖动", "#EAF2F8", PRIMARY)

    # 后果
    box(7.3, 3.55, 2.4, 0.95, "相位噪声上升", "#F5E6F0", OKABE_ITO["reddish_purple"])
    box(7.3, 2.15, 2.4, 0.95, "参考杂散", "#F5E6F0", OKABE_ITO["reddish_purple"])
    box(7.3, 0.75, 2.4, 0.95, "抖动 / 误码", "#F5E6F0", OKABE_ITO["reddish_purple"])

    for yc in (4.025, 2.625, 1.225):
        ax.add_patch(FancyArrowPatch((2.55, yc), (3.95, yc), arrowstyle="-|>",
                                     color=SECONDARY, lw=1.2, mutation_scale=10))
        ax.add_patch(FancyArrowPatch((6.25, yc), (7.25, yc),
                                     arrowstyle="-|>", color="#555555", lw=1.2,
                                     mutation_scale=10))

    # 抑制手段
    ax.text(0.2, 5.08, "抑制：LDO 净化电源 · 片内去耦 · 差分结构 · 保护环 / 深 N 阱 · 电源域隔离",
            fontsize=9, color=ACCENT, va="bottom")

    ax.text(5.0, 0.05, "噪声先耦合到敏感模块，再变成相位噪声、杂散和抖动",
            ha="center", va="bottom", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "4.31.2", "pll-noise-coupling", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PLL_FLOW, "4.31.2", "pll-integration-flow", output_dir),
        _coupling_paths(output_dir),
    ]
