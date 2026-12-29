"""2.26 EMC：干扰三要素、耦合路径、去耦/接地/屏蔽、测试与整改图解。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle
from matplotlib.ticker import NullFormatter

from common import PRIMARY, SECONDARY, save_dot, setup_matplotlib
from primitives import (
    GREEN,
    GREY,
    ORANGE,
    PURPLE,
    SKY,
    arrow,
    circuit,
    panel_grid,
    point,
    save,
)

CHAPTERS = ["2.26"]

DOT = r"""
digraph emc {
  rankdir=LR;
  bgcolor="transparent";
  nodesep=0.40;
  ranksep=0.75;
  node [shape=box, style="rounded,filled", fontcolor="#000000", penwidth=1.3, margin="0.14,0.07"];
  edge [color="#333333", penwidth=1.1, arrowsize=0.7];

  subgraph cluster_src {
    label="① 干扰源";
    fontsize=11;
    color="#D55E00";
    style="rounded,dashed";
    s1 [label="开关电源\ndV/dt, di/dt", fillcolor="#FCE9D6", color="#D55E00"];
    s2 [label="时钟 / 高速总线", fillcolor="#FCE9D6", color="#D55E00"];
    s3 [label="ESD / 浪涌", fillcolor="#FCE9D6", color="#D55E00"];
  }

  subgraph cluster_path {
    label="② 耦合路径与抑制";
    fontsize=11;
    color="#0072B2";
    style="rounded,dashed";
    p1 [label="传导：差模 DM\n线与线之间\n→ X 电容 + 去耦", fillcolor="#EAF2F8", color="#0072B2"];
    p2 [label="传导：共模 CM\n线与地之间\n→ 共模扼流圈 + Y 电容", fillcolor="#EAF2F8", color="#0072B2"];
    p3 [label="辐射：近场 / 远场\n→ 屏蔽 + 缝隙 < λ/20", fillcolor="#EAF2F8", color="#0072B2"];
  }

  subgraph cluster_vic {
    label="③ 敏感设备";
    fontsize=11;
    color="#009E73";
    style="rounded,dashed";
    v1 [label="模拟前端\n→ 完整地平面 / 单点混合接地", fillcolor="#E3F1E9", color="#009E73"];
    v2 [label="MCU / 通信接口", fillcolor="#E3F1E9", color="#009E73"];
  }

  s1 -> p1 [label="电源线"];
  s1 -> p2 [label="对地寄生"];
  s2 -> p3 [label="走线天线"];
  s3 -> p2 [label="机壳放电"];
  p1 -> v1;
  p2 -> v2;
  p3 -> v1;
}
"""


# ---------------------------------------------------------------------------
# 公共小工具
# ---------------------------------------------------------------------------


def _box(ax, cx, cy, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=8.5, lw=1.1):
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.02", facecolor=fc, edgecolor=ec, lw=lw,
        )
    )
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)


def _gnd(ax, x, y, color="#333333", s=0.14):
    ax.plot([x, x], [y, y - 0.14], color=color, lw=1.0)
    for k, wid in enumerate((s, 0.66 * s, 0.33 * s)):
        ax.plot([x - wid, x + wid], [y - 0.14 - 0.055 * k, y - 0.14 - 0.055 * k], color=color, lw=1.1)


def _wire(ax, xs, ys, color="#333333", lw=1.3):
    ax.plot(xs, ys, color=color, lw=lw)


# ---------------------------------------------------------------------------
# 2.1 EMI 与 EMS
# ---------------------------------------------------------------------------


def _emi_ems(output_dir: Path | None) -> Path:
    """2.1 EMI（对外发射）与 EMS（抵抗外界）两大类。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.6)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.axis("off")

    _box(ax1, 5, 6.1, 7.8, 1.1, "EMI 电磁干扰（设备向外发射）\n对外：吵人", "#FCE9D6", SECONDARY, 9)
    _box(ax1, 5, 4.1, 8.2, 1.4, "传导发射  150 kHz-30 MHz\n经电源线、信号线走；分差模 DM 与共模 CM", "#EAF2F8", PRIMARY, 8.2)
    _box(ax1, 5, 2.1, 8.2, 1.4, "辐射发射  30 MHz-1 GHz 及以上\n经空间电磁波走；短天线模型 E 随 $f^2$ 增大", "#EAF2F8", PRIMARY, 8.2)
    ax1.plot([5, 5], [5.55, 4.8], color="#555555", lw=1.1)
    ax1.plot([5, 5], [3.4, 2.8], color="#555555", lw=1.1)
    ax1.text(5, 0.55, "目标：对外发射压在标准限值以下", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("(a) EMI：我别吵到别人", fontsize=10)

    _box(ax2, 5, 6.1, 7.8, 1.1, "EMS 电磁抗扰度（抵抗外界骚扰）\n对内：抗吵", "#DFF0E4", GREEN, 9)
    items = ["ESD 静电放电", "EFT/B 电快速瞬变脉冲群", "Surge 浪涌", "CS 传导抗扰", "RS 辐射抗扰"]
    for i, t in enumerate(items):
        _box(ax2, 5, 4.85 - i * 0.82, 6.9, 0.62, t, "#EAF2F8", PRIMARY, 8.2)
    ax2.plot([5, 5], [5.55, 5.2], color="#555555", lw=1.1)
    ax2.text(5, 0.55, "目标：被干扰时功能不失效、不损坏", ha="center", fontsize=8.5, color="#555555")
    ax2.set_title("(b) EMS：我别被别人吵坏", fontsize=10)
    return save(fig, "2.26", "emc-emi-ems", output_dir)


# ---------------------------------------------------------------------------
# 2.3 传导发射与辐射发射
# ---------------------------------------------------------------------------


def _radiated_e(output_dir: Path | None) -> Path:
    """2.3 频段划分与短偶极子辐射场：I=100 mA，l=0.1 m，r=3 m 与 10 m。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    ax1.set_xscale("log")
    ax1.set_xlim(1e4, 2e9)
    ax1.set_ylim(0, 3.0)
    ax1.barh(1.25, 30e6 - 150e3, left=150e3, height=0.55, color=PRIMARY, alpha=0.75)
    ax1.barh(1.25, 1e9 - 30e6, left=30e6, height=0.55, color=SECONDARY, alpha=0.75)
    ax1.axvline(30e6, color="#333333", ls=":", lw=1.0)
    ax1.text(np.sqrt(150e3 * 30e6), 1.95, "传导发射\n150 kHz-30 MHz", ha="center", fontsize=8.5, color=PRIMARY)
    ax1.text(np.sqrt(30e6 * 1e9), 1.95, "辐射发射\n30 MHz-1 GHz 及以上", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(30e6, 0.55, "分界 30 MHz", ha="center", fontsize=8, color="#555555")
    ax1.set_yticks([])
    ax1.set_xticks([1e4, 1e5, 1e6, 1e7, 1e8, 1e9])
    ax1.set_xticklabels(["10k", "100k", "1M", "10M", "100M", "1G"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (Hz)")
    ax1.set_title("(a) 传导与辐射各管一段频段", fontsize=10)

    f = np.logspace(np.log10(30), 3, 400)
    I, l = 0.1, 0.1
    for r, c, lab in ((3.0, PRIMARY, "r = 3 m"), (10.0, SECONDARY, "r = 10 m")):
        E = 1.26e-4 * I * l * f ** 2 / r
        ax2.semilogx(f, 20 * np.log10(E / 1e-6), color=c, lw=1.8, label=lab)
    ax2.axvline(100, color=GREY, ls=":", lw=1.0)
    ax2.plot([100], [72.5], "o", color=PRIMARY, ms=5)
    ax2.annotate("100 MHz：72.5 dB$\\mu$V/m", xy=(100, 72.5), xytext=(115, 46),
                 fontsize=8.2, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.plot([100], [62.0], "o", color=SECONDARY, ms=5)
    ax2.annotate("10 m 处低 20 dB", xy=(100, 62.0), xytext=(120, 86),
                 fontsize=8.2, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(32, 112, "$E=\\frac{1.26\\times10^{-4} I l f^2}{r}$\nI=100 mA，l=0.1 m", fontsize=8.2, color="#333333")
    ax2.set_xlim(30, 1000)
    ax2.set_ylim(40, 122)
    ax2.set_xticks([30, 100, 1000])
    ax2.set_xticklabels(["30", "100", "1000"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (MHz)")
    ax2.set_ylabel("电场强度 (dB$\\mu$V/m)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("(b) 短偶极子：随 $f^2$ 升、随 r 反比", fontsize=10)
    return save(fig, "2.26", "emc-radiated-e", output_dir)


# ---------------------------------------------------------------------------
# 3.2 共模干扰
# ---------------------------------------------------------------------------


def _cm_path(output_dir: Path | None) -> Path:
    """3.2 差模走线与线之间的小环路，共模两线同向经寄生电容返回的大环路。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.2)
        ax.axis("off")

    for y in (3.4, 4.4):
        ax1.plot([0.6, 9.4], [y, y], color="#333333", lw=1.6)
    ax1.text(0.6, 4.65, "线 1（L）", fontsize=8.5)
    ax1.text(0.6, 3.05, "线 2（N）", fontsize=8.5)
    ax1.add_patch(Rectangle((3.2, 3.4), 3.4, 1.0, facecolor=PRIMARY, alpha=0.12, lw=0))
    ax1.annotate("", xy=(6.4, 4.4), xytext=(3.6, 4.4),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.annotate("", xy=(3.6, 3.4), xytext=(6.4, 3.4),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.text(5.0, 2.15, "差模 DM：线与线之间\n一去一回、方向相反，环路小", ha="center", fontsize=8.8, color=SECONDARY)
    ax1.plot([0.6, 9.4], [1.6, 1.6], color="#666666", lw=1.0, ls="--")
    ax1.text(9.3, 1.2, "地平面：差模几乎不走地", ha="right", fontsize=7.8, color="#666666")
    ax1.set_title("(a) 差模：两线之间形成小环路", fontsize=10)

    for y in (3.4, 4.4):
        ax2.plot([0.6, 9.4], [y, y], color="#333333", lw=1.6)
    ax2.annotate("", xy=(5.8, 4.4), xytext=(2.6, 4.4),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax2.annotate("", xy=(5.8, 3.4), xytext=(2.6, 3.4),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0))
    ax2.plot([7.6, 7.6], [3.4, 2.55], color=PRIMARY, lw=1.4)
    ax2.plot([7.25, 7.95], [2.55, 2.55], color=PRIMARY, lw=1.8)
    ax2.plot([7.25, 7.95], [2.3, 2.3], color=PRIMARY, lw=1.8)
    ax2.plot([7.6, 7.6], [2.3, 1.6], color=PRIMARY, lw=1.4)
    ax2.text(8.1, 2.4, "$C_p$ 寄生电容", fontsize=8, color=PRIMARY)
    ax2.plot([0.6, 9.4], [1.6, 1.6], color="#666666", lw=1.2)
    ax2.text(0.7, 1.15, "机壳 / 地平面：共模电流经寄生电容返回", fontsize=7.8, color="#666666")
    ax2.text(5.0, 5.35, "共模 CM：两线同向，经地对流", ha="center", fontsize=8.8, color=PRIMARY)
    ax2.text(5.0, 0.35, "环路大（走线 + 对地电容 + 机壳）$\\to$ 更易辐射", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.set_title("(b) 共模：两线同向、经地返回", fontsize=10)
    return save(fig, "2.26", "emc-cm-path", output_dir)


# ---------------------------------------------------------------------------
# 4.2 电容的等效模型
# ---------------------------------------------------------------------------


def _cap_model(output_dir: Path | None) -> Path:
    """4.2 实际电容 C+ESR+ESL；100 nF、ESL=0.5 nH、ESR=10 mOhm 时 f_SRF 约 7.1 MHz。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6, width_ratios=[1.0, 1.1])

    def ckt(d):
        d += elm.Dot().at((0, 1.2))
        d += elm.Line().at((0, 1.2)).right().length(0.5)
        d += elm.Capacitor().right().length(1.1).label("$C$", loc="top")
        d += elm.Resistor().right().length(1.1).label("ESR", loc="top")
        d += elm.Inductor().right().length(1.1).label("ESL", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Dot()

    circuit(ax1, ckt)
    ax1.set_title("(a) 实际电容 = C + ESR + ESL", fontsize=10)

    f = np.logspace(3, 9, 600)
    w = 2 * np.pi * f
    C, ESR, ESL = 100e-9, 10e-3, 0.5e-9
    Z = ESR + 1j * (w * ESL - 1 / (w * C))
    fsrf = 1 / (2 * np.pi * np.sqrt(ESL * C))
    ax2.loglog(f, np.abs(Z), color=PRIMARY, lw=2.0)
    ax2.axvline(fsrf, color=ORANGE, ls="--", lw=1.1)
    ax2.axhline(ESR, color=GREY, ls=":", lw=1.0)
    ax2.plot([fsrf], [ESR], "o", color=ORANGE, ms=5)
    ax2.annotate("$f_{SRF}$ = 7.1 MHz\n最低点 Z = ESR = 10 m$\\Omega$", xy=(fsrf, ESR),
                 xytext=(1.5e4, 0.035), fontsize=8.2, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(1.3e3, 0.3, "容性区：$Z\\approx 1/(2\\pi f C)$", fontsize=8.2, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax2.text(3e7, 40, "感性区：$Z\\approx 2\\pi f ESL$", fontsize=8.2, color="#333333",
             bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax2.set_xlim(1e3, 1e9)
    ax2.set_ylim(0.008, 4000)
    ax2.set_xticks([1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9])
    ax2.set_xticklabels(["1k", "10k", "100k", "1M", "10M", "100M", "1G"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_yticks([0.01, 0.1, 1, 10, 100, 1000])
    ax2.set_yticklabels(["0.01", "0.1", "1", "10", "100", "1000"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("阻抗 $|Z|$ ($\\Omega$)")
    ax2.grid(True, which="major", ls="--")
    ax2.set_title("(b) 阻抗频率特性：V 形，谷底在 $f_{SRF}$", fontsize=10)
    return save(fig, "2.26", "emc-cap-model", output_dir)


# ---------------------------------------------------------------------------
# 4.3 电容的选择
# ---------------------------------------------------------------------------


def _cap_select(output_dir: Path | None) -> Path:
    """4.3 C=I*dt/dV 算例（I=2 A，dt=100 ns，dV=50 mV -> 4 uF）与多容值并联反谐振。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    dv = np.linspace(20e-3, 200e-3, 300)
    I, dt = 2.0, 100e-9
    C = I * dt / dv
    ax1.plot(dv * 1000, C * 1e6, color=PRIMARY, lw=2.0)
    ax1.plot([50], [4.0], "o", color=SECONDARY, ms=6)
    ax1.annotate("$\\Delta V$=50 mV $\\to$ C=4 $\\mu$F", xy=(50, 4.0), xytext=(75, 7.4),
                 fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(20, 200)
    ax1.set_ylim(0, 11)
    ax1.set_xlabel("允许电压波动 $\\Delta V$ (mV)")
    ax1.set_ylabel("所需电容 C ($\\mu$F)")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) 容量选择：$C=I\\Delta t/\\Delta V$（I=2 A，$\\Delta t$=100 ns）", fontsize=9.5)

    f = np.logspace(3, 8, 1500)
    w = 2 * np.pi * f

    def zc(R, L, C):
        return R + 1j * w * L + 1 / (1j * w * C)

    caps = [
        (10e-3, 2e-9, 10e-6, "10 $\\mu$F", SECONDARY),
        (20e-3, 0.5e-9, 100e-9, "100 nF", GREEN),
        (30e-3, 0.3e-9, 10e-9, "10 nF", PURPLE),
    ]
    zs = []
    for R, L, Cv, lab, c in caps:
        z = zc(R, L, Cv)
        zs.append(z)
        ax2.loglog(f, np.abs(z), color=c, lw=1.0, ls="--", alpha=0.8, label=lab)
    ztot = 1 / sum(1 / z for z in zs)
    mag = np.abs(ztot)
    ax2.loglog(f, mag, color="#222222", lw=2.0, label="三颗并联")
    sel = (f >= 1e6) & (f <= 2e7)
    idx = int(np.where(sel)[0][np.argmax(mag[sel])])
    ax2.plot([f[idx]], [mag[idx]], "o", color=ORANGE, ms=5)
    ax2.annotate("反谐振尖峰 %.2f $\\Omega$\n（10 $\\mu$F 与 100 nF 接缝处）" % mag[idx], xy=(f[idx], mag[idx]),
                 xytext=(1.5e3, 2.2), fontsize=8.2, color=ORANGE,
                 bbox=dict(facecolor="white", edgecolor="none", pad=0.5),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.set_xlim(1e3, 1e8)
    ax2.set_ylim(0.005, 40)
    ax2.set_xticks([1e3, 1e4, 1e5, 1e6, 1e7, 1e8])
    ax2.set_xticklabels(["1k", "10k", "100k", "1M", "10M", "100M"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_yticks([0.01, 0.1, 1, 10])
    ax2.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("阻抗 ($\\Omega$)")
    ax2.grid(True, which="major", ls="--")
    ax2.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax2.set_title("(b) 多容值并联：低阻带变宽，接缝有反谐振尖峰", fontsize=9.5)
    return save(fig, "2.26", "emc-cap-select", output_dir)


# ---------------------------------------------------------------------------
# 5.2 单点接地
# ---------------------------------------------------------------------------


def _single_point(output_dir: Path | None) -> Path:
    """5.2 串联单点接地（共阻抗耦合）与并联单点接地（星形汇接）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.2)
        ax.axis("off")

    for i, x in enumerate((2.0, 5.0, 8.0)):
        _box(ax1, x, 4.7, 1.9, 0.75, "电路 " + "ABC"[i], "#EAF2F8", PRIMARY, 8.5)
        ax1.plot([x, x], [4.32, 2.1], color="#333333", lw=1.2)
    ax1.plot([2.0, 9.3], [2.1, 2.1], color="#333333", lw=1.4)
    for x0 in (2.9, 5.9):
        ax1.add_patch(Rectangle((x0, 1.95), 0.7, 0.3, facecolor="white", edgecolor="#333333", lw=1.0))
        ax1.text(x0 + 0.35, 1.55, "$R_g$", ha="center", fontsize=8)
    ax1.annotate("", xy=(6.7, 2.1), xytext=(2.0, 2.1),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
    ax1.text(4.4, 2.35, "前级电流流过后级共用的地线", ha="center", fontsize=8, color=SECONDARY)
    _gnd(ax1, 9.3, 2.1)
    ax1.text(5.0, 0.65, "串联：存在共阻抗耦合，简单但会互相串扰", ha="center", fontsize=8.5, color="#555555")
    ax1.set_title("(a) 串联单点接地", fontsize=10)

    for i, x in enumerate((2.0, 5.0, 8.0)):
        _box(ax2, x, 4.7, 1.9, 0.75, "电路 " + "ABC"[i], "#EAF2F8", PRIMARY, 8.5)
        ax2.plot([x, x], [4.32, 2.2], color="#333333", lw=1.2)
        ax2.plot([x, 5.0], [2.2, 1.5], color="#333333", lw=1.2)
    ax2.plot([5.0, 5.0], [1.5, 1.25], color="#333333", lw=1.2)
    ax2.plot([5.0], [1.25], "o", color=ORANGE, ms=6)
    _gnd(ax2, 5.0, 1.25)
    ax2.text(5.0, 0.45, "并联：各走各的线到同一点，无共阻抗耦合；布线多", ha="center", fontsize=8.5, color="#555555")
    ax2.set_title("(b) 并联单点接地", fontsize=10)
    return save(fig, "2.26", "emc-single-point", output_dir)


# ---------------------------------------------------------------------------
# 5.5 接地设计原则
# ---------------------------------------------------------------------------


def _ground_loop(output_dir: Path | None) -> Path:
    """5.5 地环路与地平面开槽迫使回流绕远。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    _box(ax1, 1.9, 4.6, 2.0, 0.9, "设备 A", "#EAF2F8", PRIMARY, 8.8)
    _box(ax1, 8.1, 4.6, 2.0, 0.9, "设备 B", "#EAF2F8", PRIMARY, 8.8)
    ax1.plot([2.9, 7.1], [4.6, 4.6], color="#333333", lw=1.3)
    ax1.text(5.0, 4.85, "信号线", ha="center", fontsize=8)
    ax1.plot([1.9, 1.9], [4.15, 1.6], color="#333333", lw=1.3)
    ax1.plot([8.1, 8.1], [4.15, 1.6], color="#333333", lw=1.3)
    ax1.plot([1.9, 8.1], [1.6, 1.6], color="#333333", lw=1.3)
    ax1.add_patch(Circle((5.0, 1.6), 0.38, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.2))
    ax1.text(5.0, 1.6, "$\\Delta V$", ha="center", va="center", fontsize=8.5, color=ORANGE)
    ax1.text(5.0, 1.05, "两点地电位差", ha="center", fontsize=8, color=ORANGE)
    ax1.annotate("", xy=(6.7, 4.0), xytext=(6.7, 2.2),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax1.text(5.0, 2.55, "环路电流", ha="center", fontsize=8.5, color=SECONDARY)
    ax1.text(5.0, 5.6, "地环路：两点接地 + 信号线构成大环路", ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("(a) 地环路：电位差驱动环路电流", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.5, 1.0), 9.0, 4.4, facecolor="#E8E8E8", edgecolor="#666666", lw=1.1))
    ax2.text(0.75, 4.95, "地平面（俯视）", fontsize=8, color="#555555")
    ax2.add_patch(Rectangle((4.8, 1.0), 0.4, 2.4, facecolor="white", edgecolor="#D55E00", lw=1.2))
    ax2.text(5.0, 4.9, "开槽", ha="center", fontsize=8, color="#D55E00")
    ax2.plot([1.2, 8.8], [3.5, 3.5], color=SECONDARY, lw=2.0)
    ax2.text(8.8, 3.7, "信号走线", ha="right", fontsize=8, color=SECONDARY)
    ax2.annotate("", xy=(1.4, 3.2), xytext=(5.3, 3.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax2.annotate("", xy=(5.3, 2.2), xytext=(5.3, 3.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax2.annotate("", xy=(4.7, 2.2), xytext=(5.3, 2.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax2.annotate("", xy=(4.7, 3.2), xytext=(4.7, 2.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax2.annotate("", xy=(1.4, 3.2), xytext=(4.7, 3.2),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax2.text(5.0, 0.55, "回流被迫绕槽走，环路面积变大、辐射变强", ha="center", fontsize=8.3, color="#555555")
    ax2.set_title("(b) 地平面开槽：回流绕远、环路变大", fontsize=10)
    return save(fig, "2.26", "emc-ground-loop", output_dir)


# ---------------------------------------------------------------------------
# 6.1 电场屏蔽
# ---------------------------------------------------------------------------


def _efield_shield(output_dir: Path | None) -> Path:
    """6.1 电场屏蔽：不接地时仍容性耦合，接地后外部电场终止于屏蔽体表面。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")

    for ax, grounded in ((ax1, False), (ax2, True)):
        ax.add_patch(Circle((1.3, 3.0), 0.45, facecolor="#FCE9D6", edgecolor=SECONDARY, lw=1.4))
        ax.text(1.3, 3.0, "+", ha="center", va="center", fontsize=14, color=SECONDARY)
        ax.text(1.3, 2.25, "干扰源", ha="center", fontsize=8, color=SECONDARY)
        ax.add_patch(FancyBboxPatch((5.2, 1.4), 4.0, 3.2, boxstyle="round,pad=0.03",
                                    facecolor="none", edgecolor=PRIMARY, lw=2.0))
        ax.text(7.2, 4.85, "金属屏蔽体（铜/铝）", ha="center", fontsize=8, color=PRIMARY)
        _box(ax, 7.2, 3.0, 1.6, 0.9, "敏感电路", "#DFF0E4", GREEN, 8)
        if grounded:
            ax.plot([7.2, 7.2], [1.4, 0.8], color=PRIMARY, lw=1.4)
            _gnd(ax, 7.2, 0.8, color=PRIMARY)
            for yy in (3.0, 2.4, 3.6):
                ax.annotate("", xy=(5.15, yy), xytext=(1.85, yy),
                            arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
            ax.text(7.2, 0.2, "接地：外部电场终止于屏蔽体表面，内部几乎无场", ha="center", fontsize=8.2, color="#333333")
        else:
            for yy in (3.6, 3.0, 2.4):
                ax.annotate("", xy=(5.15, yy), xytext=(1.85, yy),
                            arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
            for yy in (3.2, 2.8):
                ax.annotate("", xy=(6.3, yy), xytext=(5.35, yy),
                            arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.1, ls="--"))
            ax.text(7.2, 0.2, "不接地：屏蔽体浮空，仍经电容耦合进内部", ha="center", fontsize=8.2, color=SECONDARY)
    ax1.set_title("(a) 屏蔽体不接地", fontsize=10)
    ax2.set_title("(b) 屏蔽体接地", fontsize=10)
    return save(fig, "2.26", "emc-efield-shield", output_dir)


# ---------------------------------------------------------------------------
# 6.2 磁场屏蔽
# ---------------------------------------------------------------------------


def _mfield_shield(output_dir: Path | None) -> Path:
    """6.2 低频高磁导率磁分路，高频良导体涡流反磁。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.add_patch(Circle((1.3, 3.0), 0.42, facecolor="none", edgecolor=SECONDARY, lw=2.0))
    ax1.text(1.3, 2.3, "低频磁场源", ha="center", fontsize=8, color=SECONDARY)
    ax1.add_patch(Rectangle((5.8, 1.2), 0.7, 3.6, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    ax1.add_patch(Rectangle((7.6, 1.2), 0.7, 3.6, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    ax1.add_patch(Rectangle((5.8, 4.4), 2.5, 0.4, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    ax1.add_patch(Rectangle((5.8, 1.2), 2.5, 0.4, facecolor="#D9D9D9", edgecolor="#555555", lw=1.2))
    ax1.text(7.05, 0.7, "坡莫合金 / 铁氧体", ha="center", fontsize=8, color="#555555")
    _box(ax1, 7.05, 3.0, 1.0, 0.8, "敏感\n电路", "#DFF0E4", GREEN, 7.5)
    for yy in (3.6, 3.0, 2.4):
        ax1.annotate("", xy=(5.7, yy), xytext=(1.9, yy),
                     arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.3))
    ax1.annotate("", xy=(6.15, 4.3), xytext=(6.15, 1.6),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.annotate("", xy=(7.95, 1.6), xytext=(7.95, 4.3),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.4))
    ax1.text(5.0, 5.45, "低频（<100 kHz）：高磁导率材料把磁通分走", ha="center", fontsize=8.3, color="#333333")
    ax1.set_title("(a) 低频磁场屏蔽：磁分路", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.add_patch(Rectangle((4.6, 1.1), 0.9, 3.8, facecolor="#F4C7B8", edgecolor="#A0522D", lw=1.2))
    ax2.text(5.05, 0.65, "铜 / 铝板", ha="center", fontsize=8, color="#8B4513")
    ax2.annotate("", xy=(4.5, 3.0), xytext=(1.0, 3.0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax2.text(1.1, 3.35, "入射磁场", fontsize=8.5, color=SECONDARY)
    for cy in (2.2, 3.0, 3.8):
        ax2.add_patch(Arc((5.05, cy), 0.55, 0.45, theta1=0, theta2=330, color=PRIMARY, lw=1.4))
        ax2.annotate("", xy=(5.28, cy - 0.08), xytext=(5.22, cy - 0.02),
                     arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.1))
    ax2.text(5.05, 4.65, "涡流", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.annotate("", xy=(4.0, 3.0), xytext=(4.55, 3.0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax2.text(2.7, 2.55, "反向磁场", fontsize=8.3, color=PRIMARY)
    ax2.annotate("", xy=(8.9, 3.0), xytext=(5.6, 3.0),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2, ls="--"))
    ax2.text(7.6, 3.3, "剩余透射很小", fontsize=8.3, color="#555555")
    ax2.text(5.0, 5.45, "高频：良导体涡流产生反向磁场抵消入射磁场", ha="center", fontsize=8.3, color="#333333")
    ax2.set_title("(b) 高频磁场屏蔽：涡流反磁", fontsize=10)
    return save(fig, "2.26", "emc-mfield-shield", output_dir)


# ---------------------------------------------------------------------------
# 6.3 电磁屏蔽
# ---------------------------------------------------------------------------


def _shield_se(output_dir: Path | None) -> Path:
    """6.3 SE=R+A+B 机理示意；铜板 A=131.4*t*sqrt(f) 随厚度/频率变化。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")
    ax1.add_patch(Rectangle((4.4, 0.9), 1.9, 4.4, facecolor="#E8E8E8", edgecolor="#555555", lw=1.2))
    ax1.text(5.35, 0.5, "屏蔽体 厚度 t", ha="center", fontsize=8, color="#555555")
    ax1.annotate("", xy=(4.35, 3.0), xytext=(0.6, 3.0),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.text(0.7, 3.35, "入射波", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(0.8, 3.55), xytext=(4.3, 3.55),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax1.text(1.1, 3.8, "R 反射（阻抗失配）", fontsize=8.2, color=PRIMARY)
    xs = np.linspace(4.4, 6.3, 120)
    ys = 3.0 + 0.85 * np.exp(-(xs - 4.4) / 0.45) * np.cos(6.0 * (xs - 4.4))
    ax1.plot(xs, ys, color=ORANGE, lw=1.8)
    ax1.text(5.35, 4.15, "A 吸收", ha="center", fontsize=8.5, color=ORANGE)
    ax1.text(5.35, 4.55, "（趋肤深度 $\\delta$）", ha="center", fontsize=7.5, color=ORANGE)
    ax1.plot([4.7, 6.0, 4.9, 6.0], [2.3, 2.5, 2.7, 2.9], color=PURPLE, lw=1.0, ls="--")
    ax1.annotate("", xy=(6.0, 2.9), xytext=(5.85, 2.85),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.0))
    ax1.text(5.35, 1.85, "B 多次反射", ha="center", fontsize=8.0, color=PURPLE)
    ax1.annotate("", xy=(9.5, 3.0), xytext=(6.45, 3.0),
                 arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
    ax1.text(7.6, 3.35, "剩余透射", fontsize=8.3, color="#555555")
    ax1.text(5.0, 5.75, "SE = R + A + B (dB)", ha="center", fontsize=9.5, color="#333333")
    ax1.set_title("(a) 屏蔽效能三部分：反射、吸收、多次反射", fontsize=9.5)

    f = np.logspace(4, 8, 300)
    for t, c, lab in ((0.1e-3, GREEN, "t = 0.1 mm"), (0.5e-3, PRIMARY, "t = 0.5 mm"), (1e-3, SECONDARY, "t = 1 mm")):
        A = 131.4 * t * np.sqrt(f * 1.0 * 1.0)
        ax2.loglog(f, A, color=c, lw=1.8, label=lab)
    ax2.plot([1e6], [131.4], "o", color=SECONDARY, ms=5)
    ax2.annotate("1 MHz、1 mm 铜：约 131 dB", xy=(1e6, 131.4), xytext=(2.5e6, 9),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(1e4, 1e8)
    ax2.set_ylim(1, 3000)
    ax2.set_xticks([1e4, 1e5, 1e6, 1e7, 1e8])
    ax2.set_xticklabels(["10k", "100k", "1M", "10M", "100M"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_yticks([1, 10, 100, 1000])
    ax2.set_yticklabels(["1", "10", "100", "1000"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("吸收损耗 A (dB)")
    ax2.grid(True, which="major", ls="--")
    ax2.legend(loc="upper left", frameon=False, fontsize=8)
    ax2.set_title("(b) $A=131.4\\,t\\sqrt{f\\mu_r\\sigma_r}$（铜 $\\mu_r$=1，$\\sigma_r$=1）", fontsize=9.5)
    return save(fig, "2.26", "emc-shield-se", output_dir)


# ---------------------------------------------------------------------------
# 6.4 缝隙与开口的影响
# ---------------------------------------------------------------------------


def _slot_leak(output_dir: Path | None) -> Path:
    """6.4 缝隙天线效应与 l<lambda/20 准则；蜂窝波导通风孔。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((2.0, 1.0), 2.8, 4.0, facecolor="#E8E8E8", edgecolor="#555555", lw=1.2))
    ax1.add_patch(Rectangle((5.2, 1.0), 2.8, 4.0, facecolor="#E8E8E8", edgecolor="#555555", lw=1.2))
    ax1.text(3.4, 0.6, "屏蔽体", ha="center", fontsize=8, color="#555555")
    ax1.annotate("", xy=(4.85, 3.0), xytext=(1.0, 3.0),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax1.text(1.1, 3.35, "内部干扰", fontsize=8.3, color=ORANGE)
    for dy, ang in ((0.7, -25), (0.0, 0), (-0.7, 25)):
        ax1.annotate("", xy=(7.4, 3.0 + dy), xytext=(5.4, 3.0 + dy * 0.3),
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2,
                                     connectionstyle="arc3,rad=%.2f" % (ang / 100.0)))
    ax1.annotate("", xy=(5.15, 4.05), xytext=(5.15, 1.95),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax1.text(4.75, 3.0, "l", ha="center", va="center", fontsize=10, color=PRIMARY,
             bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax1.text(5.0, 5.55, "缝隙像天线：l 接近 $\\lambda/2$ 时辐射最强", ha="center", fontsize=8.3, color="#333333")
    # honeycomb inset
    for i in range(3):
        for j in range(2):
            cx, cy = 8.0 + i * 0.55, 1.15 + j * 0.5 + (0.25 if i % 2 else 0)
            ax1.add_patch(Arc((cx, cy), 0.42, 0.48, theta1=0, theta2=360, color=PRIMARY, lw=1.0))
    ax1.text(8.35, 0.55, "蜂窝波导通风孔", ha="center", fontsize=7.8, color=PRIMARY)
    ax1.set_title("(a) 缝隙天线效应与蜂窝波导", fontsize=10)

    x = np.linspace(0.002, 0.6, 400)
    rel = 20 * np.log10(np.minimum(x / 0.5, 1.0))
    ax2.plot(x, rel, color=PRIMARY, lw=2.0)
    ax2.axvline(0.05, color=ORANGE, ls="--", lw=1.1)
    ax2.axvline(0.5, color=SECONDARY, ls="--", lw=1.1)
    ax2.plot([0.05], [-20], "o", color=ORANGE, ms=5)
    ax2.annotate("设计准则 l = $\\lambda$/20：约 -20 dB", xy=(0.05, -20), xytext=(0.09, -34),
                 fontsize=8.2, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax2.text(0.44, -6, "l = $\\lambda$/2\n谐振最强", ha="center", fontsize=8.2, color=SECONDARY)
    ax2.set_xlim(0, 0.6)
    ax2.set_ylim(-50, 4)
    ax2.set_xlabel("缝隙长度 l / 波长 $\\lambda$")
    ax2.set_ylabel("相对泄漏（dB，以 $\\lambda$/2 为 0 dB）")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 缝隙越短泄漏越小（示意）", fontsize=10)
    return save(fig, "2.26", "emc-slot-leak", output_dir)


# ---------------------------------------------------------------------------
# 7.1 层叠设计
# ---------------------------------------------------------------------------


def _stackup(output_dir: Path | None) -> Path:
    """7.1 推荐 4 层板 信号-地-电源-信号 与内层带状线回流。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.6)
    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.6)
        ax.axis("off")

    ax1.add_patch(Rectangle((0.6, 4.95), 8.8, 0.3, facecolor="#FCE9D6", edgecolor="#666666", lw=0.8))
    ax1.text(9.6, 5.1, "信号 1", ha="right", va="center", fontsize=8)
    ax1.add_patch(Rectangle((0.6, 4.0), 8.8, 0.45, facecolor="#BFBFBF", edgecolor="#555555", lw=0.8))
    ax1.text(9.6, 4.22, "地 GND", ha="right", va="center", fontsize=8)
    ax1.add_patch(Rectangle((0.6, 2.5), 8.8, 0.45, facecolor="#F4C7B8", edgecolor="#666666", lw=0.8))
    ax1.text(9.6, 2.72, "电源 PWR", ha="right", va="center", fontsize=8)
    ax1.add_patch(Rectangle((0.6, 1.15), 8.8, 0.3, facecolor="#EAF2F8", edgecolor="#666666", lw=0.8))
    ax1.text(9.6, 1.3, "信号 2", ha="right", va="center", fontsize=8)
    for y0, y1 in ((4.95, 4.45), (4.0, 2.95), (2.5, 1.45)):
        ax1.add_patch(Rectangle((0.6, y1), 8.8, y0 - y1, facecolor="#F5F5F5", edgecolor="none", lw=0))
    ax1.add_patch(Rectangle((2.0, 5.25), 2.2, 0.28, facecolor=SECONDARY, edgecolor="#333333", lw=0.8))
    ax1.annotate("", xy=(4.3, 5.4), xytext=(1.9, 5.4),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.6))
    ax1.text(3.1, 5.85, "信号电流 I", ha="center", fontsize=8, color=SECONDARY)
    ax1.annotate("", xy=(1.9, 4.22), xytext=(4.3, 4.22),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.6))
    ax1.text(3.1, 3.65, "回流 $I_{ret}$ 紧贴走线下方", ha="center", fontsize=8, color=PRIMARY)
    ax1.annotate("", xy=(7.4, 4.95), xytext=(7.4, 4.45),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax1.text(7.55, 4.7, "h", fontsize=8.5, color="#555555")
    ax1.text(5.0, 0.35, "推荐：信号 - 地 - 电源 - 信号", ha="center", fontsize=8.3, color="#333333")
    ax1.set_title("(a) 4 层板层叠：信号紧邻地平面", fontsize=10)

    ax2.add_patch(Rectangle((0.6, 4.8), 8.8, 0.4, facecolor="#BFBFBF", edgecolor="#555555", lw=0.8))
    ax2.add_patch(Rectangle((0.6, 1.2), 8.8, 0.4, facecolor="#BFBFBF", edgecolor="#555555", lw=0.8))
    ax2.add_patch(Rectangle((0.6, 1.6), 8.8, 3.2, facecolor="#F5F5F5", edgecolor="none", lw=0))
    ax2.add_patch(Rectangle((2.0, 3.15), 5.5, 0.3, facecolor=SECONDARY, edgecolor="#333333", lw=0.8))
    ax2.text(4.75, 3.0, "内层信号走线", ha="center", va="top", fontsize=8, color=SECONDARY)
    ax2.annotate("", xy=(7.7, 3.3), xytext=(2.0, 3.3),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.5))
    ax2.annotate("", xy=(2.0, 5.0), xytext=(7.7, 5.0),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax2.annotate("", xy=(7.7, 1.4), xytext=(2.0, 1.4),
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.5))
    ax2.text(5.0, 5.4, "两侧地平面都有回流", ha="center", fontsize=8, color=PRIMARY)
    ax2.text(5.0, 0.55, "关键信号（时钟、高速总线）走内层，两侧有地", ha="center", fontsize=8.3, color="#333333")
    ax2.set_title("(b) 内层走线：上下都有地平面", fontsize=10)
    return save(fig, "2.26", "emc-stackup-4layer", output_dir)


# ---------------------------------------------------------------------------
# 7.2 走线原则
# ---------------------------------------------------------------------------


def _routing(output_dir: Path | None) -> Path:
    """7.2 90 度拐角 vs 45 度/圆弧，以及回流环路面积对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    styles = [(1.0, "90°"), (2.5, "45°"), (4.0, "圆弧")]
    for y0, name in styles:
        if name == "90°":
            ax1.plot([1.0, 1.0, 3.8], [y0, y0 + 1.0, y0 + 1.0], color=SECONDARY, lw=3.0, solid_joinstyle="miter")
        elif name == "45°":
            ax1.plot([1.0, 1.0, 1.35, 3.8], [y0, y0 + 0.65, y0 + 1.0, y0 + 1.0], color=PRIMARY, lw=3.0)
        else:
            th = np.linspace(np.pi, np.pi / 2, 40)
            ax1.plot(np.r_[1.0, 1.0 + 0.5 * np.cos(th), 3.8],
                     np.r_[y0, y0 + 0.5 + 0.5 * np.sin(th), y0 + 1.0], color=GREEN, lw=3.0)
        ax1.text(4.0, y0 + 1.0, name, fontsize=8.5, va="center")
    ax1.text(0.8, 5.65, "拐角处线宽突变、寄生电容大", fontsize=8.0, color=SECONDARY)
    ax1.text(6.6, 5.65, "推荐 45° 或圆弧", fontsize=8.3, color="#333333")
    ax1.set_title("(a) 避免 90° 拐角", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    ax2.plot([0.8, 9.2], [0.8, 0.8], color="#666666", lw=1.2)
    ax2.text(9.2, 0.45, "地平面", ha="right", fontsize=7.8, color="#666666")
    ax2.plot([1.2, 7.0], [1.4, 1.4], color=PRIMARY, lw=2.2)
    ax2.fill_between([1.2, 7.0], 0.8, 1.4, color=PRIMARY, alpha=0.15, lw=0)
    ax2.text(4.1, 1.65, "紧贴回流：环路小", ha="center", fontsize=8.2, color=PRIMARY)
    ax2.plot([1.2, 7.0], [3.8, 3.8], color=SECONDARY, lw=2.2)
    ax2.fill_between([1.2, 7.0], 0.8, 3.8, color=SECONDARY, alpha=0.12, lw=0)
    ax2.text(4.1, 4.1, "远离回流：环路大", ha="center", fontsize=8.2, color=SECONDARY)
    ax2.annotate("", xy=(7.6, 1.0), xytext=(7.6, 3.6),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax2.text(7.75, 2.3, "面积 A", fontsize=8, color=ORANGE)
    ax2.text(5.0, 5.3, "环路面积越小，辐射越弱：$E \\propto f^2 I A / r$", ha="center", fontsize=8.3, color="#333333")
    ax2.set_title("(b) 回流紧邻走线，环路面积最小", fontsize=10)
    return save(fig, "2.26", "emc-routing", output_dir)


# ---------------------------------------------------------------------------
# 7.3 20H 规则
# ---------------------------------------------------------------------------


def _20h(output_dir: Path | None) -> Path:
    """7.3 20H 规则：电源层边缘比地层内缩 20 倍介质厚度。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5.6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.6, 2.0), 8.8, 0.35, facecolor="#BFBFBF", edgecolor="#555555", lw=1.0))
    ax1.text(1.0, 1.65, "地平面 GND", fontsize=8, color="#555555")
    ax1.add_patch(Rectangle((0.6, 3.2), 6.0, 0.35, facecolor="#F4C7B8", edgecolor="#8B4513", lw=1.0))
    ax1.text(1.0, 3.7, "电源平面 PWR", fontsize=8, color="#8B4513")
    ax1.annotate("", xy=(0.6, 2.85), xytext=(0.6, 2.4),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax1.text(0.8, 2.6, "h", fontsize=9, color=ORANGE)
    ax1.annotate("", xy=(6.6, 3.38), xytext=(9.4, 3.38),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.4))
    ax1.text(8.0, 3.65, "$d_{edge}=20h$", ha="center", fontsize=9, color=PRIMARY)
    for k in range(3):
        xs = 6.2 + k * 0.55
        ax1.annotate("", xy=(xs + 0.45, 2.38), xytext=(xs, 3.15),
                     arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.0,
                                     connectionstyle="arc3,rad=-0.25"))
    ax1.text(7.9, 1.3, "边缘电场被地平面兜住\n向外辐射减小", ha="center", fontsize=8.0, color="#555555")
    ax1.text(5.0, 0.45, "$d_{edge}=20 \\times h$（h 为两平面间介质厚度）", ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("(a) 剖面：电源层内缩 20h", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.6)
    ax2.axis("off")
    ax2.add_patch(Rectangle((0.8, 0.9), 8.4, 4.0, facecolor="#BFBFBF", edgecolor="#555555", lw=1.0))
    ax2.add_patch(Rectangle((1.8, 1.7), 6.4, 2.4, facecolor="#F4C7B8", edgecolor="#8B4513", lw=1.0))
    ax2.text(5.0, 2.9, "电源平面 PWR", ha="center", fontsize=8.5, color="#8B4513")
    ax2.text(0.95, 4.55, "地平面 GND", fontsize=8, color="#555555")
    ax2.annotate("", xy=(8.3, 3.3), xytext=(9.2, 3.3),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax2.text(8.8, 3.65, "$d_{edge}$", ha="center", fontsize=8.5, color=PRIMARY)
    ax2.text(5.0, 0.45, "俯视：电源层四周都比地层边缘内缩", ha="center", fontsize=8.3, color="#555555")
    ax2.set_title("(b) 俯视：20H 内缩", fontsize=10)
    return save(fig, "2.26", "emc-20h", output_dir)


# ---------------------------------------------------------------------------
# 7.4 I/O 区域隔离
# ---------------------------------------------------------------------------


def _io_isolation(output_dir: Path | None) -> Path:
    """7.4 安静区/噪声区划分、滤波隔离与板边 Guard Ring。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.8), 9.0, 4.4, facecolor="#FAF6E8", edgecolor="#333333", lw=1.4))
    ax.add_patch(Rectangle((0.85, 1.15), 3.2, 3.7, facecolor="#E3F1E9", edgecolor="none", lw=0))
    ax.add_patch(Rectangle((4.55, 1.15), 4.6, 3.7, facecolor="#FBE7D3", edgecolor="none", lw=0))
    ax.plot([4.3, 4.3], [1.15, 4.85], color="#333333", lw=1.2, ls="--")
    ax.text(2.45, 4.45, "安静区", ha="center", fontsize=9.5, color="#006644")
    ax.text(2.45, 3.95, "模拟前端 / I/O 接口", ha="center", fontsize=8.2, color="#006644")
    ax.text(7.2, 4.5, "噪声区", ha="center", fontsize=9.5, color=SECONDARY)
    ax.text(7.2, 4.05, "开关电源 / 数字电路 / 时钟", ha="center", fontsize=8.2, color=SECONDARY)
    ax.add_patch(Rectangle((0.15, 2.4), 0.5, 1.2, facecolor="#D9D9D9", edgecolor="#333333", lw=1.0))
    ax.text(0.4, 2.0, "I/O 连接器", ha="center", fontsize=7.8, color="#555555")
    _box(ax, 5.9, 3.3, 1.3, 0.6, "DC-DC", "#FFFFFF", SECONDARY, 8)
    _box(ax, 8.3, 3.3, 1.1, 0.6, "MCU", "#FFFFFF", SECONDARY, 8)
    _box(ax, 6.3, 2.0, 1.1, 0.6, "CLK", "#FFFFFF", SECONDARY, 8)
    _box(ax, 4.3, 3.0, 0.85, 1.5, "滤波\n隔离", "#FFF4E0", ORANGE, 7.8)
    ax.annotate("", xy=(4.8, 3.0), xytext=(5.25, 3.0),
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
    ax.annotate("", xy=(3.85, 3.0), xytext=(4.8, 3.0),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.2))
    ax.text(3.2, 1.55, "噪声不直接窜到 I/O", ha="center", fontsize=8, color=PRIMARY)
    ax.add_patch(Rectangle((0.72, 1.02), 8.56, 3.96, facecolor="none", edgecolor=GREEN, lw=2.2))
    ax.text(5.0, 0.45, "Guard Ring：板边一圈地线把边缘噪声兜住", ha="center", fontsize=8.3, color="#006644")
    ax.set_title("I/O 区域隔离：噪声区远离接口，板边用地线包围", fontsize=10)
    return save(fig, "2.26", "emc-io-isolation", output_dir)


# ---------------------------------------------------------------------------
# 8.2 辐射/传导限值为何重要
# ---------------------------------------------------------------------------


def _limit_margin(output_dir: Path | None) -> Path:
    """8.2 限值曲线与裕量：Class A 较松、Class B 较严，设计留 3-6 dB。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.8)
    f = np.logspace(np.log10(30), 3, 500)
    A_lim = np.where(f < 230, 50.0, 57.0)
    B_lim = np.where(f < 230, 40.0, 47.0)
    ax.semilogx(f, A_lim, color=ORANGE, ls="--", lw=1.6, label="Class A 限值（较松）")
    ax.semilogx(f, B_lim, color=SECONDARY, ls="--", lw=1.8, label="Class B 限值（较严）")
    emission = 27 + 2.5 * np.sin(2 * np.pi * np.log10(f) / 0.9)
    for fp, amp, wd in ((120, 16, 0.03), (300, 7, 0.035), (520, 4, 0.03)):
        emission += amp * np.exp(-((np.log10(f) - np.log10(fp)) / wd) ** 2)
    ax.semilogx(f, emission, color=PRIMARY, lw=1.8, label="实测发射（示意）")
    ax.plot([120], [43.0], "o", color=SECONDARY, ms=5)
    ax.annotate("120 MHz 超标 3 dB", xy=(120, 43.0), xytext=(55, 35),
                fontsize=8.3, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([300], [45.0], "o", color=ORANGE, ms=5)
    ax.annotate("300 MHz 仅剩 2 dB 裕量：批量易翻车", xy=(300, 45.0), xytext=(60, 63),
                fontsize=8.3, color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.annotate("", xy=(650, 47), xytext=(650, 41),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.4))
    ax.text(700, 36, "留 3-6 dB\n裕量", fontsize=8.2, color="#006644")
    ax.set_xlim(30, 1000)
    ax.set_ylim(20, 68)
    ax.set_xticks([30, 100, 1000])
    ax.set_xticklabels(["30", "100", "1000"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("电场强度 (dB$\\mu$V/m)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("限值曲线是天花板：不是越安静越好，而是留够裕量", fontsize=10)
    return save(fig, "2.26", "emc-limit-margin", output_dir)


# ---------------------------------------------------------------------------
# 9.1 辐射发射测试
# ---------------------------------------------------------------------------


def _chamber(output_dir: Path | None) -> Path:
    """9.1 电波暗室 3 m / 10 m 法布置：转台、天线高度扫描、吸波材料。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.add_patch(Rectangle((0.4, 0.7), 9.2, 4.6, facecolor="#F7F7F7", edgecolor="#333333", lw=1.4))
    # absorbers
    for x in np.arange(0.7, 9.4, 0.55):
        ax.add_patch(Rectangle((x, 5.05), 0.28, 0.25, facecolor="#9BB7D4", edgecolor="none"))
        ax.add_patch(Rectangle((x, 0.72), 0.28, 0.25, facecolor="#9BB7D4", edgecolor="none"))
    ax.text(9.35, 5.25, "吸波材料", ha="right", fontsize=7.8, color="#4A6E8A")
    ax.text(5.0, 5.75, "电波暗室：内壁吸波 + 屏蔽外界电磁环境", ha="center", fontsize=8.5, color="#333333")
    # EUT + turntable
    ax.add_patch(Circle((2.0, 1.55), 0.55, facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
    _box(ax, 2.0, 2.35, 1.3, 0.7, "EUT", "#FCE9D6", SECONDARY, 8.5)
    ax.text(2.0, 0.95, "转台", ha="center", fontsize=8, color=PRIMARY)
    # antenna mast + height scan
    ax.plot([7.6, 7.6], [0.7, 4.0], color="#333333", lw=1.4)
    ax.plot([7.4, 7.8], [3.8, 4.2], color=SECONDARY, lw=1.6)
    ax.plot([7.4, 7.8], [4.2, 3.8], color=SECONDARY, lw=1.6)
    ax.text(7.6, 4.5, "接收天线", ha="center", fontsize=8.2, color=SECONDARY)
    ax.annotate("", xy=(7.25, 1.1), xytext=(7.25, 4.0),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(7.0, 2.5, "高度\n扫描\n1-4 m", ha="right", fontsize=7.8, color=ORANGE)
    ax.annotate("", xy=(7.3, 3.2), xytext=(2.6, 3.2),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.3))
    ax.text(4.95, 3.45, "3 m 法 / 10 m 法", ha="center", fontsize=8.5, color=PRIMARY)
    ax.text(4.95, 1.7, "水平 / 垂直极化，逐频点扫描", ha="center", fontsize=8.0, color="#555555")
    _box(ax, 10.8, 3.0, 1.5, 1.0, "接收机\n频谱仪", "#DFF0E4", GREEN, 8)
    ax.plot([9.6, 10.05], [3.0, 3.0], color="#333333", lw=1.2)
    ax.text(10.8, 1.9, "暗室外", ha="center", fontsize=7.8, color="#555555")
    ax.set_title("辐射发射测试：3 m 法场地小、10 m 法更接近远场", fontsize=10)
    return save(fig, "2.26", "emc-chamber", output_dir)


# ---------------------------------------------------------------------------
# 9.2 传导发射测试
# ---------------------------------------------------------------------------


def _lisn(output_dir: Path | None) -> Path:
    """9.2 LISN 内部 50 uH / 50 Ohm 电路与 EUT-LISN-接收机连接。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4, width_ratios=[1.15, 1.0])

    def ckt(d):
        d += elm.Dot().at((0.4, 2.5)).label("EUT", loc="left")
        d += elm.Line().at((0.4, 2.5)).right().length(0.6)
        d += elm.Dot()
        tap = d.here
        d += elm.Inductor().right().length(1.4).label("$50\\ \\mu$H", loc="top")
        d += elm.Dot()
        d += elm.Line().right().length(0.35)
        d += elm.Capacitor().down().length(0.9).label("1 $\\mu$F", loc="bottom")
        d += elm.Ground()
        d += elm.Line().at((3.9, 2.5)).right().length(0.7)
        d += elm.Label().at((4.7, 2.5)).label("至电网", loc="right")
        d += elm.Capacitor().at(tap).down().length(0.8).label("0.1 $\\mu$F", loc="bottom")
        d += elm.Dot()
        d += elm.Resistor().down().length(0.9).label("$50\\ \\Omega$", loc="bottom")
        d += elm.Ground()
        d += elm.Line().at((1.0, 1.7)).left().length(0.6).label("至接收机", loc="left")

    circuit(ax1, ckt)
    ax1.set_title("(a) LISN 单线等效：50 $\\mu$H + 50 $\\Omega$", fontsize=9.5)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.2)
    ax2.axis("off")
    _box(ax2, 1.4, 3.6, 2.0, 0.9, "EUT\n被测设备", "#FCE9D6", SECONDARY, 8.5)
    _box(ax2, 5.0, 3.6, 2.4, 1.1, "LISN\n稳定已知阻抗\n隔离电网噪声", "#EAF2F8", PRIMARY, 8.0)
    _box(ax2, 8.6, 3.6, 1.8, 0.9, "电网", "#F2F2F2", "#555555", 8.5)
    _box(ax2, 5.0, 1.2, 2.4, 0.9, "接收机 / 频谱仪", "#DFF0E4", GREEN, 8.2)
    ax2.annotate("", xy=(3.75, 3.6), xytext=(2.45, 3.6),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax2.annotate("", xy=(7.55, 3.6), xytext=(6.25, 3.6),
                 arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax2.annotate("", xy=(5.0, 1.7), xytext=(5.0, 3.0),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax2.text(5.0, 0.45, "150 kHz-30 MHz 传导发射", ha="center", fontsize=8.2, color="#555555")
    ax2.set_title("(b) 连接关系：噪声只进接收机", fontsize=9.5)
    return save(fig, "2.26", "emc-lisn", output_dir)


# ---------------------------------------------------------------------------
# 9.3 近场探头预扫描
# ---------------------------------------------------------------------------


def _nearfield(output_dir: Path | None) -> Path:
    """9.3 近场探头贴近 PCB 定位；探头在热回路上方 vs 远离噪声源的频谱。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    ax1.add_patch(Rectangle((0.5, 0.8), 9.0, 4.2, facecolor="#E3F1E9", edgecolor="#666666", lw=1.2))
    _box(ax1, 2.2, 3.9, 1.8, 0.8, "Buck IC", "#FCE9D6", SECONDARY, 8.2)
    _box(ax1, 5.0, 3.9, 1.6, 0.8, "电感", "#FFFFFF", "#555555", 8.2)
    _box(ax1, 7.8, 3.9, 1.8, 0.8, "输入电容", "#FFFFFF", "#555555", 8.2)
    ax1.plot([1.8, 8.8], [2.9, 2.9], color=PRIMARY, lw=2.0)
    ax1.plot([3.1, 3.1], [3.5, 2.9], color=PRIMARY, lw=1.2)
    ax1.plot([5.0, 5.0], [3.5, 2.9], color=PRIMARY, lw=1.2)
    ax1.plot([7.8, 7.8], [3.5, 2.9], color=PRIMARY, lw=1.2)
    ax1.add_patch(Arc((4.0, 2.25), 1.0, 0.8, theta1=0, theta2=360, color=ORANGE, lw=1.6))
    ax1.plot([4.0, 4.0], [2.65, 3.1], color=ORANGE, lw=1.2)
    ax1.text(4.0, 1.55, "近场探头", ha="center", fontsize=8.2, color=ORANGE)
    ax1.annotate("", xy=(6.2, 2.3), xytext=(4.6, 2.3),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2))
    ax1.text(5.0, 0.35, "贴近板面即可定位：哪个器件、哪段走线最强", ha="center", fontsize=8.2, color="#555555")
    ax1.set_title("(a) 近场探头扫描 PCB", fontsize=10)

    f = np.logspace(np.log10(0.15), np.log10(30), 1500)

    def spec(peaks, base):
        y = base + 1.2 * np.sin(2 * np.pi * np.log10(f))
        for fp, amp in peaks:
            y += amp * np.exp(-((np.log10(f) - np.log10(fp)) / 0.014) ** 2)
        return y

    ax2.semilogx(f, spec([(0.5, 28), (1.0, 22), (1.5, 18), (2.0, 15)], 32), color=SECONDARY, lw=1.5,
                 label="探头贴近 Buck 热回路")
    ax2.semilogx(f, spec([(0.5, 5), (1.0, 3)], 24), color=PRIMARY, lw=1.5, ls="--",
                 label="探头远离噪声源")
    ax2.set_xlim(0.15, 30)
    ax2.set_ylim(18, 68)
    ax2.set_xticks([0.15, 0.5, 1, 3, 10, 30])
    ax2.set_xticklabels(["0.15", "0.5", "1", "3", "10", "30"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("频率 (MHz)")
    ax2.set_ylabel("接收幅度 (dB$\\mu$V)")
    ax2.grid(True, which="both", ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax2.text(0.18, 20.5, "预兼容测试：早期快速定位，成本低；正式测试：最终认证", fontsize=7.8, color="#555555")
    ax2.set_title("(b) 探头一靠近，尖峰就露出来", fontsize=10)
    return save(fig, "2.26", "emc-nearfield", output_dir)


# ---------------------------------------------------------------------------
# 走一遍：500 kHz 传导超标怎么查
# ---------------------------------------------------------------------------


def _walkthrough(output_dir: Path | None) -> Path:
    """走一遍：500 kHz 差模超标 6 dB，整改后裕量 2 dB，最终裕量 5 dB。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.25, 1.0])

    f = np.logspace(np.log10(0.15), np.log10(30), 2000)

    def spec(amp500, base=30.0):
        y = base + 1.3 * np.sin(2 * np.pi * np.log10(f) * 1.5)
        for fp, amp in ((0.5, amp500), (1.0, amp500 * 0.55), (1.5, amp500 * 0.40), (2.0, amp500 * 0.30)):
            y += amp * np.exp(-((np.log10(f) - np.log10(fp)) / 0.012) ** 2)
        return y

    ax1.semilogx(f, spec(32), color=SECONDARY, lw=1.5, label="整改前")
    ax1.semilogx(f, spec(24), color=ORANGE, lw=1.3, ls="--", label="第一次整改")
    ax1.semilogx(f, spec(21), color=GREEN, lw=1.5, label="最终")
    ax1.axhline(56, color="#333333", ls="--", lw=1.2)
    ax1.text(18, 57, "限值 56 dB$\\mu$V", ha="right", fontsize=8, color="#333333")
    ax1.plot([0.5], [62], "o", color=SECONDARY, ms=5)
    ax1.annotate("500 kHz 超标 6 dB", xy=(0.5, 62), xytext=(0.8, 64),
                 fontsize=8.2, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("", xy=(0.5, 50), xytext=(1.0, 50),
                 arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.2))
    ax1.annotate("尖峰间隔 500 kHz\n= 开关频率", xy=(1.0, 50), xytext=(3.2, 63),
                 fontsize=7.8, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.8))
    ax1.set_xlim(0.15, 30)
    ax1.set_ylim(26, 70)
    ax1.set_xticks([0.15, 0.5, 1, 3, 10, 30])
    ax1.set_xticklabels(["0.15", "0.5", "1", "3", "10", "30"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_xlabel("频率 (MHz)")
    ax1.set_ylabel("传导幅度 (dB$\\mu$V)")
    ax1.grid(True, which="both", ls="--")
    ax1.legend(loc="lower left", frameon=False, fontsize=7.5)
    ax1.set_title("(a) LISN 频谱：尖峰间隔 = 开关频率", fontsize=9.5)

    names = ["整改前", "第一次整改\n+ 8 dB", "最终\n再优化"]
    margins = [-6, 2, 5]
    colors = [SECONDARY, ORANGE, GREEN]
    ax2.bar(range(3), margins, color=colors, width=0.55, alpha=0.85)
    ax2.axhline(0, color="#333333", lw=1.0)
    ax2.axhspan(3, 6, color=GREEN, alpha=0.15, lw=0)
    ax2.text(-0.3, 6.7, "3-6 dB 工程惯例", ha="left", fontsize=7.8, color="#006644")
    for i, v in enumerate(margins):
        ax2.text(i, v + (0.4 if v >= 0 else -0.9), "%+d dB" % v, ha="center", fontsize=8.5,
                 color=colors[i])
    ax2.set_xticks(range(3), names, fontsize=8)
    ax2.set_ylim(-8, 8)
    ax2.set_ylabel("500 kHz 处裕量 (dB)")
    ax2.grid(True, axis="y", ls="--")
    ax2.set_title("(b) 裕量：-6 $\\to$ +2 $\\to$ +5 dB", fontsize=9.5)
    return save(fig, "2.26", "emc-walkthrough-500k", output_dir)


# ---------------------------------------------------------------------------
# 10.1 电源线滤波器的构成
# ---------------------------------------------------------------------------


def _line_filter(output_dir: Path | None) -> Path:
    """10.1 共模扼流圈差模/共模磁通对比 + 扼流圈/X/Y 电容滤波器电路。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6, width_ratios=[1.05, 1.15])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")

    for x0, mode in ((2.5, "dm"), (7.5, "cm")):
        ax1.add_patch(FancyBboxPatch((x0 - 0.45, 1.9), 0.9, 2.8, boxstyle="round,pad=0.02",
                                     facecolor="#D9D9D9", edgecolor="#666666", lw=1.0))
        ax1.text(x0, 1.45, "磁芯", ha="center", fontsize=7.8, color="#555555")
        for xs in (x0 - 0.75, x0 + 0.75):
            ax1.plot([xs, xs], [2.0, 4.6], color="#333333", lw=1.1)
            for yy in (2.5, 3.2, 3.9):
                ax1.add_patch(Arc((xs, yy), 0.30, 0.32, theta1=-90, theta2=90, color=PRIMARY, lw=1.3))
        if mode == "dm":
            ax1.annotate("", xy=(x0 - 0.95, 4.4), xytext=(x0 - 0.95, 2.2),
                         arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
            ax1.annotate("", xy=(x0 + 0.95, 2.2), xytext=(x0 + 0.95, 4.4),
                         arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.4))
            ax1.annotate("", xy=(x0 - 0.15, 4.3), xytext=(x0 - 0.15, 2.3),
                         arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
            ax1.annotate("", xy=(x0 + 0.15, 2.3), xytext=(x0 + 0.15, 4.3),
                         arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
            ax1.text(x0, 5.45, "差模 DM", ha="center", fontsize=8.8, color=SECONDARY)
            ax1.text(x0, 0.85, "磁通抵消\n$Z\\approx0$，信号畅通", ha="center", fontsize=8.0, color="#333333")
        else:
            ax1.annotate("", xy=(x0 - 0.95, 4.4), xytext=(x0 - 0.95, 2.2),
                         arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
            ax1.annotate("", xy=(x0 + 0.95, 4.4), xytext=(x0 + 0.95, 2.2),
                         arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
            ax1.annotate("", xy=(x0 - 0.15, 4.3), xytext=(x0 - 0.15, 2.3),
                         arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
            ax1.annotate("", xy=(x0 + 0.15, 4.3), xytext=(x0 + 0.15, 2.3),
                         arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
            ax1.text(x0, 5.45, "共模 CM", ha="center", fontsize=8.8, color=PRIMARY)
            ax1.text(x0, 0.85, "磁通相加\n$Z=j\\omega L_{cm}$ 高阻", ha="center", fontsize=8.0, color="#333333")
    ax1.set_title("(a) 共模扼流圈：差模抵消、共模相加", fontsize=9.5)

    def ckt(d):
        d += elm.Dot().at((0.3, 3.4))
        d += elm.Line().at((0.3, 3.4)).right().length(0.4)
        d += elm.Inductor().right().length(1.2).label("共模扼流圈", loc="top")
        d += elm.Line().right().length(0.5)
        d += elm.Dot()
        d += elm.Line().right().length(1.0)
        d += elm.Dot()
        d += elm.Line().right().length(1.0)
        d += elm.Dot()
        d += elm.Line().right().length(0.5)
        d += elm.Label().at((5.6, 3.4)).label("L", loc="right")

        d += elm.Dot().at((0.3, 2.4))
        d += elm.Line().at((0.3, 2.4)).right().length(0.4)
        d += elm.Inductor().right().length(1.2)
        d += elm.Line().right().length(0.5)
        d += elm.Dot()
        d += elm.Line().right().length(2.5)
        d += elm.Label().at((5.6, 2.4)).label("N", loc="right")

        d += elm.Capacitor().at((3.1, 3.4)).down().length(1.0).label("X 电容", loc="bottom")

        d += elm.Line().at((2.0, 0.4)).right().length(3.8)
        d += elm.Label().at((5.9, 0.4)).label("PE", loc="right")
        d += elm.Line().at((4.2, 3.4)).down().length(1.3)
        d += elm.Capacitor().down().length(0.8).label("Y", loc="bottom")
        d += elm.Line().down().length(0.9)
        d += elm.Line().at((4.8, 2.4)).down().length(0.3)
        d += elm.Capacitor().down().length(0.8).label("Y", loc="bottom")
        d += elm.Line().down().length(0.9)

    circuit(ax2, ckt)
    ax2.plot([0.75, 1.85], [2.75, 2.75], color="#666666", lw=1.0)
    ax2.plot([0.75, 1.85], [3.05, 3.05], color="#666666", lw=1.0)
    ax2.set_title("(b) 扼流圈 + X 电容（差模）+ Y 电容（共模）", fontsize=9.5)
    return save(fig, "2.26", "emc-line-filter", output_dir)


# ---------------------------------------------------------------------------
# 10.2 选型原则
# ---------------------------------------------------------------------------


def _filter_mismatch(output_dir: Path | None) -> Path:
    """10.2 阻抗失配原则：低阻源串高阻、高阻源并低阻。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.2)

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5)
    ax1.axis("off")
    _box(ax1, 1.5, 3.2, 2.0, 1.0, "低阻源\n（电容 / 电网）", "#EAF2F8", PRIMARY, 8.0)
    _box(ax1, 5.0, 3.2, 2.2, 1.0, "串联高阻\n（共模扼流圈）", "#FCE9D6", SECONDARY, 8.0)
    _box(ax1, 8.5, 3.2, 2.0, 1.0, "高阻负载\n（芯片 / 天线）", "#DFF0E4", GREEN, 8.0)
    for x0, x1 in ((2.55, 3.85), (6.15, 7.45)):
        ax1.annotate("", xy=(x1, 3.2), xytext=(x0, 3.2),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax1.text(5.0, 1.5, "低阻源串高阻：失配大，串联元件挡得住", ha="center", fontsize=8.2, color="#333333")
    ax1.set_title("(a) 串联高阻放在高阻负载前", fontsize=9.8)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5)
    ax2.axis("off")
    _box(ax2, 1.5, 3.2, 2.0, 1.0, "高阻源\n（长走线 / 天线）", "#EAF2F8", PRIMARY, 8.0)
    _box(ax2, 5.0, 3.2, 2.2, 1.0, "并联低阻\n（X / Y 电容）", "#FCE9D6", SECONDARY, 8.0)
    _box(ax2, 8.5, 3.2, 2.0, 1.0, "低阻负载\n（机壳 / 地）", "#DFF0E4", GREEN, 8.0)
    for x0, x1 in ((2.55, 3.85), (6.15, 7.45)):
        ax2.annotate("", xy=(x1, 3.2), xytext=(x0, 3.2),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax2.plot([5.0, 5.0], [2.65, 1.2], color=SECONDARY, lw=1.2, ls="--")
    ax2.plot([4.7, 5.3], [1.2, 1.2], color=SECONDARY, lw=1.4)
    ax2.plot([4.8, 5.2], [1.05, 1.05], color=SECONDARY, lw=1.4)
    ax2.plot([4.9, 5.1], [0.9, 0.9], color=SECONDARY, lw=1.4)
    ax2.text(5.0, 0.35, "高阻源并低阻：噪声被低阻旁路到地", ha="center", fontsize=8.2, color="#333333")
    ax2.set_title("(b) 并联低阻放在低阻负载前", fontsize=9.8)
    return save(fig, "2.26", "emc-filter-mismatch", output_dir)


# ---------------------------------------------------------------------------
# 11.2 分级防护原则
# ---------------------------------------------------------------------------


def _esd_stages(output_dir: Path | None) -> Path:
    """11.2 多级 ESD 防护：GDT/MOV 慢而强在前，TVS 快而精在后。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.5, width_ratios=[1.1, 1.0])

    ax1.set_xlim(0, 11)
    ax1.set_ylim(0, 5.2)
    ax1.axis("off")
    labels = [
        (1.15, "端口", "#F2F2F2", "#555555", "浪涌\nESD 入口"),
        (3.35, "GDT / MOV", "#FCE9D6", SECONDARY, "慢而强\n泄放大部分能量"),
        (5.55, "电阻 / 扼流圈", "#FFF4E0", ORANGE, "限流\n拉开时间差"),
        (7.75, "TVS", "#EAF2F8", PRIMARY, "快而精\n精细钳位"),
        (9.9, "芯片", "#DFF0E4", GREEN, "最敏感\n被保护对象"),
    ]
    for cx, title, fc, ec, sub in labels:
        _box(ax1, cx, 3.3, 1.85, 1.1, title + "\n" + sub, fc, ec, 7.5)
    for x0 in (2.1, 4.3, 6.5, 8.7):
        ax1.annotate("", xy=(x0 + 0.12, 3.3), xytext=(x0 - 0.12, 3.3),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax1.text(5.5, 1.2, "慢而强在前 $\\to$ 快而精在后", ha="center", fontsize=8.8, color="#333333")
    ax1.set_title("(a) 多级防护的排列顺序", fontsize=9.8)

    t = np.linspace(0, 5, 800)
    surge = 8000 * (np.exp(-((t - 0.6) / 0.12) ** 2) + 0.35 * np.exp(-((t - 1.1) / 0.3) ** 2))
    after_g = np.minimum(surge, 150 * (1 - np.exp(-np.clip((t - 0.6) / 0.25, 0, None))))
    after_tvs = np.minimum(after_g, 15.0)
    ax2.semilogy(t, np.maximum(surge, 1), color=SECONDARY, lw=1.8, label="端口浪涌 8 kV")
    ax2.semilogy(t, np.maximum(after_g, 1), color=ORANGE, lw=1.6, ls="--", label="GDT/MOV 后约 150 V")
    ax2.semilogy(t, np.maximum(after_tvs, 1), color=GREEN, lw=1.8, label="TVS 后约 15 V")
    ax2.set_xlim(0, 5)
    ax2.set_ylim(5, 12000)
    ax2.set_yticks([10, 100, 1000, 10000])
    ax2.set_yticklabels(["10 V", "100 V", "1 kV", "10 kV"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("时间（示意）")
    ax2.set_ylabel("端口电压")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax2.set_title("(b) 一阶一阶把电压降下来", fontsize=9.8)
    return save(fig, "2.26", "emc-esd-stages", output_dir)


# ---------------------------------------------------------------------------
# 12. EMC 整改排查
# ---------------------------------------------------------------------------


def _debug_loop(output_dir: Path | None) -> Path:
    """12 测量-定位-整改-复测闭环；窄带尖峰 vs 宽带底噪的频谱判读。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8, width_ratios=[1.1, 1.0])

    ax1.set_xlim(0, 10.2)
    ax1.set_ylim(0.8, 7.6)
    ax1.axis("off")
    _box(ax1, 5.0, 6.4, 3.6, 1.1, "1 测量\nLISN / 暗室找超标频点", "#FCE9D6", SECONDARY, 8.0)
    _box(ax1, 8.2, 4.2, 3.4, 1.1, "2 定位\n频谱特征 + 近场探头", "#EAF2F8", PRIMARY, 8.0)
    _box(ax1, 5.0, 2.0, 3.6, 1.1, "3 整改\n先源头后路径", "#FFF4E0", ORANGE, 8.0)
    _box(ax1, 1.8, 4.2, 3.4, 1.1, "4 复测\n确认频点与裕量", "#DFF0E4", GREEN, 8.0)
    for p0, p1 in (((6.8, 6.1), (8.2, 4.8)), ((8.2, 3.6), (6.8, 2.3)),
                   ((3.2, 2.3), (1.8, 3.6)), ((1.8, 4.8), (3.2, 6.1))):
        ax1.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
    ax1.text(5.0, 4.2, "每次只改\n一个变量", ha="center", va="center", fontsize=8.2, color="#555555")
    ax1.set_title("(a) 整改闭环：测量-定位-整改-复测", fontsize=9.8)

    x = np.linspace(0, 10, 800)
    nb = 3.2 + 0.15 * np.sin(2 * np.pi * x * 0.8)
    for xc in (2.0, 4.0, 6.0, 8.0):
        nb += 1.5 * np.exp(-((x - xc) / 0.06) ** 2)
    bb = 0.6 + 0.75 * np.exp(-((x - 5.0) / 2.2) ** 2) + 0.16 * np.sin(2 * np.pi * x * 5.0) * np.sin(2 * np.pi * x * 1.7)
    ax2.plot(x, nb, color=SECONDARY, lw=1.3)
    ax2.plot(x, bb, color=PRIMARY, lw=1.3)
    ax2.text(0.2, 5.15, "窄带尖峰：时钟 / 开关频率及谐波", fontsize=8.0, color=SECONDARY)
    ax2.text(0.2, 1.7, "宽带底噪：开关瞬态、地弹", fontsize=8.0, color=PRIMARY)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 5.8)
    ax2.set_yticks([])
    ax2.set_xticks([])
    ax2.set_xlabel("频率")
    ax2.set_ylabel("幅度")
    ax2.set_title("(b) 先看形状：尖峰还是鼓包", fontsize=9.8)
    return save(fig, "2.26", "emc-debug-loop", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        save_dot(DOT, "2.26", "emc-coupling", output_dir),
        _emi_ems(output_dir),
        _radiated_e(output_dir),
        _cm_path(output_dir),
        _cap_model(output_dir),
        _cap_select(output_dir),
        _single_point(output_dir),
        _ground_loop(output_dir),
        _efield_shield(output_dir),
        _mfield_shield(output_dir),
        _shield_se(output_dir),
        _slot_leak(output_dir),
        _stackup(output_dir),
        _routing(output_dir),
        _20h(output_dir),
        _io_isolation(output_dir),
        _limit_margin(output_dir),
        _chamber(output_dir),
        _lisn(output_dir),
        _nearfield(output_dir),
        _walkthrough(output_dir),
        _line_filter(output_dir),
        _filter_mismatch(output_dir),
        _esd_stages(output_dir),
        _debug_loop(output_dir),
    ]
