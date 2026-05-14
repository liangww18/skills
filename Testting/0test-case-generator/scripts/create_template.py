# -*- coding: utf-8 -*-
"""
创建空白测试用例模板
用于重新生成标准格式的 Excel 模板文件
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def create_template(output_path="test_case_template.xlsx"):
    """
    创建空白测试用例模板

    Args:
        output_path: 输出文件路径
    """
    wb = openpyxl.Workbook()

    # ============ Sheet 1: 测试用例 ============
    ws = wb.active
    ws.title = "测试用例"

    # 颜色定义
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)

    # 示例行颜色
    example_fills = {
        'zx': PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid'),
        'nx': PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid'),
        'yc': PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid'),
        'bf': PatternFill(start_color='DDEBF7', end_color='DDEBF7', fill_type='solid'),
    }

    example_fonts = {
        'zx': Font(color='000000'),
        'nx': Font(color='000000'),
        'yc': Font(color='FFFFFF'),
        'bf': Font(color='000000'),
    }

    # 定义列
    columns = ["用例编号", "模块/功能", "用例标题", "场景类型", "前置条件",
               "测试步骤", "测试数据", "预期结果", "优先级", "备注"]

    # 写入表头
    for col, header in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    # 示例数据
    examples = [
        ["ZX-001", "示例模块/子模块", "正向场景示例", "正向场景",
         "用户已登录系统",
         "1. 进入功能页面\n2. 执行正常操作\n3. 验证结果",
         "输入数据示例",
         "操作成功，响应时间<2s",
         "P0", "需Mock接口"],
        ["NX-001", "示例模块/子模块", "逆向场景示例", "逆向场景",
         "用户已登录系统",
         "1. 输入非法数据\n2. 点击提交按钮",
         "空字符串 / 超长字符 / 特殊符号",
         "提示输入错误，不提交",
         "P1", "边界值测试"],
        ["YC-001", "示例模块/子模块", "异常场景示例", "异常场景",
         "网络连接不稳定",
         "1. 提交数据\n2. 模拟网络中断",
         "网络超时",
         "显示友好错误提示，可重试",
         "P1", "容错性测试"],
        ["BF-001", "示例模块/子模块", "并发场景示例", "并发场景",
         "系统正常运行",
         "1. 10个用户同时提交\n2. 观察结果",
         "并发数: 10",
         "无数据冲突，响应正常",
         "P1", "并发安全性"],
    ]

    # 写入示例行
    for row_idx, example in enumerate(examples, 2):
        scene_type = example[3]
        color_key = scene_type.replace("场景", "").lower()
        fill = example_fills.get(color_key, example_fills['zx'])
        font = example_fonts.get(color_key, Font(color='000000'))

        for col_idx, value in enumerate(example, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = fill
            cell.font = font
            cell.alignment = Alignment(vertical='center', wrap_text=True)

    # 设置列宽
    col_widths = [12, 35, 25, 10, 25, 30, 25, 35, 8, 20]
    for i, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # 设置行高
    for row in range(2, 6):
        ws.row_dimensions[row].height = 60

    # 冻结首行
    ws.freeze_panes = 'A2'

    # 开启自动筛选
    ws.auto_filter.ref = "A1:J5"

    # ============ Sheet 2: 统计汇总 ============
    ws2 = wb.create_sheet("统计汇总")

    # 表头
    header_cols = ["场景类型", "用例数量", "占比", "P0数量", "P1数量", "P2数量", "P3数量"]
    for col, header in enumerate(header_cols, 1):
        cell = ws2.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')

    # 示例数据行
    summary_data = [
        ["正向场景", "", "", "", "", "", ""],
        ["逆向场景", "", "", "", "", "", ""],
        ["异常场景", "", "", "", "", "", ""],
        ["并发场景", "", "", "", "", "", ""],
        ["总计", "", "100%", "", "", "", ""],
    ]

    for row_idx, row_data in enumerate(summary_data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws2.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            if row_idx == 6:  # 总计行
                cell.font = Font(bold=True)

    # 设置列宽
    for i, width in enumerate([15, 12, 10, 10, 10, 10, 10], 1):
        ws2.column_dimensions[get_column_letter(i)].width = width

    # ============ Sheet 3: 场景说明 ============
    ws3 = wb.create_sheet("场景说明")

    scene_descriptions = [
        ("正向场景", "ZX", example_fills['zx'], example_fonts['zx'],
         "验证系统在正常输入、正常流程下的行为是否符合预期。覆盖核心业务流程的主干路径，使用典型、有效的输入数据，验证关键输出和状态变更。"),
        ("逆向场景", "NX", example_fills['nx'], example_fonts['nx'],
         "验证系统在边界值、无效输入、错误操作下的处理是否合理。包括边界值分析、等价类划分、必填项为空、类型错误、格式不符等场景。"),
        ("异常场景", "YC", example_fills['yc'], example_fonts['yc'],
         "验证系统在外部故障、依赖服务异常、攻击、数据损坏等异常状态下的健壮性。包括网络中断、服务超时、恶意输入、SQL注入、XSS等。"),
        ("并发场景", "BF", example_fills['bf'], example_fonts['bf'],
         "验证系统在多用户/高并发访问下的稳定性、性能和数据一致性。包括共享资源竞争、幂等性验证、分布式锁有效性、缓存穿透等场景。"),
    ]

    # 表头
    ws3.cell(row=1, column=1, value="场景类型")
    ws3.cell(row=1, column=2, value="前缀")
    ws3.cell(row=1, column=3, value="颜色")
    ws3.cell(row=1, column=4, value="说明")

    for col in range(1, 5):
        cell = ws3.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')

    # 写入场景说明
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

    # 设置行高
    for row in range(2, 6):
        ws3.row_dimensions[row].height = 40

    # 保存文件
    wb.save(output_path)
    print(f"模板已生成: {output_path}")

    return output_path


if __name__ == "__main__":
    import sys
    output_path = sys.argv[1] if len(sys.argv) > 1 else "test_case_template.xlsx"
    create_template(output_path)
