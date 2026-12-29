"""2.3 BJT：输出特性、负载线与三种组态。"""

from pathlib import Path

import numpy as np

from common import ACCENT, OKABE_ITO, PRIMARY, SECONDARY, save_svg, setup_matplotlib

CHAPTERS = ["2.3"]


def _output_config(output_dir: Path | None) -> Path:
    plt = setup_matplotlib()

    fig, (ax_out, ax_cfg) = plt.subplots(
        1, 2, figsize=(11.2, 4.0), gridspec_kw={"width_ratios": [1.15, 1.0]}
    )

    # (a) 输出特性族 + 直流负载线 + Q 点
    vce = np.linspace(0.0, 12.0, 500)
    beta = 100.0
    va = 100.0
    colors = [OKABE_ITO["sky_blue"], ACCENT, SECONDARY, OKABE_ITO["reddish_purple"]]
    for ib_ua, color in zip((10, 20, 30, 40), colors):
        ic = beta * ib_ua * 1e-3 * (1.0 + vce / va)
        ic = np.where(vce < 0.2, beta * ib_ua * 1e-3 * vce / 0.2, ic)
        ax_out.plot(vce, ic, color=color, linewidth=1.3)
        ax_out.annotate(f"$I_B$={ib_ua} µA", xy=(11.2, ic[-1] - 0.12),
                        fontsize=8, color=color, ha="right", va="top")

    load = (12.0 - vce) / 3.0
    ax_out.plot(vce, load, color=OKABE_ITO["black"], linewidth=1.2, linestyle="--")
    q_ic, q_vce = 2.0, 6.0
    ax_out.plot([q_vce], [q_ic], "o", color=SECONDARY, zorder=4)
    ax_out.annotate("Q 点\n$I_B$=20 µA", xy=(q_vce, q_ic), xytext=(7.2, 2.55),
                    fontsize=9, color=SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SECONDARY, linewidth=0.9))
    ax_out.axvspan(0.0, 0.5, color=OKABE_ITO["grey"], alpha=0.15)
    ax_out.annotate("饱和区", xy=(0.32, 4.25), fontsize=9, color=OKABE_ITO["grey"],
                    ha="left", va="top")
    ax_out.annotate("放大区", xy=(7.0, 0.35), fontsize=9, color=PRIMARY)
    ax_out.set_xlim(0, 12)
    ax_out.set_ylim(0, 4.6)
    ax_out.set_xlabel("$V_{CE}$ (V)")
    ax_out.set_ylabel("$I_C$ (mA)")
    ax_out.set_title("(a) 输出特性族与直流负载线：偏置定 Q 点")
    ax_out.grid(True, linestyle="--")

    # (b) 三种组态的输入/输出/公共端
    ax_cfg.set_axis_off()
    configs = [
        ("共射", "输入 B", "输出 C", "公共 E", "增益高，反相"),
        ("共集", "输入 B", "输出 E", "公共 C", "增益≈1，同相"),
        ("共基", "输入 E", "输出 C", "公共 B", "增益高，同相"),
    ]
    y_positions = [0.78, 0.48, 0.18]
    for (name, vin_txt, vout_txt, common_txt, note), y in zip(configs, y_positions):
        ax_cfg.text(0.04, y + 0.05, name, fontsize=12, fontweight="bold",
                    va="center", color=PRIMARY)
        box = plt.Rectangle((0.22, y - 0.06), 0.30, 0.22, facecolor="#eef4fa",
                            edgecolor=PRIMARY, linewidth=1.0)
        ax_cfg.add_patch(box)
        ax_cfg.text(0.37, y + 0.05, "BJT", fontsize=10, ha="center", va="center",
                    color=PRIMARY)
        ax_cfg.annotate("", xy=(0.21, y + 0.05), xytext=(0.10, y + 0.05),
                        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.2))
        ax_cfg.annotate("", xy=(0.64, y + 0.05), xytext=(0.53, y + 0.05),
                        arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=1.2))
        ax_cfg.text(0.065, y - 0.09, vin_txt, fontsize=8.5, color=ACCENT)
        ax_cfg.text(0.585, y - 0.09, vout_txt, fontsize=8.5, color=SECONDARY)
        ax_cfg.text(0.72, y + 0.11, common_txt, fontsize=8.5, color=OKABE_ITO["grey"])
        ax_cfg.text(0.72, y - 0.02, note, fontsize=8.5, color=OKABE_ITO["black"])
    ax_cfg.text(0.02, 0.98, "(b) 三种组态：看信号从哪进、从哪出、谁接地",
                fontsize=10, va="top")
    ax_cfg.set_xlim(0, 1.05)
    ax_cfg.set_ylim(0.02, 1.04)

    fig.tight_layout()
    return save_svg(fig, "2.3", "bjt-output-config", output_dir)


# ---------------------------------------------------------------------------
# 第二轮图解整改（2.3）：载流子、偏置反馈、组态、达林顿、SOA、频率参数
# ---------------------------------------------------------------------------

import schemdraw.elements as elm  # noqa: E402

from primitives import GREEN, GREY, ORANGE, PURPLE, SKY, circuit, panel_grid, save  # noqa: E402


# ---------------------------------------------------------------------------
# 电路绘制辅助
# ---------------------------------------------------------------------------


def _fixed_bias_circuit(d):
    """固定偏置：V_CC 经 R_B 给基极电流，经 R_C 给集电极。"""
    d += elm.Line().at((0.6, 3.6)).to((3.6, 3.6))
    d += elm.Label().at((1.1, 3.88)).label("$V_{CC}$=12 V")
    d += elm.Resistor().at((1.0, 3.6)).down().to((1.0, 1.4)).label("$R_B$", loc="bottom")
    d += elm.Line().at((1.0, 1.4)).right().to((1.8, 1.4))
    q = d.add(elm.BjtNpn(circle=True).at((1.8, 1.4)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.55, 2.6))
    d += elm.Resistor().at((2.55, 2.6)).up().to((2.55, 3.6)).label("$R_C$", loc="top")
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.55, 0.2))
    d += elm.Ground().at((2.55, 0.2))
    d += elm.Arrow().at((0.74, 2.95)).down().length(0.45).color(PRIMARY)
    d += elm.Label().at((0.56, 2.65)).label("$I_B$", color=PRIMARY)
    d += elm.Arrow().at((2.78, 3.2)).down().length(0.4).color(SECONDARY)
    d += elm.Label().at((2.98, 3.0)).label("$I_C$", color=SECONDARY)
    d += elm.Label().at((3.05, 1.4)).label("$V_{CE}$")
    d += elm.Label().at((2.68, 2.2)).label("+")
    d += elm.Label().at((2.68, 0.62)).label("-")


