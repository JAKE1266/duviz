"""duviz 命令行入口。

::

    duviz                      # 当前目录
    duviz D:/work --depth 3    # 展示三层
    duviz . --top 20 --json
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core.render import render_top, render_tree
from .core.scanner import biggest_files, fmt_size, scan, walk_stats


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def cmd_report(args) -> int:
    exclude = [p.strip() for p in args.exclude.split(",") if p.strip()] if args.exclude else None
    try:
        root = scan(args.path, depth=None, exclude=exclude)  # 统计始终完整;depth 只影响展示
    except NotADirectoryError as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1

    stats = walk_stats(root)
    top_files = biggest_files(root, top=args.top) if stats["files"] else []

    if args.json:
        print(json.dumps({
            "root": str(root.path),
            "total_size": root.size,
            "stats": stats,
            "tree": root.to_dict(),
            "top_files": [{"name": str(node.path), "size": node.size}
                          for node in top_files],
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"duviz · 磁盘占用 v{__version__}")
    print(f"目录:{root.path}")
    print(f"总大小 {fmt_size(root.size)} | {stats['files']} 个文件 | "
          f"{stats['dirs']} 个子目录"
          + (f" | {stats['skipped']} 项无法访问" if stats["skipped"] else ""))
    print()
    print(f"◆ 占用树(展示 {args.depth} 层)")
    print(render_tree(root, depth=args.depth))
    print()
    print(f"◆ 最大的 {min(args.top, len(top_files))} 个文件")
    print(render_top(top_files, top=args.top))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="duviz",
        description="duviz —— 零运行时依赖的磁盘占用可视化:树状占比 / 条形图 / Top 大文件",
    )
    parser.add_argument("--version", action="version", version=f"duviz {__version__}")
    parser.add_argument("path", nargs="?", default=".", help="目标目录(默认当前目录)")
    parser.add_argument("--depth", type=int, default=2,
                        help="占用树展示层数(默认 2;统计始终完整)")
    parser.add_argument("--top", type=int, default=10,
                        help="最大文件排行数量(默认 10)")
    parser.add_argument("--exclude", default=None, metavar="模式",
                        help="跳过名称包含这些子串的条目,逗号分隔,"
                             "如 __pycache__,node_modules,.git")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出完整扫描结果")
    return parser


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.depth < 0 or args.top < 0:
        print("错误:--depth 与 --top 不能为负", file=sys.stderr)
        return 1
    try:
        return cmd_report(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (NotADirectoryError, ValueError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
