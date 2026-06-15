### 第一章审查修复 ###
修复第一章绪论中发现的跨章一致性问题和引用格式问题，包括：修正"时域重构误差"为"时域预测误差"、补充遗漏的GST模块描述、将文献综述中约30+处方法名/作者名引用从\cite改为\citen、在论文结构安排中补充GST描述。


# 第一章绪论审查修复

修复第一章绪论中与三四章的跨章一致性问题和引用格式问题。

## Proposed Changes

### 跨章一致性修复

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

**修复1：「时域重构误差」→「时域预测误差」（严重）**

在"本文研究内容"第(2)条 FSSM-AD 描述中（约L84），原文：
```
双域异常评分机制融合时域重构误差和频域能量偏差
```
修改为：
```
双域异常评分机制融合时域预测误差和频域能量偏差
```

> [!IMPORTANT]
> "重构"和"预测"是两种不同的异常检测范式。第四章 FSSM-AD 明确采用预测驱动范式，必须与技术章节保持一致。

**修复2：补充 GST 模块描述（中等）**

在"本文研究内容"第(2)条 FSSM-AD 描述中，当前仅列出3个核心模块，需补充第4个模块 GST：

原文（约L84）：
```
能量感知通道融合模块利用频域能量特征自适应地生成通道间的交互掩码，动态调整跨变量信息融合的强度。双域异常评分机制融合时域重构误差和频域能量偏差两个互补的异常信号
```
修改为：
```
能量感知通道融合模块利用频域能量特征自适应地生成通道间的交互掩码，动态调整跨变量信息融合的强度。门控锐化温度机制通过可学习的温度参数和门控网络动态调节异常评分的区分度。双域异常评分机制融合时域预测误差和频域能量偏差两个互补的异常信号
```

**修复3：论文结构安排中补充 GST（中等）**

在论文结构安排对第四章的描述中，当前列出的核心模块为"频域分片与 Fourier-KAN 投影、能量感知通道融合模块和双域异常评分机制"，需补充 GST：

原文（约L109）：
```
包括频域分片与 Fourier-KAN 投影、能量感知通道融合模块和双域异常评分机制
```
修改为：
```
包括频域分片与 Fourier-KAN 投影、能量感知通道融合模块、门控锐化温度机制和双域异常评分机制
```

---

### 引用格式修复

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

**修复4：文献综述 ~30+ 处 `\cite` → `\citen`（严重）**

判断规则：当引用作为句子的语法成分（主语、宾语等）出现时使用 `\citen`（行内引用）；当引用仅作为句末标注时保留 `\cite`（上标引用）。

需要修改的引用（方法名/作者名作为句子主语或成分）：

1.2.1 基于预测的多变量时间序列分析方法：
- `LSTNet\cite{lai2018lstnet}` → `LSTNet\citen{lai2018lstnet}`
- `DeepAR\cite{salinas2020deepar}` → `DeepAR\citen{salinas2020deepar}`
- `Transformer\cite{vaswani2017attention}` → `Transformer\citen{vaswani2017attention}`
- `Li 等人\cite{li2019enhancing}` → `Li 等人\citen{li2019enhancing}`
- `Informer\cite{zhou2021informer}` → `Informer\citen{zhou2021informer}`
- `Autoformer\cite{wu2021autoformer}` → `Autoformer\citen{wu2021autoformer}`
- `FEDformer\cite{zhou2022fedformer}` → `FEDformer\citen{zhou2022fedformer}`
- `PatchTST\cite{nie2023patchtst}` → `PatchTST\citen{nie2023patchtst}`
- `iTransformer\cite{liu2024itransformer}` → `iTransformer\citen{liu2024itransformer}`
- `Zeng 等人\cite{zeng2023dlinear}` → `Zeng 等人\citen{zeng2023dlinear}`
- `S4\cite{gu2022s4}` → `S4\citen{gu2022s4}`
- `SpaceTime\cite{zhang2023effectively}` → `SpaceTime\citen{zhang2023effectively}`
- `Mamba\cite{gu2023mamba}` → `Mamba\citen{gu2023mamba}`
- `TimeMachine\cite{ahamed2024timemachine}` → `TimeMachine\citen{ahamed2024timemachine}`
- `Time-SSM\cite{hu2024timessm}` → `Time-SSM\citen{hu2024timessm}`
- `SDE\cite{sde2025}` → `SDE\citen{sde2025}`
- `MoU\cite{peng2024mou}` → `MoU\citen{peng2024mou}`
- `FEDformer\cite{zhou2022fedformer}`（频域段重复出现）→ `FEDformer\citen{zhou2022fedformer}`
- `FreTS\cite{yi2024frequency}` → `FreTS\citen{yi2024frequency}`
- `FITS\cite{xu2024fits}` → `FITS\citen{xu2024fits}`
- `FreDN\cite{an2025fredn}` → `FreDN\citen{an2025fredn}`
- `Autoformer\cite{wu2021autoformer}`（分解段重复）→ `Autoformer\citen{wu2021autoformer}`
- `TimeMixer\cite{wang2024timemixer}` → `TimeMixer\citen{wang2024timemixer}`
- `Non-stationary Transformer\cite{liu2022nonstationary}` → `Non-stationary Transformer\citen{liu2022nonstationary}`
- `Crossformer\cite{zhang2023crossformer}` → `Crossformer\citen{zhang2023crossformer}`
- `iTransformer\cite{liu2024itransformer}`（跨变量段重复）→ `iTransformer\citen{liu2024itransformer}`
- `DUET\cite{cheng2025duet}` → `DUET\citen{cheng2025duet}`

