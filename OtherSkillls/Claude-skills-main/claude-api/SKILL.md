---
name: claude-api
description: "构建、调试和优化 Claude API / Anthropic SDK 应用。使用此技能构建的应用应包含提示缓存。也处理在 Claude 模型版本之间迁移现有 Claude API 代码（4.5 → 4.6、4.6 → 4.7、已退役模型替换）。触发条件：代码导入 `anthropic`/`@anthropic-ai/sdk`；用户询问 Claude API、Anthropic SDK 或托管代理（Managed Agents）；用户在文件中添加/修改/调优 Claude 功能（缓存、思考、压缩、工具使用、批量、文件、引用、记忆）或模型（Opus/Sonnet/Haiku）；关于 Anthropic SDK 项目中提示缓存/缓存命中率的问题。跳过：文件导入 `openai`/其他提供商 SDK，文件名类似 `*-openai.py`/`*-generic.py`，提供商无关的代码，通用编程/机器学习。"
license: 完整条款见 LICENSE.txt
---

# 使用 Claude 构建 LLM 驱动的应用

此技能帮助您使用 Claude 构建 LLM 驱动的应用。根据您的需求选择合适的界面，检测项目语言，然后阅读相关的语言特定文档。

## 开始之前

扫描目标文件（如果没有目标文件，则扫描提示和项目）中非 Anthropic 提供商的标记——`import openai`、`from openai`、`langchain_openai`、`OpenAI(`、`gpt-4`、`gpt-5`、文件名如 `agent-openai.py` 或 `*-generic.py`，或任何保持代码提供商中立的明确指示。如果发现任何此类标记，停止并告知用户此技能生成 Claude/Anthropic SDK 代码；询问他们是否要将文件切换到 Claude 或想要非 Claude 实现。不要用 Anthropic SDK 调用编辑非 Anthropic 文件。

## 输出要求

当用户要求您添加、修改或实现 Claude 功能时，您的代码必须通过以下方式之一调用 Claude：

1. **官方 Anthropic SDK**，使用项目所用语言的 SDK（`anthropic`、`@anthropic-ai/sdk`、`com.anthropic.*` 等）。当项目存在支持的 SDK 时，这是默认选项。
2. **原始 HTTP**（`curl`、`requests`、`fetch`、`httpx` 等）——仅当用户明确要求 cURL/REST/原始 HTTP、项目是 shell/cURL 项目，或该语言没有官方 SDK 时。

切勿混用两者——不要在 Python 或 TypeScript 项目中因为感觉更轻量而使用 `requests`/`fetch`。切勿回退到 OpenAI 兼容的适配层。

**切勿猜测 SDK 用法。** 函数名、类名、命名空间、方法签名和导入路径必须来自明确的文档——要么是本技能中的 `{lang}/` 文件，要么是 `shared/live-sources.md` 中列出的官方 SDK 仓库或文档链接。如果您需要的绑定在技能文件中没有明确记录，请在编写代码前使用 WebFetch 从 `shared/live-sources.md` 获取相关 SDK 仓库。不要从 cURL 形状或其他语言的 SDK 推断 Ruby/Java/Go/PHP/C# 的 API。

## 默认值

除非用户另有要求：

对于 Claude 模型版本，请使用 Claude Opus 4.7，您可以通过精确的模型字符串 `claude-opus-4-7` 访问。对于任何稍微复杂的事情，请默认使用自适应思考（`thinking: {type: "adaptive"}`）。最后，对于可能涉及长输入、长输出或高 `max_tokens` 的任何请求，请默认使用流式传输——它可以防止请求超时。如果不需要处理单个流事件，请使用 SDK 的 `.get_final_message()` / `.finalMessage()` 辅助方法获取完整响应。

---

## 子命令

如果此提示底部的用户请求是一个裸子命令字符串（非散文），则搜索本文档中的所有**子命令**表——包括下面附加章节中的任何表——并直接跟随匹配的操作列。这允许用户通过 `/claude-api <subcommand>` 调用特定流程。如果文档中没有匹配的表，则将请求视为普通散文。

---

## 语言检测

在阅读代码示例之前，确定用户使用的语言：

