"""5.23 MIMO 与 WLAN 基础：2×2 MIMO 信道与 MIMO-OFDM 资源网格。"""

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["5.23"]


def _antenna(ax, x, y, label):
    ax.plot([x, x], [y - 0.55, y + 0.55], color=OKABE_ITO["black"], lw=2.0)
    ax.plot([x - 0.16, x, x + 0.16], [y + 0.42, y + 0.62, y + 0.42],
            color=OKABE_ITO["black"], lw=1.6)
    ax.text(x, y - 0.78, label, ha="center", va="top", fontsize=10)


def _mimo_channel(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")

    _antenna(ax, 1.5, 4.6, "$x_1$")
    _antenna(ax, 1.5, 2.2, "$x_2$")
    _antenna(ax, 8.5, 4.6, "$y_1$")
    _antenna(ax, 8.5, 2.2, "$y_2$")

    paths = [
        ((1.7, 4.6), (8.3, 4.6), PRIMARY, "$h_{11}$", 5.0, 4.9),
        ((1.7, 4.6), (8.3, 2.2), ACCENT, "$h_{12}$", 3.2, 3.75),
        ((1.7, 2.2), (8.3, 4.6), SECONDARY, "$h_{21}$", 3.2, 2.42),
        ((1.7, 2.2), (8.3, 2.2), OKABE_ITO["reddish_purple"], "$h_{22}$", 5.0, 1.72),
    ]
    for start, end, color, label, x_text, y_text in paths:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                     mutation_scale=10, color=color,
                                     linewidth=1.6, alpha=0.85,
                                     connectionstyle="arc3,rad=0.0"))
        ax.text(x_text, y_text, label, ha="center", va="center", fontsize=10,
                color=color,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    ax.text(1.5, 6.35, "发射天线", ha="center", fontsize=10)
    ax.text(8.5, 6.35, "接收天线", ha="center", fontsize=10)

    ax.text(5.0, 6.55, "$\\mathbf{y} = \\mathbf{H}\\,\\mathbf{x} + \\mathbf{n}$",
            ha="center", fontsize=15)
    ax.text(5.0, 0.95,
            "信道矩阵 H = [[h11, h12], [h21, h22]]；秩为 2 时可同时发两条空间流",
            ha="center", fontsize=10)
    ax.text(5.0, 0.30,
            "每条路径是独立的衰落系数：散射越丰富，四条路径越不相关、秩越高",
            ha="center", fontsize=8.8, color=OKABE_ITO["grey"])

    ax.set_title("2×2 MIMO：同一时频资源上并行发两路数据，靠信道矩阵分离",
                 fontsize=11.5)
    fig.tight_layout()
    return save_svg(fig, "5.23", "mimo-channel", output_dir)


def _mimo_ofdm_grid(output_dir: Path | None = None) -> Path:
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(8.4, 5.4))

    n_sub, n_sym = 12, 10
    for k in range(n_sub):
        for t in range(n_sym):
            is_pilot = (k % 4 == 0 and t % 3 == 0)
            face = "#FCE9B8" if is_pilot else "#DCEEF8"
            edge = SECONDARY if is_pilot else PRIMARY
            ax.add_patch(Rectangle((t, k), 0.92, 0.92, facecolor=face,
                                   edgecolor=edge, linewidth=0.7))

    ax.annotate("导频 RE：估计 $H_k$", xy=(6, 8), xytext=(7.4, 12.5),
                fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.0))
    ax.annotate("数据 RE：本子载波做\n2×2 MIMO 检测", xy=(3.4, 7.4),
                xytext=(2.4, 12.35), fontsize=9, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0))

    ax.add_patch(Rectangle((-0.15, 6.85), 10.3, 1.2, fill=False,
                           edgecolor=SECONDARY, linewidth=1.8, linestyle="--"))
    ax.text(10.35, 7.45, "第 $k$ 个子载波\n$\\mathbf{y}_k=\\mathbf{H}_k\\mathbf{x}_k+\mathbf{n}_k$",
            fontsize=8.5, va="center", color=SECONDARY)

    ax.set_xlim(-0.2, 13.6)
    ax.set_ylim(-0.4, 13.4)
    ax.set_xlabel("OFDM 符号（时间）→")
    ax.set_ylabel("子载波（频率）→")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("MIMO-OFDM：频率选择性信道被切成多个平坦子载波，逐格做 MIMO",
                 fontsize=11)
    fig.text(0.5, 0.015,
             "每个 RE 只占一个子载波、一个符号；CP 吸收多径后，子载波内近似平坦衰落",
             ha="center", fontsize=8.6, color=OKABE_ITO["grey"])

    fig.tight_layout()
    return save_svg(fig, "5.23", "mimo-ofdm-grid", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（5.23）：按图解清单补齐 SISO->MIMO、容量、秩、分集、波束成形、
# 迫零算例、WLAN 演进、OFDM 平坦子载波、OFDMA、链路预算、空间复用与 MU-MIMO。
# ---------------------------------------------------------------------------

import numpy as np
from matplotlib.patches import Circle, Polygon

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, matrix, panel_grid, point, save


def _dipole(ax, x, y, color="#000000"):
    """一根示意天线（竖线加顶部小三角），不依赖已有 _antenna 的坐标尺度。"""
    ax.plot([x, x], [y - 0.28, y + 0.28], color=color, lw=1.7)
    ax.plot([x - 0.12, x, x + 0.12], [y + 0.20, y + 0.32, y + 0.20], color=color, lw=1.2)


def _mimo_config(output_dir: Path | None) -> Path:
    """1. 从 SISO 到 MIMO：1x1、1x3、3x1、2x2 四种天线配置并排对照。"""
    fig, axes = panel_grid(4, ncols=2, width=3.7, height=2.5)
    configs = [
        ("SISO（1×1）", 1, 1, "基线：只发一路、只收一路", GREY),
        ("SIMO（1×N）", 1, 3, "接收分集 + 阵列增益", PRIMARY),
        ("MISO（M×1）", 3, 1, "发射分集 + 波束成形", SKY),
        ("MIMO（2×2）", 2, 2, "空间复用 + 分集 + 阵列增益", SECONDARY),
    ]
    for ax, (title, nt, nr, note, color) in zip(axes, configs):
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 3.3)
        ax.axis("off")
        ys_t = np.linspace(1.9 - 0.32 * (nt - 1), 1.9 + 0.32 * (nt - 1), nt)
        ys_r = np.linspace(1.9 - 0.32 * (nr - 1), 1.9 + 0.32 * (nr - 1), nr)
        for y in ys_t:
            _dipole(ax, 0.75, y)
        for y in ys_r:
            _dipole(ax, 3.25, y)
        for yt in ys_t:
            for yr in ys_r:
                ax.add_patch(FancyArrowPatch((0.92, yt), (3.08, yr), arrowstyle="-|>",
                                             mutation_scale=7, color=color, lw=0.9, alpha=0.75))
        ax.text(0.75, 3.02, "发", ha="center", fontsize=8.5, color="#333333")
        ax.text(3.25, 3.02, "收", ha="center", fontsize=8.5, color="#333333")
        ax.text(0.75, 0.60, "%d 根" % nt, ha="center", fontsize=8, color="#333333")
        ax.text(3.25, 0.60, "%d 根" % nr, ha="center", fontsize=8, color="#333333")
        ax.set_title(title, fontsize=10)
        ax.text(2.0, 0.10, note, ha="center", fontsize=8, color="#333333")
    fig.suptitle("四种天线配置：不增带宽和功率，用空间维度换容量与可靠性", fontsize=11)
    return save(fig, "5.23", "mimo-config", output_dir)


