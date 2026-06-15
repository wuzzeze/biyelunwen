# -*- coding: utf-8 -*-
"""检查 working.pptx 各页的图片元素（模板自带的装饰图/示例图）。
区分：模板继承的图片 vs 后续要插入的内容图。
"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

# 检查 working.pptx（仅文本替换前的模板重排结果，图片均为模板自带）
prs = Presentation("答辩材料/working.pptx")
EMU = 914400.0

print("=== working.pptx 各页图片元素（模板自带）===")
total = 0
for idx, slide in enumerate(prs.slides):
    pics = []
    for shape in slide.shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            l = shape.left / EMU if shape.left is not None else 0
            t = shape.top / EMU if shape.top is not None else 0
            w = shape.width / EMU if shape.width is not None else 0
            h = shape.height / EMU if shape.height is not None else 0
            pics.append((shape.shape_id, shape.name, l, t, w, h))
    if pics:
        print(f"\n页{idx+1} (slide-{idx}): {len(pics)}张图")
        for sid, name, l, t, w, h in pics:
            print(f"  id={sid} '{name}' pos=({l:.1f},{t:.1f}) size=({w:.1f}x{h:.1f})")
        total += len(pics)

print(f"\n模板自带图片总数: {total}")
