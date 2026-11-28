# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2026-11-28

### 修复
- 将内嵌 cjktable 移入私有命名空间 `duviz._vendor`,避免与其他发行包安装同名顶级包时互相覆盖
- CI 改为在仓库外安装真实 wheel 后运行冒烟与单元测试,不再依赖 `PYTHONPATH=src`
- 固定 Ubuntu 24.04,补测 Python 3.10/3.12;标签推送同样触发 CI
- 标准流统一 UTF-8,旧编码终端下中文目录、文件名、人类可读输出与 JSON 不再乱码

### 变更
- 移除 cjktable 的 Git 运行时依赖,发行包与安装过程均为零运行时依赖
- sdist 纳入更新日志、清单文件与全部测试

### 新增
- 21 个单元测试,新增旧编码环境回归
- 已安装发行包冒烟:元数据、私有 vendor、模块/控制台入口、中文路径、JSON 与排除规则

## [1.0.0] - 2026-11-21

### 新增
- 目录树扫描:递归聚合大小,符号链接不跟随(防环路),无权限条目跳过并计数
- `--depth N` 控制占用树展示层数(统计始终完整;层级边界目录整体计入)
- `--top N` 最大文件排行;`--exclude 模式` 跳过 `__pycache__`/`node_modules` 等噪声
- `--json` 输出完整扫描树与统计
- 终端渲染复用自研微库 cjktable(CJK 对齐表格与排版)
- 20 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI(用仓库自身做冒烟)
