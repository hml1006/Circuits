"""kepu 图示生成入口。

自动发现 tools/kepu/figures/p*.py，每个模块暴露 CHAPTERS 与 build(output_dir=None)。
用法：
  venv/bin/python tools/kepu/generate.py --chapter 1.24
  venv/bin/python tools/kepu/generate.py --part 01
  venv/bin/python tools/kepu/generate.py --all
  venv/bin/python tools/kepu/generate.py --smoke
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

FIGURES_DIR = HERE / "figures"
SMOKE_DIR = Path("/tmp/kepu-smoke")
SMOKE_CHAPTERS = ("1.24", "2.27", "4.31")


def discover_modules() -> list:
    modules = []
    for path in sorted(FIGURES_DIR.glob("p*.py")):
        name = f"kepu_fig_{path.stem}"
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if not hasattr(module, "build"):
            raise AttributeError(f"{path.relative_to(HERE)} 缺少 build(output_dir=None)")
        if not hasattr(module, "CHAPTERS"):
            raise AttributeError(f"{path.relative_to(HERE)} 缺少 CHAPTERS")
        module.__kepu_path__ = path
        modules.append(module)
    return modules


def select(modules: list, chapter: str | None, part: str | None) -> list:
    if chapter:
        return [m for m in modules if chapter in m.CHAPTERS]
    if part:
        prefix = f"{int(part)}."
        return [m for m in modules if any(c.startswith(prefix) for c in m.CHAPTERS)]
    return modules


def run(modules: list, output_dir: Path | None) -> int:
    if not modules:
        print("没有匹配的图示模块。", file=sys.stderr)
        return 1
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for module in modules:
        outputs = module.build(output_dir=output_dir)
        for path in outputs:
            total += 1
            path = Path(path)
            print(f"  {path}  ({path.stat().st_size / 1024:.1f} KiB)")
    print(f"共生成 {total} 张 SVG。")
    return 0


def load_module(path: Path):
    """只加载一个图示模块（多个章节并行整改时互不影响）。"""
    name = f"kepu_fig_{path.stem}"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "build"):
        raise AttributeError(f"{path} 缺少 build(output_dir=None)")
    if not hasattr(module, "CHAPTERS"):
        raise AttributeError(f"{path} 缺少 CHAPTERS")
    return [module]


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 kepu 章节 SVG 图示")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--chapter", help="只生成包含该章节号的模块，例如 1.24")
    group.add_argument("--part", help="只生成某一篇，例如 01")
    group.add_argument("--all", action="store_true", help="生成全部模块")
    group.add_argument("--smoke", action="store_true", help="烟测：3 张图输出到 /tmp/kepu-smoke")
    group.add_argument("--module", help="只加载并运行这一个模块文件，例如 tools/kepu/figures/p01_1_2.py")
    args = parser.parse_args()

    if args.module:
        return run(load_module(Path(args.module)), None)
    modules = discover_modules()
    if not modules:
        print(f"{FIGURES_DIR} 下没有 p*.py 图示模块。", file=sys.stderr)
        return 1

    if args.smoke:
        smoke_modules = [
            m for m in modules if any(c in m.CHAPTERS for c in SMOKE_CHAPTERS)
        ]
        found = {c for m in smoke_modules for c in m.CHAPTERS}
        missing = [c for c in SMOKE_CHAPTERS if c not in found]
        if missing:
            print(f"烟测模块不完整，缺少章节：{', '.join(missing)}", file=sys.stderr)
            return 1
        return run(smoke_modules, SMOKE_DIR)

    selected = select(modules, args.chapter, args.part)
    return run(selected, None)


if __name__ == "__main__":
    raise SystemExit(main())
