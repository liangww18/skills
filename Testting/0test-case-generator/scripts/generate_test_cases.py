# -*- coding: utf-8 -*-
"""
测试用例生成脚本 - 个人主页
将 TEST_CASES 列表替换为实际的测试用例数据后运行
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

# ==================== 配置 ====================

# 颜色定义
COLORS = {
    'header': PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid'),
    'zx': PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid'),  # 绿色-正向
    'nx': PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid'),  # 黄色-逆向
    'yc': PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid'),  # 红色-异常
    'bf': PatternFill(start_color='DDEBF7', end_color='DDEBF7', fill_type='solid'),  # 蓝色-并发
    'default': PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid'),
}

FONT_COLORS = {
    'header': Font(color='FFFFFF', bold=True),
    'zx': Font(color='000000'),
    'nx': Font(color='000000'),
    'yc': Font(color='FFFFFF'),
    'bf': Font(color='000000'),
    'default': Font(color='000000')
}

# ==================== 测试用例数据模板 ====================
# 请在此列表中添加测试用例，格式如下：
# {
#     "module": "模块名称",
#     "title": "用例标题",
#     "scene_type": "正向场景|逆向场景|异常场景|并发场景",
#     "precondition": "前置条件",
#     "steps": "1. 步骤一\n2. 步骤二",
#     "test_data": "测试数据",
#     "expected": "预期结果",
#     "priority": "P0|P1|P2|P3",
#     "notes": "备注"
# }

TEST_CASES = [
    # 示例：
    # {"module": "示例模块", "title": "示例用例", "scene_type": "正向场景",
    #  "precondition": "用户已登录", "steps": "1. 执行操作", "test_data": "N/A",
    #  "expected": "操作成功", "priority": "P0", "notes": ""},
]


def generate_test_cases_excel(test_cases, output_path=None):
    """
    生成测试用例Excel文件

    Args:
        test_cases: 测试用例列表
        output_path: 输出文件路径，默认保存在当前目录
    """
    if not test_cases:
        print("错误: 测试用例列表为空")
        return None

    wb = openpyxl.Workbook()

    # ============ Sheet 1: 测试用例 ============
    ws = wb.active
    ws.title = "测试用例"

    # 定义列
    columns = ["用例编号", "模块/功能", "用例标题", "场景类型", "前置条件",
               "测试步骤", "测试数据", "预期结果", "优先级", "备注"]

    # 写入表头
    for col, header in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = COLORS['header']
        cell.font = FONT_COLORS['header']
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    # 场景类型前缀映射
    scene_prefixes = {
        "正向场景": "ZX",
        "逆向场景": "NX",
        "异常场景": "YC",
        "并发场景": "BF"
    }

    # 颜色映射
    color_map = {
        "正向场景": "zx",
        "逆向场景": "nx",
        "异常场景": "yc",
        "并发场景": "bf"
    }

    # 按场景类型分组计数
    scene_counts = {"正向场景": 0, "逆向场景": 0, "异常场景": 0, "并发场景": 0}

    # 写入测试用例数据
    for idx, case in enumerate(test_cases, 1):
        scene_type = case.get("scene_type", "正向场景")
        scene_counts[scene_type] += 1
        prefix = scene_prefixes.get(scene_type, "ZX")

        row = idx + 1

        # 用例编号
        ws.cell(row=row, column=1, value=f"{prefix}-{scene_counts[scene_type]:03d}")
        # 模块/功能
        ws.cell(row=row, column=2, value=case.get("module", ""))
        # 用例标题
        ws.cell(row=row, column=3, value=case.get("title", ""))
        # 场景类型
        ws.cell(row=row, column=4, value=scene_type)
        # 前置条件
        ws.cell(row=row, column=5, value=case.get("precondition", ""))
        # 测试步骤
        ws.cell(row=row, column=6, value=case.get("steps", ""))
        # 测试数据
        ws.cell(row=row, column=7, value=case.get("test_data", "N/A"))
        # 预期结果
        ws.cell(row=row, column=8, value=case.get("expected", ""))
        # 优先级
        ws.cell(row=row, column=9, value=case.get("priority", "P2"))
        # 备注
        ws.cell(row=row, column=10, value=case.get("notes", ""))

        # 设置行颜色
        color_key = color_map.get(scene_type, "default")
        for col in range(1, 11):
            cell = ws.cell(row=row, column=col)
            cell.fill = COLORS.get(color_key, COLORS['default'])
            cell.font = FONT_COLORS.get(color_key, FONT_COLORS['default'])
            cell.alignment = Alignment(vertical='center', wrap_text=True)

    # 设置列宽
    col_widths = [12, 35, 25, 10, 25, 30, 25, 35, 8, 20]
    for i, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # 冻结首行
    ws.freeze_panes = 'A2'

    # 开启自动筛选
    ws.auto_filter.ref = f"A1:J{len(test_cases) + 1}"

    # ============ Sheet 2: 统计汇总 ============
    ws2 = wb.create_sheet("统计汇总")

    # 表头
    ws2.cell(row=1, column=1, value="场景类型")
    ws2.cell(row=1, column=2, value="用例数量")
    ws2.cell(row=1, column=3, value="占比")
    ws2.cell(row=1, column=4, value="P0数量")
    ws2.cell(row=1, column=5, value="P1数量")
    ws2.cell(row=1, column=6, value="P2数量")
    ws2.cell(row=1, column=7, value="P3数量")

    for col in range(1, 8):
        cell = ws2.cell(row=1, column=col)
        cell.fill = COLORS['header']
        cell.font = FONT_COLORS['header']
        cell.alignment = Alignment(horizontal='center', vertical='center')

    # 统计各场景数据
    scene_data = [
        ("正向场景", scene_counts["正向场景"]),
        ("逆向场景", scene_counts["逆向场景"]),
        ("异常场景", scene_counts["异常场景"]),
        ("并发场景", scene_counts["并发场景"]),
    ]

    total = len(test_cases)

    for i, (scene_name, count) in enumerate(scene_data, 2):
        ws2.cell(row=i, column=1, value=scene_name)
        ws2.cell(row=i, column=2, value=count)
        ws2.cell(row=i, column=3, value=f"{count/total*100:.1f}%" if total > 0 else "0%")

        # 统计优先级
        p0 = sum(1 for c in test_cases if c.get("scene_type") == scene_name and c.get("priority") == "P0")
        p1 = sum(1 for c in test_cases if c.get("scene_type") == scene_name and c.get("priority") == "P1")
        p2 = sum(1 for c in test_cases if c.get("scene_type") == scene_name and c.get("priority") == "P2")
        p3 = sum(1 for c in test_cases if c.get("scene_type") == scene_name and c.get("priority") == "P3")

        ws2.cell(row=i, column=4, value=p0)
        ws2.cell(row=i, column=5, value=p1)
        ws2.cell(row=i, column=6, value=p2)
        ws2.cell(row=i, column=7, value=p3)

    # 总计行
    ws2.cell(row=6, column=1, value="总计")
    ws2.cell(row=6, column=2, value=total)
    ws2.cell(row=6, column=3, value="100%")

    total_p0 = sum(1 for c in test_cases if c.get("priority") == "P0")
    total_p1 = sum(1 for c in test_cases if c.get("priority") == "P1")
    total_p2 = sum(1 for c in test_cases if c.get("priority") == "P2")
    total_p3 = sum(1 for c in test_cases if c.get("priority") == "P3")

    ws2.cell(row=6, column=4, value=total_p0)
    ws2.cell(row=6, column=5, value=total_p1)
    ws2.cell(row=6, column=6, value=total_p2)
    ws2.cell(row=6, column=7, value=total_p3)

    # 设置统计表列宽
    for i, width in enumerate([15, 12, 10, 10, 10, 10, 10], 1):
        ws2.column_dimensions[get_column_letter(i)].width = width

    # ============ Sheet 3: 场景说明 ============
    ws3 = wb.create_sheet("场景说明")

    scene_descriptions = [
        ("正向场景", "ZX", COLORS['zx'], FONT_COLORS['zx'],
         "验证系统在正常输入、正常流程下的行为是否符合预期。覆盖核心业务流程的主干路径，使用典型、有效的输入数据，验证关键输出和状态变更。"),
        ("逆向场景", "NX", COLORS['nx'], FONT_COLORS['nx'],
         "验证系统在边界值、无效输入、错误操作下的处理是否合理。包括边界值分析、等价类划分、必填项为空、类型错误、格式不符等场景。"),
        ("异常场景", "YC", COLORS['yc'], FONT_COLORS['yc'],
         "验证系统在外部故障、依赖服务异常、攻击、数据损坏等异常状态下的健壮性。包括网络中断、服务超时、恶意输入、SQL注入、XSS等。"),
        ("异常场景", "BF", COLORS['bf'], FONT_COLORS['bf'],
         "验证系统在多用户/高并发访问下的稳定性、性能和数据一致性。包括共享资源竞争、幂等性验证、分布式锁有效性、缓存穿透等场景。"),
    ]

    # 表头
    ws3.cell(row=1, column=1, value="场景类型")
    ws3.cell(row=1, column=2, value="前缀")
    ws3.cell(row=1, column=3, value="颜色")
    ws3.cell(row=1, column=4, value="说明")

    for col in range(1, 5):
        cell = ws3.cell(row=1, column=col)
        cell.fill = COLORS['header']
        cell.font = FONT_COLORS['header']
        cell.alignment = Alignment(horizontal='center', vertical='center')

    for i, (name, prefix, fill, font, desc) in enumerate(scene_descriptions, 2):
        ws3.cell(row=i, column=1, value=name)
        ws3.cell(row=i, column=2, value=prefix)
        ws3.cell(row=i, column=3, value="■")
        ws3.cell(row=i, column=4, value=desc)

        for col in range(1, 5):
            cell = ws3.cell(row=i, column=col)
            cell.fill = fill
            cell.font = font
            cell.alignment = Alignment(vertical='center', wrap_text=True)

    # 设置列宽
    ws3.column_dimensions['A'].width = 12
    ws3.column_dimensions['B'].width = 8
    ws3.column_dimensions['C'].width = 8
    ws3.column_dimensions['D'].width = 80

    # 保存文件
    if output_path is None:
        output_path = f"testcases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    wb.save(output_path)

    return {
        "path": output_path,
        "total": total,
        "scene_counts": scene_counts,
        "priority_counts": {"P0": total_p0, "P1": total_p1, "P2": total_p2, "P3": total_p3}
    }


def main():
    """主函数 - 示例运行"""
    print("=" * 50)
    print("测试用例生成脚本")
    print("=" * 50)
    print()

    if not TEST_CASES:
        print("提示: 请在脚本中设置 TEST_CASES 列表")
        print()
        print("使用示例:")
        print("  from generate_test_cases import generate_test_cases_excel, TEST_CASES")
        print()
        print("  # 添加用例")
        print("  TEST_CASES.append({...})")
        print()
        print("  # 生成Excel")
        print("  result = generate_test_cases_excel(TEST_CASES, 'output.xlsx')")
        return

    output_path = input("请输入输出文件路径 (直接回车使用默认路径): ").strip()
    if not output_path:
        output_path = None

    result = generate_test_cases_excel(TEST_CASES, output_path)

    if result:
        print()
        print("=" * 50)
        print("生成完成!")
        print(f"文件路径: {result['path']}")
        print(f"总用例数: {result['total']}")
        print(f"正向场景: {result['scene_counts']['正向场景']}条")
        print(f"逆向场景: {result['scene_counts']['逆向场景']}条")
        print(f"异常场景: {result['scene_counts']['异常场景']}条")
        print(f"并发场景: {result['scene_counts']['并发场景']}条")
        print(f"P0: {result['priority_counts']['P0']} | P1: {result['priority_counts']['P1']} | P2: {result['priority_counts']['P2']} | P3: {result['priority_counts']['P3']}")
        print("=" * 50)


if __name__ == "__main__":
    main()
