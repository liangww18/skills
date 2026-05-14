---
name: web-to-md
description: 抓取网页并将其保存为干净的 Markdown 文件，包含前置信息。当用户提供一个 URL 并希望抓取、保存、归档或转换页面为 Markdown 时使用。触发条件包括“抓取此内容”、“保存此页面”、“转换为 Markdown”、“从中下载文档”或任何有保存意图的 URL。
---

# 网页转 Markdown

两种模式：
- **快速** — `WebFetch`。快速，可能会进行总结。最适合文章和博客帖子。
- **精确** — `urllib` + `markdownify`。逐字内容。最适合技术文档和 API 参考。

模式在第二步中**自动检测**。用户可以随时通过说“使用快速模式”或“使用精确模式”来覆盖。

## 工作流程

复制并跟踪进度：

```
[ ] 1. Resolve proxy (if ALUVIA_API_KEY set)
[ ] 2. Fetch raw HTML + JS-render check
[ ] 3. Auto-detect mode
[ ] 4. Detect and filter nav links
[ ] 5. Ask user which pages to scrape
[ ] 6. Convert and save each page
[ ] 7. Print summary
```

---

### 1. 解决代理

检查环境中的 `ALUVIA_API_KEY`：

```python
import os, urllib.request, json

api_key = os.environ.get("ALUVIA_API_KEY")
proxy_url = None

if api_key:
    req = urllib.request.Request(
        "https://api.aluvia.io/v1/account/connections",
        headers={"Authorization": f"Bearer {api_key}"}
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read())
    connections = data.get("data", [])
    if connections:
        proxy_url = connections[0]["proxy_urls"]["url"]
```

如果 `proxy_url` 被设置，则在所有后续的 `urllib` 请求中通过 `ProxyHandler` 使用它：

```python
handlers = [urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url})] if proxy_url else []
opener = urllib.request.build_opener(*handlers)
```

使用 `opener.open(req)` 代替 `urllib.request.urlopen()` 来处理步骤 2 和 6 中的每次请求。

如果 `ALUVIA_API_KEY` 未设置或调用失败，请继续执行而不使用代理 — 不要报错。

---

### 2. 获取原始 HTML

使用 `python3` + `urllib` 并设置浏览器的 User-Agent。提取 `<title>`，去掉尾部的 `| 网站名称`。

**JS 渲染检查** — 仅在以下两者都为真时标记：
- 原始 HTML 小于 2000 个字符，或者 `<body>` 中有少于 3 个块标签（`p`、`h1-h6`、`li`、`section`、`div`）
- 且内容明显为空（不仅仅是 Next.js/Nuxt 的 SSR 包装）

如果被标记，发出警告并提供：
> "⚠️ Appears JS-rendered. Options: (1) continue anyway (2) retry via Jina Reader — `https://r.jina.ai/<url>` (3) cancel"

如果用户选择 Jina，请更换 URL 并使用快速模式。跳过导航检测。

---

### 3. 自动检测模式

使用已获取的 URL 和原始 HTML，静默选择模式，然后通知用户：

**如果符合以下任一条件，请使用 `precise`：**
- URL 路径包含 `/docs/`、`/api/`、`/reference/`、`/guide/`、`/manual/`、`/sdk/`
- 页面代码密度高：HTML 中有超过 5 个 `<code>` 或 `<pre>` 块
- 域名是已知的开发文档网站（例如 `platform.claude.com`、`docs.`、`developer.`）

**否则使用 `fast`**（博客、营销、文章、着陆页）。

通知用户：
> "Auto-selected **[mode]** mode based on [reason: URL pattern / code density / domain]. Reply 'fast' or 'precise' to override, or press Enter to continue."

等待回复。如果按下回车或没有覆盖，则继续。

---

### 4. 导航链接

使用在步骤 2 中获取的原始 HTML — 不要重新获取 URL。

扫描 HTML，识别所有看起来像文档或内容页面的导航和侧边栏链接。提取所有匹配的 `(title, url)` 对 — 不要截断或总结。

- 规范化相对 URL：如果 URL 以 `/` 开头，前面加上基础域名（例如 `/docs/guide` → `https://example.com/docs/guide`）
- 排除：登录、注册、主页、关于、联系、更新日志、状态、标签以及任何外部域名
- 仅包含同一域名的非锚链接

如果没有找到链接 → 仅抓取主 URL。

---

### 5. 询问用户

如果找到导航链接：
```
Found N related pages. Which to scrape?
1. Title — url
2. Title — url
Reply: "all", "none", or "1 3 5"
```
如果“所有”并且 N > 10：确认 — “那是 N 页，每页之间大约有 1 秒的延迟。继续吗？”

---

### 6. 转换并保存

对于每个 URL — 首先检查文件是否存在：
> "⚠️ `./scraped/file.md` exists. Overwrite? (yes / no / skip)"

**速率限制：** 在抓取多个 URL 时，请求之间延迟 1–2 秒。

**快速模式：**  
使用 `WebFetch`。如果响应显示“输出过大... 已保存到：/path/file.txt”，请使用 `bash`（`cat`）读取它。

如果结果 < 500 个字符或没有标题和列表，请建议：
> "⚠️ Fast mode returned thin content. Retry with precise? (yes / no)"

**精确模式：**  
重用步骤 2 中的 HTML 作为主 URL。对于导航页面，使用 `opener` 获取最新内容（如果设置了代理）。  
- 检查 `markdownify`：`python3 -c "import markdownify" 2>/dev/null || pip install markdownify -q --break-system-packages`  
- 去除 `<script>`、`<style>`、`<nav>`、`<footer>`、`<header>`、`<aside>`  
- 隔离内容：`<main>` → `<article>` → 类名/ID 为 `content|docs|prose` 的元素 → 最大的 `<div>` → `<body>`  
- 使用 `markdownify` 转换（ATX 标题、表格、无图片），清理空行  

**质量检查（两种模式）：**  
- 无 `#` 标题 → 警告 `⚠️ 无标题`  
- 无空行 → 警告 `⚠️ 单一文本块`  
- 两个警告 → 前置 `> ⚠️ JS 渲染页面 — 结构可能丢失`  

保存到 `./scraped/<slug>.md`：
```markdown
---
title: "Page Title"
source: "https://..."
scraped: "YYYY-MM-DD"
mode: fast | precise
---
```

---

### 7. 摘要

```
Done. Saved N file(s) [mode: fast|precise]:
  - ./scraped/page.md (4,200 chars)
  - ./scraped/other.md (skipped — already exists)
  - ./scraped/broken.md ⚠️ No headings
```

## 错误
- WebFetch 失败或为空 → 跳过，报告
- markdownify 安装失败 → 使用正则标签剥离作为备选，警告用户
- 非 200 状态或超时 → 跳过，报告
- Aluvia API 无法访问或没有返回连接 → 不使用代理，警告用户