def _collector_feedback_circuit(d):
    """集电极反馈偏置：R_B 从集电极节点接回基极。"""
    d += elm.Line().at((0.6, 3.7)).to((3.6, 3.7))
    d += elm.Label().at((1.1, 3.98)).label("$V_{CC}$")
    d += elm.Resistor().at((2.55, 3.7)).down().to((2.55, 2.7)).label("$R_C$", loc="top")
    d += elm.Line().at((2.55, 2.7)).down().to((2.55, 2.1))
    d += elm.Dot().at((2.55, 2.4))
    q = d.add(elm.BjtNpn(circle=True).at((1.8, 1.4)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.55, 2.1))
    d += elm.Resistor().at((2.55, 2.4)).left().to((1.55, 2.4)).label("$R_B$", loc="top")
    d += elm.Line().at((1.55, 2.4)).left().to((1.0, 2.4))
    d += elm.Line().at((1.0, 2.4)).down().to((1.0, 1.4))
    d += elm.Line().at((1.0, 1.4)).right().to((1.8, 1.4))
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.55, 0.2))
    d += elm.Ground().at((2.55, 0.2))
    d += elm.Arrow().at((1.12, 2.15)).down().length(0.4).color(PRIMARY)
    d += elm.Label().at((0.72, 1.95)).label("$I_B$", color=PRIMARY)
    d += elm.Arrow().at((2.92, 3.4)).down().length(0.35).color(SECONDARY)
    d += elm.Label().at((3.12, 3.15)).label("$I_C$", color=SECONDARY)
    d += elm.Label().at((3.05, 1.4)).label("$V_{CE}$")


def _common_collector_circuit(d):
    """共集（射极跟随器）：集电极接 V_CC（交流地），输出从发射极取。"""
    d += elm.Line().at((0.5, 3.6)).to((4.0, 3.6))
    d += elm.Label().at((0.9, 3.88)).label("$V_{CC}$")
    d += elm.Resistor().at((1.0, 3.6)).down().to((1.0, 1.6)).label("$R_B$", loc="top")
    d += elm.Dot().at((1.0, 1.6))
    d += elm.Line().at((1.0, 1.6)).right().to((2.0, 1.6))
    q = d.add(elm.BjtNpn(circle=True).at((2.0, 1.6)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.75, 3.6))
    d += elm.Resistor().at((2.75, 0.9)).down().to((2.75, -0.1)).label("$R_E$", loc="top")
    d += elm.Ground().at((2.75, -0.1))
    d += elm.Dot().at((2.75, 0.9))
    d += elm.Capacitor().at((2.75, 0.9)).right().to((3.7, 0.9)).label("$C_2$", loc="bottom")
    d += elm.Line().at((3.7, 0.9)).right().to((3.95, 0.9))
    d += elm.Dot(open=True).at((3.95, 0.9))
    d += elm.Label().at((4.2, 0.9)).label("$v_o$")
    d += elm.Capacitor().at((-0.4, 1.6)).right().to((0.6, 1.6)).label("$C_1$", loc="top")
    d += elm.Line().at((0.6, 1.6)).right().to((1.0, 1.6))
    d += elm.Dot(open=True).at((-0.4, 1.6))
    d += elm.Label().at((-0.65, 1.6)).label("$v_i$")


def _common_base_circuit(d):
    """共基：基极接地（交流地），输入从发射极进、输出从集电极取。"""
    d += elm.Line().at((1.4, 3.6)).to((4.4, 3.6))
    d += elm.Label().at((1.7, 3.88)).label("$V_{CC}$")
    d += elm.Resistor().at((2.95, 2.6)).up().to((2.95, 3.6)).label("$R_C$", loc="top")
    q = d.add(elm.BjtNpn(circle=True).at((2.2, 1.6)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.95, 2.6))
    d += elm.Dot().at((2.95, 2.45))
    d += elm.Capacitor().at((2.95, 2.45)).right().to((3.9, 2.45)).label("$C_2$", loc="top")
    d += elm.Line().at((3.9, 2.45)).right().to((4.15, 2.45))
    d += elm.Dot(open=True).at((4.15, 2.45))
    d += elm.Label().at((4.4, 2.45)).label("$v_o$")
    d += elm.Line().at(q.absanchors["base"]).left().to((0.55, 1.6))
    d += elm.Line().at((0.55, 1.6)).down().to((0.55, 1.45))
    d += elm.Ground().at((0.55, 1.45))
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.95, 0.5))
    d += elm.Dot().at((2.95, 0.5))
    d += elm.Resistor().at((2.95, 0.5)).down().to((2.95, -0.5)).label("$R_E$", loc="top")
    d += elm.Ground().at((2.95, -0.5))
    d += elm.Line().at((2.95, 0.5)).left().to((2.0, 0.5))
    d += elm.Capacitor().at((2.0, 0.5)).left().to((1.0, 0.5)).label("$C_1$", loc="bottom")
    d += elm.Line().at((1.0, 0.5)).left().to((0.9, 0.5))
    d += elm.Dot(open=True).at((0.9, 0.5))
    d += elm.Label().at((0.62, 0.5)).label("$v_i$")


def _diff_bias_circuit(d):
    """分压式偏置共射放大电路：标出算例参数。"""
    d += elm.Line().at((0.6, 3.8)).to((4.6, 3.8))
    d += elm.Label().at((1.1, 4.08)).label("$V_{CC}$=12 V")
    d += elm.Resistor().at((1.4, 3.8)).down().to((1.4, 2.6)).label("$R_{B1}$=39 k$\\Omega$", loc="top")
    d += elm.Line().at((1.4, 2.6)).down().to((1.4, 1.5))
    d += elm.Dot().at((1.4, 1.5))
    d += elm.Resistor().at((1.4, 1.5)).down().to((1.4, 0.3)).label("$R_{B2}$=12 k$\\Omega$", loc="top")
    d += elm.Ground().at((1.4, 0.3))
    d += elm.Line().at((1.4, 1.5)).right().to((2.4, 1.5))
    q = d.add(elm.BjtNpn(circle=True).at((2.4, 1.5)).theta(0))
    d += elm.Line().at(q.absanchors["collector"]).up().to((3.15, 2.8))
    d += elm.Resistor().at((3.15, 2.8)).up().to((3.15, 3.8)).label("$R_C$=3 k$\\Omega$", loc="bottom")
    d += elm.Resistor().at(q.absanchors["emitter"]).down().to((3.15, -0.2)).label("$R_E$=3 k$\\Omega$", loc="top")
    d += elm.Ground().at((3.15, -0.2))
    d += elm.Dot().at((3.15, 2.5))
    d += elm.Capacitor().at((3.15, 2.5)).right().to((4.05, 2.5)).label("$C_2$", loc="top")
    d += elm.Line().at((4.05, 2.5)).right().to((4.3, 2.5))
    d += elm.Resistor().at((4.3, 2.5)).down().to((4.3, 1.0)).label("$R_L$=3 k$\\Omega$", loc="bottom")
    d += elm.Ground().at((4.3, 1.0))
    d += elm.Label().at((4.55, 2.5)).label("$v_o$")
    d += elm.Capacitor().at((0.1, 1.5)).right().to((1.0, 1.5)).label("$C_1$", loc="top")
    d += elm.Line().at((1.0, 1.5)).right().to((1.4, 1.5))
    d += elm.Dot(open=True).at((0.1, 1.5))
    d += elm.Label().at((-0.15, 1.5)).label("$v_i$")


