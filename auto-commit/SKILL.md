---
name: auto-commit
description: 用户明确要求执行本地 Git 提交时，按授权范围分组并生成中文提交记录。仅暂存、审查、拟提交信息或预览时不触发提交。
---

# Auto Commit

仅当用户明确要求实际提交或明确执行 /auto-commit、$auto-commit 时，才可提交指定范围。提及技能、自动匹配、只要求暂存、写提交信息、预览、审查、推送或询问如何提交，都不构成提交授权。只要求暂存时仅暂存指定改动并停止。

## 规则

1. 运行 `git status` 和 `git diff`（含 staged 和 unstaged）查看所有变更。`git diff` 不显示未跟踪文件，用 `git status --short --untracked-files=all` 展开未跟踪目录并逐个核对内容
2. 查看最近的 `git log --oneline -10` 了解 commit message 风格
3. 根据变更的逻辑关联进行分组，每组生成一个 commit：
   - 同一功能/模块的变更归为一组
   - migration 文件与对应的数据模型变更归为一组
   - 无关联的 bug fix 独立成组
   - 文档/配置变更独立成组
4. **不要添加 `Co-Authored-By` 行**，作者只有用户一人
5. commit message 用中文，风格参考最近的 commit history
6. **不要 git push**，只做本地 commit
7. 确认授权和范围后展示分组计划。保留无关的预暂存变更，不重置索引，不混入用户未授权的改动。部分暂存或同一文件混有无关改动时，先核对要提交的具体内容，无法安全分离时询问。

## 执行步骤

1. 收集变更信息（git status + git diff）
2. 将变更分组并列出计划，格式如：

   ```
   Commit 1: feat(xxx): 描述
     - file1.ts
     - file2.ts

   Commit 2: fix(yyy): 描述
     - file3.ts
   ```

3. 按明确的文件范围逐组暂存，不用 `git add .` 或 `git add -A`。暂存前检查不纳入提交的内容：密钥和凭证、个人配置、`.DS_Store` 等系统文件、大文件、构建产物和临时文件。暂存后用 `git diff --cached --stat` 和实际差异再核对一次，确认无无关内容后逐组提交。仅提交已暂存内容时不得重新暂存整份文件。
4. 完成后展示最终 `git status` 和 `git log --oneline`
5. 输出末尾检查 env 变更，见下节

## env 变更提醒

自动部署只发布代码，不会更新 env。多数项目提交后会自动部署，但 env 改动需要手动同步才生效，所以每次执行结束前检查一次，有变更就在输出最后单独提一行，方便用户看到后去操作。

**判定**：以下任一成立就要提醒（env 文件指文件名匹配 `.env`、`.env.*`、`*.env`、`env-example*`）：

- 本次提交的文件里有 env 文件
- `git status` 里有未提交的 env 文件变更
- 本轮对话中改过被 `.gitignore` 忽略的本地 env 文件（`git status` 不显示，靠对话记录判断）

以上都不成立时不输出这一节。

**写法**：放在输出最后，单独成节，写明改了哪些文件和哪些变量，让用户不用再翻 diff：

```
**env 有变更，需手动同步后才生效（自动部署不会更新）**

- `.env.production`：`SHOP_POOL_MAX`、`SHOP_POOL_IDLE_MS`
- `env-example-relational`：新增 `AI_REPLY_QUEUE_ENABLED`

→ 请到部署环境手动更新以上变量
```

- 只写变量名，不写出变量的值（env 里通常有密钥）
- 这里只做提醒，不要自行去改部署环境、参数存储或服务器上的配置
