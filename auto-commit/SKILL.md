---
name: auto-commit
description: 用户明确要求执行本地 Git 提交时，按授权范围分组并生成中文提交记录。仅暂存、审查、拟提交信息或预览时不触发提交。
---

# Auto Commit

仅当用户明确要求实际提交或明确执行 /auto-commit、$auto-commit 时，才可提交指定范围。提及技能、自动匹配、只要求暂存、写提交信息、预览、审查、推送或询问如何提交，都不构成提交授权。只要求暂存时仅暂存指定改动并停止。

## 规则

1. 运行 `git status` 和 `git diff`（含 staged 和 unstaged）查看所有变更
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

3. 逐组按范围暂存并核对实际将提交的差异，确认无无关内容后逐组提交。仅提交已暂存内容时不得重新暂存整份文件。
4. 完成后展示最终 `git status` 和 `git log --oneline`