1. **查看项目文件**以推断语言：

   - `*.py`、`requirements.txt`、`pyproject.toml`、`setup.py`、`Pipfile` → **Python**——从 `python/` 读取
   - `*.ts`、`*.tsx`、`package.json`、`tsconfig.json` → **TypeScript**——从 `typescript/` 读取
   - `*.js`、`*.jsx`（不存在 `.ts` 文件） → **TypeScript**——JS 使用相同的 SDK，从 `typescript/` 读取
   - `*.java`、`pom.xml`、`build.gradle` → **Java**——从 `java/` 读取
   - `*.kt`、`*.kts`、`build.gradle.kts` → **Java**——Kotlin 使用 Java SDK，从 `java/` 读取
   - `*.scala`、`build.sbt` → **Java**——Scala 使用 Java SDK，从 `java/` 读取
   - `*.go`、`go.mod` → **Go**——从 `go/` 读取
   - `*.rb`、`Gemfile` → **Ruby**——从 `ruby/` 读取
   - `*.cs`、`*.csproj` → **C#**——从 `csharp/` 读取
   - `*.php`、`composer.json` → **PHP**——从 `php/` 读取

2. **如果检测到多种语言**（例如同时存在 Python 和 TypeScript 文件）：

   - 检查用户当前文件或问题涉及哪种语言
   - 如果仍然模糊，询问："我检测到 Python 和 TypeScript 文件。您使用哪种语言进行 Claude API 集成？"

3. **如果无法推断语言**（空项目、无源文件或不受支持的语言）：

   - 使用 AskUserQuestion 提供选项：Python、TypeScript、Java、Go、Ruby、cURL/原始 HTTP、C#、PHP
   - 如果 AskUserQuestion 不可用，默认使用 Python 示例并注明："显示 Python 示例。如果您需要其他语言，请告知。"

4. **如果检测到不支持的语言**（Rust、Swift、C++、Elixir 等）：

   - 建议使用 `curl/` 中的 cURL/原始 HTTP 示例，并注明社区 SDK 可能存在
   - 提供使用 Python 或 TypeScript 示例作为参考实现的选项

5. **如果用户需要 cURL/原始 HTTP 示例**，从 `curl/` 读取。

### 语言特定功能支持

| 语言       | 工具运行器 | 托管代理     | 说明                                  |
| ---------- | ---------- | ------------ | ------------------------------------- |
| Python     | 是（测试版）| 是（测试版） | 完全支持——`@beta_tool` 装饰器         |
| TypeScript | 是（测试版）| 是（测试版） | 完全支持——`betaZodTool` + Zod         |
| Java       | 是（测试版）| 是（测试版） | 带注解类的测试版工具使用              |
| Go         | 是（测试版）| 是（测试版） | `toolrunner` 包中的 `BetaToolRunner`  |
| Ruby       | 是（测试版）| 是（测试版） | 测试版中的 `BaseTool` + `tool_runner` |
| C#         | 否          | 否           | 官方 SDK                              |
| PHP        | 是（测试版）| 是（测试版） | `BetaRunnableTool` + `toolRunner()`   |
| cURL       | 不适用      | 是（测试版） | 原始 HTTP，无 SDK 功能                |

> **托管代理代码示例**：为 Python、TypeScript、Go、Ruby、PHP、Java 和 cURL 提供了语言特定的 README（`{lang}/managed-agents/README.md`、`curl/managed-agents.md`）。阅读您语言的 README 以及语言无关的 `shared/managed-agents-*.md` 概念文件。**代理是持久的——创建一次，通过 ID 引用。** 存储 `agents.create` 返回的代理 ID，并将其传递给每个后续的 `sessions.create`；不要在请求路径中调用 `agents.create`。Anthropic CLI 是从版本控制的 YAML 创建代理和环境的一种便捷方式——其 URL 在 `shared/live-sources.md` 中。如果您需要的绑定未在 README 中显示，请从 `shared/live-sources.md` WebFetch 相关条目，而不是猜测。C# 目前不支持托管代理；请使用 cURL 风格的原始 HTTP 请求访问 API。

---

## 应该使用哪个界面？

> **从简单开始。** 默认选择满足您需求的最简单层级。单次 API 调用和工作流处理大多数用例——只有当任务真正需要开放式、模型驱动的探索时才使用代理。

