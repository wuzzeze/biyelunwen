### chapter4-fssm-ad ###
将 FSSM-AD 异常检测任务整合到项目统一入口架构中，参照 Time-Series-Library 的实现方式，新建异常检测实验类、数据加载器和 shell 脚本，使其能像预测任务一样通过 run.py 统一入口运行。

# 将 FSSM-AD 整合到统一入口架构

## User Review Required

> [!IMPORTANT]
> 1. 整合后，异常检测任务通过 `python run.py --task_name anomaly_detection --model FSSM_AD --data PSM` 运行
> 2. 保留 `run_anomaly.py` 作为独立快速测试脚本，不删除
> 3. FSSM-AD 模型的 `forward()` 返回 `(x_recon, energy_scores)` 两个值，需要在实验类中适配
> 4. 参照 Time-Series-Library 的 `exp_anomaly_detection.py` 实现，但增加 FSSM-AD 特有的双域异常评分逻辑

---

## Proposed Changes

### 数据加载层

#### [MODIFY] [data_loader.py](file:///Users/wuziao/PycharmProjects/SAMBA/data_provider/data_loader.py)

在文件末尾追加 5 个异常检测数据集类（PSMSegLoader、MSLSegLoader、SMAPSegLoader、SMDSegLoader、SWATSegLoader），直接参照 Time-Series-Library 的实现，使用 StandardScaler 标准化、滑动窗口切分、train/val/test 三种模式。

#### [MODIFY] [data_factory.py](file:///Users/wuziao/PycharmProjects/SAMBA/data_provider/data_factory.py)

- 在 `data_dict` 中注册 5 个异常检测数据集
- 在 `data_provider()` 函数中增加 `task_name == 'anomaly_detection'` 分支

---

### 实验类层

#### [NEW] [exp_anomaly_detection.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_anomaly_detection.py)

新建异常检测实验类 `Exp_Anomaly_Detection`，继承 `Exp_Basic`，参照 Time-Series-Library 实现，包含：
- `train()`: 使用 MSE 重构损失训练，支持 early stopping
- `vali()`: 验证集评估
- `test()`: 异常检测评估流程
  - 在训练集上统计重构误差分布
  - 在测试集上计算重构误差
  - 使用百分位数阈值 + adjustment 函数
  - 计算 Accuracy / Precision / Recall / F1
  - 结果写入 `result_anomaly_detection.txt`
- 适配 FSSM-AD 模型返回 `(x_recon, energy_scores)` 的特殊情况

#### [MODIFY] [exp_basic.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_basic.py)

在 `model_dict` 中注册 FSSM_AD 模型：
```python
from model import ..., FSSM_AD
# model_dict 中添加:
'FSSM_AD': FSSM_AD,
```

---

### 入口层

#### [MODIFY] [run.py](file:///Users/wuziao/PycharmProjects/SAMBA/run.py)

- 添加 `--task_name` 参数（默认 `long_term_forecast`）
- 添加 `--anomaly_ratio` 参数
- 根据 `task_name` 选择实验类：
  - `long_term_forecast` → `Exp_Long_Term_Forecast`（现有逻辑不变）
  - `anomaly_detection` → `Exp_Anomaly_Detection`（新增）

---

### Shell 脚本层

#### [NEW] [scripts/FSSM_AD/PSM.sh](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/FSSM_AD/PSM.sh)

PSM 数据集运行脚本，配置 FSSM-AD 模型参数。

#### [NEW] [scripts/FSSM_AD/MSL.sh](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/FSSM_AD/MSL.sh)

MSL 数据集运行脚本。

#### [NEW] [scripts/FSSM_AD/SMAP.sh](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/FSSM_AD/SMAP.sh)

SMAP 数据集运行脚本。

#### [NEW] [scripts/FSSM_AD/SMD.sh](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/FSSM_AD/SMD.sh)

SMD 数据集运行脚本。

#### [NEW] [scripts/FSSM_AD/SWaT.sh](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/FSSM_AD/SWaT.sh)

SWaT 数据集运行脚本。

---

## Verification Plan

### Automated Tests
- `python -c "import ast; ast.parse(open('experiments/exp_anomaly_detection.py').read())"` 语法检查
- `python -c "from experiments.exp_anomaly_detection import Exp_Anomaly_Detection"` 导入检查
- `python -c "from data_provider.data_factory import data_provider"` 数据工厂导入检查

### Manual Verification
- 用户下载 PSM 数据集后，运行 `bash scripts/FSSM_AD/PSM.sh` 验证完整流程


updateAtTime: 2026/4/14 11:48:35

planId: 8e73f979-10e8-4b9a-9bb5-b06856b68872