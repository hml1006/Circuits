"""3.17 特权架构与系统寄存器：特权级对照与系统寄存器全景。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["3.17"]

PRIVILEGE = r"""
digraph privilege {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.28;
  ranksep=0.4;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.1,0.05", fontsize=10];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  subgraph cluster_x86 {
    label="x86：Ring 0–3";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x0 [label="Ring 0\n内核 / hypervisor", fillcolor="#FFF4E0", color="#D55E00"];
    x3 [label="Ring 3\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    x0 -> x3 [label="syscall / 中断门\n返回 sysret / iret"];
  }

  subgraph cluster_arm {
    label="ARMv8-A：EL0–EL3";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    el3 [label="EL3\n安全监控", fillcolor="#F5E6F0", color="#CC79A7"];
    el2 [label="EL2\nHypervisor", fillcolor="#FFF4E0", color="#D55E00"];
    el1 [label="EL1\n内核 / 固件", fillcolor="#EAF2F8", color="#0072B2"];
    el0 [label="EL0\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    el3 -> el2 [label="SCR_EL3.NS\nSMC"];
    el2 -> el1 [label="HVC"];
    el1 -> el0 [label="SVC / IRQ\n返回 ERET"];
  }

  subgraph cluster_rv {
    label="RISC-V：M / S / U";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    m [label="M-mode\n固件 / OpenSBI", fillcolor="#F5E6F0", color="#CC79A7"];
    s [label="S-mode\n内核", fillcolor="#EAF2F8", color="#0072B2"];
    u [label="U-mode\n用户态", fillcolor="#E8F5EE", color="#009E73"];
    m -> s [label="mret\n（delegation）"];
    s -> u [label="sret / ecall"];
  }
}
"""

CSR = r"""
digraph csr {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.35;
  ranksep=0.45;
  node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#0072B2", penwidth=1.3, margin="0.14,0.08", fontsize=9.5];
  edge [color="#555555", penwidth=1.0, arrowsize=0.7, fontsize=9];

  core [label="当前特权级\nCurrentEL / CPL / MPP\n决定能访问哪些寄存器", fillcolor="#FFF4E0", color="#D55E00"];

  subgraph cluster_arm {
    label="ARMv8-A 系统寄存器";
    fontsize=11; fontcolor="#0072B2"; style="rounded,dashed"; color="#0072B2";
    arm [label="异常与状态：VBAR_EL1、ESR_EL1、ELR_EL1、SPSR_EL1\n内存：SCTLR_EL1、TTBR0/1_EL1、TCR_EL1、MAIR_EL1\n中断：DAIF、PSTATE\n计时：CNTPCT_EL0、PMCCNTR_EL0", fillcolor="#EAF2F8"];
  }

  subgraph cluster_rv {
    label="RISC-V CSR";
    fontsize=11; fontcolor="#009E73"; style="rounded,dashed"; color="#009E73";
    rv [label="异常与状态：mstatus、mtvec、mepc、mcause、mtval\n内存：satp、pmpcfg0、pmpaddr0\n中断：mie、mip、mideleg\n计时：mcycle、minstret、mhartid", fillcolor="#E8F5EE", color="#009E73"];
  }

  subgraph cluster_x86 {
    label="x86 控制寄存器 / MSR";
    fontsize=11; fontcolor="#D55E00"; style="rounded,dashed"; color="#D55E00";
    x86 [label="控制：CR0、CR2、CR3、CR4、IA32_EFER\n异常：IDT、TSS.RSP0\n状态：RFLAGS、RIP、RSP\n性能：IA32_PERFCTR、IA32_PERFEVTSEL", fillcolor="#FFF4E0", color="#D55E00"];
  }

  core -> arm [lhead=cluster_arm, style=dashed];
  core -> rv [lhead=cluster_rv, style=dashed];
  core -> x86 [lhead=cluster_x86, style=dashed];
}
"""


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(PRIVILEGE, "3.17", "privilege-levels", output_dir),
        save_dot(CSR, "3.17", "csr-bank", output_dir),
    ]