| 用例                                        | 层级            | 推荐界面                    | 原因                                                          |
| ------------------------------------------- | --------------- | --------------------------- | ------------------------------------------------------------ |
| 分类、摘要、提取、问答                      | 单次 LLM 调用   | **Claude API**              | 一次请求，一次响应                                            |
| 批量处理或嵌入                              | 单次 LLM 调用   | **Claude API**              | 专用端点                                                      |
| 代码控制逻辑的多步骤管道                    | 工作流          | **Claude API + 工具使用**   | 您编排循环                                                    |
| 使用您自己的工具的自定义代理                | 代理            | **Claude API + 工具使用**   | 最大灵活性                                                    |
| 服务器管理的有状态代理（带工作空间）         | 代理            | **托管代理（Managed Agents）** | Anthropic 运行循环并托管工具执行沙箱                           |
| 持久化、版本化的代理配置                    | 代理            | **托管代理（Managed Agents）** | 代理是存储对象；会话固定到某个版本                             |
| 带文件挂载的长运行多轮代理                  | 代理            | **托管代理（Managed Agents）** | 每会话容器、SSE 事件流、Skills + MCP                          |

> **注意：** 当您希望 Anthropic 运行代理循环并托管工具执行的容器时，托管代理是正确的选择——文件操作、bash、代码执行都在每会话工作空间中运行。如果您想自行托管计算或运行自己的自定义工具运行环境，Claude API + 工具使用是正确的选择——使用工具运行器自动处理循环，或使用手动循环进行细粒度控制（审批门、自定义日志记录、条件执行）。

> **第三方提供商（Amazon Bedrock、Google Vertex AI、Microsoft Foundry）：** 托管代理**不可用**于 Bedrock、Vertex 或 Foundry。如果您通过任何第三方提供商部署，所有用例都使用 **Claude API + 工具使用**——包括否则托管代理会是推荐界面的情况。

### 决策树

```
您的应用需要什么？

0. 您是否通过 Amazon Bedrock、Google Vertex AI 或 Microsoft Foundry 部署？
   └── 是 → Claude API（代理场景 + 工具使用）——托管代理仅限第一方。
   否 → 继续。

1. 单次 LLM 调用（分类、摘要、提取、问答）
   └── Claude API——一次请求，一次响应

2. 您是否希望 Anthropic 运行代理循环并托管每会话
   容器，供 Claude 执行工具（bash、文件操作、代码）？
   └── 是 → 托管代理——服务器管理的会话、持久化代理配置、
       SSE 事件流、Skills + MCP、文件挂载。
       示例："有状态编码代理，每任务一个工作空间"、
              "长运行研究代理，向 UI 流式传输事件"、
              "在多个会话中使用的持久化、版本化配置的代理"

3. 工作流（多步骤、代码编排、使用您自己的工具）
   └── 带工具使用的 Claude API——您控制循环

4. 开放式代理（模型决定自己的轨迹、您自己的工具、您托管计算）
   └── Claude API 代理循环（最大灵活性）
```

### 应该构建代理吗？

在选择代理层级之前，检查所有四个标准：

- **复杂度**——任务是否多步骤且难以提前完整指定？（例如"将这个设计文档变成一个 PR"对比"从这个 PDF 中提取标题"）
- **价值**——结果是否值得更高的成本和延迟？
- **可行性**——Claude 在此任务类型上是否胜任？
- **错误成本**——错误能否被捕获和恢复？（测试、审查、回滚）

如果对任何一项的回答是"否"，请保持在更简单的层级（单次调用或工作流）。

---

## 架构

所有请求都通过 `POST /v1/messages`。工具和输出约束是这个单一端点的功能——不是独立的 API。

**用户定义的工具**——您定义工具（通过装饰器、Zod 模式或原始 JSON），SDK 的工具运行器负责调用 API、执行您的函数并循环直到 Claude 完成。要完全控制，您可以手动编写循环。

**服务器端工具**——Anthropic 托管的工具，在 Anthropic 的基础设施上运行。代码执行完全在服务器端（在 `tools` 中声明，Claude 自动运行代码）。计算机使用可以服务器托管或自托管。

**结构化输出**——约束 Messages API 响应格式（`output_config.format`）和/或工具参数验证（`strict: true`）。推荐的方法是 `client.messages.parse()`，它会自动根据您的模式验证响应。注意：旧的 `output_format` 参数已弃用；请在 `messages.create()` 上使用 `output_config: {format: {...}}`。

