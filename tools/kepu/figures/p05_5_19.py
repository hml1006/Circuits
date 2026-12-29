"""5.19 同步技术：Costas 载波恢复环与早-迟门定时恢复。"""

from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.19"]


def _box(ax, xy, w, h, text, fc="#DCEEF8", ec=PRIMARY, fs=10):
    ax.add_patch(
        Rectangle(xy, w, h, facecolor=fc, edgecolor=ec, linewidth=1.3, zorder=3)
    )
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center",
            fontsize=fs, zorder=4)


def _arrow(ax, start, end, color=OKABE_ITO["black"], lw=1.4):
    ax.add_patch(
        FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=10,
            color=color, linewidth=lw, zorder=2,
        )
    )


def _costas_loop(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(9.2, 6.2))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    # 输入与分路
    ax.text(0.12, 3.0, "输入\nBPSK", ha="left", va="center", fontsize=10)
    ax.plot([0.85, 1.9], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 1.9], [1.7, 4.3], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 2.1], [4.3, 4.3], color=OKABE_ITO["black"], lw=1.4)
    ax.plot([1.9, 2.1], [1.7, 1.7], color=OKABE_ITO["black"], lw=1.4)

    # 两路混频器与低通
    for y in (4.3, 1.7):
        ax.add_patch(Circle((2.35, y), 0.25, facecolor="white",
                            edgecolor=SECONDARY, linewidth=1.5, zorder=4))
        ax.text(2.35, y, "×", ha="center", va="center", fontsize=13,
                color=SECONDARY, zorder=5)
        ax.plot([2.6, 3.2], [y, y], color=OKABE_ITO["black"], lw=1.4)
        _box(ax, (3.2, y - 0.35), 1.1, 0.7, "低通", fc="#FBE3D6", ec=SECONDARY)

    # I/Q 输出支路
    ax.plot([4.3, 5.15], [4.3, 4.3], color=OKABE_ITO["black"], lw=1.4)
    _arrow(ax, (4.9, 4.3), (5.15, 4.3))
    ax.text(5.22, 4.3, "I 路\n数据输出", ha="left", va="center", fontsize=9.5)
    ax.plot([4.3, 5.15], [1.7, 1.7], color=OKABE_ITO["black"], lw=1.4)
    _arrow(ax, (4.9, 1.7), (5.15, 1.7))
    ax.text(5.22, 1.7, "Q 路\n鉴相参考", ha="left", va="center", fontsize=9.5)

    # I×Q 鉴相
    ax.plot([4.6, 4.6], [4.3, 3.45], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 5.25], [3.45, 3.45], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 4.6], [1.7, 2.55], color=PRIMARY, lw=1.3)
    ax.plot([4.6, 5.25], [2.55, 2.55], color=PRIMARY, lw=1.3)
    ax.plot([5.25, 5.25], [2.55, 2.75], color=PRIMARY, lw=1.3)
    ax.plot([5.25, 5.25], [3.25, 3.45], color=PRIMARY, lw=1.3)
    ax.add_patch(Circle((5.5, 3.0), 0.25, facecolor="white",
                        edgecolor=SECONDARY, linewidth=1.5, zorder=4))
    ax.text(5.5, 3.0, "×", ha="center", va="center", fontsize=13,
            color=SECONDARY, zorder=5)
    ax.text(5.5, 2.45, "I×Q 鉴相", ha="center", va="top", fontsize=8.5,
            color=SECONDARY)

    # 环路滤波器与 VCO
    ax.plot([5.75, 6.2], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    _box(ax, (6.2, 2.65), 1.05, 0.7, "环路\n滤波", fc="#FBE3D6", ec=SECONDARY)
    ax.plot([7.25, 7.8], [3.0, 3.0], color=OKABE_ITO["black"], lw=1.4)
    _box(ax, (7.8, 2.65), 1.0, 0.7, "VCO", fc="#DCEEF8", ec=PRIMARY)
    ax.text(7.50, 3.55, "误差电压", ha="center", va="bottom", fontsize=8,
            color=OKABE_ITO["grey"])

    # 反馈：0° 到 Q 路
    ax.plot([8.8, 9.45], [3.0, 3.0], color=PRIMARY, lw=1.3)
    ax.plot([9.45, 9.45], [0.65, 3.0], color=PRIMARY, lw=1.3)
    ax.plot([2.35, 9.45], [0.65, 0.65], color=PRIMARY, lw=1.3)
    ax.plot([2.35, 2.35], [0.65, 1.45], color=PRIMARY, lw=1.3)
    ax.text(6.4, 0.78, "反馈载波 0°", ha="center", va="bottom", fontsize=9,
            color=PRIMARY)

    # 反馈：90° 到 I 路
    ax.plot([8.5, 8.5], [3.35, 5.55], color=ACCENT, lw=1.3)
    ax.plot([8.2, 8.5], [5.55, 5.55], color=ACCENT, lw=1.3)
    _box(ax, (7.25, 5.25), 0.95, 0.6, "90°", fc="#DFF1EA", ec=ACCENT, fs=9)
    ax.plot([7.25, 2.35], [5.55, 5.55], color=ACCENT, lw=1.3)
    ax.plot([2.35, 2.35], [4.55, 5.55], color=ACCENT, lw=1.3)
    ax.text(4.7, 5.68, "正交载波（移相 90°）", ha="center", va="bottom",
            fontsize=9, color=ACCENT)

    ax.text(5.0, 6.42, "Costas 环：I 路出数据，I×Q 出相位误差，误差回控 VCO",
            ha="center", fontsize=11.5)
    ax.text(5.0, 0.18,
            "锁定后相位误差趋于 0：I 路幅度最大，Q 路只剩噪声",
            ha="center", fontsize=9, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.19", "costas-loop", output_dir)


def _early_late(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()

    t = np.linspace(-1.6, 1.6, 900)
    pulse = np.exp(-((t / 0.42) ** 2))
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.4, 5.4), sharex=True)

    for ax, shift, title, note in (
        (ax1, 0.0, "定时准确：早门与迟门能量相等，误差 ≈ 0", "误差 0 → 保持"),
        (ax2, 0.38, "时钟偏晚：早门能量 > 迟门能量，误差指向“提前”", "误差 < 0 → 采样相位前移"),
    ):
        ax.plot(t, pulse, color=PRIMARY, lw=2.0)
        ax.axvline(0, color=OKABE_ITO["grey"], ls="--", lw=0.9)
        early, late = -0.38 + shift, 0.38 + shift
        ax.plot([early], [np.exp(-((early / 0.42) ** 2))], "o",
                color=ACCENT, ms=9, zorder=5)
        ax.plot([late], [np.exp(-((late / 0.42) ** 2))], "o",
                color=SECONDARY, ms=9, zorder=5)
        ax.annotate("早门", xy=(early, np.exp(-((early / 0.42) ** 2))),
                    xytext=(early - 0.12, 0.62), fontsize=9, color=ACCENT,
                    ha="center",
                    arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.9))
        ax.annotate("迟门", xy=(late, np.exp(-((late / 0.42) ** 2))),
                    xytext=(late + 0.18, 0.62), fontsize=9, color=SECONDARY,
                    ha="center",
                    arrowprops=dict(arrowstyle="-", color=SECONDARY, lw=0.9))
        ax.text(-1.5, 0.9, title, fontsize=9.5)
        ax.text(1.52, 0.12, note, fontsize=9, ha="right", color=OKABE_ITO["grey"])
        ax.set_ylim(-0.05, 1.18)
        ax.set_ylabel("符号波形")
        ax.grid(True, axis="y", ls="--")
        ax.set_yticks([0, 0.5, 1.0])

    ax2.set_xlabel("以最佳抽样时刻为 0 的时间偏移（符号周期归一化）")
    fig.suptitle("早-迟门定时恢复：比较峰值两侧的能量，误差驱动环路移动采样相位",
                 fontsize=11.5)
    fig.tight_layout()
    return save_svg(fig, "5.19", "early-late-timing", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.19）：相位误差、平方环/导频、定时误差、帧同步、
# 三级同步流程、PLL 捕获跟踪、DPLL、环路带宽折中
# ---------------------------------------------------------------------------

import math

from common import save_dot
from primitives import GREEN, GREY, ORANGE, SKY, dot_graph, flow_nodes, panel_grid, save


def _q_func(x):
    arr = np.asarray(x, dtype=float)
    vals = np.array([0.5 * math.erfc(v / math.sqrt(2.0)) for v in arr.ravel()])
    return vals.reshape(arr.shape)


def _carrier_phase_error(output_dir: Path | None = None) -> Path:
    """1.1 相位误差压幅度（0/60/90/180 度）与频差导致的周期性滚动。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    phi = np.linspace(0, 180, 400)
    ax1.plot(phi, np.cos(np.deg2rad(phi)), color=PRIMARY, lw=2.0)
    ax1.axhline(0, color=GREY, lw=0.8)
    for deg, val in ((0, 1.0), (60, 0.5), (90, 0.0), (180, -1.0)):
        ax1.plot([deg], [val], "o", color=SECONDARY, ms=6)
    ax1.text(4, 1.09, "0°：全幅", fontsize=8.5, color=SECONDARY)
    ax1.text(66, 0.56, "60°：0.5", fontsize=8.5, color=SECONDARY)
    ax1.text(95, 0.13, "90°：输出为 0", fontsize=8.5, color=SECONDARY)
    ax1.text(126, -1.10, "180°：反相", fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 180)
    ax1.set_ylim(-1.25, 1.25)
    ax1.set_xticks([0, 30, 60, 90, 120, 150, 180])
    ax1.set_xlabel("相位误差 $\\Delta\\varphi$ (°)")
    ax1.set_ylabel("输出幅度 $\\cos\\Delta\\varphi$")
    ax1.grid(True, ls="--")
    ax1.set_title("相位差压幅度：90° 时输出为零", fontsize=10)

    t = np.linspace(0, 10, 800)
    ax2.plot(t, np.cos(2 * np.pi * 0.1 * t), color=PRIMARY, lw=1.8, label="频差 $\\Delta f$：幅度滚动")
    ax2.axhline(1.0, color=GREY, ls="--", lw=1.0)
    ax2.text(0.2, 1.06, "无频差：幅度恒定", fontsize=8.5, color="#555555")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.annotate("幅度过零：数据全丢", xy=(2.55, -0.05), xytext=(4.0, 0.52), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-1.25, 1.35)
    ax2.set_xlabel("时间（归一化，滚动周期为 $1/\\Delta f$）")
    ax2.set_ylabel("低通输出幅度")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.set_title("频差 $\\Delta f$ 让输出幅度周期性滚动", fontsize=10)

    fig.suptitle("载波不同频不同相：相位差压幅度，频差让幅度来回滚", fontsize=11)
    return save(fig, "5.19", "carrier-phase-error", output_dir)


def _squarer_vs_pilot(output_dir: Path | None = None) -> Path:
    """1.2 平方环与插入导频两种载波提取方式并排对比。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.6)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 7.0)
    ax.axis("off")

    ax.text(0.15, 6.55, "平方环（自同步）：先倍频、再二分频，把载波找回来",
            fontsize=10.5, color=PRIMARY)
    y, h, w = 5.25, 0.78, 1.62
    xs = [0.15, 2.15, 4.15, 6.15, 8.15, 10.15]
    labels = ["输入 s(t)\nBPSK", "平方器", "BPF\n$2f_c$", "PLL\n锁 $2f_c$", "÷2\n二分频",
              "本地载波\n$\\cos(2\\pi f_c t)$"]
    for i, (x, lab) in enumerate(zip(xs, labels)):
        _box(ax, (x, y), w, h, lab, fc="#DCEEF8" if i % 2 == 0 else "#FBE3D6",
             ec=PRIMARY if i % 2 == 0 else SECONDARY, fs=9)
        if i < len(xs) - 1:
            _arrow(ax, (x + w, y + h / 2), (xs[i + 1], y + h / 2))
    ax.text(0.15, 4.50,
            "旁注：BPSK 数据取 ±1，平方后 $(\\pm1)^2=1$，调制被去掉；只剩 $2f_c$ 谱线，二分频即回 $f_c$",
            fontsize=9, color="#333333")
    ax.axhline(3.55, color=GREY, ls=":", lw=1.0)

    ax.text(0.15, 3.15, "插入导频（外同步）：发射端送一根参考线，接收端直接滤出来",
            fontsize=10.5, color=ACCENT)
    y2 = 1.75
    xs2 = [0.15, 2.55, 4.75, 7.15, 9.55]
    w2 = [2.0, 1.7, 1.9, 1.9, 1.9]
    labels2 = ["发射：数据\n+ 导频 $f_c$", "信道", "接收：BPF\n窄带($f_c$)",
               "本地载波\n$\\cos(2\\pi f_c t)$", "相干解调"]
    for i, (x, ww, lab) in enumerate(zip(xs2, w2, labels2)):
        _box(ax, (x, y2), ww, h, lab, fc="#DFF1EA" if i % 2 == 0 else "#F4F4F4",
             ec=ACCENT if i % 2 == 0 else GREY, fs=9)
        if i < len(xs2) - 1:
            _arrow(ax, (x + ww, y2 + h / 2), (xs2[i + 1], y2 + h / 2))
    ax.text(0.15, 0.95, "导频要占掉一部分发射功率，换来接收端只需一个窄带滤波器、实现最简单",
            fontsize=9, color="#333333")
    return save(fig, "5.19", "squarer-vs-pilot", output_dir)


