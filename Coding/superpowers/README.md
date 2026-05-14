# Superpowers

Superpowers 是基于一组可组合的"技能（skills）"构建的完整软件开发工作流，配合一些初始化指令，确保你的编码助手能够正确使用这些技能。

## 工作原理

从你启动编码助手的那一刻起，它就开始工作了。当它发现你在构建某个东西时，它**不会**直接跳进代码编写。而是退一步，先问你真正想做什么。

一旦它从对话中提炼出需求规格说明，就会以足够短小、便于阅读和消化的片段展示给你。

在你确认设计方案后，你的助手会整理出一份实现计划——清晰到即使是一个品味不佳、缺乏判断力、没有项目背景知识、又抗拒测试的热情初级工程师也能照着执行。计划强调真正的红/绿 TDD、YAGNI（你不会需要它）和 DRY 原则。

接下来，一旦你说"开始"，它就会启动一个**子助手驱动开发（subagent-driven-development）**流程，让多个助手逐个处理每项工程任务，检查并审查它们的工作，然后继续推进。Claude 连续自主工作一两个小时而不偏离你制定的计划，这并不罕见。

还有很多细节，但以上是系统的核心。由于技能会自动触发，你不需要做任何额外操作。你的编码助手自然就拥有了 Superpowers。

## 赞助

如果 Superpowers 帮你创造了收入，而你也有意向，我将非常感谢你考虑[赞助我的开源工作](https://github.com/sponsors/obra)。

谢谢！

- Jesse

## 安装

**注意：** 不同平台的安装方式有所区别。Claude Code 或 Cursor 内置了插件市场。Codex 和 OpenCode 需要手动配置。

### Claude Code 官方市场

Superpowers 可通过[官方 Claude 插件市场](https://claude.com/plugins/superpowers)获取

从 Claude 市场安装插件：

```bash
/plugin install superpowers@claude-plugins-official
```

### Claude Code（通过插件市场）

在 Claude Code 中，先注册市场：

```bash
/plugin marketplace add obra/superpowers-marketplace
```

然后从该市场安装插件：

```bash
/plugin install superpowers@superpowers-marketplace
```

### Cursor（通过插件市场）

在 Cursor Agent 聊天中，从市场安装：

```text
/add-plugin superpowers
```

或者在插件市场中搜索 "superpowers"。

### Codex

告诉 Codex：

```
Fetch and follow instructions from https://raw.githubusercontent.com/obra/superpowers/refs/heads/main/.codex/INSTALL.md
```

**详细文档：** [docs/README.codex.md](docs/README.codex.md)

### OpenCode

告诉 OpenCode：

```
Fetch and follow instructions from https://raw.githubusercontent.com/obra/superpowers/refs/heads/main/.opencode/INSTALL.md
```

**详细文档：** [docs/README.opencode.md](docs/README.opencode.md)

### GitHub Copilot CLI

```bash
copilot plugin marketplace add obra/superpowers-marketplace
copilot plugin install superpowers@superpowers-marketplace
```

### Gemini CLI

```bash
gemini extensions install https://github.com/obra/superpowers
```

更新：

```bash
gemini extensions update superpowers
```

### 验证安装

在你选择的平台上启动一个新会话，然后提出一个应该触发技能的需求（例如，"帮我规划这个功能"或"我们来调试这个问题"）。助手应当自动调用相关的 superpowers 技能。

## 基本工作流

1. **brainstorming（头脑风暴）** - 在编写代码前激活。通过提问来完善粗略想法，探索替代方案，分部分展示设计以供验证。保存设计文档。

2. **using-git-worktrees（使用 Git 工作树）** - 设计批准后激活。在新分支上创建隔离工作空间，运行项目设置，验证干净的测试基线。

3. **writing-plans（编写计划）** - 设计批准后激活。将工作拆分为小任务（每个 2-5 分钟）。每个任务包含精确的文件路径、完整代码和验证步骤。

4. **subagent-driven-development（子助手驱动开发）** 或 **executing-plans（执行计划）** - 有计划后激活。为每个任务分派新的子助手，进行两阶段审查（先检查规格符合性，再检查代码质量），或批量执行并设置人工检查点。

5. **test-driven-development（测试驱动开发）** - 实现过程中激活。强制 RED-GREEN-REFACTOR 循环：编写会失败的测试，观察其失败，编写最精简代码，观察其通过，提交。删除测试之前编写的代码。

6. **requesting-code-review（请求代码审查）** - 任务之间激活。对照计划审查，按严重程度报告问题。关键问题会阻止进度。

7. **finishing-a-development-branch（完成开发分支）** - 任务完成时激活。验证测试，提供选项（合并/PR/保留/丢弃），清理工作树。

**助手在任何任务之前都会检查相关技能。** 这是强制工作流，而非建议。

## 内含内容

### 技能库

**测试**
- **test-driven-development（测试驱动开发）** - RED-GREEN-REFACTOR 循环（包含测试反模式参考）

**调试**
- **systematic-debugging（系统化调试）** - 4 阶段根因分析流程（包含根因追踪、纵深防御、基于条件的等待技术）
- **verification-before-completion（完成前验证）** - 确保问题确实被修复

**协作**
- **brainstorming（头脑风暴）** - 苏格拉底式设计完善
- **writing-plans（编写计划）** - 详细的实现计划
- **executing-plans（执行计划）** - 带检查点的批量执行
- **dispatching-parallel-agents（派发并行助手）** - 并发子助手工作流
- **requesting-code-review（请求代码审查）** - 审查前检查清单
- **receiving-code-review（接收代码审查）** - 响应反馈
- **using-git-worktrees（使用 Git 工作树）** - 并行开发分支
- **finishing-a-development-branch（完成开发分支）** - 合并/PR 决策工作流
- **subagent-driven-development（子助手驱动开发）** - 快速迭代，两阶段审查（先检查规格符合性，再检查代码质量）

**元技能**
- **writing-skills（编写技能）** - 遵循最佳实践创建新技能（包含测试方法论）
- **using-superpowers（使用 Superpowers）** - 技能系统入门介绍

## 核心理念

- **测试驱动开发** - 始终先写测试
- **系统化优于临时方案** - 流程优于猜测
- **降低复杂性** - 以简洁为首要目标
- **证据优于声明** - 在宣布成功之前先验证

了解更多：[Superpowers for Claude Code](https://blog.fsck.com/2025/10/09/superpowers/)

## 贡献

技能直接存放在此仓库中。要贡献：

1. Fork 仓库
2. 为你的技能创建一个分支
3. 遵循 `writing-skills` 技能来创建和测试新技能
4. 提交 PR

完整指南请参阅 `skills/writing-skills/SKILL.md`。

## 更新

更新插件时技能会自动更新：

```bash
/plugin update superpowers
```

## 许可协议

MIT 许可协议 — 详见 LICENSE 文件

## 社区

Superpowers 由 [Jesse Vincent](https://blog.fsck.com) 及 [Prime Radiant](https://primeradiant.com) 的其他成员共同构建。

如需社区支持、提问或分享你用 Superpowers 构建的项目，请加入我们的 [Discord](https://discord.gg/Jd8Vphy9jq)。

## 支持

- **Discord**：[加入我们的 Discord](https://discord.gg/Jd8Vphy9jq)
- **Issues**：https://github.com/obra/superpowers/issues
- **Marketplace**：https://github.com/obra/superpowers-marketplace
