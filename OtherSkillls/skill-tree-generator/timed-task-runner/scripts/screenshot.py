#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Screen Capture - 窗口/屏幕截图工具
用于在任务执行后捕获屏幕截图作为执行反馈。
"""

import argparse
import os
import sys
import subprocess
import platform
from datetime import datetime
from pathlib import Path


DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screenshots")


def capture_screen(output_dir: str = DEFAULT_OUTPUT_DIR, filename: str = None) -> str:
    """
    截取全屏截图。

    Args:
        output_dir: 输出目录
        filename: 自定义文件名（不含扩展名）

    Returns:
        str: 截图文件路径，失败返回空字符串
    """
    os.makedirs(output_dir, exist_ok=True)
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screen_{timestamp}"

    ext = ".png"
    filepath = os.path.join(output_dir, filename + ext)

    try:
        if platform.system() == "Windows":
            # 使用 PowerShell 截图（无需额外依赖）
            ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap($screen.Width, $screen.Height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
$bitmap.Save("{filepath}")
$graphics.Dispose()
$bitmap.Dispose()
'''
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode != 0:
                print(f"[ERROR] 截图失败: {result.stderr}")
                return ""
        elif platform.system() == "Darwin":
            # macOS
            result = subprocess.run(
                ["screencapture", "-x", filepath],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode != 0:
                print(f"[ERROR] 截图失败: {result.stderr}")
                return ""
        else:
            # Linux - 尝试使用 import (ImageMagick) 或 scrot
            for cmd in [["import", "-window", "root", filepath],
                        ["scrot", filepath],
                        ["gnome-screenshot", "-f", filepath]]:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    if result.returncode == 0:
                        break
                except FileNotFoundError:
                    continue
            else:
                print("[ERROR] 未找到可用的截图工具（需要 ImageMagick、scrot 或 gnome-screenshot）")
                return ""

        if os.path.isfile(filepath):
            size_kb = os.path.getsize(filepath) / 1024
            print(f"[截图] 已保存: {filepath} ({size_kb:.1f} KB)")
            return filepath
        else:
            print("[ERROR] 截图文件未生成")
            return ""

    except subprocess.TimeoutExpired:
        print("[ERROR] 截图超时")
        return ""
    except Exception as e:
        print(f"[ERROR] 截图异常: {e}")
        return ""


def capture_window(title_keyword: str, output_dir: str = DEFAULT_OUTPUT_DIR, filename: str = None) -> str:
    """
    截取指定窗口的截图（仅 Windows）。

    Args:
        title_keyword: 窗口标题关键字
        output_dir: 输出目录
        filename: 自定义文件名

    Returns:
        str: 截图文件路径
    """
    if platform.system() != "Windows":
        print("[ERROR] 窗口截图仅支持 Windows")
        return ""

    os.makedirs(output_dir, exist_ok=True)
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"window_{timestamp}"

    filepath = os.path.join(output_dir, filename + ".png")

    try:
        ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$targetWindow = $null
foreach ($w in [System.Diagnostics.Process]::GetProcesses()) {
    if ($w.MainWindowTitle -like "*{title_keyword}*") {{
        $targetWindow = $w
        break
    }}
}}

if ($targetWindow) {{
    $hwnd = $targetWindow.MainWindowHandle
    $rect = New-Object System.Drawing.Rectangle
    [System.Drawing.Rectangle]::FromHandle($hwnd).CopyTo($rect) 2>$null
    # 使用 Win32 API 获取窗口位置
    Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32 {{
    [DllImport("user32.dll")]
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT {{ public int Left, Top, Right, Bottom; }}
}}
"@
    $winRect = New-Object Win32+RECT
    [Win32]::GetWindowRect($hwnd, [ref]$winRect)
    $width = $winRect.Right - $winRect.Left
    $height = $winRect.Bottom - $winRect.Top
    $bitmap = New-Object System.Drawing.Bitmap($width, $height)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.CopyFromScreen($winRect.Left, $winRect.Top, 0, 0, (New-Object System.Drawing.Size($width, $height)))
    $bitmap.Save("{filepath}")
    $graphics.Dispose()
    $bitmap.Dispose()
    Write-Output "OK"
}} else {{
    Write-Output "NOT_FOUND"
}}
'''
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True, text=True, timeout=30
        )
        if "NOT_FOUND" in result.stdout:
            print(f"[ERROR] 未找到标题包含 '{title_keyword}' 的窗口")
            return ""
        elif result.returncode == 0 and "OK" in result.stdout:
            size_kb = os.path.getsize(filepath) / 1024
            print(f"[截图] 窗口截图已保存: {filepath} ({size_kb:.1f} KB)")
            return filepath
        else:
            print(f"[ERROR] 窗口截图失败: {result.stderr}")
            return ""

    except Exception as e:
        print(f"[ERROR] 窗口截图异常: {e}")
        return ""


def list_screenshots(output_dir: str = DEFAULT_OUTPUT_DIR) -> list:
    """列出所有截图文件。"""
    if not os.path.isdir(output_dir):
        return []
    files = sorted(
        [f for f in os.listdir(output_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))],
        reverse=True
    )
    return files


def main():
    parser = argparse.ArgumentParser(description="屏幕截图工具")
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # screen 命令
    screen_p = subparsers.add_parser("screen", help="全屏截图")
    screen_p.add_argument("--dir", "-d", default=DEFAULT_OUTPUT_DIR, help="输出目录")
    screen_p.add_argument("--name", "-n", default=None, help="文件名（不含扩展名）")

    # window 命令
    window_p = subparsers.add_parser("window", help="窗口截图（仅Windows）")
    window_p.add_argument("keyword", help="窗口标题关键字")
    window_p.add_argument("--dir", "-d", default=DEFAULT_OUTPUT_DIR, help="输出目录")
    window_p.add_argument("--name", "-n", default=None, help="文件名（不含扩展名）")

    # list 命令
    list_p = subparsers.add_parser("list", help="列出截图")
    list_p.add_argument("--dir", "-d", default=DEFAULT_OUTPUT_DIR, help="截图目录")

    args = parser.parse_args()

    if args.command == "screen":
        path = capture_screen(args.dir, args.name)
        if path:
            print(f"文件路径: {os.path.abspath(path)}")
    elif args.command == "window":
        path = capture_window(args.keyword, args.dir, args.name)
        if path:
            print(f"文件路径: {os.path.abspath(path)}")
    elif args.command == "list":
        files = list_screenshots(args.dir)
        if not files:
            print("暂无截图")
        for f in files:
            fp = os.path.join(args.dir, f)
            size_kb = os.path.getsize(fp) / 1024
            print(f"  {f}  ({size_kb:.1f} KB)")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
