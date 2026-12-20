# auto-skills

Claude Code 和 Codex 共用的个人技能库。技能正文、脚本和参考资料在本仓库维护一份。各台机器各克隆一次，安装器按 [skills.txt](skills.txt) 把用户级入口指向本地仓库。

## 首次安装

需要 Git、能访问此仓库的 GitHub SSH 身份和 Python 3.7 或更高版本。安装器只用标准库。建议把仓库放在用户主目录下，避开三个客户端技能目录。先检查仓库来源和脚本内容，再安装。

### macOS

```bash
git clone git@github.com:dajiza/auto-skills.git "$HOME/auto-skills" &&
cd "$HOME/auto-skills" &&
bash scripts/install.sh &&
bash scripts/install.sh --check
```

安装器在 `~/.claude/skills`、`~/.agents/skills` 和 `~/.codex/skills` 下分别建立每个技能的目录软链，最后一处用于兼容旧入口。

### Windows PowerShell

使用本地磁盘上的普通目录。安装脚本使用 Windows 目录联接（Junction），仓库本身不依赖 Git 检出软链。脚本优先用 `py -3`，其次用 `python3` 或 `python`。

```powershell
git clone git@github.com:dajiza/auto-skills.git "$HOME/auto-skills"
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location "$HOME/auto-skills" -ErrorAction Stop
.\scripts\install.ps1
if ($LASTEXITCODE -ne 0) { throw 'Check the reported conflicts' }
.\scripts\install.ps1 --check
```

如果设备策略不允许执行 ps1，且允许执行 Python，可在仓库根直接运行 `py -3 -B scripts/install.py` 和 `py -3 -B scripts/install.py --check`。

## 已有同名技能时

安装器先检查整个清单。遇到同名的独立目录、错链或断链时，默认报告并停止。先比较本机与仓库的差异。要保留的本地更新应先合并到仓库。**迁移不会自动合并本地修改**，它把冲突项移入用户主目录下的 `.auto-skills-backups/before-*/`，再建立入口。已经正确的入口和清单外的技能保持不变。备份留在本机。

确认以仓库版本为准后，在仓库根执行对应命令。

macOS

```bash
bash scripts/install.sh --migrate && bash scripts/install.sh --check
```

Windows PowerShell

```powershell
.\scripts\install.ps1 --migrate
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
.\scripts\install.ps1 --check
```

- `--check` 只检查，不写入。返回 0 表示文件系统入口正确，1 表示有待处理入口，2 表示参数、配置或安装错误。客户端是否加载需在各端的技能列表中核实。
- `--only auto-review` 限定单个技能，可与检查或迁移选项组合。
- 恢复时先确认备份目录和对应入口。只移动当前指向仓库的链接本身，再将备份内的原入口移回相同相对位置。不要递归删除链接目标。旧的 Codex 入口如依赖 Claude 路径，先恢复 Claude 目录。
- 使用自定义客户端配置路径时先核对位置。安装器面向默认用户目录，不会自动修改其他配置根。

## 日常更新

在任意一台机器上修改仓库主文件，核对 `git diff`，按需提交和推送。在其他机器上拉取。已有技能的内容通过链接更新，重复执行安装可补齐新技能。若本机有未提交的工作，先检查并保留它们。出现分叉时先处理分歧，不强制覆盖。

macOS

```bash
cd "$HOME/auto-skills" &&
git pull --ff-only &&
bash scripts/install.sh &&
bash scripts/install.sh --check
```

Windows PowerShell

```powershell
Set-Location "$HOME/auto-skills" -ErrorAction Stop
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw 'Pull failed' }
.\scripts\install.ps1
if ($LASTEXITCODE -ne 0) { throw 'Install failed' }
.\scripts\install.ps1 --check
```

新增全局技能时在仓库根创建 `<名称>/SKILL.md`，目录名与 YAML 的 name 保持一致，并在 skills.txt 登记。仓库搬迁后重新检查入口。删除或重命名技能时，安装器不会主动清理旧入口。项目专属技能继续随各自项目维护。

## 技能清单

