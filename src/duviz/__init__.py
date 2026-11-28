"""duviz —— 零运行时依赖的磁盘占用可视化命令行工具。

扫描目录树并聚合大小,配合私有内嵌的 CJK 排版原语输出中文对齐的树状占比与条形图::

    from duviz import scan, biggest_files

    root = scan(".")
    print(root.size, "字节")
"""

from duviz.core.scanner import Node, biggest_files, fmt_size, scan, walk_stats
from duviz.core.render import render_top, render_tree

__version__ = "1.0.1"

__all__ = [
    "Node",
    "biggest_files",
    "fmt_size",
    "render_top",
    "render_tree",
    "scan",
    "walk_stats",
    "__version__",
]
