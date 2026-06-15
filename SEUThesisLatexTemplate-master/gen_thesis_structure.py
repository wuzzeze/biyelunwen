#!/usr/bin/env python3
"""
生成论文结构安排图（图 1-1）
用 reportlab 直接生成 PDF
风格参照：章号在框外左侧，标题在框内，第三四章用虚线大框包围
"""
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math
import os

# 注册宋体字体
pdfmetrics.registerFont(TTFont('Song', '/System/Library/Fonts/Supplemental/Songti.ttc', subfontIndex=0))

out_dir = os.path.join(os.path.dirname(__file__), 'figures', 'content')
out_path = os.path.join(out_dir, 'thesis_structure.pdf')

W, H = 180*mm, 155*mm
c = canvas.Canvas(out_path, pagesize=(W, H))

# 字体大小
FS_LABEL = 11       # 章号标签
FS_TITLE = 11       # 框内标题
FS_TITLE_SM = 10    # 框内标题（小）
FS_NOTE = 9         # 注释文字

def draw_box(x, y, w, h, text, fs=FS_TITLE, two_lines=None):
    """绘制圆角矩形框，(x,y)为左下角"""
    c.setStrokeColorRGB(0.15, 0.15, 0.15)
    c.setLineWidth(1.0)
    c.setFillColorRGB(1, 1, 1)
    c.roundRect(x, y, w, h, 4, stroke=1, fill=1)
    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont('Song', fs)
    if two_lines:
        c.drawCentredString(x + w/2, y + h/2 + fs*0.4, two_lines[0])
        c.drawCentredString(x + w/2, y + h/2 - fs*0.9, two_lines[1])
    else:
        c.drawCentredString(x + w/2, y + h/2 - fs/3, text)

def draw_label(x, y, text, fs=FS_LABEL):
    """在指定位置绘制章号标签"""
    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont('Song', fs)
    c.drawString(x, y, text)

def draw_arrow(x1, y1, x2, y2):
    """绘制带箭头的实线"""
    c.setStrokeColorRGB(0.15, 0.15, 0.15)
    c.setLineWidth(1.0)
    c.setDash()
    c.line(x1, y1, x2, y2)
    angle = math.atan2(y2 - y1, x2 - x1)
    al = 5
    c.line(x2, y2, x2 - al * math.cos(angle - 0.4), y2 - al * math.sin(angle - 0.4))
    c.line(x2, y2, x2 - al * math.cos(angle + 0.4), y2 - al * math.sin(angle + 0.4))

def draw_arrow_open(x1, y1, x2, y2):
    """绘制带空心箭头的实线（技术递进用）"""
    c.setStrokeColorRGB(0.15, 0.15, 0.15)
    c.setLineWidth(1.0)
    c.setDash()
    c.line(x1, y1, x2, y2)
    angle = math.atan2(y2 - y1, x2 - x1)
    al = 6
    c.line(x2, y2, x2 - al * math.cos(angle - 0.35), y2 - al * math.sin(angle - 0.35))
    c.line(x2, y2, x2 - al * math.cos(angle + 0.35), y2 - al * math.sin(angle + 0.35))

def draw_line(x1, y1, x2, y2):
    """绘制直线"""
    c.setStrokeColorRGB(0.15, 0.15, 0.15)
    c.setLineWidth(1.0)
    c.setDash()
    c.line(x1, y1, x2, y2)

def draw_dashed_rect(x, y, w, h, r=6):
    """绘制虚线圆角矩形"""
    c.setStrokeColorRGB(0.3, 0.3, 0.3)
    c.setLineWidth(1.0)
    c.setDash(5, 4)
    c.setFillColorRGB(1, 1, 1)
    c.roundRect(x, y, w, h, r, stroke=1, fill=0)
    c.setDash()

# ============ 布局参数 ============
cx = W / 2           # 页面水平中心
bh = 12*mm           # 框高度
bh_tall = 16*mm      # 第三四章框高度（两行文字）
gap_v = 12*mm        # 垂直间距
label_offset = 42*mm # 章号标签距中心左偏移

