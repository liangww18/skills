---
name: web-artifacts-builder
description: 使用现代前端 Web 技术（React、Tailwind CSS、shadcn/ui）创建复杂的、多组件的 claude.ai HTML 工件工具套件。用于需要状态管理、路由或 shadcn/ui 组件的复杂工件——不用于简单的单文件 HTML/JSX 工件。
license: 完整条款见 LICENSE.txt
---

# Web 工件构建器

要构建强大的前端 claude.ai 工件，请遵循以下步骤：
1. 使用 `scripts/init-artifact.sh` 初始化前端仓库
2. 通过编辑生成的代码开发你的工件
3. 使用 `scripts/bundle-artifact.sh` 将所有代码打包到单个 HTML 文件中
4. 向用户显示工件
5. （可选）测试工件

**技术栈**：React 18 + TypeScript + Vite + Parcel（打包）+ Tailwind CSS + shadcn/ui

## 设计与样式指南

非常重要：为了避免通常称为"AI 废料"的问题，避免过度使用居中布局、紫色渐变、统一圆角和 Inter 字体。

## 快速入门

### 第 1 步：初始化项目

运行初始化脚本创建新的 React 项目：
```bash
bash scripts/init-artifact.sh <project-name>
cd <project-name>
```

这会创建一个完全配置的项目，包含：
- ✅ React + TypeScript（通过 Vite）
- ✅ Tailwind CSS 3.4.1 带 shadcn/ui 主题系统
- ✅ 路径别名（`@/`）已配置
- ✅ 40+ 个 shadcn/ui 组件预安装
- ✅ 包含所有 Radix UI 依赖项
- ✅ Parcel 已配置用于打包（通过 .parcelrc）
- ✅ Node 18+ 兼容性（自动检测并固定 Vite 版本）

### 第 2 步：开发你的工件

要构建工件，编辑生成的文件。参见下面的**常见开发任务**获取指导。

### 第 3 步：打包到单个 HTML 文件

要将 React 应用打包到单个 HTML 工件中：
```bash
bash scripts/bundle-artifact.sh
```

这会创建 `bundle.html`——一个自包含的工件，包含所有 JavaScript、CSS 和依赖项内联。该文件可以直接作为工件在 Claude 对话中分享。

**要求**：你的项目根目录必须有 `index.html`。

**脚本执行的操作**：
- 安装打包依赖项（parcel、@parcel/config-default、parcel-resolver-tspaths、html-inline）
- 创建带有路径别名支持的 `.parcelrc` 配置
- 使用 Parcel 构建（无源映射）
- 使用 html-inline 将所有资源内联到单个 HTML 中

### 第 4 步：与用户分享工件

最后，在对话中与用户分享打包后的 HTML 文件，以便他们可以将其视为工件。

### 第 5 步：测试/可视化工件（可选）

注意：这是一个完全可选的步骤。仅在必要或请求时执行。

要测试/可视化工件，使用可用的工具（包括其他技能或内置工具如 Playwright 或 Puppeteer）。通常，避免预先测试工件，因为它会增加请求和看到完成的工件之间的延迟。如果请求或出现问题，在展示工件后再进行测试。

## 参考

- **shadcn/ui 组件**：https://ui.shadcn.com/docs/components
