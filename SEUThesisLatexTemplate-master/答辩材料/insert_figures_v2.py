# -*- coding: utf-8 -*-
"""
将16张图片插入 output_text_v2.pptx 各页，输出 output_fig_v2.pptx。
- 图文搭配页(8/9/10/12/15/18/20): 删除PICTURE占位符, 架构图插到右侧区域
- 图表页(11/17): 删除TABLE占位, 雷达图插到右侧
- 研究背景页(3): 两概念图插到左右正文下方
- 系统截图页(21): 删除模板设备框group, 2x2网格插4张截图
所有图片保持宽高比, 居中于目标矩形。
"""
import os
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.shapes import MSO_SHAPE_TYPE
from PIL import Image

INPUT = "output_text_v2.pptx"
OUTPUT = "output_fig_v2.pptx"
FIG = "figures_png"
FIG2 = "figures"

prs = Presentation(INPUT)


def img_path(name, d=FIG):
    return os.path.join(d, name)


def add_image_in_box(slide, path, box_l, box_t, box_w, box_h):
    if not os.path.exists(path):
        print(f"  WARN {path} 不存在")
        return
    with Image.open(path) as im:
        iw, ih = im.size
    aspect = iw / ih
    w = box_w
    h = w / aspect
    if h > box_h:
        h = box_h
        w = h * aspect
    left = box_l + (box_w - w) / 2
    top = box_t + (box_h - h) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))
    print(f"  插入 {os.path.basename(path)} @ ({left:.2f},{top:.2f}) {w:.2f}x{h:.2f}")


def remove_shape(shape):
    shape._element.getparent().remove(shape._element)


def find_pictures(slide):
    """返回顶层及一层GROUP内的PICTURE shape列表(连同其容器)。"""
    pics = []
    for sh in slide.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            pics.append(sh)
    return pics


def remove_placeholder_pictures(slide):
    """删除幻灯片上的PICTURE占位符(模板示例图/空图)。"""
    to_del = []
    for sh in slide.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            to_del.append(sh)
    for sh in to_del:
        remove_shape(sh)
    return len(to_del)


def remove_tables(slide):
    to_del = []
    for sh in slide.shapes:
        if sh.has_table:
            to_del.append(sh)
    for sh in to_del:
        remove_shape(sh)
    return len(to_del)


def remove_groups_with_pictures(slide):
    """删除包含PICTURE的GROUP(模板设备框)。"""
    to_del = []
    for sh in slide.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            has_pic = any(c.shape_type == MSO_SHAPE_TYPE.PICTURE for c in sh.shapes)
            if has_pic:
                to_del.append(sh)
    for sh in to_del:
        remove_shape(sh)
    return len(to_del)


# ===== 图文搭配页: 架构图 (右侧区域 L7.4 T1.7 W5.2 H4.6) =====
ARCH_PAGES = {
    8: "tssm_framework.png",
    9: "tde_architecture.png",
    10: "sse_architecture.png",
    12: "lookback_analysis.png",
    15: "fssm_ad_architecture.png",
    18: "anomaly_detection_vis.png",
    20: "system_architecture.png",
}
for idx, fname in ARCH_PAGES.items():
    s = prs.slides[idx]
    n = remove_placeholder_pictures(s)
    # 缩窄正文框(shape3)右边界, 避免与右侧架构图重叠
    body = list(s.shapes)[3]
    if body.has_text_frame:
        body.width = Inches(5.90)
    print(f"页{idx} 图文: 删除{n}个占位图, 缩窄正文框, 插入{fname}")
    add_image_in_box(s, img_path(fname), 7.20, 1.75, 5.40, 4.60)

# ===== 图表页: 雷达图 (删TABLE, 放右侧 L6.2 T1.4 W6.4 H4.4) =====
CHART_PAGES = {
    11: "tssm_radar.png",
    17: "fssm_ad_radar.png",
}
for idx, fname in CHART_PAGES.items():
    s = prs.slides[idx]
    nt = remove_tables(s)
    print(f"页{idx} 图表: 删除{nt}个表格, 插入{fname}")
    add_image_in_box(s, img_path(fname), 6.20, 1.40, 6.40, 4.30)

# ===== 研究背景页3: 两概念图 (两对比版式, 删占位图, 图放左右下方) =====
s = prs.slides[3]
n = remove_placeholder_pictures(s)
print(f"页3 研究背景: 删除{n}个占位图, 插入两概念图")
# 左对比框正文在 L1.27 T2.55 W3.23, 图放其下方 T4.3
add_image_in_box(s, img_path("bg_mts.png", FIG2), 1.10, 4.40, 3.60, 2.10)
add_image_in_box(s, img_path("bg_two_tasks.png", FIG2), 8.60, 4.45, 3.70, 1.95)

# ===== 核心机制页16: 左右内容框下方各补一张机制可视化图 =====
s = prs.slides[16]
# 缩短左右文本框(s5/s6)高度, 下方留图
sh5 = list(s.shapes)[5]
sh6 = list(s.shapes)[6]
sh5.height = Inches(2.30)
sh6.height = Inches(2.30)
print("页16 核心机制: 补充2张机制可视化图")
add_image_in_box(s, img_path("freq_patching_vis.png"), 1.10, 4.95, 3.60, 1.45)
add_image_in_box(s, img_path("dual_score_vis.png"), 8.65, 4.95, 3.60, 1.45)

# ===== 系统截图页21: 删设备框group, 2x2网格 4张截图 =====
s = prs.slides[21]
ng = remove_groups_with_pictures(s)
np_ = remove_placeholder_pictures(s)
print(f"页21 系统截图: 删除{ng}个设备框group + {np_}个占位图, 2x2插入4张截图")
shots = [
    ("5_dashboard.jpg", 0.80, 1.30),
    ("5_train_monitor.jpg", 6.85, 1.30),
    ("5_predict.jpg", 0.80, 4.05),
    ("5_anomaly.jpg", 6.85, 4.05),
]
for sname, sl, st in shots:
    add_image_in_box(s, img_path(sname), sl, st, 5.65, 2.55)

prs.save(OUTPUT)
print(f"\n=== 保存: {OUTPUT} ({os.path.getsize(OUTPUT)//1024} KB) ===")