def _mimo_capacity(output_dir: Path | None) -> Path:
    """2.2 容量：C/B = min(Nt,Nr)*log2(1+SNR)，20 dB 处 6.7 / 13.3 / 26.6 bit/s/Hz。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5)
    snr_db = np.linspace(-10, 30, 401)
    snr = 10 ** (snr_db / 10.0)
    for n, c, dy in ((1, GREY, 6), (2, PRIMARY, -12), (4, SECONDARY, 5)):
        ax1.plot(snr_db, n * np.log2(1 + snr), color=c, lw=1.9, label="%d×%d" % (n, n))
        val = n * np.log2(1 + 100.0)
        ax1.plot([20], [val], "o", color=c, ms=5)
        ax1.annotate("%.1f" % val, xy=(20, val), xytext=(6, dy), textcoords="offset points",
                     fontsize=8.5, color=c)
    ax1.axvline(20, color=GREY, ls=":", lw=0.9)
    ax1.text(29.5, 1.0, "SNR 每加 3 dB，每条空间流多 1 bit/s/Hz", ha="right", fontsize=8.5, color="#333333")
    ax1.set_xlim(-10, 30)
    ax1.set_ylim(0, 33)
    ax1.set_xlabel("信噪比 SNR (dB)")
    ax1.set_ylabel("谱效率 C/B (bit/s/Hz)")
    ax1.grid(True, ls="--")
    ax1.legend(loc="upper left", frameon=False, title="天线配置", title_fontsize=8.5, fontsize=8.5)
    ax1.set_title("容量随 SNR 增长：高 SNR 段斜率 = min($N_t$,$N_r$)", fontsize=10)

    nmin = np.array([1, 2, 3, 4, 6, 8])
    for snr_db0, c, lab in ((10, PRIMARY, "SNR = 10 dB"), (20, SECONDARY, "SNR = 20 dB")):
        ax2.plot(nmin, nmin * np.log2(1 + 10 ** (snr_db0 / 10.0)), "-o", color=c, ms=4, lw=1.7, label=lab)
    ax2.plot([4], [4 * np.log2(101)], "o", color=SECONDARY, ms=7, mfc="none", mew=1.6)
    ax2.annotate("4×4、20 dB：26.6 bit/s/Hz\nB=20 MHz 时约 533 Mbit/s",
                 xy=(4, 26.6), xytext=(0.9, 45), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0.6, 8.4)
    ax2.set_ylim(0, 58)
    ax2.set_xlabel("min($N_t$, $N_r$)（可并行的空间流数）")
    ax2.set_ylabel("谱效率 C/B (bit/s/Hz)")
    ax2.grid(True, ls="--")
    ax2.legend(loc="lower right", frameon=False)
    ax2.set_title("容量随最小天线数线性增长（每条流各自一份）", fontsize=10)
    return save(fig, "5.23", "mimo-capacity", output_dir)


def _mimo_rank(output_dir: Path | None) -> Path:
    """2.3 相关性与秩：富散射满秩（det=0.57）vs 直视径秩 1（det=0）。"""
    fig, axes = panel_grid(2, width=4.4, height=4.2)
    rng = np.random.default_rng(7)
    cases = [
        ("富散射环境：满秩 2", [[0.8, 0.5], [0.3, 0.9]], "det = 0.57，秩 = 2",
         "四条路径各自独立衰落，两路数据能分开", True, PRIMARY),
        ("直视径或天线太近：秩 1", [[1.0, 0.9], [0.9, 0.81]], "det = 0，秩 = 1",
         "四条路径几乎一样，两路数据分不开", False, SECONDARY),
    ]
    for ax, (title, H, det_txt, note, rich, col) in zip(axes, cases):
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 5.15)
        ax.axis("off")
        for y in (3.95, 3.15):
            _dipole(ax, 0.45, y)
            _dipole(ax, 3.55, y)
        ax.text(0.45, 4.52, "发", ha="center", fontsize=8.5)
        ax.text(3.55, 4.52, "收", ha="center", fontsize=8.5)
        if rich:
            for _ in range(12):
                ax.plot(rng.uniform(1.2, 2.8), rng.uniform(2.25, 4.25), "o", color=GREY, ms=3.2, alpha=0.65)
            for yt, yr, c in ((3.95, 3.95, PRIMARY), (3.95, 3.15, SKY),
                              (3.15, 3.95, SKY), (3.15, 3.15, SECONDARY)):
                ax.add_patch(FancyArrowPatch((0.62, yt), (3.38, yr), arrowstyle="-|>", mutation_scale=7,
                                             color=c, lw=1.0, alpha=0.8, connectionstyle="arc3,rad=0.18"))
            ax.text(2.0, 4.85, "散射体把四条路径打散", ha="center", fontsize=8, color=GREY)
        else:
            ax.add_patch(FancyArrowPatch((0.62, 3.95), (3.38, 3.95), arrowstyle="-|>",
                                         mutation_scale=7, color=PRIMARY, lw=1.8))
            ax.add_patch(FancyArrowPatch((0.62, 3.15), (3.38, 3.15), arrowstyle="-|>",
                                         mutation_scale=7, color=PRIMARY, lw=1.8))
            ax.add_patch(FancyArrowPatch((0.62, 3.55), (3.38, 3.55), arrowstyle="-|>",
                                         mutation_scale=7, color=SECONDARY, lw=1.4, ls="--"))
            ax.text(2.0, 4.85, "强直视径：四条路径几乎同相", ha="center", fontsize=8, color=SECONDARY)
        ax.text(1.18, 1.88, "$\\mathbf{H}=$", ha="right", va="center", fontsize=10)
        matrix(ax, (2.25, 1.88), [[str(H[0][0]), str(H[0][1])], [str(H[1][0]), str(H[1][1])]],
               fontsize=10, col_w=0.65, row_h=0.42)
        ax.text(2.0, 1.02, det_txt, ha="center", fontsize=9.5, color=col)
        ax.text(2.0, 0.52, note, ha="center", fontsize=8.5, color="#333333")
        ax.set_title(title, fontsize=10)
    return save(fig, "5.23", "mimo-rank", output_dir)


def _mimo_diversity(output_dir: Path | None) -> Path:
    """3.2 发射/接收分集：Alamouti 两天线两时隙编码表 + 最大比合并（MRC）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.5, width_ratios=[1.0, 1.2])

    cells = [["$s_1$", "$-s_2^*$"], ["$s_2$", "$s_1^*$"]]
    fills = [["#DCEEF8", "#DCEEF8"], ["#FDE8CC", "#FDE8CC"]]
    for r in range(2):
        for c in range(2):
            ax1.add_patch(Rectangle((c, 1 - r), 1, 1, facecolor=fills[r][c], edgecolor="#333333", lw=1.0))
            ax1.text(c + 0.5, 1 - r + 0.5, cells[r][c], ha="center", va="center", fontsize=13)
    ax1.set_xticks([0.5, 1.5], ["时隙 1", "时隙 2"])
    ax1.set_yticks([1.5, 0.5], ["天线 1", "天线 2"])
    ax1.set_xlim(0, 2)
    ax1.set_ylim(0, 2)
    ax1.tick_params(length=0)
    ax1.set_title("Alamouti：两天线、两时隙发同一组符号", fontsize=10)
    ax1.text(0.5, -0.30, "两时隙共发 2 个符号：速率不降，却拿到 2 阶分集", ha="center",
             transform=ax1.transAxes, fontsize=8.5, color="#333333")

    ax2.set_xlim(0, 4.3)
    ax2.set_ylim(0, 3.5)
    ax2.axis("off")
    for y, lab, c in ((2.60, "$r_1$", PRIMARY), (1.55, "$r_2$", SECONDARY)):
        ax2.text(0.12, y, lab, fontsize=11, va="center", color=c)
        ax2.add_patch(Rectangle((0.85, y - 0.27), 1.0, 0.54, facecolor="#EEF4FA", edgecolor=c, lw=1.2))
        ax2.text(1.35, y, "× $h_i^*$", ha="center", va="center", fontsize=10, color=c)
        ax2.add_patch(FancyArrowPatch((0.45, y), (0.85, y), arrowstyle="-|>", mutation_scale=8, color=c, lw=1.2))
        ax2.add_patch(FancyArrowPatch((1.85, y), (2.35, 2.08 if y > 2 else 2.08),
                                      arrowstyle="-|>", mutation_scale=8, color=c, lw=1.2))
    ax2.add_patch(Circle((2.55, 2.08), 0.22, facecolor="#FFF4E0", edgecolor=ORANGE, lw=1.3))
    ax2.text(2.55, 2.08, "+", ha="center", va="center", fontsize=12, color=ORANGE)
    ax2.add_patch(FancyArrowPatch((2.77, 2.08), (3.45, 2.08), arrowstyle="-|>", mutation_scale=8, color=ORANGE, lw=1.3))
    ax2.text(3.52, 2.08, "$\\hat{s}$", fontsize=12, va="center", color=ORANGE)
    ax2.set_title("接收端最大比合并（MRC）", fontsize=10)
    ax2.text(2.1, 0.78, "权重取信道共轭：两路同相相加，", ha="center", fontsize=8.5, color="#333333")
    ax2.text(2.1, 0.42, "信噪比相加，误码率曲线更陡（分集阶数 2）", ha="center", fontsize=8.5, color="#333333")
    return save(fig, "5.23", "mimo-diversity", output_dir)


