### ts-forecast-system ###
在 SAMBA/system/ 下构建一个多变量时间序列预测分析系统，集成 TSSM 和 AdaNSMamba 两个模型，包含 FastAPI 后端和 Vue 3 前端，用于论文第五章的系统设计与实现。


# 多变量时间序列预测分析系统

基于论文第三章 TSSM 和第四章 AdaNSMamba 两个模型，设计并实现一个面向多变量时间序列数据的智能预测分析平台，支持数据管理、模型管理、模型训练和预测分析四大功能。

## User Review Required

> [!IMPORTANT]
> 系统代码放在 `SAMBA/system/` 子目录下，不新建独立项目，保持上下文不丢失。模型代码通过相对路径引用 SAMBA 根目录下的 `model/`、`layers/` 等。

> [!WARNING]
> M2 芯片无 CUDA，训练功能使用 MPS 或 CPU 后端。训练功能以"能跑通"为目标，不追求训练速度。

## Proposed Changes

### 后端基础设施

已创建的文件保持不变，继续完善后端。

---

#### [MODIFY] [config.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/config.py)
已创建，无需修改。包含项目路径、数据库URL、模型类型映射、预置数据集配置。

#### [MODIFY] [models.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/database/models.py)
已创建，无需修改。包含 4 张表：Dataset、ModelInfo、TrainTask、PredictTask。

---

### 后端 API 路由层

#### [NEW] [dataset.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/dataset.py)
数据管理 API 路由：
- `GET /api/datasets` - 获取数据集列表
- `GET /api/datasets/{id}` - 获取数据集详情（含前 20 行预览）
- `POST /api/datasets/upload` - 上传 CSV 数据集
- `DELETE /api/datasets/{id}` - 删除数据集
- `GET /api/datasets/{id}/preview` - 数据预览（返回列名、行数、前 N 行数据）
- `GET /api/datasets/{id}/statistics` - 数据统计（均值、方差、缺失值等）

#### [NEW] [model.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/model.py)
模型管理 API 路由：
- `GET /api/models` - 获取模型列表
- `GET /api/models/{id}` - 获取模型详情
- `POST /api/models/scan` - 扫描 checkpoints 目录，自动导入已有模型
- `DELETE /api/models/{id}` - 删除模型记录

#### [NEW] [train.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/train.py)
模型训练 API 路由：
- `GET /api/train/tasks` - 获取训练任务列表
- `POST /api/train/start` - 创建并启动训练任务
- `GET /api/train/tasks/{id}` - 获取训练任务详情（含日志）
- `GET /api/train/tasks/{id}/log` - 获取训练实时日志

#### [NEW] [predict.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/routes/predict.py)
预测分析 API 路由：
- `GET /api/predict/tasks` - 获取预测任务列表
- `POST /api/predict/start` - 创建并启动预测任务
- `GET /api/predict/tasks/{id}` - 获取预测任务详情
- `GET /api/predict/tasks/{id}/result` - 获取预测结果数据（含可视化数据）

---

### 后端服务层

#### [NEW] [data_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/data_service.py)
数据管理服务：
- 解析上传的 CSV 文件，提取列名、行数、变量数
- 数据预览和统计信息计算
- 扫描内置数据集目录并注册到数据库
- 数据集删除（含文件清理）

#### [NEW] [model_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/model_service.py)
模型管理服务：
- 扫描 `checkpoints/` 目录，解析目录名提取模型信息（模型类型、数据集、预测长度等）
- 自动注册已有 checkpoint 到数据库
- 模型信息查询

#### [NEW] [train_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/train_service.py)
训练服务：
- 构造训练参数（复用 `run.py` 的 argparse 参数体系）
- 调用 `experiments/exp_long_term_forecasting.py` 的训练逻辑
- 后台线程执行训练，实时捕获日志
- 训练完成后自动注册模型

#### [NEW] [predict_service.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/services/predict_service.py)
预测服务：
- 加载指定 checkpoint 的模型权重
- 调用模型进行推理预测
- 计算 MSE/MAE 评估指标
- 生成预测结果数据（真实值 vs 预测值，用于前端可视化）

---

### 后端模型引擎适配层

