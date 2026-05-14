#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Timed Task Runner - 定时任务执行器
支持自然语言时间解析、CMD 命令执行和可执行文件直接运行。
"""

import argparse
import subprocess
import sys
import os
import time
import json
import platform
import tempfile
from datetime import datetime, timedelta
from pathlib import Path


def parse_natural_time(time_str: str) -> datetime:
    """
    将自然语言时间描述解析为 datetime 对象。

    支持格式：
    - 绝对时间：今天下午3点、明天9点、明天下午3点30分、2026-04-22 15:00
    - 相对时间：2分钟后、30秒后、1小时后、3小时20分钟后
    - 立即执行：现在、立即、马上
    """
    time_str = time_str.strip().lower()
    now = datetime.now()

    # ---- 立即执行 ----
    if time_str in ("现在", "立即", "马上", "now"):
        return now

    # ---- 相对时间 ----
    relative_keywords = {
        "秒": "seconds",
        "秒钟": "seconds",
        "分": "minutes",
        "分钟": "minutes",
        "小时": "hours",
        "时": "hours",
    }

    # 尝试匹配 "X[单位][后]" 格式
    import re
    # 匹配 "1小时20分钟后", "30秒后", "2分钟后" 等
    pattern = r"(\d+)\s*(秒|秒钟|分|分钟|小时|时)\s*(?:之后?|以后?|后)?"
    matches = re.findall(pattern, time_str)
    if matches:
        delta = timedelta()
        for val, unit in matches:
            key = relative_keywords.get(unit, "minutes")
            if key == "seconds":
                delta += timedelta(seconds=int(val))
            elif key == "minutes":
                delta += timedelta(minutes=int(val))
            elif key == "hours":
                delta += timedelta(hours=int(val))
        return now + delta

    # ---- 绝对时间：自然语言 ----
    day_offset = 0
    if "后天" in time_str:
        day_offset = 2
        time_str = time_str.replace("后天", "")
    elif "明天" in time_str:
        day_offset = 1
        time_str = time_str.replace("明天", "")
    elif "今天" in time_str:
        day_offset = 0
        time_str = time_str.replace("今天", "")
    else:
        # 无日期关键词，默认今天
        pass

    target_date = now.date() + timedelta(days=day_offset)

    # 解析时间部分
    hour = 0
    minute = 0
    second = 0

    # 匹配 "下午3点" "上午9点30分" "晚上8点15" "3:30" "15:00"
    # 先匹配 HH:MM 格式
    hm_match = re.search(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", time_str)
    if hm_match:
        hour = int(hm_match.group(1))
        minute = int(hm_match.group(2))
        second = int(hm_match.group(3)) if hm_match.group(3) else 0
        # 处理上午/下午
        if hour < 12:
            if "下午" in time_str or "晚上" in time_str or "晚间" in time_str:
                hour += 12
        elif hour == 12 and "上午" in time_str:
            hour = 0
    else:
        # 匹配 "X点Y分" 格式
        point_match = re.search(r"(\d{1,2})\s*点\s*(?:([零一二三四五六七八九十\d]{1,2})\s*分?)?", time_str)
        if point_match:
            hour = int(point_match.group(1))
            min_str = point_match.group(2)
            if min_str:
                # 中文数字转换
                cn_map = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4,
                          "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
                if min_str.isdigit():
                    minute = int(min_str)
                elif min_str in cn_map:
                    minute = cn_map[min_str]
                elif "十" in min_str and len(min_str) > 1:
                    parts = min_str.split("十")
                    tens = 1
                    if parts[0]:
                        tens = cn_map.get(parts[0], 1)
                    ones = cn_map.get(parts[1], 0) if parts[1] else 0
                    minute = tens * 10 + ones
                else:
                    minute = int(min_str) if min_str.isdigit() else 0

            # 处理上午/下午
            if hour <= 12:
                if "下午" in time_str or "晚上" in time_str or "晚间" in time_str:
                    if hour != 12:
                        hour += 12
                elif "中午" in time_str and hour == 12:
                    hour = 12
        else:
            raise ValueError(f"无法解析时间: '{time_str}'")

    target_dt = datetime(target_date.year, target_date.month, target_date.day, hour, minute, second)

    # 如果目标时间已过，且是相对今天的，自动推迟到明天
    if target_dt < now and day_offset == 0:
        # 仅在用户没有明确说"今天"时自动推迟
        pass  # 不自动推迟，让用户自己决定

    return target_dt


def detect_exec_type(target_path: str) -> str:
    """
    检测执行类型：
    - 'executable': 可执行文件 (.exe, .bat, .cmd, .ps1, .msi, .vbs 等)
    - 'script': 脚本文件 (.py, .js, .sh 等)
    - 'cmd': CMD 命令字符串
    """
    path = Path(target_path)

    if path.is_file() and path.exists():
        ext = path.suffix.lower()
        exe_extensions = {".exe", ".bat", ".cmd", ".msi", ".vbs", ".wsf", ".com"}
        script_extensions = {".py", ".js", ".ts", ".sh", ".rb", ".pl", ".ps1"}

        if ext in exe_extensions:
            return "executable"
        elif ext in script_extensions:
            return "script"
        else:
            return "executable"  # 默认尝试直接运行
    else:
        return "cmd"


def run_task(target: str, work_dir: str = None, exec_type: str = None,
             visible: bool = True) -> dict:
    """
    执行任务。

    Args:
        target: 文件路径或 CMD 命令
        work_dir: 工作目录（可选）
        exec_type: 强制指定执行类型 'cmd' / 'executable' / 'script' / 'auto'
        visible: 是否弹出可见的终端窗口（默认 True）

    Returns:
        dict: {success, returncode, stdout, stderr, duration}
    """
    if exec_type is None or exec_type == "auto":
        exec_type = detect_exec_type(target)

    if work_dir and not os.path.isdir(work_dir):
        print(f"[WARNING] 工作目录不存在: {work_dir}，将使用默认目录")

    cwd = work_dir if work_dir and os.path.isdir(work_dir) else None

    start_time = time.time()
    result = {
        "success": False,
        "returncode": None,
        "stdout": "",
        "stderr": "",
        "duration": 0,
        "exec_type": exec_type,
        "target": target,
        "visible": visible,
    }

    is_windows = platform.system() == "Windows"

    try:
        if visible and is_windows:
            # ---- Windows 可见终端模式 ----
            # 打开一个 cmd 窗口执行，同时将输出重定向到临时日志文件以保留记录
            tmp_stdout = tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", prefix="task_stdout_",
                delete=False, encoding="utf-8"
            )
            tmp_stderr = tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", prefix="task_stderr_",
                delete=False, encoding="utf-8"
            )
            tmp_stdout.close()
            tmp_stderr.close()

            # 构建 cmd 命令：在终端显示输出的同时，将 stdout 和 stderr 写入临时文件
            # 2>&1 合并后写入日志，同时 tee 到控制台
            tee_cmd = (
                f'cmd /c "{target}" 2>&1 | tee "{tmp_stdout.name}"'
                f' >"{tmp_stderr.name}" 2>&1'
            )
            # 更可靠的方案：用 cmd /k 打开窗口，同时重定向
            # 实际用 start 打开新窗口，通过临时 bat 脚本实现输出捕获
            bat_content = f"""@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo   Timed Task Runner
