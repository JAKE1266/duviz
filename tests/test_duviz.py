"""扫描、渲染与 CLI 端到端测试(临时目录构造确定大小的文件)。"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from duviz.cli import main
from duviz.core.render import fmt_size, render_top, render_tree
from duviz.core.scanner import Node, biggest_files, fmt_size as fs, scan, walk_stats


class TempTree(unittest.TestCase):
    """搭建一棵确定大小的目录树:

    root/
      docs/  big.txt(3000) small.txt(500)
      media/ video.bin(8000)
      readme.md(200)
    """

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "root"
        (self.root / "docs").mkdir(parents=True)
        (self.root / "media").mkdir()
        (self.root / "docs" / "big.txt").write_bytes(b"x" * 3000)
        (self.root / "docs" / "small.txt").write_bytes(b"x" * 500)
        (self.root / "media" / "video.bin").write_bytes(b"x" * 8000)
        (self.root / "readme.md").write_bytes(b"x" * 200)

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()


class ScannerTest(TempTree):
    def test_aggregate_sizes(self):
        root = scan(self.root)
        self.assertEqual(root.size, 3000 + 500 + 8000 + 200)
        children = {c.name: c.size for c in root.children}
        self.assertEqual(children["docs"], 3500)
        self.assertEqual(children["media"], 8000)
        self.assertEqual(children["readme.md"], 200)

    def test_node_kinds(self):
        root = scan(self.root)
        kinds = {c.name: c.is_dir for c in root.children}
        self.assertEqual(kinds, {"docs": True, "media": True, "readme.md": False})

    def test_depth_zero_aggregates_subdirs(self):
        root = scan(self.root, depth=0)
        # 大小统计不变(docs/media 内部被整体计入)
        self.assertEqual(root.size, 11700)
        docs = next(c for c in root.children if c.name == "docs")
        self.assertEqual(docs.children, [])  # 不建树

    def test_depth_invalid(self):
        with self.assertRaises(ValueError):
            scan(self.root, depth=-1)
        with self.assertRaises(NotADirectoryError):
            scan(self.root / "readme.md")

    def test_biggest_files(self):
        root = scan(self.root)
        top = biggest_files(root, top=2)
        self.assertEqual([n.name for n in top], ["video.bin", "big.txt"])
        self.assertEqual(top[0].size, 8000)
        with self.assertRaises(ValueError):
            biggest_files(root, top=0)

    def test_walk_stats(self):
        stats = walk_stats(scan(self.root))
        self.assertEqual(stats, {"files": 4, "dirs": 2, "skipped": 0})

    def test_exclude(self):
        # docs 目录与 readme.md 被排除后:只剩 media(8000)
        root = scan(self.root, exclude=["docs", "readme"])
        self.assertEqual(root.size, 8000)
        names = {c.name for c in root.children}
        self.assertEqual(names, {"media"})

    def test_exclude_case_insensitive(self):
        root = scan(self.root, exclude=["DOCS"])
        self.assertEqual(root.size, 8200)  # media 8000 + readme.md 200
        self.assertNotIn("docs", {c.name for c in root.children})

    def test_to_dict(self):
        root = scan(self.root, depth=0)
        data = root.to_dict()
        self.assertEqual(data["size"], 11700)
        self.assertTrue(all("children" in child for child in data["children"]))


class SymlinkTest(TempTree):
    def test_symlink_not_followed(self):
        link = self.root / "link"
        try:
            os.symlink(self.root / "docs", link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("当前环境无权限创建符号链接")
        root = scan(self.root)
        self.assertEqual(root.size, 11700)  # 不跟随链接,不重复计数


class FmtSizeTest(unittest.TestCase):
    def test_units(self):
        self.assertEqual(fmt_size(0), "0 B")
        self.assertEqual(fmt_size(512), "512 B")
        self.assertEqual(fmt_size(1024), "1.0 KB")
        self.assertEqual(fmt_size(3000), "2.9 KB")
        self.assertEqual(fs(1024 ** 3), "1.0 GB")


class RenderTest(TempTree):
    def test_tree_structure(self):
        root = scan(self.root)
        out = render_tree(root, depth=2)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("root"))
        self.assertIn("├─", out)
        self.assertIn("└─", out)
        self.assertIn("100.0%", out)          # 占父级 100% 的 media? 不是——占比按父级
        self.assertIn("video.bin", out)

    def test_depth_limits_rows(self):
        root = scan(self.root)
        deep = render_tree(root, depth=2)
        shallow = render_tree(root, depth=1)
        self.assertGreater(len(deep.splitlines()), len(shallow.splitlines()))
        self.assertNotIn("big.txt", shallow)  # depth=1 不展示孙级

    def test_top_table_alignment(self):
        from duviz._vendor.cjktable import width
        root = scan(self.root)
        out = render_top(biggest_files(root, top=10))
        self.assertIn("video.bin", out)
        # cjktable 表格不变式:所有行显示宽度一致
        self.assertEqual(len({width(line) for line in out.splitlines()}), 1)

    def test_render_top_empty(self):
        empty = Node(name="空", path=Path("."), is_dir=True)
        self.assertEqual(render_top([]), "(没有找到文件)")
        tree = render_tree(empty)
        self.assertIn("空", tree)


class CliTest(TempTree):
    def test_human_report(self):
        code, out, err = self.run_cli(str(self.root))
        self.assertEqual(code, 0, err)
        for marker in ("总大小 11.4 KB", "占用树", "最大的 4 个文件", "video.bin"):
            self.assertIn(marker, out)

    def test_json_report(self):
        code, out, _ = self.run_cli(str(self.root), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["total_size"], 11700)
        self.assertEqual(data["stats"]["files"], 4)
        self.assertEqual(data["stats"]["dirs"], 2)
        self.assertEqual(data["top_files"][0]["name"].replace("\\", "/").endswith("video.bin"), True)
        self.assertEqual(data["tree"]["size"], 11700)

    def test_top_option(self):
        code, out, _ = self.run_cli(str(self.root), "--top", "2")
        self.assertEqual(code, 0)
        self.assertIn("最大的 2 个文件", out)
        # --top 只限制"最大文件"排行榜;占用树始终列出全部文件
        top_section = out.split("◆ 最大的 2 个文件")[1]
        self.assertIn("video.bin", top_section)
        self.assertNotIn("small.txt", top_section)

    def test_missing_dir(self):
        code, _, err = self.run_cli(str(self.root / "ghost"))
        self.assertEqual(code, 1)
        self.assertIn("目录不存在", err)

    def test_negative_options(self):
        code, _, err = self.run_cli(str(self.root), "--top", "-1")
        self.assertEqual(code, 1)
        self.assertIn("不能为负", err)


class LegacyEncodingCliTest(unittest.TestCase):
    def test_utf8_output_under_legacy_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "项目"
            root.mkdir()
            (root / "说明.txt").write_bytes(b"x" * 512)
            env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
            result = subprocess.run(
                [sys.executable, "-m", "duviz", str(root)],
                capture_output=True,
                env=env,
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
            output = result.stdout.decode("utf-8")
            self.assertIn("项目", output)
            self.assertIn("说明.txt", output)
            self.assertIn("总大小 512 B", output)


if __name__ == "__main__":
    unittest.main()
