#!/usr/bin/env python3
"""生成学术报告 PDF"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# 尝试注册中文字体
font_paths = [
    ("/System/Library/Fonts/STHeiti Medium.ttc", "STHeiti"),
    ("/System/Library/Fonts/PingFang.ttc", "PingFang"),
    ("/System/Library/Fonts/Supplemental/Songti.ttc", "Songti"),
    ("/Library/Fonts/Arial Unicode.ttf", "ArialUnicode"),
]

cn_font = "Helvetica"
cn_font_bold = "Helvetica-Bold"

for path, name in font_paths:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
            cn_font = name
            cn_font_bold = name
            print(f"使用字体: {name}")
            break
        except Exception as e:
            continue

# 如果上面都失败，尝试 reportlab 自带的 CID 字体
if cn_font == "Helvetica":
    try:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        cn_font = 'STSong-Light'
        cn_font_bold = 'STSong-Light'
        print("使用 CID 字体: STSong-Light")
    except Exception:
        print("警告: 未找到中文字体，中文可能无法正常显示")

output_path = "/Users/wuziao/PycharmProjects/SAMBA/学术报告_基于时频状态空间模型的多变量时间序列预测方法.pdf"

doc = SimpleDocTemplate(
    output_path,
    pagesize=A4,
    topMargin=2.5*cm,
    bottomMargin=2.5*cm,
    leftMargin=2.5*cm,
    rightMargin=2.5*cm,
)

# 样式定义
title_style = ParagraphStyle(
    'Title', fontName=cn_font_bold, fontSize=16, leading=24,
    alignment=TA_CENTER, spaceAfter=12,
)
author_style = ParagraphStyle(
    'Author', fontName=cn_font, fontSize=12, leading=18,
    alignment=TA_CENTER, spaceAfter=6,
)
heading_style = ParagraphStyle(
    'Heading', fontName=cn_font_bold, fontSize=13, leading=20,
    spaceBefore=14, spaceAfter=8, alignment=TA_LEFT,
)
body_style = ParagraphStyle(
    'Body', fontName=cn_font, fontSize=11, leading=18,
    alignment=TA_JUSTIFY, firstLineIndent=22, spaceAfter=6,
)
body_no_indent = ParagraphStyle(
    'BodyNoIndent', fontName=cn_font, fontSize=11, leading=18,
    alignment=TA_JUSTIFY, spaceAfter=4,
)

story = []

# 标题
story.append(Paragraph("学术报告", title_style))
story.append(Spacer(1, 6))
story.append(Paragraph("基于时频状态空间模型的多变量时间序列预测方法", title_style))
story.append(Spacer(1, 12))

# 一、研究背景与意义
story.append(Paragraph("一、研究背景与意义", heading_style))
story.append(Paragraph(
    "多变量时间序列预测旨在根据历史观测数据预测多个相关变量的未来值，在气象预报、能源管理、交通流量预测和金融分析等领域具有广泛应用。"
    "近年来，基于Transformer的模型凭借自注意力机制在长程依赖建模方面取得了显著进展，但在建模多变量时间序列中的两类关键依赖关系时仍面临挑战："
    "（1）时间依赖，即序列在时间维度上的顺序结构和语义模式；"
    "（2）跨变量依赖，即不同变量之间复杂且动态变化的交互关系。"
    "现有方法往往采用单一架构同时处理两个维度，难以充分发挥各维度的特性，且不当处理可能引入噪声并降低预测性能。"
    "与此同时，状态空间模型（SSM）因其线性时间复杂度和卓越的长程依赖建模能力受到关注，但直接应用于多变量场景时对跨变量依赖的建模能力仍显不足。",
    body_style
))

# 二、研究内容与方法
story.append(Paragraph("二、研究内容与方法", heading_style))
story.append(Paragraph(
    "本文提出时频状态空间模型（TSSM），采用双分支并行架构将时间依赖建模和跨变量依赖建模显式解耦。模型包含两个核心组件：",
    body_style
))
story.append(Paragraph(
    "（1）时间分解编码器（TDE）：通过移动平均将输入序列分解为趋势和季节性两个子序列，分别通过独立编码路径提取特征，"
    "经门控融合机制自适应整合后，送入Mamba选择性状态空间模型沿时间维度进行选择性扫描，建模长程时间依赖。",
    body_style
))
story.append(Paragraph(
    "（2）频谱相似度编码器（SSE）：对每个变量进行快速傅里叶变换获取频谱表示，基于可学习的马氏距离度量计算变量间的频谱相似度，"
    "通过Gumbel-Softmax采样生成稀疏软掩码，实现可微分的选择性跨变量聚合，有效过滤噪声通道的不利影响。",
    body_style
))
story.append(Paragraph(
    "两分支输出通过门控融合机制动态整合，最终由预测头映射到目标预测长度。整个模型采用Mamba作为骨干网络，具有线性时间复杂度O(L)，在长序列场景下具有显著的效率优势。",
    body_style
))

# 三、实验结果
story.append(Paragraph("三、实验结果", heading_style))
story.append(Paragraph(
    "在Weather、ETTh1、ETTh2、ETTm1、ETTm2、ECL和Traffic共7个公开基准数据集上进行了广泛实验，涵盖气象、电力和交通三个领域。"
    "实验结果表明，TSSM在多数场景下取得了最优或次优性能。在强跨变量依赖的Weather（21变量）、ECL（321变量）和Traffic（862变量）数据集上优势尤为明显，"
    "验证了SSE分支在捕捉变量间关系方面的有效性。",
    body_style
))
story.append(Paragraph(
    "消融实验验证了各组件的贡献：移除TDE分支导致所有数据集性能下降，说明时间维度建模是预测任务的基础；"
    "移除SSE分支后Traffic数据集MSE上升9.3%，验证了SSE在强跨变量依赖场景下的关键作用；"
    "门控融合机制优于简单加法融合；序列分解和频谱相似度模块均对性能有正向贡献。",
    body_style
))

# 四、主要创新点
story.append(Paragraph("四、主要创新点", heading_style))
story.append(Paragraph(
    "（1）提出双分支并行架构，将时间依赖建模和跨变量依赖建模显式解耦，有效减少两个维度之间的相互干扰。",
    body_style
))
story.append(Paragraph(
    "（2）设计频谱相似度编码器，基于快速傅里叶变换和可学习的马氏距离度量计算变量间的频谱相似度，利用Gumbel-Softmax稀疏聚合机制选择性融合相关变量信息。",
    body_style
))
story.append(Paragraph(
    "（3）设计时间分解编码器，通过序列分解显式分离趋势和季节性成分，结合门控融合机制和Mamba选择性状态空间模型捕捉长程时间依赖。",
    body_style
))

# 五、结论与展望
story.append(Paragraph("五、结论与展望", heading_style))
story.append(Paragraph(
    "本文提出的TSSM模型通过双分支解耦架构有效建模了多变量时间序列中的时间依赖和跨变量依赖，在7个基准数据集上验证了方法的有效性。"
    "未来工作将探索结合图神经网络动态构建变量关系图、将模型扩展到时间序列分类和异常检测等更多分析任务，以及研究模型在超长序列和超大规模变量场景下的可扩展性。",
    body_style
))

doc.build(story)
print(f"PDF 已生成: {output_path}")