echo   Time: {datetime.now().strftime('%%Y-%%m-%%d %%H:%%M:%%S')}
echo   Target: {target}
echo ============================================
echo.

call {target} 2>&1 | tee "{tmp_stdout.name}"

echo.
echo ============================================
echo   Task finished. Return code: %%ERRORLEVEL%%
echo ============================================
timeout /t 10 >nul 2>&1
"""
            tmp_bat = tempfile.NamedTemporaryFile(
                mode="w", suffix=".bat", prefix="task_run_",
                delete=False, encoding="utf-8"
            )
            tmp_bat.write(bat_content)
            tmp_bat.close()

            # CREATE_NEW_CONSOLE = 0x00000010
            CREATE_NEW_CONSOLE = 0x00000010
            process = subprocess.run(
                ["cmd", "/c", tmp_bat.name],
                cwd=cwd,
                creationflags=CREATE_NEW_CONSOLE,
                timeout=3600,
            )

            # 读取重定向的输出
            stdout_text = ""
            stderr_text = ""
            try:
                with open(tmp_stdout.name, "r", encoding="utf-8", errors="replace") as f:
                    stdout_text = f.read()
            except Exception:
                pass
            try:
                with open(tmp_stderr.name, "r", encoding="utf-8", errors="replace") as f:
                    stderr_text = f.read()
            except Exception:
                pass

            # 清理临时文件
            for tmp in [tmp_stdout.name, tmp_stderr.name, tmp_bat.name]:
                try:
                    os.unlink(tmp)
                except Exception:
                    pass

            end_time = time.time()
            result["returncode"] = process.returncode
            result["stdout"] = stdout_text or "(输出显示在终端窗口中，已关闭)"
            result["stderr"] = stderr_text
            result["duration"] = round(end_time - start_time, 2)
            result["success"] = process.returncode == 0

        else:
            # ---- 后台静默模式（非 Windows 或 visible=False）----
            if exec_type == "cmd":
                process = subprocess.run(
                    target,
                    shell=True,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=3600,
                )
            elif exec_type == "executable":
                process = subprocess.run(
                    [target],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=3600,
                )
            elif exec_type == "script":
                ext = Path(target).suffix.lower()
                if ext == ".py":
                    cmd = [sys.executable, target]
                elif ext in (".js", ".ts"):
                    cmd = ["node", target]
                elif ext == ".sh":
                    cmd = ["bash", target]
                elif ext == ".ps1":
                    cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File", target]
                else:
                    cmd = [target]

                process = subprocess.run(
                    cmd,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=3600,
                )
            else:
                result["stderr"] = f"不支持的执行类型: {exec_type}"
                return result

            end_time = time.time()
            result["returncode"] = process.returncode
            result["stdout"] = process.stdout
            result["stderr"] = process.stderr
            result["duration"] = round(end_time - start_time, 2)
            result["success"] = process.returncode == 0

    except subprocess.TimeoutExpired:
        end_time = time.time()
        result["duration"] = round(end_time - start_time, 2)
        result["stderr"] = "任务执行超时（超过1小时）"
    except FileNotFoundError:
        result["stderr"] = f"找不到文件或命令: {target}"
    except Exception as e:
        result["stderr"] = f"执行出错: {str(e)}"

    return result


def countdown_wait(target_time: datetime, verbose: bool = True,
                   allow_expired: bool = False) -> bool:
    """
    倒计时等待到目标时间。

    Args:
        target_time: 目标时间
        verbose: 是否打印进度
        allow_expired: 是否允许已过期的时间立即执行（"现在"/"立即"时为 True）

    Returns:
        bool: True 正常到达目标时间，False 被中断或时间已过
    """
    now = datetime.now()
    if target_time <= now:
        if allow_expired:
            if verbose:
                print("[INFO] 立即执行")
            return True
        else:
            if verbose:
                print(f"[CANCELLED] 目标时间 {target_time.strftime('%Y-%m-%d %H:%M:%S')} 已过（当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')}），任务取消")
            return False

    wait_seconds = (target_time - now).total_seconds()

    if verbose:
        print(f"[INFO] 当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"[INFO] 目标时间: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"[INFO] 需等待: {wait_seconds:.0f} 秒")

    try:
        # 每秒检查一次，避免长时间阻塞
        check_interval = 5 if wait_seconds > 60 else 1
        while datetime.now() < target_time:
            remaining = (target_time - datetime.now()).total_seconds()
            if verbose and int(remaining) % 60 == 0 and remaining > 0:
                print(f"[INFO] 剩余: {remaining:.0f} 秒...")
            time.sleep(min(check_interval, remaining if remaining > 0 else 0))
        return True
    except KeyboardInterrupt:
        print("\n[INFO] 已取消等待")
        return False


def save_log(result: dict, log_dir: str = None) -> str:
    """
    保存执行日志到文件。

    Returns:
        str: 日志文件路径
    """
    if log_dir is None:
        log_dir = os.path.join(os.path.dirname(__file__), "..", "logs")

    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"task_{timestamp}.log")

    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"=== 定时任务执行日志 ===\n")
        f.write(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"执行类型: {result.get('exec_type', 'unknown')}\n")
        f.write(f"目标: {result.get('target', '')}\n")
        f.write(f"状态: {'成功' if result.get('success') else '失败'}\n")
        f.write(f"返回码: {result.get('returncode', 'N/A')}\n")
        f.write(f"耗时: {result.get('duration', 0)} 秒\n")
        f.write(f"\n--- STDOUT ---\n{result.get('stdout', '')}\n")
        f.write(f"\n--- STDERR ---\n{result.get('stderr', '')}\n")

    return log_file


def main():
    parser = argparse.ArgumentParser(
        description="定时任务执行器 - 按指定时间执行命令或程序",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 30秒后执行（自动弹出终端窗口）
  python scheduler.py --time "30秒后" --target "python D:/script.py"

  # 今天下午3点执行 CMD 命令（弹出终端窗口）
  python scheduler.py --time "今天下午3点" --target "dir C:\\" --type cmd

  # 明天9点运行 exe（exe 自带窗口，不额外弹终端）
  python scheduler.py --time "明天9点" --target "D:/app/test.exe" --type executable

  # 1小时后执行，指定工作目录
  python scheduler.py --time "1小时后" --target "npm start" --workdir "D:/project"

  # 强制不弹窗（后台静默执行）
  python scheduler.py --time "30秒后" --target "echo hello" --visible no

  # 立即执行
  python scheduler.py --time "现在" --target "echo hello"
"""
    )

    parser.add_argument(
        "--time", "-t",
        required=True,
        help="执行时间（支持自然语言：'30秒后'、'今天下午3点'、'明天9点'、'现在'）"
    )
    parser.add_argument(
        "--target", "-T",
        required=True,
        help="要执行的文件路径或 CMD 命令"
    )
    parser.add_argument(
        "--type", "-e",
        choices=["auto", "cmd", "executable", "script"],
        default="auto",
        help="执行方式（auto=自动检测）"
    )
    parser.add_argument(
        "--workdir", "-w",
        default=None,
        help="工作目录"
    )
    parser.add_argument(
        "--log-dir", "-l",
        default=None,
        help="日志保存目录（默认: scripts/../logs/）"
    )
    parser.add_argument(
        "--json-output", "-j",
        action="store_true",
        help="以 JSON 格式输出结果（供程序解析）"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅解析时间，不实际执行"
    )
    parser.add_argument(
        "--visible", "-v",
        choices=["yes", "no", "auto"],
        default="auto",
        help="是否弹出终端窗口（yes=弹出 / no=后台 / auto=终端命令自动弹出）"
    )

    args = parser.parse_args()

    # 解析时间
    is_immediate = args.time.strip().lower() in ("现在", "立即", "马上", "now")
    try:
        target_time = parse_natural_time(args.time)
        print(f"[解析] '{args.time}' => {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
    except ValueError as e:
        print(f"[ERROR] 时间解析失败: {e}")
        sys.exit(2)

    if args.dry_run:
        print("[DRY RUN] 仅预览，不执行")
        sys.exit(0)

    # 校验：时间是否已过（"现在"/"立即" 除外）
    if not is_immediate and target_time <= datetime.now():
        print(f"[CANCELLED] 目标时间 {target_time.strftime('%Y-%m-%d %H:%M:%S')} 已过，任务取消")
        sys.exit(3)

    # 校验：目标文件是否存在（仅文件路径类型，cmd 命令跳过）
    detected_type = detect_exec_type(args.target) if args.type == "auto" else args.type
    if detected_type in ("executable", "script") and not os.path.isfile(args.target):
        print(f"[ERROR] 目标文件不存在: {args.target}")
        sys.exit(4)

    # 倒计时等待
    if not countdown_wait(target_time, allow_expired=is_immediate):
        sys.exit(3)

    # 执行任务
    # visible 逻辑：auto 模式下，cmd 和 script 类型弹窗，executable 不弹（exe 自带窗口）
    visible = True
    if args.visible == "no":
        visible = False
    elif args.visible == "auto":
        # exe 等通常自带 GUI，不需要 cmd 窗口；cmd/script 需要终端
        visible = detected_type in ("cmd", "script")

    print(f"\n[执行] 开始运行: {args.target} (终端窗口: {'是' if visible else '否'})")
    result = run_task(args.target, args.workdir, args.type, visible=visible)

    # 输出结果
    if args.json_output:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "SUCCESS" if result["success"] else "FAILED"
        print(f"\n[{status}] 返回码: {result['returncode']}")
        print(f"[耗时] {result['duration']} 秒")
        if result["stdout"]:
            print(f"\n--- 输出 ---\n{result['stdout']}")
        if result["stderr"]:
            print(f"\n--- 错误 ---\n{result['stderr']}")

    # 保存日志
    log_file = save_log(result, args.log_dir)
    print(f"\n[日志] 已保存到: {log_file}")

    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
