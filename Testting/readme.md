IDE生成skills和用例：
1、Trae
1）在聊天窗口选 @Builder  然后输入： /​create-skill​  然后在后面输入skills的要求。生成了skills后就可以在聊天窗口输入：/skills-name  需求文档.md的地址。
2）也可以在Trae中   文件---首选项---设置---规则和技能---创建----拖入已有的skills

![屏幕截图 2026-04-27 172026.jpg](..\..\屏幕截图 2026-04-27 172026.jpg)
2、Cursor 
1）在聊天窗口输入： /​create-skill​  然后在后面输入skills的要求。生成了skills后就可以在聊天窗口输入：/skills-name  需求文档.md的地址或者直接拖入需求文档.md。
2）也可以在Cursor中   文件---首选项---Cursor Settings---Rules,Skills,Subagents---选【All User .cursor】中的.cursor----拖入已有的skills


3、Lingma
1）在聊天窗口输入： /​create-skill​  然后在后面输入skills的要求。生成了skills后就可以在聊天窗口输入：/skills-name  需求文档.md的地址
2）也可以在Lingma中   文件---首选项---Lingma设置---规则和技能---创建----拖入已有的skills




## 一、deanpeters/Product-Manager-Skills：测试全流程辅助Skill

这款Skill虽命名含“Product-Manager-Skills”，但实际是测试人员的“全能助手”。

主要聚焦“流程标准化、思维体系化”的多功能Skill，底层贴合ISTQB、敏捷测试等主流方法论，不局限于单一测试环节，而是覆盖“**用例设计→缺陷管理→优先级排序→复盘沉淀**”全链路，既能帮新手快速建立测试思维，也能帮资深测试规范流程、提升协作效率，同时适配面试场景，让你轻松应对各类测试面试题。

项目地址：
```bash
https://github.com/deanpeters/Product-Manager-Skills
```

### 核心用法（测试高频场景）

这款Skill的核心优势是“多场景复用”，无需切换多个工具，一个Skill就能搞定多类问题，具体用法分4类：

**场景1：测试用例分层设计（解决漏测、冗余问题）**

* 输入指令：“帮我对登录功能进行用例分层设计，覆盖核心、边界、异常场景”
* Skill输出：自动拆分3类用例——核心用例（账号密码正确登录）、边界用例（验证码过期、多设备同时登录）、异常用例（账号为空、密码错误），并标注优先级，避免漏测或用例冗余，面试时可直接用这个框架说明“如何实现高覆盖用例”。

**场景2：缺陷报告标准化（解决报告被打回问题）**

* 输入指令：“帮我标准化撰写缺陷报告，场景是‘购物车结算时输入负数金额提示异常’”

* Skill输出：按6阶段工作流生成报告，包含具体标题、复现步骤、测试环境、预期/实际结果、严重程度、回归标准，同时提醒反模式（如“不合并多个缺陷”“不写流水账”），减少返工。

**场景3：测试优先级排序（解决时间不足、优先级混乱问题）**

* 输入指令：“上线前时间不足，帮我按风险导向+业务价值，排序测试优先级，项目是电商APP，核心业务是下单支付”

* Skill输出：先询问项目阶段、核心目标、可用时间、潜在风险，再给出优先级清单（先测下单支付核心流程→高风险场景→次要功能→边界场景），并提示避坑点（如避免只看业务价值忽略隐性风险），面试时直接套用这个逻辑，比“先测核心”更有说服力。

**场景4：测试复盘生成（解决复盘无数据、无改进问题）**

* 输入指令：“帮我生成本次测试复盘报告，测试目标是电商APP登录模块，共发现30个缺陷，核心模块12个，严重缺陷5个”

* Skill输出：包含测试概况、缺陷分布（按模块/严重程度）、问题总结（如用例覆盖不全）、改进措施、后续计划，全程带数据支撑，避免复盘变成流水账，同时体现个人成长思维。




## 二、tester-skills/Test-Scenario-Generator：测试场景设计

很多测试新手设计测试场景时，容易零散、无框架，要么漏测核心路径，要么冗余重复；面试时被要求“设计某功能测试场景”，更是无从下手。

这款Skill专为测试场景设计而生，是测试用例的“前置助手”，能帮你快速梳理完整场景，覆盖正常、异常、边界所有情况。

### 核心用法

用法极简，只需输入待测功能，无需复杂配置，3步就能生成完整场景：

