# Draw.io 常用架构图模板

本文件提供常用架构图的 XML 模板片段，供生成 .drawio 文件时参考。所有模板均可直接嵌入 `<root>` 节点内使用。

## 1. 微服务架构图

三层结构：网关 → 服务集群 → 数据存储。

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />

<!-- 用户 -->
<mxCell id="user-1" value="用户/客户端" style="shape=mxgraph.basic.person;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=13;fontFamily=system-ui;" vertex="1" parent="1">
  <mxGeometry x="460" y="20" width="80" height="60" as="geometry" />
</mxCell>

<!-- API Gateway -->
<mxCell id="gw-1" value="API Gateway" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;fontStyle=1;" vertex="1" parent="1">
  <mxGeometry x="420" y="140" width="160" height="60" as="geometry" />
</mxCell>

<!-- 服务分组 -->
<mxCell id="svc-group" value="服务集群" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="260" width="800" height="160" as="geometry" />
</mxCell>

<!-- 微服务节点 -->
<mxCell id="svc-1" value="用户服务" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="svc-group">
  <mxGeometry x="20" y="50" width="140" height="60" as="geometry" />
</mxCell>
<mxCell id="svc-2" value="订单服务" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="svc-group">
  <mxGeometry x="200" y="50" width="140" height="60" as="geometry" />
</mxCell>
<mxCell id="svc-3" value="商品服务" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="svc-group">
  <mxGeometry x="380" y="50" width="140" height="60" as="geometry" />
</mxCell>
<mxCell id="svc-4" value="支付服务" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="svc-group">
  <mxGeometry x="560" y="50" width="140" height="60" as="geometry" />
</mxCell>

<!-- 中间件 -->
<mxCell id="mq-1" value="Kafka" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="420" y="480" width="160" height="60" as="geometry" />
</mxCell>

<!-- 数据层分组 -->
<mxCell id="data-group" value="数据层" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="600" width="800" height="140" as="geometry" />
</mxCell>
<mxCell id="db-1" value="MySQL" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;" vertex="1" parent="data-group">
  <mxGeometry x="60" y="40" width="120" height="80" as="geometry" />
</mxCell>
<mxCell id="db-2" value="Redis" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;" vertex="1" parent="data-group">
  <mxGeometry x="260" y="40" width="120" height="80" as="geometry" />
</mxCell>
<mxCell id="db-3" value="MongoDB" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;" vertex="1" parent="data-group">
  <mxGeometry x="460" y="40" width="120" height="80" as="geometry" />
</mxCell>
<mxCell id="db-4" value="OSS" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=13;" vertex="1" parent="data-group">
  <mxGeometry x="620" y="40" width="120" height="80" as="geometry" />
</mxCell>

<!-- 连线 -->
<mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="user-1" target="gw-1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e2" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="gw-1" target="svc-group" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e3" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;dashed=1;strokeColor=#999999;" edge="1" source="svc-group" target="mq-1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e4" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="svc-group" target="data-group" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 2. Kubernetes 部署架构图

展示 K8s 集群内的 Pod、Service、Ingress 关系。

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />

<!-- 外部流量 -->
<mxCell id="ext-1" value="外部流量" style="ellipse;shape=cloud;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="380" y="20" width="160" height="80" as="geometry" />
</mxCell>

<!-- Ingress -->
<mxCell id="ingress-1" value="Ingress Controller" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=13;fontStyle=1;" vertex="1" parent="1">
  <mxGeometry x="370" y="150" width="180" height="50" as="geometry" />
</mxCell>

<!-- K8s Cluster -->
<mxCell id="k8s-cluster" value="Kubernetes Cluster" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=16;fillColor=#f5f5f5;strokeColor=#666666;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="60" y="250" width="800" height="450" as="geometry" />
</mxCell>

<!-- Namespace: production -->
<mxCell id="ns-prod" value="namespace: production" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=0;fontSize=12;fillColor=#ffffff;strokeColor=#6c8ebf;dashed=1;container=1;collapsible=0;fontFamily=monospace;" vertex="1" parent="k8s-cluster">
  <mxGeometry x="20" y="40" width="760" height="180" as="geometry" />
</mxCell>

<!-- Service + Pod -->
<mxCell id="svc-web" value="Service&#xa;web-svc" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="ns-prod">
  <mxGeometry x="20" y="40" width="120" height="50" as="geometry" />
</mxCell>
<mxCell id="pod-web-1" value="Pod: web-1" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=11;" vertex="1" parent="ns-prod">
  <mxGeometry x="20" y="110" width="100" height="40" as="geometry" />
