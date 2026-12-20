---
name: mcp-config
description: MCP Server 配置管理指南(Claude Code + Codex 双工具)。当用户想要添加、修改、删除、查看 MCP server 配置，或询问 MCP 配置路径、存储位置、管理方式时触发。也适用于用户说"加个 MCP"、"配置 MCP"、"MCP 放哪里"等场景。
---

# MCP Server 配置管理

> 本 skill 文档因 symlink 被 Claude 与 Codex 共用，**只维护这一份**。
> 先确定用户要管理的平台和范围。管理一个平台时不要自动修改另一个。两端分别核验当前生效配置。

## 配置位置对照

| Scope | Claude Code | Codex | 说明 |
|-------|-------------|-------|------|
| User（全局） | `~/.claude.json` → `mcpServers`（JSON） | `~/.codex/config.toml` → `[mcp_servers.*]`（TOML） | 当前用户所有项目通用（推荐） |
| Project（项目） | 项目根 `.mcp.json`（JSON，可提交 git） | `<repo>/.codex/config.toml` → `[mcp_servers.*]`（需 trust 项目） | 项目/团队共享 |
| Local（本地） | `~/.claude.json` 中该项目的条目 → `mcpServers`（JSON） | 无对应项 | 项目私有，不随仓库共享；`claude mcp add` 不带 `-s` 时的默认值 |

优先核对当前客户端文档、项目信任状态与命令帮助。不要假设 Claude 的 .mcp.json 会自动同步到 Codex。

### Codex TOML 格式（易错点）

- 顶层 key 必须是 `mcp_servers`（下划线），**不是** `mcp.servers`（带点，旧写法，无效 — openai/codex#3441）。
- HTTP 类型：`[mcp_servers.figma]` + `url = "https://..."`
- stdio 类型：`[mcp_servers.mysql]` + `command = "npx"` + `args = ["-y", "...", ...]`
- 对照当前版本的配置层级检查命令行参数、项目和用户配置，注意管理员强制策略。

## 操作命令

### 添加

```bash
# === Claude Code ===
# HTTP 类型（figma、linear）
claude mcp add --transport http -s user <name> <url>
# HTTP 类型带请求头（鉴权）
claude mcp add --transport http -s user <name> <url> --header "Authorization: Bearer <token>"
# stdio 类型（mysql、postgres）
claude mcp add -s user <name> -- <command> [args...]
# 用 JSON 一次写入（stdio、SSE、HTTP）
claude mcp add-json -s user <name> '<json>'

# === Codex（先核对当前版本的 codex mcp add --help 和目标作用域）===
# HTTP 类型
codex mcp add <name> --url <url>
# stdio 类型
codex mcp add <name> -- <command> [args...]
# 带 env（仅 stdio）
codex mcp add <name> --env KEY=VALUE -- <command> [args...]
```

Claude 的 `-s` 不写时默认是 `local`，按目标作用域显式写出。

> 在终端用 `command -v codex`、`codex --version` 和 `codex mcp --help` 核实实际入口。桌面版与终端版可能不同，按当前应用提供的路径检查，不硬编码安装目录。

### 查看 / 删除

以下是操作参考。先确认目标与授权，输出可能含有密钥或连接串，不得原样展示。

```bash
# Claude Code
claude mcp list            # 列出所有 server 及连接状态
claude mcp get <name>      # 单个详情（含 scope 和完整配置）
claude mcp remove <name> -s user

# Codex
codex mcp list
codex mcp get <name>
codex mcp remove <name>
```

## 核心原则

1. 优先使用所选平台支持目标作用域的命令，需要直接编辑时只改指定段落。
2. **Claude 常规 MCP 写 user 级 `~/.claude.json`** — 不要往 `~/.claude/settings.json` 的 `mcpServers` 写常规 server（官方文档未把 settings.json 列为 MCP 配置位置）。
3. Codex 按所选作用域使用上表对应的 config.toml 和 `[mcp_servers.*]`，键名使用下划线。
4. 只有明确要求两端都配置时才分别操作。避免在命令行、提交文件、聊天输出中暴露凭证。
5. 添加后先脱敏检查静态配置。涉及连接或探测敏感系统的命令（包括可能进行健康检查的列表命令）先说明用途并取得当前会话明确授权。

## 验证实际配置

- Claude：按作用域核对。user 级读 `~/.claude.json` 顶层的 `mcpServers`，local 级读其中该项目的条目，project 级读项目根的 `.mcp.json`。用 `claude mcp get <name>` 可查看实际生效的 scope。
- Codex：按目标作用域检查用户及受信项目的 `[mcp_servers.*]` 配置段。