| 技能 | 用途 |
| --- | --- |
| [auto-commit](auto-commit/SKILL.md) | 明确要求提交时分组处理本地变更 |
| [auto-doc](auto-doc/SKILL.md) | 更新项目文档与 API 说明 |
| [auto-review](auto-review/SKILL.md) | 只读审查，加载目标项目的补充约定 |
| [auto-fix-review](auto-fix-review/SKILL.md) | 核实审查意见，按授权修复 |
| [auto-review-fix-loop](auto-review-fix-loop/SKILL.md) | 独立审查、修复与复审 |
| [auto-linear-issues](auto-linear-issues/SKILL.md) | 按交付证据维护 Linear 任务 |
| [auto-memory-to-skill](auto-memory-to-skill/SKILL.md) | 整理当前项目的双端记忆、当前会话和历史聊天，更新并共享项目技能 |
| [auto-share-skill-to-codex](auto-share-skill-to-codex/SKILL.md) | 管理共享入口，检查软链与冲突 |
| [mcp-config](mcp-config/SKILL.md) | 指导管理两端的 MCP 配置 |
| [interface-design](interface-design/SKILL.md) | 设计工作台、管理后台和数据界面，复用项目的设计约定。[上游版本](https://github.com/Dammyjay93/interface-design/tree/2f9be3206855bcb2d1d0af262c8bae25cba6658d/.claude/skills/interface-design) |
| [ui-ux-pro-max](ui-ux-pro-max/SKILL.md) | 用 Python 3 在本地检索布局、配色、图表与交互建议。[上游版本](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/8509e35047841af7ea840330e6b583047bdbb724/.claude/skills/ui-ux-pro-max) |
| [web-design-guidelines](web-design-guidelines/SKILL.md) | 按随附的 Vercel 指南审查网页交互和可访问性。[上游版本](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines) |

仅部分技能需要客户端能力或额外工具，例如 Linear 连接、子代理或 Ruby。安装不授予服务访问权限，也不打开 Memory。[Codex 模板](templates/AGENTS.md) 和 [Claude 模板](templates/CLAUDE.md) 供手动参考，不自动写入用户配置。禁止将凭证、真实 MCP 配置、历史会话、记忆原文和备份放入本仓库。

### 第三方技能

interface-design、ui-ux-pro-max 和 web-design-guidelines 取自各自的上游仓库，清单中的链接固定到引入时的提交。技能目录与该提交逐文件一致，不直接修改上游文件；本仓库的说明写在这里，需要的行为调整另建技能。许可证沿用上游，引入时随技能复制的 `LICENSE` 在更新后继续保留。

更新时先取上游版本并查看差异，确认后再替换。在仓库根执行，地址、提交和路径取自清单链接。

```bash
work=$(mktemp -d) &&
git init -q "$work" &&
git -C "$work" fetch -q --depth 1 --filter=blob:none --no-tags "https://github.com/<所有者/仓库>.git" "<提交>" &&
git -C "$work" checkout -q FETCH_HEAD -- "<上游技能路径>" &&
diff -rq "<技能目录>" "$work/<上游技能路径>"
```

确认差异后用上游文件覆盖本仓库的技能目录，保留 `LICENSE`，更新清单里的版本链接，再运行安装检查和本地测试。需要逐文件核对时，比较 `git ls-files -s` 与 `git ls-tree -r <提交>` 里的文件哈希。

ui-ux-pro-max 的 `scripts/tests/` 随上游保留，用 `python3 -B -m unittest discover -s ui-ux-pro-max/scripts/tests` 运行。其中 test_catalog_refresh、test_catalog_summary_line_endings、test_design_system_tokens、test_relevance_evaluator 和 test_skill_script_paths 依赖完整的上游仓库，在本仓库会加载失败，其余模块可正常运行。

### 界面类技能的选择

三个界面类技能的 description 有重叠，按下面的口径选择，上游文件保持原样。

- interface-design：设计或实现后台、工作台、数据界面等产品界面。
- ui-ux-pro-max：按产品类型检索配色、字体、图表、交互和技术栈建议。
- web-design-guidelines：按 Vercel Web Interface Guidelines 检查已有前端代码。
- 通用代码审查仍用 auto-review。

## 本地测试

在仓库根运行 `python3 -B -m unittest discover -s tests -b`，Windows 可用 `py -3 -B -m unittest discover -s tests -b`。测试使用临时用户目录。

## 记忆整理的默认范围

直接调用 `$auto-memory-to-skill` 或 `/auto-memory-to-skill`，默认整理当前项目可用的 Claude Memory、Codex Memory、当前会话及两端非归档历史。按需更新或新建项目技能并共享，无需再次确认范围。全局技能需明确指定，不自动提交或推送。

首次回顾最近 90 天，以后从各平台上次成功处理的截止时间往前 7 天继续。每台机器、每个项目、每个平台独立记录时间，保存在用户主目录的 `.auto-skills-state/history/` 中。历史读取取决于客户端权限与能力。未完整处理的平台不推进进度。

追加“只预览”可先看结果且不写入，追加“不读历史”可跳过旧聊天，追加“全量回顾历史”可取消默认时间下限。
