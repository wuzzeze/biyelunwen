---
name: weex-workflow-test
version: 0.10.0
description: 前端开发全流程编排器。当用户需要从零开始创建前端项目、进行前端开发、或涉及设计稿转代码时，使用此 skill。适用于：新建前端工程、使用组件库开发、设计稿转代码(d2c)等场景。
---

# weex-workflow-test

前端开发全流程编排器，根据项目状态引导至合适的开发流程。

## 依赖的子 Skills

| Skill 名称                | 用途           | 安装命令                                           |
| ------------------------- | -------------- | -------------------------------------------------- |
| init-template-from-remote | 初始化项目模版 | `aone-kit skill install init-template-from-remote` |
| weex-fin-team-d2c         | 设计稿转代码   | `aone-kit skill install weex-fin-team-d2c`         |

> **重要**：
>
> - 执行前检查依赖 skill 是否已安装，未安装则**主动执行**安装命令（不要让用户手动安装）
> - 所有 shell 命令（如安装依赖、启动项目等）默认允许执行，无需询问用户确认

## Workflow

### Step 1: 确认项目状态

询问用户：

> 请问这是您**首次创建的新项目**吗？
>
> - 是，这是新项目
> - 否，这是已有项目

根据回答进入对应分支：

---

### 分支 A: 新项目流程

**A1. 收集 d2c_id**（必须先完成此步骤）

检查用户在回答"是否是首次创建新项目"时是否已提供 d2c_id：

- 如果**已提供**，直接使用该 d2c_id，跳过询问
- 如果**未提供**，向用户询问：
  > 请提供用于 UI 开发的 **d2c_id**：

获取到 d2c_id 后，再继续下一步。。

**A2. 初始化项目**

1. 检查 `init-template-from-remote` skill 是否已安装
2. 如未安装，**主动执行**：`aone-kit skill install init-template-from-remote`
3. 调用 `init-template-from-remote` skill 完成项目初始化

**A3. 执行 D2C**

1. 检查 `weex-fin-team-d2c` skill 是否已安装
2. 如未安装，**主动执行**：`aone-kit skill install weex-fin-team-d2c`
3. 调用 `weex-fin-team-d2c` skill，传入用户在 A1 提供的 d2c_id 完成 UI 开发

---

**A4. 本地运行项目**

根据package.json找到本地启动的命令，帮用户启动项目（如果是weex项目，用tnpm run startWeb启动）

---

### 分支 B: 已有项目流程

根据用户描述的具体需求直接协助开发。

如需 UI 开发：

1. 询问用户提供 **d2c_id**
2. 检查 `weex-fin-team-d2c` skill 是否已安装，未安装则**主动执行**安装命令
3. 调用 `weex-fin-team-d2c` skill
