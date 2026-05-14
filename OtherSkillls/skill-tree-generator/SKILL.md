---
name: skill-tree-generator
description: 生成、聚合和扩展模块化技能树，支持层级路由。支持三种模式 —（1）将单体技能转换为包含 ROOT.md/ROUTER.md/SKILL.md 的树结构，（2）将多个技能聚合为统一的跨域树，支持共享叶节点与消歧，（3）通过添加新技能增量更新已有技能树。当用户需要将技能重组、合并或扩展为上下文感知、按需加载的层级结构时使用。
---

# 技能树生成器

## 用法

```
/skill-tree-generator <skill-name-or-skill-path-or-description>
/skill-tree-generator --aggregate skill1,skill2,... [--domain domain-name]
/skill-tree-generator --update <tree-path> --add <skill>
```

| 输入特征 | Mode | 描述 |
|---------|------|------|
| 单个 skill 路径/描述，无特殊 flag | **Mode 1** | 将单体 skill 转为路由树 |
| `--aggregate skill1,skill2,...` | **Mode 2** | 聚合多个 skill 为统一跨域树 |
| `--update <tree-path> --add <skill>` | **Mode 3** | 增量更新已有 tree |

## 概述

本技能将一个或多个单体技能转换为模块化、层级的技能树结构，支持基于用户提示的动态路由。生成的技能树模拟文件系统结构：

- **ROOT.md** — 根级路由协议
- **ROUTER.md** — 每个非叶子层的导航逻辑
- **SKILL.md** — 包含实际技能指令的叶子节点

## 何时使用本技能

在以下场景使用本技能：
- 技能过于复杂，需要拆分为带路由的子技能模块
- 单个技能内存在多个独立工作流，需要上下文感知路由
- 多个相关技能需要统一到同一路由树下，共享能力
- 跨域工作流跨越多个技能，需要协调执行
- 技能间存在能力重叠，需要去重或消歧
- 现有技能树需要增量添加新技能或新能力

---

## Mode 1：单技能树生成

为单个技能生成路由树。

**输入**：技能路径或描述
**输出**：完整树结构，位于 `{skill-name}-tree/`

例子：
```
/skill-tree-generator web-development
```

### Mode 1 步骤 1：分析输入技能

首先，分析输入技能以识别：

1. **核心领域** — 技能覆盖哪些主要功能区域？
2. **子领域** — 每个核心领域内有哪些子分类？
3. **叶子能力** — 最底层有哪些具体任务/端点？
4. **路由判定依据** — 哪些信号用于区分不同路径？

读取技能内容：
```
$ARGUMENTS
```

如果 `$ARGUMENTS` 是文件路径，则读取该文件；如果是描述文本，则直接使用。

### Mode 1 步骤 2：设计树结构

基于分析结果，按照以下原则设计层级结构：

```
skill-tree/
├── ROOT.md                    # L1 路由协议
├── {module1}/
│   ├── ROUTER.md              # L2 路由逻辑
│   ├── {submodule}/
│   │   ├── ROUTER.md          # L3 路由逻辑
│   │   └── {feature}/SKILL.md # 叶子节点
└── {module2}/
    └── ...
```

**设计准则：**
- **L1 模块**：主要功能领域（通常 2-5 个模块）
- **L2 子模块**：每个领域下的子分类
- **叶子节点**：具体的、原子化的任务/能力
- **深度限制**：3-4 层最多，以保证效率

### Mode 1 步骤 3：生成 ROOT.md

读取 `references/root_template.md`，按照单技能章节模板生成 `ROOT.md`。

### Mode 1 步骤 4：生成 ROUTER.md 文件

对每个非叶子层，读取 `references/router_template.md`，按照该模板生成 `ROUTER.md`。

**路由表准则（模板补充说明）：**
- 条件应尽可能互斥
- 使用关键词匹配、领域术语、任务模式
- 包含 "其他/默认" 行作为回退
- 引用对话历史中的上下文

### Mode 1 步骤 5：生成叶子 SKILL.md 文件

**前置检查**: 执行 `references/error_handling.md` 中的 **Error Severity & Handling Strategy** — 源技能不可用（Fatal）则报错终止，局部缺失（Degraded）则生成回退内容。