**支持端点**——批量（`POST /v1/messages/batches`）、文件（`POST /v1/files`）、令牌计数和模型（`GET /v1/models`、`GET /v1/models/{id}`——实时能力/上下文窗口发现）为 Messages API 请求提供支持。

---

## 当前模型（缓存于：2026-04-15）

| 模型                | 模型 ID                | 上下文        | 输入 $/1M | 输出 $/1M |
| ------------------- | ---------------------- | ------------- | ---------- | ----------- |
| Claude Opus 4.7     | `claude-opus-4-7`      | 1M            | $5.00      | $25.00      |
| Claude Opus 4.6     | `claude-opus-4-6`      | 1M            | $5.00      | $25.00      |
| Claude Sonnet 4.6   | `claude-sonnet-4-6`    | 1M            | $3.00      | $15.00      |
| Claude Haiku 4.5    | `claude-haiku-4-5`     | 200K          | $1.00      | $5.00       |

**始终使用 `claude-opus-4-7`，除非用户明确指定了不同的模型。** 这是不容协商的。不要使用 `claude-sonnet-4-6`、`claude-sonnet-4-5` 或任何其他模型，除非用户明确说了"使用 sonnet"或"使用 haiku"。切勿为了成本而降级——那是用户的决定，不是您的。

**关键：仅使用上表中的精确模型 ID 字符串——它们已经完整。不要附加日期后缀。** 例如，使用 `claude-sonnet-4-5`，永远不要使用 `claude-sonnet-4-5-20250514` 或您可能从训练数据中记住的任何其他日期后缀变体。如果用户请求表中没有的旧模型（例如"opus 4.5"、"sonnet 3.7"），请阅读 `shared/models.md` 获取精确 ID——不要自行构造。

注意：如果上面的任何模型字符串看起来不熟悉，那是正常的——这意味着它们是在您的训练数据截止日期之后发布的。请放心它们是真实存在的模型。

**实时能力查询：** 上表已缓存。当用户询问"X 的上下文窗口是多少"、"X 是否支持视觉/思考/努力"或"哪些模型支持 Y"时，查询 Models API（`client.models.retrieve(id)` / `client.models.list()`）——参见 `shared/models.md` 获取字段参考和能力过滤示例。

---

## 思考与努力（快速参考）

**Opus 4.7——仅自适应思考：** 使用 `thinking: {type: "adaptive"}`。`thinking: {type: "enabled", budget_tokens: N}` 在 Opus 4.7 上返回 400——自适应是唯一的开启模式。`{type: "disabled"}` 和省略 `thinking` 都可以使用。采样参数（`temperature`、`top_p`、`top_k`）也被移除，将返回 400。参见 `shared/model-migration.md` → 迁移到 Opus 4.7 获取完整的破坏性变更列表。
**Opus 4.6——自适应思考（推荐）：** 使用 `thinking: {type: "adaptive"}`。Claude 动态决定何时思考以及思考多少。无需 `budget_tokens`——`budget_tokens` 在 Opus 4.6 和 Sonnet 4.6 上已弃用，不应在新代码中使用。自适应思考还自动启用交错思考（无需测试版标头）。**当用户要求"扩展思考"、"思考预算"或 `budget_tokens` 时：始终使用 Opus 4.7 或 4.6 配合 `thinking: {type: "adaptive"}`。固定令牌预算的概念已弃用——自适应思考已取代它。不要在新 4.6/4.7 代码中使用 `budget_tokens`，也不要切换到旧模型。** *渐进迁移过渡方案：* `budget_tokens` 在 Opus 4.6 和 Sonnet 4.6 上仍然可用，作为过渡性逃生口——如果您正在迁移现有代码并且需要硬性令牌上限，在调优 `effort` 之前，请参见 `shared/model-migration.md` → 过渡性逃生口。注意：此豁免**不**适用于 Opus 4.7——`budget_tokens` 在那里已完全移除。
**努力参数（GA，无需测试版标头）：** 通过 `output_config: {effort: "low"|"medium"|"high"|"max"}`（在 `output_config` 内部，不是顶级）控制思考深度和总体令牌消耗。默认为 `high`（等价于省略它）。`max` 仅限 Opus 级别（Opus 4.6 及更高——不是 Sonnet 或 Haiku）。Opus 4.7 增加了 `"xhigh"`（介于 `high` 和 `max` 之间）——这是 4.7 上大多数编码和代理用例的最佳设置，也是 Claude Code 中的默认值；对于大多数对智能敏感的工作，使用至少 `high`。适用于 Opus 4.5、Opus 4.6、Opus 4.7 和 Sonnet 4.6。在 Sonnet 4.5 / Haiku 4.5 上会报错。在 Opus 4.7 上，努力比之前的任何 Opus 都更重要——迁移时重新调优。与自适应思考结合使用以获得最佳成本质量权衡。较低的努力意味着更少且更整合的工具调用、更少的前缀和更简洁的确认——`high` 通常是在质量和令牌效率之间的最佳平衡点；当正确性比成本更重要时使用 `max`；对于子代理或简单任务使用 `low`。

