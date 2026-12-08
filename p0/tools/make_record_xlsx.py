# -*- coding: utf-8 -*-
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = Path(r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\p0\P0记录表.xlsx')

HEAD = PatternFill('solid', fgColor='1C1830')
ALT = PatternFill('solid', fgColor='F7F5FB')
GOLD = Font(color='8A6A3B', bold=True)
WHITE = Font(color='FFFFFF', bold=True)
thin = Side(style='thin', color='D9CFE8')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='center')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)

wb = Workbook()

# ---------------- 说明
ws = wb.active
ws.title = '说明'
ws.sheet_view.showGridLines = False
ws['B2'] = '希儿 Agest · P0 验证记录表'
ws['B2'].font = Font(size=20, bold=True, color='1C1830')
ws['B3'] = '第一步：通知链路；第二步：TTS/Spine、米游社、手表功耗三项死亡测试。'
ws['B3'].font = Font(size=11, color='6E6878')
rows = [
    ('测试人', ''),
    ('日期', ''),
    ('PC / IP', ''),
    ('手机', '华为 Nova 3e / 4 GB / Android 8.0'),
    ('手表', 'ESP32-S3 / 1.69" 240×280 / 500 mAh'),
    ('桥版本', 'P0 v0.1'),
    ('备注', ''),
]
r = 5
for k, v in rows:
    ws.cell(r, 2, k).font = Font(bold=True, color='6B5A8E')
    ws.cell(r, 3, v).alignment = WRAP
    ws.cell(r, 3).border = BORDER
    r += 1
ws.column_dimensions['B'].width = 16
ws.column_dimensions['C'].width = 52
ws['B13'] = '判定规则'
ws['B13'].font = GOLD
ws['B14'] = '任一关键项不通过 → 按方案第 7/14 章的降级路径执行；不要直接进入外观/量产。'
ws['B14'].alignment = WRAP
ws.merge_cells('B14:G16')
ws['B14'].fill = PatternFill('solid', fgColor='F7F4FB')

# ---------------- TTS/Spine
ws = wb.create_sheet('TTS-Spine')
ws.sheet_view.showGridLines = False
headers = ['日期', '设备', '测试项', '输入/文本', '首音(ms)', '总耗时(ms)', '音频时长(ms)',
           'RTF', '峰值内存(MB)', '表面温度(°C)', 'Spine fps', '结果', '备注']
for c, h in enumerate(headers, 1):
    cell = ws.cell(1, c, h)
    cell.fill = HEAD; cell.font = WHITE; cell.alignment = CENTER; cell.border = BORDER
widths = [12, 18, 18, 28, 11, 11, 11, 9, 13, 13, 10, 10, 28]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
samples = [
    ['2026-11-17', 'Nova 3e', 'GPT-SoVITS 首音', '今晚深渊刷新，要我先看看队伍吗？', '', '', '', '', '', '', '', '', '15 字；4 线程 int8'],
    ['2026-11-17', 'Nova 3e', 'Spine 30fps', '死生之律者 idle 10 min', '', '', '', '', '', '', '', '', '记录掉帧/温度'],
    ['2026-11-17', 'Nova 3e', '冷启动', 'App 启动 → 可说话', '', '', '', '', '', '', '', '', '目标 < 8 s'],
]
for r, row in enumerate(samples, 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v)
        cell.alignment = WRAP; cell.border = BORDER
        if r % 2 == 0: cell.fill = ALT
ws.freeze_panes = 'A2'

# ---------------- 米游社
ws = wb.create_sheet('米游社')
ws.sheet_view.showGridLines = False
headers = ['日期', '账号/UID', '登录方式', '便笺可刷新', '验证码/风控', 'Cookie 失效', '连续天数', '结果', '备注']
for c, h in enumerate(headers, 1):
    cell = ws.cell(1, c, h)
    cell.fill = HEAD; cell.font = WHITE; cell.alignment = CENTER; cell.border = BORDER
for i, w in enumerate([12, 18, 14, 12, 14, 12, 10, 10, 32], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for r, row in enumerate([
    ['2026-11-17', '', '扫码', '是', '无', '否', '1', '', '首次登录'],
    ['2026-11-18', '', 'Cookie', '是', '无', '否', '2', '', ''],
], 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v); cell.alignment = WRAP; cell.border = BORDER
        if r % 2 == 0: cell.fill = ALT
ws.freeze_panes = 'A2'

# ---------------- 手表功耗
ws = wb.create_sheet('手表功耗')
ws.sheet_view.showGridLines = False
headers = ['场景', '电压(V)', '平均电流(mA)', '估算续航(h)', '测试时长(min)', '结果', '备注']
for c, h in enumerate(headers, 1):
    cell = ws.cell(1, c, h)
    cell.fill = HEAD; cell.font = WHITE; cell.alignment = CENTER; cell.border = BORDER
for i, w in enumerate([28, 10, 14, 14, 14, 10, 36], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for r, row in enumerate([
    ['常亮 1 Hz + BLE 空闲', '3.7', '', '', '', '', '目标 ≤ 20 mA'],
    ['抬腕 30 fps + BLE', '3.7', '', '', '', '', '短时'],
    ['连续语音播放', '3.7', '', '', '', '', '目标 ≥ 6 h'],
    ['混合使用', '3.7', '', '', '', '', '目标 ≥ 24 h'],
], 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v); cell.alignment = WRAP; cell.border = BORDER
        if r % 2 == 0: cell.fill = ALT
ws.freeze_panes = 'A2'

# ---------------- 通知链路
ws = wb.create_sheet('通知链路')
ws.sheet_view.showGridLines = False
headers = ['序号', '事件', '发送时间', '手机收到时间', '延迟(ms)', '截图', '结果', '备注']
for c, h in enumerate(headers, 1):
    cell = ws.cell(1, c, h)
    cell.fill = HEAD; cell.font = WHITE; cell.alignment = CENTER; cell.border = BORDER
for i, w in enumerate([8, 22, 18, 18, 12, 10, 10, 30], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for r, row in enumerate([
    [1, 'notify.test', '', '', '', '否', '', 'BetterGI 测试通知'],
    [2, 'dragon.end', '', '', '', '是', '', '一条龙完成 + 截图'],
    [3, 'task.error', '', '', '', '否', '', '错误事件优先级'],
], 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v); cell.alignment = WRAP; cell.border = BORDER
        if r % 2 == 0: cell.fill = ALT
ws.freeze_panes = 'A2'

wb.save(OUT)
print('saved', OUT)
