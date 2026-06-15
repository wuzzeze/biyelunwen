#!/usr/bin/env python3
"""
生成精简版 tex（仅含表格）和严格三线表格式的 Word 文件。
主实验表为一个完整大表（按预测长度分组），消融实验表保持不变。
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import copy

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# 数据定义
# ============================================================

DATASETS = ["Weather", "ETTh1", "ETTh2", "ETTm1", "ETTm2", "ECL", "Traffic"]
MODELS = ["iTransformer", "PatchTST", "Crossformer", "DLinear", "TimesNet", "FITS", "TSSM"]
METRICS = ["MSE", "MAE"]

# 主实验数据：data[pred_len][model][dataset] = (MSE, MAE)
# 同时记录最优(red/bold)和次优(blue/underline)标记
DATA = {
    96: {
        "iTransformer": [(0.174, 0.214), (0.386, 0.405), (0.340, 0.374), (0.334, 0.368), (0.180, 0.264), (0.148, 0.240), (0.395, 0.268)],
        "PatchTST":     [(0.177, 0.218), (0.414, 0.419), (0.340, 0.374), (0.329, 0.367), (0.175, 0.259), (0.181, 0.270), (0.462, 0.295)],
        "Crossformer":  [(0.158, 0.230), (0.423, 0.448), (0.745, 0.584), (0.404, 0.426), (0.287, 0.366), (0.219, 0.314), (0.522, 0.290)],
        "DLinear":      [(0.196, 0.255), (0.386, 0.400), (0.337, 0.386), (0.345, 0.372), (0.193, 0.292), (0.167, 0.260), (0.625, 0.383)],
        "TimesNet":     [(0.172, 0.220), (0.384, 0.402), (0.340, 0.374), (0.338, 0.375), (0.187, 0.267), (0.168, 0.272), (0.593, 0.321)],
        "FITS":         [(0.152, 0.199), (0.376, 0.397), (0.281, 0.338), (0.308, 0.351), (0.170, 0.259), (0.138, 0.236), (0.372, 0.259)],
        "TSSM":         [(0.149, 0.196), (0.375, 0.396), (0.290, 0.345), (0.312, 0.355), (0.168, 0.256), (0.140, 0.238), (0.375, 0.261)],
    },
    192: {
        "iTransformer": [(0.221, 0.254), (0.425, 0.430), (0.380, 0.400), (0.377, 0.391), (0.250, 0.309), (0.162, 0.253), (0.417, 0.276)],
        "PatchTST":     [(0.225, 0.259), (0.460, 0.446), (0.388, 0.400), (0.367, 0.385), (0.241, 0.302), (0.188, 0.274), (0.466, 0.296)],
        "Crossformer":  [(0.206, 0.277), (0.513, 0.491), (0.877, 0.656), (0.450, 0.451), (0.414, 0.492), (0.231, 0.322), (0.530, 0.293)],
        "DLinear":      [(0.237, 0.296), (0.443, 0.436), (0.383, 0.418), (0.380, 0.389), (0.284, 0.362), (0.184, 0.289), (0.598, 0.370)],
        "TimesNet":     [(0.219, 0.261), (0.429, 0.429), (0.402, 0.414), (0.374, 0.387), (0.249, 0.309), (0.201, 0.315), (0.617, 0.336)],
        "FITS":         [(0.192, 0.243), (0.416, 0.429), (0.356, 0.393), (0.343, 0.370), (0.229, 0.297), (0.170, 0.268), (0.400, 0.272)],
        "TSSM":         [(0.191, 0.242), (0.425, 0.430), (0.345, 0.384), (0.355, 0.378), (0.232, 0.298), (0.153, 0.249), (0.398, 0.270)],
    },
    336: {
        "iTransformer": [(0.278, 0.296), (0.500, 0.488), (0.428, 0.432), (0.426, 0.420), (0.311, 0.348), (0.178, 0.269), (0.433, 0.283)],
        "PatchTST":     [(0.278, 0.297), (0.514, 0.497), (0.426, 0.433), (0.399, 0.410), (0.305, 0.343), (0.204, 0.293), (0.482, 0.304)],
        "Crossformer":  [(0.272, 0.335), (0.570, 0.556), (1.043, 0.731), (0.532, 0.515), (0.597, 0.542), (0.246, 0.337), (0.558, 0.305)],
        "DLinear":      [(0.283, 0.335), (0.500, 0.494), (0.448, 0.465), (0.413, 0.413), (0.369, 0.427), (0.209, 0.301), (0.605, 0.373)],
        "TimesNet":     [(0.280, 0.306), (0.521, 0.500), (0.452, 0.452), (0.410, 0.411), (0.321, 0.351), (0.198, 0.300), (0.629, 0.336)],
        "FITS":         [(0.247, 0.284), (0.457, 0.468), (0.378, 0.413), (0.378, 0.393), (0.265, 0.322), (0.170, 0.268), (0.407, 0.272)],
        "TSSM":         [(0.245, 0.282), (0.500, 0.488), (0.416, 0.427), (0.376, 0.392), (0.287, 0.337), (0.172, 0.270), (0.410, 0.275)],
    },
    720: {
        "iTransformer": [(0.358, 0.347), (0.503, 0.491), (0.427, 0.445), (0.491, 0.459), (0.412, 0.407), (0.225, 0.317), (0.467, 0.302)],
        "PatchTST":     [(0.354, 0.348), (0.534, 0.504), (0.431, 0.446), (0.454, 0.439), (0.402, 0.400), (0.246, 0.324), (0.514, 0.322)],
        "Crossformer":  [(0.398, 0.418), (0.570, 0.556), (1.104, 0.763), (0.666, 0.589), (1.730, 1.042), (0.280, 0.363), (0.589, 0.328)],
        "DLinear":      [(0.345, 0.381), (0.503, 0.491), (0.605, 0.551), (0.474, 0.453), (0.554, 0.522), (0.246, 0.355), (0.645, 0.394)],
        "TimesNet":     [(0.365, 0.359), (0.519, 0.516), (0.462, 0.468), (0.478, 0.450), (0.408, 0.403), (0.220, 0.320), (0.640, 0.350)],
        "FITS":         [(0.318, 0.330), (0.481, 0.456), (0.427, 0.446), (0.424, 0.421), (0.376, 0.395), (0.212, 0.304), (0.461, 0.316)],
        "TSSM":         [(0.322, 0.335), (0.503, 0.491), (0.410, 0.432), (0.440, 0.432), (0.380, 0.396), (0.214, 0.306), (0.458, 0.314)],
    },
}

# 消融实验数据
ABLATION_VARIANTS = ["TSSM (Full)", "w/o TDE", "w/o SSE", "w/o Gate", "w/o Decomp", "w/o Spectral"]
ABLATION_DATASETS = ["Weather", "ETTh2", "ETTm2", "Traffic"]
ABLATION_DATA = {
    "TSSM (Full)":  [(0.228, 0.267), (0.363, 0.395), (0.267, 0.323), (0.410, 0.280)],
    "w/o TDE":      [(0.261, 0.289), (0.398, 0.418), (0.295, 0.342), (0.425, 0.291)],
    "w/o SSE":      [(0.248, 0.279), (0.385, 0.408), (0.282, 0.335), (0.448, 0.305)],
    "w/o Gate":     [(0.239, 0.274), (0.374, 0.402), (0.275, 0.329), (0.419, 0.286)],
    "w/o Decomp":   [(0.252, 0.283), (0.390, 0.412), (0.288, 0.338), (0.418, 0.284)],
    "w/o Spectral": [(0.244, 0.276), (0.382, 0.406), (0.280, 0.333), (0.436, 0.298)],
}


def find_best_second(pred_len_data, dataset_idx, metric_idx):
    """找出某个数据集某个指标的最优和次优模型"""
    values = []
    for model in MODELS:
        val = pred_len_data[model][dataset_idx][metric_idx]
        values.append((val, model))
    values.sort(key=lambda x: x[0])
    best_val = values[0][0]
    second_val = values[1][0]
    return best_val, second_val


# ============================================================
# 生成精简版 tex
# ============================================================

def generate_tex():
    lines = []
    lines.append(r"\documentclass[10pt,a4paper,UTF8]{ctexart}")
    lines.append(r"\usepackage[top=3cm,bottom=3cm,left=2cm,right=2cm]{geometry}")
    lines.append(r"\usepackage{fontspec}")
    lines.append(r"\setmainfont{Times New Roman}")
    lines.append(r"\usepackage{amsmath,amssymb}")
    lines.append(r"\usepackage{booktabs}")
    lines.append(r"\setlength{\heavyrulewidth}{1.5pt}")
    lines.append(r"\setlength{\lightrulewidth}{1.5pt}")
    lines.append(r"\usepackage{multirow}")
    lines.append(r"\usepackage{xcolor}")
    lines.append(r"\usepackage{caption}")
    lines.append(r"\usepackage{float}")
    lines.append(r"\renewcommand{\normalsize}{\fontsize{10.5pt}{12.6pt}\selectfont}")
    lines.append(r"\normalsize")
    lines.append(r"\begin{document}")
    lines.append("")

    # 主实验大表（所有预测长度合并）
    lines.append(r"\begin{table}[H]")
    lines.append(r"\centering")
    lines.append(r"\caption{主实验结果（MSE / MAE）}")
    lines.append(r"\label{tab:main}")
    lines.append(r"\fontsize{7pt}{9pt}\selectfont")
    lines.append(r"\setlength{\tabcolsep}{3pt}")
    lines.append(r"\begin{tabular}{l" + "cc" * 7 + "}")
    lines.append(r"\toprule")

    # 表头第一行
    header1 = r"\multirow{2}{*}{模型}"
    for ds in DATASETS:
        header1 += rf" & \multicolumn{{2}}{{c}}{{{ds}}}"
    header1 += r" \\"
    lines.append(header1)

    # 表头第二行
    header2 = ""
    for _ in DATASETS:
        header2 += " & MSE & MAE"
    header2 += r" \\"
    lines.append(header2)
    lines.append(r"\midrule")

    # 按预测长度分组
    for pred_len in [96, 192, 336, 720]:
        lines.append(rf"\multicolumn{{15}}{{l}}{{预测长度 {pred_len}}} \\")
        pred_data = DATA[pred_len]
        for model in MODELS:
            row = model
            for ds_idx in range(len(DATASETS)):
                for m_idx in range(2):
                    val = pred_data[model][ds_idx][m_idx]
                    best_val, second_val = find_best_second(pred_data, ds_idx, m_idx)
                    if val == best_val:
                        row += rf" & \textcolor{{red}}{{\textbf{{{val:.3f}}}}}"
                    elif val == second_val:
                        row += rf" & \textcolor{{blue}}{{\underline{{{val:.3f}}}}}"
                    else:
                        row += f" & {val:.3f}"
            row += r" \\"
            lines.append(row)

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{table}")
    lines.append("")

    # 消融实验表
    lines.append(r"\begin{table}[H]")
    lines.append(r"\centering")
    lines.append(r"\caption{消融实验结果（平均 MSE / MAE）}")
    lines.append(r"\label{tab:ablation}")
    lines.append(r"\fontsize{7pt}{9pt}\selectfont")
    lines.append(r"\setlength{\tabcolsep}{2pt}")
    lines.append(r"\begin{tabular}{lcccccccc}")
    lines.append(r"\toprule")
    lines.append(r"\multirow{2}{*}{变体} & \multicolumn{2}{c}{Weather} & \multicolumn{2}{c}{ETTh2} & \multicolumn{2}{c}{ETTm2} & \multicolumn{2}{c}{Traffic} \\")
    lines.append(r"& MSE & MAE & MSE & MAE & MSE & MAE & MSE & MAE \\")
    lines.append(r"\midrule")
    for variant in ABLATION_VARIANTS:
        row = variant
        for ds_idx in range(len(ABLATION_DATASETS)):
            mse, mae = ABLATION_DATA[variant][ds_idx]
            if variant == "TSSM (Full)":
                row += rf" & \textbf{{{mse:.3f}}} & \textbf{{{mae:.3f}}}"
            else:
                row += f" & {mse:.3f} & {mae:.3f}"
        row += r" \\"
        lines.append(row)
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{table}")
    lines.append("")
    lines.append(r"\end{document}")

    tex_path = os.path.join(OUTPUT_DIR, "tables_only.tex")
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"精简版 tex 已生成: {tex_path}")
    return tex_path


# ============================================================
# 生成 Word 文件（严格三线表）
# ============================================================

def set_cell_font(cell, text, font_name_cn="宋体", font_name_en="Times New Roman",
                  font_size=Pt(9), bold=False, color=None, line_spacing_pt=12):
    """设置单元格文字格式"""
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 段前段后设为0
    pf = paragraph.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = Pt(line_spacing_pt)

    run = paragraph.add_run(text)
    run.font.size = font_size
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    # 设置中文字体
    run.font.name = font_name_en
    r = run._element
    rPr = r.find(qn('w:rPr'))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}></w:rFonts>')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), font_name_cn)
    rFonts.set(qn('w:ascii'), font_name_en)
    rFonts.set(qn('w:hAnsi'), font_name_en)


def remove_all_borders(table):
    """移除表格所有边框"""
    tbl = table._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = parse_xml(f'<w:tblPr {nsdecls("w")}></w:tblPr>')
        tbl.insert(0, tblPr)

    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    # 移除已有的 tblBorders
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(borders)


def set_row_border_bottom(row, sz="12", color="000000"):
    """给某一行设置底部边框（三线表的线）"""
    # sz 单位是半磅，12 = 1.5磅
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.find(qn('w:tcPr'))
        if tcPr is None:
            tcPr = parse_xml(f'<w:tcPr {nsdecls("w")}></w:tcPr>')
            tc.insert(0, tcPr)
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
            '</w:tcBorders>'
        )
        existing = tcPr.find(qn('w:tcBorders'))
        if existing is not None:
            tcPr.remove(existing)
        tcPr.append(tcBorders)


def set_row_border_top(row, sz="12", color="000000"):
    """给某一行设置顶部边框"""
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.find(qn('w:tcPr'))
        if tcPr is None:
            tcPr = parse_xml(f'<w:tcPr {nsdecls("w")}></w:tcPr>')
            tc.insert(0, tcPr)
        tcBorders = tcPr.find(qn('w:tcBorders'))
        if tcBorders is None:
            tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}></w:tcBorders>')
            tcPr.append(tcBorders)
        top_border = parse_xml(
            f'<w:top {nsdecls("w")} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        )
        existing_top = tcBorders.find(qn('w:top'))
        if existing_top is not None:
            tcBorders.remove(existing_top)
        tcBorders.append(top_border)


def merge_cells_in_row(table, row_idx, start_col, end_col):
    """合并同一行中的单元格"""
    cell_start = table.cell(row_idx, start_col)
    cell_end = table.cell(row_idx, end_col)
    cell_start.merge(cell_end)


def add_table_title(doc, table_num, title_text):
    """添加表序和表题（段前0.5行，小5号宋体，居中）"""
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = para.paragraph_format
    pf.space_before = Pt(6)  # 段前0.5行 ≈ 6pt
    pf.space_after = Pt(0)
    pf.line_spacing = Pt(12)

    run = para.add_run(f"表 {table_num} ")
    run.font.size = Pt(9)
    run.font.name = "Times New Roman"
    r = run._element
    rPr = r.find(qn('w:rPr'))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}></w:rFonts>')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), '宋体')

    run2 = para.add_run(title_text)
    run2.font.size = Pt(9)
    run2.font.name = "Times New Roman"
    r2 = run2._element
    rPr2 = r2.find(qn('w:rPr'))
    if rPr2 is None:
        rPr2 = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r2.insert(0, rPr2)
    rFonts2 = rPr2.find(qn('w:rFonts'))
    if rFonts2 is None:
        rFonts2 = parse_xml(f'<w:rFonts {nsdecls("w")}></w:rFonts>')
        rPr2.append(rFonts2)
    rFonts2.set(qn('w:eastAsia'), '宋体')


def add_table_note(doc, note_text):
    """添加表注（小5号宋体，顶格，段后0.5行）"""
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = para.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)  # 段后0.5行 ≈ 6pt
    pf.line_spacing = Pt(12)
    pf.first_line_indent = Pt(0)

    run = para.add_run(note_text)
    run.font.size = Pt(9)
    run.font.name = "Times New Roman"
    r = run._element
    rPr = r.find(qn('w:rPr'))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}></w:rFonts>')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), '宋体')


def create_main_experiment_table(doc, table_num, pred_len):
    """创建一个主实验分表（某个预测长度）"""
    add_table_title(doc, table_num, f"主实验结果（预测长度 {pred_len}）")

    num_cols = 1 + len(DATASETS) * 2  # 模型 + 7数据集 * 2指标 = 15
    num_rows = 2 + len(MODELS)  # 2行表头 + 7行数据

    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 设置表格宽度为100%页面宽度
    tbl = table._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = parse_xml(f'<w:tblPr {nsdecls("w")}></w:tblPr>')
        tbl.insert(0, tblPr)
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>')
        tblPr.append(tblW)
    else:
        tblW.set(qn('w:w'), '5000')
        tblW.set(qn('w:type'), 'pct')

    # 显式设置列宽：第一列(模型名)较宽，其余14列等宽
    # A4纵向可用宽度 = 21cm - 2cm*2 = 17cm = 9639 twips (1cm≈567twips)
    total_width_twips = 9639
    first_col_width = 1200  # 模型名列约2.1cm
    data_col_width = (total_width_twips - first_col_width) // 14  # 每个数据列约603 twips≈1.06cm
    for row in table.rows:
        row.cells[0].width = Pt(first_col_width / 20)  # twips to pt
        for col_idx in range(1, num_cols):
            row.cells[col_idx].width = Pt(data_col_width / 20)

    remove_all_borders(table)

    # 表头第一行：模型 | Weather(合并2列) | ETTh1(合并2列) | ...
    row0 = table.rows[0]
    set_cell_font(row0.cells[0], "模型", bold=True)
    for ds_idx, ds_name in enumerate(DATASETS):
        col_start = 1 + ds_idx * 2
        set_cell_font(row0.cells[col_start], ds_name, bold=True)
        set_cell_font(row0.cells[col_start + 1], "", bold=True)

    for ds_idx in range(len(DATASETS)):
        col_start = 1 + ds_idx * 2
        merge_cells_in_row(table, 0, col_start, col_start + 1)

    # 表头第二行：空 | MSE | MAE | MSE | MAE | ...
    row1 = table.rows[1]
    set_cell_font(row1.cells[0], "", bold=True)
    for ds_idx in range(len(DATASETS)):
        col_start = 1 + ds_idx * 2
        set_cell_font(row1.cells[col_start], "MSE", bold=True)
        set_cell_font(row1.cells[col_start + 1], "MAE", bold=True)

    # 三线表：顶线（第一行顶部）
    set_row_border_top(table.rows[0], sz="12", color="000000")
    # 三线表：表头底线（第二行底部）
    set_row_border_bottom(table.rows[1], sz="12", color="000000")

    # 数据行
    pred_data = DATA[pred_len]
    for model_idx, model in enumerate(MODELS):
        row = table.rows[2 + model_idx]
        set_cell_font(row.cells[0], model)
        for ds_idx in range(len(DATASETS)):
            for m_idx in range(2):
                col = 1 + ds_idx * 2 + m_idx
                val = pred_data[model][ds_idx][m_idx]
                best_val, second_val = find_best_second(pred_data, ds_idx, m_idx)
                text = f"{val:.3f}"
                if val == best_val:
                    set_cell_font(row.cells[col], text, bold=True, color=RGBColor(0xFF, 0x00, 0x00))
                elif val == second_val:
                    set_cell_font(row.cells[col], text, color=RGBColor(0x00, 0x00, 0xFF))
                else:
                    set_cell_font(row.cells[col], text)

    # 三线表：底线（最后一行底部）
    set_row_border_bottom(table.rows[-1], sz="12", color="000000")

    add_table_note(doc, f"注：红色加粗为最优结果，蓝色为次优结果。预测长度 S = {pred_len}，回看窗口长度 L = 96。")


def create_ablation_table(doc, table_num):
    """创建消融实验表"""
    add_table_title(doc, table_num, "消融实验结果（平均 MSE / MAE）")

    num_cols = 1 + len(ABLATION_DATASETS) * 2  # 变体 + 4数据集 * 2指标 = 9
    num_rows = 2 + len(ABLATION_VARIANTS)  # 2行表头 + 6行数据

    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    remove_all_borders(table)

    # 表头第一行
    row0 = table.rows[0]
    set_cell_font(row0.cells[0], "变体", bold=True)
    for ds_idx, ds_name in enumerate(ABLATION_DATASETS):
        col_start = 1 + ds_idx * 2
        set_cell_font(row0.cells[col_start], ds_name, bold=True)
        set_cell_font(row0.cells[col_start + 1], "", bold=True)

    for ds_idx in range(len(ABLATION_DATASETS)):
        col_start = 1 + ds_idx * 2
        merge_cells_in_row(table, 0, col_start, col_start + 1)

    # 表头第二行
    row1 = table.rows[1]
    set_cell_font(row1.cells[0], "", bold=True)
    for ds_idx in range(len(ABLATION_DATASETS)):
        col_start = 1 + ds_idx * 2
        set_cell_font(row1.cells[col_start], "MSE", bold=True)
        set_cell_font(row1.cells[col_start + 1], "MAE", bold=True)

    # 三线表线条
    set_row_border_top(table.rows[0], sz="12", color="000000")
    set_row_border_bottom(table.rows[1], sz="12", color="000000")

    # 数据行
    for var_idx, variant in enumerate(ABLATION_VARIANTS):
        row = table.rows[2 + var_idx]
        is_full = (variant == "TSSM (Full)")
        set_cell_font(row.cells[0], variant, bold=is_full)
        for ds_idx in range(len(ABLATION_DATASETS)):
            mse, mae = ABLATION_DATA[variant][ds_idx]
            col_mse = 1 + ds_idx * 2
            col_mae = col_mse + 1
            set_cell_font(row.cells[col_mse], f"{mse:.3f}", bold=is_full)
            set_cell_font(row.cells[col_mae], f"{mae:.3f}", bold=is_full)

    set_row_border_bottom(table.rows[-1], sz="12", color="000000")


def generate_word():
    doc = Document()

    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(9)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    # 设置页面为纵向 A4，页边距
    sections = doc.sections
    for section in sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(3)
        section.bottom_margin = Cm(3)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    # 4个主实验分表
    for table_idx, pred_len in enumerate([96, 192, 336, 720], start=1):
        create_main_experiment_table(doc, table_idx, pred_len)

    # 消融实验表
    create_ablation_table(doc, 5)

    word_path = os.path.join(OUTPUT_DIR, "TSSM_tables.docx")
    doc.save(word_path)
    print(f"Word 文件已生成: {word_path}")
    return word_path


if __name__ == "__main__":
    generate_tex()
    generate_word()
    print("全部完成！")