def _darlington_npn_circuit(d):
    """NPN+NPN 达林顿：Q1 发射极驱动 Q2 基极，两集电极并在一起。"""
    q1 = d.add(elm.BjtNpn(circle=True).at((0.6, 1.5)).theta(0))
    q2 = d.add(elm.BjtNpn(circle=True).at((2.9, 1.5)).theta(0))
    e1 = q1.absanchors["emitter"]
    d += elm.Line().at(e1).down().to((e1[0], 0.35))
    d += elm.Line().at((e1[0], 0.35)).right().to((2.2, 0.35))
    d += elm.Line().at((2.2, 0.35)).up().to((2.2, 1.5))
    d += elm.Line().at((2.2, 1.5)).right().to(q2.absanchors["base"])
    c1, c2 = q1.absanchors["collector"], q2.absanchors["collector"]
    d += elm.Line().at(c1).up().to((c1[0], 2.9))
    d += elm.Line().at((c1[0], 2.9)).right().to((c2[0], 2.9))
    d += elm.Line().at(c2).up().to((c2[0], 2.9))
    d += elm.Dot().at((c2[0], 2.9))
    d += elm.Line().at((c2[0], 2.9)).up().to((c2[0], 3.25))
    d += elm.Dot(open=True).at((c2[0], 3.25))
    d += elm.Label().at((c2[0] + 0.22, 3.25)).label("C")
    d += elm.Line().at(q1.absanchors["base"]).left().to((0.15, 1.5))
    d += elm.Dot(open=True).at((0.15, 1.5))
    d += elm.Label().at((-0.08, 1.75)).label("B")
    e2 = q2.absanchors["emitter"]
    d += elm.Line().at(e2).down().to((e2[0], 0.3))
    d += elm.Dot(open=True).at((e2[0], 0.3))
    d += elm.Label().at((e2[0] + 0.22, 0.3)).label("E")
    d += elm.Label().at((0.28, 1.85)).label("$I_B$", color=PRIMARY)
    d += elm.Label().at((0.55, 2.55)).label("$I_{C1}=\\beta_1I_B$", color=PRIMARY)
    d += elm.Label().at((2.65, 2.55)).label("$I_{C2}=\\beta_2I_{C1}$", color=SECONDARY)


def _darlington_pnp_circuit(d):
    """NPN+PNP 互补复合（Sziklai）：Q1 集电极驱动 Q2 基极，等效为 NPN。"""
    q1 = d.add(elm.BjtNpn(circle=True).at((0.6, 1.5)).theta(0))
    q2 = d.add(elm.BjtPnp(circle=True).at((2.9, 1.5)).theta(0))
    c1 = q1.absanchors["collector"]
    d += elm.Line().at(c1).right().to((2.2, c1[1]))
    d += elm.Line().at((2.2, c1[1])).down().to((2.2, 1.5))
    d += elm.Line().at((2.2, 1.5)).right().to(q2.absanchors["base"])
    e1 = q1.absanchors["emitter"]
    d += elm.Line().at(e1).down().to((e1[0], 0.15))
    c2 = q2.absanchors["collector"]
    d += elm.Line().at(c2).down().to((c2[0], 0.5))
    d += elm.Line().at((c2[0], 0.5)).left().to((e1[0], 0.5))
    d += elm.Dot().at((e1[0], 0.5))
    d += elm.Dot(open=True).at((e1[0], 0.15))
    d += elm.Label().at((e1[0] + 0.3, 0.15)).label("E")
    d += elm.Line().at(q1.absanchors["base"]).left().to((0.15, 1.5))
    d += elm.Dot(open=True).at((0.15, 1.5))
    d += elm.Label().at((-0.08, 1.75)).label("B")
    e2 = q2.absanchors["emitter"]
    d += elm.Line().at(e2).up().to((e2[0], 2.8))
    d += elm.Dot(open=True).at((e2[0], 2.8))
    d += elm.Label().at((e2[0] + 0.22, 2.8)).label("C")
    d += elm.Label().at((0.28, 1.85)).label("$I_B$", color=PRIMARY)
    d += elm.Label().at((2.6, 3.05)).label("$I_C\\approx\\beta_1\\beta_2I_B$", color=SECONDARY)


def _h_param_circuit(d):
    """h 参数二端口模型：输入串 h_ie、h_re v_ce，输出并 h_fe i_b、1/h_oe。"""
    d += elm.Line().at((0.2, 2.6)).right().to((0.9, 2.6))
    d += elm.Resistor().at((0.9, 2.6)).right().to((2.0, 2.6)).label("$h_{ie}$", loc="top")
    d += elm.SourceControlledV().at((2.0, 2.6)).right().to((3.1, 2.6)).label("$h_{re}v_{ce}$", loc="top")
    d += elm.Line().at((3.1, 2.6)).right().to((4.2, 2.6))
    d += elm.Dot().at((4.2, 2.6))
    d += elm.SourceControlledI().at((4.2, 2.6)).down().to((4.2, 1.6)).label("$h_{fe}i_b$", loc="top")
    d += elm.Line().at((4.2, 1.6)).down().to((4.2, 0.0))
    d += elm.Line().at((4.2, 2.6)).right().to((5.2, 2.6))
    d += elm.Resistor().at((5.2, 2.6)).down().to((5.2, 0.0)).label("$1/h_{oe}$", loc="top")
    d += elm.Line().at((5.2, 2.6)).right().to((5.8, 2.6))
    d += elm.Line().at((0.2, 0.0)).right().to((5.8, 0.0))
    d += elm.Dot(open=True).at((0.2, 2.6))
    d += elm.Dot(open=True).at((0.2, 0.0))
    d += elm.Dot(open=True).at((5.8, 2.6))
    d += elm.Dot(open=True).at((5.8, 0.0))
    d += elm.Label().at((0.3, 2.9)).label("$i_b$")
    d += elm.Label().at((5.55, 2.9)).label("$i_c$")
    d += elm.Label().at((-0.05, 1.3)).label("$v_{be}$")
    d += elm.Label().at((6.0, 1.3)).label("$v_{ce}$")


def _leakage_cbo_circuit(d):
    """I_CBO：发射极开路，集电结反偏。"""
    q = d.add(elm.BjtNpn(circle=True).at((1.7, 1.2)).theta(0))
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.45, 0.3))
    d += elm.Dot(open=True).at((2.45, 0.3))
    d += elm.Label().at((2.65, 0.3)).label("E 开路")
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.45, 2.8))
    d += elm.Line().at((2.45, 2.8)).left().to((-0.5, 2.8))
    d += elm.Line().at(q.absanchors["base"]).left().to((-0.5, 1.2))
    d += elm.SourceV().at((-0.5, 1.2)).up().to((-0.5, 2.2)).label("$V_{CB}$", loc="top")
    d += elm.Line().at((-0.5, 2.2)).up().to((-0.5, 2.8))
    d += elm.Arrow().at((1.9, 2.8)).left().length(0.45).color(SECONDARY)
    d += elm.Label().at((1.75, 2.5)).label("$I_{CBO}$", color=SECONDARY)


def _leakage_ceo_circuit(d):
    """I_CEO：基极开路，集电极-发射极加电压。"""
    q = d.add(elm.BjtNpn(circle=True).at((1.7, 1.2)).theta(0))
    d += elm.Line().at(q.absanchors["base"]).left().to((1.1, 1.2))
    d += elm.Dot(open=True).at((1.1, 1.2))
    d += elm.Label().at((1.1, 1.55)).label("B 开路")
    d += elm.Line().at(q.absanchors["collector"]).up().to((2.45, 2.8))
    d += elm.Line().at((2.45, 2.8)).left().to((-0.5, 2.8))
    d += elm.SourceV().at((-0.5, 1.8)).up().to((-0.5, 2.8)).label("$V_{CE}$", loc="top")
    d += elm.Line().at((-0.5, 1.8)).down().to((-0.5, 0.4))
    d += elm.Line().at((-0.5, 0.4)).right().to((2.45, 0.4))
    d += elm.Line().at(q.absanchors["emitter"]).down().to((2.45, 0.4))
    d += elm.Arrow().at((1.9, 2.8)).left().length(0.45).color(SECONDARY)
    d += elm.Label().at((1.75, 2.5)).label("$I_{CEO}$", color=SECONDARY)


