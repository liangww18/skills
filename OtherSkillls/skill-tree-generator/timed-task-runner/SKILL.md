---
name: timed-task-runner
description: 定时任务执行器。在用户指定的时间（绝对时间如"今天下午3点"、"明天9点"，或相对时间如"30秒后"、"2分钟后"）自动执行给定的命令或程序。支持通过 cmd 执行命令行指令、直接运行可执行文件（.exe/.bat/.ps1 等）、指定文件路径和工作目录。任务完成后自动记录执行日志、截图反馈并通知用户结果。触发词：定时执行、定时任务、定时运行、延迟执行、过一会执行、几分钟后执行、到X点执行、计划任务、scheduled task、timer、alarm、cron、after X minutes。
---

# Timed Task Runner - 定时任务执行器

## 概述

本技能允许 WorkBuddy 按照用户指定的时间和方式，自动执行命令或运行程序。支持自然语言时间描述、多种执行方式和完整的执行反馈。

## 工作流程

### Step 1: 解析用户意图

从用户请求中提取三个关键信息：

| 参数 | 说明 | 示例 |
|------|------|------|
| **时间** | 执行时间（绝对或相对） | "今天下午3点"、"30秒后"、"明天9点" |
| **目标** | 文件路径或命令 | "D:/script.py"、"npm start"、"dir C:\\" |
| **执行方式** | 如何执行 | cmd命令 / 直接运行可执行文件 / 自动检测 |

如果用户未明确指定执行方式，使用 `auto` 模式自动检测。

### Step 2: 前置校验（静默执行，不询问用户）

在构建命令前，**直接进行校验**，不向用户提问确认：

1. **时间是否已过**：解析目标时间，如果已过期（且不是"现在"/"立即"），直接拒绝并告知用户，不执行任务
2. **目标文件是否存在**：对于文件路径类型（executable/script），检查文件是否存在，不存在则报错退出
3. **信息完整性**：时间和目标都已明确时，**直接部署执行**，不要反问用户"是否确认"

### Step 3: 构建并执行命令

使用 `scripts/scheduler.py` 执行定时任务。

**系统可用的 Python 命令检测**（每次调用脚本前必须执行）：
```bash
which python 2>/dev/null && python --version 2>/dev/null || which python3 2>/dev/null && python3 --version 2>/dev/null
```

**基本用法**：
```bash
python scripts/scheduler.py --time "<时间>" --target "<目标>" --type <执行方式> [--workdir <工作目录>] [--log-dir <日志目录>] [--json-output]
```

**参数说明**：
- `--time / -t`：执行时间（必填），支持自然语言
- `--target / -T`：文件路径或命令（必填）
- `--type / -e`：执行方式（可选，默认 auto）
  - `auto`：自动检测（根据文件扩展名判断）
  - `cmd`：通过终端执行命令字符串（**会打开可见的 CMD 窗口**）
  - `executable`：直接运行可执行文件
  - `script`：按脚本类型选择解释器运行（**会打开可见的 CMD 窗口**）
- `--workdir / -w`：工作目录（可选）
- `--log-dir / -l`：日志保存目录（可选）
- `--json-output / -j`：JSON 格式输出（便于程序解析）
- `--dry-run`：仅预览时间解析结果，不实际执行
- `--visible / -v`：终端窗口控制（可选，默认 auto）
  - `auto`：cmd/script 类型自动弹窗，executable 不弹（自带 GUI）
  - `yes`：强制弹出终端窗口
  - `no`：强制后台静默执行

### Step 4: 执行后反馈

任务完成后，提供三重反馈：

#### 4.1 日志记录（自动）

`scheduler.py` 执行完毕后会自动将执行日志保存到 `logs/` 目录。

**查看日志列表**：
```bash
python scripts/logger.py list [--limit N] [--status success|failed] [--json]
```

**查看日志详情**：
```bash
python scripts/logger.py read <日志文件名或路径>
```

**清理旧日志**：
```bash
python scripts/logger.py clean --keep 50        # 保留最近50条
python scripts/logger.py clean --before 2026-01-01  # 清理1月1日之前的日志
```

#### 4.2 截图反馈（按需）

如果任务涉及 GUI 程序或需要视觉验证，执行截图：

**全屏截图**：
```bash
python scripts/screenshot.py screen [--dir <输出目录>] [--name <文件名>]
```

**窗口截图（仅 Windows）**：
```bash
python scripts/screenshot.py window "窗口标题关键字" [--dir <输出目录>] [--name <文件名>]
```

**列出截图**：
```bash
python scripts/screenshot.py list [--dir <目录>]
```

