### 论文预测驱动改造 ###

# 任务清单

## 第三章论文修改
- [x] 1. 将 chapter3.tex 中步骤(4)门控特征融合从独立段落降级为步骤(3)末尾的简短说明，删除独立的3个公式段落，将原步骤(5)改为步骤(4)
- [x] 2. 精简 chapter3.tex 消融实验中 w/o Gate 的分析段落（第481行附近），从当前的4-5句话精简为2-3句话

## 第四章论文修改（预测驱动改造）
- [x] 3. 将 chapter4.tex 第14-30行的"基于重构的异常检测范式"小节改为"基于预测的异常检测范式"，重写内容介绍 forecasting-based anomaly detection
- [x] 4. 修改 chapter4.tex 研究目标小节（第42-56行），将"重构"表述改为"预测"
- [x] 5. 修改 chapter4.tex 模型整体框架（第59-92行），将模型目标、步骤(5)等从"重构"改为"预测"
- [x] 6. 修改 chapter4.tex 双域异常评分小节（第221-246行），将"重构误差"改为"预测误差"，更新公式符号
- [x] 7. 修改 chapter4.tex 消融实验分析段落（第380-430行），将所有"重构"替换为"预测"
- [x] 8. 修改 chapter4.tex 可视化分析段落（第435-467行），将"重构误差"改为"预测误差"
- [x] 9. 修改 chapter4.tex 本章小结（第467行至末尾），将"重构"改为"预测"，强调与第三章的联系

## 模型代码修改
- [x] 10. 修改 model/FSSM_AD.py：新增 pred_len 配置，将 FlattenHead_AD 输出维度从 seq_len 改为 pred_len
- [x] 11. 修改 model/FSSM_AD.py：更新 forward() 方法，输出从 x_recon [B,T,N] 改为 x_pred [B,F,N]
- [x] 12. 修改 model/FSSM_AD.py：更新文件头注释和 compute_anomaly_score 方法
- [x] 13. 修改 layers/fssm_ad_modules.py：更新 FlattenHead_AD 类的参数名和注释
- [x] 14. 运行 model/FSSM_AD.py 的独立测试，验证输出维度正确

## 架构图更新
- [x] 15. 修改 fssm_ad_architecture.svg 中的"Reconstruction"文字为"Prediction Head"，更新输出维度标注
- [x] 16. 重新生成 fssm_ad_architecture.pdf

## 验证
- [x] 17. 编译 LaTeX 验证无语法错误（如果环境支持）


updateAtTime: 2026/4/21 14:56:14

planId: 