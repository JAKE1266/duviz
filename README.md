# duviz

> 零运行时依赖的磁盘占用可视化:`du` 的答案,树状占比 + 条形图 + Top 大文件。
> 一眼看出"这 100 GB 到底被谁吃了"。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-blue)
![CI](https://github.com/JAKE1266/duviz/actions/workflows/ci.yml/badge.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

## ✨ 特性

- 🌳 **占用树**:每层子项按大小降序,条形按同级最大值归一化,百分比按父级占比
- 🏆 **Top 大文件**:全树最大的 N 个文件,基于 cjktable 的对齐表格
- 🚫 **排除噪声**:`--exclude "__pycache__,node_modules,.git"` 一键屏蔽垃圾目录
- 📏 **层级控制**:`--depth` 只影响展示,统计始终完整(边界目录整体计入)
- 🔗 **符号链接不跟随**:防环路、防重复计数
- 🛡 **健壮扫描**:无权限条目跳过并计数,不中断整体
- 📤 **可脚本化**:`--json` 输出完整扫描树
- 🖥 **中文友好**:私有内嵌 CJK 排版原语,不依赖外部 `cjktable` 包

## 📦 安装

从 GitHub Release 安装经过 CI 验证的 wheel:

```bash
python -m pip install https://github.com/JAKE1266/duviz/releases/download/v1.0.1/duviz-1.0.1-py3-none-any.whl
```

从源码安装或直接运行:

```bash
git clone https://github.com/JAKE1266/duviz.git
cd duviz
PYTHONPATH=src python -m duviz --help   # 克隆即用
python -m pip install .                 # 安装为命令(获得 duviz 命令)
```

当前版本尚未发布到 PyPI;Release wheel 与源码安装均不需要第三方运行时依赖。

## 🚀 快速上手

```bash
duviz                          # 当前目录
duviz D:/work --depth 3        # 展示三层
duviz . --exclude "__pycache__,node_modules,.git"
duviz . --top 20 --json        # 给脚本用
```

### 效果预览

```
duviz · 磁盘占用 v1.0.1
目录:D:\work\project
总大小 37.2 KB | 13 个文件 | 4 个子目录

◆ 占用树(展示 2 层)
├─ src/                                         16.7 KB ████████████████████  45.0%
│  └─ gitdash/                                  16.7 KB ████████████████████ 100.0%
├─ tests/                                       11.5 KB ██████████            30.9%
│  ├─ test_stats.py                              6.2 KB ████████████████  53.9%
│  └─ test_integration.py                        5.3 KB █████████████  46.1%
├─ README.md                                     5.5 KB ███████  14.8%
└─ pyproject.toml                                1.4 KB ██  3.8%

◆ 最大的 3 个文件
   大小   字节  文件
-------  -----  --------------------------------
 6.2 KB   6347  test_stats.py
 5.3 KB   5412  test_integration.py
 3.1 KB   3180  cli.py
```

## 🧰 参数一览

```
duviz [路径] [--depth N] [--top N] [--exclude 模式] [--json]
  --depth N    占用树展示层数(默认 2;统计始终完整)
  --top N      最大文件排行数量(默认 10)
  --exclude    跳过名称包含这些子串的条目(逗号分隔,不区分大小写)
  --json       完整扫描树 + 统计 + Top 文件
```

## ❓ 常见问题

**Q: 统计的"目录大小"是怎么算的?**
递归求和其下所有文件大小(不含目录项本身的开销);符号链接不跟随,
所以不会把链接目标算两遍,也不会在循环链接上死循环。

**Q: --depth 会影响统计吗?**
不会。扫描与统计始终完整,`--depth` 只裁剪占用树的展示;
到达展示边界的目录按其完整大小整体计入。

**Q: 有些目录显示"无法访问"?**
无权限读取的条目会被跳过并计数(标题栏与 JSON 中可见),
其余部分照常统计——不因为一个系统目录而放弃整个扫描。

**Q: 从哪里安装?**
当前尚未发布到 PyPI。可安装 [v1.0.1 Release wheel](https://github.com/JAKE1266/duviz/releases/tag/v1.0.1),
或执行 `python -m pip install .` 从源码构建安装;两者均为零运行时依赖。

## 📁 项目结构

```
duviz/
├── .github/workflows/ci.yml   # 构建 + 12 个已安装 wheel 测试作业(共 13 个)
├── src/duviz/
│   ├── core/
│   │   ├── scanner.py         # 目录扫描、聚合、Top 文件、排除规则
│   │   └── render.py          # 树状占比渲染
│   ├── _vendor/cjktable/      # 私有内嵌 CJK 排版原语
│   ├── __main__.py            # python -m duviz
│   └── cli.py                 # 命令行入口
├── tests/                     # 21 个单元测试 + 已安装发行包冒烟
├── CHANGELOG.md
├── MANIFEST.in
└── pyproject.toml
```

## 🧪 开发与测试

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python -m pip install build twine
python -m build
python -m twine check dist/*
```

CI 会在仓库外临时目录安装构建出的真实 wheel,再运行 `tests/smoke_installed.py`
和全部单元测试,避免源码路径掩盖打包缺失。

## 🗺 路线图

- [ ] 大目录流式扫描 + 进度显示
- [ ] `--sort name|size` 排序切换
- [ ] 与 csvq 联动:导出占用明细 CSV

## 📄 许可证

[MIT](LICENSE) —— 可自由使用、修改与分发。

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [pomo](https://github.com/JAKE1266/pomo) 番茄钟 · [termplot](https://github.com/JAKE1266/termplot) 终端数据图表 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [quicktodo](https://github.com/JAKE1266/quicktodo) 待办清单 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器 · [quickjournal](https://github.com/JAKE1266/quickjournal) 速记日志 · [csv2md](https://github.com/JAKE1266/csv2md) CSV→Markdown · [namecase](https://github.com/JAKE1266/namecase) 命名风格转换 · [dirsinc](https://github.com/JAKE1266/dirsinc) 目录增量同步 · [stopwatch](https://github.com/JAKE1266/stopwatch) 正计时秒表 · [wordwrap](https://github.com/JAKE1266/wordwrap) 按显示宽度换行 · [mdtoc](https://github.com/JAKE1266/mdtoc) Markdown 目录生成 · [checksum](https://github.com/JAKE1266/checksum) 批量校验和 · [gitignore-gen](https://github.com/JAKE1266/gitignore-gen) .gitignore 模板 · [filefind](https://github.com/JAKE1266/filefind) 文件搜索 · [filedupe](https://github.com/JAKE1266/filedupe) 重复文件查找 · [passgen](https://github.com/JAKE1266/passgen) 密码/口令生成 · [logparse](https://github.com/JAKE1266/logparse) 访问日志分析 · [batchrename](https://github.com/JAKE1266/batchrename) 批量重命名 · [srttool](https://github.com/JAKE1266/srttool) SRT 字幕工具 · [unitconv](https://github.com/JAKE1266/unitconv) 单位换算 · [csvlint](https://github.com/JAKE1266/csvlint) CSV 数据校验 · [datecalc](https://github.com/JAKE1266/datecalc) 日期计算 · [jsonfmt](https://github.com/JAKE1266/jsonfmt) JSON 格式化 · [colortool](https://github.com/JAKE1266/colortool) 颜色换算与对比度 · [codec](https://github.com/JAKE1266/codec) 编解码工具 · [emoji](https://github.com/JAKE1266/emoji) emoji 处理*