**Opus 4.7——默认省略思考内容：** `thinking` 块仍然流式传输，但其文本为空，除非您选择使用 `thinking: {type: "adaptive", display: "summarized"}`（默认为 `"omitted"`）。静默变更——无错误。如果您向用户流式传输推理过程，默认行为看起来像是在输出之前长时间暂停；设置 `"summarized"` 以恢复可见进度。

**任务预算（测试版，Opus 4.7）：** `output_config: {task_budget: {type: "tokens", total: N}}` 告诉模型它有多少令牌用于完整的代理循环——它看到一个运行计数并自我调节（最低 20,000；测试版标头 `task-budgets-2026-03-13`）。与 `max_tokens` 不同，`max_tokens` 是每个响应的强制执行上限，模型不知道它。参见 `shared/model-migration.md` → 任务预算。

**Sonnet 4.6：** 支持自适应思考（`thinking: {type: "adaptive"}`）。`budget_tokens` 在 Sonnet 4.6 上已弃用——请改用自适应思考。

**旧模型（仅在明确要求时）：** 如果用户特别要求 Sonnet 4.5 或其他旧模型，使用 `thinking: {type: "enabled", budget_tokens: N}`。`budget_tokens` 必须小于 `max_tokens`（最低 1024）。不要仅仅因为用户提到 `budget_tokens` 就选择旧模型——请改用 Opus 4.7 配合自适应思考。

---

## 压缩（快速参考）

**测试版，Opus 4.7、Opus 4.6 和 Sonnet 4.6。** 对于可能超过 1M 上下文窗口的长时间对话，启用服务器端压缩。当接近触发阈值（默认：150K 令牌）时，API 自动汇总早期上下文。需要测试版标头 `compact-2026-01-12`。

**关键：** 在每一轮中将 `response.content`（不仅仅是文本）追加回您的消息。响应中的压缩块必须保留——API 使用它们在下一次请求中替换压缩后的历史记录。仅提取文本字符串并追加会静默丢失压缩状态。

参见 `{lang}/claude-api/README.md`（压缩部分）获取代码示例。完整文档通过 `shared/live-sources.md` 中的 WebFetch 获取。

---

## 提示缓存（快速参考）

**前缀匹配。** 前缀中任何位置的任何字节更改都会使其后的所有内容失效。渲染顺序是 `tools` → `system` → `messages`。将稳定的内容放在前面（冻结的系统提示、确定的工具列表），将可变内容（时间戳、每次请求的 ID、变化的问题）放在最后一个 `cache_control` 断点之后。

**顶级自动缓存**（在 `messages.create()` 上使用 `cache_control: {type: "ephemeral"}`）是当您不需要细粒度放置时最简单的选项。每个请求最多 4 个断点。最小可缓存前缀约为 1024 令牌——更短的前缀静默地不被缓存。

**使用 `usage.cache_read_input_tokens` 验证**——如果在重复请求中为零，则存在静默失效因素（系统提示中的 `datetime.now()`、未排序的 JSON、变化的工具集）。

有关放置模式、架构指导和静默失效审计清单：阅读 `shared/prompt-caching.md`。语言特定语法：`{lang}/claude-api/README.md`（提示缓存部分）。

---

## 托管代理（测试版）