def _timing_error_eye(output_dir: Path | None = None) -> Path:
    """2.3 定时偏移缩短眼高（余弦模型）并抬高 BPSK 误码率（Eb/N0=10 dB）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.4)

    tau = np.linspace(-0.5, 0.5, 401)
    ax1.plot(tau, np.cos(np.pi * tau), color=PRIMARY, lw=2.0)
    for t0 in (0.0, 0.25, 0.5):
        ax1.plot([t0], [np.cos(np.pi * t0)], "o", color=SECONDARY, ms=6)
    ax1.annotate("0：眼高最大", xy=(0.0, 1.0), xytext=(0.04, 1.05), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("0.25：0.707", xy=(0.25, 0.707), xytext=(0.04, 0.42), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("0.5：眼闭合", xy=(0.5, 0.0), xytext=(0.06, -0.28), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-0.5, 0.5)
    ax1.set_ylim(-0.4, 1.18)
    ax1.set_xlabel("抽样偏移 $\\tau/T$（符号周期归一化）")
    ax1.set_ylabel("归一化眼高 $\\cos(\\pi\\tau/T)$")
    ax1.grid(True, ls="--")
    ax1.set_title("抽样偏一点，眼高按余弦塌下来", fontsize=10)

    eb = 10 ** (10 / 10.0)
    tau2 = np.linspace(0.0, 0.45, 300)
    ber = _q_func(np.sqrt(2 * eb) * np.cos(np.pi * tau2))
    ax2.semilogy(tau2, ber, color=PRIMARY, lw=2.0)
    for t0, txt, off in ((0.0, "$3.9\\times10^{-6}$", (8, 4)),
                         (0.25, "$7.8\\times10^{-4}$", (10, -14)),
                         (0.35, "$2.1\\times10^{-2}$", (-58, 16))):
        b0 = float(_q_func(np.sqrt(2 * eb) * np.cos(np.pi * t0)))
        ax2.plot([t0], [b0], "o", color=SECONDARY, ms=6)
        ax2.annotate(txt, xy=(t0, b0), xytext=off, textcoords="offset points",
                     fontsize=8.5, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 0.45)
    ax2.set_ylim(1e-6, 0.3)
    ax2.set_yticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1],
                   ["$10^{-6}$", "$10^{-5}$", "$10^{-4}$", "$10^{-3}$", "$10^{-2}$", "$10^{-1}$"])
    ax2.set_xlabel("抽样偏移绝对值 $|\\tau|/T$")
    ax2.set_ylabel("误码率 BER")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("$E_b/N_0=10$ dB 时的误码率", fontsize=10)

    fig.suptitle("定时误差：偏移 0.25 拍眼高降 3 dB，误码率涨两个数量级", fontsize=11)
    return save(fig, "5.19", "timing-error-eye", output_dir)


def _frame_sync_barker(output_dir: Path | None = None) -> Path:
    """3 帧同步：13 位巴克码自相关（主峰 13、副峰 <=1）与滑动相关输出（门限 10）。"""
    barker = np.array([1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1])
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=8.2, height=2.9)

    shifts = np.arange(-12, 13)
    corr = []
    for k in shifts:
        if k >= 0:
            corr.append(int(np.sum(barker[: 13 - k] * barker[k:])))
        else:
            corr.append(int(np.sum(barker[-k:] * barker[: 13 + k])))
    corr = np.array(corr)
    ax1.vlines(shifts, 0, corr, color=PRIMARY, lw=1.4)
    ax1.plot(shifts, corr, "o", color=PRIMARY, ms=4)
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.annotate("主峰 13（13/13 全匹配）", xy=(0, 13), xytext=(2.2, 11.5), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.annotate("副峰最大只有 1", xy=(2, 1), xytext=(-11.5, 5.5), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-13, 13)
    ax1.set_ylim(-1.5, 15.5)
    ax1.set_xlabel("位移 $k$（比特）")
    ax1.set_ylabel("自相关值 $R(k)$")
    ax1.grid(True, ls="--")
    ax1.set_title("13 位巴克码自相关：只有对齐时才有尖峰", fontsize=10)

    rng = np.random.default_rng(1)
    stream = np.where(rng.random(48) < 0.5, 1, -1)
    pos = 21
    stream[pos : pos + 13] = barker
    slide = np.array([int(np.sum(stream[n : n + 13] * barker)) for n in range(48 - 13 + 1)])
    n = np.arange(slide.size)
    ax2.vlines(n, 0, slide, color=PRIMARY, lw=1.2)
    ax2.plot(n, slide, "o", color=PRIMARY, ms=3)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.axhline(10, color=ORANGE, ls="--", lw=1.2)
    ax2.text(0.5, 12.0, "判决门限 10", fontsize=8.5, color=ORANGE)
    ax2.annotate("对齐：13/13，判为帧头", xy=(pos, 13), xytext=(pos + 2.0, 11.2), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("最大副峰 7，低于门限", xy=(15, 7), xytext=(2.0, 8.2), fontsize=8.5,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(-0.5, slide.size - 0.5)
    ax2.set_ylim(-6.5, 16.5)
    ax2.set_xlabel("滑动窗口起始位置（比特）")
    ax2.set_ylabel("滑动相关值")
    ax2.grid(True, ls="--")
    ax2.set_title("滑动相关输出：对齐处冲到 13，其余位置远低于门限", fontsize=10)

    fig.suptitle("帧同步：拿已知暗号在比特流上逐位滑动比对", fontsize=11)
    return save(fig, "5.19", "frame-sync-barker", output_dir)


def _sync_cold_start_flow(output_dir: Path | None = None) -> Path:
    """走一遍：接收机冷启动三级同步流程（2.4 GHz BPSK、频偏 4.8 kHz、13 位巴克码）。"""
    nodes = flow_nodes([
        ("rx", "接收信号\n2.4 GHz BPSK\n晶振偏 2 ppm（4.8 kHz）", "io"),
        ("carrier", "① 载波同步（平方环）\n捕获 4.8 kHz 频偏\n二分频得本地载波，残余百 Hz", "box"),
        ("timing", "② 位定时（早-迟门）\n比较峰值两侧能量\n误差调 NCO，抽样落眼高最大处", "box"),
        ("frame", "③ 帧同步（滑动相关）\n13 位巴克码逐位比对\n13/13 匹配判为帧头", "box"),
        ("out", "④ 交付\n按帧头切码组\n送信道译码器", "end"),
    ])
    edges = [
        ("rx", "carrier"),
        ("carrier", "timing", "已对齐：载波频率与相位"),
        ("timing", "frame", "已对齐：最佳抽样时刻"),
        ("frame", "out", "已对齐：帧边界"),
    ]
    dot = dot_graph(
        nodes, edges, rankdir="LR",
        graph_attrs={
            "ranksep": "0.55", "nodesep": "0.35",
            "label": "检查点：I 路幅度起伏 = 未锁载波；相关峰只有 9/13 = 先查位定时滑动；I/Q 接反 = 环路越修越偏",
            "labelloc": "b", "fontsize": "10",
        },
    )
    return save_dot(dot, "5.19", "sync-cold-start-flow", output_dir)


def _pll_acquisition(output_dir: Path | None = None) -> Path:
    """4.1 PLL 捕获与跟踪：初始频偏 4.8 kHz，约 4.5 ms 捕获，残余约百 Hz。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.6, height=2.8)
    t = np.linspace(0, 8, 1600)
    rng = np.random.default_rng(11)
    t_acq = 4.5
    phi = 180 * np.exp(-t / 1.4) * np.cos(2 * np.pi * 0.5 * t) + 1.6 * rng.standard_normal(t.size)
    df = 4.8 * np.exp(-t / 1.4) + 0.05 * rng.standard_normal(t.size)

    for ax in (ax1, ax2):
        ax.axvspan(0, t_acq, color="#FFF4E0", lw=0)
        ax.axvspan(t_acq, 8, color="#E8F5EE", lw=0)
        ax.axvline(t_acq, color=ORANGE, ls="--", lw=1.2)
        ax.set_xlim(0, 8)
        ax.grid(True, ls="--")

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axhline(180, color=GREY, ls=":", lw=0.8)
    ax1.axhline(-180, color=GREY, ls=":", lw=0.8)
    ax1.plot(t, phi, color=PRIMARY, lw=1.1)
    ax1.set_ylim(-270, 300)
    ax1.set_yticks([-180, 0, 180])
    ax1.set_ylabel("相位误差 $\\Delta\\varphi$ (°)")
    ax1.set_xlabel("时间 (ms)")
    ax1.text(2.25, 255, "捕获段：大频差被拉入，相位误差摆动收敛", ha="center", fontsize=8.5, color="#8a5a00")
    ax1.text(6.25, 255, "跟踪段：稳态小抖动", ha="center", fontsize=8.5, color="#00603f")
    ax1.text(t_acq + 0.1, -245, "捕获时间 $T_{acq}$", fontsize=8.5, color=ORANGE, va="center")
    ax1.text(0.15, -245, "虚线：失锁边界 $\\pm180$°", fontsize=8.5, color="#555555", va="center")
    ax1.set_title("相位误差：捕获段摆动收敛，跟踪段小抖动", fontsize=10)

    ax2.plot(t, df, color=SECONDARY, lw=1.1)
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.plot([0], [4.8], "o", color=SECONDARY, ms=6)
    ax2.text(0.15, 5.15, "初始频偏 4.8 kHz（2 ppm）", fontsize=8.5, color=SECONDARY)
    ax2.text(2.9, 3.6, "在牵引范围（pull-in range）内，才能捕获", fontsize=8.5, color="#8a5a00")
    ax2.text(5.6, 0.65, "残余约百 Hz", fontsize=8.5, color="#00603f")
    ax2.set_ylim(-0.6, 5.8)
    ax2.set_ylabel("频差 $\\Delta f$ (kHz)")
    ax2.set_xlabel("时间 (ms)")
    ax2.set_title("频差：4.8 kHz 被拉回，残余约百 Hz", fontsize=10)

    fig.suptitle("PLL 的捕获与跟踪：先大范围拉入，再小抖动稳住", fontsize=11)
    return save(fig, "5.19", "pll-acquisition", output_dir)


