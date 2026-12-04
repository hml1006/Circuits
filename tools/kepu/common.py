"""kepu 图示工具链的公共配置。

所有绘图脚本共用：中文字体、Okabe-Ito 配色、SVG 输出路径与去时间戳设置。
仓库根目录由本文件位置推导，不依赖当前工作目录。
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"

FONT_FAMILY = "WenQuanYi Zen Hei"
FONT_FALLBACK = "DejaVu Sans"
FONT_SIZE = 12
LINE_WIDTH = 1.6
GRID_COLOR = "#d9d9d9"
SVG_HASH_SALT = "kepu"

# Okabe-Ito 色盲友好配色
OKABE_ITO = {
    "black": "#000000",
    "orange": "#E69F00",
    "sky_blue": "#56B4E9",
    "bluish_green": "#009E73",
    "yellow": "#F0E442",
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "reddish_purple": "#CC79A7",
    "grey": "#999999",
}
PALETTE = list(OKABE_ITO.values())
PRIMARY = OKABE_ITO["blue"]
SECONDARY = OKABE_ITO["vermillion"]
ACCENT = OKABE_ITO["bluish_green"]


def setup_matplotlib():
    """应用全局 matplotlib 样式，返回 pyplot 模块。"""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.sans-serif": [FONT_FAMILY, FONT_FALLBACK],
            "font.family": "sans-serif",
            "axes.unicode_minus": False,
            "svg.fonttype": "none",
            "svg.hashsalt": SVG_HASH_SALT,
            "font.size": FONT_SIZE,
            "axes.titlesize": FONT_SIZE + 2,
            "axes.labelsize": FONT_SIZE,
            "xtick.labelsize": FONT_SIZE - 1,
            "ytick.labelsize": FONT_SIZE - 1,
            "legend.fontsize": FONT_SIZE - 1,
            "axes.linewidth": LINE_WIDTH * 0.75,
            "lines.linewidth": LINE_WIDTH,
            "lines.markersize": 5,
            "grid.color": GRID_COLOR,
            "grid.linewidth": 0.6,
            "grid.alpha": 0.8,
            "figure.dpi": 120,
            "savefig.bbox": "tight",
        }
    )
    return plt


def find_chapter(chapter_id: str) -> Path:
    """按 H1 标题 `# <chapter_id> ...` 定位章节 Markdown 文件。"""
    pattern = re.compile(rf"^#\s+{re.escape(chapter_id)}(?:\s|$)")
    matches = []
    for md in sorted(SRC.rglob("*.md")):
        with md.open(encoding="utf-8") as fh:
            for line in fh:
                if pattern.match(line.rstrip("\n")):
                    matches.append(md)
                    break
    if not matches:
        raise FileNotFoundError(
            f"未找到章节 {chapter_id!r}：src/**/*.md 中没有 H1 标题 `# {chapter_id} ...`"
        )
    if len(matches) > 1:
        listing = "\n".join(f"  - {p.relative_to(ROOT)}" for p in matches)
        raise RuntimeError(f"章节 {chapter_id!r} 匹配到多个文件：\n{listing}")
    return matches[0]


def _output_path(chapter_id: str, slug: str, output_dir: Path | None = None) -> Path:
    base = Path(output_dir) if output_dir is not None else find_chapter(chapter_id).parent / "images"
    base.mkdir(parents=True, exist_ok=True)
    return base / f"kepu-{slug}.svg"


def save_svg(fig, chapter_id: str, slug: str, output_dir: Path | None = None) -> Path:
    """保存 matplotlib 图为 `images/kepu-<slug>.svg`，去掉 Date 元数据。"""
    path = _output_path(chapter_id, slug, output_dir)
    fig.savefig(
        path,
        format="svg",
        bbox_inches="tight",
        metadata={"Date": None},
    )
    return path


def save_schemdraw(drawing, chapter_id: str, slug: str, output_dir: Path | None = None) -> Path:
    """用 schemdraw 保存 SVG，并确保中文可用。

    schemdraw 0.23 内部经 matplotlib 输出 SVG，会写入 dc:date；
    保存后删除该时间戳，保证重复生成时文件稳定。
    """
    path = _output_path(chapter_id, slug, output_dir)
    import matplotlib

    matplotlib.rcParams["svg.hashsalt"] = SVG_HASH_SALT
    drawing.config(fontsize=FONT_SIZE, font=FONT_FAMILY)
    drawing.save(str(path))
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\s*<dc:date>.*?</dc:date>", "", text, flags=re.S)
    path.write_text(text, encoding="utf-8")
    return path


def save_dot(dot_source: str, chapter_id: str, slug: str, output_dir: Path | None = None) -> Path:
    """把 Graphviz 源码渲染为 SVG（调用系统 dot）。"""
    path = _output_path(chapter_id, slug, output_dir)
    source = _with_dot_fonts(dot_source)
    result = subprocess.run(
        ["dot", "-Tsvg", "-o", str(path)],
        input=source,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"dot 渲染失败（{chapter_id}/{slug}）：\n{result.stderr.strip()}")
    return path


def _with_dot_fonts(dot_source: str) -> str:
    """在图的全局属性中注入中文字体，避免每个节点重复书写。"""
    if "fontname" in dot_source:
        return dot_source
    brace = dot_source.find("{")
    if brace == -1:
        raise ValueError("dot 源码缺少 `{`，无法注入字体属性")
    attrs = (
        f'\n  graph [fontname="{FONT_FAMILY}"];\n'
        f'  node [fontname="{FONT_FAMILY}"];\n'
        f'  edge [fontname="{FONT_FAMILY}"];'
    )
    return dot_source[: brace + 1] + attrs + dot_source[brace + 1 :]


def _check_font() -> bool:
    from matplotlib import font_manager

    names = {f.name for f in font_manager.fontManager.ttflist}
    return FONT_FAMILY in names


if __name__ == "__main__":
    from matplotlib import font_manager

    print(f"仓库根：{ROOT}")
    names = sorted({f.name for f in font_manager.fontManager.ttflist})
    print(f"可用字体（{len(names)}）：{', '.join(names)}")
    print(f"中文字体 {FONT_FAMILY!r}：{'可用' if _check_font() else '缺失，回退 ' + FONT_FALLBACK}")
    for cid in ("1.24", "2.27", "4.31"):
        try:
            print(f"  {cid} -> {find_chapter(cid).relative_to(ROOT)}")
        except (FileNotFoundError, RuntimeError) as exc:
            print(f"  {cid} -> 错误：{exc}")
