"""2.23 PWM：占空比与平均电压，以及 SPWM 的谐波分布。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.23"]


def _duty(output_dir: Path | None) -> Path:
    """三种占空比的开关波形与平均电压。"""
    plt = setup_matplotlib()

    fig, axes = plt.subplots(3, 1, figsize=(6.8, 4.6), sharex=True)
    duties = [0.25, 0.50, 0.75]
    for ax, d in zip(axes, duties):
        for k in (0, 1):
            ax.axvspan(k, k + d, color=PRIMARY, alpha=0.22)
            ax.hlines(1, k, k + d, color=PRIMARY, linewidth=1.6)
            ax.hlines(0, k + d, k + 1, color=PRIMARY, linewidth=1.6)
            ax.vlines(k, 0, 1, color=PRIMARY, linewidth=1.6)
            ax.vlines(k + d, 0, 1, color=PRIMARY, linewidth=1.6)
        ax.axhline(d, color=SECONDARY, linestyle="--", linewidth=1.2)
        ax.text(1.98, d + 0.10, f"$D={d:.2f}$", ha="right", fontsize=9, color=SECONDARY)
        ax.set_xlim(0, 2.0)
        ax.set_xticks([0, 0.5, 1, 1.5, 2])
        ax.set_ylim(-0.1, 1.25)
        ax.set_yticks([0, 1])
        ax.set_ylabel("$v_g$")
        ax.grid(True, linestyle="--")

    axes[-1].set_xlabel("时间 $t/T_s$")
    axes[0].set_title("占空比就是“开”的时间比例，虚线是其平均值")
    fig.tight_layout()
    return save_svg(fig, "2.23", "pwm-duty", output_dir)


def _spectrum(output_dir: Path | None) -> Path:
    """SPWM 输出频谱：低次谐波很小，谐波成簇出现在载波频率附近。"""
    plt = setup_matplotlib()
    fm, fc, ma = 50.0, 1050.0, 0.8
    fs = 200000.0
    t = np.arange(0, 0.4, 1 / fs)
    vm = ma * np.sin(2 * np.pi * fm * t)
    tri = 2 * np.abs(2 * ((fc * t) % 1.0) - 1) - 1
    vo = np.sign(vm - tri)

    spec = np.fft.rfft(vo * np.hanning(len(vo)))
    freqs = np.fft.rfftfreq(len(vo), 1 / fs)
    amp = np.abs(spec) / (np.abs(spec).max())
    orders = freqs / fm

    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    mask = (orders >= 0) & (orders <= 50)
    ax.vlines(orders[mask], 0, amp[mask], color=PRIMARY, linewidth=1.2)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("谐波次数（相对基波频率 $f_m$）")
    ax.set_ylabel("相对幅值")
    ax.set_title("SPWM：低次谐波很小，谐波簇在 $m_f$ 附近")

    ax.annotate("基波 $f_m$", xy=(1, amp[np.argmin(np.abs(orders - 1))]),
                xytext=(4, 0.9), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax.annotate("$m_f\\approx21$\n载波簇", xy=(21, 0.35), xytext=(24, 0.62),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.annotate("$2m_f\\approx42$", xy=(42, 0.15), xytext=(43, 0.45),
                fontsize=9, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))
    ax.grid(True, linestyle="--")

    fig.tight_layout()
    return save_svg(fig, "2.23", "spwm-spectrum", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.23）：公式与算例配图
# ---------------------------------------------------------------------------

from matplotlib.patches import Wedge
from matplotlib.ticker import NullFormatter

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, circuit, dot_graph, panel_grid, save


def _duty_def(output_dir: Path | None) -> Path:
    """2.1 占空比定义：一个周期里“开”的占比与平均电压的关系（示例 D=0.4）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3)
    d = 0.4
    for k in range(2):
        ax1.axvspan(k, k + d, color=PRIMARY, alpha=0.16, lw=0)
        ax1.hlines(1, k, k + d, color=PRIMARY, lw=1.8)
        ax1.hlines(0, k + d, k + 1, color=PRIMARY, lw=1.8)
        ax1.vlines(k, 0, 1, color=PRIMARY, lw=1.8)
        ax1.vlines(k + d, 0, 1, color=PRIMARY, lw=1.8)
    ax1.axhline(d, color=SECONDARY, ls="--", lw=1.2)
    ax1.text(1.96, d + 0.07, "平均 $=D\\cdot V_{in}$", ha="right", fontsize=8.5, color=SECONDARY)
    ax1.annotate("", xy=(0, 1.3), xytext=(d, 1.3),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.1))
    ax1.text(d / 2, 1.37, "$T_{on}$", ha="center", fontsize=9, color=ORANGE)
    ax1.annotate("", xy=(d, 1.3), xytext=(1, 1.3),
                 arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.1))
    ax1.text((d + 1) / 2, 1.37, "$T_{off}$", ha="center", fontsize=9, color="#555555")
    ax1.set_xlim(0, 2)
    ax1.set_ylim(-0.12, 1.62)
    ax1.set_xticks([0, 0.5, 1, 1.5, 2])
    ax1.set_yticks([0, 1], ["关", "开"])
    ax1.set_xlabel("时间 $t/T_s$")
    ax1.set_title("一个周期里“开”占多大比例", fontsize=10)
    ax1.grid(True, ls="--")

    dline = np.linspace(0, 1, 200)
    ax2.plot(dline, dline, color=PRIMARY, lw=1.9)
    ax2.plot([d], [d], "o", color=SECONDARY, ms=6)
    ax2.annotate("$D=0.4$：平均 $=0.4V_{in}$", xy=(d, d), xytext=(0.05, 0.72), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1.05)
    ax2.set_xlabel("占空比 D")
    ax2.set_ylabel("平均输出电压 $V_o/V_{in}$")
    ax2.set_title("Buck：平均电压随 D 线性升高", fontsize=10)
    ax2.grid(True, ls="--")
    return save(fig, "2.23", "pwm-duty-def", output_dir)


