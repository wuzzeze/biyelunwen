# -*- coding: utf-8 -*-
"""P2 实验增强页生成脚本。

基于模板 p26（图表展示页，含标题/说明框/表格占位）生成 4 页实验数据页：
1. TSSM 主实验表（7 数据集 × 5 方法 Avg MSE，标注最优/次优）
2. FSSM-AD 主实验表（5 数据集 × 5 方法 Aff-F1，全第一）
3. 消融数值页（TSSM + FSSM-AD 各核心模块降幅）
4. 效率对比页（参数量 / 显存 / 速度，两个模型代表对比）

数据来源：chapter3.tex（TSSM）、chapter4.tex（FSSM-AD），均为论文权威表格。
输出：P2_实验增强页.pptx（单独文件，供手动复制到主 PPT）。
"""
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

TEMPLATE = "../东南大学止于至善学术风 PPT 模板_v1.5-cn (1).pptx"
OUTPUT = "P2_实验增强页.pptx"
SRC_PAGE = 26  # 图表展示页版式

# 东南大学模板主色（深蓝）与强调色
SEU_BLUE = RGBColor(0x1F, 0x3A, 0x5F)
HEADER_FILL = RGBColor(0x2E, 0x5C, 0x8A)
BEST_RED = RGBColor(0xC0, 0x00, 0x00)
SECOND_BLUE = RGBColor(0x1F, 0x6F, 0xB2)
ROW_ALT = RGBColor(0xED, 0xF2, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x33, 0x33, 0x33)


def clone_slide_from(prs, src_index):
    """复制源 slide 的 XML，作为新页追加到 prs 末尾。返回新 slide。"""
    src = list(prs.slides)[src_index]
    # 用相同 layout 新建空白页
    blank_layout = src.slide_layout
    new_slide = prs.slides.add_slide(blank_layout)
    # 删除 layout 自带占位
    for sh in list(new_slide.shapes):
        sh._element.getparent().remove(sh._element)
    # 深拷贝源页所有 shape
    for sh in src.shapes:
        new_el = copy.deepcopy(sh._element)
        new_slide.shapes._spTree.append(new_el)
    return new_slide


def get_shapes(slide):
    """返回 (title_shape, note_shape, table_shape, page_num_shape)。"""
    title = note = table = pagenum = None
    for sh in slide.shapes:
        if sh.has_table:
            table = sh
        elif sh.has_text_frame:
            txt = sh.text_frame.text
            if "图表展示页" in txt:
                title = sh
            elif "请输入表格" in txt:
                note = sh
            elif txt.strip().isdigit():
                pagenum = sh
    return title, note, table, pagenum


def set_textframe(shape, text, size=None, bold=None, color=None, align=None):
    """写入文字，尽量保留原 run 样式，可覆盖字号/加粗/颜色。"""
    tf = shape.text_frame
    para = tf.paragraphs[0]
    base_run = para.runs[0] if para.runs else None
    base_size = base_run.font.size if base_run else None
    base_name = base_run.font.name if base_run else None
    for r in list(para.runs):
        r._r.getparent().remove(r._r)
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    run = para.add_run()
    run.text = text
    if size is not None:
        run.font.size = Pt(size)
    elif base_size is not None:
        run.font.size = base_size
    if base_name:
        run.font.name = base_name
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if align is not None:
        para.alignment = align


def style_cell(cell, text, size=14, bold=False, color=DARK, fill=None, align=PP_ALIGN.CENTER):
    cell.text = ""
    tf = cell.text_frame
    tf.word_wrap = True
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.04)
    cell.margin_right = Inches(0.04)
    cell.margin_top = Inches(0.02)
    cell.margin_bottom = Inches(0.02)
    para = tf.paragraphs[0]
    para.alignment = align
    run = para.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = "微软雅黑"
    run.font.color.rgb = color
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    else:
        cell.fill.background()


