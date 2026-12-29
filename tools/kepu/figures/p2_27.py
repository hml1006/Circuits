"""2.27 整流与 DC-DC：Buck/Boost 两开关状态与伏秒平衡波形。"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

from common import (
    ACCENT,
    FONT_FAMILY,
    OKABE_ITO,
    PRIMARY,
    SECONDARY,
    save_schemdraw,
    save_svg,
    setup_matplotlib,
)

CHAPTERS = ["2.27"]


def _buck_state(d, y0: float, on: bool):
    """在给定纵坐标画一个 Buck 电路；on=True 为上管导通状态。"""
    d += elm.Label().at((3, y0 + 4.25)).label("上管导通，D1 截止" if on else "上管关断，D1 续流")
    d += elm.SourceV().at((0, y0)).up().label("$V_{in}$")
    d += elm.Switch(action="close" if on else "open").at((0, y0 + 3)).right().label("Q1")
    d += elm.Line().at((2, y0 + 3)).right().to((3, y0 + 3))
    d += elm.Dot().at((3, y0 + 3))
    d += elm.Diode().at((3, y0)).up().to((3, y0 + 3)).color(
        OKABE_ITO["grey"] if on else OKABE_ITO["black"]
    ).label("D1", loc="bottom")
    d += elm.Inductor().at((3, y0 + 3)).right().to((6, y0 + 3)).label("L")
    d += elm.Dot().at((6, y0 + 3))
    d += elm.Capacitor().at((6, y0 + 3)).down().to((6, y0)).label("C")
    d += elm.Ground().at((6, y0))
    d += elm.Line().at((0, y0)).right().to((6, y0))
    d += elm.Arrow().at((6, y0 + 3)).right().length(0.9).label("$V_o$")


def _boost_state(d, y0: float, on: bool):
    """在给定纵坐标画一个 Boost 电路；on=True 为开关导通状态。"""
    d += elm.Label().at((2.8, y0 + 4.25)).label("开关导通，D1 截止" if on else "开关关断，D1 导通")
    d += elm.SourceV().at((0, y0)).up().label("$V_{in}$")
    d += elm.Inductor().at((0, y0 + 3)).right().to((2.5, y0 + 3)).label("L")
    d += elm.Dot().at((2.5, y0 + 3))
    d += elm.Switch(action="close" if on else "open").at((2.5, y0 + 3)).down().to((2.5, y0)).label("Q1")
    d += elm.Dot().at((2.5, y0))
    d += elm.Diode().at((2.5, y0 + 3)).right().to((5, y0 + 3)).color(
        OKABE_ITO["grey"] if on else OKABE_ITO["black"]
    ).label("D1", loc="bottom")
    d += elm.Dot().at((5, y0 + 3))
    d += elm.Capacitor().at((5, y0 + 3)).down().to((5, y0)).label("C")
    d += elm.Ground().at((5, y0))
    d += elm.Line().at((0, y0)).right().to((5, y0))
    d += elm.Arrow().at((5, y0 + 3)).right().length(0.9).label("$V_o$")


def _buck_states(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)
    _buck_state(d, 6.0, on=True)
    _buck_state(d, 0.0, on=False)
    return save_schemdraw(d, "2.27", "buck-two-states", output_dir)


def _boost_states(output_dir: Path | None) -> Path:
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)
    _boost_state(d, 6.0, on=True)
    _boost_state(d, 0.0, on=False)
    return save_schemdraw(d, "2.27", "boost-two-states", output_dir)


def _volt_second(output_dir: Path | None) -> Path:
    """CCM Buck 的 v_L 与 i_L 波形，正负伏秒面积相等。"""
    import numpy as np

    plt = setup_matplotlib()
    vin, vo, io = 24.0, 5.0, 2.0
    duty = vo / vin
    ripple = 0.60
    i_min = io - ripple / 2

    t = np.linspace(0.0, 2.0, 2000)
    phase = np.mod(t, 1.0)
    v_l = np.where(phase < duty, vin - vo, -vo)
    i_l = np.where(
        phase < duty,
        i_min + ripple * phase / duty,
        i_min + ripple * (1.0 - (phase - duty) / (1.0 - duty)),
    )

    fig, (ax_v, ax_i) = plt.subplots(
        2, 1, figsize=(6.4, 4.4), sharex=True, gridspec_kw={"height_ratios": [1, 1.1]}
    )

    ax_v.fill_between(t, 0, v_l, where=(v_l > 0), color=SECONDARY, alpha=0.18)
    ax_v.fill_between(t, 0, v_l, where=(v_l < 0), color=PRIMARY, alpha=0.18)
    ax_v.plot(t, v_l, color=PRIMARY, drawstyle="steps-post")
    ax_v.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_v.annotate(
        "正伏秒\n$(V_{in}-V_o)DT_s$",
        xy=(duty / 2, vin - vo),
        xytext=(duty / 2, vin - vo + 2.5),
        ha="center",
        va="bottom",
        fontsize=9,
        color=SECONDARY,
    )
    ax_v.annotate(
        "负伏秒\n$V_o(1-D)T_s$",
        xy=(duty + (1 - duty) / 2, -vo),
        xytext=(duty + (1 - duty) / 2, -vo - 4.5),
        ha="center",
        va="top",
        fontsize=9,
        color=PRIMARY,
    )
    ax_v.set_ylabel("$v_L$ (V)")
    ax_v.set_ylim(-vo - 9, vin - vo + 7.5)
    ax_v.set_title("CCM Buck：电感电压与电流的伏秒平衡")
    ax_v.grid(True, linestyle="--")

    ax_i.plot(t, i_l, color=ACCENT)
    ax_i.axhline(io, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_i.annotate("$I_o$", xy=(1.96, io), xytext=(2, 6), textcoords="offset points",
                  ha="right", fontsize=9, color=OKABE_ITO["grey"])
    ax_i.annotate(
        "",
        xy=(1.55, io + ripple / 2),
        xytext=(1.55, io - ripple / 2),
        arrowprops=dict(arrowstyle="<->", color=ACCENT, linewidth=1.0),
    )
    ax_i.annotate(
        r"$\Delta I_L$",
        xy=(1.55, io + ripple / 2),
        textcoords="offset points",
        xytext=(4, 3),
        ha="left",
        va="bottom",
        fontsize=9,
        color=ACCENT,
    )
    ax_i.set_ylabel("$i_L$ (A)")
    ax_i.set_xlabel("时间 $t/T_s$")
    ax_i.set_xlim(0, 2)
    ax_i.set_ylim(i_min - 0.35, i_min + ripple + 0.5)
    ax_i.grid(True, linestyle="--")

    for ax in (ax_v, ax_i):
        for k in range(3):
            ax.axvline(k, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.7)

    fig.tight_layout()
    return save_svg(fig, "2.27", "buck-volt-second", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.27）：整流、DC-DC 拓扑、纹波、磁热与闭环
# ---------------------------------------------------------------------------

import numpy as np  # noqa: E402

from primitives import GREEN, GREY, ORANGE, SKY, circuit, panel_grid, point, save  # noqa: E402


def _cap_filter(t, f, vm, i_load, cap, v_start=None):
    """电容输入滤波一阶仿真：整流电压高于电容电压时钳位充电，否则按恒流放电。"""
    v_rect = np.abs(vm * np.sin(2 * np.pi * f * t))
    dt = t[1] - t[0]
    vc = (vm * 0.9) if v_start is None else v_start
    out = np.empty_like(t)
    for k in range(len(t)):
        if v_rect[k] >= vc:
            vc = v_rect[k]
        else:
            vc = max(vc - i_load / cap * dt, 0.0)
        out[k] = vc
    return v_rect, out


def _rect_chain(output_dir: Path | None) -> Path:
    """整流的四个环节：交流输入 -> 单向脉动 -> 电容滤波 -> 稳压直流（参数同 220 V 算例）。"""
    fig, axes = panel_grid(4, width=2.5, height=2.4)
    t = np.linspace(0, 0.04, 4000)
    vm, f = 311.0, 50.0
    v_ac = vm * np.sin(2 * np.pi * f * t)
    _, v_cap = _cap_filter(t, f, vm, 1.0, 470e-6)

    axes[0].plot(t * 1000, v_ac, color=PRIMARY)
    axes[0].set_title("1. 交流输入", fontsize=10)
    axes[1].plot(t * 1000, np.abs(v_ac), color=ORANGE)
    axes[1].axhline(2 * vm / np.pi, color=GREY, ls="--", lw=1.0)
    axes[1].text(0.5, 355, "平均 198 V", ha="left", va="top", fontsize=8, color="#555555")
    axes[1].set_title("2. 整流：单向脉动", fontsize=10)
    axes[2].plot(t * 1000, v_cap, color=ACCENT)
    axes[2].axhline(vm, color=GREY, ls=":", lw=1.0)
    axes[2].text(0.5, 355, "峰值 311 V", ha="left", va="top", fontsize=8, color="#555555")
    axes[2].set_title("3. 电容滤波：带纹波", fontsize=10)
    axes[3].plot(t * 1000, np.full_like(t, 300.0), color=ACCENT)
    axes[3].text(20, 150, "稳压 / DC-DC 后\n纹波再降 1~2 个数量级", ha="center", fontsize=8, color="#555555")
    axes[3].set_title("4. 稳压 / DC-DC：平稳直流", fontsize=10)
    for k, ax in enumerate(axes):
        ax.set_xlabel("时间 (ms)")
        ax.grid(True, ls="--")
        if k == 3:
            ax.set_ylim(0, 380)
        else:
            ax.set_ylim(-360, 380)
    axes[0].set_ylabel("电压 (V)")
    fig.suptitle("整流的任务：把 220 V 交流一步步变成平稳直流", fontsize=11)
    return save(fig, "2.27", "rect-chain", output_dir)


def _rectifier_compare(output_dir: Path | None) -> Path:
    """半波与桥式整流电路 + 输出波形，标出导通二极管与 2V_D 压降。"""
    import schemdraw.elements as elm

    fig, (ax_h, ax_b, ax_w) = panel_grid(
        3, width=3.1, height=3.2, width_ratios=[0.9, 1.15, 1.9]
    )

    def half(d):
        d += elm.SourceV().at((0, 0)).up().length(2).label("$v_s$")
        d += elm.Line().at((0, 2)).right().length(0.4)
        d += elm.Diode().right().length(1.2).label("D")
        d += elm.Line().right().length(0.4)
        d += elm.Resistor().down().length(2).label("$R_L$")
        d += elm.Line().left().to((0, 0))

    circuit(ax_h, half)
    ax_h.set_title("半波：1 只二极管", fontsize=10)

    def bridge(d):
        d += elm.Diode().at((1.2, 1.0)).to((1.2, 2.0)).label("D3", loc="bottom")
        d += elm.Diode().at((1.2, 2.0)).to((1.2, 3.0)).label("D1", loc="bottom")
        d += elm.Diode().at((2.8, 1.0)).to((2.8, 2.0)).label("D4", loc="bottom")
        d += elm.Diode().at((2.8, 2.0)).to((2.8, 3.0)).label("D2", loc="bottom")
        d += elm.Line().at((1.2, 3.0)).right().to((2.8, 3.0))
        d += elm.Line().at((1.2, 1.0)).right().to((2.8, 1.0))
        d += elm.SourceV().at((1.2, 2.0)).right().to((2.8, 2.0)).label("$v_s$", loc="bottom")
        d += elm.Line().at((2.8, 3.0)).right().length(1.0)
        d += elm.Resistor().at((3.8, 3.0)).down().length(2.0).label("$R_L$")
        d += elm.Line().at((3.8, 1.0)).left().length(1.0)
        d += elm.Label().at((4.35, 2.0)).label("$v_o$")

    circuit(ax_b, bridge)
    ax_b.set_title("桥式：4 只二极管，每半周 2 只导通\n（输出少约 $2V_D$）", fontsize=9.5)

    t = np.linspace(0, 0.04, 4000)
    vm, f = 311.0, 50.0
    v_s = vm * np.sin(2 * np.pi * f * t)
    v_half = np.clip(v_s, 0, None)
    v_full = np.abs(v_s)
    ax_w.plot(t * 1000, v_s, color=GREY, ls=":", lw=1.2, label="输入 $v_s$")
    ax_w.plot(t * 1000, v_half, color=ORANGE, lw=1.5, label="半波输出")
    ax_w.plot(t * 1000, v_full, color=PRIMARY, lw=1.8, label="全波输出")
    ax_w.axhline(vm / np.pi, color=ORANGE, ls="--", lw=1.0)
    ax_w.axhline(2 * vm / np.pi, color=PRIMARY, ls="--", lw=1.0)
    ax_w.set_xlim(0, 40)
    ax_w.set_ylim(-350, 520)
    ax_w.set_yticks([-311, 0, 99, 198, 311])
    ax_w.set_yticklabels(["-311", "0", "99 半波均值", "198 全波均值", "311 峰值"])
    ax_w.tick_params(axis="y", labelsize=8)
    ax_w.legend(frameon=False, loc="upper center", ncol=3, fontsize=7.8)
    ax_w.set_xlabel("时间 (ms)")
    ax_w.set_ylabel("电压 (V)")
    ax_w.set_title("输出波形：全波把负半周翻上来，脉动频率翻倍", fontsize=10)
    ax_w.grid(True, ls="--")
    return save(fig, "2.27", "rectifier-compare", output_dir)


def _cap_filter_ripple(output_dir: Path | None) -> Path:
    """电容输入滤波：输出锯齿纹波与二极管窄脉冲电流（220 V/50 Hz、1 A、470 µF）。"""
    fig, (ax_v, ax_i) = panel_grid(
        2, ncols=1, width=7.0, height=2.8, sharex=True, gridspec_kw={"height_ratios": [1.15, 1.0]}
    )
    f, vm, io, cap = 50.0, 311.0, 1.0, 470e-6
    t = np.linspace(0, 0.06, 6000)
    v_rect, v_o = _cap_filter(t, f, vm, io, cap)
    dvdt = np.gradient(v_o, t)
    i_d = np.where(v_rect >= v_o - 0.5, np.clip(cap * dvdt + io, 0, None), 0.0)

    ax_v.plot(t * 1000, v_rect, color=GREY, ls=":", lw=0.9, label="整流电压 $|v_s|$")
    ax_v.plot(t * 1000, v_o, color=PRIMARY, lw=1.8, label="电容电压 $v_o$")
    mask = (t >= 0.04) & (t <= 0.06)
    vmax, vmin = v_o[mask].max(), v_o[mask].min()
    tp = t[mask][np.argmax(v_o[mask])] * 1000
    ax_v.annotate("", xy=(tp + 1.2, vmax), xytext=(tp + 1.2, vmin),
                  arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax_v.text(1.5, 320, "$\\Delta V_o\\approx21$ V$_{pp}$", color=SECONDARY, fontsize=9, va="center", ha="left")
    ax_v.set_ylabel("输出电压 (V)")
    ax_v.set_ylim(275, 325)
    ax_v.legend(frameon=False, loc="lower right", fontsize=8, ncol=2)
    ax_v.set_title("电容只在峰值附近被充电，其余时间向负载放电", fontsize=10)
    ax_v.grid(True, ls="--")

    ax_i.plot(t * 1000, i_d, color=ORANGE, lw=1.3)
    ax_i.set_ylabel("二极管电流 (A)")
    ax_i.set_xlabel("时间 (ms)")
    ax_i.set_xlim(0, 60)
    ax_i.set_ylim(0, i_d.max() * 1.35)
    ax_i.text(60, i_d.max() * 1.12, "导通角很小 -> 电流呈窄脉冲：峰值大、谐波大、功率因数低",
              ha="right", fontsize=8.5, color=ORANGE)
    ax_i.grid(True, ls="--")
    return save(fig, "2.27", "cap-filter-ripple", output_dir)


def _scr_phase_control(output_dir: Path | None) -> Path:
    """可控整流：平均值随触发延迟角按余弦下降；三相六脉波约为单相的 1.5 倍。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    a = np.linspace(0, 180, 361)
    ax.plot(a, 0.90 * np.cos(np.deg2rad(a)), color=PRIMARY, lw=1.9, label="单相全控桥：$0.90V_{LL}\\cos\\alpha$")
    ax.plot(a, 1.35 * np.cos(np.deg2rad(a)), color=SECONDARY, lw=1.9, label="三相六脉波：$1.35V_{LL}\\cos\\alpha$")
    ax.axhline(0, color=GREY, lw=0.8)
    ax.axvspan(90, 180, color="#F2F2F2", lw=0)
    ax.text(135, 0.72, "α>90°：平均值为负\n（需负载能回馈，有源逆变）", ha="center", fontsize=8.5, color="#555555")
    for aa, c in ((0, PRIMARY), (60, ORANGE), (90, GREY)):
        ax.axvline(aa, color=c, ls=":", lw=1.0)
    ax.text(3, 1.58, "α=0°：最大", fontsize=8.5, color=PRIMARY, va="top")
    ax.text(60, -0.45, "α=60°：减半", fontsize=8.2, color=ORANGE, ha="center")
    ax.text(93, 0.36, "α=90°：平均为 0", fontsize=8.5, color="#555555")
    ax.set_xlim(0, 180)
    ax.set_ylim(-1.5, 1.65)
    ax.set_xlabel("触发延迟角 α (°)")
    ax.set_ylabel("$V_{dc}/V_{LL}$")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax.set_title("可控整流：延迟触发越晚，输出平均值越低（前提：电流连续）", fontsize=10)
    return save(fig, "2.27", "scr-phase-control", output_dir)


