from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# 设置默认字体
style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# 标题
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('论文修改情况说明')
run.bold = True
run.font.size = Pt(16)
run.font.name = '黑体'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

doc.add_paragraph()

# 开头说明
intro = doc.add_paragraph()
intro.paragraph_format.first_line_indent = Cm(0.74)
intro.paragraph_format.line_spacing = 1.5
run = intro.add_run('感谢两位评阅专家对本文的认真审阅和宝贵意见。针对评阅意见中指出的问题，本文已逐一进行了修改和完善，具体修改情况如下。')
run.font.name = '宋体'
run.font.size = Pt(12)
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ===== 评阅人1 =====
h1 = doc.add_heading('', level=2)
run = h1.add_run('一、评阅人1的意见及修改')
run.bold = True
run.font.size = Pt(14)
run.font.name = '黑体'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

# 意见1
items = [
    {
        'opinion': '意见1：对于选取状态空间框架适配本文研究问题的内在机理探讨不足，方法选取与研究场景的适配性论证可以进一步深化。',
        'response': '已在第3.1节"研究动机"中新增了一段SSM框架选型的内在机理论证，从三个方面阐明了选择状态空间模型的合理性：（1）SSM的线性复杂度O(L)相比Transformer的O(L²)在长序列场景下具有效率优势；（2）Mamba的选择性参数化机制与时间序列中信息密度不均匀分布的特性高度匹配；（3）SSM的递推扫描方向可灵活配置，为本文TDE/SSE双分支解耦架构提供了天然的结构支撑。'
    },
    {
        'opinion': '意见2：频谱相似度编码器与现有通道注意力、变量注意力机制的本质区别有待进一步明确论证。',
        'response': '已在第3.2.3节频谱相似度编码器的末尾新增了与现有注意力机制的对比论证，从三个层面阐明了本质区别：（1）SSE在频域空间中度量相似性，相比时域注意力更稳定且具有物理可解释性；（2）SSE通过Gumbel-Softmax采样实现稀疏的"选择性聚合"，而非传统注意力的"全局加权"；（3）SSE的可学习马氏距离矩阵能够自适应地学习任务相关的频域度量空间，提供了比固定点积函数更强的表达能力。'
    },
    {
        'opinion': '意见3：未充分说明方法从预测任务迁移至异常检测任务的必要性与合理性，缺少系统性论证。',
        'response': '已在第4.1节"研究动机"中新增了一段系统性论证，从三个方面阐明了迁移的合理性：（1）预测驱动的异常检测本质上是预测问题，TSSM的序列建模能力为异常检测提供了坚实的预测基础；（2）频域能量分布对异常模式具有独特的鉴别力，正常数据的频域结构稳定而异常事件会导致显著的频域偏移；（3）Mamba的选择性机制在面对未见过的异常模式时会自然放大预测误差，增强检测灵敏度。'
    }
]

for item in items:
    p_op = doc.add_paragraph()
    p_op.paragraph_format.first_line_indent = Cm(0.74)
    p_op.paragraph_format.line_spacing = 1.5
    run = p_op.add_run(item['opinion'])
    run.bold = True
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    p_rsp = doc.add_paragraph()
    p_rsp.paragraph_format.first_line_indent = Cm(0.74)
    p_rsp.paragraph_format.line_spacing = 1.5
    run = p_rsp.add_run('修改说明：')
    run.bold = True
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run = p_rsp.add_run(item['response'])
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ===== 评阅人2 =====
h2 = doc.add_heading('', level=2)
run = h2.add_run('二、评阅人2的意见及修改')
run.bold = True
run.font.size = Pt(14)
run.font.name = '黑体'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

items2 = [
    {
        'opinion': '意见1：建议统一图3-1、3-2中的英文字体字号。',
        'response': '已重新绘制图3-1（TSSM整体框架图）、图3-2（TDE结构图）、图3-3（SSE结构图）和图4-1（FSSM-AD架构图），统一了图中英文标注的字体和字号。'
    },
    {
        'opinion': '意见2：频谱相似度编码器中的温度缩放因子τs，建议补充具体取值及考虑。',
        'response': '已在第3.2.3节中补充了τs的具体取值（τs = 10.0）及设计考虑：过小的温度值会导致相似度分布退化为近似独热编码，过大的温度值则使分布趋于均匀失去区分能力，τs = 10.0在验证集调参实验中取得了稳定的性能表现。'
    },
    {
        'opinion': '意见3：对于可学习的门控向量Wg，如何学习及变化的，建议补充说明。',
        'response': '已在第3.2节门控融合部分补充了Wg的学习机制说明：Wg和bg在端到端训练过程中通过反向传播与预测损失函数联合优化；门控向量G的每个元素取值在(0,1)之间，控制时间分支与变量分支的融合比例，能够自适应地适应不同数据集的特性。'
    }
]

for item in items2:
    p_op = doc.add_paragraph()
    p_op.paragraph_format.first_line_indent = Cm(0.74)
    p_op.paragraph_format.line_spacing = 1.5
    run = p_op.add_run(item['opinion'])
    run.bold = True
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    p_rsp = doc.add_paragraph()
    p_rsp.paragraph_format.first_line_indent = Cm(0.74)
    p_rsp.paragraph_format.line_spacing = 1.5
    run = p_rsp.add_run('修改说明：')
    run.bold = True
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run = p_rsp.add_run(item['response'])
    run.font.name = '宋体'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# 保存
output_path = '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/论文修改情况说明.docx'
doc.save(output_path)
print(f'已保存到: {output_path}')