</mxCell>
<mxCell id="pod-web-2" value="Pod: web-2" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=11;" vertex="1" parent="ns-prod">
  <mxGeometry x="140" y="110" width="100" height="40" as="geometry" />
</mxCell>

<mxCell id="svc-api" value="Service&#xa;api-svc" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="ns-prod">
  <mxGeometry x="300" y="40" width="120" height="50" as="geometry" />
</mxCell>
<mxCell id="pod-api-1" value="Pod: api-1" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=11;" vertex="1" parent="ns-prod">
  <mxGeometry x="280" y="110" width="100" height="40" as="geometry" />
</mxCell>
<mxCell id="pod-api-2" value="Pod: api-2" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=11;" vertex="1" parent="ns-prod">
  <mxGeometry x="400" y="110" width="100" height="40" as="geometry" />
</mxCell>

<!-- 数据库 Service -->
<mxCell id="svc-db" value="StatefulSet&#xa;MySQL" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="ns-prod">
  <mxGeometry x="590" y="40" width="120" height="80" as="geometry" />
</mxCell>

<!-- Monitoring namespace -->
<mxCell id="ns-monitor" value="namespace: monitoring" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=0;fontSize=12;fillColor=#ffffff;strokeColor=#9673a6;dashed=1;container=1;collapsible=0;fontFamily=monospace;" vertex="1" parent="k8s-cluster">
  <mxGeometry x="20" y="250" width="760" height="100" as="geometry" />
</mxCell>
<mxCell id="prom" value="Prometheus" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=12;" vertex="1" parent="ns-monitor">
  <mxGeometry x="40" y="35" width="130" height="45" as="geometry" />
</mxCell>
<mxCell id="grafana" value="Grafana" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=12;" vertex="1" parent="ns-monitor">
  <mxGeometry x="220" y="35" width="130" height="45" as="geometry" />
</mxCell>

<!-- 连线 -->
<mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="ext-1" target="ingress-1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e2" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="ingress-1" target="k8s-cluster" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 3. 业务流程图（左右流向）

从左到右展示业务处理流程。

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />

<!-- 起始 -->
<mxCell id="start" value="开始" style="ellipse;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="40" y="180" width="80" height="60" as="geometry" />
</mxCell>

<!-- 处理步骤 -->
<mxCell id="step-1" value="提交订单" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="180" y="180" width="140" height="60" as="geometry" />
</mxCell>

<!-- 判断节点 -->
<mxCell id="decision-1" value="库存充足？" style="rhombus;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="1">
  <mxGeometry x="380" y="165" width="120" height="90" as="geometry" />
</mxCell>

<!-- 是 -->
<mxCell id="step-2" value="扣减库存" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="560" y="120" width="140" height="60" as="geometry" />
</mxCell>

<!-- 否 -->
<mxCell id="step-3" value="通知缺货" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#f8cecc;strokeColor=#b85450;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="560" y="240" width="140" height="60" as="geometry" />
</mxCell>

<!-- 支付 -->
<mxCell id="step-4" value="发起支付" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="760" y="120" width="140" height="60" as="geometry" />
</mxCell>

<!-- 结束 -->
<mxCell id="end" value="结束" style="ellipse;whiteSpace=wrap;html=1;fillColor=#f8cecc;strokeColor=#b85450;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="960" y="180" width="80" height="60" as="geometry" />
</mxCell>

<!-- 连线 -->
<mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="start" target="step-1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e2" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="step-1" target="decision-1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e3" value="是" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333;fontSize=11;" edge="1" source="decision-1" target="step-2" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e4" value="否" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333;fontSize=11;" edge="1" source="decision-1" target="step-3" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e5" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="step-2" target="step-4" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e6" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="step-4" target="end" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e7" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#999;dashed=1;" edge="1" source="step-3" target="end" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 4. 云架构图（阿里云/AWS 风格）

分层展示云上部署架构。

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />

<!-- CDN/DNS 入口 -->
<mxCell id="cdn" value="CDN / DNS" style="ellipse;shape=cloud;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontSize=13;" vertex="1" parent="1">
  <mxGeometry x="380" y="20" width="160" height="80" as="geometry" />
</mxCell>

<!-- 负载均衡 -->
<mxCell id="slb" value="SLB / NLB" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=13;fontStyle=1;" vertex="1" parent="1">
  <mxGeometry x="380" y="150" width="160" height="50" as="geometry" />
</mxCell>

<!-- 计算层 -->
<mxCell id="compute-group" value="计算层" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="260" width="720" height="120" as="geometry" />
</mxCell>
<mxCell id="ecs-1" value="ECS / ACK&#xa;应用集群" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="compute-group">
  <mxGeometry x="30" y="40" width="140" height="60" as="geometry" />