# ---------------------------------------------------------------------------
# 新图
# ---------------------------------------------------------------------------


def _npn_carrier(output_dir: Path | None) -> Path:
    """NPN 剖面与载流子流：E 注入、基区少量复合、C 收集；右图按 α=0.99、β=99 分配电流。"""
    import matplotlib.patches as mp

    fig, (ax, ax2) = panel_grid(2, width=4.8, height=3.8, width_ratios=[1.6, 1.0])

    ax.add_patch(mp.Rectangle((0.0, 0.0), 1.3, 2.4, facecolor="#BFD9F2", edgecolor="#666666", lw=0.8))
    ax.add_patch(mp.Rectangle((1.3, 0.0), 0.9, 2.4, facecolor="#F8D7D7", edgecolor="#666666", lw=0.8))
    ax.add_patch(mp.Rectangle((2.2, 0.0), 2.2, 2.4, facecolor="#DCEBFB", edgecolor="#666666", lw=0.8))
    ax.text(0.65, 2.1, "发射区 N+", ha="center", fontsize=9)
    ax.text(1.75, 2.1, "基区 P", ha="center", fontsize=9)
    ax.text(3.3, 2.1, "集电区 N", ha="center", fontsize=9)
    ax.text(1.75, 1.82, "很薄", ha="center", fontsize=7.5, color="#555555")
    ax.plot([1.3, 1.3], [0, 2.4], color=GREEN, lw=2.4, alpha=0.8)
    ax.plot([2.2, 2.2], [0, 2.4], color=SECONDARY, lw=2.4, alpha=0.8)
    ax.text(1.15, 2.62, "发射结 正偏", ha="center", fontsize=8.5, color=GREEN)
    ax.text(2.45, 2.62, "集电结 反偏", ha="center", fontsize=8.5, color=SECONDARY)
    # 电极接触
    ax.add_patch(mp.Rectangle((-0.14, 1.0), 0.14, 0.6, facecolor="#999999", edgecolor="none"))
    ax.add_patch(mp.Rectangle((1.55, -0.14), 0.4, 0.14, facecolor="#999999", edgecolor="none"))
    ax.add_patch(mp.Rectangle((4.4, 1.0), 0.14, 0.6, facecolor="#999999", edgecolor="none"))
    ax.text(-0.32, 1.3, "E", ha="center", va="center", fontsize=10)
    ax.text(1.75, -0.36, "B", ha="center", va="center", fontsize=10)
    ax.text(4.72, 1.3, "C", ha="center", va="center", fontsize=10)
    # 电子流：绝大多数穿过基区到达集电区
    ax.annotate("", xy=(4.3, 1.3), xytext=(0.2, 1.3),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=2.8))
    ax.text(2.55, 1.45, "电子流（绝大多数）", ha="center", fontsize=8.5, color=PRIMARY)
    ax.annotate("", xy=(1.75, 0.45), xytext=(1.75, 1.2),
                arrowprops=dict(arrowstyle="-|>", color=SECONDARY, lw=1.6))
    ax.text(1.75, 0.18, "少量复合", ha="center", fontsize=7.5, color=SECONDARY)
    ax.annotate("", xy=(0.75, 0.75), xytext=(1.25, 0.75),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.3))
    ax.text(0.78, 0.52, "空穴很少", ha="center", fontsize=7, color=ORANGE)
    ax.set_xlim(-0.5, 4.95)
    ax.set_ylim(-0.55, 2.85)
    ax.axis("off")
    ax.set_title("(a) NPN 剖面：发射结正偏注入，集电结反偏收集", fontsize=9.5)

    # (b) 电流分配：I_E = I_B + I_C（取 β=99，α=0.99）
    y = [2.2, 1.4, 0.6]
    vals = [100, 99, 1]
    cols = [SKY, PRIMARY, SECONDARY]
    ax2.barh(y, vals, height=0.55, color=cols)
    ax2.set_yticks(y, ["$I_E$", "$I_C$", "$I_B$"])
    ax2.text(102, 2.2, "100%（总量）", va="center", fontsize=8.5, color="#333333")
    ax2.text(102, 1.4, "99%：$\\alpha=I_C/I_E=0.99$", va="center", fontsize=8.5, color=PRIMARY)
    ax2.text(102, 0.6, "1%：$\\beta=I_C/I_B=99$", va="center", fontsize=8.5, color=SECONDARY)
    ax2.annotate("只占零头\n却是控制量", xy=(1.0, 0.6), xytext=(28, 0.05), fontsize=8, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.set_xlim(0, 175)
    ax2.set_ylim(0.0, 2.75)
    ax2.set_xlabel("相对 $I_E$ 的比例 (%)")
    ax2.grid(True, axis="x", ls="--")
    ax2.set_title("(b) 电流分配：$I_E=I_B+I_C$", fontsize=9.5)

    return save(fig, "2.3", "bjt-npn-carrier", output_dir)


def _input_char(output_dir: Path | None) -> Path:
    """输入特性：I_B 随 V_BE 指数上升；V_CE 从 1 V 增到 10 V 只把曲线右移约 15 mV。"""
    fig, (ax,) = panel_grid(1, width=6.6, height=3.8)
    v = np.linspace(0.42, 0.78, 500)
    ib_1 = 20.0 * np.exp((v - 0.700) / 0.026)
    ib_10 = 20.0 * np.exp((v - 0.715) / 0.026)
    ax.plot(v, ib_1, color=PRIMARY, lw=1.9, label="$V_{CE}$=1 V")
    ax.plot(v, ib_10, color=SECONDARY, lw=1.9, ls="--", label="$V_{CE}$=10 V")
    ax.annotate("门槛约 0.5~0.7 V：低于它几乎不导通", xy=(0.55, 0.5), xytext=(0.43, 13),
                fontsize=9, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9))
    ax.annotate("曲线右移约 15 mV：$V_{CE}>1$ V 后可忽略", xy=(0.715, 10), xytext=(0.44, 23),
                fontsize=9, color=SECONDARY, arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.set_xlim(0.42, 0.78)
    ax.set_ylim(0, 30)
    ax.set_xlabel("$V_{BE}$ (V)")
    ax.set_ylabel("$I_B$ ($\\mu$A)")
    ax.set_title("输入特性：像二极管一样指数上升，受 $V_{CE}$ 影响很小", fontsize=10)
    ax.grid(True, ls="--")
    ax.legend(loc="upper left", frameon=False)
    return save(fig, "2.3", "bjt-input-char", output_dir)


def _fixed_bias(output_dir: Path | None) -> Path:
    """固定偏置：电路 + 三个公式串成的计算链。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7)

    circuit(ax1, _fixed_bias_circuit)
    ax1.set_title("(a) 固定偏置电路：R_B 定 I_B，R_C 定 V_CE", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.5, 10)
    ax2.axis("off")
    boxes = [
        (8.2, "$I_B=(V_{CC}-V_{BE})/R_B$", "电源减去门槛 0.7 V，再被 R_B 限流", PRIMARY),
        (5.5, "$I_C=\\beta I_B$", "基极小电流被放大 $\\beta$ 倍", SECONDARY),
        (2.8, "$V_{CE}=V_{CC}-I_C R_C$", "电源减去 R_C 上的压降", GREEN),
    ]
    for yc, formula, note, c in boxes:
        ax2.add_patch(mp.FancyBboxPatch((0.4, yc - 0.78), 9.2, 1.56, boxstyle="round,pad=0.05",
                                        fc="#F7F9FC", ec=c, lw=1.2))
        ax2.text(0.75, yc + 0.32, formula, fontsize=10.5, color=c, va="center")
        ax2.text(0.75, yc - 0.38, note, fontsize=8.5, color="#444444", va="center")
    for y_top, y_bot in ((7.42, 6.28), (4.72, 3.58)):
        ax2.annotate("", xy=(5.0, y_bot), xytext=(5.0, y_top),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2))
    ax2.set_title("(b) 三个式子串成一条链", fontsize=10)

    return save(fig, "2.3", "bjt-fixed-bias", output_dir)


def _fixed_bias_qpoint(output_dir: Path | None) -> Path:
    """算一遍：固定偏置（V_CC=12 V、R_C=3 kΩ、β=100）负载线上的两个 Q 点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.8, width_ratios=[0.95, 1.3])

    circuit(ax1, _fixed_bias_circuit)
    ax1.set_title("(a) 固定偏置电路", fontsize=10)

    vce = np.linspace(0.0, 12.0, 600)
    beta = 100.0
    for ib_ua, c, ls in ((10.0, GREY, ":"), (20.0, GREY, ":"), (30.0, GREY, ":"),
                         (37.7, SECONDARY, "-"), (11.3, PRIMARY, "-")):
        ic = beta * ib_ua * 1e-3 * np.minimum(1.0, vce / 0.3)
        ax2.plot(vce, ic, color=c, lw=1.6, ls=ls, alpha=0.9 if c != GREY else 0.6)
    ax2.plot(vce, (12.0 - vce) / 3.0, color="#000000", lw=1.3, ls="--", label="直流负载线")
    ax2.axvspan(0.0, 0.3, color=GREY, alpha=0.2)
    ax2.text(0.45, 0.35, "饱和区", fontsize=8, color="#555555")
    ax2.plot([0.69], [3.77], "o", color=SECONDARY, ms=6, zorder=5)
    ax2.plot([8.61], [1.13], "o", color=PRIMARY, ms=6, zorder=5)
    ax2.annotate("$R_B$=300 k$\\Omega$：$I_B$=37.7 $\\mu$A\n$V_{CE}$=0.69 V，贴着饱和边界",
                 xy=(0.69, 3.77), xytext=(2.6, 4.02), fontsize=8.5, color=SECONDARY,
                 arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax2.annotate("$R_B$=1 M$\\Omega$：$I_B$=11.3 $\\mu$A\n$V_{CE}$=8.61 V，回到放大区中部",
                 xy=(8.61, 1.13), xytext=(2.4, 0.42), fontsize=8.5, color=PRIMARY,
                 arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax2.text(11.8, 3.9, "$I_B$=37.7 $\\mu$A", fontsize=8, color=SECONDARY, ha="right")
    ax2.text(11.8, 1.28, "$I_B$=11.3 $\\mu$A", fontsize=8, color=PRIMARY, ha="right")
    ax2.set_xlim(0, 12)
    ax2.set_ylim(0, 4.6)
    ax2.set_xlabel("$V_{CE}$ (V)")
    ax2.set_ylabel("$I_C$ (mA)")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) 同一条负载线，两个 R_B 给出两个 Q 点", fontsize=10)

    return save(fig, "2.3", "bjt-fixed-bias-q", output_dir)


def _collector_feedback(output_dir: Path | None) -> Path:
    """集电极反馈偏置：电路、负反馈因果链、三种偏置稳定程度对比。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2, ax3) = panel_grid(3, width=3.5, height=3.6, width_ratios=[1.0, 1.35, 0.9])

    circuit(ax1, _collector_feedback_circuit)
    ax1.set_title("(a) $R_B$ 接集电极", fontsize=10)

    ax2.set_xlim(0, 10.7)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    chain = [
        (8.9, "温度升高（或换到 $\\beta$ 更大的管子）", ORANGE),
        (7.0, "$I_C$ 增大", PRIMARY),
        (5.1, "$V_{CE}=V_{CC}-I_C R_C$ 下降", PRIMARY),
        (3.2, "$I_B=(V_{CE}-V_{BE})/R_B$ 随之减小", PRIMARY),
        (1.3, "$I_C=\\beta I_B$ 回落：漂移被压住", GREEN),
    ]
    for yc, text, c in chain:
        ax2.add_patch(mp.FancyBboxPatch((0.3, yc - 0.55), 8.5, 1.1, boxstyle="round,pad=0.04",
                                        fc="#F7F9FC", ec=c, lw=1.1))
        ax2.text(4.55, yc, text, ha="center", va="center", fontsize=8.5, color=c)
    for y_top, y_bot in ((8.35, 7.55), (6.45, 5.65), (4.55, 3.75), (2.65, 1.85)):
        ax2.annotate("", xy=(4.55, y_bot), xytext=(4.55, y_top),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1))
    ax2.annotate("", xy=(9.15, 7.0), xytext=(9.15, 1.3),
                 arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.3,
                                 connectionstyle="arc3,rad=-0.28"))
    ax2.text(9.95, 4.2, "负\n反\n馈", fontsize=8, color=GREEN, ha="center", va="center")
    ax2.set_title("(b) 负反馈因果链", fontsize=10)

    ax3.set_xlim(0, 1.75)
    ax3.set_ylim(-0.6, 2.6)
    items = [("固定偏置", 0.25, GREY, "漂移大"), ("集电极反馈", 0.6, PRIMARY, "较稳"),
             ("分压式", 1.0, GREEN, "最稳（$R_E$）")]
    for i, (name, val, c, note) in enumerate(items):
        y = 2.0 - i * 0.9
        ax3.barh([y], [val], height=0.5, color=c)
        ax3.text(0.02, y + 0.33, name, fontsize=8.5, color="#333333")
        ax3.text(val + 0.04, y, note, va="center", fontsize=8, color=c)
    ax3.set_yticks([])
    ax3.set_xticks([])
    ax3.set_title("(c) 稳定程度（定性）", fontsize=10)

    return save(fig, "2.3", "bjt-collector-feedback", output_dir)


def _temp_effect(output_dir: Path | None) -> Path:
    """温度影响：V_BE 约 -2 mV/°C、β 约 +0.5%/°C；I_CBO 每升 10°C 翻一倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)

    T = np.linspace(-40, 125, 300)
    vbe = 0.7 - 0.002 * (T - 25)
    beta = 100.0 * 1.005 ** (T - 25)
    ax1.plot(T, vbe, color=PRIMARY, lw=1.9, label="$V_{BE}$（左轴）")
    ax1.axvline(25, color=GREY, ls=":", lw=0.9)
    ax1.set_xlim(-40, 125)
    ax1.set_ylim(0.4, 0.85)
    ax1.set_xlabel("温度 ($^\\circ$C)")
    ax1.set_ylabel("$V_{BE}$ (V)", color=PRIMARY)
    ax1.tick_params(axis="y", colors=PRIMARY)
    ax1b = ax1.twinx()
    ax1b.plot(T, beta, color=SECONDARY, lw=1.9, ls="--", label="$\\beta$（右轴）")
    ax1b.set_ylabel("$\\beta$", color=SECONDARY)
    ax1b.tick_params(axis="y", colors=SECONDARY)
    ax1b.set_ylim(50, 200)
    ax1.text(-35, 0.45, "$V_{BE}$ 约 -2 mV/$^\\circ$C", fontsize=8.5, color=PRIMARY)
    ax1b.text(45, 158, "$\\beta$ 约 +0.5%/$^\\circ$C", fontsize=8.5, color=SECONDARY)
    ax1.set_title("(a) 升温：门槛降低、放大倍数变大", fontsize=10)
    ax1.grid(True, ls="--")

    icbo_na = 1.0 * 2 ** ((T - 25) / 10.0)
    ax2.semilogy(T, icbo_na, color=PURPLE, lw=1.9)
    ax2.axvline(25, color=GREY, ls=":", lw=0.9)
    ax2.plot([25], [1.0], "o", color=PURPLE, ms=5)
    ax2.annotate("25 $^\\circ$C：约 1 nA", xy=(25, 1.0), xytext=(-36, 0.12), fontsize=8.5, color=PURPLE,
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax2.annotate("125 $^\\circ$C：约 1000 nA\n每升 10 $^\\circ$C 翻一倍", xy=(125, 1024), xytext=(5, 250),
                 fontsize=8.5, color=PURPLE, arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.9))
    ax2.text(-36, 1500, "$I_{CEO}=(1+\\beta)I_{CBO}$：再乘 $(1+\\beta)$", fontsize=8.5, color="#333333")
    ax2.set_xlim(-40, 125)
    ax2.set_ylim(0.03, 4000)
    ax2.set_yticks([0.1, 1, 10, 100, 1000], ["0.1", "1", "10", "100", "1000"])
    ax2.set_xlabel("温度 ($^\\circ$C)")
    ax2.set_ylabel("$I_{CBO}$ (nA，对数)")
    ax2.grid(True, which="both", ls="--")
    ax2.set_title("(b) 漏电：随温度指数增长", fontsize=10)

    return save(fig, "2.3", "bjt-temperature", output_dir)


