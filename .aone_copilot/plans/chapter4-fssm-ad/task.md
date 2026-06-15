### chapter4-fssm-ad ###
## 整合 FSSM-AD 到统一入口任务清单

### 数据加载层
- [x] 1.1 在 `data_provider/data_loader.py` 末尾追加 PSMSegLoader 类
- [x] 1.2 在 `data_provider/data_loader.py` 末尾追加 MSLSegLoader 类
- [x] 1.3 在 `data_provider/data_loader.py` 末尾追加 SMAPSegLoader 类
- [x] 1.4 在 `data_provider/data_loader.py` 末尾追加 SMDSegLoader 类
- [x] 1.5 在 `data_provider/data_loader.py` 末尾追加 SWATSegLoader 类
- [x] 1.6 修改 `data_provider/data_factory.py`：注册数据集 + 添加 anomaly_detection 分支

### 实验类层
- [x] 2.1 新建 `experiments/exp_anomaly_detection.py`：实现 Exp_Anomaly_Detection 类
- [x] 2.2 修改 `experiments/exp_basic.py`：注册 FSSM_AD 模型

### 入口层
- [x] 3.1 修改 `run.py`：添加 --task_name 和 --anomaly_ratio 参数，添加任务类型分支

### Shell 脚本层
- [x] 4.1 新建 `scripts/FSSM_AD/PSM.sh`
- [x] 4.2 新建 `scripts/FSSM_AD/MSL.sh`
- [x] 4.3 新建 `scripts/FSSM_AD/SMAP.sh`
- [x] 4.4 新建 `scripts/FSSM_AD/SMD.sh`
- [x] 4.5 新建 `scripts/FSSM_AD/SWaT.sh`

### 验证
- [x] 5.1 语法检查和导入验证
- [x] 5.2 更新 task.md 同步进度

updateAtTime: 2026/4/14 11:48:35

planId: 8e73f979-10e8-4b9a-9bb5-b06856b68872