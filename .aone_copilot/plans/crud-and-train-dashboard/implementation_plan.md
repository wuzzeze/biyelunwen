### crud-and-train-dashboard ###
在已完成的删除功能和训练监控仪表盘基础上，继续完成：1) 后端删除接口补充 is_builtin 保护；2) 内置 6 个 TSLib 经典模型架构；3) 新建独立的「实验对比」页面（预测对比 + 异常检测对比，含合理性校验）；4) 为对比功能补充 mock 数据；5) 自检修复其他不足。

# 内置模型扩展 + 实验对比功能 + 系统自检修复

## User Review Required

> [!IMPORTANT]
> 实验对比页面将强制要求「同数据集」才能对比，用户选择第一个实验后，后续只能选择相同数据集的实验。预测对比和异常检测对比通过 Tab 分开，不能混合。

## Proposed Changes

### 1. 后端 - 删除接口 is_builtin 保护补全

#### [MODIFY] [data_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/data_service.py)
- `delete_dataset` 函数增加 `is_builtin` 检查，内置数据集拒绝删除

#### [MODIFY] [model_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/model_service.py)
- `delete_model` 函数增加 `is_builtin` 检查，内置模型权重拒绝删除

---

### 2. 后端 - 内置 TSLib 经典模型架构

#### [MODIFY] [config.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/config.py)
- `MODEL_TYPES` 字典新增 6 个 TSLib 模型映射：
  - `DLinear` → `DLinear`
  - `Informer` → `Informer`
  - `PatchTST` → `PatchTST`
  - `Reformer` → `Reformer`
  - `Transformer` → `Transformer`
  - `iTransformer` → `iTransformer`

#### [MODIFY] [model_factory.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/engine/model_factory.py)
- `create_model` 函数新增 6 个 elif 分支，import 对应模型

#### [MODIFY] [data_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/data_service.py)
- `init_builtin_architectures` 函数（或新建）中注册 6 个 TSLib 模型架构到 `ModelArchitecture` 表，`is_builtin=1`

#### [MODIFY] [mock_data.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/mock_data.py)
- `init_mock_tasks` 中为新增的 TSLib 模型添加训练任务和预测任务（确保对比功能有足够的同数据集不同模型的实验数据）
- 新增的 mock 训练任务示例：DLinear_ETTh1_96、Informer_ETTh1_96、PatchTST_ETTh1_96、Transformer_ETTh1_96、iTransformer_ETTh1_96
- 新增的 mock 预测任务：对应上述训练任务的预测结果（同数据集 ETTh1，不同模型，pred_len=96）

---

### 3. 后端 - 实验对比 API

#### [NEW] [compare.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/compare.py)
- `GET /api/compare/predict/candidates?dataset_name=xxx` — 获取指定数据集下所有已完成的预测任务列表（用于对比选择）
- `POST /api/compare/predict` — 接收 task_ids 数组，返回多个预测任务的结果数据（含指标 + 可视化数据）
  - 校验：所有 task_id 必须属于同一个 dataset_name，否则返回 400
- `GET /api/compare/anomaly/candidates?dataset_name=xxx` — 获取指定数据集下所有已完成的异常检测任务列表
- `POST /api/compare/anomaly` — 接收 task_ids 数组，返回多个异常检测任务的结果数据
  - 校验：所有 task_id 必须属于同一个 dataset_name，否则返回 400
- `GET /api/compare/datasets?task_type=predict|anomaly` — 获取有已完成任务的数据集列表（用于第一步选择数据集）

#### [MODIFY] [app.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/app.py)
- 注册 `compare.router`

---

### 4. 前端 - 实验对比页面

#### [MODIFY] [api/index.js](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/api/index.js)
- 新增对比相关 API：`getCompareDatasets`、`getComparePredictCandidates`、`comparePredictTasks`、`getCompareAnomalyCandidates`、`compareAnomalyTasks`

#### [NEW] [CompareView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/CompareView.vue)
- 顶层 `el-tabs` 分为「预测对比」和「异常检测对比」两个 Tab

**预测对比 Tab**：
- **Step 1 - 选择数据集**：下拉框选择数据集（只显示有已完成预测任务的数据集）
- **Step 2 - 选择实验**：多选表格，展示该数据集下所有已完成的预测任务（任务名、模型类型、预测长度、MSE、MAE），支持勾选 2-6 个
- **Step 3 - 对比结果展示**：
  1. **指标对比柱状图**：分组柱状图，X 轴为模型名，Y 轴为 MSE/MAE，不同颜色区分指标
  2. **指标对比表格**：表格展示所有选中实验的详细指标，高亮最优值
  3. **预测曲线叠加图**：同一坐标系下叠加多个模型的预测曲线（前 3 变量），真实值用黑色粗线，各模型预测用不同颜色

**异常检测对比 Tab**：
- **Step 1 - 选择数据集**：下拉框（只显示有已完成异常检测任务的数据集）
- **Step 2 - 选择实验**：多选表格（任务名、模型类型、Precision、Recall、F1）
- **Step 3 - 对比结果展示**：
  1. **指标对比柱状图**：分组柱状图（Precision / Recall / F1）
  2. **雷达图**：多模型指标雷达图叠加
  3. **指标对比表格**：高亮最优值

**合理性校验设计**：
- 数据集先选，实验后选 → 从设计上保证只能选同数据集的实验
- 后端二次校验：POST 接口检查所有 task_id 的 dataset_name 一致性
- 选择数量限制：最少 2 个，最多 6 个
- 预测对比额外校验：pred_len 不同时弹出警告提示（允许继续但提醒用户）

#### [MODIFY] [router/index.js](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/router/index.js)
- 新增 `/compare` 路由 → `CompareView.vue`

#### [MODIFY] [App.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/App.vue)
- 侧边栏「可视化」分组下新增「实验对比」菜单项（图标：`DataAnalysis`）

---

### 5. 自检修复

#### [MODIFY] [TrainView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/TrainView.vue)
- 新建训练任务弹窗的「模型类型」下拉框：从硬编码的 2 个选项改为动态加载所有已注册的模型架构

#### [MODIFY] [mock_data.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/mock_data.py)
- 确保 mock 预测任务覆盖多个模型在同一数据集上的结果（为对比功能提供有意义的数据）

---

## Verification Plan

### Automated Tests
- `cd system/frontend && npx vite build` 编译通过
- `curl` 验证对比 API 的合理性校验（跨数据集请求返回 400）

### Manual Verification
- 用户启动系统，验证内置模型在模型管理页面正确显示
- 用户在实验对比页面选择同数据集的多个预测实验，查看对比图表
- 用户尝试选择不同数据集的实验，验证被阻止
- 验证内置数据集/模型的删除按钮不可见或被禁用

updateAtTime: 2026/4/15 18:43:59

planId: 90d044e5-d61f-43fc-9642-2dc3d00c124d