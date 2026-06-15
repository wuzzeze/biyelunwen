# -*- coding: utf-8 -*-
"""
将24页答辩内容填充到 working_v2.pptx 的新模板版式中，输出 output_text_v2.pptx。
核心：递归遍历GROUP按shape路径(如 "7>1>0")精确定位文本框，写入文字时保留原run的字号/字体/颜色。
数据以论文 chapters/*.tex 为准；模型命名 TSSM=时频状态空间模型, FSSM-AD=频域感知状态空间异常检测模型。
"""
import copy
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

INPUT = "working_v2.pptx"
OUTPUT = "output_text_v2.pptx"


def get_shape_by_path(slide, path):
    """按路径 '7>1>0' 定位shape(支持GROUP嵌套)。"""
    parts = [int(x) for x in path.split('>')]
    shapes = list(slide.shapes)
    sh = shapes[parts[0]]
    for p in parts[1:]:
        sh = list(sh.shapes)[p]
    return sh


def set_text_keep_style(shape, text):
    """写入文字，保留第一段第一个run的字体样式，清除多余run/段落。
    text 可为 str(单段) 或 list[str](多段)。"""
    tf = shape.text_frame
    paras = text if isinstance(text, list) else [text]

    # 取模板首段首run的样式作为模板
    tmpl_para = tf.paragraphs[0]
    tmpl_run = tmpl_para.runs[0] if tmpl_para.runs else None
    font_size = tmpl_run.font.size if tmpl_run else None
    font_name = tmpl_run.font.name if tmpl_run else None
    font_bold = tmpl_run.font.bold if tmpl_run else None
    try:
        color_rgb = tmpl_run.font.color.rgb if (tmpl_run and tmpl_run.font.color and tmpl_run.font.color.type is not None) else None
    except Exception:
        color_rgb = None
    try:
        color_theme = tmpl_run.font.color.theme_color if (tmpl_run and tmpl_run.font.color and tmpl_run.font.color.type is not None) else None
    except Exception:
        color_theme = None

    # 清空所有段落，仅保留第一个段落对象（复用其pPr）
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)

    def apply_font(run):
        if font_size is not None:
            run.font.size = font_size
        if font_name is not None:
            run.font.name = font_name
        if font_bold is not None:
            run.font.bold = font_bold
        if color_rgb is not None:
            run.font.color.rgb = color_rgb
        elif color_theme is not None:
            run.font.color.theme_color = color_theme

    # 第一段
    r = p0.add_run()
    r.text = paras[0]
    apply_font(r)
    # 其余段
    for extra in paras[1:]:
        np = copy.deepcopy(p0._p)
        p0._p.getparent().append(np)
    # 重新写其余段文字
    if len(paras) > 1:
        all_p = tf.paragraphs
        for i, extra in enumerate(paras[1:], start=1):
            tp = all_p[i]
            for rr in list(tp.runs):
                rr._r.getparent().remove(rr._r)
            nr = tp.add_run()
            nr.text = extra
            apply_font(nr)


