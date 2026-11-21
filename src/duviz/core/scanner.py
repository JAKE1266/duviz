"""目录树扫描与大小聚合。

- 目录大小 = 其下全部文件大小之和(递归);
- 符号链接不跟随(避免环路与重复计数);
- 无权限的条目跳过并计数,不中断整体扫描;
- ``depth`` 控制统计层级:达到层级的子目录用快速遍历整体计入大小,不再建树。
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Node:
    """扫描树的一个节点:文件(聚合大小即自身)或目录。"""

    name: str
    path: Path
    size: int = 0
    is_dir: bool = False
    children: list = field(default_factory=list)
    skipped: int = 0  # 本层因权限等原因无法访问的条目数(不含子孙)

    def to_dict(self) -> dict:
        """递归转为可 JSON 化的字典。"""
        return {
            "name": self.name,
            "size": self.size,
            "is_dir": self.is_dir,
            "skipped": self.skipped,
            "children": [child.to_dict() for child in self.children],
        }


def fmt_size(n: float) -> str:
    """字节数的人性化表示(1024 进制,KB/MB/GB/TB)。"""
    size = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def scan(root, depth: int | None = None, exclude: list | None = None) -> Node:
    """扫描 ``root`` 并返回聚合后的树。

    :param depth: 统计层级(None = 完整递归;0 = 只统计直接子项,
        子目录用快速遍历整体计入大小,不再深入建树)。
    :param exclude: 名称包含其中任一子串(不区分大小写)的条目将被跳过,
        如 ``["__pycache__", "node_modules", ".git"]``。
    """
    directory = Path(root)
    if not directory.is_dir():
        raise NotADirectoryError(f"目录不存在或不是文件夹:{directory}")
    if depth is not None and depth < 0:
        raise ValueError(f"depth 不能为负:{depth}")
    patterns = [str(p).lower() for p in exclude or [] if str(p)]
    return _scan_dir(directory, depth, patterns)


def _excluded(name: str, patterns: list) -> bool:
    lowered = name.lower()
    return any(pattern in lowered for pattern in patterns)


def _scan_dir(directory: Path, depth: int | None, patterns: list) -> Node:
    node = Node(name=directory.name or str(directory), path=directory,
                is_dir=True)
    try:
        entries = list(os.scandir(directory))
    except (PermissionError, OSError):
        node.skipped = 1
        return node

    for entry in entries:
        if _excluded(entry.name, patterns):
            continue
        try:
            if entry.is_dir(follow_symlinks=False):
                if depth is not None and depth == 0:
                    # 到达层级边界:子目录整体计入大小,不展开内部结构
                    size = _tree_size(Path(entry.path), patterns)
                    node.size += size
                    node.children.append(Node(name=entry.name,
                                              path=Path(entry.path),
                                              size=size, is_dir=True))
                    continue
                child = _scan_dir(Path(entry.path),
                                  None if depth is None else depth - 1,
                                  patterns)
                node.children.append(child)
                node.size += child.size
            elif entry.is_file(follow_symlinks=False):
                size = entry.stat(follow_symlinks=False).st_size
                node.size += size
                node.children.append(Node(name=entry.name, path=Path(entry.path),
                                          size=size, is_dir=False))
        except (PermissionError, OSError):
            node.skipped += 1
    return node


def _tree_size(directory: Path, patterns: list) -> int:
    """不建树、只快速累计一个目录的递归大小(同样跳过排除项)。"""
    total = 0
    for dirpath, dirnames, filenames in os.walk(directory):
        # 在 os.walk 里原地剪枝,避免深入排除目录
        dirnames[:] = [d for d in dirnames if not _excluded(d, patterns)]
        for name in filenames:
            if _excluded(name, patterns):
                continue
            try:
                total += os.stat(os.path.join(dirpath, name),
                                 follow_symlinks=False).st_size
            except OSError:
                continue
    return total


def biggest_files(node: Node, top: int = 10) -> list:
    """整棵树里最大的 ``top`` 个文件节点,按大小降序。"""
    if top < 1:
        raise ValueError(f"top 至少为 1:{top}")
    files: list = []

    def collect(current: Node) -> None:
        for child in current.children:
            if child.is_dir:
                collect(child)
            else:
                files.append(child)

    collect(node)
    files.sort(key=lambda n: n.size, reverse=True)
    return files[:top]


def walk_stats(node: Node) -> dict:
    """全树统计:文件数、目录数、无法访问条目数(各节点的 skipped 互不重叠)。"""
    files = dirs = skipped = node.skipped
    for child in node.children:
        if child.is_dir:
            dirs += 1
            inner = walk_stats(child)
            files += inner["files"]
            dirs += inner["dirs"]
            skipped += inner["skipped"]
        else:
            files += 1
    return {"files": files, "dirs": dirs, "skipped": skipped}
