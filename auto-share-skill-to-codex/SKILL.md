---
name: auto-share-skill-to-codex
description: 安装或核对 auto-skills 全局技能，将指定的 Claude 项目或本机技能共享给 Codex，检查软链、同名副本及跨工具兼容性，或排查 Codex 找不到项目技能。仅整理 Claude 记忆时使用 auto-memory-to-skill。
---

# 共享一个主版本

## 跨设备全局技能

从本技能目录的真实路径找到上一级仓库，确认有 `skills.txt` 和 `scripts/install.py`。全局共享技能的主文件位于仓库根的 `<名称>/SKILL.md`。Claude、Codex 的用户级目录只是入口。已有技能直接编辑仓库主文件，新增技能先经用户确认范围，核对脱敏后登记 `skills.txt`。

在仓库根用 `python3 scripts/install.py --check --only <名称>` 检查指定技能，返回 1 表示入口未就绪。需要安装时去掉 `--check`。Windows 用 `.\scripts\install.ps1` 代替 `python3 scripts/install.py`。所有入口都必须指向同一份主文件。若发现冲突，先核对内容、说明差异并取得迁移授权，再用 `--migrate --only <名称>`。新增或修改本机文件不等于同意提交、推送或替另一台机器安装。

## 项目技能与未纳入仓库的本机技能

项目技能只维护 `<项目>/.claude/skills/<名称>/` 的主版。未纳入仓库的本机技能保留在 `~/.claude/skills/<名称>/`。仅 Claude 使用的技能不必共享。

先确定具体名称、全局或目标仓库，按用户意图区分检查和共享。脚本位于本技能的 [scripts/share.rb](scripts/share.rb)，用其实际路径执行。全局省略 `--project`，项目传入仓库根目录。示例在本技能目录下运行。

```bash
ruby scripts/share.rb local-example
ruby scripts/share.rb --project "/path/to/repo" review-guidelines
```

- 默认只检查。用户要求共享时，先解决冲突并核对提示，再在同一命令加 `--apply`。项目或未纳入仓库的本机技能只创建缺失的 `.agents/skills/<名称>` 目录软链，全局使用绝对路径，项目使用相对路径。既有 `.codex/skills` 兼容入口保持不变。
- 遇到独立副本、错链、断链时停下，比较整个目录（含脚本和引用文件），说明差异。取得合并决定后先备份，再按指定主版本处理。不要覆盖同名文件或自动重写主版本。
- 没有 Ruby 时手动完成相同检查。检查 YAML 名称与描述、两处入口及其真实路径，确认无冲突后才创建目录软链。验收时比较两端 SKILL.md 是否指向同一文件。
- 工具名、模型、路径提示只供核查。Claude 专用功能可保留，共享步骤尽量写成能力描述，有实际差异时分平台说明。平台的调用限制不能只靠另一端的元数据实现。
- 文件可读与技能已被发现分开报告。按 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills) 检查启动目录到仓库根的搜索范围、显式调用策略和技能清单。父工作区不会自动扫描子仓库。若入口被 Git 忽略，说明换机器后需要重建。
