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
    selected: List[str] = []

    for path in sorted(SRC_DIR.rglob("*.md")):
        rel_path = path.relative_to(ROOT).as_posix()
        if rel_path in SKIP_PATHS:
            continue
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
        failures = checker(rel_path)
        if failures:
            failed += 1
            lines.append("FAIL %s %s :: %s" % (number, rel_path, "；".join(failures)))
        else:
            passed += 1
            lines.append("PASS %s %s :: 全部检查通过" % (number, rel_path))
    lines.append("")
    lines.append(
        "汇总：共 %d 章，PASS %d，FAIL %d" % (passed + failed, passed, failed)
    )
    return "\n".join(lines) + "\n", passed, failed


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
    args = parser.parse_args(argv)

    if not args.list and not args.check and not args.list_rest and not args.check_rest and not args.report:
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

    if args.check_rest:
        chapters = build_rest_list()
        checker = check_chapter_rest
    else:
        chapters = build_target_list()
        checker = check_chapter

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
