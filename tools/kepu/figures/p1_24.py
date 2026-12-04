"""1.24 一阶电路暂态分析：RC 充电曲线与一阶响应统一曲线。"""

from pathlib import Path

from common import ACCENT, FONT_FAMILY, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.24"]


def _rc_charging(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    import numpy as np

    tau = 1.0
    t = np.linspace(0, 5 * tau, 400)
    v = 1.0 - np.exp(-t / tau)

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(t / tau, v, color=PRIMARY, label=r"$v_C(t)=V_{in}(1-e^{-t/\tau})$")

    marks = [
        (1, "1τ：63.2%", SECONDARY),
        (3, "3τ：95.0%", ACCENT),
        (5, "5τ：99.3%", OKABE_ITO["reddish_purple"]),
    ]
    for x, text, color in marks:
        y = 1.0 - np.exp(-x)
        ax.axvline(x, color=color, linestyle="--", linewidth=0.9)
        ax.plot([x], [y], "o", color=color, zorder=3)
        ax.annotate(
            text,
            xy=(x, y),
            xytext=(-6, 8),
            textcoords="offset points",
            ha="right",
            fontsize=9,
            color=color,
        )

    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("时间 $t/\\tau$")
    ax.set_ylabel("电容电压 $v_C/V_{in}$")
    ax.set_title("RC 一阶充电：时间常数 τ = RC")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=False, prop={"family": FONT_FAMILY})
    fig.tight_layout()

    return save_svg(fig, "1.24", "rc-charging", output_dir)


def _first_order_unified(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    import numpy as np

    t = np.linspace(0, 5, 400)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(t, np.exp(-t), color=PRIMARY, label="零输入：从初值衰减到 0")
    ax.plot(t, 1 - np.exp(-t), color=ACCENT, label="零状态：从 0 爬升到稳态")
    ax.plot(
        t,
        1 + (0.35 - 1) * np.exp(-t),
        color=SECONDARY,
        label="全响应：从当前值滑向稳态",
    )

    ax.axhline(1.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=0.8)
    ax.axvline(1.0, color=OKABE_ITO["grey"], linestyle="--", linewidth=0.9)
    ax.annotate(
        "1τ：已走完约 63%",
        xy=(1.0, 0.02),
        xytext=(6, 6),
        textcoords="offset points",
        fontsize=9,
        color=OKABE_ITO["grey"],
    )
    ax.set_xlim(0, 5)
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("时间 $t/\\tau$")
    ax.set_ylabel("归一化响应")
    ax.set_title("一阶响应统一形状：起点 → 稳态")
    ax.grid(True, linestyle="--")
    ax.legend(loc="center right", frameon=False, prop={"family": FONT_FAMILY})
    fig.tight_layout()

    return save_svg(fig, "1.24", "first-order-unified", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _rc_charging(output_dir),
        _first_order_unified(output_dir),
    ]
