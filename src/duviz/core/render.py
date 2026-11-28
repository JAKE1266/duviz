"""终端渲染:树状占比与 Top 文件表(排版原语来自 cjktable)。"""

from __future__ import annotations

from duviz._vendor.cjktable import table as cjk_table
from duviz._vendor.cjktable import truncate

from duviz.core.scanner import Node, fmt_size

BAR_WIDTH = 20
TREE_BRANCH = "├─ "
TREE_LAST = "└─ "
TREE_PIPE = "│  "
TREE_SPACE = "   "


def _bar(value: float, largest: float, width: int = BAR_WIDTH) -> str:
    """按同级最大值归一化的条形。"""
    if largest <= 0 or value <= 0:
        return ""
    return "█" * max(1, round(value / largest * width))


def render_tree(node: Node, depth: int = 2) -> str:
    """树状占比:每层子项按大小降序,条形按同级最大值归一化,百分比为占父级比例。"""
    lines = [f"{node.name or '.'}  {fmt_size(node.size)}"]
    if node.skipped:
        lines.append(f"(顶层有 {node.skipped} 项无法访问)")

    def walk(current: Node, prefix: str, level: int) -> None:
        if level >= depth:
            return
        children = sorted(current.children, key=lambda c: c.size, reverse=True)
        largest = max((child.size for child in children), default=0)
        parent_total = current.size or 1
        for i, child in enumerate(children):
            connector = TREE_LAST if i == len(children) - 1 else TREE_BRANCH
            extension = TREE_SPACE if i == len(children) - 1 else TREE_PIPE
            suffix = "/" if child.is_dir else ""
            percent = child.size / parent_total * 100
            label = f"{prefix}{connector}{truncate(child.name + suffix, 36)}"
            lines.append(f"{label:<44} {fmt_size(child.size):>10} "
                         f"{_bar(child.size, largest):<20} {percent:5.1f}%")
            if child.is_dir:
                walk(child, prefix + extension, level + 1)

    walk(node, "", 0)
    return "\n".join(lines)


def render_top(files: list, top: int = 10) -> str:
    """Top 大文件表(基于 cjktable.table,数值列右对齐)。"""
    if not files:
        return "(没有找到文件)"
    rows = [[fmt_size(node.size), node.size, truncate(node.path.name, 40)]
            for node in files[:top]]
    return cjk_table(["大小", "字节", "文件"], rows, aligns=["right", "right", "left"])
