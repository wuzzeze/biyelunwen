---
name: drawio-skill
description: "根据用户需求生成专业的 draw.io 架构图、流程图和结构图，输出可编辑的 .drawio 文件。支持系统架构图、云架构图、微服务架构图、业务流程图、组织架构图、技术结构图、泳道图等。当用户要求绘制架构图、流程图、结构图，或提到 draw.io、.drawio 文件时触发。"
---

# Draw.io 架构图生成技能

根据用户文字描述，生成结构清晰、层次分明、可在 draw.io 中编辑的 `.drawio` 文件。

## 触发条件

当用户：
- 要求使用 draw.io 绘图
- 要求绘制架构图、流程图、结构图、泳道图
- 要求修改已有的 .drawio 文件
- 提到 `.drawio` 文件格式

## 工作流程

### 1. 需求确认

信息不完整时，主动确认：

- **图的类型**：系统架构图、微服务架构图、云架构图、业务流程图、数据流图、组织架构图、部署架构图、泳道图
- **核心模块/节点**：需要展示哪些组件
- **连接关系**：模块之间的调用、数据流、依赖关系
- **标签语言**：中文还是英文
- **布局偏好**：上下分层、左右结构、泳道、矩阵

### 2. 创建 .drawio 文件

**新建图**：按以下步骤生成完整的 draw.io XML

1. 分析需求，确定图的类型和布局方式
2. 规划节点位置坐标（基于布局规则）
3. 生成 mxGraphModel XML
4. 检查连线、对齐、命名
5. 写入 `.drawio` 文件

**修改已有图**：

1. 读取现有 `.drawio` 文件
2. 解析 XML 结构，理解现有节点和连线
3. 仅修改用户要求的部分，保持原有布局风格
4. 保留语义关系，确保图仍可编辑且结构完整

### 3. 输出文件

仅输出 `.drawio` 文件。用户可在 draw.io 桌面版或 app.diagrams.net 中打开编辑。

## .drawio XML 结构

### 基础骨架

```xml
<mxfile host="app.diagrams.net" type="device">
  <diagram id="diagram-1" name="Page-1">
    <mxGraphModel dx="1422" dy="794" grid="1" gridSize="10" guides="1"
      tooltips="1" connect="1" arrows="1" fold="1" page="1"
      pageScale="1" pageWidth="1169" pageHeight="827" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- 节点和连线放在这里 -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

### 节点（Vertex）

```xml
<!-- 矩形节点 -->
<mxCell id="node-1" value="服务名称" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;fontFamily=system-ui;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="160" height="60" as="geometry" />
</mxCell>

<!-- 分组容器 -->
<mxCell id="group-1" value="分组名称" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="50" y="50" width="400" height="300" as="geometry" />
</mxCell>
```

### 连线（Edge）

```xml
<!-- 实线箭头 -->
<mxCell id="edge-1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jetSize=auto;html=1;strokeColor=#333333;fontSize=11;" edge="1" source="node-1" target="node-2" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>

<!-- 带标签的连线 -->
<mxCell id="edge-2" value="HTTP/REST" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jetSize=auto;html=1;strokeColor=#333333;fontSize=11;" edge="1" source="node-1" target="node-2" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>

<!-- 虚线连线 -->
<mxCell id="edge-3" style="edgeStyle=orthogonalEdgeStyle;rounded=0;dashed=1;strokeColor=#999999;" edge="1" source="node-1" target="node-2" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 绘图规则

### 布局规范

| 布局类型 | 适用场景 | 说明 |
|---------|---------|------|
| 上下分层 | 系统架构图、云架构图 | 入口层在顶，数据/基础设施层在底 |
| 左右流向 | 业务流程图、数据流图 | 从左到右表示流程方向 |
| 泳道 | 跨团队/跨角色流程 | 按角色或系统分列 |
| 矩阵/网格 | 微服务架构、组件关系 | 网格排列，连线表示依赖 |

### 间距与对齐

- 同层级节点间横向间距：40px
- 层与层之间纵向间距：80-100px
- 节点默认尺寸：160x60（可按内容调整）
- 分组容器内边距：上方留 40px（放标题），左右各留 20px
- 同层级元素必须严格对齐

### 节点命名

- 简洁明了，优先使用用户指定的语言
- 避免过长文本，超过 6 个字考虑换行（`whiteSpace=wrap`）
- 技术术语保留英文（如 API Gateway、Redis、Kafka）

### 连线原则

- 连线必须明确 source 和 target
- 使用 `orthogonalEdgeStyle` 保持线条整齐
- 避免连线交叉，必要时调整节点位置
- 关键数据流用实线，可选/抽象关系用虚线
- 连线标签简短（如 "HTTP"、"gRPC"、"MQ"）

## 颜色方案

### 默认配色（简洁专业风格）

| 用途 | 填充色 | 边框色 | 说明 |
|------|--------|--------|------|
| 用户/入口 | #d5e8d4 | #82b366 | 浅绿 |
| 应用/服务 | #dae8fc | #6c8ebf | 浅蓝 |
| 数据存储 | #fff2cc | #d6b656 | 浅黄 |
| 中间件/消息 | #e1d5e7 | #9673a6 | 浅紫 |
| 基础设施 | #f5f5f5 | #666666 | 浅灰 |
| 外部系统 | #f8cecc | #b85450 | 浅红 |
| 分组容器 | #f5f5f5 | #666666 | 灰色虚线 |
| 高亮/重点 | #fff2cc | #d79b00 | 橙黄粗边 |

### 特殊标记

- 高亮重点模块：使用 `strokeWidth=3` + 高亮边框色
- 已废弃组件：使用 `dashed=1` + 灰色填充
- 外部依赖：使用浅红色标识

## 常用节点样式速查

```
# 圆角矩形（通用服务）
rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;

# 数据库
shape=mxgraph.flowchart.database;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;

# 圆柱体（数据存储）
shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;

# 云形状
ellipse;shape=cloud;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontSize=13;

# 菱形（决策）
rhombus;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;

# 人形图标（用户）
shape=mxgraph.basic.person;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=13;

# 文档形状
shape=mxgraph.flowchart.document;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;

# 六边形（微服务）
shape=hexagon;perimeter=hexagonPerimeter2;whiteSpace=wrap;html=1;fixedSize=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;
```

## 分层架构模板选择

对于复杂系统，按以下层次组织：

1. **入口层**（y=0~100）：用户、客户端、CDN、DNS
2. **网关层**（y=150~250）：API Gateway、负载均衡、WAF
3. **应用层**（y=300~400）：BFF、Web 应用、移动端服务
4. **服务层**（y=450~600）：微服务、业务逻辑
5. **中间件层**（y=650~750）：消息队列、缓存、搜索引擎
6. **数据层**（y=800~900）：数据库、对象存储、数据仓库
7. **基础设施层**（y=950~1050）：K8s、云服务、监控

如果用户未指定具体层次，根据实际需求选择合适的层数，不必全部包含。

## 附加资源

- 常用架构图 XML 模板：见 [templates.md](templates.md)
- 样式与布局详细规范：见 [style-guide.md](style-guide.md)

## 输出要求

1. 使用 Write 工具生成 `.drawio` 文件
2. 文件名应简洁有意义（如 `order-system-architecture.drawio`）
3. 输出后告知用户可用 draw.io 桌面版或 app.diagrams.net 打开编辑
4. 对图的内容做简要说明：包含哪些模块、层次结构、关键连接关系
