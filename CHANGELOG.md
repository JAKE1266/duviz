# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-21

### 新增
- 目录树扫描:递归聚合大小,符号链接不跟随(防环路),无权限条目跳过并计数
- `--depth N` 控制占用树展示层数(统计始终完整;层级边界目录整体计入)
- `--top N` 最大文件排行;`--exclude 模式` 跳过 `__pycache__`/`node_modules` 等噪声
- `--json` 输出完整扫描树与统计
- 终端渲染复用自研微库 cjktable(CJK 对齐表格与排版)
- 20 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI(用仓库自身做冒烟)