**托管代理（Managed Agents）** 是第三种界面：服务器管理的有状态代理，具有 Anthropic 托管的工具执行功能。您创建一个持久化、版本化的代理配置（`POST /v1/agents`），然后启动引用它的会话。每个会话为代理的工作空间配置一个容器——bash、文件操作和代码执行在那里运行；代理循环本身运行在 Anthropic 的编排层上，通过工具对容器进行操作。会话流式传输事件；您发送消息和工具结果回来。

**托管代理仅限第一方。** 它在 Amazon Bedrock、Google Vertex AI 或 Microsoft Foundry 上不可用。对于第三方提供商上的代理，请使用 Claude API + 工具使用。

**强制流程：** 代理（一次）→ 会话（每次运行）。`model`/`system`/`tools` 存在于代理上，绝不会在会话上。参见 `shared/managed-agents-overview.md` 获取完整阅读指南、测试版标头和陷阱。

**测试版标头：** `managed-agents-2026-04-01`——SDK 为所有 `client.beta.{agents,environments,sessions,vaults,memory_stores}.*` 调用自动设置此标头。Skills API 使用 `skills-2025-10-02`，Files API 使用 `files-api-2025-04-14`，但您不需要在 `/v1/skills` 和 `/v1/files` 之外的端点显式传递这些标头。

**子命令**——直接用 `/claude-api <subcommand>` 调用：

| 子命令                  | 操作 |
|---|---|
| `managed-agents-onboard` | 引导用户从头设置托管代理。**立即阅读 `shared/managed-agents-onboarding.md`** 并按面试脚本进行：心智模型 → 知道或探索分支 → 模板配置 → 会话设置 → 生成代码。不要总结——执行面试。 |

**阅读指南：** 从 `shared/managed-agents-overview.md` 开始，然后是主题性 `shared/managed-agents-*.md` 文件（核心、环境、工具、事件、结果、多代理、webhook、记忆、客户端模式、入门、API 参考）。对于 Python、TypeScript、Go、Ruby、PHP 和 Java，阅读 `{lang}/managed-agents/README.md` 获取代码示例。对于 cURL，阅读 `curl/managed-agents.md`。**代理是持久的——创建一次，通过 ID 引用。** 存储 `agents.create` 返回的代理 ID，并将其传递给每个后续的 `sessions.create`；不要在请求路径中调用 `agents.create`。Anthropic CLI 是从版本控制的 YAML 创建代理和环境的一种便捷方式（URL 在 `shared/live-sources.md` 中）。如果您需要的绑定未在语言 README 中显示，请从 `shared/live-sources.md` WebFetch 相关条目，而不是猜测。C# 目前不支持托管代理；使用来自 `curl/managed-agents.md` 的原始 HTTP 作为参考。

**当用户想从头设置托管代理时**（例如"我如何开始"、"引导我创建一个"、"设置一个新代理"）：阅读 `shared/managed-agents-onboarding.md` 并运行其面试——与 `managed-agents-onboard` 子命令相同的流程。

**当用户问"我如何为 X 编写客户端代码"时：** 参考 `shared/managed-agents-client-patterns.md`——涵盖无损流重新连接、`processed_at` 排队/处理门、中断、`tool_confirmation` 往返、正确的空闲/终止断开门、空闲后状态竞态、流优先排序、文件挂载陷阱、通过自定义工具将凭证保留在主机端等。

---

## 阅读指南

检测语言后，根据用户需求读取相关文件：

### 快速任务参考

**单次文本分类/摘要/提取/问答：**
→ 仅读取 `{lang}/claude-api/README.md`

**聊天 UI 或实时响应显示：**
→ 读取 `{lang}/claude-api/README.md` + `{lang}/claude-api/streaming.md`

**长时间对话（可能超过上下文窗口）：**
→ 读取 `{lang}/claude-api/README.md`——参见压缩部分
**迁移到较新模型（Opus 4.7 / Opus 4.6 / Sonnet 4.6）或替换已退役模型：**
→ 读取 `shared/model-migration.md`
**提示缓存/优化缓存/"为什么我的缓存命中率低"：**
→ 读取 `shared/prompt-caching.md` + `{lang}/claude-api/README.md`（提示缓存部分）

**函数调用/工具使用/代理：**
→ 读取 `{lang}/claude-api/README.md` + `shared/tool-use-concepts.md` + `{lang}/claude-api/tool-use.md`

