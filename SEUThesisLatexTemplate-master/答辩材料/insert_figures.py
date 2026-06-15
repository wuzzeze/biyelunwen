# -*- coding: utf-8 -*-
"""
将 figures_png/ 下的图片按页插入到 output_text.pptx 中。
幻灯片尺寸: 13.33 x 7.5 英寸 (16:9)

插图策略：
- 架构图/雷达图等占页面主体区域（文字框上方或右侧空白处）
- 系统截图页用 2x2 网格布局
- 所有图片保持原始宽高比
"""
import os
from pptx import Presentation
from pptx.util import Inches, Emu
from PIL import Image

INPUT = "答辩材料/output_text.pptx"
OUTPUT = "答辩材料/output_final.pptx"
FIG_DIR = "答辩材料/figures_png"

prs = Presentation(INPUT)
slide_width = prs.slide_width   # EMU
slide_height = prs.slide_height


def add_image(slide, img_path, left_in, top_in, max_w_in, max_h_in):
    """插入图片，保持宽高比，不超过 max_w x max_h。"""
    if not os.path.exists(img_path):
        print(f"  WARNING: {img_path} not found, skip")
        return
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    # 按宽度适配
    w = max_w_in
    h = w / aspect
    if h > max_h_in:
        h = max_h_in
        w = h * aspect
    slide.shapes.add_picture(img_path, Inches(left_in), Inches(top_in),
                             Inches(w), Inches(h))
    print(f"  插入 {os.path.basename(img_path)} @ ({left_in:.1f},{top_in:.1f}) {w:.1f}x{h:.1f}in")


def fig(name):
    return os.path.join(FIG_DIR, name)


# ========== 图片插入映射 (0-indexed slide) ==========

# 页9 (idx=8): TSSM 整体架构 — tssm_framework.png
# 版式15: 左侧有大图占位区(0.7,1.5 到 5.5,6.0)，文字在右半
print("页9 TSSM架构:")
add_image(prs.slides[8], fig("tssm_framework.png"), 0.3, 1.2, 5.0, 5.0)

# 页10 (idx=9): TDE — tde_architecture.png
# 版式14: 上半区有图占位(左侧0.7~3.5)
print("页10 TDE:")
add_image(prs.slides[9], fig("tde_architecture.png"), 0.5, 1.2, 3.0, 2.8)

# 页11 (idx=10): SSE — sse_architecture.png
print("页11 SSE:")
add_image(prs.slides[10], fig("sse_architecture.png"), 0.5, 1.2, 3.0, 3.0)

# 页12 (idx=11): TSSM 主实验 — tssm_radar.png
# 版式23(条形图): 中部大空白区(约 0.9~12.5, 2.5~6.5)
print("页12 TSSM雷达:")
add_image(prs.slides[11], fig("tssm_radar.png"), 3.5, 2.2, 6.0, 4.2)

# 页13 (idx=12): TSSM 消融+回看 — lookback_analysis.png
# 版式24(柱状图): 中部空白(约 4.5~12.5, 2.5~5.0)
print("页13 TSSM回看:")
add_image(prs.slides[12], fig("lookback_analysis.png"), 4.5, 2.2, 8.0, 2.5)

# 页15 (idx=14): FSSM-AD 动机 — freq_patching_vis.png
# 版式14: 左侧图占位
print("页15 频域分片对比:")
add_image(prs.slides[14], fig("freq_patching_vis.png"), 0.3, 1.2, 3.2, 3.0)

# 页16 (idx=15): FSSM-AD 架构 — fssm_ad_architecture.png
# 版式15: 左侧大图区
print("页16 FSSM-AD架构:")
add_image(prs.slides[15], fig("fssm_ad_architecture.png"), 0.3, 1.2, 5.0, 5.0)

# 页17 (idx=16): 核心机制 — dual_score_vis.png
# 版式14: 左侧图占位
print("页17 双域评分:")
add_image(prs.slides[16], fig("dual_score_vis.png"), 0.3, 1.2, 3.2, 3.0)

# 页18 (idx=17): FSSM-AD 主实验 — fssm_ad_radar.png
# 版式23: 中部大空白
print("页18 FSSM-AD雷达:")
add_image(prs.slides[17], fig("fssm_ad_radar.png"), 3.5, 2.2, 6.0, 4.2)

# 页19 (idx=18): FSSM-AD 消融+可视化 — anomaly_detection_vis.png
# 版式24: 中部空白
print("页19 异常可视化:")
add_image(prs.slides[18], fig("anomaly_detection_vis.png"), 4.5, 2.2, 8.0, 2.5)

# 页21 (idx=20): 系统架构 — system_architecture.png
# 版式15: 左侧大图区
print("页21 系统架构:")
add_image(prs.slides[20], fig("system_architecture.png"), 0.3, 1.2, 5.0, 5.0)

# 页22 (idx=21): 系统截图 2x2 网格 — dashboard/train_monitor/predict/anomaly
# 版式13: 上半区空白(约 0.7~12.5, 1.0~3.8)
print("页22 系统截图 2x2:")
screenshots = [
    ("5_dashboard.jpg", 0.8, 1.0),
    ("5_train_monitor.jpg", 6.8, 1.0),
    ("5_predict.jpg", 0.8, 3.8),
    ("5_anomaly.jpg", 6.8, 3.8),
]
for sname, sl, st in screenshots:
    add_image(prs.slides[21], fig(sname), sl, st, 5.5, 2.6)

prs.save(OUTPUT)
print(f"\n=== 保存完成: {OUTPUT} ===")
print(f"文件大小: {os.path.getsize(OUTPUT)//1024} KB")