#### [NEW] [model_factory.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/engine/model_factory.py)
模型工厂：
- 统一的模型创建接口，根据 model_type 创建 TSSM(DualMamba) 或 AdaNSMamba 实例
- 构造 configs 对象（模拟 argparse.Namespace）
- 加载 checkpoint 权重

---

### 后端入口

#### [NEW] [app.py](file:///Users/wuziao/PycharmProjects/SAMBA/system/backend/app.py)
FastAPI 应用入口：
- 注册所有路由
- CORS 中间件配置（允许前端跨域访问）
- 启动时初始化数据库、扫描内置数据集和已有 checkpoint
- 静态文件服务

#### [NEW] [requirements.txt](file:///Users/wuziao/PycharmProjects/SAMBA/system/requirements.txt)
系统依赖：fastapi, uvicorn, sqlalchemy, python-multipart, pandas 等

---

### 前端工程

#### [NEW] Vue 3 项目 (`system/frontend/`)
使用 `npm create vue@latest` 初始化 Vue 3 + Vite 项目，安装 Element Plus + ECharts + axios。

项目结构：
```
frontend/
├── src/
│   ├── App.vue              # 主布局（侧边栏导航 + 内容区）
│   ├── main.js              # 入口
│   ├── router/index.js      # 路由配置
│   ├── api/index.js          # axios API 封装
│   ├── views/
│   │   ├── DatasetView.vue   # 数据管理页面
│   │   ├── ModelView.vue     # 模型管理页面
│   │   ├── TrainView.vue     # 模型训练页面
│   │   └── PredictView.vue   # 预测分析页面
│   └── components/
│       └── TimeSeriesChart.vue  # 时序图表组件（ECharts）
├── package.json
└── vite.config.js            # 配置代理到后端
```

---

### 前端页面设计

#### [NEW] [DatasetView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/DatasetView.vue)
数据管理页面：
- 数据集列表表格（名称、变量数、序列长度、类型、创建时间）
- 上传 CSV 按钮
- 点击数据集查看详情：数据预览表格 + 统计信息卡片
- 内置数据集标记

#### [NEW] [ModelView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/ModelView.vue)
模型管理页面：
- 模型列表表格（名称、类型 TSSM/AdaNSMamba、数据集、预测长度、创建时间）
- "扫描 Checkpoint" 按钮（自动导入已有模型）
- 点击模型查看详情：超参数信息

#### [NEW] [TrainView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/TrainView.vue)
模型训练页面：
- 训练任务列表表格（任务名、模型类型、数据集、状态、创建时间）
- "新建训练任务" 按钮 → 弹窗表单：
  - 选择模型类型（TSSM / AdaNSMamba）
  - 选择数据集
  - 设置超参数（学习率、训练轮次、预测长度、d_model 等）
- 查看训练日志（文本区域实时展示）

#### [NEW] [PredictView.vue](file:///Users/wuziao/PycharmProjects/SAMBA/system/frontend/src/views/PredictView.vue)
预测分析页面：
- 预测任务列表表格（任务名、模型、数据集、MSE、MAE、状态）
- "新建预测任务" 按钮 → 弹窗表单：
  - 选择模型
  - 选择数据集
  - 设置预测长度
- 预测结果可视化：ECharts 时序折线图（真实值 vs 预测值）
- 评估指标展示卡片（MSE、MAE）

---

## Verification Plan

### Automated Tests
- 后端启动测试：`cd system && python -m uvicorn backend.app:app --reload`，访问 `http://localhost:8000/docs` 查看 Swagger API 文档
- 前端启动测试：`cd system/frontend && npm run dev`，访问 `http://localhost:5173` 查看页面
- API 联调测试：前端页面能正常调用后端 API，数据正确展示

### Manual Verification
- 数据管理：能查看内置数据集列表，能预览数据
- 模型管理：能扫描并导入已有 checkpoint
- 模型训练：能创建训练任务（在 M2 上用 CPU/MPS 跑通）
- 预测分析：能使用已有 checkpoint 进行预测，查看可视化结果
- 论文截图：每个页面截图用于论文第五章


updateAtTime: 2026/4/1 10:58:36

planId: c6999619-f214-4ca1-a086-365e8ed1485f