def build_table(slide, old_table_shape, data, col_widths, font_size=14,
                header_size=15, left=None, top=None, width=None, height=None,
                cell_marks=None):
    """删除占位表格，按 data（含表头行）新建表格并填充。

    data: 二维 list，data[0] 为表头。
    cell_marks: dict{(r,c): "best"/"second"} 用于标红/标蓝。
    """
    l = old_table_shape.left if left is None else left
    t = old_table_shape.top if top is None else top
    w = old_table_shape.width if width is None else width
    h = old_table_shape.height if height is None else height
    sp = old_table_shape._element
    sp.getparent().remove(sp)

    n_rows = len(data)
    n_cols = len(data[0])
    gframe = slide.shapes.add_table(n_rows, n_cols, l, t, w, h)
    table = gframe.table
    # 关闭内置样式带状底纹，统一手动控制
    table.first_row = False
    table.horz_banding = False

    total = sum(col_widths)
    for ci, cw in enumerate(col_widths):
        table.columns[ci].width = Emu(int(w * cw / total))

    cell_marks = cell_marks or {}
    for ri, row in enumerate(data):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            if ri == 0:
                style_cell(cell, val, size=header_size, bold=True,
                           color=WHITE, fill=HEADER_FILL)
            else:
                fill = ROW_ALT if ri % 2 == 0 else WHITE
                mk = cell_marks.get((ri, ci))
                color = DARK
                bold = False
                if mk == "best":
                    color = BEST_RED
                    bold = True
                elif mk == "second":
                    color = SECOND_BLUE
                    bold = True
                align = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
                style_cell(cell, val, size=font_size, bold=bold,
                           color=color, fill=fill, align=align)
    return gframe