def _mimo_beamforming(output_dir: Path | None) -> Path:
    """3.3 波束成形：8 阵元线阵（d=λ/2）指向 30° 的方向图与阵元相位梯度。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.2, height=2.7)
    n_el, d_lam, theta0 = 8, 0.5, 30.0
    theta = np.linspace(-90, 90, 3601)
    psi = 2 * np.pi * d_lam * (np.sin(np.deg2rad(theta)) - np.sin(np.deg2rad(theta0)))
    with np.errstate(divide="ignore", invalid="ignore"):
        af = np.sin(n_el * psi / 2) / (n_el * np.sin(psi / 2))
    af = np.where(np.abs(psi) < 1e-9, 1.0, af)
    db = np.maximum(20 * np.log10(np.abs(af) + 1e-12), -45)
    ax1.plot(theta, db, color=PRIMARY, lw=1.8)
    ax1.axhline(-3, color=GREY, ls=":", lw=0.9)
    ax1.text(-88, -1.2, "-3 dB", fontsize=8, color=GREY)
    ax1.plot([theta0], [0], "o", color=PRIMARY, ms=6)
    ax1.annotate("主瓣：指向目标 $\\theta_0=30°$", xy=(theta0, 0), xytext=(34, 1.6), fontsize=9, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    null_deg = np.rad2deg(np.arcsin(np.sin(np.deg2rad(theta0)) + 0.25))
    ax1.axvline(null_deg, color=SECONDARY, ls="--", lw=1.0)
    ax1.annotate("零陷 48.6°：压低干扰", xy=(null_deg, -43),
                 xytext=(52, -40), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax1.set_xlim(-90, 90)
    ax1.set_ylim(-45, 6)
    ax1.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax1.set_xlabel("角度 θ (°)，0° 为阵面法线方向")
    ax1.set_ylabel("归一化增益 (dB)")
    ax1.grid(True, ls="--")
    ax1.set_title("8 阵元均匀线阵（d = λ/2）：相位递变把主瓣指向 30°", fontsize=10)

    n = np.arange(n_el)
    phase = n * 180.0 * d_lam * np.sin(np.deg2rad(theta0))
    ax2.vlines(n, 0, phase, color=SECONDARY, lw=1.6)
    ax2.plot(n, phase, "o", color=SECONDARY, ms=5)
    ax2.set_xlim(-0.5, n_el - 0.5)
    ax2.set_ylim(0, 700)
    ax2.set_xlabel("阵元序号 n（0 到 7）")
    ax2.set_ylabel("阵元相位 $\\phi_n$ (°)")
    ax2.grid(True, ls="--")
    ax2.annotate("相邻阵元差 $\\Delta\\phi = 90°$", xy=(3, 270), xytext=(4.0, 500), fontsize=9,
                 color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.text(0.02, 0.95, "权重 $w_n = e^{j n k d \\sin\\theta_0}$：$kd=\\pi$，$\\sin30°=0.5$，每根多转 90°",
             transform=ax2.transAxes, fontsize=9, va="top")
    return save(fig, "5.23", "mimo-beamforming", output_dir)


def _mimo_zf_example(output_dir: Path | None) -> Path:
    """走一遍：2x2 迫零检测数值流（H=[[1,0.2],[0.1,0.9]]，x=[1,-1]，y=[0.8,-0.8]）。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.8, width_ratios=[1.6, 1.0])

    ax1.set_xlim(0, 7.4)
    ax1.set_ylim(-0.1, 5.6)
    ax1.axis("off")
    # 第一行：y = H x
    ax1.text(0.05, 4.45, "$\\mathbf{y}=$", fontsize=11, va="center")
    matrix(ax1, (1.40, 4.45), [["0.8"], ["-0.8"]], fontsize=10.5, col_w=0.85, row_h=0.5)
    ax1.text(2.51, 4.45, "=", ha="center", va="center", fontsize=12)
    matrix(ax1, (3.95, 4.45), [["1", "0.2"], ["0.1", "0.9"]], fontsize=10.5, col_w=0.85, row_h=0.5,
           cell_colors=[[PRIMARY, SKY], [SKY, SECONDARY]])
    ax1.text(5.52, 4.45, "·", ha="center", va="center", fontsize=13)
    matrix(ax1, (6.50, 4.45), [["1"], ["-1"]], fontsize=10.5, col_w=0.55, row_h=0.5)
    ax1.text(3.95, 5.12, "① 导频估出 $\\mathbf{H}$ 的 4 个系数", ha="center", fontsize=9, color="#333333")
    # 第二行：x_hat = W y
    ax1.text(0.05, 2.15, "$\\hat{\\mathbf{x}}=$", fontsize=11, va="center")
    matrix(ax1, (1.40, 2.15), [["1"], ["-1"]], fontsize=10.5, col_w=0.55, row_h=0.5)
    ax1.text(2.42, 2.15, "=", ha="center", va="center", fontsize=12)
    matrix(ax1, (3.95, 2.15), [["1.02", "-0.23"], ["-0.11", "1.14"]], fontsize=10, col_w=1.05, row_h=0.5)
    ax1.text(5.55, 2.15, "·", ha="center", va="center", fontsize=13)
    matrix(ax1, (6.50, 2.15), [["0.8"], ["-0.8"]], fontsize=10.5, col_w=0.8, row_h=0.5)
    ax1.text(3.95, 2.86, "② $\\mathbf{W}=(\\mathbf{H}^H\\mathbf{H})^{-1}\\mathbf{H}^H$ 迫零", ha="center",
             fontsize=9, color="#333333")
    ax1.text(1.40, 1.30, "③ 输出与发送的 $\\mathbf{x}$ 一致：两路数据分开", ha="center", fontsize=9, color=ACCENT)
    ax1.text(3.70, 0.58, "$\\det(\\mathbf{H}^H\\mathbf{H})=0.774=\\det(\\mathbf{H})^2=0.88^2$",
             ha="center", fontsize=9.5, color="#333333")
    ax1.text(3.70, 0.08, "行列式远离 0，迫零才能干净地把两路拆开", ha="center", fontsize=8.5, color=GREY)
    ax1.set_title("走一遍：2×2 迫零检测的矩阵数值", fontsize=10)

    det = np.linspace(0.05, 1.0, 400)
    ax2.plot(det, 1.0 / det, color=PRIMARY, lw=1.8)
    ax2.plot([0.774], [1 / 0.774], "o", color=SECONDARY, ms=6)
    ax2.annotate("本算例 det = 0.774\n只放大 1.29 倍", xy=(0.774, 1.29), xytext=(0.30, 6.2),
                 fontsize=8.5, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("det 趋近 0：放大十几倍\n噪声被放大 → 改用 MMSE", xy=(0.10, 10.0), xytext=(0.22, 9.6),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.set_xlim(0.05, 1.0)
    ax2.set_ylim(0, 13)
    ax2.set_xlabel("$\\det(\\mathbf{H}^H\\mathbf{H})$")
    ax2.set_ylabel("噪声放大倍数（约 $1/\\det$）")
    ax2.grid(True, ls="--")
    ax2.set_title("检查点：行列式越接近 0 越危险", fontsize=10)
    return save(fig, "5.23", "mimo-zf-example", output_dir)


def _wlan_evolution(output_dir: Path | None) -> Path:
    """5. WLAN 标准演进：峰值速率阶梯与带宽/流数/QAM 并行升级（对数横轴）。"""
    fig, (ax,) = panel_grid(1, width=8.8, height=4.2)
    labels = [
        "802.11a/g\n1999/2003\n20 MHz，1 流，64-QAM",
        "802.11n\n2009\n40 MHz，4 流，64-QAM",
        "802.11ac\n2013\n160 MHz，8 流，256-QAM",
        "802.11ax\n2019\n160 MHz，8 流，1024-QAM，OFDMA",
        "802.11be\n2024\n320 MHz，16 流，4096-QAM，MLO",
    ]
    rate = [54, 600, 6900, 9600, 46000]
    rate_txt = ["54 Mbit/s", "600 Mbit/s", "6.9 Gbit/s", "9.6 Gbit/s", "46 Gbit/s"]
    colors = [GREY, PRIMARY, SKY, GREEN, SECONDARY]
    y = np.arange(len(rate))
    ax.barh(y, rate, color=colors, height=0.62, alpha=0.9)
    for yi, r, t in zip(y, rate, rate_txt):
        ax.text(r * 1.22, yi, t, va="center", fontsize=9, color="#333333")
    ax.set_yticks(y, labels, fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlim(10, 6e5)
    ax.invert_yaxis()
    ax.set_xlabel("典型峰值速率 (Mbit/s，对数刻度)")
    ax.grid(True, axis="x", which="both", ls="--")
    ax.set_title("WLAN 演进：带宽、空间流数、QAM 阶数一起往上抬", fontsize=11)
    ax.text(0.99, 0.97, "每代增量：更多天线 + 更高阶调制 + 更宽带宽 + 更灵活的多用户调度",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=GREY)
    return save(fig, "5.23", "wlan-evolution", output_dir)


def _ofdm_flat_subcarriers(output_dir: Path | None) -> Path:
    """4.1 OFDM 回顾：三径信道的 |H(f)| 与 64 个子载波，每个子载波近似平坦。"""
    fig, (ax1, ax2) = panel_grid(2, ncols=1, width=7.4, height=2.8)
    bw, n_sc = 20e6, 64
    f = np.linspace(0, bw, 4001)
    # 三径：0 ns 主径 + 50 ns 反射 + 130 ns 反射（室内量级，示意用）
    taps = [(1.0, 0.0, 0.0), (0.45, 50e-9, 0.8), (0.25, 130e-9, 2.0)]
    H = sum(a * np.exp(1j * ph) * np.exp(-2j * np.pi * f * t) for a, t, ph in taps)
    db = 20 * np.log10(np.abs(H) + 1e-12)
    for k in range(0, n_sc, 2):
        ax1.axvspan(k * bw / n_sc / 1e6, (k + 1) * bw / n_sc / 1e6, color=SKY, alpha=0.16, lw=0)
    ax1.plot(f / 1e6, db, color=PRIMARY, lw=1.6)
    ax1.set_xlim(0, 20)
    ax1.set_ylim(-22, 10)
    ax1.set_xlabel("频率 (MHz)")
    ax1.set_ylabel("|H(f)| (dB)")
    ax1.grid(True, ls="--")
    ax1.set_title("宽带信道 |H(f)| 起伏：整段看是频率选择性衰落，整段用一个均衡器很难", fontsize=10)
    ax1.annotate("蓝色细条 = 一个子载波（间隔 312.5 kHz）", xy=(6.3, 1.5), xytext=(8.4, 6.5),
                 fontsize=8.5, color=PRIMARY, arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))

    fk = (np.arange(n_sc) + 0.5) * bw / n_sc
    Hk = sum(a * np.exp(1j * ph) * np.exp(-2j * np.pi * fk * t) for a, t, ph in taps)
    hk_db = 20 * np.log10(np.abs(Hk) + 1e-12)
    var = []
    for k in range(n_sc):
        m = (f >= k * bw / n_sc) & (f <= (k + 1) * bw / n_sc)
        var.append(db[m].max() - db[m].min())
    ax2.bar(np.arange(n_sc), hk_db, width=0.8, color=PRIMARY, alpha=0.85)
    worst = int(np.argmin(hk_db))
    ax2.plot([worst], [hk_db[worst]], "v", color=SECONDARY, ms=7)
    ax2.annotate("最深的子载波约 %.1f dB：\n这一格单独降阶或调功率" % hk_db[worst],
                 xy=(worst, hk_db[worst]), xytext=(worst - 18, -20.0), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(-1, n_sc)
    ax2.set_ylim(-22, 12)
    ax2.set_xlabel("子载波序号 k（共 64 个）")
    ax2.set_ylabel("子载波增益 $|H_k|$ (dB)")
    ax2.grid(True, ls="--")
    ax2.set_title("每个子载波取中心频率一个复数增益 $H_k$：子载波内起伏中位数仅 %.2f dB" % float(np.median(var)),
                 fontsize=10)
    return save(fig, "5.23", "ofdm-flat-subcarriers", output_dir)


def _wifi6_ofdma_ru(output_dir: Path | None) -> Path:
    """5.1 OFDMA：OFDM 一帧只服务一个用户 vs OFDMA 同一时刻按 RU 分给多个用户。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.4)
    n_sub, n_sym = 12, 8
    styles = {"A": (PRIMARY, "#DCEEF8"), "B": (SECONDARY, "#FDE8CC"), "C": (GREEN, "#E3F2E8")}

    def frame(ax):
        for t in range(1, n_sym):
            ax.axvline(t, color="white", lw=0.8)
        for k in range(1, n_sub):
            ax.axhline(k, color="white", lw=0.8)
        ax.set_xlim(0, n_sym)
        ax.set_ylim(0, n_sub)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_ylabel("子载波（频率）")

    def block(ax, x0, x1, k0, k1, user, text, fs=8.5):
        ec, fc = styles[user]
        ax.add_patch(Rectangle((x0, k0), x1 - x0, k1 - k0, facecolor=fc, edgecolor=ec, lw=1.3))
        ax.text((x0 + x1) / 2, (k0 + k1) / 2, text, ha="center", va="center", fontsize=fs, color=ec)

    frame(ax1)
    block(ax1, 0, 4, 0, 12, "A", "用户 A 整帧\n占满 12 个子载波")
    block(ax1, 4, 8, 0, 12, "B", "用户 B\n要等下一帧")
    ax1.set_title("OFDM（Wi-Fi 5）：同一时刻只服务一个用户", fontsize=10)
    ax1.set_xlabel("OFDM 符号（时间）\n小包只能排队：延迟与调度开销高", fontsize=9)

    frame(ax2)
    block(ax2, 0, 8, 0, 4, "A", "RU1：用户 A")
    block(ax2, 0, 8, 4, 8, "B", "RU2：用户 B")
    block(ax2, 0, 8, 8, 12, "C", "RU3：用户 C")
    ax2.set_title("OFDMA（Wi-Fi 6）：同一时刻按 RU 分给多个用户", fontsize=10)
    ax2.set_xlabel("OFDM 符号（时间）\nRU = 一组连续子载波；小包随到随发，延迟降低", fontsize=9)
    return save(fig, "5.23", "wifi6-ofdma-ru", output_dir)


def _mimo_link_budget(output_dir: Path | None) -> Path:
    """6.1 链路预算：20 dBm 发射、5 GHz、10 m 的 Wi-Fi 分贝账本（FSPL=66.7 dB）。"""
    fig, (ax,) = panel_grid(1, width=7.8, height=4.0)
    fspl = 20 * np.log10(0.01) + 20 * np.log10(5180) + 32.44  # d=10 m=0.01 km, f=5180 MHz
    mid = 26 - fspl
    pr = mid - 2
    names = ["$P_t$\n发射功率", "$G_t$\n发射增益", "$G_r$\n接收增益", "$L_{path}$\n路径损耗",
             "$L_{misc}$\n其他损耗", "$P_r$\n接收功率"]
    bars = [
        (0, 20, "20 dBm", PRIMARY),
        (20, 23, "+3 dB", GREEN),
        (23, 26, "+3 dB", GREEN),
        (26, mid, "-%.1f dB" % fspl, SECONDARY),
        (mid, pr, "-2 dB", ORANGE),
        (0, pr, "%.1f dBm" % pr, PURPLE),
    ]
    for i, (top, bot, label, c) in enumerate(bars):
        lo, hi = min(top, bot), max(top, bot)
        ax.bar(i, hi - lo, bottom=lo, color=c, width=0.62, alpha=0.9)
        if i in (0, 1, 2):
            ax.text(i, hi + 2.5, label, ha="center", fontsize=8.5, color=c)
        elif i == 3:
            ax.text(i, lo - 8.5, label, ha="center", fontsize=8.5, color=c)
        else:
            ax.text(i, lo - 8.5, label, ha="center", fontsize=8.5, color=c)
    for level in (20, 23, 26, mid, pr):
        ax.axhline(level, color=GREY, ls=":", lw=0.7, alpha=0.8)
    ax.axhline(-82, color=GREY, ls="--", lw=1.0)
    ax.text(5.45, -80, "典型灵敏度 -82 dBm", ha="right", fontsize=8.5, color="#333333")
    ax.annotate("", xy=(5.35, pr), xytext=(5.35, -82),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.3))
    ax.text(5.25, -62, "余量\n约 %.0f dB" % (-82 - pr), ha="right", fontsize=8.5, color=ACCENT)
    ax.set_xticks(range(6), names, fontsize=8.5)
    ax.set_xlim(-0.6, 5.6)
    ax.set_ylim(-92, 40)
    ax.set_ylabel("功率电平 (dBm)")
    ax.grid(True, axis="y", ls="--")
    ax.set_title("链路预算：分贝账本从发射功率一路减到接收功率（5 GHz，10 m）", fontsize=10.5)
    ax.text(-0.5, -58, "FSPL = 20lg d(km) + 20lg f(MHz) + 32.44 = -40 + 74.3 + 32.4 = 66.7 dB",
            fontsize=8.5, color="#333333")
    ax.text(-0.5, -71, "MIMO 的阵列增益、分集增益、复用增益要分别计入；后两者不是功率增益，不能直接加到 Pr 上",
            fontsize=8, color=GREY)
    return save(fig, "5.23", "mimo-link-budget", output_dir)


def _mimo_spatial_mux(output_dir: Path | None) -> Path:
    """3.1 空间复用：两路数据同一时频资源发出，接收端检测器（ZF/MMSE/ML）分开。"""
    fig, (ax,) = panel_grid(1, width=9.2, height=4.0)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2F8", ec=PRIMARY, fs=9):
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor=fc, edgecolor=ec, lw=1.3))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs)

    box(0.95, 3.65, 1.55, 0.62, "数据流 1", "#FFF4E0", ORANGE)
    box(0.95, 2.15, 1.55, 0.62, "数据流 2", "#FFF4E0", ORANGE)
    for y in (3.65, 2.15):
        ax.add_patch(FancyArrowPatch((1.73, y), (2.52, 3.55 if y > 3 else 2.25), arrowstyle="-|>",
                                     mutation_scale=8, color=ORANGE, lw=1.2))
    for y, lab in ((3.55, "$x_1$"), (2.25, "$x_2$")):
        _dipole(ax, 2.75, y)
        ax.text(2.75, y - 0.55, lab, ha="center", fontsize=10, color=PRIMARY)
    for yt, yr in ((3.55, 3.55), (3.55, 2.25), (2.25, 3.55), (2.25, 2.25)):
        ax.add_patch(FancyArrowPatch((2.93, yt), (5.20, yr), arrowstyle="-|>", mutation_scale=7,
                                     color=PRIMARY if yt == yr else GREY, lw=1.0, alpha=0.8))
    ax.text(4.07, 4.30, "信道 $\\mathbf{H}$", ha="center", fontsize=10.5, color=PRIMARY)
    ax.text(4.07, 1.55, "同一时频资源", ha="center", fontsize=8.5, color=GREY)
    for y, lab in ((3.55, "$y_1$"), (2.25, "$y_2$")):
        _dipole(ax, 5.38, y)
        ax.text(5.38, y - 0.55, lab, ha="center", fontsize=10, color=PRIMARY)
    for y in (3.55, 2.25):
        ax.add_patch(FancyArrowPatch((5.56, y), (6.32, 2.90), arrowstyle="-|>", mutation_scale=8,
                                     color=PRIMARY, lw=1.2))
    box(7.30, 2.90, 1.95, 1.0, "检测器\nZF / MMSE / ML", "#EEF4FA", PRIMARY)
    ax.add_patch(FancyArrowPatch((8.30, 3.25), (9.05, 3.65), arrowstyle="-|>", mutation_scale=8, color=ACCENT, lw=1.2))
    ax.add_patch(FancyArrowPatch((8.30, 2.55), (9.05, 2.15), arrowstyle="-|>", mutation_scale=8, color=ACCENT, lw=1.2))
    box(9.45, 3.65, 1.05, 0.52, "$\\hat{x}_1$", "#E3F2E8", ACCENT)
    box(9.45, 2.15, 1.05, 0.52, "$\\hat{x}_2$", "#E3F2E8", ACCENT)
    ax.text(0.95, 4.75, "发送端", ha="center", fontsize=9, color="#333333")
    ax.text(7.30, 4.75, "接收端", ha="center", fontsize=9, color="#333333")
    ax.text(5.0, 0.80, "优点：容量随天线数增长；代价：需要丰富的散射环境与较高的 SNR",
            ha="center", fontsize=9, color="#333333")
    ax.text(5.0, 0.25, "相关性一高，H 的秩下降，两路就分不开（回到秩 1 的单流）",
            ha="center", fontsize=8.5, color=GREY)
    ax.set_title("空间复用：两路数据同时发，靠信道矩阵在接收端拆开", fontsize=11)
    return save(fig, "5.23", "mimo-spatial-mux", output_dir)


def _mimo_mu_mimo(output_dir: Path | None) -> Path:
    """3.4 多用户 MIMO：基站用预编码在同一时频资源同时服务多个用户。"""
    fig, (ax,) = panel_grid(1, width=8.6, height=4.2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    for y in np.linspace(1.55, 3.65, 8):
        _dipole(ax, 1.0, y)
    ax.text(1.0, 1.0, "基站 8 天线", ha="center", fontsize=9)
    ax.text(1.0, 4.65, "预编码 $\\mathbf{W}=[\\mathbf{w}_1,\\mathbf{w}_2,\\mathbf{w}_3]$",
            ha="center", fontsize=9.5)
    users = [(8.6, 3.95, "用户 1", PRIMARY), (8.6, 2.6, "用户 2", GREEN), (8.6, 1.25, "用户 3", SECONDARY)]
    for ux, uy, name, c in users:
        ang = np.arctan2(uy - 2.6, ux - 1.0)
        half = np.deg2rad(2.5)
        r = np.hypot(ux - 1.0, uy - 2.6)
        p1 = (1.05 + r * np.cos(ang - half), 2.6 + r * np.sin(ang - half))
        p2 = (1.05 + r * np.cos(ang + half), 2.6 + r * np.sin(ang + half))
        ax.add_patch(Polygon([(1.05, 2.6), p1, p2], closed=True, facecolor=c, alpha=0.18, edgecolor=c, lw=1.0))
        ax.plot([ux], [uy], "o", color=c, ms=8)
        ax.text(ux + 0.28, uy, name, va="center", fontsize=9.5, color=c)
    ax.text(5.2, 0.42, "同一时频资源同时服务 3 个用户：每个波束在别的用户方向形成零陷，抑制用户间干扰",
            ha="center", fontsize=8.8, color="#333333")
    ax.text(5.2, 0.06, "大规模 MIMO：几十到几百根天线，波束更窄、空间分辨率更高、能量更集中",
            ha="center", fontsize=8.5, color=GREY)
    ax.set_title("多用户 MIMO：基站把空间分成几束，同时喂多个用户", fontsize=11)
    return save(fig, "5.23", "mimo-mu-mimo", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _mimo_channel(output_dir),
        _mimo_ofdm_grid(output_dir),
        _mimo_config(output_dir),
        _mimo_capacity(output_dir),
        _mimo_rank(output_dir),
        _mimo_spatial_mux(output_dir),
        _mimo_diversity(output_dir),
        _mimo_beamforming(output_dir),
        _mimo_mu_mimo(output_dir),
        _ofdm_flat_subcarriers(output_dir),
        _mimo_zf_example(output_dir),
        _wlan_evolution(output_dir),
        _wifi6_ofdma_ru(output_dir),
        _mimo_link_budget(output_dir),
    ]
