# -*- coding: utf-8 -*-
"""填充核心机制页_新版式.pptx (页18三递进版式): CFM/GST/双域评分三个机制。
观点框 s15→机制1, s14→机制2, s13→机制3; 页眉标题 s0。保留原run字号。"""
import copy
from pptx import Presentation

INPUT = "核心机制页_新版式.pptx"
OUTPUT = "核心机制页_新版式.pptx"


def set_text_keep_style(shape, paras):
    tf = shape.text_frame
    if isinstance(paras, str):
        paras = [paras]
    tmpl = tf.paragraphs[0]
    trun = tmpl.runs[0] if tmpl.runs else None
    size = trun.font.size if trun else None
    name = trun.font.name if trun else None
    bold = trun.font.bold if trun else None
    try:
        rgb = trun.font.color.rgb if (trun and trun.font.color and trun.font.color.type is not None) else None
    except Exception:
        rgb = None
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)

    def ap(run):
        if size is not None: run.font.size = size
        if name is not None: run.font.name = name
        if bold is not None: run.font.bold = bold
        if rgb is not None: run.font.color.rgb = rgb

    r = p0.add_run(); r.text = paras[0]; ap(r)
    for ex in paras[1:]:
        np = copy.deepcopy(p0._p)
        p0._p.getparent().append(np)
    if len(paras) > 1:
        allp = tf.paragraphs
        for i, ex in enumerate(paras[1:], 1):
            tp = allp[i]
            for rr in list(tp.runs):
                rr._r.getparent().remove(rr._r)
            nr = tp.add_run(); nr.text = ex; ap(nr)


prs = Presentation(INPUT)
s = prs.slides[0]
shapes = list(s.shapes)

FILL = {
    0: "FSSM-AD 核心机制：CFM、GST 与双域评分",
    15: ["CFM 能量感知通道融合", "用频域能量生成通道交互掩码，", "以连续能量调制替代离散掩码"],
    14: ["GST 门控锐化温度", "可学习温度参数锐化门控信号，", "增强对异常时间步的敏感性"],
    13: ["双域异常评分", "S(t) = 时域误差 + 0.2 × 频域能量偏差，", "兼顾突变型与渐变型异常"],
}
for idx, txt in FILL.items():
    sh = shapes[idx]
    if sh.has_text_frame:
        set_text_keep_style(sh, txt)
        print(f"填充 shape{idx}")

prs.save(OUTPUT)
print(f"保存: {OUTPUT}")
