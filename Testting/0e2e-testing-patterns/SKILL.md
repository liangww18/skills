---
name: e2e-testing-patterns
model: standard
category: testing
description: 使用 Playwright (Python) 和 Cypress 构建可靠、快速的端到端测试套件。覆盖关键用户旅程、消除不稳定测试、CI/CD 集成。
version: 1.1
keywords: [e2e, end-to-end, playwright-python, pytest, browser testing, integration tests, test automation, flaky tests, visual regression]
---

# 端到端测试模式 (Python Edition)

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
   / 单元测试  \      ← 大量：快速、隔离、覆盖边界情况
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

## 环境准备

```bash
pip install pytest-playwright
playwright install --with-deps
```

---

## Playwright Python 模式

### 配置

```python
# conftest.py
import pytest
from playwright.sync_api import Page, BrowserContext


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """全局浏览器上下文配置"""
    return {
        **browser_context_args,
        "base_url": "http://localhost:3000",
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.fixture(autouse=True)
def setup_test_artifacts(browser_context: BrowserContext):
    """失败时自动截图、录屏、追踪"""
    browser_context.tracing.start(screenshots=True, snapshots=True)
    yield
    browser_context.tracing.stop(path="trace.zip")
```

```ini
# pytest.ini
[pytest]
testpaths = e2e/tests
filterwarnings =
    ignore::DeprecationWarning
```

```bash
# 多浏览器运行（等价 playwright.config.ts 中的 projects）
pytest --browser=chromium --browser=firefox --browser=webkit

# 移动端模拟
pytest --device="iPhone 13" --browser=chromium

# 重试策略
pytest --retries=2 --only-rerun="flaky"

# 失败时保留产物
pytest --screenshot=only-on-failure --video=retain-on-failure --tracing=retain-on-failure
```

### 模式：页面对象模型 (Page Object Model)

将页面逻辑封装起来。测试读起来像用户故事。

```python
# pages/login_page.py
from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email_input = page.get_by_label("Email")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.error_message = page.get_by_role("alert")

    def goto(self):
        self.page.goto("/login")

    def login(self, email: str, password: str):
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()
```

```python
# tests/test_login.py
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage


def test_successful_login_redirects_to_dashboard(page: Page):
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login("user@example.com", "password123")

    expect(page).to_have_url("/dashboard")
    expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
```

### 模式：测试数据夹具 (Fixtures with pytest)

自动创建和清理测试数据。

```python
# conftest.py（或在 tests 目录下创建 conftest.py）
import pytest
import time
from dataclasses import dataclass


@dataclass
class TestUser:
    id: str
    email: str
    password: str


@pytest.fixture
def test_user(page: Page):
    """设置：创建用户；拆卸：清理用户"""
    uid = f"test-{int(time.time() * 1000)}"
    user = TestUser(
        id=uid,
        email=f"{uid}@example.com",
        password="Test123!@#",
    )
    # 调用 API 创建用户
    page.request.post("/api/users", data={
        "email": user.email,
        "password": user.password,
    })

    yield user  # 测试执行期间使用该用户

    # 拆卸：清理
    page.request.delete(f"/api/users/{user.id}")
```

```python
# tests/test_profile.py
def test_user_can_update_profile(page: Page, test_user: TestUser):
    page.goto("/login")
    page.get_by_label("Email").fill(test_user.email)
    page.get_by_label("Password").fill(test_user.password)
    page.get_by_role("button", name="Login").click()

    # ... 后续测试步骤
```

### 模式：智能等待

绝不使用固定超时。等待特定条件。

```python
# ❌ 不稳定：固定超时
page.wait_for_timeout(3000)

# ✅ 稳定：等待条件
page.wait_for_load_state("networkidle")
page.wait_for_url("**/dashboard")

# ✅ 最佳：自动等待断言
expect(page.get_by_text("Welcome")).to_be_visible()
expect(page.get_by_role("button", name="Submit")).to_be_enabled()

# 等待 API 响应  —— 等价异步上下文管理器
with page.expect_response(lambda r: "/api/users" in r.url and r.status == 200):
    page.get_by_role("button", name="Load").click()
```

### 模式：网络模拟

将测试与真实外部服务隔离。

