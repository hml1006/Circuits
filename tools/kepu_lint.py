#!/usr/bin/env python3
"""公式密集章节科普化改造检查工具。

仅使用 Python 标准库，提供两个能力：

* ``--list``：按“独立公式块 >= 10 或行内公式 >= 80”筛出目标章节，
  并补入 5.4 离散傅里叶变换（DFT），输出仓库相对路径。
* ``--check``：逐章检查科普化体例、配图与图片链接，输出 PASS/FAIL 报告。
* ``--list-rest``：列出 94 章之外的全部正文章节。
* ``--check-rest``：按自适应规则检查剩余章节的科普化体例与配图。

示例::

    venv/bin/python tools/kepu_lint.py --list
    venv/bin/python tools/kepu_lint.py --check
    venv/bin/python tools/kepu_lint.py --check --report /tmp/kepu-lint.txt
    venv/bin/python tools/kepu_lint.py --list-rest
    venv/bin/python tools/kepu_lint.py --check-rest --report /tmp/kepu-rest-lint.txt
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"

# 这些页面虽然也是 Markdown，但不是章节正文。
SKIP_PATHS = {
    "src/README.md",
    "src/SUMMARY.md",
    "src/学习路线.md",
}

# 核心漏网页，理解数字频谱的关键入口，人工补入目标清单。
EXTRA_CHAPTERS = [
    "src/05-信号、通信与控制/数字信号处理/5.4-离散傅里叶变换-DFT.md",
]

# 参考页不是章节正文，不参与剩余章节检查。
REFERENCE_PAGES = {
    "src/06-专题与实战/专题/6.8-术语表.md",
    "src/06-专题与实战/专题/6.9-参考文献与延伸阅读.md",
    "src/06-专题与实战/专题/6.10-主题索引.md",
}

DISPLAY_THRESHOLD = 10
INLINE_THRESHOLD = 80
LARGE_DISPLAY_THRESHOLD = 30

FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")
H1_RE = re.compile(r"^#(?!#)\s+(.*)$")
H2_RE = re.compile(r"^##(?!#)\s+(.*)$")
NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)")
DISPLAY_RE = re.compile(r"\$\$(.*?)\$\$", re.S)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]*)\)")
KEPU_IMAGE_RE = re.compile(r"images/kepu-[^)\s\"']+\.svg")
BULLET_RE = re.compile(r"^\s*[-*+]\s+")

MISCONCEPTION_HEADING = "常见误区"
SUMMARY_HEADING = "用一句话说清本章"


# ---------------------------------------------------------------------------
# Markdown 解析辅助
# ---------------------------------------------------------------------------


def mask_fenced_code(text: str) -> str:
    """把 ``` / ~~~ 围栏代码块替换为空行，保留行号。

    代码块里出现的 ``$``、``##`` 等不应参与公式统计与体例检查。
    """
    output: List[str] = []
    fence_char: Optional[str] = None
    fence_len = 0

    for line in text.splitlines(keepends=True):
        if fence_char is None:
            match = FENCE_OPEN_RE.match(line)
            if match:
                marker = match.group(1)
                fence_char = marker[0]
                fence_len = len(marker)
                output.append("\n" if line.endswith("\n") else "")
                continue
            output.append(line)
        else:
            match = FENCE_CLOSE_RE.match(line)
            if (
                match
                and match.group(1)[0] == fence_char
                and len(match.group(1)) >= fence_len
            ):
                fence_char = None
                fence_len = 0
            output.append("\n" if line.endswith("\n") else "")

    return "".join(output)


def count_math(text: str) -> Tuple[int, int]:
    """统计围栏代码块之外的独立公式块对数与行内公式个数。"""
    masked = mask_fenced_code(text)
    display_matches = list(DISPLAY_RE.finditer(masked))
    display_count = len(display_matches)

    # 去掉独立公式后，再按行统计成对的单个 $。
    def _blank(match: re.Match[str]) -> str:
        return "\n" * match.group(0).count("\n")

    rest = DISPLAY_RE.sub(_blank, masked).replace("$$", "")
    inline_count = sum(line.count("$") // 2 for line in rest.splitlines())
    return display_count, inline_count


def first_h1(masked_text: str) -> Optional[str]:
    for line in masked_text.splitlines():
        match = H1_RE.match(line)
        if match:
            return match.group(1).strip()
    return None


def h2_sections(masked_text: str) -> List[Tuple[str, str]]:
    """返回 (标题, 正文) 列表；正文不含该 H2 标题本身。"""
    sections: List[Tuple[str, str]] = []
    title: Optional[str] = None
    body: List[str] = []

    def flush() -> None:
        nonlocal title, body
        if title is not None:
            sections.append((title, "\n".join(body)))
        title = None
        body = []

    for line in masked_text.splitlines():
        match = H2_RE.match(line)
        if match:
            flush()
            title = match.group(1).strip()
            continue
        if title is not None and H1_RE.match(line):
            # H2 小节包含其下所有 H3–H6 子节；只在遇到 H1 时提前结束。
            flush()
            continue
        if title is not None:
            body.append(line)
    flush()
    return sections


def find_section(sections: List[Tuple[str, str]], heading: str) -> Optional[str]:
    for title, body in sections:
        normalized = title.strip().rstrip("：:")
        if normalized == heading:
            return body
    return None


def count_bullets(body: str) -> int:
    return sum(1 for line in body.splitlines() if BULLET_RE.match(line))


def chapter_number_from_filename(name: str) -> Optional[str]:
    match = NUMBER_RE.match(name)
    return match.group(1) if match else None


def number_tuple(value: Optional[str]) -> Optional[Tuple[int, ...]]:
    if not value:
        return None
    try:
        return tuple(int(part) for part in value.split("."))
    except ValueError:
        return None


def part_sort_key(rel_path: str) -> Tuple[int, str]:
    parts = rel_path.split("/")
    if len(parts) < 2:
        return (9999, rel_path)
    match = NUMBER_RE.match(parts[1])
    if match:
        return (int(match.group(1)), parts[1])
    return (9999, parts[1])


def chapter_sort_key(rel_path: str) -> Tuple[int, str, Tuple[int, ...], str]:
    part_num, part_name = part_sort_key(rel_path)
    chapter = chapter_number_from_filename(Path(rel_path).name)
    return (part_num, part_name, number_tuple(chapter) or (9999,), rel_path)


# ---------------------------------------------------------------------------
# 目标清单
# ---------------------------------------------------------------------------


def build_target_list() -> List[str]:
    """公式密集章清单。分类以 HEAD 版本（第一轮整改完成时）的公式计数为准，
    避免第二轮新增的白话/图注里的行内公式把“其余章”误划进公式密集清单。"""
    selected: List[str] = []

    for path in sorted(SRC_DIR.rglob("*.md")):
        rel_path = path.relative_to(ROOT).as_posix()
        if rel_path in SKIP_PATHS:
            continue
        text = git_head_text(rel_path)
        if text is None:
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
        display_count, inline_count = count_math(text)
        if display_count >= DISPLAY_THRESHOLD or inline_count >= INLINE_THRESHOLD:
            selected.append(rel_path)

    for rel_path in EXTRA_CHAPTERS:
        if (ROOT / rel_path).is_file() and rel_path not in selected:
            selected.append(rel_path)

    # 去重后按“篇目录 -> 章节号 -> 路径”自然排序。
    return sorted(set(selected), key=chapter_sort_key)


def build_rest_list() -> List[str]:
    """列出 94 章之外的全部正文章节（排除导航页与参考页）。"""
    excluded = set(build_target_list()) | SKIP_PATHS | REFERENCE_PAGES
    selected: List[str] = []
    for path in sorted(SRC_DIR.rglob("*.md")):
        rel_path = path.relative_to(ROOT).as_posix()
        if rel_path in excluded:
            continue
        selected.append(rel_path)
    return sorted(set(selected), key=chapter_sort_key)


# ---------------------------------------------------------------------------
# 逐章检查
# ---------------------------------------------------------------------------


def parse_image_target(raw: str) -> Optional[str]:
    """从 Markdown 图片链接的括号内容中解析目标路径。"""
    value = raw.strip()
    if not value:
        return None
    if value.startswith("<"):
        end = value.find(">")
        return value[1:end].strip() if end != -1 else value[1:].strip()
    # 去掉可选的 title：path "title" / path 'title'
    match = re.match(r"^(\S+)(?:\s+[\"'].*[\"'])?\s*$", value)
    return match.group(1) if match else value


def is_external_target(target: str) -> bool:
    lower = target.lower()
    return (
        lower.startswith(("http://", "https://", "data:", "mailto:", "//"))
        or target.startswith("#")
        or target.startswith("/")
    )


def resolve_image_path(chapter_path: Path, target: str) -> Path:
    clean = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
    return (chapter_path.parent / clean).resolve()


def image_references(text: str) -> List[str]:
    return [match.group(1) for match in IMAGE_RE.finditer(text)]


def git_head_text(rel_path: str) -> Optional[str]:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "show", "HEAD:" + rel_path],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    try:
        return result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return None


def check_chapter(rel_path: str) -> List[str]:
    """返回该章所有失败原因；空列表表示 PASS。"""
    path = ROOT / rel_path
    if not path.is_file():
        return ["文件不存在"]

    failures: List[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return ["文件无法读取：%s" % exc]

    masked = mask_fenced_code(text)
    display_count, inline_count = count_math(text)

    # 1. H1 编号与清单编号一致。
    expected_number = chapter_number_from_filename(path.name)
    h1 = first_h1(masked)
    if h1 is None:
        failures.append("缺少 H1 标题")
    else:
        match = NUMBER_RE.match(h1)
        h1_number = match.group(1) if match else None
        if h1_number is None:
            failures.append("H1 标题未以章节编号开头")
        elif number_tuple(h1_number) != number_tuple(expected_number):
            failures.append(
                "H1 编号 %s 与清单编号 %s 不一致" % (h1_number, expected_number)
            )

    # 2. 前 60 行内含“本章直觉导读”。
    first_60 = "\n".join(text.splitlines()[:60])
    if "本章直觉导读" not in first_60:
        failures.append("前 60 行缺少“本章直觉导读”")

    # 3. 每个含独立公式块的 H2 小节，首个 $$ 前要有直觉锚点。
    sections = h2_sections(masked)
    for title, body in sections:
        first_display = body.find("$$")
        if first_display == -1:
            continue
        prefix = body[:first_display]
        if "一句话直觉" not in prefix and "生活类比" not in prefix:
            failures.append(
                "H2“%s”的首个独立公式前缺少“一句话直觉”或“生活类比”" % title
            )

    # 4. 生活类比 >= 1。
    if masked.count("生活类比") < 1:
        failures.append("缺少“生活类比”（需 >= 1）")

    # 5. 符号导读 >= 2；display >= 30 时 >= 4。
    symbol_required = 4 if display_count >= LARGE_DISPLAY_THRESHOLD else 2
    symbol_count = masked.count("符号导读")
    if symbol_count < symbol_required:
        failures.append(
            "“符号导读”出现 %d 次，需 >= %d 次（display=%d）"
            % (symbol_count, symbol_required, display_count)
        )

    # 6. 算一遍 >= 1；display >= 30 时 >= 2。
    example_required = 2 if display_count >= LARGE_DISPLAY_THRESHOLD else 1
    example_count = masked.count("算一遍")
    if example_count < example_required:
        failures.append(
            "“算一遍”出现 %d 次，需 >= %d 次（display=%d）"
            % (example_count, example_required, display_count)
        )

    # 7. 常见误区小节存在，bullet 2–4 条。
    misconception_body = find_section(sections, MISCONCEPTION_HEADING)
    if misconception_body is None:
        failures.append("缺少“## 常见误区”小节")
    else:
        bullet_count = count_bullets(misconception_body)
        if not 2 <= bullet_count <= 4:
            failures.append(
                "“常见误区”bullet 数为 %d，需在 2–4 之间" % bullet_count
            )

    # 8. 用一句话说清本章小节存在，bullet 3–6 条。
    summary_body = find_section(sections, SUMMARY_HEADING)
    if summary_body is None:
        failures.append("缺少“## 用一句话说清本章”小节")
    else:
        bullet_count = count_bullets(summary_body)
        if not 3 <= bullet_count <= 6:
            failures.append(
                "“用一句话说清本章”bullet 数为 %d，需在 3–6 之间" % bullet_count
            )

    # 9. 新增 kepu SVG 数量。
    kepu_count = len(KEPU_IMAGE_RE.findall(masked))
    if kepu_count < 1:
        failures.append("正文未引用 images/kepu-*.svg（需 >= 1）")
    original_text = git_head_text(rel_path)
    original_masked = mask_fenced_code(original_text) if original_text is not None else masked
    original_images = image_references(original_masked)
    if len(original_images) <= 2 and kepu_count < 2:
        failures.append(
            "改造前图片引用仅 %d 张，需 >= 2 张 images/kepu-*.svg（当前 %d 张）"
            % (len(original_images), kepu_count)
        )

    # 10. 所有 Markdown 图片链接都能解析到存在的文件。
    broken: List[str] = []
    for raw_target in image_references(masked):
        target = parse_image_target(raw_target)
        if target is None or is_external_target(target):
            continue
        resolved = resolve_image_path(path, target)
        if not resolved.is_file():
            broken.append(target)
    if broken:
        failures.append("图片链接无法解析：%s" % "、".join(broken))

    return failures


def check_chapter_rest(rel_path: str) -> List[str]:
    """按自适应规则检查非公式密集章节；空列表表示 PASS。"""
    path = ROOT / rel_path
    if not path.is_file():
        return ["文件不存在"]

    failures: List[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return ["文件无法读取：%s" % exc]

    masked = mask_fenced_code(text)
    display_count, _inline_count = count_math(text)

    # 1. H1 编号与文件名编号一致。
    expected_number = chapter_number_from_filename(path.name)
    h1 = first_h1(masked)
    if h1 is None:
        failures.append("缺少 H1 标题")
    else:
        match = NUMBER_RE.match(h1)
        h1_number = match.group(1) if match else None
        if h1_number is None:
            failures.append("H1 标题未以章节编号开头")
        elif number_tuple(h1_number) != number_tuple(expected_number):
            failures.append(
                "H1 编号 %s 与文件名编号 %s 不一致" % (h1_number, expected_number)
            )

    # 2. 前 60 行内含“本章直觉导读”。
    first_60 = "\n".join(text.splitlines()[:60])
    if "本章直觉导读" not in first_60:
        failures.append("前 60 行缺少“本章直觉导读”")

    sections = h2_sections(masked)

    # 3. 一句话直觉：公式密集章逐小节检查，其余章全文至少 2 次。
    if display_count >= DISPLAY_THRESHOLD:
        for title, body in sections:
            first_display = body.find("$$")
            if first_display == -1:
                continue
            prefix = body[:first_display]
            if "一句话直觉" not in prefix and "生活类比" not in prefix:
                failures.append(
                    "H2“%s”的首个独立公式前缺少“一句话直觉”或“生活类比”" % title
                )
    else:
        intuition_count = masked.count("一句话直觉")
        if intuition_count < 2:
            failures.append(
                "“一句话直觉”出现 %d 次，需 >= 2 次（display=%d）"
                % (intuition_count, display_count)
            )

    # 4. 生活类比 >= 1。
    if masked.count("生活类比") < 1:
        failures.append("缺少“生活类比”（需 >= 1）")

    # 5. 符号导读 / 概念对照，按公式密度分级。
    symbol_count = masked.count("符号导读")
    if display_count >= LARGE_DISPLAY_THRESHOLD:
        if symbol_count < 4:
            failures.append(
                "“符号导读”出现 %d 次，需 >= 4 次（display=%d）"
                % (symbol_count, display_count)
            )
    elif display_count >= DISPLAY_THRESHOLD:
        if symbol_count < 2:
            failures.append(
                "“符号导读”出现 %d 次，需 >= 2 次（display=%d）"
                % (symbol_count, display_count)
            )
    else:
        anchor_count = symbol_count + masked.count("概念对照")
        if anchor_count < 1:
            failures.append(
                "“符号导读”与“概念对照”合计出现 %d 次，需 >= 1 次（display=%d）"
                % (anchor_count, display_count)
            )

    # 6. 算一遍 / 走一遍，按公式密度分级。
    example_count = masked.count("算一遍")
    if display_count >= LARGE_DISPLAY_THRESHOLD:
        if example_count < 2:
            failures.append(
                "“算一遍”出现 %d 次，需 >= 2 次（display=%d）"
                % (example_count, display_count)
            )
    elif display_count >= DISPLAY_THRESHOLD:
        if example_count < 1:
            failures.append(
                "“算一遍”出现 %d 次，需 >= 1 次（display=%d）"
                % (example_count, display_count)
            )
    else:
        walk_count = example_count + masked.count("走一遍")
        if walk_count < 1:
            failures.append(
                "“算一遍”与“走一遍”合计出现 %d 次，需 >= 1 次（display=%d）"
                % (walk_count, display_count)
            )

    # 7. 常见误区小节存在，bullet 2–4 条。
    misconception_body = find_section(sections, MISCONCEPTION_HEADING)
    if misconception_body is None:
        failures.append("缺少“## 常见误区”小节")
    else:
        bullet_count = count_bullets(misconception_body)
        if not 2 <= bullet_count <= 4:
            failures.append(
                "“常见误区”bullet 数为 %d，需在 2–4 之间" % bullet_count
            )

    # 8. 用一句话说清本章小节存在，bullet 3–6 条。
    summary_body = find_section(sections, SUMMARY_HEADING)
    if summary_body is None:
        failures.append("缺少“## 用一句话说清本章”小节")
    else:
        bullet_count = count_bullets(summary_body)
        if not 3 <= bullet_count <= 6:
            failures.append(
                "“用一句话说清本章”bullet 数为 %d，需在 3–6 之间" % bullet_count
            )

    # 9. 新增 kepu SVG 数量；原图较少时要求更多。
    kepu_count = len(KEPU_IMAGE_RE.findall(masked))
    if kepu_count < 1:
        failures.append("正文未引用 images/kepu-*.svg（需 >= 1）")
    original_text = git_head_text(rel_path)
    original_masked = (
        mask_fenced_code(original_text) if original_text is not None else masked
    )
    original_images = image_references(original_masked)
    if len(original_images) <= 2 and kepu_count < 2:
        failures.append(
            "改造前图片引用仅 %d 张，需 >= 2 张 images/kepu-*.svg（当前 %d 张）"
            % (len(original_images), kepu_count)
        )

    # 10. 所有 Markdown 图片链接都能解析到存在的文件。
    broken: List[str] = []
    for raw_target in image_references(masked):
        target = parse_image_target(raw_target)
        if target is None or is_external_target(target):
            continue
        resolved = resolve_image_path(path, target)
        if not resolved.is_file():
            broken.append(target)
    if broken:
        failures.append("图片链接无法解析：%s" % "、".join(broken))

    return failures


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def format_report(
    chapters: Iterable[str],
    checker: Callable[[str], List[str]] = check_chapter,
) -> Tuple[str, int, int]:
    lines: List[str] = []
    passed = 0
    failed = 0
    for rel_path in chapters:
        number = chapter_number_from_filename(Path(rel_path).name) or "?"
        problems = checker(rel_path)
        failures = [p for p in problems if not p.startswith("WARN ")]
        warnings = [p for p in problems if p.startswith("WARN ")]
        if failures:
            failed += 1
            lines.append("FAIL %s %s :: %s" % (number, rel_path, "；".join(failures + warnings)))
        else:
            passed += 1
            lines.append("PASS %s %s :: %s" % (number, rel_path, "；".join(warnings) if warnings else "全部检查通过"))
    lines.append("")
    lines.append(
        "汇总：共 %d 章，PASS %d，FAIL %d" % (passed + failed, passed, failed)
    )
    return "\n".join(lines) + "\n", passed, failed


# ---------------------------------------------------------------------------
# 图解 / 公式通俗化检查（第二轮整改）
# ---------------------------------------------------------------------------

H3_RE = re.compile(r"^###(?!#)\s+(.*)$")
DISPLAY_BLOCK_RE = re.compile(r"\$\$.*?\$\$", re.S)
KEPU_REF_RE = re.compile(r"!\[[^\]]*\]\(([^)]*kepu-[^)\s\"']+\.svg)\)")
PLAIN_MARK_RE = re.compile("一句话直觉|生活类比|白话翻译|变形说明|打个比方")
NON_CONTENT_RE = re.compile(
    r"^(\d+(\.\d+)*\.?\s*)?(引言|概述|小结|总结|常见误区|用一句话说清本章|自测清单|本章直觉导读|参考文献|扩展阅读|延伸阅读|思考题|习题|练习)"
)
EXAMPLE_RE = re.compile(r"^(算一遍|走一遍)")
MIN_FIG_SECTIONS = 4
FIG_RATIO_TARGET = 0.6
PLAIN_PASS = 0.8
PLAIN_FAIL = 0.5
MAX_NEW_RATIO = 0.4


def h3_sections(masked_text: str) -> List[Tuple[str, str, int]]:
    """按 H2 与 H3 切分，返回 (标题, 正文, 级别) 列表；H4 及以下归入所在 H3。"""
    sections: List[Tuple[str, str, int]] = []
    title: Optional[str] = None
    level = 2
    body: List[str] = []

    def flush() -> None:
        nonlocal title, body
        if title is not None:
            sections.append((title, "\n".join(body), level))
        title = None
        body = []

    for line in masked_text.splitlines():
        m2 = H2_RE.match(line)
        m3 = H3_RE.match(line)
        if m2 or m3:
            flush()
            level = 2 if m2 else 3
            title = (m2 or m3).group(1).strip()  # type: ignore[union-attr]
            continue
        if title is None:
            continue
        if H1_RE.match(line):
            flush()
            continue
        body.append(line)
    flush()
    return sections


def is_content_section(title: str) -> bool:
    return NON_CONTENT_RE.match(title.strip()) is None


def display_blocks(text: str) -> List[str]:
    """围栏代码块之外的全部独立公式块原文（用于与 HEAD 逐块比对）。"""
    return [m.group(0) for m in DISPLAY_BLOCK_RE.finditer(mask_fenced_code(text))]


def svg_problems(path: Path) -> List[str]:
    """SVG 必须可解析、无时间戳、无脚本。"""
    import xml.etree.ElementTree as ET

    problems: List[str] = []
    try:
        raw = path.read_bytes()
        ET.fromstring(raw)
    except ET.ParseError as exc:
        return ["不是合法 XML（%s）" % exc]
    text = raw.decode("utf-8", errors="replace")
    if "dc:date" in text:
        problems.append("含时间戳 dc:date")
    if "<script" in text:
        problems.append("含 <script>")
    return problems


def line_ratio_problem(rel_path: str) -> Optional[str]:
    """单章新增行占比不得超过 MAX_NEW_RATIO。"""
    head = git_head_text(rel_path)
    if head is None:
        return None
    work_lines = (ROOT / rel_path).read_text(encoding="utf-8").count("\n")
    head_lines = head.count("\n")
    if head_lines <= 0:
        return None
    ratio = (work_lines - head_lines) / head_lines
    if ratio > MAX_NEW_RATIO:
        return "新增行占比 %.0f%%，超过 %d%% 上限" % (ratio * 100, MAX_NEW_RATIO * 100)
    return None


def math_problem(rel_path: str) -> Optional[str]:
    """原有独立公式块必须与 HEAD 逐块一致。"""
    head = git_head_text(rel_path)
    if head is None:
        return None
    old = display_blocks(head)
    new = display_blocks((ROOT / rel_path).read_text(encoding="utf-8"))
    if old != new:
        return "独立公式块与 HEAD 不一致（HEAD %d 块，当前 %d 块）" % (len(old), len(new))
    return None


def section_stats(rel_path: str) -> dict:
    path = ROOT / rel_path
    text = path.read_text(encoding="utf-8")
    masked = mask_fenced_code(text)
    sections = h3_sections(masked)
    content = [(t, b) for t, b, _ in sections if is_content_section(t)]
    fig_sections = sum(1 for _, b, _ in sections if IMAGE_RE.search(b))
    content_total = len(content)
    content_with_fig = sum(1 for _, b in content if IMAGE_RE.search(b))
    return {
        "sections": sections,
        "content_total": content_total,
        "content_with_fig": content_with_fig,
        "fig_sections": fig_sections,
    }


def check_chapter_figs(rel_path: str) -> List[str]:
    """图解覆盖率检查；返回失败原因（空列表表示 PASS），警告以“WARN”开头。"""
    path = ROOT / rel_path
    if not path.is_file():
        return ["文件不存在"]
    text = path.read_text(encoding="utf-8")
    masked = mask_fenced_code(text)
    failures: List[str] = []
    stats = section_stats(rel_path)
    sections = stats["sections"]

    if stats["fig_sections"] < MIN_FIG_SECTIONS:
        failures.append("有图小节仅 %d 个，需 >= %d" % (stats["fig_sections"], MIN_FIG_SECTIONS))
    if stats["content_total"] and stats["content_with_fig"] / stats["content_total"] < FIG_RATIO_TARGET:
        failures.append(
            "WARN 正文有图小节 %d/%d（%.0f%%），未达 %.0f%% 目标"
            % (stats["content_with_fig"], stats["content_total"],
               100 * stats["content_with_fig"] / stats["content_total"], 100 * FIG_RATIO_TARGET)
        )
    for title, body, _ in sections:
        if EXAMPLE_RE.match(title) and not IMAGE_RE.search(body):
            failures.append("算例小节“%s”没有配图" % title)

    for target in KEPU_REF_RE.findall(masked):
        resolved = resolve_image_path(path, target)
        if not resolved.is_file():
            failures.append("kepu 图片不存在：%s" % target)
            continue
        problems = svg_problems(resolved)
        if problems:
            failures.append("%s：%s" % (target, "、".join(problems)))

    for problem in (line_ratio_problem(rel_path), math_problem(rel_path)):
        if problem:
            failures.append(problem)
    return failures


def formula_bridge_counts(body: str) -> Tuple[int, int]:
    """统计一个小节正文内的公式总数与有通俗铺垫的公式数。

    每段公式之间的文字只归一个公式：紧随公式之后的解释归前一个公式，以“一句话直觉”
    开头的段落归后一个公式；节首归第一个公式，节尾归最后一个公式。表格行内的公式不计。
    """
    matches = [m for m in DISPLAY_BLOCK_RE.finditer(body)
               if not body[body.rfind("\n", 0, m.start()) + 1:m.start()].lstrip().startswith("|")]
    if not matches:
        return 0, 0
    segs = []
    prev_end = 0
    for m in matches:
        segs.append(body[prev_end:m.start()])
        prev_end = m.end()
    segs.append(body[prev_end:])
    owners = [0] * len(matches)
    owners[0] += 1 if PLAIN_MARK_RE.search(segs[0]) else 0
    for k in range(1, len(matches)):
        seg = segs[k]
        head = seg.lstrip()
        if head.startswith("> **一句话直觉") or head.startswith("**一句话直觉"):
            owners[k] += 1 if PLAIN_MARK_RE.search(seg) else 0
        else:
            owners[k - 1] += 1 if PLAIN_MARK_RE.search(seg) else 0
    owners[-1] += 1 if PLAIN_MARK_RE.search(segs[-1]) else 0
    return len(matches), sum(1 for o in owners if o)


def check_chapter_plain(rel_path: str) -> List[str]:
    """公式通俗化检查：每个公式前后有通俗铺垫；类比必须写明边界。"""
    path = ROOT / rel_path
    if not path.is_file():
        return ["文件不存在"]
    text = path.read_text(encoding="utf-8")
    masked = mask_fenced_code(text)
    failures: List[str] = []
    bridged_total = 0
    formula_total = 0

    for title, body, _ in h3_sections(masked):
        # 表格行里的公式（变换对表等）不单独计数。
        matches = [m for m in DISPLAY_BLOCK_RE.finditer(body)
                   if not body[body.rfind("\n", 0, m.start()) + 1:m.start()].lstrip().startswith("|")]
        if len(matches) < 3:
            continue
        total, bridged = formula_bridge_counts(body)
        formula_total += total
        bridged_total += bridged
        ratio = bridged / total
        if ratio < PLAIN_FAIL:
            failures.append("“%s”%d 个公式仅 %d 个有通俗铺垫（%.0f%%），需 >= %.0f%%"
                            % (title, total, bridged, 100 * ratio, 100 * PLAIN_PASS))
        elif ratio < PLAIN_PASS:
            failures.append("WARN “%s”通俗铺垫 %.0f%%，未达 %.0f%%" % (title, 100 * ratio, 100 * PLAIN_PASS))

    lines = masked.splitlines()
    for i, line in enumerate(lines):
        if "打个比方" in line and not any("边界" in l for l in lines[i:i + 3]):
            failures.append("第 %d 行“打个比方”未写明类比边界" % (i + 1))
    for problem in (line_ratio_problem(rel_path), math_problem(rel_path)):
        if problem:
            failures.append(problem)
    return failures


def chapter_matches(rel_path: str, chapter: str) -> bool:
    name = Path(rel_path).name
    return chapter_number_from_filename(name) == chapter or name.startswith(chapter + "-")


def all_chapters() -> List[str]:
    excluded = SKIP_PATHS | REFERENCE_PAGES
    selected: List[str] = []
    for path in sorted(SRC_DIR.rglob("*.md")):
        rel_path = path.relative_to(ROOT).as_posix()
        if rel_path in excluded:
            continue
        selected.append(rel_path)
    return sorted(selected, key=chapter_sort_key)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="公式密集章节科普化改造检查工具（仅标准库）"
    )
    parser.add_argument(
        "--report", metavar="PATH", help="把完整检查报告写入指定文件"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--list", action="store_true", help="输出目标章节清单（每行一个仓库相对路径）"
    )
    mode.add_argument(
        "--check", action="store_true", help="逐章检查科普化体例、配图与图片链接"
    )
    mode.add_argument(
        "--list-rest",
        action="store_true",
        help="输出 94 章之外的全部正文章节清单",
    )
    mode.add_argument(
        "--check-rest",
        action="store_true",
        help="按自适应规则检查 94 章之外的正文章节",
    )
    mode.add_argument(
        "--check-figs",
        action="store_true",
        help="检查图解覆盖率、算例配图、SVG 合法性、新增占比与公式块完整性",
    )
    mode.add_argument(
        "--check-plain",
        action="store_true",
        help="检查公式通俗铺垫覆盖率与类比边界",
    )
    parser.add_argument(
        "--chapter", metavar="NUM",
        help="只检查指定章节（如 1.1 或 4.29.1），可与任意检查模式搭配",
    )
    args = parser.parse_args(argv)

    if not args.list and not args.check and not args.list_rest and not args.check_rest \
            and not args.check_figs and not args.check_plain and not args.report:
        parser.print_help()
        return 2

    if args.list:
        for rel_path in build_target_list():
            print(rel_path)
        return 0

    if args.list_rest:
        for rel_path in build_rest_list():
            print(rel_path)
        return 0

    if args.check_figs or args.check_plain:
        chapters = all_chapters()
        checker = check_chapter_figs if args.check_figs else check_chapter_plain
    elif args.check_rest:
        chapters = build_rest_list()
        checker = check_chapter_rest
    else:
        chapters = build_target_list()
        checker = check_chapter

    if args.chapter:
        chapters = [c for c in chapters if chapter_matches(c, args.chapter)]
        if not chapters:
            sys.stderr.write("没有匹配章节 %s\n" % args.chapter)
            return 2

    report, _passed, failed = format_report(chapters, checker)
    sys.stdout.write(report)
    if args.report:
        report_path = Path(args.report)
        try:
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(report, encoding="utf-8")
        except OSError as exc:
            sys.stderr.write("无法写入报告 %s：%s\n" % (args.report, exc))
            return 2
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
