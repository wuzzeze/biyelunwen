#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''将铁皮石斛调研报告转为 PDF'''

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

# 注册中文字体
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

out = '/Users/wuziao/PycharmProjects/SAMBA/bio_research/reports/\u94c1\u76ae\u77f3\u659b_\u82b1\u9752\u7d20_\u8fc7\u8868\u8fbe_\u8c03\u7814\u62a5\u544a.pdf'

doc = SimpleDocTemplate(out, pagesize=A4,
    topMargin=2.2*cm, bottomMargin=2.2*cm,
    leftMargin=2.2*cm, rightMargin=2.2*cm)

# Styles
sTitle = ParagraphStyle('T', fontName=cn, fontSize=18, leading=28, alignment=TA_CENTER, spaceAfter=6)
sSub = ParagraphStyle('Sub', fontName=cn, fontSize=11, leading=16, alignment=TA_CENTER, spaceAfter=12, textColor=colors.grey)
sH1 = ParagraphStyle('H1', fontName=cn, fontSize=15, leading=22, spaceBefore=18, spaceAfter=10, textColor=colors.HexColor('#1a5276'))
sH2 = ParagraphStyle('H2', fontName=cn, fontSize=13, leading=20, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor('#2874a6'))
sBody = ParagraphStyle('B', fontName=cn, fontSize=10.5, leading=17, alignment=TA_JUSTIFY, firstLineIndent=21, spaceAfter=5)
sBullet = ParagraphStyle('Bl', fontName=cn, fontSize=10.5, leading=17, leftIndent=18, spaceAfter=3)
sBullet2 = ParagraphStyle('Bl2', fontName=cn, fontSize=10, leading=16, leftIndent=36, spaceAfter=2)
sQuote = ParagraphStyle('Q', fontName=cn, fontSize=10, leading=16, leftIndent=18, rightIndent=18,
    textColor=colors.HexColor('#555555'), backColor=colors.HexColor('#f5f5f5'),
    borderPadding=6, spaceAfter=8, spaceBefore=4)
sTH = ParagraphStyle('TH', fontName=cn, fontSize=9, leading=13, alignment=TA_CENTER)
sTD = ParagraphStyle('TD', fontName=cn, fontSize=9, leading=13)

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
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('TOPPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8f8f8')]),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t)
    sp(8)

# ===== Cover =====
sp(60)
story.append(Paragraph('\u94c1\u76ae\u77f3\u659b\u3001\u82b1\u9752\u7d20\u4e0e\u8fc7\u8868\u8fbe', sTitle))
sp(8)
story.append(Paragraph('\u8c03\u7814\u62a5\u544a', ParagraphStyle('T2', fontName=cn, fontSize=14, leading=20, alignment=TA_CENTER, textColor=colors.HexColor('#555555'))))
sp(20)
story.append(Paragraph('\u672c\u62a5\u544a\u9762\u5411\u751f\u7269\u4e13\u4e1a\u7684\u521d\u5b66\u8005\uff0c\u4ece\u96f6\u5f00\u59cb\u89e3\u91ca\u4e09\u4e2a\u5173\u952e\u6982\u5ff5\u53ca\u5176\u5185\u5728\u8054\u7cfb\uff0c\u5e76\u68b3\u7406\u76f8\u5173\u7814\u7a76\u8fdb\u5c55\u3002', sSub))
sp(6)
story.append(Paragraph('\u751f\u6210\u65f6\u95f4\uff1a2026-04-09', sSub))
story.append(PageBreak())

# Read the markdown file and use it as content source
md_path = '/Users/wuziao/PycharmProjects/SAMBA/bio_research/reports/\u94c1\u76ae\u77f3\u659b_\u82b1\u9752\u7d20_\u8fc7\u8868\u8fbe_\u8c03\u7814\u62a5\u544a.md'
with open(md_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Parse markdown and build PDF content
i = 0
# Skip the title and intro (already in cover)
while i < len(lines):
    line = lines[i].rstrip()

    # Skip empty lines
    if not line:
        i += 1
        continue

    # Skip markdown frontmatter (title, blockquote intro, hr)
    if line.startswith('# ') and i < 5:
        i += 1
        continue
    if line.startswith('> ') and i < 10:
        i += 1
        continue
    if line == '---':
        i += 1
        continue

    # H2 -> h1 in PDF (## sections)
    if line.startswith('## '):
        text = line[3:].strip()
        h1(text)
        i += 1
        continue

    # H3 -> h2 in PDF (### subsections)
    if line.startswith('### '):
        text = line[4:].strip()
        h2(text)
        i += 1
        continue

    # Code block
    if line.startswith('```'):
        i += 1
        code_lines = []
        while i < len(lines) and not lines[i].rstrip().startswith('```'):
            code_lines.append(lines[i].rstrip())
            i += 1
        i += 1  # skip closing ```
        code_text = '<br/>'.join(code_lines)
        story.append(Paragraph(code_text, ParagraphStyle('Code', fontName=cn, fontSize=9, leading=14, leftIndent=18,
            backColor=colors.HexColor('#f0f0f0'), borderPadding=6, spaceAfter=8)))
        continue

    # Table
    if line.startswith('|') and i + 1 < len(lines) and lines[i+1].rstrip().startswith('|---'):
        # Parse header
        headers = [c.strip() for c in line.split('|')[1:-1]]
        i += 2  # skip header and separator
        rows = []
        while i < len(lines) and lines[i].rstrip().startswith('|'):
            cells = [c.strip() for c in lines[i].rstrip().split('|')[1:-1]]
            rows.append(cells)
            i += 1
        # Calculate column widths
        n = len(headers)
        total = 16 * cm
        cw = [total / n] * n
        make_table(headers, rows, cw)
        continue

    # Blockquote
    if line.startswith('> '):
        quote_text = line[2:].strip()
        # Handle multi-line blockquotes
        while i + 1 < len(lines) and lines[i+1].rstrip().startswith('> '):
            i += 1
            quote_text += ' ' + lines[i].rstrip()[2:].strip()
        # Convert markdown bold to HTML bold
        quote_text = quote_text.replace('**', '<b>', 1)
        if '**' in quote_text:
            quote_text = quote_text.replace('**', '</b>', 1)
        q(quote_text)
        i += 1
        continue

    # Bullet level 2
    if line.startswith('  - ') or line.startswith('    - '):
        text = line.lstrip(' -').strip()
        text = text.replace('**', '<b>', 1)
        if '**' in text:
            text = text.replace('**', '</b>', 1)
        bl2(text)
        i += 1
        continue

    # Bullet level 1
    if line.startswith('- '):
        text = line[2:].strip()
        text = text.replace('**', '<b>', 1)
        if '**' in text:
            text = text.replace('**', '</b>', 1)
        bl(text)
        i += 1
        continue

    # Numbered list
    if len(line) > 2 and line[0].isdigit() and line[1] == '.':
        text = line[2:].strip()
        text = text.replace('**', '<b>', 1)
        if '**' in text:
            text = text.replace('**', '</b>', 1)
        bl(text)
        i += 1
        continue

    # Regular paragraph
    text = line.strip()
    if text.startswith('#'):
        i += 1
        continue
    # Convert markdown formatting
    while '**' in text:
        text = text.replace('**', '<b>', 1)
        if '**' in text:
            text = text.replace('**', '</b>', 1)
    while '*' in text and '<b>' not in text:
        text = text.replace('*', '<i>', 1)
        if '*' in text:
            text = text.replace('*', '</i>', 1)
    if text and not text.startswith('<'):
        p(text)
    i += 1

doc.build(story)
print(f'PDF generated: {out}')
