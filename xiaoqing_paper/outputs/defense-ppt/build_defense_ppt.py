"""
TSSM 答辩 PPT 生成脚本
基于开题报告模板，替换文本、添加内容、插入图片
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from copy import deepcopy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKING = os.path.join(BASE_DIR, "working.pptx")
OUTPUT = os.path.join(BASE_DIR, "TSSM_defense.pptx")
FIG_DIR = os.path.join(BASE_DIR, "figures")

prs = Presentation(WORKING)

# ============================================================
# Helper functions
# ============================================================
def get_slide(idx):
    return prs.slides[idx]

def set_title(slide, text):
    """Set title placeholder text."""
    for shape in slide.shapes:
        if shape.has_text_frame:
            try:
                ph = shape.placeholder_format
                if ph is not None and ph.type is not None:
                    tf = shape.text_frame
                    for para in tf.paragraphs:
                        for run in para.runs:
                            run.text = ""
                    if tf.paragraphs:
                        if tf.paragraphs[0].runs:
                            tf.paragraphs[0].runs[0].text = text
                        else:
                            run = tf.paragraphs[0].add_run()
                            run.text = text
                    return
            except ValueError:
                continue
    # Fallback: find shape with TITLE-like content
    for shape in slide.shapes:
        if shape.has_text_frame:
            tf = shape.text_frame
            if len(tf.paragraphs) >= 1 and tf.paragraphs[0].text.strip():
                for para in tf.paragraphs:
                    for run in para.runs:
                        run.text = ""
                if tf.paragraphs[0].runs:
                    tf.paragraphs[0].runs[0].text = text
                else:
                    run = tf.paragraphs[0].add_run()
                    run.text = text
                return

def replace_shape_text(slide, shape_idx, new_text):
    """Replace text in a specific shape by visual order index."""
    text_shapes = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            text_shapes.append(shape)
    # Sort by top then left
    text_shapes.sort(key=lambda s: (s.top, s.left))
    if shape_idx < len(text_shapes):
        shape = text_shapes[shape_idx]
        tf = shape.text_frame
        for para in tf.paragraphs:
            for run in para.runs:
                run.text = ""
        if tf.paragraphs[0].runs:
            tf.paragraphs[0].runs[0].text = new_text
        else:
            run = tf.paragraphs[0].add_run()
            run.text = new_text

def add_textbox(slide, left, top, width, height, text_lines, font_size=14, bold=False, color=None, bullet=False):
    """Add a text box with multiple lines."""
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, line in enumerate(text_lines):
        if i == 0:
            para = tf.paragraphs[0]
        else:
            para = tf.add_paragraph()

        run = para.add_run()
        if isinstance(line, dict):
            run.text = line.get("text", "")
            run.font.size = Pt(line.get("font_size", font_size))
            run.font.bold = line.get("bold", bold)
            if line.get("color"):
                run.font.color.rgb = RGBColor.from_string(line["color"])
            elif color:
                run.font.color.rgb = RGBColor.from_string(color)
        else:
            run.text = line
            run.font.size = Pt(font_size)
            run.font.bold = bold
            if color:
                run.font.color.rgb = RGBColor.from_string(color)

        if bullet and i > 0:
            para.level = 0

def add_image(slide, img_path, left, top, width=None, height=None):
    """Add an image to a slide."""
    if not os.path.exists(img_path):
        print(f"  WARNING: Image not found: {img_path}")
        return
    if width and height:
        slide.shapes.add_picture(img_path, Inches(left), Inches(top), Inches(width), Inches(height))
    elif width:
        slide.shapes.add_picture(img_path, Inches(left), Inches(top), width=Inches(width))
    elif height:
        slide.shapes.add_picture(img_path, Inches(left), Inches(top), height=Inches(height))
    else:
        slide.shapes.add_picture(img_path, Inches(left), Inches(top))

def clear_all_text(slide):
    """Clear all text in a slide (except keeping shape structure)."""
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    run.text = ""

def clear_slide(slide):
    """Remove all non-placeholder shapes from a slide.
    Keeps only TITLE and SLIDE_NUMBER placeholders, removes everything else
    (tables, text boxes, auto shapes, etc.)."""
    from pptx.oxml.ns import qn
    spTree = slide.shapes._spTree
    shapes_to_remove = []
    for shape in slide.shapes:
        is_placeholder = False
        try:
            ph = shape.placeholder_format
            is_placeholder = True
        except (ValueError, AttributeError):
            pass
        if not is_placeholder:
            shapes_to_remove.append(shape)
    for shape in shapes_to_remove:
        sp = shape._element
        sp.getparent().remove(sp)

# ============================================================
# Slide 0: 封面
# ============================================================
print("Processing slide 0: 封面")
s0 = get_slide(0)
# shape-0: 标题
for shape in s0.shapes:
    if shape.has_text_frame:
        text = shape.text_frame.text.strip()
        if "优化编码" in text or "预测方法" in text:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    run.text = ""
            shape.text_frame.paragraphs[0].runs[0].text = "基于时频状态空间模型的"
            run2 = shape.text_frame.paragraphs[0].add_run()
            run2.text = "\n多变量时间序列预测方法"
            # Copy formatting from first run
            run2.font.size = shape.text_frame.paragraphs[0].runs[0].font.size
            run2.font.bold = shape.text_frame.paragraphs[0].runs[0].font.bold
            if shape.text_frame.paragraphs[0].runs[0].font.color and shape.text_frame.paragraphs[0].runs[0].font.color.theme_color:
                run2.font.color.theme_color = shape.text_frame.paragraphs[0].runs[0].font.color.theme_color
        elif "2025" in text:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if "2025" in run.text:
                        run.text = "2026/4"

# ============================================================
# Slide 1: 目录页
# ============================================================
print("Processing slide 1: 目录页")
s1 = get_slide(1)
# 目录页有8个文本shape: 4个编号(01-04) + 4个标题
chapter_titles = {
    "研究背景": "研究背景",
    "分解编码框架": "方法：TSSM",
    "通道聚类模块": "实验结果",
    "实验结果与可行性分析": "结论与展望"
}
for shape in s1.shapes:
    if shape.has_text_frame:
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                for old, new in chapter_titles.items():
                    if old in run.text:
                        run.text = new

# ============================================================
# Slide 2: 转场 - 研究背景 (保持不变)
# ============================================================
print("Processing slide 2: 转场-研究背景 (保持)")

# ============================================================
# Slide 3: 研究背景与动机
# ============================================================
print("Processing slide 3: 研究背景与动机")
s3 = get_slide(3)
clear_slide(s3)
set_title(s3, "研究背景与动机")
# 添加内容文本框
bg_content = [
    {"text": "研究问题", "font_size": 20, "bold": True, "color": "1F4E79"},
    {"text": "多变量时间序列预测需要同时建模两类关键依赖关系：", "font_size": 16, "color": "333333"},
    {"text": "• 时间依赖：捕捉序列中的趋势和季节性模式", "font_size": 15, "color": "333333"},
    {"text": "• 跨变量依赖：挖掘不同变量之间的相关性", "font_size": 15, "color": "333333"},
    {"text": "", "font_size": 10},
    {"text": "现有方法的局限", "font_size": 20, "bold": True, "color": "1F4E79"},
    {"text": "• Transformer 类方法：自注意力机制缺乏时序结构归纳偏置", "font_size": 15, "color": "333333"},
    {"text": "• 线性模型：擅长顺序依赖，但难以捕捉复杂语义模式", "font_size": 15, "color": "333333"},
    {"text": "• Channel-Independent 策略：忽略变量间的有价值信息", "font_size": 15, "color": "333333"},
    {"text": "• Channel-Dependent 策略：易引入噪声通道的不利影响", "font_size": 15, "color": "333333"},
    {"text": "", "font_size": 10},
    {"text": "本文方案", "font_size": 20, "bold": True, "color": "1F4E79"},
    {"text": "提出 TSSM（时频状态空间模型），通过双分支并行架构解耦时间依赖和跨变量依赖的建模", "font_size": 15, "color": "333333"},
]
add_textbox(s3, 1.2, 1.3, 10.5, 5.5, bg_content)

# ============================================================
# Slide 4: 转场 - 方法：TSSM
# ============================================================
print("Processing slide 4: 转场-方法")
s4 = get_slide(4)
for shape in s4.shapes:
    if shape.has_text_frame:
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                if "分解编码框架" in run.text:
                    run.text = "方法：TSSM"
                elif run.text.strip() == "PART TWO":
                    run.text = "PART TWO"

# ============================================================
# Slide 5: TSSM 整体框架
# ============================================================
print("Processing slide 5: TSSM 整体框架")
s5 = get_slide(5)
clear_slide(s5)
set_title(s5, "TSSM 整体框架")
# 添加内容文本框
s5_content = [
    {"text": "TSSM 采用双分支并行架构：", "font_size": 15, "bold": True, "color": "333333"},
    {"text": "• TDE 分支：时间分解编码器，捕捉趋势和季节性", "font_size": 14, "color": "333333"},
    {"text": "• SSE 分支：频谱相似度编码器，建模跨变量依赖", "font_size": 14, "color": "333333"},
    {"text": "• 门控融合 + Mamba SSM 建模长程依赖", "font_size": 14, "color": "333333"},
]
add_textbox(s5, 0.8, 1.3, 4.5, 3.0, s5_content)
# 插入框架图
fig_path = os.path.join(FIG_DIR, "tssm_framework.png")
add_image(s5, fig_path, 5.5, 1.5, height=5.0)

# ============================================================
# Slide 6: TDE 时间分解编码器
# ============================================================
print("Processing slide 6: TDE")
s6 = get_slide(6)
clear_slide(s6)
set_title(s6, "时间分解编码器 (TDE)")
s6_content = [
    {"text": "核心思想：序列分解 + 门控融合", "font_size": 15, "bold": True, "color": "333333"},
    {"text": "", "font_size": 6},
    {"text": "• 序列分解：将输入分解为趋势分量和季节性分量", "font_size": 13, "color": "333333"},
    {"text": "• 独立编码：分别通过线性层提取特征", "font_size": 13, "color": "333333"},
    {"text": "• 门控融合：学习自适应权重动态整合两类特征", "font_size": 13, "color": "333333"},
    {"text": "• 优势：显式建模时间维度的不同模式", "font_size": 13, "color": "333333"},
]
add_textbox(s6, 0.8, 1.3, 4.5, 3.5, s6_content)
fig_path = os.path.join(FIG_DIR, "tde_architecture.png")
add_image(s6, fig_path, 5.5, 1.5, height=5.0)

# ============================================================
# Slide 7: SSE 频谱相似度编码器
# ============================================================
print("Processing slide 7: SSE")
s7 = get_slide(7)
clear_slide(s7)
set_title(s7, "频谱相似度编码器 (SSE)")
s7_content = [
    {"text": "核心思想：频域相似度 + 稀疏聚合", "font_size": 15, "bold": True, "color": "333333"},
    {"text": "", "font_size": 6},
    {"text": "• FFT 变换：将时域信号转换到频域空间", "font_size": 13, "color": "333333"},
    {"text": "• 马氏距离：度量变量间的频谱相似度", "font_size": 13, "color": "333333"},
    {"text": "• Gumbel-Softmax：可微分的稀疏软聚合", "font_size": 13, "color": "333333"},
    {"text": "• 优势：选择性融合相关变量，过滤噪声通道", "font_size": 13, "color": "333333"},
]
add_textbox(s7, 0.8, 1.3, 4.5, 3.5, s7_content)
fig_path = os.path.join(FIG_DIR, "sse_architecture.png")
add_image(s7, fig_path, 5.5, 1.5, height=5.0)

# ============================================================
# Slide 8: 转场 - 实验结果
# ============================================================
print("Processing slide 8: 转场-实验结果")
s8 = get_slide(8)
for shape in s8.shapes:
    if shape.has_text_frame:
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                if "实验结果与可行性分析" in run.text:
                    run.text = "实验结果"
                elif run.text.strip() == "04":
                    run.text = "03"
                elif run.text.strip() == "PART FOUR":
                    run.text = "PART THREE"

# ============================================================
# Slide 9: 主实验结果
# ============================================================
print("Processing slide 9: 主实验结果")
s9 = get_slide(9)
clear_slide(s9)
set_title(s9, "主实验结果")
# 精简实验结果表格 - 用文本框展示
exp_content = [
    {"text": "7 个基准数据集 · 4 种预测长度 · 6 个基线模型对比", "font_size": 16, "bold": True, "color": "1F4E79"},
    {"text": "", "font_size": 8},
    {"text": "预测长度 96 的代表性结果（MSE↓ / MAE↓）：", "font_size": 15, "bold": True, "color": "333333"},
    {"text": "", "font_size": 6},
    {"text": "Weather:    TSSM 0.191/0.242 (最优)  vs  FITS 0.192/0.243  vs  iTransformer 0.209/0.260", "font_size": 13, "color": "333333"},
    {"text": "ETTh1:      TSSM 0.345/0.384 (最优)  vs  FITS 0.356/0.393  vs  iTransformer 0.386/0.405", "font_size": 13, "color": "333333"},
    {"text": "ECL:          TSSM 0.153/0.249 (最优)  vs  FITS 0.170/0.268  vs  iTransformer 0.178/0.270", "font_size": 13, "color": "333333"},
    {"text": "Traffic:      TSSM 0.398/0.270 (次优)  vs  FITS 0.400/0.272  vs  iTransformer 0.433/0.283", "font_size": 13, "color": "333333"},
    {"text": "ETTm2:     TSSM 0.232/0.298 (次优)  vs  FITS 0.229/0.297  vs  iTransformer 0.249/0.309", "font_size": 13, "color": "333333"},
    {"text": "", "font_size": 8},
    {"text": "关键发现：", "font_size": 16, "bold": True, "color": "1F4E79"},
    {"text": "• TSSM 在 Weather、ETTh1、ECL 等强跨变量依赖数据集上取得最优", "font_size": 14, "color": "333333"},
    {"text": "• 在弱跨变量依赖数据集上同样保持竞争力", "font_size": 14, "color": "333333"},
    {"text": "• 验证了双分支解耦架构的有效性", "font_size": 14, "color": "333333"},
]
add_textbox(s9, 1.2, 1.3, 11.0, 5.5, exp_content)

# ============================================================
# Slide 10: 消融实验
# ============================================================
print("Processing slide 10: 消融实验")
s10 = get_slide(10)
clear_slide(s10)
set_title(s10, "消融实验")
abl_content = [
    {"text": "5 个消融变体 · 4 个代表性数据集", "font_size": 16, "bold": True, "color": "1F4E79"},
    {"text": "", "font_size": 8},
    {"text": "消融实验结果（平均 MSE / MAE）：", "font_size": 15, "bold": True, "color": "333333"},
    {"text": "", "font_size": 6},
    {"text": "                        Weather        ETTh2          ETTm2         Traffic", "font_size": 13, "color": "666666"},
    {"text": "TSSM (Full)     0.228/0.267   0.363/0.395   0.267/0.323   0.410/0.280", "font_size": 13, "bold": True, "color": "C00000"},
    {"text": "w/o TDE           0.261/0.289   0.398/0.418   0.295/0.342   0.425/0.291", "font_size": 13, "color": "333333"},
    {"text": "w/o SSE            0.248/0.279   0.385/0.408   0.282/0.335   0.448/0.305", "font_size": 13, "color": "333333"},
    {"text": "w/o Gate           0.239/0.274   0.374/0.402   0.275/0.329   0.419/0.286", "font_size": 13, "color": "333333"},
    {"text": "w/o Decomp     0.252/0.283   0.390/0.412   0.288/0.338   0.418/0.284", "font_size": 13, "color": "333333"},
    {"text": "w/o Spectral    0.244/0.276   0.382/0.406   0.280/0.333   0.436/0.298", "font_size": 13, "color": "333333"},
    {"text": "", "font_size": 8},
    {"text": "关键结论：", "font_size": 16, "bold": True, "color": "1F4E79"},
    {"text": "• 移除 SSE → Traffic MSE 上升 9.3%，验证 SSE 在强跨变量依赖场景的关键作用", "font_size": 14, "color": "333333"},
    {"text": "• 移除 TDE → 所有数据集性能下降，时间维度建模是预测基础", "font_size": 14, "color": "333333"},
    {"text": "• 门控融合优于简单加法融合", "font_size": 14, "color": "333333"},
]
add_textbox(s10, 1.2, 1.3, 11.0, 5.8, abl_content)

# ============================================================
# Slide 11: 可视化对比 - Weather
# ============================================================
print("Processing slide 11: 可视化-Weather")
s11 = get_slide(11)
clear_slide(s11)
set_title(s11, "预测可视化：Weather 数据集（预测长度 96）")
models = ["TSSM", "iTransformer", "PatchTST", "TimeMixer", "FITS", "DLinear"]
# 2行3列排列
for i, model in enumerate(models):
    row = i // 3
    col = i % 3
    x = 0.8 + col * 3.9
    y = 1.4 + row * 2.8
    fig_path = os.path.join(FIG_DIR, f"Weather_96_{model}.png")
    add_image(s11, fig_path, x, y, width=3.6, height=2.4)
    # 添加模型名称标签
    add_textbox(s11, x, y + 2.4, 3.6, 0.3,
                [{"text": model, "font_size": 11, "bold": True if model == "TSSM" else False,
                  "color": "C00000" if model == "TSSM" else "333333"}])

# ============================================================
# Slide 12: 可视化对比 - ETTh2
# ============================================================
print("Processing slide 12: 可视化-ETTh2")
s12 = get_slide(12)
clear_slide(s12)
set_title(s12, "预测可视化：ETTh2 数据集（预测长度 96）")
for i, model in enumerate(models):
    row = i // 3
    col = i % 3
    x = 0.8 + col * 3.9
    y = 1.4 + row * 2.8
    fig_path = os.path.join(FIG_DIR, f"ETTh2_96_{model}.png")
    add_image(s12, fig_path, x, y, width=3.6, height=2.4)
    add_textbox(s12, x, y + 2.4, 3.6, 0.3,
                [{"text": model, "font_size": 11, "bold": True if model == "TSSM" else False,
                  "color": "C00000" if model == "TSSM" else "333333"}])

# ============================================================
# Slide 13: 可视化对比 - Traffic
# ============================================================
print("Processing slide 13: 可视化-Traffic")
s13 = get_slide(13)
clear_slide(s13)
set_title(s13, "预测可视化：Traffic 数据集（预测长度 96）")
for i, model in enumerate(models):
    row = i // 3
    col = i % 3
    x = 0.8 + col * 3.9
    y = 1.4 + row * 2.8
    fig_path = os.path.join(FIG_DIR, f"Traffic_96_{model}.png")
    add_image(s13, fig_path, x, y, width=3.6, height=2.4)
    add_textbox(s13, x, y + 2.4, 3.6, 0.3,
                [{"text": model, "font_size": 11, "bold": True if model == "TSSM" else False,
                  "color": "C00000" if model == "TSSM" else "333333"}])

# ============================================================
# Slide 14: 结论与展望
# ============================================================
print("Processing slide 14: 结论与展望")
s14 = get_slide(14)
clear_slide(s14)
set_title(s14, "结论与展望")
conclusion_content = [
    {"text": "主要贡献", "font_size": 20, "bold": True, "color": "1F4E79"},
    {"text": "", "font_size": 6},
    {"text": "1. 提出 TSSM 双分支并行架构，解耦时间依赖和跨变量依赖的建模", "font_size": 15, "color": "333333"},
    {"text": "2. 设计 TDE 通过序列分解和门控融合捕捉趋势与季节性模式", "font_size": 15, "color": "333333"},
    {"text": "3. 设计 SSE 基于频谱相似度和 Gumbel-Softmax 实现可微分稀疏聚合", "font_size": 15, "color": "333333"},
    {"text": "4. 引入 Mamba 选择性 SSM 建模长程依赖，兼顾效率与性能", "font_size": 15, "color": "333333"},
    {"text": "5. 在 7 个基准数据集上验证了 TSSM 的有效性", "font_size": 15, "color": "333333"},
    {"text": "", "font_size": 10},
    {"text": "未来工作", "font_size": 20, "bold": True, "color": "1F4E79"},
    {"text": "", "font_size": 6},
    {"text": "• 探索更高效的跨变量依赖建模机制（如图神经网络）", "font_size": 15, "color": "333333"},
    {"text": "• 扩展到时间序列分类、异常检测等更多分析任务", "font_size": 15, "color": "333333"},
    {"text": "• 研究超长序列和超大规模变量场景下的可扩展性", "font_size": 15, "color": "333333"},
]
add_textbox(s14, 1.2, 1.3, 10.5, 5.5, conclusion_content)

# ============================================================
# Slide 15: 结束页
# ============================================================
print("Processing slide 15: 结束页")
s15 = get_slide(15)
for shape in s15.shapes:
    if shape.has_text_frame:
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                if "请专家评委批评指正" in run.text:
                    run.text = "谢谢各位老师！\n请批评指正"
                elif "2025" in run.text:
                    run.text = "2026/4"

# ============================================================
# Save
# ============================================================
print(f"\nSaving to: {OUTPUT}")
prs.save(OUTPUT)
print("Done! Defense PPT generated successfully.")
print(f"Total slides: {len(prs.slides)}")