def _dpll_block(output_dir: Path | None = None) -> Path:
    """4.2 模拟 PLL 与数字 PLL（DPLL）结构对照：VCO 换成 NCO。"""
    fig, (ax,) = panel_grid(1, width=9.6, height=4.4)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(-0.45, 6.6)
    ax.axis("off")
    h = 0.78

    ax.text(0.15, 6.25, "模拟 PLL：连续电压控制振荡器", fontsize=10.5, color=PRIMARY)
    y1 = 4.85
    xs1 = [0.15, 1.95, 4.15, 6.35, 8.55]
    w1 = 1.55
    labs1 = ["输入\n中频信号", "鉴相器\nPD", "环路滤波\nLF", "压控振荡\nVCO", "本地载波"]
    for i, (x, lab) in enumerate(zip(xs1, labs1)):
        _box(ax, (x, y1), w1, h, lab, fc="#DCEEF8" if i % 2 == 0 else "#FBE3D6",
             ec=PRIMARY if i % 2 == 0 else SECONDARY, fs=9)
        if i < len(xs1) - 1:
            _arrow(ax, (x + w1, y1 + h / 2), (xs1[i + 1], y1 + h / 2))
    ax.plot([6.35 + w1 / 2, 6.35 + w1 / 2, 1.95 + w1 / 2], [y1, y1 - 0.55, y1 - 0.55],
            color=PRIMARY, lw=1.3)
    _arrow(ax, (1.95 + w1 / 2, y1 - 0.55), (1.95 + w1 / 2, y1), color=PRIMARY, lw=1.3)
    ax.text(4.9, y1 - 0.78, "反馈本地载波，与输入比相位", ha="center", fontsize=8.5, color=PRIMARY)

    ax.text(0.15, 3.05,
            "VCO 换成 NCO：频率由数字频率字精确设定、无器件漂移；鉴相、滤波、NCO 都在 DSP 里完成",
            fontsize=9, color="#333333")
    ax.axhline(2.6, color=GREY, ls=":", lw=1.0)

    ax.text(0.15, 2.35, "数字 PLL（DPLL）：采样后全在数字域算", fontsize=10.5, color=ACCENT)
    y2 = 1.05
    xs2 = [0.15, 2.10, 4.50, 6.90, 9.30]
    w2 = 1.70
    labs2 = ["输入\n（ADC 采样）", "数字鉴相器", "数字环路滤波", "NCO\n数控振荡器", "本地采样时钟"]
    for i, (x, lab) in enumerate(zip(xs2, labs2)):
        _box(ax, (x, y2), w2, h, lab, fc="#DFF1EA" if i % 2 == 0 else "#F4F4F4",
             ec=ACCENT if i % 2 == 0 else GREY, fs=9)
        if i < len(xs2) - 1:
            _arrow(ax, (x + w2, y2 + h / 2), (xs2[i + 1], y2 + h / 2))
    ax.plot([6.90 + w2 / 2, 6.90 + w2 / 2, 2.10 + w2 / 2], [y2, y2 - 0.5, y2 - 0.5],
            color=ACCENT, lw=1.3)
    _arrow(ax, (2.10 + w2 / 2, y2 - 0.5), (2.10 + w2 / 2, y2), color=ACCENT, lw=1.3)
    ax.text(5.5, y2 - 0.72, "反馈本地时钟，与输入比相位", ha="center", fontsize=8.5, color=ACCENT)

    ax.text(0.15, -0.3, "结构一一对应：变的只是实现方式，环路的捕获、跟踪与带宽折中规律不变",
            fontsize=9, color="#555555")
    return save(fig, "5.19", "dpll-block", output_dir)


