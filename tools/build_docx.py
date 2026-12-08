# -*- coding: utf-8 -*-
import os, re
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest')
MD = ROOT / 'docs' / '希儿Agest_实体原神助手方案.md'
OUT = ROOT / 'docs' / '希儿Agest_实体原神助手方案.docx'

INK = RGBColor(0x22, 0x20, 0x2A)
HEAD = RGBColor(0x1C, 0x18, 0x30)
ACCENT = RGBColor(0x6B, 0x5A, 0x8E)
GOLD = RGBColor(0x8A, 0x6A, 0x3B)
MUTED = RGBColor(0x6E, 0x68, 0x78)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TABLE_HEAD = '1C1830'
TABLE_ALT = 'F7F5FB'
CODE_BG = 'F4F2F8'
QUOTE_BG = 'F7F4FB'

def set_cn_font(run, name='Microsoft YaHei', size=None, bold=None, color=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if italic is not None:
        run.italic = italic

def shade(el, fill):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    el.get_or_add_pPr().append(shd)

def cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def para_border(p, side='bottom', color='B9AFD0', sz=6):
    pPr = p._p.get_or_add_pPr()
    pbdr = pPr.find(qn('w:pBdr'))
    if pbdr is None:
        pbdr = OxmlElement('w:pBdr')
        pPr.append(pbdr)
    b = OxmlElement(f'w:{side}')
    b.set(qn('w:val'), 'single')
    b.set(qn('w:sz'), str(sz))
    b.set(qn('w:space'), '4')
    b.set(qn('w:color'), color)
    pbdr.append(b)

def add_hyperlink(paragraph, text, url, size=10.5):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    c = OxmlElement('w:color'); c.set(qn('w:val'), '3B5B8C'); rPr.append(c)
    u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rPr.append(u)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(size * 2))); rPr.append(sz)
    rf = OxmlElement('w:rFonts'); rf.set(qn('w:ascii'), 'Microsoft YaHei'); rf.set(qn('w:eastAsia'), 'Microsoft YaHei'); rPr.append(rf)
    new_run.append(rPr)
    t = OxmlElement('w:t'); t.text = text; t.set(qn('xml:space'), 'preserve'); new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

INLINE = re.compile(r'(\*\*.*?\*\*|`.*?`|\[.*?\]\(.*?\))')

def add_runs(p, text, size=10.5, color=INK, bold=False):
    for tok in INLINE.split(text):
        if not tok:
            continue
        if tok.startswith('**') and tok.endswith('**') and len(tok) > 4:
            r = p.add_run(tok[2:-2]); set_cn_font(r, size=size, bold=True, color=color)
        elif tok.startswith('`') and tok.endswith('`') and len(tok) > 2:
            r = p.add_run(tok[1:-1]); set_cn_font(r, name='Consolas', size=max(8, size - 1), color=RGBColor(0x8A, 0x3B, 0x4A))
            r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        elif tok.startswith('[') and '](' in tok and tok.endswith(')'):
            m = re.match(r'\[(.*?)\]\((.*?)\)', tok)
            if m:
                add_hyperlink(p, m.group(1), m.group(2), size)
            else:
                r = p.add_run(tok); set_cn_font(r, size=size, bold=bold, color=color)
        else:
            r = p.add_run(tok); set_cn_font(r, size=size, bold=bold, color=color)

def is_cjk(ch):
    return '\u4e00' <= ch <= '\u9fff' or ch in '，。！？；：、（）【】“”‘’'

def join_text(parts):
    out = ''
    for s in parts:
        if not out:
            out = s
        elif is_cjk(out[-1]) or is_cjk(s[0]):
            out += s
        else:
            out += ' ' + s
    return out

def split_row(line):
    line = line.strip()
    if line.startswith('|'): line = line[1:]
    if line.endswith('|'): line = line[:-1]
    return [x.strip() for x in line.split('|')]