```python
def test_shows_error_when_api_fails(page: Page):
    """模拟 API 返回 500 错误"""
    def handle_route(route):
        route.fulfill(
            status=500,
            body='{"error": "Server Error"}',
        )

    page.route("**/api/users", handle_route)
    page.goto("/users")
    expect(page.get_by_text("Failed to load users")).to_be_visible()


def test_handles_slow_network_gracefully(page: Page):
    """模拟慢速网络"""
    def handle_route(route):
        import asyncio
        asyncio.sleep(3)   # 模拟 3 秒延迟
        route.continue_()

    page.route("**/api/data", handle_route)
    page.goto("/dashboard")
    expect(page.get_by_text("Loading...")).to_be_visible()
```

---

## Cypress 模式（参考，JavaScript 专用）

> Cypress 无 Python 版本。以下为 JS 项目中的等效模式，供混合技术栈参考。

### 自定义命令

```javascript
// cypress/support/commands.ts
Cypress.Commands.add("login", (email, password) => {
  cy.visit("/login");
  cy.get('[data-testid="email"]').type(email);
  cy.get('[data-testid="password"]').type(password);
  cy.get('[data-testid="login-button"]').click();
  cy.url().should("include", "/dashboard");
});
```

### Python Playwright 等效写法

```python
# 抽取为 helper 函数，不依赖 custom commands
def login(page: Page, email: str, password: str):
    page.goto("/login")
    page.get_by_test_id("email").fill(email)
    page.get_by_test_id("password").fill(password)
    page.get_by_test_id("login-button").click()
    expect(page).to_have_url("/dashboard")
```

### 网络拦截 (Cypress)

```javascript
cy.intercept("GET", "/api/users", {
  statusCode: 200,
  body: [{ id: 1, name: "John" }],
}).as("getUsers");

cy.visit("/users");
cy.wait("@getUsers");
```

### Python Playwright 等效写法

```python
def handle_users(route):
    route.fulfill(
        status=200,
        content_type="application/json",
        body='[{"id": 1, "name": "John"}]',
    )

page.route("**/api/users", handle_users)
page.goto("/users")

# 或用 expect_response 等待特定请求完成
with page.expect_response(lambda r: "/api/users" in r.url):
    page.goto("/users")
```

---

## 选择器策略

| 优先级 | 选择器类型 | Playwright Python 示例 | 原因 |
|----------|--------------|---------------------------|-----|
| 1 | **角色 + 名称** | `page.get_by_role("button", name="Submit")` | 无障碍、面向用户 |
| 2 | **标签** | `page.get_by_label("Email address")` | 无障碍、语义化 |
| 3 | **data-testid** | `page.get_by_test_id("checkout-form")` | 稳定、显式用于测试 |
| 4 | **文本内容** | `page.get_by_text("Welcome back")` | 面向用户 |
| ❌ | CSS 类 | `.btn-primary` | 样式变更即失效 |
| ❌ | DOM 结构 | `div > form > input:nth-child(2)` | 任何重构即失效 |

```python
# ❌ 差：脆弱的选择器
page.locator(".btn.btn-primary.submit-button").click()
page.locator("div > form > div:nth-child(2) > input").fill("text")

# ✅ 好：稳定的选择器
page.get_by_role("button", name="Submit").click()
page.get_by_label("Email address").fill("user@example.com")
page.get_by_test_id("email-input").fill("user@example.com")
```

---

## 视觉回归测试

```python
def test_homepage_looks_correct(page: Page):
    page.goto("/")
    expect(page).to_have_screenshot("homepage.png", full_page=True, max_diff_pixels=100)


def test_button_states(page: Page):
    button = page.get_by_role("button", name="Submit")

    expect(button).to_have_screenshot("button-default.png")

    button.hover()
    expect(button).to_have_screenshot("button-hover.png")
```

---

## 无障碍测试

```bash
pip install axe-playwright-python
```

```python
from axe_playwright_python.async_playwright import AxePlaywright


def test_page_has_no_accessibility_violations(page: Page):
    page.goto("/")

    axe = AxePlaywright()
    results = axe.run(page)

    assert results.violations_count == 0, results.generate_report()
```

如需排除第三方组件：

```python
results = axe.run(page, options={
    "runOnly": ["wcag2a", "wcag2aa"],
})
```

---

## 调试失败的测试

