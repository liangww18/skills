---
name: e2e-testing-patterns
model: standard
category: testing
description: 使用 Playwright 和 Cypress 构建可靠、快速的端到端测试套件。覆盖关键用户旅程、消除不稳定测试、CI/CD 集成。
version: 1.0
keywords: [e2e, end-to-end, playwright, cypress, browser testing, integration tests, test automation, flaky tests, visual regression]
---

# 端到端测试模式

> 测试用户的行为，而非代码的运作方式。端到端测试证明系统作为一个整体正常工作——它们是您发布的信心所在。

---

## 本技能的功能

提供构建端到端测试套件的模式，能够：
- 在用户发现问题之前捕获回归
- 运行速度快到可以用于 CI/CD
- 保持稳定（无不稳定失败）
- 覆盖关键用户旅程而不过度测试

## 何时使用

- **为 Web 应用实施端到端测试自动化**
- **调试间歇性失败的不稳定测试**
- **设置含浏览器测试的 CI/CD 测试流水线**
- **测试关键用户工作流**（认证、结账、注册）
- **选择端到端测试的内容** vs 单元/集成测试

---

## 测试金字塔 — 了解你的层次

```
        /\
       /E2E\         ← 少量：仅关键路径（本技能）
      /─────\
     /集成测试\        ← 较多：组件交互，API 契约
    /────────\
   /单元测试\      ← 大量：快速、隔离、覆盖边界情况
  /────────────\
```

### 端到端测试的用途

| 端到端测试 ✓ | 非端到端测试 ✗ |
|-------------|-----------------|
| 关键用户旅程（登录 → 仪表盘 → 操作 → 登出） | 单元级别逻辑（使用单元测试） |
| 多步骤流程（结账、注册向导） | API 契约（使用集成测试） |
| 跨浏览器兼容性 | 边界情况（太慢，使用单元测试） |
| 真实 API 集成 | 内部实现细节 |
| 认证流程 | 组件视觉状态（使用 Storybook） |

**经验法则：** 如果某个功能被破坏会对你的业务造成重大打击，就用端到端测试它。如果只是不方便，用单元/集成测试更快地覆盖它。

---

## 核心原则

| 原则 | 原因 | 方法 |
|-----------|-----|-----|
| **测试行为，而非实现** | 经得起重构 | 断言用户可见的结果，而非 DOM 结构 |
| **独立测试** | 可并行、可调试 | 每个测试创建自己的数据，完成后清理 |
| **确定性等待** | 不产生不稳定 | 等待条件而非固定超时 |
| **稳定选择器** | 经得起 UI 变化 | 使用 `data-testid`、角色、标签——绝不使用 CSS 类 |
| **快速反馈** | 开发者愿意运行 | 模拟外部服务、并行化、分片 |

---

## Playwright 模式

### 配置

```typescript
// playwright.config.ts
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30000,
  expect: { timeout: 5000 },
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [["html"], ["junit", { outputFile: "results.xml" }]],
  use: {
    baseURL: "http://localhost:3000",
    trace: "on-first-retry",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["Desktop Safari"] } },
    { name: "mobile", use: { ...devices["iPhone 13"] } },
  ],
});
```

### 模式：页面对象模型

将页面逻辑封装起来。测试读起来像用户故事。

```typescript
// pages/LoginPage.ts
import { Page, Locator } from "@playwright/test";

export class LoginPage {
  readonly page: Page;
  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly loginButton: Locator;
  readonly errorMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.emailInput = page.getByLabel("Email");
    this.passwordInput = page.getByLabel("Password");
    this.loginButton = page.getByRole("button", { name: "Login" });
    this.errorMessage = page.getByRole("alert");
  }

  async goto() {
    await this.page.goto("/login");
  }

  async login(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.loginButton.click();
  }
}

// tests/login.spec.ts
import { test, expect } from "@playwright/test";
import { LoginPage } from "../pages/LoginPage";

test("successful login redirects to dashboard", async ({ page }) => {
  const loginPage = new LoginPage(page);
  await loginPage.goto();
  await loginPage.login("user@example.com", "password123");

  await expect(page).toHaveURL("/dashboard");
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
});
```

### 模式：测试数据夹具

自动创建和清理测试数据。