def _h_param(output_dir: Path | None) -> Path:
    """h 参数模型：二端口电路与两个方程、四个参数的对应。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.6, width_ratios=[1.15, 1.0])

    circuit(ax1, _h_param_circuit)
    ax1.set_title("(a) h 参数二端口模型", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(0.3, 9.3, "输入回路", fontsize=9.5, color=PRIMARY, va="center")
    ax2.text(0.3, 8.5, "$v_{be}=h_{ie}i_b+h_{re}v_{ce}$", fontsize=10, color=PRIMARY, va="center")
    ax2.text(0.6, 7.6, "$h_{ie}$：输入电阻（k$\\Omega$ 级）", fontsize=8.5, color="#333333", va="center")
    ax2.text(0.6, 6.9, "$h_{re}$：输出对输入的电压反馈，约 $10^{-4}$，常忽略", fontsize=8.5,
             color="#333333", va="center")
    ax2.text(0.3, 5.4, "输出回路", fontsize=9.5, color=SECONDARY, va="center")
    ax2.text(0.3, 4.6, "$i_c=h_{fe}i_b+h_{oe}v_{ce}$", fontsize=10, color=SECONDARY, va="center")
    ax2.text(0.6, 3.7, "$h_{fe}=\\beta$：电流放大（几十到几百）", fontsize=8.5, color="#333333", va="center")
    ax2.text(0.6, 3.0, "$h_{oe}$：输出导纳（$\\mu$S 级，常忽略，$1/h_{oe}$ 很大）", fontsize=8.5,
             color="#333333", va="center")
    ax2.text(0.3, 1.4, "四个参数都在工作点附近测得，\n所以 h 参数只对这个小信号范围有效",
             fontsize=8.5, color="#555555", va="center")
    ax2.set_title("(b) 方程里的参数对应哪个元件", fontsize=10)

    return save(fig, "2.3", "bjt-h-param", output_dir)


def _common_collector(output_dir: Path | None) -> Path:
    """共集（射极跟随器）：电路 + 同相跟随波形 + 阻抗特点。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7, width_ratios=[1.15, 1.0])

    circuit(ax1, _common_collector_circuit)
    ax1.set_title("(a) 共集：集电极接 $V_{CC}$（交流地），输出从发射极取", fontsize=9.5)

    t = np.linspace(0, 2, 400)
    ax2.plot(t, np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8, label="$v_i$")
    ax2.plot(t, 0.98 * np.sin(2 * np.pi * t), color=SECONDARY, lw=1.8, ls="--",
             label="$v_o$（约 0.98 倍）")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-2.3, 1.55)
    ax2.text(0.05, -1.35, "$R_i$ 高：几十 k$\\Omega$ 到 M$\\Omega$\n$R_o$ 低：几 $\\Omega$ 到几十 $\\Omega$",
             fontsize=8.5, color="#333333")
    ax2.set_xlabel("时间（周期数）")
    ax2.set_ylabel("归一化幅度")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax2.set_title("(b) 同相、幅度$\\approx$1：电压跟随，只做阻抗变换", fontsize=10)

    return save(fig, "2.3", "bjt-common-collector", output_dir)


