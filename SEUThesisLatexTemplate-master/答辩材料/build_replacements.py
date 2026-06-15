# -*- coding: utf-8 -*-
"""
构建 replacement-text.json。
关键约束：replace.py 会清空所有未在 JSON 中指定 paragraphs 的文本框，
因此每页必须显式保留"止于至善"装饰框，目录页需保留页码装饰框。
数据一切以论文 chapters/*.tex 为准。
"""
import json

# 读取原始 inventory（用于复制需保留但不改文字的装饰框，如页码、止于至善）
inv = json.load(open('答辩材料/text-inventory.json'))

R = {}  # 最终替换字典


def para(text, **kw):
    d = {"text": text}
    d.update(kw)
    return d


def keep(slide_key, shape_key):
    """原样保留某文本框（复制其 paragraphs）"""
    return inv[slide_key][shape_key].get("paragraphs", [])


# ============ 页1 封面 (slide-0) ============
R["slide-0"] = {
    "shape-0": {"paragraphs": [para("硕士学位论文答辩")]},
    "shape-1": {"paragraphs": [para("面向多变量时间序列的预测与预测驱动异常检测方法研究")]},
    "shape-2": {"paragraphs": [para("Forecasting and Anomaly Detection for MTS", font_size=18)]},
    "shape-3": {"paragraphs": [para("答辩人：【答辩人姓名】")]},
    "shape-4": {"paragraphs": [para("指导老师：【导师姓名】")]},
    "shape-5": {"paragraphs": [para("答辩日期：【答辩日期】")]},
    "shape-6": {"paragraphs": keep("slide-0", "shape-6")},  # 止于至善
}

# ============ 页2 目录 (slide-1) ============
# 6个章节标题 + 页码装饰框(01-06)原样保留
toc_titles = {
    "shape-0": "研究背景与意义",
    "shape-1": "TSSM 时频状态空间预测模型",
    "shape-4": "FSSM-AD 频域感知异常检测",
    "shape-5": "系统设计与实现",
    "shape-8": "总结与展望",
    "shape-9": "致谢",
}
R["slide-1"] = {}
for sk in inv["slide-1"].keys():
    if sk in toc_titles:
        R["slide-1"][sk] = {"paragraphs": [para(toc_titles[sk])]}
    else:
        # 页码装饰框、止于至善 原样保留
        R["slide-1"][sk] = {"paragraphs": keep("slide-1", sk)}

# ============ 页3 分隔：研究背景 (slide-2) ============
R["slide-2"] = {
    "shape-0": {"paragraphs": [para("研究背景与意义")]},
    "shape-1": {"paragraphs": [para("Background and Significance")]},
    "shape-2": {"paragraphs": keep("slide-2", "shape-2")},
}

# ============ 分隔页：TSSM (slide-6) ============
R["slide-6"] = {
    "shape-0": {"paragraphs": [para("TSSM：多变量时间序列预测方法")]},
    "shape-1": {"paragraphs": [para("Time-Frequency State Space Model")]},
    "shape-2": {"paragraphs": keep("slide-6", "shape-2")},
}

# ============ 分隔页：FSSM-AD (slide-13) ============
R["slide-13"] = {
    "shape-0": {"paragraphs": [para("FSSM-AD：预测驱动的异常检测方法")]},
    "shape-1": {"paragraphs": [para("FSSM-AD: Anomaly Detection")]},
    "shape-2": {"paragraphs": keep("slide-13", "shape-2")},
}

# ============ 分隔页：系统 (slide-19) ============
R["slide-19"] = {
    "shape-0": {"paragraphs": [para("系统设计与实现")]},
    "shape-1": {"paragraphs": [para("System Design and Implementation")]},
    "shape-2": {"paragraphs": keep("slide-19", "shape-2")},
}

# ============ 页24 致谢 (slide-23) ============
R["slide-23"] = {
    "shape-0": {"paragraphs": [para("感谢各位评委老师的")]},
    "shape-1": {"paragraphs": [para("批评指正！")]},
    "shape-2": {"paragraphs": [para("Thanks For Your Guidance")]},
    "shape-3": {"paragraphs": [para("答辩人：【答辩人姓名】")]},
    "shape-4": {"paragraphs": [para("指导老师：【导师姓名】")]},
    "shape-5": {"paragraphs": [para("答辩日期：【答辩日期】")]},
    "shape-6": {"paragraphs": keep("slide-23", "shape-6")},
}

