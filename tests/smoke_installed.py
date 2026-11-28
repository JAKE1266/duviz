import json
import os
import subprocess
import sys
import sysconfig
import tempfile
from importlib.metadata import distribution
from pathlib import Path

import duviz
from duviz._vendor.cjktable import width


dist = distribution("duviz")
assert dist.version == duviz.__version__ == "1.0.1"
assert dist.metadata["Requires-Python"] == ">=3.9"
assert not dist.requires
assert dist.read_text("top_level.txt").split() == ["duviz"]
assert Path(duviz.__file__).resolve() == Path(
    dist.locate_file("duviz/__init__.py")).resolve()
files = {str(path).replace("\\", "/") for path in dist.files or []}
assert "duviz/_vendor/cjktable/__init__.py" in files
assert "duviz/_vendor/cjktable/core.py" in files
assert "duviz/_vendor/cjktable/render.py" in files
assert not any(path.startswith("cjktable/") for path in files)
assert width("中文") == 4
assert any(
    ep.group == "console_scripts"
    and ep.name == "duviz"
    and ep.value == "duviz.cli:main"
    for ep in dist.entry_points
)

with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    env.pop("PYTHONPATH", None)
    root = Path(tmp) / "项目"
    (root / "docs").mkdir(parents=True)
    (root / "media").mkdir()
    (root / "docs" / "大文件.bin").write_bytes(b"x" * 3000)
    (root / "docs" / "小文件.txt").write_bytes(b"x" * 500)
    (root / "media" / "视频.bin").write_bytes(b"x" * 8000)
    (root / "说明.md").write_bytes(b"x" * 200)

    result = subprocess.run(
        [sys.executable, "-m", "duviz", "--help"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "零运行时依赖" in result.stdout.decode("utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "duviz", "--version"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "duviz 1.0.1" in result.stdout.decode("utf-8")

    script = Path(sysconfig.get_path("scripts")) / (
        "duviz.exe" if os.name == "nt" else "duviz")
    assert script.is_file(), script
    result = subprocess.run([str(script), "--version"], cwd=tmp,
                            capture_output=True, env=env)
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "duviz 1.0.1" in result.stdout.decode("utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "duviz", str(root), "--depth", "1", "--top", "2"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    output = result.stdout.decode("utf-8")
    assert "项目" in output
    assert "总大小 11.4 KB" in output
    assert "视频.bin" in output
    assert "◆ 最大的 2 个文件" in output

    result = subprocess.run(
        [sys.executable, "-m", "duviz", str(root), "--json",
         "--exclude", "docs", "--top", "2"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    payload = json.loads(result.stdout.decode("utf-8"))
    assert payload["total_size"] == 8200
    assert payload["stats"]["files"] == 2
    assert [Path(item["name"]).name for item in payload["top_files"]] == [
        "视频.bin", "说明.md"]
    assert "docs" not in {child["name"] for child in payload["tree"]["children"]}

print("installed smoke: OK")