def _common_base(output_dir: Path | None) -> Path:
    """共基：电路 + 同相放大波形 + 低输入电阻、高输出电阻、高频好。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.4, height=3.7, width_ratios=[1.15, 1.0])

    circuit(ax1, _common_base_circuit)
    ax1.set_title("(a) 共基：基极接地（交流地），输入在发射极、输出在集电极", fontsize=9.5)

    t = np.linspace(0, 2, 400)
    ax2.plot(t, np.sin(2 * np.pi * t), color=PRIMARY, lw=1.8, label="$v_i$（归一化）")
    ax2.plot(t, 0.95 * np.sin(2 * np.pi * t), color=SECONDARY, lw=1.8, ls="--",
             label="$v_o$（归一化，实际放大几十倍）")
    ax2.axhline(0, color=GREY, lw=0.8)
    ax2.set_xlim(0, 2)
    ax2.set_ylim(-2.5, 1.85)
    ax2.text(0.05, 1.55, "同相（相位差 $0^\\circ$）", fontsize=8.5, color="#333333")
    ax2.text(0.05, -1.35, "$R_i$ 低：几 $\\Omega$ 到几十 $\\Omega$\n$R_o$ 高：几十 k$\\Omega$ 到 M$\\Omega$\n高频好：基极接地，无密勒倍增",
             fontsize=8.5, color="#333333")
    ax2.set_xlabel("时间（周期数）")
    ax2.set_ylabel("归一化幅度")
    ax2.grid(True, ls="--")
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    ax2.set_title("(b) 同相放大，高频特性最好", fontsize=10)

    return save(fig, "2.3", "bjt-common-base", output_dir)


def _diff_bias_example(output_dir: Path | None) -> Path:
    """算一遍：分压式偏置共射电路与计算链（Q 点 0.707 mA / 7.76 V，A_v=-40.3）。"""
    import matplotlib.patches as mp

    fig, (ax1, ax2) = panel_grid(2, width=4.8, height=3.9, width_ratios=[1.15, 1.0])

    circuit(ax1, _diff_bias_circuit)
    ax1.set_title("(a) 分压式偏置共射放大电路", fontsize=10)

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.4, 10)
    ax2.axis("off")
    boxes = [
        (8.3, "① 静态工作点", [
            "$V_B=12/(39+12)\\times12=2.82$ V",
            "$I_E=(2.82-0.7)/3\\mathrm{k}=0.707$ mA，$I_C\\approx I_E$",
            "$V_{CE}=12-0.707\\times3-0.707\\times3=7.76$ V",
        ], PRIMARY),
        (5.3, "② 小信号参数", [
            "$r_{be}=101\\times26\\mathrm{mV}/0.707\\mathrm{mA}=3.72$ k$\\Omega$",
            "$R_L'=3\\mathrm{k}\\parallel3\\mathrm{k}=1.5$ k$\\Omega$",
        ], SECONDARY),
        (2.4, "③ 动态指标", [
            "$A_v=-100\\times1.5\\mathrm{k}/3.72\\mathrm{k}=-40.3$（反相）",
            "$R_i=9.18\\mathrm{k}\\parallel3.72\\mathrm{k}=2.65$ k$\\Omega$",
            "$R_o\\approx R_C=3$ k$\\Omega$",
        ], GREEN),
    ]
    for yc, title, lines, c in boxes:
        ax2.add_patch(mp.FancyBboxPatch((0.3, yc - 1.25), 9.4, 2.5, boxstyle="round,pad=0.05",
                                        fc="#F7F9FC", ec=c, lw=1.2))
        ax2.text(0.65, yc + 0.85, title, fontsize=9.5, color=c, va="center")
        for i, line in enumerate(lines):
            ax2.text(0.9, yc + 0.25 - i * 0.62, line, fontsize=8.5, color="#333333", va="center")
    for y_top, y_bot in ((7.05, 6.55), (4.05, 3.65)):
        ax2.annotate("", xy=(5.0, y_bot), xytext=(5.0, y_top),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1))
    ax2.set_title("(b) 从 Q 点到动态指标的计算链", fontsize=10)

    return save(fig, "2.3", "bjt-diff-bias-example", output_dir)


def _config_compare(output_dir: Path | None) -> Path:
    """三种组态对比：共射取算例数值，共集/共基取正文第 8 节表格的典型量级。"""
    fig, (ax,) = panel_grid(1, width=7.6, height=3.8)
    cats = ["共射", "共集（跟随器）", "共基"]
    metrics = [
        ("$|A_v|$", [40.0, 1.0, 40.0], PRIMARY),
        ("$R_i$ ($\\Omega$)", [2650.0, 100000.0, 30.0], SECONDARY),
        ("$R_o$ ($\\Omega$)", [3000.0, 30.0, 100000.0], GREEN),
    ]
    x = np.arange(3)
    w = 0.26
    for i, (name, vals, c) in enumerate(metrics):
        xs = x + (i - 1) * w
        ax.bar(xs, vals, width=w, color=c, label=name)
        for xi, v in zip(xs, vals):
            if v >= 1000:
                txt = ("%.2f" % (v / 1000.0)).rstrip("0").rstrip(".") + "k"
            elif v < 10:
                txt = "%.1g" % v
            else:
                txt = "%.0f" % v
            ax.text(xi, v * 1.18, txt, ha="center", fontsize=8, color=c)
    ax.set_yscale("log")
    ax.set_ylim(0.5, 1e7)
    ax.set_xlim(-0.55, 2.55)
    ax.set_xticks(x, cats)
    ax.set_ylabel("数值（对数刻度）")
    ax.grid(True, axis="y", ls="--")
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=8.5)
    notes = ["反相、增益高\n输入/输出电阻中等\n高频差", "同相、增益约 1\n输入电阻高、输出电阻低\n用于阻抗变换",
             "同相、增益高\n输入电阻低、输出电阻高\n高频好"]
    for xi, note in zip(x, notes):
        ax.text(xi, -0.16, note, transform=ax.get_xaxis_transform(), ha="center", va="top",
                fontsize=8, color="#333333")
    ax.set_title("三种组态对比：增益无量纲，电阻单位为 $\\Omega$（对数刻度）", fontsize=10)
    return save(fig, "2.3", "bjt-config-compare", output_dir)


def _darlington(output_dir: Path | None) -> Path:
    """达林顿（NPN+NPN）与互补复合（NPN+PNP）：电流接力、V_BE 与饱和压降的差别。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.7)

    circuit(ax1, _darlington_npn_circuit)
    lo, hi = ax1.get_ylim()
    ax1.set_ylim(lo - 0.55, hi)
    ax1.text(2.15, lo - 0.3, "$\\beta_D=\\beta_1\\beta_2$：$V_{BE}$ 叠成约 1.4 V，饱和压降较大",
             ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("(a) NPN+NPN 达林顿：两管电流接力", fontsize=10)

    circuit(ax2, _darlington_pnp_circuit)
    lo, hi = ax2.get_ylim()
    ax2.set_ylim(lo - 0.55, hi)
    ax2.text(2.15, lo - 0.3, "等效为 NPN：$V_{BE}\\approx0.7$ V，饱和压降小",
             ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("(b) NPN+PNP 互补复合：等效 NPN", fontsize=10)

    return save(fig, "2.3", "bjt-darlington", output_dir)


def _soa(output_dir: Path | None) -> Path:
    """SOA：I_CM=2 A、P_CM=10 W、V_(BR)CEO=60 V 与二次击穿围成直流边界；虚线为 50 W 脉冲边界。"""
    fig, (ax,) = panel_grid(1, width=7.4, height=4.2)
    v = np.logspace(np.log10(0.3), np.log10(60.0), 500)
    i_dc = np.where(v <= 5.0, 2.0, np.where(v <= 15.0, 10.0 / v, (10.0 / 15.0) * (v / 15.0) ** -2.5))
    i_pulse = np.where(v <= 25.0, 2.0, 50.0 / v)
    ax.fill_between(v, 0.01, i_dc, color=PRIMARY, alpha=0.14, lw=0)
    ax.loglog(v, i_dc, color=PRIMARY, lw=2.4, label="直流边界")
    ax.loglog(v, i_pulse, color=ORANGE, lw=1.6, ls="--", label="脉冲边界（50 W）")
    ax.axvline(60.0, color=SECONDARY, lw=1.8)
    ax.text(68.0, 1.5, "$V_{(BR)CEO}$\n=60 V", fontsize=8.5, color=SECONDARY)
    ax.text(0.55, 2.6, "$I_{CM}$=2 A", fontsize=8.5, color=PRIMARY)
    ax.annotate("$P_{CM}$=10 W：$I_CV_{CE}$ 为常数", xy=(9.0, 10.0 / 9.0), xytext=(0.4, 0.25),
                fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.annotate("二次击穿：高电压下允许电流更小", xy=(35.0, (10.0 / 15.0) * (35.0 / 15.0) ** -2.5),
                xytext=(3.0, 0.03), fontsize=8.5, color=PRIMARY,
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=0.9))
    ax.text(28.0, 3.2, "脉冲：短时间功耗上限放宽", fontsize=8.5, color=ORANGE)
    ax.plot([10.0], [0.3], "o", color=GREEN, ms=7, zorder=5)
    ax.annotate("静态 Q 点：必须落在阴影内", xy=(10.0, 0.3), xytext=(0.4, 0.055),
                fontsize=8.5, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.set_xlim(0.3, 200)
    ax.set_ylim(0.01, 6)
    ax.set_yticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    ax.set_xticks([0.3, 1, 10, 100], ["0.3", "1", "10", "100"])
    ax.set_xlabel("$V_{CE}$ (V，对数)")
    ax.set_ylabel("$I_C$ (A，对数)")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("安全工作区：电流、功耗、电压三道边界，再加二次击穿", fontsize=10)
    return save(fig, "2.3", "bjt-soa", output_dir)


def _ft_curve(output_dir: Path | None) -> Path:
    """|β| 随频率下降：β0=100、f_β=100 kHz，则 f_T≈β0·f_β=10 MHz。"""
    fig, (ax,) = panel_grid(1, width=7.2, height=4.0)
    beta0, f_beta = 100.0, 1e5
    f = np.logspace(3, 8, 600)
    mag = beta0 / np.sqrt(1.0 + (f / f_beta) ** 2)
    ax.loglog(f, mag, color=PRIMARY, lw=2.2, label="$|\\beta|$（电流放大倍数）")
    ax.axhline(beta0, color=GREY, ls=":", lw=0.9)
    ax.axhline(1.0, color=GREY, ls=":", lw=0.9)
    f_t = beta0 * f_beta
    ax.loglog([f_beta, f_t], [beta0, 1.0], ls="--", color=ORANGE, lw=1.4)
    ax.plot([f_beta], [beta0 / np.sqrt(2)], "o", color=SECONDARY, ms=6)
    ax.annotate("$f_\\beta$：降到 $0.707\\beta_0$（-3 dB）", xy=(f_beta, beta0 / np.sqrt(2)),
                xytext=(1.5e3, 9.0), fontsize=9, color=SECONDARY,
                arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.9))
    ax.plot([f_t], [1.0], "o", color=GREEN, ms=6)
    ax.annotate("$f_T$：降到 1", xy=(f_t, 1.0), xytext=(1.5e7, 3.5), fontsize=9, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    ax.text(1.1e3, 130, "$\\beta_0$=100", fontsize=9, color="#555555")
    ax.text(2.0e5, 0.62, "$|\\beta|=1$", fontsize=9, color="#555555")
    ax.text(1.4e3, 1.6, "$f_T\\approx\\beta_0f_\\beta=100\\times100$ kHz = 10 MHz",
            fontsize=9, color="#333333")
    ax.text(1.2e6, 14, "斜率 -20 dB/dec\n频率每升 10 倍，$|\\beta|$ 降 10 倍", fontsize=8.5, color=ORANGE)
    ax.set_xlim(1e3, 1e8)
    ax.set_ylim(0.5, 300)
    ax.set_yticks([1, 10, 100], ["1", "10", "100"])
    ax.set_xlabel("频率 (Hz，对数)")
    ax.set_ylabel("$|\\beta|$（对数）")
    ax.grid(True, which="both", ls="--")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_title("电流放大倍数随频率下降：$f_\\beta$ 与 $f_T$", fontsize=10)
    return save(fig, "2.3", "bjt-ft-curve", output_dir)


def _beta_alpha(output_dir: Path | None) -> Path:
    """α 与 β 的换算：β 很大时 α 才接近 1；α 只差 1%，β 可以翻倍。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.7, height=3.6)

    b = np.linspace(1.0, 300.0, 400)
    alpha = b / (1.0 + b)
    ax1.plot(b, alpha, color=PRIMARY, lw=1.9)
    ax1.axhline(1.0, color=GREY, ls=":", lw=0.9)
    for bb in (50.0, 100.0, 200.0):
        aa = bb / (1.0 + bb)
        ax1.plot([bb], [aa], "o", color=SECONDARY, ms=5)
    ax1.text(20, 0.72, "$\\beta$=50 $\\to$ $\\alpha$=0.980\n$\\beta$=100 $\\to$ $\\alpha$=0.990\n$\\beta$=200 $\\to$ $\\alpha$=0.995",
             fontsize=8.5, color=SECONDARY)
    ax1.set_xlim(0, 300)
    ax1.set_ylim(0.5, 1.03)
    ax1.set_xlabel("$\\beta$")
    ax1.set_ylabel("$\\alpha$")
    ax1.grid(True, ls="--")
    ax1.set_title("(a) $\\alpha=\\beta/(1+\\beta)$：$\\beta$ 越大越贴近 1", fontsize=10)

    a = np.linspace(0.90, 0.997, 500)
    b2 = a / (1.0 - a)
    ax2.plot(a, b2, color=PRIMARY, lw=1.9)
    for aa, dx, dy in ((0.98, 0.902, 60), (0.99, 0.912, 120), (0.995, 0.925, 175)):
        ax2.plot([aa], [aa / (1.0 - aa)], "o", color=SECONDARY, ms=5)
        ax2.annotate("%.3f $\\to$ %.0f" % (aa, aa / (1.0 - aa)), xy=(aa, aa / (1.0 - aa)),
                     xytext=(dx, dy), fontsize=8.5, color=SECONDARY,
                     arrowprops=dict(arrowstyle="->", color=SECONDARY, lw=0.8))
    ax2.set_xlim(0.90, 0.997)
    ax2.set_ylim(0, 220)
    ax2.set_xlabel("$\\alpha$")
    ax2.set_ylabel("$\\beta$")
    ax2.grid(True, ls="--")
    ax2.set_title("(b) $\\beta=\\alpha/(1-\\alpha)$：$\\alpha$ 靠近 1 时急剧变大", fontsize=10)

    return save(fig, "2.3", "bjt-alpha-beta", output_dir)


def _leakage(output_dir: Path | None) -> Path:
    """I_CBO 与 I_CEO 的测量接法：取 β=100、I_CBO=1 nA，则 I_CEO≈101 nA。"""
    fig, (ax1, ax2) = panel_grid(2, width=4.6, height=3.5)

    circuit(ax1, _leakage_cbo_circuit)
    lo, hi = ax1.get_ylim()
    ax1.set_ylim(lo - 0.55, hi)
    ax1.text(1.4, lo - 0.3, "发射极开路：集电结反偏，只有很小的 $I_{CBO}$",
             ha="center", fontsize=8.5, color="#333333")
    ax1.set_title("(a) $I_{CBO}$：发射极开路（nA 级）", fontsize=10)

    circuit(ax2, _leakage_ceo_circuit)
    lo, hi = ax2.get_ylim()
    ax2.set_ylim(lo - 0.55, hi)
    ax2.text(1.4, lo - 0.3, "$I_{CEO}=(1+\\beta)I_{CBO}$：$\\beta$=100 时大 101 倍",
             ha="center", fontsize=8.5, color="#333333")
    ax2.set_title("(b) $I_{CEO}$：基极开路，穿透电流更大", fontsize=10)

    return save(fig, "2.3", "bjt-leakage", output_dir)


def build(output_dir: Path | None = None) -> list[Path]:
    return [
        _output_config(output_dir),
        _npn_carrier(output_dir),
        _input_char(output_dir),
        _fixed_bias(output_dir),
        _fixed_bias_qpoint(output_dir),
        _collector_feedback(output_dir),
        _temp_effect(output_dir),
        _h_param(output_dir),
        _common_collector(output_dir),
        _common_base(output_dir),
        _diff_bias_example(output_dir),
        _config_compare(output_dir),
        _darlington(output_dir),
        _soa(output_dir),
        _ft_curve(output_dir),
        _beta_alpha(output_dir),
        _leakage(output_dir),
    ]
