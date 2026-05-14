#!/usr/bin/env python3
"""
translate_md.py - Markdown 文件中文翻译辅助脚本

功能：
  1. 将原始 Markdown 文件备份为 <原文件名>.bak
  2. 将翻译好的中文内容写入原文件（保持原文件名不变）
  3. 也可单独执行备份操作

用法：
  # 备份原文件
  python translate_md.py backup <markdown_file>

  # 将翻译内容写入原文件（先备份，再写入）
  python translate_md.py write <markdown_file> <translated_file>

  # 仅查看文件信息（用于确认路径正确）
  python translate_md.py info <markdown_file>
"""

import sys
import shutil
import os


def backup(src: str) -> str:
    """备份原文件为 <src>.bak，返回备份路径。若 .bak 已存在则跳过。"""
    bak = src + ".bak"
    if os.path.exists(bak):
        print(f"[SKIP] 备份已存在: {bak}")
    else:
        shutil.copy2(src, bak)
        print(f"[OK] 备份成功: {bak}  ({os.path.getsize(bak)} 字节)")
    return bak


def write_translation(src: str, translated: str):
    """先备份原文件，再将 translated 的内容覆盖写入 src。"""
    backup(src)
    shutil.copy2(translated, src)
    print(f"[OK] 翻译文件已写入: {src}  ({os.path.getsize(src)} 字节)")


def info(src: str):
    """输出文件基本信息。"""
    if not os.path.exists(src):
        print(f"[ERROR] 文件不存在: {src}")
        sys.exit(1)
    bak = src + ".bak"
    print(f"原文件 : {src}  ({os.path.getsize(src)} 字节)")
    if os.path.exists(bak):
        print(f"备份   : {bak}  ({os.path.getsize(bak)} 字节)")
    else:
        print(f"备份   : 尚未创建")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]
    src = sys.argv[2]

    if cmd == "backup":
        if not os.path.exists(src):
            print(f"[ERROR] 文件不存在: {src}")
            sys.exit(1)
        backup(src)

    elif cmd == "write":
        if len(sys.argv) < 4:
            print("[ERROR] write 命令需要提供翻译文件路径")
            print("用法: python translate_md.py write <原文件> <翻译文件>")
            sys.exit(1)
        translated = sys.argv[3]
        if not os.path.exists(src):
            print(f"[ERROR] 原文件不存在: {src}")
            sys.exit(1)
        if not os.path.exists(translated):
            print(f"[ERROR] 翻译文件不存在: {translated}")
            sys.exit(1)
        write_translation(src, translated)

    elif cmd == "info":
        info(src)

    else:
        print(f"[ERROR] 未知命令: {cmd}")
        print("支持的命令: backup | write | info")
        sys.exit(1)


if __name__ == "__main__":
    main()
