"""4.16 SoC 设计：主设备、AXI 互连、存储与外设总线。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["4.16"]

SOC_DOT = r"""
digraph soc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.48;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.4, margin="0.12,0.06"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.8];

  cpu  [label="CPU 核\n取指 / 数据", fillcolor="#FDF2E0", color="#E69F00"];
  dma  [label="DMA\n搬数据", fillcolor="#FDF2E0", color="#E69F00"];
  gpu  [label="GPU / NPU\n高带宽", fillcolor="#FDF2E0", color="#E69F00"];
  axi  [label="AXI 互连\n5 通道 / 乱序", fillcolor="#D6E4F5", color="#0072B2"];
  sram [label="片上 SRAM\n低延迟", fillcolor="#E8F5EE", color="#009E73"];
  ddrc [label="DDR 控制器\n大容量", fillcolor="#E8F5EE", color="#009E73"];
  apb  [label="AXI-APB 桥\n降速 / 低功耗", fillcolor="#F3E8F2", color="#CC79A7"];
  uart [label="UART", fillcolor="#F4F4F4", color="#777777"];
  spi  [label="SPI", fillcolor="#F4F4F4", color="#777777"];
  i2c  [label="I2C", fillcolor="#F4F4F4", color="#777777"];
  gpio [label="GPIO", fillcolor="#F4F4F4", color="#777777"];
  intc [label="中断控制器", shape=note, fillcolor="#FFF6CC", color="#E69F00"];

  cpu -> axi [label="AXI"];
  dma -> axi [label="AXI"];
  gpu -> axi [label="AXI"];
  axi -> sram;
  axi -> ddrc;
  axi -> apb [label="降速"];
  apb -> uart;
  apb -> spi;
  apb -> i2c;
  apb -> gpio;
  uart -> intc [style=dashed, label="IRQ"];
  spi -> intc [style=dashed];
  gpio -> intc [style=dashed];
  intc -> cpu [style=dashed, label="中断", constraint=false, color="#D55E00"];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [save_dot(SOC_DOT, "4.16", "soc-bus-fabric", output_dir)]