def _rect_220v_example(output_dir: Path | None) -> Path:
    """算一遍：220 V 市电全波整流的平均值 198 V 与电容滤波纹波 21 V。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    f, vm, io, cap = 50.0, 311.0, 1.0, 470e-6
    t = np.linspace(0, 0.06, 6000)
    v_rect = np.abs(vm * np.sin(2 * np.pi * f * t))
    ax1.plot(t * 1000, v_rect, color=PRIMARY, lw=1.6)
    ax1.axhline(vm, color=GREY, ls=":", lw=0.9)
    ax1.axhline(2 * vm / np.pi, color=SECONDARY, ls="--", lw=1.1)
    ax1.set_xlim(0, 60)
    ax1.set_ylim(0, 360)
    ax1.set_yticks([0, 198, 311])
    ax1.set_yticklabels(["0", "198 = $2V_m/\\pi$", "311 = $V_m$"])
    ax1.tick_params(axis="y", labelsize=8.5)
    ax1.set_xlabel("时间 (ms)")
    ax1.set_ylabel("电压 (V)")
    ax1.set_title("无滤波：全波整流的平均值 198 V", fontsize=10)
    ax1.grid(True, ls="--")

    _, v_o = _cap_filter(t, f, vm, io, cap)
    ax2.plot(t * 1000, v_o, color=ACCENT, lw=1.8)
    mask = (t >= 0.04) & (t <= 0.06)
    vmax, vmin = v_o[mask].max(), v_o[mask].min()
    tp = t[mask][np.argmax(v_o[mask])] * 1000
    ax2.annotate("", xy=(tp + 1.5, vmax), xytext=(tp + 1.5, vmin),
                 arrowprops=dict(arrowstyle="<->", color=SECONDARY, lw=1.1))
    ax2.text(30, 278, "$\\Delta V_o\\approx21$ V$_{pp}$（约 198 V 的 11%）",
             color=SECONDARY, fontsize=8.5, va="center", ha="center")
    ax2.set_xlim(0, 60)
    ax2.set_ylim(270, 330)
    ax2.set_xlabel("时间 (ms)")
    ax2.set_ylabel("电压 (V)")
    ax2.set_title("加 470 µF 电容：谷底约 290 V", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "2.27", "rect-220v-example", output_dir)


def _boost_example_waves(output_dir: Path | None) -> Path:
    """算一遍：12 V 升 24 V Boost（D=0.5、100 µH、100 kHz）的 v_L 与 i_L。"""
    vin, vo, io, fs, ind = 12.0, 24.0, 1.0, 100e3, 100e-6
    duty = 1 - vin / vo
    ts = 1 / fs * 1e6
    ripple = vin * duty / (ind * fs)
    i_avg = io / (1 - duty)
    t = np.linspace(0, 2 * ts, 2000)
    phase = np.mod(t, ts) / ts
    v_l = np.where(phase < duty, vin, vin - vo)
    i_l = np.where(phase < duty, i_avg - ripple / 2 + ripple * phase / duty,
                   i_avg + ripple / 2 - ripple * (phase - duty) / (1 - duty))

    fig, (ax_v, ax_i) = panel_grid(
        2, ncols=1, width=6.4, height=3.8, sharex=True, gridspec_kw={"height_ratios": [1.0, 1.15]}
    )
    ax_v.plot(t, v_l, color=PRIMARY, lw=1.8)
    ax_v.fill_between(t, 0, v_l, where=(v_l > 0), color=SECONDARY, alpha=0.15, lw=0)
    ax_v.fill_between(t, 0, v_l, where=(v_l < 0), color=PRIMARY, alpha=0.15, lw=0)
    ax_v.axhline(0, color=GREY, lw=0.8)
    ax_v.text(2.5, 15.5, "导通：$v_L=+V_{in}=+12$ V", ha="center", fontsize=8.5, color=SECONDARY)
    ax_v.text(7.5, -15.8, "关断：$v_L=V_{in}-V_o=-12$ V", ha="center", fontsize=8.5, color=PRIMARY)
    ax_v.set_ylim(-18, 18)
    ax_v.set_xlim(0, 14)
    ax_v.set_ylabel("$v_L$ (V)")
    ax_v.set_title("Boost：正负伏秒面积相等，得 $D=0.5$、$V_o=2V_{in}$", fontsize=10)
    ax_v.grid(True, ls="--")

    ax_i.plot(t, i_l, color=ACCENT, lw=1.8)
    ax_i.axhline(i_avg, color=GREY, ls=":", lw=1.0)
    ax_i.axhline(i_avg + ripple / 2, color=SECONDARY, ls="--", lw=0.9)
    ax_i.axhline(i_avg - ripple / 2, color=PRIMARY, ls="--", lw=0.9)
    ax_i.text(10.3, i_avg + 0.05, "$\\overline{i_L}=I_o/(1-D)=2$ A", fontsize=8.5, va="center", color="#555555")
    ax_i.text(10.3, i_avg + ripple / 2 + 0.06, "峰值 2.30 A", fontsize=8.5, va="center", color=SECONDARY)
    ax_i.text(10.3, i_avg - ripple / 2 - 0.07, "谷值 1.70 A>0", fontsize=8.5, va="center", color=PRIMARY)
    ax_i.annotate("", xy=(1.2, i_avg + ripple / 2), xytext=(1.2, i_avg - ripple / 2),
                  arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.1))
    ax_i.text(1.5, 1.55, "$\\Delta I_L=0.60$ A$_{pp}$", fontsize=8.5, va="center", color=ACCENT)
    ax_i.set_xlim(0, 14)
    ax_i.set_ylim(1.4, 2.6)
    ax_i.set_xlabel("时间 (µs)，一个开关周期 10 µs")
    ax_i.set_ylabel("$i_L$ (A)")
    ax_i.grid(True, ls="--")
    return save(fig, "2.27", "boost-example-waves", output_dir)


def _buck_ripple_curve(output_dir: Path | None) -> Path:
    """Buck 电感纹波随占空比变化（Vin=24 V、fs=200 kHz），标出算例工作点。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    d = np.linspace(0.02, 0.98, 400)
    for ind, c, ls, lab in ((33e-6, PRIMARY, "-", "$L$=33 µH（算例）"), (66e-6, SECONDARY, "--", "$L$=66 µH（加倍）")):
        ax.plot(d, 24 * d * (1 - d) / (ind * 200e3), color=c, ls=ls, lw=1.8, label=lab)
    ax.plot([5 / 24], [0.6], "o", color=PRIMARY, ms=5)
    ax.annotate("算例工作点：D=0.208、ΔI=0.6 A", xy=(5 / 24, 0.6), xytext=(0.03, 1.14), fontsize=8.5,
                color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.axvline(0.5, color=GREY, ls=":", lw=1.0)
    ax.text(0.5, 1.0, "D=0.5：纹波最大", ha="center", fontsize=8.5, color="#555555")
    ax.set_xlabel("占空比 D")
    ax.set_ylabel("电感电流纹波 $\\Delta I_L$ (A)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.3)
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.set_title("纹波正比于 D(1-D)/(L f_s)：D=0.5 最大，加电感或提频都减半", fontsize=10)
    return save(fig, "2.27", "buck-ripple-curve", output_dir)


def _buckboost_state(d, y0: float, on: bool):
    """在给定纵坐标画一个反相 Buck-Boost 电路；on=True 为开关导通状态。"""
    act = OKABE_ITO["bluish_green"]
    d += elm.Label().at((2.9, y0 + 4.3)).label(
        "开关导通：输入经 L 储能，D1 截止，负载由 C 供电" if on
        else "开关关断：L 电流经 D1 送到输出，输出为负压"
    )
    d += elm.SourceV().at((0, y0)).up().label("$V_{in}$")
    d += elm.Switch(action="close" if on else "open").at((0, y0 + 3)).right().length(2.2).label("Q1").color(
        act if on else OKABE_ITO["grey"]
    )
    d += elm.Line().at((2.2, y0 + 3)).right().to((3, y0 + 3))
    d += elm.Dot().at((3, y0 + 3))
    d += elm.Inductor().at((3, y0 + 3)).down().to((3, y0)).label("L").color(act)
    d += elm.Dot().at((3, y0))
    d += elm.Diode().at((5, y0 + 3)).to((3, y0 + 3)).label("D1", loc="bottom").color(
        OKABE_ITO["grey"] if on else act
    )
    d += elm.Dot().at((5, y0 + 3))
    d += elm.Capacitor().at((5, y0 + 3)).down().to((5, y0)).label("C")
    d += elm.Ground().at((5, y0))
    d += elm.Line().at((0, y0)).right().to((5, y0))
    d += elm.Arrow().at((5, y0 + 3)).right().length(0.9).label("$V_o<0$")


def _buckboost_states(output_dir: Path | None) -> Path:
    """反相 Buck-Boost 的两个开关状态：输出极性与输入相反。"""
    d = schemdraw.Drawing()
    d.config(fontsize=11, font=FONT_FAMILY)
    _buckboost_state(d, 6.0, on=True)
    _buckboost_state(d, 0.0, on=False)
    return save_schemdraw(d, "2.27", "buckboost-two-states", output_dir)


def _topology_gain(output_dir: Path | None) -> Path:
    """三种非隔离拓扑的电压比随占空比变化。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    d = np.linspace(0.0, 0.9, 400)
    ax.plot(d, d, color=PRIMARY, lw=1.9, label="Buck：$V_o/V_{in}=D$")
    ax.plot(d, 1 / (1 - d), color=SECONDARY, lw=1.9, label="Boost：$1/(1-D)$")
    ax.plot(d, d / (1 - d), color=ACCENT, lw=1.9, ls="--", label="反相 Buck-Boost：$|V_o|/V_{in}=D/(1-D)$")
    ax.axhline(1.0, color=GREY, ls=":", lw=1.0)
    ax.text(0.72, 1.1, "电压比为 1\n（不升不降）", fontsize=8.5, color="#555555")
    ax.axvline(0.5, color=GREY, ls=":", lw=1.0)
    for y, txt, dx, dy, ha, c in (
        (0.5, "Buck 0.5", 8, -16, "left", PRIMARY),
        (2.0, "Boost 2", -8, 12, "right", SECONDARY),
        (1.0, "Buck-Boost 1", 8, -9, "left", ACCENT),
    ):
        ax.plot([0.5], [y], "o", color=c, ms=5)
        ax.annotate(txt, xy=(0.5, y), xytext=(dx, dy), textcoords="offset points", fontsize=8.5,
                    color=c, ha=ha)
    ax.set_xlim(0, 0.9)
    ax.set_ylim(0, 5)
    ax.set_xlabel("占空比 D")
    ax.set_ylabel("电压比 $|V_o|/V_{in}$")
    ax.grid(True, ls="--")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax.set_title("同一个占空比：Buck 恒小于 1，Boost 恒大于 1，Buck-Boost 可升可降", fontsize=10)
    return save(fig, "2.27", "topology-gain", output_dir)


def _ccm_dcm_waves(output_dir: Path | None) -> Path:
    """CCM、临界、DCM 三种模式的 v_L 与 i_L（Buck 算例：24->5 V、33 µH、200 kHz）。"""
    fig, axes = panel_grid(6, ncols=3, width=2.9, height=2.2)
    vin, vo, fs, ind = 24.0, 5.0, 200e3, 33e-6
    ts = 1 / fs * 1e6
    t = np.linspace(0, 2 * ts, 1400)
    phase = np.mod(t, ts) / ts

    cases = [
        ("CCM：$I_o$=2 A，$i_L$ 全程 >0", 0.2083, 1.7, 2.3, 0.2083),
        ("临界：$I_o$=0.30 A，谷值恰好为 0", 0.2083, 0.0, 0.6, 0.2083),
        ("DCM：$I_o$=0.15 A，多出零电流区间", 0.1474, 0.0, 0.424, 0.7074),
    ]
    for k, (title, duty, i_min, i_max, end) in enumerate(cases):
        fall = max(end - duty, 1e-9)
        v_l = np.where(phase < duty, vin - vo, np.where(phase < end, -vo, 0.0))
        i_l = np.where(
            phase < duty,
            i_min + (i_max - i_min) * phase / duty,
            np.where(phase < end, i_max * (1 - (phase - duty) / fall), 0.0),
        )
        ax_v, ax_i = axes[k], axes[k + 3]
        ax_v.plot(t, v_l, color=PRIMARY, lw=1.6)
        ax_v.fill_between(t, 0, v_l, where=(v_l > 0), color=SECONDARY, alpha=0.15, lw=0)
        ax_v.fill_between(t, 0, v_l, where=(v_l < 0), color=PRIMARY, alpha=0.15, lw=0)
        ax_v.axhline(0, color=GREY, lw=0.8)
        ax_v.set_title(title, fontsize=9)
        ax_v.set_ylim(-10, 24)
        ax_i.plot(t, i_l, color=ACCENT, lw=1.7)
        ax_i.axhline(0, color=GREY, lw=0.8)
        ax_i.set_xlim(0, 2 * ts)
        if k == 0:
            ax_v.set_ylabel("$v_L$ (V)")
            ax_i.set_ylabel("$i_L$ (A)")
        if k == 2:
            ax_v.axvspan(ts * end, ts, color="#F2F2F2", lw=0)
            ax_v.text(ts * (end + 1) / 2, 7, "$v_L$=0", ha="center", fontsize=7.5, color="#555555")
            ax_i.axvspan(ts * end, ts, color="#F2F2F2", lw=0)
            ax_i.text(ts * (end + 1) / 2, 0.12, "$i_L$=0", ha="center", fontsize=7.5, color="#555555")
            ax_i.set_ylim(-0.03, 0.5)
        elif k == 1:
            ax_i.set_ylim(-0.03, 0.7)
        else:
            ax_i.set_ylim(1.4, 2.6)
        for ax in (ax_v, ax_i):
            ax.set_xlabel("时间 (µs)，$T_s$=5 µs")
            ax.grid(True, ls="--")
    return save(fig, "2.27", "ccm-dcm-waves", output_dir)


def _output_ripple_esr(output_dir: Path | None) -> Path:
    """输出纹波来源：Buck 三角波电流叠加 ESR，对比 Boost 脉冲电流造成的更大纹波。"""
    fig, axes = panel_grid(4, ncols=2, width=3.6, height=2.3)

    # Buck：Io=2 A、ΔI=0.6 A、C=47 µF、ESR=20 mΩ、fs=200 kHz
    ts_b = 5e-6
    t_b = np.linspace(0, 2 * ts_b, 1600)
    ph_b = np.mod(t_b, ts_b) / ts_b
    duty_b = 5 / 24
    i_cb = np.where(ph_b < duty_b, -0.3 + 0.6 * ph_b / duty_b, 0.3 - 0.6 * (ph_b - duty_b) / (1 - duty_b))
    v_cb = np.cumsum(i_cb) * (t_b[1] - t_b[0]) / 47e-6
    v_cb -= (v_cb.max() + v_cb.min()) / 2
    v_esr_b = i_cb * 0.02
    v_tot_b = v_cb + v_esr_b

    # Boost：Io=1 A、D=0.5、C=47 µF、ESR=20 mΩ、fs=100 kHz（i_L 纹波略）
    ts_o = 10e-6
    t_o = np.linspace(0, 2 * ts_o, 1600)
    ph_o = np.mod(t_o, ts_o) / ts_o
    i_co = np.where(ph_o < 0.5, -1.0, 1.0)
    v_co = np.cumsum(i_co) * (t_o[1] - t_o[0]) / 47e-6
    v_co -= (v_co.max() + v_co.min()) / 2
    v_esr_o = i_co * 0.02
    v_tot_o = v_co + v_esr_o

    axes[0].plot(t_b * 1e6, i_cb, color=PRIMARY, lw=1.6)
    axes[0].axhline(0, color=GREY, lw=0.8)
    axes[0].set_title("Buck：电容电流是三角波（+/-0.3 A）", fontsize=9)
    axes[0].set_ylabel("$i_C$ (A)")
    axes[0].set_ylim(-0.45, 0.45)

    axes[1].plot(t_o * 1e6, i_co, color=SECONDARY, lw=1.6)
    axes[1].axhline(0, color=GREY, lw=0.8)
    axes[1].set_title("Boost：电容电流是脉冲方波（+/-1 A）", fontsize=9)
    axes[1].set_ylabel("$i_C$ (A)")
    axes[1].set_ylim(-1.4, 1.4)

    axes[2].plot(t_b * 1e6, v_cb * 1e3, color=PRIMARY, lw=1.4, label="电容 $\\Delta I_L/(8fC)$ 约 8 mV")
    axes[2].plot(t_b * 1e6, v_esr_b * 1e3, color=ORANGE, lw=1.4, ls="--", label="ESR：$\\Delta i_C R_{ESR}$ 约 12 mV")
    axes[2].plot(t_b * 1e6, v_tot_b * 1e3, color=ACCENT, lw=1.8, label="合成约 20 mV$_{pp}$")
    axes[2].set_title("Buck 输出纹波（算例，单位 mV）", fontsize=9)
    axes[2].set_ylabel("$v_o$ 纹波 (mV)")
    axes[2].set_ylim(-14, 34)
    axes[2].legend(frameon=False, fontsize=7, loc="upper left", ncol=1)

    axes[3].plot(t_o * 1e6, v_co * 1e3, color=SECONDARY, lw=1.4, label="电容 $I_oD/(fC)$ 约 106 mV")
    axes[3].plot(t_o * 1e6, v_esr_o * 1e3, color=ORANGE, lw=1.4, ls="--", label="ESR 约 20 mV")
    axes[3].plot(t_o * 1e6, v_tot_o * 1e3, color=ACCENT, lw=1.8, label="合成约 126 mV$_{pp}$")
    axes[3].set_title("Boost 输出纹波（同容量电容，单位 mV）", fontsize=9)
    axes[3].set_ylabel("$v_o$ 纹波 (mV)")
    axes[3].set_ylim(-85, 185)
    axes[3].legend(frameon=False, fontsize=7, loc="upper left", ncol=1)

    for ax in axes:
        ax.grid(True, ls="--")
        ax.set_xlabel("时间 (µs)")
    return save(fig, "2.27", "output-ripple-esr", output_dir)


def _isolated_topologies(output_dir: Path | None) -> Path:
    """五种隔离拓扑并排：开关结构、磁件角色与副边整流的差异。"""
    from matplotlib.patches import Arc, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=11.0, height=6.2)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(-0.45, 6.05)
    ax.axis("off")

    def box(x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=8.0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor=fc, edgecolor=color, lw=1.0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    def coil_h(x0, x1, y, color=PRIMARY, humps=3, dashed=False):
        w = (x1 - x0) / humps
        for k in range(humps):
            ax.add_patch(Arc((x0 + (k + 0.5) * w, y), w, 0.30, theta1=0, theta2=180,
                             color=color, lw=1.3, ls="--" if dashed else "-"))

    rows = [
        ("反激 Flyback", 5.25, "single", "耦合电感（同名端相反）", "1 只二极管 + C\n（导通时截止）",
         "储能式：导通时原边储能、副边截止；\n关断时能量转到副边。器件最少，中小功率。"),
        ("正激 Forward", 4.10, "reset", "变压器（直接传能）", "2 只二极管 + L + C",
         "直接传能：导通时同时向副边送能量。\n每周期必须磁复位，否则磁通累积饱和。"),
        ("推挽 Push-pull", 2.95, "two", "变压器（中心抽头）", "全波整流 + L + C",
         "两管交替、磁通双向，适合较低母线电压；\n要防两管磁通不平衡。"),
        ("半桥 Half-bridge", 1.80, "two", "变压器（双极性激励）", "全波整流 + L + C",
         "两管交替激励，磁件利用率高于单管正激；\n要防桥臂直通与偏磁。"),
        ("全桥 Full-bridge", 0.65, "four", "变压器（双极性激励）", "全波整流 + L + C",
         "四管双极性激励，功率最高，可移相软开关；\n驱动与控制最复杂。"),
    ]

    for name, yc, kind, mag, sec, note in rows:
        ax.text(0.05, yc + 0.58, name, fontsize=9.2, fontweight="bold", color="#222222")
        ax.text(0.32, yc, "$V_{in}$", ha="center", va="center", fontsize=8.5, color=PRIMARY)
        ax.plot([0.52, 1.05], [yc, yc], color="#333333", lw=1.1)
        if kind == "single":
            box(1.05, yc - 0.25, 0.8, 0.5, "S1", ORANGE, "#FFF4E0", 8.2)
            ax.plot([1.85, 3.0], [yc, yc], color="#333333", lw=1.1)
        elif kind == "reset":
            box(1.05, yc - 0.25, 0.8, 0.5, "S1", ORANGE, "#FFF4E0", 8.2)
            ax.plot([1.85, 3.0], [yc, yc], color="#333333", lw=1.1)
            coil_h(3.0, 3.9, yc + 0.44, color=SKY, humps=3, dashed=True)
            ax.plot([3.0, 3.0], [yc, yc + 0.44], color=SKY, lw=0.9, ls="--")
            ax.plot([3.9, 3.9], [yc, yc + 0.44], color=SKY, lw=0.9, ls="--")
            ax.text(3.45, yc + 0.62, "Nr 复位", ha="center", fontsize=7.0, color=SKY)
        elif kind == "two":
            box(1.05, yc + 0.02, 0.8, 0.40, "S1", ORANGE, "#FFF4E0", 7.8)
            box(1.05, yc - 0.42, 0.8, 0.40, "S2", ORANGE, "#FFF4E0", 7.8)
            ax.plot([1.85, 2.08], [yc + 0.22, yc + 0.22], color="#333333", lw=1.0)
            ax.plot([1.85, 2.08], [yc - 0.22, yc - 0.22], color="#333333", lw=1.0)
            ax.plot([2.08, 2.08], [yc - 0.22, yc + 0.22], color="#333333", lw=1.0)
            ax.plot([2.08, 3.0], [yc, yc], color="#333333", lw=1.1)
        else:
            box(1.05, yc + 0.02, 0.70, 0.40, "S1", ORANGE, "#FFF4E0", 7.8)
            box(1.05, yc - 0.42, 0.70, 0.40, "S2", ORANGE, "#FFF4E0", 7.8)
            box(1.90, yc + 0.02, 0.70, 0.40, "S3", ORANGE, "#FFF4E0", 7.8)
            box(1.90, yc - 0.42, 0.70, 0.40, "S4", ORANGE, "#FFF4E0", 7.8)
            ax.plot([1.75, 1.90], [yc + 0.22, yc + 0.22], color="#333333", lw=1.0)
            ax.plot([1.75, 1.90], [yc - 0.22, yc - 0.22], color="#333333", lw=1.0)
            ax.plot([2.60, 2.85], [yc, yc], color="#333333", lw=1.1)
        coil_h(3.0, 3.9, yc, color=PRIMARY, humps=3)
        ax.plot([4.02, 4.02], [yc - 0.20, yc + 0.20], color="#333333", lw=1.3)
        ax.plot([4.14, 4.14], [yc - 0.20, yc + 0.20], color="#333333", lw=1.3)
        coil_h(4.26, 5.16, yc, color=PRIMARY, humps=3)
        ax.plot([5.16, 5.40], [yc, yc], color="#333333", lw=1.1)
        ax.text(4.08, yc - 0.36, mag, ha="center", fontsize=7.2, color="#555555")
        box(5.40, yc - 0.28, 1.95, 0.56, sec, ACCENT, "#E8F5EE", 7.6)
        ax.annotate("", xy=(7.62, yc), xytext=(7.35, yc), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1))
        ax.text(7.68, yc, "$V_o$", fontsize=8.5, va="center", color=ACCENT)
        ax.text(8.20, yc, note, fontsize=7.8, va="center", ha="left", color="#333333", linespacing=1.5)

    ax.text(0.05, -0.22, "功率能力与磁件利用率（典型趋势）：反激 -> 正激 -> 推挽 -> 半桥 -> 全桥；不存在脱离器件与散热条件的绝对分界。",
            fontsize=8.2, color="#555555")
    return save(fig, "2.27", "isolated-topologies", output_dir)


def _flyback_forward_waves(output_dir: Path | None) -> Path:
    """反激与正激的能量传递时序：反激先存后放，正激导通时同时传能并每周期磁复位。"""
    fig, axes = panel_grid(6, ncols=2, width=3.4, height=1.85)
    ts = 10.0
    t = np.linspace(0, 2 * ts, 2000)
    ph = np.mod(t, ts) / ts

    # 反激（DCM，便于看清先存后放）
    ip_fb = np.where(ph < 0.5, 4.0 * ph, 0.0)
    is_fb = np.where(ph < 0.5, 0.0, 3.0 * (1 - (ph - 0.5) / 0.5))
    b_fb = np.where(ph < 0.5, ph / 0.5, 1 - (ph - 0.5) / 0.5)
    # 正激：导通时原边同时承担励磁与负载分量；副边只在导通期间出电流
    ip_fw = np.where(ph < 0.5, 0.6 + 1.4 * ph / 0.5, 0.0)
    is_fw = np.where(ph < 0.5, 2.0, 0.0)
    b_fw = np.where(ph < 0.5, ph / 0.5, 1 - (ph - 0.5) / 0.5)

    data = [
        (axes[0], t, ip_fb, "反激 Flyback：先存后放", "$i_p$ (A)", 0, 4.4, "导通：原边储能\n（副边截止）"),
        (axes[1], t, ip_fw, "正激 Forward：同时传能 + 磁复位", "$i_p$ (A)", 0, 2.6, "导通：原边 -> 副边\n同时传能"),
        (axes[2], t, is_fb, "", "$i_s$ (A)", 0, 3.4, "关断：能量转到副边"),
        (axes[3], t, is_fw, "", "$i_s$ (A)", 0, 2.6, "关断：副边无电流"),
        (axes[4], t, b_fb, "", "磁通密度 $B$", 0, 1.25, "导通升、关断降回 0"),
        (axes[5], t, b_fw, "", "磁通密度 $B$", 0, 1.25, "关断：复位绕组\n把 $B$ 拉回 0"),
    ]
    for ax, x, y, title, ylab, y0, y1, note in data:
        ax.plot(x, y, color=PRIMARY if title else ACCENT, lw=1.7)
        ax.axvline(5.0, color=GREY, ls="--", lw=0.8)
        ax.axvline(15.0, color=GREY, ls="--", lw=0.8)
        ax.set_xlim(0, 20)
        ax.set_ylim(y0, y1)
        ax.set_ylabel(ylab, fontsize=8.5)
        ax.set_xlabel("时间 (µs)", fontsize=8.5)
        ax.grid(True, ls="--")
        ax.tick_params(labelsize=8)
        if title:
            ax.set_title(title, fontsize=9.5)
        ax.text(0.4, y1 * 0.93, note, ha="left", va="top", fontsize=7.2, color="#555555")
    return save(fig, "2.27", "flyback-forward-waves", output_dir)


def _bh_hysteresis(output_dir: Path | None) -> Path:
    """磁芯 B-H 回线、工作点 ΔB 与正激磁复位。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.4)
    h = np.linspace(-2.2, 2.2, 500)
    bs, a, hc = 1.0, 1.2, 0.45
    up = bs * np.tanh(a * (h - hc))
    dn = bs * np.tanh(a * (h + hc))
    ax1.plot(h, up, color=PRIMARY, lw=1.8)
    ax1.plot(h, dn, color=PRIMARY, lw=1.8)
    ax1.axhline(bs, color=SECONDARY, ls="--", lw=1.0)
    ax1.axhline(-bs, color=SECONDARY, ls="--", lw=1.0)
    ax1.text(2.15, bs + 0.06, "饱和 $B_{sat}$", ha="right", fontsize=8.5, color=SECONDARY)
    ax1.plot(h, 0.42 * h, color=GREEN, ls=":", lw=1.8, label="开气隙：斜率变缓")
    hw = np.linspace(0.8, 1.8, 60)
    ax1.plot(hw, bs * np.tanh(a * (hw - hc)), color=ORANGE, lw=3.2, label="工作范围 $\\Delta B$")
    ax1.plot([1.8, 1.8], [bs * np.tanh(a * (0.8 - hc)), bs * np.tanh(a * (1.8 - hc))],
             color=GREY, ls=":", lw=0.9)
    ax1.text(1.86, 0.62, "$\\Delta B$", fontsize=9, color=ORANGE)
    ax1.text(-2.25, 1.18, "工作点只在 $\\Delta B$ 内摆动，\n$B_{pk}$ 离 $B_{sat}$ 要留裕量", fontsize=7.6, color="#555555", va="top")
    ax1.set_xlim(-2.3, 2.3)
    ax1.set_ylim(-1.55, 1.35)
    ax1.set_xlabel("磁场强度 H（相对值）")
    ax1.set_ylabel("磁通密度 B（相对值）")
    ax1.grid(True, ls="--")
    ax1.legend(frameon=False, fontsize=7.4, loc="lower center", ncol=2)
    ax1.set_title("B-H 回线：开气隙后回线变斜，能存更多能量", fontsize=9.5)

    cyc = np.linspace(0, 4, 800)
    ph = np.mod(cyc, 1.0)
    b_reset = np.where(ph < 0.5, ph / 0.5, 1 - (ph - 0.5) / 0.5)
    ax2.plot(cyc, b_reset, color=GREEN, lw=1.8, label="有磁复位：每周期回到 0")
    ax2.plot(cyc, 0.55 * cyc, color=SECONDARY, ls="--", lw=1.8, label="不复位：逐周期累积")
    ax2.axhline(2.2, color=GREY, ls=":", lw=1.0)
    ax2.text(3.95, 2.32, "饱和", fontsize=8.5, color="#555555", ha="right")
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 3.2)
    ax2.set_xlabel("时间（以周期 $T_s$ 为单位）")
    ax2.set_ylabel("磁通密度 B（归一化）")
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.8, loc="upper left")
    ax2.set_title("正激必须磁复位，否则磁通累积到饱和", fontsize=9.5)
    return save(fig, "2.27", "bh-hysteresis", output_dir)


