# -*- coding: utf-8 -*-
"""检查 working.pptx 各页所有非文本 shape（模板装饰图/示例图/图形）。"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

prs = Presentation("答辩材料/working.pptx")
EMU = 914400.0

print("=== working.pptx 各页所有 shape 类型统计 ===")
for idx, slide in enumerate(prs.slides):
    shapes_info = []
    for shape in slide.shapes:
        st = shape.shape_type
        has_text = shape.has_text_frame and shape.text_frame.text.strip()
        l = (shape.left or 0) / EMU
        t = (shape.top or 0) / EMU
        w = (shape.width or 0) / EMU
        h = (shape.height or 0) / EMU
        # 只关注非文本的 shape（图片、图形、占位符背景等）
        txt = shape.text_frame.text.strip()[:20] if shape.has_text_frame else ""
        shapes_info.append((str(st), shape.name, l, t, w, h, txt))
    print(f"\n页{idx+1} (slide-{idx}): {len(shapes_info)} shapes")
    for st, name, l, t, w, h, txt in shapes_info:
        flag = "TEXT" if txt else "----"
        print(f"  [{flag}] {st:30s} '{name[:25]}' ({l:.1f},{t:.1f} {w:.1f}x{h:.1f}) {txt}")
