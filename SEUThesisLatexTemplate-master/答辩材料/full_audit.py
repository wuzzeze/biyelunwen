# -*- coding: utf-8 -*-
"""全面审计 答辩PPT.pptx 各页所有视觉元素，找出可能与内容无关的图/图形。
检查：PICTURE、带图片填充的形状、空占位符、超大遮挡元素。
"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

prs = Presentation("答辩材料/答辩PPT.pptx")
EMU = 914400.0
SW = prs.slide_width / EMU
SH = prs.slide_height / EMU


def has_picture_fill(shape):
    """检查 shape 是否有图片填充(blipFill)。"""
    try:
        spPr = shape._element.spPr
        if spPr is None:
            return False
        ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        return spPr.find(f"{ns}blipFill") is not None
    except Exception:
        return False


print(f"画布尺寸: {SW:.1f} x {SH:.1f} in\n")
for idx, slide in enumerate(prs.slides):
    findings = []
    for shape in slide.shapes:
        st = shape.shape_type
        l = (shape.left or 0) / EMU
        t = (shape.top or 0) / EMU
        w = (shape.width or 0) / EMU
        h = (shape.height or 0) / EMU
        txt = shape.text_frame.text.strip()[:18] if shape.has_text_frame else ""
        area_ratio = (w * h) / (SW * SH) if SW * SH > 0 else 0

        is_pic = (st == MSO_SHAPE_TYPE.PICTURE)
        pic_fill = has_picture_fill(shape)
        # 超大元素(占画布>50%)且非文本 -> 可疑遮挡
        big_blocker = area_ratio > 0.5 and not txt

        if is_pic:
            findings.append(f"  [PICTURE] '{shape.name}' ({l:.1f},{t:.1f} {w:.1f}x{h:.1f}) area={area_ratio:.0%}")
        elif pic_fill and not is_pic:
            findings.append(f"  [图片填充形状] '{shape.name}' ({l:.1f},{t:.1f} {w:.1f}x{h:.1f}) area={area_ratio:.0%}")
        elif big_blocker:
            findings.append(f"  [超大无文字元素] {st} '{shape.name}' ({l:.1f},{t:.1f} {w:.1f}x{h:.1f}) area={area_ratio:.0%}")

    if findings:
        print(f"页{idx+1}:")
        for f in findings:
            print(f)