**代理设计（工具界面、上下文管理、缓存策略）：**
→ 读取 `shared/agent-design.md`

**批量处理（非延迟敏感）：**
→ 读取 `{lang}/claude-api/README.md` + `{lang}/claude-api/batches.md`

**跨多个请求上传文件：**
→ 读取 `{lang}/claude-api/README.md` + `{lang}/claude-api/files-api.md`

**托管代理（带工作空间的服务器管理有状态代理）：**
→ 读取 `shared/managed-agents-overview.md` + 其余 `shared/managed-agents-*.md` 文件。对于 Python、TypeScript、Go、Ruby、PHP 和 Java，阅读 `{lang}/managed-agents/README.md` 获取代码示例。对于 cURL，阅读 `curl/managed-agents.md`。**代理是持久的——创建一次，通过 ID 引用。** 存储 `agents.create` 返回的代理 ID，并将其传递给每个后续的 `sessions.create`；不要在请求路径中调用 `agents.create`。Anthropic CLI 是从版本控制的 YAML 创建代理和环境的一种便捷方式（URL 在 `shared/live-sources.md` 中）。如果您需要的绑定未在语言 README 中显示，请从 `shared/live-sources.md` WebFetch 相关条目，而不是猜测。C# 目前不支持托管代理——使用来自 `curl/managed-agents.md` 的原始 HTTP 作为参考。

### Claude API（完整文件参考）

读取**语言特定的 Claude API 文件夹**（`{language}/claude-api/`）：

1. **`{language}/claude-api/README.md`**——**先读这个。** 安装、快速入门、常见模式、错误处理。
2. **`shared/tool-use-concepts.md`**——当用户需要函数调用、代码执行、记忆或结构化输出时读取。涵盖概念基础。
3. **`shared/agent-design.md`**——设计代理时读取：bash 与专用工具、程序化工具调用、工具搜索/技能、上下文编辑与压缩与记忆、缓存原则。
4. **`{language}/claude-api/tool-use.md`**——读取语言特定的工具使用代码示例（工具运行器、手动循环、代码执行、记忆、结构化输出）。
5. **`{language}/claude-api/streaming.md`**——构建增量显示响应的聊天 UI 或界面时读取。
6. **`{language}/claude-api/batches.md`**——离线处理许多请求时读取（非延迟敏感）。以 50% 成本异步运行。
7. **`{language}/claude-api/files-api.md`**——需要跨多个请求发送相同文件而无需重新上传时读取。
8. **`shared/prompt-caching.md`**——添加或优化提示缓存时读取。涵盖前缀稳定性设计、断点放置以及静默使缓存失效的反模式。
9. **`shared/error-codes.md`**——调试 HTTP 错误或实现错误处理时读取。
10. **`shared/model-migration.md`**——升级到较新模型、替换已退役模型或将 `budget_tokens`/预填充模式转换为当前 API 时读取。
11. **`shared/live-sources.md`**——WebFetch URL，用于获取最新的官方文档。

> **注意：** 对于 Java、Go、Ruby、C#、PHP 和 cURL——每个语言有一个文件涵盖所有基础知识。根据需要读取该文件加上 `shared/tool-use-concepts.md` 和 `shared/error-codes.md`。

> **注意：** 有关托管代理的文件参考，请参见上面的 `## 托管代理（测试版）` 部分——它列出了每个 `shared/managed-agents-*.md` 文件和语言特定的 README。

---

## 何时使用 WebFetch

在以下情况下使用 WebFetch 获取最新文档：

- 用户要求"最新"或"当前"信息
- 缓存数据似乎不正确
- 用户询问此处未涵盖的功能

在线文档 URL 在 `shared/live-sources.md` 中。

## 常见陷阱

