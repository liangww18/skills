#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task Log Viewer - 任务日志查看器
查看、搜索和管理定时任务的执行日志。
"""

import argparse
import os
import sys
import json
from datetime import datetime
from pathlib import Path


DEFAULT_LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")


def list_logs(log_dir: str = DEFAULT_LOG_DIR, limit: int = 10, status: str = None) -> list:
    """
    列出日志文件，按时间倒序排列。

    Args:
        log_dir: 日志目录
        limit: 返回数量限制
        status: 过滤状态 ('success' / 'failed' / None=全部)
    """
    if not os.path.isdir(log_dir):
        return []

    logs = []
    for f in sorted(os.listdir(log_dir), reverse=True):
        if not f.endswith(".log"):
            continue
        filepath = os.path.join(log_dir, f)
        info = {
            "file": f,
            "path": filepath,
            "size": os.path.getsize(filepath),
            "modified": datetime.fromtimestamp(os.path.getmtime(filepath)).strftime("%Y-%m-%d %H:%M:%S"),
        }
        # 尝试解析日志元信息
        try:
            with open(filepath, "r", encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("状态:"):
                        info["status"] = "success" if "成功" in line else "failed"
                    elif line.startswith("目标:"):
                        info["target"] = line.split(":", 1)[1].strip()
                    elif line.startswith("耗时:"):
                        info["duration"] = line.split(":", 1)[1].strip()
                    elif line.startswith("执行时间:"):
                        info["executed_at"] = line.split(":", 1)[1].strip()
        except Exception:
            pass

        # 状态过滤
        if status and info.get("status") != status:
            continue

        logs.append(info)
        if len(logs) >= limit:
            break

    return logs


def read_log(log_file: str) -> str:
    """读取日志文件内容。"""
    if not os.path.isfile(log_file):
        return f"日志文件不存在: {log_file}"

    with open(log_file, "r", encoding="utf-8") as f:
        return f.read()


def delete_logs(log_dir: str = DEFAULT_LOG_DIR, before_date: str = None, keep: int = None) -> int:
    """
    清理旧日志。

    Args:
        log_dir: 日志目录
        before_date: 删除此日期之前的日志 (YYYY-MM-DD)
        keep: 保留最近N条

    Returns:
        int: 删除的文件数
    """
    if not os.path.isdir(log_dir):
        return 0

    deleted = 0
    log_files = sorted(
        [os.path.join(log_dir, f) for f in os.listdir(log_dir) if f.endswith(".log")],
        reverse=True
    )

    if keep is not None:
        to_delete = log_files[keep:]
        for f in to_delete:
            os.remove(f)
            deleted += 1
    elif before_date:
        cutoff = datetime.strptime(before_date, "%Y-%m-%d")
        for f in log_files:
            mtime = datetime.fromtimestamp(os.path.getmtime(f))
            if mtime < cutoff:
                os.remove(f)
                deleted += 1

    return deleted


def main():
    parser = argparse.ArgumentParser(description="定时任务日志管理器")
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # list 命令
    list_parser = subparsers.add_parser("list", help="列出日志")
    list_parser.add_argument("--limit", "-n", type=int, default=10, help="显示数量")
    list_parser.add_argument("--status", "-s", choices=["success", "failed"], help="按状态过滤")
    list_parser.add_argument("--dir", "-d", default=DEFAULT_LOG_DIR, help="日志目录")
    list_parser.add_argument("--json", "-j", action="store_true", help="JSON 输出")

    # read 命令
    read_parser = subparsers.add_parser("read", help="查看日志详情")
    read_parser.add_argument("file", help="日志文件名或路径")

    # clean 命令
    clean_parser = subparsers.add_parser("clean", help="清理旧日志")
    clean_parser.add_argument("--keep", "-k", type=int, help="保留最近N条")
    clean_parser.add_argument("--before", "-b", help="删除此日期之前的日志 (YYYY-MM-DD)")
    clean_parser.add_argument("--dir", "-d", default=DEFAULT_LOG_DIR, help="日志目录")

    args = parser.parse_args()

    if args.command == "list":
        logs = list_logs(args.dir, args.limit, args.status)
        if args.json:
            print(json.dumps(logs, ensure_ascii=False, indent=2))
        else:
            if not logs:
                print("暂无日志记录")
            for i, log in enumerate(logs, 1):
                status_icon = "[OK]" if log.get("status") == "success" else "[FAIL]"
                target = log.get("target", "N/A")
                if len(target) > 50:
                    target = target[:47] + "..."
                print(f"  {i}. {status_icon} {log['file']}  |  {target}  |  {log.get('duration', 'N/A')}")

    elif args.command == "read":
        # 如果传入的是文件名，在默认目录中查找
        if os.path.isfile(args.file):
            log_path = args.file
        else:
            log_path = os.path.join(DEFAULT_LOG_DIR, args.file)
        print(read_log(log_path))

    elif args.command == "clean":
        deleted = delete_logs(args.dir, args.before, args.keep)
        print(f"已清理 {deleted} 个日志文件")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