def _loss_thermal_chain(output_dir: Path | None) -> Path:
    """从损耗到结温：结->壳->散热器->环境的热阻链与示例温度。"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=8.6, height=3.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ploss, r_jc, r_cs, r_sa, ta = 0.8, 2.0, 1.0, 20.0, 40.0
    ts = ta + ploss * r_sa
    tc = ts + ploss * r_cs
    tj = tc + ploss * r_jc
    nodes = [("结 $T_j$", 1.2, tj), ("壳 $T_c$", 3.4, tc), ("散热器 $T_s$", 5.6, ts), ("环境 $T_a$", 8.4, ta)]
    for label, x, temp in nodes:
        ax.add_patch(FancyBboxPatch((x - 0.7, 2.2), 1.4, 0.9, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor="#EAF2F8", edgecolor=PRIMARY, lw=1.1))
        ax.text(x, 2.65, label, ha="center", va="center", fontsize=10, color="#222222")
        ax.text(x, 1.72, "%.1f °C" % temp, ha="center", va="center", fontsize=9.5, color=SECONDARY)
    for x0, x1, r, name in ((1.9, 2.7, r_jc, "$R_{\\theta JC}$"), (4.1, 4.9, r_cs, "$R_{\\theta CS}$"),
                            (6.3, 7.7, r_sa, "$R_{\\theta SA}$")):
        ax.plot([x0, x1], [2.65, 2.65], color="#333333", lw=1.2)
        ax.text((x0 + x1) / 2, 3.42, name, ha="center", fontsize=9.5, color=PRIMARY)
        ax.text((x0 + x1) / 2, 3.12, "%g °C/W" % r, ha="center", fontsize=8, color="#555555")
    ax.annotate("", xy=(8.0, 0.95), xytext=(1.0, 0.95),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.6))
    ax.text(4.5, 0.55, "热流 $P_{loss}$ = 0.8 W（示例：二极管主导的异步 Buck）", ha="center", fontsize=9, color=ORANGE)
    ax.set_title("$T_j = T_a + P_{loss}(R_{\\theta JC}+R_{\\theta CS}+R_{\\theta SA})$"
                 " = 40 + 0.8×(2+1+20) = 58.4 °C", fontsize=10)
    return save(fig, "2.27", "loss-thermal-chain", output_dir)


def _closed_loop_block(output_dir: Path | None) -> Path:
    """闭环稳压框图：采样输出电压、与基准比较、经补偿器改占空比。"""
    from matplotlib.patches import Circle, FancyBboxPatch

    fig, (ax,) = panel_grid(1, width=9.4, height=2.9)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 3.4)
    ax.axis("off")

    def blk(x, y, w, h, text, color=PRIMARY, fc="#EAF2F8", fs=8.6):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor=fc, edgecolor=color, lw=1.1))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#222222")

    def arr(x0, y0, x1, y1, text=None, dy=0.22):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.3))
        if text:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, text, ha="center", fontsize=7.8, color="#333333")

    ax.add_patch(Circle((1.35, 1.9), 0.22, facecolor="#FFFFFF", edgecolor="#333333", lw=1.2))
    ax.text(1.35, 1.9, "Σ", ha="center", va="center", fontsize=11)
    ax.text(0.35, 1.9, "$V_{ref}$", fontsize=10, va="center", color=PRIMARY)
    arr(0.75, 1.9, 1.13, 1.9)
    ax.text(0.92, 2.12, "+", fontsize=11)
    blk(2.15, 1.5, 1.8, 0.8, "误差放大 +\n补偿网络")
    arr(1.57, 1.9, 2.15, 1.9, text="误差")
    blk(4.65, 1.5, 1.5, 0.8, "PWM 调制\n+ 驱动", SKY, "#F2F8FC")
    arr(3.95, 1.9, 4.65, 1.9, text="控制电压")
    blk(6.85, 1.5, 1.8, 0.8, "功率级\n开关 + L + C", ACCENT, "#E8F5EE")
    arr(6.15, 1.9, 6.85, 1.9, text="占空比")
    arr(8.65, 1.9, 9.15, 1.9)
    ax.text(9.28, 1.9, "$V_o$", fontsize=11, va="center", color=ACCENT)
    blk(5.8, 0.25, 2.3, 0.7, "输出采样 / 电流采样", ORANGE, "#FFF4E0", 8.4)
    ax.plot([8.95, 8.95], [1.9, 0.6], color="#333333", lw=1.1)
    ax.annotate("", xy=(8.1, 0.6), xytext=(8.95, 0.6), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.3))
    ax.plot([5.8, 1.35], [0.6, 0.6], color="#333333", lw=1.1)
    ax.annotate("", xy=(1.35, 1.68), xytext=(1.35, 0.6), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.3))
    ax.text(1.47, 1.2, "-", fontsize=11)
    ax.text(2.1, 0.3, "反馈：偏差送回误差放大器", fontsize=8.0, color="#555555")
    ax.set_title("闭环稳压：把输出看回来，用偏差修正占空比", fontsize=10.5)
    return save(fig, "2.27", "closed-loop-block", output_dir)


def _gvd_bode(output_dir: Path | None) -> Path:
    """Buck 的 G_vd(s) 幅相曲线（LC 双极点 + ESR 零点），对比 Boost 的右半平面零点。"""
    fig, (axm, axp) = panel_grid(
        2, ncols=1, width=7.2, height=5.0, sharex=True, gridspec_kw={"height_ratios": [1.0, 1.0]}
    )
    f = np.logspace(1, 6, 1500)
    s = 1j * 2 * np.pi * f
    lb, cb, rb, esr = 33e-6, 47e-6, 2.5, 0.02
    gb = 24 * (1 + s * esr * cb) / (1 + s * lb / rb + s**2 * lb * cb)
    lbo, cbo, rbo, d = 100e-6, 100e-6, 24.0, 0.5
    dp = 1 - d
    gbo = (12 / dp**2) * (1 - s * lbo / (rbo * dp**2)) / (
        1 + s * lbo / (rbo * dp**2) + s**2 * lbo * cbo / dp**2
    )
    axm.semilogx(f, 20 * np.log10(np.abs(gb)), color=PRIMARY, lw=1.8,
                 label="Buck 24 V -> 5 V（33 µH / 47 µF）")
    axm.semilogx(f, 20 * np.log10(np.abs(gbo)), color=SECONDARY, lw=1.8, ls="--",
                 label="Boost 12 V -> 24 V（100 µH / 100 µF）")
    axp.semilogx(f, np.degrees(np.unwrap(np.angle(gb))), color=PRIMARY, lw=1.8)
    axp.semilogx(f, np.degrees(np.unwrap(np.angle(gbo))), color=SECONDARY, lw=1.8, ls="--")
    for fx, lab, y, ha, c in ((796, "Boost $f_0$", 64, "right", SECONDARY), (4040, "Buck $f_0$", 64, "left", PRIMARY),
                              (9550, "RHP 零点", 46, "center", SECONDARY), (169000, "ESR 零点", 64, "right", PRIMARY)):
        for ax in (axm, axp):
            ax.axvline(fx, color=c, ls=":", lw=1.0)
        axm.text(fx, y, lab, ha=ha, va="top", fontsize=8, color=c)
    axm.set_ylim(-50, 70)
    axp.set_ylim(-300, 40)
    axp.set_yticks([-270, -180, -90, 0])
    axp.axhline(-180, color=GREY, ls="--", lw=0.8)
    axm.axhline(0, color=GREY, lw=0.8)
    axm.set_ylabel("幅值 (dB)")
    axp.set_ylabel("相位 (°)")
    axp.set_xlabel("频率 (Hz)")
    axm.set_xlim(10, 1e6)
    axm.set_title("CCM Buck 的 $G_{vd}(s)$：LC 双极点（-40 dB/dec）+ ESR 零点", fontsize=10)
    axm.legend(frameon=False, fontsize=8, loc="lower left")
    axm.grid(True, which="both", ls="--")
    axp.grid(True, which="both", ls="--")
    axm.text(12, 51, "直流增益 27.6 dB（Buck）/ 33.6 dB（Boost）", fontsize=8, color="#555555", va="top")
    axm.annotate("Buck：双极点后 -40 dB/dec，\nESR 零点后斜率变缓", xy=(1.69e5, -30), xytext=(2.2e4, 28),
                 fontsize=8, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axp.annotate("Buck：双极点把相位拉到 -180°，\nESR 零点让它回升 +90°", xy=(1.69e5, -95), xytext=(2.2e3, -62),
                 fontsize=8, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    axp.annotate("Boost 右半平面零点：相位再掉 90°\n（幅度反而上升），限制可用带宽", xy=(9550, -228), xytext=(22, -285),
                 fontsize=8, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    return save(fig, "2.27", "gvd-bode", output_dir)


def _buck_design_timing(output_dir: Path | None) -> Path:
    """数值例题的开关时序：Ts=5 µs、Ton=1.042 µs 下的驱动、v_L 与 i_L。"""
    from primitives import timing

    fig, (ax,) = panel_grid(1, width=7.4, height=3.4)
    ts, duty = 5.0, 5 / 24
    ton = duty * ts
    levels = [(0, ton, 1), (ton, ts, 0), (ts, ts + ton, 1), (ts + ton, 2 * ts, 0)]

    def vl(t):
        return np.where(np.mod(t, ts) < ton, 24 - 5.0, -5.0)

    def il(t):
        ph = np.mod(t, ts)
        return np.where(ph < ton, 1.7 + 0.6 * ph / ton, 2.3 - 0.6 * (ph - ton) / (ts - ton))

    rows = [
        {"name": "Q1 驱动", "kind": "levels", "levels": levels, "color": PRIMARY},
        {"name": "$v_L$", "kind": "analog", "fn": vl, "ylim": (-5, 19), "color": SECONDARY},
        {"name": "$i_L$", "kind": "analog", "fn": il, "ylim": (1.4, 2.6), "color": ACCENT, "xlabel": "时间 (µs)"},
    ]
    phases = [(0, ton, "Ton"), (ton, ts, "(1-D)Ts"), (ts, ts + ton, "Ton"), (ts + ton, 2 * ts, "(1-D)Ts")]
    timing(ax, rows, t_max=2 * ts, phases=phases, marks=[(ts, "Ts=5 µs")])
    ax.text(9.85, -0.60, "+19 V", ha="right", fontsize=7.5, color=SECONDARY)
    ax.text(9.85, -1.24, "-5 V", ha="right", fontsize=7.5, color=SECONDARY)
    ax.text(9.85, -1.56, "2.3 A", ha="right", fontsize=7.5, color=ACCENT)
    ax.text(9.85, -2.54, "1.7 A", ha="right", fontsize=7.5, color=ACCENT)
    ax.set_title("占空比 D=V_o/V_in=0.2083：5 µs 一周期里只导通 1.042 µs", fontsize=10)
    return save(fig, "2.27", "buck-design-timing", output_dir)


def _buck_inductor_check(output_dir: Path | None) -> Path:
    """电感校核：i_L 在 1.70~2.30 A 之间摆动；负载低于 0.30 A 才进入 DCM。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.3, height=3.3)
    ts, duty = 5.0, 5 / 24
    ton = duty * ts
    t = np.linspace(0, 2 * ts, 1600)
    ph = np.mod(t, ts)
    il = np.where(ph < ton, 1.7 + 0.6 * ph / ton, 2.3 - 0.6 * (ph - ton) / (ts - ton))
    ax1.plot(t, il, color=ACCENT, lw=1.9)
    for y, lab, c, dy in ((2.3, "$I_{L,max}$=2.30 A", SECONDARY, 0.05), (2.0, "$I_o$=2 A", "#555555", 0.05),
                          (1.7, "$I_{L,min}$=1.70 A", PRIMARY, -0.06)):
        ax1.axhline(y, color=c, ls=":", lw=1.0)
        ax1.text(10.2, y + dy, lab, fontsize=8.0, va="center", color=c)
    ax1.set_xlim(0, 14.5)
    ax1.set_ylim(1.4, 2.6)
    ax1.set_xlabel("时间 (µs)")
    ax1.set_ylabel("$i_L$ (A)")
    ax1.set_title("纹波 0.60 A$_{pp}$，峰值 2.30 A、谷值 1.70 A", fontsize=9.5)
    ax1.grid(True, ls="--")

    io = np.linspace(0.05, 4.0, 300)
    imin = io - 0.3
    ax2.plot(io, imin, color=PRIMARY, lw=1.8)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.fill_between(io, imin, 0, where=(imin < 0), color=SECONDARY, alpha=0.15, lw=0)
    ax2.axvline(0.3, color=ORANGE, ls=":", lw=1.1)
    ax2.text(0.42, 3.1, "边界负载 0.30 A", fontsize=8.2, color=ORANGE)
    ax2.text(0.55, -0.32, "DCM 区", fontsize=8.2, color=SECONDARY)
    ax2.plot([2.0], [1.7], "o", color=ACCENT, ms=5)
    ax2.annotate("工作点：$I_o$=2 A，$I_{L,min}$=1.7 A>0（CCM）", xy=(2.0, 1.7), xytext=(1.05, 0.5),
                 fontsize=8.0, color=ACCENT, arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax2.set_xlim(0, 4)
    ax2.set_ylim(-0.5, 3.8)
    ax2.set_xlabel("负载电流 $I_o$ (A)")
    ax2.set_ylabel("电感电流最小值 $I_{L,min}$ (A)")
    ax2.set_title("临界电感 $L_b$=4.95 µH << 33 µH", fontsize=9.5)
    ax2.grid(True, ls="--")
    return save(fig, "2.27", "buck-inductor-check", output_dir)


def _buck_cap_budget(output_dir: Path | None) -> Path:
    """输出纹波预算：电容 7.98 mV 与 ESR 12 mV，合计约 20 mV。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.2, height=3.3)
    labels = ["电容\n$\\Delta V_C$", "ESR\n$\\Delta V_{ESR}$", "两项相加"]
    vals = [7.98, 12.0, 19.98]
    colors = [PRIMARY, ORANGE, ACCENT]
    ax1.bar(labels, vals, color=colors, width=0.55)
    for k, v in enumerate(vals):
        ax1.text(k, v + (1.3 if k == 2 else 0.5), "%.1f mV" % v, ha="center", fontsize=8.5)
    ax1.axhline(20.0, color=SECONDARY, ls="--", lw=1.1)
    ax1.text(-0.42, 21.6, "目标 20 mV", ha="left", fontsize=8.5, color=SECONDARY)
    ax1.set_ylim(0, 24.5)
    ax1.set_ylabel("纹波峰峰值 (mV)")
    ax1.set_title("选 47 µF、ESR 20 mΩ 后的纹波预算", fontsize=9.5)
    ax1.grid(True, axis="y", ls="--")

    ts, duty = 5.0, 5 / 24
    t = np.linspace(0, 2 * ts, 1600)
    ph = np.mod(t, ts) / ts
    i_c = np.where(ph < duty, -0.3 + 0.6 * ph / duty, 0.3 - 0.6 * (ph - duty) / (1 - duty))
    v_c = np.cumsum(i_c) * (t[1] - t[0]) / 47e-6
    v_c -= (v_c.max() + v_c.min()) / 2
    v_esr = i_c * 0.02
    ax2.plot(t, v_c * 1e3, color=PRIMARY, lw=1.5, label="电容 8 mV")
    ax2.plot(t, v_esr * 1e3, color=ORANGE, lw=1.5, ls="--", label="ESR 12 mV")
    ax2.plot(t, (v_c + v_esr) * 1e3, color=ACCENT, lw=1.8, label="合成约 20 mV")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-16, 30)
    ax2.set_xlabel("时间 (µs)")
    ax2.set_ylabel("纹波分量 (mV)")
    ax2.set_title("实际波形：两项不同相，保守按相加估", fontsize=9.5)
    ax2.grid(True, ls="--")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=3)
    return save(fig, "2.27", "buck-cap-budget", output_dir)


def _loss_bar(output_dir: Path | None) -> Path:
    """数值例题的导通损耗对比：续流二极管远大于 MOSFET，同步整流可大幅降低。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.4)
    names = ["高侧 MOSFET\n(50 mΩ)", "续流二极管\n($V_F$=0.5 V)", "同步低侧管\n(30 mΩ)"]
    vals = [41.7, 792.0, 95.0]
    colors = [PRIMARY, SECONDARY, ACCENT]
    bars = ax.barh(names, vals, color=colors, height=0.55)
    for b, v in zip(bars, vals):
        ax.text(v + 14, b.get_y() + b.get_height() / 2, "%.1f mW" % v, va="center", fontsize=9)
    ax.set_xlim(0, 1050)
    ax.set_xlabel("导通损耗 (mW)")
    ax.grid(True, axis="x", ls="--")
    ax.set_title("同一个 5 V / 2 A Buck：续流二极管损耗约为同步低侧管的 8 倍", fontsize=10)
    ax.text(430, 1.95, "整机效率估算（$P_o$=10 W）：\n异步 10/(10+0.83) 约 92.3%\n同步 10/(10+0.14) 约 98.6%",
            fontsize=8.3, color="#333333", va="center", linespacing=1.5)
    return save(fig, "2.27", "loss-bar", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _buck_states(output_dir),
        _boost_states(output_dir),
        _volt_second(output_dir),
        _rect_chain(output_dir),
        _rectifier_compare(output_dir),
        _cap_filter_ripple(output_dir),
        _scr_phase_control(output_dir),
        _rect_220v_example(output_dir),
        _boost_example_waves(output_dir),
        _buck_ripple_curve(output_dir),
        _buckboost_states(output_dir),
        _topology_gain(output_dir),
        _ccm_dcm_waves(output_dir),
        _output_ripple_esr(output_dir),
        _isolated_topologies(output_dir),
        _flyback_forward_waves(output_dir),
        _bh_hysteresis(output_dir),
        _loss_thermal_chain(output_dir),
        _closed_loop_block(output_dir),
        _gvd_bode(output_dir),
        _buck_design_timing(output_dir),
        _buck_inductor_check(output_dir),
        _buck_cap_budget(output_dir),
        _loss_bar(output_dir),
    ]