截图保存在 `screenshots/` 目录中。

#### 4.3 通知用户

将执行结果汇总报告给用户，包含：
- 执行状态（成功/失败）
- 返回码和耗时
- 关键输出摘要（不重复全部 stdout，截取重要部分）
- 日志文件和截图文件路径

## 支持的时间格式

### 绝对时间
| 格式 | 示例 |
|------|------|
| 今天 + 时分 | 今天下午3点、今天上午9:30、今天15:00 |
| 明天 + 时分 | 明天9点、明天下午3点30分、明天 08:00 |
| 后天 + 时分 | 后天14:00 |
| 日期时间 | 2026-04-22 15:00:00 |

### 相对时间
| 格式 | 示例 |
|------|------|
| X 秒后 | 30秒后、60秒钟后 |
| X 分钟后 | 2分钟后、30分钟以后 |
| X 小时后 | 1小时后、3小时20分钟后 |
| 混合 | 1小时30分钟后 |

### 立即执行
- 现在、立即、马上、now

## 支持的执行方式

### 通过 CMD 执行命令
适用于命令行指令：
```bash
python scripts/scheduler.py --time "5分钟后" --target "dir C:\\" --type cmd
python scripts/scheduler.py --time "今天下午3点" --target "npm start" --type cmd --workdir "D:/project"
python scripts/scheduler.py --time "30秒后" --target "echo hello world" --type cmd
```

### 直接运行可执行文件
适用于 .exe、.bat、.cmd、.ps1 等：
```bash
python scripts/scheduler.py --time "明天9点" --target "D:/app/test.exe" --type executable
python scripts/scheduler.py --time "10分钟后" --target "D:/scripts/deploy.bat" --type executable
```

### 自动检测（推荐）
自动根据文件扩展名判断执行方式：
```bash
python scripts/scheduler.py --time "30秒后" --target "D:/script.py"          # 自动用 python 执行
python scripts/scheduler.py --time "1小时后" --target "D:/app.exe"           # 自动直接运行
python scripts/scheduler.py --time "下午3点" --target "npm test" --workdir "D:/project"  # 自动用 cmd
```

## 完整示例

### 示例 1：30秒后运行 Python 脚本
用户说："30秒后帮我运行 D:/test/hello.py"
```bash
python scripts/scheduler.py --time "30秒后" --target "D:/test/hello.py"
```

### 示例 2：今天下午3点执行 npm 构建
用户说："今天下午3点在 D:/webapp 目录下执行 npm run build"
```bash
python scripts/scheduler.py --time "今天下午3点" --target "npm run build" --workdir "D:/webapp"
```

### 示例 3：明天9点启动程序并截图
用户说："明天早上9点帮我打开 D:/tools/monitor.exe，运行后截个图"
```bash
# 先执行程序
python scripts/scheduler.py --time "明天9点" --target "D:/tools/monitor.exe" --type executable
# 等程序启动后截图（需根据实际情况调整延迟）
python scripts/scheduler.py --time "明天9点01分" --target "python scripts/screenshot.py screen"
```

### 示例 4：2分钟后执行批处理并记录日志
用户说："2分钟后执行 D:/scripts/backup.bat，执行完把日志发给我"
```bash
python scripts/scheduler.py --time "2分钟后" --target "D:/scripts/backup.bat" --json-output
# 执行完后查看日志
python scripts/logger.py list --limit 1 --json
```

## 资源目录

### scripts/
- `scheduler.py` - 核心调度器：时间解析 + 倒计时等待 + 任务执行 + 日志保存
- `logger.py` - 日志管理器：查看、搜索、清理执行日志
- `screenshot.py` - 截图工具：全屏截图、窗口截图（Windows）、截图管理

### 自动生成的数据目录
- `logs/` - 执行日志存放目录（首次执行后自动创建）
- `screenshots/` - 截图存放目录（首次截图后自动创建）

## 注意事项

- **时间已过则拒绝**：如果用户指定的时间已经过去（"现在"/"立即"除外），直接取消任务并告知用户
- **信息完整直接执行**：时间和执行目标都明确时，直接部署执行，不要再询问用户确认
- **文件不存在则报错**：执行前会自动校验目标文件是否存在，不存在直接报错退出
- 所有脚本路径基于技能目录 `C:\Users\Administrator\.workbuddy\skills\timed-task-runner\`
- 任务执行超时上限为 1 小时
- 截图功能在 Windows 上使用 PowerShell 原生 API，无需额外安装依赖
- 窗口截图（按标题关键字）仅支持 Windows 平台