def set_col_widths(table, widths_cm):
    for row in table.rows:
        for i, w in enumerate(widths_cm):
            if i < len(row.cells):
                row.cells[i].width = Cm(w)

def add_table(doc, rows):
    header = rows[0]
    data = rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    table.autofit = True
    hdr = table.rows[0]
    # repeat header
    trPr = hdr._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader'); tblHeader.set(qn('w:val'), 'true'); trPr.append(tblHeader)
    for i, txt in enumerate(header):
        cell = hdr.cells[i]
        cell_shade(cell, TABLE_HEAD)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_runs(p, txt, size=8.5, color=WHITE, bold=True)
    for ri, row in enumerate(data):
        cells = table.add_row().cells
        trPr = table.rows[-1]._tr.get_or_add_trPr()
        cant = OxmlElement('w:cantSplit'); cant.set(qn('w:val'), 'true'); trPr.append(cant)
        for ci, txt in enumerate(row):
            if ci >= len(cells): break
            cell = cells[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ri % 2 == 1:
                cell_shade(cell, TABLE_ALT)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            add_runs(p, txt, size=8.3, color=INK)
    # cell margins
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for side, w in (('top', 30), ('left', 70), ('bottom', 30), ('right', 70)):
        e = OxmlElement(f'w:{side}'); e.set(qn('w:w'), str(w)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tblPr.append(mar)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)

def add_image(doc, path, alt):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    width = Cm(16.2)
    if '阅读版' in alt:
        width = Cm(15.2)
    elif '手机端' in alt:
        width = Cm(8.2)
    elif '手表端' in alt:
        width = Cm(14.0)
    run.add_picture(str(path), width=width)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(alt + '（概念图）')
    set_cn_font(r, size=8.5, color=MUTED, italic=True)

def add_code(doc, code):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.0
    shade(p._p, CODE_BG)
    para_border(p, 'left', '8A6A3B', 12)
    lines = code.split('\n')
    for i, line in enumerate(lines):
        r = p.add_run(line)
        set_cn_font(r, name='Consolas', size=8.2, color=RGBColor(0x2A, 0x26, 0x33))
        r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if i < len(lines) - 1:
            r.add_break()

def add_quote(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    shade(p._p, QUOTE_BG)
    para_border(p, 'left', 'B9AFD0', 12)
    lines = text if isinstance(text, list) else [text]
    for i, line in enumerate(lines):
        if line:
            add_runs(p, line, size=9.0, color=RGBColor(0x55, 0x4A, 0x6A))
        if i < len(lines) - 1:
            p.add_run().add_break()

def add_heading(doc, level, text, first=False):
    p = doc.add_paragraph(style=f'Heading {level}')
    if level == 1 and not first:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    if level == 1:
        set_cn_font(r, size=18, bold=True, color=HEAD)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(8)
        para_border(p, 'bottom', 'D9CFE8', 8)
    elif level == 2:
        set_cn_font(r, size=13.5, bold=True, color=ACCENT)
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(5)
    else:
        set_cn_font(r, size=11.5, bold=True, color=HEAD)
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)

def add_para(doc, text, style=None):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.line_spacing = 1.55
    p.paragraph_format.space_after = Pt(5)
    add_runs(p, text, size=10.5)
    return p

def add_bullet(doc, text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.line_spacing = 1.45
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, text, size=10.2)

def add_number(doc, text, n):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.55)
    p.paragraph_format.line_spacing = 1.45
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f'{n}. ')
    set_cn_font(r, size=10.2, bold=True, color=ACCENT)
    add_runs(p, text, size=10.2)

def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = '1'
    fldChar3 = OxmlElement('w:fldChar'); fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2); run._r.append(t); run._r.append(fldChar3)
    set_cn_font(run, size=8.5, color=MUTED)