def main():
    prs = Presentation(TEMPLATE)

    # ============ 页1：TSSM 主实验表 ============
    s1 = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s1)
    set_textframe(title, "TSSM 实验（一）：多变量预测主结果", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "7 个基准数据集 × 9 个基线（此处精选 4 类代表）的平均 MSE 对比。"
                  "TSSM 在 Weather / ETTm2 / ECL / Traffic 上取得最优（红），"
                  "在 ETTh1 / ETTh2 / ETTm1 上位列次优（蓝）。",
                  size=14, color=DARK)
    # 列：数据集, TSSM, iTransformer, PatchTST, SKOLR, TimeMixer
    d1 = [
        ["数据集", "TSSM(本文)", "iTransformer", "PatchTST", "SKOLR", "TimeMixer"],
        ["Weather", "0.227", "0.258", "0.259", "0.231", "0.243"],
        ["ETTh1", "0.393", "0.452", "0.466", "0.386", "0.443"],
        ["ETTh2", "0.360", "0.383", "0.387", "0.369", "0.356"],
        ["ETTm1", "0.366", "0.407", "0.387", "0.340", "0.384"],
        ["ETTm2", "0.266", "0.288", "0.281", "0.268", "0.269"],
        ["ECL", "0.162", "0.178", "0.205", "0.172", "0.170"],
        ["Traffic", "0.395", "0.428", "0.481", "0.398", "0.429"],
    ]
    marks1 = {
        (1, 1): "best",   # Weather TSSM 最优
        (2, 1): "second", (2, 4): "best",   # ETTh1 TSSM次优 SKOLR最优
        (3, 1): "second", (3, 5): "best",   # ETTh2 TSSM次优 TimeMixer最优
        (4, 1): "second", (4, 4): "best",   # ETTm1 TSSM次优 SKOLR最优
        (5, 1): "best",   # ETTm2 TSSM最优
        (6, 1): "best",   # ECL TSSM最优
        (7, 1): "best",   # Traffic TSSM最优
    }
    build_table(s1, table, d1, [1.3, 1.4, 1.45, 1.3, 1.2, 1.35],
                font_size=15, header_size=15,
                left=Inches(1.62), top=Inches(2.55),
                width=Inches(10.1), height=Inches(4.2),
                cell_marks=marks1)

    # ============ 页2：TSSM 消融表 ============
    s_t_abl = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s_t_abl)
    set_textframe(title, "TSSM 实验（二）：核心组件消融", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "在 4 个代表性数据集上逐一移除核心组件后的平均 MSE（越低越好，"
                  "完整模型标红）。双分支（TDE / SSE）、门控融合与频谱聚合均不可或缺。",
                  size=14, color=DARK)
    # 来源 chapter3.tex tab:tssm_ablation_results，Avg MSE
    d_t_abl = [
        ["变体", "Weather", "ETTh2", "ETTm2", "Traffic"],
        ["TSSM (Full)", "0.227", "0.360", "0.266", "0.395"],
        ["w/o TDE", "0.261", "0.398", "0.295", "0.425"],
        ["w/o SSE", "0.248", "0.385", "0.282", "0.448"],
        ["w/o Gate", "0.239", "0.374", "0.275", "0.419"],
        ["w/o Decomp", "0.252", "0.390", "0.288", "0.418"],
        ["w/o Spectral", "0.244", "0.382", "0.280", "0.436"],
    ]
    marks_t_abl = {(1, c): "best" for c in range(1, 5)}
    build_table(s_t_abl, table, d_t_abl, [1.6, 1.1, 1.1, 1.1, 1.1],
                font_size=16, header_size=16,
                left=Inches(1.92), top=Inches(2.7),
                width=Inches(9.5), height=Inches(3.6),
                cell_marks=marks_t_abl)

    # ============ 页3：TSSM 效率表 ============
    s_t_eff = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s_t_eff)
    set_textframe(title, "TSSM 实验（三）：计算效率对比", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "Traffic 数据集（862 变量，Input=96）上的效率对比。"
                  "TSSM 以更低参数量与显存取得最优 MSE，Mamba 线性复杂度优势显著。",
                  size=14, color=DARK)
    # 来源 chapter3.tex tab:tssm_efficiency
    d_t_eff = [
        ["模型", "参数量(M)", "显存(MiB)", "速度(s/iter)", "MSE"],
        ["DLinear", "0.08", "579", "0.0057", "0.650"],
        ["TimeMixer", "1.26", "1485", "0.0198", "0.400"],
        ["SDE-Mamba", "2.14", "2235", "0.0403", "0.587"],
        ["TSSM(本文)", "3.87", "2618", "0.0521", "0.368"],
        ["iTransformer", "5.53", "3367", "0.0456", "0.395"],
        ["PatchTST", "7.82", "3065", "0.0658", "0.462"],
        ["TimesNet", "12.45", "6891", "0.2492", "0.593"],
    ]
    marks_t_eff = {(4, 0): "best", (4, 4): "best"}
    build_table(s_t_eff, table, d_t_eff, [1.5, 1.15, 1.15, 1.3, 1.0],
                font_size=15, header_size=15,
                left=Inches(1.92), top=Inches(2.6),
                width=Inches(9.5), height=Inches(4.1),
                cell_marks=marks_t_eff)

    # ============ 页4：FSSM-AD 主实验表 ============
    s2 = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s2)
    set_textframe(title, "FSSM-AD 实验（一）：异常检测主结果", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "5 个基准数据集的 Affiliation-F1 对比（精选 4 个强基线）。"
                  "FSSM-AD 在全部 5 个数据集上 Aff-F1 均为第一（红），"
                  "总计 20 项指标中 16 项达到最优。",
                  size=14, color=DARK)
    # Aff-F1 真实值，来源 chapter4.tex tab:fssm_ad_main_results
    d2 = [
        ["数据集", "FSSM-AD(本文)", "CATCH", "TimesNet", "iTransformer", "DCdetector"],
        ["PSM", "0.871", "0.859", "0.842", "0.854", "0.682"],
        ["MSL", "0.748", "0.740", "0.734", "0.710", "0.694"],
        ["SMAP", "0.675", "0.668", "0.625", "0.608", "0.636"],
        ["SMD", "0.819", "0.810", "0.789", "0.778", "0.639"],
        ["SWaT", "0.803", "0.755", "0.793", "0.718", "0.696"],
    ]
    marks2 = {(r, 1): "best" for r in range(1, 6)}
    # CATCH 为 PSM/MSL/SMAP/SMD 的 Aff-F1 次优；SWaT 次优为 TimesNet
    marks2.update({(1, 2): "second", (2, 2): "second",
                   (3, 2): "second", (4, 2): "second", (5, 3): "second"})
    build_table(s2, table, d2, [1.2, 1.55, 1.1, 1.3, 1.3, 1.4],
                font_size=16, header_size=15,
                left=Inches(1.62), top=Inches(2.7),
                width=Inches(10.1), height=Inches(3.4),
                cell_marks=marks2)

    # ============ 页5：FSSM-AD 消融表 ============
    s_f_abl = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s_f_abl)
    set_textframe(title, "FSSM-AD 实验（二）：核心机制消融", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "5 个数据集上的 Affiliation-F1（越高越好，完整模型标红）。"
                  "频域分片与 Mamba 贡献最大，门控锐化温度（GST）为有效辅助机制。",
                  size=13, color=DARK)
    # 来源 chapter4.tex tab:fssm_ad_ablation_results，Aff-F1
    d_f_abl = [
        ["变体", "PSM", "MSL", "SMAP", "SMD", "SWaT"],
        ["FSSM-AD (Full)", "0.871", "0.748", "0.675", "0.819", "0.803"],
        ["w/o FreqPatch", "0.839", "0.715", "0.651", "0.785", "0.770"],
        ["w/o CFM", "0.853", "0.730", "0.652", "0.798", "0.780"],
        ["w/o GST", "0.864", "0.741", "0.666", "0.811", "0.794"],
        ["w/o DualScore", "0.848", "0.724", "0.655", "0.793", "0.773"],
        ["w/o Mamba", "0.845", "0.721", "0.648", "0.790", "0.768"],
    ]
    marks_f_abl = {(1, c): "best" for c in range(1, 6)}
    build_table(s_f_abl, table, d_f_abl, [1.8, 1.0, 1.0, 1.0, 1.0, 1.0],
                font_size=15, header_size=15,
                left=Inches(1.42), top=Inches(2.7),
                width=Inches(10.5), height=Inches(3.6),
                cell_marks=marks_f_abl)

    # ============ 页6：FSSM-AD 效率表 ============
    s_f_eff = clone_slide_from(prs, SRC_PAGE)
    title, note, table, _ = get_shapes(s_f_eff)
    set_textframe(title, "FSSM-AD 实验（三）：计算效率对比", size=26, bold=True, color=SEU_BLUE)
    set_textframe(note,
                  "SMD 数据集（38 变量，Input=96）上的效率对比。"
                  "FSSM-AD 参数量约为 CATCH 的 61%、显存约为 TimesNet 的 49%，"
                  "同时取得最优 Aff-F1。",
                  size=14, color=DARK)
    # 来源 chapter4.tex tab:fssm_ad_efficiency
    d_f_eff = [
        ["模型", "参数量(M)", "显存(MiB)", "速度(s/iter)", "Aff-F1"],
        ["DLinear", "0.05", "412", "0.0038", "0.769"],
        ["KAN-AD", "0.27", "486", "0.0045", "0.771"],
        ["DCdetector", "1.82", "1524", "0.0312", "0.639"],
        ["ATrans", "3.45", "2876", "0.0587", "0.659"],
        ["PatchTST", "4.21", "2145", "0.0423", "0.776"],
        ["TimesNet", "6.38", "3812", "0.1285", "0.789"],
        ["CATCH", "4.67", "2534", "0.0648", "0.810"],
        ["FSSM-AD(本文)", "2.83", "1856", "0.0421", "0.819"],
    ]
    marks_f_eff = {(8, 0): "best", (8, 4): "best"}
    build_table(s_f_eff, table, d_f_eff, [1.5, 1.15, 1.15, 1.3, 1.0],
                font_size=14, header_size=14,
                left=Inches(1.92), top=Inches(2.55),
                width=Inches(9.5), height=Inches(4.3),
                cell_marks=marks_f_eff)

    # 删除模板原 67 页，只保留末尾新增的 6 页
    keep = 6
    xml_slides = prs.slides._sldIdLst
    slide_ids = list(xml_slides)
    for sid in slide_ids[:-keep]:
        xml_slides.remove(sid)

    prs.save(OUTPUT)
    print(f"已生成 {OUTPUT}，共 {len(list(prs.slides))} 页")


if __name__ == "__main__":
    main()
