# -*- coding: utf-8 -*-
"""
清理 working.pptx 中模板自带的示例图片（PICTURE 类型）和空图片占位符。
这些图与答辩内容无关，会与后续插入的内容图重叠。
保留：装饰性图形（GROUP/AUTO_SHAPE/LINE）、文本框、版式结构。

生成 working_clean.pptx，供后续 replace + insert 使用。
"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

INPUT = "答辩材料/working.pptx"
OUTPUT = "答辩材料/working_clean.pptx"

prs = Presentation(INPUT)

removed_total = 0
for idx, slide in enumerate(prs.slides):
    to_remove = []
    for shape in slide.shapes:
        st = shape.shape_type
        # 删除 PICTURE 类型的模板示例图
        if st == MSO_SHAPE_TYPE.PICTURE:
            to_remove.append(shape)
        # 删除空的图片占位符（PLACEHOLDER 且是图片类占位符且无文字）
        elif st == MSO_SHAPE_TYPE.PLACEHOLDER:
            try:
                ph_type = shape.placeholder_format.type
                # PICTURE=18, OBJECT=7 等图片/对象占位符
                ph_name = str(ph_type)
                is_pic_ph = "PICTURE" in ph_name or "OBJECT" in ph_name or "BITMAP" in ph_name
                has_text = shape.has_text_frame and shape.text_frame.text.strip()
                if is_pic_ph and not has_text:
                    to_remove.append(shape)
            except Exception:
                pass

    for shape in to_remove:
        sp = shape._element
        sp.getparent().remove(sp)
        removed_total += 1
    if to_remove:
        names = [s.name for s in to_remove]
        print(f"页{idx+1}: 删除 {len(to_remove)} 个模板图元素 -> {names}")

prs.save(OUTPUT)
print(f"\n共删除 {removed_total} 个模板图元素")
print(f"保存到: {OUTPUT}")