对每个叶子节点，读取 `references/leaf_template.md` 获取结构模板。从原始技能中提取完整内容并填入模板。**不得**将任何内容替换为文件路径引用或外部链接。原始技能中的每条指令、代码示例、API 引用和约束都必须直接内联。

**引用处理**: 执行 `references/error_handling.md` 中的 **Reference File Processing Flow** Step R1-R4（盘点 → 决策 → 清理 → 即时验证）。

**自包含**: 遵循 `references/error_handling.md` 中的 **Self-Containment Rule**，生成结果必须作为 skill tree 整体自包含；短引用内联到叶节点，大文件集可拷贝到 tree 内并通过 tree 内部相对路径引用。

### Mode 1 步骤 6：创建输出结构

在目标目录中创建所有文件。**小文件（≤10KB）使用 Write 工具；大文件集（>5 个文件或 >50KB）使用 staging + 平台原生命令拷贝（Unix/macOS 用 `cp -a`，Windows 用 `robocopy`；`xcopy /E /I` 仅作为最后备选）— 禁止用 Write 逐文件写入大目录。`robocopy` 返回码 `< 8` 视为成功。**

```
.claude/skills/{skill-name}-tree/     # Claude Code
# 或
.agent/skills/{skill-name}-tree/      # Codex CLI / 其他支持 AGENTS.md 的智能体
├── ROOT.md
├── SKILL-TREE.md              # 目录结构概览
├── {module1}/
│   ├── ROUTER.md
│   └── {submodule}/
│       └── SKILL.md
└── ...
```

### Mode 1 最终步骤：验证

生成所有文件后，你**必须**执行 `references/validation_template.md` 中的每一项检查。

**执行方式**：读取 `references/validation_template.md` 并依次执行每个检查。不要将本段视为信息性内容 — 它是可执行的检查清单。对每个检查：
1. 执行指定的操作
2. 记录通过/失败状态
3. 如果任一检查失败，修复生成的文件并重新运行该检查

---

## Mode 2：多技能聚合树

生成覆盖多个技能的路由树。技能可以来自同一领域或不同领域。

**输入**：`--aggregate skill1,skill2,skill3 [--domain domain-name]`
**输出**：统一树，包含共享的 ROOT.md，每个技能作为子树

`--domain` 是可选的。省略时，树覆盖跨域技能，ROOT.md 按领域意图路由。提供时，树覆盖同域技能，ROOT.md 按该领域内的能力差异路由。

例子：
```
# 跨域：编码 + 写作 + 安全
/skill-tree-generator --aggregate web-dev,technical-writing,security-review

# 同域：前端框架
/skill-tree-generator --aggregate react,vue,svelte --domain frontend
```

多技能树需要两阶段路由：**阶段 1 选择技能，阶段 2 选择该技能内的能力。**

### Mode 2 步骤 A：跨技能能力收集

对 `--aggregate` 列表中的每个技能，独立分析并提取能力。

然后构建对比矩阵：

```
| 能力组 | Skill_A | Skill_B | Skill_C |
|--------|---------|---------|---------|
| project | ✓ create,open,save | ✓ create,save | ✗ |
| editing | ✓ add,remove,set | ✗ | ✓ add,remove |
| export  | ✓ render | ✓ export-pdf | ✓ render |
| session | ✓ undo,redo | ✗ | ✓ undo,redo |
```

### Mode 2 步骤 B：共享 vs 独有分类

对每个能力组进行分类：

| 类别 | 定义 | 处理方式 |
|------|------|---------|
| **Unique（独有）** | 仅一个 skill 有此功能 | 直接放入该 skill 的子树 |
| **Shared-similar（共享相似）** | 多个 skill 有相似功能 | 各自独立叶节点，ROOT.md 消歧 |
| **Shared-identical（共享相同）** | 功能/指令完全相同 | 合并为共享叶节点，标注适用 skill |

### Mode 2 步骤 C：两阶段层级设计

```
{domain}-tree/
├── ROOT.md                        # 阶段 1：选 skill
├── SKILL-TREE.md                  # 含映射表的概览
├── {skill_a}/                     # Skill A 的完整子树
│   ├── ROUTER.md                  # 阶段 2：选能力
│   └── {capability}/SKILL.md
├── {skill_b}/                     # Skill B 的完整子树
│   ├── ROUTER.md
│   └── {capability}/SKILL.md
├── shared/                        # Shared-identical 能力
│   └── {capability}/SKILL.md      # 标注：适用于 skill_a, skill_b
└── cross-cutting/
    └── SKILL.md                   # 跨 skill 工作流
```