```bash
# 使用有头模式运行（看到浏览器界面）
pytest --headed

# 调试模式（逐步执行）
PWDEBUG=1 pytest

# 查看 HTML 报告
playwright show-report
```

```python
# 添加测试步骤以获得更好的失败报告
import pytest

def test_checkout_flow(page: Page):
    with page.expect_response(lambda r: "/cart" in r.url):
        page.goto("/products")
        page.get_by_role("button", name="Add to Cart").click()

    # 如果这步失败，你就知道是哪个步骤出了问题
    with page.expect_response(lambda r: "/checkout" in r.url):
        page.goto("/checkout")

# 暂停以进行人工检查
page.pause()
```

---

## 不稳定测试检查清单

当测试间歇性失败时，检查：

| 问题 | 修复方法 |
|-------|-----|
| 固定的 `wait_for_timeout()` 调用 | 替换为 `wait_for_selector()` 或 expect 断言 |
| 页面加载时的竞态条件 | 等待 `networkidle` 或特定元素 |
| 测试数据污染 | 确保测试创建/清理自己的数据（pytest fixture yield） |
| 动画时序 | 等待动画完成或禁用它们 |
| 视口不一致 | 在 conftest 中设置明确的视口 |
| 随机测试顺序问题 | 测试必须相互独立 |
| 第三方服务不稳定 | 模拟外部 API（`page.route()`） |

---

## CI/CD 集成

```yaml
# GitHub Actions 示例
name: E2E Tests (Python)
on: [push, pull_request]

jobs:
  e2e:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install pytest-playwright
      - run: playwright install --with-deps
      - run: pip install -r requirements.txt
      - run: npm run build & npx wait-on http://localhost:3000
      - run: pytest --browser=chromium --browser=firefox
      - uses: actions/upload-artifact@v4
        if: failure()
        with:
          name: test-results
          path: test-results/
```

---

## 禁止事项

1. **绝不使用固定的 `wait_for_timeout()`** —— 它们会导致不稳定测试并拖慢套件
2. **绝不依赖 CSS 类或 DOM 结构作为选择器** —— 使用角色、标签或 data-testid
3. **绝不在测试间共享状态** —— 每个测试必须完全独立
4. **绝不测试实现细节** —— 测试用户看到和做的事，而非内部结构
5. **绝不跳过清理** —— fixture yield 之后始终清理测试数据，即使测试失败也要做
6. **绝不用端到端测试测试所有内容** —— 保留给关键路径；边界情况使用更快的测试
7. **绝不忽视不稳定测试** —— 立即修复或删除它们；不稳定的测试比没有测试更糟
8. **绝不在选择器中硬编码测试数据** —— 对变化的内容使用动态等待

---

## 快速参考

### Playwright Python 命令

```python
# 导航
page.goto("/path")
page.go_back()
page.reload()

# 交互
page.locator("selector").click()
page.locator("selector").fill("text")
page.locator("selector").type("text")       # 逐字符输入
page.locator("select").select_option("value")
page.locator("checkbox").check()

# 推荐：优先使用定位器 API
page.get_by_role("button", name="Submit").click()
page.get_by_label("Email").fill("user@example.com")
page.get_by_test_id("email-input").fill("user@example.com")

# 断言
expect(page).to_have_url("/expected")
expect(locator).to_be_visible()
expect(locator).to_have_text("expected")
expect(locator).to_be_enabled()
expect(locator).to_have_count(3)
```

### Cypress 命令（JS 参考）

```javascript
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

---

## Python 特有注意事项

### pytest 参数化测试

```python
import pytest

@pytest.mark.parametrize("email,password,expected_url", [
    ("user@example.com", "password123", "/dashboard"),
    ("admin@example.com", "admin123", "/admin"),
])
def test_login_scenarios(page: Page, email: str, password: str, expected_url: str):
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url(expected_url)
```

### pytest 标记

```python
# 跳过测试
@pytest.mark.skip(reason="功能尚未实现")
def test_new_feature(page: Page):
    ...

# 标记为预期失败
@pytest.mark.xfail(reason="已知问题 #123")
def test_known_bug(page: Page):
    ...
```

### 并发与分片

```bash
# 并行执行（默认 CPU 核数）
pytest -n auto

# 分片（CI 中多 Job 并行）
pytest --shard-index=0 --total-shards=4
pytest --shard-index=1 --total-shards=4
```