1. 输入指令（明确待测功能）：“帮我生成电商APP购物车结算功能的测试场景，覆盖正常、异常、边界场景”；
2. Skill自动处理：梳理购物车结算的核心逻辑（选品→结算→支付→确认），拆分用户路径，补充隐性场景（如结算时商品下架、优惠券失效）；
3. 输出结果：结构化场景清单，包含3类场景——正常场景（完整结算流程）、异常场景（库存不足、支付失败、地址无效）、边界场景（最大商品数、最小支付金额），可直接基于场景补充测试用例，面试时按这个框架答题，逻辑清晰、重点突出。

补充用法：支持输入需求文档片段，自动提取功能点，生成对应场景清单，解决“需求与测试脱节”问题。





##  三、Web应用测试的“自动化神器”：Webapp Testing Skill

传统的 Web 测试需要自己写 `Playwright` 或 `Selenium` 脚本，配置浏览器环境，处理各种异步等待问题。

### 1. 这个skill是干什么用的？

`Webapp Testing Skill`是Anthropic官方推出的Web应用测试工具，有了这个 Skill，你只需要告诉 AI “测试登录功能”或者“验证表单提交流程”，它就能自动完成测试。

比如你想测试一个本地开发的电商网站。这个 Skill 会自动启动 Playwright，访问你的本地服务，模拟用户操作，然后生成测试报告。它还能自动截图，记录每一步的操作结果。

核心能力是通过Playwright操控真实浏览器，实现Web应用的自动化测试，无需手动编写复杂的Playwright或Selenium脚本，就能完成页面验证、用户交互模拟、截图检查等操作。