# ============ 页4 研究背景 (slide-3, 版式:图示14 上下两块) ============
# shape-1 上标题 / shape-2 上正文 / shape-3 下标题 / shape-4 下正文
R["slide-3"] = {
    "shape-0": {"paragraphs": [para("研究背景：多变量时间序列无处不在")]},
    "shape-1": {"paragraphs": [para("应用价值")]},
    "shape-2": {"paragraphs": [para("能源、交通、气象、工业监测等领域产生海量多变量时间序列，精准的预测与异常检测对调度优化、风险预警具有重要价值")]},
    "shape-3": {"paragraphs": [para("两大核心任务")]},
    "shape-4": {"paragraphs": [para("预测：刻画正常演化规律；异常检测：识别偏离正常模式的事件。二者紧密关联——预测建模质量直接决定预测驱动异常检测的效果")]},
    "shape-5": {"paragraphs": keep("slide-3", "shape-5")},
}

# ============ 页5 研究现状与四大挑战 (slide-4, 版式:图示19 层次关系/对称) ============
# shape-2/3/6 小标题, shape-1/4/5 正文, shape-7/8 主副标题
R["slide-4"] = {
    "shape-0": {"paragraphs": [para("研究现状与核心挑战")]},
    "shape-2": {"paragraphs": [para("挑战二·非平稳")]},
    "shape-1": {"paragraphs": [para("趋势与季节成分耦合，单一结构模型难以同时准确捕获两种模式")]},
    "shape-3": {"paragraphs": [para("挑战一·维度纠缠")]},
    "shape-4": {"paragraphs": [para("时间依赖与变量依赖串行编码，相互渗透纠缠，削弱各自建模质量")]},
    "shape-6": {"paragraphs": [para("挑战三·跨变量粗粒度")]},
    "shape-5": {"paragraphs": [para("缺乏自适应发现有益变量关系的机制，难以过滤噪声变量干扰")]},
    "shape-7": {"paragraphs": [para("RNN → Transformer → Mamba")]},
    "shape-8": {"paragraphs": [para("挑战四：异常检测仅用时域误差，忽略频域信息")]},
    "shape-9": {"paragraphs": keep("slide-4", "shape-9")},
}

# ============ 页6 研究内容：四问题↔三贡献 (slide-5, 版式:图示13 三列并列) ============
R["slide-5"] = {
    "shape-0": {"paragraphs": [para("研究内容与主要贡献")]},
    "shape-1": {"paragraphs": [para("贡献一：TSSM 预测模型")]},
    "shape-2": {"paragraphs": [para("贡献二：FSSM-AD 检测方法")]},
    "shape-3": {"paragraphs": [para("贡献三：原型系统")]},
    "shape-4": {"paragraphs": [para("时频状态空间模型，双分支并行解耦时间/变量依赖，TDE 显式分解趋势季节，SSE 频谱相似度自适应聚合，解决挑战一二三")]},
    "shape-5": {"paragraphs": [para("预测驱动的频域感知异常检测，频域分片 + 跨频带融合 + 时频双域评分，解决挑战四")]},
    "shape-6": {"paragraphs": [para("集成预测与异常检测的可视化原型系统，支持训练监控、在线预测与异常告警")]},
    "shape-7": {"paragraphs": keep("slide-5", "shape-7")},
}

# ============ 页8 TSSM 研究动机 (slide-7, 版式:图示13 三列并列) ============
R["slide-7"] = {
    "shape-0": {"paragraphs": [para("TSSM 研究动机：三大建模难题")]},
    "shape-1": {"paragraphs": [para("维度纠缠")]},
    "shape-2": {"paragraphs": [para("非平稳耦合")]},
    "shape-3": {"paragraphs": [para("跨变量粗粒度")]},
    "shape-4": {"paragraphs": [para("时间依赖与变量依赖串行编码，先编码维度渗透到后者，需并行架构在独立通路分别建模")]},
    "shape-5": {"paragraphs": [para("趋势与季节成分相互耦合，单一结构难以兼顾，需显式分解两种时间成分")]},
    "shape-6": {"paragraphs": [para("并非所有变量都有益，需自适应发现有益变量关系，过滤噪声干扰")]},
    "shape-7": {"paragraphs": keep("slide-7", "shape-7")},
}