def setup_styles(doc):
    normal = doc.styles['Normal']
    normal.font.name = 'Microsoft YaHei'
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    for s in ['List Bullet', 'List Number']:
        st = doc.styles[s]
        st.font.name = 'Microsoft YaHei'
        st._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        st.font.size = Pt(10.2)

def cover_and_front(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
    sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
    sec.different_first_page_header_footer = True

    # cover
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(str(ROOT / 'visuals' / '00_封面.png'), width=Cm(16.4))
    doc.add_page_break()

    # title page
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    r = p.add_run('希儿 Agest'); set_cn_font(r, size=28, bold=True, color=HEAD)
    p = doc.add_paragraph()
    r = p.add_run('实体原神助手 · 系统设计方案'); set_cn_font(r, size=15, bold=True, color=ACCENT)
    p = doc.add_paragraph()
    r = p.add_run('一个住在手机里、戴在手腕上、看得见提瓦特的希儿。'); set_cn_font(r, size=10.5, color=MUTED)

    # meta table
    meta = [
        ('文档版本', 'v1.0'),
        ('日期', '2026-11-17'),
        ('硬件', 'ESP32-S3 智能手表 + 华为 Nova 3e + Windows PC'),
        ('软件', 'Android 8.0 / ESP-IDF / DeepSeek API / GPT-SoVITS / Spine 4.1'),
        ('范围', '产品定义、硬件、固件、App、语音、Agent、集成、更新、测试'),
        ('状态', '设计方案，非成品验收报告'),
    ]
    t = doc.add_table(rows=0, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for k, v in meta:
        cells = t.add_row().cells
        cells[0].width = Cm(3.2); cells[1].width = Cm(13.0)
        cell_shade(cells[0], 'F1EDF7')
        p0 = cells[0].paragraphs[0]; p0.paragraph_format.space_after = Pt(1)
        add_runs(p0, k, size=8.5, color=ACCENT, bold=True)
        p1 = cells[1].paragraphs[0]; p1.paragraph_format.space_after = Pt(1)
        add_runs(p1, v, size=8.5, color=INK)
    doc.add_paragraph()

    # disclaimer
    add_quote(doc, '说明：本文是设计方案，不是已完成的成品验收报告。硬件性能、TTS 延迟、续航、成本均为预算/目标值，需按 0.3 的“死亡测试”实测。文中手机/手表图为概念图；Spine 角色图为封面裁切示意，实际以运行效果为准。')

    # reading route
    p = doc.add_paragraph()
    r = p.add_run('阅读路线'); set_cn_font(r, size=12, bold=True, color=GOLD)
    p.paragraph_format.space_before = Pt(8)
    routes = [
        ('只想快速判断', '0 摘要 → 2 总体架构 → 15 实施路线'),
        ('要做硬件', '3 硬件 → 4 手表固件 → 5.1 手机终端'),
        ('要做软件', '5 手机 App → 7 语音 → 8 Agent'),
        ('要做集成', '9 米游社 → 10 BetterGI → 12 更新'),
        ('要控风险', '13 安全合规 → 14 测试 → 16 风险清单'),
    ]
    for a, b in routes:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(a + '：'); set_cn_font(r, size=9.5, bold=True, color=HEAD)
        r = p.add_run(b); set_cn_font(r, size=9.5, color=INK)

    # manual TOC
    p = doc.add_paragraph()
    r = p.add_run('目录'); set_cn_font(r, size=12, bold=True, color=GOLD)
    p.paragraph_format.space_before = Pt(8)
    toc = [
        '0 摘要', '1 需求拆解与边界', '2 总体架构', '3 硬件方案',
        '4 手表固件', '5 手机端 App', '6 角色、视觉与交互',
        '7 语音：GPT-SoVITS', '8 Agent：多模态与工具', '9 米游社接入',
        '10 BetterGI 通知', '11 断网桌宠', '12 更新入口',
        '13 安全、隐私与合规', '14 可靠性与测试', '15 实施路线',
        '16 风险清单', '17 验收清单',
    ]
    for i in range(0, len(toc), 2):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        for j in range(2):
            if i + j < len(toc):
                r = p.add_run(toc[i + j]); set_cn_font(r, size=8.5, color=INK)
                if j == 0:
                    r = p.add_run('    ·    '); set_cn_font(r, size=8.5, color=MUTED)

    doc.add_page_break()

def add_header_footer(doc):
    sec = doc.sections[0]
    header = sec.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = hp.add_run('希儿 Agest · 实体原神助手系统设计方案'); set_cn_font(r, size=8, color=MUTED)
    r = hp.add_run('    /    v1.0'); set_cn_font(r, size=8, color=MUTED)
    para_border(hp, 'bottom', 'E4DEEC', 4)
    footer = sec.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(fp)

def parse_markdown(doc, md_path):
    lines = md_path.read_text(encoding='utf-8').splitlines()
    i = 0
    num_counter = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1; continue
        if not re.match(r'^\d+\.\s+', s):
            num_counter = 0
        if s.startswith('```'):
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith('```'):
                buf.append(lines[j]); j += 1
            add_code(doc, '\n'.join(buf))
            i = j + 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)$', s)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            if level == 1:
                # skip the Markdown H1; cover/title page handles it
                i += 1; first_h1 = False; continue
            add_heading(doc, min(level - 1, 3), title, first=False)
            i += 1; continue
        if s.startswith('!['):
            m = re.match(r'!\[(.*?)\]\((.*?)\)', s)
            if m:
                alt, src = m.group(1), m.group(2)
                path = (md_path.parent / src).resolve()
                if not path.exists():
                    path = ROOT / src
                if path.exists():
                    add_image(doc, path, alt)
            i += 1; continue
        if s.startswith('|') and i + 1 < len(lines) and re.match(r'^\|?[\s:\-\|]+\|?$', lines[i + 1].strip()):
            rows = [split_row(s)]
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith('|'):
                rows.append(split_row(lines[j])); j += 1
            add_table(doc, rows)
            i = j; continue
        if s.startswith('>'):
            buf = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                buf.append(lines[i].strip()[1:].strip()); i += 1
            add_quote(doc, buf)
            continue
        if re.match(r'^[-*]\s+', s):
            add_bullet(doc, re.sub(r'^[-*]\s+', '', s))
            i += 1; continue
        if re.match(r'^\d+\.\s+', s):
            num_counter += 1
            item = re.sub(r'^\d+\.\s+', '', s)
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    break
                if nxt.startswith((' ', '\t')) and not nxt.strip().startswith(('-', '*')) and not re.match(r'^\d+\.\s+', nxt.strip()):
                    item += nxt.strip(); j += 1
                else:
                    break
            add_number(doc, item, num_counter)
            i = j; continue
        if s == '---':
            i += 1; continue
        # paragraph: collect until blank/special
        buf = [s]
        j = i + 1
        while j < len(lines):
            t = lines[j].strip()
            if not t or t.startswith(('#', '|', '>', '![', '```', '---')) or re.match(r'^[-*]\s+', t) or re.match(r'^\d+\.\s+', t):
                break
            buf.append(t); j += 1
        add_para(doc, join_text(buf))
        i = j

def main():
    doc = Document()
    setup_styles(doc)
    cover_and_front(doc)
    add_header_footer(doc)
    parse_markdown(doc, MD)
    # core properties
    doc.core_properties.title = '希儿 Agest · 实体原神助手系统设计方案'
    doc.core_properties.author = 'Seele Agest Project'
    doc.core_properties.subject = 'ESP32 watch + Huawei Nova 3e + DeepSeek + GPT-SoVITS + Spine'
    doc.core_properties.comments = 'Design document v1.0'
    doc.save(str(OUT))
    print('saved', OUT)

if __name__ == '__main__':
    main()
