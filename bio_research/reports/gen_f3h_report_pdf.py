#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''Convert F3H literature survey markdown to PDF'''

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register Chinese font
font_paths = [
    ('/System/Library/Fonts/STHeiti Medium.ttc', 'STHeiti'),
    ('/System/Library/Fonts/PingFang.ttc', 'PingFang'),
    ('/Library/Fonts/Arial Unicode.ttf', 'ArialUnicode'),
]
cn = 'Helvetica'
for path, name in font_paths:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
            cn = name
            break
        except Exception:
            continue
if cn == 'Helvetica':
    try:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        cn = 'STSong-Light'
    except Exception:
        pass

print(f'Using font: {cn}')

BASE = '/Users/wuziao/PycharmProjects/SAMBA/bio_research/reports'
md_path = os.path.join(BASE, 'F3H_\u539f\u6838\u8868\u8fbe_\u9176\u6d3b\u6027_HPLC_\u6587\u732e\u8c03\u7814.md')
out = os.path.join(BASE, 'F3H_\u539f\u6838\u8868\u8fbe_\u9176\u6d3b\u6027_HPLC_\u6587\u732e\u8c03\u7814.pdf')

doc = SimpleDocTemplate(out, pagesize=A4,
    topMargin=2.2*cm, bottomMargin=2.2*cm,
    leftMargin=2.2*cm, rightMargin=2.2*cm)

# Styles
sTitle = ParagraphStyle('T', fontName=cn, fontSize=16, leading=26, alignment=TA_CENTER, spaceAfter=6)
sSub = ParagraphStyle('Sub', fontName=cn, fontSize=10.5, leading=16, alignment=TA_CENTER, spaceAfter=10, textColor=colors.grey)
sH1 = ParagraphStyle('H1', fontName=cn, fontSize=15, leading=22, spaceBefore=18, spaceAfter=10, textColor=colors.HexColor('#1a5276'))
sH2 = ParagraphStyle('H2', fontName=cn, fontSize=13, leading=20, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor('#2874a6'))
sBody = ParagraphStyle('B', fontName=cn, fontSize=10.5, leading=17, alignment=TA_JUSTIFY, firstLineIndent=21, spaceAfter=5)
sBullet = ParagraphStyle('Bl', fontName=cn, fontSize=10.5, leading=17, leftIndent=18, spaceAfter=3)
sBullet2 = ParagraphStyle('Bl2', fontName=cn, fontSize=10, leading=16, leftIndent=36, spaceAfter=2)
sQuote = ParagraphStyle('Q', fontName=cn, fontSize=10, leading=16, leftIndent=18, rightIndent=18,
    textColor=colors.HexColor('#555555'), backColor=colors.HexColor('#f5f5f5'),
    borderPadding=6, spaceAfter=8, spaceBefore=4)
sTH = ParagraphStyle('TH', fontName=cn, fontSize=8.5, leading=12, alignment=TA_CENTER)
sTD = ParagraphStyle('TD', fontName=cn, fontSize=8.5, leading=12)

story = []

def h1(t):
    story.append(Paragraph(t, sH1))
    story.append(HRFlowable(width='100%', thickness=1, color=colors.HexColor('#2874a6'), spaceAfter=6))

def h2(t):
    story.append(Paragraph(t, sH2))

def p(t):
    story.append(Paragraph(t, sBody))

def bl(t):
    story.append(Paragraph('\u2022 ' + t, sBullet))

def bl2(t):
    story.append(Paragraph('  - ' + t, sBullet2))

def q(t):
    story.append(Paragraph(t, sQuote))

def sp(h=6):
    story.append(Spacer(1, h))

def make_table(headers, rows, col_widths=None):
    data = [[Paragraph(h, sTH) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), sTD) for c in row])
    w = col_widths or [None]*len(headers)
    t = Table(data, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2874a6')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('TOPPADDING', (0,0), (-1,0), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8f8f8')]),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t)
    sp(8)

def convert_bold(text):
    '''Convert markdown **bold** to HTML <b>bold</b>'''
    while '**' in text:
        text = text.replace('**', '<b>', 1)
        if '**' in text:
            text = text.replace('**', '</b>', 1)
    return text

def convert_italic(text):
    '''Convert markdown *italic* to HTML <i>italic</i>, avoiding <b> tags'''
    if '<b>' in text or '</b>' in text:
        return text
    while '*' in text:
        text = text.replace('*', '<i>', 1)
        if '*' in text:
            text = text.replace('*', '</i>', 1)
    return text

