# -*- coding: utf-8 -*-
"""
将第4页研究背景的两张概念示意图插入到 答辩PPT.pptx 的图框位置。
左框(应用价值): bg_mts.png        -> 版式 PICTURE 占位 idx12 区域 (L0.79 T1.68)
右框(两大任务): bg_two_tasks.png  -> 版式 PICTURE 占位 idx13 区域 (L10.34 T4.41)
图片保持宽高比，居中对齐到目标矩形区域。
"""
import os
from pptx import Presentation
from pptx.util import Inches
from PIL import Image

PPTX = "答辩PPT.pptx"
FIG_DIR = "figures"

prs = Presentation(PPTX)
slide = prs.slides[3]


def add_image_in_box(slide, img_path, box_l, box_t, box_w, box_h):
    """将图片等比缩放后居中放入 (box_l,box_t,box_w,box_h) 矩形(英寸)。"""
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    w = box_w
    h = w / aspect
    if h > box_h:
        h = box_h
        w = h * aspect
    left = box_l + (box_w - w) / 2
    top = box_t + (box_h - h) / 2
    slide.shapes.add_picture(img_path, Inches(left), Inches(top),
                             Inches(w), Inches(h))
    print(f"  插入 {os.path.basename(img_path)} @ ({left:.2f},{top:.2f}) {w:.2f}x{h:.2f}in")


# 左框: 应用价值 — 多变量波形图。标题在 L3.55，左侧留给图。
# 目标矩形: 标题左侧空白区，略大于版式占位框
print("第4页 左框(应用价值): bg_mts.png")
add_image_in_box(slide, os.path.join(FIG_DIR, "bg_mts.png"),
                 box_l=0.55, box_t=1.70, box_w=2.85, box_h=2.95)

# 右框: 两大核心任务 — 预测vs异常对比图。标题在 L6.72，右侧留给图。
print("第4页 右框(两大核心任务): bg_two_tasks.png")
add_image_in_box(slide, os.path.join(FIG_DIR, "bg_two_tasks.png"),
                 box_l=9.85, box_t=4.42, box_w=2.95, box_h=1.95)

prs.save(PPTX)
print(f"\n=== 已保存: {PPTX} ===")
print(f"文件大小: {os.path.getsize(PPTX)//1024} KB")
