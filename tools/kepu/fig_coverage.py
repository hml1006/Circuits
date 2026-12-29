#!/usr/bin/env python3
"""图解与公式通俗化覆盖率报告（第二轮整改的任务输入与进度看板）。

示例::

    venv/bin/python tools/kepu/fig_coverage.py                      # 全书，按有图比例升序
    venv/bin/python tools/kepu/fig_coverage.py --part 01             # 只看某一篇
    venv/bin/python tools/kepu/fig_coverage.py --sort plain --top 30 # 公式铺垫最少的 30 章
    venv/bin/python tools/kepu/fig_coverage.py --chapter 4.34 --gaps  # 列出该章的缺口小节
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kepu_lint as kl  # noqa: E402

GAP_RE = re.compile(r"\s←缺口")


def gap_sections(masked: str):
    out = []
    for title, body, level in kl.h3_sections(masked):
        if kl.IMAGE_RE.search(body) or not kl.is_content_section(title):
            continue
        disp = len(kl.DISPLAY_BLOCK_RE.findall(body))
        inline = body.count("$") // 2 - 2 * disp
        if disp >= 3 or inline >= 8 or body.count("\n") + 1 >= 25:
            out.append((title, body.count("\n") + 1, disp, inline, level))
    return out


def chapter_rows():
    rows = []
    for rel in kl.all_chapters():
        path = kl.ROOT / rel
        text = path.read_text(encoding="utf-8")
        masked = kl.mask_fenced_code(text)
        stats = kl.section_stats(rel)
        formulas = bridged_all = 0
        for title, body, _ in kl.h3_sections(masked):
            total, bridged = kl.formula_bridge_counts(body)
            formulas += total
            bridged_all += bridged
        rows.append({
            "rel": rel,
            "number": kl.chapter_number_from_filename(path.name) or "?",
            "fig_sections": stats["fig_sections"],
            "content_total": stats["content_total"],
            "content_fig": stats["content_with_fig"],
            "gaps": len(gap_sections(masked)),
            "formulas": formulas,
            "bridged": bridged_all,
        })
    return rows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="图解与公式通俗化覆盖率报告")
    parser.add_argument("--part", help="只看某一篇，如 01")
    parser.add_argument("--chapter", help="只看某一章，如 4.34；配合 --gaps 列出缺口小节")
    parser.add_argument("--sort", choices=["fig", "plain", "gap"], default="fig")
    parser.add_argument("--top", type=int, default=0, help="只输出前 N 章")
    parser.add_argument("--gaps", action="store_true", help="列出缺口小节（无图且公式多或篇幅长）")
    args = parser.parse_args(argv)

    rows = chapter_rows()
    if args.part:
        rows = [r for r in rows if Path(r["rel"]).parts[1].startswith(args.part)]
    if args.chapter:
        rows = [r for r in rows if kl.chapter_matches(r["rel"], args.chapter)]

    if args.gaps:
        for r in rows:
            masked = kl.mask_fenced_code((kl.ROOT / r["rel"]).read_text(encoding="utf-8"))
            print("## %s %s" % (r["number"], r["rel"]))
            for title, lines, disp, inline, level in gap_sections(masked):
                print("  - %s%s [%d 行/%d 式/%d 内]" % ("  " * (level - 2), title, lines, disp, inline))
        return 0

    def ratio(r, a, b):
        return (r[a] / r[b]) if r[b] else 1.0

    if args.sort == "plain":
        rows.sort(key=lambda r: ratio(r, "bridged", "formulas") if r["formulas"] >= 10 else 1.0)
    elif args.sort == "gap":
        rows.sort(key=lambda r: -r["gaps"])
    else:
        rows.sort(key=lambda r: ratio(r, "content_fig", "content_total"))
    if args.top:
        rows = rows[: args.top]

    print("| 章 | 有图小节 | 正文有图/正文小节 | 比例 | 缺口小节 | 公式 | 有铺垫 | 铺盖率 |")
    print("|---|---|---|---|---|---|---|---|")
    tot = {"fig_sections": 0, "content_total": 0, "content_fig": 0, "formulas": 0, "bridged": 0}
    for r in rows:
        for k in tot:
            tot[k] += r[k]
        print("| %s | %d | %d/%d | %.0f%% | %d | %d | %d | %s |" % (
            r["number"], r["fig_sections"], r["content_fig"], r["content_total"],
            100 * ratio(r, "content_fig", "content_total"), r["gaps"], r["formulas"], r["bridged"],
            ("%.0f%%" % (100 * r["bridged"] / r["formulas"])) if r["formulas"] else "-"))
    print("| 合计 | %d | %d/%d | %.0f%% | | %d | %d | %.0f%% |" % (
        tot["fig_sections"], tot["content_fig"], tot["content_total"],
        100 * tot["content_fig"] / max(1, tot["content_total"]), tot["formulas"], tot["bridged"],
        100 * tot["bridged"] / max(1, tot["formulas"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