# ============ 页9 TSSM 整体架构 (slide-8, 版式:图示15) — 主图区放 tssm_framework ============
R["slide-8"] = {
    "shape-0": {"paragraphs": [para("TSSM 整体架构：双分支并行解耦")]},
    "shape-1": {"paragraphs": [para("基于状态空间模型(Mamba)的双分支并行架构：时间分支 TDE 与变量分支 SSE 在独立通路建模，门控融合后由 MLP 预测头输出，线性复杂度 O(L)")]},
    "shape-2": {"paragraphs": [para("TDE 时间分支")]},
    "shape-3": {"paragraphs": [para("SSE 变量分支")]},
    "shape-4": {"paragraphs": [para("Mamba 沿时间轴扫描，建模长程顺序依赖")]},
    "shape-5": {"paragraphs": [para("Mamba 沿变量轴扫描，建模跨变量依赖")]},
    "shape-6": {"paragraphs": [para("门控融合")]},
    "shape-7": {"paragraphs": [para("RevIN")]},
    "shape-8": {"paragraphs": [para("可学习门控向量动态调节两分支权重")]},
    "shape-9": {"paragraphs": [para("可逆实例归一化缓解分布偏移")]},
    "shape-10": {"paragraphs": keep("slide-8", "shape-10")},
}

# ============ 页10 TDE 时间分解编码器 (slide-9, 图示14 上下两块) — 配 tde_architecture ============
R["slide-9"] = {
    "shape-0": {"paragraphs": [para("TDE：时间分解编码器")]},
    "shape-1": {"paragraphs": [para("显式分解 + 门控融合")]},
    "shape-2": {"paragraphs": [para("滑动平均将序列显式分解为趋势成分与季节成分，分别经独立分片嵌入映射到高维空间，再通过可学习门控自适应融合")]},
    "shape-3": {"paragraphs": [para("Mamba 长程时间建模")]},
    "shape-4": {"paragraphs": [para("融合特征沿时间维度送入多层 Mamba，利用选择性扫描机制对趋势转折点与周期峰值分配更多建模资源，应对时间模式异质性")]},
    "shape-5": {"paragraphs": keep("slide-9", "shape-5")},
}

# ============ 页11 SSE 频谱相似度编码器 (slide-10, 图示14) — 配 sse_architecture ============
R["slide-10"] = {
    "shape-0": {"paragraphs": [para("SSE：频谱相似度编码器")]},
    "shape-1": {"paragraphs": [para("频域相似度度量")]},
    "shape-2": {"paragraphs": [para("将变量经 FFT 投影到频域，基于可学习马氏距离计算变量间频谱相似度矩阵，发现变量内在相似性")]},
    "shape-3": {"paragraphs": [para("可微分稀疏聚合")]},
    "shape-4": {"paragraphs": [para("Gumbel-Softmax 采样实现可微分稀疏软聚合，每个变量选择性融合最相似少数变量信息，过滤噪声；再沿变量维度送入 Mamba")]},
    "shape-5": {"paragraphs": keep("slide-10", "shape-5")},
}

# ============ 页12 TSSM 主实验结果 (slide-11, 图示23) — 配 tssm_radar ============
R["slide-11"] = {
    "shape-0": {"paragraphs": [para("TSSM 主实验结果")]},
    "shape-1": {"paragraphs": [para("7 数据集对比 18 个 SOTA 基线")]},
    "shape-2": {"paragraphs": [para("Weather/ECL/Traffic/ETTm2 达 SOTA")]},
    "shape-3": {"paragraphs": keep("slide-11", "shape-3")},
}

# ============ 页13 TSSM 消融+效率+回看 (slide-12, 图示24) — 配 lookback_analysis ============
R["slide-12"] = {
    "shape-0": {"paragraphs": [para("TSSM 消融、效率与回看窗口分析")]},
    "shape-1": {"paragraphs": [para("轻量高效")]},
    "shape-2": {"paragraphs": [para("仅 3.87M 参数，线性复杂度")]},
    "shape-3": {"paragraphs": [para("消融实验证明 TDE 显式分解、SSE 频谱聚合、门控融合三个组件缺一不可；回看窗口越长性能越稳定提升，体现 SSM 长程建模优势")]},
    "shape-4": {"paragraphs": [para("关键结论")]},
    "shape-5": {"paragraphs": keep("slide-12", "shape-5")},
}

