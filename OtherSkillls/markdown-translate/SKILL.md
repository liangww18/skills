---
name: markdown-translate
description: >
  将 Markdown 文件翻译为中文（或其他语言），严格保持原始格式（HTML 标签、代码块、链接、徽章图片、锚点 ID 等）。
  支持文件路径和目录路径，自动备份原文件为 .bak。
  
  触发词：翻译 markdown、markdown 翻译、翻译 MD 文件、translate markdown、翻译保持格式。
agent_created: true
---

# Markdown 翻译技能

将 Markdown 文件翻译为中文（或其他语言），严格保持原始格式，并自动处理备份与文件替换。

## 标准工作流

### 步骤 0：判断参数类型

用户传入的参数可能是 **文件路径** 或 **目录路径**，按以下规则处理：

**如果是 `.md` 文件路径** → 直接翻译该文件（跳转到步骤 1）。

**如果是目录路径** → 使用 AskUserQuestion 工具询问用户：

> "你给的是一个目录路径。请选择要翻译的范围："
> - **选项 A：翻译该目录下所有 Markdown 文件（含子目录）**
> - **选项 B：仅翻译该目录下所有 SKILL.md 文件（含子目录）"

根据用户选择，用如下命令列出待翻译文件列表：

```bash
# 选项 A：所有 .md 文件
find "<目录路径>" -name "*.md" -type f

# 选项 B：仅 SKILL.md 文件
find "<目录路径>" -name "SKILL.md" -type f
```

然后遍历文件列表，对每个 `.md` 文件依次执行步骤 1~5。遍历过程中记录进度。

### 步骤 1：读取原文件

使用 Read 工具读取目标 Markdown 文件的完整内容。

### 步骤 2：备份原文件

使用以下脚本备份原文件（重命名为 `<原文件名>.bak`）：

```bash
python ~/.workbuddy/skills/markdown-translate/scripts/translate_md.py backup <markdown文件路径>
```

若 `.bak` 已存在则自动跳过，不会覆盖已有备份。

### 步骤 3：翻译内容

按照 `references/translation_rules.md` 中的规则逐段翻译：

**必须保留原样（不翻译）：**
- 代码块（` ``` ``` `）内的所有内容
- 行内代码（`` `...` ``）
- HTML 标签名和属性名
- 所有 URL 链接地址（href、src 等）
- Markdown 目录中 `()` 内的锚点 ID（如 `#what-are-codex-skills`）
- 文件路径、命令行参数
- 徽章图片链接
- 技术专有名词和品牌名（Codex、Slack、GitHub 等）

**需要翻译为中文：**
- 正文段落、标题、列表项的自然语言文字
- HTML 可见文字（`<b>`, `<p>` 等标签内文字）
- 图片 alt 属性文字
- 链接的显示文字（`[显示文字](url)` 中 `[]` 内的部分）
- 引用块文字（`> ...`）
- 代码注释中的自然语言部分

**目录锚点处理（关键）：**
```markdown
# 原文
- [What Are Codex Skills?](#what-are-codex-skills)

# 翻译后 —— 锚点 ID 保持英文不变
- [什么是 Codex 技能？](#what-are-codex-skills)
```

### 步骤 4：将翻译内容写入原文件

使用 Write 工具将翻译后的完整内容覆盖写入原文件路径（保持原文件名不变）。

### 步骤 5：验证

用 Bash 确认两个文件均存在且大小合理：

```bash
ls -la <原文件路径> <原文件路径>.bak
```

## 文件产物说明

| 文件 | 内容 |
|------|------|
| `<原文件名>` | 翻译后的中文版（覆盖原名） |
| `<原文件名>.bak` | 原英文备份 |

## 辅助脚本

| 脚本 | 用途 |
|------|------|
| `scripts/translate_md.py` | 备份文件、写入翻译结果的命令行工具 |
| `scripts/extract_translatable.py` | 扫描 Markdown 文件，标记哪些行需要翻译、哪些需要保留，辅助人工翻译 |

查看翻译规则详情：`references/translation_rules.md`

## 注意事项

- 翻译完成后目录锚点必须与原英文锚点保持一致，否则目录内部跳转会失效。
- 不要翻译 YAML frontmatter 中的键名（`name:`, `description:` 等）。
- 若用户指定了其他目标语言（非中文），同样遵循上述格式保留规则，仅文字语言不同。