### Mode 2 步骤 C2：生成叶子 SKILL.md 文件

对每个叶节点，按照 `references/error_handling.md` 的完整规则生成：

1. **前置检查**: Step A 已确认源技能存在 → 直接提取完整内容。如局部内容缺失 → 按 Degraded 级别生成 `[AUTO-GENERATED FALLBACK]` 回退
2. **引用文件处理**: 执行 Step R1-R4。Multi-Skill 场景下多个源技能的引用文件需统一处理。大文件集（>5 files / >50KB）使用 staging + 平台原生命令拷贝，禁止 Write 逐文件写入
3. **自包含**: 遵循 Self-Containment Rule，生成后的 skill tree 完全独立于源技能；短引用内联，大文件集可使用 tree 内部相对路径引用

### Mode 2 步骤 D：多技能 ROOT.md 生成

ROOT.md 必须实现两阶段路由。读取 `references/root_template.md` 的多技能章节，按照该模板生成 ROOT.md。

### Mode 2 步骤 E：多技能 SKILL-TREE.md 概览

读取 `references/overview_template.md` 的多技能章节，生成 `SKILL-TREE.md`。概览必须包含能力→叶节点映射表和技能覆盖统计的维度。

### Mode 2 步骤 F：跨域工作流

按照 `references/cross_cutting_template.md` 生成 `cross-cutting/SKILL.md`。这是一个**工作流组合器**，功能包括：
1. 提供预定义的跨技能工作流定义
2. 包含自定义工作流回退机制（必选，见 L7）

### Mode 2 最终步骤：验证

生成所有文件后，你**必须**执行 `references/validation_template.md` 中的每一项检查。

**执行方式**：读取 `references/validation_template.md` 并依次执行每个检查。不要将本段视为信息性内容 — 它是可执行的检查清单。对每个检查：
1. 执行指定的操作
2. 记录通过/失败状态
3. 如果任一检查失败，修复生成的文件并重新运行该检查

---

## Mode 3：更新已有树

向已有技能树添加新技能或新能力。

**输入**：`--update <tree-path> --add <skill-name>`
**输出**：更新后的树文件

例子：
```
/skill-tree-generator --update {skills-dir}/coding-tree --add angular
# 例如 Claude Code：  /skill-tree-generator --update .claude/skills/coding-tree --add angular
# 例如 Codex CLI：    /skill-tree-generator --update .agent/skills/coding-tree --add angular
```

### Mode 3 步骤 A：检测单技能或多技能

读取 `<tree-path>/ROOT.md` 并检查：

| 特征 | Single-Skill Tree（单技能树） | Multi-Skill Tree（多技能树） |
|------|-------------------|------------------|
| 路由表标题 | "Step 1: L1 路由" | "阶段 1: 选 Skill" |
| 路由目标 | `./{module}/ROUTER.md` | `./{skill-name}/ROUTER.md` |
| 消歧规则 | 无 | 有消歧规则 section |

### Mode 3 步骤 A2：单技能树 — 同技能还是新技能？

**这是关键分支点。** 当已有树是单技能树时，判断 `--add` 是向**同一技能**添加能力，还是添加一个**不同的技能**：

1. 读取树的 `SKILL-TREE.md` 以识别已有技能名称
2. 与 `--add` 的技能名称/领域对比：
   - **同一技能**（例如树是 `web-dev-tree`，添加更多 `web-dev` 能力）→ **步骤 B**（向已有技能添加能力）
   - **不同技能**（例如树是 `web-dev-tree`，添加 `react`）→ **步骤 B2**（转型为多技能树，然后添加新技能）

**如何判断"相同"还是"不同"：**
- 如果 `--add` 技能的领域与已有树的领域高度重叠，且技能名称与树的原始技能匹配 → 同一技能
- 如果 `--add` 技能是独立的技术/工具/领域，拥有自己的能力集 → 不同技能
- 不确定时，按**不同技能**处理（尽早重构比将能力强行放入错误模块更安全）

