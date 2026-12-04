"""3.22 调试、跟踪、性能监控与低功耗：CoreSight、低功耗状态与 PMU。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.22"]

CORESIGHT = r"""
digraph coresight {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  dbg [label="调试主机\nGDB / IDE", fillcolor="#FFF4E0", color="#D55E00"];
  jtag [label="JTAG / SWD\nTCK/TMS/TDI/TDO\n或 SWCLK/SWDIO"];
  dap [label="DAP\nDP + AP"];
  bus [label="系统总线\nAHB-AP / APB-AP"];
  cpu [label="CPU 核", fillcolor="#F5E6F0", color="#CC79A7"];
  mem [label="内存 / 外设"];
  etm [label="ETM\n指令跟踪"];
  itm [label="ITM / STM\n软件消息"];
  etb [label="ETB / ETF\n片上跟踪缓冲", fillcolor="#E8F5EE", color="#009E73"];
  tpiu [label="TPIU\n导出到调试器"];

  dbg -> jtag -> dap -> bus;
  bus -> cpu;
  bus -> mem;
  cpu -> etm [label="指令流"];
  cpu -> itm [label="printf / 事件"];
  etm -> etb;
  itm -> etb;
  etb -> tpiu -> dbg [style=dashed, label="跟踪数据"];
}
"""

LOW_POWER = r"""
digraph lowpower {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  run [label="Run\n全时钟、全电源", fillcolor="#E8F5EE", color="#009E73"];
  sleep [label="Sleep\nCPU 时钟门控\n外设可运行"];
  deep [label="Deep Sleep\n电源域关闭\nretention 可选"];
  off [label="Off\n仅 always-on 域", fillcolor="#F2F2F2", color="#777777"];
  wake [label="唤醒源\nIRQ / 事件 / RTC / GPIO", fillcolor="#FFF4E0", color="#D55E00"];

  run -> sleep [label="WFI / WFE"];
  sleep -> deep [label="更深 idle"];
  deep -> off [label="PSCI CPU_OFF"];
  wake -> run [style=dashed, label="中断 / 事件唤醒"];
  sleep -> run [style=dashed, label="唤醒"];
  deep -> run [style=dashed, label="唤醒"];
}
"""

PMU = r"""
digraph pmu {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  ev [label="事件选择\nPMEVTYPERx\n（周期、指令、缓存缺失）", fillcolor="#FFF4E0", color="#D55E00"];
  cnt [label="计数器\nPMEVCNTRx / PMCCNTR\nmcycle / minstret"];
  ov [label="溢出\n计数到阈值触发中断"];
  rd [label="读取 / 采样\nperf、固件统计", fillcolor="#E8F5EE", color="#009E73"];

  ev -> cnt -> ov -> rd;
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CORESIGHT, "3.22", "coresight-topology", output_dir),
        save_dot(LOW_POWER, "3.22", "low-power-states", output_dir),
        save_dot(PMU, "3.22", "pmu-path", output_dir),
    ]