def _loop_bandwidth_tradeoff(output_dir: Path | None = None) -> Path:
    """4.3 环路带宽折中：捕获时间约 1/B_L，相位抖动约 sqrt(B_L)（归一化示意）。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=3.6)
    b = np.logspace(0, 2, 400)
    t_acq = 1.0 / b
    jitter = np.sqrt(b) / 10.0
    ax.loglog(b, t_acq, color=PRIMARY, lw=2.0, label="捕获时间（随带宽变窄而变长）")
    ax.loglog(b, jitter, color=SECONDARY, lw=2.0, label="相位抖动（随带宽变宽而变大）")
    b0 = 10 ** (2.0 / 3.0)
    v0 = 1.0 / b0
    ax.plot([b0], [v0], "o", color=GREEN, ms=7)
    ax.axvline(b0, color=GREY, ls=":", lw=1.0)
    ax.annotate("折中工作点", xy=(b0, v0), xytext=(b0 * 1.25, v0 * 0.45), fontsize=9,
                color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(1.08, 0.02, "太窄：\n捕获太慢", fontsize=8.5, color="#555555")
    ax.text(55, 0.12, "太宽：\n抖动太大", fontsize=8.5, color="#555555")
    ax.text(3.0, 3.5, "工程做法：捕获段用宽带宽快速拉入，\n跟踪段切窄带宽压低抖动", fontsize=8.5,
            color="#333333")
    ax.set_xlim(1, 100)
    ax.set_ylim(0.008, 6.0)
    ax.set_xticks([1, 10, 100], ["1", "10", "100"])
    ax.set_yticks([1e-2, 1e-1, 1, 10], ["$10^{-2}$", "$10^{-1}$", "1", "10"])
    ax.set_xlabel("环路带宽 $B_L$（相对最小值，对数刻度）")
    ax.set_ylabel("归一化指标（对数刻度）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower center", frameon=False, fontsize=8.5)
    ax.set_title("环路带宽的折中：窄了捕获慢，宽了抖动大", fontsize=10)
    return save(fig, "5.19", "loop-bandwidth-tradeoff", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _costas_loop(output_dir),
        _early_late(output_dir),
        _carrier_phase_error(output_dir),
        _squarer_vs_pilot(output_dir),
        _timing_error_eye(output_dir),
        _frame_sync_barker(output_dir),
        _sync_cold_start_flow(output_dir),
        _pll_acquisition(output_dir),
        _dpll_block(output_dir),
        _loop_bandwidth_tradeoff(output_dir),
    ]
