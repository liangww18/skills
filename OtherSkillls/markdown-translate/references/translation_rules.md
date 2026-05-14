# Markdown 翻译规则参考

## 原则

翻译 Markdown 文件时，核心目标是：**自然语言文本全部翻译为目标语言，技术结构原样保留**。

---

## 必须保留（不翻译）的内容

| 类型 | 示例 | 说明 |
|------|------|------|
| 代码块内容 | ` ```bash ... ``` ` | 代码块内所有内容，包括注释中的技术标识符 |
| 行内代码 | `` `SKILL.md` `` | 反引号包裹的内容 |
| URL 链接地址 | `https://example.com` | href、src 等属性中的 URL |
| HTML 标签和属性名 | `<img src="..." alt="...">` | 标签名和属性名保留；alt/title 等文字属性的值可翻译 |
| Markdown 锚点 ID | `{#what-are-codex-skills}` | 用于内部跳转，修改会导致链接失效 |
| 目录锚点链接 | `[...](#what-are-codex-skills)` | `()` 内的锚点保留原文，`[]` 内的显示文字可翻译 |
| 文件路径 / 命令 | `~/.codex/skills/` | 路径、命令、参数名 |
| 徽章图片 | `![Awesome](https://awesome.re/badge.svg)` | badge 图片链接保留；alt 文字可翻译 |
| YAML frontmatter 键名 | `name:`, `description:` | 键名保留；值可翻译（视场景） |
| 技术名词 / 品牌名 | `Codex`, `Slack`, `GitHub` | 专有名词、产品名不翻译 |

---

## 需要翻译的内容

| 类型 | 示例 |
|------|------|
| 正文段落 | 普通描述文字 |
| 标题文字 | `## What Are Codex Skills?` → `## 什么是 Codex 技能？` |
| 列表项文字 | `- Install one or more skills` → `- 安装一个或多个技能` |
| 链接显示文字 | `[See how →](./connect/)` → `[了解更多 →](./connect/)` |
| HTML 中的可见文字 | `<b>Join thousands...</b>` → `<b>加入数千名...</b>` |
| 图片 alt 文字 | `alt="PRs Welcome"` → `alt="欢迎 PR"` |
| 引用块文字 | `> **Want skills that...** ` |
| 代码块内的注释（自然语言部分）| `# Install one or more skills` → `# 安装一个或多个技能` |

---

## 目录锚点处理规则（重要）

Markdown 目录中的条目形如：
```markdown
- [Section Title](#section-id)
```

**处理方式：**
- `[]` 内的显示文字 → 翻译为中文
- `()` 内的锚点 `#section-id` → **保持原文不变**

原因：锚点 ID 由原标题自动生成，若标题已翻译为中文但锚点未同步，则跳转失效。
保留英文锚点可确保目录链接始终可用。

**示例：**
```markdown
# 原文目录
- [What Are Codex Skills?](#what-are-codex-skills)

# 翻译后
- [什么是 Codex 技能？](#what-are-codex-skills)   ← 锚点不变
```

---

## 章节标题翻译策略

- 标题文字翻译为中文
- 标题本身也作为该段落的锚点来源；若目录已保留英文锚点，则标题翻译不影响跳转

---

## 常见中文翻译约定

| 英文 | 中文 |
|------|------|
| skill | 技能 |
| workflow | 工作流 |
| frontmatter | 前言 / 元数据 |
| progressive disclosure | 渐进式披露 |
| metadata | 元数据 |
| PR (Pull Request) | PR（保留缩写） |
| Issue | Issue（保留英文） |
| agent | 智能体 |
| harness | 工具链 |
| token | Token（保留英文） |
| bus factor | 巴士因子 |