```typescript
// fixtures/test-data.ts
import { test as base } from "@playwright/test";

export const test = base.extend<{ testUser: TestUser }>({
  testUser: async ({}, use) => {
    // 设置：创建用户
    const user = await createTestUser({
      email: `test-${Date.now()}@example.com`,
      password: "Test123!@#",
    });

    await use(user);

    // 拆卸：清理
    await deleteTestUser(user.id);
  },
});

// 使用方式 —— testUser 在测试前创建，测试后删除
test("user can update profile", async ({ page, testUser }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill(testUser.email);
  // ...
});
```

### 模式：智能等待

绝不使用固定超时。等待特定条件。

```typescript
// ❌ 不稳定：固定超时
await page.waitForTimeout(3000);

// ✅ 稳定：等待条件
await page.waitForLoadState("networkidle");
await page.waitForURL("/dashboard");

// ✅ 最佳：自动等待断言
await expect(page.getByText("Welcome")).toBeVisible();
await expect(page.getByRole("button", { name: "Submit" })).toBeEnabled();

// 等待 API 响应
const responsePromise = page.waitForResponse(
  (r) => r.url().includes("/api/users") && r.status() === 200
);
await page.getByRole("button", { name: "Load" }).click();
await responsePromise;
```

### 模式：网络模拟

将测试与真实外部服务隔离。

```typescript
test("shows error when API fails", async ({ page }) => {
  // 模拟 API 响应
  await page.route("**/api/users", (route) => {
    route.fulfill({
      status: 500,
      body: JSON.stringify({ error: "Server Error" }),
    });
  });

  await page.goto("/users");
  await expect(page.getByText("Failed to load users")).toBeVisible();
});

test("handles slow network gracefully", async ({ page }) => {
  await page.route("**/api/data", async (route) => {
    await new Promise((r) => setTimeout(r, 3000)); // 模拟延迟
    await route.continue();
  });

  await page.goto("/dashboard");
  await expect(page.getByText("Loading...")).toBeVisible();
});
```

---

## Cypress 模式

### 自定义命令

```typescript
// cypress/support/commands.ts
declare global {
  namespace Cypress {
    interface Chainable {
      login(email: string, password: string): Chainable<void>;
      dataCy(value: string): Chainable<JQuery<HTMLElement>>;
    }
  }
}

Cypress.Commands.add("login", (email, password) => {
  cy.visit("/login");
  cy.get('[data-testid="email"]').type(email);
  cy.get('[data-testid="password"]').type(password);
  cy.get('[data-testid="login-button"]').click();
  cy.url().should("include", "/dashboard");
});

Cypress.Commands.add("dataCy", (value) => {
  return cy.get(`[data-cy="${value}"]`);
});

// 使用方式
cy.login("user@example.com", "password");
cy.dataCy("submit-button").click();
```

### 网络拦截

```typescript
// 模拟 API
cy.intercept("GET", "/api/users", {
  statusCode: 200,
  body: [{ id: 1, name: "John" }],
}).as("getUsers");

cy.visit("/users");
cy.wait("@getUsers");
cy.get('[data-testid="user-list"]').children().should("have.length", 1);
```

---

## 选择器策略

| 优先级 | 选择器类型 | 示例 | 原因 |
|----------|--------------|---------|-----|
| 1 | **角色 + 名称** | `getByRole("button", { name: "Submit" })` | 无障碍、面向用户 |
| 2 | **标签** | `getByLabel("Email address")` | 无障碍、语义化 |
| 3 | **data-testid** | `getByTestId("checkout-form")` | 稳定、显式用于测试 |
| 4 | **文本内容** | `getByText("Welcome back")` | 面向用户 |
| ❌ | CSS 类 | `.btn-primary` | 样式变更即失效 |
| ❌ | DOM 结构 | `div > form > input:nth-child(2)` | 任何重构即失效 |

```typescript
// ❌ 差：脆弱的选择器
cy.get(".btn.btn-primary.submit-button").click();
cy.get("div > form > div:nth-child(2) > input").type("text");

// ✅ 好：稳定的选择器
page.getByRole("button", { name: "Submit" }).click();
page.getByLabel("Email address").fill("user@example.com");
page.getByTestId("email-input").fill("user@example.com");
```

---

## 视觉回归测试