# ============ 页15 FSSM-AD 研究动机 (slide-14, 图示14) — 配 freq_patching_vis ============
R["slide-14"] = {
    "shape-0": {"paragraphs": [para("FSSM-AD 研究动机：预测驱动 + 频域感知")]},
    "shape-1": {"paragraphs": [para("迁移预测能力到异常检测")]},
    "shape-2": {"paragraphs": [para("异常检测本质是预测问题：正常数据训练高精度预测模型，异常因偏离正常模式产生大误差作为检测信号，TSSM 的建模能力可直接迁移")]},
    "shape-3": {"paragraphs": [para("频域信息的独特价值")]},
    "shape-4": {"paragraphs": [para("正常数据频域能量分布稳定，异常导致频域结构偏移；这种偏移在时域难察觉但在频域可区分，擅长检测渐变型异常")]},
    "shape-5": {"paragraphs": keep("slide-14", "shape-5")},
}

# ============ 页16 FSSM-AD 整体架构 (slide-15, 图示15) — 配 fssm_ad_architecture ============
R["slide-15"] = {
    "shape-0": {"paragraphs": [para("FSSM-AD 整体架构：单通路频域设计")]},
    "shape-1": {"paragraphs": [para("单通路频域预测架构：RevIN → 频域分片+Fourier-KAN → 能量感知通道融合 CFM → 频带级 Mamba+门控锐化 GST → 预测输出 + 双域异常评分，仅 2.83M 参数")]},
    "shape-2": {"paragraphs": [para("频域分片")]},
    "shape-3": {"paragraphs": [para("CFM 通道融合")]},
    "shape-4": {"paragraphs": [para("FFT 投影频域，滑窗划分频带 Patch，KAN 捕获周期结构")]},
    "shape-5": {"paragraphs": [para("能量特征生成通道交互掩码，动态调整跨变量融合强度")]},
    "shape-6": {"paragraphs": [para("频带级 Mamba+GST")]},
    "shape-7": {"paragraphs": [para("双域评分")]},
    "shape-8": {"paragraphs": [para("频带序列选择性扫描，温度参数锐化门控增强异常区分度")]},
    "shape-9": {"paragraphs": [para("融合时域预测误差与频域能量偏差两个互补信号")]},
    "shape-10": {"paragraphs": keep("slide-15", "shape-10")},
}

# ============ 页17 核心机制 CFM+GST+双域评分 (slide-16, 图示14) — 配 dual_score_vis ============
R["slide-16"] = {
    "shape-0": {"paragraphs": [para("核心机制：CFM、GST 与双域评分")]},
    "shape-1": {"paragraphs": [para("CFM + GST")]},
    "shape-2": {"paragraphs": [para("能量感知通道融合 CFM 用频域能量生成交互掩码，连续能量调制替代离散掩码；门控锐化温度 GST 用可学习温度锐化门控信号，增强异常敏感性")]},
    "shape-3": {"paragraphs": [para("双域异常评分")]},
    "shape-4": {"paragraphs": [para("S(t)=时域预测误差 + λ·频域能量偏差（λ=0.2）。时域捕获突变型异常，频域捕获渐变型异常，采用同行通用 Point-Adjust 协议评估")]},
    "shape-5": {"paragraphs": keep("slide-16", "shape-5")},
}

# ============ 页18 FSSM-AD 主实验结果 (slide-17, 图示23) — 配 fssm_ad_radar ============
R["slide-17"] = {
    "shape-0": {"paragraphs": [para("FSSM-AD 主实验结果")]},
    "shape-1": {"paragraphs": [para("5 数据集 × 4 指标，20 点中 16 项 SOTA")]},
    "shape-2": {"paragraphs": [para("Aff-F1 与 VUS-PR 全部 5 数据集排名第一")]},
    "shape-3": {"paragraphs": keep("slide-17", "shape-3")},
}

