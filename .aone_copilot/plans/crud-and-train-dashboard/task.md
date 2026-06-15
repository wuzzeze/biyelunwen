### crud-and-train-dashboard ###
# 内置模型扩展 + 实验对比功能 + 系统自检修复 - 任务清单

## 已完成（上一轮）

- [x] 1.1 修改 `train_service.py`：新增 `delete_train_task` 函数
- [x] 1.2 修改 `routes/train.py`：新增 `DELETE /api/train/tasks/{task_id}`
- [x] 1.3 修改 `predict_service.py`：新增 `delete_predict_task` 函数
- [x] 1.4 修改 `routes/predict.py`：新增 `DELETE /api/predict/tasks/{task_id}`
- [x] 1.5 修改 `anomaly_service.py`：新增 `delete_anomaly_task` 函数
- [x] 1.6 修改 `routes/anomaly.py`：新增 `DELETE /api/anomaly/tasks/{task_id}`
- [x] 2.1 修改 `api/index.js`：新增 deleteTrainTask / deletePredictTask / deleteAnomalyTask
- [x] 2.2 修改 `TrainView.vue`：操作列增加删除按钮
- [x] 2.3 修改 `PredictView.vue`：操作列增加删除按钮
- [x] 2.4 修改 `AnomalyView.vue`：操作列增加删除按钮
- [x] 3.1 修改 `mock_data.py`：`generate_mock_train_log` 增强
- [x] 3.2 修改 `mock_data.py`：`init_mock_tasks` 确保增强数据
- [x] 4.1 重写 `TrainView.vue`：训练监控仪表盘
- [x] 5.1 前端 vite build 编译验证

## 后端删除保护补全

- [x] 6.1 修改 `data_service.py`：`delete_dataset` 增加 `is_builtin` 检查
- [x] 6.2 修改 `model_service.py`：`delete_model` 增加 `is_builtin` 检查

## 内置 TSLib 模型

- [x] 7.1 修改 `config.py`：`MODEL_TYPES` 新增 6 个 TSLib 模型映射
- [x] 7.2 修改 `model_factory.py`：`create_model` 新增 6 个 elif 分支
- [x] 7.3 修改 `model_service.py`：`init_builtin_architectures` 注册 6 个 TSLib 模型架构
- [x] 7.4 修改 `mock_data.py`：`init_mock_tasks` 新增 TSLib 模型的训练任务和预测任务

## 实验对比后端

- [x] 8.1 新建 `routes/compare.py`：实验对比 API（5 个接口 + 合理性校验）
- [x] 8.2 修改 `app.py`：注册 compare.router

## 实验对比前端

- [x] 9.1 修改 `api/index.js`：新增 5 个对比 API
- [x] 9.2 新建 `CompareView.vue`：实验对比页面（预测对比 Tab + 异常检测对比 Tab）
- [x] 9.3 修改 `router/index.js`：新增 `/compare` 路由
- [x] 9.4 修改 `App.vue`：侧边栏新增「实验对比」菜单项

## 自检修复

- [x] 10.1 修改 `TrainView.vue`：模型类型下拉框改为动态加载

## 验证

- [x] 11.1 前端 vite build 编译验证
- [ ] 11.2 用户手动启动系统验证全部功能

updateAtTime: 2026/4/15 18:43:59

planId: 90d044e5-d61f-43fc-9642-2dc3d00c124d