</mxCell>
<mxCell id="ecs-2" value="FC&#xa;函数计算" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="compute-group">
  <mxGeometry x="220" y="40" width="140" height="60" as="geometry" />
</mxCell>
<mxCell id="ecs-3" value="SAE&#xa;应用引擎" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="compute-group">
  <mxGeometry x="410" y="40" width="140" height="60" as="geometry" />
</mxCell>

<!-- 中间件层 -->
<mxCell id="mid-group" value="中间件层" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="430" width="720" height="100" as="geometry" />
</mxCell>
<mxCell id="mq" value="RocketMQ" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=12;" vertex="1" parent="mid-group">
  <mxGeometry x="30" y="40" width="130" height="45" as="geometry" />
</mxCell>
<mxCell id="redis" value="Redis" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=12;" vertex="1" parent="mid-group">
  <mxGeometry x="200" y="40" width="130" height="45" as="geometry" />
</mxCell>
<mxCell id="es" value="Elasticsearch" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#e1d5e7;strokeColor=#9673a6;fontSize=12;" vertex="1" parent="mid-group">
  <mxGeometry x="370" y="40" width="130" height="45" as="geometry" />
</mxCell>

<!-- 数据层 -->
<mxCell id="data-group" value="数据层" style="rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=14;fillColor=#f5f5f5;strokeColor=#666666;dashed=1;container=1;collapsible=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="580" width="720" height="120" as="geometry" />
</mxCell>
<mxCell id="rds" value="RDS MySQL" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="data-group">
  <mxGeometry x="50" y="30" width="120" height="75" as="geometry" />
</mxCell>
<mxCell id="oss" value="OSS" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="data-group">
  <mxGeometry x="240" y="30" width="120" height="75" as="geometry" />
</mxCell>
<mxCell id="dw" value="MaxCompute" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="data-group">
  <mxGeometry x="430" y="30" width="120" height="75" as="geometry" />
</mxCell>

<!-- 连线 -->
<mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="cdn" target="slb" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e2" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="slb" target="compute-group" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e3" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="compute-group" target="mid-group" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e4" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="compute-group" target="data-group" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 5. 泳道图模板

按角色划分的跨部门流程。

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />

<!-- 泳道：用户 -->
<mxCell id="lane-user" value="用户" style="shape=table;startSize=40;container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;fontSize=14;fillColor=#d5e8d4;strokeColor=#82b366;horizontal=0;" vertex="1" parent="1">
  <mxGeometry x="40" y="40" width="800" height="120" as="geometry" />
</mxCell>

<!-- 泳道：前端 -->
<mxCell id="lane-fe" value="前端" style="shape=table;startSize=40;container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;fontSize=14;fillColor=#dae8fc;strokeColor=#6c8ebf;horizontal=0;" vertex="1" parent="1">
  <mxGeometry x="40" y="160" width="800" height="120" as="geometry" />
</mxCell>

<!-- 泳道：后端 -->
<mxCell id="lane-be" value="后端" style="shape=table;startSize=40;container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;fontSize=14;fillColor=#fff2cc;strokeColor=#d6b656;horizontal=0;" vertex="1" parent="1">
  <mxGeometry x="40" y="280" width="800" height="120" as="geometry" />
</mxCell>

<!-- 节点示例（放在各自的泳道内，坐标相对于泳道容器） -->
<mxCell id="u1" value="提交表单" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#82b366;fontSize=12;" vertex="1" parent="lane-user">
  <mxGeometry x="80" y="35" width="120" height="45" as="geometry" />
</mxCell>
<mxCell id="f1" value="表单校验" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#6c8ebf;fontSize=12;" vertex="1" parent="lane-fe">
  <mxGeometry x="260" y="35" width="120" height="45" as="geometry" />
</mxCell>
<mxCell id="b1" value="处理请求" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#d6b656;fontSize=12;" vertex="1" parent="lane-be">
  <mxGeometry x="460" y="35" width="120" height="45" as="geometry" />
</mxCell>

<!-- 连线 -->
<mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;" edge="1" source="u1" target="f1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<mxCell id="e2" value="API 调用" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333;fontSize=11;" edge="1" source="f1" target="b1" parent="1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## 使用说明

以上模板提供了坐标、样式、分组的参考范例。生成实际图表时：

1. 根据用户需求选择最接近的模板类型
2. 调整节点数量、名称和位置坐标
3. 修改连线关系以匹配实际架构
4. 保持颜色方案一致性（参照 SKILL.md 中的配色表）
5. 根据内容多少调整容器和画布尺寸