**分支汇总：**
- **单技能树 + 同一技能** → 执行 **步骤 B**（添加能力到已有 skill）
- **单技能树 + 不同技能** → 执行 **步骤 B2**（转型为多技能树，然后添加新 skill）
- **多技能树** → 执行 **步骤 C**（添加新 skill 到多技能树）

### Mode 3 步骤 B2：将单技能树转型为多技能树

当向单技能树添加不同技能时，必须先将其从 Mode 1 格式重构为 Mode 2 格式，再添加新技能。

**当前结构（单技能）：**
```
{tree}/
├── ROOT.md              # Step 1: L1 路由 → ./{module}/ROUTER.md
├── SKILL-TREE.md
├── {module1}/
│   ├── ROUTER.md
│   └── {leaf}/SKILL.md
└── {module2}/
    └── ...
```

**目标结构（多技能）：**
```
{tree}/
├── ROOT.md              # 阶段 1: 选 Skill, 阶段 2: 选能力
├── SKILL-TREE.md
├── {existing-skill}/    # 原单技能树的模块移入此处
│   ├── ROUTER.md        # 新建：原 L1 路由表移入此处
│   ├── {module1}/
│   │   ├── ROUTER.md    # 保持不变
│   │   └── {leaf}/SKILL.md
│   └── {module2}/...
├── {new-skill}/         # 新 skill 的子树（按步骤 C 生成）
│   ├── ROUTER.md
│   └── ...
├── shared/              # 共享能力目录
├── cross-cutting/       # 跨 skill 工作流
│   └── SKILL.md
```

**转型步骤：**

1. **识别已有技能名称** — 从 SKILL-TREE.md 和树目录名中获取
2. **创建 `{existing-skill}/` 子目录** — 将所有已有模块目录移入其中
3. **创建 `{existing-skill}/ROUTER.md`** — 将旧的 ROOT.md 中的 L1 路由表转换为技能级 ROUTER.md：
   - 旧的 ROOT.md 中的 `| {category} | Read ./{module}/ROUTER.md |` 表成为新 ROUTER.md 的路由表
   - 添加 `[L2]` 级别标记
   - 保留所有路由条件和上下文提示
4. **重写 ROOT.md** 为多技能格式（遵循 Mode 2 步骤 D 模板）：
   - 阶段 1：选 Skill — 包含已有技能和新技能
   - 阶段 2：选能力 — 委托给技能子树 ROUTER.md
   - 添加消歧规则部分
   - 添加信号优先级表（L8）
5. **创建 `shared/` 目录** — 初始为空，如果有共享能力则在步骤 C 中填充
6. **创建 `cross-cutting/SKILL.md`** — 遵循 Mode 2 步骤 F 模板，包含结合现有 + 新技能的工作流
7. **更新 `SKILL-TREE.md`** — 重写为多技能格式，包含技能→能力映射表和覆盖统计
8. **删除原始顶层模块目录** — 将模块移入 `{existing-skill}/` 后，树根目录下原有的 `{module1}/`、`{module2}/` 等目录必须物理删除。这些已成为孤立的重复项，不能与新的多技能结构共存。
9. **然后继续添加新技能** — 对 `--add` 技能执行步骤 C（向多技能树添加新技能）

**转型过程中的重要约束：**
- **保留所有已有叶子节点的内容** — 不修改任何 SKILL.md 文件，仅移动
- **保留所有路由逻辑** — 旧的 ROOT.md 中的路由条件必须准确转移到 `{existing-skill}/ROUTER.md`
- **不要创建存根** — `shared/` 初始可以为空；仅在检测到共享能力时才填充
- 转型并添加新技能后，运行完整的 Mode 2 验证

### Mode 3 步骤 B：向同一技能添加新能力（单技能树）

**前提**: 步骤 A2 已确认 `--add` 的技能与现有单技能树是同一个 skill。

1. 确定新能力属于哪个模块/叶子节点
2. 添加到叶子节点的工作流和示例中
3. 更新 SKILL-TREE.md 映射表
4. 如果新能力引入了新的意图模式，丰富关键词信号

### Mode 3 步骤 C：向已有多技能树添加新技能