def _gain_curves(output_dir: Path | None) -> Path:
    """2.2 三种变换器电压增益随 D 变化，D=0.5 处读数 0.5 / 2 / 1。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.6)
    d = np.linspace(0.02, 0.95, 400)
    ax.plot(d, d, color=PRIMARY, lw=1.9, label="Buck：$V_o/V_{in}=D$")
    ax.plot(d, 1 / (1 - d), color=SECONDARY, lw=1.9, label="Boost：$1/(1-D)$")
    ax.plot(d, d / (1 - d), color=ACCENT, lw=1.9, ls="--", label="Buck-Boost：$D/(1-D)$（幅值，输出反相）")
    ax.axvline(0.5, color=GREY, ls=":", lw=1.0)
    for val, c, txt in ((0.5, PRIMARY, "0.5"), (2.0, SECONDARY, "2"), (1.0, ACCENT, "1")):
        ax.plot([0.5], [val], "o", color=c, ms=5)
        ax.text(0.53, val + 0.08, txt, color=c, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 5)
    ax.set_xlabel("占空比 D")
    ax.set_ylabel("电压增益 $|V_o|/V_{in}$")
    ax.set_title("同一个 D，三种变换器的电压增益（D=0.5 时分别为 0.5、2、1）", fontsize=9.5)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    return save(fig, "2.23", "pwm-gain-curves", output_dir)


def _fs_tradeoff(output_dir: Path | None) -> Path:
    """2.3 开关频率权衡：损耗随 fs 升，滤波器体积随 fs 降（示意归一化，交点 200 kHz）。"""
    fig, (ax,) = panel_grid(1, width=6.8, height=3.6)
    f = np.logspace(3, 6.7, 400)
    loss = f / 200e3
    vol = 200e3 / f
    ax.loglog(f / 1e3, loss, color=SECONDARY, lw=1.9, label="开关损耗（$\\propto f_s$）")
    ax.loglog(f / 1e3, vol, color=PRIMARY, lw=1.9, label="滤波器体积（$\\propto 1/f_s$）")
    ax.axvspan(2, 20, color=SKY, alpha=0.20, lw=0)
    ax.axvspan(100, 2000, color=GREEN, alpha=0.16, lw=0)
    ax.text(4.5, 13, "逆变器\n2-20 kHz", ha="center", fontsize=8.2, color="#1f4e79")
    ax.text(320, 18, "DC-DC\n100 kHz-2 MHz", ha="center", fontsize=8.2, color="#1f4e79")
    ax.text(2.0, 0.013, "20 kHz 以下可能有音频噪声", fontsize=8.0, color="#555555")
    ax.plot([200], [1], "o", color=ORANGE, ms=6)
    ax.annotate("折中交点", xy=(200, 1), xytext=(55, 4.0), fontsize=8.5, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(1, 5000)
    ax.set_ylim(1e-2, 40)
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1000"])
    ax.set_yticks([1e-2, 1e-1, 1, 10], ["0.01", "0.1", "1", "10"])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("开关频率 $f_s$ (kHz)")
    ax.set_ylabel("相对代价（归一化，示意）")
    ax.set_title("开关频率的两难：损耗随频率升，滤波器体积随频率降", fontsize=10)
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="center right", frameon=False, fontsize=8.5)
    return save(fig, "2.23", "pwm-fs-tradeoff", output_dir)


def _sampling_compare(output_dir: Path | None) -> Path:
    """3 自然采样、对称规则采样、不对称规则采样的 PWM 脉冲对比（m_f=9, m_a=0.8）。"""
    fm, mf, ma = 50.0, 9, 0.8
    fc = mf * fm
    ts = 1 / fc
    t = np.linspace(0, 1 / fm, 9000)
    vm = ma * np.sin(2 * np.pi * fm * t)
    phase = (fc * t) % 1.0
    tri = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)

    g_nat = (vm > tri).astype(float)

    k = np.floor(fc * t).astype(int)
    t_valley = k / fc
    vm_hold = ma * np.sin(2 * np.pi * fm * t_valley)
    g_sym = (vm_hold > tri).astype(float)

    t_peak = (k + 0.5) / fc
    vm_p = ma * np.sin(2 * np.pi * fm * t_peak)
    vm_next = ma * np.sin(2 * np.pi * fm * (t_valley + ts))
    frac = (t - t_valley) / (0.5 * ts)
    vm_asym = np.where(frac <= 1, vm_hold + (vm_p - vm_hold) * frac, vm_p + (vm_next - vm_p) * (frac - 1))
    g_asym = (vm_asym > tri).astype(float)

    fig, axes = panel_grid(3, ncols=1, width=7.2, height=1.85, sharex=True)
    tm = t * fm
    cases = [
        (g_nat, vm, "自然采样：正弦与三角波直接比较，交点即开关时刻（脉冲不等距）"),
        (g_sym, vm_hold, "对称规则采样：每周期在载波谷值采样一次并保持，脉冲左右对称"),
        (g_asym, vm_asym, "不对称规则采样：峰、谷各采样一次并连成折线，更接近自然采样"),
    ]
    for ax, (g, mod, title) in zip(axes, cases):
        ax.plot(tm, tri, color=GREY, lw=0.8, label="三角载波 $v_c$")
        ax.plot(tm, mod, color=PRIMARY, lw=1.3, label="调制波 / 采样保持")
        ax.step(tm, 1.45 * g - 0.05, where="post", color=SECONDARY, lw=1.2, label="PWM 脉冲")
        ax.fill_between(tm, -0.05, 1.4, where=g > 0.5, step="post", color=SECONDARY, alpha=0.10, lw=0)
        ax.set_ylim(-1.25, 2.35)
        ax.set_yticks([-1, 0, 1], ["-1", "0", "1"])
        ax.set_ylabel("幅值")
        ax.set_title(title, fontsize=9.2)
        ax.grid(True, ls="--")
    axes[0].legend(loc="upper right", ncol=3, fontsize=7.5, frameon=False)
    axes[-1].set_xlabel("时间（以调制波周期 $T_m$ 为单位）")
    axes[-1].set_xlim(0, 1)
    return save(fig, "2.23", "pwm-sampling-compare", output_dir)


def _regular_sampling(output_dir: Path | None) -> Path:
    """3.2 对称规则采样的几何：谷值采样 m=0.5，与载波交点决定 T_on=0.75Ts。"""
    fig, (ax,) = panel_grid(1, width=6.4, height=3.3)
    t = np.linspace(0, 1, 500)
    tri = np.where(t < 0.5, -1 + 4 * t, 3 - 4 * t)
    m = 0.5
    ax.plot(t, tri, color=ORANGE, lw=1.8)
    ax.axhline(m, color=PRIMARY, lw=1.6)
    ax.plot([0], [0], "o", color=SECONDARY, ms=7, zorder=5)
    ax.annotate("谷值采样点 $t_k$", xy=(0, 0), xytext=(0.04, 0.2), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    t1, t2 = 0.375, 0.625
    ax.vlines([t1, t2], -1, m, color=GREY, ls=":", lw=0.9)
    ax.plot([t1, t2], [m, m], "o", color=PRIMARY, ms=5)
    ax.annotate("", xy=(0, -1.18), xytext=(t1, -1.18),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text(t1 / 2, -1.35, "$T_{on}/2$", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(t1, -1.18), xytext=(t2, -1.18),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.1))
    ax.text((t1 + t2) / 2, -1.35, "$T_{off}$", ha="center", fontsize=8.5, color="#555555")
    ax.annotate("", xy=(t2, -1.18), xytext=(1, -1.18),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.1))
    ax.text((t2 + 1) / 2, -1.35, "$T_{on}/2$", ha="center", fontsize=8.5, color=PRIMARY)
    xs = [0, t1, t1, t2, t2, 1]
    ys = [1.85, 1.85, 1.55, 1.55, 1.85, 1.85]
    ax.plot(xs, ys, color=SECONDARY, lw=1.6)
    ax.text(0.5, 1.3, "$T_{on}=\\frac{T_s}{2}(1+m)=0.75T_s$", ha="center", fontsize=9, color=SECONDARY)
    ax.text(0.02, 1.97, "PWM 脉冲", fontsize=8.2, color=SECONDARY, va="center")
    ax.text(0.63, 0.62, "采样保持值 0.5", fontsize=8.5, color=PRIMARY)
    ax.text(0.25, -0.55, "载波 $v_c$", fontsize=8.5, color=ORANGE)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-1.55, 2.15)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "0.25", "0.5", "0.75", "1"])
    ax.set_yticks([-1, 0, 1], ["-1", "0", "1"])
    ax.set_xlabel("时间 $t/T_s$")
    ax.set_ylabel("归一化电压")
    ax.set_title("对称规则采样：谷值采样保持，交点关于周期中点对称", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "2.23", "pwm-regular-sampling", output_dir)


def _ma_mf(output_dir: Path | None) -> Path:
    """4.2 调制比与频率比的定义：V_m/V_c 与一个正弦周期内的载波个数。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.4)
    t = np.linspace(0, 2, 1000)
    tri = np.where((t % 1) < 0.5, -1 + 4 * (t % 1), 3 - 4 * (t % 1))
    ax1.plot(t, tri, color=ORANGE, lw=1.1)
    ax1.plot(t, 0.8 * np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8)
    ax1.annotate("", xy=(0.25, 0.8), xytext=(0.25, 0), arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=1.0))
    ax1.text(0.29, 0.38, "$V_m$", fontsize=8.5, color=PRIMARY)
    ax1.annotate("", xy=(1.5, 1.0), xytext=(1.5, 0), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax1.text(1.54, 0.5, "$V_c$", fontsize=8.5, color=ORANGE)
    ax1.annotate("调制波 $v_m$", xy=(0.25, 0.8), xytext=(0.02, 1.18), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax1.annotate("载波 $v_c$", xy=(1.5, 1.0), xytext=(1.05, 1.18), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax1.set_xlim(0, 2)
    ax1.set_ylim(-1.25, 1.45)
    ax1.set_xlabel("时间（载波周期）")
    ax1.set_ylabel("归一化电压")
    ax1.set_title("$m_a=V_m/V_c=0.8$（$m_a\\leq1$ 为线性区）", fontsize=9.5)
    ax1.grid(True, ls="--")

    t2 = np.linspace(0, 1, 3000)
    mf = 9
    phase = (mf * t2) % 1.0
    tri2 = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)
    ax2.plot(t2, np.sin(2 * np.pi * t2), color=PRIMARY, lw=1.8)
    ax2.plot(t2, tri2, color=ORANGE, lw=1.0)
    ax2.annotate("", xy=(0, 1.28), xytext=(1, 1.28), arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.0))
    ax2.text(0.5, 1.34, "1 个调制波周期 $T_m$", ha="center", fontsize=8.5, color="#555555")
    ax2.annotate("", xy=(0, -1.28), xytext=(1 / mf, -1.28),
                 arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax2.text(1 / mf + 0.02, -1.38, "$T_c$", fontsize=8.5, color=ORANGE)
    ax2.text(0.5, -1.58, "$m_f=f_c/f_m=9$（本图每周期 9 个三角波）", ha="center", fontsize=8.5, color="#333333")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-1.72, 1.5)
    ax2.set_xlabel("时间（以调制波周期 $T_m$ 为单位）")
    ax2.set_ylabel("归一化电压")
    ax2.set_title("$m_f=f_c/f_m$：一个正弦周期里的载波个数", fontsize=9.5)
    ax2.grid(True, ls="--")
    return save(fig, "2.23", "pwm-ma-mf", output_dir)


def _overmodulation(output_dir: Path | None) -> Path:
    """4.4 过调制：V_o1 随 m_a 的折弯与饱和，以及 m_a<1 与 m_a>1 的脉冲对比。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)
    ma = np.linspace(0, 3.6, 600)
    v_lin = np.where(ma <= 1, ma, np.nan)
    v_over = np.where(ma >= 1, 1 + (4 / np.pi - 1) * (1 - np.exp(-(ma - 1) / 0.65)), np.nan)
    ax1.plot(ma, v_lin, color=PRIMARY, lw=2.0, label="线性区：$V_{o1}=m_aV_{dc}$")
    ax1.plot(ma, v_over, color=SECONDARY, lw=2.0, label="过调制：增长变慢")
    ax1.axhline(4 / np.pi, color=GREY, ls="--", lw=1.0)
    ax1.text(3.58, 4 / np.pi + 0.05, "$4V_{dc}/\\pi\\approx1.273V_{dc}$", ha="right", fontsize=8.2, color="#555555")
    ax1.axvline(1.0, color=GREY, ls=":", lw=1.0)
    ax1.axvline(3.24, color=GREY, ls=":", lw=1.0)
    ax1.plot([1.0], [1.0], "o", color=PRIMARY, ms=5)
    ax1.text(1.06, 0.9, "$m_a=1$", fontsize=8.5, color=PRIMARY)
    ax1.plot([3.24], [1.264], "o", color=SECONDARY, ms=5)
    ax1.text(3.2, 1.07, "$m_a\\approx3.24$", ha="right", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 3.6)
    ax1.set_ylim(0, 1.45)
    ax1.set_xlabel("调制比 $m_a$")
    ax1.set_ylabel("基波幅值 $V_{o1}/V_{dc}$")
    ax1.set_title("过调制：基波不再随调制比线性增长", fontsize=9.5)
    ax1.grid(True, ls="--")
    ax1.legend(loc="lower right", fontsize=7.5, frameon=False)

    fm, mf = 50.0, 9
    fc = mf * fm
    t = np.linspace(0, 1 / fm, 9000)
    tm = t * fm
    phase = (fc * t) % 1.0
    tri = np.where(phase < 0.5, -1 + 4 * phase, 3 - 4 * phase)
    g08 = (0.8 * np.sin(2 * np.pi * fm * t) > tri).astype(float)
    g15 = (1.5 * np.sin(2 * np.pi * fm * t) > tri).astype(float)
    ax2.step(tm, 1.55 + 0.75 * g08, where="post", color=PRIMARY, lw=1.2)
    ax2.step(tm, 0.25 + 0.75 * g15, where="post", color=SECONDARY, lw=1.2)
    ax2.fill_between(tm, 1.55, 1.55 + 0.75 * g08, step="post", color=PRIMARY, alpha=0.12, lw=0)
    ax2.fill_between(tm, 0.25, 0.25 + 0.75 * g15, step="post", color=SECONDARY, alpha=0.12, lw=0)
    ax2.text(0.02, 2.38, "$m_a=0.8$：每个载波周期都有开关", fontsize=8.2, color=PRIMARY)
    ax2.text(0.02, 1.08, "$m_a=1.5$：部分周期不再开关（脉冲丢失）", fontsize=8.2, color=SECONDARY)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0.05, 2.62)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（调制波周期）")
    ax2.set_title("$m_a<1$ 与 $m_a>1$ 的脉冲对比", fontsize=9.5)
    return save(fig, "2.23", "pwm-overmodulation", output_dir)


def _svpwm_synthesis(output_dir: Path | None) -> Path:
    """5.2 扇区 I 矢量合成（Vdc=540 V, |Vref|=250 V, theta=20 deg, Ts=100 us）与七段式 PWM。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.5)
    vdc, ts, vmag = 540.0, 100.0, 250.0
    theta = np.deg2rad(20.0)
    v1_mag = 2 * vdc / 3
    t1 = np.sqrt(3) * vmag * ts / vdc * np.sin(np.pi / 3 - theta)
    t2 = np.sqrt(3) * vmag * ts / vdc * np.sin(theta)
    t0 = ts - t1 - t2
    a, b = t1 / ts, t2 / ts
    vn = vmag / v1_mag
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(0, color=GREY, lw=0.8)
    for (ex, ey), lab, c, (lx, ly) in (
        ((1, 0), "$\\vec{V}_1$", PRIMARY, (1.04, 0.03)),
        ((0.5, np.sqrt(3) / 2), "$\\vec{V}_2$", ACCENT, (0.54, 0.88)),
    ):
        ax1.annotate("", xy=(ex, ey), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=c, lw=1.8))
        ax1.text(lx, ly, lab, color=c, fontsize=10)
    vx, vy = vn * np.cos(theta), vn * np.sin(theta)
    ax1.annotate("", xy=(vx, vy), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=2.0))
    ax1.text(vx + 0.04, vy + 0.02, "$\\vec{V}_{ref}$", color=SECONDARY, fontsize=10)
    ax1.plot([vx, a], [vy, 0], ls="--", color=GREY, lw=1.0)
    ax1.plot([vx, b * 0.5], [vy, b * np.sqrt(3) / 2], ls="--", color=GREY, lw=1.0)
    ax1.plot([0.5, 1], [np.sqrt(3) / 2, 0], ls=":", color=GREY, lw=0.9)
    th = np.linspace(0, theta, 50)
    ax1.plot(0.22 * np.cos(th), 0.22 * np.sin(th), color=ORANGE, lw=1.2)
    ax1.text(0.26, 0.05, "$\\theta=20^\\circ$", color=ORANGE, fontsize=8.5)
    ax1.text(0.66, 0.46, "扇区 I", fontsize=9, color="#555555")
    ax1.text(0.02, 0.93, f"$T_1={t1:.1f}\\,\\mu s$\n$T_2={t2:.1f}\\,\\mu s$\n$T_0={t0:.1f}\\,\\mu s$",
             fontsize=8.5, color="#333333", va="top")
    ax1.set_xlim(-0.08, 1.12)
    ax1.set_ylim(-0.1, 0.98)
    ax1.set_aspect("equal")
    ax1.set_xlabel("$\\alpha$ 轴")
    ax1.set_ylabel("$\\beta$ 轴")
    ax1.set_title("扇区 I：$\\vec{V}_{ref}$ 由 $\\vec{V}_1$、$\\vec{V}_2$、零矢量合成", fontsize=9.5)
    ax1.grid(True, ls="--")

    segments = [("V0", "000", t0 / 4), ("V1", "100", t1 / 2), ("V2", "110", t2 / 2),
                ("V7", "111", t0 / 2), ("V2", "110", t2 / 2), ("V1", "100", t1 / 2), ("V0", "000", t0 / 4)]
    bounds = np.cumsum([0.0] + [s[2] for s in segments])
    for i, (name, bits, dur) in enumerate(segments):
        ax2.axvspan(bounds[i], bounds[i + 1], color=("#FFF4E0" if i % 2 == 0 else "#EAF2F8"), lw=0, alpha=0.8)
        ax2.text((bounds[i] + bounds[i + 1]) / 2, 2.62, name, ha="center", fontsize=7.5, color="#333333")
        ax2.axvline(bounds[i], color=GREY, ls=":", lw=0.7)
    for j, lab in enumerate(["$S_A$", "$S_B$", "$S_C$"]):
        y = 2 - j
        xs, ys = [], []
        for i, (name, bits, dur) in enumerate(segments):
            lvl = y + (0.26 if bits[j] == "1" else -0.26)
            if i == 0:
                xs += [bounds[0], bounds[1]]
                ys += [lvl, lvl]
            else:
                xs += [bounds[i], bounds[i], bounds[i + 1]]
                ys += [ys[-1], lvl, lvl]
        ax2.plot(xs, ys, color=PRIMARY, lw=1.6)
        ax2.text(-2.5, y, lab, ha="right", va="center", fontsize=10)
    ax2.set_xlim(0, ts)
    ax2.set_ylim(-0.55, 2.95)
    ax2.set_yticks([])
    ax2.set_xlabel("时间 ($\\mu$s)")
    ax2.set_title("一个周期内的七段式三相 PWM（$T_s=100\\,\\mu$s）", fontsize=9.5)
    return save(fig, "2.23", "svpwm-synthesis", output_dir)