# ===== 第一行：第一章 绪论 =====
bw1 = 50*mm
y1 = H - 15*mm - bh
box1_x = cx - bw1/2 + 10*mm
draw_label(box1_x - 38*mm, y1 + bh/2 - FS_LABEL/3, "第1章")
draw_box(box1_x, y1, bw1, bh, "绪论")

# 箭头 1→2
arrow_cx = box1_x + bw1/2
draw_arrow(arrow_cx, y1, arrow_cx, y1 - gap_v)

# ===== 第二行：第二章 =====
bw2 = 75*mm
y2 = y1 - gap_v - bh
box2_x = arrow_cx - bw2/2
draw_label(box2_x - 38*mm, y2 + bh/2 - FS_LABEL/3, "第2章")
draw_box(box2_x, y2, bw2, bh, "相关工作与理论基础")

# 箭头 2→虚线框
draw_arrow(arrow_cx, y2, arrow_cx, y2 - gap_v)

# ===== 虚线大框（第三章 + 第四章）=====
dbox_pad_x = 8*mm
dbox_pad_top = 8*mm
dbox_pad_bot = 8*mm

left_cx = cx - 28*mm
right_cx = cx + 44*mm

bw3 = 55*mm
y3 = y2 - gap_v - dbox_pad_top - bh_tall

# 虚线框坐标
dbox_x = left_cx - bw3/2 - dbox_pad_x
dbox_y = y3 - dbox_pad_bot
dbox_w = (right_cx + bw3/2 + dbox_pad_x) - dbox_x
dbox_h = (y2 - gap_v) - dbox_y
draw_dashed_rect(dbox_x, dbox_y, dbox_w, dbox_h)

# 章号标签（虚线框内）
draw_label(left_cx - bw3/2 + 2*mm, y3 + bh_tall + 4*mm, "第3章")
draw_label(right_cx - bw3/2 + 2*mm, y3 + bh_tall + 4*mm, "第4章")

# 第三章框
draw_box(left_cx - bw3/2, y3, bw3, bh_tall, "",
         two_lines=["基于时频状态空间模型的", "多变量时间序列预测方法"])

# 第四章框
draw_box(right_cx - bw3/2, y3, bw3, bh_tall, "",
         two_lines=["基于频域感知状态空间模型", "的预测驱动异常检测方法"])

# 技术递进箭头 3→4
arrow_y34 = y3 + bh_tall/2
draw_arrow_open(left_cx + bw3/2, arrow_y34, right_cx - bw3/2, arrow_y34)
c.setFont('Song', FS_NOTE)
c.setFillColorRGB(0.3, 0.3, 0.3)
mid_x34 = (left_cx + bw3/2 + right_cx - bw3/2) / 2
c.drawCentredString(mid_x34, arrow_y34 + 4*mm, "技术递进")

# 汇合箭头（虚线框底部→第五章）
merge_y = dbox_y
draw_arrow(arrow_cx, merge_y, arrow_cx, merge_y - gap_v)

# ===== 第四行：第五章 =====
bw5 = 60*mm
y5 = merge_y - gap_v - bh
box5_x = arrow_cx - bw5/2
draw_label(box5_x - 38*mm, y5 + bh/2 - FS_LABEL/3, "第5章")
draw_box(box5_x, y5, bw5, bh, "系统设计与实现")

# 箭头 5→6
draw_arrow(arrow_cx, y5, arrow_cx, y5 - gap_v)

# ===== 第五行：第六章 =====
bw6 = 50*mm
y6 = y5 - gap_v - bh
box6_x = arrow_cx - bw6/2
draw_label(box6_x - 38*mm, y6 + bh/2 - FS_LABEL/3, "第6章")
draw_box(box6_x, y6, bw6, bh, "总结与展望")

c.save()
print(f"PDF created: {out_path}")
print(f"Size: {os.path.getsize(out_path)} bytes")