def convert_inline_code(text):
    '''Convert markdown `code` to styled text'''
    while '`' in text:
        text = text.replace('`', '<font face="Courier" size="9">', 1)
        if '`' in text:
            text = text.replace('`', '</font>', 1)
    return text

def format_text(text):
    text = convert_bold(text)
    text = convert_italic(text)
    text = convert_inline_code(text)
    return text

# ===== Cover =====
sp(60)
story.append(Paragraph("F3'H \u539f\u6838\u8868\u8fbe\u3001\u9176\u6d3b\u6027\u68c0\u6d4b\u53ca HPLC", sTitle))
sp(8)
story.append(Paragraph('\u6587\u732e\u8c03\u7814\u62a5\u544a', ParagraphStyle('T2', fontName=cn, fontSize=14, leading=20, alignment=TA_CENTER, textColor=colors.HexColor('#555555'))))
sp(20)
story.append(Paragraph('\u8c03\u7814\u65b9\u5411\uff1a\u7c7b\u9ec4\u916e 3\'-\u7f9f\u5316\u9176\uff08F3\'H\uff09\u53ca\u7c7b\u9ec4\u916e 3-\u7f9f\u5316\u9176\uff08F3H\uff09\u7684\u91cd\u7ec4\u8868\u8fbe\u3001\u4f53\u5916\u9176\u6d3b\u6027\u68c0\u6d4b\u548c HPLC \u5206\u6790', sSub))
sp(6)
story.append(Paragraph('\u8c03\u7814\u65f6\u95f4\uff1a2026-04-10', sSub))
story.append(PageBreak())

# Read markdown
with open(md_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Parse markdown and build PDF
i = 0
while i < len(lines):
    line = lines[i].rstrip()

    if not line:
        i += 1
        continue

    # Skip title (already in cover)
    if line.startswith('# ') and i < 5:
        i += 1
        continue

    # Skip blockquote intro (already in cover)
    if line.startswith('> ') and i < 10:
        i += 1
        continue

    if line == '---':
        i += 1
        continue

    # H2 -> h1
    if line.startswith('## '):
        h1(format_text(line[3:].strip()))
        i += 1
        continue

    # H3 -> h2
    if line.startswith('### '):
        h2(format_text(line[4:].strip()))
        i += 1
        continue

    # Code block
    if line.startswith('```'):
        i += 1
        code_lines = []
        while i < len(lines) and not lines[i].rstrip().startswith('```'):
            code_lines.append(lines[i].rstrip())
            i += 1
        i += 1
        code_text = '<br/>'.join(code_lines)
        story.append(Paragraph(code_text, ParagraphStyle('Code', fontName=cn, fontSize=9, leading=14, leftIndent=18,
            backColor=colors.HexColor('#f0f0f0'), borderPadding=6, spaceAfter=8)))
        continue

    # Table
    if line.startswith('|') and i + 1 < len(lines) and lines[i+1].rstrip().startswith('|---'):
        headers = [c.strip() for c in line.split('|')[1:-1]]
        i += 2
        rows = []
        while i < len(lines) and lines[i].rstrip().startswith('|'):
            cells = [format_text(c.strip()) for c in lines[i].rstrip().split('|')[1:-1]]
            rows.append(cells)
            i += 1
        n = len(headers)
        total = 16 * cm
        cw = [total / n] * n
        make_table([format_text(h) for h in headers], rows, cw)
        continue

    # Blockquote
    if line.startswith('> '):
        quote_text = line[2:].strip()
        while i + 1 < len(lines) and lines[i+1].rstrip().startswith('> '):
            i += 1
            quote_text += ' ' + lines[i].rstrip()[2:].strip()
        q(format_text(quote_text))
        i += 1
        continue

    # Bullet level 2
    if line.startswith('  - ') or line.startswith('    - '):
        text = line.lstrip(' -').strip()
        bl2(format_text(text))
        i += 1
        continue

    # Bullet level 1
    if line.startswith('- '):
        text = line[2:].strip()
        bl(format_text(text))
        i += 1
        continue

    # Numbered list
    if len(line) > 2 and line[0].isdigit() and (line[1] == '.' or (line[1].isdigit() and len(line) > 3 and line[2] == '.')):
        dot_pos = line.index('.')
        text = line[dot_pos+1:].strip()
        bl(format_text(text))
        i += 1
        continue

    # Regular paragraph
    text = line.strip()
    if text.startswith('#'):
        i += 1
        continue
    text = format_text(text)
    if text:
        p(text)
    i += 1

doc.build(story)
print(f'PDF generated: {out}')