def _svpwm_vs_spwm(output_dir: Path | None) -> Path:
    """5.3 alpha-beta 平面：SVPWM 六边形内切圆 0.577 Vdc vs SPWM 圆 0.5 Vdc，差 15.5%。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=4.5)
    r_hex = 2 / 3
    r_svpwm = 1 / np.sqrt(3)
    r_spwm = 0.5
    th = np.linspace(0, 2 * np.pi, 400)
    ang = np.deg2rad(np.arange(0, 361, 60))
    ax.add_patch(Wedge((0, 0), r_svpwm, 0, 360, width=r_svpwm - r_spwm, facecolor=ORANGE, alpha=0.22, lw=0))
    ax.plot(r_hex * np.cos(ang), r_hex * np.sin(ang), color=PRIMARY, lw=1.8)
    ax.plot(r_svpwm * np.cos(th), r_svpwm * np.sin(th), color=SECONDARY, lw=1.8, ls="--")
    ax.plot(r_spwm * np.cos(th), r_spwm * np.sin(th), color=ACCENT, lw=1.8, ls=":")
    for k in range(6):
        a = np.deg2rad(60 * k)
        ex, ey = r_hex * np.cos(a), r_hex * np.sin(a)
        ax.annotate("", xy=(ex, ey), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9, alpha=0.6))
        ax.plot([ex], [ey], "o", color=PRIMARY, ms=5)
    ax.plot([0], [0], "o", color="#333333", ms=4)
    ax.text(0.03, -0.06, "O", fontsize=9)
    ax.annotate("SVPWM 线性上限\n$V_{dc}/\\sqrt{3}=0.577V_{dc}$（311.8 V）",
                xy=(-0.2885, -0.5), xytext=(-0.92, -0.94), fontsize=8.2, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.annotate("SPWM 线性上限\n$V_{dc}/2=0.5V_{dc}$（270 V）",
                xy=(0.25, -0.433), xytext=(0.08, -0.94), fontsize=8.2, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.annotate("六边形顶点 $2V_{dc}/3$\n（6 个非零矢量）",
                xy=(-r_hex * 0.5, r_hex * np.sqrt(3) / 2), xytext=(-0.92, 0.74), fontsize=8.2, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("橙色环带：多出的\n15.5% 线性调制区",
                xy=(0.468, 0.249), xytext=(0.08, 0.74), fontsize=8.2, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
    ax.set_xlim(-0.95, 0.95)
    ax.set_ylim(-1.02, 0.92)
    ax.set_aspect("equal")
    ax.set_xlabel("$\\alpha$（以 $V_{dc}$ 归一化）")
    ax.set_ylabel("$\\beta$（以 $V_{dc}$ 归一化）")
    ax.set_title("线性调制区边界：SPWM 圆 vs SVPWM 六边形", fontsize=10)
    ax.grid(True, ls="--")
    return save(fig, "2.23", "svpwm-vs-spwm", output_dir)


def _svpwm_540v(output_dir: Path | None) -> Path:
    """算一遍：Vdc=540 V 时 SPWM 270 V 与 SVPWM 311.8 V 对比。"""
    fig, (ax,) = panel_grid(1, width=5.6, height=3.6)
    vdc = 540.0
    spwm = vdc / 2
    svpwm = vdc / np.sqrt(3)
    ax.bar([0, 1], [spwm, svpwm], width=0.5, color=[PRIMARY, SECONDARY], alpha=0.75, edgecolor="none")
    ax.axhline(vdc, color=GREY, ls="--", lw=1.2)
    ax.text(1.62, vdc + 8, "母线 $V_{dc}=540$ V", ha="right", fontsize=9, color="#555555")
    ax.text(0, spwm + 12, f"{spwm:.1f} V", ha="center", fontsize=10)
    ax.text(1, svpwm + 12, f"{svpwm:.1f} V", ha="center", fontsize=10)
    ax.annotate("", xy=(1.32, svpwm), xytext=(1.32, spwm),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.2))
    ax.text(1.38, (spwm + svpwm) / 2, "+15.5%\n（+41.8 V）", color=ORANGE, fontsize=8.8, va="center")
    ax.set_xticks([0, 1], ["SPWM\n$V_{dc}/2$", "SVPWM\n$V_{dc}/\\sqrt{3}$"])
    ax.set_xlim(-0.5, 1.75)
    ax.set_ylim(0, 620)
    ax.set_ylabel("相电压基波峰值 (V)")
    ax.set_title("540 V 母线：SVPWM 比 SPWM 高 41.8 V（15.5%）", fontsize=10)
    ax.grid(True, axis="y", ls="--")
    return save(fig, "2.23", "svpwm-540v", output_dir)


def _deadtime_leg(output_dir: Path | None) -> Path:
    """6.1 半桥桥臂：上下管同时导通会直通短路，以及无死区时的重叠。"""
    import schemdraw.elements as elm

    fig, (ax1, ax2) = panel_grid(2, width=4.5, height=3.3, gridspec_kw={"width_ratios": [1.05, 1.0]})

    def leg(d):
        d += elm.SourceV().at((0, 0)).up().to((0, 3.2)).label("$V_{dc}$")
        d += elm.Line().at((0, 3.2)).to((1.8, 3.2))
        d += elm.Switch().at((1.8, 3.2)).down().to((1.8, 1.8))
        d += elm.Switch().at((1.8, 1.8)).down().to((1.8, 0.4))
        d += elm.Line().at((1.8, 0.4)).to((1.8, 0)).to((0, 0))
        d += elm.Dot().at((1.8, 1.8))
        d += elm.Line().at((1.8, 1.8)).to((4.0, 1.8))
        d += elm.Resistor().at((4.0, 1.8)).down().to((4.0, 0.0)).label("负载", loc="bottom")
        d += elm.Line().at((4.0, 0.0)).to((1.8, 0.0))
        d += elm.Label().at((1.35, 2.5)).label("$S_1$")
        d += elm.Label().at((1.35, 1.1)).label("$S_2$")

    circuit(ax1, leg)
    ax1.set_title("半桥桥臂：$V_{dc}$ 经 $S_1$、$S_2$ 串联", fontsize=9.5)
    ax1.annotate("", xy=(2.5, 0.5), xytext=(2.5, 2.9),
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.8, ls="--"))
    ax1.text(2.65, 2.35, "直通短路", color=SECONDARY, fontsize=9, ha="left", va="center")

    ax2.plot([0, 5.8, 5.8, 10], [1.3, 1.3, 0.7, 0.7], color=PRIMARY, lw=1.7)
    ax2.plot([0, 5.6, 5.6, 10], [0.3, 0.3, -0.3, -0.3], color=SECONDARY, lw=1.7)
    ax2.axvspan(5.6, 5.8, color=SECONDARY, alpha=0.22, lw=0)
    ax2.text(-0.25, 1.0, "$v_{g1}$", ha="right", va="center", fontsize=9.5)
    ax2.text(-0.25, 0.0, "$v_{g2}$", ha="right", va="center", fontsize=9.5)
    ax2.axvline(5.0, color=GREY, ls=":", lw=1.0)
    ax2.annotate("两管同时导通\n（直通区间）", xy=(5.7, 1.35), xytext=(1.8, 1.72), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.2, -0.58, "理想切换时刻 t=5", fontsize=8, color="#555555")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-0.78, 2.05)
    ax2.set_yticks([])
    ax2.set_xlabel("时间（示意）")
    ax2.set_title("没有死区：关断延迟造成直通重叠", fontsize=9.5)
    return save(fig, "2.23", "deadtime-leg", output_dir)


def _deadtime_effect(output_dir: Path | None) -> Path:
    """6.2 死区影响：td=0.5 us, Ts=10 us, Vdc=540 V；误差 27 V 由电流方向决定正负。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    td, ts, vdc, fs_khz = 0.5, 10.0, 540.0, 100.0
    rows = [
        ("$v_{g1}$", 3.0, [(0.5, 5.0)], PRIMARY),
        ("$v_{g2}$", 2.0, [(5.5, 10.0)], ACCENT),
        ("$v_o\\,(i_o>0)$", 1.0, [(0.5, 5.0)], SECONDARY),
        ("$v_o\\,(i_o<0)$", 0.0, [(0.0, 5.5)], ORANGE),
    ]
    for a, b in ((0.0, 0.5), (5.0, 5.5)):
        ax.axvspan(a, b, color=GREY, alpha=0.18, lw=0)
    for name, y, highs, c in rows:
        xs, ys = [], []
        prev = 0.0
        for a, b in highs:
            if a > prev + 1e-9:
                if xs:
                    xs += [a]
                    ys += [y - 0.3]
                else:
                    xs += [0.0, a]
                    ys += [y - 0.3, y - 0.3]
            xs += [a, a, b]
            ys += [y - 0.3, y + 0.3, y + 0.3]
            prev = b
        xs += [prev, prev, ts]
        ys += [y + 0.3, y - 0.3, y - 0.3]
        ax.plot(xs, ys, color=c, lw=1.7)
        ax.text(-0.25, y, name, ha="right", va="center", fontsize=9.5)
    ax.fill_between([0.0, 0.5], 0.7, 1.3, color=SECONDARY, alpha=0.18, lw=0)
    ax.fill_between([5.0, 5.5], -0.3, 0.3, color=ORANGE, alpha=0.22, lw=0)
    ax.annotate("", xy=(0.5, 3.55), xytext=(0.0, 3.55),
                arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.0))
    ax.text(0.25, 3.62, "$t_d$", ha="center", fontsize=9, color=ORANGE)
    ax.text(0.25, 1.42, "缩短 $t_d$", ha="center", fontsize=8.2, color=SECONDARY)
    ax.text(5.25, 0.42, "延长 $t_d$", ha="center", fontsize=8.2, color=ORANGE)
    ax.text(0.05, 4.16,
            "误差幅值 $\\Delta V\\approx t_d f_s V_{dc}=0.5\\,\\mu s\\times100\\,kHz\\times540\\,V=27\\,V$",
            fontsize=8.5, color="#333333")
    ax.set_xlim(0, ts)
    ax.set_ylim(-0.6, 4.45)
    ax.set_yticks([])
    ax.set_xlabel("时间 ($\\mu$s)")
    ax.set_title("死区的影响：输出脉宽由电流方向决定，误差为 $t_d f_s V_{dc}$", fontsize=10)
    return save(fig, "2.23", "deadtime-effect", output_dir)


