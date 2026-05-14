#!/usr/bin/env python3
"""
extract_translatable.py - 从 Markdown 文件中提取可翻译文本段落

功能：
  扫描 Markdown 文件，输出哪些行/段落是纯自然语言文本（需翻译），
  哪些是需要保留原样的技术内容（代码块、URL、HTML 标签、锚点等）。
  用于辅助人工或 AI 翻译时快速定位需要翻译的部分。

用法：
  python extract_translatable.py <markdown_file>
  python extract_translatable.py <markdown_file> --only-text   # 仅输出需翻译行
"""

import sys
import re


# 判断某行是否应该保留原样（不翻译）
def is_preserve(line: str) -> bool:
    stripped = line.strip()
    # 空行
    if not stripped:
        return True
    # 代码块标记
    if stripped.startswith("```"):
        return True
    # HTML 标签行（纯标签）
    if re.match(r'^\s*<[^>]+>\s*$', stripped):
        return True
    # 纯 URL 行
    if re.match(r'^\s*https?://', stripped):
        return True
    # YAML frontmatter 分隔符
    if stripped == "---":
        return True
    # 徽章图片（纯 img 标签或 markdown 图片）
    if re.match(r'^\s*!\[.*?\]\(.*?\)\s*$', stripped):
        return True
    # 纯链接行（无描述文字）
    if re.match(r'^\s*\[.*?\]\(.*?\)\s*$', stripped):
        return True
    return False


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    filepath = sys.argv[1]
    only_text = "--only-text" in sys.argv

    in_code_block = False
    results = []

    with open(filepath, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            raw = line.rstrip("\n")
            stripped = raw.strip()

            # 切换代码块状态
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                tag = "PRESERVE"
            elif in_code_block:
                tag = "PRESERVE"
            elif is_preserve(stripped):
                tag = "PRESERVE"
            else:
                tag = "TRANSLATE"

            results.append((i, tag, raw))

    for lineno, tag, text in results:
        if only_text and tag != "TRANSLATE":
            continue
        marker = ">" if tag == "TRANSLATE" else " "
        print(f"{marker} {lineno:4d} [{tag}] {text}")


if __name__ == "__main__":
    main()
