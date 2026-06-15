### system-redesign ###
针对用户反馈的 5 个问题进行系统改造：清理 AdaNSMamba 残留、支持自定义模型上传（代码+权重分离管理）、增强数据集上传（CSV+NPY+自动检测）、改造结果可视化页面（汇总对比+任务选择器）。

# 系统改造第二阶段 - 模型管理/数据上传/可视化增强

## Proposed Changes

### 1. 清理 AdaNSMamba 残留

#### [MODIFY] [model_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/model_service.py)
- `parse_checkpoint_dir` 中删除 AdaNSMamba 分支，改为识别 FSSM_AD
- 已有的 AdaNSMamba checkpoint 在扫描时跳过或标记为 legacy

#### [MODIFY] [model_factory.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/engine/model_factory.py)
- 删除 AdaNSMamba 相关的 import 和分支

#### [MODIFY] [train.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/train.py)
- 注释中的 `TSSM / AdaNSMamba` 改为 `TSSM / FSSM_AD`

---

### 2. 模型管理改造 - 代码与权重分离

> [!IMPORTANT]
> 由于当前系统使用 mock 数据，自定义模型上传后不会真正执行推理。上传的模型代码和权重会被保存和注册，但训练/预测仍使用 mock 结果。

#### [MODIFY] [models.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/database/models.py)
- 新增 `ModelArchitecture` 表：存储模型架构信息（名称、描述、代码文件路径、参数说明）
- `ModelInfo` 表新增 `architecture_id` 字段关联架构表
- `ModelInfo.model_type` 注释更新

```python
class ModelArchitecture(Base):
    """模型架构表"""
    __tablename__ = "model_architectures"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    code_path = Column(String(500), comment="模型代码文件路径")
    is_builtin = Column(Integer, default=0)
    created_time = Column(DateTime, default=datetime.now)
```

#### [NEW] [routes/model_arch.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/model_arch.py)
- `GET /api/architectures` - 获取所有模型架构列表
- `POST /api/architectures/upload` - 上传自定义模型代码（.py 文件）
- `DELETE /api/architectures/{id}` - 删除自定义架构

#### [MODIFY] [routes/model.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/model.py)
- `POST /api/models/upload-weight` - 新增权重上传接口，接收 .pth 文件 + 关联的架构 ID

#### [MODIFY] [model_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/model_service.py)
- 新增 `upload_weight()` 函数
- 新增架构管理相关函数
- 初始化时自动注册 TSSM 和 FSSM-AD 为内置架构

#### [MODIFY] [app.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/app.py)
- 注册 model_arch 路由

#### [MODIFY] [ModelView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/ModelView.vue)
- 页面改为两个 Tab：「模型架构」和「模型权重」
- 模型架构 Tab：展示内置架构 + 上传自定义架构（.py 文件）
- 模型权重 Tab：保留现有卡片展示 + 新增上传权重按钮
- 筛选器从 `TSSM / FSSM-AD` 改为动态读取架构列表

#### [MODIFY] [api/index.js](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/api/index.js)
- 新增架构管理和权重上传 API

---

### 3. 数据集上传增强 - CSV + NPY + 自动检测

#### [MODIFY] [data_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/data_service.py)
- `upload_dataset()` 重构：
  - 支持 `.csv` 和 `.npy` 格式
  - CSV：检查是否有时间列，有则判定为预测数据集；无则尝试判定为异常检测
  - NPY：根据维度判定（2D 数组视为异常检测数据集）
  - 返回自动检测的数据集类型（forecast / anomaly）
  - 增加格式校验：检查是否全为数值、是否有 NaN、列数是否合理
  - 失败时返回明确的错误信息

#### [MODIFY] [routes/dataset.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/dataset.py)
- `upload_dataset` 接口支持 `.npy` 文件
- 返回值增加 `detected_type` 和 `warnings` 字段

#### [MODIFY] [models.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/database/models.py)
- `Dataset` 表新增 `data_type` 字段（forecast / anomaly / unknown）

#### [MODIFY] [DatasetView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/DatasetView.vue)
- 上传按钮改为支持 `.csv` 和 `.npy`
- 上传成功后显示自动检测结果（数据类型、变量数、序列长度）
- 数据集卡片增加类型标签（预测 / 异常检测）

---

### 4. 结果可视化页面改造

#### [MODIFY] [VisualizationView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/VisualizationView.vue)
- 完全重写，分为两个 Tab（预测结果 / 异常检测结果）
- 每个 Tab 上方：汇总对比视图（从所有已完成任务中读取数据，生成对比柱状图）
- 每个 Tab 下方：任务选择器（下拉框选择具体任务），选择后展示该任务的详细可视化
- 预测任务详情：真实值 vs 预测值曲线、误差分布、多变量切换
- 异常检测任务详情：异常评分曲线、阈值线、异常区间标注

#### [MODIFY] [api/index.js](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/api/index.js)
- 确保已有 `getPredictTasks`、`getPredictResult`、`getAnomalyTasks`、`getAnomalyResult` API

---

### 5. 首页树图修复（已完成）

根节点名称已从"多变量时间序列分析系统"缩短为"分析系统"，避免文字溢出。

### 6. 异常检测内置数据集（已完成）

`data_service.py` 的 `init_builtin_datasets` 已新增 PSM/MSL/SMAP/SMD/SWaT 占位记录。

## Verification Plan

### Automated Tests
- 后端：`python3 -c "from backend.app import app; ..."` 验证模块导入和路由注册
- 后端：脚本验证架构上传、权重上传、数据集上传（CSV+NPY）的 API 逻辑
- 前端：`npx vite build` 验证编译通过

### Manual Verification
- 用户启动前后端，检查模型管理页面的两个 Tab
- 用户上传 .py 模型代码和 .pth 权重文件
- 用户上传 .csv 和 .npy 数据集，验证自动检测
- 用户在结果可视化页面选择任务查看详情

updateAtTime: 2026/4/15 16:05:11

planId: 3034d314-261b-4ed8-95b3-e10e8e6611c6