def _control_modes(output_dir: Path | None) -> Path:
    """7.2 开关电源的电压模式与电流模式控制框图。"""
    nodes = [
        ("vref_v", "基准电压 Vref", None),
        ("err_v", "误差放大\\n与补偿", None),
        ("pwm_v", "PWM 比较器\\n（与斜坡比较）", None),
        ("sw_v", "开关管", None),
        ("lc_v", "LC 滤波", None),
        ("vo_v", "输出电压 Vo", None),
        ("vref_c", "基准电压 Vref", None),
        ("err_c", "误差放大\\n与补偿", None),
        ("pwm_c", "PWM 比较器\\n（与电流比较）", None),
        ("sw_c", "开关管", None),
        ("lc_c", "LC 滤波", None),
        ("vo_c", "输出电压 Vo", None),
        ("cs", "电感电流\\n采样", None),
    ]
    edges = [
        ("vref_v", "err_v"), ("vo_v", "err_v", "电压反馈"), ("err_v", "pwm_v"),
        ("pwm_v", "sw_v"), ("sw_v", "lc_v"), ("lc_v", "vo_v"),
        ("vref_c", "err_c"), ("vo_c", "err_c", "电压反馈"), ("err_c", "pwm_c"),
        ("pwm_c", "sw_c"), ("sw_c", "lc_c"), ("lc_c", "vo_c"),
        ("lc_c", "cs"), ("cs", "pwm_c", "电流反馈"),
    ]
    src = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={"nodesep": "0.22", "ranksep": "0.35"},
        clusters=[
            ("vm", ["vref_v", "err_v", "pwm_v", "sw_v", "lc_v", "vo_v"], "电压模式：只反馈输出电压"),
            ("cm", ["vref_c", "err_c", "pwm_c", "sw_c", "lc_c", "vo_c", "cs"], "电流模式：再加电感电流内环"),
        ],
    )
    return save_dot(src, "2.23", "pwm-control-modes", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _duty(output_dir),
        _spectrum(output_dir),
        _duty_def(output_dir),
        _gain_curves(output_dir),
        _fs_tradeoff(output_dir),
        _sampling_compare(output_dir),
        _regular_sampling(output_dir),
        _ma_mf(output_dir),
        _overmodulation(output_dir),
        _svpwm_synthesis(output_dir),
        _svpwm_vs_spwm(output_dir),
        _svpwm_540v(output_dir),
        _deadtime_leg(output_dir),
        _deadtime_effect(output_dir),
        _control_modes(output_dir),
    ]