![](https://image.kjdaohang.com/PicGo/20260326095736240.png)

它最大的优势的是“懂测试意图”，能自动处理动态渲染、异步等待等Web测试中的常见难题，区分静态HTML和动态Web应用，选择最优测试路径，甚至能自动管理开发服务器生命周期，形成“写代码→看效果→修代码”的完整闭环，尤其适合前端测试和全栈测试场景。

### 2. 核心原理

`Webapp Testing Skill`工作原理其实是 Anthropic 把 `Playwright` 的最佳实践和常见测试场景都封装进了 Skill。它不是简单地执行命令，而是能理解测试意图，自动选择合适的选择器策略，处理动态加载的内容。

该Skill采用“侦察-行动”模式，核心流程分为两步，同时支持多种实用场景：

* **侦察阶段**：自动启动无头Chromium浏览器，导航到目标页面并等待网络空闲（确保JS执行完毕），通过截图、获取页面内容、发现DOM元素等方式，掌握页面当前状态；
* **行动阶段**：基于侦察结果，模拟用户操作（点击按钮、填写表单、选择选项等），验证操作结果，同时可捕获控制台日志，用于调试JavaScript错误；
* **额外功能**：通过with\_server.py脚本自动管理开发服务器，支持单服务器和多服务器（前后端分离项目）场景，脚本执行完毕后自动关闭服务器，无需手动启停；

说白了，这个 Skill 把专业测试工程师的 UI 测试经验变成了 AI 可以理解和执行的知识。对于前端开发者来说，不用再花时间学习复杂的测试框架，就能快速验证功能是否正常。

### 3. 实战用法

#### 场景1：快速验证本地应用

```python
# 单服务器场景：启动前端服务并运行测试
python scripts/with_server.py \
  --server "npm run dev" \
  --port 5173 \
  -- python your_test.py
```

#### 场景2：全栈应用测试（前后端同时启动）

```python
# 多服务器场景：同时管理后端API和前端服务
python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python e2e_test.py
```

#### 场景3：零代码页面体检

用户只需说：**"测试我的XX网站 xxx.com"**，AI自动执行：

1. 启动浏览器访问页面
2. 发现所有交互元素（22个按钮、6个链接）
3. 生成多设备响应式截图
4. 检查控制台错误（0错误0警告）
5. 输出SEO检查报告

#### 场景4：侦察-行动模式

这个Skill强调 **先侦察后行动** 的测试流程

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # 1. 侦察阶段：导航并等待网络空闲
    page.goto('http://localhost:5173')
    page.wait_for_load_state('networkidle')  # 关键！等待JS执行完成
    
    # 2. 识别阶段：获取页面元素
    buttons = page.locator('button').all()
    print(f"发现 {len(buttons)} 个按钮")
    
    # 3. 行动阶段：执行测试操作
    page.click('text=提交')
    page.screenshot(path='result.png')
    
    browser.close()
```

> **避坑指南**：在动态应用上，**务必**在检查DOM前等待`networkidle`，否则可能捕获不到动态渲染的元素。








## 四、 API Developer

一个面向 **API 开发者**的专业技能包，主要用于辅助 API 设计、开发、测试与文档化。

利用该 Skill 可以实现以下能力：

1、**API 设计与规范**

* 遵循 RESTful / GraphQL 等设计原则，生成标准化接口定义。

* 自动生成 **OpenAPI (Swagger)** 规范文档。

* 校验接口命名、HTTP 方法、状态码、错误格式是否合规。

**2、API 开发辅助**

* 生成 API 路由、控制器、模型的代码模板（如 Node.js/Express、Python/FastAPI）。
* 辅助编写接口逻辑、参数校验、数据序列化 / 反序列化。

**3、API 测试与调试**

* 生成 Postman /curl 测试用例。
* 模拟请求、验证响应、检查性能与错误处理。

**4、文档与协作**

* 自动生成接口文档、变更日志、版本说明。
* 辅助代码评审、PR 描述、团队协作规范。

安装与使用（OpenClaw 环境）

```bash
# 安装
clawhub install gitgoodordietrying/api-dev

# 配置（如需 API Key、项目路径等）
openclaw config set skills.api-dev.project_path "./my-api-project"

# 使用（自然语言触发）
# 例：帮我设计一个用户管理 API
# 例：生成登录接口的 OpenAPI 文档
```






## 五、 Test Master

完整路径: `jeffallan/claude-skills@test-master`

**功能特性:**

* 测试用例生成: 基于代码或需求自动生成测试用例

* 测试策略建议: 智能分析并提供测试覆盖建议

* 代码质量检查: 检测代码中的潜在缺陷

* 测试报告生成: 自动生成详细的测试报告

**适用场景:**

* 新功能测试设计

* 快速生成测试覆盖

* 代码审查辅助

**安装命令:**

```sql
npx skills add jeffallan/claude-skills@test-master -g -y
```
### 场景 1：根据产品原型，快速生成完整测试用例

以前对着需求原型图抠细节，半天憋不出一份完整用例；

现在把原型描述、字段列表丢给 Claude，几分钟就能生成一版完整、结构规范、可直接修改的用例，剩下时间用来优化和评审。
而且人工手写测试用例、不仅耗时，而且容易漏场景，

现在，你只需要直接在 Claude 里粘贴这段 “激活指令”（来自 claude-skills 的 test-master 规则精简版）：

```x86asm
你现在是 test-master 测试专家，遵循行业标准测试方法论，帮我输出可直接评审的功能测试用例。要求覆盖：正常场景、异常场景、边界场景、格式校验、权限、验证码、第三方登录、重复提交、异常返回等。
```

也可以直接用下面这段实际的（把提示词中涉及到的产品名、要素改成你想要的即可）：

```markdown
使用/test-master 请分析我上传的【登录页原型图】，识别界面所有交互元素（输入框、按钮、链接等），为用户登录功能生成完整的功能测试用例，要求：
1. 覆盖截图中所有可见交互元素（用户名邮箱登录、验证码、第三方登录、密码登录切换等）；
2. 包含正常场景、边界值场景、异常场景（重点覆盖输入格式、验证码失效）；
3. 按标准格式输出（用例ID、测试场景、优先级、前置条件、操作步骤、预期结果）；
4. 额外补充 2 个易漏测试注意事项（贴合登录场景特性）。
```

发送给AI后，很快，你就会得到一套可直接拉评审的用例清单，而不是散点描述。
### 场景 2：生成可运行的 Playwright E2E 脚本

除了可以让test-master生成测试用例，还可以将一些重复流程，直接生成可运行的测试代码。

比如，我们可以让AI借助test-master这个skill帮我们生成Playwright E2E 自动化测试脚本（把下面的流程换成你实际的即可）

```markdown
/test-master 为 Web 系统的「用户登录 -> 进入首页 -> 查看个人中心」流程，生成 Playwright E2E 自动化脚本，要求：
1. 采用 Page Object 模式，目录结构清晰；
2. 包含元素定位、操作步骤、断言；
3. 用户名和密码参数可配置；
4. 补充运行说明（依赖安装与执行命令）。
```

很快，你就会得到：Page Object 分层（页面对象 + 测试脚本）、一条能跑通的断言链路（登录成功、跳转、关键元素可见），而不是半截伪代码。

然后你只做一件事：改成你们真实的 URL 和用户名密码；接入 CI，让它进每次发版回归。

### **场景 3：按指标生成 JMeter 压测方案与脚本配置**

除了可以生成自动化测试脚本，我们甚至可以直接让test-master帮我们生成JMeter压测脚本，

特别是很多新手，并不是不知道怎么使用JMeter，而是不知道怎样把「指标」翻译成「场景」和「线程组」。

比如，输入如下提示词（供参考，可基于实际修改）

```markdown
@test-master 为AI测试开发平台「手机号+验证码登录接口（POST /api/login/mobile）」生成 JMeter 压测脚本方案，要求：
1. 设计 3 个场景：基准测试、负载测试、压力测试；
2. 性能目标：TPS >= 800，响应时间 <= 500ms，错误率 <= 0.5%；
3. 包含请求配置、参数化（手机号/验证码）、断言、场景参数；
4. 补充导入步骤、运行说明和核心指标查看方式（小白友好）。
```

压测脚本方案生成完之后，别想着完全躺平，建议你还要重点检查几件事：

* 线程组是否对应目标场景（基准 / 负载 / 压力是否分开）。
* 参数化是否完整（mobile、code、deviceId 等你们真实需要的字段）。
* 断言是否可量化（状态码、业务成功标识、错误率阈值）。
* 指标采集是否就绪（聚合报告、响应时间、吞吐量、错误率）。

你会发现：最难的不是「点按钮」。

**最难的是把测试思路结构化——而这恰恰是 test-master 擅长的部分。**








## 六、 E2E Testing Patterns

完整路径: `wshobson/agents@e2e-testing-patterns`\
安装量: 5.5K installs (非常热门!)

**功能特性:**

* E2E测试模式: 提供经过验证的端到端测试模式

* Playwright/Cypress集成: 支持主流E2E测试框架

* Page Object模式: 自动生成Page Object代码

* 最佳实践指南: 包含等待策略、选择器优化等

**适用场景:**

* Web应用E2E测试

* UI自动化测试

* 集成测试设计

**安装命令:**

```sql
npx skills add wshobson/agents@e2e-testing-patterns -g -y
```






## 七、 API Tester

完整路径: `terminalskills/skills@api-tester`

**功能特性:**

* RESTful API测试: 完整的API测试支持

* 契约测试: API契约验证

* 认证测试: 支持多种认证方式

* 性能测试: API响应时间和并发测试

* Mock服务: 自动生成Mock API

**适用场景:**

* 后端API测试

* 微服务测试

* API集成测试

**安装命令:**

```sql
npx skills add terminalskills/skills@api-tester -g -y
```






## 八、 Proactive-Agent Skill - 主动式测试助手

**安装命令:**

```bash
clawhub install proactive-agent
```

**功能特性**

* **主动监控**: 定期检查测试套件状态、覆盖率变化
* **反向提问**: 主动建议你可能需要的测试场景
* **预测性分析**: 预测哪些代码变更可能引入缺陷
* **WAL协议**: 写前日志确保重要测试信息不丢失
* **工作缓冲区**: 在上下文压缩时保护关键测试数据

**适用场景**

* 🔮 **预防性测试**: 在缺陷出现前识别风险
* 📊 **测试趋势分析**: 监控测试健康度变化
* 💡 **测试用例建议**: AI主动建议遗漏的测试场景
* 🔄 **自动化测试优化**: 识别需要改进的测试

**用法示例**

**场景1: 定期测试健康检查**

AI会定期执行心跳检查:

```markdown
## Proactive Behaviors Checklist

### Test Monitoring
- [ ] Check test suite pass rate
- [ ] Review flaky tests (failed >3 times this week)
- [ ] Analyze code coverage trends
- [ ] Identify slow tests (>5 min)

### Proactive Suggestions
- [ ] "I noticed the payment module has no E2E tests. Should I create some?"
- [ ] "The API tests are taking 20 min. I can parallelize them."
- [ ] "Coverage dropped 5% this week. Shall I investigate?"

### Security
- [ ] Scan test data for sensitive information
- [ ] Verify test environment isolation

### Self-Improvement
- [ ] Review recent test failures for patterns
- [ ] Update testing best practices documentation
```

**场景2: 预测性风险分析**

当检测到代码变更时:

```mipsasm
RISK ANALYSIS FOR PR #123
═══════════════════════════════════════
Changed Files: 12
Test Coverage: 78% → 72% ⬇️
───────────────────────────────────────
HIGH RISK AREAS:
🔴 payment-service.js (changed 50 lines, 0 tests)
   → Suggest: Add unit tests for new payment logic

🔴 user-authentication.js (refactored, 3 E2E tests broken)
   → Suggest: Fix broken tests before merging

MEDIUM RISK:
🟡 order-processing.js (new feature, 60% coverage)
   → Suggest: Add integration tests for edge cases

PROACTIVE RECOMMENDATIONS:
1. Create regression tests for payment flow
2. Update API contract tests
3. Run performance benchmarks for auth module
═══════════════════════════════════════
```

**场景3: WAL协议保护关键信息**

当你在对话中提到重要的测试细节时:

```makefile
你: "测试环境数据库连接字符串是postgres://test:5432/mydb"

AI内部处理:
1. STOP - 不立即响应
2. WRITE - 写入SESSION-STATE.md:
   "Test DB: postgres://test:5432/mydb"
3. THEN - 回复: "已记录测试数据库配置"
```

### 4.6 Skill-Creator Skill - 创建团队专属技能

**安装命令:**

```bash
clawhub install skill-creator
```

**功能特性**

* **标准化模板**: 提供skill创建的最佳实践模板
* **验证工具**: 自动检查skill格式和内容完整性
* **打包发布**: 一键打包为可分发的.skill文件
* **渐进式披露**: 智能加载机制优化上下文使用

**适用场景**

* **团队流程标准化**: 将公司特有的测试流程封装成skill
* **新人培训**: 创建包含团队规范的onboarding skill
* **工具链集成**: 为专有测试工具创建AI接口
* **开源贡献**: 将优秀实践分享给社区

**用法示例**

**场景1: 创建团队测试规范skill**

```bash
# 初始化新skill
scripts/init_skill.py company-test-standards \
  --path ./skills \
  --resources references,assets

# 生成的结构:
company-test-standards/
├── SKILL.md
├── references/
│   ├── test-checklist.md
│   └── naming-conventions.md
└── assets/
    ├── test-template.spec.js
    └── coverage-config.json
```

**SKILL.md示例:**

```markdown
---
name: company-test-standards
description: 公司测试标准和最佳实践。包括测试用例编写规范、命名约定、覆盖率要求。用于:(1) 新功能测试设计 (2) 测试用例审查 (3) 测试规范培训
---

# 公司测试标准

## 测试用例编写规范

### 命名约定
- 单元测试: `[模块名].[功能].test.js`
- E2E测试: `[业务流程].spec.js`
- 测试描述: 使用"should + 预期结果"

### 必需的测试类型
- ✅ 单元测试 (所有工具函数)
- ✅ 集成测试 (API端点)
- ✅ E2E测试 (关键业务流程)

### 覆盖率要求
- 新代码: ≥80%
- 核心业务逻辑: ≥90%

详见: [references/test-checklist.md](references/test-checklist.md)
```

**场景2: 打包和发布**

```bash
# 验证并打包
scripts/package_skill.py ./skills/company-test-standards

# 生成: company-test-standards.skill
# 这是一个zip文件,可以分享给团队成员

# 发布到ClawHub
clawhub publish ./skills/company-test-standards \
  --slug company-test-standards \
  --name "Company Test Standards" \
  --version 1.0.0 \
  --changelog "Initial release"
```

### 4.7 GitHub Skill - CI/CD与代码审查专家

**安装命令:**

```bash
clawhub install github
```

**功能特性**

* **PR状态检查**: 一键查看Pull Request的CI构建状态
* **工作流监控**: 列出和分析GitHub Actions运行结果
* **失败日志分析**: 自动提取失败步骤的详细日志
* **高级API查询**: 使用GitHub API进行复杂的数据检索
* **Issue管理**: 批量查询和管理测试缺陷

**适用场景**

* 🔍 **持续集成监控**: 快速定位CI失败原因
* 📊 **测试报告分析**: 自动汇总测试结果和覆盖率
* 🐛 **缺陷追踪**: 关联代码变更与测试失败
* 📝 **代码审查**: 检查PR中的测试覆盖情况

**用法示例**

**场景1: 检查PR的CI状态**

```bash
# AI助手会执行:
gh pr checks 55 --repo owner/repo

# 输出: 显示所有检查项的状态(通过/失败/进行中)
```

**场景2: 查看最近的CI运行记录**

```bash
# AI助手会执行:
gh run list --repo owner/repo --limit 10

# 输出: 最近10次工作流运行,包括状态、触发者、时长
```

**场景3: 分析失败的测试步骤**

```bash
# AI助手会执行:
gh run view <run-id> --repo owner/repo --log-failed

# 输出: 只显示失败步骤的错误日志,帮助快速定位问题
```

**场景4: 查询特定PR的详细信息**

```bash
# 使用API查询
gh api repos/owner/repo/pulls/55 --jq '.title, .state, .user.login'

# 输出: PR标题、状态、创建者
```

**测试工作流集成**

```markdown
测试提交 → 触发CI → AI监控构建状态 
         ↓
    构建失败? → 是 → AI分析失败日志 → 生成诊断报告
         ↓ 否
    AI汇总测试结果 → 更新PR状态 → 通知团队
```

### 4.8 HealthCheck Skill - 安全审计

**安装命令:**

```bash
clawhub install healthcheck
```

**功能特性**

* **全面安全审计**: 检查防火墙、SSH、端口暴露、磁盘加密等
* **风险等级评估**: 自动识别critical/high/medium/low风险项
* **加固建议生成**: 提供具体的修复命令和步骤
* **定期审计计划**: 通过cron设置自动安全检查
* **OpenClaw安全检查**: 专门针对AI代理的安全配置

**适用场景**

* 🛡️ **测试环境安全**: 确保测试服务器符合安全标准
* 🔐 **生产发布前检查**: 部署前的安全审计清单
* 📋 **合规性审计**: 满足安全合规要求(SOC2, ISO27001等)
* 🔄 **持续安全监控**: 定期自动检查安全状态

**用法示例**

**场景1: 执行深度安全审计**

```bash
# AI助手执行:
openclaw security audit --deep

# 输出包含:
# - 监听端口检查
# - 防火墙状态
# - SSH配置安全性
# - 磁盘加密状态
# - 自动更新状态
# - OpenClaw配置安全
```

**场景2: 生成修复方案**

```bash
# AI助手执行:
openclaw security audit --fix

# 输出: 自动应用安全最佳实践(仅限OpenClaw配置)
```

**场景3: 设置定期审计**

```bash
# AI助手会创建cron任务:
openclaw cron add \
  --name "healthcheck:security-audit" \
  --schedule "0 2 * * *" \
  --command "openclaw security audit --deep"

# 每天凌晨2点自动执行安全审计
```






## 九、 Skill-Vetter Skill - 安全审查专家

**安装命令:**

```bash
clawhub install skill-vetter
```

**功能特性**

* **代码安全扫描**: 检测恶意代码、后门、数据窃取
* **权限范围分析**: 评估skill需要的文件、网络、命令权限
* **风险等级分类**: LOW/MEDIUM/HIGH/EXTREME四级评估
* **可疑模式识别**: base64编码、eval执行、外部连接等
* **来源可信度验证**: 检查作者声誉、下载量、更新时间

**适用场景**

* 🔍 **安装前审查**: 在安装任何第三方skill前进行安全检查
* 🛡️ **团队安全规范**: 确保团队使用的skills符合安全标准
* 📊 **风险评估**: 评估引入新工具的安全风险
* 📝 **合规审计**: 记录和证明使用的工具经过安全审查

**用法示例**

**场景1: 审查一个GitHub skill**

```bash
# AI助手会执行:
# 1. 获取仓库信息
curl -s "https://api.github.com/repos/owner/skill-name" | \
  jq '{stars: .stargazers_count, forks: .forks_count, updated: .updated_at}'

# 2. 列出skill文件
curl -s "https://api.github.com/repos/owner/skill-name/contents/skills/my-skill" | \
  jq '.[].name'

# 3. 读取SKILL.md
curl -s "https://raw.githubusercontent.com/owner/skill-name/main/skills/my-skill/SKILL.md"
```

**场景2: 完整的安全审查报告**

AI助手会生成如下报告:

```yaml
SKILL VETTING REPORT
═══════════════════════════════════════
Skill: example-skill
Source: ClawHub
Author: trusted-developer
Version: 1.2.0
───────────────────────────────────────
METRICS:
• Downloads/Stars: 1,250
• Last Updated: 2026-03-01
• Files Reviewed: 5
───────────────────────────────────────
RED FLAGS: None

PERMISSIONS NEEDED:
• Files: Read access to project files
• Network: API calls to github.com
• Commands: git, npm
───────────────────────────────────────
RISK LEVEL: 🟢 LOW

VERDICT: ✅ SAFE TO INSTALL

NOTES: Well-documented skill with clear 
purpose. No suspicious code detected.
Author has good reputation in community.
═══════════════════════════════════════
```