```typescript
// Playwright 视觉比较
test("homepage looks correct", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveScreenshot("homepage.png", {
    fullPage: true,
    maxDiffPixels: 100,
  });
});

test("button states", async ({ page }) => {
  const button = page.getByRole("button", { name: "Submit" });

  await expect(button).toHaveScreenshot("button-default.png");

  await button.hover();
  await expect(button).toHaveScreenshot("button-hover.png");
});
```

---

## 无障碍测试

```typescript
// npm install @axe-core/playwright
import AxeBuilder from "@axe-core/playwright";

test("page has no accessibility violations", async ({ page }) => {
  await page.goto("/");

  const results = await new AxeBuilder({ page })
    .exclude("#third-party-widget")  // 排除你无法控制的部分
    .analyze();

  expect(results.violations).toEqual([]);
});
```

---

## 调试失败的测试

```bash
# 使用有头模式运行（看到浏览器界面）
npx playwright test --headed

# 调试模式（逐步执行）
npx playwright test --debug

# 查看失败测试的追踪查看器
npx playwright show-report
```

```typescript
// 添加测试步骤以获得更好的失败报告
test("checkout flow", async ({ page }) => {
  await test.step("Add item to cart", async () => {
    await page.goto("/products");
    await page.getByRole("button", { name: "Add to Cart" }).click();
  });

  await test.step("Complete checkout", async () => {
    await page.goto("/checkout");
    // ... 如果这步失败，你就知道是哪个步骤出了问题
  });
});

// 暂停以进行人工检查
await page.pause();
```

---

## 不稳定测试检查清单

当测试间歇性失败时，检查：

| 问题 | 修复方法 |
|-------|-----|
| 固定的 `waitForTimeout()` 调用 | 替换为 `waitForSelector()` 或 expect 断言 |
| 页面加载时的竞态条件 | 等待 `networkidle` 或特定元素 |
| 测试数据污染 | 确保测试创建/清理自己的数据 |
| 动画时序 | 等待动画完成或禁用它们 |
| 视口不一致 | 在配置中设置明确的视口 |
| 随机测试顺序问题 | 测试必须相互独立 |
| 第三方服务不稳定 | 模拟外部 API |

---

## CI/CD 集成

```yaml
# GitHub Actions 示例
name: E2E Tests
on: [push, pull_request]

jobs:
  e2e:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npm run build
      - run: npm run start & npx wait-on http://localhost:3000
      - run: npx playwright test
      - uses: actions/upload-artifact@v4
        if: failure()
        with:
          name: playwright-report
          path: playwright-report/
```

---

## 禁止事项

1. **绝不使用固定的 `waitForTimeout()` 或 `cy.wait(ms)`** —— 它们会导致不稳定测试并拖慢套件
2. **绝不依赖 CSS 类或 DOM 结构作为选择器** —— 使用角色、标签或 data-testid
3. **绝不在测试间共享状态** —— 每个测试必须完全独立
4. **绝不测试实现细节** —— 测试用户看到和做的事，而非内部结构
5. **绝不跳过清理** —— 始终删除你创建的测试数据，即使测试失败也要做
6. **绝不用端到端测试测试所有内容** —— 保留给关键路径；边界情况使用更快的测试
7. **绝不忽视不稳定测试** —— 立即修复或删除它们；不稳定的测试比没有测试更糟
8. **绝不在选择器中硬编码测试数据** —— 对变化的内容使用动态等待

---

## 快速参考

### Playwright 命令

```typescript
// 导航
await page.goto("/path");
await page.goBack();
await page.reload();

// 交互
await page.click("selector");
await page.fill("selector", "text");
await page.type("selector", "text");  // 逐字符输入
await page.selectOption("select", "value");
await page.check("checkbox");

// 断言
await expect(page).toHaveURL("/expected");
await expect(locator).toBeVisible();
await expect(locator).toHaveText("expected");
await expect(locator).toBeEnabled();
await expect(locator).toHaveCount(3);
```

### Cypress 命令

```typescript
// 导航
cy.visit("/path");
cy.go("back");
cy.reload();

// 交互
cy.get("selector").click();
cy.get("selector").type("text");
cy.get("selector").clear().type("text");
cy.get("select").select("value");
cy.get("checkbox").check();

// 断言
cy.url().should("include", "/expected");
cy.get("selector").should("be.visible");
cy.get("selector").should("have.text", "expected");
cy.get("selector").should("have.length", 3);
```
