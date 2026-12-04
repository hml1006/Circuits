"""3.21 嵌入式与实时处理器核：Cortex-M 框图、锁步与 TCM/Cache 对比。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.21"]

CORTEX_M = r"""
digraph cm {
  rankdir=TB;
  bgcolor="transparent";
  nodesep=0.32;
  ranksep=0.32;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  core [label="Cortex-M 处理器核\n取指 / 译码 / 执行 + 寄存器组", fillcolor="#FFF4E0", color="#D55E00"];

  subgraph cluster_core {
    label="核内紧耦合";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    nvic [label="NVIC\n中断使能 / pending / 优先级"];
    mpu [label="MPU\n区域权限"];
    fpu [label="FPU / DSP\n浮点与 SIMD"];
    systick [label="SysTick\n系统节拍"];
    dwt [label="DWT / ITM\n计数与跟踪"];
  }

  tcm [label="TCM\nITCM / DTCM\n零等待、确定性", fillcolor="#E8F5EE", color="#009E73"];
  bus [label="总线矩阵 / AHB-Lite"];
  apb [label="APB 桥"];
  periph [label="GPIO / UART / 定时器 / DMA", fillcolor="#E8F5EE", color="#009E73"];

  core -> nvic;
  core -> mpu;
  core -> fpu;
  core -> systick;
  core -> dwt [style=dashed];
  core -> tcm [label="取指 / 数据"];
  core -> bus;
  bus -> apb -> periph;
}
"""

LOCKSTEP = r"""
digraph lockstep {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  inp [label="相同输入\n时钟 / 复位 / 中断 / 总线", fillcolor="#FFF4E0", color="#D55E00"];
  c0 [label="CPU0\n主核"];
  c1 [label="CPU1\n校验核（可延迟若干拍）"];
  cmp [label="比较器\n逐周期比较输出与总线"];
  out [label="正常输出\n驱动外设 / 存储器", fillcolor="#E8F5EE", color="#009E73"];
  err [label="不一致\n错误信号 / 复位 / 切安全模式", fillcolor="#F5E6F0", color="#CC79A7"];

  inp -> c0;
  inp -> c1;
  c0 -> cmp;
  c1 -> cmp;
  cmp -> out [label="一致"];
  cmp -> err [label="不一致", style=dashed, color="#D55E00"];
}
"""

TCM = r"""
digraph tcm {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.3;
  ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=8.5];

  subgraph cluster_tcm {
    label="TCM：紧耦合 SRAM";
    fontsize=10.5; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    c0 [label="CPU", fillcolor="#FFF4E0", color="#D55E00"];
    t0 [label="ITCM / DTCM", fillcolor="#E8F5EE", color="#009E73"];
    n0 [label="固定 1～2 周期\n无 miss、无抖动", shape=note, fillcolor="#FFF9E8", color="#B8860B"];
    c0 -> t0 -> n0;
  }

  subgraph cluster_cache {
    label="Cache：命中 / 缺失";
    fontsize=10.5; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    c1 [label="CPU", fillcolor="#FFF4E0", color="#D55E00"];
    ca [label="L1 Cache\n命中 1～4 周期"];
    mem [label="DRAM\n缺失几十～几百周期", fillcolor="#F2F2F2", color="#777777"];
    n1 [label="延迟随命中率波动\n实时性难保证", shape=note, fillcolor="#FFF9E8", color="#B8860B"];
    c1 -> ca [label="命中"];
    ca -> mem [label="缺失"];
    ca -> n1 [style=dashed, arrowhead=none];
  }
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(CORTEX_M, "3.21", "cortex-m-block", output_dir),
        save_dot(LOCKSTEP, "3.21", "lockstep", output_dir),
        save_dot(TCM, "3.21", "tcm-vs-cache", output_dir),
    ]
