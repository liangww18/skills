---
name: install-skill
description: This skill should be used when the user wants to install multiple skills at once from a folder containing multiple skill subdirectories. Each subdirectory must contain a SKILL.md file with YAML frontmatter. When an AI agent loads this skill, it first self-detects its own platform to determine the skill installation directory, then batch-installs all valid skills. Triggers on requests like "批量安装技能", "一次性安装多个技能", "从文件夹安装所有技能", "batch install skills", "install multiple skills at once", "install all skills from folder".
agent_created: true
---

# 批量安装技能（通用版）

从包含多个技能子目录的文件夹中，一次性批量安装所有有效技能。

AI agent 加载本技能时，**第一步必须先自我检测当前运行平台及其技能存储路径**，再执行安装。

---

## 步骤 1：自我检测 — 确定技能安装目录

AI agent 需要根据自身运行环境，确定当前平台的用户级技能安装目录。

### 平台检测对照表

| 检测方式 | 平台 | 用户级技能目录 | 项目级技能目录 | 安装方式 |
|----------|------|----------------|----------------|----------|
| 检查 `~/.workbuddy/` 是否存在 | WorkBuddy | `~/.workbuddy/skills/` | `{workspace}/.workbuddy/skills/` | 目录拷贝 |
| 检查 `~/.claude/` 或 `CODE_CLAUDE` 环境变量 | Claude Code | `~/.claude/plugins/` | — | 使用 `/plugin install` 命令 |
| 检查 `CURSOR_HOME` 环境变量 | Cursor | Cursor 插件市场 | — | 使用 `/add-plugin` 命令 |
| 检查当前项目下 `.codex/` 目录 | Codex | — | `.codex/skills/` | fetch & follow 脚本 |
| 检查当前项目下 `.opencode/` 目录 | OpenCode | — | `.opencode/` | fetch & follow 脚本 |
| `copilot` 命令在 PATH 中 | GitHub Copilot | — | — | 使用 `copilot plugin install` 命令 |
| `gemini` 命令在 PATH 中 | Gemini CLI | — | — | 使用 `gemini extensions install` 命令 |

### 检测逻辑（伪代码）

```
if ~/.workbuddy/ exists:
    platform = "WorkBuddy"
    user_skill_dir = ~/.workbuddy/skills/
elif ~/.claude/ exists:
    platform = "Claude Code"
    # Claude Code 使用 /plugin install 命令安装，不支持目录拷贝
    # 提醒用户逐一手动安装
elif 当前目录下有 .codex/:
    platform = "Codex"
    # Codex 使用 fetch & follow 指令安装
elif ...其余平台检查:
    ...
else:
    # 无法确定平台，询问用户技能安装目录
    prompt user for target skill directory
```

### 各平台安装指引

**目录拷贝类（WorkBuddy）：**
- 用户级：目标路径 = `~/.workbuddy/skills/`
- 项目级：目标路径 = `{workspace}/.workbuddy/skills/`
- 使用本技能自带的批量安装脚本

**命令安装类（Claude Code、Cursor、Copilot、Gemini CLI）：**
- 这些平台使用内置的插件/扩展管理命令安装技能
- 不支持目录拷贝，需逐一手动安装
- 告知用户：建议逐个使用平台命令安装，例如：
  - Claude Code: `/plugin install <技能名>`
  - Cursor: `/add-plugin <技能名>`
  - Copilot: `copilot plugin install <技能名>`
  - Gemini CLI: `gemini extensions install <技能URL>`

**自定义/未知平台：**
- 询问用户技能安装的目标目录
- 回退到目录拷贝方式

---

## 步骤 2：确认源文件夹结构

每个有效技能子目录的必需结构：

```
<技能名>/
├── SKILL.md           # 必需：含 YAML frontmatter（name + description）
├── scripts/           # 可选：辅助脚本
├── references/        # 可选：参考文档
└── assets/            # 可选：资源文件
```

**SKILL.md 的 frontmatter 必须包含：**
- `name:` - 技能名称
- `description:` - 技能触发描述
- `agent_created: true` - 如果是 AI 创建的技能（非必需，但推荐）

扫描源文件夹，列出所有含 `SKILL.md` 的有效技能供用户确认。

---

## 步骤 3：执行批量安装

### 方式 A：使用批量安装脚本（推荐，适用于目录拷贝类平台）

```powershell
# Windows
powershell -ExecutionPolicy Bypass <skill_path>/scripts/batch-install-skills.ps1 -SourcePath "<源文件夹路径>" -TargetPath "<目标目录>"
```

```bash
# Linux / macOS
python3 <skill_path>/scripts/batch-install-skills.py --source "<源文件夹路径>" --target "<目标目录>"
```

### 方式 B：手动一行命令

Windows (PowerShell)：
```powershell
Get-ChildItem "<源文件夹路径>" -Directory | Where-Object { Test-Path "$($_.FullName)\SKILL.md" } | ForEach-Object { Copy-Item $_.FullName "<目标目录>\$($_.Name)" -Recurse }
```

Linux / macOS (Bash)：
```bash
for dir in "<源文件夹路径>"/*/; do
  if [ -f "$dir/SKILL.md" ]; then
    cp -r "$dir" "<目标目录>/$(basename "$dir")"
  fi
done
```

---

## 步骤 4：安装后验证

确认技能已安装到目标目录：

```powershell
# Windows
Get-ChildItem "<目标目录>" -Directory | Select-Object Name
```

```bash
# Linux / macOS
ls -d "<目标目录>"/*/
```

---

## 技能通用规则

- **安装 = 将技能目录拷贝到目标路径**（仅对目录拷贝类平台有效）
- **本质**：每个平台对"技能"的定义不同（WorkBuddy 的 skill、Claude Code 的 plugin、Gemini 的 extension 等），但目录结构模式相似
- 不含 `SKILL.md` 的子目录不是有效技能，自动忽略
- 如果目标目录下已有同名技能，跳过不覆盖（除非用户要求强制覆盖）
- 安装后通常新会话生效，无需重启

## 脚本说明

| 脚本 | 用途 |
|------|------|
| `scripts/batch-install-skills.ps1` | Windows 批量安装脚本 |
| `scripts/batch-install-skills.py` | 跨平台批量安装脚本（Python） |