1.2.2 预测驱动的时间序列异常检测方法：
- `OmniAnomaly\cite{su2019omnianomaly}` → `OmniAnomaly\citen{su2019omnianomaly}`
- `USAD\cite{audibert2020usad}` → `USAD\citen{audibert2020usad}`
- `TranAD\cite{tuli2022tranad}` → `TranAD\citen{tuli2022tranad}`
- `InterFusion\cite{li2021interfusion}` → `InterFusion\citen{li2021interfusion}`
- `Hundman 等人\cite{hundman2018detecting}` → `Hundman 等人\citen{hundman2018detecting}`
- `MTAD-GAT\cite{zhao2020mtadgat}` → `MTAD-GAT\citen{zhao2020mtadgat}`
- `MAD-GAN\cite{li2019madgan}` → `MAD-GAN\citen{li2019madgan}`
- `GDN\cite{deng2021gdn}` → `GDN\citen{deng2021gdn}`
- `Anomaly Transformer\cite{xu2022anomaly}` → `Anomaly Transformer\citen{xu2022anomaly}`
- `DCdetector\cite{yang2023dcdetector}` → `DCdetector\citen{yang2023dcdetector}`
- `TFAD\cite{zhang2022tfad}` → `TFAD\citen{zhang2022tfad}`
- `CATCH\cite{wu2024catch}` → `CATCH\citen{wu2024catch}`
- `FKM-AD\cite{wang2024fkm}` → `FKM-AD\citen{wang2024fkm}`

> [!WARNING]
> 以下引用应**保留** `\cite`（上标引用），因为它们是句末纯标注，不作为句子成分：
> - `\cite{wen2023transformers}`（L33 句末标注）
> - `\cite{hochreiter1997lstm}`（定义术语的括号内）
> - `\cite{cho2014gru}`（定义术语的括号内）
> - `\cite{bai2018tcn}`（定义术语的括号内）
> - `\cite{yi2023survey}`（句末标注）
> - `\cite{nie2023patchtst}`（L55 句末标注）
> - `\cite{darban2022deep}`（句末标注）
> - `\cite{zhao2020mtadgat,hundman2018detecting}`（句末多引用标注）
> - `\cite{sde2025}`（L77 句末标注，与L49主语位置的不同）
> - `\cite{liu2022nonstationary}`（L78 句末标注）
> - `\cite{cheng2025duet}`（L79 句末标注）
> - `\cite{zhang2022tfad}`（L81 句末标注）
> - `\cite{zhao2024rethinking,han2024mcformer}`（句末多引用标注）

---

### 编译验证

完成所有修改后，执行 `xelatex` 编译验证，确保无报错。

## Verification Plan

### Automated Tests
- 执行 `xelatex -interaction=nonstopmode main.tex` 编译验证
- 使用 `file_grep` 搜索 `时域重构误差` 确认已全部修正
- 使用 `file_grep` 搜索 chapter1.tex 中残留的方法名+`\cite{` 模式，确认无遗漏

### Manual Verification
- 用户检查编译生成的 PDF，确认第一章引用显示格式正确
- 用户确认 GST 模块描述措辞准确


updateAtTime: 2026/4/23 18:16:37

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361