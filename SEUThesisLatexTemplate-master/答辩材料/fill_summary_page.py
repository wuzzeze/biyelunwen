# -*- coding: utf-8 -*-
"""填充 总结展望页_新版式.pptx (页22中心放射版式)。
左侧大框 s4=本文工作总结; 中心 s6=未来展望; 5个小标题 s16-20=5个未来方向; 页眉 s1。"""
import copy
from pptx import Presentation

INPUT = "总结展望页_新版式.pptx"
OUTPUT = "总结展望页_新版式.pptx"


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
    1: "总结与展望",
    4: ["本文工作总结", "",
        "围绕多变量时间序列的预测与", "预测驱动异常检测两大任务：", "",
        "• TSSM 时频双分支预测模型", "  4 数据集 SOTA，仅 3.87M 参数", "",
        "• FSSM-AD 频域感知异常检测", "  20 点 16 项 SOTA，仅 2.83M 参数", "",
        "• 集成化分析系统，八大功能模块"],
    6: "未来展望",
    16: ["统一多任务框架", "预测与检测一体建模"],
    17: ["在线增量学习", "适应数据分布漂移"],
    18: ["真实工业部署", "落地实际监测场景"],
    19: ["更长程预测", "扩展超长序列建模"],
    20: ["多模态融合", "引入外部协变量"],
}
for idx, txt in FILL.items():
    sh = shapes[idx]
    if sh.has_text_frame:
        set_text_keep_style(sh, txt)
        print(f"填充 shape{idx}")

prs.save(OUTPUT)
print(f"保存: {OUTPUT}")
