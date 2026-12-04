"""5.33 控制系统工程应用：数字 Buck 环路与伺服三环链路。"""

from pathlib import Path

from common import save_dot

CHAPTERS = ["5.33"]


def _buck_loop(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph buckloop {
  rankdir=LR;
  graph [label="数字 Buck 环路：采样 → 误差 → 数字 PID → PWM → 功率级 → 输出", labelloc=t, fontsize=14];
  node [shape=box, style="rounded", fontsize=11.5, margin="0.11,0.06"];
  edge [fontsize=10];

  REF [label="Vref"];
  S [shape=circle, label="+", width=0.4, fixedsize=true];
  PID [label="数字 PID\\n（增量式）"];
  PWM [label="PWM\\n占空比 d"];
  PWR [label="功率级\\nL / C / 开关管"];
  OUT [label="Vout"];
  ADC [label="ADC 采样\\n周期 T"];

  REF -> S;
  S -> PID [label="误差 e(k)"];
  PID -> PWM;
  PWM -> PWR;
  PWR -> OUT;
  OUT -> ADC [constraint=false];
  ADC -> S [constraint=false, label="反馈"];
}
"""
    return save_dot(dot_source, "5.33", "digital-buck-loop", output_dir)


def _servo_cascade(output_dir: Path | None = None) -> Path:
    dot_source = """
digraph servocascade {
  rankdir=LR;
  graph [label="伺服三环级联：位置环（最外、最慢）→ 速度环 → 电流环（最内、最快）→ 电机", labelloc=t, fontsize=13];
  node [shape=box, style="rounded", fontsize=11.5, margin="0.11,0.06"];
  edge [fontsize=10];

  CMD [label="位置指令"];
  POS [label="位置环\\nP + 前馈\\n带宽最低"];
  VEL [label="速度环\\nPI\\n带宽中"];
  CUR [label="电流环\\n增量 PI\\n带宽最高"];
  MOT [label="电机\\n电枢 + 负载"];
  ENC [label="编码器 / 霍尔"];

  CMD -> POS;
  POS -> VEL [label="速度指令"];
  VEL -> CUR [label="电流指令"];
  CUR -> MOT [label="PWM"];
  MOT -> ENC;
  ENC -> POS [constraint=false, label="位置反馈"];
  ENC -> VEL [constraint=false, label="速度反馈"];
  ENC -> CUR [constraint=false, label="电流反馈", style=dashed];
}
"""
    return save_dot(dot_source, "5.33", "servo-cascade", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _buck_loop(output_dir),
        _servo_cascade(output_dir),
    ]
