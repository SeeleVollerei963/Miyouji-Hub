# -*- coding: utf-8 -*-
"""把 docs/watch-v2-plan.md 转成可分享的 DOCX。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_docx as B
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = B.ROOT
MD = ROOT / 'docs' / 'watch-v2-plan.md'
OUT = ROOT / 'docs' / '希儿手表端_功能与美化方案_v2.docx'


def P(doc, text, size=11, bold=False, color=None, align=None, space=4,
      italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    B.set_cn_font(r, 'Microsoft YaHei', size=Pt(size), bold=bold, italic=italic,
                  color=color if color else B.INK)
    return p


def cover(doc):
    P(doc, '', size=10, space=40)
    P(doc, 'SEELE AGEST', size=10, color=B.MUTED, space=6)
    p = P(doc, '希儿手表端', size=38, bold=True, color=B.HEAD, space=2)
    P(doc, '功能与美化方案 v2', size=24, bold=True, color=B.ACCENT, space=12)
    B.para_border(p, 'bottom', color='B9AFD0', sz=8)
    P(doc, 'ESP32-S3-Touch-AMOLED-2.06 · 全元件覆盖 · BLE+WiFi 双待 · 四套 Q 版像素小人',
      size=10.5, color=B.MUTED, space=16)
    for line in ['适用硬件：Waveshare ESP32-S3-Touch-AMOLED-2.06（410×502 CO5300 AMOLED）',
                 '文档性质：方案与规格，不含固件实现。引脚、地址、分区、时序均按"施工图"粒度给。',
                 '与 v1 的关系：docs/watch-plan.md 定义页面雏形与像素规格；v2 补齐全元件矩阵、双待功耗模型、表情状态机与皮肤包格式。',
                 '版本：v2 · 2026-11-23']:
        P(doc, line, size=10, color=B.MUTED, space=3)

    face = ROOT / 'docs' / 'v2' / 'face-skins.png'
    if face.exists():
        doc.add_picture(str(face), width=Cm(9.0))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def toc(doc):
    t = P(doc, '目录', size=18, bold=True, color=B.HEAD, space=10)
    t.paragraph_format.page_break_before = True
    for num, title in [
        ('0', '一页纸'), ('1', '硬件盘点：每个元件在手表上干什么'),
        ('2', '系统架构'), ('3', '连接层：BLE + WiFi 真双待'),
        ('4', '页面与交互'), ('5', '皮肤与像素小人体系'),
        ('6', '视觉风格规范'), ('7', '音频'), ('8', '存储与 OTA'),
        ('9', '电源与热'), ('10', '固件结构与里程碑'),
        ('11', '风险与对策'), ('12', '附录'),
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(f'{num:>2}    {title}')
        B.set_cn_font(r, 'Microsoft YaHei', size=Pt(11), color=B.INK)


def header_footer(doc):
    sec = doc.sections[0]
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = hp.add_run('希儿手表端 · 功能与美化方案 v2')
    B.set_cn_font(r, size=8, color=B.MUTED)
    r = hp.add_run('    /    ESP32-S3-Touch-AMOLED-2.06')
    B.set_cn_font(r, size=8, color=B.MUTED)
    B.para_border(hp, 'bottom', 'E4DEEC', 4)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    B.add_page_number(fp)


def fit_image(doc, path, alt):
    """按长宽比限高，避免大图被挤到下一页留出整页空白。"""
    from PIL import Image
    from docx.shared import Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    w, h = Image.open(path).size
    width_cm = min(15.6, 17.2 * w / h)
    p = doc.add_paragraph()
    p.alignment = A.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = A.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(alt + '（概念图）')
    B.set_cn_font(r, size=8.5, color=B.MUTED, italic=True)


def drop_blank_before_breaks(doc):
    """删掉紧挨分页标题之前的空段落，消除整页空白。"""
    from docx.oxml.ns import qn
    body = doc.element.body
    kids = list(body)
    for i in range(len(kids) - 2, -1, -1):
        el = kids[i]
        if el.tag != qn('w:p'):
            continue
        if el.xpath('.//w:t') or el.xpath('.//w:drawing'):
            continue
        nxt = kids[i + 1]
        if nxt.tag == qn('w:p') and nxt.xpath('./w:pPr/w:pageBreakBefore'):
            body.remove(el)


def main():
    doc = Document()
    B.setup_styles(doc)
    cover(doc)
    toc(doc)
    header_footer(doc)

    orig = B.add_heading
    seen = {'n': 0}

    def heading(doc_, level, text, first=False):
        seen['n'] += 1
        # 第一个一级标题（第 0 节）另起一页，其余章节连续排版
        return orig(doc_, level, text, first=(seen['n'] > 1))

    B.add_heading = heading
    B.add_image = fit_image
    B.parse_markdown(doc, MD)
    drop_blank_before_breaks(doc)
    doc.core_properties.title = '希儿手表端 · 功能与美化方案 v2'
    doc.core_properties.author = 'Seele Agest Project'
    doc.core_properties.subject = 'ESP32-S3-Touch-AMOLED-2.06 watch plan'
    doc.core_properties.comments = 'Design document v2'
    doc.save(str(OUT))
    print('saved', OUT)


if __name__ == '__main__':
    main()
