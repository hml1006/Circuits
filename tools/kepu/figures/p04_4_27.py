"""4.27 形式验证（四）：应用版图与典型性质清单。"""

from pathlib import Path

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_dot, save_svg, setup_matplotlib

CHAPTERS = ["4.27"]

APP_MAP = r"""
digraph apps {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.55;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.07", fontsize=10];
  edge [color="#555555", penwidth=1.1, arrowsize=0.7, fontsize=8.5];

  root [label="形式验证\n用在哪", fillcolor="#FFF4E0", color="#D55E00", fontsize=11];

  ctrl [label="控制逻辑", fillcolor="#DCEBF7"];
  arb  [label="仲裁器\n互斥 / 公平"];
  fifo [label="FIFO\n满空 / 顺序"];
  fsm  [label="状态机\n可达 / 死锁"];

  proto [label="协议接口", fillcolor="#DCEBF7"];
  axi [label="AXI\n握手 / 响应"];
  pcie [label="PCIe\n长度 / 流控"];

  data [label="数据通路", fillcolor="#E8F5EE", color="#009E73"];
  alu [label="ALU\n运算 / 标志"];

  scope [label="验证层次", fillcolor="#F5E6F0", color="#CC79A7"];
  mod [label="模块级\n可证明完整性质"];
  sub [label="子系统级\n抽象 + 黑盒"];
  sys [label="系统级\n主要查接口"];

  root -> ctrl; root -> proto; root -> data; root -> scope;
  ctrl -> arb; ctrl -> fifo; ctrl -> fsm;
  proto -> axi; proto -> pcie;
  data -> alu;
  scope -> mod; scope -> sub; scope -> sys;
}
"""


def _property_table(output_dir: Path | None) -> Path:
    """按应用列典型性质与最易漏的风险。"""
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.4, 4.0))
    ax.axis("off")

    rows = [
        ["应用", "先证什么性质", "最容易漏的点"],
        ["仲裁器", "互斥 grant、无 req 不发 grant", "长期无 grant 的饿死"],
        ["FIFO", "满空标志、指针回绕、顺序", "异步跨时钟域的同步延迟"],
        ["状态机", "非法状态不可达、无死锁", "紧急输入下的跳转"],
        ["协议接口", "VALID 保持、必有响应、流控", "反压时的超时与边界长度"],
        ["数据通路", "运算结果、标志位与位宽", "进位、溢出、符号扩展"],
    ]
    colors = [PRIMARY] + [OKABE_ITO["black"]] * 5
    table = ax.table(cellText=rows, cellLoc="left", loc="center",
                     colWidths=[0.17, 0.43, 0.40])
    table.auto_set_font_size(False)
    table.set_fontsize(9.2)
    table.scale(1.0, 1.75)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor("#EAF2F8")
            cell.set_text_props(fontweight="bold", color=colors[0])
        elif r % 2 == 0:
            cell.set_facecolor("#F7F9FB")
        else:
            cell.set_facecolor("white")

    ax.set_title("应用不同，性质清单不同：先写“最怕什么”，再写断言",
                 fontsize=11, fontweight="bold", color="#333333", pad=14)
    fig.tight_layout()
    return save_svg(fig, "4.27", "formal-app-properties", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(APP_MAP, "4.27", "formal-app-map", output_dir),
        _property_table(output_dir),
    ]