# ============ 24页文本内容映射 (页idx -> {shape路径: 文字}) ============
# 数据以论文为准，模型命名严格沿用论文
FILL = {
    # 页0 封面
    0: {
        "0": ["面向多变量时间序列的", "预测与预测驱动异常检测方法研究"],
        "2>1": "吴子澳",
        "3>1": "（导师姓名）",
        "1": "2026 / 06 / 03",
    },
    # 页1 目录6项 (序号: grp0=01,grp1=03,grp2=05,grp3=02,grp4=04,grp5=06)
    1: {
        "0>0": "研究背景与意义",     # 01
        "3>0": "TSSM 时频预测模型",  # 02
        "1>0": "FSSM-AD 异常检测",   # 03
        "4>0": "原型系统设计实现",   # 04
        "2>0": "总结与展望",         # 05
        "5>0": "致谢",               # 06
    },
    # 页2 分隔1：研究背景
    2: {"0": "研究背景与意义"},
    # 页3 研究背景(两对比) 源16
    3: {
        "3": "研究背景：多变量时间序列的两大核心任务",
        "8": "时序预测",
        "5": ["根据历史观测值推断未来走势。", "", "广泛应用于能源调度、交通规划、", "气象预报等关键领域，是刻画系统", "正常演化规律的核心手段。"],
        "10": "异常检测",
        "6": ["从持续数据流中识别偏离正常", "模式的异常事件。", "", "对工业监测、服务器运维的风险", "预警至关重要——预测建模质量", "直接决定异常检测效果。"],
    },
    # 页4 四大挑战(四并列) 源20 — 四组: grp4(左1)/grp5(左2)/grp6(右1)/顶层7+11(右2)
    4: {
        "2": "研究现状与四大核心挑战",
        "4>0": "① 维度纠缠",
        "4>1": "时间与变量依赖串行编码，相互渗透干扰，削弱各自建模质量",
        "5>0": "② 非平稳耦合",
        "5>1": "趋势与季节成分耦合，单一结构难以同时准确捕获两种模式",
        "6>0": "③ 跨变量粗粒度",
        "6>1": "缺乏自适应发现有益变量关系的机制，难以过滤噪声变量干扰",
        "7": "④ 频域利用不足",
        "11": "异常检测仅依赖时域误差，忽略频域能量对渐变异常的刻画",
        "16": "现有方法历经 RNN → Transformer → Mamba 的演进，但在多变量时间序列的预测与异常检测中仍面临四大核心挑战",
    },
    # 页5 三大贡献(三并列) 源17
    5: {
        "0": "研究内容：三大核心贡献",
        "4": "贡献一：TSSM",
        "3": "时频状态空间预测模型，双分支并行架构解决维度纠缠、非平稳耦合、跨变量粗粒度三大问题",
        "7": "贡献二：FSSM-AD",
        "6": "频域感知异常检测模型，迁移预测能力并引入频域评分，解决频域利用不足问题",
        "10": "贡献三：原型系统",
        "9": "集预测与异常检测于一体的可视化原型系统，验证方法的工程可行性",
    },
    # 页6 分隔2：TSSM
    6: {"0": "TSSM：时频状态空间预测模型"},
    # 页7 TSSM动机(三并列) 源17
    7: {
        "0": "TSSM 研究动机：为何选择 Mamba",
        "4": "线性复杂度",
        "3": "Mamba 具备 O(L) 线性时间复杂度，相比 Transformer 的二次复杂度效率优势显著",
        "7": "选择性机制",
        "6": "选择性状态空间机制可动态关注或忽略输入不同部分，自然放大关键信号",
        "10": "灵活扫描方向",
        "9": "扫描方向可灵活控制，为分别沿时间轴与变量轴建模提供天然架构基础",
    },
    # 页8 TSSM架构(图文) 源14 — 页眉占位符 shape1
    8: {
        "1": "TSSM 整体架构",
        "2": "双分支并行解耦设计",
        "3": ["双分支并行架构，从架构层面解耦时间维度与变量维度的建模：", "", "• 上分支 TDE：沿时间轴捕捉长程时序依赖", "• 下分支 SSE：沿变量轴挖掘跨变量相关性", "• 门控融合自适应整合两分支输出", "", "经 RevIN 归一化 → 双分支编码 → 门控融合 → Mamba 建模 → 预测输出"],
    },
    # 页9 TDE(图文) 源14
    9: {
        "1": "TDE：时间分解编码器",
        "2": "显式分解，分别建模",
        "3": ["核心思想：先分解，再建模。", "", "• 滑动平均将序列显式分解为趋势成分与季节成分", "• 两成分分别独立分片嵌入到高维空间", "• 可学习门控自适应融合两种成分", "• 融合特征沿时间维送入 Mamba 长程建模", "", "针对趋势缓慢漂移与季节周期波动分别学习最优表示"],
    },
    # 页10 SSE(图文) 源14
    10: {
        "1": "SSE：频谱相似度编码器",
        "2": "频域相似度 + 稀疏聚合",
        "3": ["针对跨变量粗粒度问题的自适应聚合：", "", "• FFT 将各变量投影到频域获得频谱表示", "• 可学习马氏距离计算变量间频谱相似度矩阵", "• Gumbel-Softmax 稀疏化，仅聚合真正相关的变量", "• 聚合特征沿变量维送入 Mamba 建模", "", "根据变量实际相关性动态调整信息融合力度"],
    },
    # 页11 TSSM主实验(图表/表格) 源27
    11: {
        "1": "TSSM 主实验结果",
        "5": "7 个标准数据集 × 18 个 SOTA 基线，TSSM 取得一致最优性能",
        "7": "Weather MSE 0.227（较最强 Mamba 基线降 21.2%）、ECL 0.162、Traffic 0.395、ETTm2 0.266 均达 SOTA",
        "4": "实验结果充分验证双分支并行架构的有效性：在强跨变量依赖数据集上优势尤为突出",
    },
    # 页12 TSSM消融效率(图文) 源14
    12: {
        "1": "TSSM 消融、效率与回看分析",
        "2": "轻量高效，组件缺一不可",
        "3": ["轻量高效：仅 3.87M 参数，保持线性复杂度。", "", "• 消融实验：TDE 分解、SSE 频谱聚合、门控融合", "  三个组件缺一不可", "• 回看窗口越长性能越稳定提升", "  印证 Mamba 长程建模优势"],
    },
    # 页13 分隔3：FSSM-AD
    13: {"0": "FSSM-AD：频域感知异常检测"},
    # 页14 FSSM-AD动机(两对比) 源16
    14: {
        "3": "FSSM-AD 研究动机：预测驱动 + 频域感知",
        "8": "预测驱动",
        "5": ["异常检测本质是预测问题：", "", "正常数据上训练高精度预测模型，", "异常因偏离正常模式产生大误差，", "以预测误差作为异常评分基础——", "TSSM 的建模能力可直接迁移。"],
        "10": "频域价值",
        "6": ["频域信息的独特价值：", "", "正常数据频域能量分布稳定，", "异常导致频域结构显著偏移；", "这种偏移在时域难以察觉，", "但在频域具有显著可区分性，", "擅长检测渐变型异常。"],
    },
    # 页15 FSSM-AD架构(图文) 源14
    15: {
        "1": "FSSM-AD 整体架构",
        "2": "单通路频域预测设计",
        "3": ["单通路频域预测架构，仅 2.83M 参数：", "", "• RevIN 可逆归一化处理分布偏移", "• 频域分片 + Fourier-KAN 提取频带特征", "• CFM 能量感知通道融合聚合多变量信息", "• 频带级 Mamba + GST 门控锐化序列建模", "• 预测输出 + 双域异常评分"],
    },
    # 页16 核心机制(两对比) 源16
    16: {
        "3": "FSSM-AD 核心机制：CFM、GST 与双域评分",
        "8": "CFM + GST",
        "5": ["能量感知通道融合 CFM：", "用频域能量生成通道交互掩码，", "连续能量调制替代离散掩码。", "", "门控锐化温度 GST：", "可学习温度参数锐化门控信号，", "增强模型对异常时间步的敏感性。"],
        "10": "双域异常评分",
        "6": ["S(t) = 时域预测误差", "        + λ · 频域能量偏差（λ=0.2）", "", "• 时域：捕获突变型异常", "• 频域：捕获渐变型异常", "", "采用同行通用 Point-Adjust 协议评估"],
    },
    # 页17 FSSM-AD主实验(图表/表格) 源27
    17: {
        "1": "FSSM-AD 主实验结果",
        "5": "5 个标准数据集 × 4 个评价指标共 20 个评测点，FSSM-AD 取得 16 项最优",
        "7": "Aff-F1 在全部 5 个数据集均排名第一：PSM 0.871、SMD 0.819，显著超越现有方法",
        "4": "展现极强的综合检测能力：在异常比例 4.2%~27.8% 的多样数据集上均稳健领先",
    },
    # 页18 FSSM-AD消融可视化(图文) 源14
    18: {
        "1": "FSSM-AD 消融、效率与可视化",
        "2": "轻量高效，全场景稳健",
        "3": ["轻量高效（2.83M 参数）+ 全场景稳健。", "", "• 消融验证频域分片、CFM、GST、双域评分", "  各组件均显著贡献", "• 异常比例 4.2%~27.8% 宽范围稳健领先", "• 可视化显示双域评分在渐变异常上", "  优于纯时域评分"],
    },
    # 页19 分隔4：系统
    19: {"0": "原型系统设计与实现"},
    # 页20 系统架构(图文) 源14
    20: {
        "1": "系统架构：前后端分离设计",
        "2": "三层架构 + 八大模块",
        "3": ["前端 Vue 3 + Element Plus 交互界面，", "后端 FastAPI 提供 RESTful API，", "模型引擎层工厂模式统一管理九种模型。", "", "八大功能模块：仪表盘、数据管理、模型", "管理、模型训练、时序预测、异常检测、", "结果可视化、实验对比——覆盖完整工作流"],
    },
    # 页21 系统截图(多端样机) 源38 - 仅图片, 标题在占位符
    21: {
        "2": "系统功能展示",
    },
    # 页22 总结展望(三并列) 源17
    22: {
        "0": "总结与展望",
        "4": "贡献一：TSSM",
        "3": "时频双分支预测模型，Weather/ECL/Traffic/ETTm2 达到 SOTA，仅 3.87M 参数",
        "7": "贡献二：FSSM-AD",
        "6": "预测驱动频域感知异常检测，20 点 16 项 SOTA，Aff-F1 全数据集第一，仅 2.83M 参数",
        "10": "贡献三：原型系统",
        "9": "集预测与异常检测的可视化系统。未来：统一多任务框架 · 在线增量学习 · 工业部署",
    },
    # 页23 致谢 源58
    23: {
        "5": ["衷心感谢各位评委老师在百忙之中", "审阅论文并参加今天的答辩。", "", "感谢我的导师在研究过程中的悉心指导，", "感谢课题组各位同学的帮助与支持，", "感谢我的家人一路以来的理解与陪伴。", "", "恳请各位老师批评指正，谢谢！"],
    },
}


def main():
    prs = Presentation(INPUT)
    total_filled = 0
    for idx, mapping in FILL.items():
        slide = prs.slides[idx]
        for path, text in mapping.items():
            try:
                sh = get_shape_by_path(slide, path)
                if not sh.has_text_frame:
                    print(f"  WARN 页{idx} {path} 无文本框，跳过")
                    continue
                set_text_keep_style(sh, text)
                total_filled += 1
            except Exception as e:
                print(f"  ERROR 页{idx} {path}: {e}")
    prs.save(OUTPUT)
    print(f"\n=== 填充完成: {OUTPUT} ===")
    print(f"共填充 {total_filled} 个文本框")


if __name__ == "__main__":
    main()
