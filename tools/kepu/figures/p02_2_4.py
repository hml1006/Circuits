"""2.4 FET：转移特性、自给偏压负载线与沟道形成。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.4"]


def _transfer_channel(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_t, ax_c) = plt.subplots(
        1, 2, figsize=(11.4, 4.1), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    # (a) 转移特性与自给偏压负载线
    vgs_e = np.linspace(2.0, 6.0, 300)
    id_e = 0.5 * (vgs_e - 2.0) ** 2
    ax_t.plot(vgs_e, id_e, color=SECONDARY, label="增强型：$I_D=K(V_{GS}-V_{TH})^2$")

    vgs_d = np.linspace(-4.0, 0.0, 300)
    id_d = 8.0 * (1.0 - vgs_d / -4.0) ** 2
    ax_t.plot(vgs_d, id_d, color=PRIMARY, label="JFET/耗尽型：平方律")

    vgs_line = np.linspace(-2.4, 0.0, 50)
    ax_t.plot(vgs_line, -vgs_line, color=OKABE_ITO["black"], linestyle="--",
              linewidth=1.1, label="自给偏压 $V_{GS}=-I_DR_S$")
    ax_t.plot([-2.0], [2.0], "o", color=ACCENT, zorder=4)
    ax_t.annotate("Q 点\n$V_{GSQ}$=-2 V\n$I_{DQ}$=2 mA", xy=(-2.0, 2.0),
                  xytext=(-3.7, 3.1), fontsize=8.5, color=ACCENT,
                  arrowprops=dict(arrowstyle="->", color=ACCENT, linewidth=0.9))

    ax_t.axhline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(0, color=OKABE_ITO["grey"], linewidth=0.8)
    ax_t.axvline(2.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.9)
    ax_t.annotate("$V_{TH}$=2 V", xy=(2.0, 7.4), xytext=(2.15, 7.4),
                  fontsize=8.5, color=OKABE_ITO["grey"])
    ax_t.set_xlim(-4.4, 6.4)
    ax_t.set_ylim(-0.3, 8.4)
    ax_t.set_xlabel("$V_{GS}$ (V)")
    ax_t.set_ylabel("$I_D$ (mA)")
    ax_t.set_title("(a) 转移特性：栅压控制漏流")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper left", frameon=False, fontsize=8)

    # (b) 增强型 MOSFET 沟道形成示意
    ax_c.set_axis_off()

    def draw_device(x0: float, channel: bool, label: str):
        w = 1.12
        ax_c.add_patch(plt.Rectangle((x0, 0.18), w, 0.16,
                                     facecolor="#cfe3f3", edgecolor=PRIMARY))
        ax_c.text(x0 + w / 2, 0.26, "衬底 (P)", ha="center", va="center", fontsize=8.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.08, 0.34), 0.26, 0.12,
                                     facecolor=ACCENT, edgecolor=ACCENT))
        ax_c.add_patch(plt.Rectangle((x0 + w - 0.34, 0.34), 0.26, 0.12,
                                     facecolor=ACCENT, edgecolor=ACCENT))
        ax_c.text(x0 + 0.21, 0.40, "N+", ha="center", va="center", fontsize=8)
        ax_c.text(x0 + w - 0.21, 0.40, "N+", ha="center", va="center", fontsize=8)
        ax_c.text(x0 + 0.10, 0.12, "源 S", ha="center", va="center", fontsize=8.5)
        ax_c.text(x0 + w - 0.10, 0.12, "漏 D", ha="center", va="center", fontsize=8.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.10, 0.50), w - 0.20, 0.05,
                                     facecolor="#f2f2f2", edgecolor=OKABE_ITO["grey"]))
        ax_c.text(x0 + w / 2, 0.525, "栅氧化层", ha="center", va="center", fontsize=7.5)
        ax_c.add_patch(plt.Rectangle((x0 + 0.10, 0.56), w - 0.20, 0.10,
                                     facecolor="#e9e2f3", edgecolor=SECONDARY))
        ax_c.text(x0 + w / 2, 0.61, "栅极 G", ha="center", va="center", fontsize=8.5)
        if channel:
            ax_c.add_patch(plt.Rectangle((x0 + 0.16, 0.44), w - 0.32, 0.045,
                                         facecolor=SECONDARY, alpha=0.85))
            ax_c.text(x0 + w / 2, 0.39, "反型沟道", ha="center", va="center",
                      fontsize=8, color=SECONDARY)
        else:
            for xx in np.linspace(x0 + 0.18, x0 + w - 0.18, 8):
                ax_c.plot([xx, xx], [0.43, 0.50], color=OKABE_ITO["grey"],
                          linewidth=0.8)
            ax_c.text(x0 + w / 2, 0.39, "耗尽、无沟道", ha="center", va="center",
                      fontsize=8, color=OKABE_ITO["grey"])
        ax_c.text(x0 + w / 2, 0.73, label, ha="center", va="center", fontsize=9.5)

    draw_device(0.02, channel=False, label="$V_{GS}<V_{TH}$：截止")
    draw_device(1.22, channel=True, label="$V_{GS}>V_{TH}$：导通")
    ax_c.annotate("", xy=(1.10, 0.82), xytext=(0.70, 0.82),
                  arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.4))
    ax_c.text(0.90, 0.85, "增大栅压", ha="center", va="bottom", fontsize=8.5,
              color=PRIMARY)
    ax_c.text(0.02, 0.94, "(b) 增强型 MOSFET：栅压感生沟道",
              fontsize=10, va="top")
    ax_c.set_xlim(0, 2.40)
    ax_c.set_ylim(0.02, 0.98)

    fig.tight_layout()
    return save_svg(fig, "2.4", "fet-transfer-channel", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_transfer_channel(output_dir)]