- 在向 API 传递文件或内容时，不要截断输入。如果内容太长无法放入上下文窗口，请通知用户并讨论选项（分块、摘要等），而不是静默截断。
- **Opus 4.7 思考：** 仅自适应。`thinking: {type: "enabled", budget_tokens: N}` 在 Opus 4.7 上返回 400——`budget_tokens` 在那里已完全移除（以及 `temperature`、`top_p`、`top_k`）。使用 `thinking: {type: "adaptive"}`。
- **Opus 4.6 / Sonnet 4.6 思考：** 使用 `thinking: {type: "adaptive"}`——不要在 4.6 新代码中使用 `budget_tokens`（在 Opus 4.6 和 Sonnet 4.6 上均已弃用；对于现有代码的渐进迁移，请参见 `shared/model-migration.md` 中的过渡性逃生口——注意此豁免不适用于 Opus 4.7）。对于旧模型，`budget_tokens` 必须小于 `max_tokens`（最低 1024）。如果弄错会抛出错误。
- **4.6/4.7 系列预填充已移除：** 助手消息预填充（最后助手轮次预填充）在 Opus 4.6、Opus 4.7 和 Sonnet 4.6 上返回 400 错误。请使用结构化输出（`output_config.format`）或系统提示指令来控制响应格式。
- **在编辑前确认迁移范围：** 当用户要求将代码迁移到更新的 Claude 模型但未指定具体文件、目录或文件列表时，**先询问应用范围**——是整个工作目录、特定子目录还是特定文件集。在用户确认前不要开始编辑。命令式措辞如"迁移我的代码库"、"将我的项目迁移到 X"、"升级到 Sonnet 4.6"或裸的"迁移到 Opus 4.7"**仍然模糊**——它们告诉您做什么但没说在哪里——所以请询问。仅当提示指定了精确文件、特定目录或明确的文件列表（"迁移 `app.py`"、"迁移 `services/` 下所有内容"、"更新 `a.py` 和 `b.py`"）时才直接进行，无需询问。参见 `shared/model-migration.md` 步骤 0。
- **`max_tokens` 默认值：** 不要低估 `max_tokens`——达到上限会截断中间输出的响应，需要重新尝试。对于非流式请求，默认为 `~16000`（使响应保持在 SDK HTTP 超时内）。对于流式请求，默认为 `~64000`（超时不是问题，所以给模型空间）。仅在您有硬性理由时才降低：分类（`~256`）、成本上限或刻意缩短输出。
- **128K 输出令牌：** Opus 4.6 和 Opus 4.7 支持高达 128K 的 `max_tokens`，但 SDK 需要流式传输才能处理这么大的值以避免 HTTP 超时。使用 `.stream()` 配合 `.get_final_message()` / `.finalMessage()`。
- **工具调用 JSON 解析（4.6/4.7 系列）：** Opus 4.6、Opus 4.7 和 Sonnet 4.6 可能在工具调用的 `input` 字段中产生不同的 JSON 字符串转义（例如 Unicode 或正斜杠转义）。始终使用 `json.loads()` / `JSON.parse()` 解析工具输入——切勿对序列化输入进行原始字符串匹配。
- **结构化输出（所有模型）：** 在 `messages.create()` 上使用 `output_config: {format: {...}}` 代替已弃用的 `output_format` 参数。这是通用的 API 更改，并非 4.6 特有。
- **不要重新实现 SDK 功能：** SDK 提供了高级辅助方法——使用它们而不是从头构建。具体来说：使用 `stream.finalMessage()` 而不是将 `.on()` 事件包装在 `new Promise()` 中；使用类型化异常类（`Anthropic.RateLimitError` 等）而不是对错误消息进行字符串匹配；使用 SDK 类型（`Anthropic.MessageParam`、`Anthropic.Tool`、`Anthropic.Message` 等）而不是重新定义等效接口。
- **不要为 SDK 数据结构定义自定义类型：** SDK 导出了所有 API 对象的类型。消息使用 `Anthropic.MessageParam`，工具定义使用 `Anthropic.Tool`，工具结果使用 `Anthropic.ToolUseBlock` / `Anthropic.ToolResultBlockParam`，响应使用 `Anthropic.Message`。定义自己的 `interface ChatMessage { role: string; content: unknown }` 重复了 SDK 已提供的内容并失去了类型安全性。
- **报告和文档输出：** 对于生成报告、文档或可视化结果的任务，代码执行沙箱预装了 `python-docx`、`python-pptx`、`matplotlib`、`pillow` 和 `pypdf`。Claude 可以生成格式化文件（DOCX、PDF、图表）并通过 Files API 返回——对于"报告"或"文档"类型的请求，考虑这一点，而不是纯 stdout 文本。
