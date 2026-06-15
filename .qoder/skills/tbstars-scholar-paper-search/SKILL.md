---
name: tbstars-scholar-paper-search
version: 0.1.0
description: 基于阿里巴巴集团星辰学术平台的论文查询下载技能，支持搜索学术论文、获取论文详细信息及下载链接。使用时请提供搜索关键词或文档ID，适用于学术研究、文献调研等场景。
---

# 星辰学术论文查询下载技能

## 功能概述

此技能提供学术论文的搜索、详情获取和下载功能，基于阿里巴巴集团星辰学术平台（Turing Scholar）的API接口。主要功能包括：

1. 搜索相关学术论文
2. 获取论文详细信息（包括下载链接）
3. 下载论文到本地

星辰学术官网: https://tbstars-scholar.alibaba-inc.com/scholar/search

## 依赖说明

此技能使用Python标准库，无需安装额外依赖：

- urllib.request - 用于HTTP请求
- json - 用于JSON数据处理
- argparse - 用于命令行参数解析

## 使用场景

- 学术研究中的文献调研
- 查找特定主题的相关论文
- 获取论文的详细信息和下载链接
- 学术写作中的参考文献查找

## 使用方法

### 搜索论文

使用以下命令搜索学术论文：

```bash
python scripts/search_papers.py --query "搜索关键词"
```

参数说明：
- `--query`：必需，搜索关键词
- `--sort-by`：可选，排序方式（如：-created_time, +created_time, -citation_count），不填则按相关性排序（默认）
- `--start`：可选，翻页起始数量（默认为0）
- `--hit`：可选，召回数量（默认为10）

重要提示：论文搜索时无需特别填写 --sort-by 条件，默认排序即为按相关性排序，适合大多数搜索场景。

注意：API请求将发送到默认主机 turing-scholar-online.alibaba-inc.com

### 获取论文详情

使用以下命令获取特定论文的详细信息：

```bash
python scripts/get_paper_details.py --doc-id "文档ID"
```

参数说明：
- `--doc-id`：必需，文档ID

重要提示：搜索论文后获得的 `paperId` 可以直接用作获取论文详情时的 `doc_id` 参数，从而获取论文的详细信息和下载链接。

注意：API请求将发送到默认主机 turing-scholar-online.alibaba-inc.com

### 下载论文

使用以下命令下载论文到本地：

```bash
python scripts/download_paper.py --url "下载链接"
```

参数说明：
- `--url`：必需，论文下载链接（可以从论文详情中获取）
- `--filename`：可选，保存的文件名
- `--output-dir`：可选，保存文件的目录（默认为用户Downloads目录）

有关详细的API接口信息，请参阅 `references/reference.md` 文件。

**注意**：搜索接口新增了 `start` 和 `hit` 参数用于分页控制：
- `start`：翻页起始数量（默认为0）
- `hit`：召回数量（默认为10）

## 返回信息

### 搜索结果包含：

- 论文标题
- 作者信息
- 论文ID
- 引用次数
- 相关性评分
- 数据集名称
- 开放访问链接
- 论文摘要

### 详情信息包含：

- 论文标题
- 作者
- 论文ID
- 文档类型
- 引用次数
- 论文状态
- 时间戳
- 修改时间戳
- 摘要信息
- 文档摘要
- TL;DR摘要
- 下载链接
- 原始链接
- 开放访问链接

## 注意事项

1. 需要确保Turing Scholar服务正在运行
2. 搜索结果可以按创建时间或引用次数排序
3. 某些论文可能没有可用的下载链接

## 示例

### 搜索机器学习相关论文：

```bash
python scripts/search_papers.py --query "machine learning"
```

### 按引用次数降序搜索论文：

```bash
python scripts/search_papers.py --query "deep learning" --sort-by "-citation_count"
```

### 获取特定论文的详细信息：

```bash
python scripts/get_paper_details.py --doc-id "example_doc_id_123"
```

### 完整工作流程示例：

1. 首先搜索论文：
```bash
python scripts/search_papers.py --query "machine learning"
```

2. 从搜索结果中获取目标论文的 `paperId`
3. 使用该 `paperId` 作为 `doc_id` 获取详细信息和下载链接：
```bash
python scripts/get_paper_details.py --doc-id "<从搜索结果中获取的paperId>"
```

4. 从详情结果中获取 `url` 字段，使用下载脚本下载论文：
```bash
python scripts/download_paper.py --url "<从详情中获取的url>" --filename "论文文件名.pdf"
```

### 完整自动化流程示例：

您也可以结合以上步骤完成整个搜索到下载的过程：
1. 搜索论文: `python scripts/search_papers.py --query "关键词"`
2. 获取详情: `python scripts/get_paper_details.py --doc-id "<paperId>"`
3. 下载论文: `python scripts/download_paper.py --url "<url>" --output-dir "./papers"`