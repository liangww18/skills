#!/usr/bin/env python3
"""
批量安装技能（通用版 - 跨平台）

用法:
    python batch-install-skills.py --source <源文件夹> --target <目标目录>
    python batch-install-skills.py --source <源文件夹> --target <目标目录> --force

参数:
    --source    : 必需。源文件夹路径，包含多个技能子目录
    --target    : 必需。目标技能安装目录
    --force     : 可选。强制覆盖已存在的技能目录
"""

import argparse
import os
import shutil
import sys


def main():
    parser = argparse.ArgumentParser(description="批量安装技能（通用版）")
    parser.add_argument("--source", required=True, help="源文件夹路径，包含多个技能子目录")
    parser.add_argument("--target", required=True, help="目标技能安装目录")
    parser.add_argument("--force", action="store_true", help="强制覆盖已存在的技能目录")
    args = parser.parse_args()

    source_dir = os.path.abspath(args.source)
    target_dir = os.path.abspath(args.target)

    installed = []
    skipped = []
    ignored = []
    errors = []

    print("\n===== 批量安装技能 =====")
    print(f"源目录: {source_dir}")
    print(f"目标目录: {target_dir}")
    if args.force:
        print("模式: 强制覆盖")
    print()

    # 验证源目录
    if not os.path.isdir(source_dir):
        print(f"[错误] 源目录不存在: {source_dir}", file=sys.stderr)
        sys.exit(1)

    # 确保目标目录存在
    os.makedirs(target_dir, exist_ok=True)

    # 遍历每个子目录
    for entry in os.scandir(source_dir):
        if not entry.is_dir():
            continue

        skill_dir = entry.path
        skill_name = entry.name
        skill_md = os.path.join(skill_dir, "SKILL.md")

        if not os.path.isfile(skill_md):
            print(f"[忽略] {skill_name} - 无 SKILL.md")
            ignored.append(skill_name)
            continue

        target_path = os.path.join(target_dir, skill_name)

        if os.path.exists(target_path) and not args.force:
            print(f"[跳过] {skill_name} - 目标目录已存在")
            skipped.append(skill_name)
            continue

        try:
            if os.path.exists(target_path):
                shutil.rmtree(target_path)
            shutil.copytree(skill_dir, target_path, symlinks=True)
            print(f"[安装] {skill_name}")
            installed.append(skill_name)
        except Exception as e:
            print(f"[错误] {skill_name} - {e}")
            errors.append(f"{skill_name} ({e})")

    print()
    print("===== 安装完成 =====")
    colors = {
        "green": "\033[92m",
        "yellow": "\033[93m",
        "red": "\033[91m",
        "cyan": "\033[96m",
        "reset": "\033[0m",
    }

    # 仅在终端支持颜色时使用
    if not sys.stdout.isatty():
        colors = {k: "" for k in colors}
        colors["reset"] = ""

    print(f"{colors['green']}成功安装: {len(installed)} 个{colors['reset']}")
    if skipped:
        print(f"{colors['yellow']}已跳过: {len(skipped)} 个{colors['reset']}")
    if ignored:
        print(f"忽略(无SKILL.md): {len(ignored)} 个")
    if errors:
        print(f"{colors['red']}失败: {len(errors)} 个{colors['reset']}")

    if installed:
        print(f"\n{colors['cyan']}安装的技能:{colors['reset']}")
        for name in installed:
            print(f"  - {name}")

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
