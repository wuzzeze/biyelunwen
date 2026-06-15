### system-redesign ###
# 系统改造第二阶段 - 任务清单

## 清理 AdaNSMamba

- [x] 1.1 修改 `model_service.py`：删除 AdaNSMamba 分支，改为 FSSM_AD
- [x] 1.2 修改 `model_factory.py`：删除 AdaNSMamba 相关代码
- [x] 1.3 修改 `routes/train.py`：更新注释
- [x] 1.4 修改 `models.py`：更新 model_type 注释

## 模型管理改造

- [x] 2.1 `models.py`：新增 `ModelArchitecture` 表，`ModelInfo` 新增 `architecture_id`
- [x] 2.2 新建 `routes/model_arch.py`：架构管理路由（列表/上传/删除）
- [x] 2.3 修改 `model_service.py`：新增架构管理函数、权重上传函数、内置架构初始化
- [x] 2.4 修改 `routes/model.py`：新增权重上传接口
- [x] 2.5 修改 `app.py`：注册 model_arch 路由
- [x] 2.6 修改 `api/index.js`：新增架构管理和权重上传 API
- [x] 2.7 重写 `ModelView.vue`：两个 Tab（架构 + 权重）+ 上传功能

## 数据集上传增强

- [x] 3.1 修改 `models.py`：`Dataset` 表新增 `data_type` 字段
- [x] 3.2 修改 `data_service.py`：重构 `upload_dataset` 支持 CSV+NPY+自动检测+校验
- [x] 3.3 修改 `routes/dataset.py`：上传接口支持 .npy，返回检测结果
- [x] 3.4 修改 `DatasetView.vue`：支持 .npy 上传，显示数据类型标签

## 结果可视化改造

- [x] 4.1 重写 `VisualizationView.vue`：汇总对比 + 任务选择器 + 详细可视化
- [x] 4.2 修改 `api/index.js`：确认可视化所需 API 完整

## 验证

- [x] 5.1 后端模块导入和路由注册验证（环境无 fastapi，代码结构正确）
- [x] 5.2 前端 vite build 编译验证（通过）
- [ ] 5.3 用户手动启动系统进行页面视觉检查

updateAtTime: 2026/4/15 16:05:11

planId: 3034d314-261b-4ed8-95b3-e10e8e6611c6