1. **分析新技能** — 提取完整能力集。执行 `references/error_handling.md` 中的 **Error Severity & Handling Strategy**：源技能不存在 → Fatal 报错终止
2. **构建对比矩阵** — 与现有技能对比（同 Mode 2 步骤 A）
3. **识别新增共享关键词** — 任何与现有技能重叠的能力
4. **更新 ROOT.md** — 添加新技能路由 + 更新所有新共享关键词的消歧规则
5. **创建新技能子树** — `{new-skill}/ROUTER.md` + 叶子 SKILL.md 文件。执行 `references/error_handling.md` 中的 **Reference File Processing Flow** Step R1-R4，遵循 **Self-Containment Rule**。大文件集使用 staging + 平台原生命令拷贝，禁止 Write 逐文件写入
6. **重新检查共享叶子节点** — 如果新技能有相同的能力，更新共享叶子节点
7. **更新 cross-cutting/SKILL.md** — 添加跨技能工作流定义 + 更新依赖关系（L7：最容易被遗漏的步骤）
8. **更新 SKILL-TREE.md** — 向映射表添加行 + 更新覆盖统计

### Mode 3 最终步骤：验证

生成所有文件后，你**必须**执行 `references/validation_template.md` 中的每一项检查。

**执行方式**：读取 `references/validation_template.md` 并依次执行每个检查。不要将本段视为信息性内容 — 它是可执行的检查清单。对每个检查：
1. 执行指定的操作
2. 记录通过/失败状态
3. 如果任一检查失败，修复生成的文件并重新运行该检查

---

## 模板

参考模板位于 `references/` 目录：
- `root_template.md` — ROOT.md 生成模板（单技能 + 多技能）
- `router_template.md` — ROUTER.md 生成模板
- `leaf_template.md` — 叶子 SKILL.md 生成模板
- `cross_cutting_template.md` — 跨域工作流模板（多技能）
- `overview_template.md` — SKILL-TREE.md 概览模板
- `validation_template.md` — 可执行验证检查清单（生成后必运行）
- `error_handling.md` — 错误处理、引用文件处理、自包含规则（统一规范）
- `lessons_learned.md` — 经验教训（L1-L15）

## 示例

**输入**：一个涵盖前端、后端和 DevOps 的单体式 "web-development" 技能。

**输出结构**：
```
web-development-tree/
├── ROOT.md
├── SKILL-TREE.md
├── frontend/
│   ├── ROUTER.md
│   ├── react/SKILL.md
│   ├── vue/SKILL.md
│   └── css/SKILL.md
├── backend/
│   ├── ROUTER.md
│   ├── api/SKILL.md
│   └── database/SKILL.md
└── devops/
    ├── ROUTER.md
    ├── ci-cd/SKILL.md
    └── docker/SKILL.md
```

---

## 经验教训

> **完整内容见** `references/lessons_learned.md`。以下为索引，具体的问题描述、根源分析和预防措施请阅读该文件。

| ID | 主题 | 一句话 |
|----|------|--------|
| L1 | 路由表分类不互斥 | 使用消歧规则处理边界重叠 |
| L2 | 叶节点内容太宽泛 | 每个叶节点保持单一职责 |
| L3 | 路由可观测性不足 | 默认静默，按需输出 `[Route]` 路径 |
| L4 | 上下文忽略 | 路由判断必须考虑完整对话历史 |
| L5 | 跨领域工作流遗漏 | ROOT.md 必须含并行读取多叶节点的指令 |
| L6 | 映射表不准 | 逐条计数，禁止目测估算 |
| L7 | Mode 3 遗漏 cross-cutting | 添加新 skill 时显式更新 cross-cutting/SKILL.md |
| L8 | 关键词信号无分层 | 信号分 T1/T2/T3 三层，高 Tier 覆盖低 Tier |
| L9 | 共享叶节点指令不同 | 只有完全一致才能合并为 Shared-identical |
| L10 | 存根问题 | 已制度化 → `references/error_handling.md` |
| L11 | 叶节点指令弱化 | 保留所有执行级指令（代码、阈值、clamp 行为） |
| L12 | Mode 3 未转型 Single-Skill | Step A2 显式判断 same/different skill |
| L13 | 转型后未删除顶级模块 | Step B2 步骤 8 显式删除原模块目录 |
| L14 | 引用文件未内联/拷贝 | 已制度化 → `references/error_handling.md` |
| L15 | 参考文档索引未清理 | 已制度化 → `references/error_handling.md` |