# ============ 页19 FSSM-AD 消融+效率+可视化 (slide-18, 图示24) — 配 anomaly_detection_vis ============
R["slide-18"] = {
    "shape-0": {"paragraphs": [para("FSSM-AD 消融、效率与异常可视化")]},
    "shape-1": {"paragraphs": [para("轻量高效 + 全场景稳健")]},
    "shape-2": {"paragraphs": [para("仅 2.83M 参数")]},
    "shape-3": {"paragraphs": [para("消融验证频域分片、CFM、GST、双域评分各组件有效；在异常比例 4.2%~27.8% 的多样数据集上均稳健领先，周期性强、频域特征显著场景优势最突出")]},
    "shape-4": {"paragraphs": [para("关键结论")]},
    "shape-5": {"paragraphs": keep("slide-18", "shape-5")},
}

# ============ 页21 系统架构+功能 (slide-20, 图示15) — 配 system_architecture ============
R["slide-20"] = {
    "shape-0": {"paragraphs": [para("系统设计：前后端分离架构")]},
    "shape-1": {"paragraphs": [para("前端 Vue 3 + Element Plus 构建交互界面，后端 FastAPI 提供 RESTful API，模型引擎层通过工厂模式统一管理九种深度学习模型，支持便捷接入新模型")]},
    "shape-2": {"paragraphs": [para("八大功能模块")]},
    "shape-3": {"paragraphs": [para("三层架构")]},
    "shape-4": {"paragraphs": [para("仪表盘、数据管理、模型管理、模型训练、时序预测、异常检测、结果可视化、实验对比")]},
    "shape-5": {"paragraphs": [para("前端展示层、后端服务层、模型引擎层，异步执行避免阻塞")]},
    "shape-6": {"paragraphs": [para("无需编码")]},
    "shape-7": {"paragraphs": [para("低门槛")]},
    "shape-8": {"paragraphs": [para("图形化界面，覆盖从数据导入到结果分析的完整工作流")]},
    "shape-9": {"paragraphs": [para("降低模型使用的技术门槛")]},
    "shape-10": {"paragraphs": keep("slide-20", "shape-10")},
}

# ============ 页22 系统界面展示 (slide-21, 图示13 三列) — 配 4张截图 ============
R["slide-21"] = {
    "shape-0": {"paragraphs": [para("系统功能展示")]},
    "shape-1": {"paragraphs": [para("训练监控")]},
    "shape-2": {"paragraphs": [para("时序预测")]},
    "shape-3": {"paragraphs": [para("异常检测")]},
    "shape-4": {"paragraphs": [para("实时展示训练损失与学习率曲线，自动保存最优权重")]},
    "shape-5": {"paragraphs": [para("可视化预测曲线与真实值对比，输出 MSE/MAE 指标")]},
    "shape-6": {"paragraphs": [para("异常区间可视化标注，输出 Precision/Recall/F1 指标")]},
    "shape-7": {"paragraphs": keep("slide-21", "shape-7")},
}

# ============ 页23 总结与展望 (slide-22, 图示19 层次/对称) ============
R["slide-22"] = {
    "shape-0": {"paragraphs": [para("总结与展望")]},
    "shape-2": {"paragraphs": [para("贡献二：FSSM-AD")]},
    "shape-1": {"paragraphs": [para("预测驱动频域感知异常检测，20 点 16 项 SOTA，Aff-F1 全数据集第一")]},
    "shape-3": {"paragraphs": [para("贡献一：TSSM")]},
    "shape-4": {"paragraphs": [para("时频双分支预测模型，Weather/ECL/Traffic/ETTm2 达到 SOTA")]},
    "shape-6": {"paragraphs": [para("贡献三：原型系统")]},
    "shape-5": {"paragraphs": [para("集成预测与异常检测的可视化系统，八大模块降低使用门槛")]},
    "shape-7": {"paragraphs": [para("未来：统一多任务框架 · 在线增量学习 · 工业场景部署")]},
    "shape-8": {"paragraphs": [para("从预测到预测驱动异常检测的递进式研究体系")]},
    "shape-9": {"paragraphs": keep("slide-22", "shape-9")},
}

json.dump(R, open('答辩材料/replacement-text.json', 'w'),
          ensure_ascii=False, indent=1)
print("已写入全部页替换内容，共", len(R), "页")
print("覆盖 slide:", sorted(int(k.split('-')[1]) for k in R.keys()))
print("当前已覆盖 slide:", sorted(int(k.split('-')[1]) for k in R.keys()))
