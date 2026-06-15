# -*- coding: utf-8 -*-
"""将论文 figures/content/ 下的 PDF 图转为高清 PNG，供 PPT 插图使用。
使用 PyMuPDF (fitz) 渲染，300 DPI。
JPG 文件直接复制。
"""
import os
import shutil
import fitz  # PyMuPDF

SRC_DIR = "figures/content"
OUT_DIR = "答辩材料/figures_png"
os.makedirs(OUT_DIR, exist_ok=True)

# 需要转换的 PDF 图（全部确认存在，避开 _old/_en 后缀）
PDF_FILES = [
    "tssm_framework.pdf",
    "tde_architecture.pdf",
    "sse_architecture.pdf",
    "tssm_radar.pdf",
    "lookback_analysis.pdf",
    "Weather_96_combined.pdf",
    "fssm_ad_architecture.pdf",
    "freq_patching_vis.pdf",
    "dual_score_vis.pdf",
    "fssm_ad_radar.pdf",
    "anomaly_detection_vis.pdf",
    "system_architecture.pdf",
]

# 需要复制的 JPG 系统截图
JPG_FILES = [
    "5_dashboard.jpg",
    "5_train_monitor.jpg",
    "5_predict.jpg",
    "5_anomaly.jpg",
]

DPI = 300
zoom = DPI / 72.0

print(f"=== PDF → PNG (DPI={DPI}) ===")
for fname in PDF_FILES:
    src = os.path.join(SRC_DIR, fname)
    if not os.path.exists(src):
        print(f"  SKIP (不存在): {src}")
        continue
    doc = fitz.open(src)
    page = doc[0]
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    out_name = fname.replace(".pdf", ".png")
    out_path = os.path.join(OUT_DIR, out_name)
    pix.save(out_path)
    size_kb = os.path.getsize(out_path) // 1024
    print(f"  {fname} → {out_name} ({pix.width}x{pix.height}, {size_kb}KB)")
    doc.close()

print(f"\n=== JPG 复制 ===")
for fname in JPG_FILES:
    src = os.path.join(SRC_DIR, fname)
    if not os.path.exists(src):
        print(f"  SKIP (不存在): {src}")
        continue
    dst = os.path.join(OUT_DIR, fname)
    shutil.copy2(src, dst)
    size_kb = os.path.getsize(dst) // 1024
    print(f"  {fname} → copied ({size_kb}KB)")

print(f"\n=== 完成 ===")
print(f"输出目录: {OUT_DIR}")
print(f"共 {len(os.listdir(OUT_DIR))} 个文件")
