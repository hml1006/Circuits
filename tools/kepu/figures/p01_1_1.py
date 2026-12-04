"""1.1 数学基础：相量旋转与 sin 的泰勒近似。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["1.1"]


def _phasor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()
    from matplotlib.patches import Arc

    fig, (ax_c, ax_t) = plt.subplots(1, 2, figsize=(8.6, 3.8))

    theta = np.deg2rad(55.0)
    circle_t = np.linspace(0, 2 * np.pi, 400)
    ax_c.plot(np.cos(circle_t), np.sin(circle_t), color=OKABE_ITO["grey"], lw=1.0)
    ax_c.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_c.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax_c.annotate(
        "",
        xy=(np.cos(theta), np.sin(theta)),
        xytext=(0, 0),
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.0),
    )
    ax_c.plot([np.cos(theta), np.cos(theta)], [0, np.sin(theta)], ls="--", color=SECONDARY, lw=1.0)
    ax_c.plot([0, np.cos(theta)], [np.sin(theta), np.sin(theta)], ls="--", color=ACCENT, lw=1.0)
    ax_c.add_patch(
        Arc((0, 0), 0.55, 0.55, theta1=0, theta2=55, color=OKABE_ITO["black"], lw=1.0)
    )
    ax_c.text(0.36, 0.11, r"$\theta$", fontsize=12)
    ax_c.text(np.cos(theta) + 0.05, -0.18, r"实部 $\cos\theta$", color=SECONDARY, fontsize=10)
    ax_c.text(-0.05, np.sin(theta) + 0.05, r"虚部 $\sin\theta$", color=ACCENT, fontsize=10)
    ax_c.text(
        np.cos(theta) * 0.5 - 0.03,
        np.sin(theta) * 0.5 + 0.09,
        r"$e^{j\theta}$",
        fontsize=12,
        color=PRIMARY,
    )
    ax_c.set_xlim(-0.25, 1.25)
    ax_c.set_ylim(-0.32, 1.2)
    ax_c.set_aspect("equal")
    ax_c.set_xlabel("实部")
    ax_c.set_ylabel("虚部")
    ax_c.set_title("复平面上的单位相量")

    th = np.linspace(0, 2 * np.pi, 500)
    ax_t.plot(th, np.cos(th), color=PRIMARY, label=r"$\cos\theta$（实部）")
    ax_t.plot(th, np.sin(th), color=SECONDARY, label=r"$\sin\theta$（虚部）")
    ax_t.axvline(theta, color=OKABE_ITO["grey"], ls=":", lw=1.0)
    ax_t.plot([theta], [np.cos(theta)], "o", color=PRIMARY)
    ax_t.plot([theta], [np.sin(theta)], "o", color=SECONDARY)
    ax_t.set_xlim(0, 2 * np.pi)
    ax_t.set_ylim(-1.2, 1.2)
    ax_t.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    ax_t.set_xticklabels(["0", "π/2", "π", "3π/2", "2π"])
    ax_t.set_xlabel("角度 θ (rad)")
    ax_t.set_ylabel("投影值")
    ax_t.grid(True, linestyle="--")
    ax_t.legend(loc="upper right")
    ax_t.set_title("两个投影随角度变化")

    fig.suptitle("相量与欧拉公式：旋转相量的实部、虚部就是 cos、sin")
    fig.tight_layout()
    return save_svg(fig, "1.1", "complex-phasor", output_dir)


def _taylor(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    x = np.linspace(-np.pi, np.pi, 600)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(x, np.sin(x), color=PRIMARY, label=r"$\sin x$")
    ax.plot(x, x, "--", color=SECONDARY, label=r"一阶：$x$")
    ax.plot(x, x - x**3 / 6, "-.", color=ACCENT, label=r"三阶：$x-x^3/6$")
    ax.axhline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8)
    ax.plot([np.pi / 2], [1.0], "o", color=PRIMARY)
    ax.annotate(
        "x = π/2 处\n一阶近似误差约 57%",
        xy=(np.pi / 2, 1.0),
        xytext=(1.75, 1.55),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=OKABE_ITO["black"], lw=0.9),
    )
    ax.set_xlim(-np.pi, np.pi)
    ax.set_ylim(-2.0, 2.0)
    ax.set_xticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    ax.set_xticklabels(["-π", "-π/2", "0", "π/2", "π"])
    ax.set_xlabel("x (rad)")
    ax.set_ylabel("函数值")
    ax.set_title("在 x=0 附近用多项式代替 sin x")
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right")

    fig.tight_layout()
    return save_svg(fig, "1.1", "taylor-sin", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [_phasor(output_dir), _taylor(output_dir)]
